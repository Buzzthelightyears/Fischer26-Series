#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_rec.md from fischer26e_rec.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_rec as rc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_rec.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    A_full = rc.CD_CANOPY * rc.S_O
    st = rc.SCHEDULE["run"]["stages"]
    rr = rc.reefing_ratios(rc.STAGES, rc.S_O)
    worst_int = max(s["n_peak"] for s in st)
    stage_rows = "\n".join(
        f"| {s['k']} | {n(s['A'],2)} | {s['ratio']:.1%} | {r['d_ratio']:.3f} | {n(r['line_len'],2)} | {n(s['v0'],1)} | "
        f"{n(s['t_f'],2)} | {n(s['bound_vmax'],2)} | {n(s['n_peak'],2)} | {n(s['v_term'],2)} | "
        f"{(n(rc.DELAYS[s['k']-1],1) + ' s') if s['k'] <= len(rc.DELAYS) else 'full open'} |"
        for s, r in zip(st, rr))
    fly_rows = "\n".join(
        f"| {lbl} | {n(fl['pls']['v'],2)} | " + " / ".join(n(s['n_peak'], 2) for s in fl['run']['stages'])
        + f" | {n(fl['h_loss_total'],0)} | {n(fl['t_total'],1)} |"
        for lbl, fl in (("V_D upset (sizing case)", rc.FLY_VD), ("V_C, level", rc.FLY_VC), ("1.1 V_S1, level", rc.FLY_VS)))
    item_rows = "\n".join(f"| {name} | {n(m,3)} |" for name, m in rc.REC["items"])
    x_np = pd.neutral_point()[0]
    cg_rows = "\n".join(
        f"| {name} | {n(pd.statement(rc.mass_rows_with_rec(**kw))[0],2)} | "
        f"{pd.cg_frac(pd.statement(rc.mass_rows_with_rec(**kw))[1]):.2%} | "
        f"{x_np - pd.cg_frac(pd.statement(rc.mass_rows_with_rec(**kw))[1]):.2%} |"
        for name, kw in rc._fit_cases())
    fits = [pd.cg_frac(pd.statement(rc.mass_rows_with_rec(**kw))[1]) for _, kw in rc._fit_cases()]
    x_ls = rc.SCHEDULE["pls"]["x"]
    wind_rows = "\n".join(
        f"| {V10:.0f} | {n(rc.wind_profile(rc.H_AGL_DESIGN, V10),1)} | "
        f"{n(rc.footprint(rc.M_TOTAL_REC, rc.S_O, rc.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V10, x_ls=x_ls)['R']/1000,2)} | "
        f"{n(rc.footprint(rc.M_TOTAL_REC, rc.S_O, rc.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V10, V_top=rc.WIND_UPPER_STATED, x_ls=x_ls)['R']/1000,2)} | "
        f"{n(rc.footprint(rc.M_TOTAL_REC, rc.S_O, rc.H_DEPLOY_NOM, pd.FIELD_ELEV_DESIGN, V10, x_ls=rc.FLY_VC['pls']['x'])['R'],0)} |"
        for V10 in rc.WIND_SURFACE_CASES)
    d_st = rc.descend(rc.M_TOTAL_REC, rc.S_O, rc.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN)
    ab, abr, abq, abo = rc.AIRBAG_ADOPTED, rc.AIRBAG_RETRACT, rc.AIRBAG_QUALIFY, rc.AIRBAG_ORIFICE
    mR = rc.bag_mass(rc.AIRBAG_H0_RETRACT)[0] + rc.RETRACT_MASS       # option (b), before the blister
    mQ = rc.bag_mass(rc.AIRBAG_H0_QUALIFY)[0] + rc.NOSE_SKID_MASS     # option (a)
    adopt_a = not rc.TURRET_RETRACTS
    cl = rc.prop_and_tail_clearance(rc.V_D)
    vol = rc.BAY["vol_drawn"]
    packed = rc.BAY["V_hand"]
    hg = rc.REC["hang"]
    M = rc.M_TOTAL_REC
    full_open_min = rc.q_of(1.1 * rc.V_S1) * A_full * rc.CX_OPEN / (M * pd.G0)
    one_go = ("it cannot be opened in one go anywhere in the flight envelope"
              if full_open_min > rc.N_LIMIT_POS else
              "it can be opened full at the slowest deployment speed but not above it")
    orifice_closes = rc.AIRBAG_ORIFICE["n_peak"] <= rc.GIMBAL_G_LAND and not rc.AIRBAG_ORIFICE["bottomed"]
    sens = [rc.design_schedule(M, rc.S_O, **kw) for kw in (dict(gamma_deg=30.0), dict(gamma_deg=90.0), dict(j=1.0),
                                                             dict(j=3.0), dict(V_cmd=rc.V_CMAX))]
    sens_counts = sorted(set(x["n_stages"] for x in sens))
    sens_txt = (f"leaves the stage count at {rc.N_STAGES}" if sens_counts == [rc.N_STAGES] else
                f"moves the stage count between {min(sens_counts + [rc.N_STAGES])} and {max(sens_counts + [rc.N_STAGES])}")
    conv_rows = "\n".join(
        f"| {q} | {a:.4f} | {b:.4f} | {d:+.4f} | {rel:+.2%} | {'converged' if inside else '**outside tolerance**'} | {note} |"
        for q, a, b, u, d, rel, inside, note in rc.CONVERGENCE)
    corner_rows = "\n".join(
        f"| {lbl} | {n(r['n_peak'],2)} | {n(r['stroke']*1000,0)} | {n(r['h_end']*1000,0)} | {'**bottomed**' if r['bottomed'] else 'no'} |"
        for lbl, r in rc.AIRBAG_CORNERS)
    inf = rc.inflator_options(rc.AIRBAG_H0_ADOPTED)
    n_land = ab["n_peak"]
    sens_worst = max(max(x['n_peak'] for x in sch['run']['stages']) for sch in sens)

    md = f"""<a id="fischer26e-rec"></a>
<!-- page: /chapters/fischer26e-recovery.html | slug: fischer26e-recovery -->

```yaml
id: "F.E-REC"
title: Fischer 26E — Recovery System
cluster: FISCHER26
source: /chapters/fischer26e-recovery.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E"]
related: ["F.M-SD", "F.B", "F.9"]
influences: ["F.E-MASS", "F.E-LOFT", "F.E-OPS", "F.E-LAM"]
status: reference
trl: 2
```

## Fischer 26E — Recovery System

*Source page:* `/chapters/fischer26e-recovery.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-REC

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Reefed cross-canopy parachute, its opening-shock schedule from a finite-mass integration, the textile and hardware sizing, the two-point hang, a vented landing airbag solved as a one-degree-of-freedom impact under a belly-mounted cooled gimbal, the descent and its drift from station altitude, the minimum safe deployment altitude, and the recovery-system mass converged as a fixed point with the canopy it lowers. Computed by `fischer26e_rec.py`; this page is generated from it. Closes R-SD-REEF, R-SD-REC-MASS and R-SD-GIMBAL-LAND.

> **KEY TAKEAWAY:** On the re-baselined aircraft the recovery system re-converges on layer 1's snapshot: **{n(rc.M_REC,3)} kg** against the {n(rc.REC_ROW_L1_MASS,3)} kg row ({rc.DELTA_REC:+,.3f} kg; REC_FRAC {pd.REC_FRAC:.4f} vs {rc.M_REC/rc.M_TOTAL_REC:.4f} here) — {'every owned figure inside' if rc.CONVERGED_ALL else 'NOT every owned figure inside'} the {rc.CONV_TOL_FRAC:.0%} tolerance. The canopy that lowers {n(M,2)} kg at {rc.V_SINK:.1f} m/s is **{n(rc.S_O,1)} m²** of cross, and {one_go}: a full-open deployment at V_D is {n(rc.q_of(rc.V_D)*A_full*rc.CX_OPEN/(M*pd.G0),1)} g on the infinite-mass bound against a {n(rc.N_LIMIT_POS,2)} g wing. The reefing is designed to the wing: **{rc.N_STAGES} stages, {rc.N_CUTTERS} cutters**, stage 1 at **{rc.STAGES[0]/A_full:.1%}** of the drag area, at the speed the aircraft has actually reached — **{n(rc.SCHEDULE['pls']['v'],1)} m/s, {n(rc.SCHEDULE['pls']['v']/rc.V_D,2)} V_D** after {rc.T_DETECT:.1f} s of detection and the sequence in a {rc.GAMMA_UPSET_DEG:.0f}° dive; the finite-mass integration puts the worst stage at {n(worst_int,2)} g. The reefed drag-area law of a cross canopy has **no published source** (R-REC-1). The turret choice is `isr`'s (A-50): **{'a retract into a turret-well blister' if rc.TURRET_RETRACTS else 'no retract — the ball rides ' + n(rc.TURRET_PROUD*1000,0) + ' mm proud through the landing'}**, which beats the other option by {n(abs(rc.DM_A50_B_MINUS_A),3)} kg and {n(abs(rc.DT_A50_B_MINUS_A),3)} h on station{'' if rc.TURRET_RETRACTS else ' and removes the failed-stow ball strike'}. The airbag is sized on it at the converged mass and to its own acceptance at both temperature corners, the mountain field and the hot-high corner: **{n(rc.AIRBAG_H0_ADOPTED*1000,0)} mm** ({n((rc.AIRBAG_H0_ADOPTED-rc.AIRBAG_H0_V1_METHOD)*1000,0)} mm over v1's method, which {'bottoms' if rc.AIRBAG_V1_BOTTOMS else 'does not bottom'} on this aircraft — A-29), {n(ab['n_peak'],2)} g on a {n(ab['stroke']*1000,0)} mm stroke through a relief-flap vent (η {n(ab['eta'],2)} against layer 2's assumed {sd.AIRBAG_ETA:.2f}). The recovery bay (A-31) is **{rc.A31_STATUS}**: {n(packed*1000,1)} L packed against the {n(vol*1000,1)} L layer 1 draws; a full-section, pressure-packed bay of {n(rc.BAY['L_press']*1000,0)} mm fits in the {n(rc.POD_AFT_L*1000,0)} mm behind the root TE{'' if rc.A31_ROOM_FOR_ESC else f' but runs {n(rc.A31_OVERLAP*1000,0)} mm into the ESC zone'}. The integrated V_D-upset floor **{n(rc.H_MIN_UPSET,0)} m AGL** is the only published deployment height (layer 2's placeholder is deleted, A-30).

### 1. The canopy, sized at the mass it lowers

Layer 1 carries the recovery system as REC_FRAC × the sized mass; the canopy that lowers {n(rc.M_AIRFRAME_LESS_REC,2)} kg of aircraft-less-recovery must also lower itself, so the mass is converged ({rc.REC_ITER} iterations): suspended mass **{n(rc.M_TOTAL_REC,2)} kg**, of which {n(rc.M_REC,3)} kg is this system. At {rc.V_SINK:.1f} m/s at the {n(pd.FIELD_ELEV_MAX,0)} m field (ρ {rc.RHO_LAND_MTN:.3f}) on C_D0 {rc.CD_CANOPY:.2f} (Knacke table 5-2):

| | |
|---|---:|
| S_o (cloth) | {n(rc.S_O,2)} m² |
| D_o | {n(rc.D_O,2)} m |
| arms L × W | {n(rc.GEO['L'],2)} × {n(rc.GEO['W'],2)} m (W/L {rc.ARM_RATIO:.2f}) |
| D_p inflated | {n(rc.GEO['D_p'],2)} m (D_p/D_o {rc.DP_DO:.2f}) |
| lines | {rc.REC['lines']['continuous']} continuous, {rc.REC['lines']['ends']} ends, l_e {n(rc.GEO['l_e'],2)} m |
| sink with the airframe's own drag | {n(rc.V_SINK_MTN,2)} m/s at {n(pd.FIELD_ELEV_MAX,0)} m, {n(rc.V_SINK_SL,2)} at sea level, {n(rc.V_SINK_STATION,2)} at station |

The area is linear in the mass by construction ({rc.S_O/sd.canopy_area()-1:+.1%} on layer 2's area at MTOW, exactly the mass ratio). The cloth is a porosity and handling choice, not a strength one: MIL-C-7020 Type I at {n(rc.CLOTH_KG_M2*1000,1)} g/m² carries a margin of {n(rc.CLOTH_STRENGTH_N_M/(rc.F_PEAK_LIMIT/rc.GEO['S_p']*rc.GEO['D_p']/4*rc.DF_TEXTILE)-1,0)} at the peak.

### 2. Opening shock and the reefing schedule (R-SD-REEF)

The wing's limit factor is the design load: the riser may not exceed **{n(rc.F_PEAK_LIMIT/1000,2)} kN** limit ({n(rc.F_PEAK_LIMIT*rc.SF_ULT/1000,2)} kN ultimate). The sizing case is a command at V_D in a {rc.GAMMA_UPSET_DEG:.0f}° dive with {rc.T_DETECT:.1f} s of detection, {rc.T_SEQ:.1f} s of sequence and a bag strip of {n(rc.SCHEDULE['pls']['l_tot'],1)} m: line stretch comes at {n(rc.SCHEDULE['pls']['v'],1)} m/s after {n(rc.SCHEDULE['pls']['h_loss'],0)} m. Each stage's area is the largest the bound F = q (C_D S) C_x permits at the maximum speed the integration finds during that stage's fill (a diving aircraft is still accelerating while a small stage fills); each disreef waits until the speed has decayed to within {rc.SINK_EPS:.0%} of the stage's terminal; delays round up to {rc.CUTTER_STEP:.1f} s cutters.

| stage | C_D S m² | of full | D_r/D_o | reef line m | v at open | t_fill s | bound g | integrated g | v_term | cutter |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
{stage_rows}

**{rc.N_STAGES} stages, {rc.N_CUTTERS} cutters** ({rc.CUTTERS_PER_EVENT} redundant per disreef). Inflation law (C_D S)(t) ∝ (t/t_f)^{rc.J_INFL:.0f} with t_f = n D_r / v, n {rc.N_FILL_REEFED:.0f} reefed / {rc.N_FILL_FULL:.0f} full (Knacke table 5-6 band, ASSUMED). The reefed drag-area law (C_D S)_r/(C_D S)_o = (D_r/D_o)^{rc.REEF_EXP:.1f} is a power fit to the *shape* of Knacke fig. 5-72 — which is the solid flat circular. **A cross canopy has no published reefed drag-area law**; the line lengths above are hypotheses until R-REC-1's drop test measures them (acceptance: stage-1 peak ≤ {n(rc.F_PEAK_LIMIT/1000,2)} kN at {n(rc.V_D,1)} m/s EAS, each stage's drag area within 15% of design).

| deployment | v at line stretch | stage peaks, integrated g | height lost m | time s |
|---|---:|---|---:|---:|
{fly_rows}

The same cutter delays flown at V_C and 1.1 V_S1 are benign — the reefed stages never exceed {n(max(s['n_peak'] for s in rc.FLY_VS['run']['stages']),2)} g at 1.1 V_S1 — because the delays were set for the fast case and a slow aircraft only waits longer. Sensitivity (dive angle 30–90°, inflation exponent 1–3, command at V_Cmax) {sens_txt} and keeps the worst integrated peak within {n(sens_worst,2)} g; the listing carries the table.

### 3. Riser, bridle, lines, pilot chute, bay

Textile design factor DF = {rc.SF_TEXTILE:.1f} / ({rc.KD_UNSYM:.2f} · {rc.KD_JOINT:.2f} · {rc.KD_ABRASION:.2f} · {rc.KD_FATIGUE:.2f} · {rc.KD_TEMP:.2f} · {rc.KD_MOISTURE:.2f}) = **{n(rc.DF_TEXTILE,2)}** (Knacke ch. 6 build-up, factors ASSUMED). Riser {rc.REC['web_riser'][0]} (MS {n(rc.REC['web_riser'][1]/(rc.F_PEAK_LIMIT*rc.DF_TEXTILE)-1,2)}); lines {rc.REC['cord'][0]} at {n(rc.REC['F_line'],0)} N per end (MS {n(rc.REC['cord'][1]/rc.REC['F_line']-1,1)}); bridle {rc.REC['web_bridle'][0]}; swivel ≥ {n(rc.F_PEAK_LIMIT*rc.DF_HARDWARE/1000,1)} kN; fittings {rc.N_FIT_BOLT} × M{rc.D_FIT_BOLT*1000:.0f} per leg on layer 2's {sd.T_FITTING*1000:.0f} mm laminate (bearing MS {n(rc.fitting_check(rc.F_PEAK_LIMIT*rc.LEG_SHARE_OPEN*rc.SF_ULT)['ms_brg'],1)}).

The aircraft hangs **{rc.HANG_NOSE_UP_DEG:.0f}° nose-up** from two fittings at x {n(rc.X_FIT_FWD,3)} and {n(rc.X_FIT_AFT,3)} m with the confluence {rc.H_CONFLUENCE:.1f} m above the CG: legs {n(hg['L_fwd'],2)} / {n(hg['L_aft'],2)} m carrying {hg['share_fwd']:.2f} / {hg['share_aft']:.2f} of the weight, so the airbag under the CG touches first and the turret is {n((pd.statement()[1]-pd.X_GIMBAL)*math.sin(math.radians(rc.HANG_NOSE_UP_DEG))*1000,0)} mm higher than level and {n(pd.statement()[1]-pd.X_GIMBAL,2)} m ahead of the contact point.

Two findings against layer 1's layout. The dorsal bay (X_REC..X_DOME) is **{n(cl['dx_prop']*1000,0)} mm ahead of the pusher disc**: a pilot chute would need {n(cl['w_prop'],0)} m/s of launch velocity to clear a turning propeller at V_D, so the motor is braked and the folding prop confirmed stopped before launch (R-REC-4); with the disc clear the h-tail binds at {n(cl['w_tail'],1)} m/s against an {rc.PILOT_SPRING_V:.0f} m/s spring. And the bay (A-31, on the re-baselined pod): layer 1 draws {n(vol*1000,1)} L where the packed system needs **{n(packed*1000,1)} L** at {rc.PACK_DENSITY:.0f} kg/m³ ({n(rc.BAY['V_press']*1000,1)} L pressure-packed at {rc.PACK_DENSITY_PRESS:.0f}); the whole pod behind the root TE is at most {n(rc.BAY['vol_bound']*1000,1)} L. Verdict: {rc.A31_VERDICT}

### 4. The airbag, and the gimbal under it (R-SD-GIMBAL-LAND)

One degree of freedom: the converged {n(M,2)} kg at {rc.V_SINK:.1f} m/s onto a {rc.BAG_W:.2f} × {rc.BAG_L:.2f} m bag under the CG, isentropic gas, a vent that opens at {rc.VENT_FRAC:.0%} of the design pressure {n(ab['p_des']/1000,1)} kPa, C_d {rc.CD_VENT:.2f}, vent area solved for the least peak g, bag height solved for ≤ {rc.GIMBAL_G_LAND:.0f} g with {rc.BAG_RESIDUAL*1000:.0f} mm{'' if rc.TURRET_RETRACTS else ' + the ' + n(rc.TURRET_PROUD*1000,0) + ' mm proud ball'} left at the bottom of the stroke{'' if rc.TURRET_RETRACTS else ', and the ball ≥ ' + n(rc.BALL_REST_CLEAR*1000,0) + ' mm off the ground once the bag has settled and cooled'}.

| option | h₀ mm | vent mm | bag g | pad g | stroke mm | η | mass kg |
|---|---:|---:|---:|---:|---:|---:|---:|
| (a) turret qualified, rides {n(rc.TURRET_PROUD*1000,0)} mm proud{' (**adopted**)' if adopt_a else ''} | {n(rc.AIRBAG_H0_QUALIFY*1000,0)} | {n(abq['d_v']*1000,0)} | {n(abq['n_bag'],2)} | {n(abq['n_pad'],2)} | {n(abq['stroke']*1000,0)} | {n(abq['eta'],2)} | {n(mQ,3)} incl. {rc.NOSE_SKID_MASS:.2f} crush block |
| (b) turret retracted{' (**adopted**)' if not adopt_a else ''} | {n(rc.AIRBAG_H0_RETRACT*1000,0)} | {n(abr['d_v']*1000,0)} | {n(abr['n_bag'],2)} | {n(abr['n_pad'],2)} | {n(abr['stroke']*1000,0)} | {n(abr['eta'],2)} | {n(mR,3)} incl. {rc.RETRACT_MASS:.2f} mechanism (+ {n(rc.M_BLISTER,3)} blister in the pod) |
| (b) with a burst patch and fixed orifice | {n(rc.AIRBAG_H0_ORIFICE*1000,0)} | {n(abo['d_v']*1000,0)} | {n(abo['n_bag'],2)} | {n(abo['n_pad'],2)} | {n(abo['stroke']*1000,0)} | {n(abo['eta'],2)} | {'closes' if orifice_closes else 'does not close'} |

A fixed orifice gives a force that decays as v² and the aircraft arrives at the crush pad at {n(abo['v_end'],1)} m/s; the sprung relief flap holds the pressure and closes at {n(ab['n_peak'],2)} g on {n(ab['stroke']*1000,0)} mm, against layer 2's energy-method {n(sd.airbag_stroke()*1000,0)} mm at an assumed η {sd.AIRBAG_ETA:.2f}. The bag height is solved so that R-REC-3's acceptance holds at every condition in the table below (v1 sized it at layer 1's mass on a standard day, and that bag {'bottoms' if rc.AIRBAG_V1_BOTTOMS else 'does not bottom'} at the converged mass — A-29). The hot-high row costs {n((rc.AIRBAG_H0_ADOPTED-rc.AIRBAG_H0_NO_HOT_HIGH)*1000,0)} mm and {n(rc.DM_BAG_HOT_HIGH,3)} kg and is adopted; the bag then holds recovery fields up to {n(rc.H_RECOVERY_MAX_ISA,0)} m on a standard day and {n(rc.H_RECOVERY_MAX_HOT,0)} m at ISA{pd.DT_HOT:+.0f} (R-REC-11).

| condition | peak g | stroke mm | end of stroke mm | bottomed |
|---|---:|---:|---:|---|
{corner_rows}

**A-50, the turret decision priced both ways.** `isr` finds no retract into layer 1's {n(pd.D_POD_EQ*1000,0)} mm section (deficit {n(rc.isr.RETRACT['deficit']*1000,0) if rc.HAVE_ISR else 'n/a'} mm); one fits a {n(rc.isr.BLISTER['D']*1000,0) if rc.HAVE_ISR else 'n/a'} mm turret-well blister (loft's turret section).

| | (a) no retract | (b) retract + blister | (b) − (a) |
|---|---:|---:|---:|
| bag height, mm | {n(rc.AIRBAG_H0_QUALIFY*1000,0)} | {n(rc.AIRBAG_H0_RETRACT*1000,0)} | {(rc.AIRBAG_H0_RETRACT-rc.AIRBAG_H0_QUALIFY)*1000:+.0f} |
| recovery row + blister shell, kg | {n(rc.M_OPT_A,3)} | {n(rc.M_OPT_B,3)} | {rc.DM_A50_B_MINUS_A:+.3f} |
| C_D·A through pd's polar, cm² | 0 | {n(rc.DCDA_B*1e4,1)} | {rc.DCDA_B*1e4:+.1f} |
| on station (pd's mission, own mass), h | {n(rc.T_ONSTATION_A,3)} | {n(rc.T_ONSTATION_B,3)} | {rc.DT_A50_B_MINUS_A:+.3f} |
| turret peak landing g | {n(abq['n_peak'],2)} | {n(abr['n_peak'],2)} | {abr['n_peak']-abq['n_peak']:+.2f} |

Landing risk: in (a) the ball is {n(rc.BALL_CLEAR_STROKE_A*1000,0)} mm clear at the bottom of the stroke and {n(rc.BALL_CLEAR_REST_A*1000,0)} mm once the resealed bag has cooled (worst corner), touching only at {n(rc.PITCH_BALL_A_DEG,0)}° nose-down; the worst-corner turret load is {n(rc.TURRET_G_LAND_A,2)} g against the {rc.GIMBAL_G_LAND:.0f} g class limit, and the turret is qualified to {rc.GIMBAL_G_LAND*rc.SF_ULT:.0f} g on its mount (R-ISR-5). In (b) a retract that fails to stow in its {n(rc.T_STOW,0)} s puts the ball into the ground at {n(rc.V_BALL_STRIKE_B,2)} m/s on a bag sized for a stowed turret. **Adopted: {'(b) retract' if rc.TURRET_RETRACTS else '(a) no retract'}** ({rc.TURRET_RETRACTS_SRC}); {'isr and rec agree' if rc.A50_CONSISTENT else 'the trade here does NOT support it'}. The bag grows {rc.DH_BAG_A50*1000:+.0f} mm and {rc.DM_BAG_A50:+.3f} kg for the proud ball{'' if rc.TURRET_RETRACTS else ' and the ' + format(rc.RETRACT_MASS, '.2f') + ' kg retract is removed'}. Inflation: a {n(rc.BLOWER_MASS*1000,0)} g blower for {n(inf['m_air']*1000,0)} g of air; CO2 would be {n(inf['m_cartridges']*1000,0)} g of cartridges and is at {rc.CO2_VP_MINUS40_MPA/rc.CO2_VP_PLUS20_MPA:.0%} of its vapour pressure at {pd.T_AMB_MIN:+.0f} °C. The pack: {n(pd.PACK_MASS,2)} kg at {n(n_land,2)} g is {n(n_land*pd.PACK_MASS*pd.G0*rc.SF_ULT/1000,2)} kN ultimate down — above USAR.561's {sd.N_CRASH_DOWN:.1f} g, so **the landing sizes the pack retention vertically** (R-REC-6), while layer 2's {n(sd.SF_ULT*sd.N_CRASH_FWD*pd.PACK_MASS*pd.G0/1000,2)} kN forward case stands. A landing with no bag is {n(rc.no_bag_landing(M, rc.V_SINK),0)} g; nothing closes that but the bag's reliability (R-REC-7).

### 5. Where it lands

From station ({n(rc.H_AGL_DESIGN,0)} m AGL) the descent takes {n(d_st['t']/60,1)} min through the density profile ({n(rc.V_SINK_STATION,2)} m/s at the top). Wind: a 1/7 power law to {n(rc.WIND_H_BL,0)} m, then linear to the station-height wind ({rc.WIND_TOP_RATIO:.0f} × V10, or a stated {rc.WIND_UPPER_STATED:.0f} m/s).

| surface wind m/s | wind at {n(rc.H_AGL_DESIGN,0)} m | footprint from station km | with {rc.WIND_UPPER_STATED:.0f} m/s aloft km | nominal ({rc.H_DEPLOY_NOM:.0f} m) footprint m |
|---:|---:|---:|---:|---:|
{wind_rows}

An emergency recovery from station is a kilometres-scale footprint; **the nominal recovery is not from station**. It glides down and deploys level at V_C at **{rc.H_DEPLOY_NOM:.0f} m AGL** over the site. Integrated minimum deployment altitudes with a {rc.H_DEPLOY_MARGIN_FRAC:.0%} + {rc.H_DEPLOY_MARGIN_ABS:.0f} m margin: **{n(rc.H_MIN_UPSET,0)} m AGL** from a V_D upset ({n(rc.FLY_VD['h_loss_total'],0)} m lost in {n(rc.FLY_VD['t_total'],1)} s), {n(rc.H_MIN_CRUISE,0)} m from level cruise. It is the only published deployment floor: layer 2 deleted its placeholder (A-30). Landing wind limit {n(rc.V_LAND_WIND_LIMIT_RULE*rc.V_SINK,1)} m/s at {rc.WIND_H_REF:.0f} m for a bag-first landing (R-REC-8); the canopy release at touchdown is what stops the aircraft being dragged above it.

### 6. Recovery mass, the delta, and the CG (R-SD-REC-MASS)

| item | kg |
|---|---:|
{item_rows}
| **recovery system, adopted ({'retract' if rc.TURRET_RETRACTS else 'no retract'})** | **{n(rc.M_REC,3)}** |
| (other option: {'no retract' if rc.TURRET_RETRACTS else 'retract; blister shell in the pod not included'}) | {n(rc.M_REC_QUALIFY if rc.TURRET_RETRACTS else rc.M_REC_RETRACT,3)} |
| layer 1's row `{rc.REC_ROW_NAME}` (REC_FRAC {pd.REC_FRAC:.3f} × {n(pd._SIZED['m'],2)}) | {n(rc.REC_ROW_L1_MASS,3)} |
| **delta** | **{rc.DELTA_REC:+,.3f}** ({rc.DELTA_REC/rc.REC_ROW_L1_MASS:+.0%}) |

The parachute assembly sits in the dorsal bay at x {n(rc.REC_ROW_L1_X,3)}, the airbag on the belly at x {n(rc.X_BAG,3)}, the {'retract' if rc.TURRET_RETRACTS else 'turret crush block'} at the turret. Against layer 1's rows (A-50): recovery {rc.DELTA_REC:+.3f} kg, gimbal ({n(rc.GIMBAL_ROW_L1,3)} kg) {rc.DM_GIMBAL_ROW_A50:+.3f} kg, pod structure {rc.DM_POD_ROW_A50:+.3f} kg. Through `pd.statement()` the full-set CG moves from {pd.cg_frac(pd.statement()[1]):.2%} to {pd.cg_frac(pd.statement(rc.mass_rows_with_rec())[1]):.2%} MAC and the six-fit envelope becomes {min(fits):.2%}..{max(fits):.2%} (layer 1: {sd.CG_FWD:.2%}..{sd.CG_AFT:.2%}); aft static margin {x_np-max(fits):.2%} against the {pd.SM_GATE:.0%} gate.

| fit | kg | CG | SM |
|---|---:|---:|---:|
{cg_rows}

The recovery fraction at the fixed point is {rc.M_REC/rc.M_TOTAL_REC:.4f} of the suspended mass against layer 1's REC_FRAC {pd.REC_FRAC:.4f}; `mass` composes the layer-3 rows and re-closes the aircraft on it.

### RE-BASELINE 2 convergence

Layer 1 now carries this file's v1 recovery fraction as a cited snapshot. Re-derived on this aircraft (tolerance {rc.CONV_TOL_FRAC:.0%}, outer airbag → parachute → schedule loop {'converged' if rc.OUTER_CONVERGED else 'not converged'} in {rc._OUTER} passes):

| quantity | rec | snapshot | delta | relative | verdict | snapshot basis |
|---|---:|---:|---:|---:|---|---|
{conv_rows}

Layer 1's row multiplies REC_FRAC by the sized mass ({n(pd._SIZED['m'],3)} kg), not the frozen MTOW ({n(pd.MTOW,3)} kg): {n(abs(rc.ROW_BASIS_GAP),3)} kg of the {rc.DELTA_REC:+.3f} kg delta against the row is that basis, not the recovery system (UPSTREAM FINDING). A-29 {'closed' if all(c[1]['n_peak'] <= rc.GIMBAL_G_LAND and not c[1]['bottomed'] for c in rc.AIRBAG_CORNERS) else 'open'}; A-50 {'closed (isr and rec agree on TURRET_RETRACTS = ' + str(rc.TURRET_RETRACTS) + ')' if rc.A50_CONSISTENT and rc.HAVE_ISR else 'open'}; A-30 closed; A-31 {rc.A31_STATUS}.

### 7. Requirements

R-SD-REEF, R-SD-REC-MASS and R-SD-GIMBAL-LAND are closed by design and decision as above. Issued here: **R-REC-1** (cross-canopy reefing drop test, acceptance ≤ {n(rc.F_PEAK_LIMIT/1000,2)} kN), **R-REC-2** (the gimbal's shock rating below {n(n_land,1)} g re-opens the bag), **R-REC-3** (airbag drop test{'' if rc.TURRET_RETRACTS else ' with the turret deployed'} at {pd.T_AMB_MIN:+.0f} and {pd.T_AMB_MAX:+.0f} °C and at the mountain field on a standard and a hot day, ≤ {rc.GIMBAL_G_LAND:.0f} g, no bottoming{'' if rc.TURRET_RETRACTS else ', ball ≥ ' + n(rc.BALL_REST_CLEAR*1000,0) + ' mm clear at rest'}), **R-REC-4** (prop stopped and confirmed before launch, sequence ≤ {rc.T_SEQ:.1f} s), **R-REC-5** (a full-section bay of ≥ {n(rc.BAY['L_press']*1000,0)} mm behind the root TE, pressure-packed), **R-REC-6** (pack retention vertical case = the landing), **R-REC-7** (redundant inflation), **R-REC-8** (landing wind limit), **R-REC-9** (deployment floors {n(rc.H_MIN_UPSET,0)} / {rc.H_DEPLOY_NOM:.0f} m AGL), **R-REC-10** (bridle path clear of the empennage), **R-REC-11** (recovery envelope: fields up to {n(rc.H_RECOVERY_MAX_HOT,0)} m at ISA{pd.DT_HOT:+.0f}). The listing carries each with its acceptance number.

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
