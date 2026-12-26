#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_mass.md from fischer26e_mass.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_mass as mass

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_mass.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mass.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    deps = ", ".join(f'"F.E-{t.upper()}"' for t in ("pd", "sd") + mass.FOUND)
    C, Z = mass.COMPOSED, mass.ZERO
    pub = mass.published_deltas()

    owners = {}
    for row, part, owner in mass.REGISTRY:
        owners.setdefault(row, []).append(owner)
    stmt_rows = "\n".join(
        f"| {r1[0]} | {r0[1]:.3f} | {r1[1]:.3f} | {r1[1]-r0[1]:+.3f} | "
        f"{', '.join(sorted(set(owners.get(r1[0], [])))) or '—'} | {r1[2]:.3f} |"
        for r0, r1 in zip(Z["rows"], C["rows"]))
    part_rows = "\n".join(
        f"| {row} | {label} | {l1:.3f} | {owner or '—'} | {new:.3f} | {new-l1:+.3f} | {b2} |"
        for row, ps in C["parts"] for label, l1, owner, new, b1, b2 in ps if owner is not None)
    delta_rows = "\n".join(
        f"| `{t}` | {mass.DELTA_BY_MODULE[t]:+.3f} | "
        + (f"{pub[t][0]:+.3f} | {pub[t][1]} |" if t in pub else "— | — |")
        for t in mass.ALL_REVISIONS)
    adj_rows = "\n".join(f"| {item} | {who} | {adopted} | {rej} | {diff:+.3f} |"
                         for item, who, adopted, rej, diff, why in mass.ADJUDICATIONS)
    basis_rows = "\n".join(
        f"| {b} | {mass.BASIS_MIX_L1[b]:.3f} | {mass.BASIS_MIX_L1[b]/Z['m']:.1%} | "
        f"{mass.BASIS_MIX[b]:.3f} | {mass.BASIS_MIX[b]/C['m']:.1%} |" for b in mass.BASES)
    cg_rows = "\n".join(
        f"| {nm} | {c0['m']:.2f} | {c0['cg']:.2%} | {c1['m']:.2f} | {c1['cg']:.2%} | "
        f"{mass.X_NP - c1['cg']:+.2%} |"
        for (nm, c0), (_, c1) in zip(mass.CASES_ZERO, mass.CASES))
    sweep_rows = "\n".join(f"| {lbl} | {m:.3f} | {sm:+.2%} |" for lbl, m, sm in mass.SWEEP)
    mis_rows = "\n".join(f"| {lbl} | {a[0]:.2f} | {b[0]:.2f} | {b[1]:.2f} | {b[2]:,.0f} |"
                         for c, lbl, a, b in mass.MISSION_TABLE)
    pack_rows = "\n".join(f"| {pd.PACK['S']}S{k}P | {m:.2f} | {E:,.0f} | {t:.3f} |"
                          for k, m, E, t in mass.PACK_GROWTH_ROWS)

    def growth_rows(growth):
        loc, parts, bal = growth
        out = [f"| {g} | — | {v[0]:+.2f} |" for g, v in loc]
        out += [f"| catapult sub-gate: {g} | — | {v[0]:+.2f} |" for g, v in parts]
        for lbl, x, iv in bal:
            bm = mass.balance_margin(iv)
            out.append(f"| static-margin gates, growth at the {lbl} | {x:.3f} | "
                       + (f"{bm:+.2f} |" if bm is not None else "no mass there restores them |"))
        return "\n".join(out)
    rank_c = "; ".join(f"{g} {dm:+.2f} kg" + (f" (at the {st.split(' (')[0]})" if st else "")
                       for g, dm, st in mass.RANKING_C)
    find_rows = "\n".join(f"| {kind} | `{f}` | `{sym}` | {txt} |" for kind, f, sym, txt in mass.findings())

    lo_ops = mass.LAUNCH_OPS_AT_C
    g1, dm1, st1 = mass.FIRST_GATE_L1
    held = mass.T_ONSTATION_COMPOSED >= pd.T_ONSTATION_REQ
    nxt = mass.SIZED_NEXT
    r16 = mass.SIZED_NEXT_R_SYS_16
    l1c = mass.SIZED_NEXT_L1CHAIN

    def fp_txt(s_):
        return (f"{s_['m']:.2f} kg on a {s_['S']:.2f} m² wing with a {s_['pack']['S']}S{s_['pack']['P']}P pack"
                if s_ is not None else "no fixed point")
    closure_txt = (f"with the implied snapshots in its loop, pd.size_design() closes {pd.T_ONSTATION_REQ:.1f} h "
                   f"at {fp_txt(nxt)}" if nxt is not None else
                   f"with the implied snapshots in its loop, pd.size_design() has **no fixed point** for "
                   f"{pd.T_ONSTATION_REQ:.1f} h on the full layer-3 chain (its step never returns less than it is "
                   f"given: least excess {mass.MAP_MIN_EXCESS:+.3f} kg at {mass.MAP_MIN_M:.1f} kg, where the "
                   f"climb takes {mass.MAP_MIN_CLIMB_MIN:.0f} min on R-PD-MOTOR's fixed power); the longest station "
                   f"that closes is {mass.T_CLOSING_MAX:.2f} h, layer 1's own chain closes at {fp_txt(l1c)}, and "
                   f"sys's R-SYS-16 loom closes the full chain at {fp_txt(r16)}")
    pack_txt = (f"growing the pack at the frozen wing closes at {mass.PACK_CLOSE_STRINGS:+d} strings "
                f"({mass.MTOW_PACK_CLOSED:.2f} kg)" if mass.PACK_CLOSE is not None else
                f"growing the pack string by string at the frozen wing never closes it: the on-station "
                f"time peaks at {mass.PACK_BEST[3]:.2f} h with {mass.PACK_BEST[0]} strings "
                f"({mass.PACK_BEST[1]:.2f} kg)")
    drivers = sorted(mass.DELTA_BY_MODULE.items(), key=lambda kv: -abs(kv[1]))[:4]
    drivers_txt = ", ".join(f"`{t}` {d:+.2f} kg" for t, d in drivers)
    launch_txt = ("launches the composed aircraft inside every gate" if mass.LAUNCH_OPS_OK_C else
                  f"does not launch it inside its gates ({lo_ops['p0']/mass.ops.PA_PER_BAR:.2f} bar(g), "
                  f"{lo_ops['run']['n_pk']:.2f} g against {pd.CAT_G_MAX:.1f} g, gradient {lo_ops['grad']:.3f})")
    snap_rows = "\n".join(
        f"| `{k}` | {getattr(pd, k):.4f} | {v:.4f} | {v - getattr(pd, k):+.4f} | {mass.SNAPSHOT_OWNER.get(k, '—')} |"
        for k, v in list(mass.NEXT_PD_SNAPSHOTS.items()) + list(mass.NEXT_PD_CHAIN.items()))
    fp_rows = "\n".join(
        f"| {lbl} | " + (f"{s_['m']:.2f} | {s_['S']:.3f} | {s_['pack']['S']}S{s_['pack']['P']}P | "
                         f"{s_['mission']['t_climb']/60:.0f} |" if s_ is not None else "no fixed point | — | — | — |")
        for lbl, s_ in (("full layer-3 chain", nxt), ("layer 1's chain (masses only)", l1c),
                        ("full chain + R-SYS-16 loom", r16)))
    map_rows = "\n".join(f"| {m:.2f} | " + (f"{mn:.2f} | {mn - m:+.2f} | {tc:.0f} |" if mn != float("inf")
                                               else "climb impossible | — | — |")
                          for i, (m, mn, tc) in enumerate(mass.FP_MAP) if i % 3 == 0)
    conv_rows = "\n".join(
        f"| {f} | {u} | " + (f"{a:.2%} | {b:.2%} | {a-b:+.2%} | {tol:.2%} |" if u == "MAC" else
                             f"{a:.3f} | {b:.3f} | {a-b:+.3f} | {tol:.3f} |") + f" {'converged' if ok else '**outside**'} |"
        for f, u, a, b, tol, ok in mass.CONVERGENCE)
    snaps_dict = "\n".join(f"    {k!r}: {v!r}," for k, v in mass.NEXT_PD_SNAPSHOTS.items())

    md = f"""<a id="fischer26e-mass"></a>
<!-- page: /chapters/fischer26e-mass.html | slug: fischer26e-mass -->

```yaml
id: "F.E-MASS"
title: Fischer 26E — The Composed Weight Statement, CG, Mission Re-run and Growth
cluster: FISCHER26
source: /chapters/fischer26e-mass.html
depends_on: [{deps}]
related: ["F.E-MFG", "F.E-FCS"]
influences: ["F.E-PD", "F.E-SD", "F.E-OPS", "F.E-REC", "F.E-LOFT", "F.E-DYN"]
status: reference
trl: 2
```

## Fischer 26E — The Composed Weight Statement, CG, Mission Re-run and Growth

*Source page:* `/chapters/fischer26e-mass.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-MASS

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Layer 1 (re-baseline 2) sized the 26E at {n(pd.MTOW)} kg for {pd.T_ONSTATION_REQ:.1f} h on station, carrying every v1 layer-3 build-up as a CITED snapshot. The layer-3 modules ({', '.join(f'`{t}`' for t in mass.FOUND)}) have been re-run on that aircraft. This page composes them: every `pd.MASS_ITEMS` row is decomposed into parts built from layer-1 symbols, each build-up replaces the part it owns exactly once, conflicting claims are adjudicated and the rejected alternative is published, the composed aircraft is flown through layer 1's own mission, launch and recovery functions — and the snapshot values layer 1 must carry next are published with the fixed point they give. Computed by `fischer26e_mass.py`; this page is generated from it.

> **KEY TAKEAWAY:** Composed, the re-baselined 26E weighs **{n(mass.MTOW_COMPOSED)} kg, {mass.DMTOW_COMPOSED:+.2f} kg ({mass.DMTOW_COMPOSED/pd.MTOW:+.1%}) on layer 1's {n(pd.MTOW)} kg** — {('inside' if abs(mass.DMTOW_COMPOSED) <= mass.CONV_TOL_MTOW_FRAC * pd.MTOW else 'outside')} the {mass.CONV_TOL_MTOW_FRAC:.0%} convergence band (largest row movements: {drivers_txt}). At that mass the aircraft holds **{mass.T_ONSTATION_COMPOSED:.2f} h on station against {pd.T_ONSTATION_REQ:.1f} h — {'MET' if held else 'FAILED'}** ({'short by ' if mass.T_SHORTFALL_H > 0 else 'a margin of '}{abs(mass.T_SHORTFALL_H)*3600:.0f} s; {mass.T_MARGIN_DESIGN_H*60:+.1f} min against the {mass.T_DESIGN_H:.3f} h design point pd sizes the pack for; on `prop`'s motor/ESC chain, A-48 — the rejected U11 chain gives {mass.T_ONSTATION_COMPOSED_U11:.3f} h); {pack_txt}. Closing the loop, {closure_txt}. The governing aft static margin is **{mass.SM_AFT_GOVERNING:+.2%}** against the {pd.SM_GATE:.0%} gate ({'MET' if mass.AFT_GATE_MET else 'FAILED'}; the pack to x {mass.X_PACK_CLOSE_GOV:.3f} m, {(mass.X_PACK_CLOSE_GOV - mass.X_PACK_NOW)*1000:+.0f} mm, restores it). `ops`'s launcher at its corner {launch_txt}. Of the growth budget layer 1 left, the first gate to go was **{g1} at {dm1:+.2f} kg**{(' (growth at the ' + st1.split(' (')[0] + ')') if st1 else ''}.

### 1. The composed weight statement

Full set, `loft`'s as-packed stations. The owner column names the module(s) whose build-up replaced a part of the row.

| `pd.MASS_ITEMS` row | layer 1 (kg) | composed (kg) | Δ (kg) | owner | x (m) |
|---|---:|---:|---:|---|---:|
{stmt_rows}
| **MTOW, full set** | **{Z['m']:.3f}** | **{C['m']:.3f}** | **{mass.DMTOW_COMPOSED:+.3f}** | | {C['x']:.3f} |

Every substituted part, built from layer-1 symbols so the decomposition moves when layer 1 moves:

| row | part | layer 1 (kg) | owner | composed (kg) | Δ (kg) | basis |
|---|---|---:|---|---:|---:|---|
{part_rows}

### 2. Delta by module, against each module's own published figure

| module | as composed (kg) | published (kg) | symbol |
|---|---:|---:|---|
{delta_rows}
| **total** | **{sum(mass.DELTA_BY_MODULE.values()):+.3f}** | | composed − layer 1 |

| basis | layer 1 (kg) | share | composed (kg) | share |
|---|---:|---:|---:|---:|
{basis_rows}

### 3. Adjudications

Where two modules claim the same hardware, one is adopted and the other is published with its difference (rejected − adopted):

| item | claimants | decision | rejected alternative | Δ (kg) |
|---|---|---|---|---:|
{adj_rows}

### 4. CG envelope against layer 2's neutral point ({mass.X_NP:.2%} MAC)

| fit | L1 kg | L1 CG %MAC | composed kg | composed CG %MAC | SM |
|---|---:|---:|---:|---:|---:|
{cg_rows}

Composed envelope {mass.CG_FWD_COMPOSED:.2%} .. {mass.CG_AFT_COMPOSED:.2%} MAC on the row stations (servos at `dyn`'s surfaces); on `dyn`'s element model the most-aft fit is at {mass.CG_AFT_ELEMENT:.2%}; the governing aft margin is {mass.SM_AFT_GOVERNING:+.2%} against {pd.SM_GATE:.0%}, forward margin {mass.SM_FWD_COMPOSED:+.2%} against {pd.SM_GATE_HI:.0%}. On `loft`'s stretched-pod neutral point ({mass.X_NP_LOFT:.2%}) the aft margin is {mass.X_NP_LOFT - mass.CG_AFT_COMPOSED:+.2%}.

| revisions | full-set MTOW (kg) | most-aft SM |
|---|---:|---:|
{sweep_rows}

### 5. The mission at the composed mass

`pd.endurance_at()` at the design point, frozen wing and pack ({n(pd.E_USABLE_WH,0)} Wh usable). `prop`'s BEMT efficiency ({mass.ETA_CR_BEMT:.3f} cruise) and shaft map enter through `prop.run_pd_with()`; `sys`'s station hotel is {mass.HOTEL_SYS_W:.1f} W. Layer 1's own {pd.T_ONSTATION_AVAIL:.3f} h is reproduced exactly at its inputs.

| chain | at {n(pd.MTOW)} kg (h) | at {n(mass.MTOW_COMPOSED)} kg (h) | V TAS (m/s) | P (W) |
|---|---:|---:|---:|---:|
{mis_rows}

The {pd.T_ONSTATION_REQ:.1f} h mission at the composed mass needs {n(mass.ME_COMPOSED['E_req'],0)} Wh usable ({-mass.E_SHORT_WH:+,.0f} Wh on the frozen pack); each further kilogram costs {mass.ENDURANCE_SLOPE*60:+.2f} min. Pack growth at the frozen wing:

| pack | MTOW (kg) | usable (Wh) | on station (h) |
|---|---:|---:|---:|
{pack_rows}

### 6. Next pd iteration — the snapshots the composed statement implies

Each value is the composed row divided by what layer 1 multiplies it by, so `pd._mass_rows()` with these values reproduces the composed statement at the frozen geometry (asserted in the module's selfcheck).

| pd symbol | pd now | implied | Δ | owner |
|---|---:|---:|---:|---|
{snap_rows}

`NEXT_PD_SNAPSHOTS` as exported:

```python
NEXT_PD_SNAPSHOTS = {{
{snaps_dict}
}}
```

`pd.size_design()` re-run with these in its loop, {pd.T_ONSTATION_REQ:.1f} h on station:

| chain | MTOW (kg) | S (m²) | pack | climb (min) |
|---|---:|---:|---|---:|
{fp_rows}

The map `pd.size_design()` iterates (full chain, one step):

| trial (kg) | → (kg) | excess (kg) | climb (min) |
|---|---:|---:|---:|
{map_rows}

{closure_txt[0].upper() + closure_txt[1:]}.

### 7. Re-baseline 2 convergence

| figure | unit | composed | layer 1 | Δ | tolerance | verdict |
|---|---|---:|---:|---:|---:|---|
{conv_rows}

### 8. Launch and recovery

Layer 1's {pd.CAT_STROKE:.2f} m stroke at sea level: {mass.LAUNCH_L1_AT_C['a_g']:.2f} g and {n(mass.LAUNCH_L1_AT_C['KE'],0)} J at the composed mass (limit {pd.CAT_G_MAX:.1f} g). `ops`'s adopted launcher at its corner needs **{lo_ops['p0']/mass.ops.PA_PER_BAR:.2f} bar(g)** against {mass.P_DESIGN_OPS/mass.ops.PA_PER_BAR:.1f} design / {mass.P_WORK_OPS/mass.ops.PA_PER_BAR:.0f} rated, stores {lo_ops['E_stored']/1e3:.1f} kJ, and puts **{lo_ops['run']['n_pk']:.2f} g** on the gimbal; the release climb gradient is {lo_ops['grad']:.3f} against {pd.CAT_CLIMB_GATE:.2f}. Layer 2's ideal airbag stroke is {mass.AIRBAG_STROKE_SD*1000:.0f} mm at any mass; `rec`'s as-built bag ({mass.AIRBAG_AT_C['h0']*1000:.0f} mm) at the composed mass peaks at {mass.AIRBAG_AT_C['r']['n_peak']:.2f} g and {'holds' if mass.AIRBAG_AT_C['ok'] else 'fails rec' + chr(39) + 's criterion'}; the composed mass needs a {mass.AIRBAG_H0_NEED_C*1000:.0f} mm bag and a {mass.CANOPY_S_C:.1f} m² canopy.

### 9. Not-to-exceed growth

Dead mass at a station, recovery hardware frozen. Negative figures are already exceeded and give the mass that must come off (or, for the balance gates, the least ballast or shed mass that restores them).

**A. From layer 1's aircraft ({n(pd.MTOW)} kg, layer 1's chain):**

| gate | station x (m) | NTE growth (kg) |
|---|---:|---:|
{growth_rows(mass.GROWTH_L1)}

First to go: **{g1}**, {dm1:+.2f} kg{(' (growth at the ' + st1.split(' (')[0] + ')') if st1 else ''}.

**B. On the composed aircraft ({n(mass.MTOW_COMPOSED)} kg, full layer-3 chain):**

| gate | station x (m) | margin (kg) |
|---|---:|---:|
{growth_rows(mass.GROWTH_C)}

Ranked by exceedance: {rank_c}.

### 10. Upstream and cross-module findings

| kind | file | symbol | finding |
|---|---|---|---|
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
