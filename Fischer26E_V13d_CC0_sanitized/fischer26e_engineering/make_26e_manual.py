#!/usr/bin/env python3
"""Generate out/Fischer26E - Operating Manual.md: the operator's and maintainer's manual, every figure from the module that owns it.

A page generator in the `gen_26e_*` family (discovered by build_all). It is written for the crew, not the engineer: numbered
procedures, limits in bold, the reason for each limit named in brackets as the owning module and symbol. Where a figure rests on
an ASSUMED input it carries †. Nothing here has been flown; the manual is the procedure the flight-test plan (`ftp`) will prove
and amend.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_ops as ops
import fischer26e_rec as rec
import fischer26e_env as env
import fischer26e_flutter as flutter
import fischer26e_mfg as mfg
import fischer26e_nav as nav
import fischer26e_modes as modes
import fischer26e_wind as wind
import fischer26e_cell as cell
import fischer26e_hard as hard

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Operating Manual.md")
from owner_line import OWNER_LINE, OWNER_LINE_SVG  # inventor + rights owner (rev 13c)
M = 60.0


def main():
    S = pd.MISSION
    life_sorties = {k: flutter.life_sorties(k) for k in flutter.FATIGUE}      # Miner sum over N_SORTIES_LIFE -> life = N / D
    worst_detail = min(life_sorties, key=lambda k: life_sorties[k])
    md = f"""# Fischer 26E — Operating and maintenance manual (revision 13, generated)

{OWNER_LINE}

**Status.** This manual is generated from the engineering package. The aircraft has not flown; every limit below is an analysis
figure (owner in brackets), and the flight-test plan (`ftp`) proves or amends each one in order. A figure marked † rests on an
input the package labels ASSUMED. Read `Fischer26E - Specification.md` first.

## 1. Limits (never exceed)

| limit | value | owner |
|---|---|---|
| MTOW | **{pd.MTOW:.1f} kg** | `pd.MTOW` |
| CG range (full set, % MAC) | aft static margin ≥ {sd.SM_GATE_LO:.0%} with the design margin; nose ballast station at x {pd.X_BALLAST*1e3:.0f} mm | `sd`, `mass` |
| Airspeed | V_min {pd.CAT_EXIT_V_FACTOR*pd.stall_speed(pd.MTOW, pd.RHO_SL):.1f}, cruise {pd.V_CRUISE_EAS:.1f}, V_Cmax **{sd.V_CMAX:.1f}**, V_D {sd.V_D:.1f} m/s EAS (V_D is never flown) | `pd`, `sd`, `ftp` R-FTP-3 |
| Load factor | +{sd.N_LIMIT_POS:.2f} / {sd.N_LIMIT_NEG:.2f} g limit | `sd.N_LIMIT_POS` |
| Bank | {modes.ROLL_LIMIT_DEG if hasattr(modes, 'ROLL_LIMIT_DEG') else 31}° (cruise speed reaches V_min × √n); {wind.BANK_HOLD_MAX_DEG:.0f}° downwind in a windy orbit † | `ardu`, `wind` |
| Wind at station height | hold a ground-fixed orbit to **{wind.W_HOLD_CRUISE:.0f} m/s** at cruise, {wind.W_HOLD_CMAX:.0f} m/s at V_Cmax (station {wind.T_STATION_CMAX_H:.2f} h) † | `wind` R-WIND-1/3 |
| Surface wind, launch | mean ≤ **{ops.XWIND_MEAN_LIMIT:.1f} m/s** crosswind component; rail trained into wind; never a tailwind component; mean wind ceiling {ops.W_LAUNCH_MAX:.0f} m/s | `ops` 1c, `sd` R-SD-XWIND |
| Surface wind, recovery | ≤ **{ops.V10_RECOVERY_LIMIT:.0f} m/s** at 10 m in the required field | `ops` 2, `rec` |
| Ambient | {pd.T_AMB_MIN:+.0f} to {pd.T_AMB_MAX:+.0f} °C; above +{env.T_PACK_LAUNCH_GATE_C:.0f} °C pack temperature do not launch | `pd`, `env.T_PACK_LAUNCH_GATE_C` |
| Visible moisture | **no flight in cloud or precipitation at a static air temperature below {env.R_ENV7_BAND_C[0]:+.0f} °C** (icing); if entered, declare icing (SCR_USER2) and leave the cloud; station {env.T_ICED_STATION_H:.2f} h if entered | `env` R-ENV-7, `ops` R-OPS-16 |
| Station altitude | {pd.H_AGL_DESIGN:,.0f} m AGL design; fence cap {modes.FENCE_ALT_MAX_M:.0f} m AGL † | `pd`, `modes` |
| Pack | discharge cut {sysm.V_CELL_CUT_SOFT:.1f} V/cell; charge ≤ {sysm.CHARGE_C_MAX:.1f} C, never below +{sysm.T_CHARGE_MIN_C:.0f} °C cell; store and ship at {ops.SOC_STORE:.0%} SOC | `sys` R-SYS-4/6, `ops` |
| Deployment | release at **{rec.H_DEPLOY_NOM:.0f} m AGL** nominal; no survivable deployment from an upset below {rec.H_MIN_UPSET:.0f} m AGL; canopy only with the prop stopped and folded | `rec` R-REC-4 |
| Catapult | reservoir {ops.P0_DESIGN_G/1e5:.2f} bar(g) design field, **{ops.P0_CORNER_G/1e5:.2f} bar(g)** hot-and-high corner; hold-down {ops.HOLD_DOWN_N:.0f} N at the wind ceiling | `ops` 1, 1c |

## 2. Pre-flight (≈ {(ops.T_PREFLIGHT_S + ops.T_COOLDOWN_S)/M:.0f} min)

1. **Airframe.** Wing root: {sd.N_ROOT_BOLT} × M{sd.D_ROOT_BOLT*1e3:.0f} torqued and witness-marked; boom roots {sd.N_BOOM_BOLT} × M{sd.D_BOOM_BOLT*1e3:.0f} each; control surfaces free, no play; prop folds and unfolds freely, hub tight [`sd` §4].
2. **Pack.** Serial logged; OCV within the lot band; temperature ≥ +{sysm.T_CHARGE_MIN_C:.0f} °C for charging, pack set-point +{env.T_SET_PACK_C:.0f} °C on the umbilical in the cold; at −40 °C soak the umbilical warm-up takes **{env.WARMUP['t']/M:.0f} min at {env.WARMUP['P']:.0f} W** (pack) and {env.BAY_WARMUP['t']/M:.0f} min at {env.P_BAY_WARMUP_W:.0f} W (avionics bay) [`env` §2, §8a].
3. **Recovery system.** Canopy repacked within its pack life; {rec.N_CUTTERS} reefing cutters and the pilot-chute charge serial-logged and armed last; airbag blower test; hatch latch free [`rec`].
4. **Cryocooler.** On the umbilical **{ops.T_COOLDOWN_S/M:.0f} min** before launch; turret cold before the rail [`ops` timeline].
5. **Avionics.** Parameter file hash matches the manifest (operations set, never the flight-test overlay: R-MODES-6); rally point, fence and the sortie's map tiles loaded; EKF origin set from the surveyed launch point (`SET_GPS_GLOBAL_ORIGIN`); `SCR_USER1 = 1` (recovery script armed); ARMING_CHECK {modes.ARMING_CHECK_OPS} (no GPS, no RC) [`modes` §4–5, `nav`].
6. **Radios.** Mesh radio firmware hash checked; MAVLink2 signing keys loaded; EMCON profile set (silent sortie: every emitter off, R-HARD-3) [`Fischer26E - Radio Security.md` §3, `hard` §5].
7. **Catapult.** Rail trained into wind within the heading tolerance; reservoir to the field's pressure (above); hold-down latched; area clear to the recovery zone.
8. **Weather.** Station wind forecast at ~650 hPa against the hold limit; surface wind against the launch and recovery limits; no visible moisture below {env.R_ENV7_BAND_C[0]:+.0f} °C on the climb or the station.

## 3. Launch

1. ARM in AUTO from the GCS; the throttle comes on at the rail acceleration threshold (TKOFF_THR_MINACC); the crew fires the rail.
2. Exit at {pd.CAT_EXIT_V_FACTOR:.1f} V_s; NAV_TAKEOFF to {rec.H_MIN_UPSET:.0f} m, then the climb loiter over the field to {pd.H_AGL_DESIGN:,.0f} m AGL in about **{S['t_climb']/M:.0f} min** [`pd.MISSION`].
3. **Rail abort:** DISARM before the rail fires, or the rail's own interlock. There is no abort after the rail fires: the aircraft flies.
4. Ground hazard: stand clear of the prop disc ({2*ops.R_PROP*1e3 if hasattr(ops, 'R_PROP') else 813:.0f} mm) and of the rail's travel; the reservoir is a pressure vessel [`ops` §4].

## 4. The sortie

* The aircraft flies the whole sortie in AUTO: climb, transit, **{pd.T_ONSTATION_REQ*M:.0f} min** on station, the glide-down at V_Cmax, the rally loiter, the release. Planned airborne time **{nav.T_SORTIE_S/3600:.2f} h**; the recovery script's hard time ceiling is {nav.T_DEPLOY_CEILING_S/3600:.2f} h after arming [`nav` §6, `modes` §2].
* **Operator commands** (MAVLink, signed): HOLD (LOITER), RESUME (AUTO), GOTO (GUIDED), RE-PLAN RALLY, RECOVER NOW (RTL → rally), DEPLOY NOW (canopy, above {rec.H_MIN_UPSET:.0f} m AGL unless the aircraft is already lost), EMCON [`modes` §5].
* **Link loss, either or both:** nothing changes; the mission continues; the sortie ends at the rally point on its planned timeline. **No autonomous action ever returns the aircraft to the launch site.** Do not re-position the launch team to "help" a silent aircraft; it is not coming [`nav` R-NAV-5].
* **GNSS jammed or spoofed:** the aircraft navigates on the onboard map (image chain) by design; GNSS is a validated bonus. Expect position accuracy of the order of {nav.TRN_SIGMA_M:.0f} m on the image chain †, {nav.VIO_SIGMA_STATION_M:.0f} m on VIO over featureless ground †, and {nav.DR_SIGMA_OUTAGE_M/1e3:.1f} km per {nav.T_LINK_OUTAGE_DESIGN_S/M:.0f} min on dead reckoning if both fail [`nav` §3].
* **Jammer in view:** the mesh falls to its lowest rate; the second band is keyed; RSSI is logged and two nodes' reports give a jammer fix to about ±{hard.aj.JAMMER_FIX['sigma_x']/1e3:.0f} km (R-AJ-5) [`aj` §4].
* **Energy low:** BATT_LOW → RTL to the rally (the rally leg is inside the threshold); BATT_CRT → canopy where it is [`ardu`, `modes` §3].

## 5. Recovery

1. The aircraft arrives at the rally point at {rec.H_DEPLOY_NOM:.0f} m AGL, holds speed and height for 10 s, and releases: motor braked, prop folded, hatch off, pilot chute, {rec.N_STAGES} reefed stages, airbag; touchdown at **{rec.V_SINK:.1f} m/s** about {ops.DESCENT_NOM['t']/M:.0f} min after release; drift per the surface wind [`rec`, `ops` §2].
2. **Recovery zone:** radius {nav.ZONE_R_TRN_M/1e3:.2f} km on the image chain, {nav.ZONE_R_DR_SORTIE_M/1e3:.1f} km on dead reckoning alone, at the {ops.V10_RECOVERY_LIMIT:.0f} m/s wind limit; clear it [`nav` R-NAV-7].
3. On the ground: approach from upwind; **safe the unfired cutters and the pilot-chute charge first**; collapse the canopy (two crew above {ops.V10_CREW_ONE:.1f} m/s †); disconnect the pack; offload the product by cable (silent sortie); the aircraft and the team leave by separate routes [`ops` §2, §4, `hard` §5].
4. Turnaround **{ops.T_TURNAROUND_S/M:.0f} min**: pack swap, recovery module swap, inspection (§7) [`ops` timeline].

## 6. Pack handling

* Charge at ≤ {sysm.CHARGE_C_MAX:.1f} C, {ops.CHG['t']/3600:.1f} h to full on the {sysm.CHARGER_P_W/1e3:.1f} kW field charger; **never below +{sysm.T_CHARGE_MIN_C:.0f} °C** cell temperature (plating) [`sys` R-SYS-6, `ops`].
* Store and transport at {ops.SOC_STORE:.0%} SOC (IATA PI 965 ceiling adopted); packs separated from the aircraft and from each other by **{ops.SEP_STORAGE:.1f} m** †: a full-pack thermal runaway releases {ops.E_TR_KJ/1e3:.0f} MJ † [`ops` §4a].
* Pack life: the mission's energy margin is {cell.FADE_BUDGET:.1%}, so a pack is retired for this mission once a capacity check (C2 of `cell`) shows it below {cell.FRAC_AT_REQ:.1%} of its new capacity; at the class fade rate that is about **{cell.CYCLES_TO_FADE_BUDGET:.0f} cycles** † (R-CELL-3). Log every cycle [`cell` §4].
* A pack that has been dropped, swollen, or exposed above +{env.T_PACK_LAUNCH_GATE_C:.0f} °C is quarantined at the storage separation and not flown.

## 7. Inspection and life

* **Every sortie:** control surfaces and hinges; prop hub and fold; shoe fitting for bearing damage (R-FLUT-FAT-2); boom roots; canopy and lines for burns and tears; airbag; the hatch; the turret window.
* **Every 10 sorties †:** root fitting bolts re-torqued; boom tube for cracks at the root; pack retention; harness chafe at the frames.
* **Fatigue:** on `flutter`'s spectrum (one launch, the gust exceedances, one opening shock, one airbag landing per sortie) the shortest detail life is the {worst_detail} at {life_sorties[worst_detail]:,.0f} sorties, far beyond the {flutter.N_SORTIES_LIFE:,}-sortie airframe life, so no component is life-limited by fatigue analysis; the intervals above are damage-tolerance inspections, ASSUMED until the fatigue coupons (R-FLUT-FAT-1) and the first airframe's inspections set them.
* **Life-limited by the analysis:** the pack (above); the reefing cutters and pilot charge (one event each); the canopy (repack life per the maker †).
* **Acceptance test:** {len(mfg.ATP)} ATP items (`mfg`), the pack's usable energy (ATP-22 ≥ {mfg.E_REQ_AT_BOM:,.0f} Wh) and the compass swing at cruise current (ATP-49) among them; the ATP is run before first flight and after any pack, radio or turret change.

## 8. The silent sortie

Default where jamming or direction finding is expected: every emitter off from the rail to the canopy (mesh radio, C2, Starlink,
ID beacon, dome); the product is recorded onboard ({hard.RECORDER_GB_PER_SORTIE:.1f} GB per station) and offloaded by cable at the
rally; station {hard.T_SILENT_FROZEN_H:.2f} h; the identification beacon's silence is the operator's decision (R-HARD-5) [`hard` §5].

## 9. What this manual does not cover

The ground control station (not defined); the Jetson navigation software (specified, not written); a safety case (R-SYS-11, SORA);
field repair; spares. All are open items in `Fischer26E - Completion Status.md`.

Generated by `make_26e_manual.py`. All rights reserved; not for distribution without the owner's written consent; export-control status in
`Fischer26E - Ownership, Licence and Export Control.md`.
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
