#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter WIRE.md from fischer26e_wire.py (revision 12)."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_wire as wire

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter WIRE.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        wire.main()
    return buf.getvalue()


def main():
    listing = capture()
    reqs = "\n".join(f"- **{t}** [{ch}] {what}" for t, ch, what in wire.REQUIREMENTS)
    asm = "\n".join(f"- {a}: {why}" for a, why in wire.ASSUMPTIONS)
    files = ", ".join(f"`out/wire/{f}`" for f in wire.OUTPUT_FILES)
    md = f"""<a id="fischer26e-wire"></a>
<!-- page: /chapters/fischer26e-wire.html | slug: fischer26e-wire -->

```yaml
id: "F.E-WIRE"
title: Fischer 26E — The wiring schematic, the routing and the pin-outs
cluster: FISCHER26
source: /chapters/fischer26e-wire.html
depends_on: ["F.E-SYS", "F.E-ICD", "F.E-LOFT", "F.E-INSTALL"]
related: ["F.E-DWG", "F.E-AJ", "F.E-HARD"]
influences: []
status: reference
trl: 2
owner: "{wire.OWNER_LINE}"
```

## Fischer 26E — The wiring schematic, the routing and the pin-outs

*Source page:* `/chapters/fischer26e-wire.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-WIRE
*Owner:* {wire.OWNER_LINE}
*Summary:* The schematic (every run of `sys.HARNESS` between its endpoints), the routing on the pod from `sys.STATIONS`, and a pin-out per connector from `icd.DATA_LINKS`. Computed by `fischer26e_wire.py`; this page is generated from it.

> **KEY TAKEAWAY:** {len(wire.RUNS)} runs, {wire.N_CONDUCTORS} conductors, {wire.L_TOTAL_M:.0f} m of wire, AWG {wire.AWG_RANGE[0]}..{wire.AWG_RANGE[1]} plus signal; the loom mass is `sys`'s, not re-derived. The pin names are ASSUMED until the connector parts are chosen (R-WIRE-1): the pin-outs are a layout, not a build document.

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
