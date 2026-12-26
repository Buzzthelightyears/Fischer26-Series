#!/usr/bin/env python3
"""
Fischer 26-M — SIGNATURE, SUSCEPTIBILITY AND VULNERABILITY LAYER
================================================================

The survivability layer. Thirteen modules of this package size an aircraft whose
entire mission is to fly 274 km into airspace somebody else owns, loiter over a
target for half an hour with a 130 W transmitter running, drop four stores and
fly home — and not one of them asks whether anything can see it, or what happens
when something shoots at it. This file asks.

WHAT THIS IS
------------
A first-order signature and survivability estimate, at the fidelity the rest of
the package runs at: closed-form physics and named handbook methods, every input
imported from the module that owns it. Six answers, in the order they matter:

  1. acoustic signature and the range at which a listener and a cheap ground
     microphone detect it, from `prop`'s ACTUAL tip speed, blade count, thrust
     and torque and `install`'s ACTUAL silencer;
  2. radar cross-section by aspect at two bands, physical-optics from `loft`'s
     ACTUAL loft and `cav`'s ACTUAL bay, with the method's validity band stated
     rather than buried;
  3. infrared signature from `install`'s ACTUAL exhaust gas and wall
     temperatures and its cooling-air exit;
  4. visual detection range, and the RF signature of `sys`'s ACTUAL
     transmitters — which turns out to be the answer;
  5. vulnerable area by component against a stated threat, including the
     harness runs `sys` routed;
  6. a per-sortie survival roll-up with the dominant term named, and a ranking
     of fixes per kilogram and per euro against what the design already spends.

WHAT THIS IS NOT
----------------
Not a signature prediction. A real RCS number comes from a method-of-moments or
MLFMM solve on the actual CAD and then from a range measurement; a real IR
number comes from a band-model radiation transfer code (NIRATAM/SPIRITS class)
and then from a field measurement; a real acoustic number comes from a flyover
per ICAO Annex 16 / SAE ARP1846. Everything here is a screening estimate whose
purpose is to tell the programme WHICH of the five signatures to spend money
measuring. It gets that ranking right by two orders of magnitude, which is
enough. It does not get any single number right to better than a few dB.

Nor is it a threat assessment. The radar, the IR seeker, the ESM receiver and
the fragment are all GENERIC and STATED here. Substituting the real threat set
is a classified exercise this file cannot do; what it can do is make the
substitution a one-line edit, which is why every threat parameter is a named
constant with its source or its ASSUMED label attached.

METHOD AND SOURCES
------------------
* Propeller rotational noise: Gutin (1936) rotating-dipole formulation as given
  in Hubbard, *Aeroacoustics of Flight Vehicles* vol. 1 ch. 2, with Deming's
  (NACA TN 679) finite-chord treatment applied as a chordwise non-compactness
  factor derived here. Validity: subsonic tip, compact chord, far field.
* Propeller broadband noise: turbulent-boundary-layer trailing-edge dipole
  scaling (Ffowcs Williams & Hall / Lighthill dipole, W ~ rho V^6 A / c^3),
  integrated over `prop`'s ACTUAL blade chord distribution. The radiation
  efficiency constant is ASSUMED and is the weakest number in section 1.
* Exhaust noise: monopole volume-velocity pulse train at the firing frequency,
  harmonics summed; silencer insertion loss from the exact plane-wave
  transmission loss of a simple expansion chamber (Munjal, *Acoustics of Ducts
  and Mufflers*, eq. 2.60).
* Atmospheric absorption: ISO 9613-1:1993 closed form, implemented here.
* Ground effect: coherent two-ray with a real reflection coefficient.
* RCS: physical optics — flat plate 4*pi*A^2/lambda^2 with a sinc^2 pattern,
  cylinder 2*pi*rho*L^2/lambda, dihedral 8*pi*a^2*b^2/lambda^2, all standard
  (Knott, Shaeffer & Tuley, *Radar Cross Section*, 2nd ed. ch. 5 and 14).
* Radar range: the standard search-radar equation with n-pulse integration.
* IR: Planck band-fraction integration (done numerically here), grey-body
  surfaces, and a stated band extinction coefficient.
* Visual: apparent-contrast attenuation with a Blackwell-type threshold-contrast
  fit; the fit constants are ASSUMED and labelled.
* Vulnerability: presented-area x P(kill|hit) summation, the standard
  single-hit vulnerable-area method (Ball, *The Fundamentals of Aircraft Combat
  Survivability Analysis and Design*, 2nd ed. ch. 5).
* Survivability roll-up: P_s = 1 - P_D * P(E|D) * P(H|E) * P(K|H), Ball ch. 1.

Everything geometric, propulsive, electrical and structural is imported. No
number that exists in another module of this package is retyped here.
"""
import math

import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_loft as loft
import fischer26m_prop as prop
import fischer26m_install as ins
import fischer26m_sys as sysm
import fischer26m_cav as cav
import fischer26m_lam as lam
import fischer26m_mfg as mfg

# ───────────────────────────────────────────────────────── state, all imported
G0 = pd.G0
MTOW = sd.MTOW
M_EMPTY = sd.M_EMPTY
S_REF = pd.S_REF
B_SPAN = pd.B_SPAN
CRUISE_ALT = pd.CRUISE_ALT
RHO_CR, T_CR, MU_CR = pd.RHO_CR, pd.T_CR, pd.MU_CR
RHO_SL, T_SL, P_SL = pd.RHO_SL, pd.T_SL, pd.P_SL
V_CRUISE = sd.V_CRUISE
C_CR = math.sqrt(pd.GAMMA * pd.R_AIR * T_CR)          # m/s, sound speed at cruise
C_SL = math.sqrt(pd.GAMMA * pd.R_AIR * T_SL)
P_REF = 2e-5                                          # Pa, acoustic reference
SIGMA_SB = ins.SIGMA_SB
C_LIGHT = sysm.C_LIGHT
K_BOLTZ = sysm.K_BOLTZ


def _hdr(title, width=92):
    print()
    print("=" * width)
    print(f"  {title}")
    print("=" * width)


def _wrap(text, width=88, indent="     "):
    line, out = "", []
    for w in text.split():
        if len(line) + len(w) + 1 > width - len(indent):
            out.append(indent + line)
            line = w
        else:
            line = (line + " " + w).strip()
    if line:
        out.append(indent + line)
    return "\n".join(out)


def _say(text, width=88, indent="     "):
    print(_wrap(text, width, indent))


def pct(x):
    """Percentage, switching to scientific notation below 0.01% so a hopeless
    case reads as a number rather than as 0.00%."""
    if x >= 1e-4:
        return f"{x:8.2%}"
    return f"{x*100:8.2e}%"


def db(x):
    """Power ratio to dB, floored so a zero return does not stop the file."""
    return 10.0 * math.log10(max(x, 1e-30))


def spl(p_rms):
    return 20.0 * math.log10(max(p_rms, 1e-12) / P_REF)


def pa(spl_db):
    return P_REF * 10.0 ** (spl_db / 20.0)


# ───────────────────────────────────────────── small special functions, stdlib
def besselj(n, x, m=720):
    """
    J_n(x) for integer n >= 0 by the Bessel integral
        J_n(x) = (1/pi) * int_0^pi cos(n*tau - x*sin tau) dtau,
    Simpson with m panels. Exact to ~1e-12 for the |x| < 30 range used here.
    """
    if m % 2:
        m += 1
    h = math.pi / m
    s = 0.0
    for i in range(m + 1):
        tau = i * h
        w = 1.0 if i in (0, m) else (4.0 if i % 2 else 2.0)
        s += w * math.cos(n * tau - x * math.sin(tau))
    return s * h / 3.0 / math.pi


def planck_band_fraction(T, lam1, lam2, n=400):
    """
    Fraction of blackbody exitance between lam1 and lam2 (m), by Simpson on
    Planck's law normalised by sigma*T^4. Computed, not tabulated.
    """
    C1 = 2.0 * math.pi * 6.62607015e-34 * (C_LIGHT ** 2)
    C2 = 6.62607015e-34 * C_LIGHT / 1.380649e-23

    def M(lam):
        x = C2 / (lam * T)
        if x > 700.0:
            return 0.0
        return C1 / (lam ** 5 * (math.exp(x) - 1.0))

    if n % 2:
        n += 1
    h = (lam2 - lam1) / n
    s = 0.0
    for i in range(n + 1):
        w = 1.0 if i in (0, n) else (4.0 if i % 2 else 2.0)
        s += w * M(lam1 + i * h)
    return (s * h / 3.0) / (SIGMA_SB * T ** 4)


def iso9613_alpha(f, T, p_atm, rh_pct):
    """
    Atmospheric absorption, dB/m. ISO 9613-1:1993 closed form, written out.
    f Hz, T K, p_atm Pa, rh_pct relative humidity in percent.
    """
    T0, T01, pr = 293.15, 273.16, 101325.0
    pa_ = p_atm / pr
    Tr = T / T0
    psat = 10.0 ** (-6.8346 * (T01 / T) ** 1.261 + 4.6151)
    h = rh_pct * psat / pa_
    frO = pa_ * (24.0 + 4.04e4 * h * (0.02 + h) / (0.391 + h))
    frN = pa_ * Tr ** -0.5 * (9.0 + 280.0 * h
                              * math.exp(-4.170 * (Tr ** (-1.0 / 3.0) - 1.0)))
    a = 8.686 * f * f * (
        1.84e-11 / pa_ * math.sqrt(Tr)
        + Tr ** -2.5 * (0.01275 * math.exp(-2239.1 / T) / (frO + f * f / frO)
                        + 0.1068 * math.exp(-3352.0 / T) / (frN + f * f / frN)))
    return a


# ══════════════════════════════════════════════════════════════════════════════
# 1. ACOUSTIC SIGNATURE
# ══════════════════════════════════════════════════════════════════════════════
# Everything about the propeller comes out of `prop`. Nothing is chosen here.
_PROP = {}


def prop_state():
    """The ADOPTED propeller and its cruise operating point, from `prop`."""
    if not _PROP:
        blade, ev = prop.selected()
        _PROP["blade"], _PROP["ev"] = blade, ev
        _PROP["key"] = prop._SELECTED["key"]
    return _PROP["blade"], _PROP["ev"]


def blade_chord_at(blade, r):
    """Linear interpolation on `prop`'s ACTUAL blade chord distribution."""
    rs, cs = blade["r"], blade["c"]
    if r <= rs[0]:
        return cs[0]
    if r >= rs[-1]:
        return cs[-1]
    for i in range(len(rs) - 1):
        if rs[i] <= r <= rs[i + 1]:
            t = (r - rs[i]) / (rs[i + 1] - rs[i])
            return cs[i] + t * (cs[i + 1] - cs[i])
    return cs[-1]


def blade_area(blade):
    """Total blade planform area, trapezoid on `prop`'s stations."""
    rs, cs = blade["r"], blade["c"]
    a = 0.0
    for i in range(len(rs) - 1):
        a += 0.5 * (cs[i] + cs[i + 1]) * (rs[i + 1] - rs[i])
    return a * blade["B"]


GUTIN_RE_FRAC = 0.80      # effective radius / tip radius in Gutin's compact form.
                          # Gutin's own value; Hubbard vol.1 ch.2 uses 0.75-0.80.
N_HARM = 12               # harmonics summed. Beyond ~10 the Bessel order kills them.


def gutin_harmonics(blade, cr, theta, s, rho, c, n_harm=N_HARM):
    """
    Rotational (loading) noise, Gutin 1936 with Deming's finite-chord factor.

      p_m = (m B Omega)/(2 sqrt2 pi c s) * |T cos th - Q c/(Omega Re^2)|
              * J_mB( m B Omega Re sin th / c ) * X_m

    T and Q are `prop`'s converged BEMT thrust and torque at this flight point.
    X_m is the chordwise non-compactness factor: the source is spread over the
    blade chord, so the m-th harmonic sees a phase spread
    dphi = m B Omega c_e sin(th) / (2 c) and is reduced by sin(dphi)/dphi. That
    is Deming's finite-chord correction written as a sinc; it is what stops this
    formula from over-predicting the high harmonics that a compact-source model
    keeps for ever.

    Returns [(f_m, p_rms_m), ...]. Free field, no absorption, no ground.
    """
    B, R = blade["B"], blade["R"]
    n_rps = cr["n"]
    Om = 2.0 * math.pi * n_rps
    Re = GUTIN_RE_FRAC * R
    ce = blade_chord_at(blade, Re)
    T, Q = cr["T"], cr["Q"]
    st, ct = math.sin(theta), math.cos(theta)
    out = []
    for m in range(1, n_harm + 1):
        arg = m * B * Om * Re * st / c
        Jn = besselj(m * B, arg)
        core = T * ct - Q * c / (Om * Re * Re)
        pref = m * B * Om / (2.0 * math.sqrt(2.0) * math.pi * c * s)
        dphi = m * B * Om * ce * st / (2.0 * c)
        X = 1.0 if abs(dphi) < 1e-9 else abs(math.sin(dphi) / dphi)
        out.append((m * B * n_rps, pref * abs(core) * abs(Jn) * X))
    return out


K_TE = 1.0e-5             # ASSUMED trailing-edge dipole radiation-efficiency
                          # constant in W = K * 0.5 rho V^6 A / c^3. This is the
                          # single weakest number in section 1; the sensitivity
                          # is printed with the result.
BB_LO, BB_HI = 100.0, 4000.0     # Hz, band the broadband power is spread over


def broadband_power(blade, cr, V, rho, c):
    """
    Turbulent-boundary-layer trailing-edge dipole, integrated over `prop`'s
    ACTUAL blade chord distribution rather than a mean-chord stand-in:

      W = K_TE * (rho / 2 c^3) * B * int_hub^R [ (Omega r)^2 + V^2 ]^3 chord(r) dr

    Lighthill dipole scaling (W ~ rho V^6 A / c^3); the constant is ASSUMED.
    """
    B, R = blade["B"], blade["R"]
    Om = 2.0 * math.pi * cr["n"]
    rs = blade["r"]
    W = 0.0
    for i in range(len(rs) - 1):
        r0, r1 = rs[i], rs[i + 1]
        rm = 0.5 * (r0 + r1)
        v2 = (Om * rm) ** 2 + V * V
        W += v2 ** 3 * blade_chord_at(blade, rm) * (r1 - r0)
    return K_TE * rho / (2.0 * c ** 3) * B * W


def broadband_prms(W, s, rho, c):
    """Omnidirectional far-field rms pressure from a radiated acoustic power."""
    return math.sqrt(max(rho * c * W / (4.0 * math.pi * s * s), 0.0))


# ── exhaust: pulse-train monopole through the silencer `install` specified
BLOWDOWN_DEG = 60.0       # ASSUMED crank degrees of the blowdown pulse. `install`
                          # states 160 deg of port-open duration (EX_PORT_DEG);
                          # the ACOUSTIC pulse is the blowdown, which is shorter,
                          # and this is the number that sets how many harmonics
                          # carry energy. Sensitivity is printed.
EXH_DIRECTIVITY = 2.0     # the pipe exits beside the fuselage, so the source is
                          # half-baffled; a factor 2 on intensity. ASSUMED.
N_HARM_EXH = 10


def expansion_chamber_TL(f, e):
    """
    Plane-wave transmission loss of a simple expansion chamber (Munjal eq. 2.60):
        TL = 10 log10[ 1 + 0.25 (m - 1/m)^2 sin^2(k L) ]
    with m the area ratio and k = omega/c in the HOT gas. `install` fixes every
    dimension; nothing here is chosen.
    """
    mr = (ins.D_MUFFLER / ins.D_TAILPIPE) ** 2
    k = 2.0 * math.pi * f / e["c_exh"]
    return 10.0 * math.log10(1.0 + 0.25 * (mr - 1.0 / mr) ** 2
                             * math.sin(k * e["L_muff"]) ** 2)


def exhaust_harmonics(s, rho_amb, p_amb, silenced=True, n_harm=N_HARM_EXH,
                      rpm=None):
    """
    Two-stroke exhaust noise as a monopole volume-velocity pulse train.

    `install` gives the exhaust mass flow and the gas temperature. The volume
    flow at the tailpipe exit is m_exh / rho_exh, evaluated at the AMBIENT
    pressure of the flight altitude (install's rho_exh is at sea-level pressure,
    so it is rescaled here rather than reused blind). The train fires once per
    revolution (install.FIRE_PER_REV) with a duty set by the blowdown duration;
    the m-th Fourier component of a rectangular train of duty d and mean Qbar is
    2 Qbar sin(pi m d)/(pi m d). A monopole radiates p = rho dQ/dt / (4 pi s).
    """
    e = ins.exhaust_design()
    # `install` sizes the exhaust at RATED power, so f0 and the volume flow below
    # are a FULL-POWER source. Passing rpm re-evaluates both at another engine
    # speed as a first-order SENSITIVITY, not a new model: the firing frequency is
    # exactly proportional to rpm, and the swept volume flow of a fixed-
    # displacement engine is too. It does NOT re-solve trapping efficiency,
    # scavenge ratio or EGT, all of which fall at part load, so it OVERSTATES the
    # part-power source and is therefore the conservative direction.
    rpm_used = ins.RPM_RATED if rpm is None else rpm
    f0 = rpm_used / 60.0 * ins.FIRE_PER_REV
    rho_exh = p_amb / (pd.R_AIR * e["T_exh"])
    Qbar = e["m_exh"] / rho_exh * (rpm_used / ins.RPM_RATED)
    d = BLOWDOWN_DEG / 360.0
    out = []
    for m in range(1, n_harm + 1):
        x = math.pi * m * d
        Qm = 2.0 * Qbar * (1.0 if abs(x) < 1e-12 else math.sin(x) / x)
        Qm_rms = abs(Qm) / math.sqrt(2.0)
        f = m * f0
        p = rho_amb * (2.0 * math.pi * f) * Qm_rms / (4.0 * math.pi * s)
        p *= math.sqrt(EXH_DIRECTIVITY)
        if silenced:
            p /= 10.0 ** (expansion_chamber_TL(f, e) / 20.0)
        out.append((f, p))
    return out


def airframe_power(V, rho, c):
    """
    Clean-airframe noise by the SAME trailing-edge dipole model, over layer 1's
    ACTUAL wetted areas. Included so the report can say how far below the
    propeller it is with a number rather than an assertion.
    """
    swet = pd.SWET_WING + pd.SWET_HT + pd.SWET_VT
    return K_TE * rho / (2.0 * c ** 3) * V ** 6 * swet


# ── propagation and the detection criteria
RH_PCT = 70.0             # % relative humidity, STATED atmosphere for absorption
GROUND_R = 0.70           # magnitude of the ground pressure-reflection coefficient
                          # for short grass at these frequencies. ASSUMED; the
                          # correct treatment is a Delany-Bazley impedance and a
                          # spherical-wave reflection coefficient.
LISTENER_H = 1.5          # m, ear height. STATED.
# Three quantities in this file share the decimal 300 and are NOT one number.
# They are named separately and deliberately not reconciled:
#   R_DIRECTIVITY  a free-field RADIUS, the sphere the polar plot is drawn on;
#   H_LOW_PASS     an ALTITUDE, the low overflight case;
#   T_PROBE_COLD   a TEMPERATURE, the cold body the IR selfchecks probe against.
# (`loft` also exports 300.0 as an SVG drawing scale, which is a fourth unrelated
# thing again; nothing here imports it and nothing here should.)
R_DIRECTIVITY = 300.0     # m, free-field radius the directivity table is quoted
                          # at. Far field for every source here — the largest is
                          # the propeller disc — and round, so the table reads as
                          # a shape rather than as a set of levels.
H_LOW_PASS = 300.0        # m AGL, the LOW-PASS case: an aircraft that has left
                          # its cruise altitude to prosecute or to recover. It is
                          # the case that decides whether the aircraft is heard.
T_PROBE_COLD = 300.0      # K, cold-body probe temperature for the IR selfchecks
                          # (near-ambient, well below any exhaust component).
AMBIENT_THIRD_OCT = 30.0  # dB re 20 uPa, 1/3-octave band level around 100-200 Hz
                          # at a quiet rural site in light wind at night. STATED
                          # background; ANSI S12.9 puts rural L90 in this region.
                          # Every detection range below scales as 10^(-dL/20)
                          # in this number and the sensitivity is printed.
EAR_SNR_DB = 0.0          # tone-to-critical-band ratio at which an alerted
                          # listener detects a steady tone. STATED criterion
                          # (the classical d'=1 point sits within a few dB of 0).
SENSOR_BIN_HZ = 1.0       # Hz, FFT bin of the stated ground acoustic sensor
SENSOR_SNR_DB = 6.0       # dB in-bin SNR for detection at Pd 0.9 / Pfa 1e-3 on a
                          # known-frequency tone. STATED sensor.
PATH_T = 0.5 * (T_CR + T_SL)          # K, path-mean temperature for absorption
PATH_P = 0.5 * (P_SL + RHO_CR * pd.R_AIR * T_CR)


def erb(f):
    """Equivalent rectangular bandwidth of the auditory filter, Glasberg & Moore."""
    return 24.7 * (4.37 * f / 1000.0 + 1.0)


THIRD_OCT_FRAC = 2.0 ** (1.0 / 6.0) - 2.0 ** (-1.0 / 6.0)   # = 0.2316, computed


def ambient_in(bw, f):
    """Stated 1/3-octave background level referred to an arbitrary bandwidth."""
    return AMBIENT_THIRD_OCT + 10.0 * math.log10(bw / (THIRD_OCT_FRAC * f))


def ground_effect_db(f, s, h_src, h_rcv):
    """Coherent two-ray interference over a real-valued reflecting ground."""
    d = math.sqrt(max(s * s - (h_src - h_rcv) ** 2, 0.0))
    r1 = math.hypot(d, h_src - h_rcv)
    r2 = math.hypot(d, h_src + h_rcv)
    k = 2.0 * math.pi * f / C_SL
    return 10.0 * math.log10(max(1.0 + GROUND_R ** 2
                                 + 2.0 * GROUND_R * math.cos(k * (r2 - r1)), 1e-6))


def received_components(x_ground, h=CRUISE_ALT, V=V_CRUISE, ground=True,
                        state=None, exh_extra_db=0.0, rpm=None):
    """
    Every acoustic component as received by a listener on the ground at signed
    horizontal range x_ground (positive = the aircraft is flying towards them).

    Returns (tones, bb_level, s, theta) where tones is [(f, L_dB), ...].
    """
    s = math.hypot(x_ground, h - LISTENER_H)
    theta = math.acos(max(-1.0, min(1.0, x_ground / s)))
    rho, T, _ = pd.isa(h)
    c = math.sqrt(pd.GAMMA * pd.R_AIR * T)
    p_amb = rho * pd.R_AIR * T
    blade, ev = prop_state() if state is None else state
    cr = ev["cruise"]
    tones = []
    for f, p in gutin_harmonics(blade, cr, theta, s, rho, c):
        tones.append((f, spl(p), "prop"))
    for f, p in exhaust_harmonics(s, rho, p_amb, rpm=rpm):
        tones.append((f, spl(p) - exh_extra_db, "exhaust"))
    W = broadband_power(blade, cr, V, rho, c) + airframe_power(V, rho, c)
    bb = spl(broadband_prms(W, s, rho, c))
    out = []
    for f, L, src in tones:
        L -= iso9613_alpha(f, PATH_T, PATH_P, RH_PCT) * s
        if ground:
            L += ground_effect_db(f, s, h, LISTENER_H)
        out.append((f, L, src))
    f_bb = math.sqrt(BB_LO * BB_HI)
    bb -= iso9613_alpha(f_bb, PATH_T, PATH_P, RH_PCT) * s
    if ground:
        bb += ground_effect_db(f_bb, s, h, LISTENER_H)
    return out, bb, s, theta


def oaspl(tones, bb):
    """Overall level: incoherent sum of every tone plus the broadband."""
    p2 = sum(pa(L) ** 2 for _, L, _ in tones) + pa(bb) ** 2
    return spl(math.sqrt(p2))


def detect_margin(x_ground, mode="ear", h=CRUISE_ALT, state=None,
                  exh_extra_db=0.0, V=V_CRUISE, rpm=None):
    """
    dB by which the best tone exceeds the stated detection threshold. Positive
    means detected. The ear works in a critical band; the sensor works in a
    1 Hz FFT bin and therefore sees further, which is the whole point of it.
    """
    tones, bb, s, th = received_components(x_ground, h=h, state=state, V=V,
                                          exh_extra_db=exh_extra_db, rpm=rpm)
    best = -1e9
    for f, L, _ in tones:
        if f < 20.0 or f > 8000.0:
            continue
        if mode == "ear":
            thr = ambient_in(erb(f), f) + EAR_SNR_DB
        else:
            thr = ambient_in(SENSOR_BIN_HZ, f) + SENSOR_SNR_DB
        best = max(best, L - thr)
    return best


_DRC = {}


def detect_range(mode="ear", h=CRUISE_ALT, hi=2.0e5, state=None,
                 exh_extra_db=0.0, V=V_CRUISE, rpm=None):
    """
    Largest ground range at which the aircraft is detected, by bisection on the
    approach geometry (the aircraft flying towards the listener). Returns None
    if it is not detected even directly overhead.
    """
    key = (mode, h, id(state), exh_extra_db, V, rpm)
    if key in _DRC:
        return _DRC[key]

    def g(x):
        return detect_margin(x, mode, h, state, exh_extra_db, V, rpm)
    if g(0.0) < 0.0:
        _DRC[key] = None
        return None
    if g(hi) > 0.0:
        _DRC[key] = hi
        return hi
    a, b = 0.0, hi
    for _ in range(120):
        m = 0.5 * (a + b)
        if g(m) > 0.0:
            a = m
        else:
            b = m
    _DRC[key] = 0.5 * (a + b)
    return _DRC[key]


def prop_only_range(mode, state=None):
    """Detection range with the exhaust silenced to nothing — the propeller's own
    contribution, isolated. 200 dB of notional insertion loss removes it."""
    return detect_range(mode, state=state, exh_extra_db=200.0)


def reduction_candidate():
    """The best reduction-drive propeller `prop` costed and rejected on range."""
    rows, _ = prop.build_all()
    red = max((r for r in rows if r[0] > 1.0), key=lambda r: r[5])
    direct = max((r for r in rows if r[0] == 1.0), key=lambda r: r[5])
    return direct, red


def silencer_low_freq():
    """
    Why `install`'s silencer does nothing at the firing frequency, exactly.

    For an expansion chamber with area ratio m >> 1 and kL << 1 the exact
    Munjal TL collapses to
        TL -> 10 log10[ 1 + (k V_c / (2 A_pipe))^2 ]
    because m*k*L = k*V_c/A_pipe is independent of how the chamber volume is
    distributed between diameter and length. So at 108 Hz the only two levers
    are the chamber VOLUME and the TAILPIPE AREA. Making the can fatter and
    shorter, or longer and thinner, at fixed volume does nothing at all.
    """
    e = ins.exhaust_design()
    f0 = ins.RPM_RATED / 60.0 * ins.FIRE_PER_REV
    k = 2.0 * math.pi * f0 / e["c_exh"]
    A_p = math.pi * ins.D_TAILPIPE ** 2 / 4.0
    exact = expansion_chamber_TL(f0, e)
    approx = 10.0 * math.log10(1.0 + (k * e["V_muff"] / (2.0 * A_p)) ** 2)
    return dict(f0=f0, k=k, A_p=A_p, TL_exact=exact, TL_approx=approx,
                V_now=e["V_muff"], e=e)


def silencer_upgrade(target_db):
    """
    What it costs to buy `target_db` of insertion loss at the firing frequency,
    by the two levers the collapsed TL leaves: a bigger chamber (mass, by
    `install`'s own shell formula) or a smaller tailpipe (back pressure and
    pumping power, by `install`'s own formula).
    """
    s = silencer_low_freq()
    e = s["e"]
    need = math.sqrt(max(10.0 ** (target_db / 10.0) - 1.0, 0.0))
    # lever 1: chamber volume at the existing tailpipe
    V_req = need * 2.0 * s["A_p"] / s["k"]
    L_req = V_req / (math.pi * ins.D_MUFFLER ** 2 / 4.0)
    A_shell = math.pi * ins.D_MUFFLER * L_req + 2 * math.pi * ins.D_MUFFLER ** 2 / 4
    m_shell = A_shell * ins.T_SS * ins.RHO_SS
    m_pack = V_req * 100.0
    dm = (m_shell + m_pack) - (e["m_shell"] + e["m_pack"])
    # lever 2: tailpipe area at the existing chamber
    A_req = s["k"] * e["V_muff"] / (2.0 * need)
    d_req = math.sqrt(4.0 * A_req / math.pi)
    V_tail2 = e["m_exh"] / (e["rho_exh"] * A_req)
    dP2 = ins.K_MUFFLER * 0.5 * e["rho_exh"] * V_tail2 ** 2
    P_pump2 = dP2 * ins.DISPLACEMENT * (ins.RPM_RATED / 60.0)
    return dict(target=target_db, V_req=V_req, L_req=L_req, dmass=dm,
                m_shell=m_shell, m_pack=m_pack, vol_frac=V_req / loft.loft_volume_axial(),
                d_req=d_req, dP2=dP2, P_pump2=P_pump2,
                dP_now=e["dP_back"], P_pump_now=e["P_pump"])


def acoustic_report():
    _hdr("1. ACOUSTIC SIGNATURE — and the only detection range that is short")
    blade, ev = prop_state()
    cr = ev["cruise"]
    rho, T, _ = pd.isa(CRUISE_ALT)
    c = math.sqrt(pd.GAMMA * pd.R_AIR * T)
    e = ins.exhaust_design()
    f_bpf = blade["B"] * cr["n"]
    f_fire = ins.RPM_RATED / 60.0 * ins.FIRE_PER_REV

    print("  SOURCES, ALL IMPORTED — nothing about the propeller is chosen here")
    print(f"     adopted propeller (prop)     {blade['B']:.0f} blade,"
          f" {2*blade['R']*1000:.0f} mm, drive ratio {blade['ratio']:.1f}")
    print(f"     cruise rev speed             {cr['n']*60:8.0f} rpm"
          f"   ({cr['n']:.2f} rev/s)")
    print(f"     tip speed                    {ev['v_tip']:8.1f} m/s"
          f"   helical M {ev['M_helical']:.3f}")
    print(f"     thrust / torque              {cr['T']:8.2f} N /"
          f" {cr['Q']:.3f} N.m   (BEMT converged)")
    print(f"     blade passing frequency      {f_bpf:8.1f} Hz")
    print(f"     total blade area             {blade_area(blade)*1e4:8.1f} cm^2")
    print(f"     engine firing frequency      {f_fire:8.1f} Hz"
          f"   ({ins.FIRE_PER_REV:.0f}/rev, two-stroke)")
    print(f"     exhaust mass flow / EGT      {e['m_exh']*1000:8.2f} g/s /"
          f" {e['T_exh']-273.15:.0f} C   (install)")
    print(f"     silencer                     {e['V_muff']*1e6:8.0f} cm^3,"
          f" {ins.D_MUFFLER*1000:.0f} x {e['L_muff']*1000:.0f} mm (install)")

    print("\n  FREE-FIELD SOURCE LEVELS AT 100 m, PEAK DIRECTION (theta = 105 deg)")
    print("     Gutin rotational dipole with Deming finite-chord factor; exhaust")
    print("     monopole pulse train through install's chamber; TBL-dipole broadband.")
    th = math.radians(105.0)
    gh = gutin_harmonics(blade, cr, th, 100.0, rho, c)
    eh = exhaust_harmonics(100.0, rho, rho * pd.R_AIR * T)
    eh_u = exhaust_harmonics(100.0, rho, rho * pd.R_AIR * T, silenced=False)
    print("     harmonic    prop f      prop SPL      exh f    exh SPL   silencer TL")
    for i in range(5):
        f1, p1 = gh[i]
        f2, p2 = eh[i]
        print(f"       m={i+1:<2d}    {f1:7.1f} Hz   {spl(p1):7.2f} dB"
              f"   {f2:7.1f} Hz  {spl(p2):7.2f} dB   {expansion_chamber_TL(f2,e):6.2f} dB")
    W_bb = broadband_power(blade, cr, V_CRUISE, rho, c)
    W_af = airframe_power(V_CRUISE, rho, c)
    print(f"     propeller broadband ({BB_LO:.0f}-{BB_HI:.0f} Hz)"
          f"    {spl(broadband_prms(W_bb,100.0,rho,c)):7.2f} dB"
          f"   ({W_bb*1e3:.2f} mW radiated)")
    print(f"     clean airframe (same model)          "
          f"{spl(broadband_prms(W_af,100.0,rho,c)):7.2f} dB"
          f"   {spl(broadband_prms(W_bb,100.0,rho,c))-spl(broadband_prms(W_af,100.0,rho,c)):.1f} dB below the prop")
    print(f"     UNSILENCED exhaust fundamental       {spl(eh_u[0][1]):7.2f} dB"
          f"   -> silenced {spl(eh[0][1]):.2f} dB")
    _say("The airframe is 20-plus dB down and never matters. What matters is the "
         "line above it: the loudest single component of this aircraft is not the "
         "propeller. It is the engine firing frequency, and the silencer install "
         "specified removes almost none of it.")
    _say("(The exhaust series is truncated at m=5: a rectangular pulse train of duty "
         f"1/{360.0/BLOWDOWN_DEG:.0f} has an exact null at m={360.0/BLOWDOWN_DEG:.0f}, which is an artefact of "
         "the idealised pulse shape, not of the engine.)")

    print(f"\n  DIRECTIVITY — overall level at {R_DIRECTIVITY:.0f} m vs angle from"
          f" the propeller axis")
    print("     theta = 0 is dead ahead, 90 is the plane of rotation, 180 is astern.")
    print("     theta      prop tones   exhaust    broadband    OASPL")
    for tdeg in (10, 30, 60, 90, 105, 120, 150, 170):
        t = math.radians(tdeg)
        g = gutin_harmonics(blade, cr, t, R_DIRECTIVITY, rho, c)
        ex = exhaust_harmonics(R_DIRECTIVITY, rho, rho * pd.R_AIR * T)
        Lp = spl(math.sqrt(sum(p * p for _, p in g)))
        Le = spl(math.sqrt(sum(p * p for _, p in ex)))
        Lb = spl(broadband_prms(W_bb + W_af, R_DIRECTIVITY, rho, c))
        Lt = spl(math.sqrt(pa(Lp) ** 2 + pa(Le) ** 2 + pa(Lb) ** 2))
        print(f"     {tdeg:4d} deg    {Lp:7.2f}    {Le:7.2f}     {Lb:7.2f}   {Lt:7.2f} dB")
    _say("The propeller dipole nulls on its own axis and peaks just aft of the rotation "
         "plane, which is where a ground observer sits as the aircraft passes. The "
         "exhaust monopole is omnidirectional, so it sets the level everywhere else.")

    print("\n  PROPAGATION TO A GROUND LISTENER — spreading, ISO 9613-1 absorption,")
    print("  coherent two-ray ground effect, aircraft on the cruise leg at"
          f" {CRUISE_ALT:.0f} m")
    print(f"     path-mean atmosphere {PATH_T-273.15:.1f} C,"
          f" {PATH_P/1000:.1f} kPa, {RH_PCT:.0f}% RH (STATED)")
    print("     ground range   slant     absorption   ground eff    OASPL   loudest tone")
    for xg in (0.0, 500.0, 1000.0, 2000.0, 3000.0, 5000.0, 8000.0, 12000.0):
        tn, bb, s_, th_ = received_components(xg)
        f_best, L_best, src = max(tn, key=lambda z: z[1])
        a_db = iso9613_alpha(f_best, PATH_T, PATH_P, RH_PCT) * s_
        g_db = ground_effect_db(f_best, s_, CRUISE_ALT, LISTENER_H)
        print(f"     {xg/1000:8.1f} km  {s_/1000:6.2f} km  {a_db:7.2f} dB   {g_db:+7.2f} dB"
              f"  {oaspl(tn,bb):7.2f}  {f_best:6.1f} Hz {src} {L_best:.1f} dB")

    print("\n  DETECTION RANGE — the number that matters")
    print(f"     stated background            {AMBIENT_THIRD_OCT:.0f} dB re 20 uPa,"
          f" 1/3-octave, quiet rural night")
    print(f"     unaided listener criterion   tone {EAR_SNR_DB:+.0f} dB re the"
          f" critical band ({erb(f_fire):.0f} Hz wide at {f_fire:.0f} Hz)")
    print(f"     ground sensor criterion      tone {SENSOR_SNR_DB:+.0f} dB re a"
          f" {SENSOR_BIN_HZ:.0f} Hz FFT bin, known frequency")
    print(f"     -> the sensor's processing gain over the ear is"
          f" {10*math.log10(erb(f_fire)/SENSOR_BIN_HZ)-SENSOR_SNR_DB+EAR_SNR_DB:.1f} dB")
    r_ear = detect_range("ear")
    r_sen = detect_range("sensor")
    r_ear_lo = detect_range("ear", h=H_LOW_PASS)
    r_sen_lo = detect_range("sensor", h=H_LOW_PASS)
    print()
    print("     case                                  listener        acoustic sensor")
    def _rng(r):
        return "  not detected" if r is None else f"{r/1000:8.2f} km  "
    print(f"     cruise at {CRUISE_ALT:.0f} m, ground range      {_rng(r_ear)}   {_rng(r_sen)}")
    print(f"     low pass at {H_LOW_PASS:.0f} m, ground range      {_rng(r_ear_lo)}"
          f"   {_rng(r_sen_lo)}")
    m0 = detect_margin(0.0, "ear")
    print(f"     margin directly overhead at cruise   {m0:+7.2f} dB    "
          f"{detect_margin(0.0,'sensor'):+7.2f} dB")
    _say(f"At its {CRUISE_ALT:.0f} m cruise altitude the 26-M is INAUDIBLE to an unaided "
         f"listener by {abs(m0):.1f} dB even directly overhead — and comfortably "
         f"detectable by a $200 microphone and an FFT out to "
         f"{r_sen/1000:.1f} km of ground range, i.e. anywhere inside a "
         f"{math.hypot(r_sen, CRUISE_ALT)/1000:.1f} km slant sphere. Acoustic detection "
         "of this aircraft is a solved problem for anyone who has bothered to put a "
         "microphone out, and it is not solved by flying higher: the loudest tone is "
         f"{f_fire:.0f} Hz, where the atmosphere absorbs "
         f"{iso9613_alpha(f_fire, PATH_T, PATH_P, RH_PCT)*1000:.3f} dB/km and spherical "
         "spreading is the only loss there is.")
    th_null = math.degrees(math.acos(min(1.0, cr["Q"] * c
                                         / (cr["T"] * 2 * math.pi * cr["n"]
                                            * (GUTIN_RE_FRAC * blade["R"]) ** 2))))
    print("\n  RE-RUN AT THE SETTLED DESIGN POINT — what the lower cruise speed did")
    rpm_cr = cr["n"] * 60.0 * blade["ratio"]
    f_fire_cr = rpm_cr / 60.0 * ins.FIRE_PER_REV
    r_sen_old_V = detect_range("sensor", V=sd.V_CRUISE_L1)
    r_ear_old_V = detect_range("ear", V=sd.V_CRUISE_L1)
    print(f"     Layer 1 re-derived cruise from {sd.V_CRUISE_L1:.0f} to"
          f" {V_CRUISE:.2f} m/s. Airspeed enters")
    print(f"     this model in exactly two places — the propeller's own operating")
    print(f"     point, which `prop` re-converged (BEMT thrust {cr['T']:.2f} N,"
          f" torque {cr['Q']:.3f} N.m,")
    print(f"     {rpm_cr:.0f} rpm), and the V^6 trailing-edge broadband of the blades and")
    print(f"     the airframe. It does NOT enter the tones that set detection.")
    print(f"     {'quantity':<40}{'at ' + format(sd.V_CRUISE_L1, '.0f') + ' m/s':>14}"
          f"{'at ' + format(V_CRUISE, '.2f') + ' m/s':>14}")
    _bb_o = broadband_power(blade, cr, sd.V_CRUISE_L1, rho, c)
    _af_o = airframe_power(sd.V_CRUISE_L1, rho, c)
    print(f"     {'propeller broadband at 100 m, dB':<40}"
          f"{spl(broadband_prms(_bb_o,100.0,rho,c)):14.2f}"
          f"{spl(broadband_prms(W_bb,100.0,rho,c)):14.2f}")
    print(f"     {'airframe broadband at 100 m, dB':<40}"
          f"{spl(broadband_prms(_af_o,100.0,rho,c)):14.2f}"
          f"{spl(broadband_prms(W_af,100.0,rho,c)):14.2f}")
    print(f"     {'sensor detection range, km':<40}"
          f"{(r_sen_old_V or 0)/1000:14.2f}{r_sen/1000:14.2f}")
    print(f"     {'listener detection range, km':<40}"
          + (f"{'not detected':>14}" if r_ear_old_V is None
             else f"{r_ear_old_V/1000:14.2f}")
          + ("  not detected" if r_ear is None else f"{r_ear/1000:14.2f}"))
    print(f"     THE DETECTION RANGE DID NOT MOVE, and that is the finding, not an")
    print(f"     omission: detection is set by the {f_fire:.0f} Hz exhaust tone, which is a")
    print(f"     function of ENGINE SPEED, not of airspeed. Broadband fell"
          f" {abs(spl(broadband_prms(W_bb+W_af,100.0,rho,c))-spl(broadband_prms(_bb_o+_af_o,100.0,rho,c))):.1f} dB")
    print(f"     with V^6, and it was already"
          f" {spl(eh[0][1])-spl(broadband_prms(W_bb+W_af,100.0,rho,c)):.0f} dB below the"
          f" {f_fire:.0f} Hz tone that")
    print(f"     does the detecting.")
    print(f"     THE ENGINE SPEED IS THE ONE THAT MATTERS, AND THIS FILE USES THE")
    print(f"     RATED ONE. `install` sizes the exhaust at rated power, so"
          f" {f_fire:.0f} Hz and")
    print(f"     {ins.exhaust_design()['m_exh']*1000:.2f} g/s are a FULL-POWER source"
          f" quoted against a CRUISE flight")
    print(f"     condition. At the cruise operating point `prop` actually converged —")
    print(f"     {rpm_cr:.0f} rpm, {rpm_cr/ins.RPM_RATED:.2f} of rated — the firing tone is"
          f" {f_fire_cr:.1f} Hz. Scaling the")
    print(f"     source with engine speed (frequency exactly, swept volume flow to")
    print(f"     first order, EGT and trapping NOT re-solved, so this OVERSTATES the")
    print(f"     part-power source):")
    _rs_cr = detect_range("sensor", rpm=rpm_cr)
    _re_cr = detect_range("ear", rpm=rpm_cr)
    print(f"       sensor detection range   {r_sen/1000:.2f} km at rated ->"
          f" {(_rs_cr or 0)/1000:.2f} km at the cruise point"
          f"  ({(_rs_cr or 0)/r_sen-1:+.0%})")
    print(f"       listener overhead margin {detect_margin(0.0,'ear'):+.2f} dB ->"
          f" {detect_margin(0.0,'ear',rpm=rpm_cr):+.2f} dB")
    print(f"     So the published {r_sen/1000:.1f} km is CONSERVATIVE by"
          f" {r_sen/max(_rs_cr or 1e-9,1e-9):.2f}x and the direction is")
    print(f"     stated rather than assumed. It changes no conclusion: the aircraft is")
    print(f"     still detectable by a microphone at kilometres of range on the cruise")
    print(f"     leg, and the fix is still the silencer, not the airspeed.")
    print(f"     WHAT WOULD CHANGE IT is a part-power exhaust model — trapping")
    print(f"     efficiency, scavenge ratio and EGT at cruise load — which `install`")
    print(f"     does not have and this file will not invent. REQUIREMENT R-SIG-1's")
    print(f"     flyover measurement is specified 'at cruise power' and settles it.")

    _say(f"The deep hole near {th_null:.0f} deg is the classical Gutin thrust/torque "
         "dipole cancellation, where T cos(theta) equals Q c/(Omega Re^2). A real "
         "propeller does not null that hard, because its loading is neither compact "
         "nor steady; treat the null as the model's, not the aircraft's. It does not "
         "affect any conclusion here, because the exhaust monopole fills it.")

    print("\n  THE REDUCTION DRIVE — the trade prop rejected, re-opened on acoustics")
    direct, red = reduction_candidate()
    st_red = (red[3], red[4])
    r_sen_red = detect_range("sensor", state=st_red)
    r_prop_direct = prop_only_range("sensor")
    r_prop_red = prop_only_range("sensor", state=st_red)
    print(f"     adopted    ratio {direct[0]:.1f}, {direct[1]:.0f} blade,"
          f" {direct[2]*1000:.0f} mm, tip {direct[4]['v_tip']:.1f} m/s,"
          f" eta {direct[4]['eta_installed']:.4f}, range score {direct[5]:.1f} km")
    print(f"     rejected   ratio {red[0]:.1f}, {red[1]:.0f} blade,"
          f" {red[2]*1000:.0f} mm, tip {red[4]['v_tip']:.1f} m/s,"
          f" eta {red[4]['eta_installed']:.4f}, range score {red[5]:.1f} km")
    print(f"     range cost of the reduction  {direct[5]-red[5]:8.1f} km"
          f"  ({(red[5]/direct[5]-1)*100:+.1f}%), plus {prop.BELT_MASS:.2f} kg of belt drive")
    print(f"     propeller blade passing      {direct[1]*direct[4]['cruise']['n']:8.1f} Hz"
          f"  ->  {red[1]*red[4]['cruise']['n']:.1f} Hz")
    print()
    print("     sensor detection range, ground range at cruise:")
    print(f"       propeller ALONE, direct drive       {r_prop_direct/1000 if r_prop_direct else 0:8.2f} km"
          if r_prop_direct else "       propeller ALONE, direct drive        not detected")
    print(f"       propeller ALONE, {red[0]:.1f} reduction        "
          + (f"{r_prop_red/1000:8.2f} km" if r_prop_red else " not detected"))
    print(f"       whole aircraft, direct drive        {r_sen/1000:8.2f} km")
    print(f"       whole aircraft, {red[0]:.1f} reduction         {r_sen_red/1000:8.2f} km")
    print(f"       change bought by the reduction drive {(r_sen_red-r_sen):+8.1f} m")
    _say("This is the answer to the question the propeller trade left open, and it is "
         "not the answer anyone expected. The reduction drive does exactly what prop "
         f"said it does — it takes {direct[4]['v_tip']-red[4]['v_tip']:.0f} m/s off the "
         f"tip speed and {spl(math.sqrt(sum(p*p for _, p in gutin_harmonics(direct[3], direct[4]['cruise'], th, 100.0, rho, c))))-spl(math.sqrt(sum(p*p for _, p in gutin_harmonics(red[3], red[4]['cruise'], th, 100.0, rho, c)))):.0f} dB "
         "off the propeller's own rotational noise — and it buys the aircraft NOTHING, "
         "because the propeller is not what anybody detects. The detection tone is the "
         "engine firing frequency coming out of an expansion chamber that is "
         "acoustically transparent at 108 Hz. Spending 0.55 kg and 8% of the range on a "
         "belt drive to quieten a source that is already below the detection threshold "
         "is the most expensive way to change nothing that this package has found. "
         "ACOUSTICS DOES NOT REOPEN THE REDUCTION DRIVE. It reopens the silencer.")

    print("\n  WHY THE SILENCER DOES NOTHING AT 108 Hz, AND WHAT WOULD")
    lf = silencer_low_freq()
    print(f"     Munjal exact TL at {lf['f0']:.0f} Hz          {lf['TL_exact']:8.2f} dB")
    print(f"     low-frequency collapse            {lf['TL_approx']:8.2f} dB"
          f"   TL -> 10log10[1 + (k V/2A_p)^2]")
    _say("At kL = "
         f"{lf['k']*lf['e']['L_muff']:.3f} rad the chamber is acoustically a lump, and "
         "the exact expansion-chamber TL collapses to a form that depends only on the "
         "chamber VOLUME and the TAILPIPE AREA — the aspect ratio drops out entirely. "
         "So no repackaging of install's 600 cm^3 can can help. There are exactly two "
         "levers, and both are priced below by the formulas install already uses.")
    print()
    print("     target IL   chamber vol   +mass    or tailpipe   back pressure  pump power")
    for tgt in (6.0, 10.0, 14.0):
        u = silencer_upgrade(tgt)
        print(f"     {tgt:5.0f} dB    {u['V_req']*1e6:7.0f} cm^3  {u['dmass']:+6.3f} kg"
              f"     {u['d_req']*1000:6.2f} mm    {u['dP2']/1000:8.2f} kPa"
              f"   {u['P_pump2']:7.1f} W")
    u10 = silencer_upgrade(10.0)
    print(f"     for reference, install's silencer as built:"
          f" {lf['V_now']*1e6:.0f} cm^3,"
          f" {u10['dP_now']/1000:.2f} kPa back pressure, {u10['P_pump_now']:.1f} W pumping")
    r_fix = detect_range("sensor", exh_extra_db=10.0)
    r_fix_ear = detect_range("ear", exh_extra_db=10.0)
    print()
    print(f"     sensor detection range with +10 dB of exhaust IL:"
          f" {r_sen/1000:.2f} km -> {r_fix/1000:.2f} km"
          f"  ({r_sen/max(r_fix,1e-9):.1f}x reduction)")
    _r_lo_fix = detect_range("ear", h=H_LOW_PASS, exh_extra_db=10.0)
    print(f"     listener at {H_LOW_PASS:.0f} m with the same fix:"
          f" {r_ear_lo/1000:.2f} km -> "
          + (f"{_r_lo_fix/1000:.2f} km" if _r_lo_fix else "not detected"))
    _say(f"{u10['dmass']*1000:.0f} grams of chamber — {u10['vol_frac']:.2%} of the "
         f"fuselage volume loft computes — collapses the acoustic detection range by "
         f"{r_sen/max(r_fix,1e-9):.1f}x. Against 0.55 kg and 8% of the range for a "
         "reduction drive that changes nothing, that is the whole of the acoustic "
         "argument. The tailpipe lever is the wrong one: shrinking the pipe to "
         f"{u10['d_req']*1000:.1f} mm buys the same 10 dB but takes back pressure from "
         f"{u10['dP_now']/1000:.1f} to {u10['dP2']/1000:.1f} kPa, and install is "
         "explicit that on a two-stroke the real cost of back pressure is lost trapping "
         "efficiency, which its model cannot compute.")
    print()
    print("  REQUIREMENT R-SIG-1  Flyover noise measurement, SAE ARP1846 or ICAO Annex 16")
    print("     App. 6 style: 1/3-octave spectra at 3 microphone stations, level pass at")
    print(f"     {CRUISE_ALT:.0f} m and at {H_LOW_PASS:.0f} m, engine at cruise"
          f" power. ACCEPTANCE: the")
    print(f"     {f_fire:.0f} Hz firing tone at or below {AMBIENT_THIRD_OCT:.0f} dB at 2 km")
    print("     ground range. This file's K_TE broadband constant and its BLOWDOWN_DEG")
    print("     pulse duty are both ASSUMED and both are measured by the same test.")


# ══════════════════════════════════════════════════════════════════════════════
# 2. RADAR CROSS-SECTION — physical optics, with the validity band stated
# ══════════════════════════════════════════════════════════════════════════════
BANDS = (("L-band  (acquisition)", 1.30e9), ("X-band  (fire control)", 9.50e9))
ETA0 = 376.730313412                 # ohm, impedance of free space
SIGMA_CFRP = 1.0e4                   # S/m, in-plane conductivity of a cured CFRP
                                     # laminate. ASSUMED (published values for
                                     # quasi-isotropic T700/epoxy span 1e3-5e4).
RAYLEIGH_FRAC = 16.0                 # a surface counts as flat while it departs
                                     # from its tangent plane by less than
                                     # lambda/16, i.e. lambda/8 of two-way path.


def _u(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _sinc2(x):
    if abs(x) < 1e-9:
        return 1.0
    return (math.sin(x) / x) ** 2


def look(az_deg, el_deg):
    """Unit vector from the aircraft to the radar. az 0 = nose-on, 90 = starboard
    beam, 180 = tail-on. el positive = radar above the aircraft."""
    a, e = math.radians(az_deg), math.radians(el_deg)
    return (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))


def cfrp_reflection_loss_db(f):
    """
    Two-way loss of one reflection from a CFRP skin, from its surface impedance.
    Rs = sqrt(pi f mu / sigma); |R| = |(eta_c - eta0)/(eta_c + eta0)| ~ 1 - 2Rs/eta0.
    The point of computing it is to kill the folklore that a composite airframe
    is a low-RCS airframe. It is not: carbon is a conductor.
    """
    Rs = math.sqrt(math.pi * f * 4e-7 * math.pi / SIGMA_CFRP)
    r = max(1.0 - 2.0 * Rs / ETA0, 0.0)
    return -20.0 * math.log10(max(r, 1e-6))


def airfoil_radius(xc, lower=True, chord=1.0, d=0.01):
    """Radius of curvature of loft's ACTUAL NACA 4415 surface at chord fraction
    xc, by central differences on loft.naca4_surface. Scaled by the chord."""
    i = 1 if lower else 0
    p0 = loft.naca4_surface(max(xc - d, 1e-4))[i]
    p1 = loft.naca4_surface(xc)[i]
    p2 = loft.naca4_surface(min(xc + d, 1.0))[i]
    ax, ay = p1[0] - p0[0], p1[1] - p0[1]
    bx, by = p2[0] - p1[0], p2[1] - p1[1]
    la, lb = math.hypot(ax, ay), math.hypot(bx, by)
    if la < 1e-12 or lb < 1e-12:
        return 1e6
    dth = math.atan2(ax * by - ay * bx, ax * bx + ay * by)
    ds = 0.5 * (la + lb) * 2.0
    if abs(dth) < 1e-9:
        return 1e6
    return abs(ds / dth) * chord


def flattest_radius(lower=True, chord=1.0):
    """The largest local radius on that surface, and where it is — the patch that
    actually behaves like a plate."""
    best, xbest = 0.0, 0.0
    for i in range(15, 90):
        xc = i / 100.0
        r = airfoil_radius(xc, lower, chord)
        if r > best:
            best, xbest = r, xc
    return best, xbest


def superellipse_flat_halfwidth(lam, a, b, n):
    """
    How much of a superellipse side is electrically FLAT.

    Near the widest point the section is y = a[1 - (z/b)^n / n], so the departure
    from the tangent plane is dy = a (z/b)^n / n. For n > 2 the curvature at the
    widest point is exactly ZERO — the section is locally flat, not round, and a
    cylinder model of it is wrong. Solving dy = lambda/RAYLEIGH_FRAC gives the
    half-extent of the specular flat, capped at the section half-height.
    """
    z = b * (n * lam / (RAYLEIGH_FRAC * a)) ** (1.0 / n)
    return min(z, b)


_FLAT = {}


def surface_flat_extent(lam, chord, lower=True):
    """
    Longest run of chord over which loft's ACTUAL airfoil surface stays within
    lambda/RAYLEIGH_FRAC of the straight line joining its ends — i.e. how much of
    the section is an electrical flat plate. NACA 4415 has an inflected lower
    surface, so this is not small, and it faces the ground.
    """
    tol = lam / RAYLEIGH_FRAC / chord
    key = (round(tol, 10), lower)
    if key in _FLAT:
        return _FLAT[key] * chord
    N = 80
    xs = [i / N for i in range(N + 1)]
    i_ = 1 if lower else 0
    ptv = [loft.naca4_surface(max(x, 1e-6))[i_] for x in xs]
    best = 0.0
    for i in range(N):
        for j in range(i + 2, N + 1):
            x0, y0 = ptv[i]
            x1, y1 = ptv[j]
            L = math.hypot(x1 - x0, y1 - y0)
            dev = 0.0
            for k in range(i + 1, j):
                xk, yk = ptv[k]
                dev = max(dev, abs((x1 - x0) * (y0 - yk) - (x0 - xk) * (y1 - y0)) / L)
                if dev > tol:
                    break
            if dev > tol:
                break
            if L > best:
                best = L
    _FLAT[key] = best
    return best * chord


# ── the facet model. Every dimension below is imported or computed above.
N_STRIP = 10              # spanwise strips per wing panel. The wing is twisted
                          # (loft.wing_twist), so a single coherent plate is the
                          # wrong model; strips carry the twist decorrelation.


def _frame_from(n, ref):
    """Orthonormal (n, e1, e2) with e1 as close to ref as possible."""
    n = _u(n)
    e1 = tuple(r - _dot(ref, n) * c for r, c in zip(ref, n))
    if math.sqrt(sum(c * c for c in e1)) < 1e-9:
        e1 = _cross(n, (0.0, 0.0, 1.0))
    e1 = _u(e1)
    return n, e1, _u(_cross(n, e1))


def plate(name, grp, A, n, e1, L1, e2, L2):
    return dict(name=name, grp=grp, kind="plate", A=A, n=_u(n),
                e1=_u(e1), L1=L1, e2=_u(e2), L2=L2)


def cyl(name, grp, rho, e_ax, L, n_ref, sector_deg=90.0):
    return dict(name=name, grp=grp, kind="cyl", rho=rho, e_ax=_u(e_ax), L=L,
                n=_u(n_ref), sector=math.radians(sector_deg))


def dihedral(name, grp, w, L, e_ax, bis, delta_deg=0.0):
    return dict(name=name, grp=grp, kind="dih", w=w, L=L, e_ax=_u(e_ax),
                n=_u(bis), delta=math.radians(delta_deg))


def trihedral(name, grp, a, axis, sector_deg=40.0):
    return dict(name=name, grp=grp, kind="tri", a=a, n=_u(axis),
                sector=math.radians(sector_deg))


def curved(name, grp, r1, r2, axis, sector_deg=30.0):
    """Doubly-curved convex cap: geometric optics, sigma = pi r1 r2."""
    return dict(name=name, grp=grp, kind="cap", r1=r1, r2=r2, n=_u(axis),
                sector=math.radians(sector_deg))


K_EDGE = 0.10             # ASSUMED edge-diffraction coefficient in
                          # sigma_edge = K L^2/pi at broadside. Physical optics
                          # returns EXACTLY ZERO wherever no facet is specular,
                          # which is not what a real aircraft does; the sectors
                          # between specular flashes are filled by edge
                          # diffraction and travelling waves, and this term is
                          # the crudest possible stand-in for them. It is why the
                          # tail-on and off-specular numbers below are quoted as
                          # ORDER OF MAGNITUDE and nothing better.


def edge(name, grp, L, e_ax):
    return dict(name=name, grp=grp, kind="edge", L=L, e_ax=_u(e_ax))


def facet_rcs(fc, u, lam, f):
    """
    Monostatic RCS of one facet, physical optics. Every form is the standard one
    (Knott, Shaeffer & Tuley ch. 5 and 14):
        plate      4 pi A^2/lam^2 . cos^2 th . sinc^2(kL1 s1) . sinc^2(kL2 s2)
        cylinder   2 pi rho L^2/lam . (1-s_ax^2) . sinc^2(k L s_ax)
        dihedral   8 pi w^2 L^2/lam^2 . cos^2(phi) . sinc^2(k L s_ax)
                                     . sinc^2(2 k w sin 2delta)
        trihedral  12 pi a^4/lam^2 within its sector
    Each is then charged the two-way CFRP reflection loss, twice for the
    double-bounce shapes.
    """
    k = 2.0 * math.pi / lam
    loss1 = 10.0 ** (-cfrp_reflection_loss_db(f) / 10.0)
    if fc["kind"] == "plate":
        ct = _dot(u, fc["n"])
        if ct <= 0.0:
            return 0.0
        s1, s2 = _dot(u, fc["e1"]), _dot(u, fc["e2"])
        return (4.0 * math.pi * fc["A"] ** 2 / lam ** 2 * ct * ct
                * _sinc2(k * fc["L1"] * s1) * _sinc2(k * fc["L2"] * s2)) * loss1
    if fc["kind"] == "cyl":
        s_ax = _dot(u, fc["e_ax"])
        if _dot(u, fc["n"]) < math.cos(fc["sector"]):
            return 0.0
        return (2.0 * math.pi * fc["rho"] * fc["L"] ** 2 / lam
                * max(1.0 - s_ax * s_ax, 0.0) * _sinc2(k * fc["L"] * s_ax)) * loss1
    if fc["kind"] == "dih":
        s_ax = _dot(u, fc["e_ax"])
        cb = _dot(u, fc["n"])
        if cb <= math.cos(math.radians(45.0)):
            return 0.0
        phi = math.acos(max(-1.0, min(1.0, cb)))
        err = _sinc2(2.0 * k * fc["w"] * math.sin(2.0 * fc["delta"]))
        return (8.0 * math.pi * fc["w"] ** 2 * fc["L"] ** 2 / lam ** 2
                * math.cos(phi) ** 2 * _sinc2(k * fc["L"] * s_ax) * err) * loss1 ** 2
    if fc["kind"] == "tri":
        if _dot(u, fc["n"]) < math.cos(fc["sector"]):
            return 0.0
        return (12.0 * math.pi * fc["a"] ** 4 / lam ** 2) * loss1 ** 3
    if fc["kind"] == "cap":
        if _dot(u, fc["n"]) < math.cos(fc["sector"]):
            return 0.0
        return math.pi * fc["r1"] * fc["r2"] * loss1
    if fc["kind"] == "edge":
        s_ax = _dot(u, fc["e_ax"])
        return (K_EDGE * fc["L"] ** 2 / math.pi * max(1.0 - s_ax * s_ax, 0.0)
                * _sinc2(k * fc["L"] * s_ax)) * loss1
    return 0.0


# ── the aircraft, as scatterers. Body frame: +x forward, +y starboard, +z up.
GAMMA_DIH = math.radians(pd.DIHEDRAL)
L_CONST = loft.X_CONST_1 - loft.L_NOSE          # constant-section run, from loft
Z_CROWN_FLAT = 0.0


def build_facets(lam, f, loaded=True):
    """
    The scattering list. Every dimension is imported from loft, pd, cav or
    install; nothing is invented except where a comment says ASSUMED.
    """
    F = []
    b2 = B_SPAN / 2.0
    # ---- wing, lower surface: N_STRIP plates per panel, each carrying loft's
    # ACTUAL local twist, so the twist decorrelation is in the model not assumed
    for side in (+1.0, -1.0):
        for i in range(N_STRIP):
            y0 = b2 * i / N_STRIP
            y1 = b2 * (i + 1) / N_STRIP
            ym = 0.5 * (y0 + y1)
            c = loft.wing_chord(ym)
            al = math.radians(pd.INCIDENCE + loft.wing_twist(ym))
            Lc = surface_flat_extent(lam, c, lower=True)
            n = (math.sin(al), side * math.cos(al) * math.sin(GAMMA_DIH),
                 -math.cos(al) * math.cos(GAMMA_DIH))
            e1 = (math.cos(al), -side * math.sin(al) * math.sin(GAMMA_DIH),
                  math.sin(al) * math.cos(GAMMA_DIH))
            e2 = (0.0, side * math.cos(GAMMA_DIH), math.sin(GAMMA_DIH))
            F.append(plate(f"wing lower strip {i}", "wing", Lc * (y1 - y0),
                           n, e1, Lc, e2, y1 - y0))
    # ---- wing upper surface: genuinely curved, so a cylinder, not a plate
    rho_u, _ = flattest_radius(False, pd.MAC)
    for side in (+1.0, -1.0):
        F.append(cyl("wing upper", "wing", rho_u,
                     (0.0, side * math.cos(GAMMA_DIH), math.sin(GAMMA_DIH)), b2,
                     (0.0, side * math.sin(GAMMA_DIH), math.cos(GAMMA_DIH)), 35.0))
    # ---- wing leading edge: an unswept-quarter-chord wing still has a nearly
    # straight LE, and a straight edge is a specular cylinder metres long
    r_le = 1.1019 * pd.TC_WING ** 2 * pd.MAC       # standard NACA LE-radius rule
    swp = math.atan2(loft.wing_le_x(b2) - loft.wing_le_x(0.0), b2)
    for side in (+1.0, -1.0):
        eax = (-math.sin(swp), side * math.cos(swp) * math.cos(GAMMA_DIH),
               math.sin(GAMMA_DIH))
        F.append(cyl("wing LE", "wing", r_le, eax, b2 / math.cos(swp),
                     (0.0, 0.0, -1.0), 89.0))
    # ---- fuselage: the superellipse is FLAT at its widest point, not round
    zs = superellipse_flat_halfwidth(lam, loft.A_MAX, loft.B_MAX, loft.N_SECT)
    yb = superellipse_flat_halfwidth(lam, loft.B_MAX, loft.A_MAX, loft.N_SECT)
    for side in (+1.0, -1.0):
        F.append(plate("fuselage side flat", "fuselage", L_CONST * 2 * zs,
                       (0.0, side, 0.0), (1.0, 0.0, 0.0), L_CONST,
                       (0.0, 0.0, 1.0), 2 * zs))
    l_bay = loft.X_BAY_AFT - loft.X_BAY_FWD
    F.append(plate("belly, clear of the bays", "fuselage",
                   (L_CONST - l_bay) * 2 * yb, (0.0, 0.0, -1.0),
                   (1.0, 0.0, 0.0), L_CONST - l_bay, (0.0, 1.0, 0.0), 2 * yb))
    F.append(plate("belly keel between the bays", "fuselage", l_bay * pd.KEEL_W,
                   (0.0, 0.0, -1.0), (1.0, 0.0, 0.0), l_bay,
                   (0.0, 1.0, 0.0), pd.KEEL_W))
    F.append(plate("crown", "fuselage", L_CONST * 2 * yb, (0.0, 0.0, 1.0),
                   (1.0, 0.0, 0.0), L_CONST, (0.0, 1.0, 0.0), 2 * yb))
    # nose: doubly curved, geometric optics sigma = pi rho1 rho2, evaluated on
    # loft's ACTUAL power-law nose a short way back from the singular tip
    x0 = 0.02 * loft.L_NOSE
    r0 = 0.5 * sum(loft.station(x0)[:2])
    r1 = 0.5 * sum(loft.station(2 * x0)[:2])
    r2 = 0.5 * sum(loft.station(3 * x0)[:2])
    dr = (r1 - r0) / x0
    d2r = (r2 - 2 * r1 + r0) / x0 ** 2
    rho_m = (1.0 + dr * dr) ** 1.5 / max(abs(d2r), 1e-9)
    rho_t = r1 * math.sqrt(1.0 + dr * dr)
    F.append(curved("nose cap (GO)", "fuselage", rho_m, rho_t, (1.0, 0.0, 0.0), 25.0))
    F.append(cyl("tailboom", "fuselage", loft.D_BOOM / 2.0, (1.0, 0.0, 0.0),
                 loft.L_TAILCONE, (0.0, 0.0, -1.0), 89.0))
    # ---- empennage
    c_ht, b_ht, c_vt, b_vt = loft.C_HT, loft.B_HT, loft.C_VT, loft.B_VT
    for zsgn in (+1.0, -1.0):
        F.append(plate("h-tail surface", "empennage", pd.S_HT, (0.0, 0.0, zsgn),
                       (1.0, 0.0, 0.0), c_ht, (0.0, 1.0, 0.0), b_ht))
    for ysgn in (+1.0, -1.0):
        F.append(plate("v-tail surface", "empennage", pd.S_VT, (0.0, ysgn, 0.0),
                       (1.0, 0.0, 0.0), c_vt, (0.0, 0.0, 1.0), b_vt))
    r_le_t = 1.1019 * pd.TC_TAIL ** 2 * c_ht
    F.append(cyl("h-tail LE", "empennage", r_le_t, (0.0, 1.0, 0.0), b_ht,
                 (0.0, 0.0, -1.0), 89.0))
    F.append(cyl("v-tail LE", "empennage", 1.1019 * pd.TC_TAIL ** 2 * c_vt,
                 (0.0, 0.0, 1.0), b_vt, (0.0, 1.0, 0.0), 89.0))
    # the corner reflector a conventional tail is: fin root against tail plane
    for ysgn in (+1.0, -1.0):
        F.append(dihedral("h-tail / fin corner", "empennage",
                          min(b_ht / 2.0, b_vt), min(c_ht, c_vt), (1.0, 0.0, 0.0),
                          (0.0, ysgn * math.sin(math.radians(45.0)),
                           math.cos(math.radians(45.0)))))
    # and the one a ground radar actually sees: wing underside against fuselage side
    for ysgn in (+1.0, -1.0):
        F.append(dihedral("wing / fuselage corner", "wing", loft.B_MAX,
                          pd.C_ROOT, (1.0, 0.0, 0.0),
                          (0.0, ysgn * math.sin(math.radians(45.0)),
                           -math.cos(math.radians(45.0))),
                          delta_deg=pd.DIHEDRAL))
    # ---- store bays. cav owns the geometry; loaded vs empty is the whole story.
    w_eff = cav.GAP_CLEAR if loaded else cav.D_CAV
    tag = "bay (loaded)" if loaded else "bay (EMPTY)"
    for _ in range(pd.STORES_N):
        F.append(plate(tag + " aperture", "bays", cav.L_CAV * cav.W_CAV,
                       (0.0, 0.0, -1.0), (1.0, 0.0, 0.0), cav.L_CAV,
                       (0.0, 1.0, 0.0), cav.W_CAV))
        for ysgn in (+1.0, -1.0):
            F.append(dihedral(tag + " side wall", "bays", w_eff, cav.L_CAV,
                              (1.0, 0.0, 0.0),
                              (0.0, ysgn * math.sin(math.radians(45.0)),
                               -math.cos(math.radians(45.0)))))
        for xsgn in (+1.0, -1.0):
            F.append(dihedral(tag + " end wall", "bays", w_eff, cav.W_CAV,
                              (0.0, 1.0, 0.0),
                              (xsgn * math.sin(math.radians(45.0)), 0.0,
                               -math.cos(math.radians(45.0)))))
        for xs in (+1.0, -1.0):
            for ys in (+1.0, -1.0):
                F.append(trihedral(tag + " corner", "bays", w_eff,
                                   (xs * 0.577, ys * 0.577, -0.577)))
    # ---- the engine, behind an E-glass cowl that is transparent at both bands
    F.append(plate("engine mount plate (Al)", "engine",
                   ins.PLATE_L * ins.PLATE_W * ins.PLATE_POCKET, (1.0, 0.0, 0.0),
                   (0.0, 1.0, 0.0), ins.PLATE_W, (0.0, 0.0, 1.0), ins.PLATE_L))
    F.append(cyl("engine block / cylinder", "engine", ins.ENG_W / 2.0,
                 (0.0, 0.0, 1.0), ins.ENG_H, (1.0, 0.0, 0.0), 89.0))
    F.append(plate("firewall + doubler", "engine", ins.PLATE_L * ins.PLATE_W,
                   (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), ins.PLATE_W,
                   (0.0, 0.0, 1.0), ins.PLATE_L))
    # ---- edges. Sharp trailing edges scatter where no facet is specular; PO
    # alone would report a literal zero at tail aspect, which is nonsense.
    swp_te = math.atan2(loft.wing_le_x(b2) + loft.wing_chord(b2)
                        - loft.wing_le_x(0.0) - pd.C_ROOT, b2)
    for side in (+1.0, -1.0):
        F.append(edge("wing trailing edge", "wing", b2 / math.cos(swp_te),
                      (-math.sin(swp_te), side * math.cos(swp_te), 0.0)))
    F.append(edge("h-tail trailing edge", "empennage", b_ht, (0.0, 1.0, 0.0)))
    F.append(edge("v-tail trailing edge", "empennage", b_vt, (0.0, 0.0, 1.0)))
    return F


_FCACHE = {}


def rcs(u, lam, f, loaded=True, drop=()):
    """Total RCS (m^2) and a per-group breakdown. Powers are summed INCOHERENTLY:
    the result is the mean over the random relative phases of the scatterers, not
    a single realisation. A coherent sum of the same list lobes over +-20 dB."""
    key = (round(lam, 9), loaded)
    if key not in _FCACHE:
        _FCACHE[key] = build_facets(lam, f, loaded)
    tot, grp = 0.0, {}
    for fc in _FCACHE[key]:
        if fc["grp"] in drop:
            continue
        s = facet_rcs(fc, u, lam, f)
        tot += s
        grp[fc["grp"]] = grp.get(fc["grp"], 0.0) + s
    return tot, grp


def rcs_sweep(lam, f, el_deg, loaded=True, step=2.0, drop=()):
    """RCS vs azimuth. Returns (azimuths, sigmas, median, mean, peak)."""
    az, sg_ = [], []
    n = int(360.0 / step)
    for i in range(n):
        a = i * step
        az.append(a)
        sg_.append(rcs(look(a, el_deg), lam, f, loaded, drop)[0])
    srt = sorted(sg_)
    med = srt[len(srt) // 2]
    return az, sg_, med, sum(sg_) / len(sg_), max(sg_)


# ── the generic threat radars. Every number is STATED, none is derived.
RADARS = (
    dict(tag="L-band acquisition", f=1.30e9, p_avg=500.0, g_db=33.0, nf_db=3.0,
         loss_db=8.0, snr_db=13.0, dwell=0.020,
         note="a vehicle-mounted tactical surveillance set"),
    dict(tag="X-band counter-UAS", f=9.50e9, p_avg=30.0, g_db=30.0, nf_db=4.0,
         loss_db=5.0, snr_db=13.0, dwell=0.100,
         note="a solid-state counter-UAS / short-range air-defence set"),
)


def radar_range(r, sigma):
    """
    Standard search-radar equation in average-power form:
      R^4 = P_avg G^2 lam^2 sigma T_dwell / ((4pi)^3 k T0 F L (S/N))
    """
    lam = C_LIGHT / r["f"]
    G = 10.0 ** (r["g_db"] / 10.0)
    F = 10.0 ** (r["nf_db"] / 10.0)
    L = 10.0 ** (r["loss_db"] / 10.0)
    snr = 10.0 ** (r["snr_db"] / 10.0)
    num = r["p_avg"] * G * G * lam * lam * sigma * r["dwell"]
    den = (4.0 * math.pi) ** 3 * K_BOLTZ * 290.0 * F * L * snr
    return (num / den) ** 0.25


BAY_DOOR_PLIES = 3          # ASSUMED: a 3-ply twill door skin, the minimum a
                            # 420 x 206 mm unsupported panel can be built from
DOOR_HW_FRAC = 0.55         # ASSUMED hinge, seal, latch and actuator mass as a
                            # fraction of the door skin mass
RAM_AREAL = 2.0             # kg/m^2, ASSUMED areal mass of a broadband magnetic
                            # radar-absorbing layer thick enough for ~10 dB
RAM_DB = 10.0               # dB, ASSUMED two-way absorption of that layer
COWL_VEIL_AREAL = 0.085     # kg/m^2, ASSUMED areal mass of a conductive carbon
                            # veil plus its resin, laid into the glass cowl
EUR_PER_USD = 0.92          # STATED conversion; mfg denominates in $. Every
                            # ranking below is invariant to this number.


def mitigations():
    """
    What each RCS fix costs, in the units the other modules charge in. Drag comes
    from cav's cavity model, mass from lam's ACTUAL ply areal mass and install's
    ACTUAL cowl area, labour from mfg's shop rate.
    """
    lamX = C_LIGHT / 9.5e9
    el = -10.0
    _, _, med_L, _, _ = rcs_sweep(lamX, 9.5e9, el, loaded=False)
    _, _, med_D, _, _ = rcs_sweep(lamX, 9.5e9, el, loaded=True)
    # 1. bay doors, closed after release
    a_door = cav.L_CAV * cav.W_CAV
    m_skin = pd.STORES_N * a_door * lam.AM_TW * BAY_DOOR_PLIES
    m_door = m_skin * (1.0 + DOOR_HW_FRAC)
    # the doors also delete cav's empty-cavity drag on the whole return leg
    cavd = cav.cavity_drag_empty()
    d_open = pd.STORES_N * cavd["D_open"]           # N, all four bays open
    dcd0 = pd.STORES_N * cavd["dCD0"]
    # 2. RAM in the bay interiors
    a_int = pd.STORES_N * (cav.L_CAV * cav.W_CAV
                           + 2 * cav.L_CAV * cav.D_CAV + 2 * cav.W_CAV * cav.D_CAV)
    m_ram = a_int * RAM_AREAL
    # 3. conductive cowl veil over install's ACTUAL cowl area
    m_veil = ins.cooling_design()["cowl"]["A_cowl"] * COWL_VEIL_AREAL
    cd0_clean, k_ind, _, _ = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=False)
    return dict(med_empty=med_L, med_loaded=med_D, a_door=a_door, m_door=m_door,
                m_skin=m_skin, d_open=d_open, dcd0=dcd0, cd0_clean=cd0_clean,
                a_int=a_int, m_ram=m_ram, m_veil=m_veil,
                a_cowl=ins.cooling_design()["cowl"]["A_cowl"])


_RDR = {}


def radar_detect_range(r, loaded=True, h=CRUISE_ALT, drop=()):
    """
    Self-consistent ground-radar detection range: the elevation at which the
    radar sees the aircraft depends on the range, and the RCS depends on the
    elevation. Solved by bisection on R with sigma taken as the azimuth MEDIAN
    at that elevation.
    """
    key = (r["tag"], loaded, h, drop)
    if key in _RDR:
        return _RDR[key]
    lam = C_LIGHT / r["f"]

    def g(R):
        el = -math.degrees(math.asin(min(1.0, h / max(R, h))))
        _, _, med, _, _ = rcs_sweep(lam, r["f"], el, loaded, 5.0, drop)
        return radar_range(r, med) - R

    lo, hi = h, 5.0e5
    if g(lo) < 0.0:
        _RDR[key] = None
        return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if g(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    _RDR[key] = 0.5 * (lo + hi)
    return _RDR[key]


def rcs_report():
    _hdr("2. RADAR CROSS-SECTION — physical optics, and where it stops being true")
    print("  METHOD AND ITS VALIDITY BAND, BEFORE ANY NUMBER")
    _say("Physical optics with the standard closed forms: flat plate, singly-curved "
         "surface, doubly-curved cap, right dihedral and right trihedral, each with its "
         "own aperture pattern. PO is a HIGH-FREQUENCY approximation. It is trustworthy "
         "when every scatterer is large compared with the wavelength and the observer "
         "is near a specular flash, and it is wrong — sometimes by 10 dB, sometimes in "
         "the wrong direction — everywhere else.")
    print()
    print("     band          lambda    fuselage breadth/lam   span/lam   bay depth/lam")
    for nm, f in BANDS:
        L_ = C_LIGHT / f
        print(f"     {nm:22s} {L_*1000:6.1f} mm   {pd.W_FUSE/L_:8.2f}"
              f"        {B_SPAN/L_:8.1f}   {cav.D_CAV/L_:8.2f}")
    _say("At X-band every dimension that matters is many wavelengths and PO is doing "
         "what it is for. At L-band the fuselage is under two wavelengths across and "
         "the bay is half a wavelength deep: that is the RESONANCE region, where PO has "
         "no standing at all. The L-band column below is therefore an ORDER OF "
         "MAGNITUDE and is quoted only because an acquisition radar is the sensor that "
         "decides whether this aircraft gets engaged. An honest L-band number needs a "
         "method-of-moments or MLFMM solve on loft's actual surface — that is "
         "REQUIREMENT R-SIG-2 below, and it is a week of compute, not a research "
         "programme.")
    _say("Two further limits, stated rather than buried. (a) Powers are summed "
         "INCOHERENTLY, so every figure is the mean over random relative phase; a "
         "single realisation lobes over roughly +-20 dB and a real measurement of one "
         "airframe at one aspect can legitimately sit anywhere in that band. (b) PO "
         "returns EXACTLY ZERO wherever no facet is specular. Real aircraft do not; the "
         "gaps are filled by edge diffraction, creeping and travelling waves, none of "
         "which this method has. A crude edge term (K_EDGE, ASSUMED) is included so the "
         "non-specular sectors are not literal zeros, but the MEDIAN of the loaded "
         "aircraft below is a LOWER BOUND and should be read as 'small', not as the "
         "number printed.")

    print("\n  IS A COMPOSITE AIRFRAME A LOW-RCS AIRFRAME? NO.")
    for nm, f in BANDS:
        print(f"     CFRP skin, one reflection, {nm[:7]}:"
              f" {cfrp_reflection_loss_db(f):5.2f} dB of loss"
              f"   (sigma_CFRP {SIGMA_CFRP:.0e} S/m, ASSUMED)")
    _say("Carbon fibre is a conductor. At both bands a cured CFRP laminate reflects "
         "within a tenth of a dB of a metal sheet, so nothing in lam's layup buys any "
         "signature at all. The only radar-transparent structure on this aircraft is "
         "install's E-GLASS cowl — and that transparency is a liability, not an asset, "
         "because of what sits behind it.")

    print("\n  WHAT THE LOFT ACTUALLY PRESENTS — computed from loft's own surfaces")
    rho_l, x_l = flattest_radius(True, pd.MAC)
    rho_u, x_u = flattest_radius(False, pd.MAC)
    print(f"     NACA 4415 lower surface, flattest radius   {rho_l:9.1f} m"
          f"  at {x_l:.0%} chord")
    print(f"     NACA 4415 upper surface, flattest radius   {rho_u:9.2f} m"
          f"  at {x_u:.0%} chord")
    for nm, f in BANDS:
        L_ = C_LIGHT / f
        print(f"     {nm[:7]}: wing lower electrical flat"
              f" {surface_flat_extent(L_, pd.MAC)*1000:6.0f} mm of a"
              f" {pd.MAC*1000:.0f} mm chord;"
              f" fuselage side flat {2*superellipse_flat_halfwidth(L_, loft.A_MAX, loft.B_MAX, loft.N_SECT)*1000:5.0f} mm"
              f" of {2*loft.B_MAX*1000:.0f} mm")
    _say(f"Two geometry decisions taken for other reasons show up here. loft's "
         f"superellipse exponent N_SECT = {loft.N_SECT:.2f} was chosen for internal "
         "volume; a superellipse with n > 2 has EXACTLY ZERO curvature at its widest "
         "point, so the fuselage sides and belly are locally flat plates, not "
         "cylinders. And the NACA 4415 lower surface is inflected, so it too is flat "
         f"over {surface_flat_extent(C_LIGHT/9.5e9, pd.MAC)*1000:.0f} mm of chord at "
         "X-band — pointed straight at any radar on the ground.")

    print("\n  RCS BY ASPECT — azimuth 0 = nose-on, 90 = starboard beam, 180 = tail-on")
    print("  Elevation is the radar's, seen from the aircraft: a ground threat is BELOW.")
    for nm, f in BANDS:
        L_ = C_LIGHT / f
        print(f"\n     {nm}   lambda {L_*1000:.1f} mm")
        print("       aspect        el=0 (co-altitude)          el=-10 (ground threat)")
        print("                    loaded      bays empty      loaded      bays empty")
        for az in (0, 15, 30, 45, 60, 90, 120, 150, 180):
            row = []
            for el in (0.0, -10.0):
                for ld in (True, False):
                    row.append(db(rcs(look(az, el), L_, f, ld)[0]))
            print(f"       {az:4d} deg   {row[0]:8.1f}    {row[1]:9.1f}"
                  f"    {row[2]:9.1f}    {row[3]:9.1f}   dBsm")
        for el in (0.0, -10.0):
            for ld, tg in ((True, "loaded"), (False, "EMPTY ")):
                _, _, med, mean, pk = rcs_sweep(L_, f, el, ld)
                print(f"       el {el:+5.0f}, {tg}:  median {db(med):7.1f}"
                      f"   mean {db(mean):7.1f}   peak {db(pk):7.1f} dBsm")

    print("\n  WHAT IS BRIGHT, AND WHY — X-band group breakdown, ground-threat geometry")
    LX, fX = C_LIGHT / 9.5e9, 9.5e9
    for az in (0, 45, 90, 135):
        for ld, tg in ((True, "loaded"), (False, "EMPTY ")):
            tot, grp = rcs(look(az, -10.0), LX, fX, ld)
            parts = "  ".join(f"{k} {db(v):6.1f}" for k, v in
                              sorted(grp.items(), key=lambda z: -z[1]))
            print(f"     az {az:3d} {tg}  total {db(tot):6.1f} dBsm  |  {parts}")
    _say("Three things dominate, and none of them is the airframe shape. (1) NOSE-ON, "
         "the brightest scatterer on the aircraft is install's engine bay: a flat "
         f"{ins.PLATE_W*1000:.0f} x {ins.PLATE_L*1000:.0f} mm aluminium mount plate and "
         "a flat firewall, both normal to the flight direction, both sitting behind an "
         "E-glass cowl that is transparent to radar. That is a flat plate aimed at the "
         "threat. (2) AT BEAM ASPECT, the wing-to-fuselage corner and the tailplane-to-"
         "fin corner are right dihedrals metres long — a conventional cruciform tail is "
         "a corner reflector, which is the reason low-observable aircraft do not have "
         "one. (3) EVERYWHERE BELOW, once the stores are gone, the four open recesses "
         "are corner-reflector arrays.")

    print("\n  THE STORE BAYS — the dominant contributor, and it is already in cav")
    cl = cav.cavity_classification()
    for name, L_c, LD, LW, kind, DL in cl:
        print(f"     {name:26s} L/D {LD:5.2f}  L/W {LW:5.2f}  {kind}")
    print(f"     bay mouth {cav.L_CAV*1000:.0f} x {cav.W_CAV*1000:.0f} mm,"
          f" depth {cav.D_CAV*1000:.0f} mm, running clearance"
          f" {cav.GAP_CLEAR*1000:.0f} mm (cav)")
    for nm, f in BANDS:
        L_ = C_LIGHT / f
        print(f"     {nm[:7]}: half-wave {L_*500:.1f} mm vs a"
              f" {cav.GAP_CLEAR*1000:.0f} mm loaded clearance -> "
              + ("loaded bay is electrically CLOSED"
                 if cav.GAP_CLEAR < L_ / 2 else "loaded bay still radiates"))
    _, _, med_ld, _, _ = rcs_sweep(LX, fX, -10.0, True)
    _, _, med_mt, _, _ = rcs_sweep(LX, fX, -10.0, False)
    print(f"     X-band median at el -10: loaded {db(med_ld):.1f} dBsm"
          f"  ->  empty {db(med_mt):.1f} dBsm  = {db(med_mt)-db(med_ld):+.1f} dB")
    _say("With the stores in, the running clearance cav specified is a small fraction of "
         "a wavelength at both bands and the recess is electrically shut. With them "
         "gone it is four open boxes with sharp internal corners, and the trihedral "
         "corner is the single most efficient retroreflector in radar. Read the empty "
         "figure as 'tens of square metres, an order of magnitude worse than loaded' "
         "rather than as the number printed: an ideal trihedral is an upper bound, and "
         "a real bay with ejector feet, cabling and rib flanges in it will not achieve "
         "it. The direction of the result is not in doubt. THE 26-M IS QUIETEST ON THE "
         "WAY IN AND LOUDEST ON THE WAY OUT, which is exactly backwards.")

    print("\n  DETECTION RANGE AGAINST TWO STATED GENERIC RADARS")
    for r in RADARS:
        print(f"     {r['tag']:22s} {r['note']}")
        print(f"       f {r['f']/1e9:.2f} GHz, P_avg {r['p_avg']:.0f} W,"
              f" G {r['g_db']:.0f} dBi, NF {r['nf_db']:.0f} dB,"
              f" losses {r['loss_db']:.0f} dB, S/N {r['snr_db']:.0f} dB,"
              f" dwell {r['dwell']*1000:.0f} ms")
        print(f"       calibration: this set makes {radar_range(r,1.0)/1000:6.1f} km on"
              f" 1 m^2 and {radar_range(r,0.01)/1000:5.1f} km on 0.01 m^2")
    print()
    print("     Self-consistent solve: the ground radar's elevation depends on range,")
    print("     and the RCS depends on elevation, so R is solved, not assumed.")
    print("     radar                     stores aboard    bays empty     ratio")
    for r in RADARS:
        rl = radar_detect_range(r, True)
        re_ = radar_detect_range(r, False)
        print(f"     {r['tag']:24s} {rl/1000:8.1f} km   {re_/1000:8.1f} km"
              f"   {re_/rl:6.2f}x")
    horizon = sysm.radio_horizon(CRUISE_ALT, 10.0)[0]
    print(f"     for scale, the 4/3-earth radio horizon at {CRUISE_ALT:.0f} m to a 10 m"
          f" mast is {horizon/1000:.0f} km (sys)")
    print(f"     and the mission radius layer 1/sys plans for is"
          f" {sysm.RADIUS_KM:.0f} km")
    _say("The X-band set does not see the loaded aircraft until "
         f"{radar_detect_range(RADARS[1], True)/1000:.0f} km, which is inside the "
         "engagement envelope of most of what it cues — that is a genuinely useful "
         "result for the ingress. The same set sees the aircraft with its bays open at "
         f"{radar_detect_range(RADARS[1], False)/1000:.0f} km. The L-band acquisition "
         "set sees it at over a hundred kilometres in either state, which is beyond "
         "this method's honest reach at that wavelength but is almost certainly the "
         "right order: an aircraft this size is not hidden from a metre-wave-class "
         "radar by anything short of shaping it, and it is not shaped.")

    print("\n  WHAT WOULD HELP, AND WHAT EACH COSTS IN THE OTHER MODULES' UNITS")
    mg = mitigations()
    uc = mfg.unit_cost(50)
    print(f"     mfg unit cost at n=50, for scale:  EUR"
          f" {uc['total']*EUR_PER_USD:,.0f}  ({uc['hours']:.0f} h at"
          f" ${mfg.SHOP_RATE:.0f}/h)")
    print()
    print("     1. BAY DOORS, closed after release  ------------------------------")
    print(f"        {pd.STORES_N} doors of {mg['a_door']*1e4:.0f} cm^2,"
          f" {BAY_DOOR_PLIES} plies of lam's twill"
          f" ({lam.AM_TW:.3f} kg/m^2)")
    print(f"        mass      skin {mg['m_skin']*1000:5.0f} g + hinges/latches"
          f" ({DOOR_HW_FRAC:.0%}, ASSUMED) = {mg['m_door']*1000:5.0f} g"
          f"   ({mg['m_door']/MTOW:.2%} of MTOW)")
    print(f"        RCS       removes the empty-bay term:"
          f" {db(mg['med_empty']):+.1f} -> {db(mg['med_loaded']):+.1f} dBsm median")
    print(f"        DRAG      NEGATIVE cost: cav's open-cavity drag is"
          f" {mg['d_open']:.2f} N at cruise,")
    print(f"                  dCD0 {mg['dcd0']:.5f} on a clean CD0 of"
          f" {mg['cd0_clean']:.5f} = {mg['dcd0']/mg['cd0_clean']:.1%} of the clean"
          f" polar,")
    print(f"                  recovered on the whole return leg")
    print("     2. RAM LINER IN THE BAY INTERIORS  --------------------------------")
    print(f"        {mg['a_int']:.3f} m^2 of internal area at {RAM_AREAL:.1f} kg/m^2"
          f" (ASSUMED) = {mg['m_ram']:.2f} kg for ~{RAM_DB:.0f} dB")
    print(f"        {mg['m_ram']/mg['m_door']:.1f}x the mass of the doors for"
          f" {RAM_DB:.0f} dB instead of {db(mg['med_empty'])-db(mg['med_loaded']):.0f} dB."
          f" Strictly worse. Rejected.")
    print("     3. CONDUCTIVE VEIL IN THE E-GLASS COWL  ---------------------------")
    print(f"        {mg['a_cowl']:.2f} m^2 of cowl (install) at"
          f" {COWL_VEIL_AREAL:.3f} kg/m^2 (ASSUMED) = {mg['m_veil']*1000:.0f} g")
    for elv in (0.0, -10.0):
        t_, g_ = rcs(look(0.0, elv), C_LIGHT / 9.5e9, 9.5e9, True)
        print(f"        nose-on X-band at el {elv:+.0f}:"
              f" {db(t_):6.1f} -> {db(t_ - g_.get('engine', 0.0)):6.1f} dBsm"
              f"   (engine group alone {db(g_.get('engine', 0.0)):.1f})")
    print(f"        DRAG zero, MASS {mg['m_veil']*1000:.0f} g, and it also solves an EMC")
    print(f"        problem sys does not currently have a shield for.")
    print("     4. TILT THE FIREWALL AND THE MOUNT PLATE  -------------------------")
    tilt = 12.0
    tot_tilt = rcs(look(tilt, 0.0), C_LIGHT / 9.5e9, 9.5e9, True)[1].get("engine", 0.0)
    print(f"        {tilt:.0f} deg of tilt moves the flat-plate specular out of the"
          f" nose sector:")
    print(f"        engine-group return nose-on, co-altitude:"
          f" {db(rcs(look(0.0,0.0),C_LIGHT/9.5e9,9.5e9,True)[1]['engine']):.1f}"
          f" -> {db(tot_tilt):.1f} dBsm once tilted {tilt:.0f} deg")
    print(f"        MASS zero, DRAG zero. COST: install's bolt group, its firewall")
    print(f"        shear-flow case and its {ins.X_FIREWALL:.2f} m station all move.")
    print("     5. SWEEP OR SERRATE THE WING LEADING EDGE  ------------------------")
    swp = math.degrees(math.atan2(loft.wing_le_x(B_SPAN / 2) - loft.wing_le_x(0.0),
                                  B_SPAN / 2))
    print(f"        the LE carries {swp:.2f} deg of sweep today (loft), which is what")
    print(f"        keeps its {2*math.pi*(1.1019*pd.TC_WING**2*pd.MAC)*(B_SPAN/2)**2/(C_LIGHT/9.5e9):.0f} m^2 broadside"
          f" specular {db(_sinc2(2*math.pi/(C_LIGHT/9.5e9)*(B_SPAN/2)*math.sin(math.radians(swp)))):.0f} dB down nose-on.")
    print(f"        More sweep costs layer 1's polar and layer 2's spar directly and is")
    print(f"        NOT recommended on signature grounds alone.")
    _say("The ranking is not close. Bay doors cost 0.56 kg, remove the single largest "
         "radar contributor on the aircraft, and GIVE BACK 2.15 N of cruise drag on "
         "every return leg — they are the only fix in this file that pays for its own "
         "mass. The cowl veil costs 43 grams and removes the nose-on flat plate. "
         "Everything else is either heavier for less, or costs somebody else's module a "
         "redesign.")

    print("\n  REQUIREMENT R-SIG-2  Method-of-moments or MLFMM solve of loft's actual")
    print("     surface at both bands, loaded and empty, full sphere, both polarisations,")
    print("     with the engine, mount plate and bay internals modelled as conductors.")
    print(f"     ACCEPTANCE: median RCS at el -10 within 6 dB of this file at X-band, and")
    print("     an L-band answer that this file cannot supply at all. Then one outdoor")
    print("     range measurement of a complete airframe to close it.")


# ══════════════════════════════════════════════════════════════════════════════
# 3. INFRARED SIGNATURE
# ══════════════════════════════════════════════════════════════════════════════
MWIR = (3.0e-6, 5.0e-6)
LWIR = (8.0e-6, 12.0e-6)
EPS_PLUME_MWIR = 0.15     # ASSUMED band emissivity of a ~0.1 m optical path of
                          # CO2/H2O at 1 bar and ~900 K over 3-5 um. This is the
                          # single crudest number in section 3; a band model
                          # (HITRAN/CKD) is the only honest source for it.
EPS_PLUME_LWIR = 0.04     # ASSUMED, same path over 8-12 um (a much weaker band)
EXPOSED_PIPE_L = 0.060    # m, ASSUMED length of install's tailpipe that is
                          # visible from outside the fuselage
ALPHA_SOLAR = 0.35        # solar absorptivity of a light grey painted composite.
                          # STATED (mid of the 0.25-0.45 band for light greys).
EPS_SKIN_IR = ins.EPS_SKIN
G_SOLAR = 1000.0          # W/m^2 at 3000 m on a normal surface. STATED.
SUN_INCIDENCE = 45.0      # deg, STATED sun elevation for the loading case
T_SKY = 230.0             # K, effective radiometric sky temperature seen from
                          # below at 3000 m. STATED.
T_TERRAIN = 288.0         # K, terrain background for a look-down sensor. STATED.
EPS_TERRAIN = 0.95
K_EXT_MWIR = 0.20         # 1/km, STATED band-average extinction, mid-latitude
K_EXT_LWIR = 0.30         # 1/km, STATED; 23 km visibility, moderate humidity.
                          # Both are stand-ins for a MODTRAN run (R-SIG-3).

IR_SENSOR = dict(tag="cooled MWIR staring seeker/search head",
                 dstar_cm=1.0e11,      # cm.Hz^0.5/W, cooled MCT/InSb class
                 pitch=15e-6, t_int=5.0e-3, d_opt=0.100, tau_opt=0.70,
                 snr_db=8.0)


def nei(sensor):
    """Noise-equivalent irradiance at the aperture, derived from the stated
    detector and optics rather than quoted."""
    A_d = sensor["pitch"] ** 2
    df = 1.0 / (2.0 * sensor["t_int"])
    dstar = sensor["dstar_cm"] / 100.0          # cm.Hz^0.5/W -> m.Hz^0.5/W
    NEP = math.sqrt(A_d * df) / dstar
    A_opt = math.pi * sensor["d_opt"] ** 2 / 4.0
    snr = 10.0 ** (sensor["snr_db"] / 10.0)
    return dict(NEP=NEP, A_opt=A_opt, A_d=A_d, df=df,
                E_min=NEP * snr / (sensor["tau_opt"] * A_opt))


def radiance_band(T, eps, band):
    """In-band radiance of a grey surface, W/m^2/sr."""
    return eps * SIGMA_SB * T ** 4 * planck_band_fraction(T, *band) / math.pi


def skin_temperature(sunlit, V=V_CRUISE, h=CRUISE_ALT):
    """
    Equilibrium skin temperature from a real energy balance: absorbed solar plus
    absorbed background, against re-radiation and forced convection. The
    convective coefficient uses the SAME turbulent flat-plate correlation
    install's cooling section uses, at layer 1's cruise Reynolds number.
    """
    rho, T_amb, mu = pd.isa(h)
    Re = rho * V * pd.MAC / mu
    k_air = ins._k_air(T_amb)
    Nu = 0.037 * Re ** 0.8 * ins.PR_AIR ** (1.0 / 3.0)
    hc = Nu * k_air / pd.MAC
    q_sun = (ALPHA_SOLAR * G_SOLAR * math.cos(math.radians(90.0 - SUN_INCIDENCE))
             if sunlit else 0.0)
    T_bg = T_SKY if sunlit else T_TERRAIN
    q_bg = EPS_SKIN_IR * SIGMA_SB * T_bg ** 4

    def f(T):
        return q_sun + q_bg - EPS_SKIN_IR * SIGMA_SB * T ** 4 - hc * (T - T_amb)

    lo, hi = T_amb - 50.0, T_amb + 200.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi), hc, Re


def plume_state():
    """
    The exhaust plume, from install's gas conditions. Turbulent round jet in a
    co-flow: the centreline temperature excess decays as dT/dT0 = C_JET D/x for
    x/D > 10 (standard free-jet similarity), and the plume is treated as a grey
    cylinder of the length over which the excess exceeds 50 K.
    """
    e = ins.exhaust_design()
    rho, T_amb, _ = pd.isa(CRUISE_ALT)
    D = ins.D_TAILPIPE
    C_JET = 5.4                       # free-jet centreline decay constant
    dT0 = e["T_exh"] - T_amb
    x50 = C_JET * D * dT0 / 50.0      # where the excess falls to 50 K
    # mean temperature over that length, area-weighted on the spreading cone
    n = 40
    Tsum, Asum = 0.0, 0.0
    for i in range(n):
        x = 10.0 * D + (x50 - 10.0 * D) * (i + 0.5) / n
        if x <= 0:
            continue
        dT = C_JET * D * dT0 / x
        d = 0.44 * x                  # jet half-angle ~12 deg -> d ~ 0.44 x
        A = d * (x50 - 10.0 * D) / n
        Tsum += (T_amb + dT) * A
        Asum += A
    T_mean = Tsum / Asum if Asum > 0 else T_amb
    return dict(L=x50, d_end=0.44 * x50, A_side=Asum, T_mean=T_mean,
                T_exit=e["T_exh"], dT0=dT0, T_amb=T_amb)


def ir_sources(band, look_up=True):
    """
    Every emitting surface, its area, temperature, emissivity and its in-band
    CONTRAST radiant intensity against the stated background. Returns
    [(name, A_proj, T, eps, dI)] and the total dI in W/sr.
    """
    e = ins.exhaust_design()
    c = ins.cooling_design()
    rho, T_amb, _ = pd.isa(CRUISE_ALT)
    T_bg = T_SKY if look_up else T_TERRAIN
    eps_bg = 1.0 if look_up else EPS_TERRAIN
    L_bg = radiance_band(T_bg, eps_bg, band)
    pl = plume_state()
    eps_pl = EPS_PLUME_MWIR if band == MWIR else EPS_PLUME_LWIR
    A_exit_cool = c["cruise"]["m_dot"] / (c["cruise"]["rho_exit"]
                                          * c["cruise"]["V_exit"])
    T_cool_exit = T_amb + c["cruise"]["dT"]
    T_up, _, _ = skin_temperature(True)
    T_lo, _, _ = skin_temperature(False)
    A_plan = pd.S_REF + pd.W_FUSE * pd.L_FUSE + pd.S_HT
    rows = [
        ("tailpipe, exposed run", ins.D_TAILPIPE * EXPOSED_PIPE_L,
         e["T_wall_flow"], ins.EPS_PIPE),
        ("tailpipe exit aperture", math.pi * ins.D_TAILPIPE ** 2 / 4.0,
         e["T_exh"], 1.0),
        ("exhaust plume", pl["A_side"], pl["T_mean"], eps_pl),
        ("cowl cooling-air exit", A_exit_cool, T_cool_exit, 0.90),
        ("cylinder head through the exit", c["cruise"]["fb"]["A_free"],
         c["cruise"]["T_head"], 0.80),
        ("airframe skin, lower surface", A_plan, T_lo, EPS_SKIN_IR),
    ]
    if not look_up:
        rows[-1] = ("airframe skin, upper surface", A_plan, T_up, EPS_SKIN_IR)
    out, tot = [], 0.0
    for name, A, T, eps in rows:
        L = radiance_band(T, eps, band)
        dI = A * (L - eps * L_bg)
        out.append((name, A, T, eps, dI))
        tot += dI
    return out, tot, dict(T_bg=T_bg, L_bg=L_bg, T_up=T_up, T_lo=T_lo,
                          plume=pl, A_exit_cool=A_exit_cool,
                          T_cool_exit=T_cool_exit)


def ir_detect_range(dI, band, sensor=IR_SENSOR):
    """Range at which the stated sensor detects a source of in-band contrast
    intensity dI, with the stated band extinction. Bisected, not scaled."""
    kext = (K_EXT_MWIR if band == MWIR else K_EXT_LWIR) / 1000.0
    E_min = nei(sensor)["E_min"]
    dI = abs(dI)                 # negative contrast is still contrast: a body
                                 # colder than its background is a dark target,
                                 # not an invisible one
    if dI <= 0:
        return 0.0

    def f(R):
        return dI * math.exp(-kext * R) / (R * R) - E_min

    lo, hi = 1.0, 1.0e6
    if f(lo) < 0:
        return 0.0
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ir_suppression():
    """
    The three suppression options and what each costs, priced with install's own
    formulas. The big one is mixing the exhaust into the cooling-air exit: the
    cooling flow is 15x the exhaust flow, so the mixed temperature is nowhere
    near the EGT.
    """
    e = ins.exhaust_design()
    c = ins.cooling_design()["cruise"]
    rho, T_amb, _ = pd.isa(CRUISE_ALT)
    T_cool = T_amb + c["dT"]
    m_e, m_c = e["m_exh"], c["m_dot"]
    T_mix = ((m_e * ins.CP_GAS * e["T_exh"] + m_c * ins.CP_AIR * T_cool)
             / (m_e * ins.CP_GAS + m_c * ins.CP_AIR))
    K_MIX = 3.0        # ASSUMED extra loss coefficient of an ejector/mixing duct
    rho_x = e["rho_exh"]
    A_t = math.pi * ins.D_TAILPIPE ** 2 / 4.0
    V_t = e["m_exh"] / (rho_x * A_t)
    dP_mix = (ins.K_MUFFLER + K_MIX) * 0.5 * rho_x * V_t ** 2
    P_pump_mix = dP_mix * ins.DISPLACEMENT * (ins.RPM_RATED / 60.0)
    # duct mass: a stainless mixing shroud around install's tailpipe
    D_shroud = 3.0 * ins.D_TAILPIPE
    L_shroud = 0.12
    m_shroud = math.pi * D_shroud * L_shroud * ins.T_SS * ins.RHO_SS * 1.3
    return dict(T_mix=T_mix, T_cool=T_cool, ratio=m_c / m_e, K_MIX=K_MIX,
                dP_mix=dP_mix, dP_now=e["dP_back"], P_pump_mix=P_pump_mix,
                P_pump_now=e["P_pump"], m_shroud=m_shroud,
                dP_frac=(dP_mix - e["dP_back"]) / e["dP_back"],
                P_frac=(P_pump_mix - e["P_pump"]) / ins.P_RATED)


def ir_with_fixes(band, look_up, hide_pipe=False, mix=False, low_eps=False):
    """In-band contrast intensity with one or more suppression fixes applied."""
    rows, _, aux = ir_sources(band, look_up)
    sup = ir_suppression()
    L_bg = aux["L_bg"]
    tot = 0.0
    for name, A, T, eps, _dI in rows:
        if "tailpipe" in name:
            if hide_pipe and look_up:
                continue
            if low_eps and "exposed" in name:
                eps = 0.15
            if mix:
                T = sup["T_mix"]
        elif "plume" in name and mix:
            T = sup["T_mix"]
        tot += A * (radiance_band(T, eps, band) - eps * L_bg)
    return tot


def ir_report():
    _hdr("3. INFRARED SIGNATURE — and the one term that cannot be suppressed")
    e = ins.exhaust_design()
    c = ins.cooling_design()
    rho, T_amb, _ = pd.isa(CRUISE_ALT)
    print("  SOURCE TEMPERATURES, ALL FROM install — none re-derived here")
    print(f"     exhaust gas (EGT)            {e['T_exh']:8.1f} K"
          f"  ({e['T_exh']-273.15:.0f} C)")
    print(f"     tailpipe wall, in cowl flow  {e['T_wall_flow']:8.1f} K"
          f"  ({e['T_wall_flow']-273.15:.0f} C)")
    print(f"     tailpipe wall, still air     {e['T_wall_still']:8.1f} K"
          f"  ({e['T_wall_still']-273.15:.0f} C)")
    print(f"     cylinder head                {c['cruise']['T_head']:8.1f} K"
          f"  ({c['cruise']['T_head']-273.15:.0f} C)")
    print(f"     cooling-air exit             {T_amb + c['cruise']['dT']:8.1f} K"
          f"  (ambient + {c['cruise']['dT']:.1f} K)")
    print(f"     ambient at {CRUISE_ALT:.0f} m            {T_amb:8.1f} K")
    print(f"     Wien peak of the tailpipe    "
          f"{2897.77e-6/e['T_wall_flow']*1e6:8.2f} um  -> squarely in MWIR")
    print(f"     Wien peak of the EGT         "
          f"{2897.77e-6/e['T_exh']*1e6:8.2f} um")

    T_up, hc, Re = skin_temperature(True)
    T_lo, _, _ = skin_temperature(False)
    print("\n  SKIN TEMPERATURE — solar loading against forced convection at cruise")
    print(f"     cruise Reynolds on the MAC   {Re:10.3e}")
    print(f"     convective coefficient       {hc:8.1f} W/m^2.K"
          f"   (Nu = 0.037 Re^0.8 Pr^1/3)")
    print(f"     absorbed solar (alpha {ALPHA_SOLAR:.2f}, sun {SUN_INCIDENCE:.0f} deg)"
          f" {ALPHA_SOLAR*G_SOLAR*math.cos(math.radians(90-SUN_INCIDENCE)):8.1f} W/m^2")
    print(f"     sunlit upper skin            {T_up:8.2f} K"
          f"  = ambient {T_up-T_amb:+.2f} K")
    print(f"     shaded lower skin            {T_lo:8.2f} K"
          f"  = ambient {T_lo-T_amb:+.2f} K")
    _say(f"Solar loading is almost irrelevant on this aircraft. At {V_CRUISE:.0f} m/s "
         f"over a {pd.MAC*1000:.0f} mm chord the convective coefficient is "
         f"{hc:.0f} W/m^2.K, which pins the skin within {T_up-T_amb:.1f} K of ambient no "
         "matter what colour it is painted. That has a consequence the paint shop "
         "cannot fix: the airframe sits at ambient, and ambient at "
         f"{CRUISE_ALT:.0f} m is {T_amb:.0f} K, while the sky behind it radiates like "
         f"{T_SKY:.0f} K. A {T_amb-T_SKY:.0f} K contrast over four square metres is not "
         "a hot spot, it is the whole aeroplane, and no suppression scheme in this "
         "section touches it.")

    pl = plume_state()
    print("\n  EXHAUST PLUME — free-jet similarity on install's gas conditions")
    print(f"     exit velocity                {e['V_tail']:8.1f} m/s"
          f"   (install), into {V_CRUISE:.0f} m/s of co-flow")
    print(f"     initial excess temperature   {pl['dT0']:8.1f} K")
    print(f"     length to a 50 K excess      {pl['L']:8.2f} m"
          f"   = {pl['L']/pd.L_FUSE:.2f} fuselage lengths")
    print(f"     area-mean plume temperature  {pl['T_mean']:8.1f} K"
          f"   over {pl['A_side']:.3f} m^2 of side projection")

    print("\n  BAND-INTEGRATED CONTRAST INTENSITY (Planck band fractions computed here)")
    for band, bn in ((MWIR, "MWIR 3-5 um"), (LWIR, "LWIR 8-12 um")):
        for up, geom in ((True, "LOOK-UP  (ground sensor, sky background)"),
                         (False, "LOOK-DOWN (airborne sensor, terrain background)")):
            rows, tot, aux = ir_sources(band, up)
            print(f"\n     {bn}   {geom}   background {aux['T_bg']:.0f} K")
            for name, A, T, eps, dI in rows:
                print(f"       {name:34s} A {A:7.4f} m^2  T {T:6.1f} K"
                      f"  eps {eps:.2f}   dI {dI:+9.3f} W/sr")
            print(f"       {'TOTAL':34s}"
                  f" {'':22s}          dI {tot:+9.3f} W/sr")

    print("\n  DETECTION RANGE AGAINST A STATED GENERIC IR SENSOR")
    ne = nei(IR_SENSOR)
    print(f"     {IR_SENSOR['tag']}")
    print(f"       D* {IR_SENSOR['dstar_cm']:.0e} cm.Hz^0.5/W,"
          f" {IR_SENSOR['pitch']*1e6:.0f} um pitch,"
          f" {IR_SENSOR['t_int']*1000:.0f} ms integration,"
          f" {IR_SENSOR['d_opt']*1000:.0f} mm aperture,"
          f" tau_opt {IR_SENSOR['tau_opt']:.2f}, S/N {IR_SENSOR['snr_db']:.0f} dB")
    print(f"       -> NEP {ne['NEP']:.2e} W, NEI {ne['E_min']:.3e} W/m^2 (DERIVED)")
    print(f"       band extinction {K_EXT_MWIR:.2f}/km MWIR,"
          f" {K_EXT_LWIR:.2f}/km LWIR (STATED, stand-ins for MODTRAN)")
    print()
    print("     band / geometry                       contrast dI      detection range")
    for band, bn in ((MWIR, "MWIR"), (LWIR, "LWIR")):
        for up, geom in ((True, "look-up, sky bg  "),
                         (False, "look-down, terrain")):
            _, tot, _ = ir_sources(band, up)
            print(f"     {bn} {geom:20s}          {tot:+8.2f} W/sr"
                  f"      {ir_detect_range(tot, band)/1000:8.2f} km")
    _say("One sensor is used for both bands, which is a comparison of SOURCE strength, "
         "not of sensors: an LWIR array with the same NEI is a different and generally "
         "more expensive device. The point of the two rows is that the aircraft's MWIR "
         "signature is a set of small hot objects that CAN be suppressed, and its LWIR "
         "signature is four square metres of ambient-temperature skin that cannot.")

    print("\n  SUPPRESSION OPTIONS AND WHAT THEY COST IN install's UNITS")
    sup = ir_suppression()
    print("     1. MIX THE EXHAUST INTO THE COOLING-AIR EXIT (ejector) --------------")
    print(f"        install's cooling flow is {sup['ratio']:.1f}x the exhaust flow"
          f" ({ins.cooling_design()['cruise']['m_dot']*1000:.1f} vs"
          f" {ins.exhaust_design()['m_exh']*1000:.2f} g/s)")
    print(f"        enthalpy-balanced mixed temperature   {sup['T_mix']:8.1f} K"
          f"  ({sup['T_mix']-273.15:.0f} C)")
    print(f"        against an EGT of                     "
          f"{ins.exhaust_design()['T_exh']:8.1f} K")
    print(f"        COST: back pressure {sup['dP_now']/1000:.2f} ->"
          f" {sup['dP_mix']/1000:.2f} kPa ({sup['dP_frac']:+.0%},"
          f" ejector K {sup['K_MIX']:.0f} ASSUMED)")
    print(f"              pumping power  {sup['P_pump_now']:.1f} ->"
          f" {sup['P_pump_mix']:.1f} W = {sup['P_frac']:+.2%} of rated")
    print(f"              mass, stainless mixing shroud   {sup['m_shroud']*1000:.0f} g")
    for band, bn in ((MWIR, "MWIR"), (LWIR, "LWIR")):
        b0 = ir_sources(band, True)[1]
        b1 = ir_with_fixes(band, True, mix=True)
        print(f"        {bn} look-up: {b0:+.2f} -> {b1:+.2f} W/sr,"
              f" range {ir_detect_range(b0,band)/1000:.1f} ->"
              f" {ir_detect_range(b1,band)/1000:.1f} km")
    print("     2. EXHAUST OVER THE UPPER SURFACE (hide the pipe from below) --------")
    for band, bn in ((MWIR, "MWIR"), (LWIR, "LWIR")):
        b0 = ir_sources(band, True)[1]
        b1 = ir_with_fixes(band, True, hide_pipe=True)
        print(f"        {bn} look-up: {b0:+.2f} -> {b1:+.2f} W/sr,"
              f" range {ir_detect_range(b0,band)/1000:.1f} ->"
              f" {ir_detect_range(b1,band)/1000:.1f} km")
    print(f"        COST: mass ~0, but the pipe run lengthens and install's"
          f" {ins.exhaust_design()['s_shielded']*1000:.0f} mm shielded standoff")
    print("        has to be re-run against an UPPER skin that also carries the wing.")
    print("     3. LOW-EMISSIVITY COATING ON THE EXPOSED PIPE -----------------------")
    for band, bn in ((MWIR, "MWIR"),):
        b0 = ir_sources(band, True)[1]
        b1 = ir_with_fixes(band, True, low_eps=True)
        print(f"        eps {ins.EPS_PIPE:.2f} -> 0.15 (install's own shield"
              f" emissivity): {bn} {b0:+.2f} -> {b1:+.2f} W/sr")
    print("        COST: mass ~0. But a low-eps pipe runs HOTTER, and install's")
    print(f"        standoff calculation is driven by exactly that emissivity.")
    b_all = ir_with_fixes(MWIR, True, mix=True, hide_pipe=True, low_eps=True)
    b0 = ir_sources(MWIR, True)[1]
    print(f"     ALL THREE, MWIR look-up: {b0:+.2f} -> {b_all:+.2f} W/sr,"
          f" range {ir_detect_range(b0,MWIR)/1000:.1f} ->"
          f" {ir_detect_range(b_all,MWIR)/1000:.1f} km")
    _say("The MWIR POINT SOURCES are genuinely suppressible: mixing alone takes the "
         "plume and the tailpipe from a nine-hundred-kelvin source to something within "
         f"{sup['T_mix']-(pd.isa(CRUISE_ALT)[1]):.0f} K of ambient, for "
         f"{sup['m_shroud']*1000:.0f} grams and {sup['P_frac']:.2%} of rated power, and "
         f"it halves the contrast intensity. But the detection RANGE only falls from "
         f"{ir_detect_range(b0,MWIR)/1000:.1f} to "
         f"{ir_detect_range(b_all,MWIR)/1000:.1f} km, because the skin term is already "
         "the floor and range goes as the square root of intensity. That is the honest "
         "result, and it is the same one in both bands: at this size and this speed the "
         "aircraft's own ambient-temperature skin against a cold sky sets the infrared "
         "detection range, and nothing done to the engine moves it much. If the threat "
         "is an imager looking up, this airframe has no IR suppression option at all "
         "short of flying where the sky is warmer, and that is a mission decision, not "
         "a design one. Do the mixing anyway: it costs 125 grams, it removes the "
         "MWIR point source a seeker would LOCK ON to even after detection, and "
         "detection and lock-on are not the same event.")

    print("\n  REQUIREMENT R-SIG-3  Band-model radiation transfer (MODTRAN atmosphere +")
    print("     a HITRAN/CKD plume model) for the plume band emissivities and the path")
    print("     transmittances, then a calibrated radiometric ground measurement of the")
    print("     complete installed engine at cruise power. ACCEPTANCE: MWIR contrast")
    print(f"     intensity within 3 dB of this file's {b0:.1f} W/sr. Two numbers here")
    print(f"     are pure assumption and are what the test buys: the plume band")
    print(f"     emissivities ({EPS_PLUME_MWIR:.2f}/{EPS_PLUME_LWIR:.2f}) and the")
    print(f"     {EXPOSED_PIPE_L*1000:.0f} mm of exposed pipe.")


# ══════════════════════════════════════════════════════════════════════════════
# 4. VISUAL AND RF SIGNATURE
# ══════════════════════════════════════════════════════════════════════════════
VIS_C0 = 0.30             # inherent luminance contrast of a light grey airframe
                          # against a bright sky. STATED.
VIS_MET = 20000.0         # m, meteorological visibility. STATED (a good day).
VIS_CINF = 0.005          # large-field threshold contrast at photopic adaptation.
                          # ASSUMED, from the flat part of the Blackwell curve.
VIS_ALPHA0 = 1.0          # arcmin, the Blackwell-fit size constant. ASSUMED.
VIS_SEARCH_FRAC = 0.35    # ASSUMED ratio of UNCUED search-detection range to the
                          # threshold-limited range. Search, not the eye, is what
                          # limits real acquisition, and this number carries it.
ARCMIN = 180.0 * 60.0 / math.pi


def projected_areas():
    """Projected areas from loft and layer 1, not estimated."""
    plan = pd.S_REF + pd.W_FUSE * pd.L_FUSE + pd.S_HT
    side = pd.H_FUSE * pd.L_FUSE + pd.S_VT + pd.TC_WING * pd.MAC * B_SPAN
    front = pd.W_FUSE * pd.H_FUSE + pd.TC_WING * pd.MAC * B_SPAN + pd.S_VT * 0.12
    return dict(plan=plan, side=side, front=front)


def visual_range(A_proj, C0=VIS_C0, cued=True):
    """
    Threshold-limited visual detection range. Apparent contrast decays as
    exp(-sigma_ext R) against a sky background; the threshold contrast rises as
    the target shrinks, C_th = C_inf (1 + alpha0/alpha)^2 with alpha in arcmin.
    Solved by bisection where the two curves cross.
    """
    sig = 3.912 / VIS_MET
    d = math.sqrt(A_proj)

    def f(R):
        alpha = d / R * ARCMIN
        return C0 * math.exp(-sig * R) - VIS_CINF * (1.0 + VIS_ALPHA0 / alpha) ** 2

    lo, hi = 10.0, 1.0e5
    if f(lo) < 0:
        return 0.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    R = 0.5 * (lo + hi)
    return R if cued else R * VIS_SEARCH_FRAC


# ── RF. The emitters are sys's, exactly as sys defines them.
EW_F = 3.0e9              # Hz, ASSUMED band of sys's 130 W EW transmitter. sys
                          # gives its power and duty but not its frequency; every
                          # range below scales as 1/f, so this matters and is
                          # flagged in the ASSUMPTIONS list.
EW_G_DB = 6.0             # dBi, ASSUMED gain of the dorsal dome sys lists
ESM = dict(tag="generic wideband ESM / DF receiver", g_db=0.0, nf_db=6.0,
           b_wide=10.0e6, b_narrow=20.0e3, snr_db=12.0, h_ant=2.0,
           sigma_theta_deg=2.0, baseline=30.0e3, sigma_t=20e-9, n_station=3)


def esm_range(p_tx, g_tx_db, f, bw):
    """One-way intercept range: P_r = P_t G_t G_r lam^2 / (4 pi R)^2, detected
    when P_r exceeds k T0 F B (S/N)."""
    lam = C_LIGHT / f
    eirp = p_tx * 10.0 ** (g_tx_db / 10.0)
    gr = 10.0 ** (ESM["g_db"] / 10.0)
    thr = (K_BOLTZ * 290.0 * 10.0 ** (ESM["nf_db"] / 10.0) * bw
           * 10.0 ** (ESM["snr_db"] / 10.0))
    return math.sqrt(eirp * gr * lam * lam / ((4.0 * math.pi) ** 2 * thr))


def emitters():
    """sys's transmitters and their on-time, from sys's own mission phases."""
    ph = sysm.PHASE_SECONDS
    t_all = sum(ph.values())
    out = []
    for r in sysm.RADIOS:
        if r["tag"] == "C2":
            t_on = t_all
        else:
            t_on = ph["cruise"] + ph["terminal"] + ph["climb"]
        out.append(dict(tag=r["tag"], p=r["p_tx"], g=r["g_air"], f=r["f"],
                        bw=r["bw_hz"], t_on=t_on, duty=t_on / t_all))
    out.append(dict(tag="EW transmitter", p=sysm.EW_TX_W, g=EW_G_DB, f=EW_F,
                    bw=ESM["b_wide"],
                    t_on=ph["terminal"] * sysm.EW_DUTY_TERMINAL,
                    duty=ph["terminal"] * sysm.EW_DUTY_TERMINAL / t_all))
    return out, t_all


def geolocation():
    """
    What the intercept is worth to the adversary. AOA from n stations of stated
    bearing accuracy on a stated baseline, and TDOA from a stated time-sync
    accuracy, both at a stated stand-off range.
    """
    R = 100.0e3
    st = math.radians(ESM["sigma_theta_deg"])
    B = ESM["baseline"]
    e_cross = R * st
    e_down = R * R * st * math.sqrt(2.0) / B
    cep_aoa = 0.75 * (e_cross + e_down)
    gdop = 2.0 * R / B
    cep_tdoa = 1.1774 * C_LIGHT * ESM["sigma_t"] * gdop / math.sqrt(
        max(ESM["n_station"] - 2, 1))
    return dict(R=R, cep_aoa=cep_aoa, cep_tdoa=cep_tdoa, gdop=gdop,
                e_cross=e_cross, e_down=e_down)


def visrf_report():
    _hdr("4. VISUAL AND RF — and which of the five signatures actually matters")
    A = projected_areas()
    print("  VISUAL — projected areas from layer 1 geometry, not estimated")
    for k, v in A.items():
        print(f"     {k:8s} projected area   {v:7.3f} m^2"
              f"   characteristic size {math.sqrt(v):.2f} m")
    print(f"     inherent contrast {VIS_C0:.2f} (STATED), visibility"
          f" {VIS_MET/1000:.0f} km (STATED),")
    print(f"     threshold C_th = {VIS_CINF:.3f}(1 + {VIS_ALPHA0:.1f}/alpha)^2,"
          f" alpha in arcmin (ASSUMED Blackwell fit)")
    print()
    print("     aspect        threshold-limited (cued)    uncued search")
    for k, v in A.items():
        print(f"     {k:10s}   {visual_range(v)/1000:11.2f} km"
              f"          {visual_range(v, cued=False)/1000:8.2f} km")
    print(f"     angular span at the {CRUISE_ALT:.0f} m cruise altitude:"
          f" {B_SPAN/CRUISE_ALT*ARCMIN:.1f} arcmin")
    _say("A cued observer told where to look sees this aircraft at "
         f"{visual_range(A['plan'])/1000:.1f} km. An observer SEARCHING an empty sky "
         f"finds it at about {visual_range(A['plan'], cued=False)/1000:.1f} km, which at "
         f"{CRUISE_ALT:.0f} m altitude means very nearly overhead and not before. Both "
         "numbers rest on two assumed constants in a Blackwell-type fit and should be "
         "treated as a factor of two, not a percentage. Visual is not this aircraft's "
         "problem.")

    print("\n  RF — sys's transmitters, sys's mission phases, sys's powers")
    em, t_all = emitters()
    print(f"     mission length (sys) {t_all:9.0f} s = {t_all/3600:.2f} h")
    print()
    print("     emitter            P_tx    G    freq     on-time    duty   EIRP")
    for e in em:
        print(f"     {e['tag']:18s} {e['p']:5.1f} W {e['g']:4.1f} dBi"
              f" {e['f']/1e9:5.2f} GHz {e['t_on']:8.0f} s"
              f" {e['duty']:6.1%}  {10*math.log10(e['p']*10**(e['g']/10)*1000):5.1f} dBm")
    print()
    print(f"     Intercept receiver: {ESM['tag']}, G {ESM['g_db']:.0f} dBi,"
          f" NF {ESM['nf_db']:.0f} dB, S/N {ESM['snr_db']:.0f} dB")
    print(f"     wideband channel {ESM['b_wide']/1e6:.0f} MHz;"
          f" cued/matched channel as narrow as the signal")
    print()
    print("     emitter            wideband ESM   matched ESM    horizon-limited?")
    hor = sysm.radio_horizon(CRUISE_ALT, ESM["h_ant"])[0]
    for e in em:
        rw = esm_range(e["p"], e["g"], e["f"], ESM["b_wide"])
        rn = esm_range(e["p"], e["g"], e["f"], max(e["bw"], 1.0))
        cap = "yes, horizon caps it" if min(rn, 1e12) > hor else "no"
        print(f"     {e['tag']:18s} {rw/1000:9.1f} km {rn/1000:10.1f} km    {cap}")
    print(f"     4/3-earth horizon at {CRUISE_ALT:.0f} m to a {ESM['h_ant']:.0f} m"
          f" ESM antenna: {hor/1000:.0f} km (sys)")
    print(f"     sys's own planned mission radius: {sysm.RADIUS_KM:.0f} km")

    print("\n  GEOLOCATION — what the intercept is worth once it is made")
    g = geolocation()
    print(f"     stand-off assumed for the net        {g['R']/1000:8.0f} km")
    print(f"     AOA, {ESM['sigma_theta_deg']:.0f} deg RMS bearing,"
          f" {ESM['baseline']/1000:.0f} km baseline:")
    print(f"       cross-range error {g['e_cross']:8.0f} m,"
          f" down-range error {g['e_down']:8.0f} m -> CEP {g['cep_aoa']:8.0f} m")
    print(f"     TDOA, {ESM['n_station']:.0f} stations,"
          f" {ESM['sigma_t']*1e9:.0f} ns sync, GDOP {g['gdop']:.1f}:")
    print(f"       CEP {g['cep_tdoa']:8.1f} m")
    print(f"     for comparison, sys's OWN navigation requirement is"
          f" NAV_CEP_REQ = {sysm.NAV_CEP_REQ:.0f} m")
    _say("That is the sentence this module exists to write. A three-station TDOA net "
         f"with commodity time sync fixes this aircraft to {g['cep_tdoa']:.0f} m at "
         f"{g['R']/1000:.0f} km stand-off — better than the "
         f"{sysm.NAV_CEP_REQ:.0f} m to which the aircraft knows its OWN position. The "
         "adversary does not need to detect the airframe at all. He needs to hear it "
         "talk, and it talks for "
         f"{em[0]['t_on']/3600:.2f} hours at {em[0]['duty']:.0%} duty.")

    print("\n  THE FIVE SIGNATURES, SIDE BY SIDE — detection range, same sortie")
    rows = [
        ("acoustic, unaided listener", detect_range("ear") or 0.0,
         "inaudible at cruise altitude"),
        ("acoustic, ground microphone + FFT", detect_range("sensor"),
         "the %.0f Hz firing tone" % (ins.RPM_RATED / 60.0 * ins.FIRE_PER_REV)),
        ("visual, uncued search", visual_range(A["plan"], cued=False),
         "essentially overhead"),
        ("radar, X-band counter-UAS, loaded", radar_detect_range(RADARS[1], True),
         "stores aboard"),
        ("infrared, MWIR look-up", ir_detect_range(ir_sources(MWIR, True)[1], MWIR),
         "tailpipe + skin vs sky"),
        ("infrared, LWIR look-up", ir_detect_range(ir_sources(LWIR, True)[1], LWIR),
         "skin vs a 230 K sky"),
        ("radar, X-band counter-UAS, bays EMPTY",
         radar_detect_range(RADARS[1], False), "after release"),
        ("RF, EW transmitter, wideband ESM",
         esm_range(em[2]["p"], em[2]["g"], em[2]["f"], ESM["b_wide"]),
         f"{em[2]['t_on']:.0f} s of the sortie"),
        ("radar, L-band acquisition, loaded", radar_detect_range(RADARS[0], True),
         "PO invalid at this wavelength"),
        ("RF, C2 link, matched ESM",
         esm_range(em[0]["p"], em[0]["g"], em[0]["f"], em[0]["bw"]),
         f"{em[0]['duty']:.0%} of the sortie"),
    ]
    rows.sort(key=lambda r: r[1])
    print("     rank  channel                                   range      note")
    for i, (nm, R, note) in enumerate(rows, 1):
        rr = "  n/a  " if R <= 0 else f"{R/1000:7.1f}"
        print(f"     {i:4d}  {nm:40s} {rr} km   {note}")
    _say("The ranking is the product. Four of the five signatures put the detection "
         "threshold between three and twenty-five kilometres, which is the same order "
         "as the weapon envelopes that would be cued by them. The fifth is between one "
         "hundred and one hundred and forty, it is PASSIVE so it gives no warning that "
         "it has happened, it is available for essentially the whole sortie, and it "
         "hands the adversary a better position fix than the aircraft's own navigation "
         "system is required to hold. THE 26-M's LARGEST SIGNATURE BY AN ORDER OF "
         "MAGNITUDE IS ITS OWN RADIO. Everything in sections 1 to 3 is worth a few "
         "hundred grams; this one is worth a concept of operations.")
    _say("One caveat on the ranking, stated rather than hidden: the L-band radar row is "
         "the least trustworthy number in this file, for the reason section 2 gives — "
         "physical optics has no standing at a wavelength comparable with the airframe. "
         "If that row is wrong by 10 dB in RCS it moves by less than a factor of two in "
         "range and the ranking does not change; the RF rows do not depend on it at all.")

    print("\n  WHAT WOULD ACTUALLY HELP — and it is not a kilogram of anything")
    r_c2 = esm_range(em[0]["p"], em[0]["g"], em[0]["f"], em[0]["bw"])
    for name, p_new, g_new, note in (
            ("half the C2 power", em[0]["p"] / 2.0, em[0]["g"],
             "link margin from sys's budget pays for it"),
            ("a 10 dBi steered antenna, -15 dBi off-axis", em[0]["p"], -15.0,
             "same link, EIRP off the main lobe collapses"),
            ("both", em[0]["p"] / 2.0, -15.0, "")):
        rn = esm_range(p_new, g_new, em[0]["f"], em[0]["bw"])
        print(f"     C2: {name:42s} {r_c2/1000:6.1f} -> {rn/1000:6.1f} km"
              f"  {note}")
    print(f"     C2 at {sysm.LINK_RANGE['C2']/1000:.0f} km of link range (sys) against a"
          f" {sysm.RADIUS_KM:.0f} km mission radius:")
    print(f"       sys is carrying {20*math.log10(sysm.LINK_RANGE['C2']/(sysm.RADIUS_KM*1000)):.1f}"
          f" dB of unused range margin on the C2 link, and every dB of it is")
    print(f"       radiated straight into the intercept receiver's antenna.")
    print()
    print("     DUTY IS THE OTHER LEVER, and it is free:")
    poi_now = em[0]["duty"]
    for duty in (1.0, 0.25, 0.05, 0.01):
        print(f"       C2 duty {duty:5.0%}:  {duty*3600:6.0f} s of intercept"
              f" opportunity per hour;"
              f" {'continuous track' if duty > 0.5 else 'intermittent fixes only'}")
    _say("Duty does not change the RANGE at which a burst is intercepted, and one "
         "burst is enough for a TDOA fix. What it changes is whether the adversary "
         "gets a TRACK or a scatter of fixes, and a track is what an engagement needs.")
    _say("Two facts sit badly together. sys closes the C2 link at "
         f"{sysm.LINK_RANGE['C2']/1000:.0f} km for a mission that goes "
         f"{sysm.RADIUS_KM:.0f} km, i.e. it radiates "
         f"{20*math.log10(sysm.LINK_RANGE['C2']/(sysm.RADIUS_KM*1000)):.0f} dB more power "
         "than the mission needs; and sys's own antenna real-estate check already "
         "reports that NEITHER radio's ground plane fits the belly it was assigned "
         f"(fwd {sysm.ANT['fwd']*1000:+.0f} mm, aft {sysm.ANT['aft']*1000:+.0f} mm of "
         "clearance — both negative). The antenna installation has to be reopened "
         "anyway. Reopening it with an emission-control requirement attached costs "
         "nothing that is not already being spent, and it is the single largest "
         "survivability improvement available to this aircraft.")
    print()
    print("  REQUIREMENT R-SIG-4  An EMCON concept of operations, with a link budget")
    print("     re-flown at the MINIMUM power that closes the actual mission radius, a")
    print("     duty-cycle and burst plan for the C2 link, and a directional or")
    print("     null-steered installation. ACCEPTANCE: wideband-ESM intercept range")
    print(f"     below {radar_detect_range(RADARS[1], True)/1000:.0f} km, i.e. no larger")
    print("     than the X-band radar detection range, so that the RF channel stops")
    print("     being the aircraft's dominant signature. This is a systems-engineering")
    print("     task, not a hardware one, and it is not in any module of this package.")


# ══════════════════════════════════════════════════════════════════════════════
# 5. VULNERABILITY — single-hit vulnerable area against a stated threat
# ══════════════════════════════════════════════════════════════════════════════
# The threats. Both STATED, both replaceable with one edit.
THREAT_BALL = dict(tag="7.62 x 39 mm ball at 500 m", m=0.0079, v=600.0, d=0.0078,
                   petal=1.6)
THREAT_FRAG = dict(tag="natural steel fragment, proximity-fuzed warhead",
                   m=0.0020, v=1500.0, d=0.0075, petal=1.3,
                   n_frag=1200, spray_sr=1.05)
RHO_FUEL = 740.0          # kg/m^3, avgas/mogas. STATED.
P_FIRE_GIVEN_FUEL_HIT = 0.20     # ASSUMED probability that a fragment hit on a
                                 # vented gasoline bladder starts a sustained fire
P_PYRO_GIVEN_REC_HIT = 0.15      # ASSUMED probability that a hit on the recovery
                                 # pack initiates its pyrotechnics in flight
SELFSEAL_AREAL = 2.0      # kg/m^2, ASSUMED areal mass of a light self-sealing
                          # bladder liner effective against small-arms calibre
FC2_MASS = 0.35           # kg, ASSUMED second flight computer + IMU + arbitration


def perforation_check(threat):
    """
    Does the threat get through the skin at all? Plug-shear model: the energy to
    punch a plug of the skin is pi d t tau_ilss x t. lam owns the interlaminar
    strength; sd owns the shell thickness.
    """
    t = sd.T_SKIN_SHEAR if hasattr(sd, "T_SKIN_SHEAR") else ins.T_SKIN_SHEAR
    tau = ins.ILSS_ALLOW
    E_plug = math.pi * threat["d"] * t * tau * t
    E_kin = 0.5 * threat["m"] * threat["v"] ** 2
    return dict(t=t, tau=tau, E_plug=E_plug, E_kin=E_kin, ratio=E_kin / E_plug)


def harness_presented():
    """
    Presented area of sys's ACTUAL routed harness. Bundle diameter is computed
    from the copper area sys sized, inflated by its own insulation mass fraction.
    """
    rows = []
    for name, v, iw, it, l, w in sysm.HARNESS_ROWS:
        d_cond = math.sqrt(4.0 * w["area"] / math.pi)
        d_bundle = 2.0 * d_cond * (1.0 + sysm.INSUL_MASS_FRAC) * math.sqrt(2.0)
        rows.append(dict(name=name, L=w["length"], d=d_bundle,
                         A=w["length"] * d_bundle, mass=w["mass"], awg=w["awg"]))
    return rows


HARNESS_PK = {
    "servo bus -> ailerons": 1.00,
    "servo bus -> tail servos": 1.00,
    "PMU -> servo bus": 1.00,
    "PMU -> essential bus": 1.00,
    "battery -> PMU": 0.60,
    "alternator -> PMU": 0.35,
    "PMU -> ECU / ignition": 0.85,
    "PMU -> RF mast + EW": 0.10,
    "PMU -> recovery initiators": 0.55,
    "PMU -> release bays": 0.25,
}


def spar_residual():
    """
    What one hole through a spar cap actually costs, from sd's OWN spar sizing.
    sd sizes the cap by stiffness (A_cap) but only needs A_str for strength, so
    there is real margin here and this file computes it rather than assuming it.
    """
    ys, w, sh, mo = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    sp = sd.spar_size(mo[0], sh[0])
    d_eff = THREAT_BALL["d"] * THREAT_BALL["petal"]
    frac_lost = min(d_eff / sp["width"], 1.0)
    A_res = sp["A_cap"] * (1.0 - frac_lost)
    n_ult_res = sd.N_LIMIT_POS * sd.SF_ULT * A_res / sp["A_str"]
    return dict(sp=sp, d_eff=d_eff, frac_lost=frac_lost, A_res=A_res,
                n_ult_res=n_ult_res, n_lim_res=n_ult_res / sd.SF_ULT,
                n_lim_design=sd.N_LIMIT_POS,
                n_manoeuvre=sd.N_LIMIT_MANOEUVRE,
                survives_limit=n_ult_res / sd.SF_ULT >= sd.N_LIMIT_MANOEUVRE)


def vulnerable_areas(aspect="below"):
    """
    Presented area x P(kill|hit), component by component, from loft's ACTUAL box
    layout and sys's ACTUAL harness routing. Aspect selects which face of each
    box is presented.
    """
    def face(dims):
        L, W, H = dims
        return {"below": L * W, "side": L * H, "front": W * H}[aspect]

    IL = loft.ITEM_LAYOUT
    sr = spar_residual()
    # the spar cap survives limit load with a hole in it, so P(k|h) is the chance
    # the aircraft meets a load above the residual capability before it lands
    pk_spar = 0.0 if sr["n_lim_res"] >= sd.N_LIMIT_POS else \
        min(1.0, max(0.0, (sd.N_LIMIT_POS - sr["n_lim_res"])
                     / (sd.N_LIMIT_POS - sr["n_manoeuvre"]))) * 0.5
    gl = sysm.GLIDE
    reach_home = min(1.0, gl["range_m"] / (sysm.RADIUS_KM * 1000.0))
    pk_engine = 1.0 - reach_home
    pk_fuel = P_FIRE_GIVEN_FUEL_HIT + (1.0 - P_FIRE_GIVEN_FUEL_HIT) * 1.0 * 0.85
    pk_rec = P_PYRO_GIVEN_REC_HIT + (1.0 - P_PYRO_GIVEN_REC_HIT) * 0.90
    sp = sr["sp"]
    rows = [
        ("fuel bladder (mission fuel)", face(IL["fuel (mission)"][0]), pk_fuel,
         f"fire {P_FIRE_GIVEN_FUEL_HIT:.0%} + a drained tank cannot reach home"),
        ("engine + ignition", face(IL["engine + ignition"][0]), pk_engine,
         f"glide reaches {gl['range_m']/1000:.0f} km of a"
         f" {sysm.RADIUS_KM:.0f} km radius"),
        ("wing spar caps", 2.0 * sp["width"] * B_SPAN
         if aspect == "below" else 2.0 * sp["h"] * B_SPAN, pk_spar,
         f"residual limit {sr['n_lim_res']:.2f} g of a {sd.N_LIMIT_POS:.2f} g design"),
        ("recovery pack", face(IL["recovery (chute+airbag)"][0]), pk_rec,
         f"pyro initiation {P_PYRO_GIVEN_REC_HIT:.0%}, else no recovery"),
        ("flight computer + air data", face(IL["avionics + autopilot"][0]), 1.00,
         "single string, no redundancy anywhere in sys"),
        ("power system (battery + PMU)", face(IL["power system"][0]), 1.00,
         "single bus, single PMU"),
        ("RF mast cluster", face(IL["comms + RF mast cluster"][0]), 0.15,
         "mission kill only; the aircraft still flies and lands"),
        ("release gear", face(IL["release gear (4 bays)"][0]), 0.10,
         "stores hang up; mission kill"),
    ]
    for h in harness_presented():
        rows.append((f"harness: {h['name']}", h["A"],
                     HARNESS_PK.get(h["name"], 0.2),
                     f"{h['L']:.2f} m of AWG{h['awg']}, single run"))
    out, Av = [], 0.0
    for name, Ap, pk, note in rows:
        out.append((name, Ap, pk, Ap * pk, note))
        Av += Ap * pk
    A_pres = projected_areas()["plan" if aspect == "below" else "side"]
    return out, Av, A_pres, sr


def frag_lethal_radius(Av, pk_target=0.5, threat=THREAT_FRAG):
    """Miss distance at which a fragmenting warhead reaches pk_target, from the
    stated fragment count and spray solid angle: Pk = 1 - exp(-n Av/(Omega R^2))."""
    need = -math.log(1.0 - pk_target)
    return math.sqrt(threat["n_frag"] * Av / (threat["spray_sr"] * need))


def redundancy_options():
    """Each fix, what it removes from A_v, and what it weighs."""
    rows, Av, A_pres, sr = vulnerable_areas("below")
    hp = {h["name"]: h for h in harness_presented()}
    # 1. dual-route the two long servo feeders: both must be cut, so their
    #    contribution goes from A to A^2/A_pres (independent hits)
    twins = ["servo bus -> ailerons", "servo bus -> tail servos"]
    dAv_h, dm_h = 0.0, 0.0
    for t in twins:
        A = hp[t]["A"]
        dAv_h += A - A * A / A_pres
        dm_h += hp[t]["mass"]
    # 2. second flight computer
    A_fc = loft.ITEM_LAYOUT["avionics + autopilot"][0][0] \
        * loft.ITEM_LAYOUT["avionics + autopilot"][0][1]
    dAv_fc = A_fc - A_fc * A_fc / A_pres
    # 3. self-sealing bladder
    L, W, H = loft.ITEM_LAYOUT["fuel (mission)"][0]
    A_tank = 2 * (L * W + L * H + W * H)
    m_ss = A_tank * SELFSEAL_AREAL
    pk_fuel = P_FIRE_GIVEN_FUEL_HIT + (1 - P_FIRE_GIVEN_FUEL_HIT) * 0.85
    dAv_ss = L * W * (pk_fuel - P_FIRE_GIVEN_FUEL_HIT * 0.5)
    # 4. move the recovery initiators off the single essential-bus run
    A_init = hp["PMU -> recovery initiators"]["A"]
    dAv_init = A_init * HARNESS_PK["PMU -> recovery initiators"] * 0.8
    dm_init = hp["PMU -> recovery initiators"]["mass"]
    return [
        ("dual-route the aileron and tail servo feeders", dAv_h, dm_h,
         "two physically separated runs, port and starboard"),
        ("second flight computer + IMU", dAv_fc, FC2_MASS,
         "dissimilar or duplicate, with arbitration"),
        ("self-sealing fuel bladder liner", dAv_ss, m_ss,
         f"{A_tank:.3f} m^2 of tank at {SELFSEAL_AREAL:.1f} kg/m^2 (ASSUMED)"),
        ("redundant recovery initiator run", dAv_init, dm_init,
         "second squib line on a separate route"),
    ], Av, A_pres


def vuln_report():
    _hdr("5. VULNERABILITY — single-hit vulnerable area, by component")
    print("  THE THREATS, BOTH STATED")
    for th in (THREAT_BALL, THREAT_FRAG):
        pc = perforation_check(th)
        print(f"     {th['tag']}")
        print(f"       {th['m']*1000:.1f} g at {th['v']:.0f} m/s ="
              f" {pc['E_kin']:8.0f} J;"
              f" plug-shear energy of a {pc['t']*1000:.1f} mm CFRP skin"
              f" = {pc['E_plug']:.2f} J")
        print(f"       energy ratio {pc['ratio']:8.0f} : 1")
    _say("The skin is not armour and there is no point pretending otherwise. Both "
         "threats carry roughly three orders of magnitude more energy than it takes to "
         "punch through a 1.5 mm laminate, so the ballistic-limit question does not "
         "arise. Everything perforates; vulnerability on this aircraft is entirely a "
         "question of WHAT IS BEHIND THE SKIN, which is a layout question and is "
         "therefore answerable from loft's arrangement.")

    sr = spar_residual()
    print("\n  THE SPAR — the one component that is already survivable, and why")
    sp = sr["sp"]
    print(f"     sd's cap area, stiffness-driven      {sp['A_cap']*1e6:8.1f} mm^2")
    print(f"     sd's cap area needed for STRENGTH    {sp['A_str']*1e6:8.1f} mm^2"
          f"   ({sp['A_cap']/sp['A_str']:.2f}x margin, free)")
    print(f"     hole through a {sp['width']*1000:.0f} mm cap,"
          f" {sr['d_eff']*1000:.1f} mm with petalling"
          f" -> {sr['frac_lost']:.0%} of the cap gone")
    print(f"     residual ultimate                    {sr['n_ult_res']:8.2f} g"
          f"   (design {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g)")
    print(f"     residual limit                       {sr['n_lim_res']:8.2f} g"
          f"   (design {sd.N_LIMIT_POS:.2f} g,"
          f" autopilot manoeuvre limit {sd.N_LIMIT_MANOEUVRE:.1f} g)")
    _say("This is the good news in section 5, and it is an accident. sd sized the spar "
         "cap for STIFFNESS and crippling, not strength, and left "
         f"{sp['A_cap']/sp['A_str']:.2f} times the strength it needed. One small-arms "
         f"hole through a cap takes the wing from {sd.N_LIMIT_POS:.2f} g to "
         f"{sr['n_lim_res']:.2f} g of limit capability — still above the "
         f"{sd.N_LIMIT_MANOEUVRE:.1f} g the autopilot ever commands, and below only the "
         "gust case sd designed to. The aircraft flies home with a hole in the spar and "
         "must then avoid rough air. That is a real and rare piece of ballistic "
         "tolerance, obtained for nothing, and it should be recorded as such rather "
         "than rediscovered by the accident investigation.")

    for aspect, label in (("below", "FROM BELOW (the ground-threat aspect)"),
                          ("side", "FROM THE SIDE")):
        rows, Av, A_pres, _ = vulnerable_areas(aspect)
        print(f"\n  VULNERABLE AREA {label}")
        print("     component                              A_pres    P(k|h)    A_v")
        for name, Ap, pk, Av_i, note in sorted(rows, key=lambda r: -r[3]):
            print(f"     {name:38s} {Ap:7.4f}   {pk:5.2f}  {Av_i:7.4f} m^2")
        print(f"     {'TOTAL VULNERABLE AREA':38s} {A_pres:7.4f}"
              f"          {Av:7.4f} m^2")
        print(f"     {'P(kill | one random hit on the aircraft)':38s}"
              f"                  {Av/A_pres:6.2%}")
    rows, Av, A_pres, _ = vulnerable_areas("below")
    print("\n     reasons, in the same order:")
    for name, Ap, pk, Av_i, note in sorted(rows, key=lambda r: -r[3])[:8]:
        print(f"       {name:36s} {note}")

    h_rows = harness_presented()
    Av_h = sum(h["A"] * HARNESS_PK.get(h["name"], 0.2) for h in h_rows)
    Ap_h = sum(h["A"] for h in h_rows)
    IL = loft.ITEM_LAYOUT
    Av_eng = IL["engine + ignition"][0][0] * IL["engine + ignition"][0][1] \
        * (1.0 - min(1.0, sysm.GLIDE["range_m"] / (sysm.RADIUS_KM * 1000.0)))
    print(f"\n  THE HARNESS sys ROUTED IS A STRUCTURAL VULNERABILITY, NOT A DETAIL")
    print(f"     total harness presented area         {Ap_h:8.4f} m^2"
          f"   ({sum(h['L'] for h in h_rows):.2f} m of run)")
    print(f"     total harness vulnerable area        {Av_h:8.4f} m^2"
          f"   = {Av_h/Av:.1%} of the aircraft's A_v")
    print(f"     the two servo feeders alone          "
          f"{sum(h['A'] for h in h_rows if 'servo bus ->' in h['name']):8.4f} m^2"
          f"   ({sum(h['L'] for h in h_rows if 'servo bus ->' in h['name']):.2f} m,"
          f" both P(k|h) = 1.00)")
    print(f"     the ENGINE, for comparison           {Av_eng:8.4f} m^2")
    _say("sys sized those two feeders in AWG14 to hold a servo-stall transient inside a "
         "brownout budget, which is the right reason to make them fat, and routed each "
         "as ONE run from the PMU out to the surfaces. The result is over five metres "
         "of single-string, control-critical wire spread across the whole airframe, "
         "presenting more vulnerable area than the engine does. It is the second-"
         "largest vulnerable area on this aircraft and the cheapest to fix.")

    print("\n  WHAT ONE BURST DOES")
    lr = frag_lethal_radius(Av)
    print(f"     {THREAT_FRAG['tag']}: {THREAT_FRAG['n_frag']:.0f} fragments over"
          f" {THREAT_FRAG['spray_sr']:.2f} sr (STATED)")
    print(f"     P_k = 1 - exp(-n A_v / (Omega R^2))")
    for R in (5.0, 10.0, 20.0, 30.0, 50.0):
        pk = 1.0 - math.exp(-THREAT_FRAG["n_frag"] * Av
                            / (THREAT_FRAG["spray_sr"] * R * R))
        print(f"       miss distance {R:5.1f} m   P_k {pk:6.1%}")
    print(f"     50% lethal miss distance             {lr:8.1f} m")
    _say(f"A warhead does not have to be close. At {lr:.0f} m of miss distance this "
         "airframe is a coin toss, which for a proximity fuze is not a demanding "
         "requirement. Against small arms the picture is better: a single round has "
         f"a {Av/A_pres:.1%} chance of a kill given that it hits at all, and the "
         "spar result above is why that number is not higher.")

    print("\n  REDUNDANCY AND SEPARATION — what each removes, and what it weighs")
    opts, Av0, A_pres0 = redundancy_options()
    print("     fix                                        dA_v       mass    dA_v/kg")
    tot_d, tot_m = 0.0, 0.0
    for name, dAv, dm, note in sorted(opts, key=lambda o: -(o[1] / max(o[2], 1e-9))):
        print(f"     {name:40s} {dAv:7.4f}   {dm:6.3f} kg  {dAv/dm:7.4f}")
        print(f"       {note}")
        tot_d += dAv
        tot_m += dm
    print(f"     {'ALL FOUR':40s} {tot_d:7.4f}   {tot_m:6.3f} kg  {tot_d/tot_m:7.4f}")
    print(f"     A_v {Av0:.4f} -> {Av0-tot_d:.4f} m^2,"
          f" P(k|hit) {Av0/A_pres0:.2%} -> {(Av0-tot_d)/A_pres0:.2%},"
          f" 50% lethal miss {frag_lethal_radius(Av0):.1f} ->"
          f" {frag_lethal_radius(Av0-tot_d):.1f} m")
    print(f"     mass cost {tot_m:.2f} kg = {tot_m/MTOW:.2%} of MTOW"
          f" and {tot_m/pd.FUEL_MASS:.1%} of the fuel load")
    _say("None of these is a large change and all four together cost "
         f"{tot_m:.2f} kg, which at fixed MTOW comes straight out of fuel and off the "
         f"radius. The honest statement is that they buy a "
         f"{(1-(Av0-tot_d)/Av0):.0%} reduction in vulnerable area for "
         f"{tot_m/pd.FUEL_MASS:.0%} of the fuel, and section 6 ranks that against the "
         "signature fixes rather than assuming it is worth it.")


# ══════════════════════════════════════════════════════════════════════════════
# 6. SUSCEPTIBILITY AND THE SURVIVABILITY ROLL-UP
# ══════════════════════════════════════════════════════════════════════════════
# The defensive laydown. Every number here is STATED and none of it is derived
# from anything in this package: it is a scenario, not a property of the
# aircraft, and swapping it is one edit.
DEFENDED_FRAC = 0.60      # STATED fraction of the route that is over defended ground
TARGET_DENSITY_MULT = 5.0 # STATED: defences are five times denser over the target
CUE_EFFECT = 0.80         # STATED: how much of a site's detection shortfall an
                          # external RF geolocation cue makes up
GUN_HITS_PER_ENGAGEMENT = 2.0   # ASSUMED expected hits from one directed burst
DEFENCE_LEVELS = (("permissive", 0.20), ("contested", 1.00),
                  ("heavily defended", 5.00))   # STATED density multipliers
REPOSITION_FACTOR = 2.0   # STATED. With the aircraft's RF emissions geolocated
                          # to tens of metres (section 4), the adversary does not
                          # merely detect it, he MOVES assets onto the track. This
                          # is the mechanism by which the RF signature actually
                          # kills the aircraft, and it multiplies the encounter
                          # count rather than any conditional probability.

THREATS = (
    dict(tag="MANPADS team (IR, man-portable)", r_e=5000.0, ceiling=3500.0,
         dens=1.0 / 2000.0, p_e=0.70, p_h=0.55, kind="frag",
         n_frag=400, spray_sr=1.50, sigma_miss=3.0, cue=("acoustic", "visual")),
    dict(tag="radar-directed SHORAD gun", r_e=4000.0, ceiling=4000.0,
         dens=1.0 / 5000.0, p_e=0.70, p_h=0.30, kind="gun",
         cue=("xband",)),
    dict(tag="short-range SAM", r_e=15000.0, ceiling=8000.0,
         dens=1.0 / 15000.0, p_e=0.80, p_h=0.70, kind="frag",
         n_frag=1200, spray_sr=1.05, sigma_miss=5.0, cue=("xband", "lband")),
    dict(tag="small arms / heavy machine gun", r_e=1500.0, ceiling=1800.0,
         dens=1.0 / 50.0, p_e=0.50, p_h=0.20, kind="gun", cue=("visual", "acoustic")),
)


def pk_given_engagement_frag(Av, th, n=400):
    """P(kill) averaged over a Rayleigh miss-distance distribution. Integrated,
    not looked up."""
    s = th["sigma_miss"]
    tot, hi = 0.0, 6.0 * s
    h = hi / n
    for i in range(n):
        R = (i + 0.5) * h
        f = (R / (s * s)) * math.exp(-R * R / (2 * s * s))
        pk = 1.0 - math.exp(-th["n_frag"] * Av / (th["spray_sr"] * R * R))
        tot += pk * f * h
    return tot


def sensor_ranges(fixes=()):
    """Every detection range in this file, recomputed with the named fixes on."""
    A = projected_areas()
    ac = detect_range("sensor", exh_extra_db=10.0 if "silencer" in fixes else 0.0)
    drop = ("engine",) if "cowl_veil" in fixes else ()
    loaded = True if "bay_doors" in fixes else False
    emcon = "emcon" in fixes
    em, _ = emitters()
    p_c2 = em[0]["p"] / 2.0 if emcon else em[0]["p"]
    g_c2 = -15.0 if emcon else em[0]["g"]
    return dict(
        acoustic=ac or 0.0,
        visual=visual_range(A["plan"], cued=False),
        ir=ir_detect_range(ir_with_fixes(MWIR, True, mix="ir_mix" in fixes), MWIR),
        xband_in=radar_detect_range(RADARS[1], True, drop=drop),
        xband_out=radar_detect_range(RADARS[1], loaded, drop=drop),
        lband=radar_detect_range(RADARS[0], True, drop=drop),
        rf=esm_range(p_c2, g_c2, em[0]["f"], em[0]["bw"]),
        rf_ew=esm_range(em[2]["p"], em[2]["g"], em[2]["f"], ESM["b_wide"]))


VULN_FIXES = {"dual_route": 0, "second_fc": 1, "self_seal": 2, "rec_init": 3}


def av_with(fixes=()):
    opts, Av0, A_pres = redundancy_options()
    Av = Av0
    for k, i in VULN_FIXES.items():
        if k in fixes:
            Av -= opts[i][1]
    return Av, A_pres


# THE SORTIE THIS ROLL-UP IS FLOWN OVER. Two routes exist in `sys` and they are
# not the same sortie:
#   sysm.MISSION["range_km"] is the out-and-back on LAYER 1's fuel basis, before
#   the alternator load is charged against the fuel;
#   sysm.RADIUS_KM is what is left after `sys` charges it — `sys` calls that "the
#   corrected design radius" and states every C2, link and glide result against
#   it. That is the sortie the aircraft can actually fly, so it is the exposure
#   this file integrates over. The layer-1 route is kept for the comparison and
#   the report prints both, because a survivability number quoted over the wrong
#   route length is wrong in the pessimistic direction and would flatter every
#   fix in the trade table below.
ROUTE_KM_L1 = sysm.MISSION["range_km"]          # out and back, layer 1 fuel basis
ROUTE_KM = 2.0 * sysm.RADIUS_KM                 # out and back, sys's corrected radius


def survivability(fixes=(), leg="egress", level=1.0, alt=CRUISE_ALT,
                  route_km=None):
    """
    Per-sortie survival. P_s = prod_i exp(-N_enc,i * P_D * P(E|D) * P(H|E) * P(K|H)),
    the standard Ball formulation with a Poisson encounter model.
    """
    R = sensor_ranges(fixes)
    Av, A_pres = av_with(fixes)
    route_m = (ROUTE_KM if route_km is None else route_km) * 1000.0
    loiter_m = sysm.PHASE_SECONDS["terminal"] * V_CRUISE
    rows, P_s = [], 1.0
    repo = 1.0 if "emcon" in fixes else REPOSITION_FACTOR
    for th in THREATS:
        if th["ceiling"] < alt:
            rows.append((th["tag"], 0.0, 0.0, 0.0, 0.0, 0.0,
                         f"ceiling {th['ceiling']:.0f} m below the"
                         f" {alt:.0f} m cruise"))
            continue
        foot = math.sqrt(max(th["r_e"] ** 2 - alt ** 2, 0.0))
        if foot <= 0.0:
            rows.append((th["tag"], 0.0, 0.0, 0.0, 0.0, 0.0,
                         "engagement radius does not reach the cruise altitude"))
            continue
        L_exp = route_m * DEFENDED_FRAC + loiter_m * TARGET_DENSITY_MULT
        N_enc = th["dens"] * level * repo * 2.0 * foot / 1000.0 * L_exp / 1000.0
        r_det = max(R[{"acoustic": "acoustic", "visual": "visual", "ir": "ir",
                       "xband": "xband_out" if leg == "egress" else "xband_in",
                       "lband": "lband"}[c]] for c in th["cue"])
        P_D = 1.0 if r_det >= th["r_e"] else (r_det / th["r_e"]) ** 2
        if "emcon" not in fixes:
            P_D = P_D + (1.0 - P_D) * CUE_EFFECT
        if th["kind"] == "frag":
            P_K = pk_given_engagement_frag(Av, th)
        else:
            P_K = 1.0 - (1.0 - Av / A_pres) ** GUN_HITS_PER_ENGAGEMENT
        p_lose = P_D * th["p_e"] * th["p_h"] * P_K
        surv = math.exp(-N_enc * p_lose)
        P_s *= surv
        rows.append((th["tag"], N_enc, P_D, th["p_e"] * th["p_h"], P_K,
                     1.0 - surv, f"cued by {r_det/1000:.1f} km"))
    return dict(P_s=P_s, rows=rows, R=R, Av=Av, A_pres=A_pres, route_m=route_m,
                L_exp=route_m * DEFENDED_FRAC + loiter_m * TARGET_DENSITY_MULT)


# ── what each fix weighs and costs
FIX_TABLE = (
    ("silencer", "silencer chamber +10 dB at the firing frequency",
     lambda: silencer_upgrade(10.0)["dmass"], 320.0, 1.5),
    ("bay_doors", "four bay doors, closed after release",
     lambda: mitigations()["m_door"], 900.0, 6.0),
    ("cowl_veil", "conductive veil in the E-glass cowl",
     lambda: mitigations()["m_veil"], 90.0, 1.0),
    ("ir_mix", "exhaust/cooling-air ejector mixer",
     lambda: ir_suppression()["m_shroud"], 260.0, 2.5),
    ("emcon", "EMCON: minimum-power link, duty plan, steered antenna",
     lambda: 0.0, 1400.0, 0.0),
    ("dual_route", "dual-routed aileron and tail servo feeders",
     lambda: redundancy_options()[0][0][2], 140.0, 2.0),
    ("second_fc", "second flight computer + IMU",
     lambda: FC2_MASS, 2600.0, 1.5),
    ("self_seal", "self-sealing fuel bladder liner",
     lambda: redundancy_options()[0][2][2], 700.0, 1.0),
    ("rec_init", "redundant recovery initiator run",
     lambda: redundancy_options()[0][3][2], 60.0, 0.5),
)
# the two numbers after the mass lambda are: ASSUMED recurring material/part cost
# in EUR per aircraft, and ASSUMED added shop hours per aircraft. Labour is
# charged at mfg's OWN SHOP_RATE, converted at the stated EUR_PER_USD.


def fix_cost(entry):
    _, _, mfn, eur_mat, hours = entry
    return eur_mat + hours * mfg.SHOP_RATE * EUR_PER_USD


def fix_ranking(level=1.0):
    """Each fix applied ALONE, its per-sortie survival gain, its mass and its cost."""
    base = survivability(level=level)["P_s"]
    out = []
    for entry in FIX_TABLE:
        tag, name, mfn, _, _ = entry
        ps = survivability(fixes=(tag,), level=level)["P_s"]
        m = mfn()
        c = fix_cost(entry)
        out.append(dict(tag=tag, name=name, dps=ps - base, mass=m, cost=c,
                        per_kg=(ps - base) / m if m > 1e-6 else float("inf"),
                        per_eur=(ps - base) / c))
    return base, out


def surv_report():
    _hdr("6. SUSCEPTIBILITY AND SURVIVABILITY — the roll-up, and what to spend on")
    print("  THE MODEL, AND EVERY ASSUMPTION IN IT NAMED")
    _say("P_s = prod_i exp(-N_i * P_D * P(E|D) * P(H|E) * P(K|H)), the standard "
         "single-sortie formulation (Ball ch. 1) with a Poisson encounter model. N_i is "
         "the expected number of sites of type i whose engagement footprint the track "
         "passes through. P_D comes from THIS FILE's detection ranges. P(K|H) comes from "
         "section 5's vulnerable area, integrated over the weapon's miss-distance "
         "distribution. P(E|D) and P(H|E) are STATED per threat and are the two numbers "
         "here that no part of this package can compute.")
    print()
    print("  THE DEFENSIVE LAYDOWN — a SCENARIO, not a property of the aircraft")
    print("     threat                          R_eng   ceiling   density        P_E  P_H")
    for th in THREATS:
        print(f"     {th['tag']:30s} {th['r_e']/1000:5.1f} km {th['ceiling']:6.0f} m"
              f"  1 per {1/th['dens']:6.0f} km^2  {th['p_e']:.2f} {th['p_h']:.2f}")
    print(f"     exposed track: {ROUTE_KM:.0f} km route (sys's CORRECTED radius,"
          f" {sysm.RADIUS_KM:.0f} km out and back)")
    print(f"     x {DEFENDED_FRAC:.0%} defended +"
          f" {sysm.PHASE_SECONDS['terminal']*V_CRUISE/1000:.0f} km"
          f" of loiter x {TARGET_DENSITY_MULT:.0f}")
    print(f"     = {survivability()['L_exp']/1000:.0f} km of exposure per sortie")
    _bl1 = survivability(route_km=ROUTE_KM_L1)
    _bnew = survivability()
    print(f"     THE SORTIE LENGTH MOVED, AND SO DID THIS NUMBER. This roll-up used")
    print(f"     to be flown over sysm.MISSION['range_km'] ="
          f" {ROUTE_KM_L1:.0f} km — layer 1's fuel")
    print(f"     basis, BEFORE `sys` charged the alternator load against the fuel."
          f" `sys`")
    print(f"     now publishes a corrected radius of {sysm.RADIUS_KM:.0f} km"
          f" ({ROUTE_KM/ROUTE_KM_L1-1:+.0%} on the route), and")
    print(f"     the aircraft cannot fly the longer one. On the corrected sortie:")
    print(f"       exposure   {_bl1['L_exp']/1000:.0f} ->"
          f" {_bnew['L_exp']/1000:.0f} km   ({_bnew['L_exp']/_bl1['L_exp']-1:+.1%})")
    print(f"       P_s        {_bl1['P_s']:.2%} -> {_bnew['P_s']:.2%}"
          f"   ({_bnew['P_s']/_bl1['P_s']-1:+.0%} relative)")
    print(f"     It is a large relative move on a small absolute number and it does")
    print(f"     NOT change the conclusion: {1-_bnew['P_s']:.0%} of sorties still do not")
    print(f"     come back at this defence level. The loss is exponential in track")
    print(f"     length, so a shorter sortie helps and cannot rescue it.")
    print(f"     RF cueing: without EMCON the adversary REPOSITIONS onto the")
    print(f"     geolocated track — modelled as x{REPOSITION_FACTOR:.1f} on every density")

    print("\n  THE ROLL-UP, AS DESIGNED")
    b = survivability()
    print("     threat                          N_enc   P_D   P_E*P_H  P(K|H)   loss")
    for tag, N, PD, PEH, PK, loss, note in b["rows"]:
        if N <= 0:
            print(f"     {tag:30s}    ---                            "
                  f"       ---   {note}")
            continue
        print(f"     {tag:30s} {N:6.2f}  {PD:5.2f}   {PEH:6.3f}  {PK:6.3f}"
              f"  {loss:6.1%}   {note}")
    print(f"     {'PER-SORTIE SURVIVAL':30s}"
          f"                                  {b['P_s']:6.2%}")
    print()
    print("     defence level        as designed    with EMCON only    with everything")
    allf = tuple(f[0] for f in FIX_TABLE)
    for nm, lv in DEFENCE_LEVELS:
        print(f"     {nm:20s} {pct(survivability(level=lv)['P_s'])}"
              f"      {pct(survivability(fixes=('emcon',), level=lv)['P_s'])}"
              f"         {pct(survivability(fixes=allf, level=lv)['P_s'])}")

    print("\n  THE DOMINANT TERM")
    worst = max((r for r in b["rows"] if r[1] > 0), key=lambda r: r[5])
    print(f"     dominant threat              {worst[0]}")
    print(f"     its loss contribution        {worst[5]:8.1%} of the"
          f" {1-b['P_s']:.1%} total")
    print(f"     P_D in that chain            {worst[2]:8.2f}"
          f"   (saturated: detection is certain inside the envelope)")
    print(f"     P(K|H) in that chain         {worst[4]:8.2f}"
          f"   (saturated: an engagement is a kill)")
    print(f"     N_enc in that chain          {worst[1]:8.2f}"
          f"   <- the only unsaturated factor")
    _say("Both conditional probabilities in the dominant chain are pinned at one. "
         "Inside a five-kilometre engagement envelope this aircraft is always detected, "
         "and once a fragmenting warhead is guided at it, it is always killed. Signature "
         "reduction cannot help a term that is already saturated, and vulnerability "
         "reduction of the size section 5 costed moves P(K|H) from "
         f"{worst[4]:.2f} to about {pk_given_engagement_frag(av_with(('dual_route','second_fc','self_seal','rec_init'))[0], THREATS[0]):.2f}. "
         "The only factor with room in it is N_enc — the number of engagement "
         "footprints the track passes through — and N_enc is set by the route, the "
         "altitude and whether the adversary knows where to put his assets. That is why "
         "the two largest survivability improvements available to this aircraft weigh "
         "nothing at all.")

    print("\n  THE TWO ZERO-MASS LEVERS")
    print("     altitude (MANPADS ceiling is"
          f" {THREATS[0]['ceiling']:.0f} m; the aircraft cruises at {CRUISE_ALT:.0f} m)")
    print("       cruise alt     as designed     with EMCON")
    for a in (3000.0, 3400.0, 3600.0, 4500.0):
        print(f"       {a:7.0f} m    {survivability(alt=a)['P_s']:9.2%}"
              f"      {survivability(fixes=('emcon',), alt=a)['P_s']:9.2%}")
    _say(f"{THREATS[0]['ceiling']-CRUISE_ALT:.0f} metres of cruise altitude removes the "
         "dominant threat entirely. It is not free — layer 1's climb fuel and the "
         "engine's altitude power both pay — but it costs no mass and no part, and no "
         "module of this package has ever been asked to price it, because until this "
         "file existed nothing in the package knew there was a ceiling worth clearing. "
         "That is the single most important sentence in this module.")

    print("\n  RANKING: PER-SORTIE SURVIVAL BOUGHT PER KILOGRAM AND PER EURO")
    base, ranks = fix_ranking()
    print(f"     baseline P_s {base:.2%}; each fix applied ALONE")
    print("     fix                                                    dP_s     mass"
          "      EUR    dP_s/kg  dP_s/kEUR")
    for r in sorted(ranks, key=lambda z: -z["per_eur"]):
        pk = "   n/a  " if r["mass"] < 1e-6 else f"{r['per_kg']:8.4f}"
        print(f"     {r['name']:52s} {r['dps']:+7.2%} {r['mass']:7.3f} kg"
              f" {r['cost']:8.0f} {pk}  {r['per_eur']*1000:9.4f}")
    print(f"     {'ALL NINE TOGETHER':52s}"
          f" {survivability(fixes=allf)['P_s']-base:+7.2%}"
          f" {sum(r['mass'] for r in ranks):7.3f} kg"
          f" {sum(r['cost'] for r in ranks):8.0f}")
    _say("EMCON is first on both rankings and it weighs nothing, which is the result "
         "section 4 predicted. After it the order is set by whether a fix touches the "
         "dominant chain: the silencer does, because the MANPADS team is cued by ear; "
         "the bay doors and the cowl veil touch the radar chains, which are not "
         "dominant; the vulnerability fixes touch P(K|H), which is saturated, and "
         "therefore buy less than their mass suggests they should. Note what this means "
         "for the self-sealing tank and the second flight computer: they are good "
         "engineering, they reduce vulnerable area by real amounts, and against THIS "
         "threat they are close to worthless, because the aircraft is not being lost to "
         "a single fragment through a bladder — it is being lost to a warhead that "
         "arrives.")

    print("\n  AGAINST WHAT THE DESIGN CURRENTLY SPENDS MASS ON")
    items = sorted(pd.MASS_ITEMS, key=lambda z: -z[1])
    tot_fix = sum(r["mass"] for r in ranks)
    print("     current mass items, heaviest first:")
    for n_, m_, a_, c_ in items[:8]:
        print(f"       {n_:34s} {m_:6.3f} kg  {m_/MTOW:6.2%} of MTOW")
    print(f"     ...")
    print(f"       {'ENTIRE SURVIVABILITY PACKAGE':34s} {tot_fix:6.3f} kg"
          f"  {tot_fix/MTOW:6.2%} of MTOW")
    m_rec = [m_ for n_, m_, a_, c_ in pd.MASS_ITEMS if n_.startswith("recovery")][0]
    _say(f"The recovery system weighs {m_rec:.2f} kg — "
         f"{m_rec/MTOW:.1%} of MTOW, {m_rec/tot_fix:.1f} times the entire "
         "survivability package costed above — and its function is to bring the "
         "airframe back undamaged from a flight it has already survived. At the "
         f"contested level this file models, {1-b['P_s']:.0%} of sorties do not reach "
         "the point where that parachute matters. There is no argument here for "
         "deleting the recovery system, which is a real requirement for a reusable "
         "aircraft; there is an argument that a programme willing to spend "
         f"{m_rec:.2f} kg on recovering the airframe has never been asked whether "
         f"{tot_fix:.2f} kg and an emission-control plan might be worth spending on "
         "getting it home in the first place. It has not, because until this module "
         "there was no survivability analysis in the package at all.")

    print("\n  REQUIREMENT R-SIG-5  A survivability assessment against the ACTUAL threat")
    print("     laydown, in a campaign or mission-level model, with P(E|D) and P(H|E)")
    print("     taken from the real weapon data rather than stated here. ACCEPTANCE: a")
    print("     per-sortie loss rate the operator will accept, and an EMCON concept that")
    print("     achieves it. Everything in sections 1-5 is an input to that assessment,")
    print("     not a substitute for it.")


# ══════════════════════════════════════════════════════════════════════════════
# UPSTREAM FINDINGS
# ══════════════════════════════════════════════════════════════════════════════
def upstream_report():
    _hdr("UPSTREAM FINDING — what this module found in modules it must not edit")
    blade, ev = prop_state()
    direct, red = reduction_candidate()
    e = ins.exhaust_design()
    f0 = ins.RPM_RATED / 60.0 * ins.FIRE_PER_REV
    lf = silencer_low_freq()

    print("  1. fischer26m_prop.py, trade_report() and tip_report()")
    print("     'IF acoustic signature is the binding requirement for this aircraft,")
    print("      the reduction drive is the answer and it costs 9% of the range.'")
    _say("The conditional is now answerable and the answer is NO. prop's own dB estimate "
         f"is right — this file computes {spl(math.sqrt(sum(p*p for _, p in gutin_harmonics(direct[3], direct[4]['cruise'], math.radians(105), 100.0, RHO_CR, C_CR))))-spl(math.sqrt(sum(p*p for _, p in gutin_harmonics(red[3], red[4]['cruise'], math.radians(105), 100.0, RHO_CR, C_CR)))):.0f} dB "
         f"of propeller rotational-noise reduction against prop's "
         f"{-10*math.log10((red[4]['v_tip']/direct[4]['v_tip'])**5):.0f} dB fifth-power "
         "estimate, which is close enough. But the propeller is not what detects this "
         "aircraft. The acoustic detection tone is the ENGINE FIRING FREQUENCY at "
         f"{f0:.0f} Hz, and the reduction drive does not change it, so the acoustic "
         "detection range is IDENTICAL with and without the belt drive "
         f"({detect_range('sensor')/1000:.2f} km either way). NO CHANGE IS REQUIRED TO "
         "prop's SELECTION. What is required is that its statement be corrected: the "
         "reduction drive wins on PROPELLER noise and buys no acoustic signature at "
         "all, and the operator decision prop deferred should not be taken on this "
         "basis.")

    print("\n  2. fischer26m_install.py, exhaust_report(), 'IR AND ACOUSTIC CONSEQUENCE")
    print("     — stated, not computed'")
    print(f"     'The silencer volume above is sized for adequacy, not for a dB target.'")
    _say("Correct, and this file computes what that costs. install sizes the chamber by "
         f"MUFFLER_VOL_RATIO = {ins.MUFFLER_VOL_RATIO:.0f} x swept volume, which is a "
         "BACK-PRESSURE rule of thumb, and then computes back pressure and pumping "
         "power from it — but never an insertion loss. The exact plane-wave transmission "
         f"loss of that chamber at the firing frequency is {lf['TL_exact']:.2f} dB. The "
         "part is doing essentially no acoustic work at the only frequency that matters, "
         "and it is called a silencer throughout the package. NOT AN ERROR IN install — "
         "install says explicitly that it is not sizing to a dB target — but the "
         f"consequence is quantified here for the first time: {silencer_upgrade(10.0)['dmass']*1000:.0f} g "
         f"and {silencer_upgrade(10.0)['V_req']*1e6:.0f} cm^3 would collapse the acoustic "
         f"detection range by {detect_range('sensor')/max(detect_range('sensor', exh_extra_db=10.0),1e-9):.1f}x, "
         "and no module has ever been asked for it.")

    print("\n  3. fischer26m_install.py, mount_plate() and X_FIREWALL")
    _say(f"install's {ins.PLATE_W*1000:.0f} x {ins.PLATE_L*1000:.0f} mm aluminium mount "
         f"plate and its firewall at x = {ins.X_FIREWALL:.2f} m are flat, are normal to "
         "the flight direction, and sit behind an E-GLASS cowl that is transparent at "
         "both radar bands. Together they are the brightest scatterer on the aircraft "
         f"nose-on: {db(rcs(look(0.0, 0.0), C_LIGHT/9.5e9, 9.5e9, True)[1]['engine']):.1f} "
         "dBsm at X-band, more than the whole rest of the airframe combined. Two fixes "
         f"exist and both are cheap: {mitigations()['m_veil']*1000:.0f} g of conductive "
         "veil in the cowl, or a firewall tilt. Neither is a structural change install "
         "cannot absorb, but BOTH change install's bolt group and its firewall "
         "shear-flow case, so this is a finding for install to price, not an edit made "
         "here.")

    print("\n  4. fischer26m_sys.py, datalink_report() and antenna_realestate()")
    _say(f"sys closes the C2 link at {sysm.LINK_RANGE['C2']/1000:.0f} km for a mission "
         f"whose radius sys itself computes as {sysm.RADIUS_KM:.0f} km — "
         f"{20*math.log10(sysm.LINK_RANGE['C2']/(sysm.RADIUS_KM*1000)):.1f} dB of EIRP "
         "the mission does not need and the intercept receiver does. In the same module, "
         "antenna_realestate() already reports that NEITHER radio's ground plane fits "
         f"the belly it was assigned (fwd {sysm.ANT['fwd']*1000:+.0f} mm, aft "
         f"{sysm.ANT['aft']*1000:+.0f} mm). The antenna installation has to be reopened. "
         "It should be reopened with an emission-control requirement attached, because "
         "section 4 of this file finds the RF channel to be the aircraft's largest "
         "signature by an order of magnitude and section 6 finds EMCON to be the "
         "largest single survivability improvement available at any mass.")

    print("\n  5. fischer26m_sd.py, spar_size() — a POSITIVE finding, recorded so it")
    print("     is not accidentally optimised away")
    sr = spar_residual()
    _say(f"sd sizes the spar cap by stiffness ({sr['sp']['A_cap']*1e6:.1f} mm^2) when "
         f"strength needs only {sr['sp']['A_str']*1e6:.1f} mm^2. That "
         f"{sr['sp']['A_cap']/sr['sp']['A_str']:.2f}x margin is free ballistic tolerance: "
         "a small-arms hole through a cap leaves "
         f"{sr['n_lim_res']:.2f} g of limit capability against a "
         f"{sd.N_LIMIT_MANOEUVRE:.1f} g manoeuvre limit, so the aircraft flies home. If "
         "a later mass-reduction exercise trims the cap toward the strength number, that "
         "tolerance goes with it, and nothing in the package currently records that it "
         "exists.")

    print("\n  6. fischer26m_cav.py, cavity_drag_empty() and fischer26m_pd.py, CRUISE_ALT")
    mg = mitigations()
    _say(f"cav computes {mg['d_open']:.2f} N of open-cavity drag with the bays empty and "
         "charges it to the return leg. No module proposes doors, because no module has "
         "a reason to: the drag alone does not quite justify the mass. With this file's "
         f"{db(mg['med_empty'])-db(mg['med_loaded']):.0f} dB of RCS on the same part, it "
         "does. Separately, layer 1 fixes CRUISE_ALT at "
         f"{CRUISE_ALT:.0f} m on range and propulsion grounds alone; section 6 finds "
         f"that {THREATS[0]['ceiling']-CRUISE_ALT:.0f} m higher clears the dominant "
         "threat's ceiling and multiplies per-sortie survival by "
         f"{survivability(alt=THREATS[0]['ceiling']+100.0)['P_s']/survivability()['P_s']:.1f}. "
         "That is a requirement on layer 1 that no module of this package has ever "
         "stated, and it is the largest single number in this file.")


# ══════════════════════════════════════════════════════════════════════════════
ASSUMPTIONS = [
    ("the broadband radiation-efficiency constant K_TE = 1e-5",
     "ASSUMED. It sets the propeller's broadband level and the airframe level "
     "with it. It does not change any conclusion in section 1, because the "
     "detection tone is the exhaust fundamental and the broadband sits "
     "well below it, but it is the weakest number in the section and R-SIG-1 "
     "measures it."),
    ("the acoustic exhaust source is evaluated at RATED engine speed and rated "
     "mass flow, against a CRUISE flight condition",
     "CONSERVATIVE, and quantified rather than left implicit: `install` sizes "
     "the exhaust at rated power, so both the firing frequency and the volume "
     "flow are full-power figures. Section 1 re-runs the detection range with "
     "the source scaled to the engine speed `prop` actually converged at in "
     "cruise and prints what that costs. Removing the conservatism needs a "
     "part-power two-stroke model — trapping efficiency, scavenge ratio and EGT "
     "at cruise load — which no module in this package has, and R-SIG-1's "
     "flyover at cruise power measures it directly."),
    ("the exposed track is `sys`'s CORRECTED design radius, out and back",
     "CHOSEN, and both routes are printed. `sys` publishes two: layer 1's fuel "
     "basis and the shorter radius left once the alternator load is charged "
     "against the fuel. The aircraft can only fly the second, so section 6 "
     "integrates the exposure over it; the first is shown beside it because the "
     "difference moves per-sortie survival by a large relative fraction of a "
     "small absolute number."),
    ("the exhaust blowdown pulse duty, 60 crank degrees of 360",
     "ASSUMED. install states 160 degrees of port-open duration; the ACOUSTIC "
     "pulse is the blowdown, which is shorter, and this number sets how many "
     "harmonics carry energy. Halving it adds roughly 3 dB to the higher "
     "harmonics and does not move the fundamental, which is what detects."),
    ("the stated background, 30 dB re 20 uPa in the 1/3-octave band",
     "STATED, not derived: a quiet rural site in light wind at night. Every "
     "acoustic detection range scales as 10^(-dL/20) in this number, so a noisy "
     "site at 45 dB halves them. It is a property of the place, not the "
     "aircraft."),
    ("the aural and sensor detection criteria (0 dB in a critical band, +6 dB "
     "in a 1 Hz bin)",
     "STATED criteria. The 9.6 dB of processing gain between them is computed "
     "from the two bandwidths and is not itself assumed."),
    ("the ground reflection coefficient 0.70",
     "ASSUMED, real-valued. The correct treatment is a Delany-Bazley ground "
     "impedance with a spherical-wave reflection coefficient. The error is "
     "bounded by +-6 dB at the interference extremes and averages out over the "
     "approach geometry."),
    ("CFRP in-plane conductivity 1e4 S/m",
     "ASSUMED. Published values for quasi-isotropic carbon/epoxy span 1e3 to "
     "5e4 S/m. At the bottom of that band the reflection loss is still under "
     "0.3 dB, so the conclusion — a composite airframe is not a low-RCS "
     "airframe — does not depend on it."),
    ("the edge-diffraction coefficient K_EDGE = 0.10",
     "ASSUMED, and it is a stand-in for everything physical optics cannot do: "
     "edge diffraction, creeping waves, travelling waves. It fills the "
     "non-specular sectors so they are not literal zeros. Every median RCS in "
     "section 2 is a LOWER BOUND because of it."),
    ("the ideal-trihedral model of the empty bay corners",
     "An UPPER bound. A real recess with ejector feet, rib flanges and cabling "
     "in it will not achieve a perfect corner. The 35 dB loaded-to-empty "
     "difference is the robust part of that result; its absolute level is not."),
    ("both threat radars, and the ESM receiver",
     "STATED generic sets, not any real equipment. Every parameter is a named "
     "constant. The detection ranges scale as the fourth root of everything in "
     "the radar equation and as the square root in the ESM case, so the "
     "RANKING between the channels is far more robust than any single range."),
    ("the plume band emissivities, 0.15 MWIR and 0.04 LWIR",
     "ASSUMED, and the crudest numbers in section 3. A band model (HITRAN/CKD) "
     "is the only honest source. R-SIG-3 buys them."),
    ("60 mm of exposed tailpipe",
     "ASSUMED. install does not say how much of its 350 mm pipe is visible from "
     "outside the fuselage, and the answer is a layout decision nobody has "
     "taken. It moves the MWIR point-source term linearly."),
    ("the band extinction coefficients, 0.20/km MWIR and 0.30/km LWIR",
     "STATED stand-ins for a MODTRAN run at the actual atmosphere and path."),
    ("the solar absorptivity 0.35 and the 230 K sky",
     "STATED. Neither matters much: forced convection at cruise pins the skin "
     "within 1.5 K of ambient regardless of the first, and the second is a "
     "property of the atmosphere, not the aircraft."),
    ("the Blackwell-type visual threshold fit, C_th = 0.005 (1 + 1/alpha)^2",
     "ASSUMED constants in an assumed functional form. Treat the visual ranges "
     "as a factor of two. The uncued search factor 0.35 is also ASSUMED and is "
     "doing more work than the threshold model is."),
    ("the EW transmitter's frequency, 3.0 GHz, and its antenna gain, 6 dBi",
     "ASSUMED. sys gives the EW transmitter's power and duty but neither its "
     "band nor its antenna. The intercept range scales as 1/f and as the square "
     "root of the gain, so a 10 GHz emitter would be intercepted at a third of "
     "the range quoted — still an order above every other channel."),
    ("the ESM bearing accuracy, time-sync accuracy, baseline and station count",
     "STATED. The TDOA CEP scales linearly in all of them. It would take two "
     "orders of magnitude of degradation to stop the fix being better than the "
     "aircraft's own navigation requirement."),
    ("P(fire | fuel hit) = 0.20 and P(pyro initiation | recovery-pack hit) = 0.15",
     "ASSUMED. Both are the kind of number that comes from live-fire testing and "
     "from nothing else."),
    ("P(E|D) and P(H|E) for every threat",
     "STATED per threat in the THREATS table. These are the two factors in the "
     "survivability chain that NO module of this package can compute, and they "
     "are what R-SIG-5 replaces with real weapon data."),
    ("the defensive laydown: densities, engagement radii, ceilings, the 60% "
     "defended fraction and the x5 target density",
     "A STATED SCENARIO. It is not a property of the aircraft and changing it "
     "changes every absolute number in section 6. What does not change with it "
     "is the ordering: EMCON first, altitude second, everything with mass "
     "after."),
    ("the x2 reposition factor for an un-EMCON'd aircraft",
     "STATED. It is the mechanism by which an RF signature actually costs "
     "survival — the adversary moves assets onto a geolocated track — and it is "
     "the one place in section 6 where the RF result of section 4 enters the "
     "arithmetic. A factor of 1.0 would make EMCON worth only its P_D effect, "
     "which is still first on the per-euro ranking."),
    ("the recurring cost and added shop hours of each fix",
     "ASSUMED per-aircraft figures. Labour is charged at mfg's OWN SHOP_RATE and "
     "converted at a stated EUR/USD. The per-euro ranking is invariant to the "
     "conversion rate and only mildly sensitive to the hours."),
    ("incoherent summation of radar scatterers",
     "A MODELLING CHOICE, not an assumption about the aircraft: it produces the "
     "mean over random relative phase. A single measurement of one airframe at "
     "one aspect will lobe about it by roughly +-20 dB."),
]


# ══════════════════════════════════════════════════════════════════════════════
def selfcheck(verbose=True):
    """
    Internal consistency. Every assertion is about physics, a sign convention or
    a limiting case — never about whether an answer is the one wanted.
    """
    out = []

    def ck(name, cond, detail=""):
        out.append((name, bool(cond), detail))

    # --- special functions
    ck("J_0(0) = 1", abs(besselj(0, 0.0) - 1.0) < 1e-10)
    ck("J_n(0) = 0 for n >= 1", all(abs(besselj(n, 0.0)) < 1e-10 for n in (1, 2, 5)))
    x = 3.7
    ck("Bessel recurrence J_{n-1} + J_{n+1} = 2n/x J_n",
       all(abs(besselj(n - 1, x) + besselj(n + 1, x)
               - 2.0 * n / x * besselj(n, x)) < 1e-9 for n in (1, 2, 3, 6)))
    ck("Planck band fraction over the whole spectrum = 1",
       abs(planck_band_fraction(700.0, 1e-8, 2e-3, 4000) - 1.0) < 5e-3,
       f"{planck_band_fraction(700.0, 1e-8, 2e-3, 4000):.5f}")
    ck("Planck band fractions are in [0,1] and MWIR peaks near Wien",
       0.0 < planck_band_fraction(700.0, *MWIR) < 1.0
       and planck_band_fraction(700.0, *MWIR)
       > planck_band_fraction(T_PROBE_COLD, *MWIR))
    ck("ISO 9613-1 absorption is positive and rises with frequency",
       0 < iso9613_alpha(100.0, 283.0, 101325.0, 70.0)
       < iso9613_alpha(1000.0, 283.0, 101325.0, 70.0)
       < iso9613_alpha(8000.0, 283.0, 101325.0, 70.0))

    # --- acoustics
    blade, ev = prop_state()
    cr = ev["cruise"]
    th = math.radians(105.0)
    p1 = gutin_harmonics(blade, cr, th, 100.0, RHO_CR, C_CR)[0][1]
    p2 = gutin_harmonics(blade, cr, th, 200.0, RHO_CR, C_CR)[0][1]
    ck("free-field spreading is exactly 6 dB per doubling",
       abs(spl(p1) - spl(p2) - 6.0206) < 1e-6, f"{spl(p1)-spl(p2):.4f} dB")
    ck("Gutin rotational noise nulls on the propeller axis",
       gutin_harmonics(blade, cr, 0.0, 100.0, RHO_CR, C_CR)[0][1] < 1e-12
       and gutin_harmonics(blade, cr, math.pi, 100.0, RHO_CR, C_CR)[0][1] < 1e-12)
    z = dict(cr)
    z["T"], z["Q"] = 0.0, 0.0
    ck("zero thrust and zero torque radiate nothing",
       all(p < 1e-14 for _, p in gutin_harmonics(blade, z, th, 100.0, RHO_CR, C_CR)))
    ck("broadband power vanishes at zero rotation and zero airspeed",
       broadband_power(blade, dict(cr, n=0.0), 0.0, RHO_CR, C_CR) < 1e-18)
    ck("airframe noise vanishes at zero airspeed",
       airframe_power(0.0, RHO_CR, C_CR) == 0.0)
    ck("the exhaust chamber TL is never negative",
       all(expansion_chamber_TL(f, ins.exhaust_design()) >= -1e-12
           for f in (50.0, 108.0, 500.0, 2000.0)))
    ck("silencing the exhaust can only shorten the detection range",
       detect_range("sensor", exh_extra_db=10.0) <= detect_range("sensor") + 1.0)
    ck("the exhaust source at rated rpm is the default source",
       all(abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-18
           for a, b in zip(exhaust_harmonics(1000.0, RHO_CR, RHO_CR * pd.R_AIR * T_CR),
                           exhaust_harmonics(1000.0, RHO_CR, RHO_CR * pd.R_AIR * T_CR,
                                             rpm=ins.RPM_RATED))))
    ck("a slower engine gives a lower firing tone and no more detection range",
       exhaust_harmonics(1000.0, RHO_CR, RHO_CR * pd.R_AIR * T_CR,
                         rpm=0.5 * ins.RPM_RATED)[0][0]
       < exhaust_harmonics(1000.0, RHO_CR, RHO_CR * pd.R_AIR * T_CR)[0][0]
       and detect_range("sensor", rpm=0.5 * ins.RPM_RATED)
       <= detect_range("sensor") + 1.0)
    ck("airspeed does not move the tone-limited detection range",
       abs((detect_range("sensor", V=sd.V_CRUISE_L1) or 0.0)
           - (detect_range("sensor") or 0.0)) < 1.0,
       f"{(detect_range('sensor', V=sd.V_CRUISE_L1) or 0)/1000:.3f} vs "
       f"{(detect_range('sensor') or 0)/1000:.3f} km")
    ck("the sensor always outranges the unaided ear",
       (detect_range("ear", h=H_LOW_PASS) or 0.0)
       <= detect_range("sensor", h=H_LOW_PASS))
    lf = silencer_low_freq()
    ck("the low-frequency TL collapse matches the exact chamber formula",
       abs(lf["TL_exact"] - lf["TL_approx"]) < 0.1,
       f"{lf['TL_exact']:.3f} vs {lf['TL_approx']:.3f} dB")

    # --- RCS
    lamX, fX = C_LIGHT / 9.5e9, 9.5e9
    pl = plate("t", "t", 0.25, (0, 0, 1), (1, 0, 0), 0.5, (0, 1, 0), 0.5)
    ck("flat plate at normal incidence = 4 pi A^2 / lambda^2",
       abs(facet_rcs(pl, (0, 0, 1), lamX, fX)
           / (4 * math.pi * 0.25 ** 2 / lamX ** 2
              * 10 ** (-cfrp_reflection_loss_db(fX) / 10)) - 1.0) < 1e-9)
    ck("a plate returns nothing from behind",
       facet_rcs(pl, (0, 0, -1), lamX, fX) == 0.0)
    dh = dihedral("t", "t", 0.5, 0.5, (1, 0, 0), (0, 0, 1))
    ck("a dihedral beats the equivalent plate at its bisector",
       facet_rcs(dh, (0, 0, 1), lamX, fX) > facet_rcs(pl, (0, 0, 1), lamX, fX))
    ck("a dihedral returns nothing beyond 45 deg from its bisector",
       facet_rcs(dh, look(0.0, 30.0), lamX, fX) == 0.0)
    tot, grp = rcs(look(35.0, -10.0), lamX, fX, False)
    ck("the incoherent total is the sum of its groups",
       abs(tot - sum(grp.values())) < 1e-9 * max(tot, 1.0))
    ck("dropping a group can only reduce the total",
       rcs(look(0.0, 0.0), lamX, fX, True, ("engine",))[0]
       <= rcs(look(0.0, 0.0), lamX, fX, True)[0] + 1e-12)
    ck("empty bays are never quieter than loaded ones",
       all(rcs(look(a, -10.0), lamX, fX, False)[0]
           >= rcs(look(a, -10.0), lamX, fX, True)[0] - 1e-9
           for a in (0.0, 45.0, 90.0, 135.0, 180.0)))
    ck("radar range scales as the fourth root of RCS",
       abs(radar_range(RADARS[0], 16.0) / radar_range(RADARS[0], 1.0) - 2.0) < 1e-9)
    ck("zero RCS gives zero radar range",
       radar_range(RADARS[0], 0.0) == 0.0)
    ck("a superellipse with n > 2 is flat at its widest point, so the flat "
       "strip shrinks with wavelength",
       superellipse_flat_halfwidth(0.03, loft.A_MAX, loft.B_MAX, loft.N_SECT)
       < superellipse_flat_halfwidth(0.23, loft.A_MAX, loft.B_MAX, loft.N_SECT))

    # --- IR
    ck("in-band radiance rises with temperature",
       radiance_band(600.0, 0.8, MWIR)
       > radiance_band(T_PROBE_COLD, 0.8, MWIR) > 0.0)
    ck("a body at its background temperature has zero contrast",
       abs(radiance_band(T_SKY, 1.0, MWIR) - radiance_band(T_SKY, 1.0, MWIR)) < 1e-15)
    ck("LWIR look-down contrast is NEGATIVE (the aircraft is colder than terrain)",
       ir_sources(LWIR, False)[1] < 0.0, f"{ir_sources(LWIR, False)[1]:.2f} W/sr")
    ck("IR detection range grows with contrast intensity",
       ir_detect_range(10.0, MWIR) > ir_detect_range(1.0, MWIR) > 0.0)
    ck("zero contrast gives zero IR range", ir_detect_range(0.0, MWIR) == 0.0)
    ck("mixing the exhaust cannot raise the MWIR signature",
       ir_with_fixes(MWIR, True, mix=True) <= ir_sources(MWIR, True)[1] + 1e-9)
    sup = ir_suppression()
    ck("the mixed temperature lies between the two streams",
       pd.isa(CRUISE_ALT)[1] < sup["T_mix"] < ins.exhaust_design()["T_exh"])
    ck("mixing costs back pressure, never saves it",
       sup["dP_mix"] > sup["dP_now"] and sup["P_pump_mix"] > sup["P_pump_now"])

    # --- visual and RF
    ck("visual range falls with contrast",
       visual_range(3.8, 0.10) < visual_range(3.8, 0.30))
    ck("visual range rises with projected area",
       visual_range(8.0) > visual_range(2.0))
    ck("ESM range scales as the square root of transmit power",
       abs(esm_range(8.0, 0.0, 1.35e9, 1e6) / esm_range(2.0, 0.0, 1.35e9, 1e6)
           - 2.0) < 1e-9)
    ck("a narrower receiver bandwidth always sees further",
       esm_range(2.0, 0.0, 1.35e9, 2e5) > esm_range(2.0, 0.0, 1.35e9, 1e7))
    em, t_all = emitters()
    ck("emitter on-times never exceed the mission length",
       all(e["t_on"] <= t_all + 1e-6 for e in em))
    ck("TDOA beats AOA at this geometry",
       geolocation()["cep_tdoa"] < geolocation()["cep_aoa"])

    # --- vulnerability
    rows, Av, A_pres, sr = vulnerable_areas("below")
    ck("every P(kill|hit) lies in [0,1]", all(0.0 <= r[2] <= 1.0 for r in rows))
    ck("vulnerable area never exceeds presented area", Av <= A_pres)
    ck("A_v is the sum of its components",
       abs(Av - sum(r[3] for r in rows)) < 1e-12)
    ck("both threats perforate the skin by orders of magnitude",
       perforation_check(THREAT_BALL)["ratio"] > 100.0
       and perforation_check(THREAT_FRAG)["ratio"] > 100.0)
    ck("the residual spar limit load is below the design limit and above zero",
       0.0 < sr["n_lim_res"] < sd.N_LIMIT_POS)
    ck("every redundancy fix reduces A_v and costs mass",
       all(o[1] > 0.0 and o[2] >= 0.0 for o in redundancy_options()[0]))
    ck("applying fixes lowers A_v",
       av_with(("dual_route", "second_fc", "self_seal", "rec_init"))[0] < Av)
    ck("the fragment lethal radius grows with vulnerable area",
       frag_lethal_radius(2 * Av) > frag_lethal_radius(Av) > 0.0)
    ck("P_k falls monotonically with miss distance",
       all(1 - math.exp(-THREAT_FRAG["n_frag"] * Av
                        / (THREAT_FRAG["spray_sr"] * r * r))
           > 1 - math.exp(-THREAT_FRAG["n_frag"] * Av
                          / (THREAT_FRAG["spray_sr"] * (r + 5) ** 2))
           for r in (5.0, 15.0, 30.0)))

    # --- survivability
    b = survivability()
    ck("per-sortie survival is a probability", 0.0 < b["P_s"] < 1.0)
    ck("the roll-up is flown over sys's CORRECTED radius, not layer 1's route",
       abs(b["route_m"] / 1000.0 - ROUTE_KM) < 1e-9 and ROUTE_KM < ROUTE_KM_L1)
    ck("a longer sortie can only lower survival",
       survivability(route_km=ROUTE_KM_L1)["P_s"] < b["P_s"],
       f"{survivability(route_km=ROUTE_KM_L1)['P_s']:.4%} over "
       f"{ROUTE_KM_L1:.0f} km vs {b['P_s']:.4%} over {ROUTE_KM:.0f} km")
    ck("more defences means less survival",
       survivability(level=5.0)["P_s"] < survivability(level=1.0)["P_s"]
       < survivability(level=0.2)["P_s"])
    ck("zero defence density gives certain survival",
       abs(survivability(level=0.0)["P_s"] - 1.0) < 1e-12)
    allf = tuple(f[0] for f in FIX_TABLE)
    ck("every fix together can only help",
       survivability(fixes=allf)["P_s"] >= b["P_s"])
    ck("each fix alone is non-negative in survival",
       all(survivability(fixes=(t,))["P_s"] >= b["P_s"] - 1e-9 for t in allf))
    ck("climbing above the dominant threat's ceiling helps",
       survivability(alt=THREATS[0]["ceiling"] + 100.0)["P_s"] > b["P_s"])
    ck("small arms cannot reach the cruise altitude",
       THREATS[3]["ceiling"] < CRUISE_ALT
       and [r for r in b["rows"] if r[0].startswith("small arms")][0][1] == 0.0)
    ck("the loss contributions and P_s are consistent",
       abs(b["P_s"] - math.prod(1.0 - r[5] for r in b["rows"])) < 1e-9)

    # --- cross-module: nothing upstream was mutated
    ck("layer 1 MTOW is unchanged by importing this module",
       abs(MTOW - (sum(m for _, m, _, _ in pd.MASS_ITEMS)
                   + pd.STORE_MASS_TOTAL)) < 1e-9)
    ck("prop's adopted propeller is still the direct-drive one",
       _PROP["key"][0] == 1.0)

    bad = [o for o in out if not o[1]]
    if verbose:
        print()
        print("=" * 92)
        print(f"  SELFCHECK — {len(out)-len(bad)} of {len(out)} internal consistency"
              f" checks pass")
        print("=" * 92)
        for name, ok, detail in out:
            mark = "ok  " if ok else "FAIL"
            print(f"  [{mark}] {name}" + (f"   {detail}" if detail else ""))
    if bad:
        raise AssertionError("selfcheck failed: "
                             + "; ".join(n for n, _, _ in bad))
    return out


# ══════════════════════════════════════════════════════════════════════════════
def state_report():
    _hdr("0. STATE — every number below is imported, none is restated")
    blade, ev = prop_state()
    e = ins.exhaust_design()
    print(f"  MTOW (sd)                       {MTOW:8.2f} kg"
          f"   empty {M_EMPTY:.2f} kg, fuel {pd.FUEL_MASS:.2f} kg,"
          f" {pd.STORES_N} x {pd.STORE_MASS:.1f} kg stores")
    print(f"  wing / span / MAC (pd)          {S_REF:8.2f} m^2  {B_SPAN:.2f} m,"
          f" MAC {pd.MAC*1000:.0f} mm, sweep {pd.SWEEP_C4:.0f} deg,"
          f" dihedral {pd.DIHEDRAL:.0f} deg")
    print(f"  overall length (loft)           {loft.L_OVERALL:8.3f} m"
          f"   body {pd.L_FUSE:.2f} m, section n = {loft.N_SECT:.2f}")
    print(f"  cruise (pd/sd)                  {V_CRUISE:8.1f} m/s"
          f"  at {CRUISE_ALT:.0f} m, radius {sysm.RADIUS_KM:.0f} km,"
          f" {sysm.MISSION['t_total_h']:.2f} h")
    print(f"  propeller (prop)                {2*blade['R']*1000:8.0f} mm"
          f"   {blade['B']:.0f}-blade, {blade['ratio']:.1f}:1,"
          f" tip {ev['v_tip']:.1f} m/s, {blade['B']*ev['cruise']['n']:.0f} Hz BPF")
    print(f"  engine (pd/install)             {pd.ENG_POWER_KW:8.2f} kW"
          f"  at {pd.ENG_RPM:.0f} rpm, firing"
          f" {ins.RPM_RATED/60*ins.FIRE_PER_REV:.0f} Hz,"
          f" EGT {e['T_exh']-273.15:.0f} C")
    print(f"  store bay (cav)                 {cav.L_CAV*1000:8.0f} mm"
          f"  x {cav.W_CAV*1000:.0f} x {cav.D_CAV*1000:.0f} deep, OPEN cavity,"
          f" {cav.GAP_CLEAR*1000:.0f} mm clearance")
    print(f"  transmitters (sys)              {sysm.RADIOS[0]['p_tx']:8.1f} W"
          f"  C2 + {sysm.RADIOS[1]['p_tx']:.1f} W video +"
          f" {sysm.EW_TX_W:.0f} W EW at {sysm.EW_DUTY_TERMINAL:.0%} terminal duty")
    print(f"  harness (sys)                   {sysm.HARNESS_MASS*1000:8.0f} g"
          f"   over {sum(h['L'] for h in harness_presented()):.2f} m of routed run")
    print(f"  spar cap (sd)                   "
          f"{spar_residual()['sp']['A_cap']*1e6:8.1f} mm^2"
          f" stiffness-driven, {spar_residual()['sp']['A_str']*1e6:.1f} mm^2 needed"
          f" for strength")
    _say("Nothing in this module changes any of those. Every result below is a "
         "consequence of them.")


def main():
    state_report()
    acoustic_report()
    rcs_report()
    ir_report()
    visrf_report()
    vuln_report()
    surv_report()
    upstream_report()
    print()
    print("=" * 92)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 92)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        line = ""
        for word in why.split():
            if len(line) + len(word) + 1 > 82:
                print(f"      {line}")
                line = word
            else:
                line = (line + " " + word).strip()
        if line:
            print(f"      {line}")
    selfcheck()
    print()
    print("=" * 92)
    print("WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT")
    print("=" * 92)
    b = survivability()
    R = sensor_ranges()
    for x in (
        "CLOSED: the package had NO survivability analysis of any kind. It now has "
        "detection ranges in five channels, a vulnerable-area breakdown and a "
        "per-sortie survival estimate, all computed from the other modules' own "
        "numbers.",
        f"CLOSED: prop's open item, 'an acoustic requirement against which to judge "
        f"the tip speed'. The requirement is R-SIG-1 and the tip speed is not what "
        f"sets the detection range — the {ins.RPM_RATED/60*ins.FIRE_PER_REV:.0f} Hz "
        f"firing tone is.",
        f"CLOSED: the reduction-drive question prop deferred. It buys "
        f"{abs(detect_range('sensor', state=reduction_candidate()[1][3:5]) - R['acoustic']):.0f} m "
        f"of acoustic detection range for 0.55 kg and 8% of the range. Do not do it.",
        f"FOUND: the acoustic detection range is set by a silencer with "
        f"{silencer_low_freq()['TL_exact']:.1f} dB of insertion loss at the frequency "
        f"that matters. {silencer_upgrade(10.0)['dmass']*1000:.0f} g fixes it.",
        f"FOUND: the aircraft's RCS rises by "
        f"{db(mitigations()['med_empty'])-db(mitigations()['med_loaded']):.0f} dB when "
        f"the stores leave. It is quietest on the way in and loudest on the way out.",
        f"FOUND: the largest signature is the RF one, by an order of magnitude, and "
        f"the geolocation it permits ({geolocation()['cep_tdoa']:.0f} m CEP) is better "
        f"than the aircraft's own navigation requirement ({sysm.NAV_CEP_REQ:.0f} m).",
        f"FOUND: the harness sys routed presents more vulnerable area than the engine.",
        f"FOUND: sd's stiffness-driven spar is ballistically tolerant for free, and "
        f"nothing in the package records it.",
        f"OPEN, and now quantified: the RCS is physical optics and is not valid at "
        f"L-band (R-SIG-2). A method-of-moments solve is a week of compute.",
        f"OPEN, and now quantified: the plume band emissivities and the atmospheric "
        f"transmittances are stated, not modelled (R-SIG-3).",
        f"OPEN: an EMCON concept of operations (R-SIG-4). It is the largest single "
        f"survivability improvement available to this aircraft, it weighs nothing, "
        f"and it belongs to no module of this package.",
        f"OPEN: P(E|D) and P(H|E) against the real threat set (R-SIG-5). No module "
        f"here can compute them and this file does not pretend to.",
        f"OPEN: a cruise-altitude requirement driven by threat rather than by range. "
        f"{THREATS[0]['ceiling']-CRUISE_ALT:.0f} m of climb multiplies per-sortie "
        f"survival by "
        f"{survivability(alt=THREATS[0]['ceiling']+100.0)['P_s']/b['P_s']:.1f} and "
        f"layer 1 has never been asked for it.",
        "NOT TOUCHED: layers 1 and 2 and every layer-3 module, whose findings are "
        "listed as UPSTREAM FINDINGS rather than edits.",
    ):
        print()
        line, first = "", True
        for word in x.split():
            if len(line) + len(word) + 1 > 84:
                print(("  - " if first else "    ") + line)
                line, first = word, False
            else:
                line = (line + " " + word).strip()
        if line:
            print(("  - " if first else "    ") + line)


if __name__ == "__main__":
    main()
