#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
 TEST 26E — regression suite for the Fischer 26E design package
 Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

 WHAT THIS IS
   A pure-stdlib `unittest` suite that would have caught the defects this
   package has ACTUALLY suffered, listed in `Fischer26E - Completion Status.md` and in
   the two external reviews. Every test below exists because something real
   went wrong, not because it was easy to write:

     TestSourceHygiene.test_no_duplicated_constant_literals
         "Copying a literal from another file is the single defect this
          package was built to eliminate" (LAYER3-SPEC rule 2).
     TestSourceHygiene.test_no_literal_shadows_an_upstream_constant
         The payload did not fit, because a recess depth was asserted in one
          file and derived in another.
     TestSourceHygiene.test_no_double_binding_at_module_scope
         A module-scope name set once and silently re-bound later, so the
          comment on the first binding describes a value nothing uses.
     TestOutputSanity.test_no_nonfinite_in_module_output
         A build that "printed OK" while its output was broken.
     TestPages.test_generator_output_stays_inside_the_package
         Two generators resolve their output to `../../out`, outside the
          package, where it silently is not written.
     TestDeterminism
         Every number in this package is supposed to be re-derivable by
          running the code. If a run is not reproducible, it is not a proof.
     TestProvableClaims.test_frozen_design_claims_declare_themselves
         `python3 provable_claims.py --check` reported 200/200 VERIFIED for
          weeks while the aircraft was re-baselined underneath it, because
          claims like `calc=lambda: 8.0 / 37.0` recompute a literal and
          therefore cannot fail. Frozen design numbers must now say so.

   A test in here that FAILS is doing its job. Do not weaken it: fix the
   module, or record the finding. Every failure message names the file, the
   line and the authority the value should have come from.

 WHAT THIS IS NOT
   It is not an engineering review. It checks that the package is internally
   consistent and reproducible; it cannot check that the aerodynamics is right.

 SPEED
   The suite reuses `build_all.py`'s captured module output (`out/build/` and
   `out/build_manifest.json`) whenever that build is newer than the sources, so
   the slow modules are not re-run. On a cold tree it runs them itself.

     python3 test_26e.py                 # everything, including determinism
     python3 test_26e.py --fast          # skip re-running modules slower than
                                         # FAST_BUDGET_S; the skips are REPORTED,
                                         # never silently dropped
     python3 build_all.py && python3 test_26e.py --fast     # the usual loop

 Pure stdlib. Deterministic.
═══════════════════════════════════════════════════════════════════════════════
"""

import ast
import concurrent.futures
import glob
import hashlib
import importlib
import json
import math
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

OUT_DIR = os.path.join(HERE, "out")
BUILD_DIR = os.path.join(OUT_DIR, "build")
MANIFEST = os.path.join(OUT_DIR, "build_manifest.json")

FAST = os.environ.get("FISCHER_FAST") == "1" or "--fast" in sys.argv
FAST_BUDGET_S = 5.0
WORKERS = max(1, min(4, (os.cpu_count() or 2)))


# ═══════════════════════════════════════════════════ discovery (never a list)

def module_paths():
    return sorted(glob.glob(os.path.join(HERE, "fischer26e_*.py")))


def generator_paths():
    return sorted(glob.glob(os.path.join(HERE, "gen_26e_*.py")))


def tag_of(path):
    b = os.path.basename(path)
    if b.startswith("fischer26e_"):
        return b[len("fischer26e_"):-len(".py")]
    b = b[len("gen_26e_"):-len(".py")]
    return b[:-len("_page")] if b.endswith("_page") else b


TAGS = [tag_of(p) for p in module_paths()]
PATH_OF = {tag_of(p): p for p in module_paths()}


def _env():
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def run_module(tag):
    """Run one module in a fresh interpreter. Returns (rc, stdout bytes, stderr)."""
    p = subprocess.run([sys.executable, PATH_OF[tag]], cwd=HERE, env=_env(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=900)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")


# ═════════════════════════════════════════════ build manifest / output cache

def load_manifest():
    """The build manifest, but only if it is newer than every source it covers."""
    if not os.path.exists(MANIFEST):
        return None
    try:
        man = json.load(open(MANIFEST, encoding="utf-8"))
    except (ValueError, OSError):
        return None
    if set(man.get("modules", {})) != set(TAGS):
        return None                     # a module landed or left since the build
    for tag, rec in man["modules"].items():
        if os.path.getmtime(PATH_OF[tag]) > rec.get("source_mtime", 0) + 1e-6:
            return None                 # stale: source edited after the build
    return man


MANIFEST_DATA = load_manifest()
_OUTPUT_CACHE = {}
_MEASURED = {}          # tag -> seconds, for runs this suite performed itself


def module_output(tag):
    """Captured stdout for a module: from the build if fresh, else run it now."""
    if tag in _OUTPUT_CACHE:
        return _OUTPUT_CACHE[tag]
    if MANIFEST_DATA:
        rec = MANIFEST_DATA["modules"][tag]
        path = os.path.join(HERE, rec["stdout"])
        if os.path.exists(path):
            data = open(path, "rb").read()
            if hashlib.sha256(data).hexdigest() == rec["sha256"]:
                _OUTPUT_CACHE[tag] = data
                return data
    import time
    t0 = time.time()
    _, out, _ = run_module(tag)
    _MEASURED[tag] = time.time() - t0
    _OUTPUT_CACHE[tag] = out
    return out


def recorded_seconds(tag):
    """Best known runtime: the build's record, else this suite's own timing.

    Returns None only when the module has never been run in this process and
    there is no manifest — the caller must then run it rather than guess, so
    that --fast can never skip a module by accident.
    """
    if MANIFEST_DATA:
        return MANIFEST_DATA["modules"][tag].get("seconds", 0.0)
    return _MEASURED.get(tag)


def import_module(tag):
    return importlib.import_module("fischer26e_" + tag)


def parse(path):
    return ast.parse(open(path, encoding="utf-8").read(), filename=path)


# ═══════════════════════════════════════════════════════════ shared analysis

def imported_tags(tree):
    """Which sibling modules does this file import? Its 'authority scope'."""
    out = set()
    for n in ast.walk(tree):
        names = ([a.name for a in n.names] if isinstance(n, ast.Import)
                 else [n.module] if isinstance(n, ast.ImportFrom) and n.module
                 else [])
        for x in names:
            root = x.split(".")[0]
            if root.startswith("fischer26e_"):
                out.add(root[len("fischer26e_"):])
    return out


def exported_constants():
    """{tag: {NAME: float}} for every module that imports cleanly."""
    consts = {}
    for tag in TAGS:
        try:
            m = import_module(tag)
        except Exception:
            continue
        consts[tag] = {k: float(v) for k, v in vars(m).items()
                       if k.isupper() and isinstance(v, float)
                       and math.isfinite(v)}
    return consts


# Numbers so common in engineering code that a value collision proves nothing:
# unit conversions, halves and thirds, round percentages, round gauges.
UBIQUITOUS = {
    0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 15.0,
    16.0, 20.0, 24.0, 25.0, 30.0, 36.0, 40.0, 45.0, 50.0, 60.0, 90.0, 100.0,
    180.0, 200.0, 360.0, 500.0, 1000.0, 10000.0, 1e5, 1e6,
    0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.1, 0.12, 0.15, 0.2, 0.25, 0.3,
    0.33, 0.35, 0.4, 0.45, 0.5, 0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 0.95, 0.99,
    1.1, 1.2, 1.25, 1.3, 1.4, 1.5, 1.6, 1.8, 2.5, 3.5,
    0.001, 0.002, 0.005, 0.0001, 0.0005, 1e-5, 1e-6, 1e-9, 1e-12,
}

# A literal must repeat at least this many times in one file before a value
# collision is reported. Below it, a shared dimension is more likely to be a
# coincidence than a copy; above it, it is a maintenance hazard whatever it is.
REPEAT_THRESHOLD = 5


def float_literals(tree):
    """{value: [line, ...]} for float literals in EXPRESSION position.

    Numbers typed inside plain strings and comments are prose — including the
    UPSTREAM FINDING sections, which quote the very literals this suite hunts —
    so they are not counted. A number inside an f-string's `{...}` IS an
    expression and IS counted; that is where `gen_26e_sd_page.py` types −0.0344.
    """
    hits = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, float):
            hits.setdefault(round(n.value, 12), []).append(n.lineno)
    return hits


# ═══════════════════════════════════════════════════════════════════ TESTS

class TestPackageStructure(unittest.TestCase):

    def test_modules_are_discovered_by_glob(self):
        self.assertIn("pd", TAGS, "layer 1 missing")
        self.assertIn("sd", TAGS, "layer 2 missing")
        self.assertGreaterEqual(len(TAGS), 3, "no layer-3 modules found")

    def test_every_module_parses(self):
        bad = []
        for p in module_paths() + generator_paths():
            try:
                parse(p)
            except SyntaxError as e:
                bad.append("%s:%s %s" % (os.path.basename(p), e.lineno, e.msg))
        self.assertFalse(bad, "files do not parse:\n  " + "\n  ".join(bad))

    def test_every_module_imports_cleanly(self):
        bad = []
        for tag in TAGS:
            try:
                import_module(tag)
            except Exception as e:
                bad.append("fischer26e_%s: %s: %s" % (tag, type(e).__name__, e))
        self.assertFalse(bad, "modules fail on import:\n  " + "\n  ".join(bad))

    def test_no_module_redefines_layer1_constants_by_assignment(self):
        """Rule 2: import a number, never restate it. Checked by name, not value."""
        pd_names = {k for k, v in vars(import_module("pd")).items()
                    if k.isupper() and isinstance(v, (int, float))}
        offenders = []
        for tag in TAGS:
            if tag == "pd":
                continue
            tree = parse(PATH_OF[tag])
            if "pd" not in imported_tags(tree):
                continue
            for node in tree.body:
                targets = (node.targets if isinstance(node, ast.Assign)
                           else [node.target] if isinstance(node, ast.AnnAssign)
                           else [])
                for t in targets:
                    if not isinstance(t, ast.Name) or t.id not in pd_names:
                        continue
                    # Re-exporting by reference (X = pd.X) is fine; a literal is not.
                    src = ast.dump(node.value)
                    if "Attribute" not in src and "Constant" in src \
                            and not isinstance(node.value, ast.Name):
                        offenders.append("fischer26e_%s.py:%d re-states %s as a "
                                         "literal instead of importing pd.%s"
                                         % (tag, node.lineno, t.id, t.id))
        self.assertFalse(offenders, "\n  " + "\n  ".join(offenders))


class TestSourceHygiene(unittest.TestCase):
    """The defect class the package was built to eliminate: copied numbers."""

    def test_no_duplicated_constant_literals(self):
        consts = exported_constants()
        findings = []
        for path in module_paths() + generator_paths():
            base = os.path.basename(path)
            try:
                tree = parse(path)
            except SyntaxError:
                continue                      # reported by test_every_module_parses
            self_tag = tag_of(path) if base.startswith("fischer26e_") else None
            scope = imported_tags(tree) | ({self_tag} if self_tag else set())
            for value, lines in sorted(float_literals(tree).items()):
                if abs(value) in UBIQUITOUS or abs(value) < 1e-12:
                    continue
                if len(lines) < REPEAT_THRESHOLD:
                    continue
                owners = ["%s.%s" % (t, k)
                          for t in sorted(scope)
                          for k, v in sorted(consts.get(t, {}).items())
                          if v == value]
                if owners:
                    findings.append(
                        "%s types %r at %d sites (lines %s) — %s already "
                        "exports that value as %s"
                        % (base, value, len(lines),
                           ", ".join(str(l) for l in sorted(set(lines))[:8]),
                           owners[0].split(".")[0], " / ".join(owners[:4])))
        self.assertFalse(findings, (
            "\n\nA decimal literal is repeated where a named constant already "
            "holds the same value.\nLAYER3-SPEC rule 2: import the number, do "
            "not copy it. Reported at >= %d\nrepeats in one file, so these are "
            "copies, not coincidences.\n\n  " % REPEAT_THRESHOLD)
            + "\n  ".join(findings) + "\n")

    def test_no_literal_shadows_an_upstream_constant(self):
        """
        `depth = 0.18` in one file while `pd.RECESS_DEPTH` derives 0.102 in
        another is worse than a copy: the two numbers disagree, and nothing in
        either file says so. Matched on NAME (a local whose name is the tail of
        an exported constant's name) and flagged when the VALUES differ.
        """
        consts = exported_constants()
        findings = []
        for path in module_paths() + generator_paths():
            base = os.path.basename(path)
            try:
                tree = parse(path)
            except SyntaxError:
                continue
            self_tag = tag_of(path) if base.startswith("fischer26e_") else None
            scope = imported_tags(tree) | ({self_tag} if self_tag else set())
            for n in ast.walk(tree):
                if not (isinstance(n, ast.Assign) and len(n.targets) == 1
                        and isinstance(n.targets[0], ast.Name)
                        and isinstance(n.value, ast.Constant)
                        and isinstance(n.value.value, float)):
                    continue
                name, value = n.targets[0].id, n.value.value
                # Single letters and bare initialisers carry no meaning.
                if name.isupper() or len(name) < 4 or value in (0.0, 1.0):
                    continue
                for t in sorted(scope):
                    for k, v in sorted(consts.get(t, {}).items()):
                        parts = k.split("_")
                        same_name = (k == name.upper()
                                     or (len(parts) > 1 and parts[-1] == name.upper()))
                        if same_name and abs(v - value) > 1e-9:
                            findings.append(
                                "%s:%d  `%s = %g` contradicts %s.%s = %g "
                                "(difference %g) — the value is DERIVED upstream "
                                "and asserted here"
                                % (base, n.lineno, name, value, t, k, v,
                                   abs(v - value)))
        self.assertFalse(findings, "\n\n  " + "\n  ".join(findings) + "\n")

    def test_no_double_binding_at_module_scope(self):
        """
        A module-scope name bound twice to two different numbers. The first
        binding's comment then documents a value the module never uses.
        Both bindings must resolve to a number for this to fire, so staged
        initialisation (`x = None` then computed) is not reported.
        """
        findings = []
        for path in module_paths() + generator_paths():
            base = os.path.basename(path)
            try:
                tree = parse(path)
            except SyntaxError:
                continue
            env, first = {}, {}

            def resolve(node):
                """Fold a module-scope expression to a number, or return None."""
                if isinstance(node, ast.Constant):
                    return float(node.value) if isinstance(node.value, (int, float)) \
                        and not isinstance(node.value, bool) else None
                if isinstance(node, ast.Name):
                    return env.get(node.id)
                if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
                    v = resolve(node.operand)
                    return None if v is None else -v
                if isinstance(node, ast.BinOp):
                    a, b = resolve(node.left), resolve(node.right)
                    if a is None or b is None:
                        return None
                    try:
                        for op, fn in ((ast.Add, lambda: a + b),
                                       (ast.Sub, lambda: a - b),
                                       (ast.Mult, lambda: a * b),
                                       (ast.Div, lambda: a / b),
                                       (ast.Pow, lambda: a ** b)):
                            if isinstance(node.op, op):
                                return fn()
                    except (ZeroDivisionError, OverflowError, ValueError):
                        return None
                return None

            for node in tree.body:
                if not isinstance(node, ast.Assign):
                    continue
                pairs = []
                if len(node.targets) == 1 and isinstance(node.targets[0], ast.Tuple) \
                        and isinstance(node.value, ast.Tuple) \
                        and len(node.targets[0].elts) == len(node.value.elts):
                    pairs = list(zip(node.targets[0].elts, node.value.elts))
                else:
                    pairs = [(t, node.value) for t in node.targets
                             if isinstance(t, ast.Name)]
                for tgt, val in pairs:
                    if not isinstance(tgt, ast.Name):
                        continue
                    v = resolve(val)
                    prev = env.get(tgt.id)
                    if (tgt.id in first and prev is not None and v is not None
                            and abs(prev - v) > 1e-12):
                        findings.append(
                            "%s: `%s` is bound to %g at line %d and silently "
                            "re-bound to %g at line %d — the module uses %g, and "
                            "the comment on line %d describes the other one"
                            % (base, tgt.id, prev, first[tgt.id], v, node.lineno,
                               v, first[tgt.id]))
                    if v is not None:
                        env[tgt.id] = v
                        first.setdefault(tgt.id, node.lineno)
        self.assertFalse(findings, "\n\n  " + "\n  ".join(findings) + "\n")


class TestCrossModuleConsistency(unittest.TestCase):
    """MTOW is MTOW. Wherever two modules state the same quantity, it is equal."""

    # canonical quantity -> the names modules use for it
    QUANTITIES = {
        "MTOW":            ["MTOW"],
        "wing area":       ["S_REF", "S"],
        "span":            ["B_SPAN", "B"],
        "MAC":             ["MAC"],
        "C_L,max":         ["CLMAX"],
        "CG forward limit": ["CG_FWD"],
        "CG aft limit":    ["CG_AFT"],
        "n limit +":       ["N_LIMIT_POS"],
        "n limit -":       ["N_LIMIT_NEG"],
        "V_D":             ["V_D"],
        "V_cruise":        ["V_CRUISE"],
        "V_cmax":          ["V_CMAX"],
        "ultimate factor": ["SF_ULT"],
        "g0":              ["G0"],
        "rho sea level":   ["RHO_SL"],
    }

    def test_shared_quantities_agree_everywhere(self):
        mods = {}
        for tag in TAGS:
            try:
                mods[tag] = import_module(tag)
            except Exception:
                continue
        findings = []
        for quantity, names in sorted(self.QUANTITIES.items()):
            seen = {}
            for tag, m in sorted(mods.items()):
                for n in names:
                    v = getattr(m, n, None)
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        seen["%s.%s" % (tag, n)] = float(v)
            if len(seen) < 2:
                continue
            values = sorted(set(round(v, 9) for v in seen.values()))
            if len(values) > 1:
                findings.append("%s disagrees across modules: %s"
                                % (quantity, ", ".join("%s = %.10g" % kv
                                                       for kv in sorted(seen.items()))))
        self.assertFalse(findings, "\n\n  " + "\n  ".join(findings) + "\n")

    def test_at_least_one_quantity_is_actually_shared(self):
        """Guard against the test above passing because it compared nothing."""
        mods = []
        for tag in TAGS:
            try:
                mods.append(import_module(tag))
            except Exception:
                pass
        holders = [m for m in mods if isinstance(getattr(m, "MTOW", None), float)]
        self.assertGreaterEqual(len(holders), 3,
                                "fewer than 3 modules state MTOW — the "
                                "consistency test is not testing anything")


class TestSelfChecks(unittest.TestCase):
    """House rule 9: every module asserts its own internal consistency."""

    def test_layer3_modules_define_selfcheck(self):
        # pd and sd predate rule 9; every layer-3 module is bound by it.
        missing = []
        for tag in TAGS:
            if tag in ("pd", "sd"):
                continue
            if not hasattr(import_module(tag), "selfcheck"):
                missing.append("fischer26e_%s.py has no selfcheck()" % tag)
        self.assertFalse(missing, "\n  " + "\n  ".join(missing))

    def test_selfcheck_is_called_from_main(self):
        offenders = []
        for tag in TAGS:
            tree = parse(PATH_OF[tag])
            defined = any(isinstance(n, ast.FunctionDef) and n.name == "selfcheck"
                          for n in tree.body)
            if not defined:
                continue
            called = any(
                isinstance(x, ast.Call) and isinstance(x.func, ast.Name)
                and x.func.id == "selfcheck"
                for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "main"
                for x in ast.walk(n))
            if not called:
                offenders.append("fischer26e_%s.py defines selfcheck() but "
                                 "main() never calls it" % tag)
        self.assertFalse(offenders, "\n  " + "\n  ".join(offenders))


def _make_selfcheck_test(tag):
    def test(self):
        m = import_module(tag)
        fn = getattr(m, "selfcheck", None)
        if fn is None:
            self.skipTest("fischer26e_%s.py defines no selfcheck()" % tag)
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn()                      # an assert inside must propagate
    test.__name__ = "test_selfcheck_" + tag
    test.__doc__ = "fischer26e_%s.selfcheck() runs and passes" % tag
    return test


for _t in TAGS:
    setattr(TestSelfChecks, "test_selfcheck_" + _t, _make_selfcheck_test(_t))


class TestPhysicalSanity(unittest.TestCase):
    """Cheap invariants over every module's exported constants and output."""

    EFFICIENCY = re.compile(r"^(ETA|EFF)(_|$)|_(ETA|EFF|EFFICIENCY)$")
    # ETA_TAIL* is the tail's dynamic-pressure ratio q_t/q, not an efficiency: in a
    # pusher's slipstream it exceeds 1 (dyn, A-39). Exempted by name, not by value.
    NOT_EFFICIENCY = re.compile(r"^ETA_TAIL")
    MASSY = re.compile(r"^(M|MASS|W)_|_(MASS|KG)$")
    # A DELTA is a difference between two masses and a STRETCH is an increment that
    # is zero when nothing is stretched; neither is a mass (re-baseline 2: at
    # convergence these legitimately go to zero or change sign).
    NOT_MASS = re.compile(r"DELTA|STRETCH")

    def test_efficiencies_are_in_the_unit_interval(self):
        bad = []
        for tag in TAGS:
            try:
                m = import_module(tag)
            except Exception:
                continue
            for k, v in sorted(vars(m).items()):
                if not (k.isupper() and isinstance(v, float)):
                    continue
                if self.EFFICIENCY.search(k) and not self.NOT_EFFICIENCY.search(k) \
                        and not (0.0 < v <= 1.0):
                    bad.append("fischer26e_%s.%s = %g is not in (0, 1]" % (tag, k, v))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))

    def test_masses_are_positive(self):
        bad = []
        for tag in TAGS:
            try:
                m = import_module(tag)
            except Exception:
                continue
            for k, v in sorted(vars(m).items()):
                if k.isupper() and isinstance(v, float) and self.MASSY.search(k) \
                        and "FRAC" not in k and not self.NOT_MASS.search(k) and v <= 0.0:
                    bad.append("fischer26e_%s.%s = %g is not positive" % (tag, k, v))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))

    def test_every_exported_constant_is_finite(self):
        bad = []
        for tag in TAGS:
            try:
                m = import_module(tag)
            except Exception:
                continue
            for k, v in sorted(vars(m).items()):
                if k.isupper() and isinstance(v, float) and not math.isfinite(v):
                    bad.append("fischer26e_%s.%s = %r" % (tag, k, v))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))

    def test_mtow_exceeds_pack_and_payload(self):
        pd = import_module("pd")
        mtow = sum(r[1] for r in pd.MASS_ITEMS)
        self.assertGreater(mtow, pd.PACK_MASS + pd.PAYLOAD_SET_MASS)
        self.assertTrue(math.isfinite(mtow))
        for tag in TAGS:
            try:
                m = import_module(tag)
            except Exception:
                continue
            stated = getattr(m, "MTOW", None)
            if isinstance(stated, float):
                self.assertAlmostEqual(
                    stated, mtow, places=6,
                    msg="fischer26e_%s.MTOW = %g but layer 1's mass items sum "
                        "to %g" % (tag, stated, mtow))


class TestOutputSanity(unittest.TestCase):
    """No NaN, no inf, no traceback in anything a module prints."""

    NONFINITE = (
        re.compile(r"(?<![A-Za-z0-9_.])nan(?![A-Za-z0-9_])", re.I),
        re.compile(r"(?<![A-Za-z0-9_.])[-+]?inf(?:inity)?(?![A-Za-z0-9_])", re.I),
    )
    # `k -> inf` states a mathematical limit; `V_inf` names the freestream.
    LIMIT = re.compile(r"(?:->|-&gt;|→|\bto)\s*[-+]?$", re.I)

    @classmethod
    def hits(cls, text):
        """One finding per (line, token); the whole offending line as context."""
        lines = text.splitlines()
        found, seen = [], set()
        for rx in cls.NONFINITE:
            for m in rx.finditer(text):
                if cls.LIMIT.search(text[max(0, m.start() - 10):m.start()]):
                    continue
                lineno = text[:m.start()].count("\n") + 1
                key = (lineno, m.group(0).lower())
                if key in seen:
                    continue
                seen.add(key)
                found.append((lineno, m.group(0),
                              lines[lineno - 1].strip() if lineno <= len(lines) else ""))
        return sorted(found)

    def test_no_nonfinite_in_module_output(self):
        findings = []
        for tag in TAGS:
            text = module_output(tag).decode("utf-8", "replace")
            for line, tok, ctx in self.hits(text)[:3]:
                findings.append("fischer26e_%s.py output line %d prints %r: %s"
                                % (tag, line, tok, ctx[:70]))
        self.assertFalse(findings, "\n\n  " + "\n  ".join(findings) + "\n")

    def test_no_traceback_in_module_output(self):
        findings = []
        for tag in TAGS:
            text = module_output(tag).decode("utf-8", "replace")
            if "Traceback (most recent call last)" in text:
                findings.append("fischer26e_%s.py printed a traceback" % tag)
        self.assertFalse(findings, "\n  " + "\n  ".join(findings))

    def test_every_module_prints_a_report(self):
        empty = [t for t in TAGS if not module_output(t).strip()]
        self.assertFalse(empty, "modules that print nothing: %s"
                                % ", ".join("fischer26e_%s.py" % t for t in empty))

    def test_every_module_exits_zero(self):
        if MANIFEST_DATA:
            bad = ["fischer26e_%s.py: %s" % (t, r["status"])
                   for t, r in sorted(MANIFEST_DATA["modules"].items())
                   if r["status"] != "OK"]
            self.assertFalse(bad, "the last build recorded failures:\n  "
                                  + "\n  ".join(bad))
            return
        bad = []
        for tag in TAGS:
            rc, _, err = run_module(tag)
            if rc != 0:
                bad.append("fischer26e_%s.py exit %d: %s"
                           % (tag, rc, err.strip().splitlines()[-1:] or ""))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))


class TestPages(unittest.TestCase):
    """The generated pages are the published artefact. They must be clean."""

    FRONTMATTER_KEYS = {"id", "title", "cluster", "source", "status"}
    PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_.\[\]'\"()]*(?::[^{}]*)?\}")

    def page_for(self, tag):
        return os.path.join(OUT_DIR, "Fischer26E - Chapter %s.md" % tag.upper())

    def generator_tags(self):
        return sorted(set(tag_of(g) for g in generator_paths()))

    def test_generator_output_stays_inside_the_package(self):
        """
        `gen_26e_pd_page.py` and `gen_26e_sd_page.py` resolve OUT to
        `<here>/../../out`, outside the package, where it does not exist.
        build_all.py works around it by rebinding OUT in a shim; this test is
        the permanent record of the bug and will pass the day it is fixed.
        """
        escaping = []
        for g in generator_paths():
            src = open(g, encoding="utf-8").read()
            tree = ast.parse(src)
            for node in tree.body:
                if not (isinstance(node, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id in
                                ("OUT", "OUTDIR", "OUT_DIR") for t in node.targets)):
                    continue
                seg = ast.get_source_segment(src, node.value) or ""
                if ".." in seg:
                    escaping.append("%s:%d resolves %s outside the package: %s"
                                    % (os.path.basename(g), node.lineno,
                                       node.targets[0].id,
                                       " ".join(seg.split())[:80]))
        self.assertFalse(escaping, "\n\n  " + "\n  ".join(escaping) + "\n")

    def test_every_generator_produced_a_page(self):
        missing = [t for t in self.generator_tags()
                   if not os.path.exists(self.page_for(t))]
        self.assertFalse(missing, "no page in out/ for: %s — run build_all.py"
                                  % ", ".join(missing))

    def test_pages_have_the_house_frontmatter(self):
        bad = []
        for tag in self.generator_tags():
            p = self.page_for(tag)
            if not os.path.exists(p):
                continue
            head = "\n".join(open(p, encoding="utf-8").read().splitlines()[:40])
            m = re.search(r"```yaml\n(.*?)\n```", head, re.S)
            if not m:
                bad.append("%s has no ```yaml frontmatter block" % os.path.basename(p))
                continue
            keys = set(re.findall(r"^([a-z_]+):", m.group(1), re.M))
            if self.FRONTMATTER_KEYS - keys:
                bad.append("%s frontmatter is missing %s"
                           % (os.path.basename(p),
                              ", ".join(sorted(self.FRONTMATTER_KEYS - keys))))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))

    def test_pages_have_no_unformatted_placeholder(self):
        bad = []
        for tag in self.generator_tags():
            p = self.page_for(tag)
            if not os.path.exists(p):
                continue
            body = open(p, encoding="utf-8").read()
            m = self.PLACEHOLDER.search(body)
            if m:
                bad.append("%s line %d still contains %r — an f-string that was "
                           "not interpolated" % (os.path.basename(p),
                                                 body[:m.start()].count("\n") + 1,
                                                 m.group(0)[:40]))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))

    def test_pages_have_no_nonfinite_numbers(self):
        bad = []
        for tag in self.generator_tags():
            p = self.page_for(tag)
            if not os.path.exists(p):
                continue
            body = open(p, encoding="utf-8").read()
            for line, tok, ctx in TestOutputSanity.hits(body)[:2]:
                bad.append("%s line %d prints %r: %s"
                           % (os.path.basename(p), line, tok, ctx[:70]))
        self.assertFalse(bad, "\n\n  " + "\n  ".join(bad) + "\n")

    def test_pages_name_their_source_module(self):
        """A page must say which module generated it, or it is untraceable."""
        bad = []
        for tag in self.generator_tags():
            p = self.page_for(tag)
            if not os.path.exists(p):
                continue
            body = open(p, encoding="utf-8").read()
            if "fischer26e_%s.py" % tag not in body:
                bad.append("%s never names fischer26e_%s.py"
                           % (os.path.basename(p), tag))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))


# Revision 13d. The open-source licence Claude added in error (owner's statement, 2026-11-03) is erased everywhere, including
# here: its name and the licence family's name are stored hex-encoded so that the guard itself does not write them.
ERASED_LICENCE_NAMES = tuple(bytes.fromhex(h).decode() for h in (
    "43432042592d5341", "43432d42592d5341", "437265617469766520436f6d6d6f6e73", "6372656174697665636f6d6d6f6e73",
    "73686172652d616c696b65", "536861726520416c696b65", "53686172652d416c696b65"))


class TestLicence(unittest.TestCase):
    """
    An announcement containing `<!--<script` once blanked the site footer and
    deleted the licence notice with it, and the build printed OK. The ownership
    line is therefore checked, not assumed. The chapter pages have never carried
    it — it lives at package level, so that is where this looks.
    """

    def test_readme_carries_the_licence(self):
        readme = os.path.join(HERE, "Fischer26E - Read Me.md")
        self.assertTrue(os.path.exists(readme), "Fischer26E - Read Me.md is missing")
        body = open(readme, encoding="utf-8").read()
        import owner_line
        self.assertIn(owner_line.OWNER_LINE, body,
                      "Fischer26E - Read Me.md does not carry the inventor / rights-owner line")
        self.assertIn("Fischer Ventures EOOD", body, "Fischer26E - Read Me.md does not name the rights holder")
        for name in ERASED_LICENCE_NAMES:
            self.assertNotIn(name, body, "Fischer26E - Read Me.md carries the erased licence name")

    def test_provable_claims_carries_the_licence(self):
        body = open(os.path.join(HERE, "provable_claims.py"), encoding="utf-8").read()
        self.assertIn("Fischer Ventures EOOD", body)
        for name in ERASED_LICENCE_NAMES:
            self.assertNotIn(name, body)

    def test_no_source_or_generator_carries_the_withdrawn_marking(self):
        """Revisions 12 and 13d: the open-source licence line Claude added in error, and the FSG-A line, appear in no source."""
        bad = []
        for path in module_paths() + generator_paths() + sorted(glob.glob(os.path.join(HERE, "make_26e_*.py"))):
            body = open(path, encoding="utf-8").read()
            if any(n in body for n in ERASED_LICENCE_NAMES) or "Fjärrstridsgrupp" in body:
                bad.append(os.path.basename(path))
        self.assertFalse(bad, "withdrawn marking still in: " + ", ".join(bad))


class TestProvableClaims(unittest.TestCase):
    """The ledger is part of the package: it must verify, not just import."""

    def test_check_exits_zero_with_every_claim_verified(self):
        p = subprocess.run([sys.executable, os.path.join(HERE, "provable_claims.py"),
                            "--check"], cwd=HERE, env=_env(),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0,
                         "provable_claims.py --check failed:\n"
                         + p.stdout.decode("utf-8", "replace")[-2000:])

    def test_claim_ids_are_unique(self):
        import provable_claims
        ids = [c.id for c in provable_claims.CLAIMS]
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        self.assertFalse(dupes, "duplicate claim ids: %s" % ", ".join(dupes))

    # ── the silent-staleness guard ──────────────────────────────────────
    #
    # A claim over the CURRENT aircraft must either read its design inputs live
    # (so it fails when the design moves) or declare, in `snapshot_of`, that it
    # has frozen a number and must be revisited by hand. The failure this
    # catches is not a wrong number — it is a claim that cannot become wrong.
    _LIVE_DESIGN_HOOKS = ("_pd", "_sd")

    # Categories covering the aircraft this package actually designs. Claims
    # about other products (Fischer 26E, Lisa 26, Sten 26) have their own
    # baselines and are out of scope for a 26E re-baseline.
    _M26_CATEGORY_PREFIX = "Fischer 26E"

    _MATH_BUILTINS = frozenset((
        "sqrt", "log", "log10", "exp", "sin", "cos", "tan", "atan", "atan2",
        "asin", "acos", "radians", "degrees", "hypot", "pow",
        "abs", "len", "max", "min", "sum", "round", "sorted", "set", "dict"))

    def _claim_nodes(self):
        """Every Claim(...) call in provable_claims.py, as AST."""
        import ast
        with open(os.path.join(HERE, "provable_claims.py"),
                  encoding="utf-8") as fh:
            src = fh.read()
        out = []
        for node in ast.walk(ast.parse(src)):
            if (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == "Claim"):
                kw = {k.arg: k.value for k in node.keywords}
                out.append((node, kw, src))
        return out

    def test_frozen_design_claims_declare_themselves(self):
        """
        A 26E claim whose calc() calls nothing — no helper, no _pd()/_sd() —
        computes a literal expression. It returns the same answer for any
        aircraft, so `--check` can never notice a re-baseline. That is allowed
        ONLY when the claim says which design number it has frozen, because
        `--snapshots` is then the re-baseline checklist that finds it.

        This is the test that would have caught `calc=lambda: 8.0 / 37.0`
        asserting a 21.6% store fraction on an aircraft whose stores had
        become 27% of a mass that had grown by 11 kg.
        """
        import ast
        undeclared = []
        for node, kw, src in self._claim_nodes():
            cat = ast.literal_eval(kw["category"])
            if not cat.startswith(self._M26_CATEGORY_PREFIX):
                continue
            calc = kw["calc"]
            called = set()
            for n in ast.walk(calc):
                if isinstance(n, ast.Call):
                    f = n.func
                    name = (f.id if isinstance(f, ast.Name)
                            else getattr(f, "attr", None))
                    if name and name not in self._MATH_BUILTINS:
                        called.add(name)
            if called:
                continue            # calls a helper or reads the design live
            declared = (ast.literal_eval(kw["snapshot_of"])
                        if "snapshot_of" in kw else "")
            if not declared.strip():
                undeclared.append(
                    "  provable_claims.py:%d  [%s]\n"
                    "      calc is a literal expression: %s\n"
                    "      It returns the same value for any aircraft, so --check\n"
                    "      cannot see a re-baseline. Either read the input live via\n"
                    "      _pd()/_sd(), or set snapshot_of= to name the frozen number."
                    % (node.lineno, ast.literal_eval(kw["id"]),
                       " ".join(ast.get_source_segment(src, calc).split())))
        self.assertFalse(
            undeclared,
            "Fischer 26E claims that freeze a design number without declaring "
            "it:\n\n" + "\n\n".join(undeclared)
            + "\n\n  See the SNAPSHOT CLAIMS note at the head of "
              "provable_claims.py.\n")

    def test_snapshot_register_is_reachable_from_the_cli(self):
        """
        The register is only useful if a future re-baseline can list it. If
        --snapshots stops working, the checklist is invisible again.
        """
        p = subprocess.run([sys.executable,
                            os.path.join(HERE, "provable_claims.py"),
                            "--snapshots"], cwd=HERE, env=_env(),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0,
                         "provable_claims.py --snapshots failed:\n"
                         + p.stderr.decode("utf-8", "replace")[-2000:])
        body = p.stdout.decode("utf-8", "replace")
        self.assertIn("SNAPSHOT CLAIMS", body)
        import provable_claims
        expect = sum(1 for c in provable_claims.CLAIMS if c.snapshot_of)
        self.assertGreater(expect, 0, "no claim declares snapshot_of — either "
                                      "the register was emptied or the field "
                                      "was renamed")
        self.assertIn("%d of %d claims" % (expect, len(provable_claims.CLAIMS)),
                      body)

    def test_no_claim_is_unfalsifiable(self):
        """
        Three ledger claims once could not fail — one was the literal
        `0.373 - 0.305`. A claim whose tolerance swallows its own value proves
        nothing.
        """
        import provable_claims
        weak = []
        for c in provable_claims.CLAIMS:
            if c.expected != 0 and c.tolerance >= abs(c.expected):
                weak.append("%s: tolerance %g >= |expected| %g"
                            % (c.id, c.tolerance, abs(c.expected)))
        self.assertFalse(weak, "\n  " + "\n  ".join(weak))


class TestDeterminism(unittest.TestCase):
    """
    Every number here is supposed to be re-derivable by running the code. A run
    that is not byte-reproducible is not a proof of anything.

    Run 1 is the build's captured output when `out/build_manifest.json` is newer
    than the sources; otherwise this test produces run 1 itself. Run 2 is always
    fresh. Skips are REPORTED with the module name — never dropped silently.
    """

    def test_every_module_is_byte_reproducible(self):
        # Run 1 for every module first: it is needed anyway, and it is what
        # gives --fast a MEASURED runtime to decide on rather than a guess.
        first = {t: hashlib.sha256(module_output(t)).hexdigest() for t in TAGS}
        slow = [t for t in TAGS
                if FAST and (recorded_seconds(t) or 0.0) > FAST_BUDGET_S]
        candidates = [t for t in TAGS if t not in slow]

        results = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
            for tag, (rc, out, err) in zip(
                    candidates, pool.map(run_module, candidates)):
                results[tag] = (rc, hashlib.sha256(out).hexdigest(), len(out), err)

        findings = []
        for tag in candidates:
            rc, digest, nbytes, err = results[tag]
            if rc != 0:
                findings.append("fischer26e_%s.py exited %d on the second run"
                                % (tag, rc))
            elif digest != first[tag]:
                findings.append("fischer26e_%s.py is NOT reproducible: run 1 "
                                "sha256 %s, run 2 %s (%d bytes)"
                                % (tag, first[tag][:16], digest[:16], nbytes))
        if slow:
            sys.stderr.write(
                "\n  NOTE: --fast skipped the determinism check on %s "
                "(recorded runtime > %.0f s each).\n"
                "        Run without --fast, or run build_all.py first, to "
                "cover them.\n" % (", ".join(sorted(slow)), FAST_BUDGET_S))
        self.assertFalse(findings, "\n\n  " + "\n  ".join(findings) + "\n")

    def test_provable_claims_is_reproducible(self):
        outs = []
        for _ in range(2):
            p = subprocess.run([sys.executable,
                                os.path.join(HERE, "provable_claims.py"), "--json"],
                               cwd=HERE, env=_env(), stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL)
            outs.append(hashlib.sha256(p.stdout).hexdigest())
        self.assertEqual(outs[0], outs[1], "provable_claims.py --json is not "
                                           "byte-reproducible")


# ═══════════════════════════════════════════════════════════ relay-only airframe (rev 6)

class TestRelayOnly(unittest.TestCase):
    """fischer26e_ro: the re-sized relay-only aircraft. Added in revision 6 with the module."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.ro = importlib.import_module("fischer26e_ro")
        cls.pd = importlib.import_module("fischer26e_pd")

    def test_lighter_on_every_tier(self):
        ro, pd = self.ro, self.pd
        for t in ro.TIERS:
            self.assertLess(ro.RELAY[t]["m"], ro.MAPPING[t]["m"], t)
            self.assertLess(ro.RELAY[t]["m"], pd.MTOW, t)

    def test_hold_ladder_is_monotone(self):
        ro = self.ro
        for t in ro.TIERS:
            rows = [r for _, r in ro.LADDER[t] if r is not None]
            self.assertGreaterEqual(len(rows), 3, t)
            for a, b in zip(rows, rows[1:]):
                self.assertLess(a["m"], b["m"], t)
                self.assertLess(a["m_pack"], b["m_pack"], t)

    def test_same_airframe_without_turret_breaks_the_margin(self):
        ro = self.ro
        for t in ro.TIERS:
            s = ro.SAME[t]
            self.assertLess(s["sm"], s["gate"], t)
            self.assertGreater(s["ballast_gate"], 0.0, t)

    def test_pd_state_is_restored(self):
        ro, pd = self.ro, self.pd
        before = dict(pd.__dict__)
        ro.size("A", "relay", hold_h=1.25)
        after = dict(pd.__dict__)
        self.assertEqual(set(before), set(after))
        for k, v in before.items():
            if callable(v):
                self.assertIs(v, after[k], k)
            else:
                self.assertEqual(v, after[k], k)

    def test_relay_only_claims_are_in_the_ledger(self):
        import provable_claims as pc
        ids = [c.id for c in pc.CLAIMS if c.id.startswith("E26_RO_")]
        self.assertGreaterEqual(len(ids), 13)


# ═══════════════════════════════════════════════════════════ avionics bay at cold (rev 7)

class TestAvionicsBay(unittest.TestCase):
    """fischer26e_env section 8a: the insulated, film-heated Jetson + Cube bay. Added in revision 7."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.env = importlib.import_module("fischer26e_env")
        cls.pd = importlib.import_module("fischer26e_pd")

    def test_flight_air_holds_the_binding_floor_with_the_margin(self):
        env = self.env
        self.assertEqual(env.T_BAY_MIN_C, max(f for _n, f in env.BAY_FLOORS) + env.BAY_MARGIN_K)
        for _lbl, r in env.BAY_FLIGHT:
            self.assertGreaterEqual(r["T_air"] - env.T_REF_K, env.T_BAY_MIN_C - 1e-6)

    def test_in_flight_heater_enters_the_hotel_only_through_env_extras(self):
        env = self.env
        self.assertEqual(env.BAY_HEATER_FLIGHT_W, max(r["heater"] for _l, r in env.BAY_FLIGHT))
        for _lbl, hf, dT in env.COLD_CASES_FLIGHT:
            items = env.env_extras(hf, dT)[0]
            bay = [w for nm, w in items if "avionics bay" in nm]
            self.assertEqual(len(bay), 1)
            self.assertLessEqual(bay[0], env.BAY_HEATER_FLIGHT_W + 1e-9)

    def test_warmup_reaches_the_floor_in_the_assumed_time_within_the_film_rating(self):
        env = self.env
        w = env.BAY_WARMUP
        self.assertLessEqual(w["t"], env.BAY_WARMUP_TARGET_MIN * 60.0 + 1.0)
        self.assertLessEqual(w["W_m2"], env.BAY_FILM_W_M2_MAX + 1e-9)
        self.assertLessEqual(w["rate"], env.BAY_RATE_MAX_K_MIN + 1e-9)
        self.assertGreater(w["E_wh"], 0.0)

    def test_foam_wall_is_buildable_and_the_bay_fits_the_pod(self):
        env = self.env
        self.assertGreaterEqual(env.BAY_FOAM_T, env.BAY_FOAM_T_MIN)
        self.assertTrue(env.BAY_FITS_POD)
        self.assertGreater(env.BAY_UA, 0.0)

    def test_mass_rows_are_in_the_env_table_and_the_heater_row_is_carried(self):
        env, pd = self.env, self.pd
        rows = [r[0] for r in env.ENV_MASS_ROWS]
        self.assertTrue(any(n.startswith("avionics bay") for n in rows), rows)
        self.assertTrue(env.HEATER_ROW_CONVERGED,
                        "pd.HEATER_MASS %.4f vs env %.4f" % (pd.HEATER_MASS, env.HEATER_ROW_KG))
        self.assertAlmostEqual(env.M_BAY_TOTAL, env.BAY_M_FOAM + env.M_BAY_FILM, places=9)

    def test_hot_side_failure_is_published_not_hidden(self):
        env = self.env
        ids = [r[0] for r in env.env_requirements()]
        self.assertTrue(any("R-ENV-11" in i for i in ids))
        self.assertTrue(any("R-ENV-12" in i for i in ids))
        if not env.BAY_HOT_FLIGHT_OK:
            self.assertGreater(env.BAY_AIR_HOT_FLIGHT_C, env.T_BAY_MAX_C)

    def test_bay_claims_are_in_the_ledger_and_declare_their_snapshots(self):
        import provable_claims as pc
        bay = [c for c in pc.CLAIMS if c.id.startswith("E26_BAY_")]
        self.assertGreaterEqual(len(bay), 7)
        self.assertTrue(any(c.snapshot_of for c in bay))


class TestRevision8(unittest.TestCase):
    """Revision 8: denial as the design case (nav), wind aloft (wind), flight-controller behaviour (modes),
    the antenna in the orbit (relay 3.9/3.10), the flight-test plan (ftp), the ICD (icd), the register."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.pd = importlib.import_module("fischer26e_pd")
        cls.nav = importlib.import_module("fischer26e_nav")
        cls.wind = importlib.import_module("fischer26e_wind")
        cls.modes = importlib.import_module("fischer26e_modes")
        cls.ardu = importlib.import_module("fischer26e_ardu")
        cls.relay = importlib.import_module("fischer26e_relay")
        cls.ops = importlib.import_module("fischer26e_ops")

    def test_no_autonomous_action_leads_home(self):
        """Operator decision 2026-11-01: a return to home gives the launch team away."""
        pm = dict((p[0], p[1]) for p in self.ardu.PARAMS)
        self.assertEqual(pm["FS_SHORT_ACTN"], self.nav.AP_FS_CONTINUE)
        self.assertEqual(pm["FS_LONG_ACTN"], self.nav.AP_FS_CONTINUE)
        self.assertGreaterEqual(pm["RALLY_TOTAL"], 1)
        self.assertEqual(pm["FENCE_ACTION"], self.modes.AP_FENCE_ACTION_RTL)
        lua = self.ardu.lua_recovery()
        self.assertNotIn("get_relative_position_NED_home", lua)
        self.assertIn("RALLY_LAT", lua)
        self.assertIn("T_CEILING_S", lua)
        for _ev, _det, act, _by, _cost in self.modes.FAILSAFES:
            self.assertFalse("home" in act.lower() and "never" not in act.lower(), act)

    def test_denial_chains_are_ordered_and_bounded(self):
        nav = self.nav
        self.assertGreater(nav.DR_SIGMA_SORTIE_M, nav.DR_SIGMA_STATION_M)
        self.assertLess(nav.TRN_SIGMA_M, nav.VIO_SIGMA_STATION_M)
        self.assertLess(nav.VIO_SIGMA_STATION_M, nav.DR_SIGMA_OUTAGE_M)
        self.assertGreater(nav.T_DEPLOY_CEILING_S, nav.T_SORTIE_S)
        for erp in nav.JAMMER_ERP_W:
            self.assertLess(nav.STANDOFF_CRPA_M[erp], nav.STANDOFF_BARE_M[erp])

    def test_rally_leg_is_in_the_battery_threshold(self):
        ardu, nav, pd = self.ardu, self.nav, self.pd
        self.assertAlmostEqual(ardu.LOW_MAH - ardu.CRT_MAH,
                               (pd.MISSION["E_desc"] + nav.E_RALLY_WH) / ardu.V_NOM * 1000.0, places=6)
        self.assertGreaterEqual(nav.E_RALLY_WH, 0.0)

    def test_wind_reproduces_ops_in_calm_air_and_costs_station_in_wind(self):
        wind, ops = self.wind, self.ops
        self.assertEqual(wind.FLEET_CALM["fleet"], ops.N_AC_FLEET)
        self.assertLess(wind.T_STATION_CMAX_H, wind.T_STATION_ORBIT_CALM_H)
        self.assertLess(wind.T_STATION_ORBIT_CALM_H, wind.T_STATION_CALM_H)
        self.assertLess(wind.W_HOLD_CRUISE, wind.V_CRUISE_TAS)
        self.assertIn("PLACEHOLDER", wind.CLIMATOLOGY_BASIS)

    def test_modes_rows_are_written_and_the_overlay_stays_out(self):
        pm = dict((p[0], p[1]) for p in self.ardu.PARAMS)
        for name, val, _f, _s in self.modes.MODE_ROWS:
            self.assertIn(name, pm)
            self.assertEqual(pm[name], val)
        for name, _v, _f, _s in self.modes.FLIGHT_TEST_ROWS:
            if name.startswith("RC"):
                self.assertNotIn(name, pm)
        self.assertEqual(pm["THR_FAILSAFE"], self.modes.AP_THR_FAILSAFE_OFF)
        self.assertEqual(pm["ARMING_CHECK"] & self.modes.ARMING_BITS["gps_lock"], 0)

    def test_antenna_pattern_never_reduces_the_fleet(self):
        rl = self.relay
        self.assertGreaterEqual(rl.MESH_PATTERN_STATION["aircraft"], rl.MESH[0]["aircraft"])
        self.assertGreaterEqual(rl.MESH_PATTERN_HOLD["aircraft"], rl.MESH_PATTERN_STATION["aircraft"])
        self.assertLess(rl.R_GND_PATTERN_STATION_M, rl.MESH[0]["r_gnd"])

    def test_rev8_claims_are_in_the_ledger_and_declare_their_snapshots(self):
        import provable_claims as pc
        new = [c for c in pc.CLAIMS if c.id.startswith(("E26_NAV_", "E26_WIND_", "E26_MODES_", "E26_FTP_", "E26_RELAY_DIPOLE", "E26_RELAY_STANDOFF"))]
        self.assertGreaterEqual(len(new), 10)
        self.assertTrue(any(c.snapshot_of for c in new))

    def test_requirements_register_builds_and_reports_only_known_orphans(self):
        """The register indexes every R-id on the generated pages; an id cited by a page that no module
        issues (as a REQUIREMENTS row or a printed 'R-X-n ...' line) fails here."""
        rr = importlib.import_module("requirements_register")
        cites, defs = rr.from_pages()
        st = rr.structured()
        orphans = sorted(r for r in cites if r not in st and r not in defs)
        self.assertEqual(orphans, [], orphans)


class TestAntiJamming(unittest.TestCase):
    """Revision 9: the jammer in every link budget (aj)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.aj = importlib.import_module("fischer26e_aj")
        cls.nav = importlib.import_module("fischer26e_nav")
        cls.relay = importlib.import_module("fischer26e_relay")
        cls.pd = importlib.import_module("fischer26e_pd")

    def test_js_tolerance_is_bounded_by_the_margin_and_the_snr(self):
        aj = self.aj
        for r in aj.MESH_ROWS:
            self.assertLessEqual(r["JS_tol"], -aj.snr_req_db(aj.PT_BASE) + 1e-9)
            self.assertGreater(r["margin"], 0.0)
        sr = aj.snr_req_db(aj.PT_BASE)
        self.assertAlmostEqual(aj.BASE_AC["JS_tol"],
                               10.0 * math.log10(10.0 ** (-sr / 10.0) - 10.0 ** (-(aj.BASE_AC["margin"] + sr) / 10.0)), places=6)

    def test_mitigations_only_shorten_standoffs_and_the_c2_is_the_weakest(self):
        aj = self.aj
        for _n, db, _note, so in aj.MITIGATION_ROWS:
            self.assertGreaterEqual(db, 0.0)
            for e in aj.JAMMER_ERP_W:
                self.assertLessEqual(so[e], aj.BASE_AC["standoff"][e] + 1e-9)
        self.assertLess(aj.C2_J_MAX_DBM - aj.C2_S_DBM, aj.BASE_AC["JS_tol"])

    def test_gnss_ladder_shortens_down_the_fit(self):
        aj, nav = self.aj, self.nav
        for e in aj.JAMMER_ERP_W:
            self.assertGreater(nav.STANDOFF_BARE_M[e], aj.GNSS_L5_STANDOFF_BARE[e])
            self.assertGreater(nav.STANDOFF_CRPA_M[e], aj.GNSS_TOP_SHIELD_STANDOFF[e])

    def test_fit_stays_inside_the_requirement_and_drops_the_imu(self):
        aj, pd = self.aj, self.pd
        self.assertGreater(aj.FIT_MARGIN_LEFT_H, 0.0)
        self.assertFalse(any(r[0].startswith("tactical IMU") for r in aj.FIT_RECOMMENDED))
        self.assertLess(aj.DR_GAIN_IMU, 0.2)

    def test_aj_claims_are_in_the_ledger(self):
        import provable_claims as pc
        new = [c for c in pc.CLAIMS if c.id.startswith("E26_AJ_")]
        self.assertGreaterEqual(len(new), 4)
        self.assertTrue(all(c.snapshot_of for c in new))


class TestHardened(unittest.TestCase):
    """Revision 10: the hardened ISR configuration (hard)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.pd = importlib.import_module("fischer26e_pd")
        cls.hard = importlib.import_module("fischer26e_hard")
        cls.aj = importlib.import_module("fischer26e_aj")

    def test_pd_is_restored_after_the_resizing_contexts(self):
        pd, hard = self.pd, self.hard
        self.assertEqual(pd.HOTEL_W, hard.BASE_HOTEL_W)
        self.assertEqual(pd.MTOW, hard.MTOW)

    def test_full_fit_exceeds_aj_and_the_resized_aircraft_carries_it(self):
        hard, aj, pd = self.hard, self.aj, self.pd
        self.assertGreater(hard.FIT_KG, aj.FIT_KG)
        self.assertLess(hard.MARGIN_FROZEN_FIT_H, hard.MARGIN_BASE_H)
        self.assertGreater(hard.SIZED_HARD["m"], hard.SIZED_BASE["m"])
        self.assertGreaterEqual(hard.SIZED_HARD["strings"], hard.SIZED_BASE["strings"])

    def test_silent_profile_keys_no_emitter_and_buys_station(self):
        hard = self.hard
        for k in hard.EMITTERS:
            self.assertNotIn(k, hard.SILENT_ASSIGN)
        self.assertLess(hard.HOTEL_SILENT_W, self.pd.HOTEL_W)
        self.assertGreater(hard.T_SILENT_FROZEN_H, hard.T_FROZEN_FIT_H)

    def test_no_dependency_is_left_without_an_owner(self):
        for dep, lost, by, status in self.hard.DEPENDENCIES:
            self.assertTrue(by.strip(), dep)
            self.assertTrue(status.strip(), dep)

    def test_hard_claims_are_in_the_ledger(self):
        import provable_claims as pc
        new = [c for c in pc.CLAIMS if c.id.startswith("E26_HARD_")]
        self.assertGreaterEqual(len(new), 2)


class TestRevision12(unittest.TestCase):
    """Revision 12: specification sheet, drawing set, wiring, operating manual, fleet life-cost."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.pd = importlib.import_module("fischer26e_pd")
        cls.dwg = importlib.import_module("fischer26e_dwg")
        cls.wire = importlib.import_module("fischer26e_wire")
        cls.cost = importlib.import_module("fischer26e_cost")
        cls.sysm = importlib.import_module("fischer26e_sys")

    def test_drawing_sheets_and_scad_are_written_and_well_formed(self):
        import xml.etree.ElementTree as ET
        for rel in self.dwg.OUTPUT_FILES:
            path = os.path.join(self.dwg.OUT_DIR, rel)
            self.assertTrue(os.path.exists(path), rel)
            if path.endswith(".svg"):
                root = ET.parse(path).getroot()
                self.assertTrue(root.tag.endswith("svg"), rel)
                txt = open(path, encoding="utf-8").read()
                self.assertIn(self.dwg.OWNER_LINE_SVG, txt, rel)
            if path.endswith(".scad"):
                txt = open(path, encoding="utf-8").read()
                self.assertIn("module pod()", txt)
                self.assertIn("module wing_half()", txt)

    def test_drawing_geometry_is_bound_to_pd(self):
        dwg, pd = self.dwg, self.pd
        self.assertEqual(dwg.B, pd.B_SPAN)
        self.assertAlmostEqual(dwg.L_POD, pd.L_POD, places=6)
        self.assertLess(pd.B_SPAN * 1e3 / 25.0, 420.0)

    def test_wiring_runs_are_sys_harness_and_totals_match(self):
        wire, sysm = self.wire, self.sysm
        wired = [r for r in sysm.HARNESS if r["kind"] != "regulator"]      # the regulator row carries no conductor
        self.assertEqual(len(wire.RUNS), len(wired))
        self.assertAlmostEqual(sum(r["m"] for r in wire.RUNS), sum(r["m"] for r in wired), places=9)
        self.assertAlmostEqual(sum(r["m"] for r in wire.RUNS) + sysm.HARNESS_REG_KG, sum(r["m"] for r in sysm.HARNESS), places=9)
        self.assertAlmostEqual(wire.L_TOTAL_M, sum(r["L"] * max(1, r["n_pwr"] + r["n_sig"] + r["n_coax"]) for r in wired), places=9)
        for rel in wire.OUTPUT_FILES:
            path = os.path.join(wire.OUT_DIR, rel)
            self.assertTrue(os.path.exists(path), rel)
            self.assertIn(wire.OWNER_LINE, open(path, encoding="utf-8").read(), rel)

    def test_cost_year_sums_and_orders(self):
        c = self.cost
        Y = c.YEAR
        self.assertAlmostEqual(sum(r[1][0] for r in Y["rows"]), Y["total"][0], places=6)
        self.assertLess(c.YEAR_BY_LOSS[c.LOSS_RATES[0]]["total"][0], c.YEAR_BY_LOSS[c.LOSS_RATES[-1]]["total"][0])
        self.assertEqual(c.UNIT_LOT, c.mfg.UNIT_LOT_AVG)
        self.assertEqual(c.CYCLES_PER_PACK, c.cell.CYCLES_TO_FADE_BUDGET)
        self.assertEqual(c.DOMINANT, "attrition")

    def test_generated_documents_carry_the_owner_line(self):
        for rel in ("out/Fischer26E - Specification.md", "out/Fischer26E - Operating Manual.md", "out/Fischer26E - Chapter COST.md", "Fischer26E - Ownership, Licence and Export Control.md"):
            path = os.path.join(HERE, rel)
            self.assertTrue(os.path.exists(path), rel)
            txt = open(path, encoding="utf-8").read()
            self.assertIn("Fischer Ventures EOOD", txt, rel)
            self.assertIn("proprietary", txt.lower(), rel)

    def test_rev12_claims_are_in_the_ledger(self):
        import provable_claims as pc
        for prefix in ("E26_DWG_", "E26_WIRE_", "E26_COST_"):
            self.assertTrue(any(c.id.startswith(prefix) for c in pc.CLAIMS), prefix)


class TestOwnership(unittest.TestCase):
    """Revision 13c (owner, 2026-11-03): every document states who invented the drone and who owns the rights."""

    DOC_EXT = (".md", ".svg", ".txt", ".scad", ".obj")

    def documents(self):
        out = []
        for root, dirs, files in os.walk(HERE):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", "build") and not d.startswith(".")]
            for f in files:
                if f.endswith(self.DOC_EXT):
                    out.append(os.path.join(root, f))
        return sorted(out)

    def test_every_document_is_named_to_the_standard(self):
        bad = [os.path.relpath(p, HERE) for p in self.documents() if not os.path.basename(p).startswith("Fischer26E - ")]
        self.assertFalse(bad, "documents not named 'Fischer26E - Title': " + ", ".join(bad))

    def test_every_document_states_inventor_and_rights_owner(self):
        import owner_line
        bad = []
        for p in self.documents():
            txt = open(p, encoding="utf-8", errors="replace").read()
            if owner_line.MARKER not in txt or "Fischer Ventures EOOD" not in txt:
                bad.append(os.path.relpath(p, HERE))
        self.assertFalse(bad, "documents without the inventor / rights-owner statement: " + ", ".join(bad))

    def test_every_pdf_has_a_stamped_source(self):
        import owner_line
        for root, _, files in os.walk(HERE):
            for f in files:
                if f.endswith(".pdf"):
                    src = os.path.join(root, f[:-4] + ".md")
                    self.assertTrue(os.path.exists(src), f)
                    self.assertIn(owner_line.MARKER, open(src, encoding="utf-8").read(), f)

    def test_erased_licence_name_appears_in_no_file(self):
        """Revision 13d: the licence Claude added in error is named in no file of the tree, of any type (case-insensitive)."""
        names = [n.lower() for n in ERASED_LICENCE_NAMES]
        bad = []
        for root, dirs, files in os.walk(HERE):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in files:
                if f.endswith(".pdf"):
                    continue  # binary; each PDF's source .md is scanned instead
                p = os.path.join(root, f)
                txt = open(p, encoding="utf-8", errors="replace").read().lower()
                if any(n in txt for n in names):
                    bad.append(os.path.relpath(p, HERE))
        self.assertFalse(bad, "erased licence name still in: " + ", ".join(bad))


class TestRevision13(unittest.TestCase):
    """Revision 13: GCS definition, SORA, QA/CM/training/support documents, the Jetson reference implementation, drawing notes."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.pd = importlib.import_module("fischer26e_pd")
        cls.gcs = importlib.import_module("fischer26e_gcs")
        cls.sora = importlib.import_module("fischer26e_sora")
        cls.modes = importlib.import_module("fischer26e_modes")
        cls.flutter = importlib.import_module("fischer26e_flutter")

    def test_every_modes_command_has_exactly_one_gcs_seat(self):
        owned = [c for _, _, cmds, _ in self.gcs.SEATS for c in cmds]
        self.assertEqual(sorted(owned), sorted(c[0] for c in self.modes.COMMANDS))

    def test_sora_tables_and_determinations(self):
        sora = self.sora
        self.assertEqual(sora.DIM_COLUMNS_M[sora.COL], 8.0)
        self.assertLessEqual(sora.V_MAX_TAS, sora.SPEED_CAPS_M_S[sora.COL])
        self.assertEqual(sora.igrc("controlled ground area"), 2)
        self.assertEqual(sora.igrc("< 50 /km2"), 5)
        self.assertEqual(sora.sail(2, "a"), "I")
        self.assertEqual(sora.sail(4, "c"), "IV")
        self.assertEqual(sora.OPS[0]["sail"], "I")
        self.assertEqual(sora.OPS[1]["sail"], "IV")
        self.assertEqual(len(sora.OSO_TITLES), 24)

    def test_fatigue_life_is_the_design_life_over_the_miner_sum(self):
        """Revision 12's manual divided 1 by the Miner sum of the whole life; the sum is over N_SORTIES_LIFE sorties."""
        f = self.flutter
        for k, D in f.FATIGUE.items():
            if D > 0:
                self.assertAlmostEqual(f.life_sorties(k), f.N_SORTIES_LIFE / D, places=6)
        manual = open(os.path.join(HERE, "out", "Fischer26E - Operating Manual.md"), encoding="utf-8").read()
        worst = min((k for k in f.FATIGUE if f.FATIGUE[k] > 0), key=lambda k: f.life_sorties(k))
        self.assertIn(f"{f.life_sorties(worst):,.0f} sorties", manual)

    def test_documents_exist_and_carry_the_owner_line(self):
        for rel in ("out/Fischer26E - QA Plan.md", "out/Fischer26E - Training Syllabus.md", "Fischer26E - Configuration Management Plan.md", "Fischer26E - Support Terms.md",
                    "jetson/Fischer26E - Jetson Navigation Read Me.md", "jetson/f26nav/params.json"):
            path = os.path.join(HERE, rel)
            self.assertTrue(os.path.exists(path), rel)
            self.assertIn("Fischer Ventures EOOD", open(path, encoding="utf-8").read(), rel)

    def test_jetson_params_are_the_packages_numbers_and_its_tests_pass(self):
        nav = importlib.import_module("fischer26e_nav")
        p = json.load(open(os.path.join(HERE, "jetson", "f26nav", "params.json"), encoding="utf-8"))
        self.assertAlmostEqual(p["trn_sigma_m"], nav.TRN_SIGMA_M, places=9)
        self.assertAlmostEqual(p["gnss_gate_m"], 3.0 * nav.TRN_SIGMA_M, places=9)
        self.assertAlmostEqual(p["deploy_ceiling_s"], nav.T_DEPLOY_CEILING_S, places=9)
        self.assertEqual(p["ek3_src"]["extnav"], nav.AP_EK3_SRC_EXTNAV)
        r = subprocess.run([sys.executable, os.path.join(HERE, "jetson", "tests", "test_f26nav.py")],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])

    def test_drawing_sheets_carry_the_general_notes(self):
        dwg = importlib.import_module("fischer26e_dwg")
        for rel in dwg.OUTPUT_FILES:
            if rel.endswith(".svg"):
                txt = open(os.path.join(dwg.OUT_DIR, rel), encoding="utf-8").read()
                self.assertIn("NOTE 1: GENERAL TOLERANCES", txt, rel)
                self.assertIn("NOTE 2: MATERIALS", txt, rel)

    def test_rev13_claims_are_in_the_ledger(self):
        import provable_claims as pc
        for prefix in ("E26_GCS_", "E26_SORA_"):
            self.assertTrue(any(c.id.startswith(prefix) for c in pc.CLAIMS), prefix)


class TestCellMeasurement(unittest.TestCase):
    """Revision 11: the cell measurement specification (cell) and its reducer."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        cls.pd = importlib.import_module("fischer26e_pd")
        cls.cell = importlib.import_module("fischer26e_cell")

    def test_fade_budget_is_the_energy_margin_not_the_time_margin(self):
        cell, pd = self.cell, self.pd
        t_margin = (cell.T_DESIGN_H - pd.T_ONSTATION_REQ) / cell.T_DESIGN_H
        self.assertLess(cell.FADE_BUDGET, t_margin)
        self.assertAlmostEqual(cell.t_station_at(cell.FRAC_AT_REQ), pd.T_ONSTATION_REQ, places=9)

    def test_profile_reproduces_the_mission_energy(self):
        cell, pd = self.cell, self.pd
        self.assertLess(abs(cell.E_PROFILE_WH_CELL * cell.N_CELLS - pd.MISSION["E_use"]) / pd.MISSION["E_use"], 0.02)
        self.assertLess(cell.I_CLIMB_CELL_A, cell.I_RATED_A)

    def test_every_test_names_what_it_replaces(self):
        for tid, p, n, cond, read, acc, repl in self.cell.TESTS:
            self.assertTrue(repl.strip(), tid)
            self.assertGreater(n, 0, tid)

    def test_reducer_runs_on_a_synthetic_file_and_recovers_known_values(self):
        import csv, subprocess, tempfile
        rows = []
        for c in range(2):
            rows.append(dict(test="C1", cell_id=f"c{c}", lot=1, T_C=25, SOC="", I_A="", V="", t_s="", mass_g=62.0))
            for i in range(51):
                rows.append(dict(test="C2", cell_id=f"c{c}", lot=1, T_C=25, SOC="", I_A=1.28, V=4.1 - 1.6 * i / 50, t_s=i * 360, mass_g=""))
            for T, R in ((25, 0.02), (5, 0.036)):
                rows.append(dict(test="C4", cell_id=f"c{c}", lot=1, T_C=T, SOC=50, I_A=0.0, V=3.65, t_s=0, mass_g=""))
                rows.append(dict(test="C4", cell_id=f"c{c}", lot=1, T_C=T, SOC=50, I_A=4.6, V=3.65 - 4.6 * R, t_s=10, mass_g=""))
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as f:
            w = csv.DictWriter(f, fieldnames="test,cell_id,lot,T_C,SOC,I_A,V,t_s,mass_g".split(","))
            w.writeheader()
            w.writerows(rows)
            path = f.name
        try:
            out = subprocess.run([sys.executable, os.path.join(HERE, "cell_bench_reduce.py"), path],
                                 capture_output=True, text=True, timeout=120).stdout
        finally:
            os.unlink(path)
        self.assertIn("BASELINE_CELL['Ah']", out)
        self.assertIn("R_COLD_FACTOR", out)
        ah = float([l for l in out.splitlines() if l.startswith("BASELINE_CELL['Ah']")][0].split()[1])
        self.assertAlmostEqual(ah, 6.4, places=2)
        rcf = float([l for l in out.splitlines() if "R_COLD_FACTOR" in l][0].split()[-3])
        self.assertAlmostEqual(rcf, 1.8, places=2)

    def test_cell_claims_are_in_the_ledger(self):
        import provable_claims as pc
        self.assertGreaterEqual(len([c for c in pc.CLAIMS if c.id.startswith("E26_CELL_")]), 2)


# ═══════════════════════════════════════════════════════════════════ runner

def main():
    argv = [a for a in sys.argv if a != "--fast"]
    print("Fischer 26E regression suite")
    print("  modules discovered : %s" % ", ".join(TAGS))
    print("  build manifest     : %s"
          % ("fresh — module output reused" if MANIFEST_DATA
             else "absent or stale — modules will be run by this suite"))
    print("  mode               : %s" % ("--fast" if FAST else "full"))
    print()
    unittest.main(argv=argv, verbosity=2)


if __name__ == "__main__":
    main()
