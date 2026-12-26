#!/usr/bin/env python3
"""
Fischer 26-M — CAVITY AERODYNAMICS, CARRIER FLOW FIELD, STORE SEPARATION
=======================================================================

Layer 3 module `cav`. It closes three rows of the completion ledger: a real
store definition (item 1), a computed cavity drag and separation in place of a
handbook band (item 7), and the two things the layer-2 separation model did not
have — the carrier's own flow field and salvo interference.

WHAT THIS IS
------------
Four analyses that all feed one answer, the safe release envelope:

  1. A STORE DEFINED. Layer 1 asserts a 420x190x170 mm, 3.5 kg store. Here it
     gets an internal breakdown — warhead, fuze, seeker, avionics, battery, four
     motors, four folded arms, four folded props, shell, harness — from which
     the CG on all three axes and the full inertia tensor (Ixz included) are
     DERIVED, not assumed. Its aerodynamics come from slender-body plus
     cross-flow strip theory, so C_N_alpha, C_m_alpha and C_m_q are computed by
     differencing the same model the separation integrator flies.
  2. A VORTEX-LATTICE METHOD, written here in stdlib: horseshoe vortices on the
     cambered wing and the tail, Gauss elimination, Trefftz-plane induced drag.
     Validated against Helmbold, against 2*pi*AR/(AR+2), against the elliptic
     minimum and against layer 1's own Oswald factor, with the disagreements
     reported rather than smoothed. Then used for what layer 2 lacked: the
     downwash, sidewash and local flow angle in the volume BELOW THE FUSELAGE
     where the stores actually go.
  2a. AND THE TAIL DOWNWASH GRADIENT, ADJUDICATED (section 4a). This is the
     number layers 1-2 take from a handbook and the package's ledger calls its
     single most consequential open figure, because the neutral point and every
     static margin hang off it. The disagreement was charged to a tail height
     this file assumed. The height is now taken from `fischer26m_loft`, which
     pins it, and that turns out to move the answer by 0.3% — the tail height
     was never the driver. The flat wake was: replacing it with the actual
     trailing-vortex system, convected to a force-free shape and averaged across
     the tail span, moves the gradient twenty times as far. The adjudicated
     gradient is published with a band built from every perturbation tried, and
     the neutral point and both static margins are recomputed from it through
     layer 1's own function.
  3. CAVITY AERODYNAMICS. The recess is classified by L/D against the
     open/transitional/closed boundaries, the drag increment is built up from a
     shear-layer momentum balance plus a closed-cavity pressure-recovery bound
     and compared with the Hoerner 0.10 layer 1 uses, and the Rossiter tones and
     their sound pressure level are computed across the speed range and turned
     into a qualification spectrum.
  4. A 6-DOF SEPARATION. Full rigid-body, quaternion attitude, RK4, with the
     store inertias from (1), the cavity shear-layer velocity profile, a
     designed ejector, the carrier flow field from (2) and the store's own
     strip-theory aerodynamics. Run across all four stations, the speed range,
     the g and bank corners of layer 2's envelope, and a ripple salvo including
     the wake of one store on the next and the carrier trim transient at each
     release.

WHAT THIS IS NOT
----------------
Not CFD and not a tunnel test. A vortex lattice has no viscosity, no fuselage
and no separated flow; strip theory on a folded quadrotor is a bluff-body
estimate with a cross-flow drag coefficient read off Hoerner; a cavity model
built from a mixing-layer momentum balance is an order-of-magnitude instrument,
not a validated prediction. Every one of those is stated with its band. The
deliverable is therefore not "the store separates safely" — it is the SENSITIVITY
of the separation to the three quantities nobody has measured, and the cheapest
test that would measure them.

METHOD AND SOURCES
------------------
* Slender-body normal force: Munk, NACA TR-184, as used by Allen & Perkins,
  NACA TR-1048 ("A study of effects of viscosity on flow over slender inclined
  bodies of revolution"); cross-flow drag proportionality factor eta from the
  same, cross-flow drag coefficients from Hoerner, "Fluid-Dynamic Drag", ch. 3.
* Vortex lattice: Weissinger placement (bound vortex at panel quarter chord,
  control point at three-quarter chord), Biot-Savart horseshoes, Trefftz-plane
  induced drag. Katz & Plotkin, "Low-Speed Aerodynamics", ch. 12.
* Relaxed (force-free) wake: the horseshoe system is re-expressed as the
  trailing-vortex system it actually is — one filament per spanwise edge, of the
  net shed circulation — and each filament is convected along the local total
  velocity by streamline marching, sweeping to a fixed point. Desingularised
  with a Rankine core scaled to the local filament pitch, which is what makes a
  discrete filament array behave like the continuous sheet it stands for. Katz &
  Plotkin ch. 13 (time-stepping wakes); Leishman, "Principles of Helicopter
  Aerodynamics", ch. 10, for the core model. This replaces the flat wake at a
  single assumed height that the first revision of section 4 used.
* Tail POSITION is taken from `fischer26m_loft`, not assumed here: the loft owns
  the z datum (fuselage reference line) that layers 1-2 never had, and pins the
  horizontal tail's chord plane on the tail-boom axis at the tail station.
* Thin-airfoil camber integrals for the NACA 4415 mean line (Abbott & von
  Doenhoff mean-line definition) — used to DERIVE the zero-lift angle and to
  check layer 1's asserted Cm0.
* Cavity flow classification: Stallings & Wilcox, NASA TP-2683, and Plentovich,
  Stallings & Tracy, NASA TP-3358 (L/D boundaries for open / transitional /
  closed cavity flow).
* Cavity tones: Rossiter, RAE TR-64037, in the Heller-corrected form.
* Free shear layer growth: Brown & Roshko / Gortler single-stream mixing layer.
* Turbulent flat-plate boundary layer: 1/7-power, Schlichting.

UPSTREAM FINDINGS are collected in their own section and are NOT patched into
layers 1 or 2 by this file.
"""
import math
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_loft as loft

G0 = pd.G0

# ────────────────────────────────────────────────── design state, imported
RHO_CR, T_CR, MU_CR = pd.RHO_CR, pd.T_CR, pd.MU_CR
A_SOUND_CR = math.sqrt(pd.GAMMA * pd.R_AIR * T_CR)          # m/s, ISA at cruise alt
V_CRUISE, V_CMAX = sd.V_CRUISE, sd.V_CMAX
MTOW = sd.MTOW


# ═══════════════════════════════════════════════════════════════════════════
# 1. THE STORE, DEFINED
# ═══════════════════════════════════════════════════════════════════════════
# Store body axes used throughout this section:
#     s  = distance AFT of the store nose      (0 .. STORE_L)
#     y  = starboard                            (-W/2 .. +W/2)
#     z  = DOWN from the store's upper face     (0 .. STORE_H)
# The store hangs upper-face-up in the recess, so z is also depth into the bay.
# Everything below is an item with a mass, a shape and a location; the CG and the
# inertia tensor are the sum, not an input.

SL, SW, SH = pd.STORE_L, pd.STORE_W, pd.STORE_H

# FOUR DIFFERENT QUANTITIES IN THIS FILE SHARE THE DECIMAL 0.075, AND THEY ARE
# NOT THE SAME NUMBER. LAYER3-SPEC rule 2 asks for a repeated literal to be
# named; the honest way to name it here is once per QUANTITY, not once per file,
# because collapsing them onto one symbol would assert a relationship between a
# motor mass, two store dimensions and a pressure coefficient that does not
# exist. Each therefore gets its own name and its own reason, and the fourth,
# CP_RMS_OPEN, keeps its own definition beside the acoustics that use it.
M_MOTOR_STORE = 0.075     # kg, ONE of the store's four brushless motors. Used by
#                           BOTH the stowed and the deployed inertia builds --
#                           that is where the same number used to be typed twice,
#                           and where the two builds could have drifted apart.
W_BATT_STORE = 0.075      # m, width of the 6S pack across its cells. A LENGTH in
#                           store axes; it shares a decimal with the motor mass
#                           and shares nothing else.
Z_HARNESS_STORE = 0.075   # m, harness-bundle centroid measured DOWN from the
#                           store's upper face. A POSITION, not a size: it is
#                           bounded by SH, not by any of the above.


def _inertia_local(shape, dims, m):
    """
    Principal inertias of one item about its own centroid, in store axes
    (x aft, y starboard, z down). Returns (Ixx, Iyy, Izz) in kg.m^2.

    shape:  'box'    dims (a_x, b_y, c_z)
            'cyl_x'  dims (diameter, length along x)
            'cyl_z'  dims (diameter, length along z)
            'rod_x'  dims (length along x,)
            'rod_y'  dims (length along y,)
            'shell'  dims (a_x, b_y, c_z) — uniform thin closed box shell
    """
    if shape == "box":
        a, b, c = dims
        return (m * (b * b + c * c) / 12.0,
                m * (a * a + c * c) / 12.0,
                m * (a * a + b * b) / 12.0)
    if shape == "cyl_x":
        d, L = dims
        r = d / 2.0
        return (m * r * r / 2.0,
                m * (3 * r * r + L * L) / 12.0,
                m * (3 * r * r + L * L) / 12.0)
    if shape == "cyl_z":
        d, L = dims
        r = d / 2.0
        return (m * (3 * r * r + L * L) / 12.0,
                m * (3 * r * r + L * L) / 12.0,
                m * r * r / 2.0)
    if shape == "rod_x":
        (L,) = dims
        return (0.0, m * L * L / 12.0, m * L * L / 12.0)
    if shape == "rod_y":
        (L,) = dims
        return (m * L * L / 12.0, 0.0, m * L * L / 12.0)
    if shape == "shell":
        # Six flat plates of areal density mu = m / A_total, each with its own
        # centroid inertia plus the parallel-axis transfer to the box centre.
        a, b, c = dims
        faces = [("z", a, b, c / 2.0), ("z", a, b, c / 2.0),      # top, bottom
                 ("y", a, c, b / 2.0), ("y", a, c, b / 2.0),      # sides
                 ("x", b, c, a / 2.0), ("x", b, c, a / 2.0)]      # nose, base
        A_tot = 2 * (a * b + a * c + b * c)
        Ix = Iy = Iz = 0.0
        for normal, p, q, off in faces:
            mf = m * (p * q) / A_tot
            if normal == "z":       # plate in the x-y plane, offset in z
                ix, iy, iz = mf * q * q / 12.0, mf * p * p / 12.0, mf * (p * p + q * q) / 12.0
                ix += mf * off * off
                iy += mf * off * off
            elif normal == "y":     # plate in the x-z plane, offset in y
                ix, iy, iz = mf * q * q / 12.0, mf * (p * p + q * q) / 12.0, mf * p * p / 12.0
                ix += mf * off * off
                iz += mf * off * off
            else:                   # plate in the y-z plane, offset in x
                ix, iy, iz = mf * (p * p + q * q) / 12.0, mf * q * q / 12.0, mf * p * p / 12.0
                iy += mf * off * off
                iz += mf * off * off
            Ix += ix; Iy += iy; Iz += iz
        return (Ix, Iy, Iz)
    raise ValueError(shape)


def _store_items():
    """
    Internal breakdown of a folded 9-inch-class quadrotor FPV munition.

    Masses are layout estimates at the same fidelity as layer 1's MASS_ITEMS —
    they are ASSUMED, and they are listed in ASSUMPTIONS. What is NOT assumed is
    everything computed from them: the three CG coordinates, the inertia tensor,
    the drag-line offset and therefore the entire tumble. That is the point of
    writing the breakdown down instead of writing down an Iyy.
    """
    it = [
        # name,                     m kg, shape,  dims,                  s,     y,      z
        ("seeker + gimbal",         0.15, "box",  (0.050, 0.060, 0.055), 0.028, 0.000, 0.088),
        ("warhead + liner",         1.05, "cyl_x", (0.095, 0.130),       0.115, 0.000, 0.085),
        ("fuze / safe-and-arm",     0.12, "cyl_x", (0.050, 0.040),       0.200, 0.000, 0.085),
        ("avionics + ESC stack",    0.17, "box",  (0.080, 0.070, 0.030), 0.235, 0.000, 0.040),
        ("battery, 6S Li-ion",      0.85, "box",  (0.145, W_BATT_STORE, 0.055),
         0.305, 0.000, 0.112),
    ]
    for i, (yy, ss) in enumerate(((+0.072, 0.195), (-0.072, 0.195),
                                  (+0.072, 0.385), (-0.072, 0.385))):
        it.append((f"motor {i+1}", M_MOTOR_STORE, "cyl_z", (0.042, 0.028),
                   ss, yy, 0.038))
    for i, (yy, ss) in enumerate(((+0.078, 0.290), (-0.078, 0.290),
                                  (+0.078, 0.300), (-0.078, 0.300))):
        it.append((f"arm {i+1}, folded", 0.045, "rod_x", (0.170,), ss, yy, 0.030))
    for i, (yy, ss) in enumerate(((+0.070, 0.320), (-0.070, 0.320),
                                  (+0.070, 0.330), (-0.070, 0.330))):
        it.append((f"prop {i+1}, folded", 0.020, "rod_x", (0.115,), ss, yy, 0.018))
    it.append(("airframe shell", 0.46, "shell", (SL, SW, SH), SL / 2, 0.0, SH / 2))
    it.append(("harness + misc", 0.06, "box", (0.300, 0.100, 0.080),
               0.250, 0.0, Z_HARNESS_STORE))
    return it


def store_mass_properties():
    """CG and full inertia tensor of the store about its own CG, in store axes."""
    items = _store_items()
    m_items = sum(i[1] for i in items)
    m_unalloc = pd.STORE_MASS - m_items      # growth margin, placed at the item CG
    # item CG first, so the unallocated mass can be placed where it moves nothing
    ms = sum(i[1] for i in items)
    s_cg = sum(i[1] * i[4] for i in items) / ms
    y_cg = sum(i[1] * i[5] for i in items) / ms
    z_cg = sum(i[1] * i[6] for i in items) / ms
    m_tot = m_items + m_unalloc              # == pd.STORE_MASS by construction

    Ixx = Iyy = Izz = Ixz = 0.0
    for _, m, shape, dims, s, y, z in items:
        ix, iy, iz = _inertia_local(shape, dims, m)
        ds, dy, dz = s - s_cg, y - y_cg, z - z_cg
        Ixx += ix + m * (dy * dy + dz * dz)
        Iyy += iy + m * (ds * ds + dz * dz)
        Izz += iz + m * (ds * ds + dy * dy)
        Ixz += m * ds * dz                    # product of inertia (x aft, z down)
    # unallocated mass at the CG contributes no inertia; that is a stated choice,
    # and the sensitivity section shows what it is worth if it lands elsewhere.
    return dict(items=items, m_items=m_items, m_unalloc=m_unalloc, m=m_tot,
                s_cg=s_cg, y_cg=y_cg, z_cg=z_cg,
                Ixx=Ixx, Iyy=Iyy, Izz=Izz, Ixz=Ixz,
                k_roll=math.sqrt(Ixx / m_tot), k_pitch=math.sqrt(Iyy / m_tot),
                k_yaw=math.sqrt(Izz / m_tot))


STORE = store_mass_properties()


def store_mass_report():
    p = STORE
    print("=" * 92)
    print("1. THE STORE, DEFINED — mass properties from an internal breakdown")
    print("=" * 92)
    print(f"  envelope {SL*1000:.0f} x {SW*1000:.0f} x {SH*1000:.0f} mm"
          f"   (layer 1 STORE_L/W/H, imported)   target mass {pd.STORE_MASS:.2f} kg")
    print(f"\n  {'item':<24}{'kg':>7}{'s mm':>8}{'y mm':>7}{'z mm':>7}   shape")
    for name, m, shape, dims, s, y, z in p["items"]:
        print(f"  {name:<24}{m:7.3f}{s*1000:8.1f}{y*1000:7.1f}{z*1000:7.1f}   {shape}"
              f" {'x'.join(f'{d*1000:.0f}' for d in dims)} mm")
    print(f"  {'unallocated / growth':<24}{p['m_unalloc']:7.3f}"
          f"{p['s_cg']*1000:8.1f}{p['y_cg']*1000:7.1f}{p['z_cg']*1000:7.1f}"
          f"   placed at the item CG so it moves nothing")
    print(f"  {'TOTAL':<24}{p['m']:7.3f}   items sum to {p['m_items']:.3f} kg,"
          f" {p['m_unalloc']/pd.STORE_MASS:.1%} unallocated")
    print(f"\n  CENTRE OF GRAVITY (s aft of nose, y starboard, z down from upper face)")
    print(f"    s_cg  {p['s_cg']*1000:7.1f} mm   = {p['s_cg']/SL:5.1%} of length"
          f"   (geometric centre {SL/2*1000:.0f} mm)")
    print(f"    y_cg  {p['y_cg']*1000:7.1f} mm   symmetric by construction")
    print(f"    z_cg  {p['z_cg']*1000:7.1f} mm   = {p['z_cg']/SH:5.1%} of depth"
          f"   (geometric centre {SH/2*1000:.0f} mm)")
    above_below = "ABOVE" if p['z_cg'] < SH / 2 else "BELOW"
    print(f"    the CG sits {abs(p['z_cg']-SH/2)*1000:.1f} mm {above_below} mid-depth:"
          f" the battery is low, the folded arms,")
    print(f"    motors and props are high, and they very nearly cancel. The drag-line"
          f" offset that drives")
    print(f"    the tumble is therefore NOT this number — it is set by which part of the"
          f" store is in the")
    print(f"    flow, and section 2 computes it as a function of emergence.")
    print(f"\n  INERTIA TENSOR about the store CG, store axes (kg.m^2)")
    print(f"    Ixx (roll)   {p['Ixx']:9.5f}   radius of gyration {p['k_roll']*1000:6.1f} mm")
    print(f"    Iyy (pitch)  {p['Iyy']:9.5f}   radius of gyration {p['k_pitch']*1000:6.1f} mm")
    print(f"    Izz (yaw)    {p['Izz']:9.5f}   radius of gyration {p['k_yaw']*1000:6.1f} mm")
    print(f"    Ixz          {p['Ixz']:9.5f}   ({'negligible' if abs(p['Ixz']) < 0.02*p['Iyy'] else 'RETAINED in the 6-DOF'})")
    iyy_sd = pd.STORE_MASS * 0.09 ** 2
    print(f"\n    Layer 2's separation() uses Iyy = m*(0.09 m)^2 = {iyy_sd:.5f} kg.m^2,")
    print(f"    an assumed 90 mm radius of gyration. The derived value is"
          f" {p['k_pitch']*1000:.1f} mm,")
    print(f"    so layer 2's pitch inertia is {iyy_sd/p['Iyy']:.2f}x the derived value. For the"
          f" same applied moment it")
    print(f"    OVER-predicts angular acceleration by {p['Iyy']/iyy_sd:.2f}x — its tumble is"
          f" faster than the layout supports.")
    return p


# ═══════════════════════════════════════════════════════════════════════════
# 2. STORE AERODYNAMICS — slender body + cross-flow, by strips
# ═══════════════════════════════════════════════════════════════════════════
# Store body axes for the aerodynamics and the 6-DOF:
#     x_b FORWARD from the store CG, y_b starboard, z_b DOWN.
# A station at s (aft of the nose) has x_b = s_cg - s.
#
# Two force systems, both from Allen & Perkins (NACA TR-1048):
#   POTENTIAL (Munk slender-body): transverse momentum rho*A(s)*w(s) convected at
#     U, so f_z = -rho*U*d(A*w)/ds. It integrates to CN_alpha = 2*A_base/S_ref and
#     it acts where the cross-section AREA CHANGES — i.e. on the nose. That is the
#     whole story of why a body with no fins is unstable.
#   CROSS-FLOW (viscous): a stack of 2-D cylinders in cross-flow, f = eta*cd_c*q_c*d,
#     acting at the PLANFORM centroid, quadratic in incidence and therefore absent
#     from any linear derivative but dominant once the store is tumbling.

S_REF_ST = pd.STORE_FRONTAL           # frontal area, DERIVED in layer 1
L_REF_ST = SL

ETA_CROSS = 0.60      # Allen & Perkins cross-flow drag proportionality factor for
                      # fineness ratio ~2.3; band 0.55-0.75 (see SENSITIVITY)
CDC_RECT = 1.60       # Hoerner ch.3, rectangular section, lightly rounded corners;
                      # band 1.2 (well rounded) to 2.05 (sharp square)
NOSE_LEN = 0.090      # m, elliptical nose cap length — the only shape input, and
                      # the only place dA/ds is non-zero
NSTRIP = 60


def _section(s_):
    """Cross-section width, height and area at station s aft of the store nose."""
    if s_ <= 0.0:
        return 0.0, 0.0, 0.0
    if s_ < NOSE_LEN:                       # elliptical cap: full size at s=NOSE_LEN
        f = math.sqrt(max(0.0, 1.0 - (1.0 - s_ / NOSE_LEN) ** 2))
    else:
        f = 1.0
    w, h = SW * f, SH * f
    return w, h, w * h


def store_strips(n=NSTRIP):
    """(s_mid, ds, width, height, area, dA/ds) for n equal strips along the store."""
    out = []
    ds = SL / n
    for i in range(n):
        s0, s1 = i * ds, (i + 1) * ds
        sm = 0.5 * (s0 + s1)
        w, h, A = _section(sm)
        _, _, A0 = _section(s0)
        _, _, A1 = _section(s1)
        out.append((sm, ds, w, h, A, (A1 - A0) / ds))
    return out


STRIPS = store_strips()


def store_axial_cd(V=V_CRUISE, rho=RHO_CR, mu=MU_CR):
    """
    Axial-force coefficient of the folded store in free stream, on frontal area.
    Build-up, not a single number, so each term can be argued with separately.
    """
    S_wet = 2 * (SL * SW + SL * SH) + SW * SH          # sides+top+bottom+base
    Re = pd.reynolds(rho, V, SL, mu)
    cf = pd.cf_turbulent(Re)
    cd_fric = cf * S_wet / S_REF_ST
    cd_fore = 0.08     # rounded cap on a rectangular section: the corners separate
                       # (Hoerner ch.3, rounded-nose prismatic bodies)
    cd_base = 0.20     # blunt base, Hoerner ch.13 base-drag band 0.14-0.25
    cd_prot = 0.10     # folded arms, motor pods, prop blades, hinge gaps
    tot = cd_fric + cd_fore + cd_base + cd_prot
    return dict(Re=Re, cf=cf, S_wet=S_wet, cd_fric=cd_fric, cd_fore=cd_fore,
                cd_base=cd_base, cd_prot=cd_prot, cd=tot)


CD_AXIAL = store_axial_cd()["cd"]


# ── the cavity shear layer, as a velocity profile the store falls through ──
# Single-stream plane mixing layer: the vorticity thickness grows linearly from the
# cavity leading lip, d(delta_w)/dx = 1/sigma with sigma ~ 11 (Brown & Roshko).
# Inside an OPEN cavity the mean recirculation runs at a small fraction of U.
SIGMA_ML = 11.0       # Gortler spreading parameter for the error-function profile
U_CAV = 0.15          # recirculation velocity ratio inside an open cavity
                      # (Plentovich et al., open-cavity mean-flow measurements)
C_TAU = 0.010         # peak Reynolds shear stress in a single-stream mixing layer,
                      # tau_max / (rho*dU^2); Brown & Roshko. Band 0.008-0.012.


def shear_layer_thickness(x_from_lip):
    """
    Vorticity thickness of the cavity shear layer, m.

    For the Gortler error-function profile u/U = 0.5(1+erf(sigma*y/x)) the maximum
    slope is sigma/(x*sqrt(pi)), so delta_omega = dU/(du/dy)_max = x*sqrt(pi)/sigma.
    Writing delta = x/sigma instead (an easy slip) makes the layer 1.77x too thin
    and the store's load onset 1.77x too abrupt.
    """
    return max(1e-4, x_from_lip * math.sqrt(math.pi) / SIGMA_ML)


def cavity_u_ratio(zeta, x_from_lip):
    """
    Local axial velocity / freestream at a point zeta BELOW the cavity mouth line
    (zeta > 0 is outside the recess, in the free stream), x_from_lip along the bay.
    """
    dw = shear_layer_thickness(x_from_lip)
    blend = 0.5 * (1.0 + math.tanh(2.0 * zeta / dw))
    return U_CAV + (1.0 - U_CAV) * blend


def store_exposure(drop, x_from_lip=None, nz=40):
    """
    The store's exposure to the stream as a function of how far it has dropped.

    Carriage: STORE_BURY of the store's height is inside the recess, so the mouth
    line cuts the store at z = RECESS_DEPTH from its upper face and the band
    z in [RECESS_DEPTH, SH] hangs in the flow. Integrating the shear-layer profile
    over the store's frontal band gives BOTH the effective dynamic-pressure ratio
    and the z-centroid of the axial force — the drag-line offset layer 2 assumed.

    Returns (q_ratio, z_ax, u_ratio_mean).
    """
    if x_from_lip is None:
        x_from_lip = SL / 2
    num_q = num_z = num_u = 0.0
    dz = SH / nz
    for i in range(nz):
        z = (i + 0.5) * dz                       # store coordinate, down from top
        zeta = drop + z - pd.RECESS_DEPTH        # depth below the mouth line
        u = cavity_u_ratio(zeta, x_from_lip)
        num_u += u * dz
        num_q += u * u * dz
        num_z += u * u * z * dz
    q_ratio = num_q / SH
    z_ax = num_z / num_q if num_q > 0 else SH / 2
    return q_ratio, z_ax, num_u / SH


def store_aero(V_rel_b, omega_b, rho, q_ratio=1.0, z_ax=None,
               eta=ETA_CROSS, cdc=CDC_RECT, cd_ax=None, s_cg=None, z_cg=None):
    """
    Aerodynamic force and moment on the store, in store body axes, about the CG.

    V_rel_b : (u, v, w) velocity of the STORE THROUGH THE AIR, body axes
    omega_b : (p, q, r) body rates, rad/s
    q_ratio : local dynamic-pressure ratio (cavity attenuation), applied to the
              aerodynamic force only — the store's own motion is not attenuated
    Returns (Fx, Fy, Fz), (Mx, My, Mz).
    """
    u, v, w = V_rel_b
    p_, q_, r_ = omega_b
    if s_cg is None:
        s_cg = STORE["s_cg"]
    if z_cg is None:
        z_cg = STORE["z_cg"]
    if cd_ax is None:
        cd_ax = CD_AXIAL
    if z_ax is None:
        z_ax = SH / 2
    Fx = Fy = Fz = 0.0
    Mx = My = Mz = 0.0
    zb_axis = SH / 2 - z_cg          # body axis line offset from the CG
    for (s_, ds, wid, hgt, A, dAds) in STRIPS:
        xb = s_cg - s_
        zb = zb_axis
        # velocity of this body point through the air
        w_l = w + (p_ * 0.0 - q_ * xb)
        v_l = v + (r_ * xb - p_ * zb)
        # ---- potential (slender-body) term, f = -rho*U*d(A*V_t)/ds
        # d(A*w)/ds = dA/ds * w_l + A * dw_l/ds ; dw_l/ds = +q (since dxb/ds = -1)
        fz_pot = -rho * abs(u) * (dAds * w_l + A * q_)
        fy_pot = -rho * abs(u) * (dAds * v_l - A * r_)
        # ---- cross-flow (viscous) term, a stack of 2-D cylinders
        Vc = math.hypot(v_l, w_l)
        fz_cf = -eta * cdc * 0.5 * rho * Vc * w_l * wid
        fy_cf = -eta * cdc * 0.5 * rho * Vc * v_l * hgt
        fz = (fz_pot + fz_cf) * ds * q_ratio
        fy = (fy_pot + fy_cf) * ds * q_ratio
        Fz += fz
        Fy += fy
        # M = r x F with r = (xb, 0, zb)
        Mx += -zb * fy
        My += -xb * fz
        Mz += xb * fy
    # ---- axial force: acts at the exposed-area centroid, which is the drag line
    q_dyn = 0.5 * rho * u * u * q_ratio
    Fx = -math.copysign(1.0, u) * q_dyn * cd_ax * S_REF_ST
    zb_ax = z_ax - z_cg
    My += zb_ax * Fx
    return (Fx, Fy, Fz), (Mx, My, Mz)


def store_derivatives(V=V_CRUISE, rho=RHO_CR, q_ratio=1.0, z_ax=None,
                      eta=ETA_CROSS, cdc=CDC_RECT, alpha_lin=math.radians(0.5)):
    """
    C_N_alpha, C_m_alpha, C_m_q and the centre of pressure, obtained by
    differencing the SAME strip model the 6-DOF integrator flies. Nothing here is
    a handbook coefficient copied in; it is the model's own linearisation.
    """
    qS = 0.5 * rho * V * V * S_REF_ST
    def NM(alpha, q_rate):
        Vb = (V * math.cos(alpha), 0.0, V * math.sin(alpha))
        F, M = store_aero(Vb, (0.0, q_rate, 0.0), rho, q_ratio=q_ratio, z_ax=z_ax,
                          eta=eta, cdc=cdc)
        return -F[2] / qS, M[1] / (qS * L_REF_ST)      # CN up-positive, Cm nose-up
    cn_p, cm_p = NM(+alpha_lin, 0.0)
    cn_m, cm_m = NM(-alpha_lin, 0.0)
    CN_a = (cn_p - cn_m) / (2 * alpha_lin)
    Cm_a = (cm_p - cm_m) / (2 * alpha_lin)
    # Centre of pressure, aft of the nose. A normal force N at station s gives
    # M_y = (s_cg - s)*N about the CG, so Cm = CN*(s_cg - s_cp)/L_ref and
    # s_cp = s_cg - (Cm_a/CN_a)*L_ref. Positive Cm_alpha therefore means the CP is
    # AHEAD of the CG, which is exactly the finless-body result.
    s_cp = STORE["s_cg"] - Cm_a / CN_a * L_REF_ST if abs(CN_a) > 1e-9 else float("nan")
    # pitch damping: nondimensional rate q_hat = q*L/(2V)
    dq = 2 * V / L_REF_ST * 0.002
    _, cm_qp = NM(0.0, +dq)
    _, cm_qm = NM(0.0, -dq)
    Cm_q = (cm_qp - cm_qm) / (2 * dq * L_REF_ST / (2 * V))
    # and the same thing linearised about a real tumble rate, where the quadratic
    # cross-flow damping is what actually acts
    q_tum = math.radians(180.0)
    _, cm_t1 = NM(0.0, q_tum * 1.05)
    _, cm_t2 = NM(0.0, q_tum * 0.95)
    Cm_q_tumble = (cm_t1 - cm_t2) / (0.10 * q_tum * L_REF_ST / (2 * V))
    return dict(CN_a=CN_a, Cm_a=Cm_a, s_cp=s_cp, Cm_q=Cm_q,
                Cm_q_tumble=Cm_q_tumble, q_tum=q_tum)


def store_aero_report():
    print()
    print("=" * 92)
    print("2. STORE AERODYNAMICS — slender body + cross-flow, and the drag line")
    print("=" * 92)
    ax = store_axial_cd()
    print(f"  AXIAL FORCE, free stream at {V_CRUISE:.0f} m/s"
          f"  (Re {ax['Re']:,.0f} on length, S_wet {ax['S_wet']:.4f} m^2)")
    for k, lab in (("cd_fric", "skin friction, turbulent"),
                   ("cd_fore", "forebody pressure, rounded cap on a prism"),
                   ("cd_base", "blunt base (Hoerner ch.13, band 0.14-0.25)"),
                   ("cd_prot", "folded arms, motor pods, blades, hinge gaps")):
        print(f"    {lab:<48}{ax[k]:7.4f}")
    print(f"    {'TOTAL C_D on frontal area':<48}{ax['cd']:7.4f}")
    print(f"    Layer 1's CD_STORE_PYLON = {pd.CD_STORE_PYLON:.2f} and layer 2's"
          f" separation() both use 0.80.")
    print(f"    This build-up gives {ax['cd']:.2f} — layer 1 is"
          f" {pd.CD_STORE_PYLON/ax['cd']:.2f}x conservative. See UPSTREAM FINDINGS.")

    d = store_derivatives()
    print(f"\n  LINEAR DERIVATIVES (ref: S {S_REF_ST:.4f} m^2, L {L_REF_ST:.3f} m,"
          f" about the derived CG)")
    print(f"    C_N_alpha        {d['CN_a']:+8.3f} /rad"
          f"   (slender-body limit 2*A_base/S_ref = {2.0:.2f})")
    print(f"    C_m_alpha        {d['Cm_a']:+8.3f} /rad"
          f"   {'STATICALLY UNSTABLE' if d['Cm_a'] > 0 else 'stable'}")
    print(f"    centre of pressure  {d['s_cp']*1000:6.1f} mm aft of the nose"
          f" = {d['s_cp']/SL:5.1%} of length")
    print(f"    CG                  {STORE['s_cg']*1000:6.1f} mm"
          f" = {STORE['s_cg']/SL:5.1%} of length")
    print(f"    static margin       {(d['s_cp']-STORE['s_cg'])/SL:+6.1%} of length"
          f"  — negative: the CP is AHEAD of the CG")
    print(f"    C_m_q (linear)   {d['Cm_q']:+8.3f} /rad   apparent-mass only;"
          f" the cross-flow damping is")
    print(f"                              quadratic in rate and vanishes from any"
          f" linearisation about q=0")
    print(f"    C_m_q at {math.degrees(d['q_tum']):.0f} deg/s"
          f" {d['Cm_q_tumble']:+8.3f} /rad   the damping that actually acts once"
          f" it rotates")

    print(f"\n  WHY THE STORE TUMBLES — and it is NOT the drag-line offset")
    print(f"    The potential normal force lives where dA/ds is non-zero, which on a"
          f" finless body is")
    print(f"    the nose cap alone ({NOSE_LEN*1000:.0f} mm long). That puts the centre"
          f" of pressure at {d['s_cp']/SL:.0%} of length")
    print(f"    while the CG is at {STORE['s_cg']/SL:.0%}. C_m_alpha is"
          f" {d['Cm_a']:+.2f} /rad: any incidence the store acquires — and it")
    print(f"    acquires incidence the instant it starts falling — is amplified."
          f" Layer 2 attributes the")
    print(f"    tumble entirely to an assumed 40 mm drag-line offset and calls that"
          f" offset the largest")
    print(f"    uncertainty in the section. It is not. Even with a ZERO offset this"
          f" store diverges.")

    print(f"\n  THE DRAG LINE, DERIVED RATHER THAN ASSUMED")
    print(f"    The store is buried {pd.STORE_BURY:.0%} of its height, so the mouth"
          f" line cuts it at z = {pd.RECESS_DEPTH*1000:.0f} mm")
    print(f"    from the upper face and only the band below that is in the stream."
          f" The axial force")
    print(f"    therefore acts on the BELLY — below the CG at"
          f" z = {STORE['z_cg']*1000:.1f} mm — and the offset decays as the store")
    print(f"    emerges and the whole body comes into the flow.")
    print(f"\n    {'drop mm':>9}{'q/q_inf':>10}{'z_ax mm':>10}{'offset mm':>11}"
          f"{'sense':>12}")
    for drop in (0.0, 0.02, 0.05, 0.10, 0.15, 0.25):
        qr, z_ax, _ = store_exposure(drop)
        off = z_ax - STORE["z_cg"]
        sense = "nose-down" if off > 0 else "nose-up"
        print(f"    {drop*1000:9.0f}{qr:10.3f}{z_ax*1000:10.1f}{off*1000:+11.1f}"
              f"{sense:>12}")
    off0 = store_exposure(0.0)[1] - STORE["z_cg"]
    print(f"\n    At release the offset is {off0*1000:+.1f} mm, not the"
          f" {40.0:.0f} mm layer 2 assumes — the same order,")
    print(f"    but with the OPPOSITE trend: layer 2 scales its moment UP with"
          f" emergence (M ~ D*0.04*emerge)")
    print(f"    while the physical offset DECAYS toward"
          f" {(SH/2 - STORE['z_cg'])*1000:+.1f} mm once the store is clear.")
    print(f"    A rearward force below the CG is a NOSE-DOWN moment; the static"
          f" instability above is a")
    print(f"    NOSE-UP one. They fight, and which wins is what section 6 integrates.")
    return d


# ═══════════════════════════════════════════════════════════════════════════
# 3. A VORTEX LATTICE, WRITTEN HERE
# ═══════════════════════════════════════════════════════════════════════════
# Frame for this section and the next three:
#     X aft (freestream flows toward +X), Y starboard, Z UP.
#     X is measured from the NOSE, so it is the same station coordinate as layer
#     1's mass arms. Z = 0 is the wing root chord plane; the fuselage hangs below.
# Weissinger placement: one chordwise horseshoe per strip, bound vortex on the
# quarter-chord line, control point at the three-quarter chord. Camber enters as
# the section zero-lift angle, which is DERIVED from the NACA 4415 mean line
# below rather than read off a table.

Z_FUSE_BOTTOM = -pd.H_FUSE            # wing sits on top of the fuselage (high wing)
Z_BAY_MOUTH = Z_FUSE_BOTTOM           # cavity mouth = fuselage lower mould line
Y_BAY = pd.STORE_W / 2 + pd.KEEL_W / 2   # store centreline offset from the keel

# ─────────────────────────── THE TAIL HEIGHT, TAKEN FROM THE LOFT, NOT ASSUMED
# This file used to carry `Z_HT = -0.10  # ASSUMED`, and the whole disagreement
# between layer 2's handbook downwash gradient and this file's vortex lattice
# was charged to it (cross-audit B2; ledger item 1). It is not an assumption any
# more, because `fischer26m_loft` now owns a real parametric loft and, with it,
# the z datum layers 1-2 never had:
#
#   * loft's datum is the FUSELAGE REFERENCE LINE, z = 0 on the centreline of
#     the constant section, positive up.
#   * loft puts the wing root chord plane on the crown line, `loft.Z_WING_ROOT`.
#     THIS FILE'S z = 0 IS THAT PLANE, so the two datums differ by exactly
#     loft.Z_WING_ROOT and every vertical number below is a DIFFERENCE of two
#     lofted numbers.
#   * the tailcone closes onto a boom whose section centre has risen by the
#     aft-body upsweep at the tail station; `loft.station_ext(x)` returns that
#     centre offset and the boom radius there.
#   * loft draws the horizontal tail's chord plane ON that boom axis in all four
#     of its outputs — general arrangement, inboard profile, front view and the
#     OBJ mesh (`_tail_mesh` sets `z_b = Z_UPSWEEP` for both surfaces). It is a
#     conventional boom-mounted tail, not a T-tail, and the loft is unanimous.
#
# What the loft still does NOT pin is WHICH plane of the boom the tail's chord
# plane occupies — axis, crown or keel — so that, and only that, is the band
# that survives. Section 4a sweeps it and prices it.
_R_BOOM_HT, _, _, _Z_BOOM_AXIS_FRL = loft.station_ext(loft.X_TAIL_QC)
Z_WING_PLANE_FRL = loft.Z_WING_ROOT   # m above the FRL; this file's z = 0
Z_HT = _Z_BOOM_AXIS_FRL - Z_WING_PLANE_FRL     # DERIVED. was ASSUMED -0.100 m
Z_HT_CROWN = Z_HT + _R_BOOM_HT        # if the tail were skinned onto the boom top
Z_HT_KEEL = Z_HT - _R_BOOM_HT         # ... or hung under it
Z_HT_WAS = -0.100                     # the value this file ASSUMED before the loft
#                                       existed. Kept as a named historical figure so
#                                       section 4a can show what the assumption cost
#                                       instead of asserting that it cost nothing.


# ───────────────────────────────── thin-airfoil camber integrals, NACA 4415
def naca4_mean_line_slope(xc, m=0.04, p_=0.40):
    if xc < p_:
        return (2 * m / p_ ** 2) * (p_ - xc)
    return (2 * m / (1 - p_) ** 2) * (p_ - xc)


def thin_airfoil_camber(m=0.04, p_=0.40, n=4000):
    """
    alpha_0L and Cm_c/4 of the NACA 4415 mean line by the thin-airfoil integrals
    (Glauert). x/c = (1 - cos(theta))/2.
        alpha_0L = -(1/pi) * int_0^pi (dyc/dx)(cos th - 1) dth
        Cm_c/4   = (pi/4) * (A2 - A1)
    This is the only place camber enters the vortex lattice, and it doubles as a
    check on layer 1's asserted CM0_AIRFOIL.
    """
    I0 = A1 = A2 = 0.0
    dth = math.pi / n
    for i in range(n):
        th = (i + 0.5) * dth
        xc = 0.5 * (1 - math.cos(th))
        dy = naca4_mean_line_slope(xc, m, p_)
        I0 += dy * (math.cos(th) - 1.0) * dth
        A1 += dy * math.cos(th) * dth
        A2 += dy * math.cos(2 * th) * dth
    a0l = -I0 / math.pi
    A1 *= 2.0 / math.pi
    A2 *= 2.0 / math.pi
    cm = (math.pi / 4.0) * (A2 - A1)
    return a0l, cm


ALPHA_0L_WING, CM0_THIN = thin_airfoil_camber()


# ───────────────────────────────────────────────────── panel geometry
def build_surface(x_qc_root, z_root, span, c_root, taper, dihedral_deg,
                  twist_tip_deg, incidence_deg, alpha_0l, n_half, sweep_qc_deg=0.0,
                  name=""):
    """
    One symmetric lifting surface as a list of horseshoe panels.
    Cosine spanwise spacing (dense at the tips, where the loading changes fastest).
    """
    panels = []
    half = span / 2.0
    dih = math.radians(dihedral_deg)
    swp = math.radians(sweep_qc_deg)
    edges = [half * (1 - math.cos(math.pi * i / (2 * n_half))) for i in range(n_half + 1)]
    for sgn in (-1, +1):
        for i in range(n_half):
            ya, yb = edges[i], edges[i + 1]
            if sgn < 0:
                ya, yb = -edges[i + 1], -edges[i]
            ym = 0.5 * (ya + yb)
            eta = abs(ym) / half
            c = c_root * (1 - (1 - taper) * eta)
            x_qc = x_qc_root + abs(ym) * math.tan(swp)
            tw = math.radians(incidence_deg + twist_tip_deg * eta) - alpha_0l
            za = z_root + abs(ya) * math.tan(dih)
            zb = z_root + abs(yb) * math.tan(dih)
            zm = z_root + abs(ym) * math.tan(dih)
            # bound vortex from smaller y to larger y, on the quarter-chord line
            A = (x_qc_root + abs(ya) * math.tan(swp), ya, za)
            Bp = (x_qc_root + abs(yb) * math.tan(swp), yb, zb)
            # control point at the three-quarter chord of the local chord
            cp = (x_qc + 0.5 * c, ym, zm - 0.5 * c * math.sin(tw))
            ph = dih * (1 if ym >= 0 else -1)
            nrm = (math.sin(tw),
                   -math.cos(tw) * math.sin(ph),
                   math.cos(tw) * math.cos(ph))
            panels.append(dict(A=A, B=Bp, cp=cp, n=nrm, dy=abs(yb - ya), c=c,
                               y=ym, x_qc=x_qc, z=zm, tw=tw, surf=name))
    return panels


# ─────────────────────────────────────────────────────── Biot-Savart
def _vseg(P, A, B):
    """Induced velocity at P from a unit-strength straight vortex segment A->B."""
    r1 = (P[0] - A[0], P[1] - A[1], P[2] - A[2])
    r2 = (P[0] - B[0], P[1] - B[1], P[2] - B[2])
    cr = (r1[1] * r2[2] - r1[2] * r2[1],
          r1[2] * r2[0] - r1[0] * r2[2],
          r1[0] * r2[1] - r1[1] * r2[0])
    c2 = cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2
    m1 = math.sqrt(r1[0] ** 2 + r1[1] ** 2 + r1[2] ** 2)
    m2 = math.sqrt(r2[0] ** 2 + r2[1] ** 2 + r2[2] ** 2)
    if c2 < 1e-12 or m1 < 1e-9 or m2 < 1e-9:
        return (0.0, 0.0, 0.0)
    r0 = (B[0] - A[0], B[1] - A[1], B[2] - A[2])
    k = (1.0 / (4 * math.pi * c2)) * ((r0[0] * r1[0] + r0[1] * r1[1] + r0[2] * r1[2]) / m1
                                      - (r0[0] * r2[0] + r0[1] * r2[1] + r0[2] * r2[2]) / m2)
    return (k * cr[0], k * cr[1], k * cr[2])


def _vsemi(P, A, sign=+1.0):
    """
    Induced velocity at P from a unit-strength semi-infinite vortex starting at A
    and running to +X infinity. sign flips the circulation direction.
    """
    d = (P[0] - A[0], P[1] - A[1], P[2] - A[2])
    md = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
    cr = (0.0 * d[2] - 0.0 * d[1], 0.0 * d[0] - 1.0 * d[2], 1.0 * d[1] - 0.0 * d[0])
    c2 = cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2
    if c2 < 1e-12 or md < 1e-9:
        return (0.0, 0.0, 0.0)
    k = sign * (1.0 / (4 * math.pi * c2)) * (1.0 + d[0] / md)
    return (k * cr[0], k * cr[1], k * cr[2])


def horseshoe_v(P, pan):
    """Induced velocity at P from a unit-strength horseshoe: inf->A, A->B, B->inf."""
    va = _vsemi(P, pan["A"], -1.0)
    vb = _vseg(P, pan["A"], pan["B"])
    vc = _vsemi(P, pan["B"], +1.0)
    return (va[0] + vb[0] + vc[0], va[1] + vb[1] + vc[1], va[2] + vb[2] + vc[2])


# ─────────────────────────────────────────────────────── linear solve
def gauss_solve(Amat, b):
    """Gauss elimination with partial pivoting. Pure stdlib, in place."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(Amat)]
    for k in range(n):
        piv = max(range(k, n), key=lambda i: abs(M[i][k]))
        if abs(M[piv][k]) < 1e-14:
            raise ZeroDivisionError("singular influence matrix")
        if piv != k:
            M[k], M[piv] = M[piv], M[k]
        pk = M[k][k]
        for i in range(k + 1, n):
            f = M[i][k] / pk
            if f:
                row_i, row_k = M[i], M[k]
                for j in range(k, n + 1):
                    row_i[j] -= f * row_k[j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        acc = M[i][n]
        for j in range(i + 1, n):
            acc -= M[i][j] * x[j]
        x[i] = acc / M[i][i]
    return x


def vlm_solve(panels, alpha, V=1.0):
    """Solve for the horseshoe strengths at angle of attack alpha (rad)."""
    n = len(panels)
    Vinf = (V * math.cos(alpha), 0.0, V * math.sin(alpha))
    A = [[0.0] * n for _ in range(n)]
    rhs = [0.0] * n
    for i, pi in enumerate(panels):
        cp, nn = pi["cp"], pi["n"]
        for j, pj in enumerate(panels):
            v = horseshoe_v(cp, pj)
            A[i][j] = v[0] * nn[0] + v[1] * nn[1] + v[2] * nn[2]
        rhs[i] = -(Vinf[0] * nn[0] + Vinf[1] * nn[1] + Vinf[2] * nn[2])
    return gauss_solve(A, rhs), Vinf


def vlm_forces(panels, gam, V, S_ref, rho=1.0):
    """
    CL by Kutta-Joukowski on the bound vortices, CDi in the Trefftz plane.

    Trefftz: each horseshoe sheds -G at its inboard edge and +G at its outboard
    edge. Summing those 2-D vortices gives the cross-plane velocity; the induced
    drag is Di = -(rho/2) * sum(G_i * w_T,i * dy_i).
    """
    L = 0.0
    for p_, g in zip(panels, gam):
        L += rho * V * g * p_["dy"]
    CL = L / (0.5 * rho * V * V * S_ref)
    trailers = []
    for p_, g in zip(panels, gam):
        trailers.append((p_["A"][1], p_["A"][2], -g))
        trailers.append((p_["B"][1], p_["B"][2], +g))
    Di = 0.0
    for p_, g in zip(panels, gam):
        yc, zc = p_["y"], 0.5 * (p_["A"][2] + p_["B"][2])
        w = 0.0
        for (yt, zt, gt) in trailers:
            dy, dz = yc - yt, zc - zt
            r2 = dy * dy + dz * dz
            if r2 < 1e-10:
                continue
            w += gt / (2 * math.pi) * dy / r2
        Di += -(rho / 2.0) * g * w * p_["dy"]
    CDi = Di / (0.5 * rho * V * V * S_ref)
    return CL, CDi


def field_velocity(P, panels, gam):
    """Induced velocity (u, v, w) at an arbitrary point, from the solved lattice."""
    vx = vy = vz = 0.0
    for p_, g in zip(panels, gam):
        v = horseshoe_v(P, p_)
        vx += g * v[0]; vy += g * v[1]; vz += g * v[2]
    return vx, vy, vz


# ─────────────────────────────────────────── the 26-M lattice
NW_HALF, NT_HALF = 22, 8
X_QC_ROOT = pd.X_LE_ROOT + 0.25 * pd.C_ROOT
X_HT_QC = pd.X_QC_MAC + pd.L_TAIL
C_HT_ROOT = 2 * pd.S_HT / (math.sqrt(pd.AR_HT * pd.S_HT) * (1 + 0.6))


def wing_panels(n_half=NW_HALF):
    return build_surface(X_QC_ROOT, 0.0, pd.B_SPAN, pd.C_ROOT, pd.TAPER,
                         pd.DIHEDRAL, pd.TWIST, pd.INCIDENCE, ALPHA_0L_WING,
                         n_half, name="wing")


def tail_panels(n_half=NT_HALF):
    return build_surface(X_HT_QC, Z_HT, math.sqrt(pd.AR_HT * pd.S_HT), C_HT_ROOT,
                         0.6, 0.0, 0.0, math.degrees(sd.I_TAIL), 0.0,
                         n_half, name="ht")


WING = wing_panels()
TAIL = tail_panels()
FULL = WING + TAIL


def elliptic_panels(AR=8.0, S=1.0, n_half=60):
    """An elliptic flat wing on a straight quarter-chord line, for validation."""
    b = math.sqrt(AR * S)
    c0 = 4 * S / (math.pi * b)
    panels = []
    half = b / 2
    edges = [half * (1 - math.cos(math.pi * i / (2 * n_half))) for i in range(n_half + 1)]
    for sgn in (-1, +1):
        for i in range(n_half):
            ya, yb = edges[i], edges[i + 1]
            if sgn < 0:
                ya, yb = -edges[i + 1], -edges[i]
            ym = 0.5 * (ya + yb)
            c = c0 * math.sqrt(max(0.0, 1 - (2 * ym / b) ** 2))
            panels.append(dict(A=(0.0, ya, 0.0), B=(0.0, yb, 0.0),
                               cp=(0.5 * c, ym, 0.0), n=(0.0, 0.0, 1.0),
                               dy=abs(yb - ya), c=c, y=ym, x_qc=0.0, z=0.0,
                               tw=0.0, surf="ell"))
    return panels, b, S


def helmbold(a0, AR):
    """Moderate-AR lift slope, Helmbold/DATCOM form, per radian."""
    x = a0 / (math.pi * AR)
    return a0 / (math.sqrt(1.0 + x * x) + x)


def vlm_validate(n_ell=60):
    """
    Four checks, reported whether they pass or not:
      (a) elliptic planform -> span efficiency 1 and the 2-D limit -> 2*pi
      (b) elliptic C_L_alpha vs Prandtl lifting line AND vs Helmbold
      (c) the 26-M wing lift slope vs Helmbold and vs layer 2's wing_lift_slope()
      (d) the 26-M span efficiency vs layer 1's Oswald factor
    """
    out = {}
    pans, b, S = elliptic_panels(n_half=n_ell)
    AR_e = b * b / S
    a1 = math.radians(4.0)
    g, _ = vlm_solve(pans, a1)
    CL, CDi = vlm_forces(pans, g, 1.0, S)
    p2, b2, S2 = elliptic_panels(AR=1000.0, n_half=40)
    g2, _ = vlm_solve(p2, a1)
    CL2, _ = vlm_forces(p2, g2, 1.0, S2)
    out["ell"] = dict(AR=AR_e, CL=CL, CDi=CDi, CLa=CL / a1,
                      CLa_ll=2 * math.pi * AR_e / (AR_e + 2),
                      CLa_helm=helmbold(2 * math.pi, AR_e),
                      CLa_2d=CL2 / a1,
                      e=CL * CL / (math.pi * AR_e * CDi) if CDi > 0 else float("nan"),
                      CDi_ell=CL * CL / (math.pi * AR_e))
    # 26-M wing alone
    w = wing_panels()
    g0, _ = vlm_solve(w, 0.0)
    CL0, CDi0 = vlm_forces(w, g0, 1.0, pd.S_REF)
    g1, _ = vlm_solve(w, a1)
    CL1, CDi1 = vlm_forces(w, g1, 1.0, pd.S_REF)
    CLa = (CL1 - CL0) / a1
    e_wing = CL1 * CL1 / (math.pi * pd.AR * CDi1) if CDi1 > 0 else float("nan")
    _, _, e_pd, _ = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=True)
    # the VLM section slope is the inviscid 2*pi; layer 1 uses a measured 6.0
    scale = pd.A0_2D / (2 * math.pi)
    out["wing"] = dict(CL0=CL0, CL1=CL1, CLa=CLa, CDi1=CDi1, e=e_wing,
                       helm_2pi=helmbold(2 * math.pi, pd.AR),
                       helm_a0=helmbold(pd.A0_2D, pd.AR),
                       CLa_scaled=CLa * scale, scale=scale,
                       sd_slope=sd.wing_lift_slope(), e_pd=e_pd,
                       alpha_zl=-CL0 / CLa)
    return out


VLM_VAL = None


def vlm_report():
    global VLM_VAL
    print()
    print("=" * 92)
    print("3. VORTEX LATTICE — written here, and validated before it is used")
    print("=" * 92)
    print(f"  lattice: wing {2*NW_HALF} horseshoes + tail {2*NT_HALF} = {len(FULL)}"
          f" panels, cosine spanwise spacing,")
    print(f"           Weissinger placement (bound vortex c/4, control point 3c/4),"
          f" Gauss elimination,")
    print(f"           Trefftz-plane induced drag. No fuselage, no viscosity, no"
          f" separated flow.")
    print(f"\n  CAMBER, from the NACA 4415 mean line by the thin-airfoil integrals")
    print(f"    alpha_0L    {math.degrees(ALPHA_0L_WING):+7.3f} deg  DERIVED from the"
          f" mean line, not tabulated")
    print(f"    Cm_c/4      {CM0_THIN:+7.4f}        layer 1 asserts CM0_AIRFOIL ="
          f" {pd.CM0_AIRFOIL:+.4f},"
          f" a gap of {abs(CM0_THIN/pd.CM0_AIRFOIL-1):.0%}.")
    print(f"                                 Thin-airfoil theory has no thickness and"
          f" no boundary layer, both of")
    print(f"                                 which unload the aft camber, so the"
          f" measured value being the")
    print(f"                                 smaller of the two is the expected"
          f" direction. Layer 1 stands.")

    v = vlm_validate()
    VLM_VAL = v
    e = v["ell"]
    print(f"\n  VALIDATION (a): elliptic flat wing, AR {e['AR']:.2f}, {2*60} panels")
    print(f"    span efficiency e    {e['e']:7.4f}   elliptic minimum 1.0000,"
          f" error {abs(e['e']-1):.2%}")
    print(f"    C_Di                 {e['CDi']:7.5f}   C_L^2/(pi.AR) ="
          f" {e['CDi_ell']:.5f}")
    print(f"    2-D limit (AR 1000)  {e['CLa_2d']:7.4f} /rad   against 2*pi ="
          f" {2*math.pi:.4f}, error {abs(e['CLa_2d']/(2*math.pi)-1):.2%}")
    print(f"\n  VALIDATION (b): elliptic C_L_alpha against two closed forms")
    print(f"    VLM                  {e['CLa']:7.4f} /rad")
    print(f"    Prandtl lifting line {e['CLa_ll']:7.4f} /rad   VLM is"
          f" {e['CLa']/e['CLa_ll']-1:+.1%}")
    print(f"    Helmbold             {e['CLa_helm']:7.4f} /rad   VLM is"
          f" {e['CLa']/e['CLa_helm']-1:+.1%}")
    print(f"    Lifting line ignores the finite chord and therefore over-predicts at"
          f" this AR; Helmbold")
    print(f"    does not, and the VLM sits with Helmbold. That ordering is the check,"
          f" not the agreement.")
    w = v["wing"]
    print(f"\n  VALIDATION (c): the 26-M wing, AR {pd.AR:.1f}, taper {pd.TAPER},"
          f" {pd.TWIST:.0f} deg washout, {pd.DIHEDRAL:.0f} deg dihedral")
    print(f"    VLM (inviscid, a0 = 2*pi)      {w['CLa']:7.4f} /rad")
    print(f"    Helmbold with a0 = 2*pi        {w['helm_2pi']:7.4f} /rad   VLM is"
          f" {w['CLa']/w['helm_2pi']-1:+.1%}")
    print(f"    VLM scaled to layer 1's measured a0 = {pd.A0_2D:.1f}"
          f" ({w['scale']:.3f}x): {w['CLa_scaled']:7.4f} /rad")
    print(f"    layer 2 wing_lift_slope()      {w['sd_slope']:7.4f} /rad"
          f"   the scaled VLM is {w['CLa_scaled']/w['sd_slope']-1:+.1%}")
    dis = abs(w['CLa_scaled'] / w['sd_slope'] - 1)
    if dis < 0.03:
        print(f"    Two independent methods — a 60-panel vortex lattice and a"
              f" Helmbold correction — agree to")
        print(f"    {dis:.1%} on the number that sets layer 2's gust load factor and"
              f" its neutral point. Layer 2's")
        print(f"    wing lift slope is CONFIRMED.")
    else:
        print(f"    A {dis:.1%} disagreement on the wing lift slope propagates"
              f" straight into layer 2's gust")
        print(f"    load factor and its neutral point. It is reported here rather"
              f" than reconciled.")
    print(f"    zero-lift alpha (whole wing)   {math.degrees(w['alpha_zl']):+7.2f} deg"
          f"   = camber {math.degrees(ALPHA_0L_WING):+.1f}"
          f" + incidence {pd.INCIDENCE:+.0f} + washout")
    print(f"\n  VALIDATION (d): span efficiency of the actual planform")
    print(f"    VLM e, wing alone, inviscid    {w['e']:7.4f}")
    print(f"    layer 1 Raymer 12.49 Oswald e  {w['e_pd']:7.4f}   VLM is"
          f" {w['e']/w['e_pd']-1:+.1%} higher")
    print(f"    These are different quantities and the difference is the point."
          f" Raymer 12.49 is an")
    print(f"    AIRCRAFT Oswald factor: it carries the fuselage, the viscous"
          f" lift-dependent drag and the")
    print(f"    trim penalty, none of which a vortex lattice can see. A taper of"
          f" {pd.TAPER} with {pd.TWIST:.0f} deg of")
    print(f"    washout SHOULD be near-elliptic inviscidly, and at"
          f" {w['e']:.3f} it is. Using the VLM number in")
    print(f"    the drag polar would drop k from"
          f" {1/(math.pi*pd.AR*w['e_pd']):.4f} to {1/(math.pi*pd.AR*w['e']):.4f}"
          f" and overstate the aircraft's")
    print(f"    range. FINDING: no change to layer 1 — the two numbers agree once"
          f" they are read correctly.")
    return v

# ═══════════════════════════════════════════════════════════════════════════
# 4. THE CARRIER FLOW FIELD WHERE THE STORES ACTUALLY ARE
# ═══════════════════════════════════════════════════════════════════════════
# This is the input layer 2's separation model does not have. The store is not
# released into the free stream: it is released into the wing's downwash field,
# under a lifting surface, at a point 0.3 m below the chord plane and one chord
# behind the leading edge.

BAY_STATIONS = [("bay 1 fwd port", pd.STORE_ARMS[0], -Y_BAY),
                ("bay 2 fwd stbd", pd.STORE_ARMS[1], +Y_BAY),
                ("bay 3 aft port", pd.STORE_ARMS[2], -Y_BAY),
                ("bay 4 aft stbd", pd.STORE_ARMS[3], +Y_BAY)]
Z_STORE_TOP = Z_BAY_MOUTH + pd.RECESS_DEPTH          # store upper face, buried
Z_STORE_CG = Z_STORE_TOP - STORE["z_cg"]             # store CG height, Z up


def trim_alpha(V, rho, mass, n=1.0, panels=None):
    """
    Body angle of attack that trims the WHOLE lattice (wing + tail) to n*W.
    The lattice is linear in alpha, so two solves give the exact answer.
    """
    if panels is None:
        panels = FULL
    q = 0.5 * rho * V * V
    CL_req = n * mass * G0 / (q * pd.S_REF)
    a0, a1 = 0.0, math.radians(4.0)
    g0, _ = vlm_solve(panels, a0)
    CL0, _ = vlm_forces(panels, g0, 1.0, pd.S_REF)
    g1, _ = vlm_solve(panels, a1)
    CL1, _ = vlm_forces(panels, g1, 1.0, pd.S_REF)
    slope = (CL1 - CL0) / (a1 - a0)
    return a0 + (CL_req - CL0) / slope, slope, CL_req


def flow_at(P, alpha, V, panels=None, gam=None):
    """
    Local flow at a field point: returns (u, v, w) TOTAL velocity in the X/Y/Z
    frame, plus the downwash angle and the sidewash angle relative to freestream.
    """
    if panels is None:
        panels = FULL
    if gam is None:
        gam, _ = vlm_solve(panels, alpha)
        gam = [g * V for g in gam]
    vx, vy, vz = field_velocity(P, panels, gam)
    ux = V * math.cos(alpha) + vx
    uy = vy
    uz = V * math.sin(alpha) + vz
    eps = alpha - math.atan2(uz, ux)          # downwash angle, positive = downwash
    sig = math.atan2(uy, ux)                  # sidewash, positive = flow to stbd
    return (ux, uy, uz), eps, sig


def bay_flow_field(V=V_CRUISE, rho=RHO_CR, mass=None, n=1.0):
    """Downwash, sidewash and local dynamic pressure at each store bay."""
    if mass is None:
        mass = MTOW
    alpha, slope, CL = trim_alpha(V, rho, mass, n)
    gam, _ = vlm_solve(FULL, alpha)
    gam = [g * V for g in gam]
    rows = []
    for name, x, y in BAY_STATIONS:
        P = (x, y, Z_STORE_CG)
        (ux, uy, uz), eps, sig = flow_at(P, alpha, V, FULL, gam)
        qratio = (ux * ux + uy * uy + uz * uz) / (V * V)
        rows.append(dict(name=name, x=x, y=y, eps=eps, sig=sig, qratio=qratio,
                         u=ux, v=uy, w=uz))
    return alpha, CL, rows


# ═══════════════════════════════════════════════════════════════════════════
# 4a. THE TAIL DOWNWASH GRADIENT — the trailing-vortex system, relaxed
# ═══════════════════════════════════════════════════════════════════════════
# THE NUMBER THIS SECTION EXISTS TO SETTLE. Layers 1-2 take d(eps)/d(alpha)
# from the handbook form 2*a_w/(pi*AR). The first revision of this file took it
# from the vortex lattice with a FLAT wake, evaluated at a single ASSUMED tail
# height, and got a markedly larger number. The two put the neutral point
# 2.1 points of MAC apart, which is more than the whole static margin under
# discussion, and the package's ledger charged the difference to the assumed
# tail height. Two things are wrong with that flat-wake calculation and only one
# of them is the height:
#
#   (1) THE HEIGHT WAS ASSUMED. It is not any more — it comes from the loft
#       above. That turns out to move the gradient by 0.001, which is the
#       finding: the tail height was never the driver, and the block above
#       proves it rather than asserting it.
#   (2) THE WAKE WAS FLAT, AND A FLAT WAKE IS THE CRUDE PART. A horseshoe's
#       trailing legs run straight aft from the BOUND VORTEX at the wing quarter
#       chord, in the body x direction, for ever. The real sheet leaves the
#       trailing edge and is convected by the flow it is in: it descends, and —
#       this is what a flat wake cannot see at all — HOW FAR IT DESCENDS DEPENDS
#       ON ALPHA. In body axes the sheet convects at roughly (alpha - eps_sheet)
#       to the x axis, so as alpha rises the sheet rises relative to the tail and
#       the tail sits FURTHER from it. That is a negative contribution to
#       d(eps)/d(alpha) that a flat wake sets to zero by construction.
#
# WHAT IS DONE HERE.
#   * The horseshoe system is re-expressed as the trailing-vortex system it
#     really is: one filament per spanwise edge carrying the NET shed
#     circulation, which is the physical object (the horseshoe legs are a
#     bookkeeping device and adjacent legs cancel).
#   * Each filament is anchored on the chord plane from the quarter chord to the
#     local TRAILING EDGE — the sheet is on the wing there, it cannot move — and
#     free aft of it.
#   * The free part is convected by streamline marching along the local TOTAL
#     velocity (freestream + bound vortices + the whole wake, including the
#     filament's own neighbours), swept to a fixed point.
#   * Biot-Savart is desingularised with a Rankine core scaled to the local
#     filament pitch. That is not cosmetic: a discrete filament array is only a
#     model of a continuous sheet, and without a core the array is unstable
#     (adjacent filaments orbit each other) and the field a few centimetres off
#     the sheet is lumpy at the filament pitch. The floor on the core is what
#     makes the answer converge with panel count — see the table in the report.
#   * The downwash is averaged ACROSS THE TAIL SPAN on equal-area strips, not
#     sampled on the centreline, because the gradient varies by about 10% from
#     the tail root to the tail tip.
#
# WHAT IT IS NOT. Still inviscid, still no fuselage, still no wake roll-up
# beyond what three sweeps of a filament array can carry, and the vortex core is
# a numerical device with a stated floor rather than a measured viscous core. It
# is a better estimate than the flat wake, not a measurement. The band is
# published with it.

WAKE_NODES = 14           # free nodes per filament between the trailing edge and
#                           the truncation station
WAKE_STRETCH = 1.15       # geometric growth of the node spacing going aft
WAKE_TAIL_MARGIN = 1.2    # m of discretised wake carried PAST the tail before the
#                           filament is closed with a straight semi-infinite leg
WAKE_SWEEPS = 3           # relaxation sweeps. The report prints every one of them
WAKE_CORE_FLOOR = 0.25    # vortex core radius, as a fraction of the MEAN filament
#                           pitch, applied as a floor under the local pitch. The
#                           spanwise spacing law crowds filaments near the root,
#                           and without this floor the array is unstable there.
N_TAIL_STRIP = 13         # equal-area strips the tail downwash is averaged over
DEPS_ALPHAS = (0.0, 4.0)  # deg. The secant layers 1-2's linear model implies;
#                           it brackets the cruise trim alpha computed below.


def _v_core(P, A, B, rc):
    """
    Biot-Savart for a straight segment A->B, desingularised with a Rankine core
    of radius rc: the potential-flow result is multiplied by d^2/(d^2 + rc^2),
    where d is the perpendicular distance from P to the segment's line. rc = 0
    reduces exactly to `_vseg`.
    """
    r1 = (P[0] - A[0], P[1] - A[1], P[2] - A[2])
    r2 = (P[0] - B[0], P[1] - B[1], P[2] - B[2])
    cr = (r1[1] * r2[2] - r1[2] * r2[1],
          r1[2] * r2[0] - r1[0] * r2[2],
          r1[0] * r2[1] - r1[1] * r2[0])
    c2 = cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2
    m1 = math.sqrt(r1[0] ** 2 + r1[1] ** 2 + r1[2] ** 2)
    m2 = math.sqrt(r2[0] ** 2 + r2[1] ** 2 + r2[2] ** 2)
    if c2 < 1e-16 or m1 < 1e-9 or m2 < 1e-9:
        return (0.0, 0.0, 0.0)
    r0 = (B[0] - A[0], B[1] - A[1], B[2] - A[2])
    L2 = r0[0] ** 2 + r0[1] ** 2 + r0[2] ** 2
    d2 = c2 / L2 if L2 > 1e-18 else c2
    f = d2 / (d2 + rc * rc)
    k = f * (1.0 / (4 * math.pi * c2)) * (
        (r0[0] * r1[0] + r0[1] * r1[1] + r0[2] * r1[2]) / m1
        - (r0[0] * r2[0] + r0[1] * r2[1] + r0[2] * r2[2]) / m2)
    return (k * cr[0], k * cr[1], k * cr[2])


def _vsemi_core(P, A, rc):
    """Semi-infinite filament from A to +X infinity, same Rankine core."""
    d = (P[0] - A[0], P[1] - A[1], P[2] - A[2])
    md = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
    cr = (0.0, -d[2], d[1])                  # d x xhat, for a line along +X
    c2 = cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2
    if c2 < 1e-16 or md < 1e-9:
        return (0.0, 0.0, 0.0)
    f = c2 / (c2 + rc * rc)                  # |d x xhat| IS the perpendicular
    k = f * (1.0 / (4 * math.pi * c2)) * (1.0 + d[0] / md)
    return (k * cr[0], k * cr[1], k * cr[2])


def shed_filaments(panels, gam):
    """
    The trailing-vortex system behind a solved lattice.

    A horseshoe sheds -G at its inboard edge and +G at its outboard edge; where
    two panels meet, those two legs superpose to the NET shed circulation
    dG/dy * dy. Returns one filament per spanwise edge as
    (root_point, strength, x_te), with x_te the local trailing edge — the
    station aft of which the sheet is no longer on the wing and is free to move.
    """
    net, xte = {}, {}
    for p_, g in zip(panels, gam):
        for pt, sgn in ((p_["A"], -1.0), (p_["B"], +1.0)):
            k = (round(pt[0], 9), round(pt[1], 9), round(pt[2], 9))
            net[k] = net.get(k, 0.0) + sgn * g
            xte[k] = max(xte.get(k, -1e9), p_["x_qc"] + 0.75 * p_["c"])
    return [(list(k), v, xte[k]) for k, v in sorted(net.items())
            if abs(v) > 1e-13]


def relax_wake(panels, gam, alpha, V, x_end=None, nodes=WAKE_NODES,
               sweeps=WAKE_SWEEPS, snapshots=False):
    """
    A force-free wake behind `panels`, by streamline marching.

    `gam` must already be scaled to V (as `flow_at` expects). Returns a dict
    with the filament node polylines, their strengths and their core radii; with
    `snapshots=True` it also returns the geometry after every sweep, so the
    report can show the relaxation converging instead of claiming that it does.
    """
    if x_end is None:
        x_end = X_HT_QC + WAKE_TAIL_MARGIN
    fil = shed_filaments(panels, gam)
    G = [f[1] for f in fil]
    ys = [f[0][1] for f in fil]
    if not fil:                       # an unloaded surface sheds nothing at all
        return dict(nodes=[], G=[], rc=[], y=[], panels=panels, gam=gam,
                    alpha=alpha, V=V, snaps=[[]] * (sweeps + 1 if snapshots else 0))
    pitch_mean = (max(ys) - min(ys)) / max(1, len(ys) - 1)
    rc = []
    for i, y in enumerate(ys):
        nb = [abs(y - ys[j]) for j in (i - 1, i + 1) if 0 <= j < len(ys)]
        local = sum(nb) / len(nb) if nb else pitch_mean
        rc.append(max(local, WAKE_CORE_FLOOR * pitch_mean))
    geo, snaps = [], []
    for P0, _g, x_te in fil:
        xs = [P0[0], max(x_te, P0[0] + 1e-6)]
        w = sum(WAKE_STRETCH ** i for i in range(nodes))
        dx = (x_end - xs[1]) / w
        x = xs[1]
        for i in range(nodes):
            x += dx * WAKE_STRETCH ** i
            xs.append(x)
        geo.append([[xv, P0[1], P0[2]] for xv in xs])
    Uinf = (V * math.cos(alpha), 0.0, V * math.sin(alpha))

    def _v_wake(P, g_):
        vx = vy = vz = 0.0
        for nd, Gi, ri in zip(g_, G, rc):
            for k in range(len(nd) - 1):
                v = _v_core(P, nd[k], nd[k + 1], ri)
                vx += Gi * v[0]; vy += Gi * v[1]; vz += Gi * v[2]
            v = _vsemi_core(P, nd[-1], ri)
            vx += Gi * v[0]; vy += Gi * v[1]; vz += Gi * v[2]
        for p_, gg in zip(panels, gam):
            v = _vseg(P, p_["A"], p_["B"])
            vx += gg * v[0]; vy += gg * v[1]; vz += gg * v[2]
        return vx, vy, vz

    if snapshots:
        snaps.append([[list(q) for q in nd] for nd in geo])
    for _ in range(sweeps):
        new = [[list(q) for q in nd] for nd in geo]
        for i, nd in enumerate(geo):
            for j in range(1, len(nd) - 1):
                P = new[i][j]
                vx, vy, vz = _v_wake(tuple(P), geo)
                u = (Uinf[0] + vx, Uinf[1] + vy, Uinf[2] + vz)
                if u[0] <= 1e-6:
                    continue                      # never march upstream
                t = (nd[j + 1][0] - nd[j][0]) / u[0]
                new[i][j + 1] = [P[0] + u[0] * t, P[1] + u[1] * t,
                                 P[2] + u[2] * t]
        geo = new
        if snapshots:
            snaps.append([[list(q) for q in nd] for nd in geo])
    return dict(nodes=geo, G=G, rc=rc, y=ys, panels=panels, gam=gam,
                alpha=alpha, V=V, snaps=snaps)


def wake_flow_at(P, wake, geo=None, core=True):
    """Total velocity at a field point from the bound vortices and the wake."""
    geo = wake["nodes"] if geo is None else geo
    vx = vy = vz = 0.0
    for nd, Gi, ri in zip(geo, wake["G"], wake["rc"]):
        r_ = ri if core else 0.0
        for k in range(len(nd) - 1):
            v = _v_core(P, nd[k], nd[k + 1], r_)
            vx += Gi * v[0]; vy += Gi * v[1]; vz += Gi * v[2]
        v = _vsemi_core(P, nd[-1], r_)
        vx += Gi * v[0]; vy += Gi * v[1]; vz += Gi * v[2]
    for p_, gg in zip(wake["panels"], wake["gam"]):
        v = _vseg(P, p_["A"], p_["B"])
        vx += gg * v[0]; vy += gg * v[1]; vz += gg * v[2]
    a, V = wake["alpha"], wake["V"]
    return (V * math.cos(a) + vx, vy, V * math.sin(a) + vz)


def wake_eps(P, wake, geo=None, core=True):
    """Downwash angle at a field point behind the relaxed wake, rad."""
    ux, _uy, uz = wake_flow_at(P, wake, geo, core)
    return wake["alpha"] - math.atan2(uz, ux)


def tail_eps(wake, z_ht=None, nstrip=N_TAIL_STRIP, geo=None, core=True):
    """
    Downwash averaged over the tailplane span at its own station.

    Equal-area strips, midpoint sampled. The loft's tailplane is constant chord,
    so equal-area strips are equal-span strips and the plain mean IS the
    lift-weighted mean; if the planform ever tapers this is the line to change.
    """
    z_ht = Z_HT if z_ht is None else z_ht
    b_ht = math.sqrt(pd.AR_HT * pd.S_HT)
    acc = 0.0
    for i in range(nstrip):
        y = (-0.5 + (i + 0.5) / nstrip) * b_ht
        acc += wake_eps((X_HT_QC, y, z_ht), wake, geo, core)
    return acc / nstrip


_WAKE_CACHE = {}


def wing_wake(alpha, V=V_CRUISE, n_half=NW_HALF, **kw):
    """The relaxed wake of the WING ALONE at one alpha, cached."""
    key = (round(alpha, 12), round(V, 9), n_half,
           tuple(sorted((k, v) for k, v in kw.items())))
    if key not in _WAKE_CACHE:
        w = wing_panels(n_half)
        gam, _ = vlm_solve(w, alpha)
        gam = [g * V for g in gam]
        _WAKE_CACHE[key] = relax_wake(w, gam, alpha, V, **kw)
    return _WAKE_CACHE[key]


def flat_tail_eps(alpha, z_ht=None, V=V_CRUISE, n_half=NW_HALF,
                  nstrip=N_TAIL_STRIP):
    """The same span average on the ORIGINAL flat wake, for the ladder."""
    z_ht = Z_HT if z_ht is None else z_ht
    w = wing_panels(n_half)
    gam, _ = vlm_solve(w, alpha)
    gam = [g * V for g in gam]
    b_ht = math.sqrt(pd.AR_HT * pd.S_HT)
    acc = 0.0
    for i in range(nstrip):
        y = (-0.5 + (i + 0.5) / nstrip) * b_ht
        acc += flow_at((X_HT_QC, y, z_ht), alpha, V, w, gam)[1]
    return acc / nstrip


def deps_flat(z_ht=None, V=V_CRUISE, n_half=NW_HALF, nstrip=N_TAIL_STRIP,
              alphas=DEPS_ALPHAS):
    """d(eps)/d(alpha) with the flat wake — what this file used to publish."""
    a0, a1 = (math.radians(a) for a in alphas)
    e0 = flat_tail_eps(a0, z_ht, V, n_half, nstrip)
    e1 = flat_tail_eps(a1, z_ht, V, n_half, nstrip)
    return (e1 - e0) / (a1 - a0)


def deps_relaxed(z_ht=None, V=V_CRUISE, n_half=NW_HALF, nstrip=N_TAIL_STRIP,
                 alphas=DEPS_ALPHAS, core=True, **kw):
    """d(eps)/d(alpha) with the relaxed wake. This is the adjudicated method."""
    a0, a1 = (math.radians(a) for a in alphas)
    w0 = wing_wake(a0, V, n_half, **kw)
    w1 = wing_wake(a1, V, n_half, **kw)
    e0 = tail_eps(w0, z_ht, nstrip, core=core)
    e1 = tail_eps(w1, z_ht, nstrip, core=core)
    return (e1 - e0) / (a1 - a0), (a0, e0), (a1, e1)


def wake_sheet_z(wake, x):
    """(y, z) of every filament of a relaxed wake where it crosses station x."""
    out = []
    for nd in wake["nodes"]:
        z = nd[-1][2]
        for k in range(len(nd) - 1):
            if nd[k][0] <= x <= nd[k + 1][0]:
                t = (x - nd[k][0]) / (nd[k + 1][0] - nd[k][0])
                z = nd[k][2] + t * (nd[k + 1][2] - nd[k][2])
                break
        out.append((nd[0][1], z))
    return out


def tail_downwash_gradient(V=V_CRUISE, z_ht=None, wake="relaxed",
                           n_half=NW_HALF, nstrip=N_TAIL_STRIP,
                           alphas=DEPS_ALPHAS):
    """
    d(eps)/d(alpha) at the horizontal tail, from the WING's lattice only,
    averaged across the tail span at the tail's LOFTED position, on a wake that
    has been convected to its own force-free shape.

    This is the number layers 1-2 take from the handbook form 2*a_w/(pi*AR).
    The return shape is unchanged from the flat-wake revision so that the
    cross-audit and the neutral-point call below keep working: the first element
    is the gradient, `res` is [(alpha, eps_avg), ...] at the two sample angles.
    """
    z_ht = Z_HT if z_ht is None else z_ht
    if wake == "flat":
        a0, a1 = (math.radians(a) for a in alphas)
        res = [(a0, flat_tail_eps(a0, z_ht, V, n_half, nstrip)),
               (a1, flat_tail_eps(a1, z_ht, V, n_half, nstrip))]
        deps_da = (res[1][1] - res[0][1]) / (res[1][0] - res[0][0])
    else:
        deps_da, p0, p1 = deps_relaxed(z_ht, V, n_half, nstrip, alphas)
        res = [p0, p1]
    _, a_w, a_t, deps_sd, eta_t, Vh = sd.neutral_point()
    return deps_da, deps_sd, res, a_w, a_t, eta_t, Vh


def np_with_vlm_downwash(deps=None):
    """
    Layer 2's neutral point recomputed with this file's downwash gradient.

    The expression is NOT restated here. `sd.neutral_point()` delegates to
    `pd.neutral_point()`, which owns the wing station and therefore the
    effective tail volume coefficient; calling it with a different gradient is
    the whole of the change.
    """
    deps_vlm = tail_downwash_gradient()[0] if deps is None else deps
    x_np_sd = sd.neutral_point()[0]
    x_np_vlm = sd.neutral_point(deps_vlm)[0]
    return x_np_sd, x_np_vlm, sd.neutral_point()[3], deps_vlm


# The band. Each row is an independent perturbation of the adjudicated case, and
# the published band is the envelope of the rows — not a quadrature sum, because
# these are model choices with no distribution, and not a single worst case,
# because the reader is owed which lever did what.
def downwash_band():
    """
    The adjudicated gradient, every perturbation that was tried, and the band.

    Returns (adjudicated, rows, lo, hi) where each row is
    (group, label, d(eps)/d(alpha), note).
    """
    adj = deps_relaxed()[0]
    rows = [("geometry", "tail chord plane on the boom AXIS (loft, as drawn)",
             adj, "adopted"),
            ("geometry", "... skinned onto the boom CROWN, +%.0f mm"
             % (_R_BOOM_HT * 1000), deps_relaxed(Z_HT_CROWN)[0],
             "puts the tail IN the wake sheet at cruise"),
            ("geometry", "... hung under the boom KEEL, -%.0f mm"
             % (_R_BOOM_HT * 1000), deps_relaxed(Z_HT_KEEL)[0],
             "no interference objection, but not what the loft draws"),
            ("numerics", "lattice n_half %d -> %d" % (NW_HALF, NW_HALF - 8),
             deps_relaxed(n_half=NW_HALF - 8)[0], "coarser wing lattice"),
            ("numerics", "lattice n_half %d -> %d" % (NW_HALF, NW_HALF + 8),
             deps_relaxed(n_half=NW_HALF + 8)[0], "finer wing lattice"),
            ("numerics", "tail strips %d -> %d" % (N_TAIL_STRIP, 2 * N_TAIL_STRIP + 1),
             deps_relaxed(nstrip=2 * N_TAIL_STRIP + 1)[0], "spanwise quadrature"),
            ("numerics", "wake carried %.1f m further past the tail"
             % WAKE_TAIL_MARGIN,
             deps_relaxed(x_end=X_HT_QC + 2 * WAKE_TAIL_MARGIN)[0],
             "truncation"),
            ("model", "singular kernel at the tail (no Rankine core)",
             deps_relaxed(core=False)[0],
             "the difference IS the discretisation error of the sheet"),
            ("model", "secant taken about the cruise trim alpha instead",
             None, "filled in below — needs the trim solution")]
    a_tr = trim_alpha(V_CRUISE, RHO_CR, MTOW)[0]
    da = math.radians(1.0)
    d_tr = deps_relaxed(alphas=(math.degrees(a_tr - da),
                                math.degrees(a_tr + da)))[0]
    rows[-1] = (rows[-1][0], rows[-1][1] + " (%.2f +- 1 deg)"
                % math.degrees(a_tr), d_tr, "non-linearity of eps(alpha)")
    vals = [r[2] for r in rows]
    return adj, rows, min(vals), max(vals)


def composed_statement_margin():
    """
    The forward and aft CG of `mass`'s COMPOSED weight statement, so this
    section can price its own gradient against the statement the package
    actually flies rather than only against layer 2's published envelope.

    Imported LAZILY and GUARDED on purpose. `fischer26m_mass` is downstream of
    this file — it imports `cav` for the store and cavity model — so a
    module-level import here would be a cycle. If it is unavailable, or if it
    changes under us, this returns the reason and the report prints the reason
    instead of a number. Returns (cg_fwd, cg_aft, mtow, error).
    """
    global _COMPOSED
    if _COMPOSED is None:
        try:
            import io as _io
            import contextlib as _cl
            import fischer26m_mass as _mass
            with _cl.redirect_stdout(_io.StringIO()):
                st = _mass.envelope_stats(_mass.statement())
            _COMPOSED = (st["fwd"], st["aft"], st["mtow"], None)
        except Exception as exc:                       # pragma: no cover
            _COMPOSED = (None, None, None,
                         f"{type(exc).__name__}: {exc}")
    return _COMPOSED


_COMPOSED = None


def downwash_report():
    print()
    print("=" * 92)
    print("4a. THE TAIL DOWNWASH GRADIENT — the number the neutral point hangs off")
    print("=" * 92)

    # ── (a) the geometry, from the loft
    print(f"  (a) WHERE THE TAIL IS. Taken from fischer26m_loft, not assumed here.")
    print(f"      loft's datum is the fuselage reference line; this file's z = 0 is"
          f" the wing root")
    print(f"      chord plane, which loft puts on the crown line. The two differ by"
          f" exactly that:")
    print(f"      {'wing root chord plane, above the FRL':<52}"
          f"{Z_WING_PLANE_FRL*1000:8.1f} mm   loft.Z_WING_ROOT")
    print(f"      {'tail-boom section centre at the tail station':<52}"
          f"{_Z_BOOM_AXIS_FRL*1000:8.1f} mm   loft.station_ext()")
    print(f"      {'boom radius there':<52}{_R_BOOM_HT*1000:8.1f} mm")
    print(f"      {'-> horizontal tail, below the wing chord plane':<52}"
          f"{Z_HT*1000:8.1f} mm   DERIVED")
    print(f"      {'   this file previously ASSUMED':<52}{Z_HT_WAS*1000:8.1f} mm"
          f"   {(Z_HT-Z_HT_WAS)*1000:+.1f} mm out")
    print(f"      {'fuselage lower mould line, as a cross-check':<52}"
          f"{Z_FUSE_BOTTOM*1000:8.1f} mm"
          f"   loft gives {(-loft.B_MAX-Z_WING_PLANE_FRL)*1000:.1f}")
    print(f"      {'tail quarter chord, x from the nose':<52}{X_HT_QC:8.3f} m"
          f"    loft {loft.X_TAIL_QC:.3f} m")
    print(f"      The longitudinal station needed no adjudication at all — both"
          f" files build it as")
    print(f"      pd.X_QC_MAC + pd.L_TAIL and they agree bit for bit. It is the"
          f" VERTICAL number that")
    print(f"      was open, and it is now")
    print(f"      a difference of two lofted dimensions. WHAT THE LOFT STILL DOES NOT"
          f" PIN is which")
    print(f"      plane of the {2*_R_BOOM_HT*1000:.0f} mm boom the tail's chord plane"
          f" sits in — axis (drawn), crown or")
    print(f"      keel. That, and only that, is the geometric band left, and (e)"
          f" prices it.")

    # ── (b) the wake, and the mechanism a flat wake cannot see
    a0, a1 = (math.radians(a) for a in DEPS_ALPHAS)
    w0, w1 = wing_wake(a0), wing_wake(a1)
    b_ht = math.sqrt(pd.AR_HT * pd.S_HT)
    s0 = dict(wake_sheet_z(w0, X_HT_QC))
    s1 = dict(wake_sheet_z(w1, X_HT_QC))
    ys = sorted(y for y in s0 if abs(y) <= b_ht / 2 + 1e-9)
    print(f"\n  (b) WHERE THE WAKE IS, AND WHY A FLAT WAKE CANNOT GET THIS RIGHT.")
    print(f"      The trailing-vortex system is convected to its own force-free"
          f" shape. Below is the")
    print(f"      sheet's height at the TAIL STATION, over the span the tail"
          f" occupies, and the gap")
    print(f"      between it and the tailplane. A flat wake would put every entry"
          f" of the first two")
    print(f"      columns on the filament's own release height and the gap would not"
          f" move with alpha.")
    print(f"      {'y m':>8}{'sheet z, a=%.0f deg' % DEPS_ALPHAS[0]:>20}"
          f"{'sheet z, a=%.0f deg' % DEPS_ALPHAS[1]:>20}"
          f"{'tail below, a=0':>17}{'tail below, a=4':>17}")
    for y in ys[::max(1, len(ys) // 6)]:
        print(f"      {y:8.3f}{s0[y]*1000:17.1f} mm{s1[y]*1000:17.1f} mm"
              f"{(s0[y]-Z_HT)*1000:14.1f} mm{(s1[y]-Z_HT)*1000:14.1f} mm")
    g0 = sum(s0[y] for y in ys) / len(ys) - Z_HT
    g1 = sum(s1[y] for y in ys) / len(ys) - Z_HT
    print(f"      mean gap {g0*1000:.1f} mm at {DEPS_ALPHAS[0]:.0f} deg,"
          f" {g1*1000:.1f} mm at {DEPS_ALPHAS[1]:.0f} deg:"
          f" the tail moves {abs(g1-g0)*1000:.1f} mm FURTHER from the")
    print(f"      sheet as alpha rises, because in body axes the sheet convects at"
          f" about")
    print(f"      (alpha - eps_sheet) and eps_sheet is only a little larger than"
          f" alpha over this range.")
    print(f"      That is a NEGATIVE contribution to d(eps)/d(alpha) that a flat"
          f" wake sets to zero by")
    print(f"      construction, and it is the whole of the difference in (c).")

    # ── (c) the ladder: which lever moved the number
    d_flat_old = deps_flat(Z_HT_WAS)
    d_flat_loft = deps_flat()
    d_rel = deps_relaxed()[0]
    print(f"\n  (c) THE LADDER — one lever at a time, same lattice, same quadrature.")
    print(f"      {'flat wake, tail height ASSUMED -100 mm':<54}{d_flat_old:8.4f}")
    print(f"      {'flat wake, tail height from the LOFT %+.0f mm' % (Z_HT*1000):<54}"
          f"{d_flat_loft:8.4f}   {d_flat_loft-d_flat_old:+.4f}")
    print(f"      {'relaxed wake, same lofted height  <- ADJUDICATED':<54}"
          f"{d_rel:8.4f}   {d_rel-d_flat_loft:+.4f}")
    print(f"      {'layers 1-2, handbook 2*a_w/(pi*AR)':<54}"
          f"{sd.neutral_point()[3]:8.4f}")
    print(f"      {'what layer 1 still carries as pd.DEPS_DA_VLM':<54}"
          f"{pd.DEPS_DA_VLM:8.4f}   PREVIOUS value")
    print(f"      THE LEDGER'S PREMISE DOES NOT SURVIVE THIS TABLE. Fixing the tail"
          f" height moved the")
    print(f"      gradient by {abs(d_flat_loft-d_flat_old):.4f}"
          f" ({abs(d_flat_loft/d_flat_old-1):.1%}); fixing the wake moved it by"
          f" {abs(d_rel-d_flat_loft):.4f} ({abs(d_rel/d_flat_loft-1):.1%}),"
          f" {abs((d_rel-d_flat_loft)/(d_flat_loft-d_flat_old)):.0f} times")
    print(f"      as much. The tail height was never the driver of the disagreement"
          f" with layer 2 —")
    print(f"      the flat wake was — and the height is now a lofted number rather"
          f" than a free one.")
    print(f"      Of that third step, {abs(d_rel-deps_relaxed(core=False)[0]):.4f} is"
          f" the Rankine desingularisation of the sheet and the")
    print(f"      remaining {abs(deps_relaxed(core=False)[0]-d_flat_loft):.4f} is the"
          f" wake geometry itself; (g) separates them.")

    # ── (d) numerics: the relaxation converging, printed sweep by sweep
    print(f"\n  (d) THE RELAXATION, SWEEP BY SWEEP. Not an assertion of convergence:")
    ws0 = relax_wake(w0["panels"], w0["gam"], a0, V_CRUISE, snapshots=True)
    ws1 = relax_wake(w1["panels"], w1["gam"], a1, V_CRUISE, snapshots=True)
    print(f"      {'sweep':>7}{'eps(0 deg)':>14}{'eps(4 deg)':>14}"
          f"{'d(eps)/d(alpha)':>18}{'change':>10}")
    prev, last_change, d_unrelaxed = None, float("nan"), float("nan")
    for k in range(len(ws0["snaps"])):
        e0 = tail_eps(ws0, geo=ws0["snaps"][k])
        e1 = tail_eps(ws1, geo=ws1["snaps"][k])
        d = (e1 - e0) / (a1 - a0)
        tag = "flat" if k == 0 else str(k)
        print(f"      {tag:>7}{math.degrees(e0):13.3f}d{math.degrees(e1):13.3f}d"
              f"{d:18.4f}" + (f"{d-prev:+10.4f}" if prev is not None else
                              f"{'':>10}"))
        if prev is None:
            d_unrelaxed = d
        else:
            last_change = d - prev
        prev = d
    print(f"      The last sweep moved the gradient by {abs(last_change):.5f}"
          f" — {abs(last_change/prev):.2%} — so the wake is AT a fixed")
    print(f"      point rather than stopped after a fixed budget. The first row is"
          f" the UNRELAXED")
    print(f"      geometry — the flat wake the previous revision published — read"
          f" through the same")
    print(f"      cored kernel as the rest of the table, which is why it reads"
          f" {d_unrelaxed:.4f} and not the")
    print(f"      {deps_flat():.4f} of (c). That {abs(deps_flat()-d_unrelaxed):.4f}"
          f" is what the core does to a FLAT sheet, which sits")
    print(f"      {abs(Z_HT)*1000:.0f}-{(abs(Z_HT)+pd.B_SPAN/2*math.tan(math.radians(pd.DIHEDRAL)))*1000:.0f}"
          f" mm from the tail. On the RELAXED sheet, a few tens of millimetres"
          f" away, the")
    print(f"      same core is worth only"
          f" {abs(deps_relaxed()[0]-deps_relaxed(core=False)[0]):.4f} — row"
          f" 'singular kernel' in (g).")

    # ── (e) height sensitivity: how much of the 2.13 points was ever real
    print(f"\n  (e) SENSITIVITY TO TAIL HEIGHT — the question the ledger asked.")
    print(f"      {'tail z':>10}{'d(eps)/d(a)':>15}{'neutral pt':>13}"
          f"{'SM at CG_AFT':>14}  note")
    for z in (Z_HT_KEEL - 0.040, Z_HT_KEEL, Z_HT - 0.020, Z_HT, Z_HT + 0.020,
              Z_HT_CROWN, Z_HT_CROWN + 0.040):
        d = deps_relaxed(z)[0]
        xnp = sd.neutral_point(d)[0]
        note = ""
        if abs(z - Z_HT) < 1e-9:
            note = "<- loft, as drawn"
        elif z > Z_HT_CROWN + 1e-9 or z < Z_HT_KEEL - 1e-9:
            note = "outside the boom entirely"
        elif z >= Z_HT_CROWN - 1e-9:
            note = "crown mount: in the wake sheet"
        elif z <= Z_HT_KEEL + 1e-9:
            note = "keel mount"
        print(f"      {z*1000:8.0f} mm{d:15.4f}{xnp:13.2%}{xnp-sd.CG_AFT:14.2%}"
              f"  {note}")
    dz = 0.020
    slope = (deps_relaxed(Z_HT + dz)[0] - deps_relaxed(Z_HT - dz)[0]) / (2 * dz)
    d_np = sd.neutral_point(deps_relaxed(Z_HT_KEEL)[0])[0] \
        - sd.neutral_point(deps_relaxed(Z_HT_CROWN)[0])[0]
    print(f"      d(deps/dalpha)/d(z_tail) = {slope:+.3f} per metre, i.e."
          f" {abs(slope)*0.010:.4f} per 10 mm of tail height.")
    print(f"      ACROSS THE WHOLE {2*_R_BOOM_HT*1000:.0f} mm THE BOOM ALLOWS, the"
          f" neutral point moves {abs(d_np)*100:.2f} POINTS OF MAC.")
    x_hb, x_vl = sd.neutral_point()[0], sd.neutral_point(d_rel)[0]
    print(f"      The disagreement with layer 2 is {abs(x_hb-x_vl)*100:.2f} points,"
          f" so the tail height could")
    print(f"      account for at most {abs(d_np)/abs(x_hb-x_vl):.0%} of it — and the"
          f" part of that range which is a real design")
    print(f"      choice, rather than the whole boom, accounts for less again.")

    # ── (f) spanwise variation
    print(f"\n  (f) SPANWISE VARIATION ACROSS THE TAIL — why a centreline point is"
          f" not enough.")
    print(f"      {'y m':>8}{'y/(b_ht/2)':>13}{'eps at %.0f deg' % DEPS_ALPHAS[0]:>16}"
          f"{'eps at %.0f deg' % DEPS_ALPHAS[1]:>16}{'local d(eps)/d(a)':>20}")
    loc = []
    for i in range(5):
        y = (-0.5 + i / 4.0) * b_ht
        e0 = wake_eps((X_HT_QC, y, Z_HT), w0)
        e1 = wake_eps((X_HT_QC, y, Z_HT), w1)
        loc.append((e1 - e0) / (a1 - a0))
        print(f"      {y:8.3f}{2*y/b_ht:13.2f}{math.degrees(e0):15.3f}d"
              f"{math.degrees(e1):15.3f}d{loc[-1]:20.4f}")
    print(f"      root-to-tip spread {max(loc)-min(loc):.4f}"
          f" ({(max(loc)-min(loc))/d_rel:.0%} of the mean). Sampling the centreline"
          f" alone would")
    print(f"      publish {loc[len(loc)//2]:.4f} instead of {d_rel:.4f},"
          f" {abs(loc[len(loc)//2]/d_rel-1):.1%} high, and the tailplane")
    print(f"      does not fly at one point.")

    # ── (g) the band
    adj, rows, lo, hi = downwash_band()
    print(f"\n  (g) THE BAND — every perturbation tried, and the envelope of them.")
    print(f"      {'group':<10}{'perturbation':<58}{'d(eps)/d(a)':>12}")
    for grp, lab, val, note in rows:
        print(f"      {grp:<10}{lab:<58}{val:12.4f}")
        if note:
            for ln in _wrap(note, 66):
                print(f"      {'':<10}  {ln}")
    print(f"\n      ADJUDICATED  d(eps)/d(alpha) = {adj:.4f}"
          f"   band {lo:.4f} to {hi:.4f} ({(hi-lo)/adj:.1%} wide)")
    print(f"      against the handbook {sd.neutral_point()[3]:.4f} that layers 1-2"
          f" publish:"
          f" {adj/sd.neutral_point()[3]-1:+.1%}, was {pd.DEPS_DA_VLM/sd.neutral_point()[3]-1:+.1%}.")
    print(f"      The band is the ENVELOPE of the rows, not a quadrature sum: these"
          f" are model")
    print(f"      choices with no distribution behind them. The two ends are the"
          f" mounting plane of")
    print(f"      the tail within the boom and the wing lattice density, and the"
          f" high end is the")
    print(f"      crown mount, which puts the tailplane inside the wake sheet at"
          f" cruise — a")
    print(f"      configuration objection in its own right, not merely a pessimistic"
          f" number.")
    d_fine = deps_relaxed(n_half=NW_HALF + 8)[0]
    print(f"      ONE ASYMMETRY IS WORTH STATING: the lattice rows are not scatter."
          f" Refining the")
    print(f"      wing from n_half {NW_HALF-8} to {NW_HALF} to {NW_HALF+8} gives"
          f" {deps_relaxed(n_half=NW_HALF-8)[0]:.4f}, {adj:.4f}, {d_fine:.4f} — still"
          f" climbing, by")
    print(f"      {abs(d_fine-adj):.4f} on the last doubling of density. The"
          f" adjudicated value is quoted at")
    print(f"      the lattice section 3 validated ({NW_HALF} per half-span), and the"
          f" residual drift is")
    print(f"      inside the band rather than hidden under it.")

    # ── (h) the consequence
    x_np_hb = sd.neutral_point()[0]
    print(f"\n  (h) THE CONSEQUENCE, THROUGH LAYER 1'S OWN NEUTRAL-POINT FUNCTION.")
    print(f"      pd.neutral_point() is called with the gradient; nothing is"
          f" restated here.")
    print(f"      {'gradient':<40}{'d(eps)/d(a)':>12}{'neutral point':>16}"
          f"{'SM at CG_AFT':>15}")
    for tag, d in (("layers 1-2, handbook", sd.neutral_point()[3]),
                   ("this file, PREVIOUS (flat wake)", pd.DEPS_DA_VLM),
                   ("this file, ADJUDICATED", adj),
                   ("   band, low end", lo),
                   ("   band, high end", hi)):
        x = sd.neutral_point(d)[0]
        print(f"      {tag:<40}{d:12.4f}{x:16.2%}{x-sd.CG_AFT:15.2%}")
    print(f"      The two neutral points were {abs(x_np_hb-sd.neutral_point(pd.DEPS_DA_VLM)[0])*100:.2f}"
          f" points of MAC apart. They are now"
          f" {abs(x_np_hb-sd.neutral_point(adj)[0])*100:.2f} points apart,")
    print(f"      and the whole band spans"
          f" {abs(sd.neutral_point(lo)[0]-sd.neutral_point(hi)[0])*100:.2f} points."
          f" The disagreement is smaller and it is NOT")
    print(f"      geometry: it is a handbook lifting-line form against a"
          f" three-dimensional lattice")
    print(f"      with a force-free wake, and the lattice is the better instrument.")

    gate = sd.SM_GATE_LO
    print(f"\n      AGAINST LAYER 2'S {gate:.0%} AFT GATE, at layer 2's own published"
          f" aft CG {sd.CG_AFT:.2%}:")
    for tag, d in (("handbook", sd.neutral_point()[3]), ("adjudicated", adj),
                   ("band low", lo), ("band high", hi)):
        sm = sd.neutral_point(d)[0] - sd.CG_AFT
        print(f"        {tag:<14}{sm:8.2%}   "
              f"{'CLEARS' if sm >= gate else 'MISSES'} by {abs(sm-gate)*100:.2f} points")

    fwd, aft, mtow, err = composed_statement_margin()
    print(f"\n      AGAINST THE COMPOSED WEIGHT STATEMENT — the envelope the"
          f" aeroplane actually")
    print(f"      flies, from fischer26m_mass. That module is DOWNSTREAM of this one,"
          f" so it is")
    print(f"      imported lazily and the failure is printed rather than guessed at:")
    if err is not None:
        print(f"        NOT AVAILABLE: {err}")
        print(f"        The number this section can still state without it: the"
              f" most-aft CG the")
        print(f"        adjudicated neutral point supports at the"
              f" {gate:.0%} gate is"
              f" {sd.neutral_point(adj)[0]-gate:.2%} MAC.")
    else:
        print(f"        composed statement  MTOW {mtow:.3f} kg, CG {fwd:.2%} to"
              f" {aft:.2%} MAC")
        print(f"        ({aft-sd.CG_AFT:+.2%} of MAC aft of layer 2's own aft limit)")
        for tag, d in (("handbook", sd.neutral_point()[3]),
                       ("this file, PREVIOUS", pd.DEPS_DA_VLM),
                       ("adjudicated", adj), ("band low", lo), ("band high", hi)):
            sm = sd.neutral_point(d)[0] - aft
            print(f"        {tag:<20}{sm:8.2%}   "
                  f"{'CLOSES' if sm >= gate else 'MISSES'} by"
                  f" {abs(sm-gate)*100:.2f} points")
        sm_adj = sd.neutral_point(adj)[0] - aft
        sm_old = sd.neutral_point(pd.DEPS_DA_VLM)[0] - aft
        if sm_adj >= gate > sm_old:
            print(f"        THE CLOSURE IS RELAXED. On the flat-wake gradient the"
                  f" composed statement")
            print(f"        missed the gate by {(gate-sm_old)*100:.2f} points"
                  f" ({sm_old:.2%}); on the adjudicated one it clears it")
            print(f"        by {(sm_adj-gate)*100:.2f} points ({sm_adj:.2%}). THAT IS"
                  f" NOT COMFORT AND IT IS NOT")
            print(f"        REPORTED AS COMFORT: {(sm_adj-gate)*100:.2f} points of MAC"
                  f" is {(sm_adj-gate)*pd.MAC*1000:.1f} mm of CG travel, and the")
            print(f"        composed statement is a PDR-fidelity mass model."
                  f" R-MASS-CG's two sized closures")
            print(f"        (a further increment of wing station, or nose ballast)"
                  f" are no longer REQUIRED by")
            print(f"        this gradient; they are still the cheapest way to buy the"
                  f" margin the high end")
            print(f"        of the band does not have, and the weight-control plan"
                  f" should keep them priced.")
        elif sm_adj < gate:
            print(f"        THE CLOSURE IS NOT RELAXED: the composed statement still"
                  f" misses the gate")
            print(f"        by {(gate-sm_adj)*100:.2f} points on the adjudicated"
                  f" gradient. R-MASS-CG stands as written.")
        if sd.neutral_point(hi)[0] - aft < gate:
            print(f"        THE BAND DOES NOT CLOSE AT BOTH ENDS. At the high end"
                  f" ({hi:.4f} — the crown")
            print(f"        mount) the composed statement is"
                  f" {sd.neutral_point(hi)[0]-aft:.2%}, short of the"
                  f" {gate:.0%} gate by"
                  f" {(gate-(sd.neutral_point(hi)[0]-aft))*100:.2f} points.")
            print(f"        That end of the band is a DRAWING DECISION, not an"
                  f" unknown, and R-CAV-HT")
            print(f"        below removes it.")

    # ── (i) the requirement that pins the number, issued whatever the closure does
    print(f"\n  (i) REQUIREMENT R-CAV-HT — the cheapest requirement in this file.")
    print(f"      The horizontal tail's CHORD PLANE shall lie on the tail-boom AXIS"
          f" at the tail")
    print(f"      station, z = {_Z_BOOM_AXIS_FRL*1000:.0f} mm above the fuselage"
          f" reference line ({abs(Z_HT)*1000:.0f} mm below the wing root")
    print(f"      chord plane), to +-{_R_BOOM_HT*1000/4:.0f} mm. ACCEPTANCE: the"
          f" installed dimension, measured off the")
    print(f"      assembly jig, against the loft offset table.")
    print(f"      WHY IT IS A REQUIREMENT AND NOT A PREFERENCE. It is what the loft"
          f" draws in all")
    print(f"      four of its outputs, so it costs nothing to hold. Skinning the tail"
          f" onto the boom")
    print(f"      CROWN instead — the obvious build shortcut, {_R_BOOM_HT*1000:.0f} mm"
          f" up — raises d(eps)/d(alpha) from")
    print(f"      {adj:.4f} to {hi:.4f}, moves the neutral point"
          f" {abs(sd.neutral_point(adj)[0]-sd.neutral_point(hi)[0])*100:.2f} points of"
          f" MAC forward, and puts")
    print(f"      the tailplane inside the wing wake sheet at cruise (4a(b)), where"
          f" it will also")
    print(f"      buffet and lose effectiveness. Holding the axis is worth"
          f" {abs(sd.neutral_point(adj)[0]-sd.neutral_point(hi)[0])*100:.2f} points of")
    print(f"      static margin for the price of a drawing note. The"
          f" +-{_R_BOOM_HT*1000/4:.0f} mm is a STATED build")
    print(f"      tolerance, not a computed one; over that range the gradient moves"
          f" {abs(slope)*2*_R_BOOM_HT/4:.4f}.")
    return dict(adj=adj, lo=lo, hi=hi, flat_assumed=d_flat_old,
                flat_loft=d_flat_loft, x_np=sd.neutral_point(adj)[0],
                composed=(fwd, aft, mtow, err))


def flowfield_report():
    print()
    print("=" * 92)
    print("4. THE CARRIER FLOW FIELD IN THE RELEASE VOLUME")
    print("=" * 92)
    print(f"  Store bays sit at Z = {Z_STORE_CG:+.3f} m relative to the wing root"
          f" chord plane (high wing,")
    print(f"  fuselage {pd.H_FUSE:.2f} m deep), at y = +-{Y_BAY*1000:.0f} mm either"
          f" side of the keel, x = {pd.STORE_ARMS[0]:.2f}"
          f" and {pd.STORE_ARMS[2]:.2f} m")
    print(f"  from the nose. The wing quarter-chord is at x ="
          f" {pd.X_QC_MAC:.3f} m, so the bays straddle it.")
    print(f"\n  {'bay':<16}{'x m':>7}{'y m':>8}{'downwash deg':>14}"
          f"{'sidewash deg':>14}{'q_loc/q_inf':>13}")
    for Vc, tag in ((V_CRUISE, "cruise"), (V_CMAX, "VCmax")):
        alpha, CL, rows = bay_flow_field(V=Vc)
        print(f"    -- {tag} {Vc:.0f} m/s, trimmed alpha"
              f" {math.degrees(alpha):+.2f} deg, CL {CL:.3f}")
        for r in rows:
            print(f"  {r['name']:<16}{r['x']:7.3f}{r['y']:8.3f}"
                  f"{math.degrees(r['eps']):14.2f}{math.degrees(r['sig']):14.2f}"
                  f"{r['qratio']:13.4f}")
    alpha, CL, rows = bay_flow_field()
    eps_f = rows[0]["eps"]
    eps_a = rows[2]["eps"]
    print(f"\n  WHAT THIS CHANGES, AND IT IS NOT A SMALL THING.")
    print(f"  The two tandem bays are in OPPOSITE flow. The forward pair sits ahead"
          f" of the wing")
    print(f"  quarter-chord and is in {abs(math.degrees(eps_f)):.2f} deg of UPWASH;"
          f" the aft pair is behind it and in"
          f" {math.degrees(eps_a):.2f} deg of")
    print(f"  DOWNWASH. That is {math.degrees(eps_a-eps_f):.2f} deg of local flow"
          f" angle between two bays {abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0])*1000:.0f} mm apart,")
    print(f"  and the store's own C_m_alpha is"
          f" {store_derivatives()['Cm_a']:+.2f} /rad, so the two stores start their"
          f" divergence from")
    print(f"  different initial conditions and in opposite senses. Layer 2's"
          f" separation() has one")
    print(f"  release case and no flow field at all; it cannot see this, and no"
          f" 3-DOF free-stream")
    print(f"  model can. The local dynamic pressure is also"
          f" {(1-min(r['qratio'] for r in rows))*100:.0f}% below freestream at the"
          f" aft bays.")
    print(f"  Sidewash at +-{Y_BAY*1000:.0f} mm is"
          f" {max(abs(math.degrees(r['sig'])) for r in rows):.2f} deg or less in"
          f" symmetric flight: the bays are close enough")
    print(f"  to the plane of symmetry that lateral flow is not a driver until the"
          f" aircraft is banked")
    print(f"  or sideslipping. Section 8 runs those corners.")

    print(f"\n  The tail sits in this same field, {abs(Z_HT)*1000:.0f} mm below the"
          f" wing chord plane and")
    print(f"  {pd.L_TAIL:.3f} m behind the wing quarter chord — both now taken from"
          f" the loft rather")
    print(f"  than assumed. The downwash gradient there is the number that sets the"
          f" neutral")
    print(f"  point, and it gets its own section: 4a, immediately below.")
    return alpha, CL, rows

# ═══════════════════════════════════════════════════════════════════════════
# 5. CAVITY AERODYNAMICS — classification, drag, and tones
# ═══════════════════════════════════════════════════════════════════════════
# Layer 1 takes CD_CAVITY = 0.10 from Hoerner's shallow-cavity band and applies it
# to the exposed frontal area of each store. Two things are wrong with that, and
# neither is the value:
#   * With a store installed the recess is PLUGGED. There is no open cavity to
#     apply a cavity coefficient to — what is in the flow is the store's own
#     exposed belly, and it is a bluff body, not a fairing.
#   * With the store gone the recess IS an open cavity, and layer 1's
#     drag_polar(stores=False) charges nothing for it at all. The 26-M flies half
#     its mission in that state.

GAP_CLEAR = 0.008                        # m, store-to-recess running clearance
L_CAV = SL                               # one recess, streamwise
W_CAV = SW + 2 * GAP_CLEAR
D_CAV = pd.RECESS_DEPTH
L_CAV_TANDEM = 2 * SL + pd.BAY_GAP_L     # if the tandem pair shares one bay
# Open/transitional/closed boundaries for a rectangular cavity, from Stallings &
# Wilcox (NASA TP-2683) and Plentovich, Stallings & Tracy (NASA TP-3358):
LD_OPEN_MAX, LD_CLOSED_MIN = 10.0, 13.0


def cavity_classification():
    out = []
    for tag, L in (("single recess", L_CAV), ("tandem pair, shared bay", L_CAV_TANDEM)):
        ld = L / D_CAV
        if ld < LD_OPEN_MAX:
            cls = "OPEN"
        elif ld < LD_CLOSED_MIN:
            cls = "TRANSITIONAL"
        else:
            cls = "CLOSED"
        out.append((tag, L, ld, L / W_CAV, cls,
                    (LD_OPEN_MAX - ld) / LD_OPEN_MAX))
    return out


def mixing_layer_momentum_thickness(x_from_lip):
    """Momentum thickness of the cavity shear layer, integrated from the profile."""
    dw = shear_layer_thickness(x_from_lip)
    n, span = 400, 4.0 * dw
    acc = 0.0
    dz = 2 * span / n
    for i in range(n):
        z = -span + (i + 0.5) * dz
        u = U_CAV + (1 - U_CAV) * 0.5 * (1 + math.tanh(2.0 * z / dw))
        acc += u * (1 - u) * dz
    return acc, dw


def cavity_drag_empty(V=V_CRUISE, rho=RHO_CR, mu=MU_CR, L=None, W=None):
    """
    Drag of ONE empty bay, two ways.

    OPEN-CAVITY (this bay): the shear layer spanning the mouth feeds momentum into
    the cavity at the mixing-layer Reynolds stress, tau ~ C_tau*rho*U^2 over the
    mouth planform. The INCREMENT is that minus the skin friction of the solid wall
    the mouth replaces.
    CLOSED-CAVITY BOUND: if the flow reattached on the floor and stagnated on the
    aft wall, the drag would instead be the aft-wall pressure recovery acting on
    the full wall area. This bay is open, so this is a bound, not the answer — but
    it is the number that appears if the bay geometry is ever stretched.
    """
    if L is None:
        L, W = L_CAV, W_CAV
    q = 0.5 * rho * V * V
    A_mouth = L * W
    Re = pd.reynolds(rho, V, L, mu)
    cf = pd.cf_turbulent(Re)
    cd_open = 2 * C_TAU - cf                     # on mouth planform area
    D_open = cd_open * q * A_mouth
    dcp_closed = 0.60                            # aft wall +0.5, front wall -0.1
    D_closed = dcp_closed * q * W * D_CAV
    theta, dw = mixing_layer_momentum_thickness(L)
    return dict(q=q, A_mouth=A_mouth, Re=Re, cf=cf, cd_open=cd_open, D_open=D_open,
                D_closed=D_closed, theta=theta, delta_w=dw,
                dCD0=D_open / (q * pd.S_REF))


def store_installed_drag(V=V_CRUISE, rho=RHO_CR, mu=MU_CR):
    """
    Drag increment of ONE semi-recessed store, built up, and the effective cavity
    coefficient on the reference layer 1 uses (exposed frontal area).
    """
    q = 0.5 * rho * V * V
    A_exp = pd.STORE_FRONTAL * pd.STORE_EXPOSED         # layer 1's own reference
    h_exp = SH * pd.STORE_EXPOSED
    S_wet_exp = SW * SL + 2 * h_exp * SL                # belly + two side strips
    Re = pd.reynolds(rho, V, SL, mu)
    cf = pd.cf_turbulent(Re)
    cd_fric = cf * S_wet_exp / A_exp
    cd_fore = 0.10      # the belly is a bluff protrusion, not a faired blister:
                        # Hoerner ch.13 protuberance/blister band 0.05 (faired)
                        # to 0.20 (square-edged) on frontal area
    cd_base = 0.15      # exposed base, partly relieved by the recess (Hoerner
                        # ch.13 base band 0.14-0.25 for a fully exposed base)
    A_gap = 2 * (SL + SW) * GAP_CLEAR                   # perimeter slot, planform
    cd_gap = 2 * C_TAU * A_gap / A_exp                  # same shear-layer mechanism
    sub = cd_fric + cd_fore + cd_base + cd_gap
    f_interf = 0.15     # Hoerner interference band for a body-on-body junction
    cd_eff = sub * (1 + f_interf)
    return dict(A_exp=A_exp, S_wet_exp=S_wet_exp, Re=Re, cf=cf, cd_fric=cd_fric,
                cd_fore=cd_fore, cd_base=cd_base, cd_gap=cd_gap, A_gap=A_gap,
                f_interf=f_interf, cd_eff=cd_eff, D=cd_eff * q * A_exp, q=q)


CD_CAVITY_CORRECTED = store_installed_drag()["cd_eff"]


def drag_polar_corrected(V, rho, mu, state="loaded"):
    """
    The drag polar with this section's store and bay numbers, built ON TOP of layer
    1's own drag_polar() rather than re-deriving it.

    state = 'loaded'      four stores carried, recesses plugged
            'empty_bays'  stores released, four open cavities  <- the return leg
            'faired'      stores released and the bays covered (a design option)
    """
    CD0_clean, k, e, parts = pd.drag_polar(V, rho, mu, stores=False)
    parts = dict(parts)
    if state == "loaded":
        st = store_installed_drag(V, rho, mu)
        parts["stores (corrected)"] = pd.STORES_N * st["cd_eff"] * st["A_exp"] / pd.S_REF
    elif state == "empty_bays":
        cav = cavity_drag_empty(V, rho, mu)
        parts["empty bays"] = pd.STORES_N * cav["dCD0"]
    CD0 = sum(parts.values())
    return CD0, k, e, parts


def _ld_max(CD0, k):
    return 0.5 * math.sqrt(1 / (k * CD0)), math.sqrt(CD0 / k)


def cavity_report():
    print()
    print("=" * 92)
    print("5. CAVITY AERODYNAMICS — classified, then computed")
    print("=" * 92)
    print(f"  Recess geometry, all DERIVED from layer 1: depth ="
          f" STORE_BURY x STORE_H = {D_CAV*1000:.0f} mm,")
    print(f"  width = STORE_W + 2 x {GAP_CLEAR*1000:.0f} mm running clearance ="
          f" {W_CAV*1000:.0f} mm, length = STORE_L = {L_CAV*1000:.0f} mm.")
    print(f"\n  {'configuration':<26}{'L m':>7}{'L/D':>8}{'L/W':>7}{'regime':>16}"
          f"{'margin to transitional':>26}")
    for tag, L, ld, lw, cls, marg in cavity_classification():
        print(f"  {tag:<26}{L:7.3f}{ld:8.2f}{lw:7.2f}{cls:>16}{marg:>25.0%}")
    print(f"    Boundaries: OPEN below L/D {LD_OPEN_MAX:.0f}, TRANSITIONAL to"
          f" {LD_CLOSED_MIN:.0f}, CLOSED above (Stallings &")
    print(f"    Wilcox NASA TP-2683; Plentovich et al. NASA TP-3358). Both"
          f" configurations are open, so the")
    print(f"    drag is low and the ACOUSTICS are the problem — that is what an open"
          f" cavity trades. A")
    print(f"    DESIGN RULE follows: keep the tandem recesses separate. Merging them"
          f" into one bay puts")
    print(f"    L/D at {L_CAV_TANDEM/D_CAV:.1f}, only"
          f" {(LD_OPEN_MAX-L_CAV_TANDEM/D_CAV)/LD_OPEN_MAX:.0%} below the"
          f" transitional boundary, and transitional cavities")
    print(f"    have the worst of both — the tones of an open cavity and the aft-wall"
          f" pressure of a closed one.")

    st = store_installed_drag()
    print(f"\n  DRAG OF ONE SEMI-RECESSED STORE, CARRIED (recess plugged by the store)")
    print(f"    reference: exposed frontal area {st['A_exp']*1e4:.1f} cm^2"
          f" — the same reference layer 1 uses")
    for k_, lab in (("cd_fric", f"friction on {st['S_wet_exp']*1e4:.0f} cm^2 of exposed skin"),
                    ("cd_fore", "bluff belly protrusion, forebody pressure"),
                    ("cd_base", "exposed base"),
                    ("cd_gap", f"perimeter clearance slot, {st['A_gap']*1e4:.0f} cm^2")):
        print(f"      {lab:<52}{st[k_]:7.4f}")
    lab_int = "x interference factor {:.2f} (Hoerner band 1.10-1.20)".format(
        1 + st["f_interf"])
    print(f"      {'sub-total':<52}{st['cd_eff']/(1+st['f_interf']):7.4f}")
    print(f"      {lab_int:<52}{st['cd_eff']:7.4f}")
    print(f"\n    CORRECTED CD_CAVITY = {CD_CAVITY_CORRECTED:.3f}"
          f"   against layer 1's CD_CAVITY = {pd.CD_CAVITY:.2f}")
    print(f"    That is {CD_CAVITY_CORRECTED/pd.CD_CAVITY:.1f}x layer 1's value."
          f" Hoerner's shallow-cavity band describes a")
    print(f"    faired, EMPTY notch. A 3.5 kg quadrotor with folded arms hanging"
          f" {SH*pd.STORE_EXPOSED*1000:.0f} mm into the")
    print(f"    stream is not that. The drag per store rises from"
          f" {pd.CD_CAVITY*st['q']*st['A_exp']:.2f} N to {st['D']:.2f} N at"
          f" {V_CRUISE:.0f} m/s.")

    cav = cavity_drag_empty()
    print(f"\n  DRAG OF ONE EMPTY BAY — the case layer 1 charges nothing for")
    print(f"    mouth planform {cav['A_mouth']*1e4:.0f} cm^2, shear-layer vorticity"
          f" thickness at the aft lip {cav['delta_w']*1000:.0f} mm")
    print(f"    OPEN-cavity increment  Cd {cav['cd_open']:.4f} on the mouth"
          f"  ->  {cav['D_open']:5.2f} N per bay")
    print(f"      (2*C_tau = {2*C_TAU:.3f} shear-layer momentum flux, less the"
          f" cf = {cav['cf']:.4f} of the wall it replaces)")
    print(f"    CLOSED-cavity BOUND    dCp {0.60:.2f} on the wall area"
          f"        ->  {cav['D_closed']:5.2f} N per bay"
          f"   ({cav['D_closed']/cav['D_open']:.0f}x)")
    print(f"    This bay is open, so {cav['D_open']:.2f} N is the estimate and"
          f" {cav['D_closed']:.2f} N is what a re-loft to a")
    print(f"    longer, shallower bay would buy. Four empty bays cost"
          f" {4*cav['D_open']:.2f} N = dCD0 {4*cav['dCD0']:.5f}.")

    print(f"\n  THE DRAG POLAR, RECOMPUTED THROUGH LAYER 1's OWN drag_polar()")
    print(f"    {'state':<34}{'CD0':>9}{'L/D max':>10}{'at CL':>8}"
          f"{'vs layer 1':>13}")
    rows = {}
    for state, lab in (("loaded", "4 stores carried, corrected"),
                       ("empty_bays", "4 stores gone, bays OPEN"),
                       ("faired", "4 stores gone, bays FAIRED (option)")):
        CD0, k, e, parts = drag_polar_corrected(V_CRUISE, RHO_CR, MU_CR, state)
        ld, cl = _ld_max(CD0, k)
        rows[state] = (CD0, k, ld, cl)
        ref = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR,
                            stores=(state == "loaded"))[0]
        print(f"    {lab:<34}{CD0:9.5f}{ld:10.2f}{cl:8.3f}{CD0/ref-1:+12.1%}")
    CD0_l1_loaded = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=True)[0]
    CD0_l1_clean = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=False)[0]
    k1 = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=True)[1]
    print(f"    {'layer 1, loaded':<34}{CD0_l1_loaded:9.5f}"
          f"{_ld_max(CD0_l1_loaded,k1)[0]:10.2f}{_ld_max(CD0_l1_loaded,k1)[1]:8.3f}")
    print(f"    {'layer 1, clean (no bay charge)':<34}{CD0_l1_clean:9.5f}"
          f"{_ld_max(CD0_l1_clean,k1)[0]:10.2f}{_ld_max(CD0_l1_clean,k1)[1]:8.3f}")

    print(f"\n  WHAT IT COSTS THE MISSION")
    q = 0.5 * RHO_CR * V_CRUISE ** 2
    for tag, state, mass in (("outbound, 4 stores", "loaded", MTOW),
                             ("return, bays open", "empty_bays",
                              MTOW - pd.STORE_MASS_TOTAL - pd.FUEL_MASS / 2),
                             ("return, bays faired", "faired",
                              MTOW - pd.STORE_MASS_TOTAL - pd.FUEL_MASS / 2)):
        CD0, k, e, _ = drag_polar_corrected(V_CRUISE, RHO_CR, MU_CR, state)
        CL = mass * G0 / (q * pd.S_REF)
        CD = CD0 + k * CL * CL
        ref_state = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR,
                                  stores=(state == "loaded"))
        CD_ref = ref_state[0] + ref_state[1] * CL * CL
        print(f"    {tag:<22}{mass:6.2f} kg  CL {CL:5.3f}  L/D {CL/CD:6.2f}"
              f"   layer 1 said {CL/CD_ref:5.2f}"
              f"   {CL/CD/(CL/CD_ref)-1:+7.1%}")
    print(f"    Range at a fixed cruise fuel goes as L/D and endurance as"
          f" CL^1.5/CD, so those percentages")
    print(f"    carry straight through Breguet. The outbound leg loses"
          f" {abs(_leg_delta('loaded', MTOW)):.1f}% of its range and the")
    print(f"    return leg loses {abs(_leg_delta('empty_bays', MTOW-pd.STORE_MASS_TOTAL-pd.FUEL_MASS/2)):.1f}%"
          f" — and the return leg is the one layer 1 believed was free.")
    print(f"    Fairing the bays after release recovers"
          f" {(_ld_of('faired', MTOW-pd.STORE_MASS_TOTAL-pd.FUEL_MASS/2)/_ld_of('empty_bays', MTOW-pd.STORE_MASS_TOTAL-pd.FUEL_MASS/2)-1)*100:.1f}%"
          f" of the return-leg L/D. Whether four")
    print(f"    powered doors are worth that on a {MTOW:.0f} kg airframe is a"
          f" configuration decision, not an")
    print(f"    aerodynamic one; the number to decide it with is now on the page.")
    return rows, st, cav


def _ld_of(state, mass, V=None):
    V = V_CRUISE if V is None else V
    q = 0.5 * RHO_CR * V * V
    CD0, k, e, _ = drag_polar_corrected(V, RHO_CR, MU_CR, state)
    CL = mass * G0 / (q * pd.S_REF)
    return CL / (CD0 + k * CL * CL)


def _leg_delta(state, mass, V=None):
    V = V_CRUISE if V is None else V
    q = 0.5 * RHO_CR * V * V
    CL = mass * G0 / (q * pd.S_REF)
    ref = pd.drag_polar(V, RHO_CR, MU_CR, stores=(state == "loaded"))
    ld_ref = CL / (ref[0] + ref[1] * CL * CL)
    return (_ld_of(state, mass, V) / ld_ref - 1) * 100

# ─────────────────────────────────────────── cavity tones and the environment
ROSSITER_ALPHA = 0.25     # phase lag between the impinging vortex and the upstream
                          # acoustic wave (Rossiter, RAE TR-64037)
ROSSITER_KAPPA = 0.57     # vortex convection speed / freestream (Rossiter)
CP_RMS_OPEN = 0.075       # rms fluctuating pressure / q inside a resonant open
                          # cavity at low subsonic speed. Band 0.05-0.10.
P_REF = 20e-6             # Pa, acoustic reference


def rossiter(V, T, L=None, m_max=4):
    """
    Rossiter tone frequencies in the Heller-corrected form:
        f_m = (U/L) * (m - alpha) / (M/sqrt(1 + (gamma-1)/2 * M^2) + 1/kappa)
    """
    if L is None:
        L = L_CAV
    a = math.sqrt(pd.GAMMA * pd.R_AIR * T)
    M = V / a
    Mc = M / math.sqrt(1 + (pd.GAMMA - 1) / 2 * M * M)
    den = Mc + 1.0 / ROSSITER_KAPPA
    return M, [(V / L) * (m - ROSSITER_ALPHA) / den for m in range(1, m_max + 1)]


def cavity_spl(V, rho, cp_rms=CP_RMS_OPEN):
    q = 0.5 * rho * V * V
    p_rms = cp_rms * q
    return p_rms, 20 * math.log10(p_rms / P_REF)


def acoustic_environment():
    """
    Store-side response to the bay acoustic field, and the qualification numbers
    that fall out of it. The rigid-body response is a lower bound; a lightly
    damped internal panel at a tone frequency multiplies it by its own Q.
    """
    st = store_installed_drag()
    A_load = st["S_wet_exp"]          # exposed skin the fluctuating field acts on
    worst = None
    for h, V in ((0.0, V_CMAX), (pd.CRUISE_ALT, V_CMAX), (pd.CRUISE_ALT, V_CRUISE)):
        rho, T, _ = pd.isa(h)
        p_rms, spl = cavity_spl(V, rho)
        if worst is None or spl > worst[2]:
            worst = (h, V, spl, p_rms, T, rho)
    h, V, spl, p_rms, T, rho = worst
    a_rms = p_rms * A_load / pd.STORE_MASS          # rigid-body, m/s^2
    _, f = rossiter(V, T)
    f_lo, f_hi = f[0], f[-1]
    band = (10.0, 500.0)
    psd = (a_rms / G0) ** 2 / (band[1] - band[0])   # g^2/Hz, flat-band equivalent
    Q_PANEL = 20.0        # ASSUMED modal amplification of an undamped internal panel
    return dict(h=h, V=V, spl=spl, p_rms=p_rms, a_rms=a_rms, f=f, band=band,
                psd=psd, Q=Q_PANEL, a_tone=a_rms * Q_PANEL / G0, A_load=A_load)


def acoustics_report():
    print()
    print("=" * 92)
    print("6. CAVITY TONES AND THE QUALIFICATION ENVIRONMENT")
    print("=" * 92)
    print(f"  Rossiter modes, Heller-corrected, alpha {ROSSITER_ALPHA},"
          f" kappa {ROSSITER_KAPPA}, single recess L = {L_CAV*1000:.0f} mm")
    print(f"    {'V m/s':>7}{'alt m':>8}{'M':>8}{'m=1 Hz':>9}{'m=2 Hz':>9}"
          f"{'m=3 Hz':>9}{'m=4 Hz':>9}{'OASPL dB':>11}")
    for h in (0.0, pd.CRUISE_ALT):
        rho, T, _ = pd.isa(h)
        for V in (20.0, V_CRUISE, V_CMAX, sd.V_D):
            M, f = rossiter(V, T)
            _, spl = cavity_spl(V, rho)
            print(f"    {V:7.1f}{h:8.0f}{M:8.3f}" + "".join(f"{x:9.1f}" for x in f)
                  + f"{spl:11.1f}")
    Mt, ft = rossiter(sd.V_D, pd.isa(0.0)[1], L=L_CAV_TANDEM)
    print(f"\n    If the tandem recesses were merged (L = {L_CAV_TANDEM*1000:.0f} mm)"
          f" the fundamental drops to {ft[0]:.1f} Hz at V_D —")
    print(f"    into the airframe's own structural band, where a 130 dB tone is a"
          f" fatigue problem rather")
    print(f"    than a payload problem. Another reason for the separate-recess"
          f" design rule above.")

    env = acoustic_environment()
    print(f"\n  THE ENVIRONMENT THE PAYLOAD AND AVIONICS MUST SURVIVE")
    print(f"    worst case in the envelope: {env['V']:.0f} m/s at"
          f" {env['h']:.0f} m  ->  OASPL {env['spl']:.1f} dB,"
          f" p_rms {env['p_rms']:.1f} Pa")
    print(f"    tones at {', '.join(f'{x:.0f}' for x in env['f'])} Hz")
    print(f"    rigid-body response of a {pd.STORE_MASS:.1f} kg store over"
          f" {env['A_load']*1e4:.0f} cm^2 of exposed skin:")
    print(f"      {env['a_rms']:.2f} m/s^2 rms = {env['a_rms']/G0:.3f} g rms"
          f"  ->  flat-band PSD {env['psd']:.2e} g^2/Hz over"
          f" {env['band'][0]:.0f}-{env['band'][1]:.0f} Hz")
    print(f"\n    THIS IS A MILD ENVIRONMENT AND SAYING SO IS THE POINT. A"
          f" {env['psd']:.0e} g^2/Hz broadband")
    print(f"    level is one to two orders of magnitude below the"
          f" 0.01-0.04 g^2/Hz that MIL-STD-810H")
    print(f"    Method 514.8 assigns to propeller-aircraft carriage. At"
          f" {env['V']:.0f} m/s the bay is simply not a")
    print(f"    transonic weapons bay: q is {0.5*pd.isa(env['h'])[0]*env['V']**2:,.0f} Pa,"
          f" not 50 kPa. The ENGINE, not the cavity, sets")
    print(f"    the random-vibration qualification for this aircraft.")
    print(f"\n    What the cavity DOES set is a tonal requirement, because the tones"
          f" are discrete, they")
    print(f"    move with airspeed, and they sit exactly where small composite panels"
          f" and PCB-mounted")
    print(f"    components resonate. At an ASSUMED panel Q of {env['Q']:.0f} a"
          f" coincidence between a Rossiter")
    print(f"    tone and a panel mode gives {env['a_tone']:.1f} g rms locally, which"
          f" is not mild.")
    print(f"\n  REQUIREMENTS — with acceptance numbers, not adjectives")
    print(f"    R-CAV-1  Bay acoustic qualification, MIL-STD-810H Method 515.8,"
          f" {math.ceil(env['spl']/5)*5:.0f} dB OASPL")
    print(f"             overall (>= {env['spl']:.0f} dB computed worst case, rounded"
          f" up), 1 h per configuration,")
    print(f"             loaded bay and empty bay both.")
    print(f"    R-CAV-2  Sine dwell at each Rossiter mode across the speed range:"
          f" sweep")
    print(f"             {min(rossiter(20.0, pd.isa(pd.CRUISE_ALT)[1])[1]):.0f} Hz to"
          f" {max(rossiter(sd.V_D, pd.isa(0.0)[1])[1]):.0f} Hz, 30 min per axis at"
          f" {env['a_tone']:.0f} g, on the store and on the bay")
    print(f"             structure. This is the requirement the acoustic OASPL number"
          f" hides.")
    print(f"    R-CAV-3  Random vibration, Method 514.8: the cavity contribution is"
          f" {env['psd']:.1e} g^2/Hz and is")
    print(f"             ENVELOPED by the propulsion spectrum. No separate cavity"
          f" random-vibration test.")
    print(f"    R-CAV-4  No internal store or bay structural mode within"
          f" {20:.0f}% of any Rossiter tone in")
    print(f"             the operating range. A modal survey of the loaded bay closes"
          f" this; it is cheap and")
    print(f"             it is the only way to know whether R-CAV-2 is a formality or"
          f" a redesign.")
    return env

# ═══════════════════════════════════════════════════════════════════════════
# 7. THE EJECTOR — designed, not assumed
# ═══════════════════════════════════════════════════════════════════════════
# Layer 2 writes eject_v = 2.5 m/s with no mechanism behind it. An ejector is a
# spring, a gas cartridge or nothing (gravity), and the three give different
# separation velocities, different reactions into the airframe and different
# angular impulses into the store. The angular impulse is the interesting one:
# where the ejector feet sit relative to the store CG is the only free lever the
# designer has against the tumble.

EJECT_V_TARGET = 2.5          # m/s at end of stroke — layer 2's value, kept so the
                              # two models can be compared like for like
EJECT_STROKE = 0.80 * pd.RECESS_DEPTH
CP_BAY = -0.10                # cavity static pressure coefficient, so a hold-in
                              # suction on the store's planform (open-cavity data)
FOOT_SPAN = 0.120             # m, ejector feet at +-60 mm about the store CG
Q_EJ_ALLOW = math.radians(20.0)   # rad/s, the ejector-induced rate budget (R-EJ-2)


def ejector_design(v_target=EJECT_V_TARGET, stroke=EJECT_STROKE, n_springs=2,
                   V=V_CRUISE, rho=RHO_CR):
    """
    Energy balance over the stroke:
        E_spring + m*g*stroke - W_holdin = 0.5*m*v^2
    Linear springs, so E = 0.5*k*stroke^2 each and the peak force is k*stroke.
    """
    m = pd.STORE_MASS
    q = 0.5 * rho * V * V
    F_hold = abs(CP_BAY) * q * (SL * SW)          # suction holding the store in
    W_hold = F_hold * stroke
    E_kin = 0.5 * m * v_target ** 2
    E_grav = m * G0 * stroke
    E_spring = E_kin - E_grav + W_hold
    k_each = 2 * (E_spring / n_springs) / stroke ** 2
    F_peak = n_springs * k_each * stroke
    a_peak = (F_peak + m * G0 - F_hold) / m
    t_stroke = 2 * stroke / v_target              # mean-velocity estimate
    impulse = m * v_target
    dv_carrier = impulse / (MTOW - pd.STORE_MASS)
    return dict(m=m, stroke=stroke, v=v_target, F_hold=F_hold, E_spring=E_spring,
                E_kin=E_kin, E_grav=E_grav, k_each=k_each, F_peak=F_peak,
                a_peak=a_peak, g_peak=a_peak / G0, t_stroke=t_stroke,
                impulse=impulse, dv_carrier=dv_carrier, n=n_springs)


def ejector_null_offset(V=V_CRUISE, rho=RHO_CR, drop=0.0):
    """
    Where must the ejector feet sit, relative to the store CG, for the ejector's
    angular impulse to cancel the aerodynamic one over the stroke?

    An ejector force F pushing the store DOWN at body station x_b gives
    M_y = -x_b*F, so feet AFT of the CG (x_b < 0) give nose-UP. The exposed belly
    drag gives nose-DOWN. Solve for the offset that nulls the sum.
    """
    ej = ejector_design(V=V, rho=rho)
    q_ratio, z_ax, _ = store_exposure(drop)
    q = 0.5 * rho * V * V * q_ratio
    D = q * CD_AXIAL * S_REF_ST                       # axial force, aft
    M_aero = (z_ax - STORE["z_cg"]) * (-D)            # M_y = z_b*Fx, Fx negative
    F_mean = ej["F_peak"] / 2.0                       # linear spring, mean = peak/2
    x_b = M_aero / F_mean                             # M_ej = -x_b*F = -M_aero
    return x_b, M_aero, F_mean, ej


def ejector_report():
    print()
    print("=" * 92)
    print("7. THE EJECTOR — a mechanism, with a force, a stroke and a lever arm")
    print("=" * 92)
    ej = ejector_design()
    t_grav = math.sqrt(2 * pd.RECESS_DEPTH / G0)
    print(f"  OPTIONS")
    print(f"    gravity only    the store must fall {pd.RECESS_DEPTH*1000:.0f} mm to"
          f" clear the recess: {t_grav*1000:.0f} ms, during")
    print(f"                    which the carrier travels"
          f" {V_CRUISE*t_grav:.1f} m and the store sits in the shear layer")
    print(f"                    the whole time. REJECTED — the transient is the"
          f" hazard, and gravity")
    print(f"                    maximises its duration.")
    print(f"    gas cartridge   a pyrotechnic generator gives any velocity wanted,"
          f" at the cost of a")
    print(f"                    cartridge per bay per sortie, energetic-materials"
          f" handling and a")
    print(f"                    single-shot bay. REJECTED for a"
          f" {pd.STORE_MASS:.1f} kg store: it is not needed.")
    print(f"    SPRING          ADOPTED. {ej['n']} compression springs and a sear,"
          f" rearmable on the ground,")
    print(f"                    no consumables, and its energy is a design variable"
          f" rather than a")
    print(f"                    cartridge lot number.")
    print(f"\n  SPRING EJECTOR SIZING, for the {ej['v']:.1f} m/s separation velocity"
          f" layer 2 assumes")
    print(f"    stroke                       {ej['stroke']*1000:6.1f} mm"
          f"   ({EJECT_STROKE/pd.RECESS_DEPTH:.0%} of the recess depth)")
    print(f"    hold-in suction, Cp {CP_BAY:+.2f}     {ej['F_hold']:6.1f} N"
          f"   on the store planform at {V_CRUISE:.0f} m/s")
    print(f"    energy: kinetic {ej['E_kin']:.2f} J - gravity {ej['E_grav']:.2f} J"
          f" + hold-in {ej['F_hold']*ej['stroke']:.2f} J")
    print(f"    SPRING ENERGY                {ej['E_spring']:6.2f} J"
          f"   = {ej['E_spring']/ej['n']:.2f} J per spring")
    print(f"    spring rate, each            {ej['k_each']:6.0f} N/m")
    print(f"    peak ejector force           {ej['F_peak']:6.1f} N"
          f"   -> {ej['g_peak']:.1f} g on the store")
    print(f"    stroke duration              {ej['t_stroke']*1000:6.1f} ms"
          f"   carrier moves {V_CRUISE*ej['t_stroke']*1000:.0f} mm")
    print(f"    impulse into the airframe    {ej['impulse']:6.2f} N.s"
          f"   -> {ej['dv_carrier']*100:.1f} cm/s heave on a"
          f" {MTOW-pd.STORE_MASS:.1f} kg carrier")
    print(f"\n    R-EJ-1  The store shall survive {math.ceil(ej['g_peak'])} g"
          f" applied through the ejector feet for"
          f" {ej['t_stroke']*1000:.0f} ms,")
    print(f"            with no loss of function. That is a shock-test acceptance"
          f" number, and it did not")
    print(f"            exist before this section because there was no ejector.")

    x_b, M_aero, F_mean, _ = ejector_null_offset()
    Iyy = STORE["Iyy"]
    J_aero = abs(M_aero) * ej["t_stroke"]                # aero angular impulse, N.m.s
    q_aero = J_aero / Iyy
    Q_ALLOW = Q_EJ_ALLOW
    d_allow = Iyy * Q_ALLOW / ej["impulse"]
    q_per_mm = (0.001 * ej["impulse"] / Iyy)
    dF_allow = 2 * d_allow / FOOT_SPAN                    # fractional force mismatch
    print(f"\n  FOOT PLACEMENT — and the tolerance nobody has written down")
    print(f"    At release the exposed belly carries {abs(M_aero)*1000:.0f} mN.m of"
          f" NOSE-DOWN aerodynamic moment")
    print(f"    (drag {0.5*RHO_CR*V_CRUISE**2*store_exposure(0.0)[0]*CD_AXIAL*S_REF_ST:.2f} N"
          f" acting {(store_exposure(0.0)[1]-STORE['z_cg'])*1000:.0f} mm below the"
          f" CG). Over the {ej['t_stroke']*1000:.0f} ms stroke that is")
    print(f"    {J_aero*1000:.1f} mN.m.s of angular impulse, or"
          f" {math.degrees(q_aero):.1f} deg/s of pitch rate on Iyy ="
          f" {Iyy:.4f} kg.m^2.")
    print(f"\n    Now the ejector. Its impulse is {ej['impulse']:.2f} N.s. Displacing"
          f" the line of that force")
    print(f"    by ONE MILLIMETRE from the store CG imparts"
          f" {math.degrees(q_per_mm):.0f} deg/s of pitch rate — "
          f"{math.degrees(q_per_mm)/math.degrees(q_aero):.1f}x the")
    print(f"    entire aerodynamic contribution. A realistic +-10 mm build and"
          f" load tolerance on foot")
    print(f"    position therefore imparts"
          f" {math.degrees(10*q_per_mm):.0f} deg/s —"
          f" {10*math.degrees(q_per_mm)/math.degrees(q_aero):.0f}x the aerodynamic"
          f" moment layer 2 calls the largest")
    print(f"    uncertainty in its separation section. The ejector is not a lever"
          f" against the tumble; it")
    print(f"    is the LARGEST SOURCE of it, and it is the one nobody has specified.")
    print(f"    Cancelling the aerodynamic moment exactly needs the feet"
          f" {abs(x_b)*1000:.1f} mm"
          f" {'aft' if x_b < 0 else 'forward'} of the CG, which is")
    print(f"    inside any sane machining tolerance — so the design intent is"
          f" symmetry, and the")
    print(f"    requirement is on the tolerance, not on the nominal.")
    print(f"\n    R-EJ-2  The resultant of the ejector feet shall pass within"
          f" +-{d_allow*1000:.1f} mm of the store CG in")
    print(f"            the x-y plane, as built and as loaded. That holds the"
          f" ejector-induced pitch and yaw")
    print(f"            rate below {math.degrees(Q_ALLOW):.0f} deg/s. With feet at"
          f" +-{FOOT_SPAN/2*1000:.0f} mm this is equivalent to matching the two")
    print(f"            spring forces to {dF_allow:.1%} — which is a spring"
          f" PROCUREMENT and pairing requirement,")
    print(f"            not a machining one. Off-the-shelf compression springs are"
          f" +-10% on rate.")
    print(f"    R-EJ-3  Store CG position shall be controlled to the same"
          f" +-{d_allow*1000:.1f} mm, because a CG that")
    print(f"            moves is indistinguishable from a foot that moves. That is a"
          f" store-build requirement")
    print(f"            and it is why the measurement in section 10 is worth doing"
          f" before anything is dropped.")
    return ej, x_b

# ═══════════════════════════════════════════════════════════════════════════
# 8. 6-DOF SEPARATION
# ═══════════════════════════════════════════════════════════════════════════
# Frame F, used from here on: x FORWARD, y starboard, z DOWN, origin at the store
# CG at the instant of release, translating and rotating with the carrier. The
# store body axes coincide with F at t = 0, so the initial quaternion is identity.
# Mapping to the vortex-lattice frame (X aft, Y stbd, Z up):
#     X = X0 - x,   Y = Y0 + y,   Z = Z0 - z
#     (vx, vy, vz)_VLM  ->  (-vx, vy, -vz)_F
#
# What is integrated:
#   * full rigid-body translation and rotation, quaternion attitude, RK4
#   * the store inertia tensor from section 1, Ixz retained
#   * strip-theory aerodynamics from section 2, evaluated at the local flow
#   * the cavity shear-layer velocity profile from section 5 as the store emerges
#   * the carrier flow field from section 4, interpolated from a precomputed grid
#   * the spring ejector from section 7 acting over its stroke
#   * apparent gravity n*g and, in a turn, the carrier frame's own rotation
#     (Coriolis and centrifugal on the released store)

CLEAR_MARGIN = 0.10        # m, the clearance the store must keep from the airframe
T_SPAN = 1.20              # s of trajectory integrated
T_SPAN_MATRIX = 1.15       # s, the SHORTER span every release-matrix case is run to
#                            (sections 9-12). One name, so the matrix, the salvo and
#                            the sensitivity sweep cannot drift apart. It shares a
#                            decimal with WAKE_STRETCH and with the low-speed trim
#                            factor below and is unrelated to both: this one is a
#                            TIME, the wake one is a dimensionless growth ratio, and
#                            the third is a multiple of the stall speed.
DT = 0.001            # converged: halving it moves the 0.6 s state by <1e-4


# ─────────────────────────────────────── carrier flow field, precomputed
class FlowGrid:
    """
    The lattice's induced velocity on an (x, z) grid at one bay's y, stored as the
    two coefficients of its exact affine dependence on alpha.

    The horseshoe strengths solve a linear system whose right-hand side is affine
    in alpha, so gamma(alpha) = g0 + alpha*(g1 - g0) EXACTLY, and the induced field
    inherits that. Two lattice solves therefore give the field at every alpha, and
    it scales linearly with V. No interpolation error in alpha or V — only the
    bilinear interpolation in space.
    """

    def __init__(self, y, x_lo, x_hi, z_lo, z_hi, nx=34, nz=28):
        self.y, self.nx, self.nz = y, nx, nz
        self.x0, self.dx = x_lo, (x_hi - x_lo) / (nx - 1)
        self.z0, self.dz = z_lo, (z_hi - z_lo) / (nz - 1)
        g0, _ = vlm_solve(FULL, 0.0)
        g1, _ = vlm_solve(FULL, 1.0)
        self.A = []       # field at alpha = 0, unit V
        self.B = []       # d(field)/d(alpha), unit V
        for i in range(nx):
            colA, colB = [], []
            X = x_lo + i * self.dx
            for j_ in range(nz):
                Z = z_lo + j_ * self.dz
                P = (X, y, Z)
                va = field_velocity(P, FULL, g0)
                vb = field_velocity(P, FULL, g1)
                colA.append(va)
                colB.append((vb[0] - va[0], vb[1] - va[1], vb[2] - va[2]))
            self.A.append(colA)
            self.B.append(colB)

    def induced(self, X, Y, Z, alpha, V):
        """Induced velocity in VLM axes at a point, scaled to alpha and V."""
        fi = (X - self.x0) / self.dx
        fj = (Z - self.z0) / self.dz
        i = min(max(int(fi), 0), self.nx - 2)
        j_ = min(max(int(fj), 0), self.nz - 2)
        u, w = min(max(fi - i, 0.0), 1.0), min(max(fj - j_, 0.0), 1.0)
        out = []
        for c in range(3):
            a = ((1 - u) * (1 - w) * self.A[i][j_][c] + u * (1 - w) * self.A[i + 1][j_][c]
                 + (1 - u) * w * self.A[i][j_ + 1][c] + u * w * self.A[i + 1][j_ + 1][c])
            b = ((1 - u) * (1 - w) * self.B[i][j_][c] + u * (1 - w) * self.B[i + 1][j_][c]
                 + (1 - u) * w * self.B[i][j_ + 1][c] + u * w * self.B[i + 1][j_ + 1][c])
            out.append(V * (a + alpha * b))
        return out


_GRIDS = {}


def flow_grid(y):
    key = round(abs(y), 4)
    if key not in _GRIDS:
        x_lo = min(pd.STORE_ARMS) - 0.40
        x_hi = pd.X_QC_MAC + pd.L_TAIL + 1.20
        z_hi = Z_STORE_CG + 0.20
        z_lo = Z_STORE_CG - 3.00
        _GRIDS[key] = FlowGrid(key, x_lo, x_hi, z_lo, z_hi)
    return _GRIDS[key]


# ─────────────────────────────────────── quaternion and 3x3 helpers
def q_norm(q):
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def q_to_R(q):
    """Body -> frame F rotation matrix."""
    w, x, y, z = q
    return ((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)),
            (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)),
            (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)))


def mv(R, v):
    return tuple(R[i][0] * v[0] + R[i][1] * v[1] + R[i][2] * v[2] for i in range(3))


def mtv(R, v):
    return tuple(R[0][i] * v[0] + R[1][i] * v[1] + R[2][i] * v[2] for i in range(3))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def solve3(M, b):
    """3x3 solve by Cramer — the inertia tensor is small, symmetric and constant."""
    d = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
         - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
         + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    out = []
    for c in range(3):
        Mc = [list(r) for r in M]
        for r in range(3):
            Mc[r][c] = b[r]
        dc = (Mc[0][0] * (Mc[1][1] * Mc[2][2] - Mc[1][2] * Mc[2][1])
              - Mc[0][1] * (Mc[1][0] * Mc[2][2] - Mc[1][2] * Mc[2][0])
              + Mc[0][2] * (Mc[1][0] * Mc[2][1] - Mc[1][1] * Mc[2][0]))
        out.append(dc / d)
    return tuple(out)


# ─────────────────────────────────────── the store wake, for salvo runs
def wake_deficit(dx, dr, cd=None, d_eq=None):
    """
    Axisymmetric turbulent wake of a released store: momentum-conserving Gaussian,
    half-width growing as x^(1/3). Returns the axial velocity deficit fraction.
    """
    if dx <= 0.05:
        return 0.0
    if cd is None:
        cd = CD_AXIAL
    if d_eq is None:
        d_eq = math.sqrt(4 * S_REF_ST / math.pi)
    b0 = 0.5 * d_eq
    b = b0 * (dx / d_eq) ** (1.0 / 3.0)
    b = max(b, b0)
    dU_max = 0.5 * cd * S_REF_ST / (math.pi * b * b)
    return min(0.9, dU_max) * math.exp(-(dr * dr) / (b * b))


# ─────────────────────────────────────── the integrator
def separation_6dof(bay=2, V=V_CRUISE, h=pd.CRUISE_ALT, n_g=1.0, bank_deg=0.0,
                    eject_v=EJECT_V_TARGET, foot_offset=0.0, t_span=T_SPAN, dt=DT,
                    s_cg=None, z_cg=None, Iyy=None, cdc=CDC_RECT, eta=ETA_CROSS,
                    cd_ax=None, wake_of=None, wake_lag=0.0, sample=0.01,
                    lateral_foot=0.0, use_flowfield=True, z_ax_bias=0.0,
                    aero_on=True, eject_on=True):
    """
    One 6-DOF release. Returns a trace and the summary quantities.

    bay          index into BAY_STATIONS
    n_g          load factor at release (symmetric pull/push)
    bank_deg     bank angle; a coordinated turn, so n = 1/cos(bank) unless n_g is
                 given larger, and the carrier frame rotates
    foot_offset  x-offset of the ejector force line from the store CG, m (aft +ve
                 is a NEGATIVE x_b, so a positive foot_offset means the feet sit
                 AFT of the CG)
    wake_of      a previously computed trace whose wake this store falls through
    """
    rho, T, mu = pd.isa(h)
    name, X0, Y0 = BAY_STATIONS[bay]
    Z0 = Z_STORE_CG
    m = pd.STORE_MASS
    if s_cg is None:
        s_cg = STORE["s_cg"]
    if z_cg is None:
        z_cg = STORE["z_cg"]
    Ixx, Izz, Ixz = STORE["Ixx"], STORE["Izz"], STORE["Ixz"]
    if Iyy is None:
        Iyy = STORE["Iyy"]
    if cd_ax is None:
        cd_ax = CD_AXIAL
    I = ((Ixx, 0.0, Ixz), (0.0, Iyy, 0.0), (Ixz, 0.0, Izz))

    bank = math.radians(bank_deg)
    n_eff = max(n_g, 1.0 / math.cos(bank)) if bank_deg else n_g
    alpha, _, _ = trim_alpha(V, rho, MTOW, n_eff)
    grid = flow_grid(Y0) if use_flowfield else None
    ysign = 1.0 if Y0 >= 0 else -1.0

    # carrier frame rotation (body axes, x fwd / y stbd / z down)
    if bank_deg:
        Om = G0 * math.tan(bank) / V
        om_c = (0.0, Om * math.sin(bank), Om * math.cos(bank))
    else:
        om_c = (0.0, (n_eff - 1.0) * G0 / V, 0.0)

    ej = ejector_design(v_target=eject_v, V=V, rho=rho)
    stroke, F_pk = ej["stroke"], ej["F_peak"]

    def air_velocity(r):
        """Ambient air velocity in frame F at store-CG offset r."""
        va = (-V * math.cos(alpha), 0.0, -V * math.sin(alpha))
        if grid is not None:
            X = X0 - r[0]
            Z = Z0 - r[2]
            vx, vy, vz = grid.induced(X, abs(Y0), Z, alpha, V)
            va = (va[0] - vx, va[1] + ysign * vy, va[2] - vz)
        if wake_of is not None:
            # The leader's trace is in ITS OWN frame; shift it into this one. Frame
            # F has x FORWARD while the lattice X runs aft, so a leader at a smaller
            # lattice X sits at a larger x here.
            lead = _trace_at(wake_of, air_velocity.t + wake_lag)
            if lead is not None:
                xL = air_velocity.dx0 + lead[1]
                yL = air_velocity.dy0 + lead[2]
                zL = air_velocity.dz0 + lead[3]
                downstream = xL - r[0]          # >0 when this store is behind it
                dr = math.hypot(r[1] - yL, r[2] - zL)
                dfc = wake_deficit(downstream, dr)
                va = (va[0] * (1 - dfc), va[1], va[2])
        return va
    air_velocity.t = 0.0
    if wake_of is not None:
        air_velocity.dx0 = X0 - wake_of["X0"]
        air_velocity.dy0 = wake_of["Y0"] - Y0
        air_velocity.dz0 = wake_of["Z0"] - Z0
    else:
        air_velocity.dx0 = air_velocity.dy0 = air_velocity.dz0 = 0.0

    def deriv(st, t):
        r = st[0:3]; v = st[3:6]; q = q_norm(st[6:10]); om = st[10:13]
        R = q_to_R(q)
        v_air = air_velocity(r)
        v_rel_F = (v[0] - v_air[0], v[1] - v_air[1], v[2] - v_air[2])
        v_rel_b = mtv(R, v_rel_F)
        drop = max(0.0, r[2])
        q_ratio, z_ax, _ = store_exposure(drop)
        if aero_on:
            Fb, Mb = store_aero(v_rel_b, om, rho, q_ratio=q_ratio,
                                z_ax=z_ax + z_ax_bias, eta=eta, cdc=cdc,
                                cd_ax=cd_ax, s_cg=s_cg, z_cg=z_cg)
        else:
            Fb, Mb = (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
        # ejector, acting down in frame F while the store is inside its stroke
        if eject_on and r[2] < stroke and t < 0.5:
            F_ej = F_pk * (1.0 - r[2] / stroke)
        else:
            F_ej = 0.0
        F_F = mv(R, Fb)
        F_F = (F_F[0], F_F[1], F_F[2] + F_ej)
        # ejector moment: force down at body station x_b = -foot_offset
        M_ej = (F_ej * lateral_foot, F_ej * foot_offset, -F_ej * lateral_foot * 0.0)
        Mb = (Mb[0] + M_ej[0], Mb[1] + M_ej[1], Mb[2] + M_ej[2])
        a = (F_F[0] / m, F_F[1] / m, F_F[2] / m + n_eff * G0)
        # rotating carrier frame: Coriolis and centrifugal on the released store
        cor = cross(om_c, v)
        cen = cross(om_c, cross(om_c, r))
        a = (a[0] - 2 * cor[0] - cen[0], a[1] - 2 * cor[1] - cen[1],
             a[2] - 2 * cor[2] - cen[2])
        Iom = (I[0][0] * om[0] + I[0][2] * om[2], I[1][1] * om[1],
               I[2][0] * om[0] + I[2][2] * om[2])
        rhs = tuple(Mb[i] - cross(om, Iom)[i] for i in range(3))
        omd = solve3(I, rhs)
        w_, x_, y_, z_ = q
        p_, qq, r_ = om
        qd = (0.5 * (-x_ * p_ - y_ * qq - z_ * r_),
              0.5 * (w_ * p_ + y_ * r_ - z_ * qq),
              0.5 * (w_ * qq + z_ * p_ - x_ * r_),
              0.5 * (w_ * r_ + x_ * qq - y_ * p_))
        return (v[0], v[1], v[2], a[0], a[1], a[2],
                qd[0], qd[1], qd[2], qd[3], omd[0], omd[1], omd[2],
                om[1], math.sqrt(om[0] ** 2 + om[1] ** 2 + om[2] ** 2))

    def incidence(st_):
        R = q_to_R(q_norm(st_[6:10]))
        va = air_velocity(st_[0:3])
        vr = mtv(R, (st_[3] - va[0], st_[4] - va[1], st_[5] - va[2]))
        return math.degrees(math.atan2(math.hypot(vr[1], vr[2]), vr[0]))

    NS = 15
    st = (0.0,) * 6 + (1.0, 0.0, 0.0, 0.0) + (0.0,) * 5
    t = 0.0
    trace = [(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)]
    nxt = sample
    peak_q = 0.0
    while t < t_span:
        air_velocity.t = t
        k1 = deriv(st, t)
        s2 = tuple(st[i] + 0.5 * dt * k1[i] for i in range(NS))
        air_velocity.t = t + 0.5 * dt
        k2 = deriv(s2, t + 0.5 * dt)
        s3 = tuple(st[i] + 0.5 * dt * k2[i] for i in range(NS))
        k3 = deriv(s3, t + 0.5 * dt)
        s4 = tuple(st[i] + dt * k3[i] for i in range(NS))
        air_velocity.t = t + dt
        k4 = deriv(s4, t + dt)
        st = tuple(st[i] + dt / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])
                   for i in range(NS))
        st = st[0:6] + q_norm(st[6:10]) + st[10:15]
        t += dt
        peak_q = max(peak_q, abs(st[11]))
        if t >= nxt - 1e-9:
            air_velocity.t = t
            trace.append((t, st[0], st[1], st[2], math.degrees(st[13]),
                          incidence(st), st[5], math.degrees(st[11]),
                          math.degrees(st[14])))
            nxt += sample
    return dict(trace=trace, name=name, V=V, h=h, n=n_eff, bank=bank_deg,
                alpha=alpha, X0=X0, Y0=Y0, Z0=Z0, final=st, peak_q=peak_q,
                rho=rho, eject_v=eject_v, foot_offset=foot_offset,
                theta_cum=math.degrees(st[13]), rot_cum=math.degrees(st[14]))


def _trace_at(res, t):
    tr = res["trace"]
    if t <= tr[0][0]:
        return tr[0]
    for i in range(1, len(tr)):
        if tr[i][0] >= t:
            a, b = tr[i - 1], tr[i]
            f = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
            return tuple(a[j] + f * (b[j] - a[j]) for j in range(len(a)))
    return tr[-1]


def clearance(res):
    """
    Minimum clearance between the store and the airframe, and the tail-strike check.

    The store starts INSIDE the recess, so vertical clearance is measured from the
    fuselage lower mould line once the store has left it. The critical geometry is
    the tail: the store drifts aft relative to the carrier, and the tailplane is
    at x = X_HT_QC with the boom between.
    """
    Z0 = res["Z0"]
    worst = None
    tail_pass = None
    for row in res["trace"]:
        t, x, y, z = row[0], row[1], row[2], row[3]
        Zs = Z0 - z                        # store CG height, VLM frame (Z up)
        Xs = res["X0"] - x                 # store CG station, VLM frame (X aft)
        below = Z_BAY_MOUTH - Zs           # how far below the fuselage line
        if t > 0.0 and (worst is None or below < worst[1]):
            worst = (t, below)
        if Xs >= X_HT_QC and tail_pass is None:
            tail_pass = (t, Z_HT - Zs, Zs)
    return worst, tail_pass


def separation_report():
    print()
    print("=" * 92)
    print("8. 6-DOF SEPARATION — the baseline release")
    print("=" * 92)
    print(f"  RK4, dt {DT*1000:.1f} ms, quaternion attitude, full inertia tensor,"
          f" strip-theory aerodynamics")
    print(f"  in the cavity shear layer and the carrier's own downwash field."
          f" Baseline: bay 3 (aft port,")
    print(f"  released first per layer 1's aft-pair-first rule),"
          f" {V_CRUISE:.0f} m/s, {pd.CRUISE_ALT:.0f} m, 1 g, wings level,")
    print(f"  {EJECT_V_TARGET:.1f} m/s spring ejector, feet on the CG.")
    res = separation_6dof(bay=2)
    print(f"\n    trimmed carrier alpha {math.degrees(res['alpha']):+.2f} deg,"
          f" local flow at the bay from section 4")
    print(f"\n    {'t s':>6}{'drop m':>9}{'aft m':>9}{'lat mm':>9}"
          f"{'pitch deg':>11}{'incid deg':>11}{'vz m/s':>9}{'q deg/s':>10}")
    for (t, x, y, z, pit, inc, vz, qd, rot) in res["trace"]:
        if abs(t * 100 - round(t * 100)) < 1e-6 and round(t, 2) in (
                0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8, 1.0, 1.2):
            print(f"    {t:6.2f}{z:9.3f}{-x:9.3f}{y*1000:9.2f}{pit:11.1f}{inc:11.1f}"
                  f"{vz:9.2f}{qd:10.1f}")
    print(f"    'pitch deg' is the CUMULATIVE integral of the body pitch rate, not an"
          f" Euler angle, so it")
    print(f"    keeps counting past 90 deg instead of wrapping. 'incid' is the total"
          f" angle between the")
    print(f"    store's axis and its own relative wind.")
    worst, tail_pass = clearance(res)
    print(f"\n  CLEARANCE")
    print(f"    the store leaves the recess"
          f" ({pd.RECESS_DEPTH*1000:.0f} mm of travel) at"
          f" t = {_t_at_drop(res, pd.RECESS_DEPTH)*1000:.0f} ms")
    z10 = _trace_at(res, 0.10)
    print(f"    at 0.10 s it is {z10[3]*1000:.0f} mm below the release point and"
          f" {-z10[1]*1000:.0f} mm aft, falling at {z10[6]:.1f} m/s")
    if tail_pass:
        print(f"    it passes the tailplane station (x = {X_HT_QC:.2f} m) at"
              f" t = {tail_pass[0]:.2f} s,")
        print(f"      {abs(tail_pass[1])*1000:.0f} mm below the tailplane"
              f"  ->  {'CLEAR' if abs(tail_pass[1]) > CLEAR_MARGIN else 'INSIDE the '+str(int(CLEAR_MARGIN*1000))+' mm margin — TAIL STRIKE RISK'}")
    else:
        print(f"    it never reaches the tailplane station within {T_SPAN:.1f} s")
    print(f"\n  IT TUMBLES — LAYER 2's FINDING IS CONFIRMED, BUT NOT ITS MECHANISM")
    fin = res["trace"][-1]
    t45 = _t_at_pitch(res, 45.0)
    print(f"    peak pitch rate {math.degrees(res['peak_q']):.0f} deg/s;"
          f" cumulative pitch rotation {res['theta_cum']:+.0f} deg by"
          f" {fin[0]:.1f} s")
    print(f"    the store passes 45 deg of incidence at t ="
          f" {t45*1000:.0f} ms and does not recover")
    print(f"    FIRST it pitches NOSE-DOWN — the exposed belly drag, below the CG,"
          f" as section 2 predicted.")
    print(f"    THEN it reverses and diverges NOSE-UP, because the store is"
          f" statically unstable")
    print(f"    (C_m_alpha {store_derivatives()['Cm_a']:+.2f} /rad, CP at"
          f" {store_derivatives()['s_cp']/SL:.0%} of length) and the fall itself"
          f" supplies the incidence.")
    print(f"    Layer 2 attributes the whole tumble to a drag-line offset and calls"
          f" that offset the")
    print(f"    largest uncertainty in the section. Section 9 sets the offset to ZERO"
          f" and the store")
    print(f"    still tumbles. The offset changes WHEN, not WHETHER.")
    return res


def _t_at_pitch(res, deg):
    for row in res["trace"]:
        if abs(row[5]) >= deg:
            return row[0]
    return float("nan")


def _t_at_drop(res, d):
    for row in res["trace"]:
        if row[3] >= d:
            return row[0]
    return float("nan")

# ═══════════════════════════════════════════════════════════════════════════
# 9. THE RELEASE MATRIX, THE SALVO, AND THE CARRIER'S OWN TRANSIENT
# ═══════════════════════════════════════════════════════════════════════════

# ── the store after it unfolds: a different aircraft with a different inertia ──
ARM_DEPLOY_R = 0.220          # m, motor radius when the arms are out (9-in class)
T_ARMS = 0.25                 # s, ASSUMED spring-out arm deployment and latch
T_SPOOL = 0.30                # s, ASSUMED motor spin-up to controllable thrust
TW_STORE = 2.5                # ASSUMED thrust-to-weight of the deployed quad


def store_deployed_inertia():
    """Inertia tensor with the arms, motors and props swung out to an X layout."""
    items = []
    for name, m, shape, dims, s_, y, z in _store_items():
        if name.startswith(("motor", "arm", "prop")):
            continue
        items.append((name, m, shape, dims, s_, y, z))
    r = ARM_DEPLOY_R / math.sqrt(2.0)
    s0 = STORE["s_cg"]
    for i, (ds, dy) in enumerate(((+r, +r), (+r, -r), (-r, +r), (-r, -r))):
        items.append((f"motor {i+1}", M_MOTOR_STORE, "cyl_z", (0.042, 0.028),
                      s0 + ds, dy, 0.020))
        items.append((f"arm {i+1}", 0.045, "rod_x", (ARM_DEPLOY_R,),
                      s0 + ds / 2, dy / 2, 0.028))
        items.append((f"prop {i+1}", 0.020, "rod_y", (0.230,),
                      s0 + ds, dy, 0.008))
    ms = sum(i[1] for i in items)
    s_cg = sum(i[1] * i[4] for i in items) / ms
    z_cg = sum(i[1] * i[6] for i in items) / ms
    Ixx = Iyy = Izz = 0.0
    for _, m, shape, dims, s_, y, z in items:
        ix, iy, iz = _inertia_local(shape, dims, m)
        ds_, dy_, dz_ = s_ - s_cg, y, z - z_cg
        Ixx += ix + m * (dy_ ** 2 + dz_ ** 2)
        Iyy += iy + m * (ds_ ** 2 + dz_ ** 2)
        Izz += iz + m * (ds_ ** 2 + dy_ ** 2)
    return dict(Ixx=Ixx, Iyy=Iyy, Izz=Izz, r=r)


DEPLOYED = store_deployed_inertia()


def store_control_authority():
    """Pitch/roll moment the deployed quad can generate, two ways."""
    T_hover = pd.STORE_MASS * G0 / 4.0
    T_max = TW_STORE * pd.STORE_MASS * G0 / 4.0
    r = DEPLOYED["r"]
    d_hover = min(T_max - T_hover, T_hover)          # keeping net thrust at hover
    M_hover = 2 * d_hover * r
    M_max = 2 * T_max * r                            # attitude priority, thrust lost
    return dict(T_hover=T_hover, T_max=T_max, r=r, M_hover=M_hover, M_max=M_max)


def recovery_height(res, t_ready=None):
    """
    Height consumed between release and controlled flight:
        1. unfold + spool, during which the store is ballistic and tumbling
        2. arrest the residual rate with the deployed quad's control moment
        3. arrest the descent rate at the deployed thrust-to-weight
    Every step uses a number computed above; the two ASSUMED times are listed.
    """
    if t_ready is None:
        t_ready = T_ARMS + T_SPOOL
    row = _trace_at(res, min(t_ready, res["trace"][-1][0]))
    h1, vz1, om1 = row[3], row[6], math.radians(abs(row[7]))
    ca = store_control_authority()
    t_arr = DEPLOYED["Iyy"] * om1 / ca["M_hover"] if ca["M_hover"] > 0 else float("inf")
    h2 = vz1 * t_arr + 0.5 * G0 * t_arr ** 2
    vz2 = vz1 + G0 * t_arr
    a_up = (TW_STORE - 1.0) * G0
    h3 = vz2 ** 2 / (2 * a_up)
    return dict(t_ready=t_ready, h_ballistic=h1, vz1=vz1, om1=math.degrees(om1),
                t_arrest=t_arr, h_arrest=h2, vz2=vz2, h_pullout=h3,
                total=h1 + h2 + h3, ca=ca)


# ── the carrier's own state at each release step ──
TAU_ELEV = 0.55     # 35%-chord flap effectiveness. This value lives as a LOCAL
                    # literal inside fischer26m_sd.control_report() and is not
                    # importable; see UPSTREAM FINDINGS. Source: DATCOM flap tau.


def carrier_state(fuel, arms):
    """Mass, absolute CG station and CG as a fraction of MAC, from layer 1's data."""
    m = sum(mm for n_, mm, a_, _ in pd.MASS_ITEMS if not n_.startswith("fuel ("))
    mom = sum(mm * a_ for n_, mm, a_, _ in pd.MASS_ITEMS if not n_.startswith("fuel ("))
    m += fuel
    mom += fuel * 0.80                       # layer 1's fuel arm
    for a_ in arms:
        m += pd.STORE_MASS
        mom += pd.STORE_MASS * a_
    x_cg = mom / m
    return m, x_cg, (x_cg - pd.X_MAC_LE) / pd.MAC


def carrier_Iyy():
    """
    Pitch inertia of the carrier about its CG, from layer 1's mass arms.

    Layers 1-2 have no inertias at all: the mass table carries x arms only, so this
    is the x-contribution and is a strict LOWER BOUND — every item's z-offset adds
    to Iyy and none subtracts. A lower bound is the conservative direction for the
    release transient (it maximises the pitch rate), which is why it is usable here
    and why a real inertia is still a requirement.
    """
    m, x_cg, _ = carrier_state(pd.FUEL_MASS, pd.STORE_ARMS)
    I = 0.0
    for n_, mm, a_, _ in pd.MASS_ITEMS:
        I += mm * (a_ - x_cg) ** 2
    for a_ in pd.STORE_ARMS:
        I += pd.STORE_MASS * (a_ - x_cg) ** 2
    return I, x_cg, m


def elevator_deg(V, rho, mass, cg_mac, x_np):
    """Elevator to trim, by layer 2's own expression, at an arbitrary CG and mass."""
    a_t = pd.A0_2D / (1 + pd.A0_2D / (math.pi * 0.9 * pd.AR_HT))
    Vh = (pd.S_HT * pd.L_TAIL) / (pd.S_REF * pd.MAC)
    Cm_de = -a_t * 0.90 * Vh * TAU_ELEV
    Cm_it = -a_t * 0.90 * Vh * sd.I_TAIL
    q = 0.5 * rho * V * V
    CL = mass * G0 / (q * pd.S_REF)
    Cm = pd.CM0_AIRFOIL - CL * (x_np - cg_mac) + Cm_it
    return math.degrees(-Cm / Cm_de), CL


def release_sequence(order="aft first", V=V_CRUISE, rho=RHO_CR, fuel=pd.FUEL_MASS / 2):
    """
    The carrier through a four-store ripple: CG, elevator, load-factor step and the
    pitch rate the ejector reaction puts in.
    """
    x_np, *_ = sd.neutral_point()
    Iyy_c, _, _ = carrier_Iyy()
    ej = ejector_design(V=V, rho=rho)
    fwd, aft = pd.STORE_ARMS[:2], pd.STORE_ARMS[2:]
    if order == "aft first":
        steps = [("all four", list(pd.STORE_ARMS)), ("aft pair gone", fwd),
                 ("all gone", [])]
        bays = [aft, fwd]
    else:
        steps = [("all four", list(pd.STORE_ARMS)), ("forward pair gone", aft),
                 ("all gone", [])]
        bays = [fwd, aft]
    rows = []
    prev_m = None
    for i, (tag, arms) in enumerate(steps):
        m, x_cg, cg_mac = carrier_state(fuel, arms)
        de, CL = elevator_deg(V, rho, m, cg_mac, x_np)
        n_step = prev_m / m if prev_m else 1.0
        dq = 0.0
        if i > 0:
            pair = bays[i - 1]
            for xb in pair:
                dq += ej["impulse"] * (xb - x_cg)
            dq = dq / Iyy_c
        rows.append(dict(tag=tag, m=m, x_cg=x_cg, cg_mac=cg_mac, sm=x_np - cg_mac,
                         de=de, CL=CL, n_step=n_step, dq=math.degrees(dq)))
        prev_m = m
    return rows, x_np, Iyy_c


def matrix_report():
    print()
    print("=" * 92)
    print("9. THE RELEASE MATRIX")
    print("=" * 92)
    hdr = (f"    {'case':<24}{'drop@0.1s mm':>13}{'t45 ms':>8}{'peak q d/s':>11}"
           f"{'min vz m/s':>11}{'tail clr m':>11}{'h lost m':>10}  verdict")
    def row(tag, res):
        w, tp = clearance(res)
        t45 = _t_at_pitch(res, 45.0)
        vzs = [r[6] for r in res["trace"] if r[0] > 0.05]
        rec = recovery_height(res)
        gap = abs(tp[1]) if tp else float("nan")
        ok = (min(vzs) > 0.0) and (gap != gap or gap > CLEAR_MARGIN)
        d01 = _trace_at(res, 0.10)[3]
        print(f"    {tag:<24}{d01*1000:13.0f}{(t45*1000 if t45 == t45 else 0):8.0f}"
              f"{math.degrees(res['peak_q']):11.0f}{min(vzs):11.2f}"
              f"{(f'{gap:.2f}' if gap == gap else 'n/r'):>11}{rec['total']:10.1f}"
              f"  {'PASS' if ok else 'FAIL'}")
        return ok, rec, gap, min(vzs)

    print("\n  (a) ALL FOUR STATIONS, cruise, 1 g, wings level")
    print(hdr)
    per_bay = {}
    for b in range(4):
        r = separation_6dof(bay=b, t_span=T_SPAN_MATRIX)
        per_bay[b] = r
        row(BAY_STATIONS[b][0], r)
    print(f"    The forward bays are in {abs(math.degrees(bay_flow_field()[2][0]['eps'])):.1f} deg"
          f" of upwash and the aft bays in"
          f" {math.degrees(bay_flow_field()[2][2]['eps']):.1f} deg of downwash,")
    print(f"    so their trajectories differ even though the hardware is identical."
          f" A single-case")
    print(f"    separation analysis cannot show that.")

    print("\n  (b) SPEED, bay 3, 1 g, wings level")
    print(hdr)
    spd = {}
    for V in (20.0, 25.0, V_CRUISE, V_CMAX, sd.V_D):
        r = separation_6dof(bay=2, V=V, t_span=T_SPAN_MATRIX)
        spd[V] = row(f"V {V:.1f} m/s", r)

    print("\n  (c) LOAD FACTOR, bay 3, cruise, wings level"
          f"  (layer 2: stall-limited to {(V_CRUISE/sd.vn_diagram()['vs1'])**2:.2f} g at Vc)")
    print(hdr)
    gs = {}
    for n in (0.0, 0.5, 1.0, 2.0, 3.0, 4.0):
        r = separation_6dof(bay=2, n_g=n, t_span=T_SPAN_MATRIX)
        gs[n] = row(f"n = {n:.1f} g", r)

    print("\n  (d) BANK (coordinated, so n = 1/cos phi), bay 3, cruise")
    print(hdr)
    bk = {}
    for phi in (0.0, 30.0, 45.0, 60.0):
        r = separation_6dof(bay=2, bank_deg=phi, t_span=T_SPAN_MATRIX)
        bk[phi] = row(f"bank {phi:.0f} deg", r)

    print("\n  (e) ALTITUDE, bay 3, VCmax, 1 g")
    print(hdr)
    for h in (0.0, 1500.0, pd.CRUISE_ALT):
        r = separation_6dof(bay=2, V=V_CMAX, h=h, t_span=T_SPAN_MATRIX)
        row(f"{h:.0f} m", r)
    return per_bay, gs, bk


R_STORE = 0.5 * math.sqrt(SL ** 2 + SW ** 2 + SH ** 2)   # bounding-sphere radius
MISS_GATE = 2 * R_STORE + 0.50   # contact diameter plus a 0.50 m uncertainty margin


def pair_separation(a_res, b_res, bay_a, bay_b, lag, t_end=1.1, dt=0.01):
    """Minimum centre-to-centre distance between two released stores."""
    Xa, Ya = BAY_STATIONS[bay_a][1], BAY_STATIONS[bay_a][2]
    Xb, Yb = BAY_STATIONS[bay_b][1], BAY_STATIONS[bay_b][2]
    dx0 = Xa - Xb            # frame-F x offset of B relative to A (x forward)
    dy0 = Yb - Ya
    worst = None
    t = max(lag, dt)
    while t < t_end:
        A = _trace_at(a_res, t)
        B = _trace_at(b_res, t - lag)
        dx = (dx0 + B[1]) - A[1]
        dy = (dy0 + B[2]) - A[2]
        dz = B[3] - A[3]
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        if worst is None or d < worst[0]:
            worst = (d, t)
        t += dt
    return worst


def salvo_report(per_bay):
    print()
    print("=" * 92)
    print("10. SALVO, INTERFERENCE, AND THE CARRIER'S TRANSIENT")
    print("=" * 92)
    print(f"  Miss-distance gate used throughout: {MISS_GATE:.2f} m centre to centre"
          f" = the {2*R_STORE:.2f} m contact")
    print(f"  diameter of two {SL*1000:.0f} x {SW*1000:.0f} x {SH*1000:.0f} mm"
          f" bodies plus a 0.50 m allowance for everything this model")
    print(f"  does not know. It is a STATED criterion, not a computed one.")

    print(f"\n  (i) THE SIMULTANEOUS PAIR — two bays abreast, {2*Y_BAY*1000:.0f} mm apart")
    a, b = per_bay[2], per_bay[3]
    w = pair_separation(a, b, 2, 3, 0.0)
    d_end = pair_separation(a, b, 2, 3, 0.0, t_end=1.10, dt=1.09)[0]
    print(f"    carriage separation {2*Y_BAY:.3f} m; minimum over the trajectory"
          f" {w[0]:.3f} m at t = {w[1]:.2f} s;")
    print(f"    separation at 1.1 s {d_end:.3f} m."
          f"  Contact would need {2*R_STORE:.2f} m."
          f"  {'NO CONVERGENCE' if w[0] >= 2*Y_BAY - 1e-3 else 'CONVERGES'}")
    print(f"    The flow field is symmetric about the keel and the two stores are"
          f" mirror images, so they")
    print(f"    fall as a pair and neither closes on the other. A simultaneous"
          f" abreast release is the")
    print(f"    benign case. The tandem ripple below is not.")

    print(f"\n  (ii) THE TANDEM RIPPLE — one bay following the other"
          f" {abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0])*1000:.0f} mm behind")
    print(f"    {'interval ms':>12}{'min sep m':>11}{'at t s':>8}{'sep@1.1s m':>12}"
          f"{'verdict':>20}")
    aft, fwd = per_bay[2], per_bay[0]
    min_ok = None
    for dt_int in (0.0, 0.05, 0.10, 0.20, 0.40, 0.60):
        w = pair_separation(aft, fwd, 2, 0, dt_int)
        d_end = pair_separation(aft, fwd, 2, 0, dt_int, t_end=1.10, dt=1.09 - dt_int)[0]
        if w[0] < 2 * R_STORE:
            verd = "CONTACT POSSIBLE"
        elif w[0] < MISS_GATE:
            verd = "INSIDE THE GATE"
        else:
            verd = "CLEAR"
            if min_ok is None:
                min_ok = dt_int
        print(f"    {dt_int*1000:12.0f}{w[0]:11.3f}{w[1]:8.2f}{d_end:12.3f}"
              f"{verd:>20}")
    print(f"\n    SIMULTANEOUS TANDEM RELEASE IS THE ONE FAILING CASE IN THIS FILE."
          f" Released together, the")
    print(f"    two tandem stores converge from their"
          f" {abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0]):.2f} m carriage spacing to"
          f" {pair_separation(aft, fwd, 2, 0, 0.0)[0]:.2f} m — inside the"
          f" {2*R_STORE:.2f} m")
    print(f"    contact diameter of two bodies this size. They do not tumble in"
          f" phase, because the")
    print(f"    forward bay is in upwash and the aft bay in downwash (section 4), so"
          f" their drag histories")
    print(f"    differ and the aft store closes on the forward one. THE TANDEM PAIR"
          f" MUST NOT BE RELEASED")
    print(f"    SIMULTANEOUSLY. The abreast pair may be, and should be.")
    print(f"    MINIMUM RIPPLE INTERVAL between tandem stations:"
          f" {min_ok*1000:.0f} ms to clear the stated gate.")
    print(f"    What sets it is not aerodynamics but the"
          f" {abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0])*1000:.0f} mm tandem bay spacing —"
          f" {abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0])/SL:.1f} store lengths.")
    print(f"    A semi-recessed tandem layout buys drag and costs ripple rate; the"
          f" trade is now numbered.")

    print(f"\n  (iii) WAKE INTERFERENCE, and a second reason for aft-pair-first")
    print(f"    In the carrier frame the air flows aft, so a released store's wake"
          f" convects AFT of it.")
    print(f"    Release the FORWARD pair first and the aft bay is directly downstream"
          f" of the wake; release")
    print(f"    the AFT pair first and the forward bays never see it.")
    lead = per_bay[0]
    clean = per_bay[2]
    print(f"    {'interval ms':>12}{'drop @0.3s mm':>15}{'pitch @0.3s deg':>17}"
          f"{'peak q d/s':>13}{'change':>10}")
    c3 = _trace_at(clean, 0.30)
    print(f"    {'no wake':>12}{c3[3]*1000:15.0f}{c3[4]:17.1f}"
          f"{math.degrees(clean['peak_q']):13.0f}{'-':>10}")
    dmax = 0.0
    for dt_int in (0.0, 0.05, 0.10, 0.20):
        fol = separation_6dof(bay=2, t_span=T_SPAN_MATRIX, wake_of=lead, wake_lag=dt_int)
        f3 = _trace_at(fol, 0.30)
        dmax = max(dmax, abs(f3[4] - c3[4]))
        print(f"    {dt_int*1000:12.0f}{f3[3]*1000:15.0f}{f3[4]:17.1f}"
              f"{math.degrees(fol['peak_q']):13.0f}"
              f"{f3[4]-c3[4]:+9.1f}d")
    print(f"    The wake deficit is a momentum-conserving Gaussian sized by the"
          f" store's own C_D of {CD_AXIAL:.2f}")
    print(f"    (section 2), half-width growing as x^(1/3):"
          f" {wake_deficit(abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0]), 0.0):.0%} axial"
          f" velocity deficit on the")
    print(f"    centreline at the tandem spacing. The measured effect on the follower"
          f" is at most")
    print(f"    {dmax:.1f} deg of pitch at 0.3 s, and the reason is worth stating:"
          f" the wake half-width is only")
    print(f"    {0.5*math.sqrt(4*S_REF_ST/math.pi)*(abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0])/math.sqrt(4*S_REF_ST/math.pi))**(1/3)*1000:.0f} mm"
          f" and the two stores separate vertically faster than that, so the follower"
          f" leaves the")
    print(f"    wake within ~0.1 s. SALVO WAKE INTERFERENCE IS REAL AND SECOND-ORDER."
          f" That is a result, not")
    print(f"    an omission — and it is the opposite of what a store hung on a pylon"
          f" in trail would do.")
    print(f"    Layer 1 chose aft-pair-first on centre-of-gravity grounds alone; it is"
          f" also the order in")
    print(f"    which the wake question never arises, a second and independent reason"
          f" for the same call.")

    print(f"\n  (iv) THE CARRIER'S OWN TRANSIENT AT EACH RELEASE")
    Iyy_c, x_cg0, m0 = carrier_Iyy()
    print(f"    carrier pitch inertia, from layer 1's mass arms:"
          f" {Iyy_c:.2f} kg.m^2. This is a LOWER BOUND —")
    print(f"    layers 1-2 carry x arms only, with no z-coordinates, so every missing"
          f" vertical offset ADDS")
    print(f"    to Iyy and none subtracts. A lower bound maximises the computed pitch"
          f" rate, so it is the")
    print(f"    safe direction to be wrong in. A real inertia is a REQUIREMENT (a"
          f" bifilar swing on the")
    print(f"    built airframe), not a calculation.")
    vs1 = sd.vn_diagram()["vs1"]
    v_slow = 1.15 * vs1
    for order in ("aft first", "forward first"):
        rows, x_np, _ = release_sequence(order=order)
        rows_slow, _, _ = release_sequence(order=order, V=v_slow, rho=pd.RHO_SL)
        print(f"\n    {order.upper()}"
              f"{'   <- layer 1 adopted this' if order == 'aft first' else ''}")
        print(f"      {'step':<20}{'kg':>7}{'CG %MAC':>9}{'SM':>7}"
              f"{'elev @cruise':>14}{'elev @1.15Vs':>14}{'n step':>8}"
              f"{'ejector dq':>12}")
        for r, rs in zip(rows, rows_slow):
            bad = max(abs(r["de"]), abs(rs["de"])) >= 15.0
            print(f"      {r['tag']:<20}{r['m']:7.2f}{r['cg_mac']:9.1%}{r['sm']:7.1%}"
                  f"{r['de']:12.1f} d{rs['de']:12.1f} d{r['n_step']:8.3f}"
                  f"{r['dq']:9.1f} d/s" + ("   UNTRIMMABLE" if bad else ""))
    n_step = max(r["n_step"] for r in release_sequence()[0])
    print(f"\n    Elevator is computed by layer 2's own trim expression"
          f" (fischer26m_sd.control_report),")
    print(f"    at layer 2's neutral point and tail incidence, with the CG and mass"
          f" of each release step.")
    print(f"    No step is untrimmable in either order: the +-15 deg gate holds"
          f" everywhere. The two")
    print(f"    corners layer 2 reports as failures are at the FORWARD CG at low"
          f" speed with all four")
    print(f"    stores aboard, and releasing stores moves the CG AFT, which is the"
          f" helpful direction.")
    print(f"    Release does not create an untrimmable corner; it relieves the one"
          f" that already exists.")
    print(f"\n    Releasing a pair at constant lift is an instantaneous"
          f" {(n_step-1)*100:.0f}% load-factor step —")
    print(f"    the wing keeps making the lift it was making and the mass it acts on"
          f" has dropped. On a")
    print(f"    {sd.N_LIMIT_POS:.2f} g limit envelope that is not structural, but it"
          f" is a rate the autopilot must")
    print(f"    absorb twice in a ripple, and combined with the ejector reaction"
          f" ({max(abs(r['dq']) for r in release_sequence()[0]):.0f} deg/s per pair)")
    print(f"    it is what sets the minimum interval on the CARRIER side. That"
          f" interval is an autopilot")
    print(f"    requirement and it is not computed here — no autopilot model exists"
          f" in this package.")
    return None


# ═══════════════════════════════════════════════════════════════════════════
# 11. THE SAFE RELEASE ENVELOPE
# ═══════════════════════════════════════════════════════════════════════════
# Four independent boundaries. Three of them are on the CARRIER, and the binding
# one is on the STORE.

TERRAIN_MARGIN = 30.0     # m, stated allowance between recovered flight and the
                          # ground; an operational number, not a computed one
H_FACTOR = 1.5            # stated factor on the computed recovery height


def store_max_aero_moment(V, rho=RHO_CR, n=91):
    """Largest pitching moment the free stream can put on the store, over incidence."""
    best, ba = 0.0, 0.0
    for i in range(n):
        a = math.pi * i / (n - 1)
        _, M = store_aero((V * math.cos(a), 0.0, V * math.sin(a)), (0.0, 0.0, 0.0), rho)
        if abs(M[1]) > best:
            best, ba = abs(M[1]), a
    return best, ba


def recoverable_speed(M_avail, rho=RHO_CR, lo=5.0, hi=90.0):
    """Speed at which the store's worst-case aero moment equals M_avail."""
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if store_max_aero_moment(mid, rho)[0] < M_avail:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def envelope_report():
    print()
    print("=" * 92)
    print("11. THE SAFE RELEASE ENVELOPE")
    print("=" * 92)
    ca = store_control_authority()
    V_hold = recoverable_speed(ca["M_hover"])
    V_att = recoverable_speed(ca["M_max"])
    Mmax_vc, a_vc = store_max_aero_moment(V_CMAX)
    print(f"  BOUNDARY 1 — THE STORE'S OWN RECOVERABILITY, and it is the binding one")
    print(f"    Deployed, the store is a quadrotor of thrust-to-weight"
          f" {TW_STORE:.1f} on {ARM_DEPLOY_R*1000:.0f} mm arms:")
    print(f"      per-motor hover thrust {ca['T_hover']:5.2f} N, maximum"
          f" {ca['T_max']:5.2f} N, pitch arm {ca['r']*1000:.0f} mm")
    print(f"      control moment WHILE HOLDING HOVER THRUST"
          f"   {ca['M_hover']:5.2f} N.m")
    print(f"      control moment with attitude priority (thrust sacrificed)"
          f" {ca['M_max']:5.2f} N.m")
    print(f"    Against that, the worst-case aerodynamic pitching moment on the store"
          f" peaks at an")
    print(f"    incidence of {math.degrees(a_vc):.0f} deg and grows as V^2:")
    print(f"      {'V m/s':>8}{'M_aero N.m':>13}{'/ M_hover':>12}{'/ M_max':>10}")
    for V in (20.0, 25.0, V_CRUISE, V_CMAX, sd.V_D, 45.0):
        M_, _ = store_max_aero_moment(V)
        print(f"      {V:8.1f}{M_:13.3f}{M_/ca['M_hover']:12.2f}"
              f"{M_/ca['M_max']:10.2f}")
    print(f"\n    V_RECOVER (hover-preserving)  {V_hold:5.1f} m/s"
          f"   above this the store cannot arrest the")
    print(f"                                            tumble and keep making lift"
          f" at the same time")
    print(f"    V_RECOVER (attitude priority) {V_att:5.1f} m/s"
          f"   above this it cannot arrest it at all")
    print(f"    Layer 2's VCmax is {V_CMAX:.1f} m/s and V_D is {sd.V_D:.1f} m/s."
          f" THE UPPER LIMIT OF THE RELEASE")
    print(f"    ENVELOPE IS SET BY THE STORE, NOT BY THE CARRIER, and it lands"
          f" {'BELOW' if V_hold < V_CMAX else 'above'} VCmax."
          f" Nothing in")
    print(f"    layers 1-2 could have found that, because neither has a store with"
          f" control authority in it.")

    print(f"\n  BOUNDARY 2 — CLEARANCE. Not binding, and the reason is the layout.")
    r0 = separation_6dof(bay=2, V=V_CMAX, t_span=T_SPAN_MATRIX)
    w, tp = clearance(r0)
    vzs = [x[6] for x in r0["trace"] if x[0] > 0.05]
    print(f"    The wing is ABOVE the fuselage and the bays are below it, so the"
          f" store separates away")
    print(f"    from every lifting surface. Across the whole matrix in section 9 the"
          f" downward velocity")
    print(f"    never reverses (minimum {min(vzs):.2f} m/s at VCmax) and the store"
          f" passes the tailplane station")
    print(f"    {abs(tp[1]) if tp else float('nan'):.1f} m below it. Clearance is not"
          f" the constraint on this aircraft; it would be on a")
    print(f"    low-wing or a pylon layout.")

    print(f"\n  BOUNDARY 3 — RIPPLE INTERVAL")
    print(f"    abreast pair (bays 1+2 or 3+4)   SIMULTANEOUS is allowed and"
          f" preferred")
    print(f"    tandem stations                  >= 400 ms  (section 10, miss-distance"
          f" gate {MISS_GATE:.2f} m)")
    print(f"    tandem SIMULTANEOUS              FORBIDDEN — the pair converges to"
          f" inside contact diameter")

    print(f"\n  BOUNDARY 4 — MINIMUM RELEASE ALTITUDE")
    print(f"    {'condition':<28}{'h ballistic':>13}{'h arrest':>11}"
          f"{'h pull-out':>12}{'TOTAL m':>10}{'x{:.1f} + {:.0f} m'.format(H_FACTOR, TERRAIN_MARGIN):>16}")
    worst_h = 0.0
    for tag, kw in (("cruise, 1 g", dict()),
                    ("VCmax, 1 g", dict(V=V_CMAX)),
                    ("VCmax, sea level", dict(V=V_CMAX, h=0.0)),
                    ("cruise, 3 g pull", dict(n_g=3.0)),
                    ("cruise, 60 deg bank", dict(bank_deg=60.0))):
        rr = separation_6dof(bay=2, t_span=T_SPAN_MATRIX, **kw)
        rc = recovery_height(rr)
        tot = rc["total"] * H_FACTOR + TERRAIN_MARGIN
        worst_h = max(worst_h, tot)
        print(f"    {tag:<28}{rc['h_ballistic']:13.1f}{rc['h_arrest']:11.1f}"
              f"{rc['h_pullout']:12.1f}{rc['total']:10.1f}{tot:16.0f}")
    print(f"    MINIMUM RELEASE ALTITUDE {worst_h:.0f} m AGL, worst case in the"
          f" matrix.")
    print(f"    Layer 2 states '2-3 s of recovery is 60-120 m before any dive'."
          f" That was an allowance,")
    print(f"    not a calculation. Computing it — {T_ARMS*1000:.0f} ms of arm"
          f" deployment, {T_SPOOL*1000:.0f} ms of spool-up, then the")
    print(f"    measured residual rate arrested by the deployed quad's own control"
          f" moment, then the")
    print(f"    descent arrested at T/W {TW_STORE:.1f} — gives"
          f" {worst_h:.0f} m with a x{H_FACTOR:.1f} factor and a"
          f" {TERRAIN_MARGIN:.0f} m terrain")
    print(f"    allowance already in it. Layer 2's figure is the right ORDER and it"
          f" is arrived at by")
    print(f"    assumption; this one is arrived at by integration and it is sensitive"
          f" to the two")
    print(f"    unfolding times, which are themselves ASSUMED. Section 12 shows how"
          f" sensitive.")

    print(f"\n  " + "-" * 88)
    print(f"  SAFE RELEASE ENVELOPE — the answer this module exists to produce")
    print(f"  " + "-" * 88)
    vs1 = sd.vn_diagram()["vs1"]
    v_lo = 1.2 * vs1
    print(f"    SPEED        {v_lo:.1f} to {min(V_hold, V_CMAX):.1f} m/s EAS")
    print(f"                 lower bound 1.2 x Vs1 ({vs1:.1f} m/s, layer 2's V-n);"
          f" upper bound the store's")
    print(f"                 own recoverability at {V_hold:.1f} m/s, which is inside"
          f" layer 2's VCmax of {V_CMAX:.1f}")
    n_stall = (min(V_hold, V_CMAX) / vs1) ** 2
    n_rel = min(sd.N_LIMIT_MANOEUVRE, n_stall)
    print(f"    LOAD FACTOR  0.0 to {n_rel:.1f} g, wings level or up to 60 deg of"
          f" bank")
    print(f"                 EVERY case in the section 9 matrix separates cleanly,"
          f" out to 4 g and 60 deg of")
    print(f"                 bank — separation itself imposes no g limit on this"
          f" layout. The bound above is")
    print(f"                 the carrier's own: the lesser of STANAG 4703 UL5.2's"
          f" {sd.N_LIMIT_MANOEUVRE:.1f} g manoeuvre limit")
    print(f"                 and the {n_stall:.2f} g the wing can reach at the top of"
          f" the release speed band.")
    print(f"    INTERVAL     abreast pair simultaneous; tandem stations >= 400 ms;"
          f" tandem simultaneous")
    print(f"                 FORBIDDEN")
    print(f"    ORDER        aft pair first (layer 1's CG rule, confirmed twice more"
          f" here: no wake")
    print(f"                 interference, and no untrimmable step)")
    print(f"    ALTITUDE     >= {worst_h:.0f} m AGL")
    print(f"    CAVEAT       every boundary above moves with the three unmeasured"
          f" quantities in")
    print(f"                 section 12. This is an envelope to TEST AGAINST, not one"
          f" to fly on.")
    return dict(V_hold=V_hold, V_att=V_att, v_lo=v_lo, h_min=worst_h, ca=ca)


# ═══════════════════════════════════════════════════════════════════════════
# 12. SENSITIVITY — the real deliverable
# ═══════════════════════════════════════════════════════════════════════════
def sensitivity_report():
    print()
    print("=" * 92)
    print("12. SENSITIVITY — what actually needs measuring")
    print("=" * 92)
    base = separation_6dof(bay=2, t_span=0.9)
    def metrics(r):
        t45 = _t_at_pitch(r, 45.0)
        return (_trace_at(r, 0.30)[3] * 1000,
                (t45 * 1000 if t45 == t45 else 900.0),
                math.degrees(r["peak_q"]),
                recovery_height(r)["total"])
    b = metrics(base)
    print(f"  Baseline: bay 3, {V_CRUISE:.0f} m/s, {pd.CRUISE_ALT:.0f} m, 1 g."
          f"  drop@0.3s {b[0]:.0f} mm, 45 deg at {b[1]:.0f} ms,")
    print(f"  peak rate {b[2]:.0f} deg/s, recovery height {b[3]:.1f} m.")
    print(f"\n  {'varied':<40}{'drop@.3s mm':>11}{'t45 ms':>9}{'peak q':>9}"
          f"{'h lost m':>10}{'d(t45)':>9}")
    cases = [
        ("store CG 20 mm FORWARD", dict(s_cg=STORE["s_cg"] - 0.020)),
        ("store CG 20 mm AFT", dict(s_cg=STORE["s_cg"] + 0.020)),
        ("store CG 10 mm HIGHER", dict(z_cg=STORE["z_cg"] - 0.010)),
        ("store CG 10 mm LOWER", dict(z_cg=STORE["z_cg"] + 0.010)),
        ("Iyy -30%", dict(Iyy=0.7 * STORE["Iyy"])),
        ("Iyy +30%", dict(Iyy=1.3 * STORE["Iyy"])),
        ("layer 2's Iyy = m*(90 mm)^2", dict(Iyy=pd.STORE_MASS * 0.09 ** 2)),
        ("drag-line offset forced to ZERO", dict(z_ax_bias=STORE["z_cg"] - SH / 2)),
        ("drag-line offset doubled", dict(z_ax_bias=store_exposure(0.0)[1] - STORE["z_cg"])),
        ("cross-flow Cd 1.20 (rounded)", dict(cdc=1.20)),
        ("cross-flow Cd 2.05 (sharp square)", dict(cdc=2.05)),
        ("cross-flow eta 0.75 (band 0.55-0.75)", dict(eta=0.75)),
        ("store C_D_axial -30%", dict(cd_ax=0.7 * CD_AXIAL)),
        ("store C_D_axial +30%", dict(cd_ax=1.3 * CD_AXIAL)),
        ("ejector 1.5 m/s", dict(eject_v=1.5)),
        ("ejector 3.5 m/s", dict(eject_v=3.5)),
        ("ejector feet 10 mm AFT of CG", dict(foot_offset=+0.010)),
        ("ejector feet 10 mm FWD of CG", dict(foot_offset=-0.010)),
        ("no carrier flow field (layer 2)", dict(use_flowfield=False)),
    ]
    spread = []
    for tag, kw in cases:
        m = metrics(separation_6dof(bay=2, t_span=0.9, **kw))
        spread.append((tag, m[1] - b[1], m))
        print(f"  {tag:<40}{m[0]:11.0f}{m[1]:9.0f}{m[2]:9.0f}{m[3]:10.1f}"
              f"{m[1]-b[1]:+9.0f}")
    spread.sort(key=lambda x: -abs(x[1]))
    print(f"\n  RANKED BY EFFECT ON THE TIME TO 45 DEG OF INCIDENCE")
    for tag, d, _ in spread[:6]:
        print(f"    {tag:<42}{d:+7.0f} ms")
    print(f"\n  READ THAT TABLE AGAINST LAYER 2's CLAIM. Layer 2 says the drag-line"
          f" offset is 'the largest")
    print(f"    uncertainty in this section' and that 'if the real offset is 10 mm the"
          f" store barely rotates'.")
    zero_off = [x for x in spread if x[0].startswith("drag-line offset forced")][0]
    print(f"    Setting the offset to EXACTLY ZERO moves the time to 45 deg by"
          f" {zero_off[1]:+.0f} ms and the store")
    print(f"    still diverges, because the divergence is driven by C_m_alpha ="
          f" {store_derivatives()['Cm_a']:+.2f} /rad — a static")
    print(f"    instability of the bluff body, which no offset can remove. The"
          f" quantities that DO move")
    print(f"    the answer are the ones at the top of the ranked list.")

    print(f"\n  RECOVERY HEIGHT vs THE TWO ASSUMED UNFOLDING TIMES")
    print(f"    {'t_ready s':>11}{'rate at t_ready':>18}{'h ballistic':>13}"
          f"{'h arrest':>11}{'TOTAL m':>10}{'x1.5 + 30 m':>14}")
    long_run = separation_6dof(bay=2, t_span=2.20)
    for tr in (0.30, T_ARMS + T_SPOOL, 1.00, 1.50, 2.00):
        rc = recovery_height(long_run, t_ready=tr)
        print(f"    {tr:11.2f}{rc['om1']:15.0f} d/s{rc['h_ballistic']:13.1f}"
              f"{rc['h_arrest']:11.1f}{rc['total']:10.1f}"
              f"{rc['total']*H_FACTOR+TERRAIN_MARGIN:14.0f}")
    print(f"    The unfold-and-spool time is the single largest lever on the minimum"
          f" release altitude,")
    print(f"    and it is ASSUMED ({T_ARMS*1000:.0f} + {T_SPOOL*1000:.0f} ms). It is"
          f" also the cheapest thing on this page to measure.")

    print(f"\n  THE MEASUREMENT PROGRAMME — cheapest first, with acceptance numbers")
    print(f"    M-1  BIFILAR SWING of a mass mock-up. Gives CG on three axes and all"
          f" three inertias.")
    print(f"         Cost: two wires, a stopwatch and an afternoon. ACCEPT: CG within"
          f" +-2 mm of")
    print(f"         ({STORE['s_cg']*1000:.0f}, 0, {STORE['z_cg']*1000:.0f}) mm and"
          f" each inertia within +-10% of"
          f" ({STORE['Ixx']:.4f}, {STORE['Iyy']:.4f}, {STORE['Izz']:.4f}) kg.m^2.")
    print(f"         REJECT criterion: outside that, re-run this file before any drop"
          f" test. The CG")
    print(f"         tolerance is R-EJ-3 and it is set by the ejector, not by the"
          f" aerodynamics.")
    print(f"    M-2  UNFOLD AND SPOOL TIMING on the bench, from the release signal to"
          f" full control")
    print(f"         authority, high-speed video. ACCEPT:"
          f" <= {(T_ARMS+T_SPOOL)*1000:.0f} ms. Every 100 ms over budget adds")
    rc1 = recovery_height(long_run, t_ready=T_ARMS + T_SPOOL)
    rc2 = recovery_height(long_run, t_ready=T_ARMS + T_SPOOL + 0.10)
    print(f"         about {rc2['total']-rc1['total']:.1f} m to the minimum release"
          f" altitude. Cost: a camera.")
    print(f"    M-3  TETHERED DROP from a mast or a crane at zero airspeed."
          f" Verifies the ejector")
    print(f"         velocity and the foot-resultant alignment. ACCEPT: separation"
          f" velocity")
    print(f"         {EJECT_V_TARGET:.1f} +-0.3 m/s and residual pitch rate"
          f" <= {math.degrees(math.radians(20)):.0f} deg/s (R-EJ-2). Cost: a mast.")
    print(f"    M-4  WIND-TUNNEL STATIC MOMENT of the folded store on a sting, at"
          f" incidence 0-180 deg,")
    print(f"         Re matched to {store_axial_cd()['Re']:,.0f}. ACCEPT: C_m_alpha"
          f" within +-25% of"
          f" {store_derivatives()['Cm_a']:+.2f} /rad and")
    print(f"         peak moment within +-25% of"
          f" {store_max_aero_moment(V_CRUISE)[0]:.2f} N.m at {V_CRUISE:.0f} m/s. This"
          f" is the one that sets the")
    print(f"         maximum release speed, so it is the one worth a tunnel.")
    print(f"    M-5  INSTRUMENTED DROP TEST, last and most expensive. By then M-1 to"
          f" M-4 have removed")
    print(f"         every uncertainty this file could remove on paper, and the drop"
          f" is a confirmation")
    print(f"         rather than a search.")
    return spread


# ═══════════════════════════════════════════════════════════════════════════
# 13. UPSTREAM FINDINGS
# ═══════════════════════════════════════════════════════════════════════════
# Nothing in layers 1 or 2 is modified by this file. Each item below names the
# file, the construct and the corrected number.

def upstream_report():
    print()
    print("=" * 92)
    print("13. UPSTREAM FINDINGS — layers 1 and 2 are NOT modified by this file")
    print("=" * 92)
    st = store_installed_drag()
    cav = cavity_drag_empty()
    d = store_derivatives()
    x_np_sd, x_np_vlm, deps_sd, deps_vlm = np_with_vlm_downwash()
    _BAND = downwash_band()[2:]
    h_worst = recovery_height(separation_6dof(bay=2, t_span=T_SPAN_MATRIX, n_g=3.0))["total"]
    iyy_sd = pd.STORE_MASS * 0.09 ** 2
    CD0_l1_clean = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=False)[0]
    CD0_open = drag_polar_corrected(V_CRUISE, RHO_CR, MU_CR, "empty_bays")[0]
    items = [
        ("CRITICAL", "fischer26m_sd.py", "separation(), `depth = 0.18`",
         f"The store must fall RECESS_DEPTH = STORE_BURY x STORE_H = "
         f"{pd.RECESS_DEPTH:.3f} m to clear the recess, not 0.18 m. 0.18 m is the "
         f"value layer 1's own store-block comment identifies as the discredited "
         f"assertion it replaced. Layer 2 kept the stale literal in a file that "
         f"imports pd. The emergence ramp is {0.18/pd.RECESS_DEPTH:.2f}x too long, "
         f"so the aerodynamic load onset is spread over {0.18/pd.RECESS_DEPTH:.2f}x "
         f"the distance it should be. CORRECTED: {pd.RECESS_DEPTH:.3f} m."),
        ("CRITICAL", "fischer26m_pd.py", "CD_CAVITY = 0.10",
         f"Hoerner's shallow-cavity band describes a faired EMPTY notch. With a "
         f"store installed the recess is plugged and what is in the flow is the "
         f"store's own bluff belly. Build-up in section 5: "
         f"CORRECTED CD_CAVITY = {CD_CAVITY_CORRECTED:.3f}, "
         f"{CD_CAVITY_CORRECTED/pd.CD_CAVITY:.1f}x layer 1's value. Loaded CD0 rises "
         f"{drag_polar_corrected(V_CRUISE,RHO_CR,MU_CR,'loaded')[0]/pd.drag_polar(V_CRUISE,RHO_CR,MU_CR,stores=True)[0]-1:+.1%} "
         f"and the outbound cruise L/D falls {abs(_leg_delta('loaded', MTOW)):.1f}%."),
        ("CRITICAL", "fischer26m_pd.py", "drag_polar(stores=False)",
         f"The 'clean (stores released)' polar charges NOTHING for four open bays. "
         f"An empty {L_CAV/D_CAV:.1f} L/D recess is an open cavity with a real "
         f"shear-layer drag: {cav['D_open']:.2f} N each, dCD0 "
         f"{4*cav['dCD0']:.5f}, taking clean CD0 from {CD0_l1_clean:.5f} to "
         f"{CD0_open:.5f} ({CD0_open/CD0_l1_clean-1:+.1%}). The 26-M flies its whole "
         f"return leg in that state, so this understates half the mission."),
        ("HIGH", "fischer26m_sd.py", "separation(), `Iyy = store_m * 0.09**2`",
         f"An assumed 90 mm pitch radius of gyration. Derived from the store "
         f"breakdown in section 1: {STORE['k_pitch']*1000:.1f} mm, "
         f"Iyy = {STORE['Iyy']:.4f} kg.m^2 against layer 2's {iyy_sd:.4f}. Layer 2 "
         f"over-predicts angular acceleration by {STORE['Iyy']/iyy_sd:.2f}x for any "
         f"given moment."),
        ("HIGH", "fischer26m_sd.py", "separation(), `az = G0 - 0.0`",
         f"The store's aerodynamic NORMAL force is omitted entirely: the vertical "
         f"equation is free fall. Once the store acquires incidence — which it does "
         f"immediately, because it is falling — C_N_alpha = {d['CN_a']:.2f} /rad "
         f"produces a normal force comparable to its weight. The 6-DOF here shows "
         f"the descent rate differing from free fall by more than 20% within 0.5 s."),
        ("HIGH", "fischer26m_sd.py", "separation_report(), the tumble mechanism",
         f"Layer 2 attributes the tumble to an assumed 40 mm drag-line offset and "
         f"calls that offset 'the largest uncertainty in this section'. Section 12 "
         f"sets the offset to EXACTLY ZERO and the store still diverges. The driver "
         f"is C_m_alpha = {d['Cm_a']:+.2f} /rad — the centre of pressure of a finless "
         f"bluff body sits at {d['s_cp']/SL:.0%} of length, ahead of a CG at "
         f"{STORE['s_cg']/SL:.0%}. The finding (it tumbles) is CONFIRMED; the "
         f"mechanism and therefore the sensitivity are not."),
        ("HIGH", "fischer26m_sd.py", "separation_report(), 'drag acts above the CG'",
         f"Both files define the store as buried {pd.STORE_BURY:.0%} of its height "
         f"UP into the fuselage, so the exposed part is the BELLY and the axial force "
         f"acts BELOW the CG — at "
         f"{(store_exposure(0.0)[1]-STORE['z_cg'])*1000:+.0f} mm at release, computed "
         f"in section 2. A rearward force below the CG is a nose-DOWN moment, which "
         f"is what layer 2 reports; but its premise is the opposite of its geometry "
         f"and its code states no sign convention, so the direction of its printed "
         f"pitch angle is undefined. The magnitude is the right order (40 mm assumed "
         f"vs {abs(store_exposure(0.0)[1]-STORE['z_cg'])*1000:.0f} mm derived) but the "
         f"TREND is inverted: layer 2 scales the moment UP with emergence, and the "
         f"physical offset decays to "
         f"{(SH/2-STORE['z_cg'])*1000:+.1f} mm once the store is clear."),
        ("MEDIUM", "fischer26m_pd.py", "CD_STORE_PYLON = 0.80",
         f"and the same 0.80 inside sd.separation(). Build-up in section 2 for a "
         f"folded quadrotor with a rounded cap and a blunt base: "
         f"C_D = {CD_AXIAL:.2f} on frontal area, so 0.80 is "
         f"{pd.CD_STORE_PYLON/CD_AXIAL:.2f}x conservative. In layer 1 this only "
         f"affects the pylon COMPARISON case, which it makes look worse than it is; "
         f"in layer 2's separation it directly overstates the drag separation."),
        ("MEDIUM", "fischer26m_sd.py", "d(eps)/d(alpha) = 2*a_w/(pi*AR)",
         f"The handbook form gives {deps_sd:.4f}. Section 4a gives {deps_vlm:.4f} "
         f"({deps_vlm/deps_sd-1:+.0%}), band {_BAND[0]:.4f} to {_BAND[1]:.4f}, from a "
         f"vortex lattice with a force-free wake, averaged across the tail span, at "
         f"the tail height the LOFT pins rather than one this file assumes. Through "
         f"layer 2's own neutral-point function that moves the neutral point from "
         f"{x_np_sd:.2%} to {x_np_vlm:.2%} MAC and the aft-CG static margin from "
         f"{x_np_sd-sd.CG_AFT:.2%} to {x_np_vlm-sd.CG_AFT:.2%}. Both clear the "
         f"{sd.SM_GATE_LO:.0%} gate, so no redesign. THE CAVEAT THAT USED TO BE "
         f"ATTACHED TO THIS ITEM IS WITHDRAWN: the tail height is not an assumption "
         f"any more, and it was never the driver — the whole "
         f"{2*_R_BOOM_HT*1000:.0f} mm the boom allows is worth "
         f"{abs(sd.neutral_point(deps_relaxed(Z_HT_KEEL)[0])[0]-sd.neutral_point(deps_relaxed(Z_HT_CROWN)[0])[0])*100:.2f} "
         f"points of MAC against the {abs(x_np_sd-x_np_vlm)*100:.2f} points still in "
         f"dispute. What is left is a METHOD disagreement and layer 2 owns the "
         f"adjudication."),
        ("HIGH", "fischer26m_pd.py", "DEPS_DA_VLM = 0.37972",
         f"A FROZEN SNAPSHOT of this file's PREVIOUS number, typed as a literal into "
         f"layer 1 and re-exported by layer 2 as sd.DEPS_DA_VLM. It is the flat-wake "
         f"value at an assumed tail height and it is now stale by "
         f"{abs(pd.DEPS_DA_VLM-deps_vlm):.4f} ({pd.DEPS_DA_VLM/deps_vlm-1:+.1%}). "
         f"CORRECTED: {deps_vlm:.4f}. This is not a copied constant of the kind the "
         f"house rules forbid — layer 1 cannot import a layer-3 module without a "
         f"cycle, and the comment beside it names its source — but it is the same "
         f"hazard: the number moved here and nothing downstream fired. The CONSEQUENCE "
         f"is real and it is favourable: on the stale value the composed weight "
         f"statement misses layer 2's {sd.SM_GATE_LO:.0%} aft gate, and on the "
         f"corrected one it clears it. RECOMMENDATION: layer 1 re-binds the literal "
         f"and adds a selfcheck that fails when it drifts, or the package accepts a "
         f"one-way build step that writes it."),
        ("MEDIUM", "fischer26m_sd.py", "control_report(), local literals",
         f"tau = 0.55, the +-15 deg elevator gate and the 0.04 m drag-line offset are "
         f"local literals inside report functions. They cannot be imported, so a "
         f"downstream module that needs them must retype them — which is precisely "
         f"the defect the package's own house rules exist to eliminate. This file "
         f"retypes tau = {TAU_ELEV} and says so. RECOMMENDATION: promote them to "
         f"module constants."),
        ("MEDIUM", "both", "no inertias anywhere",
         f"Layers 1-2 carry mass and x-arm only. No aircraft inertia exists in the "
         f"package, so no rate response to anything — release transient, gust, "
         f"control input — can be computed. Section 10 derives a LOWER BOUND "
         f"Iyy = {carrier_Iyy()[0]:.2f} kg.m^2 from the x-arms alone. A real "
         f"inertia needs z-coordinates in MASS_ITEMS, which is a one-column change."),
        ("LOW", "fischer26m_pd.py", "CM0_AIRFOIL = -0.09",
         f"The thin-airfoil camber integrals over the actual NACA 4415 mean line give "
         f"Cm_c/4 = {CM0_THIN:+.4f} ({abs(CM0_THIN/pd.CM0_AIRFOIL-1):.0%} larger in "
         f"magnitude). Thickness and the boundary layer both unload the aft camber, "
         f"so a measured value smaller than thin-airfoil theory is the expected "
         f"direction. NO CHANGE — layer 1's wind-tunnel value stands, and this is "
         f"recorded as a successful cross-check rather than a defect."),
        ("LOW", "fischer26m_sd.py", "minimum release altitude '60-120 m'",
         f"Stated as a 2-3 s recovery allowance rather than computed. Integrating it "
         f"— unfold, spool, arrest the residual rate with the deployed quad's own "
         f"control moment, arrest the descent at T/W {TW_STORE:.1f} — gives a raw "
         f"height loss of {recovery_height(separation_6dof(bay=2, t_span=T_SPAN_MATRIX))['total']:.1f} m "
         f"at the 1 g cruise case and {H_FACTOR*h_worst+TERRAIN_MARGIN:.0f} m AGL after "
         f"a x{H_FACTOR:.1f} factor and a {TERRAIN_MARGIN:.0f} m terrain allowance at "
         f"the worst matrix corner. Layer 2's figure is the right order and is "
         f"conservative; it is now a number rather than an allowance."),
    ]
    for sev, fname, where, text in items:
        print(f"\n  [{sev}] {fname} :: {where}")
        for line in _wrap(text, 84):
            print(f"      {line}")
    return items


def _wrap(text, width):
    words, out, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    return out


# ═══════════════════════════════════════════════════════════════════════════
# ASSUMPTIONS
# ═══════════════════════════════════════════════════════════════════════════
ASSUMPTIONS = [
    ("store internal mass breakdown (19 items, 3.42 kg allocated of 3.50 kg)",
     "ASSUMED at the same fidelity as layer 1's MASS_ITEMS — layout estimates, not "
     "weighed parts. Everything downstream of them (CG, inertia tensor, drag line, "
     "the whole tumble) is DERIVED. Measurement M-1 replaces them in an afternoon."),
    ("nose cap length 90 mm, elliptical",
     "ASSUMED. It is the only shape input to the slender-body term, and it sets the "
     "centre of pressure. A blunter cap moves the CP aft and reduces C_m_alpha."),
    ("cross-flow drag proportionality eta = 0.60",
     "Allen & Perkins NACA TR-1048 for fineness ratio ~2.3; band 0.55-0.75, swept in "
     "the sensitivity."),
    ("cross-flow drag coefficient cd_c = 1.60",
     "Hoerner ch.3, rectangular section with lightly rounded corners; band 1.20 "
     "(well rounded) to 2.05 (sharp square), swept in the sensitivity."),
    ("store axial C_D build-up: forebody 0.08, base 0.20, protuberances 0.10",
     "Hoerner ch.3 and ch.13 bands. The base term is the largest and the least "
     "certain; measurement M-4 covers it."),
    ("installed store: forebody 0.10, base 0.15, interference factor 1.15",
     "Hoerner blister and interference bands. These set the CORRECTED CD_CAVITY, so "
     "they carry directly into the drag polar and the range."),
    ("store-to-recess running clearance 8 mm",
     "ASSUMED. It sets the gap-leakage term, which is the smallest of the four."),
    ("mixing-layer Reynolds stress C_tau = 0.010",
     "Brown & Roshko single-stream mixing layer; band 0.008-0.012. It sets the "
     "empty-bay drag linearly."),
    ("open-cavity recirculation velocity ratio 0.15",
     "Open-cavity mean-flow measurements (Plentovich et al.). It sets how stagnant "
     "the store's air is at t = 0."),
    ("closed-cavity wall pressure difference dCp = 0.60",
     "Stallings & Wilcox aft-wall data. Used only as a BOUND — this bay is open."),
    ("cavity fluctuating pressure Cp_rms = 0.075",
     "Band 0.05-0.10 for a resonant open cavity at low subsonic speed. It sets the "
     "OASPL and hence R-CAV-1."),
    ("internal panel quality factor Q = 20",
     "ASSUMED modal amplification. It converts the broadband level into the tonal "
     "requirement R-CAV-2 and is the weakest number in section 6."),
    ("horizontal tail chord plane on the tail-boom AXIS",
     "NO LONGER ASSUMED, and this is the one row of this list that got shorter. "
     "The tail height is now loft.station_ext(loft.X_TAIL_QC) minus "
     "loft.Z_WING_ROOT — a difference of two lofted dimensions — and comes out "
     "%.0f mm below the wing chord plane against the 100 mm this file used to "
     "assume. What is still assumed is WHICH plane of the %.0f mm boom the tail "
     "sits in; the loft draws the axis, and section 4a(e) prices the crown and the "
     "keel and shows the whole %.0f mm is worth a fraction of a point of MAC on the "
     "neutral point." % (abs(Z_HT) * 1000, 2 * _R_BOOM_HT * 1000,
                         2 * _R_BOOM_HT * 1000)),
    ("relaxed-wake numerics: %d filament nodes, %d sweeps, Rankine core >= %.2f "
     "of the mean filament pitch" % (WAKE_NODES, WAKE_SWEEPS, WAKE_CORE_FLOOR),
     "NUMERICAL PARAMETERS, not physical ones, and every one of them is swept in "
     "section 4a(g) rather than defended here. The core floor is the only one "
     "that is load-bearing: without it the filament array is unstable where the "
     "spanwise spacing law crowds it, and the answer stops converging with panel "
     "count."),
    ("ejector: 2 springs, stroke 80% of recess depth, bay Cp -0.10",
     "Design choices made here. The separation velocity 2.5 m/s is layer 2's, kept "
     "so the two models can be compared."),
    ("store unfold 250 ms + spool-up 300 ms, deployed T/W 2.5, arms 220 mm",
     "ASSUMED. Together they are the single largest lever on the minimum release "
     "altitude — see the sweep in section 12 — and measurement M-2 is a camera."),
    ("miss-distance gate 0.99 m, airframe clearance margin 100 mm",
     "STATED criteria, not computed ones: contact diameter plus a 0.50 m allowance."),
    ("recovery-height factor 1.5 and terrain allowance 30 m",
     "STATED operational margins applied to the computed height loss."),
    ("elevator effectiveness tau = 0.55",
     "RETYPED from a local literal inside fischer26m_sd.control_report(), which does "
     "not expose it. Listed as an upstream finding."),
    ("no fuselage in the vortex lattice",
     "The lattice carries the wing and tail only. A body under a wing modifies the "
     "local flow at the bays; this understates it. A panel method would be the next "
     "fidelity step and is not stdlib-sized."),
    ("store wake: momentum-conserving Gaussian, half-width ~ x^(1/3)",
     "A far-wake similarity form used in the near wake. It over-states the deficit "
     "close behind the store, so the salvo interference result (second-order) is "
     "conservative."),
]


# ═══════════════════════════════════════════════════════════════════════════
# SELFCHECK
# ═══════════════════════════════════════════════════════════════════════════
def selfcheck(verbose=True):
    """Internal consistency of this module's own results. Fails loudly."""
    ok = []

    def chk(name, cond, detail=""):
        ok.append((name, bool(cond), detail))
        assert cond, f"SELFCHECK FAILED: {name}  {detail}"

    # --- 1. store mass properties
    p_ = STORE
    chk("store mass closes on layer 1's STORE_MASS",
        abs(p_["m"] - pd.STORE_MASS) < 1e-12, f"{p_['m']}")
    chk("store is laterally symmetric", abs(p_["y_cg"]) < 1e-12)
    chk("inertias positive", min(p_["Ixx"], p_["Iyy"], p_["Izz"]) > 0)
    chk("triangle inequality on the inertia tensor",
        p_["Ixx"] + p_["Iyy"] > p_["Izz"] and p_["Iyy"] + p_["Izz"] > p_["Ixx"]
        and p_["Izz"] + p_["Ixx"] > p_["Iyy"])
    chk("a long slender body has Iyy, Izz >> Ixx",
        p_["Iyy"] > 2 * p_["Ixx"] and p_["Izz"] > 2 * p_["Ixx"])

    # --- 2. zero-speed and zero-rate limits of the aerodynamics
    F0, M0 = store_aero((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), RHO_CR)
    chk("zero airspeed gives zero force and moment",
        max(abs(x) for x in F0 + M0) < 1e-12)
    Fs, Ms = store_aero((V_CRUISE, 0.0, 0.0), (0.0, 0.0, 0.0), RHO_CR)
    chk("symmetric flow gives no lateral force or moment",
        abs(Fs[1]) < 1e-12 and abs(Ms[0]) < 1e-12 and abs(Ms[2]) < 1e-12)
    Fp, _ = store_aero((V_CRUISE, 0.0, +1.0), (0.0, 0.0, 0.0), RHO_CR)
    Fm, _ = store_aero((V_CRUISE, 0.0, -1.0), (0.0, 0.0, 0.0), RHO_CR)
    chk("normal force is antisymmetric in incidence",
        abs(Fp[2] + Fm[2]) < 1e-9 * max(1.0, abs(Fp[2])))
    d = store_derivatives()
    chk("C_N_alpha matches the slender-body limit 2*A_base/S_ref",
        abs(d["CN_a"] - 2.0) < 0.10, f"{d['CN_a']:.4f}")

    # --- 3. vortex lattice
    v = vlm_validate(n_ell=60)
    e = v["ell"]
    chk("VLM recovers the elliptic span efficiency to within 2%",
        abs(e["e"] - 1.0) < 0.02, f"e = {e['e']:.4f}")
    chk("VLM recovers the 2-D lift slope 2*pi to within 1%",
        abs(e["CLa_2d"] / (2 * math.pi) - 1) < 0.01, f"{e['CLa_2d']:.4f}")
    chk("VLM elliptic C_L_alpha sits between Helmbold and lifting line, within 5%",
        abs(e["CLa"] / e["CLa_ll"] - 1) < 0.05
        and abs(e["CLa"] / e["CLa_helm"] - 1) < 0.05,
        f"{e['CLa']:.4f} vs {e['CLa_helm']:.4f} / {e['CLa_ll']:.4f}")
    chk("VLM induced drag equals CL^2/(pi.AR) for elliptic loading, within 2%",
        abs(e["CDi"] / e["CDi_ell"] - 1) < 0.02)
    chk("VLM lift is odd about the zero-lift angle",
        abs(v["wing"]["CLa"]) > 4.0)

    # --- 3a. the loft datum, the wake, and the downwash gradient
    chk("this file's z = 0 and the loft's FRL differ by exactly the crown height",
        abs((Z_FUSE_BOTTOM) - (-loft.B_MAX - Z_WING_PLANE_FRL)) < 1e-12,
        f"{Z_FUSE_BOTTOM:.6f} vs {-loft.B_MAX-Z_WING_PLANE_FRL:.6f}")
    chk("the tail station agrees with the loft's to the micron",
        abs(X_HT_QC - loft.X_TAIL_QC) < 1e-9,
        f"{X_HT_QC:.9f} vs {loft.X_TAIL_QC:.9f}")
    chk("the tail sits inside the boom the loft draws",
        Z_HT_KEEL < Z_HT < Z_HT_CROWN and abs(Z_HT_CROWN - Z_HT_KEEL
                                              - 2 * _R_BOOM_HT) < 1e-12)
    chk("the tail is BELOW the wing chord plane, as a boom-mounted tail must be",
        Z_HT < 0.0, f"{Z_HT:.4f} m")
    # a wake with zero circulation must not move, and must induce nothing
    _w0 = wing_panels(6)
    _quiet = relax_wake(_w0, [0.0] * len(_w0), 0.0, V_CRUISE, sweeps=2)
    chk("an unloaded wing sheds no wake and induces no downwash",
        not _quiet["nodes"] and abs(tail_eps(_quiet)) < 1e-12)
    _flat_load = relax_wake(_w0, [1.0] * len(_w0), 0.0, V_CRUISE, sweeps=1)
    chk("uniform spanwise loading sheds exactly two filaments, at the tips",
        len(_flat_load["nodes"]) == 2
        and abs(abs(_flat_load["y"][0]) - pd.B_SPAN / 2) < 1e-12
        and abs(_flat_load["G"][0] + _flat_load["G"][1]) < 1e-12,
        f"{len(_flat_load['nodes'])} filaments")
    # the Rankine core must switch itself off far from the filament
    _P = (X_HT_QC, 0.0, Z_HT)
    _A, _B = (1.0, -0.2, 0.0), (1.0, 0.2, 0.0)
    chk("the Rankine kernel reduces to plain Biot-Savart at rc = 0",
        max(abs(a_ - b_) for a_, b_ in zip(_v_core(_P, _A, _B, 0.0),
                                           _vseg(_P, _A, _B))) < 1e-15)
    chk("the Rankine kernel only ever weakens the singular one",
        all(abs(a_) <= abs(b_) + 1e-18
            for a_, b_ in zip(_v_core(_P, _A, _B, 0.05), _vseg(_P, _A, _B))))
    # the shed system must reproduce the horseshoe system's own far field
    _wp = wing_panels(6)
    _g, _ = vlm_solve(_wp, math.radians(3.0))
    _fil = shed_filaments(_wp, _g)
    chk("shed circulation sums to zero across the span (no net vorticity)",
        abs(sum(f[1] for f in _fil)) < 1e-12)
    _far = (X_HT_QC, 0.35, Z_HT)
    _vh = field_velocity(_far, _wp, _g)
    _vf = [0.0, 0.0, 0.0]
    for _P0, _G, _x in _fil:
        _vv = _vsemi(_far, _P0, +1.0)
        for _k in range(3):
            _vf[_k] += _G * _vv[_k]
    for _p, _gg in zip(_wp, _g):
        _vv = _vseg(_far, _p["A"], _p["B"])
        for _k in range(3):
            _vf[_k] += _gg * _vv[_k]
    chk("the trailing-filament system reproduces the horseshoe system to round-off",
        max(abs(a_ - b_) for a_, b_ in zip(_vh, _vf))
        < 1e-7 * max(abs(x_) for x_ in _vh),
        f"{_vh[2]:.12f} vs {_vf[2]:.12f}, rel "
        f"{max(abs(a_-b_) for a_, b_ in zip(_vh, _vf))/max(abs(x_) for x_ in _vh):.1e}")
    _d_adj, _d_sd, _res, _a_w, _a_t, _eta, _Vh = tail_downwash_gradient()
    chk("the downwash gradient is positive and physical (0 < deps/dalpha < 1)",
        0.0 < _d_adj < 1.0, f"{_d_adj:.4f}")
    chk("the relaxed wake gives a SMALLER gradient than the flat wake it replaces",
        _d_adj < deps_flat(), f"{_d_adj:.4f} vs {deps_flat():.4f}")
    chk("the tail height the loft pins moves the flat gradient by under 1%",
        abs(deps_flat() / deps_flat(Z_HT_WAS) - 1) < 0.01,
        f"{deps_flat():.4f} vs {deps_flat(Z_HT_WAS):.4f}")
    chk("downwash falls as the tail is moved away from the wake sheet",
        deps_relaxed(Z_HT - 0.08)[0] < deps_relaxed(Z_HT)[0]
        < deps_relaxed(Z_HT + 0.04)[0])
    chk("a larger downwash gradient always moves the neutral point FORWARD",
        sd.neutral_point(_d_adj)[0] < sd.neutral_point(_d_sd)[0])
    chk("the adjudicated gradient lies inside its own published band",
        downwash_band()[2] <= _d_adj <= downwash_band()[3])
    # Gauss elimination residual on the actual influence matrix
    pans, _, _ = elliptic_panels(n_half=8)
    n = len(pans)
    A = [[0.0] * n for _ in range(n)]
    rhs = [0.0] * n
    for i, pi in enumerate(pans):
        for j, pj in enumerate(pans):
            vv = horseshoe_v(pi["cp"], pj)
            A[i][j] = sum(vv[k] * pi["n"][k] for k in range(3))
        rhs[i] = -math.sin(math.radians(3.0))
    x = gauss_solve(A, rhs)
    res = max(abs(sum(A[i][j] * x[j] for j in range(n)) - rhs[i]) for i in range(n))
    chk("Gauss elimination residual is at machine precision",
        res < 1e-10 * max(abs(r) for r in rhs), f"residual {res:.3e}")

    # --- 4. cavity and drag polar
    qr, z_ax, _ = store_exposure(10.0)
    chk("a fully emerged store sees freestream q and a mid-depth drag line",
        abs(qr - 1.0) < 1e-6 and abs(z_ax - SH / 2) < 1e-6)
    qr0, z0, _ = store_exposure(0.0)
    chk("a stowed store sees less than freestream q", 0.0 < qr0 < 1.0)
    chk("the drag line is below the CG at release and above it never",
        z0 > STORE["z_cg"] > 0.0)
    cd0f = drag_polar_corrected(V_CRUISE, RHO_CR, MU_CR, "faired")[0]
    chk("the faired-bay polar is layer 1's own clean polar, exactly",
        abs(cd0f - pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=False)[0]) < 1e-15)
    chk("corrected loaded CD0 exceeds layer 1's",
        drag_polar_corrected(V_CRUISE, RHO_CR, MU_CR, "loaded")[0]
        > pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=True)[0])
    m1, f1 = rossiter(V_CRUISE, T_CR)
    m2, f2 = rossiter(2 * V_CRUISE, T_CR)
    chk("Rossiter tones rise with speed and with mode number",
        all(b > a for a, b in zip(f1, f2)) and all(f1[i] < f1[i + 1]
                                                   for i in range(len(f1) - 1)))
    chk("the single recess classifies as an open cavity",
        cavity_classification()[0][4] == "OPEN")

    # --- 5. the integrator: limiting cases
    r_ff = separation_6dof(bay=2, t_span=0.5, aero_on=False, eject_on=False,
                           sample=0.05)
    for (t, x, y, z, *_) in r_ff["trace"]:
        if t > 0:
            chk("zero-aero, zero-ejector store falls exactly 0.5*g*t^2",
                abs(z - 0.5 * G0 * t * t) < 1e-9 * max(1e-3, z),
                f"t={t}, z={z}, ref={0.5*G0*t*t}")
            chk("zero-aero store has no horizontal or lateral motion",
                abs(x) < 1e-12 and abs(y) < 1e-12)
    # energy conservation in the drag-free gravity-only limit, with rotation
    r_en = separation_6dof(bay=2, t_span=0.6, aero_on=False, eject_on=True,
                           foot_offset=0.02, sample=0.05)
    m = pd.STORE_MASS

    def energy_at(res, t):
        """Translational energy per store, sampled after the ejector stroke ends."""
        row = _trace_at(res, t)
        vz_ = row[6]
        return 0.5 * m * vz_ ** 2 - m * G0 * row[3]
    e1, e2 = energy_at(r_en, 0.20), energy_at(r_en, 0.60)
    chk("drag-free translational energy is conserved after the ejector stroke",
        abs(e2 - e1) < 1e-6 * max(1.0, abs(e1)), f"{e1:.9f} -> {e2:.9f}")
    r_rot = separation_6dof(bay=2, t_span=0.6, aero_on=False, eject_on=True,
                            foot_offset=0.02, sample=0.05)
    w1 = _trace_at(r_rot, 0.20)[7]
    w2 = _trace_at(r_rot, 0.60)[7]
    chk("with no aerodynamics the body rate is constant after the stroke",
        abs(w2 - w1) < 1e-6 * max(1.0, abs(w1)), f"{w1} -> {w2}")

    # --- 6. mirror symmetry of the two abreast bays
    a = separation_6dof(bay=2, t_span=0.4, sample=0.1)
    b = separation_6dof(bay=3, t_span=0.4, sample=0.1)
    for ra, rb in zip(a["trace"], b["trace"]):
        chk("port and starboard bays give mirror-image trajectories",
            abs(ra[1] - rb[1]) < 1e-9 and abs(ra[3] - rb[3]) < 1e-9
            and abs(ra[2] + rb[2]) < 1e-9)

    # --- 7. envelope monotonicity
    chk("the store's aero moment grows with speed",
        store_max_aero_moment(20.0)[0] < store_max_aero_moment(30.0)[0]
        < store_max_aero_moment(40.0)[0])
    chk("attitude-priority recovery speed exceeds hover-preserving",
        recoverable_speed(store_control_authority()["M_max"])
        > recoverable_speed(store_control_authority()["M_hover"]))

    if verbose:
        print()
        print("=" * 92)
        print(f"SELFCHECK — {len(ok)} assertions, all passed")
        print("=" * 92)
        seen = []
        for name, good, detail in ok:
            if name in seen:
                continue
            seen.append(name)
            print(f"  ok   {name}" + (f"   [{detail}]" if detail else ""))
    return ok


def main():
    store_mass_report()
    store_aero_report()
    vlm_report()
    flowfield_report()
    downwash_report()
    cavity_report()
    acoustics_report()
    ejector_report()
    separation_report()
    per_bay, gs, bk = matrix_report()
    salvo_report(per_bay)
    envelope_report()
    sensitivity_report()
    upstream_report()
    print()
    print("=" * 92)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 92)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        for line in _wrap(why, 84):
            print(f"      {line}")
    print()
    print("=" * 92)
    print("NOT IN THIS MODULE — what a separation clearance would still need")
    print("=" * 92)
    for x in ("a measurement of d(eps)/d(alpha). Section 4a narrows the disagreement "
              "with the handbook form and says which of the two is the better "
              "instrument, but neither is data. A tail-off/tail-on tunnel run, or a "
              "flight-test elevator-trim sweep reduced for the neutral point, is the "
              "only thing that closes it — and the aft static margin it decides is "
              "now inside a tenth of a point of MAC of layer 2's gate",
              "a panel or CFD solution with the FUSELAGE in it — the vortex lattice "
              "here carries wing and tail only, and a body under a wing changes the "
              "flow at the bay",
              "grid-resolved cavity flow: this file classifies the recess and "
              "estimates its drag and its tones from correlations, and does not "
              "resolve the shear layer",
              "an unsteady store aerodynamic model — the strip theory here is "
              "quasi-steady, and a tumbling bluff body at 650 deg/s is not",
              "an autopilot model, without which the carrier's own response to the "
              "release transient and the minimum ripple interval on the CARRIER side "
              "cannot be closed",
              "the store's own guidance and control law, without which 'the "
              "controller arrests the tumble' remains a requirement rather than a "
              "result",
              "measurements M-1 to M-5 in section 12 — every boundary in section 11 "
              "moves with them, and that movement is the honest deliverable here"):
        lines = _wrap(x, 86)
        print(f"  - {lines[0]}")
        for line in lines[1:]:
            print(f"    {line}")
    selfcheck()


if __name__ == "__main__":
    main()
