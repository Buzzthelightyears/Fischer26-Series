#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_pd.md from fischer26e_pd.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_pd.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pd.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    mtow = pd.MTOW
    CD0, k, e, parts = pd.drag_polar(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)
    CD0_clean = pd.drag_polar(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR, gimbal=False,
                              masts=False, starlink=False)[0]
    lo, hi, cases = pd.cg_envelope()
    x_np = pd.neutral_point()[0]
    lc = pd.launch_case()
    ms = pd.MISSION
    fb = pd._SIZED_FB
    fb1 = pd._SIZED_FB_T1
    fb2 = pd._SIZED_FB_T2

    def col(r, key, fmt):
        return "no fixed point" if r is None else format(r[key], fmt)

    def colm(r, key, fmt):
        return "—" if r is None else format(r["mission"][key], fmt)
    fb_txt = ("has **no fixed point**" if fb is None else
              f"closes only at **{n(fb['m'],1)} kg** ({fb['m']/pd._SIZED['m']:.1f}× the baseline)")
    f7e_txt = ("has no fixed point" if pd._SIZED_F7E is None else
               f"closes only at {n(pd._SIZED_F7E['m'],1)} kg, {pd._SIZED_F7E['m'] / pd._SIZED['m']:.1f}× this aircraft")
    lc_c = pd.launch_case(h=pd.FIELD_ELEV_MAX, dT=pd.DT_HOT)
    p = pd.PACK
    ld_glide, rng_glide, _, _ = pd.glide()
    t_hot = pd.endurance_at(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0]
    t_cold = pd.endurance_at(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[0]
    mast_share = parts["mast gimbals (2)"] / CD0
    rows = "\n".join(
        f"| {name} | {m:.3f} | {x:.3f} | {pd.cg_frac(x):.1%} | {basis} |"
        for name, m, x, z, basis in pd.MASS_ITEMS)
    cg_rows = "\n".join(f"| {name} | {mm:.2f} | {f:.2%} | {x_np - f:.2%} |"
                        for name, mm, xx, f, zz in cases)
    drag_rows = "\n".join(f"| {k_} | {v:.5f} | {v/CD0:.1%} |"
                          for k_, v in sorted(parts.items(), key=lambda z: -z[1]))
    hotel_rows = "\n".join(f"| {name} | {w:.0f} | {src} |" for name, w, src in pd.HOTEL_ITEMS)

    md = f"""<a id="fischer26e-pd"></a>
<!-- page: /chapters/fischer26e-preliminary-design.html | slug: fischer26e-preliminary-design -->

```yaml
id: "F.E-PD"
title: Fischer 26E — Preliminary Design (Foundation)
cluster: FISCHER26
source: /chapters/fischer26e-preliminary-design.html
depends_on: ["F.7E", "F.1", "F.3"]
related: ["F.M-PD", "F.7LE", "F.7A"]
influences: ["F.7E", "F.E-SD"]
status: reference
trl: 2
```

## Fischer 26E — Preliminary Design (Foundation)

*Source page:* `/chapters/fischer26e-preliminary-design.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-PD

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The geometry, battery pack, drag polar, weight-and-balance, electric propulsion match and altitude performance the 26E did not previously have. Everything is computed by `fischer26e_pd.py` and this page is generated from it, so the prose cannot drift from the arithmetic.

> **KEY TAKEAWAY:** The 26E's published table — ~29 kg, 3,340 Wh, 16.4 m/s, 4 h at 3,200 m AGL — does not describe an aircraft that can be built, and neither did this file's own first answer. v1 (the package's first revision, preserved in its record) solved a 44.22 kg aircraft for 4 h; its fifteen layer-3 modules composed it at 55.24 kg and showed that, with their build-ups in the loop, the F.7E's {pd.T_ONSTATION_F7E:.0f} h {f7e_txt}. The operator set the requirement to **{pd.T_ONSTATION_REQ:.1f} h** (2.0 h was tried first and grew 58 → 74 → 90 kg without settling), adopted the night-NIIRS-6 turret, and bounded the wing loading by the launcher `ops` designed. Iterated with the composed weight statement until the two agree, the aircraft is **{n(mtow,2)} kg** on a **{n(pd.S_REF,2)} m²**, **{n(pd.B_SPAN,2)} m** wing, **{n(pd.L_POD,2)} m** pod, with a **{n(pd.PACK_MASS,1)} kg** pack ({p['S']}S{p['P']}P, {n(pd.E_USABLE_WH,0)} Wh usable) that holds **{n(pd.T_ONSTATION_AVAIL,2)} h**, sized to {pd.T_ONSTATION_DESIGN:.3f} h (the requirement + {pd.ENDURANCE_DESIGN_MARGIN:.0%}). It needs a motor with {pd.MOTOR_POWER_FACTOR:.2f}× the U11's power (R-PD-MOTOR), its wing root at {pd.X_LE_ROOT:.3f} m to balance (R-PD-CG), and a silicon-anode cell nobody has measured: on the cited −40 °C P45B the {pd.T_ONSTATION_REQ:.1f} h mission {fb_txt} (R-PD-CELL). This is a **preliminary design at TRL 2**.

### Why this page exists

The F.7E pages carry an energy table that was solved from a camera-less 22 kg frame and then "grown" to 29 kg to hold the hotel load for four hours. The growth added pack and nothing else. This file starts from the mission and sizes the aircraft as a fixed point of its own mass; in re-baseline 2 every allocation in that loop is replaced by the layer-3 module that owns it, as a CITED snapshot, and the loop is iterated against `mass` until the composed statement and this file agree.

### 1. Requirements (F.7E spec-card)

| Item | Value | Source |
|---|---|---|
| Design point | {n(pd.H_AGL_DESIGN,0)} m AGL over {n(pd.FIELD_ELEV_DESIGN,0)} m terrain = {n(pd.CRUISE_ALT,0)} m MSL (σ {pd.SIGMA_CR:.3f}) | F.7E; use-case D gives the terrain band |
| Mountain corner | {n(pd.CRUISE_ALT_MAX,0)} m MSL | top of the 500–1,500 m band |
| On station | {pd.T_ONSTATION_REQ:.1f} h, cooled camera live | operator decision 2026-09-28 (F.7E: {pd.T_ONSTATION_F7E:.0f} h) |
| Hotel load | {pd.HOTEL_W:.0f} W ({pd.HOTEL_BASE_W:.0f} base + {pd.HOTEL_CAMERA_W:.0f} cooled block) | F.7E; the 90 W base is decomposed below, ASSUMED |
| Climate | {pd.T_AMB_MIN:+.0f} to {pd.T_AMB_MAX:+.0f} °C | executive brief |
| Launch | pneumatic rail, {pd.CAT_STROKE:.2f} m stroke, peak ≤ {pd.CAT_G_MAX:.1f} g at the {n(pd.FIELD_ELEV_MAX,0)} m ISA{pd.DT_HOT:+.0f} corner, release at {pd.CAT_EXIT_V_FACTOR:.1f} V_s | `ops` (the build page's {pd.CAT_RAIL_L:.1f} m rail cannot hold the gimbal's g) |
| Recovery | parachute + airbag, sink {pd.RECOVERY_SINK_V:.1f} m/s | spec-card: survivable, built to be recovered |
| Payload set | gimbal {pd.GIMBAL_MASS:.2f} + Starlink {pd.STARLINK_MASS:.2f} + {pd.MAST_GIMBAL_N} mast gimbals {pd.MAST_GIMBAL_N*pd.MAST_GIMBAL_MASS:.2f} + dome {pd.DOME_MAST_MASS:.2f} = **{n(pd.PAYLOAD_SET_MASS,2)} kg** | spec-card items, class masses ASSUMED |

The hotel load, itemised:

| Item | W | Basis |
|---|---|---|
{hotel_rows}

### 2. The fixed point — R-PD-MASS and R-PD-CELL

Wing loading is set by the launcher: the rail `ops` designed ({pd.CAT_STROKE:.2f} m stroke) may put at most {pd.CAT_G_MAX:.1f} g peak on the turret at its worst corner ({n(pd.FIELD_ELEV_MAX,0)} m, ISA{pd.DT_HOT:+.0f}, ρ {pd.RHO_LAUNCH_CORNER:.3f}); with `ops`'s peak-to-mean ratio {pd.CAT_PEAK_TO_MEAN:.3f} that is an exit speed of {n(pd.V_EXIT_CORNER_MAX,2)} m/s = {pd.CAT_EXIT_V_FACTOR:.1f} V_s there, so **W/S ≤ {n(pd.WS_RULE,2)} kg/m²** (v1's build-page rule gave {n(pd.WS_RULE_L1,2)}). The loop solves at {pd.WS_ROUNDING_MARGIN:.0%} of it so the frozen, rounded aircraft stays under it. The mass is then solved: m = empty(S, pack), S = m / (W/S), pack = (climb + {pd.T_ONSTATION_DESIGN:.3f} h + {pd.RESERVE_FRAC:.0%} reserve) at m, with the motor sized at constant power loading. The {pd.T_ONSTATION_DESIGN:.3f} h is the {pd.T_ONSTATION_REQ:.1f} h requirement plus the operator's {pd.ENDURANCE_DESIGN_MARGIN:.0%} design margin (revision 3); the requirement is stated in clear air on an ISA day, and the cold corner is −40 °C static at station altitude (ISA{pd.DT_COLD:+.1f} K). Cruise flies `prop`'s motor and ESC efficiencies ({pd.ETA_M_CRUISE_CITED:.4f} × {pd.ETA_ESC_CRUISE_CITED:.4f}), so this file and `mass` fly one on-station chain (A-48).

| | Baseline cell (Si-anode) | P45B, {pd.T_ONSTATION_REQ:.1f} h | P45B, {pd.FB_T_MID:.2f} h | P45B, {pd.FB_T_SHORT:.2f} h |
|---|---:|---:|---:|---:|
| usable Wh/kg (as built) | {n(pd.PACK_WH_KG_USABLE,1)} | {n(pd.FALLBACK_WH_KG_USABLE,1)} | {n(pd.FALLBACK_WH_KG_USABLE,1)} | {n(pd.FALLBACK_WH_KG_USABLE,1)} |
| MTOW at the fixed point, kg | **{n(pd._SIZED['m'],2)}** | {col(fb,'m','.2f')} | {col(fb2,'m','.2f')} | {col(fb1,'m','.2f')} |
| wing area, m² | {n(pd._SIZED['S'],3)} | {col(fb,'S','.3f')} | {col(fb2,'S','.3f')} | {col(fb1,'S','.3f')} |
| pack, kg | {n(pd._SIZED['m_pack'],2)} | {col(fb,'m_pack','.2f')} | {col(fb2,'m_pack','.2f')} | {col(fb1,'m_pack','.2f')} |
| cruise power, W | {n(pd._SIZED['mission']['P'],0)} | {colm(fb,'P','.0f')} | {colm(fb2,'P','.0f')} | {colm(fb1,'P','.0f')} |

**R-PD-CELL**: the baseline is a silicon-anode 21700 class ({n(pd.BASELINE_CELL['Wh_kg'],0)} Wh/kg at cell level, manufacturer announcement, quote-only, no published −40 °C rating); the qualification is a cell on the bench, capacity at 0.2 C from +25 to {pd.T_AMB_MIN:.0f} °C, and cycle life. The same bay takes a {pd.PACK_FALLBACK['S']}S{pd.PACK_FALLBACK['P']}P P45B pack at the same mass and gives **{n(pd.T_ONSTATION_FALLBACK,2)} h**.

The frozen aircraft rounds the wing up to the next 0.05 m² and the pack up to whole strings, so it carries {n(pd.E_MARGIN_WH,0)} Wh of string margin and lands at **{n(mtow,2)} kg**.

### 3. Frozen geometry

| Item | Value | Basis |
|---|---|---|
| Wing area S | {n(pd.S_REF,3)} m² | launcher rule, rounded up (W/S {n(mtow/pd.S_REF,2)} ≤ {n(pd.WS_RULE,2)}) |
| Span / aspect ratio | {n(pd.B_SPAN,3)} m / {n(pd.AR,1)} | endurance-biased |
| Root / tip chord | {n(pd.C_ROOT,3)} / {n(pd.C_TIP,3)} m | taper {pd.TAPER} |
| MAC | {n(pd.MAC,4)} m at y = {n(pd.Y_MAC,3)} m | computed |
| Airfoil | {pd.AIRFOIL}, t/c {pd.TC_WING:.0%}, c_l,max {pd.CLMAX_2D} | UIUC LSAT vol. 1, Re 3e5–5e5 — the Re this wing flies at |
| Washout / dihedral / incidence | {pd.TWIST:.1f}° / {pd.DIHEDRAL:.1f}° / {pd.INCIDENCE:.1f}° | incidence = cruise α at C_L {n(pd.CL_CRUISE,3)} |
| Layout | high wing, pod, twin boom, pusher | wing root LE at {pd.X_LE_ROOT:.3f} m from the nose, solved for balance (R-PD-CG) |
| Pod | {pd.L_POD:.2f} m × ⌀{n(pd.D_POD_EQ,3)} m | root chord + {n(pd.POD_AFT_OF_TE,3)} m aft of the TE for the recovery bay (`loft`) |
| Horizontal tail | {n(pd.S_HT,3)} m², V_h {pd.VH:.2f}, arm {n(pd.L_TAIL,3)} m | Raymer 6.4, corrected by layer 2 |
| Fins (2) | {n(pd.S_VT,3)} m² each, V_v {pd.VV:.3f} | at the boom ends |
| Propulsion | R-PD-MOTOR: {pd.MOTOR_POWER_FACTOR:.2f}× the U11's WOT power, {n(pd.MOTOR_MASS,2)} kg; {pd.PROP_D_IN:.0f} in pusher, 12S | `prop`'s pair |

### 4. The pack, and whether it fits

{p['S']}S{p['P']}P = {p['n']} cells at {pd.V_BUS_NOM:.1f} V nominal: {n(p['E_nom'],0)} Wh nominal, **{n(p['E_usable'],0)} Wh usable** at {pd.DOD_USABLE:.0%} DoD, {n(p['m_cells'],2)} kg of cells in a {n(p['m_pack'],2)} kg pack ({pd.PACK_CELL_FRAC:.1%} cell fraction as `install` builds it), {n(p['vol']*1000,1)} L. Cruise draws {n(pd.P_CRUISE_W/pd.V_BUS_NOM,1)} A, {n(pd.P_CRUISE_W/pd.V_BUS_NOM/(p['P']*p['cell']['Ah']),2)} C. The pod's {n(pd.volume_closure()['pod_bay']*1000,0)} mm bay takes the cells vertical, {pd.volume_closure()['cols']} across, in {'one layer' if pd.volume_closure()['fits_1'] else 'two layers' if pd.volume_closure()['fits_2'] else 'NEITHER layout — R-PD-VOL'}.

Two hardware limits are written as requirements rather than hidden: the pack is held above +5 °C by its own heater film and that heater's energy is `env`'s (R-PD-PACK-T); and the Starlink Mini is rated to {pd.STARLINK_T_MIN:.0f} °C against a {pd.T_AMB_MIN:.0f} °C envelope (R-PD-SL-T).

### 5. Drag build-up at the design cruise

At {n(pd.V_CRUISE_DESIGN,2)} m/s TAS, {n(pd.CRUISE_ALT,0)} m, ρ {pd.RHO_CR:.3f}:

| Component | ΔC_D0 | share |
|---|---:|---:|
{drag_rows}
| **total** | **{CD0:.5f}** | e {e:.3f}, k {k:.4f} |

C_D0 is {n(CD0,5)} loaded against {n(CD0_clean,5)} clean: the payload set is {n((CD0-CD0_clean)/CD0*100,0)}% of the drag, and **the two mast gimbals alone are {mast_share:.0%}** on six bare 12 mm masts (R-PD-MAST — faired or retractable masts are worth a re-run). L/D at cruise is {n(pd.LD_CRUISE,2)} at C_L {n(pd.CL_CRUISE,3)}; the endurance optimum would be at C_L {n(math.sqrt(3*CD0/k),3)}, above the 1.3 V_s cap, so the aircraft cruises on its stall margin, not on its polar. The wing–body junction is charged Raymer's *filleted* Q = {pd.Q_INTERFERENCE['wing']:.2f}, so the fillet is mandatory (R-PD-FILLET, {n((pd.drag_polar(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR, q_wing=pd.Q_WING_UNFILLETED)[0]/CD0-1)*100,1)}% of C_D0 if not built).

### 6. Weight and balance

Datum at the pod nose. Basis is stated per row; **{sum(r[1] for r in pd.MASS_ITEMS if 'CITED' in r[4])/mtow:.0%} of MTOW is a CITED layer-3 build-up**, the pack is computed cell by cell, and the rest are manufacturer or ASSUMED class figures.

| Item | kg | x (m) | %MAC | basis |
|---|---:|---:|---:|---|
{rows}
| **MTOW** | **{n(mtow,3)}** | {n(pd.statement()[1],3)} | {pd.cg_frac(pd.statement()[1]):.1%} | |

Nothing burns, so the CG envelope is set by **what is bolted on**: the cooled gimbal or the lighter salvage fit, the mast gimbals (workshop-swappable per the spec-card), the Starlink terminal.

| Fit | kg | CG %MAC | static margin |
|---|---:|---:|---:|
{cg_rows}

Neutral point {x_np:.2%} MAC (handbook downwash {pd.deps_da_handbook():.3f}); the pack station is the one lever this file moves and it is at {pd.X_PACK_C:.3f} m against a most-aft {n(pd.pack_station_to_close(),3)} m for the {pd.SM_GATE:.0%} gate.

### 7. Propulsion and launch

The propeller efficiencies (η {pd.ETA_PROP_CRUISE:.3f} cruise, {pd.ETA_PROP_CLIMB:.3f} climb) and the wide-open-throttle power table are `prop`'s BEMT, cited. The U11's 60 A rating is a torque limit, so the power available rises with altitude to 5 km; the baseline carries {pd.MOTOR_POWER_FACTOR:.2f}× it ({n(pd.shaft_power_available(0.0, pd.RHO_SL),0)} W shaft at sea level). Cruise takes {n(pd.P_CRUISE_W,0)} W electrical. Static thrust is {n(pd.static_thrust(pd.shaft_power_available(0.0, pd.RHO_SL), pd.RHO_SL),1)} N (T/W {n(pd.static_thrust(pd.shaft_power_available(0.0, pd.RHO_SL), pd.RHO_SL)/(mtow*pd.G0),3)}).

Launch at {pd.CAT_EXIT_V_FACTOR:.1f} V_s is {n(lc['V_exit'],2)} m/s at sea level, **{n(lc['KE'],0)} J** — {n(lc['KE']/pd.CAT_KE_L1,2)}× the {n(pd.CAT_KE_L1,0)} J the build page sized the LE catapult on — at {n(lc['a_g'],2)} g mean on the {pd.CAT_STROKE:.2f} m stroke. At the hot-high corner: {n(lc_c['V_exit'],2)} m/s, {n(lc_c['a_g'],2)} g mean, {n(lc_c['a_g']*pd.CAT_PEAK_TO_MEAN,2)} g peak against {pd.CAT_G_MAX:.1f}. Climb gradient at release {n(lc['grad'],3)} against a {pd.CAT_CLIMB_GATE:.2f} gate: {'met' if lc['grad'] >= pd.CAT_CLIMB_GATE else 'FAILED'}. The gimbal's own shock rating is quote-only (R-PD-GIMBAL-G).

### 8. Performance

| | |
|---|---|
| Design cruise (R-PD-VC) | **{n(pd.V_CRUISE_DESIGN,2)} m/s TAS** = {n(pd.V_CRUISE_EAS,2)} m/s EAS at {n(pd.CRUISE_ALT,0)} m, {n(pd.P_CRUISE_W,0)} W, L/D {n(pd.LD_CRUISE,2)} |
| Climb {n(pd.FIELD_ELEV_DESIGN,0)} → {n(pd.CRUISE_ALT,0)} m | {n(ms['E_climb'],0)} Wh in {n(ms['t_climb']/60,1)} min |
| On station, design point | **{n(pd.T_ONSTATION_AVAIL,2)} h** ({'met' if pd.T_ONSTATION_AVAIL >= pd.T_ONSTATION_REQ else 'FAILED'} against {pd.T_ONSTATION_REQ:.1f}) |
| 1,500 m field, ISA{pd.DT_HOT:+.0f} (Sahel, mountain) | {n(t_hot,2)} h |
| 500 m field, ISA{pd.DT_COLD:+.0f} (arctic, before heater energy) | {n(t_cold,2)} h |
| Service ceiling, RoC 0.5 m/s | {n(pd.service_ceiling(),0)} m ISA — set by the motor's back-EMF rpm ceiling, not by density |
| Dead-stick glide from {n(pd.H_AGL_DESIGN,0)} m AGL | {n(rng_glide/1000,1)} km at L/D {n(ld_glide,2)} (build page: 38 km) |

The on-station figure moves {n(pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, m=mtow+2.0)[0]-pd.T_ONSTATION_AVAIL,2)} h per +2 kg and {n(pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, hotel=160.0)[0]-pd.T_ONSTATION_AVAIL,2)} h for a 160 W hotel.

### 9. What this layer issues and does not close

R-PD-MASS, R-PD-VC and R-PD-CELL above; R-PD-MOTOR (a motor of {pd.MOTOR_POWER_FACTOR:.2f}× the U11's power), R-PD-CG (the wing station), R-PD-PROP (the map), R-PD-PACK-T (heater energy), R-PD-SL-T (Starlink at −40 °C), R-PD-GIMBAL-G (rail g on the turret), R-PD-FILLET, R-PD-TURRET (C_D {pd.CD_TURRET:.2f} on the {pd.GIMBAL_D*1000:.0f} mm N6 turret, `isr`'s bare figure), R-PD-MAST, and **R-PD-MWIR**: the ~7.5 cm/px "identify" figure on the F.7E page is the 4K EO channel; the 640×512 cooled MWIR at 15 µm through an 85 mm lens gives **{n(pd.H_AGL_DESIGN*15e-6/0.085*100,0)} cm/px**, which is detect-grade, and the night/all-weather ID role the block exists for needs a focal length `isr` must state.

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
