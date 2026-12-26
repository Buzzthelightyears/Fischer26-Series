#!/usr/bin/env python3
"""
Fischer 26-M — CROSS-MODULE AUDIT CROSS-CHECK
=============================================

WHAT THIS IS
------------
A mechanical re-test of every numeric contradiction reported in
`26M-CROSS-AUDIT.md`. Each check imports the actual modules, re-derives both
sides of the disagreement from source, and prints PASS/FAIL with both values and
the source line that carries them. It exists so the audit's findings are
reproducible rather than asserted: if a later pass fixes a defect, the
corresponding check flips, and if a fix breaks a different module the check that
covers it fails.

Convention, and it is the opposite of the usual one:
  PASS  = the two sides AGREE, i.e. there is no contradiction (or the defect has
          since been fixed upstream)
  FAIL  = the contradiction is PRESENT in the code as it stands today
So a freshly-audited package prints many FAILs. That is the point. The count at
the bottom is the number of live contradictions.

WHAT THIS IS NOT
----------------
Not a fix, and not a design module. It modifies nothing. It has no opinion about
which side of a disagreement is right — that adjudication is in the audit
document; this file only proves the two sides differ, and by how much.

METHOD
------
Every value is obtained by importing `fischer26m_*` and calling the module's own
functions, or by reading the source text of the line under test. No number below
is retyped from a module's printed report. Stdlib only; deterministic.
"""
import ast
import io
import contextlib
import glob
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# Layer-1/2 modules, in dependency order; everything else is layer 3 and is
# DISCOVERED, not listed. A hardcoded tuple here is how fischer26m_fcs.py,
# fischer26m_ops.py and fischer26m_sig.py sat outside the determinism gate and
# the page-generator gate for an entire release: they were in the directory, in
# build_all.py's glob, and in nobody's audit. An audit that names its own
# subjects can only ever check the ones somebody remembered.
LAYER12 = ("pd", "sd")


def module_tags():
    """Every fischer26m_<tag>.py in the package, layers 1-2 first.

    Discovered by glob for the same reason build_all.py discovers them: a new
    module must be covered the moment it lands, without an edit here."""
    found = sorted(
        os.path.basename(p)[len("fischer26m_"):-len(".py")]
        for p in glob.glob(os.path.join(HERE, "fischer26m_*.py")))
    return [t for t in LAYER12 if t in found] + [t for t in found
                                                 if t not in LAYER12]


def layer3_tags():
    """The layer-3 modules — everything that is not layer 1 or 2."""
    return [t for t in module_tags() if t not in LAYER12]

# ───────────────────────────────────────────────────── quiet module import
_MODULES = {}


def load(tag):
    """Import fischer26m_<tag> with its report output suppressed."""
    if tag in _MODULES:
        return _MODULES[tag]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod = __import__("fischer26m_" + tag)
    _MODULES[tag] = mod
    return mod


def src(tag):
    with open(os.path.join(HERE, "fischer26m_%s.py" % tag)) as f:
        return f.read().splitlines()


def line_of(tag, n):
    """1-indexed source line, stripped."""
    return src(tag)[n - 1].strip()


def find_lines(tag, pattern):
    """[(lineno, text)] for every source line matching a regex."""
    rx = re.compile(pattern)
    return [(i + 1, t.strip()) for i, t in enumerate(src(tag)) if rx.search(t)]


def _rhs(tag, pattern, ns=None):
    """(lineno, text, value) for the first assignment whose line matches `pattern`.

    The right-hand side is read out of the module's own source and EVALUATED in
    `ns`, so a check measures the expression the module runs today. Several
    checks in this file used to retype the literal a module carried at audit
    time; when the module was fixed the literal stayed, and the check could then
    only pass if the discredited number came back. That is the same staleness
    the audit exists to find, and this is how it is kept out.
    """
    for n, t in find_lines(tag, pattern):
        rhs = t.split("=", 1)[1].split("#")[0].strip()
        try:
            return n, t, eval(rhs, dict(ns or {}))       # noqa: S307 - our source
        except Exception:
            return n, t, None
    return None, None, None


# ─────────────────────────────────────────────────────────── check harness
RESULTS = []


def check(cid, title, agree, a_label, a_val, b_label, b_val, where, note=""):
    """Record one check. `agree` True => no contradiction."""
    RESULTS.append((cid, title, bool(agree)))
    print()
    print(f"  {cid}  {title}")
    print(f"      {'PASS — values agree' if agree else 'FAIL — CONTRADICTION LIVE'}")
    print(f"      {a_label:<44} {a_val}")
    print(f"      {b_label:<44} {b_val}")
    try:
        fa, fb = float(a_val), float(b_val)
        if fa and fb:
            print(f"      {'ratio b/a':<44} {fb/fa:.4f}"
                  f"   delta {fb-fa:+.6g}")
    except (TypeError, ValueError):
        pass
    print(f"      source: {where}")
    if note:
        for ln in note.strip().splitlines():
            print(f"      {ln.strip()}")


def hdr(t):
    print()
    print("=" * 88)
    print(t)
    print("=" * 88)


def _q(fn, *a, **k):
    """Call a module function with its report output suppressed."""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        return fn(*a, **k)


# ───────────────────────── layer 1's weight statement, DECOMPOSED
# Layer 1 has adopted the layer-3 closure package: `pd.MASS_ITEMS` still has
# fourteen rows, because that schema is what every downstream module reads, but
# five of those rows are now ROLLUPS that contain layer-3 items folded in beside
# layer 1's own remaining content. A cross-check that treats a row as though it
# were still layer 1's original allowance, and carries the layer-3 item again
# beside it, double-counts — which is precisely what checks B3 and B3b did for
# an entire release, and precisely the class of defect they were written to find.
#
# The rule that closes the class, and it is the rule `fischer26m_mass.py`
# section 1a states: DO NOT ASSUME WHAT LAYER 1 CONTAINS. Decompose it, using
# layer 1's OWN published symbols, and carry each part exactly once.
#
# Everything in the table below is a reference to a `pd` symbol resolved at call
# time. There is no mass and no arm typed here. Where a row is a rollup, the
# parts layer 3 owns are subtracted by mass AND by moment and the remainder is
# layer 1's own content, DERIVED rather than retyped — with the `pd` constant it
# must equal named beside it so the derivation can be proved rather than trusted.
_L1_SIMPLE = ("engine installation", "propeller + spinner", "fuel system (dry)",
              "fuel (mission)", "avionics + autopilot", "comms + RF mast cluster",
              "recovery (chute+airbag)", "release gear", "catapult shoe")


def _out_path(gen_path):
    """The out/ path a page generator resolves, without importing or running it.

    The generators define OUT through a small chain of module-level assignments
    (HERE, then OUTDIR or OUT_DIR, then OUT), and one of them spans two lines.
    The chain is parsed and evaluated in order rather than pattern-matched: this
    check used to look for the SUBSTRING ".." anywhere in the file, which matched
    the COMMENT each fixed generator carries describing the defect it no longer
    has, and reported the fix as the defect.
    """
    try:
        tree = ast.parse(open(gen_path, encoding="utf-8").read())
    except Exception:
        return None
    ns = {"os": os, "__file__": gen_path,
          "HERE": os.path.dirname(os.path.abspath(gen_path))}
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        tgt = node.targets[0]
        if not isinstance(tgt, ast.Name):
            continue
        try:
            ns[tgt.id] = eval(compile(ast.Expression(node.value), "<gen>", "eval"),
                              ns)                                   # noqa: S307
        except Exception:
            continue
    v = ns.get("OUT")
    return v if isinstance(v, str) else None


def _l1_parts(pd):
    """(parts, problems) — layer 1's rows decomposed into parts carried once.

    `parts` maps a part key to dict(m, x, row, adopted).  `problems` is empty
    when the decomposition is provably right about layer 1: every rollup's parts
    reproduce its row's mass and its moment, every derived residual equals the
    `pd` constant that names it, and every row of MASS_ITEMS is claimed by
    exactly one entry.  A row layer 1 ADDS, or a symbol it stops publishing,
    lands in `problems` rather than quietly changing the total.
    """
    def row(prefix):
        for n, m, a, note in pd.MASS_ITEMS:
            if n.startswith(prefix):
                return n, m, a, note
        raise KeyError(prefix)

    bha = pd.BALANCE_HORN_ARM
    x_srv = pd.X_SERVO_WING
    _n, _m, x_eng, _t = row("engine + ignition")
    rollups = {
        "wing structure": (
            [("aileron servos", pd.M_SERVO_AIL, x_srv),
             ("aileron balance", pd.M_BAL_AIL, pd.X_HINGE_AIL - bha)],
            "wing box", "pd.WING_BOX_MASS", pd.WING_BOX_MASS),
        "fuselage structure": (
            [("elevator servo", pd.M_SERVO_ELEV, x_srv),
             ("rudder servo", pd.M_SERVO_RUDD, x_srv)],
            "fuselage shell", "pd.FUSE_STRUCT_MASS", pd.FUSE_STRUCT_MASS),
        "tail surfaces": (
            [("elevator balance", pd.M_BAL_ELEV, pd.X_HINGE_ELEV - bha),
             ("rudder balance", pd.M_BAL_RUDD, pd.X_HINGE_RUDD - bha)],
            "empennage + boom", "pd.TAIL_STRUCT_MASS", pd.TAIL_STRUCT_MASS),
        "engine + ignition": (
            [("alternator upgrade", pd.M_ALTERNATOR_UP, x_eng)],
            "engine dry", "pd.ENG_MASS", pd.ENG_MASS),
        "power system": (
            [("harness", pd.M_HARNESS, pd.X_HARNESS)],
            "battery + PMU", "pd.M_BATT_PMU", pd.M_BATT_PMU),
    }
    out, claimed, problems = {}, [], []
    for prefix, (items, res_key, res_name, res_val) in rollups.items():
        name, m_row, a_row, note = row(prefix)
        claimed.append(name)
        m_k = sum(i[1] for i in items)
        mom_k = sum(i[1] * i[2] for i in items)
        m_res = m_row - m_k
        if m_res <= 0:
            problems.append("row %r has no residual left (%.4f kg of parts in a "
                            "%.4f kg row)" % (name, m_k, m_row))
            continue
        x_res = (m_row * a_row - mom_k) / m_res
        if abs(m_res - res_val) > 1e-9:
            problems.append("residual of row %r derives %.6f kg, %s is %.6f kg"
                            % (name, m_res, res_name, res_val))
        # the decomposition must reproduce the row it came from, in mass AND in
        # moment — the arm is a moment-weighted centroid, so mass alone is not a
        # proof that the parts are at the right stations.
        if (abs(m_res + m_k - m_row) > 1e-9
                or abs(m_res * x_res + mom_k - m_row * a_row) > 1e-9):
            problems.append("parts of row %r do not sum back to it" % name)
        out[res_key] = dict(m=m_res, x=x_res, row=name, adopted=False)
        for k, m_i, x_i in items:
            out[k] = dict(m=m_i, x=x_i, row=name, adopted=True)
    for prefix in _L1_SIMPLE:
        name, m_row, a_row, _note = row(prefix)
        claimed.append(name)
        out[name] = dict(m=m_row, x=a_row, row=name, adopted=False)
    unclaimed = [n for n, _m, _a, _t in pd.MASS_ITEMS if n not in claimed]
    if unclaimed:
        problems.append("MASS_ITEMS rows claimed by no part list: "
                        + ", ".join(unclaimed))
    if len(claimed) != len(set(claimed)):
        problems.append("a MASS_ITEMS row is claimed twice")
    return out, problems


# B3's live results, published for check B3c in group D.
B3_LIVE = {}

# ══════════════════════════════════════ GROUP A — layer 1/2 internal defects
def group_a():
    hdr("A. DEFECTS INSIDE LAYERS 1 AND 2 (verified against the source line)")
    pd = load("pd")
    sd = load("sd")

    # A1 — MIN_PLY bound twice. The line numbers this check used to name (161 and
    # 336) are long gone; they are DISCOVERED now, so the check reports where the
    # bindings actually are and fails if a second one reappears anywhere.
    binds = find_lines("sd", r"^MIN_PLY\s*=")
    check("A1", "sd.MIN_PLY is bound once, and to the wet-laid ply",
          agree=(sd.MIN_PLY == sd.MIN_PLY_WET and len(binds) == 1),
          a_label="sd.MIN_PLY_WET, the wet-laid ply (m)",
          a_val=f"{sd.MIN_PLY_WET:.5f}",
          b_label="sd.MIN_PLY, whichever binding wins (m)",
          b_val=f"{sd.MIN_PLY:.5f}",
          where="fischer26m_sd.py:"
                + (", ".join("%d  `%s`" % b for b in binds) if binds
                   else "no module-scope binding found"),
          note=f"""
          MIN_PLY was bound TWICE at module scope, the second time to the prepreg
          ply, 175 lines after the first bound it to MIN_PLY_WET — and the later
          binding won, so every consumer (t_web_min, the ceil() ply rounding, the
          printed ply count) ran on a prepreg ply in a file whose material block
          rules prepreg out. Reported independently by install, dyn, flutter, sys.
          module-scope bindings of MIN_PLY found now   {len(binds)}
          The finding is CLOSED; this is its regression test, and it fails on the
          VALUE and on the COUNT, so re-adding a second binding is caught even if
          the two bindings happen to agree.""")

    # A2 — weights() underscore rebinding
    got = pd.weights()
    want = sum(m for n, m, _a, _n in pd.MASS_ITEMS if not n.startswith("fuel ("))
    check("A2", "pd.weights() tests the NOTE field, not the item name",
          agree=abs(got - want) < 1e-9,
          a_label="pd.weights() returns (kg)", a_val=f"{got:.2f}",
          b_label="empty mass excluding fuel (kg)", b_val=f"{want:.2f}",
          where="fischer26m_pd.py weights(), "
                + (lambda h: "line %d  `%s`" % h[0] if h else "the loop is gone")(
                    find_lines("pd", r"for .*in MASS_ITEMS")),
          note="""
          `for _, m, _, _ in MASS_ITEMS` rebinds `_` three times, so `_startswith_fuel(_)`
          receives the note string. No note starts with 'fuel (', so nothing is excluded
          and the 4.60 kg fuel line is counted as empty mass. LATENT: no call site exists
          in layers 1-2 (grep confirms only layer-3 modules call it, and only to report it).
          """)

    # A3 — the recess depth sd.separation() runs on.
    #
    # THIS CHECK WAS ITSELF STALE, and it is the clearest example of the class.
    # It compared a HARDCODED 0.18 against pd.RECESS_DEPTH. Layer 2 has since been
    # fixed and reads pd.RECESS_DEPTH, so the check could only ever have passed by
    # layer 1 RE-ADOPTING the discredited 0.18 m — a check that scores the defect
    # coming back as success. What is read now is the expression sd.separation()
    # actually evaluates, so the check moves with the file it is checking.
    n_dep, t_dep, depth_live = _rhs("sd", r"^\s*depth\s*=", {"pd": pd})
    stale = find_lines("sd", r"depth\s*=\s*0\.18")
    check("A3", "sd.separation() takes the recess depth from layer 1",
          agree=(depth_live is not None and not stale
                 and abs(depth_live - pd.RECESS_DEPTH) < 1e-12),
          a_label="pd.RECESS_DEPTH = STORE_BURY*STORE_H (m)",
          a_val=f"{pd.RECESS_DEPTH:.4f}",
          b_label="depth sd.separation() evaluates (m)",
          b_val=("n/a" if depth_live is None else f"{depth_live:.4f}"),
          where=f"fischer26m_sd.py:{n_dep}  `{t_dep}`" if n_dep
                else "fischer26m_sd.py — no `depth =` in separation()",
          note=f"""
          0.18 m is the number layer 1's own store-definition comment names as the
          asserted value the store definition REPLACED. On it the emergence ramp
          `min(1, z/depth)` is stretched by {0.18/pd.RECESS_DEPTH:.2f}x, so local q, drag and the
          nose-down moment all arrive late. Reported independently by cav and sys.
          hardcoded 0.18 sites left in sd   {len(stale)}
          The finding is CLOSED and this is its regression test.""")

    # A4 — FUEL_MASS retyped
    fm = find_lines("pd", r"4\.60")
    fm = [h for h in fm if "FUEL_MASS = 4.60" not in h[1]]
    check("A4", "pd.FUEL_MASS is defined once and never retyped",
          agree=(len(fm) == 0),
          a_label="FUEL_MASS definition sites", a_val="1",
          b_label="literal 4.60 retyped at N further sites", b_val=str(len(fm)),
          where="fischer26m_pd.py:" + (", ".join(str(h[0]) for h in fm) or
                                       "FUEL_MASS = %.2f, one site" % pd.FUEL_MASS),
          note=("\n".join("          pd:%d  %s" % h for h in fm) if fm else """
          The finding was that a file which says a quantity is 'defined once' then
          retyped 4.60 at several further sites, so moving the constant moved some
          consumers and not others. CLOSED; this is its regression test."""))

    # A5 — prop efficiency retyped, no constant to import
    eta = [h for h in find_lines("pd", r"0\.72\b")
           if "X_LE_ROOT" not in h[1] and not h[1].startswith('("prop efficiency')]
    has_const = any(re.match(r"^ETA_PROP\s*=", t) for t in src("pd"))
    check("A5", "propeller efficiency is an importable constant, not a literal",
          agree=has_const and len(eta) <= 1,
          a_label="pd.ETA_PROP defined?", a_val=str(has_const),
          b_label="literal 0.72 sites in pd", b_val=str(len(eta)),
          where="fischer26m_pd.py:" + ", ".join(str(h[0]) for h in eta),
          note=(f"""
          Layer 1's own ASSUMPTIONS list named 'prop efficiency 0.72 in cruise' as the
          single largest open assumption in the package, and there was no symbol for
          it, so every downstream module that needed it copied the literal. Reported
          by prop and loft. Layer 1 publishes it now, and has adopted prop's value:
            pd.ETA_PROP     {getattr(pd, 'ETA_PROP', float('nan')):.3f}   prop.selected(), BEMT at the cruise point
            pd.ETA_PROP_L1  {getattr(pd, 'ETA_PROP_L1', float('nan')):.3f}   layer 1's superseded figure, kept to price it
          The finding is CLOSED; this is its regression test.""" if has_const else """
          Layer 1's own ASSUMPTIONS list names 'prop efficiency 0.72 in cruise' as the
          single largest open assumption in the package, and there is no symbol for it.
          Every downstream module that needs it must copy it. Reported by prop and
          loft.""") + "\n" + "\n".join("          pd:%d  %s" % h for h in eta))

    # A6 — two cap-taper floors for the same spar
    f_tip = find_lines("sd", r"0\.25 \* A_cap_root")
    f_def = find_lines("sd", r"0\.15 \* root\[.A_cap.\]")
    d1 = sd.tip_deflection(sd.spar_size(*[sd.spanwise_loads(
        sd.N_LIMIT_POS * sd.SF_ULT)[i][0] for i in (3, 2)])["A_cap"])
    d2 = sd.deflection()[0]
    check("A6", "sd sizes the spar and reports it against ONE cap-taper law",
          agree=abs(d1 - d2) < 1e-6,
          a_label="sd.tip_deflection() (m)", a_val=f"{d1:.5f}",
          b_label="sd.deflection() (m)", b_val=f"{d2:.5f}",
          where="fischer26m_sd.py CAP_TAPER_FLOOR, "
                + ", ".join("line %d" % n for n, _t in
                            find_lines("sd", r"CAP_TAPER_FLOOR")),
          note=f"""
          There were TWO cap-taper floors for one spar: tip_deflection() floored the
          tip cap at 0.25 of root and deflection() at 0.15, and spar_size() bisected
          against the first, so the adopted cap met the {sd.DEFL_LIMIT:.0%} limit only under
          that law. Found by flutter. Layer 2 now carries ONE symbol,
          CAP_TAPER_FLOOR = {sd.CAP_TAPER_FLOOR:.2f}, referenced by both, and the two
          predictions agree to {abs(d1-d2)*1000:.2e} mm. The finding is CLOSED; this is
          its regression test, and it fails again the moment a second floor appears.
          floors hardcoded as literals left in sd   {len(f_tip) + len(f_def)}
          """)

    # ── A7 — the fin term in Cl_beta.
    #
    # THIS CHECK WAS STALE. Both of its values came from `dyn`: `Cl_beta_sd` is
    # dyn's own RECONSTRUCTION of layer 2's superseded two-term formula, kept in
    # dyn so the fin term can be priced. Layer 2 has since added the term — sd's
    # stability_report() computes cl_beta_dih + cl_beta_high + cl_beta_v and its
    # selfcheck asserts the sum — so the check was comparing dyn against dyn and
    # reporting the result as a defect in sd. Layer 2's own live figure is read
    # below, which is what the check claims to be reading.
    dyn = load("dyn")
    _st = _q(sd.stability_report)
    _fc = [c for c in dyn.CONDITIONS if c.tag == "cruise"][0]
    _dv = _q(dyn.derivatives, _fc)
    cl_b_sd = _st["cl_beta"]
    cl_b_dyn = _dv["Cl_beta"]
    cl_b_fin = _st["cl_beta_v"]
    cl_b_old = _st["cl_beta_dih"] + _st["cl_beta_high"]
    check("A7", "sd.Cl_beta carries the fin term, and agrees with dyn",
          agree=(cl_b_dyn is not None and abs(cl_b_sd / cl_b_dyn - 1) < 0.02),
          a_label="sd.stability_report() Cl_beta, live (/rad)",
          a_val=f"{cl_b_sd:.4f}",
          b_label="dyn, its own fin term included (/rad)",
          b_val=f"{cl_b_dyn:.4f}" if cl_b_dyn is not None else "n/a",
          where="fischer26m_sd.py stability_report() cl_beta_dih + cl_beta_high "
                "+ cl_beta_v",
          note=f"""
          A fin above the CG makes a rolling moment in sideslip, and layer 2 had a
          dihedral term and a high-wing term and no fin term at all.
          layer 2's two-term formula, superseded   {cl_b_old:+.4f} /rad
          the fin term it now carries              {cl_b_fin:+.4f} /rad
          layer 2 total, live                      {cl_b_sd:+.4f} /rad
          dyn, independently                       {cl_b_dyn:+.4f} /rad  ({cl_b_dyn/cl_b_sd-1:+.2%})
          The finding is CLOSED and this is its regression test. What the term DOES
          to layer 2's own dutch-roll gate is check C7, and that is a different
          question with a different answer.""")

    # A8 — the torsional stiffness layer 2 publishes.
    #
    # THIS CHECK WAS STALE. It RETYPED sd's superseded expression
    # `0.62 * E_UD * spar["I"] * 0.35` and compared that to flutter, so it stayed
    # FAIL for ever no matter what layer 2 did: the number it tested was one the
    # file had stopped using. Layer 2 now cites flutter's closed-cell solution and
    # keeps the old expression only to price it. Both sides are read live below —
    # sd's from the line sd runs, flutter's from its own solver — so the check
    # measures the adoption, and fails if layer 2 drifts off it.
    spar = sd.spar_size(*[sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[i][0]
                          for i in (3, 2)])
    fl = load("flutter")
    n_gj, t_gj, gj_sd = _rhs("sd", r"^\s*GJ\s*=\s*[0-9]", {})
    gj_old_sd = 0.62 * sd.E_UD * spar["I"] * 0.35   # the estimate sd superseded
    gj_fl = fl.SPAR["GJ"] if isinstance(getattr(fl, "SPAR", None), dict) \
        and "GJ" in getattr(fl, "SPAR", {}) else None
    if gj_fl is None:
        try:
            gj_fl = _q(fl.box_props, 0.0)["GJ"]
        except Exception:
            gj_fl = None
    check("A8", "torsional stiffness: what layer 2 publishes vs flutter's closed cell",
          agree=(gj_fl is not None and gj_sd is not None
                 and abs(gj_sd / gj_fl - 1) < 0.10),
          a_label="sd.aeroelastic_report() GJ, as it stands (N.m^2)",
          a_val=f"{gj_sd:,.0f}" if gj_sd else "n/a",
          b_label="flutter, Bredt-Batho closed cell (N.m^2)",
          b_val=f"{gj_fl:,.0f}" if gj_fl else "n/a",
          where=f"fischer26m_sd.py:{n_gj}  `{t_gj}`  vs fischer26m_flutter.py box_props(0.0)",
          note=f"""
          The finding was that layer 2 built GJ as a BENDING inertia times two guessed
          factors: I = 2*A_cap*(h/2)^2 knows nothing about the enclosed area of the
          torsion cell, and a two-cap spar with one web has essentially no torsional
          stiffness until the skins close the box. The divergence speed followed
          sqrt(GJ) and was wrong by the same root factor. Found by flutter.
          the superseded estimate, re-derived here   {gj_old_sd:>10,.0f} N.m^2
          what layer 2 publishes now                 {(gj_sd or 0):>10,.0f} N.m^2
          flutter, solved                            {(gj_fl or 0):>10,.0f} N.m^2
          layer 2 against flutter                    {((gj_sd or 0)/(gj_fl or 1)-1):>+10.2%}
          The finding is CLOSED. Layer 2 cannot import flutter (flutter imports it),
          so its figure is a CITED copy — which is exactly why this check must keep
          reading both sides live: a cited copy is a number that can go stale
          silently, and this is what would catch it.""")


    # ---- A10: spar_size() ignores the M_ult it is given -----------------------
    M0 = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[3][0]
    V0 = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[2][0]
    a_base = sd.spar_size(M0, V0, sd.C_ROOT)["A_cap"]
    a_grown = sd.spar_size(M0 * 1.19, V0 * 1.19, sd.C_ROOT)["A_cap"]
    try:                                   # lam's independent cap requirement
        _a_cap_lam = load("lam").SPAR["A_cap"]
    except Exception:
        _a_cap_lam = float("nan")
    rows = []
    for f in (1.0, 1.19, 1.5, 2.0):
        r = sd.spar_size(M0 * f, V0 * f, sd.C_ROOT)
        rows.append("  %.2fx root moment -> A_cap %7.2f mm^2  (driver: %s)"
                    % (f, r["A_cap"] * 1e6, r["driver"]))
    check("A10", "spar_size() responds to the load it is given",
          abs(a_grown / a_base - 1.0) > 1e-6,
          "A_cap at the design root moment, mm^2", round(a_base * 1e6, 2),
          "A_cap at 1.19x that moment, mm^2", round(a_grown * 1e6, 2),
          where="fischer26m_sd.py " + ", ".join(
              "%s():%d" % (nm, find_lines("sd", r"^def %s\(" % nm)[0][0])
              for nm in ("tip_deflection", "spar_size")
              if find_lines("sd", r"^def %s\(" % nm)),
          note="\n".join(rows) + (f"""
          The finding was that the stiffness branch bisected on tip_deflection(mid),
          which called spanwise_loads() with its DEFAULT m=MTOW -- the module-scope
          constant -- so M_ult reached only the strength branch, which does not
          govern here, and the cap area was INVARIANT to the load it was given until
          strength overtook stiffness at about 1.5x. Every fix that raised the mass
          would have left the spar unchanged.
          It responds now: {a_grown/a_base:.2f}x the cap area for {1.19:.2f}x the moment, which is the
          table above. `lam` sizes the same spar independently and asks for
          {_a_cap_lam*1e6:.1f} mm^2 of cap ({_a_cap_lam/a_base-1:+.1%} on layer 2's).
          CLOSED; this is the regression test, and it is the one that must stay
          green before any fix that raises the mass is applied.
          """ if abs(a_grown / a_base - 1.0) > 1e-6 else """
          The stiffness branch bisects on tip_deflection(mid), which calls
          spanwise_loads() with its DEFAULT m=MTOW -- the module-scope constant.
          M_ult reaches only the strength branch, which does not govern here.
          So the cap area is INVARIANT to load until strength overtakes stiffness.
          CONSEQUENCE: every fix that raises the mass this function is supposed to
          respond to will not move it. Apply the spar_size() fix FIRST.
          """))

    # ---- A11: three predictions of one tip deflection --------------------------
    A = sd.spar_size(M0, V0, sd.C_ROOT)["A_cap"]
    td = sd.tip_deflection(A)
    d2 = sd.deflection()[0]
    lim = sd.DEFL_LIMIT * (sd.B / 2)
    # flutter's FE box, READ LIVE. This was the literal 0.0757, copied out of
    # flutter's printed report at audit time; a literal here cannot follow the
    # module it claims to quote, and quoting a module by memory is the defect
    # this whole group is about.
    try:
        fe = _q(fl.classical_checks)["tip_fe"]
    except Exception:
        fe = None
    spread = (max(td, d2, fe) / min(td, d2, fe)) if fe else float("inf")
    check("A11", "one tip deflection, or three? (the proof test needs one)",
          spread < 1.05,
          "sd.tip_deflection(), mm", round(td * 1000, 1),
          "flutter FE box (skins+webs in), mm",
          round(fe * 1000, 1) if fe else "n/a",
          where="fischer26m_sd.py tip_deflection(), deflection() ; "
                "fischer26m_flutter.py classical_checks()['tip_fe']",
          note="""
          sd.tip_deflection()  %7.1f mm   two-cap beam
          sd.deflection()      %7.1f mm   two-cap beam, same CAP_TAPER_FLOOR (see A6)
          flutter FE box       %7.1f mm   caps PLUS skins and webs, read live
          layer 2's own limit  %7.1f mm   %.0f%% of semi-span
          spread across the three                      %.2fx
          sd.deflection() vs layer 2's own limit       %+.2f%%
          HALF OF THIS FINDING IS CLOSED: the two layer-2 predictions were 0.25 and
          0.15 cap-taper floors and now share one symbol, so they agree. What is
          still open is the third number: flutter's box carries the skins and webs
          and lands %.0f%% below layer 2, and mfg needs ONE number for the static
          proof-test acceptance band.
          AND: sd.tip_deflection() is NOT a prediction -- spar_size() bisects A_cap
          until it EQUALS the limit, so it returns the limit by construction
          (%+.2f%%). Quoting it as evidence the design meets the limit is circular.
          """ % (td * 1000, d2 * 1000, (fe or 0) * 1000, lim * 1000,
                 sd.DEFL_LIMIT * 100, spread, (d2 / lim - 1) * 100,
                 (1 - (fe or 0) / td) * 100, (td / lim - 1) * 100))


# ══════════════════════════════════ GROUP B — layer-3 modules against each other
def group_b():
    hdr("B. LAYER-3 MODULES AGAINST EACH OTHER AND AGAINST LAYERS 1-2")
    pd = load("pd")
    sd = load("sd")

    # B1 — mission radius
    prop = load("prop")
    sysm = load("sys")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        blade, _ev = prop.selected()
        # layer 1's OWN figure for eta, read from the symbol pd now publishes
        # for it. This used to be the literal 0.72, typed here, in a check whose
        # subject is a module that copied that same literal.
        eta_l1 = getattr(pd, "ETA_PROP_L1", 0.72)
        m_pub = prop.mission(blade, eta=eta_l1, bsfc_c=pd.ENG_BSFC_PARTIAL,
                             accessories=False)
        m_acc = prop.mission(blade, eta=eta_l1, bsfc_c=pd.ENG_BSFC_PARTIAL,
                             accessories=True)
        m_full = prop.mission(blade)
    r_prop = m_full["radius_m"] / 1000.0
    r_prop_acc = m_acc["radius_m"] / 1000.0
    r_sys = sysm.RADIUS_KM
    check("B1", "mission radius: prop and sys both charge the alternator, and differ",
          agree=abs(r_prop / r_sys - 1) < 0.05,
          a_label="sys, layer-1 eta/BSFC + alternator (km)", a_val=f"{r_sys:.0f}",
          b_label="prop, full BEMT + Willans model (km)", b_val=f"{r_prop:.0f}",
          where="fischer26m_sys.py RADIUS_KM ; fischer26m_prop.py mission()",
          note=f"""
          They do NOT disagree about the alternator. Charged on layer 1's own eta and
          BSFC, prop gets {r_prop_acc:.0f} km and sys gets {r_sys:.0f} km — {abs(r_prop_acc/r_sys-1):.1%} apart.
          The whole {abs(r_prop-r_sys):.0f} km gap is prop's FURTHER corrections that sys does not
          make. sys holds the propeller efficiency at layer 1's assumed
          sys.PROP_ETA = {getattr(sysm, 'PROP_ETA', float('nan')):.3f} and the BSFC constant at pd.ENG_BSFC_PARTIAL =
          {pd.ENG_BSFC_PARTIAL:.3f}; prop lets its BEMT map and its Willans line vary along the
          mission and reaches an effective efficiency of pd.ETA_PROP = {getattr(pd, 'ETA_PROP', float('nan')):.3f}.
          Both figures below come from the SAME prop code path, so the difference is
          the model and not the implementation:
            prop forced to layer 1's eta and BSFC, accessories charged   {r_prop_acc:.0f} km
            prop forced to the same, accessories free                    {m_pub['radius_m']/1000:.0f} km
            prop, BEMT map + Willans line, accessories charged           {r_prop:.0f} km
            sys, layer 1's model plus the alternator term                {r_sys:.0f} km
          Layer 1 has since ADOPTED prop's propeller and BSFC (pd.ETA_PROP is
          prop.selected()), so what is left here is the difference between two
          MISSION models, not two propellers. See the audit for the adjudication.""")

    # B2 — downwash gradient and the neutral point
    cav = load("cav")
    x_np_sd, a_w, a_t, deps_sd, eta_t, Vh = sd.neutral_point()
    with contextlib.redirect_stdout(buf):
        deps_cav = cav.tail_downwash_gradient()
        np_cav = cav.np_with_vlm_downwash()
    d_cav = deps_cav[0]
    x_np_cav = np_cav[1]
    check("B2", "d(eps)/d(alpha): layers 1-2 handbook vs cav's vortex lattice",
          agree=abs(d_cav / deps_sd - 1) < 0.05,
          a_label="sd.neutral_point() 2*a_w/(pi*AR)", a_val=f"{deps_sd:.4f}",
          b_label="cav VLM, averaged over the tail span", b_val=f"{d_cav:.4f}",
          where=next(("fischer26m_%s.py:%d  `%s`" % (tg, h[0][0], h[0][1])
                      for tg in ("sd", "pd")
                      for h in (find_lines(tg, r"deps_da\s*=\s*2\s*\*"),) if h),
                     "sd.neutral_point() / pd.neutral_point()"),
          note=f"""
          This is the term that sets the neutral point, and every static margin in the
          package hangs off it.
          neutral point, layer 2                {x_np_sd:.4f} MAC
          neutral point, cav downwash           {x_np_cav:.4f} MAC
          aft static margin at sd.CG_AFT        {x_np_sd-sd.CG_AFT:.4f} -> {x_np_cav-sd.CG_AFT:.4f}
          THE CONSEQUENCE IS CLOSED EVEN THOUGH THE DISAGREEMENT IS NOT. Layer 2 now
          imports cav's gradient as sd.DEPS_DA_VLM, prints the band beside its own
          number, and its selfcheck asserts the aft static margin clears the gate on
          BOTH — {x_np_cav-sd.CG_AFT:.2%} on cav's, against a {getattr(sd, 'SM_GATE_LO', 0.05):.0%} gate. It no longer
          publishes one number as though the other did not exist, and layer 1's wing
          shift was sized against cav's. What remains is the METHOD disagreement: a
          handbook 2*a_w/(pi*AR) against a vortex lattice averaged over the tail
          span, {abs(d_cav/deps_sd-1):.0%} apart, and only one of them can be the number quoted.
          OWNER: sd, to adopt cav's or to say why not.""")

    # ── B3 — THE COMPOSED MASS AND CG STATEMENT ────────────────────────────
    #
    # WHAT THIS CHECK USED TO DO, AND WHY IT BECAME THE DEFECT IT WAS WRITTEN
    # TO CATCH.
    # -----------------------------------------------------------------------
    # B3 was written when `pd.MASS_ITEMS` still carried layer 1's ORIGINAL
    # fourteen rows: a three-row structural budget, no actuation line at all, a
    # 2.05 kg recovery allowance and a 0.15 kg wiring allowance. Five layer-3
    # modules each revised one of those rows, each recomputed layer 1's CG sweep
    # with its own delta ALONE, and none of them removed the allowance it
    # replaced. This check composed the five deltas ONCE, by moment, and priced
    # the result. That was correct, and it is the finding `fischer26m_mass.py`
    # was commissioned to settle.
    #
    # Layer 1 has since ADOPTED the whole closure package. `pd.MASS_ITEMS` now
    # carries `lam`'s ply-built structure, `dyn`'s servos at pd.X_SERVO_WING,
    # `flutter`'s balance lead on a pd.BALANCE_HORN_ARM horn, `sys`'s harness and
    # battery, `rec`'s converged recovery system, `install`'s designed mount and
    # fuel system and the alternator upgrade — all folded into the same fourteen
    # row NAMES, with each row's contents stated in its note. This check went on
    # composing the five deltas on top of rows that ALREADY CONTAIN THEM, and so
    # reported MTOW 52.22 -> 57.63 kg (+5.403 kg) and an aft limit nine points of
    # MAC further aft than layer 1's, with the aircraft statically unstable
    # there. Every one of those numbers was fictitious. It was the cross-layer
    # double-count this check exists to catch, living inside the audit tool —
    # the same class of defect, arriving from the other side, that `mass`
    # section 1a had just removed from itself.
    #
    # THE FIX IS THE ONE SECTION 1a MAKES: DO NOT ASSUME WHAT LAYER 1 CONTAINS.
    # -----------------------------------------------------------------------
    # `_l1_parts()` below DECOMPOSES layer 1's fourteen rows into the twenty-two
    # parts layer 3 owns plus the residual layer 1 still owns, every one of them
    # built from a `pd` module-level symbol, so the decomposition moves when
    # layer 1 moves. It is derived here from `pd` independently of `mass` — this
    # is a cross-check, not a call into the module under test — and check B3c
    # then compares the two routes. Each layer-3 module's LIVE figure is carried
    # against the part it supersedes, exactly once, as a REVISION:
    #   delta = (m3 - m1,  m3*x3 - m1*x1)
    # and the sweep is re-run on the composed statement. The guard is that the
    # sweep with every revision set to zero must reproduce `pd.MTOW`,
    # `sd.CG_FWD` and `sd.CG_AFT` exactly; if it does not, the decomposition is
    # wrong about layer 1 and the check fails on that rather than publishing a
    # growth figure. What is measured now is the RESIDUAL disagreement between
    # each module's live output and the value layer 1 restated from it, which is
    # a real and much smaller number.
    fl = load("flutter")
    rec = load("rec")
    inst = load("install")
    dyn = load("dyn")
    sysm = load("sys")
    X_MAC_LE, MAC, S = pd.X_MAC_LE, pd.MAC, pd.S_REF

    parts, guard = _l1_parts(pd)

    # ── every layer-1 part against the LIVE figure of the module that owns it.
    # Nothing below is a remembered number: each is a call into the module `pd`
    # names as the source of the row, or a `pd`/`sys` symbol read at run time.
    rev, missing = {}, []

    def _own(key, mod, m3, x3=None):
        rev[key] = (mod, m3, parts[key]["x"] if x3 is None else x3)

    try:
        lam = load("lam")
        _own("wing box", "lam", _q(lam.wing_mass)["both"])
        _own("fuselage shell", "lam", _q(lam.fuselage_mass)[1])
        _own("empennage + boom", "lam", _q(lam.tail_mass)[1])
    except Exception as exc:                       # pragma: no cover
        missing.append("lam (%s: %s)" % (type(exc).__name__, exc))

    try:                                            # dyn's three sized servos
        cases = _q(dyn.modes_report)
        worst = _q(dyn.hinge_report)
        spec, _t, _w = _q(dyn.servo_report, worst, cases)
        for key, nm in (("elevator servo", "elevator"), ("rudder servo", "rudder"),
                        ("aileron servos", "aileron")):
            _own(key, "dyn",
                 spec[nm]["mass"] * dyn.INSTALL_FACTOR * spec[nm]["n"],
                 pd.X_SERVO_WING)
    except Exception as exc:                       # pragma: no cover
        missing.append("dyn (%s: %s)" % (type(exc).__name__, exc))

    try:                                            # flutter's balance lead
        ht = _q(fl.uniform_box, fl.C_HT, pd.TC_TAIL, fl.B_HT / 2)
        vt = _q(fl.uniform_box, fl.C_VT, pd.TC_TAIL, fl.B_VT)
        y_ail = fl.SEMI * (1.0 - pd.FRAC_AILERON_B / 2)
        bha = pd.BALANCE_HORN_ARM
        for key, n, frac_c, span, chord, x_h in (
                ("aileron balance", 2, pd.FRAC_AILERON_C,
                 pd.FRAC_AILERON_B * fl.SEMI, fl.chord(y_ail), pd.X_HINGE_AIL),
                ("elevator balance", 1, pd.FRAC_ELEVATOR_C, fl.B_HT, ht["c"],
                 pd.X_HINGE_ELEV),
                ("rudder balance", 1, pd.FRAC_RUDDER_C, fl.B_VT, vt["c"],
                 pd.X_HINGE_RUDD)):
            s = _q(fl.surface_props, 0.0, frac_c, span, chord)
            _own(key, "flutter", n * s["S"] / bha, x_h - bha)
    except Exception as exc:                       # pragma: no cover
        missing.append("flutter (%s: %s)" % (type(exc).__name__, exc))

    try:                                            # install's designed items
        eng_items, fuel_items = _q(inst.installation_items)
        for key, its in (("engine installation", eng_items),
                         ("fuel system (dry)", fuel_items)):
            m3 = sum(i[1] for i in its)
            _own(key, "install", m3, sum(i[1] * i[2] for i in its) / m3)
    except Exception as exc:                       # pragma: no cover
        missing.append("install (%s: %s)" % (type(exc).__name__, exc))

    try:                                            # sys's harness and battery
        _own("harness", "sys", sysm.HARNESS_MASS, sysm.HARNESS_X)
        _own("battery + PMU", "sys",
             sysm.BATT["pack_mass"] + sysm.PMU_MASS)
        # the alternator upgrade layer 1 adopted is sys's requirement over layer
        # 1's rating, at the specific power `mass` assumed. Re-derived, not read.
        _own("alternator upgrade", "sys",
             (sysm.ALT_REQ_MARGIN - pd.ENG_ELEC_W) / 300.0)
    except Exception as exc:                       # pragma: no cover
        missing.append("sys (%s: %s)" % (type(exc).__name__, exc))

    try:                                            # rec's converged 13 items
        can = _q(rec.canopy_report)
        dep, _geo = _q(rec.deployment_report, can)
        bridle = _q(rec.bridle_report, can)
        bag = rec.airbag_design(rec.terminal_speed(can["cd_s"]))
        _items, m_rec3, _arm3, _lam_t = _q(rec.recovery_mass, can, dep, bridle,
                                           bag["mass"])
        # at LAYER 1's adopted station: layer 1 carries the same converged masses
        # at `loft`'s packed arms, which is 74 mm aft of rec's own centroid and
        # is the conservative one. Taking rec's arm here would help the answer.
        _own("recovery (chute+airbag)", "rec", m_rec3)
    except Exception as exc:                       # pragma: no cover
        missing.append("rec (%s: %s)" % (type(exc).__name__, exc))

    # ── the sweep. Identical to sd._cg_envelope(), so the null revision must
    #    reproduce layer 2's published envelope to the last digit.
    base_m = sum(m for n, m, _a, _n in pd.MASS_ITEMS if not n.startswith("fuel ("))
    base_mom = sum(m * a for n, m, a, _n in pd.MASS_ITEMS
                   if not n.startswith("fuel ("))
    fwd = pd.STORE_ARMS[:2]
    SEQ = [("launch, full fuel, 4 stores", pd.FUEL_MASS, pd.STORE_ARMS),
           ("cruise, half fuel, 4 stores", pd.FUEL_MASS / 2, pd.STORE_ARMS),
           ("aft pair released", 2.10, fwd),
           ("all four released", 2.00, []),
           ("recovery, reserve fuel only", 0.60, [])]

    def sweep(dm=0.0, dmom=0.0):
        out = []
        for label, fuel, arms in SEQ:
            m = base_m + dm + fuel
            mom = base_mom + dmom + fuel * 0.80
            for a in arms:
                m += pd.STORE_MASS
                mom += pd.STORE_MASS * a
            out.append((label, m, (mom / m - X_MAC_LE) / MAC))
        return out

    rows = []
    for key, (mod, m3, x3) in rev.items():
        p = parts[key]
        rows.append((mod, key, p["m"], p["x"], m3, x3,
                     m3 - p["m"], m3 * x3 - p["m"] * p["x"]))
    rows.sort(key=lambda r: (-abs(r[6]), r[1]))
    d_m = sum(r[6] for r in rows)
    d_mom = sum(r[7] for r in rows)

    s0 = sweep()
    s1 = sweep(d_m, d_mom)
    mtow0, mtow1 = s0[0][1], s1[0][1]
    aft0 = max(c for _l, _m, c in s0)
    fwd0 = min(c for _l, _m, c in s0)
    aft1 = max(c for _l, _m, c in s1)

    # THE GUARD. The composed statement is a REVISION of layer 1's, so with every
    # revision zeroed it must BE layer 1's. If it is not, the decomposition is
    # wrong and no growth figure derived from it means anything.
    guard = list(guard)
    for what, got, want in (("MTOW", mtow0, pd.MTOW),
                            ("CG_FWD", fwd0, sd.CG_FWD),
                            ("CG_AFT", aft0, sd.CG_AFT)):
        if abs(got - want) > 1e-9:
            guard.append("null revision gives %s %.9f, layer 1/2 publish %.9f"
                         % (what, got, want))

    per_mod = {}
    for mod, _k, _m1, _x1, _m3, _x3, dm, dmom in rows:
        a = per_mod.setdefault(mod, [0.0, 0.0, 0])
        a[0] += dm
        a[1] += dmom
        a[2] += 1

    sm0 = x_np_sd - aft0
    sm1 = x_np_sd - aft1
    sm1_cav = x_np_cav - aft1
    SM_GATE = getattr(sd, "SM_GATE_LO", 0.05)
    B3_LIVE.update(parts=parts, rev=rev, rows=rows, guard=guard, d_m=d_m,
                   d_mom=d_mom, mtow0=mtow0, mtow1=mtow1, aft0=aft0, aft1=aft1,
                   sm1=sm1, sm1_cav=sm1_cav, missing=missing)

    check("B3", "the composed weight statement: every module's LIVE figure "
                "against the layer-1 part it supersedes",
          agree=(not guard and not missing and abs(aft1 - aft0) < 0.005),
          a_label="aft CG limit, layer 1's own statement (MAC)",
          a_val=f"{aft0:.4f}",
          b_label="aft CG limit, every live figure composed (MAC)",
          b_val=f"{aft1:.4f}",
          where="fischer26m_pd.py MASS_ITEMS, decomposed ; the module that owns "
                "each part",
          note=f"""
          DECOMPOSITION GUARD — layer 1's {len(pd.MASS_ITEMS)} rows -> {len(parts)} parts, every part
          built from a `pd` symbol; each rollup's parts sum back to its row's mass
          AND moment, each derived residual equals the `pd` constant that names it,
          every row is claimed exactly once, and the sweep with every revision set
          to zero reproduces layer 1's MTOW and layer 2's envelope:
          {'ALL FOUR HOLD — the composed statement is a revision of layer 1s, not a stack on it' if not guard else 'GUARD BROKEN, growth below is meaningless:'}""" + (
              "" if not guard else "\n" + "\n".join("            " + g for g in guard))
          + ("" if not missing else "\n          MODULES THAT DID NOT ANSWER: "
             + "; ".join(missing)) + f"""
          MTOW                                  {mtow0:.3f} -> {mtow1:.3f} kg   ({d_m:+.3f} kg, {mtow1/mtow0-1:+.2%})
          wing loading                          {mtow0/S:.2f} -> {mtow1/S:.2f} kg/m^2
          aft CG limit                          {aft0:.2%} -> {aft1:.2%} MAC
          aft static margin, layer 2's NP       {sm0:.2%} -> {sm1:.2%}
          aft static margin, cav's VLM NP       {x_np_cav-aft0:.2%} -> {sm1_cav:.2%}
          layer 2's own gate                    static margin > {SM_GATE:.0%} MAC at every step
          verdict on the composed statement     {'CLEARS the gate on both neutral points' if sm1_cav > SM_GATE else 'clears layer 2s NP, FAILS on cavs VLM NP' if sm1 > SM_GATE else 'FAILS the gate'}
          RESIDUAL BY MODULE — what layer 1 has NOT yet taken from each module's
          current output. It is not growth: layer 1 has adopted all of it once.""" + "\n"
          + "\n".join("          %-9s %2d parts %+7.3f kg  %+8.4f kg.m"
                      % (m, v[2], v[0], v[1])
                      for m, v in sorted(per_mod.items(),
                                         key=lambda kv: -abs(kv[1][0])))
          + """
          PART BY PART — layer 1's restatement against the live figure:
          module    part                        l1 kg    l3 kg     d kg   d kg.m""" + "\n"
          + "\n".join(
              "          %-9s %-26s %7.3f  %7.3f  %+7.3f  %+7.4f"
              % (r[0], r[1], r[2], r[4], r[6], r[7]) for r in rows)
          + f"""
          The {len(parts) - len(rev)} parts not listed are layer 1's own remaining content — the
          engine, the propeller, the fuel, the avionics, the RF cluster, the
          release gear and the shoe — which no layer-3 module has replaced.""")

    # ── B3b — rec's CG recheck: an ADDITION, or a REVISION? ─────────────────
    # THE FINDING THIS CHECK GUARDED IS CLOSED, AND THIS IS ITS REGRESSION TEST.
    # As reported, `rec` credited layer 1's 2.05 kg recovery allowance at 1.320 m
    # AND added its own 1.320 kg delta at 1.193 m, double-counting 0.260 kg.m of
    # moment and overstating its aft-CG shift by about two points of MAC. That is
    # the one reported finding this audit REFUTED as stated.
    # `rec` now computes its envelope in `cg_envelope()` from `cg_state()`, which
    # reads `pd.MASS_ITEMS` — the rows that already carry rec's converged system —
    # and adds nothing beside them. The check below is therefore no longer a
    # comparison of two constructions of rec's delta; both sides are read live,
    # and it fails the moment rec starts adding on top of the adopted row again.
    # The old check composed a +1.320 kg addition on to the ADOPTED statement,
    # which is the same double-count B3 had, so it could not have flipped.
    try:
        rec_env = _q(rec.cg_envelope)
        rec_add = _q(rec.cg_envelope,
                     extra=((parts["recovery (chute+airbag)"]["m"],
                             parts["recovery (chute+airbag)"]["x"]),))
        d_fwd = rec_env[0] - sd.CG_FWD
        d_aft = rec_env[1] - sd.CG_AFT
        check("B3b", "rec's CG recheck is a REVISION of the row layer 1 carries, "
                     "not an addition to it",
              agree=(abs(d_fwd) < 1e-9 and abs(d_aft) < 1e-9),
              a_label="aft CG limit, layer 2 as published (MAC)",
              a_val=f"{sd.CG_AFT:.6f}",
              b_label="aft CG limit, rec.cg_envelope() live (MAC)",
              b_val=f"{rec_env[1]:.6f}",
              where="fischer26m_rec.py cg_state(), cg_envelope() ; "
                    "fischer26m_sd.py _cg_envelope()",
              note=f"""
          rec.cg_state() builds every release state from pd.MASS_ITEMS, whose
          recovery row IS rec's converged system at loft's packed stations. With no
          extras rec's envelope must therefore BE layer 2's, and it is:
          forward limit    layer 2 {sd.CG_FWD:.6f}   rec {rec_env[0]:.6f}   ({d_fwd:+.2e})
          aft limit        layer 2 {sd.CG_AFT:.6f}   rec {rec_env[1]:.6f}   ({d_aft:+.2e})
          WHAT THE CLOSED DEFECT WAS WORTH, priced here rather than remembered:
          carrying the recovery system a second time beside the row that already
          holds it puts the aft limit at {rec_add[1]:.2%} MAC instead of {rec_env[1]:.2%} —
          {(rec_add[1]-rec_env[1])*100:+.1f} points of MAC, and a static margin of
          {x_np_sd-rec_add[1]:.2%} instead of {x_np_sd-rec_env[1]:.2%} on layer 2's neutral point.
          That is the shape of the error, and it is the shape this audit's own B3
          had until the decomposition above replaced it.
          layer 1 carries      {parts['recovery (chute+airbag)']['m']:.3f} kg at {parts['recovery (chute+airbag)']['x']:.4f} m
          rec computes now     {rev.get('recovery (chute+airbag)', ('', float('nan')))[1]:.3f} kg — the residual is in B3's table""")
    except Exception as exc:                       # pragma: no cover
        print()
        print("  B3b  rec's CG envelope — NOT AVAILABLE")
        print(f"       {type(exc).__name__}: {exc}")
        RESULTS.append(("B3b", "rec's CG recheck is a revision, not an addition",
                        False))

    # B4 — wing structural mass. The finding was that layer 1 carried a 5.10 kg
    # three-row budget and `flutter` built 7.88 kg bottom-up for the wing alone.
    # Layer 1 has since ADOPTED `lam`'s ply count, so the number on the left is
    # no longer a budget; it is read live, and the check now measures what is
    # actually left between the two build-ups. The old figure is not retyped
    # here — pd publishes what it used to carry as pd.STRUCT_BUDGET_L1, and that
    # symbol is what prices the re-baselining below.
    _a_cap = sd.spar_size(*[sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[i][0]
                            for i in (3, 2)])['A_cap']
    check("B4", "wing structural mass: layer 1's adopted figure vs flutter's "
                "bottom-up box",
          agree=abs(fl.WING_MASS_BU / pd.WING_STRUCT_MASS - 1) < 0.10,
          a_label="pd.WING_STRUCT_MASS, layer 1 as it stands (kg)",
          a_val=f"{pd.WING_STRUCT_MASS:.2f}",
          b_label="flutter.WING_MASS_BU, both wings (kg)",
          b_val=f"{fl.WING_MASS_BU:.2f}",
          where="fischer26m_pd.py WING_STRUCT_MASS  vs  "
                "fischer26m_flutter.py wing_mass_buildup()",
          note=f"""
          Layer 2's spar_report() checks only the SPAR and calls {_a_cap*1e6:.0f} mm^2 of cap
          'PLAUSIBLE' at {_a_cap*sd.RHO_CFRP*2*(sd.B/2)/pd.WING_STRUCT_MASS:.0%} of the wing row. It never asks what the rest has
          to contain. `lam` settles that from real plies — see B4b, which is the
          adjudication, and which layer 1 has taken.
          layer 1's three-row structural BUDGET, superseded   {pd.STRUCT_BUDGET_L1:.2f} kg
          the same three rows, ply-built and adopted          {pd.WING_BOX_MASS+pd.FUSE_STRUCT_MASS+pd.TAIL_STRUCT_MASS:.2f} kg
          W_MASS_FRAC (inertia relief in sd.spanwise_loads) reads
          pd.WING_STRUCT_MASS, so it moves with the adopted figure and no longer
          runs on a number the package has stopped believing.""")

    # B4b — lam appeared late; its ply-by-ply mass adjudicates B4
    try:
        lam = load("lam")
        with contextlib.redirect_stdout(buf):
            wm = lam.wing_mass()
        m_lam = wm["both"]
        check("B4b", "ADOPTED: layer 1's wing box IS `lam`'s ply-by-ply count",
              agree=abs(m_lam - pd.WING_BOX_MASS) < 5e-4,
              a_label="pd.WING_BOX_MASS, layer 1 as adopted (kg)",
              a_val=f"{pd.WING_BOX_MASS:.3f}",
              b_label="lam.wing_mass(), ply-by-ply, both wings (kg)",
              b_val=f"{m_lam:.3f}",
              where="fischer26m_lam.py wing_mass()",
              note=f"""
          This is the number B4 was waiting for, and the recommendation it carried
          — adopt `lam` when that module is finished — HAS BEEN TAKEN. `lam` runs,
          self-checks, prints its report and has a page generator, and layer 1's
          WING_BOX_MASS is now `lam.wing_mass()['both']` to the last digit the
          comment beside it quotes:
            lam, ply-by-ply from CLT          {m_lam:.3f} kg
            pd.WING_BOX_MASS, adopted         {pd.WING_BOX_MASS:.3f} kg   ({m_lam-pd.WING_BOX_MASS:+.4f} kg)
            pd.WING_STRUCT_MASS = box + aileron servos + balance lead
                                              {pd.WING_STRUCT_MASS:.3f} kg
            flutter, smeared bottom-up box    {fl.WING_MASS_BU:.3f} kg   ({fl.WING_MASS_BU/m_lam-1:+.0%} on lam)
          VERDICT, unchanged in direction: layer 1's superseded {pd.STRUCT_BUDGET_L1:.2f} kg three-row
          budget was too light by about a third. `flutter` remains heavy against
          `lam`, consistent with a smeared skin allowance measured against a real
          sandwich schedule with a foam core; it is the conservative bound and B4
          prices what is left between them. This check is now the REGRESSION TEST
          on the adoption: it fails if layer 1's figure drifts off `lam`'s live one.""")
    except Exception as exc:
        print()
        print("  B4b  adjudication against fischer26m_lam.py — NOT AVAILABLE")
        print(f"       {type(exc).__name__}: {exc}")

    # B5 — first wing bending frequency
    with contextlib.redirect_stdout(buf):
        md, _meta = fl.modes()
    f_fl = min(m["f"] for m in md if m["kind"] == "bending")
    check("B5", "first wing bending frequency: sys closed form vs flutter FE",
          agree=(f_fl is not None and abs(sysm.F_WING_1 / f_fl - 1) < 0.10),
          a_label="sys, uniform cantilever on ROOT EI (Hz)",
          a_val=f"{sysm.F_WING_1:.2f}",
          b_label="flutter, tapered FE beam, bottom-up mass (Hz)",
          b_val=f"{f_fl:.2f}" if f_fl else "n/a",
          where="fischer26m_sys.py " + (lambda h: "line %d  `%s`" % h[0] if h else
                                        "wing_bending_freq()")(
              find_lines("sys", r"^def wing_bending_freq"))
                + "  vs  fischer26m_flutter.py modes()",
          note=f"""
          sys holds the ROOT EI constant over the whole semi-span and takes its running
          mass from pd.WING_STRUCT_MASS ({pd.WING_STRUCT_MASS:.2f} kg, layer 1's adopted figure —
          it used to be the 5.10 kg budget); flutter tapers both EI and mass and uses
          its own {fl.WING_MASS_BU:.2f} kg.
          This is not a cosmetic gap: sys's aeroservoelastic finding is that the
          {sysm.LOOPS['f_bw']:.1f} Hz control bandwidth sits above the first wing mode.
          On flutter's number the separation is WORSE, not better
          ({sysm.LOOPS['f_bw']/sysm.F_WING_1:.2f}x -> {sysm.LOOPS['f_bw']/f_fl:.2f}x), so the notch
          requirement sys writes is necessary at a LOWER frequency than it states.""")


# ══════════════════════════════ GROUP C — do the independent revisions compose?
def group_c():
    hdr("C. DO THE INDEPENDENT REVISIONS COMPOSE?")
    pd = load("pd")
    sd = load("sd")
    cav = load("cav")
    loft = load("loft")
    inst = load("install")
    dyn = load("dyn")
    sysm = load("sys")
    rec = load("rec")
    fl = load("flutter")
    buf = io.StringIO()

    # ── C1 — the composed drag build-up.
    #
    # THIS CHECK WAS STALE TWICE OVER, and in the same way B3 was.
    # (a) It evaluated the polar at a hardcoded V = 30.0 m/s. Layer 1 no longer
    #     REQUIRES 30 m/s: it DERIVES the design cruise speed from the power
    #     available, publishes it as pd.V_CRUISE_DESIGN, and keeps the 30.0 only
    #     as pd.V_CRUISE_DESIGN_L1, the speed it used to require. Quoting a polar
    #     at a speed the aircraft is not designed to fly is not a cross-check.
    # (b) It retyped loft's fuselage credit (0.00395), cav's cavity Cd and cav's
    #     open-bay penalty (0.00210) as literals and then ADDED them to a layer-1
    #     polar that has since ADOPTED all three — loft's mesh-integrated body as
    #     SWET_BODY/L_BODY/D_BODY_EQ, cav's build-up as CD_CAVITY, and the bays as
    #     CD_BAY_OPEN. Composing an adopted revision on top of the row that holds
    #     it is the B3 double-count wearing a different hat.
    # What is left to compose is `install`'s cooling duct, which layer 1 has NOT
    # adopted: pd still charges a flat 6% of the clean total. That one revision is
    # read live from install and applied to layer 1's live polar below.
    V = pd.V_CRUISE_DESIGN
    CD0_1, k, e, parts = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, stores=True)
    CD0_clean_1 = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, stores=False)[0]
    clean_1 = parts["wing"] + parts["fuselage"] + parts["h-tail"] + parts["v-tail"]
    try:
        cde = _q(inst.cooling_drag_effect)
        cd_cool_inst = cde["cd_computed"]
    except Exception:
        cde, cd_cool_inst = None, None
    # what layer 1 has already taken from loft and cav, proved rather than assumed
    adopted = [
        ("loft's lofted body", "pd.SWET_BODY = loft.loft_geometry()['swet_mesh']",
         getattr(pd, "SWET_BODY", None)),
        ("cav's cavity Cd", "pd.CD_CAVITY = cav.CD_CAVITY_CORRECTED",
         getattr(pd, "CD_CAVITY", None)),
        ("cav's four open bays", "pd.CD_BAY_OPEN, charged on the clean polar",
         getattr(pd, "CD_BAY_OPEN", None)),
    ]
    cav_adopted = (getattr(pd, "CD_CAVITY", None) is not None
                   and abs(pd.CD_CAVITY - cav.CD_CAVITY_CORRECTED) < 5e-4)
    CD0_comp = (CD0_1 - parts["cooling"] + cd_cool_inst) if cd_cool_inst else None
    CD0_clean_comp = ((CD0_clean_1 - pd.drag_polar(V, pd.RHO_CR, pd.MU_CR,
                                                   stores=False)[3]["cooling"]
                       + cd_cool_inst) if cd_cool_inst else None)

    def ldmax(cd0):
        return 0.5 * math.sqrt(1 / (k * cd0))

    check("C1", "composed drag build-up: what layer 1 has adopted, and the one "
                "revision left",
          agree=(CD0_comp is not None and abs(CD0_comp / CD0_1 - 1) < 0.02),
          a_label=f"pd loaded CD0 at V_CRUISE_DESIGN {V:.2f} m/s",
          a_val=f"{CD0_1:.5f}",
          b_label="with install's computed cooling duct",
          b_val=f"{CD0_comp:.5f}" if CD0_comp else "n/a",
          where="pd.drag_polar() ; install.cooling_drag_effect() ; "
                "cav.CD_CAVITY_CORRECTED",
          note=f"""
          ALREADY IN LAYER 1's POLAR — composing these again is a double-count:""" + "\n"
          + "\n".join("            %-24s %s" % (w, h) for w, h, v in adopted) + f"""
            cav's Cd adopted by layer 1?          {pd.CD_CAVITY:.4f} vs cav {cav.CD_CAVITY_CORRECTED:.4f}  {'ADOPTED' if cav_adopted else 'ADOPTED, copy drifted'} — see C2
          THE ONE REVISION LEFT, and it is small:
            cooling, pd's 6% of the clean total   {parts['cooling']:.5f}
            cooling, install's momentum method    {(cd_cool_inst or 0):.5f}   ({((cd_cool_inst or 0)/parts['cooling']-1):+.1%})
          LOADED  CD0     {CD0_1:.5f} -> {(CD0_comp or 0):.5f}   ({((CD0_comp or CD0_1)/CD0_1-1):+.2%})
          CLEAN   CD0     {CD0_clean_1:.5f} -> {(CD0_clean_comp or 0):.5f}   ({((CD0_clean_comp or CD0_clean_1)/CD0_clean_1-1):+.2%})
          L/D max loaded  {ldmax(CD0_1):.2f} -> {ldmax(CD0_comp) if CD0_comp else float('nan'):.2f}
          install's '6% allowance vindicated' was originally measured against layer 1's
          OVER-LARGE box fuselage. On the LOFTED body layer 1 now carries, 6% of the
          clean total is {0.06*clean_1:.5f} and the same physical duct is {((cd_cool_inst or 0)/(0.06*clean_1)-1):+.0%} against it,
          not the +10% install published against the box. That is the whole of the
          composed move now, and it is why this check can pass honestly.
          The polar is quoted at the DERIVED cruise speed. Layer 1 keeps the speed it
          used to require as pd.V_CRUISE_DESIGN_L1 = {pd.V_CRUISE_DESIGN_L1:.1f} m/s, and this check
          used to quote that one from memory.""")

    # C2 — the cavity Cd itself
    # C2 — layer 1 no longer carries Hoerner's 0.10 for this: it has ADOPTED cav's
    # build-up. The check's labels said "Hoerner shallow cavity" and pointed at a
    # line that used to read CD_CAVITY = 0.10, and its 20% tolerance was sized for
    # a disagreement between two different methods. What it measures now is
    # whether layer 1's CITED COPY still equals the number cav computes today, so
    # the tolerance is a copy tolerance, and the line is discovered rather than
    # remembered.
    _n_cd, _t_cd, _ = _rhs("pd", r"^CD_CAVITY\s*=", {})
    check("C2", "cavity drag coefficient: layer 1's adopted copy vs cav's live "
                "build-up",
          agree=abs(cav.CD_CAVITY_CORRECTED / pd.CD_CAVITY - 1) < 0.02,
          a_label="pd.CD_CAVITY, layer 1 as adopted", a_val=f"{pd.CD_CAVITY:.4f}",
          b_label="cav.CD_CAVITY_CORRECTED, live", 
          b_val=f"{cav.CD_CAVITY_CORRECTED:.4f}",
          where=f"fischer26m_pd.py:{_n_cd}  `{_t_cd}`",
          note=f"""
          Layer 1 used to carry Hoerner's shallow-cavity 0.10. cav's argument is that
          Hoerner's band describes a faired EMPTY notch, and that with a store
          installed what is in the flow is the store's own belly — which it builds up
          from skin friction, forebody pressure, blunt base and shear-layer
          impingement. Layer 1 has taken that number, and this check is now the
          regression test on the copy: {abs(cav.CD_CAVITY_CORRECTED/pd.CD_CAVITY-1):.2%} apart today.
          A CITED COPY IS THE THING THAT GOES STALE. Layer 1 cannot import cav (the
          dependency runs the other way), so the only thing standing between the
          adopted 0.36 and a silent drift is a check like this one.
          The completion ledger's 'cavity C_d from CFD or a tunnel run' item is
          UNCHANGED by the adoption — it is still the required test. What changed is
          that layer 1's number is no longer at the wrong end of the range.""")

    # ── C3 — the store's pitch inertia in sd.separation().
    #
    # THIS CHECK WAS STALE. It RETYPED layer 2's superseded `Iyy = m * 0.09**2`
    # and compared it with cav, so it stayed FAIL for ever: the assumed 90 mm
    # radius of gyration it tested is no longer in the file. Layer 2 now carries
    # cav's derived figure. The value layer 2 RUNS is read from its own source
    # below, so this is now the regression test on that adoption.
    n_iyy, t_iyy, Iyy_sd = _rhs("sd", r"^\s*IYY_STORE\s*=", {})
    assumed_left = find_lines("sd", r"^\s*Iyy\s*=.*0\.09\s*\*\*\s*2")
    with contextlib.redirect_stdout(buf):
        smp = cav.store_mass_properties()
    Iyy_cav = smp["Iyy"] if isinstance(smp, dict) and "Iyy" in smp else None
    check("C3", "store pitch inertia in sd.separation(): layer 2's figure vs cav's",
          agree=(Iyy_cav is not None and Iyy_sd is not None and not assumed_left
                 and abs(Iyy_cav / Iyy_sd - 1) < 0.02),
          a_label="Iyy sd.separation() runs on (kg.m^2)",
          a_val=f"{Iyy_sd:.4f}" if Iyy_sd else "n/a",
          b_label="cav, from the store item breakdown (kg.m^2)",
          b_val=f"{Iyy_cav:.4f}" if Iyy_cav else "n/a",
          where=(f"fischer26m_sd.py:{n_iyy}  `{t_iyy}`" if n_iyy
                 else "fischer26m_sd.py — no IYY_STORE in separation()"),
          note=f"""
          The finding was three defects in four lines of sd.separation(): an ASSUMED
          90 mm radius of gyration ({pd.STORE_MASS*0.09**2:.4f} kg.m^2, {pd.STORE_MASS*0.09**2/(Iyy_cav or 1)-1:+.0%} on cav's derived figure);
          `az = G0 - 0.0`, the store falling with NO aerodynamic normal force at all;
          and a pitching moment driven by an ASSUMED 40 mm drag-line offset that the
          file then published a sensitivity study on. cav's 6-DOF shows the divergence
          is driven by Cm_alpha of a finless bluff body and survives setting the
          offset to exactly zero.
          sites still computing m*0.09**2 in sd    {len(assumed_left)}
          Layer 2 now cites cav for Iyy, C_N_alpha, C_m_alpha and C_m_q, and the
          offset survives only as a cavity asymmetry that DECAYS as the store leaves
          the recess. The tumble CONCLUSION was always confirmed; the mechanism and
          the timing (check A3) are what were wrong, and both are CLOSED. A CITED
          copy can go stale silently, which is why both sides are read live here.""")

    # ── C4 — the recovery deployment speed.
    #
    # THIS CHECK WAS STALE. Its "sd as published" side was reconstructed from two
    # hardcoded literals (v_sel = 6.0, Cx = 1.8) and layer 2's SUPERSEDED
    # convention — V_ok against the ULTIMATE factor, compared with the MTOW stall.
    # Layer 2 has applied fix F-12 and now solves at the LIMIT factor against the
    # stall at the RECOVERY mass, which is both of rec's corrections, together.
    # The check therefore graded the file against a version of itself it no longer
    # is. Both literals are read from layer 2's own source below, so the check
    # follows the file, and the CONCLUSION — a full-open deployment is not
    # flyable, so the canopy must be reefed — is what is tested.
    n_vs, t_vs, v_sel = _rhs("sd", r"^\s*v_sel\s*=", {})
    n_cx, t_cx, cx = _rhs("sd", r"^\s*CX_UNREEFED\s*=", {})
    v_sel = 6.0 if v_sel is None else v_sel
    cx = 1.8 if cx is None else cx
    n_ult = sd.N_LIMIT_POS * sd.SF_ULT
    n_lim = sd.N_LIMIT_POS
    vs_mtow = sd.vn_diagram()["vs1"]
    m_rec = sd.M_EMPTY + rec.FUEL_RESERVE
    vs_rec = math.sqrt(2 * m_rec * pd.G0 / (pd.RHO_SL * pd.S_REF * sd.CLMAX))
    v_ok_ult = v_sel * math.sqrt(n_ult / cx)
    v_ok_lim = v_sel * math.sqrt(n_lim / cx)
    check("C4", "recovery: 'no flyable full-open deployment speed' survives both of "
                "rec's corrections",
          agree=((v_ok_ult <= vs_mtow) == (v_ok_lim <= vs_rec)),
          a_label="superseded convention: V_ok(ult) vs Vs1(MTOW)",
          a_val=f"{v_ok_ult:.2f} vs {vs_mtow:.2f}",
          b_label="layer 2 as it stands: V_ok(limit) vs Vs1(recovery)",
          b_val=f"{v_ok_lim:.2f} vs {vs_rec:.2f}",
          where=f"fischer26m_sd.py:{n_vs} `{t_vs}` ; :{n_cx} `{t_cx}` ; "
                "recovery_report()",
          note=f"""
          rec reported TWO defects in the same four lines and they pull opposite ways.
          (a) sd compared a recovery-mass deployment speed with the MTOW stall speed.
              Correct stall at {m_rec:.2f} kg is {vs_rec:.2f} m/s, not {vs_mtow:.2f} m/s. Alone, this
              makes layer 2's own case FEASIBLE and its headline wrong.
          (b) an opening shock is a LIMIT load, not an ultimate one. Alone, this makes
              the case harder by sqrt({sd.SF_ULT:.1f}).
          Applied together — which is how layer 2 now applies them, as one edit:
              V_ok {v_ok_lim:.2f} m/s against a stall of {vs_rec:.2f} m/s
              -> {'STILL NOT FEASIBLE' if v_ok_lim <= vs_rec else 'FEASIBLE'}, by {abs(v_ok_lim-vs_rec):.2f} m/s.
          So layer 2's CONCLUSION (the canopy must be reefed) stands, rec's own
          section 2 reaches it on envelope grounds, and rec's finding (a) taken alone
          would have reversed a correct conclusion. Both halves are CLOSED in layer 2
          and this check now proves the conclusion is invariant to the convention,
          which is the thing worth proving.""")

    # ── C5 — the continuous electrical load.
    #
    # THIS CHECK WAS STALE. It typed `75 + 74 + 12` — three numbers copied out of
    # a print statement inside pd.performance_report(), because at audit time
    # there was no symbol to import. The finding was exactly that: three modules
    # needed the number and none could reach it. Layer 1 now PUBLISHES the whole
    # budget as importable symbols — ELEC_LOADS, ELEC_L1_STEADY_W,
    # ELEC_EQUIP_CRUISE_W, ELEC_ACTUATION_W, ELEC_STEADY_W — and has adopted
    # sys's equipment build-up and dyn's actuation line into them. Retyping the
    # old literal measured layer 1 against a statement it had stopped making.
    _pl = {k: dict(v)["total"] for k, v in sysm.PHASE_LOAD.items()}
    pd_l1 = getattr(pd, "ELEC_L1_STEADY_W", None)
    pd_cruise = getattr(pd, "ELEC_EQUIP_CRUISE_W", None)
    pd_act = getattr(pd, "ELEC_ACTUATION_W", None)
    pd_steady = getattr(pd, "ELEC_STEADY_W", None)
    importable = all(v is not None for v in (pd_l1, pd_cruise, pd_act, pd_steady))
    check("C5", "continuous electrical load: layer 1's published budget vs sys's "
                "build-up",
          agree=(importable and abs(pd_cruise / _pl["cruise"] - 1) < 0.02),
          a_label="pd.ELEC_EQUIP_CRUISE_W, layer 1 as adopted (W)",
          a_val=f"{pd_cruise:.1f}" if importable else "no symbol",
          b_label="sys, equipment build-up, cruise phase (W)",
          b_val=f"{_pl['cruise']:.1f}",
          where="fischer26m_pd.py ELEC_LOADS / ELEC_STEADY_W  vs  "
                "fischer26m_sys.py PHASE_LOAD",
          note=f"""
          The finding was that three modules needed this number and none could import
          it: it lived as a print literal inside performance_report(). It is a symbol
          now, and layer 1 has taken both build-ups into it.
          layer 1's ORIGINAL steady list          {pd_l1:.1f} W  (pd.ELEC_L1_STEADY_W, superseded)
          sys equipment build-up, cruise          {_pl['cruise']:.1f} W
          layer 1 restates it as                  {pd_cruise:.1f} W  (pd.ELEC_EQUIP_CRUISE_W)
          dyn's actuation line, which layer 1 had none of
                                                  {pd_act:.1f} W  (pd.ELEC_ACTUATION_W)
          layer 1's steady budget in force        {pd_steady:.1f} W  (pd.ELEC_STEADY_W)
          sys, terminal phase (worst)             {_pl['terminal']:.1f} W
          alternator rating layer 1 assumes       {pd.ENG_ELEC_W:.0f} W constant
          sys requirement, 20% margin             {sysm.ALT_REQ_MARGIN:.0f} W
          WHAT IS STILL OPEN, and it is not this check: the alternator. Layer 1's
          rating is {pd.ENG_ELEC_W:.0f} W against a {sysm.ALT_REQ_MARGIN:.0f} W requirement, and the mass of closing
          that gap is carried in pd.M_ALTERNATOR_UP — see B3, which prices the
          residual between sys's live requirement and layer 1's restatement of it.
          The two actuation estimates (dyn's duty model and sys's servo line) are
          still built on different assumptions; layer 1 carries dyn's.""")

    # ── C6 — divergence speed.
    #
    # THIS CHECK WAS STALE for the same reason A8 was: it RETYPED layer 2's
    # superseded GJ expression and its assumed 0.15*MAC shear-centre offset, and
    # so kept re-deriving a divergence speed layer 2 no longer publishes. Both are
    # read from layer 2's own source now, so the check follows the file.
    spar = sd.spar_size(*[sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[i][0]
                          for i in (3, 2)])
    _n, _t, gj_sd = _rhs("sd", r"^\s*GJ\s*=\s*[0-9]", {})
    _n, _t, e_ac = _rhs("sd", r"^\s*e_ac\s*=", {"MAC": sd.MAC})
    gj_sd = 0.62 * sd.E_UD * spar["I"] * 0.35 if gj_sd is None else gj_sd
    e_ac = 0.15 * sd.MAC if e_ac is None else e_ac
    a_w = sd.wing_lift_slope()
    q_div = gj_sd / ((sd.B / 2) ** 2 * e_ac * a_w * sd.MAC * 0.5)
    v_div_sd = math.sqrt(2 * q_div / pd.RHO_SL)
    # the estimate layer 2 superseded, re-derived so the improvement can be priced
    _gj_old = 0.62 * sd.E_UD * spar["I"] * 0.35
    v_div_old = math.sqrt(2 * (_gj_old / ((sd.B / 2) ** 2 * (0.15 * sd.MAC)
                                          * a_w * sd.MAC * 0.5)) / pd.RHO_SL)
    with contextlib.redirect_stdout(buf):
        try:
            v_div_fl = math.sqrt(2 * fl.divergence_q() / pd.RHO_SL)
        except Exception:
            v_div_fl = None
    check("C6", "divergence speed: layer 2's estimate vs flutter's closed-cell model",
          agree=(v_div_fl is not None and abs(v_div_sd / v_div_fl - 1) < 0.15),
          a_label="sd.aeroelastic_report() V_div, as it stands (m/s)",
          a_val=f"{v_div_sd:.1f}",
          b_label="flutter, Bredt-Batho GJ (m/s)",
          b_val=f"{v_div_fl:.1f}" if v_div_fl else "n/a",
          where="fischer26m_sd.py aeroelastic_report() GJ, e_ac",
          note=f"""
          Both clear the 1.2*Vd gate ({1.2*sd.V_D:.1f} m/s), so nothing fails. On the GJ that
          finding A8 records, layer 2 published {v_div_old:.1f} m/s — a factor of
          {(v_div_fl or v_div_old)/v_div_old:.1f} out. It has since adopted flutter's closed cell and is
          now {abs(v_div_sd/(v_div_fl or v_div_sd)-1):.1%} from it.
          Layer 2 states V_flutter >= 1.2*Vd = {1.2*sd.V_D:.1f} m/s as a REQUIREMENT and
          declines to compute it. flutter computes it and clears it by a wide margin
          on a bare wing, but its own control-surface screening finds an UNBALANCED
          elevator flutters at 202.9 m/s and an unbalanced fin on a flexible boom is
          the binding case. The requirement layer 2 wrote is therefore not the
          requirement that governs: mass balance and free play are.""")

    # ── C7 — layer 2's dutch-roll heuristic, with the fin term in.
    #
    # THIS CHECK WAS STALE alongside A7: its "layer 2 as published" ratio was
    # built from dyn's reconstruction of layer 2's superseded two-term Cl_beta.
    # Layer 2 carries the fin term now, so the ratio it publishes IS the corrected
    # one — and the interesting question changed. It is no longer "does the gate
    # flip when the term is added"; it is "layer 2's own printed gate is 1.5, its
    # own live ratio is above it, and the geometry decision was made on the number
    # below it". Both sides are read from layer 2 itself below.
    st = _q(sd.stability_report)
    _fc = [c for c in dyn.CONDITIONS if c.tag == "cruise"][0]
    dv = _q(dyn.derivatives, _fc)
    r_old = abs((st["cl_beta_dih"] + st["cl_beta_high"]) / st["cn_beta"])
    r_sd = abs(st["cl_beta"] / st["cn_beta"])
    r_dyn = abs(dv["Cl_beta"] / dv["Cn_beta"])
    GATE = 1.5
    check("C7", "layer 2's own dutch-roll heuristic, evaluated on the Cl_beta "
                "layer 2 now publishes",
          agree=((r_sd < GATE) == (r_dyn < GATE)
                 and abs(r_sd / r_dyn - 1) < 0.02),
          a_label="|Cl_beta/Cn_beta|, layer 2 live", a_val=f"{r_sd:.3f}",
          b_label="|Cl_beta/Cn_beta|, dyn independently", b_val=f"{r_dyn:.3f}",
          where="fischer26m_sd.py stability_report()  (gate: 'dutch-roll prone' "
                f"above {GATE:.1f})",
          note=f"""
          ratio on the two-term Cl_beta layer 2 superseded   {r_old:.3f}   {'passes' if r_old < GATE else 'FAILS'} the {GATE:.1f} gate
          ratio layer 2 publishes now                        {r_sd:.3f}   {'passes' if r_sd < GATE else 'FAILS'} the {GATE:.1f} gate
          dyn, independently                                 {r_dyn:.3f}
          Layer 1 reduced the dihedral from 3.0 to 2.0 deg BECAUSE of this ratio, on
          the number that no longer stands. On the ratio layer 2 now computes, 2.0 deg
          fails the same heuristic that rejected 3.0 deg. `dyn` settles it properly
          with an eigenvalue solution — worst dutch-roll zeta 0.221, Level 1
          everywhere — so the GEOMETRY decision survives and the REASON published for
          it does not. Layer 2 has taken half the fix: it computes the honest ratio
          and PRINTS NO VERDICT beside it. The heuristic should come off the page
          entirely, and dyn's eigenvalues should be what is quoted. OWNER: sd/pd.""")

    # C8 — the length stack-up
    gap_from_arms = (pd.STORE_ARMS[2] - pd.STORE_ARMS[0]) - pd.STORE_L
    check("C8", "store bay length: pd's BAY_GAP_L vs the gap its own STORE_ARMS imply",
          agree=abs(gap_from_arms - pd.BAY_GAP_L) < 1e-6,
          a_label="pd.BAY_GAP_L, used in volume_closure() (m)",
          a_val=f"{pd.BAY_GAP_L:.4f}",
          b_label="gap implied by STORE_ARMS and STORE_L (m)",
          b_val=f"{gap_from_arms:.4f}",
          where="fischer26m_pd.py:"
                + ", ".join("%d `%s`" % b for b in
                            find_lines("pd", r"^BAY_GAP_L\s*=|^STORE_ARMS\s*=")),
          note=f"""
          The finding was that the volume check and the weight-and-balance arms
          described two different aircraft: BAY_GAP_L asserted a gap the STORE_ARMS
          did not leave. Found by loft. They agree now, to {abs(gap_from_arms-pd.BAY_GAP_L)*1000:.1e} mm, and layer 2's
          own selfcheck asserts the same identity — so this is a regression test on a
          CLOSED finding, and it is still worth running because the two are still
          maintained separately.
          STILL OPEN, and NOT tested here: loft finds the WIDTH closure false by
          4.6 mm a side once the belly is a real rounded section rather than a
          rectangle. That is a layout item with no owner; see D3.""")

    # ── C9 — the laminate bearing allowable.
    #
    # THIS CHECK WAS STALE IN THE WORST WAY IN THE FILE: `agree=False`, with both
    # values TYPED as strings. It could not pass, could not fail differently, and
    # could not notice anything. The finding was that layer 2's material block
    # argues wet layup down to ~0.57x prepreg, sets SIG_C_UD on that basis, and
    # then checked bearing against an unscaled prepreg 350 MPa 390 lines later.
    # Layer 2 has FIXED that: it publishes SIG_BRG_WET and uses it. `install` has
    # NOT — it still carries BRG_ALLOW = 350 MPa, with a comment citing layer 2
    # for a figure layer 2 has stopped using. That is the live half of the
    # finding, and reading both sides from the modules is what exposes it.
    sig_sd = getattr(sd, "SIG_BRG_WET", None)
    sig_inst = getattr(inst, "BRG_ALLOW", None)
    sig_rec = getattr(rec, "SIG_BRG_WET", None)
    check("C9", "laminate bearing allowable: layer 2 scaled it to wet layup, "
                "install did not",
          agree=(sig_sd is not None and sig_inst is not None
                 and abs(sig_inst / sig_sd - 1) < 0.02),
          a_label="sd.SIG_BRG_WET, layer 2's design bearing (MPa)",
          a_val=f"{sig_sd/1e6:.0f}" if sig_sd else "no symbol",
          b_label="install.BRG_ALLOW, used for the firewall joint (MPa)",
          b_val=f"{sig_inst/1e6:.0f}" if sig_inst else "no symbol",
          where="fischer26m_sd.py SIG_BRG_WET ; fischer26m_install.py BRG_ALLOW",
          note=f"""
          sd's material block argues that wet layup is ~0.57x prepreg in compression
          and sets SIG_C_UD = {sd.SIG_C_UD/1e6:.0f} MPa on that basis. It used to check bearing
          against an unscaled prepreg 350 MPa anyway. That half is CLOSED: layer 2
          now publishes SIG_BRG_WET = {(sig_sd or 0)/1e6:.0f} MPa and joint_report() uses it, and
          `rec` imports the same convention ({(sig_rec or 0)/1e6:.0f} MPa).
          WHAT IS STILL LIVE: `install` sizes the firewall joint against
          {(sig_inst or 0)/1e6:.0f} MPa — {((sig_inst or 0)/(sig_sd or 1)-1):+.0%} on layer 2's own design allowable — and its
          comment cites layer 2 for it. The bearing margins install publishes are
          therefore {math.sqrt((sig_inst or 1)/(sig_sd or 1)):.2f}x optimistic on the same laminate. OWNER: install.""")

# ══════════════════════════════════════ GROUP D — what depends on what is absent
def group_d():
    hdr("D. GAPS THAT NO MODULE OWNS")
    pd = load("pd")
    sd = load("sd")
    fl = load("flutter")

    # D1 — the late modules: present, but are they runnable deliverables?
    late = {}
    for t in ("lam", "mfg", "mass"):
        path = os.path.join(HERE, "fischer26m_%s.py" % t)
        gen = os.path.join(HERE, "gen_26m_%s_page.py" % t)
        if not os.path.exists(path):
            late[t] = ("absent", 0, False)
            continue
        body = open(path).read()
        has_main = "\ndef main(" in body
        has_entry = '__name__' in body
        n = 0
        if has_main and has_entry:
            b = io.StringIO()
            try:
                mod = load(t)
                with contextlib.redirect_stdout(b):
                    mod.main()
                n = len(b.getvalue())
            except Exception:
                n = -1
        late[t] = ("present" if has_main and has_entry else
                   "present, no main()/entry point", n, os.path.exists(gen))
    runnable = sum(1 for v in late.values() if v[1] > 0 and v[2])
    check("D1", "lam, mfg and mass: are the three late modules deliverables?",
          agree=(runnable == 3),
          a_label="late modules that are complete deliverables", a_val=str(runnable),
          b_label="late modules expected by the ledger", b_val="3",
          where="/home/claude/work/fischer26m_{lam,mfg,mass}.py",
          note="""
          The spec's deliverable is a module that prints its report AND a page
          generator beside it. State NOW, read from the directory:""" + "\n" +
          "\n".join(
              "          %-6s %-30s report %s   page generator %s"
              % (t, v[0],
                 ("%d chars" % v[1]) if v[1] > 0 else "NONE",
                 "yes" if v[2] else "MISSING")
              for t, v in late.items())
          + ("""
          All three are CLOSED ROWS: each runs, prints and has a generator. They
          were assessed as WORK IN PROGRESS for most of this audit, and the two
          checks that were waiting on them have both been answered — `lam`
          adjudicates B4 by counting real plies (see B4b, which layer 1 has since
          adopted) and `mass` settles B3 (see B3c). This check is the regression
          test on all three; it fails if one stops printing or loses its generator."""
             if runnable == 3 else """
          They are therefore assessed as WORK IN PROGRESS, not as closed rows.
          `lam` is the only module that can adjudicate check B4, because it is the
          only one that counts real plies. `mass` is the module whose job is check
          B3 — see check B3c."""))

    # ── D1b — do the page generators write inside the tree?
    #
    # THIS CHECK WAS STALE, and stale in the way a source-text test always goes
    # stale: it looked for the SUBSTRING ".." anywhere in the file. Both
    # generators have been fixed, and each carries a comment that says so —
    # 'This used to be "<here>/../../out"' — so the check went on matching the
    # description of the closed defect and reporting the fix as the defect. What
    # is tested now is the OUT path the generator actually RESOLVES.
    broken = []
    for t in layer3_tags() + list(LAYER12):
        g = os.path.join(HERE, "gen_26m_%s_page.py" % t)
        if not os.path.exists(g):
            continue
        val = _out_path(g)
        if val is None:
            broken.append("%s (no resolvable OUT)" % t)
        elif os.path.commonpath([os.path.abspath(val), HERE]) != HERE:
            broken.append("%s -> %s" % (t, os.path.abspath(val)))
    _gens = [t for t in layer3_tags() + list(LAYER12)
             if os.path.exists(os.path.join(HERE, "gen_26m_%s_page.py" % t))]
    check("D1b", "every page generator resolves an out/ path inside the tree",
          agree=(not broken),
          a_label="page generators examined", a_val=str(len(_gens)),
          b_label="page generators that write outside the tree",
          b_val=str(len(broken)),
          where="gen_26m_<tag>_page.py OUT, resolved against the file's own HERE",
          note=("""
          The two generators the spec tells contributors to COPY — gen_26m_pd_page.py
          and gen_26m_sd_page.py — resolved OUT = .../../../out/... and exited 1 with
          FileNotFoundError. Every layer-3 generator wrote to out/ correctly, because
          the spec told each author to change the path, and nobody changed it in the
          two files the spec names as the models. That made the published
          pages_fischer26m_pd.md and pages_fischer26m_sd.md STALE ARTEFACTS that no
          longer regenerated, in a package whose central claim is that the page text
          is generated from the module rather than typed beside it.
          The finding is CLOSED; this is its regression test.""" if not broken else """
          These generators write outside the tree and exit 1 with FileNotFoundError,
          so the pages they are supposed to produce are stale artefacts.
          broken: """ + ", ".join(broken)))

    # ── B3c — the same statement, by the other route.
    #
    # THIS CHECK WAS STALE ON BOTH SIDES. Its left-hand value was the STRING
    # "-0.0061" — B3's aft static margin as it stood at audit time — and its note
    # quoted B3's MTOW of 48.34 kg, its 45.84% aft limit and two items "B3 does
    # not carry", none of which is true of B3 any more. Its closing line said
    # `mass` has no main() and prints nothing. All of that has moved. B3's live
    # numbers are read out of B3_LIVE below, `mass`'s out of `mass`, and the check
    # is now what it was always meant to be: two independent decompositions of the
    # same layer-1 statement, agreeing or not.
    try:
        mass = load("mass")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            items = mass.statement()
            st = mass.envelope_stats(items)
            growth = mass.growth_by_module()
            shift = mass.wing_shift_to_close(items)
            ballast = mass.ballast_to_close(items)
        b3_aft = B3_LIVE.get("aft1")
        b3_mtow = B3_LIVE.get("mtow1")
        b3_sm = B3_LIVE.get("sm1")
        n_parts = len(B3_LIVE.get("parts", ()))
        has_main = hasattr(mass, "main")
        has_gen = os.path.exists(os.path.join(HERE, "gen_26m_mass_page.py"))
        agree = (b3_aft is not None and st["closes"] and has_main and has_gen
                 and abs(st["aft"] - b3_aft) < 0.01)
        check("B3c", "two independent decompositions of layer 1's statement: this "
                     "audit's B3 and `mass`",
              agree=agree,
              a_label="aft CG limit, this audit's B3 (MAC)",
              a_val=f"{b3_aft:.4f}" if b3_aft is not None else "B3 did not run",
              b_label="fischer26m_mass.py envelope_stats(): aft CG (MAC)",
              b_val=f"{st['aft']:.4f}",
              where="fischer26m_mass.py statement(), envelope_stats()  vs  "
                    "check B3 above",
              note=f"""
          `mass` section 1a and this audit's B3 decompose the SAME fourteen layer-1
          rows into the same parts, independently — B3 from `pd`'s symbols inside
          this file, `mass` from its own `l1_parts()` — and then carry each module's
          live figure against the part it supersedes. They should land on the same
          aircraft, and the only interesting outcome is if they do not.
          parts in the decomposition   B3 {n_parts}          mass 22
          MTOW                         B3 {b3_mtow:.2f} kg    mass {st['mtow']:.2f} kg
          aft CG limit                 B3 {b3_aft:.2%} MAC   mass {st['aft']:.2%} MAC
          aft static margin            B3 {b3_sm:.2%}       mass {st['sm_aft']:.2%}
          envelope closes              B3 {'YES' if b3_sm > 0.05 else 'NO'}          mass {'YES' if st['closes'] else 'NO'}
          `mass` runs, self-checks and prints its report ({'main() present' if has_main else 'NO main()'}),
          and has a page generator ({'present' if has_gen else 'MISSING'}) — the two conditions
          this check used to record as absent. It is a delivered module now, and
          this is corroboration between two deliverables rather than a library
          reading.
          growth by module, as `mass` attributes it:""" + "\n" +
              "\n".join("          %-11s %+6.3f kg  %s" % (g[0], g[1], g[2])
                        for g in growth) + f"""
          and `mass` still prices the two fixes it computed when the statement did
          NOT close, so the cost of the closure package stays visible:
            move the wing box AFT by                       {shift*1000:.0f} mm
            or carry nose ballast at x = 0.10 m            {ballast:.2f} kg
          Layer 1 has TAKEN the wing shift: pd.WING_X_SHIFT is
          {pd.WING_X_SHIFT*1000:.0f} mm, which is why both routes now close.
          WHERE THE TWO ROUTES DIVERGE, and it is worth stating rather than
          averaging: the EMPENNAGE. B3 carries `lam.tail_mass()`, the function
          pd's own comment names as the source of TAIL_STRUCT_MASS. `mass` builds
          the same row as `flutter`'s HT and VT boxes plus `lam`'s boom, on the
          grounds that lam sizes the tail surfaces without integrating them. That
          is {abs(b3_aft-st['aft'])*100:.2f} points of MAC between two defensible readings of one row, and
          it is the only material difference between the two decompositions.
          The row has two claimed owners; that is a finding, not a rounding error.
          OWNER: lam/flutter, to say which of them closes the HT and VT boxes.""")
    except Exception as exc:
        print()
        print("  B3c  corroboration against fischer26m_mass.py — NOT AVAILABLE")
        print(f"       {type(exc).__name__}: {exc}")
        RESULTS.append(("B3c", "two decompositions of layer 1's statement", False))

    # D2 — inertia relief runs on the wing mass the package has adopted, which is
    # `lam`'s. `flutter` carries a heavier one into its own modal model on purpose.
    check("D2", "sd's spanwise loads take inertia relief from the adopted wing mass",
          agree=abs(sd.W_MASS_FRAC * sd.MTOW / fl.WING_MASS_BU - 1) < 0.05,
          a_label="wing mass used for inertia relief (kg)",
          a_val=f"{sd.W_MASS_FRAC*sd.MTOW:.2f}",
          b_label="flutter's bottom-up smeared wing (kg)",
          b_val=f"{fl.WING_MASS_BU:.2f}",
          where="fischer26m_sd.py W_MASS_FRAC = pd.WING_STRUCT_MASS / MTOW",
          note=f"""
          The finding was that the relief ran on a DISPUTED number — layer 1's 5.10 kg
          budget against flutter's bottom-up box — and that a heavier wing relieves
          more root bending while ALSO raising MTOW, so nobody had run both together.
          Half of that is settled: B4b adjudicated in `lam`'s favour, layer 1 adopted
          `lam`'s ply count, and W_MASS_FRAC reads pd.WING_STRUCT_MASS, so the relief
          now moves with the adopted figure.
          adopted, in the relief          {sd.W_MASS_FRAC*sd.MTOW:.3f} kg  (pd.WING_STRUCT_MASS)
          flutter's smeared box           {fl.WING_MASS_BU:.3f} kg  ({fl.WING_MASS_BU/(sd.W_MASS_FRAC*sd.MTOW)-1:+.1%})
          STILL OPEN: the {fl.WING_MASS_BU/(sd.W_MASS_FRAC*sd.MTOW)-1:+.1%} between them. It is the same residual B4
          measures, it is conservative in the direction it matters (a heavier wing
          relieves more), and the spar is NOT resized here — it is flagged as resting
          on an input that two modules still disagree about. OWNER: flutter/lam.""")

    # ── D3 — orphaned requirements: stated by one module, owned by none.
    #
    # THIS WAS A TYPED LIST WITH `RESULTS.append((..., False))` HARDCODED. It
    # could not notice an orphan being adopted, and two of its ten entries have
    # been: the tail boom (`lam` lays it up as a real 8-ply tube and layer 1
    # carries the mass) and the actuation line (layer 1 carries `dyn`'s servos in
    # MASS_ITEMS and its power in pd.ELEC_ACTUATION_W). Each row now carries a
    # LIVE predicate — an owner test against a symbol that only exists if somebody
    # took the requirement — and the verdict is the count of rows still open.
    # A row with no mechanical test says so, rather than being scored as open by
    # assertion; those are listed and counted, because an audit that cannot test
    # a claim should say which claims those are.
    orphans = [
        ("tail boom: diameter, layup, joint at the tailcone",
         "loft assumed 80 mm and said no layer sized it; flutter modelled a boom "
         "with its own assumed section",
         lambda: (hasattr(load("lam"), "boom_laminate")
                  and abs(_q(load("lam").tail_mass)[1] - pd.TAIL_STRUCT_MASS)
                  / pd.TAIL_STRUCT_MASS < 0.05),
         "lam.boom_laminate(), carried in pd.TAIL_STRUCT_MASS"),
        ("actuation mass and power",
         "dyn found no servo line in MASS_ITEMS and none in the electrical "
         "budget; sys built a servo load from different assumptions",
         lambda: (hasattr(pd, "M_SERVO_ELEV") and hasattr(pd, "X_SERVO_WING")
                  and hasattr(pd, "ELEC_ACTUATION_W")),
         "pd.M_SERVO_* at pd.X_SERVO_WING, pd.ELEC_ACTUATION_W"),
        ("store drag-line offset, mass, CG and pitch inertia",
         "sd assumed 40 mm and 90 mm; cav derived them from an item breakdown",
         lambda: (_rhs("sd", r"^\s*IYY_STORE\s*=", {})[2] is not None
                  and not find_lines("sd", r"^\s*Iyy\s*=.*0\.09\s*\*\*\s*2")),
         "sd cites cav for Iyy, C_N_alpha, C_m_alpha, C_m_q — but BOTH are still "
         "assumptions; the ledger's measurement item is unmoved"),
        ("wing-body fillet and the drag credit for the dA/dx step",
         "loft lists it as not closed; no module owns it", None, None),
        ("skin buckling between ribs",
         "loft: 'not sized in any layer, and it is what actually sets rib pitch'",
         None, None),
        ("reefing design: ratio, disreef delay, bridle load",
         "sd states the requirement, rec designs the schedule; the reefed "
         "drag-area curve for a CROSS canopy has no published source and rec "
         "says so", None, None),
        ("firewall fire test, fire detection, extinguishing",
         "install: 'the bay contains a 700 C pipe and 5.7 litres of kerosene' "
         "and nothing in the package addresses it", None, None),
        ("vibration qualification of avionics, camera and the two masts",
         "install states the requirement against a MEASURED engine spectrum; "
         "sys sizes the avionics but not to a vibration environment", None, None),
        ("EW payload specification",
         "pd names a 133 W 'dorsal jammer surge'; sys assumes 130 W at 50% duty "
         "and says there is no specification anywhere. It drives the alternator "
         "finding", None, None),
        ("z and y coordinates for MASS_ITEMS",
         "cav, dyn and sys each invent their own vertical spread to get an "
         "inertia tensor. Three different assumed z-columns now exist",
         None, None),
        ("the 430 mm belly width closure",
         "loft finds the width check false by 4.6 mm a side once the belly is a "
         "real rounded section rather than a rectangle; C8 closed the LENGTH "
         "half of the same stack-up and this half has no owner", None, None),
    ]
    closed, untestable, open_n = [], [], []
    for what, who, test, owner in orphans:
        if test is None:
            untestable.append((what, who))
            continue
        try:
            ok_ = bool(test())
        except Exception:
            ok_ = False
        (closed if ok_ else open_n).append((what, owner if ok_ else who))
    print()
    print("  D3  ORPHANED REQUIREMENTS — stated by one module, owned by none")
    print(f"      {'PASS — every orphan has an owner' if not (open_n or untestable) else 'FAIL — CONTRADICTION LIVE'}")
    print(f"      {'orphans with a live owner test that now PASSES':<44} "
          f"{len(closed)}")
    print(f"      {'orphans still open, by a live owner test':<44} {len(open_n)}")
    print(f"      {'orphans with no mechanical test in this file':<44} "
          f"{len(untestable)}")
    print("      source: the modules named beside each row")
    if closed:
        print("      ADOPTED SINCE THIS LIST WAS WRITTEN — proved, not assumed:")
        for i, (what, owner) in enumerate(closed, 1):
            print(f"       {i:2d}. {what}")
            print(f"           now owned by: {owner}")
    if open_n:
        print("      STILL OPEN, by a live test:")
        for i, (what, who) in enumerate(open_n, 1):
            print(f"       {i:2d}. {what}")
            print(f"           {who}")
    print("      OPEN, and this file has no mechanical test for them — they are")
    print("      recorded so the list stays reproducible, not because they were")
    print("      checked:")
    for i, (what, who) in enumerate(untestable, 1):
        print(f"       {i:2d}. {what}")
        print(f"           {who}")
    RESULTS.append(("D3", "orphaned requirements",
                    not (open_n or untestable)))


def determinism():
    hdr("E. DETERMINISM — every module run twice in-process")
    for tag in module_tags():
        mod = load(tag)
        if not hasattr(mod, "main"):
            # a truncated module: no main() to run twice. Report it rather than
            # skipping silently -- that silence is exactly F-00.
            RESULTS.append(("E-" + tag, "determinism " + tag, False))
            print(f"  FAIL  {tag:<9} no main() — module is truncated, see F-00")
            continue
        outs = []
        crash = None
        for _ in range(2):
            b = io.StringIO()
            try:
                with contextlib.redirect_stdout(b):
                    mod.main()
            except BaseException as exc:
                # A module whose main() RAISES is a determinism failure like any
                # other -- record it and carry on. Letting it propagate aborts the
                # whole audit before the SUMMARY, which is how a single broken
                # module hides the state of every check after it. See F-00.
                crash = "%s: %s" % (type(exc).__name__, exc)
                break
            outs.append(b.getvalue())
        if crash is not None:
            RESULTS.append(("E-" + tag, "determinism " + tag, False))
            print(f"  FAIL  {tag:<9} main() RAISED — {crash}")
            continue
        same = outs[0] == outs[1]
        RESULTS.append(("E-" + tag, "determinism " + tag, same))
        print(f"  {'PASS' if same else 'FAIL'}  {tag:<9} "
              f"{len(outs[0]):>7,} chars, two runs "
              f"{'identical' if same else 'DIFFER'}")



# ══════════════════════════ GROUP F — traps that would corrupt a mechanical apply
def group_f():
    """Source-level checks on the fix list itself.

    These do not compare two engineering numbers; they assert that the edits in
    26M-CROSS-AUDIT.md section 4.1 can be applied WITHOUT silently breaking
    something. Each one is a way the apply pass can appear to succeed and not.
    PASS = the edit is safe to make as written. FAIL = the trap is live.
    """
    hdr("F. APPLY-TIME TRAPS — can the fix list be applied mechanically?")

    pd_src = open(os.path.join(HERE, "fischer26m_pd.py"), encoding="utf-8").read()
    sd_src = open(os.path.join(HERE, "fischer26m_sd.py"), encoding="utf-8").read()
    pd_lines = pd_src.splitlines()
    sd_lines = sd_src.splitlines()

    def line_of(lines, needle, start=0):
        for i in range(start, len(lines)):
            if needle in lines[i]:
                return i + 1, lines[i]
        return None, None

    # ---- F1: MASS_ITEMS retypes named constants -------------------------------
    i0 = pd_src.index("MASS_ITEMS = [")
    i1 = pd_src.index("\n]", i0)
    block = pd_src[i0:i1]
    retyped = []
    for const, literal, item in (("WING_STRUCT_MASS", "5.10", "wing structure"),
                                 ("FUEL_MASS", "4.60", "fuel (mission)"),
                                 ("ENG_MASS", "3.00", "engine + ignition")):
        row = [l for l in block.splitlines() if item in l]
        row = row[0] if row else ""
        uses_const = const in row
        has_literal = literal in row
        cline, _ = line_of(pd_lines, const + " = ")
        mi0, _ = line_of(pd_lines, "MASS_ITEMS = [")
        rline, _ = line_of(pd_lines, item, mi0)
        if has_literal and not uses_const:
            retyped.append((const, cline, literal, rline, row.strip()))

    check("F1", "MASS_ITEMS retypes constants the same file already defines",
          not retyped,
          "constants defined AND referenced in MASS_ITEMS", 3 - len(retyped),
          "constants defined but RETYPED as a literal", len(retyped),
          "fischer26m_pd.py MASS_ITEMS",
          note="\n".join(
              [f"{c} defined line {cl}, retyped as {lit} in MASS_ITEMS line {rl}"
               for c, cl, lit, rl, _ in retyped]
              + (["CONSEQUENCE: sd.W_MASS_FRAC reads pd.WING_STRUCT_MASS, but the",
                  "weight statement, the CG envelope and MTOW read the LITERAL.",
                  "Fix F-08 applied to the constant alone changes the inertia relief",
                  "and NOTHING about the mass statement. F-08 and F-18 must edit the",
                  "MASS_ITEMS row in the same commit."] if retyped else
                 ["MASS_ITEMS now REFERENCES every one of these constants, so the",
                  "weight statement, the CG envelope, MTOW and sd.W_MASS_FRAC all",
                  "move together. The finding is CLOSED; this is its regression",
                  "test, and it is worth keeping precisely because the row and the",
                  "constant are 300 lines apart and nothing but this check ties",
                  "them."])))

    # ---- F2: 'and spar root' occurs twice, one of them correct ---------------
    fat_l, _ = line_of(sd_lines, "g-class cycle per sortie into the same shoe fitting")
    req_l, _ = line_of(sd_lines, "fatigue coupon programme for the shoe fitting")
    split = False
    if fat_l:
        split = "root" not in sd_lines[fat_l - 1] and "root" in sd_lines[fat_l]
    check("F2", "F-23's phrase appears twice and is split across a line break",
          not (split and req_l),
          "fatigue paragraph to strike (line)", fat_l,
          "requirements list to PRESERVE (line)", req_l,
          "fischer26m_sd.py",
          note=("""The phrase 'shoe fitting and spar root' is split across a newline in the
                  paragraph F-23 corrects, so no single-line edit and no naive
                  sed s/and spar root// will match it. The SAME phrase at the second
                  line is a correct fatigue-coupon requirement and must NOT be
                  touched. Edit the paragraph by line number only."""
                if (split and req_l) else """The paragraph F-23 corrects is GONE from layer 2, so the split-phrase trap
                  is no longer live and there is nothing left to apply. The
                  fatigue-coupon requirement that shares the phrase is still present
                  and must stay; this check is now what protects it, because it fails
                  if the paragraph comes back beside it."""))

    # ── F3 — the trap that guarded fix F-18, and why it is retired.
    #
    # F-18 introduced pd.ETA_PROP so the propeller efficiency stopped being a
    # literal every downstream module had to copy. This check existed to warn
    # that a mechanical `s/0.72/ETA_PROP/` would ALSO rename the wing
    # leading-edge datum X_LE_ROOT_BASE = 0.720, from which every CG number in
    # layer 1 is computed. The warning was correct and the edit has been made:
    # pd publishes ETA_PROP (check A5), and the only 0.72 left that is NOT the
    # datum is a comment naming layer 1's superseded figure.
    # AS WRITTEN THIS CHECK COULD NEVER PASS. `agree = not other_072` demands
    # that NO non-eta 0.72 exists in the file, and X_LE_ROOT_BASE = 0.720 is a
    # permanent geometric fact. It scored an unavoidable condition as a live
    # contradiction for the whole of the release. What is asserted now is what
    # the trap was actually for: that the edit is DONE, so there is no pending
    # global replace for the collision to corrupt.
    eta_sites, other_072 = [], []
    for i, l in enumerate(pd_lines, 1):
        if "0.72" not in l:
            continue
        if l.lstrip().startswith("#") or "ASSUMED" in l:
            other_072.append((i, "comment", l.strip()))
        elif "=" in l.split("0.72")[0] and "X_LE_ROOT" in l:
            other_072.append((i, "WING LE DATUM", l.strip()))
        elif l.strip().startswith('("') or '"' in l.split("0.72")[0]:
            other_072.append((i, "string", l.strip()))
        elif re.match(r"^ETA_PROP", l):
            other_072.append((i, "the constant", l.strip()))
        else:
            eta_sites.append(i)
    has_eta = any(re.match(r"^ETA_PROP\s*=", t) for t in pd_lines)
    collisions = [o for o in other_072 if o[1] == "WING LE DATUM"]
    check("F3", "F-18 is applied, so its literal collision cannot be triggered",
          has_eta and not eta_sites,
          "pd.ETA_PROP defined (the edit F-18 asked for)", has_eta,
          "bare 0.72 sites still needing the edit", len(eta_sites),
          "fischer26m_pd.py ETA_PROP",
          note="\n".join(
              ["%-14s line %4d: %s" % (kind, i, t[:64])
               for i, kind, t in other_072]
              + (["THE TRAP, RECORDED: a global replace of 0.72 renames the wing",
                  "leading-edge datum to a propeller constant, and every CG number",
                  "in layer 1 is computed from it. %d such site(s) remain and always"
                  % len(collisions),
                  "will — that is geometry, not a defect, and this check used to",
                  "score it as a live contradiction for the whole release. The edit",
                  "is DONE: pd.ETA_PROP is the propeller efficiency and",
                  "pd.ETA_PROP_L1 keeps layer 1's superseded figure beside it, so",
                  "nothing is pending that could hit the datum. RETIRED as a trap;",
                  "kept as the regression test that F-18 stays applied."] if has_eta else
                 ["F-18 IS NOT APPLIED. Edit by line number, never globally:",
                  "the %d site(s) above are not the constant being introduced."
                  % len(collisions)])))

    # ---- F4: the three late modules are truncated ---------------------------
    trunc = []
    for tag in ("lam", "mfg", "mass"):
        fp = os.path.join(HERE, "fischer26m_%s.py" % tag)
        if not os.path.exists(fp):
            continue
        src = open(fp, encoding="utf-8").read()
        has_main = "\ndef main(" in src
        has_self = "\ndef selfcheck(" in src
        has_entry = "__main__" in src
        if not (has_main and has_entry):
            trunc.append((tag, has_main, has_self, has_entry,
                          len([l for l in src.splitlines()
                               if l.startswith("def ")])))
    # ---- F5: every module has a page generator --------------------------------
    tags = layer3_tags()
    missing = [t for t in tags
               if not os.path.exists(os.path.join(HERE, "gen_26m_%s_page.py" % t))]
    check("F5", "every layer-3 module has a page generator",
          not missing,
          "layer-3 modules", len(tags),
          "without a page generator", len(missing),
          "gen_26m_<tag>_page.py",
          note="\n".join(["missing: " + t for t in missing])
               + ("""
          LAYER3-SPEC names the page generator as a deliverable alongside the module,
          and every layer-3 module has one. fischer26m_mass.py carries the closure
          package the whole statement now depends on, and it had no route to out/ at
          all for most of this release (F-32); gen_26m_mass_page.py exists now. This
          check is the regression test on the rule, and it DISCOVERS its subjects by
          glob — a module that lands tomorrow is covered without an edit here."""
                  if not missing else """
          LAYER3-SPEC names the page generator as a deliverable alongside the module.
          A module with no route to out/ cannot publish, however well it runs."""))

    check("F4", "late modules exit 0 but are truncated — a returncode gate cannot see it",
          not trunc,
          "late modules present", 3,
          "present but with no main()/__main__", len(trunc),
          "fischer26m_{lam,mfg,mass}.py",
          note="\n".join(
              [f"{t}: main()={m} selfcheck()={s} __main__={e}, {n} defs, none invoked"
               for t, m, s, e, n in trunc]
              + ([
                  "All three late modules are now COMPLETE and print a report.",
                  "This check passed only after they were finished. For most of this",
                  "audit all three were truncated and exited 0 printing NOTHING, and",
                  "`python3 fischer26m_*.py && echo OK` passed on all thirteen files.",
                  "lam and mfg acquired a selfcheck() BEFORE they acquired a main()",
                  "to call it from -- an unexecuted self-check, the exact shape of a",
                  "test that cannot fail. The gate that could not see that is still",
                  "not fixed: see F-00. Keep this check; it is the regression test."]
                 if not trunc else
                 ["`python3 fischer26m_*.py && echo OK` passes on all thirteen files",
                  "today. Add a build gate that asserts NON-EMPTY stdout before any",
                  "fix in this audit is applied."])))


def main():
    print(__doc__)
    group_a()
    group_b()
    group_c()
    group_d()
    group_f()
    determinism()
    hdr("SUMMARY")
    live = [r for r in RESULTS if not r[2]]
    print(f"  checks run                {len(RESULTS)}")
    print(f"  contradictions LIVE       {len(live)}")
    print(f"  agreements / clean        {len(RESULTS)-len(live)}")
    print()
    for cid, title, ok in RESULTS:
        print(f"    {'PASS' if ok else 'FAIL'}  {cid:<7} {title}")
    print()
    print("  A FAIL here is a finding, not a crash. See 26M-CROSS-AUDIT.md for the")
    print("  adjudication of each and the numbered fix list.")


if __name__ == "__main__":
    main()
