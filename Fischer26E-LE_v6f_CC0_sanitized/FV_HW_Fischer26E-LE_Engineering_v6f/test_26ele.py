#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
═══════════════════════════════════════════════════════════════════════════════
 TEST 26E-LE — regression suite for the Fischer 26E-LE design package
 Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.

 WHAT THIS IS
   A pure-stdlib `unittest` suite ported from the Fischer 26E's `test_26e.py`
   (same test classes) to the derivative modules `fischer26ele_*`. Layers 1-2
   are `pd` and `sd`. The frozen parent (`fischer26e_*`, pinned by
   `FROZEN-26E-MANIFEST.txt`) is UPSTREAM: it is never tested for content here,
   only checked for byte identity, and its exported constants are authorities
   that no derivative file may shadow with a literal.

   Every test below exists because something real went wrong in the 26E, not
   because it was easy to write; two classes are new for the derivative:

     TestFrozenParent
         Fails if any parent file's sha256 differs from FROZEN-26E-MANIFEST.txt
          (or a parent module exists that the manifest does not pin).
     TestScopeRule
         D7: the RF payload is a physical subsystem only. No derivative module
          may compute antenna gain, EIRP, J/S, jamming range, DF accuracy,
          pointing or tracking. Figures for them are CITED, never derived.

     TestSourceHygiene.test_no_duplicated_constant_literals
         "Copying a literal from another file is the single defect this
          package was built to eliminate" (LAYER3-SPEC rule 2).
     TestSourceHygiene.test_no_literal_shadows_an_upstream_constant
         The payload did not fit, because a recess depth was asserted in one
          file and derived in another. In the derivative this covers the
          frozen parent's constants too.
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

     python3 test_26ele.py               # everything, including determinism
     python3 test_26ele.py --fast        # skip re-running modules slower than
                                         # FAST_BUDGET_S; the skips are REPORTED,
                                         # never silently dropped
     python3 build_all.py && python3 test_26ele.py --fast   # the usual loop
     python3 -m unittest test_26ele.TestFrozenParent test_26ele.TestScopeRule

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
FROZEN_MANIFEST = os.path.join(HERE, "FROZEN-26E-MANIFEST.txt")

MOD_PREFIX = "fischer26ele_"      # the derivative modules this suite tests
GEN_PREFIX = "gen_26ele_"
PARENT_PREFIX = "fischer26e_"     # the frozen parent: UPSTREAM, imported, never built

FAST = os.environ.get("FISCHER_FAST") == "1" or "--fast" in sys.argv
FAST_BUDGET_S = 5.0
WORKERS = max(1, min(4, (os.cpu_count() or 2)))


# ═══════════════════════════════════════════════════ discovery (never a list)

def module_paths():
    return sorted(glob.glob(os.path.join(HERE, MOD_PREFIX + "*.py")))


def generator_paths():
    return sorted(glob.glob(os.path.join(HERE, GEN_PREFIX + "*.py")))


def parent_module_paths():
    """The frozen parent's modules (fischer26e_*.py). `fischer26ele_*` does not
    match this glob: the character after 'fischer26e' is 'l', not '_'."""
    return sorted(glob.glob(os.path.join(HERE, PARENT_PREFIX + "*.py")))


def tag_of(path):
    b = os.path.basename(path)
    if b.startswith(MOD_PREFIX):
        return b[len(MOD_PREFIX):-len(".py")]
    b = b[len(GEN_PREFIX):-len(".py")]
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
    return importlib.import_module(MOD_PREFIX + tag)


def parse(path):
    return ast.parse(open(path, encoding="utf-8").read(), filename=path)


# ═══════════════════════════════════════════════════════════ shared analysis

def _imported_roots(tree):
    for n in ast.walk(tree):
        names = ([a.name for a in n.names] if isinstance(n, ast.Import)
                 else [n.module] if isinstance(n, ast.ImportFrom) and n.module
                 else [])
        for x in names:
            yield x.split(".")[0]


def imported_tags(tree):
    """Which DERIVATIVE siblings (fischer26ele_*) does this file import?"""
    return {r[len(MOD_PREFIX):] for r in _imported_roots(tree)
            if r.startswith(MOD_PREFIX)}


def imported_parent_tags(tree):
    """Which FROZEN PARENT modules (fischer26e_*) does this file import? These
    are the file's upstream authorities."""
    return {r[len(PARENT_PREFIX):] for r in _imported_roots(tree)
            if r.startswith(PARENT_PREFIX)}


def _float_constants(mod):
    return {k: float(v) for k, v in vars(mod).items()
            if k.isupper() and isinstance(v, float) and math.isfinite(v)}


def exported_constants():
    """{tag: {NAME: float}} for every derivative module that imports cleanly."""
    consts = {}
    for tag in TAGS:
        try:
            m = import_module(tag)
        except Exception:
            continue
        consts[tag] = _float_constants(m)
    return consts


_UPSTREAM_CACHE = {}


def upstream_constants(tags):
    """{'26e:<tag>': {NAME: float}} for the named FROZEN PARENT modules.

    Keys carry the '26e:' prefix so a parent constant can never be mistaken for
    a derivative one in a finding. A parent module that fails to import is
    skipped here; TestPackageStructure and TestFrozenParent report that.
    """
    out = {}
    for tag in sorted(tags):
        if tag not in _UPSTREAM_CACHE:
            try:
                _UPSTREAM_CACHE[tag] = _float_constants(
                    importlib.import_module(PARENT_PREFIX + tag))
            except Exception:
                _UPSTREAM_CACHE[tag] = {}
        out["26e:" + tag] = _UPSTREAM_CACHE[tag]
    return out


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
    expression and IS counted; that is where the parent's `gen_26e_sd_page.py` typed −0.0344.
    """
    hits = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, float):
            hits.setdefault(round(n.value, 12), []).append(n.lineno)
    return hits


# ═══════════════════════════════════════════════════════════════════ TESTS

class TestPackageStructure(unittest.TestCase):

    def test_modules_are_discovered_by_glob(self):
        self.assertIn("pd", TAGS, "layer 1 (fischer26ele_pd) missing")
        self.assertIn("sd", TAGS, "layer 2 (fischer26ele_sd) missing")
        self.assertGreaterEqual(len(TAGS), 3, "no layer-3 modules found")
        self.assertFalse(any(t.startswith("e_") for t in TAGS),
                         "the glob picked up frozen parent modules")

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
                bad.append("fischer26ele_%s: %s: %s" % (tag, type(e).__name__, e))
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
                        offenders.append("fischer26ele_%s.py:%d re-states %s as a "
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
            self_tag = tag_of(path) if base.startswith(MOD_PREFIX) else None
            scope = imported_tags(tree) | ({self_tag} if self_tag else set())
            # UPSTREAM: the frozen parent modules this file imports. A literal
            # that repeats a parent's exported constant is a copy of the parent.
            up = upstream_constants(imported_parent_tags(tree))
            for value, lines in sorted(float_literals(tree).items()):
                if abs(value) in UBIQUITOUS or abs(value) < 1e-12:
                    continue
                if len(lines) < REPEAT_THRESHOLD:
                    continue
                owners = ["%s.%s" % (t, k)
                          for t in sorted(scope)
                          for k, v in sorted(consts.get(t, {}).items())
                          if v == value]
                owners += ["%s.%s (UPSTREAM)" % (t, k)
                           for t in sorted(up)
                           for k, v in sorted(up[t].items())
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

        The frozen parent's exported constants (`fischer26e_*`) are UPSTREAM
        constants for every derivative file that imports that parent module: a
        derivative may not shadow one with a literal, whether the local name is
        lower-case (the check above) or the SAME upper-case name at module scope
        (checked below, and flagged whatever the value — a re-typed parent
        constant is a copy that will outlive the parent's next revision).
        """
        consts = exported_constants()
        findings = []
        for path in module_paths() + generator_paths():
            base = os.path.basename(path)
            try:
                tree = parse(path)
            except SyntaxError:
                continue
            self_tag = tag_of(path) if base.startswith(MOD_PREFIX) else None
            scope = imported_tags(tree) | ({self_tag} if self_tag else set())
            up = upstream_constants(imported_parent_tags(tree))
            # Module-scope literal bound to the parent's own upper-case name.
            for node in tree.body:
                targets = (node.targets if isinstance(node, ast.Assign)
                           else [node.target] if isinstance(node, ast.AnnAssign)
                           else [])
                val = getattr(node, "value", None)
                if not (isinstance(val, ast.Constant)
                        and isinstance(val.value, (int, float))
                        and not isinstance(val.value, bool)):
                    continue
                for t in targets:
                    if not isinstance(t, ast.Name) or len(t.id) < 3:
                        continue
                    for ut, kv in sorted(up.items()):
                        if t.id in kv and float(val.value) not in UBIQUITOUS:
                            findings.append(
                                "%s:%d  `%s = %r` shadows the UPSTREAM constant "
                                "%s.%s = %g with a literal — import it instead"
                                % (base, node.lineno, t.id, val.value, ut, t.id,
                                   kv[t.id]))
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
                for t in sorted(scope) + sorted(up):
                    pool = consts.get(t) if t in scope else up[t]
                    for k, v in sorted((pool or {}).items()):
                        parts = k.split("_")
                        same_name = (k == name.upper()
                                     or (len(parts) > 1 and parts[-1] == name.upper()))
                        if same_name and abs(v - value) > 1e-9:
                            findings.append(
                                "%s:%d  `%s = %g` contradicts %s.%s = %g "
                                "(difference %g) — the value is DERIVED upstream "
                                "and asserted here"
                                % (base, n.lineno, name, value,
                                   t + (" (UPSTREAM)" if t.startswith("26e:") else ""),
                                   k, v, abs(v - value)))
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
                missing.append("fischer26ele_%s.py has no selfcheck()" % tag)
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
                offenders.append("fischer26ele_%s.py defines selfcheck() but "
                                 "main() never calls it" % tag)
        self.assertFalse(offenders, "\n  " + "\n  ".join(offenders))


def _make_selfcheck_test(tag):
    def test(self):
        m = import_module(tag)
        fn = getattr(m, "selfcheck", None)
        if fn is None:
            self.skipTest("fischer26ele_%s.py defines no selfcheck()" % tag)
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn()                      # an assert inside must propagate
    test.__name__ = "test_selfcheck_" + tag
    test.__doc__ = "fischer26ele_%s.selfcheck() runs and passes" % tag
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
    NOT_MASS = re.compile(r"DELTA|STRETCH|^D_|_DCG_|BALLAST|WIDEN")  # signed deltas and designed-zero rows (D2: cells not lead)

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
                    bad.append("fischer26ele_%s.%s = %g is not in (0, 1]" % (tag, k, v))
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
                    bad.append("fischer26ele_%s.%s = %g is not positive" % (tag, k, v))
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
                    bad.append("fischer26ele_%s.%s = %r" % (tag, k, v))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))

    def test_mtow_exceeds_pack_and_payload(self):
        pd = import_module("pd")
        mtow = sum(r[1] for r in pd.MASS_ITEMS)
        # layer 1 of the derivative: the pack, and the mass that does the EW job
        # (SDR core + cluster frame + harness delta; there is no PAYLOAD_SET_MASS)
        self.assertGreater(mtow, pd.PACK_MASS + pd.M_PAYLOAD_EW)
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
                    msg="fischer26ele_%s.MTOW = %g but layer 1's mass items sum "
                        "to %g" % (tag, stated, mtow))


class TestOutputSanity(unittest.TestCase):
    """No NaN, no inf, no traceback in anything a module prints."""

    NONFINITE = (
        re.compile(r"(?<![A-Za-z0-9_.])nan(?![A-Za-z0-9_])", re.I),
        re.compile(r"(?<![A-Za-z0-9_.])[-+]?inf(?:inity)?(?![A-Za-z0-9_])(?!\.\s+[a-z])", re.I)  # not the abbreviation "inf. mass",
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
                findings.append("fischer26ele_%s.py output line %d prints %r: %s"
                                % (tag, line, tok, ctx[:70]))
        self.assertFalse(findings, "\n\n  " + "\n  ".join(findings) + "\n")

    def test_no_traceback_in_module_output(self):
        findings = []
        for tag in TAGS:
            text = module_output(tag).decode("utf-8", "replace")
            if "Traceback (most recent call last)" in text:
                findings.append("fischer26ele_%s.py printed a traceback" % tag)
        self.assertFalse(findings, "\n  " + "\n  ".join(findings))

    def test_every_module_prints_a_report(self):
        empty = [t for t in TAGS if not module_output(t).strip()]
        self.assertFalse(empty, "modules that print nothing: %s"
                                % ", ".join("fischer26ele_%s.py" % t for t in empty))

    def test_every_module_exits_zero(self):
        if MANIFEST_DATA:
            bad = ["fischer26ele_%s.py: %s" % (t, r["status"])
                   for t, r in sorted(MANIFEST_DATA["modules"].items())
                   if r["status"] != "OK"]
            self.assertFalse(bad, "the last build recorded failures:\n  "
                                  + "\n  ".join(bad))
            return
        bad = []
        for tag in TAGS:
            rc, _, err = run_module(tag)
            if rc != 0:
                bad.append("fischer26ele_%s.py exit %d: %s"
                           % (tag, rc, err.strip().splitlines()[-1:] or ""))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))


class TestFrozenParent(unittest.TestCase):
    """
    The 26E (revision 3) is frozen: `FROZEN-26E-MANIFEST.txt` pins every parent
    module by SHA-256 and nothing in it is edited. `build_all.py` runs
    `sha256sum -c` as step 0; this class is the same gate inside the suite, so a
    parent file that drifts fails the tests even if nobody ran the build.
    """

    @staticmethod
    def manifest_entries():
        """[(sha256, filename)] from the manifest, in file order."""
        entries = []
        with open(FROZEN_MANIFEST, encoding="utf-8") as fh:
            for raw in fh:
                line = raw.rstrip("\n")
                if not line.strip():
                    continue
                m = re.match(r"^([0-9a-fA-F]{64}) [ *](.+)$", line)
                if not m:
                    raise AssertionError("unparseable manifest line: %r" % line)
                entries.append((m.group(1).lower(), m.group(2)))
        return entries

    def test_manifest_exists_and_is_well_formed(self):
        self.assertTrue(os.path.exists(FROZEN_MANIFEST),
                        "FROZEN-26E-MANIFEST.txt is missing")
        entries = self.manifest_entries()
        self.assertGreater(len(entries), 0, "the frozen manifest lists no files")
        names = [n for _, n in entries]
        self.assertEqual(len(names), len(set(names)),
                         "the frozen manifest lists a file twice")

    def test_every_parent_file_matches_the_manifest(self):
        bad = []
        for want, name in self.manifest_entries():
            path = os.path.join(HERE, name)
            if not os.path.exists(path):
                bad.append("%s: MISSING (manifest sha256 %s)" % (name, want[:16]))
                continue
            with open(path, "rb") as fh:
                got = hashlib.sha256(fh.read()).hexdigest()
            if got != want:
                bad.append("%s: sha256 %s does not match the frozen %s"
                           % (name, got[:16], want[:16]))
        self.assertFalse(bad, (
            "\n\nThe frozen 26E parent has changed. Nothing in fischer26e_* may "
            "be edited;\nrecord a defect as an UPSTREAM FINDING in the derivative "
            "module instead.\n\n  ") + "\n  ".join(bad) + "\n")

    def test_every_parent_module_is_pinned(self):
        """A fischer26e_*.py that is not in the manifest is an unpinned parent."""
        pinned = {n for _, n in self.manifest_entries()}
        loose = [os.path.basename(p) for p in parent_module_paths()
                 if os.path.basename(p) not in pinned]
        self.assertFalse(loose, "parent modules the manifest does not pin: "
                                + ", ".join(loose))


class TestScopeRule(unittest.TestCase):
    """
    D7 (26ELE-SPEC.md section 3, house rule 14): the RF payload is integrated as
    a physical subsystem only — mass, electrical power per mode, heat, mounting,
    cabling, coexistence, hardware interlocks. No derivative module computes
    antenna gain, EIRP, jamming or J/S, DF accuracy or baseline, pointing or
    tracking, or a payload link range. Where a page states such a figure it is
    CITED with its ledger key.

    The scan is on TOKENS, not on raw text: code is checked strictly (a `def`
    with a forbidden name, an assignment to one, a call to one), while strings
    and comments are checked only for text that LOOKS like a definition or an
    assignment, and are allowed when the same string or comment says
    'out of scope' or 'CITED'.
    """

    FORBIDDEN = (r"eirp|antenna_gain|j_over_s|jam_range|df_accuracy|doa|"
                 r"pointing|tracking")
    NAME = r"\w*(?:%s)\w*" % FORBIDDEN
    RX_DEF = re.compile(r"def\s+(%s)" % NAME, re.I)
    RX_ASSIGN_TEXT = re.compile(r"(?<![\w.])(%s)\s*(?:[-+*/]?=)(?!=)" % NAME, re.I)
    RX_NAME = re.compile(r"^%s$" % NAME, re.I)
    ALLOW = re.compile(r"out[ -]of[ -]scope|CITED", re.I)

    # EXPLICIT, enumerated exceptions to the string-key rule (part 1b), as
    # (file basename, exact key). They exempt only that key used as a dict key
    # or a subscript in that file; any other key, file or position still fails.
    # EMPTY by the owner's D7 ruling (2026-10-06): the sys.C2_LINK keys were
    # renamed (radiated_power_dbm, ant_gain_dbi), so no exception is needed.
    # Any future entry needs its own user D7 ruling.
    D7_KEY_ALLOWLIST = frozenset()

    @classmethod
    def scan(cls, src, filename="<src>", allowlist=None):
        """Return a list of 'file:line  what' findings for one source text.
        `allowlist` defaults to D7_KEY_ALLOWLIST; pass frozenset() for none."""
        import io
        import tokenize
        findings = []

        # 1. code: AST — definitions, assignment targets, calls
        try:
            tree = ast.parse(src, filename=filename)
        except SyntaxError as e:
            return ["%s:%s  does not parse: %s" % (filename, e.lineno, e.msg)]

        def target_names(t):
            if isinstance(t, ast.Name):
                yield t.id, t.lineno
            elif isinstance(t, ast.Attribute):
                yield t.attr, t.lineno
            elif isinstance(t, (ast.Tuple, ast.List)):
                for e in t.elts:
                    yield from target_names(e)
            elif isinstance(t, ast.Starred):
                yield from target_names(t.value)

        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if cls.RX_NAME.match(n.name):
                    findings.append("%s:%d  defines `%s` — a forbidden payload-"
                                    "performance computation" % (filename, n.lineno, n.name))
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                tgts = (n.targets if isinstance(n, ast.Assign) else [n.target])
                for t in tgts:
                    for name, ln in target_names(t):
                        if cls.RX_NAME.match(name):
                            findings.append("%s:%d  assigns to `%s` — a forbidden "
                                            "payload-performance quantity"
                                            % (filename, ln, name))
            elif isinstance(n, ast.NamedExpr):
                if cls.RX_NAME.match(n.target.id):
                    findings.append("%s:%d  assigns to `%s`" % (filename, n.lineno, n.target.id))
            elif isinstance(n, ast.Call):
                f = n.func
                name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
                if name and cls.RX_NAME.match(name):
                    findings.append("%s:%d  calls `%s` — a forbidden payload-"
                                    "performance computation" % (filename, n.lineno, name))

        # 1b. code: forbidden names smuggled in as STRING CONSTANTS or keyword
        #     names — dict keys, subscripts, keyword arguments, getattr/setattr/
        #     hasattr/delattr attribute names, dict([(key, v)]) pairs. Docstrings
        #     and other free-standing strings are not in these positions and stay
        #     with the prose rules of part 2.
        allow = cls.D7_KEY_ALLOWLIST if allowlist is None else allowlist

        def key_hit(node, kind):
            if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                return
            key = node.value
            if not cls.RX_NAME.match(key):
                return
            if kind in ("dict key", "subscript") and (filename, key) in allow:
                return
            findings.append("%s:%d  uses `%s` as a %s — a forbidden payload-"
                            "performance quantity" % (filename, node.lineno, key, kind))

        for n in ast.walk(tree):
            if isinstance(n, ast.Dict):
                for k in n.keys:
                    if k is not None:
                        key_hit(k, "dict key")
            elif isinstance(n, ast.Subscript):
                key_hit(n.slice, "subscript")
            elif isinstance(n, ast.Call):
                for kw in n.keywords:
                    if kw.arg and cls.RX_NAME.match(kw.arg):
                        findings.append("%s:%d  passes keyword `%s` — a forbidden "
                                        "payload-performance quantity"
                                        % (filename, getattr(kw, "lineno", n.lineno), kw.arg))
                f = n.func
                fname = f.id if isinstance(f, ast.Name) else None
                if fname in ("getattr", "setattr", "hasattr", "delattr") \
                        and len(n.args) >= 2:
                    key_hit(n.args[1], "%s attribute name" % fname)
                elif fname == "dict":
                    for a in n.args:
                        for e in getattr(a, "elts", ()):
                            if isinstance(e, (ast.Tuple, ast.List)) and len(e.elts) == 2:
                                key_hit(e.elts[0], "dict() key")

        # 2. prose: strings and comments that look like a definition or an
        #    assignment are allowed only when they say 'out of scope' or 'CITED'
        try:
            toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
        except (tokenize.TokenError, IndentationError):
            toks = []
        fstring_depth = 0
        for tok in toks:
            ttype = tok.type
            if ttype == getattr(tokenize, "FSTRING_START", -1):
                fstring_depth += 1
            elif ttype == getattr(tokenize, "FSTRING_END", -1):
                fstring_depth -= 1
            if ttype in (tokenize.COMMENT, tokenize.STRING) or \
                    (ttype == getattr(tokenize, "FSTRING_MIDDLE", -1)):
                text = tok.string
                if cls.ALLOW.search(text):
                    continue
                for rx, what in ((cls.RX_DEF, "text that defines"),
                                 (cls.RX_ASSIGN_TEXT, "text that assigns")):
                    for m in rx.finditer(text):
                        ln = tok.start[0] + text[:m.start()].count("\n")
                        findings.append(
                            "%s:%d  %s `%s` in a string/comment that neither says "
                            "'out of scope' nor 'CITED'" % (filename, ln, what, m.group(1)))
        return sorted(set(findings))

    def test_no_forbidden_payload_computation_in_derivative_sources(self):
        findings = []
        for path in module_paths():
            with open(path, encoding="utf-8") as fh:
                src = fh.read()
            findings += self.scan(src, os.path.basename(path))
        self.assertFalse(findings, (
            "\n\nD7 (the scope rule): the RF payload is a physical subsystem "
            "only. These\nsources compute — or look as if they compute — a "
            "payload-performance figure\n(gain, EIRP, J/S, jamming or DF range or "
            "accuracy, pointing, tracking).\nDelete the computation, or cite the "
            "figure with its ledger key (CITED F.7A ...).\nSee 26ELE-NOT-IN-SCOPE.md."
            "\n\n  ") + "\n  ".join(findings) + "\n")

    # ── the scanner must be able to fail: a guard that cannot fire proves nothing

    def test_scanner_flags_each_forbidden_pattern(self):
        samples = {
            "def":        "def eirp_dbw(p, g):\n    return p + g\n",
            "def2":       "def compute_antenna_gain(d):\n    return d\n",
            "assign":     "j_over_s = 3.0\n",
            "assign-attr": "self.df_accuracy = 1.0\n",
            "tuple":      "a, jam_range = 1, 2\n",
            "aug":        "tracking_error += 1\n",
            "call":       "x = pointing_law(1)\n",
            "doa":        "def doa_estimate(x):\n    pass\n",
            "text-def":   '"""def jam_range(x): ... computed here"""\n',
            "text-assign": "# eirp = 40  (computed below)\n",
        }
        for label, src in sorted(samples.items()):
            self.assertTrue(self.scan(src, label),
                            "the scope scanner missed a forbidden %s: %r" % (label, src))

    def test_scanner_allows_cited_and_out_of_scope_prose(self):
        samples = {
            "cited-str":  'NOTE = "EIRP = 40 dBW (CITED F.7A)"\n',
            "oos-doc":    '"""def eirp_dbw() is out of scope: the integrator owns it."""\n',
            "oos-comment": "# antenna_gain = 12 dBi is OUT OF SCOPE (D7)\n",
            "plain-prose": 'S = "the pointing and tracking of the payload are the integrator\'s"\n',
            "unrelated":  "def mass_budget(x):\n    return x\n",
        }
        for label, src in sorted(samples.items()):
            self.assertEqual(self.scan(src, label), [],
                             "the scope scanner flagged allowed text (%s): %r" % (label, src))

    def test_scanner_flags_each_string_key_pattern(self):
        samples = {
            "dict-key":   'LINK = {"eirp_dbm": 40.0}\n',
            "dict-key2":  'x = {"mass": 1, "jam_range_km": 2}\n',
            "subscript":  'y = LINK["antenna_gain_dbi"]\n',
            "sub-store":  'LINK["j_over_s_db"] = 3\n',
            "kwarg":      'f(df_accuracy_deg=1.0)\n',
            "dict-kwarg": 'd = dict(pointing_err=0.1)\n',
            "dict-pairs": 'd = dict([("tracking_rate", 1)])\n',
            "getattr":    'v = getattr(obj, "eirp")\n',
            "setattr":    'setattr(obj, "doa_deg", 1)\n',
            "hasattr":    'hasattr(obj, "antenna_gain")\n',
        }
        for label, src in sorted(samples.items()):
            self.assertTrue(self.scan(src, label, frozenset()),
                            "the scope scanner missed a forbidden %s: %r" % (label, src))

    def test_string_key_rule_keeps_prose_exemptions(self):
        samples = {
            "docstring":  'def f():\n    """Returns the eirp_dbm of nothing."""\n',
            "mod-doc":    '"""antenna_gain and pointing are the integrator\'s."""\n',
            "comment":    "x = 1  # key 'eirp_dbm' would be out of scope\n",
            "comment2":   "# LINK['antenna_gain_dbi']\n",
            "value-str":  'NOTE = {"note": "eirp_dbm is CITED F.7A"}\n',
            "plain-keys": 'x = {"mass_kg": 1}; y = x["mass_kg"]; f(power_w=2)\n',
        }
        for label, src in sorted(samples.items()):
            self.assertEqual(self.scan(src, label, frozenset()), [],
                             "the scope scanner flagged allowed text (%s): %r" % (label, src))

    def test_key_allowlist_is_exact(self):
        sys_ = "fischer26ele_sys.py"
        self.assertEqual(self.D7_KEY_ALLOWLIST, frozenset(),
            "D7_KEY_ALLOWLIST must stay empty — every entry needs a user D7 ruling")
        # the old C2_LINK keys are flagged if reintroduced, in any position
        old = 'C2 = {"eirp_dbm": 1, "antenna_gain_dbi": 2}\nv = C2["eirp_dbm"]\n'
        self.assertEqual(len(self.scan(old, sys_)), 3)
        self.assertTrue(self.scan('C2 = {"antenna_gain_dbi": 1}\n', sys_))
        self.assertTrue(self.scan('f(eirp_dbm=1)\n', sys_))
        self.assertTrue(self.scan('getattr(o, "antenna_gain_dbi")\n', sys_))
        # the renamed keys are neutral and pass with no allowlist
        new = ('C2 = {"radiated_power_dbm": 1, "ant_gain_dbi": 2}\n'
               'v = C2["radiated_power_dbm"]\n')
        self.assertEqual(self.scan(new, sys_, frozenset()), [])
        # the mechanism still works: an explicit entry exempts only that
        # (file, key) as a dict key or subscript, nothing else
        allow = frozenset({(sys_, "eirp_dbm")})
        self.assertEqual(self.scan('C2 = {"eirp_dbm": 1}\n', sys_, allow), [])
        self.assertTrue(self.scan('C2 = {"eirp_dbm": 1}\n', "fischer26ele_pay.py", allow))
        self.assertTrue(self.scan('C2 = {"eirp_dbw": 1}\n', sys_, allow))
        self.assertTrue(self.scan('f(eirp_dbm=1)\n', sys_, allow))
        # the live sys source scans clean with no allowlist
        import os
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, sys_), encoding="utf-8") as fh:
            self.assertEqual(self.scan(fh.read(), sys_, frozenset()), [])

    def test_scope_scan_covers_every_derivative_module(self):
        self.assertGreater(len(module_paths()), 0, "scope scan has nothing to scan")


class TestPages(unittest.TestCase):
    """The generated pages are the published artefact. They must be clean."""

    FRONTMATTER_KEYS = {"id", "title", "cluster", "source", "status"}
    PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_.\[\]'\"()]*(?::[^{}]*)?\}")

    def page_for(self, tag):
        return os.path.join(OUT_DIR, "pages_fischer26ele_%s.md" % tag)

    def generator_tags(self):
        return sorted(set(tag_of(g) for g in generator_paths()))

    def test_generator_output_stays_inside_the_package(self):
        """
        The parent's pd and sd generators resolved OUT to `<here>/../../out`,
        outside the package, where it does not exist. build_all.py also rebinds
        OUT in a shim; this test is the permanent record of the bug and checks
        that no derivative generator reintroduces it.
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
            if "fischer26ele_%s.py" % tag not in body:
                bad.append("%s never names fischer26ele_%s.py"
                           % (os.path.basename(p), tag))
        self.assertFalse(bad, "\n  " + "\n  ".join(bad))


class TestLicence(unittest.TestCase):
    """
    An announcement containing `<!--<script` once blanked the site footer and
    deleted the proprietary notice with it, and the build printed OK. The licence
    line is therefore checked, not assumed. The chapter pages have never carried
    it — it lives at package level, so that is where this looks: the 26E-LE's own
    README.md and provable_claims.py (not the copies kept under parent/).
    """

    def test_readme_carries_the_licence(self):
        readme = os.path.join(HERE, "README.md")
        self.assertTrue(os.path.exists(readme),
                        "README.md (the 26E-LE package README) is missing")
        body = open(readme, encoding="utf-8").read()
        self.assertIn("Proprietary", body,
                      "README.md does not carry the proprietary notice line")
        self.assertIn("Fischer Ventures EOOD", body, "README.md does not name the rights holder")

    def test_provable_claims_carries_the_licence(self):
        path = os.path.join(HERE, "provable_claims.py")
        self.assertTrue(os.path.exists(path),
                        "provable_claims.py (the 26E-LE claims ledger) is missing")
        body = open(path, encoding="utf-8").read()
        self.assertIn("Proprietary", body,
                      "provable_claims.py does not carry the proprietary notice line")
        self.assertIn("Fischer Ventures EOOD", body,
                      "provable_claims.py does not name the rights holder")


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

    # Categories covering the aircraft this package designs. "Fischer 26E" is a
    # prefix of "Fischer 26E-LE", so both the derivative's claims and any claim
    # about the frozen parent that the ledger carries are held to the rule.
    # Claims about other products (Lisa 26, Sten 26) have their own baselines.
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
            "Fischer 26E / 26E-LE claims that freeze a design number without declaring "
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
                findings.append("fischer26ele_%s.py exited %d on the second run"
                                % (tag, rc))
            elif digest != first[tag]:
                findings.append("fischer26ele_%s.py is NOT reproducible: run 1 "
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


class TestRevision8Port(unittest.TestCase):
    """The rev 8-11 ports: denial (nav), wind aloft (wind), flight-controller behaviour (modes),
    the flight-test plan (ftp), the ICD (icd). Class B of the HANDOVER: the code ported, the
    numbers re-derive from THIS package's layers."""

    @classmethod
    def setUpClass(cls):
        cls.pd = import_module("pd")
        cls.nav = import_module("nav")
        cls.wind = import_module("wind")
        cls.modes = import_module("modes")
        cls.ftp = import_module("ftp")
        cls.ops = import_module("ops")

    def test_no_autonomous_action_leads_home(self):
        """Operator decision 2026-11-01: a return to home gives the launch team away."""
        rows = dict((r[0], r[1]) for r in self.nav.ARDU_POLICY_ROWS)
        self.assertEqual(rows["FS_SHORT_ACTN"], self.nav.AP_FS_CONTINUE)
        self.assertEqual(rows["FS_LONG_ACTN"], self.nav.AP_FS_CONTINUE)
        self.assertGreaterEqual(rows["RALLY_TOTAL"], 1)
        mr = dict((r[0], r[1]) for r in self.modes.MODE_ROWS)
        self.assertEqual(mr["FENCE_ACTION"], self.modes.AP_FENCE_ACTION_RTL)
        for _ev, _det, act, _by, _cost in self.modes.FAILSAFES:
            self.assertFalse("home" in act.lower() and "never" not in act.lower(), act)

    def test_denial_chains_ordered_and_the_aircraft_has_no_camera(self):
        nav = self.nav
        self.assertGreater(nav.DR_SIGMA_SORTIE_M, nav.DR_SIGMA_STATION_M)
        self.assertLess(nav.VIO_SIGMA_STATION_M, nav.DR_SIGMA_OUTAGE_M)
        self.assertGreater(nav.T_DEPLOY_CEILING_S, nav.T_SORTIE_S)
        self.assertFalse(nav.NAV_CAMERA_IN_LAYER1, "layer 1 carries no camera: DR is the floor")
        for erp in nav.JAMMER_ERP_W:
            self.assertLess(nav.STANDOFF_CRPA_M[erp], nav.STANDOFF_BARE_M[erp])

    def test_wind_reproduces_ops_in_calm_air_and_costs_station_in_wind(self):
        wind, ops = self.wind, self.ops
        self.assertEqual(wind.FLEET_CALM["fleet"], ops.N_AC_FLEET)
        self.assertAlmostEqual(wind.T_STATION_CALM_H, ops.T_STATION_H, places=6)
        self.assertLess(wind.T_STATION_CMAX_H, wind.T_STATION_ORBIT_CALM_H)
        self.assertLess(wind.W_HOLD_CRUISE, wind.V_CRUISE_TAS)
        self.assertLessEqual(wind.BANK_HOLD_MAX_DEG, wind.PHI_MAX_DEG)
        self.assertIn("PLACEHOLDER", wind.CLIMATOLOGY_BASIS)

    def test_modes_rows_written_and_the_overlay_rc_stays_out(self):
        modes = self.modes
        names = [r[0] for r in modes.MODE_ROWS]
        self.assertEqual(len(names), len(set(names)))
        self.assertFalse(set(names) & set(r[0] for r in self.nav.ARDU_POLICY_ROWS))
        mr = dict((r[0], r[1]) for r in modes.MODE_ROWS)
        self.assertEqual(mr["THR_FAILSAFE"], modes.AP_THR_FAILSAFE_OFF)
        self.assertEqual(mr["ARMING_CHECK"] & modes.ARMING_BITS["gps_lock"], 0)
        for name, _v, _f, _s in modes.FLIGHT_TEST_ROWS:
            if name.startswith("RC"):
                self.assertNotIn(name, mr)

    def test_ftp_cell_gate_and_loss_probability(self):
        ftp = self.ftp
        self.assertTrue(any(p[0].startswith("G2") and "cell" in p[2] for p in ftp.PHASES))
        self.assertGreater(ftp.N_FLIGHTS, 0)
        self.assertTrue(0.0 < ftp.P_LOSS_PROGRAMME < 1.0)
        self.assertLess(ftp.V_D_EAS, ftp.V_FLUT_REQ_EAS)        # V_D is cleared on the GVT model, never flown
        self.assertEqual(ftp.LAMBDA_CAT, self.ftp.sysm.LAMBDA_CAT_LE)   # the loss rate is the LE's own FHA

    def test_port_claims_in_the_ledger_and_declare_their_snapshots(self):
        import provable_claims as pc
        new = [c for c in pc.CLAIMS if c.id.startswith(("LE_NAV_", "LE_WIND_", "LE_MODES_", "LE_CELL_"))]
        self.assertGreaterEqual(len(new), 5)
        self.assertTrue(any(c.snapshot_of for c in new))

    def test_requirements_register_builds_and_attributes_the_ported_ids(self):
        """The register is a NEW index tool for the 26E-LE. It builds, writes its file, and every NUMBERED
        requirement the six ported modules ISSUE (R-<TAG>-LE-<n>) is attributed to a module, not orphaned.
        The pre-existing 20 modules state many requirements in free prose the register cannot attribute, so a
        global zero-orphan check is not the right gate for this target (HANDOVER §4: the convention was never
        retrofitted to them); this test checks what the port is responsible for."""
        rr = importlib.import_module("requirements_register")
        cites, defs = rr.from_pages()
        st = rr.structured()
        ported = [r for r in cites if re.match(r"R-(NAV|WIND|MODES|FTP|ICD|CELL)-LE-\d", r)]
        self.assertTrue(ported, "no ported numbered requirement ids were cited")
        missing = sorted(r for r in ported if r not in st and r not in defs)
        self.assertEqual(missing, [], "ported requirement ids the register cannot attribute: %s" % missing)


class TestHoldPatternBooking(unittest.TestCase):
    """Revision 6: the station books carry the racetrack hold (legs along the wind, 20 deg turns), the orbit is the
    fallback, and the gimbal pad's orbit-induced rates are numbers in stab. One geometry across mass, ops, wind,
    modes and stab; the booked station is below revision 4's level figure and above the orbit's."""

    @classmethod
    def setUpClass(cls):
        cls.pd = import_module("pd")
        cls.mass = import_module("mass")
        cls.ops = import_module("ops")
        cls.wind = import_module("wind")
        cls.modes = import_module("modes")
        cls.stab = import_module("stab")

    def test_one_geometry_everywhere(self):
        mass, ops, wind, stab, modes = self.mass, self.ops, self.wind, self.stab, self.modes
        self.assertEqual(mass.ORBIT_BANK_DEG, ops.ORBIT_BANK_DEG)
        self.assertEqual(stab.ORBIT_BANK_DEG, mass.ORBIT_BANK_DEG)
        self.assertAlmostEqual(stab.ORBIT_R_M, mass.pattern(self.pd.V_CRUISE_DESIGN)["R"], places=9)
        self.assertAlmostEqual(stab.T_TURN_S, wind.T_TURN_S, places=9)
        self.assertAlmostEqual(wind.R_TURN_M, wind.R_ORBIT_M, places=9)
        self.assertAlmostEqual(modes.LEG_M, wind.LEG_CALM_M, places=9)
        self.assertAlmostEqual(ops.PATTERN_CALM["leg"] + 2 * ops.PATTERN_CALM["R"], ops.BAND_WIDTH_M, places=6)

    def test_booked_station_sits_between_level_and_orbit(self):
        mass, ops, wind = self.mass, self.ops, self.wind
        self.assertLess(mass.T_ONSTATION_ORBIT, mass.T_ONSTATION_COMPOSED)
        self.assertLess(mass.T_ONSTATION_COMPOSED, mass.T_ONSTATION_LEVEL)
        self.assertLess(ops.P_LEVEL_W, ops.P_STATION_W)
        self.assertLess(ops.P_STATION_W, ops.P_ORBIT_W)
        self.assertAlmostEqual(wind.P_RACETRACK_CALM_W, ops.P_STATION_W, places=6)
        self.assertAlmostEqual(ops.T_STATION_COMPOSED_H, mass.T_ONSTATION_COMPOSED, places=9)
        # the two polars (layer 1's in ops, prop's chain in mass) agree on the pattern debit to 2 %
        self.assertAlmostEqual(ops.P_STATION_W / ops.P_LEVEL_W, mass.P_STATION_LAP_W / mass.MISSION_ADOPTED["TRIM"]["P"], delta=0.02)
        # the floor is still not met, and the booking widened the gap against revision 4
        self.assertFalse(mass.TIME_FLOOR_MET)
        self.assertGreater(mass.T_FLOOR_H - mass.T_ONSTATION_COMPOSED, mass.T_FLOOR_H - mass.T_ONSTATION_LEVEL)

    def test_racetrack_beats_orbit_in_every_wind_it_fits(self):
        wind = self.wind
        for w, pat, p, t in wind.RACETRACK_TABLE:
            if pat["fits"]:
                self.assertGreater(t, wind.t_station(wind.V_CRUISE_TAS, w))
                self.assertLess(pat["leg"], wind.LEG_CALM_M + 1e-9)
        self.assertFalse(wind.racetrack(wind.V_CRUISE_TAS, wind.V_CRUISE_TAS)["fits"])

    def test_stab_orbit_rates_are_numbers_and_grow_with_wind(self):
        rows = self.stab.ORBIT_RATE_ROWS
        self.assertAlmostEqual(rows[0]["p_peak"], 0.0, places=6)
        for a, b in zip(rows, rows[1:]):
            self.assertLess(a["p_rms"], b["p_rms"])
            self.assertLess(a["bank_max"], b["bank_max"])
        self.assertTrue(any("ORBIT_RATE_ROWS" in x for x in self.stab.NOT_COVERED))

    def test_modes_state_and_requirement(self):
        modes = self.modes
        self.assertIn("RACETRACK", modes.STATES[5][1])
        self.assertIn("R-MODES-LE-9", [r[0] for r in modes.REQUIREMENTS])
        self.assertIn("R-WIND-LE-6", [r[0] for r in self.wind.REQUIREMENTS])
        self.assertIn("R-WIND-LE-7", [r[0] for r in self.wind.REQUIREMENTS])
        self.assertEqual(len(modes.PATTERN_STATES), 4)


class TestCellMeasurementPort(unittest.TestCase):
    """Revision 11 port: the cell measurement specification (cell) and its reducer."""

    @classmethod
    def setUpClass(cls):
        cls.pd = import_module("pd")
        cls.cell = import_module("cell")
        cls.ops = import_module("ops")

    def test_fade_budget_is_the_energy_margin_and_the_floor_is_not_met(self):
        cell, ops = self.cell, self.ops
        self.assertAlmostEqual(cell.t_station_at(1.0), ops.T_STATION_COMPOSED_H, places=6)
        self.assertGreater(cell.FRAC_AT_FLOOR, 1.0)       # the floor needs more than the pack carries
        self.assertLess(cell.FADE_BUDGET_FLOOR, 0.0, "the composed aircraft is under the page floor (R-mass-LE-5)")
        self.assertGreater(cell.FLOOR_DEFICIT_MIN, 0.0)

    def test_profile_has_no_payload_burst(self):
        cell = self.cell
        self.assertLess(cell.I_CLIMB_CELL_A, cell.I_RATED_A)
        self.assertFalse(any("relay" in (t[3] + t[5] + t[6]).lower() for t in cell.TESTS))

    def test_every_test_names_what_it_replaces(self):
        for tid, p, n, cond, read, acc, repl in self.cell.TESTS:
            self.assertTrue(repl.strip(), tid)
            self.assertGreater(n, 0, tid)

    def test_reducer_runs_on_a_synthetic_file_and_recovers_known_values(self):
        import csv, tempfile
        rows = []
        for c in range(2):
            rows.append(dict(test="C1", cell_id="c%d" % c, lot=1, T_C=25, SOC="", I_A="", V="", t_s="", mass_g=62.0))
            for i in range(51):
                rows.append(dict(test="C2", cell_id="c%d" % c, lot=1, T_C=25, SOC="", I_A=1.28, V=4.1 - 1.6 * i / 50, t_s=i * 360, mass_g=""))
            for T, R in ((25, 0.02), (5, 0.036)):
                rows.append(dict(test="C4", cell_id="c%d" % c, lot=1, T_C=T, SOC=50, I_A=0.0, V=3.65, t_s=0, mass_g=""))
                rows.append(dict(test="C4", cell_id="c%d" % c, lot=1, T_C=T, SOC=50, I_A=4.6, V=3.65 - 4.6 * R, t_s=10, mass_g=""))
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as f:
            w = csv.DictWriter(f, fieldnames="test,cell_id,lot,T_C,SOC,I_A,V,t_s,mass_g".split(","))
            w.writeheader()
            w.writerows(rows)
            path = f.name
        try:
            out = subprocess.run([sys.executable, os.path.join(HERE, "cell_bench_reduce.py"), path],
                                 capture_output=True, text=True, timeout=120, env=_env()).stdout
        finally:
            os.unlink(path)
        self.assertIn("BASELINE_CELL['Ah']", out)
        self.assertIn("R_COLD_FACTOR", out)
        ah = float([l for l in out.splitlines() if l.startswith("BASELINE_CELL['Ah']")][0].split()[1])
        self.assertAlmostEqual(ah, 6.4, places=2)
        rcf = float([l for l in out.splitlines() if "R_COLD_FACTOR" in l][0].split()[-3])
        self.assertAlmostEqual(rcf, 1.8, places=2)


# ═══════════════════════════════════════════════════════════════════ runner

def main():
    argv = [a for a in sys.argv if a != "--fast"]
    print("Fischer 26E-LE regression suite")
    print("  modules discovered : %s" % ", ".join(TAGS))
    print("  build manifest     : %s"
          % ("fresh — module output reused" if MANIFEST_DATA
             else "absent or stale — modules will be run by this suite"))
    print("  mode               : %s" % ("--fast" if FAST else "full"))
    print()
    unittest.main(argv=argv, verbosity=2)


if __name__ == "__main__":
    main()
