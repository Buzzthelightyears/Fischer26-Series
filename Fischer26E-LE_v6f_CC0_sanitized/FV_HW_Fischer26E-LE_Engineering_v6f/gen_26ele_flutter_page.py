#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_flutter.md from fischer26ele_flutter.py."""
import io, os, sys, contextlib, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_sd as sd26e
import fischer26e_flutter as flutter26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_flutter as fl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_flutter.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fl.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def life(x):
    return "unbounded" if not math.isfinite(x) else (f"{x:,.0f}" if x < 1e6 else f"{x:.1e}")


def main():
    listing = capture()
    bh, th = fl.MODES_FULL_HI
    bl, tl = fl.MODES_FULL_LO
    nh, nth = fl.MODES_NOMAST_HI
    nl, ntl = fl.MODES_NOMAST_LO
    mode_rows = "\n".join(
        [f"| bending {i + 1} | {bh[i]['f']:.2f} | {bl[i]['f']:.2f} | {nh[i]['f']:.2f} | {nl[i]['f']:.2f} | {nh[i]['f'] / bh[i]['f'] - 1:+.1%} |"
         for i in range(3)] +
        [f"| torsion {i + 1} | {th[i]['f']:.2f} | {tl[i]['f']:.2f} | {nth[i]['f']:.2f} | {ntl[i]['f']:.2f} | {nth[i]['f'] / th[i]['f'] - 1:+.1%} |"
         for i in range(2)])
    flut_rows = "\n".join(
        f"| {name} | {vf:.1f} | {ff:.1f} | {vf / fl.V_D:.2f} | {vf / fl.V_FLUT_REQ - 1:+.0%} | {'met' if vf >= fl.V_FLUT_REQ else 'FAILED'} |"
        for name, vf, ff in (("wing, full EW set (= the 26E's wing), skin " + fl.SKIN_LABELS[0], fl.V_FLUT_WING, fl.F_FLUT_WING),
                             ("wing, full EW set, skin " + fl.SKIN_LABELS[1], fl.V_FLUT_WING_LO, flutter26e.F_FLUT_WING_LO),
                             ("wing, masts removed (workshop fit)", fl.V_FLUT_NOMAST, fl.F_FLUT_NOMAST),
                             ("tail on the booms (binding)", fl.V_FLUT_TAIL, fl.F_FLUT_TAIL)))
    defl_rows = "\n".join(
        f"| {name} | {fl.tip_deflection_box_le(ys, mo, fl.E_SKIN_HI) * 1000:.1f} | {fl.tip_deflection_box_le(ys, mo, fl.E_SKIN_LO) * 1000:.1f} | "
        f"{0.5 * (fl.tip_deflection_box_le(ys, mo, fl.E_SKIN_HI) + fl.tip_deflection_box_le(ys, mo, fl.E_SKIN_LO)) * 1000:.1f} |"
        for name, ys, mo in (("26E-LE governing case (masts off, sd.WING_GOV)", fl._YS_GOV, fl._MO_GOV),
                             ("26E-LE full EW set", fl._YS_FULL, fl._MO_FULL),
                             ("26E at its own limit (= fischer26e_flutter)", fl._YS_26E, fl._MO_26E)))
    g_rows = "\n".join(
        f"| {G / fl.PA_PER_GPA:.0f} | {fp:.2f} | {(format(Vf, '.1f') if Vf else '> ' + format(flutter26e.V_SWEEP_TAIL_BAND, '.0f'))} | "
        f"{(format(Vf / fl.V_D, '.2f') if Vf else '')} | {'FAILED' if (Vf is not None and Vf < fl.V_FLUT_REQ) else 'met'} |"
        for G, fp, Vf, ff in fl.TAIL_G_ROWS)
    fat_rows = "\n".join(
        f"| {name} | {st} | {(format(fl.FATIGUE_26E[key], '.2e') if key in fl.FATIGUE_26E else 'new path')} | {fl.FATIGUE[key]:.2e} | {life(fl.LIFE[key])} | "
        f"{'met' if fl.LIFE[key] >= fl.N_SORTIES_LIFE else 'FAILED'} |"
        for name, st, key in (
            ("wing root cap", f"{fl.SIG_CAP_PER_G / 1e6:.1f} MPa/g", "cap"),
            ("wing root bolts", f"{fl.TAU_ROOT_BOLT_PER_G / 1e6:.1f} MPa/g range", "root_bolt"),
            ("boom root (gust + trim)", f"{fl.SIG_BOOM_PER_N * fl.L_TAIL_GUST_PER_MS / 2 / 1e6:.1f} MPa per m/s gust", "boom"),
            ("catapult shoe bolts", f"{fl.TAU_SHOE_BOLT / 1e6:.1f} MPa per launch", "shoe_bolt"),
            ("shoe bearing on the keel pad", f"{fl.SIG_SHOE_BRG / 1e6:.0f} MPa per launch", "shoe_bearing"),
            ("main-pack retention", f"{fl.P_PACK_LAUNCH / fl.P_PACK_CRASH_ULT:.2f} of ultimate per launch", "pack_retention"),
            ("**new** tray hanger bolts", f"{fl.TAU_TRAY_BOLT_LAUNCH / 1e6:.1f} / {fl.TAU_TRAY_BOLT_LAND / 1e6:.1f} MPa launch / landing", "tray_bolt"),
            ("**new** tray hanger laminate", f"{fl.P_TRAY_LAUNCH / fl.P_TRAY_FWD_ULT:.2f} / {fl.P_TRAY_LAND / fl.P_TRAY_DOWN_ULT:.2f} of ultimate launch / landing", "tray_hanger_lam")))
    gvt_rows = "\n".join(f"| {name} | {f:.2f} | {lo:.2f}–{hi:.2f} |" for name, f, lo, hi in fl.GVT_LINES)

    def fmt(v, name):
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return "—"
        if "effectiveness" in name:
            return f"{v:.3f}"
        if "margin" in name:
            return f"{v:+.1%}"
        if "life" in name:
            return life(v)
        return n(v, 2)

    delta_rows = "\n".join(f"| {name} | {fmt(a, name)} | {fmt(b, name)} | {cause} |" for name, a, b, cause in fl.DELTA_ROWS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in fl.REQUIREMENTS)
    api_rows = "\n".join(f"| `{fn}` | {binds} | {did} |" for f, fn, binds, did in fl.PARENT_API_FINDINGS)
    up_rows = "\n".join(f"| `{sym}` | {what} | {corr} |" for f, sym, what, corr in fl.UPSTREAM_FINDINGS)

    md = f"""<a id="fischer26ele-flutter"></a>
<!-- page: /chapters/fischer26ele-flutter.html | slug: fischer26ele-flutter -->

```yaml
id: "F.LE-FLUTTER"
title: Fischer 26E-LE — Aeroelasticity and Fatigue of the Frozen Frame at the EW Fit
cluster: FISCHER26
source: /chapters/fischer26ele-flutter.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-FLUTTER"]
related: ["F.E-SD", "F.E-LAM", "F.7LE", "F.7A"]
influences: ["F.LE-FCS", "F.LE-MFG", "F.LE-DYN"]
status: reference
trl: 2
```

## Fischer 26E-LE — Aeroelasticity and Fatigue of the Frozen Frame at the EW Fit

*Source page:* `/chapters/fischer26ele-flutter.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-FLUTTER

*Summary:* The 26E's wing box, tail and booms — `lam`'s laminate as `fischer26e_flutter.py` models it — against what the EW fit asks of them: a lower V_D and its 1.2 V_D flutter requirement, a workshop fit with the mast pods removed (never modelled on the 26E), the tip deflection at the governing EW limit case for the proof test, the tail on the booms re-swept, and Miner fatigue on the 26E-LE's own sortie — the shoe path, the new forward-tray launch path, the gust spectrum over a station leg {fl.T_STATION_S / fl.T_STATION_S_26E:.1f}× longer. Every finite-element, p-k and S-N function is the parent's, called at layer 1–2's numbers. Computed by `fischer26ele_flutter.py`; this page is generated from it.

> **KEY TAKEAWAY:** Nothing structural moved and the file proves it: the wing's flutter speed **{n(fl.V_FLUT_WING, 1)} m/s EAS** and the tail-on-booms' **{n(fl.V_FLUT_TAIL, 1)} m/s EAS** are the 26E's to the last digit (same box, same {fl.M_PYLON:.2f} kg pods at {fl.Y_PYLON / (pd26e.B_SPAN / 2):.0%} semi-span, same tube), and the nose mass swap ({fl.DI_NOSE:+.2f} kg m² of pitch inertia) reaches the pod's pitch mode, not the booms'. What moved is the requirement — V_D {n(fl.V_D, 2)} m/s against {n(fl.V_D_26E, 2)}, so 1.2 V_D = **{n(fl.V_FLUT_REQ, 2)} m/s EAS** — and the binding tail clears it by **{fl.MARGIN_TAIL:+.0%}**, met on `lam`'s predicted tube modulus and OPEN until it is measured (closure at {fl.G_TUBE_CLOSE / fl.PA_PER_GPA:.2f} GPa, the CLT value is ×{fl.G_TUBE_MARGIN:.2f}). Two things are new. The **masts-removed fit** — a flight configuration the parent never modelled — raises first bending to {n(fl.F1_BEND_NOMAST, 2)} Hz ({fl.F1_BEND_NOMAST / fl.F1_BEND - 1:+.1%}) and flutters at {n(fl.V_FLUT_NOMAST, 1)} m/s; `fcs`'s notch must cover both fits (R-FLUT-LE-6). And the **forward tray's launch path** ({fl.P_TRAY_LAUNCH:.0f} N aft every launch, {fl.P_TRAY_LAND:.0f} N down every landing on hangers nobody has built) is the shortest fatigue life in the aircraft at {life(fl.LIFE['tray_hanger_lam'])} sorties on an ASSUMED S-N — still {fl.LIFE['tray_hanger_lam'] / fl.N_SORTIES_LIFE:.0f}× the {fl.N_SORTIES_LIFE:,}-sortie target ({fl.DAYS_TO_LIFE:.0f} days of continuous screen at the fleet's {fl.SORTIES_PER_DAY:.2f} sorties per airframe per day), and vertically it is the 6 g airbag landing, not the 4.5 g crash, that sizes it. The proof-test prediction for `mfg`'s ATP is **{fl.TIP_DEFL * 1000:.0f} mm ({fl.TIP_DEFL_MIN * 1000:.0f}–{fl.TIP_DEFL_MAX * 1000:.0f})** on the governing masts-off case at {fl.GOV['n']:.2f} g, replacing layer 2's {fl.TIP_DEFL_SD_LE * 1000:.0f} mm caps-only read-back. Two upstream defects in the parent's fatigue bookkeeping are recorded (pack launch load at the mean rail g; tail fatigue loads divided by SF twice); neither changes a verdict. TRL 2.

### 1. The frozen wing: same box, same pods, new requirement

V_D {n(fl.V_D, 2)} m/s EAS (26E {n(fl.V_D_26E, 2)}); requirement V_flutter ≥ {fl.FLUTTER_SPEED_FACTOR:.1f} V_D = {n(fl.V_FLUT_REQ, 2)} m/s EAS (26E {n(fl.V_FLUT_REQ_26E, 2)}). The full-set modal model is the parent's, rebuilt by the same assembly and asserted identical; the masts-removed fit drops only the pod (the servo and `lam`'s hardpoint stay):

| Mode | full set, skin {fl.SKIN_LABELS[0]} | skin {fl.SKIN_LABELS[1]} | masts off, {fl.SKIN_LABELS[0]} | masts off, {fl.SKIN_LABELS[1]} | shift |
|---|---:|---:|---:|---:|---:|
{mode_rows}

**F1_BAND** (full EW set, exported) {fl.F1_BAND[0]:.2f}–{fl.F1_BAND[1]:.2f} Hz; masts off {fl.F1_BAND_NOMAST[0]:.2f}–{fl.F1_BAND_NOMAST[1]:.2f} Hz.

| Flutter case | V_f m/s EAS | f_f Hz | V_f / V_D | margin on 1.2 V_D | |
|---|---:|---:|---:|---:|---|
{flut_rows}

The wing's flutter speed is a property of the wing: the 26E-LE's {n(fl.V_FLUT_WING, 1)} m/s is the 26E's {n(flutter26e.V_FLUT_WING, 1)}, read live. The masts-off fit flutters at {n(fl.V_FLUT_NOMAST, 1)} m/s ({fl.V_FLUT_NOMAST / fl.V_FLUT_WING - 1:+.1%}); both clear the requirement by a factor of {min(fl.V_FLUT_WING, fl.V_FLUT_NOMAST) / fl.V_FLUT_REQ:.1f}. Divergence {n(fl.V_DIV, 0)} m/s EAS = {fl.V_DIV / fl.V_D:.1f} V_D ({'met' if fl.DIV_MET else 'FAILED'}); reversal {n(fl.V_REV, 0)} m/s = {fl.V_REV / fl.V_D:.1f} V_D; roll effectiveness {fl.ROLL_EFF_VC:.3f} at V_C, {fl.ROLL_EFF_VD:.3f} at V_D (26E {fl.ROLL_EFF_VD_26E:.3f}).

### 2. Tip deflection at the 26E-LE's limit load — the proof-test prediction

Governing EW case (layer 2's `sd.WING_GOV`): '{fl.GOV['name']}', {n(fl.GOV['m'], 2)} kg at {fl.GOV['n']:+.3f} g limit, pods off; root moment {n(fl._MO_GOV[0], 1)} Nm limit (full set {n(fl._MO_FULL[0], 1)}; 26E {n(fl._MO_26E[0], 1)}). Integrated on the parent's full box (caps + webs + skins):

| Case | skin {fl.SKIN_LABELS[0]}, mm | skin {fl.SKIN_LABELS[1]}, mm | mid, mm |
|---|---:|---:|---:|
{defl_rows}

**Prediction {fl.TIP_DEFL * 1000:.1f} mm**, first-article band **{fl.TIP_DEFL_MIN * 1000:.0f}–{fl.TIP_DEFL_MAX * 1000:.0f} mm** (skin bound × laminate modulus ±{fl.E_SCATTER:.0%}). Layer 2's caps-only read-back for the same case is {fl.TIP_DEFL_SD_LE * 1000:.1f} mm against its {fl.DEFL_ALLOW * 1000:.1f} mm target; the full box sits at {fl.TIP_DEFL / fl.DEFL_ALLOW:.0%} of it. The ATP loads the article to {fl.GOV['n']:.2f} g on a {n(fl.GOV['m'], 2)} kg Schrenk distribution with the pods off (R-FLUT-LE-5).

### 3. The tail on the booms

Flutter at **{n(fl.V_FLUT_TAIL, 1)} m/s EAS**, {fl.F_FLUT_TAIL:.2f} Hz (pitch on boom torsion coalescing with heave), k {fl.K_FLUT_TAIL:.2f} — identical to the 26E's. Against {n(fl.V_FLUT_REQ, 2)} m/s: {fl.V_FLUT_TAIL / fl.V_D:.2f} V_D, margin {fl.MARGIN_TAIL:+.0%} (26E {fl.MARGIN_TAIL_26E:+.0%}). Modes: heave {fl.F_TAIL_HEAVE:.2f}, roll {fl.F_TAIL_ROLL:.2f}, pitch {fl.F_TAIL_PITCH:.2f}, plate bending {fl.F_TAIL_PLATE_BEND:.2f}, plate torsion {fl.F_TAIL_PLATE_TORS:.2f} Hz — every one {fl.F_TAIL_HEAVE - flutter26e.F_TAIL_HEAVE:+.2f} Hz against the 26E, because the model is grounded at the wing and the nose's {fl.DI_NOSE:+.2f} kg m² is `dyn`'s. The tail load did change ({n(fl.P_TAIL_ULT_LE, 1)} N ultimate against {n(fl.P_TAIL_ULT_26E, 1)}); it reaches the boom's fatigue, not its stiffness.

| G_tube GPa | pitch Hz | V_f m/s EAS | V_f / V_D | vs {n(fl.V_FLUT_REQ, 2)} |
|---:|---:|---:|---:|---|
{g_rows}

The requirement closes at **G ≥ {fl.G_TUBE_CLOSE / fl.PA_PER_GPA:.2f} GPa** (26E {fl.G_TUBE_CLOSE_26E / fl.PA_PER_GPA:.2f}); `lam`'s CLT {fl.G_TUBE / fl.PA_PER_GPA:.2f} GPa is ×{fl.G_TUBE_MARGIN:.2f}. A GVT tail pitch frequency below {fl.F_TAIL_PITCH_MIN:.2f} Hz grounds the aircraft (R-FLUT-LE-3).

### 4. Fatigue over {fl.N_SORTIES_LIFE:,} sorties of the 26E-LE's mission

One sortie: launch at {n(fl.P_SHOE_LIMIT, 0)} N on the shoe (26E {n(fl.P_SHOE_LIMIT_26E, 0)}) and {fl.P_TRAY_LAUNCH:.0f} N aft on the new tray path; {n(fl.T_STATION_S / 3600, 2)} h at V_C {n(fl.V_CRUISE, 2)} m/s EAS in the gust spectrum (26E {n(fl.T_STATION_S_26E / 3600, 2)} h) — {n(fl.GUST_CYCLES_PER_SORTIE, 0)} gust cycles ({fl.GUST_CYCLES_PER_SORTIE / fl.GUST_CYCLES_PER_SORTIE_26E:.2f}× the 26E's); one reefed opening at {fl.N_OPEN_REEFED:.0f} g; one landing at {fl.N_LAND_AIRFRAME:.0f} g with {fl.P_TRAY_LAND:.0f} N down on the tray. The fleet rotation (layer 1) implies {fl.SORTIES_PER_DAY:.2f} sorties per airframe per day: {fl.N_SORTIES_LIFE:,} sorties is {fl.DAYS_TO_LIFE:.0f} days of continuous screen. The tray hangers are ASSUMED ({fl.N_TRAY_BOLTS} × M{fl.D_TRAY_BOLT * 1000:.0f}, bearing in {fl.T_TRAY_LUG * 1000:.0f} mm), sized vertically to the {fl.TRAY_VERT_GOV} ({fl.P_TRAY_DOWN_ULT:.0f} N ultimate, above the {sd.P_TRAY_DOWN:.0f} N down-crash case):

| Point | stress per cycle | D per 1,000, 26E | D per 1,000, 26E-LE | life, sorties | |
|---|---|---:|---:|---:|---|
{fat_rows}

Shortest life: {fl.LIFE_MIN_POINT} at {life(fl.LIFE_MIN)} sorties, {fl.LIFE_MIN / fl.N_SORTIES_LIFE:.0f}× the target → {'met' if fl.FATIGUE_MET else 'FAILED'}. The cap sees {fl.SIG_CAP_PER_G * fl.N_LIMIT_POS / fl.CAP_ALLOW:.0%} of its design stress at limit; the longer leg multiplies the gust damage {fl.GUST_CYCLES_PER_SORTIE / fl.GUST_CYCLES_PER_SORTIE_26E:.1f}× and changes no verdict.

### 5. GVT bands, the notch, requirements

| GVT mode | predicted Hz | accept Hz |
|---|---:|---:|
{gvt_rows}

Exports for `fcs`: `F1_BAND` {fl.F1_BAND[0]:.2f}–{fl.F1_BAND[1]:.2f} Hz, `F1_BAND_NOMAST` {fl.F1_BAND_NOMAST[0]:.2f}–{fl.F1_BAND_NOMAST[1]:.2f}, `NOTCH_WING_HZ` {fl.NOTCH_WING_HZ:.2f} (width {fl.NOTCH_WING_BW_HZ:.2f}, the union of both fits' bands; 26E {fl.NOTCH_WING_HZ_26E:.2f} / {fl.NOTCH_WING_BW_HZ_26E:.2f}), `NOTCH_TAIL_HZ` {fl.NOTCH_TAIL_HZ:.2f} (width {fl.NOTCH_TAIL_BW_HZ:.2f}), `NOTCH_TAIL_PITCH_HZ` {fl.NOTCH_TAIL_PITCH_HZ:.2f}, `TAIL_ON_BOOMS_MODE`; rate-loop crossover below {fl.F_RATE_LOOP_MAX_HZ:.1f} Hz.

| Id | Requirement and acceptance |
|---|---|
{req_rows}

### 6. Parent-API and upstream findings

| Parent function | binds | what this file did |
|---|---|---|
{api_rows}

| Frozen symbol | as published | corrected |
|---|---|---|
{up_rows}

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Cause |
|---|---:|---:|---|
{delta_rows}

This module replaces no `pd.MASS_ITEMS` row: the wing and tail rows are frozen common parts (basis '{pd.MASS_BASIS[flutter26e.WING_ROW_NAME_L1]}'); the parent's build-ups read {flutter26e.M_WING_TOTAL:.3f} kg against the wing row's {flutter26e.WING_ROW_L1:.3f} ({flutter26e.WING_VS_L1:+.2%}) and {flutter26e.M_TAIL_TOTAL:.3f} against the tail row's {flutter26e.TAIL_ROW_L1:.3f} ({flutter26e.TAIL_VS_L1:+.2%}).

### Listing

```
{listing}```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
