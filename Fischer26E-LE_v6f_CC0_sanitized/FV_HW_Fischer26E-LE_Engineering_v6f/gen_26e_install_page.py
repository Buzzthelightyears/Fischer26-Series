#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_install.md from fischer26e_install.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
with contextlib.redirect_stdout(io.StringIO()):
    import fischer26e_install as ins

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_install.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ins.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    bh, L, B, Bb, S, c = ins.BULKHEAD, ins.LOADS, ins.BOLTS, ins.BOLTS_BO, ins.STANDOFF, ins.CLEAR
    esc_rows = "\n".join(
        f"| {e['label']} | {e['T_amb']:.1f} | {e['V_duct']:.2f} | {e['pt']['h']:.1f} | {e['pt']['T_out']-e['pt']['T_in']:.1f} | "
        f"**{e['pt']['T_j']-ins.T_REF_K:.0f}** | {'met' if e['met'] else 'FAILED'} | {e['I_derate']:.0f} | "
        + (f"{e['I_pt']:.1f} | {e['T_j_pt']:.1f} |" if e['I_pt'] is not None else "— | — |")
        for e in ins.ESC_CASES)
    def prop_col(m):
        return "—" if m["T_wind_prop"] is None else f"{m['T_wind_prop']:.0f}"
    mot_rows = "\n".join(
        f"| {m['label']} | {m['T_amb']:.1f} | {m['I_bus']:.0f} | {m['rpm']:,.0f} | {m['pt']['V_cool']:.1f} | {m['pt']['P']:.0f} | "
        f"**{m['pt']['T_wind']:.0f}** | {prop_col(m)} | "
        f"{'met' if m['pt']['met'] else 'FAILED'} | {m['I_derate']:.0f} |"
        for m in ins.MOTOR_CASES)
    pack_rows = "\n".join(f"| {name} | {m:.3f} | {b} |" for name, m, b in ins.PACK_MODULE_ROWS)
    struct_rows = "\n".join(f"| {name} | {m*1000:.0f} | {b} |" for name, m, b in ins.PACK_STRUCT_ROWS)
    bus_rows = "\n".join(
        f"| {r['awg']} | {r['A']*1e6:.2f} | {r['dT']:.1f} | {r['drop']:.3f} | {r['mass']*1000:.0f} | {'met' if r['met'] else 'FAILED'} |"
        for r in ins.BUS_TABLE)
    swap_rows = "\n".join(f"| {s_} | {t:.0f} |" for s_, t in ins.SWAP_STEPS)
    items_rows = "\n".join(
        f"| {grp.replace('_', ' ')} | {name} | {m:.3f} | {x:.3f} | {b} |"
        for grp in ("motor_group", "pack_group", "bus_group") for name, m, x, b in ins.ITEMS[grp])
    req_rows = "\n".join(f"- {r}" for r in ins.REQUIREMENTS)
    esc_w = ins.ESC_WORST
    hs_drawn = ins.heatsink_point(ins.esc_loss_pkg(ins.I_MAX_A), ins._T_DESIGN_K, ins._RHO_DESIGN, ins._V_DUCT_DESIGN,
                                  ins.HS_N_FIN_DRAWN, ins.HS_FIN_H_DRAWN)
    prop_note = ("`fischer26e_prop.py` was found: its propeller, rpm band, thrust, torque, bus currents and its motor and ESC "
                 "LOSS models are used (A-46: prop owns the losses, this module the heat path)." if ins.HAVE_PROP else
                 "`fischer26e_prop.py` was not found: layer 1's motor model and PROP_D are used.")
    derate_txt = ("no flight case's own operating point needs an ESC derate on the sized sink" if not ins.ESC_DERATE_CASES
                  else "its own operating point needs an ESC derate at " + "; ".join(ins.ESC_DERATE_CASES))
    if ins.HAVE_PROP:
        motor_txt = ((f"the hot-field climb needs a torque-current limit of **{ins.HOT_CLIMB_I_Q_LIMIT_A:.1f} A** of the "
                      f"{ins.I_MOT_MAX_A:.1f} A rating ({ins.HOT_CLIMB['governs']} governs; RoC at the field "
                      f"{ins.HOT_CLIMB_ROC_FULL:.2f} → {ins.HOT_CLIMB_ROC_LIMITED:.2f} m/s)" if ins.HOT_DERATE_NEEDED
                      else "the rating holds both limits over the whole hot climb")
                     + f"; on layer 1's bookkeeping the hot day then holds **{ins.T_ONSTATION_HOT_DERATED:.3f} h** "
                       f"({ins.T_ONSTATION_HOT_FULL - ins.T_ONSTATION_HOT_DERATED:.4f} h for the limit), "
                       f"{'meeting' if ins.HOT_REQ_MET else '**missing**'} the {pd.T_ONSTATION_REQ:.1f} h requirement by "
                       f"{ins.T_ONSTATION_HOT_DERATED - pd.T_ONSTATION_REQ:+.3f} h — the +{pd.DT_HOT:.0f} K day alone costs "
                       f"{ins.T_ONSTATION_ISA_L1 - ins.T_ONSTATION_HOT_FULL:.3f} h against the ISA {ins.T_ONSTATION_ISA_L1:.3f} h")
    else:
        motor_txt = "prop is absent, so the hot climb is not solved in this run"
    hs_fail = hs_drawn['T_j'] - ins.T_REF_K > ins.T_J_LIMIT
    hs_txt = ((f"**the ESC heatsink as first drawn does not work**: {ins.HS_N_FIN_DRAWN} fins of {ins.HS_FIN_H_DRAWN*1000:.0f} mm put "
               f"the junction at {hs_drawn['T_j']-ins.T_REF_K:.0f} °C on the hot-field climb against a {ins.T_J_LIMIT:.0f} °C policy limit"
               if hs_fail else
               f"the ESC heatsink as first drawn holds the junction at {hs_drawn['T_j']-ins.T_REF_K:.0f} °C on the hot-field climb")
              + f"; re-sized on prop's ESC loss ({n(ins.P_ESC_CLIMB_W,1)} W, {ins.P_ESC_CLIMB_W/ins.P_ESC_L1_W-1:+.0%} on rev 2's flat-η "
                f"figure) the sink ({ins.HS_N_FIN} fins × {ins.HS_FIN_H*1000:.0f} mm on a {ins.HS_W_SINK*1000:.0f} mm base, "
                f"{n(ins.M_HEATSINK*1000,0)} g) "
              + ("holds" if ins.ESC_CASES[1]['met'] else "does NOT hold")
              + f" {ins.ESC_CASES[1]['pt']['T_j']-ins.T_REF_K:.0f} °C there at the {ins.I_MAX_A:.0f} A climb current, and {derate_txt}")
    bo_governs = Bb["R"] > B["R"]
    mount_txt = (f"the mount is sized by a blade, not by flight loads: one blade departing at {n(ins.RPM_BAND[1],0)} rpm is "
                 f"{n(ins.SF_ULT*ins.F_BLADE_OUT_N,0)} N rotating, {n(ins.SF_ULT*ins.F_BLADE_OUT_N/L['F_vert'],0)}× the "
                 f"{n(ins.N_ULT,2)} g vertical case" if bo_governs else
                 "the flight loads, not the blade-out case, govern the bolts")
    fold_txt = (f"the unfolded {ins.PROP_D_IN_INST:.0f} in propeller sits **{-c['clear_bottomed']*1000:.0f} mm below the turret** at "
                f"full airbag stroke, so the recovery sequence must fold it first (R-INSTALL-1)" if c['clear_bottomed'] < 0 else
                f"the unfolded {ins.PROP_D_IN_INST:.0f} in propeller clears the ground at full airbag stroke")
    conv_rows = "\n".join(f"| {name} | {mine:.4f} | {ref:.4f} | {mine/ref-1:+.1%} | "
                           f"{'inside' if abs(mine/ref-1) <= ins.CONV_TOL else '**outside**'} | `pd.{sym}` |"
                           for name, mine, ref, sym in ins.CONVERGENCE)
    ic = ins.INTERCONNECT
    bus_verdict = (f"Adopted **AWG {ins.BUS_AWG}**" if ins.BUS_CLOSED else
                   f"**FAILED**: no candidate meets both rules; the heaviest, AWG {ins.BUS_AWG}, is shown")

    md = f"""<a id="fischer26e-install"></a>
<!-- page: /chapters/fischer26e-installation.html | slug: fischer26e-installation -->

```yaml
id: "F.E-INSTALL"
title: Fischer 26E — Powertrain and Pack Installation
cluster: FISCHER26
source: /chapters/fischer26e-installation.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.1"]
related: ["F.E-PROP", "F.M-SD", "F.B"]
influences: ["F.E-ENV", "F.E-SYS", "F.E-MASS", "F.E-REC"]
status: reference
trl: 2
```

## Fischer 26E — Powertrain and Pack Installation

*Source page:* `/chapters/fischer26e-installation.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-INSTALL

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The pusher installation at the motor bulkhead, the ESC in its ram duct, the outrunner in the pod's wake, the pack's hot-day self-heating, the {ins.PACK['S']}S{ins.PACK['P']}P block with its interconnect and crash keel, the catapult-shoe path, the tool-free pack swap and the high-current bus — for the 26E ISR mapper. Re-baselined on the {pd.MTOW:.1f} kg aircraft and the R-PD-MOTOR motor. Computed by `fischer26e_install.py`; this page is generated from it. {prop_note}

> **KEY TAKEAWAY:** On the re-baselined aircraft the motor group is **{n(ins.MOTOR_GROUP_MASS,3)} kg** — the R-PD-MOTOR motor {n(ins.MOTOR_MASS,3)} kg, the {ins.PROP_D_IN_INST:.0f} in prop, a {n(ins.M_MOUNT_TOTAL,3)} kg mount and a {n((ins.M_HEATSINK + ins.M_DUCT)*1000,0)} g ESC sink and duct — against layer 1's {n(ins.MOTOR_GROUP_L1,3)} kg row ({ins.MOTOR_GROUP_DELTA:+.3f}), and the exported `MOTOR_GROUP_MASS` is now exactly its `ITEMS` sum (A-7). The {ins.PACK['S']}S{ins.PACK['P']}P module builds to **{n(ins.PACK_MODULE_MASS,3)} kg** (cell fraction {ins.PACK_CELL_FRAC_BUILT:.3f} against layer 1's {pd.PACK_CELL_FRAC:.3f}): each {ins.PACK['P']}P group is a {ins.GROUP_COLS} × {ins.GROUP_ROWS} rectangle, and the {ins.INTERCONNECT_FRAC:.0%} resistance rule needs {ic['ni_t']*1000:.2f} mm nickel, {n(ins.M_INTERCONNECT,3)} kg of interconnect. The bus from the pack (forward, R-PD-CG) to the ESC is {n(ins.L_BUS_ONE_WAY,2)} m per conductor: AWG {ins.BUS_AWG}, **{n(ins.M_BUS,3)} kg**, {ins.M_BUS/pd.HARNESS_MASS:.0%} of layer 1's whole harness row. Thermally, {hs_txt}; on this module's motor model {motor_txt}. Structurally, {mount_txt}; {fold_txt}; the pack's crash retention ({n(ins.P_CRASH_ULT_N/1000,2)} kN) is now `lam`'s keel and frames on one load set, and this module's mounting row is lam's keel ({n(ins.M_KEEL*1000,0)} g, imported) plus {n(ins.M_PACK_HARDWARE*1000,0)} g of hardware. None of these deltas is adopted here — `mass` composes them.

### 1. The pusher installation

Motor {n(ins.MOTOR_MASS,2)} kg on four {S[0]*1000:.0f} mm 6061-T6 standoffs behind a {ins.D_BULKHEAD*1000:.0f} mm sandwich bulkhead at x {ins.X_BULKHEAD:.2f} m; propeller {ins.PROP_D_IN_INST:.0f} in from {ins.PROP_SOURCE}, plane at x {ins.X_PROP_PLANE:.3f} m. Rotating-group inertia {n(ins.prop_inertia()[0]*1e3,2)} g m²; gyroscopic moment {n(ins.gyro_moment(ins.RPM_CLIMB, ins.Q_PITCH_RATE),2)} Nm at a stated {ins.Q_PITCH_RATE:.1f} rad/s pitch rate (`dyn` owns the rate).

| Load at the bolt pattern (ultimate) | value |
|---|---:|
| vertical, {n(ins.N_ULT,2)} g on {n(ins.M_HUNG,3)} kg | {n(L['F_vert'],0)} N |
| axial (thrust ×{ins.SF_ULT} or {n(ins.N_CRASH_FWD_ULT,1)} g crash, not simultaneous) | {n(L['F_axial'],0)} N |
| bending, inertia + gyro | {n(L['M_bend'],2)} Nm |
| torque ×{ins.SF_ULT} | {n(L['Q_ult'],2)} Nm |
| **one blade out at {n(ins.RPM_BAND[1],0)} rpm, ×{ins.SF_ULT}** | **{n(L['F_bo'],0)} N, {n(L['M_bo'],1)} Nm** |

| Check | result | margin |
|---|---|---:|
| 4 × M5 A4-70, flight case | interaction {B['R']:.3f} | {B['MS']:+.2f} |
| 4 × M5 A4-70, blade-out | interaction {Bb['R']:.3f} | {Bb['MS']:+.2f} |
| standoffs, blade-out bending | {S[1]/1e6:.0f} MPa vs {ins.SIG_AL_TY/ins.FIT_FACTOR/1e6:.0f} | {ins.SIG_AL_TY/ins.FIT_FACTOR/S[1]-1:+.2f} |
| bulkhead face, blade-out | {ins.BH_STRESS_BO['sig_face']/1e6:.1f} MPa vs {ins.SIG_QI/1e6:.0f} | {ins.BH_STRESS_BO['MS']:+.1f} |
| mount axial / rocking mode | {bh['f_ax']:.0f} / {bh['f_rock']:.0f} Hz vs {ins.F_MOUNT_TARGET_HZ:.0f} | {'met' if min(bh['f_ax'], bh['f_rock']) >= ins.F_MOUNT_TARGET_HZ else 'FAILED'} |

Mount total {n(ins.M_MOUNT_TOTAL,3)} kg against layer 1's {pd.MOTOR_MOUNT_MASS:.3f} kg ({ins.M_MOUNT_TOTAL-pd.MOTOR_MOUNT_MASS:+.3f}); motor group (ESC sink and duct included) {n(ins.MOTOR_GROUP_MASS,3)} kg against the {n(ins.MOTOR_GROUP_L1,3)} kg row. Tip-to-boom clearance {c['boom_clear']*1000:.0f} mm; at airbag contact the unfolded tip is {c['clear_contact']*1000:+.0f} mm from the ground, at full stroke {c['clear_bottomed']*1000:+.0f} mm from it and the folded prop ({ins.R_STOWED*1000:.0f} mm stowed radius) clears by {c['clear_bottomed_folded']*1000:.0f} mm.

### 2. Cooling

**ESC.** One loss model for the package (A-46): {ins.ESC_LOSS_SOURCE}. At the bounding {ins.I_MAX_A:.0f} A (the highest WOT bus current anywhere) at the hot field it is {n(ins.P_ESC_CLIMB_W,1)} W, against rev 2's {n(ins.P_ESC_L1_W,1)} W on layer 1's flat η {pd.ETA_ESC:.2f}. Plate-fin sink in a ram duct at {ins.DUCT_V_RATIO:.2f}× free stream; laminar plate Nusselt (Incropera 7.30), straight-fin efficiency, uniform-wall exchanger. Re-sized on it: **{ins.HS_N_FIN} fins × {ins.HS_FIN_H*1000:.0f} mm on a {ins.HS_L*1000:.0f} × {ins.HS_W_SINK*1000:.0f} mm base, {n(ins.M_HEATSINK*1000,0)} g** ({'widened past' if ins.HS_WIDENED else 'on'} the {ins.HS_W*1000:.0f} mm ESC footprint), then re-run at the bounding current and at each case's own operating point:

| Case | T_amb °C | V_duct m/s | h W/m²K | air rise K | T_j °C | | I allowed A | I at the point A | T_j at the point °C |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
{esc_rows}

From a +{pd.T_AMB_MAX:.0f} °C soak on the rail the junction reaches {ins.T_J_LIMIT:.0f} °C after {n(ins.ESC_STATIC_DWELL_S,0)} s at full power against a {ins.T_RUNUP_S:.0f} s run-up.

**Motor — the package's one winding model (A-46).** prop's losses ({ins.MOTOR_SOURCE}; Rm {ins.MOTOR_RM_20*1000:.1f} mΩ at 20 °C) with the copper at this network's temperature on the motor's torque current, a {ins.MOTOR_L*1000:.1f} mm bell (the U11's length scaled with torque); convection on the {ins.MOTOR_D*1000:.0f} mm bell from the axial plate correlation in the pod's near wake ({ins.WAKE_VELOCITY_FRAC:.0%} of free stream, stated) plus the disc inflow, combined with the rotating-cylinder correlation (Kays & Bjorklund); winding-to-bell **{ins.R_INT_MOTOR:.3f} K/W anchored on the motor's rating** (the {ins.I_MOT_MAX_A:.1f} A continuous rating = {ins.T_WIND_RATED_C:.0f} °C at {ins.T_AMB_RATED_C:.0f} °C on the bench, prop's anchor statement) instead of rev 2's assumed {ins.R_INT_MOTOR_RV2:.2f}. Each case on prop's WOT equilibrium at that case. Limit {ins.T_WIND_LIMIT_C:.0f} °C.

| Case | T_amb °C | I_motor A | rpm | V_cool m/s | loss W | T_wind °C | prop's copper for its losses | | I allowed A |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
{mot_rows}

prop's column is no longer a second thermal model: it is the copper temperature prop evaluates its own equilibria at (up to {n(ins.T_WIND_MODEL_SPREAD_K,0)} K from this model; prop ignores the pod wake). The verdict is this module's; R-INSTALL-6 measures it. On a +{pd.T_AMB_MAX:.0f} °C rail the winding reaches its limit {n(ins.MOTOR_STATIC_DWELL_S,0)} s after a soak ({ins.C_WIND_J_K:.0f} J/K node, assumed).

**The hot-field climb.** Solved on prop's WOT points every {ins.H_CLIMB_STEP_TH:.0f} m from {pd.FIELD_ELEV_DESIGN:,.0f} m at ISA{pd.DT_HOT:+.0f} to station: {motor_txt}.

**Pack.** {n(ins.P_PACK_HEAT_CLIMB_W,1)} W at the climb current ({n(ins.I_MAX_A/ins.PACK['P'],2)} A per cell) and {n(ins.P_PACK_HEAT_CRUISE_W,1)} W at cruise on {n(ins.R_PACK_TOTAL*1000,2)} mΩ; heat capacity {n(ins.C_PACK_J_K/1000,1)} kJ/K; the climb adds {n(ins.P_PACK_HEAT_CLIMB_W*pd.MISSION['t_climb']/ins.C_PACK_J_K,1)} K adiabatic, so a +{pd.T_AMB_MAX:.0f} °C field puts the pack at {n(ins.T_PACK_HOT_CLIMB_C,1)} °C at the top of the climb against a {ins.T_CELL_MAX_C:.0f} °C cell limit that is itself unpublished. Convective path UA {n(ins.UA_PACK,3)} W/K — **`env`'s adopted value** (foam plus the enclosure's film), cited here as a snapshot because `env` imports this module; this module's rev-2 foam-only {n(ins.UA_FOAM_ONLY_SUPERSEDED,3)} W/K is superseded (A-52). `env` owns the thickness, the conductance and the heater.

### 3. The pack as a structure

{ins.PACK['S']}S{ins.PACK['P']}P = {ins.PACK['n']} cells in {ins.COLS} × {ins.ROWS_PER_LAYER} × {ins.N_LAYERS} layers, {ins.BLOCK_L*1000:.0f} × {ins.BLOCK_W*1000:.0f} × {ins.BLOCK_H*1000:.0f} mm, each {ins.PACK['P']}P group {ins.GROUP_COLS} × {ins.GROUP_ROWS}{'' if ins.TILING_CLOSED else ' (NO exact tiling — FAILED)'}. Nickel collectors ({ic['ni_t']*1000:.2f} mm) and copper bridges ({ins.INTERCONNECT['cu_t']*1000:.1f} mm) sized to a stated rule — interconnect ≤ {ins.INTERCONNECT_FRAC:.0%} of the cell resistance — give {n(ins.R_INTERCONNECT*1000,2)} mΩ; the ESC sees {n(ins.R_TO_ESC*1000,2)} mΩ and {n(ins.V_SAG_CLIMB,2)} V of sag at {ins.I_MAX_A:.0f} A.

| Module row | kg | basis |
|---|---:|---|
{pack_rows}
| **module** | **{ins.PACK_MODULE_MASS:.3f}** | cell fraction {ins.PACK_CELL_FRAC_BUILT:.3f}; layer 1 {pd.PACK_MASS:.3f} at {pd.PACK_CELL_FRAC:.3f} |

**Retention (A-8/A-9).** One owner per part on one load set: `lam` lays the keel, its floor and the two retention frames on `loft`'s stations, sized on the {n(ins.P_CRASH_ULT_N,0)} N USAR.561 forward crash, the down case and the {n(ins.P_SHOE_ULT_N,0)} N catapult shoe at the corner-peak rail load factor. This module imports the keel ({n(ins.M_KEEL*1000,0)} g; {ins.KEEL_SOURCE}) and carries only the hardware — rails, straps, latches, **{n(ins.M_PACK_HARDWARE*1000,0)} g** (`M_PACK_HARDWARE`). The mounting row it publishes, `PACK_STRUCT_MASS`, is keel plus hardware; the retention frames ({n(ins.M_RETENTION_FRAMES_LAM*1000,0)} g) are inside `lam.M_POD_LAM` and never in this row.

| Pack mounting row | g | basis |
|---|---:|---|
{struct_rows}
| **total** | **{ins.PACK_STRUCT_MASS*1000:.0f}** | layer 1 row {ins.PACK_STRUCT_L1*1000:.0f} g ({ins.PACK_STRUCT_DELTA*1000:+.0f}) |

Swap through a starboard hatch ({ins.HATCH_L*1000:.0f} × {ins.HATCH_H*1000:.0f} mm, {ins.HATCH_ARC_FRAC:.0%} of the pod circumference — R-INSTALL-9) with an XT90-S class connector ({ins.CONNECTOR_RATING_A:.0f} A, {ins.R_CONNECTOR*1000:.1f} mΩ, {n(ins.E_SPARK_J,1)} J pre-charge):

| Step | s |
|---|---:|
{swap_rows}
| **total (every step assumed)** | **{ins.T_SWAP_S:.0f}** vs {ins.T_SWAP_REQ_S:.0f} required |

### 4. High-current bus

{n(ins.L_BUS_ROUND_TRIP,2)} m round trip from the pack's aft face to the ESC. Rules: ≤ {ins.DT_WIRE_MAX:.0f} K rise at {ins.I_MAX_A:.0f} A in still pod air at {ins.T_POD_HOT_K-ins.T_REF_K:.1f} °C (Morgan natural convection + radiation), ≤ {ins.V_DROP_FRAC:.1%} drop.

| AWG | mm² | rise K | drop V | g | |
|---|---:|---:|---:|---:|---|
{bus_rows}

{bus_verdict}: {n(ins.V_DROP_BUS,3)} V drop, {n(ins.P_BUS_LOSS_CLIMB_W,1)} W at climb; the rule that stops the next-lighter gauge is the {ins.BUS_GOVERNS} rule. Avionics feed AWG {ins.AVIONICS_AWG} for {n(ins.I_HOTEL_PEAK_A,1)} A. Bus and feed together are {n(ins.BUS_GROUP_MASS,3)} kg of the {pd.HARNESS_MASS:.2f} kg harness row.

### 5. Installation items for `mass`

| group | item | kg | x m | basis |
|---|---|---:|---:|---|
{items_rows}

Motor group {n(ins.MOTOR_GROUP_MASS,3)} kg ({ins.MOTOR_GROUP_DELTA:+.3f} against the layer-1 row); pack group {n(ins.PACK_GROUP_MASS,3)} kg ({ins.PACK_GROUP_DELTA:+.3f}: module {ins.PACK_MODULE_DELTA:+.3f}, structure {ins.PACK_STRUCT_DELTA:+.3f}). Adopted together they would take MTOW from {n(pd.MTOW,3)} to {n(ins.MTOW_IF_ADOPTED,3)} kg; this module does not adopt them.

### 6. RE-BASELINE 2 convergence

Layer 1 carries this module's v1 build-ups as CITED snapshots; each is re-built here. Tolerance {ins.CONV_TOL:.0%}; a difference outside it is a finding.

| Figure | this module | pd snapshot | Δ | verdict | symbol |
|---|---:|---:|---:|---|---|
{conv_rows}

### 7. Requirements issued

{req_rows}

### Calculator listing

```
{listing}
```
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
