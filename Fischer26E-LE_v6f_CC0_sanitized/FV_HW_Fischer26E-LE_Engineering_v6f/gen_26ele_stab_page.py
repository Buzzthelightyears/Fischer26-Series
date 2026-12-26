#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_stab.md and out/26ele_base_motion_spec.csv from fischer26ele_stab.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_stab as st

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out")
if "--out-dir" in sys.argv:                       # write to another directory (scratch runs), same file names
    OUT_DIR = sys.argv[sys.argv.index("--out-dir") + 1]
OUT = os.path.join(OUT_DIR, "pages_fischer26ele_stab.md")
OUT_CSV = os.path.join(OUT_DIR, "26ele_base_motion_spec.csv")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        st.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    t = st.turbulence_at_pad()
    sg = st.sigmas()
    spec = st.base_motion_spec()
    wl = st.wing_line()
    b, f = st.BASELINE, st.BASE_MODE
    kb = st.base_stiffness(st.N_PLATE_0, st.N_PAD_0, ("ss", "ss"))
    kf = st.base_stiffness(st.N_PLATE, st.N_PAD, ("ss", "ss"))
    mode_rows = "\n".join(
        f"| {lbl} | {r['pose']:.0f} | {r['lo']:.2f} | {r['nom']:.2f} | {r['hi']:.2f} | {r['lo'] / st.F_WING_HI:.2f} | {st.transmissibility(st.F_WING_HI, r['lo']):.2f} |"
        for lbl, band in (("baseline", b), ("flown", f)) for r in band["rows"])
    var_rows = "\n".join(
        f"| {r['n_plate']} | {r['n_pad']} | {r['floor']:.1f} | {r['nominal']:.1f} | {r['ceiling']:.1f} | {r['dm'] * 1000:.1f} | {'met' if r['meets'] else ('line only' if r['meets_line'] else '—')}"
        f"{' (flown)' if (st.ADOPT and r is st.VARIANT_BEST) else ''} |" for r in st.VARIANT_ROWS)
    try:
        import fischer26e_mfg as m26
        c = st.variant_cost(st.VARIANT_BEST["n_plate"], st.VARIANT_BEST["n_pad"], m26, m26.LABOUR_EUR_H)
        cost_txt = (f"{c['hours']:.2f} h of layup, material {c['material'][0]:.1f}–{c['material'][1]:.1f} EUR, labour "
                    f"{c['labour'][0]:.0f}–{c['labour'][1]:.0f} EUR: {c['total'][0]:.0f}–{c['total'][1]:.0f} EUR per aircraft")
    except Exception as e:                                  # pragma: no cover
        cost_txt = f"not computed ({e})"
    sev = st.SEVERITIES
    def sv(key, s_, col):
        return [r[col] for r in spec if r['channel'] == key and r['severity'] == s_][0]
    spec_rows = "\n".join(
        f"| {label} | " + " | ".join(f"**{sv(key, s, 'rms'):.4f}**" for s in sev) + " | "
        + " | ".join(f"{sv(key, s, 'rms_dryden'):.4f}" for s in sev) + f" | {sv(key, 'moderate', 'rms') / sv(key, 'moderate', 'rms_dryden'):.2f} |"
        for key, label, k in st.SPEC_CHANNELS)
    band_rows = "\n".join(
        f"| {label} | " + " | ".join(f"**{sv(key, s, 'band_vk'):.4f}**" for s in sev) + " | "
        + " | ".join(f"{sv(key, s, 'band_dryden'):.4f}" for s in sev) + " | "
        + " | ".join(f"{sv(key, s, 'band_dryden_hdbk'):.4f}" for s in sev) + " | "
        + f"{sv(key, 'moderate', 'band_dryden_mixed'):.4f} |"
        for key, label, k in st.SPEC_CHANNELS if key in ("p", "pd", "az"))
    turb_rows = "\n".join(
        f"| {label} | " + " | ".join(f"{t[pt][key]['total_vk'] * k:.5f} | {t[pt][key]['total'] * k:.5f}" for pt in t) + " |"
        for key, label, k in st.SPEC_CHANNELS)
    pad_rows = "\n".join(
        f"| {c['label']} | {c['D'][0][0]:.3f} | {c['t'] * 1000:.3f} | {st.PAD_FLOORS[k_]['floor']:.2f} | {st.PAD_FLOORS[k_]['nominal']:.2f} | "
        f"{st.PAD_FLOORS[k_]['ceiling']:.2f} | {st.PAD_FLOORS[k_]['floor'] / f['floor'] - 1:+.1%} | "
        f"{'yes' if st.PAD_FLOORS[k_]['floor'] >= st.F_ADOPT_FLOOR else '**no**'} | {c['note']} |"
        for k_, c in st.PAD_CASES.items())
    n88 = st.N_PLATE_0 * 2                                  # the QA's 8/8 pair
    g88 = st.first_mode_band(n88, st.N_PAD, pad=st.pad_cases(st.N_PAD)["skin credit"])["floor"] / st.first_mode_band(n88, st.N_PAD)["floor"] - 1
    share = {npl: st.base_stiffness(npl, st.N_PAD, ("ss", "ss"), 1 - st.E_SCATTER) for npl in (n88, st.N_PLATE)}
    share = {npl: v["k_rot"] / v["k_pad"] for npl, v in share.items()}
    src_rows = "\n".join(f"- <{u}>: {what}." for u, what in st.GUST_SOURCES)
    prim_rows = "\n".join(f"- {where}: {what}." for where, what in st.GUST_PRIMARY)
    lb = st.F_FLOOR_BONDED_LB
    bond_take = ("" if st.BOND_SPLIT is None else
                 f"A secondary-bonded doubler with zero shear transfer drops the floor to **{lb:.2f} Hz**, "
                 + ("below both the {:.2f} Hz adoption floor and the {:.2f} Hz separation line".format(st.F_ADOPT_FLOOR, st.F_TARGET)
                    if not st.BONDED_LB_MEETS_LINE else ("below the {:.2f} Hz adoption floor".format(st.F_ADOPT_FLOOR)
                                                         if not st.BONDED_LB_MEETS_ADOPTION else "still above the adoption floor"))
                 + ": the pad is co-laid in one cure by requirement (R-STAB-LE-7).")
    delta_rows = "\n".join(f"| {name} | {a:,.3f} | {bb:,.3f} | {cause} |" for name, a, bb, cause in st.DELTA_ROWS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in st.REQUIREMENTS)
    ass_rows = "\n".join(f"| {a} | {why} |" for a, why in st.ASSUMPTIONS)
    os.makedirs(OUT_DIR, exist_ok=True)
    st.write_spec_csv(OUT_CSV)
    gov_pt = max(t, key=lambda p: t[p]["az"]["total"])
    sl = st.sigmas_low_alt()

    def spec_v(ch, sev, col="rms"):
        return [r[col] for r in spec if r["channel"] == ch and r["severity"] == sev][0]
    spec_low_rows = "\n".join(
        f"| {label} | " + " | ".join(f"{spec_v(key, s, 'rms_low_alt'):.4f}" for s in sev) + " |"
        for key, label, k in st.SPEC_CHANNELS)
    fig7_rows = "\n".join(
        f"| {s} | {st.SIGMA_FIG7_POE[s]:.0e} | " + " | ".join(f"{v:.1f}" for v in st.SIGMA_FIG7_FT_S[s])
        + f" | **{sg[s]:.3f}** | {sl[s]:.3f} | {sg[s] / sl[s]:.2f} |" for s in sev)
    wl_rows = "\n".join(
        f"| {lbl} | " + " | ".join(f"{wl['az' + tag][s]:.3f}" for s in sev) + " | "
        + " | ".join(f"{wl['p' + tag][s]:.3f}" for s in sev) + " |"
        for tag, lbl in (("_vk", "**von Karman, quasi-steady (GOVERNING; in the spec table)**"),
                         ("", "Dryden, quasi-steady (the parent's convention; not the basis)"),
                         ("_dh", "Dryden per MIL-HDBK-1797 (L_w = 875 ft, 2 L_w form)"),
                         ("_dx", "8785C Dryden form at 875 ft (mixed, in neither document)"),
                         ("_vk_sears", f"von Karman x Sears |S| {wl['sears']:.2f} (lower bracket)")))
    dvk = wl["dryden_over_vk_band"]
    conv_rows = "\n".join(
        f"| {lbl} | " + " | ".join(f"{dvk[tg]['az'][s]:.3f}" for s in sev) + " | "
        + " | ".join(f"{dvk[tg]['p'][s]:.3f}" for s in sev) + f" | {wl['psd_dryden_over_vk'][tg]:.3f} |"
        for tg, lbl in st.DRYDEN_CONVENTIONS)
    conv_take = (f"The Dryden-to-von Karman gap depends on the Dryden convention, the governing von Karman does not: it is "
                 f"the same spectrum in MIL-F-8785C and MIL-HDBK-1797. Wing-line band RMS over von Karman (a_z, every level): "
                 f"{dvk['']['az']['moderate']:.2f} for Dryden per MIL-F-8785C/MathWorks (the parent's), "
                 f"{dvk['_dh']['az']['moderate']:.2f} for Dryden per MIL-HDBK-1797 (L_w = 875 ft in its 2 L_w form is the same "
                 f"w spectrum), {dvk['_dx']['az']['moderate']:.2f} only if the 8785C form is fed 875 ft, a mix neither document specifies.")
    po = st.prop_order_clearance()

    def rr(r):
        return "none" if r is None else f"{r[0]:,.0f}–{r[1]:,.0f}"
    po_rows = "\n".join(
        f"| {o['name']} | {o['f_lo']:.1f}–{o['f_hi']:.1f} | {o['margin_lo']:+.2f} / {o['margin_hi']:+.2f} | {o['worst']:+.2f} | "
        f"{rr(o['in_band'])} | {rr(o['in_guard'])} | {len(o['steady_violations'])} |" for o in po["orders"])
    pt_rows = "\n".join(
        f"| {lbl} | {kind} | {rpm:,.0f} | " + " | ".join(f"{o['points'][i][3]:.1f} ({o['points'][i][4]:+.2f})" for o in po["orders"]) + " |"
        for i, (lbl, kind, rpm) in enumerate(po["points"]))
    po_head = " | ".join(f"{o['name']} Hz (clr)" for o in po["orders"])
    if po["any_in_band"]:
        hit = [o for o in po["orders"] if o["in_band"]]
        po_take = ("**Open item:** " + "; ".join(f"{o['name']} enters the predicted mode band at {rr(o['in_band'])} rpm" for o in hit)
                   + f", inside the steady flight envelope ({po['rpm_min']:,.0f}–{po['rpm_max']:,.0f} rpm); R-STAB-LE-6 (GVT, "
                   "dwell limit, gimbal isolation) governs and the adopted pair is not changed here.")
    elif st.prop_order_status(po) == st.PROP_GUARD_DEFERRED:
        hit = [o for o in po["orders"] if o["in_guard"]]
        po_take = (f"**R-STAB-LE-6 {st.PROP_GUARD_DEFERRED}:** no propeller order enters the predicted mode band; "
                   + "; ".join(f"{o['name']} sits inside its {st.PROP_ORDER_CLEAR:.0%} guard at {rr(o['in_guard'])} rpm ("
                               + ", ".join(f"{p[0]} {p[2]:,.0f} rpm, {p[3]:.1f} Hz, {p[4]:+.0%} from the band" for p in o["steady_violations"])
                               + ")" for o in hit)
                   + "; the owner rules it out of the design, the prototype builder tunes it on the prototype. The "
                   "clearances are kept as information; the adopted pair is not changed.")
    elif po["any_in_guard"]:
        hit = [o for o in po["orders"] if o["in_guard"]]
        po_take = ("**Open item:** no propeller order enters the predicted mode band, but "
                   + "; ".join(f"{o['name']} sits inside its {st.PROP_ORDER_CLEAR:.0%} guard at {rr(o['in_guard'])} rpm ("
                               + ", ".join(f"{p[0]} {p[2]:,.0f} rpm, {p[3]:.1f} Hz, {p[4]:+.0%} from the band" for p in o["steady_violations"])
                               + ")" for o in hit)
                   + f", within the steady flight envelope ({po['rpm_min']:,.0f}-{po['rpm_max']:,.0f} rpm); the measured mode "
                   "decides (R-STAB-LE-6: GVT, dwell limit, gimbal isolation); the adopted pair is not changed here.")
    else:
        po_take = "Every propeller order clears the mode band and its guard at every steady rpm."
    nc_rows = "\n".join(f"- {x}" for x in st.NOT_COVERED)

    md = f"""<a id="fischer26ele-stab"></a>
<!-- page: /chapters/fischer26ele-stab.html | slug: fischer26ele-stab -->

```yaml
id: "F.LE-STAB"
title: Fischer 26E-LE — Airframe-Side Stability of the Gimbal Mounting Base
cluster: FISCHER26
source: /chapters/fischer26ele-stab.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.LE-LAM", "F.LE-PAY", "F.LE-FLUTTER", "F.LE-FCS", "F.LE-PROP"]
related: ["F.E-FLUTTER", "F.E-DYN", "F.7LE", "F.7A"]
influences: ["F.LE-MASS", "F.LE-MFG"]
status: reference
trl: 2
```

## Fischer 26E-LE — Airframe-Side Stability of the Gimbal Mounting Base

*Source page:* `/chapters/fischer26ele-stab.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-STAB

*Summary:* The airframe's side of the gimbal's mounting base: the pylon's stiffness chain (adapter plate, wing pad, bolts), the first mode of the pod on that base against the wing's own first-bending band, the stiffened laminate that the baseline needs, and the turbulence-driven rates and accelerations at the pylon pad for light, moderate and severe turbulence, issued as a base-motion table for the integrator. Computed by `fischer26ele_stab.py`; this page is generated from it. No pointing, beam or reach figure is computed (D7).

> **KEY TAKEAWAY:** The baseline base ({st.N_PLATE_0}-ply plate, {st.N_PAD_0}-ply pad) puts the pod's first mode at **{n(b['floor'], 1)}–{n(b['ceiling'], 1)} Hz** against a wing band that tops out at {n(st.F_WING_HI, 2)} Hz: a floor/wing ratio of **{n(b['floor'] / st.F_WING_HI)}** where the rule asks {n(st.SEPARATION, 1)}, so the pod mode would sit {'below, and within reach of, the wing band (the pod would be driven near resonance as the wing line sweeps its band)' if b['ceiling'] < st.F_WING_LO * 1.2 else 'in or close to the wing band, with up to ' + n(st.transmissibility(st.F_WING_HI, b['floor'])) + 'x amplification of the wing motion'}. The adapter plate and the wing pad are the compliance, both with a cube law in thickness, and both now come from a laminated-plate finite element (the old beam strips overstated them {n(1 / (st.fe_plate_rocking(st.N_PLATE_0) / st.k_plate_rot_strip(st.N_PLATE_0)), 1)}x on the plate and {n(st.k_pad_rot_strip(st.N_PAD_0, ('ss', 'ss')) / st.fe_pad_rocking(st.N_PAD_0, 'ss'), 1)}x on the pad): **{st.N_PLATE} plate plies with {st.N_PAD} wing-pad plies** bring the FE floor to **{n(f['floor'], 1)} Hz** ({n(f['floor'] / st.F_WING_HI)}x) for **+{n(st.DM_ADOPTED * 1000, 1)} g** on the pair, and it is adopted as the lightest pair that clears the line by the {st.KD_MARGIN - 1:.0%} design margin ({n(st.KD_MARGIN * st.F_TARGET, 1)} Hz) with the plate's rocking stiffness at {st.SHEAR_KD:g}x for transverse shear. In moderate turbulence at the MIL-F-8785C Fig. 7 sigma for {st.H_DESIGN_AGL_M:,.0f} m AGL ({n(sg['moderate'])} m/s, P 1e-3; {sg['moderate'] / sl['moderate']:.2f}x the parent's low-altitude {n(sl['moderate'])} m/s) the pad moves **{spec_v('az', 'moderate'):.2f} m/s² RMS vertically** and **{spec_v('p', 'moderate'):.2f} deg/s in roll**, on the design-basis spectrum (von Karman, L = 2,500 ft, quasi-steady, the structural-loads form of 14 CFR 25.341(b)), with the wing's first bending putting a narrow line on the pad at {n(wl['f_lo'])}–{n(wl['f_hi'])} Hz of **{wl['az_vk']['moderate']:.2f} m/s²** ({wl['az']['moderate']:.2f} m/s² on the parent's Dryden convention, {wl['az_vk_sears']['moderate']:.2f} m/s² with the Sears attenuation as the lower bracket). {conv_take} The wing skin under the pad is not credited (it would add {st.SKIN_CREDIT_GAIN:+.1%} to the floor, {n(st.F_FLOOR_SKIN_CREDIT)} Hz). {bond_take} {po_take} A gimbal loop that crosses over at or below **{n(st.F_HANDOVER)} Hz** stays {st.HANDOVER_RATIO:.0f}x clear of the base mode. TRL 2.

### 1. The compliance chain of one pylon

Pod {st.M_POD:.3f} kg (masts {st.M_MASTS:.2f} kg on {st.MAST_L * 1000:.0f} mm), pylon drop {st.PYLON_DROP * 1000:.0f} mm; {st.N_BOLT} x M5 on a {st.S_BOLT * 1000:.0f} mm square; adapter plate {st.SIDE_PLATE * 1000:.0f} mm square; wing pad {st.SIDE_PAD * 1000:.1f} mm square, pad laminate only (no skin credit), between simply supported (floor) and clamped (ceiling). Plate and pad by a Bogner-Fox-Schmit Kirchhoff plate FE with the laminate's full D (quarter model, h {st.FE_H_PLATE * 1000:.1f} mm plate / {st.FE_H_PAD * 1000:.0f} mm pad), validated on the square-plate centre-load coefficients (0.01160 simply supported, 0.00560 clamped) and within {st.FE_QA_TOL:.0%} of an independent QA's fine-mesh FE; plate rocking x {st.SHEAR_KD:g} for transverse shear. The old beam strips are shown as a cross-check only ('strip / FE').

| Laminate | k_plate N·m/rad | k_pad (ss) | k_pad (clamped) | k_bolts | k_rot (ss) | k_z (ss) kN/m | strip / FE, plate | strip / FE, pad (ss) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline ({st.N_PLATE_0} / {st.N_PAD_0} plies) | {kb['k_plate']:.0f} | {kb['k_pad']:.0f} | {st.k_pad_rot(st.N_PAD_0, ('clamp', 'clamp')):.0f} | {kb['k_bolt']:.3g} | {kb['k_rot']:.0f} | {kb['k_z'] / 1e3:.1f} | {kb['strip_plate'] / st.fe_plate_rocking(st.N_PLATE_0):.2f} | {kb['strip_pad'] / kb['k_pad']:.2f} |
| flown ({st.N_PLATE} / {st.N_PAD} plies) | {kf['k_plate']:.0f} | {kf['k_pad']:.0f} | {st.k_pad_rot(st.N_PAD, ('clamp', 'clamp')):.0f} | {kf['k_bolt']:.3g} | {kf['k_rot']:.0f} | {kf['k_z'] / 1e3:.1f} | {kf['strip_plate'] / st.fe_plate_rocking(st.N_PLATE):.2f} | {kf['strip_pad'] / kf['k_pad']:.2f} |

### 2. The pod on its base against the wing

Wing first bending {n(st.F_WING_LO)}–{n(st.F_WING_HI)} Hz (full set and masts off, both skin fits, read live from `flutter`). Rule: floor ≥ {n(st.SEPARATION, 1)} × {n(st.F_WING_HI)} = **{n(st.F_TARGET, 1)} Hz**, so the pod sees at most {n(st.TRANSMISSIBILITY_RULE)}x the pad's motion at the band top (undamped).

| Base | pod elevation, deg | floor Hz | nominal | ceiling | floor / wing top | T at wing top |
|---|---:|---:|---:|---:|---:|---:|
{mode_rows}

### 2b. The wing pad: skin credit and ply bond

Same plate FE and pod-on-base chain, the pad's own D swapped in, at {st.N_PLATE}/{st.N_PAD} plies (E −{st.E_SCATTER:.0%}, pad simply supported, lowest pose). Adoption floor {n(st.F_ADOPT_FLOOR)} Hz = {st.KD_MARGIN:.2f} × {n(st.F_TARGET)} Hz.

| Pad case | D11 N·m | t mm | floor Hz | nominal | ceiling | floor vs adopted | clears adoption floor | role |
|---|---:|---:|---:|---:|---:|---:|---|---|
{pad_rows}

**Skin credit: not credited, quantified.** The parent's box skin at the pylon station ({st.N_SKIN_FACE} twill ply at 45 per face; the pad replaces the {st.SKIN_CAND[1] * 1000:.0f} mm core and the faces stay) stacked over and under the pad, full composite action, adds **{st.SKIN_CREDIT_GAIN:+.1%}** to the floor ({n(f['floor'], 3)} → {n(st.F_FLOOR_SKIN_CREDIT, 3)} Hz). On the QA's {n88}/{st.N_PAD} pair the same computation gives {g88:+.1%} (the QA estimated about +7 %); on the adopted {st.N_PLATE}/{st.N_PAD} pair the pad carries {share[st.N_PLATE]:.0%} of the rocking compliance against {share[n88]:.0%} on {n88}/{st.N_PAD}, so the gain is larger. The adopted floor keeps no credit: the face-to-pad bond and the faces' continuity at the pad edge are not verified.

**Ply bond.** The adopted floor assumes the pad co-laid: one laminate, one cure, block order. If the {st.N_PAD - st.N_PAD_0 if st.BOND_SPLIT else 0} stiffening plies were a secondary-bonded doubler over the parent's {st.N_PAD_0}-ply pad, zero shear transfer (D_base + D_doubler, each about its own mid-plane) is the lower bound and full transfer (the two QI units stacked with a {st.T_BOND * 1000:.2f} mm bondline: repeated-unit order, but the bondline adds lever arm) the upper; a finite adhesive by the gamma method (slip modulus G_a/t_a, half-wave = pad side / 2; adhesive class figures ASSUMED) sits between. {bond_take}

### 3. The stiffened-laminate variant

Floors from the plate FE (E −{st.E_SCATTER:.0%}, pad simply supported, lowest pose). 'met' = floor ≥ {st.KD_MARGIN:g} × {n(st.F_TARGET, 1)} = {n(st.KD_MARGIN * st.F_TARGET, 1)} Hz (the design margin on the FE); 'line only' = clears {n(st.F_TARGET, 1)} Hz without the margin.

| plate plies | pad plies | floor Hz | nominal Hz | ceiling Hz | added g (pair) | rule |
|---:|---:|---:|---:|---:|---:|---|
{var_rows}

The lightest pair that meets the rule with the margin is **{st.VARIANT_BEST['n_plate']} plate plies and {st.VARIANT_BEST['n_pad']} pad plies**, +{n(st.VARIANT_BEST['dm'] * 1000, 1)} g for the pair; cost over the baseline layup through the parent's part functions: {cost_txt}. `mass` carries the plies as a new part of the mast-gimbal row and `mfg` lays them in item 26ELE-761.

### 4. Turbulence at the pad, per m/s of sigma

Gusts through the closed loops of `fcs` under both MIL-F-8785C forms: von Karman (L = 2,500 ft, the governing spectrum) and Dryden (the parent's L = 1,750 ft). The design height {st.H_DESIGN_AGL_M:,.0f} m AGL ({st.H_DESIGN_AGL_FT:,.0f} ft) is above the 2,000 ft floor of MIL-F-8785C's medium/high-altitude model (isotropic, sigma_u = sigma_v = sigma_w from the exceedance curves of Fig. 7), so the primary intensities are the Fig. 7 sigmas interpolated linearly between the 1,750 and 3,750 ft columns. The parent's 0.1 x W20 set (W20 = 15 / 30 / 45 kt, MIL-F-8785C Fig. 9 p.52; para 3.7.3.4 p.53) is the low-altitude model (below about 2,000 ft AGL, para 3.8.1 p.60, with the Fig. 10/11 scale-length formulas for 10 < h < 1,000 ft) and is reported alongside. Fig. 7 does not state whether its altitude is MSL or AGL; the design height is taken as AGL.

| severity | P exceedance | 500 ft | 1,750 ft | 3,750 ft | 7,500 ft | sigma here, m/s | parent's 0.1 x W20, m/s | ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{fig7_rows}

Table columns in ft/s. Source: {st.SIGMA_FIG7_SOURCE}.

Lever arms from the CG: {t[gov_pt]['_arms']['x']:+.3f} m forward, {t[gov_pt]['_arms']['y']:+.3f} m right, {t[gov_pt]['_arms']['z']:+.3f} m down. RMS per 1 m/s of sigma:

| Channel | {" | ".join(f"{pt}, von Karman | {pt}, Dryden" for pt in t)} |
|---|{"---:|" * (2 * len(t))}
{turb_rows}

### 5. Base-motion specification (1-sigma RMS at the pylon pad, the worse of the two points)

**Design basis: von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit (`GUST_GOVERNING`).** The spec is a structural-dynamic environment, and its one sharp feature, the wing line, sits far above the integral-scale break (L·ω/V ≈ {wl['Lvk_V']:.0f} on the von Karman scale), exactly where the two forms part: von Karman falls as ω^-5/3 and is the more correct form, Dryden falls as ω^-2 and is the form chosen for simulation convenience and flying qualities. The loads rules use von Karman alone. Sears is not credited because the modal model keeps quasi-steady aerodynamic damping, which unsteady aerodynamics also lowers, so attenuating only the gust force would not be a consistent bound; it stays as the lower bracket. Sources:

{src_rows}

Primary texts (owner-supplied MIL-F-8785C and MIL-HDBK-1797, 19 Dec 1997; 8785C PDF page = printed page; handbook PDF page with the printed page in brackets):

{prim_rows}

At the MIL-F-8785C Fig. 7 sigma, light / moderate / severe {n(sg['light'], 3)} / {n(sg['moderate'], 3)} / {n(sg['severe'], 3)} m/s (primary). Governing columns in bold; the parent's Dryden at its own governing point alongside:

| Channel | light (VK) | moderate (VK) | severe (VK) | light (Dryden) | moderate (Dryden) | severe (Dryden) | VK / Dryden |
|---|---:|---:|---:|---:|---:|---:|---:|
{spec_rows}

Band-limited RMS at the pad, every input restricted to the wing-line window {n(wl['band_hz'][0])}–{n(wl['band_hz'][1])} Hz (CSV `band_rms_von_karman`, `band_rms_dryden`, `band_rms_dryden_mil_hdbk_1797`, `band_rms_dryden_mixed_875ft`); von Karman / Dryden (MIL-F-8785C) = {wl['band_ratio']['az']:.2f}x on a_z and {wl['band_ratio']['p']:.2f}x on roll rate:

| Channel, wing-line band | light (VK) | moderate (VK) | severe (VK) | light (Dryden 8785C) | moderate (Dryden 8785C) | severe (Dryden 8785C) | light (Dryden MIL-HDBK-1797) | moderate (Dryden MIL-HDBK-1797) | severe (Dryden MIL-HDBK-1797) | moderate (8785C form at 875 ft, mixed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{band_rows}

**Dryden convention.** MIL-F-8785C (para 3.7.1.2 p.47, 3.7.2.1 p.47-48) writes Dryden w as sigma² (L_w/π) [1 + 3 (L_w Ω)²] / [1 + (L_w Ω)²]² with L_w = 1,750 ft; MIL-HDBK-1797 (p.804[678], p.808[682]) writes sigma² (2 L_w/π) [1 + 12 (L_w Ω)²] / [1 + 4 (L_w Ω)²]² with L_u = 2 L_w = 1,750 ft, L_w = 875 ft, and calls its spectra "the MIL-F-8785C spectra corrected for a factor of two" (footnote 14, p.805[679]). Substituting 2 L_w = 1,750 ft turns the handbook form into the 8785C one exactly: the same w spectrum, so the parent's Dryden (8785C/MathWorks form, L = 1,750 ft, `fischer26e_dyn.dryden_w`) is also the handbook's. The factor of two sits in the scale-length definition, not in the w spectrum. Only the mixed reading (the 8785C form fed 875 ft) differs: its high-frequency asymptote is proportional to 1/L, about 2x the PSD at the wing line. The von Karman forms are identical in both documents (1.339 × 2,500 ft = 2.678 × 1,250 ft). Wing-line band RMS over the governing von Karman:

| Dryden convention | a_z light | a_z moderate | a_z severe | roll rate light | roll rate moderate | roll rate severe | PSD / von Karman at the mode |
|---|---:|---:|---:|---:|---:|---:|---:|
{conv_rows}

{conv_take}

The governing table at the parent's low-altitude sigma {n(sl['light'], 3)} / {n(sl['moderate'], 3)} / {n(sl['severe'], 3)} m/s (CSV column `rms_low_alt_sigma`; the table is linear in sigma):

| Channel | light | moderate | severe |
|---|---:|---:|---:|
{spec_low_rows}

Every value is a 1-sigma RMS per channel; the governing flight point differs by channel (CSV `governing_point`); the wing-line terms combine with the rigid-body terms in quadrature. Accelerations are inertial, not specific force: an IMU on the pad reads an extra -g·phi on the lateral and +g·theta on the longitudinal axis.

**The wing line, three ways.** Wing first bending {n(wl['f_lo'])}–{n(wl['f_hi'])} Hz ({wl['case']}; damping {n(wl['zeta'])} of critical, aerodynamic share included). At the mode L·omega/V is {wl['Lw_V']:.0f} on the Dryden scale, where Dryden falls as omega^-2 and von Karman (MIL-F-8785C form, L = 2,500 ft) as omega^-5/3: von Karman is {wl['psd_ratio']:.1f}x Dryden in PSD there ({wl['psd_ratio_sameL']:.1f}x if von Karman were given the Dryden scale of 1,750 ft). The quasi-steady strip lift ignores the Sears unsteady attenuation: at reduced frequency k = {wl['k_red']:.2f} (semi-chord {wl['c_eff'] / 2 * 1000:.0f} mm, mode-shape weighted) the Liepmann approximation |S(k)|² ≈ 1/(1 + 2πk) gives |S| = {wl['sears']:.2f}. The von Karman quasi-steady figure is the **governing** one and is the CSV `of_which_wing_line` (also `wing_line_von_karman`); Dryden is `wing_line_dryden`.

| Wing line at the pad | a_z light, m/s² | moderate | severe | roll rate light, deg/s | moderate | severe |
|---|---:|---:|---:|---:|---:|---:|
{wl_rows}

Pod-on-base first mode {n(f['floor'], 1)}–{n(f['ceiling'], 1)} Hz (nominal {n(f['nominal'], 1)}). **Handover:** gimbal-loop crossover at or below {n(st.F_HANDOVER)} Hz ({n(st.W_HANDOVER, 1)} rad/s). The same table is `out/26ele_base_motion_spec.csv`. The pointing budget and the loop are the integrator's (D7).

### 5b. Propeller orders against the pod-on-base mode

Propeller {po['prop']} ({po['blades']} blades), read from `prop`: steady powered flight {po['rpm_min']:,.0f}–{po['rpm_max']:,.0f} rpm (cruise {po['rpm_cruise']:,.0f} ± 5 % per R-PROP-LE-3, slow flight at 1.2 Vs, every climb WOT point); descent is power-off with the prop folded (the parent's glide), so spool-up and folding sweep every order transiently. The rail exit and static WOT points are listed but are a catapult transient. Mode band of the flown base, isolator-free (pod hard-mounted, as modelled): {n(po['floor'], 1)}–{n(po['ceiling'], 1)} Hz; guard ±{st.PROP_ORDER_CLEAR:.0%}: {n(po['guard'][0], 1)}–{n(po['guard'][1], 1)} Hz.

| Order | Hz over the steady envelope | f / floor − 1 at min / max rpm | worst clearance | rpm in the mode band | rpm in the guard | steady points < {st.PROP_ORDER_CLEAR:.0%} clear |
|---|---:|---:|---:|---:|---:|---:|
{po_rows}

| Point | kind | rpm | {po_head} |
|---|---|---:|{"---:|" * len(po["orders"])}
{pt_rows}

'clr' is the signed clearance to the nearer edge of the mode band over that edge (negative: inside the band). {po_take}

### 5c. What the base-motion spec does not cover

The table is gust response at the pad and nothing else. The integrator adds:

{nc_rows}

### 6. Delta, requirements, assumptions

| Quantity | baseline | flown | Cause |
|---|---:|---:|---|
{delta_rows}

| Id | Requirement and acceptance |
|---|---|
{req_rows}

| Assumption | Replaced by |
|---|---|
{ass_rows}

### Listing

```
{listing}```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT} ({len(md):,} chars)")
    print(f"wrote {OUT_CSV}")


if __name__ == "__main__":
    main()
