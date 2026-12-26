#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter SORA.md from fischer26e_sora.py (revision 12)."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_sora as sora

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter SORA.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sora.main()
    return buf.getvalue()


def main():
    listing = capture()
    reqs = "\n".join(f"- **{t}** [{ch}] {what}" for t, ch, what in sora.REQUIREMENTS)
    asm = "\n".join(f"- {a}: {why}" for a, why in sora.ASSUMPTIONS)
    opsrows = "\n".join(f"| {o['name']} | {o['density']} | {o['igrc']} | {o['credit']:+d} | {o['grc']} | {o['arc']} | {o['sail']} |" for o in sora.OPS)
    osos = "\n".join(f"| #{i:02d} | {t} | {sora.OSO_EVIDENCE.get(i, '-')} |" for i, t in enumerate(sora.OSO_TITLES, 1))
    md = f"""<a id="fischer26e-sora"></a>
<!-- page: /chapters/fischer26e-sora.html | slug: fischer26e-sora -->

```yaml
id: "F.E-SORA"
title: Fischer 26E — The safety case: SORA 2.5 ground and air risk
cluster: FISCHER26
source: /chapters/fischer26e-sora.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-REC", "F.E-FTP"]
related: ["F.E-MODES", "F.E-NAV", "F.E-GCS"]
influences: []
status: reference
trl: 2
owner: "{sora.OWNER_LINE}"
```

## Fischer 26E — The safety case: SORA 2.5 ground and air risk

*Source page:* `/chapters/fischer26e-sora.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-SORA
*Owner:* {sora.OWNER_LINE}
*Summary:* JARUS SORA 2.5 run on the aircraft as defined: the 8 m dimension column (span {sora.MAX_DIM_M:.2f} m, dive speed inside the {sora.SPEED_CAPS_M_S[sora.COL]:.0f} m/s cap), the intrinsic ground risk per population row, the canopy as M2, the initial air risk class per airspace environment, and the SAIL for the flight-test programme and a rural overwatch sortie. Tables CITED; densities and claimed robustness ASSUMED; OSO levels not transcribed. Computed by `fischer26e_sora.py`; this page is generated from it.

> **KEY TAKEAWAY:** The flight-test programme on a controlled ground area is SAIL {sora.OPS[0]['sail']} inside segregated airspace and SAIL {sora.OPS[1]['sail']} without it: above 500 ft AGL in class G the initial ARC is c, and that, not the ground, sets the SAIL. A rural overwatch sortie (< 50 /km2) with the canopy demonstrated is GRC {sora.OPS[2]['grc']}, ARC-c, SAIL {sora.OPS[2]['sail']}. The package offers no detect-and-avoid, so airspace segregation is the only air-risk lever it has (R-SORA-3). The theatre sortie is outside civil SORA and is not assessed.

### The determinations

| operation | density row | iGRC | credit | GRC | ARC | SAIL |
|---|---|---|---|---|---|---|
{opsrows}

### OSO evidence index (titles CITED; required levels per SAIL to be read from the SORA 2.5 main body)

| OSO | title | what the package holds |
|---|---|---|
{osos}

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
