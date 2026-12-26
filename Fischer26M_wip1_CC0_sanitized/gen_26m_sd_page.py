#!/usr/bin/env python3
"""Generate out/pages_fischer26m_sd.md from fischer26m_sd.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd

# out/ lives BESIDE the sources, the way every later generator resolves it.
# This used to be "<here>/../../out", which is outside the package and does
# not exist here (audit finding F-26); build_all.py carried an in-process
# shim that rebound OUT to repair it at build time. The shim still runs and
# is now a no-op for this file, because the path it would rebind to is the
# path this file already resolves.
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_sd.md")

# A4-70 stainless design shear. Named here because layer 2's joint_report() has
# it as a local and there is nothing to import from it; the same figure is
# rec.TAU_BOLT, which layer 3 owns, but this page must not depend on a layer-3
# module to describe a layer-2 joint.
TAU_BOLT_A4 = 320e6       # Pa, fischer26m_sd.py joint_report()


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sd.main()
    return buf.getvalue()


def _quiet(fn, *a, **kw):
    """Call one of layer 2's report functions for its RETURN VALUE only."""
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    d = sd.vn_diagram()
    gmax = max(v[0] for v in d["gusts"].values())
    ys, w, sh, mo_lim = sd.spanwise_loads(sd.N_LIMIT_POS)
    _, _, sh_u, mo_ult = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    spar = sd.spar_size(mo_ult[0], sh_u[0])
    x_np, a_w, a_t, deps, eta, Vh = sd.neutral_point()
    defl = sd.tip_deflection(spar["A_cap"])
    defl2 = sd.deflection()[0]
    t_cap = spar["A_cap"] / spar["width"]
    cap_mass = 2 * 2 * spar["A_cap"] * (sd.B / 2) * 0.72 * sd.RHO_CFRP
    # ONE web per wing, two wings — the 2*2 counted four web runs against a thickness
    # sized for a single web, making the published spar mass 2x heavy.
    web_mass = 2 * spar["t_web"] * spar["h"] * (sd.B / 2) * 0.85 * sd.RHO_CFRP
    P_cap = mo_ult[0] / spar["h"]
    # the root-joint bolt capacity, computed rather than typed: 4 x M8 in double
    # shear at the same A4-70 design shear stress `rec` and `lam` both use.
    N_ROOT_BOLT, D_ROOT_BOLT = 4, 0.008
    bolt_cap = N_ROOT_BOLT * 2 * (math.pi * D_ROOT_BOLT ** 2 / 4) * TAU_BOLT_A4
    vs_cr = math.sqrt(2 * sd.MTOW * sd.G0 / (pd.RHO_CR * sd.S * sd.CLMAX))
    n_stall_cr = (33.0 / vs_cr) ** 2
    n_stall_sl = (33.0 / d["vs1"]) ** 2
    m_rec = sd.M_EMPTY + 0.60
    cd_s6 = 2 * m_rec * sd.G0 / (pd.RHO_SL * 36.0)
    dia6 = math.sqrt(4 * cd_s6 / (math.pi * 0.85))
    q25 = 0.5 * pd.RHO_SL * 625
    F_open25 = 1.4 * q25 * cd_s6
    # divergence, recomputed here from the ACTUAL spar rather than a literal
    GJ = 0.62 * sd.E_UD * spar["I"] * 0.35
    e_ac = 0.15 * sd.MAC
    q_div = GJ / ((sd.B / 2) ** 2 * e_ac * sd.wing_lift_slope() * sd.MAC * 0.5)
    v_rough = ((sd.N_LIMIT_MANOEUVRE - 1) * (2 * sd.MTOW * sd.G0 / sd.S)
               / (d["kg"] * pd.RHO_SL * sd.wing_lift_slope() * 15.24))
    v_div = math.sqrt(2 * q_div / pd.RHO_SL)
    # Directional and lateral derivatives, taken from layer 2's OWN
    # stability_report() rather than re-derived here. This block used to
    # re-implement both of them, and its Cl_beta was
    #     -a_w*dihedral/4 - 0.0344
    # which is the dihedral term plus the high-wing term ONLY. Layer 2's F-06
    # added a third term — the fin's rolling contribution (z_v/b)*Cy_beta_v —
    # and this page never picked it up, so it published a Cl_beta and a
    # |Cl_beta/Cn_beta| that its own calculator disagreed with.
    stab = _quiet(sd.stability_report)
    cn_beta = stab["cn_beta"]
    cl_beta = stab["cl_beta"]
    ratio = abs(cl_beta / cn_beta)
    # the pre-F-06 two-term value, so the historical ratios quoted below can be
    # compared against something on their own basis instead of against a number
    # that has since gained a term.
    cl_beta_v = stab["cl_beta_v"]
    cl_beta_2 = stab["cl_beta_dih"] + stab["cl_beta_high"]
    ratio_2 = abs(cl_beta_2 / cn_beta)

    md = f"""<a id="fischer26m-sd"></a>
<!-- page: /chapters/fischer26m-structures-dynamics.html | slug: fischer26m-structures-dynamics -->

```yaml
id: "F.M-SD"
title: Fischer 26-M — Structures and Dynamics
cluster: FISCHER26
source: /chapters/fischer26m-structures-dynamics.html
depends_on: ["F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Structures and Dynamics

*Source page:* `/chapters/fischer26m-structures-dynamics.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-SD

*Summary:* Flight envelope, spanwise loads, spar sizing, joints and the catapult interface, static stability and control authority, aeroelastic requirements, store separation from a cavity, and recovery. Computed by `fischer26m_sd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M is **gust-critical, not manoeuvre-critical** — a 15.24 m/s gust at cruise demands {n(gmax,2)} g against a {sd.N_LIMIT_MANOEUVRE} g manoeuvre limit, a direct consequence of its {n(sd.MTOW/sd.S,1)} kg/m² wing loading. The wing is a **stiffness and stability structure, not a strength structure**: strength wants {n(spar['A_str']*1e6,0)} mm² of cap, crippling and stiffness want {n(spar['A_cap']*1e6,0)} mm², and strength never governs anywhere in the envelope. The layer-1 tail was **oversized in pitch and marginal in yaw**, and this layer sent it back — V_h 0.55 → 0.38, V_v 0.040 → 0.045, dihedral 3° → 2°. And the released store **tumbles**, which sets a spool-up and minimum-release-altitude requirement that appears nowhere in the published material. Two analyses are stated as **requirements, not results**: flutter and fatigue.

### 1. Flight envelope — the gust case governs, and the structure is built to it

| | Value |
|---|---|
| V_s1, 1 g stall | {n(d['vs1'],2)} m/s EAS |
| V_a, manoeuvre | {n(d['va'],2)} m/s |
| V_c, design cruise | {n(d['vc'],1)} m/s |
| V_d, design dive | {n(d['vd'],1)} m/s |
| Manoeuvre limit (what the autopilot commands) | +{sd.N_LIMIT_MANOEUVRE} |
| **Design limit, set by the gust** | **+{n(sd.N_LIMIT_POS,2)} / {n(sd.N_LIMIT_NEG,1)}** |
| **Ultimate** | **+{n(sd.N_LIMIT_POS*sd.SF_ULT,2)} / {n(sd.N_LIMIT_NEG*sd.SF_ULT,2)}** |

A 15.24 m/s discrete gust at V_c demands **{n(gmax,2)} g** — {n(gmax/sd.N_LIMIT_MANOEUVRE,1)}× the manoeuvre limit the family quotes. That is a direct consequence of {n(sd.MTOW/sd.S,1)} kg/m² wing loading. There are three ways out, and the first version of this page took the wrong one.

**The stall does not shed the load.** The FAR-23 gust form is evaluated at sea-level density, so its V is *equivalent* airspeed — and in EAS the stall-limited load factor is altitude-**invariant**: n = (V/V_s1)² = **{n((d['vc']/d['vs1'])**2,2)} g at V_c, at every altitude**. The earlier argument — 3.71 g at 3,000 m, protection real high and absent low — put a true airspeed into an equivalent-airspeed calculation and was wrong in both halves.

**A rough-air speed restriction is not flyable either.** Staying inside {sd.N_LIMIT_MANOEUVRE} g would mean slowing to {n(v_rough,1)} m/s EAS in turbulence — {n(v_rough/d['vs1'],2)}× stall, and below the {n(30,0)} m/s cruise.

**So carry the gust case, because it is almost free.** The spar is crippling- and stiffness-driven, and the required cap area is the same {n(spar['A_cap']*1e6,0)} mm² at 3.8 g, 5.0 g and {n(sd.N_LIMIT_POS,2)} g alike — strength never overtakes the other two anywhere in that range. Paying for strength the structure already has is the cheapest decision on this page.

**Note that V_a now exceeds V_c.** The wing stalls before it can reach {n(sd.N_LIMIT_POS,2)} g at any speed the aircraft flies: aerodynamically it is stall-limited to {n((d['vc']/d['vs1'])**2,2)} g, and the design load factor is reachable only by a gust — load the autopilot never commanded.

**The negative envelope was absent from the first version entirely.** Inverted stall is {n(d['vs_neg'],2)} m/s EAS, so the wing can pull **{n(-(d['vc']/d['vs_neg'])**2,2)} g** at V_c before it stalls. Against the conventional −1.5 g limit (−2.25 g ultimate) the aircraft could have broken itself in any pushover above {n(d['vs_neg']*1.5,1)} m/s. The negative limit is therefore {n(sd.N_LIMIT_NEG,1)} g, {n(sd.N_LIMIT_NEG*sd.SF_ULT,2)} g ultimate — which covers the attainable case.

### 2. Spanwise loads

Schrenk approximation, with inertia relief from the wing's own mass. There are no wing-mounted stores to relieve the root — semi-recessed carriage puts all four in the fuselage, which is better for drag and worse for bending.

The relieving wing mass is {n(sd.W_MASS_FRAC*sd.MTOW,3)} kg, layer 1's adopted figure, and it is **disputed** — `flutter` and `lam` build it two different ways. It matters less than it looks, and for a structural reason rather than a numerical one: the relief is distributed with the *same* Schrenk shape as the air load, so the running load is proportional to (m − m_wing) and the root moment sees no other combination of the two. Mass discovered in the wing therefore also arrives in MTOW, and the difference does not move — `relief_invariance(1 kg)` returns a root ultimate moment change of {sd.relief_invariance(1.0)['dM']:+.1e} relative. That is exact, not approximate, and it holds only while the two distributions stay identical.

| Case | Root bending | Root shear |
|---|---|---|
| {sd.N_LIMIT_POS} g limit | {n(mo_lim[0],0)} N·m | {n(sh[0],0)} N |
| **{n(sd.N_LIMIT_POS*sd.SF_ULT,2)} g ultimate** | **{n(mo_ult[0],0)} N·m** | **{n(sh_u[0],0)} N** |

For context on the published figures: the ledger's `WING_SPAR_ROOT_MOMENT` gives 80.7 N·m and `07-fischer26.md` gives 190.1 N·m **for the same 8.5 kg airframe** — a 2.36× contradiction between two pages of the same wiki, and neither is this aircraft.

### 3. The spar — three criteria, and strength is never one of them

| Criterion | Cap area |
|---|---|
| Strength at {sd.SIG_C_UD/1e6:.0f} MPa compression | {n(spar['A_str']*1e6,1)} mm² |
| Stiffness, tip deflection ≤ {sd.DEFL_LIMIT:.0%} semi-span | {n(spar['A_stiff']*1e6,1)} mm² |
| Crippling, w/t ≤ {sd.CRIPPLING_AR:.0f} at {spar['width']*1000:.0f} mm wide | {n(spar['A_crip']*1e6,1)} mm² |
| **Adopted — driven by {spar['driver'].upper()}** | **{n(spar['A_cap']*1e6,0)} mm²** |

{n(t_cap*1000,1)} mm thick × {spar['width']*1000:.0f} mm wide, {t_cap/sd.MIN_PLY:.0f} plies of UD. Web {n(spar['t_web']*1000,2)} mm, driven by **{spar['web_driver']}**: shear strength wants only {n(spar['t_web_shear']*1000,2)} mm, but shear BUCKLING wants {n(spar['t_web_buckle']*1000,2)} mm. That check did not exist in the first version, and the 0.75 mm web it adopted buckled at ~55% of ultimate while the file reported a clean pass on minimum gauge. Spar mass {n(cap_mass+web_mass,2)} kg for both wings, {(cap_mass+web_mass)/pd.WING_STRUCT_MASS:.0%} of the layer-1 wing budget. Tip deflection **{n(defl*1000,0)} mm = {defl/(sd.B/2):.1%}** of semi-span — **and that is the sizing target read back, not a prediction.** `spar_size()` bisects the cap area until `tip_deflection()` *equals* the limit, so quoting it as evidence the design meets its limit is circular; `deflection()` re-integrates the adopted cap and agrees with it to {abs(defl2/defl-1):.0e}, which checks the integration and not the wing. Both carry **caps only** — this layer sizes one web and no skin — and the article a proof test loads has skins, which on this planform grow their share of EI outboard exactly where the deflection integral has its lever arm. The single predicted tip deflection, its band and the proof-test acceptance are published by `fischer26m_flutter.proof_deflection()` (§12.1 of that page), because the model that carries the skins is the closed-cell box, and that module imports this one. **R-MFG-ATP-1 is closed there.** What it leaves here is **R-SD-STIFF-1**: the stiffness branch above is evaluated on the caps-only section, so the adopted cap is conservative against the real box — a design change with package-wide ripple, stated and not taken.

Sizing this spar on strength alone gives a cap of {n(spar['A_str']*1e6,0)} mm² — correct arithmetic and an unflyable wing. That is the deeper version of the published error: fixing "section modulus scales with ply count" to "S ∝ h²" is necessary but not sufficient, because on a light high-aspect-ratio wing **strength is not the binding constraint at all.**

### 4. Joints and the catapult interface

Root bending {n(mo_ult[0],0)} N·m over h = {spar['h']*1000:.0f} mm gives a cap axial load of **±{n(P_cap/1000,1)} kN**. Four M8 bolts in double shear carry {n(bolt_cap/1000,1)} kN — a large margin, and deliberately so: this joint is assembled and broken in the field.

**The catapult shoe load path, which appeared nowhere in the published material:**

| Load-out | v_to | KE | Acceleration | Shoe reaction |
|---|---|---|---|---|
| Light (8 kg stores) | 16.34 m/s | 4,630 J | 2.72 g | 926 N |
| Mid (14 kg stores) | 17.70 m/s | 6,372 J | 3.20 g | 1,274 N |
| Heavy (20 kg stores) | 18.96 m/s | 8,391 J | 3.67 g | 1,678 N |

Design the shoe, its backing frame and the holdback to **2,517 N ultimate**.

**The per-load-out charge schedule** — the fix for the inverted g-load argument. A fixed-energy launcher fires a *lighter* aircraft *harder* (a = E/mL). On the published 8,131 J charge: light 4.78 g, mid 4.08 g, heavy 3.55 g — the opposite of the published claim that the 5 m rail holds launch to a gentle 3.6 g. Charging per load-out to the energy that aircraft actually needs holds every case at or below 3.67 g.

### 5. Static stability — and the tail this layer sent back

| | Value |
|---|---|
| Neutral point | **{x_np:.1%} MAC** |
| Static margin, forward CG ({sd.CG_FWD:.1%}) | {x_np-sd.CG_FWD:.1%} |
| Static margin, aft CG ({sd.CG_AFT:.1%}) | {x_np-sd.CG_AFT:.1%} |
| C_n,β | {cn_beta:+.4f} /rad (band 0.05–0.15) |
| C_l,β | {cl_beta:+.4f} /rad |
| \\|C_l,β / C_n,β\\| | {n(ratio,2)} |

The layer-1 tail did not survive this check. V_h 0.55 put the neutral point at 54.3% MAC and the static margin at **35.4%** at the forward CG — excessively stable, paying trim drag and pitch response for nothing. Three degrees of dihedral took \\|C_l,β/C_n,β\\| to 1.59 **at the old V_v of 0.040** — a caveat worth stating, because enlarging the fin alone would have brought 3° to 1.36. Two changes were made together and only their combined effect was measured. **V_h 0.55 → 0.38, V_v 0.040 → 0.045, dihedral 3° → 2°**, and layer 1 was re-run with the new geometry. That is what a second layer is for. **Those two historical ratios are NOT on the same basis as the table above:** they were computed when C_l,β was the dihedral term plus the high-wing term only, before layer 2's F-06 added the fin's rolling contribution (z_v/b)·C_y,β,v = {cl_beta_v:+.4f} /rad. On that same two-term basis the geometry as it now stands gives C_l,β {cl_beta_2:+.4f} /rad and a ratio of {n(ratio_2,2)}; the {n(ratio,2)} in the table is the complete three-term value, and it is the one to use.

It also sharpens the layer-1 release finding: forward-pair-first would take the CG to 37.3% MAC, leaving a static margin of just **{x_np-0.373:.1%}**. Aft-pair-first holds ≥ {x_np-sd.CG_AFT:.1%} at every step.

### 6. Control authority

Elevator trim stays inside ±15° at all four corners of the CG and speed envelope — but only because the tail now carries {n(math.degrees(sd.I_TAIL),1)}° of incidence. The first version had **no tail incidence at all** and, with the pitching-moment sign corrected, its forward-CG low-speed corner needed −24.5°. The sign error and the missing incidence between them turned two failures into two published passes. Roll rate pb/2V = 0.135 at 20° aileron, comfortably above the 0.07 minimum. Rudder is not sized by crosswind — parachute recovery means there is no crosswind landing case — nor by engine-out, which a single tractor installation does not have. It is sized by spin recovery, which is a flight-test item.

### 7. Aeroelasticity — requirements, not margins

Divergence speed is estimated at {n(v_div,0)} m/s against V_d {n(d['vd'],1)} m/s — a ratio of {n(v_div/d['vd'],2)} — on an **assumed** torsional stiffness derived from the bending inertia. Treat it as an order-of-magnitude reassurance, not a margin.

**Flutter is not computed on this page, and no number here should be read as a flutter margin.** A binary bending–torsion estimate on a tapered, store-carrying wing with a boom-mounted tail is not trustworthy. The requirement is V_flutter ≥ 1.2 × V_d = **{n(1.2*d['vd'],1)} m/s**, demonstrated on a modal model built from measured ground-vibration data, before first flight, and **re-checked for each store load-out** — stores move the wing modes.

**Fatigue is likewise a requirement.** The catapult puts one {sd.N_LIMIT_POS} g-class cycle per sortie through the same shoe fitting and spar root. That is a low-cycle, high-load spectrum, and it needs a coupon programme, not a hand calculation.

### 8. Store separation — and the tumble

Released from a semi-recessed bay the store is **not** in free stream at t = 0: it sits in a cavity at roughly a quarter of freestream dynamic pressure, rising as it emerges. Modelling it as a pylon store in clean flow — as the earlier 1-D estimate did — overstates the drag separation and understates the time to clear.

At 0.1 s the store is 300 mm below the bay at 3.5 m/s. The wing is above the fuselage, so it separates *away* from the lifting surface: the recessed layout helps here.

**But it tumbles.** Drag acts above the store's CG, so it pitches nose-down through ~43° within 0.3 s and keeps rotating; aerodynamic damping does not arrest it. An unpowered quad released into a 30 m/s stream tumbles — that is physics, not a modelling artefact. Two requirements follow, neither of them anywhere in the published material:

1. **Spool-up.** The store's own controller must arrest the tumble, which sets a motor spool-up time and a low-airspeed control-authority requirement — demonstrated from a *tumbling* entry, not a benign drop.
2. **Minimum release altitude.** Recovery costs height: 2–3 s of recovery is 60–120 m before any dive. Release at 3,000 m has ample margin; a low-level release does not.

**Sensitivity:** the whole tumble is driven by an assumed 40 mm offset between the drag line and the store CG, which nobody has measured. At 10 mm the store barely rotates; at 80 mm it tumbles twice as fast. Measuring it on the actual store is a cheap test that removes the largest uncertainty in this section.

### 9. Recovery

Recovery mass {n(m_rec,2)} kg, stores expended. A {n(dia6,2)} m round canopy at C_d 0.85 gives 6 m/s descent; the airbag then absorbs {n(0.5*m_rec*36,0)} J, needing 184 mm of stroke to hold 10 g.

**Opening shock sizes the bridle and the airframe pickup, not the canopy.** A full-open deployment at 25 m/s peaks at **{n(F_open25/1000,1)} kN = {n(F_open25/(m_rec*sd.G0),0)} g** on the airframe; at cruise speed it is worse. Both exceed the structural design case in §1. **Deploy below 25 m/s, or reef the canopy** — this is a hard constraint on the recovery sequence, not a detail.

### 10. What remains before a shop can cut parts

Supplier B-basis allowables substituted for the typical values used here · ply-by-ply layup schedules and a laminate analysis rather than equivalent-area caps · flutter demonstrated on a modal model, per load-out · a fatigue coupon programme for the shoe fitting and spar root · CFD or a tunnel drop test for separation and cavity acoustics · engine cooling airflow, fuel head under g, vibration isolation · drawings with GD&T, BOM, tooling, assembly sequence, inspection and acceptance test.

### 11. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_sd.py` and re-runnable. Methods are classical and standard: Schrenk for the lift distribution, FAR-23-form discrete gust, volume-coefficient tail sizing, standard neutral-point and derivative estimates. The carbon values (E 130 GPa, 600 MPa compression, 60 MPa web shear) are **typical published figures used to size the structure — they are not allowables**, and a build must substitute the supplier's B-basis data and re-run this file. Flutter and fatigue are stated as requirements and are **not** demonstrated. No 26-M has been built or flown.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Build: 26-M](/chapters/fischer26-build-mothership.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
