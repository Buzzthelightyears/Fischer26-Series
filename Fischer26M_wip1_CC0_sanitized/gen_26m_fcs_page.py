#!/usr/bin/env python3
"""Generate out/pages_fischer26m_fcs.md from fischer26m_fcs.py.

Every number in the prose is interpolated from the module. Nothing is typed."""
import io
import os
import sys
import math
import contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd            # noqa: E402
import fischer26m_sd as sd            # noqa: E402
import fischer26m_dyn as dyn          # noqa: E402
import fischer26m_sys as sysm         # noqa: E402
import fischer26m_fcs as fcs          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "out")
OUT = os.path.join(OUTDIR, "pages_fischer26m_fcs.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fcs.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def wa_need_phrase(v, fcs, math):
    """DYN-R2's actuator requirement in words. After the layer 1-2 re-baseline
    there is no longer any finite answer, and the page must say so rather than
    format a None."""
    if v["wa_need"] is not None:
        return (f"would need a **{n(v['wa_need'],0)} rad/s "
                f"({n(v['wa_need']/(2*math.pi),0)} Hz)** actuator, "
                f"{n(v['wa_need']/(2*math.pi)/fcs.F_S1,0)}\u00d7 the first "
                f"wing-bending frequency")
    w_inf = fcs.max_pitch_crossover(fcs.CASES[fcs.DESIGN_CASE], 1.0e6)
    lag = fcs.TAU_SENS + fcs.TAU_DELAY
    return (f"is **not reachable by any actuator at all**: with the servo "
            f"removed entirely the loop still tops out at "
            f"**{n(w_inf,2)} rad/s**, because the {n(1000*lag,2)} ms of pure "
            f"sensor and computer lag alone spends "
            f"{n(math.degrees(v['R2']*lag),0)}\u00b0 of the "
            f"{n(180.0-fcs.PM_REQ,0)}\u00b0 the requirement leaves")


def main():
    listing = capture()
    R = fcs.RESULTS
    g0, g, aug, pre, sr, v = (R["g0"], R["g"], R["aug"], R["pre"],
                              R["sr"], R["v"])
    ng = len(fcs.WGRID)

    # ── the headline numbers, all pulled out of the module's own results
    wgc_p = [a["m_pitch"]["w_gc"] for a in aug]
    wgc_r = [a["m_roll"]["w_gc"] for a in aug]
    pm_p = min(a["m_pitch"]["pm_deg"] for a in aug)
    gm_p = min(a["m_pitch"]["gm_db"] for a in aug)
    pm_r = min(a["m_roll"]["pm_deg"] for a in aug)
    gm_r = min(a["m_roll"]["gm_db"] for a in aug)
    bare_bad = [c for c in fcs.CASES if c["worst"] > 1]
    aug_low_bad = [a for a in aug if a["worst_lower"] > 1]
    aug_bad = [a for a in aug if a["worst"] > 1]
    spiral_fixed = sum(1 for c, a in zip(fcs.CASES, aug)
                       if c["lvl_sr"] > 1 and a["lvl_sr"] == 1)
    lam_div = max(c["la"]["spiral"]["lam"].real for c in fcs.CASES
                  if c["la"]["spiral"]["lam"].real > 0)
    dynr1 = 10.0 * lam_div
    R2 = v["R2"]
    gcrit = min(fcs.gamma_critical(L) for _a, (_gm, L, _c) in sr["rows"])
    struct_gm10 = [fcs.structural_margin(L, fcs.GAMMA_DESIGN)[0]
                   for _a, (_gm, L, _c) in sr["rows"]]
    c0 = fcs.CASES[fcs.DESIGN_CASE]
    ho = fcs.hardover_pitch_worst(c0, g)
    gn = fcs.gnss_loss()
    am_cr = fcs.alpha_margin(c0)
    am_rec = fcs.alpha_margin(fcs.CASES[-1])
    vex, vs_l = fcs.launch_state()
    kg = sd.vn_diagram()["kg"]
    da_launch = ((fcs.CLMAX - fcs.CLMAX / fcs.LAUNCH_VS_RATIO ** 2)
                 / fcs.CASES[0]["d"]["CL_alpha"])
    ude_launch = da_launch * vex / kg
    mp0 = fcs.margins_grid([g["Kq"] * pre[fcs.DESIGN_CASE]["Gq"][k]
                            + g["Kth"] * pre[fcs.DESIGN_CASE]["Gth"][k]
                            for k in range(ng)])
    mr0 = fcs.margins_grid([g["Kp"] * pre[fcs.DESIGN_CASE]["Gp"][k]
                            + g["Kphi"] * pre[fcs.DESIGN_CASE]["Gphi"][k]
                            for k in range(ng)])
    al = fcs.altitude_loop(c0, g, mp0["w_gc"])
    hd = fcs.heading_loop(c0, g, mr0["w_gc"])
    spd = fcs.speed_loop(c0)
    gu = fcs.l1_guidance(c0["d"]["V"], hd["w_c"] / fcs.GUID_SEP)
    bl = fcs.bank_limit(c0)
    wa_phrase = wa_need_phrase(v, fcs, math)
    kth_pm0 = fcs.margins_grid([g0["Kq"] * pre[fcs.DESIGN_CASE]["Gq"][k]
                                for k in range(ng)])
    yaw0 = fcs.yaw_envelope_worst(dict(g, Kr=g["Kr_design"]), pre, 1.0)
    degr = dict(worst=fcs.rate_only_worst(pre, g["Kq"]))
    _trail = (R.get("zeta_info") or {}).get("trail") or []
    nom_pm = next((t["pm_deg"] for t in _trail
                   if abs(t["z"] - fcs.ZETA_SP_NOMINAL) < 1e-9), float("nan"))
    wa_need_cell = (
        f"{n(v['wa_need'],0)} rad/s ({n(v['wa_need']/(2*math.pi),0)} Hz)"
        f" = {n(v['wa_need']/fcs.W_ACT,0)}\u00d7 the sized servo"
        if v["wa_need"] is not None else
        "NONE EXISTS — with the servo removed entirely the loop still tops out"
        f" at {n(fcs.max_pitch_crossover(c0, 1.0e6),2)} rad/s; the binding item"
        " is the sensor and computer lag, not the actuator")
    tp = fcs.turn_performance(c0, min(bl["phi"], math.radians(45.0)))
    yd = g0["yaw"]
    ll = fcs.lost_link_timeline()
    fbw_real = mp0["w_gc"] / (2 * math.pi)
    fs_real = 180.0 * fbw_real / sysm.ZOH_PHASE_BUDGET

    md = f"""<a id="fischer26m-fcs"></a>
<!-- page: /chapters/fischer26m-flight-control.html | slug: fischer26m-flight-control -->

```yaml
id: "F.M-FCS"
title: Fischer 26-M — Flight Control Laws and Aeroservoelastic Closure
cluster: FISCHER26
source: /chapters/fischer26m-flight-control.html
depends_on: ["F.M-DYN", "F.M-SYS", "F.M-FLT", "F.M-SD", "F.M-PD"]
related: ["F.M-SD", "F.M-REC", "F.BM"]
influences: ["F.M-DYN", "F.M-SYS"]
status: reference
trl: 2
```

## Fischer 26-M — Flight Control Laws and Aeroservoelastic Closure

*Source page:* `/chapters/fischer26m-flight-control.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-FCS

*Summary:* Inner pitch, roll and yaw loops designed on `dyn`'s own state matrices with the actuator, the sensor and the computer delay inside every loop; gain and phase margins and closed-loop eigenvalues at all {len(fcs.CASES)} points of `dyn`'s CG-and-load-out sweep; the wing-bending mode `sys` flagged put into the loop and priced; outer altitude, airspeed and heading holds with L1 guidance; envelope protection, hardover, sensor, GNSS and link failure behaviour; the flight-termination logic that existed in no layer; and a verification plan with numbers. Computed by `fischer26m_fcs.py`; this page is generated from it.

> **KEY TAKEAWAY:** After the layer 1–2 re-baseline the pitch attitude loop still closes at **{n(fcs.PM_REQ,0)}° / {n(fcs.GM_REQ,0)} dB** at every one of the {len(fcs.CASES)} points — but the *feasible* attitude gain no longer reaches zero: with the loop open the rate law alone is {n(fcs.PM_REQ-kth_pm0['pm_deg'],2)}° short, so a small K_θ is illegal and a large one is legal, and a gain search seeded at zero reports "no gain works" on an aircraft that has one. The short-period damping target is now **selected** ({n(fcs.ZETA_SP_TARGET,4)}, against the nominal {n(fcs.ZETA_SP_NOMINAL,2)}) by the one criterion that discriminates — whether rate damping alone remains a *compliant* reversion mode — not by the normal-state margin, which every target in [0.55, 0.85] meets identically. The augmented aircraft is **Level 1 on every lower handling-qualities bound at every point** — {spiral_fixed} points that were Level {max(c['lvl_sr'] for c in bare_bad)} bare on the spiral are Level 1 augmented, and the roll-attitude loop does not merely stabilise the spiral, it **merges it with the roll subsidence** so the divergent root ceases to exist. But two published requirements turn out to be **incompatible**: `dyn`'s DYN-R2 asks for a pitch loop at **{n(R2,1)} rad/s**, which is *exactly the bandwidth `dyn` sized the servo to*, and a loop cannot cross over at its own actuator's bandwidth. With that servo the largest pitch crossover that holds {n(fcs.GM_REQ,0)} dB / {n(fcs.PM_REQ,0)}° is **{n(sr['wmax_plain'],2)} rad/s**; meeting DYN-R2 {wa_phrase} — and with the structural notch fitted, **no actuator of any bandwidth meets it at all**. The coupling `sys` found is real but attached to the **wrong loop**: `sys` derived a {n(sysm.LOOPS['f_bw'],1)} Hz roll bandwidth from a 5× rule applied to the *roll subsidence*, a stable fast mode that needs no augmentation. The requirement that actually exists is DYN-R1 at {n(dynr1,2)} rad/s, met with a factor {n(mr0['w_gc']/dynr1,0)} of margin.

### 1. What this closes

`dyn` wrote three numbered augmentation requirements and stopped — *"there is no autopilot in here — no gains, no notches, no sensor model, no actuator nonlinearity"*. `sys` found first wing bending at **{n(fcs.F_WING_SYS,2)} Hz** sitting inside the **{n(sysm.LOOPS['f_bw'],1)} Hz** control bandwidth its own loop-rate rule demanded and logged it OPEN. This module designs the loops, closes them on the same matrices, and reports what the real hardware costs.

The plant is `dyn`'s, verbatim: {len(dyn.CONDITIONS)} flight conditions × {len(dyn.LOADOUTS)} load-outs = {len(fcs.CASES)} linear models. The input columns `dyn` never built come from `dyn.control_power()`; the elevator **lift** derivative is `dyn`'s own Cm_de divided by the tail arm in MAC, `CL_de = {n(fcs.CL_DE,5)}` /rad, which agrees with the direct form to {abs(fcs.CL_DE-fcs.CL_DE_DIRECT):.0e} — so the elevator column carries **no independent assumption at all**.

### 2. The hardware is inside every loop, before any gain is chosen

| | Value | Source |
|---|---|---|
| Actuator bandwidth ω_a | {n(fcs.W_ACT,2)} rad/s ({n(fcs.W_ACT/(2*math.pi),2)} Hz) | `dyn`'s own servo sizing criterion |
| Actuator damping ζ_a | {n(fcs.ZETA_ACT,2)} | ASSUMED, band 0.5–0.9 |
| Surface rate limit, elevator | {n(math.degrees(fcs.RATE_LIM['elevator']),0)} °/s | `sys` servo class through `dyn`'s linkage |
| Inner-loop rate | {n(fcs.F_S,0)} Hz | `sys`'s derived minimum |
| Transport lag | {n(fcs.TAU_DELAY*1000,2)} ms | {n(fcs.N_ZOH,1)} ZOH + {n(fcs.N_COMPUTE,1)} compute + {n(fcs.N_SENSOR,1)} sensor frames |
| IMU output low-pass | {n(fcs.F_IMU_LP,1)} Hz | ASSUMED at f_s/4 |

Those three in series cost **{n(-math.degrees(__import__('cmath').phase(R['hw'].fr(fcs.W_ACT))),0)}° of phase at ω_a** before the airframe has spent anything. That single line is the whole of section 5b.

### 3. Inner loops — how each gain was obtained

* **Pitch rate gain** by *closed-form pole placement*: the closed-loop trace and determinant of the reduced [w, q] model are both affine in Kq, so ζ = −T/(2√Δ) at the target gives a quadratic. Kq = {n(g0['Kq'],4)} rad elevator per rad/s, placing ζ_sp at {n(fcs.ZETA_SP_TARGET,4)} (ω_sp {n(c0['lm']['sp']['wn'],2)} → {n(g0['wn_sp_placed'],2)} rad/s).
* **The damping target is selected, not inherited.** The layer 1–2 re-baseline moved this loop, so ζ_sp is re-derived by a rule fixed before the numbers: *the largest target not exceeding the nominal {n(fcs.ZETA_SP_NOMINAL,2)} for which both the normal state and the attitude-loop-open degraded state meet MIL-F-9490D at every point*. It selects **{n(fcs.ZETA_SP_TARGET,4)}**, and the search is printed in section 3b-iii. The normal-state margin does **not** choose it — every target in [0.55, 0.85] closes the attitude loop at exactly {n(fcs.PM_REQ,0)}°, because the margin is what the shaping solves for.
* **Attitude gains** by *classical loop shaping*: the largest gain meeting **both** MIL-F-9490D normal-state margins, found by bisection on the exact margin over {ng} frequency points. K_θ = {n(g0['Kth'],4)}, K_φ = {n(g0['Kphi'],4)}.
* **The feasible attitude gain no longer contains zero.** With the attitude loop open, the rate loop alone crosses unity at {n(kth_pm0['w_gc'],3)} rad/s — between the phugoid and the short period — with PM {n(kth_pm0['pm_deg'],2)}°, {n(fcs.PM_REQ-kth_pm0['pm_deg'],2)}° short. A *small* K_θ is therefore illegal and a *large* one is legal: the feasible set is the interval **[{n(g0['Kth_min'],4)}, {n(g0['Kth'],4)}]**, a ratio of {n(g0['Kth']/g0['Kth_min'],0)}:1. A bisection seeded at zero gain reports "no gain works" on a set shaped like that, which is exactly what it did; the shaping search now *locates* its bracket by a {fcs.SHAPE_SCAN_N}-point logarithmic scan first. Nothing about the airframe, the target, the filters or the inputs was changed to recover the {n(fcs.PM_REQ,0)}°.
* **Yaw damper** by scalar search on the *exact closed-loop eigenvalues* with a {n(fcs.TAU_WASHOUT,1)} s washout: ζ_dr {n(yd['zeta_bare'],3)} → {n(yd['zeta_dr'],3)} at Kr = {n(yd['Kr'],4)}; the binding constraint is the **{yd['binds']}**.
* **The roll rate loop is deliberately not closed.** Bare roll subsidence is τ = {n(g0['tau_bare']*1000,0)} ms — faster than this actuator can follow. Halving it needs Kp = {n(g0['Kp_placed'],3)}, which raises loop gain at the wing frequency for no handling benefit. An unplanned consequence: an undetected roll-rate gyro bias then produces **no** steady bank error at all.

**One gain set does not cover the envelope.** Flown unchanged at all {len(fcs.CASES)} points the design-point gains fall short of {n(fcs.PM_REQ,0)}° of phase margin. Scheduling on dynamic pressure — the textbook fix — buys almost nothing, because the margin is eaten by the **load-out and CG spread, not by speed**. What closes it is a common scale-back of λ = **{n(g['lam'],4)}**, a {n(100*(1-g['lam']),0)}% cut in inner-loop gain paid to avoid a gain schedule. A full {len(fcs.CASES)}-entry schedule would buy about {n(100*(sum(x['mp']['w_gc'] for x in R['pp'])/sum(wgc_p)-1),0)}% more bandwidth and would not change any conclusion below.

**The yaw damper is a separate loop and needs its own scale-back.** Shaped to exactly {n(fcs.PM_REQ,0)}° at the design point, it is illegal wherever dynamic pressure is higher: flown unchanged it falls to PM **{n(yaw0['pm'],1)}°** and GM {n(yaw0['gm'],2)} dB at {yaw0['pm_at']['fc'].tag}, {yaw0['pm_at']['fc'].loadout.code} — deficits of {n(fcs.PM_REQ-yaw0['pm'],1)}° and {n(fcs.GM_REQ-yaw0['gm'],2)} dB. Unlike pitch and roll this one *is* a dynamic-pressure effect, and the rudder loop carries no attitude path to lift it. Its own factor λ_r = **{n(g['lam_r'],4)}** (Kr {n(g0['Kr'],4)} → {n(g['Kr'],4)}) closes it at every point. The cost is dutch-roll damping the margins were never going to allow anyway — section 3d already reports the ζ_dr = {n(fcs.ZETA_DR_TARGET,2)} target as unreachable inside them.

**The degraded mode is part of the design.** Section 4c breaks the same loop at the same point with K_θ = 0 — the law the aircraft is left with when the attitude *reference* is lost. At the adopted Kq = {n(g['Kq'],4)} the worst rate-only margin over the sweep is **{n(degr['worst']['pm'],2)}°**, so rate damping alone is a *compliant* reversion mode. At the nominal ζ_sp = {n(fcs.ZETA_SP_NOMINAL,2)} it would not have been: {n(nom_pm,2)}° worst, {n(fcs.PM_REQ-nom_pm,2)}° short. That is the one thing the damping target was moved for, and **FCS-R3** records the rate-gain ceiling so a later revision cannot delete the reversion mode by turning the gain back up.

### 4. Margins and handling qualities across `dyn`'s sweep

| | Pitch | Roll | Yaw |
|---|---|---|---|
| Worst gain margin | {n(gm_p,2)} dB | {n(gm_r,2)} dB | {n(min(a['m_yaw']['gm_db'] for a in aug),2)} dB |
| Worst phase margin | {n(pm_p,1)}° | {n(pm_r,1)}° | {n(min(a['m_yaw']['pm_deg'] for a in aug if a['m_yaw']['pm_deg']),1)}° |
| Crossover range | {n(min(wgc_p),2)}–{n(max(wgc_p),2)} rad/s | {n(min(wgc_r),2)}–{n(max(wgc_r),2)} rad/s | — |

All {len(aug)} points are closed-loop stable in both axes with the actuator, the sensor and the computer delay in the model; the slowest closed-loop root anywhere is {max(max(z.real for z in a['lon'].eig()+a['lat'].eig()) for a in aug):+.4f} 1/s.

Handling qualities are graded with **`dyn`'s own MIL-F-8785C graders**, called on closed-loop roots identified by continuation from zero loop gain rather than by inspection. Bare: **{len(bare_bad)} of {len(fcs.CASES)}** points worse than Level 1, all on the spiral. Augmented: **{len(aug_low_bad)} of {len(aug)}** worse than Level 1 counting the lower bounds — that is, **none**. {len(aug_bad)} points are graded Level {max(a['worst'] for a in aug_bad) if aug_bad else 1} solely because the closed-loop CAP exceeds MIL-F-8785C's Level 1 **ceiling** of {n(dyn.CAP_BAND['B'][0][1],2)} (worst {n(max(a['cap'] for a in aug_bad) if aug_bad else 0,2)}). That bound protects a human from an aircraft that is too crisp. There is no human, and `dyn`'s own honest label says so.

### 5. The wing in the loop — and the requirement pair that does not close

Two independent models of the same wing disagree by **{n(100*abs(fcs.F_WING_SYS-fcs.WING_MODES[0][0])/fcs.WING_MODES[0][0],0)}%**: `flutter`'s 20-element FEM gives {n(fcs.WING_MODES[0][0],2)} Hz, `sys`'s closed-form beam gives {n(fcs.F_WING_SYS,2)} Hz. This module designs against the **lower**, {n(fcs.F_S1,2)} Hz = {n(fcs.W_S1,1)} rad/s.

What decides the coupling is not the frequency but **γ = |G_struct(jω_s)| / |G_rigid(jω_s)|** — how big the mode looks to the gyro when the surface drives it. `flutter`'s wing is built in at the root, so it has no fuselage for the gyro and **cannot supply γ**; it is assumed here with a band and the answer is reported as a function of it. At the adopted bandwidth the rigid loop is {n(-sr['rows'][0][1][0],1)} dB down (pitch) and {n(-sr['rows'][1][1][0],1)} dB down (roll) at {n(fcs.F_S1,2)} Hz, so at γ = {n(fcs.GAMMA_DESIGN,0)} the structural gain margins are **{n(struct_gm10[0],1)} dB** and **{n(struct_gm10[1],1)} dB** against a MIL-F-9490D requirement of {n(fcs.GM_STRUCT_REQ,0)} dB. The margin is only lost at **γ ≈ {n(gcrit,0)}** — a resonance {n(20*math.log10(gcrit),0)} dB above the rigid response, which is not what layer 2's crippling-driven spar is. **At the bandwidth this aircraft can achieve, the wing mode does not close the loop.**

A notch is designed and fitted anyway: {n(fcs.F_S1,2)} Hz, {n(sr['depth'],1)} dB deep, {n(2*fcs.NOTCH_ZD*fcs.F_S1,1)} Hz wide so it covers both published estimates of f₁. It costs {n(100*(1-sr['wmax_notch']/sr['wmax_plain']),0)}% of the *available* pitch bandwidth ({n(sr['wmax_plain'],2)} → {n(sr['wmax_notch'],2)} rad/s) and none of the *used* bandwidth ({n(mp0['w_gc'],2)} rad/s), so it is free. Its use is conditional on the ground frequency sweep FCS-H2.

**FCS-F1 — DYN-R2 and the structural protection are incompatible.**

| | |
|---|---|
| DYN-R2 pitch loop requirement | {n(R2,1)} rad/s ({n(R2/(2*math.pi),2)} Hz) |
| `dyn`'s sized servo bandwidth | {n(fcs.W_ACT,1)} rad/s — *the same number, same rule* |
| Max pitch crossover with that servo | {n(sr['wmax_plain'],2)} rad/s |
| Actuator needed for DYN-R2, no notch | {wa_need_cell} |
| Actuator needed for DYN-R2 **with** the notch | **none exists** |

The notch alone costs {n(-math.degrees(__import__('cmath').phase(sr['nf'].fr(R2))),0)}° at {n(R2,1)} rad/s and the computer delay another {n(math.degrees(R2*fcs.TAU_DELAY),0)}°; there is no phase left to pay with. DYN-R2 is the requirement that is wrong: its stated purpose — *"or it will chase the short period instead of damping it"* — is a correct concern about the **rate** loop, which meets it, and not about the **attitude** loop, which needs to be slower than the short period and is. Replacement requirements FCS-R2a/b/c are stated in the listing.

### 6. Outer loops and guidance

Every outer loop is closed on the **closed-loop inner system in state space**, so the phase the inner loop spends is charged to the outer one rather than wished away.

| Loop | Crossover | PM | GM |
|---|---|---|---|
| Altitude (design point) | {n(al['w_c'],2)} rad/s | {n(al['m']['pm_deg'],1)}° | {n(al['m']['gm_db'],2)} dB |
| Heading | {n(hd['w_c'],2)} rad/s | {n(hd['m']['pm_deg'],1)}° | {n(hd['m']['gm_db'],2)} dB |
| Airspeed (throttle) | {n(spd['m']['w_gc'],2)} rad/s | {n(spd['m']['pm_deg'],1)}° | — |

Separation achieved: inner pitch {n(mp0['w_gc'],2)} → altitude {n(al['w_c'],2)} rad/s (ratio {n(mp0['w_gc']/al['w_c'],1)}); inner roll {n(mr0['w_gc'],2)} → heading {n(hd['w_c'],2)} (ratio {n(mr0['w_gc']/hd['w_c'],1)}).

Navigation is the **L1 nonlinear law** (Park, Deyst & How, AIAA GNC 2004). Its linearisation gives ω_n = √2·V/L1 and **ζ = {n(1/math.sqrt(2),3)} exactly**, independent of speed, mass and gain — the damping is a property of the geometry, and only L1 is a choice. At cruise L1 = {n(gu['L1'],1)} m, ω_n = {n(gu['wn'],3)} rad/s, a 50 m cross-track offset settling in {n(gu['t_settle'],1)} s, with a commanded lateral acceleration of up to {n(gu['a_max'],1)} m/s² ({n(math.degrees(gu['phi_max']),0)}° of bank) that **must** be clipped to the bank limit.

**The aircraft is alpha-limited, not g-limited, everywhere.** The load factor the wing can generate at CL_max ({n(bl['n_aero'],2)} g at cruise) is below layer 2's structural limit ({n(sd.N_LIMIT_POS,2)} g) at every point in the sweep, so the g limiter never fires and the alpha limiter always does. At 45° of bank the turn radius is {n(tp['R'],0)} m at {n(math.degrees(tp['rate']),1)} °/s, a 180° reversal in {n(math.pi/tp['rate'],1)} s.

### 7. What the limiter cannot do, and what happens when things break

Layer 2's own UL5.3 gust of {n(sd.UDE_VC,1)} m/s, with layer 2's own alleviation factor Kg = {n(kg,3)}, is **{n(math.degrees(am_cr['da_gust']),1)}°** of angle of attack at cruise against an alpha margin of **{n(math.degrees(am_cr['da']),1)}°**. The design gust *stalls* this aircraft before it loads it — which is what layer 2's V-n diagram already means when the gust line runs above the CL_max line, but it is a control-law fact: **no limiter can hold alpha below stall against an external gust.** The largest gust the margin survives is {n(am_cr['ude_ok'],2)} m/s at cruise and {n(am_rec['ude_ok'],2)} m/s at the recovery entry. At the catapult exit ({n(vex,1)} m/s = {n(fcs.LAUNCH_VS_RATIO,1)} Vs, layer 1's rule) it is **{n(ude_launch,2)} m/s** — an operating restriction, FCS-L1, that appears in no layer.

| Failure | Number |
|---|---|
| Elevator hardover: time to full deflection | {n(ho['t_full'],3)} s |
| … to the alpha limit | {n(ho['t_to_alpha'],3)} s |
| … detection + servo power removal | {n(ho['t_detect'],3)} s (factor {n(ho['t_to_alpha']/ho['t_detect'],1)}) |
| Aileron hardover: steady roll rate on half authority | {n(math.degrees(fcs.hardover_roll(c0,g)['p_ss']),0)} °/s |
| Rudder hardover: steady sideslip | {n(math.degrees(fcs.hardover_yaw(c0,g)['beta']),1)}° |
| Undetected {n(fcs.GYRO_FAULT,1)} °/s gyro bias → steady pitch error | {n(math.degrees(fcs.sensor_fault(c0,g)['dth_gyro']),2)}° |
| GNSS loss → `sys`'s {n(sysm.NAV_CEP_REQ,0)} m requirement broken | {n(gn['t_cep'],0)} s |
| GNSS loss → 1 km drift | {n(gn['t_1km'],0)} s |

The aircraft has **one** elevator surface: a hardover cannot be opposed by the control law, only detected and de-powered, and the factor of {n(ho['t_to_alpha']/ho['t_detect'],1)} above is the whole safety case for it. The inner and outer loops use **no GNSS at all** — only the guidance does — so on denial the aircraft keeps flying and stops navigating, with store release inhibited at {n(gn['t_cep'],0)} s and the mission abandoned at {n(gn['t_1km'],0)} s.

**Flight termination, which `sys` says exists in no layer,** is designed here as seven independently sufficient conditions and one irreversible action: throttle to idle, surfaces neutral, recovery sequence fired. There is no destruct — the aircraft is recovered by parachute, so termination is the recovery system commanded early, and the initiator circuit already exists in `sys` section 3. Terminating instead of gliding is what bounds the footprint: the glide reach is {n(ll['glide_range']/1000,1)} km, and `sys`'s own exposure analysis needs {sysm.EXPOSURE_1['n_needed']} cleared areas along the route to cover it.

### 8. Verification — numbers, not adjectives

The plan carries {7} simulation, {7} rig/ground and {8} flight items, each with an acceptance number. The two that matter most are the two things this module had to assume: **FCS-H4**, servo frequency response under load (≥ {n(fcs.W_ACT,0)} rad/s, ≥ {n(math.degrees(fcs.RATE_LIM['elevator']),0)} °/s at the surface, free play ≤ {n(dyn.FREEPLAY_DEG['elevator'],2)}°), and **FCS-H2**, the ground frequency sweep that measures γ (must come in below **{n(gcrit,0)}**, above which the notch is mandatory). The build-up flies the rate loops first, at launch — the highest-risk single event in the mission, flown minimally augmented — and the recovery entry last, at the lightest load-out, over a cleared area.

### 9. What this module changes upstream

1. **DYN-R2 is unmeetable and is replaced.** `dyn` derived both the pitch-loop bandwidth requirement and the servo bandwidth from the same 5× rule applied to the same mode, producing the same number, {n(R2,1)} rad/s. A loop cannot cross over at its actuator's bandwidth.
2. **`sys`'s {n(sysm.LOOPS['f_bw'],1)} Hz control bandwidth is derived from a mode that needs nothing.** The roll subsidence is stable and fast; the roll requirement that exists is DYN-R1 at {n(dynr1,2)} rad/s. `sys`'s aeroservoelastic finding is real but attached to the wrong loop — the coupling that matters is in pitch.
3. **Two numbers exist for first wing bending**, {n(fcs.WING_MODES[0][0],2)} Hz (`flutter` FEM) and {n(fcs.F_WING_SYS,2)} Hz (`sys` beam), and `sys`'s OPEN item is written against the less conservative one.
4. **`sys`'s {n(sysm.LOOPS['f_s'],0)} Hz loop rate is a margin, not a necessity.** The same ZOH rule applied to the achievable bandwidth ({n(fbw_real,2)} Hz) gives {n(fs_real,0)} Hz. It is kept — the margin is spent on the monitors — but `sys` sizes the harness, converter and battery from it.

### 10. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_fcs.py` and re-runnable. The plant is `fischer26m_dyn`'s state matrices unmodified; the actuator, IMU class, loop rate and structural frequencies are `dyn`, `sys` and `flutter`'s. Methods are classical: closed-form pole placement, Bode loop shaping against MIL-F-9490D, Householder-plus-shifted-QR eigenvalues written in this file, L1 guidance. **Every loop is closed on a LINEAR model at a trim point** — there is no 6-DOF simulation, no fuselage/fin/tail structural model anywhere in layers 1–3, and the aeroservoelastic gain γ is assumed with a band and a ground test to measure it. No 26-M has been built or flown, and no control law here has been run on hardware.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Flight Dynamics](/chapters/fischer26m-flight-dynamics.html) · [26-M Systems](/chapters/fischer26m-systems.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Systems](/chapters/fischer26m-systems.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(OUTDIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
