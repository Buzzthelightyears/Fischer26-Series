#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_pay.md from fischer26ele_pay.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import fischer26e_pd as pd26e
    import fischer26ele_pd as pd
    import fischer26ele_sd as sd
    import fischer26ele_pay as pay

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_pay.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pay.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    core_rows = "\n".join(f"| {name} | {m:.3f} | {basis} |" for name, m, basis in pay.SDR_CORE_ITEMS)
    lru_rows = "\n".join(f"| {name} | {m:.3f} | {basis} |" for name, m, basis in pay.GIMBAL_LRU_ITEMS)
    dom_rows = "\n".join(f"| {name} | {m:.3f} | {basis} |" for name, m, basis in pay.DOM_LRU_ITEMS)
    item_rows = "\n".join(f"| {name} | {m:.3f} | {x:.3f} | {y:+.3f} | {z:+.3f} | {basis} |"
                          for name, m, x, y, z, basis in pay.PAYLOAD_ITEMS)
    mass_delta_rows = "\n".join(f"| {row} | {basis} | {a:.3f} | {b:.3f} | {d:+.3f} |"
                                for row, basis, a, b, d in pay.MASS_DELTAS)
    power_hdr = " | ".join(pay.MODE_TAG[m] for m in pay.MODES)
    labels = [l for l, _w in pay.power_decomposition(pay.MODE_DESIGN)]
    power_rows = "\n".join(
        f"| {lbl if 'transmit' not in lbl else 'transmit chains (n × W per mast × duty)'} | "
        + " | ".join(f"{pay.power_decomposition(m)[i][1]:.2f}" for m in pay.MODES) + " |"
        for i, lbl in enumerate(labels))
    power_rows += "\n| **POWER_BY_MODE, W at the bus** | " + " | ".join(f"**{pay.POWER_BY_MODE[m]:.2f}**" for m in pay.MODES) + " |"
    power_rows += "\n| pd.hotel_w(mode) | " + " | ".join(f"{pd.hotel_w(m):.2f}" for m in pay.MODES) + " |"
    power_rows += "\n| payload share | " + " | ".join(f"{pay.P_PAYLOAD_BY_MODE[m]:.2f}" for m in pay.MODES) + " |"
    power_rows += "\n| cold corner, heaters on | " + " | ".join(f"{pay.POWER_BY_MODE_COLD[m]:.2f}" for m in pay.MODES) + " |"
    heat_rows = "\n".join(
        f"| {m} | {h['electrical']:.2f} | {h['radiated']:.2f} | {h['tray']:.2f} | {h['pod_each']:.2f} | {h['dom']:.2f} | **{h['total']:.2f}** |"
        for m, h in ((m, pay.HEAT_BY_MODE[m]) for m in pay.MODES))
    hc = pay.HEAT_BY_MODE_COLD[pay.MODE_DESIGN]
    heat_rows += (f"\n| EMCON-2, cold corner (heaters on) | {hc['electrical']:.2f} | {hc['radiated']:.2f} | {hc['tray']:.2f} | "
                  f"{hc['pod_each']:.2f} | {hc['dom']:.2f} | **{hc['total']:.2f}** |")
    mount_rows = "\n".join(f"| **{dwg}** | {name} | {station} | {fastening} | {loads} | {owner} |"
                           for name, dwg, station, fastening, loads, owner in pay.MOUNTS)
    cable_rows = "\n".join(
        f"| {r['name']} | {r['L']:.2f} | {r['n']} | {r['m']:.3f} | "
        + (f"AWG {r['awg']}, drop {r['drop']:.1%}" if r["kind"] == "power" else
           f"{r['loss_db']:.2f} dB at {pay.COAX_RUN_F_HZ/1e6:.0f} MHz" if r["kind"] == "coax" else "signal gauge") + " |"
        for r in pay.CABLE_RUNS)
    conn_rows = "\n".join(f"| {name} | {cls} | {pins} | {coax} | {cycles} | {ip} | {kg*1000:.0f} |"
                          for name, cls, pins, coax, cycles, ip, kg in pay.CONNECTORS)
    coex_rows = "\n".join(
        f"| {name} | {d:.2f} | {f/1e6:.2f} | {l:.1f} |"
        for name, d, f, l in (("GNSS antenna ← nearest mast pod", pay.D_GNSS_POD, pay.F_GNSS_L1_HZ, pay.FSPL_GNSS_POD_DB),
                              ("GNSS antenna ← DOM", pay.D_GNSS_DOM, pay.F_GNSS_L1_HZ, pay.FSPL_GNSS_DOM_DB),
                              ("C2 receiver on a pod ← DOM", pay.D_POD_DOM, pay.F_C2_HZ, pay.FSPL_C2_POD_DOM_DB),
                              ("C2 receiver on a pod ← other pod", pay.D_POD_POD, pay.F_C2_HZ, pay.FSPL_C2_POD_POD_DB)))
    rx_rows = "\n".join(f"| {rx} | {part} | {il:.1f} | {rej:.0f} | {kg*1000:.0f} |" for rx, part, il, rej, kg in pay.RX_PROTECTION)
    lock_rows = "\n".join(f"| {name} | {sensor} | {thr} | {action} | {safe} | {w:.2f} |"
                          for name, sensor, thr, action, safe, w in pay.INTERLOCKS)
    delta_rows = "\n".join(f"| {name} | {n(a, 2)} | {n(b, 2)} | {b - a:+.2f} | {cause} |" for name, a, b, cause in pay.DELTA_ROWS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in pay.REQUIREMENTS)
    box = pay.GIMBAL_CG_BOX
    verdict_mass = ("holds" if pay.MASS_MATCH_HOLDS else
                    f"is broken: {pd.DP_NOSE - pay.DP_NOSE_PAY} of the {pd.DP_NOSE} forward strings come out "
                    f"({n(pay.E_USABLE_PAY_WH, 0)} Wh usable, {pay.DT_STATION_PAY_H * 60:+.0f} min of station, first order)")

    md = f"""<a id="fischer26ele-pay"></a>
<!-- page: /chapters/fischer26ele-payload-subsystem.html | slug: fischer26ele-payload-subsystem -->

```yaml
id: "F.LE-PAY"
title: Fischer 26E-LE — The RF Payload as a Physical Subsystem (mass, power, heat, mounting, cabling, coexistence, interlocks)
cluster: FISCHER26
source: /chapters/fischer26ele-payload-subsystem.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-PAY", "F.E-ISR", "F.E-SYS"]
related: ["F.7LE", "F.7A", "F.BLE", "F.E-INSTALL", "F.E-LAM"]
influences: ["F.LE-PD", "F.LE-SD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — The RF Payload as a Physical Subsystem

*Source page:* `/chapters/fischer26ele-payload-subsystem.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-PAY

*Summary:* The RF payload of the 26E-LE as the airframe sees it and nothing more (design decision D7): its mass row by row with stations, its electrical input at the 12S bus per EMCON mode, the heat it dissipates in the tray, the pylon pods and the DOM, its mounting interfaces with the loads layer 2 hands over, its cable runs and connectors, the coexistence the airframe's own GNSS antenna and C2 receiver require, and the hardware interlocks. It is the module layers 1–2 call `ew` where they mean mass, power, heat and mounting; every radiating figure of the payload is cited from F.7A by key and never re-derived. Computed by `fischer26ele_pay.py`; this page is generated from it.

> **KEY TAKEAWAY:** Rebuilt from class parts, the payload is **{n(pay.M_PAYLOAD_LE, 3)} kg** against the **{n(pay.M_PAYLOAD_PD, 3)} kg** of the five layer-1 rows it replaces ({pay.DELTA_PAYLOAD_TOTAL:+.3f} kg). The SDR core is {n(pay.M_SDR_CORE, 3)} kg, not {n(pay.M_SDR_CORE_PD, 2)} ({pay.DELTA_SDR_CORE:+.3f}; a {pay.T_BOX_M*1000:.0f} mm aluminium enclosure and a {n(pay.M_SINK_ONLY, 3)} kg sink govern it), the harness delta is **{n(pay.M_HARNESS_DELTA, 3)} kg**, not {n(pd.M_HARNESS_DELTA, 2)} ({pay.DELTA_HARNESS_ROW:+.3f}: seven {pay.COAX_CLASS} coax of {pay.COAX_LMR_KG_M*1000:.0f} g/m over {n(pay.run_length('tray', 'pod_L'), 2)} m routed runs), while the mast-gimbal LRU builds up to {n(pay.M_GIMBAL_LRU, 3)} kg per side (the frame's {n(pay.M_GIMBAL_FRAME, 2)} kg {'stands' if pay.M_GIMBAL_LRU <= pay.M_GIMBAL_FRAME else 'is exceeded'}; F.7A's {pay.M_GIMBAL_F7A*1000:.0f} g is {pay.M_GIMBAL_LRU_BUILD/pay.M_GIMBAL_F7A-1:+.0%} under the build-up) and the DOM to {n(pay.M_DOM_LRU, 3)} kg (F.7A's {pd.M_DOME_F7A*1000:.0f} g omits the radome and the base). Because layer 1 closed the balance by mass-matching the aircraft to the 26E's {n(pd26e.MTOW, 2)} kg with forward battery strings, every gram here is a string's worth of energy: **{pay.DELTA_PAYLOAD_TOTAL:+.3f} kg is {pay.STRINGS_TO_SHED:+.2f} strings**, and the mass match {verdict_mass} — `mass` re-runs R-LE-CG (R-pay-LE-10). The electrical input reproduces `pd.hotel_w` in every EMCON mode by construction ({n(pay.POWER_BY_MODE[pay.MODE_SILENT], 1)} / {n(pay.POWER_BY_MODE[pay.MODE_DESIGN], 1)} / {n(pay.POWER_BY_MODE[pay.MODE_SURGE], 1)} W silent / design / surge); the heat at EMCON-2 is {n(pay.HEAT_BY_MODE[pay.MODE_DESIGN]['total'], 1)} W of which {n(pay.HEAT_BY_MODE[pay.MODE_DESIGN]['tray'], 1)} W in the tray, and the EMCON-3 surge puts {n(pay.E_SURGE_TRAY_WH, 2)} Wh into the tray in {pay.T_SURGE_S:.0f} s. The airframe requires **{pay.ISOLATION_REQ_DB:.0f} dB** of isolation from a mast port to its own receiver ports; the geometric path gives {n(pay.FSPL_GNSS_POD_DB, 1)} dB at the GNSS antenna and the airframe's own filters make up the rest with {pay.MARGIN_GNSS_DB:+.1f} / {pay.MARGIN_C2_DB:+.1f} dB of margin. EMCON-0 is a relay in the PA supply. TRL 2: nothing has been weighed, traced or swept.

### 1. Mass, row by row

Datum pod nose, x aft, y starboard, z up. The five rows layer 1 ASSUMED are rebuilt from stated class parts; the two LRUs the frame carried as round figures are built up and adjudicated.

**1a. The SDR core** on the forward tray at x {pay.X_TRAY:.2f} m:

| Row | kg | Basis |
|---|---:|---|
{core_rows}
| **SDR core** | **{pay.M_SDR_CORE:.3f}** | layer 1 ASSUMED {pay.M_SDR_CORE_PD:.3f} → {pay.DELTA_SDR_CORE:+.3f} kg |

The enclosure governs: the {pay.T_BOX_M*1000:.0f} mm shell layer 1 drew is {n(pay.M_ENCLOSURE - pay.GASKET_KG, 3)} kg; a 1 mm shell would be {n(pay.M_ENCLOSURE_1MM, 3)} kg ({pay.M_ENCLOSURE_1MM - (pay.M_ENCLOSURE - pay.GASKET_KG):+.3f}). The sink is a class {pay.HS_W_PER_KG:.0f} W/kg row on the {n(pay.Q_TRAY_DESIGN_W, 1)} W of steady tray heat until `install` sizes it at +{pd26e.T_AMB_MAX:.0f} °C.

**1b. The mast-gimbal LRU**, per side (F.7A {pay.M_GIMBAL_F7A*1000:.0f} g; the frame {pay.M_GIMBAL_FRAME:.2f} kg):

| Part | kg | Basis |
|---|---:|---|
{lru_rows}
| build-up | {pay.M_GIMBAL_LRU_BUILD:.3f} | |
| **adjudicated (+{pay.LRU_GROWTH_ALLOW:.0%} growth)** | **{pay.M_GIMBAL_LRU:.3f}** | {pay.GIMBAL_VERDICT} |

**1c. The DOM** (F.7A {pd.M_DOME_F7A*1000:.0f} g; the frame {pd.M_DOME:.2f} kg):

| Part | kg | Basis |
|---|---:|---|
{dom_rows}
| build-up | {pay.M_DOM_LRU_BUILD:.3f} | |
| **adjudicated (+{pay.LRU_GROWTH_ALLOW:.0%} growth)** | **{pay.M_DOM_LRU:.3f}** | {pay.DOM_VERDICT} |

**1d. The closure panel** is the pod's own laid laminate ({pay.PANEL_AREAL:.2f} kg/m² painted, `fischer26e_lam.POD_CAND`) over the {n(sd.A_PANEL_APERTURE, 4)} m² aperture plus a {sd.PANEL_FLANGE_MM} mm flange: skin {pay.M_PANEL_SKIN:.3f} + bond {pay.M_PANEL_BOND:.3f} + frame ring {pay.M_PANEL_RING:.3f} + fasteners {pay.M_PANEL_FASTENERS:.3f} = **{pay.M_WELL_CLOSURE:.3f} kg** (layer 1 {pd.M_WELL_CLOSURE:.2f}, {pay.DELTA_PANEL_ROW:+.3f}).

**1e. The harness delta** is built run by run in section 5: cables {pay.M_CABLES:.3f} + connectors {pay.M_CONNECTORS:.3f} = **{pay.M_HARNESS_DELTA:.3f} kg** (layer 1 {pd.M_HARNESS_DELTA:.2f}, {pay.DELTA_HARNESS_ROW:+.3f}).

**PAYLOAD_ITEMS** (exported, every row with its station):

| Item | kg | x m | y m | z m | Basis |
|---|---:|---:|---:|---:|---|
{item_rows}
| **payload, this file** | **{pay.M_PAYLOAD_LE:.3f}** | {pay.X_PAYLOAD_LE:.3f} | | | the five layer-1 rows: {pay.M_PAYLOAD_PD:.3f} → {pay.DELTA_PAYLOAD_TOTAL:+.3f} kg |

**Mass deltas against `pd.MASS_ITEMS`:**

| Layer-1 row | pd.MASS_BASIS | pd kg | pay kg | Δ kg |
|---|---|---:|---:|---:|
{mass_delta_rows}

On layer 1's own statement the deltas put the full-set CG at {pd.cg_frac(pay.X_CG_PAY):.2%} MAC ({pd.cg_frac(pd.X_CG):.2%} published), the aft margin at {pay.SM_AFT_PAY:.2%} ({pay.DSM_PAY:+.2%}) and the aircraft at {n(pay.MTOW_PAY, 3)} kg — {pay.OVER_26E_KG:+.3f} kg against the 26E's mass the closure matched and {pay.OVER_CEILING_KG:+.3f} kg against the launcher ceiling {n(pd.M_LAUNCH_CEILING, 3)} kg. The mass match {verdict_mass}. Two levers are priced: a 1 mm enclosure ({pay.M_ENCLOSURE_1MM - (pay.M_ENCLOSURE - pay.GASKET_KG):+.3f} kg) and the digital-pod loom F.7A's SDR-front-end-per-mast allows ({pay.DELTA_CABLES_DIGITAL:+.3f} kg). MTOW is not re-bound here; `mass` composes every fit.

**GIMBAL_CG_BOX** (exported): at {box['m_lru_kg']:.3f} kg the pad's qualified crash moment {sd.M_PYLON_DROP_CRASH:.2f} Nm (R-SD-LE-2) allows the LRU's CG {box['z_below_pad_max_m']*1000:.0f} mm below the pad (layout {box['z_qualified_m']*1000:.0f} mm — {'inside' if pay.CG_BOX_HOLDS_LAYOUT else 'outside'}) and {box['x_offset_max_m']*1000:.0f} mm fore/aft or sideways of the pad centre; the bolts themselves reach zero margin only at {box['z_bolt_zero_m']:.1f} m of drop.

### 2. Electrical power at the 12S bus, per EMCON mode

Layer 1's decomposition (`pd.EMCON`, `pd.cluster_power`, `pd.hotel_w`), item by item, with the rails and efficiencies of `fischer26e_sys.RAILS` ({pay.V_PA_RAIL:.0f} V at {pay.ETA_RAIL_PA:.2f} for the PAs and servos, {pay.V_CORE_RAIL:.0f} V at {pay.ETA_RAIL_CORE:.2f} for the core and receive chains, 5 V at {pay.ETA_RAIL_LOGIC:.2f}). The converter curve is a fixed {pay.P_CONV_IDLE_W:.0f} W idle plus a proportional loss at the rated efficiency; F.7A's {pay.ETA_WALL_RF_F7A:.0%} wall-to-RF is read as bus-to-RF.

| Term, W | {power_hdr} |
|---|---:|---:|---:|---:|---:|
{power_rows}

If F.7A's ratio is PA-only, the bus draws a further {pay.P_CONV_PROP_DESIGN_W:.1f} W at EMCON-2 and {pay.P_CONV_PROP_SURGE_W:.1f} W at EMCON-3 — recorded as an upstream finding against `pd.hotel_w`, measured by R-pay-LE-2. The payload feed carries {pay.I_FEED_DESIGN_A:.2f} A at {pay.V_BUS_NOM:.1f} V in the design mode and {pay.I_FEED_PEAK_A:.2f} A at the {pay.V_BUS_CUT_SOFT:.0f} V soft cut in the surge (fuse **{pay.FUSE_FEED_A} A** at the frame's {pay.FUSE_RULE:.2f}× rule); each pylon connector {pay.I_PYLON_PEAK_A:.2f} A at {pay.V_PA_RAIL:.0f} V (fuse {pay.FUSE_PYLON_A} A). A mode step EMCON-2 → 3 is {pay.DI_STEP_SURGE_A:+.2f} A and sags the pack {pay.DV_SAG_STEP_V:.3f} V; **INRUSH_LIMIT_A = {pay.INRUSH_LIMIT_A:.1f} A** ({pay.INRUSH_FACTOR:.0f}× the surge current) with a soft-start of at least {pay.T_SOFTSTART_S*1000:.0f} ms on {pay.C_IN_PAYLOAD_F*1e6:.0f} µF; ripple injected on the bus ≤ {pay.RIPPLE_LIMIT_V:.2f} V pk-pk.

### 3. Heat, per mode, split tray / pylon pod / DOM

Electrical minus radiated. The radiated term is n masts × {pay.P_RF_MAST_W:.0f} W × duty (EMCON-1: {pd.EMCON1_RF_W:.0f} W) — CITED F.7A, the one use of the RF figure. The transmit chain draws {pay.pd.P_MAST_ELEC_W:.2f} W per mast at the bus; {1 - pay.ETA_RAIL_PA:.0%} of it is converter loss in the tray, the rest less the RF is PA heat in the pod (or the DOM for the seventh mast).

| Mode | electrical W | radiated W | tray W | each pod W | DOM W | total W |
|---|---:|---:|---:|---:|---:|---:|
{heat_rows}

**HEAT_BY_MODE** is exported per mode with this split. The EMCON-3 surge over {pay.T_SURGE_S:.0f} s is {pay.E_SURGE_TRAY_WH:.2f} Wh in the tray, {pay.E_SURGE_POD_WH:.2f} Wh in each pod and {pay.E_SURGE_DOM_WH:.2f} Wh in the DOM ({pay.E_SURGE_TOTAL_WH:.2f} Wh, {pay.Q_SURGE_ABOVE_DESIGN_W:+.1f} W above the design mode); the {n(pay.M_SINK_ONLY, 3)} kg sink rises {pay.DT_SINK_SURGE_K:.1f} K on its thermal mass alone against a {pay.DT_SINK_SURGE_ALLOW_K:.0f} K allowance ({'absorbed' if pay.DT_SINK_SURGE_K <= pay.DT_SINK_SURGE_ALLOW_K else 'not absorbed'}). The PA case limit is the frame's junction policy, {pay.T_PA_CASE_LIMIT_C:.0f} °C; `install` sets the sink temperature at +{pd26e.T_AMB_MAX:.0f} °C.

### 4. Mounting interfaces

| Drawing | Interface | Station | Fastening | Loads handed (layer 2) | Owner |
|---|---|---|---|---|---|
{mount_rows}

Vibration and shock environment handed to the integrator: launch corner peak {sd.N_RAIL_PEAK:.2f} g along the rail every launch, {sd.PACK_G_LAND:.0f} g landing on the airbag, {sd.N_CRASH_FWD_ULT:.1f} g forward crash ultimate, {sd.T_SLEW:.3f} Nm slew reaction per gimbal, mast-pod ground strike at {sd.ROLL_STRIKE_POD_LE:.1f}° of roll (R-SD-LE-3/11).

### 5. Cabling and connectors

Runs are Manhattan-routed from the tray with the frozen loom's routing factor {pay.sys26e.ROUTE_FACTOR} and {pay.sys26e.SERVICE_LOOP_M} m service loops, gauged by `fischer26e_sys.choose_gauge` ({pay.sys26e.DROP_LIMIT_POWER:.0%} drop, {pay.sys26e.J_MAX_A_MM2:.0f} A/mm²) — the stations are this file's (see the parent-API finding). Coax class {pay.COAX_CLASS}: {pay.COAX_LMR_KG_M*1000:.0f} g/m, {pay.COAX_LOSS_DB_M:.2f} dB/m at {pay.COAX_RUN_F_HZ/1e6:.0f} MHz as a cable property (the aircraft's own C2 band; the integrator scales it to F.7A's bands), bend radius {pay.COAX_BEND_R_M*1000:.0f} mm.

| Run | L m | n | kg | gauge / drop / loss |
|---|---:|---:|---:|---|
{cable_rows}
| **cables** | {pay.L_CABLE_TOTAL:.1f} conductor-m | | **{pay.M_CABLES:.3f}** | |

| Interface | Class | pins | coax | cycles | IP | g |
|---|---|---:|---:|---:|---|---:|
{conn_rows}

{pay.N_INTERFACES} interfaces, {pay.M_CONNECTORS:.3f} kg of connectors; the 26E's payload loom had {pay.N_INTERFACES_26E} runs and {pay.M_COAX_26E:.3f} kg of coax. With F.7A's SDR front-end inside each mast LRU the pod link becomes one coax plus digital pairs and the cables fall to {pay.M_CABLES_DIGITAL:.3f} kg ({pay.DELTA_CABLES_DIGITAL:+.3f}) — priced, not flown.

### 6. Coexistence with the aircraft's own GNSS and C2

The GNSS antenna sits at x {pay.STATIONS['gnss'][0]:.2f} m dorsal (`fischer26e_sys.X_GNSS_ANT`); the C2 receiver's antenna is on the mast pods (the frozen loom). The path is free space between isotropic reference points at the receiver's band at the geometric separation (`fischer26e_sys.fspl_db`) — the airframe's coupling path, not a payload figure.

| Pair | separation m | band MHz | free-space path dB |
|---|---:|---:|---:|
{coex_rows}

The mast's conducted {pay.P_RF_MAST_W:.0f} W ({pay.P_TX_MAST_PEAK_DBM:.0f} dBm, CITED F.7A) against the stated receiver tolerances ({pay.P_GNSS_OOB_MAX_DBM:.0f} dBm at the GNSS LNA, {pay.P_C2_BLOCK_MAX_DBM:.0f} dBm at the C2 port, class figures) sets what the airframe requires: **ISOLATION_REQ_DB = {pay.ISOLATION_REQ_DB:.0f} dB** ({pay.ISOLATION_REQ_GNSS_DB:.0f} dB to the GNSS port, {pay.ISOLATION_REQ_C2_DB:.0f} dB to the C2 port). The path gives {pay.FSPL_GNSS_POD_DB:.1f} / {pay.FSPL_C2_POD_DOM_DB:.1f} dB; the airframe's own filters must add {pay.FILTER_REQ_GNSS_DB:.1f} / {pay.FILTER_REQ_C2_DB:.1f} dB:

| Receiver | RX_PROTECTION part class | IL dB | rejection dB | g |
|---|---|---:|---:|---:|
{rx_rows}

Margins {pay.MARGIN_GNSS_DB:+.1f} dB (GNSS, {'met' if pay.GNSS_FILTER_OK else 'not met'}) and {pay.MARGIN_C2_DB:+.1f} dB (C2, {'met' if pay.C2_FILTER_OK else 'not met'}); the C2 filter costs {pay.C2_SENS_LOSS_DB:.1f} dB of the radio's {pay.P_C2_SENS_DBM:.1f} dBm sensitivity, which `sys` carries. In the GNSS band the payload may not exceed **{pay.P_OOB_AT_L1_MAX_DBM:.0f} dBm at its own port** (R-pay-LE-6); its actual out-of-band level is the integrator's number. The masts' own bands are F.7A's and are not restated.

### 7. Hardware safety interlocks

| Line | Sensor | Threshold | Action | Fail-safe state | W |
|---|---|---|---|---|---:|
{lock_rows}

Total {pay.P_INTERLOCKS_W:.2f} W, inside the {pay.P_CONV_IDLE_W:.0f} W converter idle layer 1 budgets. EMCON-0 is a relay in the PA supply, not a software state: with the line asserted no PA has supply, whatever the SDR commands.

### 8. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 9. Findings

**Parent-API.** `fischer26e_sys.run_length` / `size_run` bind the 26E's station table and have no station argument; the 26E-LE's runs start at the SDR tray, which that table does not hold. Rebuilt here as `run_length()` on this file's stations with `sys26e.choose_gauge`, `awg_area_mm2`, `DENS_CU`, `INSUL_MASS_FACTOR` and `SLEEVE_FACTOR` — the same arithmetic on new endpoints. `fischer26e_sys.c2_budget` binds the 26E's 1 W C2 transmitter; the 26E-LE's own link is `sys`'s. `fischer26e_install.heatsink_size` binds the ESC; the tray's sink is a class row until `install` sizes it.

**Upstream.** `fischer26ele_pd.P_CORE_W` carries the converters as a fixed {pay.P_CONV_IDLE_W:.0f} W idle and reads F.7A's {pay.ETA_WALL_RF_F7A:.0%} as wall-to-RF; if the ratio is PA-only, `pd.hotel_w` under-reads the bus by {pay.P_CONV_PROP_DESIGN_W:.1f} W at EMCON-2 ({n(pd.HOTEL_W, 1)} → {n(pd.HOTEL_W + pay.P_CONV_PROP_DESIGN_W, 1)} W) and {pay.P_CONV_PROP_SURGE_W:.1f} W at EMCON-3. The five ASSUMED rows move by {pay.DELTA_SDR_CORE:+.3f} (core), {pay.DELTA_GIMBAL_ROW:+.3f} (mast gimbals), {pay.DELTA_DOM_ROW:+.3f} (DOM), {pay.DELTA_PANEL_ROW:+.3f} (panel) and {pay.DELTA_HARNESS_ROW:+.3f} kg (harness): net {pay.DELTA_PAYLOAD_TOTAL:+.3f} kg, aft margin {pay.DSM_PAY:+.2%}. Not edited; `mass` composes.

### 10. Requirements issued (R-pay-LE-n)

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


if __name__ == "__main__":
    main()
