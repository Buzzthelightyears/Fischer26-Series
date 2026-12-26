#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_mfg.md from fischer26ele_mfg.py."""
import contextlib
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_mfg as mfg26e
import fischer26ele_mfg as mfg

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_mfg.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mfg.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def cell(v):
    if isinstance(v, tuple):
        return f"{v[0]:,.0f}–{v[1]:,.0f}"
    if isinstance(v, int):
        return f"{v:,d}"
    return f"{v:,.2f}"


def main():
    listing = capture()
    m = mfg
    mass_rows = "\n".join(f"| {nm} | {a:.4f} | {b:.4f} | {d:+.4f} | {basis} |" for nm, a, b, d, basis in m.MASS_DELTAS)
    class_rows = "\n".join(
        f"| {c} | {m.COUNT[c]} | {m.COUNT_PARTS[c]} | {m.MASS_BY_CLASS.get(c, 0.0):.3f} |"
        for c in ("COMMON", "MODIFIED", "DELETED", "NEW"))
    grp_rows = "\n".join(
        f"| {g} | {sum(1 for r in m.BOM if r['grp'] == g)} | {sum(r['kg'] for r in m.BOM if r['grp'] == g):.3f} | "
        f"{m.COST_LE[g]['total'][0]:,.0f}–{m.COST_LE[g]['total'][2]:,.0f} |" for g in m.COST_LE if g in {r['grp'] for r in m.BOM})
    furn_rows = "\n".join(f"| {i} | {nm} | {q} | {kg:.3f} |" for i, nm, q, kg in m.FURNISHED_BY_ROW)
    tool_rows = "\n".join(
        f"| {c} | {lo:,.0f}–{hi:,.0f} |" for c, (lo, hi) in m.TOOL_SUM.items())
    stack_rows = "\n".join(
        f"| {nm} | {s['avail'] * m.MM:.3f} | {s['nominal'] * m.MM:.3f} | {s['worst'] * m.MM:.4f} | {s['rss'] * m.MM:.3f} |"
        for nm, s in m.STACK_LIST)
    delta_rows = "\n".join(f"| {q} | {cell(a)} | {cell(b)} | {cause} |" for q, a, b, cause in m.DELTA_ROWS)
    req_rows = "\n".join(f"| **{r['id']}** | {r['text']} | {r['accept']} | {r['value']} | {'pass' if r['ok'] else 'FAIL'} |"
                         for r in m.REQUIREMENTS)
    contra_rows = "\n".join(f"| `{a}` | {va:.4g} | `{b}` | {vb:.4g} | {how} |" for a, va, b, vb, how in m.CONTRADICTIONS)
    api_rows = "\n".join(f"- {f}" for f in m.PARENT_API_FINDINGS)
    up_rows = "\n".join(f"- {f}" for f in m.UPSTREAM_FINDINGS)
    fx_rows = "\n".join(
        f"| {r['id']} | {r['name']} | {r['qty']} | {r['lo_par']:,.1f}–{r['hi_par']:,.1f} | {r['lo']:,.1f}–{r['hi']:,.1f} | "
        f"{r['lo'] - r['lo_par']:+,.1f} / {r['hi'] - r['hi_par']:+,.1f} |" for r in m.FX_ROWS)
    fx_rows += "\n" + "\n".join(
        f"| **{lab}** | | | {t[0]:,.1f}–{t[1]:,.1f} | {t[2]:,.1f}–{t[3]:,.1f} | {t[2] - t[0]:+,.1f} / {t[3] - t[1]:+,.1f} |"
        for lab, t in (("cell pack (main + forward)", m.FX_PACK), ("motor", m.FX_MOTOR)))
    fx_rows += (f"\n| **first unit, in-house scope** | | | {m.UNIT_T1_PARFX[0]:,.0f}–{m.UNIT_T1_PARFX[2]:,.0f} | "
                f"{m.UNIT_T1[0]:,.0f}–{m.UNIT_T1[2]:,.0f} | {m.FX_DELTA_T1[0]:+,.0f} / {m.FX_DELTA_T1[2]:+,.0f} |"
                f"\n| **lot-of-10 average** | | | {m.UNIT_LOT_AVG_PARFX[0]:,.0f}–{m.UNIT_LOT_AVG_PARFX[2]:,.0f} | "
                f"{m.UNIT_LOT_AVG[0]:,.0f}–{m.UNIT_LOT_AVG[2]:,.0f} | {m.FX_DELTA_LOT[0]:+,.0f} / {m.FX_DELTA_LOT[2]:+,.0f} |")
    l1_txt = f"layer 1 as published ({m.DP_LAYER1} forward strings)"
    l1_note = ("" if m.FALLBACK else
               f" Here 'layer 1' is always {l1_txt}, {n(m.MTOW, 3)} kg; the mass page's 'layer 1' column is the same rows "
               f"re-evaluated at its {m.DP_FWD} strings ({n(m.mass.L1_AT_ADOPTED, 3)} kg).")
    stab_txt = (f"\n{m.STAB_COST_TXT[0].upper()}{m.STAB_COST_TXT[1:]}." if m.STAB_COST_TXT else "")
    src = "the composed statement of `fischer26ele_mass.py`" if not m.FALLBACK else (
        "**the FALLBACK: layer 1's rows with the wave-1 owners' figures substituted (`fischer26ele_mass.py` was not wired)**")

    md = f"""<a id="fischer26ele-mfg"></a>
<!-- page: /chapters/fischer26ele-manufacturing.html | slug: fischer26ele-manufacturing -->

```yaml
id: "F.LE-MFG"
title: Fischer 26E-LE — Manufacturing Delta, BOM, Tooling, Cost and Acceptance Test
cluster: FISCHER26
source: /chapters/fischer26ele-manufacturing.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-MFG"]
related: ["F.LE-MASS", "F.7LE", "F.7A"]
influences: ["F.7LE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Manufacturing Delta, BOM, Tooling, Cost and Acceptance Test

*Source page:* `/chapters/fischer26ele-manufacturing.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-MFG

*Summary:* How a composite shop that has never seen the Fischer 26E builds the 26E-LE: every 26E drawing classified as common, modified or struck, the new drawings, the bill of material wired row for row to the mass statement with supplier identities and dated price bands, the tooling reused against new, the shop hours and build sequence, GD&T and the tolerance chains of the new interfaces, the 91-line acceptance test, ROM cost on the in-house scope, and the hand-over text. The payload line-replaceable units are integrator-furnished and carry interface and mass only. Computed by `fischer26ele_mfg.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26E-LE is **{m.FRAC_MASS_COMMON_MODIFIED:.0%} common-or-modified by mass**: of the 26E's {m.N_PARENT_DWG} drawings {m.COUNT['COMMON']} stand unchanged, {m.COUNT['MODIFIED']} are re-issued with a dash number and {m.COUNT['DELETED']} are struck with the turret and Starlink; {m.COUNT['NEW']} drawings are new. The BOM weighs **{n(m.BOM_MASS, 3)} kg** against {l1_txt}, {n(m.MTOW, 3)} kg (the 26E: {n(mfg26e.BOM_MASS, 3)} kg) because it is wired to {src}. The first unit is **EUR {m.UNIT_T1[0]:,.0f}–{m.UNIT_T1[2]:,.0f}** in-house scope (USD {m.usd(m.UNIT_T1[0]):,.0f}–{m.usd(m.UNIT_T1[2]):,.0f}; the 26E: EUR {m.UNIT_T1_26E[0]:,.0f}–{m.UNIT_T1_26E[2]:,.0f}, which bought a turret and a terminal) and needs {n(m.H_T1_LE, 0)} touch hours against {n(mfg26e.H_T1, 0)}; one unit takes {n(m.DAYS_LE, 1)} working days. Tooling NRE is EUR {m.TOOL_NRE[0]:,.0f}–{m.TOOL_NRE[1]:,.0f}: {m.N_NEW_TOOLS} new tools at EUR {m.TOOL_NRE_NEW[0]:,.0f}–{m.TOOL_NRE_NEW[1]:,.0f} plus rework of {m.N_MOD_TOOLS} modified tools at EUR {m.TOOL_NRE_MOD[0]:,.0f}–{m.TOOL_NRE_MOD[1]:,.0f}. Every new tolerance chain closes at its worst case, but the DOM pad chain closes by only {m.STACK_DOM['worst'] * m.MM * m.MM:.1f} µm and the shop's tray station allowance is {m.TRAY_X_ALLOW * m.MM:.0f} mm. **Open:** the tray's +50 °C silent ground soak exceeds its case limit in still air (ATP line PAY-20 passes only with the ground-support fan that `install` specifies), and the weighed aircraft is {n(abs(m.DELTA_MASS_VS_L1_KG), 2)} kg {'heavier' if m.DELTA_MASS_VS_L1_KG > 0 else 'lighter'} than {l1_txt}: the composed statement fits {m.DP_FWD} forward strings against layer 1's {m.DP_LAYER1}, so the owners that sized the tray at {m.DP_LAYER1} strings must re-run it. TRL 2: nothing here has been built. USD at {m.EURUSD_ECB:.4f} USD/EUR ({m.EURUSD_ECB_SRC}); the cells and motor, whose prices are cited in USD, are converted to EUR at the same rate (+EUR {m.FX_DELTA_T1[1]:,.0f} mid on the first unit against the parent's {m.EUR_USD_PARENT:.4f}, section 3a).{l1_note}

### 1. Mass: the BOM against the statement

Mass statement source: {src}. kg per row; the 'layer 1' column is {l1_txt}:

| Row (pd.MASS_ITEMS) | layer 1 ({m.DP_LAYER1} strings) | now ({m.DP_FWD} strings) | Δ | basis (MASS_BASIS) |
|---|---:|---:|---:|---|
{mass_rows}

### 2. Drawing tree

| Class | drawings | parts | mass kg |
|---|---:|---:|---:|
{class_rows}

### 3. BOM by group, and the furnished rows

| Group | lines | kg | EUR (lo–hi, incl. labour) |
|---|---:|---:|---:|
{grp_rows}
{stab_txt}

| Row | Integrator-furnished (interface and mass only, no price) | qty | kg |
|---|---|---:|---:|
{furn_rows}

### 3a. Currency re-base of the USD-priced lines

The parent (`fischer26e_mfg`) prices two lines from cited USD list prices: the Molicel P45B at USD {mfg26e.P45B_USD:.2f} per cell (18650batterystore.com, 2026-09-27; the Si-anode cell is {mfg26e.SI_PREMIUM[0]:.0f}–{mfg26e.SI_PREMIUM[1]:.0f}× that, ASSUMED) and the T-Motor U11 II at USD {mfg26e.MOTOR_USD:.2f} (irlock.com, 2026-09-27; × EU uplift {mfg26e.EU_UPLIFT} and quote factor {mfg26e.MOTOR_QUOTE_FACTOR[0]}–{mfg26e.MOTOR_QUOTE_FACTOR[1]}, ASSUMED). It converts both with its `EUR_USD` = {m.EUR_USD_PARENT:.4f}, labelled the ECB rate of 2026-09-25; the ECB sheet gives 1.1367 for 2026-09-24 and 1.1403 for 2026-09-25. This page converts the same USD sources at {m.EURUSD_ECB:.4f} (ECB, {m.EURUSD_ECB_DATE}): EUR = USD / {m.EURUSD_ECB:.4f}, i.e. the parent's band × {m.FX_REBASE:.5f}. Every other parent price is a native-EUR band (ASSUMED or EUR-quoted) and is not re-based. EUR:

| Line | Name | qty | parent ({m.EUR_USD_PARENT:.4f}) | re-based ({m.EURUSD_ECB:.4f}) | Δ lo / hi |
|---|---|---:|---:|---:|---:|
{fx_rows}

The 26E column of section 6 is the parent's frozen figure at {m.EUR_USD_PARENT:.4f}: {m.FX_DELTA_T1[1]:+,.0f} EUR of the mid first-unit change against it is currency, not design.

**P45B price.** The cited USD {mfg26e.P45B_USD:.2f} is a vendor sale price; the regular price is USD {m.P45B_USD_REGULAR:.2f} (+{m.P45B_REG_FRAC:.0%}). The P45B is a low-cost commodity part: the builder sources it at the best available price, no design action (owner ruling 2026-10-06). For information, the regular price on the cell band moves the first-unit mid by {m.P45B_REG_DT1:+,.0f} EUR ({m.P45B_REG_DT1 / m.UNIT_T1[1]:+.1%}).

### 4. Tooling

| Class | EUR (lo–hi) |
|---|---:|
{tool_rows}

Tooling NRE {m.TOOL_NRE_TXT}.

### 5. Tolerance chains of the new interfaces

| Chain | available mm | nominal mm | worst-case margin mm | RSS margin mm |
|---|---:|---:|---:|---:|
{stack_rows}

### 6. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Cause |
|---|---:|---:|---|
{delta_rows}

### 7. Requirements issued (R-mfg-LE-n)

| Id | Requirement | Acceptance | Value | |
|---|---|---|---|---|
{req_rows}

### 8. Findings

| Symbol | value | Symbol | value | Settled |
|---|---:|---|---:|---|
{contra_rows}

**Parent-API findings**

{api_rows}

**Upstream findings**

{up_rows}

### Listing

```
{listing}```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
"""
    bad = re.findall(r"\{[A-Za-z_][^}\n]*\}", md)
    if bad:
        raise SystemExit(f"unformatted placeholder in the page: {bad[:3]}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
