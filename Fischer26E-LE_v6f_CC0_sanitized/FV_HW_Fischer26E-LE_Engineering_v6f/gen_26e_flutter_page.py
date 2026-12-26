#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_flutter.md from fischer26e_flutter.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_flutter as fl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_flutter.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fl.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    r0 = fl.section(0.0)
    bh, th = fl.MODES_HI
    bl, tl = fl.MODES_LO
    fs_w, lab_w = fl.WING_MODEL.in_vacuo(True)
    fs_t, lab_t = fl.TAIL_MODEL.in_vacuo(True)
    flut_met = fl.FLUTTER_MET
    v_bind = fl.V_FLUT_BIND
    wing_delta = fl.M_WING_TOTAL - fl.WING_ROW_L1
    tail_delta = fl.M_TAIL_TOTAL - fl.TAIL_ROW_L1
    G_c = fl.G_TUBE_CLOSE if fl.G_TUBE_CLOSE else fl.G_TUBE_BAND[-1]
    src = "`lam`'s laid" if fl.HAVE_LAM else "this file's own fallback"

    def vt(V, d=1):
        return fl.vtxt(V, d)

    section_rows = "\n".join(
        f"| {fl.NODES[i]:.3f} | {fl.section(fl.NODES[i])['c']:.3f} | {fl.section(fl.NODES[i])['EI']:,.0f} | "
        f"{fl.section(fl.NODES[i])['GJ']:,.0f} | {fl.section(fl.NODES[i])['m']:.3f} | {fl.section(fl.NODES[i])['x_cg']:.1%} |"
        for i in range(0, fl.N_EL + 1, 4))
    mass_rows = "\n".join(f"| {name} | {kg:.3f} |" for name, kg in fl.WING_MASS_ROWS)
    mode_rows = "\n".join(
        [f"| bending {i+1} | {bh[i]['f']:.2f} | {bl[i]['f']:.2f} |" for i in range(3)]
        + [f"| torsion {i+1} | {th[i]['f']:.2f} | {tl[i]['f']:.2f} |" for i in range(2)])
    tail_mode_rows = "\n".join(
        f"| {name} | {f:.2f} |" for name, f in (
            ("symmetric heave on boom bending", fl.F_TAIL_HEAVE),
            ("antisymmetric roll (booms out of phase)", fl.F_TAIL_ROLL),
            ("tail-plate bending between the booms", fl.F_TAIL_PLATE_BEND),
            ("pitch on boom torsion", fl.F_TAIL_PITCH),
            ("tail-plate torsion between the booms", fl.F_TAIL_PLATE_TORS)))
    G_rows = "\n".join(
        f"| {G/ fl.PA_PER_GPA:.0f} | {fp:.2f} | {(n(Vf,1) + ' (' + n(Vf/fl.V_D,2) + ' V_D)') if Vf else '> ' + n(fl.V_SWEEP_TAIL_BAND,0)} | "
        f"{'**FAILED**' if (Vf is not None and Vf < fl.V_FLUT_REQ) else 'met'} |"
        for G, fp, Vf, ff in fl.TAIL_G_ROWS)
    tail_sweep_rows = "\n".join(
        f"| {V:.0f} | " + " | ".join(f"{f:.2f} / {z:+.3f}" for f, z, k in m) + " |"
        for V, m in fl.TAIL_ROWS if V <= max(60.0, (fl.V_FLUT_TAIL or 0.0) + 5.0) and abs(V - round(V / 10.0) * 10.0) < 1e-6)
    tail_head = " | ".join(f"{l} f / ζ" for l in lab_t)
    fat_rows = "\n".join(
        f"| {name} | {stress} | {fl.FATIGUE[key]:.1e} | "
        f"{n(fl.life_sorties(key), 0) if fl.life_sorties(key) < 1e6 else format(fl.life_sorties(key), '.1e') if math.isfinite(fl.life_sorties(key)) else 'unbounded'} | "
        f"{'met' if fl.life_sorties(key) >= fl.N_SORTIES_LIFE else '**FAILED**'} |"
        for name, stress, key in (
            ("wing root cap", f"{fl.SIG_CAP_PER_G/1e6:.1f} MPa/g", "cap"),
            ("wing root bolts (4 × M8)", f"{fl.TAU_ROOT_BOLT_PER_G/1e6:.1f} MPa/g range", "root_bolt"),
            ("boom root", f"{fl.SIG_BOOM_PER_N*fl.L_TAIL_GUST_PER_MS/2/1e6:.1f} MPa per m/s gust", "boom"),
            ("catapult shoe bolts", f"{fl.TAU_SHOE_BOLT/1e6:.1f} MPa per launch", "shoe_bolt"),
            ("shoe bearing on the keel", f"{fl.SIG_SHOE_BRG/1e6:.0f} MPa per launch", "shoe_bearing"),
            ("pack retention", f"{fl.P_PACK_LAUNCH/fl.P_PACK_CRASH_ULT:.2f} of its ultimate", "pack_retention")))
    gvt_rows = "\n".join(
        f"| {name} | {f:.2f} | {lo:.2f}–{hi:.2f} |" for name, f, lo, hi in (
            ("wing first bending", fl.F1_BEND, fl.F1_BEND_LO, fl.F1_BEND_HI),
            ("wing second bending", fl.F2_BEND, bl[1]["f"], fl.F2_BEND),
            ("wing first torsion", fl.F1_TORS, fl.F1_TORS * (1 - fl.GVT_TOL), fl.F1_TORS * (1 + fl.GVT_TOL)),
            ("tail heave on the booms", fl.F_TAIL_HEAVE, fl.F_TAIL_HEAVE * (1 - fl.GVT_TOL), fl.F_TAIL_HEAVE * (1 + fl.GVT_TOL)),
            ("tail roll on the booms", fl.F_TAIL_ROLL, fl.F_TAIL_ROLL * (1 - fl.GVT_TOL), fl.F_TAIL_ROLL * (1 + fl.GVT_TOL)),
            ("tail pitch on boom torsion", fl.F_TAIL_PITCH, fl.TAIL_PITCH_ACCEPT[0], fl.TAIL_PITCH_ACCEPT[1])))
    conv_rows = "\n".join(
        f"| {nm} | {v:.3f} | {('%.3f' % vl) if vl is not None else '—'} | {v1:.3f} | {d1:+.1%} | "
        f"{'CONVERGED' if okc else '**DIFFERS**'} |"
        for nm, v, vl, v1, d1, okc in (
            ("wing incl. ailerons and balance", fl.M_WING_TOTAL, fl.lam.M_WING_ROW if fl.HAVE_LAM else None,
             fl.WING_ROW_L1, fl.WING_VS_L1, fl.WING_CONVERGED),
            ("tail booms + empennage", fl.M_TAIL_TOTAL, fl.lam.M_TAIL_ROW if fl.HAVE_LAM else None,
             fl.TAIL_ROW_L1, fl.TAIL_VS_L1, fl.TAIL_CONVERGED)))
    bind_txt = (f"**the {fl.BINDING} is the binding case** at **{vt(v_bind)} = {n(v_bind/fl.V_D,2)} V_D** against a "
                f"{fl.FLUTTER_MARGIN:.1f} V_D requirement of {n(fl.V_FLUT_REQ,1)} m/s — "
                f"**{'met' if flut_met else 'FAILED'}, margin {fl.FLUTTER_MARGIN_PCT:+.0%}**"
                if v_bind is not None else "no mode of the wing or the tail flutters inside the sweep")
    g_txt = (f"the requirement closes at **G ≥ {G_c/ fl.PA_PER_GPA:.2f} GPa**; the tube `lam` lays has a CLT shear modulus of "
             f"{n(fl.G_TUBE/ fl.PA_PER_GPA,2)} GPa, {n(fl.G_TUBE/G_c,2)}× that, and a pultruded UD tube at "
             f"{fl.G_TUBE_BAND[0]/ fl.PA_PER_GPA:.0f} GPa would be {n(fl.G_TUBE_BAND[0]/G_c,2)}× — so R-SD-FLUT-1 is "
             f"{'met' if flut_met else 'FAILED'} on the predicted G and open until the delivered tube is torsion-tested "
             f"(R-FLUT-BOOM-G)." if fl.G_TUBE_CLOSE else "no tube modulus in the swept band closes the requirement.")
    wing_far = fl.V_FLUT_WING is None or fl.V_FLUT_WING >= 2 * fl.V_FLUT_REQ
    wing_txt = "far from flutter" if wing_far else "within twice the requirement of flutter"
    md = f"""<a id="fischer26e-flutter"></a>
<!-- page: /chapters/fischer26e-aeroelasticity.html | slug: fischer26e-aeroelasticity -->

```yaml
id: "F.E-FLUTTER"
title: Fischer 26E — Aeroelasticity, Wing-Box FE and Fatigue
cluster: FISCHER26
source: /chapters/fischer26e-aeroelasticity.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-LAM", "F.7E"]
related: ["F.E-LAM", "F.E-FCS", "F.E-DYN", "F.E-MASS", "F.M-SD"]
influences: ["F.E-FCS", "F.E-SYS", "F.E-MASS", "F.E-LOFT", "F.E-OPS"]
status: reference
trl: 2
```

## Fischer 26E — Aeroelasticity, Wing-Box FE and Fatigue

*Source page:* `/chapters/fischer26e-aeroelasticity.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-FLUTTER

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* A tapered finite-element model of {src} wing box, its bending and torsion modes with an honest band, the tip deflection a proof test can be judged against, bending–torsion flutter of the wing and of the horizontal tail on its two booms by a p-k solution with Theodorsen aerodynamics, divergence, aileron reversal, control-surface mass balance, and a Miner-sum fatigue life over the launch, gust and recovery spectra. Computed by `fischer26e_flutter.py`; this page is generated from it. Re-baseline 2: re-run on the {n(pd.S_REF,2)} m² / {n(pd.B_SPAN,2)} m, {n(pd.MTOW,1)} kg aircraft and on `lam`'s masses, stiffness and wound boom tube, with the servos (`dyn`'s) out of the structure rows.

> **KEY TAKEAWAY:** On the structure `lam` lays, {bind_txt}. The tail's classic pair is the boom-bending heave at **{n(fl.F_TAIL_HEAVE,2)} Hz** (layer 2's {n(fl.F_BOOM_SD,1)} Hz is the bare tube) and the pitch mode on boom torsion at {n(fl.F_TAIL_PITCH,2)} Hz, and the tube's shear modulus decides it: {g_txt} The wing is {wing_txt} — first bending **{n(fl.F1_BEND,2)} Hz** (band {n(fl.F1_BEND_LO,2)}–{n(fl.F1_BEND_HI,2)} from the ±45 restraint bound), torsion {n(fl.F1_TORS,1)} Hz, coalescence at {vt(fl.V_FLUT_WING,0)}, divergence {n(fl.V_DIV,0)} m/s, reversal {n(fl.V_REV,0)} m/s. For `fcs`: notch 1 at **{n(fl.NOTCH_WING_HZ,2)} Hz** (width {n(fl.NOTCH_WING_BW_HZ,2)}), notch 2 at **{n(fl.NOTCH_TAIL_HZ,2)} Hz** (width {n(fl.NOTCH_TAIL_BW_HZ,2)}), rate-loop crossover below {n(fl.NOTCH_TAIL_HZ/3,1)} Hz — the wing notch is {fl.F1_BEND/fl.V1_F1_BEND - 1:+.0%} against v1's {fl.V1_F1_BEND:.2f} Hz. The proof-test tip deflection at limit load is **{n(fl.TIP_DEFL*1000,0)} mm** (accept {n(fl.TIP_DEFL_MIN*1000,0)}–{n(fl.TIP_DEFL_MAX*1000,0)}), not layer 2's {n(fl.TIP_DEFL_SD*1000,0)} mm caps-only read-back. The wing row this file integrates is {n(fl.M_WING_TOTAL,2)} kg ({'converged with' if fl.WING_CONVERGED else 'DIFFERENT from'} layer 1's {n(fl.WING_ROW_L1,2)} kg, {wing_delta:+.2f}), the tail row {n(fl.M_TAIL_TOTAL,2)} kg ({'converged with' if fl.TAIL_CONVERGED else 'outside the band of'} layer 1's {n(fl.TAIL_ROW_L1,2)} kg, {tail_delta:+.2f}), with {n(fl.M_BALANCE_TOTAL,3)} kg of balance mass inside them and no servos.

### 1. The wing box

The box is {src}: {'; '.join(line.strip() for line in fl.box_description()[1:])}. The elastic axis is the cell centroid at {fl.X_EA_FRAC:.0%} chord.

| y (m) | c (m) | EI (Nm²) | GJ (Nm²) | m (kg/m) | section CG |
|---:|---:|---:|---:|---:|---:|
{section_rows}

Root GJ {n(r0['GJ'],0)} Nm² against layer 2's {n(fl.GJ_SD_ROOT,0)} Nm² estimate on its rectangular web-thickness cell ({n(r0['GJ']/fl.GJ_SD_ROOT,2)}×). The section CG runs from {r0['x_cg']:.1%} c at the root to {fl.section(fl.B/2)['x_cg']:.1%} c at the tip, against the {fl.X_EA_FRAC:.0%} c elastic axis.

| Wing mass, both wings | kg |
|---|---:|
{mass_rows}
| **structure** | **{n(fl.M_WING_STRUCT,3)}** |
| + aileron balance masses | {n(2*fl.M_BAL_AIL_EACH,3)} |
| **wing row** | **{n(fl.M_WING_TOTAL,3)}** |
| layer 1 row at {pd.WING_KG_M2:.3f} kg/m² | {n(fl.WING_ROW_L1,3)} |

### 2. Modes and the proof-test deflection

Hermite beam elements for bending, linear elements for torsion, consistent mass, {fl.N_EL} elements on the cantilevered semi-span with the mast gimbal ({pd.MAST_GIMBAL_MASS:.2f} kg at {n(pd.Y_MAST_GIMBAL,3)} m), the aileron servo and `lam`'s point items lumped; Cholesky reduction and a cyclic Jacobi solver written inline. The FE reproduces the uniform cantilever's closed-form frequencies to better than 1 % (selfcheck).

| Mode | skin {fl.SKIN_LABELS[0]} (Hz) | skin {fl.SKIN_LABELS[1]} (Hz) |
|---|---:|---:|
{mode_rows}

**f1 bending {n(fl.F1_BEND,2)} Hz, band {n(fl.F1_BEND_LO,2)}–{n(fl.F1_BEND_HI,2)} Hz**; torsion {n(fl.F1_TORS,2)} Hz does not see the bound. Tip deflection at limit load on the full box: **{n(fl.TIP_DEFL*1000,1)} mm** ({n(fl.TIP_DEFL/(fl.B/2)*100,2)} % of semi-span), band {n(fl.TIP_DEFL_HI*1000,1)}–{n(fl.TIP_DEFL_LO*1000,1)} mm from the skin bound, acceptance {n(fl.TIP_DEFL_MIN*1000,0)}–{n(fl.TIP_DEFL_MAX*1000,0)} mm with ±{fl.E_SCATTER:.0%} on the laminate moduli. Layer 2's {n(fl.TIP_DEFL_SD*1000,1)} mm was its {sd.DEFL_LIMIT:.0%} sizing target read back on the caps alone: the webs and skins carry {1 - r0['EI_caps']/r0['EI']:.0%} of the root EI at the upper bound and {1 - fl.section(0.0, skin_E=fl.E_SKIN_LO)['EI_caps']/fl.section(0.0, skin_E=fl.E_SKIN_LO)['EI']:.0%} at the lower (R-FLUT-PROOF).

### 3. Wing flutter, divergence, reversal

Theodorsen's lift and moment with C(k) by Jones' two-term approximation (valid k < 1), strip theory with the 3-D lift-slope ratio {n(pd.wing_lift_slope()/(2*math.pi),3)} on the circulatory terms, p-k determinant iteration on {len(lab_w)} modes ({', '.join(f'{l} {f:.1f} Hz' for f, l in zip(fs_w, lab_w))} coupled in vacuo). Speeds are EAS at sea-level density.

Wing flutter: **{vt(fl.V_FLUT_WING)}**{(', ' + n(fl.F_FLUT_WING,1) + ' Hz, k = ' + n(fl.K_FLUT_WING,2)) if fl.V_FLUT_WING else ''}; with the skin at its soft bound {vt(fl.V_FLUT_WING_LO)}; binary {vt(fl.V_FLUT_BINARY)}. Divergence **{n(fl.V_DIV,0)} m/s EAS ({n(fl.V_DIV/fl.V_D,1)} V_D)** with e = {fl.X_EA_FRAC - fl.X_AC_FRAC:.2f} c. Aileron reversal **{n(fl.V_REV,0)} m/s EAS**; roll effectiveness {n(fl.roll_effectiveness(fl.V_CRUISE),3)} at V_C and {n(fl.roll_effectiveness(fl.V_D),3)} at V_D.

### 4. The tail on the booms

The boom is {'`lam`' + chr(39) + 's wound tube' if fl.HAVE_LAM else 'layer 2' + chr(39) + 's tube'} ({fl.BOOM['stack']}, ⌀{sd.BOOM_OD*1000:.0f} mm, wall {n(fl.BOOM['t']*1000,2)} mm, {n(fl.BOOM['L'],2)} m): {n(fl.K_BOOM_BEND,0)} N/m in bending at its tip and {n(fl.K_BOOM_TORS,0)} Nm/rad in torsion on G {n(fl.G_TUBE/ fl.PA_PER_GPA,2)} GPa. The tail plate ({n(fl.TAIL_SEC['m'],3)} kg/m, section CG {fl.TAIL_SEC['x_cg']:.1%} c, {n((fl.TAIL_SEC['x_cg']-fl.X_TAIL_REF)*pd.C_HT*1000,0)} mm behind the boom axis) is a beam on those two supports with the fins ({n(fl.M_FIN_GROUP,3)} kg each with rudder and balance) on its ends.

| Tail-on-booms mode | Hz |
|---|---:|
{tail_mode_rows}

**UPSTREAM FINDING** (`fischer26e_sd.py`, `boom_sizing()['f1']`): the {n(fl.F_BOOM_SD,1)} Hz layer 2 publishes is the bare tube; loaded, the boom's first bending is {n(fl.F_TAIL_HEAVE,2)} Hz ({n(fl.F_TAIL_HEAVE/fl.F_BOOM_SD,2)}×).

p-k on {len(lab_t)} modes ({', '.join(f'{l} {f:.1f}' for f, l in zip(fs_t, lab_t))} Hz in vacuo), strip theory on the tail chord about the boom axis at the tail c/4, dynamic-pressure ratio {pd.ETA_TAIL:.2f}:

| V EAS | {tail_head} |
|---:|{'---:|' * len(lab_t)}
{tail_sweep_rows}

Tail flutter: **{vt(fl.V_FLUT_TAIL)}**{(', ' + n(fl.F_FLUT_TAIL,2) + ' Hz — ' + n(fl.V_FLUT_TAIL/fl.V_D,2) + ' V_D against ' + format(fl.FLUTTER_MARGIN, '.1f') + ' V_D (' + n(fl.V_FLUT_REQ,1) + ' m/s): ' + ('met' if fl.V_FLUT_TAIL >= fl.V_FLUT_REQ else 'FAILED') + ', margin ' + format(fl.V_FLUT_TAIL/fl.V_FLUT_REQ - 1, '+.0%')) if fl.V_FLUT_TAIL else ''}.

| tube G (GPa) | pitch mode (Hz) | V_flutter EAS | verdict |
|---:|---:|---:|---|
{G_rows}

{g_txt[0].upper() + g_txt[1:]}

### 5. Control-surface balance and convergence

Full static balance about every hinge on a {fl.L_HORN*1000:.0f} mm horn: **{n(fl.M_BAL_AIL_EACH*1000,0)} g per aileron**, {n(fl.M_BAL_ELEV*1000,0)} g on the elevator, {n(fl.M_BAL_RUDD_EACH*1000,0)} g per rudder — {n(fl.M_BALANCE_TOTAL,3)} kg in all (R-FLUT-AIL-BAL); the masses are `lam`'s laminate's static moments, this file's own integration agrees ({n(fl.AIL_STATIC_MOMENT_FL*1000,1)} vs {n(fl.AIL_STATIC_MOMENT*1000,1)} g m per aileron).

RE-BASELINE 2 CONVERGENCE (tolerance ±{fl.CONV_TOL:.0%}, `lam`'s first-article weighing band):

| Row | this file (kg) | `lam` (kg) | layer 1 (kg) | vs layer 1 | |
|---|---:|---:|---:|---:|---|
{conv_rows}

The v1 rows carried all five servos ({n(fl.V1_SERVOS_IN_ROWS,3)} kg) that `dyn` owns; they are now only in the modal models as point masses.

### 6. Fatigue

One sortie: a launch at the shoe load {n(fl.P_SHOE_LIMIT,0)} N (layer 2's ultimate / {sd.SF_ULT}), {n(fl.T_STATION_S/3600,2)} h at V_C in a Press–Steiner gust spectrum (Hoblit ch. 3, parameters **ASSUMED**), a canopy opening reefed to {fl.N_OPEN_REEFED:.0f} g and an airbag landing at {fl.N_LAND_AIRFRAME:.0f} g. Laminate S-N σ_max/σ_ult = 1 − {fl.K_SN_LAMINATE:.2f} log₁₀N (**ASSUMED**); bolts to EN 1993-1-9 detail {fl.SN_BOLT_DELTA_C/1e6:.0f}, m = {fl.SN_BOLT_M:.0f}, γ_Mf {fl.GAMMA_MF}. Miner's rule over {fl.N_SORTIES_LIFE:,} sorties:

| Point | stress per cycle | D per {fl.N_SORTIES_LIFE:,} | life (sorties) | |
|---|---|---:|---:|---|
{fat_rows}

### 7. GVT, the notch, requirements

| GVT mode (R-FLUT-GVT-1) | predicted (Hz) | accept (Hz) |
|---|---:|---:|
{gvt_rows}

A tail pitch frequency below {n(fl.F_TAIL_PITCH_MIN,2)} Hz means the tube is below {G_c/ fl.PA_PER_GPA:.2f} GPa and the aircraft does not fly. **R-FLUT-BOOM-G**: tube shear modulus ≥ {G_c/ fl.PA_PER_GPA:.2f} GPa by a torsion test on the delivered tube ({n(fl.TORSION_TEST_NM,1)} Nm on a 1 m sample). **R-FLUT-NOTCH** for `fcs`: notch 1 at {n(fl.NOTCH_WING_HZ,2)} Hz, width {n(fl.NOTCH_WING_BW_HZ,2)} Hz (wing bending); notch 2 at {n(fl.NOTCH_TAIL_HZ,2)} Hz, width {n(fl.NOTCH_TAIL_BW_HZ,2)} Hz (tail heave); tail pitch {n(fl.NOTCH_TAIL_PITCH_HZ,2)} Hz; rate-loop crossover below {n(fl.NOTCH_TAIL_HZ/3,1)} Hz. **R-FLUT-PROOF**: first-article proof to limit load, tip {n(fl.TIP_DEFL_MIN*1000,0)}–{n(fl.TIP_DEFL_MAX*1000,0)} mm, set < 1 mm. **R-FLUT-FIN**, **R-FLUT-WHIRL**, **R-FLUT-FAT-1/2** stay open, each with its acceptance in the listing.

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
