#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter WIND.md from fischer26e_wind.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_wind as wind

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter WIND.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        wind.main()
    return buf.getvalue()


def main():
    listing = capture()
    th0, th1 = wind.THEATRES
    hold = "\n".join(f"| {v:.2f} | {w:.1f} | {wind.orbit_radius(v, w):.0f} | {p:.0f} | {t:.2f} |"
                     for v, w, p, t in wind.HOLD_TABLE)
    months = "\n".join(
        f"| {m} | {wind.CLIMATOLOGY_MEAN_MS[th0][i]:.1f} | {wind.AVAIL[th0][i]['a_cruise']:.0%} | {wind.AVAIL[th0][i]['a_none']:.0%} | "
        f"{wind.AVAIL[th0][i]['t_exp_given_held']:.2f} | {wind.CLIMATOLOGY_MEAN_MS[th1][i]:.1f} | {wind.AVAIL[th1][i]['a_cruise']:.0%} | "
        f"{wind.AVAIL[th1][i]['a_none']:.0%} | {wind.AVAIL[th1][i]['t_exp_given_held']:.2f} |"
        for i, m in enumerate(wind.MONTHS))
    a0, a1 = wind.AVAIL_ANNUAL[th0], wind.AVAIL_ANNUAL[th1]
    md = f"""<a id="fischer26e-wind"></a>
<!-- page: /chapters/fischer26e-wind.html | slug: fischer26e-wind -->

```yaml
id: "F.E-WIND"
title: Fischer 26E — Wind aloft: station holding, availability and the fleet
cluster: FISCHER26
source: /chapters/fischer26e-wind.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-OPS", "F.E-REC", "F.E-SYS"]
related: ["F.E-NAV", "F.E-FTP"]
influences: ["F.E-OPS", "F.E-FTP"]
status: reference
trl: 2
```

## Fischer 26E — Wind aloft

*Source page:* `/chapters/fischer26e-wind.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-WIND
*Summary:* In what wind the flying mast stands. The kinematics of a ground-fixed orbit at constant TAS in wind, the bank the downwind side needs, the wind the aircraft is credited with holding at each cleared speed, what flying faster costs in station time on layer 1's polar, a monthly wind climatology at station height for the two theatres (PLACEHOLDER parameters, to be replaced from ERA5 by `research/era5_wind_650hPa.py`, R-WIND-2), the availability and expected station time that follow, and `ops`'s 24 h rotation re-sized on them. Computed by `fischer26e_wind.py`; this page is generated from it.

> **KEY TAKEAWAY:** Nothing in the package said what wind the station could be held in; `ops` tables the transit to {wind.W_TRANSIT_EXT[1]:.0f} m/s and books the station in calm air. At cruise ({wind.V_CRUISE_TAS:.2f} m/s TAS) the aircraft is credited with holding a ground-fixed orbit in **{wind.W_HOLD_CRUISE:.1f} m/s** (WIND_HOLD_FRAC {wind.WIND_HOLD_FRAC:.2f}, ASSUMED, R-WIND-3), opening the orbit from {wind.R_ORBIT_M:.0f} to {wind.R_ORBIT_AT_HOLD:.0f} m to keep the downwind bank at {wind.BANK_HOLD_MAX_DEG:.0f}°; at V_Cmax ({wind.V_CMAX_TAS:.1f} m/s TAS) it holds **{wind.W_HOLD_CMAX:.1f} m/s** for **{wind.T_STATION_CMAX_H:.2f} h** of station instead of {wind.T_STATION_CALM_H:.2f} h, and above that there is no station. The orbit's own {wind.ORBIT_BANK_DEG:.0f}° bank costs {(wind.T_STATION_CALM_H - wind.T_STATION_ORBIT_CALM_H)*60:.1f} min that layer 1 books as level flight (upstream finding, inside the 5% margin). On the **placeholder** climatology the station holds at cruise {a0['a_cruise']:.0%} of the year over eastern Ukraine ({wind.AVAIL[th0][wind.WORST_MONTH[th0]]['a_cruise']:.0%} in {wind.MONTHS[wind.WORST_MONTH[th0]]}) and {a1['a_cruise']:.0%} over the Sahel, cannot be held {1 - a0['a_any']:.0%} and {1 - a1['a_any']:.0%} of the time, and the expected station when held is {a0['t_exp_given_held']:.2f} h, which leaves `ops`'s rotation at {wind.FLEET_EXP[th0]['fleet']} aircraft per station ({wind.FLEET_CMAX['fleet']} if every sortie had to fly at V_Cmax). None of the climatology-dependent figures is a result until R-WIND-2 replaces the table; the physics of sections 1-2 stands on its own.

### Holding the orbit (ground-fixed circle; downwind bank held at {wind.BANK_HOLD_MAX_DEG:.0f}°)

| TAS m/s | wind held m/s | orbit m | mean pack W | station h |
|---:|---:|---:|---:|---:|
{hold}

### Availability by month — PLACEHOLDER climatology (Weibull k = {wind.WEIBULL_K:.0f}; R-WIND-2)

| month | Ukraine mean m/s | hold at cruise | no station | E[t_st \\| held] h | Sahel mean m/s | hold at cruise | no station | E[t_st \\| held] h |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{months}
| **year** | | {a0['a_cruise']:.0%} | {1 - a0['a_any']:.0%} | {a0['t_exp_given_held']:.2f} | | {a1['a_cruise']:.0%} | {1 - a1['a_any']:.0%} | {a1['t_exp_given_held']:.2f} |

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
