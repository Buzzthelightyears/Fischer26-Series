#!/usr/bin/env python3
"""
Fischer 26E — THE RELAY-ONLY AIRFRAME: re-size without the turret and the cryocooler
=====================================================================================

Revision 5 left two things open (handover 2026-10-07, "NOT done" 2; REBASELINE-5 "Still open"):
the tiers were overlays on the frozen mapping aircraft, and option D of `mfg` (no turret at all)
was an UPPER BOUND, because the airframe was not re-sized. This module re-sizes it.

A relay-only aircraft is a flying mast for the mesh (`relay`): the mast pods, the dome, the
identification set, the Jetson at 15 W and the tier's MANET radio, with the Starlink where the
tier keeps it. It carries no cooled-MWIR / EO turret (the `pd.MASS_ITEMS` row "gimbal ..."), so
no cryocooler, no gimbal electronics and no stabilisation motors in the hotel (`relay.RELAY_ONLY_T`
already drops them), and it carries no turret drag. Per radio tier (A, B1, B8, B+) this file:

* 1  states every payload row that leaves, stays or changes, and why;
* 2  re-converges the aircraft through `pd.size_design` (mass, wing, pack), on pd's books and on
     the derived descent, and then re-FREEZES it by running pd's own sections 8-10 (frozen
     geometry, weight statement, CG envelope, pack station) on the new fixed point;
* 3  reads the CG and static margin when the turret leaves the belly: on the frozen mapping
     airframe (it goes beyond the aft gate: pack relocation or ballast, with kg) and on the
     re-sized one;
* 4  gives the endurance the SAME airframe gives at the baseline pack, and the aircraft and pack
     for 1.5, 2 and 3 h on station, with the kg per hour;
* 5  carries the change into the sortie cycle and fleet (`ops`), the launcher and shoe, and the
     price (`mfg`'s rate tables and Part model, scaled by the new geometry) and the attrition
     per station-day at the loss rates `mfg` sweeps.

WHAT THIS IS NOT
----------------
Not a re-run of `lam`, `loft`, `mass` or `install` on the smaller aircraft: the wing keeps lam's
areal density, the pod keeps its length rule and the wing root station of layer 1, the recovery
keeps pd's fraction of MTOW (the exact `rec` build is printed as a sensitivity), the harness and
the servos keep their layer-1 rows. Those re-runs are R-RO-2. Not a mission analysis: the
station time is the requirement of layer 1 (1.5 h, design 1.575 h) and two longer holds.

METHOD AND SOURCES
------------------
No existing module is edited. `pd_state()` temporarily overrides pd's module-level payload
masses, hotel and radio/Starlink rows (and wraps `mission_energy` and `_mass_rows` for the two
sensitivities), calls `pd.size_design`, and restores pd's namespace exactly. To re-freeze, it
executes pd's own source for sections 8-10 (the frozen aircraft, the layout and weight
statement, the stability machinery) in pd's namespace with `_SIZED` replaced, so the geometry,
the CG envelope and the pack station come from layer 1's code, not a copy of it. The one
departure from LAYER3-SPEC rule 7 is that this reads pd's own source text (`inspect`); there is
no data file. Hotel, radio mass and Starlink choice per tier are `relay`'s (`tier_assign`,
`RELAY_ONLY_T`, `OVERLAY`); the descent is pd's own (`pd.descent_glide`, rev 6); the sortie
cycle uses `ops` constants and its own `charge()`; the price uses `mfg.BOM`, `mfg.PARTS`,
`mfg.part_hours`, `mfg.part_material_eur`, `mfg.ASSY_ROWS`, `mfg.PACK_LINE`, `mfg.ATP` and the
labour and loss-rate tables.
"""
import inspect
import contextlib
import math
import re

import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_relay as rl

try:
    import fischer26e_ops as ops
    HAVE_OPS = True
except Exception:                                  # pragma: no cover
    ops, HAVE_OPS = None, False
try:
    import fischer26e_mfg as mfg
    HAVE_MFG = True
except Exception:                                  # pragma: no cover
    mfg, HAVE_MFG = None, False
try:
    import fischer26e_env as env
    HAVE_ENV = True
except Exception:                                  # pragma: no cover
    env, HAVE_ENV = None, False
try:
    import fischer26e_rec as rec
    HAVE_REC = True
except Exception:                                  # pragma: no cover
    rec, HAVE_REC = None, False
try:
    import fischer26e_isr as isr
    HAVE_ISR = True
except Exception:                                  # pragma: no cover
    isr, HAVE_ISR = None, False

LISTING_W = 96
TIERS = tuple(rl.TIERS)                               # A, B1, B8, Bp (relay's order)
TIER_LABEL = {"A": "A", "B1": "B (1 W)", "B8": "B (8 W)", "Bp": "B+"}
HOLD_TARGETS_H = (pd.T_ONSTATION_REQ, 2.0, 3.0)       # h on station: layer 1's requirement, then the two longer holds asked for
VARIANTS = ("mapping", "turret_out", "relay")         # baseline airframe at the tier / turret hardware out, camera power kept / relay-only
SPLIT_VARIANTS = ("turret_mass", "turret_drag")       # the hardware step in two: the turret's mass alone, its drag alone (camera power kept)
TOL = 1e-9                                            # numerical tolerance of the self-checks
MAX_MASS_ITER = 24                                    # bisection steps on the launchable mass (resolution well under a gram of the bracket)
TOL_MFG = 1e-6                                        # EUR, agreement with mfg's own sums
NOSE_FREED_FRAC = 0.5       # of the turret ball's diameter that becomes usable pack-forward length — ASSUMED: the nose cone,
#                             the crush block and the skin keep the other half (layer 1's X_PACK_MIN is loft's, behind the N6 well)

# Row-level choices. (pd.MASS_ITEMS row prefix, what happens, kg at baseline, basis)
BASE_ROWS = [(r[0], r[1]) for r in pd.MASS_ITEMS]
BASE_MTOW = pd.MTOW
BASE_S = pd.S_REF
BASE_B = pd.B_SPAN
BASE_L_POD = pd.L_POD
BASE_PACK = dict(pd.PACK)
BASE_X_PACK = pd.X_PACK_C
BASE_HOTEL_W = pd.HOTEL_W
BASE_SM_AFT = pd.static_margin_aft()
BASE_NP = pd.neutral_point()[0]
BASE_T_AVAIL_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW, rl.HOTEL_MAPPING_W)[0]
TURRET_ROW = next(n for n, _k in BASE_ROWS if n.startswith("gimbal"))   # the pd row that leaves
TURRET_KG = pd.GIMBAL_MASS                              # kg, that row's mass
CRYO_W = next(w for n, w, _s in pd.HOTEL_ITEMS if "cryocooler" in n)    # W, the 25 W cryocooler (pd.HOTEL_ITEMS)
GIMBAL_ELEC_W = next(w for n, w, _s in pd.HOTEL_ITEMS if n.startswith("gimbal electronics"))
GIMBAL_MOTOR_W = next(w for n, w, _s in pd.HOTEL_ITEMS if n.startswith("gimbal stabilisation"))
TURRET_HEATER_KG = (sum(m for n, m, _b in env.ENV_MASS_ROWS if n.startswith("turret"))
                    if HAVE_ENV else 0.0)             # kg: env's turret window heater and turret base film (inside pd.HEATER_MASS)
HEATER_KG_RELAY = pd.HEATER_MASS - TURRET_HEATER_KG   # kg, the heater row without the turret's two heaters
CORE_COOLER_KG = isr.MWIR_CORE_MASS if HAVE_ISR else None   # kg, the cooled core WITH its rotary cooler, inside the turret row (isr; not separable)


# ──────────────────────────────────────────────────────────── 1. the pd state context
def _frozen_source():
    """Source text of pd's sections 8, 9 and 10: the frozen aircraft, the layout and weight
    statement, the stability machinery (from the section-8 banner to the section-11 banner)."""
    src = inspect.getsource(pd)
    a = re.search(r"^# ─+ 8\. the FROZEN aircraft", src, re.M)
    b = re.search(r"^# ─+ 11\. performance", src, re.M)
    assert a and b and a.start() < b.start(), "pd's section banners moved: update _frozen_source()"
    return src[a.start():b.start()]


_FROZEN_CODE = compile(_frozen_source(), "<pd sections 8-10>", "exec")


@contextlib.contextmanager
def pd_state(over=None, sized=None, extra_wh=0.0, rec_exact=False):
    """pd with `over` (module-level names) replaced and, optionally, the frozen aircraft rebuilt on
    the fixed point `sized`; pd's namespace is restored exactly on exit. extra_wh adds a flown-descent
    descent energy to every mission; rec_exact replaces pd's recovery fraction by rec's own build."""
    saved = dict(pd.__dict__)
    try:
        for k, v in (over or {}).items():
            pd.__dict__[k] = v
        if extra_wh:
            _me = saved["mission_energy"]

            def mission_energy(*a, **k):
                me = dict(_me(*a, **k))
                me["E_desc"] += extra_wh
                me["E_use"] += extra_wh
                me["E_req"] = me["E_use"] * (1 + pd.RESERVE_FRAC)
                return me
            pd.__dict__["mission_energy"] = mission_energy
        if rec_exact and HAVE_REC:
            _mr = saved["_mass_rows"]
            row = next(n for n, _k in BASE_ROWS if n.startswith("recovery"))

            def _mass_rows(S, m_pack, mtow_for_frac):
                return [(n, rec.recovery_mass(mtow_for_frac)["m"] if n == row else kg)
                        for n, kg in _mr(S, m_pack, mtow_for_frac)]
            pd.__dict__["_mass_rows"] = _mass_rows
        if sized is not None:
            pd.__dict__["_SIZED"] = sized
            exec(_FROZEN_CODE, pd.__dict__)
        yield pd
    finally:
        for k in [k for k in pd.__dict__ if k not in saved]:
            del pd.__dict__[k]
        pd.__dict__.update(saved)


def tier_hotel(tier, variant):
    """Station hotel (W): `relay`'s relay-only figure, or its mapping figure for the other variants."""
    return rl.RELAY_ONLY_T[tier] if variant == "relay" else rl.OVERLAY[tier]["hotel"]   # mapping, turret_out and the split steps keep the camera power


def overrides(tier, variant):
    """The pd module-level names for one (tier, variant). Radio mass: the tier's replaces the baseline tier's in the avionics row
    (it sits in the tray with the Jetson), as `relay.tier_mass_delta` books the difference."""
    r = sysm.RADIO_TIERS[tier]
    o = dict(HOTEL_W=tier_hotel(tier, variant), AVIONICS_MASS=pd.AVIONICS_MASS - pd.RADIO_KG + r["mass_kg"])   # rev 6: pd's row already holds the baseline tier's radio
    if not r["starlink"]:
        o.update(STARLINK_MASS=0.0, STARLINK_MOUNT_MASS=0.0, STARLINK_DCDC_MASS=0.0, CD_STARLINK=0.0)
    if variant in ("turret_out", "relay"):
        o.update(GIMBAL_MASS=0.0, SUPERCAM_GIMBAL_MASS=0.0, GIMBAL_EXPOSED=0.0, HEATER_MASS=HEATER_KG_RELAY)
    elif variant == "turret_mass":
        o.update(GIMBAL_MASS=0.0, SUPERCAM_GIMBAL_MASS=0.0, HEATER_MASS=HEATER_KG_RELAY)
    elif variant == "turret_drag":
        o.update(GIMBAL_EXPOSED=0.0)
    return o


# ───────────────────────────────────────────────────── 2. size and re-freeze
_CACHE = {}


def size(tier, variant="relay", hold_h=None, extra_wh=0.0, rec_exact=False, freeze=False):
    """Converge the aircraft for (tier, variant) at `hold_h` on station (design margin applied as in
    pd). Returns None where pd.size_design has no fixed point. With freeze=True the frozen aircraft
    (wing rounded to the layout grid, whole pack strings, CG and pack station) is attached."""
    hold_h = pd.T_ONSTATION_REQ if hold_h is None else hold_h
    key = (tier, variant, round(hold_h, 6), extra_wh, rec_exact, freeze)
    if key in _CACHE:
        return _CACHE[key]
    over = overrides(tier, variant)
    hotel = over["HOTEL_W"]
    with pd_state(over, extra_wh=extra_wh, rec_exact=rec_exact):
        s = pd.size_design(t_station=hold_h * (1 + pd.ENDURANCE_DESIGN_MARGIN), hotel=hotel)
    if s is None:
        _CACHE[key] = None
        return None
    out = dict(tier=tier, variant=variant, hold=hold_h, hotel=hotel, m=s["m"], S=s["S"],
               b=math.sqrt(pd.AR * s["S"]), pack=s["pack"], m_pack=s["m_pack"], mission=s["mission"],
               rows=s["rows"], extra_wh=extra_wh, sized=s)
    if freeze:
        out["fz"] = _freeze(over, s, hotel, hold_h, extra_wh)
    _CACHE[key] = out
    return out


def _freeze(over, s, hotel, hold_h, extra_wh):
    """Re-run pd's frozen aircraft on the fixed point s and read it."""
    with pd_state(over, sized=s, extra_wh=extra_wh) as P:
        vc = P.volume_closure()
        cg_lo, cg_hi, cases = P.cg_envelope()
        t_av, v_c, p_c, roc, _e = P.endurance_at(P.FIELD_ELEV_DESIGN, 0.0, P.MTOW, hotel=hotel)
        t_av -= extra_wh / p_c     # endurance_at books the derived descent; extra_wh (0 in the primary tables) is a hook for a flown-descent book
        x_min = P.X_PACK_MIN - NOSE_FREED_FRAC * P.GIMBAL_D
        mission = P.mission_energy(P.MTOW, P.S_REF, t_station=hold_h, hotel=hotel)
        fz = dict(MTOW=P.MTOW, S=P.S_REF, b=P.B_SPAN, mac=P.MAC, L_pod=P.L_POD, pack=dict(P.PACK),
                  x_pack=P.X_PACK_C, x_pack_min=x_min, np=P.neutral_point()[0], sm=P.static_margin_aft(),
                  cg=(cg_lo, cg_hi), rows=[(r[0], r[1], r[2]) for r in P.MASS_ITEMS], t_avail=t_av,
                  V=v_c, P_w=p_c, roc=roc, fits=vc["fits_1"] or vc["fits_2"],
                  L_block=vc["L2"] if vc["fits_2"] else vc["L1"], pod_bay=vc["pod_bay"], mission=mission,
                  m_empty_nopack=P.M_EMPTY_NO_PACK, ws=P.MTOW / P.S_REF)
    return fz


# ─────────────────────────────────────────────── 3. the same airframe, turret removed
def _fits(tier):
    """The CG-envelope fits that exist without a turret: with and without masts, with and without
    the Starlink (a tier without one has only the second)."""
    sl = sysm.RADIO_TIERS[tier]["starlink"]
    out = [dict(gimbal=0.0), dict(gimbal=0.0, masts=False)]
    if sl:
        out += [dict(gimbal=0.0, starlink=False), dict(gimbal=0.0, masts=False, starlink=False)]
    return out


def _worst_cg(P, x_pack=None, ballast=0.0):
    """Most-aft CG (fraction of MAC) over the fits, with a nose ballast of `ballast` kg."""
    w = None
    for kw in _fits(P._tier):
        rows = P.mass_items(x_pack=x_pack, **kw)
        m, x, _z = P.statement(rows)
        c = P.cg_frac((m * x + ballast * P.X_BALLAST) / (m + ballast))
        w = c if w is None else max(w, c)
    return w


def same_airframe(tier, extra_wh=0.0):
    """The frozen mapping airframe with the turret taken out: its mass, the endurance it gives on
    the baseline pack at the relay-only hotel, the CG and static margin with the pack where it is,
    the pack station that restores the gate and the design margin, and the nose ballast that does
    the same with the pack where it is."""
    over = overrides(tier, "relay")
    hotel = over["HOTEL_W"]
    with pd_state(over) as P:
        P._tier = tier
        m_full = P.statement(P.mass_items())[0]                 # unchanged baseline weight statement
        rows = P.mass_items(gimbal=0.0)
        m, x, _z = P.statement(rows)
        t_av, _v, p_c, _roc, _e = P.endurance_at(P.FIELD_ELEV_DESIGN, 0.0, m, hotel=hotel)
        t_av -= extra_wh / p_c
        x_np = P.neutral_point()[0]
        cg_now = _worst_cg(P)
        sm_now = x_np - cg_now
        want = P.SM_GATE + P.SM_DESIGN_MARGIN

        def close(xp):
            return x_np - _worst_cg(P, x_pack=xp)
        lo, hi = 0.0, P.X_PACK_C
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if close(mid) >= want:
                lo = mid
            else:
                hi = mid
        x_close = lo
        c_t = x_np - want
        c_t_gate = x_np - P.SM_GATE
        c_b = P.cg_frac(P.X_BALLAST)
        ballast = 0.0
        ballast_gate = 0.0
        for kw in _fits(tier):
            mm, xx, _z2 = P.statement(P.mass_items(**kw))
            c = P.cg_frac(xx)
            ballast = max(ballast, mm * (c - c_t) / (c_t - c_b))
            ballast_gate = max(ballast_gate, mm * (c - c_t_gate) / (c_t_gate - c_b))
        t_ballast = P.endurance_at(P.FIELD_ELEV_DESIGN, 0.0, m + ballast, hotel=hotel)[0] - extra_wh / p_c
        x_min = P.X_PACK_MIN - NOSE_FREED_FRAC * P.GIMBAL_D
        out = dict(m_full=m_full, m=m, dm=m - m_full, t_av=t_av, t_ballast=t_ballast, x_np=x_np, cg=cg_now,
                   sm=sm_now, x_pack=P.X_PACK_C, x_close=x_close, shift=P.X_PACK_C - x_close,
                   ballast=ballast, ballast_gate=ballast_gate, x_min=x_min, fits_forward=x_close >= x_min,
                   sm_base=BASE_SM_AFT, gate=P.SM_GATE, margin=want,
                   cg_dmac=P.cg_frac(x) - P.cg_frac(P.statement(P.mass_items())[1]))
    return out


# ─────────────────────────────────────────────────────────── 4. the primary tables
def build_primary():
    """Per tier: the baseline airframe at the tier (mapping), the turret hardware out with the camera
    power kept (decomposition step), and relay-only; all frozen, on pd's books."""
    return {t: {v: size(t, v, freeze=True) for v in VARIANTS} for t in TIERS}


PRIMARY = build_primary()
RELAY = {t: PRIMARY[t]["relay"] for t in TIERS}
MAPPING = {t: PRIMARY[t]["mapping"] for t in TIERS}
REC_EXACT = {t: size(t, "relay", rec_exact=True) for t in TIERS} if HAVE_REC else {}
SPLIT = {t: {v: size(t, v) for v in SPLIT_VARIANTS} for t in TIERS}
SAME = {t: same_airframe(t) for t in TIERS}


def ladder(tier, variant="relay", extra_wh=0.0):
    """[(hold h, sized dict or None)] for the three hold targets."""
    return [(h, size(tier, variant, h, extra_wh=extra_wh)) for h in HOLD_TARGETS_H]


def kg_per_hour(rows, key="m"):
    """Marginal kg per hour between successive holds, and the mean over the whole ladder."""
    ok = [(h, r[key] if key == "m" else r["m_pack"]) for h, r in rows if r is not None]
    seg = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(ok, ok[1:])]
    whole = (ok[-1][1] - ok[0][1]) / (ok[-1][0] - ok[0][0]) if len(ok) > 1 else None
    return seg, whole


LADDER = {t: ladder(t) for t in TIERS}
LADDER_MAPPING = {t: ladder(t, "mapping") for t in TIERS}


# ───────────────────────────────────────────────────── 5. ops: the sortie cycle and the fleet
def sortie_cycle(res, hold_h, cooldown, over=None):
    """ops's sortie timeline with the cooler's cool-down in or out, on the mission of a sized
    aircraft: launch-ready to launch-ready, the interval between launches for 24 h cover, the
    aircraft and packs in rotation and the fleet with ops's availability factors. The charge time
    is ops.charge() on THIS pack (pd.PACK patched to the frozen pack)."""
    over = overrides(res["tier"], res["variant"]) if over is None else over
    with pd_state(over, sized=res["sized"]) as P:
        me = P.mission_energy(P.MTOW, P.S_REF, t_station=hold_h, hotel=res["hotel"])
        chg = ops.charge(me["E_use"])
    t_glide = pd.H_AGL_DESIGN / pd.DESCENT_RATE
    tl = [("pre-flight", ops.T_PREFLIGHT_S, True)]
    if cooldown:
        tl.append(("cool-down", ops.T_COOLDOWN_S, True))
    tl += [("launch", ops.T_LAUNCH_S, True), ("climb", me["t_climb"], True), ("station", hold_h * ops.S_PER_H, True),
           ("glide-down", t_glide, True), ("canopy", ops.DESCENT_NOM["t"], True), ("retrieve", ops.T_RETRIEVE_S, True),
           ("post-landing", ops.T_POSTLAND_S, True), ("turnaround", ops.T_TURNAROUND_S, False)]
    t_cycle = sum(t for _n, t, _p in tl)
    t_pack_in = sum(t for _n, t, p in tl if p)
    interval = hold_h * ops.S_PER_H - ops.T_HANDOVER_S
    rot = t_cycle / interval
    pack_cycle = t_pack_in + ops.T_PACK_REST_S + chg["t"] + ops.T_PACK_HANDLE_S
    return dict(t_cycle=t_cycle, interval=interval, rot=rot, fleet=math.ceil(rot / ops.AVAIL_AIRCRAFT),
                sorties_day=ops.H_PER_DAY * ops.S_PER_H / interval, E_sortie=me["E_use"], t_charge=chg["t"],
                t_climb=me["t_climb"], packs=math.ceil(pack_cycle / interval / ops.AVAIL_PACK),
                limited=chg["limited"])


def ops_table():
    out = {}
    for t in TIERS:
        r, m = RELAY[t], MAPPING[t]
        out[t] = dict(relay=sortie_cycle(r, pd.T_ONSTATION_REQ, False), mapping=sortie_cycle(m, pd.T_ONSTATION_REQ, True),
                      nodes=rl.MESH_T[t][0]["nodes"])
        out[t]["ladder"] = [(h, sortie_cycle(x, h, False) if x else None)
                            for h, x in ((h, size(t, "relay", h, freeze=True)) for h in HOLD_TARGETS_H)]
    return out


OPS = ops_table() if HAVE_OPS else {}


# ──────────────────────────────────────────────── 6. the launcher and the shoe
@contextlib.contextmanager
def _ops_isolated(m):
    """ops with the carriage scaled to this mass and its thrust cache emptied (the cache is keyed on
    the field alone and was built on the frozen mapping aircraft), both restored."""
    cache, car = ops._TD_CACHE, ops.CARRIAGE_MASS
    ops._TD_CACHE = {}
    ops.CARRIAGE_MASS = ops.CARRIAGE_MASS_FRAC * m
    try:
        yield
    finally:
        ops._TD_CACHE, ops.CARRIAGE_MASS = cache, car


def _family_need(m, v_exit):
    st = ops.FAMILY_RAIL_L - ops.CARRIAGE_L - ops.brake_length(v_exit)
    d = ops.size_launcher(st, v_exit, *ops.LAUNCH_CORNER, m=m)
    return None if d is None else d["run"]["W_car"]


def launch_row(res, over=None):
    """The launch of a frozen aircraft at the worst field (ops.LAUNCH_CORNER): exit speed, kinetic
    energy, mean and peak rail g, climb gradient at release against pd's gate, the pressure the
    ADOPTED rail needs (against its working pressure), the 26-M family rail's work margin (ops's
    method), the largest mass that rail launches at this exit speed, and the shoe's ultimate load."""
    over = overrides(res["tier"], res["variant"]) if over is None else over
    with pd_state(over, sized=res["sized"]) as P, _ops_isolated(P.MTOW):
        m = P.MTOW
        lc = ops.launch_point(*ops.LAUNCH_CORNER, m=m)
        v = lc["V_exit"]
        p0, run = ops.solve_p0(v, ops.BORE, ops.V_RES, ops.STROKE, *ops.LAUNCH_CORNER, m=m)
        need = _family_need(m, v)
        lo, hi = 0.5 * m, 3.0 * ops.MTOW
        for _ in range(MAX_MASS_ITER):
            mid = 0.5 * (lo + hi)
            nd = _family_need(mid, v)
            if nd is not None and nd <= ops.FAMILY_RAIL_E_J:
                lo = mid
            else:
                hi = mid
        p_shoe = (sd.SF_ULT * pd.CAT_PEAK_TO_MEAN * (lc["a_g"] + math.sin(math.radians(pd.CAT_RAIL_ELEV_DEG))) * m * pd.G0)
        return dict(m=m, V=v, KE=lc["KE"], a_g=lc["a_g"], grad=lc["grad"], n_pk=run["n_pk"], p0=p0,
                    p_frac=p0 / (ops.P_WORK_MAX_BARG * ops.PA_PER_BAR), need=need,
                    margin=(ops.FAMILY_RAIL_E_J / need if need else None), m_max=lo, p_shoe=p_shoe)


def launch_table():
    base = launch_row(dict(sized=pd._SIZED), over={})          # the frozen baseline itself
    return base, {t: launch_row(RELAY[t]) for t in TIERS}


LAUNCH_BASE, LAUNCH = launch_table() if HAVE_OPS else (None, {})


# ──────────────────────────────────────────────────────────────── 7. the price
PACK_LINE_CELL_STEPS = ("incoming", "capacity grading", "7-day rest", "sort into", "cells into", "spot-weld", "copper bridges")
# the pack-line steps whose hours scale with the number of cells (grading, sorting, holders, welds) — ASSUMED classification
PACK_ROWS_BY_CELLS = ("26E-501", "26E-502", "26E-503", "26E-512", "26E-513", "26E-514")   # BOM rows priced per cell / per pack kg — ASSUMED
LAMINATE_AREA_CLASS = (("26E-11", "S"), ("26E-31", "S"), ("26E-21", "pod"), ("26E-511", "pack"))   # parts by drawing prefix: scale with wing/tail area, pod length, pack
TURRET_ROWS_PRICE = ("26E-701",)                       # BOM row removed by mfg's option D
TURRET_ROWS_TRIM = ("26E-903", "26E-904", "26E-613")   # turret window and base heaters, nose crush block "under the turret" — ASSUMED to go
TURRET_ATP_WORDS = ("turret", "EO-to-MWIR")            # ATP lines that test the turret
STARLINK_ATP_WORDS = ("Starlink",)
AREA_BOM_ROWS = ("26E-190",)                           # adhesive + paint: priced per m^2 of surface, scale with S — ASSUMED


def _scale_class(dwg, f):
    for pre, cls in LAMINATE_AREA_CLASS:
        if dwg.startswith(pre):
            return f[cls]
    return 1.0


def _scaled_parts(f):
    return [mfg.Part(p.dwg, p.name, p.mould, p.ply_m2 * _scale_class(p.dwg, f), p.core_m2mm * _scale_class(p.dwg, f),
                     p.bag_m2 * _scale_class(p.dwg, f), p.mass * _scale_class(p.dwg, f), p.per_ac, p.note,
                     core_m2=p.core_m2 * _scale_class(p.dwg, f)) for p in mfg.PARTS]


def _eur_prefix(parts, prefixes):
    lo = sum(mfg.part_material_eur(p)[0] for p in parts if p.dwg.startswith(prefixes))
    hi = sum(mfg.part_material_eur(p)[1] for p in parts if p.dwg.startswith(prefixes))
    return lo, hi


def _factors(fz):
    """Scale factors of a re-sized aircraft against the frozen baseline."""
    f = dict(S=fz["S"] / BASE_S, pod=fz["L_pod"] / BASE_L_POD, pack=fz["pack"]["n"] / BASE_PACK["n"],
             m=fz["MTOW"] / BASE_MTOW)
    f["span"] = math.sqrt(f["S"])
    if HAVE_REC:
        a, b = rec.recovery_mass(fz["MTOW"]), rec.recovery_mass(BASE_MTOW)
        f["cloth"], f["bag"] = a["m_cloth"] / b["m_cloth"], a["m_bag"] / b["m_bag"]
    else:                                              # pragma: no cover
        f["cloth"] = f["bag"] = f["m"]
    return f


def price(tier, fz=None, turret="keep", labour="EU"):
    """First-unit price band (EUR, lo/hi) from mfg's BOM and rate tables.
    turret: 'keep' (mfg's option A/B), 'gimbal_only' (mfg's option D: row 26E-701 out, nothing else)
    or 'all' (the turret's heaters, crush block, assembly hours and test lines out as well).
    fz: a frozen re-sized aircraft to scale the airframe, pack and recovery by; None keeps the baseline
    aircraft. The tier's radio and Starlink are priced as mfg.option_table prices them."""
    f = _factors(fz) if fz else dict(S=1.0, pod=1.0, pack=1.0, m=1.0, span=1.0, cloth=1.0, bag=1.0)
    parts = _scaled_parts(f)
    rows = [dict(r) for r in mfg.BOM]
    removed = set()
    if turret in ("gimbal_only", "all"):
        removed.update(TURRET_ROWS_PRICE)
    if turret == "all":
        removed.update(TURRET_ROWS_TRIM)
    sl = sysm.RADIO_TIERS[tier]["starlink"]
    if not sl:
        removed.add("26E-702")
    d_lo = sysm.RADIO_TIERS[tier]["eur"][0] - sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["eur"][0]
    d_hi = sysm.RADIO_TIERS[tier]["eur"][1] - sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["eur"][1]
    out_rows = []
    for r in rows:
        if r["dwg"] in removed:
            continue
        lo, hi = r["lo"], r["hi"]
        if r["dwg"] == "26E-703":
            lo, hi = lo + d_lo, hi + d_hi
        elif r["dwg"] == "26E-100":
            n = _eur_prefix(parts, ("26E-11",)); o = _eur_prefix(mfg.PARTS, ("26E-11",))
            lo, hi = lo + n[0] - o[0], hi + n[1] - o[1]
        elif r["dwg"] == "26E-200":
            n = _eur_prefix(parts, ("26E-21",)); o = _eur_prefix(mfg.PARTS, ("26E-21",))
            lo, hi = lo + n[0] - o[0], hi + n[1] - o[1]
        elif r["dwg"] == "26E-300":
            n = _eur_prefix(parts, ("26E-31",)); o = _eur_prefix(mfg.PARTS, ("26E-31",))
            lo, hi = lo + n[0] - o[0], hi + n[1] - o[1]
        elif r["dwg"] == "26E-220":
            n = _eur_prefix(parts, ("26E-217",)); o = _eur_prefix(mfg.PARTS, ("26E-217",))
            lo, hi = lo + n[0] - o[0], hi + n[1] - o[1]
        elif r["dwg"] == "26E-511":
            n = _eur_prefix(parts, ("26E-511",)); o = _eur_prefix(mfg.PARTS, ("26E-511",))
            lo, hi = lo + n[0] - o[0], hi + n[1] - o[1]
        elif r["dwg"] in AREA_BOM_ROWS:
            lo, hi = lo * f["S"], hi * f["S"]
        elif r["dwg"] in PACK_ROWS_BY_CELLS:
            lo, hi = lo * f["pack"], hi * f["pack"]
        elif r["dwg"] == "26E-600":
            lo, hi = lo * f["cloth"], hi * f["cloth"]
        elif r["dwg"] == "26E-612":
            lo, hi = lo * f["bag"], hi * f["bag"]
        out_rows.append(dict(r, lo=lo, hi=hi))
    bought = {g: (sum(r["lo"] for r in out_rows if r["grp"] == g), sum(r["hi"] for r in out_rows if r["grp"] == g))
              for g in mfg.GROUPS}
    # labour hours by group, mfg's method (labour_by_group), on the scaled parts and rows
    hrs = {g: 0.0 for g in mfg.GROUPS}
    for p in parts:
        g = "pack" if p.dwg.startswith("26E-5") else "propulsion" if p.dwg.startswith("26E-4") else "airframe"
        hrs[g] += mfg.part_hours(p)["total"]
    left_pay = sum(1 for r in out_rows if r["grp"] == "payload") / sum(1 for r in mfg.BOM if r["grp"] == "payload")
    left_env = sum(1 for r in out_rows if r["grp"] == "env kit") / sum(1 for r in mfg.BOM if r["grp"] == "env kit")
    for nm, hh in mfg.ASSY_ROWS:
        g = next(v for k, v in mfg.ASSY_GROUP.items() if nm.startswith(k))
        if nm.startswith("wing close-out") or nm.startswith("paint"):
            hh *= f["S"]
        elif nm.startswith("pod:"):
            hh *= f["pod"]
        elif nm.startswith("harness"):
            hh *= f["span"]
        elif nm.startswith("payload") and turret == "all":
            hh *= left_pay
        elif nm.startswith("heater kit") and turret == "all":
            hh *= left_env
        hrs[g] += hh
    hrs["pack"] += sum(r[1] * (f["pack"] if r[0].startswith(PACK_LINE_CELL_STEPS) else 1.0) for r in mfg.PACK_LINE)
    atp_lines = len(mfg.ATP)
    if turret == "all":
        atp_lines -= sum(1 for a in mfg.ATP if any(w in a["item"] for w in TURRET_ATP_WORDS))
    if not sl and turret == "all":
        atp_lines -= sum(1 for a in mfg.ATP if any(w in a["item"] for w in STARLINK_ATP_WORDS))
    h_atp = atp_lines * mfg.ATP_H_PER_LINE
    rate = mfg.LABOUR_EUR_H if labour == "EU" else mfg.LABOUR_UA_EUR_H
    h_tot = sum(hrs.values()) + h_atp
    lo = sum(b[0] for b in bought.values()) + h_tot * rate[0]
    hi = sum(b[1] for b in bought.values()) + h_tot * rate[1]
    return dict(lo=lo, hi=hi, hours=h_tot, bought=bought, group_hours=hrs, h_atp=h_atp,
                bought_lo=sum(b[0] for b in bought.values()), bought_hi=sum(b[1] for b in bought.values()), factors=f)


def price_table():
    """Per tier: the baseline airframe as mfg prices it (option A), mfg's option D (upper bound), the
    option D re-priced on the re-sized airframe (UA labour), the same at EU labour, and the
    decomposition of the baseline price."""
    out = {}
    for t in TIERS:
        fz = RELAY[t]["fz"]
        A = price(t, None, "keep", "EU")
        D_mfg = price(t, None, "gimbal_only", "UA")
        D_trim = price(t, None, "all", "UA")
        D_trim_eu = price(t, None, "all", "EU")
        D_re = price(t, fz, "all", "UA")
        D_re_eu = price(t, fz, "all", "EU")
        out[t] = dict(A=A, D_mfg=D_mfg, D_trim=D_trim, D_trim_eu=D_trim_eu, D_re=D_re, D_re_eu=D_re_eu, mfg_D=mfg.OPTIONS[t]["D"],
                      mfg_A=mfg.OPTIONS[t]["A"])
    return out


PRICE = price_table() if HAVE_MFG else {}
TURRET_EUR = mfg.GIMBAL_EUR if HAVE_MFG else None       # (lo, hi) EUR, the 26E-701 row


def sorties_per_station_day(hold_h):
    """Sorties to hold one station for 24 h with ops's handover overlap (mfg's 18 at 1.5 h)."""
    return ops.H_PER_DAY * ops.S_PER_H / (hold_h * ops.S_PER_H - ops.T_HANDOVER_S)


def attrition(unit, loss, hold_h=None):
    """EUR lost per station-day: sorties x loss rate x unit price (mfg's own function at 1.5 h)."""
    hold_h = pd.T_ONSTATION_REQ if hold_h is None else hold_h
    return sorties_per_station_day(hold_h) * loss * unit


# ─────────────────────────────────────────────────────────────────── report
def _hdr(t):
    print()
    print("=" * LISTING_W)
    print(t)
    print("=" * LISTING_W)


def _wrap(t):
    print(sysm._wrap(t, width=LISTING_W))


def _band(x, y):
    return f"{x/1e3:.1f}-{y/1e3:.1f}k"


def _fmt_none(x, f="{:.1f}"):
    return "no fixed point" if x is None else f.format(x)


def report():
    print("FISCHER 26E — THE RELAY-ONLY AIRFRAME: no turret, no cryocooler, re-sized per radio tier")
    _wrap(f"baseline: the frozen mapping aircraft {BASE_MTOW:.2f} kg, {BASE_S:.2f} m^2, 12S{BASE_PACK['P']}P "
          f"({BASE_PACK['n']} cells, {BASE_PACK['E_usable']:,.0f} Wh usable), {rl.HOTEL_MAPPING_W:.1f} W hotel on station, "
          f"{BASE_T_AVAIL_H:.3f} h on station against the {pd.T_ONSTATION_REQ:.1f} h requirement "
          f"(design {pd.T_ONSTATION_DESIGN:.3f} h)")

    _hdr("1. WHAT LEAVES AND WHAT STAYS (relay's relay-only hotel already drops the camera loads)")
    base_rows = dict(BASE_ROWS)
    rows = [
        (TURRET_ROW, base_rows[TURRET_ROW], "LEAVES",
         "the cooled-MWIR / EO turret (isr N6 build-up); its drag leaves with it (exposed ball area to zero)"),
        ("cryocooler, steady", None, "LEAVES", f"{CRYO_W:.0f} W (pd.HOTEL_ITEMS); mass is inside the turret row"
         + (f" (isr's cooled core with its cooler: {CORE_COOLER_KG:.2f} kg)" if CORE_COOLER_KG else "")),
        ("gimbal electronics + stabilisation motors", None, "LEAVE", f"{GIMBAL_ELEC_W + GIMBAL_MOTOR_W:.0f} W (pd.HOTEL_ITEMS)"),
        ("heaters (pitot, pack film, gimbal)", pd.HEATER_MASS, "TRIMMED",
         f"env's turret window heater and base film go ({TURRET_HEATER_KG:.3f} kg): row {HEATER_KG_RELAY:.3f} kg"),
        ("Starlink Mini + mount + DC/DC", pd.STARLINK_MASS + pd.STARLINK_MOUNT_MASS + pd.STARLINK_DCDC_MASS,
         "B1, B8, B+ stay", "the tiers that backhaul (sys.RADIO_TIERS 'starlink'); LEAVES on Tier A (mass, drag, hotel)"),
        ("mast gimbals (2)", pd.MAST_GIMBAL_N * pd.MAST_GIMBAL_MASS, "STAY", "the relay antennas and receive suite ride in them"),
        ("dorsal dome mast", pd.DOME_MAST_MASS, "STAY", "as in the baseline: no basis to drop an EW-capable mast"),
        ("avionics (Jetson Orin Nano Super, FC, ID set)", pd.AVIONICS_MASS, "STAY",
         "Jetson at 15 W runs the mesh manager; the tier's MANET radio is added to this row (tray)"),
        ("recovery, harness, servos, shoe", None, "STAY", "layer-1 rows as they are; recovery scales with MTOW (REC_FRAC); "
         "the airbag and nose crush block built for the proud ball are NOT credited"),
    ]
    for n, kg, what, why in rows:
        k = f"{kg:7.3f} kg" if kg is not None else "     -    "
        _wrap(f"  {n:50s} {k} {what}: {why}")
    for t in TIERS:
        r = sysm.RADIO_TIERS[t]
        print(f"  tier {TIER_LABEL[t]:8s} radio {r['mass_kg']*1000:5.0f} g, {r['dc_w']:4.0f} W; hotel {rl.OVERLAY[t]['hotel']:5.1f} W mapping "
              f"-> {rl.RELAY_ONLY_T[t]:5.1f} W relay-only ({rl.OVERLAY[t]['hotel'] - rl.RELAY_ONLY_T[t]:.1f} W less)")

    _hdr(f"2. THE RE-CONVERGED AIRCRAFT AT {pd.T_ONSTATION_REQ:g} h (pd.size_design, then pd sections 8-10 re-run on it)")
    _wrap(f"Requirement {pd.T_ONSTATION_REQ:.1f} h on station at {pd.H_AGL_DESIGN:,.0f} m AGL, pack sized for "
          f"{pd.T_ONSTATION_DESIGN:.3f} h as in layer 1. 'converged' is the continuous fixed point; 'frozen' is what "
          f"would be built (wing to the next {0.05:.2f} m^2, whole pack strings, pack station on the 5 mm grid). "
          f"Wing area at the launcher-bounded wing loading {pd.WS_DESIGN:.2f} kg/m^2, aspect ratio {pd.AR:.0f}.")
    print(f"  {'':14s} {'conv MTOW':>9s} {'frozen':>8s} {'S':>6s} {'span':>6s} {'pack':>8s} {'cells':>5s} {'usable':>7s} "
          f"{'pack kg':>7s} {'on stn':>7s} {'hotel':>6s}")
    print(f"  {'':14s} {'(kg)':>9s} {'(kg)':>8s} {'(m^2)':>6s} {'(m)':>6s} {'':>8s} {'':>5s} {'(Wh)':>7s} "
          f"{'(kg)':>7s} {'(h)':>7s} {'(W)':>6s}")
    print(f"  {'baseline':14s} {pd._SIZED['m']:9.2f} {BASE_MTOW:8.2f} {BASE_S:6.2f} {BASE_B:6.2f} "
          f"{'12S%dP' % BASE_PACK['P']:>8s} {BASE_PACK['n']:5d} {BASE_PACK['E_usable']:7,.0f} {BASE_PACK['m_pack']:7.2f} "
          f"{BASE_T_AVAIL_H:7.3f} {rl.HOTEL_MAPPING_W:6.1f}")
    for t in TIERS:
        for v, lab in (("mapping", "map"), ("relay", "relay")):
            x = PRIMARY[t][v]
            fz = x["fz"]
            print(f"  {TIER_LABEL[t] + ' ' + lab:14s} {x['m']:9.2f} {fz['MTOW']:8.2f} {fz['S']:6.2f} {fz['b']:6.2f} "
                  f"{'12S%dP' % fz['pack']['P']:>8s} {fz['pack']['n']:5d} {fz['pack']['E_usable']:7,.0f} "
                  f"{fz['pack']['m_pack']:7.2f} {fz['t_avail']:7.3f} {x['hotel']:6.1f}")
    _wrap("  map = the baseline airframe re-converged at the tier's own hotel and radio (the fair comparison). Frozen "
          "relay-only against the frozen baseline:")
    for t in TIERS:
        fz = RELAY[t]["fz"]
        print(f"    {TIER_LABEL[t]:8s} {fz['MTOW'] - BASE_MTOW:+7.2f} kg ({fz['MTOW']/BASE_MTOW - 1:+.1%}), wing "
              f"{fz['S'] - BASE_S:+.2f} m^2, cells {fz['pack']['n'] - BASE_PACK['n']:+d}, usable "
              f"{fz['pack']['E_usable'] - BASE_PACK['E_usable']:+,.0f} Wh, climb {fz['mission']['t_climb']/60:.1f} min")

    _hdr("2a. SENSITIVITY: REC'S OWN RECOVERY BUILD")
    if REC_EXACT:
        _wrap("Sensitivity, rec's own recovery build in place of pd's fraction of MTOW (UPSTREAM FINDING 1): relay-only "
              "converged MTOW " + ", ".join(f"{TIER_LABEL[t]} {REC_EXACT[t]['m']:.2f} ({REC_EXACT[t]['m'] - RELAY[t]['m']:+.2f}) kg"
                                            for t in TIERS) + ".")

    _hdr(f"3. WHAT THE TURRET AND THE CRYOCOOLER ACCOUNT FOR (converged, {pd.T_ONSTATION_REQ:g} h, per tier)")
    print(f"  {'':8s} {'mapping':>8s} {'turret out':>10s} {'relay-only':>10s} | {'hardware+':>9s} {'camera W+':>9s} {'total':>7s} "
          f"{'share':>6s}")
    print(f"  {'':8s} {'(kg)':>8s} {'camera on':>10s} {'(kg)':>10s} | {'snowball':>9s} {'snowball':>9s} {'(kg)':>7s} {'':>6s}")
    for t in TIERS:
        a, b, c = PRIMARY[t]["mapping"]["m"], PRIMARY[t]["turret_out"]["m"], PRIMARY[t]["relay"]["m"]
        print(f"  {TIER_LABEL[t]:8s} {a:8.2f} {b:10.2f} {c:10.2f} | {a - b:9.2f} {b - c:9.2f} {a - c:7.2f} {(a - c) / a:6.1%}")
    for t in TIERS:
        a = PRIMARY[t]["mapping"]["m"]
        _wrap(f"  {TIER_LABEL[t]:8s} hardware step in two: the turret's mass alone {a - SPLIT[t]['turret_mass']['m']:5.2f} kg, "
              f"its drag alone {a - SPLIT[t]['turret_drag']['m']:5.2f} kg (together {a - PRIMARY[t]['turret_out']['m']:5.2f}); "
              f"(the turret adds {pd.CD_TURRET * math.pi * (pd.GIMBAL_D / 2) ** 2 * pd.GIMBAL_EXPOSED / PRIMARY[t]['mapping']['S']:.4f} "
              f"to CD0 on the {PRIMARY[t]['mapping']['S']:.2f} m^2 wing)")
    _wrap(f"The turret row is {TURRET_KG:.2f} kg ({TURRET_KG / BASE_MTOW:.1%} of the frozen baseline) and its drag is "
          f"removed; the camera path draws {CRYO_W + GIMBAL_ELEC_W + GIMBAL_MOTOR_W:.0f} W at the loads "
          f"({CRYO_W:.0f} W cryocooler, {GIMBAL_ELEC_W + GIMBAL_MOTOR_W:.0f} W gimbal) before conversion. 'hardware + snowball' re-sizes "
          f"with the turret mass and drag gone and the hotel kept; 'camera W + snowball' then takes the camera power out. The "
          f"two together are what the turret and cryocooler cost the mapping aircraft at the same station time. The cryocooler is "
          f"{CRYO_W / (CRYO_W + GIMBAL_ELEC_W + GIMBAL_MOTOR_W):.0%} of the camera power (so about that share of the second step) and "
          f"its mass is inside the turret row ("
          + (f"isr's cooled core with its cooler is {CORE_COOLER_KG:.2f} kg, {CORE_COOLER_KG / TURRET_KG:.0%} of it" if CORE_COOLER_KG else "not separable here")
          + ").")
    print("  frozen weight statement (kg), baseline against each relay-only tier:")
    print(f"    {'row':40s} {'base':>7s}" + "".join(f"{TIER_LABEL[t]:>9s}" for t in TIERS))
    for i, (n, kg) in enumerate(BASE_ROWS):
        print(f"    {n[:40]:40s} {kg:7.2f}" + "".join(f"{RELAY[t]['fz']['rows'][i][1]:9.2f}" for t in TIERS))
    print(f"    {'MTOW':40s} {BASE_MTOW:7.2f}" + "".join(f"{RELAY[t]['fz']['MTOW']:9.2f}" for t in TIERS))

    _hdr("4. THE SAME AIRFRAME, TURRET TAKEN OUT: ENDURANCE AND BALANCE")
    _wrap(f"The frozen baseline (wing {BASE_S:.2f} m^2, 12S{BASE_PACK['P']}P) with the turret row, its drag and its heaters "
          f"removed, the tier's hotel and radio fitted, nothing else changed. Station time is pd.endurance_at at "
          f"{pd.FIELD_ELEV_DESIGN:,.0f} m on a standard day, against {rl.T_MESH_ONLY_T['B1']:.2f} h (B) that `relay` gets "
          f"with the turret still aboard and only the camera off.")
    print(f"  {'':8s} {'mass':>7s} {'on stn':>7s} {'turret on':>9s} {'CG':>7s} {'SM aft':>7s} "
          f"{'pack to':>8s} {'move':>6s} {'ballast':>8s} {'to gate':>8s}")
    print(f"  {'':8s} {'(kg)':>7s} {'(h)':>7s} {'(h)':>9s} {'(MAC)':>7s} {'(MAC)':>7s} "
          f"{'(m)':>8s} {'(mm)':>6s} {'(kg)':>8s} {'(kg)':>8s}")
    for t in TIERS:
        s = SAME[t]
        print(f"  {TIER_LABEL[t]:8s} {s['m']:7.2f} {s['t_av']:7.3f} {rl.T_MESH_ONLY_T[t]:9.3f} "
              f"{s['cg']:7.3f} {s['sm']:7.3f} {s['x_close']:8.3f} {1000*s['shift']:6.0f} "
              f"{s['ballast']:8.2f} {s['ballast_gate']:8.2f}")
    _wrap(f"  (gate {SAME['A']['gate']:.2f} MAC, design margin {SAME['A']['margin']:.2f} MAC; 'ballast' restores the design "
          f"margin, 'to gate' only the gate)")
    s = SAME["B1"]
    sh = [1000 * SAME[t]["shift"] for t in TIERS]
    bl = [SAME[t]["ballast"] for t in TIERS]
    bg = [SAME[t]["ballast_gate"] for t in TIERS]
    _wrap(f"Baseline: static margin {s['sm_base']:+.3f} MAC with the pack at {BASE_X_PACK:.3f} m. Without the turret "
          f"(the {TURRET_KG:.2f} kg ball at {pd.X_GIMBAL:.2f} m, the most forward mass) the CG moves aft by "
          f"{s['cg_dmac']:+.3f} MAC and the margin on the most-aft fit falls to {SAME['A']['sm']:+.3f} (A), {SAME['B1']['sm']:+.3f} (B), "
          f"{SAME['Bp']['sm']:+.3f} (B+) against the {s['gate']:.2f} gate: it is BEYOND THE AFT GATE on every tier. Two ways "
          f"back to the {s['margin']:.2f} design margin: move the pack forward {min(sh):.0f}-{max(sh):.0f} mm (by tier), "
          f"which the freed nose allows (the most-forward station is "
          f"{s['x_min']:.3f} m, {NOSE_FREED_FRAC:.0%} of the ball's {pd.GIMBAL_D*1000:.0f} mm ASSUMED usable, against the "
          f"{pd.X_PACK_MIN:.2f} m of loft's turret well), at no mass; or leave the pack and carry "
          f"{min(bl):.2f}-{max(bl):.2f} kg at the nose ({pd.X_BALLAST:.2f} m), which costs "
          f"{SAME['B1']['t_av'] - SAME['B1']['t_ballast']:.3f} h of station time on B. Even to the bare gate it takes "
          f"{min(bg):.2f}-{max(bg):.2f} kg. Pack relocation is the answer; ballast is the "
          f"fallback if loft finds the nose cannot take the pack.")
    print("  re-sized, frozen: pack station against the forward limit with the turret well gone")
    for t in TIERS:
        fz = RELAY[t]["fz"]
        _wrap(f"    {TIER_LABEL[t]:8s} pack at {fz['x_pack']:.3f} m (baseline {BASE_X_PACK:.3f}), limit {fz['x_pack_min']:.3f} m, "
              f"slack {1000*(fz['x_pack'] - fz['x_pack_min']):.0f} mm, SM aft {fz['sm']:+.3f} MAC, "
              f"CG {fz['cg'][0]:.3f}-{fz['cg'][1]:.3f} MAC, ballast 0 kg, pack block {fz['L_block']:.2f} m in a "
              f"{fz['pod_bay']:.2f} m bay {'fits' if fz['fits'] else 'DOES NOT FIT'}")

    _hdr("5. HOLD TIME: AIRCRAFT AND PACK FOR " + ", ".join(f"{h:g}" for h in HOLD_TARGETS_H) + " h ON STATION (converged, pd's books)")
    print(f"  {'':8s} {'hold':>5s} {'MTOW':>8s} {'S':>6s} {'pack':>8s} {'cells':>5s} {'usable':>7s} {'pack kg':>7s} "
          f"{'kg/h MTOW':>9s} {'kg/h pack':>9s}")
    for t in TIERS:
        seg, whole = kg_per_hour(LADDER[t])
        segp, wholep = kg_per_hour(LADDER[t], "pack")
        for i, (h, x) in enumerate(LADDER[t]):
            if x is None:
                print(f"  {TIER_LABEL[t]:8s} {h:5.1f}  no fixed point")
                continue
            k = f"{seg[i - 1]:9.1f}" if i > 0 and i - 1 < len(seg) else f"{'':9s}"
            kp = f"{segp[i - 1]:9.1f}" if i > 0 and i - 1 < len(segp) else f"{'':9s}"
            print(f"  {TIER_LABEL[t]:8s} {h:5.1f} {x['m']:8.2f} {x['S']:6.2f} {'12S%dP' % x['pack']['P']:>8s} {x['pack']['n']:5d} "
                  f"{x['pack']['E_usable']:7,.0f} {x['m_pack']:7.2f} {k} {kp}")
    for t in TIERS:
        seg, whole = kg_per_hour(LADDER[t])
        segm, wholem = kg_per_hour(LADDER_MAPPING[t])
        _wrap(f"  {TIER_LABEL[t]:8s} kg per hour: relay-only {seg[0]:.1f} ({HOLD_TARGETS_H[0]:g} to {HOLD_TARGETS_H[1]:g} h), "
              f"{seg[1]:.1f} ({HOLD_TARGETS_H[1]:g} to {HOLD_TARGETS_H[2]:g} h), {whole:.1f} mean; "
              f"mapping aircraft {segm[0]:.1f} / {segm[1]:.1f} / {wholem:.1f} (relay's published {rl.KG_PER_STATION_H:.1f} at the baseline)")
    _wrap("The kg per hour rises with the hold: every kilogram of pack is carried by a wing, tail and recovery that grow "
          "with it, and the climb takes a growing share of the pack. The relay-only aircraft buys an hour for less than the mapping "
          "aircraft because it carries neither the camera's power nor the turret's drag.")
    for t in TIERS:
        hs = ", ".join(f"{h:.1f} h {x['m']:.1f} kg" if x else f"{h:.1f} h no fixed point" for h, x in LADDER[t])
        print(f"  {TIER_LABEL[t]:8s} {hs}")

    if HAVE_OPS:
        _hdr("6. OPS: SORTIE CYCLE AND FLEET PER STATION AND PER 100 km FRONT (ops constants, no cool-down)")
        _wrap(f"The cool-down ({ops.T_COOLDOWN_S/60:.0f} min on the umbilical) goes with the cryocooler. Cycle = pre-flight, launch, "
              f"climb, station, glide-down, canopy, retrieval, post-landing, turnaround; the interval between launches for "
              f"24 h cover is the hold less the {ops.T_HANDOVER_S/60:.0f} min handover; availability {ops.AVAIL_AIRCRAFT:.0%} "
              f"(aircraft) and {ops.AVAIL_PACK:.0%} (packs).")
        print(f"  {'':8s} {'cycle':>7s} {'climb':>6s} {'interval':>8s} {'in rot.':>7s} {'fleet':>5s} {'packs':>5s} "
              f"{'charge':>7s} {'E/sortie':>8s} {'nodes':>6s} {'aircraft':>8s}")
        print(f"  {'':8s} {'(min)':>7s} {'(min)':>6s} {'(min)':>8s} {'':>7s} {'/stn':>5s} {'':>5s} {'(min)':>7s} {'(Wh)':>8s} "
              f"{'/100 km':>6s} {'/100 km':>8s}")
        b = ops.T_AC_CYCLE_S
        print(f"  {'baseline':8s} {b/60:7.1f} {pd.MISSION['t_climb']/60:6.1f} {ops.T_INTERVAL_S/60:8.1f} "
              f"{ops.N_AC_ROTATION:7.2f} {ops.N_AC_FLEET:5d} {ops.N_PACKS:5d} {ops.CHG['t']/60:7.1f} {ops.E_SORTIE_WH:8.0f}")
        for t in TIERS:
            for k, lab in (("mapping", "map"), ("relay", "relay")):
                o = OPS[t][k]
                nd = OPS[t]["nodes"]
                print(f"  {TIER_LABEL[t] + ' ' + lab:8s} {o['t_cycle']/60:7.1f} {o['t_climb']/60:6.1f} {o['interval']/60:8.1f} "
                      f"{o['rot']:7.2f} {o['fleet']:5d} {o['packs']:5d} {o['t_charge']/60:7.1f} {o['E_sortie']:8.0f} "
                      f"{nd:6d} {nd * o['fleet']:8d}")
        _wrap("Longer holds (relay-only, each on its own re-sized aircraft):")
        for t in TIERS:
            _wrap("   " + f"{TIER_LABEL[t]:8s} " + "; ".join(
                f"{h:.1f} h: {o['sorties_day']:.1f} sorties/day, {o['fleet']} per station, {o['packs']} packs, {x_m(h, t):.1f} kg"
                for h, o in OPS[t]["ladder"] if o))

        _hdr("7. LAUNCHER AND SHOE: LAUNCH MASS AGAINST THE RAIL (worst field %.0f m, ISA+%.0f K)" % ops.LAUNCH_CORNER)
        print(f"  {'':10s} {'mass':>7s} {'V exit':>7s} {'KE':>7s} {'mean g':>6s} {'peak g':>6s} {'climb':>6s} {'adopted':>8s} "
              f"{'26-M rail':>9s} {'max mass':>8s} {'shoe ult':>8s}")
        print(f"  {'':10s} {'(kg)':>7s} {'(m/s)':>7s} {'(kJ)':>7s} {'(g)':>6s} {'(g)':>6s} {'grad':>6s} {'p / pmax':>8s} "
              f"{'E / need':>9s} {'(kg)':>8s} {'(kN)':>8s}")
        for lab, L in [("baseline", LAUNCH_BASE)] + [(TIER_LABEL[t], LAUNCH[t]) for t in TIERS]:
            print(f"  {lab:10s} {L['m']:7.2f} {L['V']:7.2f} {L['KE']/1e3:7.2f} {L['a_g']:6.2f} {L['n_pk']:6.2f} {L['grad']:6.3f} "
                  f"{L['p_frac']:8.2f} {_fmt_none(L['margin'], '{:.2f}'):>9s} {L['m_max']:8.1f} {L['p_shoe']/1e3:8.2f}")
        _wrap(f"The wing loading rule fixes the exit speed, so the launch energy and the shoe load scale with the mass and the "
              f"relay-only aircraft needs {LAUNCH['B1']['KE'] / LAUNCH_BASE['KE']:.0%} (B) of the baseline's. The 26-M family "
              f"rail ({ops.FAMILY_RAIL_E_J/1e3:.1f} kJ, CITED) is short of the baseline at the corner "
              f"({_fmt_none(LAUNCH_BASE['margin'], '{:.2f}')} of the work needed, ops 1b) and has "
              f"{_fmt_none(LAUNCH['B1']['margin'], '{:.2f}')} of it for the relay-only B airframe; the largest aircraft it launches at "
              f"this exit speed is {LAUNCH['B1']['m_max']:.1f} kg. Every relay-only tier is under the adopted rail's working "
              f"pressure; the peak rail g is unchanged ({LAUNCH['B1']['n_pk']:.1f} g against {pd.CAT_G_MAX:.0f} g) because the exit speed is "
              f"the wing loading rule's, so taking the turret out does not relax the g limit. The shoe, "
              f"its bolts and the pack retention see {LAUNCH['B1']['p_shoe'] / LAUNCH_BASE['p_shoe']:.0%} of the baseline's load.")

    if HAVE_MFG:
        _hdr("8. PRICE: OPTION D RE-PRICED ON THE LIGHTER AIRFRAME (first unit, EUR, mfg's rates)")
        _wrap("Airframe parts scale by area (wing and tail by the wing area, pod by its length, the pack enclosure by the "
              "cell count) through mfg.Part, mfg.part_material_eur and mfg.part_hours, so the bag, mould-prep and "
              "inspection terms stay as mfg has them. Pack rows follow the cell count; canopy and airbag follow rec's own "
              "mass build; the turret row, its heaters, the nose crush block, the turret's share of the payload and heater "
              "assembly hours and its three ATP lines leave. Labour at Ukrainian shop rates as in mfg option D. Propulsion, "
              "avionics, servos, harness and fixed fittings keep mfg's figures (ASSUMED: conservative).")
        print(f"  {'':8s} {'A (EU lab.)':>16s} {'mfg D (bound)':>16s} {'D, trimmed':>16s} {'D re-sized':>16s} {'saving':>14s}")
        for t in TIERS:
            p = PRICE[t]
            print(f"  {TIER_LABEL[t]:8s} {_band(p['A']['lo'], p['A']['hi']):>16s} {_band(p['mfg_D'][0], p['mfg_D'][1]):>16s} "
                  f"{_band(p['D_trim']['lo'], p['D_trim']['hi']):>16s} {_band(p['D_re']['lo'], p['D_re']['hi']):>16s} "
                  f"{_band(p['mfg_D'][0] - p['D_re']['lo'], p['mfg_D'][1] - p['D_re']['hi']):>14s}")
        _wrap("  A is the baseline mapping aircraft at the tier (mfg option A, EU labour); 'saving' is mfg D less re-sized D. "
              "D re-sized at EU labour, for the like-for-like against A: " +
              ", ".join(f"{TIER_LABEL[t]} {_band(PRICE[t]['D_re_eu']['lo'], PRICE[t]['D_re_eu']['hi'])}" for t in TIERS))
        p = PRICE["B1"]
        a_lo, a_hi = p["A"]["lo"], p["A"]["hi"]
        tl, th = TURRET_EUR
        _wrap(f"What the turret and cryocooler account for at the baseline (B): the 26E-701 row is EUR {tl:,.0f}-{th:,.0f}, "
              f"{tl / a_lo:.0%}-{th / a_hi:.0%} of the {_band(a_lo, a_hi)} unit (the cooler is inside the turret price); with "
              f"its heaters, crush block and its share of assembly and test hours the turret path is "
              f"{1 - p['D_trim_eu']['lo'] / a_lo:.0%}-{1 - p['D_trim_eu']['hi'] / a_hi:.0%} of the unit. At the same (EU) labour the "
              f"re-sized relay-only airframe costs {_band(p['D_re_eu']['lo'], p['D_re_eu']['hi'])} against {_band(a_lo, a_hi)} "
              f"({1 - p['D_re_eu']['lo'] / a_lo:.0%}-{1 - p['D_re_eu']['hi'] / a_hi:.0%} less); the lighter airframe, pack and "
              f"recovery (the re-sizing) account for {_band(p['D_trim_eu']['lo'] - p['D_re_eu']['lo'], p['D_trim_eu']['hi'] - p['D_re_eu']['hi'])} "
              f"of that. By mass the turret row is {TURRET_KG / BASE_MTOW:.1%} of the frozen baseline; the whole camera path "
              f"(turret, cryocooler and gimbal power, and the snowball) is "
              f"{(PRIMARY['B1']['mapping']['m'] - PRIMARY['B1']['relay']['m']) / PRIMARY['B1']['mapping']['m']:.0%} "
              f"of the mapping aircraft at the same tier.")

        _hdr("9. ATTRITION PER STATION-DAY (EUR; %.0f sorties x loss rate x unit price at %.1f h)"
             % (ops.SORTIES_PER_DAY, pd.T_ONSTATION_REQ))
        print(f"  {'':20s}" + "".join(f"{'loss %.0f%%' % (100 * lr):>16s}" for lr in mfg.LOSS_RATES))
        for t in TIERS:
            p = PRICE[t]
            for lab, lo, hi in (("map (A)", p["A"]["lo"], p["A"]["hi"]), ("D bound", p["mfg_D"][0], p["mfg_D"][1]),
                                ("D re-sized", p["D_re"]["lo"], p["D_re"]["hi"])):
                print(f"  {TIER_LABEL[t] + ' ' + lab:20s}" + "".join(
                    f"{'%.0f-%.0f' % (attrition(lo, lr), attrition(hi, lr)):>16s}" for lr in mfg.LOSS_RATES))
        _wrap(f"At 1.5 h a station-day takes {ops.SORTIES_PER_DAY:.0f} sorties; at 2 h {sorties_per_station_day(2.0):.1f}; at 3 h "
              f"{sorties_per_station_day(3.0):.1f}, so a longer hold lowers the daily attrition for the same loss rate per "
              f"sortie while the aircraft gets heavier and dearer (the loss rate per sortie is the operator's, handover 8). "
              f"At the middle loss rate ({mfg.LOSS_RATES[1]:.0%}) a Tier A relay-only unit costs EUR "
              f"{attrition(PRICE['A']['D_re']['lo'], mfg.LOSS_RATES[1]):,.0f}-{attrition(PRICE['A']['D_re']['hi'], mfg.LOSS_RATES[1]):,.0f} "
              f"per station-day (Ukrainian labour, as mfg's option D) against EUR "
              f"{attrition(PRICE['A']['mfg_A'][0], mfg.LOSS_RATES[1]):,.0f}-{attrition(PRICE['A']['mfg_A'][1], mfg.LOSS_RATES[1]):,.0f} "
              f"for the mapping aircraft (EU labour, option A); at the same labour the relay-only unit is "
              f"{attrition(PRICE['A']['D_re_eu']['lo'], mfg.LOSS_RATES[1]):,.0f}-{attrition(PRICE['A']['D_re_eu']['hi'], mfg.LOSS_RATES[1]):,.0f}.")

    _hdr("10. WHAT DOES NOT CLOSE, AND UPSTREAM FINDINGS")
    for line in findings():
        _wrap("  - " + line)


def x_m(h, t):
    x = size(t, "relay", h)
    return x["m"]


def findings():
    out = []
    if HAVE_REC:
        a, b = rec.recovery_mass(RELAY['B1']['m'])["m"], pd.REC_FRAC * RELAY['B1']['m']
        out.append(f"UPSTREAM FINDING 1 (pd.REC_FRAC): the recovery row is a fixed fraction of MTOW. rec's own build at the "
                   f"relay-only B mass is {a:.2f} kg against pd's {b:.2f} kg ({a - b:+.2f} kg): the fixed items (sequencer, "
                   f"cutters, hatch) do not scale. The smaller aircraft is slightly optimistic on this row; the sensitivity is "
                   f"in 2a. At the baseline mass the two agree ({rec.recovery_mass(BASE_MTOW)['m']:.2f} against "
                   f"{pd.REC_FRAC * BASE_MTOW:.2f} kg).")
    out.append("The wing keeps lam's areal density (pd.WING_KG_M2): the spar on a smaller, lighter aircraft at the same "
               "wing loading carries less root moment, so the wing is conservatively heavy here. R-RO-2 re-runs lam.")
    for t in TIERS:
        x = LADDER[t][-1][1]
        if x is None:
            out.append(f"Tier {TIER_LABEL[t]}: no fixed point at {HOLD_TARGETS_H[-1]:.0f} h.")
    if HAVE_OPS and LAUNCH_BASE["margin"] is not None and LAUNCH_BASE["margin"] < 1.0:
        out.append(f"The 26-M rail cannot launch the mapping aircraft at the corner (work margin {LAUNCH_BASE['margin']:.2f}, "
                   f"ops 1b); it can launch the relay-only aircraft ({LAUNCH['B1']['margin']:.2f}, up to {LAUNCH['B1']['m_max']:.0f} kg): "
                   f"a relay-only variant removes the family launcher as a constraint.")
    sm_gate = [t for t in TIERS if SAME[t]["sm"] < SAME[t]["gate"]]
    out.append(f"The turret cannot simply be unbolted from the frozen mapping airframe: the CG goes aft of the gate on "
               f"{len(sm_gate)} of {len(TIERS)} tiers (4). Re-sizing re-solves the pack station (4, last block).")
    out.append("The descent is pd's own glide-down from the polar (rev 6, pd.descent_glide), re-derived for each sized "
               "aircraft inside pd.size_design; no SITL energy book is added on top (rev 5's +112 Wh is gone upstream).")
    out.append("Tier A: the 8 W radio draw is ASSUMED on analogues, not printed by Microhard (sys.RADIO_TIERS; bench-log it, R-RELAY-9), and with no Starlink the chain carries "
               "telemetry, not mapping (relay 3.8): this airframe is the cheap mesh node, not a mapper.")
    out.append("mfg prices the pod row on the parts prefix 26E-21, which includes the keel (26E-217) that row 26E-220 also "
               "prices (EUR 20-35, about 0.03% of the unit): carried as is, so the identity with mfg holds.")
    return out


_LIGHTER = (min(1 - RELAY[t]["fz"]["MTOW"] / BASE_MTOW for t in TIERS), max(1 - RELAY[t]["fz"]["MTOW"] / BASE_MTOW for t in TIERS))
REQUIREMENTS = [
    ("R-RO-1", "operator", "Decide whether the line is two airframes (relay-only nodes and a few mapping aircraft) or one. The "
                           f"relay-only airframe is {_LIGHTER[0]:.0%}-{_LIGHTER[1]:.0%} lighter than the frozen mapping aircraft and does not need the "
                           f"family launcher margin the mapping one lacks; the cost is a second variant to stock, test and "
                           f"qualify (R-RELAY-2 picks the tier)."),
    ("R-RO-2", "layer 3", "Re-run lam, loft, install, rec, sys and mass on the relay-only airframe: wing areal density, pod "
                          "length and wing station, the nose with no turret well (pack-forward limit), the recovery build at "
                          "the lower mass, the harness without the gimbal run. Close the weight statement in `mass`."),
    ("R-RO-3", "SITL", "Fly the relay-only glide-down in SITL and compare the flown descent energy with pd.descent_glide's "
                       "derived figure for the lighter aircraft; the difference changes the pack by the energy over the usable Wh per kg."),
    ("R-RO-4", "weigh and balance", "Weigh the relay-only airframe and put the pack where the CG needs it; accept the CG "
                                     "inside the gate plus the design margin on the most-aft fit (ATP-3, ATP-4)."),
    ("R-RO-5", "quote", "Re-quote the relay-only airframe with the supplier set: the price here scales mfg's rates by area and "
                        "cell count; the quote replaces it."),
]

ASSUMPTIONS = [
    ("pd's namespace override and re-freeze", "sections 8-10 are executed on the new fixed point from pd's own source, so the "
                                              "frozen wing and pack rounding, the CG envelope and the pack station are layer 1's; "
                                              "the wing root station (X_LE_ROOT) is NOT re-tuned"),
    ("turret row, its drag and env's two turret heaters leave", "the heater masses are env.ENV_MASS_ROWS, CITED"),
    ("the tier radio replaces the baseline tier's radio in the avionics row", "pd.AVIONICS_MASS less pd.RADIO_KG plus the tier's mass (sys.RADIO_TIERS): as relay.tier_mass_delta"),
    ("Tier A radio draw 8 W", "ASSUMED in sys.RADIO_TIERS on analogue radios; Microhard prints no DC figure"),
    ("recovery stays at pd's fraction of MTOW; airbag/crush block not credited", "rec's own build is the sensitivity in 2a"),
    ("wing areal density, pod length rule, harness, servos, shoe unchanged", "conservative; R-RO-2"),
    ("hold targets 2 h and 3 h", "the question's; the 5% design margin applies as in pd"),
    ("descent energy is pd.descent_glide's, derived from the polar of each sized aircraft", "no extra book; R-RO-3 checks it in SITL"),
    ("NOSE_FREED_FRAC 0.5", "half of the turret ball's diameter becomes usable forward length for the pack"),
    ("nose ballast station = pd.X_BALLAST", "layer 1's station for it"),
    ("canopy time, retrieval, charger and availability: ops's", "unchanged on a lighter aircraft"),
    ("the carriage mass is 15% of the aircraft (ops), re-scaled", "ops.CARRIAGE_MASS_FRAC"),
    ("price scaling by area and cell count; propulsion, avionics, harness fixed", "mfg's own functions where they exist; "
                                                                               "the classification of pack steps and BOM rows is ASSUMED"),
    ("turret's share of the assembly hours and the three ATP lines", "counted from mfg's BOM rows and ATP list"),
    ("tier radio prices from sys.RADIO_TIERS; Tier A Starlink out of the price", "as mfg.option_table"),
]


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    # the machinery: identity, restoration
    saved_mtow, saved_g, saved_hotel = pd.MTOW, pd.GIMBAL_MASS, pd.HOTEL_W
    ok(saved_mtow == BASE_MTOW and saved_g == TURRET_KG and saved_hotel == BASE_HOTEL_W, "pd was restored after every context")
    ok(pd.MASS_ITEMS[0][0] == BASE_ROWS[0][0] and abs(pd.static_margin_aft() - BASE_SM_AFT) < TOL, "pd's CG machinery restored")
    with pd_state(dict(), sized=pd._SIZED) as P:
        ok(abs(P.MTOW - BASE_MTOW) < TOL and P.S_REF == BASE_S and P.X_PACK_C == BASE_X_PACK,
           "re-freezing pd on its own fixed point reproduces the frozen aircraft exactly")
        ok(abs(P.static_margin_aft() - BASE_SM_AFT) < TOL, "and its static margin")
    # relay-only vs mapping
    for t in TIERS:
        r, m = RELAY[t], MAPPING[t]
        ok(r["m"] < PRIMARY[t]["turret_out"]["m"] < m["m"], f"{t}: removing the turret, then the camera power, lightens the aircraft")
        ok(r["fz"]["MTOW"] < m["fz"]["MTOW"] and r["fz"]["S"] <= m["fz"]["S"], f"{t}: relay-only is lighter, wing no larger")
        ok(r["fz"]["t_avail"] >= pd.T_ONSTATION_REQ - TOL, f"{t}: the frozen relay-only aircraft holds the requirement")
        ok(r["fz"]["pack"]["E_usable"] >= r["fz"]["mission"]["E_req"] - TOL, f"{t}: the pack holds the mission energy")
        ok(abs(r["fz"]["MTOW"] - sum(x[1] for x in r["fz"]["rows"])) < TOL, f"{t}: the weight statement sums to the MTOW")
        ok(r["fz"]["rows"][[n_ for n_, _k in BASE_ROWS].index(TURRET_ROW)][1] == 0.0, f"{t}: the turret row is empty")
        ok(r["fz"]["sm"] >= pd.SM_GATE + pd.SM_DESIGN_MARGIN - 0.005, f"{t}: re-solved pack station holds the gate plus margin")
        ok(r["fz"]["x_pack"] >= r["fz"]["x_pack_min"], f"{t}: the pack station is inside the freed nose")
        ok(r["fz"]["fits"], f"{t}: the pack fits the pod")
        ok(abs(r["fz"]["ws"] - pd.WS_DESIGN) / pd.WS_DESIGN < 0.05, f"{t}: wing loading near the launcher-bounded rule")
        # same airframe
        s = SAME[t]
        ok(s["cg_dmac"] > 0.0 and s["sm"] < s["sm_base"], f"{t}: the turret is the most forward mass: removing it moves the CG aft")
        ok(s["sm"] < s["gate"], f"{t}: the unmodified airframe is beyond the aft gate without the turret")
        ok(s["ballast"] > s["ballast_gate"] > 0.0 and s["x_close"] < s["x_pack"], f"{t}: relocation and ballast both close it")
        ok(s["t_av"] > rl.T_MESH_ONLY_T[t], f"{t}: taking the turret out lengthens the same airframe's station time")
        # the ladder
        ys = [x for _h, x in LADDER[t]]
        ok(all(x is not None for x in ys) and ys[0]["m"] < ys[1]["m"] < ys[2]["m"], f"{t}: mass rises with the hold")
        seg, _w = kg_per_hour(LADDER[t])
        ok(all(g > 0.0 for g in seg), f"{t}: positive kg per hour")
        ok(abs(ys[0]["m"] - r["m"]) < TOL, f"{t}: the 1.5 h ladder point is the primary result")
        sp = SPLIT[t]
        ok(PRIMARY[t]["turret_out"]["m"] < sp["turret_mass"]["m"] < m["m"] and PRIMARY[t]["turret_out"]["m"] < sp["turret_drag"]["m"] < m["m"],
           f"{t}: the turret's mass alone and its drag alone each lighten the aircraft, both together more")
    ok(RELAY["A"]["m"] < RELAY["Bp"]["m"] < RELAY["B1"]["m"] < RELAY["B8"]["m"], "the lighter hotel (and no Starlink) the lighter aircraft")
    ok(all(not _eq(RELAY[t]["m"], MAPPING[t]["m"]) for t in TIERS), "the two variants differ")
    # energy balance of one converged point
    x = RELAY["B1"]
    me = x["mission"]
    ok(abs(me["E_req"] - (me["E_climb"] + me["E_station"] + me["E_desc"]) * (1 + pd.RESERVE_FRAC)) < 1e-6, "mission energy adds up")
    ok(x["m_pack"] * pd.PACK_WH_KG_USABLE >= me["E_req"] - 1e-6, "pack mass carries the required energy")
    if HAVE_OPS:
        # limiting case: ops's own cycle with the cool-down in, on the baseline aircraft
        b = sortie_cycle(dict(sized=pd._SIZED, hotel=pd.HOTEL_W), pd.T_ONSTATION_REQ, True, over={})
        ok(abs(b["t_cycle"] - ops.T_AC_CYCLE_S) < TOL_MFG and abs(b["rot"] - ops.N_AC_ROTATION) < TOL_MFG and b["fleet"] == ops.N_AC_FLEET,
           "limiting case: the cycle with the cool-down in, on the baseline aircraft, is ops's own")
        ok(abs(b["t_charge"] - ops.CHG["t"]) / ops.CHG["t"] < 0.01, "the charge time on the baseline pack is ops's (sys hotel differs by a watt)")
        for t in TIERS:
            o = OPS[t]
            ok(o["relay"]["t_cycle"] < o["mapping"]["t_cycle"], f"{t}: no cool-down, a shorter cycle")
            ok(o["relay"]["fleet"] >= 1 and o["relay"]["packs"] >= 1, f"{t}: a fleet exists")
        ok(abs(sorties_per_station_day(pd.T_ONSTATION_REQ) - mfg.SORTIES_PER_STATION_DAY) < TOL if HAVE_MFG else True,
           "ops's sorties per station-day at 1.5 h is mfg's 18")
        ok(LAUNCH_BASE["m"] == BASE_MTOW or abs(LAUNCH_BASE["m"] - BASE_MTOW) < TOL, "launch row reproduces the baseline mass")
        ok(abs(LAUNCH_BASE["p_shoe"] - sd.P_SHOE_ULT) / sd.P_SHOE_ULT < 1e-6, "the shoe load reproduces sd's ultimate on the baseline")
        ok(abs(LAUNCH_BASE["margin"] - ops.FAMILY_MARGIN) < 0.02, "the family-rail margin reproduces ops 1b on the baseline")
        for t in TIERS:
            ok(LAUNCH[t]["KE"] < LAUNCH_BASE["KE"] and LAUNCH[t]["p_shoe"] < LAUNCH_BASE["p_shoe"], f"{t}: lighter launch")
            ok(LAUNCH[t]["margin"] > LAUNCH_BASE["margin"], f"{t}: more margin on the family rail")
            ok(LAUNCH[t]["n_pk"] <= pd.CAT_G_MAX + TOL and LAUNCH[t]["p_frac"] <= 1.0, f"{t}: inside the adopted rail's limits")
    if HAVE_MFG:
        # limiting cases: scale 1, no trim reproduces mfg
        a0 = price(sysm.RADIO_BASELINE, None, "keep", "EU")
        ok(abs(a0["lo"] - mfg.UNIT_T1_LO) < TOL_MFG and abs(a0["hi"] - mfg.UNIT_T1_HI) < TOL_MFG, "price() reproduces mfg's first-unit band")
        for t in TIERS:
            ok(abs(price(t, None, "keep", "EU")["lo"] - mfg.OPTIONS[t]["A"][0]) < TOL_MFG, f"{t}: option A reproduced")
            d = price(t, None, "gimbal_only", "UA")
            ok(abs(d["lo"] - mfg.OPTIONS[t]["D"][0]) < TOL_MFG and abs(d["hi"] - mfg.OPTIONS[t]["D"][1]) < TOL_MFG,
               f"{t}: option D reproduced exactly when nothing is trimmed or scaled")
            p = PRICE[t]
            ok(p["D_re"]["lo"] < p["D_trim"]["lo"] < p["mfg_D"][0] and p["D_re"]["hi"] < p["D_trim"]["hi"] < p["mfg_D"][1],
               f"{t}: trimming, then re-sizing, lowers option D")
            ok(p["D_re"]["lo"] > 0.0 and p["D_re"]["hi"] > p["D_re"]["lo"], f"{t}: a positive band")
            ok(abs(attrition(p["A"]["lo"], 0.05) - mfg.attrition_per_station_day(p["A"]["lo"], 0.05)) < TOL_MFG,
               f"{t}: attrition is mfg's at 1.5 h")
            ok(abs(attrition(p["D_re"]["lo"], 0.10) - 2.0 * attrition(p["D_re"]["lo"], 0.05)) < TOL_MFG, f"{t}: attrition linear in the loss rate")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def _eq(a, b):
    return abs(a - b) < TOL


def main():
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        _wrap(f"{t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        _wrap(f"  * {a}: {why}")


if __name__ == "__main__":
    main()
