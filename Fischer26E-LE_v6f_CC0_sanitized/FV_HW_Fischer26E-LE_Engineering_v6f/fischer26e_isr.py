#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — SENSOR GEOMETRY, THE TURRET, AND WHAT THE AIRCRAFT CAN SEE,
LAYER 3 (`isr`)
=======================================================================

The imaging chain of the 26E ISR mapper from the ground pixel to the published
claim: both channels of the belly turret as sensors, the image-quality rating
(NIIRS) each gives at the design altitude by the General Image-Quality
Equation, the swath and coverage rate at the DERIVED cruise speed, the
atmosphere over the slant path in three named climates, the motion and jitter
that smear the pixel, the geolocation error budget, the turret and the mast
set as drag, the turret's field of regard against the airframe, the retract
question, and the salvage EO-only fit. Closes R-PD-MWIR and R-PD-TURRET and
owns every imaging figure the F.7E pages carry. Imports layer 1
(`fischer26e_pd.py`) and layer 2 (`fischer26e_sd.py`) and never redefines a
number that exists there.

WHAT THIS IS
------------
A first-principles imaging-chain budget. Ground sample distance from focal
length, pitch and slant geometry; a system MTF built from diffraction,
wavefront error, the detector aperture, motion smear and line-of-sight jitter;
the relative edge response and edge overshoot integrated from that MTF; the
signal-to-noise ratio from a photon budget (a solar-irradiance model for the
EO channel, a Planck integral for the cooled MWIR channel); and the NIIRS from
GIQE 5 with GIQE 4 as a cross-check — both cited, both with their fitted
validity band stated. Atmospheric transmission is a Beer-Lambert integral of
band-averaged extinction coefficients with stated scale heights along the real
slant path. Geolocation is an error propagation through the pixel-to-ground
geometry with a numerically integrated bivariate-normal CEP. The turret's drag
is a Hoerner spherical-segment build-up handed BACK to layer 1's polar and
mission by calling `pd.drag_polar()` and `pd.endurance_at()` with the module
globals `pd.CD_TURRET`, `pd.GIMBAL_D`, `pd.CD_MAST` set and restored, so the
on-station delta comes from the frozen mission and not from a proportionality.

RE-BASELINE 2 (2026-09-28)
--------------------------
The operator adopted this file's night-NIIRS-6 turret (the "N6") and set the
on-station requirement to pd.T_ONSTATION_REQ; R-ISR-6 is CLOSED. Layer 1 now
carries the N6 build-up (pd.GIMBAL_MASS, pd.GIMBAL_D) and this file's bare C_D
(pd.CD_TURRET) as CITED snapshots, so re-deriving them here on the new
aircraft is a CONVERGENCE check, published in its own section with a stated
tolerance, not a finding against layer 1. The build-up is anchored on the
F.7E-class turret it always was (TURRET_D_CLASS, GIMBAL_MASS_CLASS, the v1
layer-1 figures, kept here as the anchors). Every imaging figure is re-rated
at the new cruise speed; the mast-fairing lever, the fixed-85 and 15-300
alternatives and the retract question are re-priced on the new aircraft and
pod through pd.endurance_at and pd.volume_closure.

WHAT THIS IS NOT
----------------
Not a measured sensor. No lens has been on a bench, no turret on a rate table,
no core in a cold chamber, and no image has been rated by an analyst. The
GIQE is a regression fitted to rated imagery in a stated band; outside it the
NIIRS printed here is an extrapolation and is labelled as one. The IR NIIRS
scale is a separate rating scale and no public GIQE fit exists for MWIR; the
MWIR NIIRS here is the visible GIQE applied to the MWIR chain, which is
common practice and is labelled as such. Band-averaged extinction
coefficients are LOWTRAN-class values, not a LOWTRAN run. The airframe's
residual body rates come from `dyn` (imported, guarded: a cited v1 value is
the fallback when the sibling is absent or mid-edit); the imaging chain keeps
a stated placeholder, marked ASSUMED, and section 5 runs both. Where a test is the only honest answer the
file states a REQUIREMENT `R-ISR-<n>` with an acceptance number.

METHOD AND SOURCES
------------------
Image quality: Leachtenauer, Malila, Irvine, Colburn, Salvaggio, "General
Image-Quality Equation: GIQE", Applied Optics 36(32), 1997 (GIQE 4: NIIRS =
10.251 - a log10 GSD + b log10 RER - 0.656 H - 0.344 G/SNR, GSD in inches,
a = 3.32 / b = 1.559 for RER >= 0.9, a = 3.16 / b = 2.817 below; fitted on
visible imagery, GSD 3-80 in, NIIRS 2-9). Harrington, Blanchard, Salacain,
Smith, Amanik, "General Image Quality Equation; GIQE version 5", NGA, 2015
(NIIRS = 9.57 - 3.32 log10 GSD + 3.32 (1 - exp(-1.9/SNR)) log10 RER
- 2.0 (log10 RER)^4 - 1.8/SNR; fitted on visible imagery with RER 0.2-0.9 and
SNR 2-...). Edge response from the MTF by the sine integral (Holst,
*Electro-Optical Imaging System Performance*, 5th ed., ch. on MTF; Boreman,
*Modulation Transfer Function in Optical and Electro-Optical Systems*, 2001).
Diffraction MTF for a circular aperture (Goodman); wavefront-error MTF by the
Shannon empirical relation (Shannon, in *Handbook of Optics* vol. I). Radiometry
by the photon budget (Holst ch. on radiometry; Planck's law integrated
numerically). Atmosphere: Beer-Lambert with band-averaged extinction
coefficients of the LOWTRAN 7 class (Kneizys et al., AFGL-TR-88-0177, 1988, as
tabulated by Holst and by Accetta & Shumaker, *IR/EO Systems Handbook* vol. 2,
1993), Koschmieder's 3.912/V for the visible aerosol term, exponential scale
heights for aerosol and water vapour. Range performance by the Johnson
criteria (Johnson, 1958; the NVESD N50 values as tabulated by Holst) — the
older method, stated as such; the NVESD TTP metric supersedes it and is not
implemented here. Turret drag from Hoerner, *Fluid-Dynamic Drag*, 1965, ch. III
(spheres and spherical segments) and ch. V (protuberances on walls), with the
subcritical sphere, the hemisphere-on-wall and the faired-protuberance values
as the anchors and an interpolation on exposed height that is stated and
ASSUMED. Mast drag from the same, ch. III (circular cylinders, finite aspect
ratio) and ch. VI (strut sections). CEP from the bivariate normal integrated
numerically; the Grubbs linear approximation (CEP = 0.615 s_min + 0.562 s_max)
is printed beside it as a check. Everything assumed rather than derived or
cited is marked ASSUMED in the output and listed at the end.
"""
import io
import math
import contextlib
import fischer26e_pd as pd
import fischer26e_sd as sd


def _sibling(name):
    """Import a layer-3 sibling quietly; None if it is absent, broken or
    mid-edit (other modules are re-baselined concurrently)."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return __import__(name)
    except Exception:
        return None


def _sib_attr(mod, name, fallback):
    """mod.name if the sibling loaded and exports a finite number, else the
    fallback. Returns (value, came_from_sibling)."""
    v = getattr(mod, name, None) if mod is not None else None
    if isinstance(v, (int, float)) and math.isfinite(v):
        return v, True
    return fallback, False


dyn = _sibling("fischer26e_dyn")

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
H_AGL = pd.H_AGL_DESIGN            # m AGL, the design point
V_GROUND = pd.V_CRUISE_DESIGN      # m/s TAS at the design point = ground speed, no wind
RHO_CR, T_CR, MU_CR = pd.RHO_CR, pd.T_CR, pd.MU_CR
TURRET_D_L1 = pd.GIMBAL_D          # m, the ball layer 1 draws: since re-baseline 2
#                                    the N6, CITED from this file's v1 build-up
TURRET_EXPOSED_L1 = pd.GIMBAL_EXPOSED
CD_TURRET_L1 = pd.CD_TURRET        # layer 1's snapshot of this file's bare C_D
GIMBAL_MASS_L1 = pd.GIMBAL_MASS    # layer 1's snapshot of GIMBAL_MASS_N6
# The build-up's CLASS ANCHORS. v1 of layer 1 carried the F.7E-class turret
# (3.00 kg in a 180 mm ball, C_D 0.35 ASSUMED); the mechanism mass, the
# smallest ball and the stabilisation power (pd's 10 W "F.7E table" hotel line)
# of every turret this file builds are scaled from THAT turret. Re-baseline 2
# replaced layer 1's row with this file's N6, so the anchors are kept here —
# CITED, v1 fischer26e_pd GIMBAL_D / GIMBAL_MASS / CD_TURRET.
TURRET_D_CLASS = 0.180             # m
GIMBAL_MASS_CLASS = 3.00           # kg
CD_TURRET_V1_L1 = 0.35             # the v1 layer-1 assumption R-PD-TURRET replaced
GIMBAL_MASS_BAND = (2.0, 4.5)      # kg, the class band pd's sensitivity runs (pd section 7)
# v1 results of THIS file, CITED from ../v1_snapshot/out/pages_fischer26e_isr.md,
# kept only to state what re-baseline 2 moved (never used in a computation):
V_GROUND_V1 = 19.73                # m/s, v1 derived cruise
MWIR_F_N6_V1 = 0.175               # m, the v1 night-NIIRS-6 focal length
MAST_FAIR_GAIN_V1_H = 0.49         # h, v1 on-station gain from faired masts
RETRACT_DEFICIT_V1 = 0.037         # m, v1 pod-depth deficit on the 180 mm ball
CRYO_STEADY_W = next(w for n_, w, _s in pd.HOTEL_ITEMS if "cryocooler" in n_)
GIMBAL_STAB_W = next(w for n_, w, _s in pd.HOTEL_ITEMS if "stabilisation" in n_)
GIMBAL_ELEC_W = next(w for n_, w, _s in pd.HOTEL_ITEMS if "gimbal electronics" in n_)

# physical constants
H_PLANCK = 6.62607015e-34   # J s
C_LIGHT = 2.99792458e8      # m/s
K_BOLTZ = 1.380649e-23      # J/K
IN_M = 0.0254               # m per inch — the GIQE takes GSD in inches

# ─────────────────────────────────── 0. the F.7E claims this file must own
# CITED from the F.7E pages (fischer26e.html, the SDK page, 2026-09-07). Each is
# re-derived below and the derivation says which channel and which definition
# reproduces it — or that none does.
F7E_GSD_WIDE = 0.53         # m/px, "wide"
F7E_GSD_ID = 0.075          # m/px, "ID"
F7E_NIIRS_WIDE, F7E_NIIRS_CLASSIFY, F7E_NIIRS_ID = 4.0, 5.0, 7.0
F7E_COVERAGE_KM2_H = 120.0  # km^2/h
F7E_FOOTPRINT_RATIO = 711.0 # "711x footprint"
F7E_ZOOM_RATIO = 34.0       # "34x"
F7E_AGL_SIGMA = 5.0         # m, "5 m AGL" — the Nordic AGL accuracy figure
F7E_MWIR_F = 0.085          # m, the 85 mm MWIR lens the F.7E table implies
#                             (R-PD-MWIR in layer 1 computes 56 cm/px through it)
SDK_CEP_M = 4.4             # m, the SDK page's geolocation figure
V_CRUISE_L1 = pd.V_CRUISE_L1   # the encyclopedia's 16.4 m/s, for the coverage claim

# ──────────────────────────────────────────────── 1. the two channels, defined
# Every figure here is a class figure for the sensor block named, and is
# ASSUMED until a unit is on the bench. The spec-card fixes "cooled-MWIR
# 640x512 EO/IR zoom gimbal"; it fixes neither the EO block nor the lenses.
#
# EO: a 4K (3840x2160) block camera on a 1/1.8"-class CMOS at 2.0 um pitch
# (Sony IMX334-class), integrated continuous zoom. 2.0 um is what makes the
# F.7E's 7.5 cm/px come out of an 85 mm focal length at 3,200 m — that is the
# one pairing that reproduces the ID claim, so the pitch is fixed by it and
# said so. The zoom range is the "34x" class the F.7E states.
EO_NX, EO_NY = 3840, 2160
EO_PITCH = 2.0e-6           # m — ASSUMED (1/1.8" 4K class), fixed by the ID claim
EO_W = EO_NX * EO_PITCH     # sensor width, m
EO_F_WIDE = 4.3e-3          # m, wide end — ASSUMED, block-camera class
EO_F_NARROW = EO_F_WIDE * F7E_ZOOM_RATIO     # 34x: 146 mm
EO_F_ID = H_AGL * EO_PITCH / F7E_GSD_ID      # the focal length the ID claim implies
EO_F_WIDE_CLAIM = H_AGL * EO_PITCH / F7E_GSD_WIDE   # ... and the "wide" claim
EO_AP_NARROW = 0.0325       # m, entrance pupil at the narrow end — ASSUMED
#                             (f/4.5 at 146 mm, block-camera class)
EO_FNUM_MIN = 1.8           # f-number at the wide end — ASSUMED, class
EO_LAMBDA = 0.55e-6         # m, band centre for diffraction
EO_BAND_LO, EO_BAND_HI = 0.45e-6, 0.65e-6   # m, the panchromatic band used
EO_QE = 0.55                # quantum efficiency at band centre — ASSUMED, class
EO_READ_NOISE_E = 2.5       # e- rms — ASSUMED, class (rolling-shutter CMOS)
EO_FULL_WELL_E = 7000.0     # e-, a 2.0 um pixel — ASSUMED, class
EO_T_INT_MAX = 4.0e-3       # s, longest exposure the auto-exposure may take
EO_TAU_OPTICS = 0.75        # lens + window + IR-cut transmission — ASSUMED
EO_WFE_WAVES = 0.10         # rms wavefront error, waves — ASSUMED for a zoom
EO_WELL_TARGET = 0.30       # auto-exposure fills the well to this on the background
EO_SUN_ELEV_NORDIC = 10.0   # deg — a Nordic winter noon at 63 N (Feb/Nov)
EO_SUN_ELEV_SAHEL = 55.0    # deg — Sahel mid-morning
EO_RHO_TARGET, EO_RHO_BACKGROUND = 0.15, 0.07   # GIQE 4's 15%/7% SNR definition
E_SUN_BAND_TOA = 530.0      # W/m^2 in 0.45-0.65 um at the top of the atmosphere:
#                             39% of the 1361 W/m^2 solar constant (ASTM E490 spectrum)
SCATTER_TO_GROUND = 0.50    # fraction of the light scattered out of the direct beam
#                             that still reaches the ground as diffuse skylight —
#                             ASSUMED (single-scattering split); it is what keeps a
#                             hazy Nordic noon from being dark

# MWIR: the cooled 640x512 at 15 um the spec-card names, on an f/4 cold shield
# (the class standard for an MWIR HOT core), behind either the 85 mm lens the
# F.7E table implies or a 15-300 mm continuous zoom (the Ophir SupIR class).
MWIR_NX, MWIR_NY = 640, 512
MWIR_PITCH = 15.0e-6        # m — spec-card
MWIR_W = MWIR_NX * MWIR_PITCH
MWIR_FNUM = 4.0             # cold-shield f/4 — class standard, ASSUMED
MWIR_BAND_LO, MWIR_BAND_HI = 3.7e-6, 4.8e-6   # m, with the CO2 notch cut below
MWIR_NOTCH_LO, MWIR_NOTCH_HI = 4.2e-6, 4.45e-6   # the 4.3 um CO2 band, opaque
MWIR_LAMBDA = 4.2e-6        # m, effective band centre for diffraction
MWIR_QE = 0.70              # — ASSUMED, InSb / HOT MCT / T2SL class
MWIR_FULL_WELL_E = 7.0e6    # e-, a 15 um ROIC — ASSUMED, class
MWIR_WELL_TARGET = 0.50     # integration set to half well on the background — practice
MWIR_T_INT_MAX = 10.0e-3    # s, longest integration the frame rate allows
MWIR_TAU_OPTICS = 0.80      # lens + window — ASSUMED
MWIR_WFE_WAVES = 0.07       # rms wavefront error — ASSUMED, a diffraction-limited IR lens
MWIR_T_BACKGROUND = 290.0   # K, the night ground the SNR is defined against
MWIR_DT_GIQE = 2.0          # K, the target-background contrast the MWIR SNR is
#                             defined on for the GIQE — ASSUMED (no IR GIQE exists)
MWIR_READ_NOISE_E = 300.0   # e- rms, ROIC — ASSUMED, class
MWIR_F_ZOOM_WIDE, MWIR_F_ZOOM_NARROW = 15.0e-3, 300.0e-3   # m, the 15-300 class
MWIR_ZOOM_LENS_MASS = 2.5   # kg, a 15-300 f/4 cooled MWIR zoom — ASSUMED, band
#                             2.0-3.0 (Ophir SupIR class catalogue)
MWIR_ZOOM_LENS_L = 0.300    # m, its length — ASSUMED, class
MWIR_ZOOM_LENS_D = 0.110    # m, its barrel diameter — ASSUMED, class
MWIR_ZOOM_MOTORS_W = 3.0    # W mean, zoom and focus drives — ASSUMED
MWIR_FIXED_LENS_MASS = 0.25 # kg, an 85 mm f/4 fixed — ASSUMED, class
MWIR_FIXED_LENS_L = 0.075   # m
MWIR_CORE_MASS = 0.55       # kg, cooled 640x512 core with rotary cooler — ASSUMED, class
MWIR_CORE_L = 0.120         # m, dewar + cooler behind the lens flange — ASSUMED, class
EO_BLOCK_MASS = 0.15        # kg, the 4K zoom block — class
TURRET_SHELL_KG_PER_M2 = 4.0    # kg/m^2 of sphere surface: carbon shell, window, seals — ASSUMED
TURRET_MECH_MASS_BASE = 0.90    # kg, two axes, motors, encoders, slip ring, IMU,
#                                 electronics — ASSUMED for the TURRET_D_CLASS ball
TURRET_MECH_MASS_PER_KG = 0.20  # kg of mechanism per kg of payload it stabilises — ASSUMED
TURRET_TRAIN_FILL = 0.90    # the longest optical element may occupy this fraction
#                             of the ball diameter — ASSUMED packing rule
TURRET_FOLD_CLEARANCE = 0.030   # m, a fold mirror between lens and core so the core
#                                 lies across the lens, not behind it — the class
#                                 practice for cooled balls; ASSUMED

# stabilisation and motion
BODY_RATE_RMS_ASSUMED = 3.0     # deg/s rms, airframe residual body rate in
#                                 turbulence — ASSUMED PLACEHOLDER; `dyn` publishes it
BODY_RATE_BW_HZ = 0.8           # Hz, where that rate spectrum lives — ASSUMED
GIMBAL_LOOP_BW_HZ = 20.0        # Hz, closed-loop rate-loop bandwidth — ASSUMED, class
GIMBAL_JITTER_FLOOR_URAD = 50.0 # urad rms, the turret's own floor (cogging,
#                                 bearings, structure) — ASSUMED, class band 25-100
GIMBAL_JITTER_BAND = (25.0, 100.0)
SUPERCAM_NX, SUPERCAM_NY = 1920, 1080
SUPERCAM_PITCH = 2.9e-6         # m — 1/2.8" 1080p block class, ASSUMED
SUPERCAM_F_WIDE, SUPERCAM_F_NARROW = 4.3e-3, 129.0e-3   # 30x class, ASSUMED
SUPERCAM_AP_NARROW = 0.028      # m — ASSUMED
SUPERCAM_JITTER_URAD = 150.0    # urad rms, a light 2-axis EO gimbal — ASSUMED

# overlap and coverage
SIDELAP = 0.20              # cross-track overlap between adjacent strips — mapping practice
FORELAP = 0.60              # along-track overlap between frames — mapping practice


def gsd_nadir(f, pitch, h=H_AGL):
    """Ground sample distance at nadir, m/px."""
    return h * pitch / f


def gsd_oblique(f, pitch, look_deg, h=H_AGL):
    """(GSD cross-look, GSD along-look, geometric mean, slant range) at a look
    angle from nadir over flat ground: cross scales with slant range, along
    with slant range / cos(look)."""
    th = math.radians(look_deg)
    R = h / math.cos(th)
    gx = R * pitch / f
    gy = gx / math.cos(th)
    return gx, gy, math.sqrt(gx * gy), R


def footprint(f, pitch, nx, ny, h=H_AGL):
    """(cross m, along m, area m^2) of one frame at nadir."""
    g = gsd_nadir(f, pitch, h)
    return nx * g, ny * g, nx * ny * g * g


def swath_and_coverage(f, pitch, nx, v=V_GROUND, sidelap=SIDELAP, h=H_AGL):
    """(swath m, effective swath m, coverage km^2/h) with the cross-track
    dimension across track and the stated sidelap."""
    sw = nx * gsd_nadir(f, pitch, h)
    eff = sw * (1 - sidelap)
    return sw, eff, eff * v * 3.6 / 1000


def eo_fnum(f):
    """The EO zoom's f-number: aperture-limited at the narrow end, floor at the
    wide end."""
    return max(EO_FNUM_MIN, f / EO_AP_NARROW)


def q_ratio(lam, fnum, pitch):
    """Q = lambda F# / pitch: 2 is Nyquist-matched, <2 is undersampled."""
    return lam * fnum / pitch


# ───────────────────────────────────────────── 2. MTF, edge response, RER
def mtf_diffraction(xi, xi_c):
    """Circular-aperture diffraction MTF at spatial frequency xi (any unit) with
    cutoff xi_c in the same unit."""
    if xi >= xi_c:
        return 0.0
    r = xi / xi_c
    return (2 / math.pi) * (math.acos(r) - r * math.sqrt(1 - r * r))


def mtf_wfe(xi, xi_c, wfe_waves):
    """Shannon's empirical wavefront-error factor: 1 - (W/0.18)^2 (1 - 4 (nu - 0.5)^2)."""
    if xi >= xi_c:
        return 0.0
    nu = xi / xi_c
    return max(0.0, 1 - (wfe_waves / 0.18) ** 2 * (1 - 4 * (nu - 0.5) ** 2))


def sinc(x):
    return 1.0 if abs(x) < 1e-12 else math.sin(math.pi * x) / (math.pi * x)


def mtf_system(xi, q, wfe, smear_px, jitter_px):
    """System MTF at xi cycles per PIXEL: diffraction x WFE x detector aperture
    x linear smear x Gaussian jitter. Optical cutoff in cycles/px is 1/Q."""
    xi_c = 1.0 / q
    return (mtf_diffraction(xi, xi_c) * mtf_wfe(xi, xi_c, wfe) * abs(sinc(xi))
            * abs(sinc(xi * smear_px))
            * math.exp(-2 * math.pi ** 2 * jitter_px ** 2 * xi ** 2))


def edge_response(x_px, q, wfe, smear_px, jitter_px, n=1200):
    """ER(x) = 1/2 + (1/pi) int_0^inf MTF(xi) sin(2 pi xi x) / xi dxi, integrated
    to the optical cutoff, where the system MTF is identically zero."""
    xi_c = 1.0 / q
    dxi = xi_c / n
    acc = 0.0
    for i in range(n):
        xi = (i + 0.5) * dxi
        acc += mtf_system(xi, q, wfe, smear_px, jitter_px) * math.sin(2 * math.pi * xi * x_px) / xi
    return 0.5 + acc * dxi / math.pi


def rer_and_overshoot(q, wfe, smear_px=0.0, jitter_px=0.0):
    """(RER, H): the relative edge response ER(+0.5) - ER(-0.5) and the GIQE 4
    edge overshoot, the maximum ER between 1.0 and 3.0 px past the edge (with no
    MTF compensation applied there is none to speak of, and G = 1)."""
    er = lambda x: edge_response(x, q, wfe, smear_px, jitter_px)
    rer = er(0.5) - er(-0.5)
    H = max(er(1.0 + 0.25 * i) for i in range(9))
    return rer, H


# ───────────────────────────────────────────────── 3. radiometry and SNR
def planck_photon_radiance(lam, T):
    """Spectral photon radiance, photons / (s m^2 sr m), Planck."""
    x = H_PLANCK * C_LIGHT / (lam * K_BOLTZ * T)
    return 2 * C_LIGHT / lam ** 4 / math.expm1(x)


def mwir_band_photons(T, n=220):
    """Photon radiance of a blackbody at T integrated over the MWIR band with
    the CO2 notch removed, photons / (s m^2 sr)."""
    acc = 0.0
    dl = (MWIR_BAND_HI - MWIR_BAND_LO) / n
    for i in range(n):
        lam = MWIR_BAND_LO + (i + 0.5) * dl
        if MWIR_NOTCH_LO <= lam <= MWIR_NOTCH_HI:
            continue
        acc += planck_photon_radiance(lam, T) * dl
    return acc


def mwir_electrons(T, t_int, tau_atm=1.0, fnum=MWIR_FNUM):
    """Electrons per pixel from a scene at T through the optics: L_q * pi/(4 F^2)
    * A_pix * t * tau. The cold shield sees the scene through the lens only."""
    A = MWIR_PITCH ** 2
    return (mwir_band_photons(T) * math.pi / (4 * fnum ** 2) * A * t_int
            * MWIR_TAU_OPTICS * tau_atm * MWIR_QE)


def mwir_integration_time(T=MWIR_T_BACKGROUND):
    """The integration time that puts the background at MWIR_WELL_TARGET of
    the well, capped at the frame-rate limit."""
    per_s = mwir_electrons(T, 1.0)
    return min(MWIR_T_INT_MAX, MWIR_WELL_TARGET * MWIR_FULL_WELL_E / per_s)


def mwir_netd(T=MWIR_T_BACKGROUND, t_int=None):
    """NETD from the shot noise of the background photons plus the read noise:
    NETD = sqrt(N + r^2) / (dN/dT). First principles; no vendor figure."""
    t_int = mwir_integration_time(T) if t_int is None else t_int
    N = mwir_electrons(T, t_int)
    dN = (mwir_electrons(T + 0.5, t_int) - mwir_electrons(T - 0.5, t_int)) / 1.0
    return math.sqrt(N + MWIR_READ_NOISE_E ** 2) / dN, N, t_int


def mwir_snr(dT, tau_atm, T=MWIR_T_BACKGROUND):
    """SNR of a target dT above a background at T seen through transmission
    tau_atm: the apparent contrast is dT * tau (the path radiance at the
    background temperature fills in what the target loses)."""
    netd, N, t = mwir_netd(T)
    return dT * tau_atm / netd


def eo_irradiance_ground(sun_elev_deg, sigma_vis_km):
    """Band irradiance on the ground, W/m^2, for a sun elevation and a visible
    extinction coefficient (1/km): direct term through an air-mass-scaled
    exponential of the boundary-layer optical depth, plus a diffuse fraction.
    A stated model, ASSUMED; a MODTRAN run replaces it."""
    el = math.radians(sun_elev_deg)
    airmass = 1 / max(math.sin(el), 0.05)
    od_vertical = sigma_vis_km * AEROSOL_SCALE_KM + 0.10   # aerosol column + Rayleigh 0.1
    transmitted = math.exp(-od_vertical * airmass)
    return E_SUN_BAND_TOA * math.sin(el) * (transmitted + SCATTER_TO_GROUND * (1 - transmitted))


def eo_electrons_per_s(rho, E_ground, fnum, tau_atm):
    """Electrons per second per pixel from a Lambertian surface of reflectance
    rho under E_ground: L = rho E / pi; E_det = pi L tau / (4 F^2)."""
    L = rho * E_ground / math.pi
    E_det = math.pi * L * EO_TAU_OPTICS * tau_atm / (4 * fnum ** 2)
    P = E_det * EO_PITCH ** 2
    E_photon = H_PLANCK * C_LIGHT / EO_LAMBDA
    return P / E_photon * EO_QE


def eo_exposure(f, sun_elev_deg, sigma_vis_km, tau_atm, v=V_GROUND, h=H_AGL,
                pitch=EO_PITCH, fnum=None):
    """Auto-exposure: fill the well to EO_WELL_TARGET on the background, cap
    at EO_T_INT_MAX. Returns (t_int, N_bg, N_tg, SNR_giqe, smear_px)."""
    fnum = eo_fnum(f) if fnum is None else fnum
    E = eo_irradiance_ground(sun_elev_deg, sigma_vis_km)
    rate_bg = eo_electrons_per_s(EO_RHO_BACKGROUND, E, fnum, tau_atm) * (pitch / EO_PITCH) ** 2
    rate_tg = eo_electrons_per_s(EO_RHO_TARGET, E, fnum, tau_atm) * (pitch / EO_PITCH) ** 2
    t = min(EO_T_INT_MAX, EO_WELL_TARGET * EO_FULL_WELL_E / max(rate_bg, 1e-9))
    N_bg, N_tg = rate_bg * t, rate_tg * t
    noise = math.sqrt(N_tg + EO_READ_NOISE_E ** 2)
    snr = (N_tg - N_bg) / noise
    smear_px = v * t / gsd_nadir(f, pitch, h)
    return t, N_bg, N_tg, snr, smear_px


# ───────────────────────────────────────────── 4. the atmosphere, slant path
# Band-averaged extinction coefficients, 1/km at the surface, split into an
# aerosol term (scale height AEROSOL_SCALE_KM) and a molecular term (water
# vapour continuum and lines; scale height H2O_SCALE_KM), for three named
# conditions. LOWTRAN 7 class values (Kneizys et al. 1988) as tabulated by
# Holst ch. 4 and Accetta & Shumaker vol. 2 ch. 1: rural aerosol at 23 km
# visibility, rural aerosol at 5 km, desert aerosol at 5 km; subarctic winter,
# midlatitude summer and tropical molecular profiles respectively. The visible
# aerosol term is Koschmieder's 3.912/V. Every number is a CLASS value and is
# ASSUMED at the +/-30% a band average carries against a line-by-line run.
AEROSOL_SCALE_KM = 1.2
H2O_SCALE_KM = 2.0
ATMOSPHERES = {
    "Nordic clear (23 km vis, subarctic winter)": dict(
        vis_km=23.0, vis_aero=3.912 / 23.0, vis_mol=0.02,
        mwir_aero=0.03, mwir_mol=0.06, note="dry cold air: low water, low MWIR loss"),
    "Nordic haze (5 km vis, rural, midlatitude summer)": dict(
        vis_km=5.0, vis_aero=3.912 / 5.0, vis_mol=0.02,
        mwir_aero=0.12, mwir_mol=0.10, note="fine rural aerosol: MWIR sees through most of it"),
    "Sahel dust (5 km vis, desert aerosol, tropical)": dict(
        vis_km=5.0, vis_aero=3.912 / 5.0, vis_mol=0.02,
        mwir_aero=0.35, mwir_mol=0.16, note="coarse dust: extinguishes MWIR nearly as the visible"),
}


def slant_transmission(atm, band, look_deg=0.0, h=H_AGL, n=200):
    """Beer-Lambert along the slant path from the ground to h at a look angle
    from nadir: tau = exp(-int (s_a e^{-z/Ha} + s_m e^{-z/Hm}) ds), ds = dz/cos."""
    a = atm[band + "_aero"]
    m = atm[band + "_mol"]
    cs = math.cos(math.radians(look_deg))
    dz = h / n
    od = 0.0
    for i in range(n):
        z = (i + 0.5) * dz / 1000
        od += (a * math.exp(-z / AEROSOL_SCALE_KM) + m * math.exp(-z / H2O_SCALE_KM)) * dz / 1000 / cs
    return math.exp(-od)


def path_transmission_range(atm, band, R_km, z0_km=0.0):
    """Transmission over a horizontal-ish path of length R at altitude z0 —
    used for the Johnson-criteria ranges at the design altitude, where the
    slant path to a target at range R from H_AGL is a slant of stated length."""
    a = atm[band + "_aero"]
    m = atm[band + "_mol"]
    return math.exp(-(a * math.exp(-z0_km / AEROSOL_SCALE_KM)
                      + m * math.exp(-z0_km / H2O_SCALE_KM)) * R_km)


def slant_transmission_to_range(atm, band, R, h=H_AGL, n=200):
    """Transmission along a slant of length R from the aircraft at h to the
    ground (R >= h); the look angle is what geometry gives."""
    if R < h:
        R = h
    cs = h / R
    return slant_transmission(atm, band, math.degrees(math.acos(cs)), h, n)


# ─────────────────────────────────────────────────────── 5. the GIQE, both
def giqe4(gsd_m, rer, snr, H=1.0, G=1.0):
    """GIQE 4 (Leachtenauer et al. 1997). GSD in inches inside."""
    gsd_in = gsd_m / IN_M
    if rer >= 0.9:
        a, b = 3.32, 1.559
    else:
        a, b = 3.16, 2.817
    return 10.251 - a * math.log10(gsd_in) + b * math.log10(rer) - 0.656 * H - 0.344 * G / snr


def giqe5(gsd_m, rer, snr):
    """GIQE 5 (Harrington et al. 2015). GSD in inches inside."""
    gsd_in = gsd_m / IN_M
    lr = math.log10(rer)
    return (9.57 - 3.32 * math.log10(gsd_in)
            + 3.32 * (1 - math.exp(-1.9 / snr)) * lr
            - 2.0 * lr ** 4 - 1.8 / snr)


GIQE5_VALID = dict(gsd_in=(3.0, 80.0), rer=(0.2, 0.9), snr=(2.0, 1e9))
GIQE4_VALID = dict(gsd_in=(3.0, 80.0), rer=(0.2, 1.0), snr=(2.0, 1e9))


def giqe_validity(gsd_m, rer, snr, which=GIQE5_VALID):
    flags = []
    g = gsd_m / IN_M
    if not which["gsd_in"][0] <= g <= which["gsd_in"][1]:
        flags.append("GSD")
    if not which["rer"][0] <= rer <= which["rer"][1]:
        flags.append("RER")
    if not which["snr"][0] <= snr <= which["snr"][1]:
        flags.append("SNR")
    return flags


# ──────────────────────────────────────── 6. the imaging chain, end to end
def jitter_budget(f, pitch, body_rate_dps=BODY_RATE_RMS_ASSUMED, t_int=1e-3,
                  floor_urad=GIMBAL_JITTER_FLOOR_URAD):
    """LOS jitter in pixels over one exposure: the airframe's residual rate
    through a first-order rate-loop sensitivity |S| = (f/fc)/sqrt(1+(f/fc)^2)
    at the body-rate bandwidth gives a residual LOS rate; over t_int that is a
    linear smear; the turret's own floor is an rms Gaussian blur. Returns
    (ifov urad, residual rate mrad/s, rate smear px, floor jitter px)."""
    ifov = pitch / f
    r = BODY_RATE_BW_HZ / GIMBAL_LOOP_BW_HZ
    S = r / math.sqrt(1 + r * r)
    resid = math.radians(body_rate_dps) * S           # rad/s rms
    smear_px = resid * t_int / ifov
    floor_px = floor_urad * 1e-6 / ifov
    return ifov * 1e6, resid * 1e3, smear_px, floor_px


def eo_chain(f, look_deg=0.0, atm_key="Nordic clear (23 km vis, subarctic winter)",
             sun_elev=EO_SUN_ELEV_NORDIC, body_rate=BODY_RATE_RMS_ASSUMED,
             jitter_floor=GIMBAL_JITTER_FLOOR_URAD, pitch=EO_PITCH, nx=EO_NX,
             fnum=None, h=H_AGL):
    """The EO channel at focal length f: returns a dict with GSD, Q, exposure,
    SNR, smear, jitter, RER, NIIRS by both GIQEs and their validity flags."""
    atm = ATMOSPHERES[atm_key]
    fnum = eo_fnum(f) if fnum is None else fnum
    gx, gy, gm, R = gsd_oblique(f, pitch, look_deg, h)
    tau = slant_transmission(atm, "vis", look_deg, h)
    t, N_bg, N_tg, snr, smear_v = eo_exposure(f, sun_elev, atm["vis_aero"], tau,
                                              pitch=pitch, fnum=fnum, h=h)
    q = q_ratio(EO_LAMBDA, fnum, pitch)
    ifov, resid, smear_j, floor_px = jitter_budget(f, pitch, body_rate, t, jitter_floor)
    smear = math.sqrt(smear_v ** 2 + smear_j ** 2)
    rer, H = rer_and_overshoot(q, EO_WFE_WAVES, smear, floor_px)
    n5 = giqe5(gm, rer, snr)
    n4 = giqe4(gm, rer, snr, H)
    return dict(f=f, look=look_deg, gsd_x=gx, gsd_y=gy, gsd=gm, R=R, fnum=fnum, q=q,
                tau=tau, t_int=t, N_bg=N_bg, N_tg=N_tg, snr=snr, smear_v=smear_v,
                smear_j=smear_j, smear=smear, jitter_px=floor_px, ifov=ifov,
                rer=rer, H=H, niirs5=n5, niirs4=n4,
                flags5=giqe_validity(gm, rer, snr), flags4=giqe_validity(gm, rer, snr, GIQE4_VALID),
                swath=nx * gx)


def mwir_chain(f, look_deg=0.0, atm_key="Nordic clear (23 km vis, subarctic winter)",
               dT=MWIR_DT_GIQE, body_rate=BODY_RATE_RMS_ASSUMED,
               jitter_floor=GIMBAL_JITTER_FLOOR_URAD, h=H_AGL):
    atm = ATMOSPHERES[atm_key]
    gx, gy, gm, R = gsd_oblique(f, MWIR_PITCH, look_deg, h)
    tau = slant_transmission(atm, "mwir", look_deg, h)
    netd, N, t = mwir_netd()
    snr = dT * tau / netd
    q = q_ratio(MWIR_LAMBDA, MWIR_FNUM, MWIR_PITCH)
    smear_v = V_GROUND * t / gsd_nadir(f, MWIR_PITCH, h)
    ifov, resid, smear_j, floor_px = jitter_budget(f, MWIR_PITCH, body_rate, t, jitter_floor)
    smear = math.sqrt(smear_v ** 2 + smear_j ** 2)
    rer, H = rer_and_overshoot(q, MWIR_WFE_WAVES, smear, floor_px)
    n5 = giqe5(gm, rer, snr)
    n4 = giqe4(gm, rer, snr, H)
    return dict(f=f, look=look_deg, gsd_x=gx, gsd_y=gy, gsd=gm, R=R, fnum=MWIR_FNUM, q=q,
                tau=tau, t_int=t, netd=netd, N_bg=N, snr=snr, smear_v=smear_v,
                smear_j=smear_j, smear=smear, jitter_px=floor_px, ifov=ifov,
                rer=rer, H=H, niirs5=n5, niirs4=n4,
                flags5=giqe_validity(gm, rer, snr), flags4=giqe_validity(gm, rer, snr, GIQE4_VALID),
                swath=MWIR_NX * gx)


def focal_for_niirs(target, chain, f_lo, f_hi, n_scan=24, **kw):
    """The SHORTEST focal length in [f_lo, f_hi] that reaches a NIIRS (GIQE 5)
    target: a log-spaced scan finds the first crossing (NIIRS is not monotone
    in f once jitter in pixels grows with f), then bisection inside it. None
    if no focal length in the range reaches it."""
    fs = [f_lo * (f_hi / f_lo) ** (i / n_scan) for i in range(n_scan + 1)]
    vals = [chain(f, **kw)["niirs5"] for f in fs]
    if vals[0] >= target:
        return f_lo
    idx = next((i for i in range(1, len(fs)) if vals[i] >= target), None)
    if idx is None:
        return None
    lo, hi = fs[idx - 1], fs[idx]
    for _ in range(30):
        mid = math.sqrt(lo * hi)
        if chain(mid, **kw)["niirs5"] < target:
            lo = mid
        else:
            hi = mid
    return hi


# ═══════════════════════════════════════════════════════════════ reports
def geometry_report():
    print("=" * 78)
    print("FISCHER 26E — LAYER 3: SENSOR GEOMETRY, THE TURRET, AND WHAT IT CAN SEE (`isr`)")
    print("=" * 78)
    print()
    print("1. THE TWO CHANNELS, DEFINED (class figures, ASSUMED until a unit is on the bench)")
    print(f"  EO   {EO_NX}x{EO_NY} at {EO_PITCH*1e6:.1f} um ({EO_W*1000:.2f} mm wide), zoom "
          f"{EO_F_WIDE*1000:.1f}-{EO_F_NARROW*1000:.0f} mm ({F7E_ZOOM_RATIO:.0f}x), f/{EO_FNUM_MIN:.1f} to "
          f"f/{eo_fnum(EO_F_NARROW):.1f}, Q {q_ratio(EO_LAMBDA, EO_FNUM_MIN, EO_PITCH):.2f}-"
          f"{q_ratio(EO_LAMBDA, eo_fnum(EO_F_NARROW), EO_PITCH):.2f}")
    print(f"  MWIR {MWIR_NX}x{MWIR_NY} at {MWIR_PITCH*1e6:.0f} um ({MWIR_W*1000:.2f} mm wide), f/{MWIR_FNUM:.0f} cold "
          f"shield, Q {q_ratio(MWIR_LAMBDA, MWIR_FNUM, MWIR_PITCH):.2f}; lens EITHER {F7E_MWIR_F*1000:.0f} mm fixed "
          f"OR {MWIR_F_ZOOM_WIDE*1000:.0f}-{MWIR_F_ZOOM_NARROW*1000:.0f} mm zoom")
    print(f"  design point {H_AGL:,.0f} m AGL, ground speed {V_GROUND:.2f} m/s (pd.V_CRUISE_DESIGN, no wind)")
    print()
    print("  GSD AT NADIR, m/px, and the F.7E claim each reproduces")
    print(f"  {'channel / focal length':40s}{'GSD m/px':>10s}{'swath m':>9s}{'frame km^2':>11s}  claim")
    rows = [
        ("EO wide end", EO_F_WIDE, EO_PITCH, EO_NX, EO_NY, ""),
        ("EO at the 'wide' claim's focal length", EO_F_WIDE_CLAIM, EO_PITCH, EO_NX, EO_NY,
         f"F.7E {F7E_GSD_WIDE:.2f} m/px 'wide' = EO at {EO_F_WIDE_CLAIM*1000:.1f} mm, NOT the wide end"),
        ("EO at the ID claim's focal length", EO_F_ID, EO_PITCH, EO_NX, EO_NY,
         f"F.7E {F7E_GSD_ID*100:.1f} cm/px 'ID' = EO at {EO_F_ID*1000:.1f} mm (= the MWIR's {F7E_MWIR_F*1000:.0f} mm)"),
        ("EO narrow end", EO_F_NARROW, EO_PITCH, EO_NX, EO_NY, ""),
        ("MWIR zoom wide end", MWIR_F_ZOOM_WIDE, MWIR_PITCH, MWIR_NX, MWIR_NY, ""),
        ("MWIR through the F.7E 85 mm", F7E_MWIR_F, MWIR_PITCH, MWIR_NX, MWIR_NY,
         "R-PD-MWIR: the MWIR through 85 mm, not the ID channel"),
        ("MWIR zoom narrow end", MWIR_F_ZOOM_NARROW, MWIR_PITCH, MWIR_NX, MWIR_NY, ""),
    ]
    for name, f, p, nx, ny, claim in rows:
        cx, cy, A = footprint(f, p, nx, ny)
        print(f"  {name:40s}{gsd_nadir(f, p):10.3f}{cx:9.0f}{A/1e6:11.4f}  {claim}")
    print()
    print("  GSD vs LOOK ANGLE (EO at the ID focal length; MWIR through 85 mm)")
    print(f"  {'look deg':>9s}{'slant m':>9s}{'EO cross':>10s}{'EO along':>10s}{'EO gm':>8s}"
          f"{'MWIR cross':>12s}{'MWIR along':>12s}{'MWIR gm':>9s}")
    for look in (0.0, 15.0, 30.0, 45.0, 60.0):
        ex, ey, eg, R = gsd_oblique(EO_F_ID, EO_PITCH, look)
        mx, my, mg, _ = gsd_oblique(F7E_MWIR_F, MWIR_PITCH, look)
        print(f"  {look:9.0f}{R:9.0f}{ex:10.3f}{ey:10.3f}{eg:8.3f}{mx:12.3f}{my:12.3f}{mg:9.3f}")


def coverage_report():
    print()
    print("=" * 78)
    print("2. SWATH, FOOTPRINT AND COVERAGE RATE at pd.V_CRUISE_DESIGN")
    print("=" * 78)
    print(f"  sidelap {SIDELAP:.0%} (mapping practice); coverage = swath x (1 - sidelap) x V_ground")
    print(f"  {'channel / focal length':40s}{'swath m':>9s}{'eff. m':>8s}{'km^2/h':>8s}")
    for name, f, p, nx in (("EO wide end", EO_F_WIDE, EO_PITCH, EO_NX),
                           ("EO at the 'wide' claim (53 cm/px)", EO_F_WIDE_CLAIM, EO_PITCH, EO_NX),
                           ("EO at the ID focal length", EO_F_ID, EO_PITCH, EO_NX),
                           ("MWIR zoom wide end", MWIR_F_ZOOM_WIDE, MWIR_PITCH, MWIR_NX),
                           ("MWIR through 85 mm", F7E_MWIR_F, MWIR_PITCH, MWIR_NX),
                           ("MWIR zoom narrow end", MWIR_F_ZOOM_NARROW, MWIR_PITCH, MWIR_NX)):
        sw, eff, cov = swath_and_coverage(f, p, nx)
        print(f"  {name:40s}{sw:9.0f}{eff:8.0f}{cov:8.1f}")
    sw, _, _ = swath_and_coverage(EO_F_WIDE_CLAIM, EO_PITCH, EO_NX)
    cov_l1 = sw * V_CRUISE_L1 * 3.6 / 1000
    cov_here = sw * V_GROUND * 3.6 / 1000
    print(f"  the F.7E's {F7E_COVERAGE_KM2_H:.0f} km^2/h: the {F7E_GSD_WIDE:.2f} m/px swath ({sw:.0f} m) x the "
          f"encyclopedia's {V_CRUISE_L1:.1f} m/s x NO sidelap = {cov_l1:.1f} km^2/h ({cov_l1/F7E_COVERAGE_KM2_H:.3f}x)")
    print(f"     at the DERIVED cruise {V_GROUND:.2f} m/s the same definition gives {cov_here:.1f} km^2/h; "
          f"with {SIDELAP:.0%} sidelap {cov_here*(1-SIDELAP):.1f} km^2/h")
    print()
    print("  FOOTPRINT RATIOS — which pairing reproduces the F.7E's "
          f"{F7E_FOOTPRINT_RATIO:.0f}x and {F7E_ZOOM_RATIO:.0f}x")
    cands = footprint_ratio_candidates()
    for name, val in cands:
        tag = ""
        if abs(val / F7E_FOOTPRINT_RATIO - 1) < 0.05:
            tag = f"  <- reproduces {F7E_FOOTPRINT_RATIO:.0f}x"
        if abs(val / F7E_ZOOM_RATIO - 1) < 0.05:
            tag = f"  <- reproduces {F7E_ZOOM_RATIO:.0f}x"
        print(f"    {name:64s}{val:10.1f}{tag}")
    hit711 = [n_ for n_, v in cands if abs(v / F7E_FOOTPRINT_RATIO - 1) < 0.05]
    hit34 = [n_ for n_, v in cands if abs(v / F7E_ZOOM_RATIO - 1) < 0.05]
    print(f"  {F7E_FOOTPRINT_RATIO:.0f}x: {'reproduced by ' + hit711[0] if hit711 else 'NOT reproduced by any pairing of the stated channels (R-ISR-7)'}")
    print(f"  {F7E_ZOOM_RATIO:.0f}x: {'reproduced by ' + hit34[0] if hit34 else 'NOT reproduced (R-ISR-7)'}")


def footprint_ratio_candidates():
    A = lambda f, p, nx, ny: footprint(f, p, nx, ny)[2]
    eo_w, eo_wc, eo_id, eo_n = (A(EO_F_WIDE, EO_PITCH, EO_NX, EO_NY), A(EO_F_WIDE_CLAIM, EO_PITCH, EO_NX, EO_NY),
                                A(EO_F_ID, EO_PITCH, EO_NX, EO_NY), A(EO_F_NARROW, EO_PITCH, EO_NX, EO_NY))
    m_w, m_85, m_n = (A(MWIR_F_ZOOM_WIDE, MWIR_PITCH, MWIR_NX, MWIR_NY),
                      A(F7E_MWIR_F, MWIR_PITCH, MWIR_NX, MWIR_NY),
                      A(MWIR_F_ZOOM_NARROW, MWIR_PITCH, MWIR_NX, MWIR_NY))
    return [
        ("EO optical zoom ratio, linear (narrow / wide end)", EO_F_NARROW / EO_F_WIDE),
        ("EO wide-end frame area / EO narrow-end frame area", eo_w / eo_n),
        ("EO wide-end frame area / EO ID-focal-length frame area", eo_w / eo_id),
        ("EO 'wide claim' (53 cm) frame area / EO ID frame area", eo_wc / eo_id),
        ("EO 'wide claim' frame area / EO narrow-end frame area", eo_wc / eo_n),
        ("EO wide-end frame area / MWIR 85 mm frame area", eo_w / m_85),
        ("EO wide-end frame area / MWIR zoom narrow-end frame area", eo_w / m_n),
        ("EO 'wide claim' frame area / MWIR zoom narrow-end frame area", eo_wc / m_n),
        ("MWIR zoom wide / narrow frame area", m_w / m_n),
        ("MWIR zoom linear ratio", MWIR_F_ZOOM_NARROW / MWIR_F_ZOOM_WIDE),
        ("EO ID GSD / EO narrow-end GSD, linear", EO_F_NARROW / EO_F_ID),
        ("F.7E wide GSD / F.7E ID GSD, linear", F7E_GSD_WIDE / F7E_GSD_ID),
    ]


# ───────────────────────────────────────────────── 7. the imaging modes
NORDIC_CLEAR = "Nordic clear (23 km vis, subarctic winter)"
NORDIC_HAZE = "Nordic haze (5 km vis, rural, midlatitude summer)"
SAHEL_DUST = "Sahel dust (5 km vis, desert aerosol, tropical)"
# `dyn` publishes the airframe's open-loop RMS rates in cruise turbulence
# (fischer26e_dyn Q_RMS_CRUISE / P_RMS_CRUISE, rad/s). They are IMPORTED,
# guarded: if `dyn` is absent or mid-edit, its v1 figures are the fallback and
# the report says which ran. The placeholder above and dyn's rates are both run.
DYN_Q_RMS_DPS_V1, DYN_P_RMS_DPS_V1 = 1.65, 2.99   # deg/s — CITED v1 `dyn`, fallback only
_q, _HAVE_DYN_Q = _sib_attr(dyn, "Q_RMS_CRUISE", None)
_p, _HAVE_DYN_P = _sib_attr(dyn, "P_RMS_CRUISE", None)
HAVE_DYN = _HAVE_DYN_Q and _HAVE_DYN_P
DYN_Q_RMS_DPS_CITED = math.degrees(_q) if HAVE_DYN else DYN_Q_RMS_DPS_V1
DYN_P_RMS_DPS_CITED = math.degrees(_p) if HAVE_DYN else DYN_P_RMS_DPS_V1
DYN_SOURCE = "fischer26e_dyn, imported" if HAVE_DYN else "v1 `dyn`, CITED fallback (sibling not loadable)"

EO_MODES = (("EO wide end", EO_F_WIDE), ("EO 'wide' claim (53 cm/px)", EO_F_WIDE_CLAIM),
            ("EO ID claim (85 mm)", EO_F_ID), ("EO narrow end", EO_F_NARROW))
MWIR_MODES = (("MWIR zoom wide end", MWIR_F_ZOOM_WIDE), ("MWIR 85 mm (F.7E)", F7E_MWIR_F),
              ("MWIR zoom 200 mm", 0.200), ("MWIR zoom narrow end", MWIR_F_ZOOM_NARROW))

# the chains at the design point, computed once at import so the page and the
# exports read the same numbers
EO_ID_NORDIC = eo_chain(EO_F_ID, atm_key=NORDIC_CLEAR, sun_elev=EO_SUN_ELEV_NORDIC)
EO_ID_SAHEL = eo_chain(EO_F_ID, atm_key=SAHEL_DUST, sun_elev=EO_SUN_ELEV_SAHEL)
EO_WIDE_NORDIC = eo_chain(EO_F_WIDE_CLAIM, atm_key=NORDIC_CLEAR, sun_elev=EO_SUN_ELEV_NORDIC)
MWIR_85_NORDIC = mwir_chain(F7E_MWIR_F, atm_key=NORDIC_CLEAR)
MWIR_85_SAHEL = mwir_chain(F7E_MWIR_F, atm_key=SAHEL_DUST)
MWIR_300_NORDIC = mwir_chain(MWIR_F_ZOOM_NARROW, atm_key=NORDIC_CLEAR)
MWIR_300_SAHEL = mwir_chain(MWIR_F_ZOOM_NARROW, atm_key=SAHEL_DUST)
GSD_EO_ID = EO_ID_NORDIC["gsd"]
GSD_MWIR_85 = MWIR_85_NORDIC["gsd"]
GSD_MWIR_300 = MWIR_300_NORDIC["gsd"]
NIIRS_EO_ID_NORDIC = EO_ID_NORDIC["niirs5"]
NIIRS_EO_ID_SAHEL = EO_ID_SAHEL["niirs5"]
NIIRS_MWIR_85_NORDIC = MWIR_85_NORDIC["niirs5"]
NIIRS_MWIR_300_NORDIC = MWIR_300_NORDIC["niirs5"]
MWIR_NETD_K = mwir_netd()[0]
MWIR_T_INT_S = mwir_netd()[2]

# the MWIR focal length for each NIIRS level at night, Nordic clear
MWIR_F_FOR_NIIRS = {n_: focal_for_niirs(n_, mwir_chain, MWIR_F_ZOOM_WIDE, MWIR_F_ZOOM_NARROW,
                                        atm_key=NORDIC_CLEAR) for n_ in (4.0, 5.0, 6.0, 7.0)}
EO_F_FOR_NIIRS = {n_: focal_for_niirs(n_, eo_chain, EO_F_WIDE, EO_F_NARROW,
                                      atm_key=NORDIC_CLEAR, sun_elev=EO_SUN_ELEV_NORDIC)
                  for n_ in (4.0, 5.0, 6.0, 7.0)}


def niirs_report():
    print()
    print("=" * 78)
    print("3. NIIRS BY THE GIQE — GIQE 5 (Harrington 2015) primary, GIQE 4 (Leachtenauer 1997) check")
    print("=" * 78)
    print(f"  chain: diffraction x WFE ({EO_WFE_WAVES:.2f}/{MWIR_WFE_WAVES:.2f} waves) x detector x smear x jitter -> ER -> RER, H;")
    print(f"  SNR from the photon budget on GIQE 4's {EO_RHO_BACKGROUND:.0%}/{EO_RHO_TARGET:.0%} reflectance pair (EO) and a "
          f"{MWIR_DT_GIQE:.0f} K target (MWIR, ASSUMED);")
    print(f"  LOS jitter {GIMBAL_JITTER_FLOOR_URAD:.0f} urad rms (turret floor, ASSUMED) + airframe "
          f"{BODY_RATE_RMS_ASSUMED:.1f} deg/s rms through a {GIMBAL_LOOP_BW_HZ:.0f} Hz loop (ASSUMED placeholder);")
    print(f"  MWIR: NETD {MWIR_NETD_K*1000:.1f} mK at {MWIR_T_INT_S*1000:.1f} ms, f/{MWIR_FNUM:.0f}, from Planck (no vendor figure).")
    print(f"  Validity flags: GIQE 5 fitted for GSD {GIQE5_VALID['gsd_in'][0]:.0f}-{GIQE5_VALID['gsd_in'][1]:.0f} in, "
          f"RER {GIQE5_VALID['rer'][0]:.1f}-{GIQE5_VALID['rer'][1]:.1f}, SNR >= {GIQE5_VALID['snr'][0]:.0f}; a flag means EXTRAPOLATION.")
    print(f"  The IR NIIRS scale has no public GIQE: the MWIR rows apply the visible GIQE to the MWIR chain.")
    hdr = (f"  {'mode':30s}{'f mm':>6s}{'GSD m':>7s}{'Q':>5s}{'t ms':>6s}{'SNR':>6s}{'smear':>6s}"
           f"{'jit px':>7s}{'RER':>6s}{'N5':>5s}{'N4':>5s}  flags")
    for label, atm_key, sun in ((f"DAY, EO, Nordic clear, sun {EO_SUN_ELEV_NORDIC:.0f} deg", NORDIC_CLEAR, EO_SUN_ELEV_NORDIC),
                                (f"DAY, EO, Nordic haze, sun {EO_SUN_ELEV_NORDIC:.0f} deg", NORDIC_HAZE, EO_SUN_ELEV_NORDIC),
                                (f"DAY, EO, Sahel dust, sun {EO_SUN_ELEV_SAHEL:.0f} deg", SAHEL_DUST, EO_SUN_ELEV_SAHEL)):
        print(f"\n  {label}")
        print(hdr)
        for name, f in EO_MODES:
            c = eo_chain(f, atm_key=atm_key, sun_elev=sun)
            print(f"  {name:30s}{f*1000:6.1f}{c['gsd']:7.3f}{c['q']:5.2f}{c['t_int']*1000:6.2f}{c['snr']:6.1f}"
                  f"{c['smear']:6.2f}{c['jitter_px']:7.2f}{c['rer']:6.3f}{c['niirs5']:5.1f}{c['niirs4']:5.1f}  "
                  f"{','.join(c['flags5']) or '-'}")
    for label, atm_key in (("NIGHT, MWIR, Nordic clear", NORDIC_CLEAR), ("NIGHT, MWIR, Nordic haze", NORDIC_HAZE),
                           ("NIGHT, MWIR, Sahel dust", SAHEL_DUST)):
        print(f"\n  {label} ({MWIR_DT_GIQE:.0f} K target on {MWIR_T_BACKGROUND:.0f} K ground)")
        print(hdr)
        for name, f in MWIR_MODES:
            c = mwir_chain(f, atm_key=atm_key)
            print(f"  {name:30s}{f*1000:6.1f}{c['gsd']:7.3f}{c['q']:5.2f}{c['t_int']*1000:6.2f}{c['snr']:6.1f}"
                  f"{c['smear']:6.2f}{c['jitter_px']:7.2f}{c['rer']:6.3f}{c['niirs5']:5.1f}{c['niirs4']:5.1f}  "
                  f"{','.join(c['flags5']) or '-'}")
    print()
    print("  THE F.7E's NIIRS 4 / 5 / 7 (wide / classify / ID) AGAINST THIS CHAIN (GIQE 5, Nordic clear)")
    print(f"    wide     EO at {EO_F_WIDE_CLAIM*1000:.1f} mm: {EO_WIDE_NORDIC['niirs5']:.1f}   (claim {F7E_NIIRS_WIDE:.0f})   "
          f"MWIR at {MWIR_F_ZOOM_WIDE*1000:.0f} mm: {mwir_chain(MWIR_F_ZOOM_WIDE)['niirs5']:.1f}")
    print(f"    classify MWIR at {F7E_MWIR_F*1000:.0f} mm: {NIIRS_MWIR_85_NORDIC:.1f}   (claim {F7E_NIIRS_CLASSIFY:.0f})")
    print(f"    ID       EO at {EO_F_ID*1000:.1f} mm: {NIIRS_EO_ID_NORDIC:.1f} Nordic / {NIIRS_EO_ID_SAHEL:.1f} Sahel   (claim {F7E_NIIRS_ID:.0f})"
          f"  — GSD alone would give {giqe5(GSD_EO_ID, 0.9, 200.0):.1f}; jitter and smear take the rest")
    print()
    print("  FOCAL LENGTH FOR A NIIRS LEVEL (GIQE 5, Nordic clear; bisection on f)")
    print(f"  {'NIIRS':>7s}{'EO day, mm':>12s}{'MWIR night, mm':>16s}   lens class")
    for n_ in (4.0, 5.0, 6.0, 7.0):
        fe, fm = EO_F_FOR_NIIRS[n_], MWIR_F_FOR_NIIRS[n_]
        cls = ("-" if fm is None else
               f"fixed {F7E_MWIR_F*1000:.0f} mm suffices" if fm <= F7E_MWIR_F else
               f"needs the {MWIR_F_ZOOM_WIDE*1000:.0f}-{MWIR_F_ZOOM_NARROW*1000:.0f} mm zoom class")
        print(f"  {n_:7.0f}{'   NOT REACHED' if fe is None else format(fe*1000, '12.1f')}"
              f"{'   NOT REACHABLE' if fm is None else format(fm*1000, '16.1f')}   {cls}")
    if MWIR_F_FOR_NIIRS[7.0] is None:
        print(f"  R-PD-MWIR: NIIRS 7 at night is NOT reachable at {H_AGL:,.0f} m AGL on a {MWIR_NX}x{MWIR_NY}/"
              f"{MWIR_PITCH*1e6:.0f} um core through {MWIR_F_ZOOM_NARROW*1000:.0f} mm "
              f"(gives {NIIRS_MWIR_300_NORDIC:.1f}); the F.7E's night 'ID' is an EO daytime figure.")
    else:
        print(f"  R-PD-MWIR: NIIRS 7 at night needs {MWIR_F_FOR_NIIRS[7.0]*1000:.0f} mm; the 85 mm gives "
              f"{NIIRS_MWIR_85_NORDIC:.1f}.")
    print()
    print("  JITTER BAND — the turret's stabilisation floor sets the EO ID rating")
    print(f"  {'floor urad':>11s}{'EO ID N5':>10s}{'EO ID RER':>11s}{'MWIR 300 N5':>13s}{'MWIR 85 N5':>12s}")
    for j in (GIMBAL_JITTER_BAND[0], GIMBAL_JITTER_FLOOR_URAD, GIMBAL_JITTER_BAND[1]):
        e = eo_chain(EO_F_ID, jitter_floor=j)
        m3 = mwir_chain(MWIR_F_ZOOM_NARROW, jitter_floor=j)
        m8 = mwir_chain(F7E_MWIR_F, jitter_floor=j)
        print(f"  {j:11.0f}{e['niirs5']:10.1f}{e['rer']:11.3f}{m3['niirs5']:13.1f}{m8['niirs5']:12.1f}")
    print(f"  R-ISR-1: LOS jitter <= {GIMBAL_JITTER_BAND[0]:.0f} urad rms measured on a rate table with the airframe")
    print(f"  spectrum injected; at {GIMBAL_JITTER_BAND[1]:.0f} urad the EO ID channel is "
          f"{eo_chain(EO_F_ID, jitter_floor=GIMBAL_JITTER_BAND[1])['niirs5']:.1f} NIIRS.")


# ───────────────────────────────────────────── 8. range vs target size
# Johnson criteria, N50 cycles across the critical dimension (Holst's
# tabulation of Johnson 1958): detection 1.0, recognition 4.0, identification
# 6.4. The critical dimension is the geometric mean of height and width.
JOHNSON_N50 = (("detect", 1.0), ("recognise", 4.0), ("identify", 6.4))
TARGETS = (("person, standing", math.sqrt(1.8 * 0.5), 4.0, 0.15),
           ("car / pickup", math.sqrt(1.5 * 4.4), 5.0, 0.15),
           ("truck / technical", math.sqrt(2.5 * 6.0), 6.0, 0.15))
#         (name, critical dimension m, night dT K (ASSUMED), day reflectance contrast (ASSUMED))
SNR_THRESHOLD_RANGE = 2.5   # threshold SNR at the target frequency — ASSUMED (Holst: 2-3)


def range_limit(chain_fn, f, w_crit, n50, snr_fn, atm_key, band, pitch):
    """The longest slant range at which (a) the target's critical dimension
    spans >= 2 n50 pixels (Nyquist) and (b) the apparent SNR at the bar
    frequency, through the system MTF and the slant transmission to that
    range, clears the threshold. Bisection on R from H_AGL out."""
    c = chain_fn(f, atm_key=atm_key)

    def ok(R):
        n_px = w_crit * f / (pitch * R)
        xi = n50 / n_px                          # cycles per pixel
        if xi > 0.5:
            return False
        tau = slant_transmission_to_range(ATMOSPHERES[atm_key], band, R)
        mtf = mtf_system(xi, c["q"], EO_WFE_WAVES if band == "vis" else MWIR_WFE_WAVES,
                         c["smear"], c["jitter_px"])
        return snr_fn(tau, c) * mtf >= SNR_THRESHOLD_RANGE
    if not ok(H_AGL):
        return 0.0
    lo, hi = H_AGL, 60000.0
    if ok(hi):
        return hi
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def atmosphere_report():
    print()
    print("=" * 78)
    print("4. THE ATMOSPHERE OVER THE SLANT PATH, AND DETECTION RANGE vs TARGET SIZE")
    print("=" * 78)
    print(f"  Beer-Lambert on LOWTRAN-7-class band coefficients (1/km at the surface; aerosol scale "
          f"height {AEROSOL_SCALE_KM:.1f} km, water {H2O_SCALE_KM:.1f} km):")
    print(f"  {'condition':52s}{'vis aero':>9s}{'vis mol':>8s}{'MWIR aero':>10s}{'MWIR mol':>9s}")
    for k, a in ATMOSPHERES.items():
        print(f"  {k:52s}{a['vis_aero']:9.3f}{a['vis_mol']:8.3f}{a['mwir_aero']:10.3f}{a['mwir_mol']:9.3f}   {a['note']}")
    print()
    print(f"  TRANSMISSION from {H_AGL:,.0f} m AGL to the ground")
    print(f"  {'condition':52s}{'vis nadir':>10s}{'vis 45':>8s}{'vis 60':>8s}{'MWIR nadir':>11s}{'MWIR 45':>9s}{'MWIR 60':>9s}")
    for k, a in ATMOSPHERES.items():
        print(f"  {k:52s}{slant_transmission(a, 'vis'):10.3f}{slant_transmission(a, 'vis', 45):8.3f}"
              f"{slant_transmission(a, 'vis', 60):8.3f}{slant_transmission(a, 'mwir'):11.3f}"
              f"{slant_transmission(a, 'mwir', 45):9.3f}{slant_transmission(a, 'mwir', 60):9.3f}")
    print()
    print(f"  RANGE BY THE JOHNSON CRITERIA (N50 detect {JOHNSON_N50[0][1]:.1f} / recognise {JOHNSON_N50[1][1]:.1f} / "
          f"identify {JOHNSON_N50[2][1]:.1f} cycles, threshold SNR {SNR_THRESHOLD_RANGE:.1f}),")
    print(f"  slant range in km, the SMALLER of the Nyquist limit and the contrast limit; 0 = not at "
          f"{H_AGL/1000:.1f} km. Older method than the NVESD TTP and labelled so.")
    for label, chain_fn, f, band, pitch, snr_fn in (
            (f"EO day at {EO_F_ID*1000:.0f} mm, sun {EO_SUN_ELEV_NORDIC:.0f} deg", eo_chain, EO_F_ID, "vis", EO_PITCH, None),
            (f"EO day at {EO_F_NARROW*1000:.0f} mm", eo_chain, EO_F_NARROW, "vis", EO_PITCH, None),
            (f"MWIR night at {F7E_MWIR_F*1000:.0f} mm", mwir_chain, F7E_MWIR_F, "mwir", MWIR_PITCH, None),
            (f"MWIR night at {MWIR_F_ZOOM_NARROW*1000:.0f} mm", mwir_chain, MWIR_F_ZOOM_NARROW, "mwir", MWIR_PITCH, None)):
        print(f"\n  {label}")
        print(f"  {'target':22s}{'condition':52s}{'detect':>8s}{'recog':>8s}{'ident':>8s}")
        for tname, w, dT, contrast in TARGETS:
            for k in ATMOSPHERES:
                if band == "vis":
                    # target-background contrast C = dN/N_bg on the day's exposure,
                    # the background scaled by the transmission to that range
                    snr_of = lambda tau, c, con=contrast: (con * c["N_bg"] * tau / c["tau"]
                                                           / math.sqrt(c["N_bg"] * tau / c["tau"] + EO_READ_NOISE_E ** 2))
                else:
                    snr_of = lambda tau, c, d=dT: d * tau / c["netd"]
                rs = [range_limit(chain_fn, f, w, n50, snr_of, k, band, pitch) / 1000 for _, n50 in JOHNSON_N50]
                print(f"  {tname:22s}{k:52s}{rs[0]:8.1f}{rs[1]:8.1f}{rs[2]:8.1f}")


# ───────────────────────────────────────────────── 9. motion and jitter
def motion_report():
    print()
    print("=" * 78)
    print("5. MOTION SMEAR AND LINE-OF-SIGHT JITTER at the ID focal lengths")
    print("=" * 78)
    print(f"  ground speed {V_GROUND:.2f} m/s (no wind); forward smear = V t_int / GSD; the exposure is what the")
    print(f"  auto-exposure needs on the background (cap {EO_T_INT_MAX*1000:.0f} ms EO, {MWIR_T_INT_MAX*1000:.0f} ms MWIR)")
    print(f"  {'channel, condition':44s}{'t ms':>6s}{'GSD m':>7s}{'V smear px':>11s}{'IFOV urad':>10s}{'rate smear':>11s}{'floor px':>9s}")
    for name, c in ((f"EO {EO_F_ID*1000:.0f} mm, Nordic sun {EO_SUN_ELEV_NORDIC:.0f} deg", EO_ID_NORDIC),
                    (f"EO {EO_F_ID*1000:.0f} mm, Sahel sun {EO_SUN_ELEV_SAHEL:.0f} deg", EO_ID_SAHEL),
                    (f"EO {EO_F_NARROW*1000:.0f} mm, Nordic", eo_chain(EO_F_NARROW)),
                    (f"MWIR {F7E_MWIR_F*1000:.0f} mm", MWIR_85_NORDIC),
                    (f"MWIR {MWIR_F_ZOOM_NARROW*1000:.0f} mm", MWIR_300_NORDIC)):
        print(f"  {name:44s}{c['t_int']*1000:6.2f}{c['gsd']:7.3f}{c['smear_v']:11.2f}{c['ifov']:10.1f}"
              f"{c['smear_j']:11.3f}{c['jitter_px']:9.2f}")
    print()
    print("  THE AIRFRAME'S RATES THROUGH THE GIMBAL LOOP")
    r = BODY_RATE_BW_HZ / GIMBAL_LOOP_BW_HZ
    S = r / math.sqrt(1 + r * r)
    print(f"  first-order rate-loop sensitivity at {BODY_RATE_BW_HZ:.1f} Hz with a {GIMBAL_LOOP_BW_HZ:.0f} Hz crossover: "
          f"|S| = {S:.3f} ({20*math.log10(S):.0f} dB)")
    print(f"  `dyn` source: {DYN_SOURCE}")
    print(f"  {'body rate source':44s}{'deg/s rms':>10s}{'residual mrad/s':>16s}{'EO 85 smear px':>15s}{'MWIR 300 px':>12s}")
    rate_px = []
    for name, rate in (("PLACEHOLDER (ASSUMED, this file)", BODY_RATE_RMS_ASSUMED),
                       ("`dyn` q_rms at cruise", DYN_Q_RMS_DPS_CITED),
                       ("`dyn` p_rms at cruise", DYN_P_RMS_DPS_CITED)):
        _, resid, se, _ = jitter_budget(EO_F_ID, EO_PITCH, rate, EO_ID_NORDIC["t_int"])
        _, _, sm, _ = jitter_budget(MWIR_F_ZOOM_NARROW, MWIR_PITCH, rate, MWIR_T_INT_S)
        rate_px.append(max(se, sm))
        print(f"  {name:44s}{rate:10.2f}{resid:16.3f}{se:15.3f}{sm:12.3f}")
    # roll about the LOS at nadir: a 2-axis pan/tilt turret has no roll axis
    # (dyn's finding); the image rotates about its centre by p t_int, and the
    # frame corner moves by that angle times the half-diagonal in pixels.
    p = math.radians(DYN_P_RMS_DPS_CITED)
    for name, t, nx, ny in ((f"EO {EO_F_ID*1000:.0f} mm", EO_ID_NORDIC["t_int"], EO_NX, EO_NY),
                            (f"MWIR {MWIR_F_ZOOM_NARROW*1000:.0f} mm", MWIR_T_INT_S, MWIR_NX, MWIR_NY)):
        half_diag = 0.5 * math.hypot(nx, ny)
        print(f"  roll about the LOS at nadir (no roll axis, `dyn`): {name} corner smear "
              f"{p * t * half_diag:.2f} px at p_rms {DYN_P_RMS_DPS_CITED:.2f} deg/s")
    floor_px = EO_ID_NORDIC['jitter_px']
    if max(rate_px) < floor_px:
        print(f"  Every rate smear above is below the turret's own {GIMBAL_JITTER_FLOOR_URAD:.0f} urad floor "
              f"({floor_px:.2f} px at the EO ID IFOV): the floor, not the airframe, is the")
        print(f"  binding item, and it is a bench measurement (R-ISR-1), not an analysis.")
    else:
        print(f"  The largest rate smear ({max(rate_px):.2f} px) reaches the turret's own {GIMBAL_JITTER_FLOOR_URAD:.0f} urad "
              f"floor ({floor_px:.2f} px): the airframe, not only the floor, binds (R-ISR-1 with `dyn`'s spectrum).")


# ───────────────────────────────────────────────────── 10. geolocation
# Component sigmas, all 1-sigma, all ASSUMED at the class level named:
GEO_GNSS_H = 1.5           # m, horizontal, L1 + SBAS (EGNOS) — class
GEO_GNSS_V = 3.0           # m, vertical, the same
GEO_DEM = 1.0              # m, DEM height error (a 2 m national grid, forest) — class
GEO_GEOID = 0.3            # m, geoid model residual — class
GEO_ATT_PITCH_ROLL = 0.05  # deg, aided-MEMS INS attitude — class (tactical MEMS)
GEO_ATT_HEADING = 0.15     # deg, aided-MEMS heading — class
GEO_ENCODER = 0.02         # deg, gimbal axis encoder + backlash — class
GEO_BORESIGHT = 0.03       # deg, boresight residual after in-flight calibration — class
GEO_TIMING = 2.0e-3        # s, image time-tag error — class
BARO_SETTING_HPA = 1.0     # hPa, QNH setting + drift over a sortie — class
GRUBBS_A, GRUBBS_B = 0.615, 0.562   # CEP = a s_min + b s_max (Grubbs 1964), s_min/s_max >= 0.3


def agl_sigma(mode="gnss"):
    """AGL height error: GNSS height minus DEM, or barometric height minus DEM."""
    if mode == "gnss":
        return math.sqrt(GEO_GNSS_V ** 2 + GEO_DEM ** 2 + GEO_GEOID ** 2)
    dz_hpa = 100.0 / (RHO_CR * G0)            # m per hPa at the design altitude
    return math.sqrt((BARO_SETTING_HPA * dz_hpa) ** 2 + GEO_DEM ** 2)


AGL_SIGMA_GNSS = agl_sigma("gnss")
AGL_SIGMA_BARO = agl_sigma("baro")


def geo_budget(look_deg, gsd_m, agl_mode="gnss", h=H_AGL):
    """Ground-point error, 1-sigma along-look (x) and cross-look (y), from the
    pixel-to-ground geometry over flat terrain at look angle theta:
      elevation error e -> along  H e / cos^2
      azimuth error   a -> cross  H tan(theta) a
      AGL error       dH -> along tan(theta) dH
      GNSS horizontal -> both;  timing V dt -> along;  pixel GSD/sqrt(12) -> both."""
    th = math.radians(look_deg)
    e = math.radians(math.sqrt(GEO_ATT_PITCH_ROLL ** 2 + GEO_ENCODER ** 2 + GEO_BORESIGHT ** 2))
    a = math.radians(math.sqrt(GEO_ATT_HEADING ** 2 + GEO_ENCODER ** 2 + GEO_BORESIGHT ** 2))
    dH = AGL_SIGMA_GNSS if agl_mode == "gnss" else AGL_SIGMA_BARO
    parts_x = {"attitude/boresight (elev)": h * e / math.cos(th) ** 2,
               "AGL height": math.tan(th) * dH,
               "GNSS horizontal": GEO_GNSS_H,
               "timing": V_GROUND * GEO_TIMING,
               "pixel": gsd_m / math.sqrt(12)}
    parts_y = {"attitude/boresight (az)": h * math.tan(th) * a + h * e * (1 if th == 0 else 0),
               "GNSS horizontal": GEO_GNSS_H,
               "pixel": gsd_m / math.sqrt(12)}
    # at nadir the elevation-type error acts in every direction: give y the same term
    if th == 0:
        parts_y["attitude/boresight (az)"] = h * e
    sx = math.sqrt(sum(v * v for v in parts_x.values()))
    sy = math.sqrt(sum(v * v for v in parts_y.values()))
    return sx, sy, parts_x, parts_y


def cep_numeric(sx, sy, p=0.5, n=160):
    """Radius containing probability p of a zero-mean bivariate normal with
    independent sigmas sx, sy: bisection on R over a numerically integrated
    pdf on a polar grid."""
    def prob(R):
        acc = 0.0
        dr = R / n
        dth = 2 * math.pi / 64
        for i in range(n):
            r = (i + 0.5) * dr
            for j in range(64):
                th = (j + 0.5) * dth
                x, y = r * math.cos(th), r * math.sin(th)
                acc += math.exp(-0.5 * ((x / sx) ** 2 + (y / sy) ** 2)) * r * dr * dth
        return acc / (2 * math.pi * sx * sy)
    lo, hi = 0.0, 6 * max(sx, sy)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if prob(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def cep_grubbs(sx, sy):
    return GRUBBS_A * min(sx, sy) + GRUBBS_B * max(sx, sy)


CEP_NADIR = None
CEP_45 = None


def _geo_cases():
    out = {}
    for look in (0.0, 45.0):
        gsd = gsd_oblique(EO_F_ID, EO_PITCH, look)[2]
        sx, sy, px, py = geo_budget(look, gsd)
        out[look] = dict(sx=sx, sy=sy, px=px, py=py, cep50=cep_numeric(sx, sy, 0.5),
                         cep90=cep_numeric(sx, sy, 0.9), grubbs=cep_grubbs(sx, sy))
    return out


GEO_CASES = _geo_cases()
CEP50_NADIR = GEO_CASES[0.0]["cep50"]
CEP90_NADIR = GEO_CASES[0.0]["cep90"]
CEP50_45 = GEO_CASES[45.0]["cep50"]
CEP90_45 = GEO_CASES[45.0]["cep90"]


def geolocation_report():
    print()
    print("=" * 78)
    print("6. GEOLOCATION — pixel to ground, CEP50 / CEP90 at nadir and at 45 deg")
    print("=" * 78)
    print(f"  AGL height: GNSS - DEM sigma {AGL_SIGMA_GNSS:.2f} m (GNSS v {GEO_GNSS_V:.1f}, DEM {GEO_DEM:.1f}, geoid {GEO_GEOID:.1f});")
    print(f"              baro - DEM sigma {AGL_SIGMA_BARO:.2f} m ({BARO_SETTING_HPA:.1f} hPa = {100/(RHO_CR*G0):.1f} m at {pd.CRUISE_ALT:,.0f} m)")
    print(f"  the F.7E's '{F7E_AGL_SIGMA:.0f} m AGL': {'MET' if AGL_SIGMA_GNSS <= F7E_AGL_SIGMA else 'FAILED'} on GNSS-DEM, "
          f"{'MET' if AGL_SIGMA_BARO <= F7E_AGL_SIGMA else 'FAILED'} on baro-DEM -> the figure implies GNSS is available (R-ISR-4)")
    print(f"  attitude {GEO_ATT_PITCH_ROLL:.2f} deg pitch/roll, {GEO_ATT_HEADING:.2f} deg heading; encoder {GEO_ENCODER:.2f}; "
          f"boresight {GEO_BORESIGHT:.2f} deg; GNSS h {GEO_GNSS_H:.1f} m; timing {GEO_TIMING*1000:.0f} ms — all class, ASSUMED")
    for look, g in GEO_CASES.items():
        print(f"\n  look {look:.0f} deg from nadir, EO at {EO_F_ID*1000:.0f} mm (GSD {gsd_oblique(EO_F_ID, EO_PITCH, look)[2]:.3f} m)")
        print(f"  {'along-look term':30s}{'m':>7s}     {'cross-look term':30s}{'m':>7s}")
        kx, ky = list(g["px"].items()), list(g["py"].items())
        for i in range(max(len(kx), len(ky))):
            l = f"  {kx[i][0]:30s}{kx[i][1]:7.2f}" if i < len(kx) else " " * 39
            r = f"     {ky[i][0]:30s}{ky[i][1]:7.2f}" if i < len(ky) else ""
            print(l + r)
        print(f"  sigma along {g['sx']:.2f} m, cross {g['sy']:.2f} m -> CEP50 {g['cep50']:.2f} m (Grubbs {g['grubbs']:.2f}), "
              f"CEP90 {g['cep90']:.2f} m")
    print(f"\n  the SDK page's {SDK_CEP_M:.1f} m: CEP50 at nadir here is {CEP50_NADIR:.2f} m ({CEP50_NADIR/SDK_CEP_M:.2f}x — "
          f"{'reproduced within 5%' if abs(CEP50_NADIR/SDK_CEP_M - 1) < 0.05 else ('inside' if CEP50_NADIR < SDK_CEP_M else 'OUTSIDE')} "
          f"the claim, at NADIR only); at 45 deg {CEP50_45:.2f} m ({CEP50_45/SDK_CEP_M:.2f}x, "
          f"{'OUTSIDE' if CEP50_45 > SDK_CEP_M else 'inside'})")
    print(f"  the attitude term dominates: {GEO_ATT_PITCH_ROLL:.2f} deg at {H_AGL:,.0f} m is "
          f"{H_AGL*math.radians(GEO_ATT_PITCH_ROLL):.1f} m; the claim is an INS-grade claim, not a camera claim.")


# ────────────────────────────────── 11. the turret and the masts as drag
# Hoerner anchors, C_D on the FRONTAL area of the protuberance:
CD_SPHERE_SUBCRIT = 0.47     # sphere, Re < ~3e5 — Hoerner ch. III fig. 1
CD_SPHERE_SUPERCRIT = 0.15   # sphere, Re > ~4e5 — the same
CD_HEMISPHERE_WALL = 0.40    # convex hemisphere with its base on a wall, thin
#                              boundary layer — Hoerner ch. III sec. 8 / ch. V
CD_HALF_BODY_FAIRED = 0.10   # faired protuberance, fineness ~3 — Hoerner ch. VI
#                              (canopy/blister fairings), band 0.07-0.15 ASSUMED
RE_SPHERE_CRIT = 3.0e5
FAIRING_L_OVER_H = 3.0       # aft fairing length / exposed height — ASSUMED
CD_STRUT_SECTION_TC = 0.30   # t/c of a faired mast section — ASSUMED
MAST_FAIRING_CHORD = pd.MAST_D / CD_STRUT_SECTION_TC   # 40 mm chord on a 12 mm mast
CD_CYL_2D_SUBCRIT = 1.0      # 2-D cylinder, Re 1e4 — Hoerner ch. III (= pd.CD_MAST)
CYL_FINITE_AR_FACTOR = {5: 0.62, 10: 0.68, 20: 0.74, 40: 0.82, 1e9: 1.0}   # Hoerner ch. III fig. 28


def cd_cap_bare(exposed):
    """C_D on frontal area of a spherical segment of exposed height fraction
    h/D standing proud of a wall, subcritical Re. Anchored at the hemisphere
    (0.40) and the sphere-touching-wall (1.1 x 0.47, wall interference);
    below the hemisphere a (2h/D)^1.5 fall-off. The interpolation is ASSUMED
    and carries +/-30% (R-ISR-2)."""
    if exposed <= 0.5:
        return CD_HEMISPHERE_WALL * (2 * exposed) ** 1.5
    top = 1.1 * CD_SPHERE_SUBCRIT
    return CD_HEMISPHERE_WALL + (top - CD_HEMISPHERE_WALL) * (exposed - 0.5) / 0.5


def turret_re(D, V=V_GROUND):
    return pd.reynolds(RHO_CR, V, D, MU_CR)


def cd_cap_faired(exposed, D, V=V_GROUND):
    """Faired turret: the Hoerner faired-protuberance pressure drag on the
    frontal area plus the fairing's own skin friction, referred to the same
    frontal area. The fairing is AFT only — the nadir and forward-oblique
    window stays clear. Returns (C_D on frontal, fairing wetted m^2, cf)."""
    h = exposed * D
    L = FAIRING_L_OVER_H * h
    Re = pd.reynolds(RHO_CR, V, L, MU_CR)
    cf = pd.cf_mixed(Re, pd.X_TR_BODY)
    swet = 0.5 * math.pi * D * L               # half-cone-ish surface, ASSUMED
    A_front = math.pi * (D / 2) ** 2 * exposed
    return CD_HALF_BODY_FAIRED + cf * swet / A_front, swet, cf


def cd_mast_faired(V=V_GROUND):
    """A faired mast: symmetric strut section t/c = CD_STRUT_SECTION_TC, C_D on
    FRONTAL (thickness) area = 2 cf (c/t) (1 + 2 t/c + 60 (t/c)^4), cf laminar
    at the strut chord Re — Hoerner ch. VI sec. 1 form."""
    c = MAST_FAIRING_CHORD
    Re = pd.reynolds(RHO_CR, V, c, MU_CR)
    cf = pd.cf_laminar(Re)
    tc = CD_STRUT_SECTION_TC
    return 2 * cf * (1 / tc) * (1 + 2 * tc + 60 * tc ** 4), Re, cf


def cd_mast_bare_finite():
    """The bare mast with Hoerner's finite-aspect-ratio correction."""
    ar = pd.MAST_L / pd.MAST_D
    keys = sorted(CYL_FINITE_AR_FACTOR)
    for i in range(len(keys) - 1):
        if keys[i] <= ar <= keys[i + 1]:
            t = (ar - keys[i]) / (keys[i + 1] - keys[i])
            fac = CYL_FINITE_AR_FACTOR[keys[i]] + t * (CYL_FINITE_AR_FACTOR[keys[i + 1]] - CYL_FINITE_AR_FACTOR[keys[i]])
            return CD_CYL_2D_SUBCRIT * fac, ar
    return CD_CYL_2D_SUBCRIT, ar


CD_TURRET_BARE = cd_cap_bare(TURRET_EXPOSED_L1)      # independent of the ball size (subcritical)
# CD_TURRET_FAIRED depends on the ball (fairing Reynolds number): it is taken on
# the N6 ball this file re-derives, below the build-up (section 12).
CD_MAST_FAIRED = cd_mast_faired()[0]
CD_MAST_BARE_FINITE = cd_mast_bare_finite()[0]


def with_pd_globals(fn, **sets):
    """Call fn() with layer 1's module globals temporarily set, and restore
    them whatever happens — the polar and the mission read pd.CD_TURRET,
    pd.GIMBAL_D, pd.CD_MAST and pd.MAST_D at call time."""
    saved = {k: getattr(pd, k) for k in sets}
    try:
        for k, v in sets.items():
            setattr(pd, k, v)
        return fn()
    finally:
        for k, v in saved.items():
            setattr(pd, k, v)


def mission_with(m=None, **sets):
    """(CD0, L/D at cruise, on-station h) from layer 1 with the globals set."""
    m = MTOW if m is None else m

    def run():
        CD0, k, e, parts = pd.drag_polar(V_GROUND, RHO_CR, MU_CR)
        V, P, CL, LD = pd.cruise_point(m, RHO_CR, MU_CR)
        t, Vt, Pt, roc, Ec = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, m=m)
        return dict(CD0=CD0, LD=LD, V=V, P=P, t=t, parts=parts)
    return with_pd_globals(run, **sets)


# ───────────────────────────────── 12. the turret as a mass and a volume
def turret_buildup(lens_mass, lens_L, lens_D, zoom=False):
    """Mass and ball diameter of a turret carrying the cooled core, the EO
    block and the named lens: the ball must hold the optical train across its
    diameter at TURRET_TRAIN_FILL; the shell scales with surface, the
    mechanism with what it stabilises. Returns dict."""
    train = max(lens_L, MWIR_CORE_L) + TURRET_FOLD_CLEARANCE      # folded train
    D_ball = max(TURRET_D_CLASS, train / TURRET_TRAIN_FILL, lens_D / 0.6)
    payload = lens_mass + MWIR_CORE_MASS + EO_BLOCK_MASS
    shell = TURRET_SHELL_KG_PER_M2 * math.pi * D_ball ** 2
    mech = TURRET_MECH_MASS_BASE + TURRET_MECH_MASS_PER_KG * payload
    mech *= (D_ball / TURRET_D_CLASS) ** 1.0        # arms and yokes scale with the ball
    total = payload + shell + mech
    power = (CRYO_STEADY_W + GIMBAL_ELEC_W + GIMBAL_STAB_W * (total / GIMBAL_MASS_CLASS)
             + (MWIR_ZOOM_MOTORS_W if zoom else 0.0))
    return dict(D=D_ball, train=train, payload=payload, shell=shell, mech=mech, mass=total,
                power=power, fits_class_ball=train <= TURRET_TRAIN_FILL * TURRET_D_CLASS)


def lens_class(f_max):
    """An f/4 MWIR lens scaled between the two class anchors (85 mm fixed,
    300 mm zoom): mass with the cube of the aperture (f_max/4), length and
    barrel linearly with f_max. ASSUMED law; a catalogue replaces it."""
    r = f_max / MWIR_F_ZOOM_NARROW
    mass = MWIR_FIXED_LENS_MASS + (MWIR_ZOOM_LENS_MASS - MWIR_FIXED_LENS_MASS) * r ** 3
    L = MWIR_FIXED_LENS_L + (MWIR_ZOOM_LENS_L - MWIR_FIXED_LENS_L) * r
    D = 0.030 + (MWIR_ZOOM_LENS_D - 0.030) * r
    return mass, L, D


MWIR_F_N6 = MWIR_F_FOR_NIIRS[6.0] if MWIR_F_FOR_NIIRS[6.0] else MWIR_F_ZOOM_NARROW
_n6_mass, _n6_L, _n6_D = lens_class(MWIR_F_N6)
TURRET_FIXED85 = turret_buildup(MWIR_FIXED_LENS_MASS, MWIR_FIXED_LENS_L, 0.030)
TURRET_N6 = turret_buildup(_n6_mass, _n6_L, _n6_D, zoom=True)
TURRET_N6.update(lens_mass=_n6_mass, lens_L=_n6_L, lens_D=_n6_D)
MWIR_N6_LENS_D = _n6_D         # m, the adopted N6 lens barrel (sets the window clear aperture; `sig`)
GIMBAL_MASS_N6 = TURRET_N6["mass"]
TURRET_D_N6 = TURRET_N6["D"]
GIMBAL_MASS_DELTA_N6 = GIMBAL_MASS_N6 - GIMBAL_MASS_L1
TURRET_ZOOM = turret_buildup(MWIR_ZOOM_LENS_MASS, MWIR_ZOOM_LENS_L, MWIR_ZOOM_LENS_D, zoom=True)
GIMBAL_MASS_FIXED85 = TURRET_FIXED85["mass"]
GIMBAL_MASS_ZOOM = TURRET_ZOOM["mass"]
TURRET_D_ZOOM = TURRET_ZOOM["D"]
GIMBAL_MASS_DELTA_ZOOM = GIMBAL_MASS_ZOOM - GIMBAL_MASS_L1
GIMBAL_MASS_DELTA_FIXED85 = GIMBAL_MASS_FIXED85 - GIMBAL_MASS_L1
TURRET_D_FIXED85 = TURRET_FIXED85["D"]

# the faired C_D on each ball (the fairing length, hence its Re, scales with the ball)
CD_TURRET_FAIRED = cd_cap_faired(TURRET_EXPOSED_L1, TURRET_D_N6)[0]
CD_TURRET_FAIRED_FIXED85 = cd_cap_faired(TURRET_EXPOSED_L1, TURRET_D_FIXED85)[0]
CD_TURRET_FAIRED_ZOOM = cd_cap_faired(TURRET_EXPOSED_L1, TURRET_D_ZOOM)[0]

# Every case is layer 1's mission with the pack frozen at pd's and the gimbal
# row changed by the mass delta against pd.GIMBAL_MASS (the N6 layer 1 adopted).
MISSION_L1 = mission_with()                                  # pd as published
MISSION_N6_BARE = mission_with(m=MTOW + GIMBAL_MASS_DELTA_N6, CD_TURRET=CD_TURRET_BARE, GIMBAL_D=TURRET_D_N6)
MISSION_N6_FAIRED = mission_with(m=MTOW + GIMBAL_MASS_DELTA_N6, CD_TURRET=CD_TURRET_FAIRED, GIMBAL_D=TURRET_D_N6)
MISSION_N6_ALL_FAIRED = mission_with(m=MTOW + GIMBAL_MASS_DELTA_N6, CD_TURRET=CD_TURRET_FAIRED,
                                     GIMBAL_D=TURRET_D_N6, CD_MAST=CD_MAST_FAIRED)
MISSION_BARE, MISSION_FAIRED = MISSION_N6_BARE, MISSION_N6_FAIRED   # the adopted turret, v1 names kept
MISSION_FIXED85_BARE = mission_with(m=MTOW + GIMBAL_MASS_DELTA_FIXED85, CD_TURRET=CD_TURRET_BARE,
                                    GIMBAL_D=TURRET_D_FIXED85)
MISSION_FIXED85_FAIRED = mission_with(m=MTOW + GIMBAL_MASS_DELTA_FIXED85, CD_TURRET=CD_TURRET_FAIRED_FIXED85,
                                      GIMBAL_D=TURRET_D_FIXED85)
MISSION_ZOOM_BARE = mission_with(m=MTOW + GIMBAL_MASS_DELTA_ZOOM, CD_TURRET=CD_TURRET_BARE, GIMBAL_D=TURRET_D_ZOOM)
MISSION_ZOOM_FAIRED = mission_with(m=MTOW + GIMBAL_MASS_DELTA_ZOOM, CD_TURRET=CD_TURRET_FAIRED_ZOOM,
                                   GIMBAL_D=TURRET_D_ZOOM)
MISSION_MAST_FAIRED = mission_with(CD_MAST=CD_MAST_FAIRED)
MISSION_MAST_BARE_FINITE = mission_with(CD_MAST=CD_MAST_BARE_FINITE)
MISSION_ALL_FAIRED = mission_with(CD_TURRET=CD_TURRET_FAIRED, CD_MAST=CD_MAST_FAIRED)
T_ONSTATION_L1 = MISSION_L1["t"]
T_ONSTATION_N6_BARE = MISSION_N6_BARE["t"]
T_ONSTATION_N6_FAIRED = MISSION_N6_FAIRED["t"]
T_ONSTATION_N6_ALL_FAIRED = MISSION_N6_ALL_FAIRED["t"]
T_ONSTATION_TURRET_BARE = T_ONSTATION_N6_BARE
T_ONSTATION_TURRET_FAIRED = T_ONSTATION_N6_FAIRED
T_ONSTATION_FIXED85_BARE = MISSION_FIXED85_BARE["t"]
T_ONSTATION_FIXED85_FAIRED = MISSION_FIXED85_FAIRED["t"]
T_ONSTATION_ZOOM_BARE = MISSION_ZOOM_BARE["t"]
T_ONSTATION_ZOOM_FAIRED = MISSION_ZOOM_FAIRED["t"]
T_ONSTATION_MAST_FAIRED = MISSION_MAST_FAIRED["t"]
T_ONSTATION_ALL_FAIRED = MISSION_ALL_FAIRED["t"]
MAST_FAIR_GAIN_H = T_ONSTATION_MAST_FAIRED - T_ONSTATION_L1      # the mast lever on THIS aircraft
MAST_CD0_SHARE = MISSION_L1["parts"]["mast gimbals (2)"] / MISSION_L1["CD0"]


# ─────────────────────────────────────── RE-BASELINE 2 CONVERGENCE (numbers)
# This file's owned figures re-derived on the new aircraft against the CITED
# snapshot layer 1 now carries. Tolerances are stated: mass to 1% (a class
# build-up), the ball to 5 mm (a machining/packing step), C_D to 0.001 (the
# identity: the bare cap C_D does not depend on the aircraft), on-station time
# to 0.02 h (about one minute).
def _turret_area(D):
    return math.pi * (D / 2) ** 2 * TURRET_EXPOSED_L1


CONVERGENCE = [
    # (figure, isr, pd snapshot, unit, tolerance, pd symbol)
    ("N6 turret mass", GIMBAL_MASS_N6, pd.GIMBAL_MASS, "kg", 0.01 * pd.GIMBAL_MASS, "pd.GIMBAL_MASS"),
    ("N6 ball diameter", TURRET_D_N6, pd.GIMBAL_D, "m", 0.005, "pd.GIMBAL_D"),
    ("turret C_D, bare (frontal)", CD_TURRET_BARE, pd.CD_TURRET, "-", 0.001, "pd.CD_TURRET"),
    ("turret C_D A / S_ref (in CD0)", CD_TURRET_BARE * _turret_area(TURRET_D_N6) / pd.S_REF,
     MISSION_L1["parts"]["gimbal turret"], "-", 0.001 * _turret_area(pd.GIMBAL_D) / pd.S_REF,
     "pd.drag_polar parts"),
    ("on-station, N6 bare", T_ONSTATION_N6_BARE, pd.T_ONSTATION_AVAIL, "h", 0.02, "pd.T_ONSTATION_AVAIL"),
]
CONVERGED = all(abs(a - b) <= tol for _n, a, b, _u, tol, _s in CONVERGENCE)


def cg_with_gimbal(m_gimbal):
    """CG fraction of MAC and static margin with a heavier turret at X_GIMBAL,
    full fit — the forward-CG consequence of the zoom turret."""
    m, x, z = pd.statement(pd.mass_items(gimbal=m_gimbal))
    f = pd.cg_frac(x)
    return m, f, pd.neutral_point()[0] - f


def aero_report():
    print()
    print("=" * 78)
    print("7. THE TURRET AND THE MAST SET AS AERODYNAMICS — R-PD-TURRET, R-PD-MAST")
    print("=" * 78)
    Re = turret_re(TURRET_D_N6)
    print(f"  N6 turret {TURRET_D_N6*1000:.0f} mm ball (the adopted fit), {TURRET_EXPOSED_L1:.0%} exposed "
          f"({TURRET_EXPOSED_L1*TURRET_D_N6*1000:.0f} mm proud), "
          f"Re_D {Re:,.0f} at cruise: {'SUBCRITICAL' if Re < RE_SPHERE_CRIT else 'supercritical'} "
          f"(sphere crisis ~{RE_SPHERE_CRIT:.0e})")
    print(f"  Hoerner anchors on frontal area: sphere {CD_SPHERE_SUBCRIT:.2f} sub / {CD_SPHERE_SUPERCRIT:.2f} supercritical, "
          f"hemisphere on wall {CD_HEMISPHERE_WALL:.2f}, faired protuberance {CD_HALF_BODY_FAIRED:.2f}")
    print(f"  C_D bare cap at h/D {TURRET_EXPOSED_L1:.2f} (interpolated, +/-30%): {CD_TURRET_BARE:.4f}  vs layer 1's "
          f"snapshot {CD_TURRET_L1:.4f} ({CD_TURRET_BARE - CD_TURRET_L1:+.4f}; v1 layer 1 assumed {CD_TURRET_V1_L1:.2f})")
    cdf, swet, cf = cd_cap_faired(TURRET_EXPOSED_L1, TURRET_D_N6)
    print(f"  C_D faired (aft fairing {FAIRING_L_OVER_H:.0f} x height = {FAIRING_L_OVER_H*TURRET_EXPOSED_L1*TURRET_D_N6*1000:.0f} mm, "
          f"wetted {swet:.3f} m^2, cf {cf:.4f}): {CD_TURRET_FAIRED:.3f} ({CD_TURRET_FAIRED/CD_TURRET_BARE:.2f}x bare)")
    print(f"  masts: bare 2-D cylinder {CD_CYL_2D_SUBCRIT:.2f} (= pd.CD_MAST {pd.CD_MAST:.2f}); finite L/D "
          f"{cd_mast_bare_finite()[1]:.0f} -> {CD_MAST_BARE_FINITE:.3f};")
    cdm, Rem, cfm = cd_mast_faired()
    print(f"         faired strut t/c {CD_STRUT_SECTION_TC:.2f}, chord {MAST_FAIRING_CHORD*1000:.0f} mm, Re_c {Rem:,.0f}, "
          f"cf {cfm:.4f} -> {CD_MAST_FAIRED:.3f} on frontal area ({CD_MAST_FAIRED/pd.CD_MAST:.2f}x bare)")
    print()
    print("  HANDED BACK TO LAYER 1 — pd.drag_polar() and pd.endurance_at() with the globals set and restored")
    print(f"  {'case':52s}{'CD0':>8s}{'turret':>8s}{'masts':>8s}{'L/D':>6s}{'P W':>6s}{'h':>6s}{'dh':>7s}")
    req = pd.T_ONSTATION_REQ
    for name, ms in ((f"layer 1 as published (N6, C_D {CD_TURRET_L1:.4f}, bare masts)", MISSION_L1),
                     (f"N6 re-derived here, {TURRET_D_N6*1000:.0f} mm, {GIMBAL_MASS_DELTA_N6:+.3f} kg, bare", MISSION_N6_BARE),
                     (f"N6 re-derived, turret faired C_D {CD_TURRET_FAIRED:.3f}", MISSION_N6_FAIRED),
                     (f"masts finite-AR bare {CD_MAST_BARE_FINITE:.3f}", MISSION_MAST_BARE_FINITE),
                     (f"masts faired, C_D {CD_MAST_FAIRED:.3f}", MISSION_MAST_FAIRED),
                     ("pd turret faired AND masts faired", MISSION_ALL_FAIRED),
                     ("N6 re-derived, turret AND masts faired", MISSION_N6_ALL_FAIRED),
                     (f"alt: fixed-85 {TURRET_D_FIXED85*1000:.0f} mm, {GIMBAL_MASS_DELTA_FIXED85:+.2f} kg, bare", MISSION_FIXED85_BARE),
                     (f"alt: fixed-85 {TURRET_D_FIXED85*1000:.0f} mm, faired", MISSION_FIXED85_FAIRED),
                     (f"alt: 15-300 ZOOM {TURRET_D_ZOOM*1000:.0f} mm, {GIMBAL_MASS_DELTA_ZOOM:+.2f} kg, bare", MISSION_ZOOM_BARE),
                     (f"alt: 15-300 ZOOM {TURRET_D_ZOOM*1000:.0f} mm, faired", MISSION_ZOOM_FAIRED)):
        print(f"  {name:52s}{ms['CD0']:8.5f}{ms['parts']['gimbal turret']:8.5f}{ms['parts']['mast gimbals (2)']:8.5f}"
              f"{ms['LD']:6.2f}{ms['P']:6.0f}{ms['t']:6.2f}{ms['t']-T_ONSTATION_L1:+7.2f}")
    print(f"  R-PD-TURRET: the N6 re-derived bare is {T_ONSTATION_N6_BARE - T_ONSTATION_L1:+.3f} h against layer 1's snapshot "
          f"({'CONVERGED' if abs(T_ONSTATION_N6_BARE - T_ONSTATION_L1) <= 0.02 else 'OUTSIDE the 0.02 h tolerance'}); "
          f"faired it is {T_ONSTATION_N6_FAIRED - T_ONSTATION_L1:+.2f} h.")
    print(f"  Against the {req:.1f} h requirement the adopted N6 {'holds' if T_ONSTATION_N6_BARE >= req else 'FAILS'} "
          f"bare ({T_ONSTATION_N6_BARE:.2f} h) and {'holds' if T_ONSTATION_N6_FAIRED >= req else 'FAILS'} faired "
          f"({T_ONSTATION_N6_FAIRED:.2f} h).")
    others = [(k, v) for k, v in MISSION_L1["parts"].items()
              if k not in ("mast gimbals (2)",) and not k.startswith(("motor cooling", "protuberances"))]
    biggest_other = max(others, key=lambda kv: kv[1])
    lever = ("the largest single drag lever on the aircraft" if MISSION_L1["parts"]["mast gimbals (2)"] > biggest_other[1]
             else f"second to the {biggest_other[0]} ({biggest_other[1]/MISSION_L1['CD0']:.0%} of CD0)")
    print(f"  R-PD-MAST: the masts are {MAST_CD0_SHARE:.0%} of CD0 bare and "
          f"{MISSION_MAST_FAIRED['parts']['mast gimbals (2)']/MISSION_MAST_FAIRED['CD0']:.0%} faired: "
          f"{MAST_FAIR_GAIN_H:+.2f} h on THIS aircraft (v1: {MAST_FAIR_GAIN_V1_H:+.2f} h) — {lever}.")
    print(f"  A drag fraction buys a like fraction of the STATION time, and the station is now {T_ONSTATION_L1:.2f} h (v1 "
          f"sized to the F.7E's {pd.T_ONSTATION_F7E:.0f} h): the lever is {'smaller' if MAST_FAIR_GAIN_H < MAST_FAIR_GAIN_V1_H else 'larger'} in hours")
    print(f"  ({MAST_FAIR_GAIN_H / T_ONSTATION_L1:+.1%} of station). The fairing must be RF-transparent (glass, not carbon); "
          f"`sys` owns the antenna pattern.")


def turret_mass_report():
    print()
    print("=" * 78)
    print("8. THE TURRET AS A MASS AND A VOLUME — what the lens class does to GIMBAL_MASS")
    print("=" * 78)
    print(f"  packing rule: the train is FOLDED (the {MWIR_CORE_L*1000:.0f} mm core lies across the lens behind a "
          f"{TURRET_FOLD_CLEARANCE*1000:.0f} mm fold), and the longer of the two")
    print(f"  spans {TURRET_TRAIN_FILL:.0%} of the ball (ASSUMED); shell {TURRET_SHELL_KG_PER_M2:.0f} kg/m^2, "
          f"mechanism {TURRET_MECH_MASS_BASE:.2f} kg + {TURRET_MECH_MASS_PER_KG:.2f} kg/kg, scaled with the ball")
    print(f"  from the F.7E-class anchor ({GIMBAL_MASS_CLASS:.2f} kg in a {TURRET_D_CLASS*1000:.0f} mm ball, v1 layer 1); "
          f"'d vs pd' is against pd.GIMBAL_MASS {GIMBAL_MASS_L1:.3f} kg (the N6)")
    print(f"  {'turret':30s}{'train mm':>9s}{'ball mm':>8s}{'payload':>8s}{'shell':>7s}{'mech':>7s}{'TOTAL kg':>9s}"
          f"{'d vs pd':>8s}{'W':>6s}  in the {TURRET_D_CLASS*1000:.0f} mm class ball?")
    for name, t in ((f"fixed {F7E_MWIR_F*1000:.0f} mm MWIR + 4K EO", TURRET_FIXED85),
                    (f"N6: zoom to {MWIR_F_N6*1000:.0f} mm + 4K EO", TURRET_N6),
                    (f"{MWIR_F_ZOOM_WIDE*1000:.0f}-{MWIR_F_ZOOM_NARROW*1000:.0f} mm zoom MWIR + 4K EO", TURRET_ZOOM)):
        print(f"  {name:30s}{t['train']*1000:9.0f}{t['D']*1000:8.0f}{t['payload']:8.2f}{t['shell']:7.2f}{t['mech']:7.2f}"
              f"{t['mass']:9.2f}{t['mass']-GIMBAL_MASS_L1:+8.2f}{t['power']:6.0f}  "
              f"{'yes' if t['fits_class_ball'] else 'NO: train ' + format((t['train']/TURRET_TRAIN_FILL - TURRET_D_CLASS)*1000, '.0f') + ' mm too long'}")
    lo, hi = GIMBAL_MASS_BAND
    inb = lambda mm: 'INSIDE' if lo <= mm <= hi else 'OUTSIDE'
    print(f"  layer 1 now carries the N6 (operator decision, R-ISR-6 CLOSED): {GIMBAL_MASS_L1:.3f} kg in a "
          f"{TURRET_D_L1*1000:.0f} mm ball, {inb(GIMBAL_MASS_L1)} the {lo:.1f}-{hi:.1f} kg class band.")
    t6 = TURRET_N6
    print(f"  the N6 re-derived at the new cruise speed: a zoom to {MWIR_F_N6*1000:.1f} mm (v1 {MWIR_F_N6_V1*1000:.0f} mm; lens "
          f"{t6['lens_mass']:.3f} kg, {t6['lens_L']*1000:.0f} mm, scaled between the two anchors — ASSUMED law):")
    print(f"     ball {t6['D']*1000:.1f} mm, {t6['mass']:.3f} kg ({t6['mass']-GIMBAL_MASS_L1:+.3f} kg on pd's row); on-station "
          f"{T_ONSTATION_N6_BARE:.2f} h bare / {T_ONSTATION_N6_FAIRED:.2f} h faired")
    print(f"  the alternatives the operator did not take: fixed-85 {GIMBAL_MASS_FIXED85:.2f} kg ({inb(GIMBAL_MASS_FIXED85)} band), "
          f"15-300 zoom {GIMBAL_MASS_ZOOM:.2f} kg ({inb(GIMBAL_MASS_ZOOM)} band) in a {TURRET_D_ZOOM*1000:.0f} mm ball "
          f"({TURRET_D_ZOOM/TURRET_D_N6:.2f}x the N6 diameter, {(TURRET_D_ZOOM/TURRET_D_N6)**2:.2f}x the frontal area).")
    for name, mg in ((f"pd N6 {GIMBAL_MASS_L1:.2f} kg", GIMBAL_MASS_L1), (f"fixed-85 {GIMBAL_MASS_FIXED85:.2f} kg", GIMBAL_MASS_FIXED85),
                     (f"N6 here {GIMBAL_MASS_N6:.2f} kg", GIMBAL_MASS_N6), (f"zoom {GIMBAL_MASS_ZOOM:.2f} kg", GIMBAL_MASS_ZOOM)):
        m, f, sm = cg_with_gimbal(mg)
        print(f"  CG, full fit, turret {name:20s}: MTOW {m:.2f} kg, CG {f:.2%} MAC, SM {sm:.2%} "
              f"(gate fwd {pd.SM_GATE_HI:.0%}) -> {'inside' if sm <= pd.SM_GATE_HI else 'OUTSIDE: too nose-heavy'}")
    req = pd.T_ONSTATION_REQ
    for name, tb, tf in (("fixed-85", T_ONSTATION_FIXED85_BARE, T_ONSTATION_FIXED85_FAIRED),
                         ("15-300 zoom", T_ONSTATION_ZOOM_BARE, T_ONSTATION_ZOOM_FAIRED)):
        print(f"  the {name} turret's on-station: {tb:.2f} h bare / {tf:.2f} h faired against {req:.1f} h -> "
              f"{'MET' if tf >= req else 'FAILED'} faired, {'MET' if tb >= req else 'FAILED'} bare")
    print(f"  (the pack is frozen at pd's; a different turret would re-solve layer 1's fixed point — `mass` composes it)")


# ─────────────────────────────── 13. field of regard and the retract question
TURRET_EL_MIN, TURRET_EL_MAX = -110.0, 10.0   # deg from horizontal, elevation travel — ASSUMED, class
TURRET_Z_CENTRE = -pd.D_POD_EQ / 2 - (TURRET_EXPOSED_L1 - 0.5) * TURRET_D_L1   # centre so that
#                                          TURRET_EXPOSED_L1 of the ball is below the belly line
FOR_AZ_STEP, FOR_EL_STEP = 5.0, 2.5          # deg
FOR_MARCH_STEP, FOR_MARCH_MAX = 0.01, 3.5    # m
RETRACT_CLEARANCE = 0.010                    # m, ball-to-structure clearance when retracted — ASSUMED
POD_DEPTH_FRAC_AT_TURRET = 0.80              # local pod depth / max at x = X_GIMBAL — ASSUMED, `loft` draws it


def _blockers():
    """Airframe primitives in the pod datum (x aft, y right, z up)."""
    r_pod = pd.D_POD_EQ / 2
    z_boom = 0.5 * pd.Z_TAIL
    y_boom = pd.BOOM_SPACING / 2
    x_boom0, x_boom1 = pd.X_QC_MAC, pd.X_TAIL_QC
    x_w0, x_w1 = pd.X_LE_ROOT, pd.X_LE_ROOT + pd.C_ROOT
    z_w0, z_w1 = pd.Z_WING - 0.5 * pd.TC_WING * pd.C_ROOT, pd.Z_WING + 0.5 * pd.TC_WING * pd.C_ROOT
    r_prop = pd.PROP_D / 2
    r_mg = pd.MAST_GIMBAL_D / 2
    z_mg = next(r[3] for r in pd.MASS_ITEMS if r[0].startswith("mast gimbals"))

    def hit(x, y, z):
        if 0.0 <= x <= pd.L_POD and y * y + z * z <= r_pod * r_pod:
            return "pod"
        if x_w0 <= x <= x_w1 and abs(y) <= pd.B_SPAN / 2 and z_w0 <= z <= z_w1:
            return "wing"
        for ys in (y_boom, -y_boom):
            if x_boom0 <= x <= x_boom1 and (y - ys) ** 2 + (z - z_boom) ** 2 <= (pd.BOOM_D / 2) ** 2:
                return "boom"
        if abs(x - pd.X_MOTOR) <= 0.02 and y * y + (z - 0.02) ** 2 <= r_prop * r_prop:
            return "prop disc"
        for ys in (pd.Y_MAST_GIMBAL, -pd.Y_MAST_GIMBAL):
            if (x - pd.X_MAST_GIMBAL) ** 2 + (y - ys) ** 2 + (z - z_mg) ** 2 <= (r_mg + pd.MAST_L) ** 2:
                return "mast gimbal"
        if abs(x - pd.X_TAIL_QC) <= pd.C_HT / 2 and abs(y) <= pd.B_HT / 2 and abs(z - pd.Z_TAIL) <= 0.02:
            return "h-tail"
        return None
    return hit


def field_of_regard():
    """March rays from the turret centre over azimuth (0 = forward, 90 =
    right) and elevation (0 = horizontal, -90 = nadir) and record the first
    blocker. Returns (grid dict, clear fraction of the lower hemisphere,
    blocked-by counts, the aft strobed sector)."""
    hit = _blockers()
    grid = {}
    counts = {}
    n_lower, n_clear = 0.0, 0.0
    az = 0.0
    while az < 360.0 - 1e-9:
        el = TURRET_EL_MAX
        while el >= TURRET_EL_MIN - 1e-9:
            a, e = math.radians(az), math.radians(el)
            # pod datum has x AFT; azimuth 0 is FORWARD, so dx = -cos
            dx, dy, dz = -math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)
            blocker = None
            t = TURRET_D_L1 / 2 + FOR_MARCH_STEP
            while t <= FOR_MARCH_MAX:
                b = hit(pd.X_GIMBAL + t * dx, t * dy, TURRET_Z_CENTRE + t * dz)
                if b:
                    blocker = b
                    break
                t += FOR_MARCH_STEP
            grid[(az, el)] = blocker
            w = math.cos(e)                       # solid-angle weight
            if el <= 0.0:
                n_lower += w
                if blocker is None:
                    n_clear += w
            if blocker:
                counts[blocker] = counts.get(blocker, 0.0) + w
            el -= FOR_EL_STEP
        az += FOR_AZ_STEP
    return grid, n_clear / n_lower, counts, n_lower


FOR_GRID, FOR_CLEAR_FRAC, FOR_COUNTS, _FOR_N = field_of_regard()
# the prop's aft sector: the depression angle to the top and bottom of the disc
PROP_DEPRESSION_BOTTOM = math.degrees(math.atan2((0.02 - pd.PROP_D / 2) - TURRET_Z_CENTRE, pd.X_MOTOR - pd.X_GIMBAL))
PROP_HALF_AZ = math.degrees(math.atan2(pd.PROP_D / 2, pd.X_MOTOR - pd.X_GIMBAL))


def retract_case():
    """Can the ball retract into the pod? It needs its exposed height plus a
    clearance of pod depth above the belly line, at its station, with the
    pack block where layer 1 puts it."""
    v = pd.volume_closure()
    lift = TURRET_EXPOSED_L1 * TURRET_D_L1 + RETRACT_CLEARANCE
    inside_h = v["H_in"]
    # pod local depth at the turret station: the nose tapers; ASSUMED 80% of max at x = X_GIMBAL
    local = inside_h * POD_DEPTH_FRAC_AT_TURRET
    L_block = v["L2"] if v["fits_2"] else v["L1"]     # the block layer 1 packs (as pd's selfcheck)
    x_pack0 = pd.X_PACK_C - L_block / 2
    clear_x = x_pack0 - (pd.X_GIMBAL + TURRET_D_L1 / 2)
    need_h = TURRET_D_L1 + RETRACT_CLEARANCE          # the ball inside: its diameter + clearance
    # the pod section that WOULD take it: inside depth at the station = need_h,
    # with layer 1's own inside-depth rule H_in = D_POD_EQ * 0.88 - 2 x 12 mm
    # inverted at the same 80% nose taper
    d_pod_eq_needed = (need_h / POD_DEPTH_FRAC_AT_TURRET + (pd.D_POD_EQ * 0.88 - inside_h)) / 0.88
    avionics_in_ball = abs(pd.X_AVIONICS - pd.X_GIMBAL) < TURRET_D_L1 / 2
    return dict(lift=lift, need_h=need_h, local_h=local, deficit=need_h - local,
                x_pack0=x_pack0, clear_x=clear_x, stroke=sd.airbag_stroke(), H_in=inside_h,
                d_pod_eq_needed=d_pod_eq_needed, avionics_in_ball=avionics_in_ball,
                bag_height=sd.airbag_stroke() + TURRET_EXPOSED_L1 * TURRET_D_L1)


RETRACT = retract_case()


# ─────────── 13b. A-50 (revision 3): a retract that FITS — the turret-well blister, priced
# A retract that fits needs a local, round turret station deep enough for the
# ball: the section `loft` draws (ball + a clearance each side + the pod wall,
# on a flat belly line, faired fore and aft into the pack-bay section). This
# file prices that blister against pd's own polar: the pod term of
# pd.drag_polar() re-taken with the blister's max section in its fineness
# (Raymer's FF on L/D_max) and the blister's extra wetted area in its S_wet,
# and the cooling and protuberance allowances re-taken on the new clean sum —
# the way `loft` re-runs pd's polar on its own section. The alternative (no
# retract; the bag holds the proud ball off the ground) is `rec`'s to size;
# `rec` reads TURRET_RETRACTS below and prices the two against each other.
BLISTER_WALL_T = 0.004       # m, pod shell at the blister — CITED loft POD_WALL_T (not
#                              imported: loft imports rec, which imports this file)
BLISTER_RAMP_L = 0.15        # m, each fore/aft fairing ramp from the blister to the pod
#                              section — CITED loft NOSE_TRANSITION
POD_SWET_TAPER_L1 = 0.80     # pd.drag_polar()'s in-line taper factor on pi D L (transcribed:
#                              pd holds it as a literal, not a name)
_DRAG_POLAR_PD = pd.drag_polar


def blister_geometry():
    """The round turret station a retract needs: its diameter, inside depth,
    the wetted area it adds to pd's pod, and its shell mass on pd's own
    shell mass per metre of pod (POD_SHELL_KG_M on the pod perimeter)."""
    D_b = TURRET_D_L1 + 2 * RETRACT_CLEARANCE + 2 * BLISTER_WALL_T
    depth_in = D_b - 2 * BLISTER_WALL_T
    dD = max(0.0, D_b - pd.D_POD_EQ)
    L_well = TURRET_D_L1 + 2 * RETRACT_CLEARANCE
    # full-height over the well, two ramps at a mean half-height
    dswet = math.pi * dD * (L_well + BLISTER_RAMP_L)
    kg_m2 = pd.POD_SHELL_KG_M / (math.pi * pd.D_POD_EQ)
    return dict(D=D_b, depth_in=depth_in, need_h=RETRACT["need_h"], margin=depth_in - RETRACT["need_h"],
                dD=dD, L_well=L_well, L_total=L_well + 2 * BLISTER_RAMP_L, dswet=dswet,
                kg_m2=kg_m2, m_shell=kg_m2 * dswet)


BLISTER_GEO = blister_geometry()


def _pod_rescale(parts, S, b, D_new, dswet):
    """pd's parts with the pod term re-taken on max section D_new and wetted
    area + dswet (cf is on the pod length and does not move), the allowances
    re-taken on the new clean sum."""
    parts = dict(parts)
    S = pd.S_REF if S is None else S
    b = math.sqrt(pd.AR * S) if b is None else b
    L = pd.pod_length(S, b)
    swet0 = math.pi * pd.D_POD_EQ * L * POD_SWET_TAPER_L1
    clean_keys = ("wing", "pod", "booms (2)", "h-tail", "fins (2)")
    clean0 = sum(parts[k] for k in clean_keys)
    parts["pod"] *= pd.ff_body(L / D_new) / pd.ff_body(L / pd.D_POD_EQ) * (swet0 + dswet) / swet0
    clean1 = sum(parts[k] for k in clean_keys)
    for k in ("motor cooling + pusher inflow", "protuberances, seams, hatches"):
        parts[k] *= clean1 / clean0
    return parts


def blister_polar(V, rho, mu, S=None, b=None, **kw):
    """pd.drag_polar() with the local turret-well blister (the adopted-if-(b) pod)."""
    CD0, k, e, parts = _DRAG_POLAR_PD(V, rho, mu, S=S, b=b, **kw)
    parts = _pod_rescale(parts, S, b, max(BLISTER_GEO["D"], pd.D_POD_EQ), BLISTER_GEO["dswet"])
    return sum(parts.values()), k, e, parts


def blister_polar_wholepod(V, rho, mu, S=None, b=None, **kw):
    """Upper bound: the whole pod grown to the blister's section (what pd's
    polar says if D_POD_EQ is simply set to loft's turret section)."""
    CD0, k, e, parts = _DRAG_POLAR_PD(V, rho, mu, S=S, b=b, **kw)
    S_ = pd.S_REF if S is None else S
    L = pd.pod_length(S_, math.sqrt(pd.AR * S_) if b is None else b)
    D_b = max(BLISTER_GEO["D"], pd.D_POD_EQ)
    dswet = math.pi * (D_b - pd.D_POD_EQ) * L * POD_SWET_TAPER_L1
    parts = _pod_rescale(parts, S, b, D_b, dswet)
    return sum(parts.values()), k, e, parts


def blister_case(m=None):
    """(b) priced on pd's mission: C_D0 and C_D.A increments at the design
    cruise, and the on-station hours with the blister at mass m (default pd.MTOW;
    `rec` passes the option's own mass)."""
    base = mission_with(m=m)
    loc = mission_with(m=m, drag_polar=blister_polar)
    whole = mission_with(m=m, drag_polar=blister_polar_wholepod)
    dCD0 = loc["CD0"] - base["CD0"]
    return dict(base=base, local=loc, whole=whole, dCD0=dCD0, dCDA=dCD0 * pd.S_REF,
                dCD0_whole=whole["CD0"] - base["CD0"], dCDA_whole=(whole["CD0"] - base["CD0"]) * pd.S_REF,
                dt=loc["t"] - base["t"], dt_whole=whole["t"] - base["t"],
                dP=loc["P"] - base["P"])


BLISTER = blister_case()
BLISTER.update(BLISTER_GEO)

# THE ADOPTED CHOICE (A-50, revision 3). A retract into pd's pack-bay section
# does not exist (RETRACT deficit above); one into the blister does, for the
# drag above plus the blister shell plus rec's retract mechanism, and it adds a
# failure mode the proud-ball bag does not have (a retract that fails to stow
# lands the ball on a bag sized for a stowed one). `rec` prices both landings
# and the mass; the comparison is printed there. ADOPTED: NO RETRACT — the
# turret rides proud through the landing, the bag is sized to hold the ball off
# the ground, and the turret is qualified to the class landing g (R-ISR-5).
TURRET_RETRACTS = False


def for_report():
    print()
    print("=" * 78)
    print("9. FIELD OF REGARD, THE PROP, THE POD — and the retract question (R-SD-GIMBAL-LAND)")
    print("=" * 78)
    print(f"  turret centre x {pd.X_GIMBAL:.2f} m, z {TURRET_Z_CENTRE:.4f} m (so {TURRET_EXPOSED_L1:.0%} of the ball is below "
          f"the belly at z {-pd.D_POD_EQ/2:.4f}); elevation travel {TURRET_EL_MIN:.0f}..{TURRET_EL_MAX:+.0f} deg (ASSUMED class)")
    print(f"  ray march on a {FOR_AZ_STEP:.0f} x {FOR_EL_STEP:.1f} deg grid to {FOR_MARCH_MAX:.1f} m against pod, wing, booms, "
          f"prop disc, mast gimbals, h-tail")
    print(f"  LOWER HEMISPHERE CLEAR: {FOR_CLEAR_FRAC:.1%} (solid-angle weighted)")
    tot = sum(FOR_COUNTS.values())
    for k, v in sorted(FOR_COUNTS.items(), key=lambda kv: -kv[1]):
        print(f"    blocked by {k:14s}{v/_FOR_N:7.1%} of the lower hemisphere's solid angle")
    print(f"  the prop disc sits aft between {PROP_DEPRESSION_BOTTOM:+.1f} deg (disc bottom) and the horizon, "
          f"+/-{PROP_HALF_AZ:.1f} deg of azimuth: an aft look shallower than {-PROP_DEPRESSION_BOTTOM:.1f} deg below")
    print(f"  the horizon is THROUGH the disc (strobed, blade-passing at `prop`'s rate) — the camera looks forward and down.")
    az_rows = []
    for az in (0.0, 45.0, 90.0, 135.0, 180.0):
        els = [el for (a, el), b in FOR_GRID.items() if abs(a - az) < 1e-9 and b is None and el <= 0]
        az_rows.append((az, max(els) if els else float("nan"), min(els) if els else float("nan")))
    print(f"  {'azimuth deg':>12s}{'highest clear el':>18s}{'lowest clear el':>17s}")
    for az, hi, lo in az_rows:
        print(f"  {az:12.0f}{hi:18.1f}{lo:17.1f}")
    r = RETRACT
    print()
    print(f"  RETRACT, on the re-baselined pod (D_eq {pd.D_POD_EQ*1000:.0f} mm, {pd.L_POD:.2f} m): the {TURRET_D_L1*1000:.0f} mm "
          f"N6 ball needs {r['need_h']*1000:.0f} mm of pod depth at x {pd.X_GIMBAL:.2f} m; the pod inside")
    print(f"  depth is {r['H_in']*1000:.0f} mm at the max section and ~{r['local_h']*1000:.0f} mm at the "
          f"turret station ({POD_DEPTH_FRAC_AT_TURRET:.0%} ASSUMED, `loft` draws it) -> deficit {r['deficit']*1000:.0f} mm "
          f"(v1 {RETRACT_DEFICIT_V1*1000:.0f} mm on the {TURRET_D_CLASS*1000:.0f} mm ball):")
    print(f"  {'IT DOES NOT RETRACT' if r['deficit'] > 0 else 'it retracts'}"
          f"{'; a pod of D_eq ' + format(r['d_pod_eq_needed']*1000, '.0f') + ' mm would take it' if r['deficit'] > 0 else ''}. "
          f"Lengthwise the pack block starts {r['clear_x']*1000:.0f} mm aft of the ball (x {r['x_pack0']:.3f} m;")
    pack_obstacle = r['clear_x'] < RETRACT_CLEARANCE
    print(f"  layer 1 packs it hard against the turret well, R-PD-CG) -> the pack "
          f"{'IS an obstacle' if pack_obstacle else 'is not the obstacle'} lengthwise"
          f"{', and the avionics tray at x ' + format(pd.X_AVIONICS, '.2f') + ' m sits inside the ball footprint' if r['avionics_in_ball'] else ''}.")
    bl = BLISTER
    print()
    print(f"  A-50 (b) A RETRACT THAT FITS: a round turret-well blister of D {bl['D']*1000:.0f} mm (ball {TURRET_D_L1*1000:.0f} + "
          f"2 x {RETRACT_CLEARANCE*1000:.0f} clearance + 2 x {BLISTER_WALL_T*1000:.0f} wall; loft's turret section) gives "
          f"{bl['depth_in']*1000:.0f} mm inside")
    print(f"  against the {bl['need_h']*1000:.0f} mm needed ({bl['margin']*1000:+.0f} mm). On pd's {pd.D_POD_EQ*1000:.0f} mm pod it adds "
          f"{bl['dD']*1000:.0f} mm of section over {bl['L_well']*1000:.0f} mm + two {BLISTER_RAMP_L*1000:.0f} mm ramps: "
          f"+{bl['dswet']:.4f} m^2 wetted, {bl['m_shell']*1000:.0f} g of shell ({bl['kg_m2']:.2f} kg/m^2, pd.POD_SHELL_KG_M)")
    print(f"  through pd.drag_polar (pod FF on L/D_max, S_wet, allowances re-taken): C_D0 {bl['dCD0']:+.5f}, "
          f"C_D.A {bl['dCDA']*1e4:+.1f} cm^2, cruise power {bl['dP']:+.1f} W, on station {bl['dt']:+.3f} h at pd.MTOW")
    print(f"  (whole pod grown to {bl['D']*1000:.0f} mm, the bound: C_D0 {bl['dCD0_whole']:+.5f}, C_D.A "
          f"{bl['dCDA_whole']*1e4:+.1f} cm^2, {bl['dt_whole']:+.3f} h). `rec` adds the mechanism and bag masses and the landings.")
    print(f"  (a) NO RETRACT: the bag holds the pod stroke + proud ball off the ground (layer 2's rule "
          f"{r['stroke']*1000:.0f} + {TURRET_EXPOSED_L1*TURRET_D_L1*1000:.0f} = {r['bag_height']*1000:.0f} mm; `rec` sizes it by its vented-bag model)")
    print(f"  and the turret is qualified to {sd.GIMBAL_G_LAND:.0f} g x {sd.SF_ULT:.1f} on its mount (R-ISR-5); the rail gives "
          f"{pd.launch_case()['a_g']:.2f} g along the LOS axis every launch (R-PD-GIMBAL-G -> R-ISR-5).")
    print(f"  ADOPTED (A-50): TURRET_RETRACTS = {TURRET_RETRACTS} — "
          + ("the turret retracts into the blister." if TURRET_RETRACTS else
             "no retract; the ball rides proud through the landing. `rec` reads this symbol and prices (a) against (b)."))


# ───────────────────────────────────────── 14. the salvage fit (Supercam)
def salvage_chain(f, atm_key=NORDIC_CLEAR, sun_elev=EO_SUN_ELEV_NORDIC):
    fnum = max(EO_FNUM_MIN, f / SUPERCAM_AP_NARROW)
    return eo_chain(f, atm_key=atm_key, sun_elev=sun_elev, pitch=SUPERCAM_PITCH, nx=SUPERCAM_NX,
                    fnum=fnum, jitter_floor=SUPERCAM_JITTER_URAD)


SALVAGE_NARROW = salvage_chain(SUPERCAM_F_NARROW)
SALVAGE_WIDE = salvage_chain(SUPERCAM_F_WIDE)
GSD_SALVAGE_NARROW = SALVAGE_NARROW["gsd"]
NIIRS_SALVAGE_NARROW = SALVAGE_NARROW["niirs5"]


def salvage_report():
    print()
    print("=" * 78)
    print("10. THE SALVAGE FIT — Supercam EO-only gimbal in the same bay")
    print("=" * 78)
    print(f"  {SUPERCAM_NX}x{SUPERCAM_NY} at {SUPERCAM_PITCH*1e6:.1f} um, {SUPERCAM_F_WIDE*1000:.1f}-{SUPERCAM_F_NARROW*1000:.0f} mm "
          f"({SUPERCAM_F_NARROW/SUPERCAM_F_WIDE:.0f}x), jitter {SUPERCAM_JITTER_URAD:.0f} urad (class, ASSUMED); "
          f"{pd.SUPERCAM_GIMBAL_MASS:.2f} kg (pd); no MWIR, no night")
    print(f"  {'mode':30s}{'GSD m':>7s}{'swath m':>9s}{'km^2/h':>8s}{'SNR':>6s}{'RER':>6s}{'N5':>5s}{'N4':>5s}  flags")
    for name, c in (("wide end", SALVAGE_WIDE), ("narrow end", SALVAGE_NARROW)):
        sw, eff, cov = swath_and_coverage(c["f"], SUPERCAM_PITCH, SUPERCAM_NX)
        print(f"  {name:30s}{c['gsd']:7.3f}{sw:9.0f}{cov:8.1f}{c['snr']:6.1f}{c['rer']:6.3f}{c['niirs5']:5.1f}"
              f"{c['niirs4']:5.1f}  {','.join(c['flags5']) or '-'}")
    m, f, sm = cg_with_gimbal(pd.SUPERCAM_GIMBAL_MASS)
    print(f"  CG with the salvage fit (pd.cg_cases): {f:.2%} MAC, SM {sm:.2%}; the aft case layer 2 trims.")
    print(f"  the salvage fit gives {NIIRS_SALVAGE_NARROW:.1f} NIIRS by day at {GSD_SALVAGE_NARROW:.3f} m — "
          f"{NIIRS_SALVAGE_NARROW - NIIRS_EO_ID_NORDIC:+.1f} against the canonical EO — and nothing at night.")


# ─────────────────────────────────────── 15. re-baseline 2 convergence
def convergence_report():
    print()
    print("=" * 78)
    print("11. RE-BASELINE 2 CONVERGENCE — this file's figures on the new aircraft vs pd's CITED snapshot")
    print("=" * 78)
    print(f"  {'figure':32s}{'isr':>12s}{'pd snapshot':>13s}{'delta':>11s}{'tol':>9s}  verdict   pd symbol")
    for name, a, b, unit, tol, sym in CONVERGENCE:
        d = a - b
        fmt = ".4f" if unit != "-" else ".5f"
        print(f"  {name:32s}{format(a, fmt):>12s}{format(b, fmt):>13s}{format(d, '+' + fmt):>11s}"
              f"{format(tol, fmt):>9s}  {'CONVERGED' if abs(d) <= tol else 'FINDING  '}  {sym} [{unit}]")
    print(f"  -> {'every owned figure converges on the snapshot' if CONVERGED else 'a figure is OUTSIDE its tolerance: the difference is a finding, stated above'}.")
    print()
    print("  WHAT RE-BASELINE 2 MOVED (v1 isr, CITED, vs this run — changes of the aircraft, not errors)")
    print(f"  {'item':52s}{'v1':>10s}{'now':>10s}")
    for name, v1, now, fmt in (
            ("cruise / ground speed, m/s", V_GROUND_V1, V_GROUND, ".2f"),
            ("MWIR focal length for night NIIRS 6, mm", MWIR_F_N6_V1 * 1000, MWIR_F_N6 * 1000, ".1f"),
            ("mast-fairing lever, h on station", MAST_FAIR_GAIN_V1_H, MAST_FAIR_GAIN_H, "+.2f"),
            ("retract pod-depth deficit, mm", RETRACT_DEFICIT_V1 * 1000, RETRACT["deficit"] * 1000, ".0f"),
            ("coverage, EO 'wide' claim, 20% sidelap, km^2/h", None,
             swath_and_coverage(EO_F_WIDE_CLAIM, EO_PITCH, EO_NX)[2], ".1f")):
        print(f"  {name:52s}{'-' if v1 is None else format(v1, fmt):>10s}{format(now, fmt):>10s}")
    print(f"  NIIRS (GIQE 5, Nordic clear) at the new speed: EO ID {NIIRS_EO_ID_NORDIC:.2f}, MWIR 85 mm "
          f"{NIIRS_MWIR_85_NORDIC:.2f}, MWIR 300 mm {NIIRS_MWIR_300_NORDIC:.2f}")


# ─────────────────────────────────────────── 16. requirements and findings
def requirements_report():
    print()
    print("=" * 78)
    print("12. REQUIREMENTS THIS FILE ISSUES, AND WHAT IT CLOSES")
    print("=" * 78)
    lc = pd.launch_case()
    for r in (
        f"R-PD-MWIR   CLOSED as a finding: the 7.5 cm/px 'ID' is EO at {EO_F_ID*1000:.0f} mm ({NIIRS_EO_ID_NORDIC:.1f} NIIRS on this chain); "
        f"the MWIR through {F7E_MWIR_F*1000:.0f} mm is {GSD_MWIR_85*100:.0f} cm/px, {NIIRS_MWIR_85_NORDIC:.1f} NIIRS; NIIRS 6 at night needs "
        f"{(MWIR_F_FOR_NIIRS[6.0] or 0)*1000:.0f} mm and NIIRS 7 {'is not reachable through ' + format(MWIR_F_ZOOM_NARROW*1000, '.0f') + ' mm' if MWIR_F_FOR_NIIRS[7.0] is None else 'needs ' + format(MWIR_F_FOR_NIIRS[7.0]*1000, '.0f') + ' mm'}.",
        f"R-PD-TURRET CLOSED: layer 1 carries this file's bare C_D {CD_TURRET_L1:.4f} on the {TURRET_D_L1*1000:.0f} mm N6 "
        f"(v1 assumed {CD_TURRET_V1_L1:.2f}); re-derived {CD_TURRET_BARE:.4f} bare / {CD_TURRET_FAIRED:.3f} faired; "
        f"on-station {T_ONSTATION_N6_BARE:.2f} / {T_ONSTATION_N6_FAIRED:.2f} h against layer 1's {T_ONSTATION_L1:.2f} h.",
        f"R-ISR-1     LOS jitter <= {GIMBAL_JITTER_BAND[0]:.0f} urad rms on a rate table with `dyn`'s spectrum injected; "
        f"acceptance: EO at {EO_F_ID*1000:.0f} mm rates >= {eo_chain(EO_F_ID, jitter_floor=GIMBAL_JITTER_BAND[0])['niirs5']:.1f} NIIRS on a resolution target.",
        f"R-ISR-2     turret + fairing in a tunnel or CFD at Re_D {turret_re(TURRET_D_L1):,.0f}: C_D on frontal area within +/-30% of "
        f"{CD_TURRET_FAIRED:.3f} faired; a trip strip at the drag crisis is the fallback.",
        f"R-ISR-3     faired masts: C_D <= {CD_MAST_FAIRED*2:.3f} on frontal area (2x the strut estimate) AND the antenna pattern "
        f"through a glass fairing within 1 dB (`sys`): worth {MAST_FAIR_GAIN_H:+.2f} h on this aircraft "
        f"(v1 {MAST_FAIR_GAIN_V1_H:+.2f} h).",
        f"R-ISR-4     geolocation CEP50 <= {SDK_CEP_M:.1f} m at nadir requires INS attitude <= {GEO_ATT_PITCH_ROLL:.2f} deg and GNSS; "
        f"the '{F7E_AGL_SIGMA:.0f} m AGL' is GNSS-DEM ({AGL_SIGMA_GNSS:.1f} m), not baro ({AGL_SIGMA_BARO:.1f} m). Owner: `sys`.",
        f"R-ISR-5     turret shock: {lc['a_g']:.2f} g rail (x1.5 = {1.5*lc['a_g']:.1f} g) and {sd.GIMBAL_G_LAND:.0f} g x {sd.SF_ULT:.1f} landing on the mount, "
        f"dewar live; " + (f"no retract exists on pd's section (deficit {RETRACT['deficit']*1000:.0f} mm)"
                           if RETRACT['deficit'] > 0 else "a retract fits the re-baselined pod")
        + f"; one fits a {BLISTER['D']*1000:.0f} mm blister at {BLISTER['dt']:+.3f} h; ADOPTED (A-50): "
        + ("retract into the blister" if TURRET_RETRACTS else "NO retract, the turret lands proud and is qualified")
        + ". Owner: `rec`/`ops`.",
        f"R-ISR-6     CLOSED by operator decision (2026-09-28): the N6 is adopted — a {MWIR_F_N6*1000:.0f} mm zoom in a "
        f"{TURRET_D_N6*1000:.0f} mm ball at {GIMBAL_MASS_N6:.2f} kg, {T_ONSTATION_N6_BARE:.2f} h bare / {T_ONSTATION_N6_FAIRED:.2f} h "
        f"faired / {T_ONSTATION_N6_ALL_FAIRED:.2f} h with the masts faired against {pd.T_ONSTATION_REQ:.1f} h. Priced alternatives: "
        f"fixed-85 {GIMBAL_MASS_FIXED85:.2f} kg {T_ONSTATION_FIXED85_BARE:.2f} h bare (no night NIIRS 6); 15-300 zoom "
        f"{GIMBAL_MASS_ZOOM:.2f} kg {T_ONSTATION_ZOOM_FAIRED:.2f} h faired. `mfg` builds the N6 (v1 A-14 built the fixed-85).",
        f"R-ISR-7     the F.7E's {F7E_FOOTPRINT_RATIO:.0f}x footprint figure is reproduced by no pairing of the stated channels "
        f"(nearest: EO wide / EO ID frame area {footprint_ratio_candidates()[2][1]:.0f}x); the page must define it or drop it.",
        f"R-ISR-8     the cryocooler at {pd.T_AMB_MIN:.0f} C and the window's anti-fog at {pd.T_AMB_MIN:.0f} C: `env`; the {CRYO_STEADY_W:.0f} W steady is a "
        f"+20 C figure.",
    ):
        print(f"  {r}")
    print()
    print("  UPSTREAM FINDING")
    z_l1 = pd.Z_GIMBAL
    print(f"  fischer26e_pd.py Z_GIMBAL = {z_l1:.3f} m puts the ball's centre {(-pd.D_POD_EQ/2 - z_l1)*1000:+.1f} mm from the belly line; "
          f"GIMBAL_EXPOSED {TURRET_EXPOSED_L1:.2f} requires")
    print(f"  {TURRET_Z_CENTRE:.4f} m. Effect on the CG: {GIMBAL_MASS_L1*(TURRET_Z_CENTRE - z_l1)/MTOW*1000:+.2f} mm of z at MTOW — "
          f"nil; corrected number carried here as TURRET_Z_CENTRE.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    # GSD scales linearly with H and 1/f
    ok(abs(gsd_nadir(0.1, EO_PITCH, 2 * H_AGL) - 2 * gsd_nadir(0.1, EO_PITCH)) < 1e-12, "GSD linear in H")
    ok(abs(gsd_nadir(0.2, EO_PITCH) - 0.5 * gsd_nadir(0.1, EO_PITCH)) < 1e-12, "GSD ~ 1/f")
    ok(abs(gsd_oblique(0.1, EO_PITCH, 0.0)[2] - gsd_nadir(0.1, EO_PITCH)) < 1e-12, "oblique reduces to nadir")
    ok(gsd_oblique(0.1, EO_PITCH, 45.0)[2] > gsd_nadir(0.1, EO_PITCH), "GSD grows with look angle")
    ok(abs(gsd_nadir(EO_F_ID, EO_PITCH) - F7E_GSD_ID) < 1e-9, "EO_F_ID reproduces the ID claim by construction")
    ok(abs(gsd_nadir(EO_F_WIDE_CLAIM, EO_PITCH) - F7E_GSD_WIDE) < 1e-9, "wide claim reproduced by construction")
    # coverage = swath x V
    sw, eff, cov = swath_and_coverage(EO_F_ID, EO_PITCH, EO_NX, sidelap=0.0)
    ok(abs(cov - sw * V_GROUND * 3.6 / 1000) < 1e-9 and abs(sw - eff) < 1e-12, "coverage = swath x V at zero sidelap")
    ok(swath_and_coverage(EO_F_ID, EO_PITCH, EO_NX, v=0.0)[2] == 0.0, "zero speed -> zero coverage")
    # MTF and edge response limits
    ok(abs(mtf_diffraction(0.0, 1.0) - 1.0) < 1e-12 and mtf_diffraction(1.0, 1.0) == 0.0, "diffraction MTF 1 at DC, 0 at cutoff")
    ok(abs(mtf_wfe(0.0, 1.0, 0.0) - 1.0) < 1e-12 and mtf_wfe(0.5, 1.0, 0.1) < 1.0, "WFE factor")
    ok(abs(sinc(0.0) - 1.0) < 1e-12 and abs(sinc(1.0)) < 1e-12, "sinc")
    er_far = edge_response(30.0, 1.0, 0.0, 0.0, 0.0)
    ok(0.9 < er_far <= 1.02, f"edge response far from the edge -> 1 ({er_far:.3f})")
    ok(abs(edge_response(0.0, 1.0, 0.0, 0.0, 0.0) - 0.5) < 1e-9, "edge response 0.5 at the edge (symmetry)")
    r1, _ = rer_and_overshoot(1.0, 0.0)
    r2, _ = rer_and_overshoot(2.0, 0.0)
    ok(0 < r2 < r1 < 1, "more Q (more diffraction blur) -> lower RER")
    ok(rer_and_overshoot(1.0, 0.0, smear_px=2.0)[0] < r1, "smear lowers RER")
    ok(rer_and_overshoot(1.0, 0.0, jitter_px=1.0)[0] < r1, "jitter lowers RER")
    # GIQE monotone
    ok(giqe5(0.1, 0.5, 20.0) > giqe5(0.2, 0.5, 20.0), "NIIRS falls with GSD (GIQE 5)")
    ok(giqe4(0.1, 0.5, 20.0) > giqe4(0.2, 0.5, 20.0), "NIIRS falls with GSD (GIQE 4)")
    ok(abs(giqe5(0.1, 0.5, 20.0) - giqe5(0.2, 0.5, 20.0) - 3.32 * math.log10(2)) < 1e-9, "GIQE 5 GSD slope 3.32/decade")
    ok(giqe5(0.1, 0.6, 20.0) > giqe5(0.1, 0.4, 20.0), "NIIRS rises with RER")
    ok(giqe5(0.1, 0.5, 40.0) > giqe5(0.1, 0.5, 5.0), "NIIRS rises with SNR")
    ok(NIIRS_EO_ID_NORDIC > NIIRS_MWIR_85_NORDIC, "the finer EO GSD rates higher than the MWIR through 85 mm")
    ok(mwir_chain(MWIR_F_ZOOM_NARROW)["niirs5"] > mwir_chain(F7E_MWIR_F)["niirs5"], "longer MWIR lens rates higher")
    # radiometry limits
    ok(planck_photon_radiance(4e-6, 300.0) > planck_photon_radiance(4e-6, 250.0), "Planck rises with T")
    ok(mwir_band_photons(300.0) > mwir_band_photons(290.0) > 0, "band photons rise with T")
    ok(mwir_electrons(300.0, 0.0) == 0.0, "zero integration -> zero electrons")
    ok(0.005 < MWIR_NETD_K < 0.10, f"NETD {MWIR_NETD_K*1000:.1f} mK in the cooled-MWIR class band (5-100 mK)")
    ok(mwir_netd(t_int=2 * MWIR_T_INT_S)[0] < MWIR_NETD_K, "longer integration -> lower NETD")
    ok(eo_irradiance_ground(0.0, 0.17) < eo_irradiance_ground(45.0, 0.17), "irradiance rises with sun elevation")
    ok(eo_irradiance_ground(45.0, 0.78) < eo_irradiance_ground(45.0, 0.17), "haze lowers irradiance")
    ok(0 < EO_ID_NORDIC["N_bg"] < EO_FULL_WELL_E and EO_ID_NORDIC["N_tg"] > EO_ID_NORDIC["N_bg"], "well not saturated, target brighter")
    ok(EO_ID_SAHEL["snr"] > EO_ID_NORDIC["snr"], "more sun, more SNR")
    # atmosphere
    for a in ATMOSPHERES.values():
        for band in ("vis", "mwir"):
            t0 = slant_transmission(a, band, 0.0)
            ok(0 < t0 <= 1.0, "transmission in (0,1]")
            ok(slant_transmission(a, band, 45.0) < t0, "transmission falls with slant range")
            ok(abs(slant_transmission(a, band, 0.0, h=1e-6) - 1.0) < 1e-6, "zero path -> unity")
            ok(slant_transmission_to_range(a, band, 2 * H_AGL) < t0, "longer slant, less transmission")
    ok(slant_transmission(ATMOSPHERES[SAHEL_DUST], "mwir") < slant_transmission(ATMOSPHERES[NORDIC_CLEAR], "mwir"),
       "dust extinguishes MWIR more than the clear case")
    # ranges
    ok(range_limit(mwir_chain, MWIR_F_ZOOM_NARROW, TARGETS[2][1], 1.0, lambda tau, c: TARGETS[2][2] * tau / c["netd"],
                   NORDIC_CLEAR, "mwir", MWIR_PITCH)
       >= range_limit(mwir_chain, MWIR_F_ZOOM_NARROW, TARGETS[2][1], 6.4, lambda tau, c: TARGETS[2][2] * tau / c["netd"],
                      NORDIC_CLEAR, "mwir", MWIR_PITCH), "detection range >= identification range")
    # jitter budget
    ok(jitter_budget(EO_F_ID, EO_PITCH, 0.0)[2] == 0.0, "zero body rate -> zero rate smear")
    ok(jitter_budget(EO_F_ID, EO_PITCH, floor_urad=0.0)[3] == 0.0, "zero floor -> zero jitter")
    ok(jitter_budget(EO_F_ID, EO_PITCH)[3] > jitter_budget(EO_F_WIDE, EO_PITCH)[3], "jitter in px grows with focal length")
    # geolocation
    ok(CEP50_45 > CEP50_NADIR and CEP90_45 > CEP90_NADIR, "CEP grows with look angle")
    ok(CEP90_NADIR > CEP50_NADIR, "CEP90 > CEP50")
    ok(abs(cep_numeric(1.0, 1.0, 0.5) - 1.1774) < 0.02, "circular CEP50 = 1.1774 sigma (closed form)")
    ok(abs(cep_numeric(1.0, 1.0, 0.9) - 2.1460) < 0.03, "circular R90 = 2.146 sigma (closed form)")
    ok(abs(cep_grubbs(1.0, 1.0) - 1.177) < 0.01, "Grubbs reduces to 1.177 sigma when circular")
    g0 = GEO_CASES[0.0]
    ok(abs(g0["grubbs"] / g0["cep50"] - 1) < 0.05, "Grubbs within 5% of the numerical CEP50 at nadir")
    ok(AGL_SIGMA_BARO > AGL_SIGMA_GNSS, "baro AGL worse than GNSS-DEM")
    # turret drag
    ok(abs(cd_cap_bare(0.5) - CD_HEMISPHERE_WALL) < 1e-12, "cap C_D reduces to the hemisphere anchor at h/D 0.5")
    ok(cd_cap_bare(0.25) < cd_cap_bare(0.5) < cd_cap_bare(0.75), "cap C_D rises with exposed height")
    ok(cd_cap_bare(0.0) == 0.0, "no exposure, no drag")
    ok(CD_TURRET_FAIRED < CD_TURRET_BARE, "fairing reduces the turret C_D")
    ok(CD_MAST_FAIRED < CD_MAST_BARE_FINITE <= pd.CD_MAST, "faired mast < finite bare <= 2-D bare")
    ok(abs(pd.CD_TURRET - CD_TURRET_L1) < 1e-12 and abs(pd.GIMBAL_D - TURRET_D_L1) < 1e-12
       and abs(pd.CD_MAST - CD_CYL_2D_SUBCRIT) < 1e-12, "layer 1's globals restored after every mission call")
    ok(abs(MISSION_L1["t"] - pd.T_ONSTATION_AVAIL) < 1e-6, "the unmodified mission reproduces pd.T_ONSTATION_AVAIL")
    # re-baseline 2: layer 1 now carries this file's N6 and bare C_D, so the
    # re-derived N6 vs pd's snapshot is CONVERGENCE — its sign is whatever the
    # numbers give. What must hold is the identity: the polar is linear in the
    # turret's C_D A, so the CD0 difference is exactly the turret-term difference.
    d_turret = (CD_TURRET_BARE * _turret_area(TURRET_D_N6) - pd.CD_TURRET * _turret_area(pd.GIMBAL_D)) / pd.S_REF
    ok(abs((MISSION_N6_BARE["CD0"] - MISSION_L1["CD0"]) - d_turret) < 1e-12,
       "CD0(N6 re-derived) - CD0(pd) is exactly the turret C_D A difference")
    ok(abs(MISSION_N6_BARE["parts"]["gimbal turret"] - MISSION_L1["parts"]["gimbal turret"] - d_turret) < 1e-12,
       "and it is carried entirely by the turret row")
    ok(MISSION_N6_BARE["CD0"] > MISSION_N6_FAIRED["CD0"], "CD0 falls with the fairing")
    ok(T_ONSTATION_N6_BARE < T_ONSTATION_N6_FAIRED, "on-station rises with the fairing")
    ok(mission_with(m=MTOW + 0.1)["t"] < T_ONSTATION_L1 < mission_with(m=MTOW - 0.1)["t"], "mass costs station time")
    ok(mission_with(CD_TURRET=pd.CD_TURRET * 1.1)["t"] < T_ONSTATION_L1, "turret drag costs station time")
    ok(CONVERGED == all(abs(a - b) <= tol for _n, a, b, _u, tol, _s in CONVERGENCE), "convergence verdict computed")
    ok(T_ONSTATION_MAST_FAIRED > T_ONSTATION_L1, "faired masts add endurance")
    ok(abs(MAST_FAIR_GAIN_H - (T_ONSTATION_MAST_FAIRED - T_ONSTATION_L1)) < 1e-12, "mast lever is the mission difference")
    ok(T_ONSTATION_ALL_FAIRED > T_ONSTATION_MAST_FAIRED, "both fairings beat one")
    ok(T_ONSTATION_ZOOM_BARE < T_ONSTATION_N6_BARE < T_ONSTATION_FIXED85_BARE, "the heavier, bigger ball costs endurance")
    # turret mass and volume
    ok(GIMBAL_MASS_ZOOM > GIMBAL_MASS_N6 > GIMBAL_MASS_FIXED85 > 0, "turret mass orders with the lens")
    ok(TURRET_D_ZOOM > TURRET_D_N6 > TURRET_D_CLASS, "ball diameter orders with the lens")
    ok(T_ONSTATION_N6_ALL_FAIRED > T_ONSTATION_N6_FAIRED > T_ONSTATION_N6_BARE, "the NIIRS-6 fit orders with the fairings")
    ok(TURRET_FIXED85["fits_class_ball"], "the folded 85 mm train fits the class ball")
    ok(abs(TURRET_D_FIXED85 - TURRET_D_CLASS) < 1e-12, "so the fixed-85 keeps the class ball")
    ok(turret_buildup(0.0, 0.0, 0.0)["D"] == TURRET_D_CLASS, "an empty train keeps the class ball")
    ok(abs(sum(r[1] for r in pd.MASS_ITEMS if r[0].startswith("gimbal")) - pd.GIMBAL_MASS) < 1e-12,
       "pd's gimbal row is pd.GIMBAL_MASS (the row the deltas are taken against)")
    # field of regard
    ok(0.5 < FOR_CLEAR_FRAC <= 1.0, f"most of the lower hemisphere is clear ({FOR_CLEAR_FRAC:.2%})")
    ok(FOR_GRID[(0.0, -90.0)] is None, "nadir is clear")
    ok(FOR_GRID[(0.0, -45.0)] is None, "forward 45 deg down is clear")
    ok(FOR_GRID[(180.0, 0.0)] is not None, "aft along the belly line is blocked by the pod")
    ok(PROP_DEPRESSION_BOTTOM < 0, "the prop disc bottom is below the turret centre's horizon")
    ok(abs(RETRACT["deficit"] - (RETRACT["need_h"] - RETRACT["local_h"])) < 1e-12
       and abs(RETRACT["need_h"] - TURRET_D_L1 - RETRACT_CLEARANCE) < 1e-12, "retract deficit = need - local depth")
    ok((RETRACT["d_pod_eq_needed"] > pd.D_POD_EQ) == (RETRACT["deficit"] > 0),
       "the pod that takes the ball is bigger than this one exactly when there is a deficit")
    # A-50: the blister
    ok(BLISTER["depth_in"] >= BLISTER["need_h"], "the blister holds the retracted ball")
    ok(BLISTER["dCD0"] > 0 and BLISTER["dt"] < 0, "the blister costs drag and station time")
    ok(0 < BLISTER["dCD0"] <= BLISTER["dCD0_whole"], "the local blister costs no more than the whole-pod bound")
    _wp = with_pd_globals(lambda: pd.drag_polar(V_GROUND, RHO_CR, MU_CR)[0], D_POD_EQ=BLISTER["D"])
    ok(abs(_wp - blister_polar_wholepod(V_GROUND, RHO_CR, MU_CR)[0]) < 1e-12,
       "the whole-pod bound IS pd.drag_polar with D_POD_EQ set to the blister section")
    ok(isinstance(TURRET_RETRACTS, bool) and (TURRET_RETRACTS is False or BLISTER["margin"] >= 0),
       "the adopted turret choice is a bool, and a retract is only adopted where it fits")
    ok(abs(TURRET_Z_CENTRE + pd.D_POD_EQ / 2 + (TURRET_EXPOSED_L1 - 0.5) * TURRET_D_L1) < 1e-12, "turret centre vs exposure")
    # salvage
    ok(NIIRS_SALVAGE_NARROW < NIIRS_EO_ID_NORDIC, "the salvage fit rates below the canonical EO")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("EO block: 3840x2160 at 2.0 um, 4.3-146 mm f/1.8-4.5, QE 0.55, 2.5 e- read, 7,000 e- well, 0.75 optics, 0.10 waves",
     "1/1.8\" 4K block-camera class figures; the pitch is fixed by the F.7E ID claim and the zoom ratio by its 34x."),
    ("MWIR: f/4 cold shield, QE 0.70, 7 Me- well, 300 e- read, 0.80 optics, 0.07 waves, half-well integration, 3.7-4.8 um less the CO2 notch",
     "cooled 640x512/15 um core class figures; the NETD is computed from them, not quoted."),
    ("15-300 mm f/4 cooled zoom: 2.5 kg, 300 mm long, 110 mm dia; 85 mm fixed: 0.25 kg, 75 mm; core 0.55 kg, 120 mm; EO block 0.15 kg",
     "Ophir SupIR-class and HOT-core class figures; no unit weighed."),
    (f"Turret build-up: shell {TURRET_SHELL_KG_PER_M2:.0f} kg/m^2, mechanism {TURRET_MECH_MASS_BASE:.2f} kg + "
     f"{TURRET_MECH_MASS_PER_KG:.2f} kg/kg on the {TURRET_D_CLASS*1000:.0f} mm / {GIMBAL_MASS_CLASS:.2f} kg class anchor (v1 layer 1), "
     f"train at {TURRET_TRAIN_FILL:.0%} of the ball, elevation {TURRET_EL_MIN:.0f}..{TURRET_EL_MAX:+.0f} deg",
     "class proportions for a 2-axis stabilised ball; a vendor quote replaces them."),
    (f"Stabilisation: airframe {BODY_RATE_RMS_ASSUMED:.1f} deg/s rms at {BODY_RATE_BW_HZ:.1f} Hz (PLACEHOLDER; `dyn` gives "
     f"{DYN_Q_RMS_DPS_CITED:.2f} / {DYN_P_RMS_DPS_CITED:.2f} deg/s, {DYN_SOURCE}), {GIMBAL_LOOP_BW_HZ:.0f} Hz loop, "
     f"{GIMBAL_JITTER_FLOOR_URAD:.0f} urad floor (band {GIMBAL_JITTER_BAND[0]:.0f}-{GIMBAL_JITTER_BAND[1]:.0f})",
     "the floor is the binding item and is a rate-table measurement (R-ISR-1)."),
    ("Atmosphere: LOWTRAN-7-class band extinction, three conditions, scale heights 1.2 / 2.0 km, Koschmieder 3.912/V",
     "band averages carry +/-30% against a line-by-line run; no MODTRAN was run."),
    (f"Solar: {E_SUN_BAND_TOA:.0f} W/m^2 in {EO_BAND_LO*1e6:.2f}-{EO_BAND_HI*1e6:.2f} um at TOA, air-mass exponential, "
     f"{SCATTER_TO_GROUND:.0%} of the scattered light reaching the ground; sun {EO_SUN_ELEV_NORDIC:.0f} deg Nordic / "
     f"{EO_SUN_ELEV_SAHEL:.0f} deg Sahel",
     "a stated irradiance model; the SNR follows it."),
    ("GIQE 4 / 5 coefficients and validity bands as published; the visible GIQE applied to the MWIR chain; the 2 K MWIR contrast",
     "no public IR GIQE exists; the MWIR NIIRS is labelled an application of the visible fit."),
    ("Johnson N50 1.0 / 4.0 / 6.4, threshold SNR 2.5, target dimensions and night dT 4-6 K, day contrast 0.15",
     "the older range method; NVESD TTP supersedes it and is not implemented."),
    ("Hoerner anchors 0.47 / 0.15 / 0.40 / 0.10, the cap interpolation, fairing 3x height, strut t/c 0.30, finite-AR factors",
     "handbook values on frontal area with a stated interpolation (R-ISR-2)."),
    ("Geolocation sigmas: GNSS 1.5 / 3.0 m, DEM 1.0, geoid 0.3, attitude 0.05 / 0.15 deg, encoder 0.02, boresight 0.03, timing 2 ms, 1 hPa",
     "tactical aided-MEMS and L1+SBAS class figures."),
    ("Supercam: 1920x1080 at 2.9 um, 4.3-129 mm, 28 mm pupil, 150 urad jitter",
     "1/2.8\" 30x block class; the gimbal has not been characterised on this programme's bench."),
    (f"Sidelap {SIDELAP:.0%}, forelap {FORELAP:.0%}, pod depth {POD_DEPTH_FRAC_AT_TURRET:.0%} of max at the turret station",
     "mapping practice and a layout proportion `loft` replaces."),
]


def main():
    geometry_report()
    coverage_report()
    niirs_report()
    atmosphere_report()
    motion_report()
    geolocation_report()
    aero_report()
    turret_mass_report()
    for_report()
    salvage_report()
    convergence_report()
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
    print("MASS DELTAS AGAINST LAYER 1 (pd.MASS_ITEMS row 'gimbal (cooled-MWIR zoom, or salvage fit)')")
    print("=" * 78)
    print(f"  the row IS the N6 since re-baseline 2 (pd.GIMBAL_MASS {GIMBAL_MASS_L1:.3f} kg, CITED from this file); deltas below")
    print(f"  are against it:")
    print(f"  night-NIIRS-6 zoom to {MWIR_F_N6*1000:.1f} mm + 4K EO turret (ADOPTED): {GIMBAL_MASS_N6:.3f} kg "
          f"({GIMBAL_MASS_DELTA_N6:+.3f} kg — convergence), ball {TURRET_D_N6*1000:.1f} mm")
    print(f"  fixed {F7E_MWIR_F*1000:.0f} mm MWIR + 4K EO turret (not taken): {GIMBAL_MASS_FIXED85:.2f} kg "
          f"({GIMBAL_MASS_DELTA_FIXED85:+.2f} kg), ball {TURRET_D_FIXED85*1000:.0f} mm")
    print(f"  {MWIR_F_ZOOM_WIDE*1000:.0f}-{MWIR_F_ZOOM_NARROW*1000:.0f} mm zoom MWIR + 4K EO turret (not taken): {GIMBAL_MASS_ZOOM:.2f} kg "
          f"({GIMBAL_MASS_DELTA_ZOOM:+.2f} kg), ball {TURRET_D_ZOOM*1000:.0f} mm")


if __name__ == "__main__":
    main()
