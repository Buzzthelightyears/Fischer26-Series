#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter ENV.md from fischer26e_env.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_env as env

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter ENV.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        env.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    m0 = env.COLD_MISSIONS[0][3]
    mm = env.COLD_MISSIONS[1][3]
    T_st = env.T_COLD_STATION_C
    T_mtn = env.T_COLD_STATION_MTN_C
    g40 = env.gimbal_case(T_st, pd.CRUISE_ALT, pd.DT_COLD)
    g_mtn = env.gimbal_case(T_mtn, pd.CRUISE_ALT_MAX, pd.DT_COLD)
    g_r2 = env.gimbal_case(env.cruise_ambient(pd.FIELD_ELEV_DESIGN, env.DT_COLD_REV2)[1] - env.T_REF_K,
                           pd.CRUISE_ALT, env.DT_COLD_REV2)
    g_hot_static = env.gimbal_case(pd.T_AMB_MAX, 0.0, env.DT_HOT_DESIGN, static=True, cooldown=True)
    t_iced, t_clean, ic = env.endurance_iced(env.PENALTY_FRAC_EXPOSURE)
    ai = env.anti_ice_power()
    rho_sl = pd.isa(0.0, env.DT_HOT_DESIGN)[0]
    T_air_static = env.pod_air_hot(pd.T_AMB_MAX, 0.0, rho_sl, env.Q_POD_INTERNAL_W, True)[0]
    soak = env.pack_soak_hot(T_air_static)
    tc, tmax, tend, tair = env.pack_mission_hot()
    judged = [r for r in env.CORNER_ROWS_ENVELOPE if not ("icing" in r["label"] and env.PD_REQ_CLEAR_AIR)]
    fails = [r for r in judged if not r["met"]]
    ga = env.grease_case(env.GREASE_ADOPTED, env.GIMBAL_T_MIN_C)
    g_lith = env.grease_case(list(env.GREASES)[0], pd.T_AMB_MIN)
    rho_h, T_h, mu_h = env.cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)
    V_h = pd.cruise_point(pd.MTOW, rho_h, mu_h)[0]
    hot_boxed = env.starlink_temperature(T_h, V_h, rho_h, env.STARLINK_BOX_T)[0] - env.T_REF_K
    d_haze = env.dust_on_window(pd.T_ONSTATION_REQ)
    rho_40, T_40, mu_40 = env.cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)
    V_40 = pd.cruise_point(pd.MTOW, rho_40, mu_40)[0]
    sl_bare_rise = env.starlink_temperature(T_40, V_40, rho_40, 0.0)[0] - T_40

    cold_rows = "\n".join(
        f"| {lbl} | {env.cruise_ambient(hf, dT)[1] - env.T_REF_K:+.0f} | {m['P_station']:.1f} | {m['E_total']:.0f} | "
        f"{pd.endurance_at(hf, dT)[0]:.2f} | {m['t_station']:.2f} | "
        f"{env.endurance_fallback(hf, dT, env.HOTEL_W + mf['P_extra_station']):.2f} |"
        for (lbl, hf, dT, m), (_, _, _, mf) in zip(env.COLD_MISSIONS, env.COLD_MISSIONS_FB))
    trade_rows = "\n".join(
        f"| {r['t'] * 1000:.0f} | {r['P_st']:.1f} | {r['E']:.0f} | {r['m_energy']:.3f} | {r['m_foam']:.3f} | "
        f"{r['m_total']:.3f} | {'yes' if r['fits'] else 'no'} |" for r in env.INS_TRADE_ROWS)
    ice_rows = "\n".join(
        f"| {r['name']} | {r['D'] * 1000:.1f} | {r['E']:.2f} | {r['mdot'] * 3600 * 1000:.0f} |" for r in env.ICING["rows"])
    def cflag(r):
        if r["sensitivity"]:
            return "sensitivity"
        if "icing" in r["label"] and env.PD_REQ_CLEAR_AIR:
            return "in cloud — outside the clear-air requirement"
        return "met" if r["met"] else "FAILED"
    corner_rows = "\n".join(
        f"| {r['label']} | {r['T_C']:+.0f} | {r['extra']:.1f} | {r['t0']:.2f} | **{r['t_env']:.2f}** | {r['t_fb']:.2f} | "
        f"{cflag(r)}{(' — ' + r['note']) if r['note'] else ''} |" for r in env.CORNER_ROWS)
    cryo_rows = "\n".join(
        f"| {c['T_amb']:+.0f} | {c['T_rej']:+.0f} | {c['Q_load']:.2f} | {c['cop']:.3f} | {c['P_in']:.1f} | {c['delta']:+.1f} | {t / 60:.1f} |"
        for c, t in ((env.CRYO_AT_M40, env.CRYO_COOLDOWN_M40_S), (env.CRYO_AT_REF, env.CRYO_COOLDOWN_REF_S),
                     (env.CRYO_AT_P50, env.CRYO_COOLDOWN_P50_S)))
    mass_rows = "\n".join(f"| {a} | {b:+.3f} | {c} |" for a, b, c in env.ENV_MASS_ROWS)
    req = pd.T_ONSTATION_REQ
    r7 = env.R_ENV_7
    def verdict(t):
        return "met" if t >= req else "**fails**"
    defn_rows = "\n".join(
        f"| {lbl} | {t:.2f} | {t - req:+.2f} | {v} |" for lbl, t, v in (
            (f"adopted corner: {T_st:+.0f} °C static at {pd.CRUISE_ALT:,.0f} m, 500 m field", env.T_ARCTIC_WITH_HEATER_H,
             verdict(env.T_ARCTIC_WITH_HEATER_H)),
            (f"mountain station in the same air: {T_mtn:+.0f} °C at {pd.CRUISE_ALT_MAX:,.0f} m", env.T_ARCTIC_MTN_WITH_HEATER_H,
             verdict(env.T_ARCTIC_MTN_WITH_HEATER_H)),
            (f"iced, {env.T_ICING_C:+.0f} °C in cloud", env.T_ICING_H,
             "consequence — the requirement is in clear air" if env.PD_REQ_CLEAR_AIR else verdict(env.T_ICING_H)),
            (f"sensitivity: rev-2 ISA{env.DT_COLD_REV2:+.0f}, 500 m field", env.T_ARCTIC_REV2_WITH_HEATER_H, "not a verdict"),
            (f"sensitivity: rev-2 ISA{env.DT_COLD_REV2:+.0f}, 1,500 m field", env.T_ARCTIC_REV2_MTN_WITH_HEATER_H, "not a verdict")))
    heater_rows = "\n".join(f"| {nm} | {w:.1f} |" for nm, w in env.ARCTIC_ITEMS.items())
    bay_rows = "\n".join(
        f"| {t * 1000:.0f}{' (adopted)' if abs(t - env.BAY_FOAM_T) < 1e-9 else ''} | {env.bay_ua(t):.3f} | "
        f"{env.bay_flight(env.BAY_FLIGHT_CASES[0][1], t)['T_free'] - env.T_REF_K:.1f} | "
        f"{env.bay_flight(env.BAY_FLIGHT_CASES[1][1], t)['T_free'] - env.T_REF_K:.1f} | "
        f"{max(env.bay_flight(T, t)['heater'] for _l, T in env.BAY_FLIGHT_CASES):.1f} | "
        f"{env.BAY_POD_AIR_HOT_FLIGHT_C + env.BAY_P_W / env.bay_ua(t):.0f} | "
        f"{env.bay_warmup_power_for(env.BAY_WARMUP_TARGET_MIN * 60.0, t):.1f} | {env.bay_foam_kg(t):.3f} |"
        for t in env.BAY_T_GRID)

    md = f"""<a id="fischer26e-env"></a>
<!-- page: /chapters/fischer26e-environment.html | slug: fischer26e-environment -->

```yaml
id: "F.E-ENV"
title: Fischer 26E — Environment: Cold Soak, Hot Day, Icing
cluster: FISCHER26
source: /chapters/fischer26e-environment.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-INSTALL", "F.7E"]
related: ["F.E-PROP", "F.E-SYS", "F.E-OPS", "F.E-ISR"]
influences: ["F.E-MASS", "F.E-OPS", "F.E-SYS", "F.E-ISR"]
status: reference
trl: 2
```

## Fischer 26E — Environment: Cold Soak, Hot Day, Icing

*Source page:* `/chapters/fischer26e-environment.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-ENV

*Summary:* The pack as a lumped capacitance in the pod at the cold corners, the heater film it needs and the on-station time WITH that heater; the cryocooler, the turret, its bearing grease, the servos and the Starlink Mini at −40 °C; the pitot probe and the wing in FAR 25 Appendix C icing; the +50 °C Sahel soak, the pack's allowable and dust on the window; and every corner of the envelope with its environmental load against the {pd.T_ONSTATION_REQ:.1f} h requirement on layer 1's adopted cold corner — {pd.T_AMB_MIN:+.0f} °C static at the station altitude in flight, {pd.T_AMB_MIN:+.0f} °C at the field for the ground soak (revision 3, A-25); rev 2's ISA{env.DT_COLD_REV2:+.0f} reading survives as a sensitivity. The icing limit R-ENV-7 is exported as data (`env.R_ENV_7`, `env.OPERATING_LIMITS`, `env.R_ENV7_BAND_C`) for `ops`; layer 1 states the requirement in clear air (A-24). Computed by `fischer26e_env.py`, which imports layers 1–2 and the `install` module ({'found' if env.HAVE_INSTALL else 'not found — placeholders carried'}); this page is generated from it. Closes R-PD-PACK-T and R-PD-SL-T.

> **KEY TAKEAWAY:** On the re-sized {n(pd.MTOW)} kg aircraft and its {req:.1f} h requirement, the cold corner is now **defined by layer 1**: {pd.T_AMB_MIN:+.0f} °C static air at the {pd.CRUISE_ALT:,.0f} m station in flight (`pd.DT_COLD`, ISA{pd.DT_COLD:+.2f}), {pd.T_AMB_MIN:+.0f} °C at the {pd.FIELD_ELEV_DESIGN:,.0f} m field for the ground soak (`pd.DT_COLD_GROUND`). Layer 1's arctic figure of {n(env.T_ARCTIC_NO_HEATER_H)} h, printed without the heater energy, becomes **{n(env.T_ARCTIC_WITH_HEATER_H)} h** ({verdict(env.T_ARCTIC_WITH_HEATER_H)}, {env.T_ARCTIC_WITH_HEATER_H - req:+.2f} h) once the pack film ({n(m0['P_station'], 1)} W), the turret hold heater ({n(g40['heater'], 1)} W), the heated probe, the grease drag and the cold I²R — **{n(env.ARCTIC_ENV_W, 1)} W** in all — are charged. The mountain station in the same air ({T_mtn:+.0f} °C at {pd.CRUISE_ALT_MAX:,.0f} m, {n(env.ARCTIC_MTN_ENV_W, 1)} W) holds **{n(env.T_ARCTIC_MTN_WITH_HEATER_H)} h** ({verdict(env.T_ARCTIC_MTN_WITH_HEATER_H)}){'' if env.COLD_VERDICT_MTN else ': layer 1 withdraws that case or accepts it'}. Rev 2's ISA{env.DT_COLD_REV2:+.0f} reading is kept only as a sensitivity ({n(env.T_ARCTIC_REV2_WITH_HEATER_H)} h). On the ground the Si-anode baseline **cannot self-heat from {pd.T_AMB_MIN:+.0f} °C** (rated to {pd.BASELINE_CELL['T_min_dis']:.0f} °C) and the turret electronics are rated to {env.GIMBAL_T_MIN_C:+.0f} °C: **ground power of {n(env.GROUND_POWER_W, 0)} W** ({n(env.P_FILM_W, 0)} W pack film for {n(env.WARMUP['t'] / 60, 0)} min + {n(env.P_TURRET_PREHEAT_W, 1)} W turret pre-heat) is a launch prerequisite, and the foam is **volume-limited to {n(env.INS_T_ADOPTED * 1000, 0)} mm** by the bay's width. The Starlink Mini fails its {pd.STARLINK_T_MIN:+.0f} °C rating bare at the cold corner and is held by a {n(env.STARLINK_BOX_T * 1000, 0)} mm foam radome on its own {env.P_STARLINK_W:.0f} W — a kit item that cooks it at {n(hot_boxed, 0)} °C on the Sahel cruise. **Icing**: {n(env.ICING['m_total'] * 3600, 1)} kg/h of rime reaches 1 % chord in {n(env.T_TO_FULL_PENALTY_S / 60, 0)} min, the clean cruise's {pd.CRUISE_VS_MARGIN:.1f} V_s margin collapses to {n(ic['margin_at_clean_V'])} V_s,iced, and the station falls to **{n(t_iced)} h**; {'layer 1 states the requirement in clear air, so that is the published consequence of an inadvertent entry, not a failure of the requirement' if env.PD_REQ_CLEAR_AIR else 'that fails the unqualified requirement'}. Wing anti-ice would need {n(ai['P'], 0)} W — {ai['P'] / pd.P_CRUISE_W:.0%} of cruise power — so the aircraft carries an operating limit instead, **R-ENV-7**: {r7['rule']}; `ops` owns it and `fcs` enforces the {n(r7['v_floor_iced_tas'], 1)} m/s TAS iced speed floor. {len(fails)} of {len(judged)} clear-air corners are below {req:.1f} h with the environment charged{(' (' + ', '.join(r['label'] for r in fails) + ')') if fails else ''}; on the P45B fallback none exceed {n(max(r['t_fb'] for r in env.CORNER_ROWS))} h. The heater row re-derives to {n(env.HEATER_ROW_KG, 3)} kg against layer 1's {n(pd.HEATER_MASS, 3)} kg snapshot ({'converged' if env.HEATER_ROW_CONVERGED else 'differs'}). The hot day is a ground-handling case: the cryocooler cannot be cooled down static at {pd.T_AMB_MAX:+.0f} °C (turret {n(g_hot_static['T_int'], 0)} °C, rejector {n(g_hot_static['T_rej'], 0)} °C against {n(env.CRYO_T_REJ_MAX_C, 0)}), and the sunlit pack reaches its {n(env.T_PACK_LAUNCH_GATE_C, 0)} °C launch gate in {n(soak['t_gate_h'], 1)} h. **Avionics bay (rev 7)**: the Jetson ({env.JETSON_T_MIN_C:+.0f} °C) and the Cube ({env.CUBE_T_MIN_C:+.0f} °C) floors are above the pod air; a {n(env.BAY_FOAM_T * 1000, 0)} mm foam box with a film lining ({n(env.M_BAY_TOTAL * 1000, 0)} g) holds the bay air at {env.BAY_FLIGHT[0][1]['T_free'] - env.T_REF_K:+.0f} °C on its own {env.BAY_P_W:.0f} W (**in-flight heater {n(env.BAY_HEATER_FLIGHT_W, 1)} W**) and warms from the soak in {env.BAY_WARMUP_TARGET_MIN:.0f} min on {n(env.P_BAY_WARMUP_W, 0)} W of ground power; it **does not close hot** ({env.BAY_AIR_HOT_FLIGHT_C:+.0f} °C bay air in the Sahel cruise, R-ENV-12).

### Revision 3: the adopted cold corner and the icing limit

| case, with the environment charged | on station h | vs {req:.1f} h | verdict |
|---|---:|---:|---|
{defn_rows}

Heater powers on station at the adopted corner (on the bus):

| item | W |
|---|---:|
{heater_rows}
| **total** | **{n(env.ARCTIC_ENV_W, 1)}** |

Ground-power prerequisite from the {env.T_SOAK_C:+.0f} °C soak: {'**yes**' if env.GROUND_POWER_REQUIRED else 'no'} — {n(env.GROUND_POWER_W, 0)} W on the umbilical (R-ENV-1).

R-ENV-7 as `ops` imports it: band {r7['t_hi_c']:.0f} to {r7['t_lo_c']:+.0f} °C static in visible moisture; exit within {n(r7['exit_within_min'], 0)} min; iced speed floor {n(r7['v_floor_iced_tas'], 1)} m/s TAS ({n(r7['v_floor_iced_eas'], 1)} EAS); plan {n(r7['t_station_iced_h'])} h after an entry. {'Layer 1 states the requirement in clear air (A-24): the iced figure is its published consequence.' if env.PD_REQ_CLEAR_AIR else 'Layer 1 does not yet qualify the requirement (A-24).'}

### 1. The pack in the cold

A two-node network: cells → foam → enclosure film → pod air → shell film → skin → forced plate over the pod + radiation → ambient. Pack {n(env.BLOCK_L * 1000, 0)} × {n(env.BLOCK_W * 1000, 0)} × {n(env.BLOCK_H * 1000, 0)} mm, {n(env.A_PACK_SURF, 3)} m² of faces, {n(env.C_PACK_J_K / 1000, 1)} kJ/K ({env.PACK_SOURCE}); Biot number {n(env.BIOT_PACK)}. Self-heating {n(env.P_SELF_CRUISE_25C_W, 1)} W at cruise and {n(env.P_SELF_CLIMB_25C_W, 1)} W in the climb at +25 °C, ×{env.R_COLD_FACTOR:.1f} at the +{env.T_SET_PACK_C:.0f} °C floor (assumed); the climb's own I²R exceeds the loss, so the heater energy in the climb is zero and the pack warms.

| foam mm | film on station W | mission heater Wh | as pack kg | foam kg | total kg | fits the bay |
|---:|---:|---:|---:|---:|---:|---|
{trade_rows}

The mass optimum is at {n(min(env.INS_TRADE_ROWS, key=lambda r: r['m_total'])['t'] * 1000, 0)} mm; the bay allows **{n(env.INS_T_ADOPTED * 1000, 0)} mm** (block {n(env.BLOCK_W * 1000, 0)} mm wide in a {n(pd.volume_closure()['W_in'] * 1000, 0)} mm bay), so the insulation is volume-limited: UA {n(env.UA_INS_ADOPTED, 3)} W/K, time constant {n(env.TAU_PACK_H, 1)} h. An aerogel blanket at the same thickness gives {n(env.AEROGEL_MISSION['E_total'], 0)} Wh and {n(env.AEROGEL_M_TOTAL, 3)} kg total against the foam's {n(env.INS_TRADE_BEST['m_total'], 3)} kg. Warm-up from the {env.T_SOAK_C:+.0f} °C ground soak (`pd.DT_COLD_GROUND`) in {n(env.WARMUP_TARGET_MIN, 0)} min needs a **{n(env.P_FILM_W, 0)} W** film ({n(env.WARMUP['W_m2'] / 1e4, 2)} W/cm², {n(env.WARMUP['E_wh'], 0)} Wh from the umbilical, peak {n(env.WARMUP['rate'])} K/min against a {env.RATE_MAX_K_MIN:.0f} K/min ceiling); once warm the static hold costs {n(env.P_HOLD_STATIC_W, 1)} W and {env.HOLD_UNPOWERED_MIN:.0f} min unpowered on the rail costs {n(env.HOLD_DROP_K)} K.

| cold case | ambient °C | film on station W | heater Wh, mission | layer 1, no heater h | **with heater h** | P45B, same basis h |
|---|---:|---:|---:|---:|---:|---:|
{cold_rows}

The on-station time with the heater is `pd.endurance_at(hotel=…)` with the station-phase environmental load added to the hotel; the P45B column is layer 1's same-mass fallback pack on the same construction. Neither cell publishes its 0.2 C capacity at +{env.T_SET_PACK_C:.0f} °C; R-ENV-2 measures it.

### 2. Cryocooler, turret, grease, servos

The cooler is a Carnot-fraction machine (η {env.CRYO_ETA_CARNOT:.2f}, {env.CRYO_T_COLD_K:.0f} K cold end, rejector ambient +{env.CRYO_DT_REJ_K:.0f} K) calibrated to layer 1's {env.P_CRYO_STEADY_W:.0f} W at +{env.CRYO_T_REF_C:.0f} °C: cold load {n(env.Q_CRYO_LOAD_REF_W)} W, of which {env.CRYO_PAR_FRAC:.0%} parasitic.

| ambient °C | rejector °C | cold load W | COP | input W | vs table W | cool-down min |
|---:|---:|---:|---:|---:|---:|---:|
{cryo_rows}

At cold the cooler draws less and cools faster; the cold costs are heaters. The turret ({n(pd.GIMBAL_D * 1000, 0)} mm, {pd.GIMBAL_EXPOSED:.0%} in the stream) sits at {n(g40['T_int'], 0)} °C on its own {n(g40['Q'], 0)} W at the adopted {T_st:+.0f} °C corner against its {env.GIMBAL_T_MIN_C:+.0f} °C class rating: a **{n(g40['heater'], 1)} W hold heater** ({n(g_mtn['heater'], 1)} W at the mountain station; the rev-2 ISA{env.DT_COLD_REV2:+.0f} sensitivity would need {n(g_r2['heater'], 0)} W). Soaked unpowered at {env.T_SOAK_C:+.0f} °C on the ground it is pre-heated to its rating on {n(env.P_TURRET_PREHEAT_W, 1)} W before power-on. Static at +50 °C a {env.P_CRYO_COOLDOWN_W:.0f} W cool-down puts the turret at {n(g_hot_static['T_int'], 0)} °C — R-ENV-3, forced air or shade. Bearing grease by Walther/Palmgren at {env.GIMBAL_BEARING_RPM:.0f} rpm: a general lithium grease is {n(g_lith['torque_ratio'], 0)}× its warm torque at −40 °C and the axis stalls; the adopted {env.GREASE_ADOPTED} costs {n(ga['P_extra'], 1)} W with the turret held at {env.GIMBAL_T_MIN_C:+.0f} °C (R-ENV-4). Servos: the {env.SERVO_T_MIN_CLASS_C:+.0f} °C class will not do on the booms; R-ENV-5 asks for {env.SERVO_T_MIN_MIL_C:+.0f} °C-rated units, chamber-proven.

### 3. Starlink Mini — R-PD-SL-T

Bare on the dorsal fairing at cruise speed the terminal's own {env.P_STARLINK_W:.0f} W holds it only {n(sl_bare_rise, 0)} K above the {T_st:+.0f} °C station air, below its {pd.STARLINK_T_MIN:+.0f} °C rating at the cold corner. A **{n(env.STARLINK_BOX_T * 1000, 0)} mm closed-cell PE foam radome** over the top and edges ({n(env.M_STARLINK_BOX, 3)} kg, {n(env.rf_loss_db(env.STARLINK_BOX_T), 4)} dB RF loss) holds it above {pd.STARLINK_T_MIN + env.SL_MARGIN_K:+.0f} °C at the coldest adopted station ({T_mtn:+.0f} °C) with no heater and no power. It is a kit item: boxed on the ISA+{pd.DT_HOT:.0f} cruise the dish sits at {n(hot_boxed, 0)} °C against its +{env.SL_T_MAX_C:.0f} °C limit, and the box comes off above a {n(env.SL_BOX_T_AMB_MAX_C, 0)} °C cruise ambient (R-ENV-6).

### 4. Icing

FAR 25 Appendix C continuous maximum at {env.T_ICING_C:+.0f} °C (LWC {env.LWC_CM * 1000:.1f} g/m³, MVD {env.MVD * 1e6:.0f} µm), collection by the Finstad/Langmuir–Blodgett cylinder correlation on each body's leading-edge diameter at {n(env.ICING['V'], 1)} m/s:

| body | LE diameter mm | collection E | catch g/h |
|---|---:|---:|---:|
{ice_rows}
| **total** | | | **{n(env.ICING['m_total'] * 3600 * 1000, 0)}** |

Rime on the wing LE grows {n(env.ICING['thick_rate'] * 60000)} mm/min and reaches 1 % chord in **{n(env.T_TO_FULL_PENALTY_S / 60, 1)} min**; after the stated {env.ICE_EXPOSURE_MIN:.0f} min the aircraft carries {n(env.M_ICE_EXPOSURE)} kg of ice. With the adopted mid-band penalty (C_Lmax −{env.CLMAX_LOSS_ADOPTED:.0%}, CD0 +{env.CD0_RISE_ADOPTED:.0%}) the stall speed rises from {n(ic['Vs_clean'])} to {n(ic['Vs_iced'])} m/s, the clean cruise is {n(ic['margin_at_clean_V'])} V_s,iced — the {pd.CRUISE_VS_MARGIN:.1f} margin is {'gone' if ic['margin_at_clean_V'] < pd.CRUISE_VS_MARGIN else 'kept'} — and holding {pd.CRUISE_VS_MARGIN:.1f} V_s,iced ({n(ic['V'])} m/s TAS) costs {n(ic['P'], 0)} W against {n(ic['P_clean'], 0)} W clean: **{n(t_iced)} h on station** ({n(env.iced_cruise_band(env.CLMAX_LOSS_BAND[0], env.CD0_RISE_BAND[0])['t'])}–{n(env.iced_cruise_band(env.CLMAX_LOSS_BAND[1], env.CD0_RISE_BAND[1])['t'])} h across the band). Running-wet anti-ice on the wing and tail leading edges needs {n(ai['P'], 0)} W ({ai['P'] / pd.P_CRUISE_W:.0%} of cruise); evaporative {n(env.anti_ice_power(evaporative=True)['P'], 0)} W. The aircraft cannot carry it. **R-ENV-7**: {r7['rule']}, exit within {n(env.T_TO_FULL_PENALTY_S / 60, 0)} min, speed floor {pd.CRUISE_VS_MARGIN:.1f} V_s,iced; the probe ({n(env.P_PITOT_ICING_W, 0)} W dry) and the window are heated. Total air temperature at cruise is {n(env.TAT_CRUISE[2])} K above static: no ram heating to lean on.

### 5. Hot day

ISA+{pd.DT_HOT:.0f}: +50 °C at sea level, {n(T_h - env.T_REF_K, 0)} °C at 3,700 m; density-altitude endurance is layer 1's ({n(pd.endurance_at(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[0])} h, {n(pd.endurance_at(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0])} h hot-and-high). With {env.G_SOLAR:.0f} W/m² on a skin of absorptivity {env.ALPHA_SKIN:.2f} the static pod air reaches {n(T_air_static, 0)} °C and the pack (τ {n(soak['tau_h'], 1)} h) reaches the {env.T_PACK_LAUNCH_GATE_C:+.0f} °C launch gate in {n(soak['t_gate_h'], 1)} h and the cell's {env.T_CELL_MAX_C:+.0f} °C limit in {n(soak['t_limit_h'], 1)} h; from the gate a sortie peaks at {n(tmax, 1)} °C (R-ENV-8: shade, and a BMS gate). The ESC's hot-day derate is `install`'s and is cited in the listing. Dust on the {n(env.WINDOW_D * 1000, 0)} mm window: {n(d_haze['mg_cm2'])} mg/cm² over a {pd.T_ONSTATION_REQ:.0f} h haze sortie, a monolayer obscuration of {d_haze['coverage']:.0%} as an upper bound (R-ENV-9).

### 6. The corners

| corner | °C | env load W | layer 1 h | **with env h** | P45B h | vs {pd.T_ONSTATION_REQ:.1f} h |
|---|---:|---:|---:|---:|---:|---|
{corner_rows}

The cryocooler's saving at cold is not banked (its 25 W is a table figure); only an excess over the table is charged.

### 6a. The avionics bay at cold (revision 7)

The verification pass (`research/r6`) found three component floors above the {pd.T_AMB_MIN:+.0f} °C envelope: the Jetson Orin Nano module {env.JETSON_T_MIN_C:+.0f} °C, the Cube Orange+ {env.CUBE_T_MIN_C:+.0f} °C, the Starlink Mini {pd.STARLINK_T_MIN:+.0f} °C (handled by the radome box, section 3). The pod air is {env.BAY_FLIGHT_CASES[0][1] - env.T_REF_K:+.1f} °C on station at the adopted corner ({env.BAY_FLIGHT_CASES[1][1] - env.T_REF_K:+.1f} °C at the mountain station), below both. The operator's decision is budget heaters, no parts change: a **{env.BAY_FOAM_T * 1000:.0f} mm foam box** ({env.BAY_OUTER_M[0] * 1000:.0f} × {env.BAY_OUTER_M[1] * 1000:.0f} × {env.BAY_OUTER_M[2] * 1000:.0f} mm outside) with a polyimide film lining the inside faces ({env.M_BAY_FILM * 1000:.0f} g) around the two, `pd.JETSON_MASS` + `pd.FC_MASS` = {n(env.BAY_M_PARTS, 3)} kg, the controller already in the heater row.

* **In flight** the bay's own {env.BAY_P_W:.0f} W (`P_JETSON_W` + `P_FC_W`) through UA {n(env.BAY_UA, 3)} W/K lifts its air to {env.BAY_FLIGHT[0][1]['T_free'] - env.T_REF_K:+.0f} °C at the adopted corner and {env.BAY_FLIGHT[1][1]['T_free'] - env.T_REF_K:+.0f} °C at the mountain station, against a {env.T_BAY_MIN_C:+.0f} °C floor ({env.BAY_BINDING[0]} {env.BAY_BINDING[1]:+.0f} °C + {env.BAY_MARGIN_K:.0f} K, ASSUMED): **in-flight heater {n(env.BAY_HEATER_FLIGHT_W, 1)} W**, nothing is added to the hotel. The thermostat and film stay fitted for the Jetson-down fault ({n(env.BAY_FAULT_HEATER_W, 1)} W).
* **The floor does not size the foam; the ceiling does.** The bare box already gives {n(env.bay_ua(0.0), 3)} W/K against the {n(env.BAY_UA_MAX_FLIGHT, 3)} W/K the floor allows, and a closed bay around {env.BAY_P_W:.0f} W runs warm: the wall is the thinnest buildable ({env.BAY_FOAM_T * 1000:.0f} mm) and the adopted corner sits {n(env.T_BAY_MAX_C - (env.BAY_FLIGHT[0][1]['T_free'] - env.T_REF_K), 1)} K under the {env.T_BAY_MAX_C:+.0f} °C ceiling.
* **On the ground**, from the {env.T_SOAK_C:+.0f} °C soak on the umbilical with the avionics off, {n(env.P_BAY_WARMUP_W, 1)} W of film brings the parts (lumped, {n(env.C_BAY_J_K, 0)} J/K) to {env.T_BAY_MIN_C:+.0f} °C in {env.BAY_WARMUP_TARGET_MIN:.0f} min ({n(env.BAY_WARMUP['E_wh'], 1)} Wh, parts' rate {n(env.BAY_WARMUP['rate'], 2)} K/min), in parallel with the pack; the umbilical carries {n(env.GROUND_POWER_WITH_BAY_W, 0)} W in all.
* **Mass** {n(env.M_BAY_TOTAL, 3)} kg: foam {n(env.BAY_M_FOAM, 3)} + film {n(env.M_BAY_FILM, 3)}, always fitted, so `pd.HEATER_MASS` carries it ({n(pd.HEATER_MASS, 4)} kg).
* **It does not close on the hot side (R-ENV-12).** In the {pd.T_AMB_MAX:+.0f} °C day's cruise ({n(env.BAY_POD_AIR_HOT_FLIGHT_C, 0)} °C pod air) the closed bay's air is {env.BAY_AIR_HOT_FLIGHT_C:+.0f} °C against the Cube's {env.CUBE_T_MAX_C:+.0f} °C: a switched path of {n(env.BAY_UA_OPEN_REQ, 2)} W/K, {n(env.BAY_UA_OPEN_REQ / env.BAY_UA, 1)}× the closed bay, is needed, and is not sized here.

| foam mm | UA W/K | bay air, adopted °C | bay air, mountain °C | heater W | hot-day cruise air °C | warm-up W | foam kg |
|---|---:|---:|---:|---:|---:|---:|---:|
{bay_rows}

### 7. Mass against layer 1's heater row

| item | kg | basis |
|---|---:|---|
{mass_rows}

Always-fitted {n(env.M_ENV_ALWAYS_FITTED, 3)} kg against layer 1's {n(pd.HEATER_MASS, 3)} kg row ({n(env.ENV_MASS_DELTA_L1, 3)} kg); the pack film and foam sit in `install`'s pack module, so `mass` takes {n(env.HEATER_ROW_DELTA_KG, 3)} kg on the heater row and {n(env.FOAM_MASS_DELTA, 3)} kg on the foam row. The Starlink box ({n(env.M_STARLINK_BOX, 3)} kg) is fitted per theatre.

### Calculator listing

```
{listing}
```
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
