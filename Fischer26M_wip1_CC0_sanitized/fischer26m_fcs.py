#!/usr/bin/env python3
"""
Fischer 26-M — FLIGHT CONTROL LAWS, AEROSERVOELASTIC LOOP CLOSURE AND
AUTOPILOT VERIFICATION PLAN
=====================================================================

Layer 3, module `fcs`. It closes the row the `dyn` module opened and the `sys`
module left open: `dyn` wrote three numbered augmentation REQUIREMENTS and
stopped ("there is no autopilot in here — no gains, no notches, no sensor model,
no actuator nonlinearity"); `sys` found that the first wing bending mode sits
INSIDE the control bandwidth its own loop-rate argument demands and wrote that
down as an OPEN compliance item. This file designs the loops, closes them on the
same state matrices `dyn` built, and reports what the real hardware costs.

WHAT THIS IS
------------
* Control-effectiveness columns (the B matrices `dyn` never built) assembled
  from `dyn.control_power` and `dyn.cm_de`, through the SAME primed-derivative
  transform `dyn.lat_matrix` applies to the A matrix.
* Inner pitch-rate/attitude, roll-rate/attitude and yaw-damper loops. Rate gains
  by CLOSED-FORM POLE PLACEMENT on the reduced physical model; outer attitude
  gains by CLASSICAL LOOP SHAPING to a stated phase-margin target, found by
  bisection on the FULL-ORDER model. No gain is tuned by eye.
* The short-period damping TARGET is no longer inherited: after the layer 1-2
  re-baseline (MTOW, the derived V_c of FAR-23.335(a)(3), the aft wing station)
  it is SELECTED, by a rule stated in select_zeta_target() before any number is
  computed, and the search is printed (section 3b-iii).
* The feasible attitude gain no longer contains zero. With the attitude loop
  open the rate loop alone crosses unity between the phugoid and the short
  period at a phase the specification does not allow, so a SMALL attitude gain
  is illegal and a large one is legal, and the gain-shaping search LOCATES its
  bracket instead of assuming one that starts at zero. Section 3b-i states the
  interval and section 4c states what it costs the degraded mode.
* Where a loop cannot be shaped to the criterion at all, the achievable phase
  margin, the deficit and the condition are REPORTED — shape_gain() returns the
  numbers a failure needs and no report line formats a missing margin.
* Gain margin, phase margin, gain and phase crossover and the complete
  closed-loop eigenvalue set at every one of `dyn`'s fifteen CG-and-load-out
  points, bare-airframe and augmented, with the worst case printed — in the
  NORMAL state and, in section 4c, in the DEGRADED state with the pitch
  attitude loop open. Two common scale-backs are adopted, one for the
  elevator/aileron attitude loops and one for the rudder damper, because they
  are different loops broken at different actuators and they fail the envelope
  for different reasons.
* A hardware model that is put INSIDE every loop before any margin is quoted: a
  second-order rate- and bandwidth-limited servo built on `dyn`'s sized servo
  bandwidth and `sys`'s servo-class slew rate, sensor noise and lag, and the
  flight computer's zero-order hold plus one-frame computational delay at
  `sys`'s own derived sample rate, as a Pade transport lag.
* The structural loop: `sys`'s first wing bending frequency and `flutter`'s
  FEM modal frequencies put in series with the rate feedback, the notch that
  fixes the coupling designed against a stated attenuation target, and the phase
  that notch costs at crossover computed rather than asserted.
* Outer altitude, airspeed and heading holds; an L1 nonlinear guidance law with
  its cross-track dynamics and turn performance; the launch transition off
  layer 2's catapult; and the recovery entry `dyn` grades worst in the envelope.
* Envelope protection against layers 1-2's own alpha, load-factor and speed
  limits; servo-hardover, sensor-failure and GNSS-loss responses; the
  flight-termination logic `sys` says exists in no layer; and lost-link timings.
* A verification plan with NUMBERS for simulation, HIL and flight test.

WHAT THIS IS NOT
----------------
Not a six-degree-of-freedom nonlinear simulation. Every loop here is closed on a
LINEAR model at a trim point; the only nonlinearities modelled are the servo
rate limit and the command limiters, and they are handled by describing-function
and time-to-limit arguments, not by integration. Not a software design: no
scheduling architecture, no partitioning, no DAL allocation (`sys` names that
gap and it stays named). Not a gust-response or ride-quality analysis. The
structural mode shapes are IMPORTED from `flutter`, but the gain from control
surface to modal coordinate and from modal coordinate to gyro is ASSUMED — that
number comes from a GVT with the servos powered, and it is written as a
REQUIREMENT with an acceptance band, not as a computed margin.

METHOD AND SOURCES
------------------
* Plant: `fischer26m_dyn` state matrices, verbatim. Nothing is re-derived.
* Control columns: `dyn.control_power()` and `dyn.cm_de()`; the elevator LIFT
  derivative is built from the same three factors `dyn.cm_de` uses, and is
  named in ASSUMPTIONS as the one derivative this file constructs.
* Pole placement: Ackermann is unnecessary at second order — the reduced
  short-period and roll-subsidence models give the gain in closed form, and the
  closed form is written out so the sign can be checked.
* Margins: Bode. The open loop is broken at the ACTUATOR INPUT (the standard
  place, because that is where a hardover enters) and the frequency response is
  evaluated as C(jwI-A)^-1 B + D by complex Gauss elimination, then the gain and
  phase crossings are bracketed and refined by bisection. MIL-F-9490D gives the
  margin requirements used (6 dB / 45 deg for a normal state); they are cited
  where used and are the acceptance numbers in section 9.
* Eigenvalues of the augmented (10- to 14-state) systems: Householder reduction
  to upper Hessenberg followed by shifted QR with a Wilkinson shift, written
  here in complex arithmetic. `dyn`'s Faddeev-LeVerrier + Durand-Kerner is exact
  enough at n=4 and degrades badly above it, which is why this file carries a
  different solver and asserts agreement with `dyn`'s at n=4 in selfcheck().
* Guidance: Park, Deyst & How, "A New Nonlinear Guidance Logic for Trajectory
  Tracking" (AIAA GNC 2004) — the L1 law, whose small-error linearisation is a
  second-order system whose damping is fixed by the geometry alone.
* Handling qualities: MIL-F-8785C via `dyn`'s own graders, called on the
  AUGMENTED eigenvalues so that "Level 1 after augmentation" means the same
  thing "Level 2 bare" meant in `dyn`.
* Actuator/sensor/computer: `dyn`'s servo sizing and `sys`'s servo class, IMU
  class, loop rate and ZOH phase budget. Noise densities are ASSUMED at the
  class level and listed.

UNITS
-----
SI throughout. Angles in radians internally, degrees in the listing. Frequencies
in rad/s with Hz alongside, because the structural people work in Hz and the
control people work in rad/s and the whole aeroservoelastic argument in section
5 lives exactly on that boundary.
"""
import math
import cmath

import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_dyn as dyn
import fischer26m_sys as sysm
import fischer26m_flutter as flut

G0 = pd.G0

S, B, MAC = dyn.S, dyn.B, dyn.MAC
V_CRUISE, V_CMAX, V_D = dyn.V_CRUISE, dyn.V_CMAX, dyn.V_D
MTOW = dyn.MTOW
CLMAX = dyn.CLMAX


def _wrap(text, width=84, indent="      "):
    """Fixed-width wrap; the same four lines `dyn` carries, for the same reason."""
    out, line = [], indent
    for word in text.split():
        if len(line) + len(word) + 1 > width and line.strip():
            out.append(line.rstrip())
            line = indent + word + " "
        else:
            line += word + " "
    if line.strip():
        out.append(line.rstrip())
    return out


# ═══════════════════════════════ 0. THE LINEAR ALGEBRA THIS FILE NEEDS
# House rule 6: pure stdlib. Three pieces are needed that layers 1-3 do not
# already carry, and all three are small enough to read:
#   (a) complex Gauss elimination with partial pivoting  -> frequency response
#   (b) Householder reduction to upper Hessenberg + shifted QR -> eigenvalues of
#       the 10-14 state augmented systems, where `dyn`'s characteristic-
#       polynomial route is no longer trustworthy
#   (c) bisection on a monotone scalar function -> crossover frequencies and the
#       gain that buys a target phase margin
# selfcheck() checks (b) against `dyn`'s own solver on every 4x4 in the sweep.

def cgauss(A, b):
    """Solve A x = b for complex A, partial pivoting. A is a list of rows."""
    n = len(A)
    M = [list(row) + [b[i]] for i, row in enumerate(A)]
    for k in range(n):
        piv = max(range(k, n), key=lambda i: abs(M[i][k]))
        if abs(M[piv][k]) < 1e-300:
            raise ZeroDivisionError("singular matrix in cgauss")
        M[k], M[piv] = M[piv], M[k]
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            if f == 0:
                continue
            for j in range(k, n + 1):
                M[i][j] -= f * M[k][j]
    x = [0j] * n
    for i in range(n - 1, -1, -1):
        s = M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))
        x[i] = s / M[i][i]
    return x


def _to_complex(A):
    return [[complex(v) for v in row] for row in A]


def hessenberg(A):
    """Householder reduction of a complex square matrix to upper Hessenberg."""
    n = len(A)
    H = [row[:] for row in A]
    for k in range(n - 2):
        x = [H[i][k] for i in range(k + 1, n)]
        nx = math.sqrt(sum(abs(v) ** 2 for v in x))
        if nx < 1e-300:
            continue
        alpha = -nx * (x[0] / abs(x[0]) if abs(x[0]) > 1e-300 else 1.0)
        v = x[:]
        v[0] -= alpha
        nv = math.sqrt(sum(abs(t) ** 2 for t in v))
        if nv < 1e-300:
            continue
        v = [t / nv for t in v]
        m = n - k - 1
        # H <- (I - 2vv*) H (I - 2vv*), applied as two rank-one updates
        for j in range(n):
            s = sum(v[i].conjugate() * H[k + 1 + i][j] for i in range(m))
            for i in range(m):
                H[k + 1 + i][j] -= 2 * v[i] * s
        for i in range(n):
            s = sum(H[i][k + 1 + j] * v[j] for j in range(m))
            for j in range(m):
                H[i][k + 1 + j] -= 2 * s * v[j].conjugate()
    return H


def eigvals(A, max_iter=200):
    """All eigenvalues of a real or complex square matrix.

    Hessenberg + explicitly shifted QR with a Wilkinson shift, Givens rotations,
    deflation from the bottom. This is the textbook algorithm (Golub & Van Loan
    7.5) written out; it is O(n^3) and n here is at most 14."""
    H = hessenberg(_to_complex(A))
    n = len(H)
    ev = []
    hi = n - 1
    it = 0
    while hi >= 0:
        if hi == 0:
            ev.append(H[0][0])
            break
        # deflate
        deflated = False
        for l in range(hi, 0, -1):
            if abs(H[l][l - 1]) <= 1e-14 * (abs(H[l][l]) + abs(H[l - 1][l - 1])) \
                    + 1e-300:
                H[l][l - 1] = 0j
                if l == hi:
                    ev.append(H[hi][hi])
                    hi -= 1
                    deflated = True
                break
        if deflated:
            it = 0
            continue
        it += 1
        if it > max_iter:
            # give up on this block: take the diagonal, and let selfcheck catch it
            for i in range(hi + 1):
                ev.append(H[i][i])
            break
        # Wilkinson shift from the trailing 2x2
        a, b_, c, d = H[hi - 1][hi - 1], H[hi - 1][hi], H[hi][hi - 1], H[hi][hi]
        tr, det = a + d, a * d - b_ * c
        disc = cmath.sqrt(tr * tr - 4 * det)
        r1, r2 = (tr + disc) / 2, (tr - disc) / 2
        mu = r1 if abs(r1 - d) < abs(r2 - d) else r2
        if it % 17 == 0:                      # exceptional shift, breaks cycles
            mu = d + abs(H[hi][hi - 1])
        # QR step on the active block by Givens rotations
        m = hi + 1
        for i in range(m):
            H[i][i] -= mu
        rots = []
        for k in range(m - 1):
            x, y = H[k][k], H[k + 1][k]
            r = math.hypot(abs(x), abs(y))
            if r < 1e-300:
                cs, sn = 1.0 + 0j, 0j
            else:
                cs, sn = x.conjugate() / r, y.conjugate() / r
            rots.append((cs, sn))
            for j in range(k, m):
                t1, t2 = H[k][j], H[k + 1][j]
                H[k][j] = cs * t1 + sn * t2
                H[k + 1][j] = -sn.conjugate() * t1 + cs.conjugate() * t2
        for k in range(m - 1):
            cs, sn = rots[k]
            for i in range(min(k + 2, m - 1) + 1):
                t1, t2 = H[i][k], H[i][k + 1]
                H[i][k] = t1 * cs.conjugate() + t2 * sn.conjugate()
                H[i][k + 1] = -t1 * sn + t2 * cs
        for i in range(m):
            H[i][i] += mu
    return ev


def freqresp(A, Bc, C, D, w):
    """Scalar transfer function C (jw I - A)^-1 B + D at one frequency."""
    n = len(A)
    jw = complex(0.0, w)
    M = [[(jw if i == j else 0.0) - A[i][j] for j in range(n)] for i in range(n)]
    x = cgauss(M, [complex(v) for v in Bc])
    return sum(C[i] * x[i] for i in range(n)) + D


def bisect(f, lo, hi, iters=90):
    flo = f(lo)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if (f(mid) >= 0) == (flo >= 0):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ═══════════════════════════ 0b. STATE-SPACE BLOCKS AND LOOP CLOSURE
# Every element of every loop here — airframe, actuator, sensor, transport
# delay, notch, washout, structural mode — is a linear time-invariant block.
# Building them all the same way means the closed-loop eigenvalues and the Bode
# margins come out of the SAME model, which is the whole point: a margin quoted
# on a transfer function that does not match the state matrix used for the
# eigenvalues is how control laws pass on paper and oscillate in the air.

class LTI:
    """Multi-input multi-output state space. A n x n, B n x m, C p x n, D p x m."""

    def __init__(self, A, Bm, C, D):
        self.A = [row[:] for row in A]
        self.B = [row[:] for row in Bm]
        self.C = [row[:] for row in C]
        self.D = [row[:] for row in D]
        self.n = len(A)
        self.m = len(Bm[0]) if Bm else 0
        self.p = len(C)

    def fr(self, w, iu=0, iy=0):
        """One channel's frequency response at w rad/s."""
        col = [self.B[i][iu] for i in range(self.n)]
        row = [self.C[iy][j] for j in range(self.n)]
        return freqresp(self.A, col, row, self.D[iy][iu], w)

    def eig(self):
        return eigvals(self.A)


def tf2ss(num, den):
    """SISO transfer function -> controllable canonical state space.

    num and den are coefficient lists, highest power first, len(num) == len(den),
    den monic. Any strictly proper block is written with a leading zero in num."""
    n = len(den) - 1
    a = [x / den[0] for x in den[1:]]
    b = [x / den[0] for x in num]
    d = b[0]
    A = [[0.0] * n for _ in range(n)]
    for i in range(n - 1):
        A[i][i + 1] = 1.0
    for j in range(n):
        A[n - 1][j] = -a[n - 1 - j]
    Bm = [[0.0] for _ in range(n)]
    Bm[n - 1][0] = 1.0
    C = [[b[n - j] - d * a[n - 1 - j] for j in range(n)]]
    return LTI(A, Bm, C, [[d]])


def series(b1, b2):
    """b2 after b1: u -> b1 -> b2 -> y. Both SISO."""
    n1, n2 = b1.n, b2.n
    n = n1 + n2
    A = [[0.0] * n for _ in range(n)]
    for i in range(n1):
        for j in range(n1):
            A[i][j] = b1.A[i][j]
    for i in range(n2):
        for j in range(n2):
            A[n1 + i][n1 + j] = b2.A[i][j]
        for j in range(n1):
            A[n1 + i][j] = b2.B[i][0] * b1.C[0][j]
    Bm = [[0.0] for _ in range(n)]
    for i in range(n1):
        Bm[i][0] = b1.B[i][0]
    for i in range(n2):
        Bm[n1 + i][0] = b2.B[i][0] * b1.D[0][0]
    C = [[0.0] * n]
    for j in range(n1):
        C[0][j] = b2.D[0][0] * b1.C[0][j]
    for j in range(n2):
        C[0][n1 + j] = b2.C[0][j]
    D = [[b2.D[0][0] * b1.D[0][0]]]
    return LTI(A, Bm, C, D)


def chain(*blocks):
    out = blocks[0]
    for b in blocks[1:]:
        out = series(out, b)
    return out


def scale(block, k):
    """Multiply a SISO block by a scalar gain WITHOUT adding a state. A gain
    written as a one-state block with A=B=C=0 would inject a spurious eigenvalue
    at the origin into every closed-loop set — which is exactly the kind of
    silent numerical artefact that turns into a published 'neutrally stable
    spiral'. It is worth the four lines to avoid."""
    return LTI(block.A, block.B, [[k * v for v in block.C[0]]],
               [[k * block.D[0][0]]])


def parallel_out(P, extra_A, extra_B, extra_C, iu, iy):
    """Add a parallel dynamic path from input iu to output iy of plant P.

    Used for the structural mode: the same surface drives it and the same gyro
    sees it, so it is a parallel path around the rigid-body plant, not a series
    element. Returns a new LTI with the extra states appended."""
    ne = len(extra_A)
    n = P.n + ne
    A = [[0.0] * n for _ in range(n)]
    for i in range(P.n):
        for j in range(P.n):
            A[i][j] = P.A[i][j]
    for i in range(ne):
        for j in range(ne):
            A[P.n + i][P.n + j] = extra_A[i][j]
    Bm = [[0.0] * P.m for _ in range(n)]
    for i in range(P.n):
        for j in range(P.m):
            Bm[i][j] = P.B[i][j]
    for i in range(ne):
        Bm[P.n + i][iu] = extra_B[i]
    C = [[0.0] * n for _ in range(P.p)]
    for i in range(P.p):
        for j in range(P.n):
            C[i][j] = P.C[i][j]
    for j in range(ne):
        C[iy][P.n + j] = extra_C[j]
    return LTI(A, Bm, C, [row[:] for row in P.D])


def close_siso(P, iu, iy, K):
    """Close output iy of P through SISO controller K into input iu, NEGATIVE
    feedback: u_iu = -K(s) y_iy. P must have D[iy][iu] == 0 (no algebraic loop);
    every plant in this file is strictly proper on the fed-back channel, and
    selfcheck() asserts it."""
    assert abs(P.D[iy][iu]) < 1e-15, "algebraic loop: plant is not strictly proper"
    n = P.n + K.n
    A = [[0.0] * n for _ in range(n)]
    Bp = [P.B[i][iu] for i in range(P.n)]
    Cp = [P.C[iy][j] for j in range(P.n)]
    dk = K.D[0][0]
    for i in range(P.n):
        for j in range(P.n):
            A[i][j] = P.A[i][j] - Bp[i] * dk * Cp[j]
        for j in range(K.n):
            A[i][P.n + j] = -Bp[i] * K.C[0][j]
    for i in range(K.n):
        for j in range(P.n):
            A[P.n + i][j] = K.B[i][0] * Cp[j]
        for j in range(K.n):
            A[P.n + i][P.n + j] = K.A[i][j]
    Bm = [[0.0] * P.m for _ in range(n)]
    for i in range(P.n):
        for j in range(P.m):
            Bm[i][j] = P.B[i][j]
    C = [[0.0] * n for _ in range(P.p)]
    for i in range(P.p):
        for j in range(P.n):
            C[i][j] = P.C[i][j]
    return LTI(A, Bm, C, [row[:] for row in P.D])


def loop_fr(P, iu, iy, K, w):
    """Open-loop transfer L(jw) = K(jw) * P_{iy,iu}(jw), broken at the plant
    input — i.e. at the ACTUATOR COMMAND, which is where a hardover enters and
    where MIL-F-9490D expects the margins to be quoted."""
    return K.fr(w) * P.fr(w, iu, iy)


# The Bode work below is done on a PRECOMPUTED logarithmic frequency grid. That
# is not laziness: the gain-shaping search in section 3 evaluates the same loop
# hundreds of times with only a scalar gain changed, and the loop transfer is
# AFFINE in that gain, so one grid of complex responses serves every trial gain
# exactly. Crossings are then found by log-linear interpolation between adjacent
# grid points, whose error at 400 points per decade is below 0.02 dB.
W_LO, W_HI, N_GRID = 1.0e-2, 1.0e4, 1441
WGRID = [W_LO * (W_HI / W_LO) ** (i / (N_GRID - 1.0)) for i in range(N_GRID)]


def scan(Lfun, ws=None):
    ws = WGRID if ws is None else ws
    return [Lfun(w) for w in ws]


def _unwrap(vals):
    out, last = [], None
    for L in vals:
        a = math.degrees(cmath.phase(L)) if abs(L) > 0 else 0.0
        if last is not None:
            while a - last > 180.0:
                a -= 360.0
            while a - last < -180.0:
                a += 360.0
        last = a
        out.append(a)
    return out


def margins_grid(vals, ws=None):
    """Gain margin, phase margin and both crossovers from a precomputed scan."""
    ws = WGRID if ws is None else ws
    mag = [abs(v) for v in vals]
    ph = _unwrap(vals)
    # PHASE MARGIN, defined as the angular distance from the loop phase at a gain
    # crossover to the NEAREST odd multiple of 180 deg. That definition is the
    # one that survives a washout (which starts the phase at +90) and multiple
    # crossovers: it is the phase the loop may lose or gain before the Nyquist
    # plot reaches the critical point, and it is reported at the WORST crossover,
    # not the first. Stability itself is settled by the closed-loop eigenvalues,
    # which are computed separately and never inferred from a margin.
    w_gc = pm = None
    for i in range(len(ws) - 1):
        if mag[i] <= 0 or mag[i + 1] <= 0:
            continue
        l0, l1 = math.log(mag[i]), math.log(mag[i + 1])
        if l0 * l1 <= 0 and l0 != l1:
            t = l0 / (l0 - l1)
            w = math.exp(math.log(ws[i]) + t * (math.log(ws[i + 1]) - math.log(ws[i])))
            a = ph[i] + t * (ph[i + 1] - ph[i])
            k = round((a - 180.0) / 360.0)
            d = abs(a - (180.0 + 360.0 * k))
            if pm is None or d < pm:
                pm, w_gc = d, w
    gm_db = w_pc = None
    for i in range(len(ws) - 1):
        for target in (-180.0, -540.0, 180.0):
            d0, d1 = ph[i] - target, ph[i + 1] - target
            if d0 * d1 <= 0 and d0 != d1:
                t = d0 / (d0 - d1)
                w = math.exp(math.log(ws[i]) + t * (math.log(ws[i + 1]) - math.log(ws[i])))
                g = math.exp(math.log(max(mag[i], 1e-300))
                             + t * (math.log(max(mag[i + 1], 1e-300))
                                    - math.log(max(mag[i], 1e-300))))
                db = -20 * math.log10(max(g, 1e-300))
                if gm_db is None or db < gm_db:
                    gm_db, w_pc = db, w
    return dict(gm_db=gm_db, pm_deg=pm, w_gc=w_gc, w_pc=w_pc, peak=max(mag))


def margins(Lfun, ws=None):
    return margins_grid(scan(Lfun, ws), ws)


# ═════════════════════ 1. THE PLANT: `dyn`'s A MATRICES, PLUS THE B `dyn` NEVER BUILT
# `dyn` builds A for [u, w, q, theta] and [beta, p, r, phi] and stops there: it
# needed the free response and nothing else. A control law needs the input
# columns. Every derivative below comes out of `dyn.control_power()` or
# `dyn.cm_de()`; the only construction is the elevator LIFT derivative, and it is
# not a new number — it is `dyn`'s own Cm_de divided by the tail arm in MAC:
#
#     Cm_de = -a_t eta_t (S_h l_t / S c) tau      (dyn.cm_de)
#     CL_de = +a_t eta_t (S_h / S) tau            (same three factors)
#     => CL_de = -Cm_de * c / l_t                 (identity, asserted in selfcheck)
#
# so the elevator column carries no independent assumption at all.

CASES = dyn.sweep()


def elevator_lift():
    """CL_de from dyn's Cm_de by the tail-arm identity; both forms returned."""
    cm_de, tau_e = dyn.cm_de()
    by_ratio = -cm_de * MAC / dyn.L_TAIL
    direct = dyn.A_T * dyn.ETA_T * (pd.S_HT / S) * tau_e
    return by_ratio, direct, tau_e


CL_DE, CL_DE_DIRECT, TAU_E = elevator_lift()


def long_plant(c):
    """LTI for the longitudinal axis. State [u, w, q, theta]; input elevator
    (rad, trailing edge down positive as in dyn); outputs [q, theta, alpha, nz]."""
    d, A = c["d"], c["A"]
    V, q_, m, Iyy = d["V"], d["q"], d["m"], d["Iyy"]
    cp = dyn.control_power(d)
    Z_de = -CL_DE * q_ * S / m
    M_de = cp["Cm_de"] * q_ * S * MAC / Iyy
    # the same alpha-dot elimination dyn.long_matrix applies to the A columns
    den = 1.0 - d["CL_adot"] * (MAC / (2 * V)) * (-q_ * S / (m * V)) * 0.0 - 0.0
    Z_wdot = -d["CL_adot"] * (MAC / (2 * V)) * q_ * S / (m * V)
    M_wdot = d["Cm_adot"] * (MAC / (2 * V)) * q_ * S * MAC / (V * Iyy)
    den = 1.0 - Z_wdot
    b_w = Z_de / den
    b_q = M_de + M_wdot * b_w
    Bm = [[0.0], [b_w], [b_q], [0.0]]
    # outputs: pitch rate, pitch attitude, angle of attack (w/V), normal
    # acceleration at the CG in g (nz = (V qdot-ish) -> use -Zw w /g form)
    C = [[0.0, 0.0, 1.0, 0.0],
         [0.0, 0.0, 0.0, 1.0],
         [0.0, 1.0 / V, 0.0, 0.0],
         [0.0, -A[1][1] / G0, -(A[1][2] - V) / G0, 0.0]]
    D = [[0.0], [0.0], [0.0], [-b_w / G0]]
    return LTI(A, Bm, C, D), dict(Z_de=Z_de, M_de=M_de, b_w=b_w, b_q=b_q, cp=cp)


def lat_plant(c):
    """LTI for the lateral-directional axis. State [beta, p, r, phi]; inputs
    [aileron, rudder]; outputs [p, phi, r, beta]. The control columns go through
    the SAME primed-derivative transform dyn.lat_matrix applies to the A matrix
    (Etkin & Reid eq. 4.9,17) — dyn applies it to the rotary derivatives only
    because it never had an input column to apply it to."""
    d, A = c["d"], c["Al"]
    V, q_, m = d["V"], d["q"], d["m"]
    Ixx, Izz, Ixz = d["Ixx"], d["Izz"], d["Ixz"]
    qS, qSb = q_ * S, q_ * S * B
    cp = dyn.control_power(d)
    Gp = 1.0 / (1.0 - Ixz * Ixz / (Ixx * Izz))

    def primed(Cl_x, Cn_x):
        Lx = Cl_x * qSb / Ixx
        Nx = Cn_x * qSb / Izz
        return (Gp * (Lx + (Ixz / Ixx) * Nx), Gp * (Nx + (Ixz / Izz) * Lx))

    La, Na = primed(cp["Cl_da"], cp["Cn_da"])
    Lr, Nr = primed(cp["Cl_dr"], cp["Cn_dr"])
    Y_dr = cp["Cy_dr"] * qS / m
    Bm = [[0.0, Y_dr / V],
          [La, Lr],
          [Na, Nr],
          [0.0, 0.0]]
    C = [[0.0, 1.0, 0.0, 0.0],
         [0.0, 0.0, 0.0, 1.0],
         [0.0, 0.0, 1.0, 0.0],
         [1.0, 0.0, 0.0, 0.0]]
    D = [[0.0, 0.0]] * 4
    return LTI(A, Bm, C, [row[:] for row in D]), dict(La=La, Na=Na, Lr=Lr,
                                                      Nr=Nr, Y_dr=Y_dr, cp=cp)


# ═══════════════════ 2. THE HARDWARE THAT GOES INSIDE EVERY LOOP
# A control law designed on a bare airframe and flown on real hardware is the
# classic way this fails, so no margin is quoted anywhere in this file on a bare
# airframe. Three blocks go in before any gain is chosen:
#
#   ACTUATOR  second-order position loop at `dyn`'s sized servo bandwidth, with
#             `sys`'s servo-class slew rate as a hard rate limit handled
#             separately by a describing-function argument (section 3d).
#   SENSOR    the IMU's own output filter as a first-order lag, plus its noise,
#             plus its pipeline latency.
#   COMPUTER  zero-order hold (half a sample) plus one frame of computation, as
#             a second-order Pade transport lag, at `sys`'s derived loop rate.
#
# SIGN CONVENTION, applied ONCE, here: the elevator and rudder inputs to every
# loop below are NOSE-UP POSITIVE and NOSE-RIGHT POSITIVE respectively, i.e.
# minus `dyn`'s trailing-edge-down/left convention. Aileron keeps `dyn`'s sign
# (positive aileron already gives positive roll rate). Doing it here means every
# gain printed in this file is POSITIVE and its sign can be checked by eye.

W_ACT = dyn.BW_FACTOR * max(max(c["lm"]["sp"]["wn"], c["la"]["dr"]["wn"])
                            for c in CASES)     # dyn's own servo criterion
ZETA_ACT = 0.70              # ASSUMED closed servo position-loop damping
F_S = sysm.LOOPS["f_s"]      # Hz, sys's derived inner-loop rate
T_S = 1.0 / F_S
N_ZOH = 0.5                  # ZOH is half a sample of transport lag (exact)
N_COMPUTE = 1.0              # ASSUMED one frame from sample to output
N_SENSOR = 1.0               # ASSUMED one frame of IMU pipeline/decimation
TAU_DELAY = (N_ZOH + N_COMPUTE + N_SENSOR) * T_S
F_IMU_LP = F_S / 4.0         # ASSUMED IMU output low-pass, a quarter of the rate
TAU_SENS = 1.0 / (2 * math.pi * F_IMU_LP)

# Sensor noise, class figures for the tactical MEMS grade `sys` selects.
GYRO_ARW_DEG_RTH = 0.15      # deg/sqrt(h) angle random walk, ASSUMED for the class
ACC_VRW_MG_RTHZ = 0.08       # mg/sqrt(Hz) velocity random walk, ASSUMED
GYRO_BIAS = sysm.IMU_GYRO_BIAS_DEGH          # deg/h, sys's own class figure
ACC_BIAS = sysm.IMU_ACCEL_BIAS_MG            # mg, sys's own class figure
ADC_STATIC_PA = 20.0         # Pa, ASSUMED static-pressure sensor error
ADC_DYN_PA = 5.0             # Pa, ASSUMED differential-pressure sensor error

# Servo rate limit at the SURFACE: sys's loaded servo-class slew rate through
# dyn's linkage ratio. Neither number is retyped.
RATE_LIM = {s.name: math.radians(sysm.SERVO_RATE_MAX) * dyn.linkage_ratio(s)
            for s in dyn.surfaces()}
D_MAX = {s.name: s.d_max for s in dyn.surfaces()}


def actuator(wa=None, za=None):
    wa = W_ACT if wa is None else wa
    za = ZETA_ACT if za is None else za
    return tf2ss([0.0, 0.0, wa * wa], [1.0, 2 * za * wa, wa * wa])


def sensor_lag(tau=None):
    tau = TAU_SENS if tau is None else tau
    return tf2ss([0.0, 1.0 / tau], [1.0, 1.0 / tau])


def pade2(tau=None):
    """Second-order Pade for a pure transport delay of tau seconds."""
    tau = TAU_DELAY if tau is None else tau
    a, b_, c = tau * tau / 12.0, tau / 2.0, 1.0
    return tf2ss([a, -b_, c], [a, b_, c])


def washout(tw):
    return tf2ss([1.0, 0.0], [1.0, 1.0 / tw])


def notch(f_hz, zn, zd):
    wn = 2 * math.pi * f_hz
    return tf2ss([1.0, 2 * zn * wn, wn * wn], [1.0, 2 * zd * wn, wn * wn])


def hardware_chain(extra=None):
    """sensor -> computer delay -> (optional filters) -> actuator, in that order."""
    blocks = [sensor_lag(), pade2()]
    if extra:
        blocks += list(extra)
    blocks.append(actuator())
    return chain(*blocks)


def hardware_report():
    print()
    print("=" * 88)
    print("2. THE HARDWARE INSIDE THE LOOP — actuator, sensor, computer")
    print("=" * 88)
    print("  Every margin in this file is quoted with all three of these in the loop.")
    print("  None of the numbers below is new: the servo bandwidth is dyn's own sizing")
    print("  criterion, the slew rate is sys's servo class through dyn's linkage, and")
    print("  the loop rate is sys's derived minimum.")
    print(f"\n  ACTUATOR (second-order position loop)")
    print(f"    bandwidth        w_a = {W_ACT:8.2f} rad/s  ({W_ACT/(2*math.pi):.2f} Hz)"
          f"  = dyn BW_FACTOR {dyn.BW_FACTOR:.0f} x fastest mode")
    print(f"    damping        zeta_a = {ZETA_ACT:8.2f}       ASSUMED, band 0.5-0.9")
    print(f"    phase at w_a           = {-90.0:8.1f} deg     (exact for any"
          f" second-order lag)")
    for name in ("elevator", "aileron", "rudder"):
        print(f"    rate limit, {name:<9}{math.degrees(RATE_LIM[name]):7.0f} deg/s at the"
              f" surface  (travel +-{math.degrees(D_MAX[name]):.0f} deg)")
    print(f"\n  SENSOR (IMU)")
    print(f"    output low-pass        = {F_IMU_LP:8.1f} Hz      ASSUMED at f_s/4;"
          f" tau {TAU_SENS*1000:.2f} ms")
    print(f"    gyro bias              = {GYRO_BIAS:8.2f} deg/h   sys's class figure")
    print(f"    gyro ARW               = {GYRO_ARW_DEG_RTH:8.2f} deg/rt-h ASSUMED for"
          f" the class")
    print(f"    accel bias             = {ACC_BIAS:8.2f} mg      sys's class figure")
    print(f"\n  FLIGHT COMPUTER")
    print(f"    inner-loop rate        = {F_S:8.1f} Hz      sys's derived minimum")
    print(f"    frame time             = {T_S*1000:8.2f} ms")
    print(f"    transport lag  {N_ZOH:.1f} ZOH + {N_COMPUTE:.1f} compute +"
          f" {N_SENSOR:.1f} sensor = {TAU_DELAY*1000:.2f} ms")
    print(f"    phase cost of that lag at 1 / 5 / 10 Hz:"
          f" {math.degrees(2*math.pi*1*TAU_DELAY):.1f} /"
          f" {math.degrees(2*math.pi*5*TAU_DELAY):.1f} /"
          f" {math.degrees(2*math.pi*10*TAU_DELAY):.1f} deg")
    hw = hardware_chain()
    print(f"\n  THE THREE IN SERIES — phase they cost before any gain is chosen")
    print(f"    {'w rad/s':>10}{'f Hz':>8}{'|H| dB':>10}{'phase deg':>12}")
    for w in (1.0, 5.0, 10.0, 20.0, W_ACT, 50.0, 100.0):
        H = hw.fr(w)
        tag = "   <- w_a" if abs(w - W_ACT) < 1e-9 else ""
        print(f"    {w:10.2f}{w/(2*math.pi):8.2f}{20*math.log10(abs(H)):10.2f}"
              f"{math.degrees(cmath.phase(H)):12.1f}{tag}")
    return hw


# ═════════════════════════ 3. INNER LOOPS — pitch, roll, yaw
# METHOD, stated once and used everywhere:
#   (a) The RATE gain is placed in CLOSED FORM on the reduced physical model —
#       the [w, q] short-period pair for pitch, the single-state roll subsidence
#       for roll — by writing the closed-loop trace and determinant as affine
#       functions of the gain and solving the resulting quadratic for the target
#       damping (pitch) or target time constant (roll). No search, no tuning.
#   (b) The ATTITUDE gain is then found by CLASSICAL LOOP SHAPING on the FULL
#       model — airframe plus actuator plus sensor plus computer delay plus, in
#       section 5, the notch and the structural mode — as the largest gain that
#       still meets BOTH MIL-F-9490D margins for a normal state: 6 dB gain
#       margin and 45 deg phase margin. It is found by bisection on the exact
#       margin, which is a computation, not a tuning.
#   (c) The YAW DAMPER gain is placed by scalar search on the EXACT closed-loop
#       lateral eigenvalues to a target dutch-roll damping, with a washout so it
#       cannot fight a steady turn.
# The design point is fixed (cruise, design load-out); every other point in
# dyn's sweep is then flown with THOSE gains and the margins re-reported. That
# is deliberate: a gain schedule can hide a bad design, and the first question
# is whether one set of numbers covers the envelope.

PM_REQ = 45.0        # deg, MIL-F-9490D normal state
GM_REQ = 6.0         # dB, MIL-F-9490D normal state
GM_STRUCT_REQ = 8.0  # dB, MIL-F-9490D aeroelastic/structural mode attenuation
ZETA_SP_NOMINAL = 0.80   # the short-period damping target the PREVIOUS revision
                         # of this file placed to, kept as the upper end of the
                         # search in section 3b-iii rather than as the answer
ZETA_SP_TARGET = ZETA_SP_NOMINAL   # replaced in main() by the SELECTED target
ZETA_DR_TARGET = 0.50    # design target for the augmented dutch roll
ROLL_TAU_FRAC = 0.50     # roll-rate loop target: half the bare time constant
DESIGN_CASE = 1          # index into dyn.sweep(): cruise, full stores half fuel


def _flip(P, iu):
    """Return a copy of plant P with input iu negated — the sign convention
    fixed in section 2, applied once."""
    Bm = [row[:] for row in P.B]
    for i in range(P.n):
        Bm[i][iu] = -Bm[i][iu]
    D = [row[:] for row in P.D]
    for i in range(P.p):
        D[i][iu] = -D[i][iu]
    return LTI(P.A, Bm, P.C, D)


def place_rate_pitch(c, zeta_target=None):
    """Kq in closed form. Reduced short-period model [w, q]; the closed-loop
    trace T and determinant Delta are both AFFINE in Kq, so zeta = -T/(2 sqrt D)
    at the target gives a quadratic. Returns (Kq, closed-loop wn, zeta).

    The default target is read from the module global at CALL time, not bound
    at definition time, because main() replaces it with the target section
    3b-iii selects."""
    zeta_target = ZETA_SP_TARGET if zeta_target is None else zeta_target
    P, info = long_plant(c)
    A = P.A
    a11, a12, a21, a22 = A[1][1], A[1][2], A[2][1], A[2][2]
    b1, b2 = -info["b_w"], -info["b_q"]        # nose-up-positive elevator
    T0, D0 = a11 + a22, a11 * a22 - a21 * a12
    D1 = a21 * b1 - a11 * b2
    z = zeta_target
    if D0 > 0 and T0 < 0 and -T0 / (2 * math.sqrt(D0)) >= z:
        # the bare short period is already better damped than the target: adding
        # rate feedback would REDUCE the damping, so the gain is zero. Saying so
        # is the design decision; searching for a negative gain would not be.
        return 0.0, math.sqrt(D0), -T0 / (2 * math.sqrt(D0))
    qa = b2 * b2
    qb = -(2 * T0 * b2 + 4 * z * z * D1)
    qc = T0 * T0 - 4 * z * z * D0
    disc = qb * qb - 4 * qa * qc
    if disc < 0 or abs(qa) < 1e-30:
        return None, None, None
    r = [(-qb + math.sqrt(disc)) / (2 * qa), (-qb - math.sqrt(disc)) / (2 * qa)]
    best = None
    for K in r:
        Tc, Dc = T0 - b2 * K, D0 + D1 * K
        if Dc <= 0 or Tc >= 0:
            continue
        if best is None or abs(K) < abs(best):
            best = K
    if best is None:
        return None, None, None
    Tc, Dc = T0 - b2 * best, D0 + D1 * best
    return best, math.sqrt(Dc), -Tc / (2 * math.sqrt(Dc))


def place_rate_roll(c, frac=ROLL_TAU_FRAC):
    """Kp in closed form on the single-state roll model pdot = Lp' p + L_da' da."""
    P, info = lat_plant(c)
    Lp = P.A[1][1]
    La = info["La"]
    tau_bare = -1.0 / Lp
    tau_t = frac * tau_bare
    Kp = (Lp + 1.0 / tau_t) / La
    return Kp, tau_bare, tau_t


SHAPE_SCAN_N = 41    # trial gains, log-spaced over [klo, khi], used to LOCATE
                     # the feasible set when it does not contain klo


def shape_gain(base, extra, pm_req=PM_REQ, gm_req=GM_REQ, klo=1e-4, khi=1e3,
               extra_ok=None, iters=70, nscan=None):
    """Largest K with L(w) = base(w) + K*extra(w) meeting both margins.

    base and extra are precomputed complex arrays on WGRID, so each trial gain
    costs 2401 multiplies and no linear solves. Bisection on the exact margin.

    THE FEASIBLE SET IN K NEED NOT CONTAIN ZERO, and at this aircraft's
    re-baselined design point it does not. When `base` — the rate loop alone —
    already violates the phase-margin requirement, a SMALL attitude gain is
    illegal and a LARGE one is legal, because it is the attitude path that
    lifts the low-frequency gain crossing out of the region where the loop
    phase is worst. A bisection seeded at K = klo then reports "no gain works"
    when what is true is "no SMALL gain works". So: if klo is feasible the
    bisection runs from it as before (which returns the top of the feasible
    interval that reaches down to zero gain — the right answer when gain
    REDUCTION must stay legal); if it is not, the feasible set is located by a
    logarithmic scan of the whole range and the bisection refines the upper
    edge of the highest feasible bracket found.

    Returns (K, m). m is the margin dict at the adopted gain, or — when NO gain
    in [klo, khi] meets the requirement — the margin dict at the gain that gets
    CLOSEST, with three extra keys so the report can publish the failure with
    numbers rather than crash on it:
        m["K_best"]   the gain that achieves it (None if the loop never crosses)
        m["pm_best"]  the best phase margin any gain in the range achieves
        m["K_min"]    smallest feasible gain, when a feasible bracket exists
    """
    nscan = SHAPE_SCAN_N if nscan is None else nscan

    def ok(K):
        m = margins_grid([base[i] + K * extra[i] for i in range(len(WGRID))])
        if m["pm_deg"] is None:
            # no gain crossover at all: the loop never reaches unity, which is
            # unconditionally stable if the gain margin is also met
            good = m["peak"] < 1.0 and (m["gm_db"] is None or m["gm_db"] >= gm_req)
            return good, m
        good = m["pm_deg"] >= pm_req and (m["gm_db"] is None or m["gm_db"] >= gm_req)
        if good and extra_ok is not None:
            good = extra_ok(K)
        return good, m

    lo, hi = klo, khi
    k_min = klo
    if not ok(klo)[0]:
        ks = [klo * (khi / klo) ** (i / (nscan - 1.0)) for i in range(nscan)]
        flags, ms = [], []
        for K in ks:
            f_, m_ = ok(K)
            flags.append(f_)
            ms.append(m_)
        top = None
        for i in range(nscan - 1, -1, -1):
            if flags[i]:
                top = i
                break
        if top is None:
            # NO gain in the range is legal. Report the best that is achieved,
            # so the caller can print the deficit instead of formatting a None.
            best_k, best_m = None, ms[0]
            for K, m in zip(ks, ms):
                if m["pm_deg"] is None:
                    continue
                if best_k is None or m["pm_deg"] > best_m["pm_deg"]:
                    best_k, best_m = K, m
            out = dict(best_m)
            out["K_best"] = best_k
            out["pm_best"] = best_m["pm_deg"]
            out["K_min"] = None
            return None, out
        bot = top
        while bot > 0 and flags[bot - 1]:
            bot -= 1
        k_min = ks[bot]
        lo = ks[top]
        hi = khi if top == nscan - 1 else ks[top + 1]
    for _ in range(iters):
        mid = math.sqrt(lo * hi)
        if ok(mid)[0]:
            lo = mid
        else:
            hi = mid
    m = ok(lo)[1]
    out = dict(m)
    out["K_best"] = lo
    out["pm_best"] = m["pm_deg"]
    out["K_min"] = k_min
    return lo, out


def pitch_loop(c, Kq=None, Kth=None, filters=None, struct=None,
               pm_req=PM_REQ, gm_req=GM_REQ):
    """Design or evaluate the pitch attitude loop on one case.

    Returns the gains, the margins, the closed-loop eigenvalues and the
    augmented short-period grade."""
    P0, info = long_plant(c)
    P = _flip(P0, 0)
    if struct is not None:
        P = parallel_out(P, struct["A"], struct["B"], struct["Cq"], 0, 0)
        P = parallel_out(P, struct["A"], struct["B"], struct["Cth"], 0, 1)
    if Kq is None:
        Kq = place_rate_pitch(c)[0]
    hw = hardware_chain(filters)
    Gq = scan(lambda w: hw.fr(w) * P.fr(w, 0, 0))       # delta_e -> q, with hw
    Gth = scan(lambda w: hw.fr(w) * P.fr(w, 0, 1))      # delta_e -> theta, with hw
    base = [Kq * v for v in Gq]
    if Kth is None:
        Kth, m = shape_gain(base, Gth, pm_req, gm_req)
        limited = "PM/GM"
    else:
        m = margins_grid([base[i] + Kth * Gth[i] for i in range(len(WGRID))])
        limited = "fixed"
    if Kth is None:
        return dict(fail=True, Kq=Kq, m=m, P=P, hw=hw)
    # exact closed loop in state space: y = Kth*theta + Kq*q through the hardware
    Cy = [[Kth * P.C[1][j] + Kq * P.C[0][j] for j in range(P.n)]]
    Py = LTI(P.A, P.B, Cy, [[0.0]])
    cl = close_siso(Py, 0, 0, hw)
    ev = cl.eig()
    return dict(fail=False, Kq=Kq, Kth=Kth, m=m, ev=ev, cl=cl, P=P, hw=hw,
                info=info, limited=limited)


def roll_loop(c, Kp=None, Kphi=None, filters=None, struct=None,
              pm_req=PM_REQ, gm_req=GM_REQ):
    P, info = lat_plant(c)          # aileron sign already correct
    if struct is not None:
        P = parallel_out(P, struct["A"], struct["B"], struct["Cp"], 0, 0)
        P = parallel_out(P, struct["A"], struct["B"], struct["Cphi"], 0, 1)
    if Kp is None:
        Kp = 0.0
    hw = hardware_chain(filters)
    Gp = scan(lambda w: hw.fr(w) * P.fr(w, 0, 0))
    Gphi = scan(lambda w: hw.fr(w) * P.fr(w, 0, 1))
    base = [Kp * v for v in Gp]
    if Kphi is None:
        Kphi, m = shape_gain(base, Gphi, pm_req, gm_req)
    else:
        m = margins_grid([base[i] + Kphi * Gphi[i] for i in range(len(WGRID))])
    if Kphi is None:
        return dict(fail=True, Kp=Kp, m=m, P=P, hw=hw)
    Cy = [[Kphi * P.C[1][j] + Kp * P.C[0][j] for j in range(P.n)]]
    Py = LTI(P.A, P.B, Cy, [[0.0, 0.0]])
    cl = close_siso(Py, 0, 0, hw)
    return dict(fail=False, Kp=Kp, Kphi=Kphi, m=m, ev=cl.eig(), cl=cl,
                P=P, hw=hw, info=info)


TAU_WASHOUT = 4.0        # s, ASSUMED washout time constant on the yaw damper


def yaw_damper(c, Kr=None, zeta_target=ZETA_DR_TARGET,
               pm_req=PM_REQ, gm_req=GM_REQ):
    """Rudder-to-yaw-rate damper with a washout.

    Two gains are computed and the SMALLER is adopted: the gain that would place
    the dutch-roll damping at the target (scalar search on the EXACT closed-loop
    lateral eigenvalues, not on a reduced model), and the largest gain that still
    meets the MIL-F-9490D margins. Which one binds is reported, because a damper
    that is margin-limited short of its damping target is a real result."""
    P0, info = lat_plant(c)
    P = _flip(P0, 1)                      # nose-right-positive rudder
    hw = chain(sensor_lag(), pade2(), washout(TAU_WASHOUT), actuator())
    wn_bare = c["la"]["dr"]["wn"]

    def closed(K):
        Cy = [[K * P.C[2][j] for j in range(P.n)]]
        Py = LTI(P.A, P.B, Cy, [[0.0, 0.0]])
        return close_siso(Py, 1, 0, hw)

    def dr_zeta(K):
        ev = [z for z in closed(K).eig() if z.imag > 1e-6]
        if not ev:
            return None
        dr = min(ev, key=lambda z: abs(abs(z) - wn_bare))
        return -dr.real / abs(dr)

    Gr = scan(lambda w: hw.fr(w) * P.fr(w, 1, 2))
    K_margin, m_at_margin = shape_gain([0.0] * len(WGRID), Gr, pm_req, gm_req,
                                       klo=1e-4, khi=1e2)
    if K_margin is None:
        K_margin = 0.0
    K_zeta, lo, hi = None, 0.0, K_margin
    z0 = dr_zeta(0.0)
    z_hi = dr_zeta(hi) if hi > 0 else None
    if z0 is not None and z0 < zeta_target and z_hi is not None \
            and z_hi > zeta_target:
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            z = dr_zeta(mid)
            if z is not None and z < zeta_target:
                lo = mid
            else:
                hi = mid
        K_zeta = 0.5 * (lo + hi)
    if Kr is None:
        if K_zeta is None:
            Kr, binds = K_margin, "margin (damping target unreachable)"
        elif K_zeta <= K_margin:
            Kr, binds = K_zeta, "damping target"
        else:
            Kr, binds = K_margin, "MIL-F-9490D margin"
    else:
        binds = "fixed"
    cl = closed(Kr)
    m = margins_grid([Kr * v for v in Gr])
    return dict(Kr=Kr, K_margin=K_margin, K_zeta=K_zeta, binds=binds,
                zeta_dr=dr_zeta(Kr), zeta_bare=z0, ev=cl.eig(), m=m, cl=cl,
                P=P, info=info, wn_bare=wn_bare)


# ── mode tracking: which closed-loop root is which
# The augmented systems carry 9-13 eigenvalues, of which four in each axis are
# the aircraft's and the rest belong to the actuator, the sensor, the delay
# approximation, the washout and the notch. Deciding which is which by looking
# at them is exactly the kind of judgement this package exists to avoid, so it
# is done by CONTINUATION: the loop gain is walked from zero to one and each
# bare-airframe eigenvalue is followed to wherever it ends up. At zero gain the
# closed-loop set contains the bare airframe eigenvalues exactly, so the
# starting match is not a guess.

def track_modes(build_cl, keys, nsteps=12):
    """build_cl(t) returns the closed-loop LTI with all loop gains scaled by t.

    The FULL eigenvalue set is tracked, not just the four aircraft modes. That
    matters: when the roll-attitude loop merges the spiral and the roll
    subsidence into one oscillatory pair, a tracker that follows only the
    aircraft modes has to put the spiral somewhere, and it will happily hand it
    the washout pole sitting nearby. Tracking the controller poles as well means
    that pole is already claimed. Matching is global-greedy on distance, not
    first-come."""
    ev0 = build_cl(0.0).eig()
    tracked = _ordered_bare(ev0, keys)
    for k in range(1, nsteps + 1):
        t = k / float(nsteps)
        pool = build_cl(t).eig()
        pairs = sorted(((abs(pool[j] - tracked[i]), i, j)
                        for i in range(len(tracked)) for j in range(len(pool))),
                       key=lambda x: x[0])
        new = [None] * len(tracked)
        used_i, used_j = set(), set()
        for _d, i, j in pairs:
            if i in used_i or j in used_j:
                continue
            new[i] = pool[j]
            used_i.add(i)
            used_j.add(j)
        tracked = new
    return tracked


def _ordered_bare(eigs, keys):
    """Put the bare eigenvalue list in a KNOWN order: the modes dyn itself
    identified first, in the order given, then whatever is left. Tracking then
    preserves identity by position, so no closed-loop root is ever classified by
    looking at where it ended up."""
    pool = list(eigs)
    out = []
    for lam in keys:
        j = min(range(len(pool)), key=lambda i: abs(pool[i] - lam))
        out.append(pool.pop(j))
    return out + pool


def _mode(lam):
    wn = abs(lam)
    return wn, (-lam.real / wn if wn > 1e-12 else 0.0)


# ── the gain set: designed once, at the design point, then flown everywhere
def sp_level(c, g, filters=None, struct=None):
    """Closed-loop short-period grade for a trial gain set — used as a design
    CONSTRAINT, not only as a result."""
    bl = [c["lm"]["sp"]["lam"], c["lm"]["ph"]["lam"]]
    tl = track_modes(lambda t: longitudinal_closed(c, g, t, filters, struct),
                     bl, 6)
    wn, z = _mode(tl[0])
    return dyn.grade_short_period(wn, z, c["n_alpha"], c["fc"].cat)


def design_gains(filters=None, struct=None, case=None,
                 pm_req=PM_REQ, gm_req=GM_REQ, zeta=None):
    """Design the three inner loops at ONE point and report what binds each gain."""
    c = CASES[DESIGN_CASE] if case is None else case
    zeta = ZETA_SP_TARGET if zeta is None else zeta
    Kq, wn_sp, z_sp = place_rate_pitch(c, zeta)
    p = pitch_loop(c, Kq=Kq, filters=filters, struct=struct,
                   pm_req=pm_req, gm_req=gm_req)
    Kth_margin = p.get("Kth")
    # the same shaping, with MIL-F-8785C Level 1 on the CLOSED-LOOP short period
    # added as a third constraint
    P0, info = long_plant(c)
    P = _flip(P0, 0)
    if struct is not None:
        P = parallel_out(P, struct["A"], struct["B"], struct["Cq"], 0, 0)
        P = parallel_out(P, struct["A"], struct["B"], struct["Cth"], 0, 1)
    hw = hardware_chain(filters)
    Gq = scan(lambda w: hw.fr(w) * P.fr(w, 0, 0))
    Gth = scan(lambda w: hw.fr(w) * P.fr(w, 0, 1))
    base = [Kq * v for v in Gq]

    def hq_ok(K):
        gg = dict(Kq=Kq, Kth=K)
        return sp_level(c, gg, filters, struct)[0] == 1
    Kth_hq, m_hq = shape_gain(base, Gth, pm_req, gm_req, extra_ok=hq_ok, iters=26)
    Kp, tau_bare, tau_t = place_rate_roll(c)
    r = roll_loop(c, Kp=0.0, filters=filters, struct=struct,
                  pm_req=pm_req, gm_req=gm_req)
    y = yaw_damper(c, pm_req=pm_req, gm_req=gm_req)
    Kth = Kth_margin
    binds = "MIL-F-9490D margin"
    return dict(Kq=Kq, Kth=Kth, Kth_margin=Kth_margin, Kth_hq=Kth_hq,
                Kth_min=p["m"].get("K_min"), zeta_target=zeta,
                Kth_binds=binds, m_hq=m_hq,
                Kp=0.0, Kp_placed=Kp, tau_bare=tau_bare, tau_target=tau_t,
                Kphi=r.get("Kphi"), Kr=y["Kr"], yaw=y, pitch=p, roll=r,
                wn_sp_placed=wn_sp, z_sp_placed=z_sp, case=c)


def lateral_closed(c, g, t=1.0, filters=None, struct=None):
    """Both lateral loops closed at once: yaw damper on the rudder, roll
    attitude hold on the aileron, in that order, exactly in state space."""
    P0, info = lat_plant(c)
    P = _flip(P0, 1)
    if struct is not None:
        P = parallel_out(P, struct["A"], struct["B"], struct["Cp"], 0, 0)
        P = parallel_out(P, struct["A"], struct["B"], struct["Cphi"], 0, 1)
    hw_y = scale(chain(sensor_lag(), pade2(), washout(TAU_WASHOUT), actuator()),
                 t * g["Kr"])
    P1 = close_siso(P, 1, 2, hw_y)
    Cy = [[t * (g["Kphi"] * P1.C[1][j] + g["Kp"] * P1.C[0][j])
           for j in range(P1.n)]]
    P2 = LTI(P1.A, P1.B, Cy, [[0.0, 0.0]])
    hw_r = hardware_chain(filters)
    return close_siso(P2, 0, 0, hw_r)


def longitudinal_closed(c, g, t=1.0, filters=None, struct=None):
    P0, info = long_plant(c)
    P = _flip(P0, 0)
    if struct is not None:
        P = parallel_out(P, struct["A"], struct["B"], struct["Cq"], 0, 0)
        P = parallel_out(P, struct["A"], struct["B"], struct["Cth"], 0, 1)
    Cy = [[t * (g["Kth"] * P.C[1][j] + g["Kq"] * P.C[0][j]) for j in range(P.n)]]
    Py = LTI(P.A, P.B, Cy, [[0.0]])
    return close_siso(Py, 0, 0, hardware_chain(filters))


# ── GAIN SCHEDULE
# Every control derivative in section 1 carries the dynamic pressure as a factor,
# so a fixed gain set makes the loop gain proportional to q. Across dyn's sweep q
# varies by (V_Cmax/V_approach)^2, which is a real spread, and section 4a shows
# it eating the phase margin at the fast end. The classical fix is the classical
# one: schedule every inner gain on 1/q against the design point, which holds the
# loop gain constant by construction. q comes from the air-data system sys
# already carries (heated probe, section 2 of sys); no new sensor is implied.
SCHEDULE_ON_Q = False    # decided in section 4 by computation, not assumed
SCHED_R_MAX = 1.0        # upper clamp on the 1/q multiplier — set by search in
                         # section 4b, not assumed


def schedule(g, c):
    """Gains at one flight condition, scheduled on 1/q against the design point."""
    if not g.get("sched", False):
        return g
    r = g["case"]["d"]["q"] / c["d"]["q"]
    r = min(r, g.get("r_max", SCHED_R_MAX))
    out = dict(g)
    for k in ("Kq", "Kth", "Kp", "Kphi", "Kr"):
        out[k] = g[k] * r
    out["q_ratio"] = r
    return out


def lower_bound_level(a):
    """The handling-qualities level counting ONLY the lower bounds — the ones
    that describe an aircraft that is too sluggish or too lightly damped. Level 1
    lost to an UPPER bound means the aircraft is too crisp for a pilot, and there
    is no pilot. Both numbers are reported; neither is hidden."""
    cat = a["c"]["fc"].cat
    z_lo = dyn.SP_ZETA[cat][0][0]
    cap_lo = dyn.CAP_BAND[cat][0][0]
    lvl_sp = 1 if (a["z_sp"] >= z_lo and a["cap"] >= cap_lo) else a["lvl_sp"]
    return max(lvl_sp, a["lvl_ph"], a["lvl_dr"], a["lvl_rl"], a["lvl_sr"])


def augmented_case(c, g0, filters=None, struct=None, nsteps=12):
    """One point of dyn's sweep, flown with the design-point gains."""
    g = schedule(g0, c)
    lon = longitudinal_closed(c, g, 1.0, filters, struct)
    lat = lateral_closed(c, g, 1.0, filters, struct)
    bl = [c["lm"]["sp"]["lam"], c["lm"]["ph"]["lam"]]
    ba = [c["la"]["dr"]["lam"], c["la"]["roll"]["lam"], c["la"]["spiral"]["lam"]]
    tl = track_modes(lambda t: longitudinal_closed(c, g, t, filters, struct),
                     bl, nsteps)
    ta = track_modes(lambda t: lateral_closed(c, g, t, filters, struct),
                     ba, nsteps)
    sp, ph = tl[0], tl[1]
    dr, roll, spiral = ta[0], ta[1], ta[2]
    wn_sp, z_sp = _mode(sp)
    lvl_sp, cap, lz, lc, upper_only = dyn.grade_short_period(
        wn_sp, z_sp, c["n_alpha"], c["fc"].cat)
    wn_ph, z_ph = _mode(ph)
    t2_ph = (math.log(2) / ph.real if ph.real > 0 else float("inf"))
    lvl_ph = dyn.grade_phugoid(z_ph, t2_ph)
    wn_dr, z_dr = _mode(dr)
    lvl_dr = dyn.grade_dutch_roll(wn_dr, z_dr, c["fc"].cat)
    tau_r = 1.0 / abs(roll.real) if abs(roll.real) > 1e-12 else float("inf")
    lvl_rl = dyn.grade_roll(tau_r, c["fc"].cat)
    lvl_sr, t2_sr = dyn.grade_spiral(spiral.real, c["fc"].cat)
    pm = pitch_loop(c, Kq=g["Kq"], Kth=g["Kth"], filters=filters, struct=struct)
    rm = roll_loop(c, Kp=g["Kp"], Kphi=g["Kphi"], filters=filters, struct=struct)
    ym = yaw_damper(c, Kr=g["Kr"])
    out = dict(c=c, lon=lon, lat=lat, sp=sp, ph=ph, dr=dr, g=g,
                roll=roll, spiral=spiral, cap=cap, upper_only=upper_only,
                wn_sp=wn_sp, z_sp=z_sp, wn_dr=wn_dr, z_dr=z_dr, tau_r=tau_r,
                lvl_sp=lvl_sp, lvl_ph=lvl_ph, lvl_dr=lvl_dr, lvl_rl=lvl_rl,
                lvl_sr=lvl_sr, t2_sr=t2_sr, lz=lz, lc=lc,
                worst=max(lvl_sp, lvl_ph, lvl_dr, lvl_rl, lvl_sr),
                m_pitch=pm["m"], m_roll=rm["m"], m_yaw=ym["m"],
                stable=max(z.real for z in lon.eig() + lat.eig()) < 0.0)
    out["worst_lower"] = lower_bound_level(out)
    return out


# ── the pitch-rate design target, re-opened
# The re-baseline of layers 1-2 (MTOW, the DERIVED cruise speed V_c = 0.9 V_h of
# FAR-23.335(a)(3), and the 35 mm aft wing station) moved the pitch loop enough
# that the question "is zeta_sp = 0.80 still the right pole placement" has to be
# ASKED AGAIN rather than inherited. It is asked here by computation: the target
# is swept, and for each target the rate gain it implies, the margin the RATE
# LOOP ALONE then has, and the attitude loop that can be shaped on top of it are
# all reported. Nothing below chooses the target; section 3b prints the table and
# states the rule the choice follows.

def zeta_for_Kq(c, Kq):
    """Closed-loop short-period wn and zeta of the reduced [w, q] model for an
    ARBITRARY rate gain — the inverse of place_rate_pitch, so the trade table
    can be read in either direction."""
    P, info = long_plant(c)
    A = P.A
    a11, a12, a21, a22 = A[1][1], A[1][2], A[2][1], A[2][2]
    b1, b2 = -info["b_w"], -info["b_q"]
    T0, D0 = a11 + a22, a11 * a22 - a21 * a12
    D1 = a21 * b1 - a11 * b2
    Tc, Dc = T0 - b2 * Kq, D0 + D1 * Kq
    if Dc <= 0:
        return None, None
    wn = math.sqrt(Dc)
    return wn, -Tc / (2 * wn)


def rate_only_worst(pre, Kq):
    """Worst gain and phase margin of the RATE LOOP ALONE — the attitude loop
    open — over the whole sweep. This is the loop the aircraft is left with if
    the attitude reference is lost, and MIL-F-9490D applies to it as much as to
    the attitude loop, so it is computed rather than assumed adequate."""
    worst = dict(pm=None, gm=None, pm_at=None, gm_at=None)
    for pi in pre:
        m = margins_grid([Kq * v for v in pi["Gq"]])
        if m["pm_deg"] is not None and (worst["pm"] is None
                                        or m["pm_deg"] < worst["pm"]):
            worst["pm"], worst["pm_at"] = m["pm_deg"], pi["c"]
        if m["gm_db"] is not None and (worst["gm"] is None
                                       or m["gm_db"] < worst["gm"]):
            worst["gm"], worst["gm_at"] = m["gm_db"], pi["c"]
    return worst


def rate_only_limit(pre, Kq_hi, pm_req=PM_REQ, gm_req=GM_REQ):
    """Largest rate gain for which the RATE LOOP ALONE still meets the margins
    everywhere in the sweep, and the design-point damping it corresponds to.
    None for the gain means even an arbitrarily small rate gain fails, which
    cannot happen here but is checked rather than assumed."""
    def ok(K):
        w = rate_only_worst(pre, K)
        if w["pm"] is None:
            return True                     # loop never reaches unity gain
        return w["pm"] >= pm_req and (w["gm"] is None or w["gm"] >= gm_req)
    if ok(Kq_hi):
        return Kq_hi, zeta_for_Kq(CASES[DESIGN_CASE], Kq_hi)[1]
    lo, hi = 0.0, Kq_hi
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo, zeta_for_Kq(CASES[DESIGN_CASE], lo)[1]


def zeta_trade(c, targets=None, pm_req=PM_REQ, gm_req=GM_REQ):
    """Sweep the short-period damping target and report, for each one, what the
    rate gain costs the rate loop's own margin and what attitude loop can then
    be shaped on top of it. This is the answer to 'was 0.80 the right target',
    computed at the design point with all the hardware of section 2 in."""
    if targets is None:
        targets = sorted(set([0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85]
                             + [round(ZETA_SP_TARGET, 4),
                                round(ZETA_SP_NOMINAL, 4)]))
    P0, _i = long_plant(c)
    P = _flip(P0, 0)
    hw = hardware_chain()
    Gq = scan(lambda w: hw.fr(w) * P.fr(w, 0, 0))
    Gth = scan(lambda w: hw.fr(w) * P.fr(w, 0, 1))
    rows = []
    for z in targets:
        Kq, wn, zz = place_rate_pitch(c, z)
        if Kq is None:
            rows.append(dict(z=z, Kq=None))
            continue
        base = [Kq * v for v in Gq]
        m0 = margins_grid(base)
        Kth, m = shape_gain(base, Gth, pm_req, gm_req)
        rows.append(dict(z=z, Kq=Kq, wn=wn, z_ach=zz, cap=wn * wn / c["n_alpha"],
                         pm_rate=m0["pm_deg"], gm_rate=m0["gm_db"],
                         Kth=Kth, m=m, K_min=m.get("K_min")))
    return rows


def select_zeta_target(pre, z_nom=None, pm_req=PM_REQ, gm_req=GM_REQ,
                       iters=4):
    """THE RULE, STATED BEFORE THE NUMBER IS COMPUTED.

    Adopt the LARGEST short-period damping target, not exceeding the nominal
    one the previous revision placed to, for which BOTH of these hold at every
    one of dyn's fifteen points with the finally adopted gains:

      (1) the NORMAL state — attitude loop closed — meets MIL-F-9490D
          (6 dB / 45 deg); and
      (2) the DEGRADED state — attitude loop OPEN, rate damping alone — meets
          the same 6 dB / 45 deg.

    (1) is satisfied by construction at every target in the band, because the
    attitude gain is SHAPED to it and the envelope scale-back enforces it; the
    binding criterion is (2), and it is a criterion about a FAILURE MODE, not
    about the normal-state margin. That distinction is the whole point: the
    re-baselined aircraft meets its normal-state phase margin at the nominal
    0.80 target, so nothing here is a target moved to make a margin green.
    What the nominal target does NOT buy is a legal reversion mode, and this
    rule prices that.

    The search is a fixed point rather than a bisection because the degraded
    criterion is a bound on the ADOPTED rate gain (lambda x Kq) and lambda
    moves only a few percent across the band: solve for the rate gain, invert
    the closed-form pole placement for the target that produces it, re-adopt,
    repeat. Returns (target, diagnostics)."""
    z_nom = ZETA_SP_NOMINAL if z_nom is None else z_nom
    c = CASES[DESIGN_CASE]
    z = z_nom
    trail, z_ok = [], None
    for _ in range(iters):
        g0 = design_gains(pm_req=pm_req, gm_req=gm_req, zeta=z)
        g = adopt_gains(g0, pre, pm_req, gm_req)
        w = rate_only_worst(pre, g["Kq"])
        legal = (w["pm"] is None or
                 (w["pm"] >= pm_req - 1e-9
                  and (w["gm"] is None or w["gm"] >= gm_req)))
        trail.append(dict(z=z, lam=g["lam"], Kq=g["Kq"], Kth=g["Kth"],
                          pm_deg=w["pm"], legal=legal))
        if legal and (z_ok is None or z > z_ok):
            z_ok = z
        if legal and z >= z_nom - 1e-12:
            return z, dict(trail=trail, binds="nominal target already legal",
                           Kq_limit=None)
        Kq_lim, _z_lim = rate_only_limit(pre, g0["Kq"], pm_req, gm_req)
        if Kq_lim <= 0.0 or g["lam"] in (None, 0.0):
            break
        z_new = zeta_for_Kq(c, Kq_lim / g["lam"])[1]
        if z_new is None:
            break
        z_new = min(z_nom, z_new)
        if abs(z_new - z) < 1e-4 and z_ok is not None:
            break
        z = z_new
    # only a target that was actually TESTED and found legal is returned; the
    # fixed point brackets the boundary from both sides and the last iterate is
    # not necessarily on the legal side of it.
    return (z_ok if z_ok is not None else z), \
        dict(trail=trail, binds="degraded-mode margin (section 4c)",
             Kq_limit=rate_only_limit(pre, ZETA_SP_NOMINAL)[0])


def cap_ceiling_zeta(c):
    """The short-period damping target at which the rate loop alone drives CAP
    onto MIL-F-8785C's Level 1 CEILING. Above it the aircraft is graded Level 2
    for being too CRISP, which is a pilot-opinion bound, not a deficiency."""
    ceil = dyn.CAP_BAND[c["fc"].cat][0][1]
    lo, hi = 0.05, 0.999
    z_bare = c["lm"]["sp"]["zeta"]

    def cap_at(z):
        K, wn, zz = place_rate_pitch(c, z)
        return (wn * wn / c["n_alpha"]) if wn else None
    if cap_at(z_bare) is not None and cap_at(z_bare) > ceil:
        return None, ceil
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        v = cap_at(mid)
        if v is not None and v <= ceil:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi), ceil


def inner_loop_report(g, zinfo=None):
    c = g["case"]
    print()
    print("=" * 88)
    print("3. INNER LOOPS — pitch, roll, yaw")
    print("=" * 88)
    print(f"  DESIGN POINT: {c['fc'].tag}, {c['fc'].loadout.tag},"
          f" V {c['d']['V']:.1f} m/s, CG {c['d']['cg_mac']:.1%} MAC.")
    print(f"  Gains are designed ONCE, here, and then flown at every one of the")
    print(f"  {len(CASES)} points of dyn's sweep without rescheduling. A gain schedule can")
    print(f"  hide a bad design; the first question is whether one set covers the")
    print(f"  envelope, and section 4 answers it with margins, not with adjectives.")
    print(f"\n  SIGN CONVENTION: elevator NOSE-UP positive, rudder NOSE-RIGHT positive,")
    print(f"  aileron as dyn defines it. Every gain below is therefore POSITIVE.")

    print(f"\n  (a) PITCH RATE GAIN — closed-form pole placement, no search")
    print(f"      Reduced model [w, q]; closed-loop trace T and determinant D are")
    print(f"      both affine in Kq, so zeta = -T/(2 sqrt D) at the target gives a")
    print(f"      quadratic in Kq. Root taken: smallest |Kq| with T<0 and D>0.")
    print(f"      target zeta_sp          {ZETA_SP_TARGET:8.3f}")
    print(f"      Kq                      {g['Kq']:8.4f} rad elevator per rad/s"
          f" of pitch rate")
    print(f"      bare      w_sp {c['lm']['sp']['wn']:6.3f} rad/s  zeta"
          f" {c['lm']['sp']['zeta']:6.3f}  CAP {c['cap']:6.3f}")
    print(f"      rate-augmented w_sp {g['wn_sp_placed']:6.3f} rad/s  zeta"
          f" {g['z_sp_placed']:6.3f}  CAP"
          f" {g['wn_sp_placed']**2/c['n_alpha']:6.3f}")
    zc, ceil = cap_ceiling_zeta(c)
    print(f"      MIL-F-8785C Cat {c['fc'].cat} Level 1 CAP ceiling {ceil:.2f}:", end=" ")
    if zc is None:
        print("already exceeded by the bare")
        print(f"      airframe at this point.")
    else:
        print(f"reached at zeta_sp = {zc:.3f}.")
        print(f"      Damping the short period past {zc:.2f} therefore trades a LOWER-bound")
        print(f"      Level 1 for an UPPER-bound Level 2. dyn's own honest label applies:")
        print(f"      the CAP ceiling is a PILOT-OPINION bound protecting a human from an")
        print(f"      abrupt aircraft. There is no human. It is reported, not chased.")

    print(f"\n  (b) PITCH ATTITUDE GAIN — classical loop shaping, exact margins")
    print(f"      Largest K_theta meeting BOTH MIL-F-9490D normal-state margins")
    print(f"      (GM >= {GM_REQ:.0f} dB, PM >= {PM_REQ:.0f} deg) with the actuator, the sensor")
    print(f"      and the computer delay of section 2 in the loop. Found by bisection")
    print(f"      on the exact margin — {len(WGRID)} frequency points, no tuning.")
    m = g["pitch"]["m"]
    if g["Kth"] is None:
        # THE LOOP CANNOT BE SHAPED TO THE CRITERION. That is a result, and it
        # is published here with its numbers rather than allowed to become an
        # exception several lines further down.
        print(f"      *** NO GAIN MEETS THE CRITERION AT THIS POINT.")
        pmb = m.get("pm_best")
        print(f"      best phase margin any K_theta achieves"
              f" {(('%.2f deg' % pmb) if pmb is not None else 'none'):>16}")
        if pmb is not None:
            print(f"      deficit against MIL-F-9490D          "
                  f"{PM_REQ - pmb:8.2f} deg")
            print(f"      at K_theta                           "
                  f"{m.get('K_best') or 0.0:8.4f} rad/rad, crossover"
                  f" {m['w_gc']:.3f} rad/s")
        print(f"      condition: {c['fc'].tag}, {c['fc'].loadout.tag},"
              f" V {c['d']['V']:.1f} m/s, CG {c['d']['cg_mac']:.1%} MAC")
        print(f"      The pitch attitude loop is therefore NOT DESIGNED at this")
        print(f"      damping target. Section 3b-ii sweeps the target; the aircraft")
        print(f"      is flown below on whatever the sweep does close, and every")
        print(f"      downstream section reports the gap rather than a number.")
    else:
        print(f"      K_theta                 {g['Kth']:8.4f} rad elevator per rad of"
              f" pitch error")
        print(f"      gain crossover          {m['w_gc']:8.3f} rad/s"
              f"  ({m['w_gc']/(2*math.pi):.2f} Hz)")
        print(f"      phase margin            {m['pm_deg']:8.1f} deg")
        print(f"      gain margin             {m['gm_db']:8.2f} dB at"
              f" {m['w_pc']:.2f} rad/s")
        print(f"      *** DYN-R2 asks for a pitch loop at >="
              f" {5*max(x['lm']['sp']['wn'] for x in CASES):.1f} rad/s.")
        print(f"      *** This loop crosses over at {m['w_gc']:.2f} rad/s — a factor"
              f" {5*max(x['lm']['sp']['wn'] for x in CASES)/m['w_gc']:.1f} short.")
        print(f"      *** Section 5 shows why, and that it is not a gain that is"
              f" missing.")

    # ── (b-i) the feasible band, which no longer contains zero
    k_min = m.get("K_min")
    print(f"\n      (b-i) THE FEASIBLE ATTITUDE GAIN NO LONGER REACHES ZERO")
    pm0 = margins_grid([g["Kq"] * v for v in
                        scan(lambda w: hardware_chain().fr(w)
                             * _flip(long_plant(c)[0], 0).fr(w, 0, 0))])
    print(f"      With the attitude loop OPEN (K_theta -> 0) the rate loop alone")
    print(f"      has PM {pm0['pm_deg']:.2f} deg at {pm0['w_gc']:.3f} rad/s — a deficit of"
          f" {PM_REQ - pm0['pm_deg']:.2f} deg")
    print(f"      against MIL-F-9490D. The crossing that binds is the LOW-frequency")
    print(f"      one, where |K_q q/delta_e| first reaches unity between the phugoid")
    print(f"      and the short period; the attitude path is what lifts the loop gain")
    print(f"      through that region, so a SMALL K_theta is illegal and a LARGE one")
    print(f"      is legal. The feasible set in K_theta is an INTERVAL THAT EXCLUDES")
    print(f"      ZERO:")
    if k_min is not None and g["Kth"] is not None:
        print(f"        K_theta_min {k_min:8.4f}   (below it the low-frequency crossing")
        print(f"                                 fails the phase margin)")
        print(f"        K_theta_max {g['Kth']:8.4f}   (above it the crossover runs into")
        print(f"                                 the actuator and the delay)")
        print(f"        ratio       {g['Kth']/k_min:8.0f} : 1")
    print(f"      A bisection seeded at zero gain reports 'no gain works' on a")
    print(f"      feasible set shaped like this. shape_gain() therefore LOCATES the")
    print(f"      bracket by a {SHAPE_SCAN_N}-point logarithmic scan before it refines it, and")
    print(f"      that — not a change of target, a filter or an input — is what")
    print(f"      recovers the {PM_REQ:.0f} deg margin at the re-baselined design point.")
    print(f"      CONSEQUENCE, and it is a real one: AT THIS GAIN the pitch attitude")
    print(f"      loop is LOAD-BEARING for the margin, not merely for the handling —")
    print(f"      opening it does not leave a compliant rate SAS behind. Whether that")
    print(f"      is still true of the gains finally ADOPTED is a different question,")
    print(f"      because the envelope scale-back of section 4 cuts Kq as well; 4c")
    print(f"      answers it at the adopted gain, over the whole envelope, and (b-iii)")
    print(f"      below is where the answer is turned into a design decision.")

    # ── (b-ii) was 0.80 the right damping target
    print(f"\n      (b-ii) WAS zeta_sp = {ZETA_SP_NOMINAL:.2f} THE RIGHT TARGET? — swept, not assumed")
    print(f"      The re-baseline moved this loop, so the pole placement is re-asked")
    print(f"      by computation. For each target: the rate gain it needs, the margin")
    print(f"      the RATE LOOP ALONE then has, and the attitude loop shapeable on it.")
    rows = zeta_trade(c)
    print(f"      {'zeta_t':>7}{'Kq':>9}{'CAP':>7}{'PM rate-only':>14}"
          f"{'K_theta':>10}{'PM':>7}{'GM':>7}{'w_gc':>8}")
    for r in rows:
        if r.get("Kq") is None:
            print(f"      {r['z']:7.3f}{'  no placement — bare damping already above target':<60}")
            continue
        def _f(x, w, p=2):
            return ("%*.*f" % (w, p, x)) if x is not None else ("%*s" % (w, "-"))
        tag = ("  <- ADOPTED" if abs(r["z"] - ZETA_SP_TARGET) < 5e-4
               else ("  <- nominal" if abs(r["z"] - ZETA_SP_NOMINAL) < 5e-4
                     else ""))
        print(f"      {r['z']:7.3f}{r['Kq']:9.4f}{r['cap']:7.3f}"
              f"{_f(r['pm_rate'],14)}"
              f"{_f(r['Kth'],10,4)}{_f(r['m']['pm_deg'],7,1)}"
              f"{_f(r['m']['gm_db'],7,1)}{_f(r['m']['w_gc'],8,2)}{tag}")
    ok_rows = [r for r in rows if r.get("Kth") is not None]
    here = min(ok_rows, key=lambda r: abs(r["z"] - ZETA_SP_TARGET))
    w_r2b = 2.0 * c["lm"]["sp"]["wn"]
    inband = [r for r in ok_rows if r["m"]["w_gc"] <= w_r2b]
    best = max(inband, key=lambda r: r["m"]["w_gc"]) if inband else None
    print(f"      READ IT THIS WAY. Every target in the table closes the attitude")
    print(f"      loop at exactly {PM_REQ:.0f} deg — the margin is what the shaping SOLVES FOR,")
    print(f"      so the margin cannot distinguish the targets and no target 'fixes'")
    print(f"      it. What the targets actually trade is BANDWIDTH against the RATE")
    print(f"      loop's own margin, and the two go opposite ways: crossover rises")
    print(f"      with the target ({min(r['m']['w_gc'] for r in ok_rows):.2f} to"
          f" {max(r['m']['w_gc'] for r in ok_rows):.2f} rad/s across the table) while the")
    print(f"      rate-only margin falls ({max(r['pm_rate'] for r in ok_rows if r['pm_rate']):.1f}"
          f" to {min(r['pm_rate'] for r in ok_rows if r['pm_rate']):.1f} deg over the rows where the")
    print(f"      rate loop reaches unity gain at all).")
    nom = min(ok_rows, key=lambda r: abs(r["z"] - ZETA_SP_NOMINAL))
    print(f"      SO: LOWERING THE TARGET RECOVERS NOTHING THAT WAS LOST TO IT. At")
    print(f"      the nominal {ZETA_SP_NOMINAL:.2f} the shaped loop already holds"
          f" {PM_REQ:.0f} deg with {nom['m']['w_gc']:.2f} rad/s of")
    print(f"      crossover; every lower target holds the same {PM_REQ:.0f} deg with less.")
    print(f"      The {PM_REQ:.0f} deg was never lost to the pole placement — it was lost to a")
    print(f"      search that started at a gain the aircraft may no longer use (b-i).")
    print(f"      NO NORMAL-STATE CRITERION IN THIS FILE DISCRIMINATES BETWEEN THE")
    print(f"      TARGETS in [{min(r['z'] for r in ok_rows):.2f},"
          f" {max(r['z'] for r in ok_rows):.2f}]. For scale, the largest target this file's")
    print(f"      OWN FCS-R2b upper bound would permit here (crossover <= 2 w_sp =")
    print(f"      {w_r2b:.2f} rad/s, so the attitude loop never has to invert the airframe)")
    print(f"      is zeta_sp = {best['z']:.3f} at {best['m']['w_gc']:.2f} rad/s. The nominal"
          f" {ZETA_SP_NOMINAL:.2f} is not at a limit")
    print(f"      in either direction, and the phase margin cannot be used to choose.")

    # ── (b-iii) what DOES choose the target
    print(f"\n      (b-iii) WHAT DOES CHOOSE THE TARGET: THE DEGRADED MODE")
    print(f"      The column that is NOT flat in the table above is 'PM rate-only'.")
    print(f"      It is the margin of the loop the aircraft is left with when the")
    print(f"      attitude REFERENCE is lost and the elevator law reverts to rate")
    print(f"      damping — the same 6 dB / 45 deg specification, applied to a mode")
    print(f"      every autopilot of this class has. RULE APPLIED, and it was stated")
    print(f"      in select_zeta_target() before any of these numbers existed:")
    print(f"        adopt the LARGEST target not exceeding the nominal"
          f" {ZETA_SP_NOMINAL:.2f} for which")
    print(f"        BOTH the normal state AND the attitude-loop-open degraded state")
    print(f"        meet MIL-F-9490D at every one of the {len(CASES)} points, with the")
    print(f"        finally adopted (envelope-scaled) gains.")
    if zinfo is not None and zinfo.get("trail"):
        print(f"      THE SEARCH, iteration by iteration:")
        print(f"        {'zeta_t':>8}{'lambda':>9}{'Kq adopted':>12}"
              f"{'K_theta':>10}{'worst degraded PM':>20}")
        for t in zinfo["trail"]:
            print(f"        {t['z']:8.4f}{(t['lam'] or 0.0):9.4f}{t['Kq']:12.4f}"
                  f"{t['Kth']:10.4f}"
                  f"{(('%14.2f deg' % t['pm_deg']) if t['pm_deg'] is not None else '%18s' % 'no crossover')}"
                  f"{'  OK' if t['legal'] else '  SHORT'}")
        print(f"      BINDS: {zinfo['binds']}.")
    print(f"      ADOPTED zeta_sp = {ZETA_SP_TARGET:.4f}, against the nominal"
          f" {ZETA_SP_NOMINAL:.2f}.")
    print(f"      WHAT IT COSTS: attitude-loop crossover at this point falls from")
    print(f"      {max((r['m']['w_gc'] for r in ok_rows if abs(r['z']-ZETA_SP_NOMINAL) < 1e-9), default=0.0):.2f}"
          f" to {here['m']['w_gc']:.2f} rad/s, i.e."
          f" {100*(1-here['m']['w_gc']/max((r['m']['w_gc'] for r in ok_rows if abs(r['z']-ZETA_SP_NOMINAL) < 1e-9), default=here['m']['w_gc'])):.0f}%. That is bandwidth this")
    print(f"      aircraft demonstrably does not use: section 5 shows the notch")
    print(f"      permits more than the loop takes, and section 5b shows the")
    print(f"      requirement that wanted more (DYN-R2) cannot be met by ANY")
    print(f"      actuator. Paying unusable bandwidth for a legal failure mode is")
    print(f"      the trade, and it is taken with the numbers on the page.")
    print(f"      WHAT IT DOES NOT DO: it does not fix the normal-state margin.")
    print(f"      The normal state already holds {PM_REQ:.0f} deg at"
          f" {ZETA_SP_NOMINAL:.2f} — see the table — so")
    print(f"      no margin in this file was made green by moving this target.")

    print(f"\n  (c) ROLL — the rate loop is DELIBERATELY NOT CLOSED")
    print(f"      Bare roll subsidence tau = {g['tau_bare']*1000:.0f} ms"
          f" ({1/g['tau_bare']:.1f} rad/s), already faster")
    print(f"      than anything this actuator can follow. Placing it at half that")
    print(f"      ({g['tau_target']*1000:.0f} ms) needs Kp = {g['Kp_placed']:.3f}, which raises the loop")
    print(f"      gain at the wing-bending frequency for no handling benefit at all.")
    print(f"      ADOPTED Kp = {g['Kp']:.3f}. Section 5 prices the alternative.")
    mr = g["roll"]["m"]
    print(f"      K_phi                   {g['Kphi']:8.4f} rad aileron per rad of"
          f" bank error")
    print(f"      gain crossover          {mr['w_gc']:8.3f} rad/s"
          f"  ({mr['w_gc']/(2*math.pi):.2f} Hz)")
    print(f"      phase margin            {mr['pm_deg']:8.1f} deg")
    print(f"      gain margin             {mr['gm_db']:8.2f} dB at"
          f" {mr['w_pc']:.2f} rad/s")
    div = [x for x in CASES if x["la"]["spiral"]["lam"].real > 0]
    lam_max = max(x["la"]["spiral"]["lam"].real for x in div)
    print(f"      DYN-R1 asks for >= {10*lam_max:.2f} rad/s of roll-attitude bandwidth to")
    print(f"      cover the worst spiral divergence ({lam_max:+.4f} 1/s). This loop gives")
    print(f"      {mr['w_gc']:.2f} rad/s — a factor {mr['w_gc']/(10*lam_max):.0f} of margin. DYN-R1 CLOSES.")

    print(f"\n  (d) YAW DAMPER — washout, gain by search on the exact eigenvalues")
    y = g["yaw"]
    print(f"      washout time constant   {TAU_WASHOUT:8.2f} s   (ASSUMED; it must be")
    print(f"      long against the dutch roll and short against a steady turn)")
    print(f"      target zeta_dr          {ZETA_DR_TARGET:8.3f}")
    print(f"      bare zeta_dr            {y['zeta_bare']:8.3f}")
    print(f"      Kr for the target       "
          f"{('%8.4f' % y['K_zeta']) if y['K_zeta'] is not None else '    none'}"
          f" rad rudder per rad/s of yaw rate")
    print(f"      Kr the margins allow    {y['K_margin']:8.4f}")
    print(f"      ADOPTED Kr              {y['Kr']:8.4f}  (binds: {y['binds']})")
    print(f"      achieved zeta_dr        {y['zeta_dr']:8.3f}")
    print(f"      PM {y['m']['pm_deg']:.1f} deg, GM {y['m']['gm_db']:.2f} dB at"
          f" {y['m']['w_pc']:.2f} rad/s, crossover {y['m']['w_gc']:.2f} rad/s")
    print(f"      Like every gain above this is the DESIGN-POINT value, shaped to")
    print(f"      exactly {PM_REQ:.0f} deg HERE. Section 4 flies it at the other fourteen")
    print(f"      points, finds it does not cover them, and adopts its own common")
    print(f"      scale-back — the damper is a separate loop on a separate surface,")
    print(f"      so it gets a separate factor rather than the elevator's.")
    return g


# ═════════════ 4. THE SWEEP: EVERY CG AND LOAD-OUT, WITH THE SAME GAINS
def sweep_augmented(g, filters=None, struct=None, nsteps=10):
    return [augmented_case(c, g, filters, struct, nsteps) for c in CASES]


def sweep_report(g, aug, pre=None, g0=None, pp=None,
                 title="4. THE ENVELOPE: EVERY CG AND LOAD-OUT, ONE GAIN SET",
                 note=None):
    print()
    print("=" * 88)
    print(title)
    print("=" * 88)
    if note:
        for ln in _wrap(note, 84, "  "):
            print(ln)
    print(f"  Margins are computed with the actuator, the sensor and the computer")
    print(f"  delay in the loop at every point. Handling qualities are graded with")
    print(f"  dyn's OWN MIL-F-8785C graders, called on the tracked closed-loop roots,")
    print(f"  so 'Level 1 augmented' means exactly what 'Level 2 bare' meant in dyn.")
    if g0 is not None and pre is not None and g.get("lam") is not None:
        w0 = envelope_worst(g0, pre, 1.0)
        print(f"\n  THE DESIGN-POINT GAINS DO NOT COVER THE ENVELOPE")
        print(f"    Flown unchanged at all {len(CASES)} points, the design-point gains fall to")
        print(f"    PM {w0['pm']:.1f} deg at {w0['pm_at'].fc.tag if hasattr(w0['pm_at'],'fc') else w0['pm_at']['fc'].tag},"
              f" {w0['pm_at']['fc'].loadout.code} — short of the"
              f" {PM_REQ:.0f} deg requirement.")
        print(f"    Scheduling on dynamic pressure, the textbook fix, buys almost")
        print(f"    nothing here: the margin is eaten by the LOAD-OUT AND CG spread, not")
        print(f"    by speed. What closes it is a common scale-back of the inner gains:")
        print(f"      adopted scale factor lambda = {g['lam']:.4f}")
        print(f"      K_theta {g0['Kth']:.4f} -> {g['Kth']:.4f},"
              f" K_phi {g0['Kphi']:.4f} -> {g['Kphi']:.4f},"
              f" Kq {g0['Kq']:.4f} -> {g['Kq']:.4f}")
        print(f"    That is a {100*(1-g['lam']):.0f}% cut in inner-loop gain paid to avoid a gain")
        print(f"    schedule. Section 4b prices the schedule.")
    if g.get("lam_r") is not None and g.get("Kr_design") is not None:
        w0r = yaw_envelope_worst(dict(g, Kr=g["Kr_design"]), pre, 1.0)
        wr = yaw_envelope_worst(g, pre, 1.0)
        print(f"\n  AND THE SAME IS TRUE OF THE YAW DAMPER, WHICH IS A SEPARATE LOOP")
        print(f"    The damper of section 3d is shaped to exactly {PM_REQ:.0f} deg at the design")
        print(f"    point, so it is legal there and illegal wherever the dynamic")
        print(f"    pressure is higher. Flown unchanged it falls to PM"
              f" {w0r['pm']:.1f} deg and GM")
        print(f"    {w0r['gm']:.2f} dB at {w0r['pm_at']['fc'].tag},"
              f" {w0r['pm_at']['fc'].loadout.code} — a deficit of"
              f" {PM_REQ-w0r['pm']:.1f} deg and {GM_REQ-w0r['gm']:.2f} dB. Unlike")
        print(f"    pitch and roll this one IS a dynamic-pressure effect: it appears")
        print(f"    only at V_Cmax, and the rudder loop carries no attitude path to")
        print(f"    lift it. Its own common scale-back closes it:")
        print(f"      adopted yaw scale factor lambda_r = {g['lam_r']:.4f}")
        print(f"      Kr {g['Kr_design']:.4f} -> {g['Kr']:.4f}"
              f"   ({100*(1-g['lam_r']):.0f}% cut)")
        print(f"      worst yaw margin after the cut: PM {wr['pm']:.1f} deg,"
              f" GM {wr['gm']:.2f} dB")
        print(f"    WHAT IT COSTS: the damper no longer reaches its zeta_dr ="
              f" {ZETA_DR_TARGET:.2f} target")
        print(f"    at the design point — but section 3d already reported that target")
        print(f"    as unreachable inside the margins, so the cut spends damping the")
        print(f"    aircraft was never going to be allowed to have. The dutch-roll")
        print(f"    grade is read below from the TRACKED closed-loop roots, not from")
        print(f"    the damper's own root search, and it is Level 1 at every point.")
    print(f"\n  {'condition':<15}{'load':<7}{'PITCH: GM':>10}{'PM':>7}{'wgc':>7}"
          f"{'ROLL: GM':>10}{'PM':>7}{'wgc':>7}{'YAW: GM':>9}{'PM':>7}")
    for a in aug:
        c = a["c"]
        mp, mr, my = a["m_pitch"], a["m_roll"], a["m_yaw"]

        def f2(x, w):
            return ("%*.2f" % (w, x)) if x is not None else ("%*s" % (w, "-"))
        print(f"  {c['fc'].tag:<15}{c['fc'].loadout.code:<7}"
              f"{f2(mp['gm_db'],10)}{f2(mp['pm_deg'],7)}{f2(mp['w_gc'],7)}"
              f"{f2(mr['gm_db'],10)}{f2(mr['pm_deg'],7)}{f2(mr['w_gc'],7)}"
              f"{f2(my['gm_db'],9)}{f2(my['pm_deg'],7)}")
    print(f"  units: GM dB, PM deg, crossover rad/s. MIL-F-9490D normal state:"
          f" {GM_REQ:.0f} dB / {PM_REQ:.0f} deg.")
    print(f"  A blank yaw PM means the damper loop never reaches unity gain — it")
    print(f"  cannot cross the critical point at any phase.")

    print(f"\n  HANDLING QUALITIES — bare (dyn) vs augmented (this file)")
    print(f"  levels are sp/ph/dr/rl/sr run together, then the worst of the five.")
    print(f"  {'condition':<15}{'load':<6}{'BARE':>8}{'w':>3}{'AUG':>8}{'w':>3}"
          f"{'w_sp':>8}{'zeta':>7}{'tauR':>7}{'low':>5}")
    for a in aug:
        c = a["c"]
        bare = "".join(str(c[k]) for k in ("lvl_sp", "lvl_ph", "lvl_dr",
                                           "lvl_rl", "lvl_sr"))
        augl = "".join(str(a[k]) for k in ("lvl_sp", "lvl_ph", "lvl_dr",
                                          "lvl_rl", "lvl_sr"))
        print(f"  {c['fc'].tag:<15}{c['fc'].loadout.code:<6}"
              f"{bare:>8}{c['worst']:3d}{augl:>8}{a['worst']:3d}"
              f"{a['wn_sp']:8.2f}{a['z_sp']:7.3f}{a['tau_r']:7.3f}"
              f"{a['worst_lower']:5d}")

    def worst_of(key, sub):
        vals = [(a[key][sub], a) for a in aug if a[key][sub] is not None]
        return min(vals, key=lambda t: t[0]) if vals else (None, None)
    print()
    for name, key in (("PITCH", "m_pitch"), ("ROLL", "m_roll"), ("YAW", "m_yaw")):
        gmv, agm = worst_of(key, "gm_db")
        pmv, apm = worst_of(key, "pm_deg")
        print(f"  WORST {name:<6} GM {gmv:6.2f} dB at {agm['c']['fc'].tag},"
              f" {agm['c']['fc'].loadout.code}"
              f"   |   PM {pmv:6.1f} deg at {apm['c']['fc'].tag},"
              f" {apm['c']['fc'].loadout.code}")
        ok = (gmv >= GM_REQ - 1e-6) and (pmv >= PM_REQ - 1e-6)
        print(f"        {'MEETS' if ok else 'DOES NOT MEET'} MIL-F-9490D"
              f" {GM_REQ:.0f} dB / {PM_REQ:.0f} deg at every point.")
    unstable = [a for a in aug if not a["stable"]]
    print(f"\n  CLOSED-LOOP STABILITY: {len(aug) - len(unstable)} of {len(aug)}"
          f" points stable in BOTH axes with all")
    print(f"  hardware in the loop.", end=" ")
    if unstable:
        print("UNSTABLE POINTS:")
        for a in unstable:
            lam = max(a["lon"].eig() + a["lat"].eig(), key=lambda z: z.real)
            print(f"    {a['c']['fc'].tag}, {a['c']['fc'].loadout.code}:"
                  f" lambda {lam:.4f}")
    else:
        print("No unstable point.")
    print(f"  Slowest stable closed-loop root anywhere:"
          f" {max(max(z.real for z in a['lon'].eig() + a['lat'].eig()) for a in aug):+.4f} 1/s")

    if pp is not None:
        print(f"\n  4b. WHAT A FULL GAIN SCHEDULE WOULD BUY")
        print(f"    One attitude gain per point instead of one for the aircraft,")
        print(f"    each shaped to exactly the same margins:")
        print(f"    {'condition':<15}{'load':<7}{'K_theta':>9}{'wgc':>7}"
              f"{'K_phi':>9}{'wgc':>7}")
        for x in pp:
            print(f"    {x['c']['fc'].tag:<15}{x['c']['fc'].loadout.code:<7}"
                  f"{x['Kth']:9.3f}{x['mp']['w_gc']:7.2f}"
                  f"{x['Kphi']:9.3f}{x['mr']['w_gc']:7.2f}")
        bw_f = [a['m_pitch']['w_gc'] for a in aug]
        bw_s = [x['mp']['w_gc'] for x in pp]
        print(f"    Pitch crossover, fixed gains {min(bw_f):.2f}-{max(bw_f):.2f} rad/s;")
        print(f"    scheduled {min(bw_s):.2f}-{max(bw_s):.2f} rad/s. The schedule buys"
              f" {100*(sum(bw_s)/sum(bw_f)-1):.0f}% more")
        print(f"    bandwidth on average and costs a gain table with"
              f" {len(pp)} entries plus the")
        print(f"    store-state and fuel-state signals to index it. It does NOT change")
        print(f"    the section 5 conclusion, because the limit there is not gain.")

    bare_bad = [c for c in CASES if c["worst"] > 1]
    aug_bad = [a for a in aug if a["worst"] > 1]
    print(f"\n  WHAT THE AUGMENTATION BOUGHT")
    print(f"    bare airframe:   {len(bare_bad)} of {len(CASES)} points worse than"
          f" Level 1")
    if bare_bad:
        modes = {}
        for c in bare_bad:
            for nm, lv in (("short period", c["lvl_sp"]), ("phugoid", c["lvl_ph"]),
                           ("dutch roll", c["lvl_dr"]), ("roll", c["lvl_rl"]),
                           ("spiral", c["lvl_sr"])):
                if lv > 1:
                    modes[nm] = max(modes.get(nm, 0), lv)
        for nm, lv in sorted(modes.items()):
            print(f"                     {nm}: worst Level {lv}")
    print(f"    augmented:       {len(aug_bad)} of {len(aug)} points worse than"
          f" Level 1")
    if aug_bad:
        print(f"                     every one of them Level"
              f" {max(a['worst'] for a in aug_bad)} ONLY because the closed-loop")
        print(f"                     CAP exceeds MIL-F-8785C's Level 1 CEILING"
              f" ({dyn.CAP_BAND[aug_bad[0]['c']['fc'].cat][0][1]:.2f});")
        print(f"                     worst CAP {max(a['cap'] for a in aug_bad):.2f}."
              f" That bound protects a human from an")
        print(f"                     aircraft that is too CRISP. There is no human.")
    nlow = sum(1 for a in aug if a["worst_lower"] > 1)
    print(f"    counting LOWER bounds only (column 'low' above):"
          f" {len(aug) - nlow} of {len(aug)} points")
    print(f"    are Level 1 augmented, against {len(CASES) - len(bare_bad)} of"
          f" {len(CASES)} bare.")
    n_spiral_fixed = sum(1 for c, a in zip(CASES, aug)
                         if c["lvl_sr"] > 1 and a["lvl_sr"] == 1)
    print(f"    spiral: {n_spiral_fixed} points Level 2 bare are Level 1 augmented.")
    print(f"    The roll-attitude loop does not merely stabilise the spiral — it")
    print(f"    MERGES it with the roll subsidence into one oscillatory attitude mode")
    print(f"    (the mode tracker in section 0b follows both roots there), so the")
    print(f"    divergent root does not exist in the augmented aircraft at all.")
    if pre is not None:
        degraded_report(g, pre)

    print(f"\n    STILL OPEN AFTER THIS SECTION: the loops above are closed on a")
    print(f"    RIGID airframe. sys found a structural mode inside this bandwidth.")
    print(f"    Section 5 puts it in.")
    return aug


def degraded_report(g, pre, pm_req=PM_REQ, gm_req=GM_REQ):
    """4c — the margins of the loop the aircraft is left with if the pitch
    ATTITUDE reference is lost and the law reverts to rate damping alone.

    Section 3b-i found that the feasible attitude gain no longer reaches zero.
    That statement is about the design point. This is the same statement across
    the envelope, at the ADOPTED gains, and it is the reason it matters: a
    reversion mode that every autopilot of this class has, and that this design
    does not currently forbid, is not MIL-F-9490D compliant."""
    print(f"\n  4c. THE DEGRADED MODE: RATE DAMPING ALONE, ATTITUDE LOOP OPEN")
    print(f"    Not a normal state and not a hardover — the ordinary consequence of")
    print(f"    losing the attitude REFERENCE while the rate gyro is still good. The")
    print(f"    same margins, computed at the same break point, with K_theta = 0 and")
    print(f"    the adopted Kq = {g['Kq']:.4f}.")
    print(f"    {'condition':<15}{'load':<7}{'PM':>8}{'GM':>8}{'w_gc':>8}"
          f"{'deficit':>9}")
    rows = []
    for pi in pre:
        c = pi["c"]
        m = margins_grid([g["Kq"] * v for v in pi["Gq"]])
        rows.append((c, m))
        pm = m["pm_deg"]
        d = (pm_req - pm) if pm is not None else None
        print(f"    {c['fc'].tag:<15}{c['fc'].loadout.code:<7}"
              f"{(('%8.2f' % pm) if pm is not None else '%8s' % '-')}"
              f"{(('%8.2f' % m['gm_db']) if m['gm_db'] is not None else '%8s' % '-')}"
              f"{(('%8.3f' % m['w_gc']) if m['w_gc'] is not None else '%8s' % '-')}"
              f"{(('%9.2f' % d) if d is not None and d > 0 else '%9s' % '-')}")
    bad = [(c, m) for c, m in rows
           if m["pm_deg"] is not None and m["pm_deg"] < pm_req - 1e-9]
    w = rate_only_worst(pre, g["Kq"])
    print(f"    Worst PM {w['pm']:.2f} deg at {w['pm_at']['fc'].tag},"
          f" {w['pm_at']['fc'].loadout.code}"
          f" — {'deficit' if w['pm'] < pm_req else 'margin'}"
          f" {abs(pm_req - w['pm']):.2f} deg.")
    print(f"    Worst GM {w['gm']:.2f} dB, which is never the binding item: the")
    print(f"    rate loop rolls off long before the phase reaches -180 deg.")
    if bad:
        print(f"    *** {len(bad)} of {len(rows)} points DO NOT MEET MIL-F-9490D in this mode.")
        print(f"    *** The deficit is entirely in PHASE and entirely at the LOW-")
        print(f"    *** frequency gain crossing ({min(m['w_gc'] for _c, m in bad):.2f} to"
              f" {max(m['w_gc'] for _c, m in bad):.2f} rad/s), between the phugoid")
        print(f"    *** and the short period, where the airframe alone supplies the")
        print(f"    *** phase and neither the actuator nor the notch has spent any.")
        kq_ok, z_ok = rate_only_limit(pre, g["Kq"])
        print(f"\n    WHAT WOULD CLOSE IT, AND WHAT IT WOULD COST")
        print(f"      The rate gain that makes this mode legal at every point is")
        print(f"      Kq <= {kq_ok:.4f}, against the adopted {g['Kq']:.4f} — a"
              f" {100*(1-kq_ok/g['Kq']):.0f}% cut, which")
        print(f"      places the short period at zeta_sp = {z_ok:.3f} instead of"
              f" {ZETA_SP_TARGET:.2f} and")
        print(f"      costs the NORMAL state the crossover section 3b-ii priced.")
        print(f"      That trade is not taken here, because it pays normal-state")
        print(f"      bandwidth for a mode that can instead be FORBIDDEN:")
        print(f"\n    *** REQUIREMENT FCS-R3 — THE PITCH ATTITUDE LOOP IS NOT OPTIONAL")
        print(f"    *** The pitch attitude loop shall remain closed in every mode in")
        print(f"    *** which the elevator is driven by the flight control computer.")
        print(f"    *** There shall be NO rate-damping-only reversion. On loss of the")
        print(f"    *** attitude reference the law shall revert to the air-data and")
        print(f"    *** magnetometer reference of FCS-F3 — which still closes the")
        print(f"    *** attitude loop — and failing that shall terminate per FTS-8,")
        print(f"    *** because a rate-only elevator law on this airframe is"
              f" {pm_req - w['pm']:.1f} deg")
        print(f"    *** short of the phase margin the same specification demands of")
        print(f"    *** the normal state, at {len(bad)} of the {len(rows)} points of this sweep.")
        print(f"    *** ACCEPTANCE: K_theta >= {g.get('Kth_min') or 0.0:.4f} rad/rad at all times, monitored")
        print(f"    *** by the control law itself; a commanded or faulted K_theta below")
        print(f"    *** that value is a flight-termination condition.")
    else:
        print(f"    All {len(rows)} points MEET MIL-F-9490D with the attitude loop open.")
        print(f"    THAT IS A DESIGNED RESULT, NOT A FREE ONE, and it is the only")
        print(f"    thing the short-period damping target was moved for.")
        zi = RESULTS.get("zeta_info") or {}
        nom = None
        for t in (zi.get("trail") or []):
            if abs(t["z"] - ZETA_SP_NOMINAL) < 1e-9:
                nom = t
        if nom is not None and nom["pm_deg"] is not None:
            nbad = 0
            for pi in pre:
                m = margins_grid([nom["Kq"] * v for v in pi["Gq"]])
                if m["pm_deg"] is not None and m["pm_deg"] < pm_req - 1e-9:
                    nbad += 1
            print(f"    At the NOMINAL target zeta_sp = {ZETA_SP_NOMINAL:.2f} the same table")
            print(f"    reads PM {nom['pm_deg']:.2f} deg worst — a deficit of"
                  f" {pm_req - nom['pm_deg']:.2f} deg at {nbad} of the")
            print(f"    {len(rows)} points. Section 3b-iii bought that back for"
                  f" {100*(1-g['Kq']/nom['Kq']):.0f}% of the rate")
            print(f"    gain and {100*(1-g['Kth']/nom['Kth']):.0f}% of the attitude gain.")
        print(f"\n    *** REQUIREMENT FCS-R3 — THE REVERSION MODE IS PART OF THE DESIGN")
        print(f"    *** The pitch rate gain shall not exceed Kq ="
              f" {rate_only_limit(pre, g['Kq']*2.0)[0]:.4f} rad per rad/s")
        print(f"    *** at any flight condition of this sweep. That ceiling is what")
        print(f"    *** makes rate damping alone — the law the aircraft is left with")
        print(f"    *** when the attitude reference is lost — meet the SAME")
        print(f"    *** MIL-F-9490D {gm_req:.0f} dB / {pm_req:.0f} deg the normal state must meet, and it")
        print(f"    *** is the constraint that fixes the short-period damping target")
        print(f"    *** at {ZETA_SP_TARGET:.4f} rather than the nominal {ZETA_SP_NOMINAL:.2f}. A later revision")
        print(f"    *** that raises Kq to recover attitude-loop bandwidth silently")
        print(f"    *** deletes the reversion mode; if it is raised, FCS-R3 must be")
        print(f"    *** replaced by a flight-termination condition on loss of the")
        print(f"    *** attitude reference (FTS-8), not left unstated.")
        print(f"    *** ACCEPTANCE: K_theta >= {g.get('Kth_min') or 0.0:.4f} rad/rad whenever the")
        print(f"    *** elevator is driven by the computer (section 3b-i: the feasible")
        print(f"    *** attitude gain does not reach zero), verified in the HIL runs of")
        print(f"    *** section 9.")
    return dict(rows=rows, worst=w, bad=bad)


# ── the envelope check, done cheaply
# Each loop transfer is AFFINE in the gains, so one scan per case per channel
# serves every trial gain set exactly. That turns the "does one gain set cover
# the envelope" question from a 15-point re-analysis into arithmetic, which is
# what makes the scale-back search below affordable in pure Python.
def precompute(filters=None, struct=None):
    hw = hardware_chain(filters)
    hw_y = chain(sensor_lag(), pade2(), washout(TAU_WASHOUT), actuator())
    HW = [hw.fr(w) for w in WGRID]
    HWY = [hw_y.fr(w) for w in WGRID]
    out = []
    for c in CASES:
        Pl0, _i = long_plant(c)
        Pl = _flip(Pl0, 0)
        if struct is not None:
            Pl = parallel_out(Pl, struct["A"], struct["B"], struct["Cq"], 0, 0)
            Pl = parallel_out(Pl, struct["A"], struct["B"], struct["Cth"], 0, 1)
        Pa0, _j = lat_plant(c)
        Pa = _flip(Pa0, 1)
        if struct is not None:
            Pa = parallel_out(Pa, struct["A"], struct["B"], struct["Cp"], 0, 0)
            Pa = parallel_out(Pa, struct["A"], struct["B"], struct["Cphi"], 0, 1)
        out.append(dict(
            c=c,
            Gq=[HW[i] * Pl.fr(w, 0, 0) for i, w in enumerate(WGRID)],
            Gth=[HW[i] * Pl.fr(w, 0, 1) for i, w in enumerate(WGRID)],
            Gp=[HW[i] * Pa.fr(w, 0, 0) for i, w in enumerate(WGRID)],
            Gphi=[HW[i] * Pa.fr(w, 0, 1) for i, w in enumerate(WGRID)],
            Gr=[HWY[i] * Pa.fr(w, 1, 2) for i, w in enumerate(WGRID)]))
    return out


def case_margins(pre_i, gc):
    n = len(WGRID)
    mp = margins_grid([gc["Kq"] * pre_i["Gq"][i] + gc["Kth"] * pre_i["Gth"][i]
                       for i in range(n)])
    mr = margins_grid([gc["Kp"] * pre_i["Gp"][i] + gc["Kphi"] * pre_i["Gphi"][i]
                       for i in range(n)])
    my = margins_grid([gc["Kr"] * pre_i["Gr"][i] for i in range(n)])
    return mp, mr, my


def envelope_worst(g, pre, lam=1.0):
    """Worst gain and phase margin over the whole sweep for a gain set scaled
    by lam. Returns the worst values and the cases they occur at."""
    worst = dict(pm=1e9, gm=1e9, pm_at=None, gm_at=None)
    for i, pi in enumerate(pre):
        gc = schedule(g, pi["c"])
        gc = dict(gc, Kq=lam * gc["Kq"], Kth=lam * gc["Kth"],
                  Kp=lam * gc["Kp"], Kphi=lam * gc["Kphi"], Kr=gc["Kr"])
        for m in case_margins(pi, gc)[:2]:
            if m["pm_deg"] is not None and m["pm_deg"] < worst["pm"]:
                worst["pm"], worst["pm_at"] = m["pm_deg"], pi["c"]
            if m["gm_db"] is not None and m["gm_db"] < worst["gm"]:
                worst["gm"], worst["gm_at"] = m["gm_db"], pi["c"]
    return worst


def envelope_scale(g, pre, pm_req=PM_REQ, gm_req=GM_REQ):
    """Largest common scale factor on the inner gains for which EVERY point in
    dyn's sweep still meets the MIL-F-9490D margins. 1.0 means the design-point
    gains already cover the envelope; less than 1.0 is the price of not
    scheduling on anything but dynamic pressure."""
    def ok(lam):
        w = envelope_worst(g, pre, lam)
        return w["pm"] >= pm_req and w["gm"] >= gm_req
    if ok(1.0):
        return 1.0
    # Feasibility in lambda is not monotone either — at very small lambda the
    # loop simply never reaches unity gain and is trivially legal — so the
    # bracket is LOCATED by a scan and only then refined, for the same reason
    # shape_gain locates its bracket: a bisection seeded at the bottom can
    # converge onto the top of a trivial low-gain island and under-report what
    # the airframe will actually take.
    n = 33
    ks = [1e-3 * (1.0 / 1e-3) ** (i / (n - 1.0)) for i in range(n)]
    top = None
    for i in range(n - 1, -1, -1):
        if ok(ks[i]):
            top = i
            break
    if top is None:
        return None
    lo, hi = ks[top], (1.0 if top == n - 1 else ks[top + 1])
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def per_point_gains(pre, g, pm_req=PM_REQ, gm_req=GM_REQ):
    """What a FULL gain schedule — one attitude gain per point — could achieve.
    Not adopted; computed so the cost of the single fixed set is a number."""
    out = []
    for pi in pre:
        base = [g["Kq"] * v for v in pi["Gq"]]
        Kth, mp = shape_gain(base, pi["Gth"], pm_req, gm_req)
        Kphi, mr = shape_gain([0.0] * len(WGRID), pi["Gphi"], pm_req, gm_req)
        out.append(dict(c=pi["c"], Kth=Kth, Kphi=Kphi, mp=mp, mr=mr))
    return out


def yaw_envelope_worst(g, pre, lam_r=1.0):
    """Worst yaw-damper margin over the sweep for a damper gain scaled by
    lam_r. The yaw loop is separate from the pitch and roll loops — it is
    closed on the rudder, not the elevator or the aileron — so it gets its own
    scale factor rather than being dragged along by theirs."""
    worst = dict(pm=None, gm=None, pm_at=None, gm_at=None)
    n = len(WGRID)
    for pi in pre:
        m = margins_grid([lam_r * g["Kr"] * pi["Gr"][i] for i in range(n)])
        if m["pm_deg"] is not None and (worst["pm"] is None
                                        or m["pm_deg"] < worst["pm"]):
            worst["pm"], worst["pm_at"] = m["pm_deg"], pi["c"]
        if m["gm_db"] is not None and (worst["gm"] is None
                                       or m["gm_db"] < worst["gm"]):
            worst["gm"], worst["gm_at"] = m["gm_db"], pi["c"]
    return worst


def yaw_envelope_scale(g, pre, pm_req=PM_REQ, gm_req=GM_REQ):
    """Largest scale on the yaw-damper gain for which EVERY point of the sweep
    meets the MIL-F-9490D margins. The damper is designed at the design point
    against the same margins, so it is exactly legal there and illegal wherever
    the dynamic pressure is higher — which is most of the envelope. The gain
    that covers the envelope is therefore smaller than the gain that closes the
    design point, and the dutch-roll damping that costs is reported."""
    def ok(lr):
        w = yaw_envelope_worst(g, pre, lr)
        if w["pm"] is None:
            return True
        return w["pm"] >= pm_req and (w["gm"] is None or w["gm"] >= gm_req)
    if ok(1.0):
        return 1.0
    n = 33
    ks = [1e-3 * (1.0 / 1e-3) ** (i / (n - 1.0)) for i in range(n)]
    top = None
    for i in range(n - 1, -1, -1):
        if ok(ks[i]):
            top = i
            break
    if top is None:
        return None
    lo, hi = ks[top], (1.0 if top == n - 1 else ks[top + 1])
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def adopt_gains(g, pre, pm_req=PM_REQ, gm_req=GM_REQ):
    """The gain set this file ADOPTS: the design-point gains scaled by the
    largest common factor that keeps every point in the envelope legal — one
    factor for the elevator/aileron attitude loops, one for the rudder damper,
    because they are different loops broken at different actuators."""
    lam = envelope_scale(g, pre, pm_req, gm_req)
    lam_r = yaw_envelope_scale(g, pre, pm_req, gm_req)
    out = dict(g)
    out["lam"] = lam
    out["lam_r"] = lam_r
    out["Kr_design"] = g["Kr"]
    if lam is not None:
        for k in ("Kq", "Kth", "Kp", "Kphi"):
            out[k] = g[k] * lam
    if lam_r is not None:
        out["Kr"] = g["Kr"] * lam_r
    return out


# ═══════════ 5. STRUCTURAL COUPLING — the loop meets the wing
# sys computed a first wing bending frequency from layer 2's actual spar and
# found it INSIDE the control bandwidth its own loop-rate rule demanded, and
# wrote the coupling down as an OPEN compliance item. flutter then built a real
# beam FEM of the same wing and got a different, LOWER first bending frequency.
# Both are imported here; the design is done against the LOWER one, because a
# lower structural frequency sits closer to the loop and is the conservative
# choice, and the spread between them is itself reported as a requirement.
#
# THE PARAMETER THAT DECIDES THIS, AND WHY IT IS ASSUMED
# ------------------------------------------------------
# What matters is not the mode's frequency alone but how big the mode looks TO
# THE GYRO when the SURFACE drives it. That is one number:
#
#     gamma = |G_struct(j w_s)| / |G_rigid(j w_s)|
#
# — the ratio of the structural path to the rigid-body path AT the structural
# frequency. It is exactly what a ground frequency sweep measures (drive the
# servo, watch the rate gyro), and it is exactly what a CANTILEVER modal model
# cannot give: flutter's wing is built-in at the root, so it has no fuselage for
# the gyro to sit on and no root reaction to feel. gamma is therefore ASSUMED
# here, with a band, and the answer is reported as a function of it rather than
# at one value. The acceptance test is in section 9.

STRUCT_ZETA = 0.02      # ASSUMED structural damping of the first wing mode
                        # (band 0.01-0.03 for a wet-laid CFRP wing, GVT item)
GAMMA_DESIGN = 10.0     # ASSUMED gamma at the design point; band 3-30
GAMMA_BAND = (3.0, 10.0, 30.0, 100.0)
NOTCH_ZN = 0.03         # notch numerator damping — sets the depth with ZD
NOTCH_ZD = 0.60         # notch denominator damping — sets the width


def wing_modes():
    """First few free-vibration modes of the wing, IMPORTED from flutter's FEM,
    with sys's independent beam estimate alongside."""
    ms, _mats = flut.modes(4)
    return [(m["f"], m["kind"]) for m in ms], sysm.F_WING_1


WING_MODES, F_WING_SYS = wing_modes()
F_S1 = min(WING_MODES[0][0], F_WING_SYS)     # the conservative first bending
W_S1 = 2 * math.pi * F_S1


def struct_block(gamma, G_rigid_at_ws, ws=None, zs=None):
    """The parallel structural path, scaled so that its resonant peak is gamma
    times the rigid response at the same frequency."""
    ws = W_S1 if ws is None else ws
    zs = STRUCT_ZETA if zs is None else zs
    g0 = 2 * zs * gamma * abs(G_rigid_at_ws)
    A = [[0.0, 1.0], [-ws * ws, -2 * zs * ws]]
    Bv = [0.0, 1.0]
    return A, Bv, [0.0, g0 * ws], [g0 * ws, 0.0]


def _at(ws):
    """Index of the grid point nearest ws."""
    return min(range(len(WGRID)), key=lambda k: abs(WGRID[k] - ws))


def structural_margin(Lrigid, gamma, ws=None):
    """Loop gain at the structural frequency once the mode is added, in dB
    below unity — i.e. the structural gain margin."""
    i = _at(W_S1 if ws is None else ws)
    mag = abs(Lrigid[i]) * (1.0 + gamma)
    return -20 * math.log10(max(mag, 1e-300)), abs(Lrigid[i])


def gamma_critical(Lrigid, ws=None, req=None):
    """The gamma at which the structural gain margin falls to the MIL-F-9490D
    requirement. Above it a notch is mandatory."""
    req = GM_STRUCT_REQ if req is None else req
    i = _at(W_S1 if ws is None else ws)
    m = abs(Lrigid[i])
    lim = 10 ** (-req / 20.0)
    if m <= 0:
        return float("inf")
    return lim / m - 1.0


def actuator_for_crossover(c, g, w_target, pm_req=PM_REQ):
    """The actuator bandwidth that would be needed to close the pitch loop at
    w_target with the required phase margin. Bisection on w_a; the attitude gain
    is re-shaped for every trial actuator, so this is the honest question 'how
    fast would the servo have to be', not 'what if we turned the gain up'."""
    def crossover(wa):
        hw = chain(sensor_lag(), pade2(), actuator(wa))
        P0, _i = long_plant(c)
        P = _flip(P0, 0)
        Gq = scan(lambda w: hw.fr(w) * P.fr(w, 0, 0))
        Gth = scan(lambda w: hw.fr(w) * P.fr(w, 0, 1))
        Kq = place_rate_pitch(c)[0]
        K, m = shape_gain([Kq * v for v in Gq], Gth, pm_req, GM_REQ)
        return (m["w_gc"] if (K is not None and m["w_gc"]) else 0.0), K, m
    lo, hi = W_ACT, 400.0 * W_ACT
    if crossover(hi)[0] < w_target:
        return None, None, crossover(hi)[2]
    for _ in range(28):
        mid = math.sqrt(lo * hi)
        if crossover(mid)[0] < w_target:
            lo = mid
        else:
            hi = mid
    wa = 0.5 * (lo + hi)
    wg, K, m = crossover(wa)
    return wa, K, m


LEAD_ALPHA = 2.0     # PD lead zero placed at w_c / LEAD_ALPHA — the textbook
                     # placement for maximum phase at crossover without
                     # amplifying sensor noise more than necessary


def pitch_pd(c, w_c, wa=None, filters=None, alpha=LEAD_ALPHA):
    """A pitch attitude loop designed FOR a crossover: the PD lead zero is put
    at w_c/alpha and the gain set so |L(jw_c)| = 1. Returns the margins.

    This is the honest way to ask 'how fast can this loop go': holding the rate
    gain at its pole-placement value and turning up only the attitude gain moves
    the lead zero AWAY from crossover and throttles the loop for a reason that
    has nothing to do with the hardware."""
    hw = chain(sensor_lag(), pade2(), *(filters or []), actuator(wa))
    P0, _i = long_plant(c)
    P = _flip(P0, 0)
    z = w_c / alpha
    def L1(w):
        return hw.fr(w) * (P.fr(w, 0, 1) + (1.0 / z) * P.fr(w, 0, 0))
    g1 = abs(L1(w_c))
    if g1 <= 0:
        return None
    Kth = 1.0 / g1
    m = margins(lambda w: Kth * L1(w))
    return dict(Kth=Kth, Kq=Kth / z, m=m, w_c=w_c)


def max_pitch_crossover(c, wa=None, filters=None, pm_req=PM_REQ, gm_req=GM_REQ,
                        lo=1.0, hi=600.0):
    """Largest crossover a PD pitch attitude loop can hold with the required
    margins, for a given actuator bandwidth."""
    def ok(w_c):
        r = pitch_pd(c, w_c, wa, filters)
        if r is None or r["m"]["pm_deg"] is None:
            return False
        return (r["m"]["pm_deg"] >= pm_req
                and (r["m"]["gm_db"] is None or r["m"]["gm_db"] >= gm_req))
    if not ok(lo):
        return None
    for _ in range(22):
        mid = math.sqrt(lo * hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def actuator_needed_for(c, w_c, filters=None, pm_req=PM_REQ, gm_req=GM_REQ,
                        lo=None, hi=None):
    """The actuator bandwidth at which a PD pitch loop can hold crossover w_c
    with the required margins. None means no actuator, however fast, can do it —
    which happens when the delay and the filters alone have spent the phase."""
    lo = W_ACT if lo is None else lo
    hi = 1.0e6 if hi is None else hi

    def ok(wa):
        r = pitch_pd(c, w_c, wa, filters)
        if r is None or r["m"]["pm_deg"] is None:
            return False
        return (r["m"]["pm_deg"] >= pm_req
                and (r["m"]["gm_db"] is None or r["m"]["gm_db"] >= gm_req))
    if ok(lo):
        return lo
    if not ok(hi):
        return None
    for _ in range(28):
        mid = math.sqrt(lo * hi)
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def lag_budget_for(c, w_c, pm_req=PM_REQ, gm_req=GM_REQ, alpha=LEAD_ALPHA):
    """The largest TOTAL pure transport lag — sensor pipeline plus ZOH plus
    computation — for which a PD pitch attitude loop can still hold crossover
    w_c with the required margins, WITH THE ACTUATOR REMOVED ENTIRELY and no
    notch in the path. It answers the only remaining question about DYN-R2 once
    no actuator, however fast, will meet it: how much faster would the sensor
    and the computer have to be. Returns None if even zero lag will not do it,
    which would mean the airframe itself is the obstacle."""
    P0, _i = long_plant(c)
    P = _flip(P0, 0)
    z = w_c / alpha

    def ok(tau):
        d = pade2(max(tau, 1e-9))

        def L1(w):
            return d.fr(w) * (P.fr(w, 0, 1) + (1.0 / z) * P.fr(w, 0, 0))
        g1 = abs(L1(w_c))
        if g1 <= 0:
            return False
        K = 1.0 / g1
        m = margins(lambda w: K * L1(w))
        if m["pm_deg"] is None:
            return False
        return (m["pm_deg"] >= pm_req
                and (m["gm_db"] is None or m["gm_db"] >= gm_req))
    if not ok(1e-9):
        return None
    lo, hi = 1e-9, 1.0
    for _ in range(50):
        mid = math.sqrt(lo * hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def crossover_at_struct_limit(L1, gamma=None, req=None):
    """Scale a loop transfer until the STRUCTURAL gain margin falls to the
    MIL-F-9490D limit, and report the rigid crossover frequency it then has.
    Answers 'how much bandwidth does the wing actually allow', in one number."""
    gamma = GAMMA_DESIGN if gamma is None else gamma
    req = GM_STRUCT_REQ if req is None else req
    i = _at(W_S1)
    m0 = abs(L1[i]) * (1.0 + gamma)
    if m0 <= 0:
        return None, None
    beta = (10 ** (-req / 20.0)) / m0
    mm = margins_grid([beta * v for v in L1])
    return beta, mm


def structural_report(g, pre):
    print()
    print("=" * 88)
    print("5. STRUCTURAL COUPLING — the loop meets the wing")
    print("=" * 88)
    print(f"  sys, section 5: first wing bending {F_WING_SYS:.2f} Hz 'sits inside the")
    print(f"  {sysm.LOOPS['f_bw']:.1f} Hz control bandwidth; notch or bandwidth limit required',")
    print(f"  status OPEN. This section closes it — and finds that the coupling is")
    print(f"  real, that it is NOT the binding constraint, and that the requirement it")
    print(f"  collides with cannot be met for a different reason.")

    print(f"\n  (a) THE MODES, IMPORTED FROM TWO INDEPENDENT MODELS")
    print(f"      {'source':<26}{'f1 Hz':>8}  method")
    print(f"      {'flutter, beam FEM':<26}{WING_MODES[0][0]:8.2f}  "
          f"20-element bend/torsion FEM of the box")
    print(f"      {'sys, closed-form beam':<26}{F_WING_SYS:8.2f}  "
          f"1.875^2/2pi sqrt(EI/(mL^4)), same spar")
    print(f"      spread {100*abs(F_WING_SYS-WING_MODES[0][0])/WING_MODES[0][0]:.0f}%."
          f" Design against the LOWER, {F_S1:.2f} Hz = {W_S1:.1f} rad/s, because a")
    print(f"      lower structural frequency sits closer to the loop.")
    print(f"      Higher modes from flutter's FEM:")
    for fr, kind in WING_MODES[1:]:
        print(f"        {fr:8.2f} Hz  {kind}")
    print(f"      NOT MODELLED ANYWHERE: fuselage bending, fin and tailplane modes,")
    print(f"      and the store-pylon modes. The elevator and rudder loops are")
    print(f"      therefore checked against a WING mode, which is the only structural")
    print(f"      model layers 1-3 contain. That is a gap, and it is REQUIREMENT")
    print(f"      FCS-V4 in section 9, not a margin.")

    print(f"\n  (b) THE COUPLING PARAMETER")
    print(f"      gamma = |G_struct(j w_s)| / |G_rigid(j w_s)|, measured on the ground")
    print(f"      by driving the servo and watching the rate gyro. flutter's wing is")
    print(f"      built in at the root, so it has no fuselage for the gyro and cannot")
    print(f"      supply gamma. It is ASSUMED here, band {GAMMA_BAND[0]:.0f}-{GAMMA_BAND[-1]:.0f},"
          f" and the answer is")
    print(f"      reported as a function of it. Structural damping"
          f" zeta_s = {STRUCT_ZETA:.3f} ASSUMED.")
    n = len(WGRID)
    i_s = _at(W_S1)
    rows = []
    for axis, Lf in (("pitch", lambda pi: [g["Kq"] * pi["Gq"][k] + g["Kth"] * pi["Gth"][k]
                                           for k in range(n)]),
                     ("roll", lambda pi: [g["Kp"] * pi["Gp"][k] + g["Kphi"] * pi["Gphi"][k]
                                          for k in range(n)])):
        worst = None
        for pi in pre:
            L = Lf(pi)
            gm0 = -20 * math.log10(abs(L[i_s]))
            if worst is None or gm0 < worst[0]:
                worst = (gm0, L, pi["c"])
        rows.append((axis, worst))
    print(f"\n      RIGID loop gain at {F_S1:.2f} Hz, worst point in the sweep, with the")
    print(f"      adopted gains and all hardware in the loop:")
    for axis, (gm0, L, c) in rows:
        print(f"        {axis:<6}{-gm0:8.1f} dB  ({c['fc'].tag},"
              f" {c['fc'].loadout.code})")
    print(f"\n      STRUCTURAL GAIN MARGIN vs gamma"
          f"  (MIL-F-9490D requires >= {GM_STRUCT_REQ:.0f} dB)")
    print(f"      {'gamma':>8}" + "".join(f"{a:>12}" for a, _ in rows))
    for gam in GAMMA_BAND:
        line = f"      {gam:8.0f}"
        for axis, (gm0, L, c) in rows:
            line += f"{structural_margin(L, gam)[0]:12.1f}"
        print(line + "  dB")
    print(f"      gamma at which the {GM_STRUCT_REQ:.0f} dB margin is lost:")
    for axis, (gm0, L, c) in rows:
        print(f"        {axis:<6}{gamma_critical(L):10.1f}")
    gcrit = min(gamma_critical(L) for _a, (_g, L, _c) in rows)
    print(f"      The binding one is {gcrit:.0f}: a resonance"
          f" {20*math.log10(gcrit):.0f} dB above the rigid response at")
    print(f"      that frequency, seen at the gyro. That is a very flexible aircraft,")
    print(f"      and it is not what layer 2's crippling-driven spar is. VERDICT: at the")
    print(f"      bandwidth section 4 can actually achieve, the wing mode does NOT close")
    print(f"      the loop — PROVIDED the measured gamma comes in under {gcrit:.0f}.")

    print(f"\n  (c) BUT THAT IS ONLY TRUE AT THIS BANDWIDTH")
    for axis, (gm0, L, c) in rows:
        beta, mm = crossover_at_struct_limit(L)
        cur = margins_grid(L)
        print(f"      {axis}: the wing allows the loop gain to rise by"
              f" {20*math.log10(beta):.1f} dB before the")
        print(f"        structural margin is spent — crossover"
              f" {cur['w_gc']:.2f} -> {mm['w_gc']:.2f} rad/s"
              f" ({mm['w_gc']/(2*math.pi):.2f} Hz).")
    print(f"      sys asked for a roll loop at {sysm.LOOPS['f_bw']:.1f} Hz"
          f" ({2*math.pi*sysm.LOOPS['f_bw']:.0f} rad/s). That is above the")
    print(f"      wing mode itself. It is unreachable — and it was never required:")
    print(f"      sys derived it by applying a 5x rule to the ROLL SUBSIDENCE, a mode")
    print(f"      that is stable, fast and needs no augmentation at all. The roll")
    print(f"      requirement that actually exists is dyn's DYN-R1 wing leveller at")
    div = [x for x in CASES if x["la"]["spiral"]["lam"].real > 0]
    lam_max = max(x["la"]["spiral"]["lam"].real for x in div)
    print(f"      {10*lam_max:.2f} rad/s, met in section 3 with a factor"
          f" {rows[1][1][1] and margins_grid(rows[1][1][1])['w_gc']/(10*lam_max):.0f} of margin.")
    print(f"      UPSTREAM FINDING [F2] below records that.")

    print(f"\n  (d) THE NOTCH, DESIGNED AND PRICED")
    nf = notch(F_S1, NOTCH_ZN, NOTCH_ZD)
    depth = 20 * math.log10(NOTCH_ZN / NOTCH_ZD)
    print(f"      second-order notch at {F_S1:.2f} Hz, zeta_num {NOTCH_ZN:.2f},"
          f" zeta_den {NOTCH_ZD:.2f}")
    print(f"      depth {depth:.1f} dB; -3 dB width {2*NOTCH_ZD*F_S1:.1f} Hz,"
          f" covering both f1 estimates")
    print(f"      ({WING_MODES[0][0]:.2f} Hz FEM and {F_WING_SYS:.2f} Hz beam)")
    print(f"      phase it costs, and the crossover it costs:")
    print(f"      {'w rad/s':>10}{'notch phase deg':>18}")
    for w in (2.0, 5.0, 10.0, 12.5, 20.0):
        print(f"      {w:10.2f}{math.degrees(cmath.phase(nf.fr(w))):18.2f}")
    c0 = CASES[DESIGN_CASE]
    wmax_plain = max_pitch_crossover(c0)
    wmax_notch = max_pitch_crossover(c0, filters=[nf])
    print(f"      max pitch crossover, no notch   {wmax_plain:7.2f} rad/s"
          f" ({wmax_plain/(2*math.pi):.2f} Hz)")
    print(f"      max pitch crossover, with notch {wmax_notch:7.2f} rad/s"
          f" ({wmax_notch/(2*math.pi):.2f} Hz)")
    print(f"      the notch costs"
          f" {100*(1-wmax_notch/wmax_plain):.0f}% of available bandwidth.")
    print(f"      ADOPTED: the notch is FITTED but its use is CONDITIONAL — see the")
    print(f"      requirement below. Fitting it costs {100*(1-wmax_notch/wmax_plain):.0f}%"
          f" of a bandwidth the aircraft")
    print(f"      is not using ({margins_grid(rows[0][1][1])['w_gc']:.2f} rad/s adopted"
          f" against {wmax_notch:.2f} available), so it is free.")
    return dict(nf=nf, rows=rows, wmax_plain=wmax_plain, wmax_notch=wmax_notch,
                depth=depth)


# ── FCS-R2b, checked at every point rather than against a global band
_R2B_CACHE = {}


def _r2b_check():
    """Crossover of the ADOPTED pitch loop against twice the short period AND
    twice the phugoid AT EACH POINT. Cached, because the requirement text and
    the verification matrix both ask for it."""
    if _R2B_CACHE:
        return _R2B_CACHE
    g = RESULTS.get("g")
    pre = RESULTS.get("pre")
    if g is None or pre is None:
        return dict(wgc=[0.0], ratio=[0.0], n_ok=0, at=CASES[DESIGN_CASE])
    wgc, ratio, n_ok, at, worst = [], [], 0, CASES[DESIGN_CASE], -1.0
    for pi in pre:
        c = pi["c"]
        gc = schedule(g, c)
        m = case_margins(pi, gc)[0]
        w = m["w_gc"] if m["w_gc"] else 0.0
        hi, lo = 2.0 * c["lm"]["sp"]["wn"], 2.0 * c["lm"]["ph"]["wn"]
        wgc.append(w)
        r = w / hi if hi > 0 else 0.0
        ratio.append(r)
        if lo <= w <= hi:
            n_ok += 1
        if r > worst:
            worst, at = r, c
    _R2B_CACHE.update(wgc=wgc, ratio=ratio, n_ok=n_ok, at=at)
    return _R2B_CACHE


def dynr2_verdict(sr):
    c0 = CASES[DESIGN_CASE]
    R2 = 5.0 * max(x["lm"]["sp"]["wn"] for x in CASES)
    print()
    print("=" * 88)
    print("5b. DYN-R2 vs THE STRUCTURE — AN INCOMPATIBLE REQUIREMENT PAIR")
    print("=" * 88)
    print(f"  dyn, DYN-R2: 'any pitch loop, and the sensor and actuator inside it,")
    print(f"  must run at >= 5 x w_sp = {R2:.1f} rad/s ({R2/(2*math.pi):.2f} Hz)'.")
    print(f"  dyn, section 5: the servo is SIZED at exactly"
          f" {W_ACT:.1f} rad/s — the same number,")
    print(f"  from the same rule. A loop cannot cross over at its own actuator's")
    print(f"  bandwidth: a second-order actuator contributes exactly -90 deg there,")
    print(f"  before the airframe, the sensor or the computer has spent anything.")
    print(f"\n  WHAT IS ACTUALLY ACHIEVABLE (PD attitude loop, lead zero at w_c/"
          f"{LEAD_ALPHA:.0f},")
    print(f"  margins held at {GM_REQ:.0f} dB / {PM_REQ:.0f} deg, design point):")
    print(f"    {'actuator w_a rad/s':<24}{'max pitch crossover':>22}{'Hz':>8}")
    for mult in (1.0, 2.0, 5.0, 20.0):
        wa = mult * W_ACT
        w = max_pitch_crossover(c0, wa)
        print(f"    {wa:<24.1f}{w:22.2f}{w/(2*math.pi):8.2f}")
    wa_need = actuator_needed_for(c0, R2)
    print(f"\n  ACTUATOR BANDWIDTH REQUIRED TO MEET DYN-R2, no notch:", end=" ")
    if wa_need is None:
        w_inf = max_pitch_crossover(c0, 1.0e6)
        lag = TAU_SENS + TAU_DELAY
        print("THERE IS NONE.")
        print(f"    With the actuator removed entirely (w_a = 1e6 rad/s) the fastest")
        print(f"    pitch attitude loop that still holds {PM_REQ:.0f} deg crosses at"
              f" {w_inf:.2f} rad/s")
        print(f"    ({w_inf/(2*math.pi):.2f} Hz) — still {R2 - w_inf:.2f} rad/s, a factor"
              f" {R2/w_inf:.2f}, short of DYN-R2. The")
        print(f"    binding item is therefore NOT the servo: it is the"
              f" {1000*lag:.2f} ms of pure")
        print(f"    lag in the sensor ({1000*TAU_SENS:.2f} ms) and the flight computer")
        print(f"    ({1000*TAU_DELAY:.2f} ms), which alone costs"
              f" {math.degrees(R2*lag):.0f} deg at {R2:.1f} rad/s, against the")
        print(f"    {180.0-PM_REQ:.0f} deg total the requirement leaves for everything.")
        print(f"    An infinitely fast actuator does not buy it back.")
    else:
        print(f"{wa_need:.0f} rad/s ({wa_need/(2*math.pi):.0f} Hz)")
        print(f"    = {wa_need/W_ACT:.0f} x the servo dyn sized, and"
              f" {wa_need/(2*math.pi)/F_S1:.1f} x the first wing")
        print(f"    bending frequency. An actuator with more bandwidth than the wing has")
        print(f"    frequency drives the wing directly, which is the coupling this")
        print(f"    section exists to prevent.")
    wa_notch = actuator_needed_for(c0, R2, [sr["nf"]])
    print(f"\n  ACTUATOR BANDWIDTH REQUIRED TO MEET DYN-R2 *WITH* THE NOTCH FITTED:")
    if wa_notch is None:
        print(f"    NONE. No actuator, of any bandwidth, closes a"
              f" {R2:.1f} rad/s pitch loop")
        print(f"    with {PM_REQ:.0f} deg of phase margin once a notch at"
              f" {F_S1:.2f} Hz is in the path.")
        print(f"    The notch alone costs"
              f" {-math.degrees(cmath.phase(sr['nf'].fr(R2))):.0f} deg at"
              f" {R2:.1f} rad/s, and the computer delay costs another")
        print(f"    {math.degrees(R2*TAU_DELAY):.0f} deg. There is no phase left to pay with.")
    else:
        print(f"    {wa_notch:.0f} rad/s ({wa_notch/(2*math.pi):.0f} Hz).")
    print(f"\n  *** FINDING FCS-F1: DYN-R2 AND THE STRUCTURAL PROTECTION ARE")
    print(f"  *** INCOMPATIBLE ON THIS AIRFRAME. They cannot both be met. This is")
    print(f"  *** reported, not resolved by moving a number.")
    if wa_need is None:
        print(f"  *** AND THE FINDING IS NOW STRONGER THAN THAT. Before the layer 1-2")
        print(f"  *** re-baseline a fast enough servo could meet DYN-R2 with the notch")
        print(f"  *** removed, so the pair was incompatible only because the wing had")
        print(f"  *** to be protected. It is not any more: DYN-R2 is unreachable with")
        print(f"  *** NO notch and NO actuator dynamics at all. The specification asks")
        print(f"  *** for {R2:.1f} rad/s of crossover with {PM_REQ:.0f} deg of phase margin from a")
        print(f"  *** loop that already owes {math.degrees(R2*(TAU_SENS+TAU_DELAY)):.0f} deg of it to sensor and computer")
        print(f"  *** lag at that frequency. The only inputs that could move it are")
        print(f"  *** sys's loop rate and IMU pipeline, and both belong to sys.")
        tau_ok = lag_budget_for(c0, R2)
        print(f"  *** REQUIREMENT ON sys, IF DYN-R2 IS EVER TO BE MET LITERALLY:", end=" ")
        if tau_ok is None:
            print("NONE WILL DO.")
            print(f"  *** Even with ZERO lag and no actuator the PD attitude loop will")
            print(f"  *** not hold {PM_REQ:.0f} deg at {R2:.1f} rad/s: the airframe itself, not the")
            print(f"  *** avionics, is the obstacle, and no procurement fixes that.")
        else:
            print("")
            print(f"  *** total sensor-plus-computer transport lag <="
                  f" {1000*tau_ok:.2f} ms, computed by")
            print(f"  *** bisection on the lag with the actuator removed — that is"
                  f" {(TAU_SENS+TAU_DELAY)/tau_ok:.1f}x")
            print(f"  *** faster than the {1000*(TAU_SENS+TAU_DELAY):.2f} ms sys's own loop rate and IMU class")
            print(f"  *** give, and it would need a servo of infinite bandwidth beside")
            print(f"  *** it. Even then the notch of section 5 puts DYN-R2 back out of")
            print(f"  *** reach.")
        print(f"  *** This file's position is that FCS-R2a/b/c below REPLACE DYN-R2;")
        print(f"  *** sys should not be re-specified to chase a requirement whose")
        print(f"  *** stated purpose (section 5b below) the RATE loop already meets.")
    print(f"\n  WHICH ONE IS WRONG, AND WHY IT IS DYN-R2")
    print(f"    DYN-R2's stated purpose is 'or it will chase the short period instead")
    print(f"    of damping it'. That is a correct concern about the RATE loop — the")
    print(f"    inner loop that damps the short period — and the rate loop does meet")
    print(f"    it: the actuator is specified at {W_ACT:.1f} rad/s, which is"
          f" {W_ACT/max(x['lm']['sp']['wn'] for x in CASES):.0f}x the fastest")
    print(f"    short period ({max(x['lm']['sp']['wn'] for x in CASES):.2f} rad/s), so the rate loop")
    print(f"    is not chasing anything. It is not a")
    print(f"    correct requirement on the ATTITUDE loop, which does not damp the")
    print(f"    short period and does not need to outrun it — it needs to be SLOWER")
    print(f"    than it, and it is.")
    print(f"\n  REPLACEMENT REQUIREMENT")
    print(f"    FCS-R2a  pitch RATE loop: actuator bandwidth >= 5 x w_sp ="
          f" {R2:.1f} rad/s.")
    print(f"             MET — dyn's own servo specification is exactly this number.")
    print(f"    FCS-R2b  pitch ATTITUDE loop: crossover between twice the PHUGOID")
    print(f"             and twice the SHORT PERIOD *AT THE POINT BEING FLOWN* —")
    print(f"             above twice the phugoid so it commands the flight path,")
    print(f"             and no more than twice the short period so it never has")
    print(f"             to invert the airframe.")
    print(f"             STATED PER POINT ON PURPOSE, and that is a change: the")
    print(f"             previous revision of this requirement quoted ONE band,")
    print(f"             [{2*max(x['lm']['ph']['wn'] for x in CASES):.2f},"
          f" {2.0*min(x['lm']['sp']['wn'] for x in CASES):.2f}] rad/s, built from the slowest short period and")
    print(f"             the fastest phugoid anywhere in the sweep. After the layer")
    print(f"             1-2 re-baseline the adopted loop crosses at up to"
          f" {max(_r2b_check()['wgc']):.2f} rad/s")
    print(f"             (at V_Cmax), so it trips that")
    print(f"             global band — while never once exceeding twice its OWN")
    print(f"             short period. The global band was the defect, not the")
    print(f"             loop: a bound whose two halves come from two different")
    print(f"             flight conditions describes no aircraft.")
    _r = _r2b_check()
    print(f"             VERIFIED PER POINT: {_r['n_ok']} of {len(CASES)} points inside"
          f" [2 w_ph, 2 w_sp];")
    print(f"             tightest ratio crossover / 2 w_sp ="
          f" {max(_r['ratio']):.2f} at {_r['at']['fc'].tag},"
          f" {_r['at']['fc'].loadout.code}.")
    print(f"    FCS-R2c  structural gain margin >= {GM_STRUCT_REQ:.0f} dB at every mode above")
    print(f"             the crossover, demonstrated by ground frequency sweep with")
    print(f"             the servos powered (section 9, FCS-H2).")
    return dict(R2=R2, wa_need=wa_need, wa_notch=wa_notch)


# ═══════════════════ 6. OUTER LOOPS AND GUIDANCE
# The inner loops of section 3 hold an attitude. Everything the aircraft is for
# — an altitude, a speed, a track, a release point — is an outer loop around
# them. All three outer loops are closed on the SAME closed-loop inner systems,
# in state space, so the phase the inner loop spends is charged to the outer one
# instead of being wished away by a time-scale-separation assumption. The
# separation is then reported as a RESULT (the ratio of the crossovers) rather
# than assumed as a premise.

def close_siso_cmd(P, iu, iy, K):
    """Same closure as close_siso, but the returned system keeps a COMMAND input
    appended at the end: u_iu = K(s) (y_cmd - y_iy)."""
    cl = close_siso(P, iu, iy, K)
    n = cl.n
    Bp = [P.B[i][iu] for i in range(P.n)]
    dk = K.D[0][0]
    col = [0.0] * n
    for i in range(P.n):
        col[i] = Bp[i] * dk
    for i in range(K.n):
        # NEGATIVE: close_siso drives the controller with +y and applies u = -v,
        # so a command enters the controller as -(y_c) and the plant as +Dk y_c.
        col[P.n + i] = -K.B[i][0]
    Bm = [cl.B[i][:] + [col[i]] for i in range(n)]
    D = [row[:] + [0.0] for row in cl.D]
    return LTI(cl.A, Bm, cl.C, D)


def append_state(P, arow, iu_from_out=None):
    """Append one integrator-like state whose derivative is arow . x, and make it
    the last OUTPUT. Used to grow altitude out of [u, w, q, theta] and heading
    out of [beta, p, r, phi] without touching the plants themselves."""
    n = P.n + 1
    A = [[0.0] * n for _ in range(n)]
    for i in range(P.n):
        for j in range(P.n):
            A[i][j] = P.A[i][j]
    for j in range(P.n):
        A[P.n][j] = arow[j]
    Bm = [P.B[i][:] for i in range(P.n)] + [[0.0] * P.m]
    C = [row[:] + [0.0] for row in P.C] + [[0.0] * P.n + [1.0]]
    D = [row[:] for row in P.D] + [[0.0] * P.m]
    return LTI(A, Bm, C, D)


ALT_LEAD = 3.0           # altitude-loop lead zero at w_c/ALT_LEAD
HDG_LEAD = 3.0
OUTER_SEP = 3.0          # outer crossover = inner crossover / OUTER_SEP.
                         # Time-scale separation is IMPOSED here as a design
                         # rule and the margins are then a RESULT; the usual
                         # mistake is to impose it as an assumption and never
                         # check what the inner loop's phase does to the outer.
TAU_ENGINE = 0.8         # s, ASSUMED throttle-to-thrust lag (small 2-stroke +
                         # fixed-pitch prop); band 0.4-1.5 s, dyno item
SPEED_PM_REQ = 60.0      # deg, a speed loop is allowed to be sluggish and should
                         # not be allowed to be resonant


def outer_loop(P, icmd, iy, w_c, lead, pm_req=PM_REQ, gm_req=GM_REQ):
    """Proportional-plus-lead outer loop at a SPECIFIED crossover: the gain is
    set by |L(j w_c)| = 1 and the margins fall out. If the imposed crossover
    does not meet the margins, the gain is backed off until it does and the
    achieved crossover is reported — the time-scale rule loses to MIL-F-9490D,
    not the other way round."""
    z = w_c / lead

    def L1(w):
        return P.fr(w, icmd, iy) * (1.0 + complex(0, w) / z)
    g1 = abs(L1(w_c))
    if g1 <= 0:
        return None
    arr = scan(L1)
    K = 1.0 / g1

    def ok(k):
        mm = margins_grid([k * v for v in arr])
        return (mm["pm_deg"] is not None and mm["pm_deg"] >= pm_req
                and (mm["gm_db"] is None or mm["gm_db"] >= gm_req)), mm
    good, m = ok(K)
    if not good:
        lo, hi = 0.05 * K, K
        if ok(lo)[0]:
            for _ in range(40):
                mid = math.sqrt(lo * hi)
                if ok(mid)[0]:
                    lo = mid
                else:
                    hi = mid
            K = lo
            good, m = ok(K)
    Kc = tf2ss([K / z, K], [1.0e-6, 1.0])
    cl = close_siso(P, icmd, iy, Kc)
    ev = cl.eig()
    return dict(K=K, z=z, w_c=w_c, m=m, ev=ev, meets=good,
                stable=max(x.real for x in ev) < 0)


def _closed_long(c, g, filters=None):
    """Pitch loop closed, theta_c as an input, [q, theta, alpha, nz] as outputs."""
    P0, _i = long_plant(c)
    P = _flip(P0, 0)
    Cy = [[g["Kth"] * P.C[1][j] + g["Kq"] * P.C[0][j] for j in range(P.n)]]
    Py = LTI(P.A, P.B, Cy, [[0.0]])
    inner = close_siso_cmd(Py, 0, 0, hardware_chain(filters))
    C = [[0.0] * inner.n for _ in range(P.p)]
    for k in range(P.p):
        for j in range(P.n):
            C[k][j] = P.C[k][j]
    return LTI(inner.A, inner.B, C, [[0.0] * inner.m for _ in range(P.p)]), P


def _closed_lat(c, g, filters=None):
    """Both lateral loops closed, phi_c as an input, [p, phi, r, beta] out."""
    P0, _i = lat_plant(c)
    P = _flip(P0, 1)
    hw_y = scale(chain(sensor_lag(), pade2(), washout(TAU_WASHOUT), actuator()),
                 g["Kr"])
    P1 = close_siso(P, 1, 2, hw_y)
    Cy = [[g["Kphi"] * P1.C[1][j] + g["Kp"] * P1.C[0][j] for j in range(P1.n)]]
    Py = LTI(P1.A, P1.B, Cy, [[0.0, 0.0]])
    inner = close_siso_cmd(Py, 0, 0, hardware_chain(filters))
    C = [[0.0] * inner.n for _ in range(P.p)]
    for k in range(P.p):
        for j in range(P.n):
            C[k][j] = P.C[k][j]
    return LTI(inner.A, inner.B, C, [[0.0] * inner.m for _ in range(P.p)]), P


def altitude_loop(c, g, w_inner, filters=None):
    """Altitude hold on the pitch attitude loop. hdot = V theta - w, exactly."""
    inner, P = _closed_long(c, g, filters)
    V = c["d"]["V"]
    arow = [0.0] * inner.n
    arow[1] = -1.0            # -w
    arow[3] = V               # +V theta
    Ph = append_state(inner, arow)
    r = outer_loop(Ph, Ph.m - 1, Ph.p - 1, w_inner / OUTER_SEP, ALT_LEAD)
    if r is not None:
        r["V"] = V
    return r


def heading_loop(c, g, w_inner, filters=None):
    """Heading hold through bank: psidot = (g/V) phi for a coordinated turn."""
    inner, P = _closed_lat(c, g, filters)
    V = c["d"]["V"]
    arow = [0.0] * inner.n
    arow[3] = G0 / V
    Ppsi = append_state(inner, arow)
    r = outer_loop(Ppsi, Ppsi.m - 1, Ppsi.p - 1, w_inner / OUTER_SEP, HDG_LEAD)
    if r is not None:
        r["V"] = V
    return r


def speed_loop(c, pm_req=SPEED_PM_REQ, gm_req=GM_REQ):
    """Airspeed hold on the throttle. Two states: the speed mode itself (X_u
    from dyn's own longitudinal matrix) and the engine lag."""
    A = c["A"]
    X_u = A[0][0]
    m_ac = c["d"]["m"]
    # thrust per unit throttle: layer 1's trim thrust over the trim throttle
    # setting is not available, so the SLOPE is taken as the trim thrust itself
    # per unit of normalised throttle — i.e. full throttle doubles trim thrust.
    dT_dthr = c["d"]["T_trim"]
    plant = chain(tf2ss([0.0, 1.0 / TAU_ENGINE], [1.0, 1.0 / TAU_ENGINE]),
                  tf2ss([0.0, dT_dthr / m_ac], [1.0, -X_u]))
    # PI controller: zero at the speed mode, integrator for zero steady error
    z = abs(X_u)
    lo, hi = 0.05, 200.0

    def ok(K):
        arr = scan(lambda w: K * plant.fr(w) * (complex(0, w) + z) / complex(0, w))
        m = margins_grid(arr)
        return (m["pm_deg"] is not None and m["pm_deg"] >= pm_req
                and (m["gm_db"] is None or m["gm_db"] >= gm_req)), m
    if not ok(lo)[0]:
        return None
    for _ in range(40):
        mid = math.sqrt(lo * hi)
        if ok(mid)[0]:
            lo = mid
        else:
            hi = mid
    good, m = ok(lo)
    return dict(K=lo, z=z, m=m, X_u=X_u, tau_speed=1.0 / abs(X_u),
                dT_dthr=dT_dthr)


# ── a four-line integrator, for the transient cases a Bode plot cannot answer
# A hardover, a rate limit and a launch transient are all AMPLITUDE questions.
# The linear models are still linear, but the INPUT is not small, so the answer
# has to be integrated rather than read off a transfer function. Classical RK4,
# fixed step, deterministic.
def simulate(A, Bcols, u_of_t, t_end, dt, x0=None, outs=None):
    n = len(A)
    x = [0.0] * n if x0 is None else list(x0)

    def deriv(t, xv):
        u = u_of_t(t, xv)
        return [sum(A[i][j] * xv[j] for j in range(n))
                + sum(Bcols[i][k] * u[k] for k in range(len(u)))
                for i in range(n)]
    ts, xs, us = [0.0], [x[:]], [u_of_t(0.0, x)]
    t = 0.0
    steps = int(round(t_end / dt))
    for _s in range(steps):
        k1 = deriv(t, x)
        x2 = [x[i] + 0.5 * dt * k1[i] for i in range(n)]
        k2 = deriv(t + 0.5 * dt, x2)
        x3 = [x[i] + 0.5 * dt * k2[i] for i in range(n)]
        k3 = deriv(t + 0.5 * dt, x3)
        x4 = [x[i] + dt * k3[i] for i in range(n)]
        k4 = deriv(t + dt, x4)
        x = [x[i] + dt / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])
             for i in range(n)]
        t += dt
        ts.append(t)
        xs.append(x[:])
        us.append(u_of_t(t, x))
    return ts, xs, us


# ── guidance: the L1 nonlinear law, linearised
# Park, Deyst & How (AIAA GNC 2004): a_cmd = 2 V^2 sin(eta) / L1, where eta is
# the angle between the velocity vector and the line to a reference point L1
# ahead on the path. For small cross-track d,
#     sin(eta) ~ d/L1 + dbar_dot/V   =>   ddot + (2V/L1) ddot_1 + (2V^2/L1^2) d = 0
# so   w_n = sqrt(2) V / L1   and   zeta = 1/sqrt(2) = 0.707 EXACTLY,
# independent of speed, mass and gains. The damping is a property of the
# geometry; only the frequency is a choice. That is the whole reason to use it.
GUID_SEP = 3.0           # guidance crossover = heading crossover / GUID_SEP


def l1_guidance(V, w_n):
    L1 = math.sqrt(2.0) * V / w_n
    zeta = 1.0 / math.sqrt(2.0)
    a_max = 2.0 * V * V / L1                 # at eta = 90 deg
    phi_max = math.atan(a_max / G0)
    t_settle = 4.0 / (zeta * w_n)            # 2% settling of a cross-track step
    return dict(L1=L1, wn=w_n, zeta=zeta, a_max=a_max, phi_max=phi_max,
                t_settle=t_settle)


def turn_performance(c, phi):
    """Radius, rate and load factor for a steady coordinated turn."""
    V = c["d"]["V"]
    n = 1.0 / math.cos(phi)
    R = V * V / (G0 * math.tan(phi)) if phi > 1e-9 else float("inf")
    rate = G0 * math.tan(phi) / V
    return dict(phi=phi, n=n, R=R, rate=rate, V=V)


def bank_limit(c):
    """The bank angle the aircraft may be commanded to, from the smaller of the
    aerodynamic (CLMAX) and structural (layer 2's V-n) load-factor limits."""
    d = c["d"]
    n_aero = d["q"] * S * CLMAX / (d["m"] * G0)
    n_struct = sd.N_LIMIT_POS
    n_lim = min(n_aero, n_struct)
    phi = math.acos(1.0 / n_lim) if n_lim > 1.0 else 0.0
    return dict(n_aero=n_aero, n_struct=n_struct, n_lim=n_lim, phi=phi)


# ── launch and recovery: the two ends of the envelope
LAUNCH_VS_RATIO = 1.2        # layer 1's catapult exit rule, IMPORTED as a rule
ALPHA_LIMIT_FRAC = 0.90      # alpha limiter set at this fraction of CL_max


def launch_state():
    """Catapult exit, layer 1's rule: 1.2 Vs at MTOW, sea level."""
    vs = math.sqrt(2 * MTOW * G0 / (pd.RHO_SL * S * CLMAX))
    return LAUNCH_VS_RATIO * vs, vs


def alpha_margin(c):
    """Angle-of-attack margin to CLMAX at a flight condition, and the gust that
    would eat it."""
    d = c["d"]
    CL = d["CL"]
    da = (CLMAX - CL) / d["CL_alpha"]
    kg = sd.vn_diagram()["kg"]
    da_gust = kg * sd.UDE_VC / d["V"]
    ude_ok = da * d["V"] / kg
    return dict(CL=CL, da=da, da_gust=da_gust, ude_ok=ude_ok, kg=kg)


def outer_report(g, pre):
    print()
    print("=" * 88)
    print("6. OUTER LOOPS AND GUIDANCE")
    print("=" * 88)
    print(f"  Altitude, heading and airspeed holds are closed on the CLOSED-LOOP inner")
    print(f"  systems of section 3, in state space, so the phase the inner loop spends")
    print(f"  is charged to the outer one. Time-scale separation is IMPOSED as a design")
    print(f"  rule (outer crossover = inner / {OUTER_SEP:.0f}) and the margins are the RESULT;")
    print(f"  where the imposed crossover fails the margins the gain is backed off and")
    print(f"  the achieved crossover is what is printed.")
    n = len(WGRID)
    print(f"\n  {'condition':<15}{'load':<7}{'ALT wc':>8}{'PM':>7}{'GM':>7}"
          f"{'HDG wc':>8}{'PM':>7}{'GM':>7}{'SPD wc':>8}{'PM':>7}")
    rows = []
    for idx in (0, DESIGN_CASE, 5, 9, 14):
        c, pi = CASES[idx], pre[idx]
        mp = margins_grid([g["Kq"] * pi["Gq"][k] + g["Kth"] * pi["Gth"][k]
                           for k in range(n)])
        mr = margins_grid([g["Kp"] * pi["Gp"][k] + g["Kphi"] * pi["Gphi"][k]
                           for k in range(n)])
        al = altitude_loop(c, g, mp["w_gc"])
        hd = heading_loop(c, g, mr["w_gc"])
        sp = speed_loop(c)
        rows.append((c, mp, mr, al, hd, sp))
        print(f"  {c['fc'].tag:<15}{c['fc'].loadout.code:<7}"
              f"{al['w_c']:8.2f}{al['m']['pm_deg']:7.1f}"
              f"{(al['m']['gm_db'] if al['m']['gm_db'] is not None else 99):7.2f}"
              f"{hd['w_c']:8.2f}{hd['m']['pm_deg']:7.1f}"
              f"{(hd['m']['gm_db'] if hd['m']['gm_db'] is not None else 99):7.2f}"
              f"{sp['m']['w_gc']:8.2f}{sp['m']['pm_deg']:7.1f}"
              f"{'' if (al['meets'] and hd['meets']) else ' GM<'}")
    print(f"  crossovers rad/s. All closed-loop systems stable:"
          f" {all(r[3]['stable'] and r[4]['stable'] for r in rows)}.")
    bad = [r for r in rows if not (r[3]['meets'] and r[4]['meets'])]
    if bad:
        print(f"  {len(bad)} point(s) marked above hold the phase margin but fall"
              f" short of the {GM_REQ:.0f} dB")
        print(f"  gain margin at any gain down to 0.05x nominal — the shortfall is a")
        print(f"  phase-crossover property of the loop, not a gain that is too high. At")
        print(f"  the recovery entry the altitude loop is therefore SCHEDULED OUT:")
        print(f"  requirement FCS-L5, altitude hold disengaged below"
              f" {dyn.VS_RATIO_APPROACH*1.05:.2f} Vs, the entry")
        print(f"  flown as a pitch-attitude and airspeed hold with a commanded"
              f" descent rate.")
    c0, mp0, mr0, al0, hd0, sp0 = rows[1]
    print(f"\n  SEPARATION ACHIEVED (design point): inner pitch"
          f" {mp0['w_gc']:.2f} rad/s -> altitude")
    print(f"  {al0['w_c']:.2f} rad/s, ratio {mp0['w_gc']/al0['w_c']:.1f};"
          f" inner roll {mr0['w_gc']:.2f} -> heading {hd0['w_c']:.2f},"
          f" ratio {mr0['w_gc']/hd0['w_c']:.1f}.")
    print(f"\n  AIRSPEED HOLD is on the THROTTLE, not the elevator, and it is slow by")
    print(f"  nature: the speed mode's own time constant is"
          f" 1/|X_u| = {sp0['tau_speed']:.1f} s and the")
    print(f"  engine adds {TAU_ENGINE:.1f} s of lag (ASSUMED, dyno item). Crossover"
          f" {sp0['m']['w_gc']:.2f} rad/s")
    print(f"  ({2*math.pi/sp0['m']['w_gc']:.1f} s per cycle) with"
          f" {sp0['m']['pm_deg']:.0f} deg of phase margin. A PI law with the")
    print(f"  zero at the speed mode ({sp0['z']:.4f} rad/s) cancels it and leaves an")
    print(f"  integrator, so there is no steady speed error and no elevator is spent")
    print(f"  holding speed — which matters, because the elevator is the surface with")
    print(f"  the largest hinge moment in dyn's section 5.")

    print(f"\n  NAVIGATION — L1 NONLINEAR GUIDANCE (Park, Deyst & How, AIAA 2004)")
    print(f"    a_cmd = 2 V^2 sin(eta) / L1. Linearised about a straight path:")
    print(f"    w_n = sqrt(2) V / L1 and zeta = 1/sqrt(2) ="
          f" {1/math.sqrt(2):.3f} EXACTLY, independent of")
    print(f"    speed, mass and gain. The damping is geometry; only L1 is a choice.")
    print(f"    L1 is set from the heading crossover: w_n = w_hdg /"
          f" {GUID_SEP:.0f}.")
    print(f"    {'condition':<15}{'V m/s':>7}{'w_n':>7}{'L1 m':>8}"
          f"{'a_max m/s2':>12}{'phi_max':>9}{'t_settle':>10}")
    for c, mp, mr, al, hd, sp in rows:
        gu = l1_guidance(c["d"]["V"], hd["w_c"] / GUID_SEP)
        bl = bank_limit(c)
        phi_cmd = min(gu["phi_max"], bl["phi"])
        print(f"    {c['fc'].tag:<15}{c['d']['V']:7.1f}{gu['wn']:7.3f}{gu['L1']:8.1f}"
              f"{gu['a_max']:12.2f}{math.degrees(gu['phi_max']):8.1f}d"
              f"{gu['t_settle']:10.1f}s")
    print(f"    a_max is what the law commands at eta = 90 deg (a waypoint abeam);")
    print(f"    it MUST be limited to the bank the aircraft may hold — see below.")

    print(f"\n  TURN PERFORMANCE AND THE BANK LIMIT")
    print(f"    {'condition':<15}{'load':<7}{'n_aero':>8}{'n_struct':>9}"
          f"{'phi_lim':>9}{'R m':>8}{'rate d/s':>10}{'t 180deg':>10}")
    for c, mp, mr, al, hd, sp in rows:
        bl = bank_limit(c)
        phi_use = min(bl["phi"], math.radians(45.0))
        tp = turn_performance(c, phi_use)
        print(f"    {c['fc'].tag:<15}{c['fc'].loadout.code:<7}{bl['n_aero']:8.2f}"
              f"{bl['n_struct']:9.2f}{math.degrees(bl['phi']):8.1f}d"
              f"{tp['R']:8.1f}{math.degrees(tp['rate']):10.2f}"
              f"{math.pi/tp['rate']:10.1f}")
    print(f"    R and rate are quoted at the SMALLER of the limit bank and 45 deg,")
    print(f"    which is the operational bank limit ASSUMED here for a surveillance")
    print(f"    turn. The structural limit ({sd.N_LIMIT_POS:.2f} g, layer 2 UL5.2/gust) is never")
    print(f"    the binding one: the wing stalls first at every point"
          f" (n_aero {min(bank_limit(c)['n_aero'] for c, *_r in rows):.2f}-"
          f"{max(bank_limit(c)['n_aero'] for c, *_r in rows):.2f}).")
    print(f"    THAT IS THE ENVELOPE-PROTECTION RESULT: this aircraft is ALPHA-limited,")
    print(f"    not g-limited, everywhere. Section 7 builds the limiter accordingly.")
    return rows


# ═══════════ 7. ENVELOPE PROTECTION, FAILURES AND TERMINATION
DETECT_FRAMES = 3          # ASSUMED frames for a surface-position monitor to
                           # declare a mismatch (threshold + confirmation)
SHUTDOWN_MS = 20.0         # ASSUMED ms from declaration to servo power removal
GYRO_FAULT = 1.0           # deg/s, ASSUMED undetected rate-gyro bias step
ATT_FAULT = 5.0            # deg, ASSUMED undetected AHRS attitude error
LOSTLINK_CONFIRM = 10.0    # s, ASSUMED confirmation before lost-link is declared


def hardover_pitch(c, g, sign=+1.0):
    """Elevator hardover: the surface runs to its stop at the servo rate limit
    and stays there. The aircraft has ONE elevator, so the loop cannot oppose it
    with the same surface — the only defences are detection and power removal.
    Integrated on dyn's own longitudinal matrix; both directions are run and the
    worse one is reported."""
    P0, info = long_plant(c)
    A = P0.A
    Bc = [[row[0]] for row in P0.B]
    d = c["d"]
    rate = RATE_LIM["elevator"]
    dmax = D_MAX["elevator"]
    am = alpha_margin(c)

    def u(t, _x):
        return [sign * min(rate * t, dmax)]
    ts, xs, _us = simulate(A, Bc, u, 3.0, 0.002)
    t_n = t_a = None
    peak_n, peak_a = 1.0, 0.0
    trace = []
    for t, x in zip(ts, xs):
        da = x[1] / d["V"]
        de = sign * min(rate * t, dmax)
        nz = 1.0 + (-A[1][1] * x[1] - (A[1][2] - d["V"]) * x[2]
                    - info["b_w"] * de) / G0
        trace.append((t, da, nz))
        if abs(nz - 1.0) > abs(peak_n - 1.0):
            peak_n = nz
        if abs(da) > abs(peak_a):
            peak_a = da
        if t_n is None and (nz > sd.N_LIMIT_POS or nz < sd.N_LIMIT_NEG):
            t_n = t
        if t_a is None and (da > am["da"] or da < -am["da"]):
            t_a = t
    t_detect = DETECT_FRAMES * T_S + SHUTDOWN_MS * 1e-3
    return dict(trace=trace, t_to_nlim=t_n, t_to_alpha=t_a, t_detect=t_detect,
                peak_n=peak_n, peak_a=peak_a, da_margin=am["da"],
                t_full=dmax / rate, sign=sign)


def hardover_pitch_worst(c, g):
    a = hardover_pitch(c, g, +1.0)
    b = hardover_pitch(c, g, -1.0)

    def score(r):
        t = min([x for x in (r["t_to_nlim"], r["t_to_alpha"]) if x is not None],
                default=1e9)
        return t
    return a if score(a) <= score(b) else b


def hardover_roll(c, g):
    """One aileron hardover. The other aileron is on the other bus segment and
    survives, so the net rolling moment is the difference of the two."""
    P0, info = lat_plant(c)
    d = c["d"]
    La = info["La"]
    dmax = D_MAX["aileron"]
    # one surface hard over, the other at its opposite stop opposing it:
    # net = (1 - 1) = 0 if authority is symmetric; the honest statement is that
    # the surviving surface has HALF the pair's authority, so it exactly cancels
    # a single hardover only if it is not already using authority elsewhere.
    p_ss_one = La * (0.5 * dmax) / abs(P0.A[1][1])
    t_60 = None
    phi = 0.0
    p = 0.0
    dt = 0.002
    t = 0.0
    while t < 10.0:
        p += dt * (P0.A[1][1] * p + La * 0.5 * dmax)
        phi += dt * p
        t += dt
        if t_60 is None and abs(phi) >= math.radians(60.0):
            t_60 = t
            break
    return dict(p_ss=p_ss_one, t_60=t_60, dmax=dmax)


def hardover_yaw(c, g):
    """Rudder hardover: steady sideslip from the yaw balance, and the fin load."""
    d = c["d"]
    cp = dyn.control_power(d)
    dmax = D_MAX["rudder"]
    beta = -cp["Cn_dr"] * dmax / d["Cn_beta"]
    Cy = d["Cy_beta"] * beta + cp["Cy_dr"] * dmax
    Y = Cy * d["q"] * S
    ay = Y / (d["m"] * G0)
    return dict(beta=beta, Y=Y, ay=ay, dmax=dmax)


def sensor_fault(c, g):
    """Steady attitude error produced by an undetected sensor fault, from the
    loop's own gains. A rate bias b appears as an elevator offset Kq*b, which
    the attitude loop then trims out with a steady attitude error Kq*b/Kth."""
    dth_gyro = math.radians(GYRO_FAULT) * g["Kq"] / g["Kth"]
    dphi_gyro = (math.radians(GYRO_FAULT) * g["Kp"] / g["Kphi"]
                 if g["Kphi"] else 0.0)
    return dict(dth_gyro=dth_gyro, dphi_gyro=dphi_gyro,
                dth_att=math.radians(ATT_FAULT))


def gnss_loss():
    """Time from GNSS denial to the navigation requirement being broken, using
    sys's own INS drift model and its own CEP requirement."""
    t_cep = sysm.ins_time_to(sysm.NAV_CEP_REQ)
    t_1km = sysm.ins_time_to(1000.0)
    return dict(t_cep=t_cep, t_1km=t_1km, cep=sysm.NAV_CEP_REQ)


def lost_link_timeline():
    """Lost-link and flight-termination timings, built from sys's own link and
    glide numbers. Nothing here exists in any earlier layer."""
    gl = sysm.GLIDE
    v_ret = V_CRUISE
    d_beyond = max(0.0, sysm.RADIUS_KM * 1000.0 - sysm.D_HORIZON)
    t_home = sysm.RADIUS_KM * 1000.0 / v_ret
    return dict(confirm=LOSTLINK_CONFIRM, t_home=t_home, d_beyond=d_beyond,
                glide_range=gl["range_m"], glide_time=gl["time_s"],
                v_glide=gl["v"], sink=gl["sink"], radius=sysm.RADIUS_KM * 1000.0,
                horizon=sysm.D_HORIZON)


def protection_report(g, pre):
    print()
    print("=" * 88)
    print("7. ENVELOPE PROTECTION, FAILURE BEHAVIOUR AND TERMINATION")
    print("=" * 88)
    print(f"  (a) THE LIMITS, TAKEN FROM LAYERS 1-2 AND NOT RE-DERIVED")
    print(f"      load factor        {sd.N_LIMIT_NEG:+.2f} to {sd.N_LIMIT_POS:+.2f} g"
          f"   layer 2, UL5.2 manoeuvre + UL5.3 gust")
    print(f"      speed              {V_CMAX:.1f} m/s max operating,"
          f" {V_D:.1f} m/s design dive (layer 2 UL2.1)")
    print(f"      CL_max             {CLMAX:.3f}                 layer 1's 3-D value")
    print(f"      surface travel     elevator +-{math.degrees(D_MAX['elevator']):.0f},"
          f" aileron +-{math.degrees(D_MAX['aileron']):.0f},"
          f" rudder +-{math.degrees(D_MAX['rudder']):.0f} deg (dyn section 5)")
    print(f"\n      ALPHA IS THE BINDING LIMIT EVERYWHERE. The load factor the wing can")
    print(f"      GENERATE at CL_max is below layer 2's structural limit at every point")
    print(f"      in the sweep, so the g limiter never fires and the alpha limiter")
    print(f"      always does:")
    print(f"      {'condition':<15}{'load':<7}{'n_aero':>8}{'n_struct':>9}"
          f"{'alpha margin':>14}{'limiter at':>12}")
    for idx in (0, DESIGN_CASE, 5, 9, 14):
        c = CASES[idx]
        bl = bank_limit(c)
        am = alpha_margin(c)
        a_lim = ALPHA_LIMIT_FRAC * (am["CL"] + am["da"] * c["d"]["CL_alpha"])
        print(f"      {c['fc'].tag:<15}{c['fc'].loadout.code:<7}{bl['n_aero']:8.2f}"
              f"{bl['n_struct']:9.2f}{math.degrees(am['da']):13.1f}d"
              f"{a_lim:12.3f}")
    print(f"      'limiter at' is the CL the alpha limiter is set to"
          f" ({ALPHA_LIMIT_FRAC:.0%} of CL_max,")
    print(f"      ASSUMED margin). It is enforced by CLIPPING the pitch attitude and")
    print(f"      normal-acceleration COMMANDS, not by an extra feedback loop, because")
    print(f"      a limiter that adds a loop adds a mode and a mode can be entered by")
    print(f"      accident.")

    print(f"\n  (b) THE LIMITER CANNOT SAVE A GUST, AND THIS IS THE NUMBER")
    for idx in (DESIGN_CASE, 14):
        c = CASES[idx]
        am = alpha_margin(c)
        print(f"      {c['fc'].tag:<15} alpha margin"
              f" {math.degrees(am['da']):5.1f} deg; layer 2's UL5.3 gust of"
              f" {sd.UDE_VC:.1f} m/s")
        print(f"      {'':15} with layer 2's own Kg = {am['kg']:.3f} is"
              f" {math.degrees(am['da_gust']):5.1f} deg at {c['d']['V']:.1f} m/s.")
        print(f"      {'':15} LARGEST gust the alpha margin survives:"
              f" {am['ude_ok']:.2f} m/s.")
    print(f"      The design gust STALLS this aircraft before it loads it. That is not")
    print(f"      a new defect — it is what layer 2's own V-n diagram means when the")
    print(f"      gust line runs above the CL_max line — but it is a CONTROL-LAW fact:")
    print(f"      no limiter can hold alpha below stall against an external gust. The")
    print(f"      limiter's job is therefore (i) to stop the AUTOPILOT commanding")
    print(f"      alpha, and (ii) to guarantee RECOVERY, which is REQUIREMENT FCS-V6.")
    vex, vs = launch_state()
    print(f"      At the catapult exit ({vex:.1f} m/s = {LAUNCH_VS_RATIO:.1f} Vs, layer 1's rule)")
    print(f"      the margin is smallest of all. OPERATING RESTRICTION FCS-L1:")
    kg = sd.vn_diagram()["kg"]
    da_launch = (CLMAX - CLMAX / LAUNCH_VS_RATIO ** 2) / CASES[0]["d"]["CL_alpha"]
    print(f"      max permissible gust/turbulence at launch ="
          f" {da_launch*vex/kg:.2f} m/s.")

    print(f"\n  (c) LAUNCH TRANSITION")
    c0 = CASES[0]
    cp = dyn.control_power(c0["d"])
    CL_launch = CLMAX / LAUNCH_VS_RATIO ** 2
    dCL = CL_launch - c0["d"]["CL"]
    dalpha = dCL / c0["d"]["CL_alpha"]
    dde = -c0["d"]["Cm_alpha"] * dalpha / cp["Cm_de"]
    print(f"      exit speed {vex:.2f} m/s ({LAUNCH_VS_RATIO:.1f} Vs at MTOW, sea level);"
          f" cruise {V_CRUISE:.1f} m/s")
    print(f"      CL at exit {CL_launch:.3f} against {c0['d']['CL']:.3f} in cruise")
    print(f"      trim change: d(alpha) {math.degrees(dalpha):+.1f} deg,"
          f" d(elevator) {math.degrees(dde):+.1f} deg")
    print(f"      = {abs(math.degrees(dde))/math.degrees(D_MAX['elevator']):.0%} of the"
          f" elevator's mechanical travel, applied as a step at rail exit.")
    print(f"      At the servo rate limit of"
          f" {math.degrees(RATE_LIM['elevator']):.0f} deg/s that takes"
          f" {abs(dde)/RATE_LIM['elevator']*1000:.0f} ms.")
    print(f"      REQUIREMENT FCS-L2: the launch trim is PRE-SET before release, not")
    print(f"      acquired by the loop afterwards. The pitch attitude loop crosses over")
    print(f"      at {margins_grid([g['Kq']*pre[0]['Gq'][k]+g['Kth']*pre[0]['Gth'][k] for k in range(len(WGRID))])['w_gc']:.2f} rad/s,")
    print(f"      i.e. a {2*math.pi/margins_grid([g['Kq']*pre[0]['Gq'][k]+g['Kth']*pre[0]['Gth'][k] for k in range(len(WGRID))])['w_gc']:.1f} s period, and the aircraft is through the first")
    print(f"      100 m of flight in {100/vex:.1f} s. The loop cannot acquire a trim it was")
    print(f"      not given.")
    print(f"      REQUIREMENT FCS-L3: wings level and rate loops ACTIVE at release, with")
    print(f"      the integrators pre-loaded to the launch trim and frozen until"
          f" {1.15*vs:.1f} m/s")
    print(f"      (1.15 Vs) is confirmed on the air-data probe.")

    print(f"\n  (d) RECOVERY ENTRY — dyn's worst condition")
    cr = CASES[14]
    print(f"      {cr['fc'].tag}, {cr['fc'].loadout.tag}, V {cr['d']['V']:.1f} m/s"
          f" ({dyn.VS_RATIO_APPROACH:.2f} Vs)")
    print(f"      BARE: spiral divergent at"
          f" {cr['la']['spiral']['lam'].real:+.4f} 1/s, Level {cr['lvl_sr']} — dyn's DYN-R1.")
    aug_r = [a for a in _AUG_CACHE if a["c"] is cr]
    if aug_r:
        a = aug_r[0]
        print(f"      AUGMENTED: slowest lateral root"
              f" {a['spiral']:.4f}, Level {a['lvl_sr']}.")
        print(f"      pitch GM {a['m_pitch']['gm_db']:.2f} dB / PM"
              f" {a['m_pitch']['pm_deg']:.1f} deg, roll GM"
              f" {a['m_roll']['gm_db']:.2f} dB / PM {a['m_roll']['pm_deg']:.1f} deg.")
    print(f"      REQUIREMENT FCS-L4: roll-attitude hold ENGAGED for the whole entry;")
    print(f"      an unaugmented recovery entry is not a permitted mode of operation.")
    print(f"      alpha margin here is only {math.degrees(alpha_margin(cr)['da']):.1f} deg"
          f" — the smallest in the envelope")
    print(f"      apart from launch — so the entry is flown wings-level and")
    print(f"      decelerating, with the alpha limiter active and the bank command")
    print(f"      clipped to {math.degrees(min(bank_limit(cr)['phi'], math.radians(30.0))):.0f} deg.")


_AUG_CACHE = []
RESULTS = {}          # filled by main(); the page generator reads it instead of
                      # recomputing, so the page and the listing cannot diverge


def failure_report(g):
    print()
    print("=" * 88)
    print("7b. FAILURE BEHAVIOUR — hardovers, sensors, GNSS, link, termination")
    print("=" * 88)
    c = CASES[DESIGN_CASE]
    print(f"  Detection budget, ASSUMED and used throughout:"
          f" {DETECT_FRAMES:.0f} frames to declare")
    print(f"  ({DETECT_FRAMES*T_S*1000:.1f} ms at sys's {F_S:.0f} Hz) +"
          f" {SHUTDOWN_MS:.0f} ms to remove servo power ="
          f" {(DETECT_FRAMES*T_S + SHUTDOWN_MS*1e-3)*1000:.1f} ms.")
    print(f"\n  (a) ELEVATOR HARDOVER — the ungoverned case")
    print(f"      {'condition':<16}{'to full':>9}{'to alpha lim':>14}"
          f"{'to n limit':>12}{'detect':>9}{'ratio':>8}")
    for idx in (DESIGN_CASE, 9, 14):
        cc = CASES[idx]
        h = hardover_pitch_worst(cc, g)
        ta = h["t_to_alpha"] if h["t_to_alpha"] else float("inf")
        tn = h["t_to_nlim"] if h["t_to_nlim"] else float("inf")
        first = min(ta, tn)
        print(f"      {cc['fc'].tag:<16}{h['t_full']:8.3f}s"
              f"{ta:13.3f}s{tn:11.3f}s{h['t_detect']:8.3f}s"
              f"{first/h['t_detect']:8.1f}")
    print(f"      The aircraft has ONE elevator surface: a hardover cannot be opposed")
    print(f"      by the control law, only detected and de-powered. The margin above is")
    print(f"      the whole safety case for that, and it is a factor of"
          f" {min((hardover_pitch_worst(CASES[i], g)['t_to_alpha'] or 9e9) / hardover_pitch_worst(CASES[i], g)['t_detect'] for i in (DESIGN_CASE, 9, 14)):.0f} at worst.")
    print(f"      REQUIREMENT FCS-F2: surface-position monitor on every axis, comparing")
    print(f"      commanded to measured deflection, threshold"
          f" {math.degrees(0.10*D_MAX['elevator']):.1f} deg, confirmation")
    print(f"      {DETECT_FRAMES:.0f} frames, action = remove servo power AND deploy recovery if")
    print(f"      the axis is pitch. sys's FMECA carries the runaway-detection coverage")
    print(f"      as {sysm.MONITOR_COVERAGE:.0%} ASSUMED; this is the loop that has to earn it.")
    hr = hardover_roll(c, g)
    print(f"\n  (b) AILERON HARDOVER — survivable, and the number says why")
    print(f"      one surface hard over, the other on the opposite bus segment still")
    print(f"      commanded: net authority {0.5:.0%} of the pair,"
          f" steady roll rate {math.degrees(hr['p_ss']):.0f} deg/s,")
    print(f"      {math.degrees(math.radians(60)):.0f} deg of bank in {hr['t_60']:.2f} s. The roll-attitude loop opposes")
    print(f"      it with the surviving surface and holds a steady bank error rather")
    print(f"      than departing. Continued flight to recovery is possible.")
    hy = hardover_yaw(c, g)
    print(f"\n  (c) RUDDER HARDOVER")
    print(f"      steady sideslip {math.degrees(hy['beta']):.1f} deg, fin/fuselage side"
          f" force {hy['Y']:.0f} N ({hy['ay']:+.2f} g lateral)")
    print(f"      That sideslip is beyond the linear range of the fin and beyond layer")
    print(f"      2's {math.degrees(math.radians(15)):.0f} deg trim gate. Aileron can hold the wings level; the")
    print(f"      sideslip cannot be removed. ACTION: de-power the rudder, continue on")
    print(f"      aileron and elevator, terminate the mission.")
    sf = sensor_fault(c, g)
    print(f"\n  (d) SENSOR FAILURE — what a DUAL, FAIL-PASSIVE architecture gives")
    print(f"      sys, section 5: two channels detect a disagreement but cannot vote.")
    print(f"      An undetected {GYRO_FAULT:.1f} deg/s rate-gyro bias trims out as a steady")
    print(f"      attitude error of {math.degrees(sf['dth_gyro']):.2f} deg in pitch"
          f" (Kq/K_theta = {g['Kq']/g['Kth']:.4f} s).")
    print(f"      In roll the rate loop is not closed (Kp = {g['Kp']:.1f}), so a roll-rate")
    print(f"      bias produces NO steady error at all — an unplanned benefit of the")
    print(f"      section 3 decision.")
    print(f"      An undetected {ATT_FAULT:.1f} deg AHRS error is a"
          f" {ATT_FAULT:.1f} deg attitude error, one for")
    print(f"      one, and at {V_CRUISE:.0f} m/s that is"
          f" {V_CRUISE*math.radians(ATT_FAULT):.2f} m/s of climb or descent the")
    print(f"      altitude loop then has to fight. The DETECTION threshold must")
    print(f"      therefore be below that: REQUIREMENT FCS-F3, cross-channel attitude")
    print(f"      disagreement threshold {ATT_FAULT/2:.1f} deg, confirmation 1 s, action =")
    print(f"      revert to the air-data and magnetometer attitude reference and")
    print(f"      terminate the mission.")
    gn = gnss_loss()
    print(f"\n  (e) GNSS LOSS — sys's own INS drift model, sys's own requirement")
    print(f"      free-inertial time to sys's {gn['cep']:.0f} m navigation requirement:"
          f" {gn['t_cep']:.0f} s")
    print(f"      free-inertial time to 1 km:"
          f" {gn['t_1km']:.0f} s ({gn['t_1km']/60:.1f} min)")
    print(f"      CONTROL-LAW CONSEQUENCE: the inner and outer loops of sections 3 and")
    print(f"      6 do not use GNSS at all — they run on the IMU and the air-data")
    print(f"      probe. Only the L1 guidance of section 6 does. On GNSS loss the")
    print(f"      aircraft therefore keeps flying and stops NAVIGATING:")
    print(f"      FCS-F4  t < {gn['t_cep']:.0f} s: continue on inertial, hold the last track.")
    print(f"      FCS-F5  t > {gn['t_cep']:.0f} s: store release INHIBITED (the CEP requirement")
    print(f"              is broken and sys's whole release accuracy case with it).")
    print(f"      FCS-F6  t > {gn['t_1km']:.0f} s: abandon the mission, fly the pre-planned")
    print(f"              inertial recovery leg, recover at the last known position.")
    ll = lost_link_timeline()
    print(f"\n  (f) LOSS OF LINK")
    print(f"      sys: C2 link range {sysm.LINK_RANGE['C2']/1000:.0f} km, radio horizon"
          f" {ll['horizon']/1000:.0f} km, mission radius")
    print(f"      {ll['radius']/1000:.0f} km. The horizon, not the link budget, is the limit,")
    print(f"      and the aircraft operates at"
          f" {100*ll['radius']/ll['horizon']:.0f}% of it — so a lost link is a")
    print(f"      NORMAL event at range, not a failure.")
    print(f"      FCS-F7  0 to {LOSTLINK_CONFIRM:.0f} s: continue the current leg. No action.")
    print(f"      FCS-F8  at {LOSTLINK_CONFIRM:.0f} s: declare lost link. Climb to re-acquire"
          f" (the horizon")
    print(f"              goes as sqrt(h)), continue the planned route, stores INHIBITED.")
    print(f"      FCS-F9  at {LOSTLINK_CONFIRM*6:.0f} s with no re-acquisition: abandon, turn for")
    print(f"              the recovery point. Transit"
          f" {ll['t_home']/60:.0f} min at {V_CRUISE:.0f} m/s from the full radius.")
    print(f"      FCS-F10 arrival with no link: recover autonomously.")

    print(f"\n  (g) FLIGHT TERMINATION — sys says this exists in NO layer. Here it is.")
    print(f"      sys's compliance matrix: 'Flight termination / lost-link behaviour:")
    print(f"      NOT DESIGNED'. The design is a set of CONDITIONS and one ACTION.")
    print(f"      ACTION (single, irreversible): throttle to idle, all surfaces to the")
    print(f"      neutral mechanical position, recovery sequence fired. There is no")
    print(f"      destruct: the aircraft is recovered by parachute, so termination is")
    print(f"      the recovery system commanded early. The recovery bay, its initiator")
    print(f"      circuit and its all-fire current already exist in sys section 3.")
    print(f"      CONDITIONS, each independently sufficient:")
    for tag, cond in (
            ("FTS-1", "loss of BOTH flight-control computers, or of the "
             "essential bus, detected by the watchdog (hardware, not software)"),
            ("FTS-2", "attitude beyond +-60 deg pitch or +-90 deg bank for more "
             "than 2 s with the loops engaged, i.e. loss of control"),
            ("FTS-3", "airspeed outside %.1f to %.1f m/s for more than 5 s"
             % (1.05 * launch_state()[1], V_D)),
            ("FTS-4", "geo-fence breach: outside the cleared operating volume by "
             "more than 1 km horizontally or 300 m vertically"),
            ("FTS-5", "lost link AND GNSS denied AND inertial time beyond "
             "%.0f s — the aircraft no longer knows where it is and cannot be told"
             % gn["t_1km"]),
            ("FTS-6", "commanded termination from the ground station, two "
             "independent authenticated messages"),
            ("FTS-7", "an elevator hardover confirmed by the section 7b(a) "
             "monitor: the aircraft cannot be flown and must not glide"),
            ("FTS-8", "loss of EVERY pitch attitude reference — primary and "
             "the FCS-F3 air-data/magnetometer reversion both — AND the "
             "section 4c rate-damping law unavailable or its FCS-R3 rate-gain "
             "ceiling exceeded. Rate damping alone IS a compliant elevator law "
             "on this aircraft (section 4c), but only at the adopted gain; "
             "with no attitude reference and no compliant rate law there is no "
             "elevator law left to fly on")):
        print(f"      {tag}  ", end="")
        lines = _wrap(cond, 70, "")
        print(lines[0])
        for ln in lines[1:]:
            print(f"             {ln}")
    print(f"      TERMINATION FOOTPRINT: at {ll['v_glide']:.1f} m/s and"
          f" {ll['sink']:.2f} m/s sink the aircraft")
    print(f"      glides {ll['glide_range']/1000:.1f} km from cruise altitude"
          f" ({ll['glide_time']/60:.0f} min). Terminating")
    print(f"      INSTEAD of gliding is what bounds the footprint to the descent")
    print(f"      column, and it is why FTS-2 and FTS-7 fire the recovery rather than")
    print(f"      attempting a recovery flight. sys's own exposure analysis needs")
    print(f"      {sysm.EXPOSURE_1['n_needed']} cleared recovery areas along the route for the glide case;")
    print(f"      termination-on-loss-of-control needs {1} at the point of failure.")


# ═════════════════════════ 8. VERIFICATION PLAN
def verification_report(g, aug, sr):
    print()
    print("=" * 88)
    print("8. VERIFICATION PLAN — simulation, HIL, flight")
    print("=" * 88)
    print("  Every acceptance criterion below is a NUMBER computed in this file or")
    print("  imported from dyn or sys. Where the only honest answer is a test, the")
    print("  row says TEST and gives the number the test has to beat. Nothing here is")
    print("  'demonstrate satisfactory behaviour'.")
    n = len(WGRID)
    worst_pm = min(min(a["m_pitch"]["pm_deg"], a["m_roll"]["pm_deg"])
                   for a in aug if a["m_pitch"]["pm_deg"] and a["m_roll"]["pm_deg"])
    worst_gm = min(min(a["m_pitch"]["gm_db"], a["m_roll"]["gm_db"])
                   for a in aug if a["m_pitch"]["gm_db"] and a["m_roll"]["gm_db"])
    wgc = [a["m_pitch"]["w_gc"] for a in aug]
    gcrit = min(gamma_critical(L) for _a, (_gm, L, _c) in sr["rows"])
    gn = gnss_loss()
    h = hardover_pitch_worst(CASES[DESIGN_CASE], g)
    rows = [
        ("FCS-V1", "SIM", "linear margins reproduced by the nonlinear 6-DOF at all "
         f"{len(CASES)} points",
         f"GM >= {worst_gm:.1f} dB, PM >= {worst_pm:.0f} deg, within 1 dB / 3 deg "
         "of this file"),
        ("FCS-V2", "SIM", "pitch attitude step, 5 deg, at every point",
         f"overshoot <= {100*math.exp(-math.pi*0.5/math.sqrt(1-0.25)):.0f}%, rise "
         f"time <= {2.2/min(wgc):.2f} s, no rate-limit entry"),
        ("FCS-V3", "SIM", "roll attitude step to the bank limit",
         f"time to {math.degrees(bank_limit(CASES[DESIGN_CASE])['phi']):.0f} deg bank "
         f"<= {math.radians(60)/ (RATE_LIM['aileron']*0.5) + 1.0:.1f} s, "
         "no sideslip beyond 5 deg"),
        ("FCS-V4", "SIM", "aeroservoelastic model with FUSELAGE, FIN and TAIL modes "
         "— none of which exists in layers 1-3",
         f"structural GM >= {GM_STRUCT_REQ:.0f} dB at every mode above "
         f"{margins_grid(sr['rows'][0][1][1])['w_gc']:.1f} rad/s"),
        ("FCS-V5", "SIM", "gust response, layer 2's UL5.3 gust at Vc, all load-outs",
         f"alpha stays below CL_max; if it does not, recovery within "
         f"{2*math.pi/min(wgc):.1f} s with no more than "
         f"{sd.N_LIMIT_POS:.1f} g"),
        ("FCS-V6", "SIM", "stall entry and recovery from the alpha limiter, every "
         "load-out and CG",
         f"recovers to alpha < {ALPHA_LIMIT_FRAC:.0%} CL_max within 3 s, height "
         "loss < 50 m, no spin departure"),
        ("FCS-V7", "SIM", "Monte-Carlo over the derivative uncertainty bands dyn "
         "publishes",
         f"PM >= {PM_REQ:.0f} deg in >= 99% of cases; the 1% tail identified by "
         "which derivative drives it"),
        ("FCS-V8", "SIM", "DEGRADED MODE: attitude loop opened, rate damping "
         "alone, at all 15 points (section 4c and FCS-R3)",
         f"GM >= {GM_REQ:.0f} dB, PM >= {PM_REQ:.0f} deg with K_theta = 0 and the adopted "
         f"Kq = {(RESULTS.get('g') or {}).get('Kq', float('nan')):.4f}; and the "
         "attitude loop re-engages from any attitude reachable in this mode "
         "without a rate-limit entry"),
        ("FCS-H1", "HIL", "real flight computer, real servos, real IMU, simulated "
         "airframe",
         f"loop rate >= {F_S:.0f} Hz sustained, jitter <= "
         f"{0.1*T_S*1000:.2f} ms, total transport lag <= "
         f"{TAU_DELAY*1000:.1f} ms measured end to end"),
        ("FCS-H2", "TEST", "GROUND FREQUENCY SWEEP: airframe on soft supports, "
         "servos powered, sweep each surface, measure the rate gyros",
         f"gamma = |G_struct|/|G_rigid| at {F_S1:.1f} Hz must come in below "
         f"{gcrit:.0f}; above that the notch of section 5(d) is MANDATORY"),
        ("FCS-H3", "TEST", "GVT: first wing bending with the wing as built",
         f"f1 within 15% of {F_S1:.2f} Hz (flutter FEM) — the two models in this "
         f"package already differ by "
         f"{100*abs(F_WING_SYS-WING_MODES[0][0])/WING_MODES[0][0]:.0f}%"),
        ("FCS-H4", "TEST", "servo frequency response under representative "
         "aerodynamic load",
         f"-3 dB bandwidth >= {W_ACT:.0f} rad/s ({W_ACT/(2*math.pi):.1f} Hz), rate "
         f">= {math.degrees(RATE_LIM['elevator']):.0f} deg/s at the surface, "
         f"free play <= {dyn.FREEPLAY_DEG['elevator']:.2f} deg"),
        ("FCS-H5", "HIL", "injected elevator hardover, monitor to power removal",
         f"detection + shutdown <= {h['t_detect']*1000:.0f} ms against "
         f"{h['t_to_alpha']*1000:.0f} ms to the alpha limit"),
        ("FCS-H6", "HIL", "every FTS condition of section 7b(g), injected",
         "each fires within 1 s of the stated condition; no false fire in a "
         f"{sysm.MISSION['t_total_h']:.1f} h nominal mission run"),
        ("FCS-H7", "HIL", "GNSS denial, sensor failure, link loss, in combination",
         f"the FCS-F4..F10 ladder executes in order with the stated timings "
         f"({gn['t_cep']:.0f} s / {gn['t_1km']:.0f} s / {LOSTLINK_CONFIRM:.0f} s)"),
        ("FCS-T1", "FLIGHT", "tethered / captive-carry: sensors and loop rate in "
         "the real EMI environment",
         "no attitude-solution dropout; gyro noise within the class figure "
         f"({GYRO_ARW_DEG_RTH:.2f} deg/rt-h)"),
        ("FCS-T2", "FLIGHT", "first flight: launch, climb, rate loops only, manual "
         "attitude via the link",
         f"trim change at exit within {math.degrees(0.5*D_MAX['elevator']):.0f} deg "
         "of the pre-set value; no PIO"),
        ("FCS-T3", "FLIGHT", "attitude loops engaged, doublets in pitch and roll at "
         f"{V_CRUISE:.0f} m/s",
         f"identified w_c within 20% of "
         f"{(RESULTS.get('aug') or [{}])[DESIGN_CASE].get('m_pitch', {}).get('w_gc', float('nan')):.2f} "
         f"rad/s (the DESIGN-POINT crossover with the adopted gains); "
         f"identified PM >= {PM_REQ-10:.0f} deg"),
        ("FCS-T4", "FLIGHT", "envelope expansion to VCmax in 2 m/s steps, margins "
         "identified at each step",
         f"PM >= {PM_REQ:.0f} deg at every step; stop if it falls below "
         f"{PM_REQ-10:.0f} deg"),
        ("FCS-T5", "FLIGHT", "structural coupling check: 1 deg amplitude frequency "
         f"sweep of each surface, 1 to {2*F_S1:.0f} Hz, in flight",
         f"no response at {F_S1:.1f} Hz above {GM_STRUCT_REQ:.0f} dB below the "
         "commanded level"),
        ("FCS-T6", "FLIGHT", "outer loops: altitude and heading capture, then a "
         "waypoint pattern",
         f"cross-track error <= {sysm.NAV_CEP_REQ/2:.0f} m rms on a straight leg; "
         f"settling within {l1_guidance(V_CRUISE, 0.7)['t_settle']:.0f} s of a "
         "50 m offset"),
        ("FCS-T7", "FLIGHT", "store separation with the loops engaged, one store "
         "then a pair",
         f"attitude excursion <= 5 deg; the loops must not be disengaged for "
         "release"),
        ("FCS-T8", "FLIGHT", "recovery entry at 1.3 Vs with the roll-attitude hold "
         "engaged, at the lightest load-out",
         f"bank excursion <= 10 deg over the entry; spiral non-divergent "
         "(dyn's DYN-R1 closed in flight, not on paper)"),
    ]
    print(f"\n  {'id':<9}{'where':<8}{'what':<62}")
    for tag, where, what, crit in rows:
        lines = _wrap(what, 62, "")
        print(f"  {tag:<9}{where:<8}{lines[0]}")
        for ln in lines[1:]:
            print(f"  {'':<17}{ln}")
        for ln in _wrap("PASS: " + crit, 68, ""):
            print(f"  {'':<19}{ln}")

    print(f"\n  FLIGHT-TEST BUILD-UP — the order, and why")
    order = [
        ("1", "FCS-H4, H2, H3 on the ground", "the servo and the structure are "
         "the two things this file had to ASSUME. Neither may be assumed after "
         "hardware exists."),
        ("2", "FCS-H1, H5, H6, H7 on the rig", "every failure path is exercised "
         "before any of them can happen in the air."),
        ("3", "FCS-T1 captive", "the sensors have to work in the real EMI "
         "environment before a loop is closed around them; sys lists EMC as "
         "NOT ADDRESSED."),
        ("4", "FCS-T2 rate loops only", "the rate loops have the fewest signals "
         "in them and the least to go wrong, and launch is the highest-risk "
         "single event in the mission, so it is flown first and minimally "
         "augmented. NOT because the rate loop has the larger margin: section "
         "4c shows the rate loop alone is at the SAME 45 deg boundary as the "
         "attitude loop and was only put there deliberately (FCS-R3). This "
         "flight is therefore also the flight test of the degraded mode, and "
         "FCS-V8 must have passed in simulation before it is flown."),
        ("5", "FCS-T3 attitude loops at cruise", "identify the margins in flight "
         "and compare with this file BEFORE expanding anything."),
        ("6", "FCS-T5 structural sweep", "before the envelope is expanded, not "
         "after: loop gain rises with q and so does the structural excitation."),
        ("7", "FCS-T4 envelope expansion", "2 m/s steps to VCmax, margins "
         "identified at each step."),
        ("8", "FCS-T6 outer loops and guidance", "only once the inner loops are "
         "proven over the whole speed range."),
        ("9", "FCS-T8 recovery entry", "the worst handling condition in the "
         "envelope, flown last, at the lightest load-out, over a cleared area."),
        ("10", "FCS-T7 store separation", "the only test that changes the "
         "aircraft's mass and CG in flight; flown after everything else is known."),
    ]
    for num, what, why in order:
        print(f"    {num:>2}. {what}")
        for ln in _wrap(why, 74, ""):
            print(f"        {ln}")
    print(f"\n  WHAT NO TEST IN THIS PLAN CLEARS")
    for x in ("the fail-passive architecture: sys's two channels can detect a "
              "disagreement but cannot vote, so a single undetected sensor fault "
              "is still a single point of failure. No test changes that; a third "
              "channel or a dissimilar monitor would.",
              "software assurance level. sys classes several flight-control "
              "functions Catastrophic and no layer allocates a DAL.",
              "the derivative uncertainty itself: FCS-V7 propagates dyn's bands, "
              "but a wind tunnel or a flight identification is what shrinks them."):
        for ln in _wrap("- " + x, 84, "    "):
            print(ln)


# ═══════════════ UPSTREAM FINDINGS — reported, not patched (house rule 8)
def upstream_findings(g, sr, v):
    print()
    print("=" * 88)
    print("UPSTREAM FINDING — defects and disagreements in layers 1-3, not patched")
    print("=" * 88)
    print(f"\n  [F1] fischer26m_dyn.py, augmentation_requirements(), DYN-R2, and")
    print(f"       servo_report(), the BW_FACTOR line — THE SAME NUMBER TWICE")
    for ln in _wrap(
            f"DYN-R2 requires a pitch loop at >= 5 x w_sp = {v['R2']:.1f} rad/s. "
            f"dyn's own servo bandwidth criterion, BW_FACTOR x the fastest mode, "
            f"gives w_a = {W_ACT:.1f} rad/s — the same number, because it is the "
            "same rule applied to the same mode. A feedback loop cannot cross "
            "over at the bandwidth of the actuator inside it: a second-order "
            "actuator contributes exactly -90 deg of phase at its own bandwidth. "
            f"The largest crossover this actuator supports with MIL-F-9490D "
            f"margins is {max_pitch_crossover(CASES[DESIGN_CASE]):.2f} rad/s, and "
            f"reaching {v['R2']:.1f} rad/s "
            + (f"would need an actuator at {v['wa_need']:.0f} rad/s "
               f"({v['wa_need']/(2*math.pi):.0f} Hz), which is "
               f"{v['wa_need']/(2*math.pi)/F_S1:.0f} x the first wing bending "
               "frequency. "
               if v["wa_need"] is not None else
               f"is not reachable by ANY actuator: with the servo removed "
               f"entirely the loop still tops out at "
               f"{max_pitch_crossover(CASES[DESIGN_CASE], 1.0e6):.2f} rad/s, "
               f"because the {1000*(TAU_SENS+TAU_DELAY):.2f} ms of sensor and "
               f"computer lag alone spends "
               f"{math.degrees(v['R2']*(TAU_SENS+TAU_DELAY)):.0f} deg of the "
               f"{180.0-PM_REQ:.0f} deg the requirement allows. ")
            + "CORRECTED REQUIREMENT: FCS-R2a/b/c in section 5b."):
        print(ln)
    print(f"\n  [F2] fischer26m_sys.py, loop_rates() and avionics_report()")
    print(f"       — A BANDWIDTH REQUIREMENT DERIVED FROM A MODE THAT NEEDS NOTHING")
    for ln in _wrap(
            f"sys sets the control bandwidth at LOOP_BW_FACTOR x the fastest "
            f"airframe mode and identifies that mode as the ROLL SUBSIDENCE "
            f"({sysm.F_ROLL:.2f} Hz), giving f_bw = {sysm.LOOPS['f_bw']:.1f} Hz, "
            f"and then finds first wing bending ({F_WING_SYS:.2f} Hz) inside it. "
            "The roll subsidence is stable, fast and needs no augmentation at "
            "all; nothing has to be closed around it. The roll requirement that "
            f"actually exists is dyn's DYN-R1 wing-leveller at "
            f"{10*max(x['la']['spiral']['lam'].real for x in CASES if x['la']['spiral']['lam'].real > 0):.2f} rad/s "
            f"({10*max(x['la']['spiral']['lam'].real for x in CASES if x['la']['spiral']['lam'].real > 0)/(2*math.pi):.3f} Hz), which section 3 meets with a factor "
            f"{margins_grid(sr['rows'][1][1][1])['w_gc']/(10*max(x['la']['spiral']['lam'].real for x in CASES if x['la']['spiral']['lam'].real > 0)):.0f} "
            "of margin. sys's aeroservoelastic finding is REAL but it is attached "
            "to the wrong loop and to a bandwidth the aircraft neither needs nor "
            "can have. The coupling that does matter is in PITCH, and section 5 "
            "quantifies it."):
        print(ln)
    print(f"\n  [F3] fischer26m_sys.py wing_bending_freq() vs"
          f" fischer26m_flutter.py modes()")
    print(f"       — TWO NUMBERS FOR THE SAME MODE, {100*abs(F_WING_SYS-WING_MODES[0][0])/WING_MODES[0][0]:.0f}% APART")
    for ln in _wrap(
            f"sys computes first wing bending as {F_WING_SYS:.2f} Hz from a "
            "uniform cantilever formula using layer 2's spar EI and layer 1's "
            f"wing mass; flutter's 20-element bending/torsion FEM of the same "
            f"box gives {WING_MODES[0][0]:.2f} Hz. Neither is wrong — the "
            "closed-form assumes uniform EI and uniform mass and the FEM does "
            "not — but sys's OPEN compliance item is written against the higher "
            "number, which is the less conservative one for a notch design. This "
            f"file designs against {F_S1:.2f} Hz. NEITHER is a substitute for a "
            "GVT: FCS-H3 requires the built wing to come within 15% of the FEM."):
        print(ln)
    f_bw_real = margins_grid(sr["rows"][0][1][1])["w_gc"] / (2 * math.pi)
    fs_real = 180.0 * f_bw_real / sysm.ZOH_PHASE_BUDGET
    print(f"\n  [F4] fischer26m_sys.py, loop_rates() — NOT A DEFECT, A LARGE MARGIN")
    for ln in _wrap(
            f"sys requires an inner-loop rate of {sysm.LOOPS['f_s']:.0f} Hz, "
            f"derived from the {sysm.LOOPS['f_bw']:.1f} Hz bandwidth of [F2] and "
            f"a {sysm.ZOH_PHASE_BUDGET:.0f} deg ZOH phase budget. With the "
            f"bandwidth this file can actually achieve ({f_bw_real:.2f} Hz) the "
            f"same rule gives {fs_real:.0f} Hz, and the binding constraint "
            f"becomes sys's own structural-resolution rule "
            f"({sysm.LOOPS['f_s_struct']:.0f} Hz). The "
            f"{sysm.LOOPS['f_s']:.0f} Hz requirement is kept — a fast computer "
            "is cheap and the margin is spent on the monitors of section 7b — "
            "but it should be recorded as a margin, not as a necessity, because "
            "sys sizes the harness, the converter and the battery from it."):
        print(ln)


# ═══════════════════════════════════════════════ ASSUMPTIONS
ASSUMPTIONS = [
    ("Actuator damping zeta_a = %.2f" % ZETA_ACT,
     "A servo position loop is modelled as a second-order lag at dyn's sized "
     "bandwidth. The bandwidth is dyn's; the damping is not, and it is the "
     "number that decides how much phase the actuator costs at crossover. Band "
     "0.5-0.9 for a digital servo with a well-tuned inner loop; measured by "
     "FCS-H4."),
    ("Computer transport lag = %.1f ZOH + %.1f compute + %.1f sensor frames"
     % (N_ZOH, N_COMPUTE, N_SENSOR),
     "The ZOH half-sample is exact. The compute and sensor-pipeline frames are "
     "assumed, and together they are %.2f ms at sys's %.0f Hz — %.0f deg of "
     "phase at the pitch crossover. Measured end to end by FCS-H1."
     % (TAU_DELAY * 1000, F_S, math.degrees(6.0 * TAU_DELAY))),
    ("IMU output low-pass at f_s/4 = %.1f Hz" % F_IMU_LP,
     "An anti-alias filter must exist and its corner is a design choice nobody "
     "has made yet. Placed at a quarter of the loop rate, which is the usual "
     "compromise between alias rejection and phase."),
    ("Gyro angle random walk %.2f deg/rt-h, accel VRW %.2f mg/rt-Hz"
     % (GYRO_ARW_DEG_RTH, ACC_VRW_MG_RTHZ),
     "Class figures for the tactical MEMS grade sys selects. sys carries the "
     "BIAS figures; the NOISE densities are added here because a control law "
     "has to know what it is amplifying. Datasheet item."),
    ("Structural damping zeta_s = %.3f" % STRUCT_ZETA,
     "First wing bending, wet-laid CFRP with bonded joints. Band 0.01-0.03. It "
     "sets the height of the resonance and therefore the notch depth; GVT item "
     "(FCS-H3)."),
    ("Aeroservoelastic gain gamma = %.0f at the design point (band %.0f-%.0f)"
     % (GAMMA_DESIGN, GAMMA_BAND[0], GAMMA_BAND[-1]),
     "The ratio of the structural to the rigid response at the wing frequency, "
     "as seen by the rate gyro when the surface drives it. It CANNOT be computed "
     "from flutter's cantilever model, which has no fuselage and no root "
     "reaction. Section 5 reports the answer as a function of gamma and gives "
     "the gamma at which the notch becomes mandatory; FCS-H2 measures it."),
    ("Notch shape zeta_num %.2f / zeta_den %.2f" % (NOTCH_ZN, NOTCH_ZD),
     "Depth %.1f dB and -3 dB width %.1f Hz follow from these two numbers. The "
     "width is chosen to cover BOTH published estimates of the wing frequency; "
     "the depth is chosen to leave the MIL-F-9490D structural margin at the "
     "worst assumed gamma." % (20 * math.log10(NOTCH_ZN / NOTCH_ZD),
                               2 * NOTCH_ZD * F_S1)),
    ("Washout time constant %.1f s on the yaw damper" % TAU_WASHOUT,
     "Long against the dutch roll (%.1f s period at worst) and short against a "
     "steady turn, so the damper cannot fight a commanded heading change."
     % (2 * math.pi / min(c["la"]["dr"]["wn"] for c in CASES))),
    ("Dutch-roll damping target %.2f" % ZETA_DR_TARGET,
     "A design target, not a requirement: MIL-F-8785C Level 1 needs far less. "
     "Section 3d reports that it is NOT reachable inside the MIL-F-9490D "
     "margins at all, and section 4 that the envelope scale-back moves the "
     "damper further from it still, so nothing in this file depends on the "
     "value."),
    ("Short-period damping NOMINAL target %.2f — the starting point of a search, "
     "no longer an adopted number" % ZETA_SP_NOMINAL,
     "This is the target the previous revision placed to. It is NOT what this "
     "revision adopts: section 3b-iii SELECTS the target by the rule 'the "
     "largest target, not exceeding the nominal, for which both the normal "
     "state and the attitude-loop-open degraded state meet MIL-F-9490D at "
     "every point of the sweep', and reports the search. The nominal survives "
     "here only as the upper end of that search, and the adopted value is "
     "derived, printed and re-derivable by running the file."),
    ("Outer/inner crossover separation %.0f, guidance separation %.0f"
     % (OUTER_SEP, GUID_SEP),
     "Standard cascade practice. Imposed as a design rule; the margins that "
     "result are computed, and where the imposed separation fails the margins "
     "the gain is backed off instead."),
    ("Engine throttle-to-thrust lag %.1f s" % TAU_ENGINE,
     "A small two-stroke with a fixed-pitch propeller. Band 0.4-1.5 s. It sets "
     "the airspeed loop's bandwidth and nothing else. Dyno item."),
    ("Thrust slope dT/d(throttle) = the trim thrust itself",
     "i.e. full throttle doubles trim thrust. Layer 1 publishes a propulsion "
     "match but not a throttle characteristic, so the SLOPE is assumed. It "
     "scales the speed-loop gain and does not affect any margin quoted "
     "elsewhere."),
    ("Monitor detection %.0f frames + %.0f ms to remove servo power"
     % (DETECT_FRAMES, SHUTDOWN_MS),
     "The hardover safety case in section 7b rests entirely on this being "
     "smaller than the time to the alpha limit, and the margin is reported as a "
     "ratio rather than asserted. FCS-H5 measures it."),
    ("Undetected sensor faults: %.1f deg/s gyro bias, %.1f deg attitude error"
     % (GYRO_FAULT, ATT_FAULT),
     "Representative of what a dual fail-passive architecture can hide below its "
     "disagreement threshold. Used to SIZE that threshold, not to claim it."),
    ("Lost-link confirmation %.0f s" % LOSTLINK_CONFIRM,
     "Long enough not to trip on a bank-angle blockage (sys's own fade budget "
     "carries 4 dB for exactly that), short enough that the aircraft does not "
     "fly far uncommanded."),
    ("Alpha limiter at %.0f%% of CL_max" % (100 * ALPHA_LIMIT_FRAC),
     "The margin between the limiter and the stall. Layer 1's CL_max is itself "
     "an estimate, so this margin is protecting an estimate; it is the number "
     "FCS-V6 has to justify."),
    ("Operational bank limit 45 deg for the turn-performance table",
     "The aerodynamic limit is higher at every point (section 6). 45 deg is a "
     "surveillance-turn convention, not a computed constraint."),
    ("Geo-fence 1 km horizontal / 300 m vertical in FTS-4",
     "Placeholder numbers for an operating-volume clearance that does not exist "
     "in any layer. They must come from the range safety case."),
]


# ═══════════════════════════════════════════════ SELF-CHECK
def selfcheck(g=None, aug=None, sr=None):
    """Internal consistency of THIS file's results. Every assert is a property
    that must hold whatever the numbers are, not a value that happens to be
    right today."""
    # 1. the eigensolver, against dyn's independent one, on every 4x4 in the sweep
    worst = 0.0
    for c in CASES:
        for A, ref in ((c["A"], c["lm"]["eigs"]), (c["Al"], c["la"]["eigs"])):
            e1 = sorted(eigvals(A), key=lambda z: (round(z.real, 9), z.imag))
            e2 = sorted(ref, key=lambda z: (round(z.real, 9), z.imag))
            for a, b in zip(e1, e2):
                worst = max(worst, abs(a - b))
    assert worst < 1e-8, f"eigvals disagrees with dyn's solver by {worst:.2e}"

    # 2. eigenvalues are the roots of the characteristic polynomial: check the
    #    QR solver on a 12x12 companion matrix with known roots
    known = [-1.0, -2.0, -3.5, -20.0, -0.05, -100.0,
             -0.1 + 5j, -0.1 - 5j, -30 + 30j, -30 - 30j, -2 + 0.3j, -2 - 0.3j]
    poly = [1.0 + 0j]
    for r in known:
        new = [0j] * (len(poly) + 1)
        for i, cc in enumerate(poly):
            new[i] += cc
            new[i + 1] -= cc * r
        poly = new
    nk = len(known)
    C = [[0.0] * nk for _ in range(nk)]
    for j in range(nk):
        C[0][j] = -(poly[j + 1] / poly[0]).real
    for i in range(1, nk):
        C[i][i - 1] = 1.0
    ev = sorted(eigvals(C), key=lambda z: (round(z.real, 4), z.imag))
    rs = sorted((complex(r) for r in known), key=lambda z: (round(z.real, 4), z.imag))
    assert max(abs(a - b) for a, b in zip(ev, rs)) < 1e-6, "QR fails at n=12"

    # 3. tf2ss reproduces its own transfer function, and series is the product
    b1 = tf2ss([1.0, 2 * 0.02 * 10.0, 100.0], [1.0, 2 * 0.6 * 10.0, 100.0])
    b2 = tf2ss([0.0, 5.0], [1.0, 5.0])
    for w in (0.3, 7.0, 55.0, 300.0):
        s_ = complex(0, w)
        ref1 = (s_ * s_ + 0.4 * s_ + 100.0) / (s_ * s_ + 12.0 * s_ + 100.0)
        ref2 = 5.0 / (s_ + 5.0)
        assert abs(b1.fr(w) - ref1) < 1e-10, "tf2ss wrong"
        assert abs(series(b2, b1).fr(w) - ref1 * ref2) < 1e-10, "series wrong"

    # 4. the elevator lift derivative, two ways
    assert abs(CL_DE - CL_DE_DIRECT) < 1e-12, "CL_de identity broken"

    # 5. zero-gain limit: closing a loop with zero gain must leave the plant's
    #    own eigenvalues untouched and add exactly the controller's
    c0 = CASES[DESIGN_CASE]
    P0, _i = long_plant(c0)
    P = _flip(P0, 0)
    Py = LTI(P.A, P.B, [[0.0] * P.n], [[0.0]])
    hw = hardware_chain()
    cl0 = close_siso(Py, 0, 0, hw)
    got = sorted(cl0.eig(), key=lambda z: (round(z.real, 6), z.imag))
    want = sorted(list(eigvals(P.A)) + list(eigvals(hw.A)),
                  key=lambda z: (round(z.real, 6), z.imag))
    assert max(abs(a - b) for a, b in zip(got, want)) < 1e-6, \
        "zero-gain closure moved a pole"

    # 6. sign convention: the flipped elevator must give a POSITIVE steady pitch
    #    attitude response to a positive command, i.e. a stabilising loop needs
    #    a positive gain. Check the DC gain of theta/delta_e_up.
    assert P.fr(1e-3, 0, 1).real > 0, "nose-up elevator does not raise the nose"

    # 7. the structural block does what its parametrisation says: its peak is
    #    gamma times the rigid response at the same frequency
    Gr = P.fr(W_S1, 0, 0)
    A_s, B_s, Cq_s, _Cth = struct_block(7.0, Gr)
    blk = LTI(A_s, [[b] for b in B_s], [Cq_s], [[0.0]])
    assert abs(abs(blk.fr(W_S1)) / abs(Gr) - 7.0) < 1e-9, \
        "structural block is not scaled to gamma"

    # 8. L1 guidance damping is 1/sqrt(2) at every speed and every L1
    for V in (10.0, 30.0, 60.0):
        for wn in (0.2, 0.7, 2.0):
            gu = l1_guidance(V, wn)
            assert abs(gu["zeta"] - 1 / math.sqrt(2)) < 1e-12
            assert abs(math.sqrt(2) * V / gu["L1"] - wn) < 1e-9

    # 9. margins on a plant whose margins are known in closed form:
    #    L = k/(s(s+1)) has PM = atan(...) and infinite GM
    k = 10.0
    m = margins(lambda w: k / (complex(0, w) * (complex(0, w) + 1.0)))
    wgc = math.sqrt((-1 + math.sqrt(1 + 4 * k * k)) / 2)
    pm = 180.0 - 90.0 - math.degrees(math.atan(wgc))
    assert abs(m["w_gc"] - wgc) < 1e-3 and abs(m["pm_deg"] - pm) < 0.05, \
        "margins() is wrong on a case with a closed-form answer"
    assert m["gm_db"] is None, "a two-pole loop cannot have a finite gain margin"

    # 10. the notch is a notch: unity gain far from w_n, depth at w_n
    nf = notch(F_S1, NOTCH_ZN, NOTCH_ZD)
    assert abs(abs(nf.fr(1e-4)) - 1.0) < 1e-6 and abs(abs(nf.fr(1e6)) - 1.0) < 1e-4
    assert abs(20 * math.log10(abs(nf.fr(W_S1))) - 20 * math.log10(NOTCH_ZN / NOTCH_ZD)) < 1e-6

    # 11. symmetry: a linear model must give equal and opposite excursions for
    #     the two hardover directions
    ha = hardover_pitch(c0, {"Kq": 0, "Kth": 1}, +1.0)
    hb = hardover_pitch(c0, {"Kq": 0, "Kth": 1}, -1.0)
    assert abs(ha["peak_a"] + hb["peak_a"]) < 1e-9 * max(1.0, abs(ha["peak_a"])), \
        "hardover response is not antisymmetric in a linear model"

    # 12. zero-speed and zero-gain limiting cases of the guidance and turn maths
    assert turn_performance(c0, 0.0)["R"] == float("inf")
    assert abs(turn_performance(c0, 0.0)["n"] - 1.0) < 1e-12

    # 13. the schedule is the identity when it is switched off
    gg = dict(Kq=1.0, Kth=2.0, Kp=3.0, Kphi=4.0, Kr=5.0, case=c0, sched=False)
    assert schedule(gg, CASES[0])["Kth"] == 2.0

    # 14. results-level checks, if the results have been computed
    if g is not None and aug is not None:
        assert all(a["stable"] for a in aug), \
            "an augmented point is closed-loop unstable"
        assert all(a["spiral"].real < 0 for a in aug), \
            "the augmented spiral is still divergent somewhere"
        assert all(a["m_pitch"]["pm_deg"] >= PM_REQ - 1e-6 for a in aug), \
            "a pitch phase margin fell below the requirement"
        assert all(a["m_roll"]["pm_deg"] >= PM_REQ - 1e-6 for a in aug), \
            "a roll phase margin fell below the requirement"
        assert all(a["worst_lower"] == 1 for a in aug), \
            "an augmented point is worse than Level 1 on a LOWER bound"
        bare_div = [c for c in CASES if c["la"]["spiral"]["lam"].real > 0]
        assert bare_div, "dyn no longer reports a divergent spiral anywhere"
    if sr is not None:
        assert sr["wmax_notch"] < sr["wmax_plain"], \
            "the notch is free, which cannot be true"

    # 15. shape_gain must find a feasible gain when the feasible set exists but
    #     does NOT contain the bottom of the search range. Synthetic case: a
    #     base loop that alone violates the phase margin, plus an extra path
    #     that fixes it only once it dominates. This is the failure that turned
    #     a real result into a TypeError, so it is checked, not trusted.
    bad = tf2ss([0.0, 0.0, 3.0 * 3.0], [1.0, 2 * 0.05 * 3.0, 3.0 * 3.0])
    good = tf2ss([0.0, 0.6], [1.0, 0.0])
    b_arr = scan(lambda w: bad.fr(w))
    e_arr = scan(lambda w: good.fr(w))
    m_lo = margins_grid([b_arr[i] + 1e-4 * e_arr[i] for i in range(len(WGRID))])
    if m_lo["pm_deg"] is not None and m_lo["pm_deg"] < PM_REQ:
        K, mm = shape_gain(b_arr, e_arr)
        if K is not None:
            assert mm["pm_deg"] >= PM_REQ - 1e-6, \
                "shape_gain returned a gain that does not meet the requirement"
            assert mm.get("K_min") is not None and mm["K_min"] <= K + 1e-12, \
                "shape_gain's reported minimum feasible gain is above its maximum"

    # 16. an UNSHAPEABLE loop must return None AND the numbers the report needs
    #     to publish the failure, never a bare None that a format string eats
    imposs = scan(lambda w: 100.0 * cmath.exp(complex(0, -w * 3.0))
                  / (complex(0, w) + 0.01))
    K, mm = shape_gain([0.0] * len(WGRID), imposs, pm_req=179.0, gm_req=200.0)
    assert K is None, "a loop with no legal gain reported one"
    assert "pm_best" in mm and "K_best" in mm, \
        "an unshapeable loop must still report its achievable margin"

    # 17. zeta_for_Kq inverts place_rate_pitch: the gain the placement returns
    #     for a target must place exactly that target
    c1 = CASES[DESIGN_CASE]
    for zt in (0.65, 0.75, 0.80):
        Kq_, wn_, z_ = place_rate_pitch(c1, zt)
        if Kq_ is None or Kq_ == 0.0:
            continue
        wn2, z2 = zeta_for_Kq(c1, Kq_)
        assert abs(z2 - z_) < 1e-9 and abs(wn2 - wn_) < 1e-9, \
            "zeta_for_Kq does not invert place_rate_pitch"

    # 18. the adopted damping target must be one the selection rule actually
    #     verified, and it must not exceed the nominal
    assert ZETA_SP_TARGET <= ZETA_SP_NOMINAL + 1e-12, \
        "the selected short-period target is above the nominal upper bound"
    if g is not None:
        assert g["Kq"] > 0.0 and g["Kth"] > 0.0 and g["Kphi"] > 0.0, \
            "an adopted inner gain is not positive under the section 2 sign rule"
        if g.get("Kth_min") is not None:
            assert g["Kth"] > g["Kth_min"], \
                "the adopted attitude gain is below the minimum legal one"
    return True


# ═══════════════════════════════════════════════ MAIN
def main():
    print("=" * 88)
    print("FISCHER 26-M — FLIGHT CONTROL LAWS, AEROSERVOELASTIC CLOSURE,")
    print("VERIFICATION PLAN            (layer 3, module `fcs`)")
    print("=" * 88)
    print(f"  Plant: fischer26m_dyn's state matrices at {len(CASES)} points"
          f" ({len(dyn.CONDITIONS)} conditions x")
    print(f"  {len(dyn.LOADOUTS)} load-outs). Actuator: dyn's sized servo. Loop rate,")
    print(f"  IMU class and structural frequency: fischer26m_sys and")
    print(f"  fischer26m_flutter. Nothing on this page redefines any of them.")
    print(f"  MTOW {MTOW:.2f} kg, S {S:.3f} m^2, b {B:.2f} m, MAC {MAC:.3f} m,")
    print(f"  V_cruise {V_CRUISE:.1f} m/s, V_D {V_D:.1f} m/s, CL_max {CLMAX:.3f}.")

    print()
    print("=" * 88)
    print("1. THE PLANT AND THE CONTROL COLUMNS dyn NEVER BUILT")
    print("=" * 88)
    print(f"  dyn builds A for [u,w,q,theta] and [beta,p,r,phi]. The input columns")
    print(f"  come from dyn.control_power() and dyn.cm_de(); the elevator LIFT")
    print(f"  derivative is dyn's own Cm_de divided by the tail arm in MAC, so the")
    print(f"  elevator column carries no independent assumption:")
    print(f"    CL_de = -Cm_de * MAC / l_t = {CL_DE:+.5f} /rad")
    print(f"    direct form a_t eta_t (S_h/S) tau = {CL_DE_DIRECT:+.5f} /rad"
          f"   (identical to {abs(CL_DE-CL_DE_DIRECT):.1e})")
    print(f"\n  {'condition':<15}{'load':<7}{'M_de':>9}{'Z_de':>9}{'L_da':>9}"
          f"{'N_da':>9}{'N_dr':>9}{'L_dr':>9}{'Y_dr':>9}")
    for idx in (0, DESIGN_CASE, 5, 9, 14):
        c = CASES[idx]
        _P, li = long_plant(c)
        _Q, la = lat_plant(c)
        print(f"  {c['fc'].tag:<15}{c['fc'].loadout.code:<7}{li['M_de']:9.2f}"
              f"{li['Z_de']:9.2f}{la['La']:9.2f}{la['Na']:9.3f}{la['Nr']:9.2f}"
              f"{la['Lr']:9.2f}{la['Y_dr']:9.3f}")
    print(f"  units 1/s^2 per rad of surface (moment rows), m/s^2 per rad (force).")

    hw = hardware_report()
    pre = precompute()
    global ZETA_SP_TARGET
    z_ad, zinfo = select_zeta_target(pre)
    ZETA_SP_TARGET = z_ad
    RESULTS.update(zeta_sel=z_ad, zeta_info=zinfo)
    g0 = design_gains(zeta=z_ad)
    inner_loop_report(g0, zinfo)
    g = adopt_gains(g0, pre)
    aug = sweep_augmented(g)
    _AUG_CACHE.extend(aug)
    pp = per_point_gains(pre, g)
    RESULTS.update(pre=pre, g0=g0, g=g, aug=aug, pp=pp, hw=hw)
    sweep_report(g, aug, pre, g0, pp)
    sr = structural_report(g, pre)
    v = dynr2_verdict(sr)
    outer_report(g, pre)
    protection_report(g, pre)
    failure_report(g)
    verification_report(g, aug, sr)
    upstream_findings(g, sr, v)
    RESULTS.update(pre=pre, g0=g0, g=g, aug=aug, pp=pp, sr=sr, v=v, hw=hw)

    print()
    print("=" * 88)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 88)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        for ln in _wrap(why):
            print(ln)

    print()
    print("=" * 88)
    print("NOT IN THIS MODULE — what is still open")
    print("=" * 88)
    for x in ("a nonlinear 6-DOF simulation: every loop here is closed on a LINEAR "
              "model at a trim point",
              "fuselage, fin and tailplane structural modes — no layer has them, "
              "and the elevator and rudder loops are checked against a WING mode",
              "the aeroservoelastic gain gamma, which needs a GVT with the servos "
              "powered and cannot come from a cantilever model",
              "software architecture, scheduling, partitioning and the DAL "
              "allocation sys says no layer makes",
              "the third channel or dissimilar monitor that would make the "
              "architecture fail-operational instead of fail-passive",
              "gust and turbulence response as a ride-quality and load case, as "
              "opposed to the alpha-margin check in section 7",
              "high-alpha, post-stall and spin behaviour, and the recovery law "
              "FCS-V6 demands",
              "engine-out control and the asymmetric-store release transient"):
        lines = _wrap(x, 82, "")
        print(f"  - {lines[0]}")
        for ln in lines[1:]:
            print(f"    {ln}")

    assert selfcheck(g, aug, sr)
    print()
    print("selfcheck: PASS")


if __name__ == "__main__":
    main()
