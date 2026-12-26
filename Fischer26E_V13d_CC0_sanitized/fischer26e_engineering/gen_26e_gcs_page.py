#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter GCS.md from fischer26e_gcs.py (revision 12)."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_gcs as gcs

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter GCS.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        gcs.main()
    return buf.getvalue()


def main():
    listing = capture()
    reqs = "\n".join(f"- **{t}** [{ch}] {what}" for t, ch, what in gcs.REQUIREMENTS)
    asm = "\n".join(f"- {a}: {why}" for a, why in gcs.ASSUMPTIONS)
    seats = "\n".join(f"| {s_} | {r} | {', '.join(c) if c else '-'} | {w} |" for s_, r, c, w in gcs.SEATS)
    links = "\n".join(f"| {n} | {c} | {t} | {k} | {w} |" for n, c, t, k, w in gcs.LINKS)
    disp = "\n".join(f"| {p} | {s_} | {b} |" for p, s_, b in gcs.DISPLAYS)
    md = f"""<a id="fischer26e-gcs"></a>
<!-- page: /chapters/fischer26e-gcs.html | slug: fischer26e-gcs -->

```yaml
id: "F.E-GCS"
title: Fischer 26E — The ground control station definition
cluster: FISCHER26
source: /chapters/fischer26e-gcs.html
depends_on: ["F.E-SYS", "F.E-OPS", "F.E-ICD", "F.E-MODES", "F.E-NAV", "F.E-AJ"]
related: ["F.E-HARD", "F.E-RELAY"]
influences: []
status: reference
trl: 2
owner: "{gcs.OWNER_LINE}"
```

## Fischer 26E — The ground control station definition

*Source page:* `/chapters/fischer26e-gcs.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-GCS
*Owner:* {gcs.OWNER_LINE}
*Summary:* The station every earlier module names and none defines: the links that terminate at it, the five seats and which of `modes`' fifteen commands each may issue, the eight display pages, the power and mast, the emission discipline, and the ASSUMED set-up times. Computed by `fischer26e_gcs.py`; this page is generated from it.

> **KEY TAKEAWAY:** {gcs.N_SEATS} seats own the {len(gcs.COMMAND_IDS)} commands of `modes` between them with no overlap; the C2 link reaches {gcs.D_HORIZON_M/1e3:.0f} km to the station height from a {gcs.H_MAST_M:.0f} m mast but is rear-area only; the station is a fleet mesh node and goes silent with the aircraft. No function returns the aircraft to the launch site (R-GCS-3). Set-up {gcs.T_SETUP_MIN:.0f} min and the {gcs.KIT_KG:.0f} kg kit are ASSUMED (R-GCS-1).

### Seats and commands

| seat | role | commands | watches |
|---|---|---|---|
{seats}

### Links at the station

| link | carrier | terminates at | carries | when |
|---|---|---|---|---|
{links}

### Display pages

| page | must show | demanded by |
|---|---|---|
{disp}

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
