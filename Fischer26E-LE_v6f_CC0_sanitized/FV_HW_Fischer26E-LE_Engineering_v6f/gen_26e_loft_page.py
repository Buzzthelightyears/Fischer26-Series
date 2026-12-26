#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_loft.md from fischer26e_loft.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_loft as lo

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_loft.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lo.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def mm(x, d=0):
    return n(x * 1000, d)


def main():
    listing = capture()
    P = lo.POD
    lay = lo.LAYOUT
    sl, dm = lay["sl"], lay["dome_info"]
    cb = lo.CANOPY_BOX
    ti = lo.THICK_INS
    fine_l1 = pd.L_POD / pd.D_POD_EQ
    swet5 = sum(lo.SWET[k] for k in lo.SWET_L1)
    p1, p2 = lo.PERF_L1, lo.PERF_LOFT
    worst_prop = min(h for k, h in lo.GROUND_REST if k.startswith("prop blade stopped"))
    worst_mast = min(h for k, h in lo.GROUND_REST if k.startswith("mast tip"))
    aft_ok = "met" if lo.SM_AFT_LOFT_M >= pd.SM_GATE else "**FAILED**"
    fwd_ok = "met" if lo.SM_FWD_LOFT <= pd.SM_GATE_HI else "**FAILED**"
    ost_ok = "met" if p2["t"] >= pd.T_ONSTATION_REQ else "**FAILED**"
    bt_ok = "inside" if lo.BOATTAIL_LOCAL_MAX_DEG <= lo.BOATTAIL_MAX_DEG else "**over**"
    inwake = "inside" if lo.HT_OFFSET < lo.R_WAKE_CRUISE else "outside"
    b1 = lo.BAY_L1
    l1_fits = "everything fits" if not b1["missing"] else \
        "the " + "; ".join(b1["missing"]) + " does not fit"
    conv = {r[0]: r for r in lo.CONVERGENCE}
    pk1 = lo.PACK_L1["layer 1 X_PACK_C"]
    sib = "; ".join(f"`{nm}` {'present' if have else 'absent (fallback)'}"
                    for nm, have in (("rec", lo.HAVE_REC), ("prop", lo.HAVE_PROP),
                                     ("install", lo.HAVE_INSTALL), ("env", lo.HAVE_ENV)))

    geo_rows = "\n".join(f"| {lab} | {a} | {b} |" for lab, a, b in (
        ("length (m)", n(pd.L_POD, 3), f"**{n(lo.L_POD_LOFT, 3)}** ({lo.DL_POD:+.3f})"),
        ("equivalent diameter, pack-bay section (mm)", mm(pd.D_POD_EQ, 1), f"**{mm(lo.D_POD_EQ_LOFT, 1)}**"),
        ("equivalent diameter, true max section (mm)", "—",
         f"**{mm(lo.D_POD_EQ_MAX_LOFT, 1)}** at x {n(lo.X_MAX_SECTION, 3)} m"),
        ("fineness L/d_eq (true max section)", n(fine_l1, 2), f"**{n(lo.FINENESS_LOFT, 2)}**"),
        ("pack-bay section inside W × H (mm)", f"{mm(lo.VOL_L1['W_in'])} × {mm(lo.VOL_L1['H_in'])}",
         f"{mm(2 * (P.a_max - lo.POD_WALL_T))} × {mm(2 * (P.b_max - lo.POD_WALL_T))}"),
        ("max section outside W × H (mm)", "—", f"{mm(lo.POD_W_MAX)} × {mm(lo.POD_H_MAX)} "
                                                f"({n(lo.A_MAX_SECTION * 1e4, 1)} cm²)"),
        ("enclosed volume (L)", "—", n(lo.VOL_POD * 1000, 1)),
        ("steepest local boat-tail (°)", "—", f"{n(lo.BOATTAIL_LOCAL_MAX_DEG, 1)} ({bt_ok} the "
                                              f"{lo.BOATTAIL_MAX_DEG:.0f}° limit)"),
        ("pack station x (m)", n(pd.X_PACK_C, 3), f"{n(lo.X_PACK_LOFT, 3)} ({lo.DX_PACK * 1000:+,.0f} mm)"),
        ("pod row mass (kg)", n(lo.ROW[lo.POD_ROW][1], 3), f"{n(lo.POD_MASS_LOFT, 3)} ({lo.POD_MASS_DELTA:+.3f})"),
    ))

    ins_rows = "\n".join(
        f"| {r['label']}{' (**adopted**)' if r is lo.ADOPTED else ''} | {mm(r['t_ins'])} | "
        + (f"yes | {n(r['pod'].L, 3)} | {n(r['x_pack'], 3)} | {n(r['cg'], 4)} | {pd.cg_frac(r['cg']):.2%} |"
           if r["fits"] else
           f"**no** | — | — | — | wing must rise {mm(lo.WING_RAISE_UNFIT[r['label']], 1)} mm |")
        for r in lo.LAYOUTS)

    box_rows = "\n".join(
        f"| {b.name} | {n(b.x0, 3)}–{n(b.x1, 3)} | {mm(2 * b.hw)} | {mm(b.z0, 1)}…{mm(b.z1, 1)} | {n(b.xc, 3)} |"
        for b in lo.BOXES)

    mass_rows = "\n".join(
        f"| {a[0]} | {n(a[1], 3)} | {n(b[1], 3)} | {n(a[2], 3)} | {n(b[2], 3)} | {(b[2] - a[2]) * 1000:+,.0f} |"
        for a, b in zip(pd.MASS_ITEMS, lo.rows_as_packed(lo.LAYOUT_M))
        if abs(b[2] - a[2]) > lo.FIT_TOL or abs(b[1] - a[1]) > lo.FIT_TOL)

    fit_rows = "\n".join(
        f"| {nm} | {n(m_, 2)} | {n(x_, 3)} | {f_:.2%} | {sm_:.2%} | {rm[4]:.2%} | {cl[3]:.2%} |"
        for (nm, m_, x_, f_, sm_, _z), rm, cl in zip(lo.FIT_TABLE, lo.FIT_TABLE_M, pd.cg_cases()))

    swet_rows = "\n".join(
        f"| {k} | {n(lo.SWET_L1[k], 4)} | {n(lo.SWET[k], 4)} | {lo.SWET[k] / lo.SWET_L1[k]:.3f} |"
        for k in lo.SWET_L1)

    cd_rows = "\n".join(
        f"| {k} | {lo.CD0_PARTS_L1[k]:.5f} | {lo.CD0_PARTS_LOFT[k]:.5f} | "
        f"{lo.CD0_PARTS_LOFT[k] - lo.CD0_PARTS_L1[k]:+.5f} |"
        for k in lo.CD0_PARTS_L1)

    ground_rows = "\n".join(
        f"| {k} | {mm(h1)} | {mm(h0)} | {mm(h2)} | {mm(h3)} | "
        f"{'**strikes**' if min(h1, h0) < 0 else ('strikes only on an emptied bag' if h2 < 0 else 'clear')} |"
        for (k, h1), (_, h0), (_, h2), (_, h3) in zip(lo.GROUND_CONTACT, lo.GROUND_SETTLED, lo.GROUND_REST,
                                                     lo.GROUND_REST_PITCHED))
    turret_txt = ((f"The nose is round on the retracted {mm(pd.GIMBAL_D)} mm ball (r {mm(P.a_t, 1)} mm, belly line z "
                   f"{mm(P.z_belly, 1)} mm)") if lo.TURRET_RETRACTS_LOFT else
                  (f"No turret retract (`rec`, A-50): the {mm(pd.GIMBAL_D)} mm ball rides {pd.GIMBAL_EXPOSED:.0%} proud "
                   f"through a belly aperture, and the nose holds only its cap — a least-area ellipse centred on the "
                   f"flat belly line (z {mm(P.z_belly, 1)} mm), {mm(2 * P.a_t, 1)} mm wide and {mm(P.b_t, 1)} mm above "
                   f"it, {n(P.area(P.x_t) * 1e4, 1)} cm² against the pack bay's {n(lo.A_MAX_SECTION * 1e4, 1)} cm²"))
    roll_txt = "; ".join(f"{k} {n(a, 1)}°" for k, a in lo.ROLL_MARGIN)
    for_txt = ", ".join(f"{k} {v:.1%}" for k, v in lo.FOR_BLOCKERS.items())

    up = [("fischer26e_pd.py", name.strip(),
           n(b_, 3), n(a_, 3), f"{d_:+.3f} against a {n(tol, 3)} tolerance — "
           + ("**converged**" if ok_ else "**outside: a finding**"))
          for name, a_, b_, d_, tol, ok_ in lo.CONVERGENCE]
    up.append(("fischer26e_pd.py", "X_NOSE_KIT_AFT", n(pd.X_NOSE_KIT_AFT, 3), f"module face {n(pk1['fwd'], 3)}",
               f"the built module at X_PACK_C {'clears' if pk1['m_kit'] >= 0 else '**overlaps**'} the kit face by "
               f"{mm(abs(pk1['m_kit']), 1)} mm (layer 1 checks the bare block: {mm(pk1['m_block_kit'], 1)} mm)"))
    up.append(("fischer26e_pd.py", "ETA_TAIL", n(pd.ETA_TAIL, 2), "`dyn`",
               f"h-tail {mm(lo.HT_OFFSET)} mm above the thrust line, {inwake} the {mm(lo.R_WAKE_CRUISE)} mm cruise "
               f"slipstream (A-39, R-LOFT-6)"))
    if ti and ti["net"] < 0:
        up.append(("fischer26e_env.py", "INS_T_ADOPTED", mm(lo.T_INS_LOFT), mm(ti["t"]),
                   f"net {ti['net']:+.3f} kg on the aircraft (R-LOFT-7)"))
    up_rows = "\n".join(f"| `{f}` | {s} | {a} | {b} | {c} |" for f, s, a, b, c in up)

    closed_rows = "\n".join(f"| **{k}** | {why} |" for k, why in lo.CLOSED)
    req_rows = "\n".join(f"| **{k}** | {txt} |" for k, txt in lo.requirements())
    file_rows = "\n".join(
        f"* `out/{f}` — {os.path.getsize(os.path.join(lo.OUT_DIR, f)):,} bytes" for f in lo.OUTPUT_FILES)

    if ti is None:
        alt_txt = "There is no other insulation option to price."
    elif ti["fits"]:
        alt_txt = (f"Adopted: {lo.ADOPTED['label']} {mm(lo.T_INS_LOFT)} mm ({lo.ADOPTION_RULE}). The alternative, "
                   f"{ti['label']} {mm(ti['t'])} mm, saves {-ti['dm_ins']:.3f} kg of foam and heater energy and FITS, but "
                   f"its section ({mm(2 * ti['a'])} × {mm(2 * ti['b'])} mm, d_eq {mm(ti['d_eq'], 1)} mm) costs "
                   f"{ti['dm_pod']:+.3f} kg of pod shell and frames and CD0 {ti['dcd0']:+.5f} ({ti['dP']:+.1f} W, "
                   f"{ti['dm_pack']:+.3f} kg of pack for the same {n(pd.T_ONSTATION_REQ, 1)} h). Net **{ti['net']:+.3f} kg** "
                   f"— {'lighter: a finding for `env` (R-LOFT-7)' if ti['net'] < 0 else 'the adopted option stands'}.")
    else:
        alt_txt = (f"Adopted: {lo.ADOPTED['label']} {mm(lo.T_INS_LOFT)} mm ({lo.ADOPTION_RULE}). The alternative, "
                   f"{ti['label']} {mm(ti['t'])} mm, does not pass under the wing carry-through: the wing must rise "
                   f"**{mm(ti['raise_'], 1)} mm**; CD0 {ti['dcd0']:+.5f} (estimate), {ti['dm_pack']:+.3f} kg of pack. "
                   f"Net **{ti['net']:+.3f} kg** (R-LOFT-7).")
    bay_txt = (f"On layer 1's {n(pd.L_POD, 3)} m pod the bay aft of the root TE holds {n(b1['cap'] * 1000, 1)} L at "
               f"{lo.CANOPY_FILL:.0%} fill against `rec`'s {n(lo.V_CANOPY * 1000, 1)} L canopy — "
               + ("it fits" if b1["fits"] else f"**short by {n((b1['need'] - b1['cap']) * 1000, 1)} L**"))
    kt = (f"Re-lofted on the re-baselined aircraft (wing root LE at {n(pd.X_LE_ROOT, 2)} m, {n(pd.B_SPAN, 2)} m span, "
          f"{n(pd.MTOW, 2)} kg), {lo.N_CONVERGED} of {len(lo.CONVERGENCE)} layer-1 snapshots converge. The pack-bay "
          f"section round the {mm(lo.T_INS_LOFT)} mm-insulated module reproduces layer 1's d_eq "
          f"(**{mm(lo.D_POD_EQ_LOFT, 1)} mm** against {mm(pd.D_POD_EQ, 1)}), but "
          + (f"the true max section is {lo.max_section_where()} "
             f"(d_eq **{mm(lo.D_POD_EQ_MAX_LOFT, 1)} mm**). " if lo.MAX_SECTION_IS_TURRET else "the pack bay is the max section. ")
          + bay_txt + (f", so the pod stretches to **{n(lo.L_POD_LOFT, 3)} m ({lo.DL_POD:+.3f})**: POD_AFT_OF_TE "
                       f"{n(lo.POD_AFT_OF_TE_LOFT, 3)} m against layer 1's {n(pd.POD_AFT_OF_TE, 3)}. " if lo.DL_POD > 0
                       else f"; the pod is {n(lo.L_POD_LOFT, 3)} m. ")
          + f"The built pack module at layer 1's X_PACK_C {'clears' if pk1['m_kit'] >= 0 else '**overlaps**'} "
          f"X_NOSE_KIT_AFT by {mm(abs(pk1['m_kit']), 1)} mm (layer 1 checks the bare cell block) and sits "
          f"{mm(pk1['m_wing'])} mm ahead of the wing carry-through; holding layer 1's CG puts it at x "
          f"{n(lo.X_PACK_LOFT, 3)} m ({lo.DX_PACK * 1000:+.0f} mm). Aft static margin as packed **{lo.SM_AFT_LOFT_M:.2%}** "
          f"({aft_ok} against the {pd.SM_GATE:.0%} gate). The pod mesh wets {n(lo.SWET['pod'], 3)} m² against the "
          f"handbook's {n(lo.SWET_L1['pod'], 3)} (five parts {n(swet5, 3)} vs {n(lo.SWET_TOTAL_L1, 3)}), so CD0 moves "
          f"{lo.DCD0:+.5f} and on-station time {n(p1['t'], 3)} → {n(p2['t'], 3)} h ({ost_ok}). The drawn pod weighs "
          f"**{n(lo.POD_MASS_LOFT, 3)} kg** ({lo.POD_MASS_DELTA:+.3f} on pd.POD_MASS, "
          f"{'converged' if conv['pod mass (kg, POD_MASS)'][5] else 'a finding'}). The h-tail sits {inwake} the "
          f"cruise slipstream (A-39, R-LOFT-6), and at rest on the airbag a stopped-vertical prop blade and a "
          f"down-pointing mast go {mm(-worst_prop)} and {mm(-worst_mast)} mm into the ground (R-LOFT-2, R-LOFT-3).")
    md = f"""<a id="fischer26e-loft"></a>
<!-- page: /chapters/fischer26e-outer-mould-line.html | slug: fischer26e-outer-mould-line -->

```yaml
id: "F.E-LOFT"
title: Fischer 26E — Outer Mould Line, Packaging and Geometry
cluster: FISCHER26
source: /chapters/fischer26e-outer-mould-line.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-REC", "F.E-PROP", "F.E-INSTALL", "F.E-ENV"]
related: ["F.E-LAM", "F.E-ISR", "F.E-OPS", "F.M-SD"]
influences: ["F.E-MASS", "F.E-DYN", "F.E-SIG", "F.E-MFG", "F.E-REC"]
status: reference
trl: 2
```

## Fischer 26E — Outer Mould Line, Packaging and Geometry

*Source page:* `/chapters/fischer26e-outer-mould-line.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-LOFT

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The pod as a family of superellipse sections on monotone cubic curves, its pack-bay section solved as the least-area superellipse round layer 1's cell block; the SD7062 wing on layer 1's planform, twist and dihedral; booms, tails, Starlink fairing, dome, mast-gimbal pods and turret at their stations, moved where they collide. A deterministic bin-packer places every pod-internal row of `pd.MASS_ITEMS`, finds the least pod length and the pack station that holds layer 1's CG; `pd.drag_polar()` is re-run on mesh-integrated wetted areas; prop, slipstream, ground, roll and turret field-of-regard clearances are checked; and the geometry files are written. Computed by `fischer26e_loft.py`; this page is generated from it. Siblings used where they import: {sib}.

> **KEY TAKEAWAY:** {kt}

### 1. The pod

Sections |y/a|^n + |(z − z_c)/b|^n = 1, n {lo.N_END:.0f} at the turret and the bulkhead and {lo.N_MID:.0f} over the pack bay; wall {mm(lo.POD_WALL_T)} mm, item clearance {mm(lo.ITEM_CLEAR)} mm, pack enclosure {mm(lo.PACK_ENCL_T)} mm. {turret_txt}; the tail cone starts at x {n(P.x_taper, 3)} m and closes at a mean {lo.BOATTAIL_DEG:.0f}° on the {mm(lo.D_BULKHEAD_LOFT)} mm motor bulkhead ({lo.D_BULKHEAD_SRC}). The thrust line (bulkhead centre) is at z {mm(lo.Z_THRUST, 1)} mm, offset {(lo.Z_THRUST - lo.CG_Z_PACKED) * 1000:+.1f} mm on the as-packed CG (R-DYN-4).

| Pod | layer 1 | loft |
|---|---:|---:|
{geo_rows}

### 2. Packaging

| Insulation option | t (mm) | fits | L_pod (m) | x_pack (m) | CG x (m) | CG %MAC |
|---|---:|---|---:|---:|---:|---:|
{ins_rows}

| Item (adopted layout) | x (m) | W (mm) | z (mm) | x_c (m) |
|---|---|---:|---|---:|
{box_rows}

Feasible pack run ahead of the carry-through: x {n(lo.ADOPTED['feas'][0], 3)}–{n(lo.ADOPTED['feas'][1], 3)} m. Recovery bay {n(cb.x0, 3)}–{n(cb.x1, 3)} m under a {mm(lo.HATCH_L)} mm dorsal hatch, {n(cb.vol * 1000, 1)} L housed; the hatch ends {mm(lo.PROP_HATCH_GAP)} mm ahead of the prop plane. {bay_txt}. Starlink at x {n(sl['x'], 3)} ({sl['moved']:+.3f} m on layer 1) with {n(lo.STARLINK_RAMP, 0)}:1 fairing ramps (aft sky mask {n(sl['mask_aft'], 1)}°, limit {lo.STARLINK_SKY_ELEV:.0f}°); the dome at x {n(dm['x'], 3)} ({dm['moved']:+.3f} m), {dm['where']}.

### 3. Weight and balance as packed

Rows whose mass or station changes (layer 1's masses at the loft's stations, with the drawn pod row):

| `pd.MASS_ITEMS` row | kg L1 | kg loft | x L1 (m) | x loft (m) | Δx (mm) |
|---|---:|---:|---:|---:|---:|
{mass_rows}

Neutral point with the loft's pod: {lo.X_NP_LOFT:.2%} MAC (layer 1 {lo.X_NP_L1:.2%}).

| Fit | kg | x (m) | %MAC | SM | SM, loft pod mass | layer 1 %MAC |
|---|---:|---:|---:|---:|---:|---:|
{fit_rows}

Envelope {lo.CG_FWD_LOFT:.2%}..{lo.CG_AFT_LOFT:.2%} MAC (layer 2 {sd.CG_FWD:.2%}..{sd.CG_AFT:.2%}); forward SM {lo.SM_FWD_LOFT:.2%} against the {pd.SM_GATE_HI:.0%} limit ({fwd_ok}).

### 4. What the loft does to the drag

| Component | handbook (m²) | mesh (m²) | ratio |
|---|---:|---:|---:|
{swet_rows}
| **five parts** | **{n(lo.SWET_TOTAL_L1, 3)}** | **{n(swet5, 3)}** | {swet5 / lo.SWET_TOTAL_L1:.3f} |

The wing-body junction is {n(lo.L_JUNCTION, 3)} m both sides; the {mm(lo.FILLET_R)} mm fillet changes the wetted area by {lo.FILLET_DSWET:+.4f} m² and weighs {n(lo.FILLET_MASS, 3)} kg (R-PD-FILLET).

| CD0 part | layer 1 | loft | Δ |
|---|---:|---:|---:|
{cd_rows}
| **CD0** | **{lo.CD0_L1:.5f}** | **{lo.CD0_LOFT:.5f}** | **{lo.DCD0:+.5f}** |

Cruise {n(p1['V'], 2)} → {n(p2['V'], 2)} m/s, L/D {n(p1['LD'], 2)} → {n(p2['LD'], 2)}, {n(p1['P'], 0)} → {n(p2['P'], 0)} W; on station {n(p1['t'], 3)} → {n(p2['t'], 3)} h against {n(pd.T_ONSTATION_REQ, 1)} h ({ost_ok}).

### 5. Clearances

Prop plane x {n(lo.X_PROP, 3)} m ({lo.X_PROP_SRC}), D {n(lo.PROP_D_LOFT, 3)} m ({lo.PROP_SRC}): tip to boom skin {mm(lo.PROP_BOOM_CLEAR)} mm, disc to h-tail LE {n(lo.PROP_TAIL_AXIAL, 3)} m. Slipstream far-wake radius {mm(lo.R_WAKE_CRUISE)} mm at cruise, {mm(lo.R_WAKE_LAUNCH)} mm at launch, {mm(lo.R_WAKE_STATIC)} mm static; the h-tail is {mm(lo.HT_OFFSET)} mm above the thrust line. Ground heights (mm) with `rec`'s adopted bag h0 {mm(lo.H0_BAG)} mm, settled {mm(lo.H_SETTLED_BAG)} mm ({lo.H_SETTLED_SRC}), emptied onto its {mm(lo.H_RES_BAG)} mm residual, hang {n(lo.THETA_HANG, 0)}° nose-up:

| Low point | first contact | settled, level | emptied, level | emptied, hung | |
|---|---:|---:|---:|---:|---|
{ground_rows}

Roll at rest on the bag before contact: {roll_txt}. Turret field of regard (deployed ball): {lo.FOR_CLEAR_FRAC:.1%} of the solid angle from nadir to just above the horizon is clear; blocked by {for_txt}.

### 6. The priced alternative

{alt_txt}

### 7. Mesh and geometry outputs

{lo.N_COMPONENTS} closed components, {lo.N_TRIANGLES:,} triangles, Euler characteristic sum {lo.EULER_TOTAL}. The files `main()` writes under `out/`:

{file_rows}

### 8. Upstream findings and requirements

| File | figure | layer 1 | loft | verdict |
|---|---|---|---|---|
{up_rows}

| Closed | how |
|---|---|
{closed_rows}

| Requirement | acceptance |
|---|---|
{req_rows}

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
