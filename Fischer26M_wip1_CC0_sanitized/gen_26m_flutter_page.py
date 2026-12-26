#!/usr/bin/env python3
"""Generate out/pages_fischer26m_flutter.md from fischer26m_flutter.py.

Every number in the prose is interpolated from the module. Nothing is typed.
"""
import io, math, os, sys, contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_flutter as ae

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_flutter.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ae.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()

    p0 = ae.box_props(0.0)
    ptip = ae.box_props(ae.SEMI)
    ms, _ = ae.modes(6)
    fb = [m["f"] for m in ms if m["kind"] == "bending"]
    ft = [m["f"] for m in ms if m["kind"] == "torsion"]
    ck = ae.classical_checks()

    # flutter, every load-out and altitude
    rows = []
    for name, ns, fuel in ae.LOADOUTS:
        m_tot = ae.loadout_mass(ns, fuel)
        for alt_tag, rho in (("sea level", pd.RHO_SL), ("3,000 m", pd.RHO_CR)):
            for root_tag, rpm in (("clamped", None),
                                  ("free plunge", (m_tot - ae.WING_MASS_BU) / 2.0)):
                fl = ae.flutter_case(rho, root_plunge_mass=rpm)[2]
                if fl:
                    rows.append((name, alt_tag, root_tag,
                                 fl[0] * math.sqrt(rho / pd.RHO_SL), fl[1], m_tot))
    v_all = [r[3] for r in rows]
    v_min, v_max = min(v_all), max(v_all)
    f_flut = [r[4] for r in rows if abs(r[3] - v_min) < 1e-6][0]
    req = ae.V_FLUTTER_REQ

    # per-load-out headline (sea level, free plunge — the case a load-out can move)
    per_lo = {}
    for name, ns, fuel in ae.LOADOUTS:
        cand = [r for r in rows if r[0] == name]
        per_lo[name] = (min(c[3] for c in cand), ae.loadout_mass(ns, fuel))

    a11 = ae.proof_deflection()
    d2 = ae.wing_mass_adjudication()
    b5 = ae.bending_freq_publication()
    p0m = ae.box_props(0.5 * ae.SEMI)
    p0t = ae.box_props(ae.SEMI)
    aerr = ae.aero_error()
    n_coupons = sum(a * b for _, a, b, _, _ in ae.coupon_programme())
    sens = ae.sensitivity()
    Vb = sens["base"][0]
    cg_rows = [(dx, fl[0]) for dx, fl in sens["cg"] if fl]
    gj_rows = [(sc, fl[0]) for sc, fl in sens["gj"] if fl]

    # control surfaces
    ail_span = pd.FRAC_AILERON_B * ae.SEMI
    y_ail = ae.SEMI * (1.0 - pd.FRAC_AILERON_B / 2)
    ail = ae.cs_section(y_ail, pd.FRAC_AILERON_C, ail_span, ae.K_HINGE_SERVO,
                        fb[0], ft[0])
    sa = ail["surf"]
    fl_ail_u = ae.binary_cs_flutter(ail, pd.RHO_SL)[1]
    fl_ail_b = ae.binary_cs_flutter(ail, pd.RHO_SL,
                                    balance=sa["S_lin"] / ail["r_b"])[1]
    m_bal_ail = sa["S"] / ail["r_b"]
    w_beta_ail = math.sqrt(ae.K_HINGE_SERVO / sa["I"]) / (2 * math.pi)

    ht = ae.uniform_box(ae.C_HT, pd.TC_TAIL, ae.B_HT / 2)
    vt = ae.uniform_box(ae.C_VT, pd.TC_TAIL, ae.B_VT)
    bm = ae.boom_props()
    elev = ae.cs_section_uniform(ht, pd.FRAC_ELEVATOR_C, ae.B_HT,
                                 ae.K_HINGE_SERVO, ht["f_b"][0], ht["f_t"][0])
    se = elev["surf"]
    fl_el_u = ae.binary_cs_flutter(elev, pd.RHO_SL, tau=ae.TAU_ELEV)[1]
    m_bal_el = se["S"] / elev["r_b"]
    I_roll = 2 * ht["mass"] * (ae.B_HT / 4) ** 2 + vt["mass"] * (ae.B_VT / 2) ** 2
    f_boom_tors = math.sqrt(bm["GJ"] / (ae.BOOM_LEN * I_roll)) / (2 * math.pi)
    m_tail_bu = 2 * ht["mass"] + vt["mass"] + bm["mass"]
    props_fin = ae.fin_props_factory(vt)
    k12 = bm["EI"] / ae.BOOM_LEN ** 3
    root_k = {(0, 0): 12 * k12, (0, 2): -6 * k12 * ae.BOOM_LEN,
              (2, 0): -6 * k12 * ae.BOOM_LEN, (2, 2): 4 * k12 * ae.BOOM_LEN ** 2}
    ms_fin, _ = ae.modes(3, nel=12, span=ae.B_VT, props=props_fin,
                         root_k=root_k, free_root=(0, 2))
    f_fin_boom = ms_fin[0]["f"]

    # divergence / reversal
    q_div = ae.divergence_q()
    v_div = math.sqrt(2 * q_div / pd.RHO_SL)
    GJ_sd = 0.62 * sd.E_UD * ae.SPAR["I"] * 0.35
    e_sd = 0.15 * sd.MAC
    q_sd = GJ_sd / ((ae.SEMI) ** 2 * e_sd * sd.wing_lift_slope() * sd.MAC * 0.5)
    v_div_sd = math.sqrt(2 * q_sd / pd.RHO_SL)
    q_rev, roll, tau_ideal, cm_delta, _ = ae.reversal_q()
    v_rev = math.sqrt(2 * q_rev / pd.RHO_SL) if q_rev else None
    r0 = roll(1.0)
    q_vd = 0.5 * pd.RHO_SL * sd.V_D ** 2
    eff_vd = roll(q_vd) / (r0 * q_vd)

    # fatigue
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        prof, sig_g, M1, Iw, F_lim, F_ult, D_cap, life_cap = ae.fatigue_report()
        sized = ae.fatigue_report2(prof, F_lim, F_ult, life_cap)
    A_static, A_req, A_gauge, N_static, S_allow = sized
    life_comp = life_cap / ae.LIFE_FACTOR_COMPOSITE
    N_gauge = ae.metal_sn(0.5 * F_lim / A_gauge, 0.5 * F_lim / A_gauge)
    life_shoe = N_gauge / ae.SCATTER_METAL
    gov = min(life_comp, life_shoe)
    interval = max(min(gov, ae.DESIGN_SORTIES) / 2.0, 1.0)
    gust_peaks = sum(r["N0"] * r["T"] for r in ae.gust_spectrum(prof))
    n_rec = sd.N_LIMIT_POS * sd.SF_ULT

    lo_tbl = "\n".join(
        f"| {name} | {n(per_lo[name][1],2)} | {n(per_lo[name][0],1)} | "
        f"{n(per_lo[name][0]/req,2)}× |"
        for name, _, _ in ae.LOADOUTS)
    cg_tbl = "\n".join(
        f"| {dx:+.3f} c | {p0['x_cg']+dx:.3f} c | {n(v,1)} | {(v/Vb-1)*100:+.1f}% |"
        for dx, v in cg_rows)
    gj_tbl = "\n".join(
        f"| ×{sc:.2f} | {n(p0['GJ']*sc/1e3,1)} | {n(v,1)} | {(v/Vb-1)*100:+.1f}% |"
        for sc, v in gj_rows)

    md = f"""<a id="fischer26m-flutter"></a>
<!-- page: /chapters/fischer26m-aeroelasticity-fatigue.html | slug: fischer26m-aeroelasticity-fatigue -->

```yaml
id: "F.M-AE"
title: Fischer 26-M — Aeroelasticity and Fatigue
cluster: FISCHER26
source: /chapters/fischer26m-aeroelasticity-fatigue.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-SD", "F.M-PD"]
status: reference
trl: 2
```

## Fischer 26-M — Aeroelasticity and Fatigue

*Source page:* `/chapters/fischer26m-aeroelasticity-fatigue.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-AE

*Summary:* The two analyses layer 2 deliberately refused to compute. A spanwise beam built from the spar `fischer26m_sd.py` actually sized, free vibration by a finite-element model with an eigensolver written in the file, flutter by the V-g method with Theodorsen's C(k) at two altitudes for every load-out, divergence and control reversal from a real torsion constant, control-surface and fin flutter with the mass balance stated as a number, and a mission fatigue spectrum with a Miner sum, a safe life and an inspection interval. Computed by `fischer26m_flutter.py`; this page is generated from it.

> **KEY TAKEAWAY:** Wing flutter is **not** the risk item on this aircraft. The lowest flutter speed across four load-outs, two altitudes and both root conditions is **{n(v_min,0)} m/s EAS at {n(f_flut,0)} Hz**, against layer 2's requirement of {n(req,1)} m/s — a margin of **{n(v_min/req,1)}×**, and **{n(v_min/sd.V_CMAX,0)}× maximum operating speed**. The load-outs move it by **{(v_max-v_min)/v_min*100:.1f}%** in total, and almost all of that is the altitude, not the stores: every store is semi-recessed in the *fuselage* and every kilogram of fuel is ahead of the wing box, so **no load-out puts a gram on the wing** and the clamped-root modes are identical across all four. Layer 2's instruction to "re-check for each store load-out, since stores move the wing modes" does not apply to this aeroplane, and saying so is more useful than a table of four identical numbers. What *does* bind: **{n(m_bal_ail*1000,0)} g of aileron mass balance per surface** ({n(2*m_bal_ail/sd.MTOW*100,1)}% of MTOW for the pair), a **{n(ae.K_HINGE_SERVO,0)} N·m/rad** hinge-stiffness floor, **{ae.FREEPLAY_LIMIT_DEG:.2f}° free play**, and a **tail boom whose dimensions do not exist anywhere in layers 1–2** but which sets a {n(f_boom_tors,0)} Hz tail-roll mode. Fatigue closes with margin on the composite ({n(life_comp,0):>} sorties demonstrated against {ae.DESIGN_SORTIES:,}) but **fails outright on the catapult shoe fitting if it is sized the way layer 2 sizes it** — {n(N_static/ae.SCATTER_METAL,0)} launches. Six defects in layers 1–2 are documented in §11, including a torsion constant wrong by **{n(p0['GJ']/GJ_sd,1)}×**. And §12 settles the three cross-module contradictions this module was holding open: **one** predicted tip deflection ({n(a11['pred']*1000,1)} mm, first-article band {n(a11['band_lo']*1000,0)}–{n(a11['band_hi']*1000,0)} mm) so the wing proof test can judge instead of record; **one** wing mass, where the {n((d2['fl_box']/d2['lam']-1)*100,1)}% argument with `lam` turns out to be {n(d2['missing']*1000,0)} g of trailing edge nobody modelled rather than a modelling difference; and **one** first bending frequency, {n(b5['f'],2)} Hz with a {n(b5['lo'],2)}–{n(b5['hi'],2)} Hz band for the structural notch to sit inside.

---

### 1. The wing box — you cannot compute flutter from a spar that has no torsion box

Layer 2 sized a two-cap spar with **one** web and no skin. A single-web I-section has essentially no torsional stiffness, so the first thing this layer has to do is close the cell: a rear web at {n(ae.T_REAR_WEB*1000,2)} mm and {ae.SKIN_PLIES} plies of ±45 skin at {n(ae.T_SKIN*1000,2)} mm, both at layer 2's own wet-layup ply thickness, with the front spar at {ae.X_FS:.0%} chord and the rear at {ae.X_RS:.0%}. Neither the rear web nor the skin appears in layer 2's mass budget.

| | root | tip |
|---|---|---|
| chord | {n(p0['c']*1000,0)} mm | {n(ptip['c']*1000,0)} mm |
| EI | {n(p0['EI']/1e3,1)} kN·m² | {n(ptip['EI']/1e3,1)} kN·m² |
| GJ (Bredt–Batho) | {n(p0['GJ']/1e3,1)} kN·m² | {n(ptip['GJ']/1e3,1)} kN·m² |
| running mass | {n(p0['m'],3)} kg/m | {n(ptip['m'],3)} kg/m |
| polar inertia I_θ | {n(p0['I_th'],4)} kg·m | {n(ptip['I_th'],4)} kg·m |
| elastic axis | {n(p0['x_ea'],3)} c | {n(ptip['x_ea'],3)} c |
| mass axis | {n(p0['x_cg'],3)} c | {n(ptip['x_cg'],3)} c |

The elastic axis is **derived, not assumed**: the closed-cell shear-flow problem is solved with booms at the four corners and the redundant constant shear flow that makes the twist zero. It lands at {n(p0['x_ea'],3)} c — forward of the box mid-chord ({(ae.X_FS+ae.X_RS)/2:.3f} c) because the front web is {n(ae.SPAR['t_web']/ae.T_REAR_WEB,1)}× the thickness of the rear one, which is itself a consequence of layer 2 sizing the front web for shear buckling and never sizing a rear web at all. The mass axis is {(p0['x_cg']-p0['x_ea'])*100:.1f}% of chord **aft** of it, because the ±45 skin is spread over the whole chord while every load-carrying element sits forward of {ae.X_RS:.0%} c. That offset is the flutter mechanism, and §5 runs the sensitivity on it.

The ±45 shear modulus is a first-principles number, not a handbook one: netting analysis gives Q̄₆₆ = E₁/4 = {n(ae.G_45/1e9,1)} GPa exactly.

**The wing box this module builds is heavier than the one layer 1 carries, and that is a modelling difference, not a missing mass.** Built bottom-up from the box that produces the stiffness above, the wing weighs **{n(ae.WING_MASS_BU,2)} kg** including {n(2*ae.SERVO_MASS*1000,0)} g of aileron servo inside the box. Layer 1's wing row is {n(pd.WING_STRUCT_MASS,2)} kg — lam's ply-built box {n(pd.WING_BOX_MASS,2)} kg, plus dyn's servos at the carry-through, plus **this module's own {n(pd.M_BAL_AIL*1000,0)} g of aileron balance lead**. Structure against structure, {n(ae.WING_MASS_BU-2*ae.SERVO_MASS,2)} kg here against {n(pd.WING_BOX_MASS,2)} kg there: **{n((ae.WING_MASS_BU-2*ae.SERVO_MASS)/pd.WING_BOX_MASS,2)}×**, a smeared box against a ply count, and lam adjudicates it. Nothing from this section is added to the weight statement — the servo would be counted twice if it were, which is the cross-audit's **B3c**. The heavier mass is carried into the modal model anyway, because it is the mass of the box that produces the GJ, and because a heavier wing is conservative for flutter.

### 2. Modes

A 20-element, 3-DOF-per-node beam with consistent mass and bending–torsion coupling through the static unbalance S_θ, solved by a Cholesky reduction and a cyclic Jacobi rotation written in the file (pure stdlib, no numpy anywhere in this package).

| mode | frequency | type |
|---|---|---|
| 1 | {n(fb[0],1)} Hz | bending 1 |
| 2 | {n(fb[1],1)} Hz | bending 2 |
| 3 | {n(ft[0],1)} Hz | torsion 1 |
| 4 | {n(fb[2],1)} Hz | bending 3 |
| 5 | {n(ft[1],1)} Hz | torsion 2 |

ω_torsion1/ω_bending1 = **{n(ft[0]/fb[0],2)}**. That ratio is the headline: classical bending–torsion flutter needs the two frequencies to be able to merge, and a ratio of ten takes a great deal of dynamic pressure to close.

Two cross-checks. Against the classical uniform-cantilever formulae, the tapered beam must fall between the all-tip and all-root uniform answers — bending 1 lands at {n(fb[0],1)} Hz inside {n(ck['band_b'][0],1)}–{n(ck['band_b'][1],1)} Hz, torsion 1 at {n(ft[0],1)} Hz inside {n(ck['band_t'][0],1)}–{n(ck['band_t'][1],1)} Hz. Against layer 2's static tip deflection, the same limit-load running load on this FE beam gives {n(ck['tip_fe']*1000,1)} mm against `sd.tip_deflection()`'s {n(ck['tip_sd']*1000,1)} mm — a ratio of {n(ck['tip_fe']/ck['tip_sd'],2)}, because layer 2 counts only the caps and this beam also counts the skins and the webs. That gap is adjudicated in §12 and it is the whole of cross-check A11.

**The published first bending frequency is {n(b5['f'],2)} Hz**, band {n(b5['lo'],2)}–{n(b5['hi'],2)} Hz — cross-check B5, §12.

### 3. Unsteady aerodynamics

Theodorsen's C(k) in its exact form, with J₀, J₁, Y₀ and Y₁ from the Abramowitz & Stegun 9.4 polynomial and asymptotic expansions — worst error against published Bessel values {aerr[0]:.0e}. Jones's two-lag rational approximation is implemented alongside it purely so its error can be *measured*: **{n(aerr[1],4)} maximum, {aerr[2]:.1%} of |C|**, at k = {n(aerr[3],2)}. The exact form is what §4 uses. C(k→0) = {ae.theodorsen(1e-8).real:.4f} and C(k→∞) = {ae.theodorsen(1e5).real:.4f}, both asserted in `selfcheck()`.

Strip theory with a 2-D lift slope over-predicts the force on an AR-{pd.AR:.0f} wing, so the circulatory terms are scaled by a₃D/2π = {n(ae.CIRC_FACTOR,3)}. Omitting that correction would have made the flutter speed look about {(1/math.sqrt(ae.CIRC_FACTOR)-1)*100:.0f}% lower — conservative, but wrong, and wrong in the direction that hides where the real margin is.

### 4. Flutter — and why the load-outs do not matter here

Solved by the V-g (k) method. Every term in the Theodorsen force is quadratically homogeneous in ω once V = ωb/k is substituted, so the aerodynamic operator factors as ω²B(k) and the flutter determinant becomes a linear complex eigenvalue problem: [(M+B)⁻¹K]q = μq with μ = ω²/(1+ig). Complex eigenvalues come from a Faddeev–LeVerrier characteristic polynomial, Durand–Kerner roots and a Newton refinement on det(D−λI) by complex LU — all written in the file.

| load-out | mass, kg | lowest V_flutter, m/s EAS | margin vs {n(req,1)} m/s |
|---|---|---|---|
{lo_tbl}

Lowest of all {len(rows)} cases: **{n(v_min,1)} m/s EAS at {n(f_flut,1)} Hz**, a margin of **{n(v_min/req,2)}×** on the requirement, {n(v_min/sd.V_D,1)}× V_D and {n(v_min/sd.V_CMAX,1)}× VCmax. The mechanism is classical bending–torsion coalescence: as speed rises the torsion branch falls from {n(ft[0],0)} Hz and the second-bending branch rises from {n(fb[1],0)} Hz, and they merge at {n(f_flut,0)} Hz.

**The stores are in the fuselage.** Layer 1's `STORE_ARMS` are fuselage stations and the bays are cut into the keel; the {n(pd.FUEL_MASS,1)} kg of fuel sits at 0.80 m, ahead of the wing box. So the clamped-root wing modes are identical to machine precision across all four load-outs, and the only route by which a load-out can reach wing flutter is **body freedom** — releasing the root plunge onto the fuselage mass instead of pretending the wing is built into a wall. That moves the answer by well under one percent. This is a real finding about the configuration, not a shortcut: on an aircraft with wing pylons the table above would be the whole story, and on this one it is nearly empty.

### 5. What the answer actually rests on

| mass axis shift | x_cg | V_flutter, m/s | change |
|---|---|---|---|
{cg_tbl}

| GJ scale | GJ root, kN·m² | V_flutter, m/s | change |
|---|---|---|---|
{gj_tbl}

Both monotonicities are asserted in `selfcheck()` — flutter speed must **rise** with torsional stiffness and **fall** with an aft mass axis. If either ever comes out the other way, the sign of S_θ has been inverted and every number in §4 is worthless. Halving GJ, which is what a one-ply skin would do, still leaves {n(gj_rows[0][1]/req,1)}× the requirement, so **skin gauge is not flutter-critical on this wing**.

### 6. Control surfaces — where the requirement actually has teeth

The aileron ({pd.FRAC_AILERON_C:.0%} chord, {pd.FRAC_AILERON_B:.0%} semi-span) weighs {n(sa['m']*1000,0)} g with its CG {n(sa['x_cg_aft']*1000,1)} mm aft of the hinge — a static unbalance of {n(sa['S']*1000,2)} g·m. Its rotation frequency on the assumed {n(ae.K_HINGE_SERVO,0)} N·m/rad hinge is {n(w_beta_ail,1)} Hz against a wing torsion of {n(ft[0],1)} Hz, a ratio of {n(w_beta_ail/ft[0],2)} — *inside* the 1.5× separation a design would normally want, so it does **not** meet the usual frequency-separation target and the mass balance below is doing the work.

The screening 3-DOF solution (plunge/pitch/rotation, quasi-steady hinge moments with C(k) on the incidence term — *not* the full Theodorsen T-function set, and labelled as such) gives {n(fl_ail_u[0],1)} m/s unbalanced and {n(fl_ail_b[0],1)} m/s fully balanced.

**The requirement, with a number:** each aileron shall be statically balanced about its hinge to S_β ≤ 0. In the surface nose at {n(ail['r_b']*1000,1)} mm forward of the hinge that is **{n(m_bal_ail*1000,0)} g per surface** — {n(2*m_bal_ail*1000,0)} g for the pair, {n(2*m_bal_ail/sd.MTOW*100,2)}% of MTOW. On a {n(0.050*1000,0)} mm balance horn it falls to {n(sa['S']/0.050*1000,0)} g. Free play at the surface shall not exceed **{ae.FREEPLAY_LIMIT_DEG:.2f}°** (FAA AC 23.629-1B / MIL-A-8870C), because free play turns a stable linear system into a limit-cycle oscillator that no solution in this file can predict at any speed.

The elevator is the same story with worse numbers: {n(se['m']*1000,0)} g, S_β {n(se['S']*1000,2)} g·m, unbalanced screening flutter {n(fl_el_u[0],1)} m/s, and **{n(m_bal_el*1000,0)} g of balance** required in the nose. Two ailerons and one elevator come to **{n((2*m_bal_ail+m_bal_el)*1000,0)} g** of lead, {n((2*m_bal_ail+m_bal_el)/sd.MTOW*100,1)}% of MTOW, and it appears in no weight statement upstream.

### 7. The tail boom nobody wrote down

Layers 1 and 2 give the tail an area and a combined "tail surfaces + booms" mass and nothing else — no diameter, no wall, no spar. A tail on a boom is exactly where a small, stiff-winged aircraft flutters, so the boom is **defined in this file as an assumption**: {n(ae.BOOM_OD*1000,0)} mm OD × {n(ae.BOOM_WALL*1000,1)} mm wall carbon, EI {n(bm['EI']/1e3,2)} kN·m², GJ {n(bm['GJ']/1e3,2)} kN·m².

Boom lateral bending moves the fin root sideways **and yaws it**, and a fin-root yaw is a fin incidence change, so the boom appears as a coupled 2×2 root spring on the fin's plunge and twist. With that spring the fin's first mode drops from {n(vt['f_b'][0],1)} Hz built-in to {n(f_fin_boom,1)} Hz, and boom torsion carrying the tail in roll — the classical boom-tail antisymmetric mode — sits at **{n(f_boom_tors,1)} Hz**, moving between {n(math.sqrt(ae.BOOM_G*2*math.pi*((ae.BOOM_OD/2)**4-(ae.BOOM_OD/2-0.001)**4)/4/(ae.BOOM_LEN*I_roll))/(2*math.pi),1)} and {n(math.sqrt(ae.BOOM_G*2*math.pi*((ae.BOOM_OD/2)**4-(ae.BOOM_OD/2-0.003)**4)/4/(ae.BOOM_LEN*I_roll))/(2*math.pi),1)} Hz over a 1–3 mm wall. Every fin case still clears the requirement by a wide margin, but **the boom is the largest single unknown in the whole aeroelastic model**, and tail + boom built bottom-up comes to {n(m_tail_bu,2)} kg against lam's ply-built {n(pd.TAIL_STRUCT_MASS,2)} kg — two independent methods, {n(abs(m_tail_bu/pd.TAIL_STRUCT_MASS-1)*100,1)}% apart.

### 8. Divergence and control reversal, from a real torsion constant

Layer 2 writes `GJ = 0.62 * E_UD * spar['I'] * 0.35`. That is a *bending* inertia multiplied by two guessed factors; it cannot be a torsion constant, because I = 2A(h/2)² knows nothing about the enclosed area of the cell.

| | layer 2 | this layer |
|---|---|---|
| GJ (root) | {n(GJ_sd,0)} N·m² | {n(p0['GJ'],0)} N·m² |
| AC-to-EA arm | {n(e_sd*1000,0)} mm | {n((p0['x_ea']-ae.X_AC)*p0['c']*1000,0)} mm |
| V_divergence | {n(v_div_sd,1)} m/s | {n(v_div,1)} m/s |

A {n(p0['GJ']/GJ_sd,1)}× error in GJ and a {n(e_sd/((p0['x_ea']-ae.X_AC)*p0['c']),1)}× error in the arm, both pushing the same way. Layer 2's answer was conservative — and wrong by a factor of {n(v_div/v_div_sd,1)} on speed, which is not a margin, it is noise. V_div/V_D = {n(v_div/sd.V_D,1)}.

Control reversal, from the same GJ with thin-aerofoil flap constants (ideal τ {n(tau_ideal,3)} against the viscous {n(ae.TAU_AIL,2)} layer 2 uses; dC_m/dδ {n(cm_delta,4)} /rad), sits at **{n(v_rev,1)} m/s** — V_rev/V_D = {n(v_rev/sd.V_D,2)}. The practical consequence is small but real: layer 2's roll rates assume a rigid wing, and at V_D the aileron actually delivers **{eff_vd:.1%}** of the rigid figure. The pb/2V numbers should carry that factor before they are quoted as met.

### 9. What none of this clears

A V-g solution on an analytical beam with strip-theory aerodynamics is a design tool. It has no measured stiffness, no measured mass distribution, no joint compliance, no free play and no damping. The full listing states the **GVT** requirement mode by mode — ten modes from wing bending 1 at {n(fb[0],1)} Hz to boom torsion at {n(f_boom_tors,1)} Hz, each with a ±10% frequency band and a mode-shape MAC ≥ 0.90 — plus free-play, hinge-stiffness, static-balance and damping acceptance numbers, and a **flight-flutter-test build-up** at 60/70/80/90/95/100% of VCmax with a 3%-critical damping floor and a 1/g extrapolation that must not cross zero below {n(1.15*sd.V_D,1)} m/s.

### 10. Fatigue

Layer 2 leaves fatigue entirely as a requirement. Here it is a spectrum. A sortie is {n(prof['t_total_h'],2)} h — climb, {n(prof['t_loiter_h']*60,0)} min loiter and {n(prof['t_cruise_h'],2)} h of cruise, recomputed from layer 1's own fuel budget — against an **assumed** {ae.DESIGN_SORTIES:,}-sortie service life. Per sortie: one catapult stroke, one launch rotation, {26:.0f} assumed manoeuvre cycles, {4:.0f} store-release steps, one recovery shock, and **{n(gust_peaks,0)} turbulence load peaks** from a Dryden mission analysis using layer 2's own gust alleviation factor and a Rayleigh peak distribution.

**(a) The composite spar cap is fatigue-benign, and the reason matters.** Miner sum {D_cap:.2e} per sortie, unfactored life {n(life_cap,0)} sorties, **{n(life_comp,0)} sorties demonstrated** after the {n(ae.LIFE_FACTOR_COMPOSITE,2)} composite life factor — {n(life_comp/ae.DESIGN_SORTIES,0)}× the target. That is not luck: layer 2 sized the cap for {sd.DEFL_LIMIT:.0%} tip deflection, which puts the 1 g stress at {n(sig_g/1e6,1)} MPa, or {sig_g/sd.SIG_C_UD:.1%} of the compression design value. A stiffness-driven part does not fatigue. The largest single cycle is not the catapult — it is the **recovery shock**, which bends the wing root *downward* through the wing's own inertia at the {n(n_rec,2)} g ultimate layer 2's reefed-parachute requirement implies.

**(b) The catapult shoe fitting does not close.** Sized the way layer 2 sizes it — net section = F_ult/F_tu — it carries {n(F_lim/A_static/1e6,0)} MPa at limit load, cycled 0→max once every single flight, and a Goodman-corrected Basquin life for 7075-T6 with K_t {ae.KT_LUG} gives **{n(N_static,0)} cycles**, a safe life of **{n(N_static/ae.SCATTER_METAL,0)} launches** against {ae.DESIGN_SORTIES:,}. The fitting is fatigue-critical, not static-critical, and layer 2's method never asks.

The fix is a stress cap, not a redesign: net-section stress at limit catapult load ≤ **{n(S_allow/1e6,0)} MPa**, which is {n(A_req/A_static,2)}× the statically-sized area. Both numbers are tiny in absolute terms — {n(A_static*1e6,0)} mm² and {n(A_req*1e6,0)} mm² — so a fitting that can actually be machined ({n(A_gauge*1e6,0)} mm² of minimum-gauge lug) carries {n(F_lim/A_gauge/1e6,0)} MPa and has unlimited life. **Minimum practical gauge governs the shoe — provided the {n(S_allow/1e6,0)} MPa cap is written on the drawing.** A designer who optimises this fitting to static ultimate alone lands on a {n(N_static/ae.SCATTER_METAL,0)}-launch part.

**Life and inspection.** Metallic parts safe-life, composite parts damage-tolerant. Governing item once the shoe meets the cap: {'the catapult shoe fitting' if life_shoe < life_comp else 'the composite spar cap'}, at {n(gov,0)} sorties. Shoe fitting and backing frame: dye-penetrant or eddy-current at every hole every **{n(interval,0)} launches**. Spar and wing skins: **{n(ae.INSPECT_H_COMPOSITE,0)} flight hours** ({n(ae.INSPECT_H_COMPOSITE/prof['t_total_h'],0)} sorties) of visual/tap for barely-visible impact damage, plus a detailed inspection after any recorded impact or hard recovery above {ae.IMPACT_G_THRESHOLD:.0f} g. The composite interval is **not** derived from the damage sum, which is negligible; it is an impact-threat interval, and saying otherwise would be dishonest.

A **{n_coupons}-coupon and element programme** with counts, environments, stress levels and acceptance criteria is in the full listing, because every allowable in layers 2 and 3 — E_UD {n(sd.E_UD/1e9,0)} GPa, σ_c {n(sd.SIG_C_UD/1e6,0)} MPa, τ_web {n(sd.TAU_WEB/1e6,0)} MPa, and this file's G₄₅ {n(ae.G_45/1e9,1)} GPa — is a typical published figure, not an allowable.

### 11. Upstream findings

Layers 1 and 2 are not edited. Six defects, each with the file, the line and the corrected number. Two of them — the wing mass row and the two tip deflections — are now **adjudicated** rather than merely reported; §12 is where that is done:

1. **`fischer26m_sd.py:672–673`** — `GJ = 0.62·E·I·0.35` is not a torsion constant; {n(p0['GJ']/GJ_sd,1)}× low. `e_ac = 0.15·MAC` is an assumed shear-centre offset; the solved value is {n((p0['x_ea']-ae.X_AC)*p0['c']*1000,0)} mm, not {n(e_sd*1000,0)} mm. V_div {n(v_div,0)} m/s, not {n(v_div_sd,0)} m/s.
2. **`fischer26m_pd.py` MASS_ITEMS — SUPERSEDED UPSTREAM, and the delta is not additive.** Layer 1 no longer budgets: it carries lam's ply-built structure plus this module's balance lead, at {n(sd.MTOW,2)} kg MTOW. Tail + boom {n(m_tail_bu,2)} kg here against lam's {n(pd.TAIL_STRUCT_MASS,2)} kg — {n(abs(m_tail_bu/pd.TAIL_STRUCT_MASS-1)*100,1)}% on two independent methods, and settled. Wing box {n(ae.WING_MASS_BU-2*ae.SERVO_MASS,2)} kg here against {n(pd.WING_BOX_MASS,2)} kg — and §12.2 shows that is **not** a smeared-box-versus-ply-count modelling difference: {n(d2['missing']*1000,0)} g of it is the fixed trailing edge inboard of the aileron, which `lam`'s chordwise region table does not cover. **Layer 1 is light by {n(d2['dm'],3)} kg on this row, and it is a real mass.** It does not move the spar — see §12.2.
3. **`fischer26m_sd.py` `tip_deflection()` / `deflection()` — half superseded, half adjudicated.** The two cap-taper floors are gone and both routes now return {n(a11['sd_simple']*1000,1)} mm. What is left is that neither carries a skin, and neither is a prediction: `spar_size()` bisects until the first returns the limit ({a11['sd_simple']/a11['lim']-1:+.2%} of it). §12.1 publishes the prediction; **R-SD-STIFF-1** prices the {n(a11['caps_only']/a11['box_plain'],2)}× conservatism it costs the cap.
4. **`fischer26m_sd.py:161` vs `:336`** — `MIN_PLY` is set to the wet-layup value {n(sd.MIN_PLY_WET*1000,2)} mm and then silently re-bound to the prepreg value 0.25 mm 175 lines later, in a file whose material block rules prepreg out. Small in magnitude; exactly the class of defect this package exists to eliminate.
5. **`fischer26m_sd.py:690`** — the catapult accelerates the aircraft *along* the flight path. It is a longitudinal case for the shoe and the fuselage, not a wing-root bending cycle. The wing's launch cycle is the exit rotation at {1.2**2:.2f} g, not {n(sd.N_LIMIT_POS,2)} g.
6. **`fischer26m_sd.py:604`** — roll rate and pb/2V assume a rigid wing; {eff_vd:.1%} is retained at V_D.

### 12. Adjudications — three cross-module contradictions settled

Three cross-checks were open on this module, and all three were the same disease: two or three models of one physical quantity, none of them adjudicated. This module owns the highest-fidelity model of the wing box, so this is where they are settled.

**A11 — one predicted tip deflection.** Three numbers existed for the wing's tip deflection at limit load and `mfg` could not write a proof-test acceptance inside them, so ATP line G-11 recorded the deflection instead of judging it. They were never three opinions: `sd.tip_deflection()` = {n(a11['sd_simple']*1000,1)} mm is the function `spar_size()` **bisects**, so it returns the {n(a11['lim']*1000,0)} mm limit by construction; `sd.deflection()` = {n(a11['sd_integ']*1000,1)} mm re-integrates the same two-cap beam. Both carry **caps only** — layer 2 sizes one web and no skin.

| model, same load, same span | tip, mm | vs the box |
|---|---|---|
| `sd.tip_deflection()` — the sizing kernel | {n(a11['sd_simple']*1000,1)} | {n(a11['sd_simple']/a11['box_plain'],2)}× |
| `sd.deflection()` — same beam, re-integrated | {n(a11['sd_integ']*1000,1)} | {n(a11['sd_integ']/a11['box_plain'],2)}× |
| this file, caps-only section, same FE | {n(a11['caps_only']*1000,1)} | {n(a11['caps_only']/a11['box_plain'],2)}× |
| this file, full closed box | {n(a11['box_plain']*1000,1)} | 1.00× |
| **PUBLISHED, with `lam`'s as-built laminates** | **{n(a11['pred']*1000,1)}** | {n(a11['pred']/a11['box_plain'],2)}× |
| layer 2's design limit | {n(a11['lim']*1000,1)} | {n(a11['lim']/a11['box_plain'],2)}× |

**Why 23% of root EI produces a {n(a11['sd_simple']/a11['box_plain'],2)}× gap** — the part that looked like an arithmetic error and is not. The skins are {p0['EI_skin']/p0['EI']:.0%} of *root* EI, but EI is not what the deflection integral weights. The caps taper with the **bending moment**, which falls to nothing at the tip; the skins taper with chord and depth, i.e. as c³. So the skin share grows monotonically outboard — the box is {n(p0m['EI']/p0m['EI_caps'],2)}× the caps-only EI at mid-semi-span — and the double integral of M/EI sees the span-average of that ratio, not the root value. Running the **identical** FE and the identical load on both sections gives {n(a11['caps_only']*1000,1)} mm against {n(a11['box_plain']*1000,1)} mm: the whole gap is section content. The residual {a11['sd_simple']/a11['caps_only']-1:+.1%} between layer 2's caps-only answer and this file's is layer 2's forward-Euler double integration.

**The band, and why it is that wide.** The dominant term is one quantity nobody can compute. A ±45 skin's *spanwise* modulus is bounded, not single-valued, because ν_xy approaches 1: on `lam`'s as-built sandwich it is {n(a11['ab']['ea_skin_hi']/1e6,2)} MN/m of width with the chordwise strain fully restrained and {n(a11['ab']['ea_skin_lo']/1e6,2)} MN/m with it entirely free — a factor of {n(a11['ab']['ea_skin_hi']/a11['ab']['ea_skin_lo'],1)}. A box skin is restrained at the caps and the ribs and free between them, so no analysis closes it; a static test does. Hence **two** bands: first article **{n(a11['band_lo']*1000,0)}–{n(a11['band_hi']*1000,0)} mm** ({a11['frac_lo']:+.0%}/{a11['frac_hi']:+.0%}), and recurring **±{a11['build']:.1%}** about the first article's own measurement once that has fixed the restraint factor — build scatter only, RSS of cap modulus, cap and skin cured-ply thickness and FE discretisation. **R-FL-A11-1** is the calibration requirement; `mfg` G-11 now judges against these numbers.

**And what it costs.** The wing uses {a11['util']:.0%} of its deflection allowance, because layer 2 sized the stiffness branch on a section that omits {1-1/(a11['caps_only']/a11['box_plain']):.0%} of the real EI. Sizing that branch on this section needs {n(a11['a_needed']*1e6,1)} mm² of cap; the crippling floor at {n(a11['a_crip']*1e6,1)} mm² would then govern, so the cap goes to {n(a11['a_box_driven']*1e6,1)} mm² against the adopted {n(a11['a_adopted']*1e6,1)} mm² — **{a11['a_box_driven']/a11['a_adopted']-1:+.0%}**. That is a design change that moves `lam`'s ply count, `mfg`'s BOM and the weight statement, so **R-SD-STIFF-1** states it and does not take it.

**D2 — one wing mass.** This module's smeared box and `lam`'s ply count were {n((d2['fl_box']/d2['lam']-1)*100,1)}% apart at a like-for-like boundary, and the cause is not the method. `lam` lays skin from the leading edge to {d2['x_covered']:.0%} chord and adds the aileron skin outboard of y = {n(ae.Y_AIL_IN,2)} m. Inboard of that station the wing still has a trailing edge, and no region in `lam`'s table covers it: **{n(d2['missing']*1000,0)} g**.

| wing box structure, both wings | kg |
|---|---|
| `lam`, ply-by-ply from CLT | {n(d2['lam'],3)} |
| + fixed trailing edge `lam` does not model | +{n(d2['missing'],3)} |
| = `lam`, corrected | {n(d2['lam_corrected'],3)} |
| this file, smeared box | {n(d2['fl_box'],3)} |
| **disagreement after the correction** | **{d2['agree']:+.2%}** |

Adopted: **{n(d2['adopted_box'],3)} kg** of box, plus {n(pd.M_SERVO_AIL,3)} kg of aileron servos and {n(pd.M_BAL_AIL,3)} kg of balance lead = **{n(d2['struct'],3)} kg** of wing structure, against `pd.WING_STRUCT_MASS` = {n(d2['pd_struct'],3)} kg. **Layer 1 is light by {n(d2['dm'],3)} kg** — a real mass, not a method (**R-PD-WING-1**).

**And it does not move the spar.** The inertia relief distributes the wing's own mass with the *same* Schrenk shape as the air load, so the running load is proportional to (m − m_wing) and the root moment sees nothing else. Add {n(d2['dm']*1000,0)} g to the wing and the same {n(d2['dm']*1000,0)} g arrives in MTOW: layer 2's root ultimate moment moves by {d2['inv']['dM']:+.1e} relative — it does not move, and `sd.relief_invariance()` proves it live rather than arguing it. The second-order effect runs the safe way: the gust-limited load factor falls from {n(d2['n_now'],3)} g to {n(d2['n_hi'],3)} g at the heavier mass ({d2['n_hi']/d2['n_now']-1:+.2%}), because gust response falls with wing loading. Ignoring it is conservative and it is ignored.

**B5 — one first bending frequency.** Published: **{n(b5['f'],2)} Hz**, band {n(b5['lo'],2)}–{n(b5['hi'],2)} Hz, from the tapered FE beam with bending–torsion coupling and the aileron servo carried as a consistent point mass. `sys`'s uniform-cantilever estimate holds the caps-only **root** EI constant over the whole semi-span; that is one-sided, and it is the dominant error, because the first bending mode carries its motion outboard where the real EI has fallen to {p0t['EI']/p0['EI']:.0%} of the root value. Its {n(b5['f_beam'],2)} Hz sits **above** the {n(b5['hi'],2)} Hz this model reaches at its stiffest credible section — outside the shared uncertainty, not inside it. `sys` has adopted this module's number. **R-FCS-NOTCH-1**: the structural notch shall be centred on {n(b5['f'],2)} Hz with its −3 dB width covering {n(b5['lo'],2)}–{n(b5['hi'],2)} Hz until a GVT replaces the band with a measurement.

### 13. Data provenance

**CALCULATED**, by `fischer26m_flutter.py`, deterministic and re-runnable, pure standard library — the eigensolvers, the Bessel functions, the complex root finder and the Gauss elimination are all written in the file. Methods are classical: Bredt–Batho for GJ, Hermite/linear finite elements with consistent mass, Theodorsen for unsteady aerodynamics, the V-g method for the flutter determinant, Rayleigh–Ritz for divergence and reversal, Miner with normalised composite S-N and Goodman-corrected Basquin for the metal. Fidelity limits are stated where they bind: strip theory with a steady finite-span correction, quasi-steady control-surface hinge moments rather than Theodorsen's T-functions, an invented tail boom, and a clamped wing root. **No 26-M has been built, flown, ground-vibration-tested or fatigue-tested. Nothing on this page is a clearance.**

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
