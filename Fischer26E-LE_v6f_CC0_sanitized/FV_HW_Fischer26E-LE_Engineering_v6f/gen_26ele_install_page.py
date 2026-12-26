#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_install.md from fischer26ele_install.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_install as install26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_install as ins

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_install.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ins.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    wot_rows = "\n".join(
        f"| {k} | {w['V']:.2f} | {w['rpm']:,.0f} | {w['I_bus']:.1f} | {w['I_q']:.1f} | {w['T']:.1f} | {w['roc_le']:.2f} |"
        for k, w in ins.WOT_LE.items())
    mount_rows = "\n".join(
        f"| {name} | {n(a, 2)} | {n(b, 2)} | {b - a:+.2f} |"
        for name, a, b in (
            ("one-blade-out rotating load × 1.5, N", ins.LOADS_26E["F_bo"], ins.LOADS_LE["F_bo"]),
            ("bending (inertia + gyro), Nm", ins.LOADS_26E["M_bend"], ins.LOADS_LE["M_bend"]),
            ("bolt MS, blade-out (governs)", install26e.BOLTS_BO["MS"], ins.BOLTS_BO_LE["MS"]),
            ("standoff MS, blade-out bending", ins.SIG_AL_TY / ins.FIT_FACTOR / install26e.STANDOFF[1] - 1, ins.MS_STANDOFF_LE),
            ("bulkhead face MS, blade-out", install26e.BH_STRESS_BO["MS"], ins.BH_STRESS_BO_LE["MS"]),
            ("mount frequency target, Hz", install26e.F_MOUNT_TARGET_HZ, ins.F_MOUNT_TARGET_LE),
            ("mount frequency MS (min of axial, rocking)", ins.MS_MOUNT_FREQ_26E, ins.MS_MOUNT_FREQ_LE)))
    esc_rows = "\n".join(
        f"| {c['label']} | {c['T_amb']:.1f} | {c['V_duct']:.2f} | {c['pt']['T_j'] - ins.T_REF_K:.1f} | {c['I_derate']:.0f} | "
        f"{c['I_pt']:.1f} | {c['T_j_pt']:.1f} | {'met' if not c['derate_needed'] else '**exceeds**'} |"
        for c in ins.ESC_CASES_LE)
    motor_rows = "\n".join(
        f"| {c['label']} | {c['T_amb']:.1f} | {c['I_bus']:.1f} | {c['rpm']:,.0f} | {c['pt']['V_cool']:.1f} | {c['pt']['T_bell']:.0f} | "
        f"{c['pt']['T_wind']:.0f} | {c['I_derate']:.0f} | {'met' if c['pt']['met'] else '**derate**'} |"
        for c in ins.MOTOR_CASES_LE)
    hot_rows = "\n".join(
        f"| {c['h']:,.0f} | {c['W_full']['T_amb']:.1f} | {c['W_full']['I_q']:.1f} | {c['th_full']['T_wind']:.1f} | {c['th_full']['T_j']:.1f} | "
        f"{c['governs']} | {c['I_q_lim']:.1f} | {c['frac']:.2%} | {c['roc_full']:.2f} | {c['roc_lim']:.2f} |"
        for c in ins.HOT_PROFILE_LE)
    keel_rows = "\n".join(
        f"| {name} | {n(a, 1)} | {n(b, 1)} | {b - a:+.1f} |"
        for name, a, b in (("forward crash on the module, N (ult)", ins.P_CRASH_MAIN_26E, ins.P_CRASH_MAIN_LE),
                           ("launch, pack inertia aft per launch, N (limit)", ins.P_LAUNCH_MAIN_26E, ins.P_LAUNCH_MAIN_LE),
                           ("shoe through the keel caps, N (ult)", ins.P_SHOE_26E, ins.P_SHOE_LE),
                           ("down on the module, N (ult)", ins.P_DOWN_MAIN_26E, ins.P_LAND_MAIN_LE)))
    keel_ms = "\n".join(
        f"| {name} | {a:+.3f} | {b:+.3f} |"
        for name, a, b in (("keel cap MS, down case", ins.MS_KEEL_DOWN_26E, ins.MS_KEEL_DOWN_LE),
                           ("keel cap MS, shoe (launch) case", ins.MS_KEEL_SHOE_26E, ins.MS_KEEL_SHOE_LE),
                           ("keel cap fatigue MS, shoe at limit", ins.MS_KEEL_FATIGUE_26E, ins.MS_KEEL_FATIGUE_LE),
                           ("floor face MS, down case", ins.MS_FLOOR_FACE_26E, ins.MS_FLOOR_FACE_LE),
                           ("pack-aft frame RF, launch", ins.RF_AFT_FRAME_26E, ins.RF_AFT_FRAME_LE)))
    module_rows = "\n".join(f"| {name} | {m:.3f} | {b} |" for name, m, b in ins.NOSE_MODULE_ROWS)
    tray_case_rows = "\n".join(
        f"| {k} | {c['N_ax']:.0f} | {c['M']:.1f} | {c['M_side']:.1f} | {ins.hanger_stress(ins.HANGER_T, c) / 1e6:.1f} | "
        f"{ins.SIG_AL_ALLOW / ins.hanger_stress(ins.HANGER_T, c) - 1:+.2f} |"
        for k, c in ins.TRAY_CASES.items())
    tray_rows = "\n".join(f"| {name} | {m:.3f} | {b} |" for name, m, b in ins.TRAY_STRUCT_ROWS)
    heat_rows = "\n".join(
        f"| {m} | {pd.cluster_power(m):.2f} | {ins.HEAT_TRAY_BY_MODE[m]:.1f} | {ins.HEAT_TRAY_PODS_BY_MODE[m]:.1f} |"
        for m in pd.EMCON)
    sdr_rows = "\n".join(
        f"| {lbl} | {P:.1f} | {T_in:.1f} | {V:.2f} | {c['T_s']:.1f} | {c['T_case']:.1f} | "
        f"{'met' if c['met'] else '**exceeds**'}{'' if permitted else ' (not permitted)'} |"
        for lbl, P, permitted, c, V, T_in in ins.SDR_CASES)
    bus_rows = "\n".join(
        f"| {name} | {f['V_bus']:.1f} | {f['I_A']:.2f} | {f['L_m']:.2f} | {f['awg']} | {f['drop_V']:.3f} | {f['rise_K']:.1f} | {f['mass_kg'] * 1000:.0f} |"
        for name, f in ins.NOSE_FEEDS.items())
    mass_rows = "\n".join(f"| `{row}` | {basis} | {a:.3f} | {b:.3f} | {d:+.3f} |" for row, basis, a, b, d in ins.MASS_DELTA_ROWS)
    delta_rows = "\n".join(f"| {name} | {n(a, 2)} | {n(b, 2)} | {b - a:+.2f} | {cause} |" for name, a, b, cause in ins.DELTA_ROWS)
    api_rows = "\n".join(f"| `{where}` | {binds} | {did} |" for where, binds, did in ins.PARENT_API_FINDINGS)
    up_rows = "\n".join(f"| `{sym}` | {was} | {now} |" for sym, was, now in ins.UPSTREAM_FINDINGS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in ins.REQUIREMENTS)
    c, c6 = ins.CLEAR_LE, ins.CLEAR_26E

    md = f"""<a id="fischer26ele-install"></a>
<!-- page: /chapters/fischer26ele-installation.html | slug: fischer26ele-installation -->

```yaml
id: "F.LE-INSTALL"
title: Fischer 26E-LE — Installation (the forward module, the SDR tray's cooling, the nose bus; the pusher and the pack re-checked)
cluster: FISCHER26
source: /chapters/fischer26ele-installation.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-INSTALL", "F.E-PD", "F.E-SD", "F.E-LAM", "F.E-PROP"]
related: ["F.7LE", "F.7A", "F.BLE", "F.E-ENV", "F.E-SYS"]
influences: ["F.LE-PD", "F.LE-SD", "F.7A"]
status: reference
trl: 2
```

## Fischer 26E-LE — Installation (the forward module, the SDR tray's cooling, the nose bus; the pusher and the pack re-checked)

*Source page:* `/chapters/fischer26ele-installation.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-INSTALL

*Summary:* The 26E's installation layer (`fischer26e_install.py`: pusher mount, ESC sink, motor thermal network, the 12S18P module, lam's keel, the HV bus) checked as common parts at the 26E-LE's load factors, rpm band, altitudes and currents; and the parts the EW fit adds, built: the forward pack module of four 12S strings in the former turret well, the tray that hangs it from the keel bulkhead, the SDR tray's cooling at +50 °C, and the nose bus to the tray converters, the pylons and the DOM. Every physics function is the parent's, called at the 26E-LE's state; where the parent binds a 26E constant the smallest wrapper is rebuilt from its helpers and recorded. Computed by `fischer26ele_install.py`; this page is generated from it.

> **KEY TAKEAWAY:** The common parts hold with margins at or above the 26E's: the peak rpm falls {ins.RPM_MAX_LE / ins.RPM_BAND_26E[1] - 1:+.1%} (a {n(pd.STATION_ALT, 0)} m top of climb instead of 3,700), so the blade-out case eases and the mount's bolt margin rises from {install26e.BOLTS_BO['MS']:+.2f} to {ins.BOLTS_BO_LE['MS']:+.2f}; the hot field is the same field, so the ESC junction ({ins.T_J_HOT_FIELD_LE:.0f} °C) and the winding ({ins.T_WIND_HOT_FIELD_LE:.0f} °C against {ins.T_WIND_LIMIT_C:.0f}) are the 26E's, and the same {ins.HOT_CLIMB_I_Q_LIMIT_A:.1f} A torque-current limit on the hot climb now costs **{ins.DT_DERATE_H * 60:.2f} min** of station instead of {(install26e.T_ONSTATION_HOT_FULL - install26e.T_ONSTATION_HOT_DERATED) * 60:.2f}. The forward module builds to **{n(ins.NOSE_MODULE_MASS, 3)} kg** ({ins.NOSE_MODULE_DELTA:+.3f} on layer 1's row: a small module carries more skin and a sense board per cell), fits the well only as **two layers of six rows** (one layer of twelve is {ins.PD_WELL_ROWS_L * 1000:.0f} mm against {ins.L_WELL * 1000:.0f} mm of frame pitch — an upstream finding against layer 1's well capacity), takes {ins.NOSE_SHARE_CLIMB:.1%} of the climb current through an AWG {ins.TIE_AWG} tie, and reproduces `pd.PACK['R_pack']` cells-only while the built pack shows the ESC {n(ins.R_TO_ESC_LE * 1000, 2)} mΩ. Its tray — two {ins.HANGER_B * 1000:.0f} × {ins.HANGER_H * 1000:.0f} × {ins.HANGER_T * 1000:.1f} mm aluminium hangers from the keel bulkhead, a sandwich floor, a {ins.N_DOUBLER_PLIES}-ply doubler — is **{n(ins.M_TRAY_STRUCT, 3)} kg against {n(ins.M_TRAY_ALLOW_L1, 3)} kg of allowance** in the mounting row: the one mass that changes the aircraft ({ins.MTOW_IF_ADOPTED - ins.MTOW:+.3f} kg if `mass` adopts everything as built). The SDR tray's sink closes on the ESC's extrusion at {n(ins.M_SDR_COOLING, 3)} kg (allocation {ins.SDR_ALLOC_KG:.2f}) for every permitted case with duct flow, but two findings go to `pay`: the **PA's heat cannot be sunk in the tray** — the EMCON-3 pulse through a {ins.R_CASE_SINK_K_W:.1f} K/W pad gives {ins.SURGE_DWELL_BOUND_S:.0f} s of dwell against F.7A's {ins.T_SURGE_S:.0f}, so the PA heat stays in the mast pods where F.7A puts it (dwell then {'> 600' if ins.SURGE_DWELL_S >= 600 else format(ins.SURGE_DWELL_S, '.0f')} s); and on the ground at +50 °C with no duct flow even the silent core sits at {ins.SDR_CASES[0][3]['T_case']:.0f} °C on the natural-convection floor, which is why TX-inhibit on the ground is a thermal interlock as well as an RF one. The main module's landing case is a third finding: layer 2's {sd.PACK_G_LAND:.0f} g pack allowable puts {ins.P_LAND_MAIN_LE:.0f} N on a keel lam sized at {ins.P_DOWN_MAIN_26E:.0f} N; it holds (cap MS {ins.MS_KEEL_DOWN_LE:+.2f}), and the load set should say so. TRL 2.

### 1. Common parts at the EW fit

Operating points on prop's chain at the 26E-LE's mass (WOT; the rate of climb on the EW fit's own polar, not prop's 26E one):

| Point | V m/s | rpm | I_bus A | I_q A | T N | RoC m/s |
|---|---:|---:|---:|---:|---:|---:|
{wot_rows}

Bounding bus current **{ins.I_MAX_LE:.1f} A** (26E {ins.I_MAX_26E:.1f}: its highest current was at 4,700 m), peak rpm {ins.RPM_MAX_LE:,.0f} (26E {ins.RPM_BAND_26E[1]:,.0f}), cruise {ins.RPM_CRUISE_LE:,.0f} rpm at thrust = {ins.D_CRUISE_LE:.1f} N. The frozen pusher mount at the new loads, by `install26e.bolt_check` / `bulkhead_stress` on loads rebuilt with the 26E-LE's n_ult {ins.N_ULT_LE:.3f} g, thrust, torque and rpm:

| Load / margin | 26E | 26E-LE | Δ |
|---|---:|---:|---:|
{mount_rows}

The rocking-mode frequency target is missed on both aircraft (the 26E's R-INSTALL-2 tap test stands). With no proud turret ball the propeller's ground clearance changes: at airbag contact the pod is held {sd.H_CONTACT_LE * 1000:.0f} mm up (26E {sd.H_CONTACT_26E * 1000:.0f}) and the unfolded tip clears by {c['clear_contact'] * 1000:+.0f} mm (26E {c6['clear_contact'] * 1000:+.0f}); at full stroke the belly touches and the unfolded tip is {-c['clear_bottomed'] * 1000:.0f} mm below it — R-INSTALL-1's fold-before-chute rule carries {(c6['clear_contact'] - c['clear_contact']) * 1000:.0f} mm less margin (R-install-LE-1).

### 2. Cooling at the 26E-LE's cases

The ESC sink is the 26E's ({install26e.HS_N_FIN} fins × {install26e.HS_FIN_H * 1000:.0f} mm), not re-sized; `heatsink_point`, `esc_derate_current` and `thermal_state` called at the 26E-LE's cases (T_j bound at {ins.I_MAX_LE:.0f} A; I_pt / T_j pt the case's own WOT point; limit {ins.T_J_LIMIT:.0f} °C):

| ESC case | T_amb °C | V_duct m/s | T_j bound | I_ok A | I_pt A | T_j pt | own point |
|---|---:|---:|---:|---:|---:|---:|---|
{esc_rows}

| Motor case | T_amb °C | I_q A | rpm | V_cool m/s | T_bell | T_wind | I_ok A | |
|---|---:|---:|---:|---:|---:|---:|---:|---|
{motor_rows}

The hot-field climb, {n(ins.FIELD, 0)} m ISA+{ins.DT_HOT:.0f} to {n(ins.FIELD + pd.H_AGL_STATION, 0)} m, on prop's WOT points at the 26E-LE's mass, prop's losses and the parent's heat path:

| h m | T_amb | I_q A | T_wind | T_j | governs | I_q limit A | P_shaft kept | RoC full | RoC limited |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
{hot_rows}

The winding governs at {ins.HOT_CLIMB_I_Q_LIMIT_A:.1f} A of {ins.prop.I_MAX:.1f} (the 26E's {install26e.HOT_CLIMB_I_Q_LIMIT_A:.1f}). On layer 1's own bookkeeping (`pd.climb_energy` re-run step for step with the kept fraction — layer 1 has no derate hook, a PARENT-API finding) the hot day holds {n(ins.T_ONSTATION_HOT_FULL, 3)} h at full rating and {n(ins.T_ONSTATION_HOT_DERATED, 3)} h derated: **{ins.DT_DERATE_H * 60:.2f} min** (R-install-LE-2). The pack's self-heating at the climb current, for `env`: {ins.P_PACK_HEAT_CLIMB_W:.1f} W (main {ins.P_MAIN_HEAT_CLIMB_W:.1f}, nose {ins.P_NOSE_HEAT_CLIMB_W:.1f}); over the {ins.T_CLIMB_LE_S / 60:.1f} min climb from a {ins.T_POD_HOT_C:.1f} °C soak the main module reaches {ins.T_MAIN_HOT_CLIMB_C:.1f} °C adiabatic (26E {install26e.T_PACK_HOT_CLIMB_C:.1f}), the nose {ins.T_NOSE_HOT_CLIMB_C:.1f}, against the cell's {ins.T_CELL_MAX_C:.0f}.

### 3. The main module and lam's keel at layer 2's load set

| Load | 26E | 26E-LE | Δ N |
|---|---:|---:|---:|
{keel_rows}

| Margin | 26E | 26E-LE |
|---|---:|---:|
{keel_ms}

The crash load is the same module's; the shoe and launch loads move {ins.P_SHOE_LE / ins.P_SHOE_26E - 1:+.2%}. The down case is the finding: layer 2 strokes the airbag to {sd.PACK_G_LAND:.0f} g on the pack, {ins.N_LAND_ULT_LE:.2f} g ultimate ({ins.P_LAND_MAIN_LE:.0f} N) against lam's {ins.N_DOWN_LAM_26E:.2f} g ({ins.P_DOWN_MAIN_26E:.0f} N); the keel cap (sized by the shoe case) and the floor hold it, and `lam.PACK_LOADS` should carry it on the 26E-LE (R-install-LE-3).

### 4. The forward module

{ins.P_NOSE} × 12S strings, {ins.N_NOSE_CELLS} cells at the 26E's {ins.PITCH * 1000:.1f} mm pitch and {ins.WALL * 1000:.0f} mm wall allowance. One layer of {ins.PACK_S} rows is {ins.NOSE_1['L_wall'] * 1000:.0f} mm with walls against the well's {ins.L_WELL * 1000:.0f} mm frame pitch (loft's turret frames, cited through lam) — **it does not fit**; two layers of {ins.NOSE_2['rows']} rows ({ins.NOSE['L'] * 1000:.0f} × {ins.NOSE['W'] * 1000:.0f} × {ins.NOSE['H'] * 1000:.0f} mm) do, and are adopted (R-install-LE-6). Layer 1's NOSE_P_MAX_VOLUME (8 strings as 12 rows in one layer) is therefore a two-layer question for `loft` — an upstream finding; the 4 adopted strings fit either way.

| Row | kg | basis |
|---|---:|---|
{module_rows}
| **forward module** | **{ins.NOSE_MODULE_MASS:.3f}** | cell fraction {ins.NOSE_CELL_FRAC_BUILT:.4f}; layer 1's row {ins.NOSE_MODULE_L1:.3f} ({ins.NOSE_MODULE_DELTA:+.3f}) |

Electrically the nose branch is {ins.R_CELLS_NOSE * 1000:.1f} mΩ of cells plus {ins.R_IC_NOSE * 1000:.2f} mΩ of interconnect (nickel {ins.IC_NOSE['ni_t'] * 1000:.2f} mm, copper {ins.IC_NOSE['cu_t'] * 1000:.1f} mm, the parent's {install26e.INTERCONNECT_FRAC:.0%} rule met) and an AWG {ins.TIE_AWG} tie of {ins.L_TIE_ONE_WAY:.2f} m to the main module's forward face, behind a {ins.FUSE_NOSE_A:.0f} A string fuse. At the climb current the nose takes **{ins.NOSE_SHARE_CLIMB:.1%}** against {ins.P_NOSE / pd.P_TOTAL:.1%} of the cells ({ins.I_CELL_NOSE_CLIMB:.2f} A per cell against the main's {ins.I_CELL_MAIN_CLIMB:.2f}; a rate imbalance, not an energy loss, on a common bus). `pd.PACK['R_pack']` ({pd.PACK['R_pack'] * 1000:.2f} mΩ) is cells-only and is reproduced; as built the pack is {ins.R_PACK_TOTAL_LE * 1000:.2f} mΩ at the connector and the ESC sees {ins.R_TO_ESC_LE * 1000:.2f} mΩ, sag {ins.V_SAG_CLIMB_LE:.2f} V at {ins.I_MAX_LE:.0f} A (26E {install26e.V_SAG_CLIMB:.2f}).

### 5. The forward tray (R-SD-LE-5 / -6)

Two {ins.HANGER_B * 1000:.0f} × {ins.HANGER_H * 1000:.0f} mm 6061-T6 rectangular-tube hangers, {ins.L_HANGER * 1000:.0f} mm long, cantilevered from the keel bulkhead at x {ins.X_BH:.3f} m; a {ins.FLOOR[0]}+{ins.FLOOR[0]} twill / {ins.FLOOR[1] * 1000:.0f} mm PMI floor; two M5 per hanger into a {ins.N_DOUBLER_PLIES}-ply doubler on lam's turret-aft frame. Layer 2's ultimate set, per hanger:

| Case | N axial | M Nm | M side | σ MPa | MS |
|---|---:|---:|---:|---:|---:|
{tray_case_rows}

Wall {ins.HANGER_T * 1000:.1f} mm (the thinnest that closes); governing '{ins.HANGER_GOV}' at {ins.SIG_HANGER_ULT / 1e6:.1f} MPa against {ins.SIG_AL_ALLOW / 1e6:.0f}; first mode {ins.F_TRAY_HZ:.0f} Hz. Launch fatigue: {ins.SIG_HANGER_FATIGUE / 1e6:.1f} MPa per cycle against {ins.AL_FATIGUE_FRAC * ins.SIG_AL_TY / 1e6:.0f} MPa over {ins.N_LAUNCH_CYCLES:,.0f} cycles, MS {ins.MS_HANGER_FATIGUE:+.1f} (R-install-LE-5). Bolts MS {ins.MS_BOLT_TRAY:+.2f}; doubler bearing MS {ins.MS_BRG_DOUBLED:+.2f} (the bare {lam_frame_plies} frame would see {ins.BRG_FRAME_ALONE / 1e6:.0f} MPa); floor face MS {ins.MS_FLOOR_FACE:+.2f}.

| Tray structure | kg | basis |
|---|---:|---|
{tray_rows}
| **tray structure** | **{ins.M_TRAY_STRUCT:.3f}** | layer 1's allowance {ins.M_TRAY_ALLOW_L1:.3f} ({ins.TRAY_STRUCT_DELTA_L1:+.3f}) |

### 6. The SDR tray's cooling

Heat per EMCON mode: P_CORE_W + converter loss at {ins.ETA_DCDC:.0%} on the cluster draw + the PA dissipation at the wall-to-RF efficiency read back from `pd.cluster_power` ({ins.ETA_PA:.2f}), with the PA heat placed in the tray as a bound or in the mast pods as F.7A has it:

| Mode | cluster W (pd.EMCON) | tray W, PA in tray | tray W, PA in pods |
|---|---:|---:|---:|
{heat_rows}

Sink: the ESC's {install26e.HS_L * 1000:.0f} mm extrusion on the {ins.HS_W_SDR * 1000:.0f} mm footprint, **{ins.SDR_N_FIN} fins × {ins.SDR_FIN_H * 1000:.0f} mm**, {ins.M_SDR_SINK * 1000:.0f} g + duct {ins.M_SDR_DUCT * 1000:.0f} g = {ins.M_SDR_COOLING:.3f} kg against the {ins.SDR_ALLOC_KG:.2f} kg allocation ({ins.SDR_COOLING_DELTA:+.3f}); case = sink + P × {ins.R_CASE_SINK_K_W:.1f} K/W, limit {ins.T_CASE_LIMIT_C:.0f} °C (both ASSUMED):

| Case | W | T_in °C | V_duct m/s | T_sink | T_case | |
|---|---:|---:|---:|---:|---:|---|
{sdr_rows}

**T_SINK_TRAY_C = {ins.T_SINK_TRAY_C:.1f} °C** (the hottest permitted steady case, the ground silent soak on the natural-convection floor; hot station EMCON-2 {ins.T_SINK_TRAY_STATION_C:.1f}). **SURGE_DWELL_S = {'> 600' if ins.SURGE_DWELL_S >= 600 else format(ins.SURGE_DWELL_S, '.0f')} s** with the PA heat in the pods; with the PA heat in the tray the {ins.HEAT_TRAY_SURGE_PULSE_W:.0f} W pulse through the pad is {ins.HEAT_TRAY_SURGE_PULSE_W * ins.R_CASE_SINK_K_W:.0f} K of case rise before the sink moves and the dwell is {ins.SURGE_DWELL_BOUND_S:.0f} s (the pad would have to be ≤ {ins.R_CASE_SINK_MAX_BOUND_K_W:.3f} K/W): the PA's heat stays in the pods, `pay`/`env`'s. On the ground EMCON-2 would put the case at {ins.T_CASE_GROUND_TX_C:.0f} °C (R-install-LE-8: TX inhibit is also thermal).

### 7. The nose bus

| Feed | V | I peak A | L m | AWG | drop V | rise K | g |
|---|---:|---:|---:|---:|---:|---:|---:|
{bus_rows}

Nose bus {ins.M_NOSE_BUS:.3f} kg + tie {ins.M_TIE * 1000:.0f} g = {(ins.M_NOSE_BUS + ins.M_TIE) / ins.M_HARNESS_DELTA_L1:.0%} of layer 1's {ins.M_HARNESS_DELTA_L1:.2f} kg harness delta before any coax or CAN (`pay`/`sys` build those). `NOSE_BUS_GAUGE` carries each feed's gauge, current, drop and mass.

### 8. The layer-1 rows this module replaces or draws on

| `pd.MASS_ITEMS` row | `pd.MASS_BASIS` | layer 1 kg | built kg | Δ kg |
|---|---|---:|---:|---:|
{mass_rows}

If `mass` adopted every group as built: MTOW {ins.MTOW:.3f} → {ins.MTOW_IF_ADOPTED:.3f} kg ({ins.MTOW_IF_ADOPTED - ins.MTOW:+.3f}). Not adopted here.

### 9. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### Parent-API findings

| Parent function | binds | what this module did |
|---|---|---|
{api_rows}

### Upstream findings (layers 0–2, not edited)

| Symbol | as published | finding |
|---|---|---|
{up_rows}

### 10. Requirements issued (R-install-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

### Listing

```
{listing}```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT} ({len(md):,} chars)")


lam_frame_plies = f"{ins.lam26e.FRAME_PLIES}-ply"

if __name__ == "__main__":
    main()
