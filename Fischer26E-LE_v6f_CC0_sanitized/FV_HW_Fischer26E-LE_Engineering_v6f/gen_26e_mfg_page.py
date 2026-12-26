#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_mfg.md from fischer26e_mfg.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_mfg as mfg

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_mfg.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mfg.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def eur(lo, hi):
    return f"€{lo:,.0f}–{hi:,.0f} (${mfg.usd(lo):,.0f}–{mfg.usd(hi):,.0f})"


def cell(x):
    return "–" if x is None else (f"{x:,.4g}" if abs(x) < 1e5 else f"{x:,.0f}")


def main():
    listing = capture()
    st = mfg.STACK
    found = ", ".join(f"`{t}`" for t, h in mfg.SIBLINGS if h) or "none"
    absent = ", ".join(f"`{t}`" for t, h in mfg.SIBLINGS if not h) or "none"

    part_rows = "\n".join(
        f"| {p.dwg} | {p.name} | {p.mould} | {n(p.ply_m2)} | {n(p.core_m2)} | {n(p.mass, 3)} | "
        f"{n(mfg.PART_HOURS[p.dwg]['total'], 1)} |" for p in mfg.PARTS)
    cure_a = " → ".join(f"{T:.0f} °C × {h:.0f} h" for T, h in mfg.POSTCURE)
    cure_b = " → ".join(f"{T:.0f} °C × {h:.0f} h" for T, h in mfg.POSTCURE_BOND)
    tool_rows = "\n".join(f"| {g} | {nm} | {q} | {n(m, 0)} | {lo:,.0f} | {hi:,.0f} |"
                          for g, nm, q, m, lo, hi in mfg.TOOLING)
    hours_rows = "\n".join(f"| {nm} | {n(h, 1)} |" for nm, h in mfg.ASSY_ROWS)
    pack_rows = "\n".join(f"| {st_} | {n(lab, 2)} | {n(el if el is not None else lab, 1)} | {pre} |"
                          for st_, lab, el, pre in mfg.PACK_LINE)
    gdt_rows = "\n".join(f"| {i} | {f} | {c} | {t} | {w} |" for i, f, c, t, w in mfg.GDT)
    stack_rows = "\n".join(f"| {nm} | {n(v * 1000, 2)} | ±{n(t * 1000, 2)} | {src} |"
                           for nm, v, t, src in st["rows"])
    bom_rows = "\n".join(
        f"| {r['dwg']} | {r['name']} | {n(r['kg'], 3)} | {r['mat']} | {r['src']} | {r['lo']:,.0f} | "
        f"{r['hi']:,.0f} | {r['basis']} |" for r in mfg.BOM)
    recon_rows = "\n".join(f"| {nm} | {n(old, 3)} | {n(new, 3)} | {new - old:+.3f} | {src} |"
                           for nm, old, new, src in mfg.RECON)
    cost_rows = "\n".join(
        f"| {g} | {c['bought'][0]:,.0f}–{c['bought'][1]:,.0f} | {n(c['hours'], 1)} | "
        f"{c['total'][0]:,.0f}–{c['total'][1]:,.0f} |" for g, c in mfg.COST.items())
    qual_rows = "\n".join(f"| {nm} | {lo:,.0f}–{hi:,.0f} |" for nm, lo, hi in mfg.QUAL_ROWS)
    atp_rows = "\n".join(
        f"| {a['id']} | {a['item']} | {a['method']} | {cell(a['lo'])} | {cell(a['hi'])} | {a['unit']} | "
        f"{a['src']} |" for a in mfg.ATP)
    req_rows = "\n".join(f"| **{rid}** | {txt} |" for rid, txt in mfg.REQUIREMENTS)
    find_rows = "\n".join(f"| {'UPSTREAM' if k == 'UPSTREAM' else 'sibling'} | `{f}` | `{sym}` | {old} | {new} | {why} |"
                          for k, f, sym, old, new, why in mfg.FINDINGS)
    ts = mfg.TAIL_SENS
    claim = "does not hold" if not mfg.F7E_CLAIM_HOLDS else "holds"
    movers = ", ".join(f"{nm.split(' (')[0]} {d:+.2f} kg" for nm, d, _s in mfg.RECON_MOVED[:4]) or "none"
    conv = "inside" if mfg.MTOW_CONVERGED else "outside"
    if mfg.ATP22_PASSES_AT_BOM:
        energy = (f"at that mass the {pd.T_ONSTATION_REQ:.1f} h mission needs {n(mfg.E_REQ_AT_BOM, 0)} Wh and the "
                  f"{pd.PACK['S']}S{pd.PACK['P']}P pack's {n(pd.E_USABLE_WH, 0)} Wh **passes** ATP-22 "
                  f"({n(mfg.T_ONSTATION_AT_BOM, 2)} h on station)")
    else:
        rz = mfg.PACK_RESIZE
        energy = (f"at that mass the {pd.T_ONSTATION_REQ:.1f} h mission needs {n(mfg.E_REQ_AT_BOM, 0)} Wh against the "
                  f"{pd.PACK['S']}S{pd.PACK['P']}P pack's {n(pd.E_USABLE_WH, 0)} Wh, so ATP-22 — re-set on the aircraft "
                  f"this BOM weighs — **fails on a nominal pack** ({n(mfg.T_ONSTATION_AT_BOM, 2)} h on station)"
                  + (f"; the pack alone closes it at {pd.PACK['S']}S{rz['P']}P and {n(rz['m'], 1)} kg with the wing "
                     f"held, a lower bound on pd's re-size" if rz else "; no pack-only resize closes it"))
    conv_rows = "\n".join(f"| {nm} | {d:+.3f} | {src} |" for nm, d, src in mfg.RECON_MOVED) or "| none | – | – |"
    find_rows = find_rows or "| – | – | – | – | – | none open |"

    md = f"""<a id="fischer26e-mfg"></a>
<!-- page: /chapters/fischer26e-manufacturing.html | slug: fischer26e-manufacturing -->

```yaml
id: "F.E-MFG"
title: Fischer 26E — Manufacturing Plan, Tooling, BOM, Cost and Acceptance Test
cluster: FISCHER26
source: /chapters/fischer26e-manufacturing.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-LAM", "F.E-LOFT", "F.E-REC", "F.E-INSTALL", "F.E-ISR", "F.E-PROP", "F.E-FLUTTER", "F.E-ENV", "F.E-SYS", "F.E-OPS", "F.E-DYN", "F.7E"]
related: ["F.E-MASS", "F.M-SD"]
influences: ["F.E-MASS", "F.7E"]
status: reference
trl: 2
```

## Fischer 26E — Manufacturing Plan, Tooling, BOM, Cost and Acceptance Test

*Source page:* `/chapters/fischer26e-manufacturing.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-MFG

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The drawing tree, the process sheet and cure cycle for every laminated part, the tooling list with masses and costs, the shop-hour build-up, the {pd.PACK['S']}S{pd.PACK['P']}P pack assembly line with its ESD and thermal-runaway precautions, GD&T on the interfaces that set how the aircraft flies, the pack-bay stack-up against the pod's inner mould line, a costed bill of materials, the unit cost against the F.7E's €{mfg.F7E_UNIT_COST_LO:,.0f}–{mfg.F7E_UNIT_COST_HI:,.0f}, recurring and non-recurring cost for a {mfg.LOT_N}-unit lot, and a {mfg.N_ATP}-line acceptance test procedure. Computed by `fischer26e_mfg.py`; this page is generated from it. Wave-1 modules found: {found} (absent: {absent}). `fischer26e_mass.py` and `fischer26e_fcs.py` are deliberately not imported — `mass` owns the composed MTOW. Re-baseline 2: the aircraft is layer 1's {n(pd.MTOW, 2)} kg, {n(pd.S_REF, 2)} m² / {n(pd.B_SPAN, 2)} m wing for {pd.T_ONSTATION_REQ:.1f} h on station, with the N6 turret built and priced. EUR throughout, USD in parentheses at {mfg.EUR_USD:.4f} USD/EUR ({mfg.EUR_USD_SRC}).

> **KEY TAKEAWAY:** The F.7E's **€{mfg.F7E_UNIT_COST_LO:,.0f}–{mfg.F7E_UNIT_COST_HI:,.0f} per aircraft {claim}** on the re-baselined aircraft. The first unit costs **{eur(mfg.UNIT_T1_LO, mfg.UNIT_T1_HI)}**, and the {mfg.LOT_N}-unit lot average on an {mfg.LC_LABOUR:.0%} labour curve is **{eur(*mfg.UNIT_LOT_AVG)}** before tooling. The payload — the N6 turret, quote-only at {eur(*mfg.GIMBAL_EUR)} ({mfg.N6_UPLIFT[0]:.1f}–{mfg.N6_UPLIFT[1]:.1f}× the F.7E's cited gimbal band), the Starlink Mini, two mast gimbals and the dome — is **{eur(*mfg.PAYLOAD_T1)}** on its own. The **airframe is {eur(*mfg.AIRFRAME_T1)}** in materials and {n(mfg.H_GROUP['airframe'], 0)} shop hours; the **pack is {eur(*mfg.PACK_T1)}**, driven by {mfg.N_CELLS} quote-only Si-anode cells at {mfg.SI_PREMIUM[0]:.0f}–{mfg.SI_PREMIUM[1]:.0f}× the cited commodity 21700. The BOM composed from the re-run build-ups weighs **{n(mfg.BOM_MASS, 2)} kg, {mfg.BOM_VS_L1_DELTA:+.2f} kg on layer 1's {n(pd.MTOW, 2)} kg — {conv} the ±{mfg.CONV_TOL_FRAC:.0%} first-article weigh band** (largest movers: {movers}); {energy}. The pack bay closes worst case with {n(st['worst'] * 1000, 1)} mm to spare; the tenth of a degree of tail incidence costs {n(ts['de_tol'], 2)}° of elevator trim against a {n(ts['reserve'], 1)}° reserve.

### 1. Drawing tree and process

{mfg.N_DRAWINGS} drawings: the general arrangement, {sum(1 for d in mfg.DWG_TREE if d[2] == 1)} installation and control drawings (wing, pod, tail group, propulsion, pack, recovery, payload, avionics and harness, environmental kit, launch interfaces, the GD&T interface control drawing, the ATP) and {sum(1 for d in mfg.DWG_TREE if d[2] == 2)} details taken from `lam`'s ply schedule and the BOM. Every laminated part is wet-laid in a female mould or on a flat table, vacuum-bagged at ≥ {mfg.VAC_KPA:.0f} kPa, gelled {mfg.RT_CURE_H:.0f} h at room temperature and post-cured **in the mould**.

| Dwg | Part | Tool | ply m² | core m² | kg | T1 h |
|---|---|---|---:|---:|---:|---:|
{part_rows}

**Cure cycle A (laminate):** layup {mfg.T_LAYUP_C[0]:.0f}–{mfg.T_LAYUP_C[1]:.0f} °C, RH ≤ {mfg.RH_LAYUP_MAX:.0%}; then {cure_a}, ramp {mfg.RAMP_K_PER_H:.0f} K/h, cool {mfg.COOL_K_PER_H:.0f} K/h to {mfg.T_DEMOULD_C:.0f} °C — {n(mfg.POSTCURE_H, 1)} h in the oven. Each hold sits {mfg.STEP_BELOW_TG_K:.0f} K under the Tg the previous hold produced (lam: a hold raises Tg {mfg.STEP_RISE_K + mfg.STEP_BELOW_TG_K:.0f} K above itself), and the last is `lam`'s stress-free {mfg.T_POST_C:.0f} °C. The moulds therefore need a tooling resin with HDT ≥ {mfg.TOOL_HDT_REQ_C:.0f} °C (R-MFG-1). **Cycle B (bonded assemblies):** {cure_b}, capped under the paste's {mfg.ADH_TG:.0f} °C Tg. **Cycle C:** the pack's potting and heater bond cure at room temperature only. **Cycle D:** the booms are bought roll-wrapped prepreg to R-LAM-10. Pot life: the worst mould is laid wet in {n(mfg.WORST_MOULD_WET_MIN, 0)} min by {mfg.CREW} laminators against {mfg.POT_LIFE_MIN:.0f} min. The busiest tool is the {mfg.BUSY_MOULD.split(' (')[0]} at {n(mfg.BUSY_MOULD_H, 0)} h per aircraft: a {mfg.LOT_N}-unit lot occupies it for {n(mfg.LOT_CALENDAR_DAYS, 0)} days.

### 2. Tooling and shop hours

| Group | Item | qty | kg | € lo | € hi |
|---|---|---:|---:|---:|---:|
{tool_rows}

Tooling, jigs, pack line and rigs: **{eur(mfg.TOOLING_LO, mfg.TOOLING_HI)}**, {n(mfg.TOOLING_MASS, 0)} kg of it, {n(mfg.MOULD_FACE_TOTAL, 2)} m² of mould face. Laminating is {n(mfg.H_LAMINATE, 1)} h of the first unit's **{n(mfg.H_T1, 0)} h**; assembly and installation:

| Operation | h |
|---|---:|
{hours_rows}
| pack assembly line | {n(mfg.H_PACK_LINE, 1)} |
| acceptance test ({mfg.N_ATP} lines) | {n(mfg.H_ATP, 1)} |

Unit {mfg.LOT_N} on the {mfg.LC_LABOUR:.0%} curve takes {n(mfg.H_10TH, 0)} h. Every rate is ASSUMED and is what the first-article time study replaces (R-MFG-10).

### 3. The pack line

One parallel group holds **{n(mfg.E_GROUP_WH, 0)} Wh and shorts at {n(mfg.I_SC_GROUP_A, 0)} A**; the pack holds {n(mfg.E_PACK_WH, 0)} Wh at {pd.V_BUS_MAX:.1f} V maximum, inside ISO 6469-3 class A. Cells are worked at ≤ {mfg.SOC_BENCH_MAX:.0%} state of charge until end-of-line, in an EPA to IEC 61340-5-1 (wrist strap ≤ {mfg.R_WRIST_MAX / 1e6:.0f} MΩ, surfaces ≤ {mfg.R_SURFACE_MAX / 1e9:.0f} GΩ), with one group boundary open at a time.

| Step | labour h | elapsed h | precaution |
|---|---:|---:|---|
{pack_rows}

### 4. GD&T and the pack-bay stack-up

Datums: A the pack-rail plane, B the plane of symmetry, C the carry-through front face (ASME Y14.5-2018).

| Interface | Feature | Control | Tolerance | Why (computed) |
|---|---|---|---|---|
{gdt_rows}

Tail incidence: the elevator moves {n(ts['dde_dit'], 2)}° per degree of `sd.I_TAIL_DEG` (`sd.trim`, mid CG, V_C), so {mfg.INC_TOL_DEG:.1f}° costs {n(ts['de_tol'], 2)}° of trim against a {n(ts['reserve'], 1)}° reserve — a trim-drag and first-flight-prediction item, not an authority item.

Stack-up across the pod at the pack module's corner height (z = ±{n(st['z'] * 1000, 1)} mm), where `loft`'s superellipse is tightest:

| Contributor | nominal mm | tolerance | source |
|---|---:|---:|---|
{stack_rows}
| **module** | **{n(st['module_w'] * 1000, 2)}** | | |
| pod inner width | {n(st['w_in'] * 1000, 2)} | ±{n(st['avail_tol'] * 1000, 2)} | loft + lam ply band |

Gap: nominal {n(st['gap'] * 1000, 2)} mm, worst case **{n(st['worst'] * 1000, 2)} mm**, RSS {n(st['rss'] * 1000, 2)} mm — {'closes' if st['worst'] > 0 else 'does not close'}. Layer 1's `volume_closure()` counts {mfg.N_COLS} cell columns in {n(pd.volume_closure()['W_in'] * 1000, 1)} mm after a {n(pd.PACK_WALL_ALLOW * 1000, 1)} mm-a-side allowance cited from this file's v1 stack; the module as built needs **{n(mfg.WALL_ALLOW_MFG * 1000, 1)} mm a side** ({n(st['module_w'] * 1000, 1)} mm module plus clearance), and {mfg.COLS_MFG} columns still fit ({'no consequence on this aircraft' if mfg.COLS_HOLD else 'a column is lost'}; UPSTREAM FINDING below).

### 5. Bill of materials and mass

| Dwg | Item | kg | material | source | € lo | € hi | price basis |
|---|---|---:|---|---|---:|---:|---|
{bom_rows}

**Total {n(mfg.BOM_MASS, 3)} kg, {eur(mfg.BOM_LO, mfg.BOM_HI)} in materials and bought parts.**

| `pd.MASS_ITEMS` row | layer 1 kg | BOM kg | delta | source |
|---|---:|---:|---:|---|
{recon_rows}
| **total** | **{n(pd.MTOW, 3)}** | **{n(mfg.M_COMPOSED, 3)}** | **{mfg.BOM_VS_L1_DELTA:+.3f}** | |

The BOM equals its composed statement to {abs(mfg.BOM_MASS - mfg.M_COMPOSED) * 1e3:.4f} g (asserted), is {mfg.BOM_VS_L1_DELTA:+.2f} kg on layer 1 and {mfg.BOM_VS_PLY_BUILT:+.2f} kg on the ply-built statement ({n(mfg.PLY_BUILT_STATEMENT, 2)} kg). It is every wave-1 build-up at once, none iterated; `mass` owns the reconciliation and the fixed point.

### 6. Unit cost, the lot, and the F.7E claim

| Group | bought € | T1 h | T1 € |
|---|---:|---:|---:|
{cost_rows}
| **first unit** | {mfg.BOUGHT_T1[0]:,.0f}–{mfg.BOUGHT_T1[1]:,.0f} | {n(mfg.H_T1, 1)} | **{mfg.UNIT_T1_LO:,.0f}–{mfg.UNIT_T1_HI:,.0f}** |

Airframe {eur(*mfg.AIRFRAME_T1)}; pack {eur(*mfg.PACK_T1)}; payload {eur(*mfg.PAYLOAD_T1)}; everything else {eur(*mfg.REST_T1)}. Recurring on a {mfg.LC_LABOUR:.0%} labour / {mfg.LC_BOUGHT:.0%} bought-parts curve: unit {mfg.LOT_N} {eur(*mfg.UNIT_10TH)}, lot average {eur(*mfg.UNIT_LOT_AVG)}.

| Non-recurring | € |
|---|---:|
| tooling, jigs, pack line, rigs | {mfg.TOOLING_LO:,.0f}–{mfg.TOOLING_HI:,.0f} |
{qual_rows}
| drawings, {mfg.N_DRAWINGS} × {mfg.DWG_H[0]:.0f}–{mfg.DWG_H[1]:.0f} h | {mfg.ENG_LO:,.0f}–{mfg.ENG_HI:,.0f} |
| **NRE total** | **{mfg.NRE_LO:,.0f}–{mfg.NRE_HI:,.0f}** |

**A lot of {mfg.LOT_N}: {eur(*mfg.LOT_TOTAL)}, or {eur(*mfg.LOT_PER_UNIT)} per aircraft with the NRE amortised.** Cited prices: Molicel P45B ${mfg.P45B_USD:.2f}/cell (18650batterystore.com), T-Motor U11 II ${mfg.MOTOR_USD:.2f} (irlock.com), Starlink Mini €200–230 (spacelink-systems.com, 2026-03-16) and $599 at launch (TechCrunch, 2024-06-20), the gimbal band from the F.7E pages. Quote-only and priced as ASSUMED multiples of a cited part: the N6 turret {eur(*mfg.GIMBAL_EUR)} and the R-PD-MOTOR motor {eur(*mfg.MOTOR_EUR)} ({mfg.MOTOR_QUOTE_FACTOR[0]:.1f}–{mfg.MOTOR_QUOTE_FACTOR[1]:.1f}× the U11 II) — R-MFG-15. Every other band is ASSUMED and listed in the module.

### 7. Acceptance test procedure

| Id | Item | Method | lower | upper | unit | basis |
|---|---|---|---:|---:|---|---|
{atp_rows}

Every line has a number it fails against (asserted in `selfcheck()`). At this BOM's mass ATP-22 **{'passes' if mfg.ATP22_PASSES_AT_BOM else 'fails'}** on a nominal pack: the mission needs {n(mfg.E_REQ_AT_BOM, 0)} Wh.

### 8. Re-baseline 2 convergence

| Figure | this file | layer 1 | delta | tolerance | verdict |
|---|---:|---:|---:|---:|---|
| BOM mass vs `pd.MTOW`, kg | {n(mfg.BOM_MASS, 3)} | {n(pd.MTOW, 3)} | {mfg.BOM_VS_L1_DELTA:+.3f} | ±{n(mfg.CONV_TOL_KG, 3)} | {'converged' if mfg.MTOW_CONVERGED else '**not converged**'} |
| pack-wall allowance a side, mm | {n(mfg.WALL_ALLOW_MFG * 1000, 1)} | {n(pd.PACK_WALL_ALLOW * 1000, 1)} | {(mfg.WALL_ALLOW_DELTA) * 1000:+.1f} | ±{n(mfg.WALL_ALLOW_TOL * 1000, 1)} | {'converged' if mfg.WALL_ALLOW_CONVERGED else '**not converged**'} |
| mission energy at the mass, Wh | {n(mfg.E_REQ_AT_BOM, 0)} | {n(pd.MISSION['E_req'], 0)} | {mfg.E_REQ_AT_BOM - pd.MISSION['E_req']:+,.0f} | – | pack {n(pd.E_USABLE_WH, 0)} Wh {'holds it' if mfg.ATP22_PASSES_AT_BOM else '**does not**'} |

Rows that moved by more than {mfg.CONV_TOL_FRAC:.0%} of themselves:

| `pd.MASS_ITEMS` row | BOM − layer 1, kg | source |
|---|---:|---|
{conv_rows}

The R-SYS-16 option (servo power at {mfg.sysm.SERVO_REMOTE_V if mfg.HAVE_SYS else float('nan'):.0f} V to a local regulator at each servo) would take the loom to {n(mfg.M_LOOM_REMOTE, 3)} kg ({mfg.M_REMOTE_DELTA:+.3f} kg) for {eur(*mfg.REMOTE_EUR)}; it is not in the BOM until `sys` adopts it.

### 9. Requirements and findings

| Requirement | acceptance |
|---|---|
{req_rows}

| Kind | File | Symbol | as published | this module | why |
|---|---|---|---|---|---|
{find_rows}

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
