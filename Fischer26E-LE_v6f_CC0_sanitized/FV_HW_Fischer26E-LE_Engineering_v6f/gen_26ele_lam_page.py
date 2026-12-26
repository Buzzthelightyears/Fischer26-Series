#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_lam.md from fischer26ele_lam.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_lam as lam

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_lam.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lam.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    L = lam.L
    F, DM, DD, TH, TD, P = (lam.PYLON_FUSE, lam.DELTA_ROWS, lam.DOM_DOUBLER, lam.TRAY_HANGERS,
                            lam.TRAY_DOUBLER, lam.PANEL)

    def fmt(name, a, b):
        if "mm" in name or "kg" in name or "K" in name.split(",")[-1:]:
            return f"{a:,.3f}", f"{b:,.3f}", f"{b - a:+.3f}"
        return f"{a:,.3f}", f"{b:,.3f}", f"{b - a:+.3f}"

    delta_rows = "\n".join(f"| {name} | {fmt(name, a, b)[0]} | {fmt(name, a, b)[1]} | {fmt(name, a, b)[2]} | {cause} |"
                           for name, a, b, cause in DM)
    wing_rows = "\n".join(
        f"| {a['zone']} | {lab} | {a[key]:.2f} | {b[key]:.2f} | {b[key] / a[key]:.4f} |"
        for a, b in zip(lam.WING_RF_26E, lam.WING_RF_LE) for lab, key in lam.WING_ITEMS)
    region_rows = "\n".join(
        f"| {zone} | {rn} | {x0:.2f}-{x1:.2f} | {area:.4f} | {'min gauge' if r26 is None else format(r26, '.2f')} | "
        f"{'min gauge' if rle is None else format(rle, '.2f')} |"
        for zone, rn, x0, x1, area, cand, r26, rle in lam.REGION_ROWS)
    mass_rows = "\n".join(
        f"| {nm} | {new:.4f} | {row} | {old:.4f} | {d:+.4f} | {basis} |"
        for nm, row, basis, old, new, d in lam.MASS_DELTA_ROWS)
    tg_rows = "\n".join(f"| {nm} | {m:+.1f} |" for nm, m in lam.TG_MARGINS)
    coup_rows = "\n".join(
        f"| {nm} | {std} | {', '.join(conds)} | {cnt} | {len(conds) * cnt} |"
        for nm, std, art, conds, cnt, acc in lam.COUPON_DELTA)
    tray_rows = "\n".join(
        f"| {nm} | {T:.1f} | {V:.1f} |" for nm, T, V in lam.TRAY_BOLTS)
    pa_rows = "\n".join(f"| `{f}` | `{s}` | {b} | {d} |" for f, s, b, d in lam.PARENT_API_FINDINGS)
    up_rows = "\n".join(f"| `{f}` | `{s}` | {o} | {nw} | {why} |" for f, s, o, nw, why in lam.UPSTREAM_FINDINGS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in lam.REQUIREMENTS)
    ass_rows = "\n".join(f"- {a}" for a in lam.ASSUMPTIONS)
    least_new = lam.LEAST_RF["least_new"]
    panel_row = lam.ROW_PANEL[0]

    md = f"""<a id="fischer26ele-lam"></a>
<!-- page: /chapters/fischer26ele-laminates.html | slug: fischer26ele-laminates -->

```yaml
id: "F.LE-LAM"
title: Fischer 26E-LE — Laminates (the frozen schedules at the EW loads, and the four new parts)
cluster: FISCHER26
source: /chapters/fischer26ele-laminates.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-LAM"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-SD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Laminates (the frozen schedules at the EW loads, and the four new parts)

*Source page:* `/chapters/fischer26ele-laminates.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-LAM

*Summary:* The 26E's laminate schedules (`fischer26e_lam.py`) held as laid and checked at layer 2's EW-fit loads, region by region, with no re-sizing; the four new ply-built parts (turret-well closure panel, forward-tray hangers with a keel-bulkhead doubler, pylon ground-strike fuse, DOM doubler) built on lam26e's laminae and allowables; the solar-soak margin to the resin's operating limit; the coupon delta; and the mass of each new part against the layer-1 row it replaces. Computed by `fischer26ele_lam.py`; this page is generated from it.

> **KEY TAKEAWAY:** **Nothing frozen is re-laid**: the least reserve factor over the wing, pod, tail, root lug, keel and hardpoint is **{lam.LEAST_RF['rf_le']:.3f}** ('{lam.LEAST_RF['name']}') against the 26E's {lam.LEAST_RF['rf_26e']:.3f}, at the governing fit's {n(lam.MO_LE[0], 0)} Nm. The four new parts close, with the least reserve factor among them {least_new[1]:.2f} ('{least_new[0]}'), and **one finding changes the aircraft**: the forward tray cannot hang where layer 2 put it. Layer 2 assumed a gimbal bulkhead at x {sd.X_KEEL_BULKHEAD:.3f} m ({lam.ARM_SD * 1000:.0f} mm arm); the frame lam26e actually laid is the pack-forward retention disc at x {lam.X_CARRY:.4f} m ({lam.ARM_REAL * 1000:.0f} mm arm), and that disc, loaded by the pack's crash case and the tray's bolt row together, is at face RF {lam.BULK_LE_BARE['face']:.2f} and core-shear RF {lam.BULK_LE_BARE['core']:.2f}: it does not close. The keel-bulkhead doubler ({lam.DT_BULK_DBL * 1000:.0f} mm of added PMI core, {lam.N_BULK_DBL} added face plies, {lam.M_BULK_DBL:.3f} kg) restores {lam.BULK_LE['face']:.2f} / {lam.BULK_LE['core']:.2f}. The pylon fuse cannot be a necked tension bolt (it discriminates {lam.NECK_DISCRIMINATION:.2f}, below 1: the strike load reaches the bolts below the flight load on them); it is a directional spigot adapter with a {lam.PIN_D * 1000:.2f} mm 6061-T6 pin in double shear, releasing at {F['release_nominal']:.1f} N, whose 3-sigma band {F['release_lo']:.1f}-{F['release_hi']:.1f} N sits inside {F['band_lo']:.1f}-{F['band_hi']:.1f} N and above the {F['flight_up_ult']:.1f} N flight ultimate. The new parts weigh **{lam.M_NEW_TOTAL:.3f} kg** against {lam.M_REPLACED_TOTAL:.3f} kg carried by the layer-1 rows they replace ({lam.M_DELTA_VS_PD:+.3f} kg net). The closure panel's flange is laid against lam26e's {lam.L.ADH_SOAK / 1e6:.2f} MPa soaked adhesive, not layer 2's {sd.TAU_BOND_DESIGN_MPA} MPa. TRL 2: nothing here has been tested; every element test is a requirement.

### 1. The frozen laminates at the EW-fit loads

Layer 2's governing wing fit ('{lam.GOV['name']}', {n(lam.GOV['m'], 2)} kg) puts {n(lam.MO_LE[0], 1)} Nm and {n(lam.SH_LE[0], 1)} N at the root against the 26E's {n(lam.MO_26E[0], 1)} Nm. lam26e's schedule is held; every reserve factor is allowable over stress at ultimate. The region table covers {lam.REGION_COVER:.4%} of the {n(pd26e.S_REF, 3)} m² wing.

| Zone | Item | RF 26E | RF 26E-LE | Ratio |
|---|---|---:|---:|---:|
{wing_rows}

| Zone | Region | x/c | Area m² | RF 26E | RF 26E-LE |
|---|---|---|---:|---:|---:|
{region_rows}

### 2. The new parts

**Closure panel** ({P['nf']}+{P['nf']} plies QI on {P['tc'] * 1000:.0f} mm PMI, {lam.M_PANEL:.4f} kg): ultimate pressure {sd.P_PANEL_ULT:.0f} Pa, fastener {sd.F_PANEL_FASTENER:.1f} N, crush-block slap {lam.P_SLAP:.0f} N, bond flange {sd.PANEL_FLANGE_MM} mm laid against {P['overlap'][0] * 1000:.2f} mm required; flush to the OML within {lam.W_FLUSH_ALLOW * 1000:.2f} mm (admissible roughness K_ADM {lam.K_ADM * 1000:.3f} mm at cruise); least RF {P['rf_min']:.2f} ({P['binding']}).

**Forward-tray hangers and the keel-bulkhead doubler**: {lam.N_HBOLT} x M{lam.D_HBOLT * 1000:.0f} on {lam.W_H * 1000:.0f} x {lam.H_H * 1000:.0f} mm, {TH['n_pl']}-ply hangers, {TD['n_pl']}-ply pads, {n(lam.ARM_REAL * 1000, 0)} mm arm at x {lam.X_CARRY:.4f} m; governing case '{lam.TRAY_GOV}' at {lam.T_HB:.0f} N tension and {lam.V_HB:.0f} N shear per bolt.

| Case (ultimate) | T per bolt, N | V per bolt, N |
|---|---:|---:|
{tray_rows}

**Pylon fuse** (R-SD-LE-3): {F['concept']}. Pin {lam.PIN_D * 1000:.2f} mm, nominal release {F['release_nominal']:.1f} N, scatter {F['sigma_rel']:.1%} (1 sigma), band {F['release_lo']:.1f}-{F['release_hi']:.1f} N in {F['band_lo']:.1f}-{F['band_hi']:.1f} N; flight upward ultimate {F['flight_up_ult']:.1f} N (margin {F['flight_margin']:+.2f}). The necked-bolt alternative: strike load at the first-contact lower bound {lam.T_STRIKE_AT_LO:.1f} N per bolt against {lam.T_FLIGHT_BOLT:.1f} N flight, ratio {lam.NECK_DISCRIMINATION:.2f}.

**DOM doubler** (R-SD-LE-4): {DD['n_pl']}-ply QI pad of {DD['pad_d'] * 1000:.0f} mm under each of {DD['bolts']} x M{DD['bolt_d'] * 1000:.0f} on the pod's real {DD['face_t'] * 1000:.2f} mm face (layer 2 read {sd.POD_FACE_MM} mm); pull-through RF {DD['rf_pull']:.1f}, bearing RF {DD['rf_brg']:.0f}, {DD['mass'] * 1000:.1f} g.

### 3. The solar soak

Tray, panel and pads at {lam.T_SOAK_C:.1f} C (dark finish {lam.T_SOAK_DARK_C:.1f} C); margin to each resin's operating limit:

| Resin | Margin, K |
|---|---:|
{tg_rows}

The design resin holds by {lam.TG_MARGIN_DESIGN:+.1f} K; `install` keeps the tray laminate at or below {lam.T_PART_LIMIT_C:.1f} C.

### 4. The coupon delta

{lam.N_COUPON_TYPES_DELTA} element tests, {lam.N_COUPONS_DELTA} specimens added to lam26e's {len(L.COUPONS)} types / {L.N_COUPONS}: total {lam.N_COUPON_TYPES_TOTAL} types / {lam.N_COUPONS_TOTAL} specimens.

| Test | Method | Conditions | Each | Total |
|---|---|---|---:|---:|
{coup_rows}

### 5. Mass against the layer-1 rows

| New part | kg | pd.MASS_ITEMS row | Row kg | Delta kg | pd.MASS_BASIS |
|---|---:|---|---:|---:|---|
{mass_rows}

### 6. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 7. Parent-API findings

| File | Function | What it binds | What was done |
|---|---|---|---|
{pa_rows}

### 8. Upstream findings (layers 1-2, not edited)

| File | Symbol | Layer 2 | Layer 3 | Consequence |
|---|---|---|---|---|
{up_rows}

### 9. Requirements issued (R-LAM-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

### Assumptions

{ass_rows}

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
