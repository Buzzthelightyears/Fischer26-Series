#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_dyn.md from fischer26ele_dyn.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_sd as sd26e
import fischer26e_dyn as dyn26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_dyn as dyn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_dyn.md")
DEG = dyn.DEG


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dyn.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    I26 = dyn.INERTIA_26E
    inertia_rows = "\n".join(
        [f"| 26E full set (live) | {I26['m']:.2f} | {I26['cg_frac_l1']:.2%} | {I26['Ixx']:.3f} | {I26['Iyy']:.3f} | {I26['Izz']:.3f} | {I26['Ixz']:+.3f} |"]
        + [f"| {name} | {t['m']:.2f} | {t['cg_frac_l1']:.2%} | {t['Ixx']:.3f} | {t['Iyy']:.3f} | {t['Izz']:.3f} | {t['Ixz']:+.3f} |"
           for name, t in dyn.INERTIA_BY_FIT])
    M, M26 = dyn.M_CRUISE, dyn.M_CRUISE_26E
    mode_rows = "\n".join(
        f"| {name} | {a:.4f} | {b:.4f} | {b - a:+.4f} |"
        for name, a, b in (("short period ω_n, rad/s", M26["long"]["sp"]["wn"], dyn.SP_WN),
                           ("short period ζ", M26["long"]["sp"]["zeta"], dyn.SP_ZETA),
                           ("CAP, 1/(g s²)", M26["CAP"], dyn.CAP_CRUISE),
                           ("phugoid ω_n, rad/s", M26["long"]["ph"]["wn"], dyn.PH_WN),
                           ("phugoid ζ", M26["long"]["ph"]["zeta"], dyn.PH_ZETA),
                           ("dutch roll ω_n, rad/s", M26["lat"]["dr"]["wn"], dyn.DR_WN),
                           ("dutch roll ζ", M26["lat"]["dr"]["zeta"], dyn.DR_ZETA),
                           ("roll mode τ_R, s", M26["lat"]["roll"]["tau"], dyn.ROLL_TAU),
                           ("spiral T_double, s", M26["lat"]["spiral"]["T2"], dyn.SPIRAL_T2),
                           ("elevator per g, °/g", dyn.DE_PER_G_26E, dyn.DE_PER_G)))
    fit_rows = []
    for i, (name, t) in enumerate(dyn.INERTIA_BY_FIT):
        for j, (lbl, V, rho, cat) in enumerate(dyn.FLIGHT_POINTS):
            Mx = dyn.MODES[i][j]
            sp, ph, dr, roll, spl = Mx["long"]["sp"], Mx["long"]["ph"], Mx["lat"]["dr"], Mx["lat"]["roll"], Mx["lat"]["spiral"]
            fit_rows.append(f"| {i} | {lbl} | {V:.2f} | {sp['wn']:.2f} / {sp['zeta']:.3f} / {Mx['CAP']:.2f} | {Mx['lvl_sp']} | "
                            f"{ph['wn']:.3f} / {ph['zeta']:+.3f} | {Mx['lvl_ph']} | {dr['wn']:.2f} / {dr['zeta']:.3f} | {Mx['lvl_dr']} | "
                            f"{roll['tau']:.3f} | {Mx['lvl_roll']} | {spl['T2']:.1f} | {Mx['lvl_spiral']} |")
    fit_rows = "\n".join(fit_rows)
    fit_key = "; ".join(f"fit {i} = {name}" for i, (name, _t) in enumerate(dyn.INERTIA_BY_FIT))
    cg_rows = "\n".join(
        f"| {lbl} | {Mx['cg']:.2%} | {Mx['long']['sp']['wn']:.3f} | {Mx['long']['sp']['zeta']:.3f} | {Mx['CAP']:.3f} | {Mx['de_per_g']:.2f} |"
        for lbl, Mx in (("at its own design CG", dyn.M_CRUISE), ("at the 26E's full-set CG", dyn.M_LE_AT_26E_CG),
                        ("at the 26E's aft limit", dyn.M_LE_AT_26E_AFT)))
    slew_rows = "\n".join(
        f"| {lbl} | {s['V']:.2f} | {s['psi_peak_deg'] * 60:.2f} | {s['beta_peak_deg'] * 60:.2f} | {s['phi_peak_deg'] * 60:.2f} | "
        f"{s['r_peak_deg_s']:.4f} | {s['dr_hold_deg']:.3f} | {s['da_hold_deg']:.3f} |"
        for lbl, s in (("design cruise", dyn.SLEW_CRUISE), ("1.2 Vs at the station", dyn.SLEW_12VS_ST),
                       ("1.2 Vs at sea level (rail exit)", dyn.SLEW_12VS_SL), ("cruise, one gimbal", dyn.SLEW_CRUISE_ONE)))
    turb_rows = "\n".join(
        f"| {lbl} | {Mx['V']:.2f} | {t['q_rms'] / DEG:.2f} | {t['p_rms'] / DEG:.2f} | {t['r_rms'] / DEG:.2f} | {t['n_rms_qs']:.3f} | "
        f"{dyn26e.base_angle_rms(t, 'q') / DEG:.2f} | {dyn26e.base_angle_rms(t, 'p') / DEG:.2f} |"
        for lbl, t, Mx in (("26E design cruise (live)", dyn.TURB_CRUISE_26E, M26),
                           ("26E-LE design cruise", dyn.TURB_CRUISE, M),
                           ("26E-LE 1.2 Vs at the station", dyn.TURB_12VS_ST, dyn.M_12VS_ST),
                           ("26E-LE 1.2 Vs at sea level", dyn.TURB_12VS_SL, dyn.M_12VS_SL)))
    act_rows = "\n".join(
        f"| {p['surface']} | {p['hm']:.3f} | {p['hm_26e']:.3f} | {p['T_req']:.3f} | {p['servo'][0]} | {p['servo'][2]:.2f} | "
        f"{p['ms_torque']:+.2f} | {p['ms_rate']:+.2f} | {p['n']} |"
        for p in dyn.ACT_PICKS)
    po = dyn.POWER_ON
    po_rows = "\n".join(
        f"| {lbl} | {r['ss']['T']:.1f} | {r['ss']['R_w'] * 1000:.0f} | {r['ss']['f_ht']:.1%} | {r['ss']['eta_on']:.3f} | "
        f"{r['de_off']:+.2f} → {r['de_on']:+.2f} ({r['dde']:+.2f}) | {dyn.POWER_ON_26E[lbl]['dde']:+.2f} |"
        for lbl, r in po.items())
    delta_rows = "\n".join(
        (f"| {name} | {a:.2%} | {b:.2%} | {b - a:+.2%} | {cause} |" if "% MAC" in name else
         f"| {name} | {n(a, 3)} | {n(b, 3)} | {b - a:+.3f} | {cause} |")
        for name, a, b, cause in dyn.DELTA_ROWS)
    api_rows = "\n".join(f"| `{fn}` | {binds} | {did} |" for fn, binds, did in dyn.PARENT_API_FINDINGS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in dyn.REQUIREMENTS)
    t = dyn.INERTIA_FULL
    sc = dyn.SLEW_CRUISE

    md = f"""<a id="fischer26ele-dyn"></a>
<!-- page: /chapters/fischer26ele-flight-dynamics.html | slug: fischer26ele-flight-dynamics -->

```yaml
id: "F.LE-DYN"
title: Fischer 26E-LE — Inertia, Flight Dynamics, Slew Disturbance and Actuation (the EW fit)
cluster: FISCHER26
source: /chapters/fischer26ele-flight-dynamics.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-DYN"]
related: ["F.E-PD", "F.E-SD", "F.E-FCS", "F.7LE", "F.7A"]
influences: ["F.LE-FCS", "F.LE-MASS", "F.LE-SYS", "F.LE-FLUTTER"]
status: reference
trl: 2
```

## Fischer 26E-LE — Inertia, Flight Dynamics, Slew Disturbance and Actuation (the EW fit)

*Source page:* `/chapters/fischer26ele-flight-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-DYN

*Summary:* The inertia tensor of the EW fit for every fit in layer 1's envelope, the stability derivatives and the modes at the 26E-LE's own points (design cruise at {n(pd.H_AGL_STATION, 0)} m AGL, 1.2 Vs at the station, 1.2 Vs at rail exit) graded against MIL-F-8785C as the parent grades the 26E, the pusher effects at the EW-fit mass, the mast gimbals' slew torque driven through the lateral plant as a disturbance for `fcs`, Dryden turbulence at the station, and the hinge moments at the new V_D with the 26E's servos checked. Every function is the 26E's (`fischer26e_dyn.py`), called at the 26E-LE's numbers; where the parent binds its own statement or polar internally the wrapper is recorded as a PARENT-API FINDING. Computed by `fischer26ele_dyn.py`; this page is generated from it. The payload's function is out of scope (D7): the gimbals enter only as mass, inertia and a reaction torque.

> **KEY TAKEAWAY:** The payload swap barely moves the aircraft's inertias — I_yy {t['Iyy'] - I26['Iyy']:+.2f}, I_zz {t['Izz'] - I26['Izz']:+.2f}, I_xx {t['Ixx'] - I26['Ixx']:+.2f} kg m² against the 26E ({n(t['Ixx'], 1)} / {n(t['Iyy'], 1)} / {n(t['Izz'], 1)} on the full EW set) — because the forward pack module sits where the turret was. What moves the modes is the **station**: at {n(dyn.V_CRUISE_TAS, 2)} m/s TAS in denser air the short period is **{n(dyn.SP_WN, 2)} rad/s, ζ {n(dyn.SP_ZETA, 3)}** (26E {n(M26['long']['sp']['wn'], 2)} / {n(M26['long']['sp']['zeta'], 3)}), CAP {n(dyn.CAP_CRUISE, 2)} (level {M['lvl_sp']}), dutch roll {n(dyn.DR_WN, 2)} rad/s at ζ {n(dyn.DR_ZETA, 3)} (level {M['lvl_dr']}), the spiral diverges in {n(dyn.SPIRAL_T2, 1)} s (level {M['lvl_spiral']}, as the 26E's), and the phugoid is lightly damped (ζ {dyn.PH_ZETA:.3f}, level {M['lvl_ph']}) — **and goes unstable open-loop at 1.2 Vs on the station** (ζ {dyn.PH_ZETA_MIN:+.4f}), which `fcs` holds. The EW fit's design CG ({dyn.CG_FULL:.2%} MAC) sits {dyn.CG_FULL - dyn.CG_FULL_26E:+.2%} against the 26E's full set, not 10 % forward of it; it is {dyn.CG_FULL - sd26e.CG_AFT:+.1%} against the 26E's aft limit, a region the EW aircraft never visits, and the common tail pays {n(dyn.DE_PER_G, 1)} °/g of elevator there against {n(dyn.M_LE_AT_26E_AFT['de_per_g'], 1)} at the 26E's aft limit. **The gimbal slew is a nuisance, not a handling case**: {sd.T_SLEW_PAIR:.3f} Nm of yaw reaction (both gimbals) gives **{sc['psi_peak_deg'] * 60:.2f} arcmin** of heading open loop at cruise, held by {sc['dr_hold_deg']:.3f}° of rudder; layer 2's one-pod-broadside drag asymmetry ({sd.N_MAST_ASYM_VC:.2f} Nm, {sd.DR_MAST_ASYM_DEG:.2f}° of rudder) is the larger input and is a steady trim. Turbulence at the lower station is harsher per m/s of gust: q_rms **{dyn.Q_RMS_CRUISE / DEG:.2f} °/s** (26E {dyn.TURB_CRUISE_26E['q_rms'] / DEG:.2f}) at the parent's moderate σ. The 26E's servos cover the 26E-LE's hinge moments (V_D {n(dyn.V_D, 2)} vs {n(sd26e.V_D, 2)} m/s EAS) with least margin {dyn.SERVO_MS_MIN:+.2f}: no servo changes, the layer-1 row is unchanged ({dyn.ACTUATION_MASS_DELTA:+.3f} kg), actuation {n(dyn.ACTUATION_P_AVG_W, 1)} W average / {n(dyn.ACTUATION_P_PEAK_W, 0)} W peak to `sys`. The power-on trim step at rail exit predicts {dyn.DE_POWER_PREDICTED:.2f}° against a {dyn.DE_POWER_BUDGET_DEG:.0f}° budget (an upper bound, as on the 26E) — R-DYN-LE-4 tests it. TRL 2.

### 1. Inertia of the EW fit

`pd.MASS_ITEMS` through the parent's element rules (chord-proportional wing strips, boom rods, tail plates, pod shell, pack block, harness rod, servo stations) with the swap's rows added as a cell block ({dyn.NOSE_MODULE_BLOCK[0] * 1000:.0f} × {dyn.NOSE_MODULE_BLOCK[1] * 1000:.0f} × {dyn.NOSE_MODULE_BLOCK[2] * 1000:.0f} mm), a {dyn.R_PANEL * 2000:.0f} mm disc and a {dyn.L_HARNESS_DELTA:.2f} m rod (ASSUMED), and each mast pod's own slew inertia `sd.I_SLEW` ({sd.I_SLEW * 1000:.2f} g m², {dyn.I_SLEW_SHARE_IZZ:.1e} of I_zz). Body axes, about each fit's CG. The parent's `inertia_elements()` has no rows argument (PARENT-API FINDING 1); the rebuilt dispatch reproduces `dyn26e.INERTIA_FULL` on the 26E's rows to 1e-9.

| Fit | kg | CG (layer 1) | I_xx | I_yy | I_zz | I_xz |
|---|---:|---:|---:|---:|---:|---:|
{inertia_rows}

Layer 2's nose hand-off — `sd.I_NOSE_OUT` {n(dyn.I_NOSE_OUT, 2)} kg m² out, `sd.I_NOSE_IN` {n(dyn.I_NOSE_IN, 2)} in — accounts for {dyn.D_IYY_NOSE_ONLY:+.2f} of the {dyn.D_IYY:+.2f} kg m² I_yy delta; the rest is the common rows seen from a CG {(t['x_cg_l1'] - I26['x_cg_l1']) * 1000:+.0f} mm aft and the re-scaled recovery and pack-mounting rows. Radii of gyration k_x {dyn.radius_of_gyration(t['Ixx']):.3f} m ({dyn.radius_of_gyration(t['Ixx']) / pd26e.B_SPAN:.3f} b), k_y {dyn.radius_of_gyration(t['Iyy']):.3f} m, k_z {dyn.radius_of_gyration(t['Izz']):.3f} m. R-DYN-LE-1 is the swing test.

### 2. Derivatives and modes at the 26E-LE's points

The parent's `long_derivs` / `lat_derivs` bind the 26E's drag polar (turret and Starlink on) and the 3,700 m viscosity (PARENT-API FINDING 2); the wrappers re-evaluate C_D, C_D_α, C_X_u and C_n_r's wing term on layer 1's EW polar at the station. C_m_α is layer 1's static margin × a_w by construction ({M['dl']['Cm_a']:.4f} at CG {M['cg']:.2%} on x_np {M['dl']['x_np']:.2%}). Design cruise, full EW set, beside the 26E's design cruise read live from `fischer26e_dyn`:

| Mode | 26E (live) | 26E-LE | Δ |
|---|---:|---:|---:|
{mode_rows}

Every fit at every point (MIL-F-8785C Class I levels, cat B at cruise, cat C at 1.2 Vs; {fit_key}):

| Fit | Flight point | V m/s | ω_sp / ζ_sp / CAP | L | ω_ph / ζ_ph | L | ω_dr / ζ_dr | L | τ_R s | L | T₂ spiral s | L |
|---|---|---:|---|:-:|---|:-:|---|:-:|---:|:-:|---:|:-:|
{fit_rows}

Worst over all fits and points: short period {dyn.WORST_LVL['lvl_sp']}, phugoid {dyn.WORST_LVL['lvl_ph']} (lowest ζ {dyn.PH_ZETA_MIN:+.4f} at '{dyn.PH_WORST['label']}'; the 26E's lowest {dyn.PH_ZETA_MIN_26E:+.4f}), dutch roll {dyn.WORST_LVL['lvl_dr']} (lowest ζ {dyn.DR_ZETA_MIN:.3f}), roll {dyn.WORST_LVL['lvl_roll']}, spiral {dyn.WORST_LVL['lvl_spiral']} (shortest T₂ {dyn.SPIRAL_T2_MIN:.1f} s). With layer 2's CD_TRIM_CRUISE ({sd.CD_TRIM_CRUISE:.5f}) on the cruise C_D the phugoid ζ rises to {dyn.M_CRUISE_TRIMDRAG['long']['ph']['zeta']:.4f}.

**The CG question.** The tail is a common part. The full EW set's CG ({dyn.CG_FULL:.2%} MAC) is {dyn.CG_FULL - dyn.CG_FULL_26E:+.2%} against the 26E's own full set ({dyn.CG_FULL_26E:.2%}), {dyn.CG_FULL - dyn.CG_MID_26E:+.2%} against the 26E's envelope mid-point and {dyn.CG_FULL - sd26e.CG_AFT:+.2%} against its aft limit. The same LE airframe at the station with only the CG moved:

| LE airframe at cruise | CG | ω_sp rad/s | ζ_sp | CAP | elevator per g, °/g |
|---|---:|---:|---:|---:|---:|
{cg_rows}

A forward CG on a common tail raises C_m_α, so ω_sp and CAP rise and the elevator per g grows; against the 26E's full set at its own cruise the difference ({dyn.DE_PER_G - dyn.DE_PER_G_26E:+.2f} °/g) is the station and the inertia, not the CG. The steady cruise elevator is layer 2's ({sd.DE_FULL_VC:+.2f}°).

### 3. Pusher effects at the EW fit

Actuator-disc far wake at the tail (`dyn26e.slipstream_at_tail`, an upper bound with no mixing), the elevator step power-off → power-on from `sd26e.trim`, at the EW-fit mass:

| Case | T N | R_wake mm | tail span in wake | η_t on | elevator off → on (Δ) | 26E Δ |
|---|---:|---:|---:|---:|---|---:|
{po_rows}

Thrust line {abs(dyn.PITCH_COUPLING[0]['dz']) * 1000:.0f} mm {'below' if dyn.PITCH_COUPLING[0]['dz'] > 0 else 'above'} the CG: full power costs {dyn.PITCH_COUPLING[0]['full power']['de_deg']:+.2f}° of elevator on the full set ({dyn.DE_THRUST_WORST:.2f}° worst fit); a power cut pitches at {dyn.PITCH_COUPLING[0]['qdot_cut'] / DEG:+.1f} °/s². Gyroscopics at {dyn.GYRO['rpm']:.0f} rpm: H {dyn.GYRO['H']:.3f} N m s (26E {dyn.GYRO_26E['H']:.3f}). Predicted power-on trim change {dyn.DE_POWER_PREDICTED:.2f}° against the {dyn.DE_POWER_BUDGET_DEG:.0f}° budget: **{'outside' if dyn.DE_POWER_PREDICTED >= dyn.DE_POWER_BUDGET_DEG else 'inside'}** (R-DYN-LE-4; the slipstream term is the upper bound).

### 4. The gimbals as disturbances

Layer 2's slew reaction — `sd.T_SLEW` {sd.T_SLEW:.3f} Nm per gimbal, `sd.T_SLEW_PAIR` {sd.T_SLEW_PAIR:.3f} Nm for both, momentum `sd.H_SLEW` {sd.H_SLEW * 1000:.1f} g m²/s — as a sin² torque ramp of {dyn.T_RAMP_S * 1000:.0f} ms to {dyn.OMEGA_SLEW} rad/s, a {dyn.T_DWELL_S:.2f} s dwell for a {dyn.SLEW_ANGLE_DEG:.0f}° reposition (ASSUMED mechanical duty, not a steering law) and the mirror-image stop, integrated open loop through the I_xz-primed lateral plant (RK4, {dyn.DT_SIM * 1000:.0f} ms, {dyn.T_SIM_S:.0f} s). Exported as `SLEW_DISTURBANCE` for `fcs`.

| Flight point | V m/s | ψ peak arcmin | β peak arcmin | φ peak arcmin | r peak °/s | rudder to hold ° | aileron if roll ° |
|---|---:|---:|---:|---:|---:|---:|---:|
{slew_rows}

The response is linear in torque (asserted) and the momentum alone steps the yaw rate by {sc['r_step_deg_s']:.3f} °/s on I_zz {n(dyn.I_ZZ, 1)} kg m². The gyroscopic couple of a slewing pod at the full-aileron roll rate (`sd.M_GYRO_SLEW` {sd.M_GYRO_SLEW * 1000:.1f} mNm) is {sc['de_gyro_deg']:.5f}° of elevator. Nothing here concerns what the gimbals point at (D7).

### 5. Turbulence at the station

MIL-F-8785C §3.7.2: the station at {dyn.H_STATION_FT:,.0f} ft is above the {dyn.MIL_MED_ALT_FT:,.0f} ft floor of the medium/high-altitude Dryden form (isotropic, L {dyn.L_DRYDEN:.0f} m), so the parent's spectra apply unchanged; the low-altitude form (below {dyn.MIL_LOW_ALT_FT:,.0f} ft) does not. Intensity: the parent's "moderate" σ {dyn.SIGMA_TURB_MODERATE:.2f} m/s (ASSUMED; the standard's exceedance curves give more near the ground — a ×{dyn.SIGMA_BAND_LOWER_ALT} band is one multiplication, the rates being linear in σ). Open loop, rigid airframe.

| Flight point | V m/s | q_rms °/s | p_rms °/s | r_rms °/s | n_z rms g | θ rms ° | φ rms ° |
|---|---:|---:|---:|---:|---:|---:|---:|
{turb_rows}

The same σ at a lower TAS is a larger gust angle (σ/V {dyn.SIGMA_TURB_MODERATE / dyn.V_CRUISE_TAS / DEG:.2f}° vs {dyn.SIGMA_TURB_MODERATE / dyn26e.V_CRUISE_TAS / DEG:.2f}°) at the same n/α; at 1.2 Vs the pitch response roughly doubles. The parent's gimbal line-of-sight residuals are not computed: the EW fit has no camera (D7). The rates go to `fcs` (R-DYN-LE-3).

### 6. Actuation at the 26E-LE's V_D

Hinge moments by `dyn26e.hinge_moment` (thin-airfoil plain flap) at `sd.V_D` {n(dyn.V_D, 2)} m/s EAS (26E {n(sd26e.V_D, 2)}) with the tail's trim α on the EW envelope; the parent's `hinge_cases` / `rate_requirements` / `actuation_power` bind the 26E's envelope and modes (PARENT-API FINDING 4). The 26E's servos (`dyn26e.ACT_PICKS`) are **checked, not re-chosen**:

| Surface | HM design Nm | 26E Nm | T_req Nm | 26E's servo | stall Nm | MS torque | MS rate | n |
|---|---:|---:|---:|---|---:|---:|---:|---:|
{act_rows}

Actuation {n(dyn.ACTUATION_MASS, 3)} kg = layer 1's row '{dyn.SERVO_ROW[0]}' {n(dyn.SERVO_ROW[1], 3)} kg ({dyn.ACTUATION_MASS_DELTA:+.3f}; basis '{pd.MASS_BASIS[dyn.SERVO_ROW[0]]}'). Power in moderate turbulence at the station with the parent's {dyn.ACT_POWER['f_ap']:.0f} Hz autopilot: **{n(dyn.ACTUATION_P_AVG_W, 1)} W average** (idle {dyn.ACT_POWER['P_idle']:.1f}), **{n(dyn.ACTUATION_P_PEAK_W, 0)} W peak** = {dyn.ACTUATION_P_PEAK_W / dyn.V_SERVO_BUS:.1f} A at {dyn.V_SERVO_BUS:.0f} V, for `sys`.

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 8. Parent-API findings

| Parent function | What it binds | What this file did |
|---|---|---|
{api_rows}

**Upstream finding.** The parent's element-CG shift against layer 1's lumped servo-row station carries over to the LE statement: {t['cg_shift_mac']:+.2%} MAC on the full EW set (26E {I26['cg_shift_mac']:+.2%}), inside the parent's {dyn26e.TOL_CG_SHIFT_MAC:.1%} tolerance. No figure layers 1–2 publish is contradicted.

### 9. Requirements issued (R-DYN-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

The 26E's R-DYN-3, R-DYN-5 and R-DYN-SERVO-T stand on the common parts; R-DYN-GIM-1/-2 are retired with the turret (D7).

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
