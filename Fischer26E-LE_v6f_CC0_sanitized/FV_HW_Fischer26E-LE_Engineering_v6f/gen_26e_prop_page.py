#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_prop.md from fischer26e_prop.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_prop as pr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_prop.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pr.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    P = pr.PROP
    cr, la, st, ch = pr.CRUISE, pr.LAUNCH_PT, pr.STATIC_SL, pr.CORNER_HOT
    lc = pr.LAUNCH
    Js = (0.0, 0.2, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8)
    rows_map = [pr.bemt_J(P, J, pd.RHO_CR, pd.T_CR, pd.MU_CR, 3000.0) for J in Js]
    map_rows = "\n".join(f"| {r['J']:.2f} | {r['CT']:.4f} | {r['CP']:.4f} | {r['eta']:.3f} | {r['n_stall']} |"
                         for r in rows_map)
    fam_rows = "\n".join(
        f"| {r['prop'].name} | {r['prop'].PD:.2f} | "
        + ("—" if r["cruise"] is None else f"{r['cruise']['eta_prop']:.3f}") + " | "
        + ("—" if r["cruise"] is None else f"{r['cruise']['P_el_total']:.0f}") + " | "
        f"{r['launch']['grad']:.3f} | {r['static']['T']:.1f} | {r['static']['T_wind']:.0f} | {r['M_tip']:.3f} | {r['corner']['roc']:.2f} | "
        + (("**chosen**" + ("" if not pr.SCREEN_REASONS[r['prop']] else " — FAILS " + "; ".join(pr.SCREEN_REASONS[r['prop']])))
           if r is pr.CHOSEN_ROW else ("ok" if not pr.SCREEN_REASONS[r['prop']] else
                                       "; ".join(pr.SCREEN_REASONS[r['prop']]))) + " |"
        for r in pr.SCREEN)
    pts = [(f"cruise {pd.CRUISE_ALT:,.0f} m ISA", cr), ("cruise, end-of-mission pack", pr.CRUISE_END_OF_MISSION),
           (f"cruise ISA{pd.DT_COLD:+.0f}", pr.CRUISE_COLD), (f"cruise ISA{pd.DT_HOT:+.0f}", pr.CRUISE_HOT),
           ("launch WOT, 1.2 Vs, SL", la), ("static WOT, SL", st)] + \
          [(f"climb WOT 1.3 Vs, {h:,.0f} m", pr.CLIMB_PTS[h]) for h in pr.CLIMB_ALTS] + \
          [(f"corner WOT {pd.CRUISE_ALT_MAX:,.0f} m ISA", pr.CORNER_ISA),
           (f"corner WOT ISA{pd.DT_HOT:+.0f}", ch), (f"corner WOT, {pd.T_AMB_MAX:+.0f} °C ambient", pr.BRIEF_HOT)]
    pt_rows = "\n".join(
        f"| {lbl} | {p['V']:.2f} | {p['rpm']:,.0f} | {p['J']:.2f} | {p['T']:.1f} | {p['eta_prop']:.3f} | "
        f"{p['P_shaft']:.0f} | {p['I_q']:.1f} | {p['eta_m']:.3f} | {p['P_el_total']:.0f} | {p['T_wind']:.0f} | "
        f"{p.get('limiter', 'thrust = drag')} |" for lbl, p in pts)
    band_rows = "\n".join(f"| {name} | {c['eta_prop']:.3f} | {c['P_el_total']:.0f} | {k['eta_prop']:.3f} | {k['roc']:.2f} |"
                          for name, var, c, k, l, s_ in pr.BAND)
    mission_rows = "\n".join(f"| {lbl} | {t:.2f} | {t - pr.T_ONSTATION_L1:+.2f} |" for lbl, t in (
        (f"layer 1 as published (η {pd.ETA_PROP_CRUISE:.3f} / {pd.ETA_PROP_CLIMB:.3f}, its R-PD-MOTOR table and motor model)",
         pr.T_ONSTATION_L1),
        (f"`pd.endurance_at` with η {pr.ETA_PROP_CRUISE_BEMT:.3f} / {pr.ETA_PROP_CLIMB_BEMT:.3f} swapped in", pr.T_ONSTATION_ETA_SWAP),
        ("… + the BEMT WOT shaft power in place of `pd.shaft_power_available`", pr.T_ONSTATION_ETA_SWAP_BEMT),
        ("**full chain**: that climb + this module's cruise P_el", pr.T_ONSTATION_FULL),
        ("full chain, LOW band", pr.T_ONSTATION_FULL_LO),
        ("full chain, HIGH band", pr.T_ONSTATION_FULL_HI)))
    sens_rows = "\n".join(f"| {lbl} ({cells[0][1]:.3f}) | " + " | ".join(f"{t:.2f} h ({Pw:.0f} W)" for ls, eta, Pw, t in cells) + " |"
                          for lbl, cells in pr.SENSITIVITY)
    p500 = pr.CLIMB_PTS[pd.FIELD_ELEV_DESIGN]
    ptop = pr.CLIMB_PTS[pd.CRUISE_ALT]
    met = pr.T_ONSTATION_FULL >= pd.T_ONSTATION_REQ
    met_lo = pr.T_ONSTATION_FULL_LO >= pd.T_ONSTATION_REQ
    eta_in = abs(pr.ETA_PROP_CRUISE_BEMT - pd.ETA_PROP_CRUISE) <= pr.CONV_TOL_ETA
    conv_rows = "\n".join(
        f"| {name} | {mine:.4g} | {ref:.4g} | "
        + (f"{mine - ref:+.3f} | {tol:.3f}" if kind == "abs" else f"{mine / ref - 1:+.1%} | {tol:.1%}")
        + f" | {'inside' if abs(pr._conv_delta(mine, ref, kind)) <= tol + 1e-12 else '**outside**'} | `pd.{sym}` |"
        for name, mine, ref, tol, kind, sym in pr.CONVERGENCE)
    table_rows = "\n".join(f"| {rho:.4f} | {P:.0f} | {Pr:.0f} | {P/Pr-1:+.1%} | {Pu:.0f} | {Pur:.0f} | {Pt:.0f} |"
                           for rho, P, Pr, Pu, Pur, Pt in pr.WOT_TABLE_CHECK)
    if pr.PROP_GATES_MET:
        gate_txt = (f"meets every gate (launch gradient {pr.GRAD_LAUNCH:.3f} against {pd.CAT_CLIMB_GATE:.2f}, hot-corner climb "
                    f"{ch['roc']:.2f} m/s against {pr.ROC_CORNER_GATE:.1f}, tip M {pr.CHOSEN_ROW['M_tip']:.3f} against {pr.M_MODEL_MAX:.1f})")
    else:
        fc = pr.F_CORNER_GATE
        need = ("no motor along the similarity laws holds it on this prop" if fc is not None and math.isinf(fc)
                else f"the pair needs {fc:.3f}× the U11's power to hold it, against layer 1's {pr.F_MOTOR:.2f}×")
        gate_txt = (f"is the rule's pick among the pairs that meet layer 1's gates and still **FAILS** a gate — {'; '.join(pr.SCREEN_REASONS[P])} — "
                    f"({need}; until then it is an `ops` launch limit, R-PROP-7); no prop in the family meets every gate")
    thermal_txt = ("the winding verdict, the hot-climb current limit and the rail dwell are now `fischer26e_install.py`'s "
                   "(one thermal model, on this file's losses; A-46) — this file evaluates its copper at")
    roc_txt = (f"rises with altitude ({p500['roc']:.2f} m/s at {pd.FIELD_ELEV_DESIGN:,.0f} m, {ptop['roc']:.2f} at "
               f"{pd.CRUISE_ALT:,.0f} m): thinner air lets a torque-limited prop turn faster"
               if ptop["roc"] > p500["roc"] else
               f"falls with altitude ({p500['roc']:.2f} m/s at {pd.FIELD_ELEV_DESIGN:,.0f} m, {ptop['roc']:.2f} at "
               f"{pd.CRUISE_ALT:,.0f} m): the back-EMF ceiling governs the upper climb")
    aw = max(pr.LOCKED_VD['a_w_max'], pr.LOCKED_GLIDE['a_w_max'], pr.WINDMILL_VD['a_w_max'])
    bw = pr.BLADE_WORD[P.B]
    fam_words = " and ".join(f"{pr.BLADE_WORD[B]}-blade" for B in pr.BLADE_COUNTS)
    if P.D_in != pd.PROP_D_IN:
        resel_txt = (f"The family now runs to {max(pr.DIAMETERS_IN):.0f} in and covers {fam_words} props, each on its own re-wound motor, with the "
                     f"tip Mach a gate (≤ {pr.M_MODEL_MAX:.1f}, the section model's range): the choice moves from layer 1's "
                     f"{pd.PROP_D_IN:.0f} in to the **{P.name}** (tip M {pr.TIP_MACH_MAX:.3f} at worst), "
                     f"{pr.BEST_28['cruise']['P_el_total'] - pr.P_EL_CRUISE_W:.0f} W below the best {pd.PROP_D_IN:.0f} in pair at cruise "
                     f"and {pr.PROP_MASS_DELTA*1000:+.0f} g of prop. ")
    else:
        resel_txt = (f"The family now runs to {max(pr.DIAMETERS_IN):.0f} in and covers {fam_words} props with the tip Mach a gate; "
                     f"the {pd.PROP_D_IN:.0f} in choice holds. ")

    md = f"""<a id="fischer26e-prop"></a>
<!-- page: /chapters/fischer26e-propulsion.html | slug: fischer26e-propulsion -->

```yaml
id: "F.E-PROP"
title: Fischer 26E — Propulsion
cluster: FISCHER26
source: /chapters/fischer26e-propulsion.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.1"]
related: ["F.M-PROP", "F.E-SIG", "F.E-OPS"]
influences: ["F.E-PD", "F.E-SYS", "F.E-REC", "F.E-SIG"]
status: reference
trl: 2
```

## Fischer 26E — Propulsion

*Source page:* `/chapters/fischer26e-propulsion.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-PROP

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* A blade-element/momentum propeller map for a folding {fam_words} family, the motor that layer 1's R-PD-MOTOR requirement asks for (the U11-II class scaled in torque and KV, solved here), a loss-model motor with its winding thermal limit, the ESC and the pack sag behind it, the powertrain equilibria at every mission flight point, and layer 1's mission re-run on the efficiencies that come out — on the re-baselined {pd.MTOW:.1f} kg, {pd.S_REF:.2f} m² aircraft. Closes R-PD-PROP. Computed by `fischer26e_prop.py`; this page is generated from it.

> **KEY TAKEAWAY:** {resel_txt}R-PD-MOTOR {'is realisable' if pr.WOT_TABLE_CONVERGED else 'is NOT met by the scaled U11 inside the tolerance'}: a U11-class outrunner with **{pr.MOTOR_KQ:.3f}× the torque ({pr.Q_MAX:.2f} Nm) and KV {pr.KV:.1f}** delivers layer 1's {pr.F_MOTOR:.2f}× table to within **{pr.WOT_TABLE_WORST:.1%}** at every density on the **{P.name}**, at a torque-scaled {pr.MOTOR_MASS:.3f} kg against the {pd.MOTOR_MASS:.3f} kg layer 1 carries ({pr.MOTOR_MASS_DELTA*1000:+.0f} g: the torque a pair needs is set by the prop it turns). The {P.name} {gate_txt}. On {pd.MTOW:.1f} kg the cruise efficiency is **{pr.ETA_PROP_CRUISE_BEMT:.3f}** [{pr.ETA_PROP_CRUISE_LO:.3f} .. {pr.ETA_PROP_CRUISE_HI:.3f}] against layer 1's {pd.ETA_PROP_CRUISE:.3f} snapshot ({'inside' if eta_in else 'outside'} the {pr.CONV_TOL_ETA:.3f} tolerance), and on the full chain the aircraft holds station **{pr.T_ONSTATION_FULL:.2f} h** [{pr.T_ONSTATION_FULL_LO:.2f} .. {pr.T_ONSTATION_FULL_HI:.2f}] against layer 1's {pr.T_ONSTATION_L1:.2f}: the {pd.T_ONSTATION_REQ:.1f} h requirement is **{'met' if met else 'FAILED'} by {pr.T_ONSTATION_FULL - pd.T_ONSTATION_REQ:+.2f} h at nominal and {'met' if met_lo else 'FAILED'} at the low band**. Launch releases at gradient {pr.GRAD_LAUNCH:.3f} ({'met' if pr.GRAD_LAUNCH >= pd.CAT_CLIMB_GATE else 'FAILED'} against {pd.CAT_CLIMB_GATE:.2f}; on the U11 it would be {pr.LAUNCH_U11['grad']:.3f}); {thermal_txt} {st['T_wind']:.0f} °C (static ISA) / {pr.STATIC_SL_HOT['T_wind']:.0f} °C (ISA{pd.DT_HOT:+.0f}); R-PROP-5 is now the ESC loss map on the bench.

### 1. The propeller family and the choice

A folding {bw}-blade, because the aircraft is recovered under a parachute onto an airbag with the pusher hub at the back of the pod, glides down from {pd.H_AGL_DESIGN:,.0f} m AGL prop-folded, and must clear the {n(pd.BOOM_SPACING,3)} m boom spacing (the {P.name} leaves {n((pd.BOOM_SPACING - pd.BOOM_D - pr.PROP_D)/2*1000,0)} mm to each boom). Constant geometric pitch on the chord line, a stated parabolic chord law (solidity {pr.PROP_SOLIDITY:.4f}, blade aspect ratio {pr.BLADE_AR:.2f}), Clark-Y class section. {len(pr.DIAMETERS_IN)} diameters ({min(pr.DIAMETERS_IN):.0f}–{max(pr.DIAMETERS_IN):.0f} in) at {len(pr.PITCH_RATIOS)} pitch ratios and {len(pr.BLADE_COUNTS)} blade counts were screened, each prop on its own R-PD-MOTOR motor (the similarity laws applied per prop, the chosen pair then solved exactly); the rule is the lowest cruise electrical power among those that hold cruise below the modulation ceiling, deliver layer 1's WOT table at both ends to within {pr.WOT_TABLE_TOL:.0%}, make the launch gate (gradient ≥ {pd.CAT_CLIMB_GATE:.2f}), keep the tip Mach at every screened WOT point (launch, static, hot corner, ISA climb at {pd.CRUISE_ALT_MAX:,.0f} m) inside the section model's {pr.M_MODEL_MAX:.1f}, and hold {pr.ROC_CORNER_GATE:.1f} m/s at the hot mountain corner (an ASSUMED operational floor). On the exact motor the chosen pair's gate verdict {'is unchanged' if pr.SELECTION_STABLE else 'CHANGES'}.

| Prop | P/D | η cruise | P_el W | launch gradient | static N | static T_w °C | tip M | corner RoC m/s | verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
{fam_rows}

The chosen **{P.name}** (P/D {P.PD:.2f}) weighs {pr.PROP_MASS_BUILT*1000:.0f} g by geometry (blades {pr.PROP_BLADE_MASS*1000:.0f} g at an ASSUMED fill, hub {pr.HUB_MASS*1000:.0f} g) against the {pd.PROP_MASS*1000:.0f} g snapshot in layer 1's *motor + ESC + propeller + mount* row: **{pr.PROP_MASS_DELTA*1000:+.0f} g**. The best hot-corner climb in the family is the {pr.CORNER_BEST_ROW['prop'].name} at {pr.CORNER_BEST_ROW['corner']['roc']:.2f} m/s ({'; '.join(pr.SCREEN_REASONS[pr.CORNER_BEST_ROW['prop']]) or 'every gate met'}). The best three-blade pair is the {pr.BEST_3BL['prop'].name} at {pr.BEST_3BL['cruise']['P_el_total']:.0f} W ({'; '.join(pr.SCREEN_REASONS[pr.BEST_3BL['prop']]) or 'every gate met'}){'' if P.B == 3 else f", {pr.BEST_3BL['cruise']['P_el_total'] - pr.P_EL_CRUISE_W:+.0f} W against the chosen two-blade"}.{f" The choice sits on the family's largest diameter and the tip Mach at its P/D falls with diameter ({pr.TIP_MACH_TREND[0][1]:.3f} → {pr.TIP_MACH_TREND[1][1]:.3f}), so a larger disc is not excluded by the model — it is simply not screened." if P.D_in == max(pr.DIAMETERS_IN) and pr.TIP_MACH_TREND[1][1] < pr.TIP_MACH_TREND[0][1] else ""}

### 2. Section model and BEMT

Clark-Y / RAF-6 class: lift slope {pr.A0_SECTION:.1f}/rad from α₀ {pr.ALPHA0_SECTION_DEG:+.1f}°, cl_max {pr.CLMAX_REF:.2f} at Re {pr.RE_REF:.0e} falling {pr.CLMAX_LOGSLOPE:.2f} per decade below it, cd_min {pr.CD0_REF:.4f} (Re_ref/Re)^{pr.CD0_RE_EXP:.2f} + {pr.K_CD:.3f} (cl − {pr.CL_MD:.2f})², Viterna–Corrigan past stall — fits to the UIUC Clark-Y polars, valid Re {pr.RE_MODEL_MIN:.0e}–{pr.RE_MODEL_MAX:.0e}. The blade at cruise runs Re {cr['Re_lo']:.1e} (hub) to {cr['Re_hi']:.1e} (tip): the inboard annuli below Re {pr.RE_MODEL_MIN:.0e} extrapolate the fit (R-PROP-8). BEMT in the inflow-angle residual form with Prandtl tip and hub loss, swirl, and the Buhl relation for a_w > {pr.A_W_BUHL:.1f}; {pr.N_ANNULI} annuli, root bracketed by a {pr.PHI_SCAN_DEG:.0f}° scan and refined (Illinois, inside the bracket) to {pr.PHI_TOL:.0e} rad (worst residual at cruise {cr['resid']:.1e}). The Buhl branch {'never fires' if aw < pr.A_W_BUHL else 'fires'} on this prop — a {pr.PROP_SOLIDITY:.1%}-solidity {bw}-blade in the brake state stops at most {aw:.1%} of the flow through the disc — and is exercised in `selfcheck()` on a synthetic turbine blade.

| J | C_T | C_P | η | stalled annuli |
|---:|---:|---:|---:|---:|
{map_rows}

*{P.name} at 3,000 rpm, {pd.CRUISE_ALT:,.0f} m density.* The cruise point sits at J {pr.J_CRUISE:.2f}, {pr.RPM_CRUISE:,.0f} rpm.

### 3. The R-PD-MOTOR motor, ESC, pack, heat

Layer 1 requires {pr.F_MOTOR:.2f}× the U11's wide-open-throttle shaft power at every density. The motor is the U11 class (KV {pr.KV_U11:.0f}, {pr.I_MAX_U11:.0f} A published; Rm {pr.RM_U11*1000:.0f} mΩ and I0 {pr.I0_U11:.1f} A layer 1's ASSUMED class figures) scaled by stated similarity laws: torque × kq (Rm / kq, iron loss × kq, mass × kq) and KV × kkv (KT / kkv, Rm / kkv²). kq is solved so the {P.name} meets layer 1's table at sea level (the torque rating governs there) and kkv so it meets it at {pr.H_SIZE_THIN:,.0f} m (the back-EMF ceiling governs); the interior of the table is the check.

| | U11 class | R-PD-MOTOR | torque only |
|---|---:|---:|---:|
| KV, rpm/V | {pr.MOTOR_U11.KV:.1f} | {pr.KV:.1f} | {pr.MOTOR_TORQUE_ONLY.KV:.1f} |
| continuous torque, Nm | {pr.MOTOR_U11.Q_MAX:.3f} | {pr.Q_MAX:.3f} | {pr.MOTOR_TORQUE_ONLY.Q_MAX:.3f} |
| torque current, A | {pr.MOTOR_U11.I_MAX:.1f} | {pr.I_MAX:.1f} | {pr.MOTOR_TORQUE_ONLY.I_MAX:.1f} |
| Rm at 20 °C, mΩ | {pr.MOTOR_U11.RM*1000:.1f} | {pr.RM*1000:.1f} | {pr.MOTOR_TORQUE_ONLY.RM*1000:.1f} |
| mass, kg (torque-scaled) | {pr.MOTOR_U11.mass:.3f} | {pr.MOTOR_MASS:.3f} | {pr.MOTOR_TORQUE_ONLY.mass:.3f} |

Keeping the U11's KV and scaling torque alone meets the dense end and lands between {pr.WOT_TABLE_TQ_WORST:+.1%} and {pr.WOT_TABLE_TQ_BEST:+.1%} of the table elsewhere; the solved pair {'raises' if pr.MOTOR_KKV >= 1 else 'lowers'} KV ×{pr.MOTOR_KKV:.3f} to hold the thin end exactly. ESC: conduction {pr.ESC_R_ON*1000:.0f} mΩ, switching {pr.ESC_K_SW*1000:.0f} mW/VA, quiescent {pr.ESC_P_QUIESCENT:.0f} W — {pr.ETA_ESC_CRUISE:.3f} at the cruise current against layer 1's flat {pd.ETA_ESC:.2f}. Pack sag on {pr.R_PACK*1000:.0f} mΩ moves the back-EMF ceiling from {pr.rpm_cap(pr.V_OC['full'], 0.0):,.0f} rpm (full, unloaded) to {pr.rpm_cap(pr.V_OC['end of mission'], pr.I_MAX):,.0f} rpm (end of mission, {pr.I_MAX:.0f} A); layer 1 used a flat {pd.RPM_CAP:,.0f}. Cruise turns {pr.RPM_CRUISE:,.0f} rpm and {'holds' if pr.CRUISE_END_OF_MISSION['feasible'] else 'does NOT hold'} to the end of the pack. The copper temperature at which the losses are evaluated is a single node with R_th {pr.R_TH_REF:.3f} K/W at sea level and {pr.V_COOL_REF:.0f} m/s inflow, anchored so the {pr.I_MAX:.0f} A rating is {pr.T_WIND_RATED:.0f} °C at {pr.T_AMB_RATED:.0f} °C ambient — a loss-model input, not a verdict: the winding against its {pr.T_WIND_MAX:.0f} °C limit is judged by `fischer26e_install.py` (A-46).

### 4. Equilibria

| Point | V m/s | rpm | J | T N | η_prop | P_shaft W | I_q A | η_motor | P_el W | T_wind °C | limiter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
{pt_rows}

P_el includes the {pr.HOTEL_W:.0f} W hotel. The rate of climb {roc_txt}. At static WOT the losses are evaluated with the copper at {st['T_wind']:.0f} °C (ISA) / {pr.STATIC_SL_HOT['T_wind']:.0f} °C (ISA{pd.DT_HOT:+.0f}); whether the winding holds, and for how long on the rail, is `fischer26e_install.py`'s verdict on these losses (A-46). Service ceiling {pr.SERVICE_CEILING_ISA:,.0f} m ISA, {pr.SERVICE_CEILING_HOT:,.0f} m ISA{pd.DT_HOT:+.0f}, {pr.SERVICE_CEILING_END:,.0f} m on the end-of-mission pack (layer 1: {pd.service_ceiling():,.0f} m).

### 5. The band, and what it does to the mission

| Model choice | η cruise | P_el W | η climb | RoC {pd.CRUISE_ALT:,.0f} m |
|---|---:|---:|---:|---:|
{band_rows}

| Construction | h on station | Δ vs layer 1 |
|---|---:|---:|
{mission_rows}

Layer 1's mission is re-run by calling `pd.endurance_at()` with its `ETA_PROP_CRUISE` / `ETA_PROP_CLIMB` — and, in the third row on, `shaft_power_available` — swapped for this module's `ETA_PROP_CRUISE_BEMT` / `ETA_PROP_CLIMB_BEMT` / `SHAFT_SURROGATE` and restored afterwards; the full chain then substitutes this module's cruise electrical power ({pr.P_EL_CRUISE_W:.0f} W = {pr.P_SHAFT_CRUISE_W:.0f} W shaft / ({pr.ETA_MOTOR_CRUISE:.3f} × {pr.ETA_ESC_CRUISE:.3f}) + {pr.HOTEL_W:.0f} W) into the same bookkeeping, which reproduces layer 1's {pr.T_ONSTATION_L1:.2f} h exactly on layer 1's own numbers. The prop costs {pr.P_EL_CRUISE_PD_CHAIN_W - pd.P_CRUISE_W:+.0f} W and the motor/ESC model returns {pr.P_EL_CRUISE_W - pr.P_EL_CRUISE_PD_CHAIN_W:+.0f} W; the climb costs {pr.E_CLIMB_BEMT_WH - pd.MISSION['E_climb']:+.0f} Wh.

| η band \\ losses | ×{1-pr.LOSS_BAND:.1f} | ×1.0 | ×{1+pr.LOSS_BAND:.1f} |
|---|---:|---:|---:|
{sens_rows}

The cruise-η band alone is worth {pr.SENSITIVITY[2][1][1][3] - pr.SENSITIVITY[0][1][1][3]:.2f} h, the ±{pr.LOSS_BAND:.0%} loss band {pr.SENSITIVITY[1][1][0][3] - pr.SENSITIVITY[1][1][2][3]:.2f} h. Every cell uses the nominal BEMT climb ({pr.E_CLIMB_BEMT_WH:.0f} Wh).

### 6. For `sig`, `rec`, `ops`

Cruise {pr.RPM_CRUISE:,.0f} rpm: tip {pr.TIP_SPEED_CRUISE:.0f} m/s (M {pr.TIP_MACH_CRUISE:.2f}), **BPF {pr.BPF_CRUISE_HZ:.1f} Hz**, disc loading {cr['T']/(math.pi*P.R**2):.0f} N/m². Climb at {pd.CRUISE_ALT:,.0f} m: BPF {pr.BPF_CLIMB_HZ:.1f} Hz, tip M {pr.CLIMB_PTS[pd.CRUISE_ALT]['M_tip']:.2f}. Static WOT on the rail: tip {pr.TIP_SPEED_WOT_SL:.0f} m/s, M {pr.TIP_MACH_WOT_SL:.2f}, the loudest state. An unfolded prop at V_D {sd.V_D:.2f} m/s EAS freewheels at {pr.WINDMILL_VD['rpm']:,.0f} rpm for {-pr.WINDMILL_VD['T']:.1f} N of drag; locked, {-pr.LOCKED_VD['T']:.1f} N ({-pr.LOCKED_VD['T']/pr.LOCKED_VD['D_ac']:.0%} of the airframe); a failed fold at best glide turns L/D {pd.glide()[0]:.1f} into {pd.glide()[0] * pr.LOCKED_GLIDE['D_ac'] / (pr.LOCKED_GLIDE['D_ac'] - pr.LOCKED_GLIDE['T']):.1f} (R-PROP-6).

### 7. RE-BASELINE 2 convergence

Layer 1 carries this module's v1 outputs as CITED snapshots; each is re-derived here on the {pd.MTOW:.1f} kg aircraft. A difference outside the stated tolerance is a finding.

| Figure | this module | pd snapshot | Δ | tolerance | verdict | symbol |
|---|---:|---:|---:|---:|---|---|
{conv_rows}

The WOT table node by node (1.3 Vs, ISA, W) — the table {'converges' if pr.WOT_TABLE_CONVERGED else 'does NOT converge'} (worst {pr.WOT_TABLE_WORST:.1%} against {pr.WOT_TABLE_TOL:.0%}); the end nodes are matched by construction, the interior is the check:

| ρ kg/m³ | R-PD-MOTOR | pd table | Δ | U11 on v1's {pr.PROP_V1.name} | pd U11 (v1) | torque-only |
|---:|---:|---:|---:|---:|---:|---:|
{table_rows}

### 8. Requirements and upstream findings

R-PROP-1 thrust-stand map (static within {pr.BEMT_STATIC_OPTIMISM:.0%} of {pr.T_STATIC_SL_N:.0f} N, C_T/C_P at J {pr.J_CRUISE:.2f} within 8%); R-PROP-2 motor dyno (η at {cr['Q']:.2f} Nm / {pr.RPM_CRUISE:,.0f} rpm within 2 points of {pr.ETA_MOTOR_CRUISE:.3f}); R-PROP-3 measured cruise shaft power inside {pr.P_SHAFT_CRUISE_W*pr.ETA_PROP_CRUISE_BEMT/pr.ETA_PROP_CRUISE_HI:.0f}–{pr.P_SHAFT_CRUISE_W*pr.ETA_PROP_CRUISE_BEMT/pr.ETA_PROP_CRUISE_LO:.0f} W; R-PROP-4 cold chamber at {pd.T_AMB_MIN:.0f} °C to {pr.I_MAX:.0f} A for 10 min; R-PROP-5 the ESC loss map on the bench (the package's ESC loss model); R-PROP-6 fold confirmation; R-PROP-7 the hot-and-high launch limit; R-PROP-8 section data below Re {pr.RE_MODEL_MIN:.0e}; **R-PROP-9 the R-PD-MOTOR motor as a part**: KV {pr.KV:.1f}, ≥ {pr.Q_MAX:.2f} Nm continuous, ≤ {pr.RM*1000:.1f} mΩ, ≤ {pr.MOTOR_MASS:.3f} kg, its WOT table on the {P.name} within {pr.WOT_TABLE_TOL:.0%} of layer 1's. The upstream findings against `fischer26e_pd.py` are in the listing: `MOTOR_MASS` {pd.MOTOR_MASS:.3f} → {pr.MOTOR_MASS:.3f} kg, `ETA_PROP_CRUISE` {pd.ETA_PROP_CRUISE:.3f} → {pr.ETA_PROP_CRUISE_BEMT:.3f}, `ETA_PROP_CLIMB` {pd.ETA_PROP_CLIMB:.3f} → {pr.ETA_PROP_CLIMB_BEMT:.3f}, `T_ONSTATION_AVAIL` {pr.T_ONSTATION_L1:.2f} → {pr.T_ONSTATION_FULL:.2f} h, the top-of-climb rate {pr.ROC_TOP_PD:.2f} → {pr.ROC_TOP_BEMT:.2f} m/s, `launch_case()`, the flat `RPM_CAP`, `PROP_FOM_STATIC` {pd.PROP_FOM_STATIC:.2f} → {pr.FOM_STATIC_BEMT:.3f}, and `ETA_ESC`.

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
