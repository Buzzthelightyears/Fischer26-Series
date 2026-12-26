#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_mass.md from fischer26ele_mass.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26ele_pd as pd
import fischer26ele_mass as M

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_mass.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.main()
    return buf.getvalue()


def c(s):
    return str(s).replace("|", "/").replace("\n", " ")


def main():
    listing = capture()
    cands = M.CANDS
    delta_rows = "\n".join(
        f"| {c(q)} | {a:,.3f} | {b:,.3f} | {b - a:+,.3f} | {c(why)} |" for q, a, b, why in M.DELTA_ROWS)
    adj_rows = "\n".join(
        f"| {c(i)} | {c(cl)} | {c(ad)} | {c(rj)} | {kg:.4f} | {c(why)} |" for i, cl, ad, rj, kg, why in M.ADJUDICATIONS)
    row_rows = "\n".join(
        f"| {c(n)} | {l1:.3f} | {c(b)} | {m:.3f} | {d:+.3f} | {c(o)} |" for n, l1, b, m, d, o in M.ROW_TABLE)
    mod_rows = "\n".join(f"| {c(o)} | {v:+.4f} |" for o, v in M.DELTA_BY_MODULE.items())
    cand_rows = "\n".join(
        f"| {d} | 12S{pd.P_MAIN + d}P | {x['m']:.3f} | {x['launch']['margin']:+.3f} | {x['E']:.0f} | {x['sm_aft']:.4f} | {x['t_trim']:.3f} | "
        f"{', '.join(t for t, k in (('BAL', M.DP_BAL_C), ('MATCH', M.DP_MATCH_C), ('CEIL', M.DP_CEIL_C), ('TIME', M.DP_TIME_C), ('ADOPTED', M.STRINGS_COMPOSED)) if k == d)} |"
        for d, x in sorted(cands.items()))
    loop_rows = "\n".join(
        f"| {it} | {ml:.6f} | {mr:.6f} | {m:.6f} | {x:.5f} |" for it, ml, mr, m, x, z in M.ADOPTED["loop"])
    chain_rows = "\n".join(
        f"| {k} | {M.T_CHAIN_L1[k]['t']:.4f} | {M.MISSION_ADOPTED[k]['t']:.4f} | {M.MISSION_ADOPTED[k]['P'] / 1000:.3f} | "
        f"{M.MISSION_ADOPTED[k]['hotel']:.1f} | {M.MISSION_ADOPTED[k]['dCD']:.5f} | {c(why)} |" for k, why in M.CHAINS)
    gate_rows = "\n".join(f"| {c(g)} | {kg:+.3f} | {c(w)} |" for g, kg, w in M.GATE_ORDER)
    gp_rows = "\n".join(
        f"| {c(it)} | {kg:.3f} | {x:.3f} | {nte:+.3f} | {c(g)} |" for it, kg, x, nte, g in M.GROWTH_PAYLOAD)
    d4_rows = "\n".join(
        f"| {c(l)} | {d} | {m:.3f} | {mg:+.3f} | {E:.0f} | {t:.3f} | {sm:.4f} | {c(how)} |" for l, d, m, mg, E, t, sm, how in M.D4)
    req_rows = "\n".join(
        f"| **{rid}** | {c(t)} | {c(a)} | {c(v)} | {M.req_status(ok)} |" for rid, t, a, v, ok in M.REQUIREMENTS)
    find_rows = "\n".join(f"{i}. {c(t)}" for i, t in enumerate(M.FINDINGS, 1))
    up_rows = "\n".join(f"| {c(k)} | {c(t)} |" for k, t in M.UPSTREAM_FINDINGS)
    api_rows = "\n".join(f"| {c(k)} | {c(t)} |" for k, t in M.PARENT_API_FINDINGS)
    found = ", ".join(M.FOUND)
    missing = ", ".join(M.MISSING) if M.MISSING else "none"
    mc = M.MTOW_COMPOSED
    l1_pub = f"layer 1 as published ({pd.DP_NOSE} strings, {M.MTOW:.3f} kg)"
    l1_at = f"layer 1's rows at {M.STRINGS_COMPOSED} strings ({M.L1_AT_ADOPTED:.3f} kg)"
    decision = (f"\n> **{M.USER_DECISION}**\n" if M.USER_DECISION else "")
    rule_txt = (f"STRINGS_RULE '{M.STRINGS_RULE}', owner ruling 2026-10-06" if M.TIME_RULE_APPLIES else f"STRINGS_RULE '{M.STRINGS_RULE}', launcher-ceiling count (the floor cannot be held under the ceiling; owner to confirm)") if M.STATION_PRIORITY else f"STRINGS_RULE '{M.STRINGS_RULE}', fallen back to pd's mass match"
    r4_txt = (" (R-mass-LE-4 NOT MET: owner-accepted deviation in exchange for the station-time floor)"
              if M.OVER_26E_KG > 1e-12 and M.STATION_PRIORITY else (" (R-mass-LE-4 NOT MET)" if M.OVER_26E_KG > 1e-12 else ""))
    reserve_txt = (f", with a station-time growth reserve of {M.NTE_TIME:+.3f} kg" if M.NTE_TIME >= 0.0
                   else ", so the aircraft has no growth reserve")
    decision_txt = ({"rejected": f"The owner's ruling and the rejected {M.ALT_DP}-string mass-matched option are priced in section 4. ",
                     "open": "A user decision on the string count is open (section 4). "}.get(M.ALT_ROLE, ""))

    md = f"""<a id="fischer26ele-mass"></a>
<!-- page: /chapters/fischer26ele-mass.html | slug: fischer26ele-mass -->

```yaml
id: "F.LE-MASS"
title: Fischer 26E-LE — Composed Mass Statement (adjudication of the layer-3 mass claims)
cluster: FISCHER26
source: /chapters/fischer26ele-mass.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-MASS"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7LE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Composed Mass Statement

*Source page:* `/chapters/fischer26ele-mass.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-MASS

*Summary:* Every layer-1 mass row split into owned parts, each part awarded to one claimant with a computed reason, the recovery re-converged, the forward-string closure re-run on the composed statement, the mission re-flown at the composed mass and CG with trim drag, and the dead mass each station can take. Computed by `fischer26ele_mass.py`; this page is generated from it. Siblings found: {found}; missing: {missing}.

> **KEY TAKEAWAY:** Layer 1's {pd.DP_NOSE} forward strings do not survive the composed statement: they weigh **{M.C1['m']:.3f} kg**, {M.C1['m'] - M.M_CEILING:+.3f} kg against the launcher ceiling ({M.M_CEILING:.3f} kg) and {M.C1['m'] - M.MTOW_26E:+.3f} kg against the 26E. The closure re-run, under the owner's selection rule ({rule_txt}), steps to **{M.STRINGS_COMPOSED} forward strings** (12S{pd.P_MAIN + M.STRINGS_COMPOSED}P, {M.E_USABLE_COMPOSED:.0f} Wh; {M.STRINGS_BASIS}): MTOW **{mc:.3f} kg** ({mc - M.MTOW:+.3f} kg on {l1_pub}, of which {M.D_STRINGS_KG:+.3f} kg is the strings and {mc - M.L1_AT_ADOPTED:+.3f} kg the build-ups), aft static margin **{M.SM_AFT_COMPOSED:.2%}**, launcher margin {M.LAUNCH_COMPOSED['margin']:+.3f} kg, and {M.OVER_26E_KG:+.3f} kg against the 26E's {M.MTOW_26E:.3f} kg{r4_txt}. Station time with trim, booked on the racetrack hold ({M.DT_PATTERN_MIN:.1f} min for its turns; level flight {M.T_ONSTATION_LEVEL:.3f} h, the orbit fallback {M.T_ONSTATION_ORBIT:.3f} h), is **{M.T_ONSTATION_COMPOSED:.2f} h** (F.7LE should carry this number), {(M.T_ONSTATION_COMPOSED - M.T_FLOOR_H) * 3600:+.0f} s against the page's {M.T_FLOOR_H:.2f} h floor{reserve_txt}: the first gate to run out is {M.FIRST_GATE[0]} at {M.FIRST_GATE[1]:+.4f} kg. The largest single finding is the harness: sys's computed runs replace pay's and install's claims once ({M.DELTA_BY_MODULE['sys']:+.3f} kg net). The D4 fill option (12S{pd.P_MAIN + pd.DP_FILL}P) weighs {M.CANDS[pd.DP_FILL]['m']:.3f} kg composed, {M.CANDS[pd.DP_FILL]['launch']['margin']:+.3f} kg to the ceiling: {'flyable' if M.D4_FLYABLE else 'not flyable'}. {decision_txt}TRL 2: nothing here has been weighed.

### 1. The delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 2. The adjudications

Each item is substituted once. The rejected claim is published, with its kilograms as its own module states them. {M.ADJ_SUM_TXT}

| Item | Claimants | Adopted | Rejected | kg rejected | Reason |
|---|---|---|---|---:|---|
{adj_rows}

### 3. The composed statement at {M.STRINGS_COMPOSED} strings

In this section "layer 1" means {l1_at}: pd.mass_items re-evaluated at the composed string count, not {l1_pub}. The manufacturing page's "layer 1" is {l1_pub}.

| Row | Layer 1 at {M.STRINGS_COMPOSED} strings, kg | Layer 1 basis | Composed, kg | Δ kg | Owners |
|---|---:|---|---:|---:|---|
{row_rows}

| Claimant | Δ kg against layer 1 at {M.STRINGS_COMPOSED} strings |
|---|---:|
{mod_rows}

### 4. The closure re-run on the composed statement

| Strings | Pack | MTOW, kg | Ceiling margin, kg | Usable, Wh | SM aft | Station, h | Marks |
|---:|---|---:|---:|---:|---:|---:|---|
{cand_rows}
{decision}
**Convergence loop** at {M.STRINGS_COMPOSED} strings (composed mass feeds the recovery, the recovery feeds the mass):

| Pass | Airframe less recovery, kg | Recovery, kg | MTOW, kg | CG x, m |
|---:|---:|---:|---:|---:|
{loop_rows}

### 5. The mission at the composed mass

| Chain | Layer 1 aircraft, h | Composed, h | Pack power, kW | Hotel, W | Trim dCD | What is added |
|---|---:|---:|---:|---:|---:|---|
{chain_rows}

On station **{M.T_ONSTATION_COMPOSED:.4f} h** with trim, booked on the racetrack hold pattern (section 5b: legs {M.PATTERN_CALM['leg']:,.0f} m along the wind in the {M.BAND_WIDTH_M:,.0f} m band, {M.ORBIT_BANK_DEG:.0f} deg turns, {M.PATTERN_CALM['f_turn']:.1%} of the lap turning at {M.P_STATION_TURN_W:.0f} W; lap mean {M.P_STATION_LAP_W:.0f} W). In level flight the same chain gives {M.T_ONSTATION_LEVEL:.4f} h ({M.DT_PATTERN_MIN:.1f} min for the turns; revision 4's figure), {M.T_ONSTATION_COMPOSED_NOTRIM:.4f} h without trim ({M.DT_TRIM_COMPOSED_H * 60:+.1f} min). On the fallback orbit throughout: {M.T_ONSTATION_ORBIT:.4f} h ({M.DT_ORBIT_MIN:.1f} min). The string count and the growth gate (e) are on the level chain, as in revision 4.

### 6. Growth gates

| Gate | Dead mass, kg | Where |
|---|---:|---|
{gate_rows}

| pay item | pay kg | Station, m | NTE, kg | First gate |
|---|---:|---:|---:|---|
{gp_rows}

### 7. The D4 fill option repriced

| Option | Strings | MTOW, kg | Ceiling margin, kg | Usable, Wh | Station, h | SM aft | Chain |
|---|---:|---:|---:|---:|---:|---:|---|
{d4_rows}

### 8. Findings for the design report

{find_rows}

| Upstream finding | Text |
|---|---|
{up_rows}

| Parent-API finding | Text |
|---|---|
{api_rows}

### 9. Requirements issued (R-mass-LE-n)

| Id | Requirement | Acceptance | Value | Status |
|---|---|---|---|---|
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
