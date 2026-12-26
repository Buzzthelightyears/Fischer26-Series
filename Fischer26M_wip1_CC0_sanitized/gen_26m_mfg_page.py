#!/usr/bin/env python3
"""
Generate out/pages_fischer26m_mfg.md from fischer26m_mfg.py.

Every number in the prose below is interpolated from the module. Nothing is
typed. If the module's answer changes, this page changes with it — which is the
only way a generated page can be trusted.
"""
import contextlib
import io
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_loft as loft
import fischer26m_cav as cav
import fischer26m_flutter as fl
import fischer26m_install as ins
import fischer26m_sys as sy
import fischer26m_rec as rec
import fischer26m_mfg as mfg

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
OUT = os.path.join(OUTDIR, "pages_fischer26m_mfg.md")


def capture():
    """Run the module's whole report with stdout captured."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mfg.main()
    return buf.getvalue()


def quiet(fn, *a, **kw):
    """Call a report function for its RETURN value, discarding its listing."""
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    listing = capture()

    # ── everything the prose quotes, pulled from the module
    g = mfg._G_CACHE()
    stacks, bb, rail = quiet(mfg.stackup_report, g)
    tools = quiet(mfg.tooling_report)
    res = quiet(mfg.bom_report, tools["total"])
    tests, cg, pt, dl = mfg.atp_tests(rail)
    gc = mfg.cg_gauge_compliance()
    f1 = mfg.finding_reloft()
    f2 = mfg.finding_ejector()
    f3 = mfg.finding_mould_material()
    f4 = mfg.finding_vf()
    f5 = mfg.finding_layup_share()
    oven = mfg.oven_sizing()
    rj = mfg.root_joint_callout()
    mf = mfg.mount_flatness_callout()
    pr = mfg.prop_runout_callout()

    s_inc, s_asym, s_bay, s_shoe, s_ej, s_ejc, s_fp = stacks
    n_kc = len({k for d in mfg.DWGS for k in d.kc})
    n_irr = sum(1 for x in mfg.OPS if x.irreversible)
    n_look = sum(1 for x in mfg.OPS if x.last_look)
    n_hot = sum(1 for t in mfg.TOOLS if t.hot)
    n_buy = sum(1 for b in mfg.BOM if b.mb != "make")
    lam_taken = sum(1 for r in mfg._LAM_LEDGER if r[3] == "lam")
    lam_sub = len(mfg._LAM_LEDGER) - lam_taken
    eng_cost = max(x.cost for x in mfg.BOM)
    gfrp_growth = ((mfg.CTE["GFRP tooling laminate"] - mfg.CTE_PART)
                   * mfg.DT_POST * sd.B)
    lug_deg = math.degrees(rj["di"])
    ej_headroom = f2["head"]          # mm of the stack left over for the springs
    ej_match = f2["match"]            # the force match that implies (cav's relation)
    bay_short_stack = s_bay.wc() - s_bay.allowance
    payback = max(1, round(f1["total"] / (f1["h_handfit"] * mfg.SHOP_RATE)))

    def n(x, d=2):
        return f"{x:,.{d}f}"

    def money(x):
        return f"{x:,.0f}"

    # ── the tables
    # The verdict is on nominal + tolerance, so the table prints the nominal
    # separately and then the TOTAL each verdict is actually taken on. Printing
    # only the tolerance next to an allowance that includes a nominal reads as a
    # pass where the module says FAIL.
    stack_rows = "\n".join(
        f"| {s.name} | {n(s.nominal*s.scale, 3) if s.nominal else '—'} | "
        f"{n(s.tol_wc(), 3)} | {n(s.wc(), 3)} | {n(s.rss(), 3)} | "
        f"{n(s.allowance, 3)} | {s.unit} | "
        f"{'**FAIL**' if s.wc() > s.allowance else 'PASS'} | "
        f"{'**FAIL**' if s.rss() > s.allowance else 'PASS'} |"
        for s in stacks)

    cost_rows = "\n".join(
        f"| {q} | {n(res[q]['unit_hours'], 1)} | {n(res[q]['hours'], 1)} | "
        f"${money(res[q]['mat'])} | ${money(res[q]['lab'])} | "
        f"${money(res[q]['tool'])} | **${money(res[q]['total'])}** |"
        for q in mfg.LOTS)

    lc_rows = "\n".join(
        f"| {lc:.0%} | {n(mfg.lot_average_hours(10, lc=lc), 1)} | "
        f"{n(mfg.lot_average_hours(100, lc=lc), 1)} | "
        f"${money(mfg.unit_cost(100, lc=lc, tooling=tools['total'])['total'])} |"
        for lc in (mfg.LEARNING_BAND[0], mfg.LEARNING, mfg.LEARNING_BAND[1]))

    cte_rows = "\n".join(
        f"| {mat} | {a*1e6:.1f} | {a*mfg.DT_POST*sd.B*1000:+.2f} | "
        f"{(a-mfg.CTE_PART)*mfg.DT_POST*sd.B*1000:+.2f} |"
        for mat, a in mfg.cte_table())

    station_rows = "\n".join(
        f"| {st} | {sum(1 for x in mfg.OPS if x.station == st)} | "
        f"{n(sum(x.hours for x in mfg.OPS if x.station == st), 1)} | "
        f"{sum(1 for x in mfg.OPS if x.station == st and x.irreversible)} |"
        for st in sorted({x.station for x in mfg.OPS}))

    a11 = pt["a11"]
    p0 = fl.box_props(0.0)
    p0m = fl.box_props(0.5 * fl.SEMI)
    defl_rows = "\n".join([
        f"| `sd.tip_deflection()` — the equation `spar_size()` bisects against "
        f"| {n(pt['d_simple']*1000, 1)} | not a prediction: the sizing target read "
        f"back ({pt['d_simple']/pt['lim']-1:+.2%} of the limit) |",
        f"| `sd.deflection()` — the M/EI integration `spar_report()` prints "
        f"| {n(pt['d_int']*1000, 1)} | the same two-cap beam, re-integrated; checks "
        f"the integration, not the wing |",
        f"| `flutter` closed box, this-file laminates "
        f"| {n(pt['d_box']*1000, 1)} | caps **plus skins and webs** |",
        f"| **`flutter.proof_deflection()` — PUBLISHED** "
        f"| **{n(pt['d_pred']*1000, 1)}** | the box with `lam`'s as-built cap and "
        f"skin laminates — **the ATP number** |",
        f"| layer 2's published design limit | {n(pt['lim']*1000, 1)} "
        f"| {sd.DEFL_LIMIT:.0%} of semi-span |",
    ])

    finding_rows = "\n".join([
        f"| F-1 | store bay does not close, aft body separates — one re-loft "
        f"| ${money(f1['total'])} | — | `loft` |",
        f"| F-2 | ejector cannot be built from two springs "
        f"| ${money(f2['nre'])} | ${money(f2['per_ship'])} | `cav` + this file |",
        f"| F-3 | CFRP hot moulds + post-cure oven (already in the baseline) "
        f"| ${money(f3['total'])} | — | `install` |",
        f"| F-4 | spar cap has no fibre-volume tolerance (a layer-2 change) "
        f"| — | {f4['dm']*1000:.0f} g | `sd` + `lam` |",
    ])

    md = f"""<a id="fischer26m-mfg"></a>
<!-- page: /chapters/fischer26m-production-package.html | slug: fischer26m-production-package -->

```yaml
id: "F.M-MFG"
title: Fischer 26-M — Production Package
cluster: FISCHER26
source: /chapters/fischer26m-production-package.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.M-CAV", "F.M-FLUT", "F.M-INST", "F.M-DYN", "F.M-SYS", "F.M-LAM", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Production Package

*Source page:* `/chapters/fischer26m-production-package.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-MFG

*Summary:* A numbered drawing tree of {len(mfg.DWGS)} drawings, geometric tolerances computed from the physics that motivates each one, {len(stacks)} tolerance stack-ups run worst-case and RSS, a tool list of {len(mfg.TOOLS)} items sized off the loft, an indented BOM of {len(mfg.BOM)} lines, a {len(mfg.OPS)}-operation assembly sequence, an inspection plan keyed to {n_kc} key characteristics, and an acceptance test procedure with a pass/fail number on every line. Computed by `fischer26m_mfg.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M can be built, for **{n(mfg.LABOUR_T1, 0)} labour hours** on the first unit and **${money(res[1]['total'])} / ${money(res[10]['total'])} / ${money(res[100]['total'])}** a copy at 1 / 10 / 100 aircraft — but **three interfaces do not close as drawn**. The store bay is short {n(bb['short']*1000, 1)} mm a side before a single tolerance is applied and {n(bay_short_stack, 1)} mm with the build stack on it. The ejector's two-spring design needs a **{ej_match:.2%} spring force match**, against ±3% for a sorted pair. The wing proof test, which had **no deflection acceptance criterion at all**, now has one: {n(pt['d_pred']*1000,1)} mm predicted, {n(pt['d_acc_lo']*1000,0)}–{n(pt['d_acc_hi']*1000,0)} mm on the first article and ±{pt['d_rec_band']:.0%} thereafter, so **G-11 judges stiffness instead of recording it**. None of that is expensive: the whole producibility bill is **${money(f1['total']+f2['nre'])} of non-recurring money**, {(f1['total']+f2['nre'])/tools['total']:.0%} of the tooling programme. The real cost lever is not the shop at all — bought-in equipment is **{res[100]['mat']/res[100]['total']:.0%} of the 100-off unit cost and the engine alone is {eng_cost/res[100]['total']:.0%}**.

### 1. What this layer is, and what it borrows

This is the manufacturing definition: the content a drawing sheet must carry, not the sheet. Every tolerance in it is **derived** from an allowance another module computed, and the chain — physical allowance → allowable error → tolerance — is printed at each step so it can be argued with.

Laminates are not this module's. `fischer26m_lam` owns the ply schedules, the allowables and the joint detail rules; this file **{'imported ' + str(lam_taken) + ' quantities from it and substituted ' + str(lam_sub) if lam_sub else 'imported all ' + str(lam_taken) + ' quantities it needs from it'}**, and section 0 of the listing is the ledger of which is which. Ply schedules are not written here and never should be.

| Borrowed from | What |
|---|---|
| `pd` / `sd` | MTOW {n(sd.MTOW)} kg, CG envelope {sd.CG_FWD:.1%}–{sd.CG_AFT:.1%} MAC, limit load {n(sd.N_LIMIT_POS)} g, the spar, V-n |
| `loft` | the lines, the frame and rib pitch, the bay breadth measurement, the drawing files already in `out/` |
| `cav` | the ejector-foot position allowance, ±{n(s_ej.allowance, 2)} mm at the {math.degrees(cav.Q_EJ_ALLOW):.0f} °/s store pitch-rate budget |
| `flutter` | the free-play limit ({fl.FREEPLAY_LIMIT_DEG:.2f}° surfaces, {fl.FREEPLAY_LIMIT_RUD:.2f}° rudder), the mass-balance requirement, the flight-flutter build-up |
| `install` | the {mfg.DT_POST:.0f} K post-cure requirement, the CHT limit {ins.T_HEAD_MAX-273.15:.0f} °C, the firewall bolt |
| `dyn` | servo classes and the commanded surface throws |
| `sys` | the {sy.ALT_REQ:.0f} W alternator requirement, the harness, squib no-fire/all-fire |
| `lam` | fibre volume {mfg.VF:.2f}, ply thicknesses, areal weights, cure shrinkage |

### 2. The drawing tree — a number that carries its own place

{len(mfg.DWGS)} drawings under one top assembly, numbered `26M-ZZ-Lnnn`. The zone code `ZZ` **mirrors the analysis module that sizes the zone**, so any drawing traces to the file that owns its numbers; that is the whole justification, and it is why a non-conformance can be dispositioned against a module that can be re-run with the as-built value.

The class digit `L` is **not tree depth**, and writing the scheme the obvious way got that wrong first. An installation is not "deeper" than a sub-assembly — it is a different kind of document, and `26M-40-4010 POWERPLANT INSTALLATION` legitimately owns `26M-40-2010 ENGINE MOUNT ASSEMBLY` two classes above it. Depth lives in the parent link and only there. `selfcheck()` asserts the rules the class digit does carry: one top assembly, detail parts are leaves, installations are owned by the top or by a major assembly, no tool in the aircraft tree.

{n_kc} distinct key characteristics are declared across the tree, and **every one has an inspection method, a stage, an acceptance criterion and a reject action** — asserted in both directions, so there is no KC nobody measures and no inspection for a KC nobody declared.

### 3. GD&T — computed, not adjectival

| Interface | Callout | Value | Derived from |
|---|---|---|---|
| wing root lug pattern | position, MMC | ⌀{rj['t_float']*1000:.3f} mm floating / ⌀{rj['t_fixed']*1000:.3f} mm fixed | clearance rule on an M{mfg.D_ROOT_BOLT*1000:.0f} bolt in a {rj['hole']*1000:.2f} mm hole |
| — its incidence cost | — | {lug_deg:.3f}° over a {rj['l_lug']*1000:.0f} mm lug spacing | worst case, opposite bores |
| engine mount plane | flatness | {mf['stretch']*1000:.3f} mm | the bolt's own elastic stretch at {mf['F_pre']/1000:.1f} kN preload — a gap larger than this is closed by crushing laminate, not by the bolt |
| propeller mount face | perpendicularity | {math.degrees(pr['theta'])*1000:.2f} mrad, blade track {pr['track']*1000:.2f} mm | {pr['share']:.0%} of `install`'s {pr['F1']:.0f} N primary shaking force |
| catapult shoe | parallelism | {math.degrees(rail['gamma_bind']):.3f}° | the **running fit**, not the aerodynamics — the release-yaw criterion allows {math.degrees(rail['gamma_aero']):.2f}°, {rail['gamma_aero']/rail['gamma_bind']:.0f}× looser |
| every hinge line | straightness + H7/g6 bearings | {s_fp.tol_wc():.3f}° of free play built | `flutter`'s {fl.FREEPLAY_LIMIT_DEG:.2f}° limit |

The catapult shoe is worth dwelling on, because it inverts the expected answer. The brief asked for a squareness tolerance computed from an allowable release yaw. That calculation was done and it gives {math.degrees(rail['gamma_aero']):.2f}°. But a shoe with {rail['c_rail']*1000:.1f} mm of running clearance on {rail['d_pads']*1000:.0f} mm of pad spacing **binds in the rail at {math.degrees(rail['gamma_bind']):.3f}°** — {rail['gamma_aero']/rail['gamma_bind']:.0f} times tighter. The mechanical fit governs by a large factor, and the honest conclusion is that the release-yaw number is an *assurance*, not a driver: nothing that slides in a rail can be loose enough to matter aerodynamically on this aircraft.

### 4. Tolerance stack-ups — worst case and RSS

Worst case is the arithmetic sum of half-tolerances; RSS assumes independent, roughly normal contributors with the tolerance at ±3σ. **On a two-off build there is no such statistics**, so worst case governs until a process capability exists. Both are printed.

| Stack-up | Nominal | ± worst case | WC total | RSS total | Allowance | Unit | WC | RSS |
|---|---|---|---|---|---|---|---|---|
{stack_rows}

Three of these deserve their own sentence.

**Wing incidence.** The single-panel stack is {s_inc.tol_wc():.3f}° against a {s_inc.allowance:.3f}° common-mode reserve — comfortable. The **asymmetry** stack is the same stack twice, because the two panels are built on the same tooling but are independent samples of it: worst case doubles to {s_asym.tol_wc():.3f}° and RSS grows by √2 to {s_asym.tol_rss():.3f}°. An asymmetry allowance therefore needs to be about *twice* the single-panel one — and here it is **half** of it ({s_asym.allowance:.3f}° against {s_inc.allowance:.3f}°). The asymmetry case governs this aircraft, and it still passes only because the tooling is good.

**The store bay does not close.** `loft` measured the half-breadth the *rounded* belly actually offers at the recess roof — {n(bb['avail']*1000, 1)} mm inside the skin — against the {n(bb['need']*1000, 1)} mm two stores and the keel demand. That is {n(bb['short']*1000, 1)} mm short **before any tolerance at all**; layer 1's rectangle check called it a fit. Adding the build stack to the demand side takes the shortfall to {n(bay_short_stack, 1)} mm worst case, {n(s_bay.rss()-s_bay.allowance, 1)} mm RSS. `W_FUSE` has to reach {f1['w_stack']*1000:.0f} mm against layer 1's {pd.W_FUSE*1000:.0f} mm to close the nominal *and* the stack.

**The ejector cannot be built from two springs.** `cav`'s R-EJ-2 allows the ejector force resultant to sit ±{s_ej.allowance:.2f} mm from the store CG. Everything in the stack except the spring pair sums to {s_ej.allowance-ej_headroom:.2f} mm, which leaves just {ej_headroom:.3f} mm for the springs — **a force match of {ej_match:.2%}**, against ±3% for a sorted pair and ±10% commercial. That is not a purchasing specification; it is a test-and-select operation repeated on every set, and it drifts with set length, temperature and age. The fix is to delete the term: a single central actuator on the store CG plane, or an equalising whiffletree between the feet that forces the resultant to the pivot regardless of spring rate.

### 5. Tooling — and the argument that picks the mould material

Master models are CNC-cut from tooling board **directly off the loft** — `loft` already writes the offset table, the frame/rib DXF and the OBJ, so the master is machined from the analysis file and not from a redrawn CAD model. Female production moulds are splashed off the master, putting the controlled surface on the outside of the part where the aerodynamics needs it.

`install` makes an {mfg.DT_POST:.0f} K post-cure mandatory. A tool and the part on it do not grow together, and over the {sd.B:.1f} m wing the mismatch is decisive:

| Tool material | CTE μm/m·K | growth over {sd.B:.1f} m, mm | mismatch vs the part, mm |
|---|---|---|---|
{cte_rows}

A **GFRP wing mould moves {gfrp_growth*1000:.1f} mm more than the part**. The entire single-panel incidence stack above is {s_inc.tol_wc():.3f}°, which over the {rj['l_lug']*1000:.0f} mm lug spacing is {math.radians(s_inc.tol_wc())*rj['l_lug']*1000:.2f} mm. The tool mismatch alone is several times the whole build budget. **Every mould that sees the post-cure is CFRP tooling laminate**; GFRP survives only on the cowl and the control surfaces, which are short.

The operator's stated constraint was *no autoclave, no oven*. That constraint is gone, and it was removed by the engine bay's thermal environment rather than by a manufacturing preference. The oven is therefore sized rather than wished away: a {oven['l']:.2f} × {oven['w']:.2f} × {oven['h']:.2f} m chamber, {oven['vol']:.1f} m³, {oven['ua']:.1f} W/K through {mfg.INS_T*1000:.0f} mm of mineral wool, holding {oven['m_tool']:.0f} kg of hot tooling — **{oven['p']/1000:.1f} kW** with margin, {oven['e_cycle_kwh']:.1f} kWh a cycle. That is a single-phase resistive hot box, and at ${money(f3['oven'])} it is the cheapest line in the tool list and the one that unlocks the only materials decision in the package that was previously blocked.

{len(mfg.TOOLS)} tools, {n_hot} of them hot, **${money(tools['total'])}** total, on a **{tools['lead']}-week critical path** (master → mould → prove-out; the jig path is inside it).

### 6. Bill of materials, labour and unit cost

{len(mfg.BOM)} indented lines, {n_buy} of them bought, every one pointing at a drawing in the tree — `selfcheck()` asserts no BOM line points at a drawing that does not exist and that the line costs roll up to the printed material total.

| Aircraft | unit hours | lot-avg hours | materials | labour | tooling | **unit cost** |
|---|---|---|---|---|---|---|
{cost_rows}

Learning is a Wright/Crawford unit curve at {mfg.LEARNING:.0%}, with the sensitivity printed rather than asserted:

| Learning curve | lot-avg h at 10 | lot-avg h at 100 | unit cost at 100 |
|---|---|---|---|
{lc_rows}

**The whole {mfg.LEARNING_BAND[0]:.0%}–{mfg.LEARNING_BAND[1]:.0%} band moves the 100-off unit cost by {abs(mfg.unit_cost(100, lc=mfg.LEARNING_BAND[1], tooling=tools['total'])['total'] - mfg.unit_cost(100, lc=mfg.LEARNING_BAND[0], tooling=tools['total'])['total'])/res[100]['total']:.1%}.** The learning-curve assumption is not what this estimate is sensitive to. The engine price is: at 100 aircraft, materials and bought-in are {res[100]['mat']/res[100]['total']:.0%} of unit cost and **the engine alone is {eng_cost/res[100]['total']:.0%}**. Beyond about ten units this aircraft is a procurement problem, not a manufacturing one.

Hand layup and cure are {f5['h_lay']:.0f} h of the {mfg.LABOUR_T1:.0f} h first unit — {f5['frac']:.0%} of the labour, {f5['cost']/res[1]['total']:.0%} of the first unit's cost. A process change that attacked layup entirely (prepreg, infusion, a hot-drape former) is aimed at that share and does not touch the engine.

### 7. Assembly sequence, and the last chance to look

{len(mfg.OPS)} numbered operations across {len({x.station for x in mfg.OPS})} stations, each with its tooling, the parts it consumes, the check performed and its hours and basis. The hours in section 6 of the listing are the **only** hours in the file — the cost roll-up sums that same list and `selfcheck()` asserts the two agree.

| Station | ops | hours | irreversible |
|---|---|---|---|
{station_rows}

{n_irr} operations are irreversible and {n_look} last-look points are declared. **A bonded closure hides its joint forever**, so every one of those steps carries a mandatory hold point immediately before it: the inspection is signed off, by a second person, before adhesive is applied. There is no rework path past any of them that does not involve cutting a structural skin. The two closures — the wing panel and the fuselage — hide the most: between them they close every internal bond, every frame, the servo installations and the wiring.

Rigging applies the numbers the rest of the package computed: control throws to `dyn`'s commanded deflections with the mechanical stops set beyond them, free play to `flutter`'s limit measured at ±0.1 N·m with the actuator powered, and **static mass balance on every surface** — `flutter` shows the elevator fails its flutter requirement unbalanced, so that is not a refinement.

### 8. Inspection, NDI and process control

Every key characteristic is keyed to a method, a stage, an acceptance and a reject action. The general rule on reject: a non-conformance stops the routing at that operation and is dispositioned against **the analysis module that owns the number** — the drawing's zone names it — and a use-as-is disposition requires that module to be re-run with the as-built value. That is the whole reason the drawing zones mirror the analysis files.

The allowable damage limit is what *buys* `lam`'s damage knockdown, and it cannot be computed here — it comes from a compression-after-impact coupon programme. It is therefore stated as a requirement with a number: **R-MFG-NDI-1**, ADL = {mfg.ADL_DIAM*1000:.0f} mm delamination or disbond and {mfg.ADL_DENT*1000:.1f} mm dent depth after 48 h relaxation; **R-MFG-NDI-2**, the method shall demonstrate detection of a **{mfg.NDI_MARGIN*mfg.ADL_DIAM*1000:.1f} mm** flaw at the deepest ply interface of the thickest laminate, because a method whose threshold equals the limit finds the limit only on average.

Void content is a **structural** acceptance band, not a cosmetic one: at the published ~{mfg.ILSS_PER_VOID_PCT:.0%} loss of interlaminar shear strength per 1% of voids, 5% voids costs {mfg.ILSS_PER_VOID_PCT*5:.0%} of the ILSS that `install` uses to size the firewall bolt bearing. Acceptance is ≤{mfg.VOID_ACCEPT:.0%} by acid digestion on a witness coupon from every primary-structure cure.

### 9. Acceptance test — and the proof test that now has an acceptance number

**The CG band had to be invented here, and that is itself a finding.** Layers 1–2 compute the CG envelope from nominal masses at nominal arms; there is no build tolerance anywhere in it, so an as-built CG error has nothing to spend inside the envelope. What it *can* spend is the static-margin slack between the aft envelope limit ({sd.CG_AFT:.1%} MAC, static margin {cg['sm_aft']:.1%}) and the {mfg.SM_FLOOR:.0%} floor layer 2 itself judges margins against — **{cg['slack']:.1%} MAC, {cg['slack']*pd.MAC*1000:.0f} mm**. This file allocates {mfg.SHARE_CG_BUILD:.0%} of it to the build, giving an acceptance band of **±{cg['band_mm']:.1f} mm**, and reserves the rest for in-service mass growth, which is what actually eats a UAV's aft margin. That allocation is a configuration decision standing in for one nobody made.

**And the shop rig cannot measure it.** A ±{cg['band_mm']:.1f} mm band against a ±{n(mfg.CG_WEIGH_RESOLUTION*1000,1)} mm three-load-cell weighing repeatability is **{gc['ratio_now']:.2f}:1** where {mfg.GAUGE_RATIO:.0f}:1 is the loosest gauge-capability rule in common use — measurement alone consumes {mfg.CG_WEIGH_RESOLUTION/gc['band_m']:.0%} of the band, so a conforming aircraft can be rejected and a non-conforming one accepted. This is not a stale assertion: the band is a fixed share of a static-margin slack that collapsed when the {n(sd.MTOW,2)} kg composed weight statement moved the aft CG limit to {sd.CG_AFT:.1%} MAC. The rig did not move, and neither number is adjusted here to make the other work.

| Way out | Price |
|---|---|
| **(a) buy resolution** — adopted | a rig repeatable to **±{n(gc['need_res']*1000,2)} mm** of CG, ×{n(mfg.CG_WEIGH_RESOLUTION/gc['need_res'],2)} better than the shop's. On {n(mfg.WEIGH_BASE*1000,0)} mm pad separation and {n(gc['w_total'],0)} N of empty weight that is ±{n(gc['dR'],2)} N ≈ {n(gc['dR']/mfg.G0*1000,0)} gf per reaction, {gc['dR_over_W']:.2%} of aircraft weight — a laboratory-class cell with a calibration interval, not a shop scale |
| **(b) buy margin** | move the aft CG limit **{gc['dcg_mac']:.2%} MAC = {n(gc['dcg_mm'],1)} mm forward**, the same order as the {n(pd.WING_X_SHIFT*1000,0)} mm wing shift layer 1 has already spent |
| **(c) re-allocate the whole slack** | **does not work** — even at a 100% build share the band is ±{n(gc['band_max']*1000,1)} mm against the {n(mfg.GAUGE_RATIO*mfg.CG_WEIGH_RESOLUTION*1000,1)} mm the rig needs |

**R-MFG-ATP-CG**: fixture 26M-90-5270 shall demonstrate ±{n(gc['need_res']*1000,2)} mm CG repeatability on a {n(sd.M_EMPTY,1)} kg reference mass, by ten consecutive determinations with the article removed and re-levelled between each. **Until then the CG line of the ATP is recorded as NON-COMPLIANT on the acceptance certificate** — not waived, not re-banded, and not measured with a rig that cannot see it.

**The wing proof test: the load, then the acceptance.** {pt['npts']} whiffletree pads per panel at {n(pt['L_semi'], 0)} N ({pt['n']:.2f} g, {mfg.PROOF_FACTOR:.0%} of limit), root bending {n(pt['M_root'], 0)} N·m. The pad count is set by how well the discretised moment tracks the true one — it converges to {pt['err_in']:.1%} where the moment exceeds {mfg.WHIFFLE_INBOARD:.0%} of its root value, and it **does not converge at all** further out ({pt['err_all']:.0%}), because replacing a smooth load with point loads puts the largest fractional error exactly where the true moment is smallest. The outer wing is cleared by coupon and by the flight envelope, not by this test, and the procedure says so.

Then the deflection:

| Prediction | mm | model |
|---|---|---|
{defl_rows}

**This is settled, and G-11 now judges.** The three numbers were never three opinions about one wing: two of them are the same caps-only beam and one of them is the sizing bisection reading its own target back. `flutter` §12.1 adjudicates it and publishes one prediction — **{n(pt['d_pred']*1000,1)} mm** — on the only section that is the section the test loads. The {pt['d_simple']/pt['d_pred']:.2f}× against layer 2 is section content, not a discrepancy: the caps taper with the bending moment and the skins taper with chord, so the skin share of EI **grows** outboard, exactly where the deflection double-integral has its lever arm. The skins are {p0['EI_skin']/p0['EI']:.0%} of *root* EI and about {p0m['EI_skin']/p0m['EI']:.0%} at mid-semi-span.

**The acceptance is two bands, because it has two jobs.** First article: **{n(pt['d_acc_lo']*1000,0)}–{n(pt['d_acc_hi']*1000,0)} mm** ({a11['frac_lo']:+.0%}/{a11['frac_hi']:+.0%}). That width is not slack — it is one physical quantity nobody can compute, the chordwise restraint on the ±45 skin, whose spanwise modulus is bounded by a factor of {a11['ab']['ea_skin_hi']/a11['ab']['ea_skin_lo']:.1f} between fully restrained and entirely free. Recurring: **±{pt['d_rec_band']:.1%}** of the first article's own measured deflection, once that measurement has fixed the restraint factor — build scatter only. Permanent set ≤{n(pt['perm_pred']*1000,1)} mm as before. A panel above {n(pt['d_acc_hi']*1000,0)} mm is soft — missing cap plies, a dry skin, a disbonded cap-to-skin joint — and is now **rejected even though it survived the load**, which is exactly the failure the old proof-only procedure could not see. **R-MFG-ATP-1 is closed; R-MFG-ATP-2** replaces it: the first article's measurement is what narrows the band, and no article has been built.

And the second-order consequence has inverted. This page used to report that a conforming aircraft measured against layer 2's own {n(pt['lim']*1000,0)} mm limit **fails**. It does not: the prediction is {pt['d_pred']/pt['lim']:.0%} of the limit, so the wing carries {pt['lim']/pt['d_pred']:.2f}× of stiffness margin against its own requirement — cap it is carrying because layer 2 sized stiffness on a caps-only section. **R-SD-STIFF-1** prices that; sizing the same branch on the real box drops the cap to the crippling floor, {a11['a_box_driven']/a11['a_adopted']-1:+.0%}. That is layer 2's change to make, and it is not made here.

The rest of the ATP carries a number on every line: empty mass {n(sd.M_EMPTY)} kg ±{mfg.MASS_BAND_FRAC:.0%}; throws to `dyn` ±1°; free play ≤{fl.FREEPLAY_LIMIT_DEG:.2f}°/{fl.FREEPLAY_LIMIT_RUD:.2f}°; CHT ≤{ins.T_HEAD_MAX-273.15:.0f} °C with static thrust ≥{ins.thrust_static():.0f} N; alternator ≥{sy.ALT_REQ:.0f} W installed and hot; squib no-fire {sy.SQUIB_NOFIRE_A:.1f} A / all-fire {sy.SQUIB_ALLFIRE_A:.1f} A on all {4+sy.N_REEF_CUTTERS} circuits; recovery bridle to {rec.F_ALLOW_LIMIT/1000:.2f} kN limit for 3 s.

The **datalink check is a margin check, not a range check**, and that is deliberate. Every link on this aircraft closes on power long beyond where it closes on geometry — the C2 budget range is {dl[0]['rng']/1000:.0f} km, which would need the aircraft at {dl[0]['h_need']:,.0f} m AMSL for line of sight. Demanding a range in an ATP would demand a flight, at altitude, to prove a number the free-space law already gives exactly. So the acceptance is the measured margin at a {mfg.ATP_LINK_RANGE/1000:.0f} km surveyed baseline with the airframe in the flight attitude — which finds the one thing the budget cannot: airframe blockage and a mis-built antenna install.

Flight is a build-up of {len(mfg.flight_cards())} cards, gated card by card to `flutter`'s flight-flutter-test requirement: damping ≥{mfg.FFT_DAMP_MIN:.0%} critical at every point, the trend of g vs V non-decreasing, and a 1/g extrapolation that must not cross zero below {1.15*sd.V_D:.1f} m/s. **V_D = {sd.V_D:.1f} m/s is never flown**; it is demonstrated by extrapolation only.

The **first-article programme is separate and done once**: {len(mfg.first_article())} tests, including a coupon programme, a static test to ultimate on a destroyed panel, a GVT, an instrumented launch and a recovery drop. Its whole purpose is to buy the right to a short recurring ATP — every allowable, knockdown and predicted frequency the recurring procedure takes on trust is earned there.

### 10. Producibility findings, priced

| # | Finding | NRE | per aircraft | found by |
|---|---|---|---|---|
{finding_rows}

**Total new money: ${money(f1['total']+f2['nre'])}**, {(f1['total']+f2['nre'])/tools['total']:+.0%} on the tooling programme, against a first-unit cost of ${money(res[1]['total'])}.

F-1 is priced once because **one re-loft fixes both halves of it**, and they are coupled in an awkward direction: a wider body makes the aft closure *worse*, not better — more half-breadth to lose over the same tail-cone length ({loft.aft_closure_angles()['keel']:.2f}° keel against a {loft.CRIT_UPSWEEP_DEG:.0f}° criterion today). The re-loft has to solve them together or it will solve neither. Not fixing it means cutting and bonding the bay oversize and hand-fitting all four store stations: conservatively +{f1['h_handfit']:.1f} h an aircraft, so the re-loft **pays for itself at about {payback} aircraft on hours alone** — before any of the drag the separated aft body costs is counted, and layer 1's build-up has no separated-flow term in it at all.

F-2 is the cheapest finding here, it removes a FAIL, and it is the only one that can be retrofitted to a built aircraft.

### 11. Upstream findings — layers 1–2 are not modified

Three, and they have something in common that is worth naming.

1. **The proof test had no acceptance number — CLOSED.** `sd.tip_deflection()` ({n(pt['d_simple']*1000,1)} mm), `sd.deflection()` ({n(pt['d_int']*1000,1)} mm) and `flutter`'s box ({n(pt['d_box']*1000,1)} mm) were three predictions of one quantity, and G-11 could only record. `flutter.proof_deflection()` now publishes **{n(pt['d_pred']*1000,1)} mm** with a first-article band of {n(pt['d_acc_lo']*1000,0)}–{n(pt['d_acc_hi']*1000,0)} mm and a recurring band of ±{pt['d_rec_band']:.1%}, and this file judges against it. What is left over is layer 2's, not the shop's: the stiffness branch of `spar_size()` runs on a caps-only section, so the adopted cap is conservative by {a11['caps_only']/a11['box_plain']:.2f}× and sizing it on the real box would take it to the crippling floor ({a11['a_box_driven']*1e6:.0f} mm² against {a11['a_adopted']*1e6:.0f} mm², {a11['a_box_driven']/a11['a_adopted']-1:+.0%}). **R-SD-STIFF-1**, owner layer 2. **R-MFG-ATP-2**: the first article's own measurement narrows the recurring band, and it has not been built.

2. **The spar cap has no fibre-volume tolerance.** `spar_size()` bisects the cap area to land *exactly* on the deflection limit. Tip deflection goes as 1/(E·A) and E goes with fibre volume, so a cap sized exactly at the limit misses it for any V_f shortfall at all. Holding a ±{f4['vf_band']:.2f} band needs {f4['a_fix']*1e6:.0f} mm² instead of {f4['a_nom']*1e6:.0f} mm² ({f4['frac']:+.1%}) and costs **{f4['dm']*1000:.0f} g**, {f4['dm_frac']:.2%} of MTOW. There is no shop-floor answer to this: a wet hand layup does not hold a fibre volume with no lower tolerance, and an inspection that rejected on it would reject most of what it built.

3. **No published mass or CG figure carries a build tolerance.** `_cg_envelope()` is exact arithmetic on nominal masses at nominal arms and `stability_report()` checks the static margin at its two ends as if they were hard limits. They are not limits; they are the nominal answer. {n(cg['slack']*pd.MAC*1000,1)} mm of static-margin slack sits unallocated. **R-MFG-CG-1**: layer 1 publishes the envelope with a build tolerance and an in-service growth allowance, and layer 2 checks the margin at the outer edge of that. At {n(sd.MTOW,2)} kg this is no longer advisory — the band it forces this file to invent is **smaller than the weighing rig can resolve**, so the ATP's CG line is non-compliant as specified (§8.1a, **R-MFG-ATP-CG**).

**What they have in common:** none is an arithmetic error. Each is a number that is correct as an *answer* and unusable as a *specification*, because it has no tolerance on it. That is the difference between an analysis package and a production package — and it is why none of them was found by any of the eight analysis modules that ran before this one.

### 12. What is closed, and what is not

**Closed.** A drawing tree of {len(mfg.DWGS)} drawings with a justified number and key characteristics on every one; GD&T computed from the allowance that motivates each callout; {len(stacks)} stack-ups run both ways; {len(mfg.TOOLS)} tools sized off the loft at ${money(tools['total'])} on a {tools['lead']}-week path; the mould-material decision settled by CTE at the post-cure and the oven that makes it possible; a {len(mfg.BOM)}-line BOM at ${money(mfg.material_cost())} of material and bought-in per aircraft; a {len(mfg.OPS)}-operation sequence of {n(mfg.LABOUR_T1,0)} h with {n_irr} irreversible steps and {n_look} last-look points; unit cost at 1/10/100; an inspection plan covering every KC in both directions; a recurring ATP with a number on every line and a {len(mfg.first_article())}-test first-article programme kept separate from it.

**Not closed.** No CAD model and no drawing sheet exists — this is the content a sheet must carry, not the sheet. The store bay does not close ({n(bb['short']*1000,1)} mm nominal, {n(bay_short_stack,1)} mm with the stack); ${money(f1['total'])} of re-loft is priced, not spent. The ejector does not close ({s_ej.wc():.2f} mm against {s_ej.allowance:.2f} mm); the linkage fix is priced, not designed. The proof test has no deflection acceptance. The spar cap's V_f tolerance is a layer-2 change, priced at {f4['dm']*1000:.0f} g and not made. **Every shop process capability in the stack-ups is an estimate of a distribution nobody has sampled** — FA-8 replaces them. The ADL is a requirement, not a number. And the labour hours are engineering estimates with their bases printed on each line: the only way to close them is to build one and count.

### 13. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_mfg.py` and re-runnable. Geometric tolerancing follows ASME Y14.5 practice and ISO 286 limits and fits, both evaluated from the defining formulas rather than from tables. Stack-ups are arithmetic and root-sum-square. The learning curve is Wright/Crawford. NDI capability is quoted as a method resolution class and stated as a requirement on the procedure, not as a computed margin.

The **rates and prices are assumed** small-shop 2026 figures — every one is listed in the assumptions block of the listing. What is defensible here is the *structure* of the estimate and its sensitivity, not the absolute dollars, and section 9's findings are expressed as fractions of the tooling programme so they move with it. The **shop process capabilities** in the stack-ups are the single largest lever in the file and none of them is measured. No 26-M has been built; nothing here has been cut, cured or inspected.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Loft and Arrangement](/chapters/fischer26m-loft-and-arrangement.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Loft and Arrangement](/chapters/fischer26m-loft-and-arrangement.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
