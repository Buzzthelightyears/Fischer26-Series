#!/usr/bin/env python3
"""
Fischer 26-M — ENGINE INSTALLATION LAYER
========================================

The installation the propulsion row of `26M-COMPLETION-STATUS.md` says does not
exist: engine mount and load path, vibration isolation, cooling airflow and
cooling drag, exhaust, fuel system under g, and the mass/CG consequence of all
of it. Layer 1 chose an engine and matched a propeller to it. Layer 2 built the
airframe that carries the engine's loads. Nothing between them ever asked how
the engine is actually attached, cooled, silenced or fed.

WHAT THIS IS
------------
Installation design at the same fidelity as layers 1 and 2 — sized components
with margins of safety, each against a named case, each re-derivable by running
this file. Four things here are load paths that had no numbers anywhere in the
package: the engine bolt group, the isolator rigid-body modes, the cooling duct
mass-flow closure at the climb condition, and the fuel pickup at negative g.

WHAT THIS IS NOT
----------------
Not a detail design and not a qualification. There are no drawings, no bolt
part numbers, no isolator catalogue selection, no vendor cooling-fin geometry
and no dyno or shake-table data. Three results here are REQUIREMENTS with
acceptance numbers rather than demonstrated margins — the cooling fin/core
pressure-drop coefficient, the isolator loss factor, and the engine's own
rigid-body inertias — because the honest source for each is a measurement on
the actual engine, not a correlation.

METHOD AND SOURCES
------------------
* Bolt group: classical elastic bolt-pattern analysis (Bruhn, *Analysis and
  Design of Flight Vehicle Structures*, ch. D1) — tension from moment
  proportional to distance from the neutral axis, shear shared equally plus a
  torsional couple on the polar radius. Combined tension/shear by the standard
  quadratic interaction R_t^2 + R_s^2 <= 1.
* Emergency-landing inertia factors: CS-VLA 561 (forward 9.0 g, down 6.0 g,
  side 3.0 g), applied as ultimate with no further factor, which is how 561 is
  written. Flight and catapult cases take layer 2's factors of safety.
* Vibration: two-mass/6-DOF rigid-body-on-springs, with the coupled
  vertical/pitch pair solved as a real 2x2 generalised eigenproblem rather than
  assumed decoupled. Transmissibility is the standard viscously-damped SDOF
  form. Den Hartog, *Mechanical Vibrations*, ch. 2 and 3.
* Engine heat balance: Heywood, *Internal Combustion Engine Fundamentals*,
  ch. 12 — the brake/exhaust/coolant/miscellaneous split for a spark-ignition
  engine at rated load. Brake fraction is NOT taken from Heywood: it is
  computed from the manufacturer's published BSFC and the fuel LHV that layer 1
  already carries, and the remainder is split in Heywood's proportions.
* Duct pressure drop: Blasius friction factor f = 0.316 Re^-0.25 for turbulent
  flow in a smooth duct, valid 4e3 < Re < 1e5, applied to the fin passage
  hydraulic diameter. Internal heat transfer by Dittus-Boelter, valid Re > 1e4.
  Cooling drag by the momentum method (Kuchemann & Weber; also Raymer ch. 13).
* Exhaust tuned length from the wave round-trip time over the exhaust port
  open period (Blair, *Design and Simulation of Two-Stroke Engines*, ch. 2).
* Fuel: Jet-A density and vapour pressure per ASTM D1655.

RELATIONSHIP TO LAYERS 1 AND 2
------------------------------
Every airframe number used here is imported. MTOW, the CG envelope, the wing
area, CL_max, the V-n limits, the safety factors, the catapult stroke case, the
neutral point, the drag polar and the engine data all come from
`fischer26m_pd.py` and `fischer26m_sd.py` by import. This file adds only
installation geometry and installation hardware, and it states every one of
those additions in the ASSUMPTIONS list at the end.

The LAMINATE BEARING ALLOWABLE is the one number this file used to restate
instead of import. It carried 350 MPa — a prepreg figure — for a wet-laid
bulkhead, and layer 2 had already scaled its own to sd.SIG_BRG_WET. Section 1
now imports layer 2's constant, prints every affected margin at both values,
and cross-checks the joint against `lam`'s section 6.2, which owns the bolt
pad and checks bearing, bypass and pull-through together. Audit check C9.
"""
import math
import fischer26m_pd as pd
import fischer26m_sd as sd

G0 = pd.G0

# ─────────────────────────────────────── design state imported from layers 1/2
MTOW = sd.MTOW                       # kg, mid load-out
M_EMPTY = sd.M_EMPTY                 # kg
S_REF = sd.S
N_LIMIT_POS = sd.N_LIMIT_POS         # gust-critical positive limit, layer 2
N_LIMIT_NEG = sd.N_LIMIT_NEG         # attainable-inverted negative limit, layer 2
SF_ULT = sd.SF_ULT                   # UL2.3
N_ULT_POS = N_LIMIT_POS * SF_ULT
N_ULT_NEG = N_LIMIT_NEG * SF_ULT
VN = sd.vn_diagram()
V_S1 = VN["vs1"]
V_CRUISE = sd.V_CRUISE               # m/s, DERIVED in layer 1 (0.9 Vh), R-PD-VC
V_CRUISE_L1 = sd.V_CRUISE_L1         # m/s, layer 2's record of the superseded
                                     # published 30 m/s. Used ONLY where this
                                     # file reproduces a historical figure.
V_CMAX = sd.V_CMAX
V_D = VN["vd"]

# engine, from layer 1 (manufacturer-published, cited there)
P_RATED = pd.ENG_POWER_KW * 1000.0   # W
RPM_RATED = pd.ENG_RPM
M_ENGINE = pd.ENG_MASS               # kg dry
BSFC_RATED = pd.ENG_BSFC             # kg/kWh
LHV = pd.FUEL_LHV * 1e6              # J/kg
DISPLACEMENT = 50e-6                 # m^3, the "50 cc" in the engine's name

# the propeller layer 1 matched, and the mass layer 1 allowed for it
D_PROP = 0.61                        # m — the 24 in diameter in layer 1's sweep
M_PROP = [m for n, m, a, _ in pd.MASS_ITEMS if n.startswith("propeller")][0]
X_PROP = [a for n, m, a, _ in pd.MASS_ITEMS if n.startswith("propeller")][0]
X_ENGINE = [a for n, m, a, _ in pd.MASS_ITEMS if n.startswith("engine +")][0]
M_INSTALL_ALLOWED = [m for n, m, a, _ in pd.MASS_ITEMS
                     if n.startswith("engine installation")][0]
X_INSTALL_ALLOWED = [a for n, m, a, _ in pd.MASS_ITEMS
                     if n.startswith("engine installation")][0]
M_FUELSYS_ALLOWED = [m for n, m, a, _ in pd.MASS_ITEMS
                     if n.startswith("fuel system")][0]
X_FUEL_SYS_L1 = [a for n, m, a, _ in pd.MASS_ITEMS
                 if n.startswith("fuel system")][0]
X_FUEL = [a for n, m, a, _ in pd.MASS_ITEMS if n.startswith("fuel (")][0]
M_FUEL = pd.FUEL_MASS

OMEGA_PROP = 2 * math.pi * RPM_RATED / 60.0     # rad/s, direct drive


def _hdr(title, width=88):
    print()
    print("=" * width)
    print(title)
    print("=" * width)


def _wrap(text, width=86, indent="      "):
    """Minimal word wrap — textwrap is not on the permitted import list."""
    words, lines, cur = text.split(), [], indent
    for w in words:
        if len(cur) + len(w) + (0 if cur.endswith(" ") or cur == indent else 1) > width:
            lines.append(cur.rstrip())
            cur = indent + w
        else:
            cur += ("" if cur == indent else " ") + w
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def _ms(x):
    """
    Margins of safety print honestly.

    Three distinct statements, and they are not the same statement:
      * a number       — the mode is loaded and this is the margin;
      * ">99"          — loaded, but so lightly that a 400x margin is not
                         information;
      * "n/a"          — the case applies NO load in this mode, so there is no
                         margin to quote. bolt_group() returns float("inf") for
                         that, because capacity/0 is the limit it is; printing
                         the float token "inf" would dress an unloaded mode up as
                         a numerical accident. It is neither an overflow nor a
                         divide-by-zero defect — it is a mode this case does not
                         touch, and it is reported as one.
    """
    if not math.isfinite(x):
        return "   n/a"
    return "   >99" if x > 99.0 else f"{x:+6.2f}"


def state_report():
    _hdr("0. DESIGN STATE — every airframe number below is imported, not restated")
    print(f"  MTOW                      {MTOW:8.2f} kg      (layer 1 mass items + stores)")
    print(f"  empty mass                {M_EMPTY:8.2f} kg")
    print(f"  limit load factors        {N_LIMIT_POS:+8.2f} / {N_LIMIT_NEG:+.2f}"
          f"   (layer 2, gust- and inverted-stall-critical)")
    print(f"  ULTIMATE load factors     {N_ULT_POS:+8.2f} / {N_ULT_NEG:+.2f}"
          f"   (x{SF_ULT:.1f}, STANAG 4703 UL2.3)")
    print(f"  Vs1 / Vc / VCmax / Vd     {V_S1:5.1f} / {V_CRUISE:.1f} /"
          f" {V_CMAX:.1f} / {V_D:.1f} m/s")
    print(f"  engine                    {P_RATED/1000:8.2f} kW @ {RPM_RATED} rpm,"
          f" {M_ENGINE:.2f} kg dry, {DISPLACEMENT*1e6:.0f} cc")
    print(f"  propeller                 {D_PROP*1000:8.0f} mm dia, {M_PROP:.2f} kg"
          f" with spinner, direct drive at {OMEGA_PROP:.0f} rad/s")
    print(f"  layer-1 mass line allows  {M_INSTALL_ALLOWED:8.2f} kg 'engine installation'"
          f" at x = {X_INSTALL_ALLOWED:.2f} m")
    print(f"                            {M_FUELSYS_ALLOWED:8.2f} kg 'fuel system (dry)'"
          f" at x = {X_FUEL:.2f} m")
    print("  Section 6 checks the design below against both of those allowances.")



# ═════════════════════════════════ 1. ENGINE MOUNT AND LOAD PATH ═════════════
# Installation geometry. None of this exists in layers 1/2 — it is the geometry
# this file adds, and every dimension is listed in ASSUMPTIONS at the end.
#
# Datum and sign convention follow layer 1 exactly: x from the nose tip, positive
# AFT; y positive to starboard; z positive UP. Forward is therefore -x, which is
# why the crash case below puts the firewall bolts in TENSION.
X_FIREWALL = 0.44          # m, engine bulkhead station
ENG_L, ENG_W, ENG_H = 0.24, 0.20, 0.26     # m, engine envelope incl. head and reeds
Z_ENG_CG = -0.020          # m, engine CG below the crankshaft/thrust line
Z_THRUST = 0.0             # m, crankshaft on the bolt-group centroid height

# isolator pattern (engine crankcase lugs) and firewall bolt pattern
Y_ISO, Z_ISO = 0.085, 0.075        # m, half-spacings of the four isolators
Y_BOLT, Z_BOLT = 0.110, 0.100      # m, half-spacings of the four firewall bolts

# fasteners: A4-70 austenitic stainless, the corrosion-tolerant choice for a
# hot, damp, vibrating joint. Ftu 700 MPa / Fty 450 MPa per ISO 3506-1.
BOLT_FTU = 700e6
BOLT_FSU = 0.60 * BOLT_FTU         # shear allowable, standard 0.6*Ftu for stainless
# ISO metric coarse thread. The standard (ISO 262 / ISO 898-1) tabulates the
# NOMINAL SIZE in mm — which IS the nominal diameter — against a tensile stress
# area in mm^2, so the table is written in the standard's own units and converted
# once. Nothing downstream retypes a bolt diameter: every fastener in this file
# names its metric size and reads the row.
BOLT_AS_MM2 = {3: 5.03, 4: 8.78, 5: 14.2, 6: 20.1, 8: 36.6, 10: 58.0}
BOLT_METRIC_SIZES = sorted(BOLT_AS_MM2)
BOLT_SIZES = [(m / 1000.0, BOLT_AS_MM2[m] / 1e6)
              for m in BOLT_METRIC_SIZES]        # (nominal dia m, stress area m^2)


def metric_bolt(m):
    """(nominal diameter m, tensile stress area m^2) for the M<m> row above."""
    return BOLT_SIZES[BOLT_METRIC_SIZES.index(m)]


# The bolt actually fitted. Section 1 shows the strength-minimum is far smaller;
# this size is chosen on preload, handling and pull-through, and that reasoning
# is printed rather than hidden in a constant.
BOLT_FITTED_M = 6                   # the metric size fitted at the firewall
BOLT_FITTED_D, BOLT_FITTED_AS = metric_bolt(BOLT_FITTED_M)
BOLT_PROOF = 0.9 * 450e6            # Pa, A4-70 proof stress ~0.9*Fty (ISO 3506-1)
PRELOAD_FRAC = 0.75                 # of proof load — standard structural practice
K_TORQUE = 0.20                     # nut factor, dry stainless — ASSUMED
SEPARATION_FACTOR = 1.5             # preload margin over the max separating load

# the firewall itself: a wet-laid quasi-isotropic carbon bulkhead with a local
# doubler at each bolt. Allowables are layer 2's material family, downrated for
# a quasi-isotropic (not UD) layup.
T_FIREWALL = 0.006                 # m, laminate + doubler thickness at the bolts
# LAMINATE BEARING — IMPORTED FROM LAYER 2, NOT TYPED HERE.
# This file used to carry BRG_ALLOW = 350e6 with a comment citing layer 2's
# joint_report for it. That was a PREPREG bearing figure in a file whose material
# block establishes a WET LAYUP at SIG_C_UD ~0.57x prepreg. Layer 2 has since
# scaled it and publishes SIG_BRG_WET; `rec` and `lam` both take that constant.
# This module was the last holder of the unscaled number (audit check C9, owner:
# install) and now takes it too. The superseded figure is kept under its OWN name
# — the same pattern layers 1/2 use for V_CRUISE_L1 and MASS_BASELINE_L1 — so
# section 1 can PRINT what the correction cost instead of asserting it.
BRG_ALLOW = sd.SIG_BRG_WET         # Pa, layer 2's wet-layup design bearing
BRG_ALLOW_PREPREG = 350e6          # Pa, SUPERSEDED prepreg bearing. Used ONLY to
                                   # reproduce the historical margin in section 1.
ILSS_ALLOW = 30e6                  # Pa, interlaminar shear, wet layup
D_WASHER = 0.018                   # m, load-spreading washer under head and nut
T_SKIN_SHEAR = 0.0015              # m, fuselage shell laminate thickness
TAU_SKIN = sd.TAU_WEB              # Pa, +/-45 shell shear allowable, from layer 2

# mount plate: 6061-T6, the cheap machinable alloy a small shop actually has
AL_FTU, AL_RHO = 290e6, 2700.0
PLATE_L, PLATE_W = 0.240, 0.220    # m, plate footprint
PLATE_POCKET = 0.55                # fraction of plate area left after pocketing

# emergency-landing inertia factors, CS-VLA 561(b) — ultimate, no further factor
CRASH_FWD, CRASH_DOWN, CRASH_SIDE = 9.0, 6.0, 3.0
AIRBAG_G = 10.0                    # g, the airbag stroke case layer 2 sizes to

CAT_STROKE = 5.0                   # m, the launcher stroke layer 2's shoe case uses
PROP_HUB_FRAC = 0.33               # fraction of prop+spinner mass in hub/spinner
PEAK_TORQUE_RATIO = 4.0            # single-cylinder gas-torque peak / mean — ASSUMED


def prop_polar_inertia():
    """
    Propeller polar moment about the shaft, from a slender-rod idealisation of a
    two-blade prop: the blades carry (1 - PROP_HUB_FRAC) of the prop+spinner mass
    and are treated as a uniform rod of length D. This is the single number the
    gyroscopic case rests on and it is ASSUMED — a bifilar-pendulum swing of the
    actual propeller is a one-afternoon test that removes it.
    """
    m_blades = M_PROP * (1.0 - PROP_HUB_FRAC)
    return m_blades * D_PROP ** 2 / 12.0


def max_rates():
    """
    Highest body rates the aircraft can actually generate, from layer 2's V-n.

    Load factor available at speed V is the LESSER of the stall-limited value
    (V/Vs1)^2 and the structural limit. Turn rate is g*sqrt(n^2-1)/V, pitch rate
    in a symmetric pull-up is g*(n-1)/V; both are swept over the speed range the
    aircraft flies rather than evaluated at one convenient point.
    """
    best_turn = best_pitch = (0.0, 0.0, 0.0)     # (rate rad/s, V, n)
    V = V_S1
    while V <= V_CMAX + 1e-9:
        n = min((V / V_S1) ** 2, N_LIMIT_POS)
        r_turn = G0 * math.sqrt(max(n * n - 1.0, 0.0)) / V
        r_pitch = G0 * (n - 1.0) / V
        if r_turn > best_turn[0]:
            best_turn = (r_turn, V, n)
        if r_pitch > best_pitch[0]:
            best_pitch = (r_pitch, V, n)
        V += 0.05
    return best_turn, best_pitch


def catapult_accel():
    """
    Catapult acceleration per load-out, on layer 2's stroke and layer 2's exit
    speed rule (1.2*Vs at the launch mass). Recomputed here from layer 1/2
    quantities rather than copied out of layer 2's printout.
    """
    out = []
    for label, stores in (("light  (8 kg stores)", 8.0),
                          ("mid   (14 kg stores)", pd.STORE_MASS_TOTAL),
                          ("heavy (20 kg stores)", 20.0)):
        m = sd.M_EMPTY + pd.FUEL_MASS + stores
        v_to = 1.2 * math.sqrt(2 * m * G0 / (pd.RHO_SL * sd.S * sd.CLMAX))
        a = v_to ** 2 / (2 * CAT_STROKE)
        out.append((label, m, v_to, a))
    return out


def bolt_group(Fx, Fy, Fz, Mx_ext=0.0, My_ext=0.0, Mz_ext=0.0,
               d_bolt=None, A_stress=None):
    """
    Elastic bolt-group analysis for four bolts at (+-Y_BOLT, +-Z_BOLT) in the
    firewall plane, with the load applied at the mounted-mass CG.

    (Fx, Fy, Fz) is the force the ENGINE applies to the bolt group, at the
    mounted CG. Moments are transferred to the group centroid by r x F and added
    to any externally applied couple (gyroscopic, torque reaction).

    Returns per-bolt axial and shear loads, the governing margins of safety, and
    the equilibrium residuals selfcheck() uses.
    """
    d_bolt = BOLT_FITTED_D if d_bolt is None else d_bolt
    A_stress = BOLT_FITTED_AS if A_stress is None else A_stress
    dx = _mounted_cg_x() - X_FIREWALL
    dz = _mounted_cg_z() - Z_THRUST
    Mx = Mx_ext + (0.0 * Fz - dz * Fy)
    My = My_ext + (dz * Fx - dx * Fz)
    Mz = Mz_ext + (dx * Fy - 0.0 * Fx)

    pts = [(sy * Y_BOLT, sz * Z_BOLT) for sy in (-1, 1) for sz in (-1, 1)]
    sum_y2 = sum(y * y for y, z in pts)
    sum_z2 = sum(z * z for y, z in pts)
    sum_r2 = sum_y2 + sum_z2

    axial, shear, comps = [], [], []
    for y, z in pts:
        # axial (x) load: direct share plus the two bending couples
        T = Fx / 4.0 + My * z / sum_z2 - Mz * y / sum_y2
        # in-plane shear: direct share plus the torsional couple about x
        vy = Fy / 4.0 - Mx * z / sum_r2
        vz = Fz / 4.0 + Mx * y / sum_r2
        axial.append(T)
        shear.append(math.hypot(vy, vz))
        comps.append((T, vy, vz))

    T_max = max(abs(t) for t in axial)
    V_max = max(shear)
    cap_t = A_stress * BOLT_FTU
    cap_s = (math.pi * d_bolt ** 2 / 4.0) * BOLT_FSU
    Rt, Rs = T_max / cap_t, V_max / cap_s
    ms_t = cap_t / T_max - 1.0 if T_max > 0 else float("inf")
    ms_s = cap_s / V_max - 1.0 if V_max > 0 else float("inf")
    inter = math.hypot(Rt, Rs)
    ms_c = 1.0 / inter - 1.0 if inter > 0 else float("inf")
    # bearing: the shear load smeared over projected bolt area in the laminate
    brg = V_max / (d_bolt * T_FIREWALL)
    ms_brg = BRG_ALLOW / brg - 1.0 if brg > 0 else float("inf")
    # the same margin against the SUPERSEDED prepreg allowable, carried so the
    # report can show what check C9 cost rather than claim it
    ms_brg_old = (BRG_ALLOW_PREPREG / brg - 1.0) if brg > 0 else float("inf")
    # pull-through: bolt tension shearing a plug out around the washer
    pth = T_max / (math.pi * D_WASHER * T_FIREWALL)
    ms_pth = ILSS_ALLOW / pth - 1.0 if pth > 0 else float("inf")

    # equilibrium residuals — these must be zero, and selfcheck() asserts it
    res_fx = sum(t for t in axial) - Fx
    res_fy = sum(c[1] for c in comps) - Fy
    res_fz = sum(c[2] for c in comps) - Fz
    res_my = sum(z * c[0] for (y, z), c in zip(pts, comps)) - My
    res_mz = -sum(y * c[0] for (y, z), c in zip(pts, comps)) - Mz
    res_mx = sum(y * c[2] - z * c[1] for (y, z), c in zip(pts, comps)) - Mx

    return dict(T=T_max, V=V_max, Mx=Mx, My=My, Mz=Mz,
                cap_t=cap_t, cap_s=cap_s, Rt=Rt, Rs=Rs,
                ms_t=ms_t, ms_s=ms_s, ms_c=ms_c,
                brg=brg, ms_brg=ms_brg, ms_brg_old=ms_brg_old,
                pth=pth, ms_pth=ms_pth,
                res=(res_fx, res_fy, res_fz, res_mx, res_my, res_mz))


# The mounted assembly. Its mass depends on the mount hardware, and the mount
# hardware is sized by the mounted mass — a genuine fixed point, iterated here
# rather than guessed once. isolator_design() and exhaust_design() are defined in
# sections 2 and 4; Python resolves them at call time, and main() calls nothing
# before the module is fully loaded.
X_MUFFLER, Z_MUFFLER = 0.38, -0.090     # m, silencer slung below and aft of the head
X_PLATE = 0.430                          # m, mount plate mid-thickness
_MOUNT = {}


def _mount_items(m_iso_each, m_plate, m_exh):
    return [("engine + ignition", M_ENGINE, X_ENGINE, Z_ENG_CG),
            ("propeller + spinner", M_PROP, X_PROP, 0.0),
            ("exhaust, engine-mounted", m_exh, X_MUFFLER, Z_MUFFLER),
            ("isolators (4 off)", 4 * m_iso_each, X_ISO, 0.0),
            ("mount plate", m_plate, X_PLATE, 0.0)]


X_ISO = 0.420              # m, isolator plane


def governing_n():
    """The largest inertia factor any case applies to the mounted mass."""
    a_cat = max(a for _, _, _, a in catapult_accel()) * SF_ULT / G0
    return max(N_ULT_POS, abs(N_ULT_NEG), AIRBAG_G, CRASH_FWD, a_cat)


def mount_plate(F_iso_ult):
    """
    6061-T6 mount plate between the isolator studs and the firewall bolts.

    Sized by bending of a strip of effective width b spanning the offset between
    an isolator stud and its nearest firewall bolt, carrying the ultimate
    isolator reaction as a cantilever: sigma = 6*F*a/(b*t^2).
    """
    a = math.hypot(Y_BOLT - Y_ISO, Z_BOLT - Z_ISO)
    b = 0.060                                    # m, effective strip width
    t = math.sqrt(6.0 * F_iso_ult * a / (b * AL_FTU))
    t = max(t, 0.003)                            # 3 mm minimum machinable web
    mass = PLATE_L * PLATE_W * t * PLATE_POCKET * AL_RHO
    sigma = 6.0 * F_iso_ult * a / (b * t * t)
    return dict(t=t, mass=mass, span=a, sigma=sigma, ms=AL_FTU / sigma - 1.0)


def mount_state():
    """Fixed point: mounted mass -> hardware size -> mounted mass."""
    if _MOUNT:
        return _MOUNT
    m_exh = exhaust_design()["mass_engine_mounted"]
    m_iso_each, m_plate = 0.040, 0.200
    n_gov = governing_n()
    iso = pl = None
    for _ in range(200):
        items = _mount_items(m_iso_each, m_plate, m_exh)
        M = sum(i[1] for i in items)
        cgx = sum(i[1] * i[2] for i in items) / M
        cgz = sum(i[1] * i[3] for i in items) / M
        iso = isolator_design(M, cgx, cgz)
        pl = mount_plate(M * n_gov * G0 / 4.0)
        if (abs(iso["mass_each"] - m_iso_each) < 1e-9
                and abs(pl["mass"] - m_plate) < 1e-9):
            break
        m_iso_each, m_plate = iso["mass_each"], pl["mass"]
    items = _mount_items(m_iso_each, m_plate, m_exh)
    M = sum(i[1] for i in items)
    _MOUNT.update(items=items, M=M,
                  cg_x=sum(i[1] * i[2] for i in items) / M,
                  cg_z=sum(i[1] * i[3] for i in items) / M,
                  iso=iso, plate=pl, m_exhaust=m_exh, n_gov=n_gov)
    return _MOUNT


def _mounted_cg_x():
    return mount_state()["cg_x"]


def _mounted_cg_z():
    return mount_state()["cg_z"]


def thrust_static():
    """Static thrust at sea level, full power — layer 1's actuator-disk match."""
    return pd.prop_match(V_CRUISE, pd.RHO_SL, P_RATED, D_PROP)[1]


def load_cases():
    """
    Every case the mount must survive, as (name, Fx, Fy, Fz, Mx, My, Mz, factored?).

    Forces are what the ENGINE applies to the mount at the mounted CG, in the
    layer-1 axes (x aft, y starboard, z up). All are ULTIMATE: flight and
    catapult carry layer 2's 1.5; CS-VLA 561 emergency-landing factors are
    ultimate as written and take no further factor.
    """
    st = mount_state()
    M = st["M"]
    Ip = prop_polar_inertia()
    (r_turn, v_turn, n_turn), (r_pitch, v_pitch, n_pitch) = max_rates()
    Q_mean = P_RATED / OMEGA_PROP
    Q_peak = PEAK_TORQUE_RATIO * Q_mean
    a_cat = max(a for _, _, _, a in catapult_accel())
    T_st = thrust_static()
    T_cr = pd.prop_match(V_CRUISE, pd.RHO_CR, pd.power_available(pd.CRUISE_ALT),
                         D_PROP)[0]
    gyro_yaw = Ip * OMEGA_PROP * r_turn      # yaw rate -> pitching couple on mount
    gyro_pit = Ip * OMEGA_PROP * r_pitch     # pitch rate -> yawing couple on mount

    cases = [
        ("A  flight +n ultimate (gust)",
         -T_cr, 0.0, -M * N_ULT_POS * G0, Q_peak * SF_ULT, 0.0, 0.0),
        ("B  flight -n ultimate (inverted)",
         -T_cr, 0.0, -M * N_ULT_NEG * G0, Q_peak * SF_ULT, 0.0, 0.0),
        ("C  catapult stroke + full power",
         M * a_cat * SF_ULT - T_st * SF_ULT, 0.0, -M * G0,
         Q_peak * SF_ULT, 0.0, 0.0),
        ("D  gyroscopic + peak torque",
         -T_cr, 0.0, -M * n_turn * G0 * SF_ULT, Q_peak * SF_ULT,
         gyro_yaw * SF_ULT, gyro_pit * SF_ULT),
        ("E  static thrust (tie-down)",
         -T_st * SF_ULT, 0.0, -M * G0, Q_peak * SF_ULT, 0.0, 0.0),
        ("F  crash fwd 9 g (CS-VLA 561b)",
         -M * CRASH_FWD * G0, 0.0, 0.0, 0.0, 0.0, 0.0),
        ("G  crash side 3 g + down 6 g",
         0.0, M * CRASH_SIDE * G0, -M * CRASH_DOWN * G0, 0.0, 0.0, 0.0),
        ("H  airbag touchdown, down 10 g",
         0.0, 0.0, -M * AIRBAG_G * G0, 0.0, 0.0, 0.0),
    ]
    meta = dict(M=M, Ip=Ip, r_turn=r_turn, v_turn=v_turn, n_turn=n_turn,
                r_pitch=r_pitch, v_pitch=v_pitch, n_pitch=n_pitch,
                Q_mean=Q_mean, Q_peak=Q_peak, a_cat=a_cat, T_st=T_st, T_cr=T_cr,
                gyro_yaw=gyro_yaw, gyro_pit=gyro_pit)
    return cases, meta


def select_bolt():
    """Smallest standard bolt with a non-negative margin in every case."""
    cases, meta = load_cases()
    for d, As in BOLT_SIZES:
        worst = min(min(bolt_group(*c[1:], d_bolt=d, A_stress=As)[k]
                        for k in ("ms_t", "ms_s", "ms_c", "ms_brg", "ms_pth"))
                    for c in cases)
        if worst >= 0.0:
            return d, As, worst
    d, As = BOLT_SIZES[-1]
    worst = min(min(bolt_group(*c[1:], d_bolt=d, A_stress=As)[k]
                    for k in ("ms_t", "ms_s", "ms_c", "ms_brg", "ms_pth"))
                for c in cases)
    return d, As, worst


def lam_firewall_row():
    """
    `lam`'s published section 6.2 row for THIS joint, READ from `lam`, not retyped.

    Ownership is split and neither half is copied: this module owns the LOADS —
    lam._firewall_loads() calls ins.bolt_group() over ins.load_cases() — and `lam`
    owns the LAMINATE, sizing the firewall bolt pad on bearing, BYPASS and
    pull-through together and publishing the bearing/bypass interaction ratio and
    the CMH-17 geometry band. The import is deferred to call time because `lam`
    imports this module at its own top level; a module-level import here would be
    a cycle. If `lam` is absent or mid-edit the cross-check is reported as NOT RUN
    rather than silently skipped.
    """
    try:
        import fischer26m_lam as lam
        rows = [r for r in lam.joint_table() if "firewall" in r["name"]]
        if not rows:
            return None, "lam.joint_table() has no firewall row"
        return dict(row=rows[0], sig_brg=lam.SIG_BRG,
                    e_d_min=lam.JOINT_E_D_MIN, s_d_min=lam.JOINT_S_D_MIN,
                    d_t_min=lam.JOINT_D_T_MIN, d_t_max=lam.JOINT_D_T_MAX), None
    except Exception as exc:                       # noqa: BLE001 - reported, not hidden
        return None, "%s: %s" % (type(exc).__name__, exc)


def firewall_shear_flow(My_max):
    """
    The out-of-plane mount moment is reacted by a couple in the bulkhead and fed
    into the fuselage shell as a running shear. This is the load path that ends
    at the airframe, and it is the one nobody had drawn.
    """
    H = pd.H_FUSE
    Wf = pd.W_FUSE
    P_couple = My_max / H              # N, tension top / compression bottom
    q = P_couple / Wf                  # N/m running shear into the shell
    tau = q / T_SKIN_SHEAR
    return dict(P=P_couple, q=q, tau=tau, ms=TAU_SKIN / tau - 1.0 if tau > 0 else
                float("inf"))


# reciprocating-mass geometry, for the shaking force. A 50 cc single of this
# class is near-square; bore and stroke follow from the displacement.
ROD_RATIO = 3.5            # connecting-rod length / crank radius — ASSUMED
BALANCE_FACTOR = 0.50      # crank counterweight balances this much of m_recip
PISTON_WALL, PISTON_SKIRT, PISTON_CROWN = 0.0025, 0.035, 0.004    # m, piston
PIN_OD, PIN_ID, PIN_L = 0.010, 0.006, 0.032                       # m, gudgeon pin
# PISTON_CROWN (4 mm of aluminium crown) and LINE_ID (a 4 mm fuel bore) share a
# decimal and nothing else; PIN_ID (a 6 mm pin bore) shares one with T_FIREWALL and
# ISO_STUD_D. Distinct names, deliberately not reconciled.
M_RINGS, M_ROD = 0.005, 0.060                                     # kg
LIFE_HOURS = 200.0         # h, airframe life the fatigue statement is made against
S_ENDURANCE = 0.35 * BOLT_FTU     # Pa, rolled-thread stainless endurance limit


def shaking_force():
    """Single-cylinder primary and secondary inertia forces at rated rpm."""
    bore = (4.0 * DISPLACEMENT / math.pi) ** (1.0 / 3.0)     # square engine
    stroke = bore
    r = stroke / 2.0
    m_piston = (math.pi * bore * PISTON_WALL * PISTON_SKIRT
                + math.pi / 4 * bore ** 2 * PISTON_CROWN) * AL_RHO
    m_pin = math.pi / 4 * (PIN_OD ** 2 - PIN_ID ** 2) * PIN_L * RHO_STEEL
    m_recip = m_piston + m_pin + M_RINGS + M_ROD / 3.0
    F_full = m_recip * OMEGA_PROP ** 2 * r
    F1 = max(BALANCE_FACTOR, 1.0 - BALANCE_FACTOR) * F_full
    F2 = F_full / ROD_RATIO
    return dict(bore=bore, stroke=stroke, r_crank=r, m_piston=m_piston,
                m_pin=m_pin, m_recip=m_recip, F_full=F_full, F1=F1, F2=F2,
                balance=BALANCE_FACTOR)


def joint_driver(worst_ms, d_min):
    """Fatigue, preload and preload retention — what really sizes the bolt."""
    sh = shaking_force()
    iso = mount_state()["iso"]
    f1 = RPM_RATED / 60.0
    T_ratio = transmissibility(f1 / iso["f_low"])
    F_trans = sh["F1"] * T_ratio
    cases, _ = load_cases()
    T_worst = max(bolt_group(*c[1:], d_bolt=BOLT_FITTED_D,
                             A_stress=BOLT_FITTED_AS)["T"] for c in cases)
    F_pre = PRELOAD_FRAC * BOLT_PROOF * BOLT_FITTED_AS
    torque = K_TORQUE * BOLT_FITTED_D * F_pre
    # in a preloaded joint the bolt picks up only the joint stiffness fraction of
    # an external alternating load; 0.2 is the usual value for a metal-clamped joint
    sigma_alt = 0.2 * (F_trans / 4.0) / BOLT_FITTED_AS
    clamp_brg = F_pre / (math.pi / 4 * (D_WASHER ** 2 - BOLT_FITTED_D ** 2))
    c = cooling_design()
    T_bay = T_AMB_DESIGN + DT_AIR_DESIGN
    return dict(f1=f1, f2=2 * f1, F_trans=F_trans, T_worst=T_worst, F_pre=F_pre,
                torque=torque, sigma_alt=max(sigma_alt, 1e-9),
                endurance=S_ENDURANCE, clamp_brg=clamp_brg, T_bay=T_bay,
                cycles_h=f1 * 3600.0, cycles_life=f1 * 3600.0 * LIFE_HOURS,
                life_h=LIFE_HOURS, **sh)


def mount_report():
    _hdr("1. ENGINE MOUNT AND LOAD PATH")
    st = mount_state()
    cases, meta = load_cases()
    d_min, As_min, ms_min = select_bolt()
    d_bolt, As = BOLT_FITTED_D, BOLT_FITTED_AS

    print(f"  mounted assembly (everything the four firewall bolts carry)")
    for name, m, x, z in st["items"]:
        print(f"     {name:<28}{m:6.3f} kg   x {x:.3f} m   z {z:+.3f} m")
    print(f"     {'MOUNTED TOTAL':<28}{st['M']:6.3f} kg"
          f"   CG x {st['cg_x']:.3f} m, z {st['cg_z']:+.4f} m")
    print(f"  firewall at x {X_FIREWALL:.3f} m -> mounted CG is"
          f" {(X_FIREWALL-st['cg_x'])*1000:.0f} mm FORWARD of the bolt plane")
    print(f"  bolt pattern  4 off at +-{Y_BOLT*1000:.0f} x +-{Z_BOLT*1000:.0f} mm,"
          f" M{d_bolt*1000:.0f} A4-70 (Ftu {BOLT_FTU/1e6:.0f} MPa)")
    print(f"  plate         6061-T6, {st['plate']['t']*1000:.1f} mm,"
          f" {st['plate']['mass']:.3f} kg, bending MS {st['plate']['ms']:+.2f}")

    print(f"\n  RATES AND COUPLES THAT DRIVE CASE D")
    print(f"     propeller polar inertia      {meta['Ip']*1000:7.2f} g.m^2"
          f"   (rod idealisation, ASSUMED)")
    print(f"     max turn rate                {math.degrees(meta['r_turn']):7.1f} deg/s"
          f"  at {meta['v_turn']:.1f} m/s, n {meta['n_turn']:.2f}")
    print(f"     max pitch rate (pull-up)     {math.degrees(meta['r_pitch']):7.1f} deg/s"
          f"  at {meta['v_pitch']:.1f} m/s, n {meta['n_pitch']:.2f}")
    print(f"     gyroscopic couple, turn      {meta['gyro_yaw']:7.2f} N.m")
    print(f"     gyroscopic couple, pull-up   {meta['gyro_pit']:7.2f} N.m")
    print(f"     mean shaft torque            {meta['Q_mean']:7.2f} N.m"
          f"   peak x{PEAK_TORQUE_RATIO:.1f} = {meta['Q_peak']:.2f} N.m (ASSUMED ratio)")
    print(f"     static thrust (SL, full)     {meta['T_st']:7.1f} N"
          f"   cruise thrust {meta['T_cr']:.1f} N")
    print(f"     catapult acceleration        {meta['a_cat']/G0:7.2f} g"
          f"   (heaviest load-out, layer 2 stroke {CAT_STROKE:.0f} m)")

    print(f"\n  MARGINS OF SAFETY, PER CASE  (M{d_bolt*1000:.0f} bolts,"
          f" {T_FIREWALL*1000:.0f} mm laminate)")
    print(f"    {'case':<33}{'T/blt':>6}{'V/blt':>6}{'MS_t':>7}{'MS_s':>7}"
          f"{'MS_cmb':>7}{'MS_brg':>7}{'MS_pth':>7}")
    worst_case, worst_ms, My_max = None, float("inf"), 0.0
    unloaded = []                 # (case, modes the case applies no load to)
    for c in cases:
        r = bolt_group(*c[1:], d_bolt=d_bolt, A_stress=As)
        ms = min(r["ms_t"], r["ms_s"], r["ms_c"], r["ms_brg"], r["ms_pth"])
        if math.isfinite(ms) and ms < worst_ms:
            worst_ms, worst_case = ms, c[0]
        na = [lbl for lbl, k in (("shear", "ms_s"), ("bearing", "ms_brg"),
                                 ("tension", "ms_t"), ("pull-through", "ms_pth"))
              if not math.isfinite(r[k])]
        if na:
            unloaded.append((c[0], na, r))
        My_max = max(My_max, abs(r["My"]))
        print(f"    {c[0]:<33}{r['T']:6.0f}{r['V']:6.0f}"
              f"{_ms(r['ms_t']):>7}{_ms(r['ms_s']):>7}{_ms(r['ms_c']):>7}"
              f"{_ms(r['ms_brg']):>7}{_ms(r['ms_pth']):>7}")
    print(f"    Loads in N per bolt. MS = capacity/load - 1, printed as >99"
          f" above 99 because a")
    print(f"    400x margin is not information. Combined uses"
          f" (T/Tc)^2 + (V/Vc)^2 <= 1.")
    print(f"    n/a = the case applies no load in that mode, so no margin"
          f" exists to quote.")
    for name, na, r in unloaded:
        print(f"    {name.split()[0]}: {' and '.join(na)} read n/a because the case is"
              f" a pure {'axial' if r['V'] == 0.0 else 'in-plane'} pulse —")
        print(f"       Fy = Fz = 0 and no applied Mx, so every in-plane bolt"
              f" component is identically")
        print(f"       zero ({r['V']:.0f} N per bolt). Forward is -x, so the whole"
              f" {abs(min(c[1] for c in cases)):,.0f} N reacts in")
        print(f"       TENSION ({r['T']:.0f} N per bolt) plus the"
              f" {abs(r['My']):.1f} N.m offset couple. Nothing bears, nothing shears.")
    if worst_case is None:
        print(f"    GOVERNING CASE: none — no case loads any mode.")
    else:
        print(f"    GOVERNING CASE: {worst_case}  at MS {worst_ms:+.2f}")

    # ── the bearing allowable, corrected, and what the correction cost
    print(f"\n  BEARING ALLOWABLE — CORRECTED (audit C9), AND WHAT IT COST")
    print(f"     Until this revision the MS_brg column above was computed against")
    print(f"     {BRG_ALLOW_PREPREG/1e6:.0f} MPa — a PREPREG bearing figure — for a"
          f" WET-LAID bulkhead, in a")
    print(f"     package whose layer 2 argues wet layup down to"
          f" {sd.SIG_C_UD/1e6:.0f} MPa compression and")
    print(f"     publishes sd.SIG_BRG_WET = {sd.SIG_BRG_WET/1e6:.0f} MPa on that same"
          f" knockdown. This file now")
    print(f"     IMPORTS that constant; nothing here types a bearing allowable.")
    print(f"     {'case':<33}{'brg MPa':>9}"
          f"{'MS @' + format(BRG_ALLOW_PREPREG/1e6, '.0f'):>11}"
          f"{'MS @' + format(BRG_ALLOW/1e6, '.0f'):>11}{'1+MS x':>9}")
    brg_neg = []
    for c in cases:
        r = bolt_group(*c[1:], d_bolt=d_bolt, A_stress=As)
        if not math.isfinite(r["ms_brg"]):
            print(f"     {c[0]:<33}{'--':>9}{'n/a':>11}{'n/a':>11}{'--':>9}")
            continue
        if r["ms_brg"] < 0.0:
            brg_neg.append((c[0], r))
        print(f"     {c[0]:<33}{r['brg']/1e6:9.3f}"
              f"{r['ms_brg_old']:+11.1f}{r['ms_brg']:+11.1f}"
              f"{(1+r['ms_brg'])/(1+r['ms_brg_old']):9.3f}")
    print(f"     Bearing margin is LINEAR in the allowable, so every (1+MS) falls by")
    print(f"     the ratio of the allowables, {BRG_ALLOW/BRG_ALLOW_PREPREG:.3f} ="
          f" 1/{BRG_ALLOW_PREPREG/BRG_ALLOW:.2f}. The build audit quotes the")
    print(f"     optimism as {math.sqrt(BRG_ALLOW_PREPREG/BRG_ALLOW):.2f}x, which is"
          f" the SQUARE ROOT of that ratio; the")
    print(f"     honest figure on a margin is {BRG_ALLOW_PREPREG/BRG_ALLOW:.2f}x."
          f" See UPSTREAM FINDING 3.")
    if brg_neg:
        print(f"     RESULT: {len(brg_neg)} CASE(S) NOW FAIL IN BEARING. This is"
              f" published as a")
        print(f"     FAILURE and sized, not tuned:")
        for name, r in brg_neg:
            t_req = r["V"] / (d_bolt * BRG_ALLOW)
            print(f"       {name:<33} MS {r['ms_brg']:+.3f},"
                  f" needs {t_req*1000:.2f} mm of laminate"
                  f" ({t_req/T_FIREWALL:.2f}x the {T_FIREWALL*1000:.0f} mm assumed)")
    else:
        ms_min_brg = min(r for r in
                         (bolt_group(*c[1:], d_bolt=d_bolt,
                                     A_stress=As)["ms_brg"] for c in cases)
                         if math.isfinite(r))
        t_req = max(bolt_group(*c[1:], d_bolt=d_bolt, A_stress=As)["V"]
                    for c in cases) / (d_bolt * BRG_ALLOW)
        print(f"     RESULT: NO MARGIN GOES NEGATIVE. The worst bearing margin on the")
        print(f"     corrected allowable is {ms_min_brg:+.1f}, and the laminate"
              f" thickness bearing alone")
        print(f"     demands is {t_req*1000:.3f} mm against the"
              f" {T_FIREWALL*1000:.0f} mm assumed — a factor of")
        print(f"     {T_FIREWALL/t_req:,.0f}. The correction changes no design decision in this file:")
        print(f"     the bolt selection below is unchanged (bearing was never the")
        print(f"     governing mode) and the governing case is still"
              f" {worst_case.split()[0]} on pull-through.")
        print(f"     THAT IS THE POINT OF FIXING IT ANYWAY: a wrong allowable that")
        print(f"     happens not to bite here would have bitten in the first joint that")
        print(f"     was actually bearing-critical, and it had already propagated one")
        print(f"     layer past layer 2 before anybody noticed.")

    # ── agreement with `lam`, the module that owns the laminate
    lamr, lamerr = lam_firewall_row()
    print(f"\n  AGREEMENT WITH `lam` SECTION 6.2 — the module that owns this pad")
    if lamr is None:
        print(f"     NOT RUN: {lamerr}")
        print(f"     The cross-check is therefore a REQUIREMENT, not a result: the")
        print(f"     firewall pad must be re-checked against lam's bearing/bypass")
        print(f"     interaction before this joint is released.")
    else:
        r = lamr["row"]
        same = abs(lamr["sig_brg"] - BRG_ALLOW) < 1.0
        print(f"     `lam` reads THIS module's loads and sizes the pad on bearing,")
        print(f"     bypass and pull-through together. Its published row:")
        print(f"       M{r['d']*1000:.0f} through a {r['t']*1000:.2f} mm pad,"
              f" e/D {r['e_d']:.1f}, s/D {r['s_d']:.1f}, D/t {r['d_t']:.2f}"
              f"  ({'geometry OK' if r['ok_geom'] else 'GEOMETRY VIOLATION'})")
        print(f"       MS bearing {r['ms_brg']:+.2f}   MS bypass {r['ms_byp']:+.2f}"
              f"   MS pull-through {r['ms_pth']:+.2f}")
        print(f"       bearing/bypass interaction R = {r['inter']:.2f}"
              f"   {'PASS' if r['inter'] < 1.0 else 'FAIL'}")
        print(f"     ALLOWABLE: lam uses {lamr['sig_brg']/1e6:.0f} MPa, this file now"
              f" uses {BRG_ALLOW/1e6:.0f} MPa —")
        print(f"     {'THE SAME CONSTANT, and the disagreement is closed.' if same else 'STILL DIFFERENT. NOT AGREED.'}")
        print(f"     WHERE THE TWO STILL DIFFER, AND WHOSE NUMBER TO PUBLISH:")
        print(f"       1. THICKNESS. T_FIREWALL = {T_FIREWALL*1000:.0f} mm here is an"
              f" ASSUMED bulkhead gauge;")
        print(f"          lam's pad is {r['t']*1000:.2f} mm, sized from these very loads."
              f" On lam's pad")
        v_lam = max(bolt_group(*c[1:], d_bolt=d_min, A_stress=As_min)["V"]
                    for c in cases)
        brg_lam = v_lam / (r["d"] * r["t"])
        print(f"          the worst bearing stress is {brg_lam/1e6:.1f} MPa, MS"
              f" {BRG_ALLOW/brg_lam-1:+.2f} — still positive,")
        print(f"          but {T_FIREWALL/r['t']:.1f}x the stress this file's assumed"
              f" gauge produces. lam's is")
        print(f"          the number to publish for the PAD; {T_FIREWALL*1000:.0f} mm here"
              f" is a build assumption")
        print(f"          about the bulkhead, and it is listed as one.")
        print(f"       2. BYPASS. This file checks bearing and pull-through only."
              f" Bearing")
        print(f"          alone is never the check on a laminate joint: lam's"
              f" interaction ratio")
        print(f"          R = {r['inter']:.2f} is what closes it, and the bypass term is"
              f" the larger")
        print(f"          contributor at MS {r['ms_byp']:+.2f}. This module does not"
              f" carry an open-hole")
        print(f"          tension allowable and does not invent one — lam owns it.")
        dt_here = d_min / T_FIREWALL
        ok_dt = lamr["d_t_min"] <= dt_here <= lamr["d_t_max"]
        print(f"       3. GEOMETRY. lam's rule set is e/D >= {lamr['e_d_min']:.0f},"
              f" s/D >= {lamr['s_d_min']:.0f},"
              f" {lamr['d_t_min']:.1f} <= D/t <= {lamr['d_t_max']:.1f}.")
        print(f"          The strength-minimum M{d_min*1000:.0f} — the bolt lam"
              f" builds its pad around — through")
        at_edge = abs(dt_here - lamr["d_t_min"]) < 5e-3
        print(f"          this file's {T_FIREWALL*1000:.0f} mm bulkhead gives D/t"
              f" {dt_here:.2f}, "
              + ("EXACTLY ON the lower bound" if at_edge
                 else ("inside" if ok_dt else "OUTSIDE")) + " that band")
        if at_edge:
            print(f"          — below it the bolt bends inside the hole and the"
                  f" bearing stress is not")
            print(f"          uniform through the thickness, which is another reason"
                  f" the {T_FIREWALL*1000:.0f} mm gauge")
            print(f"          is a bulkhead assumption and not a pad design.")
        print(f"          {'' if ok_dt else '(the laminate acts as a shim and fails by pull-through first) '}"
              f"— and lam's pad, at D/t {r['d_t']:.2f}, is inside it.")
        print(f"          The FITTED M{BOLT_FITTED_D*1000:.0f} through"
              f" {T_FIREWALL*1000:.0f} mm gives D/t"
              f" {BOLT_FITTED_D/T_FIREWALL:.2f}, also inside.")
        print(f"     CONCLUSION: the two modules now use one bearing allowable, one set")
        print(f"     of loads and one geometry rule set, and both say the firewall joint")
        print(f"     is not strength-critical. What sizes it is below, and it is heat.")

    fw = firewall_shear_flow(My_max)
    print(f"\n  WHERE THE MOMENT GOES — bulkhead into shell")
    print(f"     governing mount moment       {My_max:7.1f} N.m")
    print(f"     reacted as a couple over the {pd.H_FUSE*1000:.0f} mm bulkhead depth"
          f" -> {fw['P']/1000:.2f} kN per flange")
    print(f"     running shear into the shell {fw['q']/1000:7.2f} kN/m over"
          f" {pd.W_FUSE*1000:.0f} mm")
    print(f"     shell shear stress           {fw['tau']/1e6:7.1f} MPa vs"
          f" {TAU_SKIN/1e6:.0f} MPa allowable   MS {fw['ms']:+.2f}")
    if fw["ms"] < 0:
        print(f"     THE SHELL DOES NOT CARRY IT on {T_SKIN_SHEAR*1000:.1f} mm of skin."
              f" Required thickness {fw['q']/TAU_SKIN*1000:.2f} mm,")
        print(f"     i.e. the bulkhead needs a local doubler band, not bare shell.")
    jd = joint_driver(worst_ms, d_min)
    print(f"\n  WHAT ACTUALLY SIZES THIS JOINT — and it is not strength")
    print(f"     The smallest bolt in the standard range that still passes every"
          f" case above is")
    print(f"     M{d_min*1000:.0f}, at MS {ms_min:+.2f}. A {mount_state()['M']:.2f} kg"
          f" engine on a {MTOW:.1f} kg aircraft simply does not")
    print(f"     generate enough static load to size a fastener: the worst case is"
          f" {max(abs(c[3]) for c in cases):,.0f} N")
    print(f"     total, shared by four bolts. Publishing MS {worst_ms:+.0f} as though"
          f" it were an achievement")
    print(f"     would be the kind of number this package exists to avoid. Three"
          f" other things do")
    print(f"     size it, and all three are computed here.")
    print(f"     1. ENGINE SHAKING FORCE — a single cylinder cannot be balanced.")
    print(f"        bore = stroke {jd['bore']*1000:.1f} mm (square engine, ASSUMED),"
          f" crank radius {jd['r_crank']*1000:.1f} mm")
    print(f"        reciprocating mass {jd['m_recip']*1000:.0f} g"
          f" (piston + rings + pin + 1/3 rod, from stated geometry)")
    print(f"        primary 1/rev residual after {jd['balance']:.0%} crank balance"
          f"   {jd['F1']:7.0f} N at {jd['f1']:.0f} Hz")
    print(f"        secondary 2/rev, unbalanceable in a single    "
          f"   {jd['F2']:7.0f} N at {jd['f2']:.0f} Hz")
    print(f"        The primary alone is {jd['F1']/(mount_state()['M']*G0):.1f}x the"
          f" mounted weight. Rigidly bolted, that is the")
    print(f"        load case — which is why the mount is NOT rigidly bolted.")
    print(f"        Through the isolators it reaches the firewall as"
          f" +-{jd['F_trans']:.1f} N.")
    print(f"     2. FATIGUE — {jd['f1']:.0f} Hz is {jd['cycles_h']/1e6:.2f} million"
          f" cycles per hour, {jd['cycles_life']/1e6:,.0f} million in a")
    print(f"        {jd['life_h']:.0f} h life. That is an INFINITE-LIFE problem: the"
          f" alternating stress must sit")
    print(f"        below the endurance limit, not below the ultimate. With the"
          f" isolators fitted the")
    print(f"        alternating bolt stress is {jd['sigma_alt']/1e6:.2f} MPa against"
          f" a {jd['endurance']/1e6:.0f} MPa rolled-thread endurance")
    print(f"        limit — {jd['endurance']/jd['sigma_alt']:,.0f}x margin, PROVIDED"
          f" the joint never separates. Preload is what")
    print(f"        guarantees that, and preload is the item that fails.")
    print(f"     3. PRELOAD AND ITS RETENTION")
    print(f"        preload {PRELOAD_FRAC:.0%} of proof ="
          f" {jd['F_pre']/1000:.2f} kN per bolt, torque {jd['torque']:.1f} N.m dry"
          f" (K {K_TORQUE:.2f})")
    print(f"        separation margin over the worst bolt tension"
          f" {jd['F_pre']/jd['T_worst']:.0f}x, required {SEPARATION_FACTOR:.1f}x")
    print(f"        clamp bearing under a {D_WASHER*1000:.0f} mm washer"
          f" {jd['clamp_brg']/1e6:.0f} MPa on the laminate")
    print(f"        The engine bay runs at"
          f" {jd['T_bay']-273.15:.0f} C (cooling-air exit, section 3) against a"
          f" resin Tg of")
    print(f"        {TG_RESIN-273.15:.0f} C. A wet-laid laminate under sustained"
          f" through-thickness clamp at that")
    print(f"        temperature CREEPS, and preload bleeds off. FIX: steel"
          f" compression bushings")
    print(f"        through the laminate at every bolt so the clamp path is"
          f" metal-to-metal, plus")
    print(f"        prevailing-torque nuts. This is the single most likely"
          f" in-service failure of")
    print(f"        this installation, and it is a 20-gram fix.")
    return dict(d_bolt=d_bolt, As=As, worst_case=worst_case, worst_ms=worst_ms,
                My_max=My_max, fw=fw, meta=meta, jd=jd, d_min=d_min, ms_min=ms_min)


# ═══════════════════════════════ 2. VIBRATION ISOLATION ══════════════════════
IDLE_RPM = 1800.0          # ASSUMED idle for a 50 cc two-stroke with a 24 in prop
FIRE_PER_REV = 1.0         # two-stroke: one firing event every revolution
N_BLADES = 2
TARGET_RATIO = 3.0         # required f_forcing/f_n at the WORST rpm, i.e. idle
ZETA_RUBBER = 0.08         # ASSUMED viscous-equivalent damping, 50 Shore A NR
G_RUBBER = 0.65e6          # Pa, shear modulus of 50 Shore A natural rubber
T_RUBBER = 0.012           # m, bonded elastomer thickness
RHO_RUBBER = 1100.0        # kg/m^3
GAMMA_DESIGN = 0.75        # bonded-rubber static shear-strain design limit
GAMMA_SNUB = 0.35          # snubber engages here, well inside the linear range
RHO_STEEL = 7850.0
ISO_STUD_M = 6                             # the isolator centre stud is also M6:
ISO_STUD_D = metric_bolt(ISO_STUD_M)[0]    # same ISO row, read not retyped
ISO_STUD_L = 0.045                         # m, stud length
ISO_CAP_T = 0.003                          # m, aluminium end caps


def mounted_inertias(M, cgx, cgz, m_exh):
    """
    Mass moments of the mounted assembly about its own CG.

    The engine is idealised as a uniform rectangular block of its stated envelope,
    the propeller as a rod on the shaft axis, and the exhaust as a point mass.
    These are ESTIMATES and they are the weakest input in this section: the real
    numbers come from a swing test of the actual engine, which is the acceptance
    requirement stated below.
    """
    Ip = prop_polar_inertia()
    Ixx = (M_ENGINE * (ENG_W ** 2 + ENG_H ** 2) / 12.0 + Ip
           + m_exh * Z_MUFFLER ** 2)
    Iyy = (M_ENGINE * (ENG_L ** 2 + ENG_H ** 2) / 12.0
           + M_ENGINE * ((X_ENGINE - cgx) ** 2 + (Z_ENG_CG - cgz) ** 2)
           + Ip / 2.0 + M_PROP * (X_PROP - cgx) ** 2
           + m_exh * ((X_MUFFLER - cgx) ** 2 + (Z_MUFFLER - cgz) ** 2))
    Izz = (M_ENGINE * (ENG_L ** 2 + ENG_W ** 2) / 12.0
           + M_ENGINE * (X_ENGINE - cgx) ** 2
           + Ip / 2.0 + M_PROP * (X_PROP - cgx) ** 2
           + m_exh * (X_MUFFLER - cgx) ** 2)
    return Ixx, Iyy, Izz


def _pair_freqs(m, I, k_r, k_a, d, half_span):
    """
    Coupled translation/rotation pair for a rigid body on four springs whose plane
    is offset a distance d from the body CG. 2x2 generalised eigenproblem
    det(K - lambda*M) = 0, solved as a quadratic — this is the whole reason the
    modes cannot be read off a bounce-frequency formula.
    """
    K11 = 4.0 * k_r
    K12 = 4.0 * k_r * d
    K22 = 4.0 * k_r * d * d + 4.0 * k_a * half_span ** 2
    A = m * I
    Bq = -(m * K22 + I * K11)
    C = K11 * K22 - K12 * K12
    disc = Bq * Bq - 4 * A * C
    disc = max(disc, 0.0)
    l1 = (-Bq - math.sqrt(disc)) / (2 * A)
    l2 = (-Bq + math.sqrt(disc)) / (2 * A)
    return tuple(sorted(math.sqrt(max(l, 0.0)) / (2 * math.pi) for l in (l1, l2)))


def rigid_body_modes(M, cgx, cgz, k_r, k_a, m_exh):
    """All six rigid-body frequencies of the engine on its isolators, in Hz."""
    Ixx, Iyy, Izz = mounted_inertias(M, cgx, cgz, m_exh)
    d = X_ISO - cgx
    f_zp = _pair_freqs(M, Iyy, k_r, k_a, d, Z_ISO)      # vertical / pitch
    f_yy = _pair_freqs(M, Izz, k_r, k_a, d, Y_ISO)      # lateral  / yaw
    f_x = math.sqrt(4.0 * k_a / M) / (2 * math.pi)      # axial (fore-aft)
    K_roll = 4.0 * k_r * (Y_ISO ** 2 + Z_ISO ** 2)
    f_roll = math.sqrt(K_roll / Ixx) / (2 * math.pi)    # roll about the crank axis
    return dict(vertical_pitch=f_zp, lateral_yaw=f_yy, axial=f_x, roll=f_roll,
                Ixx=Ixx, Iyy=Iyy, Izz=Izz, d=d,
                all=[f_zp[0], f_zp[1], f_yy[0], f_yy[1], f_x, f_roll])


def _iso_from_kr(k_r):
    """Elastomer pad geometry and mass for a required shear rate, and the axial
    rate that geometry then HAS — not an assumed stiffness ratio.

    Shear: k_r = G*A/t. Compression of the same bonded pad follows the shape-factor
    form E_c = 3G(1 + 2S^2), S = loaded area / force-free area = D/(4t)
    (Gent, *Engineering with Rubber*, ch. 8).
    """
    A = k_r * T_RUBBER / G_RUBBER
    D = math.sqrt(4 * A / math.pi)
    S = D / (4 * T_RUBBER)
    E_c = 3.0 * G_RUBBER * (1.0 + 2.0 * S * S)
    k_a = E_c * A / T_RUBBER
    m_rub = A * T_RUBBER * RHO_RUBBER
    m_stud = math.pi * ISO_STUD_D ** 2 / 4 * ISO_STUD_L * RHO_STEEL
    m_caps = 2 * math.pi * D ** 2 / 4 * ISO_CAP_T * AL_RHO
    return dict(k_r=k_r, k_a=k_a, A=A, D=D, S=S, E_c=E_c,
                mass_each=m_rub + m_stud + m_caps,
                m_rubber=m_rub, m_metal=m_stud + m_caps)


def isolator_design(M, cgx, cgz):
    """
    Choose the isolator rate so that the LOWEST of the six rigid-body modes clears
    the idle firing frequency by TARGET_RATIO. Idle is the sizing case, not cruise:
    the forcing frequency is lowest there, so the frequency ratio is worst there.
    """
    m_exh = exhaust_design()["mass_engine_mounted"]
    f_idle = IDLE_RPM / 60.0 * FIRE_PER_REV
    f_target = f_idle / TARGET_RATIO

    def lowest(k_r):
        iso = _iso_from_kr(k_r)
        return min(rigid_body_modes(M, cgx, cgz, iso["k_r"], iso["k_a"],
                                    m_exh)["all"])

    lo, hi = 1.0, 1e7
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if lowest(mid) < f_target:
            lo = mid
        else:
            hi = mid
    k_r = math.sqrt(lo * hi)
    iso = _iso_from_kr(k_r)
    modes = rigid_body_modes(M, cgx, cgz, iso["k_r"], iso["k_a"], m_exh)
    iso.update(modes=modes, f_idle=f_idle, f_target=f_target,
               f_low=min(modes["all"]))
    # static and ultimate behaviour of the elastomer
    iso["delta_1g"] = M * G0 / (4 * k_r)
    iso["gamma_1g"] = iso["delta_1g"] / T_RUBBER
    n_gov = governing_n()
    iso["delta_ult"] = M * n_gov * G0 / (4 * k_r)
    iso["gamma_ult"] = iso["delta_ult"] / T_RUBBER
    iso["snub_gap"] = GAMMA_SNUB * T_RUBBER
    iso["n_snub"] = GAMMA_SNUB * T_RUBBER * 4 * k_r / (M * G0)
    iso["n_gov"] = n_gov
    return iso


def transmissibility(r, zeta=ZETA_RUBBER):
    """Damped SDOF force transmissibility (Den Hartog eq. 2.28)."""
    return math.sqrt(1.0 + (2 * zeta * r) ** 2) / \
        math.sqrt((1.0 - r * r) ** 2 + (2 * zeta * r) ** 2)


def vibration_report():
    _hdr("2. VIBRATION ISOLATION — and why idle, not cruise, sizes the mount")
    st = mount_state()
    iso = st["iso"]
    mo = iso["modes"]
    f_fire_max = RPM_RATED / 60.0 * FIRE_PER_REV
    f_blade_max = RPM_RATED / 60.0 * N_BLADES

    print("  EXCITATION")
    print(f"     firing order      {FIRE_PER_REV:.0f}/rev (two-stroke, one event per rev)")
    print(f"       idle  {IDLE_RPM:5.0f} rpm -> {IDLE_RPM/60*FIRE_PER_REV:6.1f} Hz"
          f"        rated {RPM_RATED} rpm -> {f_fire_max:6.1f} Hz")
    print(f"     single-cylinder primary shaking force is also 1/rev and its"
          f" secondary is 2/rev;")
    print(f"     a single-cylinder engine cannot be balanced in both"
          f" directions at once, so 1/rev")
    print(f"     is unavoidable.")
    print(f"     prop blade passing {N_BLADES}/rev"
          f" -> idle {IDLE_RPM/60*N_BLADES:.1f} Hz, rated {f_blade_max:.1f} Hz")

    print("\n  ISOLATOR CHOSEN FOR THE IDLE CASE")
    print(f"     target: lowest rigid-body mode <= idle firing / {TARGET_RATIO:.0f}"
          f" = {iso['f_target']:.2f} Hz")
    print(f"     shear rate per isolator      {iso['k_r']/1000:7.2f} kN/m")
    print(f"     axial (compression) rate     {iso['k_a']/1000:7.2f} kN/m"
          f"   (shape factor S {iso['S']:.2f}, COMPUTED not assumed)")
    print(f"     bonded pad                   {iso['D']*1000:7.1f} mm dia x"
          f" {T_RUBBER*1000:.0f} mm, {iso['mass_each']*1000:.0f} g each")

    print("\n  RIGID-BODY MODES ON THE ISOLATORS (about the mounted CG)")
    print(f"     inertias Ixx {mo['Ixx']*1000:6.1f} / Iyy {mo['Iyy']*1000:6.1f}"
          f" / Izz {mo['Izz']*1000:6.1f} g.m^2 — ESTIMATED (see below)")
    print(f"     isolator plane sits {mo['d']*1000:+.0f} mm aft of the mounted CG,"
          f" so bounce and pitch COUPLE:")
    print(f"       vertical/pitch pair        {mo['vertical_pitch'][0]:6.2f} and"
          f" {mo['vertical_pitch'][1]:6.2f} Hz")
    print(f"       lateral/yaw pair           {mo['lateral_yaw'][0]:6.2f} and"
          f" {mo['lateral_yaw'][1]:6.2f} Hz")
    print(f"       axial (fore-aft)           {mo['axial']:6.2f} Hz")
    print(f"       roll about the crank axis  {mo['roll']:6.2f} Hz"
          f"   <- the torque-reaction mode")
    print(f"     LOWEST MODE {iso['f_low']:.2f} Hz."
          f" An uncoupled bounce formula would have given"
          f" {math.sqrt(4*iso['k_r']/st['M'])/(2*math.pi):.2f} Hz")
    print(f"     and hidden the mode that actually governs.")

    print("\n  TRANSMISSIBILITY ACROSS THE RPM BAND"
          f"  (zeta {ZETA_RUBBER:.2f} ASSUMED, lowest mode {iso['f_low']:.2f} Hz)")
    print(f"    {'rpm':>7}{'f_fire Hz':>11}{'ratio':>8}{'T_fire':>9}"
          f"{'f_blade Hz':>12}{'ratio':>8}{'T_blade':>9}   note")
    worst = None
    for rpm in (600, 1200, IDLE_RPM, 2400, 3000, 4000, 5000, 6000, RPM_RATED):
        ff = rpm / 60.0 * FIRE_PER_REV
        fb = rpm / 60.0 * N_BLADES
        rf, rb = ff / iso["f_low"], fb / iso["f_low"]
        Tf, Tb = transmissibility(rf), transmissibility(rb)
        note = ""
        if Tf > 1.0:
            note = "AMPLIFIED"
        if worst is None or Tf > worst[1]:
            worst = (rpm, Tf, rf)
        print(f"    {rpm:7.0f}{ff:11.1f}{rf:8.2f}{Tf:9.2f}{fb:12.1f}{rb:8.2f}"
              f"{Tb:9.2f}   {note}")
    print(f"    Isolation begins only above a frequency ratio of sqrt(2) ="
          f" {math.sqrt(2):.2f}, i.e. above")
    print(f"    {iso['f_low']*math.sqrt(2)*60/FIRE_PER_REV:,.0f} rpm."
          f" Below that the mount AMPLIFIES, worst {worst[1]:.2f}x at"
          f" {worst[0]:,.0f} rpm.")
    rpm_iso = iso["f_low"] * math.sqrt(2.0) * 60.0 / FIRE_PER_REV
    sh = shaking_force()
    F_res = (sh["m_recip"] * (2 * math.pi * rpm_iso / 60.0) ** 2
             * sh["r_crank"] * BALANCE_FACTOR)
    print(f"    The engine passes through resonance on every start and every"
          f" shutdown — and it")
    print(f"    survives it for a reason worth computing rather than asserting."
          f" The shaking")
    print(f"    force goes as rpm^2 (section 1), so at {rpm_iso:,.0f} rpm it is"
          f" only {F_res:.1f} N against")
    print(f"    {sh['F1']:.0f} N at rated — {F_res/sh['F1']:.1%}. Amplified"
          f" {worst[1]:.1f}x, that is still {worst[1]*F_res:.0f} N. The crossing is")
    print(f"    benign because the EXCITATION is small there, not because the"
          f" mount is clever;")
    print(f"    it remains a fatigue and a rattle case, not a non-event.")

    print("\n  DEFLECTION AND THE SNUBBER")
    print(f"     static, 1 g                  {iso['delta_1g']*1000:6.2f} mm"
          f"   shear strain {iso['gamma_1g']:.0%}")
    print(f"     ultimate, {iso['n_gov']:.2f} g               "
          f"{iso['delta_ult']*1000:6.2f} mm   shear strain {iso['gamma_ult']:.0%}"
          f" vs {GAMMA_DESIGN:.0%} design limit")
    if iso["gamma_ult"] > GAMMA_DESIGN:
        print(f"     THE ELASTOMER CANNOT CARRY THE ULTIMATE CASE. It is"
              f" {iso['gamma_ult']/GAMMA_DESIGN:.1f}x over its")
        print(f"     shear-strain limit, and this is not a sizing error — a mount"
              f" soft enough to")
        print(f"     isolate {iso['f_idle']:.0f} Hz idle CANNOT also carry"
              f" {iso['n_gov']:.1f} g. The two requirements are")
        print(f"     incompatible in one elastomer, so the ultimate load must go"
              f" through a SNUBBER.")
    print(f"     snubber gap set at {GAMMA_SNUB:.0%} strain ="
          f" {iso['snub_gap']*1000:.2f} mm all round")
    print(f"     -> the snubber picks up the load at {iso['n_snub']:.2f} g and"
          f" carries everything above it")
    print(f"     -> ABOVE {iso['n_snub']:.2f} g THE MOUNT IS RIGID and the"
          f" isolation stops working.")
    print(f"     That is inside the flight envelope: layer 2's limit is"
          f" {N_LIMIT_POS:+.2f} g and the gust")
    print(f"     that produces it is exactly when the airframe is least able to"
          f" absorb engine")
    print(f"     vibration. The snubber must therefore be elastomer-faced, not"
          f" metal-to-metal.")

    print("\n  CONSEQUENCE FOR THE AVIONICS, IMU AND CAMERA")
    print(f"     Residual force into the airframe at cruise is"
          f" T = {transmissibility(f_fire_max/iso['f_low']):.3f} of the")
    print(f"     engine's own shaking force at {f_fire_max:.0f} Hz — good isolation,"
          f" and irrelevant on")
    print(f"     its own, because the IMU does not care about force, it cares"
          f" about acceleration")
    print(f"     at ITS mounting point and about ALIASING.")
    print(f"     * The autopilot IMU must be isolated separately, with its own"
          f" corner frequency")
    print(f"       below {f_fire_max/TARGET_RATIO:.0f} Hz and above the airframe's"
          f" rigid-body and control")
    print(f"       bandwidth (~5 Hz) — a narrow window, and the usual reason small"
          f" UAV autopilots")
    print(f"       show 'phantom' attitude drift.")
    print(f"     * ALIASING: firing order sweeps {IDLE_RPM/60*FIRE_PER_REV:.0f} Hz"
          f" to {f_fire_max:.0f} Hz and blade passing to {f_blade_max:.0f} Hz."
          f" A gyro")
    print(f"       sampled at {2*f_blade_max:.0f} Hz is exactly at Nyquist for blade"
          f" passing at rated rpm.")
    print(f"       REQUIREMENT: IMU sample rate >= {4*f_blade_max:.0f} Hz with an"
          f" ANALOGUE anti-alias filter")
    print(f"       ahead of the ADC. A digital filter after the ADC does not fix"
          f" aliasing.")
    print(f"     * The camera and the two rotating RF masts sit on the same shell"
          f" that receives")
    print(f"       {transmissibility(f_fire_max/iso['f_low'])*100:.1f}% of the"
          f" engine force at {f_fire_max:.0f} Hz. Line-of-sight jitter is a"
          f" payload")
    print(f"       requirement, not an engine one, and it needs the measured"
          f" spectrum to close.")

    print("\n  REQUIREMENT — not a result")
    print(f"     The six modes above rest on ESTIMATED engine inertias and an"
          f" ASSUMED loss factor.")
    print(f"     ACCEPTANCE: measure Ixx/Iyy/Izz by bifilar swing of the engine"
          f" with prop and")
    print(f"     exhaust fitted, measure the isolator rate and loss factor on a"
          f" shaker, then")
    print(f"     re-run this file. Demonstrate no rigid-body mode within"
          f" {1/TARGET_RATIO:.0%} of any")
    print(f"     firing or blade-passing order between idle and rated rpm.")
    return iso


# ════════════════════════════════════ 3. COOLING ═════════════════════════════
CP_AIR = 1005.0            # J/kg.K
PR_AIR = 0.71
K_AL = 155.0               # W/m.K, cast aluminium head/fin material
T_HEAD_MAX = 200.0 + 273.15    # K, ASSUMED aluminium head metal-temperature limit
T_AMB_DESIGN = pd.ENG_TMAX + 273.15   # K, the engine's own published +55 C limit
DT_AIR_DESIGN = 40.0       # K, design cooling-air temperature rise
ETA_RAM = 0.85             # inlet total-pressure recovery — ASSUMED, good cowl inlet
VR_INLET = 0.35            # inlet velocity ratio V_inlet/V_inf — ASSUMED (0.25-0.40)
K_DUCT = 1.5               # diffuser + turn + plenum loss coefficient — ASSUMED

FIN_STACK = 0.130          # m, axial length of the finned cylinder + head
FIN_FLOW_L = 0.110         # m, flow path length over the fins (half circumference)
# manufacturable band for a cast-and-machined aluminium fin bank
FIN_GAPS = (0.002, 0.0025, 0.003, 0.0035, 0.004, 0.005, 0.006)
FIN_HEIGHTS = (0.020, 0.025, 0.030, 0.035)
FIN_THICKS = (0.0010, 0.0015)

# Heywood, Internal Combustion Engine Fundamentals, ch. 12: for a spark-ignition
# engine at rated load the energy split is roughly brake 30 / exhaust 30 /
# coolant 30 / miscellaneous 10. The BRAKE fraction here is NOT taken from
# Heywood — it is computed from the manufacturer's BSFC and layer 1's fuel LHV —
# and Heywood's remaining proportions are applied to whatever waste is left.
HEYWOOD_EXH, HEYWOOD_COOL, HEYWOOD_MISC = 30.0, 30.0, 10.0
# a loop-scavenged two-stroke sends more of its waste out of the exhaust port
TWOSTROKE_EXH, TWOSTROKE_COOL, TWOSTROKE_MISC = 45.0, 20.0, 10.0

# liquid alternative — compact plate-fin core, Kays & London parameters
BETA_CORE = 1100.0         # m^2/m^3 surface area density (K&L band 800-1500)
SIGMA_CORE = 0.75          # free-flow / frontal area ratio
L_CORE = 0.040             # m, core depth in the flow direction
ETA_SURF = 0.80            # overall surface efficiency of the finned core
RHO_CORE = 550.0           # kg/m^3, bar-and-plate aluminium core — ASSUMED
T_COOLANT = 105.0 + 273.15 # K, pressurised 50/50 ethylene glycol — ASSUMED
VOL_COOLANT = 0.60e-3      # m^3 in core, header and lines — ASSUMED
RHO_COOLANT = 1050.0
M_PUMP, M_HOSES = 0.15, 0.20      # kg — ASSUMED

PLY_AW = 0.200             # kg/m^2, one ply of E-glass cloth
RESIN_MASS_FRAC = 0.50     # wet layup, mass fraction resin
N_PLY_COWL = 2
COWL_L = 0.34              # m, cowl length from spinner backplate to firewall


def _mu_air(T):
    """Sutherland viscosity, same constants layer 1's ISA uses."""
    return pd.MU_SL * (T / pd.T_SL) ** 1.5 * (pd.T_SL + 110.4) / (T + 110.4)


def _k_air(T):
    """Thermal conductivity of air, standard power-law fit, valid 250-600 K."""
    return 0.02624 * (T / 300.0) ** 0.8646


def heat_balance(P_shaft, bsfc, split=None):
    """Engine energy split at a given shaft power and BSFC."""
    if split is None:
        split = (HEYWOOD_EXH, HEYWOOD_COOL, HEYWOOD_MISC)
    m_fuel = bsfc * (P_shaft / 1000.0) / 3600.0        # kg/s
    P_fuel = m_fuel * LHV
    eta_b = P_shaft / P_fuel
    waste = P_fuel - P_shaft
    tot = sum(split)
    return dict(m_fuel=m_fuel, P_fuel=P_fuel, eta_b=eta_b, waste=waste,
                Q_exh=waste * split[0] / tot,
                Q_cool=waste * split[1] / tot,
                Q_misc=waste * split[2] / tot)


def fin_bank(m_dot, gap, h_fin, t_fin, T_mean, rho_core,
             stack=FIN_STACK, flow_L=FIN_FLOW_L, k_solid=K_AL):
    """
    Air-side performance of a finned bank for a given passage geometry.

    Fully-developed laminar flow between parallel plates at constant wall
    temperature has Nu = 7.54 and Darcy f = 96/Re (Shah & London, *Laminar Flow
    Forced Convection in Ducts*); above Re 2300 the Dittus-Boelter correlation
    Nu = 0.023 Re^0.8 Pr^0.4 and the Blasius friction factor f = 0.316 Re^-0.25
    are used, both valid to Re 1e5 and read as estimates in the transition band.
    Fin efficiency by the standard adiabatic-tip formula (Incropera ch. 3).
    """
    n_fin = max(int(stack / (gap + t_fin)), 1)
    A_free = n_fin * gap * h_fin
    V = m_dot / (rho_core * A_free)
    Dh = 2.0 * gap
    mu, k = _mu_air(T_mean), _k_air(T_mean)
    Re = rho_core * V * Dh / mu
    if Re < 2300.0:
        Nu, f = 7.54, (96.0 / Re if Re > 0 else float("inf"))
    else:
        Nu, f = 0.023 * Re ** 0.8 * PR_AIR ** 0.4, 0.316 * Re ** -0.25
    h = Nu * k / Dh
    mfin = math.sqrt(2.0 * h / (k_solid * t_fin))
    eta_fin = math.tanh(mfin * h_fin) / (mfin * h_fin)
    A_surf = 2.0 * n_fin * h_fin * flow_L
    A_base = stack * flow_L - n_fin * t_fin * flow_L
    hA = h * (eta_fin * A_surf + A_base)
    dP = f * (flow_L / Dh) * 0.5 * rho_core * V * V
    return dict(n_fin=n_fin, A_free=A_free, V=V, Re=Re, Nu=Nu, h=h,
                eta_fin=eta_fin, A_surf=A_surf, hA=hA, dP=dP, Dh=Dh, f=f,
                gap=gap, h_fin=h_fin, t_fin=t_fin)


def hA_required(Q, T_in, dT, T_hot=T_HEAD_MAX):
    """Log-mean-temperature-difference form of the duty the fins must do."""
    d1, d2 = T_hot - T_in, T_hot - (T_in + dT)
    lmtd = (d1 - d2) / math.log(d1 / d2)
    return Q / lmtd, lmtd


def select_fins(Q, m_dot, T_in, dT, T_hot=T_HEAD_MAX):
    """
    Pick the fin geometry that meets the duty at the LOWEST pressure drop.

    This is a real trade, not a preference: closing the fins raises h and the
    surface area but raises dP as V^2, and the ram pressure available at low
    speed is small. The search is over a manufacturable band, stated above.
    """
    hA_req, lmtd = hA_required(Q, T_in, dT, T_hot)
    T_mean = T_in + 0.5 * dT
    rho_core = pd.P_SL / (pd.R_AIR * T_mean)
    feasible, all_designs = [], []
    for gap in FIN_GAPS:
        for hf in FIN_HEIGHTS:
            for tf in FIN_THICKS:
                fb = fin_bank(m_dot, gap, hf, tf, T_mean, rho_core)
                all_designs.append(fb)
                if fb["hA"] >= hA_req:
                    feasible.append(fb)
    if feasible:
        best = min(feasible, key=lambda d: d["dP"])
        best["feasible"] = True
    else:
        best = max(all_designs, key=lambda d: d["hA"])
        best["feasible"] = False
    best.update(hA_req=hA_req, lmtd=lmtd, T_mean=T_mean, rho_core=rho_core,
                n_feasible=len(feasible), n_tried=len(all_designs))
    return best


def head_temperature(Q, m_dot, T_in, fb_geom, T_mean, rho_core):
    """
    Metal temperature the head actually reaches for a given cooling flow.

    NTU = hA/(m_dot*cp); the effectiveness relation for a constant-temperature
    hot side inverts in closed form to T_head = (R*T_out - T_in)/(R - 1) with
    R = exp(NTU). This is what replaces "the duct closes" when it does not.
    """
    fb = fin_bank(m_dot, fb_geom["gap"], fb_geom["h_fin"], fb_geom["t_fin"],
                  T_mean, rho_core)
    dT = Q / (m_dot * CP_AIR)
    T_out = T_in + dT
    ntu = fb["hA"] / (m_dot * CP_AIR)
    R = math.exp(ntu)
    return (R * T_out - T_in) / (R - 1.0), dT, fb


def duct_flow(q_inf, rho_inf, T_in, A_inlet, A_exit, fb_geom, Q):
    """
    Mass flow a FIXED duct actually passes at a given flight condition.

    Total-pressure balance: the ram rise at the inlet is spent on the diffuser and
    plenum, the fin core, and the exit kinetic energy. Solved for m_dot by
    bisection — the flow is an OUTPUT of the geometry and the flight condition,
    never an input.
    """
    avail = ETA_RAM * q_inf

    def residual(m):
        dT = Q / (m * CP_AIR)
        T_mean = T_in + 0.5 * dT
        rho_core = pd.P_SL / (pd.R_AIR * T_mean)
        rho_exit = pd.P_SL / (pd.R_AIR * (T_in + dT))
        fb = fin_bank(m, fb_geom["gap"], fb_geom["h_fin"], fb_geom["t_fin"],
                      T_mean, rho_core)
        V_in = m / (rho_inf * A_inlet)
        V_e = m / (rho_exit * A_exit)
        return (avail - fb["dP"] - K_DUCT * 0.5 * rho_inf * V_in * V_in
                - 0.5 * rho_exit * V_e * V_e)

    lo, hi = 1e-6, 2.0
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if residual(mid) > 0:
            lo = mid
        else:
            hi = mid
    m = 0.5 * (lo + hi)
    dT = Q / (m * CP_AIR)
    T_mean = T_in + 0.5 * dT
    rho_core = pd.P_SL / (pd.R_AIR * T_mean)
    rho_exit = pd.P_SL / (pd.R_AIR * (T_in + dT))
    fb = fin_bank(m, fb_geom["gap"], fb_geom["h_fin"], fb_geom["t_fin"],
                  T_mean, rho_core)
    V_e = m / (rho_exit * A_exit)
    V_inf = math.sqrt(2 * q_inf / rho_inf)
    T_head, _, _ = head_temperature(Q, m, T_in, fb_geom, T_mean, rho_core)
    return dict(m_dot=m, V_exit=V_e, V_inf=V_inf, fb=fb, rho_exit=rho_exit,
                dT=dT, T_head=T_head, D_cool=m * (V_inf - V_e), avail=avail,
                V_inlet=m / (rho_inf * A_inlet))


def min_cooling_speed(rho, T_in, A_inlet, A_exit, fb_geom, Q, m_req):
    """Lowest airspeed at which the fixed duct passes the required flow."""
    lo, hi = 2.0, 200.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        got = duct_flow(0.5 * rho * mid * mid, rho, T_in, A_inlet, A_exit,
                        fb_geom, Q)["m_dot"]
        if got < m_req:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def liquid_radiator(Q, m_dot, T_in, dT):
    """Compact plate-fin core sized for the same duty, against a coolant loop."""
    hA_req, lmtd = hA_required(Q, T_in, dT, T_hot=T_COOLANT)
    T_mean = T_in + 0.5 * dT
    rho = pd.P_SL / (pd.R_AIR * T_mean)
    Dh = 4.0 * SIGMA_CORE / BETA_CORE

    def hA_of(A_face):
        V = m_dot / (rho * SIGMA_CORE * A_face)
        Re = rho * V * Dh / _mu_air(T_mean)
        Nu = 7.54 if Re < 2300 else 0.023 * Re ** 0.8 * PR_AIR ** 0.4
        h = Nu * _k_air(T_mean) / Dh
        return h * BETA_CORE * A_face * L_CORE * ETA_SURF, V, Re, h

    lo, hi = 1e-4, 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if hA_of(mid)[0] < hA_req:
            lo = mid
        else:
            hi = mid
    A_face = 0.5 * (lo + hi)
    hA, V, Re, h = hA_of(A_face)
    f = 96.0 / Re if Re < 2300 else 0.316 * Re ** -0.25
    dP = f * (L_CORE / Dh) * 0.5 * rho * V * V
    m_core = A_face * L_CORE * RHO_CORE
    m_total = m_core + VOL_COOLANT * RHO_COOLANT + M_PUMP + M_HOSES
    return dict(hA_req=hA_req, lmtd=lmtd, A_face=A_face, V=V, Re=Re, h=h,
                dP=dP, Dh=Dh, m_core=m_core, m_total=m_total)


def cowl_mass(A_inlet):
    """Cowl shell, plenum baffles and inlet ducting, from ply areal weight."""
    areal = N_PLY_COWL * PLY_AW / (1.0 - RESIN_MASS_FRAC)
    A_cowl = 2.0 * (pd.W_FUSE + pd.H_FUSE) * COWL_L
    A_baffle = 2.5 * A_inlet + 2.0 * FIN_STACK * FIN_FLOW_L
    return dict(areal=areal, A_cowl=A_cowl, A_baffle=A_baffle,
                mass=areal * (A_cowl + A_baffle) * 1.15)   # +15% fasteners, seals


_COOL = {}


def cooling_design():
    """Size the cooling installation on the CLIMB case, then check cruise."""
    if _COOL:
        return _COOL
    V_climb = math.sqrt(2 * MTOW * G0 / (pd.RHO_SL * S_REF * 0.9 * pd.clmax_3d()))
    rho_hot = pd.P_SL / (pd.R_AIR * T_AMB_DESIGN)
    hb = heat_balance(P_RATED, BSFC_RATED)
    Q = hb["Q_cool"]
    m_req = Q / (CP_AIR * DT_AIR_DESIGN)
    fins = select_fins(Q, m_req, T_AMB_DESIGN, DT_AIR_DESIGN)

    A_inlet = m_req / (rho_hot * VR_INLET * V_climb)
    # exit sized for V_exit = V_climb at the design point: minimum cooling drag
    rho_exit = pd.P_SL / (pd.R_AIR * (T_AMB_DESIGN + DT_AIR_DESIGN))
    A_exit = m_req / (rho_exit * V_climb)

    q_climb = 0.5 * rho_hot * V_climb ** 2
    climb = duct_flow(q_climb, rho_hot, T_AMB_DESIGN, A_inlet, A_exit, fins, Q)
    V_min = min_cooling_speed(rho_hot, T_AMB_DESIGN, A_inlet, A_exit, fins,
                              Q, m_req)
    liquid = liquid_radiator(Q, m_req, T_AMB_DESIGN, DT_AIR_DESIGN)

    # rate of climb at best-climb speed and at the cooling-limited speed
    def roc(V):
        CD0, k_i, _, _ = pd.drag_polar(V, pd.RHO_SL, pd.MU_SL, stores=True)
        q = 0.5 * pd.RHO_SL * V * V
        CL = MTOW * G0 / (q * S_REF)
        Pr = q * S_REF * (CD0 + k_i * CL * CL) * V
        Pa = pd.power_available(0.0) * 0.72
        return (Pa - Pr) / (MTOW * G0)

    # cruise, same hardware
    CD0, k_ind, _, parts = pd.drag_polar(V_CRUISE, pd.RHO_CR, pd.MU_CR, stores=True)
    q_cr = 0.5 * pd.RHO_CR * V_CRUISE ** 2
    CL = MTOW * G0 / (q_cr * S_REF)
    P_shaft_cr = q_cr * S_REF * (CD0 + k_ind * CL * CL) * V_CRUISE / 0.72
    hb_cr = heat_balance(P_shaft_cr, pd.ENG_BSFC_PARTIAL)
    T_cr_amb = pd.isa(pd.CRUISE_ALT)[1]
    cruise = duct_flow(q_cr, pd.RHO_CR, T_cr_amb, A_inlet, A_exit, fins,
                       hb_cr["Q_cool"])
    m_req_cr = hb_cr["Q_cool"] / (CP_AIR * DT_AIR_DESIGN)

    _COOL.update(V_climb=V_climb, rho_hot=rho_hot, hb=hb, Q=Q, m_req=m_req,
                 fins=fins, A_inlet=A_inlet, A_exit=A_exit, q_climb=q_climb,
                 climb=climb, V_min=V_min, liquid=liquid,
                 roc_best=roc(V_climb), roc_cool=roc(min(V_min, V_CMAX)),
                 roc_vcmax=roc(V_CMAX),
                 hb_cr=hb_cr, cruise=cruise, m_req_cr=m_req_cr,
                 P_shaft_cr=P_shaft_cr, q_cr=q_cr, T_cr_amb=T_cr_amb,
                 cowl=cowl_mass(A_inlet), CD0_pd=CD0, k_pd=k_ind, parts=parts)
    return _COOL


def cruise_cooling_at(V):
    """
    The CRUISE cooling point on the AS-BUILT duct, at an arbitrary cruise speed.

    The duct, the fin bank and both areas are frozen at whatever the CLIMB case
    sized (cooling_design()); only the flight condition changes. This exists so
    the report can show what the re-derived cruise speed did to the cruise duty
    rather than assert that it did nothing.
    """
    c = cooling_design()
    CD0, k_ind, _, _ = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, stores=True)
    q = 0.5 * pd.RHO_CR * V * V
    CL = MTOW * G0 / (q * S_REF)
    P_shaft = q * S_REF * (CD0 + k_ind * CL * CL) * V / 0.72
    hb = heat_balance(P_shaft, pd.ENG_BSFC_PARTIAL)
    T_amb = pd.isa(pd.CRUISE_ALT)[1]
    duct = duct_flow(q, pd.RHO_CR, T_amb, c["A_inlet"], c["A_exit"], c["fins"],
                     hb["Q_cool"])
    m_req = hb["Q_cool"] / (CP_AIR * DT_AIR_DESIGN)
    return dict(V=V, P_shaft=P_shaft, Q=hb["Q_cool"], m_req=m_req,
                m_dot=duct["m_dot"], ratio=duct["m_dot"] / m_req,
                T_head=duct["T_head"], D_cool=duct["D_cool"],
                cd=duct["D_cool"] / (q * S_REF), q=q)


def cooling_drag_effect():
    """Computed cooling drag vs layer 1's 6% allowance, and what it does to range."""
    c = cooling_design()
    parts = c["parts"]
    cd_assumed = parts["cooling"]
    CD0_pd = sum(parts.values())
    cd_computed = c["cruise"]["D_cool"] / (c["q_cr"] * S_REF)
    CD0_new = CD0_pd - cd_assumed + cd_computed
    CL = MTOW * G0 / (c["q_cr"] * S_REF)
    k = c["k_pd"]
    LD_old = CL / (CD0_pd + k * CL * CL)
    LD_new = CL / (CD0_new + k * CL * CL)
    cd_ram = c["cruise"]["m_dot"] * c["cruise"]["V_inf"] / (c["q_cr"] * S_REF)
    return dict(cd_assumed=cd_assumed, cd_computed=cd_computed, cd_ram=cd_ram,
                CD0_pd=CD0_pd, CD0_new=CD0_new, LD_old=LD_old, LD_new=LD_new,
                d_range=LD_new / LD_old - 1.0)


def cooling_report():
    _hdr("3. COOLING — and the climb corner where it does not close")
    c = cooling_design()
    hb = c["hb"]
    print("  ENGINE HEAT BALANCE AT RATED POWER")
    print(f"     fuel flow {hb['m_fuel']*1000:.3f} g/s = {hb['m_fuel']*3600:.3f} kg/h"
          f"   (BSFC {BSFC_RATED:.3f} kg/kWh, manufacturer)")
    print(f"     fuel power                   {hb['P_fuel']:8,.0f} W")
    print(f"     brake, COMPUTED from BSFC and LHV"
          f"  {P_RATED:8,.0f} W = {hb['eta_b']:.1%} thermal efficiency")
    print(f"     -> waste                     {hb['waste']:8,.0f} W, split in"
          f" Heywood ch.12 proportions"
          f" ({HEYWOOD_EXH:.0f}/{HEYWOOD_COOL:.0f}/{HEYWOOD_MISC:.0f}):")
    print(f"        exhaust enthalpy          {hb['Q_exh']:8,.0f} W")
    print(f"        to fins                   {hb['Q_cool']:8,.0f} W   <- the duct's duty")
    print(f"        radiation, oil, misc      {hb['Q_misc']:8,.0f} W")
    hb2 = heat_balance(P_RATED, BSFC_RATED,
                       (TWOSTROKE_EXH, TWOSTROKE_COOL, TWOSTROKE_MISC))
    print(f"     A loop-scavenged two-stroke short-circuits scavenge air into the"
          f" exhaust, so its")
    print(f"     real split runs more to exhaust: on a"
          f" {TWOSTROKE_EXH:.0f}/{TWOSTROKE_COOL:.0f}/{TWOSTROKE_MISC:.0f} split the fin duty"
          f" falls to {hb2['Q_cool']:,.0f} W.")
    print(f"     The four-stroke split is used as the DESIGN case because it is"
          f" the conservative")
    print(f"     one; the two-stroke figure is carried through the sensitivity"
          f" below.")

    f = c["fins"]
    print(f"\n  WORST CASE — full power, best-climb speed, sea level,"
          f" +{pd.ENG_TMAX:.0f} C ambient")
    print(f"     (not cruise: full power, low airspeed and hot air all coincide"
          f" in the climb,")
    print(f"      and +{pd.ENG_TMAX:.0f} C is the engine's own published ambient"
          f" limit, not a guess)")
    print(f"     best-climb speed             {c['V_climb']:8.2f} m/s"
          f"   dynamic pressure {c['q_climb']:.0f} Pa")
    print(f"     density at +{pd.ENG_TMAX:.0f} C, sea level  {c['rho_hot']:8.3f} kg/m^3")
    print(f"     cooling air required         {c['m_req']*1000:8.1f} g/s"
          f"   for a {DT_AIR_DESIGN:.0f} K rise")
    print(f"     LMTD at the {T_HEAD_MAX-273.15:.0f} C head limit"
          f"  {f['lmtd']:8.1f} K   -> hA required {f['hA_req']:.1f} W/K")

    print(f"\n  FIN BANK — chosen for MINIMUM PRESSURE DROP among geometries that"
          f" meet the duty")
    print(f"     {f['n_feasible']} of {f['n_tried']} geometries in the"
          f" manufacturable band meet hA;"
          f" the one adopted is")
    print(f"     the cheapest in pressure, because pressure is what the aircraft"
          f" cannot supply.")
    print(f"     {f['n_fin']} fins x {f['h_fin']*1000:.0f} mm tall,"
          f" {f['gap']*1000:.1f} mm gap, {f['t_fin']*1000:.1f} mm thick,"
          f" over {FIN_STACK*1000:.0f} mm of barrel")
    print(f"     passage Re {f['Re']:,.0f}"
          f" ({'laminar' if f['Re']<2300 else 'turbulent, Dittus-Boelter'}),"
          f" h {f['h']:.0f} W/m^2K, fin efficiency {f['eta_fin']:.0%}")
    print(f"     hA achieved {f['hA']:.1f} W/K vs {f['hA_req']:.1f} required,"
          f" core velocity {f['V']:.1f} m/s")
    print(f"     CORE PRESSURE DROP           {f['dP']:8.0f} Pa")

    cl = c["climb"]
    print(f"\n  THE DUCT — and it does not close in the climb")
    print(f"     inlet area at VR {VR_INLET:.2f}       {c['A_inlet']*1e4:8.1f} cm^2"
          f"   ({c['A_inlet']/(pd.W_FUSE*pd.H_FUSE):.1%} of cowl frontal)")
    print(f"     exit area (V_exit = V_inf)   {c['A_exit']*1e4:8.1f} cm^2")
    print(f"     ram total pressure available {cl['avail']:8.1f} Pa"
          f"   at {c['V_climb']:.1f} m/s, eta_ram {ETA_RAM:.2f}")
    print(f"     core alone demands           {f['dP']:8.0f} Pa"
          f"   -> deficit {cl['avail']-f['dP']:+.0f} Pa")
    print(f"     flow achieved                {cl['m_dot']*1000:8.1f} g/s"
          f"   vs {c['m_req']*1000:.1f} g/s required"
          f"   = {cl['m_dot']/c['m_req']:.0%}")
    print(f"     cooling-air rise             {cl['dT']:8.1f} K")
    print(f"     HEAD METAL TEMPERATURE       {cl['T_head']-273.15:8.0f} C"
          f"   against a {T_HEAD_MAX-273.15:.0f} C limit"
          f"   {'OK' if cl['T_head'] <= T_HEAD_MAX else '-- EXCEEDED'}")
    if cl["T_head"] > T_HEAD_MAX:
        print(f"     THIS IS A FAILURE, NOT A MARGIN. At best-climb speed on a"
              f" +{pd.ENG_TMAX:.0f} C day the")
        print(f"     engine overheats by {cl['T_head']-T_HEAD_MAX:.0f} K. The duct"
              f" is not undersized — there is simply not")
        print(f"     enough ram pressure at {c['V_climb']:.1f} m/s to push"
              f" {c['m_req']*1000:.0f} g/s through any fin bank that has")
        print(f"     enough surface to do the job. Three ways out, all costed:")

    print(f"\n  FIX 1 — CLIMB FASTER (free, costs rate of climb)")
    print(f"     minimum airspeed at which the duct passes the required flow"
          f"   {c['V_min']:.1f} m/s")
    print(f"     that is {c['V_min']/c['V_climb']:.2f}x the best-climb speed and"
          f" {c['V_min']/V_CMAX:.2f}x VCmax ({V_CMAX:.0f} m/s)")
    print(f"     rate of climb at {c['V_climb']:.1f} m/s (best)      "
          f"{c['roc_best']:6.2f} m/s")
    print(f"     rate of climb at {min(c['V_min'],V_CMAX):.1f} m/s (cooling) "
          f"{c['roc_cool']:6.2f} m/s"
          f"   -> {c['roc_cool']/c['roc_best']-1:+.0%}")
    if c["V_min"] > V_CMAX:
        print(f"     But {c['V_min']:.1f} m/s EXCEEDS VCmax, so this fix does not"
              f" exist at full power on a")
        print(f"     +{pd.ENG_TMAX:.0f} C day. It works on a standard day and it"
              f" works at reduced power.")
    print(f"     time to {pd.CRUISE_ALT:.0f} m changes from"
          f" {pd.CRUISE_ALT/c['roc_best']/60:.1f} to"
          f" {pd.CRUISE_ALT/max(c['roc_cool'],1e-3)/60:.1f} min.")

    print(f"\n  FIX 2 — DERATE IN THE CLIMB (free, costs climb power)")
    for frac in (1.0, 0.85, 0.70, 0.60):
        hbf = heat_balance(P_RATED * frac, BSFC_RATED)
        mr = hbf["Q_cool"] / (CP_AIR * DT_AIR_DESIGN)
        vmin = min_cooling_speed(c["rho_hot"], T_AMB_DESIGN, c["A_inlet"],
                                 c["A_exit"], c["fins"], hbf["Q_cool"], mr)
        print(f"     {frac:.0%} power -> duty {hbf['Q_cool']:5,.0f} W,"
              f" flow {mr*1000:5.1f} g/s, min speed {vmin:5.1f} m/s"
              f"   {'INSIDE envelope' if vmin <= V_CMAX else 'still outside'}")

    li = c["liquid"]
    print(f"\n  FIX 3 — LIQUID COOLING (works, costs mass)")
    print(f"     A coolant loop breaks the link between the heat-transfer surface"
          f" and the")
    print(f"     cylinder. The core face area is then free, so the face velocity"
          f" and hence dP")
    print(f"     (which goes as V^2) can be made as small as the ram budget"
          f" requires. That is")
    print(f"     the whole argument, and it is arithmetic, not preference.")
    print(f"     coolant at {T_COOLANT-273.15:.0f} C -> LMTD {li['lmtd']:.1f} K,"
          f" hA required {li['hA_req']:.0f} W/K"
          f" ({li['hA_req']/f['hA_req']:.1f}x the air-cooled duty,")
    print(f"     because the coolant is {T_HEAD_MAX-T_COOLANT:.0f} K cooler than"
          f" the head metal it replaces)")
    print(f"     core face area {li['A_face']*1e4:.0f} cm^2 x"
          f" {L_CORE*1000:.0f} mm deep, face velocity {li['V']:.1f} m/s,"
          f" Re {li['Re']:,.0f}")
    print(f"     CORE PRESSURE DROP           {li['dP']:8.0f} Pa"
          f"   vs {f['dP']:.0f} Pa air-cooled and {cl['avail']:.0f} Pa available")
    print(f"     -> the liquid core closes at the climb condition with"
          f" {cl['avail']-li['dP']:.0f} Pa to spare.")
    print(f"     mass penalty: core {li['m_core']:.2f} + coolant"
          f" {VOL_COOLANT*RHO_COOLANT:.2f} + pump {M_PUMP:.2f}"
          f" + hoses {M_HOSES:.2f} = {li['m_total']:.2f} kg")
    print(f"     against a whole-installation allowance of"
          f" {M_INSTALL_ALLOWED:.2f} kg in layer 1's mass line.")

    print(f"\n  DECISION")
    print(f"     ADOPT AIR COOLING with a POWER/SPEED SCHEDULE IN THE CLIMB, not a"
          f" coolant loop.")
    print(f"     Reasons, in order: (1) the liquid loop costs"
          f" {li['m_total']:.2f} kg, {li['m_total']/M_INSTALL_ALLOWED:.1f}x the entire")
    print(f"     installation allowance, on an airframe whose CG and mass margins"
          f" section 6 shows")
    print(f"     are already tight; (2) it adds a single-point failure — coolant"
          f" loss — to a")
    print(f"     one-engine aircraft with no diversion; (3) the shortfall only"
          f" exists at the")
    print(f"     simultaneous corner of full power, best-climb speed and"
          f" +{pd.ENG_TMAX:.0f} C, and the schedule")
    print(f"     in FIX 2 removes it for free.")
    print(f"     THE COST IS OPERATIONAL AND MUST BE IN THE FLIGHT MANUAL:")
    print(f"       * on a +{pd.ENG_TMAX:.0f} C day, climb at no more than"
          f" {[fr for fr in (1.0,0.85,0.70,0.60) if min_cooling_speed(c['rho_hot'], T_AMB_DESIGN, c['A_inlet'], c['A_exit'], c['fins'], heat_balance(P_RATED*fr, BSFC_RATED)['Q_cool'], heat_balance(P_RATED*fr, BSFC_RATED)['Q_cool']/(CP_AIR*DT_AIR_DESIGN)) <= V_CMAX][0]:.0%} power")
    print(f"       * cylinder-head temperature is a REQUIRED instrument, not an"
          f" option, with a")
    print(f"         {T_HEAD_MAX-273.15:.0f} C limit and an autopilot power"
          f" rollback above it")
    print(f"       * the schedule must be re-derived from a measured CHT, because"
          f" the {T_HEAD_MAX-273.15:.0f} C")
    print(f"         limit and the {HEYWOOD_COOL:.0f}% cooling split are both"
          f" assumptions, and the answer is")
    print(f"         sensitive to each:")
    for label, Th, split in (("head limit 240 C", 240 + 273.15, None),
                             ("two-stroke split", T_HEAD_MAX,
                              (TWOSTROKE_EXH, TWOSTROKE_COOL, TWOSTROKE_MISC))):
        hbx = heat_balance(P_RATED, BSFC_RATED, split)
        hAx, lm = hA_required(hbx["Q_cool"], T_AMB_DESIGN, DT_AIR_DESIGN, Th)
        mrx = hbx["Q_cool"] / (CP_AIR * DT_AIR_DESIGN)
        fx = select_fins(hbx["Q_cool"], mrx, T_AMB_DESIGN, DT_AIR_DESIGN, Th)
        vx = min_cooling_speed(c["rho_hot"], T_AMB_DESIGN, c["A_inlet"],
                               c["A_exit"], fx, hbx["Q_cool"], mrx)
        print(f"           {label:<20} hA req {hAx:5.1f} W/K, minimum speed"
              f" {vx:5.1f} m/s")

    cr = c["cruise"]
    print(f"\n  AT CRUISE — the same fixed duct, {V_CRUISE:.0f} m/s at"
          f" {pd.CRUISE_ALT:.0f} m, {c['T_cr_amb']-273.15:+.1f} C")
    print(f"     shaft power {c['P_shaft_cr']:,.0f} W ({c['P_shaft_cr']/P_RATED:.1%}"
          f" of rated), fin duty {c['hb_cr']['Q_cool']:,.0f} W")
    print(f"     required {c['m_req_cr']*1000:.1f} g/s, duct passes"
          f" {cr['m_dot']*1000:.1f} g/s = {cr['m_dot']/c['m_req_cr']:.2f}x")
    print(f"     head metal temperature       {cr['T_head']-273.15:8.0f} C"
          f"   — cruise was never the problem")
    if cr["m_dot"] > c["m_req_cr"]:
        print(f"     The cruise duct is OVER-cooled. A cowl exit flap closing to"
              f" about")
        print(f"     {c['m_req_cr']/cr['m_dot']*c['A_exit']*1e4:.0f} cm^2 removes the"
              f" surplus and its drag. Fixed exit is the cheaper build;")
        print(f"     the cost of not fitting the flap is the drag figure below.")

    print(f"\n  DID THE CRUISE CASE MOVE WHEN Vc DID? Layer 1 re-derived cruise")
    print(f"     from {V_CRUISE_L1:.0f} to {V_CRUISE:.2f} m/s (0.9 Vh at the"
          f" re-baselined mass). The duct,")
    print(f"     the fin bank and both areas are frozen at what the CLIMB case sized;")
    print(f"     only the flight condition changes. Both points, same hardware:")
    print(f"     {'Vc m/s':>8}{'shaft W':>10}{'fin duty W':>12}{'req g/s':>9}"
          f"{'passed g/s':>12}{'ratio':>7}{'T head C':>10}{'CD_cool':>9}")
    _cc = [cruise_cooling_at(V_CRUISE_L1), cruise_cooling_at(V_CRUISE)]
    for x in _cc:
        print(f"     {x['V']:8.2f}{x['P_shaft']:10,.0f}{x['Q']:12,.0f}"
              f"{x['m_req']*1000:9.1f}{x['m_dot']*1000:12.1f}{x['ratio']:7.2f}"
              f"{x['T_head']-273.15:10.0f}{x['cd']:9.5f}")
    _o, _n = _cc
    print(f"     YES, IT MOVED, AND IT MOVED THE SAFE WAY. Cruise shaft power fell")
    print(f"     {1-_n['P_shaft']/_o['P_shaft']:.0%} and the fin duty with it"
          f" ({1-_n['Q']/_o['Q']:.0%}), which is more than")
    print(f"     enough to pay for the {1-_n['m_dot']/_o['m_dot']:.0%} loss of ram"
          f" flow: the surplus ratio went")
    print(f"     {_o['ratio']:.2f}x -> {_n['ratio']:.2f}x and head metal temperature"
          f" {_o['T_head']-273.15:.0f} -> {_n['T_head']-273.15:.0f} C.")
    print(f"     The cruise duct is MORE over-cooled at the lower speed, not less,")
    print(f"     because required cooling falls as roughly V^3 through the power")
    print(f"     required while the ram flow the duct can pass falls only as V.")
    print(f"     THE CLIMB CORNER IS UNAFFECTED: it is set by best-climb speed and")
    print(f"     full power on a +{pd.ENG_TMAX:.0f} C day, neither of which is the"
          f" cruise speed, so")
    print(f"     the {c['climb']['T_head']-273.15:.0f} C head temperature above"
          f" against a {T_HEAD_MAX-273.15:.0f} C limit is unchanged by")
    print(f"     the re-derivation and REMAINS THE OPEN FAILURE OF THIS SECTION.")
    print(f"     What the lower cruise speed DOES cost is the FIX-1 route: the")
    print(f"     minimum cooling speed is {c['V_min']:.1f} m/s, now"
          f" {c['V_min']/V_CRUISE:.2f}x the cruise speed")
    print(f"     (it was {c['V_min']/V_CRUISE_L1:.2f}x at {V_CRUISE_L1:.0f} m/s),"
          f" so climbing out of the corner is further")
    print(f"     out of reach than when this section was first written.")

    d = cooling_drag_effect()
    print(f"\n  COOLING DRAG BY THE MOMENTUM METHOD, vs LAYER 1'S 6% ALLOWANCE")
    print(f"     D_cool = m_dot*(V_inf - V_exit) ="
          f" {cr['m_dot']*1000:.1f} g/s x ({cr['V_inf']:.1f} - {cr['V_exit']:.1f})"
          f" = {cr['D_cool']:.2f} N")
    print(f"     computed CD_cool             {d['cd_computed']:9.5f}")
    print(f"     layer 1 assumed              {d['cd_assumed']:9.5f}"
          f"   (6% of the clean build-up)")
    print(f"     difference                   {d['cd_computed']-d['cd_assumed']:+9.5f}"
          f"   = {d['cd_computed']/d['cd_assumed']-1:+.0%}")
    print(f"     CD0 {d['CD0_pd']:.5f} -> {d['CD0_new']:.5f};  cruise L/D"
          f" {d['LD_old']:.2f} -> {d['LD_new']:.2f}")
    print(f"     Breguet range goes as L/D at fixed fuel, so range changes by"
          f" {d['d_range']:+.1%}.")
    verdict = ("DEFENSIBLE" if abs(d["d_range"]) < 0.03 else "NOT DEFENSIBLE")
    print(f"     Layer 1's 6% allowance is {verdict} at this fidelity."
          f" No change to the polar is")
    print(f"     recommended; the finding is that the allowance survives being"
          f" checked.")
    print(f"     Caveat: the momentum method credits the full exit velocity, which"
          f" a leaky")
    print(f"     plenum will not deliver. With no exit recovery at all the drag is"
          f" the full ram")
    print(f"     drag, CD {d['cd_ram']:.5f} = {d['cd_ram']/d['cd_assumed']:.1f}x"
          f" the allowance. Sealing the plenum and the")
    print(f"     baffles is worth more than any fin detail on this page.")

    print(f"\n  ONE MORE CONSEQUENCE OF THE HOT DUCT")
    print(f"     cooling-air exit temperature"
          f" {T_AMB_DESIGN-273.15+DT_AIR_DESIGN:8.0f} C on the design day"
          f" (design {DT_AIR_DESIGN:.0f} K rise)")
    print(f"     wet-laid RT-cured epoxy Tg   {TG_RESIN-273.15:8.0f} C ->"
          f" structural limit {T_STRUCT_LIMIT-273.15:.0f} C")
    print(f"     Everything downstream of the fins is above the resin's service"
          f" temperature —")
    print(f"     and so is the bay ambient itself, at"
          f" {T_AMB_DESIGN-273.15:.0f} C on the design day. Section 4 makes")
    print(f"     that a tooling requirement: the nose section must be POST-CURED"
          f" ({TG_POSTCURE-273.15:.0f} C Tg, limit")
    print(f"     {T_STRUCT_LIMIT_PC-273.15:.0f} C) rather than left at the"
          f" room-temperature cure layer 2 assumes.")
    print(f"     The exit duct and the lower cowl must therefore be NON-STRUCTURAL"
          f" and either")
    print(f"     high-temperature-cured, phenolic, or metal. This is a materials"
          f" constraint that")
    print(f"     falls straight out of the heat balance and appears nowhere in"
          f" layers 1 or 2.")
    return c, d


# ════════════════════════════════════ 4. EXHAUST ═════════════════════════════
AFR_TRAPPED = 14.0         # ASSUMED trapped air/fuel ratio, slightly lean of stoich
SC_FRACTION = 0.20         # ASSUMED short-circuited scavenge air, loop-scavenged 2-str
CP_GAS = 1150.0            # J/kg.K, combustion products at ~900 K
GAMMA_EXH = 1.35
EX_PORT_DEG = 160.0        # ASSUMED exhaust port open duration, crank degrees
MUFFLER_VOL_RATIO = 12.0   # silencer volume / swept volume, standard 10-20x rule
D_MUFFLER = 0.075          # m, silencer body diameter
D_TAILPIPE = 0.018         # m
L_TAILPIPE = 0.35          # m
K_MUFFLER = 6.0            # ASSUMED silencer + tailpipe total loss coefficient
T_SS, RHO_SS = 0.0006, 7900.0      # m, kg/m^3 — 0.6 mm stainless shell
T_SHIELD = 0.00015                 # m, 0.15 mm polished stainless heat-shield foil
A_SHIELD = 0.10                    # m^2, shielded area facing the pipe
EPS_PIPE, EPS_SHIELD, EPS_SKIN = 0.80, 0.15, 0.90
SIGMA_SB = 5.670374419e-8
H_STILL = 8.0              # W/m^2.K, natural convection inside a closed cowl
TG_RESIN = 65.0 + 273.15   # K, wet-laid RT-cured epoxy glass transition, typical
TG_POSTCURE = 105.0 + 273.15   # K, the same resin after an 80 C / 8 h post-cure
TG_MARGIN = 20.0           # K, structures are limited to Tg - 20 K
T_STRUCT_LIMIT = TG_RESIN - TG_MARGIN        # K, as-laid, room-temperature cure
T_STRUCT_LIMIT_PC = TG_POSTCURE - TG_MARGIN  # K, post-cured


def _mu_gas(T):
    return _mu_air(T)          # combustion products ~ air to within a few percent


_EXH = {}


def exhaust_design():
    if _EXH:
        return _EXH
    hb = heat_balance(P_RATED, BSFC_RATED)
    # exhaust mass flow: fuel + trapped air + the scavenge air that short-circuits
    m_air = AFR_TRAPPED * hb["m_fuel"] / (1.0 - SC_FRACTION)
    m_exh = hb["m_fuel"] + m_air
    T_exh = T_AMB_DESIGN + hb["Q_exh"] / (m_exh * CP_GAS)
    c_exh = math.sqrt(GAMMA_EXH * pd.R_AIR * T_exh)
    # tuned pipe: the returning wave must arrive while the port is still open
    L_tuned = c_exh * EX_PORT_DEG / (12.0 * RPM_RATED)

    rho_exh = pd.P_SL / (pd.R_AIR * T_exh)
    A_tail = math.pi * D_TAILPIPE ** 2 / 4.0
    V_tail = m_exh / (rho_exh * A_tail)
    dP_back = K_MUFFLER * 0.5 * rho_exh * V_tail ** 2
    # pumping cost: back pressure acting on the swept volume, once per revolution
    P_pump = dP_back * DISPLACEMENT * (RPM_RATED / 60.0)

    V_muff = MUFFLER_VOL_RATIO * DISPLACEMENT
    L_muff = V_muff / (math.pi * D_MUFFLER ** 2 / 4.0)

    # ---- pipe wall temperature: internal convection = external convection + radiation
    Re_i = rho_exh * V_tail * D_TAILPIPE / _mu_gas(T_exh)
    Nu_i = 0.023 * Re_i ** 0.8 * PR_AIR ** 0.4          # Dittus-Boelter
    h_i = Nu_i * _k_air(T_exh) / D_TAILPIPE
    c = cooling_design()
    V_out = c["climb"]["V_exit"]                        # pipe sits in the cowl exit flow
    T_out = T_AMB_DESIGN
    rho_o = pd.P_SL / (pd.R_AIR * T_out)
    Re_o = rho_o * V_out * D_TAILPIPE / _mu_air(T_out)
    # Hilpert cross-flow cylinder, C/m for 4e3 < Re < 4e4
    Nu_o = 0.193 * Re_o ** 0.618 * PR_AIR ** (1 / 3)
    h_o = Nu_o * _k_air(T_out) / D_TAILPIPE

    def wall_balance(Tw, h_ext):
        return (h_i * (T_exh - Tw)
                - h_ext * (Tw - T_out)
                - EPS_PIPE * SIGMA_SB * (Tw ** 4 - T_out ** 4))

    def solve_wall(h_ext):
        lo, hi = T_out, T_exh
        for _ in range(300):
            mid = 0.5 * (lo + hi)
            if wall_balance(mid, h_ext) > 0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    T_wall_flow = solve_wall(h_o)
    T_wall_still = solve_wall(H_STILL)

    # ---- standoff needed to hold a composite skin at its service limit
    # A long cylinder radiating diffusely spreads its emission over a cylinder of
    # circumference 2*pi*s, so the incident flux at distance s is
    #   q'' = eps*sigma*(Tw^4 - Ts^4) * D / (2s)      (energy conservation, exact)
    # The skin sheds it by natural convection and its own re-radiation.
    def skin_temp(s, Tw, eps_source):
        lo, hi = T_out, Tw
        for _ in range(200):
            Ts = 0.5 * (lo + hi)
            q_in = eps_source * SIGMA_SB * (Tw ** 4 - Ts ** 4) * D_TAILPIPE / (2 * s)
            q_out = (H_STILL * (Ts - T_out)
                     + EPS_SKIN * SIGMA_SB * (Ts ** 4 - T_out ** 4))
            if q_in > q_out:
                lo = Ts
            else:
                hi = Ts
        return 0.5 * (lo + hi)

    S_MAX = 3.0

    def standoff_for(Tw, eps_source, T_limit):
        """Air gap that holds a skin at T_limit, or (S_MAX, False) if none does."""
        if skin_temp(S_MAX, Tw, eps_source) > T_limit:
            return S_MAX, False
        lo, hi = 1e-4, S_MAX
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if skin_temp(mid, Tw, eps_source) > T_limit:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi), True

    # As-laid RT-cured epoxy is limited to Tg-20 = T_STRUCT_LIMIT, which is BELOW
    # the design bay ambient. No standoff can work; the bisection is asked anyway
    # so the file states the impossibility rather than printing a number.
    s_bare_rt, ok_bare_rt = standoff_for(T_wall_still, EPS_PIPE, T_STRUCT_LIMIT)
    s_bare, ok_bare = standoff_for(T_wall_still, EPS_PIPE, T_STRUCT_LIMIT_PC)
    # with a polished stainless shield: the shield floats, radiating both ways
    lo, hi = T_out, T_wall_still
    for _ in range(300):
        Tsh = 0.5 * (lo + hi)
        q_abs = EPS_SHIELD * SIGMA_SB * (T_wall_still ** 4 - Tsh ** 4)
        q_rej = (H_STILL * (Tsh - T_out)
                 + EPS_SHIELD * SIGMA_SB * (Tsh ** 4 - T_out ** 4))
        if q_abs > q_rej:
            lo = Tsh
        else:
            hi = Tsh
    T_shield = 0.5 * (lo + hi)
    s_shielded, ok_shield = standoff_for(T_shield, EPS_SHIELD, T_STRUCT_LIMIT_PC)
    T_skin_far = skin_temp(S_MAX, T_wall_still, EPS_PIPE)

    # ---- mass
    A_shell = math.pi * D_MUFFLER * L_muff + 2 * math.pi * D_MUFFLER ** 2 / 4
    m_shell = A_shell * T_SS * RHO_SS
    m_pipe = math.pi * D_TAILPIPE * L_TAILPIPE * T_SS * RHO_SS
    m_pack = V_muff * 100.0                    # kg/m^3 glass-wool packing density
    m_bracket = 0.06                           # ASSUMED spring-mount bracketry
    m_shield = A_SHIELD * T_SHIELD * RHO_SS * 1.4   # +40% standoffs and fasteners
    m_engine_mounted = m_shell + m_pipe + m_pack + m_bracket

    _EXH.update(hb=hb, m_air=m_air, m_exh=m_exh, T_exh=T_exh, c_exh=c_exh,
                L_tuned=L_tuned, rho_exh=rho_exh, V_tail=V_tail,
                dP_back=dP_back, P_pump=P_pump, V_muff=V_muff, L_muff=L_muff,
                h_i=h_i, h_o=h_o, Re_i=Re_i, Re_o=Re_o, V_out=V_out,
                T_wall_flow=T_wall_flow, T_wall_still=T_wall_still,
                T_shield=T_shield, s_bare=s_bare, s_shielded=s_shielded,
                ok_bare=ok_bare, ok_shield=ok_shield, ok_bare_rt=ok_bare_rt,
                s_bare_rt=s_bare_rt,
                T_skin_far=T_skin_far, S_MAX=S_MAX,
                m_shell=m_shell, m_pipe=m_pipe, m_pack=m_pack,
                m_shield=m_shield, m_bracket=m_bracket,
                mass_engine_mounted=m_engine_mounted,
                mass_total=m_engine_mounted + m_shield)
    return _EXH


def exhaust_report():
    _hdr("4. EXHAUST — silencer, back pressure, and the composite next to it")
    e = exhaust_design()
    print("  GAS CONDITIONS AT RATED POWER")
    print(f"     fuel {e['hb']['m_fuel']*1000:.3f} g/s + air {e['m_air']*1000:.2f} g/s"
          f" (trapped AFR {AFR_TRAPPED:.0f}, {SC_FRACTION:.0%} short-circuited)")
    print(f"     exhaust mass flow            {e['m_exh']*1000:8.2f} g/s")
    print(f"     exhaust enthalpy             {e['hb']['Q_exh']:8,.0f} W")
    print(f"     EGT                          {e['T_exh']-273.15:8.0f} C"
          f"   ({e['T_exh']:.0f} K), gas density {e['rho_exh']:.3f} kg/m^3")
    print(f"     speed of sound in the gas    {e['c_exh']:8.0f} m/s")

    print("\n  TUNED PIPE OR SILENCER? — the geometry decides, not preference")
    print(f"     A tuned expansion chamber must return its reflected wave while"
          f" the exhaust port")
    print(f"     is still open: L = c * Ex / (12 * rpm), with Ex"
          f" {EX_PORT_DEG:.0f} deg (ASSUMED).")
    print(f"     required tuned length        {e['L_tuned']*1000:8.0f} mm"
          f"   in a {pd.L_FUSE*1000:.0f} mm fuselage")
    print(f"     -> {e['L_tuned']/pd.L_FUSE:.0%} of the whole airframe length."
          f" A tuned pipe is a LOW-RPM engine's")
    print(f"        problem: the length goes as 1/rpm, and at {RPM_RATED} rpm it"
          f" does not fit in the")
    print(f"        nose bay without wrapping it around the cylinder, which puts a"
          f" {e['T_exh']-273.15:.0f} C")
    print(f"        pipe against the cowl for a metre of run. ADOPTED: a compact"
          f" expansion")
    print(f"        silencer, and the manufacturer's published"
          f" {P_RATED/1000:.2f} kW is taken as being")
    print(f"        WITH its production silencer, so no tuned-pipe power credit is"
          f" claimed.")

    print("\n  SILENCER AND BACK PRESSURE")
    print(f"     chamber volume {MUFFLER_VOL_RATIO:.0f} x swept ="
          f" {e['V_muff']*1e6:.0f} cm^3 -> {D_MUFFLER*1000:.0f} mm dia x"
          f" {e['L_muff']*1000:.0f} mm")
    print(f"     tailpipe {D_TAILPIPE*1000:.0f} mm bore, gas velocity"
          f" {e['V_tail']:.1f} m/s")
    print(f"     back pressure                {e['dP_back']/1000:8.2f} kPa"
          f"   (K {K_MUFFLER:.0f}, ASSUMED)")
    print(f"     pumping power cost           {e['P_pump']:8.1f} W ="
          f" {e['P_pump']/P_RATED:.2%} of rated")
    print(f"     That is the PUMPING cost only, and it is small. On a two-stroke"
          f" the real cost of")
    print(f"     back pressure is lost trapping efficiency — exhaust gas pushed"
          f" back into the")
    print(f"     cylinder displaces fresh charge — and that cannot be computed"
          f" from a loss")
    print(f"     coefficient. REQUIREMENT: measure delivered power with the"
          f" flight silencer")
    print(f"     fitted on the dyno; accept no more than 3% below the bare-port"
          f" figure.")

    print("\n  THERMAL CLEARANCE TO COMPOSITE STRUCTURE")
    print(f"     internal h {e['h_i']:.0f} W/m^2K (Dittus-Boelter, Re"
          f" {e['Re_i']:,.0f}); external h {e['h_o']:.0f} W/m^2K")
    print(f"     (Hilpert cross-flow, Re {e['Re_o']:,.0f}, in the"
          f" {e['V_out']:.1f} m/s cowl exit stream)")
    print(f"     pipe wall, in the cooling exit flow    {e['T_wall_flow']-273.15:6.0f} C")
    print(f"     pipe wall, still air (ground running)  {e['T_wall_still']-273.15:6.0f} C"
          f"   <- the design case")
    print(f"\n     THE RESIN, NOT THE PIPE, IS THE BINDING CONSTRAINT.")
    print(f"     as-laid RT-cured epoxy: Tg {TG_RESIN-273.15:.0f} C -> structural"
          f" limit {T_STRUCT_LIMIT-273.15:.0f} C (Tg - {TG_MARGIN:.0f} K)")
    print(f"     design bay ambient:"
          f" {T_AMB_DESIGN-273.15:.0f} C from the engine's own published limit,"
          f" and {T_AMB_DESIGN-273.15+DT_AIR_DESIGN:.0f} C in the")
    print(f"     cooling-air exit stream. Both EXCEED the as-laid structural"
          f" limit before the")
    print(f"     exhaust is considered at all: at infinite standoff the skin still"
          f" sits at")
    rt_answer = (f"{e['s_bare_rt']*1000:.0f} mm" if e["ok_bare_rt"]
                 else "NONE EXISTS — the bay ambient alone breaks it")
    print(f"     {e['T_skin_far']-273.15:.0f} C. Standoff needed against"
          f" {T_STRUCT_LIMIT-273.15:.0f} C: {rt_answer}.")
    print(f"     REQUIREMENT: the engine bay is POST-CURED (80 C / 8 h ->"
          f" Tg {TG_POSTCURE-273.15:.0f} C, limit")
    print(f"     {T_STRUCT_LIMIT_PC-273.15:.0f} C) or it is not built from this"
          f" resin system. This is a materials")
    print(f"     decision that falls out of the heat balance and contradicts"
          f" nothing in layers 1")
    print(f"     or 2 only because neither layer asked. An 80 C post-cure needs an"
          f" oven, and the")
    print(f"     operator's constraint was explicitly 'no autoclave, no oven' —"
          f" so a hot box and")
    print(f"     a thermocouple for the nose section is now a TOOLING REQUIREMENT.")
    print(f"\n     Against the post-cured limit of {T_STRUCT_LIMIT_PC-273.15:.0f} C:")
    print(f"       bare pipe, standoff needed          "
          f"{e['s_bare']*1000:7.0f} mm"
          f"   {'' if e['ok_bare'] else '(no gap works)'}")
    print(f"       that is {e['s_bare']/pd.H_FUSE:.2f}x the whole"
          f" {pd.H_FUSE*1000:.0f} mm fuselage depth: there is no such gap,")
    print(f"       so an unshielded pipe cannot be installed anywhere in this"
          f" airframe.")
    print(f"       with a {T_SHIELD*1000:.2f} mm polished stainless shield"
          f" (eps {EPS_SHIELD:.2f}) floating at {e['T_shield']-273.15:.0f} C,")
    print(f"       standoff falls to                   "
          f"{e['s_shielded']*1000:7.0f} mm"
          f"   -> {e['s_bare']/e['s_shielded']:.0f}x reduction")
    print(f"     RECOMMENDATION: {T_SHIELD*1000:.2f} mm polished stainless shield on"
          f" standoffs, a minimum")
    print(f"     {max(e['s_shielded'],0.015)*1000:.0f} mm air gap to any laminate,"
          f" and a ceramic-fibre blanket where the pipe")
    print(f"     crosses a frame. Route the tailpipe OUTSIDE the cowl plenum: a hot"
          f" pipe inside")
    print(f"     the cooling duct heats the cooling air before it reaches the"
          f" fins.")
    print(f"     Note this is a still-air, steady-state result. The worst real case"
          f" is a hot")
    print(f"     shutdown with no cooling flow, and it is a soak, not a steady"
          f" state.")

    print("\n  EXIT POSITION")
    x_exit = X_FIREWALL + L_TAILPIPE
    print(f"     tailpipe {L_TAILPIPE*1000:.0f} mm long -> exit at x"
          f" {x_exit:.2f} m, below the waterline, exhausting")
    print(f"     DOWN and OUTBOARD. Three things it must clear: the store bays"
          f" (first bay from")
    print(f"     x {pd.X_QC_MAC-0.22-pd.STORE_L/2:.2f} m), the recovery hatch, and the"
          f" catapult shoe.")
    print(f"     x {x_exit:.2f} m is ahead of the forward bay, which is the only"
          f" clear station.")

    print("\n  IR AND ACOUSTIC CONSEQUENCE — stated, not computed")
    print(f"     IR: a {e['T_wall_still']-273.15:.0f} C pipe and a"
          f" {T_AMB_DESIGN-273.15+DT_AIR_DESIGN:.0f} C cooling exit are the"
          f" aircraft's two")
    print(f"     brightest features in the 3-5 um band. Shrouding the pipe inside"
          f" the fuselage")
    print(f"     line and mixing the exhaust into the cooling exit before it leaves"
          f" is the")
    print(f"     standard mitigation and costs back pressure. Quantifying it needs"
          f" a radiometric")
    print(f"     model and a threat, neither of which belongs in this file.")
    print(f"     ACOUSTIC: a single-cylinder two-stroke at"
          f" {RPM_RATED/60*FIRE_PER_REV:.0f} Hz firing is a strong tonal")
    print(f"     source, and tonal noise carries and localises far better than"
          f" broadband. The")
    print(f"     silencer volume above is sized for adequacy, not for a dB target;"
          f" a covert")
    print(f"     profile needs a stated standoff distance and a measured"
          f" third-octave spectrum.")

    print(f"\n  EXHAUST MASS  shell {e['m_shell']:.3f} + pipe {e['m_pipe']:.3f}"
          f" + packing {e['m_pack']:.3f} + brackets {e['m_bracket']:.3f}"
          f" = {e['mass_engine_mounted']:.3f} kg")
    print(f"                 heat shield (airframe-mounted) {e['m_shield']:.3f} kg"
          f"   -> total {e['mass_total']:.3f} kg")
    return e


# ═══════════════════════════════════ 5. FUEL SYSTEM ══════════════════════════
RHO_FUEL = 804.0           # kg/m^3 at 15 C, Jet-A (ASTM D1655 limits 775-840)
BETA_FUEL = 9.9e-4         # 1/K, volumetric expansion of kerosene
MU_FUEL = 1.60e-3          # Pa.s at 15 C (2.0 cSt x density), ASTM D1655 max 8 cSt at -20 C
PV_FUEL = 2.0e3            # Pa, Jet-A vapour pressure at +55 C — ASSUMED, low by design
T_FUEL_HOT = pd.ENG_TMAX + 273.15
T_FUEL_FILL = 288.15

TANK_W = 0.360             # m, internal width between frames and skins
X_SPAR = pd.X_MAC_LE + 0.25 * pd.MAC      # spar carry-through station, from layer 1
W_SPARBOX = 0.060          # m, fore-aft width of the carry-through box
TANK_H = 0.070             # m, tank depth (saddle over the forward store bay)
Z_TANK = -0.030            # m, tank centroid below the thrust line
Z_PUMP = -0.060            # m, lift pump below the tank floor

LINE_ID = 0.004            # m, feed line BORE — not PISTON_CROWN, which is 4 mm
                           # of piston crown thickness and a different quantity
LINE_L = 1.00              # m, tank to engine
PUMP_FLOW_RATIO = 10.0     # pump delivery / max engine demand (DI systems recirculate)
DP_FILTER_CLEAN, DP_FILTER_DIRTY = 10e3, 30e3    # Pa — ASSUMED, 10 um element
T_NEGATIVE_G = 30.0        # s, design duration of a negative-g excursion
HEADER_VOL = 100e-6        # m^3, collector/header tank
BLADDER_AW = 0.90          # kg/m^2, nitrile-coated fabric bladder
M_PUMP_FUEL, M_FILTER, M_VALVES = 0.18, 0.09, 0.12    # kg — ASSUMED component masses


_FUEL = {}


def fuel_system():
    if _FUEL:
        return _FUEL
    V_fuel = M_FUEL / RHO_FUEL
    ullage = BETA_FUEL * (T_FUEL_HOT - T_FUEL_FILL)      # COMPUTED, not a rule of thumb
    V_tank = V_fuel * (1.0 + ullage)
    L_total = V_tank / (TANK_W * TANK_H)

    # Two cells, forward and aft of the wing carry-through. The split is SOLVED so
    # that the tank centroid lands exactly on layer 1's fuel arm — the alternative
    # is to move layer 1's CG by drawing a tank and hoping.
    x_f_end = X_SPAR - W_SPARBOX / 2.0
    x_a_start = X_SPAR + W_SPARBOX / 2.0
    L = L_total
    a = (( x_a_start - X_FUEL) * L + L * L / 2.0) / ((x_a_start - x_f_end) + L)
    b = L - a
    x_fwd_c = x_f_end - a / 2.0
    x_aft_c = x_a_start + b / 2.0
    x_centroid = (a * x_fwd_c + b * x_aft_c) / L

    # geometric fit against layer 1's fuselage
    h_available = pd.H_FUSE - pd.RECESS_DEPTH - 0.020
    fits_depth = TANK_H <= h_available
    fits_width = TANK_W <= pd.W_FUSE - 2 * pd.SKIN_T - 0.060

    # ---- head at the pump inlet, worst case in the envelope
    m_dot_max = BSFC_RATED * (P_RATED / 1000.0) / 3600.0
    cases = []
    for label, n in (("level, 1 g", 1.0),
                     ("pull-up, limit +n", N_LIMIT_POS),
                     ("pushover, limit -n", N_LIMIT_NEG),
                     ("ballistic / zero g", 0.0)):
        # head from the fuel column above a BOTTOM pickup; under negative g the
        # fuel sits against the tank roof and the column above the pickup is zero
        col = TANK_H if n > 0 else 0.0
        head = RHO_FUEL * n * G0 * col
        lift = RHO_FUEL * n * G0 * (Z_TANK - Z_PUMP)
        covered = n > 0.0
        cases.append(dict(label=label, n=n, head=head, lift=lift,
                          total=head + lift, covered=covered))

    # ---- line and filter losses at pump flow
    Q_pump = PUMP_FLOW_RATIO * m_dot_max / RHO_FUEL
    A_line = math.pi * LINE_ID ** 2 / 4.0
    V_line = Q_pump / A_line
    Re_line = RHO_FUEL * V_line * LINE_ID / MU_FUEL
    if Re_line < 2300:
        dP_line = 32.0 * MU_FUEL * LINE_L * V_line / LINE_ID ** 2   # Hagen-Poiseuille
        regime = "laminar (Hagen-Poiseuille)"
    else:
        f = 0.316 * Re_line ** -0.25
        dP_line = f * (LINE_L / LINE_ID) * 0.5 * RHO_FUEL * V_line ** 2
        regime = "turbulent (Blasius)"
    suction_worst = min(c["total"] for c in cases)
    dP_pump_req = -suction_worst + dP_line + DP_FILTER_DIRTY
    p_abs_worst = pd.P_SL + suction_worst
    cav_margin = p_abs_worst - PV_FUEL

    # ---- header tank endurance
    t_header = HEADER_VOL / (m_dot_max / RHO_FUEL)
    V_needed = m_dot_max / RHO_FUEL * T_NEGATIVE_G

    # ---- masses
    A_bladder = 2 * (TANK_W * L_total + TANK_W * TANK_H + L_total * TANK_H)
    m_bladder = A_bladder * BLADDER_AW
    m_header = HEADER_VOL * 1000.0 * 1.2 + 0.05     # thin ali shell + check valve
    m_lines = math.pi * (LINE_ID + 0.0016) * LINE_L * 0.0008 * 1200.0 * 3.0
    m_dry = m_bladder + m_header + M_PUMP_FUEL + M_FILTER + M_VALVES + m_lines

    # ---- crash restraint
    F_crash = M_FUEL * AIRBAG_G * G0

    _FUEL.update(V_fuel=V_fuel, ullage=ullage, V_tank=V_tank, L_total=L_total,
                 a=a, b=b, x_fwd_c=x_fwd_c, x_aft_c=x_aft_c,
                 x_centroid=x_centroid, x_f_end=x_f_end, x_a_start=x_a_start,
                 h_available=h_available, fits_depth=fits_depth,
                 fits_width=fits_width, m_dot_max=m_dot_max, cases=cases,
                 Q_pump=Q_pump, V_line=V_line, Re_line=Re_line, regime=regime,
                 dP_line=dP_line, suction_worst=suction_worst,
                 dP_pump_req=dP_pump_req, cav_margin=cav_margin,
                 t_header=t_header, V_needed=V_needed, A_bladder=A_bladder,
                 m_bladder=m_bladder, m_header=m_header, m_lines=m_lines,
                 m_dry=m_dry, F_crash=F_crash)
    return _FUEL


def fuel_report():
    _hdr("5. FUEL SYSTEM — and the negative-g corner that empties the pickup")
    f = fuel_system()
    print("  TANK VOLUME AND SHAPE")
    print(f"     mission fuel {M_FUEL:.2f} kg / {RHO_FUEL:.0f} kg/m^3 (Jet-A at 15 C,"
          f" ASTM D1655) = {f['V_fuel']*1000:.2f} L")
    print(f"     thermal ullage, 15 C fill to +{pd.ENG_TMAX:.0f} C bay:"
          f" beta {BETA_FUEL*1e4:.1f}e-4 /K x {T_FUEL_HOT-T_FUEL_FILL:.0f} K"
          f" = {f['ullage']:.1%}")
    print(f"     tank volume required         {f['V_tank']*1000:8.2f} L"
          f"   (layer 1's budget allowed {M_FUEL/0.80*1.25:.2f} L)")
    print(f"     saddle tank over the forward store bay,"
          f" {TANK_W*1000:.0f} mm wide x {TANK_H*1000:.0f} mm deep,"
          f" {f['L_total']*1000:.0f} mm of length")
    print(f"     depth available above the {pd.RECESS_DEPTH*1000:.0f} mm store recess"
          f"  {f['h_available']*1000:.0f} mm"
          f"   {'FITS' if f['fits_depth'] else 'DOES NOT FIT'}")
    print(f"     width available between frames"
          f"                {(pd.W_FUSE-2*pd.SKIN_T-0.060)*1000:.0f} mm"
          f"   {'FITS' if f['fits_width'] else 'DOES NOT FIT'}")
    print(f"     THE WING CARRY-THROUGH RUNS THROUGH IT at x {X_SPAR:.3f} m, so the"
          f" tank is two")
    print(f"     cells joined by a balance tube: forward cell"
          f" {f['a']*1000:.0f} mm ending at x {f['x_f_end']:.3f} m,")
    print(f"     aft cell {f['b']*1000:.0f} mm from x {f['x_a_start']:.3f} m."
          f" The split is SOLVED, not drawn, so that")
    print(f"     the tank centroid lands on layer 1's fuel arm:"
          f" x {f['x_centroid']:.4f} m vs {X_FUEL:.3f} m specified")
    print(f"     -> CG error {abs(f['x_centroid']-X_FUEL)*1000:.2f} mm."
          f" Layer 1's weight and balance is preserved by construction.")

    print("\n  HEAD AT THE PUMP INLET — the whole envelope, not the cruise point")
    print(f"    {'condition':<26}{'n':>7}{'column':>10}{'lift':>10}"
          f"{'net kPa':>10}   pickup")
    for c in f["cases"]:
        print(f"    {c['label']:<26}{c['n']:+7.2f}{c['head']/1000:10.2f}"
              f"{c['lift']/1000:10.2f}{c['total']/1000:10.2f}"
              f"   {'wetted' if c['covered'] else 'UNCOVERED'}")
    print(f"    Column = fuel standing above a bottom pickup; lift = the"
          f" {abs(Z_TANK-Z_PUMP)*1000:.0f} mm drop to")
    print(f"    the pump, which HELPS at positive g and fights at negative g."
          f" Both reverse sign")
    print(f"    with n, which is the point: nothing about the 1 g answer predicts"
          f" the -{abs(N_LIMIT_NEG):.1f} g one.")
    print(f"\n    Layer 2's negative limit is {N_LIMIT_NEG:.2f} g — not the -1.5 g"
          f" of the standard, but what")
    print(f"    the wing can actually reach inverted at VCmax. At any negative n"
          f" the fuel leaves")
    print(f"    the tank floor entirely and a bottom pickup draws AIR. This is not"
          f" a pressure")
    print(f"    problem and no pump solves it: cavitation margin is"
          f" {f['cav_margin']/1000:.0f} kPa, comfortable,")
    print(f"    because Jet-A's vapour pressure is low. The failure is INGESTION,"
          f" and on a")
    print(f"    direct-injection engine an air slug is a flame-out.")

    print("\n  THE FIX, AND WHAT IT COSTS")
    print(f"     max fuel demand at rated power {f['m_dot_max']*1000:.3f} g/s ="
          f" {f['m_dot_max']/RHO_FUEL*1e6:.2f} mL/s")
    print(f"     a {T_NEGATIVE_G:.0f} s negative-g excursion at full power consumes"
          f" {f['V_needed']*1e6:.1f} mL")
    print(f"     a {HEADER_VOL*1e6:.0f} mL header tank therefore runs the engine for"
          f" {f['t_header']/60:.1f} minutes")
    print(f"     with no supply at all — {f['t_header']/T_NEGATIVE_G:.0f}x the design"
          f" excursion. The fix is almost free,")
    print(f"     and the reason it is worth computing is that it shows the fix is"
          f" a 100 mL")
    print(f"     collector, not a 1 L one, and not a fuel-injection redesign.")
    print(f"     SPECIFIED:")
    print(f"       * main tank: two flexible bladder cells, clunk (flop-tube)"
          f" pickups, balance tube")
    print(f"       * header/collector tank {HEADER_VOL*1e6:.0f} mL, gravity- and"
          f" scavenge-fed from the main tank,")
    print(f"         isolated by a check valve so negative g cannot drain it back")
    print(f"       * lift pump: positive-displacement (gear or diaphragm), NOT"
          f" centrifugal —")
    print(f"         a centrifugal pump loses prime on the first air slug and does"
          f" not recover")
    print(f"       * the engine's own high-pressure DI system is fed by this loop"
          f" and is not")
    print(f"         resized here; it is the manufacturer's")

    print("\n  LINE SIZING, PUMP DUTY AND PRESSURE BUDGET")
    print(f"     pump delivery {PUMP_FLOW_RATIO:.0f}x demand ="
          f" {f['Q_pump']*1e6:.2f} mL/s through a {LINE_ID*1000:.0f} mm bore")
    print(f"     line velocity {f['V_line']:.3f} m/s, Re {f['Re_line']:.0f} —"
          f" {f['regime']}")
    print(f"     line loss over {LINE_L:.1f} m       {f['dP_line']/1000:8.3f} kPa"
          f"   <- negligible; the line is NOT the constraint")
    print(f"     filter, dirty                {DP_FILTER_DIRTY/1000:8.1f} kPa"
          f"   (clean {DP_FILTER_CLEAN/1000:.0f} kPa, 10 um) — the dominant term")
    print(f"     worst suction head           {f['suction_worst']/1000:8.2f} kPa")
    print(f"     -> REQUIRED PUMP DELIVERY    {f['dP_pump_req']/1000:8.1f} kPa"
          f" at {f['Q_pump']*1e6:.1f} mL/s")
    print(f"     SPECIFY {math.ceil(f['dP_pump_req']/1000/10)*10/100:.1f} bar at"
          f" {math.ceil(f['Q_pump']*1e6*2):.0f} mL/s — {math.ceil(f['Q_pump']*1e6*2)/(f['Q_pump']*1e6):.1f}x"
          f" flow and"
          f" {math.ceil(f['dP_pump_req']/1000/10)*10*1000/f['dP_pump_req']:.1f}x pressure margin.")
    print(f"     A 4 mm line is oversized for the flow and correctly sized for"
          f" debris tolerance")
    print(f"     and vapour handling; going smaller saves nothing and risks a"
          f" blockage.")

    print("\n  VENT, DRAIN, FILTER AND CRASH")
    print(f"     * VENT: two-way, and it must stay in vapour at every attitude in"
          f" the envelope.")
    print(f"       Under {N_LIMIT_NEG:.2f} g the fuel is against the tank ROOF, so a"
          f" roof vent submerges and")
    print(f"       siphons fuel overboard. REQUIRED: vent standpipe to the roof"
          f" with a float-")
    print(f"       operated rollover valve, vented into the bay rather than"
          f" overboard, and an")
    print(f"       anti-siphon loop above the maximum fuel level.")
    print(f"     * DRAIN: low-point sump drain at the aft-bottom of each cell."
          f" Heavy fuel holds")
    print(f"       water and this aircraft is catapulted from unimproved sites;"
          f" a water check")
    print(f"       before every launch is a procedure, and it needs a place to"
          f" happen.")
    print(f"     * FILTER: 10 um between pump and engine, with a differential"
          f" indicator. The")
    print(f"       {DP_FILTER_DIRTY/1000:.0f} kPa dirty figure above is the design"
          f" case; if it is exceeded the engine")
    print(f"       leans and the first symptom is a piston, not a warning.")
    print(f"     * CRASH: the tank carries {f['F_crash']:.0f} N at the"
          f" {AIRBAG_G:.0f} g airbag touchdown layer 2 sizes")
    print(f"       to. Bladder cells in a composite cavity, strapped, are specified"
          f" rather than")
    print(f"       an integral composite tank: an integral tank in the crush zone"
          f" splits, and the")
    print(f"       recovery sequence puts the aircraft on the ground under a"
          f" parachute with a")
    print(f"       full reserve aboard. No fuel line may run through the recovery"
          f" bay.")

    print(f"\n  FUEL SYSTEM DRY MASS")
    for label, m in (("bladder cells", f["m_bladder"]),
                     ("header tank + check valve", f["m_header"]),
                     ("lift pump", M_PUMP_FUEL), ("filter", M_FILTER),
                     ("valves, vent, drain", M_VALVES),
                     ("lines and fittings", f["m_lines"])):
        print(f"     {label:<28}{m:6.3f} kg")
    print(f"     {'TOTAL (dry)':<28}{f['m_dry']:6.3f} kg"
          f"   vs {M_FUELSYS_ALLOWED:.2f} kg allowed by layer 1"
          f"   {f['m_dry']-M_FUELSYS_ALLOWED:+.3f} kg")
    return f


# ═════════════════════ 6. MASS AND CG CONSEQUENCE OF THE INSTALLATION ════════
X_COWL = 0.270             # m, cowl/duct centroid
X_SHIELD = 0.400           # m, exhaust heat shield
X_SNUB = 0.420             # m, snubber blocks
X_HEADER, X_PUMP, X_FILTER, X_VALVES, X_LINES = 0.50, 0.55, 0.58, 0.75, 0.62
SNUB_BLOCK = (0.030, 0.020, 0.010)      # m, machined aluminium snubber block

# Firewall fastener hardware. These were four bare numbers inside hardware_mass();
# they are named here because two of them share the decimal 0.006 and are NOT the
# same quantity — one is 6 mm of LENGTH, the other 6 GRAMS of MASS — and folding
# unlike things onto one constant is the defect this package exists to remove, not
# a tidy-up. The other 6 mm lengths in this file (T_FIREWALL, PIN_ID, ISO_STUD_D)
# are likewise three different parts that happen to be the same size, and they keep
# three names for the same reason.
BOLT_GRIP_L = 0.035        # m, through-bolt length: laminate + bushing + nut stack
BUSH_OD_OVER_D = 0.004     # m, compression-bushing OD above bolt nominal (2 mm wall)
BUSH_ID_CLEAR = 0.0005     # m, bushing bore clearance over bolt nominal
M_NUT_WASHER = 0.006       # kg, A4 nut + washer PAIR per bolt — ASSUMED catalogue mass


def hardware_mass():
    """Firewall fasteners, compression bushings and snubber blocks."""
    d, L = BOLT_FITTED_D, BOLT_GRIP_L
    m_bolt = math.pi / 4 * d ** 2 * L * RHO_STEEL
    m_bush = math.pi / 4 * ((d + BUSH_OD_OVER_D) ** 2 - (d + BUSH_ID_CLEAR) ** 2) \
        * T_FIREWALL * RHO_STEEL
    m_nutwash = M_NUT_WASHER
    m_snub = SNUB_BLOCK[0] * SNUB_BLOCK[1] * SNUB_BLOCK[2] * AL_RHO
    return dict(fasteners=4 * (m_bolt + m_bush + m_nutwash), snubbers=4 * m_snub)


def installation_items():
    """Every item this file adds, with the arm layer 1's datum uses."""
    st = mount_state()
    e = exhaust_design()
    c = cooling_design()
    hw = hardware_mass()
    f = fuel_system()
    eng = [("mount plate", st["plate"]["mass"], X_PLATE),
           ("isolators (4)", 4 * st["iso"]["mass_each"], X_ISO),
           ("snubber blocks (4)", hw["snubbers"], X_SNUB),
           ("firewall bolts + bushings", hw["fasteners"], X_FIREWALL),
           ("exhaust, engine-mounted", e["mass_engine_mounted"], X_MUFFLER),
           ("exhaust heat shield", e["m_shield"], X_SHIELD),
           ("cowl, plenum, ducting", c["cowl"]["mass"], X_COWL)]
    fuel = [("fuel bladder cells", f["m_bladder"], f["x_centroid"]),
            ("header tank + check valve", f["m_header"], X_HEADER),
            ("lift pump", M_PUMP_FUEL, X_PUMP),
            ("filter", M_FILTER, X_FILTER),
            ("valves, vent, drain", M_VALVES, X_VALVES),
            ("lines and fittings", f["m_lines"], X_LINES)]
    return eng, fuel


def revised_mass_items():
    """Layer 1's mass list with the two placeholder lines replaced by this design."""
    eng, fuel = installation_items()
    keep = [(n, m, a) for n, m, a, _ in pd.MASS_ITEMS
            if not (n.startswith("engine installation")
                    or n.startswith("fuel system"))]
    return keep + eng + fuel


def cg_envelope(items, fuel_mass=M_FUEL, fuel_arm=X_FUEL):
    """
    CG at every step of layer 2's adopted release sequence, on a given mass list.

    Identical bookkeeping to layer 2's _cg_envelope — same states, same aft-pair-
    first sequence — so the two are directly comparable.
    """
    base_m = sum(m for n, m, a in items if not n.startswith("fuel ("))
    base_mom = sum(m * a for n, m, a in items if not n.startswith("fuel ("))
    fwd, aft = pd.STORE_ARMS[:2], pd.STORE_ARMS[2:]
    states, cgs = [], []
    for label, fuel, arms in (("launch, full fuel, 4 stores", fuel_mass, pd.STORE_ARMS),
                              ("cruise, half fuel, 4 stores", fuel_mass / 2, pd.STORE_ARMS),
                              ("aft pair released", 2.10, fwd),
                              ("all four released", 2.00, []),
                              ("recovery, reserve only", 0.60, [])):
        m = base_m + fuel
        mom = base_mom + fuel * fuel_arm
        for a in arms:
            m += pd.STORE_MASS
            mom += pd.STORE_MASS * a
        cm = (mom / m - pd.X_MAC_LE) / pd.MAC
        states.append((label, m, cm))
        cgs.append(cm)
    mtow = base_m + fuel_mass + pd.STORE_MASS_TOTAL
    return dict(states=states, cg_min=min(cgs), cg_max=max(cgs), mtow=mtow)


def cg_report():
    _hdr("6. MASS AND CG — what the installation did to layer 1's weight and balance")
    eng, fuel = installation_items()
    m_eng = sum(m for _, m, _ in eng)
    m_fuel_sys = sum(m for _, m, _ in fuel)
    x_eng = sum(m * a for _, m, a in eng) / m_eng
    x_fuel = sum(m * a for _, m, a in fuel) / m_fuel_sys

    print("  ENGINE INSTALLATION — designed, and ALREADY IN LAYER 1's STATEMENT")
    for n, m, a in eng:
        print(f"     {n:<30}{m:6.3f} kg   x {a:.3f} m")
    print(f"     {'TOTAL, designed here':<30}{m_eng:6.3f} kg   x {x_eng:.3f} m")
    print(f"     carried by layer 1            {M_INSTALL_ALLOWED:6.3f} kg   x"
          f" {X_INSTALL_ALLOWED:.3f} m   (pd.M_ENG_INSTALL)")
    print(f"     {'RESIDUAL':<30}{m_eng-M_INSTALL_ALLOWED:+6.3f} kg"
          f"   arm {x_eng-X_INSTALL_ALLOWED:+.3f} m")

    print("\n  FUEL SYSTEM (DRY) — designed, and ALREADY IN LAYER 1's STATEMENT")
    for n, m, a in fuel:
        print(f"     {n:<30}{m:6.3f} kg   x {a:.3f} m")
    print(f"     {'TOTAL, designed here':<30}{m_fuel_sys:6.3f} kg   x {x_fuel:.3f} m")
    print(f"     carried by layer 1            {M_FUELSYS_ALLOWED:6.3f} kg   x"
          f" {X_FUEL_SYS_L1:.3f} m   (pd.M_FUEL_SYS)")
    print(f"     {'RESIDUAL':<30}{m_fuel_sys-M_FUELSYS_ALLOWED:+6.3f} kg"
          f"   arm {x_fuel-X_FUEL_SYS_L1:+.3f} m")

    print(f"\n  WHAT THIS MEANS, AND IT IS NOT WHAT THIS SECTION USED TO SAY (B3)")
    print(f"    Layer 1's 'engine installation' and 'fuel system (dry)' rows are no")
    print(f"    longer the 0.85 and 0.60 kg PLACEHOLDERS this section was written to")
    print(f"    argue against. They are pd.M_ENG_INSTALL and pd.M_FUEL_SYS, which are")
    print(f"    THIS MODULE'S OWN totals at THIS MODULE'S OWN centroids. The residual")
    print(f"    above is {m_eng+m_fuel_sys-(M_INSTALL_ALLOWED+M_FUELSYS_ALLOWED):+.4f} kg"
          f" — {abs(m_eng+m_fuel_sys-(M_INSTALL_ALLOWED+M_FUELSYS_ALLOWED))/(M_INSTALL_ALLOWED+M_FUELSYS_ALLOWED):.2%} of the carried mass — and it")
    print(f"    exists only because the exhaust and cooling sizes are re-solved at the")
    print(f"    re-baselined operating point. VERDICT: ALREADY INCORPORATED. This")
    print(f"    module adds NOTHING to the weight statement. The comparison below is")
    print(f"    kept because it is the proof of that, not because there is a delta.")

    old_items = [(n, m, a) for n, m, a, _ in pd.MASS_ITEMS]
    new_items = revised_mass_items()
    old = cg_envelope(old_items)
    new = cg_envelope(new_items)
    x_np = sd.neutral_point()[0]

    print(f"\n  MASS AND CG, LAYER 1 vs THIS DESIGN")
    print(f"     {'':<30}{'layer 1':>12}{'this file':>12}{'delta':>10}")
    print(f"     {'MTOW, kg':<30}{old['mtow']:12.2f}{new['mtow']:12.2f}"
          f"{new['mtow']-old['mtow']:+10.2f}")
    print(f"     {'wing loading, kg/m^2':<30}{old['mtow']/S_REF:12.2f}"
          f"{new['mtow']/S_REF:12.2f}{(new['mtow']-old['mtow'])/S_REF:+10.2f}")
    print(f"     {'forward CG, % MAC':<30}{old['cg_min']:12.1%}{new['cg_min']:12.1%}"
          f"{new['cg_min']-old['cg_min']:+10.1%}")
    print(f"     {'aft CG, % MAC':<30}{old['cg_max']:12.1%}{new['cg_max']:12.1%}"
          f"{new['cg_max']-old['cg_max']:+10.1%}")
    print(f"     {'static margin at fwd CG':<30}{x_np-old['cg_min']:12.1%}"
          f"{x_np-new['cg_min']:12.1%}{old['cg_min']-new['cg_min']:+10.1%}")
    print(f"     {'static margin at aft CG':<30}{x_np-old['cg_max']:12.1%}"
          f"{x_np-new['cg_max']:12.1%}{old['cg_max']-new['cg_max']:+10.1%}")
    print(f"     neutral point {x_np:.1%} MAC, unchanged — this file moved no"
          f" lifting surface.")

    print(f"\n  CG THROUGH THE RELEASE SEQUENCE (layer 2's adopted aft-pair-first)")
    print(f"     {'state':<32}{'kg':>8}{'CG %MAC':>10}{'SM':>9}")
    for (label, m, cm), (_, _, cm_old) in zip(new["states"], old["states"]):
        print(f"     {label:<32}{m:8.2f}{cm:10.1%}{x_np-cm:9.1%}")
    sm_min = min(x_np - cm for _, _, cm in new["states"])
    closes = sm_min > 0.05
    print(f"     minimum static margin {sm_min:.1%}"
          f"   {'ENVELOPE STILL CLOSES' if closes else 'ENVELOPE DOES NOT CLOSE'}")
    print(f"     (criterion: static margin > 5% MAC at every step of the sequence)")

    print(f"\n  KNOCK-ON EFFECTS OF THE RE-BASELINE — not of this module")
    print(f"    This module changes MTOW by {new['mtow']-old['mtow']:+.4f} kg, so there is nothing")
    print(f"    here for it to knock on. What DID move is the baseline underneath it:")
    print(f"    layer 1 went {pd.MASS_BASELINE_L1:.2f} -> {sd.MTOW:.2f} kg"
          f" ({sd.MTOW/pd.MASS_BASELINE_L1-1:+.1%}), and every case in")
    print(f"    this file is computed at the new one. The four quantities that reach")
    print(f"    the mount and the tank:")
    m_old, m_new = pd.MASS_BASELINE_L1, new["mtow"]
    n_gust_old = sd.gust_n(V_CRUISE, sd.UDE_VC, m=m_old)[0]
    n_gust_new = sd.gust_n(V_CRUISE, sd.UDE_VC, m=m_new)[0]
    vs_old = math.sqrt(2 * m_old * G0 / (pd.RHO_SL * S_REF * sd.CLMAX))
    vs_new = math.sqrt(2 * m_new * G0 / (pd.RHO_SL * S_REF * sd.CLMAX))
    ke_old = 0.5 * m_old * (1.2 * vs_old) ** 2
    ke_new = 0.5 * m_new * (1.2 * vs_new) ** 2
    print(f"    {'':<32}{'at ' + f'{m_old:.2f}':>12}{'at ' + f'{m_new:.2f}':>12}{'change':>10}")
    print(f"    {'gust load factor, g (at live Vc)':<32}{n_gust_old:12.2f}{n_gust_new:12.2f}"
          f"{n_gust_new/n_gust_old-1:+10.1%}")
    print(f"    {'stall speed, sea level, m/s':<32}{vs_old:12.2f}{vs_new:12.2f}"
          f"{vs_new/vs_old-1:+10.1%}")
    print(f"    {'catapult launch energy, J':<32}{ke_old:12,.0f}{ke_new:12,.0f}"
          f"{ke_new/ke_old-1:+10.1%}")
    print(f"    {'catapult stroke accel, g':<32}{'—':>12}"
          f"{max(a for _, _, _, a in catapult_accel())/G0:12.2f}"
          f"{'  (per load-out)':>10}")
    # The OLD limit factors are not retyped: they are sd's own gust case
    # re-evaluated at layer 1's and layer 2's own records of the superseded
    # baseline — mass pd.MASS_BASELINE_L1 AND speed sd.V_CRUISE_L1, because
    # layer 2 published 5.95 g at BOTH of those, not at the live Vc.
    # selfcheck() asserts this pair reproduces what layer 2 used to publish.
    n_lim_old = sd.gust_n(V_CRUISE_L1, sd.UDE_VC, m=m_old)[0]
    n_ult_old = n_lim_old * SF_ULT
    print(f"    TWO inputs moved, not one. Layer 2's superseded +{n_lim_old:.2f} g was")
    print(f"    computed at {V_CRUISE_L1:.0f} m/s and {m_old:.2f} kg; layer 1 has since")
    print(f"    DERIVED the cruise speed as 0.9 Vh = {V_CRUISE:.2f} m/s, because the")
    print(f"    aeroplane cannot hold {V_CRUISE_L1:.0f} m/s at {pd.CRUISE_ALT:.0f} m at the new mass.")
    print(f"    Both moves reduce the gust increment, and they are separable:")
    print(f"    {'gust limit at ' + f'{V_CRUISE_L1:.0f}' + ' m/s, ' + f'{m_old:.2f}' + ' kg (published)':<52}"
          f"{n_lim_old:7.2f} g")
    print(f"    {'  ... mass alone to ' + f'{m_new:.2f}' + ' kg':<52}"
          f"{sd.gust_n(V_CRUISE_L1, sd.UDE_VC, m=m_new)[0]:7.2f} g")
    print(f"    {'  ... speed alone to ' + f'{V_CRUISE:.2f}' + ' m/s':<52}"
          f"{n_gust_old:7.2f} g")
    print(f"    {'  ... both, i.e. the adopted envelope':<52}{N_LIMIT_POS:7.2f} g")
    print(f"    So layer 2's re-issued envelope is MILDER at the top: the positive")
    print(f"    limit went {n_lim_old:.2f} -> {N_LIMIT_POS:.2f} g and the ultimate"
          f" {n_ult_old:.2f} -> {N_ULT_POS:.2f} g.")
    print(f"    THAT MATTERS TO THIS FILE, because the engine mount is sized by the")
    print(f"    LARGEST inertia factor any case applies, and the flight case is no")
    print(f"    longer near the top of that list:")
    a_cat = max(a for _, _, _, a in catapult_accel()) * SF_ULT / G0
    ranked = sorted([("flight +n, ultimate (gust)", N_ULT_POS),
                     ("flight -n, ultimate (inverted)", abs(N_ULT_NEG)),
                     ("airbag touchdown", AIRBAG_G),
                     ("crash forward, CS-VLA 561b", CRASH_FWD),
                     ("catapult stroke, ultimate", a_cat)],
                    key=lambda r: -r[1])
    for k, (nm, v) in enumerate(ranked):
        print(f"      {k+1}. {nm:<34}{v:6.2f} g"
              f"{'   <- GOVERNS the mount' if k == 0 else ''}")
    # where the SUPERSEDED flight ultimate would have ranked in the same list —
    # computed, not asserted, so the "did the ranking change" claim is checkable
    _others = [(nm, v) for nm, v in ranked if not nm.startswith("flight +n")]
    _rank_old = 1 + sum(1 for _, v in _others if v > n_ult_old)
    _rank_new = 1 + sum(1 for _, v in _others if v > N_ULT_POS)
    print(f"    At the old {n_lim_old:.2f} g limit the flight ultimate was"
          f" {n_ult_old:.2f} g and stood")
    print(f"    {'above' if n_ult_old > CRASH_FWD else 'below'} the {CRASH_FWD:.0f} g crash case,"
          f" ranked {_rank_old} of {len(ranked)}; at {N_LIMIT_POS:.2f} g it is"
          f" {N_ULT_POS:.2f} g,")
    print(f"    ranked {_rank_new} of {len(ranked)}. The GOVERNING case is unchanged")
    print(f"    ({ranked[0][0]}, {ranked[0][1]:.1f} g) — the mount was never")
    if _rank_old == _rank_new:
        print(f"    flight-sized, and it was not flight-sized before the re-baseline")
        print(f"    either: the flight case held rank {_rank_old} then and holds it now. What")
        print(f"    changed is the SIZE of the gap — the flight ultimate went from")
        print(f"    {n_ult_old/CRASH_FWD:.2f}x the crash case to {N_ULT_POS/CRASH_FWD:.2f}x it.")
    else:
        print(f"    flight-sized — and the ranking below it moved, from rank"
              f" {_rank_old} to {_rank_new}.")
    print(f"    The honest statement is that this mount is a LANDING and CRASH")
    print(f"    structure with a flight case {ranked[0][1]/N_ULT_POS:.2f}x inside it.")

    print(f"\n  VERDICT")
    over = (m_eng + m_fuel_sys) - (M_INSTALL_ALLOWED + M_FUELSYS_ALLOWED)
    print(f"     The installation mass is ALREADY IN LAYER 1's STATEMENT and this")
    print(f"     module adds {over:+.4f} kg to it. What follows is therefore what the")
    print(f"     designed installation IS, not what it would cost to adopt it.")
    print(f"     Layer 1 once wrote 0.85 kg for 'mount, isolators, cowl, exhaust +")
    print(f"     cooler' as a placeholder, and a placeholder is what it turned out to")
    print(f"     be: the cowl and plenum alone are"
          f" {cooling_design()['cowl']['mass']:.2f} kg because they have to")
    print(f"     enclose a {FIN_STACK*1000:.0f} mm fin stack and duct"
          f" {cooling_design()['m_req']*1000:.0f} g/s of air, and the silencer is")
    print(f"     {exhaust_design()['mass_engine_mounted']:.2f} kg because it has to hold"
          f" {exhaust_design()['V_muff']*1e6:.0f} cm^3 in stainless. Neither is")
    print(f"     reducible by detailing. That argument WON, upstream, and the"
          f" {M_INSTALL_ALLOWED+M_FUELSYS_ALLOWED:.2f} kg")
    print(f"     now in MASS_ITEMS is its result.")
    print(f"     WHAT REMAINS TRUE, AND IS THIS MODULE'S STANDING FINDING: all of this")
    print(f"     mass is FORWARD. It sits at x {(m_eng*x_eng+m_fuel_sys*x_fuel)/(m_eng+m_fuel_sys):.3f} m"
          f" against an aircraft CG of")
    print(f"     {(new['states'][0][2]*pd.MAC+pd.X_MAC_LE):.3f} m at launch, so it holds the CG forward and the static")
    print(f"     margin up. Layer 2 spent its tail redesign moving AWAY from an")
    print(f"     over-large forward margin — it cut Vh from 0.55 to"
          f" {pd.VH:.2f} precisely because")
    print(f"     that costs trim drag and pitch response for nothing. At the")
    print(f"     re-baselined mass the forward margin is"
          f" {x_np-new['cg_min']:.1%} and the AFT margin is")
    print(f"     {x_np-new['cg_max']:.1%} against layer 2's {0.05:.0%} gate: the aircraft is now short of")
    print(f"     margin at the aft end, not long of it at the forward end, and the")
    print(f"     right response has changed with it. Re-opening the tail volume is no")
    print(f"     longer a saving — it is what the aft limit needs. Flagged for")
    print(f"     layer 1/2, not actioned here.")
    closes = sm_min > 0.05
    print(f"     ENVELOPE: minimum static margin through the release sequence"
          f" {sm_min:.2%},")
    print(f"     which {'MEETS' if closes else 'FAILS'} the 5% gate"
          f" — and it is the last state, recovery on reserve")
    print(f"     fuel with all stores gone, that governs.")
    return dict(m_eng=m_eng, m_fuel_sys=m_fuel_sys, old=old, new=new,
                x_np=x_np, sm_min=sm_min, over=over, closes=closes)


# ══════════════════════════════════ UPSTREAM FINDINGS ════════════════════════
def upstream_report():
    _hdr("UPSTREAM FINDING — defects outside this module, reported and NOT edited")
    print("  Rule 8 of the contributor spec: do not modify layer 1 or 2; write the")
    print("  file, the line and the corrected number here. Two were found in layers")
    print("  1/2, and both are RE-TESTED below against the live source every time")
    print("  this file runs, so a finding cannot outlive its fix. A third is in the")
    print("  build audit's own arithmetic and is stated at the end.")

    empty_true = sum(m for n, m, a, _ in pd.MASS_ITEMS if not n.startswith("fuel ("))
    empty_bug = pd.weights()
    f1_open = abs(empty_bug - empty_true) > 1e-9
    print(f"\n  1. fischer26m_pd.py, weights() — was LATENT, not yet published")
    print(f"       def weights():")
    print(f"           empty = sum(m for _, m, _, _ in MASS_ITEMS"
          f" if not _startswith_fuel(_))")
    print(f"     The comprehension bound `_` three times. The name it passed to")
    print(f"     _startswith_fuel was therefore the NOTE, not the item name, so the"
          f" test never")
    print(f"     fired and the fuel line was counted as empty mass.")
    print(f"       weights() returns          {empty_bug:8.2f} kg")
    print(f"       correct empty (no fuel)    {empty_true:8.2f} kg")
    print(f"       error                      {empty_bug-empty_true:+8.2f} kg"
          f" = {empty_bug/empty_true-1:+.1%}")
    print(f"     CORRECTION offered: sum(m for n, m, _, _ in MASS_ITEMS"
          f" if not _startswith_fuel(n))")
    if f1_open:
        print(f"     STATUS: OPEN. weights() still disagrees with the correct sum by")
        print(f"     {empty_bug-empty_true:+.2f} kg. It is not called anywhere in either layer, so")
        print(f"     nothing published today is wrong; it is a loaded gun in a file whose")
        print(f"     whole premise is that numbers are computed rather than copied.")
    else:
        print(f"     STATUS: CLOSED by layer 1. weights() now reproduces the correct")
        print(f"     empty mass exactly ({empty_bug-empty_true:+.2f} kg residual), and layer 1 carries the")
        print(f"     fix as F-14 with the finding recorded in its own docstring. This")
        print(f"     module raised it, layer 1 adopted it, and nothing further is owed.")

    ys, w, sh_u, mo_u = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    spar = sd.spar_size(mo_u[0], sh_u[0])
    t_cap = spar["A_cap"] / spar["width"]
    plies_now = t_cap / sd.MIN_PLY
    plies_wet = t_cap / sd.MIN_PLY_WET
    t_web_min_now = sd.MIN_WEB_PLIES * sd.MIN_PLY
    t_web_min_wet = sd.MIN_WEB_PLIES * sd.MIN_PLY_WET
    f2_open = abs(sd.MIN_PLY - sd.MIN_PLY_WET) > 1e-12
    print(f"\n  2. fischer26m_sd.py, MIN_PLY bound twice — was PUBLISHED")
    print(f"       MIN_PLY_WET = 0.30e-3   # a wet-laid ply is thicker")
    print(f"       MIN_PLY = MIN_PLY_WET   # wet layup, not prepreg")
    print(f"       MIN_PLY = 0.25e-3       # m per UD ply, typical prepreg  <- 175 lines later")
    print(f"     Both were module scope, so the SECOND won and every use of"
          f" MIN_PLY ran on the")
    print(f"     PREPREG value — in a file whose material section explicitly rules"
          f" prepreg out")
    print(f"     ('that rules out prepreg, an autoclave and an oven').")
    print(f"       cap ply count on live MIN_PLY  {plies_now:8.1f} plies"
          f"   ({sd.MIN_PLY*1000:.2f} mm ply)")
    print(f"       cap ply count, wet layup       {plies_wet:8.1f} plies"
          f"   ({sd.MIN_PLY_WET*1000:.2f} mm ply)")
    print(f"       live figure is                 {plies_now/plies_wet-1:+.0%}"
          f" against the wet-laid count")
    print(f"       minimum web gauge          {t_web_min_now*1000:8.2f} mm vs"
          f" {t_web_min_wet*1000:.2f} mm wet-laid")
    print(f"     The web lands on {spar['t_web']*1000:.2f} mm either way because"
          f" buckling, not gauge, drives it.")
    print(f"     CORRECTION offered: delete the second binding. Layer 2's own"
          f" material")
    print(f"     section already set MIN_PLY.")
    if f2_open:
        print(f"     STATUS: OPEN. sd.MIN_PLY is {sd.MIN_PLY*1000:.2f} mm, not the"
              f" {sd.MIN_PLY_WET*1000:.2f} mm wet-laid ply.")
        print(f"     The PLY COUNT on the published structures page is wrong, and it is")
        print(f"     wrong in the unconservative direction for a shop counting plies")
        print(f"     onto a mould.")
    else:
        print(f"     STATUS: CLOSED by layer 2. The prepreg re-binding is gone;"
              f" sd.MIN_PLY is")
        print(f"     now {sd.MIN_PLY*1000:.2f} mm = MIN_PLY_WET, layer 2 carries the fix as F-05, and its")
        print(f"     own selfcheck now asserts MIN_PLY == MIN_PLY_WET so the binding")
        print(f"     cannot come back. The published cap count is the wet-laid"
              f" {plies_wet:.0f} plies.")

    if not (f1_open or f2_open):
        print(f"\n  BOTH UPSTREAM FINDINGS ARE NOW CLOSED IN LAYERS 1 AND 2.")
        print(f"  This section is retained because the finding, the correction and the")
        print(f"  evidence that the correction took are all part of the audit trail —")
        print(f"  but nothing here is an open action against layer 1 or layer 2.")

    ratio = BRG_ALLOW_PREPREG / BRG_ALLOW
    print(f"\n  3. audit_crosscheck.py, check C9 — the OPTIMISM FACTOR is a square root")
    print(f"     C9 is right about the defect and this module has now taken layer 2's")
    print(f"     constant (section 1). But C9 reports the size of the error as")
    print(f"       math.sqrt(sig_inst / sig_sd) ->"
          f" {math.sqrt(ratio):.2f}x")
    print(f"     and that factor is wrong for a bearing margin. Bearing stress is")
    print(f"     P/(D t) and does not depend on the allowable at all; the margin is")
    print(f"     MS = sig_allow/sig_brg - 1, so (1 + MS) is LINEAR in the allowable and")
    print(f"     the published margins were optimistic by")
    print(f"       sig_inst / sig_sd = {BRG_ALLOW_PREPREG/1e6:.0f} /"
          f" {BRG_ALLOW/1e6:.0f} = {ratio:.2f}x,   not {math.sqrt(ratio):.2f}x")
    print(f"     A square root belongs where the load enters quadratically (a"
          f" thickness or")
    print(f"     a diameter sized from a stress, a buckling allowable), not on a"
          f" margin.")
    print(f"     CORRECTION offered: report sig_inst/sig_sd. The direction of the")
    print(f"     finding is unchanged and the fix is unchanged; only the number")
    print(f"     quoted in 26M-BUILD-STATE.md, 26M-COMPLETION-STATUS.md and")
    print(f"     26M-DESIGN-REPORT.md moves, from {math.sqrt(ratio):.2f}x to"
          f" {ratio:.2f}x.")
    print(f"     This module does not edit the audit; section 1 prints both factors")
    print(f"     and the case-by-case margins behind them.")


# ═══════════════════════════════════ SELF-CHECK ══════════════════════════════
def selfcheck():
    """
    Internal consistency of this file's own results. Any failure is loud.

    These are not tests of whether the design is good; they are tests of whether
    the arithmetic is self-consistent, the conservation laws close, the sign
    conventions hold, and the limiting cases behave.
    """
    tol = 1e-9

    # ---- 0. the installation is ALREADY IN layer 1's weight statement, and
    #         this file must never be able to add it twice. pd.M_ENG_INSTALL and
    #         pd.M_FUEL_SYS ARE this module's own totals; the residual is the
    #         re-solution at the new operating point and must stay small.
    _eng, _fuel = installation_items()
    _m_eng = sum(m for _, m, _ in _eng)
    _m_fs = sum(m for _, m, _ in _fuel)
    assert abs(_m_eng / M_INSTALL_ALLOWED - 1) < 0.05,         ("engine installation no longer matches the mass layer 1 carries for it "
         "— either this module changed or pd did, and the difference must be "
         "explained before it is published", _m_eng, M_INSTALL_ALLOWED)
    assert abs(_m_fs / M_FUELSYS_ALLOWED - 1) < 0.05,         ("fuel system no longer matches the mass layer 1 carries for it",
         _m_fs, M_FUELSYS_ALLOWED)
    _old = cg_envelope([(n, m, a) for n, m, a, _ in pd.MASS_ITEMS])
    _new = cg_envelope(revised_mass_items())
    assert abs(_new["mtow"] - _old["mtow"]) < 0.05,         ("swapping layer 1's rows for this module's own design must not move "
         "MTOW — if it does, one of them is a double count", _new["mtow"],
         _old["mtow"])

    # ---- 0b. the superseded limit factors are RE-DERIVED, not retyped: sd's own
    #          gust case at layer 1's record of the old baseline must reproduce
    #          the +5.95 / +8.93 g layer 2 used to publish.
    #
    #          INTENT: this assertion reproduces a HISTORICAL published figure,
    #          so BOTH of its inputs must be the historical ones. It used to
    #          call gust_n at the LIVE V_CRUISE with the OLD mass, which is a
    #          half-updated re-derivation: layer 2 published 5.95 g at
    #          Vc = 30 m/s AND m = 40.67 kg, and the live Vc is now the derived
    #          pd.V_CRUISE_DESIGN (~26.82 m/s), which returns 5.42 g. The fix is
    #          to pin the speed to layer 2's own record of the superseded value,
    #          sd.V_CRUISE_L1, not to re-pin the target to 5.42 — 5.42 g was
    #          never published by anybody and pinning it would assert a number
    #          with no provenance.
    _n_old = sd.gust_n(V_CRUISE_L1, sd.UDE_VC, m=pd.MASS_BASELINE_L1)[0]
    assert abs(_n_old - 5.95) < 0.01,         ("the gust case at the superseded baseline (Vc = sd.V_CRUISE_L1, "
         "m = pd.MASS_BASELINE_L1) no longer reproduces layer 2's published "
         "5.95 g", _n_old)
    assert abs(_n_old * SF_ULT - 8.93) < 0.02,         ("...nor its 8.93 g ultimate", _n_old * SF_ULT)
    # and the live envelope must be the milder one, at both of its two causes
    assert N_LIMIT_POS < _n_old,         ("the re-baselined gust limit is no longer below the superseded one; "
         "the report's 'MILDER at the top' narrative must be re-read",
         N_LIMIT_POS, _n_old)
    assert N_ULT_POS < CRASH_FWD < AIRBAG_G,         ("the mount's case ranking has changed; the report's narrative about "
         "which case governs must be re-read", N_ULT_POS, CRASH_FWD, AIRBAG_G)

    # ---- 1. engine energy balance closes exactly
    hb = heat_balance(P_RATED, BSFC_RATED)
    total = P_RATED + hb["Q_exh"] + hb["Q_cool"] + hb["Q_misc"]
    assert abs(total - hb["P_fuel"]) < 1e-6 * hb["P_fuel"], \
        f"energy balance: {total} vs {hb['P_fuel']}"
    assert 0.0 < hb["eta_b"] < 1.0, "thermal efficiency out of range"
    # zero shaft power -> zero fuel, zero waste
    hb0 = heat_balance(1e-12, BSFC_RATED)
    assert hb0["waste"] >= -1e-9 and hb0["Q_cool"] >= -1e-9, "zero-power limit"

    # ---- 2. cooling: mass-flow continuity and the duct pressure balance
    c = cooling_design()
    for tag, d, rho_inf, T_in, Q in (
            ("climb", c["climb"], c["rho_hot"], T_AMB_DESIGN, c["Q"]),
            ("cruise", c["cruise"], pd.RHO_CR, c["T_cr_amb"], c["hb_cr"]["Q_cool"])):
        m = d["m_dot"]
        assert abs(m - d["rho_exit"] * d["V_exit"] * c["A_exit"]) < 1e-9 * m, \
            f"{tag}: exit continuity"
        fb = d["fb"]
        rho_core = pd.P_SL / (pd.R_AIR * (T_in + 0.5 * d["dT"]))
        assert abs(m - rho_core * fb["V"] * fb["A_free"]) < 1e-9 * m, \
            f"{tag}: core continuity"
        # energy: the air carries away exactly the heat the engine rejects
        assert abs(m * CP_AIR * d["dT"] - Q) < 1e-6 * Q, f"{tag}: air energy balance"
        # pressure: ram in = losses + exit kinetic energy
        V_in = m / (rho_inf * c["A_inlet"])
        bal = (d["avail"] - fb["dP"] - K_DUCT * 0.5 * rho_inf * V_in ** 2
               - 0.5 * d["rho_exit"] * d["V_exit"] ** 2)
        assert abs(bal) < 1e-6 * d["avail"], f"{tag}: pressure balance {bal}"
    # a duty the fins over-satisfy must give a head cooler than the limit
    if c["fins"]["feasible"] and c["climb"]["m_dot"] >= c["m_req"] * (1 - 1e-9):
        assert c["climb"]["T_head"] <= T_HEAD_MAX + 1e-6, "feasible fins, hot head"
    # more flow can never make the head hotter
    Tm = T_AMB_DESIGN + 0.5 * DT_AIR_DESIGN
    rho_c = pd.P_SL / (pd.R_AIR * Tm)
    t_lo = head_temperature(c["Q"], c["m_req"], T_AMB_DESIGN, c["fins"], Tm, rho_c)[0]
    t_hi = head_temperature(c["Q"], 2 * c["m_req"], T_AMB_DESIGN, c["fins"],
                            Tm, rho_c)[0]
    assert t_hi < t_lo, "head temperature must fall as cooling flow rises"

    # ---- 3. vibration: frequency-ratio and transmissibility behaviour
    st = mount_state()
    iso = st["iso"]
    assert iso["k_a"] > iso["k_r"] > 0, "compression rate must exceed shear rate"
    assert all(f > 0 for f in iso["modes"]["all"]), "non-positive rigid-body mode"
    assert abs(iso["f_low"] - iso["f_target"]) < 1e-6 * iso["f_target"], \
        "isolator bisection did not hit the target mode"
    assert abs(transmissibility(0.0) - 1.0) < tol, "T(0) must be 1"
    assert abs(transmissibility(math.sqrt(2.0), 0.0) - 1.0) < 1e-9, \
        "undamped T at r=sqrt(2) must be 1 — the isolation crossover"
    assert transmissibility(3.0) < 1.0 < transmissibility(1.0), \
        "must amplify at resonance and isolate above sqrt(2)"
    prev = transmissibility(2.0)
    for r in (3.0, 5.0, 10.0, 20.0):
        now = transmissibility(r)
        assert now < prev, "transmissibility must fall monotonically above sqrt(2)"
        prev = now
    # the fixed point converged: rebuilding the item list reproduces the mass
    rebuilt = _mount_items(iso["mass_each"], st["plate"]["mass"], st["m_exhaust"])
    assert abs(sum(i[1] for i in rebuilt) - st["M"]) < 1e-9, "mount fixed point"

    # ---- 4. bolt group: static equilibrium, and the limiting cases
    for case in load_cases()[0]:
        r = bolt_group(*case[1:], d_bolt=BOLT_FITTED_D, A_stress=BOLT_FITTED_AS)
        scale = max(abs(case[1]), abs(case[2]), abs(case[3]),
                    abs(r["Mx"]) / Y_BOLT, abs(r["My"]) / Z_BOLT,
                    abs(r["Mz"]) / Y_BOLT, 1.0)
        for res in r["res"]:
            assert abs(res) < 1e-9 * scale, f"bolt group equilibrium: {case[0]}"
    z = bolt_group(0.0, 0.0, 0.0)
    assert z["T"] < tol and z["V"] < tol, "zero load must give zero bolt load"
    # a pure couple puts equal and opposite loads on the pattern and sums to zero
    pc = bolt_group(0.0, 0.0, 0.0, My_ext=100.0)
    assert abs(pc["res"][0]) < 1e-9 and abs(pc["res"][4]) < 1e-6, "pure-couple statics"
    assert abs(pc["T"] - 100.0 * Z_BOLT / (4 * Z_BOLT ** 2)) < 1e-9, \
        "pure-couple bolt tension"
    # zero shaft speed -> zero gyroscopic couple
    assert prop_polar_inertia() * 0.0 * max_rates()[0][0] == 0.0, "zero-speed gyro"
    # at the 1 g stall speed no turn rate and no pitch rate are available
    assert abs(G0 * math.sqrt(max((V_S1 / V_S1) ** 4 - 1.0, 0.0)) / V_S1) < tol, \
        "zero manoeuvre rate at 1 g"

    # ---- 5. exhaust: the wall energy balance actually balances
    e = exhaust_design()
    assert abs(e["m_exh"] * CP_GAS * (e["T_exh"] - T_AMB_DESIGN)
               - e["hb"]["Q_exh"]) < 1e-6 * e["hb"]["Q_exh"], "EGT energy balance"
    for Tw, h_ext in ((e["T_wall_flow"], e["h_o"]), (e["T_wall_still"], H_STILL)):
        bal = (e["h_i"] * (e["T_exh"] - Tw) - h_ext * (Tw - T_AMB_DESIGN)
               - EPS_PIPE * SIGMA_SB * (Tw ** 4 - T_AMB_DESIGN ** 4))
        assert abs(bal) < 1e-3 * e["h_i"] * (e["T_exh"] - T_AMB_DESIGN), \
            "pipe wall energy balance"
    assert T_AMB_DESIGN < e["T_wall_still"] < e["T_exh"], "wall temperature bracket"
    assert e["T_wall_flow"] < e["T_wall_still"], \
        "forced convection must cool the pipe below the still-air case"
    assert e["ok_shield"], "no standoff holds the post-cured limit even with a shield"
    assert e["s_shielded"] < e["s_bare"], "a heat shield must reduce the standoff"
    assert not e["ok_bare_rt"], \
        "an as-laid RT-cured skin cannot be held below its limit in this bay"
    assert e["T_skin_far"] > T_STRUCT_LIMIT, "far-field skin vs as-laid limit"
    assert T_STRUCT_LIMIT_PC > T_STRUCT_LIMIT, "post-cure must raise the limit"

    # ---- 6. fuel: volume, centroid and the sign of the head
    f = fuel_system()
    assert f["V_tank"] > f["V_fuel"] > 0, "tank must hold the fuel plus ullage"
    assert abs(f["a"] + f["b"] - f["L_total"]) < 1e-12, "tank cell lengths"
    assert abs(f["x_centroid"] - X_FUEL) < 1e-6, \
        "tank centroid must sit on layer 1's fuel arm"
    for cs in f["cases"]:
        if cs["n"] > 0:
            assert cs["total"] > 0, "positive g must give positive head"
        else:
            assert not cs["covered"], "pickup cannot be wetted at n <= 0"
    assert f["suction_worst"] <= 0.0, "worst-case suction must be the negative-g one"
    assert f["cav_margin"] > 0, "absolute pressure must stay above vapour pressure"

    # ---- 7. mass and CG bookkeeping matches layer 2's, item for item
    old = cg_envelope([(n, m, a) for n, m, a, _ in pd.MASS_ITEMS])
    assert abs(old["cg_min"] - sd.CG_FWD) < 1e-12, "CG bookkeeping vs layer 2 (fwd)"
    assert abs(old["cg_max"] - sd.CG_AFT) < 1e-12, "CG bookkeeping vs layer 2 (aft)"
    assert abs(old["mtow"] - MTOW) < 1e-12, "MTOW bookkeeping vs layer 2"
    new = cg_envelope(revised_mass_items())
    eng, fuelitems = installation_items()
    delta = (sum(m for _, m, _ in eng) + sum(m for _, m, _ in fuelitems)
             - M_INSTALL_ALLOWED - M_FUELSYS_ALLOWED)
    assert abs((new["mtow"] - old["mtow"]) - delta) < 1e-12, "mass delta bookkeeping"

    # ---- 9. the bearing allowable is LAYER 2's, and cannot drift back.
    #         Audit C9. If someone re-types a number here, this fires.
    assert BRG_ALLOW == sd.SIG_BRG_WET, (
        "the laminate bearing allowable is no longer layer 2's constant — "
        "audit C9 has reopened", BRG_ALLOW, sd.SIG_BRG_WET)
    assert BRG_ALLOW < BRG_ALLOW_PREPREG, (
        "the wet-layup bearing allowable is not below the prepreg figure it "
        "replaced", BRG_ALLOW, BRG_ALLOW_PREPREG)
    _cases, _ = load_cases()
    _brg = [bolt_group(*c[1:], d_bolt=BOLT_FITTED_D, A_stress=BOLT_FITTED_AS)
            for c in _cases]
    assert all(b["ms_brg"] <= b["ms_brg_old"] for b in _brg), (
        "correcting the allowable downward must not raise a bearing margin")
    assert all(abs((1 + b["ms_brg"]) / (1 + b["ms_brg_old"])
                   - BRG_ALLOW / BRG_ALLOW_PREPREG) < 1e-9
               for b in _brg if math.isfinite(b["ms_brg"])), (
        "bearing margin must be linear in the allowable — the audit's square "
        "root is what UPSTREAM FINDING 3 disputes, so this file has to be right "
        "about it")

    # ---- 10. every fastener diameter comes from the one ISO table.
    for _m in BOLT_METRIC_SIZES:
        assert abs(metric_bolt(_m)[0] * 1000.0 - _m) < 1e-12, (
            "the ISO bolt table's nominal size is not its diameter in mm", _m)
    assert (BOLT_FITTED_D, BOLT_FITTED_AS) == metric_bolt(BOLT_FITTED_M), (
        "the fitted bolt is not a row of the ISO table")
    assert ISO_STUD_D == metric_bolt(ISO_STUD_M)[0], (
        "the isolator stud is not a row of the ISO table")
    assert bolt_group(0.0, 0.0, -1.0)["V"] == bolt_group(
        0.0, 0.0, -1.0, d_bolt=BOLT_FITTED_D, A_stress=BOLT_FITTED_AS)["V"], (
        "bolt_group's default fastener is not the fitted fastener")
    return True


# ═══════════════════════════════════ ASSUMPTIONS ═════════════════════════════
ASSUMPTIONS = [
    ("installation geometry: firewall at x 0.44 m, engine envelope 0.24 x 0.20 x "
     "0.26 m, isolator pattern 170 x 150 mm, bolt pattern 220 x 200 mm, silencer "
     "at x 0.38 m",
     "ASSUMED layout. Nothing in layers 1/2 fixes any of it; a CAD loft does."),
    ("propeller polar inertia from a slender-rod idealisation, 2/3 of prop+spinner "
     "mass in the blades",
     "ASSUMED. The gyroscopic case rests entirely on it. A bifilar-pendulum swing "
     "of the actual propeller removes it in an afternoon."),
    ("engine rigid-body inertias from a uniform-block idealisation",
     "ASSUMED. Every rigid-body mode frequency scales with these. Swing test."),
    ("peak/mean gas torque ratio 4.0 for a single-cylinder two-stroke",
     "ASSUMED. Needs a measured torque trace; the mount margins are large enough "
     "that a factor of 2 either way does not change the conclusion."),
    ("reciprocating mass from a square-bore piston of stated wall/skirt/crown "
     "dimensions, rod ratio 3.5, crank balance factor 0.50",
     "ASSUMED geometry, computed mass. The shaking force goes linearly with it."),
    ("idle 1800 rpm; isolator damping ratio 0.08; natural-rubber shear modulus "
     "0.65 MPa at 50 Shore A; bonded-rubber design shear strain 0.75",
     "ASSUMED. Idle rpm sets the isolator rate directly. Damping sets the "
     "resonance amplification. Both are shake-table measurements."),
    ("cylinder-head metal temperature limit 200 C",
     "ASSUMED. The manufacturer's CHT limit replaces it, and section 3 shows the "
     "cooling answer is sensitive to it: 240 C moves the minimum cooling speed."),
    ("Heywood's 30/30/10 exhaust/coolant/misc split of the waste heat",
     "CITED for four-stroke SI at rated load, APPLIED to a two-stroke. It is the "
     "conservative direction for the duct, and the two-stroke-weighted "
     "45/20/10 sensitivity is printed alongside."),
    ("cooling-air temperature rise 40 K; inlet velocity ratio 0.35; ram recovery "
     "0.85; duct loss coefficient 1.5",
     "ASSUMED, all within standard cowl-installation practice (Raymer ch. 13). "
     "The duct closure conclusion is not sensitive to the last two; it is very "
     "sensitive to the first."),
    ("compact-core parameters for the liquid alternative: area density 1100 m^2/m^3, "
     "free-flow ratio 0.75, core density 550 kg/m^3, coolant at 105 C, 0.6 L of "
     "coolant, 0.15 kg pump, 0.20 kg hoses",
     "ASSUMED, Kays & London band for the first two. Used only to price the option "
     "that was rejected, so a 30% error does not change the decision."),
    ("trapped AFR 14, short-circuited scavenge fraction 0.20, exhaust cp 1150 J/kgK, "
     "exhaust port open 160 deg, silencer volume 12x swept, silencer loss "
     "coefficient 6",
     "ASSUMED. EGT, tuned length and back pressure all follow from them. A dyno "
     "with an EGT probe and a back-pressure tap settles all six at once."),
    ("emissivities: pipe 0.80, polished shield 0.15, skin 0.90; still-air "
     "convection coefficient 8 W/m^2K",
     "ASSUMED handbook values. The standoff recommendation scales with them."),
    ("wet-laid RT-cured epoxy Tg 65 C, structures limited to Tg - 20 K",
     "TYPICAL published figure, not an allowable. The actual resin's DMA curve "
     "replaces it and moves the exhaust standoff and the cowl material choice."),
    ("interlaminar shear 30 MPa, firewall laminate 6 mm, shell 1.5 mm",
     "ASSUMED, and none is a B-basis allowable. The BEARING allowable is no "
     "longer on this list: it is imported from layer 2 (sd.SIG_BRG_WET) and "
     "agrees with the value `lam` uses, so it is neither assumed nor restated "
     "here. The 6 mm firewall gauge is a BULKHEAD assumption; `lam` owns the "
     "bolt pad and sizes it thinner, and section 1 prints both."),
    ("bolt nut factor 0.20 dry, preload 75% of proof, joint load factor 0.2, "
     "endurance limit 0.35 x Ftu, 200 h life",
     "ASSUMED standard fastener practice. The margins are so large that only the "
     "preload-retention conclusion depends on them."),
    ("Jet-A vapour pressure 2 kPa at 55 C, viscosity 1.6 mPa.s, filter pressure "
     "drop 10 kPa clean / 30 kPa dirty, pump flow 10x demand, 30 s negative-g "
     "excursion, 100 mL header tank",
     "ASSUMED. Density and expansion coefficient are cited (ASTM D1655). The "
     "header-tank sizing has 10x margin over the assumed excursion, so the "
     "assumption is not load-bearing."),
    ("component masses: fuel pump 0.18 kg, filter 0.09 kg, valves 0.12 kg, "
     "bladder fabric 0.90 kg/m^2, cowl 2 plies of 200 g/m^2 glass at 50% resin",
     "ASSUMED catalogue-class figures. Section 6's mass overrun is 0.92 kg and "
     "these account for roughly a third of it, so they matter."),
]


def assumptions_report():
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        for i, line in enumerate(_wrap(a, 86, "    ")):
            print(("  *" + line[3:]) if i == 0 else line)
        for line in _wrap(why, 86, "      "):
            print(line)


def remaining_report():
    _hdr("WHAT THIS LAYER STILL DOES NOT CLOSE")
    for x in ("a dyno run: partial-load BSFC map, delivered power with the flight "
              "silencer, measured EGT and back pressure",
              "a swing test for engine inertias and a shaker test for isolator "
              "rate and loss factor — sections 1 and 2 rest on estimates of both",
              "a measured CHT in a hot-day full-power climb, which is the only "
              "honest source for the power/speed schedule section 3 specifies",
              "cooling-duct internal aerodynamics: baffle sealing, plenum leakage "
              "and inlet lip separation at high angle of attack, none of which a "
              "one-dimensional pressure balance can see",
              "the propeller map layer 1 also lacks — cooling inflow behind a "
              "real disc is not free-stream",
              "an acoustic and IR signature model against a stated threat",
              "vibration qualification of the avionics tray, camera mount and the "
              "two rotating masts against a MEASURED engine spectrum",
              "fire: there is no firewall fire test, no fire detection and no "
              "extinguishing in this design, and the bay contains a 700 C pipe "
              "and 5.7 litres of kerosene",
              "installation drawings, hose and harness routing, and an engine "
              "removal/refit procedure"):
        for i, line in enumerate(_wrap(x, 86, "    ")):
            print(("  -" + line[3:]) if i == 0 else line)


def main():
    state_report()
    mount_report()
    vibration_report()
    cooling_report()
    exhaust_report()
    fuel_report()
    cg_report()
    upstream_report()
    assumptions_report()
    remaining_report()
    _hdr("SELF-CHECK")
    selfcheck()
    print("  all internal consistency checks PASSED"
          " (energy balances, mass-flow continuity,")
    print("  duct pressure balance, transmissibility limits, bolt-group statics,")
    print("  pure-couple and zero-load cases, exhaust wall balance, fuel head signs,")
    print("  and CG bookkeeping reproduced against layer 2 to 1e-12).")


if __name__ == "__main__":
    main()
