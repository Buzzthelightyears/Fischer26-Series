#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_pd.md from fischer26ele_pd.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26ele_pd as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_pd.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pd.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    cd0, k, e, parts = pd.drag_polar(pd.V_CRUISE_DESIGN, pd.RHO_ST, pd.MU_ST)
    cd0e, ke, ee, partse = pd.drag_polar_26e(pd.V_CRUISE_DESIGN, pd.RHO_ST, pd.MU_ST)
    rows = "\n".join(f"| {name} | {m:.3f} | {x:.3f} | {pd.cg_frac(x):.1%} | {basis} |"
                     for name, m, x, z, basis in pd.MASS_ITEMS)
    cg_rows = "\n".join(f"| {name} | {mm:.2f} | {f:.2%} | {pd.X_NP - f:.2%} |"
                        for name, mm, xx, f, zz in pd.CG_CASES)
    emcon_rows = "\n".join(
        f"| {mode} | {v[0]} | {v[1]:.2f} | {pd.cluster_power(mode):.2f} | {pd.hotel_w(mode):.1f} | {v[3]} |"
        for mode, v in pd.EMCON.items())
    core_rows = "\n".join(f"| {nm} | {m:.3f} | {s} |" for nm, m, s in pd.SDR_CORE_ITEMS)
    perf = (("design: EMCON-2 continuous, ISA, design field", pd.HOTEL_W, pd.MISSION),
            ("EMCON-0 silent", pd.HOTEL_SILENT_W, pd.MISSION_SILENT),
            (f"EMCON-2 gated to {pd.GATED_DUTY_DESIGN:.1%} radiating", pd.hotel_gated_w(), pd.MISSION_GATED),
            ("cold corner (−40 °C at station, heaters on; upper bound)", pd.HOTEL_COLD_W, pd.MISSION_COLD),
            (f"hot and high ({n(pd.FIELD_ELEV_MAX,0)} m field, ISA+{pd.DT_HOT:.0f})", pd.HOTEL_W, pd.MISSION_HOT),
            (f"the 26E's own station, {n(pd26e.H_AGL_DESIGN,0)} m AGL", pd.HOTEL_W, pd.MISSION_26E_ALT))
    perf_rows = "\n".join(f"| {nm} | {h:.1f} | {m['P']:.0f} | {m['V']:.2f} | **{m['t']:.2f}** |"
                          for nm, h, m in perf)
    fits = (("common pack 12S%dP + %.2f kg lead" % (pd.P_MAIN, pd.M_BALLAST_ALT), pd.MTOW_COMMON, pd26e.E_USABLE_WH, pd.MISSION_COMMON["t"]),
            ("balance only 12S%dP (%d forward)" % (pd.P_MAIN + pd.DP_BAL, pd.DP_BAL), pd.MTOW_BAL, pd.E_USABLE_BAL_WH, pd.MISSION_BAL["t"]),
            ("**ADOPTED 12S%dP (%d forward, to the 26E's mass)**" % (pd.P_TOTAL, pd.DP_NOSE), pd.MTOW, pd.E_USABLE_WH, pd.T_ONSTATION),
            ("filled 12S%dP (%d forward, to the launcher ceiling)" % (pd.P_MAIN + pd.DP_FILL, pd.DP_FILL), pd.MTOW_FILL, pd.E_USABLE_FILL_WH, pd.MISSION_FILL["t"]))
    fit_rows = "\n".join(f"| {nm} | {m:.2f} | {en:,.0f} | {t:.2f} |" for nm, m, en, t in fits)
    lc, lce = pd.LAUNCH_CORNER, pd.LAUNCH_CORNER_26E
    t26, v26, p26, _r, _e = pd.MISSION_26E_HERE

    md = f"""<a id="fischer26ele-pd"></a>
<!-- page: /chapters/fischer26ele-preliminary-design.html | slug: fischer26ele-preliminary-design -->

```yaml
id: "F.LE-PD"
title: Fischer 26E-LE — Preliminary Design (the EW fit on the frozen LE frame)
cluster: FISCHER26
source: /chapters/fischer26ele-preliminary-design.html
depends_on: ["F.E-PD", "F.7LE", "F.7A", "F.BLE"]
related: ["F.E-SD", "F.E-MASS", "F.7E", "F.3"]
influences: ["F.7LE", "F.7A", "F.BLE", "F.LE-SD"]
status: reference
trl: 2
```

## Fischer 26E-LE — Preliminary Design (the EW fit on the frozen LE frame)

*Source page:* `/chapters/fischer26ele-preliminary-design.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-PD

*Summary:* The 26E-LE's weight statement, balance closure, hotel load per EMCON mode, drag polar, station performance, launch case and fleet rotation — on the Fischer 26E's closed LE frame, which is imported from `fischer26e_pd.py` and never retyped. Computed by `fischer26ele_pd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The build page said the 26E-LE's mass, CG and endurance were not closed. They are closed here. Swapping the N6 turret and the Starlink terminal ({n(pd.M_SWAP_OUT,3)} kg) for the AD9361 SDR core and the seven-mast cluster leaves the frame **{pd.SM_GATE + pd.SM_DESIGN_MARGIN - pd.SM_UNCLOSED:.2%} of MAC inside the 26E's balance design margin** on the most-aft fit ({pd.SM_UNCLOSED:+.2%} against {pd.SM_GATE + pd.SM_DESIGN_MARGIN:.0%}): the nose is light and the main pack cannot move forward (R-LE-CG). The closure is **cells, not lead**: {pd.DP_BAL} parallel string(s) in the vacated turret well restore the margin, and the well is then filled to the 26E's own launch mass — **{pd.DP_NOSE} forward strings, 12S{pd.P_TOTAL}P, {n(pd.E_USABLE_WH,0)} Wh usable** — so that every load case the 26E qualified bounds this aircraft's. The result is a **{n(pd.MTOW,2)} kg** aircraft that holds **{n(pd.T_ONSTATION,2)} h on station at {n(pd.H_AGL_STATION,0)} m AGL at continuous EMCON-2** ({n(pd.MISSION_SILENT['t'],2)} h silent), on a {n(pd.P_CRUISE_W,0)} W cruise with a {n(pd.HOTEL_W,0)} W hotel — against the F.7LE page's 3.42 h on 2,500 Wh at 560 W. Holding three airframes on station still needs **{pd.FLEET['n']}**. The frame, wing, tail, motor, propeller, pack module and catapult are the 26E's, unchanged. TRL 2: nothing here has been weighed or flown.

### 1. What is frozen and what is re-closed

| Frozen with the frame (imported from `fischer26e_pd`) | Re-closed here |
|---|---|
| MTOW class {n(pd26e.MTOW,2)} kg; S {n(pd26e.S_REF,2)} m², b {n(pd26e.B_SPAN,2)} m, {pd26e.AIRFOIL}; pod {n(pd26e.L_POD,2)} m; wing root {pd26e.X_LE_ROOT:.3f} m | payload rows, hotel and EMCON table, CG envelope, pack string count and forward module, station altitude, cruise point, endurance, launch energy, fleet |
| 12S{pd.P_MAIN}P module ({n(pd26e.E_USABLE_WH,0)} Wh), motor {pd26e.MOTOR_POWER_FACTOR:.2f}× U11, {pd26e.PROP_D_IN:.0f} in pusher, {pd26e.CAT_STROKE:.2f} m catapult, canopy family, neutral point {pd.X_NP:.2%} MAC | the turret-well closure panel, the SDR core tray, the forward module — the only new parts |

### 2. The payload swap

| Out (26E spec-card set) | kg | x m | In (EW set) | kg | x m |
|---|---:|---:|---|---:|---:|
| cooled-MWIR N6 turret | {pd.M_TURRET_OUT:.3f} | {pd.X_TURRET_OUT:.2f} | SDR core + power conditioning (built up below) | {pd.M_SDR_CORE:.3f} | {pd.X_SDR_CORE:.2f} |
| Starlink Mini + mount + DC/DC | {pd.M_STARLINK_OUT:.3f} | {pd.X_STARLINK_OUT:.2f} | turret-well closure panel | {pd.M_WELL_CLOSURE:.3f} | {pd.X_WELL_CLOSURE:.2f} |
| | | | cluster coax + CAN + PA feed (harness delta) | {pd.M_HARNESS_DELTA:.3f} | {pd.X_HARNESS_DELTA:.2f} |
| **total out** | **{pd.M_SWAP_OUT:.3f}** | | **forward pack module ({pd.DP_NOSE} × 12S)** | **{pd.NOSE_MODULE['m']:.3f}** | {pd.X_NOSE_MODULE:.2f} |

The two mast gimbals ({pd.M_MAST_GIMBAL:.2f} kg each at x {pd26e.X_MAST_GIMBAL:.3f} m, y ±{pd26e.Y_MAST_GIMBAL:.2f} m) and the DOM ({pd.M_DOME:.2f} kg at x {pd26e.X_DOME:.3f} m) are the frame's own and stay where the 26E's layout put them. F.7A rolls the cluster up to {pd.M_CLUSTER_F7A:.2f} kg; the frame carries {pd.M_CLUSTER_FRAME:.2f} kg and the heavier figure is flown until `ew` builds it up. F.7A also describes a 3.5 m-span frame with the hardpoints at 75 % semi-span and a 2.6 m DF baseline; on the LE frame the hardpoint is at {pd26e.Y_MAST_GIMBAL/(pd26e.B_SPAN/2):.0%} semi-span and the baseline is {2*pd26e.Y_MAST_GIMBAL:.2f} m.

The SDR core, built up (no page states its mass — every row is ASSUMED and `ew`/`install` replace it):

| Item | kg | Basis |
|---|---:|---|
{core_rows}

### 3. The hotel load, per EMCON mode

The 26E's hotel list is read from the frame; the Starlink, cryocooler and gimbal items ({pd.HOTEL_REMOVED_W:.0f} W) leave with the payload; {pd.HOTEL_BASE_W:.2f} W stays; the SDR core adds {pd.P_CORE_W:.0f} W (ASSUMED); the cluster adds F.7A's own decomposition ({pd.P_MAST_ELEC_W:.2f} W electrical per mast at 10 W RF / 35 %):

| Mode | masts TX | duty | cluster W | hotel W | |
|---|---:|---:|---:|---:|---|
{emcon_rows}

F.7A tabulates {pd.P_CLUSTER_F7A_TABLE_W:.0f} / {pd.P_CLUSTER_F7A_PEAK_TABLE_W:.0f} W and flags that neither closes; the decomposed {pd.P_CLUSTER_EMCON2_W:.2f} / {pd.P_CLUSTER_EMCON3_W:.2f} W are flown. The design station hotel is **{pd.HOTEL_W:.1f} W** at {pd.EMCON_DESIGN}; gated radiation at {pd.GATED_DUTY_DESIGN:.1%} of the sortie gives {pd.hotel_gated_w():.1f} W.

### 4. Weight and balance — the adopted fit

| Item | kg | x m | % MAC | Basis |
|---|---:|---:|---:|---|
{rows}
| **MTOW, full EW set** | **{n(pd.MTOW,3)}** | {pd.X_CG:.3f} | {pd.cg_frac(pd.X_CG):.1%} | 26E: {n(pd26e.MTOW,3)} kg |

| Fit | kg | CG % MAC | aft static margin |
|---|---:|---:|---:|
{cg_rows}

Neutral point {pd.X_NP:.2%} MAC (the frame's: same pod, same tail). Aft margin **{pd.SM_AFT:.2%}** against the {pd.SM_GATE:.0%} gate + {pd.SM_DESIGN_MARGIN:.0%} design margin; forward margin {pd.SM_FWD:.2%} against the {pd.SM_GATE_HI:.0%} limit. The envelope is {pd.CG_FWD:.1%}–{pd.CG_AFT:.1%} MAC — narrower than the 26E's {pd26e.cg_envelope()[0]:.1%}–{pd26e.cg_envelope()[1]:.1%}, because the heavy swappable turret is gone.

### 5. R-LE-CG — the balance closure

As the build page would have it built (turret and Starlink out, core in, nothing else) the aircraft weighs {n(pd.statement(pd.mass_items(dP=0, m_ballast=0.0))[0],2)} kg and its most-aft fit has **{pd.SM_UNCLOSED:+.2%}** of aft margin — above the {pd.SM_GATE:.0%} gate, inside the 26E's {pd.SM_DESIGN_MARGIN:.0%} design margin. The main pack cannot slide forward: the nose section is round and hangs below the pack's floor, and the module is at `loft`'s feasibility limit ({pd26e.X_PACK_MIN:.3f} against {pd26e.X_PACK_C:.3f} m). The levers, priced: {pd.DP_CLOSE} forward string(s) restore the design margin ({pd.nose_module(pd.DP_BAL)['m']:.3f} kg, {pd.nose_module(pd.DP_BAL)['E_usable']:,.0f} Wh); the same with lead costs {pd.M_BALLAST_ALT:.3f} kg of dead mass; a nose re-loft to slide the main module would need a new mould and buy no energy. The well is then filled to the 26E's own launch mass (not the launcher's {n(pd.M_LAUNCH_CEILING,2)} kg ceiling), so the catapult peak g ({pd.peak_rail_g(lc):.2f} against the 26E's {pd.peak_rail_g(lce):.2f}), the shoe and the recovery loads the 26E qualified bound this aircraft's.

| Energy fit | MTOW kg | Wh usable | on station h |
|---|---:|---:|---:|
{fit_rows}

### 6. Performance at the station — {n(pd.H_AGL_STATION,0)} m AGL, {n(pd.STATION_ALT,0)} m MSL

Cruise at minimum power on the EW-fit polar (turret and fairing gone: CD0 {cd0:.5f} against the 26E's {cd0e:.5f}, L/D {pd.LD_CRUISE:.2f}): **{n(pd.V_CRUISE_DESIGN,2)} m/s TAS** ({n(pd.V_CRUISE_EAS,2)} m/s EAS), {n(pd.P_CRUISE_W,0)} W at the pack. Climb {n(pd.MISSION['E_climb'],0)} Wh in {pd.MISSION['t_climb']/60:.1f} min; {pd.RESERVE_FRAC:.0%} reserve held.

| Case | hotel W | P W | V m/s | on station h |
|---|---:|---:|---:|---:|
{perf_rows}
| the 26E itself flown down to this station (its polar, its hotel) | {pd26e.HOTEL_W:.1f} | {p26:.0f} | {v26:.2f} | {t26:.2f} |
| the 26E at its own station (`fischer26e_pd`) | {pd26e.HOTEL_W:.1f} | {pd26e.P_CRUISE_W:.0f} | {pd26e.V_CRUISE_DESIGN:.2f} | {pd26e.T_ONSTATION_AVAIL:.2f} |

One 60 s EMCON-3 surge costs {pd.surge_cost_wh():.2f} Wh: the EW fit is not energy-limited by engagements. The cold-corner row is denser air with the heaters on; the cold's real cost (pack heating, cell capacity at −40 °C) is `env`'s.

### 7. Launch and the screen

At the hot-and-high corner the EW fit leaves the rail at {lc['V_exit']:.2f} m/s with {lc['KE']:,.0f} J, peak rail {pd.peak_rail_g(lc):.2f} g against {pd26e.CAT_G_MAX:.1f}, climb gradient {lc['grad']:.3f} against {pd.CAT_CLIMB_GATE:.2f}: the 26E's launcher, reservoir and shoe, unchanged. Holding {pd.THREE_UP} airframes on station: cycle {pd.FLEET['cycle']:.2f} h (station {pd.T_ONSTATION:.2f} + turnaround {pd.FLEET['t_turn']:.2f}) → **{pd.FLEET['n']} airframes** (F.7LE: {pd.N_AIRFRAMES_F7LE}).

### 8. What the encyclopedia pages must change (R-LE-PAGES)

| Page | Currently | Should read |
|---|---|---|
| F.7LE §2 | ~2,500 Wh | {n(pd.E_USABLE_WH,0)} Wh usable (12S{pd.P_TOTAL}P, {n(pd.PACK_MASS,2)} kg) |
| F.7LE §5 | 560 W airframe + servo | {n(pd.P_CRUISE_W,0)} W at the pack at the station (hotel {pd.HOTEL_W:.0f} W) |
| F.7LE §5 | 3.42 h on station | {pd.T_ONSTATION:.2f} h ({pd.EMCON_DESIGN}, ISA, clear air); silent {pd.MISSION_SILENT['t']:.2f} h |
| F.7LE §5 | ~109 Wh climb | {pd.MISSION['E_climb']:.0f} Wh to {n(pd.H_AGL_STATION,0)} m AGL |
| F.7A | cluster 74 W / 207 W | {pd.P_CLUSTER_EMCON2_W:.2f} / {pd.P_CLUSTER_EMCON3_W:.2f} W (its own decomposition) |
| F.7A | 3.5 m span, 1.3 m hardpoint, 2.6 m baseline | {pd26e.B_SPAN:.2f} m, {pd26e.Y_MAST_GIMBAL:.2f} m, {2*pd26e.Y_MAST_GIMBAL:.2f} m |
| F.3 addendum | 22 kg LE frame | {n(pd.MTOW,2)} kg |
| F.BLE | mass, CG, endurance not closed | {n(pd.MTOW,2)} kg, CG {pd.CG_FWD:.1%}–{pd.CG_AFT:.1%} MAC, {pd.T_ONSTATION:.2f} h; {pd.DP_NOSE} forward strings fitted |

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
