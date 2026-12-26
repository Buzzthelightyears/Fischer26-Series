#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_isr.md from fischer26e_isr.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_isr as isr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_isr.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        isr.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    eo = isr.EO_ID_NORDIC
    m85 = isr.MWIR_85_NORDIC
    m300 = isr.MWIR_300_NORDIC
    g0, g45 = isr.GEO_CASES[0.0], isr.GEO_CASES[45.0]
    cands = isr.footprint_ratio_candidates()
    sw_claim, _, cov_claim = isr.swath_and_coverage(isr.EO_F_WIDE_CLAIM, isr.EO_PITCH, isr.EO_NX)
    cov_l1 = sw_claim * isr.V_CRUISE_L1 * 3.6 / 1000
    cov_nolap = sw_claim * isr.V_GROUND * 3.6 / 1000

    gsd_rows = "\n".join(
        f"| {name} | {f*1000:.1f} | {isr.gsd_nadir(f, p):.3f} | {isr.footprint(f, p, nx, ny)[0]:,.0f} | "
        f"{isr.swath_and_coverage(f, p, nx)[2]:.1f} | {claim} |"
        for name, f, p, nx, ny, claim in (
            ("EO wide end", isr.EO_F_WIDE, isr.EO_PITCH, isr.EO_NX, isr.EO_NY, "—"),
            ("EO at the 'wide' claim", isr.EO_F_WIDE_CLAIM, isr.EO_PITCH, isr.EO_NX, isr.EO_NY,
             f"{isr.F7E_GSD_WIDE:.2f} m/px 'wide' (not the wide end)"),
            ("EO at the ID claim", isr.EO_F_ID, isr.EO_PITCH, isr.EO_NX, isr.EO_NY,
             f"{isr.F7E_GSD_ID*100:.1f} cm/px 'ID'"),
            ("EO narrow end", isr.EO_F_NARROW, isr.EO_PITCH, isr.EO_NX, isr.EO_NY, "—"),
            ("MWIR zoom wide end", isr.MWIR_F_ZOOM_WIDE, isr.MWIR_PITCH, isr.MWIR_NX, isr.MWIR_NY, "—"),
            ("MWIR through 85 mm", isr.F7E_MWIR_F, isr.MWIR_PITCH, isr.MWIR_NX, isr.MWIR_NY, "R-PD-MWIR"),
            ("MWIR zoom narrow end", isr.MWIR_F_ZOOM_NARROW, isr.MWIR_PITCH, isr.MWIR_NX, isr.MWIR_NY, "—")))

    def chain_row(name, c):
        return (f"| {name} | {c['f']*1000:.1f} | {c['gsd']:.3f} | {c['t_int']*1000:.2f} | {c['snr']:.1f} | "
                f"{c['smear']:.2f} | {c['jitter_px']:.2f} | {c['rer']:.3f} | **{c['niirs5']:.1f}** | {c['niirs4']:.1f} | "
                f"{', '.join(c['flags5']) or '—'} |")
    niirs_rows = "\n".join([
        chain_row("EO 'wide' (53 cm), day Nordic", isr.EO_WIDE_NORDIC),
        chain_row("EO ID (85 mm), day Nordic", eo),
        chain_row("EO ID (85 mm), day Sahel", isr.EO_ID_SAHEL),
        chain_row("EO narrow (146 mm), day Nordic", isr.eo_chain(isr.EO_F_NARROW)),
        chain_row("MWIR 85 mm, night Nordic", m85),
        chain_row("MWIR 85 mm, night Sahel dust", isr.MWIR_85_SAHEL),
        chain_row("MWIR 300 mm, night Nordic", m300),
        chain_row("MWIR 300 mm, night Sahel dust", isr.MWIR_300_SAHEL)])
    f_rows = "\n".join(
        f"| {k:.0f} | " + ("not reached" if isr.EO_F_FOR_NIIRS[k] is None else f"{isr.EO_F_FOR_NIIRS[k]*1000:.1f}") + " | "
        + ("not reachable through 300 mm" if isr.MWIR_F_FOR_NIIRS[k] is None else f"{isr.MWIR_F_FOR_NIIRS[k]*1000:.0f}") + " |"
        for k in (4.0, 5.0, 6.0, 7.0))
    jit_rows = "\n".join(
        f"| {j:.0f} | {isr.eo_chain(isr.EO_F_ID, jitter_floor=j)['niirs5']:.1f} | "
        f"{isr.mwir_chain(isr.MWIR_F_ZOOM_NARROW, jitter_floor=j)['niirs5']:.1f} | "
        f"{isr.mwir_chain(isr.F7E_MWIR_F, jitter_floor=j)['niirs5']:.1f} |"
        for j in (isr.GIMBAL_JITTER_BAND[0], isr.GIMBAL_JITTER_FLOOR_URAD, isr.GIMBAL_JITTER_BAND[1]))
    atm_rows = "\n".join(
        f"| {k} | {isr.slant_transmission(a, 'vis'):.3f} | {isr.slant_transmission(a, 'vis', 45):.3f} | "
        f"{isr.slant_transmission(a, 'mwir'):.3f} | {isr.slant_transmission(a, 'mwir', 45):.3f} |"
        for k, a in isr.ATMOSPHERES.items())
    mission_rows = "\n".join(
        f"| {name} | {ms['CD0']:.5f} | {ms['LD']:.2f} | {ms['P']:.0f} | {ms['t']:.2f} | {ms['t']-isr.T_ONSTATION_L1:+.2f} |"
        for name, ms in (
            (f"layer 1 as published (N6, C_D {isr.CD_TURRET_L1:.4f}, bare masts)", isr.MISSION_L1),
            (f"N6 re-derived here ({isr.TURRET_D_N6*1000:.0f} mm, {isr.GIMBAL_MASS_DELTA_N6:+.3f} kg), bare", isr.MISSION_N6_BARE),
            (f"N6, turret faired (C_D {isr.CD_TURRET_FAIRED:.3f})", isr.MISSION_N6_FAIRED),
            (f"masts faired (C_D {isr.CD_MAST_FAIRED:.3f})", isr.MISSION_MAST_FAIRED),
            ("N6, turret and masts faired", isr.MISSION_N6_ALL_FAIRED),
            (f"not taken: fixed-85 ({isr.TURRET_D_FIXED85*1000:.0f} mm, {isr.GIMBAL_MASS_DELTA_FIXED85:+.2f} kg), bare", isr.MISSION_FIXED85_BARE),
            (f"not taken: 15-300 zoom ({isr.TURRET_D_ZOOM*1000:.0f} mm, {isr.GIMBAL_MASS_DELTA_ZOOM:+.2f} kg), faired", isr.MISSION_ZOOM_FAIRED)))
    turret_rows = "\n".join(
        f"| {name} | {t['D']*1000:.0f} | {t['payload']:.2f} | {t['shell']:.2f} | {t['mech']:.2f} | **{t['mass']:.2f}** | "
        f"{t['mass']-isr.GIMBAL_MASS_L1:+.2f} | {t['power']:.0f} |"
        for name, t in ((f"fixed {isr.F7E_MWIR_F*1000:.0f} mm MWIR + 4K EO", isr.TURRET_FIXED85),
                        (f"zoom to {isr.MWIR_F_N6*1000:.0f} mm (night NIIRS 6) + 4K EO", isr.TURRET_N6),
                        (f"{isr.MWIR_F_ZOOM_WIDE*1000:.0f}-{isr.MWIR_F_ZOOM_NARROW*1000:.0f} mm zoom + 4K EO", isr.TURRET_ZOOM)))
    geo_rows = "\n".join(
        f"| {look:.0f} | {g['sx']:.2f} | {g['sy']:.2f} | **{g['cep50']:.2f}** | {g['cep90']:.2f} | {g['grubbs']:.2f} |"
        for look, g in isr.GEO_CASES.items())
    for_rows = "\n".join(f"| {k} | {v/isr._FOR_N:.1%} |" for k, v in sorted(isr.FOR_COUNTS.items(), key=lambda kv: -kv[1]))
    r = isr.RETRACT
    req = pd.T_ONSTATION_REQ
    conv_rows = "\n".join(
        f"| {name} | {a:.5g} | {b:.5g} | {a-b:+.3g} | {tol:.3g} | {'converged' if abs(a-b) <= tol else '**finding**'} | `{sym}` |"
        for name, a, b, _u, tol, sym in isr.CONVERGENCE)
    retract_txt = (f"the ball needs {n(r['need_h']*1000,0)} mm of pod depth at its station and the re-baselined pod has "
                   f"~{n(r['local_h']*1000,0)} mm there — "
                   + (f"a **{n(r['deficit']*1000,0)} mm deficit** (v1: {n(isr.RETRACT_DEFICIT_V1*1000,0)} mm on the "
                      f"{n(isr.TURRET_D_CLASS*1000,0)} mm ball), and a pod of D_eq {n(r['d_pod_eq_needed']*1000,0)} mm "
                      f"(this one is {n(pd.D_POD_EQ*1000,0)} mm) would be needed: **it does not retract**"
                      if r['deficit'] > 0 else "enough: it retracts")
                   + f". The pack block starts {n(r['clear_x']*1000,0)} mm aft of the ball"
                   + (" and is not the obstacle lengthwise" if r['clear_x'] >= isr.RETRACT_CLEARANCE else " and IS in the way")
                   + (f"; the avionics tray at x {pd.X_AVIONICS:.2f} m sits inside the ball footprint" if r['avionics_in_ball'] else ""))
    bl = isr.BLISTER
    blister_txt = (f"A retract that fits needs a local round turret station — a {n(bl['D']*1000,0)} mm blister (ball + "
                   f"{n(isr.RETRACT_CLEARANCE*1000,0)} mm clearance each side + {n(isr.BLISTER_WALL_T*1000,0)} mm wall; loft's turret section), "
                   f"{n(bl['depth_in']*1000,0)} mm deep inside against {n(bl['need_h']*1000,0)} mm needed. On layer 1's pod it adds "
                   f"{n(bl['dswet'],4)} m² of wetted area and {n(bl['m_shell']*1000,0)} g of shell; through `pd.drag_polar` "
                   f"(the pod's form factor on L/D_max, its wetted area, the allowances re-taken) it is C_D·A {bl['dCDA']*1e4:+.1f} cm² "
                   f"and {bl['dt']:+.3f} h on station at layer 1's MTOW (the whole pod grown to that section, the bound: "
                   f"{bl['dCDA_whole']*1e4:+.1f} cm², {bl['dt_whole']:+.3f} h). `rec` prices the landings and the masses of both options. "
                   f"**Adopted (A-50): `TURRET_RETRACTS = {isr.TURRET_RETRACTS}`** — "
                   + ("the turret retracts into the blister." if isr.TURRET_RETRACTS else
                      "no retract; the ball rides proud through the landing on a bag sized to hold it clear, and `rec` reads this symbol."))
    holds = lambda t: "holds" if t >= req else "fails"
    hit711 = [nm for nm, v in cands if abs(v / isr.F7E_FOOTPRINT_RATIO - 1) < 0.05]
    nearest = min(cands, key=lambda kv: abs(math.log(kv[1] / isr.F7E_FOOTPRINT_RATIO)))

    md = f"""<a id="fischer26e-isr"></a>
<!-- page: /chapters/fischer26e-sensor-geometry.html | slug: fischer26e-sensor-geometry -->

```yaml
id: "F.E-ISR"
title: Fischer 26E — Sensor Geometry and the Turret
cluster: FISCHER26
source: /chapters/fischer26e-sensor-geometry.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.7A"]
related: ["F.E-DYN", "F.E-SYS", "F.E-REC", "F.E-LOFT"]
influences: ["F.E-PD", "F.E-MASS", "F.E-LOFT", "F.E-SYS", "F.7E"]
status: reference
trl: 2
```

## Fischer 26E — Sensor Geometry and the Turret

*Source page:* `/chapters/fischer26e-sensor-geometry.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-ISR

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Both channels of the belly turret as sensors; NIIRS by the GIQE (version 5 primary, version 4 check) from a computed MTF, edge response and photon-budget SNR; swath and coverage at the derived cruise speed; the atmosphere over the slant path in three named climates; motion and line-of-sight jitter; the geolocation CEP; the turret and the mast set as drag handed back to layer 1's polar and mission; the field of regard, the retract question and the salvage EO fit. Closes R-PD-MWIR and R-PD-TURRET. Computed by `fischer26e_isr.py`; this page is generated from it.

> **KEY TAKEAWAY:** On the re-baselined aircraft ({n(pd.MTOW,1)} kg, {n(isr.V_GROUND,2)} m/s at {n(isr.H_AGL,0)} m AGL) the operator's adopted **N6 turret** — a {n(isr.MWIR_F_N6*1000,0)} mm MWIR zoom plus 4K EO in a {n(isr.TURRET_D_N6*1000,0)} mm ball at {n(isr.GIMBAL_MASS_N6,2)} kg (R-ISR-6 closed) — {'converges on' if isr.CONVERGED else 'does NOT converge on'} the snapshot layer 1 now carries: mass {isr.GIMBAL_MASS_N6-pd.GIMBAL_MASS:+.3f} kg, bare C_D {isr.CD_TURRET_BARE-pd.CD_TURRET:+.4f}, on station {isr.T_ONSTATION_N6_BARE-pd.T_ONSTATION_AVAIL:+.3f} h. It {holds(isr.T_ONSTATION_N6_BARE)} the {req:.1f} h requirement bare ({n(isr.T_ONSTATION_N6_BARE,2)} h), {n(isr.T_ONSTATION_N6_FAIRED,2)} h with a turret fairing and {n(isr.T_ONSTATION_N6_ALL_FAIRED,2)} h with the masts faired too; faired masts are worth **{isr.MAST_FAIR_GAIN_H:+.2f} h** against the turret fairing's {isr.T_ONSTATION_N6_FAIRED-isr.T_ONSTATION_N6_BARE:+.2f} h — {'the larger lever' if isr.MAST_FAIR_GAIN_H > isr.T_ONSTATION_N6_FAIRED-isr.T_ONSTATION_N6_BARE else 'the smaller lever'} (v1 {isr.MAST_FAIR_GAIN_V1_H:+.2f} h on a {pd.T_ONSTATION_F7E:.0f} h station). The imaging claims come apart into two channels: the **7.5 cm/px "ID"** is the **EO** at {n(isr.EO_F_ID*1000,0)} mm and rates **NIIRS {n(isr.NIIRS_EO_ID_NORDIC,1)}** (not the {n(isr.giqe5(isr.GSD_EO_ID, 0.9, 200.0),1)} its GSD alone would give — the {isr.GIMBAL_JITTER_FLOOR_URAD:.0f} µrad turret floor is {n(eo['jitter_px'],1)} px at the ID IFOV, R-ISR-1); the **MWIR** through 85 mm is **{n(isr.GSD_MWIR_85*100,0)} cm/px, NIIRS {n(isr.NIIRS_MWIR_85_NORDIC,1)}**, the N6's {n(isr.MWIR_F_N6*1000,0)} mm gives night NIIRS 6, and **NIIRS 7 at night is {'not reachable' if isr.MWIR_F_FOR_NIIRS[7.0] is None else 'reachable'}** through 300 mm ({n(isr.NIIRS_MWIR_300_NORDIC,1)}). The {isr.F7E_COVERAGE_KM2_H:.0f} km²/h is the {isr.F7E_GSD_WIDE:.2f} m/px swath at the encyclopedia's {isr.V_CRUISE_L1:.1f} m/s with no sidelap ({n(cov_l1,1)}); at {n(isr.V_GROUND,2)} m/s with {isr.SIDELAP:.0%} sidelap it is **{n(cov_claim,1)} km²/h**. The N6 ball **{'does not retract' if r['deficit'] > 0 else 'retracts'}** into the new pod (deficit {n(r['deficit']*1000,0)} mm; a {n(isr.BLISTER['D']*1000,0)} mm blister would take it at {isr.BLISTER['dt']:+.3f} h, and the adopted choice is **{'retract' if isr.TURRET_RETRACTS else 'no retract'}**, A-50), the geolocation CEP50 is **{n(isr.CEP50_NADIR,2)} m at nadir** ({n(isr.CEP50_45,2)} m at 45°) and is an INS claim, and the F.7E's {isr.F7E_FOOTPRINT_RATIO:.0f}× footprint figure is reproduced by {'the ' + hit711[0] if hit711 else 'no pairing of the stated channels'}.

### Re-baseline 2 convergence

This file's owned figures, re-derived on the new aircraft, against the CITED snapshot `fischer26e_pd.py` now carries (a difference outside tolerance would be a finding, not an error):

| figure | isr | pd snapshot | Δ | tolerance | verdict | pd symbol |
|---|---:|---:|---:|---:|---|---|
{conv_rows}

### 1. The two channels and what the F.7E figures belong to

EO: {isr.EO_NX}×{isr.EO_NY} at {isr.EO_PITCH*1e6:.1f} µm, {n(isr.EO_F_WIDE*1000,1)}–{n(isr.EO_F_NARROW*1000,0)} mm ({isr.F7E_ZOOM_RATIO:.0f}×, which is the F.7E's "34×"), f/{isr.EO_FNUM_MIN:.1f}–f/{n(isr.eo_fnum(isr.EO_F_NARROW),1)}. The pitch is fixed by the ID claim: it is the one pairing that puts 7.5 cm/px through the 85 mm the MWIR table implies. MWIR: {isr.MWIR_NX}×{isr.MWIR_NY} at {isr.MWIR_PITCH*1e6:.0f} µm, f/{isr.MWIR_FNUM:.0f}, through either the 85 mm fixed or a {isr.MWIR_F_ZOOM_WIDE*1000:.0f}–{isr.MWIR_F_ZOOM_NARROW*1000:.0f} mm zoom. All at {n(isr.H_AGL,0)} m AGL and {n(isr.V_GROUND,2)} m/s ground speed (`pd.V_CRUISE_DESIGN`).

| Channel / focal length | f mm | GSD m/px | swath m | km²/h at {isr.SIDELAP:.0%} sidelap | F.7E claim |
|---|---:|---:|---:|---:|---|
{gsd_rows}

The {isr.F7E_ZOOM_RATIO:.0f}× is the EO optical zoom ratio. The **{isr.F7E_FOOTPRINT_RATIO:.0f}×** is reproduced by {'the ' + hit711[0] if hit711 else 'no pairing of the stated channels'}; the nearest is the {nearest[0]} at {n(nearest[1],0)}× (R-ISR-7: the page must define it or drop it).

### 2. NIIRS by the GIQE

System MTF = diffraction × wavefront error × detector × smear × jitter; RER and the edge overshoot are integrated from it; SNR is a photon budget (a solar-irradiance model on GIQE 4's 7 %/15 % reflectance pair for EO; a Planck integral giving NETD {n(isr.MWIR_NETD_K*1000,1)} mK at {n(isr.MWIR_T_INT_S*1000,1)} ms for the MWIR, on a {isr.MWIR_DT_GIQE:.0f} K target). GIQE 5 (Harrington 2015) is primary and GIQE 4 (Leachtenauer 1997) the check; both were fitted on visible imagery and a flag marks extrapolation outside their band. No public IR GIQE exists: the MWIR rows apply the visible fit to the MWIR chain.

| Mode | f mm | GSD m | t ms | SNR | smear px | jitter px | RER | GIQE 5 | GIQE 4 | outside |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
{niirs_rows}

| NIIRS | EO day, mm | MWIR night, mm |
|---:|---:|---:|
{f_rows}

Against the F.7E's 4 / 5 / 7: the "wide" EO rates {n(isr.EO_WIDE_NORDIC['niirs5'],1)}, the MWIR through 85 mm rates {n(isr.NIIRS_MWIR_85_NORDIC,1)}, and the EO ID rates {n(isr.NIIRS_EO_ID_NORDIC,1)} in Nordic light and {n(isr.NIIRS_EO_ID_SAHEL,1)} in Sahel light. The jitter floor is what sets the last figure:

| turret floor µrad | EO ID NIIRS | MWIR 300 mm | MWIR 85 mm |
|---:|---:|---:|---:|
{jit_rows}

### 3. Atmosphere, range, motion

Beer-Lambert on LOWTRAN-7-class band coefficients with {isr.AEROSOL_SCALE_KM:.1f} km aerosol and {isr.H2O_SCALE_KM:.1f} km water scale heights, integrated along the real slant:

| Condition | vis nadir | vis 45° | MWIR nadir | MWIR 45° |
|---|---:|---:|---:|---:|
{atm_rows}

Range by the Johnson criteria (N50 {isr.JOHNSON_N50[0][1]:.0f}/{isr.JOHNSON_N50[1][1]:.0f}/{isr.JOHNSON_N50[2][1]:.1f} cycles, threshold SNR {isr.SNR_THRESHOLD_RANGE:.1f}, the older method) is in the listing: the MWIR through 300 mm detects a truck at {n(isr.range_limit(isr.mwir_chain, isr.MWIR_F_ZOOM_NARROW, isr.TARGETS[2][1], 1.0, lambda tau, c: isr.TARGETS[2][2]*tau/c['netd'], isr.NORDIC_CLEAR, 'mwir', isr.MWIR_PITCH)/1000,1)} km in the Nordic clear case and identifies it at {n(isr.range_limit(isr.mwir_chain, isr.MWIR_F_ZOOM_NARROW, isr.TARGETS[2][1], 6.4, lambda tau, c: isr.TARGETS[2][2]*tau/c['netd'], isr.NORDIC_CLEAR, 'mwir', isr.MWIR_PITCH)/1000,1)} km. Forward motion at {n(isr.V_GROUND,2)} m/s smears {n(eo['smear_v'],2)} px on the EO ID channel in Nordic light (the exposure runs to its {isr.EO_T_INT_MAX*1000:.0f} ms cap under a {isr.EO_SUN_ELEV_NORDIC:.0f}° sun) and {n(m300['smear_v'],2)} px on the MWIR at 300 mm. The airframe's rates — the {isr.BODY_RATE_RMS_ASSUMED:.1f} °/s placeholder and `dyn`'s {isr.DYN_Q_RMS_DPS_CITED:.2f} / {isr.DYN_P_RMS_DPS_CITED:.2f} °/s — come through a {isr.GIMBAL_LOOP_BW_HZ:.0f} Hz loop at {n(20*math.log10(isr.BODY_RATE_BW_HZ/isr.GIMBAL_LOOP_BW_HZ/math.sqrt(1+(isr.BODY_RATE_BW_HZ/isr.GIMBAL_LOOP_BW_HZ)**2)),0)} dB and smear at most {n(max(isr.jitter_budget(isr.EO_F_ID, isr.EO_PITCH, rr, eo['t_int'])[2] for rr in (isr.BODY_RATE_RMS_ASSUMED, isr.DYN_Q_RMS_DPS_CITED, isr.DYN_P_RMS_DPS_CITED)),2)} px on the EO ID channel; the roll about the LOS that a two-axis turret cannot reject at nadir (`dyn`) moves the EO frame corner {n(math.radians(isr.DYN_P_RMS_DPS_CITED)*eo['t_int']*0.5*math.hypot(isr.EO_NX, isr.EO_NY),2)} px.

### 4. Geolocation

| look angle | σ along m | σ cross m | CEP50 m | CEP90 m | Grubbs |
|---:|---:|---:|---:|---:|---:|
{geo_rows}

The attitude term ({isr.GEO_ATT_PITCH_ROLL:.2f}° pitch/roll, {isr.GEO_ATT_HEADING:.2f}° heading, aided MEMS class) dominates: {n(isr.H_AGL*math.radians(isr.GEO_ATT_PITCH_ROLL),1)} m at nadir. The SDK page's {isr.SDK_CEP_M:.1f} m is reproduced at nadir ({n(isr.CEP50_NADIR/isr.SDK_CEP_M,2)}×) and is {n(isr.CEP50_45/isr.SDK_CEP_M,2)}× that at 45°. The "{isr.F7E_AGL_SIGMA:.0f} m AGL" is GNSS-minus-DEM ({n(isr.AGL_SIGMA_GNSS,1)} m σ); barometric-minus-DEM is {n(isr.AGL_SIGMA_BARO,1)} m at {n(pd.CRUISE_ALT,0)} m, so the claim assumes GNSS (R-ISR-4).

### 5. The turret and the masts as drag — handed back to layer 1

Hoerner ch. III/V anchors on frontal area (sphere {isr.CD_SPHERE_SUBCRIT:.2f} subcritical, hemisphere on a wall {isr.CD_HEMISPHERE_WALL:.2f}, faired protuberance {isr.CD_HALF_BODY_FAIRED:.2f}) with a stated interpolation on exposed height: the {n(isr.TURRET_D_N6*1000,0)} mm N6 ball at {isr.TURRET_EXPOSED_L1:.0%} exposed and Re {n(isr.turret_re(isr.TURRET_D_N6),0)} ({'subcritical' if isr.turret_re(isr.TURRET_D_N6) < isr.RE_SPHERE_CRIT else 'supercritical'}) is **C_D {n(isr.CD_TURRET_BARE,3)} bare, {n(isr.CD_TURRET_FAIRED,3)} with an aft fairing**. A faired mast (strut t/c {isr.CD_STRUT_SECTION_TC:.2f}, {n(isr.MAST_FAIRING_CHORD*1000,0)} mm chord, laminar at Re {n(isr.cd_mast_faired()[1],0)}) is C_D {n(isr.CD_MAST_FAIRED,3)} against the bare cylinder's {pd.CD_MAST:.2f}. Every row below is `pd.drag_polar()` and `pd.endurance_at()` with `pd.CD_TURRET`, `pd.GIMBAL_D` and `pd.CD_MAST` set and restored:

| Case | CD0 | L/D | P W | on station h | Δh |
|---|---:|---:|---:|---:|---:|
{mission_rows}

### 6. The turret as a mass and a volume

Folded optical train at {isr.TURRET_TRAIN_FILL:.0%} of the ball, shell {isr.TURRET_SHELL_KG_PER_M2:.0f} kg/m², mechanism {isr.TURRET_MECH_MASS_BASE:.2f} kg + {isr.TURRET_MECH_MASS_PER_KG:.2f} kg/kg scaled with the ball from the F.7E-class anchor ({isr.GIMBAL_MASS_CLASS:.2f} kg, {n(isr.TURRET_D_CLASS*1000,0)} mm; all ASSUMED class proportions). Δ is against `pd.GIMBAL_MASS` = {n(pd.GIMBAL_MASS,3)} kg, the N6:

| Turret | ball mm | payload kg | shell kg | mech kg | total kg | Δ vs pd | W |
|---|---:|---:|---:|---:|---:|---:|---:|
{turret_rows}

Layer 1's row is now the N6 (operator decision 2026-09-28; R-ISR-6 closed), {n(isr.GIMBAL_MASS_L1,3)} kg in a {n(isr.TURRET_D_L1*1000,0)} mm ball; re-derived here at the new cruise speed it is {n(isr.GIMBAL_MASS_N6,3)} kg with a {n(isr.MWIR_F_N6*1000,1)} mm lens (v1 {n(isr.MWIR_F_N6_V1*1000,0)} mm). The full-fit CG with it is {isr.cg_with_gimbal(isr.GIMBAL_MASS_N6)[1]:.1%} MAC (SM {isr.cg_with_gimbal(isr.GIMBAL_MASS_N6)[2]:.1%}, {'inside' if isr.cg_with_gimbal(isr.GIMBAL_MASS_N6)[2] <= pd.SM_GATE_HI else 'OUTSIDE'} the {pd.SM_GATE_HI:.0%} forward gate). The alternatives not taken, priced on this aircraft with the pack frozen: the fixed-85 turret ({n(isr.GIMBAL_MASS_FIXED85,2)} kg) {holds(isr.T_ONSTATION_FIXED85_BARE)} {req:.1f} h at {n(isr.T_ONSTATION_FIXED85_BARE,2)} h bare but gives no night NIIRS 6; the 15–300 zoom ({n(isr.GIMBAL_MASS_ZOOM,2)} kg) {holds(isr.T_ONSTATION_ZOOM_FAIRED)} it at {n(isr.T_ONSTATION_ZOOM_FAIRED,2)} h faired.

### 7. Field of regard and the retract question

Ray march from the ball centre (x {pd.X_GIMBAL:.2f} m, z {n(isr.TURRET_Z_CENTRE,4)} m — layer 1's Z_GIMBAL {pd.Z_GIMBAL:.3f} does not put {isr.TURRET_EXPOSED_L1:.0%} of the ball below the belly; UPSTREAM FINDING, nil effect on the CG) against pod, wing, booms, prop disc, mast gimbals and tail: **{isr.FOR_CLEAR_FRAC:.1%} of the lower hemisphere is clear**.

| Blocked by | share of lower hemisphere |
|---|---:|
{for_rows}

The prop disc occupies the aft sector between the horizon and {n(-isr.PROP_DEPRESSION_BOTTOM,1)}° depression over ±{n(isr.PROP_HALF_AZ,1)}° of azimuth; the camera looks forward and down. **Retract:** {retract_txt}. {blister_txt} Without a retract the airbag must hold the pod stroke + ball off the ground ({n(r['bag_height']*1000,0)} mm by layer 2's energy method; `rec` sizes it) and the turret is qualified to {sd.GIMBAL_G_LAND:.0f} g × {sd.SF_ULT:.1f} on its mount with the dewar live, and to the rail's {n(pd.launch_case()['a_g'],2)} g every launch (R-ISR-5, closing R-PD-GIMBAL-G and R-SD-GIMBAL-LAND as a requirement).

### 8. The salvage fit

The Supercam EO-only gimbal ({isr.SUPERCAM_NX}×{isr.SUPERCAM_NY} at {isr.SUPERCAM_PITCH*1e6:.1f} µm, {n(isr.SUPERCAM_F_NARROW*1000,0)} mm, {isr.SUPERCAM_JITTER_URAD:.0f} µrad class) gives {n(isr.GSD_SALVAGE_NARROW,3)} m/px and NIIRS {n(isr.NIIRS_SALVAGE_NARROW,1)} by day ({n(isr.NIIRS_SALVAGE_NARROW-isr.NIIRS_EO_ID_NORDIC,1)} against the canonical EO, the jitter again) and nothing at night; the CG case is layer 1's.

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
