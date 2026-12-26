#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — SIGNATURES, LAYER 3 (`sig`)
=========================================

The aircraft's own passive signatures in four channels — radar cross-section,
infrared, acoustic and visual — computed from the frozen aircraft and its
sibling modules' numbers, then what the altitude choice (300 m vs 3,200 m vs
5,000 m AGL) does to each signature and what it costs in endurance, computed
by calling layer 1's `pd.endurance_at` and `pd.climb_energy_dT`.

WHAT THIS IS
------------
Signature physics at the preliminary-design level for a slow,
battery-electric mapping aircraft: how large each signature is, which
component dominates it, how it scales with altitude, and which test is the
only honest replacement for each computed figure (R-SIG-1..4). Every
signature is computed here from geometry and temperatures that layers 1-2 and
the sibling modules publish; every detection range is a physics range for a
STATED generic sensor class, given as a scale for the signature, not as an
assessment of any real system.

WHAT THIS IS NOT
----------------
Not a threat assessment, not a mission plan, not an RF emission budget and not
a survivability or vulnerability analysis: those are out of scope for this
package and belong to the operator's EMCON and mission-planning process. No
RCS here is a measured or method-of-moments number: physical optics on a
stated facet model is a first-order estimate that is not valid at L-band for
components this size, and the module says so component by component. No IR
figure replaces a radiometric measurement of the built aircraft (R-SIG-2). No
acoustic figure replaces a flyover measurement (R-SIG-3).

METHOD AND SOURCES
------------------
Radar: physical-optics monostatic RCS of flat plates (Knott, Shaeffer and
Tuley, *Radar Cross Section*, 2nd ed., ch. 5-6: sigma = 4 pi A^2 / lambda^2
at normal incidence, sinc pattern off normal), finite cylinders
(sigma = 2 pi a L^2 / lambda broadside), and the exact Mie series for a
perfectly conducting sphere (Ruck et al., *Radar Cross Section Handbook*,
vol. 1, ch. 3) for the turret, which is in its resonance region at L-band.
Incoherent summation over scatterers (the mean over aspect jitter). Detection
range by the fourth-root scaling of the radar equation from a STATED
reference sensor class, capped by the 4/3-earth horizon. Infrared: Planck band
radiance integrated by Simpson's rule; slant-path transmittance by an
exponential-atmosphere grey extinction per band; skin and component
temperatures by forced-convection correlations (Incropera and DeWitt, ch. 7:
flat plate, Whitaker sphere); point-target detection by noise-equivalent
irradiance of a STATED sensor. Acoustic: Gutin's far-field loading-noise
solution for the propeller tones (Gutin 1936, NACA TM 1195), a STATED acoustic
efficiency for the broadband share, spherical spreading and ISO 9613-1
atmospheric absorption along the slant path, A-weighting by IEC 61672, the
Terhardt (1979) threshold of hearing. Visual: Koschmieder contrast
transmission with an aerosol scale height, and a Blackwell/Ricco small-target
threshold; window glint from Fresnel reflectance and the solar radiance.
Altitude cost: layer 1's energy bookkeeping, called — pd.endurance_at with
the h_agl argument re-baseline 2 added on this module's v1 UPSTREAM FINDING
(now CLOSED) — and cross-checked by an independent re-assembly here.

RE-BASELINE 2 (2026-09-28): re-run on the re-baselined aircraft (bigger wing,
longer pod, the adopted N6 turret, pd.T_ONSTATION_REQ); scope unchanged —
passive signatures and the altitude cost only.

Everything assumed rather than derived or cited is marked ASSUMED in the
output and listed in ASSUMPTIONS at the end.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
import math
import io
import contextlib
import fischer26e_pd as pd
import fischer26e_sd as sd


def _sibling(name):
    """Import a layer-3 sibling quietly; None if it is absent or broken."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return __import__(name)
    except Exception:
        return None


prop = _sibling("fischer26e_prop")
inst = _sibling("fischer26e_install")
isr = _sibling("fischer26e_isr")
sy = _sibling("fischer26e_sys")
HAVE_PROP, HAVE_INST, HAVE_ISR, HAVE_SYS = (prop is not None, inst is not None,
                                            isr is not None, sy is not None)


def _num(mod, name, fallback):
    """A sibling's numeric export if the sibling loaded and still exports it as
    a finite number (siblings are re-baselined concurrently: a symbol can
    vanish or go NaN mid-edit), else the stated fallback."""
    v = getattr(mod, name, None) if mod is not None else None
    if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
        return v
    return fallback


def _src(have, name):
    return name if have else "fallback (ASSUMED)"


def _wrap(text, indent="  ", hang="     ", width=96):
    words, lines, cur = text.split(), [], indent
    for w in words:
        if len(cur) + len(w) + 1 > width and cur.strip():
            lines.append(cur.rstrip())
            cur = hang
        cur += w + " "
    if cur.strip():
        lines.append(cur.rstrip())
    return "\n".join(lines)


def _head(title):
    print()
    print("=" * 96)
    print(title)
    print("=" * 96)


def db(x):
    return 10 * math.log10(x)


def undb(x):
    return 10 ** (x / 10)


# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
C_LIGHT = 299792458.0            # m/s, exact (SI)
K_BOLTZ = 1.380649e-23           # J/K, exact (SI 2019)
H_PLANCK = 6.62607015e-34        # J s, exact (SI 2019)
SIGMA_SB = 5.670374419e-8        # W/m^2/K^4, CODATA 2018
T_REF_K = 273.15
H_AGL = pd.H_AGL_DESIGN
H_FIELD = pd.FIELD_ELEV_DESIGN
H_MSL = pd.CRUISE_ALT
V_TAS = pd.V_CRUISE_DESIGN
RHO_CR, T_CR_K, MU_CR = pd.RHO_CR, pd.T_CR, pd.MU_CR
V_CMAX_TAS = sd.V_CMAX / math.sqrt(pd.SIGMA_CR)   # the fastest the 26E flies, TAS at 3,700 m
R_EARTH = _num(sy, "R_EARTH", 6371e3)      # m, mean earth radius (sys, else IUGG)
K_EARTH = _num(sy, "K_EARTH", 4.0 / 3.0)   # effective-earth factor, standard refraction


def radio_horizon_m(h1, h2):
    """4/3-earth line-of-sight distance between two antennas (m). Same law
    `sys` uses; called from there when it is present."""
    if HAVE_SYS:
        try:
            return sy.radio_horizon_m(h1, h2)
        except Exception:
            pass
    return math.sqrt(2 * K_EARTH * R_EARTH * h1) + math.sqrt(2 * K_EARTH * R_EARTH * h2)


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def vunit(a):
    m = math.sqrt(vdot(a, a))
    return (a[0] / m, a[1] / m, a[2] / m)


def look(az_deg, el_deg):
    """Unit vector from the aircraft TOWARD the sensor, body axes x fwd, y
    starboard, z up. az 0 = dead ahead, 90 = starboard; el < 0 = sensor below."""
    a, e = math.radians(az_deg), math.radians(el_deg)
    return (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))


def sinc(x):
    return 1.0 if abs(x) < 1e-12 else math.sin(x) / x


# ─────────────────────────────────────────────────── 1. radar cross-section
# Two bands: X, where every major scatterer is many wavelengths and physical
# optics is a fair first-order answer, and L, where the turret, the masts,
# the booms and the motor are within a wavelength or two of their own size
# and PO is NOT valid. Both are printed; the L-band column is labelled.
F_XBAND = 10.0e9          # Hz, X-band reference (IEEE 8-12 GHz, mid)
F_LBAND = 1.3e9           # Hz, L-band reference (IEEE 1-2 GHz, air-surveillance)
BANDS = (("X", F_XBAND), ("L", F_LBAND))
REFL_CFRP = 0.85          # power reflectivity of a carbon laminate relative to
#                           metal, both bands — ASSUMED (published CFRP plate
#                           measurements run 0.7-0.95 depending on ply angle
#                           and polarisation); the wing, tail, booms and pod
#                           are carbon (layer 1's wet-laid family; the pod
#                           skin is ASSUMED carbon, the conservative choice)
UPPER_SAG_SHARE = 0.75    # share of the SD7062 thickness above the chord line —
#                           ASSUMED from the section's camber; sets the upper-
#                           surface chordwise radius of curvature
JITTER_AZ, JITTER_EL, JITTER_STEP = 10.0, 2.0, 0.5   # deg, the aspect window the
#                           mean RCS is taken over — ASSUMED: a mapping aircraft
#                           in light turbulence and crab wanders by this much
R_GROUND_RADAR = 10.0e3   # m, the ground range of the reference ground radar
#                           that sets the "nose" and "side" elevation — ASSUMED
H_RADAR = 10.0            # m, ground sensor mast height, all channels — ASSUMED
PO_VALID_KA = math.pi     # k x (smallest radius or dimension) at or above which
#                           PO is taken as valid: the dimension is >= half a
#                           wavelength. Below it the scatterer is resonant or
#                           Rayleigh — the ka threshold is a convention, stated
DIPOLE_RES_K = 0.86       # sigma_max / lambda^2 of a resonant thin half-wave wire
#                           broadside (Knott, Shaeffer & Tuley, ch. 3) — CITED
# Reference radars: the RANGE at which each detects a 1 m^2 target at Pd 0.9.
# These are CLASS placeholders, not any real system — ASSUMED.
RADARS = (
    ("X-band counter-UAS surveillance", "X", 1.0, 8.0e3),
    ("X-band SHORAD search / fire control", "X", 1.0, 25.0e3),
    ("L-band air surveillance", "L", 1.0, 120.0e3),
)


def _lam(f):
    return C_LIGHT / f


def rcs_plate(u, lam, n, a_hat, a, b, R_a=None):
    """PO monostatic RCS of an a x b plate (one-sided, normal n, side a along
    a_hat). If R_a is given the plate is singly curved along a with radius
    R_a: within the arc of normals it returns the smaller of the flat-plate
    and the cylinder value (the Fresnel-zone rule); outside, the flat sinc."""
    c = vdot(u, n)
    if c <= 0:
        return 0.0
    k = 2 * math.pi / lam
    b_hat = vcross(n, a_hat)
    ua, ub = vdot(u, a_hat), vdot(u, b_hat)
    flat = 4 * math.pi * (a * b) ** 2 / lam ** 2 * c * c * sinc(k * a * ua) ** 2 * sinc(k * b * ub) ** 2
    if R_a is None:
        return flat
    half_arc = math.asin(min(1.0, a / (2 * R_a)))
    psi = math.atan2(ua, c)                    # in-plane angle from the mid-chord normal
    if abs(psi) <= half_arc:
        c_b = math.sqrt(max(0.0, 1 - ub * ub))
        cyl = k * R_a * b * b * c_b * sinc(k * b * ub) ** 2
        flat0 = 4 * math.pi * (a * b) ** 2 / lam ** 2 * c_b ** 2 * sinc(k * b * ub) ** 2
        return min(flat0, cyl)
    return flat


def rcs_cylinder(u, lam, axis, a, L):
    """PO finite cylinder, radius a, length L (Knott eq. 5.24):
    sigma = k a L^2 cos(th) sinc^2(k L sin th), th from broadside."""
    k = 2 * math.pi / lam
    s = abs(vdot(u, axis))
    cth = math.sqrt(max(0.0, 1 - s * s))
    return k * a * L * L * cth * sinc(k * L * s) ** 2


def rcs_flat_plate_normal(A, lam):
    """The textbook closed form sigma = 4 pi A^2 / lambda^2 (selfcheck target)."""
    return 4 * math.pi * A * A / lam ** 2


def _sph_jn_down(nmax, x):
    """Spherical Bessel j_0..j_nmax by Miller's downward recurrence."""
    start = nmax + 20 + int(math.sqrt(x) * 4)
    jp1, j = 0.0, 1e-30
    vals = [0.0] * (start + 1)
    vals[start] = j
    for n in range(start, 0, -1):
        jm1 = (2 * n + 1) / x * j - jp1
        jp1, j = j, jm1
        vals[n - 1] = j
        if abs(j) > 1e250:                 # rescale to stay in range
            vals = [v * 1e-250 for v in vals]
            jp1 *= 1e-250
            j *= 1e-250
    j0 = math.sin(x) / x
    j1 = math.sin(x) / x ** 2 - math.cos(x) / x
    scale = j0 / vals[0] if abs(j0) > abs(j1) else j1 / vals[1]
    return [v * scale for v in vals[:nmax + 1]]


def _sph_yn_up(nmax, x):
    y = [-math.cos(x) / x, -math.cos(x) / x ** 2 - math.sin(x) / x]
    for n in range(1, nmax):
        y.append((2 * n + 1) / x * y[n] - y[n - 1])
    return y[:nmax + 1]


def mie_pec_sphere(a, lam):
    """Exact monostatic RCS (m^2) of a perfectly conducting sphere, radius a,
    by the Mie series (Ruck vol. 1 ch. 3; Bohren & Huffman with m -> inf):
    sigma = (pi a^2 / x^2) |sum (-1)^n (2n+1)(a_n - b_n)|^2,
    a_n = psi_n'/xi_n', b_n = psi_n/xi_n, x = ka."""
    x = 2 * math.pi * a / lam
    N = int(x + 4 * x ** (1 / 3) + 2)
    j = _sph_jn_down(N + 1, x)
    y = _sph_yn_up(N + 1, x)
    s = 0j
    for n in range(1, N + 1):
        psi = x * j[n]
        psim = x * j[n - 1]
        xi = x * complex(j[n], y[n])
        xim = x * complex(j[n - 1], y[n - 1])
        dpsi = psim - n * psi / x
        dxi = xim - n * xi / x
        an, bn = dpsi / dxi, psi / xi
        s += (-1) ** n * (2 * n + 1) * (an - bn)
    return math.pi * a * a / x ** 2 * abs(s) ** 2, x


def _segment_frac(d_over_a):
    """Area fraction of a circle of radius a below a chord at height d above
    its centre (d/a in [-1, 1])."""
    d = max(-1.0, min(1.0, d_over_a))
    return (math.acos(-d) + d * math.sqrt(1 - d * d)) / math.pi


# The facet model. Every dimension is layer 1's (pd), the sibling's where one
# exists, or marked. Scatterer = (name, kind, params, reflectivity, validity dim).
_MGC = pd.S_REF / pd.B_SPAN                      # mean geometric chord: equal-area rectangle
_INC = math.radians(pd.INCIDENCE)
_GAM = math.radians(pd.DIHEDRAL)
_CHORD_AFT = (-math.cos(_INC), 0.0, -math.sin(_INC))   # LE -> TE, trailing edge low
MOTOR_D = _num(inst, "MOTOR_D", 0.106)   # m, outrunner can (install, else class figure)
MOTOR_L = _num(inst, "MOTOR_L", 0.0405)
POD_A = pd.D_POD_EQ / 2
# the motor sits behind the pod on its axis: it is shadowed from the nose
# sector whose elevation is shallower than the pod's own half-depth over its length
MOTOR_SHADOW_EL = math.degrees(math.atan((POD_A + MOTOR_D / 2) / pd.L_POD))
TURRET_A = pd.GIMBAL_D / 2
TURRET_CUT = 1 - 2 * pd.GIMBAL_EXPOSED           # belly-line height above the centre / a
DOME_A = pd.DOME_D / 2


def _panel(side, surface):
    """Wing half-panel, side +1 starboard / -1 port, surface 'lower'/'upper'."""
    b_hat = (0.0, side * math.cos(_GAM), math.sin(_GAM))
    n_up = vunit(vcross(b_hat, _CHORD_AFT)) if side > 0 else vunit(vcross(_CHORD_AFT, b_hat))
    if n_up[2] < 0:
        n_up = (-n_up[0], -n_up[1], -n_up[2])
    n = n_up if surface == "upper" else (-n_up[0], -n_up[1], -n_up[2])
    share = UPPER_SAG_SHARE if surface == "upper" else 1 - UPPER_SAG_SHARE
    sag = pd.TC_WING * share * _MGC
    R = _MGC ** 2 / (8 * sag)
    return n, _CHORD_AFT, _MGC, pd.B_SPAN / 2, R


def _tail_plate(n, chord, span):
    sag = pd.TC_TAIL / 2 * chord
    return n, (-1.0, 0.0, 0.0), chord, span, chord ** 2 / (8 * sag)


def scatterers():
    """[(name, fn(u, lam) -> m^2, smallest dimension m)] for the whole aircraft."""
    out = []
    for side, sname in ((1, "stbd"), (-1, "port")):
        for surf in ("lower", "upper"):
            n, ah, a, b, R = _panel(side, surf)
            out.append((f"wing {sname} {surf} surface",
                        (lambda u, lam, n=n, ah=ah, a=a, b=b, R=R:
                         REFL_CFRP * rcs_plate(u, lam, n, ah, a, b, R)), pd.TC_WING * _MGC))
    for surf, nz in (("lower", -1.0), ("upper", 1.0)):
        n, ah, a, b, R = _tail_plate((0.0, 0.0, nz), pd.C_HT, pd.B_HT)
        out.append((f"horizontal tail {surf}",
                    (lambda u, lam, n=n, ah=ah, a=a, b=b, R=R:
                     REFL_CFRP * rcs_plate(u, lam, n, ah, a, b, R)), pd.TC_TAIL * pd.C_HT))
    for fin in (1, -1):
        for face in (1, -1):
            n, ah, a, b, R = _tail_plate((0.0, float(face), 0.0), pd.C_VT, pd.B_VT)
            out.append((f"fin {'stbd' if fin > 0 else 'port'} {'outer' if face == fin else 'inner'} face",
                        (lambda u, lam, n=n, ah=ah, a=a, b=b, R=R:
                         REFL_CFRP * rcs_plate(u, lam, n, ah, a, b, R)), pd.TC_TAIL * pd.C_VT))
    out.append(("pod barrel (cylinder)",
                lambda u, lam: REFL_CFRP * rcs_cylinder(u, lam, (1.0, 0.0, 0.0), POD_A, pd.L_POD - POD_A),
                pd.D_POD_EQ))
    out.append(("pod nose cap (hemisphere)",
                lambda u, lam: (REFL_CFRP * math.pi * POD_A ** 2 if u[0] > 0 else 0.0), pd.D_POD_EQ))
    for bm in ("stbd", "port"):
        out.append((f"tail boom {bm}",
                    lambda u, lam: REFL_CFRP * rcs_cylinder(u, lam, (1.0, 0.0, 0.0), pd.BOOM_D / 2, pd.L_TAIL),
                    pd.BOOM_D))
    out.append(("turret (PEC sphere, Mie)", _turret, pd.GIMBAL_D))
    out.append(("Starlink Mini array (flat plate)",
                lambda u, lam: rcs_plate(u, lam, (0.0, 0.0, 1.0), (1.0, 0.0, 0.0),
                                         pd.STARLINK_L, pd.STARLINK_W), pd.STARLINK_T))
    out.append(("dorsal dome (hemisphere)",
                lambda u, lam: math.pi * DOME_A ** 2 * max(0.0, 0.5 + 0.5 * u[2]), pd.DOME_D))
    n_masts = 3 * pd.MAST_GIMBAL_N
    out.append((f"mast antennas ({n_masts}, vertical)", _masts, pd.MAST_D))
    out.append(("mast-gimbal pods (2, spheres)",
                lambda u, lam: pd.MAST_GIMBAL_N * mie_pec_sphere(pd.MAST_GIMBAL_D / 2, lam)[0]
                * (1.0 if u[2] < 0 else _segment_frac(-u[2])), pd.MAST_GIMBAL_D))
    out.append(("motor can (cylinder)", _motor, MOTOR_D))
    return out


_MIE_CACHE = {}


def _mie(a, lam):
    key = (round(a, 9), round(lam, 12))
    if key not in _MIE_CACHE:
        _MIE_CACHE[key] = mie_pec_sphere(a, lam)[0]
    return _MIE_CACHE[key]


def _turret(u, lam):
    """Exact sphere RCS times the projected fraction below the belly line:
    all of it from below, the segment below the cut from the side, nothing
    from above (interpolated in sin(el))."""
    side_frac = _segment_frac(TURRET_CUT)
    if u[2] >= 0:
        vis = side_frac * (1 - u[2])
    else:
        vis = side_frac + (1 - side_frac) * (-u[2])
    return _mie(TURRET_A, lam) * vis


def _masts(u, lam):
    """Six vertical masts: PO cylinder, or the resonant-wire bound when that is
    larger (a 0.3 m wire is ~1.3 lambda at L-band). Conservative max()."""
    n = 3 * pd.MAST_GIMBAL_N
    po = rcs_cylinder(u, lam, (0.0, 0.0, 1.0), pd.MAST_D / 2, pd.MAST_L)
    k = 2 * math.pi / lam
    s = abs(u[2])
    res = DIPOLE_RES_K * lam ** 2 * (1 - s * s) ** 2 if k * pd.MAST_D / 2 < 1 else 0.0
    return n * max(po, res)


def _motor(u, lam):
    el = math.degrees(math.asin(max(-1.0, min(1.0, u[2]))))
    if u[0] > 0 and abs(el) < MOTOR_SHADOW_EL:
        return 0.0
    return rcs_cylinder(u, lam, (1.0, 0.0, 0.0), MOTOR_D / 2, MOTOR_L)


SCATTERERS = scatterers()


def rcs_total(u, lam, detail=False):
    """Incoherent sum over scatterers (m^2)."""
    parts = [(name, fn(u, lam)) for name, fn, _d in SCATTERERS]
    tot = sum(v for _, v in parts)
    return (tot, parts) if detail else tot


def rcs_mean(az, el, lam, detail=False):
    """Mean RCS over the aspect jitter window (deterministic grid)."""
    n_az = int(round(2 * JITTER_AZ / JITTER_STEP)) + 1
    n_el = int(round(2 * JITTER_EL / JITTER_STEP)) + 1
    acc, acc_parts, cnt = 0.0, {}, 0
    for i in range(n_az):
        for j in range(n_el):
            e = max(-90.0, min(90.0, el - JITTER_EL + j * JITTER_STEP))
            u = look(az - JITTER_AZ + i * JITTER_STEP, e)
            t, parts = rcs_total(u, lam, detail=True)
            acc += t
            for nm, v in parts:
                acc_parts[nm] = acc_parts.get(nm, 0.0) + v
            cnt += 1
    if detail:
        return acc / cnt, {k: v / cnt for k, v in acc_parts.items()}
    return acc / cnt


EL_GROUND_RADAR = -math.degrees(math.atan2(H_AGL - H_RADAR, R_GROUND_RADAR))
ASPECTS = (("nose", 0.0, EL_GROUND_RADAR),
           ("side", 90.0, EL_GROUND_RADAR),
           ("tail", 180.0, EL_GROUND_RADAR),
           ("below (nadir)", 0.0, -90.0),
           ("above (look-down)", 0.0, 60.0))


def rcs_table():
    """{(aspect, band): (mean m^2, peak m^2, parts dict)}"""
    out = {}
    for name, az, el in ASPECTS:
        for band, f in BANDS:
            lam = _lam(f)
            mean, parts = rcs_mean(az, el, lam, detail=True)
            peak = rcs_total(look(az, el), lam)
            out[(name, band)] = (mean, peak, parts)
    return out


RCS = rcs_table()


def radar_range(sigma, R_ref, sigma_ref=1.0, h_target=H_AGL):
    """Radar-equation fourth-root scaling from the reference radar, capped by
    the 4/3-earth horizon between the radar mast and the target."""
    return min(R_ref * (sigma / sigma_ref) ** 0.25, radio_horizon_m(H_RADAR, h_target))


RCS_SIDE_X = RCS[("side", "X")][0]
RCS_NOSE_X = RCS[("nose", "X")][0]
RCS_BELOW_X = RCS[("below (nadir)", "X")][0]
RCS_SIDE_L = RCS[("side", "L")][0]
RCS_NOSE_L = RCS[("nose", "L")][0]
RCS_BELOW_L = RCS[("below (nadir)", "L")][0]
RCS_TURRET_X = _mie(TURRET_A, _lam(F_XBAND))
RCS_TURRET_L = _mie(TURRET_A, _lam(F_LBAND))
RCS_STARLINK_X_NORMAL = rcs_flat_plate_normal(pd.STARLINK_L * pd.STARLINK_W, _lam(F_XBAND))


def po_validity():
    """[(scatterer, k*d/2 at X, at L, valid X, valid L)] where d is the
    smallest governing dimension."""
    rows = []
    for name, _fn, d in SCATTERERS:
        kx = math.pi * d / _lam(F_XBAND)
        kl = math.pi * d / _lam(F_LBAND)
        rows.append((name, kx, kl, kx >= PO_VALID_KA, kl >= PO_VALID_KA))
    return rows


PO_VALIDITY = po_validity()
PO_INVALID_L = [r[0] for r in PO_VALIDITY if not r[4]]


def _worst_ground_rcs(band):
    """Largest mean RCS over the three ground-radar aspects — what the radar
    range table is built on (the aircraft orbits: every aspect comes round)."""
    return max(RCS[(a, band)][0] for a in ("nose", "side", "tail"))


RADAR_RANGES = [(name, band, R_ref, radar_range(_worst_ground_rcs(band), R_ref, s_ref))
                for name, band, s_ref, R_ref in RADARS]


def radar_report():
    _head("1. RADAR CROSS-SECTION — physical optics on a stated facet model, X and L band")
    print(_wrap(f"Facets: two wing half-panels (equal-area rectangles {_MGC:.3f} x {pd.B_SPAN/2:.3f} m, "
                f"dihedral {pd.DIHEDRAL:.1f} deg, incidence {pd.INCIDENCE:.1f} deg), each surface singly curved "
                f"chordwise; horizontal tail {pd.C_HT:.3f} x {pd.B_HT:.3f} m; two fins {pd.C_VT:.3f} x "
                f"{pd.B_VT:.3f} m, both faces; pod barrel {pd.D_POD_EQ*1000:.0f} mm x {pd.L_POD:.2f} m with a "
                f"hemispherical nose; two booms {pd.BOOM_D*1000:.0f} mm x {pd.L_TAIL:.2f} m; turret sphere "
                f"{pd.GIMBAL_D*1000:.0f} mm ({pd.GIMBAL_EXPOSED:.0%} exposed); Starlink array "
                f"{pd.STARLINK_L*1000:.0f} x {pd.STARLINK_W*1000:.0f} mm flat plate, dorsal; dome "
                f"{pd.DOME_D*1000:.0f} mm; {3*pd.MAST_GIMBAL_N} masts {pd.MAST_D*1000:.0f} mm x "
                f"{pd.MAST_L*1000:.0f} mm; motor can {MOTOR_D*1000:.0f} x {MOTOR_L*1000:.1f} mm "
                f"({_src(HAVE_INST, 'install')}). Carbon surfaces at {REFL_CFRP:.2f} of metal reflectivity "
                f"(ASSUMED); pack and avionics are inside a carbon pod and are not scatterers. Incoherent "
                f"sum; mean over a +/-{JITTER_AZ:.0f} deg az x +/-{JITTER_EL:.0f} deg el window (ASSUMED)."))
    print(f"  ground radar at {R_GROUND_RADAR/1000:.0f} km ground range, mast {H_RADAR:.0f} m: sees the aircraft at "
          f"{-EL_GROUND_RADAR:.1f} deg elevation from {H_AGL:,.0f} m AGL")
    print()
    print(f"  {'aspect':20s}{'band':>5s}{'mean m^2':>11s}{'dBsm':>7s}{'peak m^2':>11s}   largest contributors (mean m^2)")
    for name, _az, _el in ASPECTS:
        for band, _f in BANDS:
            mean, peak, parts = RCS[(name, band)]
            top = sorted(parts.items(), key=lambda kv: -kv[1])[:2]
            tops = ", ".join(f"{k} {v:.3g}" for k, v in top if v > 0)
            flag = "  [PO INVALID]" if band == "L" else ""
            print(f"  {name:20s}{band:>5s}{mean:11.4g}{db(mean):7.1f}{peak:11.4g}   {tops}{flag}")
    print()
    print(f"  turret, exact PEC sphere (Mie): X ka {2*math.pi*TURRET_A/_lam(F_XBAND):.1f} -> "
          f"{RCS_TURRET_X:.4f} m^2 ({RCS_TURRET_X/(math.pi*TURRET_A**2):.2f} x pi a^2, optical); "
          f"L ka {2*math.pi*TURRET_A/_lam(F_LBAND):.2f} -> {RCS_TURRET_L:.4f} m^2 "
          f"({RCS_TURRET_L/(math.pi*TURRET_A**2):.2f} x pi a^2, RESONANCE)")
    print(f"  Starlink array at normal incidence (from directly above): 4 pi A^2/lambda^2 = "
          f"{RCS_STARLINK_X_NORMAL:.1f} m^2 ({db(RCS_STARLINK_X_NORMAL):+.1f} dBsm) at X — the largest "
          f"single specular on the aircraft, and invisible from the ground")
    print()
    print("  PO validity: k x (half the governing dimension) >= pi, i.e. the dimension >= lambda/2")
    print(f"  {'scatterer':38s}{'ka X':>8s}{'ka L':>8s}   X     L")
    for name, kx, kl, vx, vl in PO_VALIDITY:
        print(f"  {name:38s}{kx:8.2f}{kl:8.2f}   {'ok' if vx else 'NO':5s} {'ok' if vl else 'NO'}")
    print(_wrap(f"PO IS NOT VALID AT L-BAND for this aircraft: {len(PO_INVALID_L)} of {len(SCATTERERS)} "
                f"scatterer groups are below half a wavelength in their governing dimension at "
                f"{_lam(F_LBAND)*100:.0f} cm (the booms, the masts, the motor, the wing and tail edges in "
                f"thickness). The turret is replaced by the exact Mie series and the masts by the resonant-wire "
                f"bound, which is what the L column carries; the rest of the L column is an order-of-magnitude "
                f"figure. A method-of-moments run on the loft, or a range measurement, is the only honest "
                f"L-band number (R-SIG-1)."))
    print()
    print(f"  detection range, fourth-root scaling from each CLASS reference radar (1 m^2 at R_ref, ASSUMED),")
    print(f"  on the largest mean ground-aspect RCS, capped at the {radio_horizon_m(H_RADAR, H_AGL)/1000:.0f} km horizon:")
    print(f"  {'radar class':40s}{'band':>5s}{'R_ref km':>10s}{'sigma m^2':>11s}{'R_det km':>10s}")
    for name, band, R_ref, R in RADAR_RANGES:
        print(f"  {name:40s}{band:>5s}{R_ref/1000:10.1f}{_worst_ground_rcs(band):11.4g}{R/1000:10.1f}")
    print(_wrap(f"Radial speed is at most {V_TAS:.1f} m/s TAS at cruise and {V_CMAX_TAS:.1f} m/s at V_Cmax — the "
                f"speed band of birds. Radars that reject slow targets as clutter or birds may not DECLARE the "
                f"26E at the ranges above; that is a classification question and no credit is taken for it."))


# ─────────────────────────────────────────────────────────── 2. infrared
# An electric aircraft has no exhaust plume and no hot metal tailpipe. What
# it has is (a) an airframe skin at very nearly ambient air temperature seen
# against a sky whose radiance, looking up through a thin atmosphere, is far
# below that of the air around the aircraft, and (b) a handful of warm
# components. Both are computed; the answer is which of them dominates, per
# band, and how far away a stated ground sensor sees the sum.
MWIR_LO = _num(isr, "MWIR_BAND_LO", 3.7e-6)     # m (isr's cooled-MWIR band)
MWIR_HI = _num(isr, "MWIR_BAND_HI", 4.8e-6)
LWIR_LO, LWIR_HI = 8.0e-6, 12.0e-6                     # m, the LWIR window — class convention
IR_BANDS = (("MWIR", MWIR_LO, MWIR_HI), ("LWIR", LWIR_LO, LWIR_HI))
BETA0_IR = {"MWIR": 0.15e-3, "LWIR": 0.25e-3}          # 1/m, sea-level band-mean extinction,
#                           clear mid-latitude air — ASSUMED grey (the band is not grey;
#                           this is the single largest simplification in section 2)
H_SCALE_IR = (_num(isr, "H2O_SCALE_KM", 2.0)) * 1e3   # m, water-vapour scale height
EPS_SKIN = _num(inst, "EMISSIVITY", 0.90)      # painted/laminate skin emissivity
EPS_MOTOR = 0.80          # anodised outrunner can — ASSUMED (bare aluminium would be ~0.1)
EPS_GROUND = 0.95         # terrain, broadband and in band — ASSUMED
DT_SKY_EFFECTIVE_K = 30.0         # K, broadband clear-sky effective temperature depression below
#                           the local air at 3-5 km — ASSUMED, sets the upper-skin balance only
PR_AIR = 0.71
ENSQUARED = 0.6           # share of a point target's energy on its peak pixel — ASSUMED (PSF + phasing)
SNR_DET_IR = 6.0          # detection threshold SNR for a point target, Pd ~0.9 at a low
#                           false-alarm rate — ASSUMED (the Rose criterion is ~5)
Z_TOP_ATM = 30.0e3        # m, top of the radiating atmosphere for the path integral
N_PATH = 240              # steps in the path-radiance integral
T_SUN_K = 5772.0          # K, solar effective temperature (IAU 2015 nominal)
R_SUN, AU = 6.957e8, 1.495978707e11                     # m (IAU 2015 nominal; IAU 2012 exact)
# Ground IR sensors: (name, band, pixel pitch m, focal length m, NETD K). CLASS
# placeholders; the first is the cooled MWIR camera the 26E itself carries.
IR_SENSORS = [
    ("cooled MWIR camera, narrow FOV (= the 26E's own)", "MWIR",
     _num(isr, "MWIR_PITCH", 15e-6),
     _num(isr, "MWIR_F_ZOOM_NARROW", 0.3),
     _num(isr, "MWIR_NETD_K", 0.03)),
    ("uncooled LWIR thermal sight", "LWIR", 12e-6, 0.100, 0.050),   # ASSUMED class
    ("uncooled LWIR wide-area camera", "LWIR", 12e-6, 0.025, 0.050),  # ASSUMED class
]


def planck_band(T, lo, hi, n=200):
    """Band radiance W/(m^2 sr) of a blackbody at T, Simpson's rule."""
    c1 = 2 * H_PLANCK * C_LIGHT ** 2
    c2 = H_PLANCK * C_LIGHT / K_BOLTZ
    h = (hi - lo) / n
    s = 0.0
    for i in range(n + 1):
        lam = lo + i * h
        x = c2 / (lam * T)
        f = c1 / lam ** 5 / math.expm1(x) if x < 700 else 0.0
        s += f * (1 if i in (0, n) else (4 if i % 2 else 2))
    return s * h / 3


def dplanck_dT(T, lo, hi):
    d = 0.01
    return (planck_band(T + d, lo, hi) - planck_band(T - d, lo, hi)) / (2 * d)


def air_k(T_K):
    """Air conductivity: install's law when present, else the same power law."""
    if HAVE_INST:
        try:
            return inst.air_k(T_K)
        except Exception:
            pass
    return 0.0241 * (T_K / T_REF_K) ** 0.81


def h_plate(L, V=V_TAS, rho=RHO_CR, mu=MU_CR, T=T_CR_K):
    """Average forced-convection coefficient on a plate of length L:
    Incropera 7.30 laminar, 7.38 mixed above Re 5e5."""
    Re = rho * V * L / mu
    if Re < 5e5:
        Nu = 0.664 * Re ** 0.5 * PR_AIR ** (1 / 3)
    else:
        Nu = (0.037 * Re ** 0.8 - 871) * PR_AIR ** (1 / 3)
    return Nu * air_k(T) / L


def h_sphere(D, V=V_TAS, rho=RHO_CR, mu=MU_CR, T=T_CR_K):
    """Whitaker (Incropera 7.56) average coefficient on a sphere, mu/mu_s = 1."""
    Re = rho * V * D / mu
    Nu = 2 + (0.4 * Re ** 0.5 + 0.06 * Re ** (2 / 3)) * PR_AIR ** 0.4
    return Nu * air_k(T) / D


def h_rad(T, eps):
    return 4 * eps * SIGMA_SB * T ** 3


def skin_balance(T_air, E_in, h, eps=EPS_SKIN):
    """Skin temperature with convection to the air and radiation exchange with
    an incident broadband irradiance E_in (W/m^2), bisection."""
    lo, hi = T_air - 80, T_air + 80
    for _ in range(80):
        T = 0.5 * (lo + hi)
        net = h * (T - T_air) + eps * (SIGMA_SB * T ** 4 - E_in)
        if net > 0:
            hi = T
        else:
            lo = T
    return 0.5 * (lo + hi)


def optical_depth(band, z1, z2, sin_el):
    """Grey exponential-atmosphere optical depth along a straight slant path."""
    b0, H = BETA0_IR[band], H_SCALE_IR
    if sin_el < 1e-6:
        return b0 * math.exp(-z1 / H) * abs(z2 - z1)
    return b0 * H / sin_el * abs(math.exp(-z1 / H) - math.exp(-z2 / H))


def path_radiance(band, z0, z1, sin_el, dT=0.0):
    """Radiance emitted by the air between altitudes z0 and z1 along a ray of
    elevation asin(sin_el) and transmitted to z0: integral of
    beta(z) B(T(z)) tau(z0 -> s) ds. No scattering (thermal IR)."""
    lo, hi = next((l, h) for b, l, h in IR_BANDS if b == band)
    ds = (z1 - z0) / sin_el / N_PATH
    L, tau = 0.0, 1.0
    for i in range(N_PATH):
        s_mid = (i + 0.5) * ds
        z = z0 + s_mid * sin_el
        beta = BETA0_IR[band] * math.exp(-z / H_SCALE_IR)
        T = pd.isa(min(z, 11000.0), dT)[1]         # isothermal above the tropopause
        dtau = beta * ds
        L += tau * (1 - math.exp(-dtau)) * planck_band(T, lo, hi, n=40)
        tau *= math.exp(-dtau)
    return L, tau


def ir_sources(h_agl=H_AGL, dT=0.0):
    """The warm components and the skin, at altitude: list of dicts with
    name, T (K), eps, A_plan (visible from directly below, m^2), A_side
    (visible from the side, m^2)."""
    z = H_FIELD + h_agl
    rho, T_air, mu = pd.isa(z, dT)
    V = pd.cruise_point(MTOW, rho, mu)[0]
    T_gnd = pd.isa(H_FIELD, dT)[1]
    E_gnd = EPS_GROUND * SIGMA_SB * T_gnd ** 4
    E_sky = SIGMA_SB * (T_air - DT_SKY_EFFECTIVE_K) ** 4
    h_w = h_plate(_MGC, V, rho, mu, T_air)
    T_belly = skin_balance(T_air, E_gnd, h_w)
    T_top = skin_balance(T_air, E_sky, h_w)
    dT_amb = T_air - T_CR_K                          # component rises held above ambient
    src = []
    A_plan = pd.S_REF + pd.S_HT + pd.D_POD_EQ * pd.L_POD + 2 * pd.BOOM_D * pd.L_TAIL
    A_side = (pd.D_POD_EQ * pd.L_POD + 2 * pd.S_VT + 2 * pd.BOOM_D * pd.L_TAIL
              + pd.TC_WING * _MGC * pd.B_SPAN)
    src.append(dict(name="airframe skin (belly / flanks)", T=T_belly, eps=EPS_SKIN,
                    A_plan=A_plan, A_side=A_side, basis="convective + radiative balance"))
    # motor can (install's thermal model when it loads and still runs, else a placeholder)
    try:
        if not HAVE_INST:
            raise LookupError("install absent")
        D_cr = pd.power_required_level(MTOW, V_TAS, RHO_CR, MU_CR)[3]
        rpm = _num(prop, "RPM_CRUISE", pd.prop_rpm_at(V_TAS, D_cr * V_TAS / pd.ETA_PROP_CRUISE))
        V_cool = inst.WAKE_VELOCITY_FRAC * V_TAS + inst.induced_velocity(D_cr, RHO_CR)
        mp = inst.motor_point(inst.I_CRUISE_A, rpm, T_CR_K, RHO_CR, V_cool)
        T_motor = mp["T_bell"] + T_REF_K + dT_amb
        T_motor_climb = inst.MOTOR_CASES[0]["pt"]["T_bell"] + T_REF_K
        T_motor_climb_amb = inst.MOTOR_CASES[0]["T_amb"] + T_REF_K
        basis_m = "install.motor_point at cruise"
    except Exception:
        T_motor = T_air + 25.0                     # K rise — ASSUMED placeholder
        T_motor_climb, T_motor_climb_amb = T_air + 60.0, T_air
        basis_m = "placeholder (ASSUMED)"
    src.append(dict(name="motor can (outrunner, external)", T=T_motor, eps=EPS_MOTOR,
                    A_plan=MOTOR_D * MOTOR_L, A_side=MOTOR_D * MOTOR_L, basis=basis_m,
                    T_climb=T_motor_climb, T_climb_amb=T_motor_climb_amb))
    # ESC heatsink seen through the duct outlet
    try:
        if not HAVE_INST:
            raise LookupError("install absent")
        pt = inst.heatsink_point(inst.P_ESC_CRUISE_W, T_CR_K, RHO_CR, inst.DUCT_V_RATIO * V_TAS)
        T_esc = pt["T_s"] + dT_amb
        T_esc_climb = inst.ESC_CASES[0]["pt"]["T_s"]
        A_outlet = inst.HS_W * inst.HS_FIN_H
        basis_e = "install.heatsink_point at cruise"
    except Exception:
        T_esc, T_esc_climb, A_outlet = T_air + 10.0, T_air + 60.0, 0.045 * 0.024
        basis_e = "placeholder (ASSUMED)"
    src.append(dict(name="ESC heatsink through the duct outlet", T=T_esc, eps=EPS_SKIN,
                    A_plan=A_outlet, A_side=A_outlet, basis=basis_e, T_climb=T_esc_climb))
    # turret shell carrying the cryocooler's warm-end rejection
    P_cryo = _num(isr, "CRYO_STEADY_W",
                  dict((n, w) for n, w, _ in pd.HOTEL_ITEMS)["cooled-MWIR cryocooler, steady state"])
    P_gimbal = P_cryo + (_num(isr, "GIMBAL_ELEC_W", 0.0))
    A_turret = 4 * math.pi * TURRET_A ** 2 * pd.GIMBAL_EXPOSED
    h_t = h_sphere(pd.GIMBAL_D, V, rho, mu, T_air) + h_rad(T_air, EPS_SKIN)
    T_turret = T_air + P_gimbal / (h_t * A_turret)
    src.append(dict(name="turret shell (cryocooler warm end)", T=T_turret, eps=EPS_SKIN,
                    A_plan=math.pi * TURRET_A ** 2,
                    A_side=math.pi * TURRET_A ** 2 * _segment_frac(TURRET_CUT),
                    basis=f"{P_gimbal:.0f} W over the exposed shell, Whitaker", P=P_gimbal))
    # pack under the pod belly
    P_pack = _num(inst, "P_PACK_HEAT_CRUISE_W", 5.0)
    A_pk = _num(inst, "BLOCK_L", 0.4) * _num(inst, "BLOCK_W", 0.18)
    h_p = h_plate(pd.L_POD, V, rho, mu, T_air) + h_rad(T_air, EPS_SKIN)
    T_pack_skin = T_belly + P_pack / (h_p * (_num(inst, "A_PACK_SURF", 0.33)))
    src.append(dict(name="pod skin over the pack", T=T_pack_skin, eps=EPS_SKIN,
                    A_plan=A_pk, A_side=A_pk * 0.5, basis=f"{P_pack:.1f} W cell losses through the pod", P=P_pack,
                    overlay=T_belly))
    # Starlink: dorsal, invisible from below
    P_sl = dict((n, w) for n, w, _ in pd.HOTEL_ITEMS)["Starlink Mini terminal, mean draw"]
    A_sl = pd.STARLINK_L * pd.STARLINK_W
    h_s = h_plate(pd.STARLINK_L, V, rho, mu, T_air) + h_rad(T_air, EPS_SKIN)
    T_sl = T_top + P_sl / (h_s * A_sl)
    src.append(dict(name="Starlink fairing top (dorsal)", T=T_sl, eps=EPS_SKIN,
                    A_plan=0.0, A_side=pd.STARLINK_L * pd.STARLINK_T, A_top=A_sl,
                    basis=f"{P_sl:.0f} W through its top face", P=P_sl))
    return dict(sources=src, T_air=T_air, T_belly=T_belly, T_top=T_top, T_gnd=T_gnd,
                z=z, V=V, h_wing=h_w)


def contrast_intensity(band, h_agl, d_ground, dT=0.0, srcs=None, which=None):
    """Apparent contrast intensity dJ (W/sr) of the aircraft against the sky
    behind it, seen from a ground sensor at ground distance d, and the
    transmittance. Each source: tau [eps B(T) + (1 - eps) B(T_gnd)] + L_path
    minus the sky radiance along the same ray (belly reflects the ground)."""
    lo, hi = next((l, h) for b, l, h in IR_BANDS if b == band)
    S = ir_sources(h_agl, dT) if srcs is None else srcs
    z0 = H_FIELD + H_RADAR
    z1 = S["z"]
    R = math.hypot(d_ground, z1 - z0)
    sin_el = (z1 - z0) / R
    L_near, tau = path_radiance(band, z0, z1, sin_el, dT)
    L_far, tau_far = path_radiance(band, z1, Z_TOP_ATM, sin_el, dT)
    L_bg = L_near + tau * L_far
    L_gnd = planck_band(S["T_gnd"], lo, hi)
    dJ, A_tot = 0.0, 0.0
    cos_el = math.sqrt(1 - sin_el ** 2)
    for s in S["sources"]:
        if which is not None and s["name"] != which:
            continue
        A = s["A_plan"] * sin_el + s["A_side"] * cos_el
        if A <= 0:
            continue
        L_t = tau * (s["eps"] * planck_band(s["T"], lo, hi) + (1 - s["eps"]) * L_gnd) + L_near
        if "overlay" in s:        # a warm patch ON the skin: only its excess counts, its area already has
            dJ += tau * s["eps"] * (planck_band(s["T"], lo, hi) - planck_band(s["overlay"], lo, hi)) * A
            continue
        dJ += (L_t - L_bg) * A
        A_tot += A
    return dJ, tau, R, A_tot, L_bg


def ir_detect_ground_range(sensor, h_agl, dT=0.0, srcs=None):
    """Largest ground distance at which the stated sensor detects the aircraft
    (bisection on ground distance). 0.0 if not even overhead."""
    name, band, pitch, f, netd = sensor
    lo_b, hi_b = next((l, h) for b, l, h in IR_BANDS if b == band)
    ifov = pitch / f
    S = ir_sources(h_agl, dT) if srcs is None else srcs
    T_bg_ref = S["T_air"]
    nei_rad = netd * dplanck_dT(T_bg_ref, lo_b, hi_b)       # noise-equivalent radiance

    def snr(d):
        dJ, tau, R, A, _ = contrast_intensity(band, h_agl, d, dT, S)
        fill = min(1.0, A / (R * R * ifov * ifov))
        dL_pix = abs(dJ) / A * fill * ENSQUARED if A > 0 else 0.0
        return dL_pix / nei_rad

    if snr(0.0) < SNR_DET_IR:
        return 0.0, snr(0.0)
    lo, hi = 0.0, 400e3
    if snr(hi) >= SNR_DET_IR:
        return hi, snr(0.0)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if snr(mid) >= SNR_DET_IR:
            lo = mid
        else:
            hi = mid
    return lo, snr(0.0)


IR_DESIGN = ir_sources()
T_SKIN_BELLY_K = IR_DESIGN["T_belly"]
T_SKIN_TOP_K = IR_DESIGN["T_top"]
T_MOTOR_CRUISE_K = IR_DESIGN["sources"][1]["T"]
T_ESC_CRUISE_K = IR_DESIGN["sources"][2]["T"]
T_TURRET_K = IR_DESIGN["sources"][3]["T"]
T_STARLINK_TOP_K = IR_DESIGN["sources"][5]["T"]


def ir_breakdown(h_agl=H_AGL, d=0.0):
    """{band: [(source, dJ W/sr)]} overhead."""
    out = {}
    S = ir_sources(h_agl)
    for band, _l, _h in IR_BANDS:
        out[band] = [(s["name"], contrast_intensity(band, h_agl, d, 0.0, S, which=s["name"])[0])
                     for s in S["sources"]]
    return out


IR_BREAKDOWN = ir_breakdown()
DJ_MWIR_OVERHEAD = sum(v for _, v in IR_BREAKDOWN["MWIR"])
DJ_LWIR_OVERHEAD = sum(v for _, v in IR_BREAKDOWN["LWIR"])
IR_RANGES = {h: [(s[0], s[1]) + ir_detect_ground_range(s, h)
                 for s in IR_SENSORS]
             for h in (H_AGL,)}
E_SUN_MWIR = math.pi * planck_band(T_SUN_K, MWIR_LO, MWIR_HI) * (R_SUN / AU) ** 2   # W/m^2, TOA


def ir_report():
    _head("2. INFRARED — no exhaust: the skin against a cold sky, and the warm parts")
    S = IR_DESIGN
    print(_wrap(f"Air at {H_MSL:,.0f} m ISA is {S['T_air']-T_REF_K:.1f} C. Belly skin balance (convection at "
                f"h {S['h_wing']:.1f} W/m^2K on the wing chord, radiation to {EPS_GROUND:.2f}-emissive ground at "
                f"{S['T_gnd']-T_REF_K:.1f} C): {S['T_belly']-T_REF_K:+.2f} C, {S['T_belly']-S['T_air']:+.2f} K "
                f"above the air. Top skin against a sky {DT_SKY_EFFECTIVE_K:.0f} K below the air (ASSUMED): "
                f"{S['T_top']-T_REF_K:+.2f} C. Ram rise at {V_TAS:.1f} m/s is "
                f"{V_TAS**2/(2*1005.0):.2f} K — aerodynamic heating does not exist on this aircraft."))
    print()
    print(f"  {'source':40s}{'T C':>8s}{'dT K':>7s}{'eps':>6s}{'A below m^2':>12s}{'A side m^2':>11s}   basis")
    for s in S["sources"]:
        print(f"  {s['name']:40s}{s['T']-T_REF_K:8.1f}{s['T']-S['T_air']:7.1f}{s['eps']:6.2f}"
              f"{s['A_plan']:12.4f}{s['A_side']:11.4f}   {s['basis']}")
    m = S["sources"][1]
    e = S["sources"][2]
    print(f"  at climb power (install's design climb-top case): motor can {m['T_climb']-T_REF_K:.1f} C in "
          f"{m['T_climb_amb']-T_REF_K:.1f} C air, ESC sink {e['T_climb']-T_REF_K:.1f} C — climb lasts "
          f"{pd.MISSION['t_climb']/60:.0f} min (pd.MISSION) and is over friendly ground")
    print()
    print(f"  contrast intensity dJ (W/sr) against the sky behind it, sensor directly below, {H_AGL:,.0f} m AGL:")
    print(f"  {'source':40s}{'MWIR':>12s}{'LWIR':>12s}")
    for (nm, vm), (_n2, vl) in zip(IR_BREAKDOWN["MWIR"], IR_BREAKDOWN["LWIR"]):
        print(f"  {nm:40s}{vm:12.4g}{vl:12.4g}")
    print(f"  {'TOTAL':40s}{DJ_MWIR_OVERHEAD:12.4g}{DJ_LWIR_OVERHEAD:12.4g}")
    sk_m = IR_BREAKDOWN["MWIR"][0][1] / DJ_MWIR_OVERHEAD
    sk_l = IR_BREAKDOWN["LWIR"][0][1] / DJ_LWIR_OVERHEAD
    print(_wrap(f"The skin is {sk_m:.0%} of the MWIR contrast and {sk_l:.0%} of the LWIR contrast. The aircraft "
                f"is an ambient-temperature object against a sky whose apparent temperature, looking up through "
                f"{H_AGL:,.0f} m of air, is far colder: the signature is the airframe AREA, not a hot spot. The "
                f"warm parts are small: the turret shell rises {S['sources'][3]['T']-S['T_air']:.2f} K on "
                f"{S['sources'][3]['P']:.0f} W, the pack skin {S['sources'][4]['T']-S['T_belly']:.2f} K. The "
                f"Starlink terminal ({S['sources'][5]['P']:.0f} W, {S['sources'][5]['T']-S['T_top']:+.1f} K on "
                f"its fairing) is dorsal and does not appear from the ground at all; it matters only to a "
                f"look-down sensor above the aircraft."))
    print()
    print(f"  ground sensor detection (SNR {SNR_DET_IR:.0f}, ensquared {ENSQUARED:.0%}, NEI from NETD x dL/dT; "
          f"background ISA):")
    print(f"  {'sensor (CLASS, ASSUMED)':50s}{'band':>6s}{'IFOV urad':>11s}{'SNR ovhd':>10s}{'ground km':>11s}")
    for (nm, band, d, snr0), s in zip(IR_RANGES[H_AGL], IR_SENSORS):
        print(f"  {nm:50s}{band:>6s}{s[2]/s[3]*1e6:11.0f}{snr0:10.1f}{d/1000:11.1f}")
    print(_wrap(f"Sunlit top surface: the solar MWIR irradiance outside the atmosphere is {E_SUN_MWIR:.1f} W/m^2 "
                f"in {MWIR_LO*1e6:.1f}-{MWIR_HI*1e6:.1f} um; a diffuse top skin of reflectance "
                f"{1-EPS_SKIN:.2f} returns {(1-EPS_SKIN)*E_SUN_MWIR/math.pi:.3f} W/m^2 sr against its own "
                f"emission of {EPS_SKIN*planck_band(S['T_top'], MWIR_LO, MWIR_HI):.3f} — by day, to a look-down "
                f"MWIR sensor, the 26E is a reflector before it is an emitter."))


# ─────────────────────────────────────────────────────────── 3. acoustic
# The motor is nearly silent; the propeller is the source. Tones by Gutin's
# loading-noise solution on prop's cruise point, a stated installation
# increment for a pusher working in the pod wake, a broadband share from a
# stated acoustic efficiency, then spreading and ISO 9613-1 absorption down
# the slant path to a listener, against the threshold of hearing and a
# stated ambient.
B_BLADES = _num(prop, "B_BLADES", 2)
PROP_D = _num(prop, "PROP_D", pd.PROP_D)
_P_SHAFT_L1 = pd.power_required_level(MTOW, V_TAS, RHO_CR, MU_CR)[3] * V_TAS / pd.ETA_PROP_CRUISE
RPM_CRUISE = _num(prop, "RPM_CRUISE", pd.prop_rpm_at(V_TAS, _P_SHAFT_L1))
P_SHAFT_CRUISE_W = _num(prop, "P_SHAFT_CRUISE_W", _P_SHAFT_L1)
THRUST_CRUISE_N = pd.power_required_level(MTOW, V_TAS, RHO_CR, MU_CR)[3]   # = drag, level flight
OMEGA_CRUISE = RPM_CRUISE * 2 * math.pi / 60
TORQUE_CRUISE_NM = P_SHAFT_CRUISE_W / OMEGA_CRUISE
BPF_HZ = B_BLADES * RPM_CRUISE / 60
TIP_SPEED = OMEGA_CRUISE * PROP_D / 2
GUTIN_RE_FRAC = 0.8       # effective radius / tip radius (Gutin 1936) — CITED
N_HARMONICS = 6
PUSHER_DB = 10.0          # dB added to every tone for a pusher in the pod's wake
#                           (unsteady blade loading) — ASSUMED; measured pusher
#                           increments run 5-20 dB, largest at the higher harmonics
ETA_ACOUSTIC = 5.0e-6     # broadband acoustic power / shaft power — ASSUMED, band
#                           1e-6 to 2e-5 for a Mtip ~0.35 propeller
BB_OCTAVES = (125.0, 250.0, 500.0, 1000.0, 2000.0)   # Hz, the broadband share is spread
#                           equally over these octaves — ASSUMED spectrum shape
OCTAVES = (63.0, 125.0, 250.0, 500.0, 1000.0, 2000.0, 4000.0, 8000.0)
AMBIENT_OCT = {           # dB re 20 uPa per octave, quiet rural — ASSUMED
    "quiet rural night": (38.0, 33.0, 28.0, 24.0, 21.0, 17.0, 13.0, 10.0),
    "rural day, light wind": (50.0, 45.0, 40.0, 36.0, 33.0, 29.0, 25.0, 22.0),
}
RH_ACOUSTIC = 0.50        # relative humidity along the path — ASSUMED (ISO 9613-1 input)
GROUND_GAIN_DB = 3.0      # listener near ground, incoherent reflection — ASSUMED
MASK_OFFSET_DB = -4.0     # a tone is heard this far BELOW the critical-band noise
#                           level — ASSUMED (the classic masked-threshold figure)
P_REF = 20e-6             # Pa, the acoustic reference (ISO 1683)
N_ABS_STEPS = 60


def jn_int(n, x):
    """Bessel J_n(x), integer n >= 0, by its power series (x small here)."""
    s, term = 0.0, (x / 2) ** n / math.factorial(n)
    k = 0
    while True:
        s += term
        k += 1
        term *= -(x / 2) ** 2 / (k * (n + k))
        if abs(term) < 1e-18 * max(abs(s), 1e-300) or k > 200:
            return s


def speed_of_sound(T):
    return math.sqrt(pd.GAMMA * pd.R_AIR * T)


def gutin_prms(m, r, theta, T=THRUST_CRUISE_N, Q=TORQUE_CRUISE_NM, omega=OMEGA_CRUISE,
               c=None, R_tip=None):
    """Gutin far-field rms pressure (Pa) of the m-th loading harmonic at
    distance r, angle theta from the forward propeller axis (NACA TM 1195):
    p = (m B w / (2 sqrt2 pi c r)) |T cos th - Q c / (w Re^2)| J_mB(m B w Re sin th / c)."""
    c = speed_of_sound(T_CR_K) if c is None else c
    R_tip = PROP_D / 2 if R_tip is None else R_tip
    Re = GUTIN_RE_FRAC * R_tip
    mB = m * B_BLADES
    amp = mB * omega / (2 * math.sqrt(2) * math.pi * c * r)
    load = abs(T * math.cos(theta) - Q * c / (omega * Re * Re))
    return amp * load * abs(jn_int(mB, mB * omega * Re * math.sin(theta) / c))


def spl(p_rms):
    return 20 * math.log10(max(p_rms, 1e-30) / P_REF)


def iso9613_alpha(f, T, p, rh):
    """ISO 9613-1 pure-tone atmospheric absorption, dB/m."""
    pr, T0, T01 = pd.P_SL, 293.15, 273.16
    C = -6.8346 * (T01 / T) ** 1.261 + 4.6151
    h = rh * 100 * 10 ** C / (p / pr)
    frO = (p / pr) * (24 + 4.04e4 * h * (0.02 + h) / (0.391 + h))
    frN = (p / pr) * (T / T0) ** -0.5 * (9 + 280 * h * math.exp(-4.170 * ((T / T0) ** (-1 / 3) - 1)))
    return 8.686 * f * f * (1.84e-11 * (pr / p) * (T / T0) ** 0.5
                            + (T / T0) ** -2.5 * (0.01275 * math.exp(-2239.1 / T) / (frO + f * f / frO)
                                                  + 0.1068 * math.exp(-3352.0 / T) / (frN + f * f / frN)))


def absorption_db(f, z_src, z_obs, R, dT=0.0, rh=RH_ACOUSTIC):
    """Absorption integrated along the straight slant path (dB)."""
    tot = 0.0
    for i in range(N_ABS_STEPS):
        z = z_obs + (i + 0.5) / N_ABS_STEPS * (z_src - z_obs)
        rho, T, _ = pd.isa(z, dT)
        tot += iso9613_alpha(f, T, rho * pd.R_AIR * T, rh) * R / N_ABS_STEPS
    return tot


def a_weight(f):
    """IEC 61672-1 A-weighting, dB."""
    f2 = f * f
    ra = 12194.0 ** 2 * f2 * f2 / ((f2 + 20.6 ** 2) * math.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2))
                                  * (f2 + 12194.0 ** 2))
    return 20 * math.log10(ra) + 2.00


def hearing_threshold(f):
    """Terhardt (1979) approximation to the ISO 226 threshold in quiet, dB SPL."""
    fk = f / 1000
    return 3.64 * fk ** -0.8 - 6.5 * math.exp(-0.6 * (fk - 3.3) ** 2) + 1e-3 * fk ** 4


def critical_band(f):
    """Zwicker & Terhardt (1980) critical bandwidth, Hz."""
    return 25 + 75 * (1 + 1.4 * (f / 1000) ** 2) ** 0.69


def _octave_of(f):
    return min(OCTAVES, key=lambda o: abs(math.log(f / o)))


def ambient_in_cb(f, ambient):
    lv = AMBIENT_OCT[ambient][OCTAVES.index(_octave_of(f))]
    return lv - 10 * math.log10(_octave_of(f) * (2 ** 0.5 - 2 ** -0.5) / critical_band(f))


def acoustic_at(h_agl, d_ground, ambient="quiet rural night", pusher_db=PUSHER_DB,
                eta_ac=ETA_ACOUSTIC, dT=0.0):
    """Received tones and broadband octaves at a listener at ground distance
    d (lateral, theta = 90 deg from the prop axis). Returns a dict."""
    z_obs = H_FIELD + 1.5
    z_src = H_FIELD + h_agl
    R = math.hypot(d_ground, z_src - z_obs)
    theta = math.pi / 2
    tones = []
    for m in range(1, N_HARMONICS + 1):
        f = m * BPF_HZ
        L_src = spl(gutin_prms(m, R, theta)) + pusher_db
        L = L_src - absorption_db(f, z_src, z_obs, R, dT) + GROUND_GAIN_DB
        thr = hearing_threshold(f)
        amb = ambient_in_cb(f, ambient) + MASK_OFFSET_DB
        tones.append(dict(m=m, f=f, L=L, thr=thr, amb=amb, audible=L > max(thr, amb)))
    W_bb = eta_ac * P_SHAFT_CRUISE_W
    rho_c = RHO_CR * speed_of_sound(T_CR_K)
    I_oct = W_bb / len(BB_OCTAVES) / (4 * math.pi * R * R)
    bb = []
    for f in BB_OCTAVES:
        L = 10 * math.log10(I_oct * rho_c / P_REF ** 2) - absorption_db(f, z_src, z_obs, R, dT) + GROUND_GAIN_DB
        amb = AMBIENT_OCT[ambient][OCTAVES.index(f)]
        thr = hearing_threshold(f)
        bb.append(dict(f=f, L=L, amb=amb, thr=thr, audible=L > max(thr, amb)))
    LA = 10 * math.log10(sum(10 ** ((t["L"] + a_weight(t["f"])) / 10) for t in tones)
                         + sum(10 ** ((b["L"] + a_weight(b["f"])) / 10) for b in bb))
    return dict(R=R, tones=tones, bb=bb, LA=LA,
                audible=any(t["audible"] for t in tones) or any(b["audible"] for b in bb))


def audible_ground_range(h_agl, ambient="quiet rural night", **kw):
    """Largest lateral ground distance at which anything is audible; 0 if not
    even overhead (then returns the overhead margin as the second value)."""
    a0 = acoustic_at(h_agl, 0.0, ambient, **kw)
    margin0 = max([t["L"] - max(t["thr"], t["amb"]) for t in a0["tones"]]
                  + [b["L"] - max(b["thr"], b["amb"]) for b in a0["bb"]])
    if not a0["audible"]:
        return 0.0, margin0
    lo, hi = 0.0, 60e3
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if acoustic_at(h_agl, mid, ambient, **kw)["audible"]:
            lo = mid
        else:
            hi = mid
    return lo, margin0


H_LOW_AGL = 300.0         # m AGL, the brief's low alternative (below the cloud, the old way)
H_HIGH_AGL = 5000.0       # m AGL, the brief's high alternative
ACOUSTIC_ALTS = (H_LOW_AGL, H_AGL, H_HIGH_AGL)   # m AGL, the trade
ACOUSTIC = {(h, amb): audible_ground_range(h, amb) for h in ACOUSTIC_ALTS for amb in AMBIENT_OCT}
ACOUSTIC_OVERHEAD = acoustic_at(H_AGL, 0.0)
LA_OVERHEAD_DESIGN = ACOUSTIC_OVERHEAD["LA"]
AUDIBLE_RANGE_DESIGN_NIGHT = ACOUSTIC[(H_AGL, "quiet rural night")][0]
AUDIBLE_SENS = [(lbl, audible_ground_range(H_AGL, "quiet rural night", **kw))
                for lbl, kw in (("no pusher increment", dict(pusher_db=0.0)),
                                ("pusher +20 dB", dict(pusher_db=2 * PUSHER_DB)),
                                ("broadband eta x4", dict(eta_ac=4 * ETA_ACOUSTIC)),
                                ("broadband eta / 5", dict(eta_ac=ETA_ACOUSTIC / 5)))]


def acoustic_report():
    _head("3. ACOUSTIC — propeller tones (Gutin) and broadband, ISO 9613-1 absorption to the ground")
    print(f"  prop ({_src(HAVE_PROP, 'prop')}): {B_BLADES} blades, D {PROP_D:.3f} m, {RPM_CRUISE:,.0f} rpm at cruise, "
          f"tip {TIP_SPEED:.1f} m/s (M {TIP_SPEED/speed_of_sound(T_CR_K):.3f}), BPF {BPF_HZ:.1f} Hz")
    print(f"  cruise loading: thrust {THRUST_CRUISE_N:.1f} N (= drag), shaft {P_SHAFT_CRUISE_W:.0f} W, "
          f"torque {TORQUE_CRUISE_NM:.2f} N m; Gutin effective radius {GUTIN_RE_FRAC:.1f} R")
    print(f"  pusher-in-wake increment +{PUSHER_DB:.0f} dB on tones (ASSUMED); broadband eta {ETA_ACOUSTIC:.0e} "
          f"-> {ETA_ACOUSTIC*P_SHAFT_CRUISE_W*1e3:.2f} mW acoustic (ASSUMED); RH {RH_ACOUSTIC:.0%}; "
          f"ground +{GROUND_GAIN_DB:.0f} dB")
    a = ACOUSTIC_OVERHEAD
    print()
    print(f"  listener directly below at {H_AGL:,.0f} m AGL (slant {a['R']:,.0f} m), quiet rural night:")
    print(f"  {'component':14s}{'f Hz':>8s}{'L dB':>8s}{'thresh':>8s}{'masked':>8s}{'dBA':>8s}   heard?")
    for t in a["tones"]:
        print(f"  {'tone m='+str(t['m']):14s}{t['f']:8.1f}{t['L']:8.1f}{t['thr']:8.1f}{t['amb']:8.1f}"
              f"{t['L']+a_weight(t['f']):8.1f}   {'YES' if t['audible'] else 'no'}")
    for b in a["bb"]:
        print(f"  {'broadband oct':14s}{b['f']:8.0f}{b['L']:8.1f}{b['thr']:8.1f}{b['amb']:8.1f}"
              f"{b['L']+a_weight(b['f']):8.1f}   {'YES' if b['audible'] else 'no'}")
    print(f"  overall {a['LA']:.1f} dBA at the listener")
    print()
    print(f"  absorption, ISO 9613-1, on the {H_AGL:,.0f} m vertical path: "
          + ", ".join(f"{f:.0f} Hz {absorption_db(f, H_FIELD + H_AGL, H_FIELD, H_AGL):.1f} dB"
                      for f in (BPF_HZ, 500.0, 1000.0, 2000.0, 4000.0)))
    print()
    print(f"  audible lateral ground range (0 = not audible even overhead; margin = best component over its limit):")
    print(f"  {'altitude AGL':>14s}" + "".join(f"{amb:>30s}" for amb in AMBIENT_OCT))
    for h in ACOUSTIC_ALTS:
        row = "".join(f"{ACOUSTIC[(h, amb)][0]/1000:14.2f} km  margin {ACOUSTIC[(h, amb)][1]:+5.1f} dB"
                      for amb in AMBIENT_OCT)
        print(f"  {h:12,.0f} m{row}")
    print("  sensitivity at the design altitude, quiet night: " + "; ".join(
        f"{lbl}: {r[0]/1000:.2f} km ({r[1]:+.1f} dB)" for lbl, r in AUDIBLE_SENS))
    print(_wrap(f"Gutin's tones at a tip Mach of {TIP_SPEED/speed_of_sound(T_CR_K):.2f} are weak — the Bessel factor "
                f"J_mB of a small argument collapses the higher harmonics — so what reaches the ground from "
                f"{H_AGL:,.0f} m is set by the pusher installation increment and the broadband share, both "
                f"ASSUMED. A flyover measurement at altitude with a ground microphone array is the only "
                f"honest number (R-SIG-3)."))


# ─────────────────────────────────────────────────────────────── 4. visual
# Contrast and angular size against the sky from below, by Koschmieder
# extinction with an aerosol scale height, and a Blackwell/Ricco small-target
# threshold. Then the turret window as a mirror for the sun.
VIS_CLEAR, VIS_HAZE = 23.0e3, 5.0e3     # m, meteorological visibility: the MODTRAN 'rural 23 km'
#                                         and '5 km' conventions isr's atmospheres also use
KOSCHMIEDER = 3.912       # -ln(0.02): extinction x visibility (Koschmieder, 2% contrast) — CITED
H_AEROSOL = (_num(isr, "AEROSOL_SCALE_KM", 1.2)) * 1e3   # m, aerosol scale height
C0_BELLY = -0.60          # inherent contrast of an unpainted-grey belly in its own shadow
#                           against the daylight sky — ASSUMED (band -0.3 to -0.9)
C0_COUNTERSHADED = -0.15  # the same belly in a sky-matched light grey — ASSUMED
C_INF = 0.01              # asymptotic threshold contrast, large target, daylight — ASSUMED
#                           (Blackwell 1946 gives ~0.005-0.01 at photopic levels)
ALPHA_RICCO = math.radians(6.0 / 60)   # rad, Ricco critical angle, daylight — ASSUMED
SEARCH_FACTOR = {"alerted (knows where to look)": 1.5, "unalerted search": 5.0}   # threshold
#                           multipliers — ASSUMED field factors
BINOC_MAG = 7.0           # the 7x50 binocular — the observer's usual aid
E_SUN_LUX = 1.2e5         # lx, direct solar illuminance at altitude, clear — ASSUMED
#                           (the solar illuminance constant is 1.28e5 lx outside the air)
E_MAG0_LUX = 2.54e-6      # lx at the eye from a visual-magnitude-0 source — CITED (Allen)
N_GLASS = 1.52            # refractive index, the EO window (BK7-class), visible — CITED
R_AR_COATED = 0.005       # residual reflectance of a broadband AR coat — ASSUMED class
R_GE_VISIBLE = 0.45       # germanium MWIR window reflectance in the visible — ASSUMED
#                           (Ge is opaque and metallic-grey at 0.55 um)
WINDOW_D = _num(isr, "MWIR_N6_LENS_D", 0.3 * pd.GIMBAL_D)   # m, window clear aperture: the
#                           adopted N6 lens barrel (isr; re-baseline 2 — v1 took the 15-300
#                           zoom's), else 0.3 x the ball — ASSUMED
SUN_ELEVS = ((_num(isr, "EO_SUN_ELEV_NORDIC", 10.0), "Nordic"),
             (_num(isr, "EO_SUN_ELEV_SAHEL", 55.0), "Sahel"))
LOOK_DEPRESSIONS = (90.0, 60.0, 45.0, 30.0, 20.0)   # deg, gimbal look-down angles examined


def fresnel_normal(n):
    return ((n - 1) / (n + 1)) ** 2


def visual_tau(z0, z1, sin_el, vis):
    """Koschmieder transmittance on a slant path through an exponential aerosol."""
    b0 = KOSCHMIEDER / vis
    if sin_el < 1e-6:
        return math.exp(-b0 * math.exp(-z0 / H_AEROSOL) * abs(z1 - z0))
    return math.exp(-b0 * H_AEROSOL / sin_el * abs(math.exp(-z0 / H_AEROSOL) - math.exp(-z1 / H_AEROSOL)))


def projected_area(sin_el):
    """Visible area from a ground observer at elevation asin(sin_el), m^2."""
    s = IR_DESIGN["sources"][0]
    return s["A_plan"] * sin_el + s["A_side"] * math.sqrt(1 - sin_el ** 2)


def visual_detect(h_agl, d, vis, C0, factor, mag=1.0):
    """True if the observer at ground distance d detects the aircraft."""
    z0, z1 = H_FIELD + 1.5, H_FIELD + h_agl
    R = math.hypot(d, z1 - z0)
    se = (z1 - z0) / R
    tau = visual_tau(z0, z1, se, vis)
    C_R = abs(C0) * tau                      # uniform-sky (sky/background ratio 1) form
    alpha = mag * math.sqrt(4 * projected_area(se) / math.pi) / R
    C_th = factor * C_INF * (1 + (ALPHA_RICCO / alpha) ** 2)
    return C_R >= C_th, C_R, C_th, alpha


def visual_range(h_agl, vis, C0, factor, mag=1.0):
    if not visual_detect(h_agl, 0.0, vis, C0, factor, mag)[0]:
        return 0.0
    lo, hi = 0.0, 200e3
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if visual_detect(h_agl, mid, vis, C0, factor, mag)[0]:
            lo = mid
        else:
            hi = mid
    return lo


VISUAL = {(h, vn, fn, mag): visual_range(h, vis, C0_BELLY, fac, mag)
          for h in ACOUSTIC_ALTS for vn, vis in (("clear", VIS_CLEAR), ("haze", VIS_HAZE))
          for fn, fac in SEARCH_FACTOR.items() for mag in (1.0, BINOC_MAG)}
VISUAL_COUNTERSHADED = {(h, fn): visual_range(h, VIS_CLEAR, C0_COUNTERSHADED, fac)
                        for h in ACOUSTIC_ALTS for fn, fac in SEARCH_FACTOR.items()}
ALPHA_SPAN_OVERHEAD = pd.B_SPAN / H_AGL          # rad, the span seen from directly below
VISUAL_UNALERTED_DESIGN = VISUAL[(H_AGL, "clear", "unalerted search", 1.0)]


def glint(R, refl, vis=VIS_CLEAR, h_agl=H_AGL):
    """Illuminance (lx) and visual magnitude of the sun reflected in the flat
    window, for an observer in the specular cone at slant range R."""
    omega_sun = math.pi * (R_SUN / AU) ** 2
    L_sun = E_SUN_LUX / omega_sun
    A_w = math.pi * WINDOW_D ** 2 / 4
    se = min(1.0, h_agl / R)
    tau = visual_tau(H_FIELD, H_FIELD + h_agl, se, vis)
    E = refl * L_sun * A_w / R ** 2 * tau
    return E, -2.5 * math.log10(E / E_MAG0_LUX)


def glint_landing(sun_el, depression, h_agl=H_AGL, step=5.0):
    """Where the window's specular reflection of the sun meets the ground, for
    a look at the given depression (azimuth 0), sweeping the sun's azimuth.
    Returns (closest glint distance from the looked-at point m, its distance
    from the aircraft's ground point m, share of sun azimuths that put the
    glint on the ground)."""
    dr = math.radians(depression)
    n = (math.cos(dr), 0.0, -math.sin(dr))                 # window normal = LOS
    tgt = (h_agl / math.tan(dr) if depression < 90 else 0.0, 0.0)
    best, best_ac, hits, tot = None, None, 0, 0
    k = 0
    while k * step < 360.0 - 1e-9:
        az = math.radians(k * step)
        es = math.radians(sun_el)
        s = (math.cos(es) * math.cos(az), math.cos(es) * math.sin(az), math.sin(es))
        sn = vdot(s, n)
        tot += 1
        k += 1
        if sn <= 0:
            continue                                        # sun behind the window face
        r = (2 * sn * n[0] - s[0], 2 * sn * n[1] - s[1], 2 * sn * n[2] - s[2])
        if r[2] >= -1e-9:
            continue                                        # goes to the sky
        t = h_agl / -r[2]
        gx, gy = r[0] * t, r[1] * t
        hits += 1
        dist = math.hypot(gx - tgt[0], gy - tgt[1])
        if best is None or dist < best:
            best, best_ac = dist, math.hypot(gx, gy)
    return best, best_ac, hits / tot


GLINT_SLANT_DESIGN = glint(H_AGL, R_GE_VISIBLE)
GLINT_ROWS = [(lbl, refl, glint(H_AGL, refl), glint(H_AGL / math.sin(math.radians(min(LOOK_DEPRESSIONS))), refl))
              for lbl, refl in (("germanium MWIR window (visible)", R_GE_VISIBLE),
                                ("EO glass, uncoated", fresnel_normal(N_GLASS)),
                                ("EO glass, AR-coated", R_AR_COATED))]
GLINT_GEOM = {(se, dep): glint_landing(se, dep) for se, _n in SUN_ELEVS for dep in LOOK_DEPRESSIONS}
GLINT_MAG_GE_DESIGN = GLINT_SLANT_DESIGN[1]


MAG_VENUS_MAX = -4.6      # visual magnitude of Venus at its brightest — CITED (Allen)
MAG_FULL_MOON = -12.7     # visual magnitude of the full moon — CITED (Allen)


def glint_scale(mag):
    """A glint magnitude in words against the two sky references."""
    if mag <= MAG_FULL_MOON + 1.5:
        return f"a flash of the order of the full moon (mag {mag:.1f})"
    if mag <= MAG_VENUS_MAX:
        return f"a flash between Venus and the moon (mag {mag:.1f})"
    return f"fainter than Venus at its brightest (mag {mag:.1f})"


def visual_report():
    _head("4. VISUAL — angular size, contrast transmission, and the turret window as a mirror")
    print(_wrap(f"From directly below at {H_AGL:,.0f} m the {pd.B_SPAN:.2f} m span subtends "
                f"{math.degrees(ALPHA_SPAN_OVERHEAD)*60:.1f} arcmin and the plan area "
                f"{IR_DESIGN['sources'][0]['A_plan']:.2f} m^2 an equal-area disc of "
                f"{math.degrees(math.sqrt(4*projected_area(1.0)/math.pi)/H_AGL)*60:.1f} arcmin — below the "
                f"{math.degrees(ALPHA_RICCO)*60:.0f} arcmin Ricco angle, so the eye integrates it as a point and "
                f"contrast x area sets detection. Inherent contrast {C0_BELLY:+.2f} (ASSUMED), Koschmieder "
                f"transmission with a {H_AEROSOL/1000:.1f} km aerosol scale height, threshold "
                f"{C_INF:.2f} x (1 + (alpha_R/alpha)^2) x field factor (ASSUMED)."))
    print()
    print(f"  detection ground range km (0 = not seen even overhead), inherent contrast {C0_BELLY:+.2f}:")
    print(f"  {'AGL':>8s}" + "".join(f"{vn[:5]+' '+fn.split()[0][:5]+' '+str(int(m))+'x':>14s}"
                                   for vn in ("clear", "haze") for fn in SEARCH_FACTOR for m in (1.0, BINOC_MAG)))
    for h in ACOUSTIC_ALTS:
        print(f"  {h:6,.0f} m" + "".join(f"{VISUAL[(h, vn, fn, m)]/1000:14.1f}"
                                        for vn in ("clear", "haze") for fn in SEARCH_FACTOR
                                        for m in (1.0, BINOC_MAG)))
    print(f"  countershaded belly (C0 {C0_COUNTERSHADED:+.2f}), clear, naked eye: " + "; ".join(
        f"{h:,.0f} m {fn.split()[0]} {VISUAL_COUNTERSHADED[(h, fn)]/1000:.1f} km"
        for h in ACOUSTIC_ALTS for fn in SEARCH_FACTOR))
    print()
    print(f"  window glint: clear aperture {WINDOW_D*1000:.0f} mm ({_src(HAVE_ISR and hasattr(isr, 'MWIR_N6_LENS_D'), 'isr, N6 lens')}), sun "
          f"{E_SUN_LUX:.1e} lx over a {2*math.degrees(R_SUN/AU)*60:.0f} arcmin disc; observer in the specular cone")
    print(f"  {'window':34s}{'R':>7s}{'lx @'+format(H_AGL/1000, '.1f')+'km':>12s}{'mag':>7s}"
          f"{'lx @'+format(H_AGL/math.sin(math.radians(min(LOOK_DEPRESSIONS)))/1000, '.1f')+'km':>12s}{'mag':>7s}")
    for lbl, refl, g1, g2 in GLINT_ROWS:
        print(f"  {lbl:34s}{refl:7.3f}{g1[0]:12.3g}{g1[1]:7.1f}{g2[0]:12.3g}{g2[1]:7.1f}")
    print(_wrap(f"For scale, Venus at its brightest is magnitude {MAG_VENUS_MAX:.1f} and the full moon "
                f"{MAG_FULL_MOON:.1f}: the germanium window is {glint_scale(GLINT_MAG_GE_DESIGN)} and the "
                f"uncoated EO window {glint_scale(GLINT_ROWS[1][2][1])} at {H_AGL:,.0f} m, visible for as long as "
                f"the specular "
                f"cone ({2*math.degrees(R_SUN/AU):.2f} deg wide, {H_AGL*2*R_SUN/AU:.0f} m on the ground at "
                f"{H_AGL:,.0f} m) sweeps across the observer."))
    print()
    print("  where the glint lands, sweeping the sun's azimuth (the window normal is the look direction):")
    print(f"  {'sun el':>8s}{'look dep':>10s}{'on ground':>11s}{'nearest to target km':>22s}{'from a/c ground pt km':>23s}")
    for se, nm in SUN_ELEVS:
        for dep in LOOK_DEPRESSIONS:
            best, best_ac, frac = GLINT_GEOM[(se, dep)]
            if best is None:
                print(f"  {se:6.0f}{'':2s}{dep:10.0f}{frac:11.0%}{'never — to the sky':>22s}")
            else:
                print(f"  {se:6.0f}{'':2s}{dep:10.0f}{frac:11.0%}{best/1000:22.2f}{best_ac/1000:23.2f}")
    print(_wrap("The window points AT the target, so the sun's reflection can land on the target only if the sun "
                "were in the look direction — below the aircraft, which it never is. The glint therefore never "
                "falls on what is being watched; it falls on the ground elsewhere, most often when the sun is low "
                "and the look is shallow. The design rule is an AR-coated EO window, a coated or shuttered MWIR "
                "window when not imaging, and a mission-planning cone that keeps the glint footprint off known "
                "observers (R-SIG-4)."))


# ═══════════════════════════════════════════════ 5. what altitude costs
# The brief's altitude argument, priced in the currency this aircraft runs
# on: on-station hours. Layer 1's `endurance_at(h_field)` climbs a FIXED
# pd.H_AGL_DESIGN above the field it is given, so the tempting call for
# another altitude — shift the field by the altitude difference — gets the
# cruise density right but charges a 3,200 m climb every time (and from the
# wrong base). The honest re-run below climbs from the real field to the
# real altitude with `pd.climb_energy_dT`, cruises there with
# `pd.cruise_point`, and glides down at the descent rate layer 1 books —
# that rate is backed out of `pd.mission_energy`, not retyped.

def _pd_descent_rate():
    """Layer 1's glide-down rate (m/s), recovered from its own bookkeeping:
    E_desc = hotel x t_desc and t_desc = H_AGL_DESIGN / rate."""
    me = pd.mission_energy(MTOW, pd.S_REF)
    t_desc_h = me["E_desc"] / pd.HOTEL_W
    return pd.H_AGL_DESIGN / (t_desc_h * 3600)


DESCENT_RATE = _pd_descent_rate()


def altitude_endurance(h_agl, h_field=H_FIELD, dT=0.0, m=None, hotel=None):
    """On-station hours at h_agl above a field at h_field, the climb charged
    from the field to that altitude. Reproduces pd.endurance_at() exactly at
    h_agl = pd.H_AGL_DESIGN (selfcheck). Returns dict."""
    m = MTOW if m is None else m
    hotel = pd.HOTEL_W if hotel is None else hotel
    z = h_field + h_agl
    rho, _, mu = pd.isa(z, dT)
    E_climb, t_climb, roc = pd.climb_energy_dT(m, h_field, z, dT, hotel=hotel)
    if not math.isfinite(E_climb):
        return dict(t=0.0, E_climb=E_climb, t_climb=t_climb, P=float("nan"),
                    V=float("nan"), E_desc=0.0, roc=roc)
    V, P, CL, LD = pd.cruise_point(m, rho, mu)
    P = P - pd.HOTEL_W + hotel
    E_desc = hotel * h_agl / DESCENT_RATE / 3600
    t = (pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC) - E_climb - E_desc) / P
    return dict(t=t, E_climb=E_climb, t_climb=t_climb, P=P, V=V, E_desc=E_desc, roc=roc)


def altitude_endurance_naive(h_agl, h_field=H_FIELD):
    """What pd.endurance_at() returns when the field is shifted to put the
    fixed H_AGL_DESIGN climb at the wanted altitude — the call NOT to make."""
    return pd.endurance_at(h_field + h_agl - pd.H_AGL_DESIGN)[0]


def altitude_endurance_pd(h_agl, h_field=H_FIELD, dT=0.0, m=None, hotel=None):
    """On-station hours at h_agl by LAYER 1 ITSELF: pd.endurance_at(h_agl=...)
    — the argument re-baseline 2 added on this module's v1 finding (A-20).
    This is the number section 5 publishes; altitude_endurance() above is the
    independent cross-check that must agree."""
    m = MTOW if m is None else m
    hotel = pd.HOTEL_W if hotel is None else hotel
    t, V, P, roc, E_climb = pd.endurance_at(h_field, dT, m=m, hotel=hotel, h_agl=h_agl)
    return dict(t=t, V=V, P=P, roc=roc, E_climb=E_climb)


ALT_TRADE_PD = {h: altitude_endurance_pd(h) for h in ACOUSTIC_ALTS}      # published
ALT_TRADE = {h: altitude_endurance(h) for h in ACOUSTIC_ALTS}            # cross-check
ALT_TRADE_NAIVE = {h: altitude_endurance_naive(h) for h in ACOUSTIC_ALTS}   # the v1 misuse, for the record
ALT_CROSSCHECK_MAX_DH = max(abs(ALT_TRADE_PD[h]["t"] - ALT_TRADE[h]["t"]) for h in ACOUSTIC_ALTS)
ALT_CROSSCHECK_TOL_H = 1e-6      # h: the two are the same bookkeeping; any difference is a defect
T_STATION_LOW = ALT_TRADE_PD[H_LOW_AGL]["t"]
T_STATION_DESIGN = ALT_TRADE_PD[H_AGL]["t"]
T_STATION_HIGH = ALT_TRADE_PD[H_HIGH_AGL]["t"]


def _max_agl_for_requirement(fn, lo=H_AGL, hi=H_HIGH_AGL + 3000.0):
    """Highest AGL (m) at which fn(h)["t"] still meets pd.T_ONSTATION_REQ;
    None if the design altitude already fails it. Bisection to ~1 mm."""
    if fn(lo)["t"] < pd.T_ONSTATION_REQ:
        return None
    if fn(hi)["t"] >= pd.T_ONSTATION_REQ:
        return hi
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if fn(mid)["t"] >= pd.T_ONSTATION_REQ:
            lo = mid
        else:
            hi = mid
    return lo


H_AGL_MAX_REQ = _max_agl_for_requirement(altitude_endurance_pd)            # published (pd)
H_AGL_MAX_REQ_XCHECK = _max_agl_for_requirement(altitude_endurance)        # cross-check (sig)
H_AGL_MAX_4H = H_AGL_MAX_REQ     # v1 name, kept for importers; it is the pd.T_ONSTATION_REQ ceiling

def signature_by_altitude():
    """Per altitude: largest ground-radar-aspect X RCS range (unchanged by
    altitude except via the horizon), audible night range, unalerted naked-eye
    range, on-station hours."""
    rows = []
    for h in ACOUSTIC_ALTS:
        rows.append(dict(
            h=h,
            radar_x=radar_range(_worst_ground_rcs("X"), RADARS[0][3], RADARS[0][2], h_target=h),
            horizon=radio_horizon_m(H_RADAR, h),
            audible=ACOUSTIC[(h, "quiet rural night")][0],
            visual=VISUAL[(h, "clear", "unalerted search", 1.0)],
            visual_bino=VISUAL[(h, "clear", "alerted (knows where to look)", BINOC_MAG)],
            t=ALT_TRADE_PD[h]["t"], t_xcheck=ALT_TRADE[h]["t"], t_naive=ALT_TRADE_NAIVE[h]))
    return rows


SIG_BY_ALT = signature_by_altitude()


def _read_across():
    """The read-across sentence, from the numbers (step 4: prose branches on
    computed results)."""
    lo, mid, hi = SIG_BY_ALT
    parts = []
    if lo["audible"] > 0 and mid["audible"] <= 0:
        parts.append(f"altitude removes the acoustic signature: audible to {lo['audible']/1e3:.2f} km at "
                     f"{lo['h']:,.0f} m, not at all at {mid['h']:,.0f} m")
    elif mid["audible"] > 0:
        parts.append(f"the aircraft is still audible to {mid['audible']/1e3:.2f} km at {mid['h']:,.0f} m")
    else:
        parts.append(f"the aircraft is inaudible at every altitude examined")
    if abs(lo["radar_x"] - hi["radar_x"]) < 1.0:
        parts.append("radar range does not move with height (it is set by the radar until the horizon "
                     "caps it)")
    else:
        parts.append(f"radar range moves from {lo['radar_x']/1e3:.1f} to {hi['radar_x']/1e3:.1f} km "
                     f"(the horizon cap)")
    parts.append(f"an alerted observer with 7x binoculars sees it to {lo['visual_bino']/1e3:.1f} / "
                 f"{mid['visual_bino']/1e3:.1f} / {hi['visual_bino']/1e3:.1f} km at the three heights "
                 f"({'further from higher up — the look clears the haze layer' if hi['visual_bino'] > lo['visual_bino'] else 'nearer from higher up'})")
    parts.append(f"the unaided, unalerted eye to {lo['visual']/1e3:.1f} / {mid['visual']/1e3:.1f} / "
                 f"{hi['visual']/1e3:.1f} km")
    cost = (T_STATION_DESIGN - T_STATION_HIGH) * 60
    parts.append(f"going from {mid['h']:,.0f} to {hi['h']:,.0f} m costs {cost:.0f} min of station and "
                 f"{'breaks' if T_STATION_HIGH < pd.T_ONSTATION_REQ else 'keeps'} the "
                 f"{pd.T_ONSTATION_REQ:.1f} h requirement")
    return "Read across: " + "; ".join(parts) + "."


def altitude_report():
    req = pd.T_ONSTATION_REQ
    _head(f"5. WHAT ALTITUDE COSTS — signature vs on-station hours, "
          f"{H_LOW_AGL:,.0f} / {H_AGL:,.0f} / {H_HIGH_AGL:,.0f} m AGL")
    print(_wrap(f"Station time is LAYER 1's: pd.endurance_at({H_FIELD:,.0f} m field, h_agl=...) climbs from the "
                f"field to the stated height, cruises there and descends at pd.DESCENT_RATE "
                f"{pd.DESCENT_RATE:.1f} m/s; {pd.E_USABLE_WH:,.0f} Wh usable, {pd.RESERVE_FRAC:.0%} reserve, "
                f"hotel {pd.HOTEL_W:.1f} W. The cross-check is this module's own altitude_endurance() "
                f"(pd.climb_energy_dT + pd.cruise_point, descent rate recovered from pd.mission_energy "
                f"as {DESCENT_RATE:.2f} m/s); it must agree to {ALT_CROSSCHECK_TOL_H:.0e} h."))
    print()
    print(f"  {'AGL m':>8s}{'climb Wh':>10s}{'climb min':>11s}{'V TAS m/s':>11s}{'P W':>8s}"
          f"{'pd h':>8s}{'sig h':>8s}{'delta h':>10s}{'vs ' + format(req, '.1f') + ' h':>10s}")
    for h in ACOUSTIC_ALTS:
        a, x = ALT_TRADE_PD[h], ALT_TRADE[h]
        print(f"  {h:>8,.0f}{a['E_climb']:>10.0f}{x['t_climb']/60:>11.1f}{a['V']:>11.2f}{a['P']:>8.0f}"
              f"{a['t']:>8.2f}{x['t']:>8.2f}{a['t'] - x['t']:>+10.1e}"
              f"{'meets' if a['t'] >= req else 'FAILS':>10s}")
    print(f"  cross-check: max |pd - sig| = {ALT_CROSSCHECK_MAX_DH:.1e} h -> "
          f"{'AGREES' if ALT_CROSSCHECK_MAX_DH <= ALT_CROSSCHECK_TOL_H else 'DISAGREES — a defect in one of the two'}")
    if H_AGL_MAX_REQ is None:
        print(_wrap(f"The {req:.1f} h requirement is not met even at the design altitude."))
    else:
        print(_wrap(f"Highest altitude that still holds {req:.1f} h on station: {H_AGL_MAX_REQ:,.0f} m AGL "
                    f"({H_FIELD + H_AGL_MAX_REQ:,.0f} m MSL), {H_AGL_MAX_REQ - H_AGL:+,.0f} m on the design "
                    f"altitude (cross-check {H_AGL_MAX_REQ_XCHECK:,.0f} m; resolution: layer 1 integrates the climb "
                    f"in whole {pd.CLIMB_STEP_M:.0f} m steps, so station time is a staircase in height and the "
                    f"ceiling lands on a step). Every metre above that is bought with "
                    f"station time: {(T_STATION_DESIGN - T_STATION_HIGH) * 60 / ((H_HIGH_AGL - H_AGL) / 1e3):.0f} "
                    f"min per km between {H_AGL:,.0f} and {H_HIGH_AGL:,.0f} m."))
    print()
    print("  the signature side of the same trade (from sections 1, 3, 4):")
    print(f"  {'AGL m':>8s}{'X-band cUAS km':>16s}{'horizon km':>12s}{'audible km':>12s}"
          f"{'eye km':>9s}{'7x alert km':>13s}{'station h':>11s}")
    for r in SIG_BY_ALT:
        print(f"  {r['h']:>8,.0f}{r['radar_x']/1e3:>16.1f}{r['horizon']/1e3:>12.0f}{r['audible']/1e3:>12.2f}"
              f"{r['visual']/1e3:>9.1f}{r['visual_bino']/1e3:>13.1f}{r['t']:>11.2f}")
    print(_wrap(_read_across()))
    print()
    print("  UPSTREAM FINDING (v1, A-20) — fischer26e_pd.py, endurance_at(): CLOSED")
    print(_wrap(f"v1's endurance_at() held pd.H_AGL_DESIGN fixed, so shifting the field to reach another "
                f"height misstated station time. Re-baseline 2 added h_agl=, and section 5 now calls it "
                f"directly; this module's independent altitude_endurance() agrees with it to "
                f"{ALT_CROSSCHECK_MAX_DH:.1e} h at every height. For the record, the v1 field-shift call on "
                f"this aircraft would return {ALT_TRADE_NAIVE[H_HIGH_AGL]:.2f} h at {H_HIGH_AGL:,.0f} m "
                f"(true {T_STATION_HIGH:.2f}) and {ALT_TRADE_NAIVE[H_LOW_AGL]:.2f} h at {H_LOW_AGL:,.0f} m "
                f"(true {T_STATION_LOW:.2f}) — the call not to make.", indent="  ", hang="  "))


# ─────────────────────────────────────────────── RE-BASELINE 2 CONVERGENCE
# What layer 1 now carries of this module's v1 work is the h_agl fix itself.
# The figures sig owns are signatures of the aircraft layer 1 defines, so they
# are re-derived here and have no pd snapshot; what CAN be compared with pd is
# the station time and the descent rate sig recovers from pd's bookkeeping.
CONVERGENCE = [
    # (figure, sig, pd, unit, tolerance, pd symbol)
    ("station time, design altitude", ALT_TRADE[H_AGL]["t"], pd.T_ONSTATION_AVAIL, "h", ALT_CROSSCHECK_TOL_H,
     "pd.T_ONSTATION_AVAIL"),
    (f"station time, {H_LOW_AGL:,.0f} m AGL", ALT_TRADE[H_LOW_AGL]["t"], ALT_TRADE_PD[H_LOW_AGL]["t"], "h",
     ALT_CROSSCHECK_TOL_H, "pd.endurance_at(h_agl=)"),
    (f"station time, {H_HIGH_AGL:,.0f} m AGL", ALT_TRADE[H_HIGH_AGL]["t"], ALT_TRADE_PD[H_HIGH_AGL]["t"], "h",
     ALT_CROSSCHECK_TOL_H, "pd.endurance_at(h_agl=)"),
    ("descent rate recovered from pd.mission_energy", DESCENT_RATE, pd.DESCENT_RATE, "m/s", 1e-9,
     "pd.DESCENT_RATE"),
    ("ceiling that holds the requirement", H_AGL_MAX_REQ_XCHECK if H_AGL_MAX_REQ_XCHECK is not None else float("nan"),
     H_AGL_MAX_REQ if H_AGL_MAX_REQ is not None else float("nan"), "m", 0.01, "pd.endurance_at bisection"),
    ("window clear aperture (glint)", WINDOW_D, _num(isr, "MWIR_N6_LENS_D", float("nan")), "m", 1e-12,
     "isr.MWIR_N6_LENS_D"),
]
CONVERGED = all(abs(a - b) <= tol for _n, a, b, _u, tol, _s in CONVERGENCE
                if math.isfinite(a) and math.isfinite(b))


def convergence_report():
    _head("RE-BASELINE 2 CONVERGENCE — sig's cross-checks against what layer 1 (and isr) now publish")
    print(f"  {'figure':46s}{'sig':>12s}{'pd / isr':>12s}{'delta':>11s}{'tol':>9s}  verdict")
    for name, a, b, unit, tol, sym in CONVERGENCE:
        if not (math.isfinite(a) and math.isfinite(b)):
            print(f"  {name:46s}{'n/a':>12s}{'n/a':>12s}{'':>11s}{'':>9s}  not comparable this run "
                  f"(sibling absent or no ceiling)  {sym}")
            continue
        d = a - b
        ok = abs(d) <= tol
        print(f"  {name:46s}{a:>12.5g}{b:>12.5g}{d:>+11.2e}{tol:>9.0e}  "
              f"{'CONVERGED' if ok else 'FINDING'}  [{unit}] {sym}")
    print(_wrap(f"Re-run on the re-baselined aircraft ({pd.MTOW:.1f} kg, {pd.B_SPAN:.2f} m span, pod "
                f"{pd.L_POD:.2f} m x {pd.D_POD_EQ*1000:.0f} mm, {pd.GIMBAL_D*1000:.0f} mm N6 turret, cruise "
                f"{V_TAS:.2f} m/s): the largest mean ground-aspect RCS is {_worst_ground_rcs('X'):.2f} m^2 at X, "
                f"the overhead contrast {DJ_MWIR_OVERHEAD:.2f} W/sr MWIR / {DJ_LWIR_OVERHEAD:.1f} W/sr LWIR, "
                f"{LA_OVERHEAD_DESIGN:.1f} dBA overhead, unaided unalerted eye "
                f"{VISUAL_UNALERTED_DESIGN/1e3:.1f} km. Sibling sources this run: prop "
                f"{_src(HAVE_PROP, 'loaded')}, install {_src(HAVE_INST, 'loaded')}, isr {_src(HAVE_ISR, 'loaded')}, "
                f"sys {_src(HAVE_SYS, 'loaded')}."))


# ═══════════════════════════════════════════════ 6. requirements and scope
REQUIREMENTS = [
    ("R-SIG-1", "RCS", "Monostatic RCS of the built aircraft, or a method-of-moments run on "
     "loft's mesh, at X and L band, nose/side/tail/below, both polarisations.",
     f"Mean X-band ground-aspect RCS within +/-3 dB of {_worst_ground_rcs('X'):.2f} m^2, or this "
     f"module's facet model is re-fitted; L-band replaced outright by the measurement."),
    ("R-SIG-2", "IR", "Radiometric MWIR and LWIR measurement of the aircraft at cruise power "
     "from below at a stated slant range, sky background logged.",
     f"Measured contrast intensity within a factor 2 of {DJ_MWIR_OVERHEAD:.2f} W/sr (MWIR) and "
     f"{DJ_LWIR_OVERHEAD:.1f} W/sr (LWIR) overhead at {H_AGL:,.0f} m AGL, after correcting "
     f"to this module's atmosphere."),
    ("R-SIG-3", "acoustic", "Flyover at the design altitude over a ground microphone array, "
     "quiet night, spectra logged at the BPF harmonics.",
     f"Overall level at the array at or below {LA_OVERHEAD_DESIGN + 10:.1f} dBA (computed "
     f"{LA_OVERHEAD_DESIGN:.1f} dBA plus 10 dB for the ASSUMED pusher increment); the measured "
     f"pusher increment replaces PUSHER_DB."),
    ("R-SIG-4", "visual/glint", "Turret EO window AR-coated; MWIR window coated or shuttered "
     "when not imaging; reflectance measured at 550 nm.",
     f"EO window reflectance at or below {R_AR_COATED:.3f}; glint magnitude at "
     f"{H_AGL:,.0f} m slant no brighter than {glint(H_AGL, R_AR_COATED)[1]:.1f}."),
]

SCOPE_NOTE = ("RF emission budgets and threat/survival modelling are out of scope for this "
              "package; they belong to the operator's EMCON and mission-planning process. The "
              "detection ranges above are physics scales for stated generic sensor classes, "
              "given so each signature has a unit; they are not an assessment of any real system.")


def requirements_report():
    _head("6. REQUIREMENTS — where only a measurement answers — and scope")
    for tag, ch, what, acc in REQUIREMENTS:
        print(f"  {tag} ({ch})")
        print(_wrap(what, indent="      ", hang="      "))
        print(_wrap("acceptance: " + acc, indent="      ", hang="      "))
    print()
    print(_wrap(SCOPE_NOTE))


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW imported, not retyped")
    # --- radar
    lam_x, lam_l = _lam(F_XBAND), _lam(F_LBAND)
    A = pd.STARLINK_L * pd.STARLINK_W
    ok(abs(rcs_flat_plate_normal(A, lam_x) - 4 * math.pi * A * A / lam_x ** 2) < 1e-12,
       "flat plate closed form")
    n_hat, a_hat = (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)
    ok(abs(rcs_plate(n_hat, lam_x, n_hat, a_hat, pd.STARLINK_L, pd.STARLINK_W)
           - rcs_flat_plate_normal(A, lam_x)) < 1e-9 * rcs_flat_plate_normal(A, lam_x),
       "PO plate at normal incidence reduces to 4 pi A^2 / lambda^2")
    ok(rcs_plate((0.0, 0.0, -1.0), lam_x, n_hat, a_hat, pd.STARLINK_L, pd.STARLINK_W) == 0.0,
       "PO plate is dark from behind")
    ok(rcs_plate((math.sin(0.3), 0.0, math.cos(0.3)), lam_x, n_hat, a_hat, pd.STARLINK_L,
                 pd.STARLINK_W) < rcs_flat_plate_normal(A, lam_x),
       "plate RCS falls off normal")
    ok(rcs_flat_plate_normal(A, lam_l) < rcs_flat_plate_normal(A, lam_x),
       "plate RCS rises with frequency (lambda^-2)")
    s_opt, ka = mie_pec_sphere(TURRET_A * 20, lam_x)
    ok(abs(s_opt / (math.pi * (TURRET_A * 20) ** 2) - 1) < 0.1 and ka > 100,
       "Mie sphere tends to pi a^2 in the optical limit")
    s_ray, ka_r = mie_pec_sphere(TURRET_A / 50, lam_l)
    ray = 9 * math.pi * (TURRET_A / 50) ** 2 * ka_r ** 4
    ok(ka_r < 0.1 and abs(s_ray / ray - 1) < 0.05, "Mie sphere tends to 9 pi a^2 (ka)^4 (Rayleigh)")
    ok(RCS_TURRET_X > 0 and RCS_TURRET_L > 0, "turret RCS positive")
    ok(all(v[0] >= 0 for v in RCS.values()), "every mean RCS non-negative")
    ok(radar_range(1.0, 10e3, h_target=1e5) == 10e3, "unit target at the reference range")
    ok(radar_range(0.5, 10e3, h_target=1e5) < radar_range(1.0, 10e3, h_target=1e5),
       "radar range falls with RCS")
    ok(abs(radar_range(16.0, 10e3, h_target=1e5) - 20e3) < 1e-6, "radar range is the fourth root")
    ok(radar_range(1e9, 10e3) == radio_horizon_m(H_RADAR, H_AGL), "radar range capped by horizon")
    ok(radio_horizon_m(H_RADAR, H_HIGH_AGL) > radio_horizon_m(H_RADAR, H_LOW_AGL),
       "horizon grows with altitude")
    ok(len(PO_INVALID_L) > len([r for r in PO_VALIDITY if not r[3]]),
       "PO fails more often at L than at X")
    # --- infrared
    T = 300.0
    total = planck_band(T, 1e-7, 2e-4, n=4000)
    ok(abs(total * math.pi / (SIGMA_SB * T ** 4) - 1) < 0.01, "Planck integral reproduces sigma T^4")
    ok(planck_band(T + 10, MWIR_LO, MWIR_HI) > planck_band(T, MWIR_LO, MWIR_HI),
       "band radiance rises with T")
    ok(dplanck_dT(T, MWIR_LO, MWIR_HI) > 0, "dL/dT positive")
    ok(abs(IR_DESIGN["T_belly"] - IR_DESIGN["T_air"]) < 10.0, "skin within 10 K of the air")
    ok(IR_DESIGN["T_top"] < IR_DESIGN["T_air"], "top skin radiates to a colder sky")
    ok(DJ_MWIR_OVERHEAD > 0 and DJ_LWIR_OVERHEAD > DJ_MWIR_OVERHEAD,
       "an ambient-temperature body is brighter in LWIR than MWIR")
    for name, band, R_det, snr0 in IR_RANGES[H_AGL]:
        ok(R_det >= 0 and snr0 > 0, f"IR range defined for {name}")
    s_w = IR_SENSORS[1]
    ok(ir_detect_ground_range(s_w, H_AGL)[0] >= ir_detect_ground_range(IR_SENSORS[2], H_AGL)[0],
       "a narrower IFOV sees further")
    # --- acoustic
    ok(acoustic_at(H_AGL, 0.0, pusher_db=0.0)["LA"] < acoustic_at(H_AGL, 0.0)["LA"],
       "lower source level, lower received level")
    ok(audible_ground_range(H_LOW_AGL, pusher_db=0.0)[0]
       <= audible_ground_range(H_LOW_AGL)[0], "audible range falls with source level")
    ok(acoustic_at(H_HIGH_AGL, 0.0)["LA"] < acoustic_at(H_LOW_AGL, 0.0)["LA"],
       "received level falls with altitude")
    ok(absorption_db(1000.0, H_FIELD + H_AGL, H_FIELD, H_AGL) >
       absorption_db(125.0, H_FIELD + H_AGL, H_FIELD, H_AGL), "absorption rises with frequency")
    r1 = 1000.0
    ok(abs((spl(gutin_prms(1, r1, math.pi / 2)) - spl(gutin_prms(1, 2 * r1, math.pi / 2)))
           - 20 * math.log10(2)) < 1e-6, "Gutin far field: 6 dB per doubling of distance")
    ok(abs(BPF_HZ - B_BLADES * RPM_CRUISE / 60) < 1e-12, "BPF = B x rpm / 60")
    # --- visual
    ok(abs(fresnel_normal(N_GLASS) - ((N_GLASS - 1) / (N_GLASS + 1)) ** 2) < 1e-15, "Fresnel")
    ok(visual_range(H_AGL, VIS_CLEAR, C0_COUNTERSHADED, SEARCH_FACTOR["unalerted search"])
       <= VISUAL_UNALERTED_DESIGN, "lower inherent contrast, shorter visual range")
    ok(VISUAL[(H_AGL, "clear", "unalerted search", BINOC_MAG)] >= VISUAL_UNALERTED_DESIGN,
       "binoculars never shorten the range")
    ok(VISUAL[(H_AGL, "haze", "unalerted search", 1.0)] <= VISUAL_UNALERTED_DESIGN,
       "haze never lengthens the range")
    ok(glint(H_AGL, R_AR_COATED)[0] < glint(H_AGL, R_GE_VISIBLE)[0],
       "AR coating dims the glint")
    ok(glint(2 * H_AGL, R_GE_VISIBLE)[0] < glint(H_AGL, R_GE_VISIBLE)[0], "glint falls with range")
    # --- altitude cost
    t_pd = pd.endurance_at(H_FIELD)[0]
    ok(abs(ALT_TRADE[H_AGL]["t"] - t_pd) < 1e-9,
       "altitude_endurance reproduces pd.endurance_at at the design altitude")
    ok(abs(t_pd - pd.T_ONSTATION_AVAIL) < 1e-6, "and that is layer 1's published station time")
    for h in ACOUSTIC_ALTS:
        ok(abs(ALT_TRADE_PD[h]["t"] - ALT_TRADE[h]["t"]) <= ALT_CROSSCHECK_TOL_H,
           f"sig's altitude_endurance agrees with pd.endurance_at(h_agl={h:,.0f})")
        ok(abs(ALT_TRADE_PD[h]["E_climb"] - ALT_TRADE[h]["E_climb"]) < 1e-6, f"same climb energy at {h:,.0f} m")
    ok(abs(ALT_TRADE_PD[H_AGL]["t"] - pd.endurance_at(H_FIELD, h_agl=pd.H_AGL_DESIGN)[0]) < 1e-12,
       "the published trade calls pd.endurance_at(h_agl=) itself")
    ok(abs(DESCENT_RATE - pd.DESCENT_RATE) < 1e-9, "descent rate recovered from pd's bookkeeping = pd.DESCENT_RATE")
    ok(pd.MISSION["t_climb"] > 60 and pd.MISSION["t_climb"] / 60 < 24 * 60,
       "pd.MISSION t_climb is in seconds (the v1 fallback multiplied it by 3,600)")
    ok(T_STATION_LOW > T_STATION_DESIGN > T_STATION_HIGH, "station time falls with altitude")
    ok(ALT_TRADE_NAIVE[H_HIGH_AGL] > T_STATION_HIGH,
       "the fixed-climb call overstates station time at 5,000 m")
    ok(ALT_TRADE_NAIVE[H_LOW_AGL] < T_STATION_LOW,
       "and understates it at 300 m")
    ok(abs(ALT_TRADE_NAIVE[H_AGL] - T_STATION_DESIGN) < 1e-9, "naive = honest at the design altitude")
    ok(ALT_TRADE[H_HIGH_AGL]["E_climb"] > ALT_TRADE[H_AGL]["E_climb"] > ALT_TRADE[H_LOW_AGL]["E_climb"],
       "climb energy rises with altitude")
    ok(H_AGL_MAX_REQ is None or H_AGL_MAX_REQ >= H_AGL, "requirement ceiling at or above design if it exists")
    ok((H_AGL_MAX_REQ is None) == (T_STATION_DESIGN < pd.T_ONSTATION_REQ), "a ceiling exists iff the design meets the requirement")
    if H_AGL_MAX_REQ is not None and H_AGL_MAX_REQ < H_HIGH_AGL + 3000.0:
        ok(altitude_endurance_pd(H_AGL_MAX_REQ)["t"] >= pd.T_ONSTATION_REQ
           and altitude_endurance_pd(H_AGL_MAX_REQ + 1.0)["t"] < pd.T_ONSTATION_REQ,
           "the ceiling is the last height that holds the requirement")
        ok(abs(H_AGL_MAX_REQ - H_AGL_MAX_REQ_XCHECK) < 0.01, "and the cross-check finds the same ceiling")
    ok(len(REQUIREMENTS) == 4 and all(r[0].startswith("R-SIG-") for r in REQUIREMENTS),
       "R-SIG-1..4 stated")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("REFL_CFRP 0.85: carbon laminate power reflectivity vs metal, X and L",
     "published CFRP plate data run 0.7-0.95 with ply angle and polarisation; R-SIG-1"),
    ("UPPER_SAG_SHARE 0.75 of SD7062 thickness above the chord",
     "sets the upper-surface chordwise radius in the singly-curved plate model"),
    ("aspect window +/-10 deg az, +/-2 deg el, 0.5 deg step (JITTER_*)",
     "crab and turbulence wander of a mapping aircraft; the mean RCS is taken over it"),
    ("reference ground radar at 10 km ground range, all ground sensors on a 10 m mast",
     "sets the nose/side elevation and the horizon; a geometry convention"),
    ("PO validity at k x d/2 >= pi (dimension >= lambda/2)",
     "a convention; below it the scatterer is resonant and PO is not trusted"),
    ("reference radar classes: 1 m^2 at 8 / 25 / 120 km",
     "generic CLASS placeholders to give RCS a range unit, not any real system"),
    ("MWIR/LWIR sea-level extinction 0.15e-3 / 0.25e-3 1/m, grey",
     "the band is not grey: the single largest simplification in section 2"),
    ("EPS_MOTOR 0.80, EPS_GROUND 0.95", "anodised can; terrain in band"),
    ("DT_SKY_EFFECTIVE_K 30 K below local air at 3-5 km",
     "sets the upper-skin radiative balance only"),
    ("ENSQUARED 0.6, SNR_DET_IR 6", "point-target energy on peak pixel; Pd ~0.9 threshold"),
    ("uncooled LWIR sensor classes: 12 um pitch, f 100 mm / 25 mm, NETD 50 mK",
     "generic CLASS placeholders"),
    ("PUSHER_DB +10 dB on every tone", "measured pusher increments run 5-20 dB; R-SIG-3"),
    ("ETA_ACOUSTIC 5e-6 broadband acoustic efficiency, spread evenly over 125-2000 Hz octaves",
     "band 1e-6 to 2e-5 at tip Mach ~0.35"),
    ("ambient octave spectra, quiet rural night / rural day", "stated reference environments"),
    ("RH 50% along the acoustic path; ground gain +3 dB; masking offset -4 dB",
     "ISO 9613-1 input; incoherent ground reflection; the classic masked-threshold figure"),
    ("C0_BELLY -0.60, C0_COUNTERSHADED -0.15", "inherent contrast band -0.3 to -0.9"),
    ("C_INF 0.01, Ricco angle 6 arcmin, search factors 1.5 / 5.0",
     "Blackwell-class daylight threshold and field factors"),
    ("E_SUN_LUX 1.2e5 lx at altitude; R_AR_COATED 0.005; R_GE_VISIBLE 0.45",
     "direct solar illuminance; AR residual; germanium in the visible; R-SIG-4"),
    ("visibility 23 km clear / 5 km haze", "the MODTRAN rural conventions isr also uses"),
    ("300 m and 5,000 m AGL alternatives", "the brief's trade points"),
]


def main():
    radar_report()
    ir_report()
    acoustic_report()
    visual_report()
    altitude_report()
    convergence_report()
    requirements_report()
    selfcheck()
    _head("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
