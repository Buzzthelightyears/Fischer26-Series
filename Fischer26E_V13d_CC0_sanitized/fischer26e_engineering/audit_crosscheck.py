#!/usr/bin/env python3
"""
Fischer 26E — CROSS-MODULE AUDIT CROSS-CHECK (revision 2, re-baseline 2)
========================================================================

WHAT THIS IS
------------
A mechanical re-test of every adjudication in `Fischer26E - Cross Audit.md`. Check
C-n re-tests adjudication A-n: it imports the actual modules, re-derives both
sides of the disagreement from source, and prints PASS/FAIL with both values
and the file:line that carries them. If a later pass fixes a defect, the
corresponding check flips; if a fix breaks a different module, the check that
covers it fails.

Revision 2 re-runs the audit on the re-baselined, converged package (1.5 h
requirement, N6 turret, launcher-bounded wing loading, R-PD-MOTOR at constant
power loading, R-SYS-16 adopted; MTOW ~60.5 kg). C-1..C-43 re-test v1's
adjudications on the re-baselined symbols, each asking the SAME question it
asked in v1 (a renamed row, a new keyword argument, a symbol that now carries
the owner's figure is followed, not dropped). C-44..C-53 test contradictions
the re-baseline created or exposed. C-54..C-58 (revision 4) test the relay duty,
the identification set and the ArduPlane parameter file against their owners.

Convention, and it is the opposite of the usual one:
  PASS  = the two sides AGREE, i.e. there is no contradiction (or the defect has
          since been fixed upstream)
  FAIL  = the contradiction is PRESENT in the code as it stands today
The count at the bottom is the number of live contradictions.

WHAT THIS IS NOT
----------------
Not a fix, and not a design module. It modifies nothing: bytecode writing is
switched off before the first import, and no module's main() is called (loft's
main() is the only code in the package that writes files). It has no opinion
about which side of a disagreement is right — that adjudication is in the audit
document; this file only proves the two sides differ, and by how much.

METHOD
------
Every value is obtained by importing `fischer26e_*` and calling the module's own
functions or reading its published symbols, or by reading the source text of the
line under test. No number below is retyped from a module's printed report.

TOLERANCES. The audit's own agreement tolerances (REL_TOL, KG_TOL, M_TOL) are
the only numbers typed here. Where the package now iterates layer 1 to a fixed
point on a layer-3 owner's snapshot (MTOW, the tail-row station, the on-station
chain), the snapshot is by construction the owner's figure one iteration ago,
and the check uses the OWNER's published convergence band, imported (e.g.
`mass.CONV_TOL_MTOW_FRAC`, `dyn.TOL_TAIL_ROW_X`, `prop.CONV_TOL_T_FRAC`). Where
a band that loose hides a gate, a separate check tests the gate (C-47).

Modules are DISCOVERED by glob, not listed, and each is imported exactly once
and cached: `mass`, `mfg` and `fcs` import their siblings, so importing every
module naively (a fresh interpreter per module) costs several minutes; imported
once into one interpreter the whole package loads in about 1.5-2 minutes, and
the 53 checks after it take a few seconds.

RUNTIME
-------
About 1.5-2.5 minutes end to end, dominated by the one-time import (prop,
flutter, isr, fcs, mass and loft are the slow imports). Target < 3 minutes.

EXIT CODE
---------
Mirrors the 26-M's audit_crosscheck.py exactly: main() returns normally and the
interpreter exits 0 whatever the FAIL count — a FAIL is a finding, not an
error. The only non-zero exits are a crash, and a module a check needs that is
not in the directory (ImportError, raised by load()).
"""
import sys
sys.dont_write_bytecode = True          # modify nothing, not even __pycache__

import io
import contextlib
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

PREFIX = "fischer26e_"

# Layer-1/2 modules, in dependency order; everything else is layer 3 and is
# DISCOVERED, not listed — the 26-M lesson: an audit that names its own subjects
# can only ever check the ones somebody remembered.
LAYER12 = ("pd", "sd")

# The audit's own agreement tolerances. These are NOT design numbers: they are
# how close two modules' values must be for the audit to call them one value.
REL_TOL = 0.02        # 2 % relative, for derived quantities
KG_TOL = 0.005        # kg, for masses (5 g: below any weighing band in the package)
M_TOL = 0.005         # m, for stations and dimensions


def module_tags():
    """Every fischer26e_<tag>.py in the package, layers 1-2 first."""
    found = sorted(
        os.path.basename(p)[len(PREFIX):-len(".py")]
        for p in glob.glob(os.path.join(HERE, PREFIX + "*.py")))
    return [t for t in LAYER12 if t in found] + [t for t in found
                                                 if t not in LAYER12]


def layer3_tags():
    """The layer-3 modules — everything that is not layer 1 or 2."""
    return [t for t in module_tags() if t not in LAYER12]


# ───────────────────────────────────────────────────── quiet module import
_MODULES = {}


def load(tag):
    """Import fischer26e_<tag> once, with its report output suppressed.

    A module a check needs that is not in the directory raises ImportError and
    the audit stops non-zero: that is the one condition, besides a crash, that
    this file treats as an error rather than a finding."""
    if tag in _MODULES:
        return _MODULES[tag]
    if not os.path.exists(os.path.join(HERE, PREFIX + tag + ".py")):
        raise ImportError("%s%s.py is not in %s — a check needs it" % (PREFIX, tag, HERE))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod = __import__(PREFIX + tag)
    _MODULES[tag] = mod
    return mod


_SRC = {}


def src(tag):
    if tag not in _SRC:
        with open(os.path.join(HERE, PREFIX + tag + ".py"), encoding="utf-8") as f:
            _SRC[tag] = f.read().splitlines()
    return _SRC[tag]


def find_lines(tag, pattern):
    """[(lineno, text)] for every source line matching a regex."""
    rx = re.compile(pattern)
    return [(i + 1, t.strip()) for i, t in enumerate(src(tag)) if rx.search(t)]


def cite(tag, pattern, n=0):
    """'fischer26e_<tag>.py:<line>  `<text>`' for the n-th line matching pattern."""
    hits = find_lines(tag, pattern)
    if len(hits) <= n:
        return "%s%s.py — /%s/ NOT FOUND" % (PREFIX, tag, pattern)
    ln, t = hits[n]
    return "%s%s.py:%d  `%s`" % (PREFIX, tag, ln, t[:78])


def cite_after(tag, anchor, pattern):
    """cite() for the first line matching pattern AFTER the first line matching
    anchor (a line inside a given function)."""
    a = find_lines(tag, anchor)
    start = a[0][0] if a else 0
    hits = [(n, t) for n, t in find_lines(tag, pattern) if n > start]
    if not hits:
        return "%s%s.py — /%s/ after /%s/ NOT FOUND" % (PREFIX, tag, pattern, anchor)
    return "%s%s.py:%d  `%s`" % (PREFIX, tag, hits[0][0], hits[0][1][:78])


def _num_in_line(tag, pattern, rx_num):
    """(lineno, value) of the first number matching rx_num on the first source
    line matching pattern — a limit that is typed only inside a report line."""
    for n, t in find_lines(tag, pattern):
        m = re.search(rx_num, t)
        if m:
            return n, float(m.group(1))
    return None, None


def _q(fn, *a, **k):
    """Call a module function with its report output suppressed."""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        return fn(*a, **k)


def rel(a, b):
    return abs(a - b) / max(abs(a), abs(b), 1e-30)


def row_of(rows, prefix, idx=1):
    """The first row whose name starts with prefix (rows renamed in the
    re-baseline are looked up by prefix, never by the full v1 name)."""
    return [r[idx] for r in rows if r[0].startswith(prefix)][0]


# ─────────────────────────────────────────────────────────── check harness
RESULTS = []


def check(cid, title, agree, a_label, a_val, b_label, b_val, where, note=""):
    """Record one check. `agree` True => no contradiction."""
    RESULTS.append((cid, title, bool(agree)))
    print()
    print(f"  {cid}  {title}")
    print(f"      {'PASS — values agree' if agree else 'FAIL — CONTRADICTION LIVE'}")
    print(f"      {a_label:<50} {a_val}")
    print(f"      {b_label:<50} {b_val}")
    try:
        fa, fb = float(a_val), float(b_val)
        if fa and fb:
            print(f"      {'ratio b/a':<50} {fb/fa:.4f}   delta {fb-fa:+.6g}")
    except (TypeError, ValueError):
        pass
    for w in (where if isinstance(where, (list, tuple)) else [where]):
        print(f"      source: {w}")
    if note:
        for ln in note.strip().splitlines():
            print(f"      {ln.strip()}")


def hdr(t):
    print()
    print("=" * 92)
    print(t)
    print("=" * 92)


def preload():
    """Import every discovered module once. Reports what was found; imports
    nothing it did not discover and runs no main()."""
    hdr("MODULES — discovered by glob, imported once, no main() called")
    tags = module_tags()
    for t in tags:
        load(t)
    print(f"  layers 1-2: {', '.join(t for t in tags if t in LAYER12)}")
    print(f"  layer 3 ({len(layer3_tags())}): {', '.join(layer3_tags())}")
    pd = load("pd")
    print(f"  baseline: MTOW {pd.MTOW:.2f} kg, S {pd.S_REF:.2f} m^2, pod {pd.L_POD:.2f} m, "
          f"{pd.PACK['S']}S{pd.PACK['P']}P, requirement {pd.T_ONSTATION_REQ:.2f} h on station")


# ══════════════════════════════════════════════ GROUP M — mass and balance
def group_m():
    hdr("M. MASS AND BALANCE (A-1 .. A-15)")
    pd, sd, mass = load("pd"), load("sd"), load("mass")
    lam, fl, install = load("lam"), load("flutter"), load("install")
    loft, env, mfg, rec, dyn = load("loft"), load("env"), load("mfg"), load("rec"), load("dyn")

    # C-1 — MTOW (layer 1's frozen figure vs the composed one, on mass's own band)
    tol1 = mass.CONV_TOL_MTOW_FRAC * pd.MTOW
    d1 = mass.MTOW_COMPOSED - pd.MTOW
    check("C-1", "MTOW: layer 1's frozen figure vs the composed statement",
          abs(d1) <= tol1,
          "pd.MTOW (kg)", f"{pd.MTOW:.3f}",
          "mass.MTOW_COMPOSED (kg)", f"{mass.MTOW_COMPOSED:.3f}",
          [cite("pd", r"^MTOW ="), cite("mass", r"^MTOW_COMPOSED"), cite("mass", r"^CONV_TOL_MTOW_FRAC")],
          note=f"""
          {d1:+.3f} kg ({d1/pd.MTOW:+.2%}) against mass's convergence band +/-{tol1:.3f} kg
          ({mass.CONV_TOL_MTOW_FRAC:.0%}); {mass.N_CONVERGED} of {len(mass.CONVERGENCE)} of mass's convergence rows inside tolerance.
          By owner: """ + ", ".join(f"{k} {v:+.2f}" for k, v in mass.DELTA_BY_MODULE.items()) + f"""
          {'the modules that bind MTOW = pd.MTOW (dyn, rec, ops, fcs, flutter, sd) now describe the composed aircraft.' if abs(d1) <= tol1 else 'every module binding MTOW = pd.MTOW describes a different aircraft.'}
          band / mass's catapult growth margin = {tol1:.3f} / {mass.NTE_CATAPULT:+.3f} kg (C-47); the residual is
          {'inside' if abs(d1) <= mass.NTE_CATAPULT else 'OUTSIDE'} that margin.""")

    # C-2 — aft static margin (governing: element CG where dyn is present)
    sm_gov = mass.SM_AFT_GOVERNING
    check("C-2", "aft static margin at the composed CG vs the 5 % gate",
          sm_gov >= pd.SM_GATE,
          "pd.SM_GATE (fraction of MAC)", f"{pd.SM_GATE:.4f}",
          "mass.SM_AFT_GOVERNING (fraction of MAC)", f"{sm_gov:.4f}",
          [cite("pd", r"^SM_GATE"), cite("mass", r"^SM_AFT_GOVERNING"), cite("pd", r"^X_LE_ROOT")],
          note=f"""
          composed CG {mass.CG_FWD_COMPOSED:.2%} .. {mass.CG_AFT_COMPOSED:.2%} MAC; NP {mass.X_NP:.2%} (sd), {mass.X_NP_LOFT:.2%} (loft's pod);
          row-CG margin {mass.SM_AFT_COMPOSED:.2%}, governing (dyn's element CG) {sm_gov:.2%}:
          {'MET — R-PD-CG moved the wing to x ' + format(pd.X_LE_ROOT, '.3f') + ' m and the pack sits ahead of it.' if sm_gov >= pd.SM_GATE else 'the aircraft is below the gate at the aft fit.'}
          mass's pack-station ceiling for the gate: x {mass.X_PACK_CLOSE:.3f} m (as packed {mass.X_PACK_NOW:.3f} m).""")

    # C-3 — tail row station (dyn's own band) and the gate it moves
    els = dyn.inertia_elements()
    tail_names = ("boom", "h-tail plate", "fin plate")
    m_t = sum(e[1] for e in els if e[0] in tail_names)
    x_t = sum(e[1] * e[2] for e in els if e[0] in tail_names) / m_t
    x_row = row_of(pd.MASS_ITEMS, "tail booms", 2)
    x_np = pd.neutral_point()[0]
    sm_dist = x_np - max(tt["cg_frac"] for _, tt in dyn.INERTIA_BY_FIT)
    check("C-3", "tail-row station: layer 1's point vs dyn's distributed centroid",
          abs(x_row - x_t) <= dyn.TOL_TAIL_ROW_X and sm_dist >= pd.SM_GATE,
          "pd MASS_ITEMS 'tail booms + empennage' x (m)", f"{x_row:.4f}",
          "dyn distributed boom+tail centroid x (m)", f"{x_t:.4f}",
          [cite("pd", r'rows\.append\(\("tail booms'), cite("dyn", r"^TOL_TAIL_ROW_X"),
           cite("dyn", r"def upstream_report")],
          note=f"""
          delta {x_t - x_row:+.4f} m against dyn's band {dyn.TOL_TAIL_ROW_X:.3f} m (v1: +0.392 m).
          most-aft fit SM on dyn's element CG, layer 1's mass {sm_dist:.2%} vs gate {pd.SM_GATE:.0%}.
          residual: the element CG sits {dyn.INERTIA_FULL['cg_shift_mac']:+.2%} MAC from the row CG (dyn band {dyn.TOL_CG_SHIFT_MAC:.1%}) —
          the servo row is lumped halfway to the tail; mass's governing margin (C-2) carries it.""")

    # C-4 — wing row, lam vs flutter (like for like: servos out of flutter's row)
    check("C-4", "wing row: lam's ply-built vs flutter's build-up (servos counted once)",
          abs(fl.M_WING_TOTAL - lam.M_WING_ROW) < KG_TOL and fl.SERVOS_IN_ROWS == 0.0 and fl.HAVE_LAM,
          "flutter.M_WING_TOTAL (kg)", f"{fl.M_WING_TOTAL:.3f}",
          "lam.M_WING_ROW (kg)", f"{lam.M_WING_ROW:.3f}",
          [cite("flutter", r"^M_WING_TOTAL"), cite("lam", r"^M_WING_ROW"),
           cite("flutter", r"^SERVOS_IN_ROWS")],
          note=f"""
          flutter.SERVOS_IN_ROWS = {fl.SERVOS_IN_ROWS:.3f} kg (v1 carried 5 x SERVO_EACH); flutter builds its box from lam's
          section (flutter.HAVE_LAM = {fl.HAVE_LAM}): modes and V_f are on the structure lam lays.""")

    # C-5 — tail row
    check("C-5", "tail row: lam vs flutter (servos out, lam's tube)",
          abs(fl.M_TAIL_TOTAL - lam.M_TAIL_ROW) < KG_TOL and fl.SERVOS_IN_ROWS == 0.0,
          "flutter.M_TAIL_TOTAL (kg)", f"{fl.M_TAIL_TOTAL:.3f}",
          "lam.M_TAIL_ROW (kg)", f"{lam.M_TAIL_ROW:.3f}",
          [cite("flutter", r"^M_TAIL_TOTAL"), cite("lam", r"^M_TAIL_ROW")],
          note="the tube flutter runs on is lam's (C-36).")

    # C-6 — wing row name
    servo_rows = [r[0] for r in pd.MASS_ITEMS if "servo" in r[0].lower()]
    check("C-6", "pd MASS_ITEMS names servos in exactly one row",
          len(servo_rows) == 1,
          "rows that should name servos", 1,
          "rows whose name says 'servo'", len(servo_rows),
          cite("pd", r'rows\.append\(\("wing structure'),
          note="\n".join(f"  row: '{n}'" for n in servo_rows) + """
          v1's wing row said 'incl. ailerons + servos' (the reason flutter counted them twice).""")

    # C-7 — install motor group scalar
    mg_items = sum(m for _n, m, _x, _b in install.ITEMS["motor_group"])
    hs = [m for n, m, _x, _b in install.ITEMS["motor_group"] if n.startswith("ESC heatsink")]
    check("C-7", "install: MOTOR_GROUP_MASS vs its own itemised motor group",
          abs(install.MOTOR_GROUP_MASS - mg_items) < KG_TOL,
          "install.MOTOR_GROUP_MASS (kg)", f"{install.MOTOR_GROUP_MASS:.4f}",
          "sum(install.ITEMS['motor_group']) (kg)", f"{mg_items:.4f}",
          [cite("install", r"^MOTOR_GROUP_MASS"), cite("install", r"^MOTOR_GROUP_DELTA")],
          note=f"""
          the ITEMS include the ESC heatsink + ram duct ({hs[0] if hs else 0:.4f} kg); MOTOR_GROUP_DELTA {install.MOTOR_GROUP_DELTA:+.4f} kg
          against layer 1's row.""")

    # C-8 — pack keel, and the mount row mass vs mfg
    kk = [m for n, m, _b in install.PACK_STRUCT_ROWS if n.startswith("crash keel")][0]
    mount_mass = row_of(mass.COMPOSED["rows"], "pack mounting")
    check("C-8", "pack keel: install's vs lam's (and the mount row mass vs mfg)",
          abs(kk - lam.M_KEEL_LAM) < KG_TOL,
          "install crash keel (kg)", f"{kk:.4f}",
          "lam.M_KEEL_LAM (kg)", f"{lam.M_KEEL_LAM:.4f}",
          [cite("install", r"^PACK_STRUCT_ROWS"), cite("lam", r"^M_KEEL_LAM"),
           cite("mfg", r"^M_PACK_STRUCT")],
          note=f"""
          two sizings of one part ({lam.M_KEEL_LAM/kk:.1f}x). mass ADOPTED install's whole retention ({mount_mass:.3f} kg row);
          mfg's BOM carries lam's keel + install's frames/rails ({mfg.M_PACK_STRUCT:.3f} kg row):
          the two adjudicating modules disagree by {mfg.M_PACK_STRUCT - mount_mass:+.3f} kg on this row (the largest term of C-14).""")

    # C-9 — ring frames at the pack bay
    fr_inst = sum(m for n, m, _b in install.PACK_STRUCT_ROWS if n.startswith("ring frames"))
    fr_lam_rows = [(n, v) for n, v in lam.POD["rows"] if n.startswith("ring frames")]
    fr_lam = sum(v for _n, v in fr_lam_rows)
    pod_part = [p for n, ps in mass.COMPOSED["parts"] if n.startswith("fuselage pod") for p in ps][0]
    mnt_part = [p for n, ps in mass.COMPOSED["parts"] if n.startswith("pack mounting") for p in ps][0]
    both = (fr_inst > 0 and fr_lam > 0 and pod_part[2] == "lam" and mnt_part[2] == "install")
    bay = [x for n, x in loft.FRAMES if "(retention)" in n]
    bay_len = (max(bay) - min(bay)) if len(bay) >= 2 else float("nan")
    check("C-9", "pack-bay ring frames carried once (install's vs lam's pod frames)",
          not both,
          "install pack ring frames, fwd + aft (kg)", f"{fr_inst:.4f}",
          "lam pod ring frames, all stations (kg)", f"{fr_lam:.4f}",
          [cite("install", r"^FRAME ="), cite("lam", r"^POD = "), cite("loft", r"^FRAMES = "),
           cite("mass", r"ring frames at the pack bay")],
          note=f"""
          mass adopts lam's pod row (owner '{pod_part[2]}') AND install's mount row (owner '{mnt_part[2]}'), mfg's BOM
          carries both too. loft now cuts the stations: {len(loft.FRAMES)} frames, the two at the pack faces named
          '(retention)' — install's — {bay_len*1000:.0f} mm apart; lam's row is '{fr_lam_rows[0][0] if fr_lam_rows else '-'}' on a
          uniform pitch that crosses that bay. Double count present by construction; its size is lam's frames
          inside the bay, not install's {fr_inst:.3f} kg.""")

    # C-10 — pod shell area (and the pod row it prices)
    pod_m = row_of(mass.COMPOSED["rows"], "fuselage pod")
    pod_g = [r[2] for r in mfg.RECON if r[0].startswith("fuselage pod")][0]
    swet_loft = loft.SWET["pod"] if isinstance(loft.SWET, dict) else loft.SWET
    check("C-10", "pod shell area: lam (layer 1's pod) vs loft's lofted pod",
          rel(lam.A_POD_WET, swet_loft) < REL_TOL,
          "lam.A_POD_WET (m^2)", f"{lam.A_POD_WET:.4f}",
          "loft.SWET['pod'] (m^2)", f"{swet_loft:.4f}",
          [cite("lam", r"^A_POD_WET"), cite("env", r"^A_POD_WET"), cite("mfg", r"^M_POD\b"),
           cite("loft", r"^POD_MASS_LOFT")],
          note=f"""
          lam (and env's pack thermal network) use pi D L x 0.80 on pd's pod; loft's mesh wets {swet_loft:.3f} m^2
          (lengths agree, C-11: the difference is the section, incl. the {loft.D_POD_EQ_MAX_LOFT*1000:.0f} mm turret bulge).
          the pod row four ways: mass {pod_m:.3f} kg (pd's snapshot), mfg {pod_g:.3f} (lam at loft's area),
          lam's own {lam.M_POD_LAM:.3f}, loft's drawn {loft.POD_MASS_LOFT:.3f} (loft POD_SHELL_KG_M2 {loft.POD_SHELL_KG_M2:.2f} kg/m^2).""")

    # C-11 — pod length
    check("C-11", "pod length: layer 1 vs loft",
          abs(pd.L_POD - loft.L_POD_LOFT) < M_TOL,
          "pd.L_POD (m)", f"{pd.L_POD:.3f}",
          "loft.L_POD_LOFT (m)", f"{loft.L_POD_LOFT:.3f}",
          [cite("pd", r"^L_POD"), cite("pd", r"^def pod_length"), cite("loft", r"^L_POD_LOFT")],
          note=f"""
          loft's least packable length starts at pd.L_POD and grows only if an item does not fit: stretch
          {loft.DL_POD*1000:+.0f} mm. pd's rule L = X_LE_ROOT + c_root + POD_AFT_OF_TE ({pd.POD_AFT_OF_TE:.3f} m) carries the bay.""")

    # C-12 — volume closure: pd's width allowance vs the built module
    v = pd.volume_closure()
    check("C-12", "pd.volume_closure(): the wall allowance vs the built module",
          abs(pd.PACK_WALL_ALLOW - mfg.WALL_ALLOW_MFG) <= mfg.WALL_ALLOW_TOL and mfg.COLS_HOLD,
          "pd.PACK_WALL_ALLOW per side (m)", f"{pd.PACK_WALL_ALLOW:.4f}",
          "mfg.WALL_ALLOW_MFG per side (m)", f"{mfg.WALL_ALLOW_MFG:.4f}",
          [cite("pd", r"W_in = D_POD_EQ"), cite("pd", r"^PACK_WALL_ALLOW"), cite("mfg", r"^WALL_ALLOW_MFG")],
          note=f"""
          pd's W_in {v['W_in']*1000:.1f} mm is now the width left for CELLS after foam, film, enclosure and clearance;
          {v['cols']} columns counted, mfg's build keeps {mfg.COLS_MFG} (cols hold: {mfg.COLS_HOLD}); module {mfg.STACK['module_w']*1000:.1f} mm.""")

    # C-13 — insulation thickness
    check("C-13", "pack foam: install's thickness vs env's adopted thickness",
          abs(install.INS_T - env.INS_T_ADOPTED) < 1e-6,
          "install.INS_T (m)", f"{install.INS_T:.4f}",
          "env.INS_T_ADOPTED (m)", f"{env.INS_T_ADOPTED:.4f}",
          [cite("install", r"^INS_T ="), cite("env", r"^INS_T_ADOPTED")],
          note=f"""
          install's foam row {install.M_FOAM:.3f} kg; env's delta {env.FOAM_MASS_DELTA:+.3f} kg. The conductance the two files
          derive from the same foam still differs (C-52).""")

    # C-14 — BOM vs composed
    rows_m = {r[0]: r[1] for r in mass.COMPOSED["rows"]}
    diffs = [(n, g - rows_m[n]) for n, _l1, g, _s in mfg.RECON if abs(g - rows_m[n]) > KG_TOL]
    agree_now = [n for n, _l1, g, _s in mfg.RECON if abs(g - rows_m[n]) <= KG_TOL
                 and n.split(" ")[0] in ("gimbal", "recovery", "servos")]
    check("C-14", "mfg's BOM mass vs mass's composed MTOW",
          abs(mfg.BOM_MASS - mass.MTOW_COMPOSED) < KG_TOL,
          "mfg.BOM_MASS (kg)", f"{mfg.BOM_MASS:.3f}",
          "mass.MTOW_COMPOSED (kg)", f"{mass.MTOW_COMPOSED:.3f}",
          [cite("mfg", r"^BOM_MASS"), cite("mfg", r"^M_GIMBAL"), cite("mfg", r"^M_REC_SYS"),
           cite("mfg", r"^MTOW_CONVERGED")],
          note="row by row, mfg minus mass (kg):\n"
               + "\n".join(f"  {n[:44]:44s} {d:+.3f}" for n, d in diffs)
               + f"""
          rows v1 found apart that now agree: {', '.join(n.split(' (')[0] for n in agree_now) or 'none'}.
          what is left: the keel (C-8), loft's pod area (C-10), the propulsion bus (C-45), env's heater kit.
          mfg calls its BOM converged on ATP-1's +/-{mfg.CONV_TOL_KG:.2f} kg band against mass's growth margins
          {mass.NTE_CATAPULT:+.2f} kg (launch) / {mass.NTE_ONSTATION:+.2f} kg (on station): the gap is {'inside' if abs(mfg.BOM_MASS - mass.MTOW_COMPOSED) <= min(mass.NTE_CATAPULT, mass.NTE_ONSTATION) else 'OUTSIDE'} both (C-47).""")

    # C-15 — recovery system mass
    rec_row = row_of(pd.MASS_ITEMS, "recovery")
    check("C-15", "recovery system: rec at the mass it converged on vs at the composed mass",
          abs(rec.M_REC - mass.M_REC_COMPOSED) < KG_TOL,
          "rec.M_REC (kg)", f"{rec.M_REC:.3f}",
          "mass.M_REC_COMPOSED (kg)", f"{mass.M_REC_COMPOSED:.3f}",
          [cite("rec", r"^M_REC"), cite("rec", r"^MTOW"), cite("mass", r"^M_REC_COMPOSED")],
          note=f"""
          rec converged on {rec.M_TOTAL_REC:.2f} kg suspended; the aircraft is {mass.MTOW_COMPOSED:.2f} kg. layer 1's row {rec_row:.3f} kg
          (REC_FRAC {pd.REC_FRAC} x pd._SIZED['m'], not x MTOW: {rec.M_REC - rec_row:+.3f} kg, inside rec's band).""")


# ═════════════════════════════════════════ GROUP P — performance and energy
def group_p():
    hdr("P. PERFORMANCE AND ENERGY (A-16 .. A-25)")
    pd, mass, prop, sig = load("pd"), load("mass"), load("prop"), load("sig")
    isr, sysm, env, fcs, ops = load("isr"), load("sys"), load("env"), load("fcs"), load("ops")
    req = pd.T_ONSTATION_REQ

    # C-16 — requirement at the composed mass
    check("C-16", "on-station time at the composed mass vs the requirement",
          mass.T_ONSTATION_COMPOSED >= req,
          "pd.T_ONSTATION_REQ (h)", f"{req:.3f}",
          "mass.T_ONSTATION_COMPOSED (h, full chain)", f"{mass.T_ONSTATION_COMPOSED:.3f}",
          [cite("pd", r"^T_ONSTATION_REQ"), cite("mass", r"^T_ONSTATION_COMPOSED =")],
          note=f"""
          margin {mass.T_ONSTATION_COMPOSED - req:+.3f} h = {mass.NTE_ONSTATION:+.2f} kg of growth (mass NTE table);
          v1 asked this of 4 h ({pd.T_ONSTATION_F7E:.1f} h survives as pd.T_ONSTATION_F7E).""")

    # C-17 — fixed point at the requirement
    closes_l1 = pd._SIZED is not None
    closes_c = mass.SIZED_COMPOSED is not None
    check("C-17", "a design fixed point at the requirement exists (layer 1 vs composed build-ups)",
          closes_l1 == closes_c,
          "pd._SIZED closes", closes_l1,
          "mass.SIZED_COMPOSED closes", closes_c,
          [cite("pd", r"^_SIZED ="), cite("mass", r"^SIZED_COMPOSED ="), cite("mass", r"^T_CLOSING_MAX")],
          note=f"""
          with every layer-3 ratio in the loop the longest station that closes is {mass.T_CLOSING_MAX:.2f} h against
          {req:.2f} h. (4 h had none; 2.0 h diverged 58 -> 74 -> 90 kg, pd docstring.)""")

    # C-18 — requirement at layer 1's own mass on the layer-3 chain
    t_full_l1m = [row for row in mass.MISSION_TABLE if row[0] == "FULL"][0][2][0]
    t_bemt_l1m = [row for row in mass.MISSION_TABLE if row[0] == "BEMT"][0][2][0]
    check("C-18", "on-station at layer 1's OWN mass: pd's chain vs mass's layer-3 chain",
          rel(pd.T_ONSTATION_AVAIL, t_full_l1m) < 0.01 and t_full_l1m >= req,
          "pd.T_ONSTATION_AVAIL (h)", f"{pd.T_ONSTATION_AVAIL:.3f}",
          "mass endurance(pd.MTOW, 'FULL') (h)", f"{t_full_l1m:.3f}",
          [cite("pd", r"^T_ONSTATION_AVAIL"), cite("mass", r"^MISSION_TABLE")],
          note=f"""
          prop's BEMT eta and shaft map alone: {t_bemt_l1m:.3f} h; + sys's station hotel: {t_full_l1m:.3f} h. pd now carries both
          as snapshots. prop's OWN full chain (its motor and ESC loss models) says otherwise: C-48.""")

    # C-19 — top-of-climb RoC
    rt = pd.climb_energy(pd.MTOW, pd.FIELD_ELEV_DESIGN, pd.CRUISE_ALT)[2]
    rp = _q(prop.wot_point, prop.PROP, prop.climb_speed(pd.CRUISE_ALT), pd.CRUISE_ALT)["roc"]
    check("C-19", "top-of-climb rate of climb: pd.climb_energy() vs prop's BEMT/motor",
          rel(rt, rp) < REL_TOL,
          "pd.climb_energy(...)[2] (m/s)", f"{rt:.3f}",
          "prop.wot_point(...)['roc'] (m/s)", f"{rp:.3f}",
          [cite("pd", r"^def climb_energy"), cite("pd", r"^def shaft_power_available\b"), cite("prop", r"def wot_point")],
          note=f"""
          layer 1 now reads a WOT shaft-power table (R-PD-MOTOR x the U11's), not V x I_max at any rpm:
          {rt/rp-1:+.1%}. pd.PROP_D_IN {pd.PROP_D_IN:.0f} in vs prop.PROP_D_IN {prop.PROP_D_IN:.0f} in.""")

    # C-20 — endurance_at off the design AGL (now with its h_agl argument)
    rows = []
    for h in (300.0, 5000.0):
        right = sig.altitude_endurance(h)["t"]
        l1 = pd.endurance_at(sig.H_FIELD, h_agl=h)[0]
        rows.append((h, l1, right))
    worst = max(rows, key=lambda r: rel(r[1], r[2]))
    check("C-20", "pd.endurance_at(h_agl=) off the design AGL vs sig's climb-to-altitude",
          all(rel(a, b) < 0.01 for _h, a, b in rows),
          f"pd.endurance_at(h_agl={worst[0]:,.0f}) (h)", f"{worst[1]:.3f}",
          f"sig.altitude_endurance({worst[0]:,.0f}) (h)", f"{worst[2]:.3f}",
          [cite("pd", r"^def endurance_at"), cite("sig", r"^def altitude_endurance\b")],
          note="\n".join(f"  {h:6,.0f} m AGL: pd {a:.3f} h, sig {b:.3f} h" for h, a, b in rows) + """
          v1's field-shift call is no longer needed; the AGL is an argument.""")

    # C-21 — turret drag
    check("C-21", "turret drag: pd's Cd and ball vs isr's build-up",
          abs(pd.CD_TURRET - isr.CD_TURRET_BARE) < 1e-9 and abs(pd.GIMBAL_D - isr.TURRET_D_N6) < M_TOL,
          "pd.CD_TURRET  (ball pd.GIMBAL_D m)", f"{pd.CD_TURRET:.4f}  ({pd.GIMBAL_D:.3f})",
          "isr.CD_TURRET_BARE (ball isr.TURRET_D_N6 m)", f"{isr.CD_TURRET_BARE:.4f}  ({isr.TURRET_D_N6:.3f})",
          [cite("pd", r"^CD_TURRET"), cite("isr", r"^CD_TURRET_BARE"), cite("isr", r"^TURRET_D_N6")],
          note=f"""
          pd flies the N6 ({pd.GIMBAL_MASS:.2f} kg, isr {isr.GIMBAL_MASS_N6:.2f}) on isr's bare Cd. isr: N6 bare {isr.T_ONSTATION_N6_BARE:.2f} h,
          faired {isr.T_ONSTATION_N6_FAIRED:.2f} h vs pd {pd.T_ONSTATION_AVAIL:.2f} h.""")

    # C-22 — station hotel
    check("C-22", "station hotel load: layer 1 vs sys's phase build-up",
          rel(pd.HOTEL_W, sysm.HOTEL_STATION_W) < 0.01,
          "pd.HOTEL_W (W)", f"{pd.HOTEL_W:.2f}",
          "sys.HOTEL_STATION_W (W)", f"{sysm.HOTEL_STATION_W:.2f}",
          [cite("pd", r"^HOTEL_W"), cite("sys", r"^HOTEL_STATION_W")],
          note="pd carries sys's figure as a snapshot line (DC/DC losses and duty cycles).")

    # C-23 — pitot heater power
    lit = find_lines("sys", r"^ENV_PITOT_ICING_W\s*=\s*[0-9.]+")
    check("C-23", "pitot heater: sys's budget (fcs inherits it) vs env's icing requirement",
          abs(sysm.PITOT_HEAT_W - env.P_PITOT_ICING_W) < 0.05 and not lit,
          "sys.PITOT_HEAT_W = fcs.PITOT_HEAT_W (W)", f"{sysm.PITOT_HEAT_W:.2f}",
          "env.P_PITOT_ICING_W (W)", f"{env.P_PITOT_ICING_W:.2f}",
          [cite("sys", r"^PITOT_HEAT_W"), cite("sys", r"^ENV_PITOT_ICING_W"),
           cite("env", r"P_PITOT_ICING_W ="), cite("pd", r"pitot heat idle")],
          note=f"""
          sys binds env's figure (no literal: {len(lit)} typed lines); fcs's air-data-loss case runs on {fcs.PITOT_HEAT_W:.1f} W.
          pd still folds the probe into a 5 W 'idle' line: a clear-air hotel (env finding 3).""")

    # C-24 — icing: the requirement vs the iced sortie, and who owns the rule
    pd_qual = find_lines("pd", r"(?i)clear air|visible moisture")
    ops_rule = find_lines("ops", r"R-OPS-16")
    fcs_floor = getattr(fcs, "V_ICE_FLOOR_SRC", "")
    owned = bool(ops_rule) and "env" in str(fcs_floor)
    check("C-24", "the requirement vs env's iced sortie (qualifier and rule owner)",
          env.T_ICING_H >= req or (bool(pd_qual) and owned),
          "pd.T_ONSTATION_REQ (h), qualifier lines in pd", f"{req:.3f}  ({len(pd_qual)} lines)",
          "env.T_ICING_H (h, -10 C in cloud)", f"{env.T_ICING_H:.3f}",
          [cite("env", r"^T_ICING_H"), cite("env", r"^R_ENV_7 = "), cite("ops", r"R-OPS-16"),
           cite("fcs", r"V_ICE_FLOOR_TAS = env\.R_ENV_7"), cite("pd", r"^T_ONSTATION_REQ")],
          note=f"""
          the rule now has an owner: ops R-OPS-16 ({len(ops_rule)} lines), fcs enforces env's floor
          ({fcs.V_ICE_FLOOR_TAS:.2f} m/s TAS, source '{fcs_floor}'); env.R_ENV_7 states the requirement 'IN CLEAR AIR'
          and meets_req_iced = {env.R_ENV_7.get('meets_req_iced')}. Layer 1's requirement carries no qualifier.
          env assumes {env.CLOUD_FRACTION:.0%} of cold-season station time in cloud (no climatology cited).""")

    # C-25 — cold corner
    t_pd_arctic = pd.endurance_at(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[0]
    T_cr = pd.isa(pd.CRUISE_ALT, pd.DT_COLD)[1] - 273.15
    readings = [("ISA-55, 500 m", env.T_ARCTIC_WITH_HEATER_H), ("ISA-55, 1,500 m", env.T_ARCTIC_MTN_WITH_HEATER_H),
                ("-40 C static, 500 m", env.T_ARCTIC_M40_WITH_HEATER_H),
                ("-40 C static, 1,500 m", env.T_ARCTIC_M40_MTN_WITH_HEATER_H)]
    readings = [("-40 C static at station, 500 m field (adopted)", env.T_ARCTIC_WITH_HEATER_H),
                ("same air, 1,500 m field", env.T_ARCTIC_MTN_WITH_HEATER_H)]
    one_corner = abs(T_cr - pd.T_AMB_MIN) < 0.01 and env.DT_M40_DESIGN == pd.DT_COLD
    check("C-25", "arctic corner: one definition (pd.DT_COLD, env) and the requirement at it",
          one_corner and env.T_ARCTIC_WITH_HEATER_H >= req,
          "pd.DT_COLD (K) -> static at station (C)", f"{pd.DT_COLD:+.2f} -> {T_cr:.2f}",
          "env adopted corner, heaters charged (h)", f"{env.T_ARCTIC_WITH_HEATER_H:.3f}  (req {req:.2f})",
          [cite("pd", r"^DT_COLD ="), cite("pd", r"^DT_COLD_GROUND"), cite("env", r"^DT_M40_DESIGN"),
           cite("env", r"^T_ARCTIC_WITH_HEATER_H")],
          note=f"""
          revision 3: the cold corner is {pd.T_AMB_MIN:.0f} C static at station altitude, in flight; the ground soak runs on
          pd.DT_COLD_GROUND ({pd.DT_COLD_GROUND:+.2f} K). env with heaters: """
               + "; ".join(f"{lbl} {t:.3f} h {'MET' if t >= req else 'FAILED'}" for lbl, t in readings) + f""".
          pd's own figure at the corner charges no heaters ({t_pd_arctic:.3f} h); env's is the one that counts. The
          mountain field in the same air is a published corner below the requirement (R-ENV-7 band).""")


# ═══════════════════════════════════════ GROUP L — launch, recovery, operations
def group_l():
    hdr("L. LAUNCH, RECOVERY, OPERATIONS (A-26 .. A-33)")
    pd, sd, mass, ops, rec = load("pd"), load("sd"), load("mass"), load("ops"), load("rec")
    dyn, fcs, sysm, loft = load("dyn"), load("fcs"), load("sys"), load("loft")

    # C-26 — the launcher at the composed mass
    L0, LC = mass.LAUNCH_OPS_AT_L1, mass.LAUNCH_OPS_AT_C
    ok = LC["p_rated"] and LC["g_ok"] and LC["grad_ok"]
    check("C-26", "ops's launcher at its hot-high corner: layer 1's mass vs composed",
          ok,
          "charge at pd.MTOW / at composed (bar g)", f"{L0['p0']/ops.PA_PER_BAR:.2f} / {LC['p0']/ops.PA_PER_BAR:.2f}",
          "ops.P_WORK_MAX_BARG (bar g)", f"{ops.P_WORK_MAX_BARG:.2f}",
          [cite("ops", r"^P_WORK_MAX_BARG"), cite("ops", r"^MTOW"), cite("mass", r"^LAUNCH_OPS_AT_C")],
          note=f"""
          peak rail g   {L0['run']['n_pk']:.3f} -> {LC['run']['n_pk']:.3f} g vs ops.CAT_G_MAX {ops.CAT_G_MAX:.1f} g (gimbal/pack limit)
          release grad  {L0['grad']:.4f} -> {LC['grad']:.4f} vs gate {pd.CAT_CLIMB_GATE}
          at {mass.MTOW_COMPOSED:.2f} kg the corner ({ops.LAUNCH_CORNER[0]:,.0f} m, ISA+{ops.LAUNCH_CORNER[1]:.0f}) is {'MET' if ok else 'NOT met'}: pd's W/S rule is
          bounded by this launcher; growth margin to the g limit {mass.NTE_CATAPULT:+.3f} kg (C-47).""")

    # C-27 — launch_case viscosity: the field is now (h, dT)
    hC, dTC = ops.LAUNCH_CORNER
    lc = pd.launch_case(pd.MTOW, h=hC, dT=dTC)
    rhoC, _TC, mu_f = pd.isa(hC, dTC)
    D_f = pd.power_required_level(pd.MTOW, lc["V_exit"], rhoC, mu_f, hotel=0.0)[3]
    g_f = (lc["T"] - D_f) / (pd.MTOW * pd.G0)
    check("C-27", "pd.launch_case(): release drag on the field's viscosity",
          abs(lc["grad"] - g_f) < 1e-9,
          "pd.launch_case(h, dT)['grad']", f"{lc['grad']:.5f}",
          "same, drag on isa(h, dT) viscosity", f"{g_f:.5f}",
          [cite("pd", r"^def launch_case"), cite_after("pd", r"^def launch_case", r"rho, _, mu = isa\(h, dT\)")],
          note="""
          launch_case takes the field as (h, dT); a bare rho is read as a standard-day density altitude.
          ops's convergence rows call it with (h, dT).""")

    # C-28 — the rail at the corner vs its g limit, and the shoe load it passes
    shoe_ok = rel(sd.P_SHOE_ULT, ops.P_SHOE_FWD_ULT) < REL_TOL
    check("C-28", "layer 1's rail at the hot-high corner vs its g limit, and sd's shoe load",
          lc["a_g"] <= pd.CAT_G_MAX and shoe_ok,
          "pd.launch_case(corner)['a_g'] / pd.CAT_G_MAX (g)", f"{lc['a_g']:.3f} / {pd.CAT_G_MAX:.1f}",
          "shoe fwd ultimate: sd corner peak / ops corner peak (N)", f"{sd.P_SHOE_ULT:,.0f} / {ops.P_SHOE_FWD_ULT:,.0f}",
          [cite("pd", r"^CAT_STROKE"), cite("pd", r"^CAT_G_MAX"), cite("ops", r"^P_SHOE_FWD_ULT ="),
           cite("sd", r"^A_RAIL_SHOE"), cite("sd", r"^P_SHOE_ULT")],
          note=f"""
          rail: pd's launch g is now on ops's {pd.CAT_STROKE:.2f} m stroke ({lc['a_g']:.2f} g mean) -> {'MET' if lc['a_g'] <= pd.CAT_G_MAX else 'FAILED'}.
          shoe: sd sizes on the corner PEAK ({sd.A_RAIL_SHOE:.3f} g from pd's ratio and mean) against ops's rail peak
          {ops.N_X_PEAK_CORNER:.3f} g: {sd.P_SHOE_ULT/ops.P_SHOE_FWD_ULT-1:+.1%} -> {'one figure' if shoe_ok else 'two figures'}.""")

    # C-29 — airbag at the composed mass
    ab = mass.AIRBAG_AT_C
    check("C-29", "airbag height: rec's design vs what the composed mass needs",
          rec.AIRBAG_H0_ADOPTED >= mass.AIRBAG_H0_NEED_C - M_TOL and not ab["r"]["bottomed"],
          "rec.AIRBAG_H0_ADOPTED (m)", f"{rec.AIRBAG_H0_ADOPTED:.4f}",
          "mass.AIRBAG_H0_NEED_C (m)", f"{mass.AIRBAG_H0_NEED_C:.4f}",
          [cite("rec", r"^AIRBAG_H0_ADOPTED"), cite("rec", r"^PROUD_LAND"), cite("mass", r"^AIRBAG_AT_C")],
          note=f"""
          rec's bag at {mass.MTOW_COMPOSED:.2f} kg: bottomed = {ab['r']['bottomed']}, peak {ab['r']['n_peak']:.2f} g, ok = {ab['ok']}.
          canopy re-converged at the composed mass {mass.CANOPY_S_C:.2f} m^2 vs rec's {rec.S_O:.2f} m^2.
          the bag is sized for the adopted PROUD turret ({rec.PROUD_LAND*1000:.0f} mm below the belly, C-50); a retracted
          turret would need {rec.AIRBAG_H0_RETRACT*1000:.0f} mm. Tolerance {M_TOL*1000:.0f} mm (the station tolerance).""")

    # C-30 — recovery height floor: sd's placeholder deleted, consumers read rec
    sd_h = find_lines("sd", r"h_min = 2\.0")
    readers = [("fcs.H_DEPLOY_MIN", fcs.H_DEPLOY_MIN), ("ops.H_MIN_UPSET", ops.H_MIN_UPSET)]
    check("C-30", "minimum safe deployment height: one figure (rec's), read by fcs and ops",
          not sd_h and all(abs(v - rec.H_MIN_UPSET) < 1e-9 for _n, v in readers),
          "sd placeholder lines / fcs / ops (m AGL)",
          f"{len(sd_h)} / {fcs.H_DEPLOY_MIN:.1f} / {ops.H_MIN_UPSET:.1f}",
          "rec.H_MIN_UPSET (m AGL)", f"{rec.H_MIN_UPSET:.1f}",
          [cite("rec", r"^H_MIN_UPSET"), cite("fcs", r"H_UPSET_FLOOR = rec\.H_MIN_UPSET"),
           cite("ops", r"H_MIN_UPSET = rec\.H_MIN_UPSET"), cite("sd", r"minimum safe deployment height")],
          note="sd's report now says the floor is owned by rec; the v1 placeholder expression is gone.")

    # C-31 — recovery bay volume on layer 1's pod
    packed = (rec.REC["m_para"] - rec.HATCH_MASS - rec.RELEASE_MASS - rec.SEQUENCER_MASS) / rec.PACK_DENSITY
    bc = rec.bay_closure(rec.REC["m_para"] - rec.HATCH_MASS - rec.RELEASE_MASS - rec.SEQUENCER_MASS)
    bl = loft.BAY_L1
    check("C-31", "dorsal recovery bay: volume behind the root TE on layer 1's pod vs system packed",
          bl["fits"] and bc["fits_bound"],
          "loft.BAY_L1 capacity at 85% fill (m^3)", f"{bl['cap']:.5f}",
          "rec packed canopy system (m^3)", f"{packed:.5f}",
          [cite("loft", r"^BAY_L1"), cite("rec", r"^def bay_closure"), cite("rec", r"^def bay_volume"),
           cite("pd", r"^X_DOME")],
          note=f"""
          layer 1's pod holds the system aft of the root TE (x {bl['x0']:.3f}..{bl['x1']:.3f} m; rec's upper bound
          {bc['vol_bound']*1000:.1f} L, hand-packed length {bc['L_hand']*1000:.0f} of {bc['L_avail']*1000:.0f} mm). The bay layer 1's STATIONS
          bound (X_REC..X_DOME, rec.bay_volume()) is still {bc['vol_drawn']*1000:.1f} L: the dome sits on the hatch (C-51).""")

    # C-32 — the plants dyn and fcs fly
    Ixx_c = mass.INERTIA_COMPOSED["Ixx"]
    m_plants = sorted({round(P["m"], 6) for P in fcs.PLANTS})
    check("C-32", "roll inertia dyn (and fcs's plants) are built on vs the composed aircraft",
          rel(dyn.I_XX, Ixx_c) < 0.05,
          "dyn.I_XX, full fit on pd's statement (kg m^2)", f"{dyn.I_XX:.3f}",
          "mass.INERTIA_COMPOSED['Ixx'] (kg m^2)", f"{Ixx_c:.3f}",
          [cite("dyn", r"^I_XX"), cite("dyn", r"^MTOW"), cite("mass", r"^INERTIA_COMPOSED")],
          note=f"""
          I_yy {dyn.INERTIA_FULL['Iyy']:.2f} -> {mass.INERTIA_COMPOSED['Iyy']:.2f}, I_zz {dyn.INERTIA_FULL['Izz']:.2f} -> {mass.INERTIA_COMPOSED['Izz']:.2f} (mass on loft's stations).
          fcs's plants weigh {', '.join(f'{m:.2f}' for m in m_plants)} kg: layer 1's statement IS the composed one (C-1).""")

    # C-33 — packs for continuous operation: the field number sys publishes vs ops's
    check("C-33", "packs in the field kit: sys vs ops",
          sysm.PACKS_FIELD == ops.N_PACKS,
          "sys.PACKS_FIELD", sysm.PACKS_FIELD,
          "ops.N_PACKS", ops.N_PACKS,
          [cite("sys", r"^PACKS_FIELD"), cite("sys", r"^PACKS_FOR_CONTINUOUS"), cite("ops", r"^N_PACKS")],
          note=f"""
          sys binds ops's figure; its own single-aircraft count ({sysm.PACKS_FOR_CONTINUOUS}) is published as the floor.""")


# ═════════════════════════ GROUP S — structure, aeroelasticity, systems, control
def group_s():
    hdr("S. STRUCTURE, AEROELASTICITY, SYSTEMS, CONTROL (A-34 .. A-40)")
    pd, sd, sysm, fl, lam = load("pd"), load("sd"), load("sys"), load("flutter"), load("lam")
    fcs, dyn, loft, mass, ops = load("fcs"), load("dyn"), load("loft"), load("mass"), load("ops")

    # C-34 — structural frequencies sys shapes its loops on
    check("C-34", "wing / boom first modes sys shapes its loop on vs flutter's modal model",
          rel(sysm.WING_F1_HZ, fl.NOTCH_WING_HZ) < 0.05 and rel(sysm.BOOM_F1_LOADED_HZ, fl.F_TAIL_HEAVE) < 0.05,
          "sys.WING_F1_HZ / sys.BOOM_F1_LOADED_HZ (Hz)", f"{sysm.WING_F1_HZ:.2f}  /  {sysm.BOOM_F1_LOADED_HZ:.2f}",
          "flutter.NOTCH_WING_HZ / flutter.F_TAIL_HEAVE (Hz)", f"{fl.NOTCH_WING_HZ:.2f}  /  {fl.F_TAIL_HEAVE:.2f}",
          [cite("sys", r"^WING_F1_HZ ="), cite("sys", r"^BOOM_F1_LOADED_HZ"),
           cite("flutter", r"^NOTCH_WING_HZ"), cite("flutter", r"^F_TAIL_HEAVE")],
          note=f"""
          sys binds flutter's modes (placeholders kept as cross-check: {sysm.WING_F1_ANTI_HZ:.2f} / {sysm.BOOM_F1_HZ:.2f} Hz, layer 2's
          bare tube); F_STRUCT_HZ {sysm.F_STRUCT_HZ:.2f} Hz, R-SYS-9 ceiling {sysm.WC_CEILING_RAD_S:.2f} rad/s. sys's ASE
          crossover WC_MAX_OK is a different number and is C-49.""")

    # C-35 — sys types dyn's outputs as literals
    lits = find_lines("sys", r"^DYN_\w+\s*=\s*[0-9.]+")
    check("C-35", "sys's dyn-derived constants are imported, not typed",
          not lits,
          "dyn.I_XX live, layer 1's statement (kg m^2)", f"{dyn.I_XX:.3f}",
          "sys.DYN_I_XX (kg m^2)", f"{sysm.DYN_I_XX:.3f}",
          [f"fischer26e_sys.py:{n}  `{t[:78]}`" for n, t in lits] or [cite("sys", r"^DYN_I_XX")],
          note=f"{len(lits)} dyn figures typed into sys; sys binds them through _bind(..., dyn, ...).")

    # C-36 — the boom tube flutter ran on vs the tube lam built
    Gf, tf = fl.G_TUBE, fl.BOOM["t"]
    Gl, tl = lam.BOOM["Gxy"], lam.BOOM["t"]
    check("C-36", "tail-on-booms flutter: flutter's tube vs lam's tube (G, wall)",
          rel(Gf, Gl) < REL_TOL and rel(tf, tl) < REL_TOL,
          "flutter.G_TUBE (GPa) / wall (mm)", f"{Gf/1e9:.2f} / {tf*1000:.3f}",
          "lam.BOOM['Gxy'] (GPa) / wall (mm)", f"{Gl/1e9:.2f} / {tl*1000:.3f}",
          [cite("flutter", r"G_TUBE = lam\.G_TUBE_LAM"), cite("flutter", r"^G_TUBE_CLOSE"), cite("lam", r"^BOOM, BOOM_PULT =")],
          note=f"""
          tail flutter {fl.V_FLUT_TAIL:.1f} m/s EAS vs required {fl.V_FLUT_REQ:.1f} (+{fl.V_FLUT_TAIL/fl.V_FLUT_REQ-1:.0%}); it closes at
          G >= {fl.G_TUBE_CLOSE/1e9:.2f} GPa ({fl.G_TUBE_CLOSE_STATUS}), {Gl/fl.G_TUBE_CLOSE:.2f}x below lam's CLT figure. Computed, not
          measured: R-FLUT-BOOM-G stands.""")

    # C-37 — control margins (the design law)
    fails = []
    for ci, P in enumerate(fcs.PLANTS):
        for key, lbl, *_r in fcs.BREAKS:
            m = fcs.MARGINS[ci][key]
            if not m["ok"]:
                pm = m["pm"][1] if m["pm"] else float("nan")
                gm = m["gm_up"][1] if m["gm_up"] else float("nan")
                fails.append((ci + 1, P["fit"], key, pm, gm))
    check("C-37", "fcs loop margins vs MIL-F-9490D (6 dB / 45 deg, every loop, every condition)",
          fcs.MARGINS_ALL_MET,
          "fcs.GM_REQ_DB / fcs.PM_REQ_DEG", f"{fcs.GM_REQ_DB:.1f} dB / {fcs.PM_REQ_DEG:.0f} deg",
          "design-law cells failed / nominal-law cells failed", f"{fcs.N_FAIL} / {fcs.N_FAIL_NOM}",
          [cite("fcs", r"^MARGINS ="), cite("fcs", r"^CONDITIONS"), cite("fcs", r"GM_REQ_DB = sysm")],
          note="failed cells (condition, fit, loop, PM deg, GM+ dB):\n"
               + ("\n".join(f"  cond {c} fit {ft} {k:6s} PM {pm:6.1f}  GM+ {gm:5.2f}" for c, ft, k, pm, gm in fails)
                  or "  none")
               + f"""
          the DESIGN LAW (fit schedule, searched notches, airspeed-on-elevator reversion) on plants at
          {sorted({round(P['m'], 2) for P in fcs.PLANTS})} kg = the composed aircraft. Its roll law rests on the GVT band (C-49).""")

    # C-38 — bearing allowable
    check("C-38", "wet bearing allowable: layer 2's design value vs lam's B-basis ETW",
          sd.SIG_BRG_WET <= lam.SIG_BRG_SOAK * (1 + 1e-3),
          "sd.SIG_BRG_WET (MPa)", f"{sd.SIG_BRG_WET/1e6:.1f}",
          "lam.SIG_BRG_SOAK / SIG_BRG_FLIGHT (MPa)", f"{lam.SIG_BRG_SOAK/1e6:.1f} / {lam.SIG_BRG_FLIGHT/1e6:.1f}",
          [cite("sd", r"^SIG_BRG_WET"), cite("lam", r"^SIG_BRG_SOAK"), cite("lam", r"^SIG_BRG_FLIGHT")],
          note="""
          sd now checks every joint on lam's soak value; the root joint then FAILS at sd's fitting thickness (C-44).""")

    # C-39 — tail in the slipstream
    thr = max(abs(dyn.power_pitch_coupling(i)["full power"]["de_deg"]) for i in range(len(dyn.FIT_KW)))
    step = abs(dyn.DE_TRIM_POWER_STEP_RAIL)
    n_b, budget = _num_in_line("dyn", r"R-DYN-4: power-off", r"below ([0-9.]+) deg")
    check("C-39", "pd.ETA_TAIL 'out of the wash' vs loft's tail height and slipstream",
          loft.HT_OFFSET >= loft.R_WAKE_CRUISE,
          "loft.HT_OFFSET, tail above thrust line (m)", f"{loft.HT_OFFSET:.4f}",
          "loft.R_WAKE_CRUISE, cruise slipstream radius (m)", f"{loft.R_WAKE_CRUISE:.4f}",
          [cite("pd", r"^ETA_TAIL"), cite("loft", r"^HT_OFFSET"), cite("loft", r"^R_WAKE_CRUISE"),
           cite("dyn", r"^DE_TRIM_POWER_STEP_RAIL")],
          note=f"""
          pd.ETA_TAIL {pd.ETA_TAIL} is power-independent; dyn now prices the wash at the rail exit: eta_t {dyn.ETA_TAIL_POWER_ON_RAIL:.2f}
          (upper bound), trim step {step:.2f} deg + thrust line {thr:.2f} deg = {thr + step:.2f} deg against R-DYN-4's
          {budget if budget is not None else float('nan'):.1f} deg budget -> {'inside' if budget is not None and thr + step < budget else 'OUTSIDE'}. fcs carries the {step:.2f} deg step in its HIL case.""")

    # C-40 — bus voltage vs the Starlink: the converter is carried
    need = pd.V_BUS_MAX > sysm.STARLINK_V_IN_MAX
    carried = pd.STARLINK_DCDC_MASS > 0 and sysm.STARLINK_DCDC_LOSS_W > 0
    check("C-40", "12S bus maximum vs the Starlink Mini's input: converter carried",
          (not need) or carried,
          "pd.V_BUS_MAX / sys.STARLINK_V_IN_MAX (V)", f"{pd.V_BUS_MAX:.2f} / {sysm.STARLINK_V_IN_MAX:.2f}",
          "pd.STARLINK_DCDC_MASS (kg) / sys loss (W)", f"{pd.STARLINK_DCDC_MASS:.3f} / {sysm.STARLINK_DCDC_LOSS_W:.2f}",
          [cite("pd", r"^V_BUS_MAX"), cite("pd", r"^STARLINK_DCDC_MASS"), cite("sys", r"^STARLINK_DCDC_LOSS_W")],
          note="the converter's mass is in pd's 'Starlink Mini + mount' row and its loss in sys's (= pd's) hotel.")


# ═════════════════════════════════════════ GROUP F — manufacture and cost
def group_f():
    hdr("F. MANUFACTURE AND COST (A-41 .. A-43)")
    pd, mfg, mass = load("pd"), load("mfg"), load("mass")

    # C-41 — unit cost
    check("C-41", "first-unit cost (mfg) vs the F.7E page's claimed band",
          mfg.F7E_CLAIM_HOLDS and mfg.UNIT_T1_LO <= mfg.F7E_UNIT_COST_HI,
          "F.7E claim, EUR (mfg.F7E_UNIT_COST_LO/HI)", f"{mfg.F7E_UNIT_COST_LO:,.0f} - {mfg.F7E_UNIT_COST_HI:,.0f}",
          "mfg T1 unit cost, EUR", f"{mfg.UNIT_T1_LO:,.0f} - {mfg.UNIT_T1_HI:,.0f}",
          [cite("mfg", r"^F7E_UNIT_COST_LO"), cite("mfg", r"^UNIT_T1_LO"), cite("mfg", r"^UNIT_LOT_AVG")],
          note=f"""
          lot average {mfg.UNIT_LOT_AVG[0]:,.0f} - {mfg.UNIT_LOT_AVG[1]:,.0f} EUR; the payload alone {mfg.PAYLOAD_T1[0]:,.0f} - {mfg.PAYLOAD_T1[1]:,.0f} EUR.
          priced on the N6 turret and the R-PD-MOTOR motor, both quote-only (R-MFG-15).""")

    # C-42 — ATP-22 at the BOM mass
    check("C-42", "ATP-22 pack energy: usable energy vs the mission at the BOM's mass",
          mfg.ATP22_PASSES_AT_BOM,
          "pd.E_USABLE_WH (Wh)", f"{pd.E_USABLE_WH:,.1f}",
          "mfg.E_REQ_AT_BOM (Wh)", f"{mfg.E_REQ_AT_BOM:,.1f}",
          [cite("mfg", r"^ATP22_PASSES_AT_BOM"), cite("mfg", r"^E_REQ_AT_BOM"), cite("mfg", r'add\("ATP-22"')],
          note=f"""
          layer 1's mission at {pd.MTOW:.2f} kg needs {pd.MISSION['E_req']:,.0f} Wh; at the BOM's {mfg.BOM_MASS:.2f} kg a pack of
          {pd.E_USABLE_WH:,.0f} Wh gives {mfg.T_ONSTATION_AT_BOM:.2f} h against {pd.T_ONSTATION_REQ:.2f} (mass's full chain at the BOM mass:
          {mass.endurance(mfg.BOM_MASS, 'FULL')[0]:.2f} h). ATP-22 is now set at the BOM (R-MFG-9); the pack as sized {'passes' if mfg.ATP22_PASSES_AT_BOM else 'fails'} it
          by {pd.E_USABLE_WH - mfg.E_REQ_AT_BOM:+,.0f} Wh.""")

    # C-43 — propeller mass carried once (a reported double count that does NOT exist)
    prop, install = load("prop"), load("install")
    prop_parts = [p for n, ps in mass.COMPOSED["parts"] for p in ps if p[0] == "propeller"]
    once = len(prop_parts) == 1 and prop_parts[0][2] == "prop"
    check("C-43", "propeller mass: install's re-export vs prop's build, claimed once in mass",
          abs(install.PROP_MASS_INST - prop.PROP_MASS_BUILT) < 1e-12 and once,
          "install.PROP_MASS_INST (kg)", f"{install.PROP_MASS_INST:.4f}",
          "prop.PROP_MASS_BUILT (kg)", f"{prop.PROP_MASS_BUILT:.4f}",
          [cite("install", r"^PROP_MASS_INST"), cite("prop", r"^PROP_MASS_BUILT")],
          note=f"""
          install imports prop's figure, and mass claims the part once (owner
          '{prop_parts[0][2] if prop_parts else None}'). NOT a contradiction; kept as the regression test that it stays so.""")


# ═══════════════════════ GROUP N — contradictions the re-baseline created or exposed
def group_n():
    hdr("N. NEW IN REVISION 2 (A-44 .. A-53)")
    pd, sd, lam, mfg, mass = load("pd"), load("sd"), load("lam"), load("mfg"), load("mass")
    install, prop, sysm, fcs, fl = load("install"), load("prop"), load("sys"), load("fcs"), load("flutter")
    isr, rec, loft, env, ops, dyn = load("isr"), load("rec"), load("loft"), load("env"), load("ops"), load("dyn")

    # C-44 — the wing-root fitting: layer 2's laminate vs lam's lug
    rf = lam.ROOT_FIT
    check("C-44", "wing-root lug laminate: sd's T_ROOT_LUG vs the lug lam lays (x1.5 bearing)",
          sd.T_ROOT_LUG >= rf["t_req"] - 1e-9 and abs(sd.T_ROOT_LUG - lam.ROOT_FIT_T) < 0.5e-5,
          "sd.T_ROOT_LUG (mm); rev-2 T_FITTING (RF on lam)", f"{sd.T_ROOT_LUG*1000:.2f}; {sd.T_FITTING*1000:.2f} (RF {rf['rf0']:.2f})",
          "lam.ROOT_FIT_T (mm), RF / needed t (mm)", f"{lam.ROOT_FIT_T*1000:.2f}  (RF {rf['rf']:.2f} / {rf['t_req']*1000:.2f})",
          [cite("sd", r"^T_ROOT_LUG"), cite("sd", r"^T_FITTING"), cite("lam", r"^ROOT_FIT_T"), cite("mfg", r"R-MFG-14")],
          note=f"""
          revision 3: sd's root bearing is on lam's {lam.ROOT_FIT_T*1000:.2f} mm lug (cited, {rf['n_pl']} plies) on the {rf['sig_allow']/1e6:.0f} MPa
          {rf['env']} allowable; mfg builds the same lug (R-MFG-14). sd's {sd.T_FITTING*1000:.1f} mm T_FITTING now covers only the other
          bolted fittings (shoe, booms, gimbal mount).""")

    # C-45 — the propulsion bus: two gauges, two masses, one cable
    ib = sysm.BUS_OWNER_KG
    sb = sysm.HARNESS_BUS_KG
    check("C-45", "propulsion bus pack -> ESC: sys's sizing vs install's (the owner)",
          abs(sb - ib) < KG_TOL and sysm.BUS_ROW["awg"] == install.BUS_AWG,
          "sys bus row (AWG, kg)", f"AWG {sysm.BUS_ROW['awg']}, {sb:.3f}",
          "install bus (AWG, kg)", f"AWG {install.BUS_AWG}, {ib:.3f}",
          [cite("sys", r"^BUS_ROW ="), cite("sys", r"^BUS_OWNER_KG"), cite("install", r"^BUS_AWG ="),
           cite("mfg", r"the propulsion bus")],
          note=f"""
          mass composes install's cable (sys.HARNESS_COMPOSED_KG {sysm.HARNESS_COMPOSED_KG:.3f} kg); mfg's BOM carries sys's loom
          ({row_of(mfg.RECON, 'harness', 2):.3f} kg): {sb - ib:+.3f} kg of C-14. install sized at {install.I_MAX_A:.1f} A on a
          {install.L_BUS_ONE_WAY:.2f} m run, sys at {sysm.BUS_ROW['I']:.1f} A on {sysm.BUS_ROW['L']:.2f} m.""")

    # C-46 — propulsion thermal at the hot-field climb: install's models vs prop's
    esc_prop = prop.esc_loss(install.I_MAX_A, install.V_BUS_NOM)
    pt = install.heatsink_point(esc_prop, install._T_DESIGN_K, install._RHO_DESIGN, install._V_DUCT_DESIGN)
    tj_prop = pt["T_j"] - install.T_REF_K
    tj_inst = [c for c in install.ESC_CASES if c["label"].startswith("hot field")][0]["pt"]["T_j"] - install.T_REF_K
    mc = [c for c in install.MOTOR_CASES if c["label"].startswith("hot field")][0]
    tw_i, tw_p = mc["pt"]["T_wind"], mc["T_wind_prop"]
    lim_w = install.T_WIND_LIMIT_C
    motor_agree = (tw_i <= lim_w) == (tw_p <= lim_w)
    check("C-46", "hot-field climb thermal: install's ESC/motor models vs prop's loss models",
          tj_prop <= install.T_J_LIMIT and motor_agree,
          "ESC T_j on install's / prop's loss (C)", f"{tj_inst:.1f} / {tj_prop:.1f}  (limit {install.T_J_LIMIT:.0f})",
          "winding, install / prop model (C)", f"{tw_i:.0f} / {tw_p:.0f}  (limit {lim_w:.0f})",
          [cite("install", r"^P_ESC_CLIMB_W"), cite("prop", r"^def esc_loss"), cite("install", r"^T_WIND_MODEL_SPREAD_K"),
           cite("install", r"^HS_SIZED")],
          note=f"""
          install sizes the ESC sink on layer 1's flat eta_ESC ({install.P_ESC_CLIMB_W:.1f} W at {install.I_MAX_A:.1f} A); prop's ESC model gives
          {esc_prop:.1f} W ({esc_prop/install.P_ESC_CLIMB_W-1:+.0%}); on it the sized sink runs the junction {tj_prop - install.T_J_LIMIT:+.1f} K over its limit.
          motor: install's two-resistance model and prop's rating-anchored node differ by up to {install.T_WIND_MODEL_SPREAD_K:.0f} K; at the
          hot field install derates to {mc['I_derate']:.0f} A of {install.I_MAX_A:.0f} A (R-INSTALL-6), prop holds the rating.""")

    # C-47 — the launch gate between the two mass statements
    lb = mass.launch_ops(mfg.BOM_MASS)
    ok_c = mass.LAUNCH_OPS_AT_C["p_rated"] and mass.LAUNCH_OPS_AT_C["g_ok"] and mass.LAUNCH_OPS_AT_C["grad_ok"]
    ok_b = lb["p_rated"] and lb["g_ok"] and lb["grad_ok"]
    check("C-47", "hot-high launch gate at both whole-aircraft masses (mass vs mfg's BOM)",
          ok_c and ok_b,
          f"peak g at composed {mass.MTOW_COMPOSED:.2f} kg", f"{mass.LAUNCH_OPS_AT_C['run']['n_pk']:.3f}",
          f"peak g at BOM {mfg.BOM_MASS:.2f} kg", f"{lb['run']['n_pk']:.3f}",
          [cite("mass", r"^def launch_ops"), cite("mass", r"^NTE_CATAPULT"), cite("mfg", r"^MTOW_CONVERGED"),
           cite("mfg", r"^CONV_TOL_KG")],
          note=f"""
          limit {ops.CAT_G_MAX:.1f} g (pd.CAT_G_MAX, the gimbal/pack rating, quote-only). mass's growth margin to it is
          {mass.NTE_CATAPULT:+.3f} kg; the two statements differ by {mfg.BOM_MASS - mass.MTOW_COMPOSED:+.3f} kg, and mfg calls {mfg.BOM_MASS - pd.MTOW:+.2f} kg
          'converged' on a +/-{mfg.CONV_TOL_KG:.2f} kg band. At the BOM mass: charge {lb['p0']/ops.PA_PER_BAR:.2f} bar(g), grad {lb['grad']:.3f},
          on station {mass.endurance(mfg.BOM_MASS, 'FULL')[0]:.3f} h (mass's growth margin to the requirement {mass.NTE_ONSTATION:+.2f} kg: the BOM
          is {'inside' if mfg.BOM_MASS - mass.MTOW_COMPOSED <= mass.NTE_ONSTATION else 'past'} it). BOM - composed = {(format((mfg.BOM_MASS - mass.MTOW_COMPOSED)/mass.NTE_ONSTATION, '.0%') + ' of the on-station margin') if mass.NTE_ONSTATION > 0 else 'beyond an on-station margin that is already <= 0'},
          {(mfg.BOM_MASS - mass.MTOW_COMPOSED)/mass.NTE_CATAPULT:.0%} of the launch margin.""")

    # C-48 — on station on the full propulsion chain: prop vs mass
    t_mass = [row for row in mass.MISSION_TABLE if row[0] == "FULL"][0][2][0]   # at pd.MTOW
    check("C-48", "on-station at pd.MTOW, 'full chain': prop's own vs mass's",
          rel(prop.T_ONSTATION_FULL, t_mass) <= prop.CONV_TOL_T_FRAC,
          "mass endurance(pd.MTOW, 'FULL') (h)", f"{t_mass:.3f}",
          "prop.T_ONSTATION_FULL (h) [lo..hi]", f"{prop.T_ONSTATION_FULL:.3f} [{prop.T_ONSTATION_FULL_LO:.2f}..{prop.T_ONSTATION_FULL_HI:.2f}]",
          [cite("prop", r"^T_ONSTATION_FULL ="), cite("mass", r"^MISSION_TABLE"), cite("prop", r"^CONV_TOL_T_FRAC")],
          note=f"""
          delta {prop.T_ONSTATION_FULL - t_mass:+.3f} h ({rel(prop.T_ONSTATION_FULL, t_mass):.1%}) against prop's band {prop.CONV_TOL_T_FRAC:.1%}. Revision 3: mass's
          'FULL' chain and layer 1 both fly prop's cruise motor x ESC ({pd.ETA_M_CRUISE_CITED:.4f} x {pd.ETA_ESC_CRUISE_CITED:.4f}, cited in pd);
          the climb stays on layer 1's U11-class model and flat ETA_ESC {pd.ETA_ESC}, as prop's own figure flies it.""")

    # C-49 — the roll-rate loop: sys's ASE crossover vs fcs's admissible crossover
    wc_fcs = fcs.W_TARGET["p"]
    check("C-49", "roll-rate crossover the structure admits: sys's ASE figure vs fcs's design law",
          rel(sysm.WC_MAX_OK, wc_fcs) < 0.10,
          "sys.WC_MAX_OK (rad/s)", f"{sysm.WC_MAX_OK:.2f}",
          "fcs.W_TARGET['p'] (rad/s)", f"{wc_fcs:.2f}",
          [cite("sys", r"^WC_MAX_OK"), cite("fcs", r"^GAINS, W_TARGET"), cite("fcs", r"NO width leaves"),
           cite("fcs", r"^P_RMS_GIM1_LIMIT")],
          note=f"""
          fcs: on flutter's band {fcs.F_WING_BAND[0]:.2f}-{fcs.F_WING_BAND[1]:.2f} Hz no notch width leaves the roll-rate loop a crossover;
          the design law is on the {fcs.DL_SEARCH['roll_band_src']} {fcs.DL_SEARCH['roll_band'][0]:.2f}-{fcs.DL_SEARCH['roll_band'][1]:.2f} Hz. Roll break {sysm.ROLL_BREAK_RAD_S:.1f} rad/s:
          the loop is a rate damper below it (sys.ROLL_RULE_MET = {sysm.ROLL_RULE_MET}). R-DYN-GIM-1 option 3: closed-loop
          p_rms {fcs.P_RMS_CLOSED*57.29578:.2f} deg/s vs {fcs.P_RMS_GIM1_LIMIT*57.29578:.2f} -> {'MET' if fcs.P_RMS_CLOSED <= fcs.P_RMS_GIM1_LIMIT else 'NOT available'}.""")

    # C-50 — the turret choice: one flag, owned by isr, and the landing sized on it
    r = isr.RETRACT
    one_choice = (isr.TURRET_RETRACTS == rec.TURRET_RETRACTS == loft.TURRET_RETRACTS_LOFT)
    buildable = (not isr.TURRET_RETRACTS) or r["deficit"] <= 0.0
    bag_on_choice = abs(rec.PROUD_LAND - (0.0 if rec.TURRET_RETRACTS else rec.TURRET_PROUD)) < 1e-12
    check("C-50", "turret retract: one adopted choice (isr, rec, loft) and a bag sized on it",
          one_choice and buildable and bag_on_choice,
          "isr / rec / loft TURRET_RETRACTS", f"{isr.TURRET_RETRACTS} / {rec.TURRET_RETRACTS} / {loft.TURRET_RETRACTS_LOFT}",
          "rec bag adopted / if retracted (mm); proud (mm)",
          f"{rec.AIRBAG_H0_ADOPTED*1000:.0f} / {rec.AIRBAG_H0_RETRACT*1000:.0f}; {rec.PROUD_LAND*1000:.0f}",
          [cite("isr", r"^TURRET_RETRACTS = "), cite("isr", r"^RETRACT = "), cite("rec", r"^TURRET_RETRACTS = "),
           cite("rec", r"^AIRBAG_H0_ADOPTED"), cite("rec", r"^PROUD_LAND"), cite("loft", r"^TURRET_RETRACTS_LOFT")],
          note=f"""
          isr's pod-depth check: a retract needs {r['need_h']*1000:.0f} mm against {r['local_h']*1000:.0f} mm local depth (deficit {r['deficit']*1000:+.0f} mm,
          R-ISR-5), so isr adopts no retract and rec and loft import that flag. rec sizes the bag to hold the proud
          ball {rec.PROUD_LAND*1000:.0f} mm clear after it settles; the retract bag ({rec.AIRBAG_H0_RETRACT*1000:.0f} mm) and the {rec.RETRACT_MASS:.2f} kg
          mechanism are published as the rejected option.""")

    # C-51 — layer 1's internal stations vs loft's as-packed layout
    conv = {n.strip(): (a, b, tol, ok) for n, a, b, _d, tol, ok in loft.CONVERGENCE}
    pk = conv["pack centroid (m, X_PACK_C)"]
    rb = conv["recovery-bay centroid (m, X_REC)"]
    dome = loft.LAYOUT["dome_info"]
    av = [b for b in loft.BOXES if str(getattr(b, "name", b)).startswith("avionics")]
    x_av = av[0].xc if av and hasattr(av[0], "xc") else float("nan")
    check("C-51", "layer 1's pod stations vs loft's packed layout (pack, bay, dome, avionics)",
          pk[3] and rb[3] and dome["clear_l1"],
          "pd X_PACK_C / X_REC / X_DOME / X_AVIONICS (m)",
          f"{pd.X_PACK_C:.3f} / {pd.X_REC:.3f} / {pd.X_DOME:.3f} / {pd.X_AVIONICS:.3f}",
          "loft pack / bay / dome / avionics (m)", f"{pk[0]:.3f} / {rb[0]:.3f} / {dome['x']:.3f} / {x_av:.3f}",
          [cite("pd", r"^X_PACK_C = math"), cite("pd", r"^X_REC ="), cite("pd", r"^X_DOME ="),
           cite("loft", r"^def dome_station"), cite("loft", r"^TOL_X_PACK")],
          note=f"""
          loft bands: pack {pk[2]*1000:.0f} mm, bay {rb[2]*1000:.0f} mm; deltas {(pk[0]-pk[1])*1000:+.0f} / {(rb[0]-rb[1])*1000:+.0f} mm. pd's dome is on the
          recovery hatch (clear = {dome['clear_l1']}); loft moves it {dome['moved']*1000:+.0f} mm. R-PD-CG solved the wing on pd's stations;
          mass composes on loft's (governing SM {mass.SM_AFT_GOVERNING:.2%}, C-2), so the gate holds on both.""")

    # C-52 — pack insulation conductance: install vs env
    check("C-52", "pack insulation conductance UA: install's vs env's (same 5 mm foam)",
          rel(install.UA_PACK, env.UA_INS_ADOPTED) < REL_TOL,
          "install.UA_PACK (W/K)", f"{install.UA_PACK:.3f}",
          "env.UA_INS_ADOPTED (W/K)", f"{env.UA_INS_ADOPTED:.3f}",
          [cite("install", r"^UA_PACK ="), cite("env", r"^def ua_insulation"), cite("env", r"^UA_INS_ADOPTED")],
          note=f"""
          install: k A / t on the foam alone; env adds the enclosure's natural-convection film. {install.UA_PACK/env.UA_INS_ADOPTED:.1f}x;
          install's pack time constant and cruise rise are on its figure, env's heater and hot-soak sizing on env's.""")


    # C-53 — the launcher inputs layer 1's W/S rule cites vs the launcher ops designed
    rc = ops.RUN_CORNER
    ptm_ops = rc["n_pk"] / rc["n_mean"]
    stroke_ok = abs(pd.CAT_STROKE - ops.STROKE) < M_TOL
    elev_ok = abs(pd.CAT_RAIL_ELEV_DEG - ops.RAIL_ELEV_DEG) < 1e-9
    ptm_ok = abs(pd.CAT_PEAK_TO_MEAN - ptm_ops) <= 0.5e-4     # the cite's last printed digit
    lcm = mass.LAUNCH_OPS_AT_L1["run"]["n_pk"]
    check("C-53", "launcher inputs of pd's W/S rule (stroke, elevation, peak/mean) vs ops",
          stroke_ok and elev_ok and ptm_ok,
          "pd CAT_STROKE / CAT_RAIL_ELEV_DEG / CAT_PEAK_TO_MEAN",
          f"{pd.CAT_STROKE:.3f} m / {pd.CAT_RAIL_ELEV_DEG:.1f} deg / {pd.CAT_PEAK_TO_MEAN:.4f}",
          "ops STROKE / RAIL_ELEV_DEG / RUN_CORNER n_pk/n_mean",
          f"{ops.STROKE:.3f} m / {ops.RAIL_ELEV_DEG:.1f} deg / {ptm_ops:.4f}",
          [cite("pd", r"^CAT_STROKE"), cite("pd", r"^CAT_PEAK_TO_MEAN"), cite("pd", r"^CAT_A_MEAN_MAX_G"),
           cite("ops", r"^STROKE ="), cite("ops", r"^RAIL_ELEV_DEG")],
          note=f"""
          W/S rule {pd.WS_RULE:.2f} kg/m^2, design {pd.WS_DESIGN:.2f}, frozen {pd.MTOW/pd.S_REF:.2f}; ops's peak at pd.MTOW
          {lcm:.3f} g vs {pd.CAT_G_MAX:.1f} g. The peak/mean is a ratio of load factors n = a/g + sin(elevation).""")


def group_r():
    hdr("R. NEW IN REVISION 4 (A-54 .. A-58): the handover of 2026-10-06")
    pd, sd, sysm, rec = load("pd"), load("sd"), load("sys"), load("rec")
    rl, ar = load("relay"), load("ardu")

    # C-54 — the identification set's mass: layer 1's row vs sys's build-up
    check("C-54", "identification set mass: pd.ID_SET_MASS vs sys's build-up (ID_SET_KG)",
          abs(pd.ID_SET_MASS - sysm.ID_SET_KG) <= 0.5e-4,
          "pd.ID_SET_MASS (kg)", f"{pd.ID_SET_MASS:.4f}",
          "sys.ID_SET_KG (kg)", f"{sysm.ID_SET_KG:.4f}",
          [cite("pd", r"^ID_SET_MASS"), cite("sys", r"^ID_SET_KG")],
          note="layer 1 cites sys to its printed digit; 0.5e-4 kg is that digit.")

    # C-55 — the relay radio and ID power: layer 1's hotel rows and radio mass vs sys's load items and the BOM (rev 6)
    mfg = load("mfg")
    row = {n: w for n, w, *_ in pd.HOTEL_ITEMS}
    relay_pd = next(w for n, w in row.items() if n.startswith("MANET radio"))
    id_pd = next(w for n, w in row.items() if n.startswith("identification beacon"))
    relay_sys = sysm.LOAD_BY_KEY[sysm.RADIO_KEY][2]["on"]
    id_sys = sysm.ID_BEACON_W + sysm.ID_RX_W
    radio_kg_sys = sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["mass_kg"]
    radio_kg_bom = sum(r["kg"] for r in mfg.BOM if r["dwg"] == "26E-705") if hasattr(mfg, "BOM") else float("nan")
    one_tier = (pd.RADIO_TIER == sysm.RADIO_BASELINE and f"manet_{pd.RADIO_TIER}" in sysm.PHASES[3][2])
    check("C-55", "the MANET radio: pd's hotel row and mass vs sys's load item, mass and phases, and mfg's BOM line",
          abs(relay_pd - relay_sys) <= 0.005 and abs(id_pd - id_sys) <= 0.005 and one_tier
          and abs(pd.RADIO_KG - radio_kg_sys) <= 5e-4 and abs(radio_kg_bom - radio_kg_sys) <= 5e-4
          and abs(pd.HOTEL_W - sysm.HOTEL_STATION_W) <= 0.01,
          "pd: tier / hotel row W / ID W / radio kg", f"{pd.RADIO_TIER} / {relay_pd:.2f} / {id_pd:.2f} / {pd.RADIO_KG:.3f}",
          "sys: tier / load 'on' W / ID W / radio kg; mfg BOM kg", f"{sysm.RADIO_BASELINE} / {relay_sys:.2f} / {id_sys:.2f} / {radio_kg_sys:.3f}; {radio_kg_bom:.3f}",
          [cite("pd", r"^RADIO_TIER ="), cite("pd", r"MANET radio, tier"), cite("sys", r"^RADIO_BASELINE ="),
           cite("sys", r"^RADIO_KEY"), cite("sys", r"^ID_RX_W")],
          note=f"""
          one constant (pd.RADIO_TIER) drives pd's hotel row and avionics mass, sys's phases and mfg BOM line 26E-705.
          station hotel: pd.HOTEL_W {pd.HOTEL_W:.3f} W vs sys.HOTEL_STATION_W {sysm.HOTEL_STATION_W:.3f} W (pd carries sys's
          converter losses as a cited plug, pd.HOTEL_DCDC_EX_RADIO_W, plus the radio's at the 12 V rail; 0.01 W tolerance).""")

    # C-56 — Starlink Mini field of view and R-SYS-7: sys holds the cited cone and the availability rule (rev 6)
    sky_at_limit = sysm.sky_fraction(sysm.BANK_LIMIT_SL_DEG)
    check("C-56", "Starlink Mini field of view: sys's half-cone and R-SYS-7 availability rule vs the cited spec (relay)",
          abs(sysm.SL_FOV_HALF_DEG - rl.SL_FOV_HALF_DEG) < 1e-9 and rl.sky_fraction is sysm.sky_fraction
          and abs(sky_at_limit - sysm.SKY_AVAIL_MIN) < 5e-3,
          "sys.SL_FOV_HALF_DEG (deg, CITED spec sheet) / sky fraction at R-SYS-7's bank limit", f"{sysm.SL_FOV_HALF_DEG:.1f} / {sky_at_limit:.3f}",
          "relay.SL_FOV_HALF_DEG (deg) / sys.SKY_AVAIL_MIN (ASSUMED floor)", f"{rl.SL_FOV_HALF_DEG:.1f} / {sysm.SKY_AVAIL_MIN:.3f}",
          [cite("sys", r"^SL_FOV_HALF_DEG"), cite("sys", r"^BANK_LIMIT_SL_DEG"), cite("relay", r"^SL_FOV_HALF_DEG")],
          note=f"""
          Rev 6 closes A-56. Level, the array reaches down to {90 - sysm.SL_FOV_HALF_DEG:.0f} deg elevation on the cited cone (rev 4 assumed 50), so a
          {sysm.EL_MIN_DEG:.0f} deg satellite is outside it at any bank on the high-wing side; the sky-fraction quadrature now lives in sys
          (relay imports it), and R-SYS-7's bank limit ({sysm.BANK_LIMIT_SL_DEG:.1f} deg) is where that fraction falls to the ASSUMED
          availability floor ({sysm.SKY_AVAIL_MIN:.0%}), not an angle from a cone. The floor is not a measurement: R-SYS-8 / R-RELAY-3.""")

    # C-57 — the burst: per-cell current at the worst instant vs the cell's continuous rating
    pk = rl.PEAK
    check("C-57", "relay burst at the WOT climb, end of discharge: per-cell current vs rating",
          pk["I_cell"] <= pk["I_cell_rated"],
          "relay PEAK I_cell (A)", f"{pk['I_cell']:.2f}",
          "pd.BASELINE_CELL I_cont (A)", f"{pk['I_cell_rated']:.2f}",
          [cite("relay", r"^PEAK = "), cite("pd", r"I_cont")],
          note=f"""the 12 V converter rating this load needs is R-RELAY-6 ({pk['rail12_out']:.1f} W delivered at the burst).""")

    # C-58 — ArduPlane: speed limits inside the envelope; the planned release is not inhibited
    pv = {n: v for n, v, *_ in ar.PARAMS}
    spd_ok = pv["AIRSPEED_MIN"] >= ar.V_MIN_EAS - 1e-9 and pv["AIRSPEED_MAX"] <= sd.V_CMAX + 1e-9
    h_ok = rec.H_MIN_CRUISE - 1e-9 <= pv["RTL_ALTITUDE"] and pv["CHUTE_ALT_MIN"] <= pv["RTL_ALTITUDE"]
    check("C-58", "ArduPlane params: speeds inside the envelope, release height vs rec and CHUTE_ALT_MIN",
          spd_ok and h_ok,
          "AIRSPEED_MIN / AIRSPEED_MAX / RTL_ALTITUDE / CHUTE_ALT_MIN",
          f"{pv['AIRSPEED_MIN']} / {pv['AIRSPEED_MAX']} / {pv['RTL_ALTITUDE']:.0f} / {pv['CHUTE_ALT_MIN']}",
          "1.2 Vs EAS / sd.V_CMAX / rec.H_MIN_CRUISE", f"{ar.V_MIN_EAS:.2f} / {sd.V_CMAX:.2f} / {rec.H_MIN_CRUISE:.0f}",
          [cite("ardu", r"^V_MIN_EAS"), cite("ardu", r"^V_MAX_EAS"), cite("ardu", r"^RTL_ALTITUDE"),
           cite("rec", r"^H_MIN_CRUISE"), cite("sd", r"^V_CMAX =")],
          note=f"""
          ArduPilot stores AIRSPEED_MIN/MAX as integers: ardu rounds the minimum up and the maximum down. The
          planned release is from controlled flight over home, so it is held to rec's cruise floor
          ({rec.H_MIN_CRUISE:.0f} m), not the upset floor ({rec.H_MIN_UPSET:.0f} m, from a V_D dive).""")


def main():
    print(__doc__)
    preload()
    group_m()
    group_p()
    group_l()
    group_s()
    group_f()
    group_n()
    group_r()
    hdr("SUMMARY")
    live = [r for r in RESULTS if not r[2]]
    print(f"  checks run                {len(RESULTS)}")
    print(f"  contradictions LIVE       {len(live)}")
    print(f"  agreements / clean        {len(RESULTS)-len(live)}")
    print()
    for cid, title, ok in RESULTS:
        print(f"    {'PASS' if ok else 'FAIL'}  {cid:<6} {title}")
    print()
    print("  A FAIL here is a finding, not a crash. Check C-n re-tests adjudication A-n in")
    print("  Fischer26E - Cross Audit.md, which says which side is right and what it changes.")


if __name__ == "__main__":
    main()
