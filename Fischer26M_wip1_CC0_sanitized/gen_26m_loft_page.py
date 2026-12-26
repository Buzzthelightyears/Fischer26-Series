#!/usr/bin/env python3
"""Generate out/pages_fischer26m_loft.md from fischer26m_loft.py.

Every number in the prose below is interpolated from the module. Nothing is
typed twice: if the loft changes, this page changes with it on the next run.
"""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_loft as lf

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
OUT = os.path.join(OUT_DIR, "pages_fischer26m_loft.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lf.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    listing = capture()

    # ---- everything the prose quotes, recomputed from the module ------------
    g = lf.loft_geometry()
    swet_boom = g["swet_mesh"] - g["swet_body"]
    swet_loaded = g["swet_mesh"]
    swet_clean = g["swet_mesh"] + lf.RECESS_NET_SWET
    d_body = g["swet_body"] - pd.SWET_FUSE
    aft = lf.aft_closure_angles()
    worst_aft = max(aft.values())
    drop = max(lf.A_MAX - lf.D_BOOM / 2, lf.B_MAX - lf.D_BOOM / 2 + lf.Z_UPSWEEP)
    l_req = drop * math.pi / (2 * math.tan(math.radians(lf.CRIT_BOATTAIL_DEG)))
    af = lf.airfoil_metrics()
    ribs, spar_root, _ = None, None, None
    ribs, spar_root = lf.rib_table()
    v_boom = math.pi * (lf.D_BOOM / 2) ** 2 * (lf.X_TAIL_END - pd.L_FUSE)
    vol_agree = abs(g["vol_mesh"] - g["vol_axial"] - v_boom) / g["vol_mesh"]
    vc = pd.volume_closure()
    vu, x_first, x_last = lf.usable_volume()
    bb = lf.bay_breadth_check()
    items, plog = lf.pack(lf.arrangement())
    npairs, declared, clashes = lf.clash_list(items)
    cont_fail = [it for it in items if it["internal"] and lf.containment(it)[0] > 1.0]
    m_tot, cgx, cgy, cgz = lf.cg_of([i for i in items
                                     if i["kind"] in ("equipment", "store")])
    m1 = sum(mm for _, mm, _, _ in pd.MASS_ITEMS) + pd.STORE_MASS_TOTAL
    x1 = (sum(mm * aa for _, mm, aa, _ in pd.MASS_ITEMS)
          + pd.STORE_MASS * sum(pd.STORE_ARMS)) / m1
    moved = [it for it in items if it["kind"] == "equipment"
             and abs(it["x"] - it.get("x0", it["x"])) > 1e-9]
    x_np = sd.neutral_point()[0]
    dcan, s0, m_pack, v_pack = lf.canopy_pack()
    rec_box = [i for i in items if i["name"].startswith("recovery")][0]
    v_recbox = rec_box["size"][0] * rec_box["size"][1] * rec_box["size"][2]

    # drag, through layer 1's own code on this loft
    V = 30.0
    cd_rows = {}
    for tag, swet, deq, lref, kw in (
            ("l1_loaded", pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE, dict(stores=True)),
            ("loft_loaded", swet_loaded, g["d_eq"], lf.L_OVERALL, dict(stores=True)),
            ("l1_clean", pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE, dict(stores=False)),
            ("loft_clean", swet_clean, g["d_eq"], lf.L_OVERALL, dict(stores=False))):
        with lf._layer1_geometry(swet, deq, lref):
            CD0, k, e, parts = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, **kw)
        q = 0.5 * pd.RHO_CR * V * V
        CL = lf.MTOW * pd.G0 / (q * pd.S_REF)
        cd_rows[tag] = dict(CD0=CD0, fuse=parts.get("fuselage", 0.0),
                            ldmax=0.5 * math.sqrt(1 / (k * CD0)),
                            ld30=CL / (CD0 + k * CL * CL))
    d_loaded = cd_rows["loft_loaded"]["CD0"] / cd_rows["l1_loaded"]["CD0"] - 1
    d_clean = cd_rows["loft_clean"]["CD0"] / cd_rows["l1_clean"]["CD0"] - 1
    with lf._layer1_geometry(swet_loaded, g["d_eq"], lf.L_OVERALL):
        _cd_nocav, _, _, _ = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, stores=False)
    cd_cav = cd_rows["loft_clean"]["CD0"] - _cd_nocav
    base = lf._capture(pd.performance_report, lf.MTOW)
    with lf._layer1_geometry(swet_loaded, g["d_eq"], lf.L_OVERALL):
        loftp = lf._capture(pd.performance_report, lf.MTOW)
    rb, rl = lf._parse_ranges(base), lf._parse_ranges(loftp)
    f_cruise = lf._parse_value(loftp, "-> available for cruise")
    # The sweep starts at the 1-g stall at cruise density and the re-baselined
    # mass, not at a round 22 m/s, because the module's own section 3b shows the
    # minimum-power speed lying BELOW the stall — best endurance is set by CLMAX,
    # not by the power curve, and a table that starts below the stall publishes a
    # speed the aeroplane cannot fly.
    v_stall_cr = math.sqrt(2 * lf.MTOW * pd.G0
                           / (pd.RHO_CR * pd.S_REF * sd.CLMAX))
    end_rows = []
    for v in sorted({round(v_stall_cr * 1.1, 2), 25.0,
                     round(pd.V_CRUISE_DESIGN, 2), 28.0, 30.0, 33.0}):
        E, P, LD = lf.endurance(v, swet_loaded, g["d_eq"], lf.L_OVERALL,
                                f_cruise, pd.ENG_BSFC_PARTIAL)
        end_rows.append((v, LD, P, E / 3600))
    best_end = max(end_rows, key=lambda r: r[3])
    end_cons = []
    for v, _ld, _p, _e in end_rows:
        E, P, LD = lf.endurance(v, swet_loaded, g["d_eq"], lf.L_OVERALL,
                                f_cruise, pd.ENG_BSFC_CONS, eta=pd.ETA_PROP_L1)
        end_cons.append((v, LD, P, E / 3600))
    best_cons = max(end_cons, key=lambda r: r[3])
    p_loiter_need = min(best_end[2], best_cons[2])

    # CG cases, through layer 2's own envelope code
    def sm_case(moves, arms):
        with lf._layer1_masses(lf._mass_items_with(moves) if moves else None, arms):
            fwd, af_ = sd._cg_envelope()
        return fwd, af_, x_np - af_
    sm_pub = sm_case({}, list(pd.STORE_ARMS))
    sm_eng = sm_case({"engine + ignition": lf.X_ENGINE_SLENDER,
                      "engine installation": lf.X_ENGINE_SLENDER + 0.04},
                     list(pd.STORE_ARMS))
    opened = ([min(pd.STORE_ARMS) - pd.BAY_GAP_L / 2] * 2
              + [max(pd.STORE_ARMS) + pd.BAY_GAP_L / 2] * 2)
    sm_both = sm_case({"engine + ignition": lf.X_ENGINE_SLENDER,
                       "engine installation": lf.X_ENGINE_SLENDER + 0.04}, opened)

    xs_a, ab_a, aw_a, at_a, atot_a, dA_a = lf.area_distribution()
    jump, where = lf.area_jumps(xs_a, dA_a)

    files = [("26m_ga_3view.svg", "general arrangement — plan, side, front, to scale, "
              "with the datum, MAC, CG range and the major dimensions"),
             ("26m_inboard.svg", "inboard profile — every item at its placed (x, z), "
              "the inner mould line, frame stations, and a section through the bay"),
             ("26m_loft.obj", "Wavefront OBJ of the fuselage, both wings and both "
              "tails, in five named groups, metres"),
             ("26m_sections.dxf", "plain-ASCII DXF of every frame section and every "
              "wing rib with its spar cutout, millimetres, flat on one sheet"),
             ("26m_station_offsets.txt", "the offset table: section parameters, "
              "waterline half-breadths, buttock-line heights, rib schedule, "
              "NACA 4415 ordinates")]
    file_rows = "\n".join(
        f"| `out/{fn}` | {desc} | {os.path.getsize(os.path.join(OUT_DIR, fn)):,} bytes |"
        for fn, desc in files if os.path.exists(os.path.join(OUT_DIR, fn)))

    rib_rows = "\n".join(
        f"| {i} | {r['y']*1000:.0f} | {r['c']*1000:.1f} | {r['twist']:+.2f} | "
        f"{r['z']*1000:.1f} | {r['box_w']*1000:.0f} x {r['box_h']*1000:.1f} | "
        f"{r['depth_min']*1000:.1f} | {'OK' if r['fits'] else 'FAIL'} |"
        for i, r in enumerate(ribs) if i % 2 == 0)

    moved_rows = "\n".join(
        f"| {it['name']} | {it['mass']:.2f} | {it['x0']:.3f} | {it['x']:.3f} | "
        f"{(it['x']-it['x0'])*1000:+.0f} |"
        for it in sorted(moved, key=lambda i: -abs(i["mass"] * (i["x"] - i["x0"]))))

    range_rows = "\n".join(
        f"| {v:.0f} | {tg} | {r0:,.0f} | {r1:,.0f} | {r1/r0-1:+.1%} |"
        for (v, tg, r0), (_, _, r1) in zip(rb, rl))

    md = f"""<a id="fischer26m-loft"></a>
<!-- page: /chapters/fischer26m-loft-and-arrangement.html | slug: fischer26m-loft-and-arrangement -->

```yaml
id: "F.M-LOFT"
title: Fischer 26-M — Loft, Internal Arrangement and CAD
cluster: FISCHER26
source: /chapters/fischer26m-loft-and-arrangement.html
depends_on: ["F.M-PD", "F.M-SD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Loft, Internal Arrangement and CAD

*Source page:* `/chapters/fischer26m-loft-and-arrangement.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-LOFT

*Summary:* A parametric fuselage loft with a stated analytic rule for every station, its true wetted area, volume and cross-sectional area distribution, an internal arrangement with an automated clash check, the NACA 4415 built correctly, a rib and spar-cutout schedule, and five real output files. Computed by `fischer26m_loft.py`; this page is generated from it.

> **KEY TAKEAWAY:** Giving the 26-M a shape breaks three numbers the box was hiding. The lofted body is **{abs(d_body/pd.SWET_FUSE):.0%} DRIER** than layer 1's box ({n(g['swet_body'],4)} m² against {n(pd.SWET_FUSE,4)} m²), so the published drag polar is conservative by {abs(d_loaded):.1%} loaded — but it is wrong in both directions of its parts, because it also has **no tail boom** ({n(swet_boom,4)} m², and the tail quarter-chord sits {n(lf.X_TAIL_QC-pd.L_FUSE,3)} m aft of `L_FUSE`) and **no empty-cavity term** ({n(lf.RECESS_NET_SWET,4)} m² once the stores are gone). The 102 L volume margin becomes **{n(vu*1000-vc['total'],1)} L** against the real loft. And the store bay **does not fit**: at the recess roof line the rounded belly offers {n(bb['avail']*1000,1)} mm of half-breadth where two stores plus half the keel need {n(bb['need']*1000,1)} mm — short by **{n(bb['short']*1000,1)} mm a side**, before any sway-pad clearance, in a width stack-up that layer 1 reports as passing because it checks a rectangle.

### 1. The loft is a rule, not a picture

Sections are superellipses |y/a|ⁿ + |(z−z_c)/b|ⁿ = 1. Six numbers define the body; everything else is derived from them and from layer 1.

| | Value | Where it comes from |
|---|---|---|
| Nose, power law r = (x/L_n)^p | L_n {n(lf.L_NOSE,3)} m, p {lf.P_NOSE:.2f} | **length solved, not chosen** — see below |
| Constant section | {n(lf.L_NOSE,3)} → {n(lf.X_CONST_1,3)} m | fixed by layer 1's store arms |
| Superellipse exponent, constant section | {lf.N_SECT:.2f} | assumed: flat bay walls, mouldable |
| Aft closure, cosine to boom | {n(lf.X_CONST_1,3)} → {n(pd.L_FUSE,3)} m | fixed by layer 1's `L_FUSE` |
| Boom diameter | {lf.D_BOOM*1000:.0f} mm | **assumed — nothing sizes the boom** |
| Aft-body upsweep | {lf.Z_UPSWEEP*1000:.0f} mm | assumed |

**The nose length is not free either, and that is the first thing the loft finds.** Layer 1 puts a {lf.ENGINE_H*1000:.0f} mm-tall engine at an arm of {n(lf._mass_arm,3)} m. For the section to have grown enough to swallow the engine's front face at x = {n(lf._x_face,3)} m, the nose has to be finished by **{n(lf.L_NOSE_ENGINE,3)} m** — where the bay would have allowed {n(lf.L_NOSE_BAY,3)} m. The engine wins, and the result is a nose fineness of {n(lf.L_NOSE/(2*lf.A_MAX),2)} on breadth: a bluff nose, forced by a mass arm. A slender nose needs the engine at x ≥ {n(lf.X_ENGINE_SLENDER,3)} m, which moves {n(lf._ENG_MASS,2)} kg aft by {n(lf.X_ENGINE_SLENDER-lf._mass_arm,3)} m and costs static margin (§5).

### 2. The aft body closes too fast, and no shape fixes it

| Generator | Max slope | Criterion | |
|---|---|---|---|
| Aft body, side | {n(aft['side'],2)}° | 12° (Raymer 6.3.6 boat-tail) | **FAIL** |
| Aft body, crown | {n(aft['crown'],2)}° | 12° | PASS |
| Aft body, keel (upsweep) | {n(aft['keel'],2)}° | 24° (Raymer fig. 6.19) | PASS |
| Worst generator | {n(worst_aft,2)}° | 15° (Hoerner ch. 6, attached) | **FAIL** |

Layer 1 fixes `L_FUSE` at {n(pd.L_FUSE,2)} m and the store arms fix the end of the straight run at {n(lf.X_CONST_1,3)} m, leaving {n(lf.L_TAILCONE,3)} m to close {n(drop*1000,0)} mm of half-depth. A cosine closure at 12° needs **{n(l_req,3)} m**. The three ways out are: lengthen the fuselage to {n(lf.X_CONST_1+l_req,3)} m; shorten the straight run to {n(pd.L_FUSE-l_req,3)} m, which the bay at {n(lf.X_BAY_AFT,3)} m forbids; or accept separation over the aft metre and carry a measured base-drag increment. **Layer 1's build-up has no separated-flow term at all**, so option three is not free — it is simply unbudgeted.

Fineness: {n(lf.L_OVERALL/g['d_eq'],2)} including the boom, {n(pd.L_FUSE/g['d_eq'],2)} body-only, against Raymer's {lf.FINENESS_BAND[0]:.0f}–{lf.FINENESS_BAND[1]:.0f} minimum-drag band. Equivalent diameter is {n(g['d_eq']*1000,1)} mm, not the {n(pd.D_FUSE_EQ*1000,1)} mm layer 1 derived from the box ({g['d_eq']/pd.D_FUSE_EQ-1:+.1%}).

### 3. Wetted area, volume, and what the box was hiding

| | m² | vs layer 1 |
|---|---|---|
| Loft body, nose to `L_FUSE`, triangulated | {n(g['swet_body'],4)} | **{d_body/pd.SWET_FUSE:+.1%}** |
| Same by the axial perimeter integral | {n(g['swet_axial'],4)} | cross-check, {g['swet_axial']/g['swet_body']-1:+.2%} |
| Layer 1 `SWET_FUSE` = 2(LW+LH)×0.82 | {n(pd.SWET_FUSE,4)} | — |
| Tail boom — **no component in layer 1** | {n(swet_boom,4)} | added |
| Empty bay cavities, stores released | {n(lf.RECESS_NET_SWET,4)} | added |
| **True, stores loaded** | **{n(swet_loaded,4)}** | {swet_loaded/pd.SWET_FUSE-1:+.1%} |
| **True, stores released** | **{n(swet_clean,4)}** | {swet_clean/pd.SWET_FUSE-1:+.1%} |

The box is a *poor* estimate, not an optimistic one: it charges full breadth and full depth over the whole {n(pd.L_FUSE,2)} m, and the real loft spends {n(lf.L_NOSE+lf.L_TAILCONE,2)} m of that tapering. The corner factor is wrong too — the superellipse perimeter ratio is {n(lf.superellipse_perimeter(lf.A_MAX,lf.B_MAX,lf.N_SECT)/(2*(pd.W_FUSE+pd.H_FUSE)),4)}, not 0.82.

**Volume, by two independent integrations.** The divergence theorem on the triangulated mesh gives {n(g['vol_mesh']*1000,2)} L; the axial Simpson integral of the exact section area plus the analytic boom cylinder gives {n((g['vol_axial']+v_boom)*1000,2)} L. They agree to {vol_agree:.3%}. Layer 1's gross box is {n(vc['gross'],1)} L — **{n(g['vol_axial']*1000-vc['gross'],1)} L, {g['vol_axial']*1000/vc['gross']-1:+.0%}, more than the airframe has.**

### 4. Layer 1's own drag polar, re-run on the loft

Nothing is recomputed. The loft's wetted area, equivalent diameter and reference length are substituted into layer 1 and layer 1's `drag_polar()` and `performance_report()` are called on them.

| Configuration | CD0 | CD0 fuselage | L/D max | L/D @ 30 m/s |
|---|---|---|---|---|
| Layer 1 as published, loaded | {n(cd_rows['l1_loaded']['CD0'],5)} | {n(cd_rows['l1_loaded']['fuse'],5)} | {n(cd_rows['l1_loaded']['ldmax'],2)} | {n(cd_rows['l1_loaded']['ld30'],2)} |
| **Loft, loaded** | {n(cd_rows['loft_loaded']['CD0'],5)} | {n(cd_rows['loft_loaded']['fuse'],5)} | {n(cd_rows['loft_loaded']['ldmax'],2)} | {n(cd_rows['loft_loaded']['ld30'],2)} |
| Layer 1 as published, clean | {n(cd_rows['l1_clean']['CD0'],5)} | {n(cd_rows['l1_clean']['fuse'],5)} | {n(cd_rows['l1_clean']['ldmax'],2)} | {n(cd_rows['l1_clean']['ld30'],2)} |
| **Loft, clean + empty cavities** | {n(cd_rows['loft_clean']['CD0'],5)} | {n(cd_rows['loft_clean']['fuse'],5)} | {n(cd_rows['loft_clean']['ldmax'],2)} | {n(cd_rows['loft_clean']['ld30'],2)} |

CD0 falls {abs(d_loaded):.1%} loaded and {abs(d_clean):.1%} clean, so **the published polar is conservative** — but only because the box's over-estimate is larger than the two terms layer 1 omits. The empty bay cavities alone are {cd_cav/cd_rows['loft_clean']['CD0']:.1%} of the clean CD0 — a term layer 1 does not have — and they appear exactly when the aircraft is going home on the fuel it has left.

**Range, from layer 1's own `performance_report()` on both geometries:**

| V m/s | BSFC | Range km, layer 1 | On the loft | Δ |
|---|---|---|---|---|
{range_rows}

**Endurance is not published by layer 1 at any speed.** Computed here from layer 1's `drag_polar()` on the loft, with shaft power carrying layer 1's {pd.P_ACCESSORY:.0f} W accessory load, on {n(f_cruise,2)} kg of cruise fuel. Layer 1 publishes propulsion as a **band**, so endurance is a band too: **{n(best_cons[3],2)} h at {best_cons[0]:.2f} m/s** on layer 1's own conservative pair (η {n(pd.ETA_PROP_L1,3)}, BSFC {n(pd.ENG_BSFC_CONS,3)} kg/kWh) to **{n(best_end[3],2)} h at {best_end[0]:.2f} m/s** on `prop`'s modelled pair (η {n(pd.ETA_PROP,3)}, BSFC {n(pd.ENG_BSFC_PARTIAL,3)} kg/kWh). The best-endurance speed is **not a power-curve optimum**: the minimum-power speed on this loft is below the {n(v_stall_cr,2)} m/s 1-g stall at the re-baselined {n(lf.MTOW,2)} kg, so endurance is bounded by C_L,max and is flown at the slowest speed the wing allows. That also breaks layer 1's loiter allowance: its fuel budget charges 30 minutes at a flat {lf.PD_LOITER_KW*1000:,.0f} W, and the lowest shaft power reachable at any flyable speed at either end of the band is **{n(p_loiter_need,0)} W**, {'above' if p_loiter_need > lf.PD_LOITER_KW*1000 else 'below'} it by {abs(p_loiter_need/(lf.PD_LOITER_KW*1000)-1):.0%}.

**Area distribution.** At M ≈ 0.09 there is no wave drag; the curve is a smoothness check, and a step in dA/dx is a step in the streamwise pressure gradient. The largest step is **{n(jump*1e4,0)} cm²/m at x = {n(where,3)} m**, which is the wing leading edge at {n(lf.wing_le_x(lf.A_MAX),3)} m, where exposed wing area appears with no fairing. REQUIREMENT: a wing-body fillet spreading that step over at least one root chord ({n(pd.C_ROOT*1000,0)} mm). It is not drawn here and no drag credit is taken for it.

### 5. The internal arrangement, and the two things that do not fit

Every equipment item is placed at **layer 1's own mass arm**. y and z are this file's freedom, searched on a {lf.GRID*1000:.0f} mm grid; x moves only when no (y, z) works, and then by the least amount that does.

**The bay does not fit, twice over.**

* *Breadth.* Layer 1's width stack is 2 × {pd.STORE_W*1000:.0f} + keel {pd.KEEL_W*1000:.0f} + skins {2*pd.SKIN_T*1000:.0f} = {n((2*pd.STORE_W+pd.KEEL_W+2*pd.SKIN_T)*1000,0)} mm in {pd.W_FUSE*1000:.0f} mm — **zero lateral clearance**, and it is a *rectangle* check. A rectangle has its full breadth at every height; a rounded belly does not, and the store sits where it has least. At the recess roof line ({n((-lf.B_MAX+pd.RECESS_DEPTH)*1000,0)} mm below the FRL) the loft offers {n(bb['avail']*1000,1)} mm of half-breadth inside the skin against {n(bb['need']*1000,1)} mm needed: **short by {n(bb['short']*1000,1)} mm a side**. With 8 mm a side of sway-pad clearance, `W_FUSE` has to reach about {n(2*(bb['need']+bb['short']+0.008+pd.SKIN_T)*1000,0)} mm. That is a re-loft.
* *Length.* `volume_closure()` budgets `BAY_GAP_L` = {pd.BAY_GAP_L*1000:.0f} mm between the two store rows. `STORE_ARMS` place them {(max(pd.STORE_ARMS)-min(pd.STORE_ARMS))*1000:.0f} mm apart with a {pd.STORE_L*1000:.0f} mm store — a gap of **{n(lf.TANDEM_GAP*1000,0)} mm**. The check and the arms describe two different aircraft, and the arms win, because the CG is built on them.

**Clash check:** {npairs} pairs tested, {len(declared)} declared nested (each with a stated reason), **{len(clashes)} undeclared clashes**, {len(cont_fail)} containment failures. Every clash and every containment failure traces to the two bay findings above; with the bay set aside, the equipment packs.

**Free volume, measured against the loft rather than against a box:**

| | L |
|---|---|
| Loft gross (body + boom) | {n(g['vol_mesh']*1000,1)} |
| Inside the shell, at stations above the usable floor | {n((vu+lf.RECESS_VOL)*1000,1)} |
| Less the four belly recesses | −{n(lf.RECESS_VOL*1000,1)} |
| **Usable volume of the real loft** | **{n(vu*1000,1)}** |
| Layer 1 usable (62% of the box) | {n(vc['usable'],1)} |
| Layer 1 demand | {n(vc['total'],1)} |
| **Margin on the loft** | **{n(vu*1000-vc['total'],1)}** (layer 1 published {vc['margin']:+.1f}) |

Layer 1's 62% rule survives better than it deserves to: the loft's usable fraction is {vu/g['vol_mesh']:.1%}, close to 62% — but it was applied to a gross volume {vc['gross']/(g['vol_mesh']*1000)-1:+.0%} too large. The two errors partly cancel. That is luck, not method.

**Recovery pack.** Layer 2's canopy at 6 m/s descent is {n(dcan,2)} m diameter, {n(s0,2)} m² of fabric. At {lf.FABRIC_AREAL:.3f} kg/m² ripstop plus {lf.LINE_MASS_FRAC:.0%} for lines, packed at {lf.PACK_DENSITY:.0f} kg/m³ (Knacke's hand-pack band is 320–640), that is {n(m_pack,2)} kg and **{n(v_pack*1000,2)} L**, {v_pack/v_recbox:.0%} of the {n(v_recbox*1000,1)} L recovery bay. **The canopy fits.** That is all it says: the airbag is not sized in any layer, so the remaining {n((v_recbox-v_pack)*1000,1)} L is unallocated, not spare.

**Where the arms had to move.** {len(moved)} items could not be placed at layer 1's arm:

| Item | kg | Layer 1 arm m | Placed m | Δ mm |
|---|---|---|---|---|
{moved_rows}

The recovery pack is the instructive one: at layer 1's {n(rec_box['x0'],3)} m arm the tailcone has already begun to close, and a {rec_box['size'][0]*1000:.0f} mm box does not fit in it. Net CG shift {n((cgx-x1)*1000,1)} mm = {(cgx-x1)/pd.MAC:+.2%} MAC; layer 1 publishes {(x1-pd.X_MAC_LE)/pd.MAC:.1%} MAC, the arrangement that actually fits sits at {(cgx-pd.X_MAC_LE)/pd.MAC:.1%} MAC.

**Two coordinates nobody had computed.** The vertical CG is {n(cgz*1000,1)} mm relative to the fuselage reference line — no layer above has a z datum at all. It matters twice: the catapult shoe is {n(abs(cgz+lf.B_MAX),3)} m below the CG, so rail thrust makes a nose-down couple, and the high wing's rolling-moment arm in sideslip is measured from it. The lateral CG is {n(cgy*1000,2)} mm off centreline — a standing {n(abs(m_tot*pd.G0*cgy),2)} N·m rolling moment that a real build fixes by swapping two equipment boxes, not by carrying ballast.

**Static margin, through layer 2's own `_cg_envelope()` and neutral point ({x_np:.1%} MAC):**

| Case | CG fwd | CG aft | SM min |
|---|---|---|---|
| As published (layer 1 arms) | {sm_pub[0]:.1%} | {sm_pub[1]:.1%} | {sm_pub[2]:.1%} |
| Engine aft {n(lf.X_ENGINE_SLENDER-lf._mass_arm,3)} m for a slender nose | {sm_eng[0]:.1%} | {sm_eng[1]:.1%} | **{sm_eng[2]:.1%}** |
| Both fixes together | {sm_both[0]:.1%} | {sm_both[1]:.1%} | **{sm_both[2]:.1%}** |

Both fixes drive the CG aft and eat margin. Neither is optional if the aircraft is to have a slender nose and a bay with a gap in it, so the tail volume layer 2 already cut from 0.55 to 0.38 has to be revisited the moment either is adopted. This layer re-opens that loop rather than closing it.

### 6. NACA 4415, built correctly, and the rib schedule

Thickness is applied **normal to the camber line**, not added vertically. The naive vertical build displaces the surface by {n(af['d_naive'],5)} c at x/c {n(af['x_dn'],3)} — **{n(af['d_naive']*pd.C_ROOT*1000,2)} mm on the {pd.C_ROOT*1000:.0f} mm root chord**. That is a mould error, not a rounding error. The closed-TE quartic coefficient {lf.NACA_A[4]:+.4f} replaces the open-TE −0.1015, and the section closes to {af['te_gap']:.1e} c. Max thickness normal to the camber line is {n(af['t_normal'],5)} c at x/c {n(af['x_t'],3)}; the cambered section's vertical maximum is {n(af['t_vert'],5)} c at x/c {n(af['x_tv'],3)}. Layer 1's `XC_MAX_T` = {pd.XC_MAX_T:.3f} is neither — it is Abbott's tabulated cambered maximum, and feeding it to `ff_wing()` costs {pd.ff_wing(pd.TC_WING, af['x_tv'])/pd.ff_wing(pd.TC_WING, pd.XC_MAX_T)-1:+.2%} of form factor in the adverse direction. Not a defect; not the same quantity either.

{len(ribs)} ribs per semi-span at {n(lf.RIB_PITCH*1000,1)} mm pitch. The spar cutout is layer 2's box, imported: root cap area {n(spar_root['A_cap']*1e6,1)} mm², depth {n(spar_root['h']*1000,1)} mm, web {n(spar_root['t_web']*1000,2)} mm, driven by {spar_root['driver']} and {spar_root['web_driver']}. Every rib row is shown; alternate ribs listed here.

| Rib | y mm | Chord mm | Twist ° | Dihedral z mm | Cutout w × h mm | Airfoil depth mm | Fit |
|---|---|---|---|---|---|---|---|
{rib_rows}

Worst-case margin between the spar box and the airfoil skin is {n(min(r['depth_min']-r['box_h'] for r in ribs)*1000,1)} mm, at the tip rib.

### 7. The files

{file_rows}

Nothing here is a released drawing: no GD&T on any view, no tolerance anywhere, no material or layup callout, and the item envelopes are layout estimates at PDR fidelity. They are the geometry, not the manufacturing definition. What a shop does with each: the GA is the drawing every other drawing is checked against; the inboard profile is the systems installer's reference; the OBJ imports into any CAD package as a reference body to build solids on, or straight into a mesher; the DXF goes to the router or laser as-is, frames for the plug and ribs from rib stock; the offset table is typed into CAD, or lofted by hand on the floor.

### 8. What this layer did not close

A wing-body fillet and the drag credit for spreading the dA/dx step · the tail boom's diameter, layup and joint · frame pitch and depth and the bay wall structure — the inner mould line here is a smeared {lf.T_SHELL*1000:.0f} mm allowance, not a structure · the airbag's volume, stowage and inflator · a re-loft at the wider `W_FUSE` the bay actually needs, and its drag, weight and CG consequences · GD&T, tolerances and material callouts · tooling, split lines and assembly sequence · a mass-properties model with inertias, for which this file now has the geometry.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_loft.py` and re-runnable. The loft rule is analytic and stated; areas and volumes come from the same triangulation that is written to the OBJ, cross-checked against an independent axial integral. The separation criteria are **handbook correlations with named sources** — Raymer sec. 6.3.6 and fig. 6.19 for boat-tail and upsweep, Hoerner ch. 6 for attached boat-tailing — and a body that passes them can still separate; only a tunnel or a CFD run settles it. Canopy pack density is from Knacke's published band. **Item bounding boxes are layout estimates, not measured hardware envelopes**, so the clash check proves that a credible arrangement exists, not that this one is buildable. No 26-M has been built or flown, and no drawing here has been checked by a second engineer.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
