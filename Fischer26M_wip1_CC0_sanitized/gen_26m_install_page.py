#!/usr/bin/env python3
"""Generate out/pages_fischer26m_install.md from fischer26m_install.py.

Every number in the prose below is interpolated from the module. Nothing is
typed twice: if the module's answer moves, this page moves with it.
"""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_install as ins

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_install.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ins.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()

    # ---- section 1: mount
    st = ins.mount_state()
    cases, meta = ins.load_cases()
    d_min, As_min, ms_min = ins.select_bolt()
    rows = [(c[0], ins.bolt_group(*c[1:], d_bolt=ins.BOLT_FITTED_D,
                                  A_stress=ins.BOLT_FITTED_AS)) for c in cases]
    worst_name, worst_ms = min(
        ((name, min(r["ms_t"], r["ms_s"], r["ms_c"], r["ms_brg"], r["ms_pth"]))
         for name, r in rows), key=lambda t: t[1])
    My_max = max(abs(r["My"]) for _, r in rows)
    fw = ins.firewall_shear_flow(My_max)
    jd = ins.joint_driver(worst_ms, d_min)
    F_total_worst = max(abs(c[3]) for c in cases)
    brg_rows = [(nm, r) for nm, r in rows if math.isfinite(r["ms_brg"])]
    ms_brg_min = min(r["ms_brg"] for _, r in brg_rows)
    ms_brg_min_old = min(r["ms_brg_old"] for _, r in brg_rows)
    t_brg_req = max(r["V"] for _, r in rows) / (ins.BOLT_FITTED_D * ins.BRG_ALLOW)
    lamr, lamerr = ins.lam_firewall_row()
    if lamr is None:
        lam_para = ("**The `lam` \u00a76.2 cross-check did not run** (%s), so agreement "
                    "with the module that owns the laminate is an open requirement "
                    "rather than a result." % lamerr)
    else:
        _lr = lamr["row"]
        lam_para = (
            "**And it agrees with `lam` \u00a76.2.** `lam` owns the laminate: it reads "
            "*these* loads and sizes the bolt pad on bearing, bypass and pull-through "
            "together. Its published row for this joint is M%s through a %s mm pad at "
            "e/D %s, D/t %s, MS_brg %s, MS_byp %s, interaction R = %s \u2014 against the "
            "same %s MPa allowable this module now imports. Two differences remain and "
            "neither is a disagreement: the %s mm here is an ASSUMED *bulkhead* gauge "
            "while `lam`'s %s mm is the *pad* the load actually needs, and this module "
            "checks bearing and pull-through only \u2014 bypass is the larger contributor "
            "to `lam`'s interaction ratio, and `lam` owns the open-hole allowable it "
            "needs."
            % (n(_lr["d"] * 1000, 0), n(_lr["t"] * 1000, 2), n(_lr["e_d"], 1),
               n(_lr["d_t"], 2), n(_lr["ms_brg"], 2), n(_lr["ms_byp"], 2),
               n(_lr["inter"], 2), n(lamr["sig_brg"] / 1e6, 0),
               n(ins.T_FIREWALL * 1000, 0), n(_lr["t"] * 1000, 2)))

    # ---- section 2: vibration
    iso = st["iso"]
    mo = iso["modes"]
    f_fire_max = ins.RPM_RATED / 60.0 * ins.FIRE_PER_REV
    f_blade_max = ins.RPM_RATED / 60.0 * ins.N_BLADES
    T_cruise = ins.transmissibility(f_fire_max / iso["f_low"])
    f_uncoupled = math.sqrt(4 * iso["k_r"] / st["M"]) / (2 * math.pi)
    rpm_iso = iso["f_low"] * math.sqrt(2.0) * 60.0 / ins.FIRE_PER_REV
    T_res = ins.transmissibility(1.0)
    F_shake_res = (jd["m_recip"] * (2 * math.pi * rpm_iso / 60.0) ** 2
                   * jd["r_crank"] * ins.BALANCE_FACTOR)

    # ---- section 3: cooling
    c = ins.cooling_design()
    dr = ins.cooling_drag_effect()
    cc_old = ins.cruise_cooling_at(sd.V_CRUISE_L1)
    cc_new = ins.cruise_cooling_at(ins.V_CRUISE)
    fins = c["fins"]
    cl, cr = c["climb"], c["cruise"]
    hb = c["hb"]
    hb2 = ins.heat_balance(ins.P_RATED, ins.BSFC_RATED,
                           (ins.TWOSTROKE_EXH, ins.TWOSTROKE_COOL,
                            ins.TWOSTROKE_MISC))
    derate = []
    for frac in (1.0, 0.85, 0.70, 0.60):
        h = ins.heat_balance(ins.P_RATED * frac, ins.BSFC_RATED)
        mr = h["Q_cool"] / (ins.CP_AIR * ins.DT_AIR_DESIGN)
        derate.append((frac, h["Q_cool"], mr,
                       ins.min_cooling_speed(c["rho_hot"], ins.T_AMB_DESIGN,
                                             c["A_inlet"], c["A_exit"],
                                             fins, h["Q_cool"], mr)))
    frac_ok = [f for f, _, _, v in derate if v <= ins.V_CMAX][0]
    li = c["liquid"]

    # ---- section 4: exhaust
    e = ins.exhaust_design()

    # ---- section 5: fuel
    fu = ins.fuel_system()
    neg = [x for x in fu["cases"] if x["n"] < 0][0]

    # ---- section 6: mass and CG
    eng_items, fuel_items = ins.installation_items()
    m_eng = sum(m for _, m, _ in eng_items)
    m_fsys = sum(m for _, m, _ in fuel_items)
    old = ins.cg_envelope([(nm, m, a) for nm, m, a, _ in pd.MASS_ITEMS])
    new = ins.cg_envelope(ins.revised_mass_items())
    x_np = sd.neutral_point()[0]
    sm_min = min(x_np - cm for _, _, cm in new["states"])
    over = (m_eng + m_fsys) - ins.M_INSTALL_ALLOWED - ins.M_FUELSYS_ALLOWED
    n_gust_old = sd.gust_n(ins.V_CRUISE, sd.UDE_VC, m=old["mtow"])[0]
    n_gust_new = sd.gust_n(ins.V_CRUISE, sd.UDE_VC, m=new["mtow"])[0]

    def _ke(m):
        v = 1.2 * math.sqrt(2 * m * ins.G0 / (pd.RHO_SL * ins.S_REF * sd.CLMAX))
        return 0.5 * m * v * v
    d_ke = _ke(new["mtow"]) / _ke(old["mtow"]) - 1.0
    # the superseded baseline, for the re-baseline comparison
    n_gust_l1 = sd.gust_n(ins.V_CRUISE, sd.UDE_VC, m=pd.MASS_BASELINE_L1)[0]

    def _vs(m):
        return math.sqrt(2 * m * ins.G0 / (pd.RHO_SL * ins.S_REF * sd.CLMAX))
    vs_l1, vs_new = _vs(pd.MASS_BASELINE_L1), _vs(new["mtow"])
    ke_l1, ke_new = _ke(pd.MASS_BASELINE_L1), _ke(new["mtow"])

    # ---- upstream findings
    empty_true = sum(m for nm, m, a, _ in pd.MASS_ITEMS
                     if not nm.startswith("fuel ("))
    empty_bug = pd.weights()
    _, _, sh_u, mo_u = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    spar = sd.spar_size(mo_u[0], sh_u[0])
    t_cap = spar["A_cap"] / spar["width"]
    plies_now, plies_wet = t_cap / sd.MIN_PLY, t_cap / sd.MIN_PLY_WET

    case_rows = "\n".join(
        f"| {name} | {r['T']:.0f} | {r['V']:.0f} | "
        f"{'&gt;99' if min(r['ms_t'], r['ms_s'], r['ms_c'], r['ms_brg'], r['ms_pth']) > 99 else n(min(r['ms_t'], r['ms_s'], r['ms_c'], r['ms_brg'], r['ms_pth']), 1)} |"
        for name, r in rows)
    mode_rows = "\n".join(
        f"| {lbl} | {n(v, 2)} |" for lbl, v in (
            ("vertical / pitch, lower", mo["vertical_pitch"][0]),
            ("vertical / pitch, upper", mo["vertical_pitch"][1]),
            ("lateral / yaw, lower", mo["lateral_yaw"][0]),
            ("lateral / yaw, upper", mo["lateral_yaw"][1]),
            ("axial (fore-aft)", mo["axial"]),
            ("roll about the crank axis", mo["roll"])))
    derate_rows = "\n".join(
        f"| {f:.0%} | {n(q, 0)} W | {n(m*1000, 1)} g/s | {n(v, 1)} m/s | "
        f"{'inside' if v <= ins.V_CMAX else '**outside**'} |"
        for f, q, m, v in derate)
    seq_rows = "\n".join(
        f"| {lbl} | {n(m, 2)} | {cm:.1%} | {x_np-cm:.1%} |"
        for lbl, m, cm in new["states"])

    md = f"""<a id="fischer26m-install"></a>
<!-- page: /chapters/fischer26m-engine-installation.html | slug: fischer26m-engine-installation -->

```yaml
id: "F.M-IN"
title: Fischer 26-M — Engine Installation
cluster: FISCHER26
source: /chapters/fischer26m-engine-installation.html
depends_on: ["F.M-PD", "F.M-SD", "F.M"]
related: ["F.BM", "F.B", "F.1"]
influences: ["F.M-PD", "F.M-SD"]
status: reference
trl: 2
```

## Fischer 26-M — Engine Installation

*Source page:* `/chapters/fischer26m-engine-installation.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-IN

*Summary:* Engine mount and load path, vibration isolation, cooling airflow and cooling drag, exhaust and thermal clearance, fuel system under g, and the mass and CG consequence of all of it. Computed by `fischer26m_install.py`; this page is generated from it.

> **KEY TAKEAWAY:** The installation closes, but not where anyone would have guessed. The mount **is not a strength problem** — the smallest bolt in the standard range passes every ultimate case, and what actually sizes the joint is preload retention in a composite firewall sitting at {n(jd['T_bay']-273.15, 0)} °C. The isolator **cannot do both jobs**: soft enough to clear the {n(iso['f_idle'], 0)} Hz idle order means {iso['gamma_ult']:.0%} shear strain at ultimate, so the snubber picks the load up at **{n(iso['n_snub'], 2)} g** and the isolation stops working inside the flight envelope. Air cooling **does not close in the climb** — at best-climb speed on a +{n(pd.ENG_TMAX, 0)} °C day the head runs {n(cl['T_head']-273.15, 0)} °C against a {n(ins.T_HEAD_MAX-273.15, 0)} °C limit — and the fix is a power schedule, not a radiator. The fuel pickup **uncovers at any negative g**, which layer 2's envelope reaches at {n(sd.N_LIMIT_NEG, 2)} g, and the fix is a {n(ins.HEADER_VOL*1e6, 0)} mL collector. And the {n(m_eng+m_fsys, 2)} kg the installation weighs is **already in layer 1's weight statement** — `pd.M_ENG_INSTALL` and `pd.M_FUEL_SYS` *are* this module's totals, so the residual it adds at the {n(sd.MTOW, 2)} kg re-baseline is {n(over*1000, 1)} g and nothing else.

### 1. The mount — and what really sizes it

The four firewall bolts carry {n(st['M'], 2)} kg of engine, propeller, exhaust and mount hardware whose CG sits {n((ins.X_FIREWALL-st['cg_x'])*1000, 0)} mm forward of the bolt plane. Eight ultimate cases were run: layer 2's gust-critical ±n, the catapult stroke, gyroscopic and peak torque reaction at rated power, static thrust, the CS-VLA 561 crash factors, and the {n(ins.AIRBAG_G, 0)} g airbag touchdown layer 2's recovery section sizes to.

| Ultimate case | T/bolt (N) | V/bolt (N) | governing MS |
|---|---|---|---|
{case_rows}

Governing case **{worst_name}** at MS {n(worst_ms, 2)}. Those margins are the finding, not the achievement. A {n(st['M'], 2)} kg engine on a {n(ins.MTOW, 1)} kg aircraft produces {n(F_total_worst, 0)} N in its worst case, shared four ways; the smallest bolt in the standard metric range that still passes everything is **M{n(d_min*1000, 0)}**, at MS {n(ms_min, 1)}. Publishing MS {n(worst_ms, 0)} as though it demonstrated something would be exactly the habit this package exists to break.

**The bearing allowable was wrong, and it is now layer 2's.** This module published those bearing margins against {n(ins.BRG_ALLOW_PREPREG/1e6, 0)} MPa \u2014 a *prepreg* figure \u2014 for a wet-laid bulkhead, in a package whose layer 2 knocks wet layup down to {n(sd.SIG_C_UD/1e6, 0)} MPa in compression and publishes `SIG_BRG_WET` = {n(sd.SIG_BRG_WET/1e6, 0)} MPa on the same basis. The constant is now imported, not typed. Bearing margin is *linear* in the allowable, so every (1+MS) falls by exactly {n(ins.BRG_ALLOW/ins.BRG_ALLOW_PREPREG, 3)}: the worst bearing margin goes MS {n(ms_brg_min_old, 1)} \u2192 **MS {n(ms_brg_min, 1)}**. **No margin goes negative** \u2014 bearing alone needs {n(t_brg_req*1000, 3)} mm of laminate against the {n(ins.T_FIREWALL*1000, 0)} mm assumed \u2014 the bolt selection is unchanged, and the governing case is still pull-through. (The build audit quotes the optimism as {n(math.sqrt(ins.BRG_ALLOW_PREPREG/ins.BRG_ALLOW), 2)}\u00d7, which is the *square root* of the ratio; on a margin the honest figure is {n(ins.BRG_ALLOW_PREPREG/ins.BRG_ALLOW, 2)}\u00d7. That is logged as an upstream finding against the audit, not edited.)

{lam_para}

**Three things do size the joint, and all three are computed.**

*Shaking force.* A single cylinder cannot be balanced in both directions at once. Bore and stroke follow from the {n(ins.DISPLACEMENT*1e6, 0)} cc displacement at {n(jd['bore']*1000, 1)} mm square; the reciprocating mass computes to {n(jd['m_recip']*1000, 0)} g from stated piston, pin, ring and rod geometry. After a {ins.BALANCE_FACTOR:.0%} crank balance factor the residual primary is **{n(jd['F1'], 0)} N at {n(jd['f1'], 0)} Hz** — {n(jd['F1']/(st['M']*ins.G0), 1)}× the mounted weight — with an unbalanceable secondary of {n(jd['F2'], 0)} N at {n(jd['f2'], 0)} Hz. Rigidly bolted, that would be the design case. Through the isolators it arrives at the firewall as ±{n(jd['F_trans'], 1)} N.

*Fatigue.* {n(jd['f1'], 0)} Hz is {n(jd['cycles_h']/1e6, 2)} million cycles an hour and {n(jd['cycles_life']/1e6, 0)} million over a {n(jd['life_h'], 0)} h life. That is an infinite-life problem, not an ultimate-strength one. With the isolators fitted the alternating bolt stress is {n(jd['sigma_alt']/1e6, 2)} MPa against a {n(jd['endurance']/1e6, 0)} MPa rolled-thread endurance limit — provided the joint never separates.

*Preload, and its retention.* {ins.PRELOAD_FRAC:.0%} of proof gives {n(jd['F_pre']/1000, 2)} kN per bolt at {n(jd['torque'], 1)} N·m dry, {n(jd['F_pre']/jd['T_worst'], 0)}× the worst bolt tension against a {n(ins.SEPARATION_FACTOR, 1)}× requirement. But the clamp bears {n(jd['clamp_brg']/1e6, 0)} MPa on a laminate at {n(jd['T_bay']-273.15, 0)} °C, against a resin whose glass transition is {n(ins.TG_RESIN-273.15, 0)} °C. A wet-laid laminate under sustained through-thickness clamp at that temperature creeps and the preload bleeds off. **Steel compression bushings at every bolt, so the clamp path is metal-to-metal, plus prevailing-torque nuts.** That is the most likely in-service failure of this installation and it is a twenty-gram fix.

The out-of-plane mount moment, {n(My_max, 1)} N·m, is reacted as a couple over the {n(pd.H_FUSE*1000, 0)} mm bulkhead depth — {n(fw['P']/1000, 2)} kN per flange, {n(fw['q']/1000, 2)} kN/m of running shear into the shell, {n(fw['tau']/1e6, 1)} MPa against a {n(ins.TAU_SKIN/1e6, 0)} MPa allowable. That load path existed nowhere in layers 1 or 2.

### 2. Vibration — idle sizes the mount, and the snubber breaks the isolation

The forcing is the firing order at {ins.FIRE_PER_REV:.0f}/rev, {n(iso['f_idle'], 0)} Hz at idle to {n(f_fire_max, 0)} Hz at rated, plus blade passing at {ins.N_BLADES}/rev, up to {n(f_blade_max, 0)} Hz. **Idle is the sizing case**, because that is where the frequency ratio is worst. Requiring the lowest rigid-body mode to clear idle by {ins.TARGET_RATIO:.0f}× fixes it at {n(iso['f_target'], 2)} Hz, which fixes the isolator shear rate at {n(iso['k_r']/1000, 2)} kN/m. The compression rate that geometry then *has* — {n(iso['k_a']/1000, 2)} kN/m — is computed from the bonded-pad shape factor ({n(iso['S'], 2)}), not assumed as a ratio.

| Rigid-body mode | Hz |
|---|---|
{mode_rows}

The isolator plane sits {n(mo['d']*1000, 0)} mm aft of the mounted CG, so bounce and pitch couple and the modes come out of a 2×2 generalised eigenproblem. That matters: the uncoupled bounce formula gives {n(f_uncoupled, 2)} Hz and hides the {n(iso['f_low'], 2)} Hz mode that actually governs.

**The isolator cannot carry the ultimate case.** Static deflection at 1 g is {n(iso['delta_1g']*1000, 2)} mm, {iso['gamma_1g']:.0%} shear strain. At {n(iso['n_gov'], 2)} g ultimate it is {n(iso['delta_ult']*1000, 1)} mm, **{iso['gamma_ult']:.0%} strain against a {ins.GAMMA_DESIGN:.0%} design limit**. This is not a sizing error: a mount soft enough to isolate {n(iso['f_idle'], 0)} Hz idle *cannot* also carry {n(iso['n_gov'], 1)} g in one elastomer. The ultimate load goes through a snubber, gapped at {ins.GAMMA_SNUB:.0%} strain — {n(iso['snub_gap']*1000, 2)} mm — which means **the snubber engages at {n(iso['n_snub'], 2)} g and above that the mount is rigid**. Layer 2's positive limit is {n(sd.N_LIMIT_POS, 2)} g, so the isolation stops working well inside the flight envelope, at exactly the moment a gust is loading the airframe. Elastomer-faced snubbers, not metal-to-metal.

The resonance crossing is benign for a reason worth stating: isolation begins above a frequency ratio of √2, i.e. above {n(rpm_iso, 0)} rpm, and below that the mount amplifies by up to {n(T_res, 1)}×. But the shaking force goes as ω², so at {n(rpm_iso, 0)} rpm it is only {n(F_shake_res, 1)} N — {F_shake_res/jd['F1']:.1%} of the rated figure. **Every start and every shutdown crosses resonance, and it is survivable because the excitation is small there, not because the mount is clever.**

At cruise the transmitted fraction is {n(T_cruise, 3)}. That is good isolation and it is beside the point for the payload, because an IMU does not care about force — it cares about acceleration at its own mounting point and about aliasing. Two requirements follow, neither of which appears anywhere in layers 1 or 2:

1. **The autopilot IMU needs its own isolation**, corner frequency below {n(f_fire_max/ins.TARGET_RATIO, 0)} Hz and above the airframe control bandwidth — a narrow window, and the usual cause of phantom attitude drift on small UAVs.
2. **Anti-aliasing is a hardware requirement.** Blade passing sweeps to {n(f_blade_max, 0)} Hz; a gyro sampled at {n(2*f_blade_max, 0)} Hz is exactly at Nyquist. Sample at ≥ {n(4*f_blade_max, 0)} Hz with an **analogue** filter ahead of the ADC. A digital filter after the ADC does not fix aliasing.

### 3. Cooling — the climb corner does not close

Brake thermal efficiency is computed from the manufacturer's BSFC and layer 1's fuel LHV, not taken from a handbook: {n(hb['m_fuel']*3600, 3)} kg/h of fuel is {n(hb['P_fuel'], 0)} W, of which {n(ins.P_RATED, 0)} W is brake — **{hb['eta_b']:.1%}**. Heywood's four-stroke SI proportions then split the {n(hb['waste'], 0)} W of waste into {n(hb['Q_exh'], 0)} W of exhaust enthalpy, **{n(hb['Q_cool'], 0)} W to the fins**, and {n(hb['Q_misc'], 0)} W of radiation and oil. A loop-scavenged two-stroke sends more out of the exhaust port; on a two-stroke-weighted split the fin duty falls to {n(hb2['Q_cool'], 0)} W. The four-stroke split is used as the design case because it is the conservative one, and the two-stroke figure is carried through the sensitivity.

The worst case is **not cruise**. Full power, low airspeed and hot air all coincide in the climb, and the design ambient is the engine's own published +{n(pd.ENG_TMAX, 0)} °C limit. At the {n(c['V_climb'], 1)} m/s best-climb speed that is {n(c['q_climb'], 0)} Pa of dynamic pressure and {n(cl['avail'], 0)} Pa of recovered ram. The duty needs {n(c['m_req']*1000, 1)} g/s of air for a {n(ins.DT_AIR_DESIGN, 0)} K rise, and an LMTD of {n(fins['lmtd'], 0)} K at the {n(ins.T_HEAD_MAX-273.15, 0)} °C head limit means hA ≥ {n(fins['hA_req'], 1)} W/K.

Of {fins['n_tried']} fin geometries searched across a manufacturable band, {fins['n_feasible']} meet that duty; the one adopted is the cheapest in *pressure*, because pressure is what the aircraft cannot supply — {fins['n_fin']} fins {n(fins['h_fin']*1000, 0)} mm tall at {n(fins['gap']*1000, 1)} mm gap, giving hA {n(fins['hA'], 1)} W/K and **{n(fins['dP'], 0)} Pa of core pressure drop against {n(cl['avail'], 0)} Pa available**.

**So it does not close.** The duct passes {n(cl['m_dot']*1000, 1)} g/s, {cl['m_dot']/c['m_req']:.0%} of what is needed, and the head metal reaches **{n(cl['T_head']-273.15, 0)} °C against a {n(ins.T_HEAD_MAX-273.15, 0)} °C limit** — {n(cl['T_head']-ins.T_HEAD_MAX, 0)} K over. The duct is not undersized: there is no fin bank with enough surface to do the job that will also pass {n(c['m_req']*1000, 0)} g/s on {n(cl['avail'], 0)} Pa. Three ways out, all costed.

**Climb faster.** The duct passes the required flow at {n(c['V_min'], 1)} m/s — {n(c['V_min']/c['V_climb'], 2)}× best-climb speed and {n(c['V_min']/ins.V_CMAX, 2)}× VCmax. It exceeds VCmax, so at full power on a +{n(pd.ENG_TMAX, 0)} °C day *this fix does not exist*. Rate of climb would fall from {n(c['roc_best'], 2)} to {n(c['roc_cool'], 2)} m/s even at VCmax.

**Derate in the climb.**

| Power | Fin duty | Flow | Minimum speed | Envelope |
|---|---|---|---|---|
{derate_rows}

**Fit a coolant loop.** A liquid core breaks the link between heat-transfer surface and cylinder, so the face area is free and the face velocity — and hence ΔP, which goes as V² — falls to whatever the ram budget allows. Sized for the same duty at {n(ins.T_COOLANT-273.15, 0)} °C coolant, the core is {n(li['A_face']*1e4, 0)} cm² × {n(ins.L_CORE*1000, 0)} mm at {n(li['V'], 1)} m/s face velocity and **{n(li['dP'], 0)} Pa** — it closes with {n(cl['avail']-li['dP'], 0)} Pa to spare. It costs {n(li['m_total'], 2)} kg, which is {n(li['m_total']/ins.M_INSTALL_ALLOWED, 1)}× layer 1's entire installation allowance.

**Adopted: air cooling with a power schedule.** The liquid loop costs {n(li['m_total'], 2)} kg on an airframe whose mass margin section 6 shows is already gone, and it adds coolant loss as a single-point failure to a single-engine aircraft with no diversion. The shortfall exists only at the simultaneous corner of full power, best-climb speed and +{n(pd.ENG_TMAX, 0)} °C, and derating removes it for free. **The cost is operational and belongs in the flight manual: on a +{n(pd.ENG_TMAX, 0)} °C day, climb at no more than {frac_ok:.0%} power; cylinder-head temperature is a required instrument with a {n(ins.T_HEAD_MAX-273.15, 0)} °C limit and an autopilot rollback above it.**

**Did the cruise case move when Vc did?** Yes, and the safe way. Layer 1 re-derived cruise from {n(sd.V_CRUISE_L1, 0)} to {n(ins.V_CRUISE, 2)} m/s. On the same frozen duct, cruise shaft power falls {n(100*(1-cc_new['P_shaft']/cc_old['P_shaft']), 0)}% and the fin duty with it, which more than pays for the {n(100*(1-cc_new['m_dot']/cc_old['m_dot']), 0)}% loss of ram flow: the surplus ratio goes {n(cc_old['ratio'], 2)}× → **{n(cc_new['ratio'], 2)}×** and head metal {n(cc_old['T_head']-273.15, 0)} → **{n(cc_new['T_head']-273.15, 0)} °C**. Required cooling falls as roughly V³ through the power required while the ram flow the duct can pass falls only as V, so the cruise duct is *more* over-cooled at the lower speed. **The climb corner is untouched** — it is set by best-climb speed and full power on a hot day, neither of which is the cruise speed — so the {n(cl['T_head']-273.15, 0)} °C failure above stands. What the lower cruise speed does cost is the climb-faster fix: the minimum cooling speed is now {n(c['V_min']/ins.V_CRUISE, 2)}× the cruise speed against {n(c['V_min']/sd.V_CRUISE_L1, 2)}× at {n(sd.V_CRUISE_L1, 0)} m/s.

**Cooling drag, checked against layer 1's assumption.** By the momentum method at cruise, D = {n(cr['m_dot']*1000, 1)} g/s × ({n(cr['V_inf'], 1)} − {n(cr['V_exit'], 1)}) = {n(cr['D_cool'], 2)} N, giving CD_cool {dr['cd_computed']:.5f} against the {dr['cd_assumed']:.5f} layer 1 assumed as 6% of the clean build-up — {dr['cd_computed']/dr['cd_assumed']-1:+.0%}. CD0 moves from {dr['CD0_pd']:.5f} to {dr['CD0_new']:.5f}, cruise L/D from {n(dr['LD_old'], 2)} to {n(dr['LD_new'], 2)}, and Breguet range by **{dr['d_range']:+.1%}**. Layer 1's allowance survives being checked, and that is the finding: no change to the drag polar is recommended. The caveat is the exit. The momentum method credits the full exit velocity; with no recovery at all the drag is the full ram drag, CD {dr['cd_ram']:.5f}, {n(dr['cd_ram']/dr['cd_assumed'], 1)}× the allowance. **Sealing the plenum is worth more than any fin detail on this page.**

One more consequence falls straight out of the heat balance: the cooling-air exit runs at {n(ins.T_AMB_DESIGN-273.15+ins.DT_AIR_DESIGN, 0)} °C on the design day, and the bay ambient itself is {n(ins.T_AMB_DESIGN-273.15, 0)} °C, both above the {n(ins.T_STRUCT_LIMIT-273.15, 0)} °C service limit of a room-temperature-cured wet layup. See §4.

### 4. Exhaust

At rated power the engine passes {n(e['m_exh']*1000, 2)} g/s of exhaust at **{n(e['T_exh']-273.15, 0)} °C**. A tuned expansion chamber would have to return its wave inside the exhaust port's open period, which needs {n(e['L_tuned']*1000, 0)} mm — {e['L_tuned']/pd.L_FUSE:.0%} of the entire fuselage length. Tuned pipes are a *low-rpm* engine's problem, because the length goes as 1/rpm. **Adopted: a compact expansion silencer** of {n(e['V_muff']*1e6, 0)} cm³ ({n(ins.D_MUFFLER*1000, 0)} mm × {n(e['L_muff']*1000, 0)} mm), and the manufacturer's published {n(ins.P_RATED/1000, 2)} kW is read as being *with* its production silencer, so no tuned-pipe power credit is claimed.

Back pressure is {n(e['dP_back']/1000, 2)} kPa, costing {n(e['P_pump'], 1)} W of pumping work — {e['P_pump']/ins.P_RATED:.2%} of rated. That is the pumping cost only. On a two-stroke the real cost of back pressure is lost trapping efficiency, which no loss coefficient can predict; the requirement is a dyno run with the flight silencer fitted, accepting no more than 3% below the bare-port figure.

**The resin, not the pipe, is the binding constraint.** The tailpipe wall settles at {n(e['T_wall_flow']-273.15, 0)} °C in the cooling exit stream and {n(e['T_wall_still']-273.15, 0)} °C in still air on the ground — the design case. Against an as-laid room-temperature-cured epoxy (Tg {n(ins.TG_RESIN-273.15, 0)} °C, structural limit {n(ins.T_STRUCT_LIMIT-273.15, 0)} °C) **no standoff works at all**: at infinite distance from the pipe the skin still sits at {n(e['T_skin_far']-273.15, 0)} °C, because the bay ambient alone exceeds the limit. The engine bay must be **post-cured** (80 °C for 8 h, Tg {n(ins.TG_POSTCURE-273.15, 0)} °C, limit {n(ins.T_STRUCT_LIMIT_PC-273.15, 0)} °C) or built from something else. The operator's stated constraint was no autoclave and no oven, so **a hot box and a thermocouple for the nose section are now a tooling requirement** — a real, costed consequence of choosing this engine.

Against the post-cured limit, a bare pipe needs {n(e['s_bare']*1000, 0)} mm of clear air — {n(e['s_bare']/pd.H_FUSE, 2)}× the whole fuselage depth, so it cannot be installed anywhere. A {n(ins.T_SHIELD*1000, 2)} mm polished stainless shield floats at {n(e['T_shield']-273.15, 0)} °C and brings the standoff to **{n(e['s_shielded']*1000, 0)} mm**, a {n(e['s_bare']/e['s_shielded'], 0)}× reduction. Ceramic-fibre blanket where the pipe crosses a frame, and route the tailpipe outside the cowl plenum — a hot pipe inside the cooling duct heats the cooling air before it reaches the fins. Note this is a steady-state result; the worst real case is a hot shutdown with no cooling flow, and that is a soak.

IR and acoustics are stated, not computed: a {n(e['T_wall_still']-273.15, 0)} °C pipe and a {n(ins.T_AMB_DESIGN-273.15+ins.DT_AIR_DESIGN, 0)} °C cooling exit are the aircraft's two brightest features in the mid-wave band, and a single-cylinder two-stroke at {n(f_fire_max, 0)} Hz is a strong tonal source, which carries and localises far better than broadband noise. Quantifying either needs a threat and a measured spectrum.

### 5. Fuel — the pickup uncovers at any negative g

{n(ins.M_FUEL, 2)} kg of Jet-A at {n(ins.RHO_FUEL, 0)} kg/m³ is {n(fu['V_fuel']*1000, 2)} L; thermal ullage from a 15 °C fill to a +{n(pd.ENG_TMAX, 0)} °C bay is a computed {fu['ullage']:.1%}, giving a {n(fu['V_tank']*1000, 2)} L tank inside layer 1's {n(ins.M_FUEL/0.80*1.25, 2)} L volume allowance. The wing carry-through runs through the tank station, so it is two cells joined by a balance tube — {n(fu['a']*1000, 0)} mm forward and {n(fu['b']*1000, 0)} mm aft — and **the split is solved, not drawn, so the tank centroid lands on layer 1's fuel arm to {n(abs(fu['x_centroid']-ins.X_FUEL)*1000, 2)} mm**. Layer 1's weight and balance is preserved by construction rather than by luck.

Head at the pump inlet was evaluated across the whole envelope, not at the cruise point. At {n(sd.N_LIMIT_POS, 2)} g the column gives {n([x for x in fu['cases'] if x['n'] > 1][0]['total']/1000, 2)} kPa. At layer 2's negative limit of **{n(sd.N_LIMIT_NEG, 2)} g** — not the standard's −1.5 g, but what the wing can actually reach inverted at VCmax — the fuel is against the tank roof, the bottom pickup is in air, and the net head is {n(neg['total']/1000, 2)} kPa. **No pump solves this.** Cavitation margin is {n(fu['cav_margin']/1000, 0)} kPa, entirely comfortable, because Jet-A's vapour pressure is low; the failure mode is *ingestion*, and on a direct-injection engine an air slug is a flame-out.

The fix is small and the point of computing it is to show how small. Maximum fuel demand is {n(fu['m_dot_max']*1000, 3)} g/s, so a {n(ins.T_NEGATIVE_G, 0)} s negative-g excursion at full power consumes {n(fu['V_needed']*1e6, 1)} mL. A **{n(ins.HEADER_VOL*1e6, 0)} mL collector tank** therefore runs the engine for {n(fu['t_header']/60, 1)} minutes with no supply at all, {n(fu['t_header']/ins.T_NEGATIVE_G, 0)}× the design excursion. Specified: bladder cells with flop-tube pickups, a {n(ins.HEADER_VOL*1e6, 0)} mL header isolated by a check valve, and a **positive-displacement** lift pump — a centrifugal pump loses prime on the first air slug and does not recover.

Line sizing turns out not to be the constraint. At {ins.PUMP_FLOW_RATIO:.0f}× demand through a {n(ins.LINE_ID*1000, 0)} mm bore the flow is laminar at Re {n(fu['Re_line'], 0)} and the loss over {n(ins.LINE_L, 1)} m is {n(fu['dP_line']/1000, 3)} kPa. The dirty filter, at {n(ins.DP_FILTER_DIRTY/1000, 0)} kPa, dominates the whole budget. Required pump delivery is **{n(fu['dP_pump_req']/1000, 1)} kPa at {n(fu['Q_pump']*1e6, 1)} mL/s**.

Three details that are cheap now and expensive later: the vent must have a float-operated rollover valve, because under negative g the fuel is against the roof and a roof vent siphons fuel overboard; each cell needs a low-point sump drain, because heavy fuel holds water and this aircraft launches from unimproved sites; and the tank is bladder-in-cavity rather than integral, because the recovery sequence puts the airframe on the ground under a parachute with a full reserve aboard and an integral composite tank in the crush zone splits. No fuel line may run through the recovery bay.

### 6. Mass and CG — already in layer 1's statement

| | Designed here | Carried by layer 1 | Residual |
|---|---|---|---|
| Engine installation | {n(m_eng, 3)} kg | {n(ins.M_INSTALL_ALLOWED, 3)} kg (`pd.M_ENG_INSTALL`) | {n(m_eng-ins.M_INSTALL_ALLOWED, 4)} kg |
| Fuel system (dry) | {n(m_fsys, 3)} kg | {n(ins.M_FUELSYS_ALLOWED, 3)} kg (`pd.M_FUEL_SYS`) | {n(m_fsys-ins.M_FUELSYS_ALLOWED, 4)} kg |
| **Total** | **{n(m_eng+m_fsys, 3)} kg** | **{n(ins.M_INSTALL_ALLOWED+ins.M_FUELSYS_ALLOWED, 3)} kg** | **{n(over, 4)} kg** |

**This module adds nothing to the weight statement.** Layer 1's two rows are no longer the 0.85 and 0.60 kg placeholders this section was written to argue against — they *are* this module's totals, at this module's centroids. The residual of {n(over*1000, 1)} g is the exhaust and cooling sizes being re-solved at the re-baselined operating point, and it is {abs(over)/(ins.M_INSTALL_ALLOWED+ins.M_FUELSYS_ALLOWED)*100:.2f}% of the mass carried. Adding the designed installation again is the cross-audit's **B3**, and `selfcheck()` now asserts that swapping layer 1's rows for this module's own design cannot move MTOW.

The argument that produced those rows still stands and is worth restating: the cowl and plenum alone are {n(c['cowl']['mass'], 2)} kg because they have to enclose a {n(ins.FIN_STACK*1000, 0)} mm fin stack and duct {n(c['m_req']*1000, 0)} g/s of air; the silencer is {n(e['mass_engine_mounted'], 2)} kg because it has to hold {n(e['V_muff']*1e6, 0)} cm³ in stainless. Neither is reducible by detailing.

| Release state | Mass (kg) | CG (% MAC) | Static margin |
|---|---|---|---|
{seq_rows}

MTOW is unchanged at {n(new['mtow'], 2)} kg and the minimum static margin through the release sequence is **{sm_min:.2%}**, against layer 2's 5% criterion and an unchanged {x_np:.1%} MAC neutral point. The governing state is the last one — recovery on reserve fuel with all stores gone.

**What moved is the baseline underneath this module, not this module.** Layer 1 went {n(pd.MASS_BASELINE_L1, 2)} → {n(sd.MTOW, 2)} kg ({sd.MTOW/pd.MASS_BASELINE_L1-1:+.1%}). Re-evaluating layer 2's own gust case at each: the design load factor at V_C falls from {n(n_gust_l1, 2)} to {n(n_gust_new, 2)} g ({n_gust_new/n_gust_l1-1:+.1%}) because heavier wing loading *reduces* the gust increment, stall speed rises {vs_new/vs_l1-1:+.1%}, and launch energy rises {ke_new/ke_l1-1:+.1%}.

That last change reaches this file, because **the engine mount is sized by the largest inertia factor any case applies**. The ultimate flight factor fell {n(n_gust_l1*ins.SF_ULT, 2)} → {n(ins.N_ULT_POS, 2)} g, so the flight case now sits *third* behind the {n(ins.AIRBAG_G, 0)} g airbag touchdown and the {n(ins.CRASH_FWD, 0)} g CS-VLA crash case rather than second. The governing case is unchanged — the mount was never flight-sized — but the honest description of it has: this is a **landing and crash structure** with a flight case {ins.AIRBAG_G/ins.N_ULT_POS:.2f}× inside it.

All of the installation mass is **forward**, which holds the CG forward and the static margin up ({x_np-new['cg_min']:.1%} at the forward limit). At the old baseline that was an over-large margin to be spent; at {n(sd.MTOW, 2)} kg the aircraft is short of margin at the **aft** end ({x_np-new['cg_max']:.1%} against a 5% gate), so re-opening the tail volume is no longer a saving — it is what the aft limit needs. Flagged for layers 1–2, not actioned here.

### 7. Upstream findings — reported, not edited

**`fischer26m_pd.py`, `weights()`.** The comprehension `sum(m for _, m, _, _ in MASS_ITEMS if not _startswith_fuel(_))` binds `_` three times, so the value passed to the test is the item's *note*, not its name. The test never fires and the fuel line is counted as empty mass: the function returns {n(empty_bug, 2)} kg where the correct empty is {n(empty_true, 2)} kg, an error of {n(empty_bug-empty_true, 2)} kg ({empty_bug/empty_true-1:+.1%}). It is not called anywhere, so nothing published today is wrong — it is a loaded gun in a file whose whole premise is that numbers are computed rather than copied. Correction: bind the name.

**`fischer26m_sd.py`, `MIN_PLY` defined twice.** Line 161 sets it to the wet-layup value with the comment "wet layup, not prepreg"; line 336 re-binds it to the prepreg value. Both are module scope, so the second wins and every use runs on prepreg gauge in a file whose material section explicitly rules prepreg out. The published cap ply count is {n(plies_now, 1)} where the wet-laid figure is {n(plies_wet, 1)} — **{plies_now/plies_wet-1:+.0%} high**, in the unconservative direction for a shop counting plies onto a mould. The web lands on {n(spar['t_web']*1000, 2)} mm either way because buckling drives it. Correction: delete line 336.

### 8. What this layer still does not close

A dyno run for partial-load BSFC, delivered power with the flight silencer, measured EGT and back pressure · a swing test for the engine inertias and a shaker test for isolator rate and loss factor, on which §§1–2 rest · a measured CHT in a hot-day full-power climb, the only honest source for the §3 power schedule · duct internal aerodynamics, baffle sealing and plenum leakage, which a one-dimensional pressure balance cannot see · the propeller map layer 1 also lacks · an IR and acoustic model against a stated threat · vibration qualification of the avionics tray, camera and masts against a *measured* spectrum · **fire: there is no firewall fire test, no detection and no extinguishing in this design, and the bay contains a {n(e['T_wall_still']-273.15, 0)} °C pipe and {n(fu['V_fuel']*1000, 1)} litres of kerosene** · installation drawings, hose and harness routing, and an engine removal procedure.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_install.py` and re-runnable. Methods are classical: elastic bolt-group analysis (Bruhn), CS-VLA 561 emergency-landing factors, rigid-body-on-springs with the coupled pairs solved as real eigenproblems (Den Hartog), Heywood's engine heat balance with the brake fraction computed rather than assumed, Shah & London and Dittus-Boelter for the fin passage with Blasius friction, the momentum method for cooling drag, Blair's wave round-trip for tuned length, and ASTM D1655 fuel properties. Three results are stated as **requirements with acceptance numbers, not margins** — the engine's rigid-body inertias, the isolator loss factor, and the cylinder-head temperature limit — because the honest source for each is a measurement on the actual engine. Every airframe number is imported from layers 1 and 2 rather than restated. No 26-M has been built, and no engine of this installation has been run.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
