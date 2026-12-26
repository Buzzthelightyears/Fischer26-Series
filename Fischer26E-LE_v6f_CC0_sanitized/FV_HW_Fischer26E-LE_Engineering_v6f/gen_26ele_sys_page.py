#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_sys.md from fischer26ele_sys.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_sys as sys26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_sys as sy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_sys.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sy.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    short = dict(zip(sy.MODES, ("EMCON-0", "EMCON-1", "EMCON-2", "EMCON-2 all six", "EMCON-3")))
    phase_rows = "\n".join(
        f"| {name} | {t:.0f} | {sy.PHASE_LOADS_LE[name]['rails']['24V']:.1f} | {sy.PHASE_LOADS_LE[name]['rails']['12V']:.1f} | "
        f"{sy.PHASE_LOADS_LE[name]['dcdc_loss']:.1f} | **{sy.PHASE_LOADS_LE[name]['total']:.1f}** | "
        f"{sy.PHASE_LOADS_LE[name]['total'] * t / sy.S_PER_H:.1f} |"
        for name, t, _a in sy.PHASES_LE)
    mode_rows = "\n".join(
        f"| {short[m]} | {sy.HOTEL_PD_MODE_W[m]:.1f} | {sy.HOTEL_MODE_W[m]:.1f} | {sy.HOTEL_MODE_W[m] - sy.HOTEL_PD_MODE_W[m]:+.1f} | "
        f"{sy.MISSION_SYS_MODE[m]['t']:.2f} |" for m in sy.MODES)
    water_rows = "\n".join(f"| {lbl} | {w:+.2f} |" for lbl, w in sy.WATERFALL[:-1]) + \
        f"\n| **{sy.WATERFALL[-1][0]}** | **{sy.WATERFALL[-1][1]:.2f}** |"
    bus_rows = "\n".join(
        f"| {c} | {m} | {r['V']:.1f} | {r['P_mean_w']:.1f} | {r['P_peak_w']:.1f} | {r['I_mean_a']:.2f} | {r['I_peak_a']:.2f} | {r['fuse_a']:.1f} |"
        for c in sy.CONNECTORS + ("pylon_rx_12V",) for m in (sy.MODE_SILENT, sy.MODE_DESIGN, sy.MODE_SURGE)
        for r in (sy.NOSE_BUS["rows"][c][m],))
    harn_rows = "\n".join(
        f"| {name} | {L:.2f} | {awg if awg else '-'} | {kg:+.4f} | {disp} |"
        for name, L, awg, kg, _x, disp in sy.HARNESS_DELTA_ROWS)
    chg_rows = "\n".join(
        f"| {lbl} | {c['I']:.1f} | {c['t']:.2f} | {c['E_ac'] / 1000:.2f} | {c['fuel']:.2f} |"
        for lbl, c in ((f"field {sys26e.CHARGER_P_W / 1000:.1f} kW", sy.CHARGE_LE),
                       (f"{sys26e.CHARGER_P_BIG_W / 1000:.1f} kW", sy.CHARGE_LE_BIG),
                       (f"cell-limited {sy.P_CELL_LIMIT_W / 1000:.2f} kW", sy.CHARGE_LE_CELL)))
    c2_rows = "\n".join(
        f"| {lbl} | {d / 1000:.1f} | {sys26e.fspl_db(d, sy.C2_BAND_HZ):.1f} | {sy.c2_budget_le(d)[0]:.1f} | {sy.c2_budget_le(d)[1]:+.1f} |"
        for lbl, d in (("transit leg", pd.TRANSIT_KM * 1000.0), ("layer-1 range", sy.D_LINK_M), ("radio horizon", sy.C2_HORIZON_M)))
    iso_rows = "\n".join(
        f"| {c['site']} to {c['victim']} | {c['sep_m']:.2f} | {c['coupling_db']:.1f} | {c['total_db']:.1f} | {c['extra_db']:.1f} | "
        f"{c['spur_limit_dbm']:.1f} |" for c in sy.ISOLATION_CASES)
    ase_rows = "\n".join(
        f"| {key} {bs['band'][0]:.2f}-{bs['band'][1]:.2f} Hz | {r['zp']:.1f} | "
        f"{(format(r['wc'], '.2f') if r['wc'] else 'none')} | {(format(-r['cost'], '.1f') if r['cost'] is not None else '-')} |"
        for key in ("flutter", "gvt") for bs in (sy.BAND_SEARCH_LE[key],) for r in bs["rows"])
    fha_rows = "\n".join(
        f"| {name} | {lam:.1e} | {cls} | {mit} | {cat:.1e} |" for name, lam, cls, mit, cat in sy.FHA_ROWS_LE)
    req_rows = "\n".join(f"| **{rid}** | {own} | {st} | {txt} |" for rid, own, st, txt in sy.SYS_LE_ROWS)
    delta_rows = "\n".join(
        f"| {q} | {a:,.4g} | {b:,.4g} | {cause} |" for q, a, b, cause in sy.DELTA_ROWS)
    api_rows = "\n".join(f"| {f} | {fn} | {binds} | {did} |" for f, fn, binds, did in sy.PARENT_API_FINDINGS)
    up_rows = "\n".join(f"| {sym} | {a} | {b} |" for sym, a, b in sy.UPSTREAM_FINDINGS)

    md = f"""<a id="fischer26ele-sys"></a>
<!-- page: /chapters/fischer26ele-systems.html | slug: fischer26ele-systems -->

```yaml
id: "F.LE-SYS"
title: Fischer 26E-LE — Electrical Load, Nose Bus, Own Links, Safety and Requirements
cluster: FISCHER26
source: /chapters/fischer26ele-systems.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-SYS"]
related: ["F.7LE", "F.7A", "F.BLE", "F.M-SYS"]
influences: ["F.LE-PD", "F.7LE", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Electrical Load, Nose Bus, Own Links, Safety and Requirements

*Source page:* `/chapters/fischer26ele-systems.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-SYS

*Summary:* The load of the 26E-LE by item, rail and phase and per EMCON mode, the nose bus and its fuses, the harness delta against the 26E's loom, the 12S22P pack with a forward module on its own sense, the field charger, the aircraft's own command link and GNSS with the coexistence requirement it places on any emitter, the roll-loop ceiling at the new plant, the top-level hazard assessment and the requirements matrix. Every function is the 26E's `sys`, called at the 26E-LE's numbers or rebuilt as a parameterised wrapper with the identity at the 26E's inputs asserted. The payload is a physical subsystem here; its radiating performance is out of scope (D7). Computed by `fischer26ele_sys.py`; this page is generated from it.

> **KEY TAKEAWAY:** Built item by item with the 26E's converter model, the EMCON-2 station hotel is **{sy.HOTEL_SYS_W:.1f} W at the pack** against layer 1's {pd.HOTEL_W:.1f} W ({sy.HOTEL_DELTA_W:+.1f} W): layer 1 carries the payload with no conversion and the avionics as five lumped rows, and the 26E's single correction row was fitted to a load a tenth of this. The sign rests on one row — the RF suite is {sy.RF_SUITE_W:.0f} W in layer 1 and {sy.RF_SUITE_26E_SYS_W:.0f} W in the 26E's own build-up of the same item, which brackets the hotel at {sy.HOTEL_SYS_RF26E_W:.1f}–{sy.HOTEL_SYS_W:.1f} W. The corrected figure goes back to layer 1 through `pd.mission(hotel=...)`: **{sy.T_ONSTATION_SYS_H:.2f} h** on station against {pd.T_ONSTATION:.2f} h. The SDR tray is the nose bus: {sy.tray_loads(sy.MODE_DESIGN)[0]:.0f} W mean and {sy.tray_loads(sy.MODE_SURGE)[1]:.0f} W at an EMCON-3 burst, fused at **{sy.NOSE_TRAY_FUSE_A:.0f} A**, with the pylons on 24 V at {sy.NOSE_BUS['fuse_a']['pylon_L']:.0f} A. The harness is **{sy.HARNESS_ADDED_KG:.2f} kg added** (layer 1 carries {pd.M_HARNESS_DELTA:.2f}), mostly coax, with {sy.HARNESS_REMOVED_KG:.2f} kg leaving with the Starlink and the turret. Pack energy is {sy.E_USABLE_LE_WH:,.0f} Wh usable and **cannot be recharged in {pd.T_RECHARGE_H:.1f} h**: the cell's own ceiling takes {sy.T_CHARGE_CELL_H:.2f} h even on a {sy.P_CELL_LIMIT_W / 1000:.1f} kW charger, so layer 1's turn-round is a pack swap. The aircraft's own link at {pd.LINK_RANGE_KM:.0f} km is {sy.C2_MARGIN_50_DB:+.1f} dB on Friis against the ledger's {pd.LINK_MARGIN_DB_LEDGER:.2f} dB: **{sy.C2_GAP_DB:.1f} dB the ledger does not reproduce**, and with Starlink gone it is the only link, failing at {sy.LAMBDA_C2:.0e}/FH, {sy.LAMBDA_C2 / sy.LAMBDA_BOTH_26E:.0f} times the 26E's rate for losing both. The C2 chain lives in the SDR tray, **{sy.D_NOSE_TRAY_M * 1000:.0f} mm from the forward pack module**: a module event takes the link with it. The roll loop may cross over in {sy.WC_NEED_LE:.2f}-{sy.WC_DESIGN_LE:.2f} rad/s (ceiling {sy.ROLL_CEILING_HZ:.2f} Hz; floor from MIL-F-8785C Level 1 Cat C, {sy.ROLL_TAU_L1_C_S:.1f} s, for rail launch and recovery, by analogy); the parent's roll-rate crossover rule of {sy.WC_WANT_LE:.1f} rad/s is not reachable on this wing. The catastrophic rate is {sy.LAMBDA_CAT_LE:.1e}/FH against {sy.OBJ_CAT_LE:.0e}, dominated, as on the 26E, by the recovery system's demand every flight. The matrix holds {sy.REQ_COUNT_LE} requirements ({len(sy.SYS_LE_ROWS)} new here). TRL 2: nothing here has been tested.

### 1. Load by phase

Rails are the 26E's (24 V, 12 V, 8 V servo regulators, 5 V, raw bus); the aircraft's avionics rows are the 26E's, the payload rows are layer 1's by name. W at the rail, and at the pack in the last two columns.

| Phase | s | 24 V W | 12 V W | converter loss W | pack W | Wh |
|---|---:|---:|---:|---:|---:|---:|
{phase_rows}

Sortie hotel energy {sy.E_HOTEL_SORTIE_LE_WH:.0f} Wh over {sy.T_SORTIE_LE_H:.2f} h gate to gate; the pre-launch self-test on internal power is {sy.E_PRELAUNCH_LE_WH:.1f} Wh.

### 2. Station hotel per EMCON mode, against layer 1

| Mode | pd.hotel_w W | this build-up W | Δ W | on station h at this hotel |
|---|---:|---:|---:|---:|
{mode_rows}

Waterfall from layer 1's EMCON-2 figure to the build-up:

| Step | W |
|---|---:|
{water_rows}

The pack-side lower bound (payload supplied with no conversion) is {sy.HOTEL_SYS_LOWER_W:.1f} W; the avionics detail alone puts layer 1 below it. The cold corner is {sy.HOTEL_SYS_COLD_W:.1f} W (layer 1 {sy.HOTEL_PD_COLD_W:.1f} W).

### 3. The nose bus

Raw bus {sy.V_BUS_NOM_LE:.1f} V nominal, {sy.V_BUS_MAX_LE:.1f} V full, {sy.V_BUS_LOW_LOADED_V:.2f} V at the tray at the soft cut with cruise plus a surge burst on the pack; converters {sy.NOSE_BUS['eta']['24V']:.2f} (24 V) and {sy.NOSE_BUS['eta']['12V']:.2f} (12 V). Fuse = smallest standard rating at or above {sy.FUSE_SIZING:.2f} × the burst peak.

| Connector | Mode | V | P mean W | P peak W | I mean A | I peak A | Fuse A |
|---|---|---:|---:|---:|---:|---:|---:|
{bus_rows}

An EMCON-0 to EMCON-3 burst is a {sy.NOSE_STEP_A:.1f} A step at the tray, {sy.NOSE_STEP_SAG_V * 1000:.0f} mV of sag through the pack.

### 4. Harness delta

Same rules as the 26E's loom (gauge by drop and density, Manhattan route, service loops, connectors). Added {sy.HARNESS_ADDED_KG:.3f} kg, removed {sy.HARNESS_REMOVED_KG:.3f} kg, net {sy.HARNESS_DELTA_NET_KG:+.3f} kg; the whole loom {sy.HARNESS_LE_KG:.3f} kg against the 26E's {sys26e.HARNESS_MASS_KG:.3f} kg.

| Run | m | AWG | kg | |
|---|---:|---:|---:|---|
{harn_rows}

### 5. The pack and the charger

{sy.N_PACK_S}S{sy.N_PACK_P}P: main module {sy.N_PACK_S}S{pd.P_MAIN}P and a {pd.NOSE_MODULE['P']}-string forward module on its own sense harness. The modules are {sy.R_MODULE_MAIN * 1000:.1f} and {sy.R_MODULE_NOSE * 1000:.1f} mOhm, {sy.R_PACK_JOIN * 1000:.2f} mOhm in parallel (pd.PACK); the join cable puts {sy.R_NOSE_LINK * 1000:.0f} mOhm in the forward leg so a forward cell carries {sy.NOSE_CELL_I_RATIO:.2f} × a main cell. The modules join at no more than {sy.DV_JOIN_REQ_V:.2f} V of open-circuit difference ({sy.SOC_JOIN_REQ_PCT:.1f}% SOC). Active balancing is required: passive needs {sy.BAL_PASSIVE_LE_H:.1f} h against a {sy.T_CHARGE_FIELD_H:.1f} h charge.

| Charger | A | h to full | kWh AC | L petrol per sortie |
|---|---:|---:|---:|---:|
{chg_rows}

Fleet to hold {pd.THREE_UP} up: layer 1 {sy.FLEET_PD['n']} airframes; at the corrected hotel with a swap {sy.FLEET_SYS_SWAP['n']}; charging in place at the cell limit {sy.FLEET_INPLACE['n']}. With swapping, {sy.PACKS_SWAP} packs and {sy.CHARGERS_SWAP} chargers; the generator burns {sy.FUEL_FLEET_L_PER_H:.1f} L/h.

### 6. The aircraft's own links

C2 at {sy.C2_BAND_HZ / 1e6:.0f} MHz, {pd.LINK_TX_RF_W:.1f} W, belly element in the closure panel at x {sy.C2_STATION[0]:.3f} m; sensitivity {sys26e.sensitivity_dbm():.1f} dBm; radiated level at the aircraft's own antenna {sy.C2_LINK['radiated_power_dbm']:.1f} dBm. This budget is the airframe's own command-and-telemetry comms, a platform item; the RF payload's figures stay out of scope (D7).

| Case | km | FSPL dB | rx dBm | margin dB |
|---|---:|---:|---:|---:|
{c2_rows}

The ledger's {pd.LINK_MARGIN_DB_LEDGER:.2f} dB is reproduced at {sy.C2_IMPLIED_BAND_HZ / 1e9:.2f} GHz or with {sy.C2_GAP_DB:.1f} dB of extra loss; the inputs are not in the package. Range at the fade rule {sy.C2_RANGE_FADE_M / 1000:.0f} km, radio horizon from {sy.H_STATION_AGL:,.0f} m AGL {sy.C2_HORIZON_M / 1000:.0f} km. The link count falls from {len(sy.LINK_PATHS_26E)} to {len(sy.LINK_PATHS_LE)}.

GNSS L1 {sy.GNSS_L1_HZ / 1e6:.2f} MHz (cited), antenna dorsal at x {sy.GNSS_STATION[0]:.2f} m. The coexistence requirement on any emitter (free-space coupling between isotropic points, source {sy.P_EMIT_DBM:.0f} dBm per mast cited from F.7A; no antenna is computed):

| Pair | sep m | coupling dB | isolation needed dB | extra rejection dB | emitter level limit at its port dBm |
|---|---:|---:|---:|---:|---:|
{iso_rows}

Receive protection: GNSS port {sy.RX_PROTECTION['gnss']['rejection_db']:.0f} dB, C2 port {sy.RX_PROTECTION['c2']['rejection_db']:.0f} dB out of band. EMCON-0 is a hardware line that opens the 24 V cluster rail.

### 7. The roll-loop ceiling

Roll mode break {sy.ROLL_BREAK_LE_RAD_S:.2f} rad/s (26E {sys26e.ROLL_BREAK_RAD_S:.2f}); structural modes the 26E's (wing {sys26e.WING_F1_HZ:.2f} Hz, loaded boom {sys26e.BOOM_F1_LOADED_HZ:.2f} Hz). Crossover ceiling for `fcs` **{sy.WC_DESIGN_LE:.2f} rad/s**; admissible band **{sy.WC_NEED_LE:.2f}-{sy.WC_DESIGN_LE:.2f} rad/s**. Floor: MIL-F-8785C para 3.3.1.2 Level 1 Class I roll-mode time constant, Cat C (rail launch, recovery) {sy.ROLL_TAU_L1_C_S:.1f} s -> {sy.WC_NEED_C_LE:.2f} rad/s; Cat B (cruise, loiter) {sy.ROLL_TAU_L1_S:.1f} s -> {sy.WC_NEED_B_LE:.2f} rad/s, reported separately; airframe alone {sy.ROLL_TAU_LE_S:.3f} s. The parent's roll-rate crossover rule asks {sy.WC_WANT_LE:.2f} (informational, not met).

{sy.ROLL_BASIS_TXT}

| Wing-mode band | notch zp | crossover rad/s | phase cost deg |
|---|---:|---:|---:|
{ase_rows}

### 8. Functional hazard assessment

| Hazard | rate /FH | class | mitigation | catastrophic /FH |
|---|---:|---|---|---:|
{fha_rows}

Sum {sy.LAMBDA_CAT_LE:.1e}/FH against {sy.OBJ_CAT_LE:.0e}; with a drop-tested recovery {sy.LAMBDA_CAT_QUAL_LE:.1e}. Loss of thrust: glide {sy.GLIDE_LE_KM:.1f} km from {sy.H_STATION_AGL:,.0f} m AGL. A forward-module runaway is {sy.D_NOSE_TRAY_M * 1000:.0f} mm from the tray that hosts the C2 chain.

### 9. Requirements (R-sys-LE-n) and the matrix

| Id | Owner | Status | Requirement and acceptance |
|---|---|---|---|
{req_rows}

The matrix holds {sy.REQ_COUNT_LE} requirements (26E: {sy.REQ_COUNT_26E}): {len(sy.STAND_26E_ROWS)} common parts of the 26E, {len(sy.LE_L1_ROWS)} of layer 1, {len(sy.SD_LE_ROWS)} of layer 2 and {len(sy.SYS_LE_ROWS)} here; {len(sy.RETIRED_ROWS)} retired and {len(sy.SUPERSEDED_SYS)} of the 26E's R-SYS superseded.

### 10. Delta against the 26E

| Quantity | 26E (live) | 26E-LE | Cause |
|---|---:|---:|---|
{delta_rows}

### 11. Findings

| File | Function | Binds | What was done |
|---|---|---|---|
{api_rows}

| Symbol | Layers 1-2 state | This module |
|---|---|---|
{up_rows}

The RF-suite row is a fifth finding: {sy.RF_SUITE_W:.0f} W in layer 1 against {sy.RF_SUITE_26E_SYS_W:.0f} W in the 26E's own build-up of the same item.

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
