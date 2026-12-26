#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter HARD.md from fischer26e_hard.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_hard as hard

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter HARD.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        hard.main()
    return buf.getvalue()


def main():
    listing = capture()
    deps = "\n".join(f"| {d} | {lost} | {by} | {st} |" for d, lost, by, st in hard.DEPENDENCIES)
    fit = "\n".join(f"| {i} | {kg:.3f} | {w:.1f} | {eur:,.0f} | {b} |" for i, db, kg, w, eur, b in hard.FULL_FIT)
    sized = "\n".join(f"| {n} | {s['m']:.2f} | {s['S']:.2f} | {s['b']:.2f} | 12S{s['strings']}P | {s['wh']:,.0f} | {s['hotel']:.1f} |"
                      for n, s in (("baseline (pd's fixed point, unfrozen)", hard.SIZED_BASE), ("hardened: full fit", hard.SIZED_HARD),
                                   ("silent-only ISR (emitters off, fit on)", hard.SIZED_SILENT)) if s)
    resist = "\n".join(f"| {n} | {hard.aj.so_txt(d, 1).strip()} |" for n, d in hard.RESIST)
    day = "\n".join(f"| {st} | {what} | {by} |" for st, what, by in hard.DENIED_DAY)
    md = f"""<a id="fischer26e-hard"></a>
<!-- page: /chapters/fischer26e-hard.html | slug: fischer26e-hard -->

```yaml
id: "F.E-HARD"
title: Fischer 26E — The hardened ISR configuration: flying through jamming on the Ukrainian front
cluster: FISCHER26
source: /chapters/fischer26e-hard.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-RELAY", "F.E-NAV", "F.E-AJ", "F.E-MODES", "F.E-ISR", "F.E-RO"]
related: ["F.E-ARDU", "F.E-FTP", "F.E-ICD"]
influences: ["F.E-PD", "F.E-MASS", "F.E-SYS"]
status: reference
trl: 2
```

## Fischer 26E — The hardened ISR configuration

*Source page:* `/chapters/fischer26e-hard.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-HARD
*Summary:* "As hardened as possible to resist and fly during jamming on the Ukrainian front, a non-payload, purely ISR aircraft" (operator, 2026-11-02): the threat as the design case, an audit of every dependency the sortie has outside the airframe and what closes each, the full anti-jamming fit (everything `aj` priced, the IMU included, plus an onboard reference map, a recorder and a top-mounted antenna farm), the aircraft re-converged to carry it with its margin, a silent sortie profile (no emitter keyed from the rail to the canopy), the denied-day sortie step by step, and the list of what hardening does not buy. Computed by `fischer26e_hard.py`; this page is generated from it.

> **KEY TAKEAWAY:** {sum(1 for d in hard.DEPENDENCIES if d[3].startswith('closed'))} of the sortie's {len(hard.DEPENDENCIES)} outside dependencies are already closed in the design (every link loss is *Continue*, nothing leads home, GNSS is never primary); the rest are sized here (the onboard {hard.MAP_GB:.0f} GB reference map and DEM, the recorder) or rest on an assumed chain (R-NAV-4). The full fit is {hard.FIT_KG:.2f} kg, {hard.FIT_W:.0f} W, about EUR {hard.FIT_EUR:,.0f}; on the frozen airframe it leaves {hard.MARGIN_FROZEN_FIT_H*60:+.1f} min over the 1.5 h, which is not a margin, so the aircraft is re-converged to carry it: **{hard.SIZED_HARD['m']:.2f} kg, {hard.SIZED_HARD['S']:.2f} m², 12S{hard.SIZED_HARD['strings']}P** ({hard.DM_HARD:+.2f} kg, {hard.DSTRINGS_HARD:+d} strings on the unfrozen fixed point; freezing it is the REBASELINE-6 loop, revision 11, R-HARD-1). With the fit a {hard.ERP_REF:.0f} W jammer must be inside {hard.aj.STANDOFF_STACK_AC[hard.ERP_REF]/1e3:.0f} km to break the ground hop, {hard.aj.STANDOFF_STACK_A2A[hard.ERP_REF]/1e3:.1f} km to break the air-to-air backbone and {hard.aj.GNSS_TOP_SHIELD_STANDOFF[hard.ERP_REF]/1e3:.1f} km to deny GNSS; the 915 MHz C2 has no jammer tolerance on any fit and is a rear-area link. When resisting is not enough the aircraft flies **silent**: no emitter keyed, {hard.T_SILENT_FROZEN_H:.2f} h on station on the frozen airframe with the fit ({hard.HOTEL_SILENT_FIT_W:.0f} W hotel against {pd.HOTEL_W:.0f}), the product on the SSD and on the ground {hard.LATENCY_SILENT_H:.1f} h after launch; the identification beacon is an emitter and its silence is the operator's call (R-HARD-5). What hardening does not buy is listed: a user under the jammer's own antenna, the mapping backhaul under Starlink denial, featureless or cloud-covered ground, jammers that cover every band, being found, and proof — nothing has flown, and R-HARD-4 (GNSS cut, links cut, radios silent, release in the image chain's zone) is the sortie that proves the configuration.

### The dependency audit

| dependency | lost → | closed by | status |
|---|---|---|---|
{deps}

### The full fit

| item | kg | W | EUR | basis |
|---|---:|---:|---:|---|
{fit}

### The re-converged aircraft (1.5 h + 5%, unfrozen fixed point)

| aircraft | MTOW kg | S m² | span m | pack | Wh usable | hotel W |
|---|---:|---:|---:|---|---:|---:|
{sized}

### What it resists ({hard.ERP_REF:.0f} W jammer; stand-off inside which the link breaks)

| link | km |
|---|---:|
{resist}

### The denied-day sortie

| step | what the aircraft does | rests on |
|---|---|---|
{day}

### Listing
```
{listing}
```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
