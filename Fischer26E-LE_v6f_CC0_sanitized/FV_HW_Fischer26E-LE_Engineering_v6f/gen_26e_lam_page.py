#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_lam.md from fischer26e_lam.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_lam as lam

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_lam.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lam.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    A = lam.ALLOW
    z0 = lam.WING_ZONES[0]
    boom = lam.BOOM
    fam = lam.CURE_FAMILY
    delta = lam.MASS_DELTA_TOTAL

    temp_rows = "\n".join(
        f"| {nm}{' (**adopted**)' if nm == lam.PAINT_ADOPTED else ''} | {a:.2f} | {n(t0,1)} | {n(t1,1)} |"
        for nm, a, t0, t1 in lam.T_SKIN_ROWS)
    cure_rows = "\n".join(
        f"| {nm} | {n(tgd,1)} | {n(tgw,1)} | {n(mol,1)} | {n(tmax,1)} | "
        f"{'met' if mol >= lam.T_DESIGN_HOT else '**FAILED**'} |"
        for nm, tgd, tmax, tgw, mol in lam.CURE_ROWS)
    lamina_rows = "\n".join(
        f"| {lab} | " + " | ".join(format(L[k] * sc, fmt) for L in (lam.UD, lam.TW, lam.PP)) + " |"
        for k, lab, sc, fmt in (("t", "cured ply (mm)", 1e3, ".3f"), ("areal", "areal mass (kg/m²)", 1, ".3f"),
                                ("E1", "E1 (GPa)", 1e-9, ".1f"), ("E2", "E2 (GPa)", 1e-9, ".2f"),
                                ("G12", "G12 (GPa)", 1e-9, ".2f"), ("Xt", "Xt mean (MPa)", 1e-6, ",.0f"),
                                ("Xc", "Xc mean, kink band (MPa)", 1e-6, ",.0f")))
    allow_rows = "\n".join(
        f"| {nm} | {n(r['T'],1)} | {r['F']:.2f} | {n(r['cap_t'][2]/1e6,0)} | {n(r['cap_c'][2]/1e6,0)} | "
        f"{n(r['web_s'][2]/1e6,0)} | {n(r['skin_c'][2]/1e6,0)} | {n(r['brg']/1e6,0)} |"
        for nm, r in A.items())
    cmp_rows = "\n".join(
        f"| {lab} | {n(v/sc,1)} | `sd.{nm}` {n(ref/sc,1)} | {v/ref:.2f} |"
        for lab, v, ref, nm, sc in (
            ("UD cap E (GPa)", lam.E_UD_LAM, sd.E_UD, "E_UD", lam.PA_PER_GPA),
            ("±45 E, free (GPa)", lam.E_WEB_FREE, sd.E_WEB, "E_WEB", lam.PA_PER_GPA),
            ("±45 E, restrained (GPa)", lam.E_WEB_RESTRAINED, sd.E_WEB, "E_WEB", lam.PA_PER_GPA),
            ("±45 G (GPa)", lam.G_WEB_LAM, sd.G_WEB, "G_WEB", lam.PA_PER_GPA),
            ("cap compression (MPa)", lam.SIG_C_CAP, sd.SIG_C_UD, "SIG_C_UD", 1e6),
            ("cap tension (MPa)", lam.SIG_T_CAP, sd.SIG_T_UD, "SIG_T_UD", 1e6),
            ("web shear, first ply (MPa)", lam.TAU_WEB_LAM, sd.TAU_WEB, "TAU_WEB", 1e6),
            ("bearing, flight ETW (MPa)", lam.SIG_BRG_FLIGHT, sd.SIG_BRG_WET, "SIG_BRG_WET", 1e6),
            ("bearing, soak (MPa)", lam.SIG_BRG_SOAK, sd.SIG_BRG_WET, "SIG_BRG_WET", 1e6)))
    zone_rows = "\n".join(
        f"| {z['name']} | {n(z['y0'],2)}–{n(z['y1'],2)} | {n(z['a']*1000,0)} | {lam.cand_str(z['box'][0])} | "
        f"{z['box'][1]:.2f} | {lam.cand_str(z['nose'][0])} | {lam.cand_str(z['aft'][0])} |"
        for z in lam.WING_ZONES)
    region_rows = "\n".join(
        f"| {zn} | {rn} | {x0:.0%}–{x1:.0%} | {area:.4f} | {lam.cand_str(c)} | {m:.3f} |"
        for zn, rn, x0, x1, area, c, m in lam.WING_REGIONS)
    cover = 2 * sum(r[4] for r in lam.WING_REGIONS)
    wing_rows = "\n".join(f"| {nm} | {v:.3f} |" for nm, v in lam.WING_ROWS)
    pod_rows = "\n".join(f"| {nm} | {v:.3f} |" for nm, v in lam.POD["rows"])
    tail_rows = "\n".join(f"| {nm} | {v:.3f} |" for nm, v in lam.TAIL_ROWS)
    mass_rows = "\n".join(f"| {nm} | {old:.3f} | {new:.3f} | {new-old:+.3f} |"
                          for nm, old, new in lam.MASS_REPLACED)
    joint_rows = "\n".join(
        f"| {nm} | {n(q/1000,1)} | {env} | {n(l[0]*1000,1)} | {n(laid*1000,1)} | "
        f"{'met' if l[0] <= laid + 1e-9 else '**FAILED**'} |"
        for nm, q, env, tau, l, laid in lam.JOINTS)
    coupon_rows = "\n".join(
        f"| {nm} | {std} | {lamn} | {', '.join(conds)} | {k} | {len(conds)*k} | {acc} |"
        for nm, std, lamn, conds, k, acc in lam.COUPONS)
    req_rows = "\n".join(f"| **{rid}** | {txt} |" for rid, txt in lam.REQUIREMENTS)
    up_rows = "\n".join(f"| `{f}` | `{sym}` | {old} | {new} | {why} |"
                        for f, sym, old, new, why in lam.upstream_findings())
    conv_rows = "\n".join(
        f"| {f} | {u} | {v:.3f} | {ref:.3f} | {d:+.3f} ({r:+.1%}) | {'CONVERGED' if ok_ else '**DIFFERS**'} | `{sym}`{('; ' + note) if note else ''} |"
        for f, u, v, ref, sym, note, d, r, ok_ in lam.CONVERGENCE)
    rf = lam.ROOT_FIT
    wing_conv = [c for c in lam.CONVERGENCE if c[0] == "wing areal density"][0]
    pod_conv = [c for c in lam.CONVERGENCE if c[0] == "pod row"][0]
    tail_conv = [c for c in lam.CONVERGENCE if c[0] == "tail areal density"][0]

    def verdict(c):
        return "converged" if c[8] else "**differs**"
    v1b = lam.BOOM_V1_CHECK
    boom_v1_txt = ("the v1 tube is still adopted" if boom and (boom["k"], boom["m"]) == lam.BOOM_V1 else
                   f"the v1 [45w]{lam.BOOM_V1[0]} [0]{lam.BOOM_V1[1]} tube "
                   f"{'still closes' if v1b['ok'] else 'fails ' + ('strength' if not v1b['ok_s'] else 'EI')} on this "
                   f"aircraft's {n(lam.BOOM_SD['M'],0)} Nm boom moment")
    cvp, flp = lam.POD["curved"], lam.POD["flat"]
    bayp = cvp["bay"]
    pod_txt = ("the pod shell is at its handling floor" if lam.POD_CAND == lam.POD_CAND_MIN else
               f"the pod shell, now sized as a curved sandwich cylinder between frames (NASA SP-8007, knockdown "
               f"{lam.POD_GAMMA:.3f}) rather than as flat panels, is {lam.cand_str(lam.POD_CAND)} "
               f"(RF {lam.POD_RF_CURVED:.2f}, bound by {lam.pod_binding(cvp)}; the flat bound would lay "
               f"{lam.cand_str(lam.POD_CAND_FLAT)}, {n(lam.M_POD_CURVATURE_CREDIT,3)} kg heavier; R-LAM-16 validates "
               f"the method)")
    lighter = [r for r in lam.POD["table"] if r["areal"] < cvp["areal"] - 1e-12]
    near = max(lighter, key=lambda r: r["rf"]) if lighter else None
    pod_shell_rows = "\n".join(
        f"| {lab} | {lam.cand_str(r['cand'])} | {r['areal']:.3f} | {n(r['Ncr_flat']/1000,1)} | "
        f"{r['bay']['gamma']:.3f} | {n(r['bay']['Ncr']/1000,1)} | {r['rf_flat']:.2f} | {r['rf']:.2f} | "
        f"{lam.pod_binding(r)} |"
        for lab, r in (("handling floor", lam.POD["floor"]),) + ((("next lighter", near),) if near else ())
        + (("**laid (curved)**", cvp), ("flat bound", flp)))
    pod_near_txt = (f" The next lighter shell, {lam.cand_str(near['cand'])}, stops at RF {near['rf']:.2f} on "
                    f"{lam.pod_binding(near)}: below the laid shell it is the face and the core, not the "
                    f"curvature, that bind." if near is not None and near["rf"] < 1.0 else "")
    boom_txt = (f"[45w]{boom['k']} [0]{boom['m']} [45w]{boom['k']}, wall {n(boom['t']*1000,2)} mm, "
                f"G {n(boom['Gxy']/lam.PA_PER_GPA,1)} GPa, {n(boom['mass'],3)} kg bare") if boom else "no stack closes"

    md = f"""<a id="fischer26e-lam"></a>
<!-- page: /chapters/fischer26e-laminates.html | slug: fischer26e-laminates -->

```yaml
id: "F.E-LAM"
title: Fischer 26E — Composite Laminates, Allowables and Structural Detail
cluster: FISCHER26
source: /chapters/fischer26e-laminates.html
depends_on: ["F.E-PD", "F.E-SD"]
related: ["F.E-ENV", "F.E-MASS", "F.E-MFG", "F.E-LOFT", "F.M-SD"]
influences: ["F.E-FLUTTER", "F.E-MASS", "F.E-MFG", "F.E-PD"]
status: reference
trl: 2
```

## Fischer 26E — Composite Laminates, Allowables and Structural Detail

*Source page:* `/chapters/fischer26e-laminates.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-LAM

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Classical lamination theory written inline, the laminae of a wet-laid {lam.FIBRE['name']} UD and twill at Vf {lam.VF_WET:.2f}, the knockdown chain from a handbook mean to a B-basis design allowable at {lam.T_AMB_COLD:.0f} °C and at a Sahel solar soak, first-ply failure by Tsai-Wu and maximum strain, ply schedules for the wing, pod, booms and tails, the panel buckling that sizes the skin and rib pitch together, bolted and bonded joints at layer 2's loads, and the coupon programme. Computed by `fischer26e_lam.py`; this page is generated from it. Replaces layer 1's wing, pod, tail and pack-mount rows with ply-built masses and closes R-SD-PACK-1.

> **KEY TAKEAWAY:** Re-laid on the re-baselined {n(pd.S_REF,2)} m² / {n(pd.B_SPAN,2)} m, {n(pd.MTOW,1)} kg aircraft, the wing is **{n(lam.WING_KG_M2_LAM,3)} kg/m²** against the {pd.WING_KG_M2:.3f} layer 1 now carries from this file's v1 — {verdict(wing_conv)} ({wing_conv[7]:+.1%}, tolerance ±{lam.CONV_TOL:.0%}); the tail group is {n(lam.BOOM_TAIL_KG_M2_LAM,3)} kg/m² against {pd.BOOM_TAIL_KG_M2:.3f} ({verdict(tail_conv)}, {tail_conv[7]:+.1%}) because {boom_v1_txt} and the tube is now {boom_txt}; and the pod is {n(lam.M_POD_LAM,2)} kg against {n(pd.POD_MASS,2)} ({verdict(pod_conv)}, {pod_conv[7]:+.1%}) because {pod_txt}. The four rows this file replaces total **{n(lam.M_STRUCT_LAM,2)} kg against {n(lam.M_STRUCT_L1,2)} kg ({delta:+.2f} kg, {delta/pd.MTOW:+.1%} of MTOW)**. The root joint layer 2 checks ({'FAILED' if rf['rf0'] < sd.SF_COMPOSITE_ATT else 'met'} there: bearing ×{sd.SF_COMPOSITE_ATT} on {n(sd.SIG_BRG_WET/1e6,0)} MPa at {sd.T_FITTING*1000:.1f} mm, RF {rf['rf0']:.2f}) **{'closes' if lam.ROOT_FIT_CLOSES else 'does NOT close'} on a {n(rf['t']*1000,2)} mm lug** ({rf['n_pl']} quasi-isotropic plies, RF {rf['rf']:.2f}, {n(lam.M_ROOT_FIT_PADS,3)} kg for the eight pads). The balance masses are now this file's ({n(lam.M_BALANCE_TOTAL,3)} kg on a {lam.L_HORN*1000:.0f} mm horn) and `flutter` runs on this file's section, mass line, tails and tube. The thermal finding stands: a {lam.PAINT_ADOPTED} skin parked in the Sahel sun at {lam.T_AMB_HOT:+.0f} °C soaks to **{n(lam.T_DESIGN_HOT,1)} °C** and the family's resin (dry Tg {fam[1]:.0f} °C) keeps a matrix retention of **{lam.FAMILY_F_SOAK:.2f}** there, so the airframe is sized on a resin with **dry Tg ≥ {lam.TG_DRY_DESIGN:.0f} °C** (R-LAM-5), a finish with absorptance ≤ {lam.ALPHA_ADOPTED:.2f} (R-LAM-6) and a PMI core. {lam.N_COUPONS} coupons in {len(lam.COUPONS)} test types turn these handbook figures into a substantiation.

### 1. The Sahel soak and the resin

Upper-skin energy balance: {lam.G_SUN:.0f} W/m² sun normal to the skin, emissivity {lam.EPS_PAINT:.2f}, a sky {lam.SKY_DEPRESSION_K:.0f} K below ambient, back face adiabatic, Incropera's natural- and forced-convection correlations. In flight at {pd.CRUISE_ALT:,.0f} m on the hot day the same skin sits at {n(lam.T_SKIN_FLIGHT_HOT,1)} °C; the design cases are the soak on the rail ({n(lam.T_DESIGN_HOT,1)} °C) and the climb-out through {lam.T_AMB_HOT:+.0f} °C air ({n(lam.T_DESIGN_FLIGHT,1)} °C).

| Finish | absorptance | still air (°C) | {lam.U_BREEZE:.0f} m/s wind (°C) |
|---|---:|---:|---:|
{temp_rows}

Wet Tg by Chamis at {lam.M_SAT_PCT:.1f} % moisture; maximum operating limit = wet Tg − {n(lam.MOL_MARGIN_K,1)} K (CMH-17-1G):

| Cure state of the family's resin | dry Tg | wet Tg | MOL | TDS limit | vs {n(lam.T_DESIGN_HOT,0)} °C |
|---|---:|---:|---:|---:|---|
{cure_rows}

Required: wet Tg {n(lam.TG_WET_REQ,1)} °C → dry Tg {n(lam.TG_DRY_REQ,1)} °C with the {lam.PAINT_ADOPTED} finish, {n(lam.TG_DRY_REQ_DARK,1)} °C with a dark one.

### 2. Laminae and the allowables chain

| Lamina | UD200 | TW200 | PP125 |
|---|---:|---:|---:|
{lamina_rows}

Chain: mean → B-basis (n {lam.N_COUPON_B}, k_B {lam.K_B:.3f}) → voids ({lam.VOID_WET:.0%}) → Chamis retention on the design resin; cold rows carry the residual of cooling from {lam.T_STRESS_FREE:.0f} °C. First-ply values in MPa:

| Environment | T (°C) | matrix retention | cap tension | cap compression | web shear | skin compression | bearing |
|---|---:|---:|---:|---:|---:|---:|---:|
{allow_rows}

| Against layer 2 | this file | layer 2 | ratio |
|---|---:|---:|---:|
{cmp_rows}

The ±45 skin's spanwise modulus is a bound: {n(lam.E_WEB_FREE/lam.PA_PER_GPA,1)} GPa free, {n(lam.E_WEB_RESTRAINED/lam.PA_PER_GPA,1)} GPa restrained.

### 3. Wing

Caps to layer 2's stiffness criterion on this laminate's modulus: {n(lam.A_CAP_REQ*1e6,1)} mm² at the root, {lam.cap_plies(0.0)} UD plies dropping outboard, driven by {lam.CAP_DRIVER}. Torsion at V_D by the lift offset and C_m0; the governing case ({lam.T_ROOT_CASE}) puts {n(lam.q_torsion(0.0),0)} N/m into the cell. A monolithic ±45 box skin at the root needs ribs at {n((lam.MONO_PITCH_ROWS[2][1] or 0)*1000,0)} mm even at {lam.MONO_PITCH_ROWS[2][0]} plies, so the skin and the rib pitch are sized together over sandwich candidates:

| Zone | y (m) | rib pitch (mm) | box skin | RF | nose | aft |
|---|---|---:|---|---:|---|---|
{zone_rows}

| Zone | region | chord | planform (m²) | construction | skin mass (kg) |
|---|---|---|---:|---|---:|
{region_rows}

Covered planform {cover:.4f} m² of {lam.S:.4f} m² ({cover/lam.S:.2%}). Root fitting on layer 2's {sd.T_FITTING*1000:.1f} mm: bearing RF {rf['rf0']:.2f} against the ×{sd.SF_COMPOSITE_ATT} attachment factor on the {rf['env']} allowable ({n(rf['sig_allow']/1e6,0)} MPa); the lug that closes it is {n(rf['t_req']*1000,2)} mm, laid as {rf['n_pl']} quasi-isotropic twill plies = {n(rf['t']*1000,2)} mm (RF {rf['rf']:.2f}).

| Wing, both, member | kg |
|---|---:|
{wing_rows}
| aileron balance masses ({lam.L_HORN*1000:.0f} mm horn) | {lam.M_BAL_AIL:.3f} |
| **wing row** | **{lam.M_WING_ROW:.3f}** ({n(lam.WING_KG_M2_LAM,2)} kg/m²) |

### 4. Pod, keel and bulkheads

The pod shell is laid on `loft`'s lofted pod, **{n(lam.A_POD_WET,3)} m²** (π D L × {lam.LOFT_POD_WET_FRAC:.4f}, cited from `fischer26e_loft.py` as a snapshot because loft → install → lam forbids the import) instead of layer 1's handbook {n(lam.A_POD_WET_PD,3)} m²: the real pod adds {lam.M_POD_AREA_DELTA:+.3f} kg, and the pod row is {n(lam.M_POD_LAM,3)} kg against the {n(pd.POD_MASS,3)} kg layer 1 carries ({lam.POD_ROW_VS_PD:+.3f} kg; A-10). Every pod frame is on loft's cut table ({len(lam.LOFT_FRAMES)} stations; longest shell bay {n(lam.SHELL_BAY_L*1000,0)} mm). R-SD-PACK-1 closes on ONE pack load set (`lam.PACK_LOADS`): the {n(lam.P_PACK_CRASH/1000,2)} kN USAR.561 forward crash on the pack-fwd retention bulkhead ({lam.cand_bulk(lam.GIMBAL_BULK)}), the {n(lam.N_DOWN_ULT,2)} g down case ({lam.N_DOWN_CASE}) on two keel beams spanning loft's retention frames {n(lam.KEEL_SPAN*1000,0)} mm apart, and the catapult shoe at the hot-high corner peak ({n(lam.A_RAIL,3)} g, {n(lam.P_SHOE/1000,2)} kN) through the keel caps, with the pack's {n(lam.P_PACK_LAUNCH,0)} N share bearing aft on the pack-aft frame. The keel and floor weigh **{n(lam.M_KEEL_LAM,3)} kg** (rev 2 spanned layer 1's whole {n(lam.KEEL_BAY_L_RV2*1000,0)} mm bay); the two retention frames, {n(lam.M_RETENTION_FRAMES_LAM,3)} kg, are inside the pod row. `install` imports the keel into its mounting row and carries only the pack hardware (A-8, A-9).

**Pod shell method.** The longest bay between loft's frames ({lam.SHELL_BAY_L*1000:.0f} mm) is an orthotropic sandwich cylinder of R {n(lam.R_POD*1000,1)} mm: Donnell's equations on the laminate's ABD (NASA SP-8007 orthotropic form), SP-8007's axial knockdown γ = 1 − {lam.SP8007_KD_AX} (1 − e^−φ), its sandwich reduction (shear crimping N = S when V ≥ 1), shear on the flat Seydel value, Rc + Rs² = 1 (Bruhn C9). Batdorf Z = {n(bayp['Z'],1)} on the laid wall; R/t_eq = {n(bayp['R_t'],1)} is a thick wall, below the band SP-8007's curve was fitted on. Ultimate loads at the carry-through: Nx {n(cvp['Nx']/1000,1)} kN/m, q {n(cvp['Nxy']/1000,1)} kN/m. The flat quarter-circumference panel is kept as the conservative bound; the curved allowable exceeds it on every laminate (selfcheck) and reduces to it as R → ∞.{pod_near_txt}

| shell | laminate | kg/m² | N_cr flat (kN/m) | γ | N_cr curved (kN/m) | RF flat | RF curved | binds |
|---|---|---:|---:|---:|---:|---:|---:|---|
{pod_shell_rows}

| Pod member | kg |
|---|---:|
{pod_rows}
| **pod row** | **{lam.M_POD_LAM:.3f}** |

### 5. Booms and tails

The tube must carry layer 2's boom moment at first ply and SP-8007 buckling, hold layer 2's EI ({n(lam.EI_BOOM_REQ,0)} Nm²), and be wound (at least {lam.BOOM_K_MIN} woven ±45 layer a side — the v1 A-36 decision; a pultruded all-0° tube has G {n(lam.BOOM_PULT['Gxy']/lam.PA_PER_GPA,2)} GPa). The adopted tube is {boom_txt}; {boom_v1_txt}. `flutter` runs the tail on it and publishes the G its requirement closes at; R-LAM-10 accepts the tube at GJ ≥ {n(lam.GJ_BOOM_REQ,0)} Nm² (the B-basis of the prediction).

| Tail group member | kg |
|---|---:|
{tail_rows}
| balance masses (elevator, 2 rudders) | {lam.M_BAL_TAIL:.3f} |
| **tail row** | **{lam.M_TAIL_ROW:.3f}** |

### 6. Bonded joints

Adhesive design {n(lam.ADH_FLIGHT/1e6,1)} MPa at the flight ETW and {n(lam.ADH_SOAK/1e6,1)} MPa at the soak; overlap by Hart-Smith (q/τ + {lam.HART_SMITH_TROUGH:.0f}/λ).

| Joint | q (kN/m) | environment | required (mm) | laid (mm) | |
|---|---:|---|---:|---:|---|
{joint_rows}

### 7. RE-BASELINE 2 convergence

Tolerance ±{lam.CONV_TOL:.0%}, the first-article weighing band (R-LAM-14):

| Figure | unit | this file | layer 1 snapshot | Δ | verdict | layer-1 symbol |
|---|---|---:|---:|---:|---|---|
{conv_rows}


| `pd.MASS_ITEMS` row | layer 1 (kg) | this file (kg) | Δ (kg) |
|---|---:|---:|---:|
{mass_rows}
| **total** | **{lam.M_STRUCT_L1:.3f}** | **{lam.M_STRUCT_LAM:.3f}** | **{delta:+.3f}** |

### 8. Coupon programme

| Test | standard | laminate | conditions | each | total | acceptance |
|---|---|---|---|---:|---:|---|
{coupon_rows}

**{lam.N_COUPONS} specimens.**

### 9. Upstream findings and requirements

| File | symbol | layer value | corrected | consequence |
|---|---|---|---|---|
{up_rows}

| Requirement | acceptance |
|---|---|
{req_rows}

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
