#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_env.md from fischer26ele_env.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_env as env26e
import fischer26ele_pd as pd
import fischer26ele_env as env

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_env.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        env.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def cell(x):
    return str(x).replace("|", "/")


def main():
    listing = capture()
    mh = env.MH
    mods = [m["name"] for m in env.MODULES_LE]
    pack_rows = "\n".join(
        f"| {nm} | {mh['by'][nm]['P_station']:.2f} | {mh['by'][nm]['E_climb']:.1f} | {mh['by'][nm]['E_station']:.1f} | "
        f"{mh['by'][nm]['E_desc']:.1f} | {mh['by'][nm]['E_climb'] + mh['by'][nm]['E_station'] + mh['by'][nm]['E_desc']:.1f} |"
        for nm in mods)
    pack_rows += (f"\n| **22P pack total** | {mh['P_station']:.2f} | {mh['E_climb']:.1f} | {mh['E_station']:.1f} | "
                  f"{mh['E_desc']:.1f} | **{mh['E_total']:.1f}** |"
                  f"\n| the 26E pack (live) | {env26e.P_PACK_FILM_STATION_W:.2f} | {env.MH_26E['E_climb']:.1f} | "
                  f"{env.MH_26E['E_station']:.1f} | {env.MH_26E['E_desc']:.1f} | {env.MH_26E['E_total']:.1f} |")
    hotel_rows = "\n".join(f"| {nm} | {w:.2f} |" for nm, w in env.EX["items"])
    hotel_rows += f"\n| **total, design mode** | **{env.EX['total']:.2f}** |"
    time_rows = "\n".join(
        f"| {lbl} | {h:.1f} | {t['P']:.0f} | {t['t']:.2f} |"
        for lbl, h, t in (
            ("layer 1, clear air, no environmental load", pd.HOTEL_W, env.T_COLD_CLEAN),
            ("layer 1 cold row (pd.MISSION_COLD), 12 W heaters only", pd.HOTEL_COLD_W, env.T_COLD_L1_UPPER),
            ("with the environment, design mode", pd.HOTEL_W + env.EX["total"], env.T_COLD_HEATED),
            ("with the environment, EMCON-0 silent", pd.HOTEL_SILENT_W + env.EX_SILENT["total"], env.T_COLD_HEATED_SILENT),
            ("with the environment, mountain corner", pd.HOTEL_W + env.EX_MTN["total"], env.T_COLD_MTN_HEATED)))
    cl_rows = "\n".join(
        f"| {r[0]} | {r[1]['T_free_C']:.1f} | {r[1]['T_with_C']:.1f} | {r[2]['T_free_C']:.1f} | {r[2]['T_with_C']:.1f} | {r[3]:.1f} |"
        for r in env.CLUSTER_MODE_TABLE)
    hot_rows = "\n".join(
        f"| {nm} | {v[0]:.1f} | {v[1]:.1f} | {v[2]:.1f} | {v[3]:.1f} |" for nm, v in env.HOT_MISSION.items())
    ice_rows = "\n".join(
        f"| {r['name']} | {r['mdot'] * 3.6e6:.0f} |" for r in env.IC_ROWS)
    ice_rows += f"\n| **total** | **{env.IC_M_TOTAL * 3.6e6:.0f}** |"
    cor_rows = "\n".join(
        f"| {r['label']} | {r['T_C']:.0f} | {r['extra']:.1f} | {(r['l1']['t'] if r['l1'] else r['t0']):.2f} | {r['t_env']:.2f} | {r['note']} |"
        for r in env.CORNER_ROWS)
    delta_rows = "\n".join(
        f"| {cell(q)} | {a:,.2f} | {b:,.2f} | {b - a:+,.2f} | {cell(c)} |" for q, a, b, c in env.DELTA_ROWS)
    req_rows = "\n".join(f"| **{rid}** | {cell(text)} |" for rid, text in env.REQUIREMENTS)
    pf_rows = "\n".join(f"| {i + 1} | {cell(w)} | {cell(b)} | {cell(d)} |"
                        for i, (w, b, d) in enumerate(env.PARENT_API_FINDINGS))
    wc = env.WORST_CORNER
    sd_ult_dry = env.sd.N_ULT_POS * env.sd.M_PYLON * env.G0

    md = f"""<a id="fischer26ele-env"></a>
<!-- page: /chapters/fischer26ele-environment.html | slug: fischer26ele-environment -->

```yaml
id: "F.LE-ENV"
title: Fischer 26E-LE — Environment (cold soak of the 22P pack, the SDR tray bay, the hot day, icing at 1,000 m AGL)
cluster: FISCHER26
source: /chapters/fischer26ele-environment.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-ENV"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Environment (cold soak of the 22P pack, the SDR tray bay, the hot day, icing at 1,000 m AGL)

*Source page:* `/chapters/fischer26ele-environment.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-ENV

*Summary:* The 26E's environment analysis re-run at the 26E-LE's lower station: the same -40 C static rule at {n(env.STATION_ALT, 0)} m MSL, the 22P pack as two thermal lumps (the 26E's main module and a forward module in the nose bay), the mast-gimbal pods, the DOM and the SDR tray bay in the cold, the +50 C ground and hot-sortie cases, and icing with the pods and the DOM as collectors. Every physics function is the 26E's (`fischer26e_env.py`), called at the 26E-LE's numbers. Computed by `fischer26ele_env.py`; this page is generated from it. Radiating performance is the integrator's and is not computed (D7).

> **KEY TAKEAWAY:** At the -40 C corner the environment costs the 22P pack **{n(mh['E_total'], 1)} Wh** of heater energy per sortie (the 26E: {n(env.MH_26E['E_total'], 1)} Wh) and **{n(env.EX['total'], 1)} W** of hotel on station (the 26E: {n(env26e.ARCTIC_ENV_W, 1)} W); the on-station time with it is **{n(env.T_COLD_HEATED['t'], 2)} h** against layer 1's cold row of {n(pd.MISSION_COLD['t'], 2)} h, so **layer 1's cold row is not an upper bound**. Launch from the {n(env.T_SOAK_C, 0)} C soak needs **{n(env.GROUND_POWER_W, 0)} W** on the umbilical (the 26E: {n(env.GROUND_POWER_26E_W, 0)} W). The cluster heaters pd carries ({n(pd.P_CLUSTER_HEATERS_W, 0)} W) cover the design mode but not the silent modes: the worst mode needs {n(env.CLUSTER_WORST_NEED_W, 1)} W and the lowest temperature the cluster sees is **T_CLUSTER_MIN_C = {n(env.T_CLUSTER_MIN_C, 1)} C**. On the hot day the nose bay air is **T_POD_HOT_C = {n(env.T_POD_HOT_C, 1)} C** on the rail with the core off and {n(env.T_POD_HOT_FLIGHT_C, 1)} C in flight with the PAs bounded into the tray, and the forward pack module peaks at {n(env.T_PACK_HOT_MAX_C, 0)} C against the cell's {n(env26e.T_CELL_MAX_C, 0)} C: **the forward module fails the hot sortie unless the PAs stay out of the nose bay air** (R-ENV-LE-5, -6). Icing is the shortest corner: **{n(wc['t_env'], 2)} h** ({wc['label']}), {n(env.M_ICE_EXPOSURE, 2)} kg of ice after {n(env.EXPOSURE_S / 60, 0)} min, and the pylon fuse floor set in layer 2 is below the iced flight ultimate (R-ENV-LE-8). TRL 2: nothing here has been tested.

### 1. Cold soak: the 22P pack as two lumps

Heater power and energy over the sortie at the adopted corner (-40 C static at the station), by lump:

| Lump | Film on station, W | E climb, Wh | E station, Wh | E descent, Wh | E total, Wh |
|---|---:|---:|---:|---:|---:|
{pack_rows}

Environmental hotel on station, design mode:

| Item | W on the bus |
|---|---:|
{hotel_rows}

On-station time, by calling `pd.mission(hotel=...)`:

| Case | Hotel, W | Pack, W | On station, h |
|---|---:|---:|---:|
{time_rows}

### 2. The cluster in the cold

Coldest ambient {n(env.T_CLUSTER_MIN_C, 1)} C; class floor {n(env.CLASS_T_MIN_C, 0)} C; heater ratings 5 W per pod and 2 W DOM (CITED F.7A).

| Mode | Pod free, C | Pod heated, C | DOM free, C | DOM heated, C | Cluster heater need, W |
|---|---:|---:|---:|---:|---:|
{cl_rows}

### 3. The hot day

| Lump | End of climb, C | Peak, C | End of sortie, C | Bay air, C |
|---|---:|---:|---:|---:|
{hot_rows}

### 4. Icing at the lower station

Ice catch by collector (FAR 25 App. C continuous maximum, CITED in the parent):

| Collector | g/h |
|---|---:|
{ice_rows}

Pylon load delta handed to `sd`: {n(env.M_ICE_PYLON * 1000, 0)} g per pylon and {n(env.M_ICE_DOM * 1000, 0)} g on the DOM after {n(env.EXPOSURE_S / 60, 0)} min; the flight vertical ultimate on a pylon goes from {n(sd_ult_dry, 1)} N to {n(env.P_PYLON_V_ULT_ICED, 1)} N (the fuse band floor is {n(env.sd.FUSE_LO, 1)} N); see the listing for the slew-torque delta.

### 5. The corners

| Corner | T, C | Environmental load, W | Layer 1 / clear air, h | With environment, h | Note |
|---|---:|---:|---:|---:|---|
{cor_rows}

### 6. DELTA AGAINST THE 26E

| Quantity | 26E | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 7. Requirements

| ID | Requirement |
|---|---|
{req_rows}

### 8. Parent-API findings

| # | Where | What it binds | What was done |
|---|---|---|---|
{pf_rows}

### 9. Full listing

Produced by `fischer26ele_env.py`:

```text
{listing}```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(md)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
