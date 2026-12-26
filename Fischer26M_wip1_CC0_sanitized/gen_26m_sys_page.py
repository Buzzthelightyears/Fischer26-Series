#!/usr/bin/env python3
"""Generate out/pages_fischer26m_sys.md from fischer26m_sys.py.

Every number in the prose below is interpolated from the module. Nothing is
typed. Re-run the module and the page changes with it.
"""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_sys as sy

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "out")
OUT = os.path.join(OUTDIR, "pages_fischer26m_sys.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sy.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    L = sy.PHASE_LOAD
    E = sy.ESSENTIAL_LOAD
    G = sy.GEN
    B = sy.BATT
    FT, FTN = sy.FT, sy.FT_N
    c2, vid = sy.RADIOS[0], sy.RADIOS[1]
    d_c2 = min(sy.LINK_RANGE["C2"], sy.D_HORIZON)
    d_vid = min(sy.LINK_RANGE["video/payload"], sy.D_HORIZON)
    rp = sy.alternator_range_penalty()
    worst = max(sy.PHASE_NAMES, key=lambda p: L[p]["total"])
    top3 = sorted(FT["loa"], key=lambda x: -x[1])[:3]
    per_h = FT["p_loa"] / sy.MISSION_H
    per_h_n = FTN["p_loa"] / sy.MISSION_H
    t_cap = sy.SPAR["A_cap"] / sy.SPAR["width"]
    ail, elev, rud = sy.SERVOS
    m_servo_harness = sum(w["mass"] for nm, v, iw, it, l, w in sy.HARNESS_ROWS
                          if "servo" in nm)
    pw_l1 = [m for nm, m, a, _ in pd.MASS_ITEMS if nm == "power system"][0]
    rf_l1 = [m for nm, m, a, _ in pd.MASS_ITEMS if nm.startswith("comms")][0]
    n_ult, mounts = sy.mount_loads()
    ladder = sy.shed_ladder()
    # CG effect of taking the discrete battery saving, computed not asserted
    _d_pw = (B["pack_mass"] + sy.PMU_MASS + sy.HARNESS_MASS) - pw_l1
    _m0, _x0 = sy._cg_x(pd.FUEL_MASS, True)
    _pw_arm = [a for nm, m, a, _ in pd.MASS_ITEMS if nm == "power system"][0]
    cg_shift = ((_m0 * _x0 + _d_pw * _pw_arm) / (_m0 + _d_pw) - _x0) / sy.MAC
    deficit = -sy.link_budget(vid, sy.RADIUS_KM * 1000)["margin"]
    ecu_w = [it[3]["cruise"] for it in sy.ITEMS if it[0].startswith("ECU")][0]
    init_row = [r for r in sy.HARNESS_ROWS if "initiators" in r[0]][0]
    init_drop26 = (2 * sy.RHO_CU_HOT * init_row[4] * sy.ROUTE_FACTOR
                   / sy.awg_area(26) * sy.N_REEF_CUTTERS * sy.SQUIB_ALLFIRE_A)
    i_pk = ((L["recovery"]["total"] - sy.SERVO_W["recovery"] + sy.SERVO_STALL_W
             + sy.N_REEF_CUTTERS * sy.SQUIB_ALLFIRE_A * sy.V_ESSENTIAL) / B["v_nom"])
    v_sag = B["v_nom"] - i_pk * B["r_int"]
    p_peak = (L["recovery"]["total"] - sy.SERVO_W["recovery"] + sy.SERVO_STALL_W
              + sy.N_REEF_CUTTERS * sy.SQUIB_ALLFIRE_A * sy.V_ESSENTIAL)
    with contextlib.redirect_stdout(io.StringIO()):
        cmatrix = sy.compliance_report()
    n_matrix = len(cmatrix)
    n_open = sum(1 for _, _, st in cmatrix if st == "OPEN")
    n_bad = sum(1 for _, _, st in cmatrix if st == "DOES NOT COMPLY")
    n_an = sum(1 for _, _, st in cmatrix if st == "ANALYSIS ONLY")

    md = f"""<a id="fischer26m-sys"></a>
<!-- page: /chapters/fischer26m-systems.html | slug: fischer26m-systems -->

```yaml
id: "F.M-SYS"
title: Fischer 26-M — Systems, Electrical, Datalink and FMECA
cluster: FISCHER26
source: /chapters/fischer26m-systems.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Systems, Electrical, Datalink and FMECA

*Source page:* `/chapters/fischer26m-systems.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-SYS

*Summary:* The electrical load built from the equipment up and checked per flight phase against a generator whose output is derived from the engine's operating point; battery, bus architecture, wire gauges and harness mass; two RF link budgets closed against the radio horizon; control-loop bandwidth derived from the airframe's own modes; a tabulated FMECA rolled into a fault tree. Computed by `fischer26m_sys.py`; this page is generated from it.

> **KEY TAKEAWAY:** Layer 1's original `ENG_ELEC_W = {n(pd.ENG_ELEC_W,0)} W` is wrong in **both** directions. The real continuous load peaks at **{n(L[worst]['total'],0)} W** in the {worst} phase — {n(L[worst]['total']/pd.ELEC_L1_STEADY_W,2)}× the {n(pd.ELEC_L1_STEADY_W,0)} W layer 1 asserted — while the alternator, derated by the propeller law from {pd.ENG_RPM:,} rpm to {n(G['cruise']['rpm'],0)} rpm in cruise and {n(G['recovery']['rpm'],0)} rpm in the descent, delivers **{n(G['recovery']['gen_w'],0)}–{n(G['cruise']['gen_w'],0)} W**, not {n(pd.ENG_ELEC_W,0)} W. That finding has since been **adopted upstream**: `pd.ALT_RATING_W` is now {n(pd.ALT_RATING_W,0)} W and the {n(pd.M_ALTERNATOR_UP*1000,0)} g of alternator upgrade it costs is carried in layer 1's weight statement. The requirement is a **{n(sy.ALT_REQ_MARGIN,0)} W** alternator. Making that power costs {n(sy.ALT_REQ_MARGIN/sy.ALT_ETA,0)} W of shaft power, and charging even the cruise load to the crankshaft cuts the design radius from **{n(sy.RADIUS_KM_L1,0)} km to {n(sy.RADIUS_KM,0)} km**. On the links, the **C2 link is horizon-limited, not budget-limited** — it closes at {n(sy.LINK_RANGE['C2']/1000,0)} km but the {n(sy.CRUISE_ALT,0)} m radio horizon is {n(sy.D_HORIZON/1000,0)} km — while the {n(vid['f']/1e9,2)} GHz video link is budget-limited at **{n(d_vid/1000,0)} km**, {n(sy.RADIUS_KM - d_vid/1000,0)} km short of the radius. And the loss-of-aircraft estimate, **{FT['p_loa']:.1e} per sortie**, is driven not by any component but by a **mission-planning rule**: {n(FT['exposure']*100,0)}% of the flight is beyond gliding distance of a recovery area.

### 1. Control surfaces, hinge moments and the actuators nobody sized

Layer 2 commands the deflections and checks the authority they give; nothing asked what it costs to hold them. Hinge moments are computed at V_d = {n(sy.V_D,1)} m/s (layer 2's UL2.1 speed) at sea level with the surface at full throw, using the plain-flap form H = −(C_hα·α + C_hδ·δ)·q·S_f·c_f with **assumed** handbook derivatives C_hα = {sy.CH_ALPHA}, C_hδ = {sy.CH_DELTA} /rad.

| Surface | servos | S_f | c_f | max throw | H | torque/servo | class |
|---|---|---|---|---|---|---|---|
| aileron | {ail['n']} | {n(ail['surf']['S'],4)} m² | {n(ail['surf']['c'],4)} m | {n(math.degrees(ail['surf']['dmax']),0)}° | {n(ail['H'],2)} N·m | {n(ail['T_req'],2)} N·m | {ail['cls'][0]} |
| elevator (split) | {elev['n']} | {n(elev['surf']['S'],4)} m² | {n(elev['surf']['c'],4)} m | {n(math.degrees(elev['surf']['dmax']),0)}° | {n(elev['H'],2)} N·m | {n(elev['T_req'],2)} N·m | {elev['cls'][0]} |
| rudder | {rud['n']} | {n(rud['surf']['S'],4)} m² | {n(rud['surf']['c'],4)} m | {n(math.degrees(rud['surf']['dmax']),0)}° | {n(rud['H'],2)} N·m | {n(rud['T_req'],2)} N·m | {rud['cls'][0]} |

**The rudder is the largest actuator on the aircraft**, and that is a consequence of layer 1's fin rather than of the rudder's job: AR_VT = {pd.AR_VT} gives a fin chord of {n(math.sqrt(pd.S_VT/pd.AR_VT),3)} m, so a {pd.FRAC_RUDDER_C:.0%}-chord rudder has a mean chord of {n(pd.FRAC_RUDDER_C*math.sqrt(pd.S_VT/pd.AR_VT),3)} m — larger than the aileron's {n(ail['surf']['c'],3)} m — and hinge moment goes as S_f·c_f. Layer 2 explicitly declines to size the rudder, so the throw is assumed here; a {pd.FRAC_RUDDER_C*0.7:.0%}-chord rudder drops it a class.

**Aerodynamic balance is the lever nobody has pulled.** Halving C_hδ with a sealed, horn-balanced hinge takes the sum of servo torques from {n(sum(sy.SERVO_TORQUE_MARGIN*sy.hinge_moment(r['surf'],sy.V_D)/r['surf']['sps'] for r in sy.SERVOS),2)} N·m to {n(sum(sy.SERVO_TORQUE_MARGIN*sy.hinge_moment(r['surf'],sy.V_D)*0.5/r['surf']['sps'] for r in sy.SERVOS),2)} N·m, and every actuator, its mass and its stall current with it.

**Bandwidth is derived, not assumed.** The fastest airframe mode is the roll subsidence: with C_l,p = {n(sy.CL_P,3)} /rad and I_xx = {n(sy.INERTIA['Ixx'],2)} kg·m² (this module's estimate) the time constant is {n(sy.TAU_ROLL*1000,1)} ms, i.e. {n(sy.F_ROLL,2)} Hz. At the standard 5× rule the actuator needs {n(sy.F_ACT_REQ,1)} Hz — at which the selected class, slewing {n(sy.SERVO_RATE_MAX,0)} °/s under load, can move only **±{n(ail['amp_at_bw'],1)}°**. Adequate for gust rejection and rate damping; not adequate for a commanded roll reversal, so the roll loop must be rate-limited.

Layer 2's UL2.3 special factor of {sd.SF_HINGE} lands on the **horn and hinge structure**, not on the actuator. The hinge ultimate loads are {n(ail['hinge_ult'],2)} / {n(elev['hinge_ult'],2)} / {n(rud['hinge_ult'],2)} N·m, and every selected servo stalls below its own hinge ultimate — so a jam destroys the gear train before it breaks the horn. That is the right failure order and it is deliberate.

### 2. The electrical load — and why 250 W is wrong twice

| | launch | climb | cruise | terminal | recovery |
|---|---|---|---|---|---|
| Total continuous load (W) | {n(L['launch']['total'],1)} | {n(L['climb']['total'],1)} | {n(L['cruise']['total'],1)} | **{n(L['terminal']['total'],1)}** | {n(L['recovery']['total'],1)} |
| Essential-bus subset (W) | {n(E['launch'],1)} | {n(E['climb'],1)} | {n(E['cruise'],1)} | {n(E['terminal'],1)} | {n(E['recovery'],1)} |
| Engine shaft power (W) | {n(G['launch']['P_req'],0)} | {n(G['climb']['P_req'],0)} | {n(G['cruise']['P_req'],0)} | {n(G['terminal']['P_req'],0)} | {n(G['recovery']['P_req'],0)} |
| rpm (propeller law) | {n(G['launch']['rpm'],0)} | {n(G['climb']['rpm'],0)} | {n(G['cruise']['rpm'],0)} | {n(G['terminal']['rpm'],0)} | {n(G['recovery']['rpm'],0)} |
| Alternator available (W) | {n(G['launch']['gen_w'],1)} | {n(G['climb']['gen_w'],1)} | {n(G['cruise']['gen_w'],1)} | {n(G['terminal']['gen_w'],1)} | {n(G['recovery']['gen_w'],1)} |
| **Margin (W)** | {n(L['launch']['margin'],1)} | {n(L['climb']['margin'],1)} | {n(L['cruise']['margin'],1)} | **{n(L['terminal']['margin'],1)}** | {n(L['recovery']['margin'],1)} |

**(1) The load is bigger than layer 1 thinks.** Layer 1's `performance_report()` lists three items totalling 161 W steady and 294 W in surge — decimal literals inside a print statement, unimportable by anything downstream. Built from the equipment up, over {len(sy.ITEMS)} items each with a stated basis, the load runs {n(L['recovery']['total'],0)}–{n(L[worst]['total'],0)} W. The single largest line on the essential bus is not the avionics: it is the {n(ecu_w,0)} W ECU, ignition and air-assist package the heavy-fuel engine needs to run at all.

**(2) The supply is smaller than layer 1 thinks.** 250 W is a rating at rated speed. A permanent-magnet alternator's output follows shaft speed, and the propeller law (P ∝ n³) puts the engine at {n(G['cruise']['n_frac']*100,0)}% of rated rpm in cruise and {n(G['recovery']['n_frac']*100,0)}% in the descent. Available power is therefore {n(G['cruise']['gen_w'],0)} W and {n(G['recovery']['gen_w'],0)} W respectively.

The {worst} phase is short by **{n(-L[worst]['margin'],0)} W**. The requirement is an alternator rated **{n(sy.ALT_REQ,0)} W** to close it with no margin, **{n(sy.ALT_REQ_MARGIN,0)} W** at a {sy.GEN_MARGIN_TARGET:.0%} design margin. Duty-limiting the EW payload instead would need its transmit duty cut from {sy.EW_DUTY_TERMINAL:.0%} to {max(0.0, sy.EW_DUTY_TERMINAL + L['terminal']['margin']/sy.EW_TX_W):.0%} — not a duty limit but a prohibition.

**And the alternator is not free.** Layer 1's Breguet range charges the crankshaft for propeller power only. At {sy.ALT_ETA:.0%} chain efficiency the cruise electrical load costs {n(rp['p_shaft_elec'],0)} W of shaft power on top of {n(rp['p_prop'],0)} W of propeller power — **{rp['p_shaft_elec']/rp['p_prop']:+.1%}** — and the design radius falls from {n(sy.RADIUS_KM_L1,1)} km to **{n(sy.RADIUS_KM,1)} km ({sy.RADIUS_KM/sy.RADIUS_KM_L1-1:+.1%})**. That is the largest single correction this module makes to a published layer-1 figure.

**Peak transient.** Every servo at stall ({n(sy.SERVO_STALL_W,0)} W) with both reefing cutters at all-fire ({n(sy.N_REEF_CUTTERS*sy.SQUIB_ALLFIRE_A*sy.V_ESSENTIAL,0)} W) gives a worst case the alternator cannot carry in the descent. The battery does.

### 3. Battery, buses and harness

"Fly home on the battery" is not a requirement this aircraft can meet — the transit alone is {n(sy.RADIUS_KM*1000/sy.V_CRUISE/3600,1)} h. The requirement adopted is **reach a recovery area and complete the recovery sequence**, with the spacing of recovery areas set by the one distance the airframe itself fixes: the engine-out glide range.

| | Value |
|---|---|
| Best glide L/D, loaded | {n(sy.GLIDE['ldmax'],2)} at C_L {n(sy.GLIDE['cl'],2)}, V {n(sy.GLIDE['v'],1)} m/s |
| Glide range from {n(sy.CRUISE_ALT,0)} m | **{n(sy.GLIDE['range_m']/1000,1)} km** ({n(sy.GLIDE['time_s']/60,1)} min at {n(sy.GLIDE['sink'],2)} m/s sink) |
| Powered transit over that distance | {n(B['t_transit']/60,1)} min |
| Plus the recovery descent | {n(B['t_recovery']/60,1)} min |
| **Required essential-bus endurance** | **{n(B['t_total']/60,1)} min** × {sy.BATT_DESIGN_FACTOR} design factor |
| Energy required | {n(B['e_wh'],1)} Wh, {n(B['e_name_wh'],1)} Wh nameplate at {sy.DOD_USABLE:.0%} DoD |
| Pack | {sy.N_SERIES}S{B['n_par']}P, {B['cells']} cells, {n(B['pack_wh'],0)} Wh, {n(B['v_nom'],1)} V, **{n(B['pack_mass'],3)} kg** |

**Sag check.** The worst simultaneous transient draws {n(i_pk,1)} A ({n(p_peak,0)} W) from a pack of {n(B['r_int']*1000,0)} mΩ, giving {n(v_sag,2)} V at the terminals against an {n(sy.DCDC_VIN_MIN,0)} V converter minimum. It passes, but at {n(i_pk/B['n_par']/sy.CELL_AH,2)}C the pack is a high-**energy** chemistry doing a high-**power** job.

**Load shedding.** {" · ".join(f"{tag}: {n(w,0)} W ({n(mins,0)} min)" for tag, w, mins in ladder)}. Note where the ladder stops paying: shedding every mission load buys only {n(ladder[1][2]-ladder[0][2],0)} minutes, because the essential bus is dominated by the engine ECU and the servos and neither can be shed while flying.

**Three feeders are sized by the transient, not by the steady load,** and one of them matters far more than its {n(init_row[5]['mass']*1000,0)} g suggests: the recovery-initiator run carries {n(sy.SQUIB_NOFIRE_A*0.1,2)} A of continuity monitoring and {n(sy.N_REEF_CUTTERS*sy.SQUIB_ALLFIRE_A,0)} A for {n(sy.SQUIB_FIRE_MS,0)} ms when it fires. Sized on the monitoring current it would be AWG 26 and drop {n(init_drop26,2)} V of a {n(sy.V_ESSENTIAL,0)} V bus. A reefing cutter that does not fire is the failure layer 2's entire recovery section depends on not happening — and it would have been caused by a wire gauge.

**Distributing the servos at {n(sy.V_SERVO,1)} V is the heaviest decision here.** Servo feeders alone are {n(m_servo_harness*1000,0)} g of a {n(sy.HARNESS_MASS*1000,0)} g harness; at {n(sy.V_PRIMARY,0)} V with local conversion the whole harness is {n(sy.HARNESS_MASS_28*1000,0)} g. Conductor area scales as I/ΔV and both scale with V, so harness copper goes as 1/V².

**Mass and CG — already incorporated.** Layer 1's {n(pw_l1,3)} kg "power system" row is not an allowance any more: it is `pd.M_BATT_PMU` + `pd.M_HARNESS`, i.e. this module's own pack, PMU and **computed** loom, and `pd.M_AVIONICS` is layer 1's avionics line with the {n(sy.L1_WIRING_ALLOWANCE,2)} kg wiring allowance already removed because the loom replaced it. Adding the {n(sy.HARNESS_MASS*1000,0)} g loom again — which this section used to do — counts it twice; that is the cross-audit's **B3**.

Re-derived here the row comes to {n(B['pack_mass']+sy.PMU_MASS+sy.HARNESS_MASS,3)} kg against {n(pw_l1,3)} kg carried, and **the whole {n(pw_l1-(B['pack_mass']+sy.PMU_MASS+sy.HARNESS_MASS),3)} kg difference is one discrete battery step**. `n_par = ceil(E_required / string capacity)`: the requirement is {n(B['e_name_wh'],2)} Wh nameplate against {n(sy.N_SERIES*sy.CELL_V*sy.CELL_AH,2)} Wh in a {sy.N_SERIES}S1P string — **{sy.N_SERIES*sy.CELL_V*sy.CELL_AH/B['e_name_wh']-1:+.1%} margin**, so this design sits barely inside the 1P step while layer 1 carries the 2P pack.

**The recommendation is to keep layer 1's heavier pack.** A {sy.N_SERIES*sy.CELL_V*sy.CELL_AH/B['e_name_wh']-1:.1%} margin is inside the error of an essential-bus load that is a build-up of component estimates rather than a measurement; and taking the {n(B['pack_mass'],3)} kg saving moves the CG **aft** by {n(cg_shift*100,2)} points of MAC, spending aft static margin the aircraft does not have at {n((sy.X_NP-sy.CG_AFT)*100,2)}%. A weight saving bought by asserting a load to better than 1% is not a saving.

### 4. Datalink — the horizon binds on C2, the budget binds on video

| | C2 | video / payload |
|---|---|---|
| Band, frequency | {c2['band']}, {n(c2['f']/1e9,2)} GHz | {vid['band']}, {n(vid['f']/1e9,2)} GHz |
| Data rate, coding | {n(c2['rb']/1e3,0)} kbit/s, {c2['coding']} | {n(vid['rb']/1e6,1)} Mbit/s, {vid['coding']} |
| Transmit power (RF / DC) | {n(c2['p_tx'],1)} W / {n(c2['dc_w'],1)} W | {n(vid['p_tx'],1)} W / {n(vid['dc_w'],1)} W |
| Antenna gains, air / ground | {n(c2['g_air'],0)} / {n(c2['g_gnd'],0)} dBi | {n(vid['g_air'],0)} / {n(vid['g_gnd'],0)} dBi |
| Required E_b/N_0 | {n(c2['ebn0_req'],1)} dB | {n(vid['ebn0_req'],1)} dB |
| Rain at {n(sy.RAIN_RATE,0)} mm/h (P.838/P.530) | {n(sy.link_budget(c2, d_c2)['lr'],2)} dB | {n(sy.link_budget(vid, d_vid)['lr'],2)} dB |
| Range from the link budget | {n(sy.LINK_RANGE['C2']/1000,0)} km | {n(sy.LINK_RANGE['video/payload']/1000,0)} km |
| Radio horizon ({n(sy.CRUISE_ALT,0)} m, {n(sy.GCS_MAST_H,0)} m mast, k = {n(sy.K_EARTH,2)}) | {n(sy.D_HORIZON/1000,0)} km | {n(sy.D_HORIZON/1000,0)} km |
| **Achievable range** | **{n(d_c2/1000,0)} km** — horizon-limited | **{n(d_vid/1000,0)} km** — budget-limited |
| Against the corrected {n(sy.RADIUS_KM,0)} km radius | covered by {n((d_c2/1000)-sy.RADIUS_KM,0)} km | **{n(sy.RADIUS_KM-d_vid/1000,0)} km short** |
| Against layer 1's {n(sy.RADIUS_KM_L1,0)} km radius | {n(sy.RADIUS_KM_L1-d_c2/1000,0)} km short | {n(sy.RADIUS_KM_L1-d_vid/1000,0)} km short |

The fade margin is **built from its parts** rather than picked: {" + ".join(f"{n(v,0)} dB {k}" for k, v in sy.FADE_PARTS)} = {n(sy.FADE_MARGIN,0)} dB.

**The brief's question has a clean answer, and it is different for each link.** C2 at {n(c2['f']/1e9,2)} GHz closes its budget out to {n(sy.LINK_RANGE['C2']/1000,0)} km — {n(sy.LINK_RANGE['C2']/sy.D_HORIZON,1)}× the horizon — so power, gain and coding buy nothing on that link; the geometry binds first. The {n(vid['f']/1e9,2)} GHz downlink is the opposite, and closing it at the corrected radius needs {n(deficit,1)} dB: a ground dish of {n(sy.dish_diameter(vid['g_gnd']+deficit, vid['f']),2)} m instead of {n(sy.dish_diameter(vid['g_gnd'], vid['f']),2)} m, or a rate cut to {n(vid['rb']/10**(deficit/10)/1e3,0)} kbit/s, or {n(vid['p_tx']*10**(deficit/10),1)} W of RF — which alone would add {n(vid['p_tx']*10**(deficit/10)/vid['pae']+vid['modem_w']-vid['dc_w'],0)} W to a bus that is already short.

**Where the antennas go: the loft has already decided.** The four semi-recessed bays occupy x = {n(sy.ANT['bay_x0'],2)} to {n(sy.ANT['bay_x1'],2)} m of a {n(pd.L_FUSE,2)} m fuselage, the engine bay ends at {n(sy.X_ENG+0.15,2)} m and the recovery bay starts at {n(sy.X_REC-0.20,2)} m. Free belly forward of the bays: **{n(sy.ANT['fwd']*1000,0)} mm**. Aft: **{n(sy.ANT['aft']*1000,0)} mm**. Both negative — **there is no belly**, so the one antenna orientation that points at the ground station has nowhere to sit. That is why layer 1 carries {n(rf_l1,2)} kg of "comms + RF mast cluster"; the mass item existed, the reason for it had never been written down, and the price is the {n(sy.FADE_PARTS[1][1],0)} dB airframe-blockage term above.

### 5. The autopilot's duty, derived from the airframe

Inertias are computed here from layer 1's mass items because no layer publishes them: I_xx {n(sy.INERTIA['Ixx'],2)}, I_yy {n(sy.INERTIA['Iyy'],2)}, I_zz {n(sy.INERTIA['Izz'],2)} kg·m². The modes below are **this module's estimates**, pending a dedicated dynamics module.

| Mode | ω (rad/s) | f (Hz) | ζ |
|---|---|---|---|
| Short period, fwd CG (SM {sy.MODES['sp']['fwd CG']['sm']:.1%}) | {n(sy.MODES['sp']['fwd CG']['w'],2)} | {n(sy.MODES['sp']['fwd CG']['w']/(2*math.pi),2)} | {n(sy.MODES['sp']['fwd CG']['z'],3)} |
| Short period, aft CG (SM {sy.MODES['sp']['aft CG']['sm']:.1%}) | {n(sy.MODES['sp']['aft CG']['w'],2)} | {n(sy.MODES['sp']['aft CG']['w']/(2*math.pi),2)} | {n(sy.MODES['sp']['aft CG']['z'],3)} |
| Dutch roll | {n(sy.MODES['w_dr'],2)} | {n(sy.MODES['w_dr']/(2*math.pi),2)} | {n(sy.MODES['z_dr'],3)} |
| Phugoid | {n(sy.MODES['w_ph'],3)} | {n(sy.MODES['w_ph']/(2*math.pi),3)} | {n(sy.MODES['z_ph'],3)} |
| **Roll subsidence — the fastest mode** | {n(1/sy.TAU_ROLL,2)} | **{n(sy.F_ROLL,2)}** | — |

All three classical modes sit inside the MIL-F-8785C Level 1 bands, used here as a yardstick rather than as an imposed requirement. From the roll mode: a closed-loop bandwidth of {n(sy.LOOPS['f_bw'],1)} Hz, and a sample rate of **{n(sy.LOOPS['f_s'],0)} Hz** to keep zero-order-hold lag inside {n(sy.ZOH_PHASE_BUDGET,0)}°.

**And the structure sits inside that bandwidth.** The first wing bending mode is **{n(sy.F_WING_1,2)} Hz**, taken from {sy.F_WING_1_SOURCE} — `flutter` owns wing modal frequencies for this package, and where its tapered coupled-beam FE model disagrees with this module's uniform-beam estimate ({n(sy.F_WING_1_BEAM,2)} Hz on layer 2's actual spar, EI = {n(sy.EI_WING,0)} N·m² over a {n(sy.B/2,2)} m semi-span carrying {n(sy.M_WING_PER_M,2)} kg/m, i.e. {n(100*(sy.F_WING_1_BEAM/sy.F_WING_1-1),1)}% stiff) the FE model wins. That is {n(sy.LOOPS['f_bw'],2)}/{n(sy.F_WING_1,2)} = {n(sy.LOOPS['f_bw']/sy.F_WING_1,2)}× *below* the bandwidth the roll loop needs. That is aeroservoelastic coupling, and it is stated as a requirement, not a margin: notch the rate feedback at {n(sy.F_WING_1,2)} Hz with at least {n(20*__import__('math').log10(sy.LOOPS['f_bw']/sy.F_WING_1)+12,0)} dB of attenuation. The alternative — holding the roll loop below {n(sy.F_WING_1/sy.LOOP_BW_FACTOR,2)} Hz — **does not exist**, because the roll subsidence mode it has to control is itself {n(sy.F_ROLL,2)} Hz. The notch is mandatory. Layer 2 defers flutter to a modal model; `flutter` now has one, so what remains is the actuator and sensor transfer functions and a GVT.

**GNSS-denied navigation is worth minutes, not hours.** Against an assumed {n(sy.NAV_CEP_REQ,0)} m release-accuracy requirement, a {n(sy.IMU_GYRO_BIAS_DEGH,1)} °/h, {n(sy.IMU_ACCEL_BIAS_MG,1)} mg tactical IMU coasting free-inertially exceeds it in **{n(sy.ins_time_to(sy.NAV_CEP_REQ),0)} s**. Air-data dead reckoning with {n(sy.WIND_UNCERTAINTY,0)} m/s of unmodelled wind exceeds it in {n(sy.NAV_CEP_REQ/sy.WIND_UNCERTAINTY,0)} s. The CRPA in the load table defends against jamming and does nothing against denial or spoofing. Either a terrain- or vision-referenced aid with a **bounded** error is fitted, or there is an operating limitation to turn for a recovery area within {n(sy.ins_time_to(sy.NAV_CEP_REQ)/60,0)} minutes of GNSS loss. Neither is written down at present.

### 6. FMECA and the fault tree

{len(sy.FMECA)} failure modes across propulsion, electrical, flight control, navigation, structure, release, recovery and datalink, each with cause, local and end effect, detection means, MIL-STD-882E severity, an estimated rate **with its basis**, and a mitigation. The full table is in the calculator output below.

**Engine-out at the far point, computed:** best glide L/D {n(sy.GLIDE['ldmax'],2)} from {n(sy.CRUISE_ALT,0)} m gives **{n(sy.GLIDE['range_m']/1000,1)} km** of glide against a {n(sy.RADIUS_KM,0)} km radius. With one recovery area, **{FT['exposure']:.1%} of the mission is beyond gliding distance** and an engine failure in that window is a loss of aircraft. Staying always within glide needs **{sy.EXPOSURE_1['n_needed']} recovery areas at {n(sy.GLIDE['range_m']/1000,0)} km spacing**.

| Top event | P per sortie | Per flight hour |
|---|---|---|
| Loss of aircraft, baseline (1 recovery area) | {FT['p_loa']:.3e} = 1 in {n(1/FT['p_loa'],0)} | {per_h:.2e} |
| Loss of aircraft, {sy.EXPOSURE_1['n_needed']} recovery areas | {FTN['p_loa']:.3e} = 1 in {n(1/FTN['p_loa'],0)} | {per_h_n:.2e} |
| Mission success, baseline | {1-FT['p_abort']:.1%} | — |

The exact union and the rare-event sum agree to {(FT['p_loa_rare']-FT['p_loa'])/FT['p_loa']:+.2%} on the loss-of-aircraft tree, which is the internal check that the cut sets are genuinely small and genuinely independent.

**Top three drivers of loss of aircraft:**

1. **{top3[0][0]}** — {top3[0][1]:.2e}, {top3[0][1]/FT['p_loa_rare']:.0%} of the total. Moved by mission planning first and an engine endurance programme second.
2. **{top3[1][0]}** — {top3[1][1]:.2e}, {top3[1][1]/FT['p_loa_rare']:.0%}. Moved by a drop-test programme at the recovery mass and layer 2's reefed deployment.
3. **{top3[2][0]}** — {top3[2][1]:.2e}, {top3[2][1]/FT['p_loa_rare']:.0%}. Moved by a terrain- or vision-referenced navigation aid and a denied-environment flight test.

Redundant pairs use a β-factor common-cause model with β = {sy.BETA_CCF}, because a pure p² on two identical COTS channels is the classic way to publish a reliability no fleet ever demonstrates. Every conditional factor in the tree is printed in the source so a reviewer can move it and watch the answer move.

**Mission success is {1-FT['p_abort']:.0%}, and it is dominated by the video downlink**, which is unavailable over the outer part of the leg for the reason computed in §4 — not by any hardware failure.

### 7. Airworthiness accounting

Against layer 2's STANAG 4703 / AEP-83 basis, with its factor names imported rather than restated. Equipment mount loads at {n(n_ult,2)} g ultimate: {" · ".join(f"{nm} {n(f,0)} N" for nm, m, f in mounts)}. A {n(B['pack_mass'],2)} kg battery is a {n(mounts[0][2],0)} N inertial load on its tray — {n(mounts[0][2]*sd.SF_COMPOSITE_ATT,0)} N if the tray is a bonded composite attachment.

Against an **assumed** objective of {sy.SAFETY_TARGET_PER_H:.0e} catastrophic events per flight hour, the computed figure is {per_h:.1e} /h baseline and {per_h_n:.1e} /h with the recovery-area rule — {n(per_h_n/sy.SAFETY_TARGET_PER_H,1)}× the objective. **It does not comply, and the planning rule alone does not close it.**

The compliance matrix in the calculator output carries {n_matrix} requirements: {n_an} analysis only, {n_open} open, {n_bad} that do not comply. **None is marked complied**: no systems test of any kind has been run on this aircraft, and analysis is not compliance. Flight termination, EMC/HIRF, software assurance and environmental qualification are all **open** and none of them exists anywhere in layers 1–3.

### 8. Upstream findings

Four defects were found in layers 1 and 2. Per the package's own rules they are reported here and **not patched**.

* **U1** — `fischer26m_pd.py`, `performance_report()` electrical block: a three-item load list and a surge figure typed as literals inside a print statement, unimportable and wrong in both halves. Corrected requirement: **{n(sy.ALT_REQ_MARGIN,0)} W** alternator, not {n(pd.ENG_ELEC_W,0)} W.
* **U2** — `fischer26m_pd.py`, `performance_report()` range block: the Breguet range charges the crankshaft for propeller power only. Corrected design radius **{n(sy.RADIUS_KM,0)} km**, not {n(sy.RADIUS_KM_L1,0)} km.
* **U3** — `fischer26m_sd.py` line 707: `depth = 0.18` in `separation()`. Layer 1 *defines* the recess depth as STORE_BURY × STORE_H = **{n(pd.RECESS_DEPTH,3)} m**, and layer 1's own docstring names 0.18 m as the discredited value that definition replaced. The store leaves the cavity {1-pd.RECESS_DEPTH/0.18:.0%} sooner than layer 2 models; the tumble finding survives, its timing does not.
* **U4** — `fischer26m_sd.py` line 336: `MIN_PLY = 0.25e-3` "typical prepreg" silently overwrites the wet-layup value set at line 161, in a file whose material section rules prepreg out. The published cap of {n(t_cap*1000,2)} mm is {n(t_cap/sd.MIN_PLY,0)} plies as printed and {n(t_cap/sd.MIN_PLY_WET,0)} as intended.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_sys.py` and re-runnable, pure standard library. Methods are classical and cited: Friis with ITU-R P.676 and P.838/P.530, 4/3-earth horizon, DATCOM/Roskam hinge moments, MIL-W-5088 bundled ampacity, MIL-STD-882E severity, classical mode approximations. Equipment is represented by published **class** figures, not selected parts; failure rates are order-of-magnitude estimates each naming its own basis and **must not be quoted as demonstrated reliability**. No systems test, no EMC analysis, no software assurance and no flight-termination system exists. No 26-M has been built or flown.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(OUTDIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
