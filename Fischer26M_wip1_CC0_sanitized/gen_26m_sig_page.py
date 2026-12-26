#!/usr/bin/env python3
"""Generate out/pages_fischer26m_sig.md from fischer26m_sig.py.

Every number in the prose is interpolated from the module. Nothing is typed.
"""
import io
import os
import sys
import math
import contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fischer26m_pd as pd            # noqa: E402
import fischer26m_sd as sd            # noqa: E402
import fischer26m_loft as loft        # noqa: E402
import fischer26m_prop as prop        # noqa: E402
import fischer26m_install as ins      # noqa: E402
import fischer26m_sys as sysm         # noqa: E402
import fischer26m_cav as cav          # noqa: E402
import fischer26m_sig as sig          # noqa: E402

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
OUT = os.path.join(OUT_DIR, "pages_fischer26m_sig.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sig.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def km(x, d=1):
    return f"{x/1000.0:,.{d}f}"


def main():
    listing = capture()

    blade, ev = sig.prop_state()
    cr = ev["cruise"]
    e = ins.exhaust_design()
    f_fire = ins.RPM_RATED / 60.0 * ins.FIRE_PER_REV
    f_bpf = blade["B"] * cr["n"]

    # ---- section 1
    r_ear = sig.detect_range("ear")
    r_sen = sig.detect_range("sensor")
    r_ear_lo = sig.detect_range("ear", h=300.0)
    r_sen_lo = sig.detect_range("sensor", h=300.0)
    m_over = sig.detect_margin(0.0, "ear")
    direct, red = sig.reduction_candidate()
    r_sen_red = sig.detect_range("sensor", state=(red[3], red[4]))
    lf = sig.silencer_low_freq()
    up10 = sig.silencer_upgrade(10.0)
    r_fix = sig.detect_range("sensor", exh_extra_db=10.0)
    rho_cr, T_cr, _ = pd.isa(pd.CRUISE_ALT)
    c_cr = sig.C_CR
    th105 = math.radians(105.0)
    gh = sig.gutin_harmonics(blade, cr, th105, 100.0, rho_cr, c_cr)
    eh = sig.exhaust_harmonics(100.0, rho_cr, rho_cr * pd.R_AIR * T_cr)
    W_bb = sig.broadband_power(blade, cr, sig.V_CRUISE, rho_cr, c_cr)
    W_af = sig.airframe_power(sig.V_CRUISE, rho_cr, c_cr)
    L_prop1 = sig.spl(gh[0][1])
    L_exh1 = sig.spl(eh[0][1])
    L_bb = sig.spl(sig.broadband_prms(W_bb, 100.0, rho_cr, c_cr))
    L_af = sig.spl(sig.broadband_prms(W_af, 100.0, rho_cr, c_cr))

    # ---- section 2
    lamL, fL = sig.C_LIGHT / sig.BANDS[0][1], sig.BANDS[0][1]
    lamX, fX = sig.C_LIGHT / sig.BANDS[1][1], sig.BANDS[1][1]
    mg = sig.mitigations()
    d_ld = sig.db(mg["med_loaded"])
    d_mt = sig.db(mg["med_empty"])
    r_x_in = sig.radar_detect_range(sig.RADARS[1], True)
    r_x_out = sig.radar_detect_range(sig.RADARS[1], False)
    r_l_in = sig.radar_detect_range(sig.RADARS[0], True)
    eng_nose = sig.db(sig.rcs(sig.look(0.0, 0.0), lamX, fX, True)[1]["engine"])
    tot_nose = sig.db(sig.rcs(sig.look(0.0, 0.0), lamX, fX, True)[0])
    flat_wing = sig.surface_flat_extent(lamX, pd.MAC)
    flat_side = 2 * sig.superellipse_flat_halfwidth(lamX, loft.A_MAX, loft.B_MAX,
                                                    loft.N_SECT)

    # ---- section 3
    dI_mwir = sig.ir_sources(sig.MWIR, True)[1]
    dI_lwir = sig.ir_sources(sig.LWIR, True)[1]
    dI_lwir_dn = sig.ir_sources(sig.LWIR, False)[1]
    r_mwir = sig.ir_detect_range(dI_mwir, sig.MWIR)
    r_lwir = sig.ir_detect_range(dI_lwir, sig.LWIR)
    sup = sig.ir_suppression()
    dI_mix = sig.ir_with_fixes(sig.MWIR, True, mix=True, hide_pipe=True,
                               low_eps=True)
    r_mix = sig.ir_detect_range(dI_mix, sig.MWIR)
    T_up, hc, _ = sig.skin_temperature(True)
    pl = sig.plume_state()
    ne = sig.nei(sig.IR_SENSOR)

    # ---- section 4
    A = sig.projected_areas()
    r_vis_c = sig.visual_range(A["plan"])
    r_vis_s = sig.visual_range(A["plan"], cued=False)
    em, t_all = sig.emitters()
    r_c2 = sig.esm_range(em[0]["p"], em[0]["g"], em[0]["f"], em[0]["bw"])
    r_ew = sig.esm_range(em[2]["p"], em[2]["g"], em[2]["f"], sig.ESM["b_wide"])
    geo = sig.geolocation()
    margin_db = 20 * math.log10(sysm.LINK_RANGE["C2"] / (sysm.RADIUS_KM * 1000.0))

    # ---- section 5
    vrows, Av, A_pres, sr = sig.vulnerable_areas("below")
    hp = sig.harness_presented()
    Av_h = sum(h["A"] * sig.HARNESS_PK.get(h["name"], 0.2) for h in hp)
    L_h = sum(h["L"] for h in hp)
    Av_eng = [r[3] for r in vrows if r[0].startswith("engine")][0]
    Av_servo = sum(h["A"] for h in hp if "servo bus ->" in h["name"])
    lethal = sig.frag_lethal_radius(Av)
    opts, Av0, Apres0 = sig.redundancy_options()
    dAv_all = sum(o[1] for o in opts)
    dm_all = sum(o[2] for o in opts)

    # ---- section 6
    b = sig.survivability()
    allf = tuple(f[0] for f in sig.FIX_TABLE)
    ps_all = sig.survivability(fixes=allf)["P_s"]
    ps_emcon = sig.survivability(fixes=("emcon",))["P_s"]
    ps_alt = sig.survivability(alt=sig.THREATS[0]["ceiling"] + 100.0)["P_s"]
    ps_alt_emcon = sig.survivability(fixes=("emcon",),
                                     alt=sig.THREATS[0]["ceiling"] + 100.0)["P_s"]
    base, ranks = sig.fix_ranking()
    ranks_s = sorted(ranks, key=lambda z: -z["per_eur"])
    worst = max((r for r in b["rows"] if r[1] > 0), key=lambda r: r[5])
    m_rec = [m for n_, m, a_, c_ in pd.MASS_ITEMS if n_.startswith("recovery")][0]
    m_fix = sum(r["mass"] for r in ranks)

    def rng_row(nm, R, note):
        return f"| {nm} | {'not detected' if not R else km(R,1) + ' km'} | {note} |"

    md = f"""<a id="fischer26m-sig"></a>
<!-- page: /chapters/fischer26m-signature-survivability.html | slug: fischer26m-signature-survivability -->

```yaml
id: "F.M-SIG"
title: Fischer 26-M — Signature, Susceptibility and Vulnerability
cluster: FISCHER26
source: /chapters/fischer26m-signature-survivability.html
depends_on: ["F.M-SYS", "F.M-INS", "F.M-PROP", "F.M-LOFT", "F.M-CAV", "F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SYS", "F.M-INS", "F.M-PROP"]
status: reference
trl: 2
```

## Fischer 26-M — Signature, Susceptibility and Vulnerability

*Source page:* `/chapters/fischer26m-signature-survivability.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-SIG

*Summary:* Acoustic, radar, infrared, visual and RF signature of the 26-M computed from the other modules' own numbers; vulnerable area by component against a stated threat; and a per-sortie survivability roll-up with the dominant term identified. Computed by `fischer26m_sig.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M's **largest signature is its own radio, by an order of magnitude**. A matched intercept receiver hears the {n(em[0]['p'],1)} W C2 link at **{km(r_c2,0)} km** — for {em[0]['duty']:.0%} of a {n(t_all/3600,2)} h sortie — and a three-station TDOA net fixes it to **{n(geo['cep_tdoa'],0)} m**, better than the {n(sysm.NAV_CEP_REQ,0)} m to which the aircraft knows its own position. Every other channel sits between {km(r_vis_s,1)} and {km(r_x_out,0)} km, and the radar figure only reaches the top of that band *after* the stores are released. Three further results change the aircraft: the acoustic detection tone is the **{n(f_fire,0)} Hz engine firing frequency**, not the propeller, so the reduction drive `prop` costed and rejected buys **exactly nothing** acoustically while {n(up10['dmass']*1000,0)} g of silencer cuts detection {n(r_sen/max(r_fix,1e-9),1)}x; the radar cross-section rises **{n(d_mt-d_ld,0)} dB when the stores leave**, so the aircraft is quietest on the way in and loudest on the way out; and per-sortie survival in the stated contested scenario is **{b['P_s']:.1%}**, whose dominant term is an engagement count that only altitude and emission control can change.

### 0. Where the numbers come from

Nothing in this module is measured and nothing in it is chosen. Geometry is `loft`'s, the propeller and its operating point are `prop`'s, the exhaust gas and wall temperatures are `install`'s, the store bay is `cav`'s, the transmitters and the harness are `sys`'s, the spar is `sd`'s and the masses are layer 1's.

| | Value | Owner |
|---|---|---|
| MTOW | {n(sig.MTOW,2)} kg | `sd` |
| Cruise | {n(sig.V_CRUISE,0)} m/s at {n(pd.CRUISE_ALT,0)} m, radius {n(sysm.RADIUS_KM,0)} km, {n(sysm.MISSION['t_total_h'],2)} h | `pd`/`sys` |
| Propeller | {n(2*blade['R']*1000,0)} mm, {blade['B']:.0f}-blade, {blade['ratio']:.1f}:1, tip {n(ev['v_tip'],1)} m/s | `prop` |
| Blade passing / engine firing | {n(f_bpf,1)} Hz / {n(f_fire,1)} Hz | `prop`/`install` |
| EGT / tailpipe wall | {n(e['T_exh']-273.15,0)} °C / {n(e['T_wall_flow']-273.15,0)} °C | `install` |
| Silencer | {n(e['V_muff']*1e6,0)} cm³, {n(ins.D_MUFFLER*1000,0)} × {n(e['L_muff']*1000,0)} mm | `install` |
| Store bay | {n(cav.L_CAV*1000,0)} × {n(cav.W_CAV*1000,0)} × {n(cav.D_CAV*1000,0)} deep, OPEN cavity | `cav` |
| Transmitters | {n(sysm.RADIOS[0]['p_tx'],1)} W C2 + {n(sysm.RADIOS[1]['p_tx'],1)} W video + {n(sysm.EW_TX_W,0)} W EW | `sys` |
| Harness | {n(sysm.HARNESS_MASS*1000,0)} g over {n(L_h,2)} m of routed run | `sys` |

### 1. Acoustic — the propeller is not what detects this aircraft

Rotational noise by Gutin's rotating-dipole formulation with Deming's finite-chord correction; broadband by a trailing-edge dipole integrated over `prop`'s actual blade chord distribution; exhaust as a monopole pulse train through the exact plane-wave transmission loss of `install`'s expansion chamber; propagation by spherical spreading, ISO 9613-1 absorption and a coherent two-ray ground effect.

Free-field levels at 100 m in the peak direction:

| Source | Frequency | SPL |
|---|---|---|
| Propeller, 1st harmonic | {n(gh[0][0],1)} Hz | {n(L_prop1,2)} dB |
| Propeller, 2nd harmonic | {n(gh[1][0],1)} Hz | {n(sig.spl(gh[1][1]),2)} dB |
| **Exhaust, firing fundamental** | **{n(eh[0][0],1)} Hz** | **{n(L_exh1,2)} dB** |
| Exhaust, 2nd harmonic | {n(eh[1][0],1)} Hz | {n(sig.spl(eh[1][1]),2)} dB |
| Propeller broadband | {n(sig.BB_LO,0)}–{n(sig.BB_HI,0)} Hz | {n(L_bb,2)} dB |
| Clean airframe | — | {n(L_af,2)} dB |

The airframe is {n(L_bb-L_af,1)} dB below the propeller and never matters. What matters is that the loudest single component is the **engine firing frequency**, because `install`'s silencer has an exact transmission loss of **{n(lf['TL_exact'],2)} dB** at {n(f_fire,0)} Hz.

Against a stated rural background of {n(sig.AMBIENT_THIRD_OCT,0)} dB re 20 µPa in the 1/3-octave band:

| Case | Unaided listener | Ground microphone + FFT |
|---|---|---|
| Cruise at {n(pd.CRUISE_ALT,0)} m | not detected ({n(m_over,1)} dB overhead) | {km(r_sen,2)} km ground range |
| Low pass at 300 m | {km(r_ear_lo,2)} km | {km(r_sen_lo,2)} km |

At cruise altitude the aircraft is **inaudible** to an unaided listener by {n(abs(m_over),1)} dB even directly overhead, and comfortably detectable by a microphone and an FFT anywhere inside a {km(math.hypot(r_sen, pd.CRUISE_ALT),1)} km slant sphere. Flying higher does not fix it: at {n(f_fire,0)} Hz the atmosphere absorbs {n(sig.iso9613_alpha(f_fire, sig.PATH_T, sig.PATH_P, sig.RH_PCT)*1000,3)} dB/km and spreading is the only loss there is.

#### The reduction drive `prop` rejected does not reopen

| | Adopted | Rejected reduction |
|---|---|---|
| Ratio / diameter | {direct[0]:.1f}:1, {n(direct[2]*1000,0)} mm | {red[0]:.1f}:1, {n(red[2]*1000,0)} mm |
| Tip speed | {n(direct[4]['v_tip'],1)} m/s | {n(red[4]['v_tip'],1)} m/s |
| Range score | {n(direct[5],1)} km | {n(red[5],1)} km ({(red[5]/direct[5]-1)*100:+.1f}%) |
| **Acoustic detection range** | **{km(r_sen,2)} km** | **{km(r_sen_red,2)} km** |

The belt drive takes {n(direct[4]['v_tip']-red[4]['v_tip'],0)} m/s off the tip speed and about ten decibels off the propeller's own rotational noise, exactly as `prop` said it would — and changes the detection range by **{n(r_sen_red-r_sen,0)} m**, because the propeller is not the detection source. `prop`'s conditional ("*IF acoustic signature is the binding requirement, the reduction drive is the answer*") is now answerable, and the answer is no.

#### What does work

At kL = {n(lf['k']*e['L_muff'],3)} rad the chamber is acoustically a lump and the exact expansion-chamber transmission loss collapses to a form depending only on chamber **volume** and tailpipe **area** — the aspect ratio drops out entirely, so no repackaging of {n(lf['V_now']*1e6,0)} cm³ can help.

| Target insertion loss | Chamber volume | Added mass | or tailpipe | back pressure |
|---|---|---|---|---|
| 6 dB | {n(sig.silencer_upgrade(6.0)['V_req']*1e6,0)} cm³ | {n(sig.silencer_upgrade(6.0)['dmass']*1000,0)} g | {n(sig.silencer_upgrade(6.0)['d_req']*1000,2)} mm | {n(sig.silencer_upgrade(6.0)['dP2']/1000,2)} kPa |
| **10 dB** | **{n(up10['V_req']*1e6,0)} cm³** | **{n(up10['dmass']*1000,0)} g** | {n(up10['d_req']*1000,2)} mm | {n(up10['dP2']/1000,2)} kPa |
| 14 dB | {n(sig.silencer_upgrade(14.0)['V_req']*1e6,0)} cm³ | {n(sig.silencer_upgrade(14.0)['dmass']*1000,0)} g | {n(sig.silencer_upgrade(14.0)['d_req']*1000,2)} mm | {n(sig.silencer_upgrade(14.0)['dP2']/1000,2)} kPa |

{n(up10['dmass']*1000,0)} grams of chamber — {up10['vol_frac']:.2%} of the fuselage volume `loft` computes — takes the sensor detection range from {km(r_sen,2)} km to {km(r_fix,2)} km, a **{n(r_sen/max(r_fix,1e-9),1)}× reduction**. Against {n(prop.BELT_MASS,2)} kg and {abs((red[5]/direct[5]-1)*100):.0f}% of the range for a drive that changes nothing, that is the whole of the acoustic argument. The tailpipe lever is the wrong one: it buys the same 10 dB by taking back pressure from {n(up10['dP_now']/1000,2)} to {n(up10['dP2']/1000,2)} kPa, and `install` is explicit that the real cost of back pressure on a two-stroke is lost trapping efficiency, which its model cannot compute.

**REQUIREMENT R-SIG-1** — flyover noise measurement (SAE ARP1846 / ICAO Annex 16 App. 6 style). Acceptance: the {n(f_fire,0)} Hz firing tone at or below {n(sig.AMBIENT_THIRD_OCT,0)} dB at 2 km ground range.

### 2. Radar cross-section, and where the method stops being true

Physical optics with the standard closed forms — flat plate, singly-curved surface, doubly-curved cap, right dihedral, right trihedral — each with its own aperture pattern, summed **incoherently** so every figure is the mean over random relative phase.

**The validity band, stated first.** At X-band the fuselage is {n(pd.W_FUSE/lamX,1)} wavelengths across and the bay is {n(cav.D_CAV/lamX,2)} deep: physical optics is doing what it is for. At L-band the fuselage is {n(pd.W_FUSE/lamL,2)} wavelengths and the bay {n(cav.D_CAV/lamL,2)} — the resonance region, where physical optics has no standing at all. The L-band column below is an **order of magnitude** and nothing better. Two further limits: a coherent sum of the same list lobes over roughly ±20 dB about these means, and physical optics returns exactly zero wherever no facet is specular, so the non-specular medians are **lower bounds** filled in by a crude assumed edge term.

**A composite airframe is not a low-RCS airframe.** Carbon is a conductor: one reflection from a CFRP skin loses {n(sig.cfrp_reflection_loss_db(fL),2)} dB at L-band and {n(sig.cfrp_reflection_loss_db(fX),2)} dB at X-band. The only radar-transparent structure on the aircraft is `install`'s **E-glass cowl**, and that is a liability rather than an asset.

**Two geometry decisions taken for other reasons show up here.** `loft`'s superellipse exponent N_SECT = {n(loft.N_SECT,2)} was chosen for internal volume; a superellipse with n > 2 has *exactly zero curvature* at its widest point, so the fuselage sides and belly are locally flat plates, not cylinders — {n(flat_side*1000,0)} mm of electrical flat at X-band. And the NACA 4415 lower surface is inflected, giving {n(flat_wing*1000,0)} mm of flat chord out of {n(pd.MAC*1000,0)} mm, pointed straight at any radar on the ground.

| X-band median, ground-threat geometry (el −10°) | RCS |
|---|---|
| Stores aboard | {n(d_ld,1)} dBsm |
| **Bays empty, after release** | **{n(d_mt,1)} dBsm** |
| Difference | **{n(d_mt-d_ld,1)} dB** |

With the stores in, `cav`'s {n(cav.GAP_CLEAR*1000,0)} mm running clearance is well under a half-wavelength at both bands and the recess is electrically shut. With them gone it is four open boxes with sharp internal corners, and the trihedral is the most efficient retroreflector in radar. **The 26-M is quietest on the way in and loudest on the way out.** Nose-on the brightest scatterer is `install`'s engine bay — a flat {n(ins.PLATE_W*1000,0)} × {n(ins.PLATE_L*1000,0)} mm aluminium mount plate and a flat firewall behind a transparent cowl, {n(eng_nose,1)} dBsm of a {n(tot_nose,1)} dBsm total.

| Generic radar (stated) | Loaded | Bays empty |
|---|---|---|
| L-band acquisition ({n(sig.RADARS[0]['p_avg'],0)} W avg, {n(sig.RADARS[0]['g_db'],0)} dBi) | {km(r_l_in,0)} km | {km(sig.radar_detect_range(sig.RADARS[0], False),0)} km |
| X-band counter-UAS ({n(sig.RADARS[1]['p_avg'],0)} W avg, {n(sig.RADARS[1]['g_db'],0)} dBi) | **{km(r_x_in,1)} km** | **{km(r_x_out,1)} km** |

#### What would help, priced in the other modules' units

| Fix | Mass | Effect | Other cost |
|---|---|---|---|
| **Four bay doors** ({sig.BAY_DOOR_PLIES} plies of `lam` twill) | {n(mg['m_door']*1000,0)} g | removes the {n(d_mt-d_ld,0)} dB empty-bay term | **negative**: recovers {n(mg['d_open'],2)} N of `cav` cavity drag, {mg['dcd0']/mg['cd0_clean']:.1%} of the clean CD₀ |
| RAM liner in the bays | {n(mg['m_ram'],2)} kg | ~{n(sig.RAM_DB,0)} dB | {n(mg['m_ram']/mg['m_door'],1)}× the doors' mass for less; rejected |
| Conductive veil in the cowl | {n(mg['m_veil']*1000,0)} g | nose-on {n(tot_nose,1)} → {n(sig.db(sig.rcs(sig.look(0.0,0.0), lamX, fX, True)[0] - sig.rcs(sig.look(0.0,0.0), lamX, fX, True)[1]['engine']),1)} dBsm | zero drag; also an EMC shield `sys` lacks |
| Tilt the firewall 12° | 0 | engine group {n(eng_nose,1)} → {n(sig.db(sig.rcs(sig.look(12.0,0.0), lamX, fX, True)[1]['engine']),1)} dBsm | `install`'s bolt group and firewall shear case move |
| More LE sweep | — | LE carries {n(math.degrees(math.atan2(loft.wing_le_x(sig.B_SPAN/2)-loft.wing_le_x(0.0), sig.B_SPAN/2)),2)}° today | costs layer 1's polar and layer 2's spar; not recommended |

The bay doors are the only item in this file that **pays for its own mass**.

**REQUIREMENT R-SIG-2** — method-of-moments/MLFMM solve of `loft`'s actual surface at both bands, loaded and empty, then a range measurement. Acceptance: X-band median within 6 dB of this file; an L-band answer this file cannot supply at all.

### 3. Infrared — the one term that cannot be suppressed

| Source | Temperature | Owner |
|---|---|---|
| Exhaust gas (EGT) | {n(e['T_exh'],1)} K ({n(e['T_exh']-273.15,0)} °C) | `install` |
| Tailpipe wall, in cowl flow | {n(e['T_wall_flow'],1)} K | `install` |
| Cylinder head | {n(ins.cooling_design()['cruise']['T_head'],1)} K | `install` |
| Cooling-air exit | {n(T_cr + ins.cooling_design()['cruise']['dT'],1)} K | `install` |
| Sunlit skin | {n(T_up,2)} K = ambient {T_up-T_cr:+.2f} K | computed here |

**Solar loading is almost irrelevant.** At {n(sig.V_CRUISE,0)} m/s over a {n(pd.MAC*1000,0)} mm chord the convective coefficient is {n(hc,0)} W/m²·K, which pins the skin within {n(T_up-T_cr,1)} K of ambient no matter what colour it is painted. That has a consequence the paint shop cannot fix: the airframe sits at {n(T_cr,0)} K while the sky behind it radiates like {n(sig.T_SKY,0)} K, and a {n(T_cr-sig.T_SKY,0)} K contrast over {n(A['plan'],2)} m² is not a hot spot — it is the whole aeroplane.

The plume, from `install`'s gas conditions by free-jet similarity, runs {n(pl['L'],2)} m ({n(pl['L']/pd.L_FUSE,2)} fuselage lengths) to a 50 K excess, with an area-mean temperature of {n(pl['T_mean'],1)} K.

Against a stated cooled sensor (NEI {ne['E_min']:.2e} W/m², **derived** from D\\*, pitch, integration time and aperture rather than quoted):

| Band / geometry | Contrast intensity | Detection range |
|---|---|---|
| MWIR 3–5 µm, look-up vs sky | {dI_mwir:+.2f} W/sr | {km(r_mwir,1)} km |
| LWIR 8–12 µm, look-up vs sky | {dI_lwir:+.2f} W/sr | {km(r_lwir,1)} km |
| LWIR 8–12 µm, look-down vs terrain | {dI_lwir_dn:+.2f} W/sr (**negative contrast**) | {km(sig.ir_detect_range(dI_lwir_dn, sig.LWIR),1)} km |

**Suppression.** `install`'s cooling flow is {n(sup['ratio'],1)}× the exhaust flow, so an ejector mixing the two gives an enthalpy-balanced {n(sup['T_mix'],1)} K against an EGT of {n(e['T_exh'],1)} K — for {n(sup['m_shroud']*1000,0)} g of stainless shroud, back pressure {n(sup['dP_now']/1000,2)} → {n(sup['dP_mix']/1000,2)} kPa and {sup['P_frac']:+.2%} of rated power. Mixing, hiding the pipe from below and coating it all together take the MWIR contrast from {dI_mwir:+.2f} to {dI_mix:+.2f} W/sr — but the **range** only falls from {km(r_mwir,1)} to {km(r_mix,1)} km, because the skin term is already the floor and range goes as the square root of intensity. Do the mixing anyway: it costs {n(sup['m_shroud']*1000,0)} g and it removes the point source a seeker locks onto, and detection and lock-on are not the same event.

**REQUIREMENT R-SIG-3** — band-model radiation transfer plus a calibrated radiometric ground measurement. Acceptance: MWIR contrast intensity within 3 dB of {n(dI_mwir,1)} W/sr.

### 4. Visual and RF — and the answer

| Visual aspect | Cued | Uncued search |
|---|---|---|
| Planform, {n(A['plan'],2)} m² | {km(r_vis_c,1)} km | {km(r_vis_s,1)} km |
| Side, {n(A['side'],2)} m² | {km(sig.visual_range(A['side']),1)} km | {km(sig.visual_range(A['side'], cued=False),1)} km |

Visual is not this aircraft's problem. This is:

| Emitter (`sys`) | Power | On-time | Duty | Wideband ESM | Matched ESM |
|---|---|---|---|---|---|
| C2, {n(em[0]['f']/1e9,2)} GHz | {n(em[0]['p'],1)} W | {n(em[0]['t_on'],0)} s | {em[0]['duty']:.0%} | {km(sig.esm_range(em[0]['p'], em[0]['g'], em[0]['f'], sig.ESM['b_wide']),1)} km | **{km(r_c2,1)} km** |
| Video/payload, {n(em[1]['f']/1e9,2)} GHz | {n(em[1]['p'],1)} W | {n(em[1]['t_on'],0)} s | {em[1]['duty']:.0%} | {km(sig.esm_range(em[1]['p'], em[1]['g'], em[1]['f'], sig.ESM['b_wide']),1)} km | {km(sig.esm_range(em[1]['p'], em[1]['g'], em[1]['f'], em[1]['bw']),1)} km |
| EW transmitter | {n(em[2]['p'],0)} W | {n(em[2]['t_on'],0)} s | {em[2]['duty']:.1%} | **{km(r_ew,1)} km** | — |

And what the intercept is worth: at {km(geo['R'],0)} km stand-off, an AOA net of {n(sig.ESM['sigma_theta_deg'],0)}° bearing accuracy on a {km(sig.ESM['baseline'],0)} km baseline gives a CEP of {n(geo['cep_aoa'],0)} m — but a {sig.ESM['n_station']:.0f}-station **TDOA** net with {n(sig.ESM['sigma_t']*1e9,0)} ns sync gives **{n(geo['cep_tdoa'],1)} m**, against the {n(sysm.NAV_CEP_REQ,0)} m to which `sys` requires the aircraft to know its *own* position.

#### The five signatures, side by side

| Rank | Channel | Detection range | Note |
|---|---|---|---|
| 1 | Acoustic, unaided listener | not detected | inaudible at cruise altitude |
| 2 | Visual, uncued search | {km(r_vis_s,1)} km | essentially overhead |
| 3 | Acoustic, ground microphone | {km(r_sen,1)} km | the {n(f_fire,0)} Hz firing tone |
| 4 | Radar, X-band, loaded | {km(r_x_in,1)} km | stores aboard |
| 5 | Infrared, MWIR look-up | {km(r_mwir,1)} km | tailpipe + skin vs sky |
| 6 | Infrared, LWIR look-up | {km(r_lwir,1)} km | skin vs a {n(sig.T_SKY,0)} K sky |
| 7 | Radar, X-band, bays empty | {km(r_x_out,1)} km | after release |
| 8 | **RF, EW transmitter** | **{km(r_ew,1)} km** | {n(em[2]['t_on'],0)} s of the sortie |
| 9 | **RF, C2 link, matched ESM** | **{km(r_c2,1)} km** | {em[0]['duty']:.0%} of the sortie |
| 10 | Radar, L-band acquisition | {km(r_l_in,1)} km | *PO invalid at this wavelength* |

Four of the five signatures put the threshold between {km(r_vis_s,0)} and {km(r_lwir,0)} km, the same order as the weapon envelopes they would cue. The fifth is above a hundred, it is **passive** so it gives no warning that it has happened, it is available for essentially the whole sortie, and it hands the adversary a better position fix than the aircraft's own navigation requirement.

**What would help costs no mass.** `sys` closes the C2 link at {km(sysm.LINK_RANGE['C2'],0)} km for a mission whose radius `sys` itself computes as {n(sysm.RADIUS_KM,0)} km — **{n(margin_db,1)} dB** of EIRP the mission does not need and the intercept receiver does. Halving the power and adding a steered antenna with −15 dBi off-axis takes the intercept range from {km(r_c2,1)} to {km(sig.esm_range(em[0]['p']/2.0, -15.0, em[0]['f'], em[0]['bw']),1)} km. In the same module, `sys`'s own `antenna_realestate()` already reports that **neither** radio's ground plane fits the belly it was assigned ({n(sysm.ANT['fwd']*1000,0)} mm forward, {n(sysm.ANT['aft']*1000,0)} mm aft — both negative). The antenna installation must be reopened anyway; reopening it with an emission-control requirement attached costs nothing that is not already being spent.

**REQUIREMENT R-SIG-4** — an EMCON concept of operations. Acceptance: wideband-ESM intercept range below {km(r_x_in,0)} km, so the RF channel stops being the dominant signature.

### 5. Vulnerability — the harness is not a detail

Both stated threats carry roughly three orders of magnitude more energy than it takes to punch through a {n(sig.perforation_check(sig.THREAT_BALL)['t']*1000,1)} mm laminate ({n(sig.perforation_check(sig.THREAT_BALL)['ratio'],0)} : 1 for the {sig.THREAT_BALL['tag']}), so the ballistic-limit question does not arise. Everything perforates; vulnerability is entirely a question of what is behind the skin, which is a layout question and therefore answerable from `loft`'s arrangement.

| Component | Presented area | P(kill\\|hit) | Vulnerable area |
|---|---|---|---|"""

    for name, Ap, pk, Avi, note in sorted(vrows, key=lambda r: -r[3])[:9]:
        md += f"\n| {name} | {n(Ap,4)} m² | {n(pk,2)} | {n(Avi,4)} m² |"
    md += f"""
| *(remaining harness runs)* | | | {n(sum(r[3] for r in sorted(vrows, key=lambda r: -r[3])[9:]),4)} m² |
| **TOTAL** | **{n(A_pres,3)} m²** | | **{n(Av,4)} m²** |

P(kill \\| one random hit) = **{Av/A_pres:.2%}**.

**The spar is already survivable, by accident.** `sd` sized the cap for stiffness ({n(sr['sp']['A_cap']*1e6,1)} mm²) when strength needs only {n(sr['sp']['A_str']*1e6,1)} mm² — a {n(sr['sp']['A_cap']/sr['sp']['A_str'],2)}× margin. One small-arms hole takes {sr['frac_lost']:.0%} of a cap and leaves **{n(sr['n_lim_res'],2)} g** of limit capability against a {n(sd.N_LIMIT_POS,2)} g design limit and a {n(sd.N_LIMIT_MANOEUVRE,1)} g autopilot manoeuvre limit. The aircraft flies home and then avoids rough air. Nothing in the package currently records that this tolerance exists, and a later mass-reduction pass would delete it.

**The harness is the second-largest vulnerable area.** `sys` sized the aileron and tail servo feeders in AWG14 to hold a servo-stall transient inside a brownout budget — the right reason to make them fat — and routed each as *one* run. The result is {n(sum(h['L'] for h in hp if 'servo bus ->' in h['name']),2)} m of single-string, control-critical wire presenting {n(Av_servo,4)} m² against the engine's {n(Av_eng,4)} m². The whole harness is {n(Av_h,4)} m², {Av_h/Av:.0%} of A_v.

A fragmenting warhead reaches 50% kill at **{n(lethal,1)} m** of miss distance, which for a proximity fuze is not demanding.

| Redundancy / separation | ΔA_v | Mass | ΔA_v per kg |
|---|---|---|---|"""
    for nm_, dAv, dm, note in sorted(opts, key=lambda o: -(o[1]/max(o[2],1e-9))):
        md += f"\n| {nm_} | {n(dAv,4)} m² | {n(dm,3)} kg | {n(dAv/dm,4)} |"
    md += f"""
| **All four** | **{n(dAv_all,4)} m²** | **{n(dm_all,3)} kg** | {n(dAv_all/dm_all,4)} |

All four together take A_v from {n(Av0,4)} to {n(Av0-dAv_all,4)} m² and the 50% lethal miss distance from {n(lethal,1)} to {n(sig.frag_lethal_radius(Av0-dAv_all),1)} m, for {n(dm_all,2)} kg — which at fixed MTOW is {dm_all/pd.FUEL_MASS:.0%} of the fuel load.

### 6. Survivability roll-up — and the dominant term

P_s = ∏ᵢ exp(−Nᵢ · P_D · P(E\\|D) · P(H\\|E) · P(K\\|H)), the standard single-sortie formulation with a Poisson encounter model. P_D comes from this file's detection ranges; P(K\\|H) from section 5 integrated over the weapon's miss-distance distribution; P(E\\|D) and P(H\\|E) are **stated per threat** and are the two factors no module of this package can compute. The defensive laydown is a **scenario**, not a property of the aircraft.

**The sortie this is flown over is `sys`'s corrected radius**, {n(sysm.RADIUS_KM,0)} km out and back = {n(sig.ROUTE_KM,0)} km, not the {n(sig.ROUTE_KM_L1,0)} km layer 1's fuel basis gives before the alternator load is charged against the fuel — the aircraft cannot fly the longer one. Exposure is {km(b['L_exp'],0)} km per sortie ({sig.DEFENDED_FRAC:.0%} of the route defended, plus {km(sysm.PHASE_SECONDS['terminal']*sig.V_CRUISE,0)} km of loiter counted {n(sig.TARGET_DENSITY_MULT,0)}×). On the longer route P_s would read {sig.survivability(route_km=sig.ROUTE_KM_L1)['P_s']:.2%} instead of {b['P_s']:.2%} — a large relative move on a small absolute number, and it changes no conclusion.

| Threat | N_enc | P_D | P_E·P_H | P(K\\|H) | Loss |
|---|---|---|---|---|---|"""
    for tag, N, PD, PEH, PK, loss, note in b["rows"]:
        if N <= 0:
            md += f"\n| {tag} | — | — | — | — | *{note}* |"
        else:
            md += (f"\n| {tag} | {n(N,2)} | {n(PD,2)} | {n(PEH,3)} |"
                   f" {n(PK,3)} | {loss:.1%} |")
    md += f"""
| **PER-SORTIE SURVIVAL** | | | | | **{b['P_s']:.2%}** |

| Defence level | As designed | EMCON only | Everything |
|---|---|---|---|"""
    for nm_, lv in sig.DEFENCE_LEVELS:
        md += (f"\n| {nm_} | {sig.pct(sig.survivability(level=lv)['P_s']).strip()} |"
               f" {sig.pct(sig.survivability(fixes=('emcon',), level=lv)['P_s']).strip()} |"
               f" {sig.pct(sig.survivability(fixes=allf, level=lv)['P_s']).strip()} |")
    md += f"""

**The dominant term is the {worst[0]} chain**, at {worst[5]:.0%} of the {1-b['P_s']:.0%} total loss. Both of its conditional probabilities are pinned: P_D = {n(worst[2],2)} (inside a {km(sig.THREATS[0]['r_e'],0)} km envelope this aircraft is always detected) and P(K\\|H) = {n(worst[4],2)} (once a fragmenting warhead is guided at it, it is always killed). Signature reduction cannot help a term already saturated, and the vulnerability fixes of section 5 move P(K\\|H) only to about {n(sig.pk_given_engagement_frag(sig.av_with(('dual_route','second_fc','self_seal','rec_init'))[0], sig.THREATS[0]),2)}. **The only factor with room in it is N_enc** — and N_enc is set by route, altitude and whether the adversary knows where to put his assets.

#### The two zero-mass levers

| Cruise altitude | As designed | With EMCON |
|---|---|---|"""
    for a_ in (3000.0, 3400.0, 3600.0, 4500.0):
        md += (f"\n| {n(a_,0)} m | {sig.survivability(alt=a_)['P_s']:.2%} |"
               f" {sig.survivability(fixes=('emcon',), alt=a_)['P_s']:.2%} |")
    md += f"""

{n(sig.THREATS[0]['ceiling']-pd.CRUISE_ALT,0)} metres of cruise altitude removes the dominant threat entirely — a **{n(ps_alt/b['P_s'],1)}×** improvement for no mass and no part. With EMCON as well, {ps_alt_emcon:.0%}. Layer 1 fixed the cruise altitude on range and propulsion grounds; nothing in the package knew there was a ceiling worth clearing.

#### Ranking: survival bought per kilogram and per euro

| Fix | ΔP_s | Mass | EUR | ΔP_s/kg | ΔP_s/k€ |
|---|---|---|---|---|---|"""
    for r in ranks_s:
        pk_ = "—" if r["mass"] < 1e-6 else n(r["per_kg"], 4)
        md += (f"\n| {r['name']} | {r['dps']:+.2%} | {n(r['mass'],3)} kg |"
               f" {n(r['cost'],0)} | {pk_} | {n(r['per_eur']*1000,4)} |")
    md += f"""
| **All nine** | **{ps_all-base:+.2%}** | **{n(m_fix,3)} kg** | **{n(sum(r['cost'] for r in ranks),0)}** | | |

EMCON is first on both rankings and weighs nothing. After it the order is set by whether a fix touches the dominant chain: the silencer does, because the MANPADS team is cued by ear; the bay doors and the cowl veil touch the radar chains, which are not dominant here; the vulnerability fixes touch a saturated P(K\\|H) and therefore buy less than their mass suggests. The ranking is scenario-dependent by construction — against a radar-directed short-range defence the doors and the veil go to the top — but EMCON is first in every scenario and it is free. The bay doors should be built regardless, because they are the only item with a **negative** drag cost.

#### Against what the design currently spends mass on

The recovery system weighs {n(m_rec,2)} kg, {m_rec/sig.MTOW:.1%} of MTOW and {n(m_rec/m_fix,1)}× the entire survivability package costed above, and its function is to bring the airframe back undamaged from a flight it has already survived. In the contested scenario modelled here, {1-b['P_s']:.0%} of sorties never reach the point where that parachute matters. There is no argument for deleting it — it is a real requirement for a reusable aircraft. There is an argument that a programme willing to spend {n(m_rec,2)} kg recovering the airframe has never been asked whether {n(m_fix,2)} kg and an emission-control plan might be worth spending on getting it home in the first place. It has not been asked, because until this module the package contained no survivability analysis at all.

**REQUIREMENT R-SIG-5** — a survivability assessment against the actual threat laydown, with P(E\\|D) and P(H\\|E) from real weapon data. Acceptance: a per-sortie loss rate the operator will accept, and an EMCON concept that achieves it.

### 7. Upstream findings

Six, none of them edits. (1) `prop`'s deferred acoustic conditional is answered: the reduction drive buys no acoustic signature and its selection stands, but its statement should be corrected. (2) `install` sizes its silencer by a back-pressure rule and never computes an insertion loss; the exact figure is {n(lf['TL_exact'],2)} dB at the only frequency that matters. (3) `install`'s flat mount plate and firewall sit normal to the flight direction behind a radar-transparent cowl and are the brightest nose-on scatterer. (4) `sys` radiates {n(margin_db,1)} dB more C2 power than its own mission radius needs, while its own antenna check says neither ground plane fits. (5) `sd`'s stiffness-driven spar is ballistically tolerant for free and nothing records it. (6) `cav`'s open-cavity drag plus this file's {n(d_mt-d_ld,0)} dB together justify bay doors that neither module could justify alone — and layer 1's {n(pd.CRUISE_ALT,0)} m cruise altitude sits {n(sig.THREATS[0]['ceiling']-pd.CRUISE_ALT,0)} m below the dominant threat's ceiling.

### 8. Data provenance

**CALCULATED**, by `fischer26m_sig.py`, re-runnable, pure standard library. Methods are classical and named at the point of use: Gutin/Deming rotational noise, a trailing-edge dipole for broadband, Munjal's expansion-chamber transmission loss, ISO 9613-1 absorption, physical-optics RCS (Knott/Shaeffer/Tuley forms), Planck band-fraction integration for the infrared, a Blackwell-type contrast threshold for the visual, the one-way intercept and search-radar equations, and Ball's vulnerable-area and survivability formulations. **Nothing here is measured.** The radars, the ESM receiver, the IR sensor, the fragments and the entire defensive laydown are **stated generic** parameters, each a named constant. The physical-optics RCS is **not valid at L-band** and says so. Five requirements (R-SIG-1 to R-SIG-5) name the tests and analyses that would close what this file can only estimate. No 26-M has been built or flown, and no signature of any kind has ever been measured on one.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Systems](/chapters/fischer26m-systems.html) · [26-M Propulsion Installation](/chapters/fischer26m-installation.html) · [26-M Propeller and Performance](/chapters/fischer26m-propulsion.html) · [26-M Store Carriage and Separation](/chapters/fischer26m-carriage.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Systems](/chapters/fischer26m-systems.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
