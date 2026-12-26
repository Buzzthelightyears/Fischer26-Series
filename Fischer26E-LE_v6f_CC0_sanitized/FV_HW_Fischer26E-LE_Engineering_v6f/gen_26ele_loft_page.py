#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_loft.md from fischer26ele_loft.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_loft as loft26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_loft as loft

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_loft.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        loft.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    ad = loft.ADOPTED
    cg = loft.CG_PACKED

    def delta_cell(name, a, b):
        if "% MAC" in name:
            return f"{a:.2%} | {b:.2%} | {b - a:+.2%}"
        if "dCD0" in name or name.startswith("CD0"):
            return f"{a:.5f} | {b:.5f} | {b - a:+.5f}"
        if "count" in name or name.startswith("items") or name.startswith("forward strings"):
            return f"{a:.0f} | {b:.0f} | {b - a:+.0f}"
        if name.endswith(", h"):
            return f"{a:.4f} | {b:.4f} | {b - a:+.4f}"
        return f"{a:,.3f} | {b:,.3f} | {b - a:+.3f}"

    delta_rows = "\n".join(f"| {name} | {delta_cell(name, a, b)} | {cause} |" for name, a, b, cause in loft.DELTA_ROWS)
    opt_rows = "\n".join(
        f"| {r['label']} | {'yes' if r['fits'] else '**no**'} | {r['dP']} | {r['delta'] * 1000:.0f} | "
        f"{(f'{r[chr(99) + chr(103)][chr(115) + chr(109) + chr(95) + chr(97) + chr(102) + chr(116)]:.2%}') if r['cg'] else '-'} | "
        f"{(f'{r[chr(99) + chr(103)][chr(109)]:.2f}') if r['cg'] else '-'} | "
        f"{(f'{r[chr(69) + chr(95) + chr(117) + chr(115) + chr(97) + chr(98) + chr(108) + chr(101)]:.0f}') if r['cg'] else '-'} | "
        f"{(f'{r[chr(109) + chr(105) + chr(115) + chr(115) + chr(105) + chr(111) + chr(110)][chr(116)]:.3f}') if r['cg'] else '-'} | "
        f"{'; '.join(nm for nm, _w in r['missing']) or '-'} |"
        for r in (loft.OPTIONS[k] for k in loft.OPTION_ORDER) if r is not None)
    box_rows = "\n".join(
        f"| {b.name} | {b.x0:.3f} | {b.x1:.3f} | {2 * b.hw:.3f} | {b.z0:.3f} | {b.z1:.3f} |" for b in loft.BOXES_LE)
    st_rows = "\n".join(
        f"| {k} | {xl:.3f} | {loft.STATIONS_AS_PACKED[k][0]:.3f} | {(loft.STATIONS_AS_PACKED[k][0] - xl) * 1000:+.1f} | "
        f"{zl:.3f} | {loft.STATIONS_AS_PACKED[k][1]:.3f} | {(loft.STATIONS_AS_PACKED[k][1] - zl) * 1000:+.1f} |"
        for k, (xl, zl) in loft.STATIONS_L1.items())
    cg_rows = "\n".join(
        f"| {n2} | {m2:.2f} | {f1:.2%} | {f2:.2%} | {(x2 - x1) * 1000:+.1f} |"
        for (n1, m1, x1, f1, z1), (n2, m2, x2, f2, z2) in zip(loft.CG_L1_ARMS["cases"], cg["cases"]))
    mass_rows = "\n".join(
        f"| {name} | {basis} | {m0:.3f} | {m1:.3f} | {m1 - m0:+.3f} | {why} |" for name, basis, m0, m1, why in loft.MASS_DELTAS)
    swet_rows = "\n".join(
        f"| {k} | {loft26e.SWET.get(k, 0.0):.4f} | {loft.SWET_LE.get(k, 0.0):.4f} | {loft.SWET_LE.get(k, 0.0) - loft26e.SWET.get(k, 0.0):+.4f} |"
        for k in ("wing", "pod", "booms (2)", "h-tail", "fins (2)", "Starlink fairing", "dome"))
    roll_rows = "\n".join(
        f"| {name} | {a:.2f} | {b:.2f} | {c:.2f} |" for name, a, b, c in (
            ("mast-gimbal pod", loft.ROLL_STRIKE_POD_SD, loft.ROLL_STRIKE_POD_LOFT, loft.ROLL_STRIKE_POD_CHINE),
            ("wing tip", loft.ROLL_STRIKE_TIP_SD, loft.ROLL_STRIKE_TIP_LOFT, loft.ROLL_STRIKE_TIP_CHINE)))
    ground_rows = "\n".join(
        f"| {nm} | {h:.3f} | {dict(loft.GROUND_REST_LE)[nm]:.3f} |" for nm, h in loft.GROUND_CONTACT_LE)
    up_rows = "\n".join(
        f"| `{f}` | `{sym}` | {a:.4f} | {b:.4f} | {why} |" for f, sym, a, b, why in loft.UPSTREAM_FINDINGS)
    api_rows = "\n".join(
        f"| `{fn}` | {binds} | {did} |" for _f, fn, binds, did in loft.PARENT_API_FINDINGS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in loft.REQUIREMENTS)
    ass_rows = "\n".join(f"| {a} | {why} |" for a, why in loft.ASSUMPTIONS)
    out_rows = "\n".join(f"| `out/{name}` |" for name in loft.OUTPUT_FILES)

    md = f"""<a id="fischer26ele-loft"></a>
<!-- page: /chapters/fischer26ele-loft.html | slug: fischer26ele-loft -->

```yaml
id: "F.LE-LOFT"
title: Fischer 26E-LE — Loft (the closed well, the forward module packed, the new ground line)
cluster: FISCHER26
source: /chapters/fischer26ele-loft.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-LOFT"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.LE-SD", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Loft (the closed well, the forward module packed, the new ground line)

*Source page:* `/chapters/fischer26ele-loft.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-LOFT

*Summary:* The 26E's pod outer mould line, with the turret ball and the Starlink fairing gone: the turret well closed flush by a belly panel, the wetted areas re-integrated on the closed meshes and the drag polar re-run, the forward pack module and the SDR tray packed into the vacated nose with the 26E's own packer (exhaustively for the pair), the as-packed stations and CG against layer 1's arms, the ground line with no proud ball, and the geometry files (`26ele_loft.obj`, `26ele_sections.dxf`, `26ele_ga_3view.svg`, `26ele_inboard.svg`, `26ele_station_offsets.txt`). Computed by `fischer26ele_loft.py`; this page is generated from it.

> **KEY TAKEAWAY:** The well closes flush — the belly is flat across the whole {n(loft.R_APERTURE * 1000, 1)} mm-radius aperture (relief {n(loft.PANEL_RELIEF_MAX * 1000, 2)} mm), so the panel is a flat plate with no step to price when held under the admissible {n(loft.K_ADM * 1e6, 0)} µm — and the re-integrated polar lands on layer 1's: CD0 {loft.CD0_LE_MESH:.5f} against {loft.CD0_L1_POLAR:.5f} ({loft.DCD0_VS_L1 / loft.CD0_L1_POLAR:+.2%}, {loft.DT_ONSTATION_H * 60:+.2f} min on station). **But the vacated nose does not hold what layer 1 hung in it.** Layer 1 assumed room for {pd.NOSE_P_MAX_VOLUME} strings and adopted {pd.DP_NOSE}; the 26E's packer, searched exhaustively for the module-and-tray pair, finds room for **{loft.P_MAX_TRAY} strings with the SDR tray** ({loft.P_MAX_NOTRAY} with no tray), and layer 1's module, tray and closure-panel stations sit below the belly line (z {pd.Z_NOSE_MODULE * 1000:+.0f}, {pd.Z_SDR_CORE * 1000:+.0f}, {pd.Z_WELL_CLOSURE * 1000:+.0f} mm against the belly at {loft.Z_BELLY_LOFT * 1000:+.1f}). Layer 1's {pd.DP_NOSE} strings and the tray both fit only if the crash keel's bulkhead and the main pack move **{loft.SHIFT_LOFT * 1000:.0f} mm aft** (one grid step less does not fit): the aircraft stays {n(loft.MTOW, 2)} kg, {n(pd.E_USABLE_WH, 0)} Wh and {n(loft.ADOPTED['mission']['t'], 2)} h on station, but the CG moves {(loft.X_CG_PACKED - pd.X_CG) * 1000:+.0f} mm to {loft.CG_FRAC_PACKED:.1%} MAC and the aft margin falls from {pd.SM_AFT:.1%} to **{loft.SM_AFT_PACKED:.1%}** (target {loft.SM_TARGET:.0%}, no lead). With the ball gone the belly is the lowest point of the pod: the mast-gimbal pod touches at **{loft.ROLL_STRIKE_POD_LOFT:.2f}°** of roll on the loft's belly (layer 2 drew {loft.ROLL_STRIKE_POD_SD:.2f}° on a belly {abs(loft.Z_BELLY_ERROR_SD) * 1000:.0f} mm too low), and a propeller stopped vertical is {abs(loft.PROP_TIP_CLEAR_CONTACT) * 1000:.0f} mm into the ground at first contact on the shorter bag — park it horizontal (R-loft-LE-5). TRL 2: nothing here has been tested.

### 1. The turret well, closed

| | value |
|---|---:|
| aperture radius on the belly line (the ball's chord circle) | {n(loft.R_APERTURE * 1000, 1)} mm |
| aperture area (layer 2: {n(loft.A_APERTURE_SD * 1e4, 1)} cm² on the full ball diameter) | {n(loft.A_APERTURE_PLAN * 1e4, 1)} cm² |
| OML relief inside the aperture against the belly plane | {n(loft.PANEL_RELIEF_MAX * 1000, 2)} mm |
| bond land the pod structure leaves, narrowest (at {loft.FLANGE_MIN_DEG:.0f}° from +x) | {n(loft.FLANGE_MIN * 1000, 1)} mm (layer 2: {loft.FLANGE_REQ * 1000:.0f}) |
| share of the circle with less land than layer 2 assumed | {loft.FLANGE_SHORT_FRAC:.0%} |
| bond margin on the land available, at layer 2's ultimate pressure | {loft.MS_PANEL_BOND_LOFT:+,.0f} |
| admissible step k_adm = 100 ν/U (Schlichting), {n(pd.STATION_ALT, 0)} m MSL, {n(loft.V_STATION, 2)} m/s | {n(loft.K_ADM * 1e6, 1)} µm |
| closure panel mass, built up (layer 1's ASSUMED row: {loft.M_PANEL_L1:.3f} kg) | {loft.M_PANEL_LOFT:.3f} kg |

The panel is a flat sandwich plate in the belly plane, flush by construction. What differs from layer 2's drawing is the bond land (R-loft-LE-2) and the panel mass.

### 2. Wetted areas on the closed meshes and the drag polar

| Component | 26E mesh, m² | 26E-LE mesh, m² | Δ |
|---|---:|---:|---:|
{swet_rows}

CD0 at the station: layer 1's handbook polar {loft.CD0_L1_POLAR:.5f}; this file's closed-well polar {loft.CD0_LE_MESH:.5f} ({loft.DCD0_VS_L1:+.5f}); the 26E configuration at the same point {loft.CD0_26E_AT_STATION:.5f}. On-station time {n(pd.T_ONSTATION, 4)} h → {n(loft.T_ONSTATION_LE_MESH, 4)} h. Excrescence added for the panel: {loft.EXCRESCENCE_CD0:.5f} (R-loft-LE-1).

### 3. The nose re-packed

Capacity of the unmoved well, one module: **{loft.P_MAX_TRAY} strings with the tray** ({loft.P_MAX_TRAY_FREE} if the tray may lie on any face), **{loft.P_MAX_NOTRAY} with none**; layer 1 assumed {pd.NOSE_P_MAX_VOLUME} and adopted {pd.DP_NOSE}. Split modules, first-fit, do not rescue it.

| Option | fits | strings | shift, mm | aft SM | MTOW, kg | Wh | t on station, h | does not fit |
|---|:---:|---:|---:|---:|---:|---:|---:|---|
{opt_rows}

Adopted ({loft.ADOPTION_RULE}). As packed:

| Box | x0, m | x1, m | width, m | z0, m | z1, m |
|---|---:|---:|---:|---:|---:|
{box_rows}

`NOSE_MODULE_BOX` {loft.NOSE_MODULE_BOX[0] * 1000:.0f} × {loft.NOSE_MODULE_BOX[1] * 1000:.0f} × {loft.NOSE_MODULE_BOX[2] * 1000:.0f} mm; `TRAY_BOX` {loft.TRAY_BOX[0] * 1000:.0f} × {loft.TRAY_BOX[1] * 1000:.0f} × {loft.TRAY_BOX[2] * 1000:.0f} mm at x {loft.TRAY_STATION[0]:.3f} m; keel bulkhead x {loft.X_KEEL_BULKHEAD_LOFT:.3f} m.

### 4. As-packed stations and CG against layer 1's arms

| Item | x layer 1 | x packed | Δ mm | z layer 1 | z packed | Δ mm |
|---|---:|---:|---:|---:|---:|---:|
{st_rows}

| Fit | kg | CG on layer 1's arms | CG as packed | Δ mm |
|---|---:|---:|---:|---:|
{cg_rows}

Mass deltas against the layer-1 rows replaced (none adopted into `pd.MTOW`; layer 1's closure stands):

| pd.MASS_ITEMS row | basis (pd.MASS_BASIS) | kg layer 1 | kg here | Δ | why |
|---|---|---:|---:|---:|---|
{mass_rows}

### 5. The ground line

| Roll to first strike, ° | layer 2 | this file (centre-line pivot) | chine pivot |
|---|---:|---:|---:|
{roll_rows}

| Low point | height at first contact, m | at rest, m |
|---|---:|---:|
{ground_rows}

### 6. Findings

| File | Symbol | Layers 1–2 | This file | Corrected as |
|---|---|---:|---:|---|
{up_rows}

| Parent function | What it binds | What this file did |
|---|---|---|
{api_rows}

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 8. Requirements issued (R-loft-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

### 9. Assumed, not derived or cited

| Assumption | Replaced by |
|---|---|
{ass_rows}

### Files written by `fischer26ele_loft.py`

| File |
|---|
{out_rows}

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
