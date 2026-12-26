#!/usr/bin/env python3
"""Generate out/pages_fischer26m_mass.md from fischer26m_mass.py.

Modelled on `gen_26m_sd_page.py`, with one deliberate difference: `OUT` is
resolved to an `out/` directory BESIDE the sources rather than to `../../out`,
so this generator writes to the right place when it is run standalone and needs
no shim from `build_all.py`.

`fischer26m_mass.py` costs about ninety seconds because it re-runs the whole
propulsion and mission chain at two masses and then iterates a resize. It is run
ONCE here — `capture()` takes its listing — and every number in the prose below
is then read out of the module's own caches and functions rather than recomputed,
which is both cheaper and the only way to guarantee the prose and the listing
agree. No figure on this page is typed.
"""
import io, math, os, sys, contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_mass as ms

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_mass.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ms.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def pc(x, d=1):
    """A fraction as a percentage, with an explicit sign."""
    return f"{x:+.{d}%}"


def rows_of(items, group):
    return [r for r in items if r[0] == group]


def group_table(items, group):
    """One markdown table body for a weight-statement group."""
    out = []
    for _g, name, m, a, src, basis in rows_of(items, group):
        out.append(f"| {name} | {n(m, 3)} | {n(a, 3)} | {n(m * a, 3)} | "
                   f"`{src}` | {basis} |")
    gm = ms.group_mass(group, items)
    gmom = sum(m * a for g, _, m, a, _, _ in items if g == group)
    out.append(f"| **{group} — group total** | **{n(gm, 3)}** | "
               f"**{n(gmom / gm, 3)}** | **{n(gmom, 3)}** | | |")
    return "\n".join(out)


def main():
    listing = capture()

    # ── everything below is read back out of the module, never recomputed by hand
    items = ms.statement()
    stmt_st = ms.envelope_stats(items)              # the envelope as the masses stand
    clo = ms._CACHE["closure"]                      # the adopted F1+F2+shift package
    clo_st = clo["stats"]
    adj = ms.adjudication()
    lad = dict((r[0], r) for r in adj["rows"])
    corr = dict((c[0], c) for c in ms.corrections())
    rz = ms._CACHE["resize"]
    l1env = ms.l1_envelope()
    deltas = ms.module_deltas()
    growth = ms.growth_by_module()
    recon = ms.reconciliation()
    parts, _claimed = ms.l1_parts()
    dc = ms.adoption_double_count()
    stmt_vlm = ms.envelope_stats(items, deps_da=pd.DEPS_DA_VLM)
    nte = ms.nte_budget()
    fc = ms.fuselage_check()
    struct = ms.structural_masses()
    bal = ms.balance_surfaces()
    sv = ms.servo_spec()

    m_old, m_new = ms.MTOW_L1, adj["m"]
    m_empty = ms.empty_mass()
    d_empty = m_empty - ms.M_EMPTY_L1

    # the closure loop: layer 2's own spar functions at both masses
    spar_old = ms.spar_at(m_old, w_mass=pd.WING_STRUCT_MASS)
    spar_new = ms.spar_at(m_new, a_cap=spar_old["spar"]["A_cap"])

    # the catapult, at both masses, on prop's actual blade
    g_old, g_new = ms.launch_gate(m_old), ms.launch_gate(m_new)
    ke0 = rz["ke0"]
    ke_new = ms.launch_ke(m_new, ms.S)
    nte_mtow = sum(r[2] for r in nte)
    ke_nte = ms.launch_ke(nte_mtow, ms.S)

    mi_old = ms.mission(m_old)          # the same mission at layer 1's mass
    h_old, _ = ms.ceiling(m_old)
    h_new, _ = ms.ceiling(m_new)
    roc0_old, _ = ms.best_roc(m_old, 0.0)
    roc0_new, _ = ms.best_roc(m_new, 0.0)
    roc3_old, _ = ms.best_roc(m_old, pd.CRUISE_ALT)
    roc3_new, _ = ms.best_roc(m_new, pd.CRUISE_ALT)
    vs_old = pd.stall_speed(m_old, pd.RHO_SL, ms.CLMAX)
    vs_new = pd.stall_speed(m_new, pd.RHO_SL, ms.CLMAX)

    o1, o5 = rz["frozen"], rz["big"]
    o2 = rz["adopted"]
    n_ok, _ = ms.stores_for_ke()

    cx = dict((c[0], c) for c in ms.corrections())
    cd0_l1, cd0_ms = cx["CD0, loaded"][2], cx["CD0, loaded"][3]
    cd0_cav = cx["  cav's own loaded polar"][3]
    ld_l1, ld_ms = cx["L/D max, loaded"][2], cx["L/D max, loaded"][3]
    ld_cav = 0.5 * math.sqrt(1 / (ms.polar(pd.V_CRUISE_DESIGN, pd.CRUISE_ALT,
                                           store_model="cav_pub")[1] * cd0_cav))
    sh_res = clo["shift"]
    slack_aft = ms.aft_mass_slack(items, sv["x_tail"])
    slack_aft_v = ms.aft_mass_slack(items, sv["x_tail"], deps_da=pd.DEPS_DA_VLM)
    nte_growth = sum(r[2] for r in nte) - sum(r[1] for r in nte)
    m_ke_gate = m_new * math.sqrt(ke0 / ke_new)

    basis_mix = []
    for b in ("CALCULATED", "CITED", "ESTIMATED", "ALLOCATED"):
        mb = sum(r[2] for r in items if r[5] == b and r[0] != "USEFUL LOAD")
        basis_mix.append((b, mb, mb / m_empty))
    soft = sum(mb for b, mb, _ in basis_mix if b in ("ESTIMATED", "ALLOCATED"))

    alt_gap = lad["D"][2] - lad["B"][2]
    gap = lad["F"][2] - lad["B"][2]
    eta_gap = lad["E"][2] - lad["D"][2]
    bsfc_gap = lad["F"][2] - lad["E"][2]

    ladder = "\n".join(
        f"| {tag} | {label} | **{km:,.0f} km** | `{src}` | {note} |"
        for tag, label, km, src, note in adj["rows"])

    corr_rows = "\n".join(
        f"| {name} | {unit} | {a_:,.4f} | {b_:,.4f} | "
        f"{('—' if a_ == 0 else pc(b_ / a_ - 1))} | `{src}` | {how} |"
        for name, unit, a_, b_, src, how in ms.corrections())

    l1_cal = "\n".join(f"| {label} | {m:,.2f} | {cg:.2%} |"
                       for label, m, cg, _x in l1env)
    new_env = "\n".join(
        f"| {label} | {m:,.2f} | {x:.3f} | {cg:.2%} | {ms.X_NP_L1 - cg:+.2%} | "
        f"{'OK' if ms.SM_GATE_LO <= ms.X_NP_L1 - cg else ('**UNSTABLE**' if ms.X_NP_L1 - cg < 0 else '**BELOW GATE**')} |"
        for label, m, cg, x in stmt_st["rows"])

    l1_aft = max(r[2] for r in l1env)
    why_of = {}
    for k, (mod, why) in ms.PART_OWNER.items():
        why_of.setdefault(mod, why)
    d_rows, d_sum = [], 0.0
    for mod in sorted(deltas):
        e = ms.single_module_envelope(mod)
        f_, a_ = min(r[2] for r in e), max(r[2] for r in e)
        d_sum += a_ - l1_aft
        d_rows.append(f"| `{mod}` | {f_:.2%} | {a_:.2%} | {a_ - l1_aft:+.2%} | "
                      f"{why_of.get(mod, '')} |")
    delta_rows = "\n".join(d_rows)

    growth_rows = "\n".join(
        f"| `{mod}` | {dm:+.3f} | {dm / m_old:+.2%} | {why} |"
        for mod, dm, why in sorted(growth, key=lambda r: -r[1]))

    recon_rows = "\n".join(
        f"| {r['key']} | {'**A**' if r['adopted'] else ''} | {r['m1']:.3f} | "
        f"{r['x1']:.3f} | {r['m3']:.3f} | {r['x3']:.3f} | **{r['dm']:+.3f}** | "
        f"{r['n']} | `{r['row']}` |"
        for r in sorted(recon, key=lambda r: -abs(r["dm"])))

    nte_rows = "\n".join(
        f"| {g} | {m:,.3f} | {t:,.3f} | {mar:,.3f} | {own} |"
        for g, m, t, mar, own in nte)

    opt_rows = "\n".join(
        f"| {label} | {S_:.3f} | {m_:,.2f} | {m_ / S_:.2f} | "
        f"{pd.stall_speed(m_, pd.RHO_SL, ms.CLMAX):.2f} | "
        f"{ms.launch_ke(m_, S_):,.0f} | {pc(ms.launch_ke(m_, S_) / ke0 - 1, 0)} | "
        f"{mi['radius_km']:,.0f} km | {es['sm_aft']:+.2%} |"
        for label, S_, m_, _n, mi, es, _ok, _okcg, _sh in rz["opts"])

    md = f"""<a id="fischer26m-mass"></a>
<!-- page: /chapters/fischer26m-mass-closure.html | slug: fischer26m-mass-closure -->

```yaml
id: "F.M-MASS"
title: Fischer 26-M — Weight, Balance and Design Closure
cluster: FISCHER26
source: /chapters/fischer26m-mass-closure.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.M-CAV", "F.M-AE", "F.M-IN", "F.M-DYN", "F.M-SYS", "F.M-REC", "F.M-PR", "F.M-LAM", "F.M", "F.1"]
related: ["F.M-MFG", "F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Weight, Balance and Design Closure

*Source page:* `/chapters/fischer26m-mass-closure.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-MASS

*Summary:* One consolidated group weight statement built by importing every mass the eleven other modules computed and reconciling it, part by part, against what layer 1 has since **adopted** from this same package — the defect this revision fixes is a feedback loop, not an arithmetic slip. The CG envelope and static margin are recomputed through layer 2's own release sequence at those masses and at both ends of the published neutral-point band; the performance chain is re-run at layer 1's derived cruise speed; the loaded drag polar and the `prop`/`sys` mission radius are settled; and a closure loop asks whether layer 2's spar, its V-n envelope and its catapult interface are still valid at the mass that results. Computed by `fischer26m_mass.py`; this page is generated from it.

> **KEY TAKEAWAY:** **The aeroplane closes, and the reason this page had to be rewritten is a feedback loop that closed while nobody was looking.** Layer 1 has ADOPTED this closure package — `lam`'s ply-built structure, `dyn`'s servos at the wing station, `flutter`'s balance lead on a {pd.BALANCE_HORN_ARM * 1000:.0f} mm horn, `rec`'s converged recovery system, the alternator upgrade this module invented, and a {pd.WING_X_SHIFT * 1000:.0f} mm aft wing station — all folded into the fourteen row *names* every downstream module reads. This module went on reading those rows as though they were still layer 1's original allowances and carried the same items **again** beside them: {n(dc['m'], 3)} kg counted twice, {n(dc['servo'], 3)} kg of it at x = {n(dc['x_servo'])} m rather than at the {n(pd.X_SERVO_WING)} m layer 1's own adoption had already moved it to, against a {n(dc['avionics'], 3)} kg wiring allowance subtracted twice the other way. Net **{dc['dmtow']:+.3f} kg of MTOW and {dc['dcg']:+.2%} of MAC on the aft CG limit**, and the balance verdict, the mission radius, the launch energy and the not-to-exceed table were all computed on it. Corrected, MTOW is **{n(ms.mtow(), 3)} kg** — layer 1's own {n(m_old, 3)} kg revised by {sum(r['dm'] for r in recon):+.3f} kg — the **CG envelope closes** on layer 2's neutral point ({stmt_st['sm_aft']:.2%} aft static margin against a {ms.SM_GATE_LO:.0%} gate) and misses by {(ms.SM_GATE_LO - stmt_vlm['sm_aft']) * 100:.2f} points on `cav`'s, the **catapult is met** ({ke_new:,.0f} J against layer 1's {ke0:,.0f} J), the **spar holds**, and the **loaded drag polar is settled in layer 1's favour**. The fix is not the subtraction. It is §1a: this module no longer *assumes* what layer 1 contains, it **decomposes** layer 1's rows into the parts layer 3 owns and the residual layer 1 still owns, carries each exactly once, and `selfcheck()` fails loudly if the composed statement with every layer-3 revision zeroed stops reproducing `pd.MTOW`, `sd.CG_FWD` and `sd.CG_AFT` exactly.

### 1. The group weight statement — every mass from the module that computed it

Datum is the nose tip, x positive aft. MAC leading edge at x = {n(ms.X_MAC_LE, 3)} m, MAC {n(ms.MAC, 3)} m. The structural masses are sourced **{struct['source']}**. The `basis` column is the point of the table: it says whether a line is a module's bottom-up calculation, a manufacturer's figure, a layer-1 layout estimate nothing has yet replaced, or an allocation with no design behind it at all.

**Structure**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
{group_table(items, "STRUCTURE")}

**Propulsion**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
{group_table(items, "PROPULSION")}

**Systems**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
{group_table(items, "SYSTEMS")}

**Recovery**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
{group_table(items, "RECOVERY")}

**Launch interface, payload provisions and useful load**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
{group_table(items, "LAUNCH INTERFACE")}
{group_table(items, "PAYLOAD PROVISIONS")}
{group_table(items, "USEFUL LOAD")}

| | Value |
|---|---|
| Empty mass, no fuel, no stores | **{n(m_empty)} kg** at {ms.empty_moment() / m_empty:.3f} m, CG {(ms.empty_moment() / m_empty - ms.X_MAC_LE) / ms.MAC:.1%} MAC |
| Operating empty, + reserve fuel | {n(m_empty + ms.rec.FUEL_RESERVE)} kg |
| **MTOW, mid load-out, {pd.STORES_N} × {pd.STORE_MASS:.1f} kg** | **{n(ms.mtow())} kg** |
| Wing loading | {n(ms.mtow() / ms.S)} kg/m² |

**Growth against layer 1.** Useful load is unchanged at {n(ms.group_mass('USEFUL LOAD', items))} kg, so every kilogramme of it is empty mass:

| | layer 1 | this file | delta |
|---|---|---|---|
| Empty mass | {n(ms.M_EMPTY_L1)} kg | {n(m_empty)} kg | **{d_empty:+.3f} kg, {pc(m_empty / ms.M_EMPTY_L1 - 1)}** |
| MTOW | {n(m_old)} kg | {n(ms.mtow())} kg | **{ms.mtow() - m_old:+.3f} kg, {pc(ms.mtow() / m_old - 1)}** |
| Wing loading | {n(m_old / ms.S)} kg/m² | {n(ms.mtow() / ms.S)} kg/m² | {pc(ms.mtow() / m_old - 1)} |
| Empty fraction of MTOW | {ms.M_EMPTY_L1 / m_old:.1%} | {m_empty / ms.mtow():.1%} | |

### 1a. The adoption ledger — what layer 1 already holds

This is the section the rest of the page depends on, and the one that did not exist when this module was written. Layer 1's {len(pd.MASS_ITEMS)} rows decompose into **{len(recon)} parts**, {sum(1 for r in recon if r['adopted'])} of them layer-3 items layer 1 has folded into a row of its own (marked **A**) and {sum(1 for r in recon if not r['adopted'])} of them layer 1's own remaining content. Every part is built from a `pd` symbol, so the decomposition moves when layer 1 moves; where a row is a rollup, the parts layer 3 owns are subtracted **by mass and by moment** and the remainder is derived rather than retyped. Each line of the statement above supersedes exactly one part, so the "revision" column is the only mass this module adds to layer 1:

| Part | A | layer 1 kg | arm m | this file kg | arm m | revision | lines | layer-1 row |
|---|---|---|---|---|---|---|---|---|
{recon_rows}
| **— total** | | **{sum(r['m1'] for r in recon):.3f}** | | **{sum(r['m3'] for r in recon):.3f}** | | **{sum(r['dm'] for r in recon):+.3f}** | | |

**Where the revision is,** by the module that owns it. This is *not* the eight-module growth stack this page used to print: layer 1 has adopted that growth and it is inside `M_EMPTY_L1`. What is left is the residual between each module's **live** calculation and the figure layer 1 restated from it, two orders of magnitude smaller and far more interesting:

| Module | delta kg | % of layer-1 MTOW | What it is |
|---|---|---|---|
{growth_rows}
| **TOTAL** | **{sum(dm for _, dm, _ in growth):+.3f}** | **{sum(dm for _, dm, _ in growth) / m_old:+.2%}** | |

**The two double-counts.** The first is *within* layer 3 and is avoided: `flutter`'s bottom-up wing carries {ms.flut.SERVO_MASS * 2 * 1000:.0f} g of aileron servo inside the wing box while `dyn` sizes the same servos properly, and adding the two statements as published would count them twice. It does not arise because `lam` is present and its ply-built wing — {n(struct['wing'])} kg — contains no servo at all, so the servos are carried once, under systems, at `dyn`'s sized {n(sv['m_tot'], 3)} kg.

The second is *between* layers, and this module committed it. Layer 1's `fuselage structure` row now contains the elevator and rudder servos at the wing station and its `engine + ignition` row contains the alternator upgrade — both stated in the rows' own notes — and this module carried them again: **{n(dc['m'], 3)} kg twice**, {n(dc['servo'], 3)} kg of it at the empennage station layer 1's adoption had already vacated, plus {n(dc['avionics'], 3)} kg lost the other way to a wiring allowance subtracted twice. It is the cross-audit's finding B3 arriving from the opposite side: five modules once each added mass to an un-revised baseline, and now one module adds mass to a baseline that has been revised. Subtracting the kilogramme would fix the instance and leave the class alive.

> **THE GUARD.** `selfcheck()` asserts that all {len(pd.MASS_ITEMS)} layer-1 rows are claimed by exactly one part list; that every decomposed row's parts sum back to its mass *and* its moment-weighted arm; that every derived residual equals the `pd` constant that names it; that every part is carried by at least one line of this statement; and that the composed statement **with every layer-3 revision set to zero** reproduces `pd.MTOW` = {n(m_old, 3)} kg and `sd.CG_FWD` / `sd.CG_AFT` to machine precision. The next upstream adoption that changes what a row contains stops this file rather than being published as growth.

**Basis mix — how much of the empty mass has a design behind it:**

| Basis | kg | % of empty mass |
|---|---|---|
""" + "\n".join(f"| {b} | {n(mb, 3)} | {f:.1%} |" for b, mb, f in basis_mix) + f"""

**{n(soft)} kg of the empty mass — {soft / m_empty:.0%} — is still a layout estimate or a bare allocation, and none of it is structure.** That is the change: `lam` now closes a {len(fc['items'])}-item fuselage as well as the wing and the empennage, so all three structural rows are built-up laminate and each comes back within a few per cent of the figure layer 1 restated from it (wing {struct['wing'] / pd.WING_BOX_MASS:.2f}×, fuselage {struct['fuse'] / ms.l1_part('fuselage shell')[0]:.2f}×, empennage {struct['tail'] / pd.TAIL_STRUCT_MASS:.2f}×). What is left un-designed is the RF mast cluster, the avionics box, the release gear, the catapult shoe, the propeller and the alternator this module allocated — and none of those is where a light aeroplane usually dies.

### 2. The CG envelope — this is what breaks

Neutral point **{ms.X_NP_L1:.1%} MAC**, imported from `sd.neutral_point()`: no lifting surface has moved, so it is unchanged. Release order is layer 1's adopted aft-pair-first sequence. Layer 2's own verdict band on the static margin is {ms.SM_GATE_LO:.0%} to {ms.SM_GATE_HI:.0%} of MAC.

**Calibration first.** Feeding layer 1's own mass items through this file's machinery must reproduce layer 2's published envelope, and it does — to machine precision, which `selfcheck()` asserts rather than assumes:

| State | kg | CG %MAC |
|---|---|---|
{l1_cal}
| **envelope** | | **{min(c for _, _, c, _ in l1env):.2%} to {max(c for _, _, c, _ in l1env):.2%}** |

Layer 2 publishes CG_FWD {sd.CG_FWD:.2%} / CG_AFT {sd.CG_AFT:.2%}; the residual is {max(abs(min(c for _, _, c, _ in l1env) - sd.CG_FWD), abs(max(c for _, _, c, _ in l1env) - sd.CG_AFT)):.1e}.

**Now the same machinery with every layer-3 mass at the station layer 1 has adopted for it:**

| State | kg | x_cg m | CG %MAC | Static margin | |
|---|---|---|---|---|---|
{new_env}
| **envelope** | | | **{stmt_st['fwd']:.2%} to {stmt_st['aft']:.2%}** | **{stmt_st['sm_fwd']:.2%} to {stmt_st['sm_aft']:.2%}** | |

The forward limit moves {stmt_st['fwd'] - sd.CG_FWD:+.2%} of MAC and the aft limit {stmt_st['aft'] - sd.CG_AFT:+.2%}.

**The neutral point is a band, and layer 1 sized the wing shift on its bad end.** Layer 2 publishes the handbook downwash gradient; `cav` solves the same gradient on a vortex lattice and puts the neutral point {ms.X_NP_L1 - ms.np_of_shift(0.0, pd.DEPS_DA_VLM):.2%} of MAC further forward. Layer 1 sizes its adopted {pd.WING_X_SHIFT * 1000:.0f} mm shift against `cav`'s end **on purpose**, calling the band "a live disagreement, not a margin", and rounds {pd.wing_shift_to_close(deps_da=pd.DEPS_DA_VLM) * 1000:.1f} mm up to {pd.WING_X_SHIFT * 1000:.0f} mm of layout to buy margin. A verdict quoted on the optimistic end would not be comparable with that, so both are given:

| Downwash gradient | dε/dα | Neutral point | SM fwd | SM aft | |
|---|---|---|---|---|---|
| Layer 2, handbook form | {2 * sd.wing_lift_slope() / (math.pi * sd.AR):.4f} | {stmt_st['x_np']:.2%} | {stmt_st['sm_fwd']:.2%} | **{stmt_st['sm_aft']:.2%}** | OK |
| `cav`, vortex lattice | {pd.DEPS_DA_VLM:.4f} | {stmt_vlm['x_np']:.2%} | {stmt_vlm['sm_fwd']:.2%} | **{stmt_vlm['sm_aft']:.2%}** | {'OK' if stmt_vlm['sm_aft'] >= ms.SM_GATE_LO else 'BELOW GATE'} |

> **THE ENVELOPE CLOSES ON LAYER 2'S NEUTRAL POINT AND MISSES ON `cav`'s.** {stmt_st['sm_aft']:.2%} of MAC against the {ms.SM_GATE_LO:.0%} gate on the handbook gradient, {stmt_vlm['sm_aft']:.2%} on the vortex-lattice one — {(ms.SM_GATE_LO - stmt_vlm['sm_aft']) * 100:.2f} points short. The rounding layer 1 built in was {(pd.WING_X_SHIFT - pd.wing_shift_to_close(deps_da=pd.DEPS_DA_VLM)) * 1000:.1f} mm and this statement spends it: the revision in §1a is only {sum(r['dm'] for r in recon):+.3f} kg of *mass* but it moves the aft CG limit {stmt_st['aft'] - l1_aft:+.2%} of MAC, because what it revises — the empennage boxes and the converged recovery system — sits behind the CG. Closing `cav`'s end again costs a further **{sh_res * 1000:.1f} mm** of wing station or **{ms.ballast_to_close(items, deps_da=pd.DEPS_DA_VLM) * 1000:.0f} g** of nose ballast. It is written up as a requirement on layer 1 (R-MASS-CG) and is **not** taken by changing anything in this module.

**Why the revisions do not add.** Each module's revision, taken alone against layer 1's aft limit of {l1_aft:.2%}:

| Module | CG fwd | CG aft | Δ(aft) | What moves |
|---|---|---|---|---|
{delta_rows}
| **sum of the eight, taken one at a time** | | | **{d_sum:+.2%}** | |
| **ACTUAL combined** | | | **{stmt_st['aft'] - l1_aft:+.2%}** | |

They differ by {abs(d_sum - (stmt_st['aft'] - l1_aft)):.2%} of MAC because CG is a mass-weighted mean, not a sum: each module's revision is divided by a denominator the others have already moved. The differences are small *now* only because layer 1 has adopted the package; before it did, this same table showed five modules each concluding on its own that the envelope still closed while the composed statement was statically unstable. The only way to get it right is to build one statement, take the moment once, and decompose what the upstream statement already holds before adding to it.

#### 2b. The closure package — adopted upstream, priced here by reverting it

This module sized four fixes for a CG envelope that did not close and published F1 + F2 + a wing-station shift as the least-disturbance package. **Layer 1 has adopted all three.** `pd.X_SERVO_WING` carries the elevator and rudder servos at the wing carry-through frame, `pd.BALANCE_HORN_ARM` is {pd.BALANCE_HORN_ARM * 1000:.0f} mm, and `pd.WING_X_SHIFT` is {pd.WING_X_SHIFT * 1000:.0f} mm aft. They are therefore *in* the statement above, and the only honest way to say what each is worth is to take it out again and look. Every row below is a reversion, not a proposal; the residual-shift column is the **further** aft wing station that reversion would need on top of the {pd.WING_X_SHIFT * 1000:.0f} mm already taken, sized on `cav`'s downwash gradient:

| Configuration | MTOW kg | CG aft | SM aft | Residual shift |
|---|---|---|---|---|
| **F0 — the statement as it stands, all three adopted** | **{stmt_st['mtow']:.2f}** | **{stmt_st['aft']:.2%}** | **{stmt_st['sm_aft']:+.2%}** | **{sh_res * 1000:.1f} mm** |
| F1 reverted — servos back at `dyn`'s empennage station | {ms.envelope_stats(ms.variant(items, servos_aft=True))['mtow']:.2f} | {ms.envelope_stats(ms.variant(items, servos_aft=True))['aft']:.2%} | {ms.envelope_stats(ms.variant(items, servos_aft=True))['sm_aft']:+.2%} | {ms.wing_shift_to_close(ms.variant(items, servos_aft=True), deps_da=pd.DEPS_DA_VLM) * 1000:.1f} mm |
| F2 reverted — balance horns back to {ms.BALANCE_ARM_F0 * 1000:.0f} mm | {ms.envelope_stats(ms.variant(items, balance_arm=ms.BALANCE_ARM_F0))['mtow']:.2f} | {ms.envelope_stats(ms.variant(items, balance_arm=ms.BALANCE_ARM_F0))['aft']:.2%} | {ms.envelope_stats(ms.variant(items, balance_arm=ms.BALANCE_ARM_F0))['sm_aft']:+.2%} | {ms.wing_shift_to_close(ms.variant(items, balance_arm=ms.BALANCE_ARM_F0), deps_da=pd.DEPS_DA_VLM) * 1000:.1f} mm |
| F1 and F2 both reverted | {ms.envelope_stats(ms.variant(items, servos_aft=True, balance_arm=ms.BALANCE_ARM_F0))['mtow']:.2f} | {ms.envelope_stats(ms.variant(items, servos_aft=True, balance_arm=ms.BALANCE_ARM_F0))['aft']:.2%} | {ms.envelope_stats(ms.variant(items, servos_aft=True, balance_arm=ms.BALANCE_ARM_F0))['sm_aft']:+.2%} | {ms.wing_shift_to_close(ms.variant(items, servos_aft=True, balance_arm=ms.BALANCE_ARM_F0), deps_da=pd.DEPS_DA_VLM) * 1000:.1f} mm |
| F3 — never adopted: recovery pack forward to the spar frame | {ms.envelope_stats(ms.variant(items, chute_x=ms.rec.X_HP_FWD))['mtow']:.2f} | {ms.envelope_stats(ms.variant(items, chute_x=ms.rec.X_HP_FWD))['aft']:.2%} | {ms.envelope_stats(ms.variant(items, chute_x=ms.rec.X_HP_FWD))['sm_aft']:+.2%} | 0.0 mm |
| F4 — nose ballast at x 0.10 m instead of more wing shift | {stmt_st['mtow'] + ms.ballast_to_close(items, deps_da=pd.DEPS_DA_VLM):.2f} | {ms.envelope_stats(ms.variant(items, ballast=ms.ballast_to_close(items, deps_da=pd.DEPS_DA_VLM)), deps_da=pd.DEPS_DA_VLM)['aft']:.2%} | {ms.SM_GATE_LO:+.2%} | 0.0 mm — **{ms.ballast_to_close(items, deps_da=pd.DEPS_DA_VLM) * 1000:.0f} g of lead** |

F1 was free and `dyn` recommended it itself: {sum(sv['spec'][k]['mass'] * sv['spec'][k]['n'] for k in ('elevator', 'rudder')) * sv['k'] * 1000:.0f} g from x {sv['x_tail']:.2f} to {sv['x_wing']:.2f} m at the cost of two pushrods, and reverting it costs {ms.envelope_stats(ms.variant(items, servos_aft=True))['aft'] - stmt_st['aft']:+.2%} of MAC. F2 was free and *saved* mass — the balance lead is m = S_β/r, so halving the arm doubles it, {n(sum(r['n'] * r['m_horn'] for r in bal))} → {n(sum(r['n'] * r['S'] / ms.BALANCE_ARM_F0 for r in bal))} kg. What is still assumed about F2 is that the horn is buildable: the fixed-surface cove is only {min(r['cove'] for r in bal) * 1000:.0f}–{max(r['cove'] for r in bal) * 1000:.0f} mm, so all three horns are **external** and streamlined, and their own drag and mass are not in this statement. **F3 remains unadopted**: moving the canopy and the mortar onto the spar frame invalidates `rec`'s bridle hang geometry, its mortar reaction path and its pack-volume closure.

| | CG fwd | CG aft | SM fwd | SM aft |
|---|---|---|---|---|
| Layer 1 as published | {sd.CG_FWD:.2%} | {sd.CG_AFT:.2%} | {ms.X_NP_L1 - sd.CG_FWD:.2%} | {ms.X_NP_L1 - sd.CG_AFT:.2%} |
| This statement, as it stands | {stmt_st['fwd']:.2%} | {stmt_st['aft']:.2%} | {stmt_st['sm_fwd']:.2%} | **{stmt_st['sm_aft']:.2%}** |
| — the same, on `cav`'s downwash | | | {stmt_vlm['sm_fwd']:.2%} | **{stmt_vlm['sm_aft']:.2%}** |
| **With the residual {sh_res * 1000:.1f} mm shift** | **{clo_st['fwd']:.2%}** | **{clo_st['aft']:.2%}** | **{clo_st['sm_fwd']:.2%}** | **{clo_st['sm_aft']:.2%}** |
| — the same, on `cav`'s downwash | | | {ms.envelope_stats(items, sh_res, deps_da=pd.DEPS_DA_VLM)['sm_fwd']:.2%} | **{ms.envelope_stats(items, sh_res, deps_da=pd.DEPS_DA_VLM)['sm_aft']:.2%}** |

MTOW **{n(clo_st['mtow'], 3)} kg** ({pc(clo_st['mtow'] / m_old - 1, 2)} on layer 1). **{'ENVELOPE CLOSES on both ends of the neutral-point band' if clo_st['closes'] else 'STILL DOES NOT CLOSE'}.** The residual shift is not free: the tail arm falls {n(ms.L_TAIL, 4)} → {n(ms.L_TAIL - sh_res, 4)} m and the effective tail volume coefficient {pd.VH_EFF:.4f} → {pd.S_HT * (ms.L_TAIL - sh_res) / (ms.S * ms.MAC):.4f}, so the neutral point comes forward with it and gives back part of what the shift buys. That is why it is a bisection and not a subtraction.

**And the slack that is left is the finding.** How much *more* mass the composed statement can absorb at a given station before layer 2's aft gate is lost:

| Station | on layer 2's neutral point | on `cav`'s |
|---|---|---|
| At the empennage, x = {sv['x_tail']:.2f} m | {slack_aft:.3f} kg | {slack_aft_v:.3f} kg |
| At the recovery frame, x = {ms.rec.X_HP_AFT:.2f} m | {ms.aft_mass_slack(items, ms.rec.X_HP_AFT):.3f} kg | {ms.aft_mass_slack(items, ms.rec.X_HP_AFT, deps_da=pd.DEPS_DA_VLM):.3f} kg |
| At the wing carry-through, x = {pd.X_SERVO_WING:.2f} m | {ms.aft_mass_slack(items, pd.X_SERVO_WING):.3f} kg | {ms.aft_mass_slack(items, pd.X_SERVO_WING, deps_da=pd.DEPS_DA_VLM):.3f} kg |

Layer 1 asks the same question of its own statement — `pd.aft_mass_slack()` gives {pd.aft_mass_slack(sv['x_tail']):.3f} kg at the empennage on the handbook neutral point and {pd.aft_mass_slack(sv['x_tail'], deps_da=pd.DEPS_DA_VLM):.3f} kg on `cav`'s — and the composed statement has less, because the §1a revision lands aft. Either way **this is a CG budget of a few hundred grammes at the back of the aeroplane, against a not-to-exceed table that allows {nte_growth:.2f} kg of growth.** The balance, not the mass, is what runs out first, and no weight-control plan that tracks kilogrammes alone will see it coming.

### 3. Performance re-baselined — every layer-3 correction at once

Each corrected coefficient is read back from the module that computed it, not restated here:

| Quantity | Unit | layer 1 | corrected | change | src | How |
|---|---|---|---|---|---|---|
{corr_rows}

#### 3b. The mission radius — a corroboration, not the conflict it was

Two modules published different mission radii for the same aircraft and both said they had charged the alternator, and this section existed to say which was right. They have since moved a long way towards each other: `prop`'s mission now closes at layer 1's **derived** cruise speed of {n(pd.V_CRUISE_DESIGN, 2)} m/s rather than at the {pd.V_CRUISE_DESIGN_L1:.0f} m/s layer 1 used to *require* and cannot hold at the re-baselined mass, and layer 1 has adopted `prop`'s propeller efficiency and its part-load BSFC. `prop` publishes **{lad['F'][2]:.0f} km** and `sys` **{lad['B'][2]:.0f} km** — {abs(lad['F'][2] - lad['B'][2]) / lad['B'][2]:.1%} apart on two entirely different methods. The ladder below is still run rung by rung, because proving a corroboration takes the same work as settling a conflict:

| | Step | Radius | Source | Note |
|---|---|---|---|---|
{ladder}

**The alternator is confirmed.** Rungs B and D are the two modules' own answers to the same question — layer 1's coefficients with the alternator charged — and they differ by {abs(alt_gap):.0f} km, {abs(alt_gap) / lad['B'][2]:.1%}, with `sys` closing Breguet and scaling it by the shaft-power split while `prop` integrates the burn against a BEMT propeller map. Layer 1's un-charged {lad['A'][2]:.0f} km is high by {1 - lad['B'][2] / lad['A'][2]:.0%}. Of what remains, the BEMT propeller is worth {eta_gap:+.0f} km at this cruise speed — essentially nothing, because the derived speed sits close to where the blade was trimmed — and the Willans-line BSFC {bsfc_gap:+.0f} km.

**What neither of them does** is the whole of this module's correction. Both compute radius as range/2 on the loaded polar, which this aircraft does not fly: it drops {pd.STORE_MASS_TOTAL:.0f} kg, {pd.STORE_MASS_TOTAL / m_new:.0%} of its mass, at the turn and opens four cavities doing it. Integrated as two legs with the release between them the answer is {lad['K'][2] - lad['J'][2]:+.0f} km **better** than the range/2 convention ({lad['K'][2] / lad['J'][2] - 1:+.0%}), because the induced-drag saving on a leg flown that much lighter beats the open-bay parasite drag. The mass correction is now nearly nil — rung J is {lad['J'][2] - lad['I'][2]:+.0f} km for the {m_new - m_old:+.2f} kg this statement revises layer 1 by — and so is the store-drag correction ({lad['I'][2] - lad['H'][2]:+.0f} km, {lad['M'][2] - lad['K'][2]:+.0f} km if `cav`'s own double-charged polar is used instead; see U-4).

> **PUBLISHED FIGURE: mission radius {lad['K'][2]:.0f} km** — at {n(m_new)} kg with {n(pd.FUEL_MASS)} kg of fuel, {pd.STORES_N} × {pd.STORE_MASS:.1f} kg released at the turn, {ms.LOITER_S / 60:.0f} min on task and a {ms.RESERVE_FRAC:.0%} reserve, cruising at the derived {n(pd.V_CRUISE_DESIGN, 2)} m/s at {pd.CRUISE_ALT:,.0f} m. Outbound {adj['best']['d_out_km']:.0f} km on {n(adj['best']['f_out'])} kg, return {adj['best']['d_back_km']:.0f} km on {n(adj['best']['f_back'])} kg — {adj['best']['f_out'] / adj['best']['f_back'] - 1:+.0%} fuel for the same distance. Total endurance {n(adj['best']['endurance_h'])} h. Against layer 1's published {lad['A'][2]:.0f} km: {pc(lad['K'][2] / lad['A'][2] - 1, 0)}.

**It is a band, not a point.** Rung L is the same mission on layer 1's own conservative BSFC of {pd.ENG_BSFC_CONS:.2f} kg/kWh instead of the {corr['BSFC at the cruise load'][3]:.3f} its Willans line gives: **{lad['L'][2]:.0f} km**. That one assumption is worth {lad['K'][2] - lad['L'][2]:.0f} km — {lad['K'][2] / lad['L'][2] - 1:.0%} — which is larger than every other correction in the ladder put together, and `prop` says plainly that its Willans line rests on an assumed fmep. Until there is a dyno the honest statement is **{lad['L'][2]:.0f}–{lad['K'][2]:.0f} km**, and a dyno map is the single highest-value test in the package: it is worth {lad['K'][2] - lad['L'][2]:.0f} km of published radius.

#### 3c. The loaded drag polar — settled, in layer 1's favour

The design report lists the loaded polar as the one genuinely unresolved disagreement in the package and assigns it here. It is the same class of defect as the mass double-count, and it resolves the same way.

`cav.drag_polar_corrected(state='loaded')` builds the loaded polar as `pd.drag_polar(..., stores=False)` plus a built-up installed-store term. When `cav` was written, layer 1's `stores=False` branch was a *clean* airframe. Layer 1 has since adopted `cav`'s own finding F-04, and that branch now carries `pd.CD_BAY_OPEN` = {pd.CD_BAY_OPEN:.5f} **and** `loft`'s recess wetted area. So `cav`'s loaded polar charges four open cavities on four bays it then fills with stores, plus the wetted area of the recesses those stores are plugging. In the empty-bay state it is worse: `cav` adds {pd.STORES_N} × dCD0 = {pd.STORES_N * ms.cav.cavity_drag_empty(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)['dCD0']:.5f} on top of a clean polar that already contains `pd.CD_BAY_OPEN` = {pd.CD_BAY_OPEN:.5f} — and those two *are* the same number to three figures.

| Loaded polar at {n(pd.V_CRUISE_DESIGN, 2)} m/s, {pd.CRUISE_ALT:,.0f} m | CD0 | L/D max |
|---|---|---|
| Layer 1's build-up, as it now stands | {cd0_l1:.5f} | {ld_l1:.2f} |
| **This module, layer 1's build-up + `cav`'s live store term** | **{cd0_ms:.5f}** | **{ld_ms:.2f}** |
| `cav.drag_polar_corrected()` as published | {cd0_cav:.5f} | {ld_cav:.2f} |

**Layer 1 is right, and the difference was never a modelling disagreement.** {ms.polar(pd.V_CRUISE_DESIGN, pd.CRUISE_ALT, store_model='cav_pub')[3].get('open bays', 0.0):.5f} of the gap is the double-charged bays, {ms.polar(pd.V_CRUISE_DESIGN, pd.CRUISE_ALT, store_model='cav_pub')[3]['fuselage'] - ms.polar(pd.V_CRUISE_DESIGN, pd.CRUISE_ALT, store_model='l1')[3]['fuselage']:.5f} is the double-charged recess wetted area, and the cooling and protuberance terms that scale off the clean total carry the rest. What survives is {cd0_ms - cd0_l1:+.5f} in CD0 — {cd0_ms / cd0_l1 - 1:+.2%} — which is `cav`'s live installed-store coefficient against the value layer 1 restated from it, and that is a rounding. There is a third, quieter half to this: `loft._layer1_geometry()` substitutes `pd.SWET_FUSE` / `D_FUSE_EQ` / `L_FUSE`, and layer 1 no longer reads any of them in `drag_polar()` — it has adopted `loft`'s mesh-integrated figures as constants of its own. The hook is a **no-op**, and every caller that used it to build a "layer 1 box" comparison was silently comparing layer 1 with itself. Restored properly, `loft`'s geometry is worth {ld_ms / (0.5 * math.sqrt(1 / (ms.polar(pd.V_CRUISE_DESIGN, pd.CRUISE_ALT, store_model='l1', geom='l1box')[1] * ms.polar(pd.V_CRUISE_DESIGN, pd.CRUISE_ALT, store_model='l1', geom='l1box')[0]))) - 1:+.1%} of cruise L/D. Both are written up as U-4 and U-5; neither `cav` nor `loft` is edited here.

### 4. The flight envelope at the new mass

The same function evaluated at {n(m_old)} kg and at {n(m_new)} kg, on the corrected polar in both columns, so the column difference is mass alone:

| Quantity | Unit | at {n(m_old)} | at {n(m_new)} | change |
|---|---|---|---|---|
| Wing loading | kg/m² | {n(m_old / ms.S)} | {n(m_new / ms.S)} | {pc(m_new / m_old - 1)} |
| Stall speed, sea level | m/s | {n(vs_old)} | {n(vs_new)} | {pc(vs_new / vs_old - 1)} |
| Catapult exit speed, 1.2 V_s | m/s | {n(g_old['v_exit'])} | {n(g_new['v_exit'])} | {pc(g_new['v_exit'] / g_old['v_exit'] - 1)} |
| **Catapult kinetic energy** | J | **{g_old['ke']:,.0f}** | **{g_new['ke']:,.0f}** | **{pc(g_new['ke'] / g_old['ke'] - 1)}** |
| Launch thrust at exit speed | N | {n(g_old['T'])} | {n(g_new['T'])} | {pc(g_new['T'] / g_old['T'] - 1)} |
| **Launch T/W** | — | **{n(g_old['tw'], 3)}** | **{n(g_new['tw'], 3)}** | {pc(g_new['tw'] / g_old['tw'] - 1)} |
| Climb gradient at release | — | {n(g_old['grad'], 3)} | {n(g_new['grad'], 3)} | {pc(g_new['grad'] / g_old['grad'] - 1)} |
| Best rate of climb, sea level | m/s | {n(roc0_old)} | {n(roc0_new)} | {pc(roc0_new / roc0_old - 1)} |
| Best rate of climb, {pd.CRUISE_ALT:,.0f} m | m/s | {n(roc3_old)} | {n(roc3_new)} | {pc(roc3_new / roc3_old - 1)} |
| Ceiling, RoC = {ms.ROC_CEILING:.1f} m/s | m | {h_old:,.0f} | {h_new:,.0f} | {pc(h_new / h_old - 1)} |
| Mission radius, out and back | km | {mi_old['radius_km']:,.0f} | {adj['best']['radius_km']:,.0f} | {pc(adj['best']['radius_km'] / mi_old['radius_km'] - 1)} |
| Cruise endurance | h | {n(mi_old['endurance_h'])} | {n(adj['best']['endurance_h'])} | {pc(adj['best']['endurance_h'] / mi_old['endurance_h'] - 1)} |

> **THE CATAPULT GATE STILL FAILS — at layer 1's own mass.** Layer 1 states T/W ≥ {ms.CAT_TW_GATE:.2f} at launch mass and publishes it as a pass. On `prop`'s actual propeller at the {n(g_new['v_exit'], 1)} m/s exit speed the thrust is {n(g_new['T'], 1)} N and T/W is {n(g_new['tw'], 3)} — a {1 - g_new['tw'] / ms.CAT_TW_GATE:.0%} shortfall. It fails at {n(m_old)} kg (T/W {n(g_old['tw'], 3)}) as well, before any layer-3 revision at all, so this is not a mass-growth finding: it is a criterion applied to an actuator-disc thrust that `prop`'s blade does not produce. `prop`'s reading — that a static T/W gate is the wrong criterion for an aircraft that leaves the rail already flying at 1.2 V_s, and that the right one is a climb gradient at release — is sound, and on that criterion the gradient is {n(g_new['grad'], 3)}. But layer 1's own published gate is not met, and the ledger has to say so. (U-3.)

**The launch ENERGY, by contrast, is met, and that is a change this revision makes.** Energy goes as m·V_exit² and V_exit as √(m/(S·CL_max)), so it goes as **m²/S**. This page used to publish the launcher as the binding constraint — {pc(ms.adoption_double_count()['dmtow'] / m_old, 1)} over the rail on a mass that was {n(ms.adoption_double_count()['dmtow'], 2)} kg too heavy, and that mass was the cross-layer double-count §1a now prevents. At the corrected mass the requirement is {ke_new:,.0f} J against the {ke0:,.0f} J layer 1's own mass implies, {pc(ke_new / ke0 - 1, 2)}, and **nothing has to be bought**. The exponent has not gone away: the rail is reached again at {n(m_ke_gate)} kg, only {m_ke_gate - m_new:+.2f} kg away, against a not-to-exceed table that allows {nte_growth:.2f} kg. The launcher is not the constraint today and it is the first thing the growth allowance breaks — which is why the requirement in §6 is written at the NTE mass and not at today's.

### 5. The closure loop — is layer 2's structure still valid?

Layer 2 sized the wing at {n(m_old)} kg. Everything below is **layer 2's own function** re-run at {n(m_new)} kg, with layer 2 itself unmodified: `sd.MTOW` and `sd.W_MASS_FRAC` are substituted for the duration of the call and put back.

| Quantity | Unit | at {n(m_old)} | at {n(m_new)} | change |
|---|---|---|---|---|
| Gust load factor at V_c | g | {n(spar_old['lim']['n_vc'], 3)} | {n(spar_new['lim']['n_vc'], 3)} | {pc(spar_new['lim']['n_vc'] / spar_old['lim']['n_vc'] - 1)} |
| Positive limit load factor | g | {n(spar_old['n_pos'], 3)} | {n(spar_new['n_pos'], 3)} | {pc(spar_new['n_pos'] / spar_old['n_pos'] - 1)} |
| Negative limit load factor | g | {n(spar_old['lim']['n_neg'], 3)} | {n(spar_new['lim']['n_neg'], 3)} | {pc(spar_new['lim']['n_neg'] / spar_old['lim']['n_neg'] - 1)} |
| Ultimate root bending moment | N·m | {n(spar_old['M_ult'], 1)} | {n(spar_new['M_ult'], 1)} | {pc(spar_new['M_ult'] / spar_old['M_ult'] - 1)} |
| Ultimate root shear | N | {n(spar_old['V_ult'], 1)} | {n(spar_new['V_ult'], 1)} | {pc(spar_new['V_ult'] / spar_old['V_ult'] - 1)} |
| **Cap area required** | mm² | **{n(spar_old['spar']['A_cap'] * 1e6, 1)}** | **{n(spar_new['spar']['A_cap'] * 1e6, 1)}** | **{pc(spar_new['spar']['A_cap'] / spar_old['spar']['A_cap'] - 1)}** |
| Web thickness required | mm | {n(spar_old['spar']['t_web'] * 1000, 3)} | {n(spar_new['spar']['t_web'] * 1000, 3)} | {pc(spar_new['spar']['t_web'] / spar_old['spar']['t_web'] - 1)} |
| Tip deflection, spar re-sized at that mass | mm | {n(spar_old['defl'] * 1000, 1)} | {n(spar_new['defl'] * 1000, 1)} | {pc(spar_new['defl'] / spar_old['defl'] - 1)} |
| Tip deflection, layer 2's as-sized cap | mm | {n(spar_old['defl'] * 1000, 1)} | {n(spar_new['defl_as_sized'] * 1000, 1)} | {pc(spar_new['defl_as_sized'] / spar_old['defl'] - 1)} |
| — against layer 2's allowable | mm | {n(spar_old['defl_limit'] * 1000, 1)} | {n(spar_new['defl_limit'] * 1000, 1)} | |
| Spar driver | — | {spar_old['spar']['driver']} | {spar_new['spar']['driver']} | |

**The gust relief, and why the answer is small.** Layer 2's positive limit is gust-critical at {n(sd.N_LIMIT_POS, 3)} g — it fell there from the manoeuvre minimum when the wing loading rose with the re-baselined mass — and stays gust-critical at {n(spar_new['n_pos'], 3)} g. n at V_c moves {n(spar_old['lim']['n_vc'], 3)} → {n(spar_new['lim']['n_vc'], 3)} g in the *opposite* direction to the mass, because the discrete-gust mass parameter μ_g goes as wing loading and the alleviation factor k_g rises with it: a heavier aeroplane on the same wing responds *less* to the same gust. That is why the ultimate root moment moves {pc(spar_new['M_ult'] / spar_old['M_ult'] - 1, 2)} for a {pc(m_new / m_old - 1, 2)} change of mass rather than tracking it. The mass change is small here because the composed statement is a **revision** of layer 1's rather than a stack of deltas on top of it, and §1a is why; the mechanism is stated anyway, because it is what makes the answer robust to the growth §7 budgets.

**The spar holds.** The cap area layer 2 sized, {n(spar_old['spar']['A_cap'] * 1e6, 0)} mm², is still what the new mass asks for ({n(spar_new['spar']['A_cap'] * 1e6, 0)} mm², {pc(spar_new['spar']['A_cap'] / spar_old['spar']['A_cap'] - 1, 1)}), because the sizing is {spar_new['spar']['driver']}-driven and that criterion is a deflection limit the reduced gust factor holds down. **The spar is not the thing the mass growth breaks.**

### 6. The resize — what it would take to put the launch energy back

Layer 1 sizes the wing from the catapult and says so. Composing its own two relations gives KE ∝ m²/S, so the wing area that holds launch energy fixed goes as m². The catapult is a fixed ground installation, so its energy is the constraint and the aeroplane is resized to it. In the loop the wing mass is split into a part that scales with **load** and a part that scales with **area**; the split is {ms.spar_fraction()[0]:.1%} / {1 - ms.spar_fraction()[0]:.1%} and it is measured from `lam` by re-integrating its own running-mass function with the caps and the web deleted. That {1 - ms.spar_fraction()[0]:.0%} area-proportional share is what makes the loop expensive.

| Option | S m² | MTOW kg | W/S | V_s m/s | Launch KE J | vs gate | Radius | SM aft |
|---|---|---|---|---|---|---|---|---|
{opt_rows}
| Layer 1 as published | {ms.S:.3f} | {m_old:,.2f} | {m_old / ms.S:.2f} | {vs_old:.2f} | {ke0:,.0f} | — | — | {ms.X_NP_L1 - sd.CG_AFT:+.2%} |

**The catapult is met, and that is a change.** This section used to report the launcher as the binding constraint, because the composed statement was {n(ms.adoption_double_count()['dmtow'], 2)} kg heavy — the cross-layer double-count §1a now prevents — and launch energy goes as m². At the corrected {n(m_new)} kg the four-store point needs {ke_new:,.0f} J against the {ke0:,.0f} J layer 1's own mass implies: **{pc(ke_new / ke0 - 1, 2)}**. Nothing has to be bought. What the relation says instead is how much room there is: the frozen wing reaches layer 1's energy at {n(m_ke_gate)} kg, {m_ke_gate - m_new:+.2f} kg of growth away, and §7 allows {nte_growth:.2f} kg.

**Growing the wing is still the wrong direction,** and it is worth saying why while the option is cheap rather than after it is needed. Holding the launch energy with four stores asks for {n(rz['wing']['S'], 3)} m² ({pc(rz['wing']['S'] / ms.S - 1, 1)}, a {n(math.sqrt(sd.AR * rz['wing']['S']))} m span) at {n(rz['wing']['m'])} kg. The loop converges, but slowly and expensively, because {1 - ms.spar_fraction()[0]:.0%} of any added wing is minimum-gauge skin that buys no load capability and every square metre of it is wetted area. On this airframe a kilogramme of growth asks for {(ms.wing_area_for_ke(m_new + 1.0, ke0) - ms.S) * 1e4:.0f} cm² of extra wing to hold the launch energy, and that wing brings its own mass back into the loop. **The resize is a contingency, not a design.**

**Shedding load is the other lever, and it is the one that is free.** At the frozen geometry the catapult launches all {n_ok} store{'s' if n_ok != 1 else ''} inside its published energy. Two stores sit {1 - ms.launch_ke(o2[2], ms.S) / ke0:.0%} **below** it at {n(o2[2])} kg, and the radius goes **up** to {o2[4]['radius_km']:.0f} km ({o2[4]['radius_km'] / o1[4]['radius_km'] - 1:+.0%}) because {pd.STORE_MASS * 2:.0f} kg have left the aeroplane. A four-store 26-M and a two-store 26-M are different products, and that is a programme decision rather than an engineering one — but it is now a *choice* rather than a fallback, which is the difference this correction makes.

> **WHAT THE PACKAGE SHOULD CARRY:** the frozen geometry at {n(m_new)} kg with layer 1's adopted closure package{f' and the further {sh_res * 1000:.1f} mm of wing station §2b sizes' if sh_res > 1e-6 else ''}, four stores, and a **catapult requirement of {ke_new:,.0f} J at {n(g_new['v_exit'], 1)} m/s exit speed** — {pc(ke_new / ke0 - 1, 2)} on what layer 1 assumed, so it is the rail the programme already believes it has. §7 shows the requirement must nonetheless be **written at the not-to-exceed mass**, because energy goes as m² and the growth allowance does not. The two-store variant stays frozen as the fallback product: {n(o2[2])} kg, {o2[4]['radius_km']:.0f} km, {1 - ms.launch_ke(o2[2], ms.S) / ke0:.0%} inside the rail, and it needs nothing bought under any growth scenario in this file.

### 7. Weight control — the budget that has to be defended during the build

Nothing in this statement has been on a scale. The growth allowances are a stated convention of this file and not a citation: {ms.GROWTH_ALLOWANCE['CALCULATED']:.0%} on CALCULATED, {ms.GROWTH_ALLOWANCE['CITED']:.0%} on CITED, {ms.GROWTH_ALLOWANCE['ESTIMATED']:.0%} on ESTIMATED, {ms.GROWTH_ALLOWANCE['ALLOCATED']:.0%} on ALLOCATED — allowance falls as fidelity rises. The useful load carries none: fuel is a tank size and the stores are a specification.

| Group | now kg | NTE kg | margin | Owner |
|---|---|---|---|---|
{nte_rows}
| **TOTAL (MTOW)** | **{sum(r[1] for r in nte):,.3f}** | **{nte_mtow:,.3f}** | **{nte_mtow - sum(r[1] for r in nte):,.3f}** | |

**What the NTE MTOW costs at the catapult:** {ke_new:,.0f} J today, **{ke_nte:,.0f} J at the not-to-exceed mass** — {pc(ke_nte / ke0 - 1, 0)} on layer 1 against {pc(ke_new / ke0 - 1, 2)}. The requirement in §6 must therefore be specified at {ke_nte:,.0f} J and not at today's {ke_new:,.0f} J: energy goes as m², so {nte_mtow / sum(r[1] for r in nte) - 1:.0%} of allowed airframe growth is {ke_nte / ke_new - 1:.0%} of launcher. Specifying the rail at today's mass buys a launcher with zero growth margin.

**The fuselage is no longer the un-sized line, and that finding is closed.** This page used to publish a skin-only *lower bound* on layer 1's fuselage allocation — `lam`'s shell laminate multiplied by `loft`'s triangulated wetted area — because nothing in the package had sized the fuselage and the bound was the cheapest check available. `lam` has since built it properly:

| | Value |
|---|---|
| The old skin-only bound: `lam`'s shell laminate × `loft`'s wetted area | {n(fc['am'], 3)} kg/m² × {n(fc['swet'], 3)} m² = **{n(fc['m_shell'])} kg** |
| `lam`'s designed fuselage, {len(fc['items'])} items | **{n(fc['m_lam'])} kg** ({pc(fc['m_lam'] / fc['m_shell'] - 1, 0)} on the bound) |
| Layer 1 restates it as | {n(fc['m_l1'])} kg ({pc(fc['m_l1'] / fc['m_lam'] - 1, 1)}) |

The four heaviest items `lam` builds are the sandwich shell over the full wetted area, the firewall, the centre keel web and the wing-root joint pads. The bound was {pc(fc['m_shell'] / fc['m_lam'] - 1, 0)} out, low — which is the direction a skin-only bound must be out in and the reason it was published as a bound rather than an estimate. What is left un-designed is **{n(soft)} kg**, none of it structural.

Six weight-control requirements follow, and they are in the listing. The first one has changed: **track stations, not only kilogrammes.** The NTE table allows {nte_growth:.2f} kg of growth; the CG envelope allows {slack_aft:.3f} kg of it at the empennage on layer 2's neutral point and {slack_aft_v:.3f} kg on `cav`'s — between one and two orders of magnitude less. Mass is not the binding budget on this aeroplane and has not been since the wing station was reopened; balance is, and every weight-report line must carry a station as well as a mass. The others: weigh every part at first article and re-run this file with the weighed masses substituted; report monthly against the NTE table with one owner per group; add no mass without naming the group it comes out of, the station it sits at and the catapult energy it adds — every kilogramme is {(ms.launch_ke(m_new + 0.5, ms.S) - ms.launch_ke(m_new - 0.5, ms.S)):,.0f} J of launcher at this mass; freeze the two-store variant as the fallback product; and **re-run this file whenever layer 1 adopts anything**, because the defect this revision fixes was not a wrong number but a stale assumption about what the upstream statement contained, and it survived a cross-audit because both files were individually right.

### 8. Upstream findings — reported, not edited

Nothing outside this module is modified. Each finding names the file, what it does, and the number this file computes in its place. One is **closed**: it was real, it was reported, and the owning module has since fixed it.

**U-1 — `fischer26m_sd.py`, `sd.vn_diagram(m, rho)`.** It computes the gust load factors at the mass it is *given* but returns `n_pos`/`n_neg` from module constants evaluated once at import at {n(m_old)} kg. Called off-design — which is the only reason to pass it a mass — it returns a stale limit load factor beside fresh gust factors. At {n(m_new)} kg the returned value is {n(sd.N_LIMIT_POS, 3)} g and the correct one is {n(spar_new['n_pos'], 3)} g. Layer 2 never calls it off-design, so nothing published is wrong; this file does, and `vn_limits()` applies layer 2's own combination rule at the new mass instead. Fix: return the max/min computed inside the function.

**U-2 — `fischer26m_sd.py`, `sd.W_MASS_FRAC` — CLOSED.** This module used to report the spanwise inertia relief as understated, because layer 1's wing was a {n(pd.STRUCT_BUDGET_L1)} kg three-row budget with nothing built up behind it. Layer 1 has re-baselined: `WING_STRUCT_MASS` is now `lam`'s ply-built box plus `dyn`'s aileron servos plus the aileron balance lead, {n(pd.WING_STRUCT_MASS, 3)} kg, and the same three lines of *this* statement come to {n(ms.wing_group_mass(), 3)} kg — {abs(ms.wing_group_mass() - pd.WING_STRUCT_MASS) * 1000:.0f} g apart. What remains is a definition trap this module had to fall into first: `W_MASS_FRAC` counts the **whole** wing, so substituting the ply-built box alone ({n(struct['wing'], 3)} kg) understates the relief by the servos and the lead. `wing_group_mass()` is what is substituted now, and it is read off the statement rather than assembled by hand.

**U-3 — `fischer26m_pd.py`, the catapult gate.** `pd.propulsion_report()` states the gate as T/W ≥ {ms.CAT_TW_GATE:.2f} at launch mass and prints an actuator-disc table that passes it. On `prop`'s actual blade at the {n(g_old['v_exit'], 1)} m/s exit speed the thrust is {n(g_old['T'], 1)} N and T/W is {n(g_old['tw'], 3)} — **the gate fails at layer 1's own mass**, before any layer-3 revision. That `prop` argues the gate is the wrong criterion is sound and is not the point; the point is that layer 1 publishes a pass against a gate it does not meet.

**U-4 — `fischer26m_cav.py`, `cav.drag_polar_corrected()` — OPEN, and it is the loaded drag polar.** Detailed in §3c. `cav` builds its loaded state on layer 1's `stores=False` branch, which layer 1 has since given an open-bay penalty and the recess wetted area, so `cav` charges four open cavities on four bays it then fills with stores; in the empty-bay state it charges the same bay penalty twice, because `pd.CD_BAY_OPEN` **is** `cav`'s own four-bay figure. Loaded CD0 {cd0_cav:.5f} against {cd0_ms:.5f} ({cd0_cav / cd0_ms - 1:+.1%}); worth {lad['M'][2] - lad['K'][2]:+.0f} km of published radius. Fix: build `state='loaded'` on `stores=True` and add nothing, and `state='empty_bays'` on `stores=False` and add nothing.

**U-5 — `fischer26m_loft.py`, `loft._layer1_geometry()` — DEAD HOOK.** It substitutes `pd.SWET_FUSE`, `pd.D_FUSE_EQ` and `pd.L_FUSE` so layer 1's drag build-up can be run on the real body. Layer 1 reads none of those three in `drag_polar()` any more: it has adopted `loft`'s own figures as `SWET_BODY` {pd.SWET_BODY:.4f} m², `D_BODY_EQ` {pd.D_BODY_EQ:.4f} m and `L_BODY` {pd.L_BODY:.4f} m. The context manager is a **no-op**, and every caller that used it to build a "layer 1 box" comparison was comparing layer 1 with itself. Restored here by `_l1_box_geometry`, which patches the names layer 1 actually uses. Fix: have `_layer1_geometry` set the new names, or delete it.

**R-MASS-CG — `fischer26m_pd.py`, `WING_X_SHIFT` — a requirement, not a defect.** Layer 1 sizes its {pd.WING_X_SHIFT * 1000:.0f} mm wing shift on `cav`'s vortex-lattice downwash gradient and rounds {pd.wing_shift_to_close(deps_da=pd.DEPS_DA_VLM) * 1000:.1f} mm up to {pd.WING_X_SHIFT * 1000:.0f} mm of layout. On the composed statement the aft static margin at that station is {stmt_vlm['sm_aft']:.2%} on `cav`'s gradient against the {ms.SM_GATE_LO:.0%} gate and {stmt_st['sm_aft']:.2%} on layer 2's. **Acceptance:** a further {sh_res * 1000:.1f} mm of aft wing station, or {ms.ballast_to_close(items, deps_da=pd.DEPS_DA_VLM) * 1000:.0f} g of ballast at x = 0.10 m, or a tunnel or panel-method determination of the downwash gradient that retires the band. The third is the one worth buying: the band is {abs(pd.DEPS_DA_VLM - 2 * sd.wing_lift_slope() / (math.pi * sd.AR)) / (2 * sd.wing_lift_slope() / (math.pi * sd.AR)):.0%} wide in dε/dα and {ms.X_NP_L1 - ms.np_of_shift(0.0, pd.DEPS_DA_VLM):.2%} of MAC wide in neutral point, which is more than the entire margin under discussion.

### 9. What this module changes about the aeroplane

| | |
|---|---|
| **The correction that matters** | this module carried {n(dc['m'], 3)} kg twice — the elevator and rudder servos and the alternator upgrade, both of which layer 1 has since **adopted** into rows this module was still reading as un-revised — and subtracted a {n(dc['avionics'], 3)} kg wiring allowance layer 1 had already taken out. Net {dc['dmtow']:+.3f} kg of MTOW and {dc['dcg']:+.2%} of MAC on the aft CG limit. §1a replaces the assumption with a decomposition of layer 1's own rows, and `selfcheck()` now fails loudly if the null revision stops reproducing `pd.MTOW` and `sd.CG_FWD`/`CG_AFT` |
| **MTOW** | {n(m_old, 3)} → **{n(m_new, 3)} kg** ({pc(m_new / m_old - 1, 2)}). The statement is a revision of layer 1's, item by item: {sum(1 for r in recon if r['adopted'])} of {len(recon)} parts are layer-3 items layer 1 already holds, and the whole revision is {sum(r['dm'] for r in recon):+.3f} kg |
| **Empty mass** | {n(ms.M_EMPTY_L1, 3)} → {n(m_empty, 3)} kg, {m_empty / ms.mtow():.1%} of MTOW. {n(soft)} kg of it ({soft / m_empty:.0%}) is still an estimate or an allocation, and none of that is structure |
| **CG envelope** | {stmt_st['fwd']:.2%} to {stmt_st['aft']:.2%} MAC. **Closes** on layer 2's neutral point: SM {stmt_st['sm_fwd']:.2%} forward, {stmt_st['sm_aft']:.2%} aft against a {ms.SM_GATE_LO:.0%}–{ms.SM_GATE_HI:.0%} band. **Misses** on `cav`'s by {(ms.SM_GATE_LO - stmt_vlm['sm_aft']) * 100:.2f} points ({stmt_vlm['sm_aft']:.2%}); a further {sh_res * 1000:.1f} mm of wing station closes both ends — R-MASS-CG |
| **Layer 2's spar** | valid. Limit load factor gust-critical at {n(spar_new['n_pos'], 3)} g, and layer 2's {n(spar_old['spar']['A_cap'] * 1e6, 0)} mm² cap is still what the mass asks for ({n(spar_new['spar']['A_cap'] * 1e6, 0)} mm²). U-2 closed |
| **Mission radius** | **{lad['K'][2]:.0f} km**, in a {lad['L'][2]:.0f}–{lad['K'][2]:.0f} km band set entirely by an un-measured BSFC. `prop` {lad['F'][2]:.0f} km and `sys` {lad['B'][2]:.0f} km — {abs(lad['F'][2] - lad['B'][2]) / lad['B'][2]:.1%} apart on two unrelated methods, a corroboration. The {lad['K'][2] - lad['J'][2]:+.0f} km this module adds is the out-and-back integration neither of them does |
| **The loaded drag polar** | **settled**, in layer 1's favour: CD0 {cd0_ms:.5f}, L/D {ld_ms:.2f} loaded against layer 1's {cd0_l1:.5f} / {ld_l1:.2f} ({cd0_ms / cd0_l1 - 1:+.2%}). The {cd0_cav:.4f} this module used to publish was `cav`'s double-charged bays. U-4 |
| **The catapult** | **met**: {ke_new:,.0f} J at {n(m_new)} kg against the {ke0:,.0f} J layer 1's own mass implies, {pc(ke_new / ke0 - 1, 2)}. It was published as the binding constraint and it was the double-count talking. Layer 1's own T/W ≥ {ms.CAT_TW_GATE:.2f} gate still fails, at layer 1's own mass — U-3 |
| **What runs out first** | the **balance**, not the mass: {slack_aft:.3f} kg of aft slack at the empennage on layer 2's neutral point and {slack_aft_v:.3f} kg on `cav`'s, against a not-to-exceed table that allows {nte_growth:.2f} kg |
| **The resize** | not needed at this mass, and kept as the contingency it now is. Holding the launch energy with four stores asks for {n(rz['wing']['S'], 3)} m² ({pc(rz['wing']['S'] / ms.S - 1, 1)}) at {n(rz['wing']['m'])} kg. Two-store fallback: {n(o2[2])} kg, {o2[4]['radius_km']:.0f} km, {1 - ms.launch_ke(o2[2], ms.S) / ke0:.0%} inside the rail |

### 10. What this layer still does not close

Nothing here has been weighed, and the {soft / m_empty:.0%} of empty mass carried as an estimate or an allocation is the whole uncertainty of the statement · the aft static margin misses `cav`'s end of the neutral-point band by {(ms.SM_GATE_LO - stmt_vlm['sm_aft']) * 100:.2f} points and the band itself is {ms.X_NP_L1 - ms.np_of_shift(0.0, pd.DEPS_DA_VLM):.2%} of MAC wide, which no analysis in this package can retire — only a tunnel or a panel method can · the BSFC band is {lad['K'][2] - lad['L'][2]:.0f} km wide and only a dyno closes it · `cav` has not been re-run against U-4, so the polar this page publishes is this module's reading of a disagreement rather than an agreed figure · `loft` has not been re-run against `rec`'s actual pack volume, so the recovery centroid is somewhere in a {abs(ms.l1_part('recovery (chute+airbag)')[1] - sum(m * a for _n, m, a in ms.recovery_system()['items']) / ms.recovery_system()['m']) * 1000:.0f} mm band and the conservative end of it is used here · `rec` has not been re-run against a forward pack location, so F3 cannot be claimed · the resized-wing point is a sizing result and not a design · layer 1's T/W launch gate is not met on the propeller the package actually selected · and the two-store fallback and the four-store aircraft are two different products, of which the package must eventually choose one.

### 11. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_mass.py` and re-runnable. Every mass on this page is either a layer-3 module's bottom-up calculation at the station layer 1 has adopted for it, a layer-1 allocation no module has yet replaced, or an allocation made in this file and labelled as one — the `basis` column says which, on every line, and §1a says which layer-1 part each line supersedes. CG bookkeeping uses layer 2's own `_cg_envelope()` state list; `selfcheck()` asserts that with layer-1 masses this file reproduces `sd.CG_FWD` and `sd.CG_AFT` to machine precision, that all {len(pd.MASS_ITEMS)} layer-1 rows are claimed by exactly one part list, that every part is carried by exactly one line of this statement, and that the composed statement with every layer-3 revision zeroed reproduces `pd.MTOW`. The neutral point is evaluated at **both** ends of the published band, because layer 1 sizes its wing shift against the pessimistic end. Gust factors, spanwise loads and spar criteria are layer 2's own functions called at the new mass, not re-derived. The cruise speed is `pd.V_CRUISE_DESIGN`, which layer 1 **derives** from its own maximum level speed — not the {pd.V_CRUISE_DESIGN_L1:.0f} m/s it used to require, which this aeroplane cannot hold at the re-baselined mass. The mission is integrated out-and-back with the store release at the turn. The growth allowances, the service-ceiling definition, the resize scaling exponents and the reading of U-4 that settles the loaded polar are **judgements of this file** and are listed as such in the module's ASSUMPTIONS section. Nothing has been on a scale and no 26-M has been built.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Flight Dynamics](/chapters/fischer26m-flight-dynamics.html) · [26-M Production Package](/chapters/fischer26m-production-package.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Production Package](/chapters/fischer26m-production-package.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
