#!/usr/bin/env python3
"""Generate out/Fischer26E - Specification.md: the one-page specification sheet, every number from the module that owns it.

Not a layer-3 analysis module (no selfcheck of its own); a page generator in the `gen_26e_*` family, discovered by build_all.
It exists because the sales page (F.7E) carries figures the package has shown to be wrong (4 h, 29 kg, EUR 25-45k): this sheet
is the one a buyer should see. It states the maturity on the first line and labels every figure that rests on an assumption.
"""
import glob
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_ops as ops
import fischer26e_rec as rec
import fischer26e_isr as isr
import fischer26e_env as env
import fischer26e_mass as mass
import fischer26e_mfg as mfg
import fischer26e_wind as wind
import fischer26e_nav as nav
import fischer26e_aj as aj
import fischer26e_cell as cell

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Specification.md")


def main():
    N_MODULES = len(glob.glob(os.path.join(HERE, 'fischer26e_*.py')))
    M = pd.MISSION
    t_st = pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]
    md = f"""# Fischer 26E — Specification sheet (revision 13, generated)

**Maturity: TRL 2, analysis only.** Every figure on this sheet is computed by the engineering package from stated inputs; none
has been measured, flown or simulated except where a line says so. A figure marked † rests on an input the package labels
ASSUMED. The design package itself ({N_MODULES} executable modules, {len(__import__('provable_claims').CLAIMS)} independently re-computed claims, a requirements
register) is the product; the aircraft is its subject. This sheet supersedes every number on the F.7E encyclopedia page.

## What it is
A battery-electric, catapult-launched, parachute-recovered fixed-wing ISR aircraft: a cooled-MWIR zoom turret on the belly, a
MANET mesh radio with Starlink Mini backhaul, two wing mast gimbals and a dorsal dome mast. No weapon, no dispensable store.
Designed to hold station at {pd.H_AGL_DESIGN:,.0f} m AGL as a flying communications mast with mapping on top, and to complete its
sortie with no satellite navigation and no link from the rail to the canopy.

## Airframe
| | |
|---|---|
| MTOW | **{pd.MTOW:.1f} kg** (composed from the parts list: {mass.MTOW_COMPOSED:.1f} kg) |
| Wing | {pd.S_REF:.2f} m², span {pd.B_SPAN:.2f} m, AR {pd.AR:.0f}, SD7062 section, two-piece on a carry-through |
| Pod | {pd.L_POD:.2f} m; twin booms; h-tail span {pd.B_HT:.2f} m |
| Turret | {pd.GIMBAL_D*1e3:.0f} mm cooled-MWIR zoom ball, {pd.GIMBAL_MASS:.2f} kg, fixed (no retract) |
| Pack | 12S{pd.PACK['P']}P silicon-anode 21700, {pd.PACK['E_nom']:,.0f} Wh nominal, {pd.E_USABLE_WH:,.0f} Wh usable, {pd.PACK['m_pack']:.1f} kg † (cell quote-only, unmeasured: R-PD-CELL) |
| Motor / prop | {pd.MOTOR_P_MAX_W/1e3:.1f} kW class pusher, 32 in folding |
| Limit load | +{sd.N_LIMIT_POS:.2f} g (gust-critical); V_D {sd.V_D:.1f} m/s EAS; flutter cleared by analysis to {1.2*sd.V_D:.1f} m/s (GVT pending) |

## Performance (ISA day, clear air, design field {pd.FIELD_ELEV_DESIGN:,.0f} m)
| | |
|---|---|
| On station | **{t_st:.2f} h** at {pd.H_AGL_DESIGN:,.0f} m AGL with relay and mapping on; requirement 1.5 h (+{(t_st-1.5)*60:.1f} min) |
| Station speed | {pd.V_CRUISE_DESIGN:.1f} m/s TAS ({pd.V_CRUISE_EAS:.1f} m/s EAS), L/D {pd.LD_CRUISE:.1f}, {M['P']:.0f} W at the pack of which {pd.HOTEL_W:.0f} W hotel |
| Sortie | climb {M['t_climb']/60:.0f} min, station 90 min, glide-down {M['t_desc']/60:.0f} min: {nav.T_SORTIE_S/3600:.2f} h rail to canopy |
| Wind at station height | holds a ground-fixed orbit to {wind.W_HOLD_CRUISE:.0f} m/s at cruise, {wind.W_HOLD_CMAX:.0f} m/s at V_Cmax for {wind.T_STATION_CMAX_H:.2f} h † |
| Cold corner | −40 °C air at station: {env.T_ARCTIC_WITH_HEATER_H:.2f} h with the heaters; ground soak −40 °C |
| Hot corner | 1,500 m field, ISA+35: {pd.endurance_at(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0]:.2f} h (outside the requirement as written) |
| Icing | not cleared; {env.T_ICED_STATION_H:.2f} h if entered inadvertently, exit required |
| Temperature envelope | {pd.T_AMB_MIN:+.0f} to {pd.T_AMB_MAX:+.0f} °C ambient (avionics bay heated; hot side open, R-ENV-12) |

## Sensor
| | |
|---|---|
| MWIR 300 mm | GSD {isr.GSD_MWIR_300:.2f} m at nadir from {pd.H_AGL_DESIGN:,.0f} m; NIIRS {isr.NIIRS_MWIR_300_NORDIC:.1f} (night, Nordic); NIIRS 7 not reachable |
| EO ID channel | GSD {isr.GSD_EO_ID:.3f} m; NIIRS {isr.NIIRS_EO_ID_NORDIC:.1f} (day) |
| Geolocation | CEP50 {isr.CEP50_NADIR:.1f} m at nadir with GNSS; {nav.GEO_CEP50_TRN_NADIR:.1f} m on the image chain without GNSS † |

## Links, navigation, denial
| | |
|---|---|
| Mesh radio | {sysm.RADIO_TIERS[sysm.RADIO_BASELINE]['name']}; ground reach {aj.R_GND_M/1e3:.0f} km to a 15 m mast at the base rate; air-to-air {aj.A2A_M/1e3:.0f} km |
| Backhaul | Starlink Mini, {sysm.SL_UPLINK_MBPS:.0f} Mbit/s uplink †; policy and in-motion terms unresolved (R-NAV-8) |
| C2 | {sysm.F_C2_HZ/1e6:.0f} MHz MAVLink2 signed, rear-area link only (band legality for the theatre unverified) |
| GNSS | never primary: EKF source set 1 is the onboard image-referenced chain ({nav.TRN_SIGMA_M:.0f} m †); 4-element CRPA L1+L5 †; GNSS taken only when validated |
| Link loss | Continue; no autonomous action returns to the launch site; recovery at a pre-planned rally point; hard time ceiling {nav.T_DEPLOY_CEILING_S/3600:.2f} h after arming |
| Jamming | mesh J/S tolerance {aj.BASE_AC['JS_tol']:+.1f} dB baseline; with the hardening fit a 100 W jammer must be inside {aj.STANDOFF_STACK_AC[100.0]/1e3:.0f} km (ground hop) / {aj.STANDOFF_STACK_A2A[100.0]/1e3:.1f} km (air-to-air) / {aj.GNSS_TOP_SHIELD_STANDOFF[100.0]/1e3:.1f} km (GNSS) † |
| Silent profile | every emitter off, product recorded onboard, offloaded at the rally |

## Launch, recovery, operations
| | |
|---|---|
| Launcher | pneumatic rail {ops.RAIL_L:.2f} m, stroke {ops.STROKE:.1f} m, folds in two; trained into wind; mean crosswind limit {ops.XWIND_MEAN_LIMIT:.1f} m/s (8 m/s requirement not met: R-SD-XWIND) |
| Recovery | {rec.S_O:.1f} m² reefed cross canopy, 4 stages, airbag; release {rec.H_DEPLOY_NOM:.0f} m AGL; sink {rec.V_SINK:.1f} m/s; surface-wind limit {ops.V10_RECOVERY_LIMIT:.0f} m/s |
| 24 h overwatch | {ops.N_AC_FLEET} aircraft, {ops.N_PACKS} packs, {ops.N_CHARGERS} chargers per station (calm-air figure; wind-adjusted in `wind`) |
| Pack life | the 5% station margin is a {cell.FADE_BUDGET:.1%} energy margin: about {cell.CYCLES_TO_FADE_BUDGET:.0f} cycles per pack at the class fade rate † (R-CELL-3) |
| Catastrophic rate | {sysm.LAMBDA_CAT:.1e}/FH on class figures † against a 1e-6 objective; recovery is demanded every flight; SORA ground-risk case required (R-SYS-11) |

## Cost (first unit, EUR, rev 7 BOM)
| | |
|---|---|
| First unit | **EUR {mfg.UNIT_T1_LO/1e3:.0f}k – {mfg.UNIT_T1_HI/1e3:.0f}k** (the turret is {mfg.COST['payload']['total'][0]/mfg.UNIT_T1_LO:.0%} of the low figure); 10th unit EUR {mfg.UNIT_10TH[0]/1e3:.0f}k – {mfg.UNIT_10TH[1]/1e3:.0f}k |
| Hardening fit | + EUR {aj.FIT_EUR:,.0f} class figure †, +{aj.FIT_KG:.2f} kg |
| F.7E page said | EUR {mfg.F7E_UNIT_COST_LO/1e3:.0f}k – {mfg.F7E_UNIT_COST_HI/1e3:.0f}k, 29 kg, 4 h: superseded |

## What the buyer gets
The executable design package (pure Python, deterministic, every number re-derivable), {N_MODULES} generated chapter pages, the ArduPlane
parameter set and Lua scripts (generated, SITL-flown at rev 4, rev 8–13 changes unflown), the SITL flight model, the drawing set and
OpenSCAD source, the wiring schematic and pin-outs, the operating manual, the QA, configuration-management and training documents,
the SORA determination, the GCS definition, the fleet life-cost model, the test plan, the ICD, the cell test specification and bench
reducer, the requirements register, the Jetson navigation decision logic as a tested reference implementation (not flight software),
and the handovers. Not included: a released CAD model (the loft and SCAD are generated geometry with ASSUMED general tolerances),
any measured data, flight-cleared software, the image matcher, an authority-accepted safety case, or any export classification.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
All rights reserved; not for distribution without the owner's written consent. Export-control status: see `Fischer26E - Ownership, Licence and Export Control.md`
(every classification is open). Generated by `make_26e_spec.py`; re-run the package to regenerate.
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
