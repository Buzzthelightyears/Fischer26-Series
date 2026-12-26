#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
 TEST 26-M — regression suite for the Fischer 26-M design package
 FSG-A Fjärrstridsgrupp Alfa — CC BY-SA 4.0

 WHAT THIS IS
   A pure-stdlib `unittest` suite that would have caught the defects this
   package has ACTUALLY suffered, listed in `26M-COMPLETION-STATUS.md` and in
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

     python3 test_26m.py                 # everything, including determinism
     python3 test_26m.py --fast          # skip re-running modules slower than
                                         # FAST_BUDGET_S; the skips are REPORTED,
                                         # never silently dropped
     python3 build_all.py && python3 test_26m.py --fast     # the usual loop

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
    return sorted(glob.glob(os.path.join(HERE, "fischer26m_*.py")))


def generator_paths():
    return sorted(glob.glob(os.path.join(HERE, "gen_26m_*.py")))


def tag_of(path):
    b = os.path.basename(path)
    if b.startswith("fischer26m_"):
        return b[len("fischer26m_"):-len(".py")]
    b = b[len("gen_26m_"):-len(".py")]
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
    return importlib.import_module("fischer26m_" + tag)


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
            if root.startswith("fischer26m_"):
                out.add(root[len("fischer26m_"):])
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
    expression and IS counted; that is where `gen_26m_sd_page.py` types −0.0344.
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
                bad.append("fischer26m_%s: %s: %s" % (tag, type(e).__name__, e))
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
                        offenders.append("fischer26m_%s.py:%d re-states %s as a "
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
            self_tag = tag_of(path) if base.startswith("fischer26m_") else None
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
            self_tag = tag_of(path) if base.startswith("fischer26m_") else None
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
                missing.append("fischer26m_%s.py has no selfcheck()" % tag)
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
                offenders.append("fischer26m_%s.py defines selfcheck() but "
                                 "main() never calls it" % tag)
        self.assertFalse(offenders, "\n  " + "\n  ".join(offenders))


def _make_selfcheck_test(tag):
    def test(self):
        m = import_module(tag)
        fn = getattr(m, "selfcheck", None)
        if fn is None:
            self.skipTest("fischer26m_%s.py defines no selfcheck()" % tag)
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn()                      # an assert inside must propagate
    test.__name__ = "test_selfcheck_" + tag
    test.__doc__ = "fischer26m_%s.selfcheck() runs and passes" % tag
    return test


for _t in TAGS:
    setattr(TestSelfChecks, "test_selfcheck_" + _t, _make_selfcheck_test(_t))


class TestPhysicalSanity(unittest.TestCase):
    """Cheap invariants over every module's exported constants and output."""

    EFFICIENCY = re.compile(r"^(ETA|EFF)(_|$)|_(ETA|EFF|EFFICIENCY)$")
    MASSY = re.compile(r"^(M|MASS|W)_|_(MASS|KG)$")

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
                if self.EFFICIENCY.search(k) and not (0.0 < v <= 1.0):
                    bad.append("fischer26m_%s.%s = %g is not in (0, 1]" % (tag, k, v))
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
                        and "FRAC" not in k and v <= 0.0:
                    bad.append("fischer26m_%s.%s = %g is not positive" % (tag, k, v))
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
                    bad.append("fischer26m_%s.%s = %r" % (tag, k, v))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))

    def test_mtow_exceeds_empty_mass_and_stores(self):
        pd = import_module("pd")
        mtow = sum(m for _, m, _, _ in pd.MASS_ITEMS) + pd.STORE_MASS_TOTAL
        self.assertGreater(mtow, pd.STORE_MASS_TOTAL + pd.FUEL_MASS)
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
                    msg="fischer26m_%s.MTOW = %g but layer 1's mass items sum "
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
                findings.append("fischer26m_%s.py output line %d prints %r: %s"
                                % (tag, line, tok, ctx[:70]))
        self.assertFalse(findings, "\n\n  " + "\n  ".join(findings) + "\n")

    def test_no_traceback_in_module_output(self):
        findings = []
        for tag in TAGS:
            text = module_output(tag).decode("utf-8", "replace")
            if "Traceback (most recent call last)" in text:
                findings.append("fischer26m_%s.py printed a traceback" % tag)
        self.assertFalse(findings, "\n  " + "\n  ".join(findings))

    def test_every_module_prints_a_report(self):
        empty = [t for t in TAGS if not module_output(t).strip()]
        self.assertFalse(empty, "modules that print nothing: %s"
                                % ", ".join("fischer26m_%s.py" % t for t in empty))

    def test_every_module_exits_zero(self):
        if MANIFEST_DATA:
            bad = ["fischer26m_%s.py: %s" % (t, r["status"])
                   for t, r in sorted(MANIFEST_DATA["modules"].items())
                   if r["status"] != "OK"]
            self.assertFalse(bad, "the last build recorded failures:\n  "
                                  + "\n  ".join(bad))
            return
        bad = []
        for tag in TAGS:
            rc, _, err = run_module(tag)
            if rc != 0:
                bad.append("fischer26m_%s.py exit %d: %s"
                           % (tag, rc, err.strip().splitlines()[-1:] or ""))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))


class TestPages(unittest.TestCase):
    """The generated pages are the published artefact. They must be clean."""

    FRONTMATTER_KEYS = {"id", "title", "cluster", "source", "status"}
    PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_.\[\]'\"()]*(?::[^{}]*)?\}")

    def page_for(self, tag):
        return os.path.join(OUT_DIR, "pages_fischer26m_%s.md" % tag)

    def generator_tags(self):
        return sorted(set(tag_of(g) for g in generator_paths()))

    def test_generator_output_stays_inside_the_package(self):
        """
        `gen_26m_pd_page.py` and `gen_26m_sd_page.py` resolve OUT to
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
            if "fischer26m_%s.py" % tag not in body:
                bad.append("%s never names fischer26m_%s.py"
                           % (os.path.basename(p), tag))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))


class TestLicence(unittest.TestCase):
    """
    An announcement containing `<!--<script` once blanked the site footer and
    deleted the CC BY-SA notice with it, and the build printed OK. The licence
    line is therefore checked, not assumed. The chapter pages have never carried
    it — it lives at package level, so that is where this looks.
    """

    def test_readme_carries_the_licence(self):
        readme = os.path.join(HERE, "README.md")
        self.assertTrue(os.path.exists(readme), "README.md is missing")
        body = open(readme, encoding="utf-8").read()
        self.assertIn("CC BY-SA 4.0", body,
                      "README.md does not carry the CC BY-SA 4.0 licence line")
        self.assertIn("FSG-A", body, "README.md does not name the rights holder")

    def test_provable_claims_carries_the_licence(self):
        body = open(os.path.join(HERE, "provable_claims.py"), encoding="utf-8").read()
        self.assertIn("CC BY-SA 4.0", body)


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
    # baselines and are out of scope for a 26-M re-baseline.
    _M26_CATEGORY_PREFIX = "Fischer 26-M"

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
        A 26-M claim whose calc() calls nothing — no helper, no _pd()/_sd() —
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
            "Fischer 26-M claims that freeze a design number without declaring "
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
                findings.append("fischer26m_%s.py exited %d on the second run"
                                % (tag, rc))
            elif digest != first[tag]:
                findings.append("fischer26m_%s.py is NOT reproducible: run 1 "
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


class TestIdentificationHandover(unittest.TestCase):
    """Handover 2026-10-06 section 4: beacon booked, gate, CG table on disk."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        import fischer26m_idf as idf
        import fischer26m_mass as ms
        import fischer26m_sys as sysm
        cls.idf, cls.ms, cls.sysm = idf, ms, sysm

    def test_beacon_is_in_the_composed_statement(self):
        names = [r[1] for r in self.ms.statement()]
        for n, _, _ in self.sysm.beacon_items():
            self.assertEqual(names.count(n), 1, n)

    def test_beacon_mass_in_mass_equals_mass_in_sys(self):
        added = sum(r[2] for r in self.ms.statement() if r[1] in self.ms._ADDED)
        self.assertAlmostEqual(added, self.sysm.BEACON_MASS, places=9)

    def test_cg_table_on_disk_is_current(self):
        path = os.path.join(HERE, "out", "26m_cg_table.csv")
        self.assertTrue(os.path.exists(path),
                        "out/26m_cg_table.csv missing: run gen_26m_idf_page.py")
        with open(path, encoding="utf-8", newline="") as fh:
            on_disk = fh.read()
        self.assertEqual(on_disk, self.idf.cg_table_csv(),
                         "out/26m_cg_table.csv is stale against the weight "
                         "statement: rerun gen_26m_idf_page.py")

    def test_gate_refuses_without_a_doctrinal_radius(self):
        with self.assertRaises(ValueError):
            self.idf.release_decision([], 1.0)

    def test_gate_must_be_in_series_with_both_release_paths(self):
        t = dict(self.idf.wiring_bypass_table())
        self.assertEqual(t["gate in series with BOTH paths"], 0)
        self.assertGreater(t["gate on path A only"], 0)


# ═══════════════════════════════════════════════════════════════════ runner

def main():
    argv = [a for a in sys.argv if a != "--fast"]
    print("Fischer 26-M regression suite")
    print("  modules discovered : %s" % ", ".join(TAGS))
    print("  build manifest     : %s"
          % ("fresh — module output reused" if MANIFEST_DATA
             else "absent or stale — modules will be run by this suite"))
    print("  mode               : %s" % ("--fast" if FAST else "full"))
    print()
    unittest.main(argv=argv, verbosity=2)


if __name__ == "__main__":
    main()
