#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — AEROELASTICITY AND FATIGUE OF THE FROZEN FRAME AT THE EW FIT, LAYER 3 (`flutter`)
===================================================================================================

Layer 3 of the Fischer 26E-LE package, module `flutter`. The wing, its box, the tail and
the two booms are the Fischer 26E's — laid by `fischer26e_lam`, modelled by
`fischer26e_flutter` (revision 3, frozen 2026-09-29) — and nothing structural is changed
by the EW payload swap that layers 1–2 (`fischer26ele_pd.py`, `fischer26ele_sd.py`)
closed at 61.41 kg. What changes is what the structure is asked to do: a lower V_D (a
slower derived cruise at 1,000 m AGL), a lighter aircraft pulling more gust g on the same
wing, a workshop fit with the mast pods removed, a longer station leg in the gust
spectrum, a new launch load path through the forward tray in the nose, and a nose mass
that changed. This file calls the parent's finite-element, p-k and Miner machinery at
those numbers and says what moves and what does not.

WHAT THIS IS
------------
The derivative's aeroelastic and fatigue layer (PDR level). It carries:
  * the frozen wing's flutter determinant (the parent's `WING_MODEL`, re-derived here by
    the same assembly and asserted identical) against the 26E-LE's requirement
    `sd.V_FLUT_REQ` = 1.2 x the NEW V_D; the margin and the skin-restraint band;
  * the masts-removed fit — the pod point mass off the wing — which the parent never
    modelled: its modes, its flutter speed, its first-bending band;
  * divergence and aileron reversal of the frozen box at the new q(V_D) and q(V_C);
  * the tip deflection at the 26E-LE's LIMIT load on the governing EW case (layer 2's
    `sd.WING_GOV`, the masts-off fit), integrated on the parent's full box — the
    proof-test prediction `mfg` writes into the ATP, with the first-article band;
  * the tail on the booms: the parent's model re-swept against the new requirement, the
    tube-shear-modulus closure re-solved for it, and the statement — with the number —
    that the nose mass change does not reach the tail-on-booms modes;
  * Miner fatigue on the 26E-LE's sortie: the shoe path at `sd.P_SHOE_ULT_LE`, the NEW
    forward-tray launch path (`sd.P_TRAY_LAUNCH`, R-SD-LE-6) on a stated S-N for the
    hanger laminate and bolts, the gust spectrum at the new V_C and the new mass over
    the LONGER station leg, with the sortie rate `pd.FLEET` implies;
  * GVT bands, `F1_BAND` and the tail-on-booms mode for `fcs`; R-FLUT-LE-n; the DELTA
    AGAINST THE 26E row by row.

WHAT THIS IS NOT
----------------
Not a new box, laminate, boom or tail (`lam` owns the laminate and it is the 26E's;
this file imports the parent's section properties and never retypes them). Not a
whirl-flutter or T-function control-surface analysis (the parent's requirements on
those stand). Not the payload's radiating performance in any form (D7): the mast pods
enter as mass, station and inertia only. Not a substantiation: nothing has been GVT'd,
proof-loaded or flown.

METHOD AND SOURCES
------------------
Every physics function is `fischer26e_flutter`'s: `bending_fe`, `torsion_fe`,
`modes_from`, `section`, `ModalFlutterModel` (Theodorsen by Jones' C(k), strip theory,
p-k determinant iteration), `divergence_q`, `roll_effectiveness`, `tail_flutter_model`,
`TAIL_MODEL.flutter_speed`, `G_tube_to_close`, `laminate_cycles`, `bolt_cycles`, the
Press–Steiner gust shape. Where the parent binds a 26E constant inside a function with
no parameter for it — `wing_modes()`/`wing_flutter_model()` bind `point_masses()`
(the pod is not optional), `tip_deflection_box()` binds `sd26e.spanwise_loads`'
defaults (26E MTOW, pod hung), `miner()` binds module-level per-g stresses, the
station time and V_C — the smallest wrapper is rebuilt from the parent's own helpers
and recorded under PARENT-API FINDING; each wrapper reproduces the parent's published
figure at the parent's inputs (asserted in selfcheck). Loads are layer 2's
(`sd.wing_loads`, `sd.WING_GOV`, `sd.P_TAIL_ULT_LE`, `sd.P_SHOE_ULT_LE`,
`sd.P_TRAY_LAUNCH`); the sortie is layer 1's (`pd.T_ONSTATION`, `pd.FLEET`). Anything
assumed rather than derived or cited is marked ASSUMED and listed at the end.
"""
import math

import fischer26e_pd as pd26e           # layer 0: the frozen LE frame
import fischer26e_sd as sd26e           # layer 0: the frozen frame's loads and joints
import fischer26e_flutter as flutter26e # layer 0: the parent — FE, p-k, fatigue
import fischer26ele_pd as pd            # layer 1: the EW fit, closed
import fischer26ele_sd as sd            # layer 2: the EW fit's loads, V_D, joints

# ──────────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
MTOW = pd.MTOW                              # asserted == pd.MTOW in selfcheck
MTOW_26E = pd26e.MTOW
B = pd26e.B_SPAN
MAC = pd26e.MAC
SF_ULT = sd.SF_ULT
V_D = sd.V_D                                # the 26E-LE's V_D, EAS
V_D_26E = sd26e.V_D
V_CRUISE = sd.V_CRUISE                      # EAS
V_CMAX = sd.V_CMAX
V_FLUT_REQ = sd.V_FLUT_REQ                  # 1.2 x the new V_D (R-SD-LE-12)
V_FLUT_REQ_26E = flutter26e.V_FLUT_REQ      # the parent's, live
FLUTTER_SPEED_FACTOR = sd.FLUTTER_SPEED_FACTOR
N_LIMIT_POS = sd.N_LIMIT_POS
E_SKIN_HI, E_SKIN_LO = flutter26e.E_SKIN_HI, flutter26e.E_SKIN_LO
SKIN_LABELS = flutter26e.SKIN_LABELS
E_SCATTER = flutter26e.E_SCATTER
GVT_TOL = flutter26e.GVT_TOL
PA_PER_GPA = flutter26e.PA_PER_GPA
X_EA_FRAC = flutter26e.X_EA_FRAC
NODES = flutter26e.NODES
Y_PYLON = sd.Y_PYLON
M_PYLON = sd.M_PYLON                        # the pod the parent hangs: pd26e.MAST_GIMBAL_MASS
Z_PYLON = flutter26e.Z_MAST_GIMBAL
# sweep ceilings as the parent's own ratios to ITS V_D, applied to the new one
SWEEP_FACTOR_WING = flutter26e.V_SWEEP_MAX / flutter26e.V_D
SWEEP_FACTOR_TAIL = flutter26e.V_SWEEP_TAIL_BAND / flutter26e.V_D
V_SWEEP_MAX = SWEEP_FACTOR_WING * V_D
V_SWEEP_TAIL = SWEEP_FACTOR_TAIL * V_D
DV_WING = 2.5           # m/s — the parent's wing sweep step (flutter26e main-level call) — CITED
DV_TAIL = 1.0           # m/s — the parent's tail sweep step — CITED

W = pd.W
_hr = sd._hr
say = sd.say


# ─────────────────────────────────────── 1. the wing: the pods, on and off
# The parent hangs the mast gimbal inside point_masses(); wing_modes()/
# wing_flutter_model() have only an all-or-nothing `with_points`. The EW fit flies the
# SAME pods at the SAME station (sd.Y_PYLON, sd.M_PYLON), so the full-set case is the
# parent's — asserted. The masts-removed fit needs the pod off and everything else on:
# rebuilt here from the parent's own FE helpers (PARENT-API FINDING 1).
def point_masses_le(masts=True):
    """The parent's point list with the mast-gimbal pod kept or removed; the servo
    and `lam`'s structural points (root pads, pylon hardpoint, aileron ribs) stay."""
    pts = flutter26e.point_masses()
    if masts:
        return pts
    return [p for p in pts if not (abs(p[1] - M_PYLON) < 1e-12 and abs(p[3] - Z_PYLON) < 1e-12)]


def wing_modes_le(pts, skin_E=E_SKIN_HI, gj_scale=1.0, n_bend=3, n_tors=2):
    """flutter26e.wing_modes() with an explicit point list: the parent's section
    properties, Hermite/linear FE, Jacobi solver, unit-tip normalisation."""
    nodes = NODES
    sec = flutter26e.section
    EI_of = lambda y: sec(y, skin_E=skin_E)["EI"]
    m_of = lambda y: sec(y, skin_E=skin_E)["m"]
    GJ_of = lambda y: gj_scale * sec(y, skin_E=skin_E)["GJ"]
    I_of = lambda y: sec(y, skin_E=skin_E)["I_ea"]
    Kb, Mb, keepb = flutter26e.bending_fe(nodes, EI_of, m_of, points=[(y, kg) for y, kg, _, _ in pts])
    ptI = [(y, kg * (((xf - X_EA_FRAC) * flutter26e.chord(y)) ** 2 + z ** 2)) for y, kg, xf, z in pts]
    Kt, Mt, keept = flutter26e.torsion_fe(nodes, GJ_of, I_of, points=ptI)
    bend = []
    for f, phi, gm in flutter26e.modes_from(Kb, Mb, n_bend):
        full = [0.0] * (2 * len(nodes))
        for i, g in enumerate(keepb):
            full[g] = phi[i]
        w = [full[2 * k] for k in range(len(nodes))]
        tip = w[-1] if abs(w[-1]) > 1e-12 else 1.0
        bend.append(dict(f=f, shape=[x / tip for x in w], gm=gm / tip ** 2, kind="bending"))
    tors = []
    for f, psi, gm in flutter26e.modes_from(Kt, Mt, n_tors):
        full = [0.0] * len(nodes)
        for i, g in enumerate(keept):
            full[g] = psi[i]
        tip = full[-1] if abs(full[-1]) > 1e-12 else 1.0
        tors.append(dict(f=f, shape=[x / tip for x in full], gm=gm / tip ** 2, kind="torsion"))
    return bend, tors


def wing_flutter_model_le(pts, skin_E=E_SKIN_HI, gj_scale=1.0, n_bend=2, n_tors=2):
    """flutter26e.wing_flutter_model() with an explicit point list: the same
    generalised mass (FE diagonal + CG-offset coupling incl. the points), the same
    strip aerodynamics about the elastic axis."""
    bend, tors = wing_modes_le(pts, skin_E=skin_E, gj_scale=gj_scale, n_bend=n_bend, n_tors=n_tors)
    nodes = NODES
    zero = [0.0] * len(nodes)
    mlist = [dict(phi=md["shape"], psi=zero, f=md["f"], kind="bending") for md in bend[:n_bend]]
    mlist += [dict(phi=zero, psi=md["shape"], f=md["f"], kind="torsion") for md in tors[:n_tors]]
    n = len(mlist)
    M, K = flutter26e.zeros(n), flutter26e.zeros(n)
    secs = [flutter26e.section(y, skin_E=skin_E) for y in nodes]
    for i, md in enumerate(mlist):
        gm = bend[i]["gm"] if i < n_bend else tors[i - n_bend]["gm"]
        M[i][i] = gm
        K[i][i] = gm * (2 * math.pi * md["f"]) ** 2
    for i in range(n_bend):
        for j in range(n_bend, n):
            phi, psi = mlist[i]["phi"], mlist[j]["psi"]
            val = flutter26e.trapz(nodes, [-s_["m"] * (s_["x_cg"] - X_EA_FRAC) * s_["c"] * phi[m_] * psi[m_]
                                           for m_, s_ in enumerate(secs)])
            for y, kg, xf, z in pts:
                k = min(range(len(nodes)), key=lambda q_: abs(nodes[q_] - y))
                val += -kg * (xf - X_EA_FRAC) * flutter26e.chord(y) * phi[k] * psi[k]
            M[i][j] = M[j][i] = val
    return flutter26e.ModalFlutterModel(nodes, mlist, M, K, lambda y: 0.5 * flutter26e.chord(y),
                                        lambda y: 2 * X_EA_FRAC - 1.0,
                                        slope_ratio=pd26e.wing_lift_slope() / (2 * math.pi),
                                        label="wing, masts off")


PTS_FULL = point_masses_le(True)
PTS_NOMAST = point_masses_le(False)
X_POD_FRAC = [p for p in PTS_FULL if p not in PTS_NOMAST][0][2]    # the pod's chordwise station, x/c
# the full EW set IS the parent's wing: modes and flutter read live from it
MODES_FULL_HI, MODES_FULL_LO = flutter26e.MODES_HI, flutter26e.MODES_LO
F1_BEND_HI, F1_BEND_LO, F1_BEND = flutter26e.F1_BEND_HI, flutter26e.F1_BEND_LO, flutter26e.F1_BEND
F1_TORS = flutter26e.F1_TORS
F1_BAND = (F1_BEND_LO, F1_BEND_HI)          # EXPORT (26ELE-NOT-IN-SCOPE §2.4): first wing bending, Hz
V_FLUT_WING = flutter26e.V_FLUT_WING        # m/s EAS — the frozen wing's, same pods
F_FLUT_WING = flutter26e.F_FLUT_WING
K_FLUT_WING = flutter26e.K_FLUT_WING
V_FLUT_WING_LO = flutter26e.V_FLUT_WING_LO
# the derivative identity: the wrapper at the parent's point list rebuilds the parent's model
MODEL_FULL_CHECK = wing_flutter_model_le(PTS_FULL)
MODES_NOMAST_HI = wing_modes_le(PTS_NOMAST, skin_E=E_SKIN_HI)
MODES_NOMAST_LO = wing_modes_le(PTS_NOMAST, skin_E=E_SKIN_LO)
F1_BEND_NOMAST_HI = MODES_NOMAST_HI[0][0]["f"]
F1_BEND_NOMAST_LO = MODES_NOMAST_LO[0][0]["f"]
F1_BEND_NOMAST = 0.5 * (F1_BEND_NOMAST_HI + F1_BEND_NOMAST_LO)
F1_TORS_NOMAST = MODES_NOMAST_HI[1][0]["f"]
F1_BAND_NOMAST = (F1_BEND_NOMAST_LO, F1_BEND_NOMAST_HI)   # EXPORT: the workshop fit's band
MODEL_NOMAST = wing_flutter_model_le(PTS_NOMAST)
V_FLUT_NOMAST, F_FLUT_NOMAST, MODE_FLUT_NOMAST, K_FLUT_NOMAST, ROWS_NOMAST = \
    MODEL_NOMAST.flutter_speed(V_SWEEP_MAX, dV=DV_WING)
# margins against the NEW requirement
MARGIN_WING = V_FLUT_WING / V_FLUT_REQ - 1.0
MARGIN_WING_26E = V_FLUT_WING / V_FLUT_REQ_26E - 1.0
MARGIN_NOMAST = (V_FLUT_NOMAST / V_FLUT_REQ - 1.0) if V_FLUT_NOMAST is not None else None
WING_MET = V_FLUT_WING >= V_FLUT_REQ
NOMAST_MET = V_FLUT_NOMAST is None or V_FLUT_NOMAST >= V_FLUT_REQ
# divergence and reversal: the frozen box's q_D and q_rev (parent), judged at the new speeds
Q_DIV, V_DIV = flutter26e.Q_DIV, flutter26e.V_DIV
Q_REV, V_REV = flutter26e.Q_REV, flutter26e.V_REV
DIV_MET = V_DIV >= V_FLUT_REQ
ROLL_EFF_VD = flutter26e.roll_effectiveness(V_D)
ROLL_EFF_VC = flutter26e.roll_effectiveness(V_CRUISE)
ROLL_EFF_VD_26E = flutter26e.roll_effectiveness(V_D_26E)
ROLL_EFF_VC_26E = flutter26e.roll_effectiveness(sd26e.V_CRUISE)


def wing_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3: AEROELASTICITY AND FATIGUE OF THE FROZEN FRAME, EW FIT (`flutter`)")
    _hr()
    print()
    print("1. THE FROZEN WING — same box, same pods, new requirement; the masts-off fit modelled")
    say(f"V_D {V_D:.2f} m/s EAS (26E {V_D_26E:.2f}, {V_D - V_D_26E:+.2f}); requirement V_flutter >= "
        f"{FLUTTER_SPEED_FACTOR:.1f} V_D = {V_FLUT_REQ:.2f} m/s EAS (26E {V_FLUT_REQ_26E:.2f}). The wing is "
        f"`lam`'s box as `fischer26e_flutter` models it; the mast pod is the same {M_PYLON:.2f} kg at y "
        f"{Y_PYLON:.3f} m, z {Z_PYLON:+.2f} m, so the full-set modal model is the parent's — rebuilt here by "
        f"the same assembly and asserted identical (selfcheck).")
    print(f"  {'mode':<12}{'full set, ' + SKIN_LABELS[0]:>22}{SKIN_LABELS[1]:>12}"
          f"{'masts OFF, ' + SKIN_LABELS[0][:5]:>18}{SKIN_LABELS[1]:>12}{'shift':>8}")
    bh, th = MODES_FULL_HI
    bl, tl = MODES_FULL_LO
    nh, nth = MODES_NOMAST_HI
    nl, ntl = MODES_NOMAST_LO
    for i in range(3):
        print(f"  {'bending ' + str(i + 1):<12}{bh[i]['f']:22.2f}{bl[i]['f']:12.2f}{nh[i]['f']:18.2f}{nl[i]['f']:12.2f}"
              f"{nh[i]['f'] / bh[i]['f'] - 1:+8.1%}")
    for i in range(2):
        print(f"  {'torsion ' + str(i + 1):<12}{th[i]['f']:22.2f}{tl[i]['f']:12.2f}{nth[i]['f']:18.2f}{ntl[i]['f']:12.2f}"
              f"{nth[i]['f'] / th[i]['f'] - 1:+8.1%}")
    say(f"F1_BAND (full EW set, EXPORT) {F1_BAND[0]:.2f}-{F1_BAND[1]:.2f} Hz, published {F1_BEND:.2f}; masts off "
        f"{F1_BAND_NOMAST[0]:.2f}-{F1_BAND_NOMAST[1]:.2f} Hz, published {F1_BEND_NOMAST:.2f} "
        f"({F1_BEND_NOMAST / F1_BEND - 1:+.1%}): taking {M_PYLON:.2f} kg off the wing at {Y_PYLON / (B / 2):.0%} "
        f"semi-span raises first bending — the notch `fcs` centres must cover BOTH fits (R-FLUT-LE-6). Torsion "
        f"moves {F1_TORS_NOMAST / F1_TORS - 1:+.1%} (the pod's pitch inertia about the elastic axis leaves).")
    print()
    print("  WING FLUTTER — p-k (Theodorsen, Jones' C(k)), strip theory, sea-level rho, speeds EAS")
    print(f"  {'case':<40}{'V_f EAS':>9}{'f_f Hz':>8}{'k':>6}{'V_f/V_D':>9}{'margin on 1.2 V_D':>20}   verdict")
    rows = [("full EW set (= 26E wing), " + SKIN_LABELS[0], V_FLUT_WING, F_FLUT_WING, K_FLUT_WING),
            ("full EW set, skin " + SKIN_LABELS[1], V_FLUT_WING_LO, flutter26e.F_FLUT_WING_LO, None),
            ("masts REMOVED, skin " + SKIN_LABELS[0], V_FLUT_NOMAST, F_FLUT_NOMAST, K_FLUT_NOMAST)]
    for name, vf, ff, kk in rows:
        if vf is None:
            print(f"  {name:<40}{'none below ' + format(V_SWEEP_MAX, '.0f'):>9}")
            continue
        ktxt = f"{kk:6.2f}" if kk is not None else f"{'':6}"
        print(f"  {name:<40}{vf:9.1f}{ff:8.1f}{ktxt}{vf / V_D:9.2f}{vf / V_FLUT_REQ - 1:+20.0%}   "
              f"{'MET' if vf >= V_FLUT_REQ else 'FAILED'}")
    say(f"The wing's flutter speed is a property of the wing: the 26E-LE's {V_FLUT_WING:.1f} m/s EAS IS the 26E's "
        f"({flutter26e.V_FLUT_WING:.1f}, read live). What moved is the requirement: margin {MARGIN_WING:+.0%} on "
        f"the new {V_FLUT_REQ:.2f} m/s against {MARGIN_WING_26E:+.0%} on the 26E's {V_FLUT_REQ_26E:.2f}. The masts-off "
        f"fit flutters at {V_FLUT_NOMAST:.1f} m/s ({V_FLUT_NOMAST / V_FLUT_WING - 1:+.1%}): removing a pod that sat "
        f"{'ahead of' if X_POD_FRAC < X_EA_FRAC else 'aft of'} the elastic axis changes the coupling, and "
        f"the parent never checked it (sd's UPSTREAM finding on the loads; this is its aeroelastic twin). Both fits "
        f"clear the new requirement by a factor of {min(V_FLUT_WING, V_FLUT_NOMAST) / V_FLUT_REQ:.1f}.")
    print()
    print("  DIVERGENCE AND AILERON REVERSAL — the frozen box's q (parent), at the new speeds")
    print(f"  {'quantity':<44}{'26E':>10}{'26E-LE':>10}   note")
    for name, a, b, note in (
            ("divergence V_D-ratio, V_div / V_D", V_DIV / V_D_26E, V_DIV / V_D, f"V_div {V_DIV:.0f} m/s EAS, {'MET' if DIV_MET else 'FAILED'} vs 1.2 V_D"),
            ("reversal V_rev / V_D", V_REV / V_D_26E, V_REV / V_D, f"V_rev {V_REV:.0f} m/s EAS"),
            ("roll effectiveness at V_C", ROLL_EFF_VC_26E, ROLL_EFF_VC, f"V_C {sd26e.V_CRUISE:.2f} -> {V_CRUISE:.2f}"),
            ("roll effectiveness at V_D", ROLL_EFF_VD_26E, ROLL_EFF_VD, "`dyn` loses this at V_D")):
        print(f"  {name:<44}{a:10.3f}{b:10.3f}   {note}")
    say(f"A lower V_D buys aeroelastic margin everywhere: the roll loss at V_D is {1 - ROLL_EFF_VD:.2%} "
        f"(26E {1 - ROLL_EFF_VD_26E:.2%}).")


# ───────────────────────── 2. tip deflection at the 26E-LE's limit load, full box
# PARENT-API FINDING 2: flutter26e.tip_deflection_box(n_factor) integrates M/EI on
# sd26e.spanwise_loads(n_factor) — bound to the 26E's MTOW and its hung pod. The
# 26E-LE's governing case is layer 2's sd.WING_GOV (masts off, its own mass and gust g);
# the integral is rebuilt on the parent's full-box EI with layer 2's moment passed in.
def tip_deflection_box_le(ys, mo, skin_E=E_SKIN_HI, E_scale=1.0):
    """Double-integrate M/EI on the parent's FULL box (caps + webs + skins) over an
    arbitrary limit-moment distribution `mo` on stations `ys` — the parent's own
    integration scheme (constant dy, forward Euler on slope then deflection)."""
    dy = ys[1] - ys[0]
    slope, defl = 0.0, 0.0
    for y, M in zip(ys, mo):
        EI = E_scale * flutter26e.section(y, skin_E=skin_E)["EI"]
        slope += M / EI * dy
        defl += slope * dy
    return defl


GOV = sd.WING_GOV
_YS_GOV, _W_GOV, _SH_GOV, _MO_GOV = sd.wing_loads(GOV["n"], GOV["m"], GOV["masts"])     # LIMIT, governing fit
_YS_FULL, _W_FULL, _SH_FULL, _MO_FULL = sd.LOADS_LIM                                   # LIMIT, full EW set
_YS_26E, _W_26E, _SH_26E, _MO_26E = sd.LOADS_26E_LIM                                   # the 26E's own
TIP_DEFL_HI = tip_deflection_box_le(_YS_GOV, _MO_GOV, skin_E=E_SKIN_HI)
TIP_DEFL_LO = tip_deflection_box_le(_YS_GOV, _MO_GOV, skin_E=E_SKIN_LO)
TIP_DEFL = 0.5 * (TIP_DEFL_HI + TIP_DEFL_LO)                       # EXPORT: proof-test prediction, m
TIP_DEFL_MIN = tip_deflection_box_le(_YS_GOV, _MO_GOV, skin_E=E_SKIN_HI, E_scale=1 + E_SCATTER)
TIP_DEFL_MAX = tip_deflection_box_le(_YS_GOV, _MO_GOV, skin_E=E_SKIN_LO, E_scale=1 - E_SCATTER)
TIP_DEFL_BAND = (TIP_DEFL_MIN, TIP_DEFL_MAX)                       # EXPORT for `mfg`'s ATP
TIP_DEFL_FULL = 0.5 * (tip_deflection_box_le(_YS_FULL, _MO_FULL, E_SKIN_HI)
                       + tip_deflection_box_le(_YS_FULL, _MO_FULL, E_SKIN_LO))
TIP_DEFL_26E = flutter26e.TIP_DEFL                                 # the parent's prediction, live
TIP_DEFL_26E_CHECK = tip_deflection_box_le(_YS_26E, _MO_26E, skin_E=E_SKIN_HI)   # == flutter26e.TIP_DEFL_HI
TIP_DEFL_SD_LE = sd.DEFL_LE                                        # layer 2's caps-only read-back, governing fit
DEFL_ALLOW = sd.DEFL_ALLOW


def deflection_report():
    print()
    _hr()
    print("2. TIP DEFLECTION AT THE 26E-LE'S LIMIT LOAD — the proof-test prediction for `mfg`'s ATP")
    _hr()
    say(f"Governing EW case (layer 2, sd.WING_GOV): '{GOV['name']}', {GOV['m']:.2f} kg at n {GOV['n']:+.3f} g limit, "
        f"masts {'on' if GOV['masts'] else 'OFF'}; root moment {_MO_GOV[0]:.1f} Nm limit (full set {_MO_FULL[0]:.1f}; "
        f"26E {_MO_26E[0]:.1f}). Integrated on the parent's full box, EI = caps + webs + skins, at both skin bounds:")
    print(f"  {'case':<48}{'skin ' + SKIN_LABELS[0]:>14}{'skin ' + SKIN_LABELS[1]:>14}{'mid':>8}   of semi-span")
    for name, ys, mo in (("26E-LE governing (masts off)", _YS_GOV, _MO_GOV),
                         ("26E-LE full EW set", _YS_FULL, _MO_FULL),
                         ("26E at its own limit (= flutter26e)", _YS_26E, _MO_26E)):
        hi = tip_deflection_box_le(ys, mo, E_SKIN_HI)
        lo = tip_deflection_box_le(ys, mo, E_SKIN_LO)
        print(f"  {name:<48}{hi * 1000:14.1f}{lo * 1000:14.1f}{0.5 * (hi + lo) * 1000:8.1f}   {0.5 * (hi + lo) / (B / 2):.2%}")
    say(f"PREDICTION {TIP_DEFL * 1000:.1f} mm on the governing fit (26E {TIP_DEFL_26E * 1000:.1f}, "
        f"{TIP_DEFL / TIP_DEFL_26E - 1:+.1%}); first-article acceptance band {TIP_DEFL_MIN * 1000:.0f}-"
        f"{TIP_DEFL_MAX * 1000:.0f} mm (skin bound x laminate modulus +/-{E_SCATTER:.0%}, the parent's ASSUMED "
        f"scatter). Layer 2's caps-only read-back for the same case is {TIP_DEFL_SD_LE * 1000:.1f} mm against its "
        f"{DEFL_ALLOW * 1000:.1f} mm target ({sd.DEFL_OVERSHOOT:+.2%}): the skins and webs the target never counted "
        f"bring the full box to {TIP_DEFL / DEFL_ALLOW:.0%} of it. The ATP proof case is the governing one — the "
        f"article is loaded to {GOV['n']:.2f} g on a {GOV['m']:.2f} kg Schrenk distribution with the pods OFF, "
        f"not to the full set's {N_LIMIT_POS:.2f} g (R-FLUT-LE-5).")


# ────────────────────────────────────────── 3. the tail on the booms
# The parent's TAIL_MODEL: plate between two boom tips on bending and torsional springs,
# fins and posts on the ends. Nothing in it depends on the aircraft's nose: the booms are
# cantilevered from the wing/pod, which is the model's ground. Re-swept to the new
# ceiling against the new requirement; the tube-G closure re-solved for the new target.
TAIL_MODEL = flutter26e.TAIL_MODEL
V_FLUT_TAIL, F_FLUT_TAIL, MODE_FLUT_TAIL, K_FLUT_TAIL, TAIL_ROWS = TAIL_MODEL.flutter_speed(V_SWEEP_TAIL, dV=DV_TAIL)
MARGIN_TAIL = V_FLUT_TAIL / V_FLUT_REQ - 1.0 if V_FLUT_TAIL is not None else None
MARGIN_TAIL_26E = flutter26e.V_FLUT_TAIL / V_FLUT_REQ_26E - 1.0
TAIL_MET = V_FLUT_TAIL is None or V_FLUT_TAIL >= V_FLUT_REQ
F_TAIL_HEAVE, F_TAIL_ROLL, F_TAIL_PITCH = flutter26e.F_TAIL_HEAVE, flutter26e.F_TAIL_ROLL, flutter26e.F_TAIL_PITCH
F_TAIL_PLATE_BEND, F_TAIL_PLATE_TORS = flutter26e.F_TAIL_PLATE_BEND, flutter26e.F_TAIL_PLATE_TORS
G_TUBE = flutter26e.G_TUBE
G_TUBE_BAND = flutter26e.G_TUBE_BAND
TAIL_G_ROWS = flutter26e.TAIL_G_ROWS                     # (G, pitch Hz, V_f, f_f) — structure only
G_TUBE_CLOSE, G_TUBE_CLOSE_STATUS = flutter26e.G_tube_to_close(TAIL_G_ROWS, target=V_FLUT_REQ)
G_TUBE_CLOSE_26E = flutter26e.G_TUBE_CLOSE
G_TUBE_MARGIN = G_TUBE / G_TUBE_CLOSE if G_TUBE_CLOSE else None
F_TAIL_PITCH_MIN = flutter26e.tail_modes(G_TUBE_CLOSE if G_TUBE_CLOSE else G_TUBE_BAND[-1])[1][0]["f"]
TAIL_PITCH_ACCEPT = (max(F_TAIL_PITCH * (1 - GVT_TOL), F_TAIL_PITCH_MIN), F_TAIL_PITCH * (1 + GVT_TOL))
# the nose: what the swap moves in pitch inertia (layer 2) and what of it reaches the tail model
DI_NOSE = sd.I_NOSE_IN - sd.I_NOSE_OUT                   # kg m^2 about the CG, hand to `dyn`
# the tail LOAD changed (layer 2): the frozen tube's stress follows; the model's springs do not
P_TAIL_ULT_LE, P_TAIL_ULT_26E = sd.P_TAIL_ULT_LE, sd.P_TAIL_ULT_26E
BINDING, V_FLUT_BIND = min((("wing", V_FLUT_WING), ("wing, masts off", V_FLUT_NOMAST), ("tail", V_FLUT_TAIL)),
                           key=lambda c: c[1] if c[1] is not None else float("inf"))
FLUTTER_MET = V_FLUT_BIND >= V_FLUT_REQ
FLUTTER_MARGIN_PCT = V_FLUT_BIND / V_FLUT_REQ - 1.0


def tail_report():
    print()
    _hr()
    print("3. THE TAIL ON THE BOOMS — the binding case, re-swept against the new requirement")
    _hr()
    fs, labels = TAIL_MODEL.in_vacuo(True)
    say(f"The parent's model (plate between two {sd26e.BOOM_OD * 1000:.0f} mm booms, G_tube {G_TUBE / PA_PER_GPA:.2f} GPa "
        f"CLT, fins on the ends): {', '.join(f'{l} {f:.1f}' for f, l in zip(fs, labels))} Hz in vacuo. Swept to "
        f"{V_SWEEP_TAIL:.0f} m/s EAS ({SWEEP_FACTOR_TAIL:.0f} x the new V_D) at {DV_TAIL:.1f} m/s:")
    print(f"  {'V EAS':>7}" + "".join(f"{'f Hz':>9}{'zeta':>8}" for _ in labels))
    for V, m in TAIL_ROWS:
        if abs(V - round(V / 10.0) * 10.0) < 1e-6 or (V_FLUT_TAIL and abs(V - V_FLUT_TAIL) < 0.51):
            print(f"  {V:7.1f}" + "".join(f"{f:9.2f}{z:+8.3f}" for f, z, k in m))
    say(f"FLUTTER at {V_FLUT_TAIL:.1f} m/s EAS, {F_FLUT_TAIL:.2f} Hz, {labels[MODE_FLUT_TAIL]} branch, k {K_FLUT_TAIL:.2f} "
        f"— identical to the 26E's {flutter26e.V_FLUT_TAIL:.1f} (same tail, same booms, same tube). Against the new "
        f"{V_FLUT_REQ:.2f} m/s: {V_FLUT_TAIL / V_D:.2f} V_D, margin {MARGIN_TAIL:+.0%} (26E {MARGIN_TAIL_26E:+.0%}) -> "
        f"{'MET' if TAIL_MET else 'FAILED'}. {V_FLUT_TAIL / V_CRUISE:.2f} V_C, {V_FLUT_TAIL / V_CMAX:.2f} V_Cmax.")
    say(f"THE NOSE MASS CHANGE DOES NOT TOUCH THE TAIL: the swap moves {DI_NOSE:+.2f} kg m^2 of pitch inertia "
        f"about the CG (out {sd.I_NOSE_OUT:.2f}, in {sd.I_NOSE_IN:.2f}; layer 2) — that is the POD's pitch mode, "
        f"`dyn`'s. The tail-on-booms model is grounded at the wing: heave {F_TAIL_HEAVE:.2f} Hz, roll {F_TAIL_ROLL:.2f}, "
        f"pitch on boom torsion {F_TAIL_PITCH:.2f}, plate bending {F_TAIL_PLATE_BEND:.2f}, plate torsion "
        f"{F_TAIL_PLATE_TORS:.2f} Hz: every one {F_TAIL_HEAVE - flutter26e.F_TAIL_HEAVE:+.2f} Hz against the 26E. The "
        f"tail LOAD did change (layer 2: ultimate {P_TAIL_ULT_LE:.1f} N against {P_TAIL_ULT_26E:.1f}, "
        f"{P_TAIL_ULT_LE / P_TAIL_ULT_26E - 1:+.1%}); that reaches the boom's fatigue (section 4), not its stiffness.")
    print()
    print("  THE ONE NUMBER NOBODY HAS MEASURED — the tube's shear modulus, re-judged on the new requirement")
    print(f"  {'G GPa':>7}{'pitch Hz':>10}{'V_f EAS':>10}{'V_f/V_D':>9}   26E verdict   26E-LE verdict")
    for G, fp, Vf, ff in TAIL_G_ROWS:
        vtxt = f"{Vf:10.1f}{Vf / V_D:9.2f}" if Vf else f"{'> ' + format(flutter26e.V_SWEEP_TAIL_BAND, '.0f'):>10}{'':9}"
        v26 = "FAILED" if (Vf is not None and Vf < V_FLUT_REQ_26E) else "met"
        vle = "FAILED" if (Vf is not None and Vf < V_FLUT_REQ) else "met"
        print(f"  {G / PA_PER_GPA:7.0f}{fp:10.2f}{vtxt}   {v26:<13} {vle}")
    say(f"the requirement closes at G >= {G_TUBE_CLOSE / PA_PER_GPA:.2f} GPa for the 26E-LE ({G_TUBE_CLOSE_STATUS}; "
        f"26E {G_TUBE_CLOSE_26E / PA_PER_GPA:.2f}): the lower V_D buys {G_TUBE_CLOSE_26E / G_TUBE_CLOSE - 1:+.1%} on "
        f"the G the tube must deliver. `lam`'s CLT {G_TUBE / PA_PER_GPA:.2f} GPa is x{G_TUBE_MARGIN:.2f} that "
        f"(26E x{flutter26e.G_TUBE_MARGIN:.2f}); a tail pitch frequency below {F_TAIL_PITCH_MIN:.2f} Hz at GVT means "
        f"the tube is below it and the aircraft does not fly (R-FLUT-LE-3). The binding case is the {BINDING} at "
        f"{V_FLUT_BIND:.1f} m/s EAS: {FLUTTER_MARGIN_PCT:+.0%} on the new requirement -> "
        f"{'MET' if FLUTTER_MET else 'FAILED'} on the predicted G, OPEN until R-FLUT-BOOM-G is measured, as on the 26E.")


# ──────────────────────────────────────────────────────────── 4. fatigue
# PARENT-API FINDING 3: flutter26e.miner() reads module-level per-g stresses, the
# 26E's station time (T_STATION_S) and V_C (gust_spectrum), the 26E's shoe load and
# pack launch load. The 26E-LE's sortie is rebuilt here from the parent's S-N curves
# (laminate_cycles, bolt_cycles), its Press-Steiner constants, and layer 1-2's loads.
N_SORTIES_LIFE = flutter26e.N_SORTIES_LIFE
T_STATION_S = pd.T_ONSTATION * 3600.0                 # the 26E-LE's station leg, s
T_STATION_S_26E = flutter26e.T_STATION_S
SORTIES_PER_DAY = 24.0 / pd.FLEET["cycle"]            # per airframe, holding three up (layer 1)
DAYS_TO_LIFE = N_SORTIES_LIFE / SORTIES_PER_DAY       # days of continuous screen to reach the life count
N_OPEN_REEFED, N_LAND_AIRFRAME = flutter26e.N_OPEN_REEFED, flutter26e.N_LAND_AIRFRAME


def gust_exceedances_per_sortie_le(U):
    """The parent's Press-Steiner curve over the 26E-LE's station leg."""
    return T_STATION_S * flutter26e.GUST_N0 * (flutter26e.GUST_P1 * math.exp(-U / flutter26e.GUST_B1)
                                               + flutter26e.GUST_P2 * math.exp(-U / flutter26e.GUST_B2))


def gust_spectrum_le(n_bins=30):
    """[(U mid, cycles per sortie, delta-n at the 26E-LE's V_C and mass)]."""
    out = []
    edges = [flutter26e.GUST_U_MAX * i / n_bins for i in range(n_bins + 1)]
    for i in range(n_bins):
        U0, U1 = edges[i], edges[i + 1]
        cyc = gust_exceedances_per_sortie_le(U0) - gust_exceedances_per_sortie_le(U1)
        Um = 0.5 * (U0 + U1)
        dn = sd26e.gust_n(V_CRUISE, Um, MTOW)[0] - 1.0
        out.append((Um, cyc, dn))
    return out


GUST_SPECTRUM = gust_spectrum_le()
GUST_CYCLES_PER_SORTIE = sum(c for _, c, _ in GUST_SPECTRUM)
GUST_CYCLES_PER_SORTIE_26E = sum(c for _, c, _ in flutter26e.GUST_SPECTRUM)
# per-g stresses: the frozen cap and lug see the EW fit's root moment per g (full set,
# masts on — the fit that flies the sorties); M is linear in n (sd26e.spanwise_loads)
M_PER_G_LE = sd.M_ROOT_LIM / N_LIMIT_POS
M_PER_G_26E = sd.M_ROOT_LIM_26E / sd26e.N_LIMIT_POS
SIG_CAP_PER_G = flutter26e.SIG_CAP_PER_G * M_PER_G_LE / M_PER_G_26E
CAP_ALLOW = flutter26e.CAP_ALLOW
TAU_ROOT_BOLT_PER_G = flutter26e.TAU_ROOT_BOLT_PER_G * M_PER_G_LE / M_PER_G_26E
# the shoe: layer 2's ultimate / SF per launch, on the frozen bolts and pad
P_SHOE_LIMIT = sd.P_SHOE_ULT_LE / SF_ULT
P_SHOE_LIMIT_26E = flutter26e.P_SHOE_LIMIT
A_BOLT_SHOE = math.pi * sd26e.D_SHOE_BOLT ** 2 / 4
TAU_SHOE_BOLT = P_SHOE_LIMIT / (sd26e.N_SHOE_BOLT * A_BOLT_SHOE)
SIG_SHOE_BRG = P_SHOE_LIMIT / (sd26e.N_SHOE_BOLT * sd26e.D_SHOE_BOLT * flutter26e.T_SHOE_PAD)
SHOE_BRG_ALLOW = flutter26e.SHOE_BRG_ALLOW
# the main pack's retention: layer 2's corner-peak launch load (R-SD-SHOE-1 as sd26e
# states it) over the crash ultimate it is sized to
P_PACK_LAUNCH = sd.P_MAIN_PACK_LAUNCH
P_PACK_CRASH_ULT = sd.P_CRASH_MAIN_PACK
# UPSTREAM FINDING 1: the parent's P_PACK_LAUNCH is the sea-level MEAN rail g on the
# pack; sd26e.joint_report (R-SD-SHOE-1) states the corner PEAK (A_RAIL_SHOE). Corrected:
P_PACK_LAUNCH_26E_PUBLISHED = flutter26e.P_PACK_LAUNCH
P_PACK_LAUNCH_26E_CORRECTED = sd.P_MAIN_PACK_LAUNCH_26E
# the boom: the frozen tube's stress per N (parent) on the 26E-LE's tail loads (layer 2,
# LIMIT values: sd26e.tail_load_ult returns (ultimate total, limit gust, limit trim))
SIG_BOOM_PER_N = flutter26e.SIG_BOOM_PER_N
BOOM_S_ALLOW = flutter26e.BOOM["s_allow"]
L_TAIL_TRIM_PER_G = sd.L_TAIL_TRIM_LE / (N_LIMIT_POS - 1)                      # N per g, both booms
L_TAIL_GUST_PER_MS = sd.L_TAIL_GUST_LE / sd26e.UDE_VC * (V_CRUISE / V_CMAX)   # N per m/s gust at V_C
# UPSTREAM FINDING 2: the parent divides sd26e.tail_load_ult()'s L_gust and L_trim by
# SF_ULT, but they are already LIMIT loads (the function returns SF x their sum as the
# ultimate). Its tail fatigue loads are understated by SF_ULT. Corrected 26E values:
L_TAIL_TRIM_PER_G_26E_PUBLISHED = flutter26e.L_TAIL_TRIM_PER_G
L_TAIL_TRIM_PER_G_26E_CORRECTED = flutter26e.L_TAIL_TRIM_PER_G * SF_ULT
L_TAIL_GUST_PER_MS_26E_CORRECTED = flutter26e.L_TAIL_GUST_PER_MS * SF_ULT
# THE NEW PATH — the forward tray's hangers at the gimbal bulkhead (R-SD-LE-5/6):
# launch aft every sortie, landing down every sortie, gusts vertical. Hardware ASSUMED:
# the same insert class as the pylon pad (M5 A4-70, layer 2's PYLON_BOLT_D_MM), four of
# them, bearing in a bulkhead lug of sd26e.T_FITTING; the laminate's cycles on the
# ratio of each load to the crash ultimate the hanger is sized to (the parent's rule
# for the pack retention). `install`/`lam` replace every one of these.
N_TRAY_BOLTS = 4                                      # ASSUMED
D_TRAY_BOLT = sd.PYLON_BOLT_D_MM / 1000               # m, M5 — the pylon pad's insert class
A_BOLT_TRAY = math.pi * D_TRAY_BOLT ** 2 / 4
T_TRAY_LUG = sd26e.T_FITTING                          # m — sd26e's fitting laminate (ASSUMED there)
M_FWD_TRAY = sd.M_FWD_TRAY
P_TRAY_LAUNCH = sd.P_TRAY_LAUNCH                      # N aft, limit, every launch
P_TRAY_LAND = sd.P_FWD_TRAY_LAND_ULT / SF_ULT         # N down, limit, every landing
P_TRAY_FWD_ULT = sd.P_TRAY_FWD                        # N, the crash-forward ultimate the hanger is sized to
# vertically the hanger is sized to the LARGER of layer 2's down-crash and airbag-landing
# ultimates: the 6 g pack landing rule x SF exceeds the 4.5 g USAR.561 down case x SF
P_TRAY_DOWN_ULT = max(sd.P_TRAY_DOWN, sd.P_FWD_TRAY_LAND_ULT)
TRAY_VERT_GOV = "airbag landing (6 g pack rule)" if sd.P_FWD_TRAY_LAND_ULT >= sd.P_TRAY_DOWN else "USAR.561 down crash"
TAU_TRAY_BOLT_LAUNCH = P_TRAY_LAUNCH / (N_TRAY_BOLTS * A_BOLT_TRAY)
TAU_TRAY_BOLT_LAND = P_TRAY_LAND / (N_TRAY_BOLTS * A_BOLT_TRAY)
SIG_TRAY_BRG_LAUNCH = P_TRAY_LAUNCH / (N_TRAY_BOLTS * D_TRAY_BOLT * T_TRAY_LUG)
SIG_TRAY_BRG_LAND = P_TRAY_LAND / (N_TRAY_BOLTS * D_TRAY_BOLT * T_TRAY_LUG)
laminate_cycles = flutter26e.laminate_cycles
bolt_cycles = flutter26e.bolt_cycles


def sortie_spectrum_le():
    """Every load cycle of one 26E-LE sortie: (name, cycles, descriptor)."""
    cyc = [("launch on the shoe and the tray", 1.0, "launch")]
    for Um, c, dn in GUST_SPECTRUM:
        cyc.append((f"gust {Um:.2f} m/s", c, ("gust", Um, dn)))
    cyc.append(("canopy opening (reefed)", 1.0, ("n", N_OPEN_REEFED)))
    cyc.append(("airbag landing", 1.0, ("land", N_LAND_AIRFRAME)))
    return cyc


def miner_le(n_sorties, point):
    """Miner sum at a stress point over n_sorties of the 26E-LE's spectrum.
    Points: cap, root_bolt, boom, shoe_bolt, shoe_bearing, pack_retention,
    tray_bolt, tray_hanger_lam."""
    D = 0.0
    for name, cycles, desc in sortie_spectrum_le():
        cycles *= n_sorties
        N = float("inf")
        if point == "shoe_bolt":
            N = bolt_cycles(TAU_SHOE_BOLT) if desc == "launch" else N
        elif point == "shoe_bearing":
            N = laminate_cycles(SIG_SHOE_BRG / SHOE_BRG_ALLOW) if desc == "launch" else N
        elif point == "pack_retention":
            N = laminate_cycles(P_PACK_LAUNCH / P_PACK_CRASH_ULT) if desc == "launch" else N
        elif point == "tray_bolt":
            if desc == "launch":
                N = bolt_cycles(TAU_TRAY_BOLT_LAUNCH)
            elif desc != "launch" and desc[0] == "land":
                N = bolt_cycles(TAU_TRAY_BOLT_LAND)
        elif point == "tray_hanger_lam":
            if desc == "launch":
                N = laminate_cycles(P_TRAY_LAUNCH / P_TRAY_FWD_ULT)
            elif desc[0] == "land":
                N = laminate_cycles(P_TRAY_LAND / P_TRAY_DOWN_ULT)
            elif desc[0] == "gust":
                N = laminate_cycles((1.0 + desc[2]) * M_FWD_TRAY * G0 / P_TRAY_DOWN_ULT)
            else:
                N = laminate_cycles(desc[1] * M_FWD_TRAY * G0 / P_TRAY_DOWN_ULT)
        else:
            if desc == "launch":
                continue
            if desc[0] == "gust":
                _, Um, dn = desc
                n_peak, dn_range = 1.0 + dn, 2.0 * dn
                L_tail_peak = L_TAIL_GUST_PER_MS * Um + L_TAIL_TRIM_PER_G * dn
            else:
                n_peak = desc[1]
                dn_range = n_peak - 1.0
                L_tail_peak = L_TAIL_TRIM_PER_G * (n_peak - 1.0)
            if point == "cap":
                N = laminate_cycles(SIG_CAP_PER_G * n_peak / CAP_ALLOW)
            elif point == "root_bolt":
                N = bolt_cycles(TAU_ROOT_BOLT_PER_G * dn_range)
            elif point == "boom":
                N = laminate_cycles(SIG_BOOM_PER_N * (L_tail_peak / 2) / BOOM_S_ALLOW)
            else:
                raise ValueError(point)
        if math.isfinite(N):
            D += cycles / N
    return D


FATIGUE_POINTS = ["cap", "root_bolt", "boom", "shoe_bolt", "shoe_bearing", "pack_retention",
                  "tray_bolt", "tray_hanger_lam"]
FATIGUE = {p: miner_le(N_SORTIES_LIFE, p) for p in FATIGUE_POINTS}
FATIGUE_26E = flutter26e.FATIGUE


def life_sorties(point, fat=None):
    fat = FATIGUE if fat is None else fat
    D = fat[point]
    return float("inf") if D <= 0 else N_SORTIES_LIFE / D


LIFE = {p: life_sorties(p) for p in FATIGUE_POINTS}
LIFE_MIN_POINT = min(FATIGUE_POINTS, key=lambda p: LIFE[p])
LIFE_MIN = LIFE[LIFE_MIN_POINT]
FATIGUE_MET = LIFE_MIN >= N_SORTIES_LIFE
# the 26E's boom life with the SF_ULT correction applied (UPSTREAM FINDING 2), for the record
_BOOM_26E_CORR_D = 0.0
for _nm, _c, _d in flutter26e.sortie_spectrum():
    if _d == "shoe":
        continue
    if _d[0] == "gust":
        _, _Um, _dn = _d
        _Lp = L_TAIL_GUST_PER_MS_26E_CORRECTED * _Um + L_TAIL_TRIM_PER_G_26E_CORRECTED * _dn
    else:
        _Lp = L_TAIL_TRIM_PER_G_26E_CORRECTED * (_d[1] - 1.0)
    _N = laminate_cycles(SIG_BOOM_PER_N * (_Lp / 2) / BOOM_S_ALLOW)
    if math.isfinite(_N):
        _BOOM_26E_CORR_D += _c * N_SORTIES_LIFE / _N
LIFE_BOOM_26E_CORRECTED = float("inf") if _BOOM_26E_CORR_D <= 0 else N_SORTIES_LIFE / _BOOM_26E_CORR_D
LIFE_BOOM_26E_PUBLISHED = flutter26e.life_sorties("boom")


def _life_txt(life):
    return (f"{life:15,.0f}" if math.isfinite(life) and life < 1e6 else
            f"{life:15.1e}" if math.isfinite(life) else f"{'unbounded':>15}")


def fatigue_report():
    print()
    _hr()
    print(f"4. FATIGUE — Miner's rule over {N_SORTIES_LIFE:,} sorties of the 26E-LE's mission")
    _hr()
    say(f"ONE 26E-LE SORTIE: one launch at the shoe load {P_SHOE_LIMIT:,.0f} N (layer 2's ultimate / {SF_ULT}; 26E "
        f"{P_SHOE_LIMIT_26E:,.0f}) and {P_TRAY_LAUNCH:.0f} N aft on the NEW tray path; {T_STATION_S / 3600:.2f} h at "
        f"V_C {V_CRUISE:.2f} m/s EAS in the gust spectrum (26E {T_STATION_S_26E / 3600:.2f} h at {sd26e.V_CRUISE:.2f}); "
        f"one reefed opening at {N_OPEN_REEFED:.0f} g and one landing at {N_LAND_AIRFRAME:.0f} g on the airframe "
        f"(the parent's ASSUMED figures) with {P_TRAY_LAND:.0f} N down on the tray. Press-Steiner exceedances "
        f"(parent's ASSUMED constants) over the LONGER leg: {GUST_CYCLES_PER_SORTIE:,.0f} gust cycles per sortie "
        f"({GUST_CYCLES_PER_SORTIE / GUST_CYCLES_PER_SORTIE_26E:.2f}x the 26E's {GUST_CYCLES_PER_SORTIE_26E:,.0f}); "
        f"the {sd26e.UDE_VC:.2f} m/s design gust is exceeded "
        f"{gust_exceedances_per_sortie_le(sd26e.UDE_VC) * N_SORTIES_LIFE:.2f} times in {N_SORTIES_LIFE:,} sorties.")
    say(f"SORTIE RATE (layer 1, pd.FLEET): cycle {pd.FLEET['cycle']:.2f} h per airframe holding {pd.THREE_UP} up -> "
        f"{SORTIES_PER_DAY:.2f} sorties per airframe per day; {N_SORTIES_LIFE:,} sorties is {DAYS_TO_LIFE:.0f} days of "
        f"continuous screen. `ops` states the launch count; this is the rate the mission implies.")
    say(f"Stresses per cycle: the frozen cap and root lug at the EW fit's root moment per g "
        f"({M_PER_G_LE:.1f} Nm/g, full set with the pods on; 26E {M_PER_G_26E:.1f}), the frozen tube at the EW fit's "
        f"tail loads (trim {L_TAIL_TRIM_PER_G:.1f} N/g, gust {L_TAIL_GUST_PER_MS:.1f} N per m/s at V_C), the frozen "
        f"shoe bolts and keel pad, the main pack's retention at the corner-peak launch load, and the NEW tray "
        f"hangers ({N_TRAY_BOLTS} x M{D_TRAY_BOLT * 1000:.0f} ASSUMED, bearing in {T_TRAY_LUG * 1000:.0f} mm; vertically "
        f"sized to the {TRAY_VERT_GOV}, {P_TRAY_DOWN_ULT:.0f} N ult, which exceeds the {sd.P_TRAY_DOWN:.0f} N down-crash "
        f"case — the landing, not the crash, governs the tray's vertical path). S-N: the "
        f"parent's (laminate 1 - {flutter26e.K_SN_LAMINATE:.2f} log10 N, ASSUMED; bolts EN 1993-1-9 cat. "
        f"{flutter26e.SN_BOLT_DELTA_C / 1e6:.0f}).")
    print(f"  {'point':<38}{'stress per cycle':>24}{'D/1,000 26E':>12}{'D/1,000 LE':>12}{'life, sorties':>15}   verdict")
    rows = [("wing root cap (lam's)", f"{SIG_CAP_PER_G / 1e6:.1f} MPa/g, {SIG_CAP_PER_G * N_LIMIT_POS / 1e6:.0f} at limit", "cap"),
            ("wing root bolts, double shear", f"{TAU_ROOT_BOLT_PER_G / 1e6:.1f} MPa/g range", "root_bolt"),
            ("boom root (gust + trim on the tail)", f"{SIG_BOOM_PER_N * L_TAIL_GUST_PER_MS / 2 / 1e6:.1f} MPa per m/s gust", "boom"),
            ("catapult shoe bolts (frozen)", f"{TAU_SHOE_BOLT / 1e6:.1f} MPa per launch", "shoe_bolt"),
            ("shoe bearing on the keel pad", f"{SIG_SHOE_BRG / 1e6:.0f} MPa per launch", "shoe_bearing"),
            ("main-pack retention (crash-sized)", f"{P_PACK_LAUNCH / P_PACK_CRASH_ULT:.2f} of ultimate per launch", "pack_retention"),
            ("NEW tray hanger bolts", f"{TAU_TRAY_BOLT_LAUNCH / 1e6:.1f} / {TAU_TRAY_BOLT_LAND / 1e6:.1f} MPa launch/land", "tray_bolt"),
            ("NEW tray hanger laminate", f"{P_TRAY_LAUNCH / P_TRAY_FWD_ULT:.2f} / {P_TRAY_LAND / P_TRAY_DOWN_ULT:.2f} of ult launch/land", "tray_hanger_lam")]
    for name, st, key in rows:
        d26 = f"{FATIGUE_26E[key]:12.2e}" if key in FATIGUE_26E else f"{'new path':>12}"
        print(f"  {name:<38}{st:>24}{d26}{FATIGUE[key]:12.2e}{_life_txt(LIFE[key])}   "
              f"{'MET' if LIFE[key] >= N_SORTIES_LIFE else 'FAILED'}")
    say(f"Shortest life: {LIFE_MIN_POINT} at {LIFE_MIN:.1e} sorties = {LIFE_MIN / N_SORTIES_LIFE:.0e} x the "
        f"{N_SORTIES_LIFE:,}-sortie target -> {'MET' if FATIGUE_MET else 'FAILED'}. The wing is a stiffness structure "
        f"(cap at {SIG_CAP_PER_G * N_LIMIT_POS / CAP_ALLOW:.0%} of its design stress at LIMIT); the tray hangers are "
        f"crash-sized and see {P_TRAY_LAUNCH / P_TRAY_FWD_ULT:.0%} of their ultimate at every launch — a low-stress, "
        f"two-cycles-a-sortie item whose life is set by the laminate's S-N slope, which no coupon has measured "
        f"(R-FLUT-LE-8). The longer station leg multiplies the gust damage {GUST_CYCLES_PER_SORTIE / GUST_CYCLES_PER_SORTIE_26E:.1f}x "
        f"per sortie; it does not change any verdict.")


# ──────────────────────────────────── 5. GVT, the notch, the requirements
NOTCH_WING_HZ = 0.5 * (F1_BEND + F1_BEND_NOMAST)                   # EXPORT: centred between the two fits
NOTCH_WING_BW_HZ = ((max(F1_BEND_HI, F1_BEND_NOMAST_HI) - min(F1_BEND_LO, F1_BEND_NOMAST_LO))
                    + 2 * GVT_TOL * F1_BEND_NOMAST)                # the union of both bands + GVT tolerance
NOTCH_WING_HZ_26E, NOTCH_WING_BW_HZ_26E = flutter26e.NOTCH_WING_HZ, flutter26e.NOTCH_WING_BW_HZ
NOTCH_TAIL_HZ = flutter26e.NOTCH_TAIL_HZ                           # EXPORT: tail heave on the booms (unchanged)
NOTCH_TAIL_BW_HZ = flutter26e.NOTCH_TAIL_BW_HZ
NOTCH_TAIL_PITCH_HZ = flutter26e.NOTCH_TAIL_PITCH_HZ
F_RATE_LOOP_MAX_HZ = NOTCH_TAIL_HZ / 3                             # the parent's rule: a third of the first mode
GVT_LINES = [
    # (name, predicted Hz, accept lo, accept hi)
    ("wing first bending, full EW set", F1_BEND, F1_BEND_LO, F1_BEND_HI),
    ("wing first bending, masts REMOVED", F1_BEND_NOMAST, F1_BEND_NOMAST_LO, F1_BEND_NOMAST_HI),
    ("wing second bending, full set", flutter26e.F2_BEND, MODES_FULL_LO[0][1]["f"], flutter26e.F2_BEND),
    ("wing first torsion, full set", F1_TORS, F1_TORS * (1 - GVT_TOL), F1_TORS * (1 + GVT_TOL)),
    ("wing first torsion, masts removed", F1_TORS_NOMAST, F1_TORS_NOMAST * (1 - GVT_TOL), F1_TORS_NOMAST * (1 + GVT_TOL)),
    ("tail heave on the booms", F_TAIL_HEAVE, F_TAIL_HEAVE * (1 - GVT_TOL), F_TAIL_HEAVE * (1 + GVT_TOL)),
    ("tail roll on the booms", F_TAIL_ROLL, F_TAIL_ROLL * (1 - GVT_TOL), F_TAIL_ROLL * (1 + GVT_TOL)),
    ("tail pitch on boom torsion", F_TAIL_PITCH, TAIL_PITCH_ACCEPT[0], TAIL_PITCH_ACCEPT[1]),
]
TAIL_ON_BOOMS_MODE = dict(heave_hz=F_TAIL_HEAVE, roll_hz=F_TAIL_ROLL, pitch_hz=F_TAIL_PITCH,
                          flutter_eas=V_FLUT_TAIL, flutter_hz=F_FLUT_TAIL)     # EXPORT for `fcs`
REQUIREMENTS = [
    ("R-FLUT-LE-1", f"V_flutter >= {V_FLUT_REQ:.2f} m/s EAS (1.2 x the 26E-LE's V_D {V_D:.2f}) on the as-measured GVT "
                    f"modes. On the numbers here: wing {V_FLUT_WING:.1f} ({MARGIN_WING:+.0%}), wing masts-off "
                    f"{V_FLUT_NOMAST:.1f} ({MARGIN_NOMAST:+.0%}), tail on booms {V_FLUT_TAIL:.1f} ({MARGIN_TAIL:+.0%}); "
                    f"binding {BINDING} -> {'MET' if FLUTTER_MET else 'FAILED'}; OPEN until R-FLUT-LE-3 is measured."),
    ("R-FLUT-LE-2", f"The masts-removed fit is a flight configuration: its wing modes ({F1_BEND_NOMAST:.2f} Hz bending, "
                    f"{F1_TORS_NOMAST:.2f} Hz torsion) are GVT'd beside the full set's, and its flutter speed "
                    f"{V_FLUT_NOMAST:.1f} m/s EAS is re-run on the measured modes before it flies without pods."),
    ("R-FLUT-LE-3", f"Boom tube shear modulus >= {G_TUBE_CLOSE / PA_PER_GPA:.2f} GPa (the 26E needed "
                    f"{G_TUBE_CLOSE_26E / PA_PER_GPA:.2f}), by the parent's torsion test ({flutter26e.TORSION_TEST_NM:.1f} Nm on a "
                    f"1 m sample); a GVT tail pitch frequency below {F_TAIL_PITCH_MIN:.2f} Hz grounds the aircraft."),
    ("R-FLUT-LE-4", f"Divergence and reversal at the new V_D: V_div {V_DIV:.0f} m/s EAS = {V_DIV / V_D:.1f} V_D "
                    f"({'MET' if DIV_MET else 'FAILED'}); roll effectiveness {ROLL_EFF_VD:.3f} at V_D, {ROLL_EFF_VC:.3f} at "
                    f"V_C — `dyn`/`fcs` carry the {1 - ROLL_EFF_VD:.1%} loss at V_D."),
    ("R-FLUT-LE-5", f"First-article static proof on the GOVERNING EW case: '{GOV['name'][:28]}', {GOV['m']:.2f} kg at "
                    f"{GOV['n']:.2f} g limit with the pods OFF ({_MO_GOV[0]:.0f} Nm root); tip deflection inside "
                    f"{TIP_DEFL_MIN * 1000:.0f}-{TIP_DEFL_MAX * 1000:.0f} mm (prediction {TIP_DEFL * 1000:.0f}), permanent set "
                    f"< 1 mm, no acoustic emission above the noise (`mfg` ATP)."),
    ("R-FLUT-LE-6", f"`fcs` notch 1 centred {NOTCH_WING_HZ:.2f} Hz, width {NOTCH_WING_BW_HZ:.2f} Hz — the UNION of the full-set "
                    f"band {F1_BEND_LO:.2f}-{F1_BEND_HI:.2f} and the masts-off band {F1_BEND_NOMAST_LO:.2f}-"
                    f"{F1_BEND_NOMAST_HI:.2f} plus GVT tolerance (26E: {NOTCH_WING_HZ_26E:.2f} / {NOTCH_WING_BW_HZ_26E:.2f}); "
                    f"notch 2 centred {NOTCH_TAIL_HZ:.2f} Hz, width {NOTCH_TAIL_BW_HZ:.2f} (tail heave, unchanged); rate-loop "
                    f"crossover below {F_RATE_LOOP_MAX_HZ:.1f} Hz. Re-centred on the GVT result."),
    ("R-FLUT-LE-7", f"GVT acceptance bands (R-SD-GVT-1 stands, extended): {len(GVT_LINES)} modes in the table above, "
                    f"+/-{GVT_TOL:.0%} or the skin band where it is wider; surfaces balanced as the parent's "
                    f"R-FLUT-AIL-BAL ({flutter26e.M_BALANCE_TOTAL:.3f} kg), servos powered."),
    ("R-FLUT-LE-8", f"Forward tray hangers (R-SD-LE-5/6): {N_TRAY_BOLTS} x M{D_TRAY_BOLT * 1000:.0f} class, bearing "
                    f"{SIG_TRAY_BRG_LAUNCH / 1e6:.1f} MPa per launch and {SIG_TRAY_BRG_LAND / 1e6:.1f} MPa per landing in a "
                    f"{T_TRAY_LUG * 1000:.0f} mm lug; life {LIFE['tray_hanger_lam']:.1e} sorties on the ASSUMED S-N -> inspect "
                    f"for bearing elongation every 100 launches until 500 are logged (the parent's R-FLUT-FAT-2 rule, "
                    f"extended to the tray); `lam`'s R = 0.1 coupons re-run this life."),
    ("R-FLUT-LE-9", f"Fatigue life >= {N_SORTIES_LIFE:,} sorties ({DAYS_TO_LIFE:.0f} days of continuous screen at "
                    f"{SORTIES_PER_DAY:.2f} sorties/airframe/day): shortest {LIFE_MIN_POINT} {LIFE_MIN:.1e} -> "
                    f"{'MET' if FATIGUE_MET else 'FAILED'}; the shoe path {P_SHOE_LIMIT:.0f} N per launch is "
                    f"{P_SHOE_LIMIT / P_SHOE_LIMIT_26E - 1:+.2%} on the 26E's (R-SD-SHOE-1 stands)."),
]


def requirements_report():
    print()
    _hr()
    print("5. GVT BANDS, THE NOTCH, AND THE REQUIREMENTS THIS FILE ISSUES (R-FLUT-LE-n)")
    _hr()
    print(f"  {'GVT mode':<40}{'predicted Hz':>13}{'accept lo':>11}{'accept hi':>11}")
    for name, f, lo, hi in GVT_LINES:
        print(f"  {name:<40}{f:13.2f}{lo:11.2f}{hi:11.2f}")
    say(f"EXPORTS for `fcs`/`sys`: F1_BAND {F1_BAND[0]:.2f}-{F1_BAND[1]:.2f} Hz, F1_BAND_NOMAST {F1_BAND_NOMAST[0]:.2f}-"
        f"{F1_BAND_NOMAST[1]:.2f}, NOTCH_WING_HZ {NOTCH_WING_HZ:.2f} (bw {NOTCH_WING_BW_HZ:.2f}), NOTCH_TAIL_HZ "
        f"{NOTCH_TAIL_HZ:.2f} (bw {NOTCH_TAIL_BW_HZ:.2f}), NOTCH_TAIL_PITCH_HZ {NOTCH_TAIL_PITCH_HZ:.2f}, "
        f"TAIL_ON_BOOMS_MODE (heave/roll/pitch/flutter). For the integrator (26ELE-NOT-IN-SCOPE §2.4): the vibration "
        f"environment at the pylon is the wing's first bending band F1_BAND at the hung station, with launch "
        f"{sd.N_RAIL_PEAK:.2f} g and landing {sd.PACK_G_LAND:.0f} g from layer 2.")
    print()
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<13}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 15 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)
    say("The parent's R-FLUT-GVT-1, R-FLUT-BOOM-G, R-FLUT-PROOF, R-FLUT-AIL-BAL, R-FLUT-AIL-ROT, R-FLUT-FIN, "
        "R-FLUT-WHIRL, R-FLUT-SKIN, R-FLUT-FAT-1/2 stand on the common parts; R-FLUT-LE-3 and R-FLUT-LE-5 restate "
        "R-FLUT-BOOM-G and R-FLUT-PROOF at the 26E-LE's numbers. R-SD-LE-12 is answered by R-FLUT-LE-1.")


# ─────────────────────────────────────── 6. findings against the parent and upstream
PARENT_API_FINDINGS = [
    ("fischer26e_flutter.py", "wing_modes() / wing_flutter_model() / point_masses()",
     "the mast-gimbal pod is hard-wired into point_masses() (pd26e.Y_MAST_GIMBAL, pd26e.MAST_GIMBAL_MASS); "
     "with_points is all-or-nothing (the servo and lam's structural points would leave too)",
     "point_masses_le(masts) filters the pod; wing_modes_le()/wing_flutter_model_le() re-assemble from "
     "bending_fe/torsion_fe/modes_from/section/ModalFlutterModel; at the parent's list they reproduce "
     "WING_MODEL.M, .K and MODES_HI to 1e-9 (asserted)"),
    ("fischer26e_flutter.py", "tip_deflection_box(skin_E, E_scale, n_factor)",
     "integrates on sd26e.spanwise_loads(n_factor) — bound to the 26E's MTOW, W_MASS_FRAC wing and hung pod",
     "tip_deflection_box_le(ys, mo, ...) takes layer 2's moment (sd.wing_loads at sd.WING_GOV); on "
     "sd26e's own limit moment it reproduces flutter26e.TIP_DEFL_HI exactly (asserted)"),
    ("fischer26e_flutter.py", "miner() / gust_spectrum() / sortie_spectrum()",
     "module-level per-g stresses, T_STATION_S (the 26E's station), gust_n at the 26E's V_C and MTOW, the 26E's "
     "shoe and pack launch loads; no tray path",
     "miner_le()/gust_spectrum_le() on laminate_cycles/bolt_cycles and the parent's Press-Steiner constants with "
     "layer 1-2's station, V_C, mass and loads; two new points for the tray hangers"),
]
UPSTREAM_FINDINGS = [
    ("fischer26e_flutter.py", "P_PACK_LAUNCH",
     f"pd.launch_case()['a_g'] x PACK_MASS x g = {P_PACK_LAUNCH_26E_PUBLISHED:.0f} N uses the SEA-LEVEL MEAN rail g; "
     f"sd26e.joint_report / R-SD-SHOE-1 state the corner PEAK A_RAIL_SHOE ({sd26e.A_RAIL_SHOE:.2f} g)",
     f"{P_PACK_LAUNCH_26E_CORRECTED:.0f} N per launch ({P_PACK_LAUNCH_26E_CORRECTED / P_PACK_LAUNCH_26E_PUBLISHED - 1:+.0%}); "
     f"the pack-retention life stays >> {N_SORTIES_LIFE:,} (ratio {P_PACK_LAUNCH_26E_CORRECTED / P_PACK_CRASH_ULT:.2f} of ultimate)"),
    ("fischer26e_flutter.py", "L_TAIL_TRIM_PER_G, L_TAIL_GUST_PER_MS",
     f"divide sd26e.tail_load_ult()'s L_gust and L_trim by SF_ULT, but the function returns them as LIMIT loads "
     f"(its ultimate is SF_ULT x their sum): the boom fatigue loads are understated x{1 / SF_ULT:.3f}",
     f"trim {L_TAIL_TRIM_PER_G_26E_CORRECTED:.1f} N/g (published {L_TAIL_TRIM_PER_G_26E_PUBLISHED:.1f}), gust "
     f"{L_TAIL_GUST_PER_MS_26E_CORRECTED:.1f} N per m/s; 26E boom life {LIFE_BOOM_26E_CORRECTED:.1e} sorties "
     f"(published {LIFE_BOOM_26E_PUBLISHED:.1e}) — still >> {N_SORTIES_LIFE:,}, verdict unchanged"),
]


def findings_report():
    print()
    _hr()
    print("PARENT-API FINDING — where fischer26e_flutter binds a 26E constant and a wrapper was rebuilt")
    _hr()
    for f, fn, binds, did in PARENT_API_FINDINGS:
        say(f"{f} :: {fn}")
        say(f"binds: {binds}", indent=6)
        say(f"done:  {did}", indent=6)
    print()
    _hr()
    print("UPSTREAM FINDING — defects in the frozen layer, recorded, not edited")
    _hr()
    for f, sym, what, corr in UPSTREAM_FINDINGS:
        say(f"{f} :: {sym}")
        say(f"as published: {what}", indent=6)
        say(f"corrected:    {corr}", indent=6)


# ─────────────────────────────────────────────── 7. the delta against the 26E
DELTA_ROWS = [
    ("V_D, m/s EAS", V_D_26E, V_D, "derived cruise, 1,500 m"),
    ("1.2 V_D flutter requirement, m/s EAS", V_FLUT_REQ_26E, V_FLUT_REQ, "R-SD-LE-12"),
    ("wing flutter speed, m/s EAS", flutter26e.V_FLUT_WING, V_FLUT_WING, "same wing, same pods: identical"),
    ("wing flutter margin on 1.2 V_D", MARGIN_WING_26E, MARGIN_WING, "requirement moved"),
    ("wing masts-off flutter speed, m/s EAS", float("nan"), V_FLUT_NOMAST, "NEW: parent never modelled it"),
    ("wing f1 bending, full set, Hz", flutter26e.F1_BEND, F1_BEND, "identical"),
    ("wing f1 bending, masts off, Hz", float("nan"), F1_BEND_NOMAST, "NEW"),
    ("tail-on-booms flutter speed, m/s EAS", flutter26e.V_FLUT_TAIL, V_FLUT_TAIL, "nose mass does not reach it"),
    ("tail flutter margin on 1.2 V_D", MARGIN_TAIL_26E, MARGIN_TAIL, "requirement moved"),
    ("tube G to close, GPa", G_TUBE_CLOSE_26E / PA_PER_GPA, G_TUBE_CLOSE / PA_PER_GPA, "lower V_D"),
    ("tail heave on the booms, Hz", flutter26e.F_TAIL_HEAVE, F_TAIL_HEAVE, "identical"),
    ("divergence V_div / V_D", V_DIV / V_D_26E, V_DIV / V_D, "same box, lower V_D"),
    ("roll effectiveness at V_D", ROLL_EFF_VD_26E, ROLL_EFF_VD, ""),
    ("tip deflection prediction at limit, mm", TIP_DEFL_26E * 1000, TIP_DEFL * 1000, "governing: masts-off fit"),
    ("proof band low, mm", flutter26e.TIP_DEFL_MIN * 1000, TIP_DEFL_MIN * 1000, ""),
    ("proof band high, mm", flutter26e.TIP_DEFL_MAX * 1000, TIP_DEFL_MAX * 1000, ""),
    ("station leg in the gust spectrum, h", T_STATION_S_26E / 3600, T_STATION_S / 3600, "pd.T_ONSTATION"),
    ("gust cycles per sortie", GUST_CYCLES_PER_SORTIE_26E, GUST_CYCLES_PER_SORTIE, "longer leg"),
    ("shoe load per launch, N", P_SHOE_LIMIT_26E, P_SHOE_LIMIT, "corner peak x mass"),
    ("tray launch load per launch, N", 0.0, P_TRAY_LAUNCH, "NEW path (R-SD-LE-6)"),
    ("root cap life, sorties", flutter26e.life_sorties("cap"), LIFE["cap"], "moment per g, longer leg"),
    ("boom life, sorties", LIFE_BOOM_26E_PUBLISHED, LIFE["boom"], "UPSTREAM 2 corrected here"),
    ("shoe bearing life, sorties", flutter26e.life_sorties("shoe_bearing"), LIFE["shoe_bearing"], ""),
    ("tray hanger laminate life, sorties", float("nan"), LIFE["tray_hanger_lam"], "NEW"),
    ("notch 1 centre, Hz", NOTCH_WING_HZ_26E, NOTCH_WING_HZ, "covers both fits"),
    ("notch 1 width, Hz", NOTCH_WING_BW_HZ_26E, NOTCH_WING_BW_HZ, "union of bands"),
]


def _fmt(v, name):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return f"{'--':>12}"
    if "margin" in name or "effectiveness" in name:
        return f"{v:12.3f}" if "effectiveness" in name else f"{v:+12.1%}"
    if "life" in name:
        return f"{v:12.1e}"
    return f"{v:12.2f}"


def delta_report():
    print()
    _hr()
    print("6. DELTA AGAINST THE 26E — 26E live from fischer26e_flutter, 26E-LE, cause")
    _hr()
    print(f"  {'quantity':<40}{'26E (frozen)':>12}{'26E-LE':>12}   cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name[:39]:<40}{_fmt(a, name)}{_fmt(b, name)}   {cause}")
    print()
    say(f"MASS: this module replaces no pd.MASS_ITEMS row. The wing and tail rows are the 26E's frozen common parts "
        f"(basis '{pd.MASS_BASIS[flutter26e.WING_ROW_NAME_L1]}' / '{pd.MASS_BASIS[flutter26e.TAIL_NAME_L1]}'); the "
        f"parent's bottom-up build-ups read {flutter26e.M_WING_TOTAL:.3f} kg against the row's "
        f"{flutter26e.WING_ROW_L1:.3f} ({flutter26e.WING_VS_L1:+.2%}) and {flutter26e.M_TAIL_TOTAL:.3f} against "
        f"{flutter26e.TAIL_ROW_L1:.3f} ({flutter26e.TAIL_VS_L1:+.2%}), both inside `lam`'s weighing band. The tray "
        f"hanger hardware ({N_TRAY_BOLTS} x M{D_TRAY_BOLT * 1000:.0f}) is inside layer 1's forward-module row until "
        f"`install` builds it.")


# ═══════════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_flutter selfcheck {n}: {msg}")

    tol = 1e-9
    # 1. bindings
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    ok(abs(V_D - sd.V_D) < 1e-12 and abs(V_FLUT_REQ - FLUTTER_SPEED_FACTOR * V_D) < 1e-12, "V_D / requirement not layer 2's")
    ok(V_D < V_D_26E and V_FLUT_REQ < V_FLUT_REQ_26E, "the derivative's V_D is not lower (the premise of this file)")
    ok(abs(M_PYLON - pd26e.MAST_GIMBAL_MASS) < 1e-12 and abs(Y_PYLON - pd26e.Y_MAST_GIMBAL) < 1e-12,
       "the pod is not the parent's pod")
    # 2. DERIVATIVE IDENTITY: the wrappers at the parent's inputs reproduce the parent
    ok(len(PTS_FULL) == len(flutter26e.point_masses()) and len(PTS_NOMAST) == len(PTS_FULL) - 1,
       "point list: exactly the pod removed")
    bh, th = wing_modes_le(PTS_FULL)
    ok(all(abs(a["f"] / b["f"] - 1) < tol for a, b in zip(bh, MODES_FULL_HI[0])) and
       all(abs(a["f"] / b["f"] - 1) < tol for a, b in zip(th, MODES_FULL_HI[1])), "wing_modes_le != flutter26e.MODES_HI")
    W0 = flutter26e.WING_MODEL
    ok(MODEL_FULL_CHECK.n == W0.n, "model size")
    for i in range(W0.n):
        for j in range(W0.n):
            ref = max(abs(W0.M[i][j]), 1e-12)
            ok(abs(MODEL_FULL_CHECK.M[i][j] - W0.M[i][j]) <= tol * ref, f"generalised mass [{i}][{j}] differs")
        ok(abs(MODEL_FULL_CHECK.K[i][i] / W0.K[i][i] - 1) < tol, f"generalised stiffness [{i}] differs")
    p_test = complex(-1.0, 2 * math.pi * F1_BEND)
    ok(abs(MODEL_FULL_CHECK.det(p_test, V_D, RHO_SL) - W0.det(p_test, V_D, RHO_SL)) < 1e-9 * max(abs(W0.det(p_test, V_D, RHO_SL)), 1e-30),
       "flutter determinant differs at a test point")
    ok(abs(TIP_DEFL_26E_CHECK - flutter26e.TIP_DEFL_HI) < 1e-15, "tip_deflection_box_le != flutter26e.TIP_DEFL_HI on the 26E's loads")
    ok(abs(tip_deflection_box_le(_YS_26E, _MO_26E, E_SKIN_LO) - flutter26e.TIP_DEFL_LO) < 1e-15, "and at the soft bound")
    ok(abs(V_FLUT_TAIL - flutter26e.V_FLUT_TAIL) < tol and abs(F_FLUT_TAIL - flutter26e.F_FLUT_TAIL) < tol,
       "tail re-sweep does not reproduce the parent's flutter point")
    ok(abs(flutter26e.G_tube_to_close(TAIL_G_ROWS, target=V_FLUT_REQ_26E)[0] / G_TUBE_CLOSE_26E - 1) < tol,
       "G_tube_to_close at the parent's target != the parent's closure")
    # the gust spectrum wrapper at the 26E's station, V_C and mass reproduces the parent's bins
    _chk = [(T_STATION_S_26E * flutter26e.GUST_N0 * (flutter26e.GUST_P1 * math.exp(-U0 / flutter26e.GUST_B1)
                                                      + flutter26e.GUST_P2 * math.exp(-U0 / flutter26e.GUST_B2)))
            for U0 in (0.0, flutter26e.GUST_U_MAX)]
    ok(abs((_chk[0] - _chk[1]) - GUST_CYCLES_PER_SORTIE_26E) < 1e-6, "parent's gust total reproduced from its constants")
    ok(abs(gust_exceedances_per_sortie_le(0.0) / flutter26e.gust_exceedances_per_sortie(0.0) - T_STATION_S / T_STATION_S_26E) < tol,
       "gust exceedances scale with the station leg")
    # 3. eigenvalues real positive, ordered; the masts-off fit moves the right way
    for md in MODES_NOMAST_HI[0] + MODES_NOMAST_HI[1] + MODES_NOMAST_LO[0] + MODES_NOMAST_LO[1]:
        ok(math.isfinite(md["f"]) and md["f"] > 0 and md["gm"] > 0, "masts-off mode not real positive")
    ok(MODES_NOMAST_HI[0][0]["f"] < MODES_NOMAST_HI[0][1]["f"] < MODES_NOMAST_HI[0][2]["f"], "masts-off bending ordered")
    ok(F1_BEND_NOMAST_LO < F1_BEND_NOMAST < F1_BEND_NOMAST_HI, "masts-off band brackets its published value")
    ok(F1_BEND_NOMAST_HI > F1_BEND_HI and F1_BEND_NOMAST_LO > F1_BEND_LO, "removing mass does not raise first bending")
    ok(sum(m["gm"] for m in MODES_NOMAST_HI[0][:1]) < sum(m["gm"] for m in MODES_FULL_HI[0][:1]), "masts off: less generalised mass")
    # 4. flutter: verdicts computed, limiting behaviour
    ok(V_FLUT_NOMAST is not None and V_FLUT_NOMAST > 0 and F_FLUT_NOMAST > 0, "masts-off flutter point found")
    ok(V_FLUT_BIND == min(v for v in (V_FLUT_WING, V_FLUT_NOMAST, V_FLUT_TAIL) if v is not None), "binding case is the lowest")
    ok(FLUTTER_MET == (V_FLUT_BIND >= V_FLUT_REQ) and WING_MET == (V_FLUT_WING >= V_FLUT_REQ), "flutter verdicts computed")
    ok(MARGIN_WING > MARGIN_WING_26E and MARGIN_TAIL > MARGIN_TAIL_26E, "a lower V_D does not widen the margin")
    V_soft = wing_flutter_model_le(PTS_NOMAST, gj_scale=0.5).flutter_speed(V_FLUT_NOMAST, dV=2 * DV_WING)[0]
    ok(V_soft is not None and V_soft < V_FLUT_NOMAST, f"halving GJ does not lower the masts-off flutter speed ({V_soft})")
    ok(G_TUBE_CLOSE is not None and G_TUBE_BAND[0] <= G_TUBE_CLOSE <= G_TUBE_BAND[-1], "closure G inside the band")
    ok(G_TUBE_CLOSE < G_TUBE_CLOSE_26E, "a lower requirement does not lower the closing G")
    ok(F_TAIL_PITCH_MIN < F_TAIL_PITCH and TAIL_PITCH_ACCEPT[0] < TAIL_PITCH_ACCEPT[1], "pitch floor below the prediction")
    ok(DIV_MET == (V_DIV >= V_FLUT_REQ) and V_DIV / V_D > V_DIV / V_D_26E, "divergence ratio rises with a lower V_D")
    ok(ROLL_EFF_VD > ROLL_EFF_VD_26E and ROLL_EFF_VC > ROLL_EFF_VD, "roll effectiveness ordering")
    ok(abs(DI_NOSE - (sd.I_NOSE_IN - sd.I_NOSE_OUT)) < tol, "nose inertia delta is layer 2's")
    # 5. deflection: band ordered, linear in moment, governing >= full set
    ok(TIP_DEFL_MIN < TIP_DEFL_HI < TIP_DEFL_LO < TIP_DEFL_MAX, "deflection band ordered")
    ok(abs(tip_deflection_box_le(_YS_GOV, [2 * M for M in _MO_GOV]) - 2 * TIP_DEFL_HI) < 1e-12, "deflection linear in moment")
    ok(abs(tip_deflection_box_le(_YS_GOV, _MO_GOV, E_scale=2.0) * 2 - TIP_DEFL_HI) < 1e-12, "deflection inversely linear in E")
    ok(tip_deflection_box_le(_YS_GOV, [0.0] * len(_MO_GOV)) == 0.0, "zero moment, zero deflection")
    ok(TIP_DEFL < TIP_DEFL_SD_LE, "the full box deflects less than layer 2's caps-only read-back")
    ok(_MO_GOV[0] >= _MO_FULL[0] - tol, "the governing case carries at least the full set's root moment")
    # 6. fatigue: Miner monotone and linear, limits
    for pnt in FATIGUE_POINTS:
        D1, D2 = miner_le(N_SORTIES_LIFE, pnt), miner_le(2 * N_SORTIES_LIFE, pnt)
        ok(D2 >= D1 and abs(D2 - 2 * D1) <= 1e-9 * max(D2, 1e-300), f"Miner not monotone/linear ({pnt})")
        ok(miner_le(0, pnt) == 0.0, f"no sorties, no damage ({pnt})")
    ok(FATIGUE_MET == (LIFE_MIN >= N_SORTIES_LIFE), "fatigue verdict computed")
    ok(abs(M_PER_G_LE / M_PER_G_26E - sd.M_ROOT_LIM / sd.M_ROOT_LIM_26E * sd26e.N_LIMIT_POS / N_LIMIT_POS) < tol, "per-g scaling")
    ok(abs(sd.wing_loads(2.0)[3][0] - 2 * sd.wing_loads(1.0)[3][0]) < 1e-6, "root moment linear in n (per-g stress basis)")
    ok(P_PACK_LAUNCH > P_PACK_LAUNCH_26E_PUBLISHED and abs(P_PACK_LAUNCH_26E_CORRECTED / P_PACK_LAUNCH_26E_PUBLISHED
                                                              - sd26e.A_RAIL_SHOE / pd26e.launch_case()["a_g"]) < tol,
       "UPSTREAM 1: the corrected pack launch load is the peak/mean ratio on the published one")
    ok(abs(L_TAIL_TRIM_PER_G_26E_CORRECTED / L_TAIL_TRIM_PER_G_26E_PUBLISHED - SF_ULT) < tol, "UPSTREAM 2: the correction is SF_ULT")
    ok(abs(sd26e.tail_load_ult()[0] - SF_ULT * (sd26e.tail_load_ult()[1] + sd26e.tail_load_ult()[2])) < 1e-9,
       "UPSTREAM 2 premise: tail_load_ult returns limit components under an ultimate total")
    ok(LIFE_BOOM_26E_CORRECTED < LIFE_BOOM_26E_PUBLISHED, "the corrected boom life is shorter")
    ok(abs(P_TRAY_LAND * SF_ULT - sd.P_FWD_TRAY_LAND_ULT) < tol and P_TRAY_DOWN_ULT >= sd.P_TRAY_DOWN, "tray vertical ultimate")
    ok(0 < P_TRAY_LAUNCH / P_TRAY_FWD_ULT < 1 and 0 < P_TRAY_LAND / P_TRAY_DOWN_ULT < 1, "tray cycles below the ultimates they are sized to")
    ok(GUST_CYCLES_PER_SORTIE > GUST_CYCLES_PER_SORTIE_26E, "the longer station leg has more gust cycles")
    ok(SORTIES_PER_DAY > 0 and DAYS_TO_LIFE > 0, "sortie rate")
    # 7. notch and GVT
    ok(NOTCH_WING_HZ - NOTCH_WING_BW_HZ / 2 <= F1_BEND_LO and NOTCH_WING_HZ + NOTCH_WING_BW_HZ / 2 >= F1_BEND_NOMAST_HI,
       "notch 1 does not cover both fits")
    ok(all(lo <= f <= hi for _n, f, lo, hi in GVT_LINES), "a GVT prediction sits outside its own band")
    ok(F1_BAND == (F1_BEND_LO, F1_BEND_HI), "F1_BAND export")
    # 8. bookkeeping
    ok(all((a is None or isinstance(a, float) and math.isnan(a) or math.isfinite(a)) and math.isfinite(b)
           for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "every requirement carries a number")
    ok(len(ASSUMPTIONS) >= 5 and len(PARENT_API_FINDINGS) == 3 and len(UPSTREAM_FINDINGS) == 2, "lists complete")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"forward tray hangers: {N_TRAY_BOLTS} x M{D_TRAY_BOLT * 1000:.0f} (the pylon pad's insert class) bearing in a "
     f"{T_TRAY_LUG * 1000:.0f} mm lug (sd26e.T_FITTING), laminate cycles on the ratio to the crash ultimate",
     "no hanger exists yet; `install`/`lam` replace the hardware and R-SD-LE-5 sizes it"),
    (f"the parent's S-N curves (laminate 1 - {flutter26e.K_SN_LAMINATE:.2f} log10 N; bolts EN 1993-1-9) and Press-Steiner "
     f"constants (N0 {flutter26e.GUST_N0:.1f} Hz, b1 {flutter26e.GUST_B1:.1f}, b2 {flutter26e.GUST_B2:.1f} m/s)",
     "inherited, not re-derived; `lam`'s coupons (R-FLUT-FAT-1) replace the laminate slope"),
    (f"reefed opening {N_OPEN_REEFED:.0f} g and landing {N_LAND_AIRFRAME:.0f} g on the airframe (the parent's)",
     "`rec` sets both at the EW-fit mass; the tray's landing load is layer 2's 6 g pack rule"),
    (f"skin-restraint band and E_SCATTER {E_SCATTER:.0%} (the parent's), GVT_TOL {GVT_TOL:.0%}",
     "the bands on f1, the proof test and the GVT acceptance"),
    ("the masts-off fit keeps `lam`'s pylon hardpoint and the servo on the wing; only the pod leaves",
     "the hardpoint is structure; the pod is the LRU the workshop swap removes"),
    ("sweep ceilings at the parent's ratios to V_D (wing 10x, tail 6x) at the parent's steps (2.5 / 1.0 m/s)",
     "the same resolution as the 26E's sweep; the flutter points are crossings interpolated between steps"),
]


def main():
    wing_report()
    deflection_report()
    tail_report()
    fatigue_report()
    requirements_report()
    findings_report()
    delta_report()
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
    print("STATUS OF THE LAYER-2 REQUIREMENT THIS FILE CLOSES")
    _hr()
    say(f"R-SD-LE-12  V_flutter >= {V_FLUT_REQ:.2f} m/s EAS: wing {V_FLUT_WING:.1f}, wing masts-off {V_FLUT_NOMAST:.1f}, tail "
        f"{V_FLUT_TAIL:.1f} -> {'MET' if FLUTTER_MET else 'FAILED'} by {FLUTTER_MARGIN_PCT:+.0%} on the binding "
        f"{BINDING}; OPEN on the tube's G (R-FLUT-LE-3), as the 26E's R-SD-FLUT-1 is.")
    say(f"R-SD-LE-6   the tray launch path's fatigue is integrated: {LIFE['tray_hanger_lam']:.1e} sorties on the ASSUMED "
        f"hanger; `install` replaces the hardware, `ops` the count.")
    say(f"R-SD-LE-1   the proof-test prediction for the governing fit replaces layer 2's {TIP_DEFL_SD_LE * 1000:.0f} mm "
        f"caps-only read-back: {TIP_DEFL * 1000:.0f} mm ({TIP_DEFL_MIN * 1000:.0f}-{TIP_DEFL_MAX * 1000:.0f}).")


if __name__ == "__main__":
    main()
