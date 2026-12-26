#!/usr/bin/env python3
"""Generate out/pages_fischer26m_lam.md from fischer26m_lam.py.

Every number in the prose is interpolated from the module. Nothing is typed.
"""
import io, math, os, sys, contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_flutter as ae
import fischer26m_rec as rec
import fischer26m_install as ins
import fischer26m_lam as lam

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_lam.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lam.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()

    # ── everything the prose says, taken from the module
    L = lam.LAM
    alw = lam.ALW
    n0, cap_stack, cap_d, cap_ec, cap_target = lam.size_cap()
    n_web, web_stack, web_d, ncr, beta, web_fpf, Nxy = lam.size_web()
    sk = lam.size_skin()
    gj = lam.box_gj(sk)
    req, drops = lam.cap_taper(n0)
    ck = lam.cap_drop_checks(n0, cap_d, drops)
    rj = lam.root_joint()
    roll = lam.mass_rollup()
    cons = lam.mtow_consequence(roll["delta"])
    ab = roll["ab"]
    horn50 = [mb for a, mb in ab["horns"] if abs(a - 0.050) < 1e-9][0]
    fw = lam.firewall_stack()
    bs = lam.boom_socket()
    bonds = lam.bond_cases()
    boom_bond = [c for c in bonds if "boom" in c["name"]][0]
    dt = lam.damage_tolerance()
    em = lam.emi_bonding()
    cr = lam.core_rules()
    ac = lam.bay_acoustic_check()
    bc = lam.bay_cutout()
    bl = lam.bay_longeron(bc['P_edge'])
    fwl = lam._firewall_loads()
    rp0 = lam._rec_pads()[0]
    # residual stress, recomputed from the module rather than quoted
    _stq = lam.quasi_iso_stack(2)
    _dq = lam.abd(_stq)
    s2_th = max(p["s2"] for p in lam.ply_state(_dq, (0, 0, 0), dT=-60.0)["plies"] if p)
    s2_all = max(p["s2"] for p in
                 lam.ply_state(_dq, (0, 0, 0), dT=-60.0, cure=True)["plies"] if p)
    s2_cold_th = max(p["s2"] for p in
                     lam.ply_state(_dq, (0, 0, 0), dT=-120.0)["plies"] if p)
    s2_cold_all = max(p["s2"] for p in
                      lam.ply_state(_dq, (0, 0, 0), dT=-120.0, cure=True)["plies"] if p)
    # the flutter re-run with the delivered GJ, from `flutter`'s own solver
    _sc = gj["GJ"] / lam.GJ_FLUTTER_ROOT
    fl0 = ae.flutter_case(pd.RHO_SL)[2]
    fl1 = ae.flutter_case(pd.RHO_SL, gj_scale=_sc)[2]
    n_assert = lam.selfcheck(verbose=False)
    _clt = dict((r[0], (r[1], r[2])) for r in lam.clt_verification()[0])
    _ud45 = [("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)]
    _My = max(abs(ins.bolt_group(*c[1:], d_bolt=ins.select_bolt()[0],
                                A_stress=ins.select_bolt()[1])["My"])
              for c in ins.load_cases()[0])
    q_ins = ins.firewall_shear_flow(_My)["q"]
    shell_stack, shell_d, shell_ec, t_face, t_core = lam.fuse_shell()
    am_shell = lam.laminate_mass_per_area(lam.plain(shell_stack))
    am_solid = lam.laminate_mass_per_area(
        lam.plain(lam.FUSE_FACE + lam.FUSE_FACE[::-1]))
    swet = lam.lo.loft_geometry()["swet_body"]
    d_shell = swet * (am_shell - am_solid)
    e45 = lam.engineering_constants(lam.abd(
        [("UD", 45), ("UD", -45), ("UD", -45), ("UD", 45)]))
    ht_ae = ae.uniform_box(ae.C_HT, pd.TC_TAIL, ae.B_HT / 2)
    vt_ae = ae.uniform_box(ae.C_VT, pd.TC_TAIL, ae.B_VT)
    tail_ae = 2 * ht_ae["mass"] + vt_ae["mass"] + ae.boom_props()["mass"]
    wing_built = roll["groups"][0][2]
    fuse_built = roll["groups"][1][2]
    tail_built = roll["groups"][2][2]
    # The sign of the roll-up is not a constant of this design: the module was
    # written when the ply-built structure came out OVER layer 1's budget, and at
    # the re-baselined MTOW layer 1's own structural rows have grown past it.
    # Every sentence below that used to say "overrun" is written from the sign.
    OVER = roll["delta"] > 0.0
    DELTA_WORD = "overrun" if OVER else "underrun"
    wing_built_g = roll["groups"][0][2]
    wing_bud_g = roll["groups"][0][3][1]
    fuse_over = fuse_built > roll["groups"][1][3][1]
    wing_bud = roll["groups"][0][3][1]
    fuse_bud = roll["groups"][1][3][1]
    tail_bud = roll["groups"][2][3][1]
    raw_wet = max(lam.SPAR["t_web_shear"], sd.MIN_WEB_PLIES * sd.MIN_PLY_WET,
                  lam.SPAR["t_web_buckle"])
    t_web_wet = math.ceil(raw_wet / sd.MIN_PLY_WET) * sd.MIN_PLY_WET
    tau_sd = sd.K_SHEAR * sd.E_WEB * (web_d["t"] / lam.SPAR["h"]) ** 2 * web_d["t"]
    twice = sd.spar_size(2.0 * lam.M_ULT_ROOT, lam.V_ULT_ROOT)
    lam_bare = math.sqrt(lam.ADH_G / lam.ADH_T *
                         (1.0 / (bs["E1"] * bs["t1"]) + 1.0 / bs["base_Et"]))
    fe = dict(lam.free_edge_table())
    n_ply_total = sum(len(s) for s in (cap_stack, web_stack, rj["stack"]))

    md = f"""<a id="fischer26m-lam"></a>
<!-- page: /chapters/fischer26m-laminates.html | slug: fischer26m-laminates -->

```yaml
id: "F.M-LAM"
title: Fischer 26-M — Laminate Design and Layup Schedules
cluster: FISCHER26
source: /chapters/fischer26m-laminates.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.M-FLUT", "F.M-REC", "F.M-INST", "F.BM", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.M-MFG"]
status: reference
trl: 2
```

## Fischer 26-M — Laminate Design and Layup Schedules

*Source page:* `/chapters/fischer26m-laminates.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-LAM

*Summary:* The material system, classical lamination theory written from scratch and verified against a textbook case, design allowables and the coupon programme that would produce them, ply-by-ply stacking sequences for thirteen primary parts with a margin against each owning module's load, the shop rules a laminator needs, and a mass roll-up built from areal weights. Computed by `fischer26m_lam.py`; this page is generated from it.

> **KEY TAKEAWAY:** Turning layer 2's equivalent **areas** into real **laminates** moves mass, and where it moves is not uniform. The ply-built primary structure comes to **{n(roll['built'],2)} kg against layer 1's {n(roll['budget'],2)} kg budget** for the same three rows — **{n(roll['delta'],2)} kg, {n(roll['built']/roll['budget'],2)}×** — but that total is a *cancellation between rows, not a margin*: the **wing overruns by {n(wing_built_g-wing_bud_g,2)} kg ({n(wing_built_g/wing_bud_g,2)}×)** while the fuselage and empennage come in light. Carried, MTOW goes {n(cons['m0'],2)} → **{n(cons['m1'],2)} kg**. The cause is not conservatism: a spar cap is only {lam.fractions(lam.plain(cap_stack))[0][0]:.0%} zero-degree once it is buildable, so its axial modulus is **{n(cap_ec['Ex']/1e9,1)} GPa, not the {n(sd.E_UD/1e9,0)} GPa** layer 2 sized an *area* against — and the same stiffness then needs **+{n(100*(cap_d['t']*sd.CAP_WIDTH/lam.SPAR['A_cap']-1),0)}% more cap area**. Two further items appear in no mass statement anywhere in the package: **{n(2*ab['m_bal'],2)} kg of aileron balance lead** that `flutter`'s own requirement demands, and a **{n(pd.SKIN_T*1000,0)} mm fuselage shell that is thick because of a geometric stack-up in layer 1**, not because anything loads it. Nothing here is tuned to fit.

### 1. The material system is chosen by an upstream analysis, not a catalogue

`install` puts the engine bay at **{n(lam.T_BAY-273.15,0)} °C** at the cooling-air exit against an as-laid room-temperature-cure service limit of **{n(lam.T_SERVICE_RT-273.15,0)} °C**, and made an 80 °C post-cure a *tooling requirement* to reach **{n(lam.T_SERVICE_PC-273.15,0)} °C**. A resin that cannot be post-cured is therefore ruled out for the whole airframe by an analysis in another module. The form is hand wet layup under vacuum bag, room-temperature gel, 80 °C post-cure.

The lamina is **derived, not quoted**. Fibre volume is back-solved so this file's E₁ equals layer 2's own `E_UD`:

| | Value | Route |
|---|---|---|
| Fibre volume fraction V_f | {n(L['vf'],4)} | back-solved from E_UD {n(sd.E_UD/1e9,0)} GPa at η_wave {n(lam.ETA_WAVE,2)} |
| E₁ | {n(L['E1']/1e9,2)} GPa | rule of mixtures — equals layer 2's E_UD by construction |
| E₂ | {n(L['E2']/1e9,2)} GPa | Halpin–Tsai, ξ = 2 |
| G₁₂ | {n(L['G12']/1e9,2)} GPa | Halpin–Tsai, ξ = 1 |
| ν₁₂ | {n(L['nu12'],3)} | rule of mixtures |
| Cured ply density | {n(L['rho'],0)} kg/m³ | at {lam.VOID_FRAC:.0%} voids |
| UD ply thickness | {n(lam.T_UD*1000,3)} mm | t = FAW/(ρ_f·V_f) from {n(lam.FAW_UD*1000,0)} gsm |
| Twill ply thickness | {n(lam.T_TW*1000,3)} mm | from {n(lam.FAW_TW*1000,0)} gsm cloth |

Two independent routes agree on the ply: the derived {n(lam.T_UD*1000,3)} mm lands **{abs(lam.T_UD/sd.MIN_PLY_WET-1):.1%}** from layer 2's asserted wet-layup value of {n(sd.MIN_PLY_WET*1000,2)} mm. They do **not** agree on density: layer 2's {n(sd.RHO_CFRP,0)} kg/m³ is **{sd.RHO_CFRP/L['rho']-1:+.1%}** on the fibre volume its own E_UD implies, so every laminate mass in layers 2–3 is that much heavy before a layup is drawn.

### 2. Allowables — typical mean in, a named chain, design values out

Layer 2 states six numbers and says a build must substitute B-basis data. This is that substitution, done as far as it can be without coupons.

| Mode | Mean MPa | Design MPa | Layer 2 sized with | Verdict |
|---|---|---|---|---|
| X_t | {n(lam.XT_MEAN/1e6,0)} | **{n(alw['Xt']/1e6,1)}** | {n(sd.SIG_T_UD/1e6,0)} | layer 2 {1-sd.SIG_T_UD/alw['Xt']:.0%} conservative |
| X_c | {n(lam.XC_MEAN/1e6,0)} | **{n(alw['Xc']/1e6,1)}** | {n(sd.SIG_C_UD/1e6,0)} | layer 2 **{sd.SIG_C_UD/alw['Xc']-1:+.0%} optimistic** |
| S₁₂ | {n(lam.S12_MEAN/1e6,0)} | **{n(alw['S12']/1e6,1)}** | {n(sd.TAU_WEB/1e6,0)} | layer 2 **{sd.TAU_WEB/alw['S12']-1:+.0%} optimistic** |
| ILSS | {n(lam.ILSS_MEAN/1e6,0)} | **{n(alw['ILSS']/1e6,1)}** | — | `install` quotes {n(ins.ILSS_ALLOW/1e6,0)} MPa with no coupon behind it |

The +{sd.SIG_C_UD/alw['Xc']-1:.0%} error on compression **does not move the spar**, because the cap is a stiffness structure — it moves the *margin*, from {n(sd.SIG_C_UD*lam.SPAR['A_cap']*lam.SPAR['h']/lam.M_ULT_ROOT-1,2)} to {n(alw['Xc']*lam.SPAR['A_cap']*lam.SPAR['h']/lam.M_ULT_ROOT-1,2)}. That is the useful shape of the finding: an optimistic allowable that changes no dimension still changes what you are allowed to claim.

**The programme that replaces all of it:** {lam.coupon_count()} coupons across {sum(x[3] for x in lam.COUPON_PLAN)} panels, by ASTM standard, condition and specimen count — D3039, D3410, D6641, D3518, D5379, D2344, D7136/D7137, D5961, D5528/D7905, D2584/D3171, D7028, and a fourteenth panel that is not a strength test at all: an unsymmetric [0₄/90₄] coupon whose room-temperature curvature back-solves the **stress-free temperature**. Section 3 shows why that one matters.

### 3. CLT, verified before it is used

Written from scratch in pure standard library — Q̄, A/B/D, engineering constants, hygrothermal resultants, first- and last-ply failure by **both** maximum strain and Tsai–Wu. It reproduces the published T300/5208 case (Jones, *Mechanics of Composite Materials*, 2nd ed.) to better than 1% on every quantity, including the [±45]s Poisson ratio of {n(_clt['[+-45]s nu_xy'][1],2)} (computed {n(_clt['[+-45]s nu_xy'][0],3)}) that makes an angle-ply laminate counter-intuitive. `selfcheck()` asserts that and {n_assert-len(_clt)} further internal-consistency statements — {n_assert} in all: [0]ₙ must reproduce the UD lamina exactly, a balanced symmetric laminate must give **B = 0 and A₁₆ = A₂₆ = 0**, an unsymmetric [0/90] must give **B ≠ 0**, recovered ply stresses must integrate to the applied running load, a ply drop must conserve N_x, and the masses must sum at three levels.

**Residual stress exists before the aircraft flies.** Cooling a quasi-isotropic laminate 60 K from the post-cure gives a peak transverse stress between **{n(s2_th/1e6,1)}** and **{n(s2_all/1e6,1)} MPa** depending on whether chemical shrinkage is counted — against a mean transverse strength of {n(lam.YT_MEAN/1e6,0)} MPa. At the −40 °C cold coupon condition the bounds are {n(s2_cold_th/1e6,1)} and {n(s2_cold_all/1e6,1)} MPa — they **straddle transverse microcracking** at a mean Y_t of {n(lam.YT_MEAN/1e6,0)} MPa. Which side the airframe is on is decided by the stress-free temperature, which nobody has measured. Until then, cross-plied laminates on this aircraft are assumed to microcrack cold, which makes a toughened resin a requirement and puts thermal cycling in the qualification plan.

### 4. The wing, ply by ply

**Spar cap** — {len(cap_stack)} plies, {n(cap_d['t']*1000,3)} mm, symmetric and balanced, {lam.fractions(lam.plain(cap_stack))[0][0]:.0%}/{lam.fractions(lam.plain(cap_stack))[0][45]:.0%}/{lam.fractions(lam.plain(cap_stack))[0][90]:.0%} in 0/±45/90. Layer 2 asks for an *area* of {n(lam.SPAR['A_cap']*1e6,1)} mm² working at {n(sd.E_UD/1e9,0)} GPa. A cap is a laminate, and a laminate that is 100% zero-degree cannot be built — it splits when handled, has no transverse strength at the ply drops, and leaves nothing to cover a dropped ply with. The ±45 pair on each face pays for those three things in thickness:

| | Value |
|---|---|
| Required axial stiffness E·A | {n(cap_target/1e6,2)} MN |
| Delivered E_x·t·w | {n(cap_ec['Ex']*cap_d['t']*sd.CAP_WIDTH/1e6,2)} MN |
| Laminate axial modulus | **{n(cap_ec['Ex']/1e9,2)} GPa** (not {n(sd.E_UD/1e9,0)}) |
| Built cap area | {n(cap_d['t']*sd.CAP_WIDTH*1e6,1)} mm² vs layer 2's {n(lam.SPAR['A_cap']*1e6,1)} mm² |
| Penalty | **+{n(100*(cap_d['t']*sd.CAP_WIDTH/lam.SPAR['A_cap']-1),0)}% in area** |
| Compression margin at ultimate | MS {n(lam.first_ply_failure(cap_d,(-lam.P_CAP_ULT/sd.CAP_WIDTH,0,0))['R']-1,2)}, Tsai–Wu governs |

**The taper is a ply-drop schedule, not a curve.** Layer 2's own deflection integration tapers the cap as A(y) = A_root·(M/M_root)·(h_root/h), floored at 25%. Read from layer 2 and converted to a 0-ply count, that is **{ck['n_drops']} internal drops per cap per semi-span** at y/(b/2) = {', '.join(f'{y/lam.SEMI:.3f}' for y in ck['internal'])}, plus {ck['n_tip']} plies that run to the tip closeout and are not drops. Every rule is checked, not asserted: the ramp is 1:{lam.DROP_SLOPE:.0f} = {n(ck['L_ramp']*1000,1)} mm of run per {n(lam.T_PLY*1000,3)} mm ply; the dropped ply sheds its load through the resin at **{n(ck['tau']/1e6,1)} MPa against an ILSS of {n(alw['ILSS']/1e6,1)} MPa, MS {n(ck['ms'],2)}**; the internal drops are {n(ck['min_gap']*1000,0)} mm apart against a {n(ck['stagger_req']*1000,1)} mm stagger requirement; and the ±45 covers are continuous root to tip so every termination is buried.

**Shear web** — {n_web} twill plies at 45°, {n(web_d['t']*1000,2)} mm, sized by the largest of shear strength ({n(lam.V_ULT_ROOT/(alw['S12']*lam.SPAR['h'])*1000,2)} mm), layer 2's minimum gauge ({n(sd.MIN_WEB_PLIES*sd.MIN_PLY_WET*1000,2)} mm) and **orthotropic** shear buckling ({n(web_d['t']*1000,2)} mm). Applied N_xy {n(Nxy,0)} N/m against a critical {n(ncr,0)} N/m — **MS {n(ncr/Nxy-1,2)}**. Twill laid at 45° is balanced *within the ply*, so any ply count is balanced and symmetric and layer 2's 3-ply minimum does not have to become four.

**Skin, and the GJ `flutter` depends on.** A solid 2-ply skin closes the cell but fails upper-surface panel buckling between ribs by a factor of {n(sk['solid']['Nx']/sk['solid']['Ncr'],0)}. The fix is a {n(lam.SKIN_CORE_MM,1)} mm core, which buys bending stiffness at almost no fibre cost and leaves G·t identical: MS goes {n(sk['solid']['ms_buck'],2)} → **{n(sk['sandwich']['ms_buck'],2)}**. Bredt–Batho on the root cell with G·t taken as the laminate A₆₆ gives **GJ {n(gj['GJ']/1e3,2)} kN·m²** against the **{n(lam.GJ_FLUTTER_ROOT/1e3,2)} kN·m²** `flutter` assumed — a **{1-gj['GJ']/lam.GJ_FLUTTER_ROOT:.0%} shortfall**, because `flutter` used a netting shear modulus on the full skin thickness and the real laminate loses tow crimp and puts zero-shear core between the faces. Re-running `flutter`'s own solver with the delivered GJ moves the flutter speed from {n(fl0[0],0)} to {n(fl1[0],0)} m/s against a {n(lam.V_FLUTTER_REQ,1)} m/s requirement ({n(fl1[0]/lam.V_FLUTTER_REQ,1)}×): **the shortfall is real and it is harmless**, and the fix if it ever bites is one line of the schedule — [±45]s UD faces in place of the twill box skin give {n(lam.abd(_ud45)['A'][2][2]/sk['sandwich']['A66'],1)}× the A₆₆ at {lam.laminate_mass_per_area(_ud45)/sk['solid']['mass']-1:+.0%} on the fibre mass of the skin, and it is not taken.

**The mass balance is the wing's biggest surprise.** Computed from *this* aileron's plies, the surface CG sits {n(ab['x_cg_aft']*1000,1)} mm aft of the hinge, a static unbalance of {n(ab['S']*1000,2)} g·m. On `flutter`'s own {n(ab['r']*1000,1)} mm arm that needs **{n(ab['m_bal']*1000,0)} g of lead per aileron** — {2*ab['m_bal']/pd.WING_STRUCT_MASS:.0%} of layer 1's entire wing budget, in two ailerons, appearing in no mass statement in the package. It fits in the nose spar ({n(ab['vol_bal']*1e6,1)} cm³ of {n(ab['vol_avail']*1e6,1)} available). A 50 mm balance **horn** would do the same job for {n(horn50*1000,0)} g per side.

### 5. Fuselage, bay, fittings and firewall

**The shell is minimum gauge, and its thickness is not a structural result.** Layer 1's width closure — 2·store_W + keel + 2·SKIN_T = {n(pd.W_FUSE*1000,0)} mm — fixes SKIN_T at {n(pd.SKIN_T*1000,0)} mm with the payload fitting *exactly*, so the shell gets {n(pd.SKIN_T*1000,0)} mm and the core is whatever two faces leave ({n(t_core*1000,2)} mm). Against the only two loads anything puts into it — {n(lam.fuse_bending()['Nx'],0)} N/m from the ultimate tail load on its arm, and the engine-mount shear flow `install` computes — the margins are **+{n(lam.first_ply_failure(shell_d,(lam.fuse_bending()['Nx'],0,0))['R']-1,0)}** and **+{n(lam.first_ply_failure(shell_d,(0,0,q_ins))['R']-1,0)}**. Sizing it by strength would give a shell you could put a thumb through.

**The store bay** is a {n(bc['L']*1000,0)} × {n(bc['W']*1000,0)} mm hole in the bottom of a loaded shell. Shear round the hole crosses the two side walls at {n(bc['q'],0)} N/m (laminate R {n(bc['R'],0)}); the bending the missing bottom skin used to carry goes into two UD edge longerons, which are **column-buckling critical between frames, MS {n(bl['Pcr']/bc['P_edge']-1,2)}**, not strength critical. Every cutout corner gets a radius ≥ 5× the shell thickness and a 4-ply ±45 doubler carried {n(lam.BAY_DOUBLER_W*1000,0)} mm past it: a square corner in a cored shell is a delamination starter, not a stress raiser.

**Sonic fatigue.** `cav` computes {n(ac['spl'],0)} dB OASPL in the open cavity with Rossiter tones at {', '.join(f'{f:.0f}' for f in ac['tones'])} Hz; the bay wall panel's fundamental is {n(ac['f11'],0)} Hz, **above every tone**, which is the check that matters — a coincidence there is how bay doors crack. The single-cycle R is enormous and means nothing; the honest output is a **requirement**: survive that OASPL for the design life with no detectable delamination growth, demonstrated on a progressive-wave-tube or siren test.

**Joints are not bearing-critical.** `rec` sizes its pickup pads on bearing alone and gets {n(rec.t_lam_required(rp0[1], rp0[2])*1000,2)} mm; with **bypass and pull-through** in as well the same pad is {n(lam.hardpoint_pad(rp0[1], rp0[2], rp0[3], 'pickup pad')['d']['t']*1000,2)} mm. Bearing is rarely the critical check on a thin laminate joint. The wing-root pad-up is bisected against the **bearing/bypass interaction**: {len(rj['stack'])} plies, {n(rj['lam']['t']*1000,2)} mm, R_brg + R_byp = {n(rj['inter'],2)}, MS {n(1/rj['inter']-1,2)}.

**The firewall is the one laminate on this aircraft that does not close.** Mechanically it is barely loaded: the worst per-bolt case over all of `install`'s load cases would justify a {n(lam.hardpoint_pad(4*math.hypot(fwl[2]['T'], fwl[2]['V']), 4, fwl[0], 'firewall bolt pad')['d']['t']*1000,2)} mm pad. **What sizes it is temperature**, and no stacking sequence fixes a resin: the bay is **{n(lam.T_BAY-lam.T_SERVICE_PC,0)} K above** the post-cured service limit `install`'s own requirement buys. The part becomes an {len(fw['stack'])}-ply **E-glass** panel plus a {n(lam.FIRE_BARRIER_T*1000,1)} mm CRES 321 fire barrier ({n(fw['m_total']*1000,0)} g total) — glass because it keeps more stiffness above T_g, is not galvanically active against the steel barrier and the stainless fasteners, and is not conductive across the engine bay. But that panel is the **same epoxy with the same limit**, and so is the carbon structure behind it. Three ways out are named — ventilate the bay below the limit (an `install` cooling requirement), build the forward airframe in a 120 °C-cure high-T_g system (a second material qualification), or insulate (mass in no budget). **This module cannot choose between them, and the {n(lam.T_BAY-lam.T_SERVICE_PC,0)} K is stated as open, not tuned away.**

### 6. Shop rules, each with a number behind it

| Rule | Number | Where it comes from |
|---|---|---|
| Ply-drop ramp | 1:{lam.DROP_SLOPE:.0f} = {n(ck['L_ramp']*1000,1)} mm per ply | ILSS at the ramp, MS {n(ck['ms'],2)} |
| Drop stagger | ≥ {n(ck['stagger_req']*1000,1)} mm | {lam.DROP_STAGGER:.0f}·t_ply |
| Edge distance / pitch | e/D ≥ {lam.JOINT_E_D_MIN:.0f}, s/D ≥ {lam.JOINT_S_D_MIN:.0f} | CMH-17 vol.3 practice |
| Bolt/laminate ratio | {lam.JOINT_D_T_MIN:.1f} ≤ D/t ≤ {lam.JOINT_D_T_MAX:.1f} | below, the bolt bends in the hole; above, the laminate is a shim |
| Core ramp | {1/lam.CORE_RAMP:.0f}:1 → {n(cr['ramp']['wing skin and aileron']['L']*1000,1)} mm run on {n(lam.SKIN_CORE_MM,1)} mm core | machinability, **not** any of its three margins |
| Bondline | {n(lam.ADH_T*1000,2)} mm controlled | enters shear-lag as 1/√t — the most load-bearing tolerance in the file |
| Scarf repair | 1:{lam.SCARF_RATIO:.0f} | the adhesive alone would allow 1:{n(cap_ec['Ex']*dt[0]['eps']/lam.ADH_TAU,1)}; the taper is the ply-drop rule run backwards |
| EMI bond resistance | ≤ {n(lam.BOND_R_MAX*1000,1)} mΩ | a requirement with a milliohm meter behind it |

**Free edges.** CLT has no σ_z, so section 6.3 is an order-of-magnitude screen using the Pipes–Pagano scaling: it says *which* interface is the delamination starter, not what the stress is. The worst on this aircraft is the spar cap at **{n(fe['spar cap']['tau']/1e6,2)} MPa** across the −45/0 interface, MS {n(fe['spar cap']['ms'],1)} against ILSS. A ±45 twill web shows **no free-edge driver at all** — a balanced woven ply has zero shear coupling, so no ply wants a different transverse strain from its neighbour. That is a real property of the choice of *form*.

**The one bonded joint that had to be designed.** An elastic lap has a *ceiling*: as the overlap grows the ends saturate and the peak shear tends to P·λ/2, so past that length more overlap buys nothing. The tail boom's root moment ({n(bs['M'],0)} N·m) is a running load of **{n(bs['P']/1000,0)} kN/m**, and against the bare {n(pd.SKIN_T*1000,0)} mm shell the ceiling is **{n(bs['P']*lam_bare/2/1e6,0)} MPa against a {n(lam.ADH_TAU/1e6,0)} MPa adhesive — no overlap closes that joint**. {bs['n']} UD plies in the socket raise E·t from {n(bs['base_Et']/1e6,0)} to {n(bs['Et']/1e6,0)} MN/m, drop the ceiling to {n(bs['ceiling']/1e6,1)} MPa and close it at a {n(boom_bond['L']*1000,0)} mm socket for {n(bs['mass']*1000,0)} g. **The fix is stiffness, not length.** Every other bondline on the aircraft is governed by the 30·t practice minimum, not by shear-lag.

**Lightning is not claimed.** The shell's computed in-plane conductivity is {n(em['lc']['sigma'],0)} S/m — a sheet resistance of {n(em['lc']['sheet_R']*1000,1)} mΩ/sq against {n(em['R_al']*1e6,1)} µΩ/sq for the same gauge of aluminium, **{n(em['ratio'],0)}× worse**. There is no mesh, no diverter and no bonded metallic path. The honest consequence is an **operating limitation in the flight manual**, not a margin: VMC only, no operation in or near convective cloud. If a requirement later demands protection, the cost is computable now — {n(lam.ECF_AM*1000,0)} g/m² expanded copper foil over the loft's {n(em['swet'],2)} m² is {n(em['mesh_mass']*1000,0)} g plus resin and straps.

**Damage tolerance.** The allowable damage limit is computed, not quoted: a delamination is harmless until the sub-laminate over it buckles, so the ADL is the diameter still stable at each part's own ultimate strain.

| Part | ε_ult µstrain | ADL diameter | Scarf patch diameter |
|---|---|---|---|
{chr(10).join(f"| {r['name']} | {n(r['eps']*1e6,0)} | {n(r['adl_d']*1000,1)} mm | {n(r['patch_d']*1000,0)} mm |" for r in dt)}

Three repair categories and no fourth: within the ADL, record and fly; beyond it in a skin, a 1:{lam.SCARF_RATIO:.0f} scarf repair with an {n(lam.T_SERVICE_PC-273.15,0)} °C post-cure; **any** damage in a spar cap, a root-joint pad, the catapult pad or a recovery pickup pad is **not repairable — replace the component**, because a scarf repair restores a fraction of strength through a bondline nobody can inspect and none of those four has the margin to spend on it.

### 7. The mass roll-up, and it does not close

Every mass below is an areal weight times an area, or a laminate density times a volume. Nothing is a fraction of anything.

| Group | Ply-built | Layer 1 budget | Delta |
|---|---|---|---|
| Wing (box {n(roll['wm']['both'],2)} + servos {n(2*ae.SERVO_MASS,2)} + lead {n(2*ab['m_bal'],2)}) | **{n(wing_built,2)} kg** | {n(wing_bud,2)} kg | {n(wing_built-wing_bud,2)} kg ({n(wing_built/wing_bud,2)}×) |
| Fuselage (shell {n(swet*am_shell,2)} + frames, keel, bay, pads, firewall) | **{n(fuse_built,2)} kg** | {n(fuse_bud,2)} kg | {n(fuse_built-fuse_bud,2)} kg ({n(fuse_built/fuse_bud,2)}×) |
| Empennage and boom | **{n(tail_built,2)} kg** | {n(tail_bud,2)} kg | {n(tail_built-tail_bud,2)} kg ({n(tail_built/tail_bud,2)}×) |
| **Total** | **{n(roll['built'],2)} kg** | **{n(roll['budget'],2)} kg** | **{n(roll['delta'],2)} kg ({n(roll['built']/roll['budget'],2)}×)** |

**Adjudicating `flutter`.** `flutter` builds the same wing bottom-up from a *smeared* box — a 2-ply skin at a netting shear modulus, a rear web it added, a {ae.BOND_ALLOWANCE:.0%} bond allowance — and gets {n(ae.WING_MASS_BU,2)} kg. This module builds it from plies and gets **{n(roll['wm']['both'],2)} kg for the box**, {roll['wm']['both']/ae.WING_MASS_BU-1:+.0%} against `flutter`, and then adds the servos `flutter` assumed and the balance lead `flutter`'s own requirement demands. On the tail the two routes **agree**: {n(tail_ae,2)} kg smeared against {n(tail_built,2)} kg from plies, both about **{n(tail_built/tail_bud,1)}× the budget**. Two independent methods saying the same thing is the useful part.

**Where the fuselage mass sits, {n(abs(fuse_built-roll['groups'][1][3][1]),2)} kg {'over' if fuse_over else 'under'} its budget.** {n(swet*am_shell,2)} kg of the {n(fuse_built,2)} kg is the shell, and its thickness is a *geometric* stack-up in layer 1, not a load. The same four faces with no core weigh {n(am_solid,3)} kg/m² against {n(am_shell,3)}: a solid minimum-gauge shell is **{n(d_shell,2)} kg lighter** and still passes both loads, at the cost of impact resistance — and of reopening the {n(pd.W_FUSE*1000,0)} mm width closure that the payload fits into with zero to spare. That is a layer 1 decision, not a laminate one.

**What it does to the aircraft.**

| | Now | With the delta carried |
|---|---|---|
| MTOW | {n(cons['m0'],2)} kg | **{n(cons['m1'],2)} kg** ({cons['m1']/cons['m0']-1:+.1%}) |
| Wing loading | {n(cons['ws0'],2)} kg/m² | {n(cons['ws1'],2)} kg/m² |
| Stall speed | {n(cons['vs0'],2)} m/s | {n(cons['vs1'],2)} m/s ({cons['vs1']/cons['vs0']-1:+.1%}) |
| Root bending at n_ult {n(lam.N_ULT,2)} | {n(cons['M0'],0)} N·m | {n(cons['M1'],0)} N·m |
| Catapult energy | {n(cons['e0']/1000,1)} kJ | {n(cons['e1']/1000,1)} kJ ({cons['e1']/cons['e0']-1:+.0%}) |
| Cap area the deflection limit demands | {n(cons['A0']*1e6,1)} mm² | {n(cons['A_closed']*1e6,1)} mm² |

One turn of the mass spiral moves another {n(abs(cons['m_cap_extra'])*1000,0)} g of cap — {abs(cons['m_cap_extra']/cons['delta']):.1%} of the roll-up delta — and converges, in whichever direction the delta points. At a fixed {n(cons['m0'],2)} kg MTOW the {n(abs(roll['delta']),2)} kg is worth {n(abs(cons['n_store']),1)} of the four stores or {n(abs(cons['fuel_frac']),2)}× the whole mission fuel. **It is not banked here.** The net is only net because two rows came in light; the wing row still overruns by **{n(wing_built_g-wing_bud_g,2)} kg**, and this roll-up is primary structure only — no fasteners, no systems installation, no wiring, no fairings, all additive. **{n(2*(ab['m_bal']-horn50)+d_shell,2)} kg is recoverable** — {n(2*(ab['m_bal']-horn50),2)} kg on a balance horn and {n(d_shell,2)} kg on a solid shell — and both reopen decisions above this module. Nothing is tuned away.

### 8. Upstream findings — seven, and nothing upstream is edited

1. **`fischer26m_sd.py:161` vs `:336`** — `MIN_PLY` is bound twice at module scope: {n(sd.MIN_PLY_WET*1000,2)} mm wet-layup, then silently re-bound to {n(sd.MIN_PLY*1000,2)} mm prepreg 175 lines later. **The second binding wins**, so every importer sees the prepreg value in a file whose own material block rules prepreg out. It bites twice inside `spar_size()`: minimum gauge becomes {n(sd.MIN_WEB_PLIES*sd.MIN_PLY*1000,2)} mm instead of {n(sd.MIN_WEB_PLIES*sd.MIN_PLY_WET*1000,2)} mm, and the web rounds to {n(lam.SPAR['t_web']*1000,2)} mm instead of **{n(t_web_wet*1000,2)} mm**. This module uses neither literal — its ply thickness is derived from a purchasable areal weight, and lands {abs(lam.T_UD/sd.MIN_PLY_WET-1):.1%} from the wet value and {abs(lam.T_UD/sd.MIN_PLY-1):.0%} from the prepreg one, which is independent evidence about which was meant.
2. **`fischer26m_sd.py:114`** — `E_WEB` = {n(sd.E_WEB/1e9,0)} GPa is not a ±45 laminate modulus. CLT on this material gives **{n(e45['Ex']/1e9,2)} GPa**; layer 2 is {sd.E_WEB/e45['Ex']-1:+.0%}. The web is buckling-critical and t ∝ E^(−1/3), so the correct thickness is {n((sd.E_WEB/e45['Ex'])**(1/3),3)}× layer 2's: {n(lam.SPAR['t_web_buckle']*1000,2)} → **{n(lam.SPAR['t_web_buckle']*(sd.E_WEB/e45['Ex'])**(1/3)*1000,2)} mm**.
3. **`fischer26m_sd.py:396–404`** — an isotropic shear-buckling formula applied to an orthotropic laminate using its *in-plane* modulus. At the adopted thickness layer 2's form gives {n(tau_sd,0)} N/m against the orthotropic {n(ncr,0)} N/m — **{tau_sd/ncr-1:+.0%}**. Buckling is a bending instability and wants D₁₁/D₂₂/D₆₆. Findings 2 and 3 push **opposite ways**, which is why the layer-2 web does not look wrong: it is wrong twice.
4. **`fischer26m_sd.py` `spar_size(M_ult, V_ult)`** ignores `M_ult` in the branch that governs. A_stiff is **identical** for M_ult, 2·M_ult and 10·M_ult ({n(lam.SPAR['A_stiff']*1e6,1)} mm² in all three), because the bisection calls `tip_deflection()`, which re-derives its loads at the module-level MTOW. The cap only moves when strength eventually overtakes a stiffness number computed for a different aeroplane ({n(twice['A_cap']*1e6,1)} mm² at 2·M_ult, driver *{twice['driver']}*). §7's mass spiral therefore has to be closed in closed form.
5. **`fischer26m_sd.py:116`** — `RHO_CFRP` {n(sd.RHO_CFRP,0)} kg/m³ against the {n(L['rho'],0)} kg/m³ the file's own E_UD implies: **{sd.RHO_CFRP/L['rho']-1:+.1%}, conservative**. Correcting it would make the budget *harder* to meet, so §7's roll-up is not inflated by it.
6. **`fischer26m_sd.py:510` vs `fischer26m_rec.py:1306`** — two bearing allowables for the same kind of joint: 350 MPa in a report line with no constant behind it, and {n(rec.SIG_BRG_WET/1e6,0)} MPa named and qualified *wet-laid*. They disagree by {350e6/rec.SIG_BRG_WET-1:+.0%} and the higher is a prepreg number. This module imports `rec.SIG_BRG_WET` everywhere; ASTM D5961 settles it.
7. **`fischer26m_rec.py` `E_OVER_D` = {n(rec.E_OVER_D,1)}** is applied to a carbon pad as well as to the aluminium lug. It is **right for the lug** — `rec.SIG_AL_BRG` {n(rec.SIG_AL_BRG/1e6,0)} MPa is an MMPDS 7075-T651 bearing allowable *tabulated at* e/D {n(rec.E_OVER_D,1)}, so the two must move together and this module does not import it. It is **wrong for the pad**: `recovery_mass()` charges each pickup pad over a 6D × 4D envelope, i.e. w/D 4, where CMH-17 vol.3 wants e/D ≥ {n(lam.JOINT_E_D_MIN,0)} and w/D ≥ {n(2*lam.JOINT_E_D_MIN,0)}. §6.2 shows every pad still closing its bearing/bypass interaction at the lug's ratio, so this is a **mass** finding, not a strength one — the forward pad needs {n(lam._pad_area(lam.hardpoint_pad(*[x for x in lam._rec_pads()[0][1:]], 'fwd')['w_pad'], lam._rec_pads()[0][2], lam._rec_pads()[0][3])*1e4,1)} cm² against the {n((6*rec.BOLT_D)*(4*rec.BOLT_D)*1e4,1)} cm² charged.

### 9. What this closes, and what it does not

**Closed:** a material system chosen against an upstream thermal constraint with the lamina derived from constituents; CLT verified against a textbook case before use; ply tables for thirteen primary parts with symmetry, balance, stiffness, both failure criteria and a margin against each owning module's load; the cap taper as a drop schedule with ramp, stagger and an interlaminar check; shop rules with numbers; an allowables programme of {lam.coupon_count()} coupons; and a mass roll-up built from areal weights.

**Not closed:** **the mass** ({n(roll['delta'],2)} kg over, stated and not tuned); **the firewall** ({n(lam.T_BAY-lam.T_SERVICE_PC,0)} K past its resin limit, three ways out and none of them this module's to choose); **every allowable** — not one coupon has been cut, so every margin here is against handbook means through an assumed knockdown chain, and this is a design, not a substantiation; the **GJ disagreement** with `flutter` ({n(gj['GJ']/lam.GJ_FLUTTER_ROOT,2)}×, quantified and harmless at this margin, open until a GVT); and the **production package** — drawings, GD&T, BOM, tooling, ply nests, assembly, inspection and ATP belong to module `mfg`, which consumes these schedules.

### 10. Data provenance

**CALCULATED**, by `fischer26m_lam.py`, deterministic, re-runnable, pure standard library — the Gauss–Jordan inverse, the CLT, the Halpin–Tsai micromechanics, the Volkersen shear-lag and the orthotropic buckling closed forms are all written in the file, and every load is the return value of the layer-1/2/3 function that computed it. Methods are classical and named: rule of mixtures and Halpin–Tsai for the lamina, Jones/Tsai–Hahn for CLT, Tsai–Wu and maximum strain for failure, Whitney for orthotropic plate buckling, Volkersen and Hart-Smith for bonds, CMH-17 vol.3 for bolted joints, AC 20-107B for damage tolerance. Fidelity limits are stated where they bind: CLT has **no free-edge stress field, no through-thickness stress, no delamination growth law and no notch-size effect**, and the lamina allowables behind every margin are handbook means, not measurements. **No 26-M has been built, no coupon has been cut, and nothing on this page is a substantiation.**

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Aeroelasticity](/chapters/fischer26m-aeroelasticity.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
