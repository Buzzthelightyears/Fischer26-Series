#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — INERTIA, FLIGHT DYNAMICS, SLEW DISTURBANCE AND ACTUATION, LAYER 3 (`dyn`)
=========================================================================================

Layer 3 of the Fischer 26E-LE package, module `dyn`. The physics is the Fischer 26E's
(`fischer26e_dyn.py`, revision 3, frozen 2026-09-29), imported and CALLED at the
26E-LE's weight statement, CG envelope, station, cruise speed and payload fit as layers
1-2 (`fischer26ele_pd.py`, `fischer26ele_sd.py`) closed them. Nothing the parent or
layers 1-2 publish is retyped here.

WHAT THIS IS
------------
The derivative's rigid-body flight-dynamics layer (PDR level). It carries:
  * the inertia tensor of the EW fit — I_xx, I_yy, I_zz, I_xz about the CG for every
    fit in layer 1's what-is-fitted envelope — rolled up from `pd.MASS_ITEMS` with the
    parent's own element rules (wing strips, boom rods, tail plates, pod shell, pack
    block, harness rod) plus the rows the swap adds (forward pack module, SDR core,
    closure panel, cluster harness) and the mast-gimbal pods' own slew inertia
    (`sd.I_SLEW`, imported); beside the 26E's tensor, read live;
  * the stability derivatives and the modes at the 26E-LE's points — design cruise at
    1,000 m AGL, 1.2 Vs at the station, 1.2 Vs at sea level (rail exit) — on every fit,
    with the new inertia, graded against MIL-F-8785C Class I as the parent grades the
    26E; what the forward CG does to the short period, CAP and the elevator per g;
  * the pusher effects at the EW fit: thrust-line pitch coupling, gyroscopics at the
    cruise rpm, the A-39 power-on trim step at rail exit at the EW-fit mass;
  * the mast gimbals AS DISTURBANCES to the airframe: layer 2's slew reaction torque
    (`sd.T_SLEW`, `sd.T_SLEW_PAIR`) and gyroscopic couple (`sd.M_GYRO_SLEW`) driven
    through the lateral and longitudinal plants in the time domain — the attitude
    excursion in degrees and the rudder/aileron/elevator that hold it — exported as
    `SLEW_DISTURBANCE` for `fcs`;
  * Dryden turbulence at the station: the RMS pitch, roll and yaw rates `fcs` must
    reject, with MIL-F-8785C's altitude form stated;
  * actuation: the hinge moments at the 26E-LE's own V_D (`sd.V_D`), the 26E's chosen
    servos CHECKED against them (not re-chosen), their margin, and the actuation power
    for `sys`;
  * the DELTA AGAINST THE 26E and the requirements R-DYN-LE-n.

WHAT THIS IS NOT
----------------
Not a 6-DOF, not a flight-test-validated model, not a lattice solution — every band the
parent states on its derivatives applies here unchanged. Not the payload's function
(D7, 26ELE-SPEC §3): nothing here computes what the gimbals point at, how well, or
when; the gimbal enters only as a mass, an inertia and a reaction torque. Not the
autopilot: `fcs` closes the loops on the plants exported here. Where only a test
answers — the swing test, the slew reaction on the airframe, the servo at -40 C — it is
a REQUIREMENT R-DYN-LE-n with an acceptance number.

METHOD AND SOURCES
------------------
Every function is the parent's: `dyn26e._wing_strips`, `_rod_own`, `_plate_own`,
`_block_own` (inertia elements), `dyn26e.long_derivs`, `lat_derivs`, `long_matrix`,
`lat_matrix`, `eigenvalues`, `classify_long`, `classify_lat`, the closed-form
approximations and the MIL-F-8785C level functions, `slipstream_at_tail`,
`turbulence_rates`, `hinge_moment`, `pick_servo`, `dryden_w/_p`, `_integrate`. Where
the parent's function binds the 26E's own statement, polar or flight point internally
and has no parameter for it, the smallest wrapper is rebuilt here from its lower-level
helpers and recorded in the PARENT-API FINDING section. Sources are the parent's (Nelson,
Etkin & Reid, DATCOM/Roskam, Glauert, MIL-F-8785C) and layer 2's slew build-up (F.7A's
mast masses). Anything assumed is marked ASSUMED in the output and listed at the end.

THE FINDINGS THIS FILE MAKES
----------------------------
* The swap moves mass from the nose turret to the nose tray and the wing-root well: the
  pitch and yaw inertias move by a few percent and the roll inertia by less; the modes
  move with them and with the lower, denser station — the short period and dutch roll
  get slightly faster in rad/s and the MIL levels are the 26E's, read live below.
* The gimbal slew is a yaw disturbance of a fraction of a newton-metre: the airframe's
  heading excursion is milliradians and the rudder to hold it is hundredths of a degree
  — an `fcs` nuisance, not a handling case. The numbers are exported, not asserted.
* The 26E's servos cover the 26E-LE's hinge moments with MORE margin (V_D is lower):
  no servo changes, the mass row is unchanged, the actuation power is a few watts.
"""
import math
import cmath

import fischer26e_pd as pd26e     # layer 0: the frozen LE frame
import fischer26e_sd as sd26e     # layer 0: its structures and dynamics
import fischer26e_dyn as dyn26e   # layer 0: the parent of THIS module
import fischer26ele_pd as pd      # layer 1: the EW fit, closed
import fischer26ele_sd as sd      # layer 2: the EW fit's loads, trim, slew build-up

# ──────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
MTOW = pd.MTOW                       # asserted == pd.MTOW in selfcheck()
MTOW_26E = pd26e.MTOW
S_REF, B_SPAN, MAC = pd26e.S_REF, pd26e.B_SPAN, pd26e.MAC
DEG = dyn26e.DEG
RPM_RAD = dyn26e.RPM_RAD
RHO_ST, MU_ST = pd.RHO_ST, pd.MU_ST  # the station, 1,500 m MSL (1,000 m AGL)
MU_SL = pd26e.isa(0.0)[2]
V_CRUISE_TAS = pd.V_CRUISE_DESIGN    # m/s TAS at the station — derived by layer 1
V_CRUISE_EAS = sd.V_CRUISE
V_D, V_CMAX, V_S1 = sd.V_D, sd.V_CMAX, sd.V_S1
V_12VS_SL = pd26e.CAT_EXIT_V_FACTOR * V_S1            # 1.2 Vs, sea level: rail exit
V_12VS_ST = pd26e.CAT_EXIT_V_FACTOR * pd.stall_speed(MTOW, RHO_ST)   # 1.2 Vs at the station
V_12VS_CR = V_12VS_ST                 # the parent's name for the same point (fcs reads it)
ETA_TAIL = pd26e.ETA_TAIL
X_NP = pd.X_NP
CG_FWD, CG_AFT, CG_CASES = pd.CG_FWD, pd.CG_AFT, pd.CG_CASES
FIT_KW = list(pd.FITS)               # layer 1's five fits, in pd.CG_CASES order
# the parent's helpers re-exported under the names fischer26e_fcs reads from `dyn`
long_matrix, lat_matrix, eigenvalues = dyn26e.long_matrix, dyn26e.lat_matrix, dyn26e.eigenvalues
classify_long, classify_lat = dyn26e.classify_long, dyn26e.classify_lat
MIL_DR, MIL_SP_ZETA, MIL_CAP = dyn26e.MIL_DR, dyn26e.MIL_SP_ZETA, dyn26e.MIL_CAP
MIL_ROLL_TAU, MIL_SPIRAL_T2 = dyn26e.MIL_ROLL_TAU, dyn26e.MIL_SPIRAL_T2
N_OMEGA, SIGMA_TURB_MODERATE = dyn26e.N_OMEGA, dyn26e.SIGMA_TURB_MODERATE
dryden_w, dryden_p, dryden_u = dyn26e.dryden_w, dyn26e.dryden_p, dyn26e.dryden_u

# ═══════════════════════════════════════════════════ 1. INERTIA OF THE EW FIT
# PARENT-API FINDING 1: dyn26e.inertia_elements(**fit) calls pd26e.mass_items(**fit)
# internally — it has no rows argument, so it can only expand the 26E's statement. The
# dispatch below is rebuilt on an explicit row list with the parent's own element
# helpers; the 26E's rows through it reproduce dyn26e.INERTIA_FULL (asserted).
L_HARNESS_DELTA = pd26e.X_MAST_GIMBAL - pd.X_SDR_CORE   # m, the cluster harness run (core -> pylon)
R_PANEL = pd26e.GIMBAL_D / 2                             # m, the closure panel is a disc over the well
NOSE_MODULE_BLOCK = (pd26e.GIMBAL_D, pd26e.GIMBAL_D, pd26e.CELL_L)   # m, (x, y, z) — ASSUMED:
#   one layer of 21700 cells inside the well's aperture, cells upright (loft packs it)


def inertia_elements_rows(rows):
    """Expand a weight statement (name, kg, x, z, basis) into inertia elements
    (name, m, x, y, z, Ixx_own, Iyy_own, Izz_own, kind) with the parent's rules
    for the 26E's rows and this file's rules (ASSUMED, listed) for the rows the
    swap adds. Sums to exactly the rows' mass."""
    els = []
    for name, m, x, z, _basis in rows:
        if name.startswith("wing structure"):
            for dm, xs, ys, zs, c in dyn26e._wing_strips(m):
                t = pd26e.TC_WING * c
                els.append(("wing strip", dm, xs, ys, zs, dm * t * t / 12,
                            dm * (c * c + t * t) / 12, dm * c * c / 12, "distributed"))
        elif name.startswith("tail booms"):
            m_booms = 2 * dyn26e.BOOM_MASS_EACH
            m_surf = max(0.0, m - m_booms)
            for sgn in (-1, 1):
                els.append(("boom", dyn26e.BOOM_MASS_EACH, 0.5 * (dyn26e.X_BOOM_FWD + dyn26e.X_BOOM_AFT),
                            sgn * pd26e.BOOM_SPACING / 2, dyn26e.Z_BOOM, 0.0,
                            dyn26e._rod_own(dyn26e.BOOM_MASS_EACH, dyn26e.BOOM_L),
                            dyn26e._rod_own(dyn26e.BOOM_MASS_EACH, dyn26e.BOOM_L), "distributed"))
            a_tot = pd26e.S_HT + 2 * pd26e.S_VT
            m_ht, m_vt = m_surf * pd26e.S_HT / a_tot, m_surf * pd26e.S_VT / a_tot
            ixx, iyy, izz = dyn26e._plate_own(m_ht, pd26e.C_HT, pd26e.B_HT)
            els.append(("h-tail plate", m_ht, pd26e.X_TAIL_QC + 0.25 * pd26e.C_HT, 0.0, pd26e.Z_TAIL,
                        ixx, iyy, izz, "distributed"))
            for sgn in (-1, 1):
                els.append(("fin plate", m_vt, pd26e.X_TAIL_QC + 0.25 * pd26e.C_VT,
                            sgn * pd26e.BOOM_SPACING / 2, pd26e.Z_TAIL, m_vt * pd26e.B_VT ** 2 / 12,
                            m_vt * (pd26e.C_VT ** 2 + pd26e.B_VT ** 2) / 12, m_vt * pd26e.C_VT ** 2 / 12,
                            "distributed"))
        elif name.startswith("fuselage pod"):
            R = pd26e.D_POD_EQ / 2
            els.append((name, m, x, 0.0, z, m * R * R, m * (R * R / 2 + pd26e.L_POD ** 2 / 12),
                        m * (R * R / 2 + pd26e.L_POD ** 2 / 12), "distributed"))
        elif name.startswith("battery pack"):
            ixx, iyy, izz = dyn26e._block_own(m, *dyn26e.PACK_BLOCK)
            els.append((name, m, x, 0.0, z, ixx, iyy, izz, "distributed"))
        elif name.startswith("harness"):
            els.append((name, m, x, 0.0, z, 0.0, dyn26e._rod_own(m, pd26e.L_POD),
                        dyn26e._rod_own(m, pd26e.L_POD), "distributed"))
        elif name.startswith("gimbal"):
            r = pd26e.GIMBAL_D / 2
            i_s = 0.4 * m * r * r
            els.append((name, m, x, 0.0, z, i_s, i_s, i_s, "distributed"))
        elif name.startswith("Starlink"):
            ixx, iyy, izz = dyn26e._plate_own(m, pd26e.STARLINK_L, pd26e.STARLINK_W)
            els.append((name, m, x, 0.0, z, ixx, iyy, izz, "distributed"))
        elif name.startswith("mast gimbals"):
            for sgn in (-1, 1):
                els.append((name, m / 2, x, sgn * pd26e.Y_MAST_GIMBAL, z, 0.0, 0.0, 0.0, "point"))
        elif name.startswith("servos"):
            each = m / dyn26e.N_SERVOS_L1
            for sgn in (-1, 1):
                els.append(("aileron servo", each, pd26e.X_SERVO_WING, sgn * dyn26e.AIL_SERVO_Y,
                            pd26e.Z_WING, 0.0, 0.0, 0.0, "point"))
                els.append(("rudder servo", each, pd26e.X_HINGE_RUDD - 0.10, sgn * dyn26e.RUD_SERVO_Y,
                            dyn26e.Z_BOOM, 0.0, 0.0, 0.0, "point"))
            els.append(("elevator servo", each, pd26e.X_HINGE_ELEV - 0.10, 0.0, pd26e.Z_TAIL,
                        0.0, 0.0, 0.0, "point"))
        # ── the rows the EW swap adds (this file's rules, ASSUMED, listed at the end)
        elif name.startswith("forward pack module"):
            ixx, iyy, izz = dyn26e._block_own(m, *NOSE_MODULE_BLOCK)
            els.append((name, m, x, 0.0, z, ixx, iyy, izz, "distributed"))
        elif name.startswith("turret-well closure"):
            els.append((name, m, x, 0.0, z, m * R_PANEL ** 2 / 4, m * R_PANEL ** 2 / 4,
                        m * R_PANEL ** 2 / 2, "distributed"))             # a horizontal disc
        elif name.startswith("cluster coax"):
            els.append((name, m, x, 0.0, z, 0.0, dyn26e._rod_own(m, L_HARNESS_DELTA),
                        dyn26e._rod_own(m, L_HARNESS_DELTA), "distributed"))   # a rod along x
        else:
            els.append((name, m, x, 0.0, z, 0.0, 0.0, 0.0, "point"))
    return els


def inertia_tensor_rows(rows, pod_slew_inertia=0.0):
    """I_xx, I_yy, I_zz, I_xz (kg m^2) about the rows' CG in body axes, the
    parent's construction (x-aft/z-up datum: I_xz keeps the sign of
    sum m dx dz). `pod_slew_inertia` adds each mast pod's own inertia about its
    vertical slew axis (layer 2's I_SLEW) to I_zz."""
    els = inertia_elements_rows(rows)
    m = sum(e[1] for e in els)
    xc = sum(e[1] * e[2] for e in els) / m
    yc = sum(e[1] * e[3] for e in els) / m
    zc = sum(e[1] * e[4] for e in els) / m
    tot = dict(Ixx=0.0, Iyy=0.0, Izz=0.0, Ixz=0.0, Ixy=0.0, Iyz=0.0)
    share = {k: dict(own=0.0, dist=0.0, point=0.0) for k in ("Ixx", "Iyy", "Izz")}
    n_pods = 0
    for name, dm, x, y, z, ixx, iyy, izz, kind in els:
        if name.startswith("mast gimbals"):
            izz += pod_slew_inertia
            n_pods += 1
        dx, dy, dz = x - xc, y - yc, z - zc
        pa = (dm * (dy * dy + dz * dz), dm * (dx * dx + dz * dz), dm * (dx * dx + dy * dy))
        tot["Ixx"] += ixx + pa[0]
        tot["Iyy"] += iyy + pa[1]
        tot["Izz"] += izz + pa[2]
        tot["Ixz"] += dm * dx * dz
        tot["Ixy"] += dm * dx * dy
        tot["Iyz"] += dm * dy * dz
        for k, own, p in zip(("Ixx", "Iyy", "Izz"), (ixx, iyy, izz), pa):
            share[k]["own"] += own
            share[k][kind if kind == "point" else "dist"] += p
    m_l1, x_l1, z_l1 = pd.statement(rows)
    tot.update(m=m, x_cg=xc, y_cg=yc, z_cg=zc, cg_frac=pd.cg_frac(xc), share=share,
               n_elements=len(els), x_cg_l1=x_l1, z_cg_l1=z_l1, cg_frac_l1=pd.cg_frac(x_l1),
               cg_shift_mac=pd.cg_frac(xc) - pd.cg_frac(x_l1), n_pods=n_pods, els=els)
    return tot


I_SLEW = sd.I_SLEW                       # kg m^2, one pod about its slew axis — layer 2's build-up
INERTIA_FULL = inertia_tensor_rows(pd.MASS_ITEMS, I_SLEW)
I_XX, I_YY, I_ZZ, I_XZ = (INERTIA_FULL["Ixx"], INERTIA_FULL["Iyy"], INERTIA_FULL["Izz"],
                          INERTIA_FULL["Ixz"])
INERTIA_BY_FIT = [(name, inertia_tensor_rows(pd.mass_items(**kw), I_SLEW)) for name, kw in FIT_KW]
INERTIA_26E = dyn26e.INERTIA_FULL         # the parent's tensor, live
INERTIA_26E_REBUILT = inertia_tensor_rows(pd26e.mass_items())   # the derivative identity (no pod I)
I_SLEW_SHARE_IZZ = INERTIA_FULL["n_pods"] * I_SLEW / I_ZZ
# layer 2's hand-off: the nose pitch inertia removed and added about the respective CGs
I_NOSE_OUT, I_NOSE_IN = sd.I_NOSE_OUT, sd.I_NOSE_IN
D_IYY = I_YY - INERTIA_26E["Iyy"]
# the two statements' common rows at their (different) CGs: what the rest of the delta is
D_IYY_NOSE_ONLY = I_NOSE_IN - I_NOSE_OUT


def radius_of_gyration(I, m=MTOW):
    return math.sqrt(I / m)


# ═══════════════════════════════════════════════ reports: width and helpers
W = pd.W


def _hr(ch="="):
    print(ch * W)


def say(text, indent=2):
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def inertia_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3 `dyn`: INERTIA, MODES, SLEW DISTURBANCE, TURBULENCE, ACTUATION")
    _hr()
    print()
    print("1. INERTIA OF THE EW FIT (body axes, x fwd, z down, about each fit's CG) — pd.MASS_ITEMS through")
    print("   the parent's element rules; the swap's rows added (block, disc, rod); pod slew inertia from sd")
    print(f"  {'fit':<46}{'kg':>7}{'CG L1':>8}{'I_xx':>8}{'I_yy':>8}{'I_zz':>8}{'I_xz':>8}  kg m^2")
    print(f"  {'26E full set (dyn26e.INERTIA_FULL, live)':<46}{INERTIA_26E['m']:7.2f}{INERTIA_26E['cg_frac_l1']:8.2%}"
          f"{INERTIA_26E['Ixx']:8.3f}{INERTIA_26E['Iyy']:8.3f}{INERTIA_26E['Izz']:8.3f}{INERTIA_26E['Ixz']:8.3f}")
    for name, t in INERTIA_BY_FIT:
        print(f"  {name[:45]:<46}{t['m']:7.2f}{t['cg_frac_l1']:8.2%}{t['Ixx']:8.3f}{t['Iyy']:8.3f}"
              f"{t['Izz']:8.3f}{t['Ixz']:8.3f}")
    t = INERTIA_FULL
    print(f"  {INERTIA_FULL['n_elements']} elements; the derivative identity: the 26E's rows through this file's "
          f"dispatch give I_yy {INERTIA_26E_REBUILT['Iyy']:.6f} vs the parent's {INERTIA_26E['Iyy']:.6f} (asserted equal)")
    say(f"full EW set: k_x {radius_of_gyration(t['Ixx']):.3f} m ({radius_of_gyration(t['Ixx']) / B_SPAN:.3f} b), "
        f"k_y {radius_of_gyration(t['Iyy']):.3f} m, k_z {radius_of_gyration(t['Izz']):.3f} m; I_xx + I_yy - I_zz "
        f"{t['Ixx'] + t['Iyy'] - t['Izz']:+.3f} ({'MET' if t['Ixx'] + t['Iyy'] >= t['Izz'] else 'VIOLATED'}); "
        f"I_xy {t['Ixy']:+.1e}, I_yz {t['Iyz']:+.1e}; I_xz/sqrt(I_xx I_zz) {t['Ixz'] / math.sqrt(t['Ixx'] * t['Izz']):+.3f}.")
    say(f"DELTA: I_xx {t['Ixx'] - INERTIA_26E['Ixx']:+.3f}, I_yy {D_IYY:+.3f}, I_zz {t['Izz'] - INERTIA_26E['Izz']:+.3f}, "
        f"I_xz {t['Ixz'] - INERTIA_26E['Ixz']:+.3f} kg m^2 against the 26E full set. Layer 2's nose hand-off "
        f"(sd.I_NOSE_OUT {I_NOSE_OUT:.2f} out, sd.I_NOSE_IN {I_NOSE_IN:.2f} in) is {D_IYY_NOSE_ONLY:+.2f}; the "
        f"rest of the I_yy delta ({D_IYY - D_IYY_NOSE_ONLY:+.2f}) is the common rows seen from a CG that moved "
        f"{(t['x_cg_l1'] - INERTIA_26E['x_cg_l1']) * 1000:+.0f} mm, and the pack-mounting/recovery rows re-scaled.")
    say(f"the two mast pods' own slew inertia (sd.I_SLEW {I_SLEW * 1000:.2f} g m^2 each) is "
        f"{I_SLEW_SHARE_IZZ:.2e} of I_zz: the pods matter as point masses at y {pd26e.Y_MAST_GIMBAL:.2f} m, "
        f"not as rotors.")
    say(f"element CG vs layer 1's row CG on the full fit: {t['cg_frac']:.2%} vs {t['cg_frac_l1']:.2%} "
        f"({t['cg_shift_mac']:+.2%} MAC) — the parent's UPSTREAM FINDING on the servo-row station carries over "
        f"(the 26E's shift is {INERTIA_26E['cg_shift_mac']:+.2%}); the derivatives are evaluated at layer 1's CG, "
        f"which is the envelope `sd` qualified.")
    print(f"  WHERE I_yy COMES FROM (full EW set), the eight largest items:")
    xc, yc, zc = t["x_cg"], t["y_cg"], t["z_cg"]
    contrib = {}
    for name, dm, x, y, z, ixx, iyy, izz, kind in t["els"]:
        key = "wing (all strips)" if name == "wing strip" else name
        c = contrib.setdefault(key, [0.0, 0.0, 0.0])
        c[0] += ixx + dm * ((y - yc) ** 2 + (z - zc) ** 2)
        c[1] += iyy + dm * ((x - xc) ** 2 + (z - zc) ** 2)
        c[2] += izz + dm * ((x - xc) ** 2 + (y - yc) ** 2)
    print(f"  {'item':<46}{'I_xx':>8}{'I_yy':>8}{'I_zz':>8}   share of I_yy")
    for key, (a, b, c) in sorted(contrib.items(), key=lambda kv: -kv[1][1])[:8]:
        print(f"    {key[:44]:<44}{a:8.3f}{b:8.3f}{c:8.3f}   {b / t['Iyy']:6.1%}")


# ═══════════════════════════════════ 2. DERIVATIVES AND MODES AT THE 26E-LE'S POINTS
# PARENT-API FINDING 2: dyn26e.flight_point(V, rho, m) — inside long_derivs and
# lat_derivs — binds pd26e.drag_polar (the 26E's polar WITH turret and Starlink) and
# picks mu as MU_CR (3,700 m) whenever rho != RHO_SL. The EW fit flies layer 1's polar
# (pd.drag_polar: turret and fairing out, masts and DOM on) at 1,500 m. Only the
# drag-dependent terms change (CD, CD_alpha, CX_u; C_n_r's wing term), so the wrapper
# calls the parent and re-evaluates exactly those from the EW polar. At the 26E's own
# polar and mu it reproduces the parent to machine precision (asserted).
def _mu_for(rho):
    return MU_SL if rho == RHO_SL else MU_ST


def long_derivs(V, rho, cg, m, eta_t=None, polar=pd.drag_polar, mu=None, cd_extra=0.0):
    """dyn26e.long_derivs at (V, rho, cg, m) with the drag terms on `polar`
    (+ cd_extra, e.g. sd.CD_TRIM_CRUISE); everything else is the parent's."""
    d = dyn26e.long_derivs(V, rho, cg, m, eta_t)
    mu = _mu_for(rho) if mu is None else mu
    CD0, k, _e, _p = polar(V, rho, mu)
    CL = d["CL"]
    CD = CD0 + k * CL * CL + cd_extra
    d["CD0"], d["k"], d["CD"] = CD0, k, CD
    d["CD_a"] = 2 * k * CL * d["CL_a"]
    d["CX_u"] = dyn26e.CX_U_POWER * CD
    return d


def lat_derivs(V, rho, cg, m, z_cg, endplate=1.0, polar=pd.drag_polar, mu=None, cd_extra=0.0):
    """dyn26e.lat_derivs with C_n_r's wing term (-4 I2 C_D) on `polar`."""
    d = dyn26e.lat_derivs(V, rho, cg, m, z_cg, endplate)
    mu = _mu_for(rho) if mu is None else mu
    CD0, k, _e, _p = polar(V, rho, mu)
    CD = CD0 + k * d["CL"] ** 2 + cd_extra
    d["CD"] = CD
    cnr_w = -4 * dyn26e.I2_PLANFORM * CD
    d["Cn_r"] = cnr_w + d["rate_parts"]["Cnr_v"]
    d["rate_parts"] = dict(d["rate_parts"], Cnr_w=cnr_w)
    return d


def elevator_per_g(d):
    """Steady pull-up elevator per g (Etkin & Reid 3.1 / Nelson 2.?): the
    static term -(C_W/C_m_de)(C_m_a/C_L_a) plus the pitch-damping term
    -(rho S c / 4m) C_m_q / C_m_de; deg per g, negative = up-elevator."""
    m, q, rho = d["m"], d["q"], d["rho"]
    C_W = m * G0 / (q * S_REF)
    de = -(C_W / d["Cm_de"]) * (d["Cm_a"] / d["CL_a"]) - (rho * S_REF * MAC / (4 * m)) * d["Cm_q"] / d["Cm_de"]
    return de / DEG


def modes_at_state(V, rho, m, cg, zcg, I, cat="B", polar=pd.drag_polar, mu=None, cd_extra=0.0,
                   name=""):
    """Everything about one flight point on one explicit state (mass, CG,
    inertia dict with Ixx/Iyy/Izz/Ixz): the parent's matrices, eigenvalues,
    closed forms and MIL-F-8785C levels. The dict has the keys fischer26e_fcs
    reads from the parent's modes_at()."""
    dl = long_derivs(V, rho, cg, m, polar=polar, mu=mu, cd_extra=cd_extra)
    A, Bg, diml = dyn26e.long_matrix(dl, I["Iyy"])
    el = dyn26e.eigenvalues(A)
    cl = dyn26e.classify_long(el)
    sp_wn, sp_z = dyn26e.short_period_approx(diml, V)
    ph_wn, ph_z = dyn26e.phugoid_approx(diml, V)
    cap = cl["sp"]["wn"] ** 2 / dl["n_alpha"] if "sp" in cl else float("nan")
    dlat = lat_derivs(V, rho, cg, m, zcg, polar=polar, mu=mu, cd_extra=cd_extra)
    Al, Bb, Bp, dimlat = dyn26e.lat_matrix(dlat, I["Ixx"], I["Izz"], I["Ixz"])
    ela = dyn26e.eigenvalues(Al)
    cla = dyn26e.classify_lat(ela)
    dr_wn, dr_z = dyn26e.dutch_roll_approx(dimlat, V)
    out = dict(name=name, V=V, rho=rho, cat=cat, m=m, cg=cg, dl=dl, A=A, Bg=Bg, diml=diml,
               eig_long=el, long=cl, sp_approx=(sp_wn, sp_z), ph_approx=(ph_wn, ph_z), CAP=cap,
               dlat=dlat, Al=Al, Bb=Bb, Bp=Bp, dimlat=dimlat, eig_lat=ela, lat=cla,
               dr_approx=(dr_wn, dr_z), I=I, de_per_g=elevator_per_g(dl))
    out["lvl_sp"] = dyn26e.level_sp(cl["sp"]["zeta"], cap, cat) if "sp" in cl else 4
    ph = cl.get("ph")
    out["lvl_ph"] = dyn26e.level_ph(ph["zeta"], ph["T_half"] if not ph["stable"] else float("inf")) if ph else 4
    out["lvl_dr"] = dyn26e.level_dr(cla["dr"]["zeta"], cla["dr"]["wn"], cat) if "dr" in cla else 4
    out["lvl_roll"] = dyn26e.level_roll(cla["roll"]["tau"], cat) if "roll" in cla else 4
    out["lvl_spiral"] = dyn26e.level_spiral(cla["spiral"]["T2"], cat) if "spiral" in cla else 4
    return out


def modes_at(V, rho, fit_index=0, cat="B", **kw):
    """The parent's interface (fcs calls modes_at(V, rho, fit_i, cat)) on the
    26E-LE's fits: layer 1's CG (the qualified envelope) and this file's inertia."""
    name, t = INERTIA_BY_FIT[fit_index]
    return modes_at_state(V, rho, t["m"], t["cg_frac_l1"], t["z_cg_l1"], t, cat, name=name, **kw)


FLIGHT_POINTS = [
    (f"design cruise, {pd.STATION_ALT:,.0f} m MSL ({pd.H_AGL_STATION:,.0f} m AGL)", V_CRUISE_TAS, RHO_ST, "B"),
    ("1.2 Vs at the station (loiter turn)", V_12VS_ST, RHO_ST, "C"),
    ("1.2 Vs at sea level (rail exit)", V_12VS_SL, RHO_SL, "C"),
]
MODES = [[modes_at(V, rho, i, cat) for (_l, V, rho, cat) in FLIGHT_POINTS] for i in range(len(FIT_KW))]
M_CRUISE = MODES[0][0]
M_12VS_ST, M_12VS_SL = MODES[0][1], MODES[0][2]
M_CRUISE_TRIMDRAG = modes_at(V_CRUISE_TAS, RHO_ST, 0, "B", cd_extra=sd.CD_TRIM_CRUISE)   # phugoid with layer 2's trim drag
SP_WN, SP_ZETA = M_CRUISE["long"]["sp"]["wn"], M_CRUISE["long"]["sp"]["zeta"]
PH_WN, PH_ZETA = M_CRUISE["long"]["ph"]["wn"], M_CRUISE["long"]["ph"]["zeta"]
DR_WN, DR_ZETA = M_CRUISE["lat"]["dr"]["wn"], M_CRUISE["lat"]["dr"]["zeta"]
ROLL_TAU = M_CRUISE["lat"]["roll"]["tau"]
SPIRAL = M_CRUISE["lat"]["spiral"]
SPIRAL_T2 = SPIRAL["T2"]
CAP_CRUISE = M_CRUISE["CAP"]
DE_PER_G = M_CRUISE["de_per_g"]
CL_ALPHA, CM_ALPHA, CM_Q, CM_DE = (M_CRUISE["dl"]["CL_a"], M_CRUISE["dl"]["Cm_a"], M_CRUISE["dl"]["Cm_q"],
                                   M_CRUISE["dl"]["Cm_de"])
CN_BETA, CL_BETA, CL_P, CN_R = (M_CRUISE["dlat"]["Cn_b"], M_CRUISE["dlat"]["Cl_b"], M_CRUISE["dlat"]["Cl_p"],
                                M_CRUISE["dlat"]["Cn_r"])
# the parent's cruise, live, and the derivative identity: the 26E's state through THIS
# file's wrappers on the 26E's polar and mu must give the parent's M_CRUISE
M_CRUISE_26E = dyn26e.M_CRUISE
M_CRUISE_26E_REBUILT = modes_at_state(dyn26e.V_CRUISE_TAS, pd26e.RHO_CR, INERTIA_26E["m"],
                                      INERTIA_26E["cg_frac_l1"], INERTIA_26E["z_cg_l1"], INERTIA_26E, "B",
                                      polar=pd26e.drag_polar, mu=pd26e.MU_CR)
DE_PER_G_26E = elevator_per_g(M_CRUISE_26E["dl"])
# the CG question the brief asks: where the EW fit's design CG sits against the 26E's
CG_FULL, CG_FULL_26E = CG_CASES[0][3], sd26e.CG_CASES[0][3]
CG_MID_26E = (sd26e.CG_FWD + sd26e.CG_AFT) / 2
# the SAME aircraft (LE inertia, LE point) at the 26E's full-set CG and at its aft limit:
# isolates what the CG alone does to the short period and the elevator per g
M_LE_AT_26E_CG = modes_at_state(V_CRUISE_TAS, RHO_ST, MTOW, CG_FULL_26E, INERTIA_FULL["z_cg_l1"], INERTIA_FULL, "B")
M_LE_AT_26E_AFT = modes_at_state(V_CRUISE_TAS, RHO_ST, MTOW, sd26e.CG_AFT, INERTIA_FULL["z_cg_l1"], INERTIA_FULL, "B")
_PH = [dict(name=MODES[i][j]["name"], label=FLIGHT_POINTS[j][0], zeta=MODES[i][j]["long"]["ph"]["zeta"],
            T2=MODES[i][j]["long"]["ph"]["T_half"], lvl=MODES[i][j]["lvl_ph"])
       for i in range(len(FIT_KW)) for j in range(3)]
PH_WORST = min(_PH, key=lambda r: r["zeta"])
PH_ZETA_MIN = PH_WORST["zeta"]
PH_ZETA_MIN_26E = min(dyn26e.MODES[i][j]["long"]["ph"]["zeta"] for i in range(len(dyn26e.FIT_KW)) for j in range(3))
WORST_LVL = {k: max(MODES[i][j][k] for i in range(len(FIT_KW)) for j in range(3))
             for k in ("lvl_sp", "lvl_ph", "lvl_dr", "lvl_roll", "lvl_spiral")}
DR_ZETA_MIN = min(MODES[i][j]["lat"]["dr"]["zeta"] for i in range(len(FIT_KW)) for j in range(3))
DR_WN_MIN = min(MODES[i][j]["lat"]["dr"]["wn"] for i in range(len(FIT_KW)) for j in range(3))
SPIRAL_T2_MIN = min(MODES[i][j]["lat"]["spiral"]["T2"] for i in range(len(FIT_KW)) for j in range(3))


def _fmt_eig(z):
    return f"{z.real:+.4f}{z.imag:+.4f}j" if abs(z.imag) > 1e-9 else f"{z.real:+.5f}"


def derivatives_report():
    print()
    _hr()
    print("2. STABILITY DERIVATIVES (per rad) — the parent's handbook forms at the 26E-LE's point, EW polar")
    _hr()
    d, d26 = M_CRUISE["dl"], M_CRUISE_26E["dl"]
    say(f"design cruise: V {d['V']:.2f} m/s TAS ({V_CRUISE_EAS:.2f} EAS), rho {d['rho']:.3f}, q {d['q']:.1f} Pa, "
        f"CL {d['CL']:.3f}, CD {d['CD']:.4f} (pd.drag_polar: turret and fairing out), full EW set CG "
        f"{d['cg']:.2%} MAC, x_np {d['x_np']:.2%}; the 26E's cruise: V {d26['V']:.2f}, q {d26['q']:.1f}, CL "
        f"{d26['CL']:.3f}, CD {d26['CD']:.4f}, CG {d26['cg']:.2%}.")
    print(f"  {'LONGITUDINAL':<46}{'26E cruise':>11}{'LE cruise':>11}{'LE 1.2Vs st':>12}{'LE 1.2Vs SL':>12}")
    for key, label in (("CL_a", "C_L_alpha"), ("Cm_a", "C_m_alpha  (= a_w (cg - x_np))"),
                       ("CD_a", "C_D_alpha  (EW polar)"), ("CL_q", "C_L_q"), ("Cm_q", "C_m_q"),
                       ("CL_ad", "C_L_alphadot"), ("Cm_ad", "C_m_alphadot"),
                       ("CX_u", f"C_X_u ({dyn26e.CX_U_POWER:.0f} C_D, EW polar)"), ("CZ_u", "C_Z_u"),
                       ("Cm_de", "C_m_de"), ("CL_de", "C_L_de")):
        v = [d26[key]] + [MODES[0][j]["dl"][key] for j in range(3)]
        print(f"    {label:<44}{v[0]:11.4f}{v[1]:11.4f}{v[2]:12.4f}{v[3]:12.4f}")
    dl, dl26 = M_CRUISE["dlat"], M_CRUISE_26E["dlat"]
    print(f"  {'LATERAL-DIRECTIONAL':<46}{'26E cruise':>11}{'LE cruise':>11}{'LE 1.2Vs st':>12}{'LE 1.2Vs SL':>12}")
    for key, label in (("Cy_b", "C_y_beta"), ("Cl_b", "C_l_beta"), ("Cn_b", "C_n_beta"), ("Cl_p", "C_l_p"),
                       ("Cn_p", "C_n_p"), ("Cl_r", "C_l_r"), ("Cn_r", "C_n_r  (wing term on the EW C_D)"),
                       ("Cl_da", "C_l_da"), ("Cn_da", "C_n_da"), ("Cn_dr", "C_n_dr"), ("Cy_dr", "C_y_dr")):
        v = [dl26[key]] + [MODES[0][j]["dlat"][key] for j in range(3)]
        print(f"    {label:<44}{v[0]:11.4f}{v[1]:11.4f}{v[2]:12.4f}{v[3]:12.4f}")
    say(f"What moved and why: C_m_alpha follows the CG ({d['cg']:.2%} vs {d26['cg']:.2%} MAC on the same "
        f"neutral point), C_D_alpha and C_X_u follow the EW polar at the station's CL, C_n_beta and C_l_beta "
        f"follow the fin arm and height from the new CG; the tail, the wing and the handbook factors are the "
        f"26E's. The parent's bands (R-DYN-2: 25% on C_n_beta/C_l_beta, fin end-plating "
        f"{(lat_derivs(V_CRUISE_TAS, RHO_ST, d['cg'], MTOW, INERTIA_FULL['z_cg_l1'], endplate=dyn26e.ENDPLATE_FIN)['Cn_b'] / dl['Cn_b'] - 1):+.0%}) "
        f"apply unchanged.")


def modes_report():
    print()
    _hr()
    print("3. THE MODES AND THE HANDLING GRADE — MIL-F-8785C Class I bands as the parent uses them (an")
    print("   airframe-quality proxy for the autopilot); every fit, every point, the new inertia")
    _hr()
    for i, (name, t) in enumerate(INERTIA_BY_FIT):
        print(f"\n  FIT {i}: {name}  ({t['m']:.2f} kg, CG {t['cg_frac_l1']:.2%}, I_xx {t['Ixx']:.2f} "
              f"I_yy {t['Iyy']:.2f} I_zz {t['Izz']:.2f} I_xz {t['Ixz']:+.2f})")
        print(f"  {'flight point':<40}{'V':>6}{'w_sp':>6}{'z_sp':>6}{'CAP':>6}{'L':>2}{'w_ph':>7}{'z_ph':>7}{'L':>2}"
              f"{'w_dr':>6}{'z_dr':>6}{'L':>2}{'tau_R':>6}{'L':>2}{'T2_sp':>7}{'L':>2}")
        for j, (lbl, V, rho, cat) in enumerate(FLIGHT_POINTS):
            M = MODES[i][j]
            sp, ph = M["long"]["sp"], M["long"].get("ph")
            dr, roll, spiral = M["lat"]["dr"], M["lat"]["roll"], M["lat"].get("spiral")
            t2 = spiral["T2"] if spiral else float("nan")
            t2s = f"{t2:7.1f}" if math.isfinite(t2) else f"{'stable':>7}"
            phw = f"{ph['wn']:7.3f}" if ph else f"{'--':>7}"
            phz = f"{ph['zeta']:7.3f}" if ph else f"{'--':>7}"
            print(f"  {lbl[:39]:<40}{V:6.2f}{sp['wn']:6.2f}{sp['zeta']:6.3f}{M['CAP']:6.2f}{M['lvl_sp']:2d}"
                  f"{phw}{phz}{M['lvl_ph']:2d}{dr['wn']:6.2f}{dr['zeta']:6.3f}{M['lvl_dr']:2d}"
                  f"{roll['tau']:6.2f}{M['lvl_roll']:2d}{t2s}{M['lvl_spiral']:2d}")
    M, M26 = M_CRUISE, M_CRUISE_26E
    print()
    print("  DESIGN CRUISE, FULL EW SET, beside the 26E's design cruise (dyn26e.M_CRUISE, live):")
    print(f"  {'mode':<34}{'26E':>12}{'26E-LE':>12}{'delta':>10}   closed form (LE)")
    sp, sp26 = M["long"]["sp"], M26["long"]["sp"]
    ph, ph26 = M["long"]["ph"], M26["long"]["ph"]
    dr, dr26 = M["lat"]["dr"], M26["lat"]["dr"]
    rows = [("short period w_n, rad/s", sp26["wn"], sp["wn"], f"{M['sp_approx'][0]:.3f}"),
            ("short period zeta", sp26["zeta"], sp["zeta"], f"{M['sp_approx'][1]:.3f}"),
            ("CAP, 1/(g s^2)", M26["CAP"], M["CAP"], f"n/alpha {M['dl']['n_alpha']:.2f} g/rad"),
            ("phugoid w_n, rad/s", ph26["wn"], ph["wn"], f"Lanchester {M['ph_approx'][0]:.4f}"),
            ("phugoid zeta", ph26["zeta"], ph["zeta"], f"{M['ph_approx'][1]:.3f}"),
            ("dutch roll w_n, rad/s", dr26["wn"], dr["wn"], f"{M['dr_approx'][0]:.3f}"),
            ("dutch roll zeta", dr26["zeta"], dr["zeta"], f"{M['dr_approx'][1]:.3f}"),
            ("roll mode tau_R, s", M26["lat"]["roll"]["tau"], ROLL_TAU, f"-1/L_p {-1 / M['dimlat']['Lp_p']:.3f}"),
            ("spiral T_double, s", M26["lat"]["spiral"]["T2"], SPIRAL_T2, "divergent" if not SPIRAL["stable"] else "stable"),
            ("elevator per g, deg/g", DE_PER_G_26E, DE_PER_G, "static + C_m_q terms")]
    for n_, a, b, c in rows:
        print(f"  {n_:<34}{a:12.4f}{b:12.4f}{b - a:+10.4f}   {c}")
    print(f"    longitudinal eigenvalues: {', '.join(_fmt_eig(z) for z in M['eig_long'])}")
    print(f"    lateral eigenvalues:      {', '.join(_fmt_eig(z) for z in M['eig_lat'])}")
    say(f"LEVELS at cruise (cat B): short period {M['lvl_sp']} (CAP {M['CAP']:.2f} against the level-1 ceiling "
        f"{MIL_CAP['B'][0][1]}), phugoid {M['lvl_ph']} (zeta {ph['zeta']:.3f} vs {dyn26e.MIL_PH_ZETA_L1}), dutch roll "
        f"{M['lvl_dr']}, roll {M['lvl_roll']}, spiral {M['lvl_spiral']} (T2 {SPIRAL_T2:.1f} s vs {MIL_SPIRAL_T2['B'][0]:.0f}). "
        f"The 26E's: {M26['lvl_sp']}/{M26['lvl_ph']}/{M26['lvl_dr']}/{M26['lvl_roll']}/{M26['lvl_spiral']}. "
        f"Worst over all {len(FIT_KW)} fits x 3 points: sp {WORST_LVL['lvl_sp']}, ph {WORST_LVL['lvl_ph']}, "
        f"dr {WORST_LVL['lvl_dr']} (lowest zeta {DR_ZETA_MIN:.3f}, lowest w_n {DR_WN_MIN:.2f}), roll "
        f"{WORST_LVL['lvl_roll']}, spiral {WORST_LVL['lvl_spiral']} (shortest T2 {SPIRAL_T2_MIN:.1f} s). The 26E's "
        f"findings stand: the phugoid is lightly damped (constant-power prop, low drag), the spiral diverges, and "
        f"the CAP {'sits ABOVE' if CAP_CRUISE > MIL_CAP['B'][0][1] else 'sits inside'} the cat-B level-1 band — "
        f"all of them `fcs`'s to close (R-DYN-3, R-DYN-5).")
    if PH_ZETA_MIN < 0:
        say(f"FAILURE STATED: the open-loop phugoid is UNSTABLE at '{PH_WORST['name'][:40]}', "
            f"{PH_WORST['label']} (zeta {PH_ZETA_MIN:+.4f}, T_double {PH_WORST['T2']:.0f} s): at 1.2 Vs on the EW polar "
            f"the constant-power C_X_u term no longer covers the speed-stability loss; level {PH_WORST['lvl']}. "
            f"The 26E at its own points: lowest phugoid zeta {PH_ZETA_MIN_26E:+.4f}. `fcs` holds airspeed (R-DYN-LE-3).")
    say(f"with layer 2's CD_TRIM_CRUISE {sd.CD_TRIM_CRUISE:.5f} added to the cruise C_D: phugoid zeta "
        f"{M_CRUISE_TRIMDRAG['long']['ph']['zeta']:.4f} (vs {ph['zeta']:.4f}), dutch roll zeta "
        f"{M_CRUISE_TRIMDRAG['lat']['dr']['zeta']:.4f} (vs {dr['zeta']:.4f}) — the trim drag damps both by a hair.")
    print()
    print("  THE CG QUESTION — the tail is a common part; where does the EW fit's CG sit, and what does it do?")
    say(f"full EW set CG {CG_FULL:.2%} MAC: {CG_FULL - CG_FULL_26E:+.2%} against the 26E's own full set "
        f"({CG_FULL_26E:.2%}), {CG_FULL - CG_MID_26E:+.2%} against the 26E's envelope mid-point ({CG_MID_26E:.2%}) "
        f"and {CG_FULL - sd26e.CG_AFT:+.2%} against the 26E's aft limit ({sd26e.CG_AFT:.2%}). The EW fit flies "
        f"where the 26E's FULL SET flew, not 10% ahead of it; it is ~10% MAC forward of the 26E's most-aft "
        f"(salvage-gimbal, masts-off) fit, which the EW aircraft never visits.")
    print(f"  {'the LE airframe at cruise, CG moved':<40}{'CG':>8}{'w_sp':>7}{'z_sp':>7}{'CAP':>7}{'L':>3}{'de/g':>8}")
    for lbl, Mx in (("at its own design CG", M_CRUISE), ("at the 26E's full-set CG", M_LE_AT_26E_CG),
                    ("at the 26E's aft limit", M_LE_AT_26E_AFT)):
        s = Mx["long"]["sp"]
        print(f"  {lbl:<40}{Mx['cg']:8.2%}{s['wn']:7.3f}{s['zeta']:7.3f}{Mx['CAP']:7.3f}{Mx['lvl_sp']:3d}{Mx['de_per_g']:8.2f}")
    say(f"Moving the CG forward on a common tail raises C_m_alpha (more static margin), so w_sp and CAP rise and "
        f"the elevator per g grows: from the 26E's aft limit to the EW design CG the short period goes "
        f"{M_LE_AT_26E_AFT['long']['sp']['wn']:.2f} -> {SP_WN:.2f} rad/s, CAP {M_LE_AT_26E_AFT['CAP']:.2f} -> "
        f"{CAP_CRUISE:.2f}, elevator per g {M_LE_AT_26E_AFT['de_per_g']:.2f} -> {DE_PER_G:.2f} deg/g. Against the "
        f"26E's full set at ITS cruise the difference is the station and the inertia, not the CG: "
        f"{DE_PER_G - DE_PER_G_26E:+.2f} deg/g. Steady elevator at cruise is layer 2's ({sd.DE_FULL_VC:+.2f} deg).")


# ═══════════════════════════════════════════════ 4. PUSHER EFFECTS AT THE EW FIT
# PARENT-API FINDING 3: dyn26e.power_pitch_coupling / power_on_trim / gyroscopic bind
# INERTIA_BY_FIT[fit_index] (the 26E's fits), M_CRUISE (the 26E's cruise point) and
# long_derivs on the 26E's polar. Rebuilt on dyn26e.slipstream_at_tail (parametrised in
# T, V, rho) and this file's states, with the parent's constants (Z_THRUST,
# CN_ALPHA_PROP, PROP_BLADE_MASS_FRAC, MOTOR_BELL_FRAC, MOTOR_BELL_R) imported.
Z_THRUST = dyn26e.Z_THRUST


def power_pitch_coupling(fit_index=0, V=None, rho=None):
    """Thrust-line pitch coupling and the prop normal-force term on a 26E-LE
    fit at (V, rho): the parent's construction, its interface (fcs reads
    ['dz'])."""
    V = V_CRUISE_TAS if V is None else V
    rho = RHO_ST if rho is None else rho
    name, t = INERTIA_BY_FIT[fit_index]
    d = long_derivs(V, rho, t["cg_frac_l1"], t["m"])
    q = d["q"]
    dz = t["z_cg_l1"] - Z_THRUST
    T_cr = d["CD"] * q * S_REF
    P_sh = pd26e.shaft_power_available(V, rho, t["m"])
    T_full = P_sh * pd26e.ETA_PROP_CLIMB / V
    out = {}
    for lbl, T in (("cruise thrust", T_cr), ("full power", T_full)):
        Cm = T * dz / (q * S_REF * MAC)
        out[lbl] = dict(T=T, Cm=Cm, de_deg=-Cm / d["Cm_de"] / DEG)
    qdot = out["full power"]["Cm"] * q * S_REF * MAC / t["Iyy"]
    S_p = math.pi * (pd26e.PROP_D / 2) ** 2
    l_p = pd26e.X_MOTOR - t["x_cg"]
    dCm_a = -dyn26e.CN_ALPHA_PROP * (S_p / S_REF) * (l_p / MAC)
    out.update(dz=dz, qdot_cut=qdot, dCm_a_prop=dCm_a, dnp_prop=-dCm_a / pd26e.wing_lift_slope(), P_sh=P_sh)
    return out


def power_on_trim(fit_index=0):
    """A-39 at the EW fit: power-on eta_t from the actuator-disc wake at rail
    exit (1.2 Vs SL, full power) and at the design cruise (trim thrust); the
    elevator step power-off -> power-on from sd26e.trim with pd26e.ETA_TAIL set
    and RESTORED (the frozen helper reads it at call time — the parent's own
    device); the short period on the power-on tail."""
    name, t = INERTIA_BY_FIT[fit_index]
    out = {}
    for lbl, V, rho, j in (("rail exit, full power", V_12VS_SL, RHO_SL, 2),
                           ("design cruise, trim thrust", V_CRUISE_TAS, RHO_ST, 0)):
        d0 = MODES[fit_index][j]["dl"]
        T = d0["CD"] * d0["q"] * S_REF if j == 0 else pd26e.shaft_power_available(V, rho, t["m"]) * pd26e.ETA_PROP_CLIMB / V
        ss = dyn26e.slipstream_at_tail(T, V, rho)
        V_eas = V * math.sqrt(rho / RHO_SL)
        eta0 = pd26e.ETA_TAIL
        try:
            de_off = sd26e.trim(t["cg_frac_l1"], V=V_eas, m=t["m"])[2]
            pd26e.ETA_TAIL = ss["eta_on"]
            de_on = sd26e.trim(t["cg_frac_l1"], V=V_eas, m=t["m"])[2]
        finally:
            pd26e.ETA_TAIL = eta0
        dl = long_derivs(V, rho, t["cg_frac_l1"], t["m"], eta_t=ss["eta_on"])
        A, _Bg, diml = dyn26e.long_matrix(dl, t["Iyy"])
        sp = dyn26e.classify_long(dyn26e.eigenvalues(A))["sp"]
        out[lbl] = dict(ss=ss, de_off=de_off, de_on=de_on, dde=de_on - de_off, sp=sp,
                        sp_off=MODES[fit_index][j]["long"]["sp"], dl=dl, x_np_on=dl["x_np"])
    return out


def gyroscopic(V=None, rho=None, d=None):
    """Prop + bell angular momentum at the cruise rpm (pd26e.prop_rpm_at at the
    EW fit's cruise shaft power) and the cross-coupling per rad/s."""
    V = V_CRUISE_TAS if V is None else V
    rho = RHO_ST if rho is None else rho
    d = M_CRUISE["dl"] if d is None else d
    D_cr = d["CD"] * d["q"] * S_REF
    P_sh = D_cr * V / pd26e.ETA_PROP_CRUISE
    rpm = pd26e.prop_rpm_at(V, P_sh)
    omega = rpm * RPM_RAD
    R = pd26e.PROP_D / 2
    I_prop = dyn26e.PROP_BLADE_MASS_FRAC * pd26e.PROP_MASS * R * R / 3
    I_bell = dyn26e.MOTOR_BELL_FRAC * pd26e.MOTOR_MASS * dyn26e.MOTOR_BELL_R ** 2
    H = (I_prop + I_bell) * omega
    return dict(rpm=rpm, H=H, I_prop=I_prop, I_bell=I_bell, N_per_q=H, P_sh=P_sh,
                beta_per_q=H / (d["q"] * S_REF * B_SPAN * M_CRUISE["dlat"]["Cn_b"]))


POWER_ON = power_on_trim()
ETA_TAIL_POWER_ON_RAIL = POWER_ON["rail exit, full power"]["ss"]["eta_on"]
DE_TRIM_POWER_STEP_RAIL = POWER_ON["rail exit, full power"]["dde"]       # deg, power-off -> on
POWER_ON_26E = dyn26e.POWER_ON
PITCH_COUPLING = [power_pitch_coupling(i) for i in range(len(FIT_KW))]
DE_THRUST_WORST = max(abs(pc["full power"]["de_deg"]) for pc in PITCH_COUPLING)
DE_POWER_BUDGET_DEG = 2.0            # deg, the parent's R-DYN-4 budget, inherited (a decision)
DE_POWER_PREDICTED = DE_THRUST_WORST + abs(DE_TRIM_POWER_STEP_RAIL)
GYRO = gyroscopic()
GYRO_26E = dyn26e.gyroscopic()


def pusher_report():
    print()
    _hr()
    print("4. PUSHER EFFECTS AT THE EW FIT — slipstream at the tail (A-39), thrust line, gyroscopics")
    _hr()
    print(f"  {'case':<30}{'T N':>7}{'a':>7}{'R_wake mm':>10}{'q_w/q':>7}{'f_span':>8}{'eta_on':>8}{'fins':>6}   26E eta_on")
    for lbl, r in POWER_ON.items():
        s = r["ss"]
        print(f"  {lbl:<30}{s['T']:7.1f}{s['a']:7.3f}{s['R_w'] * 1000:10.0f}{s['q_ratio']:7.3f}{s['f_ht']:8.1%}"
              f"{s['eta_on']:8.3f}{'IN' if s['fins_in'] else 'out':>6}   {POWER_ON_26E[lbl]['ss']['eta_on']:.3f}")
    for lbl, r in POWER_ON.items():
        print(f"    {lbl:<28} elevator trim {r['de_off']:+.2f} -> {r['de_on']:+.2f} deg ({r['dde']:+.2f}; 26E "
              f"{POWER_ON_26E[lbl]['dde']:+.2f}); x_np {r['dl']['x_np'] - X_NP:+.2%} MAC; w_sp {r['sp_off']['wn']:.2f} -> "
              f"{r['sp']['wn']:.2f} rad/s")
    say(f"The tail IS in the pusher's far wake at rail exit (an upper bound, no mixing), as on the 26E; the "
        f"EW fit's step is {DE_TRIM_POWER_STEP_RAIL:+.2f} deg at {MTOW:.2f} kg against the 26E's "
        f"{POWER_ON_26E['rail exit, full power']['dde']:+.2f} at {MTOW_26E:.2f}. The modes of section 3 are on the "
        f"power-OFF tail.")
    for i in (0, len(FIT_KW) - 1):
        pc, name, t = PITCH_COUPLING[i], INERTIA_BY_FIT[i][0], INERTIA_BY_FIT[i][1]
        say(f"thrust line vs CG, '{name[:44]}': thrust {abs(pc['dz']) * 1000:.0f} mm {'BELOW' if pc['dz'] > 0 else 'ABOVE'} "
            f"the CG; cruise thrust {pc['cruise thrust']['T']:.1f} N -> {pc['cruise thrust']['de_deg']:+.2f} deg of "
            f"elevator, full power {pc['full power']['T']:.1f} N -> {pc['full power']['de_deg']:+.2f} deg; a full-power "
            f"cut pitches at {pc['qdot_cut'] / DEG:+.1f} deg/s^2 (I_yy {t['Iyy']:.2f}); prop normal force "
            f"{pc['dnp_prop']:+.2%} MAC on x_np, stabilising.")
    say(f"gyroscopics at cruise: {GYRO['rpm']:.0f} rpm (pd26e.prop_rpm_at at {GYRO['P_sh']:.0f} W shaft; 26E "
        f"{GYRO_26E['rpm']:.0f}) -> H {GYRO['H']:.3f} N m s (26E {GYRO_26E['H']:.3f}); 1 rad/s of pitch yaws with "
        f"{GYRO['N_per_q']:.2f} Nm = {GYRO['beta_per_q'] / DEG:.2f} deg of sideslip to balance.")
    say(f"R-DYN-LE-4 (the parent's R-DYN-4 at the EW fit): power-off -> full-power trim change below "
        f"{DE_POWER_BUDGET_DEG:.0f} deg; predicted thrust line {DE_THRUST_WORST:.2f} (worst fit) + slipstream "
        f"{abs(DE_TRIM_POWER_STEP_RAIL):.2f} = {DE_POWER_PREDICTED:.2f} deg -> "
        f"{'inside' if DE_POWER_PREDICTED < DE_POWER_BUDGET_DEG else 'OUTSIDE'} the budget.")


# ═══════════════════════════════════ 5. THE GIMBALS AS DISTURBANCES (not as a payload)
# Layer 2 built the slew reaction torque (sd.T_SLEW per gimbal, sd.T_SLEW_PAIR for both)
# from F.7A's masses and a 3 rad/s S-curve; this section drives it through the plants.
# The torque profile is the S-curve's: T(t) = T_peak sin^2(pi t / t_ramp) over the ramp
# (mean T_peak/2, so the momentum delivered is exactly I_slew x omega = sd.H_SLEW), a
# dwell at constant rate (no torque), then the mirror-image deceleration. The slew ANGLE
# is a mechanical duty of the hardware, not what it points at.
T_SLEW, T_SLEW_PAIR, H_SLEW = sd.T_SLEW, sd.T_SLEW_PAIR, sd.H_SLEW
T_RAMP_S = sd.T_SLEW_RAMP_MS / 1000
OMEGA_SLEW = sd.OMEGA_SLEW
SLEW_ANGLE_DEG = 90.0            # deg, a quarter-turn reposition — ASSUMED worst mechanical duty
T_DWELL_S = SLEW_ANGLE_DEG * DEG / OMEGA_SLEW - T_RAMP_S   # constant-rate dwell (ramps are 1/2 rate on average)
M_GYRO_SLEW = sd.M_GYRO_SLEW     # Nm, pitching couple of a slewing pod at the full-aileron roll rate
T_SIM_S = 6.0                    # s, open-loop integration window — a few dutch-roll periods
DT_SIM = 0.002                   # s, RK4 step (the fastest lateral root is the roll mode, tau ~0.1 s)


def slew_torque(t, T_peak):
    """Reaction torque on the airframe at time t for one accelerate / dwell /
    decelerate slew (Nm), sign: the airframe is torqued opposite to the pod."""
    if 0.0 <= t < T_RAMP_S:
        return -T_peak * math.sin(math.pi * t / T_RAMP_S) ** 2
    t2 = t - T_RAMP_S - T_DWELL_S
    if 0.0 <= t2 < T_RAMP_S:
        return T_peak * math.sin(math.pi * t2 / T_RAMP_S) ** 2
    return 0.0


def lateral_response(M, N_fn, L_fn=None, t_end=T_SIM_S, dt=DT_SIM):
    """Integrate the lateral plant (beta, p, r, phi) + psi with external yaw
    moment N(t) and roll moment L(t) in Nm through the I_xz primed terms
    (Etkin & Reid 4.9.19, as dyn26e.lat_matrix builds them). RK4. Returns the
    peak excursions and the time histories' extrema."""
    A = M["Al"]
    I = M["I"]
    Ixx, Izz, Ixz = I["Ixx"], I["Izz"], I["Ixz"]
    fac = 1 - Ixz * Ixz / (Ixx * Izz)
    L_fn = (lambda t: 0.0) if L_fn is None else L_fn

    def f(t, x):
        b, p, r, phi, psi = x
        xd = [sum(A[i][j] * x[j] for j in range(4)) for i in range(4)]
        l, n = L_fn(t) / Ixx, N_fn(t) / Izz
        xd[1] += (l + (Ixz / Ixx) * n) / fac
        xd[2] += (n + (Ixz / Izz) * l) / fac
        return xd + [r]

    x = [0.0] * 5
    t = 0.0
    peak = dict(beta=0.0, p=0.0, r=0.0, phi=0.0, psi=0.0)
    n = int(round(t_end / dt))
    for _ in range(n):
        k1 = f(t, x)
        k2 = f(t + dt / 2, [xi + dt / 2 * ki for xi, ki in zip(x, k1)])
        k3 = f(t + dt / 2, [xi + dt / 2 * ki for xi, ki in zip(x, k2)])
        k4 = f(t + dt, [xi + dt * ki for xi, ki in zip(x, k3)])
        x = [xi + dt / 6 * (a + 2 * b_ + 2 * c + d) for xi, a, b_, c, d in zip(x, k1, k2, k3, k4)]
        t += dt
        for key, val in zip(("beta", "p", "r", "phi", "psi"), x):
            peak[key] = max(peak[key], abs(val))
    peak["final"] = dict(zip(("beta", "p", "r", "phi", "psi"), x))
    return peak


def slew_disturbance(M, T_peak=T_SLEW_PAIR):
    """One slew of both gimbals together through the lateral plant at flight
    point M: peak heading/sideslip/bank excursions, the yaw-rate step the
    momentum alone would give (H/I_zz), and the static rudder and aileron that
    hold the peak torque. Also the pitching couple's elevator."""
    pk = lateral_response(M, lambda t: slew_torque(t, T_peak))
    q = M["dl"]["q"]
    dr_hold = T_peak / (q * S_REF * B_SPAN * M["dlat"]["Cn_dr"]) / DEG     # deg of rudder per T_peak yaw
    da_hold = T_peak / (q * S_REF * B_SPAN * M["dlat"]["Cl_da"]) / DEG     # if the torque were a roll moment
    de_gyro = M_GYRO_SLEW / (q * S_REF * MAC * abs(M["dl"]["Cm_de"])) / DEG
    r_step = (T_peak / 2 * T_RAMP_S) / M["I"]["Izz"]        # rad/s, the momentum of one ramp into I_zz
    return dict(V=M["V"], rho=M["rho"], T_peak=T_peak, psi_peak_deg=pk["psi"] / DEG, beta_peak_deg=pk["beta"] / DEG,
                phi_peak_deg=pk["phi"] / DEG, r_peak_deg_s=pk["r"] / DEG, p_peak_deg_s=pk["p"] / DEG,
                r_step_deg_s=r_step / DEG, dr_hold_deg=dr_hold, da_hold_deg=da_hold, de_gyro_deg=de_gyro,
                psi_final_deg=pk["final"]["psi"] / DEG)


SLEW_CRUISE = slew_disturbance(M_CRUISE)
SLEW_12VS_ST = slew_disturbance(M_12VS_ST)
SLEW_12VS_SL = slew_disturbance(M_12VS_SL)
SLEW_CRUISE_ONE = slew_disturbance(M_CRUISE, T_SLEW)
SLEW_CRUISE_X2 = slew_disturbance(M_CRUISE, 2 * T_SLEW_PAIR)     # linearity check
# the one-pod-broadside asymmetry layer 2 found is the larger yaw input: carried beside
N_ASYM = sd.N_MAST_ASYM_VC
SLEW_DISTURBANCE = dict(
    T_slew_Nm=T_SLEW, T_slew_pair_Nm=T_SLEW_PAIR, H_slew=H_SLEW, t_ramp_s=T_RAMP_S, omega_slew=OMEGA_SLEW,
    slew_angle_deg=SLEW_ANGLE_DEG, M_gyro_Nm=M_GYRO_SLEW, N_asym_Nm=N_ASYM,
    cruise=SLEW_CRUISE, v12vs_station=SLEW_12VS_ST, v12vs_sl=SLEW_12VS_SL,
    I_zz=I_ZZ, I_xx=I_XX,
    yaw_rate_step_rad_s=SLEW_CRUISE["r_step_deg_s"] * DEG,
    psi_peak_rad_cruise=SLEW_CRUISE["psi_peak_deg"] * DEG,
    rudder_hold_deg_cruise=SLEW_CRUISE["dr_hold_deg"], rudder_hold_deg_12vs_sl=SLEW_12VS_SL["dr_hold_deg"],
    rudder_asym_deg_VC=sd.DR_MAST_ASYM_DEG)


def slew_report():
    print()
    _hr()
    print("5. THE GIMBALS AS DISTURBANCES — layer 2's slew torque through the lateral plant (for `fcs`)")
    _hr()
    say(f"input: both gimbals slewing together, T_peak {T_SLEW_PAIR:.3f} Nm (sd.T_SLEW_PAIR; one gimbal "
        f"{T_SLEW:.3f}), S-curve sin^2 ramp {T_RAMP_S * 1000:.0f} ms to {OMEGA_SLEW} rad/s (momentum per pod "
        f"{H_SLEW * 1000:.1f} g m^2/s = sd.H_SLEW), {T_DWELL_S:.2f} s dwell for a {SLEW_ANGLE_DEG:.0f} deg reposition "
        f"(ASSUMED duty), mirror-image stop; open loop, {T_SIM_S:.0f} s, RK4 at {DT_SIM * 1000:.0f} ms through the "
        f"I_xz-primed lateral matrices.")
    print(f"  {'flight point':<36}{'V':>6}{'psi pk':>8}{'beta pk':>8}{'phi pk':>8}{'r pk':>8}{'r step':>8}{'rudder':>8}{'aileron':>8}")
    print(f"  {'':<36}{'m/s':>6}{'deg':>8}{'deg':>8}{'deg':>8}{'deg/s':>8}{'deg/s':>8}{'deg':>8}{'deg':>8}")
    for lbl, s in (("design cruise", SLEW_CRUISE), ("1.2 Vs at the station", SLEW_12VS_ST),
                   ("1.2 Vs at sea level (rail exit)", SLEW_12VS_SL), ("cruise, ONE gimbal", SLEW_CRUISE_ONE)):
        print(f"  {lbl:<36}{s['V']:6.2f}{s['psi_peak_deg']:8.4f}{s['beta_peak_deg']:8.4f}{s['phi_peak_deg']:8.4f}"
              f"{s['r_peak_deg_s']:8.4f}{s['r_step_deg_s']:8.4f}{s['dr_hold_deg']:8.4f}{s['da_hold_deg']:8.4f}")
    say(f"The slew is a {SLEW_CRUISE['psi_peak_deg'] * 60:.2f} arcmin heading excursion at cruise and "
        f"{SLEW_12VS_SL['psi_peak_deg'] * 60:.2f} arcmin at rail exit, held by {SLEW_CRUISE['dr_hold_deg']:.3f} / "
        f"{SLEW_12VS_SL['dr_hold_deg']:.3f} deg of rudder (static, at the torque peak); the momentum alone steps the "
        f"yaw rate by {SLEW_CRUISE['r_step_deg_s']:.3f} deg/s on I_zz {I_ZZ:.1f} kg m^2. The response is linear in "
        f"torque (x2 torque -> {SLEW_CRUISE_X2['psi_peak_deg'] / SLEW_CRUISE['psi_peak_deg']:.4f}x heading, asserted). "
        f"Layer 2's larger input is the one-pod-broadside drag asymmetry, {N_ASYM:.2f} Nm = {sd.DR_MAST_ASYM_DEG:.2f} "
        f"deg of rudder at V_C — a steady yaw trim, not a transient. The gyroscopic couple of a slewing pod "
        f"at the full-aileron roll rate ({M_GYRO_SLEW * 1000:.1f} mNm) is {SLEW_CRUISE['de_gyro_deg']:.5f} deg of "
        f"elevator.")
    say(f"-> an `fcs` nuisance, not a handling case: R-DYN-LE-2 hands the numbers over as SLEW_DISTURBANCE. "
        f"Nothing here concerns what the gimbals point at (D7).")


# ═══════════════════════════════════════ 6. TURBULENCE AT THE STATION — RMS RATES FOR fcs
# MIL-F-8785C §3.7.2: the medium/high-altitude Dryden form (isotropic, L = 1750 ft)
# applies ABOVE 2,000 ft; the low-altitude form (L_w = h, L_u = L_v = h/(0.177 +
# 0.000823 h)^1.2, h in ft) applies BELOW 1,000 ft, with a linear interpolation between.
# The station at 1,000 m AGL = 3,281 ft is inside the medium/high band, so the parent's
# dryden_w/_p (L_DRYDEN bound by default argument) apply unchanged. The intensity is the
# parent's ASSUMED "moderate" sigma; the standard's exceedance curves give a LARGER sigma
# at the same probability at lower altitude, so a band is printed.
H_STATION_FT = pd.H_AGL_STATION / 0.3048
MIL_LOW_ALT_FT, MIL_MED_ALT_FT = 1000.0, 2000.0      # ft — CITED MIL-F-8785C §3.7.2.1 / .2
L_DRYDEN = dyn26e.L_DRYDEN
SIGMA_BAND_LOWER_ALT = 1.25     # x the parent's sigma — ASSUMED band for the lower station (the
#                                 standard's fig. 7 exceedance curves rise toward the ground)
TURB_CRUISE = dyn26e.turbulence_rates(M_CRUISE)               # moderate
TURB_12VS_ST = dyn26e.turbulence_rates(M_12VS_ST)
TURB_12VS_SL = dyn26e.turbulence_rates(M_12VS_SL)
TURB_CRUISE_26E = dyn26e.TURB_CRUISE
Q_RMS_CRUISE, P_RMS_CRUISE, R_RMS_CRUISE = TURB_CRUISE["q_rms"], TURB_CRUISE["p_rms"], TURB_CRUISE["r_rms"]
THETA_RMS_CRUISE = dyn26e.base_angle_rms(TURB_CRUISE, "q")   # the airframe's own attitude RMS
PHI_RMS_CRUISE = dyn26e.base_angle_rms(TURB_CRUISE, "p")
TURB_RATES = dict(sigma=SIGMA_TURB_MODERATE, L=L_DRYDEN,
                  cruise=dict(q=Q_RMS_CRUISE, p=P_RMS_CRUISE, r=R_RMS_CRUISE, qdot=TURB_CRUISE["qdot_rms"],
                              n_z=TURB_CRUISE["n_rms_qs"], theta=THETA_RMS_CRUISE, phi=PHI_RMS_CRUISE),
                  v12vs_station=dict(q=TURB_12VS_ST["q_rms"], p=TURB_12VS_ST["p_rms"], r=TURB_12VS_ST["r_rms"]),
                  v12vs_sl=dict(q=TURB_12VS_SL["q_rms"], p=TURB_12VS_SL["p_rms"], r=TURB_12VS_SL["r_rms"]))


def turbulence_report():
    print()
    _hr()
    print("6. TURBULENCE AT THE STATION — Dryden RMS rates the autopilot must reject (for `fcs`)")
    _hr()
    say(f"MIL-F-8785C §3.7.2: the station at {pd.H_AGL_STATION:,.0f} m AGL = {H_STATION_FT:,.0f} ft is above the "
        f"{MIL_MED_ALT_FT:,.0f} ft floor of the medium/high-altitude form (isotropic, L {L_DRYDEN:.0f} m), so the "
        f"parent's spectra apply; the low-altitude form (L_w = h, below {MIL_LOW_ALT_FT:,.0f} ft) does not. "
        f"Intensity: the parent's 'moderate' sigma {SIGMA_TURB_MODERATE:.2f} m/s (ASSUMED); rates are linear "
        f"in sigma, so a lower-station band of x{SIGMA_BAND_LOWER_ALT} is one multiplication. Open loop, rigid "
        f"airframe, {N_OMEGA} log-spaced frequencies.")
    print(f"  {'flight point':<40}{'V':>6}{'q_rms':>7}{'p_rms':>7}{'r_rms':>7}{'n_z':>7}{'theta':>7}{'phi':>7}   deg/s, g, deg")
    for lbl, t, Mx in (("26E design cruise (live)", TURB_CRUISE_26E, M_CRUISE_26E),
                       ("26E-LE design cruise", TURB_CRUISE, M_CRUISE),
                       ("26E-LE 1.2 Vs at the station", TURB_12VS_ST, M_12VS_ST),
                       ("26E-LE 1.2 Vs at sea level", TURB_12VS_SL, M_12VS_SL)):
        print(f"  {lbl:<40}{Mx['V']:6.2f}{t['q_rms'] / DEG:7.2f}{t['p_rms'] / DEG:7.2f}{t['r_rms'] / DEG:7.2f}"
              f"{t['n_rms_qs']:7.3f}{dyn26e.base_angle_rms(t, 'q') / DEG:7.2f}{dyn26e.base_angle_rms(t, 'p') / DEG:7.2f}")
    print(f"  {'26E-LE cruise, lower-station band x' + format(SIGMA_BAND_LOWER_ALT, '.2f'):<40}{M_CRUISE['V']:6.2f}"
          f"{SIGMA_BAND_LOWER_ALT * Q_RMS_CRUISE / DEG:7.2f}{SIGMA_BAND_LOWER_ALT * P_RMS_CRUISE / DEG:7.2f}"
          f"{SIGMA_BAND_LOWER_ALT * R_RMS_CRUISE / DEG:7.2f}")
    say(f"q_rms {Q_RMS_CRUISE / DEG:.2f} deg/s against the 26E's {TURB_CRUISE_26E['q_rms'] / DEG:.2f}: the same sigma "
        f"at a lower TAS is a larger gust angle (sigma/V {SIGMA_TURB_MODERATE / V_CRUISE_TAS / DEG:.2f} vs "
        f"{SIGMA_TURB_MODERATE / dyn26e.V_CRUISE_TAS / DEG:.2f} deg) at the same n/alpha ({M_CRUISE['dl']['n_alpha']:.2f} "
        f"g/rad: q is the same at both cruises), and the gust's time scale L/V lengthens. At 1.2 Vs the pitch "
        f"response roughly doubles (q_rms {TURB_12VS_ST['q_rms'] / DEG:.2f} deg/s): the short period and the gust band "
        f"sit closer. The parent's "
        f"gimbal line-of-sight residuals are not computed here: the EW fit has no camera, and what the masts "
        f"point at is the integrator's (D7). The rates are for `fcs` (R-DYN-LE-3).")


# ══════════════════════════════════════════════════ 7. ACTUATION AT THE 26E-LE'S V_D
# PARENT-API FINDING 4: dyn26e.surface_alpha_cases / hinge_cases bind sd26e.V_D,
# sd26e.V_CMAX and sd26e.CG_CASES; rate_requirements binds MODES[0][2]; actuation_power
# binds TURB_CRUISE, M_CRUISE and ACT_PICKS. Rebuilt on dyn26e.hinge_moment (parametrised
# in V), the parent's thin-airfoil sets and geometry (TAF_*, *_GEO, SURFACES), and its
# constants. The 26E's SERVOS are checked, not re-chosen.
CLMAX_TAIL = dyn26e.CLMAX_TAIL


def surface_alpha_cases(V_D_, V_Cmax_, cg_cases):
    """The parent's local-alpha rules at an arbitrary envelope: wing at CLmax;
    tail trim at V_D on every fit + the V_D / V_C gust, capped at cl_max; fin
    gust at V_D / V_Cmax, capped."""
    a_w, a_t = pd26e.wing_lift_slope(), pd26e.tail_lift_slope()
    a_v = dyn26e.fin_lift_slope()
    al_wing = pd26e.CLMAX_3D / a_w
    al_tail_trim = max(abs(sd26e.trim(f, V=V_D_, m=mm)[1]) / a_t for _n, mm, _x, f, _z in cg_cases)
    gust_VD, gust_VC = sd26e.UDE_VD / V_D_, sd26e.UDE_VC / V_Cmax_
    return dict(al_wing=al_wing, al_tail=min(al_tail_trim + gust_VD, CLMAX_TAIL / a_t),
                al_tail_VC=min(al_tail_trim + gust_VC, CLMAX_TAIL / a_t), al_tail_trim=al_tail_trim,
                beta_VC=min(sd26e.UDE_VC / V_Cmax_, CLMAX_TAIL / a_v), beta_VD=min(sd26e.UDE_VD / V_D_, CLMAX_TAIL / a_v))


def hinge_cases(V_D_, V_Cmax_, cg_cases):
    a = surface_alpha_cases(V_D_, V_Cmax_, cg_cases)
    out = []
    for name, geo, taf, dmax, n_srv in dyn26e.SURFACES:
        if name.startswith("aileron"):
            al_D, al_C = a["al_wing"], a["al_wing"]
        elif name.startswith("elevator"):
            al_D, al_C = a["al_tail"], a["al_tail_VC"]
        else:
            al_D, al_C = a["beta_VD"], a["beta_VC"]
        hm_D = dyn26e.hinge_moment(geo, taf, dmax, al_D, V_D_)
        hm_C = dyn26e.hinge_moment(geo, taf, dmax, al_C, V_Cmax_)
        out.append(dict(name=name, geo=geo, taf=taf, dmax=dmax, n_srv=n_srv, hm_VD=hm_D, hm_VC=hm_C,
                        hm=max(hm_D, hm_C), hm_delta_only=dyn26e.hinge_moment(geo, taf, dmax, 0.0, V_D_),
                        governing="V_D" if hm_D >= hm_C else "V_Cmax", alpha_D=al_D, alpha_C=al_C))
    return out


HINGE = hinge_cases(V_D, V_CMAX, CG_CASES)
HINGE_26E = dyn26e.HINGE
HINGE_26E_REBUILT = hinge_cases(sd26e.V_D, sd26e.V_CMAX, sd26e.CG_CASES)   # derivative identity


def rate_requirements(M12):
    """The parent's rule at the 26E-LE's 1.2 Vs SL point: aileron full throw in
    tau_R, elevator in T_sp/4, rudder in T_dr/4."""
    t_roll = 1.0 * M12["lat"]["roll"]["tau"]
    t_sp = 0.25 * M12["long"]["sp"]["period"]
    t_dr = 0.25 * M12["lat"]["dr"]["period"]
    return {"aileron (per side)": (sd26e.DA_MAX / t_roll, t_roll),
            "elevator (one surface)": (sd26e.DE_MAX / t_sp, t_sp),
            "rudder (per fin)": (sd26e.DR_MAX / t_dr, t_dr)}


RATE_REQ = rate_requirements(M_12VS_SL)


def servo_check():
    """The 26E's chosen servo per surface (dyn26e.ACT_PICKS) against the
    26E-LE's hinge moment and rate: margins, not a re-selection; what
    pick_servo would choose is printed beside it."""
    out = []
    for h, p26 in zip(HINGE, dyn26e.ACT_PICKS):
        T_req = h["hm"] / dyn26e.LINKAGE_RATIO * dyn26e.SF_ACTUATOR
        rate_req, t_req = RATE_REQ[h["name"]]
        cls = p26["servo"]
        would = dyn26e.pick_servo(T_req, rate_req * dyn26e.LINKAGE_RATIO)
        out.append(dict(surface=h["name"], hm=h["hm"], hm_26e=p26["hm"], T_req=T_req, T_req_26e=p26["T_req"],
                        rate_req=rate_req, t_req=t_req, servo=cls, n=h["n_srv"],
                        ms_torque=cls[2] / T_req - 1, ms_torque_26e=cls[2] / p26["T_req"] - 1,
                        ms_rate=(60.0 / cls[3]) / (rate_req * dyn26e.LINKAGE_RATIO) - 1,
                        would_pick=would[0] if would else None, same_class=(would == cls)))
    return out


ACT_PICKS = servo_check()
M_SERVOS = sum(p["servo"][1] * p["n"] for p in ACT_PICKS)
N_SERVOS = sum(p["n"] for p in ACT_PICKS)
M_LINKAGES = dyn26e.LINKAGE_MASS_EACH * N_SERVOS
ACTUATION_MASS = M_SERVOS + M_LINKAGES                 # == dyn26e.ACTUATION_MASS: same servos
SERVO_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("servos")][0]
ACTUATION_MASS_DELTA = ACTUATION_MASS - SERVO_ROW[1]  # against layer 1's row
SERVO_MS_MIN = min(p["ms_torque"] for p in ACT_PICKS)
SERVO_MS_MIN_26E = min(p["ms_torque_26e"] for p in ACT_PICKS)


def actuation_power_at(M, turb, picks, hinge, sigma=SIGMA_TURB_MODERATE, f_ap=2.0):
    """The parent's actuation_power() on an explicit flight point, turbulence
    set, servo picks and hinge set (the parent binds its own): idle + the work
    of holding the surfaces against Dryden gusts below the autopilot bandwidth
    f_ap; peak = every servo at its peak draw."""
    ws, V = turb["ws"], turb["V"]
    wc = 2 * math.pi * f_ap
    d, dl = M["dl"], M["dlat"]
    q_cr = d["q"]
    Sw = [dryden_w(w, V, sigma) for w in ws]
    filt = [1 / (1 + (w / wc) ** 2) for w in ws]
    ag2 = dyn26e._integrate(ws, [s * f for s, f in zip(Sw, filt)]) / (V * V)
    agd2 = dyn26e._integrate(ws, [s * f * w * w for s, f, w in zip(Sw, filt, ws)]) / (V * V)
    de_rms = abs(d["Cm_a"] / d["Cm_de"]) * math.sqrt(ag2)
    ded_rms = abs(d["Cm_a"] / d["Cm_de"]) * math.sqrt(agd2)
    Sv, Sp = turb["Sv"], turb["Sp"]
    bg2 = dyn26e._integrate(ws, [s * f for s, f in zip(Sv, filt)])
    bgd2 = dyn26e._integrate(ws, [s * f * w * w for s, f, w in zip(Sv, filt, ws)])
    pg2 = dyn26e._integrate(ws, [s * f for s, f in zip(Sp, filt)])
    pgd2 = dyn26e._integrate(ws, [s * f * w * w for s, f, w in zip(Sp, filt, ws)])
    b2V = B_SPAN / (2 * V)
    da_rms = math.sqrt((dl["Cl_b"] / dl["Cl_da"]) ** 2 * bg2 + (dl["Cl_p"] * b2V / dl["Cl_da"]) ** 2 * pg2)
    dad_rms = math.sqrt((dl["Cl_b"] / dl["Cl_da"]) ** 2 * bgd2 + (dl["Cl_p"] * b2V / dl["Cl_da"]) ** 2 * pgd2)
    dr_rms = abs(dl["Cn_b"] / dl["Cn_dr"]) * math.sqrt(bg2)
    drd_rms = abs(dl["Cn_b"] / dl["Cn_dr"]) * math.sqrt(bgd2)
    rows, P_avg = [], 0.0
    for p, (drms, ddot) in zip(picks, ((da_rms, dad_rms), (de_rms, ded_rms), (dr_rms, drd_rms))):
        h = next(x for x in hinge if x["name"] == p["surface"])
        hm_rms = q_cr * h["geo"]["int_cf2"] * abs(h["taf"]["ch_d"]) * drms
        P_mech = hm_rms * ddot / dyn26e.LINKAGE_RATIO
        P_el = P_mech / dyn26e.ETA_SERVO + p["servo"][5]
        rows.append(dict(surface=p["surface"], d_rms_deg=drms / DEG, ddot_rms_deg=ddot / DEG, hm_rms=hm_rms,
                         P_mech=P_mech, P_el_each=P_el, n=p["n"]))
        P_avg += P_el * p["n"]
    return dict(rows=rows, P_avg=P_avg, P_peak=sum(p["servo"][4] * p["n"] for p in picks),
                P_idle=sum(p["servo"][5] * p["n"] for p in picks), f_ap=f_ap, sigma=sigma)


ACT_POWER = actuation_power_at(M_CRUISE, TURB_CRUISE, ACT_PICKS, HINGE)
ACT_POWER_26E = dyn26e.ACT_POWER
ACT_POWER_26E_REBUILT = actuation_power_at(M_CRUISE_26E, TURB_CRUISE_26E, dyn26e.ACT_PICKS, HINGE_26E)
ACTUATION_P_AVG_W, ACTUATION_P_PEAK_W = ACT_POWER["P_avg"], ACT_POWER["P_peak"]
HOTEL_SERVO_ROW_W = [w for n_, w, s in pd.HOTEL_BASE_ITEMS if n_.startswith("servo quiescent")][0]
V_SERVO_BUS = dyn26e.V_SERVO_BUS


def actuation_report():
    print()
    _hr()
    print(f"7. ACTUATION — hinge moments at the 26E-LE's V_D {V_D:.2f} m/s EAS (26E {sd26e.V_D:.2f}); the 26E's servos CHECKED")
    _hr()
    a = surface_alpha_cases(V_D, V_CMAX, CG_CASES)
    say(f"thin-airfoil plain flap (dyn26e.hinge_moment, Glauert); local alpha: wing at CLmax {a['al_wing'] / DEG:.1f} deg; "
        f"tail trim at V_D on the worst EW fit {a['al_tail_trim'] / DEG:.1f} + gust {sd26e.UDE_VD / V_D / DEG:.1f} -> "
        f"{a['al_tail'] / DEG:.1f} deg (cap cl_max {CLMAX_TAIL}); fin gust at V_Cmax {a['beta_VC'] / DEG:.1f} deg. "
        f"Deflections are layer 2's (sd26e.DA/DE/DR_MAX).")
    print(f"  {'surface':<24}{'HM@V_D':>8}{'HM@V_Cmax':>10}{'DESIGN':>8}{'26E':>8}{'delta':>8}   governing   Nm")
    for h, h26 in zip(HINGE, HINGE_26E):
        print(f"  {h['name']:<24}{h['hm_VD']:8.3f}{h['hm_VC']:10.3f}{h['hm']:8.3f}{h26['hm']:8.3f}{h['hm'] / h26['hm'] - 1:+8.1%}"
              f"   {h['governing']}")
    say(f"the hinge moments scale with q at V_D: ({V_D / sd26e.V_D:.4f})^2 = {(V_D / sd26e.V_D) ** 2:.4f} of the 26E's, "
        f"plus the tail's trim alpha on the EW envelope. Structural: aileron hinge ultimate "
        f"{HINGE[0]['hm'] * sd26e.SF_HINGE:.2f} Nm (SF_HINGE {sd26e.SF_HINGE}) — `lam`.")
    print(f"  SURFACE RATES from the LE modes at 1.2 Vs SL (full throw in tau_R, T_sp/4, T_dr/4):")
    for k, (rate, tt) in RATE_REQ.items():
        print(f"    {k:<24}{rate:7.0f} deg/s ({tt:.3f} s) = {60 / rate:.3f} s/60 deg   (26E {dyn26e.RATE_REQ[k][0]:.0f} deg/s)")
    print(f"  THE 26E'S SERVOS (dyn26e.ACT_PICKS) AT THE 26E-LE'S LOADS — linkage {dyn26e.LINKAGE_RATIO:.1f}:1, factor "
          f"{dyn26e.SF_ACTUATOR}:")
    print(f"  {'surface':<24}{'T_req Nm':>9}{'26E T_req':>10}   servo class (26E's)        {'stall':>6}{'MS T':>7}{'MS T 26E':>9}{'MS rate':>8}{'n':>3}   pick_servo would")
    for p in ACT_PICKS:
        s = p["servo"]
        print(f"  {p['surface']:<24}{p['T_req']:9.3f}{p['T_req_26e']:10.3f}   {s[0]:<27}{s[2]:6.2f}{p['ms_torque']:+7.2f}"
              f"{p['ms_torque_26e']:+9.2f}{p['ms_rate']:+8.2f}{p['n']:3d}   {'same' if p['same_class'] else p['would_pick']}")
    say(f"-> the 26E's servos hold with least torque margin {SERVO_MS_MIN:+.2f} (26E {SERVO_MS_MIN_26E:+.2f}); not "
        f"re-chosen: a common part. ACTUATION {ACTUATION_MASS:.3f} kg = layer 1's row '{SERVO_ROW[0]}' "
        f"{SERVO_ROW[1]:.3f} kg ({ACTUATION_MASS_DELTA:+.3f}; basis '{pd.MASS_BASIS[SERVO_ROW[0]]}'); `mass` composes it.")
    ap = ACT_POWER
    print(f"  ACTUATION POWER (for `sys`): autopilot bandwidth {ap['f_ap']:.1f} Hz (the parent's ASSUMED), moderate "
          f"turbulence at the station, servo eta {dyn26e.ETA_SERVO}")
    print(f"  {'surface':<24}{'d_rms':>7}{'ddot_rms':>9}{'HM_rms':>8}{'P_mech':>8}{'P_el each':>10}   deg, deg/s, Nm, W")
    for r in ap["rows"]:
        print(f"  {r['surface']:<24}{r['d_rms_deg']:7.2f}{r['ddot_rms_deg']:9.1f}{r['hm_rms']:8.4f}{r['P_mech']:8.3f}{r['P_el_each']:10.2f}")
    say(f"average {ACTUATION_P_AVG_W:.1f} W (idle {ap['P_idle']:.1f}; 26E {ACT_POWER_26E['P_avg']:.1f} W), peak "
        f"{ACTUATION_P_PEAK_W:.0f} W = {ACTUATION_P_PEAK_W / V_SERVO_BUS:.1f} A at {V_SERVO_BUS:.0f} V (the BEC sizing "
        f"case); layer 1's hotel row 'servo quiescent + BMS + telemetry' carries {HOTEL_SERVO_ROW_W:.0f} W. "
        f"R-DYN-SERVO-T stands at {pd.T_AMB_MIN:.0f} C (class floor {dyn26e.SERVO_T_MIN_CLASS:.0f} C).")


# ═══════════════════════════════════════════════════ 8. DELTA AGAINST THE 26E
DELTA_ROWS = [
    ("MTOW, kg", MTOW_26E, MTOW, "pd, mass-matched"),
    ("I_xx, kg m^2", INERTIA_26E["Ixx"], I_XX, "swap; pods as point masses"),
    ("I_yy, kg m^2", INERTIA_26E["Iyy"], I_YY, "turret out, tray + module in"),
    ("I_zz, kg m^2", INERTIA_26E["Izz"], I_ZZ, "same; + 2 x sd.I_SLEW"),
    ("I_xz, kg m^2", INERTIA_26E["Ixz"], I_XZ, "nose mass lower, CG aft"),
    ("design CG, % MAC", INERTIA_26E["cg_frac_l1"], INERTIA_FULL["cg_frac_l1"], "pd.CG_CASES[0]"),
    ("cruise V TAS, m/s", dyn26e.V_CRUISE_TAS, V_CRUISE_TAS, "station 1,500 m MSL"),
    ("short period w_n, rad/s", M_CRUISE_26E["long"]["sp"]["wn"], SP_WN, "q, I_yy, CG"),
    ("short period zeta", M_CRUISE_26E["long"]["sp"]["zeta"], SP_ZETA, ""),
    ("CAP, 1/(g s^2)", M_CRUISE_26E["CAP"], CAP_CRUISE, "n/alpha at the station"),
    ("elevator per g, deg/g", DE_PER_G_26E, DE_PER_G, "common tail"),
    ("phugoid zeta", M_CRUISE_26E["long"]["ph"]["zeta"], PH_ZETA, "EW polar C_D"),
    ("dutch roll w_n, rad/s", M_CRUISE_26E["lat"]["dr"]["wn"], DR_WN, "q, I_zz"),
    ("dutch roll zeta", M_CRUISE_26E["lat"]["dr"]["zeta"], DR_ZETA, ""),
    ("roll mode tau_R, s", M_CRUISE_26E["lat"]["roll"]["tau"], ROLL_TAU, "I_xx, q"),
    ("spiral T_double, s", M_CRUISE_26E["lat"]["spiral"]["T2"], SPIRAL_T2, "both divergent"),
    ("turbulence q_rms, deg/s", TURB_CRUISE_26E["q_rms"] / DEG, Q_RMS_CRUISE / DEG, "denser station"),
    ("turbulence p_rms, deg/s", TURB_CRUISE_26E["p_rms"] / DEG, P_RMS_CRUISE / DEG, ""),
    ("turbulence r_rms, deg/s", TURB_CRUISE_26E["r_rms"] / DEG, R_RMS_CRUISE / DEG, ""),
    ("power-on trim step at rail exit, deg", POWER_ON_26E["rail exit, full power"]["dde"], DE_TRIM_POWER_STEP_RAIL, "A-39, EW mass"),
    ("gyroscopic H, N m s", GYRO_26E["H"], GYRO["H"], "cruise rpm"),
    ("slew yaw input, Nm", 0.0, T_SLEW_PAIR, "NEW (sd)"),
    ("slew heading excursion, deg", 0.0, SLEW_CRUISE["psi_peak_deg"], "NEW, open loop"),
    ("aileron hinge moment, Nm", HINGE_26E[0]["hm"], HINGE[0]["hm"], "V_D lower"),
    ("elevator hinge moment, Nm", HINGE_26E[1]["hm"], HINGE[1]["hm"], ""),
    ("rudder hinge moment, Nm", HINGE_26E[2]["hm"], HINGE[2]["hm"], ""),
    ("least servo torque margin", SERVO_MS_MIN_26E, SERVO_MS_MIN, "same servos"),
    ("actuation mass, kg", dyn26e.ACTUATION_MASS, ACTUATION_MASS, "common part"),
    ("actuation power avg, W", ACT_POWER_26E["P_avg"], ACTUATION_P_AVG_W, "station turbulence"),
    ("actuation power peak, W", ACT_POWER_26E["P_peak"], ACTUATION_P_PEAK_W, ""),
]


def delta_report():
    print()
    _hr()
    print("8. DELTA AGAINST THE 26E — 26E live from fischer26e_dyn, 26E-LE from this file, cause")
    _hr()
    print(f"  {'quantity':<38}{'26E (frozen)':>13}{'26E-LE':>11}{'delta':>10}   cause")
    for name, a, b, cause in DELTA_ROWS:
        if "% MAC" in name:
            fa, fb, fd = f"{a:13.2%}", f"{b:11.2%}", f"{b - a:+10.2%}"
        else:
            fa, fb, fd = f"{a:13.3f}", f"{b:11.3f}", f"{b - a:+10.3f}"
        print(f"  {name[:37]:<38}{fa}{fb}{fd}   {cause}")


# ═══════════════════════════════════════ PARENT-API FINDINGS and UPSTREAM FINDINGS
PARENT_API_FINDINGS = [
    ("fischer26e_dyn.inertia_elements(**fit)", "calls pd26e.mass_items(**fit): no rows argument",
     "inertia_elements_rows(rows) rebuilt on _wing_strips/_rod_own/_plate_own/_block_own; the 26E's rows "
     "reproduce INERTIA_FULL to 1e-9 (asserted)"),
    ("fischer26e_dyn.flight_point / long_derivs / lat_derivs", "bind pd26e.drag_polar (turret + Starlink on) "
     "and MU_CR whenever rho != RHO_SL",
     "wrappers call the parent and re-evaluate CD, CD_alpha, CX_u and C_n_r's wing term on pd.drag_polar at "
     "the station's mu; at the 26E's polar/mu they reproduce dyn26e.M_CRUISE (asserted)"),
    ("fischer26e_dyn.modes_at / power_pitch_coupling / power_on_trim / gyroscopic",
     "bind INERTIA_BY_FIT (the 26E's six fits), M_CRUISE and MODES",
     "modes_at_state(V, rho, m, cg, zcg, I) and the three pusher functions rebuilt on the parent's matrices, "
     "slipstream_at_tail and constants; the parent's interfaces (modes_at(V, rho, fit_i, cat), ['dz']) kept for fcs"),
    ("fischer26e_dyn.surface_alpha_cases / hinge_cases / rate_requirements / actuation_power",
     "bind sd26e.V_D, V_CMAX, CG_CASES, MODES[0][2], TURB_CRUISE, ACT_PICKS",
     "hinge_cases(V_D, V_Cmax, cg_cases), rate_requirements(M12), actuation_power_at(M, turb, picks, hinge) "
     "on dyn26e.hinge_moment, SURFACES, dryden_w, _integrate; at the 26E's inputs they reproduce HINGE and "
     "ACT_POWER (asserted)"),
    ("fischer26e_dyn.turbulence_rates / dryden_w / dryden_p", "bind L_DRYDEN (1,750 ft) by default argument",
     "used as-is: the station is inside MIL-F-8785C's medium/high-altitude band (section 6 states the floor)"),
]


def parent_api_report():
    print()
    _hr()
    print("PARENT-API FINDING — what fischer26e_dyn binds internally, and the wrapper rebuilt here")
    _hr()
    for i, (fn, binds, did) in enumerate(PARENT_API_FINDINGS, 1):
        say(f"{i}. {fn}: {binds}.")
        say(f"-> {did}.", indent=5)


# UPSTREAM: the parent's element-CG shift against layer 1's servo-row station carries over
# to the LE statement (same row, same lumped station); the number here is the LE's.
UPSTREAM = [
    dict(file="fischer26e_pd.py (via fischer26ele_pd.MASS_ITEMS row 'servos + linkages')",
         symbol="servo row station x " + f"{SERVO_ROW[2]:.3f} m",
         finding=f"the distributed element CG sits {INERTIA_FULL['cg_shift_mac']:+.2%} MAC from layer 1's row CG on "
                 f"the full EW set (26E: {INERTIA_26E['cg_shift_mac']:+.2%}, the parent's finding); within the "
                 f"parent's {dyn26e.TOL_CG_SHIFT_MAC:.1%} tolerance: {abs(INERTIA_FULL['cg_shift_mac']) <= dyn26e.TOL_CG_SHIFT_MAC}"),
]


def upstream_report():
    print()
    _hr()
    print("UPSTREAM FINDING")
    _hr()
    for i, u in enumerate(UPSTREAM, 1):
        say(f"{i}. {u['file']} — {u['symbol']}: {u['finding']}. Not edited (frozen); `mass` composes it.")
    say("No number in layers 1-2 is contradicted by this file: the static rudder for the slew pair "
        f"({SLEW_CRUISE['dr_hold_deg']:.3f} deg at the station's cruise q) reproduces layer 2's sd.DR_SLEW_PAIR_DEG "
        f"({sd.DR_SLEW_PAIR_DEG:.3f} at sea-level V_C) because the EAS construction carries the same q (asserted).")


# ═══════════════════════════════════════════════════════════ REQUIREMENTS
REQUIREMENTS = [
    ("R-DYN-LE-1", f"Swing test on the built 26E-LE in the full EW set: I_yy and I_zz within 10%, I_xx within 15% of "
                   f"{I_YY:.2f} / {I_ZZ:.2f} / {I_XX:.2f} kg m^2 (I_xz {I_XZ:+.2f}); else sections 2-3 re-run on the "
                   f"measured set. The 26E's swing test (R-DYN-1) does not transfer: the nose mass is different."),
    ("R-DYN-LE-2", f"`fcs` carries SLEW_DISTURBANCE: a {T_SLEW_PAIR:.3f} Nm yaw pulse ({T_RAMP_S * 1000:.0f} ms sin^2 ramps, "
                   f"{OMEGA_SLEW} rad/s) gives {SLEW_CRUISE['psi_peak_deg'] * 60:.2f} arcmin heading open loop at cruise, "
                   f"{SLEW_12VS_SL['psi_peak_deg'] * 60:.2f} at rail exit; acceptance: closed-loop heading excursion <= "
                   f"{2 * SLEW_12VS_SL['psi_peak_deg'] * 60:.1f} arcmin and rudder <= {10 * SLEW_12VS_SL['dr_hold_deg']:.2f} deg "
                   f"per slew at every point, measured by a slew-reaction test on the airframe (rate table)."),
    ("R-DYN-LE-3", f"`fcs` yaw damper and attitude hold at the station: open-loop dutch roll zeta {DR_ZETA:.3f} (lowest "
                   f"{DR_ZETA_MIN:.3f} over fits/points), spiral T_double {SPIRAL_T2:.1f} s; acceptance: closed-loop dutch "
                   f"roll zeta >= {MIL_DR['B'][0][0]:.2f}, no bank divergence in 60 s hands-off, and RMS attitude in "
                   f"moderate turbulence (q_rms {Q_RMS_CRUISE / DEG:.2f}, p_rms {P_RMS_CRUISE / DEG:.2f}, r_rms "
                   f"{R_RMS_CRUISE / DEG:.2f} deg/s open loop) below the open-loop {THETA_RMS_CRUISE / DEG:.2f} / "
                   f"{PHI_RMS_CRUISE / DEG:.2f} deg by >= 10 dB."),
    ("R-DYN-LE-4", f"Power-on/off trim test at rail-exit speed, EW fit: trim change < {DE_POWER_BUDGET_DEG:.0f} deg of elevator "
                   f"(predicted {DE_POWER_PREDICTED:.2f} deg: thrust line {DE_THRUST_WORST:.2f} worst fit + slipstream "
                   f"upper bound {abs(DE_TRIM_POWER_STEP_RAIL):.2f}, eta_t on {ETA_TAIL_POWER_ON_RAIL:.2f}) — the prediction is "
                   f"{'OUTSIDE' if DE_POWER_PREDICTED >= DE_POWER_BUDGET_DEG else 'inside'} the budget, as the 26E's was "
                   f"({dyn26e.DE_TRIM_POWER_STEP_RAIL + max(abs(dyn26e.power_pitch_coupling(i)['full power']['de_deg']) for i in range(len(dyn26e.FIT_KW))):.2f} deg); "
                   f"the slipstream term is a no-mixing upper bound and the test decides; `fcs` carries the step either way."),
    ("R-DYN-LE-5", f"The 26E's servos are common parts: each holds >= {dyn26e.SF_ACTUATOR:.1f} x its 26E-LE design hinge "
                   f"moment (aileron {HINGE[0]['hm']:.2f}, elevator {HINGE[1]['hm']:.2f}, rudder {HINGE[2]['hm']:.2f} Nm; least "
                   f"margin {SERVO_MS_MIN:+.2f}) and reaches 60 deg in <= 1.5 x its class time at {pd.T_AMB_MIN:.0f} C after a "
                   f"2 h soak (R-DYN-SERVO-T); actuation {ACTUATION_MASS:.3f} kg, {ACTUATION_P_AVG_W:.1f} W avg / "
                   f"{ACTUATION_P_PEAK_W:.0f} W peak to `sys`."),
    ("R-DYN-LE-6", f"Aileron hinge moment measured on the built wing at the 26E-LE's V_D {V_D:.2f} m/s EAS: "
                   f"{dyn26e.CH_VISCOUS_BAND[0]:.0%}-100% of {HINGE[0]['hm']:.2f} Nm (the 26E's R-DYN-HM-1 at the new V_D)."),
    ("R-DYN-LE-7", f"C_n_beta {CN_BETA:.4f} and C_l_beta {CL_BETA:.4f} identified in flight at 1.2 Vs and V_C at the EW fit "
                   f"to 25% (the 26E's R-DYN-2 on the derivative; the fins, pod and wing are common, the CG is not)."),
]


def requirements_report():
    print()
    _hr()
    print("REQUIREMENTS ISSUED BY THIS MODULE (R-DYN-LE-n) — each with its acceptance number")
    _hr()
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<12}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 14 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)
    say("The 26E's R-DYN-3 (yaw damper), R-DYN-5 (dihedral or bank hold) and R-DYN-SERVO-T stand on the common "
        "parts; R-DYN-GIM-1/-2 (the turret's stabilisation) are RETIRED with the turret and have no EW successor "
        "here (D7).")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_dyn selfcheck {n}: {msg}")

    tol = 1e-9
    # 1. nothing retyped; MTOW bound
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    ok(I_SLEW == sd.I_SLEW and T_SLEW == sd.T_SLEW and V_D == sd.V_D, "layer-2 symbols imported, not retyped")
    # 2. DERIVATIVE IDENTITY: the 26E's rows through this file's dispatch = the parent's tensor
    for k in ("Ixx", "Iyy", "Izz", "Ixz", "x_cg", "z_cg"):
        ok(abs(INERTIA_26E_REBUILT[k] - INERTIA_26E[k]) < tol, f"inertia rebuild differs from the parent on {k}")
    ok(INERTIA_26E_REBUILT["n_elements"] == INERTIA_26E["n_elements"], "element count differs from the parent")
    # ... and the 26E's state through the wrappers = the parent's cruise modes
    R, P = M_CRUISE_26E_REBUILT, M_CRUISE_26E
    for k in ("CD", "CD_a", "CX_u", "Cm_a", "CL_a", "Cm_q"):
        ok(abs(R["dl"][k] - P["dl"][k]) < 1e-12, f"long_derivs wrapper differs from the parent on {k}")
    for k in ("Cn_r", "Cn_b", "Cl_b", "Cl_p"):
        ok(abs(R["dlat"][k] - P["dlat"][k]) < 1e-12, f"lat_derivs wrapper differs from the parent on {k}")
    ok(abs(R["long"]["sp"]["wn"] - P["long"]["sp"]["wn"]) < 1e-9 and abs(R["lat"]["dr"]["wn"] - P["lat"]["dr"]["wn"]) < 1e-9,
       "the 26E's modes are not reproduced")
    ok(abs(R["lat"]["spiral"]["T2"] - P["lat"]["spiral"]["T2"]) < 1e-6 and abs(R["CAP"] - P["CAP"]) < 1e-9,
       "the 26E's spiral / CAP are not reproduced")
    for h, h26 in zip(HINGE_26E_REBUILT, HINGE_26E):
        ok(abs(h["hm"] - h26["hm"]) < tol, f"hinge rebuild differs from the parent on {h['name']}")
    ok(abs(ACT_POWER_26E_REBUILT["P_avg"] - ACT_POWER_26E["P_avg"]) < tol, "actuation power rebuild differs from the parent")
    # 3. inertia: sums, symmetry, triangle inequalities, limiting cases, signs of the deltas
    t = INERTIA_FULL
    ok(abs(t["m"] - MTOW) < tol, "the elements do not sum to MTOW")
    ok(abs(t["x_cg_l1"] - pd.X_CG) < tol and abs(t["z_cg_l1"] - pd.Z_CG) < tol, "layer 1's CG not carried through")
    ok(abs(t["y_cg"]) < 1e-12 and abs(t["Ixy"]) < 1e-9 and abs(t["Iyz"]) < 1e-9, "lateral symmetry")
    for name, tt in INERTIA_BY_FIT:
        ok(tt["Ixx"] > 0 and tt["Iyy"] > 0 and tt["Izz"] > 0, f"inertias positive ({name})")
        ok(tt["Ixx"] + tt["Iyy"] >= tt["Izz"] - tol and tt["Iyy"] + tt["Izz"] >= tt["Ixx"] - tol
           and tt["Ixx"] + tt["Izz"] >= tt["Iyy"] - tol, f"triangle inequality ({name})")
        ok(abs(tt["Ixz"]) < math.sqrt(tt["Ixx"] * tt["Izz"]), f"|I_xz| < sqrt(I_xx I_zz) ({name})")
        ok(abs(tt["cg_shift_mac"]) < 0.06, f"element CG within 6% MAC of the row CG ({name})")
    ok(INERTIA_BY_FIT[1][1]["Ixx"] < INERTIA_BY_FIT[0][1]["Ixx"], "removing the masts lowers I_xx")
    ok(inertia_tensor_rows(pd.MASS_ITEMS, 0.0)["Izz"] < I_ZZ and abs(I_ZZ - inertia_tensor_rows(pd.MASS_ITEMS, 0.0)["Izz"]
                                                                  - 2 * I_SLEW) < tol, "pod slew inertia adds 2 x I_SLEW to I_zz")
    ok(dyn26e._block_own(1.0, 0.0, 0.0, 0.0) == (0.0, 0.0, 0.0), "zero-size block has no own inertia")
    ok(abs(sum(e[1] for e in t["els"] if e[0].startswith("forward pack")) - pd.NOSE_MODULE["m"]) < tol, "the module's mass")
    # 4. derivative signs and the static-margin identity on the LE
    d, dl = M_CRUISE["dl"], M_CRUISE["dlat"]
    ok(d["CL_a"] > 0 and d["Cm_a"] < 0 and d["Cm_q"] < 0 and d["Cm_de"] < 0 and d["CX_u"] < 0, "longitudinal signs")
    ok(abs(d["Cm_a"] + pd26e.wing_lift_slope() * (X_NP - d["cg"])) < 1e-12, "C_m_alpha IS layer 1's static margin x a_w")
    ok(dl["Cn_b"] > 0 and dl["Cl_b"] < 0 and dl["Cy_b"] < 0 and dl["Cl_p"] < 0 and dl["Cn_r"] < 0, "lateral signs")
    ok(dl["Cl_r"] > 0 and dl["Cn_p"] < 0 and dl["Cn_dr"] > 0 and dl["Cl_da"] > 0 and dl["Cn_da"] < 0, "control signs")
    cd0_le, k_le, _e, _p = pd.drag_polar(V_CRUISE_TAS, RHO_ST, MU_ST)
    ok(abs(d["CD"] - (cd0_le + k_le * d["CL"] ** 2)) < 1e-12, "the derivatives fly layer 1's EW polar")
    ok(d["CD"] < dyn26e.long_derivs(V_CRUISE_TAS, RHO_ST, d["cg"], MTOW)["CD"], "the EW polar is cleaner than the parent's")
    ok(DE_PER_G < 0 and DE_PER_G_26E < 0, "elevator per g is up-elevator")
    ok(M_LE_AT_26E_AFT["long"]["sp"]["wn"] < M_LE_AT_26E_CG["long"]["sp"]["wn"] < SP_WN or CG_FULL > CG_FULL_26E,
       "a forward CG raises the short-period frequency")
    ok(abs(M_LE_AT_26E_AFT["de_per_g"]) < abs(DE_PER_G), "a forward CG needs more elevator per g")
    # 5. modes: residuals, trace, closed forms
    for i in range(len(FIT_KW)):
        for j in range(3):
            M = MODES[i][j]
            for z in M["eig_long"]:
                ok(abs(dyn26e.det_complex(M["A"], z)) < 1e-6 * max(1.0, abs(z) ** 4), "longitudinal eigenvalue residual")
            for z in M["eig_lat"]:
                ok(abs(dyn26e.det_complex(M["Al"], z)) < 1e-6 * max(1.0, abs(z) ** 4), "lateral eigenvalue residual")
            ok(abs(sum(M["eig_long"]).real - dyn26e.trace(M["A"])) < 1e-6, "sum of eigenvalues = trace (long)")
            ok(abs(sum(M["eig_lat"]).real - dyn26e.trace(M["Al"])) < 1e-6, "sum of eigenvalues = trace (lat)")
            ok("sp" in M["long"] and M["long"]["sp"]["stable"], "short period exists and is stable")
            ok("dr" in M["lat"] and "roll" in M["lat"] and "spiral" in M["lat"], "lateral modes exist")
    M = M_CRUISE
    ok(abs(M["long"]["sp"]["wn"] / M["sp_approx"][0] - 1) < 0.05, "short-period frequency within 5% of the closed form")
    ok(abs(M["long"]["sp"]["zeta"] / M["sp_approx"][1] - 1) < 0.10, "short-period damping within 10% of the closed form")
    ok(abs(M["long"]["ph"]["wn"] / M["ph_approx"][0] - 1) < 0.25, "phugoid within 25% of Lanchester")
    ok(abs(M["lat"]["dr"]["wn"] / M["dr_approx"][0] - 1) < 0.25, "dutch roll within 25% of its closed form")
    ok(abs(M["lat"]["roll"]["tau"] * M["dimlat"]["Lp_p"] + 1) < 0.30, "roll mode near -1/L_p")
    ok(M_CRUISE_TRIMDRAG["long"]["ph"]["zeta"] > PH_ZETA, "trim drag damps the phugoid")
    ok(SP_WN > M_CRUISE_26E["long"]["sp"]["wn"] * 0.8 and SP_WN < M_CRUISE_26E["long"]["sp"]["wn"] * 1.25,
       "the LE short period is within 25% of the 26E's (same tail, similar q)")
    # 6. pusher: limits
    pc = PITCH_COUPLING[0]
    ok(abs(pc["full power"]["Cm"]) > abs(pc["cruise thrust"]["Cm"]) and pc["dCm_a_prop"] < 0, "thrust coupling and prop sign")
    s1 = POWER_ON["rail exit, full power"]["ss"]
    ok(abs(2 * RHO_SL * math.pi * (pd26e.PROP_D / 2) ** 2 * s1["V"] ** 2 * s1["a"] * (1 + s1["a"]) - s1["T"]) < 1e-6 * s1["T"],
       "momentum theory reproduces the thrust")
    ok(s1["eta_on"] >= ETA_TAIL, "the wake only adds q at the tail")
    ok(abs(pd26e.ETA_TAIL - ETA_TAIL) < 1e-15, "pd26e.ETA_TAIL restored after the power-on trim")
    ok(GYRO["H"] > 0 and GYRO["rpm"] >= 1500.0, "gyroscopic momentum sane")
    # 7. slew: momentum bookkeeping, linearity, zero input
    ws_ = [i * T_RAMP_S / 2000 for i in range(2000)]
    imp = sum(-slew_torque(w_, T_SLEW) for w_ in ws_) * (T_RAMP_S / 2000)
    ok(abs(imp - H_SLEW) / H_SLEW < 1e-3, "the sin^2 ramp delivers exactly sd.H_SLEW of angular momentum")
    ok(abs(SLEW_CRUISE_X2["psi_peak_deg"] / SLEW_CRUISE["psi_peak_deg"] - 2) < 1e-6, "the slew response is linear in torque")
    ok(abs(SLEW_CRUISE_ONE["psi_peak_deg"] * pd26e.MAST_GIMBAL_N / SLEW_CRUISE["psi_peak_deg"] - 1) < 1e-6, "one gimbal = half the pair")
    z0 = lateral_response(M_CRUISE, lambda t_: 0.0, t_end=0.5)
    ok(z0["psi"] == 0.0 and z0["beta"] == 0.0, "no torque, no response")
    ok(SLEW_12VS_SL["dr_hold_deg"] > SLEW_CRUISE["dr_hold_deg"], "less q, more rudder to hold the same torque")
    ok(abs(SLEW_CRUISE["dr_hold_deg"] * (M_CRUISE["dl"]["q"] / sd.Q_VC) / sd.DR_SLEW_PAIR_DEG - 1) < 1e-9,
       "the static rudder is layer 2's construction, scaled by q")
    ok(SLEW_CRUISE["psi_peak_deg"] < 1.0 and SLEW_CRUISE["dr_hold_deg"] < 1.0, "the slew is a small disturbance (said in the text)")
    # 8. turbulence
    ok(H_STATION_FT > MIL_MED_ALT_FT, "the station is inside the medium/high-altitude Dryden band (else re-form)")
    t0 = dyn26e.turbulence_rates(M_CRUISE, 0.0)
    ok(t0["q_rms"] == 0.0 and t0["p_rms"] == 0.0, "no turbulence, no rates")
    t2 = dyn26e.turbulence_rates(M_CRUISE, 2 * SIGMA_TURB_MODERATE)
    ok(abs(t2["q_rms"] / Q_RMS_CRUISE - 2) < tol, "rates linear in sigma")
    ok(Q_RMS_CRUISE > 0 and P_RMS_CRUISE > 0 and R_RMS_CRUISE > 0, "rates positive")
    # 9. actuation
    ok(all(h["hm"] < h26["hm"] for h, h26 in zip(HINGE, HINGE_26E)), "lower V_D, lower hinge moments")
    ok(abs(dyn26e.hinge_moment(dyn26e.AIL_GEO, dyn26e.TAF_AIL, 10.0, 0.1, 2 * V_D) /
           dyn26e.hinge_moment(dyn26e.AIL_GEO, dyn26e.TAF_AIL, 10.0, 0.1, V_D) - 4) < 1e-12, "hinge moment scales with V^2")
    ok(all(p["ms_torque"] >= 0 and p["ms_rate"] >= 0 for p in ACT_PICKS), "the 26E's servos cover the LE loads")
    ok(SERVO_MS_MIN > SERVO_MS_MIN_26E, "more servo margin on the lighter V_D")
    ok(abs(ACTUATION_MASS - dyn26e.ACTUATION_MASS) < tol, "same servos, same actuation mass")
    ok(abs(ACTUATION_MASS_DELTA - (dyn26e.ACTUATION_MASS - SERVO_ROW[1])) < tol, "the mass delta is against layer 1's row")
    ok(ACTUATION_P_PEAK_W > ACTUATION_P_AVG_W > ACT_POWER["P_idle"] > 0, "actuation power ordering")
    # 10. bookkeeping
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(all(any(ch.isdigit() for ch in txt) for _r, txt in REQUIREMENTS), "every requirement carries a number")
    ok(len(ASSUMPTIONS) >= 6 and len(PARENT_API_FINDINGS) >= 4, "assumptions and findings listed")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"forward pack module as a {NOSE_MODULE_BLOCK[0] * 1000:.0f} x {NOSE_MODULE_BLOCK[1] * 1000:.0f} x "
     f"{NOSE_MODULE_BLOCK[2] * 1000:.0f} mm block, closure panel a {R_PANEL * 2000:.0f} mm disc, cluster harness a "
     f"{L_HARNESS_DELTA:.2f} m rod, SDR core and pack mounting as points",
     "the own-inertia rules for the swap's rows; `loft` and the swing test (R-DYN-LE-1) replace them"),
    ("the parent's element rules for the common rows (chord-proportional wing, booms at Z_WING, fins on Z_TAIL, "
     "pod shell, pack block, servo stations)", "inherited; the parent's R-DYN-1 swing test replaces them"),
    (f"slew duty: a {SLEW_ANGLE_DEG:.0f} deg reposition at {OMEGA_SLEW} rad/s with sin^2 torque ramps of "
     f"{T_RAMP_S * 1000:.0f} ms (layer 2's ramp), open loop for {T_SIM_S:.0f} s",
     "a mechanical duty cycle for the disturbance, not a steering law; the gimbal's controller sets the real profile"),
    (f"turbulence intensity: the parent's 'moderate' sigma {SIGMA_TURB_MODERATE:.2f} m/s at the station, with a "
     f"x{SIGMA_BAND_LOWER_ALT} lower-altitude band", "MIL-F-8785C fig. 7 gives a larger sigma nearer the ground at the same exceedance; `fcs` picks"),
    (f"the parent's handbook factors (K_WB_CMQ {dyn26e.K_WB_CMQ}, K2K1 {dyn26e.K2K1_MUNK}, POD_VOL_FILL "
     f"{dyn26e.POD_VOL_FILL}, K_ADVERSE_YAW {dyn26e.K_ADVERSE_YAW}, TAU_E {dyn26e.TAU_E}, TAU_R {dyn26e.TAU_R}, "
     f"CX_U_POWER {dyn26e.CX_U_POWER:.0f})", "inherited unchanged; R-DYN-LE-7 identifies the lateral ones in flight"),
    (f"the parent's actuation constants (linkage {dyn26e.LINKAGE_RATIO:.1f}:1, SF {dyn26e.SF_ACTUATOR}, eta "
     f"{dyn26e.ETA_SERVO}, class table, autopilot {ACT_POWER['f_ap']:.0f} Hz, bus {V_SERVO_BUS:.0f} V)",
     "inherited; the servos are the 26E's and are checked, not re-chosen"),
    (f"the parent's pusher constants (Z_THRUST {Z_THRUST} m, CN_ALPHA_PROP {dyn26e.CN_ALPHA_PROP}, bell "
     f"{dyn26e.MOTOR_BELL_FRAC} x {dyn26e.MOTOR_BELL_R} m) and pd26e.prop_rpm_at's advance ratio",
     "inherited; `prop` and `install` own the disc and the motor"),
    (f"power-on trim budget {DE_POWER_BUDGET_DEG:.0f} deg (the parent's R-DYN-4 decision)", "inherited as R-DYN-LE-4"),
]


def main():
    inertia_report()
    derivatives_report()
    modes_report()
    pusher_report()
    slew_report()
    turbulence_report()
    actuation_report()
    delta_report()
    parent_api_report()
    upstream_report()
    requirements_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    print()
    _hr()
    print("NOT IN THIS MODULE — the next ones")
    _hr()
    for x in ("the closed loops on these plants, the notch on the wing mode, the slew rejection (fcs)",
              "the composed statement with this file's inertia rows and the 26E's servos (mass)",
              "the flutter of the frozen wing at the new V_D with the pods as point masses (flutter)",
              "the servo bus and the actuation power in the electrical load (sys)",
              "anything the gimbals point at, how well, or when (the integrator's — D7)"):
        say("- " + x)


if __name__ == "__main__":
    main()
