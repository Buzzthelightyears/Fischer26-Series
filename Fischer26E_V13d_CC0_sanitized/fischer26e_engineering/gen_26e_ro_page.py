#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter RO.md from fischer26e_ro.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_relay as rl
import fischer26e_mfg as mfg
import fischer26e_ops as ops
import fischer26e_ro as ro

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter RO.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ro.main()
    return buf.getvalue()


def tables():
    T, L = ro.TIERS, ro.TIER_LABEL
    rows = ["| Tier | Mapping aircraft (kg) | Relay-only converged (kg) | Relay-only frozen (kg) | Wing (m²) | Span (m) | Pack | Cells | Usable (Wh) | On station (h) | Hotel (W) |",
            "|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|"]
    for t in T:
        r, m = ro.RELAY[t], ro.MAPPING[t]
        fz = r["fz"]
        rows.append(f"| {L[t]} | {m['m']:.2f} | {r['m']:.2f} | {fz['MTOW']:.2f} | {fz['S']:.2f} | {fz['b']:.2f} | 12S{fz['pack']['P']}P | "
                    f"{fz['pack']['n']} | {fz['pack']['E_usable']:,.0f} | {fz['t_avail']:.3f} | {r['hotel']:.1f} |")
    t1 = "\n".join(rows)
    rows = ["| Tier | Hold (h) | MTOW (kg) | Wing (m²) | Pack | Cells | Usable (Wh) | Pack (kg) | Marginal kg per hour |",
            "|---|---:|---:|---:|---|---:|---:|---:|---:|"]
    for t in T:
        seg, _w = ro.kg_per_hour(ro.LADDER[t])
        for i, (h, x) in enumerate(ro.LADDER[t]):
            g = f"{seg[i - 1]:.1f}" if i > 0 else ""
            rows.append(f"| {L[t]} | {h:g} | {x['m']:.2f} | {x['S']:.2f} | 12S{x['pack']['P']}P | {x['pack']['n']} | "
                        f"{x['pack']['E_usable']:,.0f} | {x['m_pack']:.2f} | {g} |")
    t2 = "\n".join(rows)
    rows = ["| Tier | Mass (kg) | Station time, baseline pack (h) | SM aft (MAC) | Pack to (m) | Move (mm) | Ballast to margin (kg) | Ballast to gate (kg) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for t in T:
        s = ro.SAME[t]
        rows.append(f"| {L[t]} | {s['m']:.2f} | {s['t_av']:.3f} | {s['sm']:.3f} | {s['x_close']:.3f} | {1000 * s['shift']:.0f} | "
                    f"{s['ballast']:.2f} | {s['ballast_gate']:.2f} |")
    t3 = "\n".join(rows)
    rows = ["| Tier | A, mapping (EU labour) | mfg D (upper bound) | D re-sized (UA labour) | D re-sized (EU labour) |",
            "|---|---|---|---|---|"]
    for t in T:
        p = ro.PRICE[t]
        rows.append(f"| {L[t]} | {ro._band(p['A']['lo'], p['A']['hi'])} | {ro._band(*p['mfg_D'])} | "
                    f"{ro._band(p['D_re']['lo'], p['D_re']['hi'])} | {ro._band(p['D_re_eu']['lo'], p['D_re_eu']['hi'])} |")
    t4 = "\n".join(rows)
    return t1, t2, t3, t4


def main():
    listing = capture()
    t1, t2, t3, t4 = tables()
    T = ro.TIERS
    lo_m = min(ro.RELAY[t]["fz"]["MTOW"] for t in T)
    hi_m = max(ro.RELAY[t]["fz"]["MTOW"] for t in T)
    sm = [ro.SAME[t]["sm"] for t in T]
    sh = [1000 * ro.SAME[t]["shift"] for t in T]
    p = ro.PRICE["B1"]
    tl, th = ro.TURRET_EUR
    md = f"""<a id="fischer26e-ro"></a>
<!-- page: /chapters/fischer26e-ro.html | slug: fischer26e-ro -->

```yaml
id: "F.E-RO"
title: Fischer 26E — The relay-only airframe: no turret, no cryocooler, re-sized per radio tier
cluster: FISCHER26
source: /chapters/fischer26e-ro.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-RELAY"]
related: ["F.E-MFG", "F.E-OPS", "F.E-REC", "F.E-ENV"]
influences: ["F.E-MASS", "F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — The relay-only airframe

*Source page:* `/chapters/fischer26e-ro.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-RO
*Summary:* The aircraft that is only a flying mast for the mesh: no cooled-MWIR / EO turret, no cryocooler, no gimbal power, re-converged through layer 1's own sizing loop and re-frozen with layer 1's own geometry, weight statement and balance code, for each radio tier. Computed by `fischer26e_ro.py`; this page is generated from it. It closes the open item 2 of the revision 5 handover and replaces the upper bound of `mfg` option D.

> **KEY TAKEAWAY:** Without the turret and the cryocooler the aircraft re-converges at {lo_m:.1f}-{hi_m:.1f} kg (frozen, by radio tier) against {ro.BASE_MTOW:.1f} kg for the frozen mapping aircraft, {ro._LIGHTER[0]:.0%}-{ro._LIGHTER[1]:.0%} lighter, with a {ro.RELAY['A']['fz']['S']:.2f}-{ro.RELAY['B8']['fz']['S']:.2f} m² wing and a {min(ro.RELAY[t]['fz']['pack']['E_usable'] for t in T)/1000:.1f}-{max(ro.RELAY[t]['fz']['pack']['E_usable'] for t in T)/1000:.1f} kWh pack. The turret row is only {ro.TURRET_KG:.2f} kg ({ro.TURRET_KG / ro.BASE_MTOW:.1%}), but the sizing loop multiplies a kilogram of payload by about {(ro.PRIMARY['B1']['mapping']['m'] - ro.SPLIT['B1']['turret_mass']['m']) / (ro.TURRET_KG + ro.TURRET_HEATER_KG):.1f}, and the turret's drag and the camera's {ro.CRYO_W + ro.GIMBAL_ELEC_W + ro.GIMBAL_MOTOR_W:.0f} W do the rest: the camera path costs {(ro.PRIMARY['B1']['mapping']['m'] - ro.PRIMARY['B1']['relay']['m']) / ro.PRIMARY['B1']['mapping']['m']:.0%} of the mapping aircraft at the same radio tier. It is also {1 - p['D_re_eu']['lo'] / p['A']['lo']:.0%}-{1 - p['D_re_eu']['hi'] / p['A']['hi']:.0%} cheaper to build at the same labour rate (the turret is EUR {tl:,.0f}-{th:,.0f}, {tl / p['A']['lo']:.0%}-{th / p['A']['hi']:.0%} of the unit); the lighter airframe, pack and recovery add only EUR {(p['D_trim_eu']['lo'] - p['D_re_eu']['lo']) / 1e3:.1f}-{(p['D_trim_eu']['hi'] - p['D_re_eu']['hi']) / 1e3:.1f}k to that on top of mfg's option D, so the parts, not the size, set the price. The turret cannot just be unbolted from the existing airframe: it is the most forward mass, and without it the static margin falls to {min(sm):.3f}-{max(sm):.3f} MAC against the {ro.SAME['A']['gate']:.2f} aft gate on every tier; the pack must move forward {min(sh):.0f}-{max(sh):.0f} mm into the freed nose (or {min(ro.SAME[t]['ballast'] for t in T):.1f}-{max(ro.SAME[t]['ballast'] for t in T):.1f} kg of ballast). A longer hold costs {min(ro.kg_per_hour(ro.LADDER[t])[1] for t in T):.0f}-{max(ro.kg_per_hour(ro.LADDER[t])[1] for t in T):.0f} kg per hour on average between {ro.HOLD_TARGETS_H[0]:g} and {ro.HOLD_TARGETS_H[-1]:g} h, against {ro.kg_per_hour(ro.LADDER_MAPPING['B1'])[1]:.0f} kg for the mapping aircraft. The 26-M family rail is short of the mapping aircraft at the worst field ({ro.LAUNCH_BASE['margin']:.2f} of the work) and has {ro.LAUNCH['B1']['margin']:.2f} of it for the relay-only airframe. Open: the wing, pod, recovery and harness are layer 1's rows scaled, not re-run (R-RO-2); the descent is pd's own derived glide-down, to be checked in SITL (R-RO-3).

### Re-converged aircraft at {pd.T_ONSTATION_REQ:g} h on station

{t1}

### Hold time: aircraft and pack for {', '.join(f'{h:g}' for h in ro.HOLD_TARGETS_H)} h

{t2}

### The same airframe with the turret taken out

{t3}

### Price: option D re-priced on the lighter airframe (first unit, EUR)

{t4}

### Listing
```
{listing}
```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
