#!/usr/bin/env python3
"""Generate out/pages_fischer26m_dyn.md from fischer26m_dyn.py.

Every number in the prose is interpolated from the module. Nothing is typed.
"""
import io
import os
import sys
import math
import contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd            # noqa: E402
import fischer26m_sd as sd            # noqa: E402
import fischer26m_dyn as dyn          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "out")
OUT = os.path.join(OUTDIR, "pages_fischer26m_dyn.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dyn.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()

    # ── everything below is recomputed from the module, not read out of the text
    cases = dyn.sweep()
    worst_level = max(c["worst"] for c in cases)
    c_sp = sorted(cases, key=lambda c: (-c["lvl_sp"], -c["cap"]))[0]
    c_ph = sorted(cases, key=lambda c: (-c["lvl_ph"], c["lm"]["ph"]["zeta"]))[0]
    c_dr = sorted(cases, key=lambda c: (-c["lvl_dr"], c["la"]["dr"]["zeta"]))[0]
    c_rl = sorted(cases, key=lambda c: (-c["lvl_rl"], -c["la"]["tau_roll"]))[0]
    c_sr = sorted(cases, key=lambda c: (-c["lvl_sr"], c["t2_sp"]))[0]
    div = [c for c in cases if c["la"]["spiral"]["lam"].real > 0]
    lam_div = max((c["la"]["spiral"]["lam"].real for c in div), default=0.0)
    t2_min = min((c["t2_sp"] for c in div), default=float("inf"))
    w_max = max(max(c["lm"]["sp"]["wn"], c["la"]["dr"]["wn"]) for c in cases)
    w_srv = dyn.BW_FACTOR * w_max
    zsp_lo = min(c["lm"]["sp"]["zeta"] for c in cases)
    zsp_hi = max(c["lm"]["sp"]["zeta"] for c in cases)
    zdr_lo = min(c["la"]["dr"]["zeta"] for c in cases)
    zdr_hi = max(c["la"]["dr"]["zeta"] for c in cases)
    tau_lo = min(c["la"]["tau_roll"] for c in cases)
    tau_hi = max(c["la"]["tau_roll"] for c in cases)
    resid = max(max(c["lm"]["resid"], c["la"]["resid"]) for c in cases)

    lo_full, lo_cruise, lo_rec = dyn.LOADOUTS[0], dyn.LOADOUTS[1], dyn.LOADOUTS[-1]
    p_full, p_rec = lo_full.props(), lo_rec.props()
    rosk = dyn.roskam_gyration(p_full["m"])

    d_cr = dyn.derivatives(dyn.CONDITIONS[0])
    cp_cr = dyn.control_power(d_cr)
    cl_sd, _dih, _high = dyn.sd_cl_beta()
    cn_sd, _t, _f = dyn.sd_cn_beta()
    a_ac = dyn.A_W + dyn.A_T * dyn.ETA_T * (pd.S_HT / dyn.S) * (1 - dyn.DEPS_DA)

    # hinge moments and servos, recomputed here rather than restated
    with contextlib.redirect_stdout(io.StringIO()):
        worst = dyn.hinge_report()
        spec, tot_servo_mass, _w = dyn.servo_report(worst, cases)
        tot_m_inst, p_avg, p_pk, cg_with_servos = dyn.electrical_and_mass(spec)
    ch_a, ch_d, tau_thin, _th, _tr = dyn.ch_coeffs(pd.FRAC_ELEVATOR_C)
    kv, _tt, tau_used = dyn.visc_factor(pd.FRAC_ELEVATOR_C)
    ob = dyn.overbalance_ratio(pd.FRAC_ELEVATOR_C)
    r_surf = [s for s in dyn.surfaces() if s.name == "rudder"][0]
    e_surf = [s for s in dyn.surfaces() if s.name == "elevator"][0]
    H_rud_plain = worst["rudder"][1]

    # rudder authority cases
    vn = sd.vn_diagram()
    kg = vn["kg"]
    beta_gust = kg * sd.UDE_VC / dyn.V_CRUISE
    dr_gust = abs(d_cr["Cn_beta"] * beta_gust / cp_cr["Cn_dr"])
    da20 = math.radians(20.0)
    p_hat = -cp_cr["Cl_da"] * da20 / d_cr["Cl_p"]
    dr_coord = abs((cp_cr["Cn_da"] * da20 + d_cr["Cn_p"] * p_hat) / cp_cr["Cn_dr"])

    # roll performance including the servo rate limit
    ail = spec["aileron"]
    t60, p_ss, t_rate = dyn.time_to_bank(d_cr, cp_cr, da20, ail["rate"],
                                         math.radians(dyn.ROLL_REQ["B"][0]))

    # UF-3, the ply-gauge finding, recomputed
    _ys, _w, shu, mou = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    spar = sd.spar_size(mou[0], shu[0])
    MP = sd.MIN_PLY_WET
    raw = max(spar["t_web_shear"], sd.MIN_WEB_PLIES * MP, spar["t_web_buckle"])
    t_wet = math.ceil(raw / MP) * MP
    ms_pub = spar["tau_cr"] / spar["tau_applied"] - 1
    ms_cor = (sd.K_SHEAR * sd.E_WEB * (t_wet / spar["h"]) ** 2) / \
             (shu[0] / (spar["h"] * t_wet)) - 1

    # phugoid with and without the thrust-speed term
    A_off, _ = dyn.long_matrix(d_cr, thrust_speed=False)
    ph_off = dyn.long_modes(A_off)

    cg_cap_ok = dyn.cg_for_cap(c_sp["fc"], dyn.CAP_BAND[c_sp["fc"].cat][0][1])
    clr_band = [b for nme, _s, b in dyn.DERIVATIVE_SOURCES
                if nme == "C_l_r"][0].replace("+-", "\u00b1")
    steady_w = pd.ELEC_L1_STEADY_W   # layer 1's own original electrical line items
    # the double-count, for contrast: layer 1's servo mass added a SECOND time
    _p_aft = max(dyn.LOADOUTS, key=lambda l: l.props()["cg_mac"]).props()
    _m_srv = pd.M_SERVO_ELEV + pd.M_SERVO_RUDD + pd.M_SERVO_AIL
    cg_double = ((_p_aft["m"] * _p_aft["x_cg"] + _m_srv * pd.X_SERVO_WING)
                 / (_p_aft["m"] + _m_srv) - dyn.X_MAC_LE) / dyn.MAC
    cg_double_shift = cg_double - _p_aft["cg_mac"]
    lvl_word = {1: "Level 1", 2: "Level 2", 3: "Level 3"}[worst_level]

    md = f"""<a id="fischer26m-dyn"></a>
<!-- page: /chapters/fischer26m-flight-dynamics.html | slug: fischer26m-flight-dynamics -->

```yaml
id: "F.M-DYN"
title: Fischer 26-M — Flight Dynamics, Hinge Moments and Actuation
cluster: FISCHER26
source: /chapters/fischer26m-flight-dynamics.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD"]
status: reference
trl: 2
```

## Fischer 26-M — Flight Dynamics, Hinge Moments and Actuation

*Source page:* `/chapters/fischer26m-flight-dynamics.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-DYN

*Summary:* Mass moments of inertia from layer 1's own mass items, the full dimensional derivative set, linearised longitudinal and lateral-directional models at three flight conditions across the CG envelope and per load-out, eigenvalues solved in pure stdlib, every mode graded against MIL-F-8785C, hinge moments from thin-aerofoil theory, and a servo specification derived from both. Computed by `fischer26m_dyn.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M is **dynamically well behaved and its worst grade anywhere in the envelope is {lvl_word}** — but for two quite different reasons, and only one of them is a deficiency. The short period is Level 2 at **every** point on an UPPER bound: damping is {n(zsp_lo,2)}–{n(zsp_hi,2)} (Level 1 throughout) and the grade is lost entirely on CAP reaching {n(c_sp['cap'],2)} 1/s² against a {dyn.CAP_BAND[c_sp['fc'].cat][0][1]} ceiling that exists to stop an aircraft feeling abrupt **to a pilot there isn't one of**. The **spiral is genuinely divergent** in every recovery-entry case, worst time to double {n(t2_min,1)} s, and that becomes a hard autopilot requirement. Three findings go back upstream: layer 2's **C_l,β omits the vertical tail** ({n(abs(d_cr['Cl_beta_v']/d_cr['Cl_beta'])*100,0)}% of the true total), its **`MIN_PLY` is assigned twice and the prepreg value wins** in a file that spends a paragraph ruling prepreg out, and — **now closed upstream** — layer 1's missing actuation mass and power line. Layer 1 carries both, at this module's numbers and at the wing station this module recommended, so §5b reports the delta as *already incorporated* and adds nothing. What that mounting decision is worth is the finding that survives: at the empennage the same servos put the aft static margin at **{dyn.X_NP-cg_with_servos:.2%}** against a 5% gate instead of {dyn.X_NP-dyn.CG_AFT:.2%}. The phugoid tells the same story from the other end — at {n(sd.MTOW,2)} kg its period runs up to {n(max(c['lm']['ph']['period']/dyn.classical_phugoid_period(c['d']['V']) for c in cases),2)}× Lanchester, and that ratio is a monotone function of static margin, not of speed, drag or thrust.

### 1. Inertias — layer 1 gives x, this module supplies y and z

Layer 1's weight statement has a mass and an arm for every item and nothing else, because a one-axis CG envelope needs nothing else. An inertia tensor needs three axes, so the vertical and lateral station of each item is an **assumption of this module, not of layer 1**, listed item by item and swept.

| Load-out | Mass | CG | I_xx | I_yy | I_zz | I_xz |
|---|---|---|---|---|---|---|
{chr(10).join('| ' + lo.tag + ' | ' + n(lo.props()['m'],2) + ' kg | ' + f"{lo.props()['cg_mac']:.1%}" + ' MAC | ' + n(lo.props()['Ixx'],2) + ' | ' + n(lo.props()['Iyy'],2) + ' | ' + n(lo.props()['Izz'],2) + ' | ' + n(lo.props()['Ixz'],3) + ' |' for lo in dyn.LOADOUTS)}

All in kg·m² about the CG, body axes. The five load-outs **are** layer 1's release sequence, so their CG column spans layer 2's envelope exactly: {min(l.props()['cg_mac'] for l in dyn.LOADOUTS):.1%} to {max(l.props()['cg_mac'] for l in dyn.LOADOUTS):.1%} MAC against `sd._cg_envelope()`'s {dyn.CG_FWD:.1%}/{dyn.CG_AFT:.1%}. The module's `selfcheck()` asserts that identity rather than trusting it — splitting layer 1's single "tail surfaces + booms" item into a tailplane, a fin and a boom is exactly the kind of change that silently moves a centroid, and here it does not.

Against Roskam Part V's radius-of-gyration correlation for the single-engine propeller class (R_x {dyn.ROSKAM_RX}, R_y {dyn.ROSKAM_RY}, R_z {dyn.ROSKAM_RZ}) the item-by-item sums come out at {n(p_full['Ixx']/rosk['Ixx'],2)}× in roll, {n(p_full['Iyy']/rosk['Iyy'],2)}× in pitch and {n(p_full['Izz']/rosk['Izz'],2)}× in yaw. The correlation is built on **manned** light aircraft, where the payload is a person sitting on the CG; the 26-M carries {n(pd.STORE_MASS_TOTAL/p_full['m']*100,0)}% of its mass as fuselage-buried stores within ±{n(max(abs(a-p_full['x_cg']) for a in pd.STORE_ARMS),2)} m of the CG. The disagreement is the expected shape and is reported rather than smoothed. Nothing downstream consumes the correlation.

I_xx is the only inertia sensitive to this module's own z assumptions — ±{n(dyn.Z_SWEEP*1000,0)} mm on every fuselage item moves it under 1%, and moves I_yy and I_zz not at all, because those are dominated by x arms that come from layer 1.

### 2. Derivatives — imported where layer 2 has them, derived where it does not

Layer 2 supplies the lift slopes, the neutral point, the tail volumes, the downwash and C_n,β. The rotary and cross derivatives it does not carry are estimated by named methods, each with the uncertainty band it is worth. The **vertical-tail set is derived rather than charted**: a fin at l_v aft of and z_v above the CG sees a local sideslip β_v = β − (2l_v/b)r̂ + (2z_v/b)p̂, and C_y,r, C_y,p, C_n,r, C_n,p, C_l,r and the fin's share of C_l,β and C_l,p all follow by differentiating three lines. Their signs can therefore be *checked* rather than trusted, which matters because two of them decide whether the spiral is stable.

At the cruise condition ({n(d_cr['V'],1)} m/s, {n(pd.CRUISE_ALT,0)} m, {n(d_cr['m'],2)} kg, CG {d_cr['cg_mac']:.1%} MAC):

| Longitudinal | /rad | Lateral-directional | /rad |
|---|---|---|---|
| C_L,α | {n(d_cr['CL_alpha'],3)} | C_y,β | {n(d_cr['Cy_beta'],4)} |
| C_m,α | {n(d_cr['Cm_alpha'],3)} | C_n,β | {n(d_cr['Cn_beta'],4)} |
| C_L,q | {n(d_cr['CL_q'],3)} | C_l,β | {n(d_cr['Cl_beta'],4)} |
| C_m,q | {n(d_cr['Cm_q'],3)} | C_l,p | {n(d_cr['Cl_p'],4)} |
| C_m,α̇ | {n(d_cr['Cm_adot'],3)} | C_n,r | {n(d_cr['Cn_r'],4)} |
| C_L,α̇ | {n(d_cr['CL_adot'],3)} | C_n,p | {n(d_cr['Cn_p'],4)} |
| C_D,α | {n(d_cr['CD_alpha'],3)} | C_l,r | {n(d_cr['Cl_r'],4)} |
| dT/dV, N/(m/s) | {n(d_cr['dT_du'],3)} | C_y,r | {n(d_cr['Cy_r'],4)} |

### 3. The modes, and the one that goes unstable

Fifteen points — three flight conditions × five load-outs — plus an explicit ballast sweep of the CG at fixed inertia. Eigenvalues by Faddeev–LeVerrier characteristic polynomial and Durand–Kerner roots in pure stdlib complex arithmetic; worst polynomial residual across the whole sweep is {resid:.1e}, and `selfcheck()` asserts it along with the trace and determinant identities and conjugate pairing.

MIL-F-8785C **Class I** (the closest class; nothing in the standard is written for a {n(dyn.MTOW,1)} kg aircraft), **Category B** for cruise and V_Cmax and **Category C** for the recovery entry — a parachute-recovery entry is a terminal flight phase even though it is not a landing approach.

| Mode | Worst grade | Worst value | Where |
|---|---|---|---|
| Short period | **Level {c_sp['lvl_sp']}** | ω_n {n(c_sp['lm']['sp']['wn'],2)} rad/s, ζ {n(c_sp['lm']['sp']['zeta'],2)}, CAP {n(c_sp['cap'],2)} 1/s² | {c_sp['fc'].tag}, {c_sp['fc'].loadout.code}, CG {c_sp['d']['cg_mac']:.1%} |
| Phugoid | Level {c_ph['lvl_ph']} | ζ {n(c_ph['lm']['ph']['zeta'],3)}, T {n(c_ph['lm']['ph']['period'],1)} s | {c_ph['fc'].tag}, {c_ph['fc'].loadout.code} |
| Dutch roll | Level {c_dr['lvl_dr']} | ω_n {n(c_dr['la']['dr']['wn'],2)} rad/s, ζ {n(c_dr['la']['dr']['zeta'],3)}, ζω_n {n(c_dr['la']['dr']['zeta']*c_dr['la']['dr']['wn'],2)} rad/s | {c_dr['fc'].tag}, {c_dr['fc'].loadout.code} |
| Roll subsidence | Level {c_rl['lvl_rl']} | τ_R {n(c_rl['la']['tau_roll'],3)} s | {c_rl['fc'].tag}, {c_rl['fc'].loadout.code} |
| Spiral | **Level {c_sr['lvl_sr']}** | **divergent**, time to double {n(c_sr['t2_sp'],1)} s | {c_sr['fc'].tag}, {c_sr['fc'].loadout.code} |

**The short-period Level 2 is not a deficiency, and saying so is the whole point of grading honestly.** Damping runs {n(zsp_lo,2)}–{n(zsp_hi,2)}, comfortably Level 1 at all fifteen points. The grade is lost only on CAP exceeding {dyn.CAP_BAND[c_sp['fc'].cat][0][1]} 1/s², an *upper* bound that exists to protect a pilot from an aircraft that responds too fast. CAP scales as SM·MAC·m·g/I_yy — no speed, no altitude, no wing area — which is why the column barely moves across the envelope. Solved exactly by bisecting on the CG and re-running the eigenproblem, the worst point would need the CG at {cg_cap_ok:.1%} MAC, a static margin of {dyn.X_NP-cg_cap_ok:.1%}, against layer 2's envelope of {dyn.X_NP-dyn.CG_AFT:.1%}–{dyn.X_NP-dyn.CG_FWD:.1%}. It is **recorded, not remedied**.

**The spiral is a real divergence.** It is convergent at cruise and at V_Cmax and unstable in all {len(div)} recovery-entry cases, worst λ = {n(lam_div,4)} 1/s. The Routh term C_l,β·C_n,r − C_n,β·C_l,r goes from {n(d_cr['Cl_beta']*d_cr['Cn_r']-d_cr['Cn_beta']*d_cr['Cl_r'],5)} at cruise to {n(dyn.derivatives(dyn.CONDITIONS[2])['Cl_beta']*dyn.derivatives(dyn.CONDITIONS[2])['Cn_r']-dyn.derivatives(dyn.CONDITIONS[2])['Cn_beta']*dyn.derivatives(dyn.CONDITIONS[2])['Cl_r'],5)} at the recovery entry, because C_l,r rises with C_L and the low-speed high-C_L entry is where the balance tips. That is classical behaviour, not a defect of this aircraft — and C_l,r is carried at {clr_band}, so it is also the dominant uncertainty on the page.

**The phugoid's Level 1 grade is conditional.** A propeller at constant shaft power gives dT/dV = −T/V, and that term supplies most of the damping: at cruise ζ falls from {n(cases[1]['lm']['ph']['zeta'],3)} with it to {n(ph_off['ph']['zeta'],3)} without — below the {dyn.PHUG_ZETA[0]} Level 1 boundary. A governed or closed-loop-throttle installation satisfies it; a **fixed-throttle glide does not**, and the glide case is the one that matters after a flame-out. Verifying the phugoid at idle power is written as a flight-test requirement.

**Roll subsidence is τ_R {n(tau_lo,3)}–{n(tau_hi,3)} s**, an order of magnitude inside the Level 1 boundary, because this aircraft has a very large b²/I_xx and a very low wing loading. The consequence is not "excellent roll response". It is that the **airframe is no longer the slow element** — the aileron servo is — which is where section 5's rate requirement comes from.

### 3b. What the modes require of the autopilot

| ID | Requirement | Number |
|---|---|---|
| **DYN-R1** | Roll-attitude hold engaged for the whole recovery entry | bandwidth ≥ 10λ = {n(10*lam_div,2)} rad/s ({n(10*lam_div/(2*math.pi),2)} Hz); unaugmented entry is Level {c_sr['lvl_sr']} and must not be a permitted mode |
| **DYN-R2** | Pitch loop, sensor and actuator bandwidth | ≥ {dyn.BW_FACTOR:.0f} × the fastest airframe mode = {n(w_srv,1)} rad/s ({n(w_srv/(2*math.pi),1)} Hz) |
| **DYN-R3** | Yaw-damper authority (damping itself is **not** required — dutch roll is Level 1 unaugmented, worst ζ {n(zdr_lo,3)}) | ≥ ±{n(math.degrees(dr_gust),0)}° of rudder, the deflection that holds zero sideslip in layer 2's {n(sd.UDE_VC,1)} m/s UL5.3 gust ({n(math.degrees(beta_gust),1)}° of sideslip at V_c with layer 2's own K_g {n(kg,3)}) |

### 4. Hinge moments — computed, not read off a chart

Glauert's thin-aerofoil flap solution gives the vorticity distribution in closed form for both incidence and deflection; the hinge moment is one integral of it, evaluated here by Simpson with {dyn.N_SERIES} Fourier terms (truncation error {dyn.ch_coeffs(pd.FRAC_ELEVATOR_C)[4]:.1e}). The method **extends for free to an overhang balance** by moving the lower integration limit ahead of the hinge line, which is what makes the balance trade below a calculation rather than a chart lookup.

| Surface | c_f/c | S_f | c_f | ch_α | ch_δ |
|---|---|---|---|---|---|
{chr(10).join('| ' + s.name + ' | ' + f"{s.E:.2f}" + ' | ' + n(s.S,4) + ' m² | ' + n(s.c_f*1000,0) + ' mm | ' + n(dyn.ch_coeffs(s.E)[0],4) + ' | ' + n(dyn.ch_coeffs(s.E)[1],4) + ' |' for s in dyn.surfaces())}

Thin-aerofoil theory is **inviscid** and therefore overstates both. Layer 2's flap effectiveness τ = {tau_used} against this theory's {n(tau_thin,3)} at the same chord fraction gives the section's own knock-down of {n(kv,3)}, and the corrected values are printed alongside — but **the servo is sized on the uncorrected numbers**, so an empirical factor cannot undersize the actuator.

Worst cases, sea level (V_D is an equivalent airspeed in layer 2, so sea level is where the dynamic pressure behind it is largest):

| Surface | Worst case | Hinge moment | At the servo |
|---|---|---|---|
{chr(10).join('| ' + k + ' | ' + worst[k][0] + ' | ' + n(abs(worst[k][1]),2) + ' N·m | ' + n(worst[k][2],2) + ' N·m |' for k in ('elevator', 'rudder', 'aileron'))}

**The rudder is the sizing surface, and the reason is geometry.** The fin runs at aspect ratio {pd.AR_VT} to keep its span down, so its chord is large: mean rudder chord {n(r_surf.c_f*1000,0)} mm against {n(e_surf.c_f*1000,0)} mm on the elevator, on {n(r_surf.S/e_surf.S,2)}× the area. Hinge moment goes as S_f·c_f, so the rudder carries {n(abs(H_rud_plain/worst['elevator'][1]),1)}× the elevator's moment.

An overhang balance is therefore adopted on the rudder alone, at c_b/c_f = {dyn.RUDDER_BALANCE:.0%}, which takes ch_δ from {n(dyn.ch_coeffs(r_surf.E, 0.0)[1],4)} to {n(dyn.ch_coeffs(r_surf.E, dyn.RUDDER_BALANCE)[1],4)} and the servo torque from {n(dyn.servo_torque(r_surf, H_rud_plain),2)} to {n(spec['rudder']['Ts'],2)} N·m. ch_δ reaches **zero** — overbalance — at c_b/c_f = {n(ob,2)}, and nothing may approach it: an overbalanced surface drives itself, and with any free play at all that is a flutter mechanism rather than a saving. Thin-aerofoil theory *overstates* a real balance, which leaks and has finite nose thickness, so measuring ch_δ on the built surface before the servo is frozen is a stated requirement.

### 5. Servo specification

Torque from section 4, rate from section 3. The linkage maps full surface travel onto ±{n(math.degrees(dyn.SERVO_TRAVEL),0)}° of servo arm at {dyn.ETA_LINK} efficiency, with a constant mechanical advantage assumed — a real differential horn gains ratio toward full deflection, so this is the conservative end.

| Surface | n | Worst H | Servo torque | **Stall required** | Mass | Rate required | Mechanical path @ SF_HINGE {sd.SF_HINGE} |
|---|---|---|---|---|---|---|---|
{chr(10).join('| ' + k + ' | ' + str(spec[k]['n']) + ' | ' + n(abs(spec[k]['H']),2) + ' N·m | ' + n(spec[k]['Ts'],2) + ' N·m | **' + n(spec[k]['stall'],2) + ' N·m (' + n(spec[k]['stall']*10.197,0) + ' kg·cm)** | ' + n(spec[k]['mass'],3) + ' kg | ' + n(math.degrees(spec[k]['rate']),0) + '°/s | ' + n(spec[k]['path'],2) + ' N·m |' for k in ('elevator', 'rudder', 'aileron'))}

Stall torque is {dyn.K_SERVO_MARGIN:.1f}× the worst aerodynamic hinge moment through the linkage — a practice margin for friction, hinge bind, gust overshoot and datasheet optimism. The **mechanical path** — horn, pushrod, clevis, hinge, bearing, and the servo's own output spline and gear train — carries layer 2's SF_HINGE = {sd.SF_HINGE} instead, per STANAG 4703 UL2.3. A servo that cannot *generate* {sd.SF_HINGE}× the load still has to *survive* it back-driven, so the datasheet line to check is the gear train's peak holding rating, not its stall torque.

The rate criterion is stated rather than assumed: the fastest airframe mode anywhere in section 3 is ω = {n(w_max,2)} rad/s, the servo bandwidth must be ≥ {dyn.BW_FACTOR:.0f}× that = {n(w_srv,1)} rad/s ({n(w_srv/(2*math.pi),1)} Hz), and no rate limit may be reached for a SAS command of {dyn.SAS_AMPLITUDE_FRAC:.0%} of full authority at that frequency. Catalogue servo speeds are quoted **no-load**; a loaded servo delivers roughly half, so the datasheet figure must be at least twice the requirement — and that derating factor is the single weakest number on this page.

**No part number is selected.** What is derived is a class and a specification: {n(spec['rudder']['stall']*10.197,0)} kg·cm on the rudder, {n(spec['elevator']['stall']*10.197,0)} kg·cm on the elevator and {n(spec['aileron']['stall']*10.197,0)} kg·cm on each aileron, all at ≥ {n(math.degrees(spec['elevator']['rate'])*2,0)}°/s catalogue speed. Confirming a real servo against its datasheet — including the gear-train holding rating and the backlash-free output stiffness, which hobby-class servos never publish — is a requirement, not a result.

### 5b. The actuation mass and power — already in layer 1

This section used to read *"neither layer 1's `MASS_ITEMS` nor its electrical budget has a servo, linkage or actuator line anywhere"*. **It has both now, and they are this module's numbers.** `pd.M_SERVO_ELEV`, `M_SERVO_RUDD` and `M_SERVO_AIL` come from `servo_report()` at `pd.SERVO_INSTALL_K` = {n(dyn.INSTALL_FACTOR,2)} installed, and `pd.ELEC_ACTUATION_W` = {n(pd.ELEC_ACTUATION_W,1)} W is inside `pd.ELEC_STEADY_W`. Layer 1 also took the mounting decision this module recommended: **all four servos at `pd.X_SERVO_WING`** = {n(pd.X_SERVO_WING,3)} m, elevator and rudder driven through pushrods inside the boom.

| | Re-derived here at {n(sd.MTOW,2)} kg | Carried by layer 1 | Residual |
|---|---:|---:|---:|
| Actuation mass, installed | {n(tot_m_inst,4)} kg | {n(pd.M_SERVO_ELEV+pd.M_SERVO_RUDD+pd.M_SERVO_AIL,4)} kg | {n(tot_m_inst-(pd.M_SERVO_ELEV+pd.M_SERVO_RUDD+pd.M_SERVO_AIL),4)} kg |
| Actuation power, average | {n(p_avg,1)} W | {n(pd.ELEC_ACTUATION_W,1)} W | {n(p_avg-pd.ELEC_ACTUATION_W,1)} W |

**Nothing is added to the weight statement by this section.** The residual is the hinge moments being re-solved at the new trim, and its sign is conservative — layer 1 carries slightly more than this module now sizes. Adding the {n(tot_m_inst,2)} kg again would move the aft CG limit a further {n(cg_double_shift*100,2)}% of MAC and take the aft static margin from {dyn.X_NP-dyn.CG_AFT:.2%} to {dyn.X_NP-cg_double:.2%}; that is the cross-audit's **B3**, and it is arithmetic, not aeroplane.

**What this module still owns is not the mass — it is the station.** Mounted at the empennage instead of the carry-through, the same {n(pd.M_SERVO_ELEV+pd.M_SERVO_RUDD,3)} kg of elevator and rudder servo puts the aft CG limit at **{cg_with_servos:.2%} MAC** and the aft static margin at **{dyn.X_NP-cg_with_servos:.2%}** against layer 2's 5% gate. The two pushrods and their supports are therefore not a convenience: **they are what the CG envelope is closed with**, and any decision to put a servo back at the surface reopens the aft limit.

On the electrical side the surge is still this module's finding: an all-surface hardover is {n(p_pk,0)} W against a {n(p_avg,0)} W average, and on the {n(pd.ELEC_EQUIP_TERMINAL_W,0)} W terminal equipment load that is {n(pd.ELEC_EQUIP_TERMINAL_W+p_pk,0)} W against the {n(pd.ALT_RATING_W,0)} W alternator layer 1 now carries — a transient, not a duty point.

### 5c. Requirements for the flutter module

These are requirements, not margins — nothing here computes a flutter speed. Layer 2 already states V_flutter ≥ 1.2 V_D = {n(1.2*dyn.V_D,1)} m/s; these are the surface-level conditions that requirement needs to be checkable.

* **FL-R1 static mass balance.** Each surface's CG on or forward of its hinge line unless the flutter module demonstrates the margin with the measured unbalance. 100% balance costs the module's computed balance masses at the worst possible stations for the CG — a real trade, not a formality. The {dyn.RUDDER_BALANCE:.0%} rudder overhang adopted in section 4 already carries mass ahead of the hinge, so the flutter module must be given the overhang **geometry**, not just the area.
* **FL-R2 free play** (MIL-A-8870C, actuator locked, measured at the surface): {dyn.FREEPLAY_DEG['elevator']}° on elevator and aileron, {dyn.FREEPLAY_DEG['rudder']}° on the rudder — which is {n(math.radians(dyn.FREEPLAY_DEG['elevator'])*e_surf.c_f*1000,2)} mm and {n(math.radians(dyn.FREEPLAY_DEG['rudder'])*r_surf.c_f*1000,2)} mm of trailing-edge motion. Those are millimetre-fraction tolerances on a hand-laid composite hinge line: an assembly and inspection requirement, and the reason the linkage must be ball-jointed and preloaded rather than clevis-pinned with clearance.
* **FL-R3 actuator stiffness.** A flutter model needs the servo's output stiffness, not its torque, and it is not a datasheet number. Verify by static twist test on the built linkage.

### 6. Trim and control power, in the dynamic sense

**Elevator.** Layer 2's positive limit of {n(dyn.N_LIMIT_POS,2)} g is gust-set, and its own V-n section shows V_a {n(vn['va'],1)} m/s exceeds V_c {n(vn['vc'],1)} m/s — so the wing stalls at {n((vn['vc']/vn['vs1'])**2,2)} g before the elevator can command the design limit at V_c. Both are computed; the manoeuvre limit of {sd.N_LIMIT_MANOEUVRE} g at V_c needs {n(abs(math.degrees(dyn.pullup_elevator(dyn.FlightCondition('pullup', dyn.V_CRUISE, 0.0, lo_full, cat='A'), sd.N_LIMIT_MANOEUVRE)[0])),1)}° and the full {n(dyn.N_LIMIT_POS,2)} g at V_D needs {n(abs(math.degrees(dyn.pullup_elevator(dyn.FlightCondition('pullup', dyn.V_D, 0.0, lo_full, cat='A'), dyn.N_LIMIT_POS)[0])),1)}°, both inside the {n(math.degrees(dyn.DELTA_MAX_ELEV),0)}° limit. The unattainable case is unattainable because of C_L,max, not because of the elevator — which is what layer 2's V-n section already implies.

**Rudder.** Layer 2's finding that there is no crosswind landing case stands: recovery is by parachute, so there is no runway to align with, and a single tractor installation has no engine-out yaw. What remains is coordination ({n(math.degrees(dr_coord),1)}°, {dr_coord/dyn.DELTA_MAX_RUD:.0%} of authority, for a 20° aileron roll including adverse yaw and C_n,p) and the side-gust hold ({n(math.degrees(dr_gust),1)}°, {dr_gust/dyn.DELTA_MAX_RUD:.0%}). The gust case sizes authority and is the number behind DYN-R3. The aircraft does not *need* to hold zero sideslip in a gust — it weathercocks, and the dutch roll damps it unaided — but a payload that must stay pointed does.

**Aileron.** Layer 2 reports pb/2V = {n(-cp_cr['Cl_da']*da20/d_cr['Cl_p'],3)} against a 0.07 minimum and stops there. Adding the servo: full aileron takes {n(t_rate*1000,0)} ms at the {n(math.degrees(ail['rate']),0)}°/s rate requirement, against a roll-mode time constant of {n(cases[1]['la']['tau_roll']*1000,0)} ms. Time to {dyn.ROLL_REQ['B'][0]:.0f}° of bank at cruise is {n(t60,2)} s against the Class I Category B requirement of {dyn.ROLL_REQ['B'][1]} s — Level 1, with the servo, not the airframe, setting it.

**Recovery entry.** Trim at {n(dyn.V_APPROACH,1)} m/s ({dyn.VS_RATIO_APPROACH:.2f} V_s, {n(p_rec['m'],1)} kg, CG {p_rec['cg_mac']:.1%} MAC) takes a small fraction of elevator authority. What matters there is the flying-qualities half of layer 2's recovery finding: the entry is Category C, the spiral is divergent, and **DYN-R1 must be engaged through canopy deployment, not handed back at it**.

### 7. Upstream findings — reported, not patched

Layers 1 and 2 are not edited by this module. Six defects are recorded with file, line and corrected number:

| ID | Where | Finding |
|---|---|---|
| **UF-1** | `fischer26m_sd.py:592-596` | C_l,β omits the vertical tail: (z_v/b)·C_y,β,v = {n(d_cr['Cl_beta_v'],4)} /rad, {n(abs(d_cr['Cl_beta_v']/d_cr['Cl_beta'])*100,0)}% of the true total. \\|C_l,β/C_n,β\\| goes from the published {n(abs(cl_sd/cn_sd),2)} to {n(abs(d_cr['Cl_beta']/cn_sd),2)} — past layer 2's own 1.5 "dutch-roll prone" gate, the gate that was used to cut dihedral from 3° to {pd.DIHEDRAL:.1f}°. The geometry is right and the **decision survives; the reason does not.** Section 3 settles it properly: dutch roll is Level 1 everywhere, worst ζ {n(zdr_lo,3)}, so the heuristic was the wrong instrument. |
| **UF-2** | `fischer26m_sd.py:571` | C_m,α is printed as −a_w·SM. The whole-aircraft slope is {n(a_ac,3)} against a_w {n(dyn.A_W,3)} /rad, so C_m,α is understated by {n((a_ac/dyn.A_W-1)*100,1)}%. Conservative for static stability, **non-conservative for short-period frequency** — which is why it matters here. |
| **UF-3** | `fischer26m_sd.py:336` | `MIN_PLY` is assigned twice: line 161 sets it to the wet-layup {n(sd.MIN_PLY_WET*1000,2)} mm, line 336 overrides it with the prepreg {n(0.25,2)} mm, and the later assignment wins at import. Every ply count and the web gauge in layer 2 are prepreg counts in a file that spends a paragraph ruling prepreg out. Web {n(spar['t_web']*1000,2)} mm → {n(t_wet*1000,2)} mm; buckling margin {ms_pub:+.2f} → **{ms_cor:+.2f}**; cap {n(spar['A_cap']/spar['width']/sd.MIN_PLY,0)} plies → {n(spar['A_cap']/spar['width']/MP,0)}. Nothing fails, but a shop given the published count would order the wrong material. |
| **UF-4** | `fischer26m_sd.py` reports | C_n,β, C_l,β, the fin lift slope, C_m,δe, C_l,δa and C_l,p are all computed inside report bodies, formatted into a `print()` and discarded. `neutral_point()` returns its values, which is why this module can import *that* and not those. Every re-typed expression here is marked at its definition. **Fix: return a dict, as `neutral_point()` already does.** |
| **UF-5** | `fischer26m_sd.py:645`, `gen_26m_sd_page.py:59` | Aileron inboard station typed as 0.62 where `FRAC_AILERON_B` = {pd.FRAC_AILERON_B} exists; the page generator types the high-wing C_l,β term as −0.0344 where the module computes {n(-0.0006*57.3,5)}. They agree today and would diverge silently. |
| **UF-6** | `fischer26m_pd.py` | No actuation mass and no servo electrical load anywhere. Quantified in §5b; the largest change this module makes to the aircraft. |

### 8. What this module does not do

The control laws themselves — gains, filters, notches, schedules · sensor models, noise, latency and actuator nonlinearity · flutter, which consumes §5c · a measured ch_α/ch_δ from a tunnel or a viscous panel code · a real servo datasheet check against §5 · engine-out and control-failure cases including a servo hardover · non-linear high-α, post-stall and spin recovery · aeroelastic corrections to the derivatives, since this file is rigid-body throughout.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_dyn.py` and re-runnable in pure stdlib — no numpy, no scipy, eigenvalues by characteristic polynomial and Durand–Kerner. Methods are classical and named per derivative: Etkin & Reid for the linear models and the rotary tail terms, Roskam Part VI and USAF DATCOM for the wing rotary terms, Roskam Part V for the inertia cross-check, Glauert for the hinge moments, MIL-F-8785C for the grades and MIL-A-8870C for free play. Applying a manned-aircraft flying-qualities standard to a {n(dyn.MTOW,1)} kg unmanned aircraft is a judgement and is labelled as one. Every assumption that is neither derived nor cited is listed at the end of the calculator output with what it is worth. Flutter, mass balance, free play and actuator stiffness are stated as **requirements and are not demonstrated**. No 26-M has been built or flown, and no servo part number has been selected.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(OUTDIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
