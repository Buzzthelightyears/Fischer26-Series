#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_sd.md from fischer26ele_sd.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_sd as sd26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_sd.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sd.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    env_rows = "\n".join(
        f"| {name} | {n(a, 2)} | {n(b, 2)} | {b - a:+.3f} |"
        for name, a, b in (("V_S1", sd26e.V_S1, sd.V_S1), ("V_A", sd26e.V_A, sd.V_A),
                           ("V_C (derived cruise EAS)", sd26e.V_CRUISE, sd.V_CRUISE),
                           ("V_Cmax", sd26e.V_CMAX, sd.V_CMAX), ("V_D", sd26e.V_D, sd.V_D)))
    gust_rows = "\n".join(
        f"| {k} | {a[3]:.2f} / {a[2]:.3f} | {a[0]:+.3f} / {a[1]:+.3f} | {b[0]:+.3f} / {b[1]:+.3f} | {b[0] - a[0]:+.4f} |"
        for k, a, b in ((k, sd.ENV_26E["gusts"][k], sd.ENV["gusts"][k]) for k in ("VC", "VCmax", "VD")))
    fit_rows = "\n".join(
        f"| {c['name']} | {c['m']:.2f} | {'on' if c['masts'] else 'off'} | {c['n']:+.3f} | {c['M_ult']:.1f} | "
        f"{c['V_ult']:.1f} | {'**governing**' if c is sd.WING_GOV else ''} |"
        for c in sd.WING_CASES)
    mg = sd.WING_MARGINS
    mg26 = sd.WING_MARGINS_26E
    spar_rows = "\n".join(
        f"| {name} | {n(allow, 1)} | {n(a, 1)} | {n(b, 1)} | {m26:+.3f} | {mle:+.3f} |"
        for name, allow, a, b, m26, mle in (
            ("cap stress at ultimate, MPa", sd.SIG_C_UD / 1e6, sd.SIG_CAP_26E / 1e6, sd.SIG_CAP_LE / 1e6, mg26["cap"], mg["cap"]),
            ("web shear at ultimate, MPa", sd.TAU_WEB / 1e6, sd.TAU_WEB_26E / 1e6, sd.TAU_WEB_LE / 1e6, mg26["web_shear"], mg["web_shear"]),
            ("web shear vs buckling, MPa", sd.SPAR["tau_cr"] / 1e6, sd.TAU_WEB_26E / 1e6, sd.TAU_WEB_LE / 1e6, mg26["web_buckle"], mg["web_buckle"]),
            ("tip deflection at limit, mm (target)", sd.DEFL_ALLOW * 1000, sd.DEFL_26E * 1000, sd.DEFL_LE * 1000, mg26["defl"], mg["defl"])))
    joint_rows = "\n".join(
        f"| {name} | {load} | {basis} | {margin} |"
        for name, load, basis, margin in (
            ("mast-gimbal pylon, crash case (4 × M5, lam's pad)",
             f"{sd.P_PYLON_X_CRASH:.0f} N fwd + {sd.M_PYLON_DROP_CRASH:.1f} Nm; slew {sd.T_SLEW:.3f} Nm; drag at V_D {sd.D_PYLON_VD_ULT:.1f} N ult",
             "bolt shear/tension, bearing on sd26e.T_FITTING", f"{sd.MS_PYLON:+.0f} (least)"),
            ("pylon ground-strike fuse (R-SD-LE-3)", f"release {sd.FUSE_LO:.0f}–{sd.FUSE_HI:.0f} N upward",
             f"mast pod touches at {sd.ROLL_STRIKE_POD_LE:.1f}° roll", "requirement"),
            ("DOM mount, pod crown", f"{sd.P_DOM_X_CRASH:.0f} N fwd, {sd.M_DOM_CRASH:.2f} Nm; {sd.T_DOM_BOLT:.0f} N per bolt",
             f"pull-through of a {sd.POD_FACE_MM} mm face", "R-SD-LE-4 (doubler)"),
            ("forward tray: module + core, ahead of the keel", f"{sd.P_TRAY_FWD:.0f} N fwd + {sd.M_TRAY_ROOT_FWD:.0f} Nm; {sd.P_TRAY_DOWN:.0f} N down + {sd.M_TRAY_ROOT_DOWN:.0f} Nm",
             f"hangs from the bulkhead at x {sd.X_KEEL_BULKHEAD:.3f} m, {sd.TRAY_ARM * 1000:.0f} mm cantilever", "R-SD-LE-5 (nothing sized yet)"),
            ("forward tray, launch (every launch)", f"{sd.P_TRAY_LAUNCH:.0f} N aft at {sd.N_RAIL_PEAK:.2f} g",
             "a new fatigue path", "R-SD-LE-6"),
            ("turret-well closure panel at V_D", f"{sd.P_PANEL_ULT:.0f} Pa ult = {sd.F_PANEL_ULT:.0f} N; {sd.F_PANEL_FASTENER:.1f} N per fastener",
             f"Cp band {sd.CP_PANEL_BAND_PCT[0] / 100:+.2f}..{sd.CP_PANEL_BAND_PCT[1] / 100:+.2f}; crush-block slap governs", f"bond {sd.MS_PANEL_BOND:+.0f}; R-SD-LE-7"),
            ("catapult shoe (frozen)", f"{sd.P_SHOE_ULT_LE / 1000:.3f} kN vs frozen {sd.P_SHOE_ULT_26E / 1000:.3f}",
             f"corner peak {sd.N_RAIL_PEAK:.2f} g × {n(sd.MTOW, 2)} kg × {sd.SF_ULT}", f"{sd.MS_SHOE_VS_FROZEN:+.2%} under; bearing MS {sd.MS_SHOE_BRG:+.2f}"),
            ("wing root lug (frozen)", f"{sd.P_CAP_LE / 1000:.2f} kN cap load", f"bearing {sd.BRG_ROOT_LE / 1e6:.0f} MPa on {sd26e.T_ROOT_LUG * 1000:.2f} mm",
             f"{sd.MS_ROOT_BRG:+.3f} (26E {sd26e.SIG_BRG_WET / sd.BRG_ROOT_26E - 1:+.3f})"),
            ("tail booms (frozen tube)", f"{sd.P_TAIL_ULT_LE:.0f} N tail ultimate", f"{sd.SIG_BOOM_LE / 1e6:.0f} MPa vs {sd26e.SIG_TUBE / 1e6:.0f}",
             f"{sd.MS_BOOM_LE:+.3f}")))
    trim_rows = "\n".join(
        f"| {name} | {tag} | {V:.2f} | {al:.2f} | {clw:.3f} | {clt:.3f} | {de:+.2f} |"
        for name, m, f, V, al, clw, clt, de, tag in sd.TRIM_TABLE)
    td_rows = "\n".join(
        f"| {tag} | {cg:.2%} | {t['de']:+.2f} | {t['cdi_w']:.5f} | {t['cdi_t']:.5f} | {t['cd_de']:.5f} | **{t['dCD']:.5f}** | {t['LD_trim']:.2f} |"
        for tag, t, cg in (("26E-LE full EW set (design fit)", sd.TRIM_CRUISE, sd.CG_FULL),
                           ("26E-LE forward limit", sd.TRIM_CRUISE_FWD, sd.CG_FWD),
                           ("26E-LE aft limit", sd.TRIM_CRUISE_AFT, sd.CG_AFT),
                           (f"26E-LE full set, tail shimmed {sd.I_TAIL_SHIM_DEG:+.2f}°", sd.TRIM_CRUISE_SHIM, sd.CG_FULL),
                           ("26E full set at its cruise (live)", sd.TRIM_CRUISE_26E, sd.CG_FULL_26E),
                           ("26E envelope mid-point (the tail's design)", sd.TRIM_CRUISE_26E_MID, sd.CG_MID_26E)))
    ctrl_rows = "\n".join(
        f"| {name} | {a:.3f} | {b:.3f} | {b - a:+.3f} |"
        for name, a, b in (("pb/2V at V_C, rad", sd.ROLL_VC_26E[2], sd.ROLL_VC[2]),
                           ("roll rate at V_C, °/s", sd.ROLL_VC_26E[3], sd.ROLL_VC[3]),
                           (f"roll rate at {sd.V_EXIT_FACTOR:.1f} V_S1, °/s", sd.ROLL_EXIT_26E[3], sd.ROLL_EXIT[3]),
                           (f"rudder to hold {sd26e.V_XWIND_LAUNCH:.0f} m/s crosswind at exit, °", sd.YAW_EXIT_26E[3], sd.YAW_EXIT[3]),
                           ("crosswind limit at rail exit, m/s", sd.XWIND_LIMIT_26E, sd.XWIND_LIMIT)))
    rec_rows = "\n".join(
        f"| {name} | {n(a, 2)} | {n(b, 2)} | {why} |"
        for name, a, b, why in (
            ("canopy S_o, m²", sd.S_CANOPY_26E, sd.S_CANOPY, "linear in mass"),
            ("full-open shock at V_D, kN", sd.F_OPEN_MAX_26E / 1000, sd.F_OPEN_MAX / 1000, f"{sd.N_OPEN:.1f} g against a {sd.N_LIMIT_POS:.2f} g wing"),
            ("full-open deployment speed, m/s EAS", sd.V_OPEN_OK_26E, sd.V_OPEN_OK, f"{sd.V_OPEN_OK / sd.V_S1:.2f} V_S1 — reefed (R-SD-REEF)"),
            ("airbag stroke, mm", sd.AIRBAG_STROKE_26E * 1000, sd.AIRBAG_STROKE * 1000, f"{sd.PACK_G_LAND:.0f} g on the pack (CAT_G_MAX)"),
            ("pod height at bag contact, mm", sd.H_CONTACT_26E * 1000, sd.H_CONTACT_LE * 1000, "no proud ball"),
            ("roll to mast-pod ground strike, °", sd.ROLL_STRIKE_POD_26E, sd.ROLL_STRIKE_POD_LE, "the belly is now the lowest point"),
            ("roll to wing-tip ground strike, °", sd.ROLL_STRIKE_TIP_26E, sd.ROLL_STRIKE_TIP_LE, "")))
    delta_rows = "\n".join(
        (f"| {name} | {a:.2%} | {b:.2%} | {b - a:+.2%} | {cause} |" if "% MAC" in name else
         f"| {name} | {a:.3f} | {b:.3f} | {b - a:+.3f} | {cause} |" if " MS" in name else
         f"| {name} | {a:.5f} | {b:.5f} | {b - a:+.5f} | {cause} |" if "dCD" in name else
         f"| {name} | {n(a, 2)} | {n(b, 2)} | {b - a:+.2f} | {cause} |")
        for name, a, b, cause in sd.DELTA_ROWS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in sd.REQUIREMENTS)
    up = sd.UPSTREAM_GOV

    md = f"""<a id="fischer26ele-sd"></a>
<!-- page: /chapters/fischer26ele-structures-dynamics.html | slug: fischer26ele-structures-dynamics -->

```yaml
id: "F.LE-SD"
title: Fischer 26E-LE — Structures and Dynamics (the EW fit on the frozen LE frame)
cluster: FISCHER26
source: /chapters/fischer26ele-structures-dynamics.html
depends_on: ["F.LE-PD", "F.E-SD", "F.E-PD"]
related: ["F.7LE", "F.7A", "F.BLE", "F.M-SD"]
influences: ["F.LE-PD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Structures and Dynamics (the EW fit on the frozen LE frame)

*Source page:* `/chapters/fischer26ele-structures-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-SD

*Summary:* The flight envelope at the 26E-LE's own derived cruise speed and mass, the frozen 26E wing and spar checked against the EW fit's loads for every fit, the joints the payload swap changes or adds (mast-gimbal pylon with slew torque, DOM mount, forward pack module, turret-well closure panel, catapult shoe and root lug), static stability and trim at the frozen tail incidence with the trim-drag penalty exported, control and crosswind, recovery sizing with no proud turret ball, and aeroelastic requirements at the new V_D. Every load, stability and recovery function is the 26E's (`fischer26e_sd.py`), called at the 26E-LE's numbers. Computed by `fischer26ele_sd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The mass-matched closure in layer 1 bought exactly what it was meant to: at **{n(sd.MTOW, 2)} kg** and V_C {n(sd.V_CRUISE, 2)} m/s EAS the EW fit pulls **{n(sd.N_LIMIT_POS, 3)} g** of gust against the 26E's {n(sd26e.N_LIMIT_POS, 3)} ({sd.N_LIMIT_POS / sd26e.N_LIMIT_POS - 1:+.3%}), and the frozen wing holds with strength margins within a few thousandths of the 26E's (cap {mg['cap']:+.3f}, web {mg['web_buckle']:+.3f}; shoe {sd.MS_SHOE_VS_FROZEN:+.2%} under its frozen load, root lug {sd.MS_ROOT_BRG:+.3f}, booms {sd.MS_BOOM_LE:+.3f}). The governing wing case is not the full set but the **masts-removed workshop fit** — lighter, no hung-mass relief, more gust g — at {n(sd.M_ROOT_ULT_GOV, 0)} Nm ({sd.M_ROOT_ULT_GOV / sd.M_ROOT_ULT_26E - 1:+.2%} on the 26E's published figure; the 26E's own masts-off fit does the same and was not checked — an upstream finding). The new load paths are small in force and large in consequence: the gimbal slew torque is **{sd.T_SLEW:.2f} Nm**, the closure panel sees **{sd.F_PANEL_ULT:.0f} N** at V_D, but the **{n(sd.M_FWD_TRAY, 2)} kg forward tray sits {sd.TRAY_ARM * 1000:.0f} mm ahead of the crash keel's bulkhead** and its {sd.P_TRAY_FWD:.0f} N forward crash case has no structure under it until `install`/`lam` build what R-SD-LE-5 specifies. The tail was set for the 26E's envelope mid-point; the EW fit flies {sd.CG_MID_26E - sd.CG_FULL:.1%} MAC forward of it and pays **CD_TRIM_CRUISE {sd.CD_TRIM_CRUISE:.5f}** ({sd.CD_TRIM_CRUISE / sd.TRIM_CRUISE['CD_ref']:+.1%} of cruise drag, {sd.DT_TRIM_H * 60:+.1f} min of station), which layer 1's untrimmed polar does not carry. And with no proud turret ball the belly is the lowest point: on a rolled touchdown the **mast-gimbal pod touches the ground at {sd.ROLL_STRIKE_POD_LE:.1f}° of roll**, before the wing tip ({sd.ROLL_STRIKE_TIP_LE:.1f}°) — the 26E's ball bought {sd.ROLL_STRIKE_POD_26E - sd.ROLL_STRIKE_POD_LE:.1f}° the EW fit no longer has — so the pylon becomes a designed fuse (R-SD-LE-3) and the gimbals must stow before deployment (R-SD-LE-11). TRL 2: nothing here has been tested.

### 1. Flight envelope at the EW fit

All speeds EAS at sea level. V_C is the cruise layer 1 **derives** at {n(pd.STATION_ALT, 0)} m MSL ({n(sd.V_CRUISE_TAS, 2)} m/s TAS → {n(sd.V_CRUISE, 2)} m/s EAS); V_Cmax is the 26E's decision at {sd.V_CMAX_FACTOR:.2f} V_C; V_D follows USAR.335 at V_Cmax × {sd.V_D_OVER_VCMAX:.4f}, read back from the frozen layer.

| | 26E (frozen) | 26E-LE | Δ m/s |
|---|---:|---:|---:|
{env_rows}

| Gust at | 26E μ / K_g | 26E n | 26E-LE n | Δn |
|---|---:|---:|---:|---:|
{gust_rows}

Limit **{n(sd.N_LIMIT_POS, 3)} / {n(sd.N_LIMIT_NEG, 3)} g**, ultimate {n(sd.N_ULT_POS, 3)} / {n(sd.N_ULT_NEG, 3)} g, governed by the {sd.ENV['gov']}. The EW fit is {n(sd.MTOW_26E - sd.MTOW, 3)} kg lighter at a {n(sd26e.V_CRUISE - sd.V_CRUISE, 3)} m/s lower V_C and pulls {'more' if sd.N_LIMIT_POS > sd.ENV_26E['n_pos'] else 'less'} gust g by {abs(sd.N_LIMIT_POS - sd.ENV_26E['n_pos']):.4f} g. The gust increment in *load* grows with mass only through K_g, so a lighter fit pulls more g but less root load: the lightest fit ({n(sd.M_LIGHTEST, 2)} kg) pulls {n(sd.N_LIMIT_POS_LIGHTEST, 3)} g limit. V_A ({n(sd.V_A, 2)}) exceeds V_C, as on the 26E.

### 2. The frozen wing against the EW fit's loads

Schrenk with the frozen wing's own {n(sd.M_WING, 2)} kg relieved (a common part — it does not scale with the derivative's MTOW), the {sd.M_PYLON:.2f} kg mast gimbal hung at {n(sd.Y_PYLON, 3)} m when fitted, no wing fuel. Every fit at its own gust g:

| Fit | kg | masts | n limit | M_ult root, Nm | V_ult root, N | |
|---|---:|:---:|---:|---:|---:|---|
{fit_rows}

The masts-off fit loses the hung mass's relief at {sd.Y_PYLON:.2f} m and nearly all of its own lift reduction: a workshop swap is the heaviest wing case by a hair. The spar is the 26E's — `sd26e.spar_size` on the 26E's {n(sd.M_ROOT_ULT_26E, 0)} Nm / {n(sd.V_ROOT_ULT_26E, 0)} N: root depth {n(sd.SPAR['h'] * 1000, 1)} mm, cap {n(sd.SPAR['A_cap'] * 1e6, 1)} mm² ({sd.SPAR['driver']}-driven), web {n(sd.SPAR['t_web'] * 1000, 2)} mm ({sd.SPAR['web_driver']}-driven) — checked, not re-sized, at the governing EW case; the deflection is the frozen cap's M/EI integral on the case's own moment shape (asserted identical to `sd26e.tip_deflection` on the 26E's loads):

| Criterion | allowable | 26E | 26E-LE | MS 26E | MS 26E-LE |
|---|---:|---:|---:|---:|---:|
{spar_rows}

**Strength holds** (least margin {min(sd.STRENGTH_MARGINS.values()):+.3f}, {min(sd.STRENGTH_MARGINS, key=sd.STRENGTH_MARGINS.get)}); the {sd26e.DEFL_LIMIT:.0%} tip-deflection sizing target is {'met' if sd.DEFL_TARGET_MET else 'exceeded'} on the governing fit ({n(sd.DEFL_LE * 1000, 1)} mm against {n(sd.DEFL_ALLOW * 1000, 1)}) and the full EW set sits at {n(sd.DEFL_LE_FULL * 1000, 1)} mm. No laminate changes (R-SD-LE-1).

**Upstream finding.** `fischer26e_sd` evaluates its root loads at MTOW with the mast gimbal hung. Its own masts-removed fit ('{up['name']}', {n(up['m'], 2)} kg) at its own gust g gives {n(up['M_ult'], 1)} Nm ultimate ({up['M_ult'] / sd.M_ROOT_ULT_26E - 1:+.3%} on the published {n(sd.M_ROOT_ULT_26E, 1)}), cap stress {n(sd.cap_stress(up['M_ult']) / 1e6, 1)} MPa (MS {sd.SIG_C_UD / sd.cap_stress(up['M_ult']) - 1:+.3f}) and root cap load {n(up['M_ult'] / sd.SPAR['h'] / 1000, 2)} kN. The strength margins hold; the tip deflection is not exceeded by it ({n(up['defl'] * 1000, 1)} mm — the lighter fit's lift leaves the outboard wing, which the tip integral weights most). Not edited; recorded.

### 3. The joints the EW fit changes or adds

| Joint | Ultimate load set | Sized on / basis | Margin or requirement |
|---|---|---|---|
{joint_rows}

The pylon's slew reaction is built from F.7A's {sd.N_MASTS_PER_GIMBAL} × {sd.M_MAST_LRU_G} g masts as {n(pd26e.MAST_L * 1000, 0)} mm rods at the pod radius (I_slew {n(sd.I_SLEW * 1000, 2)} g m², ASSUMED build-up) on an S-curve reaching {sd.OMEGA_SLEW} rad/s in {sd.T_SLEW_RAMP_MS} ms (ASSUMED): {n(sd.ALPHA_SLEW, 0)} rad/s² → **{sd.T_SLEW:.3f} Nm** per gimbal, {sd.SLEW_SHARE_OF_BOLT_SHEAR:.1%} of the crash bolt shear — an FCS disturbance, not a structural case. The forward tray's load path is the finding: the 26E's crash keel starts at the gimbal bulkhead (x {sd.X_KEEL_BULKHEAD:.3f} m) and the tray sits {sd.TRAY_ARM * 1000:.0f} mm ahead of it, {sd.TRAY_Z_OFFSET * 1000:.0f} mm below the keel line, with only the round nose shell in front; it must hang from the bulkhead and bear on neither the shell nor the closure panel. The main pack's shoe path (26E R-SD-SHOE-1) carries {sd.P_MAIN_PACK_LAUNCH:.0f} N per launch here; the forward module adds {sd.P_MODULE_LAUNCH:.0f} N on a new path. The closure panel's {sd.F_PANEL_ULT:.0f} N of air load does not size it; the nose crush block ({sd.M_CRUSH_BLOCK * 1000:.0f} g, under the turret on the 26E) now sits under the panel and delivers the landing slap through it.

### 4. Static stability and trim on the EW envelope

Neutral point {sd.X_NP:.2%} MAC (the frame's). CG envelope {sd.CG_FWD:.2%}–{sd.CG_AFT:.2%} MAC against the 26E's {sd26e.CG_FWD:.2%}–{sd26e.CG_AFT:.2%}; static margins {sd.SM_FWD_LE:.2%} / {sd.SM_AFT_LE:.2%} against {pd26e.SM_GATE_HI:.0%} / {pd26e.SM_GATE:.0%}: {'met' if sd.SM_GATES_MET else 'FAILED'}. The tailplane is a common part at I_TAIL_DEG {sd.I_TAIL_DEG:.1f}°, set for the 26E's envelope mid-point ({sd.CG_MID_26E:.2%}); the EW fit's design CG ({sd.CG_FULL:.2%}) is {sd.CG_MID_26E - sd.CG_FULL:.2%} MAC forward of that and {sd.CG_FULL - sd.CG_FULL_26E:+.2%} against the 26E's own full-set CG — it flies where the 26E's full set flew, tail downloading, and never visits the aft half of the 26E's envelope. Trim by `sd26e.trim` at V_C ({n(sd.V_CRUISE, 2)} m/s, which is also {pd26e.CRUISE_VS_MARGIN:.1f} V_S1: the derived cruise sits on the 1.3 Vs floor) and at the 26E's slow case {sd.V_TRIM_SLOWEST_FACTOR:.1f} V_S1 ({n(sd.V_TRIM_SLOWEST, 2)} m/s):

| Fit | case | V | α ° | CL_w | CL_t | δ_e ° |
|---|---|---:|---:|---:|---:|---:|
{trim_rows}

Largest trim deflection {n(sd.DE_TRIM_WORST, 2)}° of {n(sd.DE_TRIM_AVAIL, 1)}° available: {'met' if sd.TRIM_MET else 'FAILED'} (26E {n(sd.DE_TRIM_WORST_26E, 2)}° by the same rule).

**Trim drag at cruise** — the penalty layer 1's untrimmed polar does not carry: the wing carrying more than the aircraft's lift when the tail downloads, the tail's own induced drag, and the elevator's profile increment (one new coefficient, {sd.CD_DE_PER_DEG2:.1e}/deg², Hoerner):

| Case | CG | δ_e ° | ΔCD_i wing | ΔCD_i tail | ΔCD elevator | ΔCD | L/D trimmed |
|---|---:|---:|---:|---:|---:|---:|---:|
{td_rows}

**CD_TRIM_CRUISE = {sd.CD_TRIM_CRUISE:.5f}**, {sd.CD_TRIM_CRUISE / sd.TRIM_CRUISE['CD_ref']:+.2%} of the cruise CD: L/D {n(sd.TRIM_CRUISE['LD_ref'], 2)} → {n(sd.LD_CRUISE_TRIMMED, 2)}, {sd.DP_TRIM_W:+.1f} W of the {n(sd.P_PROP_CRUISE_W, 0)} W propulsive share, {sd.DT_TRIM_H * 60:+.1f} min of the {n(pd.T_ONSTATION, 2)} h station. A {sd.I_TAIL_SHIM_DEG:+.2f}° shim under the common tailplane (i_t {n(sd.I_TAIL_ZERO_LE, 2)}°) zeroes the elevator and cuts the penalty to {sd.TRIM_CRUISE_SHIM['dCD']:.5f}; the download itself stays. Priced, not adopted (R-SD-LE-8).

### 5. Control and crosswind

| Quantity | 26E | 26E-LE | Δ |
|---|---:|---:|---:|
{ctrl_rows}

The authority is the frozen tail's; the deltas are the {n(sd.MTOW_26E - sd.MTOW, 2)} kg and the speeds. The crosswind requirement fails as on the 26E (R-SD-XWIND stands). The gimbals as disturbances (R-SD-LE-9): both slewing together {sd.T_SLEW_PAIR:.3f} Nm = {sd.DR_SLEW_PAIR_DEG:.3f}° of rudder at V_C; one pod broadside and one aligned {sd.N_MAST_ASYM_VC:.2f} Nm = {sd.DR_MAST_ASYM_DEG:.2f}° of rudder; gyroscopic couple {sd.M_GYRO_SLEW * 1000:.1f} mNm.

### 6. Recovery at the EW-fit mass, no proud ball

| Quantity | 26E | 26E-LE | |
|---|---:|---:|---|
{rec_rows}

The governing landing limit is no longer a dewar: it is the cells, at the frame's own {sd.PACK_G_LAND:.0f} g (CAT_G_MAX, the catapult rule's basis). At {sd.PACK_G_LAND:.0f} g × {sd.SF_ULT}: {sd.P_MAIN_PACK_LAND_ULT:.0f} N on the main pack's retention, {sd.P_FWD_TRAY_LAND_ULT:.0f} N on the forward tray. The bag holds the pod {sd.H_CONTACT_LE * 1000:.0f} mm up at contact instead of {sd.H_CONTACT_26E * 1000:.0f} (R-SD-LE-10). Once the bag has stroked the aircraft settles on its lowest point — the belly at z {sd.Z_LOWEST_LE * 1000:+.0f} mm, where the 26E had the ball at {sd.Z_LOWEST_26E * 1000:+.0f} — and the mast pod (bottom at z {sd.Z_MAST_POD_BOTTOM * 1000:+.0f} mm, y {sd.Y_PYLON:.2f} m) touches at **{sd.ROLL_STRIKE_POD_LE:.1f}° of roll**, before the wing tip at {sd.ROLL_STRIKE_TIP_LE:.1f}°. A mast at el −45° would reach z {sd.Z_MAST_TIP_DOWN * 1000:+.0f} mm, below the belly: the gimbals stow before deployment (R-SD-LE-11).

### 7. Aeroelastic requirements

R-SD-LE-12: V_flutter ≥ {sd.FLUTTER_SPEED_FACTOR:.1f} V_D = **{n(sd.V_FLUT_REQ, 2)} m/s EAS** (26E {n(sd.V_FLUT_REQ_26E, 2)}), all surfaces mass-balanced, mast pods as {sd.M_PYLON:.2f} kg point masses at {sd.Y_PYLON / (pd26e.B_SPAN / 2):.0%} semi-span — the same pods the 26E carried, so the wing's flutter case is the 26E's. Frozen box GJ {n(sd.GJ_ROOT, 0)} Nm², crude strip-theory divergence {n(sd.V_DIV, 0)} m/s EAS. Nose pitch inertia about the CG: {n(sd.I_NOSE_OUT, 2)} kg m² out, {n(sd.I_NOSE_IN, 2)} in ({sd.I_NOSE_IN - sd.I_NOSE_OUT:+.2f}), for `dyn`.

### 8. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 9. Requirements issued (R-SD-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

The 26E's R-SD-NP, R-SD-SHOE-1, R-SD-PACK-1, R-SD-BOOM, R-SD-FLUT-1, R-SD-GVT-1, R-SD-REEF, R-SD-XWIND and R-SD-REC-MASS stand on the common parts; R-SD-GIMBAL-LAND is retired with the turret.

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
