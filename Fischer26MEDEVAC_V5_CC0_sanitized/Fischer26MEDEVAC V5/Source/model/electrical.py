#!/usr/bin/env python3
"""
Fischer26MEDEVAC casevac UGV - electrical, life-support and interface derived numbers.
Fischer26MEDEVAC V5 casevac UGV
RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
INVENTOR AND DESIGNER: Jan Fischer.
All rights in this document, in the vehicle design it describes and in the software of this package belong to
Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

Reads model/spec.json (from calc.py), writes model/electrical.json.
Every figure quoted in docs 04, 05, 06 and 09 that is not already in spec.json
is computed here. Assumptions that are not in spec.json are listed in A below
and are carried into the documents as DESIGN INTENT or OPEN.

V4: genset 18 kW; hot-weather cooling kit (24 V, 600 W) as a genset-on load, load-shedding priority 1,
included in every genset balance and excluded from the battery cases and the aux-battery runtimes;
steady-state casualty-cell heat balance at +45 C with solar load, kit on vs off.
V4b: genset 18 -> 20 kW (spec.json params.gen_kw); genset current limit, fuse and cable re-derived with the same
rules (current limit ceil(P / V_min), fuse >= 1.25 I to the next standard size, conductor I_z >= I_n).

V5: fibre path from the roof spool (CAD X -1060; V5 CAD -781) through a roller fairlead in the cage rear-gate top rail: bend
radius against ITU-T G.657.A2, pay-out tension against the fibre proof-test load, pay-out and spool speeds at cruise;
genset exhaust to cell ventilation intake separation; genset balance of the 265 kg / 17.9 kW variant
(spec.json variants) with and without the cooling kit, and the operating rule it needs.

V5 FOLLOW-UP: the fibre spool is a STATIONARY bobbin (the fibre pays off over the end, as on fibre-optic FPVs and
wire-guided missiles): no spool rotation, no start-up inertia; the rpm figures are removed; unwinding tension < 0.5 N at
4.17 m/s (ASSUMED, to be confirmed by test). Variant genset operating limit published: with the 17.9 kW catalogue set the
cooling kit is shed and firm-field cruise is limited to the speed at which the balance is +1500 W (capped at 14.0 km/h);
the procurement requirement stays >= 20 kW.

Usage: python3 electrical.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "spec.json")))
E, P, PERF, B, V = S["electrical"], S["params"], S["performance"], S["battery"], S["vehicle"]

# --------------------------------------------------------------------------
# A. ASSUMPTIONS not present in spec.json (edit here, never in the documents)
# --------------------------------------------------------------------------
A = dict(
    # Hotel load breakdown (W). V3: explicit gimbal line (per fitted mast) and a real reserve; the sum
    # must equal params.aux_load_w (= hotel_base_w + threat_warning_w + gimbal_w_each x n_masts + reserve).
    hotel_w=dict(heating_pads=2 * 150, ventilation=80, compute=120, comms=60, cameras_lights=40,
                 threat_radar=2 * 40, threat_acoustic_processing=70,   # doc 13 threat warning subsystem
                 gimbal=P["gimbal_w_each"] * P["n_masts"]),           # doc 16, Fischer26E-LE ASSUMED 25 W each
    hotel_reserve_w=P["hotel_reserve_w"],
    # V4: loads that run only while the genset runs (not in aux_load_w; shed first)
    genset_only_w=dict(cooling_kit=P["cooling_kit_w"] * P["cooling_kit_fitted"]),
    # Load-shedding order on genset failure / entering the silent leg (1 = shed first). Life support last.
    load_shed_priority=dict(cooling_kit=1, gimbal=2, threat_acoustic_processing=3, cameras_lights=4, comms=5,
                            compute=6, threat_radar=7, ventilation=8, heating_pads=9),
    # Cell heat balance (V4), steady state, +45 C ambient. All ASSUMED unless stated by the owner.
    hb_ambient_c=45.0, hb_casualty_w_each=100.0, hb_electronics_in_cell_w=200.0,       # owner
    hb_solar_w_m2=800.0, hb_shading_factor=0.5,                                         # owner (cage over the roof; set at the 400 mm standoff, kept at 500 mm: OPEN)
    hb_liner_mm=10.0, hb_liner_k_w_mk=0.4,                                              # owner (UHMWPE)
    hb_h_inside_w_m2k=8.0, hb_h_outside_w_m2k=20.0,                                     # ASSUMED film coefficients incl. radiation
    hb_roof_solar_absorptance=0.9,                                                       # ASSUMED dark CARC-type paint
    hb_air_rho_kg_m3=1.11, hb_air_cp_j_kgk=1007.0,                                       # air at ~45 C
    # 24 V aux battery for life support when HV is down
    aux_batt_ah=40.0, aux_batt_usable=0.90, aux_batt_cold_capacity_factor=0.60,  # LFP at -20 C, OPEN
    # Converters
    dcdc_aux_kw=2.5, dcdc_eff=P["dcdc_eff"],   # V4: 1.5 -> 2.5 kW so the cooling kit leaves recharge headroom
    genset_dc_kw=P["gen_kw"], genset_rect_eff=P["rectifier_eff"],
    # Inverter DC-link capacitance (both inverters in parallel on the bus), F
    bus_cap_f=1000e-6,
    precharge_t_s=0.5,            # time to 95 % of bus voltage
    discharge_target_v=60.0,      # ISO 6469-3 / ECE R100 touch threshold, V DC
    active_discharge_t_s=5.0,
    passive_bleed_t_s=60.0,
    # Cell internal resistance (LFP 60 Ah prismatic, mOhm, new, 25 C) and bus/contactor resistance
    cell_r_mohm=0.5, bus_r_mohm=10.0,
    # V3 power convention (C-199): one efficiency chain, from calc.py params.
    # DC bus -> shaft = motor_inverter_eff (0.92) = inverter (0.92/0.95 = 0.968) x motor (0.95).
    motor_inverter_eff=P["motor_inverter_eff"], motor_eff=P["motor_eff"],
    inverter_eff=round(P["motor_inverter_eff"] / P["motor_eff"], 4),
    # Motor phase current basis
    motor_pf=0.85, svm_vll_factor=0.612,  # V_ll,rms = 0.612 * Vdc (space-vector modulation)
    # Cable ampacity basis: IEC 60364-5-52 Table B.52.12 (90 C thermoset insulation, Cu,
    # reference method E, two loaded conductors, 30 C ambient). Derating B.52.14 for 90 C
    # insulation: 50 C ambient = 0.82. Automotive 1000 V orange cable is specified to
    # ISO 19642 / ISO 6722 class D (150 C) but is rated here with the more conservative
    # IEC table; a supplier datasheet value may replace it.
    ampacity_30c=dict([(1.5, 26), (2.5, 36), (4, 49), (6, 63), (10, 86), (16, 115),
                       (25, 149), (35, 185), (50, 225), (70, 289), (95, 352)]),
    ambient_derate_50c=0.82,
    cu_rho_ohm_mm2_per_m=0.0175,
    # Cable run lengths one-way (m), from GA (drawings/GA_plan.svg) plus routing allowance
    len_hv_bus_m=3.0, len_motor_phase_m=2.0, len_24v_main_m=3.0, len_24v_branch_m=4.0,
    # Insulation monitoring: ISO 6469-3 minimum 100 Ohm/V (DC); design warning threshold 500 Ohm/V
    imd_min_ohm_per_v=100.0, imd_warn_ohm_per_v=500.0,
    # Life support. O2 compressibility Z = pV/(nRT) at 20 C, from the Schmidt-Wagner (1985) reference
    # equation of state for oxygen as implemented in CoolProp 8.0: Z = 0.9391 at 200 bar, 0.9866 at 20 bar
    # (0.931 / 0.985 at 15 C, 0.953 / 0.989 at 30 C). ASSUMPTION: cylinder at 20 C. Free gas at 1.01325 bar.
    o2_cyl_l=2.0, o2_fill_bar=200.0, o2_residual_bar=20.0,
    o2_z_fill=0.9391, o2_z_residual=0.9866, o2_temp_c=20.0, p_atm_bar=1.01325,
    o2_z_source="Schmidt-Wagner 1985 O2 reference EOS (CoolProp 8.0), 20 C",
    o2_flow_lpm=[6.0, 15.0],
    vent_m3_h=50.0, overpressure_mbar_spec=50.0, overpressure_mbar_typical=5.0, fan_eff=0.40,
    door_w_m=P["rear_door_w_m"], door_h_m=P["rear_door_h_m"],  # rear door aperture (top-hinged door); RE-BASELINE: from calc.py params (clear width 0.895 m, owner data)
    filter_dp_pa=400.0,           # P3/NBC canister pressure drop at 50 m3/h, OPEN (supplier)
    co2_per_person_lpm=0.25,      # resting adult
    co2_ambient_ppm=420.0, co2_alarm_ppm=5000.0, occupant_volume_m3=0.10,
    # Fibre link
    fibre_km=20.0, fibre_atten_db_km=0.35, fibre_connectors=4, connector_loss_db=0.5,
    splice_loss_db=0.3, splices=2, tx_power_dbm=0.0, rx_sens_dbm=-24.0,  # 1310 nm SM SFP class
    fibre_g_per_m=0.060,          # 250 um coated bare fibre (glass ~27 mg/m + coating)
    # V5 FOLLOW-UP: stationary bobbin, fibre pays off over the end (fibre-optic FPV / wire-guided missile practice): the
    # bobbin does not rotate, so there is no spool brake and no start-up inertia. Unwinding (peel-off) tension ASSUMED
    # below 0.5 N at the 4.17 m/s cruise pay-out speed; MUST be confirmed by an unwinding test on the wound bobbin.
    fibre_unwind_tension_max_n=0.5, fibre_unwind_tension_basis="ASSUMED (owner); to be confirmed by test",
    # V5 fibre path. ITU-T G.657 category A2 (bend-insensitive SM, G.652-compliant): minimum bend radius 7.5 mm.
    # Design minimum 30 mm = 4 x 7.5 mm (owner margin; also keeps the macro-bend loss at 1550 nm negligible).
    g657a2_min_bend_r_mm=7.5, fibre_bend_margin=4.0,
    fibre_fairlead_roller_r_mm=40.0,   # ASSUMED design value (roller fairlead in the cage rear-gate top rail), to CAD
    fibre_guide_tube_bend_r_mm=50.0,   # ASSUMED design value (guide tube spool -> fairlead), to CAD
    # Proof test: 100 kpsi screen (G.657 / G.652 fibre is proof-tested to >= 0.69 GPa); the load is carried by the
    # 125 um glass (the 250 um acrylate coating carries negligible load): F = sigma x pi/4 x 125 um^2.
    fibre_proof_kpsi=100.0, fibre_glass_d_um=125.0, fibre_coat_d_um=250.0,
    spool_outer_r_m=0.180,             # CAD SPOOL_R (full bobbin envelope)
    spool_x_m=-0.781, fairlead_x_m=-1.681,   # CAD V5: bobbin centre on the two rearmost roof stiffeners (was -1.060); cage rear plane (gate)
    # V5 exhaust / ventilation intake separation. Positions (x + forward from the capsule centre, y + left, z up), owner:
    exhaust_xyz_m=(2.2, 0.5, 1.3), intake_xyz_m=(-1.2, 0.0, 1.75),
    exhaust_intake_min_m=3.0,          # owner minimum separation; a separation alone does not exclude re-ingestion in a
                                       # tail wind or while creeping forward (the plume travels aft over the vehicle)
    link_loss_timeout_s=30.0,
    # Transport: ISO 668 / 1496-1 20 ft dry container internal and door opening (m)
    c20_internal_m=[5.898, 2.352, 2.393], c20_door_m=[2.340, 2.280], c20_payload_kg=28200,
    lift_points=4, lift_sling_angle_deg=60.0, lift_dyn_factor=1.5,
    # Winch electrical (2 t class 24 V electric winch, generic category, OPEN to supplier)
    winch_motor_w_at_rated_pull=4500.0,   # 24 V series-wound motor at rated line pull, first-layer
    winch_cable_len_m=2.5,                # winch fuse: ANL/MEGA at the aux battery, standard-size rule; own contactor
    dcdc_hv_fuse_a=16, aux_batt_fuse_a=60,  # small fuses outside the standard HV list
    # Container: stowed-mast height allowance above the cage roof (doc 09 FM-ICD-038)
    mast_stow_allowance_m=0.220,     # V4: stowed mast top 210 mm above OAH in CAD (tilt base + ball)
)


def ampacity(mm2, derate):
    return A["ampacity_30c"][mm2] * derate


def pick_cable(i_a, derate, min_mm2=1.5):
    for mm2 in sorted(A["ampacity_30c"]):
        if mm2 >= min_mm2 and ampacity(mm2, derate) >= i_a:
            return mm2
    raise ValueError("no cable size large enough")


def fuse_for(i_a):
    """calc.py rule: smallest standard fuse with I_n >= fuse_factor x I (ceiling)."""
    for f in P["fuse_std_a"]:
        if f >= P["fuse_factor"] * i_a:
            return f
    raise ValueError("no standard fuse")


def coordinated(i_load, i_fuse, derate, min_mm2=1.5):
    """IEC 60364-4-43 433.1: I_B <= I_n <= I_z. Conductor = smallest table size with derated I_z >= I_n
    of its fuse (and therefore >= the load). Emits both the load-only size and the selected size."""
    by_load = pick_cable(i_load, derate, min_mm2)
    mm2 = pick_cable(max(i_fuse, i_load), derate, min_mm2)
    return dict(i_b_a=round(i_load, 1), i_n_a=i_fuse, mm2_by_load=by_load, mm2=mm2,
                i_z_a=round(ampacity(mm2, derate), 1), coordinated=i_load <= i_fuse <= ampacity(mm2, derate))


def vdrop(i_a, mm2, len_one_way_m):
    return i_a * A["cu_rho_ohm_mm2_per_m"] * 2 * len_one_way_m / mm2


out = {}

# ---- 1. HV bus and power budget ---------------------------------------------
v_nom, v_max, v_min = E["batt_v_nominal"], E["batt_v_max"], E["batt_v_min"]
hotel_sum = sum(A["hotel_w"].values()) + A["hotel_reserve_w"]
hotel_reserve = A["hotel_reserve_w"]
assert abs(hotel_sum - P["aux_load_w"]) < 1e-9, "hotel breakdown does not close on params.aux_load_w"
hotel_gen_w = P["aux_load_w"] + sum(A["genset_only_w"].values())     # genset running (= params.hotel_genset_on_w)
assert abs(hotel_gen_w - P["hotel_genset_on_w"]) < 1e-9, "genset-on hotel does not close on params.hotel_genset_on_w"
hotel_gen_hv = hotel_gen_w / A["dcdc_eff"]
gdc_w = A["genset_dc_kw"] * 1000 * A["genset_rect_eff"]
out["power_budget_w"] = dict(
    traction_cruise_soft=PERF["cruise_power_soft_kw"] * 1000,
    traction_cruise_hard=PERF["cruise_power_hard_kw"] * 1000,
    traction_grade=PERF["grade_power_kw"] * 1000,
    traction_peak=PERF["motor_peak_kw"] * 1000,
    hotel=dict(A["hotel_w"], reserve=hotel_reserve, total=P["aux_load_w"]),
    hotel_hv_side_w=round(P["aux_load_w"] / A["dcdc_eff"]),
    genset_only_loads=dict(A["genset_only_w"]),
    hotel_genset_on_w=hotel_gen_w, hotel_genset_on_hv_side_w=round(hotel_gen_hv),
    hotel_basis="battery-only cases (silent leg, generator failure, aux battery): hotel without the cooling kit; "
                "genset running: hotel + cooling kit",
    load_shed_priority=A["load_shed_priority"],
    dcdc_aux_kw=A["dcdc_aux_kw"], dcdc_load_genset_on_w=hotel_gen_w,
    dcdc_margin_genset_on_pct=round((A["dcdc_aux_kw"] * 1000 / hotel_gen_w - 1) * 100, 1),
    total_cruise_soft=round(PERF["cruise_power_soft_kw"] * 1000 + P["aux_load_w"] / A["dcdc_eff"]),
    total_cruise_hard=round(PERF["cruise_power_hard_kw"] * 1000 + P["aux_load_w"] / A["dcdc_eff"]),
    total_cruise_firm_field=round(PERF["cruise_power_firm_field_kw"] * 1000 + P["aux_load_w"] / A["dcdc_eff"]),
    genset_dc_output_w=round(gdc_w),
    # positive = genset surplus (charges the pack), negative = deficit (pack discharges).
    # V4: genset balances carry the genset-on hotel (hotel + cooling kit).
    genset_balance_cruise_hard_w=round(gdc_w - PERF["cruise_power_hard_kw"] * 1000 - hotel_gen_hv),
    genset_balance_cruise_firm_field_w=round(gdc_w - PERF["cruise_power_firm_field_kw"] * 1000 - hotel_gen_hv),
    genset_balance_cruise_soft_w=round(gdc_w - PERF["cruise_power_soft_kw"] * 1000 - hotel_gen_hv),
    genset_balance_cruise_firm_field_cooling_off_w=round(gdc_w - PERF["cruise_power_firm_field_kw"] * 1000
                                                         - P["aux_load_w"] / A["dcdc_eff"]),
    genset_balance_firm_min_w=P["gen_balance_firm_min_kw"] * 1000,
    genset_balance_firm_ok=bool(gdc_w - PERF["cruise_power_firm_field_kw"] * 1000 - hotel_gen_hv
                                >= P["gen_balance_firm_min_kw"] * 1000),
    # kept for continuity with V2 documents (same sign convention as before)
    genset_surplus_cruise_hard_w=round(gdc_w - PERF["cruise_power_hard_kw"] * 1000 - hotel_gen_hv),
    genset_deficit_cruise_soft_w=round(PERF["cruise_power_soft_kw"] * 1000 + hotel_gen_hv - gdc_w),
    # Winch: 24 V DC series-wound motor, fed directly from the aux battery through its own fuse and
    # contactor, not through the 24 V distribution block (DESIGN INTENT; see A.winch_*)
    winch_24v_peak_w=A["winch_motor_w_at_rated_pull"], winch_24v_peak_a=round(A["winch_motor_w_at_rated_pull"] / P["aux_bus_v"]),
    winch_duty="intermittent, 1 min on / 5 min off at rated pull (typical 2 t 24 V winch, OPEN to supplier)",
)
# Genset endurance on the soft-ground deficit: how long the pack lasts at cruise in mud with the genset on
soft_deficit_w = PERF["cruise_power_soft_kw"] * 1000 + hotel_gen_hv - gdc_w
out["power_budget_w"]["mud_cruise_with_genset_pack_hours"] = (round(B["kwh_usable"] * 1000 / soft_deficit_w, 2)
                                                             if soft_deficit_w > 0 else None)
out["power_budget_w"]["mud_cruise_with_genset_km"] = (round(B["kwh_usable"] * 1000 / soft_deficit_w * P["cruise_speed_kmh"])
                                                      if soft_deficit_w > 0 else None)
out["hv_bus"] = dict(
    v_nominal=v_nom, v_max=v_max, v_min=v_min,
    i_peak_a=E["dc_bus_peak_a"], i_cont_a=E["dc_bus_cont_a"],
    c_rate_peak=round(E["dc_bus_peak_a"] / E["batt_ah"], 2),
    c_rate_cont=round(E["dc_bus_cont_a"] / E["batt_ah"], 2),
    genset_i_at_vmin_a=round(A["genset_dc_kw"] * 1000 / v_min, 1),
    genset_i_at_vmax_a=round(A["genset_dc_kw"] * 1000 / v_max, 1),
    genset_charge_c_rate=round(A["genset_dc_kw"] * 1000 / v_min / E["batt_ah"], 2),
    genset_current_limit_a=math.ceil(A["genset_dc_kw"] * 1000 / v_min),
    dcdc_hv_in_a=round(A["dcdc_aux_kw"] * 1000 / A["dcdc_eff"] / v_min, 1),
    dcdc_24v_out_a=round(A["dcdc_aux_kw"] * 1000 / P["aux_bus_v"], 1),
    genset_full_load_hours=round(P["fuel_l"] / (P["gen_sfc_l_per_kwh"] * P["gen_kw"]), 2),
    genset_fuel_kwh=round(P["fuel_l"] / P["gen_sfc_l_per_kwh"], 1),
)

# ---- 2. Pre-charge and discharge ---------------------------------------------
C = A["bus_cap_f"]
tau = A["precharge_t_s"] / 3.0                      # 95 % after 3 tau
r_pre = tau / C
out["precharge"] = dict(
    bus_cap_uF=C * 1e6, resistor_ohm=round(r_pre), peak_current_a=round(v_max / r_pre, 2),
    energy_per_cycle_j=round(0.5 * C * v_max ** 2, 1), t_95pct_s=A["precharge_t_s"],
    resistor_pulse_rating_note="resistor shall absorb energy_per_cycle_j at 3 consecutive cycles without derating",
)
ln_ratio = math.log(v_max / A["discharge_target_v"])
r_active = A["active_discharge_t_s"] / (C * ln_ratio)
r_passive = A["passive_bleed_t_s"] / (C * ln_ratio)
out["discharge"] = dict(
    target_v=A["discharge_target_v"],
    active_resistor_ohm=round(r_active), active_t_s=A["active_discharge_t_s"],
    active_initial_power_w=round(v_max ** 2 / r_active), active_energy_j=round(0.5 * C * v_max ** 2, 1),
    passive_bleed_ohm=round(r_passive), passive_t_s=A["passive_bleed_t_s"],
    passive_standing_power_w=round(v_max ** 2 / r_passive, 2),
)

# ---- 3. Protection and cables ---------------------------------------------------
# Fuses: standard sizes, I_n >= 1.25 x I (calc.py fuse rule). Conductors: smallest IEC size with
# derated I_z >= I_n of the fuse that protects them (IEC 60364-4-43 433.1), not just >= load current.
d = A["ambient_derate_50c"]
i_inv_peak = P["motor_peak_kw_each"] * 1000 / P["motor_inverter_eff"] / v_min   # per inverter, DC side
fuses = dict(main=E["main_fuse_a"], inverter=fuse_for(i_inv_peak),
             genset=fuse_for(out["hv_bus"]["genset_current_limit_a"]),
             aux_24v_main=fuse_for(out["hv_bus"]["dcdc_24v_out_a"]),
             winch=fuse_for(A["winch_motor_w_at_rated_pull"] / P["aux_bus_v"]),
             dcdc_hv=A["dcdc_hv_fuse_a"], aux_batt=A["aux_batt_fuse_a"])
hv = coordinated(E["dc_bus_peak_a"], fuses["main"], d)
inv = coordinated(i_inv_peak, fuses["inverter"], d)
gen = coordinated(out["hv_bus"]["genset_current_limit_a"], fuses["genset"], d, 4)
dcdc_in = coordinated(out["hv_bus"]["dcdc_hv_in_a"], fuses["dcdc_hv"], d, 2.5)
aux_main = coordinated(out["hv_bus"]["dcdc_24v_out_a"], fuses["aux_24v_main"], d)
winch_i = A["winch_motor_w_at_rated_pull"] / P["aux_bus_v"]
winch = coordinated(winch_i, fuses["winch"], d)   # continuous-rated per the IEC table even though winch duty is intermittent
# motor phase current at Vdc min, peak and continuous, per phase RMS; shaft power / (sqrt3 V_ll pf motor_eff)
vll = A["svm_vll_factor"] * v_min
i_ph_peak = P["motor_peak_kw_each"] * 1000 / (math.sqrt(3) * vll * A["motor_pf"] * A["motor_eff"])
i_ph_cont = P["motor_cont_kw_each"] * 1000 / (math.sqrt(3) * vll * A["motor_pf"] * A["motor_eff"])
ph_mm2 = pick_cable(i_ph_peak, d)
branches = dict(A["hotel_w"], **A["genset_only_w"])
branch_rows = {}
BR_FUSES = [5, 7.5, 10, 15, 20, 25, 30, 40]   # V4: 40 A added for the 600 W cooling-kit branch (25 A x 1.25 = 31.3 A)
for name, w in branches.items():
    i = w / P["aux_bus_v"]
    fuse = [f for f in BR_FUSES if f >= i * 1.25][0]
    mm2 = pick_cable(max(fuse, i), d)            # I_z >= I_n, same rule as the main feeders
    # limit volt drop to 3 % on 24 V branches
    while vdrop(i, mm2, A["len_24v_branch_m"]) / P["aux_bus_v"] > 0.03:
        mm2 = pick_cable(ampacity(mm2, d) + 1, d)
    branch_rows[name] = dict(load_w=w, i_a=round(i, 2), mm2=mm2, fuse_a=fuse, i_z_a=round(ampacity(mm2, d), 1),
                             vdrop_pct=round(100 * vdrop(i, mm2, A["len_24v_branch_m"]) / P["aux_bus_v"], 2))
out["cables"] = dict(
    basis="IEC 60364-5-52 Table B.52.12, 90 C thermoset Cu, method E, 2 loaded; x0.82 for 50 C ambient (Table B.52.14); "
          "conductor I_z >= fuse I_n per IEC 60364-4-43 433.1",
    hv_bus=dict(hv, ampacity_50c_a=hv["i_z_a"], i_design_a=E["dc_bus_peak_a"], run="pack to HV distribution, main fuse",
                vdrop_v_peak=round(vdrop(E["dc_bus_peak_a"], hv["mm2"], A["len_hv_bus_m"]), 2),
                vdrop_pct_peak=round(100 * vdrop(E["dc_bus_peak_a"], hv["mm2"], A["len_hv_bus_m"]) / v_min, 2),
                loss_w_cont=round(E["dc_bus_cont_a"] ** 2 * A["cu_rho_ohm_mm2_per_m"] * 2 * A["len_hv_bus_m"] / hv["mm2"], 1)),
    inverter_feed=dict(inv, ampacity_50c_a=inv["i_z_a"], run="HV distribution to each inverter, inverter fuse, "
                       "run length taken as len_hv_bus_m"),
    motor_phase=dict(v_ll_rms_at_vmin=round(vll), i_phase_peak_a=round(i_ph_peak, 1), i_phase_cont_a=round(i_ph_cont, 1),
                     mm2=ph_mm2, ampacity_50c_a=round(ampacity(ph_mm2, d), 1),
                     protection="no fuse: inverter current limit protects the phase conductors; sized on peak phase current"),
    genset_dc=dict(gen, ampacity_50c_a=gen["i_z_a"], i_a=out["hv_bus"]["genset_current_limit_a"]),
    dcdc_hv_in=dict(dcdc_in, ampacity_50c_a=dcdc_in["i_z_a"], i_a=out["hv_bus"]["dcdc_hv_in_a"]),
    aux_24v_main=dict(aux_main, ampacity_50c_a=aux_main["i_z_a"], i_a=out["hv_bus"]["dcdc_24v_out_a"],
                      vdrop_pct=round(100 * vdrop(out["hv_bus"]["dcdc_24v_out_a"], aux_main["mm2"], A["len_24v_main_m"]) / P["aux_bus_v"], 2)),
    aux_24v_branches=branch_rows,
    winch_24v=dict(winch, ampacity_50c_a=winch["i_z_a"], i_a=round(winch_i, 1),
                   vdrop_pct=round(100 * vdrop(winch_i, winch["mm2"], A["winch_cable_len_m"]) / P["aux_bus_v"], 2),
                   fuse_a=fuses["winch"], len_m=A["winch_cable_len_m"],
                   note="aux battery to winch solenoid pack; intermittent duty; 95 mm2 is the largest size in the table"),
)

# ---- 4. Protection ---------------------------------------------------------------
out["protection"] = dict(
    main_fuse_a=fuses["main"], main_fuse_class="gPV or aR, 1000 V DC, bolt-on",
    fuse_rule="smallest of %s A with I_n >= %.2f x I" % (P["fuse_std_a"], P["fuse_factor"]),
    main_fuse_ratio_to_peak=round(fuses["main"] / E["dc_bus_peak_a"], 3),
    main_contactor_min_a=max(200, fuses["main"]), main_contactor_v=450,
    inverter_fuse_a=fuses["inverter"], inverter_dc_peak_a=round(i_inv_peak, 1),
    genset_fuse_a=fuses["genset"],
    dcdc_hv_fuse_a=fuses["dcdc_hv"], winch_24v_fuse_a=fuses["winch"],
    aux_main_fuse_a=fuses["aux_24v_main"], aux_batt_fuse_a=fuses["aux_batt"],
    imd_min_ohm=round(A["imd_min_ohm_per_v"] * v_max), imd_warn_ohm=round(A["imd_warn_ohm_per_v"] * v_max),
)

# ---- 5. Thermal (loss estimates only; no thermal model) ---------------------------
r_pack = (P["batt_cells_series"] * A["cell_r_mohm"] + A["bus_r_mohm"]) / 1000
out["thermal_losses_w"] = dict(
    pack_resistance_mohm=round(r_pack * 1000, 1),
    battery_cont=round(E["dc_bus_cont_a"] ** 2 * r_pack), battery_peak=round(E["dc_bus_peak_a"] ** 2 * r_pack),
    battery_genset_charge=round(out["hv_bus"]["genset_current_limit_a"] ** 2 * r_pack),
    # losses from the one efficiency chain: inverter = P_shaft/0.92 - P_shaft/0.95, motor = P_shaft/0.95 - P_shaft
    inverter_each_cont=round(P["motor_cont_kw_each"] * 1000 * (1 / A["motor_inverter_eff"] - 1 / A["motor_eff"])),
    inverter_each_peak=round(P["motor_peak_kw_each"] * 1000 * (1 / A["motor_inverter_eff"] - 1 / A["motor_eff"])),
    motor_each_cont=round(P["motor_cont_kw_each"] * 1000 * (1 / A["motor_eff"] - 1)),
    motor_each_peak=round(P["motor_peak_kw_each"] * 1000 * (1 / A["motor_eff"] - 1)),
    dcdc_aux=round(A["dcdc_aux_kw"] * 1000 * (1 - A["dcdc_eff"])),
    genset_rectifier=round(A["genset_dc_kw"] * 1000 * (1 - A["genset_rect_eff"])),
)

# ---- 6. 24 V aux battery, life support when HV is down ------------------------------
aux_wh = A["aux_batt_ah"] * P["aux_bus_v"]
aux_usable = aux_wh * A["aux_batt_usable"]
ls_pads = A["hotel_w"]["heating_pads"]
ls_min = ls_pads + A["hotel_w"]["ventilation"]                          # heat + air
ls_full = P["aux_load_w"]
out["aux_battery"] = dict(
    ah=A["aux_batt_ah"], wh_nominal=aux_wh, wh_usable=aux_usable,
    runtime_h_pads_only=round(aux_usable / ls_pads, 2),
    runtime_h_pads_vent=round(aux_usable / ls_min, 2),
    runtime_h_full_hotel=round(aux_usable / ls_full, 2),
    runtime_h_pads_vent_cold=round(aux_usable * A["aux_batt_cold_capacity_factor"] / ls_min, 2),
    cold_factor=A["aux_batt_cold_capacity_factor"],
    recharge_from_dcdc_h=round(A["aux_batt_ah"] * A["aux_batt_usable"] / (out["hv_bus"]["dcdc_24v_out_a"] - E["aux_load_a"]), 2),
    # V4: with the cooling kit running the DC-DC headroom for recharging is the 1.5 kW rating less the genset-on hotel
    recharge_from_dcdc_cooling_on_h=round(A["aux_batt_ah"] * A["aux_batt_usable"]
                                          / (out["hv_bus"]["dcdc_24v_out_a"] - hotel_gen_w / P["aux_bus_v"]), 2),
    runtimes_basis="aux-battery runtimes exclude the cooling kit (shed first, genset-only load)",
)

# ---- 7. Oxygen -------------------------------------------------------------------------
# real gas: n = pV/(Z R T); free volume at p_atm, same T: V_free = V_water (p_f/Z_f - p_r/Z_r) / p_atm
o2_free = A["o2_cyl_l"] * A["o2_fill_bar"] / A["o2_z_fill"] / A["p_atm_bar"]
o2_usable = A["o2_cyl_l"] * (A["o2_fill_bar"] / A["o2_z_fill"] - A["o2_residual_bar"] / A["o2_z_residual"]) / A["p_atm_bar"]
out["oxygen"] = dict(
    basis="V_water (p_f/Z_f - p_r/Z_r) / p_atm; " + A["o2_z_source"],
    free_l_ideal=round(A["o2_cyl_l"] * A["o2_fill_bar"] / A["p_atm_bar"], 1), free_l_real=round(o2_free, 1),
    usable_l=round(o2_usable, 1),
    duration_min={f"{f:.0f}_lpm": round(o2_usable / f, 1) for f in A["o2_flow_lpm"]},
    duration_min_two_casualties_6_lpm_each=round(o2_usable / (2 * 6.0), 1),
)

# ---- 8. Ventilation and CO2 -------------------------------------------------------------
q = A["vent_m3_h"] / 3600
cell_vol = P["cap_len"] * P["cap_wid"] * P["cap_hgt"]
free_vol = cell_vol - P["casualties"] * A["occupant_volume_m3"]
co2_gen_m3_h = P["casualties"] * A["co2_per_person_lpm"] * 60 / 1000
out["ventilation"] = dict(
    flow_m3_h=A["vent_m3_h"], cell_volume_m3=round(cell_vol, 2), free_volume_m3=round(free_vol, 2),
    air_changes_per_h=round(A["vent_m3_h"] / free_vol, 1),
    fan_w_at_spec_overpressure=round(q * (A["overpressure_mbar_spec"] * 100 + A["filter_dp_pa"]) / A["fan_eff"]),
    fan_w_at_typical_overpressure=round(q * (A["overpressure_mbar_typical"] * 100 + A["filter_dp_pa"]) / A["fan_eff"]),
    overpressure_spec_mbar=A["overpressure_mbar_spec"], overpressure_typical_mbar=A["overpressure_mbar_typical"],
    overpressure_spec_force_on_door_kn=round(A["overpressure_mbar_spec"] * 100 * A["door_w_m"] * A["door_h_m"] / 1000, 2),
    co2_steady_state_ppm=round(A["co2_ambient_ppm"] + co2_gen_m3_h / A["vent_m3_h"] * 1e6),
    co2_minutes_to_alarm_no_vent=round((A["co2_alarm_ppm"] - A["co2_ambient_ppm"]) * 1e-6 * free_vol * 1000
                                       / (P["casualties"] * A["co2_per_person_lpm"]), 1),
)

# ---- 9. Fibre link ------------------------------------------------------------------------
loss = (A["fibre_km"] * A["fibre_atten_db_km"] + A["fibre_connectors"] * A["connector_loss_db"]
        + A["splices"] * A["splice_loss_db"])
out["fibre"] = dict(
    length_km=A["fibre_km"], loss_db=round(loss, 1), budget_db=A["tx_power_dbm"] - A["rx_sens_dbm"],
    margin_db=round(A["tx_power_dbm"] - A["rx_sens_dbm"] - loss, 1),
    spool_fibre_mass_kg=round(A["fibre_km"] * 1000 * A["fibre_g_per_m"] / 1000, 2),
    unwind_tension_max_n=A["fibre_unwind_tension_max_n"], unwind_tension_basis=A["fibre_unwind_tension_basis"],
    payout_rate_at_cruise_m_s=round(P["cruise_speed_kmh"] / 3.6, 2),
    link_loss_timeout_s=A["link_loss_timeout_s"],
    distance_in_timeout_at_cruise_m=round(A["link_loss_timeout_s"] * P["cruise_speed_kmh"] / 3.6),
)

# V5 fibre path, proof load and pay-out speed
_r_min_design = A["g657a2_min_bend_r_mm"] * A["fibre_bend_margin"]
_psi = 6894.757
_proof_pa = A["fibre_proof_kpsi"] * 1000 * _psi
_a_glass = math.pi / 4 * (A["fibre_glass_d_um"] * 1e-6) ** 2
_f_proof = _proof_pa * _a_glass
_v = P["cruise_speed_kmh"] / 3.6
out["fibre"].update(
    fibre_type="ITU-T G.657.A2 bend-insensitive single-mode, %g um coated, %g um glass" % (A["fibre_coat_d_um"], A["fibre_glass_d_um"]),
    g657a2_min_bend_r_mm=A["g657a2_min_bend_r_mm"], design_min_bend_r_mm=_r_min_design, bend_margin=A["fibre_bend_margin"],
    fairlead_roller_r_mm=A["fibre_fairlead_roller_r_mm"], guide_tube_bend_r_mm=A["fibre_guide_tube_bend_r_mm"],
    fairlead_roller_ok=A["fibre_fairlead_roller_r_mm"] >= _r_min_design,
    guide_tube_ok=A["fibre_guide_tube_bend_r_mm"] >= _r_min_design,
    proof_stress_gpa=round(_proof_pa / 1e9, 4), glass_area_mm2=round(_a_glass * 1e6, 6), proof_load_n=round(_f_proof, 3),
    unwind_over_proof=round(A["fibre_unwind_tension_max_n"] / _f_proof, 4),
    unwind_below_proof=A["fibre_unwind_tension_max_n"] < _f_proof,
    payout_speed_m_s=round(_v, 3),
    spool_basis="stationary bobbin: the fibre pays off over the end of the bobbin (as on fibre-optic FPVs and wire-guided "
                "missiles); the bobbin does not rotate, so there is no spool speed, no spool brake and no start-up inertia",
    spool_to_fairlead_dx_m=round(A["spool_x_m"] - A["fairlead_x_m"], 3),
    path="bobbin on the capsule roof rear (X %.3f) -> guide tube -> roller fairlead in the cage rear-gate top rail (X %.3f)"
         % (A["spool_x_m"], A["fairlead_x_m"]),
    notes="proof load on the glass only; unwinding tension ASSUMED < 0.5 N at 4.17 m/s, to be confirmed by an unwinding "
          "test (it rises with pay-out speed and with the wind pattern); bend radii are design values for the CAD, not yet "
          "modelled")

# V5 exhaust to ventilation-intake separation
_ex, _in = A["exhaust_xyz_m"], A["intake_xyz_m"]
_sep = math.dist(_ex, _in)
out["exhaust_intake"] = dict(exhaust_xyz_m=list(_ex), intake_xyz_m=list(_in), separation_m=round(_sep, 3),
                             min_m=A["exhaust_intake_min_m"], ok=_sep > A["exhaust_intake_min_m"],
                             note="straight-line distance only; the plume can reach the rear-top intake in a tail wind or "
                                  "at creep speed (no CFD; CO detection in the cell is the mitigation)")

# V5 genset balance of the 265 kg / 17.9 kW variant (spec.json variants), firm field, with and without the cooling kit
VR = S["variants"][P["variant_name"]]
_gdc_v = VR["gen_kw"] * 1000 * A["genset_rect_eff"]
_bal_v_kit = _gdc_v - VR["cruise_power_firm_field_kw"] * 1000 - hotel_gen_hv
_bal_v_shed = _gdc_v - VR["cruise_power_firm_field_kw"] * 1000 - P["aux_load_w"] / A["dcdc_eff"]
_need = P["gen_balance_firm_min_kw"] * 1000
# firm-field speed at which the balance with the kit shed just reaches the minimum (traction power linear in v)
_v_ok = (_gdc_v - P["aux_load_w"] / A["dcdc_eff"] - _need) / (VR["cruise_power_firm_field_kw"] * 1000) * P["cruise_speed_kmh"]
_v_ok_kit = (_gdc_v - hotel_gen_hv - _need) / (VR["cruise_power_firm_field_kw"] * 1000) * P["cruise_speed_kmh"]
# genset rating that would meet the minimum with the kit fitted at 15 km/h
_kw_need = (VR["cruise_power_firm_field_kw"] * 1000 + hotel_gen_hv + _need) / A["genset_rect_eff"] / 1000
# V5 FOLLOW-UP operating limit (owner): kit shed, firm-field cruise <= the speed at which the balance is +1500 W, published
# rounded DOWN to 0.1 km/h and capped at the owner's 14.0 km/h; the check is balance >= 1500 W at the published limit.
_v_cap = 14.0
_v_lim = min(_v_cap, math.floor(_v_ok * 10 + 1e-9) / 10)
_bal_at_lim = _gdc_v - VR["cruise_power_firm_field_kw"] * 1000 * _v_lim / P["cruise_speed_kmh"] - P["aux_load_w"] / A["dcdc_eff"]
out["variant_genset_balance"] = dict(
    name=VR["name"], gen_kw=VR["gen_kw"], genset_dc_output_w=round(_gdc_v), cruise_power_firm_field_kw=VR["cruise_power_firm_field_kw"],
    balance_firm_with_cooling_kit_w=round(_bal_v_kit), balance_firm_cooling_kit_shed_w=round(_bal_v_shed),
    min_w=_need, with_kit_ok=_bal_v_kit >= _need, kit_shed_ok=_bal_v_shed >= _need,
    operating_rule=("with a 17.9 kW set the cooling kit is shed on firm-field cruise" if _bal_v_kit < _need else None),
    firm_speed_for_min_kit_shed_kmh=round(_v_ok, 2), firm_speed_for_min_with_kit_kmh=round(_v_ok_kit, 2),
    gen_kw_for_min_with_kit_at_cruise=round(_kw_need, 2),
    balance_hard_with_cooling_kit_w=round(_gdc_v - VR["cruise_power_hard_kw"] * 1000 - hotel_gen_hv),
    balance_soft_with_cooling_kit_w=round(_gdc_v - VR["cruise_power_soft_kw"] * 1000 - hotel_gen_hv),
    operating_limit=dict(
        applies_to="17.9 kW catalogue genset (265 kg variant)", cooling_kit="shed",
        firm_field_cruise_max_kmh=_v_lim, owner_cap_kmh=_v_cap, speed_at_balance_1500w_kmh=round(_v_ok, 3),
        balance_at_limit_w=round(_bal_at_lim, 1), balance_at_limit_ok=bool(_bal_at_lim >= _need),
        rule="with the 17.9 kW catalogue set: cooling kit shed, firm-field cruise <= %.1f km/h" % _v_lim,
        basis="traction power on firm field linear in speed (rolling resistance speed-independent); limit = speed at "
              "balance +1500 W rounded down to 0.1 km/h, capped at 14.0 km/h"),
    procurement_gen_kw_min=P["gen_kw"],
    procurement_note="the procurement requirement stays >= %g kW; the 17.9 kW set is acceptable only with the operating limit"
                     % P["gen_kw"],
    basis="same formulas as power_budget_w (genset DC = kW x rectifier_eff; hotel at the HV side via dcdc_eff)")

# ---- 9b. Casualty-cell heat balance, steady state (V4) ------------------------------------
# Envelope: all six faces of the cell (capsule internal area), U = 1/(1/h_i + t/k_liner + 1/h_o); the armour
# steel resistance is negligible. Solar: sol-air excess on the roof projection (internal L x W),
# dT_sa = alpha x shading x G / h_o, conducted through the roof U. Ventilation: the 50 m3/h intake at ambient
# (the kit duct cools this air). Balance: (UA + m cp)(T_cell - T_amb) = Q_people + Q_elec + Q_solar - Q_cool.
U_env = 1.0 / (1.0 / A["hb_h_inside_w_m2k"] + A["hb_liner_mm"] / 1000 / A["hb_liner_k_w_mk"] + 1.0 / A["hb_h_outside_w_m2k"])
A_env = 2 * (P["cap_len"] * P["cap_wid"] + P["cap_len"] * P["cap_hgt"] + P["cap_wid"] * P["cap_hgt"])
A_roof_proj = P["cap_len"] * P["cap_wid"]
UA = U_env * A_env
G_vent = A["vent_m3_h"] / 3600 * A["hb_air_rho_kg_m3"] * A["hb_air_cp_j_kgk"]
dT_solair = A["hb_roof_solar_absorptance"] * A["hb_shading_factor"] * A["hb_solar_w_m2"] / A["hb_h_outside_w_m2k"]
Q_solar = U_env * A_roof_proj * dT_solair
Q_people = P["casualties"] * A["hb_casualty_w_each"]
Q_int = Q_people + A["hb_electronics_in_cell_w"]
Q_cool = P["cooling_kit_cooling_kw"] * 1000 * P["cooling_kit_fitted"]
T_off = A["hb_ambient_c"] + (Q_int + Q_solar) / (UA + G_vent)
T_on = A["hb_ambient_c"] + (Q_int + Q_solar - Q_cool) / (UA + G_vent)
out["cell_heat_balance"] = dict(
    ambient_c=A["hb_ambient_c"], U_envelope_w_m2k=round(U_env, 3), envelope_area_m2=round(A_env, 3), UA_w_k=round(UA, 2),
    ventilation_w_k=round(G_vent, 2), vent_m3_h=A["vent_m3_h"],
    roof_projection_m2=round(A_roof_proj, 3), solar_w_m2=A["hb_solar_w_m2"], shading_factor=A["hb_shading_factor"],
    solair_excess_k=round(dT_solair, 2), q_solar_w=round(Q_solar, 1),
    q_casualties_w=Q_people, q_electronics_w=A["hb_electronics_in_cell_w"], q_internal_w=Q_int,
    q_cooling_kit_w=Q_cool, cooling_kit_cop=round(Q_cool / P["cooling_kit_w"], 2) if P["cooling_kit_w"] else None,
    t_cell_kit_off_c=round(T_off, 1), t_cell_kit_on_c=round(T_on, 1),
    kit_capacity_to_hold_ambient_w=round(Q_int + Q_solar, 1),
    basis="steady state; sensible heat only (no latent load, no thermal mass, no transient); film coefficients, "
          "absorptance and the ventilation term ASSUMED; kit capacity 1.0 kW at +45 C is the owner's figure",
)

# ---- 10. Transport and lifting ------------------------------------------------------------
L, W, H = V["overall_len_m"], V["overall_wid_m"], V["overall_hgt_m"]
ci, cd = A["c20_internal_m"], A["c20_door_m"]
out["transport"] = dict(
    vehicle_lwh_m=[L, W, H], container_internal_m=ci, container_door_wh_m=cd,
    fits_20ft=(L <= ci[0] and W <= cd[0] and H <= cd[1]),
    clearance_m=dict(length=round(ci[0] - L, 3), door_width=round(cd[0] - W, 3), door_height=round(cd[1] - H, 3)),
    mast_stow_allowance_m=A["mast_stow_allowance_m"],
    fits_20ft_with_stowed_mast=(L <= ci[0] and W <= cd[0] and H + A["mast_stow_allowance_m"] <= cd[1]),
    door_height_clearance_with_stowed_mast_m=round(cd[1] - H - A["mast_stow_allowance_m"], 3),
    two_vehicles_end_to_end=(2 * L <= ci[0]),
    mass_kg=PERF["gross_mass_kg"],
    lift_load_per_point_kn=round(PERF["gross_mass_kg"] * 9.81 * A["lift_dyn_factor"] / A["lift_points"]
                                 / math.sin(math.radians(A["lift_sling_angle_deg"])) / 1000, 1),
    lift_dyn_factor=A["lift_dyn_factor"], sling_angle_deg=A["lift_sling_angle_deg"],
)

out["assumptions"] = A
out["hotel_breakdown_check"] = dict(sum_w=hotel_sum, spec_w=P["aux_load_w"], reserve_w=hotel_reserve)

with open(os.path.join(HERE, "electrical.json"), "w") as f:
    json.dump(out, f, indent=2)

if __name__ == "__main__":
    print(json.dumps({k: v for k, v in out.items() if k != "assumptions"}, indent=1))
