#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
fischer26ele_mass.py -- layer 3 mass module of the Fischer 26E-LE: the composed weight statement.

WHAT THIS IS
  The adjudicator of mass for the 26E-LE. Layer 1 (fischer26ele_pd) prices the aircraft from eighteen
  mass rows; the twelve wave-1 siblings (pay, prop, install, dyn, flutter, lam, loft, sys, env, rec,
  ops, sig) each re-price some of those rows from their own build-ups, and several claim the same
  kilograms. This module splits the rows into owned parts, awards each part to one claimant with a
  computed reason, re-runs the recovery and the string-count closure on the composed statement, and
  publishes the composed MTOW, CG envelope, station time, growth gates and the D4 repricing.
  It imports the siblings guarded and prints which it found.

WHAT THIS IS NOT
  Not a new design, not a weighing (the weights stay ESTIMATED or CALCULATED until an aircraft is on
  a scale), and not a performance, antenna, RF-link or employment model: no antenna gain, pattern,
  EIRP, J/S, jamming, DF range or accuracy, pointing, tracking or employment is computed here; page
  figures are cited by ledger key. Flutter owns no row and is not composed.

METHOD AND SOURCES
  1. Parts engine: every pd row is a list of parts summing to the row exactly (zero-substitution
     sweep reproduces pd.MTOW and pd.cg_envelope); stations are mass-weighted over parts.
  2. Adjudication: one owner per part; the loser's kilograms are listed as rejected.
  3. Convergence: the composed mass feeds rec's bag, parachute and reefing solve, which feeds the mass.
  4. Closure: pd's R-LE-CG candidates (balance, mass-match, ceiling, station-time floor) on the composed
     statement, per string count from loft's as-packed layouts; the adopted count follows STRINGS_RULE
     ("station-time floor first", the owner's ruling of 2026-10-06), falling back to pd's mass-match order.
  5. Mission: pd.mission, then prop's eta, sys hotel, prop's BEMT chain, then sd's trim drag at the
     composed mass and CG; station time with and without trim.
  6. Growth: dead mass a station can take before the aft, forward, ceiling, airbag or time gate trips.
  Sources: fischer26e_mass, fischer26e_pd, fischer26e_rec (layer 0, frozen); fischer26ele_pd, _sd
  (layers 1-2); the wave-1 siblings above. Pure stdlib (math, io, contextlib, dataclasses).
"""
import math
import io
import contextlib
from dataclasses import dataclass

import fischer26e_pd as pd26e         # layer 0: the frozen frame
import fischer26e_sd as sd26e         # layer 0
import fischer26e_mass as mass26e     # layer 0: the parent's composition (parts, registry pattern)
import fischer26e_rec as rec26e       # layer 0: the airbag functions rec's wrappers call
import fischer26e_sys as sys26e       # layer 0: the station orbit's bank (ASSUMED there), for the hold pattern
import fischer26ele_pd as pd          # layer 1: the EW fit, closed
import fischer26ele_sd as sd          # layer 2: structures, stability, trim


# ─────────────────────────────────────────────────── sibling imports, guarded
def _sibling(tag):
    """Import a wave-1 module quietly; None if it is absent or broken."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return __import__("fischer26ele_" + tag)
    except Exception:
        return None


# "ops" is NOT imported: no part, owner or symbol here reads fischer26ele_ops ("26E:ops" in P26_TAGS is the
# parent's own composition inside mass26e), and fischer26ele_ops imports this module (a cycle otherwise).
SIBLING_TAGS = ("pay", "prop", "install", "dyn", "flutter", "lam", "loft", "sys", "env", "rec", "sig", "stab", "idn", "msh")
_MODS = {t: _sibling(t) for t in SIBLING_TAGS}
pay, prop, install, dyn, flutter, lam, loft, sysm, env, rec, sig, stab, idn, msh = (_MODS[t] for t in SIBLING_TAGS)
FOUND = tuple(t for t in SIBLING_TAGS if _MODS[t] is not None)
MISSING = tuple(t for t in SIBLING_TAGS if _MODS[t] is None)
NOT_COMPOSED = (("flutter", "stiffness model: its rows integrate lam's, it owns no statement row"),
                ("sig", "no mass row, no station, no power item"),
                ("ops", "not imported: owns no row; the launch corner is pd26e.launch_case; fischer26ele_ops imports this module"),
                ("fcs", "consumes this statement (wave 2); not imported"),
                ("mfg", "consumes this statement (wave 2); not imported"))


def have(tag):
    return _MODS.get(tag) is not None


# ─────────────────────────────────────────────────────── constants, imported
MTOW = pd.MTOW                          # layer 1's frozen mass; asserted in selfcheck()
G0 = pd.G0
S_REF = pd26e.S_REF
X_NP = sd.X_NP                          # layer 2's neutral point, fraction of MAC
SM_GATE = pd.SM_GATE
SM_GATE_HI = pd.SM_GATE_HI
SM_DESIGN_MARGIN = pd.SM_DESIGN_MARGIN
SM_TARGET = SM_GATE + SM_DESIGN_MARGIN  # = loft's SM_TARGET
M_CEILING = pd.M_LAUNCH_CEILING
MTOW_26E = pd26e.MTOW
T_FLOOR_H = pd.T_ONSTATION_F7LE         # the station-time floor: the page's own figure
NP_MAX = pd.NOSE_P_MAX_VOLUME           # strings the vacated well holds, ASSUMED by layer 1
FITS = pd.FITS
BASES = mass26e.BASES
W = pd.W
assert MTOW == pd.MTOW
assert pd.M_BALLAST == 0.0, "composition assumes layer 1 closes with strings alone"

ROW_NAMES_L1 = tuple(r[0] for r in pd.mass_items(dP=0, m_ballast=0.0))


def _row(prefix, dP=None):
    return [r[0] for r in pd.mass_items(dP=pd.DP_NOSE if dP is None else dP, m_ballast=0.0)
            if r[0].startswith(prefix)][0]


R_WING, R_POD, R_TAIL = mass26e.R_WING, mass26e.R_POD, mass26e.R_TAIL
R_GIMBAL, R_STARLINK = mass26e.R_GIMBAL, mass26e.R_STARLINK
R_MOTOR, R_PACK, R_MOUNT = mass26e.R_MOTOR, mass26e.R_PACK, mass26e.R_MOUNT
R_MASTS, R_DOME = _row("mast gimbals"), _row("dorsal dome")
R_AVIONICS, R_HARNESS, R_SERVOS = mass26e.R_AVIONICS, mass26e.R_HARNESS, mass26e.R_SERVOS
R_REC, R_SHOE, R_HEATERS = _row("recovery system"), mass26e.R_SHOE, _row("heaters")
R_FWD = _row("forward pack module")
R_CORE = _row("EW SDR core")
R_PANEL = _row("turret-well closure")
R_HDELTA = _row("cluster coax")
P26_TAGS = ("lam", "loft", "install", "prop", "dyn", "env", "ops", "sys")   # the 26E's own modules
OWNERS_LE = ("pay", "install", "lam", "loft", "sys", "env", "rec", "dyn", "prop", "stab", "idn", "msh")
ACTIVE_ALL = tuple("26E:" + t for t in P26_TAGS) + tuple(t for t in OWNERS_LE if have(t))
STEP_M = loft.STEP if have("loft") else 0.005
BASIS_CLASS = {"layer-1 estimate (this file)": "ESTIMATED", "26E layer-1 estimate": "ESTIMATED",
               "computed, cell-by-cell (cell ASSUMED)": "CALCULATED", "26E build-up (cited)": "CITED"}


# ═══════════════════════════════════════ 1. the parts: what each module claims, row by row
@dataclass(frozen=True)
class Part:
    """One part of one layer-1 row. `owner` None: layer 1 stands (kg = l1). `new` is the
    adopted kg; `x`, `z` (m) are the part's own station when the owner's substitution is
    in force, else the row's."""
    row: str
    label: str
    l1: float
    owner: object
    new: float
    b1: str
    b2: str
    x: object = None
    z: object = None

    @property
    def delta(self):
        return self.new - self.l1


def _keep(row, label, l1, basis):
    return Part(row, label, l1, None, l1, basis, basis)


def _sub(row, label, l1, owner, new, b1, b2, active, x=None, z=None):
    """The part with `owner`'s kg if the owner is active, else layer 1's."""
    if owner in active and new is not None:
        return Part(row, label, l1, owner, new, b1, b2, x, z)
    return Part(row, label, l1, None, l1, b1, b1)


def _b1(row):
    return BASIS_CLASS.get(pd.MASS_BASIS.get(row, ""), "ESTIMATED")


def _p26(name, m_row, active):
    """The 26E's own composed parts of a common row, from the parent's function."""
    tags = tuple(t for t in P26_TAGS if "26E:" + t in active)
    out = []
    for lab, l1, own, new, b1, b2 in mass26e._parts_for_row(name, m_row, {}, tags, 1.0, None):
        out.append(Part(name, lab, l1, None if own is None else "26E:" + own, new, b1, b2))
    return out


# ───────────────────────────── the forward module, built for any dP from install's rows
def install_module(dP):
    """install's forward module for `dP` strings. install builds one module at a fixed
    P_NOSE (PARENT-API FINDING 3): per-string rows scale with dP, the enclosure, foam and
    film with the box's skin at W = dP x PITCH, the slave BMS, fuse and connector are one
    per module. At dP = install.P_NOSE it is install.NOSE_MODULE_MASS exactly."""
    k = dP / install.P_NOSE
    N = install.NOSE
    Wd = dP * install.PITCH
    area = 2 * (N["L"] * Wd + N["L"] * N["H"] + Wd * N["H"])
    ka = area / install.A_NOSE_SURF
    rows = []
    for (lab, m, src), kind in zip(install.NOSE_MODULE_ROWS,
                                   ("n", "n", "n", "one", "area", "area", "area", "n", "one", "one")):
        f = k if kind == "n" else (ka if kind == "area" else 1.0)
        rows.append((lab, m * f, src))
    return dict(P=dP, rows=rows, m=sum(r[1] for r in rows) if dP > 0 else 0.0, area=area)


def _nose_rows(dP):
    return install_module(dP)["rows"] if dP > 0 else []


# ─────────────────────────── the tray structure: the adjudicated build-up
def tray_structure(dP):
    """The forward tray's structure as adjudicated (kg per element, owner), scaled with the
    mass the tray hangs (forward module + SDR core) from install's and lam's single build at
    install.P_NOSE. Elements: lam's hangers, pads, adhesive and bulkhead disc doubler; install's
    floor, bolts and straps. Rejected: install's hangers and pads, pay's plate (section 3)."""
    ref = install_module(install.P_NOSE)["m"] + pd.M_SDR_CORE
    s = (install_module(dP)["m"] + pd.M_SDR_CORE) / ref
    el = [("hangers (lam, laminate)", "lam", lam.M_HANGERS, lam.X_TRAY_STRUCT),
          ("doubler pads under the hangers (lam)", "lam", lam.M_DBL_PADS, lam.X_TRAY_STRUCT),
          ("adhesive under the pads (lam)", "lam", lam.M_TRAY_ADH, lam.X_TRAY_STRUCT),
          ("keel-bulkhead disc doubler (lam)", "lam", lam.M_BULK_DBL, lam.X_TRAY_STRUCT),
          ("bond-flange widening (lam)", "lam", lam.M_BOND_WIDEN, lam.X_TRAY_STRUCT),
          ("floor, 2+2 twill on PMI (install)", "install", install.TRAY_STRUCT_ROWS[1][1], install.X_TRAY_STRUCT),
          ("bolts, 4 x M5 (install)", "install", install.TRAY_STRUCT_ROWS[3][1], install.X_TRAY_STRUCT),
          ("straps + buckles (install)", "install", install.TRAY_STRUCT_ROWS[4][1], install.X_TRAY_STRUCT)]
    return [(lab, own, m * s, x) for lab, own, m, x in el]


# ───────────────────────────── layer-1 values the parts replace, read live
def _l1_core_items():
    return [(n, m) for n, m, _s in pd.SDR_CORE_ITEMS]


def _hdelta_new():
    return sysm.HARNESS_ADDED_KG


# ═══════════════════════════════════════ 2. the loft layout per candidate
_LAY = {}


def layout_for(dP, active):
    """(shift m, layout dict or None): loft's smallest keel-bulkhead-and-pack shift that holds
    dP strings and the tray (loft.evaluate, cached); layer 1's drawing for dP = 0 (PARENT-API
    FINDING 4: loft.evaluate returns no layout for an empty well)."""
    if "loft" not in active or not have("loft"):
        return 0.0, None
    if dP not in _LAY:
        if dP == 0:
            _LAY[dP] = (0.0, loft.layout_l1(), True)
        else:
            res = (None, None, False)
            for k in range(0, loft.DELTA_STEPS_MAX + 1):
                r = loft.evaluate("", dP, k * STEP_M)
                if r["fits"]:
                    res = (k * STEP_M, r["lay"], True)
                    break
            _LAY[dP] = res
    sh, lay, ok = _LAY[dP]
    return sh, lay


def fits_well(dP):
    layout_for(dP, ACTIVE_ALL)
    return _LAY.get(dP, (None, None, False))[2] if have("loft") else dP <= NP_MAX


def stations_for(dP, fit, active):
    """{row: (x, z)} — loft's as-packed stations on layout_for(dP), else layer 1's."""
    rows = pd.mass_items(dP=dP, m_ballast=0.0, **fit)
    sh, lay = layout_for(dP, active)
    if lay is not None:
        rows = loft.rows_le(lay, dP, 0.0, **fit)
    return {r[0]: (r[2], r[3]) for r in rows}


# ═══════════════════════════════════════ 3. the recovery fixed point at the composed mass
_REC = {}
_REC_LAST = []                          # [(m_less_rec, m_rec)] of the last solve, the warm start
REC_SLOPE_SEED = 0.07                   # kg of recovery per kg of airframe, a seed only (never a result)


def solve_rec(m_less_rec, x_cg, z_cg):
    """rec's whole outer loop (bag -> parachute mass fixed point -> reefing schedule) with
    the airframe mass it lowers as an argument: rec._outer_loop binds M_AIRFRAME_LESS_REC at
    import (PARENT-API FINDING 2), so it is replicated here on rec's own public functions. At
    rec's own inputs it reproduces rec.M_REC (selfcheck)."""
    key = (round(m_less_rec, 7), round(x_cg, 5), round(z_cg, 5))
    if key in _REC:
        return _REC[key]
    if _REC_LAST:     # warm start from the nearest solved state: rec's map is a contraction of slope ~0.07
        m_prev = m_less_rec + _REC_LAST[0][1] + REC_SLOPE_SEED * (m_less_rec - _REC_LAST[0][0])
    else:
        m_prev = m_less_rec + rec.M_REC
    sched = rec.schedule_le(m_prev, rec26e.canopy_area(m_prev))
    out = None
    for k in range(1, 9):
        ab = rec.size_bag_le(m_prev)
        M, r, it = rec.converge_mass_le(ab[0], sched, m_less_rec=m_less_rec, m0=m_prev,
                                        x_cg=x_cg, z_cg=z_cg)
        s2 = rec.schedule_le(M, r["S_o"])
        same = (s2["n_stages"] == sched["n_stages"]
                and all(abs(a - b) < 1e-6 for a, b in zip(s2["stages"], sched["stages"]))
                and abs(M - m_prev) < 1e-6)
        sched, m_prev = s2, M
        out = dict(h0=ab[0], bag=ab[1], M=M, m_rec=M - m_less_rec, r=r, sched=sched, passes=k,
                   m_para=r["m_para"], m_bag=r["m_bag"], m_block=r["m_mech"], S_o=r["S_o"])
        if same:
            break
    _REC[key] = out
    _REC_LAST[:] = [(m_less_rec, out["m_rec"])]
    return out


# ═══════════════════════════════════════ 4. the composed weight statement
def _parts_row(name, m_row, ctx):
    """The parts of one layer-1 row (kg, owner, basis) under the context's active set."""
    A = ctx["active"]
    dP = ctx["dP"]
    sh = ctx["shift"]
    P = []
    if name in (R_WING, R_POD, R_TAIL, R_MOTOR, R_PACK):
        return _p26(name, m_row, A)
    if name == R_MOUNT:
        P = _p26(name, m_row, A)
        nm = pd.nose_module(dP)["m"]
        allow = pd26e.STRUCT_PACK_FRAC * nm
        P.append(_sub(name, "tray allowance in layer 1's scaled row", allow, "install", 0.0,
                      "ESTIMATED", "CALCULATED", A))
        if "install" in A and "lam" in A and dP > 0:
            for lab, own, m, x in tray_structure(dP):
                P.append(_sub(name, lab, 0.0, own, m, "ESTIMATED", "CALCULATED", A,
                              x=x + sh))
        elif "install" in A and dP > 0:
            for lab, own, m, x in tray_structure(dP):
                if own == "install":
                    P.append(_sub(name, lab, 0.0, own, m, "ESTIMATED", "CALCULATED", A, x=x + sh))
        return P
    if name == R_FWD:
        P.append(_sub(name, "module: cells, holders, interconnect, BMS slave, box, foam, film, potting",
                      m_row, "install", install_module(dP)["m"], _b1(name), "CALCULATED", A))
        return P
    if name == R_CORE:
        items = _l1_core_items()
        keys = (("SoM + carrier", "pay", pay.M_SOM_CARRIER, "ESTIMATED"),
                ("C2 chain", "pay", pay.M_C2_CHAIN, "ESTIMATED"),
                ("power conditioning (210 W rated)", "pay", pay.M_CONVERTERS, "ESTIMATED"),
                ("heatsink + duct", "install", install.M_SDR_SINK + install.M_SDR_DUCT, "CALCULATED"),
                ("enclosure + box fasteners (pay's plate rejected)", "pay",
                 pay.M_ENCLOSURE + pay.FASTENERS_BOX_KG, "CALCULATED"))
        for (_n, l1), (lab, own, new, b2) in zip(items, keys):
            P.append(_sub(name, lab, l1, own, new, _b1(name), b2, A))
        P.append(_sub(name, "RX protection: GNSS and C2 filters + limiters (in no pay row)", 0.0, "pay",
                      pay.M_RX_PROTECTION, "ESTIMATED", "ESTIMATED", A))
        return P
    if name == R_MASTS:
        P.append(_sub(name, "mast-gimbal LRUs, 2", m_row, "pay", 2 * pay.M_GIMBAL_LRU, _b1(name), "ESTIMATED", A))
        P.append(_sub(name, "pylon ground-strike fuse adapters, 2", 0.0, "lam", lam.M_FUSE_PAIR,
                      "ESTIMATED", "CALCULATED", A))
        P.append(_sub(name, "pylon base stiffening plies (adapter plate, wing pad), 2", 0.0, "stab",
                      stab.DM_ADOPTED if stab is not None else None, "ESTIMATED", "CALCULATED", A))
        return P
    if name == R_AVIONICS:
        P = [_keep(name, name, m_row, _b1(name))]
        if idn is not None:
            for lab, kg, x, z, b2 in idn.PARTS:
                P.append(_sub(name, "identification set: " + lab, 0.0, "idn", kg, "ESTIMATED", b2, A, x=x, z=z))
        if msh is not None:
            for lab, kg, x, z, b2 in msh.PARTS:
                P.append(_sub(name, "mesh node: " + lab, 0.0, "msh", kg, "ESTIMATED", b2, A, x=x, z=z))
        return P
    if name == R_DOME:
        P.append(_sub(name, "DOM LRU", m_row, "pay", pay.M_DOM_LRU, _b1(name), "ESTIMATED", A))
        P.append(_sub(name, "DOM doubler pads, 4", 0.0, "lam", lam.M_DOM_DBL, "ESTIMATED", "CALCULATED", A))
        return P
    if name == R_PANEL:
        return [_sub(name, "closure panel (disc, frame, bond, fasteners)", m_row, "lam", lam.M_PANEL,
                     _b1(name), "CALCULATED", A)]
    if name == R_HDELTA:
        return [_sub(name, "payload runs: coax, feeds, CAN, interlocks, forward link", m_row, "sys",
                     sysm.HARNESS_ADDED_KG, _b1(name), "CALCULATED", A, x=sysm.HARNESS_ADDED_X, z=0.0)]
    if name == R_HARNESS:
        P = _p26(name, m_row, A)
        P.append(_sub(name, "runs the swap removes: gimbal, Starlink, mast pods, dome (credit)", 0.0, "sys",
                      -sysm.HARNESS_REMOVED_KG, "CITED", "CALCULATED", A))
        return P
    if name == R_SERVOS:
        return [_sub(name, "servos + linkages", m_row, "dyn", dyn.ACTUATION_MASS, _b1(name), "CALCULATED", A)]
    if name == R_HEATERS:
        return [_sub(name, "pitot, window, controller, tray film", m_row, "env", env.M_HEATER_ROW_LE,
                     _b1(name), "ESTIMATED", A)]
    if name == R_REC:
        r = ctx.get("rec")
        lay = ctx["lay"]
        if r is not None and "rec" in A:
            if lay is not None and "loft" in A:
                st = (lay["canopy"], lay["bag"], lay["turret_stn"])
            else:
                st = ((None, None),) * 3
            return [Part(name, "canopy, lines, reefing, pilot chute, hatch, sequencer", m_row, "rec", r["m_para"],
                         _b1(name), "CALCULATED", st[0][0], st[0][1]),
                    Part(name, "airbag, blower, doors, straps", 0.0, "rec", r["m_bag"], _b1(name),
                         "CALCULATED", st[1][0], st[1][1]),
                    Part(name, "nose crush block under the closure panel", 0.0, "rec", r["m_block"],
                         _b1(name), "CALCULATED", st[2][0], st[2][1])]
        return [_keep(name, "recovery row (layer 1: fraction of the mass it lowers)", m_row, _b1(name))]
    return [_keep(name, name, m_row, _b1(name))]


def _statement(dP, fit, active, rec_res, lay, shift):
    ctx = dict(dP=dP, fit=fit, active=active, rec=rec_res, lay=lay, shift=shift)
    st = stations_for(dP, fit, active)
    rows, parts = [], []
    for name, m_row, _x, _z, basis in pd.mass_items(dP=dP, m_ballast=0.0, **fit):
        ps = _parts_row(name, m_row, ctx)
        if abs(sum(p.l1 for p in ps) - m_row) > 1e-9:
            raise AssertionError(f"parts of '{name}' sum to {sum(p.l1 for p in ps):.9f}, layer 1 has {m_row:.9f}")
        x0, z0 = st[name]
        m = sum(p.new for p in ps)
        sx = sum(p.new * (p.x if p.x is not None else x0) for p in ps)
        sz = sum(p.new * (p.z if p.z is not None else z0) for p in ps)
        rows.append((name, m, sx / m if m else x0, sz / m if m else z0, basis))
        parts.append((name, ps))
    return rows, parts


def compose(dP=None, fit=None, active=None, rec_res=None, loop=None):
    """The composed weight statement for one payload fit at dP forward strings.
    With rec active the recovery is the fixed point m = m_rest + m_rec(m, CG) on rec's own
    outer loop; `rec_res` carries one aircraft's single parachute across fits."""
    dP = pd.DP_NOSE if dP is None else dP
    fit = {} if fit is None else fit
    active = ACTIVE_ALL if active is None else active
    shift, lay = layout_for(dP, active)
    if "rec" in active and have("rec") and rec_res is None:
        x_cg, z_cg = pd.X_CG, pd.Z_CG
        prev = None
        for it in range(1, 9):
            rows, _p = _statement(dP, fit, active, None, lay, shift)
            m_less = sum(r[1] for r in rows if r[0] != R_REC)
            rec_res = solve_rec(m_less, x_cg, z_cg)
            rows, parts = _statement(dP, fit, active, rec_res, lay, shift)
            m, x, z = pd.statement(rows)
            if loop is not None:
                loop.append((it, m_less, rec_res["m_rec"], m, x, z))
            if prev is not None and abs(rec_res["m_rec"] - prev) < 1e-7:
                break
            prev = rec_res["m_rec"]
            x_cg, z_cg = x, z
    rows, parts = _statement(dP, fit, active, rec_res, lay, shift)
    m, x, z = pd.statement(rows)
    return dict(rows=rows, parts=parts, m=m, x=x, z=z, cg=pd.cg_frac(x), dP=dP, fit=fit, active=active,
                rec=rec_res, shift=shift, lay=lay)


def compose_fits(dP=None, active=None, loop=None):
    """All five fits of pd.FITS; the one parachute is sized on the full set and carried by all."""
    dP = pd.DP_NOSE if dP is None else dP
    active = ACTIVE_ALL if active is None else active
    full = compose(dP, {}, active, None, loop)
    out = [(FITS[0][0], full)]
    for name, kw in FITS[1:]:
        out.append((name, compose(dP, kw, active, full["rec"])))
    return out


def envelope(cases):
    fr = [c["cg"] for _, c in cases]
    return min(fr), max(fr)


def row_kg(comp, name):
    return [r[1] for r in comp["rows"] if r[0] == name][0]


def row_x(comp, name):
    return [r[2] for r in comp["rows"] if r[0] == name][0]


def row_z(comp, name):
    return [r[3] for r in comp["rows"] if r[0] == name][0]


# ═══════════════════════════════════════ 5. the mission at the composed mass
X_MAC_LE = pd26e.X_MAC_LE
MAC = pd26e.MAC
RHO_ST, MU_ST = pd.RHO_ST, pd.MU_ST
EAS_PER_TAS = math.sqrt(pd.RHO_ST / pd.RHO_SL)
CHAINS = (("L1", "layer 1: pd.mission, pd eta, pd hotel"),
          ("ETA", "+ prop's eta (prop.mission_at), pd hotel"),
          ("HOTEL", "+ sys's hotel (sys.HOTEL_SYS_W)"),
          ("FULL", "+ prop's BEMT/motor/ESC/pack chain, pack resistance of this dP, no trim"),
          ("TRIM", "FULL + sd's trim drag recomputed at this mass and CG"))


def r_pack(dP):
    """Pack resistance of 12S(P_main + dP)P, ohm — pd.PACK['R_pack'] for any dP."""
    return pd.PACK_S * pd.CELL["R_dc"] / (pd.P_MAIN + dP)


def e_usable(dP):
    """Usable energy, Wh: the 26E's main pack plus dP forward strings."""
    return pd26e.E_USABLE_WH + pd.nose_module(dP)["E_usable"]


def trim_dcd(m, cg, V_tas):
    """sd.trim_drag at the composed mass, CG and cruise speed; the layer-2 function itself."""
    return sd.trim_drag(cg, m, V_tas * EAS_PER_TAS, pd.drag_polar, V_tas, RHO_ST, MU_ST)


def mission_chain(m, dP, cg, kind, hotel=None):
    """On-station hours and the cruise point on one of CHAINS at mass m with dP forward strings
    (`hotel` overrides the chain's hotel: layer 1's, to reproduce prop's published times)."""
    E = e_usable(dP)
    hot = hotel if hotel is not None else (sysm.HOTEL_SYS_W if kind in ("HOTEL", "FULL", "TRIM") else pd.HOTEL_W)
    eta = (prop.ETA_PROP_CRUISE_LE, prop.ETA_PROP_CLIMB_LE)
    if kind == "L1":
        r = pd.mission(m=m, E_usable=E)
        return dict(t=r["t"], V=r["V"], P=r["P"], E_climb=r["E_climb"], t_climb=r["t_climb"], dCD=0.0, hotel=hot,
                    E=E, E_desc=r["E_desc"], roc=r["roc"], CL=r["CL"], LD=r["LD"])
    if kind in ("ETA", "HOTEL"):
        r = prop.mission_at(*eta, m=m, E_usable=E, hotel=hot)
        return dict(t=r["t"], V=r["V"], P=r["P"], E_climb=r["E_climb"], t_climb=r["t_climb"], dCD=0.0, hotel=hot,
                    E=E, E_desc=r["E_desc"], roc=r["roc"], CL=r["CL"], LD=r["LD"])
    rc = prop.mission_at(*eta, prop.shaft_power_available_le, m=m, E_usable=E, hotel=hot)
    dcd = trim_dcd(m, cg, rc["V"])["dCD"] if kind == "TRIM" else 0.0
    pt = prop.trim_point_le(prop.PROP, rc["V"], pd.STATION_ALT, m=m, r_pack=r_pack(dP), hotel=hot, cd_trim=dcd)
    t = prop.onstation_le(pt["P_el_total"], rc["E_climb"], E, rc["E_desc"])
    return dict(t=t, V=rc["V"], P=pt["P_el_total"], E_climb=rc["E_climb"], t_climb=rc["t_climb"], dCD=dcd,
                hotel=hot, E=E, E_desc=rc["E_desc"], roc=rc["roc"], CL=rc["CL"], LD=rc["LD"], eta_prop=pt["eta_prop"], rpm=pt["rpm"])


def fleet(t_station, V, t_climb_s):
    """Airframes to hold THREE_UP on station: pd.fleet_rotation's construction at this
    mission's own climb time and cruise speed (pd's reads layer 1's MISSION globals)."""
    t_turn = t_climb_s / 3600 + 2 * pd.TRANSIT_KM * 1000 / V / 3600 + pd.T_RECHARGE_H
    cycle = t_station + t_turn
    need = pd.THREE_UP * cycle / t_station
    return dict(t_turn=t_turn, cycle=cycle, need=need, n=math.ceil(need - 1e-9))


def launch_corner(m):
    """The hot-and-high corner launch at mass m: the catapult's mean g, the peak rail g and the
    kg left under the launcher's ceiling."""
    lc = pd26e.launch_case(m=m, h=pd.FIELD_ELEV_MAX, dT=pd.DT_HOT)
    return dict(a_g=lc["a_g"], peak_g=pd.peak_rail_g(lc), margin=M_CEILING - m, lc=lc)


# ═══════════════════════════════════════ 6. the R-LE-CG closure on the composed statement
DP_SCAN = tuple(range(0, NP_MAX + 1))


def candidate(dP, full_chain=True):
    """Everything one forward-string count does to the composed aircraft."""
    loop = []
    cs = compose_fits(dP, loop=loop)
    comp = cs[0][1]
    lo, hi = envelope(cs)
    m = comp["m"]
    out = dict(dP=dP, shift=comp["shift"], cases=cs, comp=comp, m=m, cg_fwd=lo, cg_aft=hi,
               sm_aft=X_NP - hi, sm_fwd=X_NP - lo, E=e_usable(dP), loop=loop,
               launch=launch_corner(m), rec=comp["rec"])
    out["t_l1"] = mission_chain(m, dP, comp["cg"], "L1")["t"]
    if full_chain:
        out["t_full"] = mission_chain(m, dP, comp["cg"], "FULL")["t"]
        out["chain_trim"] = mission_chain(m, dP, comp["cg"], "TRIM")
        out["t_trim"] = out["chain_trim"]["t"]
    return out


CANDS = {}
for _dP in DP_SCAN:
    if fits_well(_dP):
        CANDS[_dP] = candidate(_dP)
DP_NO_FIT = tuple(d for d in DP_SCAN if d not in CANDS)       # loft: the well holds no more


def least_dp(pred):
    for d in sorted(CANDS):
        if pred(CANDS[d]):
            return d
    return None


def most_dp(pred, lo=0):
    ok = [d for d in sorted(CANDS) if d >= lo and pred(CANDS[d])]
    return ok[-1] if ok else None


DP_BAL_C = least_dp(lambda c: c["sm_aft"] >= SM_TARGET - 1e-12)            # least strings that hold the CG target
DP_CLOSE_GATE_C = least_dp(lambda c: c["sm_aft"] >= SM_GATE - 1e-12)       # to the bare gate
DP_MATCH_C = most_dp(lambda c: c["m"] <= MTOW_26E + 1e-12, lo=DP_BAL_C or 0)   # mass-matched to the 26E
DP_CEIL_C = most_dp(lambda c: c["m"] <= M_CEILING)                         # the launcher's ceiling
DP_TIME_C = least_dp(lambda c: c["t_trim"] >= T_FLOOR_H)                   # least strings that hold the station floor
MASS_MATCH_HOLDS = DP_MATCH_C is not None

# ───────────────────────── the string-count selection rule (owner ruling, 2026-10-06)
# USER_RULING: on 2026-10-06 the project owner adopted the station-time-floor closure, knowingly
# breaking the 26E mass match (R-mass-LE-4). The rule below encodes that ruling; it is not a
# derivation. Order: (1) the least strings that hold the station-time floor (DP_TIME_C), provided
# loft's well holds the module (membership of CANDS), the composed mass is at or under the launcher
# ceiling and the CG gate holds on every fit (aft SM >= gate + design margin, forward SM <= upper
# gate); otherwise (2) pd's old order: the most strings mass-matched to the 26E, then BAL if under
# the ceiling, then the ceiling-limited count.
STRINGS_RULE = "station-time floor first"
USER_RULING = ("Owner ruling 2026-10-06: adopt the least string count that holds the F.7LE station-time floor, "
               "provided it fits loft's well, stays at or under the launcher ceiling and holds the CG gate; the "
               "26E mass match (R-mass-LE-4) is knowingly given up where that count exceeds the 26E's MTOW.")


def _time_rule_ok(d):
    if d is None or d not in CANDS:
        return False
    c = CANDS[d]
    return (c["m"] <= M_CEILING and c["sm_aft"] >= SM_TARGET - 1e-12 and c["sm_fwd"] <= SM_GATE_HI + 1e-12)


TIME_RULE_APPLIES = _time_rule_ok(DP_TIME_C)
# Added 2026-10-07 with the mesh node: when the floor cannot be held under the launcher ceiling (the station-time count
# fails the ceiling or the CG gate), the owner's station-time priority is followed as far as the launcher allows: the most
# strings at or under the ceiling that hold the CG gate and fit the well. The earlier order fell straight to the mass match,
# which is a cliff (one string, 754 s short of the floor, against three strings, 158 s short). The owner confirms or reverts.
CEIL_RULE_APPLIES = (not TIME_RULE_APPLIES) and _time_rule_ok(DP_CEIL_C)
STATION_PRIORITY = TIME_RULE_APPLIES or CEIL_RULE_APPLIES      # the owner's station-time priority decided the count
if TIME_RULE_APPLIES:
    STRINGS_COMPOSED = DP_TIME_C
    STRINGS_BASIS = "station-time floor (owner ruling 2026-10-06)"
elif CEIL_RULE_APPLIES:
    STRINGS_COMPOSED = DP_CEIL_C
    STRINGS_BASIS = ("launcher-ceiling count: the station-time count fails the ceiling or CG gate, so the most strings the launcher "
                     "accepts (the owner's station-time priority, followed as far as the ceiling allows)")
elif DP_MATCH_C is not None:
    STRINGS_COMPOSED = DP_MATCH_C
    STRINGS_BASIS = "mass-matched to the 26E (fallback: the station-time count fails the ceiling or CG gate)"
elif DP_BAL_C is not None and CANDS[DP_BAL_C]["m"] <= M_CEILING:
    STRINGS_COMPOSED = DP_BAL_C
    STRINGS_BASIS = "CG-closing (fallback)"
else:
    STRINGS_COMPOSED = DP_CEIL_C if DP_CEIL_C is not None else DP_BAL_C
    STRINGS_BASIS = "ceiling-limited (fallback)"
FILL_C = DP_CEIL_C                      # D4 at the composed mass: strings to the launcher's ceiling
ADOPTED = CANDS[STRINGS_COMPOSED]
FILL = CANDS[FILL_C] if FILL_C is not None else None
FILL_L1 = CANDS.get(pd.DP_FILL)         # layer 1's 12S23P, repriced at the composed mass
COMPOSED = ADOPTED["comp"]
CASES = ADOPTED["cases"]
MTOW_COMPOSED = COMPOSED["m"]
CG_FWD_COMPOSED, CG_AFT_COMPOSED = ADOPTED["cg_fwd"], ADOPTED["cg_aft"]
SM_AFT_COMPOSED = ADOPTED["sm_aft"]
SM_FWD_COMPOSED = ADOPTED["sm_fwd"]
DMTOW_COMPOSED = MTOW_COMPOSED - MTOW
MISSION_ADOPTED = {k: mission_chain(MTOW_COMPOSED, STRINGS_COMPOSED, COMPOSED["cg"], k) for k, _ in CHAINS}
T_ONSTATION_LEVEL = MISSION_ADOPTED["TRIM"]["t"]             # h, the trimmed chain in LEVEL flight (zero radius): the chain the
#                                                               string count was selected on (revision 4), kept as the level figure
T_ONSTATION_COMPOSED_NOTRIM = MISSION_ADOPTED["FULL"]["t"]
T_ONSTATION_COMPOSED_L1CHAIN = MISSION_ADOPTED["L1"]["t"]
DT_TRIM_COMPOSED_H = T_ONSTATION_LEVEL - T_ONSTATION_COMPOSED_NOTRIM
CD_TRIM_COMPOSED = MISSION_ADOPTED["TRIM"]["dCD"]


# ═══════════════════════════════════════ 5b. the hold pattern the station is BOOKED on (revision 6)
# Until revision 5 the station was booked as level flight at zero radius, and `wind` reported the bank of the
# station orbit as an UPSTREAM FINDING the books did not carry. From revision 6 the books carry the pattern the
# aircraft is planned to fly on station: a ground-fixed RACETRACK with its legs along the wind at station height,
# flown wings-level on the legs and turned through 180 deg at sys's orbit bank at each end. The legs are straight,
# so the pad under the gimbals sees no commanded roll and no turn yaw on them; the orbit (constant bank, a steady
# body yaw rate, and in wind a bank that swings with ground speed) is the FALLBACK when the footprint forces it.
# The pattern is sized to fit the stand-off band on any heading (the wind direction is the operator's, not ours):
# leg = band - 2 R_turn in calm air; in wind the turns drift downwind by w x T_turn and leg_for(w) shortens.
ORBIT_BANK_DEG = sys26e.ORBIT_BANK_DEG                        # deg, the bank of the turns and of the fallback orbit (ASSUMED in sys)
BAND_WIDTH_M = (pd.STANDOFF_MAX_KM - pd.STANDOFF_MIN_KM) * 1000.0   # m, the stand-off band (layer 1)
N_TURN = 1.0 / math.cos(math.radians(ORBIT_BANK_DEG))         # load factor in the turns (level coordinated turn)


def pattern(V, w=0.0, bank_deg=ORBIT_BANK_DEG, band_m=BAND_WIDTH_M):
    """The racetrack at TAS V in a wind w along its legs: turn radius and time at bank_deg, the leg that fits
    the band with the turns' drift, the leg times over the ground (upwind V-w, downwind V+w) and the time
    fraction spent turning. The orbit's figures (radius, lap) are the same turn closed on itself."""
    phi = math.radians(bank_deg)
    r = V * V / (G0 * math.tan(phi))
    t_turn = math.pi * r / V                                   # s, one 180 deg turn in the air mass
    leg = band_m - 2.0 * r - w * t_turn                        # m, the straight leg that keeps the footprint in the band
    if leg <= 0.0 or V - w <= 0.0:
        return dict(R=r, t_turn=t_turn, n=1.0 / math.cos(phi), leg=leg, fits=False, t_up=float("nan"), t_dn=float("nan"),
                    lap=float("nan"), f_turn=1.0, f_leg=0.0)
    t_up, t_dn = leg / (V - w), leg / (V + w)
    lap = t_up + t_dn + 2.0 * t_turn
    return dict(R=r, t_turn=t_turn, n=1.0 / math.cos(phi), leg=leg, fits=True, t_up=t_up, t_dn=t_dn, lap=lap,
                f_turn=2.0 * t_turn / lap, f_leg=(t_up + t_dn) / lap, orbit_lap=2.0 * math.pi * r / V)


def mission_pattern(chain, dP, w=0.0):
    """The TRIM chain's station re-booked on the racetrack (and on the orbit): the legs at the chain's own
    cruise power, the turns at the power of the same point with the lift N_TURN x W (prop's trim point at
    m x n: the induced drag follows the load factor, the trim drag is held, the hotel is the chain's)."""
    pat = pattern(chain["V"], w)
    pt_n = prop.trim_point_le(prop.PROP, chain["V"], pd.STATION_ALT, m=MTOW_COMPOSED * pat["n"], r_pack=r_pack(dP),
                              hotel=chain["hotel"], cd_trim=chain["dCD"])
    p_turn = pt_n["P_el_total"]
    p_lap = pat["f_leg"] * chain["P"] + pat["f_turn"] * p_turn
    t_lap = prop.onstation_le(p_lap, chain["E_climb"], chain["E"], chain["E_desc"])
    t_orbit = prop.onstation_le(p_turn, chain["E_climb"], chain["E"], chain["E_desc"])
    return dict(pattern=pat, P_leg=chain["P"], P_turn=p_turn, P_lap=p_lap, t=t_lap, t_orbit=t_orbit, w=w)


PATTERN_ADOPTED = mission_pattern(MISSION_ADOPTED["TRIM"], STRINGS_COMPOSED)
PATTERN_CALM = PATTERN_ADOPTED["pattern"]
T_ONSTATION_COMPOSED = PATTERN_ADOPTED["t"]                   # the number F.7LE should carry: the trimmed chain BOOKED ON THE RACETRACK
T_ONSTATION_ORBIT = PATTERN_ADOPTED["t_orbit"]                # h, the same chain if the whole station were the orbit (the fallback)
P_STATION_LAP_W = PATTERN_ADOPTED["P_lap"]                    # W at the pack, lap-averaged on the racetrack, calm
P_STATION_TURN_W = PATTERN_ADOPTED["P_turn"]                  # W at the pack in the turns (and on the orbit)
DT_PATTERN_MIN = (T_ONSTATION_LEVEL - T_ONSTATION_COMPOSED) * 60.0     # min the racetrack's turns cost against level flight
DT_ORBIT_MIN = (T_ONSTATION_LEVEL - T_ONSTATION_ORBIT) * 60.0          # min the orbit would cost against level flight
T_SHORT_H = T_FLOOR_H - T_ONSTATION_COMPOSED                  # h under the page's floor (negative: margin)
FLEET_COMPOSED = fleet(T_ONSTATION_COMPOSED, MISSION_ADOPTED["TRIM"]["V"], MISSION_ADOPTED["TRIM"]["t_climb"])
LAUNCH_COMPOSED = ADOPTED["launch"]
E_USABLE_COMPOSED = e_usable(STRINGS_COMPOSED)


# ═══════════════════════════════════════ 7. the claims, the deltas, the registry
T_TOL_H = 0.005          # h: the page quotes 2 decimals, so a time within half a unit of the last one equals it


def parts_of(comp):
    return [p for _n, ps in comp["parts"] for p in ps]


def _owners(comp):
    seen = []
    for p in parts_of(comp):
        if p.owner is not None and p.owner not in seen:
            seen.append(p.owner)
    return seen


def module_delta(comp, owner):
    """kg the owner's adopted parts add to the composed statement (sum of new - l1 over its parts)."""
    return sum(p.delta for p in parts_of(comp) if p.owner == owner)


L1_AT_ADOPTED = pd.statement(pd.mass_items(dP=STRINGS_COMPOSED, m_ballast=0.0))[0]   # layer 1's statement at these strings
D_STRINGS_KG = L1_AT_ADOPTED - MTOW              # kg the string count alone moves layer 1's mass
OWNERS_IN_ORDER = _owners(COMPOSED)
DELTA_BY_MODULE = {o: module_delta(COMPOSED, o) for o in OWNERS_IN_ORDER}
DELTA_26E_COMMON = sum(v for k, v in DELTA_BY_MODULE.items() if k.startswith("26E:"))   # the 26E's own composed revisions
DELTA_LE_NEW = sum(v for k, v in DELTA_BY_MODULE.items() if not k.startswith("26E:"))   # this wave's
assert abs(MTOW_COMPOSED - L1_AT_ADOPTED - sum(DELTA_BY_MODULE.values())) < 1e-9


def basis_mix(comp, which):
    mix = {b: 0.0 for b in BASES}
    for p in parts_of(comp):
        b = p.b2 if which == 2 else p.b1
        mix[b if b in mix else "ESTIMATED"] += p.new if which == 2 else p.l1
    return mix


BASIS_MIX_L1 = basis_mix(COMPOSED, 1)
BASIS_MIX = basis_mix(COMPOSED, 2)


def row_table(comp):
    """(row, layer-1 kg at these strings, its pd.MASS_BASIS basis, composed kg, delta, owners)."""
    out = []
    l1 = {r[0]: r[1] for r in pd.mass_items(dP=comp["dP"], m_ballast=0.0)}
    for name, ps in comp["parts"]:
        own = []
        for p in ps:
            if p.owner is not None and p.owner not in own:
                own.append(p.owner)
        m = sum(p.new for p in ps)
        out.append((name, l1[name], pd.MASS_BASIS.get(name, "layer-1 estimate (this file)"), m, m - l1[name],
                    ", ".join(own) if own else "layer 1 stands"))
    return out


ROW_TABLE = row_table(COMPOSED)
CLAIM_REGISTRY = [dict(row=p.row, part=p.label, owner=p.owner or "layer 1", l1=p.l1, kg=p.new, delta=p.delta,
                       basis=p.b2) for p in parts_of(COMPOSED)]
N_CLAIMS = len(CLAIM_REGISTRY)
N_CLAIMS_REPLACING = sum(1 for c in CLAIM_REGISTRY if c["owner"] != "layer 1")


def unclaimed_or_double():
    """Rows whose layer-1 kg is not partitioned exactly once by their parts, and duplicate part labels."""
    bad = []
    l1 = {r[0]: r[1] for r in pd.mass_items(dP=COMPOSED["dP"], m_ballast=0.0)}
    for name, ps in COMPOSED["parts"]:
        if abs(sum(p.l1 for p in ps) - l1[name]) > 1e-9:
            bad.append((name, "parts do not partition the row"))
        labs = [p.label for p in ps]
        if len(set(labs)) != len(labs):
            bad.append((name, "duplicate part label"))
    return bad


# ───────────────────────── the zero-substitution sweep: layer 1 reproduced to machine precision
def zero_sweep():
    err_m = err_cg = err_env = 0.0
    n = 0
    for dP in sorted({0, pd.DP_NOSE, pd.DP_BAL, STRINGS_COMPOSED}):
        z = compose_fits(dP, active=())
        ref = pd.cg_cases(dP)
        for (nm, c), r in zip(z, ref):
            err_m = max(err_m, abs(c["m"] - r[1]))
            err_cg = max(err_cg, abs(c["cg"] - r[3]), abs(c["x"] - pd.statement(pd.mass_items(dP=dP, m_ballast=0.0, **dict(FITS)[nm]))[1]))
            n += 1
        lo, hi = envelope(z)
        e = pd.cg_envelope(dP)
        err_env = max(err_env, abs(lo - e[0]), abs(hi - e[1]))
    return err_m, err_cg, err_env, n


SWEEP_ERR_M, SWEEP_ERR_CG, SWEEP_ERR_ENV, SWEEP_N = zero_sweep()
ZERO_MTOW = compose(pd.DP_NOSE, {}, ())["m"]       # must equal pd.MTOW


# ───────────────────────── the harness adjudication: computed, run by run
def _sys_overlap(run):
    n = run["name"]
    return n.startswith("tray -> pylon") or n.startswith("tray -> dorsal") or n.startswith("pack -> SDR tray")


def harness_comparison():
    ov = [r for r in sysm.HARNESS_ADDED if _sys_overlap(r)]
    un = [r for r in sysm.HARNESS_ADDED if not _sys_overlap(r)]
    kind = lambda rs, k: sum(r["m"] for r in rs if r["kind"] == k)
    pay_coax = sum(r["m"] for r in pay.CABLE_RUNS if r["kind"] == "coax")
    pay_pwr = sum(r["m"] for r in pay.CABLE_RUNS if r["kind"] == "power")
    pay_sig = sum(r["m"] for r in pay.CABLE_RUNS if r["kind"] == "signal")
    return dict(
        pay_cables=pay.M_CABLES, pay_conn=pay.M_CONNECTORS, pay_total=pay.M_HARNESS_DELTA,
        pay_coax=pay_coax, pay_pwr=pay_pwr, pay_sig=pay_sig, n_pay=len(pay.CABLE_RUNS),
        sys_total=sysm.HARNESS_ADDED_KG, sys_overlap=sum(r["m"] for r in ov), n_overlap=len(ov),
        sys_unique=sum(r["m"] for r in un), n_unique=len(un), unique_names=[r["name"] for r in un],
        sys_coax=kind(ov, "coax"), sys_pwr=kind(ov, "power"), sys_sig=kind(ov, "signal"),
        credit=sysm.HARNESS_REMOVED_KG, n_removed=len(sysm.HARNESS_REMOVED),
        install_bus=install.M_NOSE_BUS, install_tie=install.M_TIE,
        sys_feeds=sum(r["m"] for r in sysm.HARNESS_ADDED if r["kind"] == "power" and _sys_overlap(r)),
        sys_link=sum(r["m"] for r in sysm.HARNESS_ADDED if r["name"].startswith("forward module")),
        L_sys=sysm.HARNESS_ADDED_L_M, L_pay=pay.L_CABLE_TOTAL)


HCMP = harness_comparison()


# ───────────────────────── the adjudications table
def _kg(x):
    return f"{x:.4f}"


def adjudications():
    """(item, claimants, adopted, rejected, kg rejected, reason). Every item is substituted once;
    the rejected claim is published, not discarded. kg are the claims as each module states them."""
    out = []
    h = HCMP
    pay_plate = pay.M_TRAY_PLATE - pay.FASTENERS_BOX_KG
    fl_floor = install.TRAY_STRUCT_ROWS[1][1]
    out.append(("SDR sink + ram duct", f"pay {_kg(pay.M_HEATSINK_DUCT)} (class), install {_kg(install.M_SDR_SINK + install.M_SDR_DUCT)} (sized)",
                f"install {_kg(install.M_SDR_SINK + install.M_SDR_DUCT)}", f"pay {_kg(pay.M_HEATSINK_DUCT)}",
                pay.M_HEATSINK_DUCT,
                f"install sizes the plate-fin sink on the tray's {install.HEAT_TRAY_EMCON2_W:.1f} W at the hot station and the "
                f"{install.T_CASE_LIMIT_C:.0f} C case limit; pay's figure is {pay.Q_TRAY_DESIGN_W:.1f} W at "
                f"{pay.HS_W_PER_KG:.0f} W/kg (a class figure, its own words: `install` re-sizes). pay says so; the sized one stands"))
    out.append(("SDR tray plate", f"pay {_kg(pay_plate)} (1.5 mm Al plate), install {_kg(fl_floor)} (floor, PMI sandwich)",
                f"install floor {_kg(fl_floor)} (in the pack-mounting row)", f"pay plate {_kg(pay_plate)}", pay_plate,
                f"one floor carries the SDR box and the forward module (sd.M_FWD_TRAY {sd.M_FWD_TRAY:.2f} kg hangs from the keel "
                f"bulkhead); install sizes it on lam's allowables, pay's plate is geometry at {pay.RHO_AL:.0f} kg/m^3 with no load "
                f"case. pay's {_kg(pay.FASTENERS_BOX_KG)} kg of box fasteners are kept. If the box needs its own heat-spreading "
                f"plate the {_kg(pay_plate)} kg is the price"))
    out.append(("tray hangers", f"lam {_kg(lam.M_HANGERS)} (laminate), install {_kg(install.M_HANGERS)} (6061-T6 tube)",
                f"lam {_kg(lam.M_HANGERS)}", f"install {_kg(install.M_HANGERS)}", install.M_HANGERS,
                f"lam sizes the hanger on the longer {lam.ARM_REAL:.3f} m arm and closes at RF {lam.RF_HANGER_BEND:.2f} "
                f"(bend); install's tube is gauge-bound (MS {install.MS_HANGER:+.1f}, t floor {install.HANGER_T_MIN * 1000:.1f} mm) "
                f"so its mass is the gauge, not the load. One hanger per side exists"))
    out.append(("hanger doubler pads + adhesive", f"lam {_kg(lam.M_DBL_PADS + lam.M_TRAY_ADH)}, install {_kg(install.TRAY_STRUCT_ROWS[2][1])}",
                f"lam {_kg(lam.M_DBL_PADS + lam.M_TRAY_ADH)}", f"install {_kg(install.TRAY_STRUCT_ROWS[2][1])}",
                install.TRAY_STRUCT_ROWS[2][1],
                "the pad is a laminate laid on lam's own bulkhead: lam sizes it for pull-through and bearing and adds the bond line; "
                "install's bearing-only pad is the same part"))
    out.append(("keel-bulkhead disc doubler", f"lam {_kg(lam.M_BULK_DBL)}", f"lam {_kg(lam.M_BULK_DBL)}", "none", 0.0,
                f"the bare bulkhead fails at the tray's load (face RF {lam.BULK_LE_BARE['face']:.3f} < 1), so the whole disc is "
                f"doubled; install has no such item"))
    out.append(("floor, bolts, straps", f"install {_kg(sum(install.TRAY_STRUCT_ROWS[i][1] for i in (1, 3, 4)))}",
                f"install {_kg(sum(install.TRAY_STRUCT_ROWS[i][1] for i in (1, 3, 4)))}", "none", 0.0,
                "install's parts; lam builds no floor, bolts or straps"))
    out.append(("turret-well closure panel", f"lam {_kg(lam.M_PANEL)}, loft {_kg(loft.M_PANEL_LOFT)}, pay {_kg(pay.M_WELL_CLOSURE)}, pd {_kg(pd.M_WELL_CLOSURE)}",
                f"lam {_kg(lam.M_PANEL)}", f"loft {_kg(loft.M_PANEL_LOFT)}, pay {_kg(pay.M_WELL_CLOSURE)}",
                loft.M_PANEL_LOFT + pay.M_WELL_CLOSURE,
                f"lam lays the panel ply by ply and closes at RF {lam.PANEL['rf_min']:.3f}; loft's and pay's "
                f"are areal estimates ({loft.M_PANEL_LOFT / loft.A_PANEL_SURF:.2f} and {pay.PANEL_AREAL:.2f} kg/m^2 on "
                f"a skin loft draws at {loft.A_PANEL_SURF:.4f} m^2)"))
    out.append(("harness delta: payload coax, feeds, CAN, interlocks, links",
                f"sys {_kg(h['sys_total'])} (15 runs, {h['L_sys']:.1f} m), pay {_kg(h['pay_total'])} (cables {_kg(h['pay_cables'])} + connectors "
                f"{_kg(h['pay_conn'])}, {h['n_pay']} runs), install {_kg(h['install_bus'] + h['install_tie'])} (nose bus + tie), pd {_kg(pd.M_HARNESS_DELTA)}",
                f"sys {_kg(h['sys_total'])}, with its credit {_kg(-h['credit'])}", f"pay {_kg(h['pay_total'])}, install {_kg(h['install_bus'] + h['install_tie'])}",
                h["pay_total"] + h["install_bus"] + h["install_tie"],
                f"CLAIMED ONCE. Like for like (the {h['n_overlap']} sys runs pay also builds): sys {_kg(h['sys_overlap'])} kg against pay's "
                f"{_kg(h['pay_total'])} kg ({h['sys_overlap'] - h['pay_total']:+.3f}); sys also carries {h['n_unique']} runs pay lacks "
                f"({_kg(h['sys_unique'])} kg: Ethernet, FC link, BMS sense, shoe inhibit, belly C2, forward-module link) and credits "
                f"the {h['n_removed']} runs the swap removes ({_kg(-h['credit'])}); pay credits none. install's bus is a subset of sys's "
                f"power runs (same gauge rules, {_kg(h['sys_feeds'])} kg of feeds in sys; install itself says the delta row is `pay`/`sys`'s)"))
    out.append(("forward pack module", f"install {_kg(install.NOSE_MODULE_MASS)} (built), pd {_kg(install.NOSE_MODULE_L1)}",
                f"install {_kg(install.NOSE_MODULE_MASS)} at P={install.P_NOSE}", f"pd {_kg(install.NOSE_MODULE_L1)}",
                install.NOSE_MODULE_L1,
                f"geometry: holders, collectors, box, foam, film, potting built part by part (+{install.NOSE_MODULE_DELTA:.3f} kg over "
                f"layer 1's cell-fraction rule); scaled to the string count in `install_module` (section 4)"))
    out.append(("pod shell", f"26E composed (lam + loft's fillet), loft {_kg(loft.M_POD_LOFT_LE)} (areal)",
                f"26E composed {_kg(row_kg(COMPOSED, R_POD))}", f"loft {_kg(loft.M_POD_LOFT_LE)}", loft.M_POD_LOFT_LE,
                "the 26E adjudicated this: lam lays the shell ply by ply, loft's pod is an areal figure at the floor gauge; the 26E's "
                "composed pod is inherited and loft's fillet stays"))
    out.append(("recovery system", f"rec {_kg(rec.M_REC)} at its own {rec.M_TOTAL_REC:.2f} kg, pd {_kg(row_kg_l1(R_REC))}",
                f"rec {_kg(ADOPTED['comp']['rec']['m_rec'])} RE-CONVERGED at {MTOW_COMPOSED:.2f} kg", f"rec {_kg(rec.M_REC)} at its own mass",
                rec.M_REC,
                f"the canopy is sized by the mass it lowers: rec converged on {rec.M_TOTAL_REC:.3f} kg; the composed aircraft is "
                f"{MTOW_COMPOSED - rec.M_TOTAL_REC:+.3f} kg from that, and the three split rows move to rec's fixed point at the "
                f"composed CG ({ADOPTED['comp']['rec']['passes']} outer passes)"))
    out.append(("mast-gimbal LRUs, DOM", f"pay {_kg(2 * pay.M_GIMBAL_LRU)} + {_kg(pay.M_DOM_LRU)}, pd {_kg(pd.M_CLUSTER_FRAME)}",
                f"pay {_kg(2 * pay.M_GIMBAL_LRU + pay.M_DOM_LRU)}", "none", 0.0,
                f"pay builds the LRUs (build-up + {pay.LRU_GROWTH_ALLOW:.0%}); lam's fuse adapters ({_kg(lam.M_FUSE_PAIR)}), stab's base-stiffening plies "
                f"({_kg(stab.DM_ADOPTED) if stab is not None else _kg(0.0)}) and DOM doubler pads ({_kg(lam.M_DOM_DBL)}) are additive parts, "
                f"not in any pay or pd row"))
    out.append(("heater row", f"env {_kg(env.M_HEATER_ROW_LE)}, pd {_kg(row_kg_l1(R_HEATERS))}", f"env {_kg(env.M_HEATER_ROW_LE)}", "none", 0.0,
                f"env: pitot, window and controller kept, turret film removed, the SDR tray's film added ({_kg(env.M_TRAY_FILM)}); "
                f"install's module film is inside the forward module row, not here"))
    out.append(("servo row", f"dyn {_kg(dyn.ACTUATION_MASS)}, pd {_kg(pd26e.SERVO_MASS)}", f"dyn {_kg(dyn.ACTUATION_MASS)}", "none", 0.0,
                "unchanged: the same five servos"))
    if idn is not None:
        out.append(("identification set", "none in pd (not a layer-1 row)", f"idn {_kg(idn.M_SET_KG)} (new parts, avionics row)", "none", 0.0,
                    f"the fleet-wide beacon and the receive side: three radios, three whips, converters and {idn.M_HARNESS_KG * 1000:.0f} g of run; "
                    f"the handover's 100-150 g was not computed, this is; the shared set is adopted, a separate receive-only set would add "
                    f"{_kg(idn.SEPARATE_RX_DELTA_KG)}"))
    if msh is not None:
        out.append(("mesh node", "none in pd (not a layer-1 row)", f"msh {_kg(msh.M_SET_KG)} (new parts, avionics row)", "none", 0.0,
                    f"the Silvus MANET node the Fischer 26 family flies, its two whips and {msh.M_RUNS_KG * 1000:.0f} g of run; the compact 258 g variant is booked, "
                    f"the 1134 g variant of the 2021 datasheet would make it {_kg(msh.M_SET_OEM_KG)}"))
    out.append(("RX protection filters", f"pay {_kg(pay.M_RX_PROTECTION)}", f"pay {_kg(pay.M_RX_PROTECTION)} (new part, SDR-core row)",
                "none", 0.0,
                "pay's GNSS and C2 pre-filters and limiters are in no pay.PAYLOAD_ITEMS row and no pd row: PARENT-API FINDING 6"))
    return out


def row_kg_l1(name):
    return [r[1] for r in pd.mass_items(dP=STRINGS_COMPOSED, m_ballast=0.0) if r[0] == name][0]


ADJUDICATIONS = adjudications()
# contested items: a competing module's claim was rejected (not a layer-1 or an earlier figure of the same module)
CONTESTED = ("SDR sink + ram duct", "SDR tray plate", "tray hangers", "hanger doubler pads + adhesive", "turret-well closure panel",
             "harness delta: payload coax, feeds, CAN, interlocks, links", "pod shell")
KG_REJECTED = sum(a[4] for a in ADJUDICATIONS if a[0] in CONTESTED)
assert set(CONTESTED) <= {a[0] for a in ADJUDICATIONS}, "a contested item is not in ADJUDICATIONS"
KG_REJECTED_ALL = sum(a[4] for a in ADJUDICATIONS)              # what the kg-rejected column sums to
# rows with rejected kg that are NOT competing claims: the figure replaced is layer 1's or the same module's own earlier one
SUPERSEDED = [(i, a[0], a[3], a[4]) for i, a in enumerate(ADJUDICATIONS, 1) if a[0] not in CONTESTED and a[4] > 0.0]
KG_SUPERSEDED = sum(r[3] for r in SUPERSEDED)
assert abs(KG_REJECTED + KG_SUPERSEDED - KG_REJECTED_ALL) < 1e-9
ADJ_SUM_TXT = (f"The kg-rejected column sums to {KG_REJECTED_ALL:.3f} kg. {KG_REJECTED:.3f} kg of it is competing claims rejected "
               f"across {len(CONTESTED)} contested items; the other {KG_SUPERSEDED:.3f} kg is in "
               + "; ".join(f"row {i} ({item}: rejected {rej}, {kg:.4f} kg)" for i, item, rej, kg in SUPERSEDED)
               + f", excluded from the {KG_REJECTED:.3f} kg because the figure replaced there is layer 1's or the same "
               "module's own earlier figure, not a competing module's claim.")


def req_status(ok):
    """The one status vocabulary for R-mass-LE-n, used by the listing and by the page: None = OPEN (not
    verifiable before the build), True = MET, False = NOT MET."""
    return "OPEN" if ok is None else ("MET" if ok else "NOT MET")


# ═══════════════════════════════════════ 8. growth: not-to-exceed dead mass, five gates
# Dead mass added at a station with the recovery hardware frozen (the 26E's convention):
# the canopy keeps the area it was built with, so the sink grows as sqrt(m / m_built), and
# the bag keeps the height rec sized for the composed mass. The balance gates are closed form,
# the launcher ceiling is arithmetic, the airbag and the station time are solved.
DM_SPAN = 40.0           # kg, the search half-width; a figure at the span reads "no limit"
N_BISECT = 12
WEIGH_TOL = mass26e.WEIGH_TOL_LAM       # the first-article weighing band the 26E's lam wrote


def _interval(cases, x, L, side):
    f = pd.cg_frac(x)
    lo, hi = -DM_SPAN, DM_SPAN
    for _n, c in cases:
        M, cg = c["m"], c["cg"]
        lo = max(lo, -M)
        a, b = f - L, M * (L - cg)
        if side == "aft":                      # CG <= L:  dm a <= b
            if a > 0:
                hi = min(hi, b / a)
            elif a < 0:
                lo = max(lo, b / a)
            elif b < 0:
                return DM_SPAN, -DM_SPAN
        else:                                  # CG >= L:  dm a >= b
            if a > 0:
                lo = max(lo, b / a)
            elif a < 0:
                hi = min(hi, b / a)
            elif b > 0:
                return DM_SPAN, -DM_SPAN
    return lo, hi


def margin_kg(iv):
    """Signed kg: the headroom when zero growth is inside the interval, else minus the shortfall."""
    lo, hi = iv
    if lo > hi:
        return None
    if lo <= 0.0 <= hi:
        return hi
    return -(lo if lo > 0 else -hi)


def _bisect(ok, lo, hi, n=N_BISECT):
    if not ok(lo):
        return lo
    if ok(hi):
        return hi
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def airbag_ok(m, v, h0):
    """rec's adopted bag as built (height h0, proud ball rec.PROUD_LAND), mass m at sink v:
    rec26e.size_vent's best vent and rec's own criterion (rec26e._bag_ok) at the pack's allowable g."""
    r = rec26e.size_vent(m, v, h0, g_target=sd.PACK_G_LAND)
    return rec26e._bag_ok(r, sd.PACK_G_LAND, rec.PROUD_LAND), r


def time_gate(M, dP, cg, n_iter=8, tol_h=1e-8):
    """kg of dead mass (negative: kg to shed) that puts the TRIM chain on the station-time floor:
    the 1 kg difference slope as the first step, then secant steps until the chain sits on the floor
    (T is near-linear in m but not exactly, so the linear step alone can miss by more than 1e-4 h)."""
    T0 = mission_chain(M, dP, cg, "TRIM")["t"]
    T1 = mission_chain(M + 1.0, dP, cg, "TRIM")["t"]
    x0, f0, x1, f1 = 0.0, T0 - T_FLOOR_H, 1.0, T1 - T_FLOOR_H
    for _ in range(n_iter):
        if abs(f1 - f0) < 1e-15:
            break
        x0, f0, x1 = x1, f1, x1 - f1 * (x1 - x0) / (f1 - f0)
        f1 = mission_chain(M + x1, dP, cg, "TRIM")["t"] - T_FLOOR_H
        if abs(f1) < tol_h:
            break
    return dict(t0=T0, slope=T1 - T0, dm=x1, check=f1)


def growth(adopted):
    comp = adopted["comp"]
    cases = adopted["cases"]
    M = comp["m"]
    dP = comp["dP"]
    rr = comp["rec"]
    out = {}
    # (c) the launcher's ceiling
    out["ceiling"] = M_CEILING - M
    # (d) the airbag, canopy and bag frozen at the composed mass
    out["airbag"] = _bisect(lambda dm: airbag_ok(M + dm, rec.V_SINK * math.sqrt((M + dm) / rr["M"]), rr["h0"])[0],
                            0.0, 10.0)
    out["airbag_at_zero"] = airbag_ok(M, rec.V_SINK * math.sqrt(M / rr["M"]), rr["h0"])[1]
    # (e) the station-time floor: slope by difference, then secant steps to the root, then checked
    tg = time_gate(M, dP, comp["cg"])
    out["t0"], out["t_slope"] = tg["t0"], tg["slope"]
    out["time"] = tg["dm"]
    out["time_check"] = mission_chain(M + out["time"], dP, comp["cg"], "TRIM")["t"] - T_FLOOR_H
    # (a) and (b), per station
    L_aft, L_fwd = X_NP - SM_TARGET, X_NP - SM_GATE_HI
    out["L_aft"], out["L_fwd"] = L_aft, L_fwd
    # recovery re-sized: kg of recovery per kg of airframe, published (not applied: the hardware is frozen)
    m_less = M - rr["m_rec"]
    out["rec_slope"] = solve_rec(m_less + 1.0, comp["x"], comp["z"])["m_rec"] - solve_rec(m_less, comp["x"], comp["z"])["m_rec"]
    return out


def stations_of(comp):
    """The growth stations: every pay item at its composed row's station, the nose, the tail, the pack."""
    pay_rows = {"SDR core": R_CORE, "mast-gimbal LRU": R_MASTS, "DOM LRU": R_DOME,
                "turret-well closure panel": R_PANEL, "coax + CAN": R_HDELTA, "payload connectors": R_HDELTA}
    out = []
    for it in pay.PAYLOAD_ITEMS:
        row = [r for k, r in pay_rows.items() if it[0].startswith(k)][0]
        out.append(("pay: " + it[0], row_x(comp, row), it[1], "payload"))
    out.append(("nose (pd.X_BALLAST)", pd.X_BALLAST, None, "nose"))
    out.append(("tail (tail-boom row station)", row_x(comp, R_TAIL), None, "tail"))
    out.append(("pack (as-packed pack row)", row_x(comp, R_PACK), None, "pack"))
    return out


def growth_table(adopted):
    g = growth(adopted)
    comp = adopted["comp"]
    cases = adopted["cases"]
    rows = []
    for lbl, x, kg_pay, grp in stations_of(comp):
        a = margin_kg(_interval(cases, x, g["L_aft"], "aft"))
        f = margin_kg(_interval(cases, x, g["L_fwd"], "fwd"))
        gates = [("(a) aft gate + design margin", a), ("(b) forward limit", f), ("(c) launcher ceiling", g["ceiling"]),
                 ("(d) airbag stroke", g["airbag"]), ("(e) station-time floor", g["time"])]
        gates = [t for t in gates if t[1] is not None]
        name, kg = min(gates, key=lambda t: t[1])
        rows.append(dict(label=lbl, x=x, kg_pay=kg_pay, group=grp, gates=gates, nte=kg, gate=name))
    return g, rows


GROWTH, GROWTH_ROWS = growth_table(ADOPTED)
GATES_LOC = (("(c) launcher ceiling", GROWTH["ceiling"]), ("(d) airbag stroke", GROWTH["airbag"]),
             ("(e) station-time floor", GROWTH["time"]))
def _gate_order():
    """Every gate at every station, smallest first, one line per (gate, rounded kg)."""
    seen, out = set(), []
    for r in GROWTH_ROWS:
        for g_, kg in r["gates"]:
            key = (g_, round(kg, 3))
            if key not in seen:
                seen.add(key)
                out.append((g_, kg, r["label"] if g_[:3] in ("(a)", "(b)") else "any station"))
    return sorted(out, key=lambda t: t[1])


GATE_ORDER = _gate_order()
FIRST_GATE = min([(r["gate"], r["nte"], r["label"]) for r in GROWTH_ROWS], key=lambda t: t[1])
GROWTH_PAYLOAD = [(r["label"][5:], r["kg_pay"], r["x"], r["nte"], r["gate"]) for r in GROWTH_ROWS if r["group"] == "payload"]
GROWTH_NOSE = [r for r in GROWTH_ROWS if r["group"] == "nose"][0]
GROWTH_TAIL = [r for r in GROWTH_ROWS if r["group"] == "tail"][0]
GROWTH_PACK = [r for r in GROWTH_ROWS if r["group"] == "pack"][0]
NTE_CEILING, NTE_AIRBAG, NTE_TIME = GROWTH["ceiling"], GROWTH["airbag"], GROWTH["time"]
REC_SLOPE = GROWTH["rec_slope"]


# ───────────────────────── the D4 fill option, repriced at the composed mass
def d4_rows():
    out = []
    out.append(("layer 1, as published", pd.DP_NOSE, pd.MTOW, M_CEILING - pd.MTOW, pd.E_USABLE_WH, pd.T_ONSTATION, pd.SM_AFT, "pd.mission, pd hotel, no trim"))
    out.append(("layer 1 D4 fill (12S%dP)" % (pd.P_MAIN + pd.DP_FILL), pd.DP_FILL, pd.MTOW_FILL, M_CEILING - pd.MTOW_FILL,
                pd.E_USABLE_FILL_WH, pd.MISSION_FILL["t"], X_NP - pd.cg_envelope(pd.DP_FILL)[1], "pd.mission, pd hotel, no trim"))
    adopted_lbl = "ADOPTED (time floor)" if TIME_RULE_APPLIES else ("ADOPTED (ceiling count)" if CEIL_RULE_APPLIES else "ADOPTED (mass-matched)")
    spec = [("CG-closing strings", DP_BAL_C), (adopted_lbl, STRINGS_COMPOSED)]
    if DP_MATCH_C is not None and DP_MATCH_C != STRINGS_COMPOSED:
        spec.append(("26E mass-match (rejected)", DP_MATCH_C))
    spec += [("ceiling fill", FILL_C), ("layer 1's string count", pd.DP_NOSE),
             ("D4 fill (12S%dP)" % (pd.P_MAIN + pd.DP_FILL), pd.DP_FILL)]
    merged = []                                  # one row per string count; labels joined where they coincide
    for lbl, d in spec:
        if d not in CANDS:
            continue
        hit = [m for m in merged if m[1] == d]
        if hit:
            hit[0][0] += " = " + lbl
        else:
            merged.append([lbl, d])
    for lbl, d in merged:
        c = CANDS[d]
        out.append(("composed, " + lbl, d, c["m"], c["launch"]["margin"], c["E"], c["t_trim"], c["sm_aft"], "full chain, sys hotel, trim"))
    return out


D4 = d4_rows()
D4_FILL_OVER_KG = (CANDS[pd.DP_FILL]["m"] - M_CEILING) if pd.DP_FILL in CANDS else None
D4_FLYABLE = D4_FILL_OVER_KG is not None and D4_FILL_OVER_KG <= 0.0


# ═══════════════════════════════════════ 9. DELTA AGAINST THE 26E (the 26E's value is read live)
def _payload_kg(comp):
    return sum(row_kg(comp, r) for r in (R_CORE, R_MASTS, R_DOME, R_PANEL, R_HDELTA) if r in [x[0] for x in comp["rows"]])


def delta_rows():
    c26 = mass26e.COMPOSED
    r26 = lambda name: [r[1] for r in c26["rows"] if r[0] == name][0]
    pct = lambda f: f
    rows = [
        ("MTOW, kg (composed statement)", mass26e.MTOW_COMPOSED, MTOW_COMPOSED,
         f"EW payload in, turret + Starlink out, {STRINGS_COMPOSED} forward strings, every build-up substituted once"),
        ("MTOW, kg (layer 1's statement)", pd26e.MTOW, pd.MTOW,
         f"layer 1 fitted {pd.DP_NOSE} strings mass-matched; the composed aircraft fits {STRINGS_COMPOSED}"),
        ("forward strings fitted", 0, STRINGS_COMPOSED, "R-LE-CG closure re-run on the composed statement"),
        ("pack, Wh usable", pd26e.E_USABLE_WH, E_USABLE_COMPOSED, f"12S{pd.P_MAIN}P + {STRINGS_COMPOSED} forward strings"),
        ("payload group, kg", r26(R_GIMBAL) + r26(R_STARLINK),
         _payload_kg(COMPOSED), "cooled gimbal + Starlink out; SDR core, LRUs, panel, payload runs in"),
        ("harness incl. payload runs, kg", r26(R_HARNESS), row_kg(COMPOSED, R_HARNESS) + row_kg(COMPOSED, R_HDELTA),
         "sys's added runs (1 claim) less the runs the swap removes"),
        ("recovery system, kg", mass26e.M_REC_COMPOSED, row_kg(COMPOSED, R_REC), "rec re-converged at the composed mass and CG"),
        ("CG aft limit, % MAC", mass26e.CG_AFT_COMPOSED * 100, CG_AFT_COMPOSED * 100, "every pd.FITS fit; loft's as-packed stations"),
        ("CG forward limit, % MAC", mass26e.CG_FWD_COMPOSED * 100, CG_FWD_COMPOSED * 100, "every pd.FITS fit"),
        ("aft static margin, % MAC", mass26e.SM_AFT_COMPOSED * 100, SM_AFT_COMPOSED * 100,
         f"against sd.X_NP {X_NP * 100:.1f} % MAC; gate {SM_GATE * 100:.0f} %, design {SM_TARGET * 100:.0f} %"),
        ("launcher margin at the corner, kg", M_CEILING - mass26e.MTOW_COMPOSED, LAUNCH_COMPOSED["margin"],
         "pd.M_LAUNCH_CEILING less the composed mass"),
        ("on station, h", mass26e.T_ONSTATION_COMPOSED, T_ONSTATION_COMPOSED,
         "the 26E's full chain (level flight) vs this one booked on the racetrack: EMCON-2 hotel, EW polar, trim drag, 2.5 km density, composed mass, the turns"),
        ("growth: station-time gate, kg", mass26e.NTE_ONSTATION, NTE_TIME, f"26E: its requirement; LE: the page's {T_FLOOR_H:.2f} h floor"),
        ("growth: launcher / catapult gate, kg", mass26e.NTE_CATAPULT, NTE_CEILING, "26E: ops rail; LE: pd.M_LAUNCH_CEILING"),
        ("growth: airbag gate, kg", mass26e.NTE_AIRBAG, NTE_AIRBAG, "rec's bag as built, canopy frozen"),
    ]
    return rows


DELTA_ROWS = delta_rows()


# ═══════════════════════════════════════ 10. findings, requirements, assumptions
def _f(x, d=2):
    return f"{x:.{d}f}"


C1 = CANDS[pd.DP_NOSE]                 # the composed aircraft at layer 1's string count
MATCH_PHRASE = (f"the most strings mass-matched to the 26E are {DP_MATCH_C} ({CANDS[DP_MATCH_C]['m']:.3f} kg)"
                if DP_MATCH_C is not None else "no string count is mass-matched to the 26E")
OVER_26E_KG = MTOW_COMPOSED - MTOW_26E       # kg the adopted aircraft sits over the 26E's MTOW (negative: under)
CB = CANDS[DP_BAL_C]
CC = CANDS[DP_CEIL_C]
T_CHAIN_L1 = {k: mission_chain(pd.MTOW, pd.DP_NOSE, pd.CG_CASES[0][3], k) for k, _ in CHAINS}
PAY_CORE_DELTA = row_kg(COMPOSED, R_CORE) - pd.M_SDR_CORE

UPSTREAM_FINDINGS = [
    ("pd.DP_NOSE / pd.MTOW", f"layer 1 fits {pd.DP_NOSE} forward strings at {pd.MTOW:.3f} kg, mass-matched to the 26E ({MTOW_26E:.3f} kg). "
     f"On the composed statement {pd.DP_NOSE} strings weigh {C1['m']:.3f} kg: {C1['m'] - MTOW_26E:+.3f} kg against the 26E and "
     f"{C1['m'] - M_CEILING:+.3f} kg against pd.M_LAUNCH_CEILING ({M_CEILING:.3f}). The mass-match does not survive at "
     f"{pd.DP_NOSE}; {MATCH_PHRASE}. Adopted: {STRINGS_COMPOSED} strings ({MTOW_COMPOSED:.3f} kg), {STRINGS_BASIS}."),
    ("pd.M_HARNESS_DELTA", f"{pd.M_HARNESS_DELTA:.3f} kg ASSUMED (6 coax runs); sys builds {sysm.HARNESS_ADDED_KG:.3f} kg of runs and credits "
     f"{sysm.HARNESS_REMOVED_KG:.3f} kg the swap removes: the row is {sysm.HARNESS_ADDED_KG - pd.M_HARNESS_DELTA:+.3f} kg, the harness "
     f"net {DELTA_BY_MODULE['sys']:+.3f} kg against layer 1's two rows. The one largest mass finding of the derivative."),
    ("pd.M_SDR_CORE", f"{pd.M_SDR_CORE:.3f} kg ASSUMED; adopted {row_kg(COMPOSED, R_CORE):.3f} kg: pay's converters, enclosure and C2 "
     f"chain ({pay.M_SDR_CORE:.3f} kg as pay states it) less pay's class heatsink and plate (install's sized sink and floor stand)."),
    ("pd.M_WELL_CLOSURE", f"{pd.M_WELL_CLOSURE:.3f} kg ASSUMED; lam's ply-by-ply panel is {lam.M_PANEL:.4f} kg (closes, RF {lam.PANEL['rf_min']:.2f})."),
    ("sd.M_FWD_TRAY", f"layer 2 loads the tray with {sd.M_FWD_TRAY:.3f} kg (4 strings + 0.85 kg core). At {STRINGS_COMPOSED} strings the tray hangs "
     f"{row_kg(COMPOSED, R_FWD) + row_kg(COMPOSED, R_CORE):.3f} kg: R-SD-LE-5's case is conservative by {sd.M_FWD_TRAY - row_kg(COMPOSED, R_FWD) - row_kg(COMPOSED, R_CORE):.2f} kg, "
     f"and lam/install sized on it."),
    ("sd.CD_TRIM_CRUISE", f"{sd.CD_TRIM_CRUISE:.5f} at layer 1's state; recomputed with sd.trim_drag at the composed mass and CG: "
     f"{CD_TRIM_COMPOSED:.5f} ({CD_TRIM_COMPOSED - sd.CD_TRIM_CRUISE:+.5f})."),
    ("pd.T_ONSTATION", f"{pd.T_ONSTATION:.3f} h (layer 1's chain, {pd.DP_NOSE} strings, level) becomes {T_ONSTATION_LEVEL:.3f} h with trim at "
     f"{STRINGS_COMPOSED} strings ({T_ONSTATION_COMPOSED_NOTRIM:.3f} h without) and {T_ONSTATION_COMPOSED:.3f} h booked on the racetrack: fewer strings "
     f"({E_USABLE_COMPOSED:.0f} Wh against {pd.E_USABLE_WH:.0f}), sys's hotel {sysm.HOTEL_SYS_W:.1f} W against {pd.HOTEL_W:.1f} W, the trim, the turns."),
    ("pd.DP_FILL (D4, 12S%dP)" % (pd.P_MAIN + pd.DP_FILL), f"{CANDS[pd.DP_FILL]['m']:.3f} kg composed: {D4_FILL_OVER_KG:+.3f} kg against the launcher's ceiling. "
     f"The D4 fill is not flyable at the hot-and-high corner; the ceiling-limited fill is {FILL_C} strings."),
]

PARENT_API_FINDINGS = [
    ("mass26e._parts_for_row", "private, and bound to the 26E's pd (its row names, pd26e.* constants). It is reused for the wing, pod, tail, "
     "motor, pack, mounting and harness-loom rows because layer 1 keeps those rows by name; every other row is decomposed here."),
    ("rec._outer_loop", "module-private and binds M_AIRFRAME_LESS_REC at import, so the composed mass cannot be fed to it. `solve_rec` "
     "replicates the loop on rec's public functions with the airframe mass as an argument; at rec's own inputs it returns rec.M_REC."),
    ("install.NOSE_MODULE_MASS", f"built at a module-level P_NOSE = {install.P_NOSE}: no string-count parameter. `install_module` scales per-string "
     "rows with the strings and the skin rows with the box (W = strings x pitch); at P_NOSE it equals install's figure exactly."),
    ("loft.evaluate", "returns no layout for dP = 0 or when the well cannot hold the tray (lay is None); dP = 0 uses loft.layout_l1(). "
     "Its minimum-shift search is repeated here per string count (cached)."),
    ("rec26e.size_vent", "its default g_target is the 26E's GIMBAL_G_LAND, bound at definition; the airbag gate passes sd.PACK_G_LAND."),
    ("pay.PAYLOAD_ITEMS", f"pay.M_RX_PROTECTION ({pay.M_RX_PROTECTION:.3f} kg) is in no PAYLOAD_ITEMS row and no pd row; composed here as a new part."),
    ("pd.fleet_rotation", "reads layer 1's MISSION globals (climb time), so it cannot be called at another mass; `fleet` repeats its "
     "construction on the composed mission and reproduces pd.FLEET at layer 1's inputs."),
    ("sd.CD_TRIM_CRUISE", "a constant at layer 1's state; sd.trim_drag is parameterised and is called at the composed state."),
    ("prop.shaft_power_available_le", "ignores the mass it is passed (documented by prop): the composed climb uses the same WOT table."),
]

FINDINGS = [
    f"CLOSED. Every layer-1 row is claimed once ({N_CLAIMS} parts, {N_CLAIMS_REPLACING} substituted); the zero-substitution sweep "
    f"reproduces pd.cg_cases and pd.cg_envelope exactly (error {max(SWEEP_ERR_M, SWEEP_ERR_CG, SWEEP_ERR_ENV):.1e}).",
    f"THE AIRCRAFT CHANGES. Composed MTOW {MTOW_COMPOSED:.3f} kg with {STRINGS_COMPOSED} forward strings (12S{pd.P_MAIN + STRINGS_COMPOSED}P, "
    f"{E_USABLE_COMPOSED:.0f} Wh): {MTOW_COMPOSED - MTOW:+.3f} kg against layer 1, of which {D_STRINGS_KG:+.3f} kg is "
    f"{abs(pd.DP_NOSE - STRINGS_COMPOSED)} {'fewer' if STRINGS_COMPOSED < pd.DP_NOSE else 'more'} string{'s' if abs(pd.DP_NOSE - STRINGS_COMPOSED) != 1 else ''} and "
    f"{MTOW_COMPOSED - L1_AT_ADOPTED:+.3f} kg is the build-ups.",
    f"The build-ups: sys {DELTA_BY_MODULE['sys']:+.3f}, pay {DELTA_BY_MODULE['pay']:+.3f}, install {DELTA_BY_MODULE['install']:+.3f}, lam "
    f"{DELTA_BY_MODULE['lam']:+.3f}, rec {DELTA_BY_MODULE['rec']:+.3f}, env {DELTA_BY_MODULE['env']:+.3f}, dyn {DELTA_BY_MODULE['dyn']:+.4f} kg; "
    f"the 26E's own revisions {DELTA_26E_COMMON:+.3f} kg.",
    f"At layer 1's {pd.DP_NOSE} strings the composed aircraft weighs {C1['m']:.3f} kg: {C1['m'] - M_CEILING:+.3f} kg over the launcher's "
    f"ceiling ({M_CEILING:.3f}) and {C1['m'] - MTOW_26E:+.3f} kg over the 26E. The closure steps down to "
    f"{STRINGS_COMPOSED} strings by STRINGS_RULE '{STRINGS_RULE if STATION_PRIORITY else 'mass-match (fallback)'}': {STRINGS_BASIS}; "
    f"{MTOW_COMPOSED:.3f} kg, {OVER_26E_KG:+.3f} kg against the 26E's {MTOW_26E:.3f} kg"
    + (" (R-mass-LE-4 NOT MET, owner-accepted deviation)." if OVER_26E_KG > 1e-12 else " (mass-matched)."),
    f"CG: {DP_BAL_C} string closes the {SM_TARGET:.0%} design margin (aft SM {CB['sm_aft']:.3f}); {STRINGS_COMPOSED} give {SM_AFT_COMPOSED:.3f} aft and "
    f"{SM_FWD_COMPOSED:.3f} forward (gate {SM_GATE_HI:.2f}). Loft's {ADOPTED['shift'] * 1000:.0f} mm keel shift is {'not needed' if ADOPTED['shift'] == 0 else 'needed'} at {STRINGS_COMPOSED}.",
    f"STATION TIME: {T_ONSTATION_COMPOSED:.4f} h with trim, booked on the racetrack ({T_ONSTATION_LEVEL:.4f} h in level flight, {DT_PATTERN_MIN:.1f} min "
    f"for the turns; {T_ONSTATION_ORBIT:.3f} h if the whole station were the {ORBIT_BANK_DEG:.0f} deg orbit, {DT_ORBIT_MIN:.1f} min; "
    f"{T_ONSTATION_COMPOSED_NOTRIM:.3f} h level without trim; layer 1 chain {T_ONSTATION_COMPOSED_L1CHAIN:.3f} h) "
    f"against the page's {T_FLOOR_H:.2f} h: {'short by ' + format(T_SHORT_H * 3600, '.0f') + ' s' if T_SHORT_H > 0 else 'over by ' + format(-T_SHORT_H * 3600, '.0f') + ' s'}. "
    f"F.7LE should carry {T_ONSTATION_COMPOSED:.2f} h (trimmed, racetrack, {STRINGS_COMPOSED} strings, ISA, clear air, {sysm.HOTEL_SYS_W:.0f} W hotel); fleet {FLEET_COMPOSED['n']} airframes.",
    f"The next string buys {CANDS[STRINGS_COMPOSED + 1]['t_trim'] - T_ONSTATION_LEVEL:+.3f} h (level chain against level chain) and costs {CANDS[STRINGS_COMPOSED + 1]['m'] - MTOW_COMPOSED:+.3f} kg "
    f"({CANDS[STRINGS_COMPOSED + 1]['launch']['margin']:+.3f} kg to the ceiling): "
    + (f"the adopted {STRINGS_COMPOSED} strings are already the ceiling-limited count ({CC['launch']['margin']:.3f} kg under the ceiling). "
       if FILL_C == STRINGS_COMPOSED else
       f"{FILL_C} strings weigh {CC['m']:.3f} kg ({CC['launch']['margin']:.3f} kg under the ceiling), {CC['t_trim']:.3f} h. ")
    + f"{pd.DP_FILL} strings (D4) are {D4_FILL_OVER_KG:+.3f} kg over the ceiling.",
    f"GROWTH: the first gate to run out is {FIRST_GATE[0]}: {FIRST_GATE[1]:+.4f} kg at "
    + ("every station" if FIRST_GATE[0][:3] in ("(c)", "(d)", "(e)") else FIRST_GATE[2])
    + (" (the aircraft sits on the page's floor). " if FIRST_GATE[0].startswith("(e)") and FIRST_GATE[1] <= 0.0 else ". ")
    + f"Next, in order: " + "; ".join(f"{g} {kg:+.2f} kg ({where})" for g, kg, where in GATE_ORDER[1:4]) + f". The airbag holds "
    f"{NTE_AIRBAG:+.1f} kg. One kg of growth costs {1 + REC_SLOPE:.3f} kg if the recovery is re-sized (slope {REC_SLOPE:.3f}).",
    f"HARNESS (adjudicated pay vs sys): sys's {HCMP['n_overlap']} like-for-like runs weigh {HCMP['sys_overlap']:.3f} kg against pay's "
    f"{HCMP['pay_total']:.3f}; sys adds {HCMP['n_unique']} runs pay lacks ({HCMP['sys_unique']:.3f} kg) and credits {HCMP['credit']:.3f} kg. One claim, "
    f"sys's: {KG_REJECTED:.3f} kg of competing claims rejected across {len(CONTESTED)} contested items.",
    f"BASIS: of the composed {MTOW_COMPOSED:.2f} kg, {BASIS_MIX['CALCULATED']:.2f} kg is CALCULATED, {BASIS_MIX['ESTIMATED']:.2f} kg ESTIMATED "
    f"(layer 1: {BASIS_MIX_L1['CALCULATED']:.2f} / {BASIS_MIX_L1['ESTIMATED']:.2f}); the first-article weighing band is +/-{WEIGH_TOL:.0%} "
    f"= +/-{WEIGH_TOL * MTOW_COMPOSED:.2f} kg.",
]

TIME_FLOOR_MET = T_ONSTATION_COMPOSED >= T_FLOOR_H - T_TOL_H
# R-mass-LE-4's rationale when the owner ruling trades the mass match for the station-time floor (read live)
R4_RATIONALE = (f"; owner-accepted deviation: {OVER_26E_KG:+.3f} kg over the 26E mass match, in exchange for station time floor "
                f"{'met' if TIME_FLOOR_MET else 'NOT met'} ({T_ONSTATION_COMPOSED:.4f} h against {T_FLOOR_H:.2f} h; owner ruling 2026-10-06, "
                f"STRINGS_RULE '{STRINGS_RULE}'); the 26E's qualified load cases must be re-qualified at {MTOW_COMPOSED:.3f} kg"
                if (STATION_PRIORITY and OVER_26E_KG > 1e-12) else "")

REQUIREMENTS = [
    ("R-mass-LE-1", "Composed MTOW at or under the launcher's ceiling at the hot-and-high corner",
     f"MTOW <= {M_CEILING:.3f} kg", f"{MTOW_COMPOSED:.3f} kg, margin {LAUNCH_COMPOSED['margin']:+.3f} kg", LAUNCH_COMPOSED["margin"] >= 0),
    ("R-mass-LE-2", "Aft static margin on every pd.FITS fit at gate + design margin",
     f"SM >= {SM_TARGET:.3f} MAC", f"{SM_AFT_COMPOSED:.4f}", SM_AFT_COMPOSED >= SM_TARGET - 1e-12),
    ("R-mass-LE-3", "Forward limit on every fit", f"SM <= {SM_GATE_HI:.2f} MAC", f"{SM_FWD_COMPOSED:.4f}", SM_FWD_COMPOSED <= SM_GATE_HI + 1e-12),
    ("R-mass-LE-4", "Mass-match to the 26E: every load case the 26E qualified bounds this aircraft",
     f"MTOW <= {MTOW_26E:.3f} kg", f"{MTOW_COMPOSED:.3f} kg, margin {MTOW_26E - MTOW_COMPOSED:+.3f} kg" + R4_RATIONALE,
     MTOW_COMPOSED <= MTOW_26E + 1e-12),
    ("R-mass-LE-5", "Station time on the full chain with trim, booked on the racetrack hold pattern, holds the F.7LE figure to its resolution",
     f"t >= {T_FLOOR_H:.2f} - {T_TOL_H:.3f} h", f"{T_ONSTATION_COMPOSED:.4f} h, {(T_ONSTATION_COMPOSED - T_FLOOR_H) * 3600:+.0f} s", T_ONSTATION_COMPOSED >= T_FLOOR_H - T_TOL_H),
    ("R-mass-LE-6", "First-article weighing: the built aircraft weighed in the EW fit, as launched",
     f"within +/-{WEIGH_TOL:.0%} of {MTOW_COMPOSED:.2f} kg, i.e. {MTOW_COMPOSED * (1 - WEIGH_TOL):.2f}-{MTOW_COMPOSED * (1 + WEIGH_TOL):.2f} kg",
     "OPEN until built", None),
    ("R-mass-LE-7", "The harness delta weighed as built (one claim, sys's)", f"{sysm.HARNESS_ADDED_KG:.3f} kg +/-{WEIGH_TOL:.0%} "
     f"= +/-{WEIGH_TOL * sysm.HARNESS_ADDED_KG:.3f} kg", "OPEN until built", None),
    ("R-mass-LE-8", "Every layer-1 row partitioned and substituted exactly once", "0 unclaimed or doubled", f"{len(unclaimed_or_double())}",
     len(unclaimed_or_double()) == 0),
    ("R-mass-LE-9", "A growth reserve: the station-time gate holds at the adopted strings with dead mass added",
     "gate >= 0 kg (otherwise the next string is the reserve)", f"station-time gate {NTE_TIME:+.4f} kg; ceiling {NTE_CEILING:+.2f} kg",
     NTE_TIME >= 0.0),
    ("R-mass-LE-10", "Recovery re-converged at the composed mass: the three rows carry rec's fixed point",
     f"|M_rec solve - composed MTOW| < {1e-6:.0e} kg", f"{abs(COMPOSED['rec']['M'] - MTOW_COMPOSED):.1e} kg",
     abs(COMPOSED['rec']['M'] - MTOW_COMPOSED) < 1e-6),
]

# ───────────────────────── the trade the rule settles: the owner's ruling, and the option it rejected
# Under STRINGS_RULE the station-time count is adopted (when it passes the ceiling, CG and well gates) and the
# mass-matched count is priced as the rejected alternative. If the rule falls back to the mass match, the
# station-time count is priced instead as an open user decision.
REQ_FAILED = tuple(r[0] for r in REQUIREMENTS if r[4] is False)
if STATION_PRIORITY and DP_MATCH_C is not None and DP_MATCH_C != STRINGS_COMPOSED:
    ALT_DP = DP_MATCH_C
    ALT_ROLE = "rejected"
elif not STATION_PRIORITY and DP_TIME_C is not None and DP_TIME_C != STRINGS_COMPOSED:
    ALT_DP = DP_TIME_C
    ALT_ROLE = "open"
else:
    ALT_DP = None
    ALT_ROLE = None
if ALT_DP is not None:
    ALT = CANDS[ALT_DP]
    ALT_TIME_GATE = time_gate(ALT["m"], ALT_DP, ALT["comp"]["cg"])["dm"]     # kg of dead mass to the floor, as growth() does
    ALT_CEIL_MARGIN = ALT["launch"]["margin"]
    ALT_OVER_26E = ALT["m"] - MTOW_26E
    ALT_DT_S = (ALT["t_trim"] - T_FLOOR_H) * 3600                          # s against the floor (negative: short)
    ALT_TIME_MET = ALT["t_trim"] >= T_FLOOR_H - T_TOL_H
CEIL_NOTE = ""
if CEIL_RULE_APPLIES:
    _tc = CANDS[DP_TIME_C] if DP_TIME_C in CANDS else None
    CEIL_NOTE = (f"The station-time count ({DP_TIME_C} strings"
                 + (f", {_tc['m']:.3f} kg, station time {_tc['t_trim']:.3f} h" if _tc else "")
                 + f") is not adopted: it breaks the launcher ceiling by {(_tc['m'] - M_CEILING) if _tc else float('nan'):+.3f} kg. "
                 f"The package adopts the most strings the launcher accepts, the closest approach to the owner's priority; the owner confirms, "
                 f"or rules a different trade (a higher ceiling, less mass elsewhere, a lower floor). ")
if ALT_ROLE == "rejected":
    USER_DECISION = (
        f"OWNER RULING 2026-10-06 (STRINGS_RULE '{STRINGS_RULE}'). {CEIL_NOTE}Adopted: {STRINGS_COMPOSED} strings (12S{pd.P_MAIN + STRINGS_COMPOSED}P, "
        f"{E_USABLE_COMPOSED:.0f} Wh), {MTOW_COMPOSED:.3f} kg: launcher ceiling {LAUNCH_COMPOSED['margin']:+.3f} kg, station time "
        f"{T_ONSTATION_COMPOSED:.3f} h ({(T_ONSTATION_COMPOSED - T_FLOOR_H) * 3600:+.0f} s against the {T_FLOOR_H:.2f} h floor; "
        f"R-mass-LE-5 {req_status(TIME_FLOOR_MET)}), station-time gate {NTE_TIME:+.3f} kg (R-mass-LE-9 {req_status(NTE_TIME >= 0.0)}), "
        f"aft SM {SM_AFT_COMPOSED:.4f}; R-mass-LE-4 is NOT MET by owner-accepted deviation: {OVER_26E_KG:+.3f} kg over the 26E's "
        f"{MTOW_26E:.3f} kg, so the 26E's qualified load cases must be re-qualified at {MTOW_COMPOSED:.3f} kg. "
        f"REJECTED: the mass-matched {ALT_DP} strings (12S{pd.P_MAIN + ALT_DP}P, {ALT['E']:.0f} Wh), {ALT['m']:.3f} kg "
        f"({ALT_OVER_26E:+.3f} kg against the 26E, ceiling {ALT_CEIL_MARGIN:+.3f} kg): station time {ALT['t_trim']:.3f} h (level chain), "
        f"{abs(ALT_DT_S):.0f} s {'short of' if ALT_DT_S < 0 else 'over'} the floor (R-mass-LE-5 would be {req_status(ALT_TIME_MET)}), "
        f"station-time gate {ALT_TIME_GATE:+.3f} kg, aft SM {ALT['sm_aft']:.4f}.")
elif ALT_ROLE == "open":
    USER_DECISION = (
        f"USER DECISION (STRINGS_RULE '{STRINGS_RULE}' fell back to the mass match: the station-time count fails the ceiling, CG or "
        f"well gate). Adopted {STRINGS_COMPOSED} strings; R-mass-LE-5 is {req_status(TIME_FLOOR_MET)} "
        f"({T_ONSTATION_COMPOSED:.4f} h, {(T_ONSTATION_COMPOSED - T_FLOOR_H) * 3600:+.0f} s against the {T_FLOOR_H:.2f} h floor) and "
        f"R-mass-LE-9 is {req_status(NTE_TIME >= 0.0)} (station-time gate {NTE_TIME:+.4f} kg). {ALT_DP} strings weigh {ALT['m']:.3f} kg: "
        f"ceiling {ALT_CEIL_MARGIN:+.3f} kg, station time {ALT['t_trim']:.3f} h (level chain) ({ALT_DT_S:+.0f} s), aft SM {ALT['sm_aft']:.4f}, "
        f"{ALT_OVER_26E:+.3f} kg against the 26E.")
else:
    ALT = ALT_TIME_GATE = ALT_CEIL_MARGIN = ALT_OVER_26E = ALT_DT_S = ALT_TIME_MET = None
    USER_DECISION = None

ASSUMPTIONS = [
    ("The forward module for a string count other than install's P_NOSE scales per-string rows with the strings (cells, holders, "
     "collectors, potting) and the enclosure, foam and film with the box skin at W = strings x pitch; the slave BMS, fuse and connector are one each.",
     "install builds one module; the scaling is exact at P_NOSE and a first-order rule elsewhere (PARENT-API FINDING 3)."),
    ("The tray structure scales with the mass it hangs (module + SDR core); hangers and pads sit at lam.X_TRAY_STRUCT, floor, bolts and straps at "
     "install.X_TRAY_STRUCT, both moved aft with loft's keel shift.", "lam and install each sized it once at P_NOSE."),
    ("pay's tray plate is rejected for install's floor: the SDR box rides on the one floor. If it needs its own spreader plate, add pay's "
     f"{pay.M_TRAY_PLATE - pay.FASTENERS_BOX_KG:.3f} kg.", "thermal and load paths are unmodelled beyond install's case."),
    ("The overlap between pay's cable build-up and sys's runs is decided by run name (tray to pylon, tray to dorsal antenna, pack to tray).",
     "the two modules name their runs differently; the classification is a string prefix, listed in section 3."),
    ("The recovery's bridle geometry uses the composed CG; one parachute is sized on the full set and carried by every fit.",
     "as the 26E composed it."),
    ("Growth conventions are the 26E's: dead mass at a station, recovery hardware frozen (canopy area, bag height), the station-time gate linear in "
     "mass over a few kg (checked by one re-run), the trim drag held at the composed CG.", "published slopes are in the growth section."),
    (f"The station-time floor is the F.7LE page's {T_FLOOR_H:.2f} h (pd.T_ONSTATION_F7LE); a time within {T_TOL_H:.3f} h of it equals it at the page's two decimals.",
     "the 26E requirement is pd26e.T_ONSTATION_REQ, far below both."),
    ("prop's eta values (cruise, climb) are those prop computed at layer 1's mass and are reused at the composed mass; the BEMT cruise point is recomputed.",
     "prop.ETA_PROP_*_LE are module constants."),
    (f"Adoption rule (STRINGS_RULE = '{STRINGS_RULE}'): ADOPTED = fewest strings holding the {T_FLOOR_H:.2f} h station floor, if loft's well "
     "holds them, the mass is at or under the launcher ceiling and every fit holds the CG gate; otherwise pd's order: most strings at or "
     "under the 26E's MTOW, then BAL (fewest strings holding the design margin) if under the ceiling; the ceiling-limited count is the D4 fill.",
     "owner ruling 2026-10-06 (USER_RULING) ahead of pd.DP_NOSE / pd.DP_FILL logic, re-run; not derived."),
    ("loft's layout is its minimum keel-and-pack shift that holds the strings and the tray; dP = 0 uses layout_l1.", "loft.evaluate, cached."),
    ("Nothing here computes antenna gain, pattern, EIRP, J/S, jamming, DF, pointing, tracking or employment (D7); the payload is a mass, a station and a power.",
     "see 26ELE-NOT-IN-SCOPE.md."),
]


# ═══════════════════════════════════════════════════════════════ reports
def _hr(ch="="):
    print(ch * W)


def say(text, indent=2):
    """Prose wrapped to W columns with a fixed left indent; tables are laid out by hand."""
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def _short(owners):
    return owners.replace("26E:", "e:").replace("layer 1 stands", "layer 1")


def census_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3, WAVE 2: THE COMPOSED WEIGHT STATEMENT, CG, MISSION AND GROWTH")
    _hr()
    print()
    print("0. THE MODULES COMPOSED (guarded imports)")
    print(f"  found   : {', '.join(FOUND) if FOUND else 'none'}")
    print(f"  missing : {', '.join(MISSING) if MISSING else 'none'}")
    for t, why in NOT_COMPOSED:
        print(f"  {t:<8}: not composed — {why}"[:W])
    say(f"Layer 1: {pd.MTOW:.3f} kg, {pd.DP_NOSE} forward strings, ceiling {M_CEILING:.3f} kg, 26E {MTOW_26E:.3f} kg. "
        f"This file decomposes layer 1's {len(pd.mass_items())} rows into parts, lets each module's build-up replace "
        f"the part it replaces exactly once, and re-runs the closure on the result.")


def statement_report():
    print()
    _hr()
    print(f"1. THE COMPOSED STATEMENT — {STRINGS_COMPOSED} forward strings, full EW set, vs layer 1's rows")
    _hr()
    print(f"  {'row':<31}{'L1, kg':>7} {'basis':<6}{'comp, kg':>8}{'d, kg':>8} {'x, m':>6}  owners")
    for (name, l1, basis, m, d, owners), r in zip(ROW_TABLE, COMPOSED["rows"]):
        b = BASIS_CLASS.get(basis, "ESTIMATED")[:5]
        print(f"  {name[:30]:<31}{l1:7.3f} {b:<6}{m:8.3f}{d:+8.3f} {r[2]:6.3f}  {_short(owners)[:24]}")
    print(f"  {'TOTAL, kg':<31}{L1_AT_ADOPTED:7.3f} {'':<6}{MTOW_COMPOSED:8.3f}{MTOW_COMPOSED - L1_AT_ADOPTED:+8.3f} "
          f"{COMPOSED['x']:6.3f}  CG {COMPOSED['cg']:.1%} MAC")
    say(f"layer 1 as published ({pd.DP_NOSE} strings): {MTOW:.3f} kg; the strings alone move it {D_STRINGS_KG:+.3f} kg to {L1_AT_ADOPTED:.3f} kg; "
        f"the build-ups {MTOW_COMPOSED - L1_AT_ADOPTED:+.3f} kg.")
    print()
    say("delta by claimant, kg (sum of new - layer 1 over the parts it owns; e: = the 26E's own part):")
    for o, v in DELTA_BY_MODULE.items():
        print(f"    {o:<12}{v:+9.4f} kg")
    print(f"    {'sum':<12}{sum(DELTA_BY_MODULE.values()):+9.4f} kg  = composed - layer 1 at {STRINGS_COMPOSED} strings")
    print()
    print("  basis mix, kg (composed / layer 1's labels on the same parts):")
    for b in BASES:
        print(f"    {b:<12}{BASIS_MIX[b]:8.3f}{BASIS_MIX_L1[b]:10.3f}")
    print()
    print("  the parts (every part of every row, one owner each):")
    print(f"    {'row':<20}{'part':<42}{'owner':<10}{'L1':>7}{'kg':>8}")
    for c in CLAIM_REGISTRY:
        print(f"    {c['row'][:19]:<20}{c['part'][:41]:<42}{_short(c['owner'])[:9]:<10}{c['l1']:7.3f}{c['kg']:8.3f}")


def adjudication_report():
    print()
    _hr()
    print("2. THE ADJUDICATIONS — item, claimants, adopted, rejected, kg rejected")
    _hr()
    for i, (item, claim, adopted, rejected, kg, why) in enumerate(ADJUDICATIONS, 1):
        say(f"{i}. {item.upper()}", indent=2)
        say(f"claimants: {claim}", indent=6)
        say(f"adopted  : {adopted}", indent=6)
        say(f"rejected : {rejected} — {kg:.4f} kg", indent=6)
        say(why, indent=6)
    print()
    say(ADJ_SUM_TXT)
    say(f"Competing claims rejected: {KG_REJECTED:.4f} kg across {len(CONTESTED)} contested items; every part of every layer-1 row has "
        f"one owner ({N_CLAIMS} parts, {N_CLAIMS_REPLACING} substituted, {len(unclaimed_or_double())} unclaimed or doubled).")
    print()
    print("  The harness, like for like (kg; sys's runs that pay also builds, by name prefix):")
    h = HCMP
    print(f"    {'':<28}{'pay':>9}{'sys':>9}")
    print(f"    {'coax':<28}{h['pay_coax']:9.4f}{h['sys_coax']:9.4f}")
    print(f"    {'power':<28}{h['pay_pwr']:9.4f}{h['sys_pwr']:9.4f}")
    print(f"    {'signal / CAN':<28}{h['pay_sig']:9.4f}{h['sys_sig']:9.4f}")
    print(f"    {'connectors (pay only; sys inside runs)':<28}{h['pay_conn']:9.4f}{'-':>9}")
    print(f"    {'like-for-like total':<28}{h['pay_total']:9.4f}{h['sys_overlap']:9.4f}")
    print(f"    {'runs only sys carries':<28}{'-':>9}{h['sys_unique']:9.4f}")
    print(f"    {'credit, runs removed':<28}{'-':>9}{-h['credit']:9.4f}")
    print(f"    {'net on the aircraft':<28}{h['pay_total']:9.4f}{h['sys_total'] - h['credit']:9.4f}")


def closure_report():
    print()
    _hr()
    print("3. THE R-LE-CG CLOSURE RE-RUN ON THE COMPOSED STATEMENT — strings, mass, margin, energy, time")
    _hr()
    print(f"  {'P':>2} {'shift':>6} {'MTOW':>7} {'ceil':>7} {'SM aft':>7} {'SM fwd':>7} {'E Wh':>6} {'t L1':>6} {'t full':>7} {'t trim':>7}  note")
    for d, c in CANDS.items():
        note = []
        if d == DP_BAL_C:
            note.append("CG")
        if d == DP_MATCH_C:
            note.append("26E mass")
        if d == DP_CEIL_C:
            note.append("ceiling")
        if d == STRINGS_COMPOSED:
            note.append("ADOPTED")
        if d == pd.DP_NOSE:
            note.append("pd")
        if d == pd.DP_FILL:
            note.append("pd D4")
        print(f"  {d:2d} {c['shift'] * 1000:5.0f}m {c['m']:7.3f} {c['launch']['margin']:+7.3f} {c['sm_aft']:7.4f} {c['sm_fwd']:7.4f} "
              f"{c['E']:6.0f} {c['t_l1']:6.3f} {c['t_full']:7.3f} {c['t_trim']:7.3f}  {' '.join(note)}")
    if DP_NO_FIT:
        say(f"loft: the well holds no {DP_NO_FIT[0]}-string module with the tray (loft.evaluate fits False): not a candidate.")
    print()
    say(f"CANDIDATES (pd's, on the composed statement): BAL = fewest strings with every fit's aft SM >= {SM_TARGET:.2f} -> {DP_BAL_C} "
        f"({DP_CLOSE_GATE_C} to the bare {SM_GATE:.2f} gate). MATCH = most strings with MTOW <= the 26E's {MTOW_26E:.3f} kg -> {DP_MATCH_C}"
        f"{'' if MASS_MATCH_HOLDS else ' (none: the mass-match breaks)'}. The ceiling ({M_CEILING:.3f} kg) allows {DP_CEIL_C}; "
        f"the station floor ({T_FLOOR_H:.2f} h) needs {DP_TIME_C}. STRINGS_RULE '{STRINGS_RULE}': ADOPTED = TIME if it fits the well, "
        f"is at or under the ceiling and holds the CG gate, else MATCH, else BAL, else the ceiling count -> {STRINGS_COMPOSED} "
        f"({STRINGS_BASIS}). {USER_RULING} Layer 1's {pd.DP_NOSE} is {C1['m']:.3f} kg, "
        f"{C1['launch']['margin']:+.3f} kg to the ceiling; its D4 {pd.DP_FILL} is {CANDS[pd.DP_FILL]['launch']['margin']:+.3f} kg.")
    if USER_DECISION:
        print()
        say(USER_DECISION)
    print()
    print(f"  CONVERGENCE LOOP at {STRINGS_COMPOSED} strings: composed mass -> recovery -> composed mass")
    print(f"  {'pass':>4} {'less rec, kg':>18} {'m_rec, kg':>9} {'MTOW, kg':>14} {'CG x, m':>8}")
    for it, m_less, m_rec, m, x, z in ADOPTED["loop"]:
        print(f"  {it:4d} {m_less:18.6f} {m_rec:9.6f} {m:14.6f} {x:8.5f}")
    rr = COMPOSED["rec"]
    say(f"rec's own outer loop ({rr['passes']} passes: bag at the suspended mass, parachute fixed point on it, reefing schedule "
        f"{rr['sched']['n_stages']} stages) converged on {rr['M']:.4f} kg suspended, canopy {rr['S_o']:.2f} m^2, bag {rr['h0'] * 1000:.0f} mm; "
        f"rec's own figure was {rec.M_REC:.3f} kg at {rec.M_TOTAL_REC:.3f} kg. Strings: the rule above, applied to the converged "
        f"statements; no string count changes the recovery's convergence.")


def cg_report():
    print()
    _hr()
    print(f"4. CG ENVELOPE — every pd.FITS fit at {STRINGS_COMPOSED} strings, against sd.X_NP = {X_NP:.4f} MAC")
    _hr()
    print(f"  {'fit':<46}{'MTOW':>7}{'CG %MAC':>9}{'SM':>8}{'L1 CG':>8}")
    l1 = pd.cg_cases(STRINGS_COMPOSED)
    for (nm, c), r in zip(CASES, l1):
        print(f"  {nm[:45]:<46}{c['m']:7.3f}{c['cg'] * 100:9.2f}{(X_NP - c['cg']) * 100:8.2f}{r[3] * 100:8.2f}")
    say(f"Aft limit {CG_AFT_COMPOSED:.2%} MAC -> SM {SM_AFT_COMPOSED:.2%} (gate {SM_GATE:.0%}, design {SM_TARGET:.0%}): "
        f"{'MET' if SM_AFT_COMPOSED >= SM_TARGET else 'NOT MET'}; forward limit {CG_FWD_COMPOSED:.2%} -> SM {SM_FWD_COMPOSED:.2%} "
        f"(gate {SM_GATE_HI:.0%}): {'MET' if SM_FWD_COMPOSED <= SM_GATE_HI else 'NOT MET'}. The pack sits at "
        f"{row_x(COMPOSED, R_PACK):.3f} m, the forward module at {row_x(COMPOSED, R_FWD):.3f} m, the SDR core at {row_x(COMPOSED, R_CORE):.3f} m "
        f"(loft's as-packed stations, keel shift {COMPOSED['shift'] * 1000:.0f} mm).")


def mission_report():
    print()
    _hr()
    print("5. THE MISSION AT THE COMPOSED MASS — station time, with and without trim")
    _hr()
    print(f"  {'chain':<8}{'L1 a/c, h':>11}{'comp, h':>10}{'P, kW':>8}{'hotel, W':>9}{'dCD trim':>10}")
    for k, why in CHAINS:
        a, b = T_CHAIN_L1[k], MISSION_ADOPTED[k]
        print(f"  {k:<8}{a['t']:11.4f}{b['t']:10.4f}{b['P'] / 1000:8.3f}{b['hotel']:9.1f}{b['dCD']:10.5f}")
        say(why, indent=6)
    say(f"Units: hours on station. 'L1 a/c' is layer 1's aircraft ({pd.MTOW:.2f} kg, {pd.DP_NOSE} strings, {pd.PACK['E_usable']:.0f} Wh) "
        f"through each chain; 'composed' is {MTOW_COMPOSED:.3f} kg, {STRINGS_COMPOSED} strings, {E_USABLE_COMPOSED:.0f} Wh. The trim is "
        f"sd.trim_drag at the composed mass, CG ({COMPOSED['cg']:.1%}) and cruise speed: dCD {CD_TRIM_COMPOSED:.5f} "
        f"(layer 2 at layer 1's state: {sd.CD_TRIM_CRUISE:.5f}).")
    print()
    print(f"  ON STATION (level flight, zero radius): {T_ONSTATION_LEVEL:.4f} h with trim, {T_ONSTATION_COMPOSED_NOTRIM:.4f} h without ({DT_TRIM_COMPOSED_H * 60:+.1f} min).")
    print(f"  HOLD PATTERN (section 5b): racetrack in the {BAND_WIDTH_M:,.0f} m band, legs {PATTERN_CALM['leg']:,.0f} m along the wind, turns "
          f"{PATTERN_CALM['R']:.0f} m at {ORBIT_BANK_DEG:.0f} deg (n {N_TURN:.3f}) in {PATTERN_CALM['t_turn']:.1f} s each; calm lap {PATTERN_CALM['lap']:.0f} s, "
          f"{PATTERN_CALM['f_turn']:.1%} of it turning. Pack power: legs {PATTERN_ADOPTED['P_leg']:.0f} W, turns {P_STATION_TURN_W:.0f} W, "
          f"lap mean {P_STATION_LAP_W:.0f} W.")
    print(f"  ON STATION, BOOKED: {T_ONSTATION_COMPOSED:.4f} h on the racetrack ({DT_PATTERN_MIN:+.1f} min against level flight); the orbit fallback "
          f"would give {T_ONSTATION_ORBIT:.4f} h ({DT_ORBIT_MIN:+.1f} min); the page's {T_FLOOR_H:.2f} h: {(T_ONSTATION_COMPOSED - T_FLOOR_H) * 3600:+.0f} s.")
    say(f"THE NUMBER F.7LE SHOULD CARRY: {T_ONSTATION_COMPOSED:.2f} h (full chain, trim, racetrack hold, {STRINGS_COMPOSED} forward strings, ISA, clear air). "
        f"The string count (section 6) and the growth gate (e) were selected and are priced on the LEVEL chain, as in revision 4: the pattern "
        f"debit is booked after adoption and does not change the count (no count holds the floor on either chain).")
    print(f"  cruise {MISSION_ADOPTED['TRIM']['V']:.2f} m/s TAS at {pd.STATION_ALT:,.0f} m; pack power {MISSION_ADOPTED['TRIM']['P']:.0f} W; "
          f"climb {MISSION_ADOPTED['TRIM']['E_climb']:.0f} Wh in {MISSION_ADOPTED['TRIM']['t_climb'] / 60:.1f} min.")
    print(f"  fleet: cycle {FLEET_COMPOSED['cycle']:.2f} h, need {FLEET_COMPOSED['need']:.2f} -> {FLEET_COMPOSED['n']} airframes (pd.FLEET {pd.FLEET['n']}).")
    print()
    say(f"LAUNCH at the hot-and-high corner ({pd.FIELD_ELEV_MAX:,.0f} m, ISA{pd.DT_HOT:+.0f}) at {MTOW_COMPOSED:.3f} kg: mean {LAUNCH_COMPOSED['a_g']:.2f} g, "
        f"peak rail {LAUNCH_COMPOSED['peak_g']:.2f} g; ceiling {M_CEILING:.3f} kg, margin {LAUNCH_COMPOSED['margin']:+.3f} kg.")


def growth_report():
    print()
    _hr()
    print("6. GROWTH — dead mass a station can take, kg, five gates (recovery hardware frozen)")
    _hr()
    say(f"location-free: (c) launcher ceiling {NTE_CEILING:+.3f} kg; (d) airbag stroke {NTE_AIRBAG:+.3f} kg (bag {COMPOSED['rec']['h0'] * 1000:.0f} mm,"
        f" canopy frozen, g <= {sd.PACK_G_LAND:.0f}); (e) station-time floor {T_FLOOR_H:.2f} h: {NTE_TIME:+.4f} kg "
        f"(slope {GROWTH['t_slope']:+.4f} h/kg, checked: {GROWTH['time_check']:+.1e} h).")
    print(f"  {'station':<40}{'x, m':>6}{'aft, kg':>8}{'fwd, kg':>8}{'NTE, kg':>8}{'ex-(e)':>8} gate")
    for r in GROWTH_ROWS:
        a = [v for n, v in r["gates"] if n.startswith("(a)")][0]
        f = [v for n, v in r["gates"] if n.startswith("(b)")][0]
        fa = f"{a:8.2f}" if a < DM_SPAN else "  no lim"
        ff = f"{f:8.2f}" if f < DM_SPAN else "  no lim"
        xe = min(v for n, v in r["gates"] if not n.startswith("(e)"))
        xg = [n for n, v in r["gates"] if not n.startswith("(e)") and v == xe][0]
        print(f"  {r['label'][:39]:<40}{r['x']:6.3f}{fa}{ff}{r['nte']:8.3f}{(f"{xe:8.2f}" if xe < DM_SPAN else "  no lim")} {r['gate'][:3]}/{xg[:3]}")
    print()
    say(f"FIRST GATE TO RUN OUT: {FIRST_GATE[0]} at {FIRST_GATE[1]:+.4f} kg"
        + (f": the composed aircraft sits on the page's {T_FLOOR_H:.2f} h. " if FIRST_GATE[0].startswith("(e)") and FIRST_GATE[1] <= 0.0
           else f" (station-time floor {T_FLOOR_H:.2f} h: {NTE_TIME:+.4f} kg of reserve). ")
        + f"In order: " + "; ".join(f"{g} {kg:+.2f} kg" + (f" at {where}" if where != "any station" else "") for g, kg, where in GATE_ORDER[:5]) + ".")
    say(f"If the recovery is re-sized instead of frozen, each kg of growth costs {1 + REC_SLOPE:.3f} kg (rec's map slope {REC_SLOPE:.3f}); the "
        f"ceiling then allows {NTE_CEILING / (1 + REC_SLOPE):.2f} kg.")
    print()
    print("  GROWTH_PAYLOAD per pay item: kg, x m, NTE kg, gate (a aft b fwd c ceil d bag e time)")
    for it, kg, x, nte, g in GROWTH_PAYLOAD:
        print(f"    {it[:44]:<45}{kg:7.3f}{x:7.3f}{nte:8.3f}  {g[:3]}")


def d4_report():
    print()
    _hr()
    print("7. THE D4 FILL OPTION REPRICED AT THE COMPOSED MASS (12S%dP = %d forward strings)" % (pd.P_MAIN + pd.DP_FILL, pd.DP_FILL))
    _hr()
    print(f"  {'option':<42}{'P':>3}{'MTOW':>8}{'ceil':>8}{'E Wh':>7}{'t h':>7}{'SM aft':>8}")
    for lbl, d, m, mg, E, t, sm, how in D4:
        print(f"  {lbl[:41]:<42}{d:3d}{m:8.3f}{mg:+8.3f}{E:7.0f}{t:7.3f}{sm:8.4f}")
    say("Rows 1-2 are layer 1's own chain (no sys hotel, no trim); the composed rows use the full chain with trim.")
    say(f"D4 at layer 1's {pd.DP_FILL} strings weighs {CANDS[pd.DP_FILL]['m']:.3f} kg composed: "
        f"{'under' if D4_FLYABLE else 'OVER'} the launcher's ceiling by {abs(D4_FILL_OVER_KG):.3f} kg; the ceiling-limited fill is {FILL_C} strings "
        f"({CC['m']:.3f} kg, {CC['t_trim']:.3f} h, {CC['launch']['margin']:+.3f} kg to the ceiling)"
        + (f", which is the adopted count." if FILL_C == STRINGS_COMPOSED else
           f" — {CC['t_trim'] - T_ONSTATION_LEVEL:+.3f} h (level chain) for {CC['m'] - MTOW_COMPOSED:+.3f} kg over the adopted {STRINGS_COMPOSED}."))


def delta_report():
    print()
    _hr()
    print("8. DELTA AGAINST THE 26E (the 26E's figure is read from its own module)")
    _hr()
    print(f"  {'quantity':<38}{'26E':>11}{'26E-LE':>11}   cause")
    for q, a, b, why in DELTA_ROWS:
        print(f"  {q[:37]:<38}{a:11.3f}{b:11.3f}   {why[:30]}")
    for q, a, b, why in DELTA_ROWS:
        if len(why) > 30:
            say(f"{q}: {why}", indent=4)


def sections_report():
    for title, rows in (("9. UPSTREAM FINDINGS — numbers that contradict layers 1-2", UPSTREAM_FINDINGS),
                        ("10. PARENT-API FINDINGS", PARENT_API_FINDINGS)):
        print()
        _hr()
        print(title)
        _hr()
        for i, (k, v) in enumerate(rows, 1):
            say(f"{i}. {k}: {v}")
    print()
    _hr()
    print("11. FINDINGS (for the design report)")
    _hr()
    for i, f in enumerate(FINDINGS, 1):
        say(f"F{i}. {f}")


def requirements_report():
    print()
    _hr()
    print("12. REQUIREMENTS")
    _hr()
    for rid, text, acc, val, ok in REQUIREMENTS:
        st = req_status(ok)
        say(f"{rid} [{st}] {text}.")
        say(f"acceptance: {acc}; value: {val}", indent=6)
    print()
    say(f"Exports for the other modules: MTOW_COMPOSED {MTOW_COMPOSED:.3f} kg, STRINGS_COMPOSED {STRINGS_COMPOSED}, SM_AFT_COMPOSED {SM_AFT_COMPOSED:.4f}, "
        f"T_ONSTATION_COMPOSED {T_ONSTATION_COMPOSED:.4f} h (racetrack), T_ONSTATION_LEVEL {T_ONSTATION_LEVEL:.4f} h, T_ONSTATION_ORBIT {T_ONSTATION_ORBIT:.4f} h, "
        f"pattern(), PATTERN_CALM, P_STATION_LAP_W, COMPOSED, CASES, CLAIM_REGISTRY, GROWTH_PAYLOAD, DELTA_ROWS, DELTA_BY_MODULE, "
        f"ADJUDICATIONS, CANDS, GROWTH_ROWS, MISSION_ADOPTED, D4.")


# ═══════════════════════════════════════════════════════════════ self-check
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_mass selfcheck {n}: {msg}")

    tol = 1e-9
    ok(MTOW == pd.MTOW and pd.M_BALLAST == 0.0, "MTOW is not pd.MTOW, or layer 1 carries ballast")
    # 1. the zero-substitution sweep reproduces layer 1 exactly
    ok(SWEEP_ERR_M < 1e-12 and SWEEP_ERR_CG < 1e-12 and SWEEP_ERR_ENV < 1e-12, "zero sweep does not reproduce pd.cg_cases / pd.cg_envelope")
    ok(abs(ZERO_MTOW - pd.MTOW) < 1e-12, "zero-substitution MTOW is not pd.MTOW")
    # 2. every row is claimed once; the parts partition the rows
    ok(unclaimed_or_double() == [], "a layer-1 row is not partitioned exactly once")
    ok(len({(c["row"], c["part"]) for c in CLAIM_REGISTRY}) == N_CLAIMS, "a part is registered twice")
    ok(set(r[0] for r in COMPOSED["rows"]) == set(r[0] for r in pd.mass_items(dP=STRINGS_COMPOSED, m_ballast=0.0)), "rows differ from layer 1's")
    # 3. composed MTOW is the sum of parts and of rows; the deltas telescope
    ok(abs(MTOW_COMPOSED - sum(p.new for p in parts_of(COMPOSED))) < tol, "composed MTOW is not the sum of parts")
    ok(abs(MTOW_COMPOSED - sum(r[1] for r in COMPOSED["rows"])) < tol, "composed MTOW is not the sum of rows")
    ok(abs(MTOW_COMPOSED - L1_AT_ADOPTED - sum(DELTA_BY_MODULE.values())) < tol, "module deltas do not telescope")
    ok(abs(sum(BASIS_MIX.values()) - MTOW_COMPOSED) < tol and abs(sum(BASIS_MIX_L1.values()) - L1_AT_ADOPTED) < tol, "basis mix does not sum")
    # 4. the sibling builds reproduce their own figures where this file rebuilds them
    ok(abs(install_module(install.P_NOSE)["m"] - install.NOSE_MODULE_MASS) < tol, "install_module at P_NOSE is not install.NOSE_MODULE_MASS")
    ok(abs(sum(t[2] for t in tray_structure(install.P_NOSE)) - (lam.M_TRAY_STRUCT + sum(install.TRAY_STRUCT_ROWS[i][1] for i in (1, 3, 4)))) < tol,
       "tray structure at P_NOSE is not lam's + install's elements")
    ok(abs(sum(p.new for p in parts_of(COMPOSED) if p.owner == "sys" and p.row == R_HDELTA) - sysm.HARNESS_ADDED_KG) < tol, "harness delta is not sys's, once")
    ok(sum(1 for p in parts_of(COMPOSED) if p.row in (R_HARNESS, R_HDELTA) and p.owner == "pay") == 0, "pay's harness is also in the statement")
    ok(HCMP["n_overlap"] + HCMP["n_unique"] == len(sysm.HARNESS_ADDED), "harness run classification loses a run")
    ok(abs(row_kg(COMPOSED, R_CORE) - (pay.M_SOM_CARRIER + pay.M_C2_CHAIN + pay.M_CONVERTERS + install.M_SDR_SINK + install.M_SDR_DUCT
                                     + pay.M_ENCLOSURE + pay.FASTENERS_BOX_KG + pay.M_RX_PROTECTION)) < tol, "SDR core is not the adjudicated sum")
    # 5. recovery: rec's loop reproduces rec at rec's own inputs; the composed rows carry the fixed point
    r0 = solve_rec(rec.M_AIRFRAME_LESS_REC, pd.X_CG, pd.Z_CG)
    ok(abs(r0["m_rec"] - rec.M_REC) < 1e-5, f"solve_rec at rec's inputs gives {r0['m_rec']:.6f}, rec.M_REC {rec.M_REC:.6f}")
    ok(abs(COMPOSED["rec"]["M"] - MTOW_COMPOSED) < 1e-6, "recovery not at its fixed point on the composed mass")
    ok(abs(sum(p.new for p in parts_of(COMPOSED) if p.row == R_REC) - COMPOSED["rec"]["m_rec"]) < tol, "recovery rows are not rec's mass")
    ok(all(abs(c["rec"]["m_rec"] - COMPOSED["rec"]["m_rec"]) < 1e-12 for _, c in CASES), "one parachute per aircraft: the fits differ")
    # 6. the mission re-run at layer 1's inputs reproduces layer 1 and prop
    ok(abs(T_CHAIN_L1["L1"]["t"] - pd.T_ONSTATION) < tol, "L1 chain at layer 1's inputs is not pd.T_ONSTATION")
    ok(abs(mission_chain(pd.MTOW, pd.DP_NOSE, pd.CG_CASES[0][3], "FULL", hotel=pd.HOTEL_W)["t"] - prop.T_ONSTATION_FULL) < 1e-6,
       "FULL chain at layer 1's inputs is not prop.T_ONSTATION_FULL")
    ok(abs(trim_dcd(pd.MTOW, sd.CG_FULL, pd.V_CRUISE_DESIGN)["dCD"] - sd.CD_TRIM_CRUISE) < 1e-12, "trim at layer 1's state is not sd.CD_TRIM_CRUISE")
    ok(abs(mission_chain(pd.MTOW, pd.DP_NOSE, sd.CG_FULL, "TRIM", hotel=pd.HOTEL_W)["t"] - prop.T_ONSTATION_TRIM) < 1e-6,
       "TRIM chain at layer 1's inputs is not prop.T_ONSTATION_TRIM")
    f1 = fleet(pd.T_ONSTATION, pd.V_CRUISE_DESIGN, pd.MISSION["t_climb"])
    ok(abs(f1["cycle"] - pd.FLEET["cycle"]) < tol and f1["n"] == pd.FLEET["n"], "fleet() does not reproduce pd.FLEET")
    ok(T_ONSTATION_LEVEL <= T_ONSTATION_COMPOSED_NOTRIM + tol, "trim drag adds station time")
    # 6b. the hold pattern
    ok(PATTERN_CALM["fits"] and 0.0 < PATTERN_CALM["f_turn"] < 0.5, "the racetrack fits the band and is mostly straight")
    ok(abs(PATTERN_CALM["leg"] + 2.0 * PATTERN_CALM["R"] - BAND_WIDTH_M) < tol, "calm racetrack spans the band exactly")
    ok(abs(PATTERN_CALM["R"] - MISSION_ADOPTED["TRIM"]["V"] ** 2 / (G0 * math.tan(math.radians(ORBIT_BANK_DEG)))) < tol, "turn radius")
    ok(abs(PATTERN_CALM["f_turn"] + PATTERN_CALM["f_leg"] - 1.0) < 1e-12, "lap fractions sum to one")
    ok(PATTERN_ADOPTED["P_leg"] < P_STATION_LAP_W < P_STATION_TURN_W, "lap power sits between the leg and the turn")
    ok(abs(P_STATION_LAP_W - (PATTERN_CALM["f_leg"] * PATTERN_ADOPTED["P_leg"] + PATTERN_CALM["f_turn"] * P_STATION_TURN_W)) < tol, "lap mean is the time-weighted power")
    ok(T_ONSTATION_ORBIT < T_ONSTATION_COMPOSED < T_ONSTATION_LEVEL, "orbit < racetrack < level station time")
    ok(abs(prop.onstation_le(PATTERN_ADOPTED["P_leg"], MISSION_ADOPTED["TRIM"]["E_climb"], MISSION_ADOPTED["TRIM"]["E"],
                             MISSION_ADOPTED["TRIM"]["E_desc"]) - T_ONSTATION_LEVEL) < 1e-9, "the leg power reproduces the level chain")
    ok(not pattern(MISSION_ADOPTED["TRIM"]["V"], MISSION_ADOPTED["TRIM"]["V"])["fits"], "no racetrack when the wind equals the TAS")
    ok(pattern(MISSION_ADOPTED["TRIM"]["V"], 5.0)["leg"] < PATTERN_CALM["leg"], "the turns' drift shortens the leg in wind")
    ok(abs(launch_corner(pd26e.MTOW)["margin"] - (M_CEILING - pd26e.MTOW)) < tol, "launch margin arithmetic")
    # 7. the closure
    ok(CANDS[STRINGS_COMPOSED]["sm_aft"] >= SM_TARGET - 1e-12, "adopted strings do not hold the aft design margin")
    ok(all(CANDS[d]["sm_aft"] < SM_TARGET for d in CANDS if d < DP_BAL_C), "a smaller string count closes the CG: DP_BAL_C is not least")
    ok(MTOW_COMPOSED <= M_CEILING, "adopted aircraft is over the launcher's ceiling")
    # STRINGS_RULE (owner ruling 2026-10-06): station-time floor first, gated; else pd's mass-match order
    if TIME_RULE_APPLIES:
        ok(STRINGS_COMPOSED == DP_TIME_C, "STRINGS_RULE: the gated station-time count is not adopted")
        ok(TIME_FLOOR_MET and NTE_TIME >= 0.0, "adopted by the station-time rule but the floor or its gate fails")
    elif CEIL_RULE_APPLIES:
        ok(STRINGS_COMPOSED == DP_CEIL_C, "ceiling fallback: the ceiling count is not adopted")
        ok(not TIME_FLOOR_MET or DP_TIME_C is None, "ceiling fallback used although the floor is held")
    else:
        ok(STRINGS_COMPOSED == DP_MATCH_C or not MASS_MATCH_HOLDS, "fallback: adopted strings are not the mass-matched count")
    ok(STRINGS_COMPOSED in CANDS and fits_well(STRINGS_COMPOSED), "adopted strings do not fit loft's well")
    ok(SM_FWD_COMPOSED <= SM_GATE_HI + 1e-12, "adopted strings break the forward CG gate")
    r4 = [r for r in REQUIREMENTS if r[0] == "R-mass-LE-4"][0]
    ok(r4[4] == (MTOW_COMPOSED <= MTOW_26E + 1e-12), "R-mass-LE-4 status is not the live mass match")
    ok(r4[4] or not STATION_PRIORITY or "owner-accepted deviation" in r4[3], "R-mass-LE-4 broken without the owner-ruling rationale")
    ok(ALT_ROLE != "rejected" or (ALT_DP == DP_MATCH_C and ALT["m"] <= MTOW_26E + 1e-12), "the rejected alternative is not the mass-matched count")
    ok(abs(KG_REJECTED + KG_SUPERSEDED - KG_REJECTED_ALL) < tol, "adjudication totals do not reconcile")
    ok(abs(sum(a[4] for a in ADJUDICATIONS) - KG_REJECTED_ALL) < tol, "kg-rejected column does not sum")
    ok(LAUNCH_COMPOSED is CANDS[STRINGS_COMPOSED]["launch"] and abs(LAUNCH_COMPOSED["margin"] - (M_CEILING - MTOW_COMPOSED)) < tol,
       "launch is not at the adopted strings")
    ok(abs(E_USABLE_COMPOSED - CANDS[STRINGS_COMPOSED]["E"]) < tol, "energy is not at the adopted strings")
    ok(abs(T_ONSTATION_LEVEL - CANDS[STRINGS_COMPOSED]["t_trim"]) < 1e-9, "level station time is not at the adopted strings")
    ok(FLEET_COMPOSED == fleet(T_ONSTATION_COMPOSED, MISSION_ADOPTED["TRIM"]["V"], MISSION_ADOPTED["TRIM"]["t_climb"]), "fleet is not at the adopted strings")
    ok(all(CANDS[d]["m"] <= CANDS[d + 1]["m"] for d in CANDS if d + 1 in CANDS), "composed mass is not monotone in strings")
    ok(len(CASES) == len(FITS) and [n_ for n_, _c in CASES] == [n_ for n_, _k in FITS], "the fits are not pd.FITS")
    # 8. growth: the closed form agrees with a direct re-summation; the station-time gate is a root
    comp_rows = COMPOSED["rows"]
    t_row = GROWTH_TAIL
    g_aft = [v for n_, v in t_row["gates"] if n_.startswith("(a)")][0]
    ok(g_aft < DM_SPAN, "tail aft gate is clipped")
    cg_at = lambda dm: max(pd.cg_frac(pd.statement(list(c["rows"]) + [("g", dm, t_row["x"], 0.0, "g")])[1]) for _n, c in CASES)
    ok(abs(cg_at(g_aft) - (X_NP - SM_TARGET)) < 1e-9, "aft gate at the tail is not the target CG")
    ok(abs(GROWTH["time_check"]) < 1e-4, "station-time gate is not a root of the chain")
    ok(abs(NTE_CEILING - (M_CEILING - MTOW_COMPOSED)) < tol, "ceiling gate arithmetic")
    ok(FIRST_GATE[1] == min(r["nte"] for r in GROWTH_ROWS), "first gate is not the smallest")
    # 9. the delta table reads the 26E live
    ok(DELTA_ROWS[0][1] == mass26e.MTOW_COMPOSED and DELTA_ROWS[0][2] == MTOW_COMPOSED, "delta rows are not live")
    ok(DELTA_ROWS[1][1] == pd26e.MTOW and DELTA_ROWS[1][2] == pd.MTOW, "delta rows: MTOW")
    ok(all(isinstance(r[3], str) and len(r) == 4 for r in DELTA_ROWS), "delta row shape")
    if verbose:
        print()
        print(f"  selfcheck: {n} checks passed")
    return n


ASSUMPTIONS_HEADER = "ASSUMPTIONS THAT ARE NOT DERIVED OR CITED"


def main():
    census_report()
    statement_report()
    adjudication_report()
    closure_report()
    cg_report()
    mission_report()
    growth_report()
    d4_report()
    delta_report()
    sections_report()
    requirements_report()
    selfcheck()
    print()
    _hr()
    print(ASSUMPTIONS_HEADER)
    _hr()
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)


if __name__ == "__main__":
    main()
