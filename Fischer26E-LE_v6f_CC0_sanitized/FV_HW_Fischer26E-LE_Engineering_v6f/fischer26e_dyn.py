#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — INERTIA, FLIGHT DYNAMICS, HANDLING AND ACTUATION, LAYER 3 (`dyn`)
===============================================================================

The mass moments of inertia, the longitudinal and lateral-directional
stability derivatives and modes, the handling-qualities assessment against a
named standard, what the belly gimbal needs from the airframe in turbulence,
and the control-surface hinge moments, servos, actuation mass and actuation
power for the 26E ISR mapper. Imports layer 1 (`fischer26e_pd.py`) and
layer 2 (`fischer26e_sd.py`) and never redefines a number that exists there.
Wave-1 module: it imports NO sibling layer-3 module; where it needs a number
another layer-3 module owns it carries a placeholder marked ASSUMED.

WHAT THIS IS
------------
A rigid-body flight-dynamics layer. It rolls the layer-1 weight statement up
into I_xx, I_yy, I_zz and I_xz about the CG for every payload fit in the
what-is-fitted CG envelope, with a stated spanwise, lengthwise and cellwise
distribution for the items that are not points. It builds the dimensionless
derivatives from the same handbook lift slopes, downwash and tail volume
layers 1-2 use — so its C_m_alpha IS layer 2's static margin, by construction
— adds the rate, acceleration and lateral derivatives by named handbook
methods and, where the handbook is a guess, by a strip or potential-flow
integral written here, assembles the dimensional 4x4 state matrices, extracts
the modes by a characteristic-polynomial eigenvalue solve, and grades them
against MIL-F-8785C Level 1/2/3 bands for a Class I aircraft. It drives the
same matrices with a Dryden turbulence spectrum to get the RMS pitch and roll
RATES the gimbal has to reject, turns those into a required stabilisation
bandwidth and a residual line-of-sight jitter and ground smear, and finds
what a 2-axis pan/tilt turret cannot reject at nadir. It computes the hinge
moments by thin-airfoil theory, sizes a servo per surface from a stated class
table, and publishes the actuation mass against layer 1's row and the
actuation power for `sys`.

WHAT THIS IS NOT
----------------
Not a 6-DOF simulation, not a flight-test-validated model, not a lattice
solution. Every derivative is a handbook or strip-theory estimate whose band
is stated, and the pod's crossflow, the twin fins' end-plating by the tail
plane, the booms' contribution and the mast gimbals' side force are exactly
the terms a lattice or a wind-tunnel entry would move. The servo table is a
class table, not a catalogue: no servo has been bench-tested at -40 C. Where a
test is the only honest answer — a swing test for the inertias, a tunnel or a
flight identification for C_n_beta and C_l_beta, a gimbal on a rate table —
this file states a REQUIREMENT `R-DYN-<n>` with an acceptance number.

METHOD AND SOURCES
------------------
Inertias by direct summation over the weight statement with parallel-axis
terms and closed-form own-inertias for the distributed items (thin shell, rod,
plate, block, sphere). Derivatives: Nelson, *Flight Stability and Automatic
Control*, 2nd ed., ch. 3 (tail rate and acceleration terms, table 3.3 forms);
Etkin & Reid, *Dynamics of Flight*, 3rd ed., ch. 3-4 (state matrices, the I_xz
primed derivatives); Roskam, *Airplane Design Part VI* and USAF DATCOM
sections 5.1-5.3 (wing dihedral effect, wing-position effect, body terms —
the wing-position term is ALSO computed here as a potential-flow crossflow
integral and the two are compared); Munk's slender-body moment for the pod in
sideslip (Munk, NACA TR 184, 1924) with the same k2-k1 layer 1 uses in pitch.
Roll damping and the aileron and rudder derivatives are layer 2's, imported.
Hinge moments by thin-airfoil theory for a plain flap (Glauert, *The Elements
of Aerofoil and Airscrew Theory*, 1926, ch. 8; Abbott & von Doenhoff ch. 8 for
the viscous band). Handling bands: MIL-F-8785C (5 Nov 1980), tables IV-VIII,
Class I, flight phase categories B (cruise) and C (launch/terminal); the 26E is
unmanned and the bands are used as an airframe-quality proxy, which is said
where it matters. Turbulence: the MIL-F-8785C Dryden form (§3.7.2), medium/
high-altitude isotropic case, L = 533 m (1750 ft), with a stated intensity.
Eigenvalues by Faddeev-LeVerrier for the characteristic polynomial and a
Durand-Kerner solve polished by Newton, all in cmath. Anything assumed rather
than derived or cited is marked ASSUMED in the output and listed at the end.

RE-BASELINE 2 (2026-09-28)
--------------------------
Layer 1 now carries this file's v1 servo build-up (pd.SERVO_MASS) and its
distributed tail-row centroid (pd.TAIL_ROW_ARM_FRAC) as CITED snapshots, and
has moved the wing to pd.X_LE_ROOT with the pack hard against the turret well.
Every number below is re-derived on that statement — it is the plant `fcs`
flies — and the section `RE-BASELINE 2 CONVERGENCE` compares this file's
figures with the snapshots layer 1 holds. v1 cross-audit A-39 (the h-tail sits
in the pusher's slipstream) is priced in section 4 as a power-on band on
eta_t; the modes themselves stay on layer 1's power-off pd.ETA_TAIL.
"""
import math
import cmath
import fischer26e_pd as pd
import fischer26e_sd as sd

# `isr` owns the sensor (pixel pitch, the focal length of the adopted N6 turret,
# the ID GSD claim). It imports only pd and sd, so the import cannot cycle; it is
# GUARDED because a sibling may be mid-edit, and every number it would supply
# has a labelled placeholder below. The report says which source was used.
try:
    import fischer26e_isr as isr
except Exception:                      # a sibling mid-edit must not break dyn
    isr = None

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
RHO_SL = pd.RHO_SL
S_REF = pd.S_REF
B_SPAN = pd.B_SPAN
MAC = pd.MAC
AR = pd.AR
TAPER = pd.TAPER
CLMAX = pd.CLMAX_3D
V_CRUISE = sd.V_CRUISE                 # EAS, the V_C layer 2 builds the envelope on
V_CRUISE_TAS = pd.V_CRUISE_DESIGN      # TAS at the design altitude
V_D = sd.V_D
V_CMAX = sd.V_CMAX
V_S1 = sd.V_S1
CG_FWD = sd.CG_FWD
CG_AFT = sd.CG_AFT
CG_CASES = sd.CG_CASES
N_LIMIT_POS = sd.N_LIMIT_POS
SF_ULT = sd.SF_ULT
RHO_CR, T_CR, MU_CR = pd.RHO_CR, pd.T_CR, pd.MU_CR
ETA_TAIL = pd.ETA_TAIL
DEG = math.pi / 180.0                  # rad per degree — unit conversion
RPM_RAD = 2 * math.pi / 60             # rad/s per rpm — unit conversion

# ───────────────────────────────────────────────── small linear algebra (stdlib)


def mat_vec(A, x):
    return [sum(A[i][j] * x[j] for j in range(len(x))) for i in range(len(A))]


def mat_mul(A, Bm):
    n, m, p = len(A), len(Bm), len(Bm[0])
    return [[sum(A[i][k] * Bm[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def trace(A):
    return sum(A[i][i] for i in range(len(A)))


def char_poly(A):
    """Faddeev-LeVerrier: coefficients [1, c1, ..., cn] of det(lambda I - A)."""
    n = len(A)
    M = [[0.0] * n for _ in range(n)]
    coeffs = [1.0]
    I = identity(n)
    for k in range(1, n + 1):
        # M_k = A M_{k-1} + c_{k-1} I
        AM = mat_mul(A, M)
        M = [[AM[i][j] + (coeffs[-1] if i == j else 0.0) for j in range(n)] for i in range(n)]
        c = -trace(mat_mul(A, M)) / k
        coeffs.append(c)
    return coeffs


def poly_eval(coeffs, z):
    r = 0j
    for c in coeffs:
        r = r * z + c
    return r


def poly_roots(coeffs, iters=400):
    """Durand-Kerner (Weierstrass) with deterministic starts, then a Newton
    polish on each root. coeffs are monic-leading, highest power first."""
    n = len(coeffs) - 1
    lead = coeffs[0]
    c = [x / lead for x in coeffs]
    # a radius from the Cauchy bound keeps the starts inside the root disc
    R = 1.0 + max(abs(x) for x in c[1:])
    roots = [R * (0.4 + 0.9j) ** k for k in range(n)]
    for _ in range(iters):
        new = []
        for i in range(n):
            denom = 1 + 0j
            for j in range(n):
                if j != i:
                    denom *= (roots[i] - roots[j])
            if abs(denom) < 1e-300:
                denom = 1e-300
            new.append(roots[i] - poly_eval(c, roots[i]) / denom)
        roots = new
    dc = [c[k] * (n - k) for k in range(n)]      # derivative coefficients
    out = []
    for r in roots:
        z = r
        for _ in range(30):
            f = poly_eval(c, z)
            df = poly_eval(dc, z)
            if abs(df) < 1e-300:
                break
            step = f / df
            z -= step
            if abs(step) < 1e-15:
                break
        out.append(z)
    return sorted(out, key=lambda z: (round(z.real, 9), round(z.imag, 9)))


def eigenvalues(A):
    return poly_roots(char_poly(A))


def solve_complex(A, b):
    """Gauss elimination with partial pivoting on a complex n x n system."""
    n = len(A)
    M = [[complex(A[i][j]) for j in range(n)] + [complex(b[i])] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        p = M[col][col]
        for r in range(col + 1, n):
            f = M[r][col] / p
            for cc in range(col, n + 1):
                M[r][cc] -= f * M[col][cc]
    x = [0j] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n] - sum(M[r][cc] * x[cc] for cc in range(r + 1, n))
        x[r] = s / M[r][r]
    return x


def det_complex(A, lam):
    """det(A - lam I) by elimination, for the eigenvalue residual check."""
    n = len(A)
    M = [[complex(A[i][j]) - (lam if i == j else 0) for j in range(n)] for i in range(n)]
    d = 1 + 0j
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-300:
            return 0j
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            d = -d
        d *= M[col][col]
        for r in range(col + 1, n):
            f = M[r][col] / M[col][col]
            for cc in range(col, n):
                M[r][cc] -= f * M[col][cc]
    return d


# ══════════════════════════════════════════════════════ 1. INERTIA ROLL-UP
# Layer 1's weight statement gives x (aft of the nose) and z (up from the pod
# centreline). Nothing there has a y: the aircraft is symmetric and every row
# sits on the centreline EXCEPT the paired items, whose y is stated here:
#   mast gimbals   +/- pd.Y_MAST_GIMBAL (layer 1's own station, not invented)
#   aileron servos +/- mid-aileron span      (this file, ASSUMED layout)
#   rudder servos  +/- boom spacing / 2      (this file, ASSUMED layout)
#   booms, fins    +/- boom spacing / 2      (layer 1: fins at the tail tips)
# Distributed items and the distribution adopted:
#   wing      running mass proportional to local chord (skins and ribs scale
#             with chord; the spar scales with moment and is 25% of the wing
#             per layer 2 — chord-proportional is ASSUMED); uniform chordwise
#             over the local chord; dihedral raises the tips
#   booms     two uniform rods at +/- boom spacing/2, layer 2's tube mass each
#   h-tail    a uniform plate between the booms at Z_TAIL
#   fins      two uniform plates centred vertically on Z_TAIL (ASSUMED: the
#             classic twin-boom H-tail with the plane at mid-fin height)
#   pod       a thin cylindrical shell of layer 1's equivalent diameter
#   pack      a uniform block of the two-layer cell arrangement layer 1 closes
#   harness   a uniform rod along the pod
#   gimbal    a solid sphere; Starlink a flat plate
# Everything else is a point mass at layer 1's station.
WING_MASS_PER_CHORD = True     # the distribution rule named above (a flag, not a number)
AIL_SERVO_Y = (1.0 - 0.5 * pd.FRAC_AILERON_B) * B_SPAN / 2     # mid-aileron span
RUD_SERVO_Y = pd.BOOM_SPACING / 2
N_SERVOS_L1 = 5                # layer 1: "5 servos + linkages" (2 ail, 1 elev, 2 rud)
Z_BOOM = pd.Z_WING             # booms run straight aft from the wing — ASSUMED
_BOOM = sd.boom_sizing(sd.tail_load_ult()[0] / 2)
BOOM_MASS_EACH = _BOOM["mass"]
BOOM_L = _BOOM["L"]
X_BOOM_AFT = pd.X_TAIL_QC + 0.05           # the tail post, layer 2's cantilever end
X_BOOM_FWD = X_BOOM_AFT - BOOM_L
_VOL = pd.volume_closure()
PACK_BLOCK = (_VOL["L2"], _VOL["W_in"], _VOL["H2"])   # m, the two-layer block (x, y, z)
N_SPAN = 200                   # spanwise strips for the wing integrals


def chord(y):
    return sd.chord_planform(abs(y))


def _wing_strips(m_wing):
    """[(dm, x, y, z, c)] over the whole span, mass proportional to chord."""
    half = B_SPAN / 2
    dy = B_SPAN / N_SPAN
    ys = [-half + dy * (i + 0.5) for i in range(N_SPAN)]
    tot = sum(chord(y) for y in ys)
    out = []
    for y in ys:
        c = chord(y)
        dm = m_wing * c / tot
        # the c/4 line is straight (SWEEP_C4 = 0) at X_QC_MAC; the strip's mass
        # centroid sits where layer 1 puts the wing row, 0.42 c behind the LE
        x = pd.X_QC_MAC - 0.25 * c + 0.42 * c
        z = pd.Z_WING + abs(y) * math.tan(pd.DIHEDRAL * DEG)
        out.append((dm, x, y, z, c))
    return out


def _rod_own(m, L):
    """Own inertia of a uniform rod of length L about its centre, transverse."""
    return m * L * L / 12


def _plate_own(m, a, b):
    """Own inertias of a flat rectangular plate a (x) by b (y): (I_xx, I_yy, I_zz)."""
    return m * b * b / 12, m * a * a / 12, m * (a * a + b * b) / 12


def _block_own(m, lx, ly, lz):
    return (m * (ly * ly + lz * lz) / 12, m * (lx * lx + lz * lz) / 12,
            m * (lx * lx + ly * ly) / 12)


def inertia_elements(**fit):
    """Expand layer 1's weight statement for a payload fit into inertia
    elements: (name, m, x, y, z, Ixx_own, Iyy_own, Izz_own, kind), with kind
    'point' or 'distributed'. Sums to exactly the same mass as pd.mass_items()."""
    rows = pd.mass_items(**fit)
    els = []
    for name, m, x, z, basis in rows:
        if name.startswith("wing structure"):
            for dm, xs, ys, zs, c in _wing_strips(m):
                # a strip: a plate c long (x) by dy wide (y), t/c thick (z)
                t = pd.TC_WING * c
                ixx = dm * t * t / 12
                iyy = dm * (c * c + t * t) / 12
                izz = dm * c * c / 12
                els.append(("wing strip", dm, xs, ys, zs, ixx, iyy, izz, "distributed"))
        elif name.startswith("tail booms"):
            m_booms = 2 * BOOM_MASS_EACH
            m_surf = m - m_booms
            if m_surf < 0:
                m_surf = 0.0
            # booms: rods along x
            for sgn in (-1, 1):
                els.append(("boom", BOOM_MASS_EACH, 0.5 * (X_BOOM_FWD + X_BOOM_AFT),
                            sgn * pd.BOOM_SPACING / 2, Z_BOOM, 0.0,
                            _rod_own(BOOM_MASS_EACH, BOOM_L), _rod_own(BOOM_MASS_EACH, BOOM_L),
                            "distributed"))
            # the surface mass split by area between the plane and the two fins
            a_tot = pd.S_HT + 2 * pd.S_VT
            m_ht = m_surf * pd.S_HT / a_tot
            m_vt = m_surf * pd.S_VT / a_tot
            ixx, iyy, izz = _plate_own(m_ht, pd.C_HT, pd.B_HT)
            els.append(("h-tail plate", m_ht, pd.X_TAIL_QC + 0.25 * pd.C_HT, 0.0, pd.Z_TAIL,
                        ixx, iyy, izz, "distributed"))
            for sgn in (-1, 1):
                # a vertical plate: C_VT along x, B_VT along z
                ixx_v = m_vt * pd.B_VT ** 2 / 12
                iyy_v = m_vt * (pd.C_VT ** 2 + pd.B_VT ** 2) / 12
                izz_v = m_vt * pd.C_VT ** 2 / 12
                els.append(("fin plate", m_vt, pd.X_TAIL_QC + 0.25 * pd.C_VT,
                            sgn * pd.BOOM_SPACING / 2, pd.Z_TAIL, ixx_v, iyy_v, izz_v,
                            "distributed"))
        elif name.startswith("fuselage pod"):
            R = pd.D_POD_EQ / 2
            els.append((name, m, x, 0.0, z, m * R * R,
                        m * (R * R / 2 + pd.L_POD ** 2 / 12),
                        m * (R * R / 2 + pd.L_POD ** 2 / 12), "distributed"))
        elif name.startswith("battery pack"):
            ixx, iyy, izz = _block_own(m, *PACK_BLOCK)
            els.append((name, m, x, 0.0, z, ixx, iyy, izz, "distributed"))
        elif name.startswith("harness"):
            els.append((name, m, x, 0.0, z, 0.0, _rod_own(m, pd.L_POD), _rod_own(m, pd.L_POD),
                        "distributed"))
        elif name.startswith("gimbal"):
            r = pd.GIMBAL_D / 2
            i_s = 0.4 * m * r * r
            els.append((name, m, x, 0.0, z, i_s, i_s, i_s, "distributed"))
        elif name.startswith("Starlink"):
            ixx, iyy, izz = _plate_own(m, pd.STARLINK_L, pd.STARLINK_W)
            els.append((name, m, x, 0.0, z, ixx, iyy, izz, "distributed"))
        elif name.startswith("mast gimbals"):
            for sgn in (-1, 1):
                els.append((name, m / 2, x, sgn * pd.Y_MAST_GIMBAL, z, 0.0, 0.0, 0.0, "point"))
        elif name.startswith("servos"):
            each = m / N_SERVOS_L1
            for sgn in (-1, 1):
                els.append(("aileron servo", each, pd.X_SERVO_WING, sgn * AIL_SERVO_Y,
                            pd.Z_WING, 0.0, 0.0, 0.0, "point"))
                els.append(("rudder servo", each, pd.X_HINGE_RUDD - 0.10, sgn * RUD_SERVO_Y,
                            Z_BOOM, 0.0, 0.0, 0.0, "point"))
            els.append(("elevator servo", each, pd.X_HINGE_ELEV - 0.10, 0.0, pd.Z_TAIL,
                        0.0, 0.0, 0.0, "point"))
        else:
            els.append((name, m, x, 0.0, z, 0.0, 0.0, 0.0, "point"))
    return els


def inertia_tensor(**fit):
    """I_xx, I_yy, I_zz, I_xz (kg m^2) about the CG in BODY axes (x forward,
    z down): the datum's x-aft/z-up flips both, so I_xz keeps its sign as
    sum m (x - x_cg)(z - z_cg) in the datum. Returns a dict with the
    breakdown into own-inertia, distributed parallel-axis and point-mass
    parallel-axis shares."""
    els = inertia_elements(**fit)
    m = sum(e[1] for e in els)
    xc = sum(e[1] * e[2] for e in els) / m
    yc = sum(e[1] * e[3] for e in els) / m
    zc = sum(e[1] * e[4] for e in els) / m
    tot = dict(Ixx=0.0, Iyy=0.0, Izz=0.0, Ixz=0.0, Ixy=0.0, Iyz=0.0)
    share = {k: dict(own=0.0, dist=0.0, point=0.0) for k in ("Ixx", "Iyy", "Izz")}
    for name, dm, x, y, z, ixx, iyy, izz, kind in els:
        dx, dy, dz = x - xc, y - yc, z - zc
        pa_xx = dm * (dy * dy + dz * dz)
        pa_yy = dm * (dx * dx + dz * dz)
        pa_zz = dm * (dx * dx + dy * dy)
        tot["Ixx"] += ixx + pa_xx
        tot["Iyy"] += iyy + pa_yy
        tot["Izz"] += izz + pa_zz
        tot["Ixz"] += dm * dx * dz
        tot["Ixy"] += dm * dx * dy
        tot["Iyz"] += dm * dy * dz
        for k, own, pa in (("Ixx", ixx, pa_xx), ("Iyy", iyy, pa_yy), ("Izz", izz, pa_zz)):
            share[k]["own"] += own
            share[k][kind if kind == "point" else "dist"] += pa
    m_l1, x_l1, z_l1 = pd.statement(pd.mass_items(**fit))
    tot.update(m=m, x_cg=xc, y_cg=yc, z_cg=zc, cg_frac=pd.cg_frac(xc), share=share,
               n_elements=len(els), x_cg_l1=x_l1, z_cg_l1=z_l1, cg_frac_l1=pd.cg_frac(x_l1),
               cg_shift_mac=pd.cg_frac(xc) - pd.cg_frac(x_l1))
    return tot


INERTIA_FULL = inertia_tensor()
I_XX = INERTIA_FULL["Ixx"]
I_YY = INERTIA_FULL["Iyy"]
I_ZZ = INERTIA_FULL["Izz"]
I_XZ = INERTIA_FULL["Ixz"]

# The six fits layer 1 defines, in the same order as pd.cg_cases()
FIT_KW = [
    ("full set: cooled gimbal, Starlink, masts, dome", dict()),
    ("salvage EO gimbal, Starlink, masts, dome", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS)),
    ("full set, masts removed (workshop swap)", dict(masts=False)),
    ("salvage gimbal, masts removed", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, masts=False)),
    ("full set, no Starlink (LOS-only sortie)", dict(starlink=False)),
    ("salvage gimbal, no Starlink, masts removed",
     dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, starlink=False, masts=False)),
]
INERTIA_BY_FIT = [(name, inertia_tensor(**kw)) for name, kw in FIT_KW]


def radius_of_gyration(I, m=None):
    m = MTOW if m is None else m
    return math.sqrt(I / m)


def inertia_report():
    print("=" * 78)
    print("FISCHER 26E — LAYER 3 `dyn`: INERTIA, FLIGHT DYNAMICS, HANDLING, ACTUATION")
    print("=" * 78)
    print()
    print("1. INERTIA ROLL-UP  (body axes, x forward, z down, about the CG of each fit)")
    print(f"  from pd.mass_items(): {INERTIA_FULL['n_elements']} elements ({N_SPAN} wing strips, "
          f"2 booms, 3 tail plates, pod shell, pack block, harness rod, sphere, plate, points)")
    print(f"  pack block {PACK_BLOCK[0]*1000:.0f} x {PACK_BLOCK[1]*1000:.0f} x {PACK_BLOCK[2]*1000:.0f} mm "
          f"(layer 1's two-layer closure); booms {BOOM_MASS_EACH:.3f} kg each, {BOOM_L:.2f} m (layer 2)")
    print(f"  paired items given a y here: mast gimbals +/-{pd.Y_MAST_GIMBAL:.3f} m (layer 1's station), "
          f"aileron servos +/-{AIL_SERVO_Y:.3f} m, rudder servos +/-{RUD_SERVO_Y:.3f} m (ASSUMED)")
    print()
    print(f"  {'fit':46s}{'kg':>7s}{'CG L1':>8s}{'CG elem':>8s}{'I_xx':>8s}{'I_yy':>8s}{'I_zz':>8s}{'I_xz':>8s}  kg m^2")
    for name, t in INERTIA_BY_FIT:
        print(f"  {name[:45]:46s}{t['m']:7.2f}{t['cg_frac_l1']:8.2%}{t['cg_frac']:8.2%}{t['Ixx']:8.3f}{t['Iyy']:8.3f}"
              f"{t['Izz']:8.3f}{t['Ixz']:8.3f}")
    print(f"  CG L1 = layer 1's row CG (the envelope every derivative below is evaluated at); CG elem = the")
    print(f"  CG of the distributed elements, {INERTIA_FULL['cg_shift_mac']:+.2%} MAC from it on the full fit — see UPSTREAM FINDING")
    t = INERTIA_FULL
    print()
    print(f"  full fit: radii of gyration  k_x {radius_of_gyration(t['Ixx']):.3f} m ({radius_of_gyration(t['Ixx'])/B_SPAN:.3f} b)"
          f"   k_y {radius_of_gyration(t['Iyy']):.3f} m ({radius_of_gyration(t['Iyy'])/pd.L_POD:.2f} L_pod)"
          f"   k_z {radius_of_gyration(t['Izz']):.3f} m")
    print(f"  I_xx + I_yy - I_zz = {t['Ixx'] + t['Iyy'] - t['Izz']:+.3f} kg m^2 (must be >= 0: it is "
          f"{'MET' if t['Ixx'] + t['Iyy'] - t['Izz'] >= 0 else 'VIOLATED'})")
    print(f"  I_xy {t['Ixy']:+.2e}, I_yz {t['Iyz']:+.2e} (symmetry, must be ~0)")
    print(f"  I_xz {t['Ixz']:+.3f} kg m^2 = {t['Ixz']/math.sqrt(t['Ixx']*t['Izz']):+.3f} of sqrt(I_xx I_zz): "
          f"the pack sits {abs(pd.Z_PACK - t['z_cg'])*1000:.0f} mm below and {abs(pd.X_PACK_C - t['x_cg'])*1000:.0f} mm ahead of the CG, "
          f"the tail {abs(pd.Z_TAIL - t['z_cg'])*1000:.0f} mm above and {pd.X_TAIL_QC - t['x_cg']:.2f} m aft")
    print()
    print("  WHERE EACH INERTIA COMES FROM (full fit): own-inertia of the distributed items,")
    print("  parallel-axis terms of distributed items at layer-1 stations, and parallel-axis")
    print("  terms of POINT masses at layer-1 stations that are a placement guess")
    for k in ("Ixx", "Iyy", "Izz"):
        s = t["share"][k]
        tot = s["own"] + s["dist"] + s["point"]
        print(f"    {k}: own {s['own']/tot:6.1%}   distributed-at-station {s['dist']/tot:6.1%}   "
              f"point-mass placement {s['point']/tot:6.1%}")
    # the biggest single contributors to I_yy and I_xx
    els = inertia_elements()
    xc, zc, yc = t["x_cg"], t["z_cg"], t["y_cg"]
    contrib = {}
    for name, dm, x, y, z, ixx, iyy, izz, kind in els:
        key = "wing (all strips)" if name == "wing strip" else name
        c = contrib.setdefault(key, [0.0, 0.0, 0.0])
        c[0] += ixx + dm * ((y - yc) ** 2 + (z - zc) ** 2)
        c[1] += iyy + dm * ((x - xc) ** 2 + (z - zc) ** 2)
        c[2] += izz + dm * ((x - xc) ** 2 + (y - yc) ** 2)
    print()
    print(f"  {'item':44s}{'I_xx':>8s}{'I_yy':>8s}{'I_zz':>8s}   share of I_yy")
    for key, (a, b, c) in sorted(contrib.items(), key=lambda kv: -kv[1][1])[:8]:
        print(f"    {key[:42]:44s}{a:8.3f}{b:8.3f}{c:8.3f}   {b/t['Iyy']:6.1%}")
    print(f"  R-DYN-1: the inertias shall be measured by a bifilar/compound-pendulum swing test on")
    print(f"  the built airframe in the full fit; acceptance: I_yy and I_zz within 10% and I_xx within")
    print(f"  15% of the values above, else the derivatives in section 2 are re-run on the measured set.")
    return t


# ═══════════════════════════════════ 2. STABILITY DERIVATIVES AND THE MODES
# All lift slopes, downwash and tail volume are layer 1's handbook values,
# imported, so this file's C_m_alpha is layer 2's static margin by construction.
K_WB_CMQ = 1.10        # wing+body add ~10% to the tail's C_m_q — Nelson §3.4,
#                        ASSUMED
K2K1_MUNK = 0.90       # the same Munk apparent-mass factor layer 1 uses in
#                        pitch (pd.neutral_point k2k1), restated for yaw
POD_VOL_FILL = 0.65    # pod volume / (pi/4 D^2 L) for a tapered body — ASSUMED
TAU_E = 0.55           # elevator effectiveness, the value sd.trim() uses
#                        internally (a 35% chord flap) — restated because sd
#                        does not export it
TAU_R = 0.50           # rudder effectiveness, the value sd.yaw_authority()
#                        uses internally — same reason
K_ADVERSE_YAW = -0.20  # C_n_da = K C_L C_l_da for outboard ailerons on an
#                        AR 10, taper 0.55 wing — Roskam VI fig. 10.48 band
#                        -0.15..-0.25, ASSUMED
SIDEWASH_FIN = 1.0     # (1 + d sigma/d beta) at fins on boom ends BOOM_SPACING/2
#                        outboard of a D_POD_EQ pod: the DATCOM body-sidewash
#                        term is for a fin ON the body; taken as 1.0 — ASSUMED
ENDPLATE_FIN = 1.35    # effective-AR gain of a fin end-plated by the tail
#                        plane at mid-height — DATCOM fig. 5.3.1.1-22 band
#                        1.2..1.6; used only for the BAND, the baseline is
#                        layer 2's plain-AR fin slope — ASSUMED
CX_U_POWER = -3.0      # C_X_u = -3 C_D: a fixed-pitch prop at constant
#                        electrical power (T ~ 1/V) adds -C_T = -C_D to the
#                        -2 C_D of the drag term — the constant-power model,
#                        ASSUMED (constant-thrust would be -2 C_D)
CLMAX_TAIL = 1.0       # the tail surfaces' 2-D cl_max (10% thick, symmetric,
#                        low Re) — ASSUMED, caps the hinge-moment alpha term
ALPHA_0L_WING = -3.5   # deg, SD7062 zero-lift line — the value sd.trim() and
#                        pd.selfcheck() use inline (UIUC)


def fin_lift_slope(endplate=1.0):
    """The Helmbold-form slope layer 1 uses for the wing and tail, on the fin's
    aspect ratio (optionally end-plated). sd.yaw_authority() computes the
    same expression inline at endplate 1.0."""
    A = pd.AR_VT * endplate
    return pd.A0_2D * A / (A + 2 * (A + 4) / (A + 2))


def _span_moment_integral():
    """I2 = int y^2 c dy / (S b^2) over the whole span — the strip-theory
    factor behind C_l_r, C_n_r and C_n_p on this planform."""
    half = B_SPAN / 2
    dy = B_SPAN / N_SPAN
    return sum(chord(-half + dy * (i + 0.5)) * (-half + dy * (i + 0.5)) ** 2 * dy
               for i in range(N_SPAN)) / (S_REF * B_SPAN ** 2)


I2_PLANFORM = _span_moment_integral()


def clbeta_wing_position_potential():
    """The high-wing dihedral effect COMPUTED: 2-D potential crossflow round a
    cylinder of the pod's radius R gives, at the wing's height z_w above the
    centreline and spanwise station y, an upwash on the windward wing of
    w/V = 2 beta R^2 z_w y / (y^2 + z_w^2)^2 (from dw/dzeta of U(zeta + R^2/
    zeta)). Integrated with the 3-D lift slope as the strip slope outboard of
    the body: C_l_beta = -(a_w/(S b)) * 2 * int_R^{b/2} c(y) (w/V/beta) y dy."""
    R = pd.D_POD_EQ / 2
    z_w = pd.Z_WING
    a_w = pd.wing_lift_slope()
    n = 2000
    y0, y1 = R, B_SPAN / 2
    dy = (y1 - y0) / n
    acc = 0.0
    for i in range(n):
        y = y0 + dy * (i + 0.5)
        upwash = 2 * R * R * z_w * y / (y * y + z_w * z_w) ** 2
        acc += chord(y) * upwash * y * dy
    return -(a_w / (S_REF * B_SPAN)) * 2 * acc


def clbeta_wing_position_datcom():
    """DATCOM 5.2.2.1 / Roskam VI eq. 10.35 closed form, per rad, with z_w
    positive BELOW the centreline (so a high wing is negative):
    dC_l_beta = 1.2 sqrt(A) (z_w/b) (2 d/b)."""
    z_w = -pd.Z_WING
    return 1.2 * math.sqrt(AR) * (z_w / B_SPAN) * (2 * pd.D_POD_EQ / B_SPAN)


CLB_WING_POS_POTENTIAL = clbeta_wing_position_potential()
CLB_WING_POS_DATCOM = clbeta_wing_position_datcom()


def clbeta_dihedral():
    """Strip theory on the tapered planform: C_l_beta = -a_w Gamma (1+2 lambda)
    / (6 (1+lambda)), Gamma in rad — the closed form of -(a_w Gamma)(2/(S b))
    int c y dy."""
    a_w = pd.wing_lift_slope()
    return -a_w * pd.DIHEDRAL * DEG * (1 + 2 * TAPER) / (6 * (1 + TAPER))


CLB_DIHEDRAL = clbeta_dihedral()


def flight_point(V, rho, m=None, cg=None):
    """The trim state the derivatives are evaluated at: (q, C_L, C_D, C_D0, k)."""
    m = MTOW if m is None else m
    mu = pd.isa(pd.density_altitude(0.0, 0.0))[2] if rho == RHO_SL else MU_CR
    CD0, k, e, _ = pd.drag_polar(V, rho, mu)
    q = 0.5 * rho * V * V
    CL = m * G0 / (q * S_REF)
    CD = CD0 + k * CL * CL
    return q, CL, CD, CD0, k


def long_derivs(V, rho, cg=None, m=None, eta_t=None):
    """Longitudinal dimensionless derivatives at (V TAS, rho, cg fraction).
    eta_t defaults to layer 1's power-off ETA_TAIL; section 4 passes the
    power-on band (A-39). C_m_alpha is then re-derived with the neutral point
    moved by the tail term's change, so it is still a_w (cg - x_np)."""
    m = MTOW if m is None else m
    cg = INERTIA_FULL["cg_frac_l1"] if cg is None else cg
    eta = ETA_TAIL if eta_t is None else eta_t
    q, CL, CD, CD0, k = flight_point(V, rho, m)
    a_w, a_t = pd.wing_lift_slope(), pd.tail_lift_slope()
    deps = pd.deps_da_handbook()
    x_np = pd.neutral_point()[0] + (eta - ETA_TAIL) * pd.VH_EFF * (a_t / a_w) * (1 - deps)
    st = pd.S_HT / S_REF
    x_cg = pd.X_MAC_LE + cg * MAC
    l_t = pd.X_TAIL_QC - x_cg                  # CG to tail quarter-chord
    Vh = st * l_t / MAC
    d = {}
    d["CL"], d["CD"], d["CD0"], d["k"], d["q"] = CL, CD, CD0, k, q
    d["eta_t"] = eta
    d["CL_a"] = a_w + eta * st * a_t * (1 - deps)
    d["Cm_a"] = a_w * (cg - x_np)              # == -a_w x SM, layer 2's margin
    d["CD_a"] = 2 * k * CL * d["CL_a"]
    d["CL_q"] = 2 * eta * a_t * Vh
    d["Cm_q"] = -2 * eta * a_t * Vh * (l_t / MAC) * K_WB_CMQ
    d["CL_ad"] = 2 * eta * a_t * Vh * deps
    d["Cm_ad"] = -2 * eta * a_t * Vh * (l_t / MAC) * deps
    d["CX_u"] = CX_U_POWER * CD
    d["CZ_u"] = -2 * CL
    d["Cm_u"] = 0.0
    d["Cm_de"] = -eta * a_t * Vh * TAU_E
    d["CL_de"] = eta * st * a_t * TAU_E
    d["l_t"], d["Vh_cg"], d["x_np"], d["cg"], d["m"], d["V"], d["rho"] = l_t, Vh, x_np, cg, m, V, rho
    d["n_alpha"] = q * S_REF * d["CL_a"] / (m * G0)     # g per rad
    return d


def lat_derivs(V, rho, cg=None, m=None, z_cg=None, endplate=1.0):
    """Lateral-directional dimensionless derivatives at (V, rho, cg)."""
    m = MTOW if m is None else m
    cg = INERTIA_FULL["cg_frac_l1"] if cg is None else cg
    z_cg = INERTIA_FULL["z_cg_l1"] if z_cg is None else z_cg
    q, CL, CD, CD0, k = flight_point(V, rho, m)
    a_w, a_t = pd.wing_lift_slope(), pd.tail_lift_slope()
    a_v = fin_lift_slope(endplate)
    x_cg = pd.X_MAC_LE + cg * MAC
    l_v = pd.X_TAIL_QC - x_cg                   # fin ac (its c/4) to CG
    z_v = pd.Z_TAIL - z_cg                      # fin mid-height above CG (datum z up)
    S_v = 2 * pd.S_VT
    d = dict(CL=CL, CD=CD, q=q, a_v=a_v, l_v=l_v, z_v=z_v, m=m, V=V, rho=rho)
    # fins
    Cyb_v = -a_v * ETA_TAIL * (S_v / S_REF) * SIDEWASH_FIN
    Cnb_v = -Cyb_v * l_v / B_SPAN
    Clb_v = Cyb_v * z_v / B_SPAN
    # pod + booms: Munk destabilising moment, body side force on the cross-section
    vol_pod = POD_VOL_FILL * math.pi / 4 * pd.D_POD_EQ ** 2 * pd.L_POD
    vol_booms = 2 * math.pi / 4 * pd.BOOM_D ** 2 * BOOM_L
    Cnb_body = -2 * K2K1_MUNK * (vol_pod + vol_booms) / (S_REF * B_SPAN)
    Cyb_body = -2 * (math.pi / 4 * pd.D_POD_EQ ** 2) / S_REF
    # wing: dihedral (strip), wing position (potential flow), unswept CL^2 term
    Clb_w = CLB_DIHEDRAL + CLB_WING_POS_POTENTIAL
    Cnb_w = CL * CL / (4 * math.pi * AR)
    Cyb_w = -0.0001 * abs(pd.DIHEDRAL) * 57.3   # Roskam VI eq. 10.29, per rad
    d["Cy_b"] = Cyb_v + Cyb_body + Cyb_w
    d["Cl_b"] = Clb_w + Clb_v
    d["Cn_b"] = Cnb_v + Cnb_body + Cnb_w
    d["parts"] = dict(Cyb_v=Cyb_v, Cnb_v=Cnb_v, Clb_v=Clb_v, Cnb_body=Cnb_body,
                      Cyb_body=Cyb_body, Clb_dihedral=CLB_DIHEDRAL,
                      Clb_wingpos=CLB_WING_POS_POTENTIAL, Cnb_w=Cnb_w)
    # rates: wing by strip theory on I2, fins by their side force and arms
    Clp_w = sd.roll_authority(V)[1]
    Clp_v = 2 * Cyb_v * (z_v / B_SPAN) ** 2
    Clp_h = -a_t / 6 * ETA_TAIL * (pd.S_HT * pd.B_HT ** 2) / (S_REF * B_SPAN ** 2)
    d["Cl_p"] = Clp_w + Clp_v + Clp_h
    d["Cn_p"] = -2 * I2_PLANFORM * CL + (-2 * (l_v / B_SPAN) * (z_v / B_SPAN) * Cyb_v)
    d["Cl_r"] = 4 * I2_PLANFORM * CL + (-2 * (l_v / B_SPAN) * (z_v / B_SPAN) * Cyb_v)
    d["Cn_r"] = -4 * I2_PLANFORM * CD + 2 * Cyb_v * (l_v / B_SPAN) ** 2
    d["Cy_p"] = 2 * Cyb_v * z_v / B_SPAN
    d["Cy_r"] = -2 * Cyb_v * l_v / B_SPAN
    d["rate_parts"] = dict(Clp_w=Clp_w, Clp_v=Clp_v, Clp_h=Clp_h,
                           Cnp_w=-2 * I2_PLANFORM * CL, Cnp_handbook=-CL / 8,
                           Clr_w=4 * I2_PLANFORM * CL, Clr_handbook=CL / 4,
                           Cnr_w=-4 * I2_PLANFORM * CD, Cnr_v=2 * Cyb_v * (l_v / B_SPAN) ** 2)
    # controls
    d["Cl_da"] = sd.roll_authority(V)[0]
    d["Cn_da"] = K_ADVERSE_YAW * CL * d["Cl_da"]
    d["Cn_dr"] = sd.yaw_authority(V)[0]
    d["Cy_dr"] = a_v * TAU_R * (S_v / S_REF) * ETA_TAIL
    d["Cl_dr"] = d["Cy_dr"] * z_v / B_SPAN
    return d


def long_matrix(d, I_yy, theta0=0.0):
    """Dimensional longitudinal A (u, w, q, theta) and the gust input column
    for a vertical gust w_g, stability axes — Nelson eq. 4.51 / Etkin 4.9,
    with the w-dot terms carried through the q-row."""
    m, V, q = d["m"], d["V"], d["q"]
    c2V = MAC / (2 * V)
    QS = q * S_REF
    X_u = d["CX_u"] * QS / (m * V)
    X_w = (d["CL"] - d["CD_a"]) * QS / (m * V)
    Z_u = d["CZ_u"] * QS / (m * V)
    Z_w = -(d["CL_a"] + d["CD"]) * QS / (m * V)
    Z_wd = -d["CL_ad"] * c2V * QS / (m * V)
    Z_q = -d["CL_q"] * c2V * QS / m
    M_u = d["Cm_u"] * QS * MAC / (V * I_yy)
    M_w = d["Cm_a"] * QS * MAC / (V * I_yy)
    M_wd = d["Cm_ad"] * c2V * QS * MAC / (V * I_yy)
    M_q = d["Cm_q"] * c2V * QS * MAC / I_yy
    g = G0
    den = 1 - Z_wd
    r2 = [Z_u / den, Z_w / den, (V + Z_q) / den, -g * math.sin(theta0) / den]
    A = [[X_u, X_w, 0.0, -g * math.cos(theta0)],
         r2,
         [M_u + M_wd * r2[0], M_w + M_wd * r2[1], M_q + M_wd * r2[2], M_wd * r2[3]],
         [0.0, 0.0, 1.0, 0.0]]
    # a vertical gust w_g enters every aero term that w enters
    Bg = [X_w, Z_w / den, M_w + M_wd * Z_w / den, 0.0]
    dim = dict(X_u=X_u, X_w=X_w, Z_u=Z_u, Z_w=Z_w, Z_wd=Z_wd, Z_q=Z_q, M_w=M_w,
               M_wd=M_wd, M_q=M_q, Z_a=V * Z_w, M_a=V * M_w, M_ad=V * M_wd)
    return A, Bg, dim


def lat_matrix(d, I_xx, I_zz, I_xz, theta0=0.0):
    """Dimensional lateral A (beta, p, r, phi) with the I_xz primed
    derivatives (Etkin & Reid 4.9.19), and the gust columns for a lateral gust
    (as beta_g) and a rolling gust p_g."""
    m, V, q = d["m"], d["V"], d["q"]
    QS = q * S_REF
    b2V = B_SPAN / (2 * V)
    Y_b = QS * d["Cy_b"] / m
    Y_p = QS * B_SPAN * d["Cy_p"] / (2 * m * V)
    Y_r = QS * B_SPAN * d["Cy_r"] / (2 * m * V)
    L_b = QS * B_SPAN * d["Cl_b"] / I_xx
    L_p = QS * B_SPAN * b2V * d["Cl_p"] / I_xx
    L_r = QS * B_SPAN * b2V * d["Cl_r"] / I_xx
    N_b = QS * B_SPAN * d["Cn_b"] / I_zz
    N_p = QS * B_SPAN * b2V * d["Cn_p"] / I_zz
    N_r = QS * B_SPAN * b2V * d["Cn_r"] / I_zz
    fac = 1 - I_xz * I_xz / (I_xx * I_zz)

    def Lp_(L, N):
        return (L + (I_xz / I_xx) * N) / fac

    def Np_(L, N):
        return (N + (I_xz / I_zz) * L) / fac

    g = G0
    A = [[Y_b / V, Y_p / V, -(1 - Y_r / V), g * math.cos(theta0) / V],
         [Lp_(L_b, N_b), Lp_(L_p, N_p), Lp_(L_r, N_r), 0.0],
         [Np_(L_b, N_b), Np_(L_p, N_p), Np_(L_r, N_r), 0.0],
         [0.0, 1.0, math.tan(theta0), 0.0]]
    B_beta = [Y_b / V, Lp_(L_b, N_b), Np_(L_b, N_b), 0.0]
    B_p = [Y_p / V, Lp_(L_p, N_p), Np_(L_p, N_p), 0.0]
    dim = dict(Y_b=Y_b, Y_p=Y_p, Y_r=Y_r, L_b=L_b, L_p=L_p, L_r=L_r, N_b=N_b, N_p=N_p, N_r=N_r,
               Lp_b=Lp_(L_b, N_b), Np_b=Np_(L_b, N_b), Lp_p=Lp_(L_p, N_p), Np_r=Np_(N_r and L_r, N_r))
    dim["Np_r"] = Np_(L_r, N_r)
    dim["Lp_r"] = Lp_(L_r, N_r)
    return A, B_beta, B_p, dim


def classify_long(eigs):
    """Short period = the complex pair with the larger |lambda|; phugoid the
    smaller. Returns dict with omega, zeta, period, T_half (or T_double)."""
    pairs = [z for z in eigs if z.imag > 1e-9]
    reals = [z for z in eigs if abs(z.imag) <= 1e-9]
    pairs.sort(key=lambda z: -abs(z))

    def mode(z):
        wn = abs(z)
        zeta = -z.real / wn if wn > 0 else 0.0
        T = 2 * math.pi / z.imag if z.imag > 0 else float("inf")
        th = math.log(2) / abs(z.real) if abs(z.real) > 1e-12 else float("inf")
        return dict(lam=z, wn=wn, zeta=zeta, period=T, T_half=th, stable=z.real < 0)

    out = dict(pairs=[mode(z) for z in pairs], reals=reals)
    if len(pairs) >= 1:
        out["sp"] = out["pairs"][0]
    if len(pairs) >= 2:
        out["ph"] = out["pairs"][1]
    elif len(reals) >= 2:
        # the phugoid has split into two real roots: report the slower pair
        rs = sorted(reals, key=lambda z: abs(z.real))
        out["ph"] = dict(lam=rs[0], wn=abs(rs[0].real), zeta=1.0 if rs[0].real < 0 else -1.0,
                         period=float("inf"),
                         T_half=math.log(2) / abs(rs[0].real) if abs(rs[0].real) > 1e-12 else float("inf"),
                         stable=all(z.real < 0 for z in rs), split=True)
    return out


def classify_lat(eigs):
    pairs = [z for z in eigs if z.imag > 1e-9]
    reals = sorted([z.real for z in eigs if abs(z.imag) <= 1e-9], key=lambda x: x)
    out = {}
    if pairs:
        z = max(pairs, key=abs)
        wn = abs(z)
        out["dr"] = dict(lam=z, wn=wn, zeta=-z.real / wn, period=2 * math.pi / z.imag,
                         stable=z.real < 0)
    if reals:
        roll = min(reals)                      # the most negative real root
        out["roll"] = dict(lam=roll, tau=-1 / roll if roll < 0 else float("inf"))
        others = [r for r in reals if r != roll]
        if others:
            sp = max(others, key=lambda x: x)  # the root nearest zero / positive
            out["spiral"] = dict(lam=sp, T2=math.log(2) / sp if sp > 0 else float("inf"),
                                 T_half=math.log(2) / (-sp) if sp < 0 else float("inf"),
                                 stable=sp < 0)
    return out


def short_period_approx(dim, V):
    """Closed-form short-period approximation (Nelson eq. 4.63-4.65)."""
    Za, Ma, Mq, Mad = dim["Z_a"], dim["M_a"], dim["M_q"], dim["M_ad"]
    wn2 = Za * Mq / V - Ma
    wn = math.sqrt(wn2) if wn2 > 0 else float("nan")
    zeta = -(Mq + Za / V + Mad) / (2 * wn) if wn2 > 0 else float("nan")
    return wn, zeta


def phugoid_approx(dim, V):
    """Lanchester/Nelson: omega = sqrt(-Z_u g / V), zeta = -X_u / (2 omega)."""
    wn = math.sqrt(-dim["Z_u"] * G0 / V)
    return wn, -dim["X_u"] / (2 * wn)


def dutch_roll_approx(dim, V):
    Yb, Nb, Nr, Yr = dim["Y_b"], dim["Np_b"], dim["Np_r"], dim["Y_r"]
    wn2 = (Yb * Nr - Nb * Yr + V * Nb) / V
    wn = math.sqrt(wn2) if wn2 > 0 else float("nan")
    zeta = -(Yb + V * Nr) / (2 * wn * V) if wn2 > 0 else float("nan")
    return wn, zeta


# MIL-F-8785C (Nov 1980) Class I bands, Level 1 / 2 / 3, flight phase category
# B (cruise, loiter) and C (launch, terminal). Cited from tables IV (short
# period damping), the CAP limits of §3.2.2.1.1 figure 2, table VI (dutch
# roll), table VII (roll mode), table VIII (spiral), §3.2.1.2 (phugoid).
MIL_SP_ZETA = {"A": [(0.35, 1.30), (0.25, 2.00), (0.15, float("inf"))],
               "B": [(0.30, 2.00), (0.20, 2.00), (0.15, float("inf"))],
               "C": [(0.35, 1.30), (0.25, 2.00), (0.15, float("inf"))]}
MIL_CAP = {"A": [(0.28, 3.6), (0.16, 10.0), (0.0, float("inf"))],
           "B": [(0.085, 3.6), (0.038, 10.0), (0.0, float("inf"))],
           "C": [(0.16, 3.6), (0.096, 10.0), (0.0, float("inf"))]}
MIL_PH_ZETA_L1, MIL_PH_ZETA_L2, MIL_PH_T2_L3 = 0.04, 0.0, 55.0
MIL_DR = {"A": [(0.19, 0.35, 1.0), (0.02, 0.05, 0.4), (0.0, 0.0, 0.4)],   # (zeta, zeta*wn, wn)
          "B": [(0.08, 0.15, 0.4), (0.02, 0.05, 0.4), (0.0, 0.0, 0.4)],
          "C": [(0.08, 0.15, 1.0), (0.02, 0.05, 0.4), (0.0, 0.0, 0.4)]}
MIL_ROLL_TAU = {"A": [1.0, 1.4, 10.0], "B": [1.4, 3.0, 10.0], "C": [1.0, 1.4, 10.0]}
MIL_SPIRAL_T2 = {"A": [12.0, 8.0, 4.0], "B": [20.0, 8.0, 4.0], "C": [12.0, 8.0, 4.0]}


def level_sp(zeta, cap, cat):
    for lvl in range(3):
        zlo, zhi = MIL_SP_ZETA[cat][lvl]
        clo, chi = MIL_CAP[cat][lvl]
        if zlo <= zeta <= zhi and clo <= cap <= chi:
            return lvl + 1
    return 4


def level_ph(zeta, T2):
    if zeta >= MIL_PH_ZETA_L1:
        return 1
    if zeta >= MIL_PH_ZETA_L2:
        return 2
    if T2 >= MIL_PH_T2_L3:
        return 3
    return 4


def level_dr(zeta, wn, cat):
    for lvl in range(3):
        z, zw, w = MIL_DR[cat][lvl]
        if zeta >= z and zeta * wn >= zw and wn >= w:
            return lvl + 1
    return 4


def level_roll(tau, cat):
    for lvl in range(3):
        if tau <= MIL_ROLL_TAU[cat][lvl]:
            return lvl + 1
    return 4


def level_spiral(T2, cat):
    for lvl in range(3):
        if T2 >= MIL_SPIRAL_T2[cat][lvl]:
            return lvl + 1
    return 4


def modes_at(V, rho, fit_index=0, cat="B"):
    """Everything about one flight point on one fit."""
    name, t = INERTIA_BY_FIT[fit_index]
    m, cg, zcg = t["m"], t["cg_frac_l1"], t["z_cg_l1"]   # layer 1's CG: the envelope
    dl = long_derivs(V, rho, cg, m)
    A, Bg, diml = long_matrix(dl, t["Iyy"])
    el = eigenvalues(A)
    cl = classify_long(el)
    sp_wn, sp_z = short_period_approx(diml, V)
    ph_wn, ph_z = phugoid_approx(diml, V)
    cap = cl["sp"]["wn"] ** 2 / dl["n_alpha"] if "sp" in cl else float("nan")
    dlat = lat_derivs(V, rho, cg, m, zcg)
    Al, Bb, Bp, dimlat = lat_matrix(dlat, t["Ixx"], t["Izz"], t["Ixz"])
    ela = eigenvalues(Al)
    cla = classify_lat(ela)
    dr_wn, dr_z = dutch_roll_approx(dimlat, V)
    out = dict(name=name, fit=fit_index, V=V, rho=rho, cat=cat, m=m, cg=cg, dl=dl, A=A, Bg=Bg,
               diml=diml, eig_long=el, long=cl, sp_approx=(sp_wn, sp_z), ph_approx=(ph_wn, ph_z),
               CAP=cap, dlat=dlat, Al=Al, Bb=Bb, Bp=Bp, dimlat=dimlat, eig_lat=ela, lat=cla,
               dr_approx=(dr_wn, dr_z))
    out["lvl_sp"] = level_sp(cl["sp"]["zeta"], cap, cat) if "sp" in cl else 4
    ph = cl.get("ph")
    if ph:
        T2 = ph["T_half"] if not ph["stable"] else float("inf")
        out["lvl_ph"] = level_ph(ph["zeta"], T2)
    else:
        out["lvl_ph"] = 4
    out["lvl_dr"] = level_dr(cla["dr"]["zeta"], cla["dr"]["wn"], cat) if "dr" in cla else 4
    out["lvl_roll"] = level_roll(cla["roll"]["tau"], cat) if "roll" in cla else 4
    if "spiral" in cla:
        out["lvl_spiral"] = level_spiral(cla["spiral"]["T2"], cat)
    else:
        out["lvl_spiral"] = 4
    return out


V_12VS_SL = 1.2 * V_S1
V_12VS_CR = 1.2 * pd.stall_speed(MTOW, RHO_CR)
FLIGHT_POINTS = [
    (f"design cruise, {pd.CRUISE_ALT:,.0f} m", V_CRUISE_TAS, RHO_CR, "B"),
    ("1.2 Vs at the design altitude (loiter turn)", V_12VS_CR, RHO_CR, "C"),
    ("1.2 Vs at sea level (rail exit)", V_12VS_SL, RHO_SL, "C"),
]
MODES = [[modes_at(V, rho, i, cat) for (_, V, rho, cat) in FLIGHT_POINTS]
         for i in range(len(FIT_KW))]
M_CRUISE = MODES[0][0]
SP_WN, SP_ZETA = M_CRUISE["long"]["sp"]["wn"], M_CRUISE["long"]["sp"]["zeta"]
PH_WN, PH_ZETA = M_CRUISE["long"]["ph"]["wn"], M_CRUISE["long"]["ph"]["zeta"]
DR_WN, DR_ZETA = M_CRUISE["lat"]["dr"]["wn"], M_CRUISE["lat"]["dr"]["zeta"]
ROLL_TAU = M_CRUISE["lat"]["roll"]["tau"]
SPIRAL_T2 = M_CRUISE["lat"]["spiral"]["T2"]
CAP_CRUISE = M_CRUISE["CAP"]
CL_ALPHA = M_CRUISE["dl"]["CL_a"]
CM_ALPHA = M_CRUISE["dl"]["Cm_a"]
CM_Q = M_CRUISE["dl"]["Cm_q"]
CM_DE = M_CRUISE["dl"]["Cm_de"]
CN_BETA = M_CRUISE["dlat"]["Cn_b"]
CL_BETA = M_CRUISE["dlat"]["Cl_b"]
CY_BETA = M_CRUISE["dlat"]["Cy_b"]
CL_P = M_CRUISE["dlat"]["Cl_p"]
CN_R = M_CRUISE["dlat"]["Cn_r"]


def _fmt_eig(z):
    return f"{z.real:+.4f}{z.imag:+.4f}j" if abs(z.imag) > 1e-9 else f"{z.real:+.5f}"


def derivatives_report():
    print()
    print("=" * 78)
    print("2. STABILITY DERIVATIVES  (per rad; handbook forms named in the docstrings)")
    print("=" * 78)
    d = M_CRUISE["dl"]
    print(f"  at the design cruise: V {d['V']:.2f} m/s TAS, rho {d['rho']:.3f}, q {d['q']:.1f} Pa, "
          f"CL {d['CL']:.3f}, CD {d['CD']:.4f}, full fit CG {d['cg']:.2%} MAC, x_np {d['x_np']:.2%} (layer 1)")
    print(f"  a_w {pd.wing_lift_slope():.3f}, a_t {pd.tail_lift_slope():.3f}, a_v {M_CRUISE['dlat']['a_v']:.3f} "
          f"(plain AR {pd.AR_VT}; end-plated x{ENDPLATE_FIN} -> {fin_lift_slope(ENDPLATE_FIN):.3f}, band only), "
          f"deps/da {pd.deps_da_handbook():.3f}, eta_t {ETA_TAIL:.2f} (layer 1, power-off; the power-on band is section 4)")
    print(f"  tail arm from the CG {d['l_t']:.3f} m = {d['l_t']/MAC:.2f} MAC; Vh about the CG {d['Vh_cg']:.3f} "
          f"(layer 1's {pd.VH_EFF:.3f} is about the wing c/4)")
    print()
    print("  LONGITUDINAL                    cruise      1.2Vs alt   1.2Vs SL")
    for key, label in (("CL_a", "C_L_alpha"), ("Cm_a", "C_m_alpha  (= a_w (cg - x_np), layer 2's SM)"),
                       ("CD_a", "C_D_alpha"), ("CL_q", "C_L_q     (tail, Nelson 3.3)"),
                       ("Cm_q", f"C_m_q     (tail x {K_WB_CMQ} wing-body, Nelson)"),
                       ("CL_ad", "C_L_alphadot (downwash lag, Nelson)"),
                       ("Cm_ad", "C_m_alphadot (downwash lag, Nelson)"),
                       ("CX_u", f"C_X_u     ({CX_U_POWER:.0f} C_D, constant-power prop)"),
                       ("CZ_u", "C_Z_u     (-2 C_L, M = 0)"),
                       ("Cm_de", f"C_m_de    (tau_e {TAU_E})"), ("CL_de", "C_L_de")):
        vals = [MODES[0][j]["dl"][key] for j in range(3)]
        print(f"    {label:44s}{vals[0]:10.4f}{vals[1]:12.4f}{vals[2]:11.4f}")
    dl = M_CRUISE["dlat"]
    print()
    print("  LATERAL-DIRECTIONAL             cruise      1.2Vs alt   1.2Vs SL")
    for key, label in (("Cy_b", "C_y_beta  (fins + pod + dihedral)"),
                       ("Cl_b", "C_l_beta  (dihedral + high wing + fins)"),
                       ("Cn_b", "C_n_beta  (fins - Munk pod/booms + wing)"),
                       ("Cl_p", "C_l_p     (layer 2 wing + fins + tailplane)"),
                       ("Cn_p", "C_n_p     (strip -2 I2 CL + fins)"),
                       ("Cl_r", "C_l_r     (strip 4 I2 CL + fins)"),
                       ("Cn_r", "C_n_r     (strip -4 I2 CD + fins)"),
                       ("Cy_p", "C_y_p"), ("Cy_r", "C_y_r"),
                       ("Cl_da", "C_l_da    (layer 2)"), ("Cn_da", f"C_n_da    (K {K_ADVERSE_YAW} C_L C_l_da)"),
                       ("Cn_dr", "C_n_dr    (layer 2)"), ("Cy_dr", "C_y_dr"), ("Cl_dr", "C_l_dr")):
        vals = [MODES[0][j]["dlat"][key] for j in range(3)]
        print(f"    {label:44s}{vals[0]:10.4f}{vals[1]:12.4f}{vals[2]:11.4f}")
    p = dl["parts"]
    print()
    print("  C_l_beta build-up (cruise): dihedral (strip, {:.1f} deg) {:+.4f}; high wing, potential-flow "
          "crossflow {:+.4f}".format(pd.DIHEDRAL, p["Clb_dihedral"], p["Clb_wingpos"]))
    print(f"    (DATCOM closed form for the same geometry {CLB_WING_POS_DATCOM:+.4f} — "
          f"{'agrees' if abs(CLB_WING_POS_DATCOM / CLB_WING_POS_POTENTIAL - 1) < 0.25 else 'DISAGREES'} "
          f"to {abs(CLB_WING_POS_DATCOM / CLB_WING_POS_POTENTIAL - 1):.0%}); fins {p['Clb_v']:+.4f} (their ac "
          f"{dl['z_v']*1000:.0f} mm above the CG)")
    wp_deg = CLB_WING_POS_POTENTIAL / (CLB_DIHEDRAL / pd.DIHEDRAL)
    print(f"    the high wing is worth {wp_deg:.1f} deg of dihedral on a "
          f"{pd.D_POD_EQ/B_SPAN:.3f} d/b pod — "
          f"{'small, because the pod is slender' if wp_deg < 0.5 * pd.DIHEDRAL else 'comparable to the geometric dihedral'}")
    print(f"  C_n_beta build-up (cruise): fins {p['Cnb_v']:+.4f}; pod + booms (Munk, k2-k1 {K2K1_MUNK}, "
          f"fill {POD_VOL_FILL}) {p['Cnb_body']:+.4f}; wing CL^2/(4 pi A) {p['Cnb_w']:+.4f}")
    cnb_l2 = sd.yaw_authority()[1]
    pod_l2 = cnb_l2 - pd.VV_EFF * fin_lift_slope() * pd.ETA_TAIL     # layer 2's inline pod term, recovered
    print(f"    layer 2's yaw_authority() C_n_beta {cnb_l2:.4f} carries a {pod_l2:+.4f} pod term; this file's "
          f"pod term is {p['Cnb_body']/pod_l2:.1f}x larger and C_n_beta is {dl['Cn_b']/cnb_l2:.2f}x layer 2's")
    print(f"  |C_l_beta / C_n_beta| {abs(dl['Cl_b']/dl['Cn_b']):.2f}")
    rp = dl["rate_parts"]
    print(f"  strip-theory factor I2 = int y^2 c dy/(S b^2) = {I2_PLANFORM:.4f}: C_l_r/C_L {4*I2_PLANFORM:.3f} "
          f"(handbook 0.25), C_n_p/C_L {-2*I2_PLANFORM:.3f} (handbook -0.125), C_n_r/C_D {-4*I2_PLANFORM:.3f}")
    print(f"  C_l_p: wing {rp['Clp_w']:.3f} + fins {rp['Clp_v']:.4f} + tailplane {rp['Clp_h']:.4f}")
    print(f"  R-DYN-2: C_n_beta and C_l_beta shall be identified in flight (doublets, 1.2 Vs and V_C) or in a")
    print(f"  tunnel; acceptance: within 25% of the values above, else `fcs` re-tunes the yaw damper on the")
    print(f"  measured set. The twin-fin end-plating alone moves C_n_beta by "
          f"{(lat_derivs(V_CRUISE_TAS, RHO_CR, endplate=ENDPLATE_FIN)['Cn_b']/dl['Cn_b']-1):+.0%}.")


def modes_report():
    print()
    print("=" * 78)
    print("3. THE MODES AND THE HANDLING GRADE  (MIL-F-8785C Class I; the 26E is unmanned and")
    print("   the bands are an airframe-quality proxy for the autopilot `fcs` closes)")
    print("=" * 78)
    for i, (name, t) in enumerate(INERTIA_BY_FIT):
        if i not in (0, 2, 5):
            continue
        print(f"\n  FIT: {name}  ({t['m']:.2f} kg, CG {t['cg_frac_l1']:.2%}, "
              f"I_xx {t['Ixx']:.2f} I_yy {t['Iyy']:.2f} I_zz {t['Izz']:.2f} I_xz {t['Ixz']:+.2f})")
        print(f"  {'flight point':42s}{'V':>6s}{'w_sp':>6s}{'z_sp':>6s}{'CAP':>6s}{'L':>2s}"
              f"{'w_ph':>7s}{'z_ph':>7s}{'L':>2s}{'w_dr':>6s}{'z_dr':>6s}{'L':>2s}{'tau_R':>6s}{'L':>2s}"
              f"{'T2_sp':>7s}{'L':>2s}")
        for j, (lbl, V, rho, cat) in enumerate(FLIGHT_POINTS):
            M = MODES[i][j]
            sp, ph = M["long"]["sp"], M["long"].get("ph")
            dr, roll, spiral = M["lat"]["dr"], M["lat"]["roll"], M["lat"].get("spiral")
            t2 = spiral["T2"] if spiral else float("nan")
            t2s = f"{t2:7.1f}" if math.isfinite(t2) else f"{'stable':>7s}"
            phw = f"{ph['wn']:7.3f}" if ph else f"{'--':>7s}"
            phz = f"{ph['zeta']:7.3f}" if ph else f"{'--':>7s}"
            print(f"  {lbl[:41]:42s}{V:6.2f}{sp['wn']:6.2f}{sp['zeta']:6.3f}{M['CAP']:6.2f}{M['lvl_sp']:2d}"
                  f"{phw}{phz}{M['lvl_ph']:2d}{dr['wn']:6.2f}{dr['zeta']:6.3f}{M['lvl_dr']:2d}"
                  f"{roll['tau']:6.2f}{M['lvl_roll']:2d}{t2s}{M['lvl_spiral']:2d}")
    M = M_CRUISE
    print()
    print("  DESIGN CRUISE, FULL FIT — the eigenvalues and the closed forms they must reproduce")
    print(f"    longitudinal: {', '.join(_fmt_eig(z) for z in M['eig_long'])}")
    sp, ph = M["long"]["sp"], M["long"]["ph"]
    print(f"    short period  w_n {sp['wn']:.3f} rad/s ({sp['period']:.2f} s), zeta {sp['zeta']:.3f}, "
          f"T_half {sp['T_half']:.2f} s;  closed form w_n {M['sp_approx'][0]:.3f}, zeta {M['sp_approx'][1]:.3f}")
    print(f"    phugoid       w_n {ph['wn']:.4f} rad/s ({ph['period']:.1f} s), zeta {ph['zeta']:.3f}, "
          f"T_half {ph['T_half']:.0f} s;  Lanchester w_n {M['ph_approx'][0]:.4f}, zeta {M['ph_approx'][1]:.3f}")
    print(f"    n/alpha {M['dl']['n_alpha']:.2f} g/rad -> CAP {M['CAP']:.3f} 1/(g s^2); MIL-F-8785C cat B level 1 "
          f"band CAP {MIL_CAP['B'][0][0]}..{MIL_CAP['B'][0][1]}, zeta {MIL_SP_ZETA['B'][0][0]}..{MIL_SP_ZETA['B'][0][1]} "
          f"-> LEVEL {M['lvl_sp']}")
    if M["CAP"] > MIL_CAP["B"][0][1]:
        print(f"    CAP is ABOVE the level-1 ceiling: a {sp['wn']:.1f} rad/s short period on a {M['dl']['n_alpha']:.1f} g/rad n/alpha —")
        print(f"    a light I_yy ({INERTIA_FULL['Iyy']:.1f} kg m^2) under a Vh {pd.VH_EFF:.2f} tail makes the pitch response abrupt for a")
        print(f"    pilot; for the autopilot it is bandwidth, and the aft fits sit inside the band (see the table)")
    print(f"    phugoid zeta {ph['zeta']:.3f} against level 1 >= {MIL_PH_ZETA_L1} -> LEVEL {M['lvl_ph']}"
          f"{'  (a low-drag electric aircraft with a constant-power prop: the phugoid is lightly damped, `fcs` holds it)' if M['lvl_ph'] > 1 else ''}")
    print(f"    lateral:      {', '.join(_fmt_eig(z) for z in M['eig_lat'])}")
    dr, roll, spiral = M["lat"]["dr"], M["lat"]["roll"], M["lat"]["spiral"]
    print(f"    dutch roll    w_n {dr['wn']:.3f} rad/s ({dr['period']:.2f} s), zeta {dr['zeta']:.3f}, "
          f"zeta.w_n {dr['zeta']*dr['wn']:.3f};  closed form w_n {M['dr_approx'][0]:.3f}, zeta {M['dr_approx'][1]:.3f}")
    print(f"                  level 1 (cat B) needs zeta >= {MIL_DR['B'][0][0]}, zeta.w_n >= {MIL_DR['B'][0][1]}, "
          f"w_n >= {MIL_DR['B'][0][2]} -> LEVEL {M['lvl_dr']}")
    print(f"    roll mode     tau_R {roll['tau']:.3f} s (level 1 cat B <= {MIL_ROLL_TAU['B'][0]} s) -> LEVEL {M['lvl_roll']}")
    if spiral["stable"]:
        print(f"    spiral        STABLE, T_half {spiral['T_half']:.0f} s -> LEVEL {M['lvl_spiral']}")
    else:
        print(f"    spiral        divergent, T_double {spiral['T2']:.1f} s (level 1 cat B >= {MIL_SPIRAL_T2['B'][0]} s) "
              f"-> LEVEL {M['lvl_spiral']}")
    worst = max(max(MODES[i][j]["lvl_dr"] for j in range(3)) for i in range(len(FIT_KW)))
    print()
    print(f"  THE DUTCH ROLL across all {len(FIT_KW)} fits x 3 points: worst level {worst}; "
          f"lowest zeta {min(MODES[i][j]['lat']['dr']['zeta'] for i in range(len(FIT_KW)) for j in range(3)):.3f}, "
          f"lowest w_n {min(MODES[i][j]['lat']['dr']['wn'] for i in range(len(FIT_KW)) for j in range(3)):.2f} rad/s")
    # the spiral/dutch-roll trade the fins set
    print(f"  the fins carry {M['dlat']['parts']['Cnb_v']/M['dlat']['Cn_b']:.0%} of C_n_beta and "
          f"{M['dlat']['rate_parts']['Cnr_v']/M['dlat']['Cn_r']:.0%} of C_n_r; the dutch-roll damping is the fins'")
    print(f"  R-DYN-3: `fcs` shall carry a yaw damper; acceptance: closed-loop dutch-roll zeta >= "
          f"{MIL_DR['B'][0][0]:.2f} at every fit and flight point above, with the rudder authority of layer 2.")


def spiral_vs_dihedral(dihedral_deg, fit_index=0, V=None, rho=None, cat="B"):
    """The spiral root and dutch-roll damping if the wing had `dihedral_deg`
    of dihedral instead of layer 1's: only C_l_beta's dihedral term moves."""
    V = V_CRUISE_TAS if V is None else V
    rho = RHO_CR if rho is None else rho
    name, t = INERTIA_BY_FIT[fit_index]
    d = lat_derivs(V, rho, t["cg_frac_l1"], t["m"], t["z_cg_l1"])
    d = dict(d)
    d["Cl_b"] = d["Cl_b"] - CLB_DIHEDRAL + CLB_DIHEDRAL * dihedral_deg / pd.DIHEDRAL
    A, _, _, _ = lat_matrix(d, t["Ixx"], t["Izz"], t["Ixz"])
    c = classify_lat(eigenvalues(A))
    return dict(Cl_b=d["Cl_b"], spiral=c.get("spiral"), dr=c["dr"], roll=c["roll"],
                lvl_spiral=level_spiral(c["spiral"]["T2"], cat) if "spiral" in c else 4,
                lvl_dr=level_dr(c["dr"]["zeta"], c["dr"]["wn"], cat))


def dihedral_for_spiral(T2_target, fit_index=0, V=None, rho=None):
    """Bisection on dihedral for a spiral T_double of T2_target (or neutral/stable)."""
    lo, hi = pd.DIHEDRAL, 15.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        sp = spiral_vs_dihedral(mid, fit_index, V, rho)["spiral"]
        if sp is None or sp["stable"] or sp["T2"] >= T2_target:
            hi = mid
        else:
            lo = mid
    return hi


DIHEDRAL_FOR_L1_SPIRAL = dihedral_for_spiral(MIL_SPIRAL_T2["B"][0])
DIHEDRAL_FOR_L2_SPIRAL = dihedral_for_spiral(MIL_SPIRAL_T2["B"][1])


def spiral_report():
    print()
    print("=" * 78)
    print("3b. THE SPIRAL — the mode that fails, and what dihedral would buy it back")
    print("=" * 78)
    sp = M_CRUISE["lat"]["spiral"]
    d = M_CRUISE["dlat"]
    lvl = M_CRUISE['lvl_spiral']
    t2s = f"T_double {sp['T2']:.1f} s" if not sp["stable"] else f"STABLE, T_half {sp['T_half']:.0f} s"
    print(f"  cruise, full fit: spiral root {sp['lam']:+.4f} 1/s -> {t2s} against MIL-F-8785C cat B")
    print(f"  level 1 >= {MIL_SPIRAL_T2['B'][0]:.0f} s, level 2 >= {MIL_SPIRAL_T2['B'][1]:.0f} s, level 3 >= {MIL_SPIRAL_T2['B'][2]:.0f} s -> "
          f"LEVEL {lvl}: {'MET level 1' if lvl == 1 else 'FAILED level 1'}")
    nb_lr, lb_nr = d['Cn_b'] * d['Cl_r'], d['Cl_b'] * d['Cn_r']
    print(f"  why: the approximate root is (L_b N_r - N_b L_r)/L_b, and with C_l_beta {d['Cl_b']:.4f} ({pd.DIHEDRAL:.1f} deg dihedral on a")
    print(f"  {pd.D_POD_EQ/B_SPAN:.3f} d/b pod, fins {d['z_v']*1000:.0f} mm above the CG) against C_n_beta {d['Cn_b']:.4f} and C_l_r {d['Cl_r']:.3f} at")
    print(f"  cruise CL {d['CL']:.2f}, " + (f"the weathercock wins: N_b L_r {nb_lr:.5f} > L_b N_r {lb_nr:.5f}"
                                         if nb_lr > lb_nr else
                                         f"the dihedral wins: L_b N_r {lb_nr:.5f} >= N_b L_r {nb_lr:.5f}"))
    print()
    print(f"  {'dihedral deg':>13s}{'C_l_beta':>10s}{'spiral':>12s}{'L':>3s}{'w_dr':>7s}{'z_dr':>7s}{'L':>3s}{'tau_R':>7s}")
    worst_dr = 1
    for gam in (pd.DIHEDRAL, 3.0, 4.0, 5.0, 6.0, 8.0, DIHEDRAL_FOR_L1_SPIRAL):
        r = spiral_vs_dihedral(gam)
        worst_dr = max(worst_dr, r["lvl_dr"])
        spc = (f"T2 {r['spiral']['T2']:6.1f} s" if r["spiral"] and not r["spiral"]["stable"]
               else f"stable" if r["spiral"] else "--")
        print(f"  {gam:13.2f}{r['Cl_b']:10.4f}{spc:>12s}{r['lvl_spiral']:3d}{r['dr']['wn']:7.2f}{r['dr']['zeta']:7.3f}"
              f"{r['lvl_dr']:3d}{r['roll']['tau']:7.3f}")
    print(f"  dihedral for level 1 (T2 >= {MIL_SPIRAL_T2['B'][0]:.0f} s): {DIHEDRAL_FOR_L1_SPIRAL:.2f} deg; for level 2: "
          f"{DIHEDRAL_FOR_L2_SPIRAL:.2f} deg — and the dutch roll is no worse than level {worst_dr} through the sweep")
    worst = max(spiral_vs_dihedral(DIHEDRAL_FOR_L1_SPIRAL, i, V, rho)["lvl_spiral"]
                for i in range(len(FIT_KW)) for (_, V, rho, _c) in FLIGHT_POINTS)
    print(f"  at {DIHEDRAL_FOR_L1_SPIRAL:.2f} deg the worst spiral level over all fits and points is {worst}")
    print(f"  the alternative is the autopilot: a bank-angle loop holds a T_double {sp['T2']:.0f} s spiral without")
    print(f"  effort, which is what every unmanned mapper does; the choice is `loft`'s (dihedral costs")
    print(f"  {(1/math.cos(DIHEDRAL_FOR_L1_SPIRAL*DEG)**2 - 1):.1%} of roll-plane span efficiency, negligible) and `fcs`'s")
    print(f"  R-DYN-5: EITHER pd.DIHEDRAL >= {DIHEDRAL_FOR_L1_SPIRAL:.1f} deg (spiral T2 >= {MIL_SPIRAL_T2['B'][0]:.0f} s open loop) OR `fcs`")
    print(f"  demonstrates a bank hold with the spiral above; acceptance: no bank divergence in 60 s hands-off.")


# ─────────────────────────────────────────────── pusher effects and power coupling
Z_THRUST = 0.02          # m, the thrust line: layer 1's motor row sits at z 0.02
#                          (pd.mass_items, "motor + ESC + propeller + mount")
CN_ALPHA_PROP = 0.10     # per rad, propeller normal-force slope at cruise T_c on
#                          a 2-blade — Ribner (NACA TR 820) band 0.08-0.15, ASSUMED
PROP_BLADE_MASS_FRAC = 0.80   # of pd.PROP_MASS in the blades (rest is hub) — ASSUMED
MOTOR_BELL_FRAC = 0.60   # rotating share of the outrunner mass — ASSUMED (class)
MOTOR_BELL_R = 0.053     # m, bell radius of a U11-class outrunner — class figure,
#                          ASSUMED (`install` carries MOTOR_D; not importable here)
QRATIO_TRACTOR_TAIL = 1.40   # what a tractor's tail would see at climb power
#                          at 1.2 Vs — the propwash q ratio band 1.3-1.5, ASSUMED,
#                          used only to state what the pusher gives up


def slipstream_at_tail(T, V, rho):
    """Is the h-tail in the pusher's slipstream (v1 cross-audit A-39)? The
    actuator disc (momentum theory, Glauert): T = 2 rho A V^2 a (1 + a); the
    far wake runs at V (1 + 2a) in a tube of radius R sqrt((1 + a)/(1 + 2a)).
    The tail plane at pd.Z_TAIL sits dz above the thrust line; the wake circle
    cuts it over a chord 2 sqrt(R_w^2 - dz^2), a fraction f of the tail span,
    and that fraction flies at (1 + 2a)^2 times the free-stream q. Power-on
    eta_t = ETA_TAIL (1 + f ((1 + 2a)^2 - 1)): an UPPER bound — no mixing, no
    swirl loss, no wing-wake deflection of the tube, far-wake velocity at a
    tail 1-2 prop diameters behind the disc. The fins at +/- BOOM_SPACING/2
    are tested the same way."""
    R = pd.PROP_D / 2
    A = math.pi * R * R
    a = 0.5 * (-1.0 + math.sqrt(1.0 + 2.0 * T / (rho * A * V * V))) if V > 0 else float("inf")
    R_w = R * math.sqrt((1 + a) / (1 + 2 * a))
    dz = pd.Z_TAIL - Z_THRUST
    chord_w = 2 * math.sqrt(R_w * R_w - dz * dz) if R_w > abs(dz) else 0.0
    f_ht = min(1.0, chord_w / pd.B_HT)
    qr = (1 + 2 * a) ** 2
    fins_in = pd.BOOM_SPACING / 2 - 0.5 * pd.BOOM_D < R_w
    return dict(T=T, V=V, a=a, R_w=R_w, dz=dz, chord_w=chord_w, f_ht=f_ht, q_ratio=qr,
                eta_on=ETA_TAIL * (1 + f_ht * (qr - 1)), fins_in=fins_in, in_wash=f_ht > 0)


def power_on_trim(fit_index=0):
    """The A-39 price at rail exit (1.2 Vs, sea level, full power) and at the
    design cruise (trim thrust): power-on eta_t from slipstream_at_tail(), the
    elevator trim change power-off -> power-on from layer 2's trim with
    pd.ETA_TAIL set and RESTORED (sd.trim reads it at call time), and the
    short period on the power-on tail."""
    name, t = INERTIA_BY_FIT[fit_index]
    out = {}
    for lbl, V, rho, j in (("rail exit, full power", V_12VS_SL, RHO_SL, 2),
                           ("design cruise, trim thrust", V_CRUISE_TAS, RHO_CR, 0)):
        d0 = MODES[fit_index][j]["dl"]
        if j == 0:
            T = d0["CD"] * d0["q"] * S_REF
        else:
            T = pd.shaft_power_available(V, rho) * pd.ETA_PROP_CLIMB / V
        ss = slipstream_at_tail(T, V, rho)
        V_eas = V * math.sqrt(rho / RHO_SL)
        eta0 = pd.ETA_TAIL
        try:
            de_off = sd.trim(t["cg_frac_l1"], V=V_eas, m=t["m"])[2]
            pd.ETA_TAIL = ss["eta_on"]
            de_on = sd.trim(t["cg_frac_l1"], V=V_eas, m=t["m"])[2]
        finally:
            pd.ETA_TAIL = eta0
        dl = long_derivs(V, rho, t["cg_frac_l1"], t["m"], eta_t=ss["eta_on"])
        A, _, diml = long_matrix(dl, t["Iyy"])
        sp = classify_long(eigenvalues(A))["sp"]
        out[lbl] = dict(ss=ss, de_off=de_off, de_on=de_on, dde=de_on - de_off, sp=sp,
                        sp_off=MODES[fit_index][j]["long"]["sp"], dl=dl, x_np_on=dl["x_np"])
    return out


def power_pitch_coupling(fit_index=0, V=None, rho=None):
    """The pitching moment of the thrust line offset from the CG and the
    elevator it costs, at cruise thrust and at full power, and the sign."""
    V = V_CRUISE_TAS if V is None else V
    rho = RHO_CR if rho is None else rho
    name, t = INERTIA_BY_FIT[fit_index]
    d = long_derivs(V, rho, t["cg_frac_l1"], t["m"])
    q = d["q"]
    dz = t["z_cg_l1"] - Z_THRUST          # + when the thrust line is BELOW the CG -> nose-up
    T_cr = d["CD"] * q * S_REF           # trim thrust = drag
    P_sh = pd.shaft_power_available(V, rho)
    T_full = P_sh * pd.ETA_PROP_CLIMB / V
    out = {}
    for lbl, T in (("cruise thrust", T_cr), ("full power", T_full)):
        Cm = T * dz / (q * S_REF * MAC)
        de = -Cm / d["Cm_de"]
        out[lbl] = dict(T=T, Cm=Cm, de_deg=de / DEG)
    # power cut from full to zero: the transient moment and the pitch acceleration
    dCm = out["full power"]["Cm"]
    qdot = dCm * q * S_REF * MAC / t["Iyy"]
    # prop normal force: a pusher's disc AFT of the CG at alpha is stabilising
    S_p = math.pi * (pd.PROP_D / 2) ** 2
    l_p = pd.X_MOTOR - t["x_cg"]
    dCm_a = -CN_ALPHA_PROP * (S_p / S_REF) * (l_p / MAC)
    out.update(dz=dz, qdot_cut=qdot, dCm_a_prop=dCm_a, dnp_prop=-dCm_a / pd.wing_lift_slope(),
               P_sh=P_sh)
    return out


def gyroscopic(V=None, rho=None):
    """Prop + bell angular momentum at the cruise rpm, and the yaw/pitch
    cross-coupling per rad/s of pitch/yaw rate."""
    V = V_CRUISE_TAS if V is None else V
    rho = RHO_CR if rho is None else rho
    d = M_CRUISE["dl"]
    D_cr = d["CD"] * d["q"] * S_REF
    P_sh = D_cr * V / pd.ETA_PROP_CRUISE
    rpm = pd.prop_rpm_at(V, P_sh)
    omega = rpm * RPM_RAD
    R = pd.PROP_D / 2
    I_prop = PROP_BLADE_MASS_FRAC * pd.PROP_MASS * R * R / 3     # two rods about the hub
    I_bell = MOTOR_BELL_FRAC * pd.MOTOR_MASS * MOTOR_BELL_R ** 2
    H = (I_prop + I_bell) * omega
    return dict(rpm=rpm, H=H, I_prop=I_prop, I_bell=I_bell, N_per_q=H,
                beta_per_q=H / (d["q"] * S_REF * B_SPAN * CN_BETA))


POWER_ON = power_on_trim()
ETA_TAIL_POWER_ON_RAIL = POWER_ON["rail exit, full power"]["ss"]["eta_on"]
DE_TRIM_POWER_STEP_RAIL = POWER_ON["rail exit, full power"]["dde"]      # deg, power-off -> on


def pusher_report():
    print()
    print("=" * 78)
    print("4. PUSHER EFFECTS — the slipstream at the tail (A-39), and the thrust line")
    print("=" * 78)
    d = M_CRUISE["dl"]
    d12 = MODES[0][2]["dl"]
    po = POWER_ON
    print(f"  layer 1 sets eta_t {ETA_TAIL:.2f} as 'out of the prop wash'. Actuator-disc far wake of the "
          f"{pd.PROP_D_IN:.0f} in prop, tail plane")
    print(f"  {po['rail exit, full power']['ss']['dz']*1000:.0f} mm above the thrust line (pd.Z_TAIL - Z_THRUST), "
          f"{pd.B_HT:.3f} m span; fins at +/-{pd.BOOM_SPACING/2:.3f} m:")
    print(f"  {'case':30s}{'T N':>7s}{'a':>7s}{'R_wake mm':>10s}{'q_w/q':>7s}{'f_span':>8s}{'eta_on':>8s}{'fins':>6s}")
    for lbl, r in po.items():
        s = r["ss"]
        print(f"  {lbl:30s}{s['T']:7.1f}{s['a']:7.3f}{s['R_w']*1000:10.0f}{s['q_ratio']:7.3f}{s['f_ht']:8.1%}"
              f"{s['eta_on']:8.3f}{'IN' if s['fins_in'] else 'out':>6s}")
    any_in = any(r["ss"]["in_wash"] for r in po.values())
    if any_in:
        print(f"  the h-tail IS in the slipstream (upper bound, no mixing): the tail derivatives are power-DEPENDENT.")
        for lbl, r in po.items():
            sp0, sp1 = r["sp_off"], r["sp"]
            print(f"    {lbl:28s} elevator trim {r['de_off']:+.2f} -> {r['de_on']:+.2f} deg ({r['dde']:+.2f}); "
                  f"x_np {r['dl']['x_np'] - pd.neutral_point()[0]:+.2%} MAC; w_sp {sp0['wn']:.2f} -> {sp1['wn']:.2f} rad/s, "
                  f"zeta {sp0['zeta']:.3f} -> {sp1['zeta']:.3f}")
        print(f"  the modes of section 3 are on the power-OFF tail (the conservative case for stability and elevator")
        print(f"  authority); a power cut at rail exit drops the tail q by {1 - 1/po['rail exit, full power']['ss']['eta_on']*ETA_TAIL:.0%} "
              f"at once — the trim step above is what `fcs` sees.")
    else:
        print(f"  the h-tail is OUT of the slipstream at both points: every tail derivative above is power-INDEPENDENT.")
    print(f"  For scale, a tractor at climb power at 1.2 Vs would see eta_t ~ {QRATIO_TRACTOR_TAIL:.2f} (ASSUMED band 1.3-1.5) over the")
    print(f"  whole tail: C_m_de {d12['Cm_de']:.4f} -> {d12['Cm_de']*QRATIO_TRACTOR_TAIL/ETA_TAIL:.4f};  "
          f"C_m_q {d12['Cm_q']:.3f} -> {d12['Cm_q']*QRATIO_TRACTOR_TAIL/ETA_TAIL:.3f}")
    fins_in = any(r["ss"]["fins_in"] for r in po.values())
    print(f"  fins: {'IN the slipstream — C_n_beta and the yaw-damper gain move with power' if fins_in else 'outside the slipstream tube at both points, so C_n_beta and the yaw-damper gain are one number at every power setting'}.")
    for i in (0, 5):
        pc = power_pitch_coupling(i)
        name = INERTIA_BY_FIT[i][0]
        print(f"\n  thrust line vs CG, {name[:44]}:")
        print(f"    thrust line z {Z_THRUST:+.3f} m, CG z {INERTIA_BY_FIT[i][1]['z_cg']:+.3f} m -> thrust "
              f"{abs(pc['dz'])*1000:.0f} mm {'BELOW' if pc['dz'] > 0 else 'ABOVE'} the CG: power pitches the nose "
              f"{'UP' if pc['dz'] > 0 else 'DOWN'}")
        for lbl in ("cruise thrust", "full power"):
            r = pc[lbl]
            print(f"    {lbl:14s} T {r['T']:6.1f} N -> dC_m {r['Cm']:+.5f} -> elevator {r['de_deg']:+.2f} deg to hold trim")
        print(f"    full-power cut at cruise: dC_m {pc['full power']['Cm']:+.5f} -> pitch acceleration "
              f"{pc['qdot_cut']/DEG:+.1f} deg/s^2 (I_yy {INERTIA_BY_FIT[i][1]['Iyy']:.2f})")
        print(f"    prop normal force at alpha, disc {pd.X_MOTOR - INERTIA_BY_FIT[i][1]['x_cg']:.2f} m AFT of the CG: "
              f"dC_m_alpha {pc['dCm_a_prop']:+.4f} = x_np {pc['dnp_prop']:+.2%} MAC, STABILISING (a tractor's is the reverse)")
    g = gyroscopic()
    print(f"\n  gyroscopics at cruise: prop {g['I_prop']*1e3:.2f} + bell {g['I_bell']*1e3:.2f} = "
          f"{(g['I_prop']+g['I_bell'])*1e3:.2f} g m^2 at {g['rpm']:.0f} rpm -> H {g['H']:.3f} N m s")
    b_turb = g["beta_per_q"] * Q_RMS_CRUISE
    print(f"    a pitch rate of 1 rad/s yaws with {g['N_per_q']:.2f} Nm = {g['beta_per_q']/DEG:.2f} deg of sideslip to "
          f"balance; at the turbulence pitch rate of section 5 it is {b_turb/DEG:.3f} deg — "
          f"{'negligible' if b_turb / DEG < 0.1 else 'NOT negligible: `fcs` carries it'}")
    thr = max(abs(power_pitch_coupling(i)['full power']['de_deg']) for i in range(len(FIT_KW)))
    step = abs(DE_TRIM_POWER_STEP_RAIL)
    print(f"  R-DYN-4: power-off -> full-power trim change shall stay below 2 deg of elevator on every fit, measured")
    print(f"  in a power-on/off trim test at rail-exit speed; predicted: thrust line {thr:.2f} deg worst fit + slipstream "
          f"{step:.2f} deg (upper bound, full fit) = {thr + step:.2f} deg -> "
          f"{'inside' if thr + step < 2.0 else 'OUTSIDE'} the 2 deg budget.")


# ═══════════════════════════════════ 5. TURBULENCE: WHAT THE GIMBAL NEEDS
# MIL-F-8785C §3.7.2 Dryden form, medium/high altitude (above 2,000 ft):
# isotropic, L_u = L_v = L_w = 1750 ft. The intensity is stated: "moderate" is
# the low-altitude definition 0.1 x a 30 kt wind at 20 ft; at the design
# altitude the standard's exceedance-probability figure gives a similar sigma
# at 10^-2 — ASSUMED as the design intensity, with light and severe as a band.
L_DRYDEN = 1750.0 * 0.3048          # m, 533 m
WIND_20FT_MODERATE = 30.0 * 0.5144  # m/s, 30 kt at 20 ft — MIL-F-8785C "moderate"
SIGMA_TURB_MODERATE = 0.1 * WIND_20FT_MODERATE   # 1.54 m/s
SIGMA_TURB_LIGHT = 0.1 * 15.0 * 0.5144
SIGMA_TURB_SEVERE = 0.1 * 45.0 * 0.5144
OMEGA_MIN, OMEGA_MAX, N_OMEGA = 1e-3, 1e3, 3000   # rad/s, log grid for the PSD integrals


def dryden_w(omega, V, sigma, L=L_DRYDEN):
    """One-sided vertical/lateral gust PSD (m/s)^2 per rad/s: int_0^inf = sigma^2."""
    x = L * omega / V
    return sigma * sigma * (L / (math.pi * V)) * (1 + 3 * x * x) / (1 + x * x) ** 2


def dryden_u(omega, V, sigma, L=L_DRYDEN):
    x = L * omega / V
    return sigma * sigma * (2 * L / (math.pi * V)) / (1 + x * x)


def dryden_p(omega, V, sigma, L=L_DRYDEN, b=B_SPAN):
    """Rolling-gust PSD (rad/s)^2 per rad/s, MIL-F-8785C eq. for p_g."""
    return (sigma * sigma / (V * L)) * 0.8 * (math.pi * L / (4 * b)) ** (1 / 3) \
        / (1 + (4 * b * omega / (math.pi * V)) ** 2)


def _omega_grid():
    lo, hi = math.log(OMEGA_MIN), math.log(OMEGA_MAX)
    return [math.exp(lo + (hi - lo) * i / (N_OMEGA - 1)) for i in range(N_OMEGA)]


def _integrate(ws, f):
    """Trapezoid on the (non-uniform) omega grid."""
    acc = 0.0
    for i in range(len(ws) - 1):
        acc += 0.5 * (f[i] + f[i + 1]) * (ws[i + 1] - ws[i])
    return acc


def freq_response(A, Bcol, ws, row):
    """|x_row(j w)| for unit input, from (j w I - A) x = B."""
    n = len(A)
    out = []
    for w in ws:
        M = [[(1j * w if i == j else 0) - A[i][j] for j in range(n)] for i in range(n)]
        x = solve_complex(M, Bcol)
        out.append(x[row])
    return out


def turbulence_rates(M, sigma=SIGMA_TURB_MODERATE):
    """RMS pitch rate, roll rate, yaw rate and load factor of the airframe in
    Dryden turbulence at the flight point M, open loop (no autopilot). Gust
    penetration lag wing->tail is neglected (conservative on q at high
    frequency, said in the report)."""
    V = M["V"]
    ws = _omega_grid()
    # longitudinal: w_g -> q  (state 2), and w_g -> w (state 1) for the load factor
    Hq = freq_response(M["A"], M["Bg"], ws, 2)
    Hw = freq_response(M["A"], M["Bg"], ws, 1)
    Sw = [dryden_w(w, V, sigma) for w in ws]
    q_rms = math.sqrt(_integrate(ws, [abs(h) ** 2 * s for h, s in zip(Hq, Sw)]))
    qdot_rms = math.sqrt(_integrate(ws, [abs(h) ** 2 * s * w * w for h, s, w in zip(Hq, Sw, ws)]))
    # normal acceleration: n_z ~ (dw/dt - V q)/g ; here the gust term alone,
    # quasi-steady: dn = CL_a (w_g/V) q S / W. Filtered by the airframe:
    # use the lift response Z_w (w + w_g) - the exact form through the states
    n_g = M["dl"]["n_alpha"] / V          # g per (m/s of w_g), quasi-static
    n_rms_qs = n_g * sigma
    # lateral: v_g -> p (state 1) and r (state 2); p_g -> p, r
    Hp_b = freq_response(M["Al"], M["Bb"], ws, 1)
    Hr_b = freq_response(M["Al"], M["Bb"], ws, 2)
    Hp_p = freq_response(M["Al"], M["Bp"], ws, 1)
    Hr_p = freq_response(M["Al"], M["Bp"], ws, 2)
    Sv = [dryden_w(w, V, sigma) / (V * V) for w in ws]      # beta_g PSD
    Sp = [dryden_p(w, V, sigma) for w in ws]
    p2 = _integrate(ws, [abs(a) ** 2 * s for a, s in zip(Hp_b, Sv)]) \
        + _integrate(ws, [abs(a) ** 2 * s for a, s in zip(Hp_p, Sp)])
    r2 = _integrate(ws, [abs(a) ** 2 * s for a, s in zip(Hr_b, Sv)]) \
        + _integrate(ws, [abs(a) ** 2 * s for a, s in zip(Hr_p, Sp)])
    p2_beta = _integrate(ws, [abs(a) ** 2 * s for a, s in zip(Hp_b, Sv)])
    p2_pg = _integrate(ws, [abs(a) ** 2 * s for a, s in zip(Hp_p, Sp)])
    # the gust p_g alone, no airframe (what a rigid 'perfect follower' would do)
    pg_rms = math.sqrt(_integrate(ws, Sp))
    return dict(q_rms=q_rms, qdot_rms=qdot_rms, p_rms=math.sqrt(p2), r_rms=math.sqrt(r2),
                p_rms_from_beta=math.sqrt(p2_beta), p_rms_from_pg=math.sqrt(p2_pg),
                pg_rms=pg_rms, n_rms_qs=n_rms_qs, sigma=sigma, ws=ws, Hq=Hq, Sw=Sw,
                Hp_b=Hp_b, Hp_p=Hp_p, Sv=Sv, Sp=Sp, V=V)


TURB_CRUISE = turbulence_rates(M_CRUISE)
Q_RMS_CRUISE = TURB_CRUISE["q_rms"]
P_RMS_CRUISE = TURB_CRUISE["p_rms"]
R_RMS_CRUISE = TURB_CRUISE["r_rms"]

# The gimbal: a 2-axis pan/tilt turret on the belly (layer 1's class figure).
# Its stabilisation loop is modelled as a rate loop with open-loop L(s) =
# w_c / s (an integrator crossing over at w_c): the residual LOS rate is the
# base rate through S(s) = s/(s + w_c) and the residual LOS angle is the base
# rate through 1/(s + w_c).
GIMBAL_F_C_CLASS = 20.0      # Hz, stabilisation crossover of a rate-gyro
#                              turret in this mass class — band 10-50, ASSUMED
GIMBAL_PAN_RATE_MAX = 60.0   # deg/s, pan-axis slew capability, class — ASSUMED
# The sensor, from `isr` when it imports: the MWIR pitch, the long focal length
# of the N6 zoom layer 1 adopted (R-ISR-6), and the F.7E "ID" GSD claim the EO
# channel is held to. The placeholders are what layer 1's prose (R-PD-MWIR)
# quotes and are used ONLY if `isr` is absent; the report names the source.
if isr is not None:
    MWIR_PITCH_M = isr.MWIR_PITCH
    MWIR_F_ID_M = isr.MWIR_F_N6
    EO_GSD_ID_M = isr.F7E_GSD_ID
    SENSOR_SOURCE = "isr: MWIR_PITCH, MWIR_F_N6 (the N6 zoom), F7E_GSD_ID"
else:
    MWIR_PITCH_M = 15e-6     # m, 640x512 MWIR pixel pitch (layer 1 prose) — placeholder
    MWIR_F_ID_M = 0.085      # m, the ID focal length layer 1's R-PD-MWIR quotes — placeholder
    EO_GSD_ID_M = 0.075      # m/px, the EO "ID" GSD layer 1 cites — placeholder
    SENSOR_SOURCE = "PLACEHOLDERS (isr absent): layer 1's R-PD-MWIR prose"
T_INT_MWIR = 0.005           # s, cooled-MWIR integration time — ASSUMED (class 1-10 ms)
T_INT_EO = 0.001             # s, daylight EO integration — ASSUMED
JITTER_FRAC_PX = 1.0 / 3.0   # residual jitter allowed as a fraction of a pixel — the
#                              customary mapping rule, ASSUMED
IFOV_MWIR = MWIR_PITCH_M / MWIR_F_ID_M          # rad
GSD_MWIR_M = IFOV_MWIR * pd.H_AGL_DESIGN         # m/px at 3,200 m
IFOV_EO = EO_GSD_ID_M / pd.H_AGL_DESIGN         # rad


ZETA_LOOP = 0.70             # damping of the type-2 loop's closed poles — ASSUMED


def _base_psd(turb, axis):
    if axis == "q":
        return [abs(h) ** 2 * s for h, s in zip(turb["Hq"], turb["Sw"])]
    return [abs(a) ** 2 * s + abs(b) ** 2 * t
            for a, s, b, t in zip(turb["Hp_b"], turb["Sv"], turb["Hp_p"], turb["Sp"])]


def loop_sensitivity(w, wc, order=2):
    """|S(jw)|^2 of the stabilisation loop. order 1: L = wc/s (an integrator
    crossing at wc), S = s/(s + wc). order 2: a PI rate loop / type-2 with
    closed poles at wc, damping ZETA_LOOP: S = s^2/(s^2 + 2 z wc s + wc^2)."""
    if order == 1:
        return w * w / (w * w + wc * wc)
    num = w ** 4
    den = (wc * wc - w * w) ** 2 + (2 * ZETA_LOOP * wc * w) ** 2
    return num / den


def gimbal_residual(turb, f_c, axis="q", order=2):
    """Residual LOS rate and angle RMS after a stabilisation loop crossing at
    f_c Hz, on one axis' base-rate PSD: rate through S, angle through S/s."""
    ws = turb["ws"]
    wc = 2 * math.pi * f_c
    S = _base_psd(turb, axis)
    rate2 = _integrate(ws, [s * loop_sensitivity(w, wc, order) for s, w in zip(S, ws)])
    ang2 = _integrate(ws, [s * loop_sensitivity(w, wc, order) / (w * w) for s, w in zip(S, ws)])
    return math.sqrt(rate2), math.sqrt(ang2)


def base_angle_rms(turb, axis="q"):
    """The airframe's own attitude RMS (the rate PSD over omega^2) — what a
    strapped-down camera would see."""
    ws = turb["ws"]
    S = _base_psd(turb, axis)
    return math.sqrt(_integrate(ws, [s / (w * w) for s, w in zip(S, ws)]))


def required_bandwidth(turb, ifov, t_int, axis="q", frac=JITTER_FRAC_PX, order=2):
    """The crossover f_c at which residual angle jitter <= frac*IFOV AND the
    residual rate x t_int (blur) <= frac*IFOV. Bisection in log f_c."""
    lo, hi = 0.01, 1e4
    target = frac * ifov
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        rate, ang = gimbal_residual(turb, mid, axis, order)
        if max(ang, rate * t_int) > target:
            lo = mid
        else:
            hi = mid
    return hi


def nadir_pan_rate(p, r, depression_deg):
    """Pan rate a 2-axis pan/tilt gimbal must supply to hold the LOS against
    roll rate p and yaw rate r at a depression angle delta below the
    horizontal: LOS = (cos d, 0, sin d); roll moves it cross-track at p sin d,
    pan moves it cross-track at psi_dot cos d, yaw at r cos d -> psi_dot =
    p tan d + r. Diverges at nadir (tan 90)."""
    d = depression_deg * DEG
    return p * math.tan(d) + r


GIMBAL_RES_Q = gimbal_residual(TURB_CRUISE, GIMBAL_F_C_CLASS, "q")
GIMBAL_RES_P = gimbal_residual(TURB_CRUISE, GIMBAL_F_C_CLASS, "p")
GIMBAL_RES_Q_ORDER1 = gimbal_residual(TURB_CRUISE, GIMBAL_F_C_CLASS, "q", order=1)
THETA_BASE_RMS = base_angle_rms(TURB_CRUISE, "q")
PHI_BASE_RMS = base_angle_rms(TURB_CRUISE, "p")
F_C_REQ_EO = required_bandwidth(TURB_CRUISE, IFOV_EO, T_INT_EO, "q")
F_C_REQ_MWIR = required_bandwidth(TURB_CRUISE, IFOV_MWIR, T_INT_MWIR, "q")
SMEAR_NADIR_ROLL_MWIR_M = P_RMS_CRUISE * T_INT_MWIR * pd.H_AGL_DESIGN
SMEAR_NADIR_ROLL_EO_M = P_RMS_CRUISE * T_INT_EO * pd.H_AGL_DESIGN


def gimbal_report():
    print()
    print("=" * 78)
    print("5. WHAT THE GIMBAL NEEDS FROM THE AIRFRAME — Dryden turbulence at cruise")
    print("=" * 78)
    print(f"  MIL-F-8785C Dryden, medium/high altitude: L {L_DRYDEN:.0f} m isotropic; intensity 'moderate' "
          f"sigma {SIGMA_TURB_MODERATE:.2f} m/s (0.1 x {WIND_20FT_MODERATE:.1f} m/s, ASSUMED at {pd.CRUISE_ALT:,.0f} m)")
    print(f"  open loop (no autopilot), rigid airframe, gust penetration lag neglected, {N_OMEGA} log-spaced")
    print(f"  frequencies {OMEGA_MIN:g}..{OMEGA_MAX:g} rad/s through the section-3 state matrices")
    print()
    print(f"  {'intensity':26s}{'sigma':>6s}{'q_rms':>8s}{'p_rms':>8s}{'r_rms':>8s}{'n_z rms':>8s}{'p from beta':>12s}{'p from p_g':>11s}")
    for lbl, sg in (("light (15 kt)", SIGMA_TURB_LIGHT), ("MODERATE (30 kt)", SIGMA_TURB_MODERATE),
                    ("severe (45 kt)", SIGMA_TURB_SEVERE)):
        t = TURB_CRUISE if sg == SIGMA_TURB_MODERATE else turbulence_rates(M_CRUISE, sg)
        print(f"  {lbl:26s}{sg:6.2f}{t['q_rms']/DEG:8.2f}{t['p_rms']/DEG:8.2f}{t['r_rms']/DEG:8.2f}"
              f"{t['n_rms_qs']:8.3f}{t['p_rms_from_beta']/DEG:12.2f}{t['p_rms_from_pg']/DEG:11.2f}   deg/s, g")
    t = TURB_CRUISE
    print(f"  the rolling gust p_g alone (a perfect follower) would be {t['pg_rms']/DEG:.2f} deg/s: the wing's "
          f"C_l_p {CL_P:.3f} on a {B_SPAN:.2f} m span at {radius_of_gyration(I_XX):.2f} m k_x makes the airframe "
          f"{'follow' if t['p_rms_from_pg'] > 0.5*t['pg_rms'] else 'filter'} it")
    print(f"  at 1.2 Vs (rail exit, sea level, same sigma): q_rms {turbulence_rates(MODES[0][2])['q_rms']/DEG:.2f}, "
          f"p_rms {turbulence_rates(MODES[0][2])['p_rms']/DEG:.2f} deg/s")
    print()
    print(f"  GIMBAL: 2-axis pan/tilt turret, the {pd.GIMBAL_D*1000:.0f} mm N6 ball layer 1 adopts; sensor from {SENSOR_SOURCE}")
    print(f"  stabilisation modelled as a type-2 (PI rate)")
    print(f"  loop with closed poles at f_c {GIMBAL_F_C_CLASS:.0f} Hz, zeta {ZETA_LOOP} (ASSUMED class), the base rate entering 1:1 —")
    print(f"  i.e. NO credit for bearing/cable isolation; a first-order integrator loop is shown for the band")
    print(f"  the airframe's own attitude in this turbulence: pitch {THETA_BASE_RMS/DEG:.2f} deg RMS, roll {PHI_BASE_RMS/DEG:.2f} deg RMS "
          f"(a strapped-down camera)")
    print(f"  pixels at {pd.H_AGL_DESIGN:,.0f} m: MWIR {MWIR_PITCH_M*1e6:.0f} um / {MWIR_F_ID_M*1000:.0f} mm -> IFOV {IFOV_MWIR*1e6:.0f} urad, "
          f"GSD {GSD_MWIR_M*100:.0f} cm/px at the long end; EO ID {EO_GSD_ID_M*100:.1f} cm/px -> IFOV {IFOV_EO*1e6:.1f} urad")
    print(f"  integration MWIR {T_INT_MWIR*1e3:.0f} ms, EO {T_INT_EO*1e3:.0f} ms (ASSUMED); jitter budget {JITTER_FRAC_PX:.2f} px")
    print()
    print(f"  TILT axis (rejects pitch): base q_rms {t['q_rms']/DEG:.2f} deg/s")
    print(f"    residual at {GIMBAL_F_C_CLASS:.0f} Hz: rate {GIMBAL_RES_Q[0]*1e6:.0f} urad/s, angle {GIMBAL_RES_Q[1]*1e6:.1f} urad "
          f"(type-2); a first-order loop would leave {GIMBAL_RES_Q_ORDER1[1]*1e6:.0f} urad")
    print(f"    rejection the loop delivers: {20*math.log10(THETA_BASE_RMS/GIMBAL_RES_Q[1]):.0f} dB on the attitude, "
          f"{20*math.log10(t['q_rms']/GIMBAL_RES_Q[0]):.0f} dB on the rate")
    print(f"    -> ground jitter {GIMBAL_RES_Q[1]*pd.H_AGL_DESIGN*100:.2f} cm, blur MWIR {GIMBAL_RES_Q[0]*T_INT_MWIR*pd.H_AGL_DESIGN*100:.2f} cm, "
          f"EO {GIMBAL_RES_Q[0]*T_INT_EO*pd.H_AGL_DESIGN*100:.2f} cm")
    print(f"    jitter is {GIMBAL_RES_Q[1]/IFOV_EO:.2f} EO px / {GIMBAL_RES_Q[1]/IFOV_MWIR:.3f} MWIR px")
    print(f"    required crossover for {JITTER_FRAC_PX:.2f} px: EO ID {F_C_REQ_EO:.1f} Hz, MWIR {F_C_REQ_MWIR:.2f} Hz")
    for fc in (5.0, 10.0, 20.0, 50.0):
        r, a = gimbal_residual(t, fc, "q")
        r1, a1 = gimbal_residual(t, fc, "q", order=1)
        print(f"      f_c {fc:5.0f} Hz: residual angle {a*1e6:7.1f} urad = {a*pd.H_AGL_DESIGN*100:6.2f} cm = "
              f"{a/IFOV_EO:5.2f} EO px; rate {r*1e6:6.0f} urad/s   (first-order loop: {a1*1e6:6.0f} urad)")
    print()
    print(f"  ROLL — the axis a 2-axis pan/tilt turret does NOT have. Base p_rms {t['p_rms']/DEG:.2f} deg/s.")
    print(f"  Looking at depression d below the horizon, roll moves the LOS cross-track at p sin d and the")
    print(f"  pan axis can cancel it only at psi_dot = p tan d + r, which diverges at nadir:")
    print(f"    {'depression':>11s}{'pan rate rms':>14s}{'pan rate 3-sigma':>18s}{'vs class':>10s}")
    for dep in (30.0, 45.0, 60.0, 75.0, 85.0, 89.0):
        pr = nadir_pan_rate(t["p_rms"], t["r_rms"], dep)
        print(f"    {dep:9.0f} deg{pr/DEG:14.2f}{3*pr/DEG:18.2f}{'ok' if 3*pr/DEG <= GIMBAL_PAN_RATE_MAX else 'EXCEEDS':>10s}   deg/s "
              f"({GIMBAL_PAN_RATE_MAX:.0f} deg/s class)")
    print(f"    at NADIR (90 deg) the pan axis is the LOS: roll is uncorrectable by a 2-axis turret and the")
    print(f"    full base rate goes to blur: MWIR {SMEAR_NADIR_ROLL_MWIR_M*100:.1f} cm ({SMEAR_NADIR_ROLL_MWIR_M/GSD_MWIR_M:.2f} px), "
          f"EO {SMEAR_NADIR_ROLL_EO_M*100:.1f} cm ({SMEAR_NADIR_ROLL_EO_M/EO_GSD_ID_M:.2f} px of the ID GSD)")
    print(f"    {'-> the EO ID channel at nadir is smeared by MORE than a pixel in moderate turbulence' if SMEAR_NADIR_ROLL_EO_M > EO_GSD_ID_M else '-> below a pixel'}")
    fc_p = required_bandwidth(t, IFOV_EO, T_INT_EO, "p")
    rp, ap = gimbal_residual(t, GIMBAL_F_C_CLASS, "p")
    print(f"    IF a roll stage existed (3-axis): at {GIMBAL_F_C_CLASS:.0f} Hz the residual would be {ap*1e6:.1f} urad "
          f"({ap/IFOV_EO:.2f} EO px); the crossover for {JITTER_FRAC_PX:.2f} px is {fc_p:.1f} Hz (type-2)")
    print()
    print(f"  R-DYN-GIM-1: the turret shall be a 3-axis (roll-stabilised) unit, OR nadir mapping shall be flown")
    print(f"  at <= 75 deg depression with the pan axis rated for {3*nadir_pan_rate(t['p_rms'], t['r_rms'], 75.0)/DEG:.0f} deg/s, OR `fcs` shall hold")
    print(f"  p_rms below {IFOV_EO*JITTER_FRAC_PX/T_INT_EO/DEG:.2f} deg/s closed-loop in moderate turbulence "
          f"(the EO blur budget) — `isr` picks.")
    print(f"  R-DYN-GIM-2: the turret's stabilisation loop shall reject a {t['q_rms']/DEG:.1f} deg/s RMS base rate (Dryden,")
    print(f"  sigma {SIGMA_TURB_MODERATE:.2f} m/s, through THIS airframe's short period at {SP_WN:.2f} rad/s) to <= "
          f"{JITTER_FRAC_PX*IFOV_EO*1e6:.1f} urad RMS on the tilt axis:")
    print(f"  acceptance on a rate table driven with the section-3 pitch-rate PSD; on a type-2 loop with the base")
    print(f"  rate entering 1:1 that is a {F_C_REQ_EO:.0f} Hz crossover ({20*math.log10(THETA_BASE_RMS/(JITTER_FRAC_PX*IFOV_EO)):.0f} dB of attitude rejection); "
          f"MWIR needs {F_C_REQ_MWIR:.1f} Hz.")


# ══════════════════════════════════════════════ 6. ACTUATION: HINGE MOMENTS
# Thin-airfoil theory for a plain flap of chord ratio E (Glauert 1926):
# theta_f = arccos(1 - 2 (1 - E)); the vortex-sheet series has a closed form
# for the flap term, integrated numerically here for the hinge moment.
N_THETA = 20000


def thin_airfoil_flap(E, n=N_THETA):
    """Returns dict(cl_a, cl_d, ch_a, ch_d, cm_d) for flap chord ratio E:
    cl per rad of alpha and delta; hinge-moment coefficient per rad of alpha
    and delta on (flap chord)^2 x q; positive C_h tends to deflect the flap
    trailing edge DOWN, so both are negative (restoring)."""
    x_h = 1.0 - E
    th_f = math.acos(1.0 - 2.0 * x_h)      # theta at the hinge
    # integrate over the flap: theta from th_f to pi, midpoint rule
    d = (math.pi - th_f) / n
    ch_a = 0.0
    ch_d = 0.0
    cm_d = 0.0
    for i in range(n):
        th = th_f + d * (i + 0.5)
        x = 0.5 * (1 - math.cos(th))
        dx = 0.5 * math.sin(th) * d
        cp_a = 4 * (1 + math.cos(th)) / math.sin(th)                 # per rad alpha
        term_log = math.log(math.sin(0.5 * (th + th_f)) / math.sin(0.5 * abs(th - th_f)))
        cp_d = 4 * (((math.pi - th_f) / math.pi) * (1 + math.cos(th)) / math.sin(th)
                    + term_log / math.pi)                             # per rad delta
        ch_a -= cp_a * (x - x_h) * dx
        ch_d -= cp_d * (x - x_h) * dx
    ch_a /= E * E
    ch_d /= E * E
    # whole-chord integrals for the lift check
    dd = math.pi / n
    cl_d = 0.0
    for i in range(n):
        th = dd * (i + 0.5)
        dx = 0.5 * math.sin(th) * dd
        term_log = math.log(math.sin(0.5 * (th + th_f)) / math.sin(0.5 * abs(th - th_f)))
        cp_d = 4 * (((math.pi - th_f) / math.pi) * (1 + math.cos(th)) / math.sin(th) + term_log / math.pi)
        cl_d += cp_d * dx
        cm_d -= cp_d * (0.5 * (1 - math.cos(th)) - 0.25) * dx
    cl_d_closed = 2 * (math.pi - th_f) + 2 * math.sin(th_f)
    return dict(E=E, theta_f=th_f, cl_a=2 * math.pi, cl_d=cl_d, cl_d_closed=cl_d_closed,
                ch_a=ch_a, ch_d=ch_d, cm_d=cm_d, tau=cl_d / (2 * math.pi))


TAF_AIL = thin_airfoil_flap(pd.FRAC_AILERON_C)
TAF_ELEV = thin_airfoil_flap(pd.FRAC_ELEVATOR_C)
TAF_RUDD = thin_airfoil_flap(pd.FRAC_RUDDER_C)
CH_VISCOUS_BAND = (0.60, 0.80)   # measured/theory for sealed plain flaps —
#                                  Abbott & von Doenhoff ch. 8; theory is the
#                                  sizing case, the band is what a bench will show


def aileron_geometry():
    """Per side: area, mean flap chord, span."""
    y1 = (1 - pd.FRAC_AILERON_B) * B_SPAN / 2
    y2 = B_SPAN / 2
    n = 200
    S_a, cf2 = 0.0, 0.0
    for i in range(n):
        y = y1 + (y2 - y1) * (i + 0.5) / n
        c = chord(y)
        cf = pd.FRAC_AILERON_C * c
        S_a += cf * (y2 - y1) / n
        cf2 += cf * cf * (y2 - y1) / n       # int c_f^2 dy: the hinge moment integrand
    return dict(S=S_a, span=y2 - y1, cf_mean=S_a / (y2 - y1), int_cf2=cf2)


AIL_GEO = aileron_geometry()
ELEV_GEO = dict(S=pd.FRAC_ELEVATOR_C * pd.S_HT, span=pd.B_HT, cf_mean=pd.FRAC_ELEVATOR_C * pd.C_HT,
                int_cf2=(pd.FRAC_ELEVATOR_C * pd.C_HT) ** 2 * pd.B_HT)
RUDD_GEO = dict(S=pd.FRAC_RUDDER_C * pd.S_VT, span=pd.B_VT, cf_mean=pd.FRAC_RUDDER_C * pd.C_VT,
                int_cf2=(pd.FRAC_RUDDER_C * pd.C_VT) ** 2 * pd.B_VT)     # per fin
SURFACES = [
    # name, geometry, thin-airfoil set, max deflection (layer 2), count of servos
    ("aileron (per side)", AIL_GEO, TAF_AIL, sd.DA_MAX, 2),
    ("elevator (one surface)", ELEV_GEO, TAF_ELEV, sd.DE_MAX, 1),
    ("rudder (per fin)", RUDD_GEO, TAF_RUDD, sd.DR_MAX, 2),
]


def hinge_moment(geo, taf, delta_deg, alpha_rad, V_eas, rho=RHO_SL):
    """Nm on one surface: q x int c_f^2 dy x (C_h_a alpha + C_h_d delta), the
    two terms ADDED in magnitude (the sizing convention: the surface driven
    against its own alpha load)."""
    q = 0.5 * rho * V_eas * V_eas
    return q * geo["int_cf2"] * (abs(taf["ch_a"]) * abs(alpha_rad) + abs(taf["ch_d"]) * abs(delta_deg) * DEG)


def surface_alpha_cases():
    """The local alpha each surface can see, capped by its section stall."""
    a_w, a_t = pd.wing_lift_slope(), pd.tail_lift_slope()
    a_v = fin_lift_slope()
    # wing at CLmax (the aileron sees the wing's alpha)
    al_wing = CLMAX / a_w
    # tail: trim at V_D on the most-forward fit plus the V_D gust, capped at its stall
    de_VD = None
    al_tail_trim = 0.0
    for name, mm, xx, f, zz in CG_CASES:
        CL_w, CL_t, de, al = sd.trim(f, V=V_D, m=mm)
        al_tail_trim = max(al_tail_trim, abs(CL_t) / a_t)
    gust_VD = sd.UDE_VD / V_D
    gust_VC = sd.UDE_VC / V_CMAX
    al_tail = min(al_tail_trim + gust_VD, CLMAX_TAIL / a_t)
    al_tail_VC = min(al_tail_trim + gust_VC, CLMAX_TAIL / a_t)
    # fin: lateral gust at V_Cmax / crosswind sideslip, capped at the fin's stall
    beta_VC = min(sd.UDE_VC / V_CMAX, CLMAX_TAIL / a_v)
    beta_VD = min(sd.UDE_VD / V_D, CLMAX_TAIL / a_v)
    return dict(al_wing=al_wing, al_tail=al_tail, al_tail_VC=al_tail_VC, al_tail_trim=al_tail_trim,
                beta_VC=beta_VC, beta_VD=beta_VD)


ALPHA_CASES = surface_alpha_cases()


def hinge_cases():
    """Design hinge moment per surface: the larger of (V_D, gust at V_D, full
    deflection) and (V_Cmax, gust at V_C, full deflection)."""
    out = []
    a = ALPHA_CASES
    for name, geo, taf, dmax, n_srv in SURFACES:
        if name.startswith("aileron"):
            al_D, al_C = a["al_wing"], a["al_wing"]
        elif name.startswith("elevator"):
            al_D, al_C = a["al_tail"], a["al_tail_VC"]
        else:
            al_D, al_C = a["beta_VD"], a["beta_VC"]
        hm_D = hinge_moment(geo, taf, dmax, al_D, V_D)
        hm_C = hinge_moment(geo, taf, dmax, al_C, V_CMAX)
        hm_D_delta_only = hinge_moment(geo, taf, dmax, 0.0, V_D)
        hm = max(hm_D, hm_C)
        out.append(dict(name=name, geo=geo, taf=taf, dmax=dmax, n_srv=n_srv, hm_VD=hm_D, hm_VC=hm_C,
                        hm=hm, hm_delta_only=hm_D_delta_only, governing="V_D" if hm_D >= hm_C else "V_Cmax",
                        alpha_D=al_D, alpha_C=al_C))
    return out


HINGE = hinge_cases()

# ─────────────────────────────────────────────────────────────── servos
LINKAGE_RATIO = 1.0      # surface horn radius / servo arm radius — ASSUMED 1:1
#                          (a 1.5:1 horn halves the torque and halves the rate)
SF_ACTUATOR = 1.5        # servo stall torque / design hinge moment — ASSUMED;
#                          holds the surface at the design case with the gearbox
#                          and the -40 C grease in hand
ETA_SERVO = 0.35         # electrical -> mechanical at part load, geared DC — ASSUMED
V_SERVO_BUS = 8.0        # V, an HV servo bus off a BEC — `sys` owns the BEC
# The class table: (label, mass kg, stall torque Nm, s per 60 deg, peak W, idle W)
# Class figures for hobby/UAV HV digital servos at 8 V — ASSUMED, no unit tested
SERVO_CLASSES = [
    ("micro digital, 9 g",            0.009, 0.18, 0.09,  2.0, 0.10),
    ("mini HV digital, 21 g",         0.021, 0.45, 0.10,  4.0, 0.15),
    ("standard HV coreless, 60 g",    0.060, 2.40, 0.12, 12.0, 0.25),
    ("standard HV brushless, 70 g",   0.070, 3.50, 0.10, 25.0, 0.30),
    ("UAV industrial, 90 g",          0.090, 4.60, 0.13, 15.0, 0.40),
    ("UAV industrial, 150 g",         0.150, 9.00, 0.20, 30.0, 0.60),
    ("UAV industrial, 200 g",         0.200, 14.0, 0.20, 40.0, 0.80),   # added in
    #  re-baseline 2 pass 2: the 7.5 m wing's aileron outgrew the 150 g class
]
LINKAGE_MASS_EACH = 0.020    # kg, horn, pushrod, clevises, bracket per surface — ASSUMED
SERVO_T_MIN_CLASS = -20.0    # C, the operating floor most hobby servos publish —
#                              class figure; the envelope is -40 C (R-DYN-SERVO-T)


def rate_requirements():
    """Surface rate from the modes: the aileron reaches full throw within one
    roll-mode time constant (the roll mode of this wing is faster
    than any servo in the table, so the servo IS the roll-response limiter and the rule is
    written at tau_R, not a fraction of it); the elevator within a quarter
    short-period at 1.2 Vs; the rudder within a quarter dutch-roll period."""
    M12 = MODES[0][2]
    t_roll = 1.0 * M12["lat"]["roll"]["tau"]
    t_sp = 0.25 * M12["long"]["sp"]["period"]
    t_dr = 0.25 * M12["lat"]["dr"]["period"]
    return {"aileron (per side)": (sd.DA_MAX / t_roll, t_roll),
            "elevator (one surface)": (sd.DE_MAX / t_sp, t_sp),
            "rudder (per fin)": (sd.DR_MAX / t_dr, t_dr)}


RATE_REQ = rate_requirements()


def pick_servo(torque_req, rate_req_deg_s):
    """Lightest class whose stall torque covers the requirement and whose
    no-load rate covers the rate requirement."""
    for cls in SERVO_CLASSES:
        label, m, T, t60, Ppk, Pidle = cls
        if T >= torque_req and (60.0 / t60) >= rate_req_deg_s:
            return cls
    return None


def actuation():
    picks = []
    for h in HINGE:
        T_req = h["hm"] / LINKAGE_RATIO * SF_ACTUATOR
        rate_req, t_req = RATE_REQ[h["name"]]
        cls = pick_servo(T_req, rate_req * LINKAGE_RATIO)
        picks.append(dict(surface=h["name"], hm=h["hm"], T_req=T_req, rate_req=rate_req, t_req=t_req,
                          servo=cls, n=h["n_srv"]))
    m_servos = sum(p["servo"][1] * p["n"] for p in picks if p["servo"])
    n_srv = sum(p["n"] for p in picks)
    m_link = LINKAGE_MASS_EACH * n_srv
    return picks, m_servos, m_link, n_srv


ACT_PICKS, M_SERVOS, M_LINKAGES, N_SERVOS = actuation()
ACTUATION_MASS = M_SERVOS + M_LINKAGES
ACTUATION_MASS_DELTA = ACTUATION_MASS - pd.SERVO_MASS    # against layer 1's row


def actuation_power(sigma=SIGMA_TURB_MODERATE, f_ap=2.0):
    """Average and peak actuation power. Average: idle + the mechanical work
    of holding the surfaces against turbulence at cruise, with the autopilot
    commanding the quasi-static cancelling deflection below its bandwidth
    f_ap (Hz, ASSUMED; `fcs`). Peak: every servo at its peak draw at once."""
    t = TURB_CRUISE
    ws, V = t["ws"], t["V"]
    wc = 2 * math.pi * f_ap
    d, dl = M_CRUISE["dl"], M_CRUISE["dlat"]
    q_cr = d["q"]
    # gust alpha and its rate below the autopilot bandwidth
    Sw = [dryden_w(w, V, sigma) for w in ws]
    filt = [1 / (1 + (w / wc) ** 2) for w in ws]
    ag2 = _integrate(ws, [s * f for s, f in zip(Sw, filt)]) / (V * V)
    agd2 = _integrate(ws, [s * f * w * w for s, f, w in zip(Sw, filt, ws)]) / (V * V)
    de_rms = abs(d["Cm_a"] / d["Cm_de"]) * math.sqrt(ag2)
    ded_rms = abs(d["Cm_a"] / d["Cm_de"]) * math.sqrt(agd2)
    # lateral: beta_g and p_g -> aileron and rudder
    Sv = t["Sv"]
    Sp = t["Sp"]
    bg2 = _integrate(ws, [s * f for s, f in zip(Sv, filt)])
    bgd2 = _integrate(ws, [s * f * w * w for s, f, w in zip(Sv, filt, ws)])
    pg2 = _integrate(ws, [s * f for s, f in zip(Sp, filt)])
    pgd2 = _integrate(ws, [s * f * w * w for s, f, w in zip(Sp, filt, ws)])
    b2V = B_SPAN / (2 * V)
    da_rms = math.sqrt((dl["Cl_b"] / dl["Cl_da"]) ** 2 * bg2 + (dl["Cl_p"] * b2V / dl["Cl_da"]) ** 2 * pg2)
    dad_rms = math.sqrt((dl["Cl_b"] / dl["Cl_da"]) ** 2 * bgd2 + (dl["Cl_p"] * b2V / dl["Cl_da"]) ** 2 * pgd2)
    dr_rms = abs(dl["Cn_b"] / dl["Cn_dr"]) * math.sqrt(bg2)
    drd_rms = abs(dl["Cn_b"] / dl["Cn_dr"]) * math.sqrt(bgd2)
    rows = []
    P_avg = 0.0
    for p, (drms, ddot) in zip(ACT_PICKS, ((da_rms, dad_rms), (de_rms, ded_rms), (dr_rms, drd_rms))):
        h = next(x for x in HINGE if x["name"] == p["surface"])
        hm_rms = q_cr * h["geo"]["int_cf2"] * abs(h["taf"]["ch_d"]) * drms
        P_mech = hm_rms * ddot / LINKAGE_RATIO
        P_el = P_mech / ETA_SERVO + p["servo"][5]
        rows.append(dict(surface=p["surface"], d_rms_deg=drms / DEG, ddot_rms_deg=ddot / DEG,
                         hm_rms=hm_rms, P_mech=P_mech, P_el_each=P_el, n=p["n"]))
        P_avg += P_el * p["n"]
    P_peak = sum(p["servo"][4] * p["n"] for p in ACT_PICKS)
    P_idle = sum(p["servo"][5] * p["n"] for p in ACT_PICKS)
    return dict(rows=rows, P_avg=P_avg, P_peak=P_peak, P_idle=P_idle, f_ap=f_ap, sigma=sigma)


ACT_POWER = actuation_power()
ACTUATION_P_AVG_W = ACT_POWER["P_avg"]
ACTUATION_P_PEAK_W = ACT_POWER["P_peak"]


def actuation_report():
    print()
    print("=" * 78)
    print("6. ACTUATION — hinge moments, servos, mass and power")
    print("=" * 78)
    print(f"  thin-airfoil plain flap (Glauert), {N_THETA} stations; viscous band {CH_VISCOUS_BAND[0]:.2f}-{CH_VISCOUS_BAND[1]:.2f} of theory")
    print(f"  {'surface':24s}{'E':>5s}{'tau':>6s}{'cl_d':>7s}{'C_h_a':>8s}{'C_h_d':>8s}   per rad")
    for name, geo, taf, dmax, n in SURFACES:
        print(f"  {name:24s}{taf['E']:5.2f}{taf['tau']:6.3f}{taf['cl_d']:7.3f}{taf['ch_a']:8.4f}{taf['ch_d']:8.4f}")
    print(f"  (layer 2 uses tau_a {sd.TAU_A}, tau_e {TAU_E}, tau_r {TAU_R}: thin airfoil gives "
          f"{TAF_AIL['tau']:.2f} / {TAF_ELEV['tau']:.2f} / {TAF_RUDD['tau']:.2f} — layer 2's are the viscous values)")
    a = ALPHA_CASES
    print(f"  local alpha: wing at CLmax {a['al_wing']/DEG:.1f} deg; tail trim at V_D {a['al_tail_trim']/DEG:.1f} + gust "
          f"{sd.UDE_VD/V_D/DEG:.1f} -> {a['al_tail']/DEG:.1f} deg (capped at cl_max {CLMAX_TAIL}); fin gust at V_Cmax "
          f"{sd.UDE_VC/V_CMAX/DEG:.1f} -> capped {a['beta_VC']/DEG:.1f} deg")
    print()
    print(f"  {'surface':24s}{'S m^2':>7s}{'c_f m':>7s}{'d_max':>6s}{'HM@V_D':>8s}{'HM@V_Cmax':>10s}{'DESIGN':>8s}{'d only':>8s}  Nm")
    for h in HINGE:
        print(f"  {h['name']:24s}{h['geo']['S']:7.4f}{h['geo']['cf_mean']:7.4f}{h['dmax']:6.0f}{h['hm_VD']:8.3f}"
              f"{h['hm_VC']:10.3f}{h['hm']:8.3f}{h['hm_delta_only']:8.3f}  ({h['governing']})")
    print(f"  V^2 check: the aileron at V_D/2 gives {hinge_moment(AIL_GEO, TAF_AIL, sd.DA_MAX, a['al_wing'], V_D/2)/HINGE[0]['hm_VD']:.4f} "
          f"of the V_D value (0.25 by construction)")
    print(f"  structural: the hinge itself carries SF_HINGE {sd.SF_HINGE} (layer 2): aileron hinge ultimate "
          f"{HINGE[0]['hm']*sd.SF_HINGE:.2f} Nm — `lam`")
    print()
    print("  SURFACE RATES from the modes at 1.2 Vs SL (full throw in tau_R, T_sp/4, T_dr/4):")
    for k, (rate, tt) in RATE_REQ.items():
        print(f"    {k:24s}{rate:7.0f} deg/s ({tt:.3f} s to full throw) = {60/rate:.3f} s/60 deg")
    print()
    print(f"  SERVO SELECTION: linkage {LINKAGE_RATIO:.1f}:1, torque factor {SF_ACTUATOR}, class table (ASSUMED figures):")
    print(f"  {'surface':24s}{'T_req Nm':>9s}{'rate':>7s}   servo class                    {'kg':>6s}{'Nm':>6s}{'s/60':>6s}{'Wpk':>5s}{'n':>3s}")
    for p in ACT_PICKS:
        s = p["servo"]
        print(f"  {p['surface']:24s}{p['T_req']:9.3f}{p['rate_req']:7.0f}   {s[0]:30s}{s[1]:6.3f}{s[2]:6.2f}{s[3]:6.2f}{s[4]:5.0f}{p['n']:3d}")
    print(f"  servos {M_SERVOS:.3f} kg + linkages {N_SERVOS} x {LINKAGE_MASS_EACH*1000:.0f} g = {M_LINKAGES:.3f} kg -> "
          f"ACTUATION {ACTUATION_MASS:.3f} kg")
    print(f"  layer 1 row 'servos + linkages' {pd.SERVO_MASS:.2f} kg -> delta {ACTUATION_MASS_DELTA:+.3f} kg "
          f"({'lighter' if ACTUATION_MASS_DELTA < 0 else 'HEAVIER'}); `mass` composes it")
    ap = ACT_POWER
    print()
    print(f"  ACTUATION POWER (for `sys`): autopilot bandwidth {ap['f_ap']:.1f} Hz (ASSUMED, `fcs`), moderate turbulence, "
          f"servo eta {ETA_SERVO}")
    print(f"  {'surface':24s}{'d_rms':>7s}{'ddot_rms':>9s}{'HM_rms':>8s}{'P_mech':>8s}{'P_el each':>10s}")
    for r in ap["rows"]:
        print(f"  {r['surface']:24s}{r['d_rms_deg']:7.2f}{r['ddot_rms_deg']:9.1f}{r['hm_rms']:8.4f}{r['P_mech']:8.3f}{r['P_el_each']:10.2f}   deg, deg/s, Nm, W")
    print(f"  average {ACTUATION_P_AVG_W:.1f} W (idle alone {ap['P_idle']:.1f} W; layer 1's hotel row carries 'servo quiescent + BMS + "
          f"telemetry' at {pd.HOTEL_ITEMS[5][1]:.0f} W)")
    print(f"  peak {ACTUATION_P_PEAK_W:.0f} W with every servo at its peak draw at once — the BEC sizing case at {V_SERVO_BUS:.0f} V "
          f"= {ACTUATION_P_PEAK_W/V_SERVO_BUS:.1f} A")
    print(f"  R-DYN-SERVO-T: the class table's published floor is {SERVO_T_MIN_CLASS:.0f} C against a {pd.T_AMB_MIN:.0f} C envelope;")
    print(f"  acceptance: each selected servo holds >= {SF_ACTUATOR:.1f} x its design hinge moment and reaches 60 deg in <= 1.5 x")
    print(f"  its class figure (aileron {1.5*ACT_PICKS[0]['servo'][3]:.2f} s) at {pd.T_AMB_MIN:.0f} C after a 2 h soak, or the wing servos get the heater film (`env`).")
    print(f"  R-DYN-HM-1: the aileron hinge moment shall be measured on the built wing at V_D (bench, loaded")
    print(f"  span) and fall inside {CH_VISCOUS_BAND[0]:.0%}-{100:.0f}% of {HINGE[0]['hm']:.2f} Nm.")


# ════════════════════════════════════════ RE-BASELINE 2: CONVERGENCE WITH LAYER 1
# Layer 1 now carries two of this file's v1 outputs as CITED snapshots: the
# tail-row centroid (pd.TAIL_ROW_ARM_FRAC of L_TAIL aft of the wing c/4) and
# the actuation mass (pd.SERVO_MASS). Both are re-derived here on the new
# statement; a difference inside the stated tolerance is CONVERGENCE, outside
# it is a finding for `mass`. The tolerances are decisions, ASSUMED:
TOL_TAIL_ROW_X = 0.025       # m on the tail-row centroid: 25 mm moves the CG by
#                              well under 0.1% MAC on this aircraft (printed)
TOL_SERVO_FRAC = 0.10        # of pd.SERVO_MASS: a servo class step is ~+/-50%
TOL_CG_SHIFT_MAC = 0.005     # of MAC between the element CG and layer 1's row CG
_TAIL_NAMES = ("boom", "h-tail plate", "fin plate")
_SERVO_NAMES = ("aileron servo", "rudder servo", "elevator servo")


def tail_row_centroid():
    """x of the distributed tail row (booms + surfaces) on the full fit, and
    layer 1's station for the same row."""
    els = inertia_elements()
    m = sum(e[1] for e in els if e[0] in _TAIL_NAMES)
    x = sum(e[1] * e[2] for e in els if e[0] in _TAIL_NAMES) / m
    row = next(r for r in pd.MASS_ITEMS if r[0].startswith("tail booms"))
    return dict(m=m, x=x, x_pd=row[2], m_pd=row[1],
                arm_frac=(x - pd.X_QC_MAC) / pd.L_TAIL)


def actuation_stations():
    """[(name, kg, x, z)] of the SELECTED servos and linkages, at the stations
    inertia_elements() uses for layer 1's servo row (per side where paired)."""
    st = {"aileron (per side)": (pd.X_SERVO_WING, pd.Z_WING),
          "elevator (one surface)": (pd.X_HINGE_ELEV - 0.10, pd.Z_TAIL),
          "rudder (per fin)": (pd.X_HINGE_RUDD - 0.10, Z_BOOM)}
    return [(p["surface"], p["n"] * (p["servo"][1] + LINKAGE_MASS_EACH)) + st[p["surface"]]
            for p in ACT_PICKS]


def cg_with_actuation(fit_kw):
    """The element CG of a fit with layer 1's servo row replaced by this
    file's selected servos and linkages: (m, x, cg_frac)."""
    els = inertia_elements(**fit_kw)
    keep = [e for e in els if e[0] not in _SERVO_NAMES]
    m = sum(e[1] for e in keep)
    mx = sum(e[1] * e[2] for e in keep)
    for _, mm, x, _z in actuation_stations():
        m += mm
        mx += mm * x
    return m, mx / m, pd.cg_frac(mx / m)


def convergence():
    x_np = pd.neutral_point()[0]
    tr = tail_row_centroid()
    worst_row = max(tt["cg_frac_l1"] for _, tt in INERTIA_BY_FIT)
    worst_el = max(tt["cg_frac"] for _, tt in INERTIA_BY_FIT)
    worst_act = max(cg_with_actuation(kw)[2] for _, kw in FIT_KW)
    dm_tail = tr["m"] - tr["m_pd"]
    return dict(
        tail=tr, tail_dx=tr["x"] - tr["x_pd"],
        tail_ok=abs(tr["x"] - tr["x_pd"]) <= TOL_TAIL_ROW_X,
        tail_cg_mac=tr["m"] * (tr["x"] - tr["x_pd"]) / (MTOW * MAC),
        tail_dm=dm_tail,
        servo=ACTUATION_MASS, servo_pd=pd.SERVO_MASS, servo_d=ACTUATION_MASS_DELTA,
        servo_ok=abs(ACTUATION_MASS_DELTA) <= TOL_SERVO_FRAC * pd.SERVO_MASS,
        cg_shift=INERTIA_FULL["cg_shift_mac"],
        cg_ok=abs(INERTIA_FULL["cg_shift_mac"]) <= TOL_CG_SHIFT_MAC,
        x_np=x_np, sm_row=x_np - worst_row, sm_el=x_np - worst_el, sm_act=x_np - worst_act)


CONV = convergence()
TAIL_ROW_X_DYN = CONV["tail"]["x"]                  # m, the distributed tail-row centroid
TAIL_ROW_ARM_FRAC_DYN = CONV["tail"]["arm_frac"]    # vs pd.TAIL_ROW_ARM_FRAC
SM_AFT_DISTRIBUTED = CONV["sm_el"]                  # aft SM on the element CG, layer 1's servos
SM_AFT_WITH_ACTUATION = CONV["sm_act"]              # ... with this file's servos in place


def convergence_report():
    c = CONV
    tr = c["tail"]
    print()
    print("=" * 78)
    print("RE-BASELINE 2 CONVERGENCE — this file's figures vs the snapshots layer 1 now carries")
    print("=" * 78)

    def verdict(ok):
        return "CONVERGED" if ok else "OUTSIDE — finding"

    print(f"  {'figure':38s}{'dyn':>10s}{'pd':>10s}{'delta':>10s}{'tol':>9s}  verdict")
    print(f"  {'tail-row centroid x (m)':38s}{tr['x']:10.3f}{tr['x_pd']:10.3f}{c['tail_dx']:+10.3f}"
          f"{TOL_TAIL_ROW_X:9.3f}  {verdict(c['tail_ok'])}")
    print(f"  {'  as TAIL_ROW_ARM_FRAC of L_TAIL':38s}{tr['arm_frac']:10.3f}{pd.TAIL_ROW_ARM_FRAC:10.3f}"
          f"{tr['arm_frac'] - pd.TAIL_ROW_ARM_FRAC:+10.3f}")
    print(f"  {'servos + linkages (kg)':38s}{c['servo']:10.3f}{c['servo_pd']:10.3f}{c['servo_d']:+10.3f}"
          f"{TOL_SERVO_FRAC * pd.SERVO_MASS:9.3f}  {verdict(c['servo_ok'])}")
    print(f"  {'element CG - row CG, full fit (%MAC)':38s}{INERTIA_FULL['cg_frac']:10.2%}{INERTIA_FULL['cg_frac_l1']:10.2%}"
          f"{c['cg_shift']:+10.2%}{TOL_CG_SHIFT_MAC:9.1%}  {verdict(c['cg_ok'])}")
    print(f"  the tail row's {tr['m']:.3f} kg is layer 1's {tr['m_pd']:.3f} kg ({c['tail_dm']:+.1e} kg); its centroid "
          f"difference moves the CG {c['tail_cg_mac']:+.3%} MAC")
    print()
    print(f"  AFT STATIC MARGIN, most-aft fit, x_np {c['x_np']:.2%} MAC (layer 1), gate {pd.SM_GATE:.0%}, "
          f"layer 1's design target {pd.SM_GATE + pd.SM_DESIGN_MARGIN:.0%}:")
    for lbl, sm in (("on layer 1's row CG", c["sm_row"]),
                    ("on this file's element CG (layer 1's servo row)", c["sm_el"]),
                    ("... with this file's servos + linkages in place", c["sm_act"])):
        print(f"    {lbl:50s}{sm:8.2%}  -> {'MET' if sm >= pd.SM_GATE else 'FAILED'} "
              f"({sm - pd.SM_GATE:+.2%} on the gate)")
    for name, tt in INERTIA_BY_FIT:
        print(f"    {name[:48]:50s} CG {tt['cg_frac_l1']:.2%} -> {tt['cg_frac']:.2%}")
    print(f"  the element CG differs from the row CG because the servos sit at their surfaces (layer 1 lumps")
    print(f"  them halfway to the tail) and the wing strips carry the chord-weighted 42% line, not the MAC's.")


def upstream_report():
    c = CONV
    print()
    print("=" * 78)
    print("UPSTREAM FINDING")
    print("=" * 78)
    k = 0
    if not c["tail_ok"]:
        k += 1
        print(f"  {k}. fischer26e_pd.py TAIL_ROW_ARM_FRAC = {pd.TAIL_ROW_ARM_FRAC:.3f}: the distributed row sits at "
              f"{c['tail']['arm_frac']:.3f} L_TAIL ({TAIL_ROW_X_DYN:.3f} m, {c['tail_dx']:+.3f} m).")
    if not c["servo_ok"]:
        k += 1
        print(f"  {k}. fischer26e_pd.py SERVO_MASS = {pd.SERVO_MASS:.2f} kg (v1 snapshot of this file): on the new aircraft the")
        print(f"     hinge moments at V_D select {sum(p['n'] for p in ACT_PICKS)} servos: "
              f"{', '.join(p['surface'].split()[0] + ' ' + p['servo'][0].split(',')[-1].strip() + ' x' + str(p['n']) for p in ACT_PICKS)};")
        print(f"     corrected: SERVO_MASS {ACTUATION_MASS:.3f} kg ({ACTUATION_MASS_DELTA:+.3f}). The extra mass sits at the")
        print(f"     surfaces and moves the most-aft fit's SM {c['sm_act'] - c['sm_el']:+.2%} MAC (to {c['sm_act']:.2%}).")
    if not c["cg_ok"]:
        k += 1
        print(f"  {k}. fischer26e_pd.py mass_items() servo row station: the element CG is {c['cg_shift']:+.2%} MAC from the row CG.")
    po = POWER_ON["rail exit, full power"]
    if po["ss"]["in_wash"]:
        k += 1
        print(f"  {k}. fischer26e_pd.py ETA_TAIL = {ETA_TAIL:.2f} 'OUT of the prop wash' (v1 cross-audit A-39): on layer 1's own")
        print(f"     Z_TAIL the h-tail is {po['ss']['dz']*1000:.0f} mm above the thrust line inside a {po['ss']['R_w']*1000:.0f} mm "
              f"full-power wake; power-on eta_t up to {po['ss']['eta_on']:.2f}")
        print(f"     at rail exit (upper bound). The power-off value stands for stability; the trim step is R-DYN-4's.")
    if k == 0:
        print("  none: every re-derived figure converges on layer 1's snapshot.")
    print(f"  No layer-1 file was edited; `mass` composes these rows.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW is layer 1's, not retyped")
    # 1. inertia
    t = INERTIA_FULL
    ok(abs(t["m"] - MTOW) < 1e-9, "the inertia elements sum to MTOW")
    ok(abs(t["x_cg_l1"] - pd.statement()[1]) < 1e-9 and abs(t["z_cg_l1"] - pd.statement()[2]) < 1e-9,
       "layer 1's CG is carried through unchanged")
    ok(abs(t["cg_shift_mac"]) < 0.06, "the distributed-element CG is within 6% MAC of layer 1's row CG "
       "(the shift is published as an UPSTREAM FINDING)")
    ok(abs(t["y_cg"]) < 1e-12 and abs(t["Ixy"]) < 1e-9 and abs(t["Iyz"]) < 1e-9, "lateral symmetry")
    for name, tt in INERTIA_BY_FIT:
        ok(tt["Ixx"] > 0 and tt["Iyy"] > 0 and tt["Izz"] > 0, f"inertias positive ({name})")
        ok(tt["Ixx"] + tt["Iyy"] >= tt["Izz"] - 1e-9, f"triangle inequality I_xx + I_yy >= I_zz ({name})")
        ok(tt["Iyy"] + tt["Izz"] >= tt["Ixx"] - 1e-9 and tt["Ixx"] + tt["Izz"] >= tt["Iyy"] - 1e-9,
           f"triangle inequality, other pairs ({name})")
        ok(abs(tt["Ixz"]) < math.sqrt(tt["Ixx"] * tt["Izz"]), f"|I_xz| < sqrt(I_xx I_zz) ({name})")
    # limiting cases: a rod's own inertia; a point at the CG adds nothing
    ok(abs(_rod_own(2.0, 3.0) - 1.5) < 1e-12, "rod inertia closed form")
    ok(_block_own(1.0, 0.0, 0.0, 0.0) == (0.0, 0.0, 0.0), "zero-size block has no own inertia")
    ok(INERTIA_BY_FIT[2][1]["Ixx"] < INERTIA_BY_FIT[0][1]["Ixx"], "removing the wing masts lowers I_xx")
    ok(INERTIA_BY_FIT[1][1]["Iyy"] < INERTIA_BY_FIT[0][1]["Iyy"], "a lighter nose gimbal lowers I_yy")
    # 2. derivative signs
    d = M_CRUISE["dl"]
    ok(d["CL_a"] > 0 and d["Cm_a"] < 0 and d["Cm_q"] < 0 and d["Cm_ad"] < 0 and d["Cm_de"] < 0,
       "longitudinal signs")
    ok(abs(d["Cm_a"] + pd.wing_lift_slope() * (pd.neutral_point()[0] - d["cg"])) < 1e-12,
       "C_m_alpha IS layer 2's static margin times a_w")
    dl = M_CRUISE["dlat"]
    ok(dl["Cn_b"] > 0 and dl["Cl_b"] < 0 and dl["Cy_b"] < 0 and dl["Cl_p"] < 0 and dl["Cn_r"] < 0,
       "lateral signs")
    ok(dl["Cl_r"] > 0 and dl["Cn_p"] < 0 and dl["Cn_dr"] > 0 and dl["Cl_da"] > 0 and dl["Cn_da"] < 0,
       "lateral cross-derivative and control signs")
    ok(CLB_WING_POS_POTENTIAL < 0 and CLB_DIHEDRAL < 0, "high wing and dihedral both stabilising in roll")
    ok(abs(CLB_WING_POS_DATCOM / CLB_WING_POS_POTENTIAL - 1) < 0.25,
       "the potential-flow high-wing term agrees with DATCOM's closed form to 25%")
    ok(abs(4 * I2_PLANFORM / 0.25 - 1) < 0.25, "strip C_l_r/C_L near the handbook C_L/4")
    # 3. modes: eigenvalue residuals and the closed forms
    for i in range(len(FIT_KW)):
        for j in range(3):
            M = MODES[i][j]
            for z in M["eig_long"]:
                ok(abs(det_complex(M["A"], z)) < 1e-6 * max(1.0, abs(z) ** 4), "longitudinal eigenvalue residual")
            for z in M["eig_lat"]:
                ok(abs(det_complex(M["Al"], z)) < 1e-6 * max(1.0, abs(z) ** 4), "lateral eigenvalue residual")
            ok(abs(sum(M["eig_long"]).real - trace(M["A"])) < 1e-6, "sum of eigenvalues = trace (long)")
            ok(abs(sum(M["eig_lat"]).real - trace(M["Al"])) < 1e-6, "sum of eigenvalues = trace (lat)")
            ok("sp" in M["long"] and M["long"]["sp"]["stable"], "short period exists and is stable")
            ok("dr" in M["lat"] and "roll" in M["lat"], "dutch roll and roll mode exist")
    M = M_CRUISE
    ok(abs(M["long"]["sp"]["wn"] / M["sp_approx"][0] - 1) < 0.05,
       f"short-period frequency within 5% of the closed form ({M['long']['sp']['wn']:.3f} vs {M['sp_approx'][0]:.3f})")
    ok(abs(M["long"]["sp"]["zeta"] / M["sp_approx"][1] - 1) < 0.10,
       f"short-period damping within 10% of the closed form ({M['long']['sp']['zeta']:.3f} vs {M['sp_approx'][1]:.3f})")
    ok(abs(M["long"]["ph"]["wn"] / M["ph_approx"][0] - 1) < 0.25, "phugoid frequency within 25% of Lanchester")
    ok(abs(M["lat"]["dr"]["wn"] / M["dr_approx"][0] - 1) < 0.25, "dutch-roll frequency within 25% of its closed form")
    ok(abs(M["lat"]["roll"]["tau"] * M["dimlat"]["Lp_p"] + 1) < 0.30, "roll mode near -1/L_p")
    # CAP scales as 1/q at fixed geometry: not exactly, so check monotone with speed instead
    ok(MODES[0][2]["long"]["sp"]["wn"] < MODES[0][0]["long"]["sp"]["wn"] * math.sqrt(RHO_SL / RHO_CR) * (V_12VS_SL / V_CRUISE_TAS) * 1.5,
       "short period at 1.2 Vs is not faster than the dynamic-pressure scaling allows")
    # 4. pusher
    pc = power_pitch_coupling()
    ok(abs(pc["full power"]["Cm"]) > abs(pc["cruise thrust"]["Cm"]), "more thrust, more coupling")
    ok(pc["dCm_a_prop"] < 0, "a pusher disc aft of the CG is stabilising")
    # 5. turbulence: PSD normalisation and the residual limits
    ws = _omega_grid()
    ok(abs(_integrate(ws, [dryden_w(w, V_CRUISE_TAS, 1.0) for w in ws]) - 1.0) < 0.02,
       "Dryden w PSD integrates to sigma^2 on the grid")
    ok(abs(_integrate(ws, [dryden_u(w, V_CRUISE_TAS, 1.0) for w in ws]) - 1.0) < 0.02,
       "Dryden u PSD integrates to sigma^2 on the grid")
    t0 = turbulence_rates(M_CRUISE, 0.0)
    ok(t0["q_rms"] == 0.0 and t0["p_rms"] == 0.0, "no turbulence, no rates")
    t2 = turbulence_rates(M_CRUISE, 2 * SIGMA_TURB_MODERATE)
    ok(abs(t2["q_rms"] / TURB_CRUISE["q_rms"] - 2) < 1e-9, "rates linear in sigma")
    r_lo, a_lo = gimbal_residual(TURB_CRUISE, 1.0)
    r_hi, a_hi = gimbal_residual(TURB_CRUISE, 100.0)
    ok(a_hi < a_lo and r_hi < r_lo, "more gimbal bandwidth, less residual")
    ok(gimbal_residual(TURB_CRUISE, 1e-6)[0] <= TURB_CRUISE["q_rms"] * (1 + 1e-6), "zero bandwidth leaves the base rate")
    ok(abs(nadir_pan_rate(1.0, 0.0, 45.0) - 1.0) < 1e-12 and nadir_pan_rate(0.0, 1.0, 10.0) == 1.0,
       "pan-rate geometry limits")
    ok(F_C_REQ_MWIR < F_C_REQ_EO, "the coarser MWIR pixel needs less bandwidth")
    # 6. hinge moments: thin-airfoil limits and V^2
    ok(abs(TAF_AIL["cl_d"] / TAF_AIL["cl_d_closed"] - 1) < 2e-3, "flap lift reproduces Glauert's closed form")
    full = thin_airfoil_flap(1.0, n=4000)
    ok(abs(full["cl_d"] / (2 * math.pi) - 1) < 2e-3, "a full-chord flap is the whole airfoil: cl_d = 2 pi")
    ok(abs(full["ch_a"] / (-math.pi / 2) - 1) < 2e-3, "full-chord hinge at the LE: C_h_alpha = -pi/2 (c_m,LE)")
    ok(TAF_AIL["ch_d"] < 0 and TAF_AIL["ch_a"] < 0 and abs(TAF_ELEV["ch_d"]) > abs(TAF_AIL["ch_d"]),
       "hinge moments restoring; a bigger flap fraction has the larger C_h_d")
    ok(abs(hinge_moment(AIL_GEO, TAF_AIL, 10.0, 0.1, 20.0) / hinge_moment(AIL_GEO, TAF_AIL, 10.0, 0.1, 10.0) - 4) < 1e-12,
       "hinge moment scales with V^2")
    ok(hinge_moment(AIL_GEO, TAF_AIL, 10.0, 0.1, 0.0) == 0.0, "zero speed, zero hinge moment")
    ok(all(p["servo"] is not None for p in ACT_PICKS), "a servo class exists for every surface")
    ok(all(p["servo"][2] >= p["T_req"] for p in ACT_PICKS), "every servo covers its torque")
    ok(ACTUATION_MASS > 0 and ACTUATION_P_PEAK_W > ACTUATION_P_AVG_W > 0, "actuation mass and power sane")
    # 7. re-baseline 2: the convergence table is a computed branch, not a typed verdict
    c = CONV
    ok(abs(c["tail"]["m"] - c["tail"]["m_pd"]) < 1e-9, "the distributed tail row carries layer 1's row mass")
    ok(c["tail_ok"] == (abs(TAIL_ROW_X_DYN - c["tail"]["x_pd"]) <= TOL_TAIL_ROW_X), "tail verdict follows the numbers")
    ok(abs(c["tail"]["x_pd"] - (pd.X_QC_MAC + pd.TAIL_ROW_ARM_FRAC * pd.L_TAIL)) < 1e-9,
       "layer 1's tail row sits at X_QC_MAC + TAIL_ROW_ARM_FRAC L_TAIL")
    ok(c["servo_ok"] == (abs(ACTUATION_MASS - pd.SERVO_MASS) <= TOL_SERVO_FRAC * pd.SERVO_MASS),
       "servo verdict follows the numbers")
    ok(abs(c["sm_row"] - pd.static_margin_aft()) < 1e-9, "the row-CG aft margin IS layer 1's static_margin_aft()")
    m_a, x_a, f_a = cg_with_actuation({})
    ok(abs(m_a - (MTOW + ACTUATION_MASS_DELTA)) < 1e-9, "swapping the servo row adds exactly the actuation delta")
    mx_srv = sum(e[1] * e[2] for e in inertia_elements() if e[0] in _SERVO_NAMES)
    mx_act = sum(mm * x for _, mm, x, _z in actuation_stations())
    ok(abs(m_a * x_a - (MTOW * INERTIA_FULL["x_cg"] - mx_srv + mx_act)) < 1e-9,
       "the servo swap is a pure first-moment substitution")
    # 8. slipstream (A-39): limits of the actuator disc
    s0 = slipstream_at_tail(0.0, V_CRUISE_TAS, RHO_CR)
    ok(abs(s0["a"]) < 1e-12 and abs(s0["R_w"] - pd.PROP_D / 2) < 1e-12 and abs(s0["q_ratio"] - 1) < 1e-12,
       "zero thrust: no induced velocity, wake radius = disc radius, q ratio 1")
    ok(abs(s0["eta_on"] - ETA_TAIL) < 1e-12, "zero thrust leaves layer 1's eta_t")
    s1 = POWER_ON["rail exit, full power"]["ss"]
    ok(abs(2 * RHO_SL * math.pi * (pd.PROP_D / 2) ** 2 * s1["V"] ** 2 * s1["a"] * (1 + s1["a"]) - s1["T"]) < 1e-6 * s1["T"],
       "momentum theory reproduces the thrust")
    ok(s1["R_w"] < pd.PROP_D / 2 and s1["eta_on"] >= ETA_TAIL, "the wake contracts and only adds q")
    dl0 = long_derivs(V_CRUISE_TAS, RHO_CR)
    ok(abs(dl0["Cm_a"] - M_CRUISE["dl"]["Cm_a"]) < 1e-12 and abs(dl0["eta_t"] - ETA_TAIL) < 1e-15,
       "the default eta_t reproduces the power-off derivatives")
    ok(abs(long_derivs(V_CRUISE_TAS, RHO_CR, eta_t=ETA_TAIL)["x_np"] - pd.neutral_point()[0]) < 1e-12,
       "the eta_t neutral-point shift vanishes at layer 1's eta_t")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("Wing mass spanwise proportional to chord, uniform chordwise; booms at Z_WING; fins centred on Z_TAIL; "
     "pod a thin shell; pack the two-layer block; servo and mast y-stations",
     "the inertia distribution — a swing test (R-DYN-1) replaces it."),
    (f"K_WB_CMQ {K_WB_CMQ}, SIDEWASH_FIN {SIDEWASH_FIN}, ENDPLATE_FIN {ENDPLATE_FIN} (band only), K2K1 {K2K1_MUNK}, "
     f"POD_VOL_FILL {POD_VOL_FILL}, K_ADVERSE_YAW {K_ADVERSE_YAW}",
     "handbook factors on the derivatives; a lattice or a tunnel (R-DYN-2) moves them."),
    (f"CX_U_POWER {CX_U_POWER:.0f} (constant-power prop), TAU_E {TAU_E}, TAU_R {TAU_R}, CLMAX_TAIL {CLMAX_TAIL}",
     "the speed derivative model and the flap effectivenesses layer 2 uses inline."),
    (f"Z_THRUST {Z_THRUST} m, CN_ALPHA_PROP {CN_ALPHA_PROP}, MOTOR_BELL_R {MOTOR_BELL_R} m, bell fraction {MOTOR_BELL_FRAC}, "
     f"tractor eta_t {QRATIO_TRACTOR_TAIL}",
     "pusher and gyroscopic figures; `install` and `prop` own the motor and disc."),
    (f"SIGMA_TURB_MODERATE {SIGMA_TURB_MODERATE:.2f} m/s at {pd.CRUISE_ALT:,.0f} m, L {L_DRYDEN:.0f} m, open-loop airframe, no gust penetration lag",
     "the MIL-F-8785C Dryden case adopted as the design turbulence; `fcs` closes the loop."),
    (f"GIMBAL_F_C_CLASS {GIMBAL_F_C_CLASS:.0f} Hz, pan rate {GIMBAL_PAN_RATE_MAX:.0f} deg/s, MWIR {MWIR_PITCH_M*1e6:.0f} um / {MWIR_F_ID_M*1000:.0f} mm, "
     f"EO ID {EO_GSD_ID_M*100:.1f} cm/px, t_int {T_INT_MWIR*1e3:.0f}/{T_INT_EO*1e3:.0f} ms, {JITTER_FRAC_PX:.2f} px budget",
     "the gimbal loop and the sensor placeholders; `isr` owns the sensor, the turret vendor the loop."),
    (f"LINKAGE_RATIO {LINKAGE_RATIO}, SF_ACTUATOR {SF_ACTUATOR}, ETA_SERVO {ETA_SERVO}, servo class table, linkage {LINKAGE_MASS_EACH*1000:.0f} g each, "
     f"autopilot bandwidth {ACT_POWER['f_ap']:.0f} Hz, servo bus {V_SERVO_BUS:.0f} V",
     "actuation sizing constants; no servo bench-tested, none rated to -40 C (R-DYN-SERVO-T)."),
    (f"Viscous hinge-moment band {CH_VISCOUS_BAND[0]:.2f}-{CH_VISCOUS_BAND[1]:.2f} of thin-airfoil theory",
     "Abbott & von Doenhoff ch. 8; theory is the sizing case."),
    ("Slipstream at the tail: actuator-disc far wake, no mixing or swirl loss, tube undeflected by the wing, "
     "power-on eta_t = ETA_TAIL x (1 + f ((1+2a)^2 - 1))",
     "an UPPER bound on A-39; a power-on/off trim test (R-DYN-4) measures it."),
    (f"Convergence tolerances: tail row {TOL_TAIL_ROW_X*1000:.0f} mm, servos {TOL_SERVO_FRAC:.0%} of pd.SERVO_MASS, "
     f"CG shift {TOL_CG_SHIFT_MAC:.1%} MAC",
     "decisions on what counts as agreement with layer 1's snapshots."),
]


def requirements_report():
    print()
    print("=" * 78)
    print("REQUIREMENTS ISSUED BY THIS MODULE")
    print("=" * 78)
    t = TURB_CRUISE
    for r in (
        f"R-DYN-1      swing test: I_yy, I_zz within 10%, I_xx within 15% of section 1 (full fit {I_XX:.2f}/{I_YY:.2f}/{I_ZZ:.2f} kg m^2).",
        f"R-DYN-2      C_n_beta {CN_BETA:.4f} and C_l_beta {CL_BETA:.4f} identified in flight or tunnel to 25%; fin end-plating alone is a "
        f"{(lat_derivs(V_CRUISE_TAS, RHO_CR, endplate=ENDPLATE_FIN)['Cn_b']/CN_BETA-1):+.0%} band on C_n_beta.",
        f"R-DYN-3      yaw damper in `fcs`: closed-loop dutch-roll zeta >= {MIL_DR['B'][0][0]:.2f} at every fit/point (open loop {DR_ZETA:.3f} at cruise).",
        f"R-DYN-4      power-on/off trim test at rail-exit speed: the trim change < 2 deg of elevator on every fit (predicted "
        f"{max(abs(power_pitch_coupling(i)['full power']['de_deg']) for i in range(len(FIT_KW))) + abs(DE_TRIM_POWER_STEP_RAIL):.2f} deg "
        f"incl. the slipstream upper bound, eta_t on {ETA_TAIL_POWER_ON_RAIL:.2f}); measures A-39.",
        f"R-DYN-GIM-1  3-axis turret, OR mapping at <= 75 deg depression with a pan axis rated "
        f"{3*nadir_pan_rate(t['p_rms'], t['r_rms'], 75.0)/DEG:.0f} deg/s, OR closed-loop p_rms <= "
        f"{IFOV_EO*JITTER_FRAC_PX/T_INT_EO/DEG:.2f} deg/s (`isr`/`fcs`).",
        f"R-DYN-GIM-2  tilt loop rejects {t['q_rms']/DEG:.1f} deg/s RMS (section-5 PSD) to <= {JITTER_FRAC_PX*IFOV_EO*1e6:.1f} urad RMS: a "
        f"{F_C_REQ_EO:.0f} Hz type-2 crossover with the base rate entering 1:1 (MWIR {F_C_REQ_MWIR:.1f} Hz), on a rate table.",
        f"R-DYN-SERVO-T servos hold {SF_ACTUATOR:.1f} x design hinge moment and 60 deg in <= 1.5 x class time "
        f"(aileron {1.5*ACT_PICKS[0]['servo'][3]:.2f} s) at {pd.T_AMB_MIN:.0f} C after a 2 h soak (class floor {SERVO_T_MIN_CLASS:.0f} C).",
        f"R-DYN-HM-1   aileron hinge moment measured on the built wing at V_D: {CH_VISCOUS_BAND[0]:.0%}-100% of {HINGE[0]['hm']:.2f} Nm.",
    ):
        print(f"  {r}")


def main():
    inertia_report()
    derivatives_report()
    modes_report()
    spiral_report()
    pusher_report()
    gimbal_report()
    actuation_report()
    selfcheck()
    print()
    print("=" * 78)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 78)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    convergence_report()
    upstream_report()
    requirements_report()


if __name__ == "__main__":
    main()
