#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_sig.md from fischer26ele_sig.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_sig as sig26e
import fischer26ele_pd as pd
import fischer26ele_sig as sig

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_sig.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sig.main()
    return buf.getvalue()


def K(v):
    """km from a range that may be a (range, ...) tuple."""
    return (v[0] if isinstance(v, tuple) else v) / 1000


def g(x):
    return f"{x:.4g}"


def main():
    listing = capture()
    asp = [a[0] for a in sig.ASPECTS_LE]
    rcs_rows = "\n".join(
        f"| {a} | {b} | {g(sig.RCS_26E[(a, b)][0])} | {g(sig.RCS_LE[(a, b)][0])} | {g(sig.RCS_LE[(a, b)][1])} |"
        for a in asp for b, _f in sig.BANDS)
    radar_rows = "\n".join(
        f"| {r['name']} | {r['band']} | {g(r['sigma'])} | {r['R_26E'] / 1000:.2f} | {r['R'] / 1000:.2f} |"
        for r in sig.RADAR_RANGES_LE)
    ir_rows = "\n".join(
        f"| {m} | {s[0]} | {s[2] / 1000:.3f} | {IR26[2] / 1000:.3f} |"
        for m in sig.MODES for s, IR26 in zip(sig.IR_RANGES_LE[m], sig.IR_RANGES_26E))
    sweep_rows = "\n".join(
        f"| {sh:.2f} | {p:.2f} | {dt:.3f} | {g(mw)} | {g(lw)} |" for sh, p, dt, mw, lw in sig.PANEL_SWEEP)
    ac_rows = "\n".join(
        f"| {amb} | {r[0] / 1000:.3f} | {r[1]:+.2f} |" for amb, r in sig.ACOUSTIC_LE.items())
    sens_rows = "\n".join(
        f"| {lbl} | {r[0] / 1000:.3f} | {r[1]:+.2f} | {fl[0]:,.0f} |"
        for (lbl, r), (_l2, fl) in zip(sig.AUDIBLE_SENS_LE, sig.H_FLOOR_SENS))
    alt_rows = "\n".join(
        f"| {r['h']:,.0f} | {r['hor'] / 1000:.1f} | {g(r['sx'])} | {r['radar_x'] / 1000:.2f} | {r['la']:.1f} | "
        f"{r['margin']:+.1f} | {K(r['aud_night']):.2f} | {K(r['eye']):.2f} | {K(r['bino']):.2f} | {r['t']:.3f} |"
        for r in sig.ALT_ROWS)
    delta_rows = "\n".join(
        f"| {name} | {g(a)} | {g(b)} | {g(b - a)} | {cause} |" for name, a, b, cause in sig.DELTA_ROWS)
    req_rows = "\n".join(f"| **{t}** | {ch} | {what} | {acc} |" for t, ch, what, acc in sig.REQUIREMENTS)

    md = f"""<a id="fischer26ele-sig"></a>
<!-- page: /chapters/fischer26ele-signatures.html | slug: fischer26ele-signatures -->

```yaml
id: "F.LE-SIG"
title: Fischer 26E-LE — Passive Signatures at 1,000 m AGL
cluster: FISCHER26
source: /chapters/fischer26ele-signatures.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-SIG"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7A"]
status: reference
trl: 2
```

## Fischer 26E-LE — Passive Signatures at 1,000 m AGL

*Source page:* `/chapters/fischer26ele-signatures.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-SIG

*Summary:* The passive signatures of the EW fit (radar cross-section, infrared, acoustic, visual) flown at {g(sig.H_AGL)} m AGL, computed by the 26E's own physics (`fischer26e_sig.py`) on the 26E-LE's scatterers, heat sources and propeller point, with the altitude priced on energy through `pd.mission`. No RF emission model: the payload enters only as heat (design decision D7). Computed by `fischer26ele_sig.py`; this page is generated from it.

> **KEY TAKEAWAY:** Removing the turret and the Starlink plate and flying at 1,000 m moves the worst ground-aspect X-band RCS from **{g(sig.RCS_WORST_X_26E)} to {g(sig.RCS_WORST_X_LE)} m^2** (the wing, tail and pods carry it, not the removed parts) and the X-band cUAS-class range from {sig.RADAR_X_CUAS_26E / 1000:.2f} to **{sig.RADAR_X_CUAS_LE / 1000:.2f} km** (look-down X-band {g(sig.RCS_26E[("above (look-down)", "X")][0])} to {g(sig.RCS_LOOKDOWN_X_LE)} m^2); the radar horizon of a 10 m mast falls from {sig.RADAR_HORIZON_26E / 1000:.1f} to {sig.RADAR_HORIZON_LE / 1000:.1f} km. In the infrared the overhead contrast is {g(sig.DJ_MWIR_OVERHEAD_LE)} W/sr (MWIR) and {g(sig.DJ_LWIR_OVERHEAD_LE)} W/sr (LWIR) at the design EMCON mode against {g(sig26e.DJ_MWIR_OVERHEAD)} and {g(sig26e.DJ_LWIR_OVERHEAD)} on the 26E, with no cryocooler or Starlink box and a belly closure panel as the new patch. The acoustic finding: overhead at 1,000 m the aircraft sits **{sig.AUDIBLE_MARGIN_NIGHT_LE:+.1f} dB** against the quiet-night threshold (26E at {sig.H_AGL_26E:,.0f} m: {sig.AUDIBLE_MARGIN_NIGHT_26E:+.1f} dB), and the computed floor altitude is {sig.H_FLOOR_NIGHT:,.0f} m AGL. Staying low is worth **{sig.STATION_GAIN_MIN:+.1f} min** of station against flying the same fit at {sig.H_AGL_26E:,.0f} m. Unaided unalerted eye range is {sig.VISUAL_UNALERTED_LE / 1000:.2f} km (26E {sig.VISUAL_UNALERTED_26E / 1000:.2f}). No mass is added; the aircraft is unchanged. TRL 2: nothing here has been measured.

### 1. Radar

PO validity is stated as the parent states it; at L band {len(sig.PO_INVALID_L_LE)} of {len(sig.SC_LE)} scatterer groups are outside it. The Starlink flat plate (the 26E's biggest single return, {g(sig.STARLINK_X_NORMAL_REMOVED)} m^2 at normal incidence at X band) is removed.

| Aspect | Band | 26E mean m^2 | 26E-LE mean m^2 | 26E-LE peak m^2 |
|---|---|---:|---:|---:|
{rcs_rows}

| Radar | Band | Worst sigma m^2 | 26E range km | 26E-LE range km |
|---|---|---:|---:|---:|
{radar_rows}

### 2. Infrared

Sensor ranges at {g(sig.H_AGL)} m AGL, overhead, per EMCON mode (26E column: the parent's table at its own altitude):

| Mode | Sensor | 26E-LE range km | 26E range km |
|---|---|---:|---:|
{ir_rows}

Share of the SDR tray's heat leaving through the belly panel (R-SIG-LE-4 replaces the bound):

| Panel share | Power W | Patch rise K | MWIR W/sr | LWIR W/sr |
|---|---:|---:|---:|---:|
{sweep_rows}

### 3. Acoustic

Blade-passing frequency {sig.BPF_LE:.1f} Hz, tip speed {sig.TIP_LE:.1f} m/s, {sig.RPM_LE:.0f} rpm, overhead level {sig.LA_OVERHEAD_LE:.1f} dBA.

| Ambient | Audible range km | Overhead margin dB |
|---|---:|---:|
{ac_rows}

| Sensitivity (night) | Audible range km | Margin dB | Floor altitude m AGL |
|---|---:|---:|---:|
{sens_rows}

### 4. Altitude against station time

| h AGL m | Horizon km | Worst X RCS m^2 | X range km | Overhead dBA | Night margin dB | Audible night km | Eye km | 7x binoc km | Station h |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{alt_rows}

### 5. What this module does not contain

RF emission, ESM or ARM detection of the payload, threat laydown against a radiating platform, antenna gain, pattern, EIRP, jamming, DF range, pointing or tracking. The payload enters only as heat.

### 6. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 7. Requirements issued (R-SIG-LE-n)

| Id | Channel | Measurement | Acceptance |
|---|---|---|---|
{req_rows}

### Listing

```
{listing}```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
