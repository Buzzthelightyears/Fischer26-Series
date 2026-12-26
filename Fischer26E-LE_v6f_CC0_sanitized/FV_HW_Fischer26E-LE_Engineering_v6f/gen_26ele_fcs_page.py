#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_fcs.md from fischer26ele_fcs.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_fcs as fcs26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_fcs as fcs

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_fcs.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fcs.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def fin(x, d=2, unit=""):
    """Format a figure that may be absent or unbounded without printing a bare word for it."""
    if x is None:
        return "none"
    try:
        if x != x or abs(x) == float("inf"):
            return "unbounded"
    except TypeError:
        return str(x)
    return f"{x:,.{d}f}{unit}"


def delta_fmt(name, a, b):
    if abs(a) >= 1000 or abs(b) >= 1000:
        d = 1
    elif max(abs(a), abs(b)) >= 10:
        d = 2
    else:
        d = 4 if max(abs(a), abs(b)) < 0.1 else 3
    return f"{a:,.{d}f}", f"{b:,.{d}f}", f"{b - a:+,.{d}f}"


def main():
    listing = capture()
    S, S26 = fcs.STATS, fcs.STATS_26E
    st = fcs.PEAKS_AS_FLOWN

    def cell(v, k):
        return "-" if v is None else f"{v[k]:.1f}"

    loop_rows = "\n".join(
        f"| {key} | {cell(S26[key]['pm'], 0)} | {cell(S26[key]['gm_up'], 0)} | {cell(S[key]['pm'], 0)} | "
        f"{cell(S[key]['gm_up'], 0)} | {cell(S[key]['gm_down'], 0)} | "
        f"{'-' if S[key]['wc'] is None else n(S[key]['wc'][0], 2)} | "
        f"{'-' if S[key]['pm'] is None else fcs.cond_name(S[key]['pm'][1])} |"
        for key in S)
    peak_rows = "\n".join(
        f"| {fcs.cond_name(i)} | {st[i]['long']:.2f} | {fcs.NEED_E[i]:.3f} | {st[i]['lat']:.2f} | {fcs.NEED_A[i]:.3f} | "
        f"{fcs.PEAKS[i]['long']:.2f} | {fcs.PEAKS[i]['lat']:.2f} |"
        for i in range(fcs.N_COND))
    cl_rows = "\n".join(
        f"| {fcs.cond_name(i)} | {fcs.CL_MAX_RE[i]:.5f} | {fcs.CL_MAX_RE_AS_FLOWN[i]:.5f} | "
        f"{fcs.DR[i]['wn']:.2f} | {fcs.DR[i]['zeta']:.3f} | {fcs.PLANTS[i]['M']['lat']['dr']['zeta']:.3f} |"
        for i in range(fcs.N_COND) if fcs.DR[i])
    slew_rows = "\n".join(
        f"| {fcs.cond_name(ci)} | {s['psi'] * 60:.3f} | {s['dr']:.4f} | {s['da']:.4f} | {s['dr_rate']:.3f} | "
        f"{fin(lim['travel_r'], 0)} | {fin(lim['rate_r'], 0)} | {fin(lim['rate_a'], 0)} |"
        for ci, s, lim in zip(fcs.SLEW_INDEX, fcs.SLEW_CLOSED, fcs.SLEW_LIMITS))
    ridge_rows = "\n".join(
        f"| {100 * r['flank']:.0f}% | {r['agl_loss']:.0f} | {r['agl_min']:.0f} | {r['agl_min'] - fcs.H_UPSET_FLOOR:+.0f} | "
        f"{r['t_climb']:.0f} | {r['E_up']:.1f} |" for r in fcs.RIDGES)
    delta_rows = "\n".join(
        "| {} | {} | {} | {} | {} |".format(name, *delta_fmt(name, a, b), cause)
        for name, a, b, cause in fcs.DELTA_ROWS)
    up_rows = "\n".join(
        "| {} | {} | {} | {} |".format(name, *(delta_fmt(name, a, b)[:2]), why)
        for name, a, b, why in fcs.UPSTREAM_ROWS)
    api_rows = "\n".join(f"| `{f}` | `{fn}` | {what} | {fix} |" for f, fn, what, fix in fcs.PARENT_API_FINDINGS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in fcs.REQUIREMENTS)
    asm = "\n".join(f"- {a[0] if isinstance(a, (tuple, list)) else a}"
                    f"{(': ' + a[1]) if isinstance(a, (tuple, list)) and len(a) > 1 else ''}"
                    for a in fcs.ASSUMPTIONS)
    sib = ", ".join(fcs.SIB_FOUND) or "none"
    miss = ", ".join(fcs.SIB_MISSING) or "none"
    ll = fcs.LOST_LINK

    md = f"""<a id="fischer26ele-fcs"></a>
<!-- page: /chapters/fischer26ele-flight-control.html | slug: fischer26ele-flight-control -->

```yaml
id: "F.LE-FCS"
title: Fischer 26E-LE — Flight Control (the 26E's law on the EW plants)
cluster: FISCHER26
source: /chapters/fischer26ele-flight-control.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-FCS"]
related: ["F.7LE", "F.7A", "F.BLE", "F.M-FCS"]
influences: ["F.LE-PD", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Flight Control (the 26E's law on the EW plants)

*Source page:* `/chapters/fischer26ele-flight-control.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-FCS

*Summary:* The 26E's flight-control law (`fischer26e_fcs.GAINS`) run unchanged on the 26E-LE's plants at {n(pd.STATION_ALT, 0)} m MSL: every CG fit at cruise, 1.2 Vs and rail exit, plus the icing floor. A MIL-F-9490D margin table, closed-loop poles and the dutch roll, the structural criterion on flutter's band, the scheduled-gain re-tune it forces, gimbal slew as a closed-loop disturbance, altitude hold at {n(fcs.H_AGL, 0)} m AGL over ridges, and the reversion cases (lost C2 with no second link, GNSS loss, icing air-data loss, motor-out glide). Computed by `fischer26ele_fcs.py`; this page is generated from it. Siblings found: {sib}; missing: {miss}.

> **KEY TAKEAWAY:** The 26E's law closes on the 26E-LE with every rigid margin met — worst **{fcs.PM_WORST:.1f} deg / {fcs.GM_WORST:.1f} dB** over {fcs.N_COND} conditions (26E {fcs.PM_WORST_26E:.1f} deg / {fcs.GM_WORST_26E:.1f} dB) — and every closed-loop pole stable ({fcs.CL_VERDICT.lower()}; dutch roll zeta {fcs.DR_ZETA_MIN:.3f} against the 26E's {fcs.DR_ZETA_MIN_26E:.3f}). One thing fails as flown: the **pitch inner loop's structural peak reaches {fcs.STRUCT_WORST_AS_FLOWN['long']:.2f} dB** at {fcs.cond_name(fcs.CI_STRUCT_WORST)} against the {-fcs.GM_STRUCT_DB:.0f} dB criterion, because the q schedule lifts the surface gain at slow points while the five fits' rigid pitch gain barely differs (the 26E's fit table, down to x{fcs.FIT_E_26E_MIN:.2f}, has no counterpart here). The re-tune is one scalar, **x{fcs.FIT_E_RETUNE:.3f} on the pitch scheduled gain** (roll x{fcs.FIT_A_RETUNE:.3f}); it costs the pitch inner loop {100 * (1 - fcs.FIT_E_RETUNE):.1f}% of its gain. The roll law rests on the GVT as on the 26E: on flutter's own un-measured band its peak is {fcs.STRUCT_FLUTTER_BAND_LAT:.1f} dB. The gimbal slew, a yaw torque of {fcs.T_SLEW_PAIR_NM:.3f} N m, moves the heading {fcs.SLEW_PSI_CRUISE_ARCMIN:.2f} arcmin in the closed loop and the loop tolerates **{n(fcs.SLEW_MARGIN, 0)}x** that torque (limited by {fcs.SLEW_LIMITED_BY}). At {n(fcs.H_AGL, 0)} m AGL the worst reactive ridge leaves {fcs.RIDGE_AGL_MIN:.0f} m, {fcs.RIDGE_MARGIN_TO_FLOOR:.0f} m above rec's upset floor; climb costs {fcs.WH_PER_M_CLIMB:.3f} Wh/m. A lost C2 link with no second path brings the aircraft home on {ll['E_end']:.0f} Wh against {ll['E_home_design']:.0f} Wh needed ({fcs.LOST_LINK_RESERVE_RATIO:.1f}x), and a motor-out glide reaches {fcs.GLIDE_RANGE_M / 1000:.1f} km to rec's floor. TRL 2: nothing here has been flown.

### 1. Plants and the law

Plants are fischer26ele_dyn's derivatives and inertia through the 26E's own `plant()` (bound to the LE `dyn` for the call), {fcs.N_COND} conditions: fits 0 to {fcs.NFIT - 1} at cruise ({n(fcs.V_CRUISE_TAS, 2)} m/s TAS), 1.2 Vs and rail exit, plus the icing floor. With the 26E's own plants the build reproduces `fcs26e.MARGINS` to {fcs.ID_TOL:.0e} (selfcheck). The law is unchanged: K_q {fcs.GAINS['K_q'] if 'K_q' in fcs.GAINS else fcs.K_Q_LAW:.4f}, notch sets as designed on the 26E, surface gains scheduled on q about the 26E's datum {n(fcs.Q_REF, 1)} Pa.

### 2. MIL-F-9490D margins (worst over conditions)

Rigid loops need {fcs.GM_REQ_DB:.0f} dB and {fcs.PM_REQ_DEG:.0f} deg; the structural criterion needs {fcs.GM_STRUCT_DB:.0f} dB over the mode anywhere in its band. Structural peak of the inner rate loop, worst over band positions, dB:

| Condition | pitch as flown | x needed | roll as flown | x needed | pitch re-tuned | roll re-tuned |
|---|---:|---:|---:|---:|---:|---:|
{peak_rows}

Re-tune: pitch scheduled gain x{fcs.FIT_E_RETUNE:.3f}, roll x{fcs.FIT_A_RETUNE:.3f}; re-tuned worst pitch {fcs.STRUCT_WORST['long']:.2f} dB, roll {fcs.STRUCT_WORST['lat']:.2f} dB: {'met' if fcs.STRUCT_MET else 'FAILED'}. The mode is placed at flutter's centres (wing {n(fcs.F_WING_HZ, 3)} Hz, tail heave {n(fcs.F_TAIL_HZ, 3)} Hz).

| Loop | 26E PM deg | 26E GM dB | LE PM deg | LE GM up dB | LE GM down dB | wc rad/s | worst at |
|---|---:|---:|---:|---:|---:|---:|---|
{loop_rows}

### 3. Closed-loop poles and the dutch roll

| Condition | max Re 1/s | as flown | dr wn rad/s | dr zeta closed | zeta open |
|---|---:|---:|---:|---:|---:|
{cl_rows}

Closed loop: **{fcs.CL_VERDICT}**; the rightmost root is {fcs.CL_WORST_RE:.5f} 1/s (26E {fcs.CL_WORST_RE_26E:.5f}). Dutch roll zeta >= {fcs.DR_ZETA_MIN:.3f} (open loop {fcs.DR_OPEN_ZETA_MIN:.3f}), wn >= {fcs.DR_WN_MIN:.2f} rad/s.

### 4. Notches, the GVT pin and the ASE ceiling

The notch sets are the 26E's. Phase cost at the rigid crossover: pitch {fcs.NOTCH_PHASE_COST_PITCH_DEG:.1f} deg, roll {fcs.NOTCH_PHASE_COST_ROLL_DEG:.1f} deg. The wing notch centre sits {fcs.NOTCH_CENTRE_OFFSET_HZ:+.3f} Hz from flutter's centre and flutter's band is {fcs.NOTCH_BAND_WIDEN_HZ:+.3f} Hz wider than the 26E's. Roll-rate crossover {fin(fcs.W_ROLL_XOVER, 2)} rad/s (26E {fin(fcs.W_ROLL_XOVER_26E, 2)}) against sys's ceiling {fin(fcs.SYS_WC_CEILING, 2)} rad/s and sys's band {fin(fcs.SYS_WC_NEED, 2)}-{fin(fcs.SYS_WC_DESIGN, 2)} rad/s ({'inside' if fcs.ROLL_IN_BAND else 'OUTSIDE'}; floor MIL-F-8785C Level 1 Cat C, by analogy); the bounded quantity is the roll gain: structural-ceiling K_p x{fcs.ROLL_GAIN_HEADROOM:.3f} the flown K_p, and a {100 * fcs.ROLL_GAIN_LOSS_TO_LOSE_XO:.1f}% K_p loss removes the crossing; pitch crossover {fin(fcs.W_PITCH_XOVER, 2)} rad/s (26E {fin(fcs.W_PITCH_XOVER_26E, 2)}). Inner gain ceilings from the structural criterion: K_q {fcs.K_Q_CEILING_LE:.4f} (law {fcs.K_Q_LAW:.4f}), K_p {fcs.K_P_CEILING_LE:.4f} (law {fcs.K_P_LAW:.4f}).

### 5. Gimbal slew as a closed-loop disturbance

Both gimbals slewing together at sd.T_SLEW_PAIR = {fcs.T_SLEW_PAIR_NM:.3f} N m, applied as a yaw torque on the closed lateral model (exact zero-order hold; linearity checked at 2x: ratio {fcs.SLEW_LIN_X2:.3f}). Open loop at cruise the heading moves {fcs.SLEW_OPEN['psi'] * 60:.2f} arcmin; dyn's own integration gives {fcs.SLEW_OPEN_DYN_PSI_DEG * 60:.2f} arcmin.

| Condition | psi arcmin | rudder deg | aileron deg | rudder rate deg/s | x torque to rudder travel | x to rudder rate | x to aileron rate |
|---|---:|---:|---:|---:|---:|---:|---:|
{slew_rows}

**SLEW_MARGIN = {n(fcs.SLEW_MARGIN, 0)}**, limited by {fcs.SLEW_LIMITED_BY} at {fcs.SLEW_LIMITED_AT}: the loop tolerates a pair torque of {fcs.SLEW_T_MAX_NM:.1f} N m ({fcs.SLEW_ALPHA_MAX:.0f} rad/s^2, {fcs.SLEW_OMEGA_MAX:.1f} rad/s at the same ramp).

### 6. Altitude hold at {n(fcs.H_AGL, 0)} m AGL over ridges

Full-throttle climb {fcs.CLIMB_DESIGN['roc']:.2f} m/s, {fcs.WH_PER_M_CLIMB:.3f} Wh per metre of climb at cruise. Reactive ridge crossing (500 m ridge), rec's upset floor {fcs.H_UPSET_FLOOR:.0f} m AGL:

| Flank | AGL lost m | AGL minimum m | above floor m | climb time s | climb energy Wh |
|---|---:|---:|---:|---:|---:|
{ridge_rows}

### 7. Reversion

Lost C2 with no Starlink: reserve {ll['E_end']:.0f} Wh against {ll['E_home_design']:.0f} Wh to home from the station ({fcs.LOST_LINK_RESERVE_RATIO:.1f}x) and {ll['E_c2_design']:.0f} Wh from the C2 range edge, at the {fcs.W_DESIGN:.0f} m/s design headwind after a {fcs.T_LOST_LINK_LOITER:.0f} s loiter. GNSS loss: dead-reckoning drift {fcs.DR_DRIFT_M_PER_MIN:.0f} m/min (26E {fcs.DR_DRIFT_M_PER_MIN_26E:.0f}). Motor-out glide {fcs.GLIDE_RANGE_M / 1000:.1f} km to rec's floor; home is {fcs.D_HOME_M / 1000:.0f} km away: {'reachable' if fcs.GLIDE_GE_HOME else 'not reachable'} by glide alone. The gimbal stow line completes in {fcs.T_STOW_S:.2f} s against rec's {fcs.T_DEPLOY_WINDOW_S:.1f} s window.

### 8. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 9. Requirements issued (R-fcs-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

### 10. Findings

PARENT-API FINDING (the frozen parent binds module globals; wrappers here, parent not edited):

| File | Function | Binds | Wrapper |
|---|---|---|---|
{api_rows}

UPSTREAM FINDING (this layer's figure against another layer's; not re-adjudicated):

| Symbol | Theirs | Here | What differs |
|---|---:|---:|---|
{up_rows}

### 11. Assumptions

{asm}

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
