#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_fcs.md from fischer26e_fcs.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_fcs as fcs

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_fcs.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fcs.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def cell(m):
    """PM / GM+ for the page table, or the failure."""
    pm = f"{m['pm'][1]:.0f}°" if m["pm"] else "|L|<1"
    gm = f"{m['gm_up'][1]:.1f} dB" if m["gm_up"] else "—"
    tag = "" if m["ok"] else " **FAIL**"
    return f"{pm} / {gm}{tag}"


def table(M, breaks):
    head = "| Loop | " + " | ".join(f"C{ci + 1}" for ci in range(len(fcs.PLANTS))) + " |"
    sep = "|---|" + "---:|" * len(fcs.PLANTS)
    rows = [head, sep]
    for key, lbl, axis, loops, brk in breaks:
        rows.append(f"| {lbl} | " + " | ".join(cell(M[ci][key]) for ci in range(len(fcs.PLANTS))) + " |")
    return "\n".join(rows)


def cost_txt(r):
    return "—" if r["cost"] is None else f"{r['cost']:+.1f}°"


def wc_txt(w):
    return f"{w:.2f} rad/s" if w else "no crossover"


def main():
    listing = capture()
    DEG = fcs.DEG
    NR, NP, NRn, NPn = fcs.NOTCH_ROLL, fcs.NOTCH_PITCH, fcs.NOTCH_ROLL_NOM, fcs.NOTCH_PITCH_NOM
    rc = fcs.ROLL_CHECK
    ro = fcs.RATE_ONLY
    ad = fcs.AIR_DATA
    ll = fcs.LOST_LINK
    gl = fcs.GLIDE
    ie = fcs.ICE_ENV
    arm = fcs.ARMING
    a37 = fcs.A37
    one = fcs.ONE_NOTCH
    srch = fcs.DL_SEARCH
    WT, WN = fcs.W_TARGET, fcs.W_TARGET_NOM
    n_nom = len(fcs.PLANTS) * len(fcs.BREAKS_NOM)
    n_dl = len(fcs.PLANTS) * len(fcs.BREAKS)
    struct_fail_nom = sum(1 for ci in range(len(fcs.PLANTS)) for k, *_ in fcs.BREAKS_NOM
                          if not fcs.MARGINS_NOM[ci][k]["ok"]
                          and fcs.failure_class(fcs.MARGINS_NOM[ci][k])[3].startswith("structural"))
    unstable_nom = [ci + 1 for ci, r in enumerate(fcs.CL_MAX_RE_NOM) if r >= 0.0]
    roll_gvt = srch["roll_band_src"] != "flutter's band"
    sib = ", ".join(f"`{t}` {'found' if h else 'ABSENT'}" for t, h, _ in fcs.SIBLINGS)

    cond_rows = "\n".join(
        f"| C{ci + 1} | {Pc['label']} | {Pc['fit']} | {Pc['V']:.2f} | {Pc['sched']:.2f} | "
        f"{fcs.FIT_SCHED[Pc['fit']][0]:.3f} | {fcs.CL_MAX_RE_NOM[ci]:+.4f} | {fcs.CL_MAX_RE[ci]:+.4f} | "
        f"{'stable' if fcs.CL_STABLE[ci] else 'UNSTABLE'} |"
        for ci, Pc in enumerate(fcs.PLANTS))
    gain_rows = "\n".join(
        f"| {k} | {fcs.GAINS_NOM[k]:.4f} | {(f'{WN[t]:.3f}' if t and WN.get(t) else '—')} | {fcs.GAINS[k]:.4f} | "
        f"{(f'{WT[t]:.3f}' if t and WT.get(t) else '—')} |"
        for k, t in (("K_q", "q"), ("K_th", "theta"), ("K_h", "h"), ("K_V", "V"), ("K_Ve", "Ve"), ("K_p", "p"),
                     ("K_phi", "phi"), ("K_chi", "chi"), ("K_r", None)))
    notch_rows = []
    for N, axis in ((NRn, "roll, nominal"), (NPn, "pitch, nominal"), (NR, "roll, design law"), (NP, "pitch, design law")):
        for lbl, (f, on, off) in N["peaks"].items():
            notch_rows.append(f"| {axis} | {lbl} | {f:.2f} | {off:+.1f} | {on:+.1f} | "
                              f"{'met' if on <= -fcs.GM_STRUCT_DB else '**FAILED**'} |")
    notch_rows = "\n".join(notch_rows)
    search_rows = "\n".join(
        f"| pitch | {r['zp']:.2f} / {r['zs']:.2f} | {r['K_max']:.3f} | {wc_txt(r['wc'])} | "
        f"{cost_txt(r)} | "
        f"{'**design law**' if r is srch['pick_q'] else ''} |" for r in srch["q"])
    search_rows += "\n" + "\n".join(
        f"| roll | {r['zp']:.2f} | {r['K_max']:.3f} | {wc_txt(r['wc'])} | "
        f"{cost_txt(r)} | "
        f"{'**design law**' if r is srch['pick_p'] else ''} |" for r in srch["p"])
    terr_rows = "\n".join(
        f"| {e:,.0f} | {c['h']:,.0f} | {c['V']:.2f} | {c['roc']:.2f} | {c['gamma_deg']:.2f} ({100 * c['grad']:.1f}%) | "
        f"{h['roc']:.2f} | {h['gamma_deg']:.2f} |"
        for e, c, h in zip(fcs.TERRAIN_ELEVS, fcs.CLIMB_TABLE, fcs.CLIMB_TABLE_HOT))
    ridge_rows = "\n".join(
        f"| {100 * r['flank']:.0f}% | {r['run'] / 1000:.2f} | {r['agl_min']:,.0f} | {r['preview'] / 1000:.2f} | "
        f"{r['E_up']:.1f} | {r['E_back']:.1f} |" for r in fcs.RIDGES)
    ll_rows = "\n".join(f"| {W:.0f} | {gs:.1f} | {reach / 1000:.1f} | {E:,.0f} | {whkm:.1f} |"
                         for W, gs, reach, E, whkm in ll["rows"])
    gl_rows = "\n".join(f"| {W:.0f} | {rg / 1000:.1f} |" for W, rg in gl["rows"])
    conv_rows = "\n".join(f"| {c['label']} | {c['fcs']:.3f} | {c['ref']:.3f} | {c['delta']:+.1%} | {c['tol']:.0%} | "
                           f"{'converged' if c['ok'] else '**outside**'} | {c['src']} |" for c in fcs.CONVERGENCE)
    dal_rows = "\n".join(f"| {f} | {e} | {c} | {l} |" for f, e, c, l in fcs.ASSURANCE)
    req_rows = "\n".join(f"| {rid} | {txt} |" for rid, txt in fcs.REQUIREMENTS)

    nominal_txt = (f"On v1's rules (the **nominal law**) the re-baselined aircraft fails {fcs.N_FAIL_NOM} of {n_nom} "
                   f"MIL-F-9490D cells, {struct_fail_nom} of them structural (the tail-heave mode through flutter's narrow "
                   f"notch), and is closed-loop "
                   + (f"UNSTABLE at C{', C'.join(str(c) for c in unstable_nom)}" if unstable_nom else "stable") + ". "
                   f"A-37's fit-5 aileron cells {'now pass' if a37['a_ok'] else 'still fail'} (fit 5's I_xx is "
                   f"{a37['ixx_ratio']:.2f}× fit 0's), and v1's pitch-rate-only reversion still fails at "
                   f"{len(a37['q_fail'])} of {len(fcs.PLANTS)} conditions.")
    dl_txt = (f"The **design law** — gains scheduled on the fit (rate-loop DC gain: pitch ×{fcs.FIT_SCHED[5][0]:.2f} "
              f"on fit 5, whose aft CG multiplies its pitch DC gain, and with it the modelled structural path, by "
              f"{fcs.PLANTS[3]['k_ref_e'] / fcs.P_REF['k_ref_e']:.2f}), searched notch sets, inner gains capped at "
              f"the structural ceiling, and a reversion that feeds airspeed to the elevator — meets "
              f"{n_dl - fcs.N_FAIL} of {n_dl} cells and is closed-loop "
              f"{'stable at all ' + str(len(fcs.PLANTS)) + ' conditions' if fcs.CL_VERDICT == 'ALL STABLE' else 'UNSTABLE somewhere'}, "
              f"including the power-on rail exit and R-ENV-7's icing floor. It costs bandwidth: pitch rate "
              f"{WN['q']:.2f} → {wc_txt(WT['q'])}, roll rate {WN['p']:.2f} → {wc_txt(WT['p'])}.")
    notch_txt = (f"The tail-heave and wing modes are now {one['gap']:.2f} Hz apart, but **one notch cannot cover both** "
                 if not one["covers"] else f"The tail-heave and wing modes are {one['gap']:.2f} Hz apart and one notch covers both ")
    notch_txt += (f"(worst peak {one['long']['peak']:+.1f} / {one['lat']['peak']:+.1f} dB against −{fcs.GM_STRUCT_DB:.0f}). "
                  + (f"The design law's notches cost {cost_txt(NP)} (pitch) and {cost_txt(NR)} (roll) at the new crossovers; "
                     if NP["cost"] is not None and NR["cost"] is not None else
                     "The design law's notches cost "
                     + " and ".join(f"{cost_txt(N_)} ({ax}) at its crossover" if N_["cost"] is not None else
                                    f"nothing at crossover ({ax}: that gyro path is a rate damper, |L| < 1 everywhere)"
                                    for N_, ax in ((NP, "pitch"), (NR, "roll")))
                     + "; "))
    notch_txt += ("on flutter's full wing band no notch leaves the roll-rate loop any crossover, so the roll law rests on the "
                  f"GVT pinning the wing mode to ±{NR['delta_ok']:.2f} Hz (R-FCS-2). " if roll_gvt and NR["delta_ok"] else "")
    notch_txt += (f"`sys`'s {fcs.SYS_WC_CEILING:.1f} rad/s ceiling {'binds' if fcs.SYS_CEILING_BINDS else 'does not bind'} "
                  f"v1's roll rule, and the structural band binds harder." if fcs.SYS_WC_CEILING else "")

    md = f"""<a id="fischer26e-fcs"></a>
<!-- page: /chapters/fischer26e-flight-control.html | slug: fischer26e-flight-control -->

```yaml
id: "F.E-FCS"
title: Fischer 26E — Flight Control Laws, Margins, Terrain-Following and Reversion
cluster: FISCHER26
source: /chapters/fischer26e-flight-control.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-DYN", "F.E-FLUTTER", "F.E-SYS", "F.E-ENV", "F.E-ISR", "F.E-PROP", "F.E-REC"]
related: ["F.E-DYN", "F.E-SYS", "F.E-FLUTTER", "F.E-OPS", "F.E-REC"]
influences: ["F.E-SYS", "F.E-OPS", "F.E-ISR"]
status: reference
trl: 2
```

## Fischer 26E — Flight Control Laws, Margins, Terrain-Following and Reversion

*Source page:* `/chapters/fischer26e-flight-control.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-FCS

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* A cascaded autopilot (pitch rate → PI attitude → altitude; throttle → airspeed; roll rate → bank → GNSS track; washed-out yaw damper; airspeed-on-elevator reversion) closed on `dyn`'s state matrices for the re-baselined {fcs.MTOW:.1f} kg aircraft, with the sensor lags, `sys`'s latency and servo, a structural mode in each gyro path and notches on `flutter`'s modes; MIL-F-9490D margins by frequency sweep at {len(fcs.PLANTS)} conditions for two laws; terrain-following against `prop`'s climb; the icing speed floor as an enforced envelope limit; deployment arming on `rec`'s floors; failure and reversion cases; a DO-178C-style allocation. Computed by `fischer26e_fcs.py`; this page is generated from it. Siblings: {sib}.

> **KEY TAKEAWAY:** {nominal_txt} {dl_txt} {notch_txt} The aircraft follows **{fcs.MAX_TERRAIN_SLOPE_DEG:.1f}° ({100 * fcs.MAX_TERRAIN_GRAD:.1f}%) of terrain** at cruise and full throttle and every metre of climb costs **{fcs.WH_PER_M_CLIMB:.3f} Wh**. R-ENV-7's iced floor ({fcs.V_ICE_FLOOR_TAS:.1f} m/s TAS) {'binds above the ' + format(fcs.V_CRUISE_TAS, '.1f') + ' m/s cruise' if ie['binds'] else 'sits below cruise'} and is held by an airspeed-command limiter; after an entry the station time is {(format(ie['t_iced'], '.2f') + ' h') if ie['t_iced'] else 'not computed'} against the {fcs.pd.T_ONSTATION_REQ:.1f} h requirement. Deployment is armed on `rec`'s **{fcs.H_UPSET_FLOOR:.0f} m AGL** upset floor: the climb-out spends {arm['t_exposed']:.0f} s below it, and motor-out glides **{gl['rng'] / 1000:.1f} km** in still air down to it. The lost-link reserve reaches {ll['rows'][0][2] / 1000:.0f} km home against a {fcs.C2_RANGE_M / 1000:.0f} km C2 range, so contingency logic runs on energy-to-home. The autopilot cannot hold roll rate inside dyn's EO blur budget ({fcs.P_RMS_CLOSED / DEG:.2f} vs {fcs.P_RMS_GIM1_LIMIT / DEG:.2f} °/s). No flight software exists.

### 1. Models, sensors and control laws

`dyn`'s A matrices for every condition (its power-on derivatives at the rail exit), with control columns built from `dyn`'s own control derivatives, altitude and heading kinematics, gyro LPF {fcs.F_GYRO_LPF_HZ:.0f} Hz, EKF height lag {fcs.TAU_ALT_EST:.2f} s, airspeed filter {fcs.TAU_AIRSPEED:.2f} s, GNSS track latency {fcs.T_GNSS_S:.2f} s, computation and servo latency {fcs.T_DELAY_S * 1000:.1f} ms and a {fcs.SERVO_BW_HZ:.0f} Hz second-order servo (`sys`). Open-loop roots of this file's Hessenberg-QR agree with `dyn`'s to machine precision.

| Gain | Nominal | wc rad/s | Design law | wc rad/s |
|---|---:|---:|---:|---:|
{gain_rows}

### 2. Margins (MIL-F-9490D, broken one loop at a time) — PM / GM+

| Condition | Flight point | Fit | V m/s | q-schedule | Fit factor (pitch) | Nominal max Re 1/s | Design max Re 1/s | Design verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
{cond_rows}

**Design law**

{table(fcs.MARGINS, fcs.BREAKS)}

**Nominal law (v1's rules on the new plants)**

{table(fcs.MARGINS_NOM, fcs.BREAKS_NOM)}

Both tables are read off the same state-space models whose re-closed eigenvalues are the closed-loop poles; `selfcheck()` re-closes each broken loop algebraically and requires the same roots.

### 3. The notches

| Axis / law | Mode placed at | f Hz | Peak loop gain, no notch dB | With notch dB | ≤ −{fcs.GM_STRUCT_DB:.0f} dB |
|---|---|---:|---:|---:|---|
{notch_rows}

Design-law search (structural criterion at {fcs.N_MODE_POS} mode positions per band, every condition; roll on the {srch['roll_band_src']}):

| Axis | ζp (heave / pitch) | K_max | Admissible crossover | Notch phase there | |
|---|---|---:|---:|---:|---|
{search_rows}

One notch spanning {one['lo']:.2f}–{one['hi']:.2f} Hz in both gyros: pitch {one['long']['peak']:+.1f} dB, roll {one['lat']['peak']:+.1f} dB — {'covers both' if one['covers'] else 'does not cover both'}. The roll loop crosses at {(rc['wc'] or 0.0) / rc['roll_break']:.2f}× the roll-mode break ({rc['roll_break']:.1f} rad/s): it {'can' if rc['shape_roll'] else 'cannot'} shape the roll mode (`sys` agrees); the yaw damper holds the dutch roll at ζ {rc['dr_cl']['zeta']:.2f}.

### 4. Terrain-following at {fcs.H_AGL:,.0f} m AGL

| Terrain m | MSL m | V m/s | RoC m/s | Max slope ° | Hot RoC m/s | Hot slope ° |
|---:|---:|---:|---:|---:|---:|---:|
{terr_rows}

| Ridge flank | Run km | Reactive AGL min m | Preview start km | Climb Wh | Recovered on descent Wh |
|---:|---:|---:|---:|---:|---:|
{ridge_rows}

The altitude loop crosses at {fcs.ALT_BUDGET['w_h']:.2f} rad/s and follows the maximum climb ramp {fcs.ALT_BUDGET['e_ramp']:.0f} m low; `isr`'s AGL knowledge is {fcs.ALT_BUDGET['s_gnss']:.1f} m (GNSS-DEM) / {fcs.ALT_BUDGET['s_baro']:.1f} m (baro-DEM) against the F.7E's {fcs.ALT_BUDGET['s_nordic']:.0f} m. 100 m of AGL command costs {100 * fcs.WH_PER_M_CLIMB:.1f} Wh = {100 * fcs.STATION_S_PER_M / fcs.S_PER_MIN:.1f} min of station.

### 5. Envelope limits, failures and reversion

* **Icing floor (R-ENV-7, enforced here):** {fcs.V_ICE_FLOOR_TAS:.2f} m/s TAS with the ice flag, {fcs.V_MIN_CLEAN_TAS:.2f} m/s clean, ceiling {ie['ceil']:.2f} m/s TAS; {('iced power ' + format(ie['P_iced'], '.0f') + ' W at the floor') if ie['P_iced'] else 'iced power not computed (env absent)'}; design-law margins there {'all met' if ie['ok_margins'] else 'NOT all met'}.
* **Rate-only reversion:** nominal (throttle on airspeed) {'stable' if fcs.REV_LONG_STABLE_NOM else 'divergent'}; design law (elevator on airspeed) {'stable' if fcs.REV_LONG_STABLE else 'NOT stable'} at every condition; roll spiral {ro['lam_open']:+.4f} → {ro['lam_spiral']:+.4f} 1/s{(', T₂ ' + format(ro['T2'], '.1f') + ' s') if ro['T2'] else ''}.
* **GNSS loss:** dead-reckoning {fcs.DR['sigma_v']:.2f} m/s 1σ, {fcs.DR_DRIFT_M_PER_MIN:.0f} m per minute.
* **Air data (pitot icing):** `env` needs {ad['need']:.1f} W, `sys` budgets {ad['heater']:.1f} W; synthetic airspeed flies {ad['V_floor']:.1f} m/s against the {ad['V_clean']:.1f} m/s cruise ({ad['P_ratio']:.2f}× power).
* **Deployment arming:** upset floor {fcs.H_UPSET_FLOOR:.0f} m AGL, level deployment {fcs.H_LEVEL_DEPLOY:.0f} m AGL (`rec`); climb-out RoC {arm['roc']:.2f} m/s → {arm['t_exposed']:.0f} s below the floor.
* **Motor out:** L/D {gl['ld']:.2f} at {gl['V_bg']:.2f} m/s, sink {gl['sink']:.2f} m/s, {gl['rng'] / 1000:.1f} km to the upset floor.

| Headwind m/s | Ground speed m/s | Lost-link reach km | Wh from the C2 edge | Wh per km home |
|---:|---:|---:|---:|---:|
{ll_rows}

| Headwind m/s | Glide reach km |
|---:|---:|
{gl_rows}

### 6. Re-baseline 2 convergence

Layer 1 carries no `fcs` snapshot; these are the figures this file derives that layer 1 or a sibling also states.

| Figure | fcs | Other | Delta | Tolerance | Verdict | Source |
|---|---:|---:|---:|---:|---|---|
{conv_rows}

### 7. Assurance allocation — none exists yet

| Function | Worst credible effect | Class | DO-178C level |
|---|---|---|---|
{dal_rows}

### 8. Requirements

| ID | Requirement |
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
