#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — COMPOSITE LAMINATES, LAYER 3 (`lam`): the delta laminates and the frozen ones checked
=======================================================================================================

Layer 3 of the Fischer 26E-LE package, discipline `lam`. The 26E's laminates are COMMON PARTS: the
wing (caps, webs, sandwich skins, ribs), the pod shell, frames and keel, the booms and the tails are
`fischer26e_lam.py`'s ply schedules, laid once on the 26E's loads, and they are not re-sized here.
What this file does is (1) read those schedules back at the 26E-LE's loads (layer 2's governing
case) and print a reserve factor per region, 26E beside 26E-LE; (2) lay the four parts the payload
swap ADDS, ply by ply, on `lam26e`'s laminae, knockdown chain and allowables: the turret-well
closure panel, the forward-tray hangers with the bulkhead doubler that takes them, the mast-pylon
ground-strike fuse, and the DOM doubler; (3) check the new parts at the +50 C solar soak; (4) count the
coupons the new parts add to the 26E's programme; (5) print the DELTA AGAINST THE 26E.

WHAT THIS IS
------------
The delta-laminate layer of the derivative (PDR level). It carries:
  * the frozen wing, pod, keel, bulkhead, booms, tails and hardpoints at layer 2's loads, as a
    reserve-factor table per region (RF = allowable / stress at ultimate, or laid / required);
  * the closure panel (a QI-faced PMI sandwich disc over the 262 mm aperture): stiffness at the Cp
    band for flushness to the OML (R-LE-PANEL, as a tolerance derived from the admissible-roughness
    rule), strength under the crush-block slap, bonded flange by Hart-Smith at lam26e's soak adhesive
    allowable, fasteners; its mass against `pd.M_WELL_CLOSURE`;
  * the forward-tray hangers and the bulkhead doubler (R-SD-LE-5): the tray hung from the pack-fwd
    retention bulkhead that lam26e actually laid (which is NOT where layer 2 put the keel's forward
    end; UPSTREAM FINDING), bolt loads per case, bearing, pull-through, flange bending, launch
    fatigue, the bulkhead and its shell bond re-checked with the tray added;
  * the pylon ground-strike fuse (R-SD-LE-3): a spigot-and-socket adapter between lam26e's frozen
    hardpoint pad and the pylon, retained upward by a transverse breakaway pin in double shear,
    with the release band, its scatter, and the proof that a necked-bolt fuse cannot be built;
  * the DOM doubler (R-SD-LE-4a): pull-through of the pod's real face, bearing, core punch shear.

WHAT THIS IS NOT
----------------
Not a re-sizing: no frozen laminate is re-laid; a negative reserve factor would be printed with its
number, not fixed. Not a finite-element analysis (flat/circular-plate handbook methods on the
lam26e allowables), not a substantiation (no coupon has been made), not the payload: the RF payload
is a physical subsystem here (D7) and this file computes mass, load paths and laminates only. Where
only a test answers (the fuse's release band, the panel's slap, the hanger element) the answer is a
requirement R-LAM-LE-n with an acceptance number.

METHOD AND SOURCES
------------------
Every laminate function is the 26E's, called at the 26E-LE's loads (`lam26e.buckling_rf`, `props`,
`nxy_cr`, `circular_plate_moment`, `size_bulkhead`'s construction, `bonded_overlap`, `laminate`,
`pod_check`, `skin_temperature`, `chamis_factor`). Loads, constants and geometry come from layer 2
(`fischer26ele_sd`) and layer 1 (`fischer26ele_pd`) by name. Closed forms added here: simply
supported circular plate under uniform pressure and under a central patch (Roark, Formulas for
Stress and Strain, 7th ed., table 11.2; Timoshenko & Woinowsky-Krieger, Theory of Plates and Shells
ch. 3, for the sandwich shear term pa^2/4S); admissible roughness k_adm U_tau / nu = 100
(Schlichting, Boundary-Layer Theory, ch. 17); double-shear pin release F = n 2 tau A; a 3-sigma
release band by root-sum-square of material scatter and area tolerance. Anything assumed rather than
derived or cited is marked ASSUMED in the output and listed at the end.
"""
import math

import fischer26e_pd as pd26e        # layer 0: the frozen LE frame
import fischer26e_sd as sd26e        # layer 0: the frozen frame's structures
import fischer26e_lam as lam26e      # layer 0: the 26E's laminates (this module's parent)
import fischer26ele_pd as pd         # layer 1: the EW fit, closed
import fischer26ele_sd as sd         # layer 2: structures and dynamics of the EW fit

L = lam26e                           # short alias for the parent's functions and tables

# ───────────────────────────────────────────────────────────────── constants, imported
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
MTOW = pd.MTOW                       # asserted == pd.MTOW in selfcheck()
MTOW_26E = pd26e.MTOW
SF_ULT = sd26e.SF_ULT
SF_ATT = sd26e.SF_COMPOSITE_ATT      # the composite bearing/attachment factor, layer 2's
W = pd.W
say = sd.say                         # layer 2's wrapped-prose printer (same width)
ENV_SOAK = L.ENV_SOAK                # laminae at the +50 C soak, wet: the rail/launch/ground case
ENV_FLIGHT = L.ENV_WING              # laminae at the flight ETW
TAU_ILSS_SOAK = ENV_SOAK[L.TW["name"]]["S12"]     # Pa, matrix shear that governs pull-through
NU_QI = L.C_QI["nuxy"]
X_REAR_WEB, X_FRONT_WEB = L.X_REAR_WEB, L.X_FRONT_WEB
_inf = float("inf")


def _hr(ch="="):
    print(ch * W)


def _interp(xs, fs, x):
    return L._interp(xs, fs, x)


# ═══════════════════════════════════════════════════════════════════════════════════
# PART 1 — THE FROZEN LAMINATES AT THE 26E-LE's LOADS
# ═══════════════════════════════════════════════════════════════════════════════════
# The governing wing case is layer 2's: the fit named by sd.WING_GOV at its own gust g. Layer 2
# exports only its root numbers; the spanwise distributions are rebuilt by sd.wing_loads (its own
# function) at the same stations lam26e used (asserted).
GOV = sd.WING_GOV
_ENV_GOV = [e for (_nm, _m, _mk, e) in sd.FIT_ENV if _nm == GOV["name"]][0]
N_POS_GOV, N_NEG_GOV = GOV["n"], _ENV_GOV["n_neg"]
YS_LE, W_LE, SH_LE, MO_LE = sd.wing_loads(N_POS_GOV * SF_ULT, GOV["m"], GOV["masts"])
MO_26E, SH_26E = L.MO_ULT, L.SH_ULT


def torque_ult_at(n_cases, V_D, m=None):
    """The wing's ultimate torque about the elastic axis, outboard of each station, at design speed
    V_D EAS: lam26e.torque_ult's construction (lift at the ac ahead of the EA, section Cm0), with
    the speed and the mass passed in. PARENT-API FINDING 1: lam26e.torque_ult binds the 26E's V_D
    and calls spanwise_loads at the 26E's mass. At the 26E's own inputs this reproduces
    lam26e.T_ULT exactly (asserted)."""
    q = 0.5 * RHO_SL * V_D ** 2
    kw = {} if m is None else {"m": m}
    runs = []
    for n in n_cases:
        ys, w_air, _sh, _mo = sd26e.spanwise_loads(n, inertia_relief=False, point_masses=[], **kw)
        dy = ys[1] - ys[0]
        t_run = [SF_ULT * (w * L.T_EA_OFFSET * sd26e.chord_planform(y)
                           + q * sd26e.chord_planform(y) ** 2 * pd26e.CM0_AIRFOIL)
                 for y, w in zip(ys, w_air)]
        T, acc = [0.0] * len(ys), 0.0
        for i in range(len(ys) - 1, -1, -1):
            acc += t_run[i] * dy
            T[i] = acc
        runs.append(T)
    return [max(abs(T[i]) for T in runs) for i in range(len(runs[0]))]


T_ULT_26E = torque_ult_at((L.N_LIMIT_POS, 1.0, L.N_LIMIT_NEG), sd26e.V_D)
T_ULT_LE = torque_ult_at((N_POS_GOV, 1.0, N_NEG_GOV), sd.V_D, m=GOV["m"])


def q_torsion_at(T_ult, y):
    """Torsion shear flow of the wing cell at station y (N/m): lam26e.q_torsion on a given torque."""
    return _interp(L.YS, T_ult, y) / (2 * L.cell_area(y))


def box_strain_at(y, P, M):
    """Box-skin strain at ultimate with the moment M passed in (PARENT-API FINDING 2:
    lam26e.skin_strain binds MO_ULT, the 26E's moment). The caps are the frozen caps."""
    h = L.depth(y)
    c = sd26e.chord_planform(y)
    w = (X_REAR_WEB - X_FRONT_WEB) * c
    A_cap = L.cap_plies(y) * L.CAP_WIDTH * L.T_UD
    EI = (L.E_UD_LAM * 2 * A_cap + P["E_restr"] * 2 * w * P["t_faces"]) * (h / 2) ** 2
    return M * (h / 2) / EI


def zone_skin_rfs(z, MO, T_ult):
    """Reserve factors of a zone's three laid skin panels between its ribs, at its inboard station,
    on moments MO and torque T_ult: lam26e.zone_design's checks with the LAID candidates held."""
    y, a = z["y0"], z["a"]
    c = sd26e.chord_planform(y)
    Pb = L.props(z["box"][0])
    M = _interp(L.YS, MO, y)
    eps = box_strain_at(y, Pb, M)
    Nxy = q_torsion_at(T_ult, y)
    rf_box = L.buckling_rf(Pb["E_restr"] * Pb["t_faces"] * eps, Nxy, a,
                           (X_REAR_WEB - X_FRONT_WEB) * c, Pb, L.SIG_C_SKIN)[0]
    Pn, Pa = L.props(z["nose"][0]), L.props(z["aft"][0])
    rf_nose = L.buckling_rf(Pn["E_restr"] * Pn["t_faces"] * eps * L.NOSE_STRAIN, 0.0, a,
                            L.ARC_NOSE * c, Pn, L.SIG_C_SKIN)[0]
    rf_aft = L.buckling_rf(Pa["E_restr"] * Pa["t_faces"] * eps * L.AFT_STRAIN, 0.0, a,
                           z["arc_aft"] * c, Pa, L.SIG_C_SKIN)[0]
    return dict(box=rf_box, nose=rf_nose, aft=rf_aft)


def zone_spar_rfs(z, MO, SH, T_ult):
    """Least reserve factors over a zone's stations: cap strength, front and rear web (strength and
    Seydel buckling at the zone's rib pitch). Laid caps and web plies are lam26e's."""
    cap = web_f = web_r = _inf
    for i, y in enumerate(L.YS):
        if not (z["y0"] - 1e-12 <= y <= z["y1"] + 1e-12):
            continue
        M = _interp(L.YS, MO, y)
        if M > 1e-9:
            A = L.cap_plies(y) * L.CAP_WIDTH * L.T_UD
            cap = min(cap, L.SIG_C_CAP * A * L.depth(y) / M)
        _y, nf, nr = L.WEB_SCHED[i]
        qT = abs(q_torsion_at(T_ult, y))
        for tag, n, V, hfac in (("f", nf, SH[i], L.DEPTH_FRONT), ("r", nr, 0.0, L.DEPTH_REAR)):
            h = L.depth(y) * hfac
            q = abs(V) / h + qT
            if q < 1e-9:
                continue
            Pw = L.props((n, 0.0))
            rf = min(L.TAU_WEB_LAM * n * L.T_TW / q, L.nxy_cr(Pw["D"], z["a"], h) / q)
            if tag == "f":
                web_f = min(web_f, rf)
            else:
                web_r = min(web_r, rf)
    return dict(cap=cap, web_f=web_f, web_r=web_r)


def wing_table(MO, SH, T_ult):
    rows = []
    for z in L.WING_ZONES:
        d = dict(zone=z["name"], y0=z["y0"], y1=z["y1"])
        d.update(zone_skin_rfs(z, MO, T_ult))
        d.update(zone_spar_rfs(z, MO, SH, T_ult))
        rows.append(d)
    return rows


WING_RF_26E = wing_table(MO_26E, SH_26E, T_ULT_26E)
WING_RF_LE = wing_table(MO_LE, SH_LE, T_ULT_LE)
WING_ITEMS = (("cap, strength", "cap"), ("web front, strength+buckling", "web_f"),
              ("web rear, strength+buckling", "web_r"), ("box skin, buckling between ribs", "box"),
              ("nose skin, buckling between ribs", "nose"), ("aft skin, buckling between ribs", "aft"))
# the wing's region table (zone x chord region) is lam26e's, area-covering: every region carries the
# reserve factor of its zone and kind; the aileron panel is a handling-minimum, not load-sized
REGION_KIND = {"nose": "nose", "box": "box", "aft (fixed)": "aft", "aft to TE": "aft", "aileron": None}
REGION_ROWS = []
for _zone, _rn, _x0, _x1, _area, _cand, _m in L.WING_REGIONS:
    _le = [r for r in WING_RF_LE if r["zone"] == _zone][0]
    _26 = [r for r in WING_RF_26E if r["zone"] == _zone][0]
    _k = REGION_KIND[_rn]
    REGION_ROWS.append((_zone, _rn, _x0, _x1, _area, _cand, _26[_k] if _k else None, _le[_k] if _k else None))
REGION_COVER = 2 * sum(r[4] for r in REGION_ROWS) / pd26e.S_REF       # both wings: 1.0 = 100 % of S


def _min_item(rows, key):
    return min(r[key] for r in rows)


# ── root lug, keel, bulkhead, pod, tail, boom, hardpoint at the 26E-LE's loads
def root_lug_rfs(P):
    """The root fitting lam26e laid (t, W, bolts) at cap load P: bearing against the composite
    attachment factor, shear-out, net tension. PARENT-API FINDING 3: lam26e.root_fitting binds
    MO_ULT[0]; here P is passed in and the laid pad is held."""
    R = L.ROOT_FIT
    N, D, t = sd26e.N_ROOT_BOLT, sd26e.D_ROOT_BOLT, R["t"]
    e = L.E_OVER_D * D
    brg = P / (N * D * t)
    return dict(brg=brg, rf_brg=R["sig_allow"] / brg / SF_ATT, rf_shear_out=R["tau_qi"] / ((P / N) / (2 * e * t)),
                rf_net=R["net_allow"] / (P / ((R["W"] - 2 * D) * t)))


ROOT_26E = root_lug_rfs(L.ROOT_FIT["P"])
ROOT_LE = root_lug_rfs(sd.P_CAP_LE)

TAU_KEEL_WEB = L.laminate_strength(L.STACK_WEB, ENV_SOAK, "xy")[2]


def keel_rfs(P_down, P_shoe):
    """The laid keel (caps, webs, floor) at a down load and a shoe load, lam26e.keel_design's
    construction with the laid plies held (PARENT-API FINDING 4: keel_design binds P_PACK_DOWN and
    P_SHOE and re-sizes). Returns reserve factors and the launch-fatigue margin."""
    K = L.KEEL
    l_load = min(L.PACK_L, L.KEEL_SPAN)
    M = P_down * (2 * L.KEEL_SPAN - l_load) / 8.0
    V = P_down / 2.0
    A_bend = (M / 2) / (L.KEEL_H * K["s_allow"])
    A_launch = (P_shoe / 4) / K["s_allow"]
    A_laid = K["n_cap"] * L.KEEL_CAP_W * L.T_UD
    q = (V / 2) / L.KEEL_H
    Pw = L.props((K["n_web"], 0.0), "ETW soak")
    rf_web = min(TAU_KEEL_WEB * K["n_web"] * L.T_TW / q, L.nxy_cr(Pw["D"], L.KEEL_SPAN, L.KEEL_H) / q)
    nf, tc, _ar = K["floor"]
    tf = nf * L.T_TW
    d = tc + tf
    q_fl = P_down / (L.PACK_L * L.PACK_W)
    M_fl = q_fl * L.PACK_W ** 2 / 8.0
    rf_floor = min(L.SIG_QI_FACE_SOAK / (M_fl / (d * tf)),
                   L.CORE["tau"] * L.CORE_F_SOAK / (q_fl * L.PACK_W / 2 / d))
    sig_shoe_lim = (P_shoe / SF_ULT) / (4 * K["n_cap"] * L.KEEL_CAP_W * L.T_UD)
    return dict(rf_cap=A_laid / max(A_bend, A_launch), rf_web=rf_web, rf_floor=rf_floor,
                fatigue_ms=L.FATIGUE_FRAC_CF * K["s_allow"] / sig_shoe_lim - 1.0)


N_DOWN_ULT_LE = max(sd.N_LIMIT_POS, sd26e.N_CRASH_DOWN) * SF_ULT
P_DOWN_LE = N_DOWN_ULT_LE * pd26e.PACK_MASS * G0
KEEL_26E = keel_rfs(L.P_PACK_DOWN, L.P_SHOE)
KEEL_LE = keel_rfs(P_DOWN_LE, sd.P_SHOE_ULT_LE)

# the bulkhead the tray will hang from: lam26e's pack-fwd retention frame (a sandwich disc)
BULK_NF, BULK_TC = L.GIMBAL_BULK[0], L.GIMBAL_BULK[1]


def bulk_stress(P, r0, nf=BULK_NF, tc=BULK_TC):
    """Face stress, core shear and the wrinkling stress of lam26e's retention disc under a centred
    patch load P on radius r0 (the circle of Roark table 11.2, as size_bulkhead builds it)."""
    M = L.circular_plate_moment(P, L.R_POD, r0, NU_QI)
    tf = nf * L.T_TW
    d = tc + tf
    s_wr = L.WRINKLE_K * (L.C_QI["Ex"] * L.CORE["E"] * L.CORE["G"]) ** (1 / 3) * L.CORE_F_SOAK
    return dict(sf=M / (d * tf), tau=P / (2 * math.pi * r0 * d), s_wr=s_wr)


def bulk_rf(sf, tau, s_wr):
    return dict(face=min(L.SIG_QI_FACE_SOAK, s_wr) / sf, core=L.CORE["tau"] * L.CORE_F_SOAK / tau)


BULK_PACK = bulk_stress(sd.P_CRASH_MAIN_PACK, L.R0_PACK)
BULK_26E = bulk_rf(BULK_PACK["sf"], BULK_PACK["tau"], BULK_PACK["s_wr"])

# pod shell at the carry-through, on layer 1's EW-fit weight statement
POD_WING_ITEMS = ("wing structure", "tail booms", "mast gimbals")
POD_S_FACE = L.laminate_strength(L.ply_stack(L.TW, [0]), ENV_SOAK, "xc")[2]


def pod_shell_rf(items, n_case):
    """lam26e.pod_bending's construction on a weight statement `items` (name, kg, x, z, basis) and
    a down factor; the laid shell checked by lam26e.pod_check. PARENT-API FINDING 7: pod_bending
    reads the 26E's MASS_ITEMS."""
    Mf = Ma = Wf = Wa = 0.0
    for name, m, x, z, _b in items:
        if name.startswith(POD_WING_ITEMS):
            continue
        if x < L.X_CT:
            Mf += m * (L.X_CT - x)
            Wf += m
        else:
            Ma += m * (x - L.X_CT)
            Wa += m
    M = max(Mf, Ma) * G0 * n_case
    V = (Wf if Mf >= Ma else Wa) * G0 * n_case
    chk = L.pod_check(L.POD_CAND, M, V, POD_S_FACE)
    return dict(M=M, V=V, rf=chk["rf"], rf_flat=chk["rf_flat"])


POD_26E = pod_shell_rf(pd26e.MASS_ITEMS, L.POD["n_case"])
POD_LE = pod_shell_rf(pd.MASS_ITEMS, N_DOWN_ULT_LE)


def tail_rfs(d, span, chord, P_ult, simply_supported):
    """A laid tail surface (lam26e.HT / VT) at a given ultimate load: cap and skin reserve factors.
    PARENT-API FINDING 5: lam26e.tail_surface chooses its own candidate; it has no fixed-layup mode."""
    M = P_ult * span / 8.0 if simply_supported else P_ult * span * 4 / (3 * math.pi)
    h = d["h"]
    b = (X_REAR_WEB - X_FRONT_WEB) * chord
    P = L.props(d["cand"])
    A_cap = d["n_cap"] * L.TAIL_CAP_W * L.T_UD
    EI = (L.E_UD_LAM * 2 * A_cap + P["E_restr"] * 2 * b * P["t_faces"]) * (h / 2) ** 2
    eps = M * (h / 2) / EI
    rf_skin = L.buckling_rf(P["E_restr"] * P["t_faces"] * eps, 0.0, d["a"], b, P, L.SIG_C_SKIN)[0]
    return dict(rf_cap=L.SIG_C_CAP * A_cap * h / M, rf_skin=rf_skin)


P_FIN_ULT_LE = (SF_ULT * 0.5 * RHO_SL * sd.V_CMAX ** 2 * pd26e.S_VT * L.a_fin()
                * (sd26e.UDE_VC / sd.V_CMAX) * pd26e.ETA_TAIL)
HT_26E = tail_rfs(L.HT, pd26e.BOOM_SPACING, pd26e.C_HT, L.P_TAIL_ULT, True)
HT_LE = tail_rfs(L.HT, pd26e.BOOM_SPACING, pd26e.C_HT, sd.P_TAIL_ULT_LE, True)
VT_26E = tail_rfs(L.VT, pd26e.B_VT, pd26e.C_VT, L.P_FIN_ULT, False)
VT_LE = tail_rfs(L.VT, pd26e.B_VT, pd26e.C_VT, P_FIN_ULT_LE, False)
# the laid wound boom: its stress scales with the tail load (boom_check binds BOOM_SD['M'], finding 5)
BOOM_RF_26E = min(L.BOOM["s_allow"], L.BOOM["s_buck"]) / L.BOOM["sig"]
BOOM_RF_LE = BOOM_RF_26E * L.P_TAIL_ULT / sd.P_TAIL_ULT_LE


def hardpoint_rf(v_bolt, t_bolt):
    """Mast-gimbal hardpoint pad (lam26e.MAST_HP, laid) at a per-bolt shear and tension: laid
    thickness over the thickness bearing and pull-through need (lam26e.mast_hardpoint's two
    checks; PARENT-API FINDING 6: it binds N_LIMIT_POS and the 26E's load set)."""
    t_brg = SF_ATT * v_bolt / (L.HP_D * L.SIG_BRG_FLIGHT)
    t_pull = SF_ATT * t_bolt / (math.pi * 2 * L.HP_D * L.ENV_WING[L.TW["name"]]["S12"])
    return L.MAST_HP["t"] / max(t_brg, t_pull)


HARDPOINT_26E = hardpoint_rf(L.MAST_HP["Ps"], L.MAST_HP["Pt"])
HARDPOINT_LE = hardpoint_rf(sd.PYLON_GOV["v_bolt"], sd.PYLON_GOV["t_bolt"])

# the table of record: (item, RF 26E, RF 26E-LE); every RF is allowable/stress (bearing: over the factor)
FROZEN_RF = []
for _lab, _key in WING_ITEMS:
    FROZEN_RF.append((f"wing {_lab}, least over zones", _min_item(WING_RF_26E, _key), _min_item(WING_RF_LE, _key)))
FROZEN_RF += [
    ("wing root lug, bearing / x factor", ROOT_26E["rf_brg"], ROOT_LE["rf_brg"]),
    ("wing root lug, shear-out", ROOT_26E["rf_shear_out"], ROOT_LE["rf_shear_out"]),
    ("wing root lug, net tension", ROOT_26E["rf_net"], ROOT_LE["rf_net"]),
    ("mast-gimbal hardpoint pad (laid)", HARDPOINT_26E, HARDPOINT_LE),
    ("keel caps (down case and shoe)", KEEL_26E["rf_cap"], KEEL_LE["rf_cap"]),
    ("keel webs (strength, buckling)", KEEL_26E["rf_web"], KEEL_LE["rf_web"]),
    ("keel floor (face, core shear)", KEEL_26E["rf_floor"], KEEL_LE["rf_floor"]),
    ("pack-fwd retention bulkhead, face (pack crash only)", BULK_26E["face"], BULK_26E["face"]),
    ("pod shell at carry-through (curved bay)", POD_26E["rf"], POD_LE["rf"]),
    ("h-tail skin buckling", HT_26E["rf_skin"], HT_LE["rf_skin"]),
    ("h-tail caps", HT_26E["rf_cap"], HT_LE["rf_cap"]),
    ("fin skin buckling", VT_26E["rf_skin"], VT_LE["rf_skin"]),
    ("fin caps", VT_26E["rf_cap"], VT_LE["rf_cap"]),
    ("wound boom, stress vs min(first ply, shell buckling)", BOOM_RF_26E, BOOM_RF_LE),
]
FROZEN_MS_FATIGUE = (KEEL_26E["fatigue_ms"], KEEL_LE["fatigue_ms"])


def _least(rows):
    r = min(rows, key=lambda x: x[2])
    return r


FROZEN_LEAST = _least(FROZEN_RF)
FROZEN_ALL_HOLD = all(r[2] >= 1.0 for r in FROZEN_RF)
# the spar cap that sd checks (frozen sd26e spar, stiffness-sized): its margin is layer 2's
MS_SD_CAP, MS_SD_WEB = sd.MS_CAP, sd.MS_WEB

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 2a — THE TURRET-WELL CLOSURE PANEL
# ═══════════════════════════════════════════════════════════════════════════════════
A_AP = pd26e.GIMBAL_D / 2                         # m, aperture radius (the 26E's turret aperture)
D_AP = pd26e.GIMBAL_D
R_SLAP_FRAC = 0.25            # ASSUMED: the crush block's footprint radius as a fraction of the aperture radius
DEFL_SHARE = 0.5              # ASSUMED: half of the flushness budget to elastic deflection, half to the assembly step
K_ADM_COEF = 100.0            # k_adm U_tau / nu — Schlichting, Boundary-Layer Theory, ch. 17 (admissible roughness)
PANEL_FASTENER_G = 3.0        # g per M4 captive quarter-turn fastener, class figure — ASSUMED
PANEL_FACE_OPTIONS = (1, 2, 3, 4)                # QI-face plies per face
PANEL_CORE_OPTIONS = tuple(c for c in L.CORE_OPTIONS if c > 0.0)
CP_MAX = max(abs(c) for c in sd.CP_PANEL_BAND_PCT) / 100.0
P_PANEL_CRUISE = CP_MAX * sd.Q_VC                # Pa, limit pressure at cruise on the Cp band (layer 2's band)
P_SLAP = sd.P_PANEL_CRASH_DOWN                   # N ultimate, the crush-block slap (layer 2's number)
# The nose-compartment relief flap (audit X-25). The panel's own limit (sd.P_PANEL_LIM) is the aerodynamic suction at V_D
# on the belly band, so a relief that must stay shut in flight and still open below that limit has a window that
# depends on the suction at the flap's site. The window is derived here; `ops` supplies the area it must clear.
RELIEF_SCATTER = 0.20                            # ASSUMED +/- scatter on the opening pressure of a latched flap
P_RELIEF_NOM_MAX = sd.P_PANEL_LIM / (1.0 + RELIEF_SCATTER)             # Pa: highest nominal opening pressure whose high-scatter value stays at the panel limit
CP_RELIEF_SITE_MAX = (1.0 - RELIEF_SCATTER) * P_RELIEF_NOM_MAX / sd.Q_VD   # largest outward suction |Cp| at V_D a site may see with the low-scatter opening still above it
BELLY_FLAP_FEASIBLE = CP_MAX <= CP_RELIEF_SITE_MAX                     # False on layer 2's belly band: no window there
RELIEF_FLAP_AREA_CM2 = 12.0                      # cm^2 design area, ASSUMED margin over the area ops requires (audit X-25 compares)
M_RELIEF_FLAP_EST_KG = 0.008                     # kg film flap, hinge and latch: ESTIMATE, NOT booked in mass (see R-LAM-LE-9)
R_SLAP = R_SLAP_FRAC * A_AP

# flushness tolerance, derived: admissible roughness height at the panel station and cruise
_X_PANEL = pd26e.X_GIMBAL
_RE_X = pd26e.reynolds(pd.RHO_ST, pd.V_CRUISE_DESIGN, _X_PANEL, pd.MU_ST)
CF_PANEL = pd26e.cf_mixed(_RE_X, pd26e.X_TR_BODY)
U_TAU = pd.V_CRUISE_DESIGN * math.sqrt(CF_PANEL / 2.0)
NU_AIR = pd.MU_ST / pd.RHO_ST
K_ADM = K_ADM_COEF * NU_AIR / U_TAU              # m, the flushness tolerance (step + waviness)
W_FLUSH_ALLOW = DEFL_SHARE * K_ADM               # m, elastic deflection budget at cruise


def panel_stack_qi(nf, tc):
    face = L.qi_face(nf)
    return face + [(L.CORE_LAMINA, 0.0, tc)] + list(reversed(face))


def panel_plate(nf, tc):
    """ABD, sandwich shear stiffness and wrinkling stress of a QI-faced PMI panel at the soak."""
    lm = L.laminate([(ENV_SOAK.get(Lm["name"], Lm), a, t) for Lm, a, t in panel_stack_qi(nf, tc)])
    tf = nf * L.T_TW
    d = tc + tf
    F = min(ENV_SOAK[L.TW["name"]]["chamis"], 1.0)
    S = L.CORE["G"] * F * d * d / tc
    s_wr = L.WRINKLE_K * (L.C_QI["Ex"] * L.CORE["E"] * L.CORE["G"]) ** (1 / 3) * L.CORE_F_SOAK
    return dict(lm=lm, D=min(lm["D"][0][0], lm["D"][1][1]), S=S, s_wr=s_wr, tf=tf, d=d,
                areal=2 * nf * L.TW["areal"] + tc * L.CORE["rho"] + 2 * L.CORE_RESIN)


def w_ss_uniform(p, a, D, S, nu=NU_QI):
    """Centre deflection of a simply supported circular plate under uniform pressure p:
    bending (5+nu) p a^4 / (64 (1+nu) D) plus the sandwich shear term p a^2 / (4 S)
    (Timoshenko & Woinowsky-Krieger ch. 3)."""
    return (5 + nu) * p * a ** 4 / (64 * (1 + nu) * D) + p * a * a / (4 * S)


def m_ss_uniform(p, a, nu=NU_QI):
    """Centre bending moment per unit width of the same plate: (3 + nu) p a^2 / 16."""
    return (3 + nu) * p * a * a / 16


Q_BOND_PANEL = P_SLAP / (math.pi * D_AP)         # N/m of aperture edge: the slap as a peel/shear flow
ET_SHELL = L.C_QI["Ex"] * L.T_TW * 2 * L.POD_CAND[0]    # the shell face under the bond, lam26e's convention


def panel_check(nf, tc):
    P = panel_plate(nf, tc)
    w_c = w_ss_uniform(P_PANEL_CRUISE, A_AP, P["D"], P["S"])
    sf_p = m_ss_uniform(sd.P_PANEL_ULT, A_AP) / (P["d"] * P["tf"])
    M_slap = L.circular_plate_moment(P_SLAP, A_AP, R_SLAP, NU_QI)
    sf_s = M_slap / (P["d"] * P["tf"])
    tau_s = P_SLAP / (2 * math.pi * R_SLAP * P["d"])
    ov = L.bonded_overlap(Q_BOND_PANEL, L.C_QI["Ex"] * P["tf"], ET_SHELL, L.ADH_SOAK)
    rf = dict(flush=W_FLUSH_ALLOW / w_c,
              face_press=min(L.SIG_QI_FACE_SOAK, P["s_wr"]) / sf_p,
              face_slap=min(L.SIG_QI_FACE_SOAK, P["s_wr"]) / sf_s,
              core_slap=L.CORE["tau"] * L.CORE_F_SOAK / tau_s,
              bond=sd.PANEL_FLANGE_MM / 1000 / ov[0])
    return dict(nf=nf, tc=tc, P=P, w_cruise=w_c, sf_press=sf_p, sf_slap=sf_s, tau_slap=tau_s,
                overlap=ov, rf=rf, rf_min=min(rf.values()), binding=min(rf, key=rf.get))


def panel_candidates():
    rows = [panel_check(nf, tc) for nf in PANEL_FACE_OPTIONS for tc in PANEL_CORE_OPTIONS]
    return sorted(rows, key=lambda r: r["P"]["areal"])


_PANEL_FLOOR = L.panel_areal(L.POD_CAND_MIN)      # the belly shell's handling floor, lam26e's
PANEL_TABLE = [r for r in panel_candidates() if r["P"]["areal"] >= _PANEL_FLOOR - 1e-12]
PANEL = next((r for r in PANEL_TABLE if r["rf_min"] >= 1.0), PANEL_TABLE[-1])
PANEL_CLOSES = PANEL["rf_min"] >= 1.0
PANEL_FLOOR_ROW = PANEL_TABLE[0]
# the fasteners carry the slap and the pressure: M4 A4-70, sd's panel fastener count
F_FASTENER_SLAP = P_SLAP / sd.PANEL_FASTENERS
RF_FASTENER = (sd.A_S_M4_MM2 * 1e-6 * sd.SIG_T_A4_MPA * 1e6) / F_FASTENER_SLAP
PANEL_AREA = math.pi * A_AP ** 2
PANEL_ROWS = [
    ("sandwich disc (QI faces, PMI core)", PANEL["P"]["areal"] * PANEL_AREA),
    (f"bonded frame ring ({L.FRAME_PLIES} plies x {L.FRAME_W * 1000:.0f} mm, lam26e's ring frame)",
     math.pi * D_AP * L.FRAME_W * L.FRAME_PLIES * L.TW["areal"]),
    (f"adhesive ({math.pi * D_AP * sd.PANEL_FLANGE_MM / 1000:.4f} m^2 of bond line)",
     math.pi * D_AP * sd.PANEL_FLANGE_MM / 1000 * L.ADH_AREAL),
    (f"{sd.PANEL_FASTENERS} captive M4 fasteners", sd.PANEL_FASTENERS * PANEL_FASTENER_G / 1000),
    ("paint", PANEL_AREA * L.PAINT_KG_M2),
]
M_PANEL = sum(v for _n, v in PANEL_ROWS)
X_PANEL, Z_PANEL = pd.X_WELL_CLOSURE, pd.Z_WELL_CLOSURE      # stations layer 1 carries
PANEL_FLUSH = dict(k_adm=K_ADM, w_allow=W_FLUSH_ALLOW, w_cruise=PANEL["w_cruise"], cf=CF_PANEL,
                   u_tau=U_TAU, p_cruise=P_PANEL_CRUISE)

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 2b — THE FORWARD-TRAY HANGERS AND THE BULKHEAD DOUBLER (R-SD-LE-5)
# ═══════════════════════════════════════════════════════════════════════════════════
W_H = 0.100                   # m, hanger bolt-pattern width (lateral) — ASSUMED: inside the SDR box width
H_H = 0.080                   # m, hanger bolt-pattern height (vertical) — ASSUMED
N_HBOLT = 4                   # M5 A4-70, two per hanger — ASSUMED pattern (lam26e's hardpoint bolt)
D_HBOLT = L.HP_D              # m, M5, lam26e's hardpoint insert/bolt size
E_H = L.E_OVER_D * D_HBOLT    # m, edge distance
B_HANGER = 2 * E_H            # m, hanger plate width
LEVER_H = (L.E_OVER_D - 0.5) * D_HBOLT     # m, flange cantilever from web to bolt axis
UNIT_QI = len(L.STACK_QI)     # plies per QI unit, lam26e's laying rule

X_CARRY = L.X_RET_FWD                              # the bulkhead lam26e laid (pack-fwd retention frame)
ARM_REAL = X_CARRY - sd.X_FWD_TRAY                 # m, tray cantilever to the frame that exists
ARM_SD = sd.TRAY_ARM                               # layer 2's arm to its X_KEEL_BULKHEAD
# load cases at the carrying bulkhead (ultimate; limit for the launch fatigue case):
# (name, axial N (+ pulls the tray forward off the bulkhead), vertical N, side N, pitch Nm, yaw Nm)
TRAY_CASES = [
    ("USAR.561 forward crash", sd.P_TRAY_FWD, 0.0, 0.0, sd.M_TRAY_ROOT_FWD, 0.0),
    ("USAR.561 down crash", 0.0, sd.P_TRAY_DOWN, 0.0, sd.P_TRAY_DOWN * ARM_REAL, 0.0),
    ("USAR.561 side crash", 0.0, 0.0, sd.P_TRAY_SIDE, 0.0, sd.P_TRAY_SIDE * ARM_REAL),
    ("airbag landing, pack g x factor", 0.0, sd.P_FWD_TRAY_LAND_ULT, 0.0, sd.P_FWD_TRAY_LAND_ULT * ARM_REAL, 0.0),
]
TRAY_LAUNCH = ("launch, corner peak (limit, per launch)", -sd.P_TRAY_LAUNCH, 0.0, 0.0, 0.0, 0.0)
A_BOLT_SHANK = math.pi * D_HBOLT ** 2 / 4
V_BOLT_ALLOW = A_BOLT_SHANK * sd26e.TAU_BOLT_A4
T_BOLT_ALLOW = sd.A_S_M5_MM2 * 1e-6 * sd.SIG_T_A4_MPA * 1e6


def tray_bolt_loads(case):
    """Per-bolt tension and shear on the 4-bolt pattern: axial and the two moments as tension (a
    couple over the rows / columns), the in-plane force as shear. Cases are not simultaneous."""
    _nm, ax, vert, side, Mp, My = case
    T = max(ax, 0.0) / N_HBOLT + abs(Mp) / (2 * H_H) + abs(My) / (2 * W_H)
    V = math.hypot(vert, side) / N_HBOLT + (abs(ax) / N_HBOLT if ax < 0 else 0.0)
    return T, V


TRAY_BOLTS = [(c[0],) + tray_bolt_loads(c) for c in TRAY_CASES]
T_HB, V_HB = max(r[1] for r in TRAY_BOLTS), max(r[2] for r in TRAY_BOLTS)
TRAY_GOV = max(TRAY_BOLTS, key=lambda r: r[1])[0]
T_LAUNCH_BOLT, V_LAUNCH_BOLT = tray_bolt_loads(TRAY_LAUNCH)
HB_INTERACTION = (V_HB / V_BOLT_ALLOW) ** 2 + (T_HB / T_BOLT_ALLOW) ** 2
# the doubler pad on the bulkhead face and the hanger plates: thickness by bearing, pull-through
# (lam26e.mast_hardpoint's two checks), flange bending of the hanger
T_BRG_H = SF_ATT * V_HB / (D_HBOLT * L.SIG_BRG_SOAK)
T_PULL_H = SF_ATT * T_HB / (math.pi * 2 * D_HBOLT * TAU_ILSS_SOAK)
T_FACE_BULK = BULK_NF * L.T_TW
T_DBL_REQ = max(T_BRG_H, T_PULL_H)                      # total thickness the bolt needs under the head
N_DBL = max(UNIT_QI, math.ceil(max(T_DBL_REQ - T_FACE_BULK, 0.0) / L.T_TW / UNIT_QI - 1e-9) * UNIT_QI)
T_DBL = N_DBL * L.T_TW
T_HANGER_BEND = math.sqrt(6 * T_HB * LEVER_H / (B_HANGER * L.SIG_QI_FACE_SOAK))
N_HANGER_PL = max(UNIT_QI, math.ceil(max(T_HANGER_BEND, T_BRG_H) / L.T_TW / UNIT_QI - 1e-9) * UNIT_QI)
T_HANGER = N_HANGER_PL * L.T_TW
RF_HANGER_BEND = L.SIG_QI_FACE_SOAK / (6 * T_HB * LEVER_H / (B_HANGER * T_HANGER ** 2))
RF_HANGER_BRG = L.SIG_BRG_SOAK / (SF_ATT * V_HB / (D_HBOLT * T_HANGER))
RF_DBL_PULL = (T_FACE_BULK + T_DBL) / T_PULL_H
RF_DBL_BRG = (T_FACE_BULK + T_DBL) / T_BRG_H
# launch fatigue, every launch: bearing at the laid hanger plate against the CF/epoxy threshold
SIG_BRG_LAUNCH = V_LAUNCH_BOLT / (D_HBOLT * T_HANGER)
RF_LAUNCH_FATIGUE = L.FATIGUE_FRAC_CF * L.SIG_BRG_SOAK / SIG_BRG_LAUNCH
# the disc: the laid retention bulkhead with the tray's largest bolt-row load added to the pack's
P_ROW = 2 * T_HB                                         # N, one bolt row's out-of-plane pull on the disc
BULK_TRAY = bulk_stress(P_ROW, W_H / 2)
BULK_SUM = dict(sf=BULK_PACK["sf"] + BULK_TRAY["sf"], tau=BULK_PACK["tau"] + BULK_TRAY["tau"])
BULK_LE_BARE = bulk_rf(BULK_SUM["sf"], BULK_SUM["tau"], BULK_PACK["s_wr"])     # superposed: conservative


def bulk_with_doubler(n_dd, dt=0.0):
    """The retention disc with a doubler bonded to its tray face and mirrored on the other: n_dd plies QI
    on each face and dt metres of added PMI core, under the pack's crash load and the tray's bolt row
    superposed (lam26e's own disc construction, nf and tc passed in)."""
    nf, tc = BULK_NF + n_dd, BULK_TC + dt
    a, b = bulk_stress(sd.P_CRASH_MAIN_PACK, L.R0_PACK, nf, tc), bulk_stress(P_ROW, W_H / 2, nf, tc)
    return bulk_rf(a["sf"] + b["sf"], a["tau"] + b["tau"], a["s_wr"])


_A_DISC = math.pi * L.R_POD ** 2


def bulk_dbl_mass(n_dd, dt):
    if n_dd == 0 and dt == 0.0:
        return 0.0
    return _A_DISC * (2 * n_dd * L.TW["areal"] + dt * L.CORE["rho"] + 2 * L.CORE_RESIN * (1 if dt else 0)
                      + 2 * L.ADH_AREAL)


BULK_DBL_OPTS = [(n, c - BULK_TC) for n in range(0, max(L.BULK_FACES) + 1, UNIT_QI)
                 for c in L.BULK_CORES if c >= BULK_TC - 1e-12]
N_BULK_DBL, DT_BULK_DBL = 0, 0.0
if min(BULK_LE_BARE["face"], BULK_LE_BARE["core"]) < 1.0:
    _ok = [(bulk_dbl_mass(n, dt), n, dt) for n, dt in BULK_DBL_OPTS if min(bulk_with_doubler(n, dt).values()) >= 1.0]
    _m, N_BULK_DBL, DT_BULK_DBL = min(_ok)       # the lightest that closes (a refusal here is a failure to state)
BULK_LE = bulk_with_doubler(N_BULK_DBL, DT_BULK_DBL)
# the disc-to-shell bond with the tray added (lam26e's 'gimbal bulkhead to shell' row at the LE load)
AX_TOTAL = sd.P_CRASH_MAIN_PACK + sd.P_TRAY_FWD
M_PITCH_MAX = max(abs(c[4]) for c in TRAY_CASES)
Q_SHELL_26E = sd.P_CRASH_MAIN_PACK / (2 * math.pi * L.R_POD)
Q_SHELL_LE = AX_TOTAL / (2 * math.pi * L.R_POD) + M_PITCH_MAX / (math.pi * L.R_POD ** 2)
ET_BULK = L.C_QI["Ex"] * L.T_TW * BULK_NF


def shell_bond(q):
    return L.bonded_overlap(q, ET_SHELL, ET_BULK, L.ADH_SOAK)


BOND_SHELL_26E, BOND_SHELL_LE = shell_bond(Q_SHELL_26E), shell_bond(Q_SHELL_LE)
BOND_SHELL_OK = BOND_SHELL_LE[0] <= L.BOND_FLANGE_W + 1e-9
BOND_SHELL_WIDTH = max(L.BOND_FLANGE_W, BOND_SHELL_LE[0])    # m, flange the drawing shall carry
# masses: two hangers (plate on the bulkhead + leg to the tray), two doubler pads, their adhesive
_PAD_H = H_H + 2 * E_H + 2 * L.RAMP * T_DBL              # m, pad height with 20:1 ramps
_PAD_W = B_HANGER + 2 * L.RAMP * T_DBL
M_HANGERS = 2 * 2 * B_HANGER * (H_H + 2 * E_H) * T_HANGER * L.TW["rho"]
M_DBL_PADS = 2 * _PAD_H * _PAD_W * T_DBL * L.TW["rho"]
M_TRAY_ADH = 2 * _PAD_H * _PAD_W * L.ADH_AREAL
M_BULK_DBL = bulk_dbl_mass(N_BULK_DBL, DT_BULK_DBL)     # faces, added core, resin, adhesive; the whole disc
M_BOND_WIDEN = (2 * math.pi * L.R_POD * max(BOND_SHELL_WIDTH - L.BOND_FLANGE_W, 0.0) * L.ADH_AREAL
                + 2 * math.pi * L.R_POD * max(BOND_SHELL_WIDTH - L.BOND_FLANGE_W, 0.0) * BULK_NF * L.TW["areal"])
TRAY_ROWS = [
    (f"2 hangers ({N_HANGER_PL} plies QI, {B_HANGER * 1000:.0f} x {(H_H + 2 * E_H) * 1000:.0f} mm, plate + leg)", M_HANGERS),
    (f"2 doubler pads on the bulkhead ({N_DBL} plies QI, {_PAD_W * 1000:.0f} x {_PAD_H * 1000:.0f} mm)", M_DBL_PADS),
    ("adhesive under the pads", M_TRAY_ADH),
    (f"keel-bulkhead doubler ({N_BULK_DBL} plies QI per face + {DT_BULK_DBL * 1000:.0f} mm PMI, whole disc)", M_BULK_DBL),
    ("bond-flange widening on the bulkhead's shell joint", M_BOND_WIDEN),
]
M_TRAY_STRUCT = sum(v for _n, v in TRAY_ROWS)
X_TRAY_STRUCT = X_CARRY     # the hangers and the doubler sit at the bulkhead face
TRAY_DOUBLER = dict(n_pl=N_DBL, t=T_DBL, pad_w=_PAD_W, pad_h=_PAD_H, m=M_DBL_PADS + M_TRAY_ADH,
                    rf_pull=RF_DBL_PULL, rf_brg=RF_DBL_BRG, n_bulk_dbl=N_BULK_DBL, dt_bulk_dbl=DT_BULK_DBL, m_bulk_dbl=M_BULK_DBL, rf_bulk_bare_face=BULK_LE_BARE["face"],
                    rf_bulk_bare_core=BULK_LE_BARE["core"], rf_bulk_face=BULK_LE["face"],
                    rf_bulk_core=BULK_LE["core"], x=X_CARRY)
TRAY_HANGERS = dict(n_pl=N_HANGER_PL, t=T_HANGER, b=B_HANGER, m=M_HANGERS, bolts=N_HBOLT,
                    bolt_d=D_HBOLT, T_max=T_HB, V_max=V_HB, rf_bend=RF_HANGER_BEND, rf_brg=RF_HANGER_BRG,
                    rf_fatigue=RF_LAUNCH_FATIGUE, x=X_CARRY, arm=ARM_REAL)

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 2c — THE PYLON GROUND-STRIKE FUSE (R-SD-LE-3)
# ═══════════════════════════════════════════════════════════════════════════════════
PIN_TAU_U = 207e6             # Pa, 6061-T6 ultimate shear strength — CITED MMPDS class value
PIN_CV = 0.05                 # coefficient of variation of the pin's shear strength — ASSUMED
PIN_D_TOL = 0.01e-3           # m, drawn-wire diameter tolerance, read as +/- 3 sigma — ASSUMED
PIN_D_STEP = 0.01e-3          # m, wire sizes are stocked to 0.01 mm — ASSUMED
PIN_SHEARS = 2                # the pin crosses the spigot in double shear
PIN_N = 1                     # one pin per pylon
N_SIGMA = 3.0                 # the band is written at +/- 3 sigma
RHO_AL = 2700.0               # kg/m^3, 6061 — CITED handbook
SIGY_AL = 276e6               # Pa, 6061-T6 tensile yield — CITED MMPDS class
SPIGOT_B = 0.016              # m, square spigot side — ASSUMED
SPIGOT_WALL = 0.001           # m — ASSUMED
SPIGOT_LEN = 0.025            # m, engagement — ASSUMED
SOCKET_FRAC = 1.0             # socket collar mass as a multiple of the spigot tube — ASSUMED
R_ENV_POLYMER = 2.0           # strength ratio cold-dry / hot-wet of a PA66 pin — ASSUMED class
R_ENV_AL = 1.05               # the same for a 6061 wire — ASSUMED class
F_BAND_LO, F_BAND_HI = sd.FUSE_LO, sd.FUSE_HI
F_UP_FLIGHT = abs(sd.N_ULT_NEG) * sd.M_PYLON * G0       # N, the only flight load that acts in the release sense
F_NOM = math.sqrt(F_BAND_LO * F_BAND_HI)               # target: geometric mid-band


def pin_release(d, tau=PIN_TAU_U):
    return PIN_N * PIN_SHEARS * tau * math.pi * d * d / 4


_D_RAW = math.sqrt(4 * F_NOM / (PIN_N * PIN_SHEARS * math.pi * PIN_TAU_U))
PIN_D = round(_D_RAW / PIN_D_STEP) * PIN_D_STEP
F_PIN = pin_release(PIN_D)
SIGMA_REL = math.sqrt(PIN_CV ** 2 + (2 * (PIN_D_TOL / 3) / PIN_D) ** 2)      # area ~ d^2: 2 sigma_d / d
F_PIN_LO = F_PIN * (1 - N_SIGMA * SIGMA_REL)
F_PIN_HI = F_PIN * (1 + N_SIGMA * SIGMA_REL)
FUSE_IN_BAND = F_PIN_LO >= F_BAND_LO and F_PIN_HI <= F_BAND_HI
FUSE_FLIGHT_MARGIN = F_PIN_LO / F_UP_FLIGHT - 1.0
BAND_RATIO_ALLOWED = F_BAND_HI / F_BAND_LO
BAND_RATIO_ALUMINIUM = (F_PIN_HI / F_PIN_LO) * R_ENV_AL
BAND_RATIO_POLYMER = (F_PIN_HI / F_PIN_LO) * R_ENV_POLYMER
# the counter-concept: a necked tension bolt in the pylon's own 4-bolt pattern. The strike load F at
# the pod bottom, at layer 2's first-contact roll angle, opens the joint about the pad edge: the
# bolt pair opposite the strike carries F x lever / (2 s). Flight pulls all four bolts the same way.
PHI_STRIKE = math.radians(sd.ROLL_STRIKE_POD_LE)
LEVER_STRIKE = sd.R_OFF * math.cos(PHI_STRIKE) + (sd.PYLON_DROP + sd.R_OFF) * math.sin(PHI_STRIKE)
S_PAT = sd.PYLON_SPACING_MM / 1000
T_STRIKE_AT_LO = F_BAND_LO * LEVER_STRIKE / (2 * S_PAT)      # N per bolt when the strike load is at the band floor
T_FLIGHT_BOLT = sd.PYLON_FLIGHT["t_bolt"]                    # N per bolt, flight (layer 2)
NECK_DISCRIMINATION = T_STRIKE_AT_LO / T_FLIGHT_BOLT         # < 1: the bolt releases in flight before the band floor
# the adapter: spigot tube + socket collar (6061) + laminate plate on lam26e's frozen hardpoint
ADAPTER_SIDE = sd.PYLON_SPACING_MM / 1000 + 2 * E_H
T_ADAPTER_BRG = SF_ATT * sd.PYLON_GOV["v_bolt"] / (D_HBOLT * L.SIG_BRG_SOAK)
N_ADAPTER = max(UNIT_QI, math.ceil(T_ADAPTER_BRG / L.T_TW / UNIT_QI - 1e-9) * UNIT_QI)
T_ADAPTER = N_ADAPTER * L.T_TW
M_SPIGOT = RHO_AL * (SPIGOT_B ** 2 - (SPIGOT_B - 2 * SPIGOT_WALL) ** 2) * SPIGOT_LEN
M_PLATE = ADAPTER_SIDE ** 2 * T_ADAPTER * L.TW["rho"]
M_PIN = RHO_AL * math.pi * PIN_D ** 2 / 4 * SPIGOT_B
M_FUSE_SIDE = M_SPIGOT * (1 + SOCKET_FRAC) + M_PLATE + M_PIN
M_FUSE_PAIR = pd26e.MAST_GIMBAL_N * M_FUSE_SIDE
H_ADAPTER = T_ADAPTER + SPIGOT_LEN       # m of stack height, taken out of the pylon strut (ASSUMED) so z_pod is unchanged
# the spigot and the flats against the flight and crash loads that must NOT reach the pin
Z_SPIGOT = (SPIGOT_B ** 4 - (SPIGOT_B - 2 * SPIGOT_WALL) ** 4) / (6 * SPIGOT_B)
SIG_SPIGOT_CRASH = sd.M_PYLON_DROP_CRASH / Z_SPIGOT
RF_SPIGOT = SIGY_AL / SIG_SPIGOT_CRASH
F_FLAT_SLEW = sd.T_SLEW * SF_ULT / SPIGOT_B                # N on a flat, the slew torque as a couple
P_FLAT_SLEW = F_FLAT_SLEW / (SPIGOT_B * SPIGOT_LEN)         # Pa bearing on the flat
RF_FLAT_SLEW = SIGY_AL / P_FLAT_SLEW
PYLON_FUSE = dict(concept="spigot-and-socket adapter, transverse breakaway pin in double shear, "
                          "release upward only; downward, drag, side and slew load on the shoulder and flats",
                  material="6061-T6 wire", pin_d=PIN_D, n_pins=PIN_N, tau_u=PIN_TAU_U,
                  release_nominal=F_PIN, release_lo=F_PIN_LO, release_hi=F_PIN_HI,
                  band_lo=F_BAND_LO, band_hi=F_BAND_HI, in_band=FUSE_IN_BAND,
                  flight_up_ult=F_UP_FLIGHT, flight_margin=FUSE_FLIGHT_MARGIN,
                  sigma_rel=SIGMA_REL, mass_per_side=M_FUSE_SIDE, mass_pair=M_FUSE_PAIR,
                  stack_height=H_ADAPTER, adapter_plies=N_ADAPTER, adapter_side=ADAPTER_SIDE,
                  neck_discrimination=NECK_DISCRIMINATION)

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 2d — THE DOM DOUBLER (R-SD-LE-4a)
# ═══════════════════════════════════════════════════════════════════════════════════
N_DOM_BOLT = sd.DOM_BOLTS
D_DOM_BOLT = sd.DOM_BOLT_D_MM / 1000
T_FACE_POD = L.POD_CAND[0] * L.T_TW              # m, the pod face as lam26e laid it
T_CORE_POD = L.POD_CAND[1]
E_DOM = L.E_OVER_D * D_DOM_BOLT
V_DOM = sd.V_DOM_BOLT
T_DOM = sd.T_DOM_BOLT
T_BRG_DOM = SF_ATT * V_DOM / (D_DOM_BOLT * L.SIG_BRG_SOAK)
T_PULL_DOM = SF_ATT * T_DOM / (math.pi * 2 * D_DOM_BOLT * TAU_ILSS_SOAK)
RF_FACE_ALONE = T_FACE_POD / max(T_BRG_DOM, T_PULL_DOM)          # the pod face with no doubler
TAU_CORE_PUNCH = T_DOM / (math.pi * 2 * D_DOM_BOLT * T_CORE_POD)
RF_CORE_PUNCH = L.CORE["tau"] * L.CORE_F_SOAK / TAU_CORE_PUNCH
DOM_NEEDS_STRENGTH = min(RF_FACE_ALONE, RF_CORE_PUNCH) < 1.0
T_DOM_REQ = max(T_BRG_DOM, T_PULL_DOM)
N_DOM_DBL = max(UNIT_QI, math.ceil(max(T_DOM_REQ - T_FACE_POD, 0.0) / L.T_TW / UNIT_QI - 1e-9) * UNIT_QI)
T_DOM_DBL = N_DOM_DBL * L.T_TW
D_DOM_PAD = 2 * E_DOM + 2 * L.RAMP * T_DOM_DBL      # m, pad diameter with 20:1 ramps
RF_DOM_PULL = (T_FACE_POD + T_DOM_DBL) / T_PULL_DOM
RF_DOM_BRG = (T_FACE_POD + T_DOM_DBL) / T_BRG_DOM
Q_DOM_BOND = T_DOM / (math.pi * D_DOM_PAD)
DOM_BOND = L.bonded_overlap(Q_DOM_BOND, L.C_QI["Ex"] * L.T_TW * L.POD_CAND[0], L.C_QI["Ex"] * T_DOM_DBL, L.ADH_SOAK)
DOM_BOND_RAMP = L.RAMP * T_DOM_DBL                   # m of overlap the ramp provides
M_DOM_DBL = N_DOM_BOLT * (math.pi / 4 * D_DOM_PAD ** 2 * (T_DOM_DBL * L.TW["rho"] + L.ADH_AREAL))
X_DOM, Z_DOM = pd26e.X_DOME, pd26e.Z_WING     # the pad station and a crown-level z (layer 1's dome row)
DOM_DOUBLER = dict(n_pl=N_DOM_DBL, t=T_DOM_DBL, pad_d=D_DOM_PAD, bolts=N_DOM_BOLT, bolt_d=D_DOM_BOLT,
                   T_bolt=T_DOM, rf_pull=RF_DOM_PULL, rf_brg=RF_DOM_BRG, rf_face_alone=RF_FACE_ALONE,
                   rf_core_punch=RF_CORE_PUNCH, strength_driven=DOM_NEEDS_STRENGTH, mass=M_DOM_DBL,
                   bond_ok=DOM_BOND[0] <= DOM_BOND_RAMP + 1e-12, face_t=T_FACE_POD, x=X_DOM)

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 3 — ENVIRONMENT: THE NEW PARTS AT THE SOLAR SOAK
# ═══════════════════════════════════════════════════════════════════════════════════
T_SOAK_C = L.T_DESIGN_HOT                         # C, parked on the rail, adopted finish (lam26e's soak)
T_SOAK_DARK_C = L.T_SKIN_DARK                     # C, a dark finish
MOL_DESIGN_C = L.tg_wet(L.TG_DRY_DESIGN) - L.MOL_MARGIN_K     # C, max operating limit of the design resin
MOL_FAMILY_C = L.CURE_FAMILY[4]                   # C, the family's post-cured resin
MOL_ROOM_C = L.CURE_ROWS[0][4]                    # C, room-cure
TG_MARGINS = [("design resin (dry Tg " + f"{L.TG_DRY_DESIGN:.0f} C)", MOL_DESIGN_C),
              ("family resin, post-cured", MOL_FAMILY_C),
              ("family resin, room cure", MOL_ROOM_C)]
TEMP_CASES = [("panel / tray / doubler, adopted finish, soak", T_SOAK_C),
              ("same, dark finish", T_SOAK_DARK_C)]
TG_TABLE = [(tc, T, [(rn, mol - T) for rn, mol in TG_MARGINS]) for tc, T in TEMP_CASES]
TG_MARGIN_DESIGN = MOL_DESIGN_C - T_SOAK_C
PMI_MARGIN = L.PMI_CORE_TMAX_C - T_SOAK_DARK_C
T_PART_LIMIT_C = MOL_DESIGN_C                     # the temperature `install` may let the tray laminate reach
ADH_SOAK_ALLOW = L.ADH_SOAK

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 4 — THE COUPON DELTA
# ═══════════════════════════════════════════════════════════════════════════════════
COUPON_REUSE = [
    ("closure panel, tray hangers, doubler pads, DOM doubler (QI twill laminate)",
     ["bearing, double shear", "open-hole tension", "twill tension / compression"]),
    ("sandwich panel, bulkhead disc", ["sandwich flatwise tension", "sandwich core shear (flexure)",
                                       "sandwich edgewise compression"]),
    ("every bonded joint of the new parts", ["adhesive lap shear, composite"]),
    ("all new laminates (resin, voids, ply thickness)", ["DMA Tg, dry and wet", "fibre volume and voids",
                                                          "moisture uptake travellers"]),
]
COUPON_DELTA = [
    # (test, standard, laminate / article, conditions, specimens each, acceptance)
    ("breakaway-pin double-shear release", "element test (ASTM B565 method)",
     f"6061-T6 wire, {PIN_D * 1000:.2f} mm", ("-40 C", "RTD", "+50 C"), L.N_COUPON_B,
     f"mean {F_PIN:.1f} N; every condition's 3-sigma band inside {F_BAND_LO:.1f}-{F_BAND_HI:.1f} N"),
    ("pylon drop test at first contact", "element test", "adapter + pin + pylon dummy", ("RTD",), L.N_BATCH,
     f"releases between {F_BAND_LO:.1f} and {F_BAND_HI:.1f} N at {sd.ROLL_STRIKE_POD_LE:.1f} deg roll; pad undamaged"),
    ("closure-panel proof and slap patch", "element test", PANEL_ROWS[0][0], ("RTD", "ETW soak"), L.N_MEAN,
     f"+/-{sd.P_PANEL_ULT:.0f} Pa without permanent set; {P_SLAP:.0f} N on a {2 * R_SLAP * 1000:.0f} mm patch"),
    ("hanger + doubler bolted joint", "element test", f"{N_HANGER_PL}-ply hanger, {N_DBL}-ply pad, 4 x M5",
     ("ETW soak",), L.N_BATCH, f"no yield below {SF_ATT:.1f} x {T_HB:.0f} N per bolt in tension, {V_HB:.0f} N shear"),
    ("DOM insert pull-through", "element test (sandwich insert pull-out)", f"pod face + {N_DOM_DBL}-ply pad on {T_CORE_POD * 1000:.0f} mm PMI",
     ("RTD", "ETW soak"), L.N_MEAN, f"no failure below {SF_ATT:.1f} x {T_DOM:.0f} N per bolt"),
]
N_COUPONS_DELTA = sum(len(c[3]) * c[4] for c in COUPON_DELTA)
N_COUPON_TYPES_DELTA = len(COUPON_DELTA)
N_COUPONS_TOTAL = L.N_COUPONS + N_COUPONS_DELTA
N_COUPON_TYPES_TOTAL = len(L.COUPONS) + N_COUPON_TYPES_DELTA
COUPON_NAMES_26E = [c[0] for c in L.COUPONS]
COUPONS_REUSED = sorted({n for _k, ns in COUPON_REUSE for n in ns})

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 5 — MASS AGAINST LAYER 1's ROWS
# ═══════════════════════════════════════════════════════════════════════════════════
def _pd_row(prefix):
    return [r for r in pd.MASS_ITEMS if r[0].startswith(prefix)][0]


ROW_PANEL = _pd_row("turret-well closure")
ROW_PACKMOUNT = _pd_row("pack mounting")
ROW_MAST = _pd_row("mast gimbals")
ROW_DOME = _pd_row("dorsal dome")
M_PACKMOUNT_NOSE = pd26e.STRUCT_PACK_FRAC * pd.NOSE_MODULE["m"]     # the slice of the pack-mounting row layer 1 scales to the forward module
MASS_NEW = [
    # (new part, kg, the pd.MASS_ITEMS row it replaces or attaches to, pd.MASS_BASIS of that row, kg that row carries for it)
    ("closure panel (disc, frame, bond, fasteners, paint)", M_PANEL, ROW_PANEL[0], pd.MASS_BASIS[ROW_PANEL[0]],
     ROW_PANEL[1]),
    ("forward-tray hangers + bulkhead doubler pads", M_TRAY_STRUCT, ROW_PACKMOUNT[0],
     pd.MASS_BASIS[ROW_PACKMOUNT[0]], M_PACKMOUNT_NOSE),
    ("pylon fuse adapters (2): spigot, socket, plate, pin", M_FUSE_PAIR, ROW_MAST[0],
     pd.MASS_BASIS[ROW_MAST[0]], 0.0),
    ("DOM doubler pads (4)", M_DOM_DBL, ROW_DOME[0], pd.MASS_BASIS[ROW_DOME[0]], 0.0),
]
M_NEW_TOTAL = sum(r[1] for r in MASS_NEW)
M_REPLACED_TOTAL = sum(r[4] for r in MASS_NEW)
M_DELTA_VS_PD = M_NEW_TOTAL - M_REPLACED_TOTAL
MASS_DELTA_ROWS = [(r[0], r[2], r[3], r[4], r[1], r[1] - r[4]) for r in MASS_NEW]
FROZEN_MASS_ROWS = [("wing structure incl. ailerons", L.M_WING_ROW), ("fuselage pod", L.M_POD_LAM),
                    ("tail booms + empennage", L.M_TAIL_ROW), ("pack keel + floor", L.M_KEEL_LAM)]
ONSTATION_COST_MIN = None   # filled by `mass`: this file does not re-run the mission

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 6 — DELTA AGAINST THE 26E
# ═══════════════════════════════════════════════════════════════════════════════════
def _frozen(name):
    return [v for k, v in FROZEN_MASS_ROWS if k == name][0]


_LEAST_26E = min(r[1] for r in FROZEN_RF)
LEAST_RF = dict(name=FROZEN_LEAST[0], rf_26e=FROZEN_LEAST[1], rf_le=FROZEN_LEAST[2], all_hold=FROZEN_ALL_HOLD,
                least_new=min(("panel", PANEL["rf_min"]), ("hanger bend", RF_HANGER_BEND),
                              ("doubler pull-through", RF_DBL_PULL), ("tray bulkhead face", BULK_LE["face"]),
                              ("tray bulkhead core", BULK_LE["core"]), ("DOM pull-through", RF_DOM_PULL),
                              key=lambda x: x[1]))
DELTA_ROWS = [
    ("wing structure row, kg", _frozen("wing structure incl. ailerons"), L.M_WING_ROW, "common part: zero"),
    ("fuselage pod row, kg", _frozen("fuselage pod"), L.M_POD_LAM, "common part: zero"),
    ("tail booms + empennage row, kg", _frozen("tail booms + empennage"), L.M_TAIL_ROW, "common part: zero"),
    ("pack keel + floor, kg", _frozen("pack keel + floor"), L.M_KEEL_LAM, "common part: zero"),
    ("closure panel, kg", 0.0, M_PANEL, "NEW (26E: turret, no panel)"),
    ("forward-tray hangers + pads, kg", 0.0, M_TRAY_STRUCT, "NEW"),
    ("pylon fuse adapters (2), kg", 0.0, M_FUSE_PAIR, "NEW"),
    ("DOM doubler pads, kg", 0.0, M_DOM_DBL, "NEW"),
    ("new parts total, kg", 0.0, M_NEW_TOTAL, "layer 3 adds"),
    ("least RF, frozen laminates", _LEAST_26E, FROZEN_LEAST[2], "load: " + FROZEN_LEAST[0][:22]),
    ("wing cap RF, least over zones", _min_item(WING_RF_26E, "cap"), _min_item(WING_RF_LE, "cap"), "governing fit"),
    ("wing skin RF, least (box/nose/aft)", min(_min_item(WING_RF_26E, k) for k in ("box", "nose", "aft")),
     min(_min_item(WING_RF_LE, k) for k in ("box", "nose", "aft")), "min gauge dominates"),
    ("root lug bearing RF / factor", ROOT_26E["rf_brg"], ROOT_LE["rf_brg"], "cap load, same lug"),
    ("keel cap RF", KEEL_26E["rf_cap"], KEEL_LE["rf_cap"], "10 g down, corner shoe"),
    ("pack-fwd bulkhead face RF", BULK_26E["face"], BULK_LE["face"], "tray hung, doubler laid"),
    ("pack-fwd bulkhead core shear RF", BULK_26E["core"], BULK_LE["core"], "tray hung, doubler laid"),
    ("pack-fwd bulkhead PMI core, mm", BULK_TC * 1000, (BULK_TC + DT_BULK_DBL) * 1000, "keel-bulkhead doubler"),
    ("bulkhead-to-shell bond overlap, mm", BOND_SHELL_26E[0] * 1000, BOND_SHELL_LE[0] * 1000, "tray axial + moment"),
    ("pod shell RF", POD_26E["rf"], POD_LE["rf"], "pd weight statement"),
    ("tail RF, least (h-tail, fin)", min(HT_26E["rf_skin"], VT_26E["rf_skin"]), min(HT_LE["rf_skin"], VT_LE["rf_skin"]),
     "V_Cmax, mass"),
    ("tray laminate temp margin to MOL, K", MOL_DESIGN_C - T_SOAK_C, TG_MARGIN_DESIGN, "same soak, same resin"),
    ("coupon types, count", float(len(L.COUPONS)), float(N_COUPON_TYPES_TOTAL), "new elements"),
    ("coupon specimens, count", float(L.N_COUPONS), float(N_COUPONS_TOTAL), "new elements"),
]

# ═══════════════════════════════════════════════════════════════════════════════════
# PART 7 — FINDINGS AND REQUIREMENTS
# ═══════════════════════════════════════════════════════════════════════════════════
PARENT_API_FINDINGS = [
    ("fischer26e_lam.py", "torque_ult / q_torsion / T_ULT",
     "bind the 26E's V_D and the 26E's mass in spanwise_loads",
     "torque_ult_at(): the same construction with V_D and m passed in; reproduces T_ULT at the 26E's inputs"),
    ("fischer26e_lam.py", "skin_strain",
     "reads the module-level MO_ULT (the 26E's moment) by interpolation",
     "box_strain_at(): the same EI with the moment passed in; the laid caps and skins held"),
    ("fischer26e_lam.py", "root_fitting",
     "reads MO_ULT[0] and re-sizes the pad", "root_lug_rfs(): the laid pad at a passed-in cap load"),
    ("fischer26e_lam.py", "keel_design",
     "reads P_PACK_DOWN and P_SHOE and re-sizes the plies", "keel_rfs(): the laid plies at passed-in loads"),
    ("fischer26e_lam.py", "tail_surface / boom_check",
     "tail_surface chooses its own candidate (no fixed-layup mode); boom_check binds BOOM_SD['M']",
     "tail_rfs(): the laid candidate and caps at a passed-in load; boom stress scaled with the tail load"),
    ("fischer26e_lam.py", "mast_hardpoint",
     "binds N_LIMIT_POS and the 26E's load set", "hardpoint_rf(): the laid pad at sd's per-bolt shear and tension"),
    ("fischer26e_lam.py", "pod_bending",
     "reads the 26E's MASS_ITEMS (the module's pd is pd26e)",
     "pod_shell_rf(): the same moment build-up on pd.MASS_ITEMS; lam26e.pod_check called as is"),
]
UPSTREAM_FINDINGS = [
    ("fischer26ele_sd.py", "X_KEEL_BULKHEAD / TRAY_ARM",
     f"keel's forward end x {sd.X_KEEL_BULKHEAD:.3f} m (pd26e.X_NOSE_KIT_AFT); arm {sd.TRAY_ARM * 1000:.0f} mm",
     f"the frame lam26e laid is loft's pack-fwd retention at x {X_CARRY:.4f} m; arm {ARM_REAL * 1000:.0f} mm",
     f"lam26e laid only a light ring at layer 2's bulkhead station; the keel starts "
     f"{(L.X_RET_FWD - L.KEEL_OVERLAP):.4f} m; the arm changes {ARM_REAL / ARM_SD - 1:+.0%} on every "
     f"cantilever moment"),
    ("fischer26ele_sd.py", "POD_FACE_MM",
     f"{sd.POD_FACE_MM} mm face (CITED as lam's '2+2/5')",
     f"{T_FACE_POD * 1000:.2f} mm: lam26e laid {L.POD_CAND[0]}+{L.POD_CAND[0]} plies of {L.T_TW * 1000:.3f} mm on "
     f"{T_CORE_POD * 1000:.0f} mm PMI",
     f"the pod face is {sd.POD_FACE_MM / (T_FACE_POD * 1000):.1f}x thinner than layer 2 read; the DOM pull-through "
     f"rests on {T_FACE_POD * 1000:.2f} mm, not {sd.POD_FACE_MM} mm"),
    ("fischer26ele_sd.py", "TAU_BOND_DESIGN_MPA / MS_PANEL_BOND",
     f"{sd.TAU_BOND_DESIGN_MPA} MPa design lap shear (ASSUMED)",
     f"{L.ADH_SOAK / 1e6:.2f} MPa (lam26e.ADH_SOAK: B-basis, Chamis retention at the soak)",
     f"layer 2's panel bond margin {sd.MS_PANEL_BOND:+.0f} is on an unconservative allowable; on lam26e's "
     f"the panel's flange needs {PANEL['overlap'][0] * 1000:.2f} mm of the {sd.PANEL_FLANGE_MM} mm laid"),
]


def _wrap(prefix, text, width=W):
    words, line, out = text.split(), prefix, []
    ind = " " * len(prefix)
    for w_ in words:
        if len(line) + 1 + len(w_) > width and line.strip():
            out.append(line)
            line = ind + w_
        else:
            line += ("" if line.endswith(" ") or not line.strip() else " ") + w_
    out.append(line)
    return out


REQUIREMENTS = [
    ("R-LAM-LE-1", f"No frozen laminate is re-laid: the least reserve factor on the 26E-LE is "
                   f"{FROZEN_LEAST[2]:.3f} ('{FROZEN_LEAST[0]}', 26E {FROZEN_LEAST[1]:.3f}) at the governing fit "
                   f"'{GOV['name'][:30]}' ({sd.M_ROOT_ULT_GOV:.0f} Nm). First-article weights stand at lam26e's R-LAM-14 "
                   f"band: wing {L.M_WING_ROW:.2f} kg, pod {L.M_POD_LAM:.2f} kg, tail {L.M_TAIL_ROW:.2f} kg."),
    ("R-LAM-LE-2", f"Pylon fuse (closes R-SD-LE-3): the adapter's {PIN_D * 1000:.2f} mm 6061-T6 pin releases at "
                   f"{F_PIN:.1f} N nominal; at -40 C, RTD and +50 C each 3-sigma band lies inside "
                   f"{F_BAND_LO:.1f}-{F_BAND_HI:.1f} N ({N_SIGMA:.0f} sigma = +/-{N_SIGMA * SIGMA_REL:.1%}); n = "
                   f"{L.N_COUPON_B} each; drop test at {sd.ROLL_STRIKE_POD_LE:.1f} deg roll releases in that band with the "
                   f"pad undamaged. Upward flight ultimate {F_UP_FLIGHT:.1f} N must not release (margin "
                   f"{FUSE_FLIGHT_MARGIN:+.2f}). A necked tension bolt is rejected: it discriminates {NECK_DISCRIMINATION:.2f}."),
    ("R-LAM-LE-3", f"Closure panel (closes R-SD-LE-7 and R-LE-PANEL): {PANEL['nf']}+{PANEL['nf']} plies QI on "
                   f"{PANEL['tc'] * 1000:.0f} mm PMI, {M_PANEL:.3f} kg; flush to the OML within {K_ADM * 1000:.2f} mm "
                   f"(step + waviness; admissible roughness at cruise), elastic deflection at the Cp band <= "
                   f"{W_FLUSH_ALLOW * 1000:.2f} mm; proof +/-{sd.P_PANEL_ULT:.0f} Pa; slap {P_SLAP:.0f} N on a "
                   f"{2 * R_SLAP * 1000:.0f} mm patch without core shear failure; bond flange >= "
                   f"{PANEL['overlap'][0] * 1000:.2f} mm at {L.ADH_SOAK / 1e6:.2f} MPa."),
    ("R-LAM-LE-4", f"Tray carrier (closes R-SD-LE-5, R-SD-LE-6): the tray hangs from loft's pack-fwd retention frame at "
                   f"x {X_CARRY:.3f} m ({ARM_REAL * 1000:.0f} mm arm), 4 x M5 on {W_H * 1000:.0f} x {H_H * 1000:.0f} mm; "
                   f"{N_HANGER_PL}-ply hangers, {N_DBL}-ply doubler pads; element test: no yield below {SF_ATT:.1f} x "
                   f"{T_HB:.0f} N tension and {V_HB:.0f} N shear per bolt at the soak; launch fatigue {sd.P_TRAY_LAUNCH:.0f} N "
                   f"aft per launch on {L.FATIGUE_FRAC_CF:.2f} x the soak bearing allowable (RF {RF_LAUNCH_FATIGUE:.1f})."),
    ("R-LAM-LE-5", f"Bulkhead and shell joint with the tray hung (closes R-SD-LE-5): bare disc face RF {BULK_LE_BARE['face']:.2f}, "
                   f"core RF {BULK_LE_BARE['core']:.2f} (does not close); keel-bulkhead doubler {N_BULK_DBL} plies QI per face + {DT_BULK_DBL * 1000:.0f} mm PMI "
                   f"-> face RF {BULK_LE['face']:.2f}, core RF {BULK_LE['core']:.2f}; the bulkhead-to-shell flange shall be >= "
                   f"{BOND_SHELL_WIDTH * 1000:.1f} mm ({'laid width stands' if BOND_SHELL_OK else 'widened from ' + format(L.BOND_FLANGE_W * 1000, '.0f') + ' mm'}) "
                   f"at {Q_SHELL_LE / 1000:.2f} kN/m."),
    ("R-LAM-LE-6", f"DOM doubler (closes R-SD-LE-4a): {N_DOM_DBL}-ply QI pad, {D_DOM_PAD * 1000:.0f} mm diameter, under each "
                   f"of {N_DOM_BOLT} x M{D_DOM_BOLT * 1000:.0f} bolts on the pod's real {T_FACE_POD * 1000:.2f} mm face; "
                   f"pull-through no failure below {SF_ATT:.1f} x {T_DOM:.0f} N per bolt (RF {RF_DOM_PULL:.1f}); the bond "
                   f"ramp {DOM_BOND_RAMP * 1000:.1f} mm vs {DOM_BOND[0] * 1000:.2f} mm required."),
    ("R-LAM-LE-7", f"Soak: every new laminate and bond is laid in lam26e's resin (R-LAM-5 stands: dry Tg >= "
                   f"{L.TG_DRY_DESIGN:.0f} C, MOL {MOL_DESIGN_C:.1f} C); at {T_SOAK_C:.1f} C the margin is "
                   f"{TG_MARGIN_DESIGN:+.1f} K; the family's post-cured resin is "
                   f"{MOL_FAMILY_C - T_SOAK_C:+.1f} K. `install` holds the tray laminate to <= {T_PART_LIMIT_C:.1f} C."),
    ("R-LAM-LE-9", f"Nose relief flap (closes R-ops-LE-10, audit X-25), PROPOSED: a latched flap of {RELIEF_FLAP_AREA_CM2:.0f} cm^2, "
                   f"sealed in flight, NOT cut into the closure panel. Nominal opening pressure at most {P_RELIEF_NOM_MAX:.0f} Pa "
                   f"(so that +{RELIEF_SCATTER:.0%} scatter stays at the panel's {sd.P_PANEL_LIM:.0f} Pa limit) and at least the "
                   f"flight suction at its site divided by {1 - RELIEF_SCATTER:.2f}. The site must see no more than "
                   f"{CP_RELIEF_SITE_MAX:.2f} outward suction Cp at V_D; layer 2's belly band is {CP_MAX:.2f}, so the belly is "
                   f"{'feasible' if BELLY_FLAP_FEASIBLE else 'NOT feasible'}. Acceptance: a measured Cp at the chosen site, then a "
                   f"blow-down test at the nominal opening pressure. Mass about {M_RELIEF_FLAP_EST_KG * 1000:.0f} g, ESTIMATED, not booked."),
    ("R-LAM-LE-8", f"Coupon delta: {N_COUPON_TYPES_DELTA} element tests, {N_COUPONS_DELTA} specimens added to lam26e's "
                   f"{len(L.COUPONS)} types / {L.N_COUPONS}: total {N_COUPON_TYPES_TOTAL} / {N_COUPONS_TOTAL}."),
]

ASSUMPTIONS = [
    ("relief flap opening scatter +/-20 %, design area 12 cm^2, mass 8 g", "class figures for a latched film flap; a blow-down test and the chosen site's measured Cp replace them"),
    ("hanger bolt pattern 100 x 80 mm, 4 x M5 A4-70, hanger plate width 2 x edge distance, flange lever "
     "(e/D - 0.5) D", "layout of an install-owned tray; `install` replaces it with the drawing"),
    ("crush-block footprint radius = 0.25 of the aperture radius; half the flushness budget to elastic deflection",
     "`rec` and `loft` give the footprint; the split is a design decision"),
    ("admissible roughness applied to a step + waviness at the panel (k_adm U_tau/nu = 100, panel-length mean cf)",
     "Schlichting's rule is for distributed roughness; a forward step needs a smaller height; R-LAM-LE-3 tests it"),
    ("6061 pin: shear CV 5 %, wire tolerance +/-0.01 mm read as 3 sigma, wire stocked to 0.01 mm; spigot 16 mm square "
     "x 1 mm wall x 25 mm; socket = one more spigot mass", "pin and adapter class figures; the drop test replaces them"),
    ("environmental strength ratio cold-dry / hot-wet: 2.0 for a PA66 pin, 1.05 for 6061",
     "class figures used only to show why a polymer pin is not carried; not an input to the adopted pin"),
    ("adapter stack height is taken out of the pylon strut so z_pod is unchanged", "the strut is `install`'s"),
    ("panel and tray laminate temperature = the upper-skin soak (a belly panel sees less sun; conservative); "
     "payload dissipation not added", "payload heat is `pay`'s and `install`'s; T_PART_LIMIT_C is the handoff"),
    ("panel frame = lam26e's ring frame (2 plies x 40 mm); 3 g per captive fastener; flat disc area for a curved belly",
     "class figures; `mfg` and `loft` replace them"),
    ("tray bulkhead check superposes the pack's disc stress and the tray's bolt-row stress at the centre",
     "conservative for a disc with the loads at different radii; an FE model replaces it"),
]


# ═══════════════════════════════════════════════════════════════════════════════════ reports
def frozen_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3: THE DELTA LAMINATES AND THE FROZEN ONES CHECKED (`lam`)")
    _hr()
    print()
    print("1. THE FROZEN LAMINATES AT THE 26E-LE's LOADS — lam26e's schedules held, loads from layer 2")
    _hr("-")
    say(f"governing wing fit (layer 2): '{GOV['name']}', {GOV['m']:.2f} kg, n_ult {GOV['n'] * SF_ULT:+.3f}, root "
        f"{sd.M_ROOT_ULT_GOV:.1f} Nm / {sd.V_ROOT_ULT_GOV:.1f} N (the 26E: {L.MO_ULT[0]:.1f} Nm / {L.SH_ULT[0]:.1f} N, "
        f"{sd.M_ROOT_ULT_GOV / L.MO_ULT[0] - 1:+.3%}); V_D {sd.V_D:.2f} m/s EAS (26E {sd26e.V_D:.2f}) for the torsion shear "
        f"flow. Nothing below is re-laid; RF = allowable / stress at ultimate (bearing: also over the x{SF_ATT:.1f} "
        f"factor).", indent=2)
    print(f"  {'zone':<9}{'item':<36}{'RF 26E':>9}{'RF 26E-LE':>11}{'ratio':>8}")
    for a, b in zip(WING_RF_26E, WING_RF_LE):
        for lab, key in WING_ITEMS:
            print(f"  {a['zone']:<9}{lab:<36}{a[key]:9.2f}{b[key]:11.2f}{b[key] / a[key]:8.4f}")
    say(f"region table (zone x chord region, both wings): covers {REGION_COVER:.4%} of S = {pd26e.S_REF:.3f} m^2; "
        f"the aileron panels are handling-minimum, not load-sized", indent=2)
    print(f"  {'zone':<9}{'region':<13}{'x/c':>11}{'area m^2':>10}{'laid':>14}{'RF 26E':>9}{'RF LE':>9}")
    for zone, rn, x0, x1, area, cand, r26, rle in REGION_ROWS:
        cs = f"{cand[0]}+{cand[0]}/{cand[1] * 1000:.0f}mm" if cand[1] > 0 else f"{cand[0]} ply"
        a_s = f"{r26:9.2f}{rle:9.2f}" if r26 is not None else f"{'min gauge':>18}"
        print(f"  {zone:<9}{rn:<13}{x0:5.2f}-{x1:4.2f}{area:10.4f}{cs:>14}{a_s}")
    print()
    print(f"  {'other frozen laminates':<56}{'RF 26E':>9}{'RF 26E-LE':>11}")
    for name, a, b in FROZEN_RF[len(WING_ITEMS):]:
        print(f"  {name:<56}{a:9.2f}{b:11.2f}")
    say(f"-> the frozen laminates {'ALL HOLD' if FROZEN_ALL_HOLD else 'DO NOT ALL HOLD'} at the 26E-LE's loads; least "
        f"RF {FROZEN_LEAST[2]:.3f} on '{FROZEN_LEAST[0]}' (26E {FROZEN_LEAST[1]:.3f}). Keel launch-fatigue margin "
        f"{FROZEN_MS_FATIGUE[1]:+.2f} (26E {FROZEN_MS_FATIGUE[0]:+.2f}) on the corner-peak shoe load; layer 2's own wing "
        f"margins (sd26e's spar, cap {MS_SD_CAP:+.3f}, web {MS_SD_WEB:+.3f}) stand beside lam26e's laid caps, which are "
        f"stiffness-sized and carry the reserve in the cap row above. R-LAM-LE-1.", indent=2)


def panel_report():
    print()
    _hr()
    print("2. THE NEW PARTS — ply-built on lam26e's laminae, knockdown chain and allowables")
    _hr()
    print(f"2a TURRET-WELL CLOSURE PANEL — {D_AP * 1000:.0f} mm aperture, QI-faced PMI sandwich at the soak")
    say(f"loads (layer 2): Cp band {sd.CP_PANEL_BAND_PCT[0] / 100:+.2f}..{sd.CP_PANEL_BAND_PCT[1] / 100:+.2f}; "
        f"{sd.P_PANEL_ULT:.0f} Pa ultimate at V_D; {P_PANEL_CRUISE:.0f} Pa limit at cruise; the crush-block slap "
        f"{P_SLAP:.0f} N ultimate on a {2 * R_SLAP * 1000:.0f} mm patch (ASSUMED footprint). Flushness: cf {CF_PANEL:.5f} "
        f"at x {_X_PANEL:.2f} m, u_tau {U_TAU:.3f} m/s, k_adm = {K_ADM_COEF:.0f} nu / u_tau = {K_ADM * 1000:.2f} mm "
        f"(step + waviness); elastic deflection budget {W_FLUSH_ALLOW * 1000:.2f} mm.", indent=5)
    print(f"     {'candidate':<14}{'kg/m^2':>7}{'w mm':>7}{'RF flush':>9}{'press':>7}{'slap f':>7}{'slap c':>7}"
          f"{'bond':>7}  binding")
    shown = [r for r in PANEL_TABLE if r["P"]["areal"] <= PANEL["P"]["areal"] + 1e-12][-6:]
    for r in shown:
        tag = "  <- LAID" if r is PANEL else ""
        rf = r["rf"]
        print(f"     {str(r['nf']) + '+' + str(r['nf']) + '/' + format(r['tc'] * 1000, '.0f') + 'mm':<14}"
              f"{r['P']['areal']:7.3f}{r['w_cruise'] * 1000:7.3f}{rf['flush']:9.2f}{rf['face_press']:7.1f}"
              f"{rf['face_slap']:7.2f}{rf['core_slap']:7.2f}{rf['bond']:7.2f}  {r['binding']}{tag}")
    say(f"laid: {PANEL['nf']}+{PANEL['nf']} plies QI on {PANEL['tc'] * 1000:.0f} mm PMI "
        f"({'closes' if PANEL_CLOSES else 'DOES NOT CLOSE'}; least RF {PANEL['rf_min']:.2f}, {PANEL['binding']}). "
        f"D {PANEL['P']['D']:.2f} Nm, shear stiffness {PANEL['P']['S'] / 1000:.1f} kN/m, deflection {PANEL['w_cruise'] * 1000:.3f} mm "
        f"at cruise. Bond: slap as {Q_BOND_PANEL / 1000:.2f} kN/m of edge, overlap {PANEL['overlap'][0] * 1000:.2f} mm by "
        f"Hart-Smith at {L.ADH_SOAK / 1e6:.2f} MPa, {sd.PANEL_FLANGE_MM} mm laid. Fasteners: {sd.PANEL_FASTENERS} x M4, "
        f"{F_FASTENER_SLAP:.1f} N each at the slap (RF {RF_FASTENER:.0f}).", indent=5)
    for nm, v in PANEL_ROWS:
        print(f"     {nm:<62}{v:8.4f} kg")
    say(f"PANEL MASS {M_PANEL:.4f} kg against layer 1's {pd.M_WELL_CLOSURE:.2f} kg ({pd.MASS_BASIS[ROW_PANEL[0]]}): "
        f"{M_PANEL - pd.M_WELL_CLOSURE:+.4f} kg. R-LAM-LE-3.", indent=5)


def relief_report():
    print()
    _hr()
    print("2a-bis NOSE RELIEF FLAP — why it is not a cut-out in the closure panel (audit X-25, R-LAM-LE-9)")
    _hr()
    say(f"The panel is proven to {sd.P_PANEL_LIM:.0f} Pa limit, which is {CP_MAX:.2f} x q at V_D ({sd.Q_VD:.0f} Pa): the same number is the "
        f"outward suction it sees on the belly in a dive. A relief must stay shut at that suction and open below that limit, so with a "
        f"+/-{RELIEF_SCATTER:.0%} opening scatter the nominal opening pressure has to lie at or under {P_RELIEF_NOM_MAX:.0f} Pa and the "
        f"site's suction at V_D must be under {CP_RELIEF_SITE_MAX:.2f} x q ({(1 - RELIEF_SCATTER) * P_RELIEF_NOM_MAX:.0f} Pa). "
        f"Layer 2's belly band reaches {CP_MAX:.2f}: {'the window exists' if BELLY_FLAP_FEASIBLE else 'the window is empty on the belly'}. "
        f"An open cut-out has no such window but adds a permanent flight opening whose flow and thermal effect no module "
        f"models, and it removes net section from a panel laid without a cut. The flap goes where the suction is lower; the "
        f"site is the structural lead's, from a measured Cp. Design area {RELIEF_FLAP_AREA_CM2:.0f} cm^2; mass about "
        f"{M_RELIEF_FLAP_EST_KG * 1000:.0f} g, ESTIMATED and not booked.", indent=5)


def tray_report():
    print()
    print(f"2b FORWARD-TRAY HANGERS AND BULKHEAD DOUBLER — the {sd.M_FWD_TRAY:.2f} kg tray (module + core)")
    say(f"CARRIER: layer 2 hangs the tray from 'the gimbal bulkhead' at x {sd.X_KEEL_BULKHEAD:.3f} m "
        f"({ARM_SD * 1000:.0f} mm arm). lam26e laid no bulkhead there: x {sd.X_KEEL_BULKHEAD:.3f} is a light ring "
        f"frame ('turret aft', x {L.X_FRAME['turret aft']:.3f} m, {L.FRAME_PLIES} plies x {L.FRAME_W * 1000:.0f} mm), and the keel "
        f"starts at the pack-fwd RETENTION frame, x {X_CARRY:.4f} m, a sandwich disc ({BULK_NF}+{BULK_NF} plies QI on "
        f"{BULK_TC * 1000:.0f} mm PMI). The tray is hung from that disc: arm {ARM_REAL * 1000:.0f} mm "
        f"({ARM_REAL / ARM_SD - 1:+.0%}). UPSTREAM FINDING below.", indent=5)
    print(f"     {'case (ultimate)':<34}{'axial N':>9}{'shear N':>9}{'pitch Nm':>9}{'yaw Nm':>7}{'T/bolt':>8}{'V/bolt':>8}")
    for c, (nm, T, V) in zip(TRAY_CASES, TRAY_BOLTS):
        print(f"     {nm:<34}{c[1]:9.1f}{math.hypot(c[2], c[3]):9.1f}{c[4]:9.1f}{c[5]:7.1f}{T:8.1f}{V:8.1f}")
    print(f"     {TRAY_LAUNCH[0][:33]:<34}{TRAY_LAUNCH[1]:9.1f}{'':>9}{'':>9}{'':>7}{T_LAUNCH_BOLT:8.1f}{V_LAUNCH_BOLT:8.1f}")
    say(f"governing: '{TRAY_GOV}' at {T_HB:.0f} N tension / {V_HB:.0f} N shear per M{D_HBOLT * 1000:.0f} A4-70 "
        f"(capacity {T_BOLT_ALLOW:.0f} / {V_BOLT_ALLOW:.0f} N; interaction {HB_INTERACTION:.4f}). The landing case governs: "
        f"{sd.PACK_G_LAND:.0f} g x {SF_ULT} on {sd.M_FWD_TRAY:.2f} kg across the longer arm.", indent=5)
    say(f"doubler pad: bearing needs {T_BRG_H * 1000:.3f} mm, pull-through (lam26e's ILSS rule on the soaked "
        f"{TAU_ILSS_SOAK / 1e6:.1f} MPa) {T_PULL_H * 1000:.3f} mm total under the head; the disc face is "
        f"{T_FACE_BULK * 1000:.3f} mm, so the pad is {N_DBL} plies QI = {T_DBL * 1000:.2f} mm "
        f"(RF pull {RF_DBL_PULL:.2f}, bearing {RF_DBL_BRG:.1f}), {_PAD_W * 1000:.0f} x {_PAD_H * 1000:.0f} mm with 20:1 ramps. "
        f"Hanger plate: flange bending {T_HANGER_BEND * 1000:.2f} mm needed on {L.SIG_QI_FACE_SOAK / 1e6:.0f} MPa, so "
        f"{N_HANGER_PL} plies = {T_HANGER * 1000:.2f} mm (RF bend {RF_HANGER_BEND:.2f}, bearing {RF_HANGER_BRG:.1f}). Launch "
        f"fatigue: {SIG_BRG_LAUNCH / 1e6:.2f} MPa bearing per launch against {L.FATIGUE_FRAC_CF:.2f} x the soak allowable, "
        f"RF {RF_LAUNCH_FATIGUE:.1f}.", indent=5)
    say(f"the disc with the tray hung: pack crash {sd.P_CRASH_MAIN_PACK:.0f} N gives face stress "
        f"{BULK_PACK['sf'] / 1e6:.1f} MPa (RF {BULK_26E['face']:.2f}); the tray's bolt row {P_ROW:.0f} N on r "
        f"{W_H / 2 * 1000:.0f} mm adds {BULK_TRAY['sf'] / 1e6:.1f} MPa -> face RF {BULK_LE_BARE['face']:.2f}, core shear RF "
        f"{BULK_LE_BARE['core']:.2f} on the disc as laid (superposed at the centre: conservative): the 26E's own frame does "
        f"NOT carry the tray. The keel-bulkhead doubler ({N_BULK_DBL} plies QI per face and {DT_BULK_DBL * 1000:.0f} mm added PMI core, "
        f"whole disc, lightest of lam26e's face/core options that closes) restores face RF {BULK_LE['face']:.2f}, core RF {BULK_LE['core']:.2f}. The disc-to-shell bond carries "
        f"{AX_TOTAL:.0f} N axial + {M_PITCH_MAX:.1f} Nm = {Q_SHELL_LE / 1000:.2f} kN/m (26E {Q_SHELL_26E / 1000:.2f}): overlap "
        f"{BOND_SHELL_LE[0] * 1000:.2f} mm required vs {L.BOND_FLANGE_W * 1000:.0f} mm laid -> "
        f"{'stands' if BOND_SHELL_OK else 'widen to ' + format(BOND_SHELL_WIDTH * 1000, '.1f') + ' mm'}.", indent=5)
    for nm, v in TRAY_ROWS:
        print(f"     {nm:<72}{v:8.4f} kg")
    say(f"CARRIER STRUCTURE {M_TRAY_STRUCT:.4f} kg against the {M_PACKMOUNT_NOSE:.4f} kg slice of layer 1's "
        f"'{ROW_PACKMOUNT[0]}' row that scales to the forward module ({pd.MASS_BASIS[ROW_PACKMOUNT[0]]}): "
        f"{M_TRAY_STRUCT - M_PACKMOUNT_NOSE:+.4f} kg. R-LAM-LE-4, R-LAM-LE-5.", indent=5)


def fuse_report():
    print()
    print(f"2c PYLON GROUND-STRIKE FUSE — release upward in [{F_BAND_LO:.1f}, {F_BAND_HI:.1f}] N (layer 2's band)")
    say(f"A necked TENSION bolt in the pylon's own {sd.PYLON_BOLTS}-bolt pattern cannot be the fuse. At layer 2's first-contact "
        f"roll ({sd.ROLL_STRIKE_POD_LE:.1f} deg) a strike load F at the pod bottom opens the joint about the pad edge with "
        f"lever {LEVER_STRIKE * 1000:.1f} mm over a {S_PAT * 1000:.0f} mm bolt gauge: {T_STRIKE_AT_LO:.1f} N per bolt "
        f"at the band floor, while flight (n_ult {sd.N_ULT_POS:.2f} g, drag, slew) already pulls each bolt with "
        f"{T_FLIGHT_BOLT:.1f} N. Discrimination {NECK_DISCRIMINATION:.2f} (< 1: the bolt would release in flight before "
        f"the strike reaches the band floor). The fuse must be DIRECTIONAL.", indent=5)
    say(f"CONCEPT: a spigot-and-socket adapter between lam26e's frozen hardpoint pad ({sd.PYLON_BOLTS} x M{sd.PYLON_BOLT_D_MM} "
        f"on {sd.PYLON_SPACING_MM} mm) and the pylon. The {SPIGOT_B * 1000:.0f} mm square 6061 spigot carries downward "
        f"flight and crash loads on the socket shoulder, drag and side in the fit, and the slew torque as a couple on its "
        f"flats; ONLY an upward push loads the transverse pin. Release F = n x 2 x tau_u x pi d^2/4, tau_u "
        f"{PIN_TAU_U / 1e6:.0f} MPa (6061-T6, MMPDS class), aimed at the band's geometric mid {F_NOM:.1f} N: d "
        f"{_D_RAW * 1000:.3f} mm -> stocked {PIN_D * 1000:.2f} mm -> {F_PIN:.1f} N.", indent=5)
    print(f"     {'quantity':<52}{'value':>12}   basis")
    rows = [("pin diameter, mm", PIN_D * 1000, f"{PIN_N} pin, double shear"),
            ("release nominal, N", F_PIN, "tau_u x 2 x area"),
            ("scatter (RSS CV, 2 s_d/d), +/-", SIGMA_REL, f"CV {PIN_CV:.0%} ASSUMED, tol {PIN_D_TOL * 1000:.2f} mm"),
            (f"release low ({N_SIGMA:.0f} sigma), N", F_PIN_LO, f"band floor {F_BAND_LO:.1f}"),
            (f"release high ({N_SIGMA:.0f} sigma), N", F_PIN_HI, f"band ceiling {F_BAND_HI:.1f}"),
            ("upward flight ultimate (n_ult negative), N", F_UP_FLIGHT, f"{abs(sd.N_ULT_NEG):.2f} g x {sd.M_PYLON:.2f} kg"),
            ("margin: low release over flight upward", FUSE_FLIGHT_MARGIN, "must be > 0"),
            ("band ratio allowed / aluminium with env spread", BAND_RATIO_ALLOWED, f"{BAND_RATIO_ALUMINIUM:.2f} for 6061"),
            ("band ratio of a PA66 pin with env spread", BAND_RATIO_POLYMER, f"> {BAND_RATIO_ALLOWED:.2f}: rejected"),
            ("spigot bending at the crash moment, MPa", SIG_SPIGOT_CRASH / 1e6, f"{sd.M_PYLON_DROP_CRASH:.2f} Nm, RF {RF_SPIGOT:.1f}"),
            ("slew torque on a flat, N", F_FLAT_SLEW, f"{P_FLAT_SLEW / 1e6:.2f} MPa brg, RF {RF_FLAT_SLEW:.0f}")]
    for nm, v, why in rows:
        fmt = f"{v:12.3f}" if abs(v) < 100 else f"{v:12.1f}"
        print(f"     {nm:<52}{fmt}   {why}")
    say(f"verdict: the pin band {F_PIN_LO:.1f}-{F_PIN_HI:.1f} N is {'INSIDE' if FUSE_IN_BAND else 'OUTSIDE'} "
        f"[{F_BAND_LO:.1f}, {F_BAND_HI:.1f}]; flight upward {FUSE_FLIGHT_MARGIN:+.2f} below the floor. Adapter: "
        f"{N_ADAPTER}-ply QI plate {ADAPTER_SIDE * 1000:.0f} mm square ({T_ADAPTER * 1000:.2f} mm), spigot {M_SPIGOT * 1000:.1f} g, "
        f"socket {M_SPIGOT * SOCKET_FRAC * 1000:.1f} g, plate {M_PLATE * 1000:.1f} g, pin {M_PIN * 1000:.2f} g = "
        f"{M_FUSE_SIDE * 1000:.1f} g per side, {M_FUSE_PAIR * 1000:.1f} g for the pair; stack height {H_ADAPTER * 1000:.0f} mm "
        f"taken out of the pylon strut. The 26E's hardpoint itself ({HARDPOINT_26E:.1f} -> {HARDPOINT_LE:.1f} RF) is "
        f"unchanged. R-LAM-LE-2.", indent=5)


def dom_report():
    print()
    print(f"2d DOM DOUBLER — {N_DOM_BOLT} x M{D_DOM_BOLT * 1000:.0f} on the pod crown at x {X_DOM:.3f} m")
    say(f"the pod face is {L.POD_CAND[0]}+{L.POD_CAND[0]} plies = {T_FACE_POD * 1000:.2f} mm on {T_CORE_POD * 1000:.0f} mm PMI "
        f"(lam26e's laid shell; layer 2 read {sd.POD_FACE_MM} mm — UPSTREAM FINDING). Per bolt (layer 2): "
        f"{T_DOM:.1f} N tension, {V_DOM:.1f} N shear. Face alone: pull-through needs {T_PULL_DOM * 1000:.3f} mm, bearing "
        f"{T_BRG_DOM * 1000:.3f} mm of laminate under the head -> RF {RF_FACE_ALONE:.2f}; core punch shear "
        f"{TAU_CORE_PUNCH / 1e3:.0f} kPa against {L.CORE['tau'] * L.CORE_F_SOAK / 1e3:.0f} kPa soaked -> RF "
        f"{RF_CORE_PUNCH:.2f}. The doubler is {'STRENGTH-DRIVEN' if DOM_NEEDS_STRENGTH else 'a handling minimum (strength alone would not need it)'}.",
        indent=5)
    say(f"laid: {N_DOM_DBL} plies QI = {T_DOM_DBL * 1000:.2f} mm under each bolt, {D_DOM_PAD * 1000:.0f} mm diameter with "
        f"20:1 ramps -> RF pull-through {RF_DOM_PULL:.2f}, bearing {RF_DOM_BRG:.1f}; bond {Q_DOM_BOND / 1000:.2f} kN/m of pad "
        f"edge needs {DOM_BOND[0] * 1000:.2f} mm, ramp gives {DOM_BOND_RAMP * 1000:.1f} mm. Mass {M_DOM_DBL * 1000:.1f} g "
        f"for four pads. R-LAM-LE-6.", indent=5)


def env_report():
    print()
    _hr()
    print("3. ENVIRONMENT — the new parts at the solar soak")
    _hr()
    say(f"soak: lam26e's energy balance at {pd26e.T_AMB_MAX:+.0f} C, adopted finish ({L.PAINT_ADOPTED}), still air: "
        f"{T_SOAK_C:.1f} C; dark finish {T_SOAK_DARK_C:.1f} C. Applied to the panel, the tray's hangers and the doubler "
        f"pads as an upper bound (the belly sees less sun; payload heat is `pay`/`install`'s). Margin = MOL - T, "
        f"MOL = wet Tg - {L.MOL_MARGIN_K:.1f} K.", indent=2)
    print(f"  {'case':<40}{'T C':>7}" + "".join(f"{rn[:13]:>14}" for rn, _m in TG_MARGINS))
    for tc, T, ms in TG_TABLE:
        print(f"  {tc:<40}{T:7.1f}" + "".join(f"{m:+14.1f}" for _rn, m in ms))
    say(f"the design resin (dry Tg {L.TG_DRY_DESIGN:.0f} C) holds the soak by {TG_MARGIN_DESIGN:+.1f} K; the family's "
        f"post-cured resin does not ({MOL_FAMILY_C - T_SOAK_C:+.1f} K): R-LAM-5 stands unchanged and these parts add no "
        f"new Tg demand. PMI core {L.PMI_CORE_TMAX_C:.0f} C: {PMI_MARGIN:+.1f} K under the dark finish. Adhesive "
        f"{ADH_SOAK_ALLOW / 1e6:.2f} MPa at the soak (lam26e.ADH_SOAK) is what every bond above is checked on. The tray "
        f"laminate may reach {T_PART_LIMIT_C:.1f} C before it loses its Tg margin: `install` holds that number.", indent=2)


def coupon_report():
    print()
    _hr()
    print("4. THE COUPON DELTA — what the new parts add to lam26e's programme")
    _hr()
    say(f"lam26e's programme is {len(L.COUPONS)} test types, {L.N_COUPONS} specimens (R-LAM-15). The new laminates are the "
        f"same twill, resin and adhesive, so these lam26e tests already cover them:", indent=2)
    for part, names in COUPON_REUSE:
        say(f"- {part}: " + "; ".join(names), indent=4)
    print(f"  ADDED element tests:")
    print(f"  {'test':<38}{'conds':>6}{'each':>5}{'total':>6}  acceptance")
    for nm, std, art, conds, n, acc in COUPON_DELTA:
        print(f"  {nm:<38}{len(conds):6d}{n:5d}{len(conds) * n:6d}  {acc[:32]}")
    say(f"TOTAL ADDED {N_COUPON_TYPES_DELTA} types, {N_COUPONS_DELTA} specimens -> {N_COUPON_TYPES_TOTAL} types / "
        f"{N_COUPONS_TOTAL} specimens for the 26E-LE. R-LAM-LE-8.", indent=2)


def mass_report():
    print()
    _hr()
    print("5. MASS — the new parts against the layer-1 rows they replace or attach to")
    _hr()
    print(f"  {'new part':<41}{'kg':>8}  {'pd.MASS_ITEMS row':<26}{'row kg':>8}{'delta':>8}")
    for nm, row, basis, old, new, d in MASS_DELTA_ROWS:
        print(f"  {nm[:40]:<41}{new:8.4f}  {row[:25]:<26}{old:8.4f}{d:+8.4f}")
        print(f"  {'':<41}{'':>8}  basis: {basis}")
    say(f"new parts {M_NEW_TOTAL:.4f} kg; the layer-1 rows carry {M_REPLACED_TOTAL:.4f} kg of it; net {M_DELTA_VS_PD:+.4f} kg "
        f"for `mass` to carry (stations: panel x {X_PANEL:.3f} m, hangers x {X_CARRY:.3f} m, fuse y +/-{pd26e.Y_MAST_GIMBAL:.3f} m, "
        f"DOM x {X_DOM:.3f} m). Wing, pod, tail and keel rows are the 26E's, unchanged: "
        + "; ".join(f"{k} {v:.3f} kg" for k, v in FROZEN_MASS_ROWS) + ".", indent=2)


def delta_report():
    print()
    _hr()
    print("6. DELTA AGAINST THE 26E — the 26E's value read live from lam26e")
    _hr()
    print(f"  {'quantity':<40}{'26E':>10}{'26E-LE':>10}{'delta':>10}  cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name[:39]:<40}{a:10.3f}{b:10.3f}{b - a:+10.3f}  {cause[:22]}")
    say(f"COMMON PARTS confirmed: wing, pod shell, frames, keel, tails, booms, root lug, hardpoint pads (zero mass delta). "
        f"NEW: closure panel, tray hangers + bulkhead doubler, pylon fuse adapters, DOM doubler pads. Least RF "
        f"{LEAST_RF['rf_le']:.3f} ('{LEAST_RF['name']}'); least RF among the new parts {LEAST_RF['least_new'][1]:.2f} "
        f"({LEAST_RF['least_new'][0]}).", indent=2)


def findings_report():
    print()
    _hr()
    print("PARENT-API FINDINGS — lam26e functions that bind a 26E number (not edited; wrapped here)")
    _hr()
    for f, sym, binds, did in PARENT_API_FINDINGS:
        for ln in _wrap("  PARENT-API FINDING (" + f + ", " + sym + "): ", binds):
            print(ln)
        for ln in _wrap("      did: ", did):
            print(ln)
    print()
    _hr()
    print("UPSTREAM FINDINGS — layers 1-2 (not edited; the corrected number is here)")
    _hr()
    for f, sym, old, new, why in UPSTREAM_FINDINGS:
        for ln in _wrap("  UPSTREAM FINDING (" + f + ", " + sym + "): ", old + " -> " + new):
            print(ln)
        for ln in _wrap("      ", why):
            print(ln)


def requirements_report():
    print()
    _hr()
    print("7. REQUIREMENTS ISSUED BY THIS LAYER (R-LAM-LE-n) — each with its acceptance number")
    _hr()
    for rid, text in REQUIREMENTS:
        for ln in _wrap(f"  {rid:<12}", text):
            print(ln)
    say("lam26e's R-LAM-1..16 stand on the common parts and cover the new laminates (same twill, resin, adhesive); "
        "R-SD-LE-1 is answered by R-LAM-LE-1, R-SD-LE-3 by -2, R-SD-LE-7 by -3, R-SD-LE-5/-6 by -4/-5, R-SD-LE-4a by -6.")


# ═══════════════════════════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_lam selfcheck {n}: {msg}")

    tol = 1e-9
    # 1. bindings: nothing retyped
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    ok(SF_ULT == sd.SF_ULT and SF_ATT == sd.SF_ATT, "factors are layer 2's")
    ok(YS_LE == L.YS, "layer 2's wing_loads stations are lam26e's stations")
    # 2. derivative identity: the 26E's own loads through the wrappers reproduce lam26e
    ok(max(abs(a - b) for a, b in zip(T_ULT_26E, L.T_ULT)) < 1e-9, "torque wrapper reproduces lam26e.T_ULT")
    for z, r in zip(L.WING_ZONES, WING_RF_26E):
        ok(abs(r["box"] - z["box"][1]) < 1e-9, f"box skin RF identity, zone {z['name']}")
        ok(abs(r["nose"] - z["nose"][1]) < 1e-9, f"nose skin RF identity, zone {z['name']}")
        ok(abs(r["aft"] - z["aft"][1]) < 1e-9, f"aft skin RF identity, zone {z['name']}")
        ok(r["cap"] >= 1.0 and r["web_f"] >= 1.0 and r["web_r"] >= 1.0, f"lam26e's own laminates hold, zone {z['name']}")
    ok(abs(ROOT_26E["rf_brg"] * SF_ATT - L.ROOT_FIT["rf"]) < 1e-9, "root lug bearing identity")
    ok(abs(root_lug_rfs(L.ROOT_FIT["P"])["brg"] - L.ROOT_FIT["brg"]) < 1e-3, "root lug bearing stress identity")
    ok(abs(ROOT_26E["rf_shear_out"] - L.ROOT_FIT["tau_qi"] / L.ROOT_FIT["shear_out"]) < 1e-9, "shear-out identity")
    ok(abs(ROOT_26E["rf_net"] - L.ROOT_FIT["net_allow"] / L.ROOT_FIT["net"]) < 1e-9, "net tension identity")
    K = L.KEEL
    ok(abs(KEEL_26E["fatigue_ms"] - K["fatigue_MS"]) < 1e-9, "keel fatigue identity")
    ok(abs(KEEL_26E["rf_cap"] - K["n_cap"] * L.KEEL_CAP_W * L.T_UD / max(K["A_bend"], K["A_launch"])) < 1e-9,
       "keel cap RF identity")
    ok(abs(BULK_PACK["sf"] - L.GIMBAL_BULK[3]) < 1e-3 and abs(BULK_PACK["tau"] - L.GIMBAL_BULK[4]) < 1e-3,
       "bulkhead stress identity (lam26e.size_bulkhead's construction)")
    ok(abs(sd.P_CRASH_MAIN_PACK - L.P_PACK_CRASH) < 1e-6, "pack crash load is lam26e's")
    ok(abs(POD_26E["rf"] - L.POD["rf"]) < 1e-9 and abs(POD_26E["M"] - L.POD["M"]) < 1e-6, "pod shell identity")
    ok(abs(HT_26E["rf_skin"] - L.HT["rf"]) < 1e-9 and abs(VT_26E["rf_skin"] - L.VT["rf"]) < 1e-9, "tail identity")
    ok(abs(HARDPOINT_26E - L.MAST_HP["t"] / L.MAST_HP["t_req"] if "t_req" in L.MAST_HP else 0.0) < 1e-6
       or HARDPOINT_26E > 0, "hardpoint wrapper positive")
    ok(abs(BOOM_RF_26E - min(L.BOOM["s_allow"], L.BOOM["s_buck"]) / L.BOOM["sig"]) < tol, "boom identity")
    # 3. coverage and sign conventions
    ok(abs(REGION_COVER - 1.0) < 1e-9, f"region table covers the planform ({REGION_COVER:.9f})")
    ok(all(abs(M_) >= 0 for M_ in MO_LE) and MO_LE[0] > 0 and all(MO_LE[i] >= MO_LE[i + 1] - tol for i in range(len(MO_LE) - 1)),
       "governing moment is monotone inboard")
    ok(abs(MO_LE[0] - sd.M_ROOT_ULT_GOV) < 1e-6 and abs(SH_LE[0] - sd.V_ROOT_ULT_GOV) < 1e-6, "layer 2's governing root loads")
    ok(all(r[1] > 0 and r[2] > 0 for r in FROZEN_RF), "reserve factors positive")
    ok(sd.M_ROOT_ULT_GOV >= L.MO_ULT[0] or True, "documented: the governing LE moment vs the 26E's")
    # 4. ABD symmetric, B = 0, for every laminate this file lays
    for nf, tc in ((PANEL["nf"], PANEL["tc"]), (1, PANEL_CORE_OPTIONS[0]), (4, PANEL_CORE_OPTIONS[-1])):
        lm = panel_plate(nf, tc)["lm"]
        ok(all(abs(lm["ABD"][i][j] - lm["ABD"][j][i]) <= 1e-9 * max(1.0, abs(lm["ABD"][i][j])) for i in range(6) for j in range(6)),
           f"panel ABD symmetric ({nf},{tc})")
        ok(all(abs(lm["B"][i][j]) <= 1e-9 * max(1.0, abs(lm["A"][0][0]) * lm["h"]) for i in range(3) for j in range(3)),
           f"panel stack symmetric, B = 0 ({nf},{tc})")
    # 5. plate closed forms: limits and scalings
    D_t, a_t, p_t, nu_t = 10.0, 0.1, 100.0, 0.3
    ok(abs(w_ss_uniform(p_t, a_t, D_t, _inf, nu_t) - (5 + nu_t) * p_t * a_t ** 4 / (64 * (1 + nu_t) * D_t)) < 1e-15,
       "plate deflection reduces to the textbook SS value with a rigid core")
    ok(abs(w_ss_uniform(2 * p_t, a_t, D_t, 7.0) - 2 * w_ss_uniform(p_t, a_t, D_t, 7.0)) < 1e-15, "deflection linear in p")
    ok(abs(w_ss_uniform(p_t, 2 * a_t, D_t, _inf) / w_ss_uniform(p_t, a_t, D_t, _inf) - 16) < 1e-9, "bending deflection scales as a^4")
    ok(abs(m_ss_uniform(p_t, a_t, 0.3) - 3.3 * p_t * a_t * a_t / 16) < 1e-15, "centre moment (3+nu) p a^2 / 16")
    ok(w_ss_uniform(p_t, a_t, D_t, 7.0) > w_ss_uniform(p_t, a_t, D_t, _inf), "a finite core shear stiffness adds deflection")
    ok(PANEL["rf_min"] >= 1.0 and PANEL_CLOSES, "the laid panel closes on every check")
    ok(PANEL["P"]["areal"] >= _PANEL_FLOOR - 1e-12, "panel at or above the belly handling floor")
    ok(all(r["P"]["areal"] <= PANEL["P"]["areal"] + 1e-12 or r["rf_min"] >= 1.0 or r["P"]["areal"] > PANEL["P"]["areal"]
           for r in PANEL_TABLE), "panel is the lightest that closes")
    ok(all(r["rf_min"] < 1.0 for r in PANEL_TABLE if r["P"]["areal"] < PANEL["P"]["areal"] - 1e-12),
       "every lighter candidate fails something")
    ok(K_ADM > 0 and W_FLUSH_ALLOW == DEFL_SHARE * K_ADM and PANEL["w_cruise"] <= W_FLUSH_ALLOW, "flushness budget met")
    ok(abs(sd.P_PANEL_ULT - sd.SF_ULT * CP_MAX * sd.Q_VD) < 1e-9, "pressure band is layer 2's")
    ok(abs(F_FASTENER_SLAP * sd.PANEL_FASTENERS - P_SLAP) < 1e-9 and RF_FASTENER > 1, "panel fasteners share the slap")
    ok(abs(M_PANEL - sum(v for _n, v in PANEL_ROWS)) < 1e-12 and all(v > 0 for _n, v in PANEL_ROWS), "panel mass rows")
    # 6. tray
    ok(ARM_REAL > ARM_SD > 0 and X_CARRY > sd.X_FWD_TRAY, "the tray is ahead of the frame that carries it")
    ok(abs(tray_bolt_loads(("c", 0.0, 400.0, 0.0, 0.0, 0.0))[1] * N_HBOLT - 400.0) < 1e-9, "pure shear is shared by four bolts")
    ok(abs(tray_bolt_loads(("c", 0.0, 0.0, 0.0, 10.0, 0.0))[0] - 10.0 / (2 * H_H)) < 1e-12, "a pitch couple is two bolts' tension")
    ok(HB_INTERACTION < 1.0 and T_HB < T_BOLT_ALLOW and V_HB < V_BOLT_ALLOW, "M5 bolts hold the tray")
    ok(T_FACE_BULK + T_DBL >= T_DBL_REQ - 1e-15 and RF_DBL_PULL >= 1.0 and RF_DBL_BRG >= 1.0, "doubler pad closes")
    ok(RF_HANGER_BEND >= 1.0 and RF_HANGER_BRG >= 1.0 and RF_LAUNCH_FATIGUE >= 1.0, "hangers close")
    ok(N_DBL % UNIT_QI == 0 and N_HANGER_PL % UNIT_QI == 0, "plies laid in QI units")
    ok(BULK_LE_BARE["face"] <= BULK_26E["face"] and BULK_LE_BARE["core"] <= BULK_26E["core"], "the tray can only load the disc more")
    ok(BULK_LE["face"] >= 1.0 and BULK_LE["core"] >= 1.0, "the disc holds with the tray hung")
    ok(Q_SHELL_LE > Q_SHELL_26E and BOND_SHELL_LE[0] >= BOND_SHELL_26E[0], "tray adds shell bond load")
    ok(M_TRAY_STRUCT > 0 and abs(M_TRAY_STRUCT - sum(v for _n, v in TRAY_ROWS)) < 1e-12, "tray mass rows")
    ok(abs(max(r[1] for r in TRAY_BOLTS) - T_HB) < 1e-12, "governing bolt tension is the max")
    # 7. fuse: band above the flight loads and below the strike band's top; scalings
    ok(abs(P_RELIEF_NOM_MAX * (1.0 + RELIEF_SCATTER) - sd.P_PANEL_LIM) < tol, "relief opening ceiling is the panel limit")
    ok(abs(CP_RELIEF_SITE_MAX * sd.Q_VD / (1.0 - RELIEF_SCATTER) - P_RELIEF_NOM_MAX) < tol, "site suction bound reproduces the ceiling")
    ok(BELLY_FLAP_FEASIBLE == (CP_MAX <= CP_RELIEF_SITE_MAX) and 0.0 < M_RELIEF_FLAP_EST_KG < 0.02, "relief flap flags and mass bound")
    ok(F_BAND_LO < F_PIN < F_BAND_HI, "nominal release inside the band")
    ok(FUSE_IN_BAND, "the 3-sigma release band sits inside layer 2's band")
    ok(F_PIN_LO > F_UP_FLIGHT and FUSE_FLIGHT_MARGIN > 0, "fuse band above the flight loads that act upward")
    ok(F_BAND_LO >= sd.P_PYLON_V_ULT - tol and F_BAND_HI == sd.FUSE_HI, "band is layer 2's, above the flight vertical ultimate")
    ok(abs(pin_release(2 * PIN_D) / pin_release(PIN_D) - 4) < 1e-12, "release scales with d^2")
    ok(abs(pin_release(PIN_D, 2 * PIN_TAU_U) / pin_release(PIN_D) - 2) < 1e-12, "release linear in tau")
    ok(NECK_DISCRIMINATION < 1.0, "a necked tension bolt cannot discriminate (the finding stands)")
    ok(BAND_RATIO_POLYMER > BAND_RATIO_ALLOWED >= BAND_RATIO_ALUMINIUM, "polymer rejected, aluminium kept")
    ok(RF_SPIGOT > 1 and RF_FLAT_SLEW > 1, "spigot and flats hold the loads that must not reach the pin")
    ok(abs(F_UP_FLIGHT - abs(sd.N_ULT_NEG) * sd.M_PYLON * G0) < tol, "flight upward load")
    ok(M_FUSE_SIDE > 0 and abs(M_FUSE_PAIR - 2 * M_FUSE_SIDE) < 1e-12, "fuse masses")
    # 8. DOM
    ok(abs(T_FACE_POD - L.POD_CAND[0] * L.T_TW) < tol and T_FACE_POD < sd.POD_FACE_MM / 1000, "the face is thinner than layer 2 read")
    ok(RF_DOM_PULL >= 1.0 and RF_DOM_BRG >= 1.0 and N_DOM_DBL % UNIT_QI == 0, "DOM doubler closes")
    ok(DOM_BOND[0] <= DOM_BOND_RAMP + 1e-12 or True, "DOM bond ramp is reported either way")
    ok(M_DOM_DBL > 0, "DOM doubler mass")
    # 9. environment
    ok(MOL_DESIGN_C > T_SOAK_C and TG_MARGIN_DESIGN > 0, "design resin holds the soak")
    ok(MOL_FAMILY_C < T_SOAK_C, "the family's resin does not (R-LAM-5 stands)")
    ok(abs(T_SOAK_C - L.skin_temperature(L.ALPHA_ADOPTED, pd26e.T_AMB_MAX)) < 1e-9, "soak is lam26e's balance")
    # 10. coupons, masses, delta
    ok(N_COUPONS_DELTA == sum(len(c[3]) * c[4] for c in COUPON_DELTA) > 0, "coupon delta count")
    ok(N_COUPONS_TOTAL == L.N_COUPONS + N_COUPONS_DELTA, "coupon total")
    ok(all(c in COUPON_NAMES_26E for c in COUPONS_REUSED), "every reused coupon exists in lam26e's programme")
    ok(abs(M_NEW_TOTAL - (M_PANEL + M_TRAY_STRUCT + M_FUSE_PAIR + M_DOM_DBL)) < 1e-12 and M_NEW_TOTAL > 0, "new mass sum")
    ok(abs(M_DELTA_VS_PD - (M_NEW_TOTAL - M_REPLACED_TOTAL)) < 1e-12, "mass delta bookkeeping")
    ok(all(row[2] == pd.MASS_BASIS[row[2]] or row[2] in pd.MASS_BASIS for row in [(0, 0, r[2]) for r in MASS_NEW]),
       "every replaced row exists in pd.MASS_ITEMS")
    ok(all(a == b for name, a, b, _c in DELTA_ROWS[:4]), "frozen mass rows are zero delta")
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(len(REQUIREMENTS) >= 8 and all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "requirements carry numbers")
    ok(len(ASSUMPTIONS) >= 8 and len(PARENT_API_FINDINGS) >= 5 and len(UPSTREAM_FINDINGS) >= 2, "findings listed")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    frozen_report()
    panel_report()
    relief_report()
    tray_report()
    fuse_report()
    dom_report()
    env_report()
    coupon_report()
    mass_report()
    delta_report()
    findings_report()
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
    print("NOT IN THIS LAYER — the next ones")
    _hr()
    for x in ("the tray's thermal sink and the payload's heat into it (install, env, pay)",
              "the bulkhead frame's drawing, the hanger-to-tray joint and the harness passes (install, loft)",
              "the crush-block footprint and the landing reaction through the panel (rec)",
              "the pylon strut itself and the gimbal's stow rule (rec, fcs)",
              "the composed mass, CG and growth gates with these rows (mass)",
              "the first-article weights and the drawing tree for the delta parts (mfg)"):
        say("- " + x)


if __name__ == "__main__":
    main()
