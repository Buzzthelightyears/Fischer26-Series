#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_sd.md from fischer26e_sd.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_sd.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sd.main()
    return buf.getvalue()


def _quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    d = sd.vn_diagram()
    ys, w, sh, mo = sd.spanwise_loads(sd.N_LIMIT_POS)
    _, _, sh_u, mo_u = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    spar = sd.spar_size(mo_u[0], sh_u[0])
    defl = sd.tip_deflection(spar["A_cap"])
    tot, caps, web = sd.spar_mass(spar)
    x_np = sd.neutral_point()[0]
    it = sd.tail_incidence_for_zero_elevator()
    Cl_da, Clp, pb2v, p = sd.roll_authority()
    xw = sd.crosswind_limit()
    rec = _quiet(sd.recovery_report)
    jt = _quiet(sd.joint_report, mo_u[0], sh_u[0])
    bm = jt["boom"]
    GJ, V_div = _quiet(sd.aeroelastic_report, spar)
    worst = max(abs(sd.trim(f, V=V, m=mm)[2]) for _, mm, _, f, _ in sd.CG_CASES
                for V in (sd.V_CRUISE, 1.1 * sd.V_S1))
    gov = ("gust at V_Cmax" if sd.N_LIMIT_POS == sd.N_GUST_VCMAX else
           "gust at V_C" if sd.N_LIMIT_POS == sd.N_GUST_VC else "manoeuvre")
    gust_rows = "\n".join(f"| {k} | {v[3]:.2f} | {v[2]:.3f} | {v[0]:+.2f} / {v[1]:+.2f} |"
                          for k, v in d["gusts"].items())
    cg_rows = "\n".join(f"| {name} | {mm:.2f} | {f:.2%} | {x_np - f:.2%} | {sd.trim(f, m=mm)[2]:+.2f}° |"
                        for name, mm, xx, f, zz in sd.CG_CASES)

    md = f"""<a id="fischer26e-sd"></a>
<!-- page: /chapters/fischer26e-structures-dynamics.html | slug: fischer26e-structures-dynamics -->

```yaml
id: "F.E-SD"
title: Fischer 26E — Structures and Dynamics
cluster: FISCHER26
source: /chapters/fischer26e-structures-dynamics.html
depends_on: ["F.E-PD", "F.7E", "F.1"]
related: ["F.M-SD", "F.B", "F.9"]
influences: ["F.E-PD", "F.BE"]
status: reference
trl: 2
```

## Fischer 26E — Structures and Dynamics

*Source page:* `/chapters/fischer26e-structures-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-SD

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Flight envelope, spanwise loads, spar sizing, the four joints that carry the aircraft on the rail and on the ground, static stability and trim across a what-is-fitted CG envelope, control authority, aeroelastic requirements, and recovery sizing for a belly-mounted cooled gimbal. Computed by `fischer26e_sd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26E is **gust-critical by a wide margin** — a {sd.UDE_VC:.2f} m/s gust at V_Cmax demands **{n(sd.N_LIMIT_POS,2)} g** against a {sd.N_LIMIT_MANOEUVRE:.1f} g manoeuvre floor, the direct price of a {n(pd.MTOW/pd.S_REF,1)} kg/m² wing loading that the catapult and the endurance mission both want. The wing is a **stiffness structure**: strength asks for {n(spar['A_str']*1e6,0)} mm² of cap and stiffness for {n(spar['A_stiff']*1e6,0)} mm², so the cap carries a {n(sd.SIG_C_UD/(mo_u[0]*(spar['h']/2)/spar['I'])-1,2)} strength margin it never uses. The largest single load in the aircraft is not aerodynamic: it is **{n(jt['P_crash']/1000,2)} kN** of pack retention in the USAR.561 forward crash case, arriving at the gimbal bulkhead, which `install`'s retention ({pd.STRUCT_PACK_FRAC:.1%} of the pack, carried by layer 1) is built for. The aircraft is statically stable and trims across every fit with at most {n(worst,1)}° of elevator. Two things fail and are published as failures: the rudder holds only **{n(xw,1)} m/s** of crosswind at rail exit against an 8 m/s requirement, and a full-open parachute deployment is flyable only below {n(rec['v_open_ok'],1)} m/s EAS — {n(rec['v_open_ok']/sd.V_S1,2)} V_S1 — so the canopy **must be reefed**.

### 1. Flight envelope

All speeds EAS at sea level; nothing burns, so there is one mass. V_C is the cruise layer 1 **derives** at altitude ({n(sd.V_CRUISE_TAS,2)} m/s TAS → {n(sd.V_CRUISE,2)} m/s EAS); V_Cmax is a decision — the mapper has no fast leg — at {sd.V_CMAX_FACTOR:.2f} V_C; V_D follows USAR.335.

| | m/s EAS |
|---|---:|
| V_S1 | {n(sd.V_S1,2)} |
| V_A | {n(sd.V_A,2)} |
| V_C (derived) | {n(sd.V_CRUISE,2)} |
| V_Cmax | {n(sd.V_CMAX,2)} |
| V_D | {n(sd.V_D,2)} |

| Gust case | μ | K_g | n |
|---|---:|---:|---:|
{gust_rows}

Limit **{n(sd.N_LIMIT_POS,2)} / {n(sd.N_LIMIT_NEG,2)} g**, ultimate {n(sd.N_LIMIT_POS*sd.SF_ULT,2)} / {n(sd.N_LIMIT_NEG*sd.SF_ULT,2)} g, governed by the {gov}. V_A ({n(sd.V_A,2)}) exceeds V_C, so the wing is aerodynamically limited to {n((sd.V_CRUISE/sd.V_S1)**2,2)} g at cruise and the design factor is reached only by a gust the autopilot never commanded. Every figure here is a standard-day figure by construction: EAS does not change with altitude.

### 2. Spanwise loads and the spar

Schrenk distribution with inertia relief from the wing's own mass and the {pd.MAST_GIMBAL_MASS:.2f} kg mast gimbal hung at {n(pd.Y_MAST_GIMBAL,3)} m, which relieves the root moment by {n((1 - sd.spanwise_loads(sd.N_LIMIT_POS*sd.SF_ULT)[3][0]/sd.spanwise_loads(sd.N_LIMIT_POS*sd.SF_ULT, point_masses=[])[3][0])*100,1)}%. Root ultimate moment **{n(mo_u[0],0)} Nm**, shear {n(sh_u[0],0)} N.

| Cap criterion | mm² |
|---|---:|
| strength (compression, {sd.SIG_C_UD/1e6:.0f} MPa design) | {n(spar['A_str']*1e6,1)} |
| crippling (30 mm flange, b/t {sd.CRIPPLING_AR:.0f}) | {n(spar['A_crip']*1e6,1)} |
| stiffness (tip {sd.DEFL_LIMIT:.0%} of semi-span at limit) | {n(spar['A_stiff']*1e6,1)} |
| **adopted, driven by {spar['driver']}** | **{n(spar['A_cap']*1e6,1)}** |

Web {n(spar['t_web']*1000,2)} mm ({spar['t_web']/sd.MIN_PLY:.0f} plies), driven by {spar['web_driver']}: {n(spar['tau_applied']/1e6,1)} MPa applied against {n(spar['tau_cr']/1e6,1)} MPa critical. The {n(defl*1000,0)} mm tip deflection is a **sizing target read back**, not a prediction — the skins are not in this section, and `flutter`'s box FE will give the number a proof test can be judged against. Spar mass {n(tot,2)} kg for both wings, {tot/(pd.WING_KG_M2*pd.S_REF):.0%} of the {n(pd.WING_KG_M2*pd.S_REF,2)} kg layer 1 carries for the wing.

### 3. Joints and fittings

| Joint | Ultimate load | Sized on | Margin |
|---|---:|---|---:|
| wing root, 4 × M8 double shear | {n(jt['P_cap']/1000,2)} kN cap load | bearing on {sd.T_FITTING*1000:.0f} mm | {n(sd.SIG_BRG_WET/jt['brg']-1,2)} (×{sd.SF_COMPOSITE_ATT} attachment factor) |
| catapult shoe, {n(pd.launch_case()['a_g'],2)} g × {sd.SF_ULT} | {n(jt['P_shoe']/1000,2)} kN | bolts + bearing into the keel | {n(sd.SIG_BRG_WET/(jt['P_shoe']/(sd.N_SHOE_BOLT*sd.D_SHOE_BOLT*sd.T_FITTING))-1,2)} |
| pack retention, {sd.N_CRASH_FWD:.0f} g forward | **{n(jt['P_crash']/1000,2)} kN** | nothing yet — R-SD-PACK-1 | — |
| tail booms, ⌀{sd.BOOM_OD*1000:.0f} mm carbon tube | {n(jt['P_t_ult']/2,0)} N per boom, {n(bm['M'],0)} Nm | wall {n(bm['t']*1000,2)} mm at {sd.SIG_TUBE/1e6:.0f} MPa | {n(sd.SIG_TUBE/bm['sig']-1,2)}; f1 {n(bm['f1'],1)} Hz |
| gimbal mount, 6 g airbag landing | {n(sd.SF_ULT*6*pd.GIMBAL_MASS*pd.G0,0)} N | the turret's own rating — quote-only | R-PD-GIMBAL-G |

The catapult shoe load passes **through the pack** every launch ({n(pd.launch_case()['a_g']*pd.PACK_MASS*pd.G0,0)} N on the retention), which makes the pack mount a fatigue item (R-SD-SHOE-1).

### 4. Static stability and trim

Neutral point **{x_np:.2%} MAC** on the handbook downwash gradient {sd.DEPS_DA_HANDBOOK:.3f}; no lattice value exists yet and the band is degenerate (R-SD-NP). The tail incidence is solved, not chosen: {n(it,2)}° trims the design cruise at mid-CG with the elevator at zero (adopted {sd.I_TAIL_DEG:.1f}°).

| Fit | kg | CG | SM | δ_e at V_C |
|---|---:|---:|---:|---:|
{cg_rows}

Static margin {x_np - sd.CG_FWD:.2%} forward / {x_np - sd.CG_AFT:.2%} aft against {sd.SM_GATE_HI:.0%} / {sd.SM_GATE_LO:.0%} gates: met. The largest trim deflection anywhere in the envelope, at 1.1 V_S1 on the most-forward fit, is {n(worst,2)}° of the {n(sd.DE_MAX*sd.DE_RESERVE,1)}° reserved for trim.

### 5. Control authority

Ailerons ({pd.FRAC_AILERON_C:.0%} chord, outer {pd.FRAC_AILERON_B:.0%} semi-span, ±{sd.DA_MAX:.0f}°): pb/2V {n(pb2v,3)} rad against a {sd.PB2V_REQ} floor, {n(p,0)}°/s at V_C. Rudders on two fins (±{sd.DR_MAX:.0f}°): the {sd.V_XWIND_LAUNCH:.0f} m/s crosswind requirement at 1.2 V_S1 is {n(math.degrees(math.atan2(sd.V_XWIND_LAUNCH, 1.2*sd.V_S1)),1)}° of sideslip and needs {n(sd.yaw_authority()[3],1)}° of rudder — **FAILED**; the fins hold **{n(xw,1)} m/s** (R-SD-XWIND), and `ops` writes the launch limit on that with the rail pointed into wind. The pusher puts no propwash over the tail, so this is all the authority there is at low speed. `dyn` computes the modes; the dihedral/weathercock ratio here is {n(abs(-0.0429/sd.yaw_authority()[1]),2)}.

### 6. Aeroelasticity — requirements

Box GJ at the root {n(GJ,0)} Nm² on web-thickness skins; strip-theory divergence {n(V_div,0)} m/s EAS against 1.2 V_D = {n(1.2*sd.V_D,1)} — crude, and `flutter` computes it properly. **R-SD-FLUT-1**: V_flutter ≥ 1.2 V_D with every surface mass-balanced; on a {n(pd.B_SPAN,2)} m span carried on two ⌀{sd.BOOM_OD*1000:.0f} mm booms the **tail on the booms** is the likely binding case. **R-SD-GVT-1**: first wing bending, first wing torsion, first boom bending and the tail-on-booms mode measured before first flight; `fcs`'s notch is centred on them.

### 7. Recovery

Canopy for {pd.RECOVERY_SINK_V:.1f} m/s at {n(pd.MTOW,2)} kg at the {n(pd.FIELD_ELEV_MAX,0)} m field: **S_o {n(rec['S_c'],1)} m²**, D_o {n(rec['D_c'],2)} m, cross, C_D {sd.CD_CANOPY}. A full-open deployment at V_D is {n(rec['n_open'],1)} g on the infinite-mass bound against a {n(sd.N_LIMIT_POS,2)} g wing; the speed a full-open deployment can be taken at is **{n(rec['v_open_ok'],2)} m/s EAS, {n(rec['v_open_ok']/sd.V_S1,2)} V_S1** — not a flying speed, so the canopy is reefed (R-SD-REEF, `rec`). The airbag needs {n(rec['stroke']*1000,0)} mm of stroke to hold the turret to {sd.GIMBAL_G_LAND:.0f} g and must hold the pod {n(rec['stroke']*1000 + pd.GIMBAL_EXPOSED*pd.GIMBAL_D*1000,0)} mm off the ground at contact, because the turret sits {n(pd.GIMBAL_EXPOSED*pd.GIMBAL_D*1000,0)} mm proud of the belly (R-SD-GIMBAL-LAND: retract it above the bag plane, or qualify it). The recovery mass this layer estimates, {n(rec['m_rec'],2)} kg, is against the {n(pd.REC_FRAC*pd._SIZED['m'],2)} kg layer 1 carries; `rec` converges the fixed point.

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
