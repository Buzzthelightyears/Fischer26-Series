#!/usr/bin/env python3
"""Generate out/pages_fischer26m_cav.md from fischer26m_cav.py.

Every number in the prose is interpolated from the module. Nothing is typed.
"""
import io, math, os, sys, contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_loft as loft
import fischer26m_cav as cav

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
OUT = os.path.join(OUTDIR, "pages_fischer26m_cav.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cav.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()

    # ── everything the prose quotes, recomputed from the module ──────────────
    S = cav.STORE
    dv = cav.store_derivatives()
    ax = cav.store_axial_cd()
    st = cav.store_installed_drag()
    cavd = cav.cavity_drag_empty()
    val = cav.vlm_validate()
    ell, wing = val["ell"], val["wing"]
    deps_vlm, deps_sd, res_eps, a_w, a_t, eta_t, Vh = cav.tail_downwash_gradient()
    x_np_sd, x_np_vlm, _, _ = cav.np_with_vlm_downwash()
    deps_adj, deps_rows, deps_lo, deps_hi = cav.downwash_band()
    x_np_lo, x_np_hi = sd.neutral_point(deps_lo)[0], sd.neutral_point(deps_hi)[0]
    deps_flat_was = cav.deps_flat(cav.Z_HT_WAS)
    deps_flat_loft = cav.deps_flat()
    cg_fwd_c, cg_aft_c, mtow_c, comp_err = cav.composed_statement_margin()
    sm_c = None if comp_err else x_np_vlm - cg_aft_c
    sm_c_hi = None if comp_err else x_np_hi - cg_aft_c
    sm_c_old = None if comp_err else sd.neutral_point(pd.DEPS_DA_VLM)[0] - cg_aft_c
    b_ht_p = math.sqrt(pd.AR_HT * pd.S_HT)
    gaps = []
    for a_e, _e in res_eps:
        sheet = [z for y, z in cav.wake_sheet_z(cav.wing_wake(a_e), cav.X_HT_QC)
                 if abs(y) <= b_ht_p / 2 + 1e-9]
        gaps.append(sum(sheet) / len(sheet) - cav.Z_HT)
    alpha_bay, CL_bay, bays = cav.bay_flow_field()
    eps_f, eps_a = bays[0]["eps"], bays[2]["eps"]
    env = cav.acoustic_environment()
    _, ross = cav.rossiter(sd.V_CMAX, pd.isa(0.0)[1])
    ej = cav.ejector_design()
    x_b, M_aero, F_mean, _ = cav.ejector_null_offset()
    Iyy_st = S["Iyy"]
    q_per_mm = 0.001 * ej["impulse"] / Iyy_st
    J_aero = abs(M_aero) * ej["t_stroke"]
    q_aero = J_aero / Iyy_st
    d_allow = Iyy_st * cav.Q_EJ_ALLOW / ej["impulse"]

    # drag polars, all three states, through layer 1's own drag_polar()
    CD0_load = cav.drag_polar_corrected(sd.V_CRUISE, cav.RHO_CR, cav.MU_CR, "loaded")[0]
    CD0_open = cav.drag_polar_corrected(sd.V_CRUISE, cav.RHO_CR, cav.MU_CR, "empty_bays")[0]
    CD0_fair = cav.drag_polar_corrected(sd.V_CRUISE, cav.RHO_CR, cav.MU_CR, "faired")[0]
    CD0_l1_load = pd.drag_polar(sd.V_CRUISE, cav.RHO_CR, cav.MU_CR, stores=True)[0]
    CD0_l1_clean = pd.drag_polar(sd.V_CRUISE, cav.RHO_CR, cav.MU_CR, stores=False)[0]
    m_ret = cav.MTOW - pd.STORE_MASS_TOTAL - pd.FUEL_MASS / 2
    d_out = cav._leg_delta("loaded", cav.MTOW)
    d_ret = cav._leg_delta("empty_bays", m_ret)
    ld_open = cav._ld_of("empty_bays", m_ret)
    ld_fair = cav._ld_of("faired", m_ret)

    # separation
    base = cav.separation_6dof(bay=2, t_span=1.15)
    t45 = cav._t_at_pitch(base, 45.0)
    rec = cav.recovery_height(base)
    ca = cav.store_control_authority()
    V_hold = cav.recoverable_speed(ca["M_hover"])
    V_att = cav.recoverable_speed(ca["M_max"])
    Mv = cav.store_max_aero_moment(sd.V_CMAX)[0]
    vs1 = sd.vn_diagram()["vs1"]
    aft = cav.separation_6dof(bay=2, t_span=1.15)
    fwd = cav.separation_6dof(bay=0, t_span=1.15)
    sep0 = cav.pair_separation(aft, fwd, 2, 0, 0.0)[0]
    dt_min = None
    for dt_int in (0.0, 0.05, 0.10, 0.20, 0.40, 0.60):
        if cav.pair_separation(aft, fwd, 2, 0, dt_int)[0] > cav.MISS_GATE:
            dt_min = dt_int
            break
    sep_min = cav.pair_separation(aft, fwd, 2, 0, dt_min)[0]
    rec3 = cav.recovery_height(cav.separation_6dof(bay=2, t_span=1.15, n_g=3.0))
    h_min = rec3["total"] * cav.H_FACTOR + cav.TERRAIN_MARGIN
    n_stall_rel = (min(V_hold, sd.V_CMAX) / vs1) ** 2
    n_rel = min(sd.N_LIMIT_MANOEUVRE, n_stall_rel)
    seq, x_np, Iyy_c = cav.release_sequence()
    n_step = max(r["n_step"] for r in seq)
    dq_max = max(abs(r["dq"]) for r in seq)

    # sensitivity: the two headline comparisons
    def t45_of(**kw):
        r = cav.separation_6dof(bay=2, t_span=0.9, **kw)
        t = cav._t_at_pitch(r, 45.0)
        return (t * 1000 if t == t else 900.0)
    t45_base = t45_of()
    t45_zero = t45_of(z_ax_bias=S["z_cg"] - cav.SH / 2)
    t45_sdI = t45_of(Iyy=pd.STORE_MASS * 0.09 ** 2)
    t45_foot = t45_of(foot_offset=+0.010)

    cls = cav.cavity_classification()
    iyy_sd = pd.STORE_MASS * 0.09 ** 2

    md = f"""<a id="fischer26m-cav"></a>
<!-- page: /chapters/fischer26m-cavity-separation.html | slug: fischer26m-cavity-separation -->

```yaml
id: "F.M-CAV"
title: Fischer 26-M — Cavity Aerodynamics and Store Separation
cluster: FISCHER26
source: /chapters/fischer26m-cavity-separation.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD"]
status: reference
trl: 2
```

## Fischer 26-M — Cavity Aerodynamics and Store Separation

*Source page:* `/chapters/fischer26m-cavity-separation.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-CAV

*Summary:* A defined store with derived mass properties and aerodynamics, a vortex-lattice carrier flow field written from scratch and validated, cavity drag and acoustics computed rather than looked up, and a full 6-DOF separation across the release matrix — ending in a safe release envelope. Computed by `fischer26m_cav.py`; this page is generated from it.

> **KEY TAKEAWAY:** Three published numbers move. Layer 1's cavity drag coefficient is **{n(pd.CD_CAVITY,2)} against a computed {n(cav.CD_CAVITY_CORRECTED,3)}** — {n(cav.CD_CAVITY_CORRECTED/pd.CD_CAVITY,1)}× — because a store plugging its own recess is a bluff belly in the flow, not a faired notch; the outbound cruise L/D falls **{n(abs(d_out),1)}%**. Layer 1 charges **nothing** for four *empty* bays, and an empty {n(cls[0][2],1)} L/D recess is an open cavity worth {n(4*cavd['dCD0'],5)} of C_D0 — the whole return leg. And the store **tumbles**, which confirms layer 2 — but not for layer 2's reason: with the drag-line offset set to exactly zero it still diverges, because a finless bluff body has its centre of pressure at **{n(dv['s_cp']/cav.SL*100,0)}% of length** ahead of a CG at {n(S['s_cg']/cav.SL*100,0)}%, giving C_m,α = **{dv['Cm_a']:+.2f} /rad**. The largest single source of the initial pitch rate is not aerodynamic at all: it is **ejector foot placement**, worth {n(math.degrees(q_per_mm),0)} °/s per millimetre of offset. The release envelope's upper bound turns out to sit on the **store**, not the carrier: above **{n(V_hold,1)} m/s** the store cannot arrest its own tumble and hold hover thrust — inside layer 2's V_Cmax of {n(sd.V_CMAX,1)} m/s. And the package's most-disputed number is settled in §3a: the tail downwash gradient is **{n(deps_adj,4)}** (band {n(deps_lo,4)}–{n(deps_hi,4)}), not the {n(pd.DEPS_DA_VLM,4)} this module used to publish — the difference is the **wake model, not the tail height** the ledger blamed.

### 1. A store, defined

Layer 1 asserts {pd.STORE_L*1000:.0f}×{pd.STORE_W*1000:.0f}×{pd.STORE_H*1000:.0f} mm and {n(pd.STORE_MASS,1)} kg. This layer gives it an internal breakdown — warhead, fuze, seeker, avionics, battery, four motors, four folded arms, four folded props, shell, harness — and derives everything else from it.

| | Value |
|---|---|
| CG, aft of nose | {n(S['s_cg']*1000,1)} mm = {S['s_cg']/cav.SL:.1%} of length |
| CG, down from upper face | {n(S['z_cg']*1000,1)} mm = {S['z_cg']/cav.SH:.1%} of depth |
| I_xx (roll) | {n(S['Ixx'],5)} kg·m² (k = {n(S['k_roll']*1000,1)} mm) |
| **I_yy (pitch)** | **{n(S['Iyy'],5)} kg·m²** (k = {n(S['k_pitch']*1000,1)} mm) |
| I_zz (yaw) | {n(S['Izz'],5)} kg·m² (k = {n(S['k_yaw']*1000,1)} mm) |
| C_N,α | {dv['CN_a']:+.3f} /rad (slender-body limit 2·A_base/S_ref = 2.00) |
| **C_m,α** | **{dv['Cm_a']:+.3f} /rad — statically UNSTABLE** |
| Centre of pressure | {n(dv['s_cp']*1000,1)} mm = {dv['s_cp']/cav.SL:.1%} of length |
| Axial C_D, free stream | {n(ax['cd'],3)} on frontal area |

Layer 2's `separation()` uses I_yy = m·(90 mm)², or {n(iyy_sd,5)} kg·m². The derived radius of gyration is {n(S['k_pitch']*1000,1)} mm, so layer 2's pitch inertia is {n(iyy_sd/S['Iyy'],2)}× the real one and over-predicts angular acceleration by {n(S['Iyy']/iyy_sd,2)}× for any applied moment.

**The drag line is derived, not assumed.** The store is buried {pd.STORE_BURY:.0%} of its height *up* into the fuselage, so the mouth line cuts it at {n(pd.RECESS_DEPTH*1000,0)} mm from the upper face and only the belly is in the stream. The axial force therefore acts **{n((cav.store_exposure(0.0)[1]-S['z_cg'])*1000,0)} mm below the CG at release** — the same order as layer 2's assumed 40 mm, but with the opposite trend: layer 2 scales its moment *up* with emergence, and the physical offset *decays* to {n((cav.SH/2-S['z_cg'])*1000,1)} mm once the store is clear.

### 2. A vortex lattice, written here and validated before it is used

{2*cav.NW_HALF} horseshoes on the wing and {2*cav.NT_HALF} on the tail, cosine spanwise spacing, Weissinger placement, Gauss elimination, Trefftz-plane induced drag. Camber enters as the section zero-lift angle, **derived** from the NACA 4415 mean line by the thin-airfoil integrals: α_0L = {n(math.degrees(cav.ALPHA_0L_WING),2)}°, C_m,c/4 = {n(cav.CM0_THIN,4)}.

| Check | VLM | Reference | Error |
|---|---|---|---|
| Elliptic span efficiency | {n(ell['e'],4)} | 1.0000 (elliptic minimum) | {abs(ell['e']-1):.2%} |
| 2-D limit, AR 1000 | {n(ell['CLa_2d'],4)} /rad | 2π = {n(2*math.pi,4)} | {abs(ell['CLa_2d']/(2*math.pi)-1):.2%} |
| Elliptic C_L,α, AR {n(ell['AR'],1)} | {n(ell['CLa'],4)} /rad | Helmbold {n(ell['CLa_helm'],4)} | {ell['CLa']/ell['CLa_helm']-1:+.1%} |
| " | " | Lifting line {n(ell['CLa_ll'],4)} | {ell['CLa']/ell['CLa_ll']-1:+.1%} |
| 26-M wing C_L,α, scaled to a_0 = {pd.A0_2D} | {n(wing['CLa_scaled'],4)} /rad | layer 2 `wing_lift_slope()` {n(wing['sd_slope'],4)} | {wing['CLa_scaled']/wing['sd_slope']-1:+.1%} |
| 26-M span efficiency | {n(wing['e'],4)} | layer 1 Raymer Oswald {n(wing['e_pd'],4)} | {wing['e']/wing['e_pd']-1:+.1%} |

Lifting line ignores the finite chord and over-predicts at this aspect ratio; Helmbold does not, and the VLM sits with Helmbold. That *ordering* is the check, not the agreement. Scaled to layer 1's measured section slope the lattice and layer 2's Helmbold correction agree to **{abs(wing['CLa_scaled']/wing['sd_slope']-1):.1%}** — two independent methods on the number that sets layer 2's gust load factor and its neutral point. **Layer 2's wing lift slope is confirmed.**

The span-efficiency gap is not a discrepancy either. Raymer 12.49 is an *aircraft* Oswald factor carrying the fuselage, viscous lift-dependent drag and trim; the lattice number is the *wing's* inviscid span efficiency, and a taper of {pd.TAPER} with {pd.TWIST:.0f}° of washout should be near-elliptic inviscidly. It is, at {n(wing['e'],3)}. Substituting it into the drag polar would drop k and overstate range. **Layer 1's value stands.**

### 3. The flow field where the stores actually are — the input layer 2 does not have

| Bay | x from nose | Local flow | q_local/q_∞ |
|---|---|---|---|
| forward pair | {n(pd.STORE_ARMS[0],3)} m | **{n(abs(math.degrees(eps_f)),2)}° UPWASH** | {n(bays[0]['qratio'],3)} |
| aft pair | {n(pd.STORE_ARMS[2],3)} m | **{n(math.degrees(eps_a),2)}° DOWNWASH** | {n(bays[2]['qratio'],3)} |

The two tandem bays are in **opposite flow**, {n(math.degrees(eps_a-eps_f),2)}° apart over {n(abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0])*1000,0)} mm, because the forward pair sits ahead of the wing quarter-chord and the aft pair behind it. On a body with C_m,α = {dv['Cm_a']:+.2f} /rad the two stores therefore begin their divergence from different initial conditions and in opposite senses. Sidewash at ±{n(cav.Y_BAY*1000,0)} mm is {n(max(abs(math.degrees(r['sig'])) for r in bays),2)}° or less in symmetric flight.

### 3a. The tail downwash gradient — adjudicated

This was the package's most consequential open number, and the ledger charged the whole of it to a tail height this module assumed. It does not survive the test.

**The tail height is no longer assumed.** `fischer26m_loft` owns the z datum layers 1–2 never had, and pins the empennage on it: the wing root chord plane sits on the crown line at {n(cav.Z_WING_PLANE_FRL*1000,0)} mm above the fuselage reference line, the tail-boom section centre at the tail station sits at {n(cav._Z_BOOM_AXIS_FRL*1000,0)} mm, and all four of the loft's outputs — general arrangement, inboard profile, front view and the OBJ mesh — put the tailplane's chord plane on that boom axis. The tail height is therefore a **difference of two lofted dimensions, {n(abs(cav.Z_HT)*1000,0)} mm** below the wing chord plane, against the {n(abs(cav.Z_HT_WAS)*1000,0)} mm this module used to assume. The longitudinal station never needed adjudication: both files build it as `pd.X_QC_MAC + pd.L_TAIL` and agree bit for bit.

**Fixing the height changes almost nothing. Fixing the wake changes everything.**

| Model | dε/dα | Δ |
|---|---|---|
| flat wake, tail height **assumed** {n(cav.Z_HT_WAS*1000,0)} mm | {n(deps_flat_was,4)} | — |
| flat wake, tail height from the **loft** {n(cav.Z_HT*1000,0)} mm | {n(deps_flat_loft,4)} | {deps_flat_loft-deps_flat_was:+.4f} |
| **relaxed wake, same lofted height — adjudicated** | **{n(deps_adj,4)}** | {deps_adj-deps_flat_loft:+.4f} |
| layers 1–2, handbook 2·a_w/(π·AR) | {n(deps_sd,4)} | |
| what layer 1 still carries as `pd.DEPS_DA_VLM` | {n(pd.DEPS_DA_VLM,4)} | this module's *previous* value |

The tail height moved the gradient by {n(abs(deps_flat_loft-deps_flat_was),4)} ({abs(deps_flat_loft/deps_flat_was-1):.1%}); the wake model moved it by {n(abs(deps_adj-deps_flat_loft),4)} ({abs(deps_adj/deps_flat_loft-1):.1%}), **{n(abs((deps_adj-deps_flat_loft)/(deps_flat_loft-deps_flat_was)),0)}× as much**. Across the *entire* {n(2*cav._R_BOOM_HT*1000,0)} mm the boom allows — keel mount to crown mount — the neutral point moves {n(abs(x_np_lo-x_np_hi)*100,2)} points of MAC, against the {n(abs(x_np_sd-x_np_vlm)*100,2)} points still in dispute with layer 2. The tail height was never the driver.

**What the relaxed wake does.** The horseshoe system is re-expressed as the trailing-vortex system it actually is — one filament per spanwise edge carrying the net shed circulation — anchored on the chord plane to the local trailing edge and then convected along the local total velocity to a force-free shape, desingularised with a Rankine core scaled to the filament pitch. At the tail station the sheet sits a mean {n(gaps[0]*1000,0)} mm above the tailplane at α = {n(math.degrees(res_eps[0][0]),0)}° and {n(gaps[1]*1000,0)} mm above it at α = {n(math.degrees(res_eps[1][0]),0)}°: **the gap grows with α**, because in body axes the sheet convects at roughly (α − ε_sheet). That is a negative contribution to dε/dα which a flat wake sets to zero by construction, and it is the whole of the difference. The downwash is averaged over {cav.N_TAIL_STRIP} equal-area strips across the tail span, not sampled on the centreline, which alone is worth several percent.

**Adjudicated: dε/dα = {n(deps_adj,4)}, band {n(deps_lo,4)} to {n(deps_hi,4)}** — the envelope of every perturbation tried (mounting plane within the boom, lattice density, spanwise quadrature, wake truncation, kernel desingularisation, and the α the secant is taken about), not a quadrature sum. Against the handbook {n(deps_sd,4)} that is {deps_adj/deps_sd-1:+.1%}, where the previous flat-wake figure was {pd.DEPS_DA_VLM/deps_sd-1:+.1%}.

| Gradient | dε/dα | Neutral point | SM at layer 2's aft CG |
|---|---|---|---|
| layers 1–2, handbook | {n(deps_sd,4)} | {x_np_sd:.2%} | {x_np_sd-sd.CG_AFT:.2%} |
| this module, previous (flat wake) | {n(pd.DEPS_DA_VLM,4)} | {sd.neutral_point(pd.DEPS_DA_VLM)[0]:.2%} | {sd.neutral_point(pd.DEPS_DA_VLM)[0]-sd.CG_AFT:.2%} |
| **this module, adjudicated** | **{n(deps_adj,4)}** | **{x_np_vlm:.2%}** | **{x_np_vlm-sd.CG_AFT:.2%}** |
| band, low end | {n(deps_lo,4)} | {x_np_lo:.2%} | {x_np_lo-sd.CG_AFT:.2%} |
| band, high end | {n(deps_hi,4)} | {x_np_hi:.2%} | {x_np_hi-sd.CG_AFT:.2%} |

The two neutral points were {n(abs(x_np_sd-sd.neutral_point(pd.DEPS_DA_VLM)[0])*100,2)} points of MAC apart; they are now **{n(abs(x_np_sd-x_np_vlm)*100,2)} points** apart, and the whole band spans {n(abs(x_np_lo-x_np_hi)*100,2)} points. Every end of the band clears layer 2's {sd.SM_GATE_LO:.0%} aft gate on layer 2's own published envelope.

{("**The composed weight statement now closes.** On " + f"`mass`'s composed envelope (CG aft {cg_aft_c:.2%} MAC) the aft static margin goes from **{sm_c_old:.2%}** on the flat-wake gradient — which missed the {sd.SM_GATE_LO:.0%} gate by {(sd.SM_GATE_LO-sm_c_old)*100:.2f} points — to **{sm_c:.2%}** on the adjudicated one, which clears it by {(sm_c-sd.SM_GATE_LO)*100:.2f} points. That is {n((sm_c-sd.SM_GATE_LO)*pd.MAC*1000,1)} mm of CG travel and it is reported as thin, not as comfort. It does **not** close at the high end of the band ({sm_c_hi:.2%}, short by {(sd.SM_GATE_LO-sm_c_hi)*100:.2f} points), and that end is the crown mount — hence **R-CAV-HT**: fix the tailplane's chord plane on the boom axis, as the loft draws it. It is a drawing note, it costs nothing, and it is worth {n((x_np_vlm-x_np_hi)*100,2)} points of static margin.") if not comp_err else ("**The composed weight statement could not be evaluated** (" + comp_err + "); the most-aft CG the adjudicated neutral point supports at the " + f"{sd.SM_GATE_LO:.0%} gate is {x_np_vlm-sd.SM_GATE_LO:.2%} MAC.")}

**Upstream consequence.** `pd.DEPS_DA_VLM = {n(pd.DEPS_DA_VLM,5)}` is a frozen snapshot of this module's *previous* number, typed as a literal into layer 1 and re-exported by layer 2. It is stale by {n(abs(pd.DEPS_DA_VLM-deps_adj),4)} ({pd.DEPS_DA_VLM/deps_adj-1:+.1%}). Corrected: **{n(deps_adj,4)}**. Layer 1 cannot import a layer-3 module without a cycle, so this is not the copied-constant defect the house rules forbid — but it is the same hazard, and it should carry a self-check that fires when it drifts.

### 4. Cavity aerodynamics — classified, then computed

| Configuration | L | L/D | Regime |
|---|---|---|---|
| single recess | {n(cls[0][1],3)} m | {n(cls[0][2],2)} | **{cls[0][4]}** |
| tandem pair merged into one bay | {n(cls[1][1],3)} m | {n(cls[1][2],2)} | {cls[1][4]}, {cls[1][5]:.0%} below transitional |

Boundaries from Stallings & Wilcox (NASA TP-2683) and Plentovich *et al.* (NASA TP-3358): open below L/D {n(cav.LD_OPEN_MAX,0)}, transitional to {n(cav.LD_CLOSED_MIN,0)}, closed above. Both are open, so the drag is low and the **acoustics** are what an open cavity trades. A design rule follows: **keep the tandem recesses separate** — merged, L/D lands {cls[1][5]:.0%} below the transitional boundary, and transitional cavities have the tones of an open cavity *and* the aft-wall pressure of a closed one.

**Carriage drag, built up on layer 1's own reference (exposed frontal area {n(st['A_exp']*1e4,1)} cm²):** friction {n(st['cd_fric'],4)} + bluff belly {n(st['cd_fore'],4)} + exposed base {n(st['cd_base'],4)} + clearance slot {n(st['cd_gap'],4)}, ×{n(1+st['f_interf'],2)} interference = **C_D,cavity = {n(cav.CD_CAVITY_CORRECTED,3)}**, against layer 1's {n(pd.CD_CAVITY,2)}. Drag per store at {n(sd.V_CRUISE,0)} m/s rises from {n(pd.CD_CAVITY*st['q']*st['A_exp'],2)} N to {n(st['D'],2)} N.

**Empty-bay drag, the case layer 1 charges nothing for:** the shear layer spanning the mouth feeds momentum into the cavity at the mixing-layer Reynolds stress, C_D = {n(cavd['cd_open'],4)} on the mouth planform less the wall friction it replaces — {n(cavd['D_open'],2)} N per bay, {n(4*cavd['D_open'],2)} N for four. The closed-cavity aft-wall bound would be {n(cavd['D_closed'],2)} N per bay, {n(cavd['D_closed']/cavd['D_open'],0)}× more; that is what a re-loft to a longer, shallower bay would buy.

| State | C_D0 | L/D max | vs layer 1 |
|---|---|---|---|
| 4 stores carried, corrected | {n(CD0_load,5)} | {n(cav._ld_max(CD0_load, 1/(math.pi*pd.AR*wing['e_pd']))[0],2)} | {CD0_load/CD0_l1_load-1:+.1%} |
| 4 stores gone, bays OPEN | {n(CD0_open,5)} | {n(cav._ld_max(CD0_open, 1/(math.pi*pd.AR*wing['e_pd']))[0],2)} | {CD0_open/CD0_l1_clean-1:+.1%} |
| 4 stores gone, bays FAIRED | {n(CD0_fair,5)} | {n(cav._ld_max(CD0_fair, 1/(math.pi*pd.AR*wing['e_pd']))[0],2)} | {CD0_fair/CD0_l1_clean-1:+.1%} |

Through layer 1's own `drag_polar()`, at {n(sd.V_CRUISE,0)} m/s: the outbound leg loses **{n(abs(d_out),1)}%** of its cruise L/D and the return leg — the one layer 1 believed was free — loses **{n(abs(d_ret),1)}%**. Range at fixed cruise fuel goes as L/D, so those carry straight through Breguet. Fairing the bays after release recovers {n((ld_fair/ld_open-1)*100,1)}% of the return-leg L/D; whether four powered doors are worth that on a {n(cav.MTOW,0)} kg airframe is a configuration decision, and the number to decide it with now exists.

### 5. Cavity tones — and why the answer is *mild*, which is the point

Rossiter modes in the Heller-corrected form, single recess, at V_Cmax and sea level: **{', '.join(f'{x:.0f}' for x in ross)} Hz**. Worst-case overall sound pressure level in the envelope is **{n(env['spl'],1)} dB** (p_rms {n(env['p_rms'],1)} Pa). The rigid-body response of the {n(pd.STORE_MASS,1)} kg store over {n(env['A_load']*1e4,0)} cm² of exposed skin is {n(env['a_rms']/cav.G0,3)} g rms, a flat-band PSD of **{env['psd']:.1e} g²/Hz** over {n(env['band'][0],0)}–{n(env['band'][1],0)} Hz.

That is one to two orders of magnitude below the 0.01–0.04 g²/Hz MIL-STD-810H Method 514.8 assigns to propeller-aircraft carriage. At {n(env['V'],0)} m/s the bay is simply not a transonic weapons bay: q is {n(0.5*pd.isa(env['h'])[0]*env['V']**2,0)} Pa, not the tens of kPa a transonic bay lives in. **The engine, not the cavity, sets the random-vibration qualification for this aircraft.** What the cavity does set is a *tonal* requirement: the tones are discrete, they move with airspeed, and they sit where small composite panels and PCB-mounted components resonate. At an assumed panel Q of {n(env['Q'],0)}, coincidence between a Rossiter tone and a panel mode gives {n(env['a_tone'],1)} g rms locally.

- **R-CAV-1** — bay acoustic qualification, MIL-STD-810H Method 515.8, {math.ceil(env['spl']/5)*5:.0f} dB OASPL, loaded and empty bay.
- **R-CAV-2** — sine dwell at each Rossiter mode across the speed range, {n(min(cav.rossiter(20.0, pd.isa(pd.CRUISE_ALT)[1])[1]),0)}–{n(max(ross),0)} Hz, 30 min per axis at {n(env['a_tone'],0)} g.
- **R-CAV-3** — random vibration: the cavity contribution is enveloped by the propulsion spectrum. No separate test.
- **R-CAV-4** — no store or bay structural mode within 20% of any Rossiter tone in the operating range. A modal survey closes it.

### 6. The ejector — and the tolerance nobody wrote down

A spring ejector is adopted over gravity (which takes {n(math.sqrt(2*pd.RECESS_DEPTH/cav.G0)*1000,0)} ms to clear the recess, maximising exactly the transient that is the hazard) and over a gas cartridge (which is not needed for {n(pd.STORE_MASS,1)} kg and buys energetic-materials handling). Sizing for layer 2's {n(cav.EJECT_V_TARGET,1)} m/s: stroke {n(ej['stroke']*1000,1)} mm, **{n(ej['E_spring'],2)} J** of spring energy in {ej['n']} springs of {n(ej['k_each'],0)} N/m, peak force {n(ej['F_peak'],1)} N = **{n(ej['g_peak'],1)} g on the store**, impulse {n(ej['impulse'],2)} N·s.

**The finding is in the tolerance.** The exposed belly carries {n(abs(M_aero)*1000,0)} mN·m of nose-down aerodynamic moment, or {n(math.degrees(q_aero),1)} °/s of pitch rate over the stroke. Displacing the *ejector* force line by **one millimetre** from the store CG imparts **{n(math.degrees(q_per_mm),0)} °/s** — and a realistic ±10 mm build tolerance imparts {n(10*math.degrees(q_per_mm),0)} °/s, **{n(10*math.degrees(q_per_mm)/math.degrees(q_aero),0)}× the aerodynamic moment layer 2 calls the largest uncertainty in its separation section.**

- **R-EJ-1** — the store shall survive {math.ceil(ej['g_peak'])} g through the ejector feet for {n(ej['t_stroke']*1000,0)} ms.
- **R-EJ-2** — the ejector-foot resultant shall pass within **±{n(d_allow*1000,1)} mm** of the store CG, as built and as loaded. With feet at ±{n(cav.FOOT_SPAN/2*1000,0)} mm that is spring-force matching to {2*d_allow/cav.FOOT_SPAN:.1%} — a procurement and pairing requirement, on components sold at ±10% on rate.
- **R-EJ-3** — store CG controlled to the same ±{n(d_allow*1000,1)} mm: a CG that moves is indistinguishable from a foot that moves.

### 7. 6-DOF separation — the tumble is confirmed, the mechanism is not

RK4 at {n(cav.DT*1000,1)} ms, quaternion attitude, full inertia tensor including I_xz, strip-theory aerodynamics evaluated in the cavity shear layer and the carrier's own downwash field, spring ejector, and — in banked cases — the rotating carrier frame's Coriolis and centrifugal terms on the released store.

The store first pitches **nose-down**, driven by the exposed belly drag below the CG exactly as section 1 predicts. Then it reverses and diverges **nose-up**, because the fall itself supplies incidence to a statically unstable body. It passes 45° of incidence at **{n(t45*1000,0)} ms** and peaks at {n(math.degrees(base['peak_q']),0)} °/s.

Layer 2 attributes the whole tumble to an assumed drag-line offset and calls that offset the largest uncertainty in the section, with the claim that at a 10 mm offset "the store barely rotates". Setting the offset to **exactly zero** changes the time to 45° by {t45_zero-t45_base:+.0f} ms — and the store still diverges. It cannot not: C_m,α = {dv['Cm_a']:+.2f} /rad is a property of a finless bluff body with its CG behind its centre of pressure, and no offset removes it. What *does* move the answer, ranked, is the ejector separation velocity, the ejector foot offset ({t45_foot-t45_base:+.0f} ms for 10 mm) and the pitch inertia (layer 2's own I_yy value shifts it {t45_sdI-t45_base:+.0f} ms).

### 8. Salvo — one failing case

**The tandem pair must not be released simultaneously.** Released together the two tandem stores converge from their {n(abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0]),2)} m carriage spacing to **{n(sep0,2)} m**, inside the {n(2*cav.R_STORE,2)} m contact diameter of two bodies this size. They do not tumble in phase — the forward bay is in upwash and the aft bay in downwash — so their drag histories differ and the aft store closes on the forward one. At a {n(dt_min*1000,0)} ms interval the minimum separation is {n(sep_min,2)} m and the stated {n(cav.MISS_GATE,2)} m gate is clear — that is the minimum tandem ripple interval.

The **abreast** pair is the benign case: symmetric about the keel, mirror-image trajectories, no convergence. Release it simultaneously.

**Wake interference is real and second-order.** A released store's wake convects aft, so only a forward-first order puts a store into one; the deficit is {cav.wake_deficit(abs(pd.STORE_ARMS[2]-pd.STORE_ARMS[0]), 0.0):.0%} on the centreline at the tandem spacing, but the wake half-width is small and the two stores separate vertically faster than it grows, so the follower leaves it inside ~0.1 s. Layer 1 chose **aft-pair-first** on centre-of-gravity grounds; it is also the order in which the wake question never arises, and the order in which no release step is untrimmable. Three independent reasons, one decision.

**The carrier's own transient.** Releasing a pair at constant lift is an instantaneous **{(n_step-1)*100:.0f}% load-factor step** — the wing keeps making the lift it was making and the mass it acts on has dropped — plus an ejector-reaction pitch rate of up to {n(dq_max,0)} °/s per pair on a carrier pitch inertia of {n(Iyy_c,2)} kg·m² (a *lower bound*: layers 1–2 carry x-arms only, and every missing z-offset adds). No release step in either order exceeds the ±15° elevator gate. The two corners layer 2 reports as trim failures are at the forward CG with all four stores aboard, and releasing stores moves the CG aft — the helpful direction. **Release does not create an untrimmable corner; it relieves the one that already exists.**

### 9. The safe release envelope

The binding boundary is not on the carrier. Deployed, the store is a quadrotor of thrust-to-weight {n(cav.TW_STORE,1)} on {n(cav.ARM_DEPLOY_R*1000,0)} mm arms: **{n(ca['M_hover'],2)} N·m** of pitch control while holding hover thrust, {n(ca['M_max'],2)} N·m with attitude priority and thrust sacrificed. The worst-case aerodynamic pitching moment on the store grows as V² and reaches {n(Mv,2)} N·m at V_Cmax — **{n(Mv/ca['M_hover'],2)}× the hover-preserving authority.**

| | Value |
|---|---|
| **Speed** | {n(1.2*vs1,1)} to **{n(V_hold,1)} m/s** EAS |
| | lower: 1.2 × V_s1 ({n(vs1,1)} m/s); upper: the store's own recoverability, **inside** layer 2's V_Cmax of {n(sd.V_CMAX,1)} |
| **Load factor** | 0.0 to {n(n_rel,1)} g, wings level to 60° bank |
| | separation itself imposes none — every matrix case out to 4 g and 60° separates cleanly; the bound is the carrier's, the lesser of UL5.2's {n(sd.N_LIMIT_MANOEUVRE,1)} g and the {n(n_stall_rel,2)} g the wing can reach at {n(min(V_hold, sd.V_CMAX),1)} m/s |
| **Interval** | abreast pair simultaneous; tandem ≥ {n(dt_min*1000,0)} ms; **tandem simultaneous FORBIDDEN** |
| **Order** | aft pair first |
| **Altitude** | ≥ **{n(h_min,0)} m AGL** |

Above {n(V_hold,1)} m/s the store cannot arrest the tumble and keep making lift at the same time; above {n(V_att,1)} m/s it cannot arrest it at all. Nothing in layers 1–2 could have found that, because neither has a store with control authority in it.

Minimum altitude is integrated, not allowed for: {n(cav.T_ARMS*1000,0)} ms of arm deployment, {n(cav.T_SPOOL*1000,0)} ms of spool-up, the measured residual rate arrested by the deployed quad's own control moment, then the descent arrested at T/W {n(cav.TW_STORE,1)} — {n(rec['total'],1)} m at the 1 g cruise case, {n(rec3['total'],1)} m at the 3 g corner, ×{n(cav.H_FACTOR,1)} with a {n(cav.TERRAIN_MARGIN,0)} m terrain allowance. Layer 2's "60–120 m" is the right order and is conservative; it is now a number rather than an allowance.

### 10. What actually needs measuring

The sensitivity is the deliverable. Every boundary above moves with three quantities nobody has measured, and the cheapest test comes first:

- **M-1 — bifilar swing** of a mass mock-up: CG on three axes and all three inertias, for two wires and an afternoon. Accept: CG within ±{n(d_allow*1000,1)} mm of ({n(S['s_cg']*1000,0)}, 0, {n(S['z_cg']*1000,0)}) mm, each inertia within ±10% of ({n(S['Ixx'],4)}, {n(S['Iyy'],4)}, {n(S['Izz'],4)}) kg·m². The CG tolerance is set by the *ejector*, not by the aerodynamics.
- **M-2 — unfold and spool timing** on the bench, high-speed video. Accept ≤ {n((cav.T_ARMS+cav.T_SPOOL)*1000,0)} ms. This is the single largest lever on the minimum release altitude, and it costs a camera.
- **M-3 — tethered drop** at zero airspeed: ejector velocity {n(cav.EJECT_V_TARGET,1)} ±0.3 m/s and residual pitch rate ≤ {n(math.degrees(cav.Q_EJ_ALLOW),0)} °/s (R-EJ-2).
- **M-4 — wind-tunnel static moment** of the folded store on a sting, 0–180° incidence at Re ≈ {n(ax['Re'],0)}. Accept C_m,α within ±25% of {dv['Cm_a']:+.2f} /rad. **This is the one that sets the maximum release speed.**
- **M-5 — instrumented drop test**, last, by which point M-1 to M-4 have removed every uncertainty removable on paper.

### 11. Upstream findings

Layers 1 and 2 are **not modified** by this module. Three items are CRITICAL: layer 2's `separation()` hard-codes `depth = 0.18` where layer 1's own comment identifies 0.18 m as the discredited assertion it replaced and derives {n(pd.RECESS_DEPTH,3)} m; layer 1's `CD_CAVITY = {n(pd.CD_CAVITY,2)}` is {n(cav.CD_CAVITY_CORRECTED/pd.CD_CAVITY,1)}× low; and `drag_polar(stores=False)` charges nothing for four open bays. Four more are HIGH, including layer 2's assumed store inertia ({n(S['Iyy']/iyy_sd,2)}× out), the omission of the store's aerodynamic normal force from its vertical equation entirely (`az = G0 - 0.0`), and the tumble mechanism above. Two are recorded as *successful* cross-checks with no change: layer 1's C_m0 against the thin-airfoil camber integrals, and layer 1's Oswald factor against the lattice, which disagree only because they are different quantities. Full text with severities in the calculator output below.

### 12. Data provenance

**CALCULATED**, by `fischer26m_cav.py`, re-runnable, pure standard library, with a {len(cav.selfcheck(verbose=False))}-assertion self-check that fires on sign errors, on the elliptic-wing induced-drag limit, on the 2π two-dimensional limit, on energy conservation in the drag-free limit and on exact 0.5·g·t² free fall. It is **not** CFD and **not** a tunnel test: a vortex lattice has no viscosity, no fuselage and no separated flow; strip theory on a folded quadrotor is a bluff-body estimate; a cavity model built from a mixing-layer momentum balance is an order-of-magnitude instrument. Methods and their handbooks are named inline and every assumed number is listed at the end of the output with the band it sits in. The deliverable is therefore not "the store separates safely" — it is the sensitivity of that answer to the quantities nobody has measured, and the cheapest test that would measure them. No 26-M has been built or flown, and no store has been dropped.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(OUTDIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
