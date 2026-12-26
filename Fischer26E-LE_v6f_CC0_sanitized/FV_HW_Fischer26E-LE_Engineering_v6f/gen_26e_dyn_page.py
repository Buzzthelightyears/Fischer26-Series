#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_dyn.md from fischer26e_dyn.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_dyn as dyn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_dyn.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dyn.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    t = dyn.INERTIA_FULL
    M = dyn.M_CRUISE
    sp, ph = M["long"]["sp"], M["long"]["ph"]
    dr, roll, spiral = M["lat"]["dr"], M["lat"]["roll"], M["lat"]["spiral"]
    dl, dlat = M["dl"], M["dlat"]
    turb = dyn.TURB_CRUISE
    DEG = dyn.DEG
    x_np = pd.neutral_point()[0]
    worst_cg = max(tt["cg_frac"] for _, tt in dyn.INERTIA_BY_FIT)
    pc = dyn.power_pitch_coupling()
    els = dyn.inertia_elements()
    tail_iyy = sum(e[6] + e[1] * ((e[2] - t["x_cg"]) ** 2 + (e[4] - t["z_cg"]) ** 2)
                   for e in els if e[0] in ("h-tail plate", "fin plate"))

    inertia_rows = "\n".join(
        f"| {name} | {tt['m']:.2f} | {tt['cg_frac_l1']:.1%} | {tt['Ixx']:.2f} | {tt['Iyy']:.2f} | {tt['Izz']:.2f} | {tt['Ixz']:+.2f} |"
        for name, tt in dyn.INERTIA_BY_FIT)
    deriv_rows = "\n".join(
        f"| {lbl} | {dl[k]:+.4f} |" for k, lbl in (
            ("CL_a", "C_L_α"), ("Cm_a", "C_m_α"), ("CL_q", "C_L_q"), ("Cm_q", "C_m_q"),
            ("Cm_ad", "C_m_α̇"), ("Cm_de", "C_m_δe")))
    lat_rows = "\n".join(
        f"| {lbl} | {dlat[k]:+.4f} |" for k, lbl in (
            ("Cy_b", "C_y_β"), ("Cl_b", "C_l_β"), ("Cn_b", "C_n_β"), ("Cl_p", "C_l_p"),
            ("Cn_r", "C_n_r"), ("Cl_r", "C_l_r"), ("Cn_p", "C_n_p"), ("Cl_da", "C_l_δa"),
            ("Cn_dr", "C_n_δr"), ("Cn_da", "C_n_δa")))
    mode_rows = []
    for i in (0, 2, 5):
        name = dyn.INERTIA_BY_FIT[i][0]
        for j, (lbl, V, rho, cat) in enumerate(dyn.FLIGHT_POINTS):
            m = dyn.MODES[i][j]
            s_ = m["lat"].get("spiral")
            t2 = f"{s_['T2']:.1f}" if s_ and not s_["stable"] else "stable"
            mode_rows.append(
                f"| {name[:30]} | {lbl[:26]} | {m['long']['sp']['wn']:.2f} / {m['long']['sp']['zeta']:.2f} | "
                f"{m['CAP']:.2f} ({m['lvl_sp']}) | {m['long']['ph']['zeta']:.3f} ({m['lvl_ph']}) | "
                f"{m['lat']['dr']['wn']:.2f} / {m['lat']['dr']['zeta']:.2f} ({m['lvl_dr']}) | "
                f"{m['lat']['roll']['tau']:.3f} ({m['lvl_roll']}) | {t2} ({m['lvl_spiral']}) |")
    mode_rows = "\n".join(mode_rows)
    servo_rows = "\n".join(
        f"| {p['surface']} | {h['hm']:.2f} | {p['T_req']:.2f} | {p['rate_req']:.0f} | {p['servo'][0]} | {p['servo'][1]*1000:.0f} × {p['n']} |"
        for p, h in zip(dyn.ACT_PICKS, dyn.HINGE))
    pan_rows = "\n".join(
        f"| {dep:.0f}° | {dyn.nadir_pan_rate(turb['p_rms'], turb['r_rms'], dep)/DEG:.1f} | "
        f"{3*dyn.nadir_pan_rate(turb['p_rms'], turb['r_rms'], dep)/DEG:.1f} |"
        for dep in (45.0, 60.0, 75.0, 85.0))

    c = dyn.CONV
    worst_dr = max(dyn.MODES[i][j]["lvl_dr"] for i in range(len(dyn.FIT_KW)) for j in range(3))
    worst_sp = max(dyn.MODES[i][j]["lvl_sp"] for i in range(len(dyn.FIT_KW)) for j in range(3))
    po = dyn.POWER_ON["rail exit, full power"]
    step = abs(dyn.DE_TRIM_POWER_STEP_RAIL) + max(abs(dyn.power_pitch_coupling(i)["full power"]["de_deg"])
                                                  for i in range(len(dyn.FIT_KW)))
    sp_txt = (f"its CAP {n(M['CAP'])} is inside the MIL-F-8785C Level 1 band on every fit and point"
              if worst_sp == 1 else
              f"its CAP {n(M['CAP'])} reaches Level {worst_sp} on the worst fit/point")
    if spiral["stable"]:
        spiral_txt = f"The spiral is stable (Level {M['lvl_spiral']})."
    else:
        spiral_txt = (f"The **spiral** is Level {M['lvl_spiral']}: T_double **{n(spiral['T2'],1)} s** against "
                      f"{dyn.MIL_SPIRAL_T2['B'][0]:.0f} s, because {pd.DIHEDRAL:.0f}° of dihedral gives only C_l_β "
                      f"{dlat['Cl_b']:+.4f} against C_n_β {dlat['Cn_b']:+.4f}; {n(dyn.DIHEDRAL_FOR_L1_SPIRAL,1)}° of "
                      f"dihedral would buy Level 1, or `fcs` holds bank (R-DYN-5).")
    kt = (f"On the re-baselined {n(dyn.MTOW)} kg aircraft (wing root at {pd.X_LE_ROOT:.2f} m, {pd.B_SPAN:.2f} m span) "
          f"the plant `fcs` flies is **{n(t['Ixx'])} / {n(t['Iyy'])} / {n(t['Izz'])} kg m²** (I_xx / I_yy / I_zz, full fit). "
          f"The short period is {n(sp['wn'])} rad/s, ζ {n(sp['zeta'])}; {sp_txt}. The dutch roll is no worse than "
          f"Level {worst_dr} anywhere ({n(dr['wn'])} rad/s, ζ {n(dr['zeta'])} at cruise). {spiral_txt} "
          f"Re-baseline convergence: the distributed tail row sits at {dyn.TAIL_ROW_ARM_FRAC_DYN:.3f} L_tail against "
          f"layer 1's {pd.TAIL_ROW_ARM_FRAC:.2f} ({c['tail_dx']*1000:+.0f} mm, "
          f"{'converged' if c['tail_ok'] else 'outside tolerance'}); the servos select at **{n(dyn.ACTUATION_MASS,3)} kg** "
          f"against the {pd.SERVO_MASS:.2f} kg snapshot ({dyn.ACTUATION_MASS_DELTA:+.3f} kg, "
          f"{'converged' if c['servo_ok'] else 'a finding for `mass`'}), and with them in place the most-aft fit's static "
          f"margin is **{dyn.SM_AFT_WITH_ACTUATION:.1%}** against the {pd.SM_GATE:.0%} gate "
          f"({'met' if dyn.SM_AFT_WITH_ACTUATION >= pd.SM_GATE else 'FAILED'}; {dyn.SM_AFT_DISTRIBUTED:.1%} on layer 1's servo row). "
          + (f"The h-tail sits {po['ss']['dz']*1000:.0f} mm above the thrust line inside the pusher's wake (A-39): power-on "
             f"η_t up to {po['ss']['eta_on']:.2f} at rail exit, and the power-off→on trim step is {step:.2f}° against R-DYN-4's 2° "
             f"({'inside' if step < 2 else 'outside'} on the upper bound — a trim test decides). "
             if po['ss']['in_wash'] else "The h-tail is out of the pusher's wake. ")
          + f"In moderate turbulence the airframe rolls at {n(turb['p_rms']/DEG)} °/s RMS; a 2-axis turret "
          f"{'cannot' if dyn.SMEAR_NADIR_ROLL_EO_M > dyn.EO_GSD_ID_M else 'can'} hold the EO ID pixel at nadir "
          f"({dyn.SMEAR_NADIR_ROLL_EO_M/dyn.EO_GSD_ID_M:.1f} px smear, R-DYN-GIM-1). Actuation power for `sys`: "
          f"{n(dyn.ACTUATION_P_AVG_W,1)} W average / {n(dyn.ACTUATION_P_PEAK_W,0)} W peak.")
    po_txt = (f"The h-tail is {po['ss']['dz']*1000:.0f} mm above the thrust line inside a {po['ss']['R_w']*1000:.0f} mm full-power "
              f"wake ({po['ss']['f_ht']:.0%} of its span): power-on η_t up to {po['ss']['eta_on']:.2f} at rail exit, an elevator "
              f"trim step of {dyn.DE_TRIM_POWER_STEP_RAIL:+.2f}° (upper bound); the modes are on the power-off tail."
              if po['ss']['in_wash'] else "The h-tail is outside the pusher's wake: every tail derivative is power-independent.")
    md = f"""<a id="fischer26e-dyn"></a>
<!-- page: /chapters/fischer26e-flight-dynamics.html | slug: fischer26e-flight-dynamics -->

```yaml
id: "F.E-DYN"
title: Fischer 26E — Inertia, Flight Dynamics, Handling and Actuation
cluster: FISCHER26
source: /chapters/fischer26e-flight-dynamics.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E"]
related: ["F.E-FCS", "F.E-ISR", "F.E-SYS", "F.E-LOFT"]
influences: ["F.E-FCS", "F.E-ISR", "F.E-SYS", "F.E-MASS", "F.E-LOFT"]
status: reference
trl: 2
```

## Fischer 26E — Inertia, Flight Dynamics, Handling and Actuation

*Source page:* `/chapters/fischer26e-flight-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-DYN

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Mass moments of inertia for every payload fit, the longitudinal and lateral-directional derivatives and modes graded against MIL-F-8785C, the pusher's power coupling, the RMS airframe rates a belly gimbal must reject in Dryden turbulence with the line-of-sight jitter and ground smear that follow, and the hinge moments, servos, actuation mass and power for `sys`. Computed by `fischer26e_dyn.py`; this page is generated from it.

> **KEY TAKEAWAY:** {kt}

### 1. Inertia roll-up

Direct summation over `pd.mass_items()` with own-inertias for the wing (200 chord-proportional strips), the booms (layer 2's tube), the tail plates, the pod shell, the two-layer pack block, the harness rod, the gimbal sphere and the Starlink plate; everything else a point at its layer-1 station. Body axes, x forward, z down, about each fit's CG.

| Fit | kg | CG (L1) | I_xx | I_yy | I_zz | I_xz |
|---|---:|---:|---:|---:|---:|---:|
{inertia_rows}

Point-mass placement guesses are {t['share']['Iyy']['point']/sum(t['share']['Iyy'].values()):.0%} of I_yy and {t['share']['Ixx']['point']/sum(t['share']['Ixx'].values()):.0%} of I_xx; a swing test (R-DYN-1) with 10 % / 15 % acceptance replaces the roll-up.

### 2. Derivatives at the design cruise

Lift slopes, downwash and tail volume are layer 1's, so C_m_α = a_w (cg − x_np) is layer 2's static margin by construction. Rate and acceleration terms by Nelson's tail forms; the lateral set by strip theory on the planform (I2 = {n(dyn.I2_PLANFORM,4)}), a potential-flow crossflow integral for the high-wing dihedral effect ({dlat['parts']['Clb_wingpos']:+.4f}, DATCOM's closed form {dyn.CLB_WING_POS_DATCOM:+.4f}), Munk's slender-body term for the pod, and layer 2's C_l_p, C_l_δa and C_n_δr.

| Longitudinal | per rad |
|---|---:|
{deriv_rows}

| Lateral-directional | per rad |
|---|---:|
{lat_rows}

{po_txt} The thrust line sits {abs(pc['dz'])*1000:.0f} mm from the CG: full power costs {abs(pc['full power']['de_deg']):.2f}° of elevator, and the disc {pd.X_MOTOR - t['x_cg_l1']:.2f} m aft of the CG is worth {pc['dnp_prop']:+.2%} MAC of stabilising normal force.

### 3. Modes and handling grade (MIL-F-8785C Class I, cat B cruise / cat C launch)

| Fit | Flight point | ω_sp / ζ_sp | CAP (L) | ζ_ph (L) | ω_dr / ζ_dr (L) | τ_R s (L) | spiral T₂ s (L) |
|---|---|---|---|---|---|---|---|
{mode_rows}

Eigenvalues are checked against the closed forms: short period {n(M['sp_approx'][0])} rad/s / ζ {n(M['sp_approx'][1])} (exact {n(sp['wn'])} / {n(sp['zeta'])}); Lanchester phugoid {n(M['ph_approx'][0],3)} rad/s (exact {n(ph['wn'],3)}). The dihedral sweep gives spiral Level 1 at {n(dyn.DIHEDRAL_FOR_L1_SPIRAL,1)}° and Level 2 at {n(dyn.DIHEDRAL_FOR_L2_SPIRAL,1)}°.

### Re-baseline 2 convergence

| Figure | dyn | layer 1 snapshot | Δ | verdict |
|---|---:|---:|---:|---|
| tail-row centroid, m | {c['tail']['x']:.3f} | {c['tail']['x_pd']:.3f} | {c['tail_dx']:+.3f} | {'converged' if c['tail_ok'] else 'finding'} |
| tail-row arm, × L_tail | {dyn.TAIL_ROW_ARM_FRAC_DYN:.3f} | {pd.TAIL_ROW_ARM_FRAC:.3f} | {dyn.TAIL_ROW_ARM_FRAC_DYN - pd.TAIL_ROW_ARM_FRAC:+.3f} | |
| servos + linkages, kg | {dyn.ACTUATION_MASS:.3f} | {pd.SERVO_MASS:.3f} | {dyn.ACTUATION_MASS_DELTA:+.3f} | {'converged' if c['servo_ok'] else 'finding'} |
| aft SM, most-aft fit | {dyn.SM_AFT_WITH_ACTUATION:.2%} (dyn servos) | {c['sm_row']:.2%} (row CG) | {dyn.SM_AFT_WITH_ACTUATION - c['sm_row']:+.2%} | gate {pd.SM_GATE:.0%}: {'met' if dyn.SM_AFT_WITH_ACTUATION >= pd.SM_GATE else 'FAILED'} |

### 4. What the gimbal needs

Dryden (MIL-F-8785C, L {dyn.L_DRYDEN:.0f} m), σ {dyn.SIGMA_TURB_MODERATE:.2f} m/s, open loop through the section-3 matrices: q_rms **{n(turb['q_rms']/DEG)} °/s**, p_rms **{n(turb['p_rms']/DEG)} °/s**, r_rms {n(turb['r_rms']/DEG)} °/s; the airframe's own attitude is {n(dyn.THETA_BASE_RMS/DEG)}° pitch / {n(dyn.PHI_BASE_RMS/DEG)}° roll RMS. On the tilt axis a type-2 loop at {dyn.GIMBAL_F_C_CLASS:.0f} Hz leaves {n(dyn.GIMBAL_RES_Q[1]*1e6,1)} µrad ({n(dyn.GIMBAL_RES_Q[1]*pd.H_AGL_DESIGN*100,1)} cm at {pd.H_AGL_DESIGN:,.0f} m, {dyn.GIMBAL_RES_Q[1]/dyn.IFOV_EO:.2f} EO px); the {dyn.JITTER_FRAC_PX:.2f} px budget needs **{n(dyn.F_C_REQ_EO,1)} Hz** for the EO ID channel and {n(dyn.F_C_REQ_MWIR,1)} Hz for the {dyn.GSD_MWIR_M*100:.0f} cm MWIR pixel (R-DYN-GIM-2). Roll is the axis a 2-axis turret does not have: the pan rate to hold the line of sight is p tan δ + r.

| Depression | pan rate RMS °/s | 3σ °/s |
|---|---:|---:|
{pan_rows}

At nadir the pan axis is the line of sight, roll is uncorrectable, and the base roll rate smears the EO ID pixel by **{dyn.SMEAR_NADIR_ROLL_EO_M/dyn.EO_GSD_ID_M:.2f} px** ({dyn.SMEAR_NADIR_ROLL_EO_M*100:.1f} cm) and the MWIR pixel by {dyn.SMEAR_NADIR_ROLL_MWIR_M/dyn.GSD_MWIR_M:.2f} px — R-DYN-GIM-1, `isr` picks.

### 5. Actuation

Thin-airfoil plain-flap hinge moments (Glauert), sizing on theory with a {dyn.CH_VISCOUS_BAND[0]:.0%}–{dyn.CH_VISCOUS_BAND[1]:.0%} viscous band; V_D with full deflection and the surface's local α (capped at its stall) governs every surface.

| Surface | design HM Nm | servo torque Nm (×{dyn.SF_ACTUATOR}) | rate °/s | class | g × n |
|---|---:|---:|---:|---|---|
{servo_rows}

Actuation **{n(dyn.ACTUATION_MASS,3)} kg** ({n(dyn.M_SERVOS,3)} servos + {n(dyn.M_LINKAGES,3)} linkages) against layer 1's `servos + linkages` row of {pd.SERVO_MASS:.2f} kg: **{dyn.ACTUATION_MASS_DELTA:+.3f} kg**. Power for `sys`: {n(dyn.ACTUATION_P_AVG_W,1)} W average in moderate turbulence, {n(dyn.ACTUATION_P_PEAK_W,0)} W peak ({n(dyn.ACTUATION_P_PEAK_W/dyn.V_SERVO_BUS,1)} A at {dyn.V_SERVO_BUS:.0f} V). No servo in the class table is rated below {dyn.SERVO_T_MIN_CLASS:.0f} °C against a {pd.T_AMB_MIN:.0f} °C envelope (R-DYN-SERVO-T).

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
