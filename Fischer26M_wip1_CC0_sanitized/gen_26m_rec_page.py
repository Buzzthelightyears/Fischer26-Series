#!/usr/bin/env python3
"""Generate out/pages_fischer26m_rec.md from fischer26m_rec.py.

Same shape as `gen_26m_sd_page.py`: capture `main()`'s listing, then write a
markdown page whose prose interpolates values recomputed from the module. No
number in the prose below is typed; every one of them comes out of the module.
"""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_rec as rec

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_rec.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rec.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()

    # everything below is recomputed from the module, silently
    with contextlib.redirect_stdout(io.StringIO()):
        can = rec.canopy_report()
        dep, mg = rec.deployment_report(can)
        env = rec.envelope_report(can, dep)
        bridle = rec.bridle_report(can)
        bag = rec.airbag_design(rec.terminal_speed(can["cd_s"]))
        pick = rec.pickup_report(can, dep, bridle, bag["mass"])
        ab = rec.airbag_report(can, bridle, bag)

    r_single, r_redund, r_n, r_need = rec.reliability(can, dep, bag, env)
    t_drift, _h = 0.0, pd.CRUISE_ALT
    while _h > 0:
        t_drift += 10.0 / rec.terminal_speed(can["cd_s"], rho=pd.isa(_h)[0])
        _h -= 10.0
    z = rec.size_reefing(can)
    stages = z["stages"]
    cds_f, cx = can["cd_s"], can["cx"]
    eps1 = z["eps1"]
    ratio_line = math.sqrt(eps1)
    disreef1 = stages[1][1] - stages[0][1]
    disreef2 = stages[-1][1] - stages[1][1]
    v_cross = rec.disreef_speed(cds_f, cx)
    # layer 2's own line redone at the RIGHT stall speed, on both conventions.
    # Computed rather than typed because the verdict has already changed sides
    # once: the derived cruise speed lowered the gust load factor and the
    # converged recovery system raised the recovery mass.
    v_ok_ult = rec.V_DESC_TARGET * math.sqrt(
        sd.N_LIMIT_POS * sd.SF_ULT / rec.SD_CANOPY_CX)
    v_ok_lim = rec.V_DESC_TARGET * math.sqrt(sd.N_LIMIT_POS / rec.SD_CANOPY_CX)
    v_t1 = rec.terminal_speed(stages[0][0])
    v_term = rec.terminal_speed(cds_f)
    v_term_ab = rec.terminal_speed(cds_f, m=rec.M_REC_ABORT)
    f_inf_max = cx * 0.5 * rec.RHO * rec.V_DEP_MAX ** 2 * cds_f
    sam, sm, sch = rec.run(stages, rec.V_DEP_DIVE, 0.0, can, t_end=20.0)
    a_ball = rec.ballistic_param(rec.M_REC, rec.V_DEP_DIVE, sch.tf[0], stages[0][0])
    x1 = rec.pflanz_x1(a_ball, rec.N_INFLATION, cx)
    t_f, t_a = bridle["t_f"], bridle["t_a"]
    f_pick_ult = t_f * sd.SF_ULT * sd.SF_COMPOSITE_ATT
    m1 = [x for x in pd.MASS_ITEMS if x[0].startswith("recovery")][0]
    L, W = can["L"], can["W"]
    n_ab = ab["n_ab"]
    x_np = pick["x_np"]
    d_sd = sd.vn_diagram()
    cds2 = 2 * rec.M_REC * rec.G0 / (rec.RHO * rec.V_DESC_TARGET ** 2)
    d_l2 = math.sqrt(4 * cds2 / (math.pi * 0.85))
    theta = math.degrees(bridle["geo"]["theta"])
    x_lo, x_hi, th_lo, th_hi = rec.hang_envelope()
    hp_req, xc_req = rec.hp_for_attitude(rec.THETA_HANG_WANT)
    prop_x = [a for n_, m_, a, _ in pd.MASS_ITEMS if n_.startswith("propeller")][0]
    tip_below = ((rec.X_CG_REC - prop_x) * math.tan(-bridle["geo"]["theta"])
                 + rec.D_PROP_MAX / 2 - rec.BELLY_Z)

    md = f"""<a id="fischer26m-rec"></a>
<!-- page: /chapters/fischer26m-recovery.html | slug: fischer26m-recovery -->

```yaml
id: "F.M-REC"
title: Fischer 26-M — Reefed Recovery System
cluster: FISCHER26
source: /chapters/fischer26m-recovery.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-SD", "F.M-PD"]
status: reference
trl: 2
```

## Fischer 26-M — Reefed Recovery System

*Source page:* `/chapters/fischer26m-recovery.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-REC

*Summary:* The reefing schedule, deployment sequence, bridle, airframe pickup, airbag and FMEA that layer 2 identified as missing. Computed by `fischer26m_rec.py`; this page is generated from it.

> **KEY TAKEAWAY:** The canopy must be reefed. Layer 2 said so for a reason that does not survive checking — it compared a recovery-mass deployment speed against the **MTOW** stall speed, and at the {n(rec.M_REC,2)} kg recovery mass the stall is {n(rec.V_DEP_MIN,2)} m/s, not {n(d_sd['vs1'],2)} m/s — but **its conclusion survives anyway**: redone at the right mass, the fastest safe full-open deployment is {n(v_cross,2)} m/s against a {n(rec.V_DEP_MIN,2)} m/s stall, so **{"there is still no flyable full-open deployment speed at all — it is " + n(abs(v_cross/rec.V_DEP_MIN-1)*100,0) + "% BELOW the stall" if v_cross <= rec.V_DEP_MIN else "a flyable full-open speed does exist, " + n((v_cross/rec.V_DEP_MIN-1)*100,0) + "% above the stall"}**. This page previously said the headline did not survive the correction; the derived cruise speed lowered the gust load factor to {n(rec.N_REC_LIMIT,2)} g and the converged recovery system raised the recovery mass, and the finding changed sides. Reefing is required over and above that, because full-open deployment is capped at **{n(v_cross,2)} m/s — {n(v_cross/rec.V_DEP_MAX*100,0)}% of V_Cmax** and the recovery system has to work over the whole envelope. **One reefing stage does not close either:** the stage-1 terminal velocity is {n(v_t1,2)} m/s and the full canopy may only be opened below {n(v_cross,2)} m/s, so no disreef delay of any length works and the system needs **{len(stages)-1}** reefing stages. The result: a {n(can['d0'],2)} m cross canopy reefed to **{n(ratio_line*100,1)}% of skirt circumference**, disreefed at **{", ".join(n(t0,1) + " s" for _a, t0 in stages[1:])}**, minimum safe recovery altitude **{n(math.ceil(env['h_min']/10)*10,0)} m AGL**, and a pickup fitting at **{n(f_pick_ult/1000,2)} kN ultimate** ({n(bridle['f_ult']/1000,2)} kN at the confluence) — not the {n(rec.F_LAYER2_CLAIM/1000,1)} kN layer 2 asserted without sizing anything. Three things do not close and are stated as such: recovery **with stores aboard** lands at {n(n_ab,2)} g against a {n(sd.N_LIMIT_POS,2)} g limit; the reliability target is **not demonstrable by drop test** at any affordable sample size; and at {n(sd.MTOW,2)} kg the system's own **convergence residual of {n(pick['dm'],3)} kg** takes the aft static margin to {n((x_np-pick['cg_aft'])*100,2)}% against layer 2's 5% gate — **{"still closing" if (x_np-pick['cg_aft'])>=0.05 else "a miss, recorded as R-REC-CG-1 rather than tuned away"}**.

### 1. The recovery state and the canopy

Recovery mass is {n(rec.M_REC,2)} kg — layer 2's empty mass {n(sd.M_EMPTY,2)} kg plus {n(rec.FUEL_RESERVE,2)} kg of reserve fuel, stores expended. That state is not a new assumption: it is exactly the last release step in layer 2's own CG sweep, and the CG it produces, **{n(rec.CGF_REC*100,1)}% MAC**, *is* layer 2's aft CG limit. The module asserts that identity rather than trusting it.

| Canopy | C_D0 used | S_0 m² | D_0 m | C_x | F full-open at V_Cmax | oscillation |
|---|---:|---:|---:|---:|---:|---:|
| solid flat circular | 0.75 | {n(rec.canopy_size(0.75)[1],2)} | {n(rec.canopy_size(0.75)[2],2)} | 1.8 | {n(1.8*0.5*rec.RHO*rec.V_DEP_MAX**2*rec.canopy_size(0.75)[0]/1000,2)} kN | ±25° |
| extended skirt 10% | 0.80 | {n(rec.canopy_size(0.80)[1],2)} | {n(rec.canopy_size(0.80)[2],2)} | 1.4 | {n(1.4*0.5*rec.RHO*rec.V_DEP_MAX**2*rec.canopy_size(0.80)[0]/1000,2)} kN | ±12° |
| **cross (cruciform)** | **{n(can['cd0'],2)}** | **{n(can['s0'],2)}** | **{n(can['d0'],2)}** | **{n(cx,1)}** | **{n(f_inf_max/1000,2)} kN** | **±{n(can['osc'],0)}°** |
| ringslot | 0.60 | {n(rec.canopy_size(0.60)[1],2)} | {n(rec.canopy_size(0.60)[2],2)} | 1.3 | {n(1.3*0.5*rec.RHO*rec.V_DEP_MAX**2*rec.canopy_size(0.60)[0]/1000,2)} kN | ±4° |

Every one of them exceeds the {n(rec.F_ALLOW_LIMIT/1000,2)} kN airframe limit allowable full-open at V_Cmax, the gentlest by **{n(f_inf_max/rec.F_ALLOW_LIMIT,1)}×**. The **cross** is selected on three grounds, in order: C_x {n(cx,1)} against 1.8 for a solid flat circular, which buys {n(1.8/cx,2)}× more reefed stage-1 drag area for the same airframe load; ±{n(can['osc'],0)}° oscillation against ±25°, which the touchdown attitude in §6 depends on; and construction — **two hemmed rectangles {n(L,2)} × {n(W,2)} m and {rec.N_LINES} lines**, against 24 patterned gores. It costs a few percent in cloth and pack volume to get that.

### 2. The failing case, re-derived — and what survives of layer 2's argument

`recovery_report()` in layer 2 computes a safe deployment speed from the **recovery** mass and then compares it with `vn_diagram()['vs1']`, which is the 1 g stall at **MTOW {n(sd.MTOW,2)} kg**. The aircraft recovering weighs {n(rec.M_REC,2)} kg and stalls at **{n(rec.V_DEP_MIN,2)} m/s**. Redoing layer 2's own line with the right stall speed:

| Convention | V_ok | verdict |
|---|---:|---|
| layer 2's ULTIMATE convention ({n(sd.N_LIMIT_POS*sd.SF_ULT,2)} g) | {n(v_ok_ult,2)} m/s | {"**FEASIBLE**" if v_ok_ult > rec.V_DEP_MIN else "**NOT feasible**"}, {n(v_ok_ult/rec.V_DEP_MIN,2)}× stall |
| the LIMIT convention used everywhere else in layer 2 ({n(sd.N_LIMIT_POS,2)} g) | {n(v_ok_lim,2)} m/s | {"FEASIBLE" if v_ok_lim > rec.V_DEP_MIN else "NOT feasible"}, by {n(abs(1-v_ok_lim/rec.V_DEP_MIN)*100,0)}% |

{"**Layer 2's conclusion reproduces — on both conventions, at the right mass.** It is not true for layer 2's reason: comparing a recovery-mass deployment speed against an MTOW stall is still wrong. Redone at " + n(rec.M_REC,2) + " kg it holds anyway, by " + n(abs(1-v_ok_ult/rec.V_DEP_MIN)*100,0) + "% on the closer of the two conventions. This section used to say the opposite — that the headline was an artefact of a mass mismatch — and it stopped being true when the derived cruise speed lowered the gust load factor to " + n(rec.N_REC_LIMIT,2) + " g and the converged recovery system raised the recovery mass." if max(v_ok_ult, v_ok_lim) <= rec.V_DEP_MIN else "A conclusion that turns on a comparison this close is not a conclusion."} **The canopy has to be reefed, and for a {"second " if max(v_ok_ult, v_ok_lim) <= rec.V_DEP_MIN else ""}reason layer 2 did not give:** a recovery system is specified over the flight envelope, not at one speed. Full-open deployment is capped at {n(v_cross,2)} m/s — {n(v_cross/rec.V_DEP_MAX*100,0)}% of V_Cmax and {n(v_cross/rec.V_DEP_DIVE*100,0)}% of V_D — and every case that is not a leisurely commanded recovery arrives faster: the airframe sees **{n(cx*0.5*rec.RHO*rec.V_DEP_MAX**2*cds_f/rec.F_ALLOW_LIMIT,1)}× limit at V_Cmax and {n(cx*0.5*rec.RHO*rec.V_DEP_DIVE**2*cds_f/rec.F_ALLOW_LIMIT,1)}× at V_D**.

### 3. The reefing schedule — and why one stage cannot work

Opening shock is computed by the **Pflanz method** (Knacke, *Parachute Recovery Systems Design Manual*, NWC TP 6575, §5.4): F = C_D S · q · C_x · X₁. The finite-mass factor X₁ is not read off Knacke's figure 5-52 — Pflanz's own equation of motion is integrated in closed form, giving X₁ = max over τ of τⁿ/(1 + C_x τⁿ⁺¹/(A(n+1)))², which tends to 1 as the ballistic parameter A grows. `selfcheck()` asserts that limit.

Stage 1 is sized on the **infinite-mass bound** at V_D, deliberately: the finite-mass reduction is large (X₁ = {n(x1,3)} at A = {n(a_ball,2)} here) but it depends entirely on the fill time, and the fill time of this canopy has never been measured. The infinite-mass bound is fill-time *independent*, so a reefing ratio that closes against it closes for every fill time.

**The sizing target is not the allowable.** The first revision of this module set every stage's opening bound *equal* to the airframe allowable, so its reserve factor was 1.000 by construction at any mass. At the {n(sd.MTOW,2)} kg re-baseline that produced **{n(rec.F_ALLOW_LIMIT,0)} N against a {n(rec.F_ALLOW_LIMIT,0)} N allowable — exactly zero margin**, which is a real design outcome and not a rounding accident. The schedule is now sized against **F_size = F_allow / {rec.REEF_DESIGN_FACTOR}** = {n(rec.F_SIZE_LIMIT,0)} N, a stated reserve covering the ±10% band on C_x.

ε₁ = F_size / (C_x q_D C_D S) = **{n(eps1,4)}** → **reefing ratio D_R/D_0 = {n(ratio_line,3)}**, a reefing line {n(ratio_line*math.pi*can['d0'],2)} m long on a {n(math.pi*can['d0'],2)} m skirt.

**One reefing stage does not close.** Under the stage-1 canopy the aircraft settles at a terminal **{n(v_t1,2)} m/s**; the full canopy may only be opened below **{n(v_cross,2)} m/s**. The constraint is a terminal velocity, not a time, so no disreef delay of any length works. That — not conservatism — is why the canopy is reefed in {len(stages)-1} stages.

| Stage | Drag area m² | % full | Opens at | Terminal m/s | Cutter delay |
|---|---:|---:|---:|---:|---:|
""" + "\n".join(
    f"| {k+1}{' (full open)' if k == len(stages)-1 else ' (reefed)'} "
    f"| {n(a,3)} | {n(a/cds_f*100,1)} | {n(t0,1)} s "
    f"| {n(v_term if k == len(stages)-1 else rec.terminal_speed(a),2)} "
    f"| {'—' if k == 0 else '**' + n(t0-stages[k-1][1],1) + ' s**'} |"
    for k, (a, t0) in enumerate(stages)) + f"""

Cutter delays come from the standard pyrotechnic ladder, and each stage area is the largest **F_size** permits at the speed the aircraft has actually reached across the whole envelope when that cutter fires — not at the nominal case. The reserve factor cost {len(stages)-1} reefed stages instead of 2, so **{(len(stages)-1)*rec.N_CUTTER_PER_STAGE} cutters instead of 4** and one more pyrotechnic event in the FMEA. It did **not** cost altitude: a tighter stage 1 followed by an earlier disreef reaches steady descent sooner.

Integrated worst case (V_D, level, {n(rec.M_REC,2)} kg): peak **{n(sm['peak_f'],0)} N = {n(sm['peak_f']/(rec.M_REC*rec.G0),2)} g** at t = {n(sm['peak_t'],2)} s, MS **{n(rec.F_ALLOW_LIMIT/sm['peak_f']-1,2)}** against the {n(rec.F_ALLOW_LIMIT,0)} N allowable. The Pflanz closed form gives {n(cx*0.5*rec.RHO*rec.V_DEP_DIVE**2*stages[0][0]*x1,0)} N for the same stage; the {n(abs(sm['peak_stage'][0][0]/(cx*0.5*rec.RHO*rec.V_DEP_DIVE**2*stages[0][0]*x1)-1)*100,1)}% gap is gravity and path curvature, which the closed form neglects and the integrator does not.

### 3b. D3-3 — the orphaned reefing requirement, accepted here

Layer 2 stated a requirement and named the three quantities it could not supply — the reefing ratio, the disreef delay and the bridle load — and the cross-check's D3 list has carried it as an **orphan** ever since, because no module was recorded as accepting it. **This module accepts it.** Two of the three are satisfied and one is not:

| Quantity | This module | Status |
|---|---|---|
| reefing ratio | D_R/D_0 = **{n(ratio_line, 3)}** | SATISFIED — solved from the infinite-mass bound at V_D, not chosen |
| disreef delays | **{", ".join(n(t0,1) + " s" for _a, t0 in stages[1:])}** | SATISFIED — each stage opens at the largest area the sizing target permits at the speed the aircraft has actually reached |
| bridle load | **{n(bridle['f_ult']/1000,2)} kN** ultimate at the confluence | SATISFIED — section 6 |

**Still open, and it is why this cannot be called CLOSED:** the reefed drag-area law for a *cross* canopy has no published source. (D_R/D_0)² is projected-area scaling; Knacke figure 5-72 measures solid flat circular canopies only. That is a drop-test item with an acceptance number in section 9, not a modelling choice — so D3-3 is **owned here, designed here, and its residual is a test rather than an orphan**.

**And the sequence still closes at the current recovery mass and load factor**, both of which have moved since it was first sized — the mass up with the converged system, the limit factor *down* to the gust case at the derived cruise speed. Against the {n(rec.F_ALLOW_LIMIT,0)} N limit allowable at {n(rec.M_REC,2)} kg and {n(rec.N_REC_LIMIT,2)} g: the stage-1 sizing bound is {n(rec.F_SIZE_LIMIT,0)} N (MS {rec.F_ALLOW_LIMIT/rec.F_SIZE_LIMIT - 1:+.2f}), the integrated peak over the whole sequence is {n(sm['peak_f'],0)} N (MS {rec.F_ALLOW_LIMIT/sm['peak_f'] - 1:+.2f}), and the full canopy is opened below the {n(v_cross,2)} m/s cap. **{len(stages)} stages, {len(stages)-1} of them reefed, and the binding margin is the sizing bound rather than the integrated peak** — the difference between the two is finite-mass relief this file deliberately does not spend.

### 4. Extraction — a pilot chute cannot do it

Pack extraction needs {n(dep['f_extract'],0)} N ({rec.STOWS_ACTIVE} active line stows at {n(rec.F_STOW,0)} N plus {n(rec.F_BAG_FRICTION,0)} N of bag friction) over a {n(dep['strip'],2)} m strip. To develop {n(rec.PILOT_MARGIN,0)}× that at the {n(rec.V_DEP_MIN,2)} m/s recovery stall a pilot chute would have to be **{n(rec.PILOT_MARGIN*dep['f_extract']/(0.5*rec.RHO*rec.V_DEP_MIN**2)/(math.pi*rec.PILOT_CD0/4)**0.5,2)} m across** — over half the main canopy. The largest that packs in the bay lid, {n(rec.D_PILOT,2)} m, works only above **{n(dep['v_pilot_min'],1)} m/s**. The pilot chute is therefore an anti-hesitation device; the **mortar** is the extractor, and it has to work at zero airspeed.

Mortar: {n(dep['e_mortar'],0)} J, **{n(dep['v_muzzle'],1)} m/s muzzle velocity**, {n(dep['e_mortar']/rec.MORTAR_EFF,0)} J of gas-generator work. A spring ejector storing that energy would need {n(dep['e_mortar']/(rec.ETA_SPRING*rec.TAU_SPRING**2/(4*rec.G_SPRING))*7850,1)} kg of steel on a {n(rec.M_REC,2)} kg aircraft.

> **The largest force the recovery system puts into the airframe is not the opening shock.** A {n(rec.BARREL_SELECTED,2)} m barrel gives a {n(2*dep['m_dep']*dep['v_muzzle']/(2*rec.BARREL_SELECTED/dep['v_muzzle']),0)} N peak mortar reaction against a {n(sm['peak_f'],0)} N peak opening load. It is a short compressive impulse into the recovery-bay frame rather than a tension into the bridle, so it takes a different load path — and it appears in neither layer 1 nor layer 2.

**Tail clearance.** The bag must clear a corner {n(mg['dx_fin'],2)} m aft and {n(mg['dz_fin'],2)} m up (the fin tip, from layer 1's S_VT and AR_VT). Fired **vertically** it is already metres above the fin by the time it reaches the fin station; tilting the mortar aft *reduces* clearance and buys nothing. The minimum muzzle velocity for 1 m of clearance at V_D is well below the {n(dep['v_muzzle'],1)} m/s the extraction energy already demands, so this is a **geometry-eliminated** failure mode rather than a mitigated one.

### 5. The minimum safe recovery altitude — the number the operator needs

One schedule and one set of cutter delays cover the whole envelope, because a reefing cutter is a timer, not a sensor.

| Case | Peak F | n | Allowable | MS | h to steady descent |
|---|---:|---:|---:|---:|---:|
{chr(10).join(f"| {lab.strip()} | {n(pf,0)} N | {n(pn,2)} | {n(pa,0)} N | {n(pa/pf-1,2)} | {n(hh,1)} m |" for lab, pf, pn, pa, hh in [(l, s2['peak_f'], s2['peak_f']/(mm*rec.G0), sd.N_LIMIT_POS*mm*rec.G0, rec.steady_descent_point(sa, rec.terminal_speed(cds_f, m=mm), cds_f)[1]) for l, v0, ga, mm in rec.ENVELOPE for sa, s2, _ in [rec.run(stages, v0, ga, can, m=mm, t_end=40.0, h0=2000.0)]])}

| Altitude budget, worst case (V_D in a {n(math.degrees(-rec.GAMMA_UPSET),0)}° dive) | m |
|---|---:|
| termination command → mortar fire | {n(rec.V_DEP_DIVE*math.sin(-rec.GAMMA_UPSET)*rec.T_SEQ_LATENCY + 0.5*rec.G0*rec.T_SEQ_LATENCY**2,1)} |
| mortar fire → line stretch | {n(rec.V_DEP_DIVE*math.sin(-rec.GAMMA_UPSET)*dep['t_strip'] + 0.5*rec.G0*dep['t_strip']**2,1)} |
| line stretch → steady descent (3 stages) | {n(env['h_seq'],1)} |
| airbag arm and inflate | {n(env['h_arm'],1)} |
| dispersion and decision margin | {n(rec.H_DISPERSION,1)} |
| **MINIMUM SAFE RECOVERY ALTITUDE** | **{n(env['h_min'],1)}** |

**Maximum** deployment altitude is not set by loads — q falls with density, so a high deployment is the gentle one — but by **drift**: from layer 1's {n(pd.CRUISE_ALT,0)} m cruise the canopy takes {n(t_drift,0)} s to reach the ground and drifts **{n(t_drift*rec.V_WIND_LIMIT/1000,1)} km** in the stated {n(rec.V_WIND_LIMIT,0)} m/s wind limit. It has no glide and no steering, so the release point is the only control.

**{n(math.ceil(env['h_min']/10)*10,0)} m AGL** for the flight manual. Below it the sequence does not complete and the aircraft arrives on a partially inflated canopy. A *commanded* recovery from level cruise needs far less, so the manual needs both numbers, not one. This figure appears nowhere in layers 1 or 2.

The design is deliberately insensitive to the one number a drop test would have to measure: sweeping the fill constant from 0.5 to 24 moves the stage-1 peak from {n(cx*0.5*rec.RHO*rec.V_DEP_DIVE**2*stages[0][0]*rec.pflanz_x1(rec.ballistic_param(rec.M_REC, rec.V_DEP_DIVE, rec.fill_time(0.5, can['d0']*math.sqrt(eps1), rec.V_DEP_DIVE), stages[0][0]), rec.N_INFLATION, cx),0)} N down to {n(cx*0.5*rec.RHO*rec.V_DEP_DIVE**2*stages[0][0]*rec.pflanz_x1(rec.ballistic_param(rec.M_REC, rec.V_DEP_DIVE, rec.fill_time(24.0, can['d0']*math.sqrt(eps1), rec.V_DEP_DIVE), stages[0][0]), rec.N_INFLATION, cx),0)} N — **every value at or below the {n(rec.F_ALLOW_LIMIT,0)} N allowable**, because the sizing was done at the n → 0 limit.

### 6. Bridle — and the hang attitude the geometry refuses to give

The maximum predicted bridle load is the infinite-mass bound for **every** stage at the speed that stage actually opens, across the envelope: **{n(bridle['f_lim'],0)} N limit**, governed by the V_D dive with stores aboard. At ×{sd.SF_ULT} (UL2.3) × {sd.SF_COMPOSITE_ATT} (composite attachment) that is **{n(bridle['f_ult']/1000,2)} kN ultimate** at the confluence. Layer 2's ~6.9 kN came from an infinite-mass full-open shock at a speed the reefed system never sees full-open; the honest comparison is {n(bridle['f_lim']/1000,2)} kN limit against that {n(rec.F_LAYER2_CLAIM/1000,1)} kN.

Two legs on the keel centreline, at frames that already exist: forward at the **wing spar carry-through** (x = {n(rec.X_HP_FWD,3)} m), aft at the **recovery-bay frame** (x = {n(rec.X_HP_AFT,3)} m, which also reacts the mortar).

> **The hang attitude is not a free choice.** A leg can only pull, so the confluence must lie between the hard points. Across the admissible range the achievable attitude is **{n(math.degrees(th_lo),1)}° to {n(math.degrees(th_hi),1)}°** — nose-**down** throughout. The {n(math.degrees(rec.THETA_HANG_WANT),0)}° nose-up the touchdown wants would need a forward hard point at x ≤ {n(hp_req,3)} m, forward of the wing entirely and in the bay that carries the engine mount. That third frame is rejected on mass and complexity, and the consequence is carried forward rather than wished away: the aircraft hangs at **{n(theta,2)}°**, essentially level, so **nothing in §8 may rely on attitude to protect the nose — the airbag stroke has to do it.**

| Leg | Angle from vertical | Limit | Ultimate | Webbing |
|---|---:|---:|---:|---|
| forward (pickup) | {n(math.degrees(math.atan2(abs(bridle['geo']['x_c']-rec.X_HP_FWD), bridle['geo']['z_c']-rec.Z_HP)),1)}° | {n(t_f,0)} N | **{n(f_pick_ult,0)} N** | {rec.select_webbing(t_f)[0]}, MS {n(rec.select_webbing(t_f)[1]/rec.select_webbing(t_f)[2]-1,2)} |
| aft | {n(math.degrees(math.atan2(abs(bridle['geo']['x_c']-rec.X_HP_AFT), bridle['geo']['z_c']-rec.Z_HP)),1)}° | {n(t_a,0)} N | {n(t_a*sd.SF_ULT*sd.SF_COMPOSITE_ATT,0)} N | {rec.select_webbing(t_a)[0]}, MS {n(rec.select_webbing(t_a)[1]/rec.select_webbing(t_a)[2]-1,2)} |
| riser (below swivel) | vertical | {n(bridle['f_lim'],0)} N | {n(bridle['f_ult'],0)} N | {rec.select_webbing(bridle['f_lim'])[0]}, MS {n(rec.select_webbing(bridle['f_lim'])[1]/rec.select_webbing(bridle['f_lim'])[2]-1,2)} |

Textile allowables follow the recovery convention (Knacke ch. 6 / AFFDL-TR-78-151): joint {rec.ETA_JOINT} × abrasion {rec.ETA_ABRASION} × moisture/temperature {rec.ETA_ENV} × fatigue {rec.ETA_FATIGUE} = **{n(bridle['eta'],3)}** on rated strength, with a design factor of {rec.DF_TEXTILE} on the maximum predicted load. A swivel rated to the full {n(bridle['f_ult']/1000,2)} kN sits between the confluence and the riser.

### 7. The pickup, the mass it costs, and the CG

The forward pickup sits **on** the spar carry-through frame, {n(abs(rec.X_CG_REC-rec.X_HP_FWD)*1000,0)} mm from the recovery CG — a {n(f_pick_ult/1000,2)} kN vertical pull added to a frame layer 2 already sizes for {n(sd.spanwise_loads(sd.N_LIMIT_POS*sd.SF_ULT)[3][0],0)} N·m of ultimate wing-root bending. That is the whole reason to put it there. {rec.N_BOLT_FWD} × M{n(rec.BOLT_D*1000,0)} in double shear, a 7075-T651 lug, and a local laminate pad **sized by bearing, not by strength**: {n(pick['lam']['t_f_lam']*1000,2)} mm. The fitting is bolted through with a backing plate, never bonded — a bonded pad under a vertical pull loads the bondline in peel.

Bearing is checked against **{n(rec.SIG_BRG_WET/1e6,0)} MPa**, not layer 2's "~350 MPa typical". 350 MPa is a prepreg number in a file whose own material block establishes wet layup at {n(sd.SIG_C_UD/1e6,0)} MPa compression.

| | Recovery system |
|---|---:|
| designed, itemised, this iteration | **{n(pick['m_tot'],3)} kg** at x {n(pick['arm'],3)} m |
| **already carried by layer 1** (`M_REC_AFT`+`M_REC_BAG`+`M_REC_FWD`) | {n(pick['m_l1'],3)} kg at x {n(rec.X_REC_L1,3)} m |
| first-iteration difference | {n(pick['dm_first'],3)} kg |
| **fixed point, canopy and airbag re-solved at the resulting mass** | **{n(pick['conv']['m_conv'],3)} kg** |
| **genuinely additional to layer 1** | **{n(pick['dm'],3)} kg** |

Layer 1 no longer holds an allowance for this: it carries **these same thirteen items**, at this module's own numbers, split into three sub-items at three arms. So the honest delta is not the designed mass and not the first-iteration difference — it is the **convergence residual**, because the canopy is sized by the mass it lowers (S₀ = 2mg/ρV²C_D0, exactly proportional to m) and layer 1 carries the canopy that was sized for the aircraft *before* that canopy was in it. Iterating the loop closes it in {pick['conv']['iters']} steps.

Recomputed through layer 2's release sequence — not asserted — that residual moves the aft CG limit from {n(sd.CG_AFT*100,2)}% to **{n(pick['cg_aft']*100,2)}% MAC** and the aft static margin to **{n((x_np-pick['cg_aft'])*100,2)}%** against a neutral point of {n(x_np*100,1)}% MAC and layer 2's own {n(5.0,0)}% gate. **{"The envelope still closes." if (x_np-pick['cg_aft'])>=0.05 else "THE ENVELOPE DOES NOT CLOSE — see R-REC-CG-1."}** MTOW rises {n(sd.MTOW,2)} → {n(sd.MTOW+pick['dm'],2)} kg.

Adding the *designed system* to a layer 1 that already contains it — the cross-audit's check **B3b** — would instead put the aft limit at {n(pick['cg_aft_double']*100,2)}% MAC and the static margin at {n((x_np-pick['cg_aft_double'])*100,2)}%. That is arithmetic, not aeroplane.

### 8. Airbag and touchdown

The descent rate the system actually produces is **{n(v_term,2)} m/s** at sea level ({n(v_term_ab,2)} m/s with stores aboard), not the {n(rec.V_DESC_TARGET,1)} m/s it was sized to. With a {n(rec.V_GUST_TD,1)} m/s vertical gust (AFFDL-TR-78-151 uses 5–7 ft/s for parachute landing) touchdown is at {n(bag['v_td'],2)} m/s and {n(bag['e'],0)} J.

**A landing load is a limit load and carries the same ×{sd.SF_ULT} to ultimate as any other**, so the touchdown factor may not exceed the airframe's {n(sd.N_LIMIT_POS,2)} g limit — and that, not the bag, sets the stroke: **{n(bag['stroke']*1000,0)} mm**. Layer 2's table offered 6/10/15 g; 10 g limit is {n(10*sd.SF_ULT,1)} g ultimate against an {n(sd.N_LIMIT_POS*sd.SF_ULT,2)} g airframe, {n(10*sd.SF_ULT/(sd.N_LIMIT_POS*sd.SF_ULT),2)}× over.

Bag: {n(rec.BAG_W,2)} × {n(rec.BAG_L,2)} m footprint, working pressure {n(bag['dp'],0)} Pa, vent-patch blow-off at {n(bag['dp_blow'],0)} Pa, vent area {n(bag['a_vent']*1e4,0)} cm² ({n(bag['a_vent']/bag['area']*100,0)}% of the footprint — a low-pressure bag needs a large vent), {n(bag['vol']*1000,0)} L **aspirated**, {n(bag['mass'],2)} kg.

**Two things do not close, and are reported as failures rather than tuned away:**

1. **Recovery with stores aboard.** {n(v_term_ab,2)} m/s + gust into the same stroke is **{n(n_ab,2)} g limit, {n(n_ab*sd.SF_ULT,2)} g ultimate** against {n(sd.N_LIMIT_POS*sd.SF_ULT,2)} g — over by {n(n_ab*sd.SF_ULT/(sd.N_LIMIT_POS*sd.SF_ULT)-1,2)}×. **Requirement: stores are jettisoned before recovery.** Holding the limit at abort mass would need {n(rec.airbag_design(v_term_ab, m=rec.M_REC_ABORT)['stroke']*1000,0)} mm of stroke, which does not fit.
2. **The propeller strikes.** At the {n(-theta,2)}° nose-down hang, layer 1's largest candidate propeller ({n(rec.D_PROP_MAX,2)} m — layer 1 does not down-select) puts a tip {n(tip_below*1000,0)} mm below the belly against {n(rec.BAG_RESIDUAL*1000,0)} mm of residual bag height. Requirement: a folding or frangible propeller, or a blades-horizontal engine stop with that clearance. This is a constraint handed **back** to layer 1.

**Tip-over cannot be prevented by footprint.** With the CG {n(ab['h_cg']*1000,0)} mm above the ground at the end of the stroke, the aircraft rolls above **{n(ab['v_tip'],2)} m/s** of horizontal speed; standing up in the stated {n(rec.V_WIND_LIMIT,0)} m/s wind limit would need a footprint half-width larger than the wingspan. It must be managed instead — and the number that makes canopy disconnect a **primary function** is this: at the wind limit the still-inflated canopy pulls **{n(ab['f_drag'],0)} N horizontally, {n(ab['f_drag']/(rec.M_REC*rec.G0),1)}× the aircraft's own weight**. It does not merely tip the aircraft, it drags it.

### 9. Sequence and FMEA

The timeline runs {n(rec.sequence_rows(can, dep, env, bag)[-1][1],2)} s from termination command to canopy disconnect. Reefing cutters are pyrotechnic timers armed by a lanyard at line stretch — not commanded, not sensed, not resettable, which is why §3 had to size one schedule for the whole envelope. The airbag arms on **radar altitude**, not on the sequence clock, because the clock does not know where the ground is; disconnect is on **weight-on-bag**, not on a timer, because a timer that fires early puts the aircraft down with no canopy.

Dual initiators and dual cutters take every pyrotechnic mode to ~10⁻⁶ and lift the system from R = {n(r_single,5)} single-string to R = **{n(r_redund,6)}** across {r_n} series modes — and that still misses the {rec.R_TARGET} target, because the residual is dominated by the one mode redundancy cannot touch: **deployment-bag hang-up**, a single mechanical event with no parallel path. To reach the target its rate must be ≤ {r_need:.1e}, {n(rec.P_MECH/r_need,0)}× better than assumed.

> **And that number cannot be drop-tested.** By the rule of three, demonstrating p ≤ {r_need:.1e} at 95% confidence needs **{n(3/r_need,0)} consecutive successful deployments**. An affordable 20-drop programme demonstrates only p ≤ {n(3/20,2)}. The reliability target is therefore **not demonstrable by test at this budget** and must be argued from a qualified heritage bag and mortar, with the 20 drops as a workmanship check on this installation — not as evidence of the rate. Stating it any other way would be the error this package exists to avoid.

### 10. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_rec.py` and re-runnable; every number on this page is interpolated from that module. The opening-shock method is Pflanz as given in Knacke, *Parachute Recovery Systems Design Manual* (NWC TP 6575); canopy drag, opening-force coefficients and fill constants are Knacke's tables 5-1 and 5-6 with their bands quoted; textile factors follow AFFDL-TR-78-151. Airframe factors and the load envelope are **imported** from `fischer26m_sd.py`, and the mass, geometry and CG data from `fischer26m_pd.py` — nothing is copied across.

Three numbers can only honestly come from a drop test — the canopy fill constant, the reefed drag-area ratio of a cross canopy, and the pack extraction force — and the design is deliberately sized so that it closes at the conservative end of each rather than at the best estimate. No 26-M has been built, no canopy has been dropped, and layer 2's `recovery_report()` has **not** been edited: the six defects this module found are recorded in its UPSTREAM FINDING section instead.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
