#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter COST.md from fischer26e_cost (the fleet life-cost model, rev 12)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_mfg as mfg
import fischer26e_cell as cell
import fischer26e_cost as cost

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter COST.md")


def capture():
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cost.main()
    return buf.getvalue()


def main():
    listing = capture()
    Y = cost.YEAR
    rows = "\n".join(f"| {n} | {lo:,.0f} | {hi:,.0f} | {lo / Y['total'][0]:.0%} |" for n, (lo, hi) in Y["rows"])
    sens = "\n".join(
        [f"| loss {r:.0%} per sortie | {cost.YEAR_BY_LOSS[r]['total'][0]:,.0f} | {cost.YEAR_BY_LOSS[r]['total'][1]:,.0f} | {cost.YEAR_BY_LOSS[r]['per_hour'][0]:,.0f} |" for r in cost.LOSS_RATES]
        + [f"| pack life {c:.0f} cycles | {cost.YEAR_BY_PACK[c]['total'][0]:,.0f} | {cost.YEAR_BY_PACK[c]['total'][1]:,.0f} | {cost.YEAR_BY_PACK[c]['per_hour'][0]:,.0f} |" for c in cost.PACK_LIFE_CASES])
    reqs = "\n".join(f"- **{t}** [{ch}] {what}" for t, ch, what in cost.REQUIREMENTS)
    asm = "\n".join(f"- {a}: {why}" for a, why in cost.ASSUMPTIONS)
    md = f"""<a id="fischer26e-cost"></a>
<!-- page: /chapters/fischer26e-cost.html | slug: fischer26e-cost -->

```yaml
id: "F.E-COST"
title: Fischer 26E — The fleet life-cost model: one station-year by line
cluster: FISCHER26
source: /chapters/fischer26e-cost.html
depends_on: ["F.E-MFG", "F.E-OPS", "F.E-CELL", "F.E-AJ", "F.E-FTP"]
related: ["F.E-RO", "F.E-HARD"]
influences: []
status: reference
trl: 2
owner: "{cost.OWNER_LINE}"
```

## Fischer 26E — The fleet life-cost model

*Source page:* `/chapters/fischer26e-cost.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-COST
*Owner:* {cost.OWNER_LINE}

`mfg` prices a unit, `ops` sizes a station, `cell` finds the pack lasts about {cell.CYCLES_TO_FADE_BUDGET:.0f} cycles at the class fade
rate, `aj` prices the hardening fit. This page rolls them into one station held {cost.STATION_H_DAY:.0f} h/day for
{cost.UTILISATION:.0%} of a year ({Y['sorties']:.0f} sorties, {Y['hours']:,.0f} station-hours). Every planning figure that is not
the owner's is ASSUMED and listed at the end; nothing here is a quotation.

### The finding

At `mfg`'s middle loss rate of {cost.LOSS_DESIGN:.0%} per sortie the station loses {cost.AC_LOST_YEAR[cost.LOSS_DESIGN]:.0f} aircraft a
year and attrition is {Y['rows'][4][1][0] / Y['total'][0]:.0%} of the year's cost. Nothing else is close: the per-sortie loss rate the
buyer assumes is the price of the station. At {cost.LOSS_RATES[0]:.0%} the year halves; at {cost.LOSS_RATES[2]:.0%} it doubles. The pack-life
finding of `cell` is real but small against it ({Y['rows'][3][1][0] / Y['total'][0]:.0%}); the hardening fit adds
EUR {(Y['total'][0] - cost.YEAR_BARE['total'][0]) / 1e3:,.0f}k a year at the low unit price because it is lost with every airframe.

| | EUR low | EUR high |
|---|---|---|
| Year, one station | **{Y['total'][0]:,.0f}** | **{Y['total'][1]:,.0f}** |
| Per station-hour | {Y['per_hour'][0]:,.0f} | {Y['per_hour'][1]:,.0f} |
| Per sortie | {Y['per_sortie'][0]:,.0f} | {Y['per_sortie'][1]:,.0f} |

### Unit prices (from `mfg`, fit from `aj`)

| | EUR low | EUR high |
|---|---|---|
| First unit | {cost.UNIT_T1[0]:,.0f} | {cost.UNIT_T1[1]:,.0f} |
| 10th unit | {cost.UNIT_10[0]:,.0f} | {cost.UNIT_10[1]:,.0f} |
| Lot average ({mfg.LOT_N}) | {cost.UNIT_LOT[0]:,.0f} | {cost.UNIT_LOT[1]:,.0f} |
| Lot unit with the hardening fit (+{cost.FIT_EUR:,.0f} †) | {cost.UNIT_HARD[0]:,.0f} | {cost.UNIT_HARD[1]:,.0f} |
| Pack | {cost.PACK_EUR[0]:,.0f} | {cost.PACK_EUR[1]:,.0f} |

### The year by line (loss {cost.LOSS_DESIGN:.0%}, pack life {cost.CYCLES_PER_PACK:.0f} cycles)

| Line | EUR low | EUR high | share (low) |
|---|---|---|---|
{rows}
| **Total** | **{Y['total'][0]:,.0f}** | **{Y['total'][1]:,.0f}** | |

Station: {cost.N_AC} aircraft, {cost.N_PACKS} packs, {cost.N_CHARGERS} chargers, {cost.SORTIES_DAY:.0f} sorties/day,
{cost.FUEL_DAY_L:.0f} L fuel/day, {cost.CREW_DAY} crew-days/day, {cost.CUTTERS_DAY:.0f} reefing cutters/day (from `ops`).
Packs consumed in the year: {Y['packs_cons']:.0f} against the initial set of {cost.N_PACKS}.

### Sensitivity

| Case | EUR/year low | EUR/year high | EUR per station-hour (low) |
|---|---|---|---|
{sens}

Test programme (`ftp`): expected loss {cost.ftp.P_LOSS_PROGRAMME:.0%} of an airframe, EUR {cost.PROGRAMME_LOSS_EUR:,.0f} at the low unit price.

### Requirements

{reqs}

### Assumptions (not derived or cited)

{asm}

† class figure, not quoted. Computed by `fischer26e_cost.py`; this page is generated from it. MTOW bound to `pd` ({pd.MTOW:.2f} kg).

### Listing
```
{listing}
```
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
