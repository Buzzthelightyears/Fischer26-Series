#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter DWG.md from fischer26e_dwg.py (revision 12)."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_dwg as dwg

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter DWG.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dwg.main()
    return buf.getvalue()


def main():
    listing = capture()
    reqs = "\n".join(f"- **{t}** [{ch}] {what}" for t, ch, what in dwg.REQUIREMENTS)
    asm = "\n".join(f"- {a}: {why}" for a, why in dwg.ASSUMPTIONS)
    sheets = "\n".join(f"| 26E-DWG-{sh.number} | 1:{sh.scale:g} | {sh.title} |" for sh in (b() for b in dwg.SHEET_BUILDERS))
    files = ", ".join(f"`out/dwg/{f}`" for f in dwg.OUTPUT_FILES)
    md = f"""<a id="fischer26e-dwg"></a>
<!-- page: /chapters/fischer26e-dwg.html | slug: fischer26e-dwg -->

```yaml
id: "F.E-DWG"
title: Fischer 26E — The drawing set and the parametric CAD source
cluster: FISCHER26
source: /chapters/fischer26e-dwg.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-LOFT", "F.E-SYS"]
related: ["F.E-WIRE", "F.E-ICD", "F.E-MFG"]
influences: []
status: reference
trl: 2
owner: "{dwg.OWNER_LINE}"
```

## Fischer 26E — The drawing set and the parametric CAD source

*Source page:* `/chapters/fischer26e-dwg.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-DWG
*Owner:* {dwg.OWNER_LINE}
*Summary:* Five A3 sheets at stated scales (general arrangement, wing, pod, tail, sections) with dimensions and a title block, an index, and `Fischer26E - Parametric Model.scad`, every coordinate from the loft, `sd` and `sys`. Computed by `fischer26e_dwg.py`; this page is generated from it.

> **KEY TAKEAWAY:** The sheets are a geometry record, not a release drawing: span {dwg.B*1e3:.0f} mm, length {dwg.L_OVERALL*1e3:.0f} mm, pod {dwg.L_POD*1e3:.0f} mm, {len(dwg.FRAMES)} pod frames; the SCAD source gives the pod as {dwg.SCAD_RINGS} x {dwg.SCAD_RING_PTS} points and each wing half as {dwg.SCAD_WING_STATIONS + 1} airfoil stations. Tolerances, tooling surfaces and ply drops are not on them (R-DWG-1..3).

### Sheets

| sheet | scale | title |
|---|---|---|
{sheets}

Files: {files}.

### Requirements

{reqs}

### Assumptions (not derived or cited)

{asm}

### Listing
```
{listing}
```
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
