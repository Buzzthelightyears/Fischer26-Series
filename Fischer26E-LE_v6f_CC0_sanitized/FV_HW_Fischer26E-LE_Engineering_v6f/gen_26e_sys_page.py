#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_sys.md from fischer26e_sys.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_sys.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sy.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    req = pd.T_ONSTATION_REQ
    phase_rows = "\n".join(
        f"| {name} | {t:,.0f} | {sy.PHASE_LOADS[name]['total']:.1f} | {sy.PHASE_LOADS[name]['dcdc_loss']:.1f} | "
        f"{sy.PHASE_LOADS[name]['total']*t/sy.S_PER_H:.1f} |" for name, t, _a in sy.PHASES)
    end_rows = "\n".join(
        f"| {lbl} | {hw:.1f} | {e[0]:.2f} | {e[0]-sy.ENDURANCE_L1[0]:+.2f} | {'met' if e[0] >= req else '**fails**'} |"
        for lbl, hw, e in (("layer 1 HOTEL_W", sy.HOTEL_L1_W, sy.ENDURANCE_L1),
                           ("this build-up, station", sy.HOTEL_STATION_W, sy.ENDURANCE_SYS),
                           ("relay-active throughout", sy.HOTEL_STATION_RELAY_W, sy.ENDURANCE_SYS_RELAY),
                           ("EW-active throughout", sy.HOTEL_STATION_EW_W, sy.ENDURANCE_SYS_EW),
                           (f"cold corner, terminal boxed + `env`'s film", sy.HOTEL_STATION_COLD_FILM_W, sy.ENDURANCE_SYS_COLD_FILM),
                           ("cold corner, bare-fairing terminal heater", sy.HOTEL_STATION_COLD_SL_W, sy.ENDURANCE_SYS_COLD),
                           ("hot corner", sy.HOTEL_STATION_HOT_W, sy.ENDURANCE_SYS_HOT)))
    harness_rows = "\n".join(
        f"| {r['name']} | {r['L']:.2f} | {r['I']:.1f} | {r['awg'] if r['awg'] else '—'} | {r['m']:.3f} |"
        for r in sorted(sy.HARNESS, key=lambda r: -r["m"])[:8])
    sl_rows = "\n".join(
        f"| {c} | {el:.0f} | {g['fspl']+g['gas']:.2f} | {g['rain_gnd']:.1f} | {g['rain_air']:.1f} | **{g['total']:.1f}** |"
        for c in sy.RAIN_R001 for el, g in sy.SL_GAIN[c].items())
    ase_rows = "\n".join(
        f"| {lbl} | {wc:.1f} | {m['pm']:.0f} | {m['gm_db']:.1f} | {m['g_struct_db']:.1f} |"
        for lbl, wc, K, m in sy.ASE_CASES)
    fha_rows = "\n".join(f"| {name} | {lam:.1e} | {cls} | {mit} | {cat:.1e} |" for name, lam, cls, mit, cat in sy.FHA_ROWS)
    req_rows = "\n".join(f"| {rid} | {owner} | {status} | {stmt} |" for rid, owner, status, stmt in sy.REQUIREMENTS)
    nord = sy.SL_GAIN["Nordic (P.837 zone E)"][sy.EL_MIN_DEG]
    sah = sy.SL_GAIN["Sahel (P.837 zone N)"][sy.EL_MIN_DEG]
    wc_ok = sy.WC_MAX_OK
    band_rows = "\n".join(
        f"| {key} | {sy.BAND_SEARCH[key]['band'][0]:.2f}–{sy.BAND_SEARCH[key]['band'][1]:.2f} | {r['zp']:.1f} | {r['K_max']:.3f} | "
        f"{(format(r['wc'], '.2f')) if r['wc'] else 'none'} | {(format(r['cost'], '.1f')) if r['cost'] is not None else '–'} |"
        for key in ("flutter", "gvt") for r in sy.BAND_SEARCH[key]["rows"])
    fails = [lbl for lbl, e in sy.ENDURANCE_EXCURSIONS if e[0] < req]
    passes = [lbl for lbl, e in sy.ENDURANCE_EXCURSIONS if e[0] >= req]
    conv_rows = "\n".join(
        f"| {lbl} | {a:.3f} | {b:.3f} | {a - b:+.3f} | {tol:.0%} | {'converged' if conv else '**differs**'} |"
        for lbl, a, b, tol, conv in sy.CONVERGENCE_ROWS)
    d_servo = sum(w for lbl, w in sy.HOTEL_DELTA_ITEMS if lbl.startswith("servos: dyn"))
    d_reg = sy.R_SYS_16_HOTEL_DELTA_W
    d_pitot = sum(w for lbl, w in sy.HOTEL_DELTA_ITEMS if lbl.startswith("pitot"))
    d_sl = sum(w for lbl, w in sy.HOTEL_DELTA_ITEMS if lbl.startswith("Starlink"))
    arch_order = [sy.SERVO_ARCH] + [k for k in sy.SERVO_ARCHS if k != sy.SERVO_ARCH]
    arch_rows = "\n".join(
        f"| {sy.SERVO_ARCHS[k]['label']} | {'**adopted**' if k == sy.SERVO_ARCH else ('rejected' if k == sy.SERVO_ARCH_REJECTED else 'option')} | "
        f"{sy.SERVO_ARCHS[k]['v_dist']:.0f} | "
        f"{sum(r['m'] for r in sy.HARNESS_BY_ARCH[k] if sy._is_servo_run(r['name']) or r['kind'] == 'regulator'):.3f} | "
        f"{sy.HARNESS_MASS_BY_ARCH[k]:.3f} | {sy.HOTEL_STATION_BY_ARCH[k]:.2f} |" for k in arch_order)
    ib = sy.INSTALL_BUS
    bus_txt = (f"`install` sizes its cable on {ib['I']:.1f} A at AWG {ib['awg']} ({ib['kg']:.3f} kg) and it "
               f"{'meets' if ib['ok_at_rated'] else '**fails**'} install's own rules at the full rating "
               f"({ib['drop_rated']:.2%} drop, {ib['dT_rated']:.1f} K rise)") if ib else "`install` was absent this run"
    delta_rows = "\n".join(f"| {lbl} | {w:+.2f} |" for lbl, w in sy.HOTEL_DELTA_ITEMS) + \
        f"\n| residual | {sy.HOTEL_DELTA_RESIDUAL_W:+.2f} |"
    src_rows = "\n".join(f"| {k} | {v} |" for k, v in sy.SIB_SOURCES.items())
    b0 = sy.burst_case(sy.SILENCE_S[0], sy.BURST_RATES_BPS[0])
    b2 = sy.burst_case(sy.SILENCE_S[2], sy.BURST_RATES_BPS[2])

    md = f"""<a id="fischer26e-sys"></a>
<!-- page: /chapters/fischer26e-systems.html | slug: fischer26e-systems -->

```yaml
id: "F.E-SYS"
title: Fischer 26E — Electrical, Links, RF, Safety and Requirements
cluster: FISCHER26
source: /chapters/fischer26e-systems.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.7A", "F.1"]
related: ["F.E-ENV", "F.E-DYN", "F.E-INSTALL", "F.M-SD"]
influences: ["F.E-MASS", "F.E-FCS", "F.E-OPS", "F.E-FLUTTER"]
status: reference
trl: 2
```

## Fischer 26E — Electrical, Links, RF, Safety and Requirements

*Source page:* `/chapters/fischer26e-systems.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-SYS

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The hotel load built up by item and phase, the DC/DC rails, a harness by gauge and length, the pack as a managed system (balancing, cut-off, SOC on a silicon-anode cell, heater interface, field charging), the Starlink backhaul re-derived from slant range, gases and rain height, a C2 link budget against the radio horizon with an EMCON buffer-and-burst trade, the roll loop against the first structural modes, a top-level FHA, and the requirements-compliance matrix for the package. Computed by `fischer26e_sys.py`; this page is generated from it. Re-baseline 2: the figures `dyn`, `flutter`, `env` and `ops` own are guarded imports, each tagged with its source below.

> **KEY TAKEAWAY:** Re-run on the {n(pd.MTOW,2)} kg, {n(pd.B_SPAN,2)} m aircraft, the hotel builds up to **{n(sy.HOTEL_STATION_W,2)} W** against the {n(sy.HOTEL_L1_W,2)} W layer 1 now carries ({sy.HOTEL_DELTA_W:+.2f} W, {'inside' if sy.HOTEL_CONVERGED else 'outside'} the {sy.HOTEL_TOL_FRAC:.0%} convergence band — `dyn`'s servos {d_servo:+.2f} W, R-SYS-16's servo regulators {d_reg:+.2f} W, `env`'s probe {d_pitot:+.2f} W, the Starlink's own 48 V converter {d_sl:+.2f} W) and holds **{n(sy.ENDURANCE_SYS[0],2)} h** against the {req:.1f} h requirement; {len(fails)} of {len(sy.ENDURANCE_EXCURSIONS)} excursions fall short{(': ' + ', '.join(fails)) if fails else ''}. The loom is now R-SYS-16's, as layer 1 adopted it: servo power at {sy.SERVO_REMOTE_V:.0f} V to a local regulator at each servo gives **{n(sy.HARNESS_MASS_KG,3)} kg** of loom against **{n(sy.HARNESS_MASS_8V_KG,3)} kg** for the rejected {sy.SERVO_V:.0f} V loom ({-sy.HARNESS_8V_DELTA_KG:+.3f} kg{'' if sy.R_SYS_16_LIGHTER else ' — heavier: the regulators outweigh the copper'}), for {n(sy.SERVO_REG_LOSS_STATION_W,2)} W of regulator loss on station. {'The harness row is the finding' if not sy.HARNESS_CONVERGED else 'The harness row converges'}: the installed loom (sys's runs plus `install`'s propulsion bus as built — sys no longer sizes that cable, A-45) plus `ops`'s umbilical is **{n(sy.HARNESS_COMPOSED_KG,3)} kg** against layer 1's {n(pd.HARNESS_MASS,3)} kg ({sy.HARNESS_COMPOSED_DELTA_KG:+.3f} kg, the pass-1 snapshot taken on the smaller aircraft). A-40 is closed: layer 1 carries the converter's {pd.STARLINK_DCDC_MASS*1000:.0f} g and this build-up its {n(sy.STARLINK_DCDC_LOSS_W,2)} W. The roll loop is now shaped on `flutter`'s modes — wing {n(sy.WING_F1_HZ,2)} Hz, loaded boom {n(sy.BOOM_F1_LOADED_HZ,2)} Hz — which cap the crossover at **{n(sy.WC_CEILING_RAD_S,1)} rad/s**, {sy.WC_CEILING_PLACEHOLDER_RAD_S/sy.WC_CEILING_RAD_S:.1f}× {'below' if sy.WC_CEILING_RAD_S < sy.WC_CEILING_PLACEHOLDER_RAD_S else 'above'} v1's placeholder ceiling; with the wing mode anywhere in its band (A-49) the admissible roll-rate crossover is **{n(wc_ok,2)} rad/s** on the {sy.WC_MAX_OK_SRC} — the roll law is `fcs`'s{', and the GVT is a gate before first flight' if sy.ROLL_LAW_REQUIRES_GVT else ''}; the roll-control rule is {'met' if sy.ROLL_RULE_MET else '**not met**'} ({n(sy.WC_DESIGN_RAD_S/sy.ROLL_BREAK_RAD_S,2)}× the roll break against {sy.ROLL_CTRL_RULE:.0f}×). The Starlink "0.9 dB" is not a fade margin: the real gain is being **above the {sy.RAIN_H_KM['Nordic (P.837 zone E)']:.1f} km Nordic rain height**. The FHA stays honest: recovery is demanded every flight, so the catastrophic rate is **{sy.LAMBDA_CAT:.1e}/FH against {sy.OBJ_CAT:.0e}** (R-SYS-11). The matrix counts **{len(sy.REQUIREMENTS)} requirements**: {sy.REQ_COUNT['complied']} complied, {sy.REQ_COUNT['analysis-only']} analysis-only, {sy.REQ_COUNT['open']} open, {sy.REQ_COUNT['does not comply']} do not comply.

### Re-baseline 2 convergence

| figure | sys | pd snapshot | Δ | tolerance | verdict |
|---|---:|---:|---:|---:|---|
{conv_rows}

What moved the hotel from v1's build-up (the figure layer 1 now carries), W:

| item | Δ W |
|---|---:|
{delta_rows}

Every figure a sibling owns, and where this run took it from:

| figure | source |
|---|---|
{src_rows}

### 1. Electrical load by phase

Built item by item from stated specifications (Starlink Mini {sy.STARLINK_P_MIN_W:.0f}-{sy.STARLINK_P_MAX_W:.0f} W, Jetson Orin NX modes, the F.7E cooled-MWIR block, class figures marked ASSUMED for the F.7A mast suite and the rest) and phase by phase, each rail through its converter. The steady figures layer 1 carries are imported by name from `pd.HOTEL_ITEMS`, so the two files cannot drift.

| Phase | s | pack W | DC/DC loss W | Wh |
|---|---:|---:|---:|---:|
{phase_rows}

Sortie hotel energy {n(sy.E_HOTEL_SORTIE_WH,0)} Wh against the {n(sy.E_HOTEL_L1_SORTIE_WH,0)} Wh layer 1 charges ({sy.E_HOTEL_SORTIE_WH-sy.E_HOTEL_L1_SORTIE_WH:+.0f} Wh, {n(sy.E_PRELAUNCH_WH,0)} Wh of it the {sy.CRYO_COOLDOWN_MIN:.0f} min cool-down on internal power). The corrected steady figure is handed to layer 1 by calling `pd.endurance_at(hotel=…)`:

| Case | hotel W | on station h | Δ h | {req:.0f} h |
|---|---:|---:|---:|---|
{end_rows}

The rails: the Starlink Mini's {sy.STARLINK_V_IN_MAX:.0f} V input ceiling sits below V_BUS_MAX {n(pd.V_BUS_MAX,1)} V, so the terminal has its own 48 V converter — its mass is in layer 1's Starlink row now, its {n(sy.STARLINK_DCDC_LOSS_W,2)} W loss in this build-up (A-40 closed). The servo supply is rated on `dyn`'s {sy.DYN_ACTUATION_P_PEAK_W:.0f} W peak, not its {sy.DYN_ACTUATION_P_AVG_W:.1f} W mean: {n(sy.DYN_ACTUATION_P_PEAK_W/sy.SERVO_N/sy.SERVO_V,1)} A out of each local regulator and {n(sy.SERVO_PEAK_FEED_W,0)} W on the {sy.SERVO_REMOTE_V:.0f} V feed (R-SYS-2); the regulators cost {n(sy.SERVO_REG_LOSS_STATION_W,2)} W on station ({n(sy.SERVO_REG_IDLE_W,2)} W of it idle) and put the station hotel {sy.R_SYS_16_HOTEL_DELTA_W:+.2f} W above the {sy.SERVO_V:.0f} V rail's {n(sy.HOTEL_STATION_8V_W,2)} W. At the cold corner the air at {n(pd.CRUISE_ALT,0)} m is {n(sy.T_AMB_CRUISE_COLD_C,0)} °C against the terminal's {sy.STARLINK_T_MIN_C:.0f} °C rating; on a bare fairing that is {n(sy.STARLINK_HEATER_COLD_W,0)} W of heater (R-SYS-1), and `env`'s cold box is the answer. The cold rows here carry this build-up plus `env`'s pack film only; `env`'s full corner is {n(sy.ENV_T_ARCTIC_H,2)} h on layer 1's ISA{pd.DT_COLD:+.0f} and {n(sy.ENV_T_ARCTIC_M40_H,2)} h at a static {pd.T_AMB_MIN:+.0f} °C — `env` owns it and its definition.

### 2. Harness and the pack as a system

Runs are Manhattan-routed between layer 1's stations, gauged to the smaller of a {sy.DROP_LIMIT_POWER:.0%} round-trip drop and {sy.J_MAX_A_MM2:.0f} A/mm² bundled, with signal at AWG {sy.AWG_SIGNAL}. The eight heaviest of {len(sy.HARNESS)} runs:

| Run | m | A | AWG | kg |
|---|---:|---:|---:|---:|
{harness_rows}

Total **{n(sy.HARNESS_MASS_KG,3)} kg** over {n(sy.HARNESS_L_TOTAL,1)} m of route (the {sy.SERVO_N} regulators {n(sy.HARNESS_REG_KG,3)} kg included), centroid at x {n(sy.HARNESS_X,3)} m, {n(sy.HARNESS_LOSS_STATION_W,1)} W of I²R at the station load. The servo-power architectures on the same stations and rules:

| Architecture | status | V out of the pod | servo runs + regulators kg | loom kg | station hotel W |
|---|---|---:|---:|---:|---:|
{arch_rows}

The propulsion bus has one owner: `install` (A-45). The loom carries install's cable as built ({n(sy.BUS_OWNER_KG,3)} kg, `HARNESS_BUS_KG`); sys does not size it. As a cross-check only, at R-PD-MOTOR's rating {pd.MOTOR_POWER_FACTOR:.2f} × {pd.MOTOR_I_MAX:.0f} A = {n(sy.BUS_I_RATED_A,1)} A sys's own route and loom rules would take AWG {sy.BUS_CHECK_ROW['awg']} at {sy.BUS_CHECK_ROW['drop']:.2%} drop, {n(sy.BUS_CHECK_KG,3)} kg ({sy.BUS_CHECK_DELTA_KG:+.3f} kg on install's — the double count rev 2's BOM carried); {bus_txt}. The row is one figure for `mass` and `mfg`, nothing subtracted: `HARNESS_MASS_KG` (sys's runs {n(sy.HARNESS_LOOM_KG,3)} + install's bus {n(sy.BUS_OWNER_KG,3)}) + ops's umbilical {n(sy.UMBILICAL_MASS_KG,3)} = **{n(sy.HARNESS_COMPOSED_KG,3)} kg** (`HARNESS_COMPOSED_KG`), {sy.HARNESS_COMPOSED_DELTA_KG:+.3f} kg on layer 1's {n(pd.HARNESS_MASS,3)} kg (R-SYS-14); the R-SYS-16 saving on this aircraft is {n(sy.HARNESS_R_SYS_16_SAVING_KG,3)} kg against the {n(pd.HARNESS_R_SYS_16_SAVING,3)} kg layer 1 took (R-SYS-16).

The pack: a {sy.CELL_MATCH_FRAC:.0%} group mismatch is {n(sy.CELL_MATCH_FRAC*sy.GROUP_AH,2)} Ah, which a {sy.BAL_PASSIVE_A:.2f} A passive balancer needs {n(sy.balance_time_h(sy.BAL_PASSIVE_A),1)} h to bleed against a {n(sy.CHARGE['t'],1)} h charge — **active balancing is required** (R-SYS-3). The {sy.V_CELL_CUT_SOFT:.1f} V cut is a loaded-voltage cut: the IR drop strands {sy.cutoff_capacity_loss(sy.I_CRUISE_CELL_A)[1]:.1%} at cruise and {sy.cutoff_capacity_loss(sy.I_CLIMB_CELL_A, sy.R_COLD_FACTOR)[1]:.1%} in a climb at the +{sy.T_CHARGE_MIN_C:.0f} °C floor, so the cut is taken on IR-compensated voltage (R-SYS-4). SOC on a silicon-anode cell whose OCV curve is unpublished: coulomb counting is worth {sy.SOC['cc']:.2%} of capacity over the sortie, a knee-voltage backstop {sy.SOC['v_low']:.1%}, a mid-band voltage estimate {sy.SOC['v_mid']:.0%} — the estimator is a counter re-zeroed at full charge, and R-SYS-5 measures the curve. Field charging: {n(sy.E_USABLE_WH/1000,2)} kWh usable takes **{n(sy.CHARGE['t'],1)} h on a {sy.CHARGER_P_W/1000:.1f} kW charger** ({n(sy.CHARGE['E_ac'],0)} Wh AC, {n(sy.CHARGE['fuel'],1)} L of petrol on a small genset), {n(sy.CHARGE_BIG['t'],1)} h on {sy.CHARGER_P_BIG_W/1000:.0f} kW; one aircraft cycles at least {sy.PACKS_FOR_CONTINUOUS} packs and the field kit carries {sy.PACKS_FIELD} (`{sy.SIB_SOURCES['packs']}`, A-33), and nothing charges below +{sy.T_CHARGE_MIN_C:.0f} °C cell temperature (R-SYS-6).

### 3. Links

| Climate | el ° | clear-air gain dB | rain, ground dB | rain, aircraft dB | total gain dB |
|---|---:|---:|---:|---:|---:|
{sl_rows}

Doppler at {n(sy.V_CRUISE_TAS,1)} m/s is {n(sy.DOPPLER_AC_HZ,0)} Hz against the satellite's {n(sy.DOPPLER_SAT_HZ/1000,0)} kHz — trivial. The array's {sy.SL_SCAN_HALF_DEG:.0f}° half-cone clears the wing in level flight (crest at {n(sy.wing_shadow()[0],1)}°) but a {sy.EL_MIN_DEG:.0f}° satellite on the high-wing side leaves it above {sy.BANK_LIMIT_SL_DEG:.0f}° of bank: orbit radius ≥ {n(sy.ORBIT_R_AT_BANK_LIMIT,0)} m, or a tilted mount (R-SYS-7). The uplink need is {n(sy.UPLINK_NEED_MBPS,1)} Mbit/s against {sy.SL_UPLINK_MBPS:.0f} sustained (R-SYS-8).

C2 at {sy.F_C2_HZ/1e6:.0f} MHz, {sy.C2_TX_RF_W:.0f} W into a {sy.G_AC_DBI:.0f} dBi mast to a {sy.G_GCS_DBI:.0f} dBi GCS: the radio horizon from {n(pd.H_AGL_DESIGN,0)} m AGL is {n(sy.D_HORIZON_GCS/1000,0)} km, the {sy.FADE_MARGIN_DB:.0f} dB fade rule holds to **{n(sy.C2_RANGE_M/1000,0)} km**; the relay-down to a {sy.H_LOW_UAV_AGL:.0f} m AGL client holds to {n(sy.RELAY_RANGE_M/1000,0)} km dipole-to-dipole. EMCON buffer-and-burst cuts emission time from {b0['duty']:.1%} to {b2['duty']:.2%} of the sortie for {b0['P_mean']-b2['P_mean']:+.2f} W — the cost is not energy but sensitivity: at {sy.BURST_RATES_BPS[2]/1e6:.0f} Mbit/s the same watt reaches {n(b2['rng']/1000,0)} km, not {n(sy.C2_RANGE_M/1000,0)}.

### 4. Aeroservoelastic

Roll break {n(sy.ROLL_BREAK_RAD_S,1)} rad/s (τ_R {n(sy.ROLL_TAU_S,3)} s, I_xx {n(sy.DYN_I_XX,2)} kg m², `{sy.SIB_SOURCES['tau_r']}`; the sum over `pd.MASS_ITEMS` here gives {n(sy.I_XX_PLACEHOLDER,2)}). Structural modes from `flutter` (A-34): wing {n(sy.WING_F1_HZ,2)} Hz (`{sy.SIB_SOURCES['wing_f1']}`), boom with the tail on it {n(sy.BOOM_F1_LOADED_HZ,2)} Hz (`{sy.SIB_SOURCES['boom_f1']}`) — against v1's placeholders of {n(sy.WING_F1_ANTI_HZ,2)} Hz (Rayleigh, antisymmetric) and {n(sy.BOOM_F1_HZ,1)} Hz (`sd`'s bare tube). The crossover ceiling f_struct/{sy.XOVER_RULE:.0f} {'falls' if sy.WC_CEILING_RAD_S < sy.WC_CEILING_PLACEHOLDER_RAD_S else 'rises'} from {n(sy.WC_CEILING_PLACEHOLDER_RAD_S,1)} to **{n(sy.WC_CEILING_RAD_S,1)} rad/s**.

| Loop | ω_c rad/s | PM ° | GM dB | gain at f1 dB |
|---|---:|---:|---:|---:|
{ase_rows}

With the wing mode fixed at its nominal {n(sy.WING_F1_HZ,2)} Hz, v1's rule admitted {n(sy.WC_NOMINAL_MODE_RAD_S,1)} rad/s; that figure is superseded (A-49). The band-consistent construction — `fcs`'s, on this file's one-mode loop — holds |L| ≤ −{sy.GM_STRUCT_DB:.0f} dB over {sy.STRUCT_WIN[0]}–{sy.STRUCT_WIN[1]} f with the mode at both edges and the centre of the band, one {sy.NOTCH_DEPTH_DB:.0f} dB notch of searched width, ≤ {sy.NOTCH_PHASE_BUDGET_DEG:.0f}° of notch phase at crossover:

| band | Hz | notch ζ_p | K_max | ω_c rad/s | notch phase ° |
|---|---|---:|---:|---:|---:|
{band_rows}

On flutter's band {'no notch width leaves the roll-rate loop a crossover' if not sy.WC_FLUTTER_BAND_RAD_S else 'the admissible crossover is ' + n(sy.WC_FLUTTER_BAND_RAD_S,2) + ' rad/s'}; on the post-GVT band it is {n(sy.WC_GVT_BAND_RAD_S,2)} rad/s. `WC_MAX_OK` = **{n(wc_ok,2)} rad/s** ({sy.WC_MAX_OK_SRC}), {n(wc_ok/sy.ROLL_BREAK_RAD_S,2)}× the roll break{': the loop is a rate damper' if wc_ok < sy.ROLL_BREAK_RAD_S else ''}, and the design crossover with the f_struct rule is **{n(sy.WC_DESIGN_RAD_S,2)} rad/s** — the {sy.ROLL_CTRL_RULE:.0f}× roll-control rule is {'met' if sy.ROLL_RULE_MET else 'not met'}. This is a cross-check, not a published ceiling: the roll law is `fcs`'s (`fcs.W_TARGET['p']`, full plants, every condition){' and it rests on the GVT — R-FCS-2 / R-SD-GVT-1 is a gate before first flight' if sy.ROLL_LAW_REQUIRES_GVT else ''}. The notch is centred on a GVT-measured frequency (R-SD-GVT-1, R-SYS-9).

### 5. Safety and compliance

| Hazard | rate /FH | class | mitigation | catastrophic /FH |
|---|---:|---|---|---:|
{fha_rows}

Sum {sy.LAMBDA_CAT:.1e}/FH against {sy.OBJ_CAT:.0e}; a drop-tested recovery at {sy.P_CHUTE_FAIL_QUAL:.0e}/deployment gives {sy.LAMBDA_CAT_QUAL:.1e}. Demonstrating {sy.P_CHUTE_FAIL:.0e} with no failures takes {sy.drop_tests_for(sy.P_CHUTE_FAIL)} drops (R-SYS-13). The pack holds {n(sy.E_NOM_WH/1000,2)} kWh, {n(sy.TR_HEAT_MJ,0)} MJ of heat in a full runaway (R-SYS-10).

| ID | owner | status | statement |
|---|---|---|---|
{req_rows}

**{len(sy.REQUIREMENTS)} requirements** — {", ".join(f"{k} {v}" for k, v in sy.REQ_COUNT.items())}; layers 1-2 print {len(sy.L12_IDS)} distinct IDs and every one is in the matrix (asserted in `selfcheck()`).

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
