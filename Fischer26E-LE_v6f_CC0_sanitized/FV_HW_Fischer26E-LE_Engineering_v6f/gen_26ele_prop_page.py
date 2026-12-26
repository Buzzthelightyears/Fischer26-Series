#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_prop.md from fischer26ele_prop.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_prop as prop26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_prop as pr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_prop.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pr.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def pt_row(label, p):
    return (f"| {label} | {p['V']:.2f} | {p['rho']:.3f} | {p['rpm']:,.0f} | {p['J']:.2f} | {p['T']:.1f} | "
            f"{p['eta_prop']:.3f} | {p['P_shaft']:,.0f} | {p['I_q']:.1f} | {p['V_pack']:.1f} | {p['eta_m']:.3f} | "
            f"{p['eta_esc']:.3f} | {p['P_el_total']:,.0f} | {p.get('limiter', 'thrust = drag')} |")


PT_HEAD = ("| point | V m/s | ρ | rpm | J | T N | η_prop | P_shaft W | I_q A | V_pack | η_m | η_ESC | P_el W | limiter |\n"
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")


def main():
    listing = capture()
    identity_rows = "\n".join(
        f"| {lbl} | {a:.6f} | {b:.6f} | {b - a:.1e} |"
        for lbl, a, b in (("cruise rpm", prop26e.CRUISE["rpm"], pr.CRUISE_IDENTITY["rpm"]),
                          ("cruise η_prop", prop26e.CRUISE["eta_prop"], pr.CRUISE_IDENTITY["eta_prop"]),
                          ("cruise P_el incl. hotel, W", prop26e.CRUISE["P_el_total"], pr.CRUISE_IDENTITY["P_el_total"]),
                          ("launch thrust, N", prop26e.LAUNCH_PT["T"], pr.LAUNCH_IDENTITY["T"]),
                          ("launch gradient", prop26e.LAUNCH_PT["grad"], pr.LAUNCH_IDENTITY["grad"]),
                          ("static thrust SL, N", prop26e.STATIC_SL["T"], pr.STATIC_IDENTITY["T"])))
    cruise_rows = "\n".join(pt_row(lbl, p) for lbl, p in (
        ("the 26E at its cruise (live)", prop26e.CRUISE),
        (f"26E-LE cruise {n(pr.STATION_ALT, 0)} m ISA", pr.CRUISE),
        (f"+ sd.CD_TRIM_CRUISE {pr.CD_TRIM_CRUISE:.5f}", pr.CRUISE_TRIM),
        ("end-of-mission pack", pr.CRUISE_END),
        (f"cold ISA{pr.DT_COLD:+.0f}, heaters on", pr.CRUISE_COLD),
        (f"hot-and-high {n(pr.STATION_ALT_MTN, 0)} m ISA{pr.DT_HOT:+.0f}", pr.CRUISE_HOT_HIGH),
        (f"mountain {n(pr.STATION_ALT_MTN, 0)} m ISA", pr.CRUISE_MTN),
        (f"the 26E's station {n(pd26e.CRUISE_ALT, 0)} m, EW fit", pr.CRUISE_26E_ALT)))
    chain_rows = "\n".join(
        f"| {lbl} | {a} | {b} |"
        for lbl, a, b in (("drag at cruise, N", f"{pr.CRUISE['D']:.3f}", f"{pr.CRUISE['T']:.3f}"),
                          ("η_prop", f"{pd26e.ETA_PROP_CRUISE:.4f}", f"{pr.ETA_PROP_CRUISE_LE:.4f}"),
                          ("η_motor × η_ESC", f"{pr.ETA_CHAIN_26E_CITED:.4f}", f"{pr.ETA_CHAIN_CRUISE_LE:.4f}"),
                          ("propulsive power at the pack, W", f"{pr.P_PROP_L1_W:.1f}", f"{pr.CRUISE['P_el']:.1f}"),
                          ("P_el at the pack incl. hotel, W", f"{pd.P_CRUISE_W:.1f}", f"{pr.P_EL_CRUISE_LE_W:.1f}")))
    map_j = "| J | " + " | ".join(f"{r['J']:.2f}" for r in pr.ETA_MAP_LE) + " |"
    map_sep = "|---|" + "---:|" * len(pr.ETA_MAP_LE)
    map_eta = "| η | " + " | ".join(f"{r['eta']:.3f}" for r in pr.ETA_MAP_LE) + " |"
    climb_rows = "\n".join(pt_row(lbl, p) for lbl, p in (
        [(f"climb WOT {h:,.0f} m ISA", pr.CLIMB_PTS[h]) for h in pr.CLIMB_ALTS_LE]
        + [(f"climb WOT {h:,.0f} m ISA{pr.DT_HOT:+.0f} (hot-and-high)", p) for h, p in pr.CLIMB_HOT_HIGH.items()]
        + [(f"climb WOT {h:,.0f} m ISA{pr.DT_COLD:+.0f} (arctic)", pr.CLIMB_COLD[h]) for h in pr.CLIMB_ALTS_LE]))
    table_rows = "\n".join(f"| {rho:.4f} | {P:,.0f} | {Pr:,.0f} | {Pb:,.0f} | {P / Pr - 1:+.1%} |"
                           for rho, P, Pr, _f, Pb in pr.WOT_TABLE_LE)
    climb_cases = "\n".join(
        f"| {lbl} | {m['E_climb']:.1f} | {m['t_climb'] / 60:.2f} | {m['roc']:.2f} |"
        for lbl, m in ((f"layer 1 as published ({n(pr.FIELD_ELEV_DESIGN, 0)} → {n(pr.STATION_ALT, 0)} m)", pr.MISSION_L1),
                       ("η swapped, pd's power-available", pr.MISSION_ETA_SWAP),
                       ("η swapped + this module's WOT table", pr.MISSION_ETA_SWAP_BEMT),
                       (f"hot-and-high {n(pr.FIELD_ELEV_MAX, 0)} → {n(pr.STATION_ALT_MTN, 0)} m ISA{pr.DT_HOT:+.0f} (layer 1)", pd.MISSION_HOT),
                       ("hot-and-high, this module", pr.MISSION_HOT_BEMT),
                       (f"arctic ISA{pr.DT_COLD:+.0f}, heaters on (layer 1)", pd.MISSION_COLD),
                       ("arctic, this module", pr.MISSION_COLD_BEMT)))
    station_rows = "\n".join(
        f"| {lbl} | {t:.2f} | {t - pr.T_ONSTATION_L1:+.2f} |"
        for lbl, t in ((f"layer 1 as published (pd.T_ONSTATION)", pr.T_ONSTATION_L1),
                       (f"pd.mission with η {pr.ETA_PROP_CRUISE_LE:.4f} / {pr.ETA_PROP_CLIMB_LE:.4f} swapped in", pr.T_ONSTATION_ETA_SWAP),
                       ("+ this module's WOT table (climb)", pr.T_ONSTATION_ETA_SWAP_BEMT),
                       ("**full chain** (BEMT prop, motor, ESC, 22P sag)", pr.T_ONSTATION_FULL),
                       (f"full chain, trimmed (CD_TRIM_CRUISE {pr.CD_TRIM_CRUISE:.5f})", pr.T_ONSTATION_TRIM),
                       ("full chain, LOW band", pr.T_ONSTATION_FULL_LO),
                       ("full chain, HIGH band", pr.T_ONSTATION_FULL_HI),
                       (f"full chain, EMCON-0 silent", pr.T_ONSTATION_SILENT),
                       (f"full chain, arctic (upper bound; env owns the cold)", pr.T_ONSTATION_COLD),
                       (f"full chain, hot-and-high station", pr.T_ONSTATION_HOT_HIGH),
                       (f"full chain, the 26E's station {n(pd26e.H_AGL_DESIGN, 0)} m AGL", pr.T_ONSTATION_26E_ALT)))
    launch_rows = "\n".join(
        f"| {lbl} | {a:.3f} | {b:.3f} | {a - b:+.3f} |"
        for lbl, a, b in (("thrust at exit, corner, N", pr.T_LAUNCH_CORNER_N, pd.LAUNCH_CORNER["T"]),
                          ("drag at exit, corner, N", pr.LAUNCH_CORNER["D"], pr.D_EXIT_CORNER_L1),
                          ("climb gradient at release, corner", pr.GRAD_LAUNCH_CORNER, pd.LAUNCH_CORNER["grad"]),
                          ("thrust at exit, design field, N", pr.LAUNCH_FIELD["T"], pd.LAUNCH_FIELD["T"]),
                          ("climb gradient, design field", pr.GRAD_LAUNCH_FIELD, pd.LAUNCH_FIELD["grad"]),
                          ("static thrust SL, N", pr.T_STATIC_SL_N, pd.LAUNCH_SL["T_static"])))
    pitch_rows = "\n".join(
        f"| {r['prop'].name} | {r['prop'].PD:.2f} | {r['cruise']['rpm']:,.0f} | {r['cruise']['J']:.2f} | "
        f"{r['cruise']['eta_prop']:.3f} | {r['cruise']['P_el_total']:,.0f} | {r['t']:.2f} | {r['launch']['grad']:.3f} | "
        f"{'**the 26E’s (common part)**' if r['prop'].PD == pr.PROP.PD else ('ok' if r['ok'] else 'fails the launch gate')} |"
        for r in pr.PITCH_SCREEN)
    winding_rows = "\n".join(
        f"| {lbl} | {pt['I_q']:.1f} | {pt['rpm']:,.0f} | {pt['T_amb']:+.1f} | {T_w:.1f} | {'met' if met else '**exceeded**'} |"
        for lbl, pt, T_w, met in pr.WINDING)
    delta_rows = "\n".join(
        (f"| {name} | {a:.4f} | {b:.4f} | {b - a:+.4f} | {cause} |" if (name.startswith("eta") or name.endswith("J")
                                                                        or "Mach" in name or "scale" in name) else
         f"| {name} | {a:.3f} | {b:.3f} | {b - a:+.3f} | {cause} |" if "gradient" in name else
         f"| {name} | {n(a, 2)} | {n(b, 2)} | {b - a:+.2f} | {cause} |")
        for name, a, b, cause in pr.DELTA_ROWS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in pr.REQUIREMENTS)
    pitch_verdict = (f"The 26E's P/D {pr.PROP.PD:.2f} is also the best of the family at the 26E-LE's point; the next "
                     f"({pr.PITCH_BEST_OTHER['prop'].name}) is {pr.PITCH_GAIN_H * 60:+.1f} min away. No option is opened."
                     if pr.PITCH_IS_26E else
                     f"{pr.PITCH_BEST_OTHER['prop'].name} buys {pr.PITCH_GAIN_H * 60:+.1f} min — "
                     + ("above the threshold: **R-PROP-LE-1 publishes it as an option, not adopted**."
                        if pr.PITCH_OPTION else "below the threshold: the 26E's pitch stands."))

    md = f"""<a id="fischer26ele-prop"></a>
<!-- page: /chapters/fischer26ele-propulsion.html | slug: fischer26ele-propulsion -->

```yaml
id: "F.LE-PROP"
title: Fischer 26E-LE — Propulsion (the 26E's propeller and motor at the 26E-LE's points)
cluster: FISCHER26
source: /chapters/fischer26ele-propulsion.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-PROP", "F.E-PD", "F.E-INSTALL"]
related: ["F.7LE", "F.7A", "F.BLE", "F.E-SIG"]
influences: ["F.LE-PD", "F.LE-SIG", "F.LE-INSTALL", "F.LE-MASS"]
status: reference
trl: 2
```

## Fischer 26E-LE — Propulsion (the 26E's propeller and motor at the 26E-LE's points)

*Source page:* `/chapters/fischer26ele-propulsion.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-PROP

*Summary:* The Fischer 26E's frozen propeller–motor pair — the {pr.PROP.name} folding {prop26e.BLADE_WORD[pr.PROP.B]}-blade on the R-PD-MOTOR motor (KV {pr.MOTOR.KV:.1f}, {pr.MOTOR.Q_MAX:.2f} Nm continuous), its BEMT map, loss-model motor and ESC — called at the 26E-LE's points: the derived cruise at {n(pr.STATION_ALT, 0)} m MSL on the EW-fit polar and the 12S{pd.P_TOTAL}P pack, the climb from the {n(pr.FIELD_ELEV_DESIGN, 0)} m field and at the hot-and-high and arctic corners, the catapult release at the EW-fit mass, the 26E's own station as a cross-check, with the efficiencies handed back to layer 1's mission through the parent's own controlled swap. Computed by `fischer26ele_prop.py` on `fischer26e_prop.py`'s functions; this page is generated from it. Nothing here computes the payload's radiating performance (D7).

> **KEY TAKEAWAY:** The 26E's pair is the right pair for the 26E-LE, and layer 1's numbers hold. At {n(pr.V_CRUISE_TAS, 2)} m/s TAS in the denser air of {n(pr.STATION_ALT, 0)} m the prop turns **{pr.RPM_CRUISE_LE:,.0f} rpm** at J {pr.J_CRUISE_LE:.3f} (the 26E: {prop26e.RPM_CRUISE:,.0f} rpm, J {prop26e.J_CRUISE:.3f}) with **η_prop {pr.ETA_PROP_CRUISE_LE:.4f}** against the {pd26e.ETA_PROP_CRUISE:.4f} layer 1 carries ({pr.ETA_PROP_CRUISE_LE - pd26e.ETA_PROP_CRUISE:+.4f}); the motor and ESC at the lower torque give back less ({pr.ETA_CHAIN_CRUISE_LE:.4f} against the cited {pr.ETA_CHAIN_26E_CITED:.4f}), so the pack power is **{n(pr.P_EL_CRUISE_LE_W, 0)} W** against pd.P_CRUISE_W {n(pd.P_CRUISE_W, 0)} ({pr.P_EL_CRUISE_LE_W - pd.P_CRUISE_W:+.1f} W) and the full-chain station time **{n(pr.T_ONSTATION_FULL, 2)} h** [{n(pr.T_ONSTATION_FULL_LO, 2)}–{n(pr.T_ONSTATION_FULL_HI, 2)}] against layer 1's {n(pr.T_ONSTATION_L1, 2)} ({pr.T_ONSTATION_FULL / pr.T_ONSTATION_L1 - 1:+.2%}, inside the parent's {prop26e.CONV_TOL_T_FRAC:.1%}). Layer 1's cruise point does not move: the full-chain minimum sits on the same 1.3 Vs floor. With layer 2's trim drag (CD_TRIM_CRUISE {pr.CD_TRIM_CRUISE:.5f}) the station is **{n(pr.T_ONSTATION_TRIM, 2)} h** ({pr.DT_TRIM_H * 60:+.1f} min). The climb to the station costs {n(pr.E_CLIMB_LE_WH, 0)} Wh on the frozen pair's own WOT table ({pr.E_CLIMB_LE_WH / pr.MISSION_L1['E_climb'] - 1:+.1%} on layer 1's), at the torque rating throughout, {n(pr.ROC_CLIMB_TOP_LE, 2)} m/s at the top. The corner release ({n(pr.FIELD_ELEV_MAX, 0)} m, ISA{pr.DT_HOT:+.0f}) gives **{n(pr.T_LAUNCH_CORNER_N, 1)} N** at {n(pd.LAUNCH_CORNER['V_exit'], 2)} m/s, gradient **{pr.GRAD_LAUNCH_CORNER:.3f}** against the {pr.CAT_CLIMB_GATE:.2f} gate ({'met' if pr.LAUNCH_GATE_MET else 'FAILED'}). Of the family's pitches on the frozen motor the 26E's P/D {pr.PROP.PD:.2f} is {'still the best' if pr.PITCH_IS_26E else 'not the best'} at this point (the best other pitch, {pr.PITCH_BEST_OTHER['prop'].name}, is {pr.PITCH_GAIN_H * 60:+.1f} min away against a {pr.OPTION_THRESHOLD_H * 60:.0f} min threshold); {'an option is published, not adopted (R-PROP-LE-1)' if pr.PITCH_OPTION else 'no second part number'}. For `sig`: tip {n(pr.TIP_SPEED_CRUISE_LE, 1)} m/s (M {pr.TIP_MACH_CRUISE_LE:.3f}), BPF **{n(pr.BPF_CRUISE_LE_HZ, 1)} Hz** at cruise (26E {n(prop26e.BPF_CRUISE_HZ, 1)}). What the lower station changes thermally: its hot-and-high corner is {pr.CLIMB_HOT_HIGH[pr.FIELD_ELEV_MAX]['T_amb']:+.0f} °C ambient where the 26E's was {prop26e.CORNER_HOT['T_amb']:+.1f} °C, and `install`'s network puts the winding at {pr.WINDING_WORST_CLIMB[2]:.0f} °C there — the same class of case as the 26E's own hot-field climb ({pr.WINDING_26E_WORST_CLIMB['pt']['T_wind']:.0f} °C), already derated; the 26E-LE `install` re-runs it (R-PROP-LE-5). TRL 2.

### 1. The pair and the points

Propeller {pr.PROP.name} (P/D {pr.PROP.PD:.2f}, pitch {prop26e.PROP_PITCH_IN:.1f} in, solidity {prop26e.PROP_SOLIDITY:.4f}); motor the U11 class scaled kq {pr.MOTOR.kq:.4f} / kkv {pr.MOTOR.kkv:.4f} — KV {pr.MOTOR.KV:.1f} rpm/V, {pr.MOTOR.I_MAX:.1f} A, {pr.MOTOR.Q_MAX:.2f} Nm continuous; ESC and loss constants `fischer26e_prop`'s. Both are **common parts** and are not re-selected. The aircraft: {n(pr.MTOW, 2)} kg on the EW-fit polar (turret and Starlink off), 12S{pd.P_TOTAL}P at R_pack {pr.R_PACK_LE * 1000:.2f} mΩ (26E 12S{pd26e.PACK['P']}P, {pr.R_PACK_26E * 1000:.2f}), hotel {n(pr.HOTEL_W, 1)} W at {pd.EMCON_DESIGN}; station {n(pr.STATION_ALT, 0)} m MSL, ρ {pr.RHO_ST:.4f} kg/m³; cruise {n(pr.V_CRUISE_TAS, 2)} m/s TAS ({n(pr.V_CRUISE_EAS, 2)} EAS).

### 2. Parent-API finding — what `fischer26e_prop` binds, and the rebuilt wrappers

`motor_state` binds the 12S18P pack resistance at module scope; `trim_point` / `wot_point` bind the 26E's drag polar (turret on) and the 26E's hotel; `shaft_power_available_bemt(V, ρ, m)` scales the motor with the mass argument (the 26E's sizing-loop convenience). `fischer26ele_prop.py` rebuilds `motor_state_le`, `rpm_cap_le`, `trim_point_le`, `wot_point_le` and `shaft_power_available_le` on the parent's own helpers with the pack resistance, the drag function, the trim drag and the hotel as arguments, and proves them at the parent's inputs:

| figure | fischer26e_prop | rebuilt here | Δ |
|---|---:|---:|---:|
{identity_rows}

`fischer26e_install.motor_point` is parameterised and is called, not copied (section 9). The 22P pack alone, at the 26E's own cruise point, changes the pack power by {pr.CRUISE_26E_ON_22P['P_el_total'] - prop26e.CRUISE['P_el_total']:+.2f} W (sag {pr.V_BUS_NOM - prop26e.CRUISE['V_pack']:.3f} → {pr.V_BUS_NOM - pr.CRUISE_26E_ON_22P['V_pack']:.3f} V).

### 3. Cruise at the station

{PT_HEAD}
{cruise_rows}

P_el includes the hotel of the case ({n(pr.HOTEL_W, 1)} W EMCON-2; {n(pd.HOTEL_COLD_W, 1)} W cold; the 26E row {n(pr.HOTEL_26E_W, 0)} W). The chain against layer 1's, P = D V / η_prop / (η_m η_ESC) + hotel:

| | layer 1 (pd) | this module |
|---|---:|---:|
{chain_rows}

The prop takes {pr.P_EL_L1_AT_ETA_LE_W - pd.P_CRUISE_W:+.2f} W on layer 1's chain; the motor and ESC at this torque and current give {pr.P_EL_CRUISE_LE_W - pr.P_EL_L1_AT_ETA_LE_W:+.2f} W back; net {pr.P_EL_CRUISE_LE_W - pd.P_CRUISE_W:+.2f} W ({pr.P_EL_CRUISE_LE_W / pd.P_CRUISE_W - 1:+.2%}). The η–J map at {pr.RPM_CRUISE_LE:,.0f} rpm and station density:

{map_j}
{map_sep}
{map_eta}

The map peaks at J {pr.J_ETA_PEAK:.2f} (η {pr.ETA_MAP_PEAK['eta']:.3f}); the 26E-LE flies at J {pr.J_CRUISE_LE:.3f}, {pr.ETA_MAP_PEAK['eta'] - pr.ETA_PROP_CRUISE_LE:.3f} under the peak. **Does layer 1's cruise point move?** Swept on the full chain from the 1.3 Vs floor to 1.8 Vs, the minimum pack power {n(pr.CRUISE_FULL_BEST['P_el_total'], 1)} W is at {n(pr.V_CRUISE_FULL, 2)} m/s: the point {'moves' if pr.CRUISE_MOVES else 'does not move — the floor governs and `pd.V_CRUISE_DESIGN` stands'}. Back-EMF ceiling at the cruise current {pr.CRUISE['rpm_cap']:,.0f} rpm nominal, {pr.CRUISE_END['rpm_cap']:,.0f} at end of mission; cruise holds to the end of the pack, trimmed too.

### 4. Climb

WOT at 1.3 Vs on the frozen pair, the EW-fit drag:

{PT_HEAD}
{climb_rows}

The WOT table at the EW-fit climb speed, handed to `pd.mission` through `prop26e.run_pd_with` in place of `pd26e.shaft_power_available` (which layer 1 calls with m = pd.MTOW, so it flies its U11 table × motor_power_factor({n(pr.MTOW, 2)} kg) = {pr.F_MOTOR_L1_LE:.4f} rather than the frozen {pr.F_MOTOR_FROZEN:.2f} — an upstream note, {pr.F_MOTOR_L1_LE / pr.F_MOTOR_FROZEN - 1:+.2%}):

| ρ kg/m³ | this module, W | pd flies (m = LE), W | 26E BEMT table, W | Δ vs pd |
|---:|---:|---:|---:|---:|
{table_rows}

| climb case (pd.mission re-run) | E Wh | t min | RoC top m/s |
|---|---:|---:|---:|
{climb_cases}

Climb energy {n(pr.E_CLIMB_LE_WH, 1)} Wh against `pd.MISSION['E_climb']` {n(pr.MISSION_L1['E_climb'], 1)} ({pr.E_CLIMB_LE_WH / pr.MISSION_L1['E_climb'] - 1:+.1%}); the 26E's own climb to {n(pd26e.H_AGL_DESIGN, 0)} m AGL was {n(prop26e.E_CLIMB_BEMT_WH, 0)} Wh. Climb η_prop, mean of the three ISA points, {pr.ETA_PROP_CLIMB_LE:.4f} (26E {prop26e.ETA_PROP_CLIMB_BEMT:.4f}).

### 5. On station

| construction | h | Δ |
|---|---:|---:|
{station_rows}

Published: **{n(pr.T_ONSTATION_FULL, 2)} h** [{n(pr.T_ONSTATION_FULL_LO, 2)} .. {n(pr.T_ONSTATION_FULL_HI, 2)}] at {pd.EMCON_DESIGN}; **{n(pr.T_ONSTATION_TRIM, 2)} h trimmed** ({pr.DT_TRIM_H * 60:+.1f} min; layer 2 priced {sd.DT_TRIM_H * 60:+.1f} min on layer 1's chain). Layer 1's {n(pr.T_ONSTATION_L1, 2)} h {'holds' if abs(pr.T_ONSTATION_FULL - pr.T_ONSTATION_L1) / pr.T_ONSTATION_L1 <= prop26e.CONV_TOL_T_FRAC else 'does not hold'} inside the parent's {prop26e.CONV_TOL_T_FRAC:.1%} ({pr.T_ONSTATION_FULL / pr.T_ONSTATION_L1 - 1:+.2%}). Cross-check at the 26E's station with the EW fit: layer 1's `pd.MISSION_26E_ALT` {n(pd.MISSION_26E_ALT['t'], 2)} h at {n(pd.MISSION_26E_ALT['P'], 0)} W; the full chain {n(pr.T_ONSTATION_26E_ALT, 2)} h at {n(pr.CRUISE_26E_ALT['P_el_total'], 0)} W.

### 6. Launch

| | this module | layer 1 (pd) | Δ |
|---|---:|---:|---:|
{launch_rows}

Gate `pd.CAT_CLIMB_GATE` {pr.CAT_CLIMB_GATE:.2f}: corner gradient {pr.GRAD_LAUNCH_CORNER:.3f} nominal, worst over the parent's named band {pr.GRAD_LAUNCH_CORNER_WORST:.3f} → {'met' if pr.LAUNCH_GATE_MET and pr.GRAD_LAUNCH_CORNER_WORST >= pr.CAT_CLIMB_GATE else 'FAILED'}; limiter '{pr.LAUNCH_CORNER['limiter']}', bus current {pr.LAUNCH_CORNER['I_bus']:.1f} A against the {prop26e.ESC_I_CONT:.0f} A ESC class. Upstream note: `pd.LAUNCH_CORNER` evaluates the exit drag on the 26E polar (turret on), {n(pr.D_EXIT_CORNER_L1, 2)} N against {n(pr.D_EXIT_CORNER_LE, 2)} N on the EW-fit polar — conservative. Static {n(pr.T_STATIC_SL_N, 0)} N ({pr.T_STATIC_SL_N - prop26e.T_STATIC_SL_N:+.1f} N against the 26E's; BEMT at J = 0 reads high by up to {prop26e.BEMT_STATIC_OPTIMISM:.0%}, 26E R-PROP-1 stands).

### 7. Is the 26E's pitch still right at 1,000 m? (R-PROP-LE-1)

The family's pitch ratios at the chosen diameter and blade count on the frozen motor, at the 26E-LE's cruise; station time on the full chain; gates: cruise held, launch gradient ≥ {pr.CAT_CLIMB_GATE:.2f} at the corner. Threshold for an option {pr.OPTION_THRESHOLD_H * 60:.0f} min (assumed, a decision).

| prop | P/D | cruise rpm | J | η_prop | P_el W | h on station | corner gradient | |
|---|---:|---:|---:|---:|---:|---:|---:|---|
{pitch_rows}

{pitch_verdict}

### 8. Tip speed, tip Mach, BPF — for `sig`

Cruise {pr.RPM_CRUISE_LE:,.0f} rpm (26E {prop26e.RPM_CRUISE:,.0f}): tip {n(pr.TIP_SPEED_CRUISE_LE, 1)} m/s, M {pr.TIP_MACH_CRUISE_LE:.3f} (26E {n(prop26e.TIP_SPEED_CRUISE, 1)}, M {prop26e.TIP_MACH_CRUISE:.3f}), **BPF {n(pr.BPF_CRUISE_LE_HZ, 1)} Hz** (26E {n(prop26e.BPF_CRUISE_HZ, 1)}), disc loading {n(pr.DISC_LOADING_CRUISE, 1)} N/m². Climb WOT at the station {pr.CLIMB_PTS[pr.STATION_ALT]['rpm']:,.0f} rpm, tip {n(pr.TIP_SPEED_CLIMB_LE, 1)} m/s (M {pr.TIP_MACH_CLIMB_LE:.3f}), BPF {n(pr.BPF_CLIMB_LE_HZ, 1)} Hz; static on the rail {pr.STATIC_SL['rpm']:,.0f} rpm, M {pr.STATIC_SL['M_tip']:.3f}. Highest tip Mach at any 26E-LE WOT point {pr.TIP_MACH_MAX_LE:.3f} (26E {prop26e.TIP_MACH_MAX:.3f}; section model valid to M {prop26e.M_MODEL_MAX:.1f}). The RF emission of the payload is not modelled (D7).

### 9. The copper at the lower climb — `fischer26e_install.motor_point`, called

| case | I_q A | rpm | T_amb °C | T_wind °C | limit {pr.T_WIND_LIMIT_C:.0f} °C |
|---|---:|---:|---:|---:|---|
{winding_rows}

The 26E's own hottest install cases, live: static '{pr.WINDING_26E_WORST['label']}' {pr.WINDING_26E_WORST['pt']['T_wind']:.1f} °C, climbing '{pr.WINDING_26E_WORST_CLIMB['label']}' {pr.WINDING_26E_WORST_CLIMB['pt']['T_wind']:.1f} °C. The 26E-LE's ISA climb is cooler than the 26E's; its hot-and-high corner at {pr.CLIMB_HOT_HIGH[pr.FIELD_ELEV_MAX]['T_amb']:+.0f} °C ambient is {pr.WINDING_WORST_CLIMB[2] - pr.WINDING_26E_WORST_CLIMB['pt']['T_wind']:+.1f} °C against the 26E's hot-field climb — the same class of case, carrying install's derate. The verdict, the derate and the rail dwell are `install`'s (R-PROP-LE-5).

### 10. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

Mass: the propeller and the motor are common parts; this module replaces no row of `pd.MASS_ITEMS` (the parent's {prop26e.PROP_MASS_DELTA * 1000:+.1f} g prop and {prop26e.MOTOR_MASS_DELTA * 1000:+.1f} g motor deltas against the 26E's 'motor + ESC + propeller + mount' row stand; basis '{pd.MASS_BASIS['motor + ESC + propeller + mount']}').

### 11. Requirements issued (R-PROP-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

The 26E's R-PROP-1..9 stand on the common pair.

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
