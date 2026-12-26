#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — FLIGHT CONTROL LAWS, MARGINS, TERRAIN-FOLLOWING, THE NOTCH, LAYER 3 (`fcs`)
=========================================================================================

The autopilot the 26E has to carry, analysed as a linear control system on the
airframe `dyn` built: the longitudinal and lateral-directional state-space at
the design cruise and at 1.2 Vs, the inner rate loops, the attitude loops and
the outer airspeed / altitude / track loops with stated sensor and actuator
lags, the gain and phase margins of every loop by frequency sweep against
MIL-F-9490D, the structural notch on `flutter`'s first modes and what it costs
in phase, terrain-following at 3,200 m AGL against the propulsion's climb
capability and the pack's energy, and the failure / reversion cases. Imports
layer 1 (`fischer26e_pd.py`) and layer 2 (`fischer26e_sd.py`) and never
redefines a number that exists there. Wave-2 module: it imports `dyn`,
`flutter`, `sys`, `env`, `isr` and `prop` with guarded imports and says in the
listing which it found; where a sibling is absent it carries a placeholder
marked ASSUMED.

RE-BASELINE 2 (2026-09-28)
--------------------------
Re-run on the re-baselined aircraft (pd/sd "rebaseline pd/sd", dyn/flutter/sys/
env/rec/prop/isr "rebaseline wave A"): heavier and larger, with a much larger roll inertia,
the wing and tail-heave modes now close together and low, sys's structural
crossover ceiling, env's R-ENV-7 icing speed floor, rec's upset deployment floor,
dyn's power-on tail at the rail exit. Two laws are published side by side: the
NOMINAL law (v1's rules re-run, what A-37 found) and the DESIGN LAW (fit schedule,
notch sets searched against the structural criterion over each mode's band,
inner gains capped at that ceiling, and a rate-only reversion that flies airspeed
on the elevator). The icing floor is an enforced envelope limit and a condition
of the margin tables; deployment is armed on rec's floor. Section RE-BASELINE 2
CONVERGENCE compares the figures this file shares with layer 1 and its siblings.

WHAT THIS IS
------------
A linear, frequency-domain autopilot analysis. The rigid-body state matrices are
`dyn`'s (its modes_at() for every fit and flight point), extended here with the
control columns built from `dyn`'s own control derivatives, the altitude and
heading kinematics, a lightly damped structural mode in each gyro path
(`flutter`'s frequencies, `sys`'s modal gain and damping), the sensor filters,
the computation-and-servo latency (`sys`), a second-order servo (`sys`'s class
bandwidth; `dyn`'s selected servo gives the slew rate that bounds its linear
range), the structural notch filters, and a cascaded controller: pitch rate ->
pitch attitude (PI) -> altitude; throttle -> airspeed (PI); roll rate -> bank
angle -> GNSS track; a washed-out yaw damper. Every block is a state-space
block, so the SAME matrices give (a) the closed-loop eigenvalues, by a
Hessenberg + shifted-QR solve written here, and (b) the broken-loop return
ratio at every loop-break point, by a Hessenberg solve at each frequency. The
margins in the table are read off those sweeps; the self-check re-closes each
broken loop algebraically and requires the same eigenvalues.

WHAT THIS IS NOT
----------------
Not a flight-control law that has flown, not a nonlinear simulation, not an
aeroservoelastic model. The gains come from stated loop-shaping rules
(bandwidth separation from the servo and the structure, successive loop
closure), not from an optimiser and not from a pilot; saturation, rate
limiting, integrator wind-up, mode switching and the estimator (EKF) are not
modelled — the estimator is represented by the lag it adds. The structural
mode in each gyro path is a single mode with an ASSUMED modal gain. The only
honest answer to "what are the margins" is a frequency sweep in flight or on a
hardware-in-the-loop bench: those are stated as REQUIREMENTS `R-FCS-<n>`.
No software exists; the assurance table in section 9 is an allocation, and
says so.

METHOD AND SOURCES
------------------
Margins: MIL-F-9490D (6 June 1975) §3.1.3.6, table III — 6 dB gain and 45 deg
phase margin on every loop, broken one at a time at the actuator input and at
each outer-loop command with the others closed; the structural-mode gain
margin of 8 dB `sys` states. Loop shaping by successive loop closure: Stevens,
Lewis & Johnson, *Aircraft Control and Simulation*, 3rd ed., ch. 4; Blakelock,
*Automatic Control of Aircraft and Missiles*, 2nd ed., ch. 2-3 (pitch and
altitude hold, bank and heading hold, yaw damper with washout). Delay by a
second-order Pade approximant. Notch: the standard second-order form, width
set to `flutter`'s published band. Turbulence: `dyn`'s Dryden spectra and gust
columns, here through the closed loop. Terrain-following: `prop`'s full-throttle
BEMT/motor point at cruise speed at each altitude (or layer 1's shaft-power
model if `prop` is absent), `prop`'s trim point for the Wh a metre of climb
costs, `isr`'s AGL error budget. Failures: `env`'s pitot icing and iced polar,
`sys`'s C2 range and pitot heater, layer 1's best-glide L/D. Assurance:
RTCA DO-178C (2011) §2.3 software levels A-E against the failure-condition
classes `sys`'s hazard objectives use. Linear algebra in `math`/`cmath` only:
Householder Hessenberg reduction, Parlett-Reinsch balancing, complex
single-shift QR with Givens rotations, O(n^2) Hessenberg solves. Anything
assumed rather than derived or cited is marked ASSUMED and listed at the end.
"""
import math
import cmath
import fischer26e_pd as pd
import fischer26e_sd as sd

# ─────────────────────────────────────────────── layer-3 siblings, guarded
try:                                   # the main input: state matrices, servos, gimbal
    import fischer26e_dyn as dyn
    HAVE_DYN = True
except Exception:                      # ImportError, or a sibling that fails to import
    dyn = None
    HAVE_DYN = False
try:                                   # first wing / tail modes and the published notch
    import fischer26e_flutter as flutter
    HAVE_FLUTTER = True
except Exception:
    flutter = None
    HAVE_FLUTTER = False
try:                                   # servo class, latency, ASE rules, C2 range
    import fischer26e_sys as sysm      # named sysm: `sys` is the stdlib module's name
    HAVE_SYS = True
except Exception:
    sysm = None
    HAVE_SYS = False
try:                                   # pitot icing, iced polar
    import fischer26e_env as env
    HAVE_ENV = True
except Exception:
    env = None
    HAVE_ENV = False
try:                                   # DEM / AGL error budget
    import fischer26e_isr as isr
    HAVE_ISR = True
except Exception:
    isr = None
    HAVE_ISR = False
try:                                   # climb capability at altitude, Wh per metre
    import fischer26e_prop as prop
    HAVE_PROP = True
except Exception:
    prop = None
    HAVE_PROP = False
try:                                   # the canopy's deployment floors (re-baseline 2: fcs arms on them)
    import fischer26e_rec as rec
    HAVE_REC = True
except Exception:
    rec = None
    HAVE_REC = False

if not HAVE_DYN:
    raise ImportError("fischer26e_fcs: fischer26e_dyn.py is this module's plant (state matrices, "
                      "control derivatives, servos) and did not import; there is no honest fallback")

SIBLINGS = [
    ("dyn", HAVE_DYN, "state matrices, control derivatives, servos, turbulence"),
    ("flutter", HAVE_FLUTTER, "first wing and tail modes, the published notch band"),
    ("sys", HAVE_SYS, "servo, latency, modal gain, ASE rules, C2 range, pitot heat"),
    ("env", HAVE_ENV, "pitot icing power and catch, the iced polar"),
    ("isr", HAVE_ISR, "AGL error budget (GNSS-DEM, baro-DEM, F.7E figure)"),
    ("prop", HAVE_PROP, "full-throttle climb at cruise speed, trim power"),
    ("rec", HAVE_REC, "upset and level-flight deployment floors (arming)"),
]

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
S_REF = pd.S_REF
B_SPAN = pd.B_SPAN
MAC = pd.MAC
RHO_SL = pd.RHO_SL
RHO_CR = pd.RHO_CR
V_CRUISE_TAS = pd.V_CRUISE_DESIGN      # m/s TAS at 3,700 m — DERIVED in layer 1 (R-PD-VC)
H_AGL = pd.H_AGL_DESIGN                # m, the 3,200 m AGL design point
DEG = dyn.DEG                          # rad per degree — unit conversion
S_PER_H = 3600.0                       # s per h — unit conversion
S_PER_MIN = 60.0                       # s per min — unit conversion
K_ZERO_C = 273.15                      # K at 0 C — unit conversion
TWO_PI = 2.0 * math.pi
LISTING_W = 96                         # columns of the printed listing (house style 80-96)
_builtin_print = print


def print(*args, sep=" ", end="\n"):
    """The listing's print: a line wider than LISTING_W is broken at its last
    space inside the width (internal spacing kept) with a hanging indent."""
    text = sep.join(str(a) for a in args)
    lines = text.split("\n")
    for k, line in enumerate(lines):
        last = k == len(lines) - 1
        ind = len(line) - len(line.lstrip(" "))
        hang = " " * (ind + 4)
        while len(line) > LISTING_W:
            cut = line.rfind(" ", len(hang), LISTING_W)
            if cut <= len(hang):
                cut = LISTING_W
            _builtin_print(line[:cut].rstrip())
            line = hang + line[cut:].lstrip()
        _builtin_print(line, end=end if last else "\n")


# ─────────────────────────────── sensor, actuator and structure inputs
# From `sys` when present (its section 4 carries the class figures and the
# MIL-F-9490D rules); the fallback values are the same class figures, marked.
if HAVE_SYS:
    SERVO_BW_HZ = sysm.SERVO_BW_HZ          # Hz, digital servo -3 dB small-signal (sys, class)
    SERVO_ZETA = sysm.SERVO_ZETA
    T_DELAY_S = sysm.T_DELAY_S              # s, IMU sample + control frame + servo pulse (sys)
    ZETA_STRUCT = sysm.ZETA_STRUCT          # structural damping ratio (sys)
    G_MODE = sysm.G_MODE                    # modal gain at the gyro / rigid DC gain (sys)
    GM_STRUCT_DB = sysm.GM_STRUCT_DB        # dB, structural-mode gain margin (sys, MIL-F-9490D)
    GM_REQ_DB = sysm.GM_RIGID_DB            # dB, MIL-F-9490D rigid-loop gain margin
    PM_REQ_DEG = sysm.PM_RIGID_DEG          # deg, MIL-F-9490D rigid-loop phase margin
    XOVER_RULE = sysm.XOVER_RULE            # crossover <= f_struct / XOVER_RULE (sys rule)
    ROLL_CTRL_RULE = sysm.ROLL_CTRL_RULE    # crossover >= this x the mode break to shape it (sys)
    C2_RANGE_M = sysm.C2_RANGE_M            # m, C2 range at the fade rule (sys)
    PITOT_HEAT_W = sysm.PITOT_HEAT_W        # W, the heated pitot sys budgets
    SYS_WING_F1_PLACEHOLDER_HZ = sysm.WING_F1_ANTI_HZ
    SYS_WC_MAX_OK = sysm.WC_MAX_OK
    SYS_WC_CEILING = getattr(sysm, "WC_CEILING_RAD_S", None)    # rad/s, R-SYS-9: f_struct / XOVER_RULE
    SYS_ROLL_RULE_MET = getattr(sysm, "ROLL_RULE_MET", None)
else:
    SERVO_BW_HZ = 6.0            # Hz — placeholder, the class figure `sys` carries (ASSUMED)
    SERVO_ZETA = 0.7             # placeholder (ASSUMED)
    T_DELAY_S = 0.0175           # s — placeholder (ASSUMED)
    ZETA_STRUCT = 0.02           # placeholder (ASSUMED)
    G_MODE = 0.15                # placeholder (ASSUMED)
    GM_STRUCT_DB = 8.0           # dB, MIL-F-9490D structural-mode margin (CITED)
    GM_REQ_DB = 6.0              # dB, MIL-F-9490D table III (CITED)
    PM_REQ_DEG = 45.0            # deg, MIL-F-9490D table III (CITED)
    XOVER_RULE = 5.0             # placeholder design rule (ASSUMED)
    ROLL_CTRL_RULE = 2.0         # placeholder design rule (ASSUMED)
    C2_RANGE_M = 100e3           # m — placeholder for the C2 range (ASSUMED)
    PITOT_HEAT_W = 12.0          # W — placeholder heated-pitot class figure (ASSUMED)
    SYS_WING_F1_PLACEHOLDER_HZ = None
    SYS_WC_MAX_OK = None
    SYS_WC_CEILING = None
    SYS_ROLL_RULE_MET = None

if HAVE_FLUTTER:
    F_WING_HZ = flutter.NOTCH_WING_HZ       # Hz, first wing bending, mid of the skin band
    BW_WING_HZ = flutter.NOTCH_WING_BW_HZ   # Hz, skin band + 2 x GVT tolerance (flutter)
    F_TAIL_HZ = flutter.NOTCH_TAIL_HZ       # Hz, tail heave on the booms
    BW_TAIL_HZ = flutter.NOTCH_TAIL_BW_HZ   # Hz, 2 x GVT tolerance (flutter)
    F_WING_SRC = "flutter.NOTCH_WING_HZ"
    F_TAIL_SRC = "flutter.NOTCH_TAIL_HZ"
    F_TAIL_PITCH_HZ = flutter.NOTCH_TAIL_PITCH_HZ     # Hz, tail pitch on the booms' torsion (flutter)
    F_TAIL_PITCH_BAND = tuple(flutter.TAIL_PITCH_ACCEPT)
    F_TAIL_ROLL_HZ = flutter.F_TAIL_ROLL             # Hz, antisymmetric boom mode: in the roll gyro too
    GVT_TOL = flutter.GVT_TOL                        # the GVT acceptance fraction flutter uses
else:
    F_WING_HZ = SYS_WING_F1_PLACEHOLDER_HZ if SYS_WING_F1_PLACEHOLDER_HZ else 8.0   # ASSUMED
    BW_WING_HZ = 0.3 * F_WING_HZ            # ASSUMED band, 30% of f1
    F_TAIL_HZ = sd.boom_sizing(sd.tail_load_ult()[0] / 2)["f1"]                 # layer 2's bare tube
    BW_TAIL_HZ = 0.2 * F_TAIL_HZ            # ASSUMED band, 20% of f1
    F_WING_SRC = "placeholder (flutter absent)"
    F_TAIL_SRC = "sd.boom_sizing f1 (flutter absent)"
    F_TAIL_PITCH_HZ = 1.8 * F_TAIL_HZ       # ASSUMED placeholder ratio (flutter absent)
    F_TAIL_PITCH_BAND = (0.9 * F_TAIL_PITCH_HZ, 1.1 * F_TAIL_PITCH_HZ)
    F_TAIL_ROLL_HZ = 1.2 * F_TAIL_HZ        # ASSUMED placeholder ratio (flutter absent)
    GVT_TOL = 0.10                          # ASSUMED, the customary GVT acceptance

# Filters and lags this file states — ASSUMED class figures for a Cube/Pixhawk-
# class autopilot with an EKF, a u-blox-class GNSS and a heated pitot
F_GYRO_LPF_HZ = 20.0         # Hz, the gyro's digital low-pass (the autopilot class default)
TAU_GYRO = 1.0 / (TWO_PI * F_GYRO_LPF_HZ)
TAU_ALT_EST = 0.20           # s, EKF height estimate lag (baro + accel fused) — ASSUMED
TAU_AIRSPEED = 0.30          # s, pitot/airspeed filter — ASSUMED
T_GNSS_S = 0.20              # s, GNSS track latency (5 Hz fix, half-period + processing) — ASSUMED
TAU_THRUST = 0.15            # s, ESC + motor + prop thrust response to a command — ASSUMED
# Loop-shaping rules (successive loop closure) — ASSUMED, the textbook separations
N_SEP_ACT = 3.0              # inner crossover <= servo bandwidth / 3
N_SEP = 3.0                  # attitude crossover = inner crossover / 3
N_SEP_OUTER = 5.0            # outer (altitude, track) crossover = attitude crossover / 5
N_INT = 5.0                  # PI integrator zero at crossover / 5
TAU_WASHOUT = 1.0            # s, yaw-damper washout (passes the dutch roll, not a steady turn)
ZETA_DR_TARGET = 0.50        # yaw-damper design target on the dutch roll — ASSUMED
NOTCH_DEPTH_DB = 20.0        # dB, notch depth at its centre — ASSUMED design choice
NOTCH_WIDE_ZETAS = (0.3, 0.6, 1.0, 1.5)    # wider notches tried against flutter's band
WV_OVER_WH = 1.0             # airspeed-loop crossover / altitude-loop crossover — ASSUMED
N_LEAD_VE = 1.0              # reversion airspeed-on-elevator: lead zero at crossover / this — ASSUMED


# ═══════════════════════════════════════════ 0. LINEAR ALGEBRA (stdlib only)

def _wrap_pi(a):
    """Wrap an angle to (-pi, pi]."""
    while a <= -math.pi:
        a += TWO_PI
    while a > math.pi:
        a -= TWO_PI
    return a


def _wrap180(a):
    while a <= -180.0:
        a += 360.0
    while a > 180.0:
        a -= 360.0
    return a


def balance(A):
    """Parlett-Reinsch diagonal similarity (radix 2): scales rows and columns
    so their norms are comparable. Eigenvalues unchanged, accuracy improved on
    matrices that mix a 0.1 rad/s phugoid with a 200 rad/s Pade pole."""
    n = len(A)
    M = [row[:] for row in A]
    done = False
    while not done:
        done = True
        for i in range(n):
            c = sum(abs(M[j][i]) for j in range(n) if j != i)
            r = sum(abs(M[i][j]) for j in range(n) if j != i)
            if c == 0.0 or r == 0.0:
                continue
            s = c + r
            f = 1.0
            g = r / 2.0
            while c < g:
                f *= 2.0
                c *= 4.0
            g = r * 2.0
            while c > g:
                f /= 2.0
                c /= 4.0
            if (c + r) / f < 0.95 * s:
                done = False
                for j in range(n):
                    M[i][j] /= f
                for j in range(n):
                    M[j][i] *= f
    return M


def hessenberg(A):
    """Householder reduction A = Q H Q^T, H upper Hessenberg, Q orthogonal."""
    n = len(A)
    H = [row[:] for row in A]
    Q = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for k in range(n - 2):
        x = [H[i][k] for i in range(k + 1, n)]
        nx = math.sqrt(sum(v * v for v in x))
        if nx == 0.0:
            continue
        alpha = -nx if x[0] >= 0 else nx
        v = x[:]
        v[0] -= alpha
        vn2 = sum(t * t for t in v)
        if vn2 == 0.0:
            continue
        m = len(v)
        for j in range(n):                       # H <- P H
            d = sum(v[i] * H[k + 1 + i][j] for i in range(m)) * 2.0 / vn2
            if d != 0.0:
                for i in range(m):
                    H[k + 1 + i][j] -= d * v[i]
        for i in range(n):                       # H <- H P ; Q <- Q P
            d = sum(H[i][k + 1 + j] * v[j] for j in range(m)) * 2.0 / vn2
            if d != 0.0:
                for j in range(m):
                    H[i][k + 1 + j] -= d * v[j]
            e = sum(Q[i][k + 1 + j] * v[j] for j in range(m)) * 2.0 / vn2
            if e != 0.0:
                for j in range(m):
                    Q[i][k + 1 + j] -= e * v[j]
        for i in range(k + 2, n):
            H[i][k] = 0.0
    return H, Q


def eig_hessenberg(Hr, max_iter_per=80):
    """All eigenvalues of an upper-Hessenberg matrix by complex single-shift
    QR (Wilkinson shift, Givens rotations, deflation on small subdiagonals,
    an exceptional shift every 10 iterations)."""
    n = len(Hr)
    H = [[complex(x) for x in row] for row in Hr]
    eigs = []
    hi = n - 1
    it = 0
    while hi >= 0:
        if hi == 0:
            eigs.append(H[0][0])
            break
        l = hi
        while l > 0:
            s = abs(H[l - 1][l - 1]) + abs(H[l][l])
            if s == 0.0:
                s = 1.0
            if abs(H[l][l - 1]) <= 1e-15 * s:
                H[l][l - 1] = 0j
                break
            l -= 1
        if l == hi:
            eigs.append(H[hi][hi])
            hi -= 1
            it = 0
            continue
        it += 1
        if it > max_iter_per:
            raise ArithmeticError("QR eigenvalue iteration did not converge")
        a, b, c, d = H[hi - 1][hi - 1], H[hi - 1][hi], H[hi][hi - 1], H[hi][hi]
        tr, det = a + d, a * d - b * c
        disc = cmath.sqrt(tr * tr / 4.0 - det)
        m1, m2 = tr / 2.0 + disc, tr / 2.0 - disc
        mu = m1 if abs(m1 - d) < abs(m2 - d) else m2
        if it % 10 == 0:
            mu = d + abs(H[hi][hi - 1]) * (0.75 + 0.5j)     # exceptional shift
        for k in range(l, hi + 1):
            H[k][k] -= mu
        rots = []
        for k in range(l, hi):
            x, y = H[k][k], H[k + 1][k]
            r = math.sqrt(abs(x) ** 2 + abs(y) ** 2)
            if r == 0.0:
                cc, ss = 1.0 + 0j, 0j
            else:
                cc, ss = x / r, y / r
            ccc, ssc = cc.conjugate(), ss.conjugate()
            for j in range(k, hi + 1):
                hk, hk1 = H[k][j], H[k + 1][j]
                H[k][j] = ccc * hk + ssc * hk1
                H[k + 1][j] = -ss * hk + cc * hk1
            rots.append((cc, ss))
        for idx, k in enumerate(range(l, hi)):
            cc, ss = rots[idx]
            ccc, ssc = cc.conjugate(), ss.conjugate()
            for i in range(l, min(k + 2, hi) + 1):
                hk, hk1 = H[i][k], H[i][k + 1]
                H[i][k] = hk * cc + hk1 * ss
                H[i][k + 1] = -hk * ssc + hk1 * ccc
        for k in range(l, hi + 1):
            H[k][k] += mu
    return eigs


def eig(A):
    """Eigenvalues of a real square matrix, sorted by (real, imag)."""
    H, _ = hessenberg(balance(A))
    ev = eig_hessenberg(H)
    return sorted(ev, key=lambda z: (round(z.real, 9), round(z.imag, 9)))


def hess_solve(H, s, b, negH=None):
    """(s I - H) x = b for upper-Hessenberg H: Gaussian elimination with
    partial pivoting between adjacent rows, O(n^2). negH (the rows of -H, as
    TF keeps them) saves rebuilding them at every frequency."""
    n = len(H)
    if negH is None:
        negH = [[-H[i][j] if j >= i - 1 else 0.0 for j in range(n)] for i in range(n)]
    M = [row[:] for row in negH]
    for i in range(n):
        M[i][i] += s
    x = [complex(v) for v in b]
    for k in range(n - 1):
        if abs(M[k + 1][k]) > abs(M[k][k]):
            M[k], M[k + 1] = M[k + 1], M[k]
            x[k], x[k + 1] = x[k + 1], x[k]
        if M[k + 1][k] != 0:
            f = M[k + 1][k] / M[k][k]
            rk, rk1 = M[k], M[k + 1]
            rk1[k:] = [u - f * v for u, v in zip(rk1[k:], rk[k:])]
            x[k + 1] -= f * x[k]
    for i in range(n - 1, -1, -1):
        row = M[i]
        x[i] = (x[i] - sum([row[j] * x[j] for j in range(i + 1, n)])) / row[i]
    return x


class TF:
    """y(s) = c (sI - A)^-1 b + d, evaluated through a Hessenberg form of A
    computed once, so each frequency is an O(n^2) solve."""

    def __init__(self, A, b, c, d=0.0):
        n = len(A)
        H, Q = hessenberg(A)
        self.H = H
        self.negH = [[-H[i][j] if j >= i - 1 else 0.0 for j in range(n)] for i in range(n)]
        self.n = n
        self.bt = [sum(Q[j][i] * b[j] for j in range(n)) for i in range(n)]
        self.ct = [sum(c[j] * Q[j][i] for j in range(n)) for i in range(n)]
        self.d = d

    def at(self, s):
        x = hess_solve(self.H, s, self.bt, self.negH)
        return sum(ci * xi for ci, xi in zip(self.ct, x)) + self.d

    def jw(self, w):
        return self.at(1j * w)


# ═══════════════════════════════════════ 1. BLOCK-DIAGRAM -> STATE-SPACE
# A signal is a dict {state index: coefficient, "w": coefficient}: a linear
# combination of states plus the loop-break input w. Every block adds states
# and returns its output signal, so the whole loop is ONE matrix.

def sig_add(*terms):
    """sig_add((k1, s1), (k2, s2), ...) -> k1 s1 + k2 s2 + ..."""
    out = {}
    for k, s in terms:
        for key, v in s.items():
            out[key] = out.get(key, 0.0) + k * v
    return out


def sig_scale(k, s):
    return {key: k * v for key, v in s.items()}


class Model:
    """Linear system under construction: named states, their derivative rows,
    one break input w and one break output z."""

    def __init__(self):
        self.names = []
        self.rows = []
        self.z = None

    def state(self, name):
        self.names.append(name)
        self.rows.append({})
        return len(self.names) - 1

    def dadd(self, i, s, k=1.0):
        row = self.rows[i]
        for key, v in s.items():
            row[key] = row.get(key, 0.0) + k * v

    # ── blocks ──────────────────────────────────────────────────────────
    def lag(self, u, tau, name):
        """1 / (1 + tau s)"""
        x = self.state(name)
        self.dadd(x, u, 1.0 / tau)
        self.dadd(x, {x: 1.0}, -1.0 / tau)
        return {x: 1.0}

    def second(self, u, wn, zeta, name):
        """wn^2 / (s^2 + 2 zeta wn s + wn^2)"""
        x1, x2 = self.state(name + ".x"), self.state(name + ".v")
        self.dadd(x1, {x2: 1.0})
        self.dadd(x2, u, wn * wn)
        self.dadd(x2, {x1: 1.0}, -wn * wn)
        self.dadd(x2, {x2: 1.0}, -2.0 * zeta * wn)
        return {x1: 1.0}

    def _band(self, u, wn, zeta, name):
        """x2 = s u / (s^2 + 2 zeta wn s + wn^2); returns x2's index."""
        x1, x2 = self.state(name + ".1"), self.state(name + ".2")
        self.dadd(x1, {x2: 1.0})
        self.dadd(x2, u)
        self.dadd(x2, {x1: 1.0}, -wn * wn)
        self.dadd(x2, {x2: 1.0}, -2.0 * zeta * wn)
        return x2

    def pade2(self, u, T, name):
        """(1 - sT/2 + (sT)^2/12) / (1 + sT/2 + (sT)^2/12) = 1 - (12/T) s/(s^2 + 6s/T + 12/T^2)"""
        x2 = self._band(u, math.sqrt(12.0) / T, 3.0 / math.sqrt(12.0), name)
        return sig_add((1.0, u), (-12.0 / T, {x2: 1.0}))

    def notch(self, u, wn, zz, zp, name):
        """(s^2 + 2 zz wn s + wn^2) / (s^2 + 2 zp wn s + wn^2)"""
        x2 = self._band(u, wn, zp, name)
        return sig_add((1.0, u), (2.0 * wn * (zz - zp), {x2: 1.0}))

    def integ(self, u, name):
        x = self.state(name)
        self.dadd(x, u)
        return {x: 1.0}

    def washout(self, u, tau, name):
        """tau s / (1 + tau s) = 1 - 1/(1 + tau s)"""
        return sig_add((1.0, u), (-1.0, self.lag(u, tau, name)))

    def brk(self, key, want, s):
        """The loop-break point: if this is the break, the downstream path gets
        w and the computed signal becomes z."""
        if key == want:
            self.z = s
            return {"w": 1.0}
        return s

    def matrices(self):
        n = len(self.names)
        A = [[self.rows[i].get(j, 0.0) for j in range(n)] for i in range(n)]
        bw = [self.rows[i].get("w", 0.0) for i in range(n)]
        z = self.z or {}
        cz = [z.get(j, 0.0) for j in range(n)]
        dz = z.get("w", 0.0)
        return A, bw, cz, dz


def pade2_tf(s, T):
    return (1 - s * T / 2 + (s * T) ** 2 / 12) / (1 + s * T / 2 + (s * T) ** 2 / 12)


def notch_tf(s, wn, zz, zp):
    return (s * s + 2 * zz * wn * s + wn * wn) / (s * s + 2 * zp * wn * s + wn * wn)


# ══════════════════════════════════ 2. THE PLANT AT EACH FLIGHT CONDITION
# `dyn` gives A (u, w, q, theta) and (beta, p, r, phi) for every fit and
# flight point. The control columns are built here from `dyn`'s own
# derivatives, with the same w-dot and I_xz-primed forms dyn's matrices use.
# Elevator sign: dyn's C_m_de < 0 (trailing edge down, nose down); the loops
# below use de_nu = -de (nose-up positive), so every loop is negative feedback
# with positive gains. Aileron and rudder use dyn's signs (C_l_da > 0, C_n_dr > 0).
Q_REF = dyn.MODES[0][0]["dl"]["q"]      # Pa, design-cruise dynamic pressure: the gain-schedule datum
# R-ENV-7's speed floor after an inadvertent icing entry (env owns it, fcs enforces
# it): the aircraft flies there with the laws designed at cruise, so it is a
# condition of the margin table too. dyn's clean derivatives at that speed — the
# iced derivatives are not modelled (the floor is an escape speed, flown clean-law).
if HAVE_ENV and hasattr(env, "R_ENV_7"):
    V_ICE_FLOOR_TAS = env.R_ENV_7["v_floor_iced_tas"]      # m/s TAS at the design altitude (env)
    V_ICE_FLOOR_EAS = env.R_ENV_7["v_floor_iced_eas"]
    V_ICE_FLOOR_SRC = "env.R_ENV_7"
else:
    V_ICE_FLOOR_TAS = 1.3 * pd.stall_speed(MTOW, RHO_CR) / math.sqrt(0.8)   # ASSUMED: 1.3 x an iced Vs (CLmax -20%)
    V_ICE_FLOOR_EAS = V_ICE_FLOOR_TAS * math.sqrt(RHO_CR / RHO_SL)
    V_ICE_FLOOR_SRC = "placeholder (env absent)"
ICE_POINT = (f"R-ENV-7 icing speed floor, {pd.CRUISE_ALT:,.0f} m", V_ICE_FLOOR_TAS, RHO_CR, "B")
CONDITIONS = [(0, 0), (0, 1), (0, 2), (5, 0), (5, 1), (0, ICE_POINT)]   # (fit, dyn flight point or point)
# the rail exit is flown at full power with the tail in the pusher's slipstream:
# dyn's power-on longitudinal derivatives there (A-39; eta_t power-on) replace
# its power-off ones — elevator power and pitch damping both rise
HAVE_POWER_ON = hasattr(dyn, "POWER_ON") and "rail exit, full power" in dyn.POWER_ON
RAIL_EXIT_PT = 2                        # dyn's FLIGHT_POINTS index of the rail exit
REF = 0                                 # CONDITIONS index the gains are designed at


def plant(fit_i, pt_j):
    """Everything the loops need at one (fit, flight point). pt_j is dyn's
    FLIGHT_POINTS index, or a (label, V, rho, category) tuple that dyn's own
    modes_at() is run on."""
    if isinstance(pt_j, tuple):
        lbl, V, rho, cat = pt_j
        M = dyn.modes_at(V, rho, fit_i, cat)
    else:
        M = dyn.MODES[fit_i][pt_j]
        lbl, V, rho, cat = dyn.FLIGHT_POINTS[pt_j]
    name, t = dyn.INERTIA_BY_FIT[fit_i]
    power_on = HAVE_POWER_ON and fit_i == 0 and pt_j == RAIL_EXIT_PT
    if power_on:
        dl_on = dyn.POWER_ON["rail exit, full power"]["dl"]
        A_on, _, diml_on = dyn.long_matrix(dl_on, t["Iyy"])
        M = dict(M, dl=dl_on, A=A_on, diml=diml_on, eig_long=dyn.eigenvalues(A_on))
        lbl = lbl + ", power on"
    dl, dlat, diml = M["dl"], M["dlat"], M["diml"]
    q = dl["q"]
    QS = q * S_REF
    m = t["m"]
    den = 1.0 - diml["Z_wd"]
    Z_de = -dl["CL_de"] * QS / m
    M_de = dl["Cm_de"] * QS * MAC / t["Iyy"]
    Be = [0.0, Z_de / den, M_de + diml["M_wd"] * Z_de / den, 0.0]
    Be_nu = [-x for x in Be]                                      # nose-up elevator
    dz = dyn.power_pitch_coupling(fit_i, V, rho)["dz"]            # thrust line vs CG
    BT = [1.0 / m, 0.0, dz / t["Iyy"], 0.0]                       # per N of thrust
    Ixx, Izz, Ixz = t["Ixx"], t["Izz"], t["Ixz"]
    fac = 1.0 - Ixz * Ixz / (Ixx * Izz)

    def Lp(L, N):
        return (L + (Ixz / Ixx) * N) / fac

    def Np(L, N):
        return (N + (Ixz / Izz) * L) / fac

    L_da, N_da = dlat["Cl_da"] * QS * B_SPAN / Ixx, dlat["Cn_da"] * QS * B_SPAN / Izz
    L_dr, N_dr = dlat["Cl_dr"] * QS * B_SPAN / Ixx, dlat["Cn_dr"] * QS * B_SPAN / Izz
    Ba = [0.0, Lp(L_da, N_da), Np(L_da, N_da), 0.0]
    Br = [QS * dlat["Cy_dr"] / (m * V), Lp(L_dr, N_dr), Np(L_dr, N_dr), 0.0]
    A = M["A"]
    Al = M["Al"]
    # rigid reference gains for the structural path: steady roll rate per
    # aileron (roll-only), steady short-period pitch rate per nose-up elevator
    k_ref_a = abs(Ba[1] / Al[1][1])
    a11, a12, a21, a22 = A[1][1], A[1][2], A[2][1], A[2][2]
    det = a11 * a22 - a12 * a21
    q_ss = -(-a21 * Be_nu[1] + a11 * Be_nu[2]) / det
    k_ref_e = abs(q_ss)
    return dict(fit=fit_i, pt=pt_j, fit_name=name, label=lbl, power_on=power_on, V=V, rho=rho, cat=cat, q=q, m=m,
                A=A, Al=Al, Be=Be_nu, BT=BT, Ba=Ba, Br=Br, dz=dz, M=M, t=t,
                k_ref_a=k_ref_a, k_ref_e=k_ref_e, sched=Q_REF / q, fit_e=1.0, fit_a=1.0,
                ctrl=dict(Z_de=Z_de, M_de=M_de, L_da=Ba[1], N_da=Ba[2], L_dr=Br[1], N_dr=Br[2],
                          Y_dr=Br[0]))


PLANTS = [plant(i, j) for i, j in CONDITIONS]
P_REF = PLANTS[REF]


def _fit_schedule():
    """The fit schedule of the design law: each fit's rate-loop gains scaled so
    its rigid rate-loop DC gain (steady q per elevator, steady p per aileron,
    at the design cruise) equals the full fit's. It carries both the inertia
    and the CG (static margin) of the fit — the numbers the autopilot's gain
    table stores per configuration. The nominal law ignores it (fit_sched off)."""
    cruise = {P["fit"]: P for P in PLANTS if P["pt"] == 0}
    for P in PLANTS:
        c = cruise[P["fit"]]
        P["fit_e"] = P_REF["k_ref_e"] / c["k_ref_e"]
        P["fit_a"] = P_REF["k_ref_a"] / c["k_ref_a"]


_fit_schedule()
FIT_SCHED = {P["fit"]: (P["fit_e"], P["fit_a"]) for P in PLANTS}     # fit -> (pitch, roll) gain factor

# ── servos: sys's linear bandwidth, dyn's selected servo's slew rate
W_SERVO = TWO_PI * SERVO_BW_HZ
SERVO_RATE = {p["surface"].split()[0]: 60.0 / p["servo"][3] for p in dyn.ACT_PICKS}   # deg/s no-load
# the amplitude below which the 2nd-order linear servo is not rate-limited:
# a sinusoid of amplitude A at the servo bandwidth needs A x w_s of slew
SERVO_LIN_AMP_DEG = {k: r / W_SERVO for k, r in SERVO_RATE.items()}

# ── structural notches: centred on flutter's frequencies, -3 dB width = its band
W_N_WING = TWO_PI * F_WING_HZ
W_N_TAIL = TWO_PI * F_TAIL_HZ
ZP_WING = BW_WING_HZ / (2.0 * F_WING_HZ)          # -3 dB width of a deep notch = 2 zeta_p wn
ZP_TAIL = BW_TAIL_HZ / (2.0 * F_TAIL_HZ)
NOTCH_DEPTH = 10.0 ** (-NOTCH_DEPTH_DB / 20.0)
ZZ_WING = ZP_WING * NOTCH_DEPTH
ZZ_TAIL = ZP_TAIL * NOTCH_DEPTH
F_WING_BAND = (F_WING_HZ - BW_WING_HZ / 2, F_WING_HZ + BW_WING_HZ / 2)
F_TAIL_BAND = (F_TAIL_HZ - BW_TAIL_HZ / 2, F_TAIL_HZ + BW_TAIL_HZ / 2)


# ══════════════════════════════════════════════════ 3. THE CONTROL LAWS
# Longitudinal:  theta_cmd = -K_h h_m                      (altitude hold)
#                q_cmd = K_th (1 + w_i/s)(theta_cmd - theta_m)   (PI attitude)
#                de_nu = sched K_q (q_cmd - q_m)            (rate loop, notch on q_m)
#                T = K_V (1 + w_iV/s)(-V_m)                 (airspeed on throttle)
# Lateral:       phi_cmd = -K_chi chi_m                     (GNSS track)
#                p_cmd = K_phi (phi_cmd - phi_m)            (bank)
#                da = sched K_p (p_cmd - p_m)               (rate loop, notch on p_m)
#                dr = -sched K_r washout(r_m)               (yaw damper)
# sched = q_ref / q: surface gains scheduled on dynamic pressure (air data).
LONG_ALL = frozenset(("q", "theta", "h", "V"))
LAT_ALL = frozenset(("p", "r", "phi", "chi"))


def notch_set(notch, G, axis):
    """The notch filters in a gyro path: True -> the law's own set (G["notch_long"]
    / G["notch_lat"], else flutter's published single notch), False/None -> none,
    one (wn, zeta_z, zeta_p) tuple, or a list of them (a staggered set)."""
    if not notch:
        return []
    if notch is True:
        own = G.get("notch_" + axis)
        if own:
            return list(own)
        return [(W_N_TAIL, ZZ_TAIL, ZP_TAIL)] if axis == "long" else [(W_N_WING, ZZ_WING, ZP_WING)]
    if isinstance(notch[0], (int, float)):
        return [tuple(notch)]
    return [tuple(n) for n in notch]


def sched_of(P, G, axis):
    """The surface-gain schedule: q_ref/q always (air data); x I_fit/I_ref when
    the law schedules on the fit too (the fit is a configuration setting the
    autopilot is told at power-up, like the payload's mass)."""
    s = P["sched"]
    if G.get("fit_sched"):
        s *= P["fit_e"] if axis == "long" else P["fit_a"]
    return s


def build_long(P, G, loops, brk=None, notch=True, f_mode_hz=None, struct=True):
    """notch: see notch_set(). The longitudinal loop as one state-space model. Plant states first
    (u, w, q, theta, h) so gust columns can be added by index."""
    m = Model()
    x = [m.state(nm) for nm in ("u", "w", "q", "theta", "h")]
    A = P["A"]
    for i in range(4):
        for j in range(4):
            if A[i][j] != 0.0:
                m.dadd(x[i], {x[j]: A[i][j]})
    m.dadd(x[4], {x[1]: -1.0, x[3]: P["V"]})              # h-dot = V theta - w
    # structural mode seen by the pitch gyro (tail heave on the booms)
    wm = TWO_PI * (F_TAIL_HZ if f_mode_hz is None else f_mode_hz)
    eta = m._band({}, wm, ZETA_STRUCT, "tail mode") if struct else None
    gyro_in = {x[2]: 1.0}
    if struct:
        gyro_in = sig_add((1.0, gyro_in), (G_MODE * P["k_ref_e"] * wm, {eta: 1.0}))
    q_m = m.lag(gyro_in, TAU_GYRO, "gyro q")
    for k, (wn_, zz_, zp_) in enumerate(notch_set(notch, G, "long")):
        q_m = m.notch(q_m, wn_, zz_, zp_, f"notch tail {k}")
    th_m = m.lag({x[3]: 1.0}, TAU_GYRO, "AHRS theta")
    h_m = m.lag({x[4]: 1.0}, TAU_ALT_EST, "EKF h")
    V_m = m.lag({x[0]: 1.0}, TAU_AIRSPEED, "airspeed")
    th_cmd = sig_scale(-G["K_h"], h_m) if "h" in loops else {}
    th_cmd = m.brk("h", brk, th_cmd)
    q_cmd = {}
    if "theta" in loops:
        e = sig_add((1.0, th_cmd), (-1.0, th_m))
        q_cmd = sig_add((G["K_th"], e), (G["K_th"] * G["w_ith"], m.integ(e, "int theta")))
    q_cmd = m.brk("theta", brk, q_cmd)
    if "Ve" in loops:                  # reversion: airspeed on elevator (fast -> nose up), AHRS lost
        dV_m = sig_add((1.0 / TAU_AIRSPEED, {x[0]: 1.0}), (-1.0 / TAU_AIRSPEED, V_m))   # s V_m of the filter
        qv = m.brk("Ve", brk, sig_scale(G["K_Ve"], sig_add((1.0, V_m), (G.get("T_Ve", 0.0), dV_m))))
        q_cmd = sig_add((1.0, q_cmd), (1.0, qv))
    de = sig_scale(sched_of(P, G, "long") * G["K_q"], sig_add((1.0, q_cmd), (-1.0, q_m))) if "q" in loops else {}
    de = m.brk("e", brk, de)
    T = {}
    if "V" in loops:
        e = sig_scale(-1.0, V_m)
        T = sig_add((G["K_V"], e), (G["K_V"] * G["w_iV"], m.integ(e, "int V")))
    T = m.brk("T", brk, T)
    de_act = m.second(m.pade2(de, T_DELAY_S, "delay e"), W_SERVO, SERVO_ZETA, "servo e")
    T_act = m.lag(T, TAU_THRUST, "thrust")
    for i in range(4):
        if P["Be"][i]:
            m.dadd(x[i], de_act, P["Be"][i])
        if P["BT"][i]:
            m.dadd(x[i], T_act, P["BT"][i])
    if struct:
        m.dadd(eta, de_act)
    return m


def build_lat(P, G, loops, brk=None, notch=True, f_mode_hz=None, struct=True):
    """The lateral-directional loop: plant states (beta, p, r, phi, psi) first."""
    m = Model()
    x = [m.state(nm) for nm in ("beta", "p", "r", "phi", "psi")]
    A = P["Al"]
    for i in range(4):
        for j in range(4):
            if A[i][j] != 0.0:
                m.dadd(x[i], {x[j]: A[i][j]})
    m.dadd(x[4], {x[2]: 1.0})                               # psi-dot = r (level)
    wm = TWO_PI * (F_WING_HZ if f_mode_hz is None else f_mode_hz)
    eta = m._band({}, wm, ZETA_STRUCT, "wing mode") if struct else None
    gyro_in = {x[1]: 1.0}
    if struct:
        gyro_in = sig_add((1.0, gyro_in), (G_MODE * P["k_ref_a"] * wm, {eta: 1.0}))
    p_m = m.lag(gyro_in, TAU_GYRO, "gyro p")
    for k, (wn_, zz_, zp_) in enumerate(notch_set(notch, G, "lat")):
        p_m = m.notch(p_m, wn_, zz_, zp_, f"notch wing {k}")
    r_m = m.lag({x[2]: 1.0}, TAU_GYRO, "gyro r")
    phi_m = m.lag({x[3]: 1.0}, TAU_GYRO, "AHRS phi")
    chi_m = m.pade2({x[4]: 1.0, x[0]: 1.0}, T_GNSS_S, "GNSS track")    # course = psi + beta
    phi_cmd = sig_scale(-G["K_chi"], chi_m) if "chi" in loops else {}
    phi_cmd = m.brk("chi", brk, phi_cmd)
    p_cmd = sig_scale(G["K_phi"], sig_add((1.0, phi_cmd), (-1.0, phi_m))) if "phi" in loops else {}
    p_cmd = m.brk("phi", brk, p_cmd)
    s_a = sched_of(P, G, "lat")
    da = sig_scale(s_a * G["K_p"], sig_add((1.0, p_cmd), (-1.0, p_m))) if "p" in loops else {}
    da = m.brk("a", brk, da)
    dr = sig_scale(-s_a * G["K_r"], m.washout(r_m, TAU_WASHOUT, "washout")) if "r" in loops else {}
    dr = m.brk("r", brk, dr)
    da_act = m.second(m.pade2(da, T_DELAY_S, "delay a"), W_SERVO, SERVO_ZETA, "servo a")
    dr_act = m.second(m.pade2(dr, T_DELAY_S, "delay r"), W_SERVO, SERVO_ZETA, "servo r")
    for i in range(4):
        if P["Ba"][i]:
            m.dadd(x[i], da_act, P["Ba"][i])
        if P["Br"][i]:
            m.dadd(x[i], dr_act, P["Br"][i])
    if struct:
        m.dadd(eta, da_act)
    return m


def loop_tf(model):
    """The return ratio L(s) = -z/w at the model's break, as a TF object."""
    A, bw, cz, dz = model.matrices()
    return TF(A, bw, [-c for c in cz], -dz)


def closed_matrix(model):
    """Re-close the broken loop algebraically: w = z -> A + bw (1 - D)^-1 cz."""
    A, bw, cz, dz = model.matrices()
    k = 1.0 / (1.0 - dz)
    n = len(A)
    return [[A[i][j] + bw[i] * k * cz[j] for j in range(n)] for i in range(n)]


# ═════════════════════════════════ 4. FREQUENCY SWEEP AND THE MARGINS
W_LO, W_HI, N_W = 1e-3, 3e2, 240       # rad/s, log grid of the sweep (plus clusters at the modes)
N_BISECT = 30


def sweep_grid():
    lo, hi = math.log(W_LO), math.log(W_HI)
    ws = [math.exp(lo + (hi - lo) * i / (N_W - 1)) for i in range(N_W)]
    for f0, n in ((F_WING_HZ, 100), (F_TAIL_HZ, 100), (F_TAIL_PITCH_HZ, 50)):   # dense round the structure
        w0 = TWO_PI * f0
        ws += [w0 * (0.6 + 0.8 * i / (n - 1)) for i in range(n)]
    return sorted(set(ws))


W_GRID = sweep_grid()


def margins(tf, ws=None):
    """Gain and phase margins of L = tf(jw) by sweep plus bisection.
    Returns every gain crossover (w, PM) and phase crossover (w, GM dB) and
    the governing values: PM_min, GM_up (smallest positive: |L| < 1 at -180),
    GM_down (smallest |GM| where |L| > 1 at -180: gain-reduction margin)."""
    ws = W_GRID if ws is None else ws
    Ls = [tf.jw(w) for w in ws]
    raw = [cmath.phase(L) for L in Ls]
    ph = [raw[0]]
    for i in range(1, len(ws)):
        ph.append(ph[-1] + _wrap_pi(raw[i] - raw[i - 1]))
    lm = [math.log(abs(L)) if abs(L) > 0 else -700.0 for L in Ls]

    def phase_near(w, i):
        return ph[i] + _wrap_pi(cmath.phase(tf.jw(w)) - raw[i])

    gc, pc = [], []
    for i in range(len(ws) - 1):
        if (lm[i] > 0) != (lm[i + 1] > 0):
            a, b = math.log(ws[i]), math.log(ws[i + 1])
            fa = lm[i]
            for _ in range(N_BISECT):
                mid = 0.5 * (a + b)
                fm = math.log(abs(tf.jw(math.exp(mid))))
                if (fm > 0) == (fa > 0):
                    a, fa = mid, fm
                else:
                    b = mid
            wc = math.exp(0.5 * (a + b))
            # the angular distance of L(j wc) from the -1 point
            pm = 180.0 - abs(_wrap180(math.degrees(phase_near(wc, i))))
            gc.append((wc, pm))
        k0 = math.floor((math.degrees(ph[i]) + 180.0) / 360.0)
        k1 = math.floor((math.degrees(ph[i + 1]) + 180.0) / 360.0)
        if k0 != k1:
            level = math.radians(-180.0 + 360.0 * max(k0, k1))
            a, b = math.log(ws[i]), math.log(ws[i + 1])
            fa = ph[i] - level
            for _ in range(N_BISECT):
                mid = 0.5 * (a + b)
                fm = phase_near(math.exp(mid), i) - level
                if (fm > 0) == (fa > 0):
                    a, fa = mid, fm
                else:
                    b = mid
            w180 = math.exp(0.5 * (a + b))
            pc.append((w180, -20.0 * math.log10(abs(tf.jw(w180)))))
    pm_min = min(gc, key=lambda t: t[1]) if gc else None
    ups = [t for t in pc if t[1] > 0]
    downs = [t for t in pc if t[1] <= 0]
    gm_up = min(ups, key=lambda t: t[1]) if ups else None
    gm_down = min(downs, key=lambda t: -t[1]) if downs else None
    peak_db = 20.0 * math.log10(max(abs(L) for w, L in zip(ws, Ls) if w > 10 * W_LO))
    ok = ((pm_min is None or pm_min[1] >= PM_REQ_DEG)
          and (gm_up is None or gm_up[1] >= GM_REQ_DB)
          and (gm_down is None or -gm_down[1] >= GM_REQ_DB))
    # the rigid-body crossover: the highest crossover below the structure
    rigid = [t for t in gc if t[0] < 0.5 * TWO_PI * min(F_WING_HZ, F_TAIL_HZ)]
    wc_rigid = max(rigid, key=lambda t: t[0]) if rigid else (gc[-1] if gc else None)
    return dict(gc=gc, pc=pc, pm=pm_min, gm_up=gm_up, gm_down=gm_down, ok=ok, wc=wc_rigid,
                peak_db=peak_db)


def gain_for_crossover(tf_unit, wc):
    """L is linear in the loop gain: the gain that puts |L(j wc)| = 1."""
    return 1.0 / abs(tf_unit.jw(wc))


# ═════════════════════════════════════ 5. GAIN DESIGN (stated rules, REF)
def dutch_roll_of(eigs, wn_open):
    """The closed-loop complex pair nearest the open-loop dutch roll."""
    pairs = [z for z in eigs if z.imag > 1e-6 and 0.4 * wn_open < abs(z) < 2.5 * wn_open]
    if not pairs:
        return None
    z = min(pairs, key=lambda z: abs(abs(z) - wn_open))
    return dict(lam=z, wn=abs(z), zeta=-z.real / abs(z))


def crossover_of(tf, K, w_lo, w_hi, n=160):
    """The highest frequency in [w_lo, w_hi] where |K L(jw)| falls through 1,
    by a log scan and bisection; None if |K L| never reaches 1 there."""
    lo, hi = math.log(w_lo), math.log(w_hi)
    ws = [math.exp(lo + (hi - lo) * i / (n - 1)) for i in range(n)]
    g = [K * abs(tf.jw(w)) - 1.0 for w in ws]
    for i in range(n - 1, 0, -1):
        if g[i - 1] > 0.0 >= g[i]:
            a, b = ws[i - 1], ws[i]
            for _ in range(N_BISECT):
                mid = math.sqrt(a * b)
                if K * abs(tf.jw(mid)) > 1.0:
                    a = mid
                else:
                    b = mid
            return math.sqrt(a * b)
    return None


def design_gains(base, tgt_q, tgt_p, K_q_max=None, K_p_max=None):
    """Successive loop closure at the design cruise, full fit:
      pitch rate  crossover tgt_q (the law's inner rule), gain capped at K_q_max
      attitude    crossover = achieved inner crossover / N_SEP, PI zero at crossover / N_INT
      altitude    crossover = attitude / N_SEP_OUTER
      airspeed    crossover = altitude x WV_OVER_WH, PI zero at crossover / N_INT
      reversion   airspeed-on-elevator crossover = the altitude loop's (AHRS lost)
      yaw damper  gain for closed-loop dutch-roll zeta = ZETA_DR_TARGET, roll + bank closed
      roll rate   crossover tgt_p, gain capped at K_p_max
      bank        crossover = achieved roll-rate crossover (or the roll-mode break
                  if the capped loop has none) / N_SEP
      track       crossover = bank / N_SEP_OUTER
    base carries the law's schedule flag and notch sets. Each gain is 1/|L(j wc)|
    of the loop with that gain at 1: L is linear in it."""
    P = P_REF
    G = dict(K_q=1.0, K_th=1.0, w_ith=0.0, K_h=1.0, K_V=1.0, w_iV=0.0,
             K_p=1.0, K_r=0.0, K_phi=1.0, K_chi=1.0, K_Ve=1.0)
    G.update(base)
    tgt = {}
    w_struct = 0.5 * TWO_PI * min(F_WING_BAND[0], F_TAIL_BAND[0])
    tf_q = loop_tf(build_long(P, G, {"q"}, "e"))
    G["K_q"] = gain_for_crossover(tf_q, tgt_q)
    if K_q_max is not None and G["K_q"] > K_q_max:
        G["K_q"] = K_q_max
    tgt["q"] = crossover_of(tf_q, G["K_q"], 0.02, w_struct)
    tgt["theta"] = (tgt["q"] if tgt["q"] else P["M"]["long"]["sp"]["wn"]) / N_SEP
    G["w_ith"] = tgt["theta"] / N_INT
    G["K_th"] = gain_for_crossover(loop_tf(build_long(P, G, {"q", "theta"}, "theta")), tgt["theta"])
    tgt["h"] = tgt["theta"] / N_SEP_OUTER
    G["K_h"] = gain_for_crossover(loop_tf(build_long(P, G, {"q", "theta", "h"}, "h")), tgt["h"])
    tgt["V"] = tgt["h"] * WV_OVER_WH
    G["w_iV"] = tgt["V"] / N_INT
    G["K_V"] = gain_for_crossover(loop_tf(build_long(P, G, LONG_ALL, "T")), tgt["V"])
    tgt["Ve"] = tgt["h"]
    G["T_Ve"] = N_LEAD_VE / tgt["Ve"]
    G["K_Ve"] = gain_for_crossover(loop_tf(build_long(P, G, REV_LONG, "Ve")), tgt["Ve"])
    tf_p = loop_tf(build_lat(P, G, {"p"}, "a"))
    G["K_p"] = gain_for_crossover(tf_p, tgt_p)
    roll_break = 1.0 / P["M"]["lat"]["roll"]["tau"]

    def p_cap(tf):
        if K_p_max is not None and G["K_p"] > K_p_max:
            G["K_p"] = K_p_max
        return crossover_of(tf, G["K_p"], 0.02, w_struct)

    tgt["p"] = p_cap(tf_p)
    tgt["phi"] = (tgt["p"] if tgt["p"] else roll_break) / N_SEP
    G["K_phi"] = gain_for_crossover(loop_tf(build_lat(P, G, {"p", "phi"}, "phi")), tgt["phi"])
    # yaw damper: bisection on the closed-loop dutch-roll damping WITH the roll
    # and bank loops closed — the configuration it has to work in
    wn_dr = P["M"]["lat"]["dr"]["wn"]

    def zeta_dr(k):
        A, _, _, _ = build_lat(P, dict(G, K_r=k), {"p", "phi", "r"}).matrices()
        d = dutch_roll_of(eig(A), wn_dr)
        return d["zeta"] if d else 0.0

    lo, hi = 0.0, 0.05
    while zeta_dr(hi) < ZETA_DR_TARGET and hi < 50.0:
        lo, hi = hi, hi * 2.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if zeta_dr(mid) < ZETA_DR_TARGET:
            lo = mid
        else:
            hi = mid
    G["K_r"] = hi
    # one refinement pass: the roll-rate and bank gains re-set with the yaw
    # damper in, so the crossovers the table prints are the targets
    tf_pr = loop_tf(build_lat(P, dict(G, K_p=1.0), {"p", "r"}, "a"))
    G["K_p"] = gain_for_crossover(tf_pr, tgt_p)
    tgt["p"] = p_cap(tf_pr)
    tgt["phi"] = (tgt["p"] if tgt["p"] else roll_break) / N_SEP
    G["K_phi"] = gain_for_crossover(loop_tf(build_lat(P, dict(G, K_phi=1.0), {"p", "r", "phi"}, "phi")),
                                    tgt["phi"])
    tgt["chi"] = tgt["phi"] / N_SEP_OUTER
    G["K_chi"] = gain_for_crossover(loop_tf(build_lat(P, G, LAT_ALL, "chi")), tgt["chi"])
    return G, tgt


REV_LONG = frozenset(("q", "Ve"))       # rate-only reversion, pitch: rate damper + airspeed on elevator
REV_LAT = frozenset(("p", "r"))         # rate-only reversion, roll: rate loop + yaw damper
# ── THE NOMINAL LAW: v1's rules on the new plants (q schedule only, flutter's
# published notches, inner crossover on the mode's band) — published for comparison
TGT_Q_RULE = min(W_SERVO / N_SEP_ACT, TWO_PI * F_TAIL_BAND[0] / XOVER_RULE)
TGT_P_RULE = min(W_SERVO / N_SEP_ACT, TWO_PI * F_WING_BAND[0] / XOVER_RULE)
GAINS_NOM, W_TARGET_NOM = design_gains({}, TGT_Q_RULE, TGT_P_RULE)
# does sys's structural crossover ceiling (R-SYS-9) bind the roll loop?
SYS_CEILING_BINDS = SYS_WC_CEILING is not None and TGT_P_RULE > SYS_WC_CEILING
TGT_P_RULE_DL = min(TGT_P_RULE, SYS_WC_CEILING) if SYS_WC_CEILING else TGT_P_RULE


# ─────────────────── 5a. THE DESIGN LAW'S NOTCHES AND INNER-LOOP CEILING
# The structural criterion (MIL-F-9490D, `sys`: |L| <= -GM_STRUCT_DB) must hold
# with the mode ANYWHERE in its band, at EVERY condition, with the fit schedule
# on. L is linear in the inner gain, so for a candidate notch set the largest
# admissible gain is 10^(-GM/20) / max|L_unit| over mode positions and
# conditions, and the admissible crossover follows from that gain. The candidate
# widths are searched; the law takes the one with the highest admissible
# crossover whose notch phase at that crossover is within NOTCH_PHASE_BUDGET_DEG.
DL_ZP_MAIN = (1.0, 1.5, 2.0)            # zeta_p of the main notch (x2 f = -3 dB width) — search grid
DL_ZP_SECOND = (0.3, 0.6, 1.0)          # zeta_p of the tail-pitch notch in the pitch gyro — search grid
NOTCH_PHASE_BUDGET_DEG = 20.0           # deg of inner-loop PM the notches may spend — ASSUMED design budget
N_MODE_POS = 3                          # mode positions per band: both edges and the centre
N_WIN = 36                              # coarse points of the 0.7-1.4 f window (then refined)


def win_peak(tf, f_mode_hz):
    """max |L| over 0.7-1.4 x the mode: a coarse scan refined by golden section
    round the largest sample (the resonance is ~2 zeta wide)."""
    w0 = TWO_PI * f_mode_hz
    ws = [w0 * (0.7 + 0.7 * i / (N_WIN - 1)) for i in range(N_WIN)]
    ms = [abs(tf.jw(w)) for w in ws]
    i = max(range(N_WIN), key=lambda k: ms[k])
    a, b = ws[max(i - 1, 0)], ws[min(i + 1, N_WIN - 1)]
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = b - gr * (b - a), a + gr * (b - a)
    fc, fd = abs(tf.jw(c)), abs(tf.jw(d))
    for _ in range(24):
        if fc > fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = abs(tf.jw(c))
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = abs(tf.jw(d))
    return max(ms[i], fc, fd)


def _positions(band):
    return [band[0] + (band[1] - band[0]) * k / (N_MODE_POS - 1) for k in range(N_MODE_POS)]


def notch_ceiling(axis, ns, bands, base, plants=None):
    """Admissible inner gain and crossover for notch set `ns`: the structural
    peak with the mode at every position of every band, every condition."""
    plants = PLANTS if plants is None else plants
    loops, brk, kname = ((frozenset(("q",)), "e", "K_q") if axis == "long"
                         else (REV_LAT, "a", "K_p"))
    G = dict(GAINS_NOM, **base)
    G["notch_" + axis] = ns
    G[kname] = 1.0
    bld = build_long if axis == "long" else build_lat
    pk = 0.0
    for P in plants:
        for band in bands:
            for fm in _positions(band):
                pk = max(pk, win_peak(loop_tf(bld(P, G, loops, brk, f_mode_hz=fm)), fm))
    K_max = 10.0 ** (-GM_STRUCT_DB / 20.0) / pk
    tf = loop_tf(bld(P_REF, G, loops, brk))
    w_struct = 0.5 * TWO_PI * min(b[0] for b in bands)
    wc = crossover_of(tf, K_max, 0.02, w_struct)
    cost = sum(math.degrees(cmath.phase(notch_tf(1j * wc, *n))) for n in ns) if wc else None
    return dict(ns=ns, K_max=K_max, wc=wc, cost=cost, peak_unit_db=20.0 * math.log10(pk))


def _notch(f_hz, zp):
    return (TWO_PI * f_hz, zp * NOTCH_DEPTH, zp)


def dl_notch_search():
    """The design law's notch sets and inner-gain ceilings, both axes."""
    base = dict(fit_sched=True)
    pitch_bands = (F_TAIL_BAND, F_TAIL_PITCH_BAND)
    rows_q = []
    for zp in DL_ZP_MAIN:
        for zs in DL_ZP_SECOND:
            r = notch_ceiling("long", [_notch(F_TAIL_HZ, zp), _notch(F_TAIL_PITCH_HZ, zs)], pitch_bands, base)
            r.update(zp=zp, zs=zs)
            rows_q.append(r)
    # roll: flutter's band first; if no width gives the roll-rate loop a crossover
    # there, the band the GVT leaves (+/- GVT_TOL of the measured mode) — the law
    # then rests on R-FCS-2
    gvt_band = (F_WING_HZ * (1.0 - GVT_TOL), F_WING_HZ * (1.0 + GVT_TOL))
    rows_p, roll_band, roll_band_src = [], F_WING_BAND, "flutter's band"
    for band, src in ((F_WING_BAND, "flutter's band"), (gvt_band, "post-GVT band (R-FCS-2)")):
        rows_p = []
        for zp in DL_ZP_MAIN:
            r = notch_ceiling("lat", [_notch(F_WING_HZ, zp)], (band, (F_TAIL_ROLL_HZ, F_TAIL_ROLL_HZ)), base)
            r.update(zp=zp, zs=None)
            rows_p.append(r)
        roll_band, roll_band_src = band, src
        if any(r["wc"] for r in rows_p):
            break

    def pick(rows):
        ok = [r for r in rows if r["wc"] and -r["cost"] <= NOTCH_PHASE_BUDGET_DEG]
        if ok:
            return max(ok, key=lambda r: (round(r["wc"], 6), -(-r["cost"])))
        return max(rows, key=lambda r: r["K_max"])
    return dict(q=rows_q, p=rows_p, pick_q=pick(rows_q), pick_p=pick(rows_p),
                roll_band=roll_band, roll_band_src=roll_band_src, gvt_band=gvt_band)


DL_SEARCH = dl_notch_search()
NOTCH_SET_PITCH = DL_SEARCH["pick_q"]["ns"]
NOTCH_SET_ROLL = DL_SEARCH["pick_p"]["ns"]
# ── THE DESIGN LAW: fit schedule, the searched notch sets, sys's ceiling on the
# roll rule, inner gains capped at the structural ceiling, the reversion law
GAINS, W_TARGET = design_gains(dict(fit_sched=True, notch_long=NOTCH_SET_PITCH, notch_lat=NOTCH_SET_ROLL),
                               TGT_Q_RULE, TGT_P_RULE_DL,
                               K_q_max=DL_SEARCH["pick_q"]["K_max"], K_p_max=DL_SEARCH["pick_p"]["K_max"])
INNER_CAPPED = dict(q=GAINS["K_q"] >= DL_SEARCH["pick_q"]["K_max"] * (1 - 1e-12),
                    p=GAINS["K_p"] >= DL_SEARCH["pick_p"]["K_max"] * (1 - 1e-12))

# the loop-break tables: (key, label, axis, loops closed, break point)
BREAKS_NOM = [
    ("q", "pitch rate (inner), at elevator", "long", frozenset(("q",)), "e"),
    ("theta", "pitch attitude, at q_cmd", "long", frozenset(("q", "theta")), "theta"),
    ("h", "altitude, at theta_cmd", "long", frozenset(("q", "theta", "h")), "h"),
    ("V", "airspeed, at throttle (all closed)", "long", LONG_ALL, "T"),
    ("e_all", "elevator, all loops closed", "long", LONG_ALL, "e"),
    ("r", "yaw damper alone, at rudder", "lat", frozenset(("r",)), "r"),
    ("p", "roll rate (inner), at aileron", "lat", REV_LAT, "a"),
    ("phi", "bank angle, at p_cmd", "lat", frozenset(("p", "r", "phi")), "phi"),
    ("chi", "GNSS track, at phi_cmd", "lat", LAT_ALL, "chi"),
    ("a_all", "aileron, all loops closed", "lat", LAT_ALL, "a"),
    ("r_all", "rudder, all loops closed", "lat", LAT_ALL, "r"),
]
# the design law's table: v1's "pitch rate alone" row is the reversion it never
# flew; the design law flies rate-only as rate damper + airspeed on elevator
BREAKS = ([("q_rev", "reversion: pitch rate, at elevator", "long", REV_LONG, "e"),
           ("Ve", "reversion: airspeed on elevator", "long", REV_LONG, "Ve")]
          + BREAKS_NOM[1:])


def build(P, axis, loops, brk=None, law=None, **kw):
    return (build_long if axis == "long" else build_lat)(P, GAINS if law is None else law, loops, brk, **kw)


def margin_table(law=None, breaks=None):
    """Every loop at every condition, from the models build() makes."""
    breaks = BREAKS if breaks is None else breaks
    out = []
    for ci, P in enumerate(PLANTS):
        row = {}
        for key, lbl, axis, loops, brk in breaks:
            row[key] = margins(loop_tf(build(P, axis, loops, brk, law)))
        out.append(row)
    return out


def n_failed(table, breaks):
    return sum(1 for ci in range(len(PLANTS)) for k, *_ in breaks if not table[ci][k]["ok"])


MARGINS_NOM = margin_table(GAINS_NOM, BREAKS_NOM)
MARGINS = margin_table()
N_FAIL_NOM = n_failed(MARGINS_NOM, BREAKS_NOM)
N_FAIL = n_failed(MARGINS, BREAKS)
MARGINS_ALL_MET = N_FAIL == 0


def closed_loop(P, law=None):
    """Closed-loop eigenvalues with every loop closed, both axes."""
    el = eig(build(P, "long", LONG_ALL, law=law).matrices()[0])
    ea = eig(build(P, "lat", LAT_ALL, law=law).matrices()[0])
    return el, ea


CLOSED = [closed_loop(P) for P in PLANTS]
CL_MAX_RE = [max(z.real for z in el + ea) for el, ea in CLOSED]
CL_STABLE = [r < 0.0 for r in CL_MAX_RE]
CL_VERDICT = "ALL STABLE" if all(CL_STABLE) else "FAILED"
CLOSED_NOM = [closed_loop(P, GAINS_NOM) for P in PLANTS]
CL_MAX_RE_NOM = [max(z.real for z in el + ea) for el, ea in CLOSED_NOM]
CL_VERDICT_NOM = "ALL STABLE" if all(r < 0.0 for r in CL_MAX_RE_NOM) else "FAILED"


def loop_deficit(ci, key, table=None):
    """How far a failed loop is from MIL-F-9490D: (PM deficit deg, GM deficit dB)."""
    m = (MARGINS if table is None else table)[ci][key]
    dpm = PM_REQ_DEG - m["pm"][1] if m["pm"] else 0.0
    dgu = GM_REQ_DB - m["gm_up"][1] if m["gm_up"] else 0.0
    dgd = GM_REQ_DB + m["gm_down"][1] if m["gm_down"] else 0.0
    return max(0.0, dpm), max(0.0, dgu, dgd)


# ═══════════════════════════════════════════ 6. THE STRUCTURAL NOTCHES
def struct_peak_db(P, axis, f_mode_hz, notch=True, law=None):
    """Peak |L| of the inner rate loop (the loop the gyro closes) over
    0.7-1.4 x the structural mode, with the mode placed at f_mode_hz."""
    loops, brk = (frozenset(("q",)), "e") if axis == "long" else (REV_LAT, "a")
    tf = loop_tf(build(P, axis, loops, brk, law, notch=notch, f_mode_hz=f_mode_hz))
    return 20.0 * math.log10(win_peak(tf, f_mode_hz))


def notch_study(axis, law=None):
    """Phase cost at the rigid crossover, the rigid margins with and without
    the law's notch, the structural peak at the band edges and centre with and
    without it, and how closely a GVT must pin the mode for it to hold."""
    law = GAINS_NOM if law is None else law
    P = P_REF
    if axis == "long":
        loops, brk, f0, band = frozenset(("q",)), "e", F_TAIL_HZ, F_TAIL_BAND
    else:
        loops, brk, f0, band = REV_LAT, "a", F_WING_HZ, F_WING_BAND
    ns = notch_set(True, law, axis)
    m_on = margins(loop_tf(build(P, axis, loops, brk, law, notch=True)))
    m_rigid = margins(loop_tf(build(P, axis, loops, brk, law, notch=False, struct=False)))
    m_rigid_n = margins(loop_tf(build(P, axis, loops, brk, law, notch=True, struct=False)))
    # a loop that never reaches |L| = 1 (a pure rate damper: the design law's
    # roll gyro on this aircraft) has no crossover, so the notch has no
    # crossover phase to cost: both are None and the report says so
    wc = m_on["wc"][0] if m_on["wc"] else None
    cost = None if wc is None else sum(math.degrees(cmath.phase(notch_tf(1j * wc, *n))) for n in ns)
    peaks = {}
    for lbl, f in (("low edge", band[0]), ("centre", f0), ("high edge", band[1])):
        peaks[lbl] = (f, struct_peak_db(P, axis, f, True, law), struct_peak_db(P, axis, f, False, law))
    # How closely must the GVT pin the mode for this notch (fixed gain) to hold
    # -GM_STRUCT_DB? Bisection on the mode's offset from the notch centre.
    half = 0.5 * (band[1] - band[0])

    def worst_fixed(delta):
        return max(struct_peak_db(P, axis, f0 - delta, True, law), struct_peak_db(P, axis, f0 + delta, True, law))

    delta_ok = None
    if worst_fixed(0.0) <= -GM_STRUCT_DB:
        lo, hi = 0.0, half
        if worst_fixed(hi) <= -GM_STRUCT_DB:
            delta_ok = hi
        else:
            for _ in range(16):
                mid = 0.5 * (lo + hi)
                if worst_fixed(mid) <= -GM_STRUCT_DB:
                    lo = mid
                else:
                    hi = mid
            delta_ok = lo
    return dict(axis=axis, wc=wc, cost=cost, m_on=m_on, m_rigid=m_rigid, m_rigid_n=m_rigid_n, peaks=peaks,
                f0=f0, band=band, ns=ns, half=half, delta_ok=delta_ok)


NOTCH_ROLL_NOM = notch_study("lat")          # flutter's published notches on the nominal law
NOTCH_PITCH_NOM = notch_study("long")
NOTCH_ROLL = notch_study("lat", GAINS)        # the design law's notch sets
NOTCH_PITCH = notch_study("long", GAINS)
NOTCH_PHASE_COST_ROLL_DEG = NOTCH_ROLL["cost"]
NOTCH_PHASE_COST_PITCH_DEG = NOTCH_PITCH["cost"]


def design_law_struct_check():
    """The design law, as designed (yaw damper and refinement in), against the
    structural criterion over every band it claims, every condition."""
    out = {}
    for axis, bands in (("long", (F_TAIL_BAND, F_TAIL_PITCH_BAND)),
                        ("lat", (DL_SEARCH["roll_band"], (F_TAIL_ROLL_HZ, F_TAIL_ROLL_HZ)))):
        pk = max(struct_peak_db(P, axis, fm, True, GAINS) for P in PLANTS for b in bands for fm in _positions(b))
        out[axis] = pk
    return out


DL_STRUCT_PEAK_DB = design_law_struct_check()


def one_notch_study():
    """Can ONE notch cover both first modes now that they sit close together?
    A single notch whose -3 dB width spans the union of flutter's tail-heave
    and wing bands, in both gyro paths, with the design law's gains."""
    lo, hi = min(F_TAIL_BAND[0], F_WING_BAND[0]), max(F_TAIL_BAND[1], F_WING_BAND[1])
    fc = math.sqrt(lo * hi)
    zp = (hi - lo) / (2.0 * fc)
    n1 = [_notch(fc, zp)]
    out = dict(lo=lo, hi=hi, fc=fc, zp=zp, gap=F_WING_HZ - F_TAIL_HZ)
    for axis, band, wc in (("long", F_TAIL_BAND, W_TARGET["q"]), ("lat", F_WING_BAND, W_TARGET["p"])):
        law = dict(GAINS, **{"notch_" + axis: n1})
        pk = max(struct_peak_db(P, axis, fm, True, law) for P in (PLANTS[0], PLANTS[3]) for fm in _positions(band))
        cost = math.degrees(cmath.phase(notch_tf(1j * wc, *n1[0]))) if wc else None
        out[axis] = dict(peak=pk, cost=cost, wc=wc)
    out["covers"] = all(out[a]["peak"] <= -GM_STRUCT_DB for a in ("long", "lat"))
    return out


ONE_NOTCH = one_notch_study()


def roll_authority_check():
    """Can the notched roll loop still handle the modes dyn gives?"""
    P = P_REF
    M = P["M"]
    ea = CLOSED[REF][1]
    d = dutch_roll_of(ea, M["lat"]["dr"]["wn"])
    wc = W_TARGET["p"]
    roll_break = 1.0 / M["lat"]["roll"]["tau"]
    spiral = M["lat"]["spiral"]["lam"]
    return dict(wc=wc, roll_break=roll_break, wn_dr=M["lat"]["dr"]["wn"], zeta_dr_open=M["lat"]["dr"]["zeta"],
                dr_cl=d, spiral=spiral, w_phi=MARGINS[REF]["phi"]["wc"][0],
                shape_roll=(wc or 0.0) >= ROLL_CTRL_RULE * roll_break,
                over_dr=(wc or 0.0) >= ROLL_CTRL_RULE * M["lat"]["dr"]["wn"],
                sys_agrees=(SYS_ROLL_RULE_MET is None or SYS_ROLL_RULE_MET == ((wc or 0.0) >= ROLL_CTRL_RULE * roll_break)))


ROLL_CHECK = roll_authority_check()


# ═══════════════════════════════ 7. TURBULENCE THROUGH THE CLOSED LOOP
# dyn's grid (rev 3): at 600 log points (2.3% spacing) the phugoid peak, zeta ~0.006
# at 0.55 rad/s (half-width ~0.006 rad/s), falls between samples and the open-loop
# q_rms read 16% high; dyn's 3,000 points agree with 48,000 to 0.02%.
N_PSD = dyn.N_OMEGA


def _psd_grid():
    lo, hi = math.log(1e-3), math.log(1e3)
    return [math.exp(lo + (hi - lo) * i / (N_PSD - 1)) for i in range(N_PSD)]


def _trapz(ws, f):
    return sum(0.5 * (f[i] + f[i + 1]) * (ws[i + 1] - ws[i]) for i in range(len(ws) - 1))


def gust_rates(P, closed=True, sigma=None):
    """RMS pitch rate and roll rate of the airframe in dyn's Dryden
    turbulence, through the autopilot (closed) or not (open). The gust
    enters the plant rows by dyn's gust columns; the sensors see the result."""
    sigma = dyn.SIGMA_TURB_MODERATE if sigma is None else sigma
    M = P["M"]
    V = P["V"]
    ws = _psd_grid()
    ml = build(P, "long", LONG_ALL if closed else frozenset())
    A, _, _, _ = ml.matrices()
    n = len(A)
    bg = [M["Bg"][i] if i < 4 else 0.0 for i in range(n)]
    Hq = TF(A, bg, [1.0 if i == 2 else 0.0 for i in range(n)])
    Sw = [dyn.dryden_w(w, V, sigma) for w in ws]
    q2 = _trapz(ws, [abs(Hq.jw(w)) ** 2 * s for w, s in zip(ws, Sw)])
    ma = build(P, "lat", LAT_ALL if closed else frozenset())
    A, _, _, _ = ma.matrices()
    n = len(A)
    cp = [1.0 if i == 1 else 0.0 for i in range(n)]
    Hb = TF(A, [M["Bb"][i] if i < 4 else 0.0 for i in range(n)], cp)
    Hp = TF(A, [M["Bp"][i] if i < 4 else 0.0 for i in range(n)], cp)
    Sv = [dyn.dryden_w(w, V, sigma) / (V * V) for w in ws]
    Sp = [dyn.dryden_p(w, V, sigma) for w in ws]
    p2 = _trapz(ws, [abs(Hb.jw(w)) ** 2 * a + abs(Hp.jw(w)) ** 2 * b for w, a, b in zip(ws, Sv, Sp)])
    return math.sqrt(q2), math.sqrt(p2)


Q_RMS_OPEN, P_RMS_OPEN = gust_rates(P_REF, closed=False)
Q_RMS_CLOSED, P_RMS_CLOSED = gust_rates(P_REF, closed=True)
P_RMS_GIM1_LIMIT = dyn.IFOV_EO * dyn.JITTER_FRAC_PX / dyn.T_INT_EO      # rad/s, R-DYN-GIM-1 option 3
F_SP_HZ = dyn.SP_WN / TWO_PI
GIMBAL_OVER_SP = dyn.GIMBAL_F_C_CLASS / F_SP_HZ
GIMBAL_OVER_Q_LOOP = dyn.GIMBAL_F_C_CLASS / (W_TARGET["q"] / TWO_PI)


# ═════════════════════════════════ 8. TERRAIN-FOLLOWING AT 3,200 m AGL
TERRAIN_ELEVS = (0.0, pd.FIELD_ELEV_DESIGN, 1000.0, pd.FIELD_ELEV_MAX, 2000.0, 2500.0)   # m MSL
RIDGE_H = 500.0              # m, the brief's ridge
RIDGE_FLANKS = (0.05, 0.10, 0.20, 0.40)    # flank gradients, rise/run — ASSUMED spread (fell to escarpment)
ROC_WH_PROBE = 1.0           # m/s, the climb rate at which the Wh/m is evaluated on prop's trim map


def climb_at(h_msl, dT=0.0):
    """Cruise speed at h (layer 1's best-endurance point at that density) and
    the full-throttle rate of climb there: prop's BEMT/motor WOT point, and
    layer 1's shaft-power model for comparison. Returns a dict."""
    rho, T, mu = pd.isa(h_msl, dT)
    V = pd.cruise_point(MTOW, rho, mu)[0]
    _, CL, CD, D = pd.power_required_level(MTOW, V, rho, mu, hotel=0.0)
    roc_pd = (pd.shaft_power_available(V, rho) * pd.ETA_PROP_CLIMB - D * V) / (MTOW * G0)
    roc_prop = prop.wot_point(prop.PROP, V, h_msl, dT)["roc"] if HAVE_PROP else None
    roc = roc_prop if HAVE_PROP else roc_pd
    g = max(roc, 0.0) / V
    return dict(h=h_msl, dT=dT, V=V, rho=rho, D=D, roc=roc, roc_pd=roc_pd, roc_prop=roc_prop,
                gamma_deg=math.degrees(math.asin(min(1.0, g))), grad=math.tan(math.asin(min(1.0, g))))


CLIMB_TABLE = [climb_at(e + H_AGL) for e in TERRAIN_ELEVS]
CLIMB_TABLE_HOT = [climb_at(e + H_AGL, pd.DT_HOT) for e in TERRAIN_ELEVS]
CLIMB_DESIGN = climb_at(pd.CRUISE_ALT)
MAX_TERRAIN_SLOPE_DEG = CLIMB_DESIGN["gamma_deg"]         # at the design point, ISA
MAX_TERRAIN_GRAD = CLIMB_DESIGN["grad"]


def wh_per_metre(h_msl=pd.CRUISE_ALT, roc=ROC_WH_PROBE, use_prop=True):
    """Electrical Wh per metre of climb at cruise speed: prop's trim point at
    T = D + W sin(gamma) against level, or layer 1's chain if prop is absent
    (or use_prop is False). Also the descent: what a powered-back descent at
    the same rate saves."""
    rho, T, mu = pd.isa(h_msl)
    V = pd.cruise_point(MTOW, rho, mu)[0]
    W = MTOW * G0
    if HAVE_PROP and use_prop:
        P0 = prop.trim_point(prop.PROP, V, h_msl)["P_el_total"]
        Pc = prop.trim_point(prop.PROP, V, h_msl, T_req=prop.drag_at(V, rho, mu) + W * roc / V)["P_el_total"]
        Pd = prop.trim_point(prop.PROP, V, h_msl, T_req=prop.drag_at(V, rho, mu) - W * roc / V)
        Pd = Pd["P_el_total"] if Pd else None
    else:
        P0 = pd.power_required_level(MTOW, V, rho, mu)[0]
        eta = pd.ETA_PROP_CLIMB * pd.ETA_ESC * pd.motor_efficiency(P0, pd.prop_rpm_at(V, P0))[0]
        Pc = P0 + W * roc / eta
        Pd = P0 - W * roc / eta
    up = (Pc - P0) / roc / S_PER_H
    down = (P0 - Pd) / roc / S_PER_H if Pd is not None else 0.0
    ideal = W / S_PER_H
    return dict(V=V, P0=P0, Pc=Pc, Pd=Pd, up=up, down=down, ideal=ideal, eta_chain=ideal / up)


WH_M = wh_per_metre()
WH_PER_M_CLIMB = WH_M["up"]
STATION_S_PER_M = WH_PER_M_CLIMB * S_PER_H / pd.P_CRUISE_W     # s of station per metre climbed


def ridge_case(flank):
    """Cruise at 3,200 m AGL into a RIDGE_H ridge rising at `flank`: reactive
    (the loop sees the terrain as it arrives) and with DEM preview."""
    c = CLIMB_DESIGN
    V, roc = c["V"], c["roc"]
    run = RIDGE_H / flank
    t_run = run / V
    climbed = min(RIDGE_H, roc * t_run)
    agl_loss = RIDGE_H - climbed
    t_climb = RIDGE_H / roc
    preview = max(0.0, V * t_climb - run)        # m ahead of the flank foot to start the climb
    # descent on the far side: powered back until the gradient exceeds D/W at cruise
    dw = c["D"] / (MTOW * G0)
    g_d = min(flank, 0.9 * dw)
    return dict(flank=flank, run=run, t_run=t_run, agl_loss=agl_loss, agl_min=H_AGL - agl_loss,
                preview=preview, t_climb=t_climb, E_up=RIDGE_H * WH_PER_M_CLIMB,
                E_back=RIDGE_H * WH_M["down"] * (g_d / flank), dw=dw)


RIDGES = [ridge_case(f) for f in RIDGE_FLANKS]


def altitude_loop_budget():
    """The altitude loop's ramp-following error (type 1: e = h-dot / K_v)
    and the AGL error budget it adds to."""
    tf = loop_tf(build(P_REF, "long", frozenset(("q", "theta", "h")), "h"))
    w = 1e-3
    Kv = w * abs(tf.jw(w))                 # 1/s: L ~ K_v / s at low frequency
    e_ramp = CLIMB_DESIGN["roc"] / Kv
    if HAVE_ISR:
        s_nordic, s_gnss, s_baro = isr.F7E_AGL_SIGMA, isr.AGL_SIGMA_GNSS, isr.AGL_SIGMA_BARO
    else:
        s_nordic, s_gnss, s_baro = 5.0, 3.2, 12.0       # ASSUMED placeholders (isr absent)
    return dict(Kv=Kv, e_ramp=e_ramp, s_nordic=s_nordic, s_gnss=s_gnss, s_baro=s_baro,
                w_h=MARGINS[REF]["h"]["wc"][0])


ALT_BUDGET = altitude_loop_budget()


# ═══════════════════════════════════════ 9. FAILURE MODES AND REVERSION
# ── rate-only reversion: attitude reference (AHRS) lost, gyros and air data kept
KIN_EPS = 1e-7                # 1/s: h and psi are pure integrators with their loops open


def rate_only(P, law=None, long_loops=REV_LONG, lat_loops=REV_LAT):
    """Closed-loop roots of a rate-only reversion law. The design law's is the
    pitch-rate damper + airspeed on elevator (throttle held at trim), roll-rate
    loop + yaw damper; v1's (the nominal law's) was the pitch-rate damper with
    airspeed on THROTTLE — it is re-run for comparison."""
    el = eig(build(P, "long", long_loops, law=law).matrices()[0])
    ea = eig(build(P, "lat", lat_loops, law=law).matrices()[0])
    reals = [z.real for z in ea if abs(z.imag) < 1e-6 and abs(z) > KIN_EPS]
    lam_sp = max(reals)
    live = [z for z in el if abs(z) > KIN_EPS]
    long_max = max(z.real for z in live)
    slow = min(live, key=lambda z: (round(-z.real, 12), abs(z.imag)))      # the rightmost root
    slow_pairs = [z for z in live if z.imag > 1e-6 and abs(z) < 2.0]
    ph = min(slow_pairs, key=abs) if slow_pairs else None
    return dict(lam_spiral=lam_sp, T2=(math.log(2.0) / lam_sp if lam_sp > 0 else None),
                t_1_to_30=(math.log(30.0) / lam_sp if lam_sp > 0 else None),
                ph=ph, ph_zeta=(-ph.real / abs(ph) if ph else None), long_max=long_max, slow=slow,
                long_T2=(math.log(2.0) / long_max if long_max > 0 else None),
                lam_open=P["M"]["lat"]["spiral"]["lam"])


RATE_ONLY = rate_only(P_REF)
RATE_ONLY_ALL = [rate_only(P) for P in PLANTS]
RATE_ONLY_NOM = [rate_only(P, GAINS_NOM, frozenset(("q", "V"))) for P in PLANTS]
REV_LONG_STABLE = all(r["long_max"] < 0.0 for r in RATE_ONLY_ALL)
REV_LONG_STABLE_NOM = all(r["long_max"] < 0.0 for r in RATE_ONLY_NOM)

# ── GNSS loss: dead reckoning on air data + magnetometer heading
SIGMA_WIND_DR = 1.5          # m/s, change in the wind over a dead-reckoning leg after the
#                              last GNSS wind estimate — ASSUMED (mid-altitude, stable air)
SIGMA_TAS_FRAC = 0.02        # of TAS, pitot calibration + position error — ASSUMED
SIGMA_HDG_MAG_DEG = 2.0      # deg, magnetometer heading after GNSS aiding is lost — ASSUMED
T_DR = (60.0, 300.0, 900.0, 1800.0, 3600.0)      # s


def dr_drift():
    V = V_CRUISE_TAS
    sv = math.sqrt(SIGMA_WIND_DR ** 2 + (SIGMA_TAS_FRAC * V) ** 2 + (V * SIGMA_HDG_MAG_DEG * DEG) ** 2)
    s_baro = ALT_BUDGET["s_baro"]
    rows = []
    for t in T_DR:
        e = sv * t
        agl = math.sqrt(s_baro ** 2 + (e * MAX_TERRAIN_GRAD) ** 2)   # DEM looked up at the wrong place
        rows.append((t, e, agl))
    return dict(sigma_v=sv, rows=rows, parts=(SIGMA_WIND_DR, SIGMA_TAS_FRAC * V, V * SIGMA_HDG_MAG_DEG * DEG))


DR = dr_drift()
DR_DRIFT_M_PER_MIN = DR["sigma_v"] * S_PER_MIN

# ── the envelope limits the laws enforce (re-baseline 2: R-ENV-7 is fcs's to enforce)
V_MIN_CLEAN_TAS = dyn.V_12VS_CR          # m/s TAS, 1.2 Vs at the design altitude (dyn's loiter point)
V_D_EAS = sd.V_D                        # m/s EAS, layer 2's design dive speed
ICE_EXIT_MIN = env.R_ENV_7["exit_within_min"] if HAVE_ENV and hasattr(env, "R_ENV_7") else None


def icing_band(T_static_C, visible_moisture):
    """R-ENV-7's condition — env's own predicate when env is present."""
    if HAVE_ENV and hasattr(env, "icing_limit_applies"):
        return env.icing_limit_applies(T_static_C, visible_moisture)
    return bool(visible_moisture) and -20.0 <= T_static_C <= 0.0        # ASSUMED band (env absent)


def airspeed_command_limit(v_cmd_tas, ice_flag):
    """The airspeed-command limiter every law runs ahead of the airspeed loop:
    the clean floor (1.2 Vs at altitude) always, R-ENV-7's iced floor while the
    ice flag is set (entry detected, or the operator declares visible moisture
    in env's temperature band), and V_D above. Returns (command, floor, ceiling)."""
    floor = max(V_MIN_CLEAN_TAS, V_ICE_FLOOR_TAS) if ice_flag else V_MIN_CLEAN_TAS
    ceil = V_D_EAS * math.sqrt(RHO_SL / RHO_CR)
    return min(max(v_cmd_tas, floor), ceil), floor, ceil


def icing_envelope():
    rho, T, mu = pd.isa(pd.CRUISE_ALT)
    T_c = T - K_ZERO_C
    v_cmd, floor, ceil = airspeed_command_limit(V_CRUISE_TAS, True)
    P_clean_floor = pd.power_required_level(MTOW, V_ICE_FLOOR_TAS, rho, mu)[0]
    P_shaft_avail = pd.shaft_power_available(V_ICE_FLOOR_TAS, rho)
    if HAVE_ENV and hasattr(env, "R_ENV_7"):
        ic = env.iced_cruise()
        P_iced, D_iced = ic["P"], ic["D"]
        t_iced, meets = env.R_ENV_7["t_station_iced_h"], env.R_ENV_7["meets_req_iced"]
        vs_iced = env.R_ENV_7["vs_iced_tas"]
    else:
        P_iced, D_iced, t_iced, meets, vs_iced = None, None, None, None, V_ICE_FLOOR_TAS / 1.3
    ci = len(PLANTS) - 1                      # the icing-floor condition of the margin table
    ok_margins = all(MARGINS[ci][k]["ok"] for k, *_ in BREAKS)
    thrust_ok = D_iced is None or P_shaft_avail * pd.ETA_PROP_CLIMB >= D_iced * V_ICE_FLOOR_TAS
    return dict(T_c=T_c, in_band_at_cruise=icing_band(T_c, True), v_cmd=v_cmd, floor=floor, ceil=ceil,
                binds=V_ICE_FLOOR_TAS > V_CRUISE_TAS, dv=V_ICE_FLOOR_TAS - V_CRUISE_TAS,
                P_clean_floor=P_clean_floor, P_iced=P_iced, P_shaft_avail=P_shaft_avail, thrust_ok=thrust_ok,
                t_iced=t_iced, meets=meets, vs_iced=vs_iced, ci=ci, ok_margins=ok_margins,
                stable=CL_STABLE[ci])


ICE_ENV = icing_envelope()

# ── air-data loss: the pitot in cloud at the design icing point (env)
PITOT_ORIFICE_D = 1.5e-3     # m, total-pressure orifice of a small heated probe — ASSUMED
STALL_FLOOR_FRAC = 1.2       # fly no slower than 1.2 x the iced stall speed at 3-sigma — ASSUMED rule
SIGMA_GS_GNSS = 0.1          # m/s, GNSS ground-speed noise — ASSUMED class figure


def air_data_loss():
    if HAVE_ENV:
        pit = env.PITOT
        need, E, V_i, lwc, rho_ice = env.P_PITOT_ICING_W, pit["E"], pit["V"], env.LWC_CM, env.RHO_ICE_RIME
        ic = env.iced_cruise()
        Vs_iced, Vs_clean, V_clean = ic["Vs_iced"], ic["Vs_clean"], ic["V_clean"]
    else:
        need, E, V_i, lwc, rho_ice = 14.0, 0.8, V_CRUISE_TAS, 0.5e-3, 700.0     # ASSUMED placeholders
        Vs_clean = pd.stall_speed(MTOW, RHO_CR)
        Vs_iced, V_clean = Vs_clean / math.sqrt(0.8), V_CRUISE_TAS
    rate = E * lwc * V_i / rho_ice                     # m/s of ice on the probe face
    t_block = 0.5 * PITOT_ORIFICE_D / rate
    s_syn = math.sqrt(SIGMA_WIND_DR ** 2 + SIGMA_GS_GNSS ** 2)
    V_floor_syn = STALL_FLOOR_FRAC * Vs_iced + 3.0 * s_syn     # the synthetic-airspeed floor
    V_floor = max(V_floor_syn, V_ICE_FLOOR_TAS)                # and R-ENV-7's, which the limiter holds
    rho, T, mu = pd.isa(pd.CRUISE_ALT)
    P_floor = pd.power_required_level(MTOW, V_floor, rho, mu)[0]      # clean polar: a floor on the cost
    return dict(need=need, heater=PITOT_HEAT_W, short=need - PITOT_HEAT_W, E=E, rate=rate,
                t_block=t_block, Vs_iced=Vs_iced, Vs_clean=Vs_clean, V_clean=V_clean, s_syn=s_syn,
                V_floor_syn=V_floor_syn, V_floor=V_floor, env_binds=V_ICE_FLOOR_TAS >= V_floor_syn,
                ok=V_clean >= V_floor, P_floor=P_floor, P_ratio=P_floor / pd.P_CRUISE_W)


AIR_DATA = air_data_loss()

# ── recovery arming on `rec`'s floors (re-baseline 2)
if HAVE_REC:
    H_UPSET_FLOOR = rec.H_MIN_UPSET          # m AGL: an upset at V_D, detected, canopy staged open (rec)
    H_LEVEL_DEPLOY = rec.H_DEPLOY_NOM        # m AGL: the planned deployment from level flight (rec)
    H_FLOOR_SRC = "rec.H_MIN_UPSET"
else:
    H_UPSET_FLOOR = 150.0                    # m AGL — ASSUMED placeholder (rec absent)
    H_LEVEL_DEPLOY = 150.0                   # m AGL — ASSUMED placeholder (rec absent)
    H_FLOOR_SRC = "placeholder (rec absent)"
H_DEPLOY_MIN = H_UPSET_FLOOR                 # the glide and contingency logic's floor


def deployment_arming():
    """The deployment logic on rec's floors: auto-deploy on an upset is credited
    only at or above H_UPSET_FLOOR; the motor-out glide ends there; the planned
    recovery deploys at rec's level-flight height. The climb-out spends time
    below the upset floor, where a loss of control is not recoverable by the canopy."""
    h_f = pd.FIELD_ELEV_DESIGN
    if HAVE_PROP:
        V_c = prop.climb_speed(h_f)
        roc = prop.wot_point(prop.PROP, V_c, h_f)["roc"]
    else:
        rho_f, T_f, mu_f = pd.isa(h_f)
        V_c = pd.cruise_point(MTOW, rho_f, mu_f)[0]
        D = pd.power_required_level(MTOW, V_c, rho_f, mu_f, hotel=0.0)[3]
        roc = (pd.shaft_power_available(V_c, rho_f) * pd.ETA_PROP_CLIMB - D * V_c) / (MTOW * G0)
    t_exposed = H_UPSET_FLOOR / roc
    ridge_min = min(r["agl_min"] for r in RIDGES)
    return dict(h_field=h_f, V_climb=V_c, roc=roc, t_exposed=t_exposed, dist_exposed=t_exposed * V_c,
                ridge_min=ridge_min, station_margin=ridge_min - H_UPSET_FLOOR,
                order_ok=H_LEVEL_DEPLOY <= H_UPSET_FLOOR)


ARMING = deployment_arming()

# ── lost link: return-to-home on the reserve
T_LOST_LINK_LOITER = 120.0   # s, loiter at the loss point before turning home — ASSUMED logic
HEADWINDS = (0.0, 5.0, 10.0, 15.0)     # m/s at the design altitude
W_DESIGN = 10.0              # m/s, the design headwind for RTH at 3,700 m — ASSUMED


def energy_to_home(d_m, headwind, P=None):
    """Wh to fly home d_m against a headwind at cruise, after the lost-link loiter
    (the bingo the contingency logic must compute continuously, R-FCS-7)."""
    P = pd.P_CRUISE_W if P is None else P
    gs = V_CRUISE_TAS - headwind
    return None if gs <= 0 else P * (T_LOST_LINK_LOITER + d_m / gs) / S_PER_H


def lost_link():
    E_end = pd.E_USABLE_WH - pd.MISSION["E_use"]      # Wh left at the end of the planned sortie
    P = pd.P_CRUISE_W
    V = V_CRUISE_TAS
    t_avail = E_end * S_PER_H / P - T_LOST_LINK_LOITER
    rows = []
    for W in HEADWINDS:
        gs = V - W
        rows.append((W, gs, t_avail * gs, energy_to_home(C2_RANGE_M, W), P / gs / S_PER_H * 1000.0))
    W_fail = V - C2_RANGE_M / t_avail if t_avail > 0 else 0.0
    n_ok = sum(1 for W, gs, reach, E, whkm in rows if reach >= C2_RANGE_M)
    return dict(E_end=E_end, P=P, t_avail=t_avail, rows=rows, W_fail=W_fail, n_ok=n_ok,
                E_c2_design=energy_to_home(C2_RANGE_M, W_DESIGN),
                reach_design=t_avail * (V - W_DESIGN))


LOST_LINK = lost_link()


def motor_out():
    ld, rng_full, V_bg, cl = pd.glide()
    h = H_AGL - H_DEPLOY_MIN
    rng = ld * h
    sink = V_bg / ld
    rows = [(W, rng * (V_bg - W) / V_bg) for W in HEADWINDS]
    return dict(ld=ld, rng_full=rng_full, rng=rng, V_bg=V_bg, cl=cl, sink=sink, t=h / sink, rows=rows, h=h)


GLIDE = motor_out()
GLIDE_RANGE_M = GLIDE["rng"]
BEST_LD = GLIDE["ld"]

# ── RE-BASELINE 2 CONVERGENCE: layer 1 carries no fcs snapshot; these are the
# figures this file derives that layer 1 (or a sibling fcs reads) also states
TOL_ROC_FRAC = 0.05          # RoC: prop's BEMT/motor vs layer 1's table x factor — stated tolerance
TOL_WHM_FRAC = 0.15          # Wh/m: prop's trim map vs layer 1's cruise chain — stated tolerance
TOL_PITOT_FRAC = 0.05        # pitot heater: sys's budget vs env's need — stated tolerance


def convergence():
    whm_pd = wh_per_metre(use_prop=False)["up"]
    rows = [("RoC at the design point, full throttle (m/s)", CLIMB_DESIGN["roc"], CLIMB_DESIGN["roc_pd"],
             TOL_ROC_FRAC, "prop.wot_point vs pd.shaft_power_available"),
            ("Wh per metre of climb at cruise (Wh/m)", WH_PER_M_CLIMB, whm_pd, TOL_WHM_FRAC,
             "prop.trim_point vs pd's cruise chain"),
            ("pitot heater, icing (W)", PITOT_HEAT_W, AIR_DATA["need"], TOL_PITOT_FRAC,
             "sys.PITOT_HEAT_W vs env.P_PITOT_ICING_W (A-23)")]
    out = []
    for lbl, a, b, tol, src in rows:
        d = a / b - 1.0
        out.append(dict(label=lbl, fcs=a, ref=b, delta=d, tol=tol, ok=abs(d) <= tol, src=src))
    return out


CONVERGENCE = convergence()


# ═══════════════════════════════ 10. SOFTWARE ASSURANCE ALLOCATION (DO-178C)
# (function, worst credible failure effect, failure-condition class, DO-178C level)
ASSURANCE = [
    ("inner loops, surface commands, servo drive", "loss of control, impact",
     "catastrophic", "A"),
    ("attitude / air-data / nav estimation (EKF)", "wrong state fed to the loops",
     "catastrophic", "A"),
    ("guidance: waypoints, terrain-follow, track", "flight into terrain, fly-away",
     "hazardous", "B"),
    ("contingency: lost link, geofence, RTH, bingo", "fly-away beyond the area",
     "hazardous", "B"),
    ("recovery: canopy deployment logic", "uncontrolled descent", "hazardous", "B"),
    ("propulsion: ESC command, energy monitor", "forced landing off the point", "major", "C"),
    ("payload: gimbal, Starlink, Jetson ISR", "loss of the mission product", "no effect", "E"),
    ("ground station display and command entry", "wrong command accepted", "major", "C"),
]


# ═══════════════════════════════════════════════════════════════ REPORTS
def _eigs_str(zs, k=6):
    """Roots as text; a conjugate pair is written once as a +/- bj."""
    out = []
    for z in zs:
        if z.imag < -1e-9:
            continue
        out.append(f"{z.real:+.3f}+/-{z.imag:.3f}j" if z.imag > 1e-9 else f"{z.real:+.4f}")
    return ", ".join(out[:k])


def _hdr(t):
    print()
    print("=" * 90)
    print(t)
    print("=" * 90)


def header_report():
    print("=" * 90)
    print("FISCHER 26E — LAYER 3 `fcs`: FLIGHT CONTROL LAWS, MARGINS, TERRAIN-FOLLOWING, THE NOTCH")
    print("=" * 90)
    print("  siblings imported (guarded):")
    for tag, have, what in SIBLINGS:
        print(f"    fischer26e_{tag + '.py':11s}{'FOUND ' if have else 'ABSENT'}  {what[:60]}")
    print(f"  MTOW {MTOW:.2f} kg (pd), cruise {V_CRUISE_TAS:.2f} m/s TAS at {pd.CRUISE_ALT:,.0f} m MSL "
          f"(pd, R-PD-VC), {H_AGL:,.0f} m AGL,")
    print(f"  {pd.T_ONSTATION_REQ:.1f} h on station required (pd.T_ONSTATION_REQ, in clear air per R-ENV-7), "
          f"span {B_SPAN:.2f} m, S {S_REF:.2f} m^2")


def models_report():
    _hdr("1. THE LINEAR MODELS  (dyn's state matrices + control columns built here)")
    print(f"  states: longitudinal (u, w, q, theta, h), stability axes; lateral (beta, p, r, phi, psi).")
    print(f"  control columns from dyn's C_L_de, C_m_de, C_l_da, C_n_da, C_n_dr, C_y_dr, C_l_dr with the")
    print(f"  same w-dot and I_xz-primed forms dyn's A uses; thrust along x with dyn's thrust-line offset.")
    print(f"  elevator in the loops is NOSE-UP positive (de_nu = -de, dyn's C_m_de {P_REF['M']['dl']['Cm_de']:+.4f}/rad)")
    print()
    print(f"  {'condition':30s}{'fit':>4s}{'V m/s':>7s}{'q Pa':>7s}{'M_de':>8s}{'Z_de':>7s}{'L_da':>8s}"
          f"{'N_da':>7s}{'N_dr':>7s}{'M_T':>8s}")
    for P in PLANTS:
        c = P["ctrl"]
        print(f"  {P['label'][:29]:30s}{P['fit']:4d}{P['V']:7.2f}{P['q']:7.1f}{c['M_de']:8.2f}{c['Z_de']:7.2f}"
              f"{c['L_da']:8.1f}{c['N_da']:7.2f}{c['N_dr']:7.2f}{P['BT'][2]:+8.4f}")
    print(f"  units: M_de 1/s^2 per rad, Z_de m/s^2 per rad, L/N 1/s^2 per rad (primed), M_T 1/(kg m) per N")
    print(f"  fit 0 = {dyn.INERTIA_BY_FIT[0][0]}; fit 5 = {dyn.INERTIA_BY_FIT[5][0]}")
    print()
    print("  open-loop roots, this file's Hessenberg-QR on dyn's A, against dyn's own char-poly roots:")
    for P in PLANTS[:3]:
        mine = eig(P["A"])
        print(f"    {P['label'][:30]:31s} long {_eigs_str(mine, 4)}")
        print(f"    {'':31s} lat  {_eigs_str(eig(P['Al']), 4)}")
    err = max(max(abs(a - b) for a, b in zip(eig(P["A"]), sorted(P["M"]["eig_long"], key=lambda z: (round(z.real, 9),
              round(z.imag, 9))))) for P in PLANTS)
    print(f"    worst disagreement with dyn over all {len(PLANTS)} conditions: {err:.1e} 1/s")
    print()
    print("  SENSORS AND ACTUATORS IN EVERY LOOP")
    print(f"    gyro (p, q, r) and AHRS attitude: first-order {F_GYRO_LPF_HZ:.0f} Hz digital LPF (tau {TAU_GYRO*1000:.1f} ms, ASSUMED)")
    print(f"    height: EKF (baro + accel) lag {TAU_ALT_EST:.2f} s (ASSUMED); airspeed filter {TAU_AIRSPEED:.2f} s (ASSUMED)")
    print(f"    GNSS track: {T_GNSS_S:.2f} s latency as a 2nd-order Pade delay (ASSUMED)")
    print(f"    computation + IMU sample + servo pulse: {T_DELAY_S*1000:.1f} ms, 2nd-order Pade ({'sys' if HAVE_SYS else 'ASSUMED'})")
    print(f"    servo: 2nd order, {SERVO_BW_HZ:.0f} Hz ({W_SERVO:.1f} rad/s), zeta {SERVO_ZETA} ({'sys' if HAVE_SYS else 'ASSUMED'})")
    print(f"    thrust: first-order {TAU_THRUST:.2f} s (ASSUMED)")
    for p in dyn.ACT_PICKS:
        k = p["surface"].split()[0]
        print(f"    {p['surface']:23s}{p['servo'][0]:29s}{SERVO_RATE[k]:5.0f} deg/s: linear below "
              f"{SERVO_LIN_AMP_DEG[k]:4.1f} deg")
    print(f"    (dyn's servo picks, no-load slew; below that amplitude at {SERVO_BW_HZ:.0f} Hz the servo is not rate-limited)")
    print(f"    structural mode in each gyro path: 1 mode, zeta {ZETA_STRUCT}, modal gain {G_MODE} x the rigid")
    print(f"    reference gain ({'sys' if HAVE_SYS else 'ASSUMED'}); wing {F_WING_HZ:.2f} Hz ({F_WING_SRC}) in the roll gyro,")
    print(f"    tail heave {F_TAIL_HZ:.2f} Hz ({F_TAIL_SRC}) in the pitch gyro")


def gains_report():
    _hdr("2. THE CONTROL LAWS AND THEIR GAINS  (successive loop closure at the design cruise, full fit)")
    print("  longitudinal: theta_cmd = -K_h h_m;  q_cmd = K_th (1 + w_i/s)(theta_cmd - theta_m);")
    print("                de_nu = s K_q (q_cmd - N_tail(q_m));  T = K_V (1 + w_iV/s)(V_cmd - V_m)")
    print("  lateral:      phi_cmd = -K_chi chi_m (GNSS course);  p_cmd = K_phi (phi_cmd - phi_m);")
    print("                da = s K_p (p_cmd - N_wing(p_m));  dr = -s K_r washout(r_m)")
    print("  reversion:    q_cmd = K_Ve (1 + T_Ve s) V_m (airspeed on elevator, throttle held) when the")
    print("                attitude reference is lost; roll keeps its rate loop and yaw damper")
    print(f"  s = q_ref/q (q_ref {Q_REF:.1f} Pa) x, in the DESIGN LAW, the fit factor: the fit's rate-loop DC")
    print(f"  gain normalised to the full fit's (it carries I_yy / I_xx AND the fit's static margin):")
    for fit, (fe, fa) in sorted(FIT_SCHED.items()):
        t = dyn.INERTIA_BY_FIT[fit][1]
        print(f"    fit {fit}  {dyn.INERTIA_BY_FIT[fit][0][:44]:45s} I_xx {t['Ixx']:6.2f} I_yy {t['Iyy']:6.2f} kg m^2, "
              f"CG {t['cg_frac']:.0%} MAC -> pitch x{fe:.3f}, roll x{fa:.3f}")
    print()
    print(f"  rules (ASSUMED separations): inner <= servo/{N_SEP_ACT:.0f} and <= band-low-edge f1/{XOVER_RULE:.0f}; "
          f"attitude = inner/{N_SEP:.0f};")
    print(f"  outer = attitude/{N_SEP_OUTER:.0f}; PI zeros at crossover/{N_INT:.0f}; yaw damper for dutch-roll zeta "
          f"{ZETA_DR_TARGET} with the roll loops closed; reversion speed loop at the altitude loop's crossover,")
    print(f"  lead zero at crossover/{N_LEAD_VE:.0f}. The DESIGN LAW caps each inner gain at the structural ceiling of "
          f"section 5.")
    rows = [("K_q", "rad/(rad/s)", "q", "pitch-rate"), ("K_th", "1/s", "theta", "attitude"),
            ("K_h", "rad/m", "h", "altitude"), ("K_V", "N/(m/s)", "V", "airspeed"),
            ("K_Ve", "rad/s/(m/s)", "Ve", "reversion speed"), ("K_p", "rad/(rad/s)", "p", "roll-rate"),
            ("K_phi", "1/s", "phi", "bank"), ("K_chi", "rad/rad", "chi", "track"),
            ("K_r", "rad/(rad/s)", None, f"yaw damper, washout {TAU_WASHOUT:.1f} s")]
    print(f"  {'gain':7s}{'unit':13s}{'nominal':>10s}{'wc r/s':>8s}{'DESIGN':>10s}{'wc r/s':>8s}  loop")
    for nm, u, k, lbl in rows:
        def wc(t):
            return f"{t[k]:8.3f}" if k and t.get(k) else f"{'--' if not k else 'none':>8s}"
        print(f"  {nm:7s}{u:13s}{GAINS_NOM[nm]:10.4f}{wc(W_TARGET_NOM)}{GAINS[nm]:10.4f}{wc(W_TARGET)}  {lbl}")
    print(f"  PI zeros: attitude {GAINS_NOM['w_ith']:.3f} / {GAINS['w_ith']:.3f} rad/s, airspeed {GAINS_NOM['w_iV']:.3f} / "
          f"{GAINS['w_iV']:.3f} rad/s (nominal / design); T_Ve {GAINS['T_Ve']:.2f} s")
    for ax, key in (("pitch", "q"), ("roll", "p")):
        if INNER_CAPPED[key]:
            print(f"  design law, {ax}: the rule's crossover ({(TGT_Q_RULE if key == 'q' else TGT_P_RULE_DL):.2f} rad/s) is "
                  f"above the structural ceiling; the gain is capped there -> "
                  + (f"{W_TARGET[key]:.2f} rad/s" if W_TARGET[key] else "NO crossover (a rate damper, loop gain < 1)"))


def _m_cells(m):
    wc = f"{m['wc'][0]:6.2f}" if m["wc"] else f"{'none':>6s}"
    pm = f"{m['pm'][1]:6.1f}" if m["pm"] else f"{'|L|<1':>6s}"
    gu = f"{m['gm_up'][1]:6.1f}" if m["gm_up"] else f"{'--':>6s}"
    gd = f"{-m['gm_down'][1]:6.1f}" if m["gm_down"] else f"{'--':>6s}"
    return wc, pm, gu, gd


W_STRUCT_LO = TWO_PI * min(F_TAIL_BAND[0], F_WING_BAND[0])      # rad/s, the lowest structural band edge


def failure_class(m):
    """Why a cell fails: the frequency of the governing crossing, classed."""
    cands = []
    if m["pm"] and m["pm"][1] < PM_REQ_DEG:
        cands.append(("PM", PM_REQ_DEG - m["pm"][1], m["pm"][0]))
    if m["gm_up"] and m["gm_up"][1] < GM_REQ_DB:
        cands.append(("GM", GM_REQ_DB - m["gm_up"][1], m["gm_up"][0]))
    if m["gm_down"] and -m["gm_down"][1] < GM_REQ_DB:
        cands.append(("GM-", GM_REQ_DB + m["gm_down"][1], m["gm_down"][0]))
    kind, deficit, w = max(cands, key=lambda c: c[1] / (PM_REQ_DEG if c[0] == "PM" else GM_REQ_DB))
    cls = ("structural (the mode through the notch)" if w > 0.5 * W_STRUCT_LO else
           "phugoid / low-frequency" if w < 1.0 else "rigid-body")
    return kind, deficit, w, cls


def _margin_table_report(table, breaks, title):
    for ci, P in enumerate(PLANTS):
        print()
        print(f"  {title} — CONDITION {ci + 1}: {P['label']}, fit {P['fit']}, V {P['V']:.2f} m/s, "
              f"q-schedule x{P['sched']:.2f}")
        print(f"    {'loop':38s}{'wc':>7s}{'PM':>7s}{'GM+':>7s}{'GM-':>7s}  verdict")
        for key, lbl, axis, loops, brk in breaks:
            m = table[ci][key]
            wc, pm, gu, gd = _m_cells(m)
            v = "MET" if m["ok"] else "FAILED"
            if not m["ok"]:
                kind, deficit, w, cls = failure_class(m)
                v += f" -{deficit:.1f}{'deg' if kind == 'PM' else 'dB'} @{w:.2f}"
            elif m["pm"] and m["wc"] and m["pm"][0] != m["wc"][0]:
                v += f" (PM at {m['pm'][0]:.2f})"
            print(f"    {lbl:38s}{wc:>7s}{pm:>7s}{gu:>7s}{gd:>7s}  {v}")


def a37_reevaluation():
    """v1's A-37 cells on the new plants, on the law they were found on."""
    fit5 = [ci for ci, P in enumerate(PLANTS) if P["fit"] == 5]
    a_cells = [(ci, MARGINS_NOM[ci]["a_all"]) for ci in fit5]
    q_cells = [(ci, MARGINS_NOM[ci]["q"]) for ci in range(len(PLANTS))]
    q_low_fail = [ci for ci, m in q_cells if m["pm"] and m["pm"][1] < PM_REQ_DEG and m["pm"][0] < 1.0]
    return dict(a_ok=all(m["ok"] for ci, m in a_cells), a_worst=min(m["gm_up"][1] for ci, m in a_cells if m["gm_up"]),
                ixx_ratio=dyn.INERTIA_BY_FIT[5][1]["Ixx"] / dyn.INERTIA_BY_FIT[0][1]["Ixx"],
                q_fail=[ci for ci, m in q_cells if not m["ok"]], q_low_fail=q_low_fail,
                rev_ok=all(MARGINS[ci][k]["ok"] for ci in range(len(PLANTS)) for k in ("q_rev", "Ve")))


A37 = a37_reevaluation()


def margins_report():
    _hdr("3. STABILITY MARGINS — MIL-F-9490D: 6 dB / 45 deg on every loop, broken one at a time")
    print(f"  L(jw) swept {W_LO:g}..{W_HI:g} rad/s ({len(W_GRID)} points, dense round the structural modes),")
    print(f"  crossings refined by bisection. wc = rigid-body gain crossover rad/s; PM = the smallest")
    print(f"  distance of any crossover from -1, deg; GM+ = gain-increase margin dB; GM- = gain-reduction")
    print(f"  margin dB (low-frequency phase crossings with |L| > 1: integrators, the unstable spiral).")
    print(f"  Condition {len(PLANTS)} is R-ENV-7's icing speed floor ({V_ICE_FLOOR_SRC}), flown on the clean law.")
    print()
    print("  3a. THE NOMINAL LAW — v1's rules on the re-baselined plants: q schedule only, flutter's")
    print("      published notches, inner crossover on the mode's band edge. What A-37 found, re-run.")
    _margin_table_report(MARGINS_NOM, BREAKS_NOM, "NOMINAL")
    nc = len(PLANTS) * len(BREAKS_NOM)
    print()
    print(f"  NOMINAL LAW: {nc} cells, {nc - N_FAIL_NOM} MET, {N_FAIL_NOM} FAILED; closed loop {CL_VERDICT_NOM}")
    classes = {}
    for ci in range(len(PLANTS)):
        for k, *_ in BREAKS_NOM:
            m = MARGINS_NOM[ci][k]
            if not m["ok"]:
                classes.setdefault(failure_class(m)[3], []).append(f"C{ci + 1} {k}")
    for cls, cells in sorted(classes.items()):
        print(f"    {cls}: {', '.join(cells)}")
    a = A37
    print(f"  A-37 RE-EVALUATED on the new plants: the fit-5 aileron cells "
          f"{'now MEET 6 dB' if a['a_ok'] else 'still FAIL'} (worst GM+ {a['a_worst']:.2f} dB; fit 5 I_xx is "
          f"{a['ixx_ratio']:.3f} x fit 0's);")
    print(f"  the pitch-rate-alone loop (v1's reversion) fails at {len(a['q_fail'])} of {len(PLANTS)} conditions; its PM "
          f"at the phugoid crossing")
    print(f"  is short of {PM_REQ_DEG:.0f} deg at {len(a['q_low_fail'])} of them (the structural GM is the larger "
          f"deficit elsewhere).")
    print()
    print("  3b. THE DESIGN LAW — fit schedule, the searched notch sets, sys's roll ceiling, inner gains")
    print("      at the structural ceiling, the re-tuned reversion (airspeed on elevator, throttle held).")
    _margin_table_report(MARGINS, BREAKS, "DESIGN")
    nc = len(PLANTS) * len(BREAKS)
    print()
    print(f"  DESIGN LAW: {nc} cells, {nc - N_FAIL} MET, {N_FAIL} FAILED; closed loop {CL_VERDICT}")
    classes = {}
    for ci in range(len(PLANTS)):
        for k, *_ in BREAKS:
            m = MARGINS[ci][k]
            if not m["ok"]:
                classes.setdefault(failure_class(m)[3], []).append(f"C{ci + 1} {k}")
    for cls, cells in sorted(classes.items()):
        print(f"    FAILED, {cls}: {', '.join(cells)}")
    print(f"  the reversion rows: {'all MET' if a['rev_ok'] else 'NOT all met'} — the pitch-rate-only law's phugoid "
          f"crossing is gone once airspeed feeds the elevator.")
    print(f"  what the design law costs: pitch-rate crossover {W_TARGET_NOM['q']:.2f} -> {W_TARGET['q']:.2f} rad/s, "
          f"roll-rate {W_TARGET_NOM['p']:.2f} -> "
          + (f"{W_TARGET['p']:.2f}" if W_TARGET["p"] else "none") +
          f" rad/s, altitude {W_TARGET_NOM['h']:.2f} -> {W_TARGET['h']:.2f} rad/s, track {W_TARGET_NOM['chi']:.2f} -> "
          f"{W_TARGET['chi']:.2f} rad/s")


def closed_loop_report():
    _hdr("4. CLOSED-LOOP POLES — every loop closed, both axes, every condition")
    print(f"  {'condition':32s}{'fit':>4s}{'n':>4s}{'nominal Re':>11s}{'design Re':>11s}"
          f"{'DR wn / zeta':>15s}  verdict")
    zetas = []
    for ci, P in enumerate(PLANTS):
        el, ea = CLOSED[ci]
        d = dutch_roll_of(ea, P["M"]["lat"]["dr"]["wn"])
        zetas.append(d["zeta"] if d else None)
        ds = f"{d['wn']:.2f} / {d['zeta']:.3f}" if d else "--"
        print(f"  {P['label'][:31]:32s}{P['fit']:4d}{len(el) + len(ea):4d}{CL_MAX_RE_NOM[ci]:11.4f}{CL_MAX_RE[ci]:11.4f}"
              f"{ds:>15s}  {'stable' if CL_STABLE[ci] else 'UNSTABLE'}")
    print(f"  (max Re = the rightmost closed-loop root, 1/s; DR = the dutch roll, design law)")
    print(f"  -> nominal law {CL_VERDICT_NOM}; DESIGN LAW {CL_VERDICT}.")
    if CL_VERDICT == "ALL STABLE":
        print(f"  the open-loop spiral ({P_REF['M']['lat']['spiral']['lam']:+.4f} 1/s, T_double {dyn.SPIRAL_T2:.1f} s, dyn "
              f"R-DYN-5) is closed by the bank loop:")
        print(f"  R-DYN-5's 'fcs demonstrates a bank hold' branch is met ANALYTICALLY, flight test R-FCS-4.")
    else:
        print("  R-DYN-5's 'fcs demonstrates a bank hold' branch is NOT met: a closed-loop root is unstable.")
    el, ea = CLOSED[REF]
    rig_l = sorted([z for z in el if abs(z.imag) < 20.0], key=lambda z: -z.real)
    rig_a = sorted([z for z in ea if abs(z.imag) < 20.0], key=lambda z: -z.real)
    print(f"  design cruise, full fit: {len(el)} longitudinal roots, slowest {_eigs_str(rig_l, 3)}")
    print(f"                          {len(ea)} lateral roots, slowest {_eigs_str(rig_a, 3)}")
    req = dyn.MIL_DR["B"][0][0]
    zmin = min(z for z in zetas if z is not None) if any(z is not None for z in zetas) else None
    if zmin is not None:
        print(f"  dutch roll closed loop zeta >= {zmin:.3f} at every condition against R-DYN-3's {req:.2f} (open loop "
              f"{ROLL_CHECK['zeta_dr_open']:.3f}): {'MET' if zmin >= req else 'NOT MET'}")


def notch_report():
    _hdr("5. THE STRUCTURAL NOTCHES — flutter's first modes, now close together, and what they cost")
    print(f"  modes (flutter): tail heave {F_TAIL_HZ:.2f} Hz band {F_TAIL_BAND[0]:.2f}-{F_TAIL_BAND[1]:.2f} (pitch gyro); "
          f"wing bending {F_WING_HZ:.2f} Hz band")
    print(f"  {F_WING_BAND[0]:.2f}-{F_WING_BAND[1]:.2f} (roll gyro); tail pitch {F_TAIL_PITCH_HZ:.2f} Hz band "
          f"{F_TAIL_PITCH_BAND[0]:.2f}-{F_TAIL_PITCH_BAND[1]:.2f} (pitch gyro); tail roll {F_TAIL_ROLL_HZ:.2f} Hz "
          f"(roll gyro)")
    print(f"  structural criterion (sys, MIL-F-9490D): inner-loop |L| <= {-GM_STRUCT_DB:.0f} dB over 0.7-1.4 f of the mode, "
          f"one mode per gyro path, zeta {ZETA_STRUCT}, modal gain {G_MODE} x the rigid DC gain")
    for N, name in ((NOTCH_ROLL_NOM, "ROLL, nominal law, flutter's published notch"),
                    (NOTCH_PITCH_NOM, "PITCH, nominal law, flutter's published notch"),
                    (NOTCH_ROLL, "ROLL, DESIGN LAW notch set"), (NOTCH_PITCH, "PITCH, DESIGN LAW notch set")):
        print()
        print(f"  {name}: " + ", ".join(f"{n[0] / TWO_PI:.2f} Hz zeta_p {n[2]:.3f} (-3 dB {2 * n[2] * n[0] / TWO_PI:.2f} Hz)"
                                        for n in N["ns"]) + f", {NOTCH_DEPTH_DB:.0f} dB deep")
        if N["wc"] is not None:
            print(f"    rigid crossover {N['wc']:.2f} rad/s ({N['wc'] / TWO_PI:.2f} Hz) = f1 / {TWO_PI * N['f0'] / N['wc']:.1f}; "
                  f"notch phase there {N['cost']:+.2f} deg (a COST: negative)")
        else:
            print(f"    NO crossover: |L| stays below 1 (peak {N['m_on']['peak_db']:+.1f} dB) — this gyro path is a rate "
                  f"damper, so the notch costs no crossover phase; the structural peaks below are what it is for")

        def _pm(m):
            return f"{m['wc'][1]:.1f} deg" if m["wc"] else "no crossover"
        print(f"    rigid loop PM {_pm(N['m_rigid'])} without the notch, {_pm(N['m_rigid_n'])} with it; "
              f"with the mode too {_pm(N['m_on'])}")
        print(f"    peak |L| with the mode at:     {'with notch':>12s}{'no notch':>11s}   (required <= {-GM_STRUCT_DB:.0f} dB)")
        for lbl, (f, on, off) in N["peaks"].items():
            print(f"      {lbl:12s} {f:6.2f} Hz{'':8s}{on:12.1f}{off:11.1f}   {'MET' if on <= -GM_STRUCT_DB else 'FAILED'}")
        if N["delta_ok"] is not None:
            cov = N["delta_ok"] >= N["half"] - 1e-9
            print(f"    holds {GM_STRUCT_DB:.0f} dB while the mode is within +/- {N['delta_ok']:.2f} Hz of centre; flutter's band "
                  f"is +/- {N['half']:.2f} Hz: {'COVERED' if cov else 'the GVT must pin f1 that closely (R-FCS-2)'}")
        else:
            print(f"    even on the nominal mode the notch does not hold {GM_STRUCT_DB:.0f} dB at this gain")
    o = ONE_NOTCH
    print()
    print(f"  CAN ONE NOTCH COVER BOTH? The tail-heave and wing modes are {o['gap']:.2f} Hz apart; one notch spanning")
    print(f"  {o['lo']:.2f}-{o['hi']:.2f} Hz (centre {o['fc']:.2f} Hz, zeta_p {o['zp']:.3f}) in both gyro paths, design-law gains:")
    for ax, lbl in (("long", "pitch"), ("lat", "roll")):
        r = o[ax]
        cst = f"{r['cost']:+.1f} deg at {r['wc']:.2f} rad/s" if r["wc"] else "no crossover"
        print(f"    {lbl:6s} worst peak over its band {r['peak']:+6.1f} dB   phase {cst}")
    print(f"    -> {'YES: one notch holds both' if o['covers'] else 'NO: a notch as wide as both bands is too shallow at each band edge'}"
          f"{'' if o['covers'] else '; the design law keeps one set per gyro path'}")
    ceil_txt = (f"{SYS_WC_CEILING:.2f} rad/s" if SYS_WC_CEILING else "absent")
    print()
    print(f"  sys's crossover ceiling (R-SYS-9, f_struct/{XOVER_RULE:.0f} on the lowest mode): {ceil_txt}; this file's v1 roll "
          f"rule gives {TGT_P_RULE:.2f} rad/s")
    print(f"    -> {'the ceiling BINDS the roll rule' if SYS_CEILING_BINDS else 'the ceiling does not bind the roll rule'}"
          f"{' (' + format(TGT_P_RULE / SYS_WC_CEILING - 1, '+.1%') + ')' if SYS_WC_CEILING else ''}; the design law "
          f"takes min(rule, ceiling) = {TGT_P_RULE_DL:.2f} rad/s — and then the structural ceiling below binds harder")
    s = DL_SEARCH
    print()
    print(f"  THE DESIGN LAW'S SEARCH — admissible inner gain K_max = 10^(-{GM_STRUCT_DB:.0f}/20) / max|L_unit| over "
          f"{N_MODE_POS} mode positions per band,")
    print(f"  all {len(PLANTS)} conditions, fit schedule on; wc = the crossover K_max allows; phase = the notches at that wc "
          f"(budget {NOTCH_PHASE_BUDGET_DEG:.0f} deg)")
    print(f"    PITCH (tail heave + tail pitch notches, both bands):")
    print(f"      {'zeta_p heave':>13s}{'zeta_p pitch':>13s}{'K_max':>9s}{'wc r/s':>9s}{'phase deg':>11s}")
    for r in s["q"]:
        mark = "  <- design law" if r is s["pick_q"] else ""
        wc = f"{r['wc']:9.2f}" if r["wc"] else f"{'none':>9s}"
        cst = f"{r['cost']:11.1f}" if r["cost"] is not None else f"{'--':>11s}"
        print(f"      {r['zp']:13.2f}{r['zs']:13.2f}{r['K_max']:9.3f}{wc}{cst}{mark}")
    print(f"    ROLL (wing notch; wing and tail-roll modes), on {s['roll_band_src']} "
          f"{s['roll_band'][0]:.2f}-{s['roll_band'][1]:.2f} Hz:")
    if s["roll_band_src"] != "flutter's band":
        print(f"      on flutter's full band {F_WING_BAND[0]:.2f}-{F_WING_BAND[1]:.2f} Hz NO width leaves the roll-rate loop a "
              f"crossover: the law rests on the GVT (+/- {GVT_TOL:.0%})")
    print(f"      {'zeta_p':>13s}{'K_max':>9s}{'wc r/s':>9s}{'phase deg':>11s}")
    for r in s["p"]:
        mark = "  <- design law" if r is s["pick_p"] else ""
        wc = f"{r['wc']:9.2f}" if r["wc"] else f"{'none':>9s}"
        cst = f"{r['cost']:11.1f}" if r["cost"] is not None else f"{'--':>11s}"
        print(f"      {r['zp']:13.2f}{r['K_max']:9.3f}{wc}{cst}{mark}")
    print(f"    design law as built (yaw damper in): worst structural peak pitch {DL_STRUCT_PEAK_DB['long']:+.1f} dB, "
          f"roll {DL_STRUCT_PEAK_DB['lat']:+.1f} dB")
    print(f"    (the fit schedule matters here: fit 5's aft CG gives it {PLANTS[3]['k_ref_e'] / P_REF['k_ref_e']:.2f}x the "
          f"full fit's pitch DC gain, so the modal path — ASSUMED proportional to it — is that much stronger)")
    rc = ROLL_CHECK
    print()
    print("  CAN THE NOTCHED ROLL LOOP STILL CONTROL THE MODES DYN GIVES?")
    wc_txt = f"{rc['wc']:.2f} rad/s = {rc['wc'] / rc['roll_break']:.2f} x the break" if rc["wc"] else "none (rate damper)"
    print(f"    roll mode: tau_R {1 / rc['roll_break']:.3f} s (dyn), break {rc['roll_break']:.1f} rad/s; roll-rate crossover {wc_txt}")
    print(f"      -> {'the loop can shape the roll mode' if rc['shape_roll'] else 'the loop CANNOT shape the roll mode'} "
          f"(sys's rule: >= {ROLL_CTRL_RULE:.0f} x the break; sys.ROLL_RULE_MET "
          f"{'agrees' if rc['sys_agrees'] else 'DISAGREES'})"
          + ("" if rc["shape_roll"] else f"; the airframe's own roll mode is Level {P_REF['M']['lvl_roll']} and needs no loop"))
    print(f"    dutch roll: {rc['wn_dr']:.2f} rad/s; crossover / w_dr {(rc['wc'] or 0.0) / rc['wn_dr']:.1f} "
          f"({'>=' if rc['over_dr'] else '<'} {ROLL_CTRL_RULE:.0f}); closed-loop zeta "
          f"{rc['dr_cl']['zeta']:.3f} (the yaw damper does the work)" if rc["dr_cl"] else "    dutch roll: not identified")
    print(f"    spiral: open-loop root {rc['spiral']:+.4f} 1/s; bank-loop crossover {rc['w_phi']:.2f} rad/s = "
          f"{rc['w_phi'] / rc['spiral']:.0f} x it: {'held' if rc['w_phi'] > ROLL_CTRL_RULE * rc['spiral'] else 'NOT held'}")


def turbulence_report():
    _hdr("6. TURBULENCE THROUGH THE AUTOPILOT, AND THE GIMBAL AGAINST THE AIRFRAME")
    print(f"  dyn's Dryden case (sigma {dyn.SIGMA_TURB_MODERATE:.2f} m/s, L {dyn.L_DRYDEN:.0f} m) and gust columns, "
          f"{N_PSD}-point log grid; design cruise, full fit, design law")
    print(f"    {'':28s}{'q_rms deg/s':>13s}{'p_rms deg/s':>13s}")
    print(f"    {'open loop, this grid':28s}{Q_RMS_OPEN / DEG:13.2f}{P_RMS_OPEN / DEG:13.2f}")
    print(f"    {'open loop, dyn':28s}{dyn.Q_RMS_CRUISE / DEG:13.2f}{dyn.P_RMS_CRUISE / DEG:13.2f}")
    print(f"    {'all loops closed':28s}{Q_RMS_CLOSED / DEG:13.2f}{P_RMS_CLOSED / DEG:13.2f}")
    print(f"  the autopilot takes {1 - Q_RMS_CLOSED / Q_RMS_OPEN:.0%} off the pitch rate and {1 - P_RMS_CLOSED / P_RMS_OPEN:.0%} "
          f"off the roll rate the turret sees")
    ok = P_RMS_CLOSED <= P_RMS_GIM1_LIMIT
    print(f"  R-DYN-GIM-1 option 3 (fcs holds p_rms <= {P_RMS_GIM1_LIMIT / DEG:.2f} deg/s, the EO blur budget): "
          f"{'MET' if ok else 'NOT MET'} — closed loop {P_RMS_CLOSED / DEG:.2f} deg/s = {P_RMS_CLOSED / P_RMS_GIM1_LIMIT:.1f}x it.")
    rb = ROLL_CHECK["roll_break"]
    if not ok:
        wtxt = f"{W_TARGET['p']:.1f} rad/s" if W_TARGET["p"] else "no crossover at all"
        print(f"  The roll-rate loop is held by the structure to {wtxt},")
        print(f"  {'below' if (W_TARGET['p'] or 0.0) < rb else 'above'} the airframe's own roll break ({rb:.0f} rad/s): "
              f"it cannot out-damp C_l_p. The fcs branch")
        print(f"  of R-DYN-GIM-1 is closed as NOT AVAILABLE; the turret's own stabilisation carries it.")
    print()
    gim = dyn.GIMBAL_F_C_CLASS
    print(f"  gimbal stabilisation crossover {gim:.0f} Hz (dyn class figure) against:")
    print(f"    the short period {dyn.SP_WN:.2f} rad/s = {F_SP_HZ:.2f} Hz        -> x{GIMBAL_OVER_SP:.0f}")
    print(f"    the pitch-rate loop crossover {W_TARGET['q'] / TWO_PI:.2f} Hz     -> x{GIMBAL_OVER_Q_LOOP:.0f}")
    modes = (F_TAIL_HZ, F_WING_HZ, F_TAIL_PITCH_HZ)
    above = all(gim > f for f in modes)
    print(f"    the structural modes {', '.join(f'{f:.2f}' for f in modes)} Hz: the gimbal loop crosses "
          f"{'ABOVE all of them' if above else 'among them'}")
    print(f"  the airframe loops and the gimbal loop are separated by "
          f"{'more than' if GIMBAL_OVER_Q_LOOP > 10 else 'LESS than'} a decade:")
    print(f"  {'they do not interact through the rigid body' if GIMBAL_OVER_Q_LOOP > 10 else 'they interact'}. "
          f"The turret's own loop needs the same notches (or a")
    print(f"  mount that isolates them) — R-FCS-8. dyn's requirement for the EO ID channel is "
          f"{dyn.F_C_REQ_EO:.0f} Hz (R-DYN-GIM-2);")
    print(f"  the closed-loop base rate above is {Q_RMS_CLOSED / dyn.Q_RMS_CRUISE:.2f} of the open-loop one dyn sized it on.")


def terrain_report():
    _hdr(f"7. TERRAIN-FOLLOWING AT {H_AGL:,.0f} m AGL")
    src = "prop.wot_point (BEMT + motor, full throttle)" if HAVE_PROP else "pd.shaft_power_available"
    print(f"  maximum followable terrain slope = asin(RoC_max / V) at layer 1's cruise speed at each altitude;")
    print(f"  RoC from {src}; pd's shaft-power model (table x MOTOR_POWER_FACTOR) for comparison")
    print(f"    {'terrain m':>10s}{'MSL m':>8s}{'V m/s':>8s}{'RoC m/s':>9s}{'pd RoC':>8s}{'slope deg':>11s}{'grad %':>8s}"
          f"{'hot RoC':>9s}{'hot deg':>9s}")
    for e, c, h in zip(TERRAIN_ELEVS, CLIMB_TABLE, CLIMB_TABLE_HOT):
        print(f"    {e:10.0f}{c['h']:8.0f}{c['V']:8.2f}{c['roc']:9.2f}{c['roc_pd']:8.2f}{c['gamma_deg']:11.2f}"
              f"{100 * c['grad']:8.1f}{h['roc']:9.2f}{h['gamma_deg']:9.2f}")
    rocs = [c["roc"] for c in CLIMB_TABLE]
    i_pk = max(range(len(rocs)), key=lambda i: rocs[i])
    why = (f"RoC itself peaks at {CLIMB_TABLE[i_pk]['h']:,.0f} m MSL, but the cruise speed rises faster than the RoC"
           if 0 < i_pk < len(rocs) - 1 else
           "RoC falls with altitude" if i_pk == 0 else "the cruise speed rises faster than the RoC")
    print(f"  hot = ISA {pd.DT_HOT:+.0f} K. At the design point the aircraft follows {MAX_TERRAIN_SLOPE_DEG:.1f} deg "
          f"({100 * MAX_TERRAIN_GRAD:.1f}%) of terrain at")
    print(f"  cruise speed and full throttle; the slope limit falls with altitude ({why}),")
    print(f"  and faster on the hot day. Steeper terrain is followed only with DEM preview.")
    w = WH_M
    print()
    print(f"  ENERGY: every metre of climb at cruise speed costs {w['up']:.3f} Wh (prop trim map at {ROC_WH_PROBE:.1f} m/s: "
          f"{w['P0']:.0f} -> {w['Pc']:.0f} W);")
    print(f"  the potential energy is {w['ideal']:.3f} Wh/m, so the chain is {w['eta_chain']:.0%} efficient in the climb "
          f"increment. A metre")
    print(f"  of climb costs {STATION_S_PER_M:.2f} s of station at {pd.P_CRUISE_W:.0f} W; 100 m of AGL command = "
          f"{100 * WH_PER_M_CLIMB:.1f} Wh = {100 * STATION_S_PER_M / S_PER_MIN:.1f} min.")
    print(f"  A powered-back descent at the same rate saves {w['down']:.3f} Wh/m ({w['down'] / w['up']:.0%} of the climb) "
          f"while the")
    print(f"  descent gradient stays under D/W = {RIDGES[0]['dw']:.3f}; steeper and the rest is thrown away.")
    print()
    print(f"  THE {RIDGE_H:.0f} m RIDGE at design cruise (RoC {CLIMB_DESIGN['roc']:.2f} m/s, V {CLIMB_DESIGN['V']:.2f} m/s):")
    print(f"    {'flank':>7s}{'run km':>8s}{'reactive AGL min m':>20s}{'preview start km':>18s}{'climb Wh':>10s}"
          f"{'back Wh':>9s}{'net Wh':>8s}")
    for r in RIDGES:
        print(f"    {100 * r['flank']:6.0f}%{r['run'] / 1000:8.2f}{r['agl_min']:20.0f}{r['preview'] / 1000:18.2f}"
              f"{r['E_up']:10.1f}{r['E_back']:9.1f}{r['E_up'] - r['E_back']:8.1f}")
    r2 = RIDGES[2]
    print(f"    the climb takes {RIDGES[0]['t_climb']:.0f} s whatever the flank; on a reactive loop a "
          f"{100 * r2['flank']:.0f}% flank eats {r2['agl_loss']:.0f} m of the {H_AGL:,.0f} m")
    print(f"    AGL (the airframe stays {ARMING['station_margin']:,.0f} m above rec's upset floor; a GSD change of "
          f"{r2['agl_loss'] / H_AGL:.0%} for the sensor); with DEM preview")
    print(f"    the climb starts up to {RIDGES[-1]['preview'] / 1000:.1f} km before the flank foot and AGL is held.")
    a = ALT_BUDGET
    print()
    print(f"  ALTITUDE LOOP vs DEM (design law): crossover {a['w_h']:.2f} rad/s, velocity constant K_v {a['Kv']:.3f} 1/s -> "
          f"a ramp at the max")
    print(f"  climb rate is followed {a['e_ramp']:.0f} m low (type-1 loop). AGL knowledge (isr): GNSS-DEM {a['s_gnss']:.1f} m, "
          f"baro-DEM")
    dom = "tracking lag" if a["e_ramp"] > a["s_gnss"] else "DEM error"
    print(f"  {a['s_baro']:.1f} m 1-sigma, against the F.7E's {a['s_nordic']:.0f} m Nordic figure. On slopes {dom} "
          f"dominates;")
    print(f"  on the flat the DEM error is the AGL error. Neither matters to the airframe at {H_AGL:,.0f} m AGL.")


def failure_report():
    _hdr("8. FAILURE MODES, REVERSION, THE ENVELOPE LIMITS AND DEPLOYMENT ARMING")
    r = RATE_ONLY
    print("  RATE-ONLY REVERSION (attitude reference lost, gyros and air data kept):")
    print(f"    nominal (v1) law — pitch-rate damper + airspeed on THROTTLE: slowest longitudinal root, per condition:")
    print("      " + ", ".join(f"C{ci + 1} {x['long_max']:+.4f}" for ci, x in enumerate(RATE_ONLY_NOM)) + " 1/s")
    print(f"      -> {'stable' if REV_LONG_STABLE_NOM else 'a slow DIVERGENCE at every condition where it is positive: height and attitude run away'}")
    print(f"    DESIGN LAW — pitch-rate damper + airspeed on ELEVATOR (throttle held):")
    print("      " + ", ".join(f"C{ci + 1} {x['long_max']:+.4f}" for ci, x in enumerate(RATE_ONLY_ALL)) + " 1/s")
    if r["ph"]:
        print(f"      -> {'stable at every condition' if REV_LONG_STABLE else 'NOT stable everywhere'}; at cruise the "
              f"speed/phugoid pair is {r['ph'].real:+.3f}{r['ph'].imag:+.3f}j (zeta {r['ph_zeta']:.2f})")
    else:
        print(f"      -> {'stable at every condition' if REV_LONG_STABLE else 'NOT stable everywhere'}; slowest root at "
              f"cruise {r['slow'].real:+.4f} 1/s")
    if r["T2"]:
        print(f"    roll: spiral {r['lam_open']:+.4f} 1/s open loop -> {r['lam_spiral']:+.4f} with the rate loops: T_double "
              f"{r['T2']:.1f} s; a 1 deg")
        print(f"    bank reaches 30 deg in {r['t_1_to_30']:.0f} s. Rate damping gives no restoring moment in bank: rate-only is")
        print(f"    a SHORT-TERM reversion, handed to a second attitude source within {r['T2']:.0f} s — or dyn's R-DYN-5")
        print(f"    dihedral ({dyn.DIHEDRAL_FOR_L1_SPIRAL:.1f} deg) makes it hands-off.")
    else:
        print(f"    roll: spiral {r['lam_open']:+.4f} -> {r['lam_spiral']:+.4f} 1/s with the rate loops: stable hands-off.")
    d = DR
    print()
    print("  LOSS OF GNSS (dead reckoning on TAS + magnetometer heading + the last wind estimate):")
    print(f"    velocity error 1-sigma: wind {d['parts'][0]:.2f}, TAS {d['parts'][1]:.2f}, heading {d['parts'][2]:.2f} "
          f"-> {d['sigma_v']:.2f} m/s (ASSUMED sources)")
    print(f"    {'after':>10s}{'position 1-sigma m':>20s}{'AGL 1-sigma m':>16s}   (baro-DEM + DEM read at the wrong place,"
          f" {100 * MAX_TERRAIN_GRAD:.0f}% terrain)")
    for t, e, agl in d["rows"]:
        print(f"    {t / S_PER_MIN:7.0f} min{e:20.0f}{agl:16.0f}")
    print(f"    {DR_DRIFT_M_PER_MIN:.0f} m/min: after {d['rows'][1][0] / S_PER_MIN:.0f} min the position is "
          f"{d['rows'][1][1]:.0f} m out and the DEM is read at the wrong place;")
    print(f"    GNSS loss on station is a return-home event, not continue-mission. The altitude loop reverts")
    print(f"    to baro-DEM ({ALT_BUDGET['s_baro']:.0f} m 1-sigma) at once.")
    e = ICE_ENV
    print()
    print(f"  THE ICING SPEED FLOOR AS AN ENFORCED ENVELOPE LIMIT (R-ENV-7: `ops` owns the rule, fcs enforces it):")
    print(f"    ISA at {pd.CRUISE_ALT:,.0f} m is {e['T_c']:+.1f} C: "
          f"{'INSIDE' if e['in_band_at_cruise'] else 'outside'} R-ENV-7's band, so any visible moisture on station sets the ice flag")
    print(f"    airspeed-command limiter: floor {V_MIN_CLEAN_TAS:.2f} m/s TAS clean (1.2 Vs, dyn), {V_ICE_FLOOR_TAS:.2f} m/s TAS "
          f"({V_ICE_FLOOR_EAS:.2f} EAS, {V_ICE_FLOOR_SRC}) with the ice flag,")
    print(f"    ceiling {e['ceil']:.2f} m/s TAS (V_D {V_D_EAS:.2f} m/s EAS, sd). Cruise is {V_CRUISE_TAS:.2f} m/s: the floor "
          f"{'BINDS — the law speeds up by ' + format(e['dv'], '.2f') + ' m/s on entry' if e['binds'] else 'does not bind'}.")
    if e["P_iced"] is not None:
        print(f"    at the floor: {e['P_iced']:.0f} W iced (env) against {pd.P_CRUISE_W:.0f} W clean cruise; shaft power "
              f"available {e['P_shaft_avail']:.0f} W -> {'thrust suffices' if e['thrust_ok'] else 'thrust is SHORT'};")
        print(f"    station after an entry {e['t_iced']:.2f} h against the {pd.T_ONSTATION_REQ:.1f} h requirement: "
              f"{'met' if e['meets'] else 'NOT met — the requirement holds in clear air only (R-ENV-7)'}; "
              f"exit within {ICE_EXIT_MIN:.0f} min (env).")
    print(f"    the design law at the floor (condition {e['ci'] + 1}): margins "
          f"{'all MET' if e['ok_margins'] else 'NOT all met'}, closed loop {'stable' if e['stable'] else 'UNSTABLE'} "
          f"(dyn's clean derivatives; iced ones are not modelled)")
    a = AIR_DATA
    print()
    print(f"  LOSS OF AIR DATA (pitot icing in cloud at {pd.CRUISE_ALT:,.0f} m, env's FAR 25 App. C point):")
    print(f"    env: the probe needs {a['need']:.1f} W dry; sys budgets {a['heater']:.1f} W -> "
          f"{'SHORT by ' + format(a['short'], '.1f') + ' W' if a['short'] > 1e-9 else 'adequate (A-23 closed: sys now binds env)'}")
    print(f"    an under-heated probe catches E {a['E']:.2f}: ice grows {a['rate'] * 1e6:.1f} um/s on its face and closes a "
          f"{PITOT_ORIFICE_D * 1000:.1f} mm")
    print(f"    orifice in {a['t_block']:.0f} s. Reversion: synthetic airspeed = GNSS ground speed - last wind estimate,")
    print(f"    1-sigma {a['s_syn']:.2f} m/s. Iced stall (env) {a['Vs_iced']:.2f} m/s vs clean {a['Vs_clean']:.2f}; "
          f"{STALL_FLOOR_FRAC:.1f} x iced Vs at 3-sigma = {a['V_floor_syn']:.2f} m/s,")
    print(f"    R-ENV-7's floor {V_ICE_FLOOR_TAS:.2f}: the limiter flies {a['V_floor']:.2f} m/s TAS "
          f"({'env' if a['env_binds'] else 'the synthetic-airspeed floor'} binds) against the {a['V_clean']:.2f} m/s cruise,")
    print(f"    {a['P_ratio']:.2f}x cruise power on the clean polar (a floor on the cost) until the probe clears. "
          f"{'The fix is the heater (R-FCS-6).' if a['short'] > 1e-9 else 'The heater is sized; R-FCS-6 proves it.'}")
    g = ARMING
    print()
    print(f"  RECOVERY ARMING on rec's floors ({H_FLOOR_SRC}):")
    print(f"    upset floor {H_UPSET_FLOOR:.0f} m AGL (V_D upset, detection, staged opening, rec's margins): an auto-deploy")
    print(f"    is credited only at or above it; the motor-out glide and every contingency path end there.")
    print(f"    planned recovery deploys at {H_LEVEL_DEPLOY:.0f} m AGL from level flight (rec) — "
          f"{'below the upset floor, correctly: a level deployment needs less height' if g['order_ok'] else 'ABOVE the upset floor: rec inconsistent'}")
    print(f"    climb-out: WOT RoC {g['roc']:.2f} m/s at {g['V_climb']:.1f} m/s from a {g['h_field']:.0f} m field -> "
          f"{g['t_exposed']:.0f} s ({g['dist_exposed'] / 1000:.1f} km) below the")
    print(f"    upset floor, where a loss of control is not recoverable by the canopy (deploy anyway; not credited).")
    print(f"    on station the reactive ridge case keeps {g['station_margin']:,.0f} m above the floor.")
    ll = LOST_LINK
    print()
    print(f"  LOST LINK (C2 and Starlink both lost; loiter {T_LOST_LINK_LOITER:.0f} s, then home at cruise):")
    print(f"    energy left at the end of the planned sortie {ll['E_end']:.0f} Wh (pd reserve) = "
          f"{ll['t_avail'] / S_PER_MIN:.0f} min at {ll['P']:.0f} W after the loiter")
    print(f"    {'headwind':>10s}{'ground speed':>14s}{'reach km':>10s}{'Wh from C2 edge':>17s}{'Wh/km':>8s}   (C2 range "
          f"{C2_RANGE_M / 1000:.0f} km, {'sys' if HAVE_SYS else 'ASSUMED'})")
    for W, gs, reach, E, whkm in ll["rows"]:
        print(f"    {W:8.0f} m/s{gs:12.1f} m/s{reach / 1000:10.1f}{E:17.0f}{whkm:8.1f}")
    if ll["n_ok"] == 0:
        print(f"    from the edge of C2 range at the end of the sortie the reserve reaches home at NO wind in the table:")
    elif ll["n_ok"] < len(ll["rows"]):
        print(f"    the reserve reaches home from the C2 edge at {ll['n_ok']} of {len(ll['rows'])} winds only:")
    else:
        print(f"    the reserve reaches home from the C2 edge at every wind in the table; still:")
    print(f"    the lost-link logic works on ENERGY-TO-HOME (energy_to_home(), a continuously computed bingo),")
    print(f"    not a timer (R-FCS-7)")
    g = GLIDE
    print()
    print(f"  MOTOR OUT: best glide L/D {g['ld']:.2f} at {g['V_bg']:.2f} m/s TAS (C_L {g['cl']:.3f}, pd.glide), sink "
          f"{g['sink']:.2f} m/s")
    print(f"    from {H_AGL:,.0f} m AGL to rec's {H_DEPLOY_MIN:.0f} m upset floor: {g['rng'] / 1000:.1f} km still air, "
          f"{g['t'] / S_PER_MIN:.0f} min aloft (full height {g['rng_full'] / 1000:.1f} km)")
    for W, rg in g["rows"]:
        print(f"      headwind {W:4.0f} m/s -> reach {rg / 1000:5.1f} km")
    print(f"    the recovery point must lie inside the wind-corrected reach circle at all times — the same")
    print(f"    energy-to-home function, with the pack at zero (R-FCS-7)")


def convergence_report():
    _hdr("RE-BASELINE 2 CONVERGENCE — this file's figures on the new aircraft")
    print("  layer 1 carries NO fcs snapshot (no mass, power or geometry row is fcs's). The figures this file")
    print("  derives that layer 1 or a sibling it reads also states, with the tolerance each is judged on:")
    print(f"    {'figure':46s}{'fcs':>9s}{'other':>9s}{'delta':>9s}{'tol':>7s}  verdict")
    for c in CONVERGENCE:
        print(f"    {c['label']:46s}{c['fcs']:9.3f}{c['ref']:9.3f}{c['delta']:+9.1%}{c['tol']:7.0%}  "
              f"{'CONVERGED' if c['ok'] else 'OUTSIDE — finding'}")
        print(f"      ({c['src']})")
    print(f"  what moved in fcs's own numbers, v1 -> re-baseline 2 (inputs imported, not retyped):")
    print(f"    plant: MTOW {MTOW:.2f} kg, I_xx / I_yy / I_zz {dyn.I_XX:.2f} / {dyn.I_YY:.2f} / {dyn.I_ZZ:.2f} kg m^2 (dyn), "
          f"tau_R {dyn.ROLL_TAU:.3f} s")
    print(f"    modes: wing {F_WING_HZ:.2f} Hz, tail heave {F_TAIL_HZ:.2f} Hz, tail pitch {F_TAIL_PITCH_HZ:.2f} Hz (flutter)")
    print(f"    deployment floor {H_DEPLOY_MIN:.0f} m AGL ({H_FLOOR_SRC}; v1 carried an ASSUMED placeholder)")
    print(f"    icing floor {V_ICE_FLOOR_TAS:.2f} m/s TAS ({V_ICE_FLOOR_SRC}), now a condition of the margin table")
    if hasattr(dyn, "DE_TRIM_POWER_STEP_RAIL"):
        print(f"    power-on trim at the rail exit (dyn, tail in the slipstream, eta_tail {dyn.ETA_TAIL_POWER_ON_RAIL:.2f}): "
              f"elevator step {dyn.DE_TRIM_POWER_STEP_RAIL:+.2f} deg power-off -> on,")
        lin = min(SERVO_LIN_AMP_DEG.values())
        print(f"    {'inside' if abs(dyn.DE_TRIM_POWER_STEP_RAIL) <= lin else 'OUTSIDE'} the servo's linear amplitude "
              f"({lin:.1f} deg): the attitude integrator must carry it at release (R-FCS-3 HIL case)")


def assurance_report():
    _hdr("9. SOFTWARE ARCHITECTURE AND ASSURANCE ALLOCATION (DO-178C-style) — NONE EXISTS YET")
    print(f"  {'function':42s}{'worst credible effect':32s}{'class':>14s}{'DAL':>5s}")
    for f, eff, cls, lvl in ASSURANCE:
        print(f"  {f[:41]:42s}{eff[:31]:32s}{cls:>14s}{lvl:>5s}")
    if HAVE_SYS:
        print(f"  probability objectives per flight hour (sys, JARUS AMC RPAS.1309): catastrophic {sysm.OBJ_CAT:.0e}, "
              f"hazardous {sysm.OBJ_HAZ:.0e}, major {sysm.OBJ_MAJ:.0e}")
    print("  architecture this allocation implies: a partitioned autopilot (inner loops + estimation at the")
    print("  highest level) separated from guidance/contingency, and the Jetson/payload software with NO")
    print("  path to the surfaces except through a bounded guidance interface; a SORA/ASTM F3201 argument")
    print(f"  may lower the levels for a {MTOW:.0f} kg aircraft over sparsely populated ground.")
    print("  STATUS: there is no Plan for Software Aspects of Certification, no software requirements, no")
    print("  code, no verification cases, no structural coverage and no tool qualification. Every level above")
    print("  is an allocation to be argued, not a claim (R-FCS-10).")


BANK_HOLD_DEG = 5.0          # deg, R-FCS-4 bank-hold acceptance band — ASSUMED
BANK_HOLD_S = 60.0           # s hands-off — dyn's R-DYN-5 acceptance
GNSS_TEST_S = 900.0          # s of GNSS-denied flight for R-FCS-5 — ASSUMED
LOST_LINK_TEST_M = 20e3      # m, lost-link test distance for R-FCS-7 — ASSUMED
ICE_FLOOR_TOL = 0.5          # m/s, R-FCS-11 acceptance on holding the iced floor — ASSUMED


def _pin_txt(N):
    """How closely the GVT must locate a mode for a notch to hold GM_STRUCT_DB
    — or the statement that no location does (delta_ok None)."""
    if N["delta_ok"] is None:
        return "(no offset: the notch misses the margin even on the nominal mode)"
    return f"+/- {N['delta_ok']:.2f} Hz"


def requirements_list():
    exposure = f"{env.ICE_EXPOSURE_MIN:.0f} min" if HAVE_ENV else "the stated"
    rev = RATE_ONLY["T2"]
    return [
        ("R-FCS-1", f"Broken-loop frequency sweeps (chirp at each actuator and outer command) in HIL and in "
         f"flight at the design cruise, 1.2 Vs and the icing floor, fits 0 and 5; acceptance >= {GM_REQ_DB:.0f} dB / "
         f"{PM_REQ_DEG:.0f} deg on every loop of section 3b, measured."),
        ("R-FCS-2", f"GVT on the built airframe, notches re-centred on the measured wing, tail-heave and "
         f"tail-pitch modes; acceptance: inner-loop gain <= {-GM_STRUCT_DB:.0f} dB over each measured mode "
         f"+/- its scatter with the notch in; each mode located within {_pin_txt(NOTCH_ROLL)} (wing) and "
         f"{_pin_txt(NOTCH_PITCH)} (tail heave) — what the design law's notches cover"
         + ("; the roll law rests on it: on flutter's un-measured band the roll-rate loop has no crossover"
            if DL_SEARCH["roll_band_src"] != "flutter's band" else "")
         + "; and the modal gain at each gyro measured (the ASSUMED proportional-to-DC-gain rule replaced)."),
        ("R-FCS-3", f"Servo-in-the-loop HIL at {pd.T_AMB_MIN:.0f} C after a soak: bandwidth >= {SERVO_BW_HZ:.0f} Hz "
         f"and total latency <= {T_DELAY_S * 1000:.1f} ms, else section 3 re-run on the measured values; the "
         f"power-on elevator trim step at release flown through the attitude integrator."),
        ("R-FCS-4", f"Flight test of the bank hold on the spiral as it is: bank within {BANK_HOLD_DEG:.0f} deg for "
         f"{BANK_HOLD_S:.0f} s hands-off (dyn's R-DYN-5 fcs branch); the rate-only reversion (airspeed on "
         f"elevator) flown for {BANK_HOLD_S:.0f} s"
         + (f" and handed to a second attitude source within {rev:.0f} s." if rev else ".")),
        ("R-FCS-5", f"GNSS-denied flight of {GNSS_TEST_S / S_PER_MIN:.0f} min: dead-reckoning drift within "
         f"{2 * DR['sigma_v'] * GNSS_TEST_S:.0f} m (2-sigma of section 8)."),
        ("R-FCS-6", f"Heated pitot in an icing tunnel at env's design point: clear for the {exposure} exposure on "
         f"the installed heater (>= {AIR_DATA['need']:.1f} W); synthetic-airspeed reversion flown in clear air at "
         f"the {AIR_DATA['V_floor']:.1f} m/s TAS floor."),
        ("R-FCS-7", f"Energy-to-home (bingo) and glide-reach logic in HIL with wind; lost-link flight test from "
         f">= {LOST_LINK_TEST_M / 1000:.0f} km, energy used within the model's."),
        ("R-FCS-8", f"Turret stabilisation loop ({dyn.GIMBAL_F_C_CLASS:.0f} Hz class) checked against the "
         f"{F_TAIL_HZ:.1f}, {F_WING_HZ:.1f} and {F_TAIL_PITCH_HZ:.1f} Hz modes (notch or isolating mount) on a shaker."),
        ("R-FCS-9", f"Terrain-following over a surveyed ridge: AGL error and preview climb against section 7; "
         f"Wh per metre from the pack log within {TOL_WHM_FRAC:.0%} of {WH_PER_M_CLIMB:.3f}."),
        ("R-FCS-10", "Software plan (PSAC) with the level allocation of section 9 agreed before release "
         "software flies."),
        ("R-FCS-11", f"An ice-flag input (ice detector or declared visible moisture in R-ENV-7's band) and the "
         f"airspeed-command limiter in HIL: the law holds >= {V_ICE_FLOOR_TAS:.1f} m/s TAS within "
         f"{ICE_FLOOR_TOL:.1f} m/s from the flag"
         + (f" and the exit is flown inside env's {ICE_EXIT_MIN:.0f} min." if ICE_EXIT_MIN else ".")),
        ("R-FCS-12", f"Deployment arming on rec's floors in HIL: upset auto-deploy credited at >= "
         f"{H_UPSET_FLOOR:.0f} m AGL, glide and contingency paths terminate there, level recovery at "
         f"{H_LEVEL_DEPLOY:.0f} m AGL; the {ARMING['t_exposed']:.0f} s climb-out exposure below the upset floor "
         f"accepted by `ops` in its hazard areas."),
    ]


REQUIREMENTS = requirements_list()


def requirements_report():
    _hdr("REQUIREMENTS ISSUED BY THIS MODULE (only a test answers them)")
    for rid, txt in REQUIREMENTS:
        print(f"  {rid:9s} {txt}")


# ═══════════════════════════════════════════════════════ upstream finding
def upstream_report():
    _hdr("UPSTREAM FINDING")
    n = 0
    if HAVE_SYS:
        n += 1
        wcp = DL_SEARCH["pick_p"]["wc"]
        print(f"  {n}. fischer26e_sys.py, section 4 (ASE): WC_MAX_OK = {SYS_WC_MAX_OK:.2f} rad/s is the roll crossover "
              f"that meets")
        print(f"     the margins on sys's one-mode model (the wing mode at its nominal frequency). With the mode")
        print(f"     anywhere in flutter's band ({F_WING_BAND[0]:.2f}-{F_WING_BAND[1]:.2f} Hz), every condition and the fit "
              f"schedule, this file's")
        print(f"     admissible roll-rate crossover is "
              + ("NONE on flutter's band" if DL_SEARCH["roll_band_src"] != "flutter's band" else f"{wcp:.2f} rad/s")
              + (f" and {wcp:.2f} rad/s on the post-GVT band" if DL_SEARCH["roll_band_src"] != "flutter's band" and wcp
                 else "") + ".")
        print(f"     Corrected: sys.WC_MAX_OK -> fcs.W_TARGET['p'] (or the band-scanned figure); R-SYS-9's ceiling "
              f"{SYS_WC_CEILING:.2f} rad/s" if SYS_WC_CEILING else "     Corrected: sys.WC_MAX_OK -> fcs.W_TARGET['p']")
        print(f"     is not the binding limit — the structural band is.")
        cited = (("DYN_ROLL_TAU_S", dyn.ROLL_TAU), ("DYN_I_XX", dyn.I_XX), ("DYN_SPIRAL_T2_S", dyn.SPIRAL_T2),
                 ("DYN_ACTUATION_P_AVG_W", dyn.ACTUATION_P_AVG_W), ("DYN_ACTUATION_P_PEAK_W", dyn.ACTUATION_P_PEAK_W))
        bad = [(k, getattr(sysm, k), v) for k, v in cited
               if isinstance(getattr(sysm, k, None), (int, float)) and abs(getattr(sysm, k) / v - 1) > 0.05]
        n += 1
        if bad:
            print(f"  {n}. fischer26e_sys.py cites dyn values that have moved:")
            for k, a, b in bad:
                print(f"       sys.{k} = {a:g} against dyn's live {b:g}")
        else:
            print(f"  {n}. sys's dyn values (roll tau, I_xx, spiral T2, actuation power) agree with dyn's live numbers")
            print(f"     to 5%: A-35 closed (sys now binds them from dyn).")
    if HAVE_PROP:
        rt = pd.climb_energy(MTOW, pd.FIELD_ELEV_DESIGN, pd.CRUISE_ALT)[2]
        rp = prop.wot_point(prop.PROP, prop.climb_speed(pd.CRUISE_ALT), pd.CRUISE_ALT)["roc"]
        n += 1
        print(f"  {n}. fischer26e_pd.py, climb_energy(): RoC at the top of climb {rt:.2f} m/s from layer 1's shaft-power")
        print(f"     model against prop's BEMT/motor {rp:.2f} m/s ({rt / rp - 1:+.0%}); "
              f"{'within' if abs(rt / rp - 1) <= TOL_ROC_FRAC else 'outside'} this file's {TOL_ROC_FRAC:.0%} tolerance. "
              f"prop owns the correction.")
    if HAVE_SYS:
        n += 1
        k5 = PLANTS[3]["k_ref_e"] / P_REF["k_ref_e"]
        print(f"  {n}. fischer26e_sys.py G_MODE = {G_MODE}: the modal gain is stated as a fraction of the RIGID DC gain, so")
        print(f"     the structural path scales with the fit's static margin (fit 5: x{k5:.2f} in pitch). A mode's gain at")
        print(f"     the gyro is set by its shape and generalised mass, not the CG: flutter owns the mode shapes;")
        print(f"     the corrected symbol is a modal gain per mode from them (R-FCS-2 measures it).")
    print(f"  No sibling file was edited.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW is layer 1's, not retyped")
    # linear algebra against dyn's independent char-poly solver and closed forms
    for P in PLANTS:
        for mine, theirs in ((eig(P["A"]), P["M"]["eig_long"]), (eig(P["Al"]), P["M"]["eig_lat"])):
            theirs = sorted(theirs, key=lambda z: (round(z.real, 9), round(z.imag, 9)))
            ok(max(abs(a - b) for a, b in zip(mine, theirs)) < 1e-6, "Hessenberg-QR eigenvalues == dyn's char-poly roots")
    A_test = [[0.0, 1.0], [-4.0, -0.4]]
    ev = eig(A_test)
    ok(abs(ev[0] - complex(-0.2, -math.sqrt(4 - 0.04))) < 1e-10, "2x2 oscillator: eigenvalues -z w +/- j w sqrt(1-z^2)")
    A_cl = build(P_REF, "lat", LAT_ALL).matrices()[0]
    ok(abs(sum(eig(A_cl)).real - sum(A_cl[i][i] for i in range(len(A_cl)))) < 1e-6, "sum of eigenvalues = trace")
    b = [1.0] + [0.0] * (len(P_REF["A"]) - 1)
    H, Q = hessenberg(P_REF["A"])
    x1 = dyn.solve_complex([[(2j if i == j else 0) - P_REF["A"][i][j] for j in range(4)] for i in range(4)], b)
    xt = hess_solve(H, 2j, [sum(Q[j][i] * b[j] for j in range(4)) for i in range(4)])
    x2 = [sum(Q[i][k] * xt[k] for k in range(4)) for i in range(4)]
    ok(max(abs(a - c) for a, c in zip(x1, x2)) < 1e-10, "Hessenberg solve == dyn's dense complex solve")
    # blocks against their closed forms
    for w in (0.1, 5.0, 60.0):
        ok(abs(abs(pade2_tf(1j * w, T_DELAY_S)) - 1.0) < 1e-12, "Pade delay is all-pass")
    ok(abs(cmath.phase(pade2_tf(0.01j, T_DELAY_S)) + 0.01 * T_DELAY_S) < 1e-9, "Pade phase -wT at low frequency")
    ok(abs(abs(notch_tf(1j * W_N_WING, W_N_WING, ZZ_WING, ZP_WING)) - NOTCH_DEPTH) < 1e-12, "notch depth at centre")
    ok(abs(notch_tf(1e-6j, W_N_WING, ZZ_WING, ZP_WING) - 1) < 1e-7 and abs(notch_tf(1e9j, W_N_WING, ZZ_WING, ZP_WING) - 1) < 1e-6,
       "notch is unity at DC and at infinity")
    for N in (NOTCH_ROLL, NOTCH_PITCH, NOTCH_ROLL_NOM, NOTCH_PITCH_NOM):
        if N["cost"] is not None:
            ok(N["cost"] < 0.0, "the notch's phase cost at crossover is negative")
        else:
            ok(not N["m_on"]["gc"] and N["m_on"]["peak_db"] < 0.0,
               "no notch cost is published only where the loop truly never reaches |L| = 1")
        ok(N["peaks"]["centre"][1] < N["peaks"]["centre"][2], "the notch lowers the structural peak at its centre")
    w_t = 0.5 * W_N_TAIL
    ok(all(cmath.phase(notch_tf(1j * w_t, W_N_TAIL, z1 * NOTCH_DEPTH, z1)) > cmath.phase(notch_tf(1j * w_t, W_N_TAIL, z2 * NOTCH_DEPTH, z2))
           for z1, z2 in zip(DL_ZP_MAIN, DL_ZP_MAIN[1:])), "a wider notch costs more phase below its centre")
    m = Model()
    y = m.notch({"w": 1.0}, W_N_WING, ZZ_WING, ZP_WING, "n")
    m.z = y
    A, bw, cz, dz = m.matrices()
    ok(abs(TF(A, bw, cz, dz).jw(W_N_WING * 0.8) - notch_tf(0.8j * W_N_WING, W_N_WING, ZZ_WING, ZP_WING)) < 1e-10,
       "state-space notch == its transfer function")
    m = Model()
    y = m.pade2({"w": 1.0}, T_DELAY_S, "d")
    m.z = y
    A, bw, cz, dz = m.matrices()
    ok(abs(TF(A, bw, cz, dz).jw(30.0) - pade2_tf(30j, T_DELAY_S)) < 1e-10, "state-space Pade == its transfer function")
    # margins come from the same models the tables print: re-close every broken loop
    for law, breaks, closed in ((GAINS, BREAKS, CLOSED), (GAINS_NOM, BREAKS_NOM, CLOSED_NOM)):
        for ci, P in enumerate(PLANTS):
            for key, lbl, axis, loops, brk in breaks:
                if key not in ("e_all", "a_all", "r_all", "chi", "V"):
                    continue
                e1 = eig(closed_matrix(build(P, axis, loops, brk, law)))
                e2 = closed[ci][0] if axis == "long" else closed[ci][1]
                ok(len(e1) == len(e2) and max(abs(a - c) for a, c in zip(e1, e2)) < 1e-6 * max(1.0, max(abs(z) for z in e2)),
                   f"re-closing the {key} break reproduces the closed-loop poles (condition {ci + 1})")
    for ci, P in enumerate(PLANTS):
        m = MARGINS[ci]["e_all"]
        L = loop_tf(build(P, "long", LONG_ALL, "e")).jw(m["wc"][0])
        ok(abs(abs(L) - 1.0) < 1e-6, "|L| = 1 at the tabulated crossover")
        ok(abs(180.0 - abs(math.degrees(cmath.phase(L))) - m["wc"][1]) < 1e-6, "PM = distance of L(j wc) from -1")
    # linearity: doubling a loop gain doubles L; zero gain, zero loop
    tf1 = loop_tf(build(P_REF, "lat", REV_LAT, "a"))
    tf2 = loop_tf(build_lat(P_REF, dict(GAINS, K_p=2 * GAINS["K_p"]), REV_LAT, "a"))
    ok(abs(abs(tf2.jw(3.0)) / abs(tf1.jw(3.0)) - 2.0) < 1e-9, "L is linear in its own gain")
    ok(abs(loop_tf(build_lat(P_REF, dict(GAINS, K_p=0.0), REV_LAT, "a")).jw(3.0)) < 1e-12, "zero gain, zero loop")
    # the structural ceiling: K_max x the unit peak is exactly the criterion, and the law respects it
    for r in DL_SEARCH["q"] + DL_SEARCH["p"]:
        ok(abs(20.0 * math.log10(r["K_max"]) + r["peak_unit_db"] + GM_STRUCT_DB) < 1e-9, "K_max puts the peak at -GM_STRUCT")
    ok(GAINS["K_q"] <= DL_SEARCH["pick_q"]["K_max"] * (1 + 1e-12) and GAINS["K_p"] <= DL_SEARCH["pick_p"]["K_max"] * (1 + 1e-12),
       "the design law's inner gains are at or under the structural ceiling")
    ok(DL_STRUCT_PEAK_DB["long"] <= -GM_STRUCT_DB + 0.05, "design law: pitch structural peak within the criterion")
    # fit schedule: identity on the full fit; the nominal law does not use it
    ok(all(abs(PLANTS[ci]["fit_e"] - 1.0) < 1e-15 and abs(PLANTS[ci]["fit_a"] - 1.0) < 1e-15
           for ci in range(len(PLANTS)) if PLANTS[ci]["fit"] == 0), "fit schedule is 1 on the full fit")
    ok(sched_of(PLANTS[3], GAINS_NOM, "long") == PLANTS[3]["sched"], "nominal law: q schedule only")
    # closed-loop stability: every condition stable, or the report says FAILED (both laws)
    ok(CL_VERDICT == ("ALL STABLE" if all(r < 0 for r in CL_MAX_RE) else "FAILED"), "design verdict matches the roots")
    ok(CL_VERDICT_NOM == ("ALL STABLE" if all(r < 0 for r in CL_MAX_RE_NOM) else "FAILED"), "nominal verdict matches the roots")
    # the design rules delivered their crossovers at REF
    for k, key in (("theta", "theta"), ("phi", "phi")):
        ok(abs(MARGINS[REF][key]["wc"][0] / W_TARGET[k] - 1) < 1e-6, f"the {k} loop crosses over where it was designed to")
    if W_TARGET["q"]:
        ok(abs(GAINS["K_q"] * abs(loop_tf(build_long(P_REF, dict(GAINS, K_q=1.0), {"q"}, "e")).jw(W_TARGET["q"])) - 1) < 1e-6,
           "the pitch-rate loop crosses over where the design says")
    # the icing condition is the floor, and the limiter holds it
    ok(PLANTS[-1]["V"] == V_ICE_FLOOR_TAS, "the last condition is R-ENV-7's floor")
    ok(airspeed_command_limit(0.0, True)[0] == max(V_MIN_CLEAN_TAS, V_ICE_FLOOR_TAS)
       and airspeed_command_limit(0.0, False)[0] == V_MIN_CLEAN_TAS, "the limiter raises a low command to the floor")
    vmid = 0.5 * (V_ICE_FLOOR_TAS + airspeed_command_limit(0.0, True)[2])
    ok(airspeed_command_limit(vmid, True)[0] == vmid, "the limiter passes a command inside the envelope")
    # turbulence: open loop through this file's grid reproduces dyn
    ok(abs(Q_RMS_OPEN / dyn.Q_RMS_CRUISE - 1) < 0.03 and abs(P_RMS_OPEN / dyn.P_RMS_CRUISE - 1) < 0.03,
       "open-loop turbulence rates reproduce dyn's to 3%")
    ok(Q_RMS_CLOSED < Q_RMS_OPEN and P_RMS_CLOSED < P_RMS_OPEN, "the autopilot reduces the rates")
    ok(gust_rates(P_REF, True, 0.0) == (0.0, 0.0), "no turbulence, no rates")
    # terrain: the slope limit falls with altitude (ISA and hot), energy above the ideal
    for tab in (CLIMB_TABLE, CLIMB_TABLE_HOT):
        ok(all(tab[i + 1]["gamma_deg"] < tab[i]["gamma_deg"] for i in range(len(tab) - 1)),
           "the terrain-slope limit falls with altitude")
    ok(all(h["gamma_deg"] <= c["gamma_deg"] + 1e-9 for c, h in zip(CLIMB_TABLE[2:], CLIMB_TABLE_HOT[2:])),
       "the hot day follows less slope at altitude")
    ok(WH_M["up"] > WH_M["ideal"] > 0 and 0 < WH_M["down"] < WH_M["up"], "Wh/m above mgh; descent recovers less")
    ok(all(r["agl_loss"] >= 0 and r["E_back"] <= r["E_up"] for r in RIDGES), "ridge: no negative loss, no free energy")
    ok(RIDGES[0]["agl_loss"] <= RIDGES[-1]["agl_loss"], "a steeper flank loses more AGL")
    # failures
    ok(abs(GLIDE["rng"] - GLIDE["ld"] * (H_AGL - H_DEPLOY_MIN)) < 1e-6, "glide range = L/D x height")
    ok(GLIDE["rng_full"] == pd.glide()[1], "full-height glide is layer 1's")
    ok(all(abs(E - LOST_LINK["P"] * (T_LOST_LINK_LOITER + C2_RANGE_M / gs) / S_PER_H) < 1e-9
           for W, gs, reach, E, whkm in LOST_LINK["rows"]), "RTH energy = P x t")
    ok(energy_to_home(0.0, 0.0) == pd.P_CRUISE_W * T_LOST_LINK_LOITER / S_PER_H, "zero distance costs the loiter only")
    ok(RATE_ONLY["lam_spiral"] < RATE_ONLY["lam_open"], "rate damping slows the spiral")
    ok(DR["rows"][-1][1] > DR["rows"][0][1], "dead-reckoning error grows")
    ok(abs(ARMING["t_exposed"] * ARMING["roc"] - H_UPSET_FLOOR) < 1e-9, "climb-out exposure = floor / RoC")
    ok(AIR_DATA["V_floor"] >= V_ICE_FLOOR_TAS, "the air-data reversion floor is never under R-ENV-7's")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"Gyro LPF {F_GYRO_LPF_HZ:.0f} Hz, EKF height lag {TAU_ALT_EST} s, airspeed filter {TAU_AIRSPEED} s, GNSS latency "
     f"{T_GNSS_S} s, thrust lag {TAU_THRUST} s",
     "autopilot-class sensor and actuator lags; HIL measures them (R-FCS-3)."),
    (f"Loop-shaping rules: inner <= servo/{N_SEP_ACT:.0f} and <= f1_low/{XOVER_RULE:.0f}, attitude = inner/{N_SEP:.0f}, "
     f"outer = attitude/{N_SEP_OUTER:.0f}, PI zero at wc/{N_INT:.0f}, airspeed wc = {WV_OVER_WH:.0f} x altitude wc, "
     f"reversion speed lead at wc/{N_LEAD_VE:.0f}",
     "textbook successive-closure separations; the gains follow from them, nothing is tuned to the table."),
    (f"Yaw damper: washout {TAU_WASHOUT} s, dutch-roll zeta target {ZETA_DR_TARGET}",
     "a design choice; R-DYN-3 needs far less."),
    (f"Notch depth {NOTCH_DEPTH_DB:.0f} dB; one structural mode per gyro path at sys's modal gain {G_MODE} and zeta "
     f"{ZETA_STRUCT}, the rigid reference gain the steady roll rate / short-period pitch rate per rad",
     "the modal gain is the number a GVT and a sweep replace (R-FCS-2)."),
    (f"Design-law notch search: main zeta_p {', '.join(f'{z:g}' for z in DL_ZP_MAIN)}, tail-pitch zeta_p "
     f"{', '.join(f'{z:g}' for z in DL_ZP_SECOND)}, {N_MODE_POS} mode positions per band, phase budget "
     f"{NOTCH_PHASE_BUDGET_DEG:.0f} deg",
     "a grid, not an optimiser; a finer one moves the crossover a little, not the verdicts."),
    ("Fit schedule = the fit's rigid rate-loop DC gain at the design cruise (inertia and CG)",
     "the autopilot is told its fit at power-up; a wrong fit entry is a hazard the software must trap."),
    (f"Ridge flanks {', '.join(f'{100 * f:.0f}%' for f in RIDGE_FLANKS)}; Wh/m probed at {ROC_WH_PROBE} m/s",
     "a spread, not a survey."),
    (f"Dead reckoning: wind change {SIGMA_WIND_DR} m/s, TAS {SIGMA_TAS_FRAC:.0%}, magnetometer {SIGMA_HDG_MAG_DEG} deg; "
     f"GNSS ground speed {SIGMA_GS_GNSS} m/s",
     "class figures; R-FCS-5 measures the drift."),
    (f"Pitot orifice {PITOT_ORIFICE_D * 1000:.1f} mm; reversion floor {STALL_FLOOR_FRAC} x iced Vs at 3-sigma",
     "probe geometry and the synthetic-airspeed rule."),
    (f"Lost-link loiter {T_LOST_LINK_LOITER:.0f} s, design headwind {W_DESIGN:.0f} m/s",
     "contingency-logic parameters; `ops` owns them."),
    (f"R-FCS test parameters: bank band {BANK_HOLD_DEG:.0f} deg, GNSS-denied {GNSS_TEST_S / S_PER_MIN:.0f} min, "
     f"lost-link {LOST_LINK_TEST_M / 1000:.0f} km, iced-floor hold {ICE_FLOOR_TOL} m/s", "acceptance-test definitions."),
    (f"Convergence tolerances: RoC {TOL_ROC_FRAC:.0%}, Wh/m {TOL_WHM_FRAC:.0%}, pitot heater {TOL_PITOT_FRAC:.0%}",
     "stated bands for 'the same number'."),
    ("DO-178C levels by failure-condition class (A catastrophic ... E no effect)", "an allocation; no software exists."),
]


def assumptions_report():
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        print(f"      {why}")


def main():
    header_report()
    models_report()
    gains_report()
    margins_report()
    closed_loop_report()
    notch_report()
    turbulence_report()
    terrain_report()
    failure_report()
    assurance_report()
    convergence_report()
    selfcheck()
    assumptions_report()
    upstream_report()
    requirements_report()


if __name__ == "__main__":
    main()
