#!/usr/bin/env python3
"""
requirements_register.py — the single register of every R-<TAG>-<n> the package issues.

The modules issue requirements one file at a time (a `REQUIREMENTS` list where the
module has one; a printed `R-...` line where it does not) and `sys` keeps a compliance
matrix for 41 of them. Nothing lists them all. This script does, from the GENERATED
pages in out/ (so it runs in seconds and needs no module import) and from the
structured lists of the modules that have them (imported only for their lists):

    python3 requirements_register.py            # writes out/Fischer26E - Requirements Register.md, prints the counts
    python3 requirements_register.py --check    # exit 1 if a page cites an ID nobody issues (none at rev 8)

For every ID: the issuing module(s) (the page whose listing defines it, i.e. where the ID
starts a line or follows "R-... [owner]"), the owner as the module states it, the one-line
text, sys's compliance verdict where the matrix has one, the flight-test phase (`ftp`)
that names it, and the pages that cite it. The register is a view: the modules stay the
authority, and a disagreement between them is reported, not resolved.

Pure stdlib. Deterministic. Reads out/Fischer26E - Chapter *.md; run build_all.py first.
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out")
OUT = os.path.join(OUT_DIR, "Fischer26E - Requirements Register.md")
ID_RE = re.compile(r"\bR-[A-Z]+-[0-9A-Z]+(?:-[0-9A-Z]+)*\b")
sys.path.insert(0, HERE)


def pages():
    return sorted(glob.glob(os.path.join(OUT_DIR, "Fischer26E - Chapter *.md")))


def tag_of(path):
    return os.path.basename(path)[len("Fischer26E - Chapter "):-3].lower()


def structured():
    """(id -> dict) from modules that export a REQUIREMENTS list, in a known shape."""
    import importlib
    import io
    import contextlib
    found = {}
    for path in sorted(glob.glob(os.path.join(HERE, "fischer26e_*.py"))):
        tag = os.path.basename(path)[len("fischer26e_"):-3]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                m = importlib.import_module("fischer26e_" + tag)
        except Exception as e:                      # a module that will not import is reported by test_26e
            print(f"  (skipped {tag}: {type(e).__name__})")
            continue
        rows = getattr(m, "REQUIREMENTS", None) or getattr(m, "ENV_REQUIREMENTS", None)
        if not rows:
            continue
        for r in rows:
            if not isinstance(r, (tuple, list)) or not r:
                continue
            rid = str(r[0])
            if not ID_RE.fullmatch(rid):
                continue
            if len(r) >= 4:
                owner, status, text = str(r[1]), str(r[2]), str(r[3])
            elif len(r) == 3:
                owner, status, text = str(r[1]), "", str(r[2])
            else:
                owner, status, text = "", "", str(r[1])
            d = found.setdefault(rid, dict(issuers=[], owner="", status="", text=""))
            d["issuers"].append(tag)
            d["owner"] = d["owner"] or owner
            if tag == "sys" and status:
                d["status"] = status
            if not d["text"] or (tag != "sys" and len(text) > len(d["text"])):
                d["text"] = text
    return found


def from_pages():
    """id -> set of citing pages; and the first defining line per id."""
    cites, defs = {}, {}
    for p in pages():
        tag = tag_of(p)
        with open(p, encoding="utf-8") as f:
            for line in f:
                for rid in ID_RE.findall(line):
                    cites.setdefault(rid, set()).add(tag)
                s = line.strip()
                m = ID_RE.match(s)
                if m and (s.startswith(m.group(0) + " ") or s.startswith(m.group(0) + "\t") or s.startswith(m.group(0) + ":")):
                    defs.setdefault(m.group(0), (tag, s[len(m.group(0)):].strip(" :-\t")[:220]))
                else:
                    # an id issued mid-line, "R-X-n: text" (dyn and flutter print several on one line)
                    for mm in re.finditer(r"(" + ID_RE.pattern + r"):\s", s):
                        defs.setdefault(mm.group(1), (tag, s[mm.end():].strip()[:220]))
    return cites, defs


def ftp_phases():
    """id -> ftp phase ids that name it, from the ftp page's phase table."""
    out = {}
    p = os.path.join(OUT_DIR, "Fischer26E - Chapter FTP.md")
    if not os.path.exists(p):
        return out
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.startswith("| ") and re.match(r"\| [GRFO]\d", line):
                phase = line.split("|")[1].strip().split()[0]
                for rid in ID_RE.findall(line):
                    out.setdefault(rid, []).append(phase)
    return out


def main():
    check = "--check" in sys.argv
    st = structured()
    cites, defs = from_pages()
    phases = ftp_phases()
    ids = sorted(set(st) | set(defs) | set(cites), key=lambda s: (s.split("-")[1], len(s), s))
    rows = []
    orphans, uncited = [], []
    for rid in ids:
        d = st.get(rid, {})
        issuers = d.get("issuers") or ([defs[rid][0]] if rid in defs else [])
        text = d.get("text") or (defs[rid][1] if rid in defs else "")
        if not issuers:
            orphans.append(rid)
        if rid not in cites:
            uncited.append(rid)
        rows.append((rid, ", ".join(sorted(set(issuers))), d.get("owner", ""), d.get("status", ""),
                     ", ".join(phases.get(rid, [])), ", ".join(sorted(cites.get(rid, set()))), text.replace("|", "/")))
    tags = {}
    for r in rows:
        tags.setdefault(r[0].split("-")[1], []).append(r)
    n_status = {}
    for r in rows:
        n_status[r[3] or "(not in sys's matrix)"] = n_status.get(r[3] or "(not in sys's matrix)", 0) + 1
    lines = ["# Fischer 26E — requirements register (generated by requirements_register.py)", "",
             f"{len(rows)} requirement IDs across {len(tags)} tags, collected from the generated pages and the modules' "
             "`REQUIREMENTS` lists. The modules are the authority; this is the index. `status` is `sys`'s compliance "
             "verdict where its matrix carries the ID; `ftp` is the flight-test phase that names it; `cited by` lists "
             "every page in which the ID appears.", ""]
    lines.append("| status | count |\n|---|---:|")
    for k in sorted(n_status):
        lines.append(f"| {k} | {n_status[k]} |")
    lines.append("")
    if orphans:
        lines += [f"**Cited but issued by no module ({len(orphans)}):** " + ", ".join(orphans), ""]
    for tag in sorted(tags):
        lines += [f"## {tag} ({len(tags[tag])})", "",
                  "| id | issued by | owner | status | ftp | cited by | text |", "|---|---|---|---|---|---|---|"]
        for rid, iss, own, status, ph, cit, text in tags[tag]:
            lines.append(f"| {rid} | {iss} | {own} | {status} | {ph} | {cit} | {text} |")
        lines.append("")
    lines.append("Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.")
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {OUT}: {len(rows)} IDs, {len(tags)} tags; status counts: "
          + ", ".join(f"{k} {v}" for k, v in sorted(n_status.items())))
    if orphans:
        print(f"  cited but issued by no module: {len(orphans)}: " + ", ".join(orphans[:20]))
    if check and (orphans or uncited):
        sys.exit(1)


if __name__ == "__main__":
    main()
