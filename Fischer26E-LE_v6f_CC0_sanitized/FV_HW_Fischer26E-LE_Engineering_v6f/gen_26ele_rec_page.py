#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_rec.md from fischer26ele_rec.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_rec as rec26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_rec as rec

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_rec.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rec.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    delta_rows = "\n".join(
        f"| {name} | {n(a, 3)} | {n(b, 3)} | {b - a:+,.3f} | {cause} |" for name, a, b, cause in rec.DELTA_ROWS)
    stage_rows = "\n".join(
        f"| {i + 1} | {s['A']:.2f} | {s['ratio']:.3f} | {s['v0']:.1f} | {s['F_peak'] / 1000:.2f} | {s['n_peak']:.2f} | "
        f"{'reefed' if s['reefed'] else 'full open'} |"
        for i, s in enumerate(rec.SCHEDULE["run"]["stages"]))
    bag_rows = "\n".join(
        f"| {lbl} | {c['stroke'] * 1000:.0f} | {c['n_peak']:.2f} | {c['h_end'] * 1000:.0f} | {c['p_peak'] / 1000:.1f} |"
        for lbl, c in [("design (adopted)", rec.AIRBAG_ADOPTED)] + list(rec.AIRBAG_CORNERS))
    strike_rows = "\n".join(
        f"| {lbl} | {h * 1000:.0f} | {pod:.2f} | {tip:.2f} |" for lbl, h, pod, tip in rec.STRIKE)
    foot_rows = "\n".join(
        f"| {v:.1f} | {d['R'] / 1000:.2f} | {d['drift'] / 1000:.2f} | {d['t'] / 60:.2f} | {d['v_td']:.2f} |"
        for v, d in rec.FOOT_TABLE)
    cg_rows = "\n".join(f"| {name} | {m:.2f} | {f:.2%} |" for name, m, f in rec.CG_FIT_ROWS)
    dome_rows = "\n".join(
        f"| {lbl} | {x:.3f} | {a['w']:.1f} | {b['w']:.1f} |" for lbl, x, a, b in rec.DOME)
    conv_rows = "\n".join(
        f"| {q} | {a:.4f} | {b:.4f} | {rel:+.2%} | {'converged' if ins else 'outside'} |"
        for q, a, b, u, dlt, rel, ins in rec.CONVERGENCE)
    item_rows = "\n".join(f"| {name} | {m:.3f} |" for name, m in rec.REC["items"])
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in rec.REQUIREMENTS)
    sr = rec.STOW_RULE

    md = f"""<a id="fischer26ele-rec"></a>
<!-- page: /chapters/fischer26ele-recovery.html | slug: fischer26ele-recovery -->

```yaml
id: "F.LE-REC"
title: Fischer 26E-LE — Recovery (canopy, airbag, ground line, footprint)
cluster: FISCHER26
source: /chapters/fischer26ele-recovery.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-REC"]
related: ["F.7LE", "F.BLE"]
influences: ["F.LE-PD"]
status: reference
trl: 2
```

## Fischer 26E-LE — Recovery (canopy, airbag, ground line, footprint)

*Source page:* `/chapters/fischer26ele-recovery.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-REC

*Summary:* The 26E's cross-canopy recovery re-sized at the 26E-LE's mass, V_D and station: converged canopy and reefing schedule, deployment floor, airbag with no proud ball, the belly as the lowest point on a rolled touchdown with the pylon-fuse release rate and the gimbal stow rule, the dorsal bay, pitch over the stroke, and drift against the stand-off. Every function is the 26E's (`fischer26e_rec.py`), called at the 26E-LE's numbers. Computed by `fischer26ele_rec.py`; this page is generated from it.

> **KEY TAKEAWAY:** The recovery system converges at **{n(rec.M_REC, 3)} kg** against layer 1's row of {n(rec.REC_ROW_L1_MASS, 3)} kg ({rec.DELTA_REC:+.3f} kg) and the 26E's {n(rec26e.M_REC, 3)} kg: canopy S_o **{n(rec.S_O, 2)} m²** ({n(rec26e.S_O, 2)} on the 26E, {n(sd.S_CANOPY, 2)} from layer 2's linear figure), {rec.N_STAGES} stages with {rec.N_CUTTERS} cutters, stage 1 held to the wing's {n(sd.N_LIMIT_POS, 3)} g. The deployment floor is **{n(rec.H_MIN_UPSET, 0)} m AGL** from a V_D upset, **{n(rec.H_MARGIN_UPSET, 0)} m / {n(rec.T_MARGIN_UPSET, 1)} s** under the {n(rec.H_STATION, 0)} m station. The bag, with no proud ball, is {n(rec.M_BAG, 3)} kg at {n(rec.AIRBAG_H0_ADOPTED * 1000, 0)} mm and stroke {n(rec.BAG_STROKE * 1000, 0)} mm. The belly is the lowest point: the mast pod touches at **{rec.ROLL_STRIKE_POD_STROKE:.1f} deg** of roll at the bottom of the stroke ({rec.STRIKE[2][2]:.1f} deg with the bag empty), a pylon-fuse release rate of **{rec.P_POD_STRIKE_LIMITED:.3f} per landing** inside the wind limit, and the gimbals must stow aft within **{sr['t_stow_s']:.2f} s**. The footprint stays inside the stand-off up to **{rec.V10_CRIT_MIN:.1f} m/s** of surface wind. The bag sits ahead of the CG and pitches the aircraft nose-up over the stroke, which is an upstream finding. TRL 2: nothing here has been tested.

### 1. Canopy and reefing

| Stage | Drag area, m² | Ratio to full | Speed at start, m/s | Peak riser force, kN | Peak g | State |
|---|---:|---:|---:|---:|---:|---|
{stage_rows}

Delays between stages: {', '.join(f'{d:.1f}' for d in rec.DELAYS)} s. Recovery mass build-up:

| Item | kg |
|---|---:|
{item_rows}

### 2. Airbag at the corners

| Corner | Stroke, mm | Peak g | End of stroke, mm | Peak pressure, kPa |
|---|---:|---:|---:|---:|
{bag_rows}

### 3. Ground line: strike roll and stow

| Bag state | Belly height, mm | Pod strike roll, deg | Tip strike roll, deg |
|---|---:|---:|---:|
{strike_rows}

Stow rule: {sr['start']}. Interlock: {sr['interlock']}.

### 4. Dome clearance for the pilot chute

| Launch point | x, m | w at V_D, m/s | w at V_C, m/s |
|---|---:|---:|---:|
{dome_rows}

### 5. Drift and footprint from the station

| Surface wind, m/s | Footprint R, km | Drift, km | Descent, min | Touchdown sink, m/s |
|---|---:|---:|---:|---:|
{foot_rows}

### 6. Mass, CG and convergence

| Fit | kg | CG, % MAC |
|---|---:|---:|
{cg_rows}

| Quantity | This file | Snapshot | Relative | Verdict |
|---|---:|---:|---:|---|
{conv_rows}

### 7. Delta against the 26E

| Quantity | 26E (live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 8. Requirements issued (R-rec-LE-n)

| Id | Requirement and acceptance |
|---|---|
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
