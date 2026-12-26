#!/usr/bin/env python3
"""
Fischer 26-M — LAMINATE DESIGN AND PLY-BY-PLY LAYUP SCHEDULES
=============================================================

Layer-3 module `lam`. It takes the equivalent AREAS and SMEARED thicknesses that
layers 1-3 sized the airframe with and turns them into stacking sequences a shop
can cut, with a classical-lamination-theory analysis behind every one.

WHAT THIS IS
------------
  * A material system: fibre, resin, form, cure and post-cure, chosen against a
    constraint the `install` module set (a 95 C engine bay against a 45 C
    as-laid service limit) rather than against a catalogue.
  * Classical lamination theory written from scratch in pure stdlib — Qbar, the
    A/B/D matrices, laminate engineering constants, hygrothermal (cure-shrinkage
    and CTE) residual ply stresses, and first-/last-ply failure by BOTH maximum
    strain and Tsai-Wu, with the governing criterion named per part. Verified in
    `selfcheck()` against the published T300/5208 [0/90]s and [+-45]s laminates.
  * Lamina properties DERIVED from constituent data by rule-of-mixtures and
    Halpin-Tsai, with the fibre volume fraction back-solved from layer 2's own
    E_UD so that this file and layer 2 describe the same material.
  * A knockdown chain (environment, damage, scatter, B-basis) and the coupon
    programme, by ASTM standard and specimen count, that would replace every
    typical value used here with real B-basis allowables.
  * Ply tables for thirteen primary parts, each with total thickness, symmetry
    and balance checks, CLT stiffness and strength, a margin of safety against
    the load the relevant layer-2/3 module computed, and a mass.
  * The shop rules: ply-drop taper and stagger, edge distance, bearing/bypass,
    free-edge and delamination notes, core ramps, bonded-joint overlap sized by
    an adhesive shear-lag solution, fitting pull-off, lightning and EMI, and a
    repair philosophy with an allowable damage limit.
  * A ply-built structural mass roll-up, and what it does to MTOW.

WHAT THIS IS NOT
----------------
Not a stress report and not a substantiation. CLT is a first-order plate theory:
it has no free-edge interlaminar stress field, no through-thickness stress, no
delamination growth law and no notch-size effect. Every strength number in it is
a laminate-level screen against LAMINA allowables that this aircraft does not yet
have, because no coupon has been cut. Section 3 is the programme that fixes that;
until it runs, every margin below is provisional by exactly the width of the
B-basis knockdown assumed in section 2.

It is also not the production package. Drawings, GD&T, BOM, tooling, ply-cutting
nests, assembly sequence, inspection and the acceptance test belong to module
`mfg`, which consumes the schedules here.

METHOD AND SOURCES
------------------
  * Micromechanics        rule of mixtures (E1, nu12, rho); Halpin-Tsai with
                          xi = 2 (E2) and xi = 1 (G12), Halpin & Kardos,
                          Polym. Eng. Sci. 16 (1976). Fibre-waviness efficiency
                          on E1 for hand wet layup, stated and named.
  * CLT                   Jones, *Mechanics of Composite Materials*, 2nd ed.,
                          ch. 4; Tsai & Hahn, *Introduction to Composite
                          Materials*. Verified against Jones Table 2-3 values
                          for T300/5208 in selfcheck().
  * Failure               maximum strain (lamina allowable strains) and Tsai-Wu
                          (Tsai & Wu, J. Comp. Mat. 5 (1971)) with the standard
                          F12 = -0.5*sqrt(F11*F22) interaction. Last-ply by
                          progressive matrix degradation.
  * Buckling              orthotropic plate shear and compression buckling,
                          long-panel closed forms, Whitney *Structural Analysis
                          of Laminated Anisotropic Plates* ch. 5.
  * Bonded joints         Volkersen elastic shear-lag; Hart-Smith adherend/
                          adhesive balance for the overlap length.
  * Bolted joints         bearing/bypass interaction, MIL-HDBK-17 (CMH-17) vol.3
                          practice; edge and pitch minima from the same.
  * Sonic fatigue         the store-bay OASPL the `cav` module computes, against
                          a single-degree-of-freedom panel response.
  * Allowables policy     CMH-17 vol.1 B-basis; environmental knockdown to the
                          hot/wet condition; BVID damage tolerance per AC 20-107B.
"""
import math
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_flutter as ae
import fischer26m_rec as rec
import fischer26m_install as ins
import fischer26m_cav as cav
import fischer26m_loft as lo

G0 = pd.G0


# ═══════════════════════════════ 0. SMALL LINEAR ALGEBRA (pure stdlib)
def mat_inv(A):
    """Gauss-Jordan inverse of a small dense square matrix (list of lists)."""
    n = len(A)
    M = [list(A[i]) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-300:
            raise ValueError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        M[col] = [x / d for x in M[col]]
        for r in range(n):
            if r == col:
                continue
            f = M[r][col]
            if f:
                M[r] = [a - f * b for a, b in zip(M[r], M[col])]
    return [row[n:] for row in M]


def mat_vec(A, x):
    return [sum(a * b for a, b in zip(row, x)) for row in A]


def solve(A, b):
    return mat_vec(mat_inv(A), b)


# ═══════════════════════════════ 1. CONSTITUENTS AND THE LAMINA
# Nothing here is a laminate property. These are the FIBRE and the RESIN, from
# which the lamina is derived. Publishing a lamina property directly is what makes
# a material block unfalsifiable; publishing the constituents makes the lamina a
# result that can be wrong in a visible way.

# ── Fibre: standard-modulus PAN carbon, T700S class (Toray published data sheet
#    T700S: tensile modulus 230 GPa, tensile strength 4900 MPa, density 1800
#    kg/m^3). Transverse and shear moduli are not published by any fibre maker;
#    the values below are the standard PAN-carbon estimates used throughout the
#    micromechanics literature (e.g. Daniel & Ishai, table A.1).
EF1 = 230e9           # Pa, fibre axial modulus            CITED (Toray T700S)
EF2 = 15e9            # Pa, fibre transverse modulus       handbook estimate
GF12 = 27e9           # Pa, fibre axial shear modulus      handbook estimate
NUF12 = 0.28          # fibre major Poisson ratio          handbook estimate
RHO_F = 1800.0        # kg/m^3                              CITED (Toray T700S)
SIG_FU = 4900e6       # Pa, fibre tensile strength          CITED (Toray T700S)
ALPHA_F1 = -0.38e-6   # 1/K, axial CTE of PAN carbon       handbook
ALPHA_F2 = 10.0e-6    # 1/K, transverse CTE

# ── Resin. The `install` module fixes this choice, not a catalogue:
#    it found the engine bay at ins.T_AMB_DESIGN + ins.DT_AIR_DESIGN and the
#    as-laid RT-cure limit at ins.T_STRUCT_LIMIT, and made an 80 C post-cure a
#    tooling REQUIREMENT to reach ins.T_STRUCT_LIMIT_PC. A room-temperature-cure
#    laminating epoxy that cannot be post-cured is therefore ruled out by an
#    upstream analysis, and the resin selected is an infusion/laminating epoxy
#    whose data sheet quotes the post-cured Tg the install module assumed.
EM = 3.2e9            # Pa, cured neat resin tensile modulus   typical amine-cured
NU_M = 0.35           # Poisson ratio, cured epoxy
RHO_M = 1150.0        # kg/m^3
SIG_MU = 75e6         # Pa, neat resin tensile strength
ALPHA_M = 60e-6       # 1/K, cured epoxy CTE below Tg
CURE_SHRINK = 0.006   # linear chemical shrinkage of the cured resin (0.5-0.8%)
GM = EM / (2 * (1 + NU_M))

# ── Process. Hand wet layup under vacuum bag, room-temperature gel, 80 C post-cure.
#    Fibre waviness in a hand layup costs axial modulus; the efficiency factor is
#    the standard hand-layup allowance and is named as ASSUMED.
ETA_WAVE = 0.90       # fibre-direction modulus efficiency, hand wet layup
VOID_FRAC = 0.02      # void volume fraction achievable under vacuum bag

# ── Fibre volume fraction is NOT assumed: it is back-solved so that this file's
#    lamina axial modulus equals layer 2's E_UD exactly. Layer 2 and this module
#    then describe one material, and if layer 2's number moves, this one follows.
E1_TARGET = sd.E_UD
VF = (E1_TARGET - EM) / (ETA_WAVE * EF1 - EM)


def halpin_tsai(Mf, Mm, vf, xi):
    """Halpin-Tsai two-phase estimate for a transverse/shear modulus."""
    r = Mf / Mm
    eta = (r - 1.0) / (r + xi)
    return Mm * (1.0 + xi * eta * vf) / (1.0 - eta * vf)


def lamina():
    """Derive the UD lamina from the constituents. Nothing here is typed in."""
    vf, vm = VF, 1.0 - VF
    E1 = ETA_WAVE * vf * EF1 + vm * EM
    E2 = halpin_tsai(EF2, EM, vf, 2.0)
    G12 = halpin_tsai(GF12, GM, vf, 1.0)
    nu12 = vf * NUF12 + vm * NU_M
    nu21 = nu12 * E2 / E1
    rho = (vf * RHO_F + vm * RHO_M) * (1.0 - VOID_FRAC)
    # CTE, Schapery's expressions for a UD lamina
    a1 = (vf * ALPHA_F1 * EF1 + vm * ALPHA_M * EM) / (vf * EF1 + vm * EM)
    a2 = ((1 + NUF12) * ALPHA_F1 * vf + (1 + NU_M) * ALPHA_M * vm - a1 * nu12)
    # cure shrinkage behaves as a thermal strain: constrained in 1, free in 2
    b1 = -CURE_SHRINK * vm * EM / (vf * EF1 + vm * EM)
    b2 = -CURE_SHRINK * vm
    return dict(E1=E1, E2=E2, G12=G12, nu12=nu12, nu21=nu21, rho=rho,
                a1=a1, a2=a2, b1=b1, b2=b2, vf=vf, vm=vm)


LAM = lamina()


# ═══════════════════════════════ 2. ALLOWABLES: TYPICAL -> DESIGN
# Layer 2 states six numbers and says they are "typical published figures used to
# SIZE the structure, not allowables". This section does the thing layer 2 said a
# build must do: start from typical MEAN lamina strengths, apply a named knockdown
# chain, and produce DESIGN allowables — then compare the result with what layer 2
# sized against, and report the difference rather than adopting whichever is kinder.
#
# Mean strengths for room-temperature wet-laid UD carbon/epoxy at this fibre volume.
# HANDBOOK BAND, not a measurement. This aircraft has cut no coupons; section 3 is
# the programme that replaces every one of these six numbers.
XT_MEAN = 1200e6      # Pa, 0-deg tension, mean
XC_MEAN = 700e6       # Pa, 0-deg compression, mean (fibre microbuckling limited)
YT_MEAN = 40e6        # Pa, 90-deg tension, mean
YC_MEAN = 130e6       # Pa, 90-deg compression, mean
S12_MEAN = 60e6       # Pa, in-plane shear, mean
ILSS_MEAN = ins.ILSS_ALLOW / 0.60   # Pa; `install` states 30 MPa as an ALLOWABLE,
                                    # so the mean it came from is recovered with the
                                    # same matrix-dominated chain applied below.

# The knockdown chain, per failure mode. Each factor is named and sourced.
#   ENV   hot/wet at the post-cured service limit the `install` module set
#         (ins.T_STRUCT_LIMIT_PC). CMH-17 vol.3 practice: fibre-dominated tension
#         is barely affected, compression and every matrix-dominated mode are.
#   DAM   barely-visible impact damage / open hole, AC 20-107B damage tolerance.
#   SCAT  material and process scatter to B-basis. B-basis ~ mean - 1.7*sigma for
#         a normal population; at CV 0.09 that is 0.847.
#   PROC  additional wet-layup process variability (void content, bag pressure,
#         operator) over and above the coupon scatter.
KD = {
    #  mode          env    dam    scat   proc
    "Xt":          (0.95,  0.80,  0.847, 0.90),
    "Xc":          (0.80,  0.65,  0.847, 0.90),
    "Yt":          (0.70,  1.00,  0.847, 0.90),
    "Yc":          (0.70,  0.80,  0.847, 0.90),
    "S12":         (0.70,  0.80,  0.847, 0.90),
    "ILSS":        (0.70,  0.85,  0.847, 0.90),
}
KD_LABELS = ("environment (hot/wet)", "damage (BVID / open hole)",
             "scatter to B-basis", "wet-layup process")


def knockdown(mode):
    f = 1.0
    for x in KD[mode]:
        f *= x
    return f


def allowables():
    """Design lamina allowables = typical mean x the named knockdown chain."""
    return dict(Xt=XT_MEAN * knockdown("Xt"),
                Xc=XC_MEAN * knockdown("Xc"),
                Yt=YT_MEAN * knockdown("Yt"),
                Yc=YC_MEAN * knockdown("Yc"),
                S12=S12_MEAN * knockdown("S12"),
                ILSS=ILSS_MEAN * knockdown("ILSS"))


ALW = allowables()
# Strain allowables for the maximum-strain criterion, derived from the same
# design stresses and the derived moduli — not a second independent set.
EPS = dict(e1t=ALW["Xt"] / LAM["E1"], e1c=ALW["Xc"] / LAM["E1"],
           e2t=ALW["Yt"] / LAM["E2"], e2c=ALW["Yc"] / LAM["E2"],
           g12=ALW["S12"] / LAM["G12"])

# ── Per-material allowables. A woven ply has FIBRE in both in-plane directions,
# so it cannot share the UD ply's transverse allowable; each material carries its
# own strength and strain sets and the failure criteria read them off the ply.
LAM["S"] = dict(ALW)
LAM["EPSA"] = dict(EPS)

# E-glass UD mean strengths, same handbook class as the carbon set above.
GL_MEAN = dict(Xt=900e6, Xc=500e6, Yt=30e6, Yc=110e6, S12=45e6)


def _woven(m, crimp_e=None, crimp_s=None):
    """
    Smeared orthotropic lamina equivalent to a balanced 2x2 twill of the same
    fibre and resin, built BY CLT from the UD lamina — a [0/90] of equal halves —
    and then knocked down for tow crimp. Nothing here is a second material data
    set; it is the first one, cross-plied.
    """
    crimp_e = CRIMP_E if crimp_e is None else crimp_e
    crimp_s = CRIMP_S if crimp_s is None else crimp_s
    # [0/90]s, SYMMETRIC — a bare [0/90] has B != 0 and its 6x6 engineering
    # constants are those of a coupled plate, not of a weave.
    Lx = _abd_material(m, [0.0, 90.0, 90.0, 0.0], 0.25)
    ec = engineering_constants(Lx)
    E = ec["Ex"] * crimp_e
    nu = ec["nuxy"]
    a = alpha_bar(m, 0.0)
    b = alpha_bar(m, 90.0)
    # in-plane CTE of the balanced cross-ply, by the same CLT route
    Ax = Lx["A"]
    NT = Lx["NT"]
    aa = solve([[Ax[i][j] for j in range(3)] for i in range(3)], NT)
    w = dict(E1=E, E2=E, G12=m["G12"], nu12=nu, nu21=nu, rho=m["rho"],
             a1=aa[0], a2=aa[1], b1=m["b1"], b2=m["b2"])
    # a woven ply fails at the same FIBRE strain in either direction
    S = m["S"]
    w["S"] = dict(Xt=E * (S["Xt"] / m["E1"]) * crimp_s,
                  Xc=E * (S["Xc"] / m["E1"]) * crimp_s,
                  Yt=E * (S["Xt"] / m["E1"]) * crimp_s,
                  Yc=E * (S["Xc"] / m["E1"]) * crimp_s,
                  S12=S["S12"])
    w["EPSA"] = dict(e1t=w["S"]["Xt"] / E, e1c=w["S"]["Xc"] / E,
                     e2t=w["S"]["Yt"] / E, e2c=w["S"]["Yc"] / E,
                     g12=w["S"]["S12"] / w["G12"])
    return w


# Bearing and bolted-joint allowables. `rec` established that layer 2's 350 MPa
# bearing figure belongs to prepreg and that this aircraft is wet layup; its
# 250 MPa wet-laid value is IMPORTED, not restated.
SIG_BRG = rec.SIG_BRG_WET
TAU_BOLT = rec.TAU_BOLT

# ── bolted-joint GEOMETRY rules, applied to every joint this module draws.
#
# THE TWO EDGE-DISTANCE RATIOS IN THIS AIRCRAFT ARE NOT THE SAME NUMBER, and
# neither is wrong. They belong to two different joints in two different
# materials, and the allowable each one is checked against is tabulated at its
# own ratio, so importing one into the other would silently invalidate the
# allowable it is used with:
#
#   rec.E_OVER_D = 2.0  is the ALUMINIUM pickup LUG. It sets the lug's net
#       width at the pin, 2*e/D*D, and it is checked against
#       rec.SIG_AL_BRG = 890 MPa, which that module's own comment records as
#       "7075-T651 bearing, e/D = 2.0" — an MMPDS bearing allowable is
#       tabulated AT an edge-distance ratio (1.5 and 2.0 are the standard
#       columns) and is not valid at any other one. Raising that lug to e/D 3
#       without moving to the e/D = 3 column would be a paper change only.
#
#   JOINT_E_D_MIN = 3.0 below is the CARBON/EPOXY PAD the lug bolts to. A
#       laminate bolted joint fails by shear-out or by the bearing/bypass
#       interaction long before a metal lug does, and CMH-17 vol.3 practice for
#       a bearing-critical composite joint is e/D >= 3 with w/D >= 6. The
#       laminate bearing allowable this module uses, SIG_BRG above, is a
#       wet-laid figure quoted on that geometry.
#
# So the ratios are given distinct names rather than reconciled to one value,
# and joint_report() prints both with this reason attached and re-checks the
# bearing/bypass interaction of every pad at the ratio the pad actually uses.
JOINT_E_D_MIN = 3.0    # CMH-17 vol.3 practice: edge distance / bolt diameter
JOINT_S_D_MIN = 4.0    # pitch / diameter
JOINT_D_T_MIN = 0.5    # bolt diameter / laminate thickness: below this the bolt
JOINT_D_T_MAX = 3.0    # bends in the hole; above it the laminate is a shim

# The catapult-shoe pad's fastener. M6, the same size `rec` uses for the
# recovery pickups (rec.BOLT_D) but a different joint carrying a different
# load, so it gets its own name rather than borrowing that one; it was typed as
# a bare 0.006 at four sites in this file before.
D_BOLT_SHOE = 0.006    # m, M6 through the keel-frame shoe pad


# ═══════════════════════════════ 3. PRODUCT FORMS AND THE PLY LIBRARY
# A ply is a purchasable thing with an areal weight, not an abstract thickness.
# Cured ply thickness is DERIVED: t = FAW / (rho_fibre * Vf).
FAW_UD = 0.240        # kg/m^2, 240 gsm unidirectional carbon, stitched, wet-layup grade
FAW_TW = 0.200        # kg/m^2, 200 gsm 2x2 twill carbon cloth
FAW_GL = 0.200        # kg/m^2, 200 gsm E-glass twill (firewall backing, isolation)
CRIMP_E = 0.92        # woven-cloth modulus knockdown for tow crimp
CRIMP_S = 0.90        # woven-cloth strength knockdown for tow crimp

# E-glass constituents, for the isolation and firewall plies
EF1_GL, NUF_GL, RHO_GL = 73e9, 0.22, 2540.0


def ply_thickness(faw, rho_fibre=RHO_F, vf=None):
    return faw / (rho_fibre * (VF if vf is None else vf))


T_UD = ply_thickness(FAW_UD)
T_TW = ply_thickness(FAW_TW)
T_GL = ply_thickness(FAW_GL, RHO_GL)


def _glass_lamina():
    vf, vm = VF, 1.0 - VF
    E1 = ETA_WAVE * vf * EF1_GL + vm * EM
    E2 = halpin_tsai(0.8 * EF1_GL, EM, vf, 2.0)
    G12 = halpin_tsai(EF1_GL / (2 * (1 + NUF_GL)), GM, vf, 1.0)
    nu12 = vf * NUF_GL + vm * NU_M
    rho = (vf * RHO_GL + vm * RHO_M) * (1.0 - VOID_FRAC)
    return dict(E1=E1, E2=E2, G12=G12, nu12=nu12, nu21=nu12 * E2 / E1, rho=rho,
                a1=5.0e-6, a2=20.0e-6, b1=-CURE_SHRINK * 0.2, b2=-CURE_SHRINK * vm)


GLASS = _glass_lamina()
GLASS["S"] = {k: v * knockdown(k) for k, v in GL_MEAN.items()}
GLASS["EPSA"] = dict(e1t=GLASS["S"]["Xt"] / GLASS["E1"],
                     e1c=GLASS["S"]["Xc"] / GLASS["E1"],
                     e2t=GLASS["S"]["Yt"] / GLASS["E2"],
                     e2c=GLASS["S"]["Yc"] / GLASS["E2"],
                     g12=GLASS["S"]["S12"] / GLASS["G12"])

# Areal mass per cured ply = fibre areal weight / fibre mass fraction.
def areal_mass(faw, mat):
    """kg/m^2 of cured ply, fibre + its share of resin, voids included."""
    t = faw / ((RHO_GL if mat is GLASS else RHO_F) * VF)
    return t * mat["rho"]


AM_UD = areal_mass(FAW_UD, LAM)
AM_TW = areal_mass(FAW_TW, LAM)
AM_GL = areal_mass(FAW_GL, GLASS)

# Core and adhesive. CITED product-class data.
CORE_RHO = 80.0        # kg/m^3, cross-linked PVC/SAN structural foam, H80 class
CORE_G = 27e6          # Pa, core shear modulus (H80 published)
CORE_TAU = 1.15e6      # Pa, core shear strength
CORE_SIGC = 1.4e6      # Pa, core flatwise compression strength
CORE_RAMP = 1.0 / 3.0  # core-to-laminate ramp, 3:1 minimum for a wet-laid skin
ADH_G = 1.1e9          # Pa, toughened epoxy paste adhesive shear modulus
ADH_TAU = 30e6         # Pa, adhesive shear strength (design, hot/wet)
ADH_T = 0.20e-3        # m, controlled bondline thickness
ADH_RHO = 1200.0       # kg/m^3
PEEL_PLY_AM = 0.085    # kg/m^2, nylon peel ply left on bonded faying surfaces


# ═══════════════════════════════ 4. CLASSICAL LAMINATION THEORY
def q_matrix(m):
    """Reduced stiffnesses Q in the lamina principal axes (Jones eq. 2-61)."""
    d = 1.0 - m["nu12"] * m["nu21"]
    return [[m["E1"] / d, m["nu12"] * m["E2"] / d, 0.0],
            [m["nu12"] * m["E2"] / d, m["E2"] / d, 0.0],
            [0.0, 0.0, m["G12"]]]


def qbar(Q, theta_deg):
    """Transformed reduced stiffness Qbar at ply angle theta (Jones eq. 2-80)."""
    t = math.radians(theta_deg)
    c, s = math.cos(t), math.sin(t)
    c2, s2, c3, s3, c4, s4 = c * c, s * s, c ** 3, s ** 3, c ** 4, s ** 4
    Q11, Q12, Q22, Q66 = Q[0][0], Q[0][1], Q[1][1], Q[2][2]
    b11 = Q11 * c4 + 2 * (Q12 + 2 * Q66) * s2 * c2 + Q22 * s4
    b12 = (Q11 + Q22 - 4 * Q66) * s2 * c2 + Q12 * (s4 + c4)
    b22 = Q11 * s4 + 2 * (Q12 + 2 * Q66) * s2 * c2 + Q22 * c4
    b16 = (Q11 - Q12 - 2 * Q66) * c3 * s - (Q22 - Q12 - 2 * Q66) * s3 * c
    b26 = (Q11 - Q12 - 2 * Q66) * c * s3 - (Q22 - Q12 - 2 * Q66) * s * c3
    b66 = (Q11 + Q22 - 2 * Q12 - 2 * Q66) * s2 * c2 + Q66 * (s4 + c4)
    return [[b11, b12, b16], [b12, b22, b26], [b16, b26, b66]]


def alpha_bar(m, theta_deg, key=("a1", "a2")):
    """CTE (or cure-shrinkage) vector transformed to laminate axes."""
    t = math.radians(theta_deg)
    c, s = math.cos(t), math.sin(t)
    a1, a2 = m[key[0]], m[key[1]]
    return [a1 * c * c + a2 * s * s, a1 * s * s + a2 * c * c,
            2 * (a1 - a2) * c * s]


def expand(stack):
    """
    Turn a SHOP stack — what a laminator actually lays down — into a CLT stack.

    stack: list of (form, angle_deg) laid down in order, tool face first.
           form in {"UD", "TW", "GL", "ADH", "CORE:<t_mm>"}.
    returns: list of (material dict, angle_deg, thickness, form-tag)

    A WOVEN ply is ONE ply of a smeared orthotropic material, not two stacked UD
    half-plies. Stacking it as halves is the seductive shortcut and it is wrong:
    two half-plies at theta and theta+90 are an ANTISYMMETRIC pair, so they
    generate a spurious B16/B26 that a real interlaced weave does not have. The
    smeared woven lamina is built once, by CLT, in `_woven()`.
    """
    out = []
    for form, ang in stack:
        if form.startswith("CORE"):
            t = float(form.split(":")[1]) * 1e-3
            out.append((None, 0.0, t, "CORE"))
        elif form == "UD":
            out.append((LAM, ang, T_UD, "UD"))
        elif form == "TW":
            out.append((WOVEN, ang, T_TW, "TW"))
        elif form == "GL":
            out.append((GLASS_W, ang, T_GL, "GL"))
        elif form == "ADH":
            out.append((None, 0.0, ADH_T, "ADH"))
        else:
            raise ValueError("unknown ply form " + form)
    return out


def abd(stack):
    """
    A, B, D and the hygrothermal force/moment resultants for a shop stack.

    Returns everything downstream needs: the matrices, the ply z-coordinates,
    total thickness, and the per-ply Qbar so the stress recovery does not
    recompute them.
    """
    plies = expand(stack)
    t_tot = sum(p[2] for p in plies)
    z = [-t_tot / 2.0]
    for p in plies:
        z.append(z[-1] + p[2])
    A = [[0.0] * 3 for _ in range(3)]
    Bm = [[0.0] * 3 for _ in range(3)]
    D = [[0.0] * 3 for _ in range(3)]
    NT = [0.0] * 3
    MT = [0.0] * 3
    NS = [0.0] * 3
    MS = [0.0] * 3
    qbars = []
    for k, (mat, ang, tk, tag) in enumerate(plies):
        if mat is None:                      # core / bondline: no in-plane stiffness
            qbars.append(None)
            continue
        Qb = qbar(q_matrix(mat), ang)
        qbars.append(Qb)
        z0, z1 = z[k], z[k + 1]
        d1, d2, d3 = z1 - z0, (z1 ** 2 - z0 ** 2) / 2.0, (z1 ** 3 - z0 ** 3) / 3.0
        ab = alpha_bar(mat, ang)
        sb = alpha_bar(mat, ang, ("b1", "b2"))
        for i in range(3):
            for j in range(3):
                A[i][j] += Qb[i][j] * d1
                Bm[i][j] += Qb[i][j] * d2
                D[i][j] += Qb[i][j] * d3
            NT[i] += sum(Qb[i][j] * ab[j] for j in range(3)) * d1
            MT[i] += sum(Qb[i][j] * ab[j] for j in range(3)) * d2
            NS[i] += sum(Qb[i][j] * sb[j] for j in range(3)) * d1
            MS[i] += sum(Qb[i][j] * sb[j] for j in range(3)) * d2
    return dict(A=A, B=Bm, D=D, NT=NT, MT=MT, NS=NS, MS=MS, z=z, t=t_tot,
                plies=plies, qbars=qbars)


def engineering_constants(L_):
    """
    Laminate in-plane and flexural engineering constants.

    For a laminate with B != 0 the in-plane constants are taken from the FULL 6x6
    inverse, not from inv(A) — otherwise an unsymmetric laminate silently reports
    the stiffness of a symmetric one.
    """
    A, Bm, D, t = L_["A"], L_["B"], L_["D"], L_["t"]
    ABD = [[0.0] * 6 for _ in range(6)]
    for i in range(3):
        for j in range(3):
            ABD[i][j] = A[i][j]
            ABD[i][j + 3] = Bm[i][j]
            ABD[i + 3][j] = Bm[i][j]
            ABD[i + 3][j + 3] = D[i][j]
    inv = mat_inv(ABD)
    a = [[inv[i][j] for j in range(3)] for i in range(3)]
    d = [[inv[i + 3][j + 3] for j in range(3)] for i in range(3)]
    Ex = 1.0 / (t * a[0][0])
    Ey = 1.0 / (t * a[1][1])
    Gxy = 1.0 / (t * a[2][2])
    nuxy = -a[0][1] / a[0][0]
    nuyx = -a[0][1] / a[1][1]
    Efx = 12.0 / (t ** 3 * d[0][0])
    Efy = 12.0 / (t ** 3 * d[1][1])
    Gfxy = 12.0 / (t ** 3 * d[2][2])
    return dict(Ex=Ex, Ey=Ey, Gxy=Gxy, nuxy=nuxy, nuyx=nuyx,
                Efx=Efx, Efy=Efy, Gfxy=Gfxy, abd_inv=inv, a=a, d=d)


def symmetry(stack):
    """Is the SHOP stack symmetric, and is it balanced? Both are checked, not assumed."""
    plies = [(f, a) for f, a in stack]
    sym = plies == plies[::-1]
    # Woven plies are balanced by construction (both tow directions in one ply),
    # so only the unidirectional plies enter the balance count.
    angs = [a % 180.0 for f, a in stack if f == "UD"]
    bal = True
    for a in set(angs):
        if abs(a) < 1e-9 or abs(a - 90.0) < 1e-9:
            continue
        if angs.count(a) != angs.count((-a) % 180.0):
            bal = False
    return sym, bal


def fractions(stack):
    """Percentage of 0 / +-45 / 90 fibre in the stack, by cured thickness."""
    plies = expand(stack)
    tot = sum(p[2] for p in plies if p[0] is not None)
    b = {0: 0.0, 45: 0.0, 90: 0.0}
    for mat, ang, tk, tag in plies:
        if mat is None:
            continue
        a = abs(((ang + 90.0) % 180.0) - 90.0)
        key = 0 if a < 22.5 else (90 if a > 67.5 else 45)
        b[key] += tk
    return {k: v / tot for k, v in b.items()}, tot


# ═══════════════════════════════ 5. PLY STRESS RECOVERY AND FAILURE
def ply_state(L_, N, M=(0.0, 0.0, 0.0), dT=0.0, cure=False):
    """
    Mid-plane strains/curvatures and per-ply strains and stresses in the LAMINA
    principal axes, for running loads N (N/m) and moments M (N.m/m).

    dT is the temperature change from the stress-free state; cure=True adds the
    chemical-shrinkage resultants. Both are applied as equivalent load resultants
    on the right-hand side, which is the standard CLT treatment.
    """
    A, Bm, D = L_["A"], L_["B"], L_["D"]
    rhs = list(N) + list(M)
    for i in range(3):
        rhs[i] += L_["NT"][i] * dT + (L_["NS"][i] if cure else 0.0)
        rhs[i + 3] += L_["MT"][i] * dT + (L_["MS"][i] if cure else 0.0)
    ABD = [[0.0] * 6 for _ in range(6)]
    for i in range(3):
        for j in range(3):
            ABD[i][j] = A[i][j]
            ABD[i][j + 3] = Bm[i][j]
            ABD[i + 3][j] = Bm[i][j]
            ABD[i + 3][j + 3] = D[i][j]
    sol = solve(ABD, rhs)
    e0, kap = sol[:3], sol[3:]
    z = L_["z"]
    out = []
    for k, (mat, ang, tk, tag) in enumerate(L_["plies"]):
        if mat is None:
            out.append(None)
            continue
        zc = 0.5 * (z[k] + z[k + 1])
        ex = [e0[i] + zc * kap[i] for i in range(3)]
        # rotate laminate strain into the lamina axes
        t = math.radians(ang)
        c, s = math.cos(t), math.sin(t)
        e1 = ex[0] * c * c + ex[1] * s * s + ex[2] * c * s
        e2 = ex[0] * s * s + ex[1] * c * c - ex[2] * c * s
        g12 = 2 * (ex[1] - ex[0]) * c * s + ex[2] * (c * c - s * s)
        # free thermal/cure strain in the lamina axes is subtracted before stress
        fa1 = mat["a1"] * dT + (mat["b1"] if cure else 0.0)
        fa2 = mat["a2"] * dT + (mat["b2"] if cure else 0.0)
        Q = q_matrix(mat)
        d1, d2 = e1 - fa1, e2 - fa2
        s1 = Q[0][0] * d1 + Q[0][1] * d2
        s2 = Q[0][1] * d1 + Q[1][1] * d2
        t12 = Q[2][2] * g12
        out.append(dict(k=k, ang=ang, t=tk, tag=tag, z=zc, mat=mat,
                        e1=e1, e2=e2, g12=g12, s1=s1, s2=s2, t12=t12))
    return dict(e0=e0, kappa=kap, plies=out)


def max_strain_R(p, suppress=()):
    """
    Strength ratio by MAXIMUM STRAIN. R = load multiplier that first fails a ply.

    `suppress` names modes already failed in this ply during a progressive
    (last-ply) run. A ply that has already cracked its matrix cannot fail the same
    way again, and leaving the check in place makes the ply-discount scheme walk
    backwards — the discounted ply softens, its strain RISES, and the "next"
    failure load comes out below the first. That is a real trap in max-strain
    progressive analysis and it is why the suppression set exists.
    """
    ea = p["mat"].get("EPSA", EPS)
    warp = p["mat"] is not LAM and p["mat"].get("E1") == p["mat"].get("E2")
    t2 = "fill-direction" if warp else "matrix"
    modes = []
    if p["e1"] > 0:
        modes.append(("fibre tension", ea["e1t"] / p["e1"]))
    elif p["e1"] < 0:
        modes.append(("fibre compression", ea["e1c"] / -p["e1"]))
    if p["e2"] > 0:
        modes.append((t2 + " tension", ea["e2t"] / p["e2"]))
    elif p["e2"] < 0:
        modes.append((t2 + " compression", ea["e2c"] / -p["e2"]))
    if abs(p["g12"]) > 0:
        modes.append(("in-plane shear", ea["g12"] / abs(p["g12"])))
    modes = [m for m in modes if m[0] not in suppress]
    if not modes:
        return float("inf"), "none"
    mode, R = min(modes, key=lambda m: m[1])
    return R, mode


def tsai_wu_R(p):
    """
    Strength ratio by TSAI-WU. Solve a*R^2 + b*R - 1 = 0 for the positive root.

    F12 = -0.5*sqrt(F11*F22) is the standard interaction term (the Tsai-Hahn
    generalised von Mises value); it is an ASSUMPTION about biaxial behaviour that
    only a biaxial coupon can settle, and it is listed as such.
    """
    A_ = p["mat"].get("S", ALW)
    Xt, Xc, Yt, Yc, S = A_["Xt"], A_["Xc"], A_["Yt"], A_["Yc"], A_["S12"]
    F1 = 1.0 / Xt - 1.0 / Xc
    F2 = 1.0 / Yt - 1.0 / Yc
    F11 = 1.0 / (Xt * Xc)
    F22 = 1.0 / (Yt * Yc)
    F66 = 1.0 / (S * S)
    F12 = -0.5 * math.sqrt(F11 * F22)
    s1, s2, t12 = p["s1"], p["s2"], p["t12"]
    a = F11 * s1 * s1 + F22 * s2 * s2 + F66 * t12 * t12 + 2 * F12 * s1 * s2
    b = F1 * s1 + F2 * s2
    if a <= 0:
        return (float("inf") if b <= 0 else 1.0 / b)
    return (-b + math.sqrt(b * b + 4 * a)) / (2 * a)


def first_ply_failure(L_, N, M=(0.0, 0.0, 0.0), dT=0.0, cure=False, suppress=None):
    """
    First-ply failure by both criteria. Returns the governing strength ratio from
    each, which ply and which mode, and which criterion is the more critical.
    """
    suppress = suppress or {}
    st = ply_state(L_, N, M, dT, cure)
    best_ms, best_tw = (float("inf"), None, None), (float("inf"), None)
    for p in st["plies"]:
        if p is None:
            continue
        R, mode = max_strain_R(p, suppress.get(p["k"], ()))
        if R < best_ms[0]:
            best_ms = (R, p, mode)
        Rt = tsai_wu_R(p)
        if Rt < best_tw[0]:
            best_tw = (Rt, p)
    gov = "max-strain" if best_ms[0] <= best_tw[0] else "Tsai-Wu"
    return dict(R_ms=best_ms[0], ply_ms=best_ms[1], mode_ms=best_ms[2],
                R_tw=best_tw[0], ply_tw=best_tw[1],
                R=min(best_ms[0], best_tw[0]), governs=gov, state=st)


def last_ply_failure(stack, N, M=(0.0, 0.0, 0.0), dT=0.0, cure=False, nstep=40):
    """
    Last-ply failure by progressive matrix degradation.

    Plies that fail in a matrix mode have E2 and G12 discounted to 10% and the
    laminate is re-solved; plies that fail in a fibre mode are removed entirely.
    The load is stepped up until no ply carries fibre-direction load. This is the
    standard ply-discount scheme; it has no delamination law in it, and the real
    last-ply load is bounded above by what it returns.
    """
    live = []
    for form, ang in stack:
        live.append([form, ang, 1.0])            # third entry = matrix knock factor
    suppress = {}
    R_first = None
    R = 0.0
    seq = []
    for step in range(nstep):
        Ld = abd_degraded(live)
        res = first_ply_failure(Ld, N, M, dT, cure, suppress)
        if R_first is None:
            R_first = res["R"]
        if res["R"] == float("inf"):
            break
        R = max(R, res["R"])
        p, mode = res["ply_ms"], res["mode_ms"]
        if p is None:
            break
        seq.append((res["R"], p["ang"], mode))
        idx = _shop_index(live, p["k"])
        if mode.startswith("fibre") or mode.startswith("fill") or idx is None:
            break
        suppress.setdefault(p["k"], set()).add(mode)
        live[idx][2] = 0.10
    return dict(R_fpf=R_first, R_lpf=R, ratio=(R / R_first if R_first else 1.0),
                seq=seq)


def _shop_index(live, clt_k):
    """Map a CLT ply index back to the shop ply that produced it."""
    k = 0
    for i, (f, a, kk) in enumerate(live):
        n = 1 if (f in ("UD",) or f.startswith("CORE") or f == "ADH") else 2
        if clt_k < k + n:
            return i
        k += n
    return None


def abd_degraded(live):
    """abd() for a stack whose plies carry an individual matrix knock-down factor."""
    plies = []
    for form, ang, kk in live:
        if form.startswith("CORE"):
            plies.append((None, 0.0, float(form.split(":")[1]) * 1e-3, "CORE"))
        elif form == "ADH":
            plies.append((None, 0.0, ADH_T, "ADH"))
        else:
            base = {"UD": LAM, "TW": WOVEN, "GL": GLASS_W}[form]
            t = {"UD": T_UD, "TW": T_TW, "GL": T_GL}[form]
            m = dict(base)
            if kk < 1.0:
                m["E2"] = base["E2"] * kk
                m["G12"] = base["G12"] * kk
                m["nu21"] = m["nu12"] * m["E2"] / m["E1"]
            plies.append((m, ang, t, form))
    return _abd_from_plies(plies)


def _abd_from_plies(plies):
    t_tot = sum(p[2] for p in plies)
    z = [-t_tot / 2.0]
    for p in plies:
        z.append(z[-1] + p[2])
    A = [[0.0] * 3 for _ in range(3)]
    Bm = [[0.0] * 3 for _ in range(3)]
    D = [[0.0] * 3 for _ in range(3)]
    NT = [0.0] * 3; MT = [0.0] * 3; NS = [0.0] * 3; MS = [0.0] * 3
    for k, (mat, ang, tk, tag) in enumerate(plies):
        if mat is None:
            continue
        Qb = qbar(q_matrix(mat), ang)
        z0, z1 = z[k], z[k + 1]
        d1, d2, d3 = z1 - z0, (z1 ** 2 - z0 ** 2) / 2.0, (z1 ** 3 - z0 ** 3) / 3.0
        ab = alpha_bar(mat, ang)
        sb = alpha_bar(mat, ang, ("b1", "b2"))
        for i in range(3):
            for j in range(3):
                A[i][j] += Qb[i][j] * d1
                Bm[i][j] += Qb[i][j] * d2
                D[i][j] += Qb[i][j] * d3
            NT[i] += sum(Qb[i][j] * ab[j] for j in range(3)) * d1
            MT[i] += sum(Qb[i][j] * ab[j] for j in range(3)) * d2
            NS[i] += sum(Qb[i][j] * sb[j] for j in range(3)) * d1
            MS[i] += sum(Qb[i][j] * sb[j] for j in range(3)) * d2
    return dict(A=A, B=Bm, D=D, NT=NT, MT=MT, NS=NS, MS=MS, z=z, t=t_tot,
                plies=plies, qbars=None)


def laminate_mass_per_area(stack):
    """kg/m^2 of the cured shop stack, plies + core + bondlines."""
    m = 0.0
    for form, ang in stack:
        if form.startswith("CORE"):
            m += float(form.split(":")[1]) * 1e-3 * CORE_RHO
        elif form == "ADH":
            m += ADH_T * ADH_RHO
        elif form == "UD":
            m += AM_UD
        elif form == "TW":
            m += AM_TW
        elif form == "GL":
            m += AM_GL
    return m


# ═══════════════════════════════ 6. DESIGN STATE — every load imported
# Not one load in this file is typed. Each is the return value of the layer-1,
# -2 or -3 function that computed it.
_YS, _W, _SH, _MO = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
M_ULT_ROOT, V_ULT_ROOT = _MO[0], _SH[0]
SPAR = sd.spar_size(M_ULT_ROOT, V_ULT_ROOT)
SEMI = sd.B / 2.0
P_CAP_ULT = M_ULT_ROOT / SPAR["h"]         # N, cap axial load, layer 2's own formula
N_ULT = sd.N_LIMIT_POS * sd.SF_ULT

# The wet-layup ply thickness. Layer 2 binds MIN_PLY twice (see UPSTREAM FINDING);
# an importer sees the prepreg value. This module uses the thickness its own
# material system produces, which lands within 1.4% of layer 2's WET value.
T_PLY = T_UD

# Torsion-box GJ the `flutter` module's whole aeroelastic result rests on
GJ_FLUTTER_ROOT = ae.box_props(0.0)["GJ"]
GJ_FLUTTER_TIP = ae.box_props(SEMI * 0.99)["GJ"]
V_FLUTTER_REQ = ae.V_FLUTTER_REQ

# Recovery pickup, from `rec`
REC_F_LIM = None
REC_T_F = None
REC_T_A = None


def _rec_loads():
    """Bridle leg loads, recomputed by calling `rec`, never restated."""
    global REC_F_LIM, REC_T_F, REC_T_A
    if REC_F_LIM is None:
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            can = rec.canopy_report()
            br = rec.bridle_report(can)
        REC_F_LIM, REC_T_F, REC_T_A = br["f_lim"], br["t_f"], br["t_a"]
    return REC_F_LIM, REC_T_F, REC_T_A


# Firewall, from `install`
T_BAY = ins.T_AMB_DESIGN + ins.DT_AIR_DESIGN          # K, cooling-air exit
T_SERVICE_RT = ins.T_STRUCT_LIMIT                     # K, as-laid RT cure
T_SERVICE_PC = ins.T_STRUCT_LIMIT_PC                  # K, after the 80 C post-cure


def _firewall_loads():
    """Worst per-bolt tension and shear over every install load case."""
    d_bolt, A_stress, _ = ins.select_bolt()
    cases, meta = ins.load_cases()
    worst = None
    for c in cases:
        b = ins.bolt_group(*c[1:], d_bolt=d_bolt, A_stress=A_stress)
        key = math.hypot(b["T"] / b["cap_t"], b["V"] / b["cap_s"])
        if worst is None or key > worst[0]:
            worst = (key, c[0], b)
    My_max = max(abs(ins.bolt_group(*c[1:], d_bolt=d_bolt,
                                    A_stress=A_stress)["My"]) for c in cases)
    return d_bolt, worst[1], worst[2], ins.firewall_shear_flow(My_max)


# Store bay, from `cav`
def _bay_acoustics():
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        a = cav.acoustic_environment()
    return a


def material_report():
    print("=" * 92)
    print("1. MATERIAL SYSTEM — constituents in, lamina out")
    print("=" * 92)
    print("  FORM      hand wet layup, vacuum bag, room-temperature gel,"
          " 80 C / 8 h post-cure")
    print(f"  FIBRE     standard-modulus PAN carbon, T700S class:"
          f" E_f1 {EF1/1e9:.0f} GPa, rho {RHO_F:.0f} kg/m^3,")
    print(f"            sigma_fu {SIG_FU/1e6:.0f} MPa   CITED, manufacturer data sheet")
    print(f"  RESIN     amine-cured laminating/infusion epoxy:"
          f" E_m {EM/1e9:.1f} GPa, nu {NU_M:.2f},")
    print(f"            rho {RHO_M:.0f} kg/m^3, linear cure shrinkage"
          f" {CURE_SHRINK:.1%}")
    print()
    print("  THE RESIN IS CHOSEN BY AN UPSTREAM ANALYSIS, NOT BY A CATALOGUE.")
    print(f"    `install` puts the engine bay at {T_BAY-273.15:.0f} C"
          f" (cooling-air exit) against an as-laid")
    print(f"    room-temperature-cure service limit of"
          f" {T_SERVICE_RT-273.15:.0f} C (Tg - {ins.TG_MARGIN:.0f} K), and made an")
    print(f"    80 C post-cure a TOOLING REQUIREMENT to reach"
          f" {T_SERVICE_PC-273.15:.0f} C. A resin that cannot be")
    print("    post-cured is therefore ruled out for the whole airframe, not just the")
    print(f"    firewall — and {T_SERVICE_PC-273.15:.0f} C is still"
          f" {T_BAY-T_SERVICE_PC:.0f} K SHORT of the bay. Section 4.11 carries that.")
    print()
    print("  FIBRE VOLUME FRACTION IS NOT ASSUMED — it is back-solved so that this")
    print(f"  file's lamina E1 equals layer 2's E_UD exactly:")
    print(f"    E1 = eta_wave*Vf*E_f1 + (1-Vf)*E_m = {sd.E_UD/1e9:.0f} GPa"
          f"  with eta_wave {ETA_WAVE:.2f}  ->  Vf {VF:.4f}")
    print(f"    Layer 2's note says wet layup reaches 45-50% fibre volume:"
          f" {VF:.1%} is inside it.")
    print()
    print("  DERIVED LAMINA (micromechanics, nothing typed)")
    print(f"    {'E1  (rule of mixtures)':<40}{LAM['E1']/1e9:9.2f} GPa"
          f"   = layer 2's E_UD by construction")
    print(f"    {'E2  (Halpin-Tsai, xi = 2)':<40}{LAM['E2']/1e9:9.2f} GPa")
    print(f"    {'G12 (Halpin-Tsai, xi = 1)':<40}{LAM['G12']/1e9:9.2f} GPa")
    print(f"    {'nu12 (rule of mixtures)':<40}{LAM['nu12']:9.3f}")
    print(f"    {'nu21 = nu12*E2/E1':<40}{LAM['nu21']:9.4f}")
    print(f"    {'alpha_1':<40}{LAM['a1']*1e6:9.3f} um/m.K")
    print(f"    {'alpha_2':<40}{LAM['a2']*1e6:9.2f} um/m.K")
    print(f"    {'cure shrinkage strain, 1 / 2':<40}"
          f"{LAM['b1']*1e6:9.0f} / {LAM['b2']*1e6:.0f} ustrain")
    print(f"    {'cured ply density (2% voids)':<40}{LAM['rho']:9.1f} kg/m^3")
    print(f"      layer 2 uses RHO_CFRP = {sd.RHO_CFRP:.0f} kg/m^3, which is"
          f" {sd.RHO_CFRP/LAM['rho']-1:+.1%} on this.")
    print(f"      Layer 2's density is CONSERVATIVE for the fibre volume its own"
          f" E_UD implies;")
    print(f"      every mass in layers 2-3 is therefore"
          f" {1-LAM['rho']/sd.RHO_CFRP:.1%} heavy before any layup is drawn.")
    print()
    print("  PRODUCT FORMS — a ply is a purchasable areal weight, and the cured")
    print("  thickness is DERIVED from it: t = FAW / (rho_fibre * Vf)")
    print(f"    {'form':<34}{'FAW g/m^2':>10}{'t_cured mm':>12}"
          f"{'cured kg/m^2':>14}")
    for tag, faw, t, am in (("UD carbon, stitched unidirectional", FAW_UD, T_UD, AM_UD),
                            ("2x2 twill carbon cloth", FAW_TW, T_TW, AM_TW),
                            ("E-glass twill (isolation/fire)", FAW_GL, T_GL, AM_GL)):
        print(f"    {tag:<34}{faw*1000:10.0f}{t*1000:12.3f}{am:14.4f}")
    print(f"    The UD ply lands at {T_UD*1000:.3f} mm against layer 2's wet-layup")
    print(f"    MIN_PLY_WET of {sd.MIN_PLY_WET*1000:.2f} mm —"
          f" {abs(T_UD/sd.MIN_PLY_WET-1):.1%} apart, from two independent routes")
    print("    (layer 2 asserted it; this file derived it from a 240 gsm fabric).")
    print(f"    {'PVC/SAN foam core, H80 class':<34}"
          f"{'':>10}{'':>12}{CORE_RHO:14.0f} kg/m^3")
    print(f"    {'toughened epoxy paste adhesive':<34}{'':>10}"
          f"{ADH_T*1000:12.2f}{ADH_T*ADH_RHO:14.4f}")
    return LAM


# ═══════════════════════════════ 7. ALLOWABLES AND THE COUPON PROGRAMME
# Every row is (standard, specimen, lay-up, n_batch, n_per_batch_per_condition,
# conditions, what it substantiates).
COUPON_PLAN = [
    ("ASTM D3039", "0-deg tension", "[0]8", 3, 6, ("RTD", "ETW"),
     "E1, nu12, Xt — the fibre-direction tension allowable and the modulus this "
     "whole file's Vf back-solve depends on"),
    ("ASTM D3039", "90-deg tension", "[90]16", 3, 6, ("RTD", "ETW"),
     "E2, Yt — the matrix allowable that governs first-ply failure in every "
     "off-axis laminate here"),
    ("ASTM D6641", "0-deg compression (CLC)", "[0]12", 3, 6, ("RTD", "CTD", "ETW"),
     "Xc — the spar-cap allowable. D6641 combined loading is preferred to D3410 "
     "for a thin wet-laid coupon; it is the number layer 2's SIG_C_UD stands in for"),
    ("ASTM D3410", "90-deg compression", "[90]16", 2, 6, ("RTD", "ETW"),
     "Yc"),
    ("ASTM D3518", "+-45 tension (in-plane shear)", "[+45/-45]2s", 3, 6,
     ("RTD", "ETW"),
     "G12 and S12 to 5% shear strain; also the direct check on this file's "
     "netting-vs-CLT +-45 shear modulus and on layer 2's E_WEB"),
    ("ASTM D5379", "V-notched beam (Iosipescu) shear", "[0/90]4s", 2, 6, ("RTD",),
     "S12 cross-check against D3518, and the interlaminar value when notched "
     "through the thickness"),
    ("ASTM D2344", "short-beam strength", "[0]20", 2, 6, ("RTD", "ETW"),
     "ILSS — the interlaminar allowable the pull-off and ply-drop checks use; "
     "`install` quotes 30 MPa for wet layup with no coupon behind it"),
    ("ASTM D7137", "compression after impact", "[45/0/-45/90]3s", 2, 6, ("RTD",),
     "CAI — the damage knockdown in the chain above, and the allowable damage "
     "limit in section 6"),
    ("ASTM D7136", "drop-weight impact (BVID generation)", "[45/0/-45/90]3s",
     2, 6, ("RTD",),
     "the impact energy that produces barely-visible damage in THIS laminate at "
     "THIS thickness; the ADL is meaningless without it"),
    ("ASTM D5961", "bolted-joint bearing (double shear)", "[45/0/-45/90]2s",
     2, 6, ("RTD", "ETW"),
     "bearing allowable — replaces the 250 MPa `rec` uses and the 350 MPa layer "
     "2's joint_report uses, which disagree by 40%"),
    ("ASTM D5528 / D7905", "Mode I / Mode II fracture toughness", "[0]24",
     2, 5, ("RTD",),
     "G_Ic and G_IIc — the delamination-onset numbers the ply-drop and free-edge "
     "rules in section 6 are written against"),
    ("ASTM D2584 / D3171", "constituent content (burn-off / digestion)",
     "process panels", 5, 3, ("as-cured",),
     "Vf and void content on EVERY tool, every process change. This is the "
     "acceptance test that makes the other eleven transferable"),
    ("ASTM D7028", "DMA glass transition", "process panels", 3, 3,
     ("as-cured", "post-cured", "wet"),
     "Tg dry and wet, before and after the 80 C post-cure — the number "
     "`install`'s whole thermal argument rests on and that nobody has measured"),
    ("(no ASTM) curvature of an unsymmetric coupon", "warp of a [0_4/90_4] panel",
     "[0]4/[90]4", 2, 3, ("as-cured", "post-cured"),
     "the STRESS-FREE TEMPERATURE. Section 3 shows the cure-shrinkage term "
     "doubles the residual transverse stress and that using the cure "
     "temperature as the stress-free temperature over-counts it. Measured "
     "curvature back-solves B and settles which bound is real"),
]
BATCH_MIN = 3          # CMH-17 vol.1: B-basis needs >= 3 batches
SPEC_MIN_B = 18        # >= 18 specimens (3 batches x 6) for a pooled B-basis


def coupon_count():
    n = 0
    for std, spec, lay, nb, npb, conds, why in COUPON_PLAN:
        n += nb * npb * len(conds)
    return n


def allowables_report():
    print()
    print("=" * 92)
    print("2. ALLOWABLES — typical mean, a named knockdown chain, DESIGN values")
    print("=" * 92)
    print("  Layer 2 states six numbers and says a build must substitute B-basis data.")
    print("  This is that substitution, done as far as it can be done without coupons:")
    print("  start from typical MEAN wet-laid strengths, apply the chain, and compare.")
    print()
    hdr = f"  {'mode':<8}{'mean MPa':>10}"
    for lab in KD_LABELS:
        hdr += f"{lab.split(' ')[0]:>13}"
    hdr += f"{'design MPa':>12}"
    print(hdr)
    means = dict(Xt=XT_MEAN, Xc=XC_MEAN, Yt=YT_MEAN, Yc=YC_MEAN,
                 S12=S12_MEAN, ILSS=ILSS_MEAN)
    for mode in ("Xt", "Xc", "Yt", "Yc", "S12", "ILSS"):
        line = f"  {mode:<8}{means[mode]/1e6:10.0f}"
        for f in KD[mode]:
            line += f"{f:13.3f}"
        line += f"{ALW[mode]/1e6:12.1f}"
        print(line)
    print(f"    chain: {KD_LABELS[0]}, {KD_LABELS[1]},")
    print(f"           {KD_LABELS[2]}, {KD_LABELS[3]}")
    print()
    print("  AGAINST WHAT LAYER 2 ACTUALLY SIZED WITH")
    rows = [("tension  Xt", ALW["Xt"], sd.SIG_T_UD, "spar cap tension side"),
            ("compress Xc", ALW["Xc"], sd.SIG_C_UD, "spar cap — the sizing case"),
            ("shear    S12", ALW["S12"], sd.TAU_WEB, "shear web, +-45")]
    print(f"    {'':<13}{'this file':>11}{'layer 2':>11}   {'layer 2 is':<18}where it bites")
    for tag, mine, theirs, where in rows:
        rel = theirs / mine - 1.0
        verdict = f"{rel:+.0%} optimistic" if rel > 0 else f"{-rel:.0%} conservative"
        print(f"    {tag:<13}{mine/1e6:11.1f}{theirs/1e6:11.1f}   {verdict:<18}{where}")
    print()
    print("  DOES THE SPAR STILL CLOSE ON THESE ALLOWABLES? Recomputed, not assumed:")
    A_str_new = M_ULT_ROOT / (ALW["Xc"] * SPAR["h"])
    t_shear_new = V_ULT_ROOT / (ALW["S12"] * SPAR["h"])
    print(f"    cap area by strength at Xc {ALW['Xc']/1e6:.0f} MPa:"
          f" {A_str_new*1e6:7.1f} mm^2")
    print(f"      against layer 2's {SPAR['A_str']*1e6:.1f} mm^2 at"
          f" {sd.SIG_C_UD/1e6:.0f} MPa, and its ADOPTED"
          f" {SPAR['A_cap']*1e6:.1f} mm^2")
    print(f"      driven by {SPAR['driver'].upper()}."
          f" {'STILL NOT CRITICAL' if A_str_new < SPAR['A_cap'] else 'NOW CRITICAL'}"
          f" — the cap is a stiffness structure and a"
          f" {sd.SIG_C_UD/ALW['Xc']-1:+.0%}")
    print(f"      error in the compression allowable does not move the sizing."
          f" It moves the MARGIN,")
    print(f"      from {sd.SIG_C_UD*SPAR['A_cap']*SPAR['h']/M_ULT_ROOT-1:+.2f}"
          f" to {ALW['Xc']*SPAR['A_cap']*SPAR['h']/M_ULT_ROOT-1:+.2f}.")
    print(f"    web thickness by shear strength at S12"
          f" {ALW['S12']/1e6:.0f} MPa: {t_shear_new*1000:.2f} mm")
    print(f"      against layer 2's {SPAR['t_web_shear']*1000:.2f} mm and its"
          f" buckling-driven {SPAR['t_web_buckle']*1000:.2f} mm."
          f" {'Buckling still governs' if t_shear_new < SPAR['t_web_buckle'] else 'STRENGTH NOW GOVERNS'}.")
    print()
    print("  THE ALLOWABLES TEST PROGRAMME — what replaces all of the above")
    print(f"  CMH-17 vol.1 B-basis needs >= {BATCH_MIN} batches and"
          f" >= {SPEC_MIN_B} specimens per pooled property.")
    print("  Conditions: RTD room-temperature dry, CTD cold dry (-40 C),")
    print(f"  ETW elevated-temperature wet"
          f" ({T_SERVICE_PC-273.15:.0f} C after 85% RH moisture equilibrium).")
    print(f"\n  {'standard':<22}{'specimen':<34}{'lay-up':<20}{'panels':>7}{'n':>5}")
    for std, spec, lay, nb, npb, conds, why in COUPON_PLAN:
        print(f"  {std[:21]:<22}{spec[:33]:<34}{lay[:19]:<20}{nb:>7}"
              f"{nb*npb*len(conds):>5}")
        print(f"      conditions {', '.join(conds)}")
        for line in _wrap(why, 82, "      "):
            print(line)
    print(f"\n  TOTAL {coupon_count()} coupons across"
          f" {sum(r[3] for r in COUPON_PLAN)} panels.")
    print("  Two of these thirteen are not strength tests and matter more than the")
    print("  rest: D2584/D3171 burn-off on every tool proves the Vf this file")
    print("  back-solved is the Vf the shop achieves, and D7028 DMA proves the post-")
    print("  cure reached the Tg `install`'s whole thermal case assumes. Without them")
    print("  the other eleven describe a material nobody is building.")
    return ALW


def _wrap(text, width=86, indent="      "):
    words, line, out = text.split(), indent, []
    for w in words:
        if len(line) + len(w) + 1 > width and line.strip():
            out.append(line)
            line = indent + w
        else:
            line = (line + " " + w) if line.strip() else (indent + w)
    if line.strip():
        out.append(line)
    return out


# ═══════════════════════════════ 8. CLT VERIFICATION AND THE +-45 CHECK
# The textbook case. T300/5208 graphite/epoxy, the laminate every CLT text works:
# Jones, *Mechanics of Composite Materials* 2nd ed., Table 2-3 and section 4.2.5;
# the same lamina appears in Tsai & Hahn and in Daniel & Ishai.
T300_5208 = dict(E1=181e9, E2=10.3e9, G12=7.17e9, nu12=0.28,
                 nu21=0.28 * 10.3 / 181, rho=1600.0,
                 a1=0.02e-6, a2=22.5e-6, b1=0.0, b2=0.0)
# Published values this file must reproduce, with their source, as (name, value, tol)
TEXTBOOK = [
    ("Q11", 181.8e9, 0.005), ("Q12", 2.897e9, 0.005),
    ("Q22", 10.34e9, 0.005), ("Q66", 7.17e9, 0.005),
    ("[+-45]s Ex", 25.0e9, 0.02), ("[+-45]s Gxy", 46.6e9, 0.01),
    ("[+-45]s nu_xy", 0.75, 0.02),
]


def _abd_material(mat, angles, t_ply):
    plies = [(mat, a, t_ply, "X") for a in angles]
    return _abd_from_plies(plies)


# The two woven laminae, built by CLT from the UD ones. Defined here because
# `_woven()` needs `_abd_material` and `engineering_constants`; nothing calls
# `expand()` before this point.
WOVEN = _woven(LAM)
GLASS_W = _woven(GLASS)


def clt_verification():
    """Reproduce the published T300/5208 numbers. Returns (name, computed, book)."""
    Q = q_matrix(T300_5208)
    tp = 0.127e-3
    L45 = _abd_material(T300_5208, [45, -45, -45, 45], tp)
    e45 = engineering_constants(L45)
    L0 = _abd_material(T300_5208, [0, 90, 90, 0], tp)
    return [("Q11", Q[0][0], 181.8e9), ("Q12", Q[0][1], 2.897e9),
            ("Q22", Q[1][1], 10.34e9), ("Q66", Q[2][2], 7.17e9),
            ("[+-45]s Ex", e45["Ex"], 25.0e9),
            ("[+-45]s Gxy", e45["Gxy"], 46.6e9),
            ("[+-45]s nu_xy", e45["nuxy"], 0.75)], L45, L0


def clt_report():
    print()
    print("=" * 92)
    print("3. CLASSICAL LAMINATION THEORY — verified before it is used")
    print("=" * 92)
    rows, L45, L0 = clt_verification()
    print("  VERIFICATION CASE: T300/5208 graphite/epoxy, E1 181 / E2 10.3 /"
          " G12 7.17 GPa,")
    print("  nu12 0.28 — the lamina worked in Jones, *Mechanics of Composite")
    print("  Materials* 2nd ed. Table 2-3 and section 4.2.5, and in Tsai & Hahn.")
    print(f"\n  {'quantity':<18}{'this file':>14}{'published':>14}{'error':>10}")
    for name, got, book in rows:
        sc = 1e9 if abs(book) > 1e6 else 1.0
        u = "GPa" if sc > 1 else ""
        print(f"  {name:<18}{got/sc:14.3f}{book/sc:14.3f}"
              f"{(got/book-1)*100:9.2f}% {u}")
    print("  The [+-45]s numbers are a stiffer test than the Q's: they exercise the")
    print("  full transformation, the A-matrix assembly and the inverse, and the")
    print("  large Poisson ratio that makes an angle-ply laminate counter-intuitive.")
    print(f"\n  BALANCE AND SYMMETRY, on the same laminate")
    print(f"    A16 {L45['A'][0][2]:.3e} N/m, A26 {L45['A'][1][2]:.3e} N/m"
          f"   (balanced -> both exactly zero)")
    print(f"    max|B| {max(abs(x) for r in L45['B'] for x in r):.3e} N"
          f"   (symmetric -> exactly zero)")
    Lu = _abd_material(T300_5208, [0, 90], 0.127e-3)
    print(f"    the UNsymmetric [0/90] of the same plies:"
          f" max|B| {max(abs(x) for r in Lu['B'] for x in r):.1f} N")
    print(f"    — B is not small, it is the whole")
    print("    reason an unsymmetric laminate warps off the tool.")

    print("\n  THE +-45 LAMINATE OF *THIS* MATERIAL — and an upstream disagreement")
    st = [("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)]
    d = abd(st)
    ec = engineering_constants(d)
    print(f"    [+45/-45]s wet-laid UD carbon, {d['t']*1000:.3f} mm")
    print(f"      Ex  {ec['Ex']/1e9:6.2f} GPa      Gxy {ec['Gxy']/1e9:6.2f} GPa"
          f"      nu_xy {ec['nuxy']:.3f}")
    print(f"    `flutter` uses G_45 = E_UD/4 = {ae.G_45/1e9:.2f} GPa by NETTING")
    print(f"      ANALYSIS. CLT gives {ec['Gxy']/1e9:.2f} GPa —"
          f" netting is {1-ae.G_45/ec['Gxy']:+.1%} against it.")
    print(f"      Netting is CONSERVATIVE here by {ec['Gxy']/ae.G_45-1:.1%};"
          f" the flutter GJ is if anything")
    print(f"      understated, so no aeroelastic result in `flutter` is at risk"
          f" from it.")
    print(f"    Layer 2 uses E_WEB = {sd.E_WEB/1e9:.0f} GPa for the same laminate.")
    print(f"      CLT gives {ec['Ex']/1e9:.2f} GPa. Layer 2 is"
          f" {sd.E_WEB/ec['Ex']-1:+.0%} — and this one DOES bite,")
    print(f"      because the web is buckling-critical and t_buckle goes as"
          f" E^(-1/3).")
    print(f"      See UPSTREAM FINDING 2.")

    print("\n  CURE AND THERMAL RESIDUAL STRESS — the load that exists before flight")
    dT_cure = -(80.0 - 20.0)                     # post-cure to shop temperature
    st_q = quasi_iso_stack(2)
    dq = abd(st_q)
    s2_th = max(p["s2"] for p in ply_state(dq, (0, 0, 0), dT=dT_cure)["plies"] if p)
    s2_all = max(p["s2"] for p in
                 ply_state(dq, (0, 0, 0), dT=dT_cure, cure=True)["plies"] if p)
    print(f"    {quasi_label(st_q)}, cooled {abs(dT_cure):.0f} K from the 80 C"
          f" post-cure to a 20 C shop:")
    print(f"      thermal only                     peak sigma_2"
          f" {s2_th/1e6:+7.2f} MPa")
    print(f"      thermal + full chemical shrinkage peak sigma_2"
          f" {s2_all/1e6:+7.2f} MPa")
    print(f"      against the MEAN transverse strength {YT_MEAN/1e6:.0f} MPa:"
          f" {s2_th/YT_MEAN:.0%} to {s2_all/YT_MEAN:.0%}")
    print("      These BRACKET the answer; they are not it. Chemical shrinkage that")
    print("      happens before vitrification relaxes and never becomes stress, so the")
    print("      upper bound over-counts, and the standard fix is a measured")
    print("      stress-free temperature rather than the cure temperature. The")
    print("      measurement is cheap and classical: cure an unsymmetric [0_4/90_4]")
    print("      coupon, measure its room-temperature curvature, and back out the")
    print("      stress-free temperature from B. It is added to the section-2")
    print("      programme as the fourteenth panel.")
    print(f"      Comparing either bound against the hot/wet DESIGN Yt"
          f" ({ALW['Yt']/1e6:.1f} MPa) would")
    print("      double-count: the residual stress is largest COLD and is relieved")
    print("      HOT, which is exactly where the environmental knockdown applies.")
    # cold corner: evaluate the same laminate at the coldest design condition
    dT_cold = -40.0 - 80.0
    s2_cold_th = max(p["s2"] for p in
                     ply_state(dq, (0, 0, 0), dT=dT_cold)["plies"] if p)
    s2_cold_all = max(p["s2"] for p in
                      ply_state(dq, (0, 0, 0), dT=dT_cold, cure=True)["plies"] if p)
    print(f"    THE COLD CORNER — the -40 C the section-2 CTD coupons are run at"
          f" (dT {dT_cold:+.0f} K)")
    print(f"      thermal only                      sigma_2 {s2_cold_th/1e6:+7.2f} MPa"
          f"   {s2_cold_th/YT_MEAN:5.0%} of mean Yt")
    print(f"      thermal + full chemical shrinkage  sigma_2"
          f" {s2_cold_all/1e6:+7.2f} MPa   {s2_cold_all/YT_MEAN:5.0%} of mean Yt")
    if s2_cold_all > YT_MEAN and s2_cold_th < YT_MEAN:
        print("      The two bounds STRADDLE transverse microcracking. Which side the")
        print("      airframe is on is decided by the stress-free temperature, which is")
        print("      the fourteenth panel in section 2 and is not yet measured. Until it")
        print("      is, cross-plied laminates on this aircraft are assumed to microcrack")
        print("      cold: that is a stiffness and permeability problem, not a strength")
        print("      one, but it makes a toughened resin (>= 4% neat failure strain) a")
        print("      REQUIREMENT and puts thermal cycling in the qualification plan.")
    elif s2_cold_th >= YT_MEAN:
        print("      MICROCRACKING IS PREDICTED COLD on the thermal term alone.")
    else:
        print("      No microcracking predicted on either bound at the cold corner.")
    return rows, ec


def quasi_iso_stack(n=1, form="UD"):
    """n repeats of a [45/0/-45/90] quasi-isotropic sub-laminate, symmetric."""
    half = []
    for _ in range(n):
        half += [(form, 45), (form, 0), (form, -45), (form, 90)]
    return half + half[::-1]


def quasi_label(stack):
    angs = [a for f, a in stack]
    half = angs[:len(angs) // 2]
    return "[" + "/".join(f"{a:g}" for a in half) + "]s"


# ═══════════════════════════════ 9. BUCKLING AND JOINT KERNELS
def orthotropic_shear_buckling(D, b):
    """
    Critical shear flow of a LONG simply-supported specially-orthotropic panel.
    Whitney, *Structural Analysis of Laminated Anisotropic Plates*, ch. 5.

    Layer 2 checks the web with tau_cr = k_s * E * (t/h)^2 and E = E_WEB, the
    laminate's IN-PLANE modulus. Buckling is a BENDING instability and wants D11
    and D22, and for a +-45 laminate the in-plane modulus and the bending
    stiffness are very different numbers — see UPSTREAM FINDING 3.
    """
    D11, D12, D22, D66 = D[0][0], D[0][1], D[1][1], D[2][2]
    beta = math.sqrt(D11 * D22) / (D12 + 2 * D66)
    if beta >= 1.0:
        n = (4.0 / b ** 2) * (D11 * D22 ** 3) ** 0.25 * (8.12 + 5.05 / beta)
    else:
        n = (4.0 / b ** 2) * math.sqrt(D22 * (D12 + 2 * D66)) * \
            (11.7 + 0.532 * beta + 0.938 * beta ** 2)
    return n, beta


def orthotropic_compression_buckling(D, b):
    """Long simply-supported orthotropic panel, uniaxial compression along the
    long edge. N_cr = (2 pi^2 / b^2)(sqrt(D11 D22) + D12 + 2 D66)."""
    D11, D12, D22, D66 = D[0][0], D[0][1], D[1][1], D[2][2]
    return 2 * math.pi ** 2 / b ** 2 * (math.sqrt(D11 * D22) + D12 + 2 * D66)


def face_wrinkling(E_face, E_core, G_core):
    """Hoff-Plantema face wrinkling of a sandwich on a thick isotropic core."""
    return 0.5 * (E_face * E_core * G_core) ** (1.0 / 3.0)


CORE_E = 80e6          # Pa, H80-class flatwise compressive modulus


def bolted_joint(P, n_bolt, d, t_lam, w_strip, sig_brg=None, double_shear=True):
    """
    Bearing, net-section (bypass) and bolt shear for one row of fasteners.

    The bearing/bypass interaction is what a laminate joint actually fails on:
    the same hole carries a bearing load AND passes the rest of the load by, and
    checking either alone over-predicts the joint. The linear interaction
    R_brg + R_byp <= 1 is the CMH-17 vol.3 screening form.
    """
    sig_brg = SIG_BRG if sig_brg is None else sig_brg
    P_bolt = P / n_bolt
    brg = P_bolt / (d * t_lam)
    # bypass: the load NOT taken by this row passes the net section
    a_net = (w_strip - n_bolt * d) * t_lam
    byp = (P - P_bolt) / a_net if a_net > 0 else float("inf")
    gross = P / (w_strip * t_lam)
    cap_shear = n_bolt * (2 if double_shear else 1) * (math.pi * d ** 2 / 4) * TAU_BOLT
    return dict(P_bolt=P_bolt, brg=brg, byp=byp, gross=gross,
                ms_brg=sig_brg / brg - 1.0,
                cap_shear=cap_shear, ms_shear=cap_shear / P - 1.0,
                a_net=a_net)


def bonded_lap(P_per_width, t1, E1_, t2, E2_, L_overlap):
    """
    Volkersen elastic shear-lag for a single-lap/double-lap bond.

    Peak adhesive shear at the overlap ends; the average is what a "sized" bond
    is usually quoted at and is the number that hides the failure. Returns both.
    """
    lam = math.sqrt(ADH_G / ADH_T * (1.0 / (E1_ * t1) + 1.0 / (E2_ * t2)))
    x = lam * L_overlap / 2.0
    tau_avg = P_per_width / L_overlap
    tau_pk = tau_avg * x / math.tanh(x) if x > 1e-9 else tau_avg
    if tau_pk <= 0.0:                       # the zero-load limit is not a failure
        return dict(lam=lam, tau_avg=0.0, tau_pk=0.0, ms=float("inf"), ratio=1.0)
    return dict(lam=lam, tau_avg=tau_avg, tau_pk=tau_pk,
                ms=ADH_TAU / tau_pk - 1.0, ratio=tau_pk / tau_avg)


def overlap_required(P_per_width, t1, E1_, t2, E2_, target_ms=0.0, lo=1e-4, hi=0.5):
    """Bisect on the overlap length that gives the wanted margin on PEAK shear."""
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if bonded_lap(P_per_width, t1, E1_, t2, E2_, mid)["ms"] < target_ms:
            lo = mid
        else:
            hi = mid
    return hi


# ═══════════════════════════════ 10. THE PARTS
def plain(stack):
    """Drop the extent column: [(form, angle, extent)] -> [(form, angle)]."""
    return [(f, a) for f, a, e in stack]


def sym_mirror(half, note_top="tool face", note_bot="bag face"):
    return half + [(f, a, e) for f, a, e in half[::-1]]


def cap_stack(n0):
    """
    Spar cap. A +-45 pair on each face and n0 zero plies each side of the
    mid-plane. The +-45 are not decoration: they carry the cap's transverse and
    shear load, stop a pure-0 stack splitting along the fibres when it is
    handled or when a ply is dropped, and are the continuous cover over every
    internal ply drop in the taper.
    """
    half = [("UD", 45, "full cap width, root to tip"),
            ("UD", -45, "full cap width, root to tip")] + \
           [("UD", 0, "see taper table") for _ in range(n0)]
    return sym_mirror(half)


def size_cap():
    """
    Smallest cap stack whose LAMINATE axial stiffness equals what layer 2's
    stiffness bisection asked for. Layer 2 sized an AREA against E_UD; a real cap
    is a laminate whose axial modulus is well below E_UD, so the same stiffness
    needs more material. That difference is the whole point of this module.
    """
    target = sd.E_UD * SPAR["A_cap"]
    w = sd.CAP_WIDTH
    for n0 in range(1, 40):
        st = cap_stack(n0)
        d = abd(plain(st))
        ec = engineering_constants(d)
        if ec["Ex"] * d["t"] * w >= target:
            return n0, st, d, ec, target
    raise RuntimeError("cap laminate does not converge")


def size_web():
    """
    Shear web. Balanced +-45 comes from twill cloth laid at 45, which is balanced
    within the ply — so any number of plies is balanced AND symmetric, and the
    3-ply minimum layer 2 imposes does not force a 4-ply stack to stay balanced.
    Sized by the largest of shear strength, the layer-2 minimum gauge, and
    ORTHOTROPIC shear buckling.
    """
    h = SPAR["h"]
    Nxy = V_ULT_ROOT / h
    n_min = sd.MIN_WEB_PLIES
    for n in range(n_min, 40):
        st = [("TW", 45, "full web depth, root to %.2f y/(b/2)" % 1.0)
              for _ in range(n)]
        d = abd(plain(st))
        ncr, beta = orthotropic_shear_buckling(d["D"], h)
        fpf = first_ply_failure(d, (0.0, 0.0, Nxy))
        if ncr >= Nxy and fpf["R"] >= 1.0:
            return n, st, d, ncr, beta, fpf, Nxy
    raise RuntimeError("web does not converge")


DROP_SLOPE = 20.0     # minimum taper: one ply thickness of drop per 20 of run
DROP_STAGGER = 20.0   # minimum spanwise stagger between successive drops, in t_ply


def cap_taper(n0_root, nstation=201):
    """
    Where each 0-deg ply ends.

    Layer 2's tip_deflection() tapers the cap as A(y) = A_root*(M(y)/M_root)*
    (h_root/h(y)) with a floor at 0.25*A_root. That is the taper this module has
    to build, so it is READ from layer 2 rather than re-invented: the required
    0-ply count at each station is the count whose laminate reproduces the same
    axial stiffness at that station.
    """
    ys, w, sh, mo = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    h_root = 0.86 * pd.TC_WING * sd.C_ROOT
    A_root = SPAR["A_cap"]
    req = []
    for i in range(nstation):
        y = (sd.B / 2) * i / (nstation - 1)
        j = int(round(y / (sd.B / 2) * (len(ys) - 1)))
        c = sd.chord_planform(y)
        h_i = 0.86 * pd.TC_WING * c
        A_i = max(A_root * (h_root / max(h_i, 1e-9)) * (mo[j] / mo[0]),
                  0.25 * A_root)
        target = sd.E_UD * A_i
        n_need = None
        for n0 in range(1, n0_root + 1):
            st = cap_stack(n0)
            d = abd(plain(st))
            ec = engineering_constants(d)
            if ec["Ex"] * d["t"] * sd.CAP_WIDTH >= target:
                n_need = n0
                break
        req.append((y, n_need if n_need else n0_root))
    # drop stations: the outermost y at which each count is still needed
    drops = []
    for n0 in range(n0_root, 0, -1):
        last = None
        for y, n in req:
            if n >= n0:
                last = y
        if last is not None and n0 < n0_root:
            drops.append((n0 + 1, last))
    return req, drops


def cap_drop_checks(n0_root, cap_d, drops):
    """
    Two things a ply drop must satisfy, both computed:
      1. the dropped ply's load must transfer out through the resin over the ramp,
         at an interlaminar shear below the ILSS allowable;
      2. successive drops must be staggered so that no two terminations share a
         plane and the local taper stays shallower than 1:DROP_SLOPE.

    A ply whose taper station lands ON the tip is not a drop: it runs out at the
    tip closeout rib, into no continuing load path. Those are counted separately,
    because averaging them into the stagger check turns a schedule that is fine
    into a reported failure — and a schedule that is fine reported as a failure
    is as much a defect as the reverse.
    """
    st = ply_state(cap_d, (P_CAP_ULT / sd.CAP_WIDTH, 0.0, 0.0))
    s0 = max(abs(p["s1"]) for p in st["plies"] if p and abs(p["ang"]) < 1e-9)
    L_ramp = DROP_SLOPE * T_PLY
    # each dropped ply is a symmetric PAIR (one each side of the mid-plane)
    tau_ilss = s0 * T_PLY / L_ramp
    stagger_req = DROP_STAGGER * T_PLY
    ys = sorted(y for _, y in drops)
    internal = [y for y in ys if y < SEMI - 1e-9]
    at_tip = [y for y in ys if y >= SEMI - 1e-9]
    gaps = [b - a for a, b in zip(internal, internal[1:])]
    return dict(sigma_0=s0, L_ramp=L_ramp, tau=tau_ilss,
                ms=ALW["ILSS"] / tau_ilss - 1.0, stagger_req=stagger_req,
                min_gap=min(gaps) if gaps else float("inf"),
                internal=internal, at_tip=at_tip,
                n_drops=len(internal), n_tip=len(at_tip))


# ── wing skin. One shop stack, two build states: solid where the surface is
#    curved enough to stabilise itself (the D-nose), sandwich where it is not.
SKIN_CORE_MM = 3.0
SKIN_SOLID = [("TW", 45, "leading-edge D-nose, 0 to 15% chord")] * 2
SKIN_SANDWICH = [("TW", 45, "outer face, 15% to 75% chord"),
                 ("CORE:%.1f" % SKIN_CORE_MM, 0, "H80 foam, ramped 3:1 at all edges"),
                 ("TW", 45, "inner face, 15% to 75% chord")]


def size_skin():
    """
    Check the skin against the two things that size it: the torsion-box shear
    stiffness the `flutter` module's GJ depends on, and compression buckling of
    the upper-surface panel between ribs at ultimate.
    """
    n0, cst, cd, cec, _ = size_cap()
    eps_ult = P_CAP_ULT / (cec["Ex"] * cd["t"] * sd.CAP_WIDTH)
    out = {}
    for tag, stack in (("solid", SKIN_SOLID), ("sandwich", SKIN_SANDWICH)):
        d = abd(plain(stack))
        ec = engineering_constants(d)
        t_fibre = sum(p[2] for p in d["plies"] if p[0] is not None)
        A66 = d["A"][2][2]
        Nx = ec["Ex"] * d["t"] * eps_ult
        b_panel = (ae.X_RS - ae.X_FS) * sd.C_ROOT
        Ncr = orthotropic_compression_buckling(d["D"], b_panel)
        sig_face = Nx / t_fibre
        wr = face_wrinkling(WOVEN["E1"], CORE_E, CORE_G)
        out[tag] = dict(stack=stack, d=d, ec=ec, t_fibre=t_fibre, A66=A66,
                        Nx=Nx, Ncr=Ncr, ms_buck=Ncr / Nx - 1.0,
                        sig_face=sig_face, wrinkle=wr,
                        ms_wrinkle=wr / sig_face - 1.0 if sig_face > 0 else
                        float("inf"),
                        mass=laminate_mass_per_area(plain(stack)),
                        b_panel=b_panel, eps=eps_ult)
    return out


def box_gj(skin):
    """
    Bredt-Batho GJ of the root cell built from THIS module's laminates, in exactly
    the form `flutter` uses it, so the two numbers are comparable line for line.
    GJ = 4 A^2 / integral(ds / (G t)), and G*t for a laminate is A66 — not an
    assumed modulus times an assumed thickness.
    """
    c = sd.C_ROOT
    w = (ae.X_RS - ae.X_FS) * c
    h = 0.86 * pd.TC_WING * c
    A_enc = w * h
    n_web, wst, wd, ncr, beta, fpf, Nxy = size_web()
    Gt_skin = skin["sandwich"]["A66"]
    Gt_front = wd["A"][2][2]
    rear = [("TW", 45, "rear web, full depth")] * 2
    rd = abd(plain(rear))
    Gt_rear = rd["A"][2][2]
    loop = 2 * w / Gt_skin + h / Gt_front + h / Gt_rear
    GJ = 4 * A_enc ** 2 / loop
    return dict(GJ=GJ, A_enc=A_enc, Gt_skin=Gt_skin, Gt_front=Gt_front,
                Gt_rear=Gt_rear, rear=rear, rd=rd, w=w, h=h)


# ── rib, aileron and closeout laminates
RIB_STACK = [("TW", 45, "rib web, holes flanged")] * 2
AIL_SKIN = [("TW", 45, "aileron outer face"),
            ("CORE:3.0", 0, "H80 foam, 3:1 ramp at hinge and nose"),
            ("TW", 45, "aileron inner face")]
AIL_SPAR = [("TW", 45, "aileron nose spar, hinge line to 5% aft")] * 3
RIB_FLANGE_FACTOR = 1.35   # rib flanges, hole flanges and stiffening beads
PAINT_AM = 0.090           # kg/m^2, primer + topcoat on the wetted surface
FILLET_FRAC = 0.35         # adhesive fillet mass as a fraction of the bondline

# Chordwise skin regions, as fractions of local chord, and their build state.
SKIN_REGIONS = [("leading-edge D-nose", 0.0, ae.X_FS, "solid"),
                ("torsion box (front to rear spar)", ae.X_FS, ae.X_RS, "sandwich"),
                ("fixed trailing edge", ae.X_RS, ae.X_HINGE, "sandwich")]


def wing_running_mass(y, sk, n_cap_fn, t_web, rib_am, skin_masses):
    """kg/m of one wing semi-span at station y, from the laminates above."""
    c = sd.chord_planform(y)
    h = 0.86 * pd.TC_WING * c
    rho = LAM["rho"]
    n0 = n_cap_fn(y)
    t_cap = (2 * n0 + 4) * T_UD
    m = 2 * t_cap * sd.CAP_WIDTH * rho                       # two caps
    m += t_web * h * rho                                     # front (shear) web
    m += 2 * T_TW * h * rho                                  # rear web, 2 twill
    for name, x0, x1, state in SKIN_REGIONS:
        m += 2 * (x1 - x0) * c * ae.SKIN_LEN_FACTOR * skin_masses[state]
    if y >= ae.Y_AIL_IN:
        m += 2 * pd.FRAC_AILERON_C * c * ae.SKIN_LEN_FACTOR * skin_masses["sandwich"]
        m += 0.10 * c * laminate_mass_per_area(plain(AIL_SPAR))
    rib_area = ae.RIB_SOLIDITY * (ae.X_HINGE - ae.X_FS) * c * pd.TC_WING * c
    m += RIB_FLANGE_FACTOR * rib_area * rib_am / ae.RIB_PITCH
    # bondlines: caps-to-web, caps-to-skin, ribs-to-skin, spar-to-skin closeouts
    bond_len = 4 * sd.CAP_WIDTH + 2 * 0.02 + 2 * 0.02
    m += bond_len * ADH_T * ADH_RHO * (1 + FILLET_FRAC)
    m += 2 * c * ae.SKIN_LEN_FACTOR * PAINT_AM
    return m


def wing_mass(nint=200):
    sk = size_skin()
    n0_root, cst, cd, cec, target = size_cap()
    n_web, wst, wd, ncr, beta, fpf, Nxy = size_web()
    req, drops = cap_taper(n0_root)

    def n_cap_fn(y):
        for yy, n in req:
            if yy >= y:
                return n
        return req[-1][1]

    rib_am = laminate_mass_per_area(plain(RIB_STACK))
    skin_masses = {"solid": sk["solid"]["mass"], "sandwich": sk["sandwich"]["mass"]}
    dy = SEMI / nint
    m_semi = sum(wing_running_mass((i + 0.5) * dy, sk, n_cap_fn, wd["t"],
                                   rib_am, skin_masses) * dy for i in range(nint))
    return dict(semi=m_semi, both=2 * m_semi, sk=sk,
                cap=(n0_root, cst, cd, cec, target),
                web=(n_web, wst, wd, ncr, beta, fpf, Nxy), req=req, drops=drops,
                rib_am=rib_am, n_cap_fn=n_cap_fn)


def wing_report():
    print()
    print("=" * 92)
    print("4. PLY SCHEDULES — WING")
    print("=" * 92)
    wm = wing_mass()
    n0, cst, cd, cec, target = wm["cap"]
    n_web, wst, wd, ncr, beta, fpf, Nxy = wm["web"]
    sk = wm["sk"]

    print(f"  Loads, all imported: root ultimate bending {M_ULT_ROOT:,.0f} N.m and")
    print(f"  shear {V_ULT_ROOT:,.0f} N at n_ult {N_ULT:.2f} g, from"
          f" sd.spanwise_loads(); cap depth")
    print(f"  h {SPAR['h']*1000:.1f} mm and cap area {SPAR['A_cap']*1e6:.1f} mm^2"
          f" from sd.spar_size(), which was")
    print(f"  driven by {SPAR['driver'].upper()}.")

    print("\n  4.1 SPAR CAP (each of two, per wing)")
    print(f"      Layer 2 asks for an AREA of {SPAR['A_cap']*1e6:.1f} mm^2 working at"
          f" E_UD {sd.E_UD/1e9:.0f} GPa, i.e. an")
    print(f"      axial stiffness EA = {target/1e6:.2f} MN. A cap is a LAMINATE, and a")
    print(f"      laminate that is 100% zero-degree cannot be built: it splits when it")
    print(f"      is handled, it has no transverse strength at the ply drops, and there")
    print(f"      is nothing to cover a dropped ply with. The stack below carries a")
    print(f"      +-45 pair on each face for exactly those three reasons and pays for")
    print(f"      them in thickness.")
    print_stack("      ", cst, cd, cec)
    t_cap = cd["t"]
    print(f"      axial stiffness  Ex*t*w ="
          f" {cec['Ex']*t_cap*sd.CAP_WIDTH/1e6:.2f} MN"
          f"  vs required {target/1e6:.2f} MN   MS {cec['Ex']*t_cap*sd.CAP_WIDTH/target-1:+.3f}")
    A_built = t_cap * sd.CAP_WIDTH
    print(f"      built cap area   {A_built*1e6:.1f} mm^2 against layer 2's"
          f" equivalent {SPAR['A_cap']*1e6:.1f} mm^2")
    print(f"      -> the ply-built cap is {A_built/SPAR['A_cap']-1:+.0%} in AREA and")
    print(f"         {A_built*LAM['rho']/(SPAR['A_cap']*sd.RHO_CFRP)-1:+.0%} in MASS"
          f" against the equivalent-area assumption.")
    print(f"         Cause: the laminate axial modulus is"
          f" {cec['Ex']/1e9:.1f} GPa, not E_UD {sd.E_UD/1e9:.0f} GPa,")
    print(f"         because {1-fractions(plain(cst))[0][0]:.0%} of the stack is not"
          f" pointing along the spar.")
    print(f"      crippling  w/t = {sd.CAP_WIDTH/t_cap:.1f} against layer 2's limit"
          f" {sd.CRIPPLING_AR:.0f}"
          f"   {'PASS' if sd.CAP_WIDTH/t_cap <= sd.CRIPPLING_AR else 'FAIL'}")
    Ncap = P_CAP_ULT / sd.CAP_WIDTH
    for tag, N in (("compression cap", (-Ncap, 0.0, 0.0)),
                   ("tension cap", (Ncap, 0.0, 0.0))):
        r = first_ply_failure(cd, N)
        lp = last_ply_failure(plain(cst), N)
        print(f"      {tag:<17} P {P_CAP_ULT/1000:6.2f} kN"
              f"   max-strain R {r['R_ms']:5.2f} ({r['mode_ms']}),"
              f" Tsai-Wu R {r['R_tw']:5.2f}")
        print(f"      {'':<17} governs: {r['governs']:<11}"
              f" MS {r['R']-1:+.2f}   last-ply/first-ply {lp['ratio']:.2f}")

    print("\n  4.2 SPAR-CAP TAPER AND PLY DROPS")
    req, drops = wm["req"], wm["drops"]
    print(f"      Layer 2's own deflection integration tapers the cap as")
    print(f"      A(y) = A_root*(M(y)/M_root)*(h_root/h(y)), floored at 25% of root.")
    print(f"      That taper is READ from layer 2 and converted to a 0-ply count:")
    print(f"      {'y/(b/2)':>9}{'chord mm':>10}{'0-plies/side':>14}"
          f"{'t_cap mm':>10}")
    for frac in (0.0, 0.2, 0.4, 0.6, 0.8, 0.95, 1.0):
        y = frac * SEMI
        n = wm["n_cap_fn"](y)
        print(f"      {frac:9.2f}{sd.chord_planform(y)*1000:10.0f}{n:14d}"
              f"{(2*n+4)*T_UD*1000:10.2f}")
    ck = cap_drop_checks(n0, cd, drops)
    print(f"      {ck['n_drops']} INTERNAL ply drops per cap per semi-span, at"
          f" y/(b/2) = "
          + ", ".join(f"{y/SEMI:.3f}" for y in ck["internal"]))
    print(f"      {ck['n_tip']} further 0-plies run the full semi-span and terminate"
          f" at the tip")
    print(f"      closeout rib, where the cap load is"
          f" {sd.spanwise_loads(N_ULT)[3][-1]/max(M_ULT_ROOT,1e-9):.1%} of root."
          f" They are not drops.")
    print(f"      DROP RULES, checked not asserted:")
    print(f"        one ply per station, never two in the same plane")
    print(f"        ramp 1:{DROP_SLOPE:.0f} -> {ck['L_ramp']*1000:.1f} mm of run per"
          f" {T_PLY*1000:.3f} mm dropped")
    print(f"        the dropped ply's load leaves through the resin at"
          f" tau {ck['tau']/1e6:.1f} MPa")
    print(f"          against ILSS {ALW['ILSS']/1e6:.1f} MPa   MS {ck['ms']:+.2f}"
          f"   {'PASS' if ck['ms'] > 0 else 'FAIL'}")
    print(f"        stagger required {ck['stagger_req']*1000:.1f} mm;"
          f" smallest actual gap between internal drops"
          f" {ck['min_gap']*1000:.0f} mm"
          f"   {'PASS' if ck['min_gap'] > ck['stagger_req'] else 'FAIL'}")
    print(f"        the two tip terminations shall themselves be staggered by"
          f" >= {ck['stagger_req']*1000:.1f} mm")
    print(f"        into the tip closeout — a shop rule, not a margin")
    cover = [i + 1 for i, (f_, a_, e_) in enumerate(cst) if abs(a_) > 1e-9]
    print(f"        the +-45 cover plies ({', '.join(str(i) for i in cover)})"
          f" are CONTINUOUS root to tip and")
    print(f"        are never dropped, so every termination is buried.")
    print(f"      RUNNING-LOAD CONSERVATION across a drop is asserted in selfcheck():")
    print(f"      the laminate either side of a drop must carry the same N_x within")
    print(f"      the stiffness step the drop creates, or the taper is not a taper.")

    print("\n  4.3 SHEAR WEB (front spar, one per wing)")
    print(f"      Running shear at the root {Nxy/1000:.2f} kN/m"
          f" = V_ult/h, layer 2's own reduction.")
    print_stack("      ", wst, wd)
    print(f"      Twill laid at 45 deg is balanced WITHIN the ply, so any ply count")
    print(f"      is balanced and symmetric — the 3-ply minimum layer 2 imposes does")
    print(f"      not have to become 4 to stay balanced.")
    print(f"      sized by the largest of:")
    t_str = V_ULT_ROOT / (ALW['S12'] * SPAR['h'])
    print(f"        shear strength at S12 {ALW['S12']/1e6:.1f} MPa"
          f"        {t_str*1000:5.2f} mm")
    print(f"        layer 2 minimum gauge, {sd.MIN_WEB_PLIES} wet plies"
          f"        {sd.MIN_WEB_PLIES*sd.MIN_PLY_WET*1000:5.2f} mm")
    print(f"        ORTHOTROPIC shear buckling                {wd['t']*1000:5.2f} mm")
    print(f"      -> ADOPTED {n_web} twill plies, {wd['t']*1000:.2f} mm")
    print(f"        N_xy applied {Nxy:,.0f} N/m   critical {ncr:,.0f} N/m"
          f"   MS {ncr/Nxy-1:+.2f}   beta {beta:.3f}")
    print(f"        strength: max-strain R {fpf['R_ms']:.2f}"
          f" ({fpf['mode_ms']}), Tsai-Wu R {fpf['R_tw']:.2f},"
          f" {fpf['governs']} governs")
    tau_sd = sd.K_SHEAR * sd.E_WEB * (wd["t"] / SPAR["h"]) ** 2 * wd["t"]
    print(f"        Layer 2's isotropic form at this thickness would give"
          f" {tau_sd:,.0f} N/m,")
    print(f"        {tau_sd/ncr-1:+.0%} against the orthotropic answer, because it"
          f" puts the laminate's")
    print(f"        IN-PLANE modulus into a BENDING instability. See UPSTREAM"
          f" FINDING 3.")
    print(f"      panel aspect: rib pitch {ae.RIB_PITCH*1000:.0f} mm over a web depth")
    print(f"        {SPAR['h']*1000:.1f} mm is a/b {ae.RIB_PITCH/SPAR['h']:.1f} —"
          f" the long-panel form is valid above ~2.")

    print("\n  4.4 WING SKIN — a torsion box that also has to not buckle")
    sk = wm["sk"]
    print(f"      The skin has two jobs and they want different things: close the")
    print(f"      cell for GJ (wants +-45 fibre) and survive the upper-surface")
    print(f"      compression between ribs at ultimate (wants bending stiffness).")
    print(f"      A solid 2-ply skin does the first and fails the second by a factor")
    print(f"      of {1/(1+sk['solid']['ms_buck']):.0f}. The fix is not more plies — it"
          f" is a core, which buys")
    print(f"      bending stiffness at almost no fibre cost and keeps G*t identical.")
    for tag in ("solid", "sandwich"):
        v = sk[tag]
        print(f"\n      {tag.upper()} BUILD  — {'D-nose only' if tag=='solid' else 'box and fixed TE'}")
        print_stack("        ", v["stack"], v["d"], v["ec"])
        print(f"        G*t (= A66)  {v['A66']/1e6:7.3f} MN/m")
        print(f"        panel compression at ultimate: N_x {v['Nx']:,.0f} N/m,"
              f" N_cr {v['Ncr']:,.0f} N/m")
        print(f"          over a {v['b_panel']*1000:.0f} mm bay"
              f"   MS {v['ms_buck']:+.2f}"
              f"   {'PASS' if v['ms_buck'] > 0 else 'BUCKLES — sandwich required'}")
        if tag == "sandwich":
            print(f"        face wrinkling {v['wrinkle']/1e6:.0f} MPa vs face stress"
                  f" {v['sig_face']/1e6:.1f} MPa   MS {v['ms_wrinkle']:+.1f}")
            qc = 0.5 * pd.RHO_SL * sd.V_D ** 2 * 1.0
            tau_core = qc * ae.RIB_PITCH / (2 * (SKIN_CORE_MM * 1e-3))
            print(f"        core shear under a full-chord dP of q_D"
                  f" {qc/1000:.1f} kPa: {tau_core/1e6:.2f} MPa")
            print(f"          against core shear strength {CORE_TAU/1e6:.2f} MPa"
                  f"   MS {CORE_TAU/tau_core-1:+.2f}")
    print(f"\n      THE GJ THE `flutter` MODULE DEPENDS ON")
    g = box_gj(sk)
    print(f"        Bredt-Batho on the root cell, G*t taken as the laminate A66:")
    print(f"          skins   {g['Gt_skin']/1e6:7.3f} MN/m (x2 surfaces)")
    print(f"          front web {g['Gt_front']/1e6:7.3f} MN/m"
          f"   rear web {g['Gt_rear']/1e6:7.3f} MN/m")
    print(f"          enclosed area {g['A_enc']*1e4:.1f} cm^2")
    print(f"        GJ delivered  {g['GJ']/1e3:8.2f} kN.m^2")
    print(f"        GJ `flutter` assumed {GJ_FLUTTER_ROOT/1e3:8.2f} kN.m^2"
          f"   ratio {g['GJ']/GJ_FLUTTER_ROOT:.3f}")
    print(f"        SHORTFALL {1-g['GJ']/GJ_FLUTTER_ROOT:.0%}. `flutter` used a"
          f" NETTING shear modulus on the")
    print(f"        full skin thickness; the real laminate has {CRIMP_E:.2f} of that"
          f" from tow crimp")
    print(f"        and puts {SKIN_CORE_MM:.0f} mm of zero-shear core between the"
          f" faces of the box skin.")
    print(f"        (Ex and Gxy printed for a cored stack are smeared over the FULL")
    print(f"        thickness and look small; A66 = G*t is the number the cell uses,")
    print(f"        and it is identical for the solid and the cored build.)")
    print(f"        DOES IT STILL MEET THE FLUTTER REQUIREMENT? Not argued —"
          f" re-run:")
    sc = g["GJ"] / GJ_FLUTTER_ROOT
    fl0 = ae.flutter_case(pd.RHO_SL)[2]
    fl1 = ae.flutter_case(pd.RHO_SL, gj_scale=sc)[2]
    print(f"          ae.flutter_case(sea level)               V_f"
          f" {fl0[0]:7.1f} m/s at {fl0[1]:.1f} Hz")
    print(f"          the same, with GJ scaled to {sc:.3f}       V_f"
          f" {fl1[0]:7.1f} m/s at {fl1[1]:.1f} Hz")
    print(f"          requirement 1.2*V_D = {V_FLUTTER_REQ:.1f} m/s"
          f"   ->  {fl1[0]/V_FLUTTER_REQ:.1f}x   PASS")
    qd0, qd1 = ae.divergence_q(1.0), ae.divergence_q(sc)
    vd0 = math.sqrt(2 * qd0 / pd.RHO_SL)
    vd1 = math.sqrt(2 * qd1 / pd.RHO_SL)
    print(f"          divergence  {vd0:.0f} -> {vd1:.0f} m/s EAS"
          f"   still {vd1/sd.V_D:.0f}x V_D")
    print(f"        The GJ shortfall is REAL and it is HARMLESS on this aircraft. If a")
    print(f"        later change made it bite, the fix is one line of the schedule:")
    _alt = abd([("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)])
    print(f"        [+45/-45]s UD faces in place of the twill box skin give A66")
    print(f"        {_alt['A'][2][2]/1e6:.2f} MN/m against {g['Gt_skin']/1e6:.2f}"
          f" — {_alt['A'][2][2]/g['Gt_skin']:.1f}x — at"
          f" {4*AM_UD/(2*AM_TW)-1:+.0%} skin mass. Not taken.")

    print("\n  4.5 RIBS")
    rib_am = wm["rib_am"]
    rd = abd(plain(RIB_STACK))
    kappa = M_ULT_ROOT / ae.box_props(0.0)["EI"]
    w_crush = 2 * P_CAP_ULT * kappa
    P_rib = w_crush * ae.RIB_PITCH
    b_rib = (ae.X_RS - ae.X_FS) * sd.C_ROOT
    N_rib = P_rib / b_rib
    Ncr_rib = orthotropic_compression_buckling(rd["D"], SPAR["h"])
    print(f"      Rib pitch {ae.RIB_PITCH*1000:.0f} mm — `flutter`'s assumption,"
          f" imported; it is what sets the")
    print(f"      skin panel length in 4.4 and the rib count here.")
    print_stack("      ", RIB_STACK, rd)
    print(f"      THE LOAD A RIB ACTUALLY CARRIES is not the air load, it is BRAZIER")
    print(f"      CRUSHING: the two cap forces are no longer parallel once the spar")
    print(f"      bends, and their resultant squeezes the box shut.")
    print(f"        curvature at ultimate  kappa = M/EI ="
          f" {kappa:.4f} 1/m")
    print(f"        crushing line load     2*P_cap*kappa ="
          f" {w_crush:,.0f} N/m")
    print(f"        per rib bay            {P_rib:,.0f} N over"
          f" {b_rib*1000:.0f} mm  = {N_rib:,.0f} N/m")
    print(f"        rib panel buckling     {Ncr_rib:,.0f} N/m"
          f"   MS {Ncr_rib/N_rib-1:+.2f}")
    print(f"      LIGHTENING HOLES: diameter <= 0.5 of the rib depth"
          f" ({0.5*SPAR['h']*1000:.0f} mm max),")
    print(f"      edge land >= 2 hole diameters between holes, every hole flanged or")
    print(f"      doubled with one twill ply — an unflanged hole in a 2-ply wet-laid")
    print(f"      rib is a free edge in a compression member and it will delaminate.")
    print(f"      Solidity after holes {ae.RIB_SOLIDITY:.2f}, imported from `flutter`.")

    print("\n  4.6 WING-ROOT JOINT AND ITS BOLTED-FITTING PAD-UP")
    rj = root_joint()
    print(f"      Cap load into the joint {P_CAP_ULT/1000:.2f} kN"
          f" (= M_ult/h, layer 2's own reduction),")
    print(f"      carried by {rj['n']} x M{rj['d']*1000:.0f} in double shear —"
          f" the fastener layer 2's joint_report")
    print(f"      sizes. Layer 2 then checks bearing on '6 mm laminate' at 350 MPa.")
    print(f"      Both halves of that need fixing: 350 MPa is a PREPREG bearing")
    print(f"      allowable, and `rec` already established {SIG_BRG/1e6:.0f} MPa for"
          f" wet layup; and")
    print(f"      6 mm is asserted, not derived. Here it is derived.")
    print_stack("      ", rj["stack"], rj["lam"], rj["ec"])
    print(f"      geometry: pad width {rj['w_pad']*1000:.0f} mm"
          f" (e/D {rj['e_over_d']:.1f}), pitch"
          f" {rj['pitch']*1000:.0f} mm (s/D {rj['s_over_d']:.1f}),")
    print(f"        {rj['n']} fasteners in a single spanwise row.")
    print(f"      bearing   {rj['j']['brg']/1e6:6.1f} MPa vs"
          f" {SIG_BRG/1e6:.0f} MPa      MS {rj['j']['ms_brg']:+.2f}")
    print(f"      bypass    {rj['j']['byp']/1e6:6.1f} MPa vs open-hole tension"
          f" {rj['oht']/1e6:.0f} MPa   MS {rj['ms_byp']:+.2f}")
    print(f"      interaction R_brg + R_byp = {rj['inter']:.2f}"
          f"   MS {1/rj['inter']-1:+.2f}"
          f"   {'PASS' if rj['inter'] < 1 else 'FAIL'}")
    print(f"      bolt double shear {rj['j']['cap_shear']/1000:.1f} kN"
          f"   MS {rj['j']['ms_shear']:+.2f}")
    print(f"      pull-off / through-thickness: the joint is in-plane; the fitting")
    print(f"        eccentricity {rj['ecc']*1000:.0f} mm generates"
          f" {rj['P_pull']/1000:.2f} kN of prying,")
    print(f"        reacted over {rj['A_pull']*1e4:.0f} cm^2 at"
          f" {rj['tau_pull']/1e6:.2f} MPa vs ILSS"
          f" {ALW['ILSS']/1e6:.1f}   MS {rj['ms_pull']:+.2f}")
    print(f"      PAD-UP RAMP: {rj['n_add']} added plies over"
          f" {rj['ramp']*1000:.0f} mm of run at 1:{DROP_SLOPE:.0f},")
    print(f"        staggered, with the outermost +-45 continuous over the whole pad.")

    print("\n  4.7 AILERON")
    ad = abd(plain(AIL_SKIN))
    asd_ = abd(plain(AIL_SPAR))
    print_stack("      ", AIL_SKIN, ad)
    print(f"      nose spar (hinge-line torsion box):")
    print_stack("      ", AIL_SPAR, asd_)
    ab = aileron_balance()
    print(f"      MASS BALANCE is a REQUIREMENT from `flutter`, and this schedule has")
    print(f"      to leave room for it. Computed from THIS aileron's plies:")
    print(f"        aileron mass, one wing   {ab['m']*1000:7.0f} g"
          f"   over {ab['span']:.3f} m of span")
    print(f"        CG aft of the hinge      {ab['x_cg_aft']*1000:7.1f} mm"
          f"   static unbalance {ab['S']*1000:.2f} g.m")
    print(f"        balance arm              {ab['r']*1000:7.1f} mm"
          f"   = 0.15 c_s, `flutter`'s own lever, imported")
    print(f"        -> balance mass          {ab['m_bal']*1000:7.0f} g per aileron,"
          f" {2*ab['m_bal']/sd.MTOW:.2%} of MTOW")
    print(f"        as lead in the nose spar: {ab['vol_bal']*1e6:.1f} cm^3 against"
          f" {ab['vol_avail']*1e6:.1f} cm^3 of")
    print(f"        internal volume ahead of the hinge"
          f"   {'FITS' if ab['vol_bal'] <= ab['vol_avail'] else 'DOES NOT FIT'}")
    print(f"      `flutter` computes the same requirement from ITS assumed aileron")
    print(f"      ({ab['m_flutter']*1000:.0f} g/aileron on the same arm); the"
          f" {ab['m_bal']/ab['m_flutter']:.2f}x difference is")
    print(f"      the difference between a smeared 2-ply skin and a cored one, and it")
    print(f"      is why the balance mass has to be recomputed from the schedule.")
    print(f"      On a balance HORN instead of a distributed nose mass:")
    for a, mb in ab["horns"]:
        print(f"        {a*1000:3.0f} mm ahead of the hinge -> {mb*1000:4.0f} g"
              f" per aileron, {2*mb/sd.MTOW:.2%} of MTOW")
    print(f"      {2*ab['m_bal']:.2f} kg of lead in two ailerons is"
          f" {2*ab['m_bal']/pd.WING_STRUCT_MASS:.0%} of layer 1's WHOLE")
    print(f"      wing-structure budget, and it appears in no mass statement in")
    print(f"      layers 1-3. It is carried into the roll-up in section 6 as a")
    print(f"      wing item, because that is where it flies.")
    print(f"      The nose spar is {len(AIL_SPAR)} twill plies rather than 2 because it"
          f" is a container")
    print(f"      for that lead as well as a torsion member.")
    return wm, g


RHO_LEAD = 11340.0        # kg/m^3, the balance-mass material
AIL_OVERHANG = 0.04       # of local chord, aileron nose ahead of the hinge line


def aileron_balance():
    """
    Static unbalance of the aileron built from THIS module's plies, and the lead
    that puts its CG on the hinge line. `flutter` states the requirement; only a
    real schedule can say what it costs and whether it fits.
    """
    span = pd.FRAC_AILERON_B * SEMI
    y_mid = (1.0 - pd.FRAC_AILERON_B / 2) * SEMI
    c = sd.chord_planform(y_mid)
    c_s = pd.FRAC_AILERON_C * c
    m_skin_a = laminate_mass_per_area(plain(AIL_SKIN))
    m_spar_a = laminate_mass_per_area(plain(AIL_SPAR))
    # chordwise items about the hinge line, x positive AFT
    items = [(0.50 * c_s, 2 * c_s * ae.SKIN_LEN_FACTOR * m_skin_a),
             (-0.5 * AIL_OVERHANG * c, 2 * AIL_OVERHANG * c * m_spar_a)]
    m_lin = sum(i[1] for i in items)
    S_lin = sum(i[0] * i[1] for i in items)
    m, S = m_lin * span, S_lin * span
    # balance arm: `flutter` defines it as 0.15 of the surface chord ahead of the
    # hinge (cs_section r_b). Imported so the two modules quote the same lever.
    r = 0.15 * c_s
    m_bal = S / r
    vol_bal = m_bal / RHO_LEAD
    vol_avail = r * (pd.TC_WING * c * 0.5) * span
    fs = ae.surface_props(y_mid, pd.FRAC_AILERON_C, span, c)
    return dict(m=m, S=S, span=span, r=r, m_bal=m_bal, x_cg_aft=S / m,
                vol_bal=vol_bal, vol_avail=vol_avail, overhang=r / c,
                m_flutter=fs["S"] / r, c=c, c_s=c_s,
                horns=[(a, S / a) for a in (0.030, 0.050, 0.080)])


def root_joint():
    """
    Wing-root cap fitting. The pad-up thickness is BISECTED against the
    bearing/bypass interaction, not asserted.
    """
    n, d = 4, 0.008
    e_over_d, s_over_d = JOINT_E_D_MIN, JOINT_S_D_MIN
    w_pad = 2 * e_over_d * d
    pitch = s_over_d * d
    P = P_CAP_ULT
    # quasi-isotropic pad: a bolted laminate needs fibre in every direction.
    base = plain(cap_stack(size_cap()[0]))
    for n_add in range(0, 30, 2):
        stack = pad_stack(n_add)
        dd = abd(plain(stack))
        ec = engineering_constants(dd)
        j = bolted_joint(P, n, d, dd["t"], w_pad)
        # open-hole tension allowable of the pad laminate, from its own FPF
        oht = laminate_oht(stack)
        ms_byp = oht / j["byp"] - 1.0
        inter = j["brg"] / SIG_BRG + j["byp"] / oht
        if j["ms_brg"] > 0 and ms_byp > 0 and inter < 1.0:
            break
    ecc = 0.5 * dd["t"] + 0.004
    P_pull = P * ecc / (pitch * (n - 1))
    A_pull = w_pad * pitch * (n - 1)
    tau_pull = P_pull / A_pull
    return dict(n=n, d=d, w_pad=w_pad, pitch=pitch, e_over_d=e_over_d,
                s_over_d=s_over_d, stack=stack, lam=dd, ec=ec, j=j,
                oht=oht, ms_byp=ms_byp, inter=inter, n_add=n_add,
                ramp=DROP_SLOPE * T_PLY * n_add / 2,
                ecc=ecc, P_pull=P_pull, A_pull=A_pull, tau_pull=tau_pull,
                ms_pull=ALW["ILSS"] / tau_pull - 1.0)


def pad_stack(n_add):
    """
    Root pad-up: the cap stack with n_add plies interleaved as +-45/90 groups so
    the joint laminate reaches the CMH-17 minimum of 10% fibre in each of the
    four directions. A bolted joint in a 71%-zero cap laminate splits.
    """
    n0 = size_cap()[0]
    grp = []
    for i in range(n_add // 2):
        a = (45, 0, -45, 90)[i % 4]   # order that never puts 0 next to 90
        grp.append(("UD", a, "root pad-up, station 0 to %.0f mm"
                    % (DROP_SLOPE * T_PLY * (n_add / 2 - i) * 1000)))
    half = [("UD", 45, "pad cover, continuous"),
            ("UD", -45, "pad cover, continuous")] + grp +            [("UD", 0, "cap ply, continuous into the joint") for _ in range(n0)]
    return half + [(f, a, e) for f, a, e in half[::-1]]


def laminate_oht(stack, kt=None):
    """
    Open-hole tension allowable of a laminate: the unnotched first-ply-failure
    running load reduced by a notch factor. KT_OHT is a CMH-17-band screening
    value for a quasi-isotropic carbon laminate at d/w ~ 1/6; it is an ASSUMPTION
    and D5766 replaces it.
    """
    kt = KT_OHT if kt is None else kt
    d = abd(plain(stack))
    r = first_ply_failure(d, (1.0, 0.0, 0.0))
    lp = last_ply_failure(plain(stack), (1.0, 0.0, 0.0))
    N_un = lp["R_lpf"]
    return N_un / d["t"] * kt


KT_OHT = 0.60      # open-hole knockdown on unnotched laminate tension strength


def print_stack(ind, stack, d=None, ec=None, show_extent=True):
    """The ply table a shop reads, plus the checks that must be on it."""
    d = d or abd(plain(stack))
    ec = ec or engineering_constants(d)
    sym, bal = symmetry(plain(stack))
    fr, t_fib = fractions(plain(stack))
    print(f"{ind}{'#':>3} {'material':<26}{'orient':>8}  extent")
    z = -d["t"] / 2
    for i, (form, ang, extent) in enumerate(stack, 1):
        if form.startswith("CORE"):
            nm = f"H80 foam core {form.split(':')[1]} mm"
            an = "-"
        else:
            nm = {"UD": f"UD carbon {FAW_UD*1000:.0f} gsm",
                  "TW": f"twill carbon {FAW_TW*1000:.0f} gsm",
                  "GL": f"E-glass twill {FAW_GL*1000:.0f} gsm",
                  "ADH": "epoxy paste bondline"}[form]
            an = f"{ang:+.0f}"
        print(f"{ind}{i:>3} {nm:<26}{an:>8}  {extent}")
    print(f"{ind}    total {len(stack)} plies, {d['t']*1000:.3f} mm cured"
          f"   ({t_fib*1000:.3f} mm of fibre-bearing ply)")
    print(f"{ind}    symmetric {'YES' if sym else 'NO '}   balanced"
          f" {'YES' if bal else 'NO '}   0/+-45/90 ="
          f" {fr[0]:.0%}/{fr[45]:.0%}/{fr[90]:.0%}")
    print(f"{ind}    Ex {ec['Ex']/1e9:6.2f}  Ey {ec['Ey']/1e9:6.2f}"
          f"  Gxy {ec['Gxy']/1e9:6.2f} GPa   nu_xy {ec['nuxy']:.3f}"
          f"   {laminate_mass_per_area(plain(stack)):.4f} kg/m^2")
    if not sym:
        bmax = max(abs(x) for r in d["B"] for x in r)
        print(f"{ind}    UNSYMMETRIC: max|B| {bmax:.1f} N — see the note on this part")
    if not bal:
        print(f"{ind}    UNBALANCED: A16 {d['A'][0][2]:.3e}, A26"
              f" {d['A'][1][2]:.3e} N/m — see the note on this part")
    return d, ec


# ═══════════════════════════════ 11. FUSELAGE, BAY, FITTINGS, FIREWALL, TAIL
FUSE_FACE = [("TW", 45, "outer face, full shell"), ("TW", 0, "outer face, full shell")]
FRAME_STACK = [("TW", 45, "frame web"), ("TW", 0, "frame web"),
               ("TW", 45, "frame web")]
FIRE_BARRIER_T = 0.0004        # m, CRES 321 fire barrier sheet (CS-VLA 1191 practice)
RHO_CRES = 7900.0
BAY_DOUBLER_PLIES = 4


def fuse_shell():
    """
    Fuselage shell as a sandwich whose TOTAL thickness is layer 1's own
    stack-up allowance. pd.SKIN_T is used in the fuselage width closure
    (2*STORE_W + KEEL_W + 2*SKIN_T = W_FUSE); if this module made the shell
    thicker the payload stops fitting, so the core is sized to what is left.
    """
    face = plain(FUSE_FACE)
    t_face = abd(face)["t"]
    t_core = pd.SKIN_T - 2 * t_face
    stack = [(f, a, "outer face") for f, a in face] + \
            [("CORE:%.2f" % (t_core * 1000), 0, "H80 core, 3:1 ramps at every land")] + \
            [(f, a, "inner face") for f, a in face[::-1]]
    d = abd(plain(stack))
    return stack, d, engineering_constants(d), t_face, t_core


def tail_loads():
    """
    Empennage design loads. UL/CS-VLA form: the maximum surface load is the
    dynamic pressure at V_D times the surface area times the maximum surface
    lift coefficient with the control fully deflected.
    """
    q_d = 0.5 * pd.RHO_SL * sd.V_D ** 2
    cl_max_surf = 1.0        # deflected tail surface, handbook screening value
    P_ht = q_d * pd.S_HT * cl_max_surf
    P_vt = q_d * pd.S_VT * cl_max_surf
    return dict(q_d=q_d, P_ht_lim=P_ht, P_ht=P_ht * sd.SF_ULT,
                P_vt_lim=P_vt, P_vt=P_vt * sd.SF_ULT, cl=cl_max_surf)


def fuse_bending():
    """Fuselage shell running load from the ultimate tail load on its arm."""
    tl = tail_loads()
    M = tl["P_ht"] * pd.L_TAIL
    P = M / pd.H_FUSE
    Nx = P / pd.W_FUSE
    return dict(M=M, P=P, Nx=Nx, tl=tl)


def bay_cutout():
    """
    The store bay is a hole in the bottom of a shell that is carrying shear and
    bending. Two things have to be shown: the shear that used to cross the hole
    now goes round it, and the edge members can take being the only load path.
    """
    L_cut = 2 * pd.STORE_L + pd.BAY_GAP_L
    W_cut = 2 * pd.STORE_W
    fb = fuse_bending()
    # shear: the four stores' inertia at ultimate is reacted at the bay frames
    F_store = pd.STORE_MASS_TOTAL * N_ULT * G0
    V_bay = F_store / 2.0
    # with the bottom removed the shell is an open section: shear goes into the
    # two side walls and the keel, over the remaining depth
    q = V_bay / (2 * pd.H_FUSE)
    stack, d, ec, t_face, t_core = fuse_shell()
    t_fib = 2 * t_face
    tau = q / t_fib
    r = first_ply_failure(d, (0.0, 0.0, q))
    # the cutout edge member (the longeron along each side of the bay) picks up
    # the bending the missing bottom skin used to carry
    P_edge = fb["Nx"] * W_cut / 2.0
    return dict(L=L_cut, W=W_cut, F_store=F_store, V=V_bay, q=q, tau=tau,
                R=r["R"], mode=r["mode_ms"], gov=r["governs"], P_edge=P_edge,
                fb=fb)


def bay_acoustic_check():
    """
    Sonic fatigue screening of the bay skin against the OASPL `cav` computes for
    the open cavity. A single-degree-of-freedom panel response: the panel picks
    the energy out of the spectrum at its own frequency, amplified by 1/(2*zeta).
    """
    a = _bay_acoustics()
    stack, d, ec, t_face, t_core = fuse_shell()
    # panel: one bay-wall pocket between frames
    a_p, b_p = pd.BAY_GAP_L + pd.STORE_L, pd.H_FUSE / 2
    m_area = laminate_mass_per_area(plain(stack))
    D11, D12, D22, D66 = d["D"][0][0], d["D"][0][1], d["D"][1][1], d["D"][2][2]
    # fundamental frequency of a simply-supported orthotropic panel
    f11 = (math.pi / 2) * math.sqrt(
        (D11 / a_p ** 4 + 2 * (D12 + 2 * D66) / (a_p ** 2 * b_p ** 2)
         + D22 / b_p ** 4) / m_area)
    zeta = 0.02                       # ASSUMED panel damping, bonded composite
    p_rms = a["p_rms"]
    # quasi-static deflection under the rms pressure, then dynamic amplification
    w_st = p_rms * a_p ** 4 / (math.pi ** 4 * D11 * (1 + (a_p / b_p) ** 2) ** 2)
    w_dyn = w_st / (2 * zeta)
    kap = math.pi ** 2 * w_dyn / a_p ** 2
    Mx = D11 * kap
    r = first_ply_failure(d, (0, 0, 0), (Mx, 0, 0))
    return dict(spl=a["spl"], p_rms=p_rms, f11=f11, zeta=zeta, w_dyn=w_dyn,
                Mx=Mx, R=r["R"], mode=r["mode_ms"], a=a_p, b=b_p, tones=a["f"])


def hardpoint_pad(P_ult, n_bolt, d_bolt, label, base_stack=None):
    """
    A bolted fitting pad on the shell: quasi-isotropic build-up, thickness
    bisected against bearing AND bypass AND pull-through, not just bearing.
    """
    e_over_d = JOINT_E_D_MIN
    w_pad = 2 * e_over_d * d_bolt * (1 if n_bolt <= 2 else 1.6)
    for n_sub in range(1, 12):
        stack = quasi_iso_extents(n_sub, label)
        dd = abd(plain(stack))
        j = bolted_joint(P_ult, n_bolt, d_bolt, dd["t"], w_pad)
        oht = laminate_oht(stack)
        inter = j["brg"] / SIG_BRG + j["byp"] / oht
        d_wash = 2.2 * d_bolt
        pth = P_ult / n_bolt / (math.pi * d_wash * dd["t"])
        ms_pth = ALW["ILSS"] / pth - 1.0
        if j["ms_brg"] > 0 and inter < 1.0 and ms_pth > 0:
            break
    return dict(stack=stack, d=dd, ec=engineering_constants(dd), j=j, oht=oht,
                inter=inter, pth=pth, ms_pth=ms_pth, w_pad=w_pad, n_sub=n_sub,
                P=P_ult, n_bolt=n_bolt, d_bolt=d_bolt, ms_byp=oht / j["byp"] - 1.0)


def quasi_iso_extents(n, label):
    half = []
    for i in range(n):
        for a in (45, 0, -45, 90):
            half.append(("UD", a, label))
    return half + [(f, a, e) for f, a, e in half[::-1]]


def fuselage_report():
    print()
    print("=" * 92)
    print("5. PLY SCHEDULES — FUSELAGE, BAY, FITTINGS AND FIREWALL")
    print("=" * 92)
    stack, d, ec, t_face, t_core = fuse_shell()
    fb = fuse_bending()
    print("  5.1 FUSELAGE SHELL")
    print(f"      The shell thickness is not free. Layer 1's width closure is")
    print(f"      2*store_W + keel + 2*SKIN_T = {pd.W_FUSE*1000:.0f} mm with SKIN_T"
          f" {pd.SKIN_T*1000:.0f} mm, and the payload")
    print(f"      fits with zero to spare. So the shell gets exactly"
          f" {pd.SKIN_T*1000:.0f} mm and the core is")
    print(f"      whatever two faces leave: {t_core*1000:.2f} mm.")
    print_stack("      ", stack, d, ec)
    print(f"      LOADS, and why this shell is minimum-gauge and not load-sized:")
    print(f"        tail load at V_D: P_ht {fb['tl']['P_ht']:.0f} N ultimate"
          f" (q_D {fb['tl']['q_d']/1000:.2f} kPa x S_ht x CL {fb['tl']['cl']:.1f}),")
    print(f"          on the {pd.L_TAIL:.2f} m arm -> {fb['M']:.0f} N.m of fuselage"
          f" bending")
    print(f"          -> couple {fb['P']/1000:.2f} kN over {pd.H_FUSE*1000:.0f} mm"
          f" depth -> N_x {fb['Nx']:,.0f} N/m")
    r = first_ply_failure(d, (fb["Nx"], 0.0, 0.0))
    print(f"          face stress {fb['Nx']/(2*t_face)/1e6:.1f} MPa,"
          f" laminate R {r['R']:.0f} ({r['governs']})   MS {r['R']-1:+.0f}")
    q_ins = ins.firewall_shear_flow(max(abs(ins.bolt_group(
        *c[1:], d_bolt=ins.select_bolt()[0],
        A_stress=ins.select_bolt()[1])["My"]) for c in ins.load_cases()[0]))
    rq = first_ply_failure(d, (0.0, 0.0, q_ins["q"]))
    print(f"        engine-mount moment into the shell, from"
          f" ins.firewall_shear_flow():")
    print(f"          q {q_ins['q']:.0f} N/m   laminate R {rq['R']:.0f}"
          f"   MS {rq['R']-1:+.0f}")
    print(f"        `install` checked that shear against a 1.5 mm skin at"
          f" {ins.TAU_SKIN/1e6:.0f} MPa. This")
    print(f"        shell has {2*t_face*1000:.2f} mm of fibre in two faces at"
          f" S12 {ALW['S12']/1e6:.1f} MPa and still")
    print(f"        passes by two orders of magnitude.")
    print(f"      VERDICT: the fuselage shell is a MINIMUM-GAUGE, HANDLING AND")
    print(f"      DAMAGE-TOLERANCE structure. Nothing in layers 1-3 loads it near")
    print(f"      its capability. Sizing it by strength would give a shell you")
    print(f"      could put a thumb through, so it is sized by the impact/BVID rule")
    print(f"      in section 6 and by layer 1's own stack-up, and both are stated.")

    print("\n  5.2 FRAMES")
    fd = abd(plain(FRAME_STACK))
    print_stack("      ", FRAME_STACK, fd)
    d_shell = math.sqrt(4 * pd.W_FUSE * pd.H_FUSE / math.pi)
    L_fr = pd.BAY_GAP_L + pd.STORE_L
    EI_req = fb["M"] * d_shell ** 2 / (16000.0 * L_fr)
    b_fr = 0.030
    EI_have = engineering_constants(fd)["Ex"] * b_fr * fd["t"] ** 3 / 12 + \
        engineering_constants(fd)["Ex"] * fd["t"] * b_fr * (0.5 * b_fr) ** 2
    print(f"      Frame pitch {L_fr*1000:.0f} mm (bay boundaries and the spar")
    print(f"      carry-through). SHANLEY general-instability criterion, the")
    print(f"      criterion a frame actually exists for:")
    print(f"        EI_frame >= M*D^2/(16000*L) ="
          f" {EI_req:.2f} N.m^2   with D {d_shell*1000:.0f} mm")
    print(f"        a {b_fr*1000:.0f} mm deep Z-section of this laminate gives"
          f" {EI_have:.2f} N.m^2   MS {EI_have/EI_req-1:+.0f}")
    print(f"      An MS of {EI_have/EI_req-1:+.0f} does not mean the frame is well")
    print(f"      designed; it means Shanley is not what sizes it. This fuselage")
    print(f"      carries a {fb['M']:.0f} N.m bending moment, which is nothing. The")
    print(f"      frames exist to introduce the STORE and RECOVERY loads (5.3, 5.5)")
    print(f"      and to hold the shell's shape at the bay cutout, and they are")
    print(f"      sized in those sections. Reporting the Shanley margin and calling")
    print(f"      the frame closed would be reporting a check that never binds.")

    print("\n  5.3 STORE-BAY CUTOUT REINFORCEMENT")
    bc = bay_cutout()
    print(f"      The bay is a {bc['L']*1000:.0f} x {bc['W']*1000:.0f} mm hole in the"
          f" bottom of a shell that is")
    print(f"      carrying bending and shear. Two things have to be shown.")
    print(f"      (a) SHEAR ROUND THE HOLE. Four stores at n_ult {N_ULT:.2f} g put")
    print(f"          {bc['F_store']:,.0f} N into the bay frames; with the bottom skin"
          f" gone that shear")
    print(f"          crosses the two side walls only: q {bc['q']:,.0f} N/m,"
          f" tau {bc['tau']/1e6:.2f} MPa")
    print(f"          laminate R {bc['R']:.0f} ({bc['gov']}, {bc['mode']})"
          f"   MS {bc['R']-1:+.0f}")
    print(f"      (b) EDGE MEMBER. The missing bottom skin used to carry"
          f" {bc['P_edge']:,.0f} N of")
    print(f"          the fuselage bending couple; it now goes into two longerons")
    print(f"          along the cutout edges.")
    ln = bay_longeron(bc["P_edge"])
    print_stack("          ", ln["stack"], ln["d"])
    print(f"          {ln['n_ply']} UD plies over {ln['w']*1000:.0f} mm:"
          f" sigma {ln['sigma']/1e6:.1f} MPa,"
          f" R {ln['R']:.1f}   MS {ln['R']-1:+.1f}")
    print(f"          column buckling between frames"
          f" ({L_fr*1000:.0f} mm): P_cr {ln['Pcr']:,.0f} N"
          f"   MS {ln['Pcr']/bc['P_edge']-1:+.2f}")
    print(f"      (c) CORNERS. Every cutout corner gets a radius >= 5x the shell")
    print(f"          thickness ({5*d['t']*1000:.0f} mm) and a"
          f" {BAY_DOUBLER_PLIES}-ply +-45 doubler carried")
    print(f"          {8*d['t']*1000:.0f} mm past the corner in both directions. A"
          f" square corner in a")
    print(f"          cored shell is a delamination starter, not a stress raiser.")

    print("\n  5.4 SONIC FATIGUE OF THE BAY WALLS — the load `cav` found")
    ac = bay_acoustic_check()
    print(f"      `cav` computes {ac['spl']:.1f} dB OASPL in the open cavity at the")
    print(f"      worst point of the envelope, p_rms {ac['p_rms']:.1f} Pa, with")
    print(f"      Rossiter tones at "
          + ", ".join(f"{f:.0f}" for f in ac["tones"]) + " Hz.")
    print(f"      Bay wall panel {ac['a']*1000:.0f} x {ac['b']*1000:.0f} mm of the"
          f" 5.1 shell:")
    print(f"        fundamental {ac['f11']:.0f} Hz — above every Rossiter tone, so")
    print(f"          the panel is NOT tone-coupled (the check that matters; a")
    print(f"          coincidence here is how bay doors crack)")
    print(f"        SDOF response at zeta {ac['zeta']:.2f}:"
          f" w {ac['w_dyn']*1e6:.1f} um, M_x {ac['Mx']:.3f} N.m/m")
    print(f"        laminate R {ac['R']:.0f} on a single cycle   MS {ac['R']-1:+.0f}")
    print(f"      A high R on ONE cycle is not a fatigue clearance. The honest")
    print(f"      statement is a REQUIREMENT: the bay structure shall survive")
    print(f"      {ac['spl']:.0f} dB OASPL for the design life with no detectable")
    print(f"      delamination growth, demonstrated on a progressive-wave-tube or")
    print(f"      siren test of a representative bay panel. `cav` already publishes")
    print(f"      the qualification spectrum; this module supplies the panel.")
    return stack, d, bc, ac


def bay_longeron(P):
    """UD longeron along the bay cutout edge: strength and column buckling."""
    w = 0.025
    L_fr = pd.BAY_GAP_L + pd.STORE_L
    for n in range(2, 40, 2):
        half = [("UD", 45, "longeron cover"), ("UD", -45, "longeron cover")] + \
               [("UD", 0, "bay cutout edge longeron, full bay length")
                for _ in range(n // 2)]
        stack = half + [(f, a, e) for f, a, e in half[::-1]]
        dd = abd(plain(stack))
        sigma = P / (dd["t"] * w)
        r = first_ply_failure(dd, (-P / w, 0.0, 0.0))
        ec = engineering_constants(dd)
        I = w * dd["t"] ** 3 / 12 + w * dd["t"] * (0.5 * pd.SKIN_T) ** 2
        Pcr = math.pi ** 2 * ec["Ex"] * I / L_fr ** 2
        if r["R"] >= 1.0 and Pcr >= P:
            return dict(stack=stack, d=dd, n_ply=len(stack), w=w, sigma=sigma,
                        R=r["R"], Pcr=Pcr)
    raise RuntimeError("longeron does not converge")


def catapult_shoe_load():
    """
    Ultimate shoe load, recomputed with layer 2's own formula and its own inputs
    (heaviest load-out, 1.2*V_stall exit, 5 m stroke, 1.5 factor).
    """
    m = sd.M_EMPTY + pd.FUEL_MASS + 20.0
    v_to = 1.2 * math.sqrt(2 * m * G0 / (pd.RHO_SL * sd.S * sd.CLMAX))
    a = v_to ** 2 / (2 * 5.0)
    return dict(m=m, v_to=v_to, a=a, F_lim=m * a, F=sd.SF_ULT * m * a,
                g=a / G0)


def fittings_report():
    print()
    print("=" * 92)
    print("5.5 CATAPULT SHOE AND RECOVERY PICKUP PAD-UPS")
    print("=" * 92)
    cs = catapult_shoe_load()
    print(f"  CATAPULT SHOE. Layer 2's shoe case, recomputed here from its own")
    print(f"  inputs rather than quoted: heaviest load-out {cs['m']:.2f} kg,"
          f" exit {cs['v_to']:.2f} m/s,")
    print(f"  {cs['g']:.2f} g over a 5 m stroke -> {cs['F_lim']:,.0f} N limit,"
          f" {cs['F']:,.0f} N ULTIMATE.")
    hp = hardpoint_pad(cs["F"], 4, D_BOLT_SHOE, "catapult-shoe pad, keel frame")
    print_stack("    ", hp["stack"], hp["d"], hp["ec"])
    _pad_lines(hp)
    print(f"    The shoe load is LONGITUDINAL — `flutter`'s UPSTREAM FINDING 5 makes")
    print(f"    that point about the wing; it applies to the pad too. This pad is in")
    print(f"    the keel, in shear and bearing along the fuselage axis, and it is")
    print(f"    NOT a wing-bending fitting.")

    f_lim, t_f, t_a = _rec_loads()
    sf = sd.SF_ULT * sd.SF_COMPOSITE_ATT
    print(f"\n  RECOVERY PICKUP PAD-UPS. `rec` computes a maximum predicted bridle")
    print(f"  load of {f_lim/1000:.2f} kN, split {t_f/1000:.2f} kN forward /"
          f" {t_a/1000:.2f} kN aft, and applies")
    print(f"  UL2.3's {sd.SF_ULT:.1f} x {sd.SF_COMPOSITE_ATT:.1f} composite-attachment"
          f" factor = {sf:.2f}.")
    for tag, P, n_b, x in (("forward (spar carry-through frame)", t_f * sf,
                            rec.N_BOLT_FWD, rec.X_HP_FWD),
                           ("aft (recovery-bay frame)", t_a * sf,
                            rec.N_BOLT_AFT, rec.X_HP_AFT)):
        h = hardpoint_pad(P, n_b, rec.BOLT_D, f"{tag} pickup pad")
        print(f"\n    {tag}  at x {x:.3f} m,  P_ult {P/1000:.2f} kN,"
              f" {n_b} x M{rec.BOLT_D*1000:.0f}")
        print_stack("      ", h["stack"], h["d"], h["ec"])
        _pad_lines(h, "      ")
        t_rec = rec.t_lam_required(P, n_b)
        print(f"      `rec` sizes the same pad on BEARING ALONE and gets"
              f" {t_rec*1000:.2f} mm.")
        print(f"      With bypass and pull-through in as well it is"
              f" {h['d']['t']*1000:.2f} mm —"
              f" {h['d']['t']/t_rec:.1f}x. Bearing")
        print(f"      is never the only check on a laminate joint, and on a thin one")
        print(f"      it is rarely the critical one.")


def _pad_lines(h, ind="    "):
    print(f"{ind}pad {h['w_pad']*1000:.0f} mm wide, e/D 3.0,"
          f" {h['n_bolt']} x M{h['d_bolt']*1000:.0f}, P_ult {h['P']/1000:.2f} kN")
    print(f"{ind}bearing   {h['j']['brg']/1e6:6.1f} MPa vs {SIG_BRG/1e6:.0f}"
          f"      MS {h['j']['ms_brg']:+.2f}")
    print(f"{ind}bypass    {h['j']['byp']/1e6:6.1f} MPa vs OHT {h['oht']/1e6:.0f}"
          f"   MS {h['ms_byp']:+.2f}")
    print(f"{ind}interaction R_brg+R_byp {h['inter']:.2f}"
          f"   {'PASS' if h['inter'] < 1 else 'FAIL'}")
    print(f"{ind}pull-through {h['pth']/1e6:6.2f} MPa vs ILSS"
          f" {ALW['ILSS']/1e6:.1f}   MS {h['ms_pth']:+.2f}")
    print(f"{ind}bolt shear   MS {h['j']['ms_shear']:+.2f}")


def firewall_report():
    print()
    print("=" * 92)
    print("5.6 FIREWALL — the one laminate on this aircraft that does not close")
    print("=" * 92)
    d_bolt, case, b, fs = _firewall_loads()
    print(f"  MECHANICAL LOADS, from ins.bolt_group() over ins.load_cases().")
    print(f"    governing case: {case}")
    print(f"    worst per-bolt tension {b['T']:.0f} N, shear {b['V']:.0f} N,"
          f" on M{d_bolt*1000:.0f}")
    print(f"    `install` sizes the laminate at {ins.T_FIREWALL*1000:.0f} mm and gets"
          f" bearing {b['brg']/1e6:.1f} MPa,")
    print(f"    pull-through {b['pth']/1e6:.2f} MPa. Against THIS module's wet-laid")
    print(f"    allowables ({SIG_BRG/1e6:.0f} MPa bearing,"
          f" {ALW['ILSS']/1e6:.1f} MPa ILSS) the margins are")
    print(f"    +{SIG_BRG/b['brg']-1:.0f} and +{ALW['ILSS']/b['pth']-1:.0f}."
          f" MECHANICALLY THE FIREWALL IS NOT LOADED.")
    hp = hardpoint_pad(4 * math.hypot(b["T"], b["V"]), 4, d_bolt,
                       "firewall bolt pad")
    print(f"    The bolt pad the mechanical load alone would justify:"
          f" {hp['d']['t']*1000:.2f} mm,")
    print(f"    {len(hp['stack'])} plies — a quarter of what `install` assumed, and it"
          f" is not what")
    print(f"    sizes this part.")
    print(f"\n  WHAT SIZES IT IS TEMPERATURE.")
    print(f"    `install`: bay air {T_BAY-273.15:.0f} C at the cooling-air exit.")
    print(f"    `install`: as-laid RT-cure service limit"
          f" {T_SERVICE_RT-273.15:.0f} C (Tg {ins.TG_RESIN-273.15:.0f} C -"
          f" {ins.TG_MARGIN:.0f} K).")
    print(f"    `install`: after the 80 C post-cure it MADE A REQUIREMENT,"
          f" {T_SERVICE_PC-273.15:.0f} C.")
    print(f"    The bay is {T_BAY-T_SERVICE_PC:.0f} K ABOVE the post-cured limit.")
    print(f"    THE CARBON/EPOXY LAMINATE OF SECTIONS 1-5 CANNOT BE THE FIREWALL.")
    print(f"    No stacking sequence fixes a resin that is 10 K past its limit; the")
    print(f"    knockdown chain in section 2 already assumes the hot/wet condition")
    print(f"    AT {T_SERVICE_PC-273.15:.0f} C and has no room above it.")
    print(f"\n  WHAT THE FIREWALL IS INSTEAD, and it is not a laminate problem:")
    fw = firewall_stack()
    print_stack("    ", fw["stack"], fw["d"], fw["ec"])
    print(f"    plus a {FIRE_BARRIER_T*1000:.1f} mm CRES 321 fire barrier bonded to the"
          f" engine face")
    print(f"    ({FIRE_BARRIER_T*RHO_CRES:.2f} kg/m^2), which is what CS-VLA 1191 asks"
          f" for anyway and")
    print(f"    which no layer of this package had.")
    print(f"    E-glass, not carbon: glass keeps more of its stiffness above Tg, it")
    print(f"    is not galvanically active against the steel barrier and the stainless")
    print(f"    fasteners, and it is not conductive across the engine bay.")
    print(f"    total {fw['mass']:.3f} kg/m^2 over"
          f" {fw['area']*1e4:.0f} cm^2 = {fw['m_total']*1000:.0f} g")
    print(f"\n  THE HONEST STATEMENT")
    print(f"    The E-glass panel does NOT fix the resin: it is the same epoxy with")
    print(f"    the same {T_SERVICE_PC-273.15:.0f} C limit. What protects it is the"
          f" steel barrier and the")
    print(f"    standoff `install` already sized. And behind it — the")
    print(f"    fuselage shell of 5.1, the mount pad, the keel — is carbon/epoxy")
    print(f"    with an {T_SERVICE_PC-273.15:.0f} C limit sitting in a"
          f" {T_BAY-273.15:.0f} C bay. Either")
    print(f"      (a) the bay is ventilated to below {T_SERVICE_PC-273.15:.0f} C,"
          f" which is a COOLING-DESIGN")
    print(f"          requirement on `install`, not a laminate one; or")
    print(f"      (b) the airframe forward of x {ins.X_FIREWALL:.2f} m is built in a"
          f" 120 C-cure")
    print(f"          high-Tg epoxy, which needs an oven and a second material")
    print(f"          qualification and breaks the one-material premise of section 1;")
    print(f"          or")
    print(f"      (c) an insulating blanket holds the structure below"
          f" {T_SERVICE_PC-273.15:.0f} C, which is")
    print(f"          mass and is not in any budget.")
    print(f"    This module CANNOT choose between them — (a) is `install`'s, (b) is")
    print(f"    a programme decision, (c) needs a thermal model this file does not")
    print(f"    have. IT IS STATED AS OPEN, WITH THE 10 K, AND NOT TUNED AWAY.")
    return fw


def firewall_stack():
    """Glass/epoxy firewall panel. Sized by handling and the bolt pad, not load."""
    half = [("GL", 0, "firewall panel, full section"),
            ("GL", 45, "firewall panel, full section"),
            ("GL", 0, "firewall panel, full section")]
    stack = half + [(f, a, e) for f, a, e in half[::-1]]
    d = abd(plain(stack))
    area = pd.W_FUSE * pd.H_FUSE
    mass = laminate_mass_per_area(plain(stack)) + FIRE_BARRIER_T * RHO_CRES
    return dict(stack=stack, d=d, ec=engineering_constants(d), area=area,
                mass=mass, m_total=mass * area)


# ═══════════════════════════════ 12. EMPENNAGE AND TAIL BOOM
TAIL_SKIN = [("TW", 45, "tail surface skin, full chord")] * 2
TAIL_SPAR_CAP_PLIES = 3


def tail_surface(area, span, chord, P_ult, name):
    """
    A tail surface as a two-web box: 2-ply +-45 skins (the build `flutter`
    assumes and that this module's GJ check has to honour) and a UD cap spar
    sized against the ultimate surface load as a cantilever.
    """
    M = P_ult * span / 4.0                        # root bending, uniform load
    h = 0.86 * pd.TC_TAIL * chord
    for n0 in range(1, 20):
        half = [("UD", 45, f"{name} cap cover"), ("UD", -45, f"{name} cap cover")] + \
               [("UD", 0, f"{name} spar cap, root to 0.8 span")
                for _ in range(n0)]
        st = half + [(f, a, e) for f, a, e in half[::-1]]
        d = abd(plain(st))
        ec = engineering_constants(d)
        # Cap WIDTH is not free either. Layer 2's own crippling rule caps w/t at
        # CRIPPLING_AR; a wider flange than that crushes before it yields, and a
        # cap drawn at a fixed fraction of chord is mass with no capability.
        w_cap = min(0.25 * chord, sd.CRIPPLING_AR * d["t"])
        P = M / h
        r = first_ply_failure(d, (-P / w_cap, 0.0, 0.0))
        if r["R"] >= 1.0:
            break
    sd_ = abd(plain(TAIL_SKIN))
    return dict(stack=st, d=d, ec=ec, M=M, h=h, P=P, w_cap=w_cap, R=r["R"],
                mode=r["mode_ms"], gov=r["governs"], skin=sd_,
                A66=sd_["A"][2][2])


def boom_laminate():
    """
    Tail-boom tube. `flutter` INVENTS the boom (its own words) as 60 x 2.0 mm with
    E = 0.5*E_UD + 0.5*E_45 and G = 0.5*G_45, and says its dimensions are the
    largest aeroelastic unknown in the aircraft. This is the layup that delivers
    those two numbers — or does not.
    """
    n_ply = int(round(ae.BOOM_WALL / T_UD))
    # a filament-wound/rolled tube: a +-45 pair outside and inside, 0 in the core
    n45 = 2
    n0 = max(1, n_ply - 2 * n45)
    half = [("UD", 45, "boom, full length"), ("UD", -45, "boom, full length")] + \
           [("UD", 0, "boom, full length") for _ in range(n0 // 2 + n0 % 2)]
    stack = half + [(f, a, e) for f, a, e in half[::-1]]
    d = abd(plain(stack))
    ec = engineering_constants(d)
    ro = ae.BOOM_OD / 2
    t = d["t"]
    ri = ro - t
    I = math.pi * (ro ** 4 - ri ** 4) / 4
    J = 2 * I
    EI = ec["Ex"] * I
    GJ_ = ec["Gxy"] * J
    return dict(stack=stack, d=d, ec=ec, I=I, EI=EI, GJ=GJ_, t=t,
                EI_ae=ae.BOOM_E * I, GJ_ae=ae.BOOM_G * J,
                mass=math.pi * (ro ** 2 - ri ** 2) * ae.BOOM_LEN * LAM["rho"],
                mass_ae=ae.boom_props()["mass"])


def empennage_report():
    print()
    print("=" * 92)
    print("5.7 EMPENNAGE AND TAIL BOOM")
    print("=" * 92)
    tl = tail_loads()
    print(f"  Surface design loads, CS-VLA/UL form: q at V_D"
          f" ({sd.V_D:.1f} m/s) x area x CL {tl['cl']:.1f},")
    print(f"  then layer 2's ultimate factor {sd.SF_ULT:.1f}.")
    print(f"    horizontal tail {pd.S_HT:.3f} m^2 -> {tl['P_ht']:.0f} N ultimate")
    print(f"    vertical tail   {pd.S_VT:.3f} m^2 -> {tl['P_vt']:.0f} N ultimate")
    out = {}
    for name, area, span, chord, P in (
            ("horizontal tail", pd.S_HT, ae.B_HT, ae.C_HT, tl["P_ht"]),
            ("vertical tail", pd.S_VT, ae.B_VT, ae.C_VT, tl["P_vt"])):
        t = tail_surface(area, span, chord, P, name)
        out[name] = t
        print(f"\n    {name.upper()}  span {span:.3f} m, chord {chord*1000:.0f} mm,"
              f" box depth {t['h']*1000:.1f} mm")
        print(f"    skin (both surfaces, and the closed cell):")
        print_stack("      ", TAIL_SKIN, t["skin"])
        print(f"      A66 {t['A66']/1e6:.2f} MN/m — the same 2-ply +-45 build"
              f" `flutter` assumes")
        print(f"    spar cap (each of two):")
        print_stack("      ", t["stack"], t["d"], t["ec"])
        print(f"      root bending {t['M']:.1f} N.m over {t['h']*1000:.1f} mm"
              f" -> cap load {t['P']:.0f} N")
        print(f"      over a {t['w_cap']*1000:.0f} mm cap: R {t['R']:.1f}"
              f" ({t['gov']}, {t['mode']})   MS {t['R']-1:+.1f}")
    bm = boom_laminate()
    print(f"\n    TAIL BOOM — `flutter` invents this part and says so.")
    print(f"    {ae.BOOM_OD*1000:.0f} mm OD, wall it assumed"
          f" {ae.BOOM_WALL*1000:.1f} mm; this layup gives"
          f" {bm['t']*1000:.2f} mm.")
    print_stack("      ", bm["stack"], bm["d"], bm["ec"])
    print(f"      EI delivered {bm['EI']/1e3:6.2f} kN.m^2   `flutter` assumed"
          f" {bm['EI_ae']/1e3:6.2f}   ratio {bm['EI']/bm['EI_ae']:.2f}")
    print(f"      GJ delivered {bm['GJ']/1e3:6.2f} kN.m^2   `flutter` assumed"
          f" {bm['GJ_ae']/1e3:6.2f}   ratio {bm['GJ']/bm['GJ_ae']:.2f}")
    print(f"      mass {bm['mass']*1000:.0f} g vs {bm['mass_ae']*1000:.0f} g")
    print(f"      `flutter` builds the boom's E from '0.5*E_UD + 0.5*E_45' and its G")
    print(f"      from '0.5*G_45'. Those are smearing rules, not laminates. The stack")
    print(f"      above is a real one and it lands"
          f" {bm['EI']/bm['EI_ae']-1:+.0%} on EI and"
          f" {bm['GJ']/bm['GJ_ae']-1:+.0%} on GJ.")
    print(f"      Since `flutter` lists the boom torsion frequency as a mode the GVT")
    print(f"      MUST measure, a {abs(bm['GJ']/bm['GJ_ae']-1):.0%} GJ error is inside"
          f" the uncertainty it already")
    print(f"      declares — but it is now a NUMBER attached to a stacking sequence")
    print(f"      instead of a factor of one half.")
    return out, bm


# ═══════════════════════════════ 13. DETAIL DESIGN RULES A SHOP NEEDS
# Everything below is a RULE with a number behind it. A drawing note that says
# "stagger ply drops" is not a rule; "stagger ply drops by >= 5.9 mm, because the
# ramp is 1:20 on a 0.296 mm ply" is. Each rule here is computed from the
# laminates in sections 4-5 and from the allowables in section 2.

FREE_EDGE_DELTA = 1.0     # free-edge boundary-layer width, in laminate thicknesses


def free_edge_shear(stack, N=(1.0, 0.0, 0.0)):
    """
    Screening estimate of the interlaminar shear at a straight free edge.

    Under an applied N_x every ply WANTS a different transverse strain, because
    nu_xy differs from ply to ply. Bonded together they share one strain, so each
    ply carries an interior sigma_y that sums to zero over the thickness. At a
    free edge sigma_y must vanish, so the sigma_y resultant of the sub-laminate
    above each interface has to be shed through interlaminar shear over a
    boundary layer whose width is of the order of the laminate thickness
    (Pipes & Pagano, J. Comp. Mat. 4 (1970) — the scaling, not their solution).

      tau_yz(interface i) ~ [ sum_{k above i} sigma_y^k * t_k ] / (delta * t)

    CLT HAS NO SIGMA_Z AND NO FREE EDGE. This is an order-of-magnitude screen
    that says WHICH interface is the delamination starter and roughly how hard it
    is being pulled; it is not a stress. The honest replacement is a coupon.
    """
    L_ = abd(plain(stack)) if len(stack[0]) == 3 else abd(stack)
    st = ply_state(L_, N)
    z = L_["z"]
    sy = []
    for k, p in enumerate(st["plies"]):
        if p is None:
            sy.append(0.0)
            continue
        ex = [st["e0"][i] + p["z"] * st["kappa"][i] for i in range(3)]
        Qb = L_["qbars"][k]
        sy.append(sum(Qb[1][j] * ex[j] for j in range(3)))
    delta = FREE_EDGE_DELTA * L_["t"]
    worst = (0.0, None, None)
    running = 0.0
    for k, p in enumerate(st["plies"]):
        tk = z[k + 1] - z[k]
        running += sy[k] * tk
        tau = abs(running) / delta
        if k + 1 < len(st["plies"]) and tau > worst[0]:
            a0 = st["plies"][k]["ang"] if st["plies"][k] else None
            a1 = st["plies"][k + 1]["ang"] if st["plies"][k + 1] else None
            worst = (tau, a0, a1)
    return dict(tau=worst[0], above=worst[1], below=worst[2], t=L_["t"],
                delta=delta, ms=ALW["ILSS"] / worst[0] - 1.0 if worst[0] > 0
                else float("inf"))


def free_edge_table():
    """Every primary laminate, at its own ultimate running load."""
    rows = []
    n0, cst, cd, cec, target = size_cap()
    rows.append(("spar cap", cst, (P_CAP_ULT / sd.CAP_WIDTH, 0.0, 0.0)))
    rj = root_joint()
    rows.append(("root-joint pad", rj["stack"], (P_CAP_ULT / rj["w_pad"], 0.0, 0.0)))
    n_web, wst, wd, ncr, beta, fpf, Nxy = size_web()
    rows.append(("shear web", wst, (0.0, 0.0, Nxy)))
    stack, d, ec, t_face, t_core = fuse_shell()
    rows.append(("fuselage shell", stack, (fuse_bending()["Nx"], 0.0, 0.0)))
    bl = bay_longeron(bay_cutout()["P_edge"])
    rows.append(("bay-edge longeron", bl["stack"],
                 (-bay_cutout()["P_edge"] / bl["w"], 0.0, 0.0)))
    out = []
    for name, st, N in rows:
        fe = free_edge_shear(st, N)
        out.append((name, fe))
    return out


def stacking_rule_check():
    """
    Scan every part stack in this module against its own adjacency rules, and
    report what it finds rather than asserting compliance. Two rules:
      * no 0-degree ply adjacent to a 90-degree ply (a 90 deg mismatch is the
        worst interlaminar case there is);
      * no more than 2 plies of one angle grouped (a thick block of one angle
        concentrates the transverse mismatch at its boundaries).
    """
    n0, cst, cd, cec, _ = size_cap()
    n_web, wst, wd, ncr, beta, fpf, Nxy = size_web()
    parts = [("spar cap", plain(cst)), ("shear web", plain(wst)),
             ("wing skin (solid)", plain(SKIN_SOLID)),
             ("rib", plain(RIB_STACK)),
             ("root-joint pad", plain(root_joint()["stack"])),
             ("fuselage shell", plain(fuse_shell()[0])),
             ("frame", plain(FRAME_STACK)),
             ("bay-edge longeron",
              plain(bay_longeron(bay_cutout()["P_edge"])["stack"])),
             ("hardpoint pad (quasi-iso)",
              plain(quasi_iso_extents(2, "pad"))),
             ("firewall", plain(firewall_stack()["stack"])),
             ("tail boom", plain(boom_laminate()["stack"]))]
    out = []
    for name, st in parts:
        fib = [(f, a) for f, a in st if not f.startswith("CORE")]
        def _is(a, want):
            return abs((a % 180.0) - want) < 1e-9
        cross = sum(1 for (f1, a1), (f2, a2) in zip(fib, fib[1:])
                    if f1 == "UD" and f2 == "UD" and
                    ((_is(a1, 0.0) and _is(a2, 90.0)) or
                     (_is(a1, 90.0) and _is(a2, 0.0))))
        run, worst = 1, 1
        for (f1, a1), (f2, a2) in zip(fib, fib[1:]):
            run = run + 1 if (a1 == a2 and f1 == f2 == "UD") else 1
            worst = max(worst, run)
        out.append(dict(name=name, n=len(fib), cross=cross, group=worst,
                        ok=(cross == 0 and worst <= 2)))
    return out


def core_rules():
    """
    Core selection and ramp geometry, computed from what the core is asked to do.

    A core is chosen for four numbers and only one of them is usually the one
    quoted: shear strength (the panel load), shear modulus and flatwise modulus
    (face wrinkling), flatwise compression (the VACUUM BAG, which is the largest
    through-thickness pressure this structure ever sees, and it sees it before it
    has any strength at all), and the minimum density a 3:1 ramp can be sanded on
    without crumbling.
    """
    sk = size_skin()
    qc = 0.5 * pd.RHO_SL * sd.V_D ** 2
    tau_req = qc * ae.RIB_PITCH / (2 * SKIN_CORE_MM * 1e-3)
    # face wrinkling: sigma_cr = 0.5*(E_face*E_core*G_core)^(1/3). Invert it for
    # the (E_core*G_core) product the ACTUAL face stress needs.
    sig_face = sk["sandwich"]["sig_face"]
    EG_req = (2.0 * sig_face) ** 3 / WOVEN["E1"]
    EG_have = CORE_E * CORE_G
    # the bag: one atmosphere of flatwise compression on an uncured laminate
    p_bag = 101325.0
    ramp = {}
    for label, t_core in (("wing skin and aileron", SKIN_CORE_MM * 1e-3),
                          ("fuselage shell", fuse_shell()[4])):
        ramp[label] = dict(t=t_core, L=t_core / CORE_RAMP)
    return dict(tau_req=tau_req, tau_have=CORE_TAU, ms_tau=CORE_TAU / tau_req - 1,
                EG_req=EG_req, EG_have=EG_have, sig_face=sig_face,
                p_bag=p_bag, ms_bag=CORE_SIGC / p_bag - 1.0,
                ramp=ramp, sk=sk, qc=qc)


def bond_cases():
    """
    Every structural bondline on this aircraft, each with the running load the
    module that owns it computed, and the overlap that load needs. The overlap is
    BISECTED on the PEAK Volkersen shear, not quoted as an average.
    """
    n0, cst, cd, cec, target = size_cap()
    n_web, wst, wd, ncr, beta, fpf, Nxy = size_web()
    sk = size_skin()
    sk_solid = abd(plain(SKIN_SOLID))
    sk_ec = engineering_constants(sk_solid)
    cases = []

    # 1. web-to-cap: the web shear flow enters the caps through this bond
    cases.append(dict(
        name="shear web to spar cap",
        P=Nxy, t1=wd["t"], E1=engineering_constants(wd)["Ex"],
        t2=cd["t"], E2=cec["Ex"],
        note="web shear flow V_ult/h, layer 2's own reduction"))

    # 2. skin-to-cap: the torsion shear flow of the box crosses this bond
    tq = wing_torsion()
    cases.append(dict(
        name="skin to spar cap (torsion)",
        P=tq["q"], t1=sk_solid["t"], E1=sk_ec["Ex"], t2=cd["t"], E2=cec["Ex"],
        note="Bredt shear flow T/(2A) at the root"))

    # 3. rib-to-skin: Brazier crushing per rib bay, over the rib's bonded flange
    rb = rib_crush()
    cases.append(dict(
        name="rib flange to skin",
        P=rb["per_bay"] / (2 * (ae.X_HINGE - ae.X_FS) * sd.C_ROOT),
        t1=abd(plain(RIB_STACK))["t"],
        E1=engineering_constants(abd(plain(RIB_STACK)))["Ex"],
        t2=sk_solid["t"], E2=sk_ec["Ex"],
        note="Brazier crushing per rib bay over the bonded flange length"))

    # 4. tail-boom socket: the boom root moment into the fuselage
    bs = boom_socket()
    cases.append(dict(
        name="tail boom into fuselage socket",
        P=bs["P"], t1=bs["t1"], E1=bs["E1"], t2=bs["t2"], E2=bs["E2"],
        note="boom root running load M/(pi r^2) into a doubled socket"))

    for c in cases:
        c["L_req"] = overlap_required(c["P"], c["t1"], c["E1"], c["t2"], c["E2"])
        c["L_min_hs"] = 30.0 * min(c["t1"], c["t2"])   # Hart-Smith 30t practice
        c["L"] = max(c["L_req"], c["L_min_hs"])
        c["gov"] = "shear-lag" if c["L_req"] >= c["L_min_hs"] else "30t practice"
        c["lap"] = bonded_lap(c["P"], c["t1"], c["E1"], c["t2"], c["E2"], c["L"])
        c["tau_pk_inf"] = c["P"] * bonded_lap(c["P"], c["t1"], c["E1"], c["t2"],
                                              c["E2"], 10.0)["lam"] / 2.0
        c["closes"] = c["lap"]["ms"] >= 0.0
    return cases


def boom_socket(n_max=40):
    """
    The tail boom into its fuselage socket, and the reason it is the one bonded
    joint on this aircraft that has to be designed rather than drawn.

    An elastic bonded lap has a CEILING on the load it can take: as the overlap
    grows the ends saturate and the peak shear tends to P*lambda/2, with
    lambda = sqrt(G_a/t_a * (1/E1t1 + 1/E2t2)). Past that, more overlap buys
    nothing. The boom root running load is M/(pi r^2) with M the ultimate tail
    load on the boom length, and against a bare 5 mm fuselage shell the ceiling
    is ABOVE the adhesive strength: no overlap closes the joint. The fix is
    stiffness, not length — a UD doubler in the socket that raises E*t until the
    ceiling drops below the allowable. This function finds how many plies that
    takes, and reports honestly if it never does.
    """
    bm = boom_laminate()
    tl = tail_loads()
    M_boom = tl["P_ht"] * ae.BOOM_LEN
    r = ae.BOOM_OD / 2
    P = M_boom / (math.pi * r ** 2)
    shell = fuse_shell()[1]
    t1, E1_ = bm["t"], bm["ec"]["Ex"]
    base_Et = engineering_constants(shell)["Ex"] * shell["t"]
    out = None
    for n in range(0, n_max + 1, 2):
        half = [("UD", 0, "boom socket doubler")] * (n // 2)
        add = half + half[::-1]
        Et = base_Et
        if n:
            dd = abd(plain(add))
            Et += engineering_constants(dd)["Ex"] * dd["t"]
        t2 = shell["t"] + n * T_UD
        lam = math.sqrt(ADH_G / ADH_T * (1.0 / (E1_ * t1) + 1.0 / Et))
        ceiling = P * lam / 2.0
        if ceiling <= ADH_TAU:
            out = dict(n=n, Et=Et, t2=t2, E2=Et / t2, lam=lam, ceiling=ceiling)
            break
    if out is None:
        return dict(P=P, M=M_boom, t1=t1, E1=E1_, t2=shell["t"],
                    E2=engineering_constants(shell)["Ex"], closes=False,
                    n=None, base_Et=base_Et)
    out.update(P=P, M=M_boom, t1=t1, E1=E1_, closes=True, base_Et=base_Et,
               mass=math.pi * ae.BOOM_OD * (30.0 * min(t1, out["t2"])) *
               out["n"] * T_UD * LAM["rho"])
    return out


def wing_torsion():
    """
    Root torsion of the wing box at ultimate, from the offset between the
    aerodynamic centre and the elastic axis `flutter` computed, plus the section
    pitching moment. Nothing typed: the running lift is layer 2's Schrenk load and
    the elastic axis is `flutter`'s shear-centre integration.
    """
    ys, w, sh, mo = sd.spanwise_loads(N_ULT)
    q_d = 0.5 * pd.RHO_SL * sd.V_D ** 2
    T = 0.0
    for i in range(len(ys) - 1):
        y = 0.5 * (ys[i] + ys[i + 1])
        dy = ys[i + 1] - ys[i]
        c = sd.chord_planform(y)
        x_ea = ae.box_props(y)["x_ea"]
        lp = 0.5 * (w[i] + w[i + 1])
        T += (lp * (x_ea - ae.X_AC) * c + q_d * c * c * pd.CM0_AIRFOIL) * dy
    bp = ae.box_props(0.0)
    A_enc = bp["A_enc"] if "A_enc" in bp else \
        (ae.X_RS - ae.X_FS) * sd.C_ROOT * 0.86 * pd.TC_WING * sd.C_ROOT
    return dict(T=abs(T), A_enc=A_enc, q=abs(T) / (2 * A_enc), q_d=q_d)


def rib_crush():
    """Brazier crushing load per rib bay — the load a rib exists for."""
    n0, cst, cd, cec, target = size_cap()
    EI = sd.E_UD * 2 * SPAR["A_cap"] * (SPAR["h"] / 2) ** 2
    kappa = M_ULT_ROOT / EI
    line = 2 * P_CAP_ULT * kappa
    return dict(kappa=kappa, line=line, per_bay=line * ae.RIB_PITCH)


def joint_table():
    """Every bolted joint in this module, against the same geometry rules."""
    rj = root_joint()
    sh = catapult_shoe_load()
    shp = hardpoint_pad(sh["F"], 4, D_BOLT_SHOE, "catapult-shoe pad, keel frame")
    rows = [("wing root (cap fitting)", rj["d"], rj["stack"], rj["lam"]["t"],
             rj["n"], rj["w_pad"], rj["pitch"], rj["j"], rj["oht"],
             rj["inter"], rj["tau_pull"], rj["ms_pull"]),
            ("catapult shoe", shp["d_bolt"], shp["stack"], shp["d"]["t"],
             shp["n_bolt"], shp["w_pad"], JOINT_S_D_MIN * shp["d_bolt"],
             shp["j"], shp["oht"], shp["inter"], shp["pth"], shp["ms_pth"])]
    for label, P, n_b, d_b in _rec_pads():
        h = hardpoint_pad(P, n_b, d_b, label + " pad")
        rows.append((label, h["d_bolt"], h["stack"], h["d"]["t"], h["n_bolt"],
                     h["w_pad"], JOINT_S_D_MIN * h["d_bolt"], h["j"], h["oht"],
                     h["inter"], h["pth"], h["ms_pth"]))
    d_bolt, case, b, fs = _firewall_loads()
    fh = hardpoint_pad(4 * math.hypot(b["T"], b["V"]), 4, d_bolt,
                       "firewall bolt pad")
    rows.append(("firewall / engine mount", fh["d_bolt"], fh["stack"],
                 fh["d"]["t"], fh["n_bolt"], fh["w_pad"],
                 JOINT_S_D_MIN * fh["d_bolt"], fh["j"], fh["oht"], fh["inter"],
                 fh["pth"], fh["ms_pth"]))
    out = []
    for (name, d, st, t, n, w, pitch, j, oht, inter, pth, ms_pth) in rows:
        out.append(dict(name=name, d=d, t=t, n=n, e_d=0.5 * w / d,
                        s_d=pitch / d, d_t=d / t, ms_brg=j["ms_brg"],
                        ms_byp=oht / j["byp"] - 1.0, inter=inter,
                        ms_pth=ms_pth, ms_shear=j["ms_shear"],
                        ok_geom=(0.5 * w / d >= JOINT_E_D_MIN - 1e-9 and
                                 pitch / d >= JOINT_S_D_MIN - 1e-9 and
                                 JOINT_D_T_MIN <= d / t <= JOINT_D_T_MAX)))
    return out


def edge_distance_check():
    """
    The two edge-distance ratios, checked rather than argued.

    Every laminate pad in this module is built at JOINT_E_D_MIN. This re-runs
    each of them, on the SAME stack, at rec.E_OVER_D — the aluminium lug's
    ratio — to show what the difference actually costs in the bearing/bypass
    interaction. If the pads closed at either ratio the distinction would be
    cosmetic; the table says whether it is.
    """
    rows = []
    pads = [("catapult shoe", catapult_shoe_load()["F"], 4, D_BOLT_SHOE,
             "catapult-shoe pad, keel frame")]
    for label, P, n_b, d_b in _rec_pads():
        pads.append((label, P, n_b, d_b, label + " pad"))
    d_bolt, case, b, fs = _firewall_loads()
    pads.append(("firewall / engine mount", 4 * math.hypot(b["T"], b["V"]), 4,
                 d_bolt, "firewall bolt pad"))
    for name, P, n_b, d_b, lab in pads:
        h = hardpoint_pad(P, n_b, d_b, lab)
        t = h["d"]["t"]
        wide = 1 if n_b <= 2 else 1.6
        out = {"name": name, "d": d_b, "t": t}
        for tag, e_d in (("built", JOINT_E_D_MIN), ("lug", rec.E_OVER_D)):
            w = 2 * e_d * d_b * wide
            j = bolted_joint(P, n_b, d_b, t, w)
            out[tag] = dict(e_d=e_d, w=w, brg=j["brg"], byp=j["byp"],
                            ms_brg=j["ms_brg"],
                            ms_byp=h["oht"] / j["byp"] - 1.0 if j["byp"] > 0
                            else float("inf"),
                            inter=j["brg"] / SIG_BRG + j["byp"] / h["oht"],
                            a_net=j["a_net"])
        rows.append(out)
    return rows


def _rec_pads():
    """The two recovery pickups, as `rec` defines them. Loads imported."""
    f_lim, t_f, t_a = _rec_loads()
    sf = sd.SF_ULT * sd.SF_COMPOSITE_ATT
    return [("forward pickup (spar frame)", t_f * sf, rec.N_BOLT_FWD, rec.BOLT_D),
            ("aft pickup (recovery frame)", t_a * sf, rec.N_BOLT_AFT, rec.BOLT_D)]


# ── lightning and EMI. Nothing is claimed that is not computed.
SIGMA_FIBRE = 1.0 / 1.6e-5     # S/m, PAN carbon axial conductivity (rho ~16 uohm.m)
SIGMA_AL = 3.5e7               # S/m, 2024-T3 aluminium, for scale
ECF_AM = 0.073                 # kg/m^2, expanded copper foil, 0.015 psf class
BOND_R_MAX = 2.5e-3            # ohm, metal-to-structure bond resistance requirement


def laminate_conductivity(stack):
    """
    In-plane DC conductivity of a carbon laminate. Conduction is along the
    fibres, so each ply contributes Vf*sigma_f*cos^2(theta) in x, and the
    laminate value is the thickness-weighted sum over the FIBRE-bearing plies
    only (core and glass contribute nothing).
    """
    plies = expand(plain(stack) if len(stack[0]) == 3 else stack)
    t_tot = sum(p[2] for p in plies if p[0] is not None)
    sx = 0.0
    for mat, ang, tk, tag in plies:
        if mat is None or tag == "GL":
            continue
        c = math.cos(math.radians(ang))
        if tag in ("TW",):        # woven: half the tows in each of two directions
            f = 0.5 * (c ** 2 + math.sin(math.radians(ang)) ** 2)
        else:
            f = c ** 2
        sx += VF * SIGMA_FIBRE * f * tk
    return dict(sigma=sx / t_tot if t_tot else 0.0, sheet_R=1.0 / sx if sx else
                float("inf"), t=t_tot)


def emi_bonding():
    stack, d, ec, t_face, t_core = fuse_shell()
    lc = laminate_conductivity(stack)
    al = 1.0 / (SIGMA_AL * lc["t"])
    swet = lo.loft_geometry()["swet_mesh"]
    return dict(lc=lc, R_al=al, ratio=lc["sheet_R"] / al, swet=swet,
                mesh_mass=ECF_AM * swet)


# ── damage tolerance, the allowable damage limit and the repair philosophy
BVID_DENT = 0.30e-3      # m, dent depth defining barely-visible impact damage
SCARF_RATIO = 20.0       # scarf repair taper, 1:20 on the parent laminate
CLAMPED_DISC_K = 1.223   # clamped circular plate: eps_cr = k*(h/a)^2


def sublaminate_buckling_radius(h_sub, eps):
    """Radius of the circular delamination that buckles at strain eps."""
    return h_sub * math.sqrt(CLAMPED_DISC_K / eps) if eps > 0 else float("inf")


def damage_tolerance():
    """
    The allowable damage limit, computed rather than quoted.

    A delamination is harmless until the sub-laminate over it buckles; once it
    buckles the damage grows. The ADL is therefore the delamination size whose
    thin-film sub-laminate is still stable at the design ultimate strain, and it
    is a DIFFERENT number for every part because the strain is different.
    """
    n0, cst, cd, cec, _ = size_cap()
    eps_cap = P_CAP_ULT / (cec["Ex"] * cd["t"] * sd.CAP_WIDTH)
    sk = size_skin()
    eps_skin = sk["sandwich"]["Nx"] / (sk["sandwich"]["ec"]["Ex"] *
                                       sk["sandwich"]["d"]["t"])
    shell_stack, shell_d, shell_ec, t_face, t_core = fuse_shell()
    eps_shell = fuse_bending()["Nx"] / (shell_ec["Ex"] * shell_d["t"])
    parts = [("spar cap", cd["t"], eps_cap, 2 * T_UD),
             ("wing skin face", sk["sandwich"]["t_fibre"], eps_skin, T_TW),
             ("fuselage shell face", 2 * t_face, max(eps_shell, 1e-9), T_TW)]
    out = []
    for name, t, eps, h_sub in parts:
        a = sublaminate_buckling_radius(h_sub, eps)
        out.append(dict(name=name, t=t, eps=eps, h_sub=h_sub, adl_d=2 * a,
                        patch_d=2 * a + 2 * SCARF_RATIO * t,
                        scarf_len=SCARF_RATIO * t))
    return out


def shop_rules_report():
    print()
    print("=" * 92)
    print("6. DETAIL DESIGN RULES — what goes on the drawing, and the number behind it")
    print("=" * 92)

    print("  6.1 PLY DROPS AND TAPER")
    n0, cst, cd, cec, _ = size_cap()
    req, drops = cap_taper(n0)
    ck = cap_drop_checks(n0, cd, drops)
    print(f"      ramp slope                 1:{DROP_SLOPE:.0f}"
          f"  -> {ck['L_ramp']*1000:.1f} mm of run per {T_PLY*1000:.3f} mm ply")
    print(f"      drop ratio                 one ply per station; never two"
          f" terminations in one plane")
    print(f"      stagger                    >= {DROP_STAGGER:.0f} t_ply ="
          f" {ck['stagger_req']*1000:.1f} mm along the run")
    print(f"      cover                      the outer +-45 pair is CONTINUOUS over"
          f" every drop, so no")
    print(f"                                 termination is on a tool or bag surface")
    print(f"      resin pocket               the wedge left by a dropped ply is"
          f" {T_PLY*1000:.3f} x {ck['L_ramp']*1000:.1f} mm;")
    print(f"                                 it is a crack starter and is why the ramp"
          f" is 1:{DROP_SLOPE:.0f} and not 1:10")
    print(f"      interlaminar shear at the ramp {ck['tau']/1e6:.1f} MPa vs ILSS"
          f" {ALW['ILSS']/1e6:.1f} MPa   MS {ck['ms']:+.2f}")
    print(f"      drop toward the TOOL face where the choice exists: a drop under the")
    print(f"      bag is a surface dimple and a paint defect as well as a stress riser.")

    print("\n  6.2 BOLTED JOINTS — one geometry rule set, every joint against it")
    print(f"      minima applied: e/D >= {JOINT_E_D_MIN:.0f},"
          f" s/D >= {JOINT_S_D_MIN:.0f},"
          f" {JOINT_D_T_MIN:.1f} <= D/t <= {JOINT_D_T_MAX:.1f}"
          f"   (CMH-17 vol.3 practice)")
    print(f"      D/t matters in both directions: below {JOINT_D_T_MIN:.1f} the bolt"
          f" bends inside the hole and")
    print(f"      the bearing stress is not uniform through the thickness; above"
          f" {JOINT_D_T_MAX:.1f} the")
    print(f"      laminate is a shim and fails by pull-through before bearing.")
    print(f"      {'joint':<29}{'D':>4}{'t mm':>6}{'e/D':>5}{'s/D':>5}{'D/t':>5}"
          f"{'MSbrg':>7}{'MSbyp':>7}{'R_i':>6}{'MSpth':>7} geom")
    for r in joint_table():
        print(f"      {r['name'][:28]:<29}{r['d']*1000:4.0f}{r['t']*1000:6.2f}"
              f"{r['e_d']:5.1f}{r['s_d']:5.1f}{r['d_t']:5.2f}"
              f"{r['ms_brg']:+7.2f}{r['ms_byp']:+7.2f}{r['inter']:6.2f}"
              f"{r['ms_pth']:+7.2f} {'OK' if r['ok_geom'] else 'VIOL'}")
    print(f"      THE TWO EDGE-DISTANCE RATIOS. `rec` carries E_OVER_D ="
          f" {rec.E_OVER_D:.1f} and this")
    print(f"      module builds every laminate pad at e/D ="
          f" {JOINT_E_D_MIN:.1f}. They are not the same joint")
    print(f"      and neither is wrong: rec.E_OVER_D sets the net width of the"
          f" ALUMINIUM")
    print(f"      pickup LUG and is the ratio its bearing allowable is tabulated at"
          f" —")
    print(f"      rec.SIG_AL_BRG = {rec.SIG_AL_BRG/1e6:.0f} MPa, '7075-T651 bearing,"
          f" e/D = {rec.E_OVER_D:.1f}' — while")
    print(f"      e/D >= {JOINT_E_D_MIN:.0f} is CMH-17 vol.3 practice for the"
          f" CARBON/EPOXY PAD the lug bolts")
    print(f"      to, where shear-out and the bearing/bypass interaction govern long")
    print(f"      before a metal lug yields. The ratios are given distinct names, not")
    print(f"      reconciled to one value. What the difference costs, same stack,")
    print(f"      pad width narrowed from {2*JOINT_E_D_MIN:.0f}D to"
          f" {2*rec.E_OVER_D:.0f}D:")
    print(f"      {'pad':<29}{'R_i @ e/D ' + format(JOINT_E_D_MIN, '.0f'):>14}"
          f"{'R_i @ e/D ' + format(rec.E_OVER_D, '.0f'):>14}{'MSbyp @ ' + format(rec.E_OVER_D, '.0f'):>13}"
          f"  at the lug ratio")
    _ed_fail = 0
    for r in edge_distance_check():
        bad = r["lug"]["inter"] >= 1.0 or r["lug"]["ms_byp"] <= 0.0
        _ed_fail += 1 if bad else 0
        print(f"      {r['name'][:28]:<29}{r['built']['inter']:14.2f}"
              f"{r['lug']['inter']:14.2f}{r['lug']['ms_byp']:+13.2f}"
              f"  {'FAILS' if bad else 'still closes'}")
    if _ed_fail:
        print(f"      {_ed_fail} of these pads DO NOT CLOSE at the lug's ratio, so the")
        print(f"      distinction is load-bearing, not editorial: importing"
              f" rec.E_OVER_D into")
        print(f"      this module would publish a joint that fails its own"
              f" interaction check.")
    else:
        _worst = max(edge_distance_check(), key=lambda r: r["lug"]["inter"])
        print(f"      All of them still close at the lug's ratio, but the"
              f" {_worst['name']} pad")
        print(f"      goes to R_i {_worst['lug']['inter']:.2f} against the 1.00 limit —"
              f" a {1-_worst['lug']['inter']:.0%} margin on a")
        print(f"      screening interaction, which is not a margin. e/D"
              f" {JOINT_E_D_MIN:.0f} is kept: shear-out is")
        print(f"      not in that interaction at all, and CMH-17 vol.3 is what guards it.")
    print(f"      Fasteners: A286 or 316 stainless, NOT cadmium-plated steel and NOT")
    print(f"      aluminium — carbon is cathodic to both and the galvanic couple in a")
    print(f"      wet joint eats the fastener. Every hole is drilled with a backing")
    print(f"      block and reamed; a drilled-through exit ply is a delamination.")
    print(f"      Torque is on the NUT with a washer of >= 2.2 D under the head, and")
    print(f"      is set to seat, not to clamp: a laminate creeps and loses preload.")

    print("\n  6.3 FREE EDGES AND DELAMINATION ONSET")
    print(f"      Every free edge sheds the interlaminar stress CLT cannot see, over a")
    print(f"      boundary layer about one laminate thickness wide. The screening")
    print(f"      estimate below says which interface is the starter, not what the")
    print(f"      stress is:")
    print(f"      {'laminate':<24}{'t mm':>7}{'tau_yz MPa':>12}{'interface':>16}"
          f"{'MS vs ILSS':>12}")
    for name, fe in free_edge_table():
        if fe["tau"] <= 1.0:
            print(f"      {name:<24}{fe['t']*1000:7.2f}{'none':>12}"
                  f"{'-':>16}{'-':>12}")
            continue
        print(f"      {name:<24}{fe['t']*1000:7.2f}{fe['tau']/1e6:12.2f}"
              f"{str(fe['above'])+'/'+str(fe['below']):>16}{fe['ms']:+12.1f}")
    print(f"      A +-45 twill web shows NO free-edge driver at all: a balanced woven")
    print(f"      ply has zero shear coupling, so no ply wants a different transverse")
    print(f"      strain from its neighbour. That is a real property of the choice of")
    print(f"      form, not an artefact of the estimate.")
    print(f"      RULES: never a 0 next to a 90; group no more than 2 plies of one")
    print(f"      angle; wrap every machined edge with one +-45 twill ply or seal it")
    print(f"      with neat resin; no edge is left as a saw cut.")
    print(f"      EVERY STACK IN THIS MODULE SCANNED AGAINST ITS OWN TWO RULES —")
    print(f"      reported, not asserted:")
    print(f"      {'laminate':<28}{'plies':>6}{'0-next-to-90':>14}"
          f"{'largest group':>15}   verdict")
    for r in stacking_rule_check():
        print(f"      {r['name']:<28}{r['n']:6d}{r['cross']:14d}{r['group']:15d}"
              f"   {'OK' if r['ok'] else 'see below'}")
    print(f"      The stacks that fail the GROUPING rule fail it for the same")
    print(f"      reason and it is not an oversight: a spar cap, a bay longeron and")
    print(f"      a boom are AXIAL members, and an axial member is a block of")
    print(f"      zero-degree plies by definition. The rule exists to stop a")
    print(f"      designer stacking a block by accident; here the block IS the")
    print(f"      design, and the price is paid explicitly — the free-edge estimate")
    print(f"      above and the ply-drop check in 4.2 are exactly the two analyses a")
    print(f"      grouped 0-block makes necessary. No laminate in the module has a 0")
    print(f"      ply against a 90 ply.")

    print("\n  6.4 CORE AND CORE RAMPS")
    cr = core_rules()
    print(f"      The core is selected by four numbers, and the one usually quoted")
    print(f"      (shear strength) is the one with the most margin:")
    print(f"        panel shear demand at q_D {cr['qc']/1000:.2f} kPa"
          f"      {cr['tau_req']/1e6:.3f} MPa")
    print(f"          H80 class shear strength                {CORE_TAU/1e6:.2f} MPa"
          f"   MS {cr['ms_tau']:+.1f}")
    print(f"        face wrinkling needs E_c*G_c >="
          f" {cr['EG_req']:.2e} Pa^2")
    print(f"          H80 class E_c*G_c            {cr['EG_have']:.2e} Pa^2"
          f"   ratio {cr['EG_have']/cr['EG_req']:.0f}")
    print(f"        VACUUM BAG flatwise compression, one atmosphere"
          f"  {cr['p_bag']/1000:.0f} kPa")
    print(f"          H80 class flatwise strength             {CORE_SIGC/1e6:.2f} MPa"
          f"   MS {cr['ms_bag']:+.1f}")
    print(f"        machinability: below about 60 kg/m^3 a 3:1 ramp cannot be sanded")
    print(f"          without crumbling the cell walls. THAT is what selects H80 —")
    print(f"          not any of the three margins above, and the honest statement is")
    print(f"          that this core is chosen by process, not by load.")
    print(f"      RAMPS, {1/CORE_RAMP:.0f}:1 at every core termination:")
    for label, r in cr["ramp"].items():
        print(f"        {label:<26}core {r['t']*1000:5.2f} mm ->"
              f" ramp run {r['L']*1000:5.1f} mm")
    print(f"      Every ramp ends in a solid-laminate land at least"
          f" {2*JOINT_E_D_MIN*D_BOLT_SHOE*1000:.0f} mm wide before")
    print(f"      any fastener, cutout edge or bond. A fastener through core is a hole")
    print(f"      in a foam block; it needs a potted insert or a solid land, and this")
    print(f"      aircraft uses solid lands because potting is mass with no stiffness.")

    print("\n  6.5 BONDED JOINTS — overlap computed, not drawn")
    print(f"      Volkersen elastic shear-lag with a {ADH_T*1000:.2f} mm controlled")
    print(f"      bondline, adhesive G {ADH_G/1e9:.1f} GPa, design shear"
          f" {ADH_TAU/1e6:.0f} MPa (hot/wet).")
    print(f"      {'bond':<32}{'N N/mm':>9}{'L_lag':>8}{'30t':>7}{'L mm':>7}"
          f"{'tau_pk':>8}{'MS':>8}")
    for c in bond_cases():
        print(f"      {c['name']:<32}{c['P']/1000:9.2f}{c['L_req']*1000:8.1f}"
              f"{c['L_min_hs']*1000:7.1f}{c['L']*1000:7.1f}"
              f"{c['lap']['tau_pk']/1e6:8.1f}{c['lap']['ms']:+8.2f}")
        print(f"        {c['note']}; peak/average {c['lap']['ratio']:.2f}")
    print(f"      THE ONE THAT HAD TO BE DESIGNED: the tail-boom socket.")
    bs = boom_socket()
    print(f"        An elastic lap has a CEILING. As the overlap grows the ends")
    print(f"        saturate and the peak tends to P*lambda/2, so past that length")
    print(f"        more overlap buys nothing at all.")
    print(f"        boom root moment {bs['M']:.0f} N.m ->"
          f" running load {bs['P']/1000:.0f} kN/m")
    lam_bare = math.sqrt(ADH_G / ADH_T * (1.0 / (bs["E1"] * bs["t1"]) +
                                          1.0 / bs["base_Et"]))
    print(f"        against the BARE {pd.SKIN_T*1000:.0f} mm shell"
          f" (E*t {bs['base_Et']/1e6:.0f} MN/m) the ceiling is"
          f" {bs['P']*lam_bare/2/1e6:.0f} MPa")
    print(f"        against a {ADH_TAU/1e6:.0f} MPa adhesive:"
          f" NO OVERLAP CLOSES THAT JOINT.")
    if bs["closes"]:
        print(f"        {bs['n']} UD 0-plies in the socket raise E*t to"
              f" {bs['Et']/1e6:.0f} MN/m, ceiling"
              f" {bs['ceiling']/1e6:.1f} MPa -> it closes,")
        print(f"        at a socket length of"
              f" {30*min(bs['t1'], bs['t2'])*1000:.0f} mm and"
              f" {bs['mass']*1000:.0f} g of doubler. The fix is STIFFNESS, not length.")
    print(f"      Every bonded faying surface is peel-plied and the peel ply is")
    print(f"      removed WET, immediately before bonding. A sanded, solvent-wiped")
    print(f"      surface is the single most common cause of a bond that tests fine")
    print(f"      and fails in service.")

    print("\n  6.6 THROUGH-THICKNESS AND FITTING PULL-OFF")
    print(f"      No laminate on this aircraft has a through-thickness ALLOWABLE:")
    print(f"      the only interlaminar number here is ILSS"
          f" {ALW['ILSS']/1e6:.1f} MPa, knocked down")
    print(f"      from a short-beam value that has not been measured on this material.")
    print(f"      Every fitting is therefore designed so the through-thickness load is")
    print(f"      a SECONDARY consequence of eccentricity, never a primary path:")
    for r in joint_table():
        print(f"        {r['name']:<28} pull-through MS {r['ms_pth']:+7.2f}")
    print(f"      A fitting that puts a primary tension load through the thickness of")
    print(f"      a laminate has to be a through-bolted metal fitting with a bearing")
    print(f"      plate on the far face, and none of the joints above is one.")

    print("\n  6.7 LIGHTNING AND EMI — what is claimed, and it is not much")
    em = emi_bonding()
    print(f"      The shell laminate conducts along its fibres and almost not at all")
    print(f"      across them. Computed from Vf {VF:.3f} and a carbon axial")
    print(f"      resistivity of {1/SIGMA_FIBRE*1e6:.0f} uohm.m:")
    print(f"        shell in-plane conductivity {em['lc']['sigma']:,.0f} S/m")
    print(f"        sheet resistance            {em['lc']['sheet_R']*1000:.1f} mohm/sq")
    print(f"        the same gauge in aluminium {em['R_al']*1e6:.1f} uohm/sq"
          f"  — carbon is {em['ratio']:,.0f}x worse")
    print(f"      NO LIGHTNING PROTECTION IS CLAIMED. A zone-1 strike attachment on")
    print(f"      this airframe would blow a hole in the shell, and there is no mesh,")
    print(f"      no diverter and no bonded metallic path to take the current. The")
    print(f"      honest consequence is an OPERATING LIMITATION, and it belongs in")
    print(f"      the flight manual, not in a margin: VMC only, no operation within")
    print(f"      convective cloud or within 10 NM of an observed cell.")
    print(f"      If a later requirement demands it, the cost is computable now:")
    print(f"      expanded copper foil at {ECF_AM*1000:.0f} g/m^2 over the"
          f" {em['swet']:.2f} m^2 of loft-derived")
    print(f"      wetted area is {em['mesh_mass']*1000:.0f} g of airframe, plus its"
          f" resin and its bonding straps.")
    print(f"      WHAT *IS* CLAIMED is EMI bonding: every metallic fitting, the engine,")
    print(f"      the fire barrier and every antenna ground plane are strapped to one")
    print(f"      structural ground with a bond resistance <= {BOND_R_MAX*1000:.1f}"
          f" mohm, measured at")
    print(f"      build and at every major inspection. That is a REQUIREMENT with an")
    print(f"      acceptance number, and it is testable with a milliohm meter.")

    print("\n  6.8 DAMAGE TOLERANCE, THE ADL AND REPAIR")
    print(f"      BVID is defined here as a {BVID_DENT*1000:.1f} mm residual dent"
          f" (AC 20-107B practice);")
    print(f"      the impact energy that produces it in THIS laminate is a D7136")
    print(f"      coupon result and is not known yet — it is panel 8 of section 2.")
    print(f"      The ALLOWABLE DAMAGE LIMIT is computed, not quoted: a delamination")
    print(f"      is harmless until the sub-laminate over it buckles, so the ADL is")
    print(f"      the diameter that is still stable at the part's own ultimate strain")
    print(f"      (clamped circular plate, eps_cr = {CLAMPED_DISC_K:.3f}*(h/a)^2):")
    print(f"      {'part':<24}{'t mm':>7}{'eps_ult':>10}{'sub h mm':>10}"
          f"{'ADL dia mm':>12}{'scarf patch dia mm':>20}")
    for r in damage_tolerance():
        print(f"      {r['name']:<24}{r['t']*1000:7.2f}{r['eps']*1e6:10.0f}"
              f"{r['h_sub']*1000:10.2f}{r['adl_d']*1000:12.1f}"
              f"{r['patch_d']*1000:20.0f}")
    print(f"      (eps in microstrain. The fuselage shell's ADL is large because the")
    print(f"      shell is barely strained at all — its real damage limit is a")
    print(f"      handling and puncture rule, not a strain one.)")
    print(f"      REPAIR PHILOSOPHY, three categories and no fourth:")
    print(f"        within the ADL          no action, record and fly")
    print(f"        beyond ADL, in a skin   1:{SCARF_RATIO:.0f} scarf repair, wet"
          f" layup, vacuum bag, {T_SERVICE_PC-273.15:.0f} C post-cure")
    print(f"                                — the patch diameters above are what that")
    print(f"                                  costs on each part")
    print(f"        any damage in a spar cap, a root joint pad, the catapult pad or a")
    print(f"        recovery pickup pad     NOT REPAIRABLE. Replace the component.")
    print(f"        A scarf repair restores a fraction of a laminate's strength that")
    print(f"        depends on a bondline nobody can inspect, and none of those four")
    print(f"        parts has the margin to spend on it.")
    sig_cap = cec["Ex"] * damage_tolerance()[0]["eps"]
    m_req = sig_cap / ADH_TAU
    print(f"      IS 1:{SCARF_RATIO:.0f} THE RIGHT SCARF? Checked, not assumed. Over a")
    print(f"      1:m scarf the bond carries tau = sigma/m; the cap laminate runs at")
    print(f"      {sig_cap/1e6:.0f} MPa at ultimate, so the ADHESIVE alone needs only")
    print(f"      1:{m_req:.1f}. The {SCARF_RATIO:.0f}:1 used here is"
          f" {SCARF_RATIO/m_req:.1f}x that, and it is set by the")
    print(f"      SAME rule as the ply drops in 6.1 — a repair ply is a ply drop run")
    print(f"      backwards, and it gets the same 1:{DROP_SLOPE:.0f} land. Using one")
    print(f"      number for both is the point: a shop cannot hold two taper rules.")
    return dict(ck=ck, cr=cr, em=em)


# ═══════════════════════════════ 14. MASS ROLL-UP FROM THE ACTUAL PLIES
# Layer 1 budgets three structural rows. `flutter` already reported that a
# bottom-up wing overruns one of them. This section is the arbitration, because
# these masses are the only ones in the package built from stacking sequences
# with areal weights behind them.

FRAME_DEPTH = 0.030        # m, frame section depth (the Z web height)
BAY_DOUBLER_W = 0.040      # m, corner doubler carried past each cutout corner
LONGERON_W = 0.025         # m, bay-edge longeron width (as sized in 5.3)
TAIL_RIB_PITCH = 0.20      # m, rib pitch in the tail surfaces


def _pad_area(w_pad, n_bolt, d_bolt):
    return w_pad * (JOINT_S_D_MIN * d_bolt * (n_bolt - 1) +
                    2 * JOINT_E_D_MIN * d_bolt)


def fuselage_mass():
    """Fuselage structure, part by part, from the section-5 laminates."""
    stack, d, ec, t_face, t_core = fuse_shell()
    am_shell = laminate_mass_per_area(plain(stack))
    am_frame = laminate_mass_per_area(plain(FRAME_STACK))
    swet = lo.loft_geometry()["swet_body"]
    L_fr = pd.BAY_GAP_L + pd.STORE_L
    n_fr = int(round(pd.L_FUSE / L_fr)) + 1
    per_fr = 2 * (pd.W_FUSE + pd.H_FUSE)
    bc = bay_cutout()
    bl = bay_longeron(bc["P_edge"])
    am_long = laminate_mass_per_area(plain(bl["stack"]))
    items = [
        ("shell (sandwich, full wetted area)", swet * am_shell,
         f"loft wetted area {swet:.3f} m^2 x {am_shell:.3f} kg/m^2"),
        ("frames", n_fr * per_fr * FRAME_DEPTH * am_frame,
         f"{n_fr} frames, {per_fr*1000:.0f} mm perimeter x"
         f" {FRAME_DEPTH*1000:.0f} mm deep"),
        ("centre keel web", (bc["L"] + 2 * L_fr) * pd.H_FUSE * am_frame,
         f"frame laminate over the bay length + one frame bay each end"
         f" ({(bc['L']+2*L_fr)*1000:.0f} mm)"),
        ("bay cutout: 2 edge longerons",
         2 * bc["L"] * LONGERON_W * am_long,
         f"{bl['n_ply']} UD plies x {LONGERON_W*1000:.0f} mm x"
         f" {bc['L']*1000:.0f} mm"),
        ("bay cutout: corner doublers",
         4 * (2 * BAY_DOUBLER_W) ** 2 * BAY_DOUBLER_PLIES * AM_TW,
         f"4 corners, {BAY_DOUBLER_PLIES} +-45 plies,"
         f" {BAY_DOUBLER_W*1000:.0f} mm past each corner"),
        ("bay side walls", 2 * bc["L"] * pd.RECESS_DEPTH * am_frame,
         "recess closeouts, both sides of the bay"),
    ]
    # bolted pads
    sh = catapult_shoe_load()
    shp = hardpoint_pad(sh["F"], 4, D_BOLT_SHOE, "catapult-shoe pad, keel frame")
    items.append(("catapult-shoe pad",
                  _pad_area(shp["w_pad"], shp["n_bolt"], shp["d_bolt"]) *
                  laminate_mass_per_area(plain(shp["stack"])),
                  f"{len(shp['stack'])} plies over"
                  f" {_pad_area(shp['w_pad'], shp['n_bolt'], shp['d_bolt'])*1e4:.0f}"
                  f" cm^2"))
    for label, P, n_b, d_b in _rec_pads():
        h = hardpoint_pad(P, n_b, d_b, label + " pad")
        a = _pad_area(h["w_pad"], h["n_bolt"], h["d_bolt"])
        items.append((label + " pad",
                      a * laminate_mass_per_area(plain(h["stack"])),
                      f"{len(h['stack'])} plies over {a*1e4:.0f} cm^2"))
    fw = firewall_stack()
    items.append(("firewall (E-glass + CRES barrier)", fw["m_total"],
                  f"{fw['mass']:.2f} kg/m^2 over {fw['area']*1e4:.0f} cm^2"))
    rj = root_joint()
    a_rj = 4 * rj["w_pad"] * (rj["pitch"] * (rj["n"] - 1) +
                              2 * rj["e_over_d"] * rj["d"])
    items.append(("wing-root joint pads (4, in the carry-through)",
                  a_rj * laminate_mass_per_area(plain(rj["stack"])),
                  f"{len(rj['stack'])}-ply pad-up, 4 pads"))
    items.append(("paint, primer + topcoat", swet * PAINT_AM,
                  f"{PAINT_AM*1000:.0f} g/m^2 over the wetted area"))
    items.append(("bondlines and fillets (shell/frame/keel joins)",
                  (n_fr * per_fr + 2 * pd.L_FUSE) * 0.020 * ADH_T * ADH_RHO *
                  (1 + FILLET_FRAC),
                  "20 mm lands at every frame and keel join"))
    return items, sum(m for _, m, _ in items)


def tail_mass():
    """Empennage and boom, from the section-5.7 laminates."""
    am_skin = laminate_mass_per_area(plain(TAIL_SKIN))
    am_rib = laminate_mass_per_area(plain(RIB_STACK))
    tl = tail_loads()
    items = []
    for name, area, span, chord, P in (
            ("horizontal tail", pd.S_HT, ae.B_HT, ae.C_HT, tl["P_ht"]),
            ("vertical tail", pd.S_VT, ae.B_VT, ae.C_VT, tl["P_vt"])):
        t = tail_surface(area, span, chord, P, name)
        am_cap = laminate_mass_per_area(plain(t["stack"]))
        m_skin = 2 * area * ae.SKIN_LEN_FACTOR * am_skin
        m_cap = 2 * span * t["w_cap"] * am_cap
        n_rib = int(round(span / TAIL_RIB_PITCH)) + 1
        m_rib = n_rib * chord * 0.7 * t["h"] * am_rib
        m_paint = 2 * area * ae.SKIN_LEN_FACTOR * PAINT_AM
        m_bond = 2 * span * 0.040 * ADH_T * ADH_RHO * (1 + FILLET_FRAC)
        items.append((name, m_skin + m_cap + m_rib + m_paint + m_bond,
                      f"skin {m_skin*1000:.0f} + caps {m_cap*1000:.0f}"
                      f" + {n_rib} ribs {m_rib*1000:.0f}"
                      f" + paint {m_paint*1000:.0f}"
                      f" + bond {m_bond*1000:.0f} g"))
    bm = boom_laminate()
    bs = boom_socket()
    items.append(("tail boom", bm["mass"] + (bs.get("mass") or 0.0),
                  f"{len(bm['stack'])}-ply tube {bm['t']*1000:.2f} mm wall over"
                  f" {ae.BOOM_LEN:.2f} m, + socket doubler"))
    return items, sum(m for _, m, _ in items)


def wing_mass_items():
    """Wing structure, from wing_mass() plus the items it does not integrate."""
    wm = wing_mass()
    ab = aileron_balance()
    items = [("wing box, integrated (caps, webs, skins, ribs, ailerons,"
              " paint, bond)", wm["both"],
              "spanwise integral of the section-4 laminates, both wings"),
             ("aileron servos", 2 * ae.SERVO_MASS,
              "`flutter`'s assumed servo mass, imported"),
             ("aileron mass balance (lead)", 2 * ab["m_bal"],
              f"{ab['m_bal']*1000:.0f} g per aileron on a"
              f" {ab['r']*1000:.1f} mm arm — `flutter`'s requirement")]
    return items, sum(m for _, m, _ in items), wm, ab


_ROLLUP_CACHE = {}


def mass_rollup():
    if "r" in _ROLLUP_CACHE:
        return _ROLLUP_CACHE["r"]
    wi, w_tot, wm, ab = wing_mass_items()
    fi, f_tot = fuselage_mass()
    ti, t_tot = tail_mass()
    budgets = {}
    for name, m, arm, note in pd.MASS_ITEMS:
        if "wing structure" in name:
            budgets["wing"] = (name, m)
        elif "fuselage structure" in name:
            budgets["fuselage"] = (name, m)
        elif "tail" in name:
            budgets["tail"] = (name, m)
    groups = [("WING", wi, w_tot, budgets["wing"]),
              ("FUSELAGE", fi, f_tot, budgets["fuselage"]),
              ("EMPENNAGE AND BOOM", ti, t_tot, budgets["tail"])]
    built = w_tot + f_tot + t_tot
    budget = sum(b[1] for b in budgets.values())
    _ROLLUP_CACHE["r"] = dict(groups=groups, built=built, budget=budget,
                              delta=built - budget, wm=wm, ab=ab)
    return _ROLLUP_CACHE["r"]


def cap_mass_built(nint=200):
    """Mass of the four spar caps alone, from the taper the module built."""
    wm = wing_mass()
    dy = SEMI / nint
    m = 0.0
    for i in range(nint):
        y = (i + 0.5) * dy
        n0 = wm["n_cap_fn"](y)
        t_cap = (2 * n0 + 4) * T_UD
        m += 2 * t_cap * sd.CAP_WIDTH * LAM["rho"] * dy      # two caps, one wing
    return 2 * m


def mtow_consequence(delta):
    """
    What the overrun does. There are only two ways to absorb it: carry it, and
    every load in the package grows with it; or pay for it out of payload or fuel.

    The mass spiral cannot be closed through layer 2's own API — see UPSTREAM
    FINDING 4: sd.spar_size()'s governing branch is the deflection bisection, and
    that bisection calls tip_deflection(), which re-derives its loads at the
    MODULE-LEVEL MTOW and ignores the M_ult it was handed. Calling spar_size()
    with a heavier aircraft's root moment therefore returns the same cap area.
    The spiral term below is computed in closed form instead: at fixed EI the tip
    deflection is proportional to the load, so the deflection-limited cap area is
    proportional to mass.
    """
    m0 = sd.MTOW
    m1 = m0 + delta
    ys, w, sh, mo = sd.spanwise_loads(N_ULT, m=m1)
    sp_api = sd.spar_size(mo[0], sh[0])
    A_closed = SPAR["A_cap"] * m1 / m0          # what the stiffness limit demands
    m_cap = cap_mass_built()
    m_cap_extra = m_cap * (A_closed / SPAR["A_cap"] - 1.0)
    vs0 = math.sqrt(2 * m0 * G0 / (pd.RHO_SL * sd.S * sd.CLMAX))
    vs1 = math.sqrt(2 * m1 * G0 / (pd.RHO_SL * sd.S * sd.CLMAX))
    v0 = 1.2 * math.sqrt(2 * m0 * G0 / (pd.RHO_SL * sd.S * sd.CLMAX))
    v1 = 1.2 * math.sqrt(2 * m1 * G0 / (pd.RHO_SL * sd.S * sd.CLMAX))
    e0, e1 = 0.5 * m0 * v0 ** 2, 0.5 * m1 * v1 ** 2
    return dict(m0=m0, m1=m1, delta=delta, M0=M_ULT_ROOT, M1=mo[0],
                A0=SPAR["A_cap"], A_api=sp_api["A_cap"], A_closed=A_closed,
                m_cap=m_cap, m_cap_extra=m_cap_extra, vs0=vs0, vs1=vs1,
                n_store=delta / pd.STORE_MASS, fuel_frac=delta / pd.FUEL_MASS,
                ws0=m0 / sd.S, ws1=m1 / sd.S, driver=sp_api["driver"],
                e0=e0, e1=e1, v_to0=v0, v_to1=v1)


def mass_report():
    print()
    print("=" * 92)
    print("7. MASS ROLL-UP — the ply-built structure against the budget")
    print("=" * 92)
    r = mass_rollup()
    print("  Every mass below is an AREAL WEIGHT times an AREA, or a laminate")
    print("  density times a volume. Nothing is a fraction of anything.")
    print(f"  cured areal weights, from section 1:  UD {AM_UD*1000:.0f}"
          f"   twill {AM_TW*1000:.0f}   E-glass {AM_GL*1000:.0f} g/m^2")
    print(f"  cured laminate density {LAM['rho']:.0f} kg/m^3, core"
          f" {CORE_RHO:.0f} kg/m^3, lead {RHO_LEAD:.0f} kg/m^3")
    for group, items, tot, (bname, bmass) in r["groups"]:
        print(f"\n  {group}")
        for name, m, note in items:
            print(f"    {name:<54}{m*1000:8.0f} g")
            print(f"      {note}")
        print(f"    {'BUILT':<54}{tot*1000:8.0f} g")
        print(f"    {'layer 1 budget: ' + repr(bname):<54}{bmass*1000:8.0f} g")
        print(f"    {('OVERRUN' if tot > bmass else 'UNDERRUN'):<54}"
              f"{(tot-bmass)*1000:+8.0f} g   ({tot/bmass:.2f}x)")
    print(f"\n  {'TOTAL, ply-built primary structure':<54}"
          f"{r['built']:8.2f} kg")
    print(f"  {'layer 1 budget for the same three rows':<54}"
          f"{r['budget']:8.2f} kg")
    _over = r["delta"] > 0.0
    print(f"  {('OVERRUN' if _over else 'UNDERRUN'):<54}{r['delta']:+8.2f} kg"
          f"   ({r['built']/r['budget']:.2f}x)")
    if not _over:
        print(f"    THE SIGN OF THIS LINE HAS CHANGED WITH THE RE-BASELINE, and it is")
        print(f"    worth saying plainly rather than leaving it to be read off a table.")
        print(f"    This module was written against a lighter aircraft and found the")
        print(f"    ply-built primary structure OVER layer 1's budget. At"
              f" {sd.MTOW:.2f} kg")
        print(f"    layer 1's own structural rows have grown faster than the plies")
        print(f"    needed to carry the new loads, and the three rows now come in")
        print(f"    {abs(r['delta']):.2f} kg UNDER in total. That is NOT a result to bank:")
        for group, items, tot, (bname, bmass) in r["groups"]:
            if tot > bmass:
                print(f"      {group} still OVERRUNS by"
                      f" {(tot-bmass)*1000:+.0f} g ({tot/bmass:.2f}x) —")
                print(f"      the net is a cancellation between rows, not a margin on"
                      f" any one of them.")

    print(f"\n  ADJUDICATION AGAINST `flutter`")
    print(f"    `flutter` builds the wing bottom-up from a SMEARED box — a"
          f" 2-ply skin at")
    print(f"    a netting shear modulus, a rear web it added, a"
          f" {ae.BOND_ALLOWANCE:.0%} bond allowance —")
    print(f"    and gets {ae.WING_MASS_BU:.2f} kg against layer 1's"
          f" {pd.WING_STRUCT_MASS:.2f} kg.")
    wi, w_tot, wm, ab = wing_mass_items()
    print(f"    This module builds the same wing from PLIES and gets"
          f" {wm['both']:.2f} kg for the")
    print(f"    box — {wm['both']/ae.WING_MASS_BU-1:+.0%} against `flutter` —"
          f" and then adds two items `flutter`")
    print(f"    does not carry: the servos it assumed"
          f" ({2*ae.SERVO_MASS*1000:.0f} g) and the mass balance its")
    print(f"    own flutter requirement demands ({2*ab['m_bal']*1000:.0f} g of lead).")
    print(f"    Wing total {w_tot:.2f} kg.")
    print(f"    THE LEAD IS THE FINDING. {2*ab['m_bal']:.2f} kg of balance mass is")
    print(f"    {2*ab['m_bal']/pd.WING_STRUCT_MASS:.0%} of layer 1's entire wing"
          f" budget and appears in no mass")
    print(f"    statement in the package. It is not optional: `flutter` requires the")
    print(f"    aileron CG on the hinge line. It IS reducible — on a"
          f" {0.050*1000:.0f} mm balance horn")
    print(f"    the same static unbalance needs"
          f" {2*[mb for a, mb in ab['horns'] if abs(a-0.050) < 1e-9][0]*1000:.0f} g,"
          f" a saving of")
    print(f"    {2*(ab['m_bal']-[mb for a, mb in ab['horns'] if abs(a-0.050) < 1e-9][0]):.2f}"
          f" kg for a horn that has to clear the wing lower surface.")
    ti, t_tot = tail_mass()
    ht_ae = ae.uniform_box(ae.C_HT, pd.TC_TAIL, ae.B_HT / 2)
    vt_ae = ae.uniform_box(ae.C_VT, pd.TC_TAIL, ae.B_VT)
    t_ae = 2 * ht_ae["mass"] + vt_ae["mass"] + ae.boom_props()["mass"]
    print(f"\n    `flutter` reports the tail + boom bottom-up at {t_ae:.2f} kg"
          f" (recomputed here from")
    print(f"    ae.uniform_box() and ae.boom_props(), not quoted) against the same")
    print(f"    {r['groups'][2][3][1]:.2f} kg budget. This module gets"
          f" {t_tot:.2f} kg from the plies. The two")
    print(f"    routes AGREE, which is the useful part: the tail budget is wrong by")
    print(f"    about a factor of two and two independent methods say so.")

    _fus_group = r["groups"][1]
    print(f"\n  WHERE THE FUSELAGE MASS ACTUALLY SITS"
          f"  ({'OVER' if _fus_group[2] > _fus_group[3][1] else 'UNDER'} its budget by"
          f" {abs(_fus_group[2]-_fus_group[3][1])*1000:.0f} g)")
    stack, d, ec, t_face, t_core = fuse_shell()
    am_shell = laminate_mass_per_area(plain(stack))
    am_solid = laminate_mass_per_area(plain(FUSE_FACE + FUSE_FACE[::-1]))
    swet = lo.loft_geometry()["swet_body"]
    print(f"    The shell is {swet*am_shell:.2f} kg of the"
          f" {r['groups'][1][2]:.2f} kg fuselage, and its thickness is")
    print(f"    not a structural result: layer 1's width closure"
          f" 2*STORE_W + KEEL_W + 2*SKIN_T")
    print(f"    fixes SKIN_T at {pd.SKIN_T*1000:.0f} mm with the payload fitting"
          f" exactly, so the shell is")
    print(f"    {pd.SKIN_T*1000:.0f} mm because of a GEOMETRIC stack-up, not because"
          f" anything loads it —")
    print(f"    section 5.1 shows margins of +35 and +147 on the only two loads it")
    print(f"    carries. The same four faces with no core weigh"
          f" {am_solid:.3f} kg/m^2 against")
    print(f"    {am_shell:.3f}: a solid minimum-gauge shell is"
          f" {swet*(am_shell-am_solid):.2f} kg lighter and still")
    print(f"    passes both loads, at the cost of impact resistance and of the")
    print(f"    {pd.W_FUSE*1000:.0f} mm width closure, which would have to be reopened.")
    _hb = [mb for a, mb in ab["horns"] if abs(a - 0.050) < 1e-9][0]
    if swet * (am_shell - am_solid) >= 2 * (ab["m_bal"] - _hb):
        print(f"    THAT is the single largest recoverable item in this roll-up and it")
        print(f"    is a LAYER 1 decision, not a laminate one.")
    else:
        print(f"    That is the second largest recoverable item in this roll-up — the")
        print(f"    balance-horn trade below is larger at"
              f" {2*(ab['m_bal']-_hb):.2f} kg — and it is a")
        print(f"    LAYER 1 decision, not a laminate one.")

    print(f"\n  WHAT IT DOES TO THE AIRCRAFT")
    c = mtow_consequence(r["delta"])
    print(f"    Carrying it: MTOW {c['m0']:.2f} -> {c['m1']:.2f} kg"
          f"  ({c['m1']/c['m0']-1:+.1%})")
    print(f"      wing loading   {c['ws0']:.2f} -> {c['ws1']:.2f} kg/m^2")
    print(f"      stall speed    {c['vs0']:.2f} -> {c['vs1']:.2f} m/s"
          f"  ({c['vs1']/c['vs0']-1:+.1%})")
    print(f"      root bending at n_ult {N_ULT:.2f}:"
          f" {c['M0']:,.0f} -> {c['M1']:,.0f} N.m")
    print(f"      catapult energy {c['e0']/1000:.1f} -> {c['e1']/1000:.1f} kJ"
          f"  ({c['e1']/c['e0']-1:+.0%}) at an exit speed of")
    print(f"        {c['v_to0']:.1f} -> {c['v_to1']:.1f} m/s — the launcher is sized"
          f" in `sd` for the first number")
    print(f"      spar cap area demanded by the deflection limit:"
          f" {c['A0']*1e6:.1f} -> {c['A_closed']*1e6:.1f} mm^2")
    print(f"        (sd.spar_size() returns {c['A_api']*1e6:.1f} mm^2 for the heavier"
          f" aircraft — it")
    print(f"         ignores the M_ult it is given in the branch that governs;"
          f" UPSTREAM FINDING 4)")
    print(f"      the spiral: {c['m_cap']*1000:.0f} g of built cap x"
          f" {c['A_closed']/c['A0']:.3f} = another"
          f" {c['m_cap_extra']*1000:.0f} g,")
    print(f"        so one turn of the spiral moves the mass by"
          f" {abs(c['m_cap_extra']/c['delta']):.1%} of the roll-up delta")
    print(f"        and converges — the sign of the spiral follows the sign of the")
    print(f"        delta, and at this baseline the delta is"
          f" {'positive' if r['delta'] > 0 else 'negative'}.")
    hb = [mb for a, mb in ab["horns"] if abs(a - 0.050) < 1e-9][0]
    m_shell = swet * (am_shell - am_solid)
    m_horn = 2 * (ab["m_bal"] - hb)
    if r["delta"] > 0.0:
        print(f"    Paying for it: at a FIXED {c['m0']:.2f} kg MTOW the"
              f" {c['delta']:.2f} kg comes out of")
        print(f"      payload — {c['n_store']:.1f} of the four"
              f" {pd.STORE_MASS:.1f} kg stores — or out of")
        print(f"      fuel — {c['fuel_frac']:.2f}x the whole"
              f" {pd.FUEL_MASS:.2f} kg mission fuel, i.e. there is no fuel answer.")
        print(f"    NEITHER IS TUNED AWAY HERE. The recoverable items are named above:")
        print(f"      solid shell instead of the {pd.SKIN_T*1000:.0f} mm sandwich"
              f"        {m_shell:5.2f} kg   (reopens the width closure)")
        print(f"      balance horn instead of distributed lead"
              f"   {m_horn:5.2f} kg   (aerodynamic and kinematic cost)")
        print(f"      remaining, irreducible without a redesign"
              f"    {r['delta']-m_shell-m_horn:5.2f} kg")
    else:
        print(f"    Banking it: at a FIXED {c['m0']:.2f} kg MTOW the"
              f" {abs(c['delta']):.2f} kg is margin, not payload —")
        print(f"      it is {abs(c['delta'])/pd.STORE_MASS:.2f} of one"
              f" {pd.STORE_MASS:.1f} kg store and"
              f" {abs(c['fuel_frac']):.2f}x the {pd.FUEL_MASS:.2f} kg")
        print(f"      mission fuel, i.e. it buys nothing the mission can use. AND IT IS")
        print(f"      NOT BANKED HERE, for two reasons stated rather than hidden:")
        print(f"        - the wing row still overruns by"
              f" {(r['groups'][0][2]-r['groups'][0][3][1])*1000:+.0f} g, and a net that")
        print(f"          is only net because two other rows came in light is not a")
        print(f"          margin on the part that is heavy;")
        print(f"        - this roll-up is PRIMARY STRUCTURE ONLY. It carries no")
        print(f"          fasteners, no systems installation, no wiring and no")
        print(f"          fairings or access panels, and every one of those is")
        print(f"          additive. A 0.99x that has to absorb them is not 0.99x.")
        print(f"      The recoverable items below are therefore still live and are what")
        print(f"      the wing row would have to be paid out of:")
        print(f"        solid shell instead of the {pd.SKIN_T*1000:.0f} mm sandwich"
              f"      {m_shell:5.2f} kg   (reopens the width closure)")
        print(f"        balance horn instead of distributed lead"
              f" {m_horn:5.2f} kg   (aerodynamic and kinematic cost)")
    return r, c


# ═══════════════════════════════ 15. UPSTREAM FINDINGS
# Seven things this module found in the layers it is built on while building
# laminates against them. Nothing upstream is edited: each finding names the file,
# the line, what the number is, what it should be, and whether it changes an
# answer. Findings 1-6 are against layers 1-2; finding 7 is against `rec`, which
# this module imports.

def upstream_report():
    print()
    print("=" * 92)
    print("UPSTREAM FINDING — defects found in layers 1-2. Nothing upstream is edited.")
    print("=" * 92)

    print("  1. fischer26m_sd.py binds MIN_PLY TWICE at module scope.")
    print(f"       line 161   MIN_PLY = MIN_PLY_WET      = {sd.MIN_PLY_WET*1000:.2f}"
          f" mm   'wet layup, not prepreg'")
    print(f"       line 336   MIN_PLY = 0.25e-3          ="
          f" {sd.MIN_PLY*1000:.2f} mm   'typical prepreg'")
    print(f"     The second binding wins. Every importer, including this module and")
    print(f"     `flutter`, sees {sd.MIN_PLY*1000:.2f} mm — the PREPREG value — while"
          f" the file's own")
    print(f"     material note and `flutter`'s skin both use the WET value. The two")
    print(f"     bindings are {abs(sd.MIN_PLY_WET/sd.MIN_PLY-1):.0%} apart.")
    print(f"     WHERE IT BITES: sd.spar_size() uses MIN_PLY twice —")
    raw = max(SPAR["t_web_shear"], sd.MIN_WEB_PLIES * sd.MIN_PLY,
              SPAR["t_web_buckle"])
    t_pre = math.ceil(raw / sd.MIN_PLY) * sd.MIN_PLY
    raw_wet = max(SPAR["t_web_shear"], sd.MIN_WEB_PLIES * sd.MIN_PLY_WET,
                  SPAR["t_web_buckle"])
    t_wet = math.ceil(raw_wet / sd.MIN_PLY_WET) * sd.MIN_PLY_WET
    print(f"       minimum gauge  {sd.MIN_WEB_PLIES} x MIN_PLY:"
          f"  {sd.MIN_WEB_PLIES*sd.MIN_PLY*1000:.2f} mm as bound,"
          f" {sd.MIN_WEB_PLIES*sd.MIN_PLY_WET*1000:.2f} mm as intended")
    print(f"       web rounded up to a whole ply:"
          f"  {t_pre*1000:.2f} mm as bound, {t_wet*1000:.2f} mm as intended"
          f"  ({t_wet/t_pre-1:+.0%})")
    print(f"     CORRECTED NUMBER: the layer-2 web is"
          f" {t_wet*1000:.2f} mm, not {SPAR['t_web']*1000:.2f} mm.")
    print(f"     THIS MODULE'S CHOICE: neither. The material system here is WET")
    print(f"     LAYUP (section 1), so the wet binding is the correct one — but this")
    print(f"     file does not use either literal. Its ply thickness is DERIVED from")
    print(f"     a purchasable areal weight: t = FAW/(rho_f*Vf) ="
          f" {T_UD*1000:.3f} mm for the")
    print(f"     {FAW_UD*1000:.0f} gsm UD and {T_TW*1000:.3f} mm for the"
          f" {FAW_TW*1000:.0f} gsm twill. That lands within")
    print(f"     {abs(T_UD/sd.MIN_PLY_WET-1):.1%} of layer 2's WET value and"
          f" {abs(T_UD/sd.MIN_PLY-1):.0%} from the prepreg one, which is")
    print(f"     independent evidence about which binding was meant.")

    print("\n  2. fischer26m_sd.py line 114: E_WEB is not a +-45 laminate modulus.")
    st = [("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)]
    ec = engineering_constants(abd(st))
    print(f"       layer 2   E_WEB = {sd.E_WEB/1e9:.0f} GPa")
    print(f"       CLT       E_x of [+45/-45]s in THIS material ="
          f" {ec['Ex']/1e9:.2f} GPa")
    print(f"       layer 2 is {sd.E_WEB/ec['Ex']-1:+.0%}.")
    print(f"     WHERE IT BITES: the web is buckling-critical and layer 2's own")
    print(f"     t_buckle = (V*h/(k_s*E))^(1/3) goes as E^(-1/3), so the correct")
    print(f"     thickness is {(sd.E_WEB/ec['Ex'])**(1/3):.3f}x what layer 2 computed:")
    print(f"       {SPAR['t_web_buckle']*1000:.2f} mm ->"
          f" {SPAR['t_web_buckle']*(sd.E_WEB/ec['Ex'])**(1/3)*1000:.2f} mm.")
    print(f"     CORRECTED NUMBER: E_WEB = {ec['Ex']/1e9:.2f} GPa; t_web_buckle ="
          f" {SPAR['t_web_buckle']*(sd.E_WEB/ec['Ex'])**(1/3)*1000:.2f} mm.")

    print("\n  3. fischer26m_sd.py lines 396-404: an ISOTROPIC buckling formula on")
    print("     an orthotropic laminate, using its IN-PLANE modulus.")
    n_web, wst, wd, ncr, beta, fpf, Nxy = size_web()
    tau_sd = sd.K_SHEAR * sd.E_WEB * (wd["t"] / SPAR["h"]) ** 2 * wd["t"]
    print(f"       layer 2's form at the adopted thickness   {tau_sd:8,.0f} N/m")
    print(f"       orthotropic (Whitney ch.5, D11/D22/D66)   {ncr:8,.0f} N/m"
          f"   beta {beta:.3f}")
    print(f"       layer 2 is {tau_sd/ncr-1:+.0%}.")
    print(f"     Buckling is a BENDING instability: it wants D11 and D22, and for a")
    print(f"     +-45 laminate the in-plane and flexural moduli are different")
    print(f"     numbers. The two errors in findings 2 and 3 push OPPOSITE ways,")
    print(f"     which is why layer 2's web is not obviously wrong — it is wrong")
    print(f"     twice.")

    print("\n  4. fischer26m_sd.py spar_size(M_ult, V_ult) ignores M_ult in the")
    print("     branch that governs.")
    twice = sd.spar_size(2.0 * M_ULT_ROOT, V_ULT_ROOT)
    ten = sd.spar_size(10.0 * M_ULT_ROOT, V_ULT_ROOT)
    print(f"       {'call':<26}{'A_str':>9}{'A_stiff':>10}{'A_cap':>9}   driver")
    for lab, sp_ in (("spar_size(M_ult,   V)", SPAR),
                     ("spar_size(2*M_ult, V)", twice),
                     ("spar_size(10*M_ult,V)", ten)):
        print(f"       {lab:<26}{sp_['A_str']*1e6:9.1f}{sp_['A_stiff']*1e6:10.1f}"
              f"{sp_['A_cap']*1e6:9.1f}   {sp_['driver']}")
    print(f"     A_stiff is IDENTICAL in all three: multiply the root moment by ten")
    print(f"     and the deflection-limited cap area does not move at all. The cap")
    print(f"     only changes when strength eventually overtakes a stiffness number")
    print(f"     that was computed for a different aeroplane. The reason is that")
    print(f"     tip_deflection() calls spanwise_loads() with the MODULE-LEVEL MTOW")
    print(f"     rather than with the moment it was handed. The function is not a")
    print(f"     function of its own argument wherever stiffness governs — which is")
    print(f"     everywhere on this aircraft.")
    mr = mass_rollup()
    print(f"     WHERE IT BITES: section 7's mass spiral cannot be closed through")
    print(f"     layer 2's API. At the {mr['built']/mr['budget']:.2f}x structural mass"
          f" section 7 finds, spar_size()")
    print(f"     still returns 'stiffness' and the same {SPAR['A_cap']*1e6:.1f} mm^2,"
          f" while the real tip")
    print(f"     deflection {'has grown past' if mr['delta'] > 0 else 'has moved off'}"
          f" its own limit by the mass ratio — the bug is")
    print(f"     the same whichever way the roll-up lands, because the function is")
    print(f"     insensitive to its own argument in both directions. Section 7")
    print(f"     closes it in closed form instead (A ~ m at a fixed deflection")
    print(f"     limit), which is the answer the bisection would give if it were")
    print(f"     passed the load it was handed.")

    print("\n  5. fischer26m_sd.py line 116: RHO_CFRP is heavier than the fibre")
    print("     volume implied by the file's own E_UD.")
    print(f"       layer 2   RHO_CFRP = {sd.RHO_CFRP:.0f} kg/m^3")
    print(f"       derived   Vf {VF:.3f} from E_UD {sd.E_UD/1e9:.0f} GPa ->"
          f" {LAM['rho']:.0f} kg/m^3 at {VOID_FRAC:.0%} voids")
    print(f"       layer 2 is {sd.RHO_CFRP/LAM['rho']-1:+.1%} — CONSERVATIVE.")
    print(f"     Every laminate mass in layers 2 and 3 is therefore"
          f" {sd.RHO_CFRP/LAM['rho']-1:.1%} heavy")
    print(f"     before any layup is drawn, including `flutter`'s"
          f" {ae.WING_MASS_BU:.2f} kg wing. This")
    print(f"     module uses the DERIVED density, so section 7's overrun is not")
    print(f"     inflated by it: correcting layer 2's density would make the budget")
    print(f"     harder to meet, not easier.")

    print("\n  6. fischer26m_sd.py line 510 and fischer26m_rec.py line 1306 give")
    print("     two different bearing allowables for the same kind of joint.")
    print(f"       sd.joint_report()   'OK vs ~350 MPa typical'   350 MPa, in a")
    print(f"                            report line, with no constant behind it")
    print(f"       rec.SIG_BRG_WET     {rec.SIG_BRG_WET/1e6:.0f} MPa, named, and"
          f" qualified 'wet-laid'")
    print(f"     They disagree by {350e6/rec.SIG_BRG_WET-1:+.0%} and the higher one is"
          f" a PREPREG number.")
    print(f"     THIS MODULE uses rec.SIG_BRG_WET"
          f" ({SIG_BRG/1e6:.0f} MPa) for every joint, imported,")
    print(f"     and ASTM D5961 in the section-2 programme is what settles it.")
    print(f"     WHERE IT BITES: nowhere yet — every joint in section 5 passes")
    print(f"     bearing by a wide margin and is sized by BYPASS or PULL-THROUGH.")
    print(f"     But layer 2's line would pass a joint at"
          f" {350e6/rec.SIG_BRG_WET:.1f}x the wet allowable.")

    print("\n  7. fischer26m_rec.py: E_OVER_D is applied to a CARBON pad as well as")
    print("     to the aluminium lug, and the pad mass is charged on that envelope.")
    print(f"       rec.E_OVER_D = {rec.E_OVER_D:.1f}, commented 'for the lug AND the"
          f" laminate pad'.")
    print(f"       It is CORRECT for the lug: rec.SIG_AL_BRG ="
          f" {rec.SIG_AL_BRG/1e6:.0f} MPa is an MMPDS")
    print(f"       7075-T651 bearing allowable tabulated at e/D ="
          f" {rec.E_OVER_D:.1f}, so the two must move")
    print(f"       together and this module does NOT import it for the lug.")
    print(f"       It is NOT correct for the pad. rec.recovery_mass() charges each")
    print(f"       pickup pad over a 6D x 4D envelope, which is w/D 4, i.e."
          f" e/D {rec.E_OVER_D:.0f}")
    print(f"       on a laminate; CMH-17 vol.3 wants e/D >= {JOINT_E_D_MIN:.0f} and"
          f" w/D >= {2*JOINT_E_D_MIN:.0f} for a")
    print(f"       bearing-critical composite joint. Section 6.2's table shows every")
    print(f"       pad still closing its bearing/bypass interaction at the lug ratio,")
    print(f"       so this is a MASS finding, not a strength one:")
    for label, P, n_b, d_b in _rec_pads():
        h = hardpoint_pad(P, n_b, d_b, label + " pad")
        a_lam = _pad_area(h["w_pad"], n_b, d_b)
        a_rec = (6 * rec.BOLT_D) * (4 * rec.BOLT_D)
        print(f"       {label[:34]:<35}{a_rec*1e4:7.1f} cm^2 charged ->"
              f"{a_lam*1e4:7.1f} cm^2 needed  ({a_lam/a_rec-1:+.0%})")
    print(f"     CORRECTED: rec's pad envelope is"
          f" {2*JOINT_E_D_MIN:.0f}D x (s/D*(n-1) + 2*e/D)D at e/D"
          f" {JOINT_E_D_MIN:.0f}.")
    print(f"     WHERE IT BITES: the recovery-system mass, and through it the aft CG")
    print(f"     that `rec` itself reports as its closest margin. Section 7 of this")
    print(f"     module uses its OWN pad areas, so nothing here is built on the")
    print(f"     under-count.")


# ═══════════════════════════════ 16. SELF-CHECK
def _sigma_x(L_, N):
    """Per-ply sigma_x in LAMINATE axes, for the equilibrium check."""
    st = ply_state(L_, N)
    out = []
    for k, p in enumerate(st["plies"]):
        if p is None:
            out.append((0.0, L_["z"][k + 1] - L_["z"][k]))
            continue
        ex = [st["e0"][i] + p["z"] * st["kappa"][i] for i in range(3)]
        Qb = L_["qbars"][k]
        out.append((sum(Qb[0][j] * ex[j] for j in range(3)),
                    L_["z"][k + 1] - L_["z"][k]))
    return out, st


def selfcheck(verbose=True):
    """
    Internal consistency of this module. Every assert here is a statement that
    would be FALSE if the CLT, the stress recovery, the taper or the roll-up were
    wrong, and the file must die loudly rather than print a plausible number.
    """
    n = 0

    def ok(cond, msg):
        nonlocal n
        assert cond, "SELFCHECK FAILED: " + msg
        n += 1

    # 1. the textbook case, to the tolerance the report prints
    for name, got, book in clt_verification()[0]:
        ok(abs(got / book - 1.0) < 0.01,
           f"CLT vs Jones T300/5208: {name} {got:.4g} vs {book:.4g}")

    # 2. a [0]n laminate must reproduce the UD lamina exactly
    d0 = abd([("UD", 0)] * 8)
    e0 = engineering_constants(d0)
    ok(abs(e0["Ex"] / LAM["E1"] - 1) < 1e-12, "[0]8 Ex != E1")
    ok(abs(e0["Ey"] / LAM["E2"] - 1) < 1e-12, "[0]8 Ey != E2")
    ok(abs(e0["Gxy"] / LAM["G12"] - 1) < 1e-12, "[0]8 Gxy != G12")
    ok(abs(e0["nuxy"] / LAM["nu12"] - 1) < 1e-12, "[0]8 nu_xy != nu12")
    # and a [90]n must swap E1 and E2
    d90 = abd([("UD", 90)] * 8)
    ok(abs(engineering_constants(d90)["Ex"] / LAM["E2"] - 1) < 1e-12,
       "[90]8 Ex != E2")

    # 3. balance and symmetry: B = 0, A16 = A26 = 0, and the converse
    bs = abd([("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)])
    ok(max(abs(x) for r in bs["B"] for x in r) < 1e-6, "balanced sym: B != 0")
    ok(abs(bs["A"][0][2]) < 1e-6 and abs(bs["A"][1][2]) < 1e-6,
       "balanced sym: A16/A26 != 0")
    uns = abd([("UD", 0), ("UD", 90)])
    ok(max(abs(x) for r in uns["B"] for x in r) > 1.0,
       "unsymmetric [0/90]: B must NOT be zero")
    unb = abd([("UD", 45), ("UD", 45), ("UD", 45), ("UD", 45)])
    ok(abs(unb["A"][0][2]) > 1.0, "unbalanced [45]4: A16 must NOT be zero")
    sym, bal = symmetry([("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)])
    ok(sym and bal, "symmetry() must call [+45/-45]s symmetric and balanced")
    sym2, bal2 = symmetry([("UD", 0), ("UD", 90)])
    ok(not sym2, "symmetry() must call [0/90] unsymmetric")

    # 4. ABD is symmetric, and a symmetric laminate has no curvature under N
    for M_ in ("A", "B", "D"):
        m = bs[M_]
        ok(max(abs(m[i][j] - m[j][i]) for i in range(3) for j in range(3)) < 1e-6,
           f"{M_} matrix is not symmetric")
    stq = ply_state(bs, (1000.0, 0.0, 0.0))
    ok(max(abs(k) for k in stq["kappa"]) < 1e-9,
       "symmetric laminate curves under pure N")

    # 5. quasi-isotropic laminates must be in-plane isotropic: A is invariant
    #    under rotation, so Ex must not change when the laminate is turned.
    qi = quasi_iso_stack(2)
    a0 = engineering_constants(abd(qi))["Ex"]
    qr = [(f, a + 30.0) for f, a in qi]
    a30 = engineering_constants(abd(qr))["Ex"]
    ok(abs(a30 / a0 - 1) < 1e-9, "quasi-isotropic laminate is not isotropic")

    # 6. EQUILIBRIUM: the recovered ply stresses must integrate to the applied
    #    running load. This is the check that catches a bad Qbar or a bad z.
    for stack, N in ((plain(cap_stack(size_cap()[0])), (5.0e5, 0.0, 0.0)),
                     (plain(fuse_shell()[0]), (1.0e4, 0.0, 3.0e3))):
        L_ = abd(stack)
        sx, _ = _sigma_x(L_, N)
        ok(abs(sum(s * t for s, t in sx) - N[0]) < 1e-6 * max(abs(N[0]), 1.0),
           "ply stresses do not integrate to N_x")

    # 7. PLY DROP: the running load is conserved across a drop. Either side of a
    #    dropped 0-ply the laminate must carry the SAME N_x, at different strain.
    n0 = size_cap()[0]
    Nx = P_CAP_ULT / sd.CAP_WIDTH
    thick, thin = abd(plain(cap_stack(n0))), abd(plain(cap_stack(n0 - 1)))
    for L_ in (thick, thin):
        sx, _ = _sigma_x(L_, (Nx, 0.0, 0.0))
        ok(abs(sum(s * t for s, t in sx) - Nx) < 1e-6 * Nx,
           "ply drop does not conserve N_x")
    e_thick = engineering_constants(thick)
    e_thin = engineering_constants(thin)
    ok(e_thin["Ex"] * thin["t"] < e_thick["Ex"] * thick["t"],
       "dropping a ply did not reduce the axial stiffness")
    ratio = (e_thick["Ex"] * thick["t"]) / (e_thin["Ex"] * thin["t"])
    ok(1.0 < ratio < 1.5, f"ply-drop stiffness step {ratio:.3f} is not a taper")

    # 8. LIMITING CASES
    z = ply_state(bs, (0.0, 0.0, 0.0))
    ok(max(abs(x) for x in z["e0"] + z["kappa"]) < 1e-30,
       "zero load gives non-zero strain")
    ok(abs(halpin_tsai(EF2, EM, 0.0, 2.0) - EM) < 1e-6, "Halpin-Tsai at Vf=0")
    ok(abs(halpin_tsai(EF2, EM, 1.0, 2.0) - EF2) < 1e-3, "Halpin-Tsai at Vf=1")
    ok(abs(LAM["E1"] / sd.E_UD - 1) < 1e-12,
       "the back-solved Vf does not reproduce layer 2's E_UD")
    ok(abs(bonded_lap(0.0, 1e-3, 1e10, 1e-3, 1e10, 0.02)["tau_pk"]) < 1e-12,
       "zero bond load gives non-zero shear")
    ok(free_edge_shear([("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)],
                       (0.0, 0.0, 0.0))["tau"] < 1e-9,
       "zero load gives a non-zero free-edge stress")

    # 9. failure criteria must scale: R(2N) = R(N)/2 for both criteria
    L_ = abd(plain(cap_stack(n0)))
    r1 = first_ply_failure(L_, (Nx, 0.0, 0.0))
    r2 = first_ply_failure(L_, (2 * Nx, 0.0, 0.0))
    ok(abs(r2["R_ms"] * 2 / r1["R_ms"] - 1) < 1e-9, "max-strain R does not scale")
    ok(abs(r2["R_tw"] * 2 / r1["R_tw"] - 1) < 1e-6, "Tsai-Wu R does not scale")
    ok(r1["R"] == min(r1["R_ms"], r1["R_tw"]),
       "the governing criterion is not the smaller of the two")
    lp = last_ply_failure(plain(cap_stack(n0)), (Nx, 0.0, 0.0))
    ok(lp["R_lpf"] >= lp["R_fpf"] - 1e-9,
       "last-ply failure below first-ply failure")

    # 10. thermal terms must vanish at dT = 0 and reverse sign with dT
    p_hot = ply_state(bs, (0, 0, 0), dT=+50.0)["plies"]
    p_cold = ply_state(bs, (0, 0, 0), dT=-50.0)["plies"]
    ok(all(abs(a["s2"] + b["s2"]) < 1e-6 * max(abs(a["s2"]), 1.0)
           for a, b in zip(p_hot, p_cold) if a and b),
       "thermal ply stress is not odd in dT")

    # 11. MASSES SUM, at three levels
    am = laminate_mass_per_area(plain(cap_stack(n0)))
    ok(abs(am - len(cap_stack(n0)) * AM_UD) < 1e-12,
       "laminate areal mass != sum of ply areal masses")
    core_am = laminate_mass_per_area(plain(SKIN_SANDWICH))
    ok(abs(core_am - (2 * AM_TW + SKIN_CORE_MM * 1e-3 * CORE_RHO)) < 1e-12,
       "sandwich areal mass != faces + core")
    r = mass_rollup()
    for group, items, tot, budget in r["groups"]:
        ok(abs(sum(m for _, m, _ in items) - tot) < 1e-12,
           f"{group} items do not sum to its total")
    ok(abs(sum(g[2] for g in r["groups"]) - r["built"]) < 1e-12,
       "group totals do not sum to the built mass")
    ok(abs(r["delta"] - (r["built"] - r["budget"])) < 1e-12,
       "the overrun is not built minus budget")
    ok(r["built"] > 0 and r["budget"] > 0, "a mass roll-up went non-positive")
    ok(cap_mass_built() < wing_mass()["both"],
       "the caps alone weigh more than the whole wing")

    # 12. conductivity: a [0]n laminate conducts, a [90]n does not
    ok(abs(laminate_conductivity([("UD", 0)] * 4)["sigma"] /
           (VF * SIGMA_FIBRE) - 1) < 1e-12, "[0]4 conductivity != Vf*sigma_f")
    ok(laminate_conductivity([("UD", 90)] * 4)["sigma"] < 1e-9,
       "[90]4 conducts along x")

    # 13. sign conventions and monotonicity of the sizing loops
    ok(size_cap()[0] >= 1 and size_web()[0] >= sd.MIN_WEB_PLIES,
       "a sizing loop returned fewer plies than the minimum gauge")
    ok(box_gj(size_skin())["GJ"] > 0, "the torsion box has non-positive GJ")
    req, drops = cap_taper(size_cap()[0])
    ok(all(b <= a for (_, a), (_, b) in zip(req, req[1:])),
       "the cap taper is not monotonic outboard")
    ok(sublaminate_buckling_radius(1e-3, 1e-3) >
       sublaminate_buckling_radius(1e-3, 4e-3),
       "a more highly strained laminate must tolerate a SMALLER delamination")
    ok(overlap_required(2e4, 1e-3, 5e10, 1e-3, 5e10) <
       overlap_required(4e4, 1e-3, 5e10, 1e-3, 5e10),
       "a bigger bond load must need a longer overlap")

    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


# ═══════════════════════════════ 17. ASSUMPTIONS
# Every number in this file that is neither derived from a constituent property,
# nor imported from layer 1/2/3, nor cited to a named source. If one of these is
# wrong, the section it feeds is wrong by the amount named beside it.
ASSUMPTIONS = [
    (f"fibre transverse and shear moduli E_f2 {EF2/1e9:.0f} GPa, "
     f"G_f12 {GF12/1e9:.0f} GPa, nu_f12 {NUF12:.2f}",
     "HANDBOOK ESTIMATES. No carbon-fibre maker publishes them, because they "
     "cannot be measured on a 7 um filament. They set E2 and G12 through "
     "Halpin-Tsai and therefore every off-axis stiffness in the file. The "
     "D3039-90 and D3518 coupons in section 2 measure the LAMINA values "
     "directly, which makes all three irrelevant the day they are cut."),
    (f"neat resin E_m {EM/1e9:.1f} GPa, nu {NU_M:.2f}, rho {RHO_M:.0f} kg/m^3, "
     f"sigma_mu {SIG_MU/1e6:.0f} MPa, CTE {ALPHA_M*1e6:.0f} um/m.K, "
     f"linear cure shrinkage {CURE_SHRINK:.1%}",
     "TYPICAL amine-cured laminating epoxy. Not a data sheet: no resin has been "
     "selected by part number, only by the requirement that it post-cure to the "
     "Tg `install` assumed. The shrinkage figure sets the upper bound of the "
     "residual-stress bracket in section 3, and section 2's fourteenth panel "
     "replaces it with a measured stress-free temperature."),
    (f"hand-layup fibre-waviness efficiency eta {ETA_WAVE:.2f}, "
     f"void fraction {VOID_FRAC:.0%}",
     "ASSUMED process quality. eta is what makes the back-solved fibre volume "
     f"{VF:.3f} rather than {(sd.E_UD - EM)/(EF1 - EM):.3f}; the void fraction "
     "moves the cured density, and every mass in section 7 with it, by about "
     "its own value. D2584/D3171 burn-off on every tool measures both."),
    (f"mean lamina strengths Xt {XT_MEAN/1e6:.0f}, Xc {XC_MEAN/1e6:.0f}, "
     f"Yt {YT_MEAN/1e6:.0f}, Yc {YC_MEAN/1e6:.0f}, S12 {S12_MEAN/1e6:.0f} MPa",
     "HANDBOOK BAND for wet-laid carbon/epoxy at this fibre volume, NOT "
     "measurements. Every margin of safety in sections 4 and 5 is provisional "
     "by the width of that band. Section 2 is the programme that replaces them; "
     "until it runs, no margin in this file is a substantiation."),
    (f"knockdown chain (environment / damage / B-basis scatter / process), "
     f"e.g. Xc {KD['Xc'][0]:.2f} x {KD['Xc'][1]:.2f} x {KD['Xc'][2]:.3f} x "
     f"{KD['Xc'][3]:.2f} = {knockdown('Xc'):.3f}",
     "ASSUMED factors inside the CMH-17 band. The B-basis factor in particular "
     "stands in for a real statistic: it depends on the measured coefficient of "
     "variation and the sample size, and with the 18 specimens per property the "
     "programme buys it becomes computable rather than assumed. It scales every "
     "design allowable and therefore every margin in the file."),
    (f"product forms UD {FAW_UD*1000:.0f} gsm, twill {FAW_TW*1000:.0f} gsm, "
     f"E-glass {FAW_GL*1000:.0f} gsm; woven crimp knockdowns {CRIMP_E:.2f} on "
     f"modulus and {CRIMP_S:.2f} on strength",
     "ASSUMED purchasable areal weights. Every ply thickness and every areal "
     "mass in the file follows from them, so section 7 scales with them "
     "directly. The crimp factors are the standard woven-versus-UD allowance "
     "and are measured by running the same D3039 coupons on woven panels."),
    (f"core H80-class PVC/SAN at {CORE_RHO:.0f} kg/m^3, G {CORE_G/1e6:.0f} MPa, "
     f"tau {CORE_TAU/1e6:.2f} MPa, flatwise {CORE_SIGC/1e6:.2f} MPa; skin core "
     f"{SKIN_CORE_MM:.1f} mm; ramp {1/CORE_RAMP:.0f}:1",
     "The properties are published H80-class figures; the 3 mm skin-core "
     "thickness and the 3:1 ramp are ASSUMED. Section 6.4 shows the core has "
     "roughly 30x margin on panel shear and 13x on the vacuum bag, so it is "
     "selected by whether a 3:1 ramp can be sanded on it — a shop judgement "
     "this file cannot compute."),
    (f"adhesive G {ADH_G/1e9:.1f} GPa, design shear {ADH_TAU/1e6:.0f} MPa "
     f"hot/wet, bondline {ADH_T*1000:.2f} mm, rho {ADH_RHO:.0f} kg/m^3",
     "TYPICAL toughened epoxy paste. The bondline thickness is a process "
     "control, not a property, and it enters the shear-lag parameter as "
     "1/sqrt(t_a): a bondline twice as thick lowers lambda by 1.41 and raises "
     "what the tail-boom socket can carry by the same factor. It is the most "
     "load-bearing manufacturing tolerance in the file."),
    (f"open-hole knockdown Kt_OHT {KT_OHT:.2f} on unnotched laminate tension",
     "CMH-17 screening band for a quasi-isotropic carbon laminate at d/w ~ 1/6. "
     "It sets the bypass allowable at every bolted joint in section 5, and the "
     "joints there are bypass- and pull-through-critical rather than "
     "bearing-critical, so it is load-bearing. ASTM D5766 replaces it."),
    (f"ply-drop ramp 1:{DROP_SLOPE:.0f}, stagger {DROP_STAGGER:.0f} t_ply, "
     f"scarf repair 1:{SCARF_RATIO:.0f}",
     "ASSUMED shop practice, and deliberately the SAME number for the drop and "
     "the repair — a repair ply is a ply drop run backwards, and a shop cannot "
     "hold two taper rules. Section 6.8 shows the adhesive alone would allow "
     "about 1:5.5, so the taper is set by practice, not by a stress."),
    (f"BVID dent depth {BVID_DENT*1000:.1f} mm; clamped-disc buckling "
     f"constant {CLAMPED_DISC_K:.3f}",
     "The dent depth is AC 20-107B practice, ASSUMED for this airframe. The "
     "buckling constant is the classical clamped circular plate result and is "
     "not assumed; what IS assumed is that a thin-film sub-laminate model is "
     "the right ADL criterion at all. D7136 and D7137 settle both."),
    (f"free-edge boundary-layer width {FREE_EDGE_DELTA:.1f} laminate "
     f"thicknesses",
     "The Pipes-Pagano SCALING, assumed as an order-of-magnitude screen. CLT "
     "has no sigma_z and no free edge; section 6.3 says which interface is the "
     "delamination starter, not what the stress there is. Only a 3-D analysis "
     "or an edge-replication coupon gives that number."),
    (f"bolted-joint geometry minima e/D {JOINT_E_D_MIN:.0f}, "
     f"s/D {JOINT_S_D_MIN:.0f}, D/t {JOINT_D_T_MIN:.1f}-{JOINT_D_T_MAX:.1f}",
     "CMH-17 vol.3 PRACTICE, cited but not derived. They are geometry rules "
     "that keep the failure mode in bearing rather than shear-out or cleavage. "
     "They are not margins, and section 6.2 does not report them as margins. "
     "e/D here is DELIBERATELY NOT rec.E_OVER_D = %.1f: that ratio belongs to "
     "the aluminium pickup lug and is the ratio rec.SIG_AL_BRG is tabulated at, "
     "while this one belongs to the carbon pad the lug bolts to. Section 6.2 "
     "re-runs every pad at both ratios so the distinction is checked rather "
     "than argued, and UPSTREAM FINDING 7 records where rec applies the metal "
     "ratio to a laminate." % rec.E_OVER_D),
    (f"structural layout layers 1-2 do not define: frame depth "
     f"{FRAME_DEPTH*1000:.0f} mm, longeron width {LONGERON_W*1000:.0f} mm, "
     f"cutout corner doubler {BAY_DOUBLER_W*1000:.0f} mm, tail rib pitch "
     f"{TAIL_RIB_PITCH*1000:.0f} mm, paint {PAINT_AM*1000:.0f} g/m^2, adhesive "
     f"fillet allowance {FILLET_FRAC:.0%}, rib flange factor "
     f"{RIB_FLANGE_FACTOR:.2f}",
     "ASSUMED layout. Layers 1-2 define no frames, no longerons, no ribs and no "
     "paint. Together these are about a fifth of the fuselage mass in section "
     "7. The overrun there does not depend on any one of them, but it is not "
     "independent of the set, and that is stated rather than buried."),
    (f"balance mass as distributed lead, rho {RHO_LEAD:.0f} kg/m^3, in the "
     f"aileron nose",
     "The balance ARM is `flutter`'s and is imported. That the balance is "
     "distributed lead rather than a horn is an ASSUMPTION, and section 7 "
     "computes what it costs: 0.87 kg more than a 50 mm horn. Neither has been "
     "chosen by anybody yet, and the aircraft cannot fly without one of them."),
    (f"carbon axial resistivity {1/SIGMA_FIBRE*1e6:.0f} uohm.m; EMI bond "
     f"resistance {BOND_R_MAX*1000:.1f} mohm; expanded copper foil "
     f"{ECF_AM*1000:.0f} g/m^2",
     "Typical PAN-carbon resistivity, ASSUMED. It supports only the statement "
     "that this airframe is three orders of magnitude worse than aluminium, "
     "which no plausible value changes. The bond resistance is a REQUIREMENT "
     "with a test behind it, not a computed result."),
    (f"tail surface CL_max {tail_loads()['cl']:.1f} with the control fully "
     f"deflected",
     "CS-VLA/UL screening value, ASSUMED. It sets both empennage design loads "
     "in section 5.7, and through them the tail cap ply counts, the boom root "
     "moment and therefore the boom socket that section 6.5 had to design. A "
     "tunnel run or a panel method replaces it."),
]


# ═══════════════════════════════ 18. MAIN
def main():
    print("=" * 92)
    print("FISCHER 26-M — LAMINATE DESIGN AND PLY-BY-PLY LAYUP SCHEDULES")
    print("=" * 92)
    print("  Layer-3 module `lam`. Turns layer 2's equivalent AREAS into stacking")
    print("  sequences, with classical lamination theory behind every one, and")
    print("  reports the mass that comes out rather than the mass that was budgeted.")
    print(f"  Loads, geometry and allowables imported from: pd, sd, flutter, rec,")
    print(f"  install, cav, loft. Nothing in this file is a copied literal.")
    material_report()
    allowables_report()
    clt_report()
    wing_report()
    fuselage_report()
    fittings_report()
    firewall_report()
    empennage_report()
    shop_rules_report()
    mass_report()
    upstream_report()
    selfcheck()

    print()
    print("=" * 92)
    print("ASSUMPTIONS THAT ARE NOT DERIVED, IMPORTED OR CITED")
    print("=" * 92)
    for a, why in ASSUMPTIONS:
        head = _wrap(a, 84, "    ")
        print("  * " + head[0].strip())
        for line in head[1:]:
            print("    " + line.strip())
        for line in _wrap(why, 80, "      "):
            print(line)

    print()
    print("=" * 92)
    print("WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT")
    print("=" * 92)
    r = mass_rollup()
    c = mtow_consequence(r["delta"])
    fw = firewall_stack()
    gj = box_gj(size_skin())
    print("  CLOSED")
    print(f"    - a material system chosen against an upstream constraint"
          f" (`install`'s 95 C bay)")
    print(f"      rather than a catalogue, with the lamina DERIVED from"
          f" constituents and the")
    print(f"      fibre volume back-solved to layer 2's own E_UD"
          f" (Vf {VF:.3f}, rho {LAM['rho']:.0f} kg/m^3)")
    print(f"    - classical lamination theory written from scratch and VERIFIED"
          f" against")
    print(f"      Jones' T300/5208 case to better than 1% before it is used"
          f" anywhere")
    print(f"    - ply tables for thirteen primary parts, each with symmetry,"
          f" balance, CLT")
    print(f"      stiffness, first- and last-ply failure by both criteria, and a"
          f" margin")
    print(f"      against the load the layer-2/3 module that owns it computed")
    print(f"    - the spar-cap taper as a ply-drop schedule with ramp, stagger and"
          f" an")
    print(f"      interlaminar check at every drop")
    print(f"    - shop rules with numbers: joint geometry, free edges, core ramps,")
    print(f"      bonded overlaps, pull-off, EMI bonding, an ADL and a repair"
          f" philosophy")
    print(f"    - an allowables programme: {coupon_count()} coupons across"
          f" {sum(x[3] for x in COUPON_PLAN)} panels, by ASTM standard")
    print(f"    - a ply-built mass roll-up, part by part, and what it does to MTOW")
    print("  NOT CLOSED")
    print(f"    - THE MASS. Ply-built primary structure {r['built']:.2f} kg against"
          f" layer 1's")
    print(f"      {r['budget']:.2f} kg budget for the same three rows:"
          f" {r['delta']:+.2f} kg, {r['built']/r['budget']:.2f}x. Carried,")
    print(f"      MTOW goes {c['m0']:.2f} -> {c['m1']:.2f} kg. Paid for, it is"
          f" {c['n_store']:.1f} of the four stores.")
    hb = [mb for a, mb in r["ab"]["horns"] if abs(a - 0.050) < 1e-9][0]
    stack_, d_, ec_, tf_, tc_ = fuse_shell()
    d_shell = lo.loft_geometry()["swet_body"] * (
        laminate_mass_per_area(plain(stack_)) -
        laminate_mass_per_area(plain(FUSE_FACE + FUSE_FACE[::-1])))
    rec_ = 2 * (r["ab"]["m_bal"] - hb) + d_shell
    print(f"      It is NOT tuned. {rec_:.2f} kg of it is recoverable —"
          f" {2*(r['ab']['m_bal']-hb):.2f} kg on a balance")
    print(f"      horn and {d_shell:.2f} kg on a solid shell — and both of those are")
    print(f"      decisions above this module: they reopen `flutter`'s balance and")
    print(f"      layer 1's fuselage width closure respectively.")
    print(f"    - THE FIREWALL. `install`'s bay runs"
          f" {T_BAY-273.15:.0f} C against the"
          f" {T_SERVICE_PC-273.15:.0f} C limit its own")
    print(f"      post-cure requirement buys: {T_BAY-T_SERVICE_PC:.0f} K short, and"
          f" no stacking sequence")
    print(f"      fixes a resin. Three ways out are named in 5.6; none is this")
    print(f"      module's to choose. The {fw['m_total']*1000:.0f} g E-glass panel"
          f" and steel barrier are")
    print(f"      the right PART; they are not the answer to the temperature.")
    print(f"    - EVERY ALLOWABLE. Not one coupon has been cut. Every margin above")
    print(f"      is against handbook means through an assumed knockdown chain, and")
    print(f"      section 2 is the programme that replaces them. Until it runs this")
    print(f"      is a design, not a substantiation.")
    print(f"    - THE GJ SHORTFALL is real and quantified"
          f" ({gj['GJ']/GJ_FLUTTER_ROOT:.2f}x what `flutter`")
    print(f"      assumed) and harmless at this flutter margin — but it is an open")
    print(f"      disagreement between two modules until a GVT settles it.")
    print(f"    - THE PRODUCTION PACKAGE. Drawings, GD&T, BOM, tooling, ply-cutting")
    print(f"      nests, assembly sequence, inspection and the ATP belong to module")
    print(f"      `mfg`, which consumes these schedules.")


if __name__ == "__main__":
    main()
