#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
═══════════════════════════════════════════════════════════════════════════════
 BUILD ALL — Fischer 26E-LE design package
 Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.

 WHAT THIS IS
   One command that builds the whole 26E-LE package.

   Step 0 runs `sha256sum -c FROZEN-26E-MANIFEST.txt`. Any line that is not OK
   (or a missing manifest, or a missing sha256sum) fails the build before
   anything else runs. The frozen parent modules (`fischer26e_*`) are NOT built
   here: they are pinned by that manifest and only imported.

   It then discovers every derivative analysis module (`fischer26ele_*.py`) and
   every page generator (`gen_26ele_*_page.py`) by GLOBBING the source
   directory, orders them by their real import dependencies (an import of a
   `fischer26ele_<tag>` sibling is an edge; an import of `fischer26e_*` is
   ignored), runs each one in its own interpreter, captures exit code,
   wall time, stdout size and self-check result, writes every page into
   `out/`, and prints a fixed-width build summary.

 WHAT THIS IS NOT
   It is not a test suite (that is `test_26ele.py`) and it is not a linter. It
   proves that the package RUNS and PRODUCES its pages; it does not prove the
   numbers are right.

 WHY IT FAILS LOUDLY
   `26E-COMPLETION-STATUS.md` records a build that "printed OK" while a broken
   announcement had blanked the site footer, deleted the licence notice and
   killed the site JavaScript. A build that hides a failure is the specific
   defect this file exists to avoid. So:

     * any non-zero exit code                        → BUILD FAILS
     * any traceback on stderr, even with rc 0       → BUILD FAILS
     * `nan` / `inf` anywhere in a module's listing  → BUILD FAILS
     * a page that was not written, or written empty → BUILD FAILS
     * an unformatted `{...}` placeholder in a page  → BUILD FAILS
     * zero modules discovered                       → BUILD FAILS
     * a selfcheck() that exists but does not pass   → BUILD FAILS

   Anything that is merely *missing* rather than *wrong* (a module with no
   selfcheck(), a generator with no module) is reported as WARN, is listed
   again in the footer, and does not by itself fail the build.

 THE `../../out` GENERATOR BUG — how it is handled here, and why
   The parent's `gen_26e_pd_page.py` and `gen_26e_sd_page.py` resolved output to
   `<here>/../../out/…`, which is outside this directory and does not exist,
   so running them directly raises FileNotFoundError. Both files are
   layer-1/layer-2 sources that this harness is not allowed to edit.

   The fix used here is PASS A PATH, not copy-after-the-fact: every generator
   is launched through a small in-process shim (`_GEN_SHIM`) that imports the
   generator as a module, rebinds its module-level `OUT` (and `OUTDIR` /
   `OUT_DIR`, whichever it uses) to `<here>/out/<basename>`, creates the
   directory, and then calls its `main()`. Nothing on disk is edited, the
   generator's own prose and formatting code is untouched, and the shim is
   uniform — it applies to all eleven generators, so a generator that already
   resolves `out/` correctly is unaffected by it. The alternative (let it
   write to `/out` and copy the file back) would need a directory outside the
   package and would leave the escape-the-package behaviour in place.

 USAGE
   python3 build_all.py              # full build, exits non-zero on any failure
   python3 build_all.py --list       # print discovered build order and stop
                                     # (does not run the manifest check)
   python3 build_all.py --modules-only
   python3 build_all.py --quiet      # summary table only, no per-step chatter

 OUTPUTS
   out/pages_fischer26ele_<tag>.md   the generated pages
   out/build/<tag>.stdout.txt        each module's captured listing
   out/build_manifest.json           machine-readable result of this build
                                     (test_26ele.py reads it so it does not have
                                     to re-run the slow modules)

 Pure stdlib. Deterministic: PYTHONHASHSEED is pinned, the build order is a
 stable topological sort, and no timestamp is written into any page.
═══════════════════════════════════════════════════════════════════════════════
"""

import argparse
import ast
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out")
BUILD_DIR = os.path.join(OUT_DIR, "build")
MANIFEST = os.path.join(OUT_DIR, "build_manifest.json")

MODULE_GLOB = "fischer26ele_*.py"
GEN_GLOB = "gen_26ele_*.py"
MOD_PREFIX = "fischer26ele_"
GEN_PREFIX = "gen_26ele_"
FROZEN_MANIFEST = os.path.join(HERE, "FROZEN-26E-MANIFEST.txt")

# A module gets this long before the build calls it hung. The slowest module in
# the package at the time of writing runs in ~40 s.
TIMEOUT_S = 900

# Strings that must never appear in a module listing or a generated page.
# The lookbehind lets `V_inf` and `F_inf` through — those are symbol names for
# freestream conditions, not printed floats. The `->inf` / `→ inf` exemption
# below lets a stated mathematical limit through for the same reason; a bare
# `inf` in a numeric column is still a failure.
BAD_OUTPUT = (
    re.compile(r"(?<![A-Za-z0-9_.])nan(?![A-Za-z0-9_])", re.I),
    re.compile(r"(?<![A-Za-z0-9_.])[-+]?inf(?:inity)?(?![A-Za-z0-9_])(?!\.\s+[a-z])", re.I)  # not the abbreviation "inf. mass",
)
LIMIT_NOTATION = re.compile(r"(?:->|-&gt;|→|\bto)\s*[-+]?$", re.I)
TRACEBACK = re.compile(r"Traceback \(most recent call last\)")
# An f-string that was never interpolated, e.g. a literal "{pd.MTOW:.1f}"
PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_.\[\]'\"()]*(?::[^{}]*)?\}")


# ───────────────────────────────────────────────────────── shim for generators

_GEN_SHIM = r"""
import importlib, os, sys
here = sys.argv[1]
name = sys.argv[2]
sys.path.insert(0, here)
g = importlib.import_module(name)
# Rebind every output path the generator declared, so nothing escapes the
# package directory.  a generator that resolves OUT outside the package is pulled back to
# '<here>/out'; one that already uses '<here>/out' is unaffected.
outdir = os.path.join(here, "out")
os.makedirs(outdir, exist_ok=True)
for attr in ("OUTDIR", "OUT_DIR"):
    if hasattr(g, attr):
        setattr(g, attr, outdir)
if hasattr(g, "OUT"):
    original = os.path.normpath(os.path.abspath(g.OUT))
    fixed = os.path.join(outdir, os.path.basename(g.OUT))
    if original != os.path.normpath(fixed):
        sys.stderr.write("BUILD-SHIM: redirected %s OUT\n    from %s\n      to %s\n"
                         % (name, original, fixed))
    g.OUT = fixed
g.main()
"""


# ───────────────────────────────────────────────────────────────── discovery

def _tag_of_module(path):
    return os.path.basename(path)[len(MOD_PREFIX):-len(".py")]


def _tag_of_generator(path):
    base = os.path.basename(path)[len(GEN_PREFIX):-len(".py")]
    return base[:-len("_page")] if base.endswith("_page") else base


def discover():
    """Glob the source directory. Nothing here is hardcoded to a module list."""
    modules = sorted(glob.glob(os.path.join(HERE, MODULE_GLOB)))
    gens = sorted(g for g in glob.glob(os.path.join(HERE, GEN_GLOB))
                  if os.path.basename(g) != os.path.basename(__file__))
    return modules, gens


def module_deps(path, known_tags):
    """Which sibling fischer26ele_* modules does this file import? Static, no exec.

    Imports of the frozen parent (fischer26e_*) are not edges: the parent is not
    built here. The prefix test is on "fischer26ele_", which "fischer26e_pd"
    does not match.
    """
    try:
        tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    except SyntaxError:
        return set(), "SyntaxError"
    deps = set()
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module]
        for n in names:
            root = n.split(".")[0]
            if root.startswith(MOD_PREFIX):
                tag = root[len(MOD_PREFIX):]
                if tag in known_tags:
                    deps.add(tag)
    return deps, None


def toposort(tags, deps_of):
    """Stable topological sort: dependencies first, ties broken alphabetically."""
    ordered, placed = [], set()
    remaining = sorted(tags)
    while remaining:
        ready = [t for t in remaining if deps_of.get(t, set()) <= placed]
        if not ready:
            # Import cycle, or a dependency on a module that failed to parse.
            # Do not hide it: emit the rest alphabetically and let the caller warn.
            ordered.extend(remaining)
            return ordered, remaining
        for t in ready:
            ordered.append(t)
            placed.add(t)
            remaining.remove(t)
    return ordered, []


# ─────────────────────────────────────────────────────────────────── running

def _env():
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"        # byte-identical output between runs
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONWARNINGS"] = "default"
    env.pop("PYTHONSTARTUP", None)
    return env


def run(argv, label):
    """Run a subprocess, return (rc, stdout, stderr, seconds)."""
    t0 = time.time()
    try:
        p = subprocess.run(argv, cwd=HERE, env=_env(), timeout=TIMEOUT_S,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, b"", ("TIMEOUT after %d s in %s" % (TIMEOUT_S, label)).encode(), \
            time.time() - t0
    return rc, out, err, time.time() - t0


def selfcheck_status(path, rc):
    """
    PASS-in-main is free: the house rules require main() to call selfcheck() and
    require the file to fail loudly when an assert fires, so rc == 0 on a module
    whose main() calls selfcheck() IS the selfcheck passing.  A selfcheck that
    exists but is not wired into main() is run separately below.
    """
    try:
        tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    except SyntaxError:
        return "UNPARSEABLE", False
    defined = any(isinstance(n, ast.FunctionDef) and n.name == "selfcheck"
                  for n in tree.body)
    if not defined:
        return "ABSENT", False
    called = False
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == "main":
            for x in ast.walk(n):
                if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) \
                        and x.func.id == "selfcheck":
                    called = True
    if called:
        return ("PASS" if rc == 0 else "FAIL"), False
    return "NOT-IN-MAIN", True      # second element: needs a separate run


def run_detached_selfcheck(tag):
    code = ("import sys; sys.path.insert(0, %r); "
            "import fischer26ele_%s as m; m.selfcheck()" % (HERE, tag))
    rc, _, err, _ = run([sys.executable, "-c", code], "selfcheck:" + tag)
    return ("PASS" if rc == 0 else "FAIL"), err.decode("utf-8", "replace")


def nonfinite_hits(text):
    """Every printed nan/inf, minus stated mathematical limits like 'k -> inf'."""
    hits = []
    for rx in BAD_OUTPUT:
        for m in rx.finditer(text):
            if LIMIT_NOTATION.search(text[max(0, m.start() - 10):m.start()]):
                continue
            hits.append((text[:m.start()].count("\n") + 1, m.group(0),
                         text[max(0, m.start() - 40):m.end() + 10]
                         .splitlines()[-1].strip()))
    return hits


def frontmatter_problems(body):
    """
    The package's page convention (see pages_fischer26ele_sd.md): an anchor, an
    HTML source comment, then a fenced ```yaml block — not a `---` block.
    """
    head = "\n".join(body.splitlines()[:40])
    m = re.search(r"```yaml\n(.*?)\n```", head, re.S)
    if not m:
        return ["no ```yaml frontmatter block in the first 40 lines"]
    keys = set(re.findall(r"^([a-z_]+):", m.group(1), re.M))
    missing = {"id", "title", "cluster", "source", "status"} - keys
    return ["frontmatter is missing %s" % ", ".join(sorted(missing))] if missing else []


def scan_output(text):
    """Return a list of complaints about a captured listing."""
    bad = []
    if TRACEBACK.search(text):
        bad.append("traceback in output")
    for line, tok, ctx in nonfinite_hits(text)[:1]:
        bad.append("non-finite value %r at line %d: %s" % (tok, line, ctx[:60]))
    return bad


# ─────────────────────────────────────────────────────── step 0: frozen parent

def check_frozen():
    """
    Run `sha256sum -c FROZEN-26E-MANIFEST.txt` in the package directory.
    Returns (ok, n_ok, problems). Anything other than every line OK is a failure:
    a non-zero exit, a line not ending in OK, a missing manifest, a missing
    sha256sum, or a manifest with no OK lines at all.
    """
    if not os.path.exists(FROZEN_MANIFEST):
        return False, 0, ["FROZEN-26E-MANIFEST.txt is missing"]
    try:
        p = subprocess.run(["sha256sum", "-c", os.path.basename(FROZEN_MANIFEST)],
                           cwd=HERE, env=_env(), timeout=TIMEOUT_S,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, 0, ["sha256sum could not be run: %s" % e]
    lines = p.stdout.decode("utf-8", "replace").splitlines()
    n_ok = sum(1 for l in lines if l.rstrip().endswith(": OK"))
    problems = ["%s" % l.strip() for l in lines if not l.rstrip().endswith(": OK")]
    problems += [l.strip() for l in p.stderr.decode("utf-8", "replace").splitlines()
                 if l.strip()]
    if p.returncode != 0 and not problems:
        problems.append("sha256sum -c exited %d" % p.returncode)
    if n_ok == 0 and not problems:
        problems.append("manifest lists no files")
    return (p.returncode == 0 and not problems), n_ok, problems


# ──────────────────────────────────────────────────────────────────── report

W = 96


def rule(ch="─"):
    print(ch * W)


def human_bytes(n):
    return "%7d B" % n if n < 100000 else "%6.1f kB" % (n / 1000.0)


# ─────────────────────────────────────────────────────────────────────── main

def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the Fischer 26E-LE package.")
    ap.add_argument("--list", action="store_true",
                    help="print the discovered build order and exit")
    ap.add_argument("--modules-only", action="store_true",
                    help="run the analysis modules, skip the page generators")
    ap.add_argument("--quiet", action="store_true",
                    help="summary table only")
    args = ap.parse_args(argv)

    module_paths, gen_paths = discover()
    if not module_paths:
        print("BUILD FAILED: no %s found in %s" % (MODULE_GLOB, HERE))
        return 1

    tags = [_tag_of_module(p) for p in module_paths]
    by_tag = dict(zip(tags, module_paths))
    deps_of, unparseable = {}, []
    for t in tags:
        d, err = module_deps(by_tag[t], set(tags))
        deps_of[t] = d
        if err:
            unparseable.append(t)
    order, cyclic = toposort(tags, deps_of)

    gens_by_tag = {}
    for g in gen_paths:
        gens_by_tag.setdefault(_tag_of_generator(g), []).append(g)
    gen_order = [g for t in order for g in sorted(gens_by_tag.get(t, []))]
    orphan_gens = sorted(g for t, gs in gens_by_tag.items() if t not in by_tag
                         for g in gs)
    gen_order += orphan_gens

    if args.list:
        print("modules, in dependency order:")
        for t in order:
            d = ", ".join(sorted(deps_of[t])) or "-"
            print("  fischer26ele_%-10s  depends on: %s" % (t, d))
        print("generators, in the same order:")
        for g in gen_order:
            print("  " + os.path.basename(g))
        return 0

    os.makedirs(BUILD_DIR, exist_ok=True)

    print()
    rule("═")
    print("  FISCHER 26E-LE — FULL PACKAGE BUILD")
    print("  %d analysis modules, %d page generators, discovered by glob"
          % (len(order), len(gen_order)))
    rule("═")
    print()

    rows, failures, warnings = [], [], []

    # ---- step 0: the frozen parent -----------------------------------------
    frozen_ok, frozen_n, frozen_problems = check_frozen()
    print("  step 0  sha256sum -c FROZEN-26E-MANIFEST.txt ... %s (%d OK)"
          % ("OK" if frozen_ok else "FAIL", frozen_n))
    if not frozen_ok:
        for p in frozen_problems:
            print("        ! " + p)
            failures.append("frozen parent: " + p)
        print()
        rule("═")
        print("  BUILD FAILED — the frozen 26E parent does not match its manifest;"
              " nothing was built.")
        rule("═")
        manifest = {"schema": 1, "root": HERE, "order": [], "deps": {},
                    "modules": {}, "pages": {},
                    "frozen": {"ok": False, "files_ok": frozen_n,
                               "problems": frozen_problems},
                    "failures": failures, "warnings": warnings, "ok": False}
        with open(MANIFEST, "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2, sort_keys=True)
            fh.write("\n")
        return 1
    print()

    if unparseable:
        for t in unparseable:
            failures.append("fischer26ele_%s.py does not parse" % t)
    if cyclic:
        warnings.append("import cycle or unresolved dependency among: %s"
                        % ", ".join(sorted(cyclic)))
    if orphan_gens:
        warnings.append("generator with no matching module: %s"
                        % ", ".join(os.path.basename(g) for g in orphan_gens))
    ungenerated = sorted(t for t in order if t not in gens_by_tag)
    if ungenerated:
        warnings.append("module with no page generator, so it publishes no "
                        "page: %s"
                        % ", ".join("fischer26ele_%s.py" % t for t in ungenerated))

    # ---- modules -----------------------------------------------------------
    for t in order:
        path = by_tag[t]
        name = os.path.basename(path)
        if not args.quiet:
            print("  running %-34s ..." % name, end="", flush=True)
        rc, out, err, secs = run([sys.executable, path], name)
        text = out.decode("utf-8", "replace")
        etext = err.decode("utf-8", "replace")
        digest = hashlib.sha256(out).hexdigest()

        with open(os.path.join(BUILD_DIR, t + ".stdout.txt"), "wb") as fh:
            fh.write(out)

        problems = []
        if rc != 0:
            problems.append("exit code %d" % rc)
        if TRACEBACK.search(etext):
            problems.append("traceback on stderr")
        problems += scan_output(text)
        if not out.strip():
            problems.append("printed nothing")

        sc, needs_run = selfcheck_status(path, rc)
        if needs_run:
            sc, sc_err = run_detached_selfcheck(t)
            if sc == "FAIL":
                problems.append("selfcheck() failed: " + sc_err.strip().splitlines()[-1]
                                if sc_err.strip() else "selfcheck() failed")
        if sc == "FAIL":
            problems.append("selfcheck FAILED")
        if sc == "ABSENT":
            warnings.append("fischer26ele_%s.py defines no selfcheck() "
                            "(house rule 9)" % t)

        status = "OK" if not problems else "FAIL"
        if problems:
            failures.append("fischer26ele_%s.py: %s" % (t, "; ".join(problems)))
        rows.append(("module", name, status, secs, len(out), sc, digest))

        if not args.quiet:
            print("\r  %-42s %-4s %6.2f s  %s" % (name, status, secs,
                                                  human_bytes(len(out))))
            if problems:
                for p in problems:
                    print("        ! " + p)
                tail = [l for l in etext.strip().splitlines() if l.strip()][-4:]
                for l in tail:
                    print("        | " + l[:88])

    # ---- generators --------------------------------------------------------
    pages = {}
    if not args.modules_only:
        if not args.quiet:
            print()
        for g in gen_order:
            name = os.path.basename(g)
            modname = name[:-len(".py")]
            if not args.quiet:
                print("  running %-34s ..." % name, end="", flush=True)
            rc, out, err, secs = run(
                [sys.executable, "-c", _GEN_SHIM, HERE, modname], name)
            etext = err.decode("utf-8", "replace")

            problems = []
            if rc != 0:
                problems.append("exit code %d" % rc)
            if TRACEBACK.search(etext):
                problems.append("traceback on stderr")

            tag = _tag_of_generator(g)
            page = os.path.join(OUT_DIR, "pages_fischer26ele_%s.md" % tag)
            size = 0
            if os.path.exists(page):
                body = open(page, encoding="utf-8").read()
                size = len(body.encode("utf-8"))
                pages[tag] = page
                if size == 0:
                    problems.append("page written empty")
                problems += frontmatter_problems(body)
                problems += scan_output(body)
                ph = PLACEHOLDER.search(body)
                if ph:
                    problems.append("unformatted placeholder %r at line %d"
                                    % (ph.group(0)[:40],
                                       body[:ph.start()].count("\n") + 1))
            else:
                problems.append("no page at %s" % os.path.relpath(page, HERE))

            status = "OK" if not problems else "FAIL"
            if problems:
                failures.append("%s: %s" % (name, "; ".join(problems)))
            rows.append(("page", name, status, secs, size, "-", ""))

            if not args.quiet:
                redirected = "BUILD-SHIM" in etext
                print("\r  %-42s %-4s %6.2f s  %s%s"
                      % (name, status, secs, human_bytes(size),
                         "   [OUT redirected into out/]" if redirected else ""))
                if problems:
                    for p in problems:
                        print("        ! " + p)
                    tail = [l for l in etext.strip().splitlines()
                            if l.strip() and "BUILD-SHIM" not in l][-4:]
                    for l in tail:
                        print("        | " + l[:88])

    # ---- summary table -----------------------------------------------------
    print()
    rule("═")
    print("  BUILD SUMMARY")
    rule("═")
    print("  %-42s %-6s %9s %10s  %s"
          % ("step", "status", "runtime", "output", "selfcheck"))
    rule()
    for kind, name, status, secs, size, sc, _ in rows:
        print("  %-42s %-6s %7.2f s %10s  %s"
              % (name, status, secs, human_bytes(size), sc))
    rule()
    total_s = sum(r[3] for r in rows)
    n_ok = sum(1 for r in rows if r[2] == "OK")
    print("  %-42s %-6s %7.2f s %10s"
          % ("%d steps, %d OK, %d FAILED" % (len(rows), n_ok, len(rows) - n_ok),
             "", total_s, human_bytes(sum(r[4] for r in rows))))
    print()

    # ---- manifest ----------------------------------------------------------
    manifest = {
        "schema": 1,
        "root": HERE,
        "order": order,
        "deps": {t: sorted(deps_of[t]) for t in order},
        "modules": {},
        "pages": {t: os.path.relpath(p, HERE) for t, p in sorted(pages.items())},
        "frozen": {"ok": True, "files_ok": frozen_n, "problems": []},
        "failures": failures,
        "warnings": warnings,
        "ok": not failures,
    }
    for kind, name, status, secs, size, sc, digest in rows:
        if kind == "module":
            tag = _tag_of_module(name)
            manifest["modules"][tag] = {
                "file": name, "status": status, "seconds": round(secs, 3),
                "bytes": size, "selfcheck": sc, "sha256": digest,
                "stdout": os.path.relpath(
                    os.path.join(BUILD_DIR, tag + ".stdout.txt"), HERE),
                "source_mtime": os.path.getmtime(by_tag[tag]),
            }
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True)
        fh.write("\n")

    # ---- verdict -----------------------------------------------------------
    if warnings:
        print("  WARNINGS (missing, not wrong — these do not fail the build):")
        for w in warnings:
            print("    - " + w)
        print()
    if failures:
        rule("═")
        print("  BUILD FAILED — %d step(s) did not build clean:" % len(failures))
        for f in failures:
            print("    ✗ " + f)
        rule("═")
        print()
        return 1
    rule("═")
    print("  BUILD OK — frozen parent verified (%d files), %d modules ran clean, "
          "%d pages written to out/" % (frozen_n, len(order), len(pages)))
    print("  manifest: %s" % os.path.relpath(MANIFEST, HERE))
    rule("═")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
