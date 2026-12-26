#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — THE COMPOSED WEIGHT STATEMENT, CG, MISSION RE-RUN, GROWTH AND
THE NEXT LAYER-1 ITERATION, LAYER 3 WAVE 2 (`mass`)
===========================================================================

Layer 1 sizes the 26E from a parametric weight statement (`pd.MASS_ITEMS`).
Since re-baseline 2 every row of it that a layer-3 module builds up is carried
in layer 1 as a CITED snapshot of that module's v1 figure (pd section 4, "THE
LAYER-3 CLOSURE PACKAGE"). The layer-3 modules have been re-run on the aircraft
those snapshots produced. This file COMPOSES the re-run build-ups: it
decomposes every layer-1 row into parts built from layer-1 symbols (so the
decomposition moves when layer 1 moves), lets each build-up replace the part it
owns EXACTLY ONCE, adjudicates where two modules claim the same hardware, asks
what the composed aircraft does to the mission, the CG envelope, the catapult
and the airbag — and then closes the loop: it publishes the value every
section-4 snapshot must take for layer 1 to carry the composed aircraft
(`NEXT_PD_SNAPSHOTS`) and re-runs `pd.size_design()` with them in its loop.
That fixed point is the next layer-1 iteration; the package converges when it
stops moving.

WHAT THIS IS
------------
* A composed weight statement over every `pd.cg_cases()` fit, at the
  as-packed stations `loft` publishes, with the delta each module contributes
  against the `pd.MASS_ITEMS` row it replaces, the basis mix by mass, and the
  CG envelope against layer 2's neutral point and static-margin gates.
* The mission re-run AT THE COMPOSED MASS by calling `pd.endurance_at()` and
  `pd.mission_energy()` — with `prop`'s BEMT efficiency and shaft-power map
  (through `prop.run_pd_with()`, the controlled swap `prop` publishes) and
  `sys`'s station hotel load — against `pd.T_ONSTATION_REQ`.
* Launch at the composed mass on layer 1's rail and on `ops`'s launcher, the
  airbag on `rec`'s bag, a not-to-exceed growth table naming which gate runs
  out first, and the composed inertia from `dyn`'s element model.
* NEXT PD ITERATION: the snapshot values the composed statement implies and
  the fixed point `pd.size_design()` reaches with them.

WHAT THIS IS NOT
----------------
Not a weighed aircraft: every build-up it composes is a computation, and the
first-article weighing (R-MASS-1) is the only honest closure. It does not
re-pack the pod (`loft`), re-size a laminate (`lam`), or move a number layers
1-2 froze: where the composed aircraft no longer holds a layer-1 or layer-2
figure the failure is quantified and written as a requirement or an UPSTREAM /
CROSS-MODULE FINDING, and the layer-1 value that would carry it is published
in NEXT_PD_SNAPSHOTS — for layer 1 to adopt, not adopted here.

METHOD AND SOURCES
------------------
Mass and moment summation over the decomposed rows (a weight statement is
arithmetic; its fidelity is that of the build-ups it composes, each of which
names its own sources). The recovery system is composed as a fixed point
m = m_rest + m_rec(m) on `rec.recovery_mass()`. Endurance, sizing, launch and
airbag are the owning modules' own functions called at the composed mass.
Inertia is `dyn.inertia_tensor()` evaluated on the composed statement. Stdlib
only (math; io + contextlib to keep the siblings' import-time printing out of
this listing, the same capture `sys` and `sig` use). `mfg` and `fcs` are NOT
imported (they consume this file; see NOT_IMPORTED).

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
import math
import io
import contextlib
import fischer26e_pd as pd
import fischer26e_sd as sd


# ─────────────────────────────────────────────────── sibling imports, guarded
def _sibling(tag):
    """Import a layer-3 module quietly; None if it is absent or broken."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return __import__("fischer26e_" + tag)
    except Exception:                  # ImportError, or a sibling that fails to import
        return None


# Import order matters only for cost: `lam` imports `flutter`, `loft` imports
# `prop`, `install`, `env` and `rec`, `ops` imports `rec` and `sys`; each is
# executed once and cached.
SIBLING_TAGS = ("prop", "install", "dyn", "isr", "rec", "sys", "flutter", "env",
                "lam", "loft", "ops")
_MODS = {}
for _t in SIBLING_TAGS:
    _MODS[_t] = _sibling(_t)
prop, install, dyn, isr, rec = (_MODS["prop"], _MODS["install"], _MODS["dyn"],
                                _MODS["isr"], _MODS["rec"])
sysm, fl, env, lam, loft, ops = (_MODS["sys"], _MODS["flutter"], _MODS["env"],
                                 _MODS["lam"], _MODS["loft"], _MODS["ops"])
FOUND = tuple(t for t in SIBLING_TAGS if _MODS[t] is not None)
MISSING = tuple(t for t in SIBLING_TAGS if _MODS[t] is None)
NOT_IMPORTED = (("sig", "no mass row, no station, no power item — nothing to compose"),
                ("mfg", "consumes this statement (BOM weigh-in); importing it would be circular"),
                ("fcs", "consumes this statement's inertia and CG; importing it would be circular"))


def have(tag):
    return _MODS.get(tag) is not None


# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW                          # layer 1's frozen mass — asserted in selfcheck()
S_REF = pd.S_REF
MAC = pd.MAC
X_NP = sd.neutral_point()[0]            # fraction of MAC, layer 2 (the handbook NP)
SM_GATE = pd.SM_GATE
SM_GATE_HI = pd.SM_GATE_HI
T_REQ_H = pd.T_ONSTATION_REQ
LISTING_W = 92                          # columns of the printed listing (house style 80-96)


def _rn(prefix):
    """A layer-1 row name found by prefix, so a rename cannot move us (the
    wing row lost '+ servos' in re-baseline 2)."""
    names = [r[0] for r in pd.MASS_ITEMS if r[0].startswith(prefix)]
    assert len(names) == 1, f"layer-1 row '{prefix}...' not found exactly once"
    return names[0]


R_WING = _rn("wing structure")
R_POD = _rn("fuselage pod")
R_TAIL = _rn("tail booms")
R_MOTOR = _rn("motor + ESC")
R_PACK = _rn("battery pack")
R_MOUNT = _rn("pack mounting")
R_GIMBAL = _rn("gimbal")
R_STARLINK = _rn("Starlink")
R_MASTS = _rn("mast gimbals")
R_DOME = _rn("dorsal dome")
R_AVIONICS = _rn("avionics")
R_HARNESS = _rn("harness")
R_SERVOS = _rn("servos")
R_REC = _rn("recovery system")
R_SHOE = _rn("catapult shoe")
R_HEATERS = _rn("heaters")
ROWS_L1 = tuple(r[0] for r in pd.MASS_ITEMS)
ROWS_NAMING_SERVOS = tuple(r for r in ROWS_L1 if "servo" in r.lower())   # A-6: must be one

# The six fits of pd.cg_cases(), in its order, as keyword sets of pd.mass_items().
# selfcheck() asserts that the zero-revision composition reproduces
# pd.cg_cases() row by row, which is what proves this list mirrors layer 1's.
FITS = (
    ("full set: cooled gimbal, Starlink, masts, dome", dict()),
    ("salvage EO gimbal, Starlink, masts, dome", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS)),
    ("full set, masts removed (workshop swap)", dict(masts=False)),
    ("salvage gimbal, masts removed", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, masts=False)),
    ("full set, no Starlink (LOS-only sortie)", dict(starlink=False)),
    ("salvage gimbal, no Starlink, masts removed",
     dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, starlink=False, masts=False)),
)

# ═══════════════════════════════════════ 1. the claims: what each module owns
# Basis labels, by mass:
#   CALCULATED  built up from geometry, sizing or a count in code
#   CITED       a manufacturer or datasheet figure, or a layer-3 snapshot layer 1 carries
#   ESTIMATED   a class figure for a named item
#   ALLOCATED   a parametric allowance with no item behind it (kg/m^2, a fraction)
BASES = ("CALCULATED", "CITED", "ESTIMATED", "ALLOCATED")


def _row_of(rows, prefix):
    """Mass of the first (name, kg, ...) row whose name starts with prefix."""
    return [r[1] for r in rows if r[0].startswith(prefix)][0]


# Values the modules publish for the parts they own (0 / None when absent).
LAM_MOTOR_BULKHEAD = _row_of(lam.POD["rows"], "pusher/motor bulkhead") if have("lam") else 0.0
LAM_POD_FRAMES = _row_of(lam.POD["rows"], "ring frames") if have("lam") else 0.0
PACK_CELLS_L1 = pd.PACK["m_cells"]
P_STRINGS_L1 = pd.PACK["P"]
WEIGH_TOL_LAM = lam.WEIGH_TOL if have("lam") else 0.0     # lam's first-article band
DL_POD = loft.DL_POD if have("loft") else 0.0             # m, loft's pod stretch (A-11 owner: loft)
# the ground-power umbilical inside layer 1's harness row ("sys 1.611 + ops 0.030"
# in pd's comment; ops exports the part, layer 1 does not)
UMB_L1 = ops.UMBILICAL_MASS if have("ops") else 0.0
INSTALL_AV_FEED = _row_of(install.ITEMS["bus_group"], "12S avionics feed") if have("install") else 0.0
# A-45 (closed by sys, rev 3): sys's installed loom CARRIES install's propulsion bus as
# install builds it (sys.HARNESS_BUS_KG = install's HV bus row); the whole row is
# sys.HARNESS_COMPOSED_KG = HARNESS_MASS_KG + ops's umbilical. Nothing is subtracted.
HARNESS_ROW_SYS = sysm.HARNESS_COMPOSED_KG if have("sys") else None
# rev 3, T_ONSTATION: pd sizes the pack for the DESIGN station time (1.5 h x 1.05); the
# REQUIREMENT stays pd.T_ONSTATION_REQ. Every re-run of pd's sizing below assumes the
# design time (as pd.size_design() does by default); every requirement check is on T_REQ_H.
T_DESIGN_H = pd.T_ONSTATION_DESIGN


def _lam_pod_kg_per_m():
    """kg per metre of pod length at lam's laminate: shell + paint on the mean
    wetted perimeter of lam's pod (A_POD_WET / L_POD), plus one ring frame per
    lam's frame pitch. This is what a stretch of the pod costs in lam's build."""
    rows = lam.POD["rows"]
    shell = _row_of(rows, "shell")
    paint = _row_of(rows, "paint")
    return (shell + paint) / pd.L_POD + LAM_POD_FRAMES / lam.POD["n_fr"] / lam.FRAME_PITCH


POD_KG_M_LAM = _lam_pod_kg_per_m() if have("lam") else pd.POD_SHELL_KG_M
POD_STRETCH_KG = POD_KG_M_LAM * DL_POD           # kg, loft's stretch in lam's laminate
POD_STRETCH_KG_PD = pd.POD_SHELL_KG_M * DL_POD   # kg, the same stretch at layer 1's rate
# A-10/A-14 (rev 3): loft owns the pod's drawn AREA, lam its laminate. lam lays the shell
# on a CITED snapshot of loft's area (lam cannot import loft); the composed pod carries
# lam's shell on loft's LIVE area — the correction mfg's BOM also carries (A-14 closed row).
POD_AREA_DELTA_KG = ((_row_of(lam.POD["rows"], "shell") * (loft.SWET["pod"] / lam.A_POD_WET - 1.0))
                     if (have("lam") and have("loft")) else 0.0)
REC_STRETCH_M = rec.A31_OVERLAP if have("rec") else 0.0   # m, rec's own stretch for its bay
REC_STRETCH_KG = rec.DM_POD_A31 if have("rec") else 0.0


def _parts_for_row(name, m_row, fit, active, k_pack=1.0, m_rec=None):
    """Decompose one layer-1 row into parts built from layer-1 symbols and
    substitute each part's owner, when the owner is present AND active.
    Returns [(part, kg L1, owner or None, kg composed, basis L1, basis composed)].
    `k_pack` scales the pack and its retention (strings / layer-1 strings);
    `m_rec` is the total mass the recovery system is sized to lower."""
    def on(tag):
        return tag in active and have(tag)

    def part(label, l1, owner, new, b1, b2):
        if owner is not None and on(owner) and new is not None:
            return (label, l1, owner, new, b1, b2)
        return (label, l1, None, l1, b1, b1)

    if name == R_WING:
        return [part("wing structure, ailerons, balance", pd.WING_KG_M2 * pd.S_REF, "lam",
                     lam.M_WING_ROW if have("lam") else None, "CITED", "CALCULATED")]
    if name == R_POD:
        # pd.POD_MASS = pod_mass(L_POD): lam's v1 shell + loft's fillet at POD_L_REF,
        # plus POD_SHELL_KG_M per metre. lam lays the whole pod on pd's L_POD but
        # no fillet; loft owns the length (A-11) and the fillet.
        bh = LAM_MOTOR_BULKHEAD if on("install") else 0.0
        return [part("pod shell, frames, carry-through, bulkheads (pd: incl. fillet)", pd.POD_MASS,
                     "lam", (lam.M_POD_LAM - bh) if have("lam") else None, "CITED", "CALCULATED"),
                part(f"pod stretch to loft's length, {DL_POD:+.3f} m", 0.0, "loft",
                     POD_STRETCH_KG if have("loft") else None, "ALLOCATED", "CALCULATED"),
                part("pod shell on loft's drawn area (lam's cited area corrected)", 0.0, "loft",
                     POD_AREA_DELTA_KG if (have("loft") and have("lam")) else None, "ALLOCATED", "CALCULATED"),
                part("wing-body fillet", 0.0, "loft",
                     loft.FILLET_MASS if have("loft") else None, "ALLOCATED", "CALCULATED")]
    if name == R_TAIL:
        return [part("booms, h-tail, fins, balance", pd.BOOM_TAIL_KG_M2 * (pd.S_HT + 2 * pd.S_VT),
                     "lam", lam.M_TAIL_ROW if have("lam") else None, "CITED", "CALCULATED")]
    if name == R_MOTOR:
        # pd.MOTOR_GROUP_MASS_L3 = U11 group (install ITEMS, v1) + (MOTOR_MASS - U11 motor);
        # MOTOR_MOUNT_MASS is defined as the U11 group less its named parts.
        return [part("motor (R-PD-MOTOR, torque-scaled)", pd.MOTOR_MASS, "prop",
                     prop.MOTOR_MASS if have("prop") else None, "ALLOCATED", "CALCULATED"),
                part("ESC", pd.ESC_MASS, None, None, "ESTIMATED", "ESTIMATED"),
                part("propeller", pd.PROP_MASS, "prop",
                     prop.PROP_MASS_BUILT if have("prop") else None, "CITED", "CALCULATED"),
                part("ESC heatsink + ram duct", pd.ESC_HEATSINK_MASS, "install",
                     (install.M_HEATSINK + install.M_DUCT) if have("install") else None,
                     "CITED", "CALCULATED"),
                part("mount: plate, standoffs, bolts, motor bulkhead", pd.MOTOR_MOUNT_MASS, "install",
                     install.M_MOUNT_TOTAL if have("install") else None, "CITED", "CALCULATED")]
    if name == R_PACK:
        over_l1 = pd.PACK_MASS - PACK_CELLS_L1
        over_new = (install.PACK_MODULE_MASS - PACK_CELLS_L1) if have("install") else None
        foam = env.FOAM_MASS_DELTA if (have("env") and on("install")) else None
        return [part("cells", k_pack * PACK_CELLS_L1, None, None, "CALCULATED", "CALCULATED"),
                part("pack overhead: holders, interconnect, BMS, enclosure, foam, film, potting",
                     k_pack * over_l1, "install", None if over_new is None else k_pack * over_new,
                     "CITED", "CALCULATED"),
                part("pack foam beyond install's thickness", 0.0, "env",
                     None if foam is None else k_pack * foam, "ALLOCATED", "CALCULATED")]
    if name == R_MOUNT:
        # A-8/A-9 (closed by lam + install): install.PACK_STRUCT_MASS = lam.M_KEEL_LAM +
        # install.M_PACK_HARDWARE; the retention FRAMES are lam's, inside the pod row.
        return [part("keel (lam) + rails, straps, latches (install)", k_pack * pd.STRUCT_PACK_FRAC * pd.PACK_MASS,
                     "install", k_pack * install.PACK_STRUCT_MASS if have("install") else None,
                     "CITED", "CALCULATED")]
    if name == R_GIMBAL:
        cooled = fit.get("gimbal", pd.GIMBAL_MASS) == pd.GIMBAL_MASS
        return [part("turret", m_row, "isr" if cooled else None,
                     isr.GIMBAL_MASS_N6 if have("isr") else None, "CITED", "CALCULATED")]
    if name == R_HARNESS:
        # sys.HARNESS_COMPOSED_KG = HARNESS_MASS_KG (loom incl. install's bus) + ops's umbilical
        return [part("loom: power, signal, coax, install's propulsion bus (sys.HARNESS_MASS_KG)",
                     pd.HARNESS_MASS - UMB_L1, "sys", sysm.HARNESS_MASS_KG if have("sys") else None,
                     "CITED", "CALCULATED"),
                part("ground-power umbilical connector", UMB_L1, "ops",
                     ops.UMBILICAL_MASS if have("ops") else None, "CITED", "ESTIMATED")]
    if name == R_SERVOS:
        return [part("servos + linkages", pd.SERVO_MASS, "dyn",
                     dyn.ACTUATION_MASS if have("dyn") else None, "CITED", "CALCULATED")]
    if name == R_REC:
        new = rec.recovery_mass(m_rec)["m"] if (have("rec") and m_rec is not None) else None
        # pd.mass_items() takes REC_FRAC x pd._SIZED['m'], not x MTOW (rec's finding)
        # rec's ADOPTED option (A-50 closed: no retract; the crush block is the turret-station item)
        return [part("canopy, lines, reefing, bag, airbag, turret-station item", pd.REC_FRAC * pd._SIZED["m"],
                     "rec", new, "CITED", "CALCULATED")]
    if name == R_HEATERS:
        return [part("pitot, window, turret film, controller", pd.HEATER_MASS, "env",
                     env.HEATER_ROW_KG if have("env") else None, "CITED", "ESTIMATED")]
    # rows no layer-3 module replaces: layer 1 stands
    basis = {R_STARLINK: "CITED", R_MASTS: "ESTIMATED", R_DOME: "ESTIMATED",
             R_AVIONICS: "ESTIMATED", R_SHOE: "ALLOCATED"}.get(name, "ALLOCATED")
    return [part(name, m_row, None, None, basis, basis)]


ALL_REVISIONS = tuple(t for t in ("lam", "loft", "install", "prop", "dyn", "sys", "env",
                                  "isr", "rec", "ops") if have(t))


def _servo_station_dyn():
    """(x, z) of the servo row as `dyn` places it: each servo at its surface
    (dyn's inertia elements), not layer 1's lump halfway to the tail. dyn
    splits the row equally over its servos, so the centroid is mass-free."""
    els = [e for e in dyn.inertia_elements() if "servo" in e[0]]
    m = sum(e[1] for e in els)
    return sum(e[1] * e[2] for e in els) / m, sum(e[1] * e[4] for e in els) / m


X_SERVO_DYN, Z_SERVO_DYN = _servo_station_dyn() if have("dyn") else (None, None)


def _stations(fit, active):
    """(x, z) per layer-1 row name: layer 1's, or `loft`'s as-packed stations
    (which carry loft's pod stretch: the motor group moves aft with it); the
    servo row at `dyn`'s surfaces when dyn is active (dyn owns that row)."""
    if "loft" in active and have("loft"):
        rows = loft.rows_as_packed(loft.LAYOUT, **fit)
    else:
        rows = pd.mass_items(**fit)
    st = {r[0]: (r[2], r[3]) for r in rows}
    if "dyn" in active and have("dyn"):
        st[R_SERVOS] = (X_SERVO_DYN, Z_SERVO_DYN)
    return st


def _statement(fit, active, k_pack, m_rec, extra=()):
    rows, parts = [], []
    st = _stations(fit, active)
    for name, m_row, x, z, b in pd.mass_items(**fit):
        ps = _parts_for_row(name, m_row, fit, active, k_pack, m_rec)
        m = 0.0
        for p in ps:
            m += p[3]
        xs, zs = st[name]
        rows.append((name, m, xs, zs, b))
        parts.append((name, ps))
    for nm, dm, x, z in extra:
        rows.append((nm, dm, x, z, "growth"))
    return rows, parts


def compose(fit=None, active=None, k_pack=1.0, m_rec=None, extra=()):
    """The composed weight statement for a payload fit.

    With `rec` active and `m_rec` None, the recovery system is solved as the
    fixed point m = m_rest + m_rec(m) (rec's own map is a contraction);
    otherwise it is sized to lower `m_rec` kg. Returns dict with rows (pd
    format: name, kg, x, z, basis), parts, m, x, z, cg (fraction of MAC)."""
    fit = {} if fit is None else fit
    active = ALL_REVISIONS if active is None else active
    if "rec" in active and have("rec") and m_rec is None:
        m = pd.MTOW
        for _ in range(200):
            rows, parts = _statement(fit, active, k_pack, m, extra)
            m_new = sum(r[1] for r in rows)
            if abs(m_new - m) < 1e-10:
                m = m_new
                break
            m = m_new
        m_rec = m
    rows, parts = _statement(fit, active, k_pack, m_rec, extra)
    m, x, z = pd.statement(rows)
    return dict(rows=rows, parts=parts, m=m, x=x, z=z, cg=pd.cg_frac(x), m_rec=m_rec,
                active=active, k_pack=k_pack)


def compose_fits(active=None, k_pack=1.0, extra=()):
    """All six fits; the recovery system is sized once, on the full set, and
    carried by every fit (one parachute per aircraft)."""
    full = compose({}, active, k_pack, None, extra)
    out = [(FITS[0][0], full)]
    for name, kw in FITS[1:]:
        out.append((name, compose(kw, active, k_pack, full["m_rec"], extra)))
    return out


def row_kg(comp, name):
    """The composed kg of one layer-1 row."""
    return [r[1] for r in comp["rows"] if r[0] == name][0]


def row_x(comp, name):
    return [r[2] for r in comp["rows"] if r[0] == name][0]


def part_kg(comp, row, prefix):
    """The composed kg of one part of a row, found by label prefix."""
    return [p[3] for n_, ps in comp["parts"] if n_ == row for p in ps if p[0].startswith(prefix)][0]


def envelope(cases):
    fr = [c["cg"] for _, c in cases]
    return min(fr), max(fr)


# ─────────────────────────────────────────── the composed aircraft, at import
ZERO = compose(active=())
COMPOSED = compose()
MTOW_COMPOSED = COMPOSED["m"]                         # kg — the headline
DMTOW_COMPOSED = MTOW_COMPOSED - MTOW                 # kg against layer 1
CASES_ZERO = compose_fits(active=())
CASES = compose_fits()
CG_FWD_COMPOSED, CG_AFT_COMPOSED = envelope(CASES)    # fractions of MAC
SM_AFT_COMPOSED = X_NP - CG_AFT_COMPOSED
SM_FWD_COMPOSED = X_NP - CG_FWD_COMPOSED
SM_AFT_L1 = X_NP - envelope(CASES_ZERO)[1]            # = pd.static_margin_aft() (asserted)
X_NP_LOFT = loft.X_NP_LOFT if have("loft") else X_NP  # the NP on `loft`'s stretched pod


def module_delta(comp, tag):
    """Sum over the parts `tag` owns of (composed - layer 1), kg."""
    d = 0.0
    for _, ps in comp["parts"]:
        for label, l1, owner, new, b1, b2 in ps:
            if owner == tag:
                d += new - l1
    return d


DELTA_BY_MODULE = {t: module_delta(COMPOSED, t) for t in ALL_REVISIONS}
M_REC_COMPOSED = row_kg(COMPOSED, R_REC)
M_MOTOR_GROUP_COMPOSED = row_kg(COMPOSED, R_MOTOR)
M_POD_COMPOSED = row_kg(COMPOSED, R_POD)
M_HARNESS_COMPOSED = row_kg(COMPOSED, R_HARNESS)


def basis_mix(comp):
    mix = {b: 0.0 for b in BASES}
    for _, ps in comp["parts"]:
        for p in ps:
            mix[p[5]] += p[3]
    return mix


BASIS_MIX = basis_mix(COMPOSED)
BASIS_MIX_L1 = basis_mix(ZERO)


def pack_station_to_close(cases_rows=None, sm=SM_GATE, n=60):
    """Most-aft pack station (m) at which the composed aircraft's most-aft fit
    still clears the aft gate: layer 1's closure lever re-run on the composed
    statement. The pack group (cells, overhead, retention) moves together."""
    cases_rows = [c["rows"] for _, c in CASES] if cases_rows is None else cases_rows
    lo, hi = pd.X_MAC_LE - MAC, pd.X_MAC_LE + MAC

    def worst(xp):
        w = -1e9
        for rows in cases_rows:
            moved = [(n_, m, xp if n_ in (R_PACK, R_MOUNT) else x, z, b)
                     for n_, m, x, z, b in rows]
            w = max(w, pd.cg_frac(pd.statement(moved)[1]))
        return w
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if X_NP - worst(mid) >= sm:
            lo = mid
        else:
            hi = mid
    return lo


X_PACK_NOW = row_x(COMPOSED, R_PACK)
X_PACK_CLOSE = pack_station_to_close()
X_PACK_CLOSE_DESIGN = pack_station_to_close(sm=SM_GATE + pd.SM_DESIGN_MARGIN)
DX_PACK_CLOSE = X_PACK_CLOSE - X_PACK_NOW              # m (negative = forward)
# the run of pack stations the loft can actually pack the built module in
X_PACK_RUN = tuple(loft.ADOPTED["feas"]) if (have("loft") and loft.ADOPTED.get("feas")) else None
PACK_CLOSE_PACKABLE = (X_PACK_RUN is None or X_PACK_RUN[0] - 1e-9 <= X_PACK_CLOSE)


def revision_sweep():
    """Each module's revisions alone, then all together: MTOW and the aft
    static margin, so every module's effect on balance is attributable."""
    out = [("layer 1 (no revision)", ZERO["m"], SM_AFT_L1)]
    for t in ALL_REVISIONS:
        cs = compose_fits(active=(t,))
        out.append((t + " alone", cs[0][1]["m"], X_NP - envelope(cs)[1]))
    out.append(("ALL composed", MTOW_COMPOSED, SM_AFT_COMPOSED))
    return out


SWEEP = revision_sweep()


# ────────────────────────────────────────────────── inertia, from `dyn`
def with_pd(**sets):
    """Context: rebind named pd attributes for the duration, restore after —
    the same controlled swap `prop.run_pd_with()` and `loft.Patched` use."""
    class _Ctx:
        def __enter__(self):
            self.saved = {k: getattr(pd, k) for k in sets}
            for k, v in sets.items():
                setattr(pd, k, v)
            return self

        def __exit__(self, *exc):
            for k, v in self.saved.items():
                setattr(pd, k, v)
            return False
    return _Ctx()


def composed_mass_items(active=None):
    """A drop-in for pd.mass_items(**fit) that returns the composed rows, so
    a sibling's function written against layer 1's statement can be run on
    the composed one. The six fits are composed BEFORE the swap (compose()
    and loft's stations call pd.mass_items themselves)."""
    table = {}
    for (name, kw), (_, c) in zip(FITS, compose_fits(active)):
        key = (kw.get("gimbal", pd.GIMBAL_MASS), kw.get("masts", True), kw.get("starlink", True))
        table[key] = c["rows"]

    def mi(m_pack=None, gimbal=pd.GIMBAL_MASS, masts=True, starlink=True, x_pack=None):
        return table[(gimbal, masts, starlink)]
    return mi


def inertia(active=None, fits=False):
    """dyn.inertia_tensor() on the composed statement: the full set, or (fits)
    every fit — dyn places the servos at their surfaces and spreads the wing
    and tail, so its element CG is also a second opinion on the envelope."""
    if not have("dyn"):
        return None
    mi = composed_mass_items(active)
    with with_pd(mass_items=mi):
        if fits:
            return [(name, dyn.inertia_tensor(**kw)) for name, kw in FITS]
        return dyn.inertia_tensor()


INERTIA_COMPOSED = inertia()
INERTIA_ZERO = inertia(())
INERTIA_FITS = inertia(fits=True)
CG_AFT_ELEMENT = max(t["cg_frac"] for _, t in INERTIA_FITS) if INERTIA_FITS else None
SM_AFT_ELEMENT = X_NP - CG_AFT_ELEMENT if INERTIA_FITS else None
# the two station models disagree by the wing-strip and tail distribution dyn
# carries; the more-aft CG governs the gate, and the closure lever is re-solved
# with the gate raised by the difference
SM_ELEMENT_OFFSET = (SM_AFT_COMPOSED - SM_AFT_ELEMENT) if INERTIA_FITS else 0.0
SM_AFT_GOVERNING = min(SM_AFT_COMPOSED, SM_AFT_ELEMENT) if INERTIA_FITS else SM_AFT_COMPOSED
AFT_GATE_MET = SM_AFT_GOVERNING >= SM_GATE - 1e-12
X_PACK_CLOSE_GOV = pack_station_to_close(sm=SM_GATE + max(0.0, SM_ELEMENT_OFFSET))
PACK_CLOSE_GOV_PACKABLE = (X_PACK_RUN is None or X_PACK_RUN[0] - 1e-9 <= X_PACK_CLOSE_GOV)


# ═══════════════════════════════════════ 2. the mission at the composed mass
ETA_CR_BEMT = prop.ETA_PROP_CRUISE_BEMT if have("prop") else pd.ETA_PROP_CRUISE
ETA_CL_BEMT = prop.ETA_PROP_CLIMB_BEMT if have("prop") else pd.ETA_PROP_CLIMB
HOTEL_SYS_W = sysm.HOTEL_STATION_W if have("sys") else pd.HOTEL_W
# A-48: prop owns the propulsion chain. Its motor/ESC loss model at its cruise trim point
# (prop.ETA_MOTOR_CRUISE, prop.ETA_ESC_CRUISE) replaces layer 1's U11 KV/Rm/I0 motor and
# flat ETA_ESC in cruise; the climb is flown as prop's own T_ONSTATION_FULL flies it
# (prop's eta and WOT shaft map on layer 1's climb bookkeeping). The old "FULL" chain
# (prop's eta on layer 1's U11 motor model) is published as the REJECTED alternative "U11".
ETA_M_CR_PROP = prop.ETA_MOTOR_CRUISE if have("prop") else None
ETA_ESC_CR_PROP = prop.ETA_ESC_CRUISE if have("prop") else None
P_EL_CRUISE_PROP_W = prop.P_EL_CRUISE_W if have("prop") else None    # prop's cruise P_el (pd hotel), W
T_ONSTATION_FULL_PROP = prop.T_ONSTATION_FULL if have("prop") else None
CHAINS = (("L1", "layer 1: pd eta, pd shaft table, pd hotel"),
          ("BEMT", "prop's BEMT eta + shaft map, pd U11 motor, pd hotel"),
          ("U11", "REJECTED A-48: prop eta + map, pd U11 motor, sys hotel"),
          ("FULL", "prop eta + map + prop's motor/ESC losses, sys hotel"))
_EPF_PD = pd.electric_power_for                     # layer 1's motor/ESC chain, kept for the climb


def _electric_power_prop(P_shaft, V_air, eta_prop):
    """Drop-in for pd.electric_power_for on the FULL chain: cruise calls (every
    call not at the climb eta) take prop's motor and ESC efficiencies at its
    cruise trim point; climb calls stay on layer 1's chain, as prop's own
    T_ONSTATION_FULL flies the climb."""
    if eta_prop == pd.ETA_PROP_CLIMB:
        return _EPF_PD(P_shaft, V_air, eta_prop)
    return P_shaft / (ETA_M_CR_PROP * ETA_ESC_CR_PROP)


def run_chain(chain, fn, *args, **kw):
    """Call a layer-1 function on a mission chain: L1 as is; BEMT/U11 with prop's
    eta and WOT shaft map swapped in (prop.run_pd_with); FULL additionally with
    prop's motor/ESC losses in cruise. Layer 1 is restored afterwards."""
    if chain == "L1" or not have("prop"):
        return fn(*args, **kw)
    if chain == "FULL":
        with with_pd(electric_power_for=_electric_power_prop):
            return prop.run_pd_with(fn, ETA_CR_BEMT, ETA_CL_BEMT, prop.shaft_power_available_bemt, *args, **kw)
    return prop.run_pd_with(fn, ETA_CR_BEMT, ETA_CL_BEMT, prop.shaft_power_available_bemt, *args, **kw)


def chain_hotel(chain):
    """The station hotel a chain flies: sys's for U11 and FULL, layer 1's otherwise."""
    return HOTEL_SYS_W if chain in ("FULL", "U11") else pd.HOTEL_W


def endurance(m, chain="FULL", E_usable=None, h_field=pd.FIELD_ELEV_DESIGN, dT=0.0):
    """On-station hours at mass m, BY CALLING pd.endurance_at() on a chain
    (run_chain). A different usable energy (pack growth) enters through layer
    1's own bookkeeping, which is linear in it:
    t = (E / (1 + reserve) - E_climb - E_desc) / P. Returns (t, V, P, roc, E_climb)."""
    r = run_chain(chain, pd.endurance_at, h_field, dT, m, chain_hotel(chain))
    t, V, P, roc, Ec = r
    if E_usable is not None and t > 0:
        t = t + (E_usable - pd.E_USABLE_WH) / ((1 + pd.RESERVE_FRAC) * P)
    return t, V, P, roc, Ec


def mission_energy_at(m, chain="FULL"):
    """pd.mission_energy() at (m, S_REF) on a chain: what the required station needs."""
    return run_chain(chain, pd.mission_energy, m, pd.S_REF, hotel=chain_hotel(chain))


T_L1_REPRO = endurance(pd.MTOW, "L1")[0]                     # must equal pd.T_ONSTATION_AVAIL
MISSION_TABLE = [(c, lbl, endurance(pd.MTOW, c), endurance(MTOW_COMPOSED, c)) for c, lbl in CHAINS]
T_ONSTATION_COMPOSED = MISSION_TABLE[-1][3][0]              # h, the full layer-3 chain
T_ONSTATION_COMPOSED_L1CHAIN = MISSION_TABLE[0][3][0]       # h, layer 1's chain at the new mass
T_ONSTATION_L1_FULL = MISSION_TABLE[-1][2][0]               # h, the full chain at layer 1's mass
T_SHORTFALL_H = T_REQ_H - T_ONSTATION_COMPOSED              # h (negative = margin)
T_MARGIN_REQ_H = T_ONSTATION_COMPOSED - T_REQ_H             # h on station over the REQUIREMENT
T_MARGIN_DESIGN_H = T_ONSTATION_COMPOSED - T_DESIGN_H       # h over the DESIGN point pd sizes the pack for
T_ONSTATION_COMPOSED_U11 = [r for r in MISSION_TABLE if r[0] == "U11"][0][3][0]   # h, the rejected chain
# A-48 reproduction: this FULL chain at layer 1's mass and hotel against prop.T_ONSTATION_FULL
T_FULL_AT_PROP_POINT = (run_chain("FULL", pd.endurance_at, pd.FIELD_ELEV_DESIGN, 0.0,
                                    pd.MTOW, pd.HOTEL_W)[0] if have("prop") else None)
ME_COMPOSED = mission_energy_at(MTOW_COMPOSED)
E_SHORT_WH = ME_COMPOSED["E_req"] - pd.E_USABLE_WH          # Wh the frozen pack lacks (negative = margin)
ENDURANCE_SLOPE = (endurance(MTOW_COMPOSED + 1.0)[0] - T_ONSTATION_COMPOSED)   # h per kg


def pack_growth(chain="FULL", n_max_frac=2.0):
    """Grow the pack in whole parallel strings on the composed aircraft (the
    overhead and the retention scale with the strings, the recovery system
    re-converges on each total) until the requirement holds. Returns the table
    and the closing string count, or None if the on-station time peaks below
    it — the mission then has no fixed point at the frozen wing."""
    rows = []
    close = None
    n = P_STRINGS_L1
    best = None
    while n <= int(n_max_frac * P_STRINGS_L1):
        k = n / P_STRINGS_L1
        c = compose(k_pack=k)
        E = pd.PACK["E_usable"] * k
        t = endurance(c["m"], chain, E_usable=E)[0]
        rows.append((n, c["m"], E, t))
        if best is None or t > best[3]:
            best = (n, c["m"], E, t)
        if t >= T_REQ_H and close is None:
            close = (n, c["m"], E, t)
            break
        if len(rows) > 2 and t < rows[-2][3]:
            break                      # past the peak: more pack buys less time
        n += 1
    return rows, close, best


PACK_GROWTH_ROWS, PACK_CLOSE, PACK_BEST = pack_growth()
if PACK_CLOSE is not None:
    PACK_CLOSE_STRINGS = PACK_CLOSE[0] - P_STRINGS_L1
    MTOW_PACK_CLOSED = PACK_CLOSE[1]
    DPACK_CLOSE = MTOW_PACK_CLOSED - MTOW_COMPOSED           # kg of pack group + recovery it drags
else:
    PACK_CLOSE_STRINGS = None
    MTOW_PACK_CLOSED = None
    DPACK_CLOSE = None


# ═══════════════════════════════════ 3. NEXT PD ITERATION — closing the loop
# For every section-4 snapshot layer 1 carries, the value that makes layer 1's
# own rows reproduce the composed statement at the frozen geometry. Each is
# DEFINED so that pd._mass_rows(S_REF, pack, MTOW_COMPOSED) with these values
# returns the composed rows (asserted in selfcheck): the snapshot is the
# composed row divided by whatever layer 1 multiplies it by.
def next_pd_snapshots(comp=None):
    comp = COMPOSED if comp is None else comp
    by = {r[0]: r[1] for r in comp["rows"]}
    m_pack = by[R_PACK]
    L_pod_next = pd.L_POD + DL_POD
    return {
        "WING_KG_M2": by[R_WING] / pd.S_REF,
        "BOOM_TAIL_KG_M2": by[R_TAIL] / (pd.S_HT + 2 * pd.S_VT),
        "POD_MASS_REF": by[R_POD],
        "POD_L_REF": L_pod_next,
        "POD_SHELL_KG_M": POD_KG_M_LAM,
        "POD_AFT_OF_TE": pd.POD_AFT_OF_TE + DL_POD,
        "PROP_MASS": part_kg(comp, R_MOTOR, "propeller"),
        "ESC_HEATSINK_MASS": part_kg(comp, R_MOTOR, "ESC heatsink"),
        # layer 1 adds (MOTOR_MASS - MOTOR_MASS_U11) to this; the motor prop solved
        # is inside the composed group, so the U11-equivalent absorbs its difference
        # layer 1 sizes the motor with the mass (pd.motor_group_mass(m)), so the
        # U11-equivalent is taken at the composed mass the rows are evaluated at
        "MOTOR_GROUP_MASS_U11": by[R_MOTOR] - (pd.motor_mass(comp["m"]) - pd.MOTOR_MASS_U11),
        "PACK_CELL_FRAC": PACK_CELLS_L1 / m_pack,
        "STRUCT_PACK_FRAC": by[R_MOUNT] / m_pack,
        "GIMBAL_MASS": by[R_GIMBAL],
        "HARNESS_MASS": by[R_HARNESS],
        "SERVO_MASS": by[R_SERVOS],
        "REC_FRAC": by[R_REC] / comp["m"],
        "HEATER_MASS": by[R_HEATERS],
    }


NEXT_PD_SNAPSHOTS = next_pd_snapshots()
# the mission chain the fixed point is flown on (not section-4 masses, but pd
# snapshots all the same: pd.ETA_PROP_* cite prop, pd.HOTEL_W cites sys)
NEXT_PD_CHAIN = {"ETA_PROP_CRUISE": ETA_CR_BEMT, "ETA_PROP_CLIMB": ETA_CL_BEMT, "HOTEL_W": HOTEL_SYS_W,
                 "ETA_M_CRUISE_CITED": ETA_M_CR_PROP, "ETA_ESC_CRUISE_CITED": ETA_ESC_CR_PROP}
# A-48: the cruise motor/ESC losses the FULL chain flies. pd carries ETA_ESC but its motor is
# the U11 KV/Rm/I0 model (no cruise-efficiency symbol), so these are published beside the
# chain for layer 1 to adopt (a cruise motor x ESC constant, or prop's loss model), not
# rebound into pd by anyone.
NEXT_PD_MOTOR_CHAIN = ({"eta_motor_cruise (prop.ETA_MOTOR_CRUISE)": ETA_M_CR_PROP,
                        "eta_ESC_cruise (prop.ETA_ESC_CRUISE; pd.ETA_ESC)": ETA_ESC_CR_PROP}
                       if have("prop") else {})
SNAPSHOT_OWNER = {"WING_KG_M2": "lam", "BOOM_TAIL_KG_M2": "lam", "POD_MASS_REF": "lam+loft",
                  "POD_L_REF": "loft", "POD_SHELL_KG_M": "lam", "POD_AFT_OF_TE": "loft",
                  "PROP_MASS": "prop", "ESC_HEATSINK_MASS": "install",
                  "MOTOR_GROUP_MASS_U11": "install+prop", "PACK_CELL_FRAC": "install+env",
                  "STRUCT_PACK_FRAC": "install", "GIMBAL_MASS": "isr",
                  "HARNESS_MASS": "sys+install+ops", "SERVO_MASS": "dyn", "REC_FRAC": "rec",
                  "HEATER_MASS": "env", "ETA_PROP_CRUISE": "prop", "ETA_PROP_CLIMB": "prop",
                  "HOTEL_W": "sys"}


def _pd_subs(snaps):
    """The pd rebinding a snapshot dict implies (MOTOR_GROUP_MASS_L3 is
    computed at pd's import, so it is rebound with its U11 input)."""
    subs = dict(snaps)
    if "MOTOR_GROUP_MASS_U11" in snaps:
        subs["MOTOR_GROUP_MASS_L3"] = snaps["MOTOR_GROUP_MASS_U11"] + (pd.MOTOR_MASS - pd.MOTOR_MASS_U11)
    return subs


def size_design_next(t_station=None, chain="FULL", snaps=None):
    """pd.size_design() re-run with the NEXT_PD_SNAPSHOTS inside its loop
    (wing re-sized at layer 1's W/S rule, pod re-drawn by its length rule,
    pack sized for the mission) — the next layer-1 fixed point. On the FULL
    chain prop's efficiencies and shaft map and sys's hotel fly the mission.
    None = no fixed point (layer 1's own divergence test)."""
    snaps = NEXT_PD_SNAPSHOTS if snaps is None else snaps
    ts = T_DESIGN_H if t_station is None else t_station       # pd's own default, stated
    with with_pd(**_pd_subs(snaps)):
        return run_chain(chain, pd.size_design, t_station=ts,
                         hotel=HOTEL_SYS_W if chain in ("FULL", "U11") else None)


SIZED_NEXT = size_design_next()
SIZED_NEXT_L1CHAIN = size_design_next(chain="L1")


def fixed_point_map(m, chain="FULL", snaps=None, t_station=None):
    """ONE step of the map pd.size_design() iterates, at trial mass m, with the
    snapshots substituted: m -> sum(pd._mass_rows(m / WS_DESIGN, pack(m), m)).
    A fixed point exists where the step returns m. Returns (m_new, climb
    minutes); m_new is inf where pd's climb cannot be flown (layer 1's own
    test). The diagnostic of WHY a fixed point does or does not exist."""
    snaps = NEXT_PD_SNAPSHOTS if snaps is None else snaps
    hotel = HOTEL_SYS_W if chain in ("FULL", "U11") else None
    ts = T_DESIGN_H if t_station is None else t_station       # pd.size_design()'s default

    def step():
        S = m / pd.WS_DESIGN
        me = pd.mission_energy(m, S, t_station=ts, hotel=hotel)
        if not math.isfinite(me["E_req"]):
            return float("inf"), float("inf")
        m_pack = me["E_req"] / pd.pack_wh_kg_usable(pd.BASELINE_CELL)
        return sum(v for _, v in pd._mass_rows(S, m_pack, m)), me["t_climb"] / 60
    with with_pd(**_pd_subs(snaps)):
        return run_chain(chain, step)


FP_TOL_KG = 1e-5       # kg: |step(m) - m| below which a returned state IS a fixed point
PD_SIZE_N_ITER = pd.size_design.__defaults__[2]   # pd.size_design()'s n_iter default, read, not typed


def _state_at(m, chain="FULL", snaps=None, t_station=None):
    """pd.size_design()'s return dict evaluated at a given mass (same calls)."""
    snaps = NEXT_PD_SNAPSHOTS if snaps is None else snaps
    hotel = HOTEL_SYS_W if chain in ("FULL", "U11") else None
    ts = T_DESIGN_H if t_station is None else t_station

    def st():
        S = m / pd.WS_DESIGN
        me = pd.mission_energy(m, S, t_station=ts, hotel=hotel)
        wh = pd.pack_wh_kg_usable(pd.BASELINE_CELL)
        m_pack = me["E_req"] / wh
        return dict(m=m, S=S, m_pack=m_pack, pack=pd.pack_design(me["E_req"]), mission=me,
                    pack_frac=m_pack / m, rows=pd._mass_rows(S, m_pack, m))
    with with_pd(**_pd_subs(snaps)):
        return run_chain(chain, st)


def verify_fixed_point(s, chain="FULL", snaps=None, t_station=None, n=50):
    """pd.size_design() stops after n_iter relaxations WITHOUT testing that it
    converged; near a tangency (the map's slope near 1) it returns a mass short
    of the fixed point. Test the returned mass on pd's own map and, if it is not
    a fixed point, bracket the map's crossing on the side the residual points to
    and bisect it. Returns (state or None, residual of pd's return in kg,
    refined?)."""
    if s is None:
        return None, None, False
    res0 = fixed_point_map(s["m"], chain, snaps, t_station)[0] - s["m"]
    if abs(res0) < FP_TOL_KG:
        return s, res0, False
    sgn = 1.0 if res0 > 0 else -1.0
    a, b = s["m"], None                      # a keeps res0's sign, b the other
    x = s["m"]
    for _ in range(200):
        x += sgn * 0.5
        g = fixed_point_map(x, chain, snaps, t_station)[0] - x
        if not math.isfinite(g) or x <= 0:
            break
        if g * sgn <= 0:
            b = x
            break
        a = x
    if b is None:
        return None, res0, True              # the map never crosses: no fixed point after all
    for _ in range(n):
        mid = 0.5 * (a + b)
        g = fixed_point_map(mid, chain, snaps, t_station)[0] - mid
        if math.isfinite(g) and g * sgn > 0:
            a = mid
        else:
            b = mid
    return _state_at(0.5 * (a + b), chain, snaps, t_station), res0, True


# the one open alternative that moves the fixed point most: sys's R-SYS-16 loom
HARNESS_ALT_R_SYS_16 = ((sysm.HARNESS_MASS_REMOTE_KG - sysm.HARNESS_MASS_KG) if have("sys") else 0.0)
SNAPS_R_SYS_16 = dict(NEXT_PD_SNAPSHOTS, HARNESS_MASS=NEXT_PD_SNAPSHOTS["HARNESS_MASS"] + HARNESS_ALT_R_SYS_16)
SIZED_NEXT_R_SYS_16 = size_design_next(snaps=SNAPS_R_SYS_16)
# pd's own returns, then each verified on pd's map (and refined where pd stopped short)
SIZED_NEXT_PD_M = SIZED_NEXT["m"] if SIZED_NEXT is not None else None
SIZED_NEXT_L1_PD_M = SIZED_NEXT_L1CHAIN["m"] if SIZED_NEXT_L1CHAIN is not None else None
SIZED_NEXT_R16_PD_M = SIZED_NEXT_R_SYS_16["m"] if SIZED_NEXT_R_SYS_16 is not None else None
SIZED_NEXT, SIZED_NEXT_RES, SIZED_NEXT_REFINED = verify_fixed_point(SIZED_NEXT)
SIZED_NEXT_L1CHAIN, SIZED_NEXT_L1_RES, SIZED_NEXT_L1_REFINED = verify_fixed_point(SIZED_NEXT_L1CHAIN, "L1")
SIZED_NEXT_R_SYS_16, SIZED_NEXT_R16_RES, SIZED_NEXT_R16_REFINED = verify_fixed_point(
    SIZED_NEXT_R_SYS_16, "FULL", SNAPS_R_SYS_16)
PD_SIZE_UNCONVERGED = [(lbl, m0, r) for lbl, m0, r, ref in
                       (("full chain", SIZED_NEXT_PD_M, SIZED_NEXT_RES, SIZED_NEXT_REFINED),
                        ("layer 1's chain", SIZED_NEXT_L1_PD_M, SIZED_NEXT_L1_RES, SIZED_NEXT_L1_REFINED),
                        ("R-SYS-16 loom", SIZED_NEXT_R16_PD_M, SIZED_NEXT_R16_RES, SIZED_NEXT_R16_REFINED))
                       if ref]
FP_MAP_GRID = tuple(pd._SIZED["m"] * (1.0 + 0.05 * i) for i in range(31))   # 1.0 .. 2.5 x layer 1's
FP_MAP = [(m, *fixed_point_map(m)) for m in FP_MAP_GRID]
_fin = [r for r in FP_MAP if math.isfinite(r[1])]
FP_MAP_MIN = min(_fin, key=lambda r: r[1] - r[0]) if _fin else None    # (m, m_new, climb min)
FP_MAP_EXCESS_MIN = (FP_MAP_MIN[1] - FP_MAP_MIN[0]) if FP_MAP_MIN else None   # kg; > 0: no crossing


def map_min_excess(chain="FULL", snaps=None, t_station=None, n=30):
    """The least excess (step(m) - m, kg) of the map pd.size_design() iterates,
    by golden section over 1.0 .. 2.5 x layer 1's fixed-point mass: a fixed
    point exists where it is <= 0 (the step is convex in m on this aircraft:
    the climb term grows faster than the station term shrinks). Returns
    (excess, m at the minimum)."""
    lo, hi = FP_MAP_GRID[0], FP_MAP_GRID[-1]
    phi = (math.sqrt(5.0) - 1.0) / 2.0

    def e(m):
        return fixed_point_map(m, chain, snaps, t_station)[0] - m
    x1, x2 = hi - phi * (hi - lo), lo + phi * (hi - lo)
    f1, f2 = e(x1), e(x2)
    for _ in range(n):
        if f1 <= f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - phi * (hi - lo)
            f1 = e(x1)
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + phi * (hi - lo)
            f2 = e(x2)
    return (f1, x1) if f1 <= f2 else (f2, x2)


def longest_closing_station(chain="FULL", n=12, snaps=None):
    """The longest on-station time for which the next iteration's map still
    has a fixed point (its least excess <= 0): bisection between zero and the
    DESIGN station time pd sizes for. Cross-checked against pd.size_design() in selfcheck()."""
    lo, hi = 0.0, T_DESIGN_H
    if map_min_excess(chain, snaps, hi)[0] <= 0.0:
        return hi
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if map_min_excess(chain, snaps, mid)[0] <= 0.0:
            lo = mid
        else:
            hi = mid
    return lo


MAP_MIN_EXCESS, MAP_MIN_M = map_min_excess()                 # kg, kg (> 0: no fixed point)
MAP_MIN_CLIMB_MIN = fixed_point_map(MAP_MIN_M)[1]            # min, the climb at that mass
T_CLOSING_MAX = T_DESIGN_H if SIZED_NEXT is not None else longest_closing_station()
# pd.size_design() just past that station, where the map has NO fixed point: if
# it still returns a state, that state is spurious (it ran out of iterations)
T_SPURIOUS_PROBE = T_CLOSING_MAX + 0.01 if SIZED_NEXT is None else None      # h
_sp = size_design_next(T_SPURIOUS_PROBE) if T_SPURIOUS_PROBE is not None else None
SPURIOUS = ((T_SPURIOUS_PROBE, _sp["m"], fixed_point_map(_sp["m"], "FULL", None, T_SPURIOUS_PROBE)[0] - _sp["m"],
             map_min_excess("FULL", None, T_SPURIOUS_PROBE)[0]) if _sp is not None else None)


def next_fixed_point_summary(s):
    """(MTOW kg, S m^2, b m, pack kg continuous, 'SxP' as built) or None."""
    if s is None:
        return None
    return (s["m"], s["S"], math.sqrt(pd.AR * s["S"]), s["m_pack"], f"{s['pack']['S']}S{s['pack']['P']}P")


NEXT_FIXED_POINT = next_fixed_point_summary(SIZED_NEXT)
NEXT_FIXED_POINT_R_SYS_16 = next_fixed_point_summary(SIZED_NEXT_R_SYS_16)
SIZED_COMPOSED = SIZED_NEXT     # v1's name for the same thing (audit_crosscheck C-17 reads it)


# ═════════════════════════════════════════ 4. launch and recovery at the mass
def launch_rail_l1(m):
    """Layer 1's launch case (sea level, pd's stroke)."""
    return pd.launch_case(m=m)


P_DESIGN_OPS = (ops.P_DESIGN_FRAC * ops.P_WORK_MAX_BARG * ops.PA_PER_BAR) if have("ops") else None
P_WORK_OPS = (ops.P_WORK_MAX_BARG * ops.PA_PER_BAR) if have("ops") else None


def launch_ops(m):
    """`ops`'s adopted launcher at its design corner at mass m: the reservoir
    charge it needs, the peak g, the true-viscosity climb gradient at release,
    and the stored energy of that charge."""
    if not have("ops"):
        return None
    h, dT = ops.LAUNCH_CORNER
    p0, run, lc = ops.launch_on(h, dT, 0.0, m)
    grad = ops.launch_grad_true_mu(h, dT, m)[0]
    W_isen, brode = ops.stored_energy(p0, ops.V_RES, lc["p"])
    return dict(p0=p0, run=run, lc=lc, grad=grad, E_stored=W_isen, KE=0.5 * m * lc["V_exit"] ** 2,
                p_ok=p0 <= P_DESIGN_OPS, p_rated=p0 <= P_WORK_OPS,
                g_ok=run["n_pk"] <= pd.CAT_G_MAX, grad_ok=grad >= pd.CAT_CLIMB_GATE)


LAUNCH_L1_AT_L1 = launch_rail_l1(pd.MTOW)
LAUNCH_L1_AT_C = launch_rail_l1(MTOW_COMPOSED)
LAUNCH_OPS_AT_L1 = launch_ops(pd.MTOW)
LAUNCH_OPS_AT_C = launch_ops(MTOW_COMPOSED)
LAUNCH_OPS_OK_C = (LAUNCH_OPS_AT_C is not None and LAUNCH_OPS_AT_C["p_ok"] and LAUNCH_OPS_AT_C["g_ok"]
                   and LAUNCH_OPS_AT_C["grad_ok"])

AIRBAG_STROKE_SD = sd.airbag_stroke()          # m — v^2 / (2 g_allow g eta): mass-free


def airbag(m, v=None, h0=None):
    """`rec`'s ADOPTED bag, as built (A-50 closed: no retract, height
    rec.AIRBAG_H0_ADOPTED, the ball rec.PROUD_LAND below the belly), landing
    mass m at sink v: rec.size_vent()'s best vent, the peak g, the stroke used
    and whether it holds rec's own criterion (the residual pad UNDER the proud
    ball at the bottom of the stroke, rec._bag_ok)."""
    if not have("rec"):
        return None
    v = rec.V_SINK if v is None else v
    h0 = rec.AIRBAG_H0_ADOPTED if h0 is None else h0
    r = rec.size_vent(m, v, h0)
    ok = rec._bag_ok(r, rec.GIMBAL_G_LAND, rec.PROUD_LAND)
    return dict(r=r, ok=ok, v=v, h0=h0)


AIRBAG_AT_REC = airbag(rec.M_TOTAL_REC) if have("rec") else None   # the mass rec built it for
AIRBAG_AT_L1 = airbag(pd.MTOW)
AIRBAG_AT_C = airbag(MTOW_COMPOSED)
# the adopted bag's own sizing (rec._size_airbags: proud ball, every corner incl. hot-high) at the composed mass
AIRBAG_H0_NEED_C = (rec._airbag_sizing(MTOW_COMPOSED, rec.V_SINK, rec.PROUD_LAND, hot_high=True)[0]
                    if have("rec") else None)
REC_TOL_KG = 0.02 * (rec.M_REC if have("rec") else 1.0)     # 2 %: rec's own CONV_TOL_FRAC class
CANOPY_S_C = rec.canopy_area(MTOW_COMPOSED) if have("rec") else sd.canopy_area(MTOW_COMPOSED)


# ═══════════════════════════════════════════════ 5. not-to-exceed growth
# Dead mass added at a station, with the recovery hardware frozen: the canopy
# keeps the area it was built with, so the sink grows as sqrt(m / m_built)
# (rec's canopy is linear in mass), and the bag keeps rec's as-built height.
# Two bases:
#   A. the layer-1 aircraft as frozen, on layer 1's own mission chain and
#      stations, against the layer-3 hardware (ops's rail, rec's bag as built
#      for rec's own mass) — the budget layer 1 actually left;
#   B. the composed aircraft on the full layer-3 chain — the margins now
#      (negative: the gate is already exceeded, and the figure is what must
#      come OFF).
# Location-free gates: on-station, catapult, airbag. The balance gates depend
# on where the mass goes and are solved in closed form (below).
DM_SPAN = 40.0                                   # kg, the search half-width for the bisections
N_BISECT = 16                                    # halvings of 2 x DM_SPAN: ~1 g resolution


def _bisect_dm(ok, lo=-DM_SPAN, hi=DM_SPAN, n=N_BISECT):
    """Largest dm in [lo, hi] with ok(dm) true, for a gate that holds below a
    threshold and fails above it. Returns (dm, status)."""
    if not ok(lo):
        return lo, "fails at every mass searched"
    if ok(hi):
        return hi, "holds at every mass searched"
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo, "bisected"


def balance_interval(cases_rows, x):
    """[lo, hi] kg of dead mass at station x (m) that keeps every fit inside
    both static-margin gates: aft SM >= SM_GATE and fwd SM <= SM_GATE_HI.
    Closed form: the CG fraction of fit i is (M_i c_i + dm f) / (M_i + dm),
    so each gate is linear in dm. Clipped to +/-DM_SPAN; (lo > hi) = empty."""
    f = pd.cg_frac(x)
    L_aft = X_NP - SM_GATE
    L_fwd = X_NP - SM_GATE_HI
    lo, hi = -DM_SPAN, DM_SPAN
    for rows in cases_rows:
        M, xc, _ = pd.statement(rows)
        c = pd.cg_frac(xc)
        lo = max(lo, -M)
        a, b = f - L_aft, M * (L_aft - c)          # aft: dm a <= b
        if a > 0:
            hi = min(hi, b / a)
        elif a < 0:
            lo = max(lo, b / a)
        elif b < 0:
            return DM_SPAN, -DM_SPAN
        a, b = f - L_fwd, M * (L_fwd - c)          # fwd: dm a >= b
        if a > 0:
            lo = max(lo, b / a)
        elif a < 0:
            hi = min(hi, b / a)
        elif b > 0:
            return DM_SPAN, -DM_SPAN
    return lo, hi


def _balance_ok(cases_rows, x, z):
    def ok(dm):
        cgs = [pd.cg_frac(pd.statement(list(rows) + [("growth", dm, x, z, "growth")])[1])
               for rows in cases_rows]
        return X_NP - max(cgs) >= SM_GATE - 1e-12 and X_NP - min(cgs) <= SM_GATE_HI + 1e-12
    return ok


def growth_table(base_m, chain, m_canopy, cases_rows, stations):
    """Not-to-exceed growth on one base. Returns (location-free gates,
    catapult sub-gates, balance rows [(station, x, (lo, hi))])."""
    def g_on(dm):
        return endurance(base_m + dm, chain)[0] >= T_REQ_H

    memo = {}

    def cat(dm):
        if dm not in memo:
            r = launch_ops(base_m + dm)
            memo[dm] = (r["p_ok"], r["g_ok"], r["grad_ok"])
        return memo[dm]

    def g_bag(dm):
        m = base_m + dm
        return airbag(m, v=rec.V_SINK * math.sqrt(m / m_canopy))["ok"]
    loc = [("on-station >= %.1f h" % T_REQ_H, _bisect_dm(g_on))]
    parts = []
    if have("ops"):
        for i, lbl in enumerate(("reservoir charge <= design", "peak g <= CAT_G_MAX",
                                 "climb gradient >= gate")):
            parts.append((lbl, _bisect_dm(lambda dm, i=i: cat(dm)[i])))
        worst = min(parts, key=lambda p_: p_[1][0])[1]         # the catapult holds while all three do
        loc.append(("catapult (ops rail at its corner)", worst))
    if have("rec"):
        loc.append(("airbag (rec's bag as built)", _bisect_dm(g_bag)))
    bal = [(lbl, x, balance_interval(cases_rows, x)) for lbl, x, z in stations]
    return loc, parts, bal


def _stations_of(comp):
    return (("pack (pack group station)", row_x(comp, R_PACK), pd.Z_PACK),
            ("airframe (wing row station)", row_x(comp, R_WING), pd.Z_WING),
            ("empennage (tail row station)", row_x(comp, R_TAIL), pd.Z_TAIL),
            ("nose (pd.X_BALLAST)", pd.X_BALLAST, 0.0))


GROWTH_STATIONS_L1 = _stations_of(ZERO)
GROWTH_STATIONS = _stations_of(COMPOSED)
M_CANOPY_BUILT = rec.M_TOTAL_REC if have("rec") else pd.MTOW    # the mass rec built its canopy for
GROWTH_L1 = growth_table(pd.MTOW, "L1", M_CANOPY_BUILT, [c["rows"] for _, c in CASES_ZERO],
                         GROWTH_STATIONS_L1)
GROWTH_C = growth_table(MTOW_COMPOSED, "FULL", MTOW_COMPOSED, [c["rows"] for _, c in CASES],
                        GROWTH_STATIONS)


def balance_margin(interval):
    """Signed kg on the balance gates for growth at a station: the headroom
    (hi) when zero growth is inside the interval, else minus the shortfall to
    the nearest edge (the ballast the station needs, or the mass it must shed).
    None when no mass at that station restores both gates."""
    lo, hi = interval
    if lo > hi:
        return None
    if lo <= 0.0 <= hi:
        return hi
    return -(lo if lo > 0 else -hi)


def gate_ranking(growth, per_station=True):
    """[(gate, kg, station)] sorted, smallest first. Per station (the NTE
    question on base A), or with the balance gate at its CHEAPEST station
    (the exceedance question on base B: the least mass that restores it)."""
    loc, _, bal = growth
    out = [(g, v[0], "") for g, v in loc]
    margins = [(lbl, balance_margin(iv)) for lbl, x, iv in bal if balance_margin(iv) is not None]
    if per_station:
        out += [("static-margin gates", m, lbl) for lbl, m in margins]
    elif margins:
        lbl, m = max(margins, key=lambda t: t[1])
        out.append(("static-margin gates", m, lbl))
    return sorted(out, key=lambda t: t[1])


RANKING_L1 = gate_ranking(GROWTH_L1, True)
RANKING_C = gate_ranking(GROWTH_C, False)
FIRST_GATE_L1 = RANKING_L1[0]
FIRST_GATE = RANKING_C[0]
NTE_ONSTATION = GROWTH_C[0][0][1][0]                     # kg (negative: must come off)
NTE_ONSTATION_L1 = GROWTH_L1[0][0][1][0]                 # kg of growth layer 1 left
NTE_ONSTATION_L1_FULL = _bisect_dm(lambda dm: endurance(pd.MTOW + dm, "FULL")[0] >= T_REQ_H)[0]
NTE_CATAPULT = [v[0] for g, v in GROWTH_C[0] if g.startswith("catapult")][0] if have("ops") else None
NTE_AIRBAG = [v[0] for g, v in GROWTH_C[0] if g.startswith("airbag")][0] if have("rec") else None
BALLAST_NOSE_C = balance_margin([iv for lbl, x, iv in GROWTH_C[2] if lbl.startswith("nose")][0])


# ═══════════════════════════════════════════════════ adjudications
ADJ_SAME_KG = 0.001    # kg: two claims within the listing's 1 g resolution are the same number


def adjudications():
    """(item, claimants, adopted, rejected alternative, kg difference rejected -
    adopted, reason). Every row is substituted exactly once; the rejected
    alternative is published, not discarded."""
    out = []
    if have("lam") and have("flutter"):
        dw = fl.M_WING_TOTAL - lam.M_WING_ROW
        dt = fl.M_TAIL_TOTAL - lam.M_TAIL_ROW
        servo_txt = (f"flutter's rows carry {fl.SERVOS_IN_ROWS:.3f} kg of servos (v1: {fl.V1_SERVOS_IN_ROWS:.3f}); "
                     f"its modal models carry the servos as point masses of {fl.SERVO_EACH:.3f} kg each")
        for item, d in (("wing row", dw), ("tail row", dt)):
            same = abs(d) <= ADJ_SAME_KG
            out.append((item, "lam, flutter", "ADOPTED lam", f"flutter M_{item.split()[0].upper()}_TOTAL", d,
                        (f"CONVERGED: flutter integrates lam's row ({d*1000:+.2f} g, its own strip "
                         f"integration), so there is nothing to choose; "
                         if same else "lam lays the structure ply by ply on B-basis allowables; flutter's row "
                         "is a stiffness model's mass; ") + servo_txt))
    if have("lam") and have("loft"):
        loft_alt = loft.POD_MASS_LOFT - M_POD_COMPOSED
        out.append(("pod row", "lam (laminate), loft (length, fillet, own areal pod), rec (bay stretch)",
                    "ADOPTED lam's laminate on loft's length and drawn area + loft's fillet", "loft POD_MASS_LOFT",
                    loft_alt,
                    f"lam sizes the shell on the frame-bay buckling case ({lam.POD['cand'][0]}+{lam.POD['cand'][0]} "
                    f"ply / {lam.POD['cand'][1]*1000:.0f} mm PMI, above its floor); loft's pod is an areal estimate "
                    f"at the floor gauge. lam lays it on pd's {pd.L_POD:.3f} m; loft owns the length (A-11) and "
                    f"stretches it {DL_POD:+.3f} m, priced here at lam's {POD_KG_M_LAM:.3f} kg/m "
                    f"({POD_STRETCH_KG:.3f} kg; {POD_STRETCH_KG_PD:.3f} kg at pd's POD_SHELL_KG_M). rec's own "
                    f"stretch ({REC_STRETCH_M:+.3f} m, {REC_STRETCH_KG:.3f} kg at pd's rate) is the minimum "
                    f"its bay needs and is inside loft's; rejected (difference "
                    f"{REC_STRETCH_KG - POD_STRETCH_KG:+.3f} kg). lam's shell is laid on its CITED snapshot of "
                    f"loft's area ({lam.A_POD_WET:.3f} m^2); loft now draws {loft.SWET['pod']:.3f} m^2 (the "
                    f"proud-ball nose, A-50): {POD_AREA_DELTA_KG:+.3f} kg at lam's areal mass, owner loft (A-10)"))
    if have("lam") and have("install"):
        out.append(("pack mounting (A-8/A-9 closed by lam + install)", "install (hardware), lam (keel, frames)",
                    "ADOPTED install.PACK_STRUCT_MASS = lam.M_KEEL_LAM + install.M_PACK_HARDWARE",
                    "lam's retention frames added to the mounting row as well", lam.M_RETENTION_FRAMES_LAM
                    if hasattr(lam, "M_RETENTION_FRAMES_LAM") else 0.0,
                    f"lam's keel {lam.M_KEEL_LAM:.3f} kg + install's rails, straps and latches "
                    f"{install.M_PACK_HARDWARE:.3f} kg = {install.PACK_STRUCT_MASS:.3f} kg; the two retention "
                    f"frames are lam's, inside lam.M_POD_LAM (the pod row) — counted there once"))
        out.append(("motor bulkhead", "install (motor row), lam (pod row)", "ADOPTED install",
                    "lam's pusher/motor bulkhead", LAM_MOTOR_BULKHEAD - install.BULKHEAD["mass"],
                    "one bulkhead exists; install sized it for the mount's modes, so lam's is removed "
                    "from the pod row when install is active"))
    if have("prop") and have("install"):
        out.append(("propeller", "prop, install (inside its motor group)", "ADOPTED prop", "install PROP_MASS_INST",
                    install.PROP_MASS_INST - prop.PROP_MASS_BUILT,
                    f"install re-exports prop's {prop.PROP_D_IN:.0f} in blade; claimed once, by prop"))
        out.append(("motor", "prop (R-PD-MOTOR solved), pd (torque rule)", "ADOPTED prop",
                    "pd MOTOR_MASS", pd.MOTOR_MASS - prop.MOTOR_MASS,
                    "prop solves the R-PD-MOTOR motor on its own torque scaling; install carries the same "
                    "figure; layer 1's rule is the U11 x MOTOR_POWER_FACTOR"))
    if have("install"):
        out.append(("ESC heatsink + ram duct", "install (ITEMS), pd (ESC_HEATSINK_MASS snapshot)",
                    "ADOPTED install, REPLACING pd's part", "v1 mass: install's figure ADDED on top",
                    install.M_HEATSINK + install.M_DUCT,
                    "layer 1 now carries the heatsink inside MOTOR_GROUP_MASS_U11 (A-7 closed), so the "
                    "substitution replaces pd's part; v1 of this file added it to the mount, which on the "
                    "re-baselined layer 1 is a double count of the value shown"))
        out.append(("pack group (pack + mounting rows)", "install", "ADOPTED install's build-up",
                    f"layer 1's {pd.PACK_CELL_FRAC:.3f} cell fraction + {pd.STRUCT_PACK_FRAC:.4f} mount fraction",
                    -install.PACK_GROUP_DELTA,
                    f"a geometric build-up of the same {pd.PACK['n']} cells (cell fraction "
                    f"{install.PACK_CELL_FRAC_BUILT:.4f} as built) against the v1 snapshot"))
    if have("install") and have("sys"):
        inst_bus = _row_of(install.ITEMS["bus_group"], "HV bus")
        out.append(("propulsion bus (A-45 closed by sys)", "install (bus group, owner of the rule), sys (the loom)",
                    "ADOPTED sys.HARNESS_COMPOSED_KG: sys's loom carries install's cable as install builds it",
                    "install's HV bus row added on top", inst_bus,
                    f"sys.HARNESS_BUS_KG {sysm.HARNESS_BUS_KG:.3f} kg = install's HV bus {inst_bus:.3f} kg; "
                    f"the row is read whole (sys.HARNESS_COMPOSED_KG {sysm.HARNESS_COMPOSED_KG:.3f} kg = loom "
                    f"{sysm.HARNESS_MASS_KG:.3f} + umbilical {sysm.UMBILICAL_MASS_KG:.3f}); nothing is subtracted"))
        out.append(("12S avionics feed", "install (bus group), sys (pack -> PDU hotel feed)", "ADOPTED sys",
                    "install's feed added as well", INSTALL_AV_FEED,
                    "one feed from the pack to the hotel converter; sys routes the hotel, so its run stands"))
        out.append(("harness loom architecture (R-SYS-16)", "sys", "ADOPTED the centralised 8 V loom (drawn)",
                    "sys's 24 V remote-regulation loom", HARNESS_ALT_R_SYS_16,
                    f"R-SYS-16 is OPEN (a supply-voltage acceptance on the built loom); until it closes "
                    f"the drawn loom is composed and the lighter one is a lever (section 3 prices it)"))
    if have("ops"):
        out.append(("ground-power umbilical", "ops (in pd's harness row)", "ADOPTED ops",
                    "v1 mass: ops's +0.03 added to the row", UMB_L1,
                    f"layer 1's harness row now carries it (pd: 'sys 1.611 + ops 0.030'); ops's "
                    f"DELTA_HARNESS is {ops.DELTA_HARNESS:+.3f} kg, so the part converges"))
    if have("env") and have("install"):
        out.append(("pack heater film", "install (pack module), env (heater power)", "ADOPTED install",
                    "env's ENV_MASS_ROWS film line added to the heater row", env.M_HEATER_FILM_INSTALL,
                    "one film; its mass is install's kg/m^2 x area inside the pack module; layer 1's heater "
                    f"row excludes it and so does env's HEATER_ROW_KG ({env.HEATER_ROW_KG:.3f} kg)"))
        out.append(("pack foam", "install (foam row at env's thickness), env (delta on it)",
                    "ADOPTED install's foam row, env's delta on it", "removing install's whole foam row",
                    -install.M_FOAM,
                    f"install already lays env's {env.INS_T_ADOPTED*1000:.0f} mm (install INS_T "
                    f"{install.INS_T*1000:.0f} mm), so env's FOAM_MASS_DELTA is {env.FOAM_MASS_DELTA:+.3f} kg; "
                    f"a {-install.M_FOAM:+.3f} kg foam 'delta' is install's entire foam row and is not a change"))
    if have("dyn") and have("flutter"):
        out.append(("servos", "dyn (row), flutter (modal point masses)", "ADOPTED dyn", "flutter 5 x SERVO_EACH",
                    5 * fl.SERVO_EACH - dyn.ACTUATION_MASS,
                    "dyn selects each servo on its hinge moment at V_D; flutter's point masses are layer 1's "
                    "average (pd.SERVO_MASS / 5) and are no longer inside its rows"))
    if have("isr"):
        out.append(("gimbal row", "isr (a band of three turrets)", "ADOPTED isr GIMBAL_MASS_N6 (R-ISR-6 closed)",
                    "isr GIMBAL_MASS_ZOOM", isr.GIMBAL_MASS_ZOOM - isr.GIMBAL_MASS_N6,
                    f"the operator adopted the N6; the fixed-85 mm fit would be "
                    f"{isr.GIMBAL_MASS_FIXED85 - isr.GIMBAL_MASS_N6:+.2f} kg"))
    if have("env"):
        out.append(("Starlink cold radome box", "env (kit)", "NOT in the baseline (a theatre kit)",
                    "fitted", env.M_STARLINK_BOX, "a cold-theatre kit item; its endurance cost is in section 6"))
    if have("rec"):
        out.append(("recovery row", "rec", "ADOPTED rec, RE-CONVERGED at the composed mass",
                    "rec M_REC (at rec's own suspended mass)", rec.M_REC - M_REC_COMPOSED,
                    f"the canopy is sized by the mass it lowers; rec converged on {rec.M_TOTAL_REC:.2f} kg "
                    f"(layer 1's airframe + its own delta). Layer 1's row ({pd.REC_FRAC * pd._SIZED['m']:.3f} kg) "
                    f"is REC_FRAC x pd._SIZED['m'], not x MTOW (rec's finding, confirmed)"))
    return out


ADJUDICATIONS = adjudications()


def claim_registry(comp=None):
    """[(row, part, owner)] for every substituted part — the proof that every
    part is claimed at most once and every row appears once."""
    comp = COMPOSED if comp is None else comp
    out = []
    for row, ps in comp["parts"]:
        for p in ps:
            if p[2] is not None:
                out.append((row, p[0], p[2]))
    return out


REGISTRY = claim_registry()


# ─────────────────────────────── RE-BASELINE 2 CONVERGENCE (numbers)
# This file owns the composed statement. Layer 1 now carries every build-up as
# a snapshot, so the composed figures SHOULD sit near layer 1's; the difference
# is how far the layer-3 re-run moved. Tolerances are decisions — ASSUMED:
CONV_TOL_MTOW_FRAC = 0.02      # of pd.MTOW: the class of rec's and ops's 2% bands
CONV_TOL_SM = 0.01             # of MAC on the aft static margin
CONV_TOL_T_FRAC = 0.025        # of the on-station time: prop's band on the same figure
CONV_TOL_I_FRAC = 0.05         # of dyn's I_xx
CONV_TOL_REC_FRAC = rec.CONV_TOL_FRAC if have("rec") else CONV_TOL_MTOW_FRAC   # rec's own band


def convergence_rows():
    """(figure, unit, composed, layer-1 figure, tolerance, within?)."""
    out = [("MTOW, full set", "kg", MTOW_COMPOSED, pd.MTOW, CONV_TOL_MTOW_FRAC * pd.MTOW),
           ("aft static margin, governing", "MAC", SM_AFT_GOVERNING, pd.static_margin_aft(), CONV_TOL_SM),
           ("on station, full layer-3 chain", "h", T_ONSTATION_COMPOSED, pd.T_ONSTATION_AVAIL,
            CONV_TOL_T_FRAC * pd.T_ONSTATION_AVAIL),
           ("recovery row", "kg", M_REC_COMPOSED, row_kg(ZERO, R_REC), CONV_TOL_REC_FRAC * row_kg(ZERO, R_REC))]
    if INERTIA_ZERO is not None:
        out.append(("roll inertia I_xx (dyn's model)", "kg m^2", INERTIA_COMPOSED["Ixx"], dyn.I_XX,
                     CONV_TOL_I_FRAC * dyn.I_XX))
    return [(f, u, a, b, tol, abs(a - b) <= tol) for f, u, a, b, tol in out]


CONVERGENCE = convergence_rows()
N_CONVERGED = sum(1 for r in CONVERGENCE if r[5])


# ═══════════════════════════════════════════════════════════ reports
def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


def _wrap(text, indent="  ", hang="      ", width=LISTING_W):
    words, line = text.split(), indent
    for w in words:
        if len(line) + len(w) + 1 > width and line.strip():
            print(line.rstrip())
            line = hang
        line += w + " "
    print(line.rstrip())


def siblings_report():
    print("=" * LISTING_W)
    print("FISCHER 26E — LAYER 3 WAVE 2 `mass`: THE COMPOSED WEIGHT STATEMENT (re-baseline 2)")
    print("=" * LISTING_W)
    _wrap(f"layer 1 sized {MTOW:.3f} kg, {S_REF:.2f} m^2, {pd.PACK['S']}S{pd.PACK['P']}P for "
          f"{T_REQ_H:.1f} h on station, with the v1 layer-3 build-ups carried as CITED snapshots; "
          f"this file composes the re-run build-ups over it.")
    _wrap(f"siblings imported (guarded): {', '.join(FOUND) if FOUND else 'none'}")
    print(f"  absent or failed to import: {', '.join(MISSING) if MISSING else 'none'}")
    for t, why in NOT_IMPORTED:
        _wrap(f"not imported by design: {t} — {why}")
    print(f"  revisions composed: {', '.join(ALL_REVISIONS)}")


def claims_report():
    _hdr("1. THE DECOMPOSITION AND THE CLAIMS — every part built from pd symbols, owned once")
    print(f"  {'pd.MASS_ITEMS row / part':46s}{'L1 kg':>8s} {'owner':>8s}{'kg':>8s}{'delta':>8s}  basis")
    for row, ps in COMPOSED["parts"]:
        if len(ps) == 1 and ps[0][0] == row:
            p = ps[0]
            print(f"  {row[:46]:46s}{p[1]:8.3f} {(p[2] or '-'):>8s}{p[3]:8.3f}{p[3]-p[1]:+8.3f}  {p[5]}")
            continue
        print(f"  {row}")
        for label, l1, owner, new, b1, b2 in ps:
            print(f"    {label[:44]:44s}{l1:8.3f} {(owner or '-'):>8s}{new:8.3f}{new-l1:+8.3f}  {b2}")
    _wrap(f"  {len(REGISTRY)} parts substituted; every (row, part) owned by exactly one module "
          f"(asserted); unowned parts keep layer 1's value. The zero-revision decomposition "
          f"reproduces pd.MTOW and pd.cg_envelope() to machine precision (asserted).")


def statement_report():
    _hdr("2. THE COMPOSED WEIGHT STATEMENT — full set, loft's as-packed stations")
    print(f"  {'row':44s}{'L1 kg':>8s}{'kg':>8s}{'delta':>8s}{'x m':>8s}{'z m':>7s}{'%MAC':>7s}")
    for (n0, m0, x0, z0, b0), (n1, m1, x1, z1, b1) in zip(ZERO["rows"], COMPOSED["rows"]):
        print(f"  {n1[:44]:44s}{m0:8.3f}{m1:8.3f}{m1-m0:+8.3f}{x1:8.3f}{z1:7.3f}{pd.cg_frac(x1):7.1%}")
    print(f"  {'MTOW, full set':44s}{ZERO['m']:8.3f}{MTOW_COMPOSED:8.3f}{DMTOW_COMPOSED:+8.3f}"
          f"{COMPOSED['x']:8.3f}{COMPOSED['z']:7.3f}{COMPOSED['cg']:7.1%}")
    print()
    print(f"  HEADLINE: the composed MTOW is {MTOW_COMPOSED:.2f} kg, {DMTOW_COMPOSED:+.2f} kg "
          f"({DMTOW_COMPOSED/MTOW:+.1%}) on layer 1's {MTOW:.2f} kg.")
    if have("rec"):
        _wrap(f"  The recovery system is re-converged at that mass: {M_REC_COMPOSED:.3f} kg "
              f"(rec published {rec.M_REC:.3f} kg at its own {rec.M_TOTAL_REC:.2f} kg).")
    if have("install"):
        _wrap(f"  motor group {M_MOTOR_GROUP_COMPOSED:.4f} kg = install's ITEMS sum "
              f"{install.MOTOR_GROUP_MASS:.4f} kg (heatsink + duct inside it, counted once).")
    print()
    print("  DELTA BY MODULE against the pd.MASS_ITEMS rows it replaces")
    pub = published_deltas()
    print(f"  {'module':9s}{'as composed':>12s}{'published':>11s}  the module's own symbol")
    for t in ALL_REVISIONS:
        rows = sorted({row for row, part, owner in REGISTRY if owner == t})
        p = pub.get(t)
        ptxt = f"{p[0]:+11.3f}" if p else f"{'-':>11s}"
        _wrap(p[1] if p else "", indent=f"  {t:9s}{DELTA_BY_MODULE[t]:+12.3f}{ptxt}  ", hang=" " * 34)
        _wrap("rows: " + "; ".join(rows), indent=" " * 34, hang=" " * 34)
    tot = sum(DELTA_BY_MODULE.values())
    print(f"  {'TOTAL':9s}{tot:+12.3f}             = composed MTOW - layer 1 MTOW {DMTOW_COMPOSED:+.3f} kg")
    print()
    print("  BASIS MIX BY MASS")
    print(f"  {'basis':12s}{'layer 1 kg':>12s}{'share':>8s}{'composed kg':>13s}{'share':>8s}")
    for b in BASES:
        print(f"  {b:12s}{BASIS_MIX_L1[b]:12.3f}{BASIS_MIX_L1[b]/ZERO['m']:8.1%}{BASIS_MIX[b]:13.3f}"
              f"{BASIS_MIX[b]/MTOW_COMPOSED:8.1%}")


def published_deltas():
    """{tag: (value, 'symbol')} — each module's own published delta, imported,
    for comparison with the delta as composed here (scopes differ where named)."""
    out = {}
    if have("prop"):
        out["prop"] = (prop.PROP_MASS_DELTA + prop.MOTOR_MASS_DELTA,
                       "prop.PROP_MASS_DELTA + MOTOR_MASS_DELTA (propeller and motor parts)")
    if have("install"):
        out["install"] = (install.PACK_GROUP_DELTA + install.MOTOR_GROUP_DELTA,
                          "install.PACK_GROUP_DELTA + MOTOR_GROUP_DELTA (incl. prop's motor and blade; "
                          "excl. the bus, which install publishes against no row)")
    if have("dyn"):
        out["dyn"] = (dyn.ACTUATION_MASS_DELTA, "dyn.ACTUATION_MASS_DELTA")
    if have("sys"):
        out["sys"] = (sysm.HARNESS_DELTA_KG, "sys.HARNESS_DELTA_KG (install's bus inside, as install builds it)")
    if have("rec"):
        out["rec"] = (rec.DELTA_REC, "rec.DELTA_REC (at rec's own converged mass)")
    if have("env"):
        out["env"] = (env.HEATER_ROW_DELTA_KG + env.FOAM_MASS_DELTA,
                      "env.HEATER_ROW_DELTA_KG + FOAM_MASS_DELTA")
    if have("isr"):
        out["isr"] = (isr.GIMBAL_MASS_DELTA_N6, "isr.GIMBAL_MASS_DELTA_N6")
    if have("lam"):
        out["lam"] = (lam.MASS_DELTA_TOTAL, "lam.MASS_DELTA_TOTAL (incl. its keel, rejected here, and its "
                                            "motor bulkhead, removed)")
    if have("loft"):
        out["loft"] = (loft.POD_MASS_DELTA, "loft.POD_MASS_DELTA (its whole areal pod, rejected; its length "
                                            "and fillet kept)")
    if have("ops"):
        out["ops"] = (ops.DELTA_HARNESS, "ops.DELTA_HARNESS")
    return out


def adjudication_report():
    _hdr("3. ADJUDICATIONS — where two modules claim the same hardware (owner once)")
    for item, who, adopted, rejected, diff, why in ADJUDICATIONS:
        print(f"  {item} [{who}]")
        _wrap(f"-> {adopted}", indent="      ", hang="        ")
        _wrap(f"rejected: {rejected}, {diff:+.3f} kg against the adopted value", indent="      ", hang="        ")
        _wrap(why, indent="      ", hang="      ")
    if have("sys"):
        _wrap(f"  had R-SYS-16's loom been adopted, MTOW {MTOW_COMPOSED + HARNESS_ALT_R_SYS_16:.2f} kg "
              f"(before the recovery system re-converges on it)")


def cg_report():
    _hdr("4. CG ENVELOPE — composed, every pd.cg_cases() fit, against layer 2's neutral point")
    x_np = X_NP
    _wrap(f"  neutral point (sd.neutral_point) {x_np:.2%} MAC; loft's pod gives {X_NP_LOFT:.2%} "
          f"(reported, not adopted: layer 2 owns the NP)")
    print(f"  {'fit':46s}{'L1 kg':>8s}{'L1 %MAC':>9s}{'kg':>8s}{'%MAC':>8s}{'SM':>8s}")
    for (n_, c0), (_, c1) in zip(CASES_ZERO, CASES):
        print(f"  {n_[:46]:46s}{c0['m']:8.2f}{c0['cg']:9.2%}{c1['m']:8.2f}{c1['cg']:8.2%}{x_np-c1['cg']:8.2%}")
    lo0, hi0 = envelope(CASES_ZERO)
    print(f"  envelope layer 1 {lo0:.2%} .. {hi0:.2%} MAC -> composed {CG_FWD_COMPOSED:.2%} .. "
          f"{CG_AFT_COMPOSED:.2%} MAC")
    aft_ok = SM_AFT_COMPOSED >= SM_GATE - 1e-12
    fwd_ok = SM_FWD_COMPOSED <= SM_GATE_HI + 1e-12
    print(f"  on the row stations: aft margin {SM_AFT_COMPOSED:.2%} vs gate {SM_GATE:.0%} -> "
          f"{'MET' if aft_ok else 'FAILED'};  "
          f"fwd {SM_FWD_COMPOSED:.2%} vs limit {SM_GATE_HI:.0%} -> {'MET' if fwd_ok else 'FAILED'}")
    print(f"  layer 1's own aft margin {SM_AFT_L1:.2%} (design target {SM_GATE + pd.SM_DESIGN_MARGIN:.0%}); "
          f"on loft's NP the composed aft margin is {X_NP_LOFT - CG_AFT_COMPOSED:.2%}")
    if SM_AFT_ELEMENT is not None:
        el_ok = SM_AFT_ELEMENT >= SM_GATE - 1e-12
        _wrap(f"  on dyn's element CG (wing in strips, booms and surfaces distributed; servos at their "
              f"surfaces in both models) the most-aft fit sits at {CG_AFT_ELEMENT:.2%} MAC: aft margin "
              f"{SM_AFT_ELEMENT:.2%} -> {'MET' if el_ok else 'FAILED'} ({-SM_ELEMENT_OFFSET:+.2%} against the "
              f"row-station figure)")
        _wrap(f"  GOVERNING aft margin (the more-aft of the two CGs): {SM_AFT_GOVERNING:.2%} against "
              f"{SM_GATE:.0%} -> {'MET' if AFT_GATE_MET else 'FAILED'}")
    _wrap(f"  closure lever (layer 1's): the pack group at x {X_PACK_NOW:.3f} m (loft's station). The most-aft "
          f"pack station that clears the aft gate on the row stations is {X_PACK_CLOSE:.3f} m "
          f"({DX_PACK_CLOSE*1000:+.0f} mm), on the governing CG {X_PACK_CLOSE_GOV:.3f} m "
          f"({(X_PACK_CLOSE_GOV - X_PACK_NOW)*1000:+.0f} mm); with layer 1's {pd.SM_DESIGN_MARGIN:.0%} design "
          f"margin on the rows {X_PACK_CLOSE_DESIGN:.3f} m.")
    if X_PACK_RUN is not None:
        for lbl, x in (("governing gate station", X_PACK_CLOSE_GOV), ("design-margin station", X_PACK_CLOSE_DESIGN)):
            _wrap(f"  loft's feasible pack run is {X_PACK_RUN[0]:.3f} .. {X_PACK_RUN[1]:.3f} m: the {lbl} "
                  + ("is PACKABLE" if x >= X_PACK_RUN[0] - 1e-9 else
                     f"is {(X_PACK_RUN[0] - x)*1000:.0f} mm FORWARD of it — the pack alone cannot reach it; "
                     f"nose ballast or the wing station (R-PD-CG) must"))
    if BALLAST_NOSE_C is not None:
        _wrap(f"  at the nose (x {pd.X_BALLAST:.2f} m) the balance gates "
              + (f"hold with {BALLAST_NOSE_C:+.2f} kg of headroom" if BALLAST_NOSE_C >= 0 else
                 f"need {-BALLAST_NOSE_C:.2f} kg of ballast"))
    print()
    print("  REVISION SWEEP — each module alone, then all (full-set MTOW, most-aft-fit SM)")
    for lbl, m, sm in SWEEP:
        print(f"    {lbl:28s}{m:9.3f} kg   aft SM {sm:7.2%}")


def inertia_report():
    _hdr("5. INERTIA — dyn.inertia_tensor() on the composed statement (full set, body axes)")
    if INERTIA_COMPOSED is None:
        print("  `dyn` absent: no inertia model to evaluate")
        return
    for k in ("Ixx", "Iyy", "Izz", "Ixz"):
        a, b = INERTIA_ZERO[k], INERTIA_COMPOSED[k]
        print(f"  {k:4s} layer 1 {a:8.3f} kg m^2   composed {b:8.3f} kg m^2   ({b/a-1:+.1%})"
              if abs(a) > 1e-9 else f"  {k:4s} layer 1 {a:8.3f}   composed {b:8.3f} kg m^2")
    _wrap(f"  dyn published I_XX {dyn.I_XX:.3f} kg m^2 on layer 1's statement (reproduced above); the "
          f"composed figure is the plant dyn and fcs must fly (A-32): mass {INERTIA_COMPOSED['m']:.2f} kg, "
          f"element CG {INERTIA_COMPOSED['cg_frac']:.2%} MAC.")


def mission_report():
    _hdr("6. THE MISSION AT THE COMPOSED MASS — pd.endurance_at() on four chains")
    print(f"  design point {pd.FIELD_ELEV_DESIGN:,.0f} m field + {pd.H_AGL_DESIGN:,.0f} m AGL, ISA; frozen wing "
          f"{S_REF:.2f} m^2, frozen pack {pd.E_USABLE_WH:,.0f} Wh usable")
    print(f"  prop eta cruise/climb {ETA_CR_BEMT:.3f}/{ETA_CL_BEMT:.3f} (pd {pd.ETA_PROP_CRUISE:.3f}/"
          f"{pd.ETA_PROP_CLIMB:.3f}); sys station hotel {HOTEL_SYS_W:.1f} W (pd {pd.HOTEL_W:.1f} W)")
    print(f"  {'chain':56s}{'at L1 mass':>12s}{'at composed':>13s}{'V TAS':>8s}{'P W':>7s}")
    for c, lbl, a, b in MISSION_TABLE:
        print(f"  {lbl:56s}{a[0]:10.3f} h{b[0]:11.3f} h{b[1]:8.2f}{b[2]:7.0f}")
    print(f"  layer 1 reproduced: {T_L1_REPRO:.6f} h = pd.T_ONSTATION_AVAIL {pd.T_ONSTATION_AVAIL:.6f} h")
    if have("prop"):
        _wrap(f"  A-48: the FULL chain flies prop's motor and ESC losses in cruise (eta_m {ETA_M_CR_PROP:.3f} x "
              f"eta_ESC {ETA_ESC_CR_PROP:.3f} at prop's cruise trim, against layer 1's U11 model and flat "
              f"{pd.ETA_ESC:.2f}); at layer 1's mass and hotel it gives {T_FULL_AT_PROP_POINT:.3f} h against "
              f"prop.T_ONSTATION_FULL {T_ONSTATION_FULL_PROP:.3f} h ({T_FULL_AT_PROP_POINT - T_ONSTATION_FULL_PROP:+.3f} "
              f"h: pd's best-endurance speed against prop's trim speed). REJECTED: the U11 chain, "
              f"{T_ONSTATION_COMPOSED_U11:.3f} h at the composed mass ({T_ONSTATION_COMPOSED_U11 - T_ONSTATION_COMPOSED:+.3f} h).")
    held = T_ONSTATION_COMPOSED >= T_REQ_H
    print(f"  ON STATION AT {MTOW_COMPOSED:.2f} kg: {T_ONSTATION_COMPOSED:.3f} h against the {T_REQ_H:.1f} h "
          f"REQUIREMENT -> {'MET' if held else 'FAILED'}, margin {T_MARGIN_REQ_H*60:+.1f} min "
          f"({T_MARGIN_REQ_H / T_REQ_H:+.1%}); against the {T_DESIGN_H:.3f} h DESIGN point pd sizes for: "
          f"{T_MARGIN_DESIGN_H*60:+.1f} min (layer 1's chain alone: {T_ONSTATION_COMPOSED_L1CHAIN:.3f} h)")
    _wrap(f"  {'shortfall' if T_SHORTFALL_H > 0 else 'margin'} {abs(T_SHORTFALL_H):.2f} h = "
          f"{abs(T_SHORTFALL_H)*60:.0f} min; the {T_REQ_H:.1f} h mission at the composed mass needs "
          f"{ME_COMPOSED['E_req']:,.0f} Wh usable, the frozen pack has {pd.E_USABLE_WH:,.0f} "
          f"({-E_SHORT_WH:+,.0f} Wh)")
    print(f"  sensitivity at the composed mass: {ENDURANCE_SLOPE*60:+.2f} min per kg of growth")
    print()
    print("  PACK GROWTH AT THE FROZEN WING (whole strings; overhead, retention and recovery follow)")
    print(f"  {'strings':>9s}{'MTOW kg':>10s}{'usable Wh':>11s}{'on station h':>14s}")
    for n, m, E, t in PACK_GROWTH_ROWS:
        print(f"  {pd.PACK['S']:>3d}S{n:<4d}{m:10.2f}{E:11,.0f}{t:14.3f}")
    if PACK_CLOSE is not None:
        print(f"  closes at {pd.PACK['S']}S{PACK_CLOSE[0]}P: {PACK_CLOSE_STRINGS:+d} strings, MTOW "
              f"{MTOW_PACK_CLOSED:.2f} kg ({DPACK_CLOSE:+.2f} kg on the composed aircraft), {PACK_CLOSE[3]:.2f} h")
        lcx = launch_ops(MTOW_PACK_CLOSED)
        if lcx:
            print(f"    ...and that aircraft needs {lcx['p0']/ops.PA_PER_BAR:.2f} bar(g) and {lcx['run']['n_pk']:.2f} g "
                  f"on ops's rail at the corner (design {P_DESIGN_OPS/ops.PA_PER_BAR:.1f} bar, {pd.CAT_G_MAX:.1f} g)")
    else:
        _wrap(f"  NO CLOSURE: the on-station time peaks at {PACK_BEST[3]:.2f} h with {PACK_BEST[0]} strings "
              f"({PACK_BEST[1]:.2f} kg) — at the frozen wing the mission has no fixed point")
    if have("env"):
        print(f"  cold-theatre kit: the Starlink radome box adds {env.M_STARLINK_BOX:.3f} kg -> "
              f"{endurance(MTOW_COMPOSED + env.M_STARLINK_BOX)[0]:.2f} h at the design point")
    if have("isr"):
        t_zoom = endurance(MTOW_COMPOSED + isr.GIMBAL_MASS_ZOOM - isr.GIMBAL_MASS_N6)[0]
        t_f85 = endurance(MTOW_COMPOSED + isr.GIMBAL_MASS_FIXED85 - isr.GIMBAL_MASS_N6)[0]
        print(f"  gimbal band (mass only, drag at pd's N6): fixed-85 {t_f85:.2f} h, full zoom {t_zoom:.2f} h")


def next_pd_report():
    _hdr("7. NEXT PD ITERATION — the snapshots the composed statement implies, and the fixed point")
    _wrap("  Each value is the composed row divided by what layer 1 multiplies it by, so that "
          "pd._mass_rows(S_REF, pack, MTOW) with these values returns the composed statement at the "
          "frozen geometry (asserted in selfcheck). Layer 1 adopts them; this file does not edit pd.")
    print(f"  {'pd symbol':24s}{'pd now':>11s}{'implied':>11s}{'delta':>10s}{'%':>8s}  owner")
    for k, v in list(NEXT_PD_SNAPSHOTS.items()) + list(NEXT_PD_CHAIN.items()):
        now = getattr(pd, k)
        pct = f"{(v/now - 1):+8.1%}" if abs(now) > 1e-12 else f"{'-':>8s}"
        print(f"  {k:24s}{now:11.4f}{v:11.4f}{v-now:+10.4f}{pct}  {SNAPSHOT_OWNER.get(k, '-')}")
    _wrap(f"  unchanged (no layer-3 owner): CAT_SHOE_MASS {pd.CAT_SHOE_MASS:.3f} kg, the Starlink, mast, dome and "
          f"avionics rows; ESC_MASS {pd.ESC_MASS:.3f} kg (install keeps the class figure). "
          f"POD_AFT_OF_TE {NEXT_PD_SNAPSHOTS['POD_AFT_OF_TE']:.3f} m is loft's (L_POD "
          f"{NEXT_PD_SNAPSHOTS['POD_L_REF']:.3f} m); the pod is then priced by lam's {POD_KG_M_LAM:.3f} kg/m. "
          f"prop's shaft map (shaft_power_available_bemt) replaces pd.SHAFT_WOT_TABLE on the full chain.")
    if NEXT_PD_MOTOR_CHAIN:
        _wrap("  A-48, the cruise motor x ESC the full chain flies (pd has no cruise-motor symbol: its motor is "
              "the U11 KV/Rm/I0 model; layer 1 adopts prop's losses or these constants): "
              + "; ".join(f"{k} {v:.4f}" for k, v in NEXT_PD_MOTOR_CHAIN.items())
              + f" (pd: flat ETA_ESC {pd.ETA_ESC:.2f}).")
    print()
    print(f"  pd.size_design() WITH THESE IN ITS LOOP — the next fixed point for the DESIGN station time "
          f"{T_DESIGN_H:.3f} h (pd.T_ONSTATION_DESIGN = {T_REQ_H:.1f} h requirement x {1 + pd.ENDURANCE_DESIGN_MARGIN:.2f})")
    for lbl, s in (("full layer-3 chain", SIZED_NEXT), ("layer 1's chain (masses only)", SIZED_NEXT_L1CHAIN),
                   ("full chain + R-SYS-16 loom", SIZED_NEXT_R_SYS_16)):
        if s is None:
            print(f"    {lbl:31s} NO FIXED POINT for {T_REQ_H:.1f} h")
        else:
            _wrap(f"{lbl:31s} MTOW {s['m']:.2f} kg, S {s['S']:.3f} m^2 (b {math.sqrt(pd.AR*s['S']):.2f} m), "
                  f"pack {s['m_pack']:.2f} kg -> {s['pack']['S']}S{s['pack']['P']}P, pack fraction "
                  f"{s['pack_frac']:.1%}, climb {s['mission']['t_climb']/60:.0f} min", indent="    ", hang=" " * 36)
    for lbl, m0, r in PD_SIZE_UNCONVERGED:
        _wrap(f"  NOTE ({lbl}): pd.size_design() returned {m0:.4f} kg after its {PD_SIZE_N_ITER} relaxations, "
              f"{r*1000:+.3f} g from a fixed point on its own map (the map is near-tangent); the row above is "
              f"that map's crossing, bisected (UPSTREAM FINDING).")
    print()
    print("  THE MAP pd.size_design() ITERATES, full chain (one step: trial mass -> the mass its rows sum to)")
    print(f"  {'trial kg':>10s}{'-> kg':>10s}{'excess kg':>11s}{'climb min':>11s}")
    for i, (m, m_new, tc) in enumerate(FP_MAP):
        if i % 3 == 0 or (FP_MAP_MIN is not None and m == FP_MAP_MIN[0]):
            print(f"  {m:10.2f}" + (f"{m_new:10.2f}{m_new - m:+11.2f}{tc:11.1f}" if math.isfinite(m_new)
                                    else f"{'climb impossible':>32s}"))
    if SIZED_NEXT is None:
        if MAP_MIN_EXCESS > 0:
            _wrap(f"  NO FIXED POINT: the step never returns less than it is given — its least excess is "
                  f"{MAP_MIN_EXCESS:+.3f} kg at {MAP_MIN_M:.1f} kg, where the climb to station takes "
                  f"{MAP_MIN_CLIMB_MIN:.0f} min on R-PD-MOTOR's fixed {pd.MOTOR_POWER_FACTOR:.2f} x U11 power: past it "
                  f"the climb, not the station, eats every added kWh. The motor does not grow with the aircraft "
                  f"in layer 1's loop; the motor, the R-SYS-16 loom (row above) and the mass the composed rows "
                  f"carry are the levers.")
        print(f"    longest station time with a fixed point on the full chain: {T_CLOSING_MAX:.2f} h")
    else:
        s = SIZED_NEXT
        _wrap(f"  against this iteration's layer 1 ({pd._SIZED['m']:.2f} kg at the fixed point, "
              f"{pd._SIZED['S']:.3f} m^2, {pd.PACK['S']}S{pd.PACK['P']}P): {s['m'] - pd._SIZED['m']:+.2f} kg, "
              f"{s['S'] - pd._SIZED['S']:+.3f} m^2, {s['pack']['P'] - pd.PACK['P']:+d} strings. The package "
              f"has converged when this row stops moving between iterations.")


def convergence_report():
    _hdr("8. RE-BASELINE 2 CONVERGENCE — the composed statement vs the aircraft layer 1 now carries")
    print(f"  {'figure':36s}{'unit':>7s}{'composed':>11s}{'layer 1':>11s}{'delta':>10s}{'tol':>9s}  verdict")
    for f, u, a, b, tol, ok in CONVERGENCE:
        fmt = (lambda v: f"{v:11.2%}") if u == "MAC" else (lambda v: f"{v:11.3f}")
        dfmt = f"{a-b:+10.2%}" if u == "MAC" else f"{a-b:+10.3f}"
        tfmt = f"{tol:9.2%}" if u == "MAC" else f"{tol:9.3f}"
        print(f"  {f:36s}{u:>7s}{fmt(a)}{fmt(b)}{dfmt}{tfmt}  {'CONVERGED' if ok else 'OUTSIDE — finding'}")
    print(f"  {N_CONVERGED} of {len(CONVERGENCE)} converged. Row by row (composed - pd, and the pd snapshot it tests):")
    for (n0, m0, *_), (n1, m1, *_r) in zip(ZERO["rows"], COMPOSED["rows"]):
        if abs(m1 - m0) > 1e-9:
            print(f"    {n1[:44]:44s}{m0:9.3f}{m1:9.3f}{m1-m0:+9.3f}{(m1/m0-1):+8.1%}")
    _wrap(f"  what did NOT converge is the layer-3 re-run moving on the new aircraft (a thicker pod, a "
          f"heavier loom, bigger servos), not an error: section 7 carries each into layer 1's next iteration.")


def launch_report():
    _hdr("9. LAUNCH AND RECOVERY AT THE COMPOSED MASS")
    a, b = LAUNCH_L1_AT_L1, LAUNCH_L1_AT_C
    _wrap(f"  layer 1's stroke ({pd.CAT_STROKE:.2f} m, sea level): V_exit {a['V_exit']:.2f} -> {b['V_exit']:.2f} m/s, "
          f"KE {a['KE']:,.0f} -> {b['KE']:,.0f} J, {a['a_g']:.2f} -> {b['a_g']:.2f} g "
          f"(limit {pd.CAT_G_MAX:.1f}), gradient {b['grad']:.3f} (gate {pd.CAT_CLIMB_GATE:.2f})")
    if have("ops"):
        h, dT = ops.LAUNCH_CORNER
        _wrap(f"  ops's adopted launcher: stroke {ops.STROKE:.2f} m, bore {ops.BORE*1000:.0f} mm, reservoir "
              f"{ops.V_RES*1000:.1f} L, at its corner ({h:,.0f} m, ISA{dT:+.0f})")
        print(f"  {'':24s}{'at L1 mass':>12s}{'at composed':>14s}  limit")
        for lbl, k, sc, fmt, lim in (("reservoir charge, bar(g)", "p0", 1 / ops.PA_PER_BAR, "14.2f",
                                      f"{P_DESIGN_OPS/ops.PA_PER_BAR:.1f} design / {ops.P_WORK_MAX_BARG:.0f} rated"),
                                     ("stored energy, kJ", "E_stored", 1e-3, "14.2f",
                                      f"{ops.E_STORED_MAX/1000:.2f} at the rated charge"),
                                     ("aircraft KE at exit, kJ", "KE", 1e-3, "14.2f", ""),
                                     ("climb gradient", "grad", 1.0, "14.3f", f">= {pd.CAT_CLIMB_GATE:.2f}")):
            print(f"  {lbl:24s}{format(LAUNCH_OPS_AT_L1[k]*sc, '12' + fmt[2:])}"
                  f"{format(LAUNCH_OPS_AT_C[k]*sc, fmt)}  {lim}")
        print(f"  {'peak g on the aircraft':24s}{LAUNCH_OPS_AT_L1['run']['n_pk']:12.2f}"
              f"{LAUNCH_OPS_AT_C['run']['n_pk']:14.2f}  <= {pd.CAT_G_MAX:.1f}")
        c = LAUNCH_OPS_AT_C
        verdict = ("MET" if LAUNCH_OPS_OK_C else
                   "FAILED: " + ", ".join(s for s, okk in (("charge above design", c["p_ok"]),
                                                          ("peak g above the gimbal limit", c["g_ok"]),
                                                          ("climb gradient below the gate", c["grad_ok"]))
                                          if not okk))
        _wrap(f"  the composed aircraft on ops's rail at the corner: {verdict}"
              + ("" if c["p_rated"] else " — and ABOVE the cylinder's rated pressure"))
    print()
    _wrap(f"  airbag, layer 2's ideal stroke v^2/(2 n g eta) = {AIRBAG_STROKE_SD*1000:.0f} mm — independent of "
          f"mass by construction (the bag is sized per unit mass); the mass enters through the vent and the "
          f"bag's pressure, which is rec's model:")
    if have("rec"):
        for lbl, r in (("rec's own mass", AIRBAG_AT_REC), ("layer 1 mass", AIRBAG_AT_L1),
                       ("composed mass", AIRBAG_AT_C)):
            rr = r["r"]
            print(f"    {lbl:15s} bag {r['h0']*1000:.0f} mm, {r['v']:.1f} m/s: peak {rr['n_peak']:.2f} g "
                  f"(<= {rec.GIMBAL_G_LAND:.1f}), stroke {rr['stroke']*1000:.1f} mm, end {rr['h_end']*1000:.1f} mm")
            _wrap(("MET: the bag stops the aircraft with rec's residual pad under the proud ball" if r["ok"] else
                   f"FAILED on rec's criterion: the bag {'BOTTOMS on' if rr['bottomed'] else 'reaches'} "
                   f"the {rec.BAG_RESIDUAL*1000:.0f} mm residual pad under the {rec.PROUD_LAND*1000:.0f} mm proud ball"
                   + (f", pad speed {rr['v_end']:.2f} m/s" if rr['bottomed'] else "")),
                  indent=" " * 20, hang=" " * 20)
        print(f"    bag height the composed mass needs (rec._airbag_sizing, proud ball {rec.PROUD_LAND*1000:.0f} mm, "
              f"every corner): {AIRBAG_H0_NEED_C*1000:.0f} mm vs {rec.AIRBAG_H0_ADOPTED*1000:.0f} mm as built "
              f"({(AIRBAG_H0_NEED_C-rec.AIRBAG_H0_ADOPTED)*1000:+.0f} mm; rec's retract option, NOT adopted, "
              f"{rec.AIRBAG_H0_RETRACT*1000:.0f} mm)")
        print(f"    canopy for {pd.RECOVERY_SINK_V:.1f} m/s at the composed mass: S_o {CANOPY_S_C:.2f} m^2 "
              f"(rec's build {rec.S_O:.2f} m^2)")


def _growth_block(title, growth, ranking, per_station):
    loc, parts, bal = growth
    print(f"  {title}")
    for g, (dm, status) in loc:
        print(f"    {g:40s}{dm:+9.2f} kg" + ("" if status == "bisected" else f"   ({status})"))
    for g, (dm, status) in parts:
        print(f"      catapult: {g:30s}{dm:+9.2f} kg")
    print(f"    {'growth at':30s}{'x m':>7s}{'balance lo..hi kg':>20s}{'margin':>9s}  first to go")
    for lbl, x, iv in bal:
        bm = balance_margin(iv)
        cands = [(g, v[0]) for g, v in loc] + ([("balance", bm)] if bm is not None else [])
        g1 = min(cands, key=lambda c: c[1])[0].split(" ")[0]
        lo, hi = iv
        hi_t = f">{DM_SPAN:+.0f}" if hi >= DM_SPAN else f"{hi:+.2f}"
        lo_t = f"<{-DM_SPAN:+.0f}" if lo <= -DM_SPAN else f"{lo:+.2f}"
        span = f"{lo_t}..{hi_t}" if lo <= hi else "none restores it"
        mt = f"{bm:+9.2f}" if bm is not None else f"{'-':>9s}"
        print(f"    {lbl:30s}{x:7.3f}{span:>20s}{mt}  {g1}")
    if per_station:
        g, dm, st = ranking[0]
        print(f"    FIRST TO GO: {g}, {dm:+.2f} kg" + (f" (growth at the {st.split(' (')[0]})" if st else ""))
        _wrap("then: " + "; ".join(f"{g_.split(' (')[0]}{' @ ' + st_.split(' (')[0] if st_ else ''} "
                                   f"{dm_:+.2f} kg" for g_, dm_, st_ in ranking[1:5]),
              indent="    ", hang="          ")
        if have("prop"):
            print(f"    (on the full layer-3 chain the on-station gate at layer 1's mass is "
                  f"{NTE_ONSTATION_L1_FULL:+.2f} kg)")
    else:
        print("    ranked by exceedance (balance at its cheapest station):")
        for g_, dm_, st_ in ranking:
            print(f"      {g_:40s}{dm_:+9.2f} kg" + (f"  at the {st_.split(' (')[0]}" if st_ else ""))


def growth_report():
    _hdr("10. NOT-TO-EXCEED GROWTH — kg of dead mass before each gate goes (recovery hardware frozen)")
    print("  negative = the gate is already exceeded and the figure is what must come OFF; the balance")
    print("  interval is the dead mass at that station that keeps every fit inside both SM gates")
    _growth_block(f"A. from layer 1's aircraft ({pd.MTOW:.2f} kg, layer 1's chain and stations):",
                  GROWTH_L1, RANKING_L1, True)
    print()
    _growth_block(f"B. on the composed aircraft ({MTOW_COMPOSED:.2f} kg, full layer-3 chain, loft's "
                  f"stations):", GROWTH_C, RANKING_C, False)


def requirements_report():
    _hdr("11. REQUIREMENTS THIS FILE ISSUES")
    held = T_ONSTATION_COMPOSED >= T_REQ_H
    reqs = [
        f"R-MASS-1  FIRST-ARTICLE WEIGHING: every composed row weighed; acceptance within the owning module's "
        f"band (lam's +/-{WEIGH_TOL_LAM:.0%} first-article band on the structure), the total within "
        f"{CONV_TOL_MTOW_FRAC:.0%} of {MTOW_COMPOSED:.2f} kg, and the CG within 1 % MAC of "
        f"{COMPOSED['cg']:.2%} on the full set.",
        f"R-MASS-2  MISSION: at {MTOW_COMPOSED:.2f} kg the {T_REQ_H:.1f} h requirement is "
        f"{'held' if held else 'NOT held'} ({T_ONSTATION_COMPOSED:.2f} h on the full chain). "
        + (f"Margin {NTE_ONSTATION:+.2f} kg of growth." if held else
           f"The programme shall take {max(0.0, -NTE_ONSTATION):.2f} kg out of the composed aircraft or "
           f"adopt the next layer-1 iteration (section 7), which re-sizes wing and pack to the composed rows."),
    ]
    if have("ops"):
        reqs.append(f"R-MASS-3  LAUNCH: ops's launcher at its corner at {MTOW_COMPOSED:.2f} kg needs "
                    f"{LAUNCH_OPS_AT_C['p0']/ops.PA_PER_BAR:.2f} bar(g) and gives {LAUNCH_OPS_AT_C['run']['n_pk']:.2f} g "
                    f"-> {'MET' if LAUNCH_OPS_OK_C else 'FAILED'}; growth margin {NTE_CATAPULT:+.2f} kg. `ops` owns it.")
    if have("rec"):
        reqs.append(f"R-MASS-4  RECOVERY: rec's canopy and bag re-converged at {MTOW_COMPOSED:.2f} kg — canopy "
                    f"{CANOPY_S_C:.2f} m^2, bag h0 >= {AIRBAG_H0_NEED_C*1000:.0f} mm; drop test at the composed mass.")
    reqs.append(f"R-MASS-5  BALANCE: on the composed statement the most-aft fit's governing margin is "
                f"{SM_AFT_GOVERNING:.2%} (gate {SM_GATE:.0%}, {'MET' if AFT_GATE_MET else 'FAILED'}); the pack "
                f"group station shall be at most {X_PACK_CLOSE_GOV:.3f} m "
                + ("(inside loft's packable run)" if PACK_CLOSE_GOV_PACKABLE else
                   f"— forward of loft's packable run ({X_PACK_RUN[0]:.3f} m)")
                + f", and layer 1 shall re-solve the wing station (R-PD-CG) on the composed statement, which "
                  f"leaves {'no' if X_PACK_CLOSE_DESIGN < X_PACK_NOW else 'the'} {pd.SM_DESIGN_MARGIN:.0%} "
                  f"design margin at the packed station.")
    reqs.append("R-MASS-6  A MASS-PROPERTIES CONTROL BOARD: every module's row delta is reported against the "
                "composed statement, not against layer 1's, from this issue on.")
    reqs.append("R-MASS-7  CONVERGENCE: layer 1's next iteration shall carry NEXT_PD_SNAPSHOTS (section 7) and "
                "re-solve R-PD-CG on them; the package is converged when this file's composed MTOW is within "
                f"{CONV_TOL_MTOW_FRAC:.0%} of layer 1's and every snapshot within its owner's tolerance.")
    for r in reqs:
        _wrap(r, indent="  ", hang="            ")


def findings():
    """[(kind, file, symbol, statement)] — defects in other files, not edited."""
    out = []
    out.append(("UPSTREAM", "fischer26e_pd.py", "MTOW / section-4 snapshots",
                f"frozen {MTOW:.2f} kg; the re-run build-ups compose to {MTOW_COMPOSED:.2f} kg "
                f"({DMTOW_COMPOSED:+.2f}). The snapshot values that carry it are NEXT_PD_SNAPSHOTS (section 7)."))
    out.append(("UPSTREAM", "fischer26e_pd.py", "mass_items() recovery row",
                f"REC_FRAC x pd._SIZED['m'] ({pd._SIZED['m']:.2f} kg) = {row_kg(ZERO, R_REC):.3f} kg, not "
                f"REC_FRAC x MTOW = {pd.REC_FRAC * pd.MTOW:.3f} kg: the row lags the mass it lowers (rec's "
                f"finding, confirmed here)."))
    if PD_SIZE_UNCONVERGED or SPURIOUS is not None:
        out.append(("UPSTREAM", "fischer26e_pd.py", "size_design()",
                    "returns its state after n_iter relaxations without testing |m_new - m|."
                    + (" On the next iteration it stopped " + "; ".join(
                        f"at {m0:.4f} kg on the {lbl}, {r*1000:+.3f} g off its own map"
                        for lbl, m0, r in PD_SIZE_UNCONVERGED) + "." if PD_SIZE_UNCONVERGED else "")
                    + " Near a tangency the relaxed iteration crawls; size_design() should return None (or "
                      "raise) when it has not converged."
                    + (f" Worse, at {SPURIOUS[0]:.3f} h on the full chain, where its own map has no fixed point "
                       f"(least excess {SPURIOUS[3]:+.3f} kg), it returns {SPURIOUS[1]:.2f} kg "
                       f"({SPURIOUS[2]*1000:+.0f} g off the map): a 'closure' that does not exist."
                       if SPURIOUS is not None else "")))
    if len(ROWS_NAMING_SERVOS) != 1:
        out.append(("UPSTREAM", "fischer26e_pd.py", "MASS_ITEMS row names",
                    f"{len(ROWS_NAMING_SERVOS)} rows name servos ({'; '.join(ROWS_NAMING_SERVOS)}) (A-6)."))
    if have("sys"):
        out.append(("UPSTREAM", "fischer26e_pd.py", "HOTEL_W",
                    f"{pd.HOTEL_W:.2f} W against sys's {HOTEL_SYS_W:.2f} W on this aircraft (sys's finding); the "
                    f"full chain flies sys's figure."))
    if have("flutter") and have("dyn"):
        d = dyn.ACTUATION_MASS - 5 * fl.SERVO_EACH
        if abs(d) > 1e-9:
            out.append(("CROSS-MODULE", "fischer26e_flutter.py", "SERVO_EACH",
                        f"the modal models carry 5 servos of {fl.SERVO_EACH:.3f} kg (pd.SERVO_MASS / 5); dyn "
                        f"selects {dyn.ACTUATION_MASS:.3f} kg: the control surfaces' point masses are "
                        f"{d:+.3f} kg off in the aileron and tail modes."))
    if have("lam") and have("loft") and abs(DL_POD) > 1e-9:
        out.append(("CROSS-MODULE", "fischer26e_lam.py", "POD / A_POD_WET",
                    f"lam's pod is laid on pd's {pd.L_POD:.3f} m; loft draws {loft.L_POD_LOFT:.3f} m "
                    f"({DL_POD:+.3f} m). Composed here at lam's {POD_KG_M_LAM:.3f} kg/m; lam should lay the "
                    f"stretched pod."))
    if have("rec") and (abs(M_REC_COMPOSED - rec.M_REC) > REC_TOL_KG or AIRBAG_H0_NEED_C > rec.AIRBAG_H0_ADOPTED
                        or CANOPY_S_C > rec.S_O + 1e-9):
        out.append(("CROSS-MODULE", "fischer26e_rec.py", "M_REC, AIRBAG_H0_ADOPTED",
                    f"converged on {rec.M_TOTAL_REC:.2f} kg; at the composed mass the adopted system (no retract, "
                    f"A-50) is {M_REC_COMPOSED:.3f} kg ({M_REC_COMPOSED - rec.M_REC:+.3f}) on a {CANOPY_S_C:.2f} m^2 "
                    f"canopy (built {rec.S_O:.2f}); the bag for the {rec.PROUD_LAND*1000:.0f} mm proud ball needs "
                    f"{AIRBAG_H0_NEED_C*1000:.0f} mm against {rec.AIRBAG_H0_ADOPTED*1000:.0f} mm built — "
                    + ("the bag has margin" if AIRBAG_H0_NEED_C <= rec.AIRBAG_H0_ADOPTED else "the bag must grow")
                    + ("; the canopy must grow." if CANOPY_S_C > rec.S_O + 1e-9 else "; the canopy holds.")))
    if have("dyn"):
        out.append(("CROSS-MODULE", "fischer26e_dyn.py", "I_XX (and the plants fcs flies)",
                    f"{dyn.I_XX:.2f} kg m^2 on layer 1's statement; composed {INERTIA_COMPOSED['Ixx']:.2f} kg m^2 "
                    f"({INERTIA_COMPOSED['Ixx']/dyn.I_XX - 1:+.1%})."))
    if have("ops") and not LAUNCH_OPS_OK_C:
        c = LAUNCH_OPS_AT_C
        bad = [t for t, okk in (("its design charge", c["p_ok"]), ("the gimbal g limit", c["g_ok"]),
                                ("the climb-gradient gate", c["grad_ok"])) if not okk]
        out.append(("CROSS-MODULE", "fischer26e_ops.py", "LAUNCHER",
                    f"sized on layer 1's MTOW; at its own corner the composed aircraft exceeds "
                    f"{' and '.join(bad)} (peak {c['run']['n_pk']:.2f} g, {c['p0']/ops.PA_PER_BAR:.2f} bar(g), "
                    f"gradient {c['grad']:.3f}; section 9)."))
    return out


def findings_report():
    _hdr("12. UPSTREAM FINDING / CROSS-MODULE FINDING — nothing edited; the owner corrects")
    for kind, f, sym, txt in findings():
        print(f"  {kind} FINDING  {f}  {sym}")
        _wrap(txt, indent="      ", hang="      ")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to pd.MTOW, not retyped")
    # the zero-revision sweep reproduces layer 1 to machine precision
    ok(abs(ZERO["m"] - pd.MTOW) < 1e-12, f"zero-revision MTOW {ZERO['m']!r} != pd.MTOW {pd.MTOW!r}")
    for (n_, c0), case in zip(CASES_ZERO, pd.cg_cases()):
        ok(n_ == case[0], f"fit order mirrors pd.cg_cases(): {n_} vs {case[0]}")
        ok(abs(c0["m"] - case[1]) < 1e-12 and abs(c0["x"] - case[2]) < 1e-12
           and abs(c0["cg"] - case[3]) < 1e-12 and abs(c0["z"] - case[4]) < 1e-12,
           f"zero-revision fit '{n_}' reproduces pd.cg_cases()")
    lo, hi, _ = pd.cg_envelope()
    ok(abs(envelope(CASES_ZERO)[0] - lo) < 1e-12 and abs(envelope(CASES_ZERO)[1] - hi) < 1e-12,
       "zero-revision envelope reproduces pd.cg_envelope()")
    ok(abs(SM_AFT_L1 - pd.static_margin_aft()) < 1e-12, "zero-revision aft margin = pd.static_margin_aft()")
    for (name, m_row, x, z, b), (n2, ps) in zip(pd.MASS_ITEMS, ZERO["parts"]):
        ok(name == n2 and abs(sum(p[1] for p in ps) - m_row) < 1e-12,
           f"row '{name}': parts built from pd symbols sum to the pd row")
    ok(len(ROWS_NAMING_SERVOS) == 1 or any(f[2] == "MASS_ITEMS row names" for f in findings()),
       "A-6: one row names the servos, or the finding is published")
    # every row appears once; every part claimed at most once
    ok(tuple(r[0] for r in COMPOSED["rows"]) == ROWS_L1, "every layer-1 row appears once, in order")
    keys = [(row, part) for row, part, owner in REGISTRY]
    ok(len(keys) == len(set(keys)), "every (row, part) claimed at most once")
    # composed MTOW is the sum of its parts and of its rows
    ok(abs(sum(p[3] for _, ps in COMPOSED["parts"] for p in ps) - MTOW_COMPOSED) < 1e-9,
       "composed MTOW = sum of its parts")
    ok(abs(sum(r[1] for r in COMPOSED["rows"]) - MTOW_COMPOSED) < 1e-9, "composed MTOW = sum of its rows")
    ok(abs(sum(DELTA_BY_MODULE.values()) - DMTOW_COMPOSED) < 1e-9, "module deltas sum to the MTOW delta")
    ok(abs(sum(BASIS_MIX.values()) - MTOW_COMPOSED) < 1e-9 and abs(sum(BASIS_MIX_L1.values()) - MTOW) < 1e-9,
       "basis mix sums to the mass")
    # the recovery fixed point holds
    if have("rec"):
        ok(abs(rec.recovery_mass(MTOW_COMPOSED)["m"] - M_REC_COMPOSED) < 1e-8, "recovery fixed point")
        ok(abs(rec.recovery_mass(rec.M_TOTAL_REC)["m"] - rec.M_REC) < 1e-6,
           "rec's own number reproduced at rec's own mass")
        ok((M_REC_COMPOSED > rec.M_REC) == (MTOW_COMPOSED > rec.M_TOTAL_REC),
           "the recovery system grows with the mass it lowers")
    # each sibling value re-imported, not retyped; no double count in the motor row
    if have("install") and have("prop"):
        ok(abs(M_MOTOR_GROUP_COMPOSED - install.MOTOR_GROUP_MASS) < 1e-12,
           "motor row = install's ITEMS sum (heatsink + duct once, not added on top)")
        ok(abs(M_MOTOR_GROUP_COMPOSED - sum(r[1] for r in install.ITEMS["motor_group"])) < 1e-12,
           "install's scalar = its ITEMS (A-7)")
    if have("install"):
        ok(abs(row_kg(COMPOSED, R_PACK)
               - (install.PACK_MODULE_MASS + (env.FOAM_MASS_DELTA if have("env") else 0.0))) < 1e-9,
           "pack row = install's module + env's foam delta")
        ok(abs(row_kg(COMPOSED, R_MOUNT) - install.PACK_STRUCT_MASS) < 1e-12, "mount row = install's retention")
    if have("env"):
        ok(abs(DELTA_BY_MODULE["env"] - (env.HEATER_ROW_DELTA_KG + env.FOAM_MASS_DELTA)) < 1e-12,
           "env's composed delta = its heater-row delta + its foam delta")
        if have("install"):
            ok(abs(env.M_HEATER_FILM_INSTALL - install.M_HEATER_FILM) < 1e-12, "env's film is install's film")
    if have("prop"):
        ok(abs(DELTA_BY_MODULE["prop"] - (prop.PROP_MASS_DELTA + prop.MOTOR_MASS_DELTA)) < 1e-12,
           "prop's delta imported (blade + motor)")
    if have("sys") and have("ops"):
        ok(abs(M_HARNESS_COMPOSED - sysm.HARNESS_COMPOSED_KG) < 1e-12,
           "harness row = sys.HARNESS_COMPOSED_KG (loom incl. install's bus + ops's umbilical), A-45")
        ok(abs(M_HARNESS_COMPOSED - (sysm.HARNESS_MASS_KG + ops.UMBILICAL_MASS)) < 1e-12,
           "... = sys.HARNESS_MASS_KG + ops.UMBILICAL_MASS: nothing subtracted")
        ok(abs(DELTA_BY_MODULE["ops"] - ops.DELTA_HARNESS) < 1e-12, "ops's delta imported")
    if have("sys") and have("install"):
        ok(abs(sysm.HARNESS_BUS_KG - _row_of(install.ITEMS["bus_group"], "HV bus")) < 1e-12,
           "sys's loom carries install's bus as install builds it")
    if have("install") and have("lam"):
        ok(abs(install.PACK_STRUCT_MASS - (lam.M_KEEL_LAM + install.M_PACK_HARDWARE)) < 1e-12,
           "mount row = lam's keel + install's hardware (A-8/A-9)")
    if have("rec"):
        ok(M_REC_COMPOSED > 0 and all(not it[0].startswith("turret retract") for it in
                                      rec.recovery_mass(MTOW_COMPOSED)["items"]) == (not rec.TURRET_RETRACTS),
           "the recovery row is rec's adopted option (A-50)")
    if have("prop"):
        ok(ETA_CR_BEMT != ETA_CL_BEMT, "cruise and climb etas differ, so the FULL chain can tell the phases apart")
        with with_pd(electric_power_for=_electric_power_prop):
            ok(abs(pd.electric_power_for(1000.0, 20.0, ETA_CR_BEMT) - 1000.0 / (ETA_M_CR_PROP * ETA_ESC_CR_PROP))
               < 1e-9, "FULL cruise power flies prop's motor x ESC efficiency")
        ok(pd.electric_power_for is _EPF_PD, "layer 1's motor chain restored")
    if have("lam"):
        ok(abs(row_kg(COMPOSED, R_WING) - lam.M_WING_ROW) < 1e-12 and
           abs(row_kg(COMPOSED, R_TAIL) - lam.M_TAIL_ROW) < 1e-12, "wing and tail rows are lam's")
    # the mission re-run at layer 1's inputs reproduces layer 1
    ok(abs(T_L1_REPRO - pd.T_ONSTATION_AVAIL) < 1e-12,
       f"mission at L1 inputs {T_L1_REPRO!r} reproduces pd.T_ONSTATION_AVAIL {pd.T_ONSTATION_AVAIL!r}")
    ok(abs(endurance(pd.MTOW, "L1", E_usable=pd.E_USABLE_WH)[0] - pd.T_ONSTATION_AVAIL) < 1e-12,
       "the energy extension is the identity at the frozen pack")
    t1 = endurance(pd.MTOW, "L1", E_usable=pd.E_USABLE_WH + 100.0)[0]
    t2 = endurance(pd.MTOW, "L1", E_usable=pd.E_USABLE_WH + 200.0)[0]
    ok(abs((t2 - pd.T_ONSTATION_AVAIL) - 2 * (t1 - pd.T_ONSTATION_AVAIL)) < 1e-12,
       "on-station time linear in usable energy (layer 1's bookkeeping)")
    ok((endurance(MTOW_COMPOSED, "L1")[0] < pd.T_ONSTATION_AVAIL) == (MTOW_COMPOSED > pd.MTOW),
       "more mass -> less time (monotone)")
    ok(ENDURANCE_SLOPE < 0, "growth costs endurance")
    if have("prop"):
        ok(abs(endurance(pd.MTOW, "BEMT")[0] - prop.T_ONSTATION_ETA_SWAP_BEMT) < 1e-12,
           "the BEMT chain at layer 1's mass reproduces prop.T_ONSTATION_ETA_SWAP_BEMT")
    me_l1 = pd.mission_energy(pd.MTOW, pd.S_REF)
    ok(abs(mission_energy_at(pd.MTOW, "L1")["E_req"] - me_l1["E_req"]) < 1e-9, "mission energy chain at L1")
    # NEXT PD: the identity substitution reproduces layer 1's fixed point, and the
    # implied snapshots reproduce the composed statement through layer 1's own rows
    ident = {k: getattr(pd, k) for k in NEXT_PD_SNAPSHOTS}
    ok(abs(next_pd_snapshots(ZERO)["WING_KG_M2"] - pd.WING_KG_M2) < 1e-12
       and abs(next_pd_snapshots(ZERO)["STRUCT_PACK_FRAC"] - pd.STRUCT_PACK_FRAC) < 1e-12
       and abs(next_pd_snapshots(ZERO)["PACK_CELL_FRAC"] - pd.PACK_CELL_FRAC) < 1e-12,
       "zero-revision snapshots are layer 1's own values")
    s0 = size_design_next(chain="L1", snaps=ident)
    ok(s0 is not None and abs(s0["m"] - pd._SIZED["m"]) < 1e-9,
       "pd.size_design() through the substitution hook at identity reproduces layer 1's fixed point")
    with with_pd(**_pd_subs(NEXT_PD_SNAPSHOTS)):
        rows_next = pd._mass_rows(pd.S_REF, row_kg(COMPOSED, R_PACK), MTOW_COMPOSED)
        ok(abs(pd.pod_length(pd.S_REF) - NEXT_PD_SNAPSHOTS["POD_L_REF"]) < 1e-12,
           "the implied POD_AFT_OF_TE draws loft's pod length")
    ok(abs(sum(v for _, v in rows_next) - MTOW_COMPOSED) < 1e-9,
       f"NEXT_PD_SNAPSHOTS reproduce the composed MTOW through pd._mass_rows "
       f"({sum(v for _, v in rows_next)!r} vs {MTOW_COMPOSED!r})")
    ok(all(getattr(pd, k) == v for k, v in ident.items()), "pd restored after every substitution")
    ok(SIZED_NEXT is None or abs(SIZED_NEXT["m"] - sum(v for _, v in SIZED_NEXT["rows"])) < 1e-6,
       "the next fixed point is a fixed point (mass = sum of its rows)")
    # the diagnostic map is pd.size_design()'s own step: it returns layer 1's
    # fixed point at identity, and the L1-chain next fixed point with the snapshots
    ok(abs(fixed_point_map(pd._SIZED["m"], "L1", ident)[0] - pd._SIZED["m"]) < 1e-5,
       "fixed_point_map at identity returns layer 1's fixed point")
    if SIZED_NEXT_L1CHAIN is not None:
        ok(abs(fixed_point_map(SIZED_NEXT_L1CHAIN["m"], "L1")[0] - SIZED_NEXT_L1CHAIN["m"]) < 1e-5,
           "fixed_point_map returns the next L1-chain fixed point")
    for s_, ch_, sn_ in ((SIZED_NEXT, "FULL", None), (SIZED_NEXT_L1CHAIN, "L1", None),
                         (SIZED_NEXT_R_SYS_16, "FULL", SNAPS_R_SYS_16)):
        if s_ is not None:
            ok(abs(fixed_point_map(s_["m"], ch_, sn_)[0] - s_["m"]) < FP_TOL_KG,
               f"every published next fixed point is one on pd's own map ({ch_}, {s_['m']:.4f} kg)")
    ok((SIZED_NEXT is None) == (MAP_MIN_EXCESS > 0.0),
       "pd.size_design() finds a fixed point exactly when the map's least excess is <= 0")
    if SIZED_NEXT is None:
        ok(size_design_next(T_CLOSING_MAX) is not None,
           "pd.size_design() closes at the longest station time the map says closes")
        ok(FP_MAP_EXCESS_MIN is None or FP_MAP_EXCESS_MIN > 0,
           "no fixed point: the mapped step never crosses its trial mass on the grid")
    # launch and airbag limiting behaviour
    ok(abs(LAUNCH_L1_AT_L1["KE"] - pd.launch_case()["KE"]) < 1e-12, "launch at L1 reproduces pd.launch_case()")
    ok((LAUNCH_L1_AT_C["KE"] > LAUNCH_L1_AT_L1["KE"]) == (MTOW_COMPOSED > pd.MTOW), "launch energy grows with mass")
    if have("ops"):
        ok(abs(LAUNCH_OPS_AT_L1["p0"] - ops.P0_CORNER_G) / ops.P0_CORNER_G < 1e-6,
           "ops's corner charge reproduced at layer 1's mass")
        ok((LAUNCH_OPS_AT_C["p0"] > LAUNCH_OPS_AT_L1["p0"]) == (MTOW_COMPOSED > pd.MTOW),
           "a heavier aircraft needs a higher charge")
    ok(abs(AIRBAG_STROKE_SD - sd.airbag_stroke()) < 1e-15, "layer 2's stroke imported")
    if have("rec"):
        ok(AIRBAG_AT_REC["ok"], "rec's bag holds at the mass it was sized for")
        # a relief-flap bag holds its peak g near the flap setting whatever the
        # mass, so the monotone quantity is the energy it absorbs and the stroke
        ok((AIRBAG_AT_C["r"]["work"] > AIRBAG_AT_L1["r"]["work"]) == (MTOW_COMPOSED > pd.MTOW)
           and (AIRBAG_AT_C["r"]["stroke"] > AIRBAG_AT_L1["r"]["stroke"]) == (MTOW_COMPOSED > pd.MTOW),
           "the same bag absorbs more energy over more stroke at more mass")
    # inertia
    if INERTIA_ZERO is not None:
        ok(abs(INERTIA_ZERO["Ixx"] - dyn.I_XX) < 1e-9 and abs(INERTIA_ZERO["Iyy"] - dyn.I_YY) < 1e-9,
           "zero-revision inertia reproduces dyn")
        ok(abs(INERTIA_COMPOSED["m"] - MTOW_COMPOSED) < 1e-9, "dyn's elements carry the composed mass")
        ok((INERTIA_COMPOSED["Ixx"] > INERTIA_ZERO["Ixx"]) ==
           (row_kg(COMPOSED, R_WING) + row_kg(COMPOSED, R_MASTS) > row_kg(ZERO, R_WING) + row_kg(ZERO, R_MASTS))
           or abs(INERTIA_COMPOSED["Ixx"] - INERTIA_ZERO["Ixx"]) / INERTIA_ZERO["Ixx"] < 0.05,
           "roll inertia follows the spanwise mass")
    # growth: closed-form balance interval agrees with the direct evaluation
    rows_c = [c["rows"] for _, c in CASES]
    for lbl, x, z in GROWTH_STATIONS:
        lo_, hi_ = balance_interval(rows_c, x)
        chk = _balance_ok(rows_c, x, z)
        for dm in (lo_ - 0.01, lo_ + 0.01, hi_ - 0.01, hi_ + 0.01, 0.0):
            inside = lo_ + 1e-9 < dm < hi_ - 1e-9
            outside = dm < lo_ - 1e-9 or dm > hi_ + 1e-9
            if (inside or outside) and abs(dm) < DM_SPAN:
                ok(chk(dm) == inside, f"closed-form balance interval at {lbl}, dm {dm:+.2f}")
    ok(_balance_ok(rows_c, pd.X_BALLAST, 0.0)(0.0) == (SM_AFT_COMPOSED >= SM_GATE - 1e-12
                                                         and SM_FWD_COMPOSED <= SM_GATE_HI + 1e-12),
       "zero growth reproduces the composed balance verdict")
    ok((X_PACK_CLOSE <= X_PACK_NOW + 1e-9) == (SM_AFT_COMPOSED <= SM_GATE + 1e-9)
       or abs(SM_AFT_COMPOSED - SM_GATE) < 1e-6,
       "the closure station is forward of the pack exactly when the aft gate fails")
    # the sweep ends where the composition ends
    ok(abs(SWEEP[-1][1] - MTOW_COMPOSED) < 1e-12 and abs(SWEEP[0][1] - pd.MTOW) < 1e-12, "sweep endpoints")
    ok(all(r[5] == (abs(r[2] - r[3]) <= r[4]) for r in CONVERGENCE), "convergence verdicts are computed")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("Pack overhead and retention scale linearly with the parallel-string count (section 6 pack growth).",
     "install builds one pack; the holders, interconnect, enclosure, film and frames of a bigger one are "
     "scaled, not re-sized."),
    ("One recovery system per aircraft, sized on the full-set composed mass and carried by every fit.",
     "rec sizes one canopy; the lighter fits land a little slower."),
    ("The recovery hardware is frozen for the growth table: canopy at its composed area (sink as "
     "sqrt(m)), bag at rec's as-built height.",
     "a growth table is about the aircraft as built; re-sizing it is R-MASS-4."),
    ("loft's pod stretch is priced at lam's laminate per metre on lam's MEAN wetted perimeter plus one "
     "ring frame per frame pitch.",
     "the stretch is aft of the root TE where the section tapers, so this is an upper bound; lam should "
     "lay the stretched pod (CROSS-MODULE FINDING)."),
    ("Every composed row sits at loft's as-packed station for its layer-1 row.",
     "a build-up's own intra-row distribution (e.g. the ESC heatsink at the ESC) is not re-distributed; "
     "dyn's element CG is published beside it."),
    ("The mission re-run keeps layer 1's drag polar (pd's N6 turret, pd's pod length).",
     "loft's drawn pod (its length, wetted area and max section) is loft's drag finding, published by "
     "loft (section 6 there); composing mass does "
     "not compose drag. The next fixed point does carry loft's length through pd.pod_length()."),
    ("The next fixed point keeps each snapshot constant as the loop re-sizes the aircraft (areal "
     "densities, fractions, fixed-mass rows).",
     "that is layer 1's own model; the owners re-derive them on the next aircraft, which is the iteration."),
    ("Convergence tolerances (MTOW 2 %, aft margin 1 % MAC, on-station 2.5 %, I_xx 5 %).",
     "decisions, in the class of rec's, ops's and prop's bands."),
    ("The nose growth station is pd.X_BALLAST.", "layer 1's own ballast station."),
]


def main():
    siblings_report()
    claims_report()
    statement_report()
    adjudication_report()
    cg_report()
    inertia_report()
    mission_report()
    next_pd_report()
    convergence_report()
    launch_report()
    growth_report()
    requirements_report()
    findings_report()
    selfcheck()
    print()
    print("=" * LISTING_W)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * LISTING_W)
    for a, why in ASSUMPTIONS:
        _wrap("* " + a, indent="  ", hang="    ")
        _wrap(why, indent="      ", hang="      ")


if __name__ == "__main__":
    main()
