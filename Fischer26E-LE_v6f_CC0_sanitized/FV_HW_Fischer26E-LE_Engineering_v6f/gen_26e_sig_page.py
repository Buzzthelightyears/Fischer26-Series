#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_sig.md from fischer26e_sig.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sig as sg

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_sig.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sg.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    km = 1e3
    rcs_rows = "\n".join(
        f"| {asp} | {band} | {sg.RCS[(asp, band)][0]:.4g} | {sg.db(sg.RCS[(asp, band)][0]):+.1f} |"
        for asp, _az, _el in sg.ASPECTS for band, _f in sg.BANDS)
    radar_rows = "\n".join(f"| {name} | {band} | {n(R_ref/km,0)} | {n(R/km,1)} |"
                           for name, band, R_ref, R in sg.RADAR_RANGES)
    ir_rows = "\n".join(
        f"| {name} | {n(v_m,4)} | {n(v_l,3)} |"
        for (name, v_m), (_n2, v_l) in zip(sg.IR_BREAKDOWN["MWIR"], sg.IR_BREAKDOWN["LWIR"]))
    ir_sens_rows = "\n".join(f"| {name} | {band} | {n(R/km,1)} |"
                             for name, band, R, _s in sg.IR_RANGES[sg.H_AGL])
    alt_rows = "\n".join(
        f"| {n(r['h'],0)} | {n(r['radar_x']/km,1)} | {n(r['audible']/km,2)} | {n(r['visual']/km,1)} | "
        f"{n(r['visual_bino']/km,1)} | {n(r['t'],2)} | {n(r['t_xcheck'],2)} |"
        for r in sg.SIG_BY_ALT)
    req_rows = "\n".join(f"| **{t}** | {ch} | {what} | {acc} |" for t, ch, what, acc in sg.REQUIREMENTS)
    skin_share = sg.IR_BREAKDOWN["MWIR"][0][1] / sg.DJ_MWIR_OVERHEAD
    req = pd.T_ONSTATION_REQ
    top = lambda key: max(sg.RCS[key][2].items(), key=lambda kv: kv[1])[0]
    side_top, below_top = top(("side", "X")), top(("below (nadir)", "X"))
    lo_r, mid_r, hi_r = sg.SIG_BY_ALT
    buys = []
    if lo_r["audible"] > 0 and mid_r["audible"] <= 0:
        buys.append("silence")
    if mid_r["visual"] < lo_r["visual"]:
        buys.append("a smaller unaided-eye footprint")
    if abs(mid_r["radar_x"] - lo_r["radar_x"]) > 1.0:
        buys.append("radar range")
    alt_phrase = ("Altitude buys " + " and ".join(buys) + (", and little else" if len(buys) < 3 else "")
                  if buys else "Altitude buys no signature reduction on the channels computed")
    h4 = ("not reached even at the design altitude" if sg.H_AGL_MAX_REQ is None
          else f"{n(sg.H_AGL_MAX_REQ,0)} m AGL ({sg.H_AGL_MAX_REQ - sg.H_AGL:+,.0f} m on the design altitude)")
    high_verdict = "fails" if sg.T_STATION_HIGH < req else "meets"
    conv_rows = "\n".join(
        (f"| {name} | {a:.5g} | {b:.5g} | {a-b:+.2e} | {tol:.0e} | {'converged' if abs(a-b) <= tol else '**finding**'} | `{sym}` |"
         if math.isfinite(a) and math.isfinite(b) else f"| {name} | n/a | n/a | | | not comparable this run | `{sym}` |")
        for name, a, b, _u, tol, sym in sg.CONVERGENCE)
    heard = ("is not audible on the ground even directly below on a quiet night"
             if sg.AUDIBLE_RANGE_DESIGN_NIGHT <= 0
             else f"is audible out to {n(sg.AUDIBLE_RANGE_DESIGN_NIGHT/km,2)} km on a quiet night")

    md = f"""<a id="fischer26e-sig"></a>
<!-- page: /chapters/fischer26e-signatures.html | slug: fischer26e-signatures -->

```yaml
id: "F.E-SIG"
title: Fischer 26E — Signatures
cluster: FISCHER26
source: /chapters/fischer26e-signatures.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-PROP", "F.E-INSTALL", "F.E-ISR", "F.E-SYS"]
related: ["F.M-SIG"]
influences: ["F.E-OPS", "F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — Signatures

*Source page:* `/chapters/fischer26e-signatures.html`
*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-SIG

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
*Summary:* The aircraft's own passive signatures — radar cross-section (physical optics on a stated facet model, exact Mie series for the turret), infrared (skin energy balance and warm components against a cold sky), acoustic (Gutin tones, broadband, ISO 9613-1 absorption), visual (Koschmieder contrast, window glint) — and what the altitude choice does to each and costs in station time. Computed by `fischer26e_sig.py`; this page is generated from it. RF emission budgets and threat/survival modelling are out of scope for this package.

> **KEY TAKEAWAY:** An electric aircraft at {n(sg.H_AGL,0)} m AGL is an ambient-temperature, near-silent object: the skin carries {skin_share:.0%} of the MWIR contrast ({n(sg.DJ_MWIR_OVERHEAD,2)} W/sr overhead; {n(sg.DJ_LWIR_OVERHEAD,1)} W/sr LWIR), there is no hot spot, and the propeller {heard} ({n(sg.LA_OVERHEAD_DESIGN,1)} dBA overhead). Its radar signature is set side-on by the {side_top} ({n(sg.RCS_SIDE_X,2)} m² X-band) and, from directly below, by the {below_top} — and physical optics is **not valid at L-band** for {len(sg.PO_INVALID_L)} of {len(sg.PO_VALIDITY)} scatterer groups (R-SIG-1). {alt_phrase}: on the re-baselined {n(pd.MTOW,1)} kg aircraft the design altitude holds {n(sg.T_STATION_DESIGN,2)} h on station against the {req:.1f} h requirement, {n(sg.T_STATION_HIGH,2)} h at {n(sg.H_HIGH_AGL,0)} m ({high_verdict} it) and {n(sg.T_STATION_LOW,2)} h at {n(sg.H_LOW_AGL,0)} m; the highest altitude that holds {req:.1f} h is {h4}. Station time now comes from `pd.endurance_at(h_agl=...)` directly — v1's UPSTREAM FINDING (A-20) is **closed** — and this module's independent re-assembly agrees to {sg.ALT_CROSSCHECK_MAX_DH:.0e} h.

### 1. Radar cross-section

Carbon surfaces at {sg.REFL_CFRP:.2f} of metal reflectivity (ASSUMED); mean over a ±{sg.JITTER_AZ:.0f}° az × ±{sg.JITTER_EL:.0f}° el window; X-band {sg.F_XBAND/1e9:.1f} GHz, L-band {sg.F_LBAND/1e9:.1f} GHz.

| aspect | band | mean σ m² | dBsm |
|---|---|---:|---:|
{rcs_rows}

The turret, exact PEC sphere (Mie): {sg.RCS_TURRET_X:.4f} m² at X, {sg.RCS_TURRET_L:.4f} m² at L. The Starlink array at normal incidence (from directly above) is 4πA²/λ² = {n(sg.RCS_STARLINK_X_NORMAL,1)} m² at X — the single brightest facet to a look-down sensor.

Range scale, fourth-root scaling from generic CLASS reference radars (1 m² at R_ref, ASSUMED — not any real system), on the largest ground-aspect mean RCS:

| radar class | band | R_ref km | R km |
|---|---|---:|---:|
{radar_rows}

### 2. Infrared

Air at {n(sg.T_CR_K - sg.T_REF_K,1)} °C at cruise; belly skin {n(sg.T_SKIN_BELLY_K - sg.T_REF_K,2)} °C, top skin {n(sg.T_SKIN_TOP_K - sg.T_REF_K,2)} °C against a sky {sg.DT_SKY_EFFECTIVE_K:.0f} K below the air (ASSUMED). Motor can {n(sg.T_MOTOR_CRUISE_K - sg.T_REF_K,1)} °C, ESC sink {n(sg.T_ESC_CRUISE_K - sg.T_REF_K,1)} °C, turret shell {n(sg.T_TURRET_K - sg.T_REF_K,1)} °C at cruise.

| source | ΔJ MWIR W/sr | ΔJ LWIR W/sr |
|---|---:|---:|
{ir_rows}

| ground sensor (CLASS, ASSUMED) | band | ground range km |
|---|---|---:|
{ir_sens_rows}

### 3. Acoustic

{sg.B_BLADES} blades, D {n(sg.PROP_D,3)} m at {n(sg.RPM_CRUISE,0)} rpm: tip {n(sg.TIP_SPEED,1)} m/s, BPF {n(sg.BPF_HZ,1)} Hz. Gutin's loading tones at this tip Mach are weak; what reaches the ground is set by the ASSUMED pusher increment (+{sg.PUSHER_DB:.0f} dB) and broadband efficiency ({sg.ETA_ACOUSTIC:.0e}). Overall {n(sg.LA_OVERHEAD_DESIGN,1)} dBA directly below at {n(sg.H_AGL,0)} m AGL.

### 4. Visual

The {n(pd.B_SPAN,2)} m span subtends {n(math.degrees(sg.ALPHA_SPAN_OVERHEAD)*60,1)} arcmin from directly below; unaided, unalerted detection in clear air reaches {n(sg.VISUAL_UNALERTED_DESIGN/km,1)} km ground range. The germanium MWIR window's sun glint at {n(sg.H_AGL,0)} m is {sg.glint_scale(sg.GLINT_MAG_GE_DESIGN)} — so an AR-coated EO window and a coated or shuttered MWIR window are requirements (R-SIG-4).

### 5. What altitude costs

Station time by `pd.endurance_at({n(sg.H_FIELD,0)} m field, h_agl=…)`: climb from the field to the stated height, descent at `pd.DESCENT_RATE` {n(pd.DESCENT_RATE,1)} m/s. The last column is this module's independent `altitude_endurance()`, which must agree.

| AGL m | X-band cUAS km | audible km | eye km | 7× alerted km | station h (pd) | cross-check h (sig) |
|---:|---:|---:|---:|---:|---:|---:|
{alt_rows}

**UPSTREAM FINDING (v1, A-20) — CLOSED.** v1's `endurance_at()` held `pd.H_AGL_DESIGN` fixed; re-baseline 2 added `h_agl=` and this page's station times call it. On this aircraft the v1 field-shift misuse would have returned {n(sg.ALT_TRADE_NAIVE[sg.H_HIGH_AGL],2)} h (true {n(sg.T_STATION_HIGH,2)}) at {n(sg.H_HIGH_AGL,0)} m and {n(sg.ALT_TRADE_NAIVE[sg.H_LOW_AGL],2)} h (true {n(sg.T_STATION_LOW,2)}) at {n(sg.H_LOW_AGL,0)} m.

### Re-baseline 2 convergence

| figure | sig | pd / isr | Δ | tolerance | verdict | against |
|---|---:|---:|---:|---:|---|---|
{conv_rows}

### 6. Requirements

| id | channel | test | acceptance |
|---|---|---|---|
{req_rows}

{sg.SCOPE_NOTE}

### Calculator listing

```
{listing}
```
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
