#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26ele_ops.md from fischer26ele_ops.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd26e
import fischer26e_ops as ops26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_ops as ops

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26ele_ops.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ops.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def dfmt(a, b):
    """Cell text for a delta row: integers stay integers, magnitudes pick their decimals."""
    def f(v):
        if isinstance(v, int):
            return f"{v:d}"
        if abs(v) >= 1000:
            return n(v, 0)
        if abs(v) >= 100:
            return n(v, 1)
        if abs(v) >= 10:
            return n(v, 2)
        return n(v, 3)
    d = b - a
    return f(a), f(b), (f"{d:+d}" if isinstance(d, int) else f"{d:+,.3f}" if abs(d) < 10 else f"{d:+,.2f}")


def main():
    listing = capture()
    P = ops.PA_PER_BAR
    A = ops.ADOPTED

    launch_rows = "\n".join(
        f"| {r['name']} | {r['h']:.0f} | {r['dT']:.0f} | {round(r['DA']):d} | {r['V_exit']:.2f} | {r['p0'] / P:.3f} | "
        f"{r26['p0'] / P:.3f} | {r['n_pk']:.3f} | {r26['n_pk']:.3f} |"
        for r, r26 in zip(ops.LAUNCH_ROWS, ops.LAUNCH_ROWS_26E))
    gate_rows = "\n".join(
        f"| {ops.GATE_TEXT[k]} | {n(ops.LIMITS_LE_ISA[k][0], 0)} | {n(ops.LIMITS_LE_ISA[k][1], 0)} | "
        f"{n(ops.LIMITS_LE_HOT[k][0], 0)} | {n(ops.LIMITS_LE_HOT[k][1], 0)} |" for k in ops.GATES)
    wind_rows = "\n".join(
        f"| {Wm:+.1f} | {ops.wind_credit(Wm):+.2f} | {r['p0'] / P:.3f} | {r['n_pk']:.3f} | {ops.CAT_G_MAX - r['n_pk']:+.3f} |"
        for Wm, r in ops.WIND_ROWS)
    head_rows = "\n".join(f"| {Wm:.1f} | ±{tol:.1f} |" for Wm, tol in ops.HEADING_ROWS)
    transit_rows = "\n".join(
        f"| {Wm:.1f} | {a['E_tr']:.0f} | {a['t_on']:.2f} | {b['E_tr']:.0f} | {b['t_on']:.2f} |"
        for Wm, a, b in ops.TRANSIT_WIND_ROWS)
    orbit_rows = "\n".join(
        f"| {o['phi']:.1f} | {o['n']:.3f} | {o['R']:.0f} | {o['T']:.0f} | {o['drift']:.0f} | {o['band_use']:.0f} | {o['P']:.0f} |"
        for o in ops.ORBITS)
    dead_rows = "\n".join(
        f"| {r['V10']:.1f} | {r['W_aloft']:.1f} | {r['glide'] / 1000:.1f} | {r['behind'] / 1000:.1f} | "
        f"{r['drift'] / 1000:.2f} | {r['chute_behind'] / 1000:+.2f} |" for r in ops.DEADSTICK_ROWS)
    time_rows = "\n".join(f"| {nm} | {t / 60:.1f} | {occ} |" for nm, t, occ, _ in A["tl"])
    fleet_rows = "\n".join(
        f"| {c['key']} | {c['label']} | {c['P_ch'] / 1000:.1f} | {c['t_turn'] / 60:.1f} | {c['cycle'] / 3600:.2f} | {c['n_ac']} | "
        f"{c['n_sets']} | {c['n_ch']} | {c['c_main']['t'] / 3600:.2f} | {c['c_nose']['t'] / 3600:.2f} | {c['person_min']:.0f} |"
        for c in ops.FLEET_CASES)
    day_rows = "\n".join(f"| {nm} | {v / 1000:.2f} |" for nm, v in ops.DAY_ROWS)
    rec_rows = "\n".join(
        f"| {V10:.1f} | {dp['t']:.1f} | {dp['drift']:.0f} | {dp['R95']:.1f} | {side:.0f} |"
        for V10 in ops.V10_REC_ROWS for side, dp, dr in (ops.field_needed_le(V10),))
    tr_rows = "\n".join(
        f"| {c['label']} | {c['n']} | {c['E_kJ'] / 1000:.2f} | {c['T']:.0f} | {c['Q']:.1f} | {c['r_ign']:.2f} | "
        f"{c['r_esc']:.2f} | {c['r_con']:.2f} |" for c in ops.TR_CASES)
    mass_rows = "\n".join(f"| {nm} | {kg:.3f} | {basis} | {d:+.3f} |" for nm, kg, basis, d in ops.MASS_DELTAS)
    delta_rows = "\n".join(
        f"| {name} | {dfmt(a, b)[0]} | {dfmt(a, b)[1]} | {dfmt(a, b)[2]} | {cause} |" for name, a, b, cause in ops.DELTA_ROWS)
    req_rows = "\n".join(f"| **{rid}** | {text} |" for rid, text in ops.REQUIREMENTS)
    papi_rows = "\n".join(f"| {fid} | `{where}` | {binds} | {did} |" for fid, where, binds, did in ops.PARENT_API_FINDINGS)
    up_rows = "\n".join(f"| {fid} | `{sym}` | {a} | {b} | {why} |" for fid, sym, a, b, why in ops.UPSTREAM_FINDINGS)

    md = f"""<a id="fischer26ele-ops"></a>
<!-- page: /chapters/fischer26ele-operations.html | slug: fischer26ele-operations -->

```yaml
id: "F.LE-OPS"
title: Fischer 26E-LE — Operations (launcher, stand-off sortie, three-up, charging, recovery, hazards)
cluster: FISCHER26
source: /chapters/fischer26ele-operations.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.LE-MASS", "F.E-OPS"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Operations (launcher, stand-off sortie, three-up, charging, recovery, hazards)

*Source page:* `/chapters/fischer26ele-operations.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-OPS

*Summary:* The 26E's pneumatic launcher called at the EW mass (reservoir pressure, peak g, density-altitude ceilings, wind on the rail, crosswind heading rule), the stand-off sortie at {pd.H_AGL_STATION:,.0f} m AGL {pd.STANDOFF_MIN_KM:.0f}–{pd.STANDOFF_MAX_KM:.0f} km behind the FLOT (climb, transit, loiter turn, dead-stick glide and parachute drift against the FLOT), the three-up rotation with the forward-module question priced both ways, the charge of the {ops.N_STR}P set, the airframes, pack sets, chargers, fuel and crews per 24 h, the recovery field for the EW canopy, and the ground hazards of the {ops.N_STR}P set with the forward module in the nose. The radio-frequency content is a distance scale only. Every function is the 26E's (`fischer26e_ops.py`), called at the 26E-LE's numbers; the pack and the station time are the composed aircraft's (`fischer26ele_mass.py`: {pd.PACK['S']}S{ops.N_STR}P, {ops.T_STATION_COMPOSED_H:.2f} h at zero radius). Computed by `fischer26ele_ops.py`; this page is generated from it.

> **KEY TAKEAWAY:** At the composed {n(ops.MTOW_COMPOSED, 2)} kg (26E {n(ops26e.MTOW, 2)} kg) the corner needs **{ops.P0_CORNER_G / P:.2f} bar(g)** (26E {ops26e.P0_CORNER_G / P:.2f}) and peaks at **{ops.N_X_PEAK_CORNER:.2f} g** against the {ops.CAT_G_MAX:.1f} g allowable, a margin of {ops.N_X_MARGIN_CORNER:.3f} g that a tailwind of **{ops.TAILWIND_MAX_CORNER:.2f} m/s** uses up, so the rail is pointed into the wind, and the g gate caps launch at **{n(ops.DA_CEILING_HOT, 0)} m** density altitude on a +{pd.DT_HOT:.0f} K day ({n(ops.H_LAUNCH_LIMIT_HOT, 0)} m field elevation). The sortie is where layer 1 is optimistic: its {ops.T_STATION_PD_H:.2f} h on station ({pd.PACK['P']}P, no trim) becomes {ops.T_STATION_COMPOSED_H:.2f} h for the composed aircraft ({ops.N_STR}P, trimmed) and **{ops.T_STATION_H:.2f} h** once the {ops.E_TRANSIT_WH:.0f} Wh homeward cruise is paid, and the {pd.THREE_UP}-up rotation that follows needs **{ops.N_AC_FLEET} airframes** (layer 1: {pd.FLEET['n']}), **{ops.N_PACKS} pack sets**, **{ops.N_CHARGERS} field chargers**, **{ops.N_GENSETS} × {ops.GENSET_KVA_EACH:.0f} kVA** and **{n(ops.FUEL_DAY_L, 0)} L of petrol per 24 h** (26E {n(ops26e.FUEL_DAY_L, 0)} L), with {ops.SORTIES_PER_DAY:.1f} launches a day. Swapping BOTH modules (turnaround {ops.T_TURN_S / 60:.0f} min) is the only option that keeps the fleet that size: charging the {ops.N_STR}P set in place ties an airframe up for {ops.FLEET_CASES[3]['t_turn'] / 3600:.1f} h and needs {ops.FLEET_CASES[3]['n_ac']} airframes. Recovery is the 26E's ({n(ops.FIELD_REQUIRED_LE, 0)} m field, V10 ≤ {ops.V10_RECOVERY_LIMIT_LE:.1f} m/s, deploy at {n(ops.H_DEPLOY_LE, 0)} m AGL). The new hazard is the **forward module in the nose well next to the crew**: {ops.TR_NOSE['E_kJ'] / 1000:.1f} MJ released in {ops.TR_NOSE['T']:.0f} s, {ops.R_NOSE_ESCAPE:.2f} m to the escape level and {ops.GAS_TO_COMPARTMENT:.0f}× the nose compartment's volume in vent gas, so the compartment needs a **{ops.A_VENT_NOSE_CM2:.0f} cm² vent** to keep the closure panel under its {sd.P_PANEL_LIM:.0f} Pa limit. Operations add **{ops.DELTA_MASS_TOTAL_KG:.3f} kg** to the aircraft. TRL 2: nothing here has been flown.

### 1. The launcher at the EW mass

The adopted rail is the 26E's: {ops.ops26e.STROKE:.1f} m stroke, {ops.ops26e.BORE * 1000:.0f} mm bore, {ops.ops26e.V_RES * 1000:.0f} L reservoir; exit speed is layer 1's {pd26e.CAT_EXIT_V_FACTOR:.1f} V_S at the field. Cylinder rating {ops.ops26e.P_WORK_MAX_BARG:.0f} bar(g), design line {ops.P_DESIGN_LINE_G / P:.1f} bar(g).

| Field | h m | ΔT K | DA m | V_exit m/s | p₀ bar(g) | 26E p₀ | peak g | 26E peak g |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{launch_rows}

Where each launch gate fails (EW mass, adopted rail):

| Gate | std h m | std DA m | hot h m | hot DA m |
|---|---:|---:|---:|---:|
{gate_rows}

Wind on the rail at the corner (headwind credited at {ops.ops26e.LULL_FRAC:.0%}, a tailwind in full):

| Mean headwind m/s | credit m/s | p₀ bar(g) | peak g | margin to {ops.CAT_G_MAX:.1f} g |
|---:|---:|---:|---:|---:|
{wind_rows}

Crosswind: the fins' limit is {ops.XWIND_LIMIT:.2f} m/s at the sea-level exit speed ({ops.XWIND_LIMIT_CORNER:.2f} m/s at the corner) against the {ops.XWIND_REQ:.0f} m/s requirement: {'met' if ops.XWIND_MET else 'NOT met, as on the 26E'}. Heading rule (gust factor {ops.ops26e.GUST_FACTOR:.1f}):

| Mean wind m/s | rail axis within, deg of the wind |
|---:|---:|
{head_rows}

Latch: the weight stops holding the aircraft on the carriage above {ops.W_UPLIFT_ZERO:.2f} m/s mean wind; at the {ops.ops26e.W_LAUNCH_MAX:.0f} m/s ceiling the latch carries {ops.HOLD_DOWN_N:.0f} N ({ops.P_HOLD_DOWN_ULT:.0f} N ultimate against {ops.P_SHOE_SIDE_ULT:.0f} N). The corner peak is {ops.P_SHOE_FWD_ULT:,.0f} N ultimate on the shoe against layer 2's {sd.P_SHOE_ULT_LE:,.0f} N: {'covered' if ops.SHOE_COVERED else 'not covered'}.

### 2. The stand-off sortie

Station {n(pd.STATION_ALT, 0)} m MSL, cruise {ops.V_STATION:.2f} m/s at {n(ops.P_LEVEL_W, 0)} W level (layer 1's polar at the composed {n(ops.MTOW_COMPOSED, 2)} kg {n(ops.P_LEVEL_W - sd.DP_TRIM_W, 0)} W, {n(pd.P_CRUISE_W, 0)} W at pd.MTOW, + layer 2's trim {sd.DP_TRIM_W:.1f} W), **booked on the racetrack hold** at {n(ops.P_STATION_W, 0)} W lap mean (legs {ops.PATTERN_CALM['leg']:,.0f} m, {ops.ORBIT_BANK_DEG:.0f} deg turns at {n(ops.P_TURN_W, 0)} W for {ops.PATTERN_CALM['f_turn']:.1%} of the lap; the fallback orbit {n(ops.P_ORBIT_W, 0)} W throughout); the launch site is {pd.TRANSIT_KM:.0f} km behind it. The climb ({ops.T_CLIMB_S / 60:.1f} min, {n(ops.E_CLIMB_WH, 0)} Wh) covers {ops.SORTIE_CALM['D_climb'] / 1000:.1f} km of track, {'more' if ops.SORTIE_CALM['D_climb'] >= ops.TRANSIT_M else 'less'} than the transit; the descent covers {ops.SORTIE_CALM['D_glide'] / 1000:.1f} km, so {ops.SORTIE_CALM['d_in'] / 1000:.1f} km is cruised home at the best-range speed {ops.V_BR:.2f} m/s: {ops.E_TRANSIT_WH:.0f} Wh. **Station time left: {ops.T_STATION_H:.2f} h** (layer 1 {ops.T_STATION_PD_H:.2f}, after trim {ops.T_STATION_TRIM_H:.2f}, composed aircraft {ops.T_STATION_COMPOSED_H:.2f}).

| Wind aloft m/s | out-headwind E_tr Wh | station h | out-tailwind E_tr Wh | station h |
|---:|---:|---:|---:|---:|
{transit_rows}

Loiter turn at {ops.V_STATION:.2f} m/s inside the {ops.BAND_WIDTH_M / 1000:.0f} km band (stall margin allows {ops.PHI_STALL_DEG:.1f}° of bank):

| Bank ° | n g | radius m | period s | drift per orbit at {ops.W_ORBIT:.0f} m/s, m | band used m | power W |
|---:|---:|---:|---:|---:|---:|---:|
{orbit_rows}

Dead stick from {pd.H_AGL_STATION:,.0f} m AGL: {ops.GLIDE_STILL_M / 1000:.1f} km still air at L/D {ops.LD_GLIDE:.1f} ({ops.GLIDE_26E_REPRO_M / 1000:.1f} km reproduces `pd26e.glide()` on the 26E's inputs, {ops.GLIDE_26E_RATIO - 1:+.1%}). Glide away from the FLOT; an emergency canopy at the station drifts to the FLOT at V10 = {ops.V10_CHUTE_FLOT:.1f} m/s.

| V10 m/s | wind aloft m/s | glide away km | lands behind FLOT km | canopy drift km | canopy lands, km behind FLOT |
|---:|---:|---:|---:|---:|---:|
{dead_rows}

### 3. The three-up rotation, the forward module, charging and the day

Launch every {ops.T_INTERVAL_S / 3600:.2f} h → {ops.SORTIES_PER_DAY:.1f} sorties per 24 h. Pack (composed): {pd.PACK['S']}S{ops.N_STR}P = {ops.N_STR_MAIN}P main + {ops.N_STR_NOSE}P forward module, {n(ops.mass.E_USABLE_COMPOSED, 0)} Wh usable; {n(ops.E_SORTIE_WH, 0)} Wh per sortie ({n(ops.E_MAIN_WH, 0)} + {n(ops.E_NOSE_WH, 0)}). Modules are paralleled matched to {ops.DV_MATCH_CELL_MV:.0f} mV per cell. Timeline of option {A['key']}:

| Phase | min | holds |
|---|---:|---|
{time_rows}

| Option | what | charger kW | turn min | cycle h | airframes | sets | chargers | main charge h | fwd charge h | person-min |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{fleet_rows}

Adopted: **{A['key']}** on the field charger. Ground energy per 24 h, AC at the generator:

| Load | kWh |
|---|---:|
{day_rows}
| **Total** | **{ops.E_DAY_WH / 1000:.2f}** |

Fuel {n(ops.FUEL_DAY_L, 1)} L per 24 h ({ops.FUEL_SORTIE_L:.2f} L per sortie), peak ground load {ops.P_PEAK_GROUND_W / 1000:.2f} kW → {ops.N_GENSETS} × {ops.GENSET_KVA_EACH:.1f} kVA. Crew {ops.CREW_PER_SHIFT} per shift, {ops.CREW_PER_DAY} per 24 h. Launches: {ops.LAUNCHES_PER_AIRFRAME_DAY:.2f} per airframe per day, {n(ops.LAUNCHES_PER_YEAR_AIRFRAME, 0)} per airframe-year (R-SD-LE-6).

### 4. Recovery operations

Canopy at the EW mass: {ops.M_SUSP_LE:.2f} kg under {ops.S_CANOPY_LE:.2f} m². Re-flown with rec's frozen reefing schedule the height lost is {ops.FLY_VC_LE['h_loss_total']:.0f} m level and {ops.FLY_VD_LE['h_loss_total']:.0f} m in a V_D upset: deploy at **{ops.H_DEPLOY_LE:.0f} m AGL**, upset floor {ops.H_MIN_UPSET_LE:.0f} m AGL.

| V10 m/s | descent s | drift m | R95 m | field side m |
|---:|---:|---:|---:|---:|
{rec_rows}

Site: **{ops.FIELD_REQUIRED_LE:.0f} m square**, wind limit **V10 ≤ {ops.V10_RECOVERY_LIMIT_LE:.2f} m/s**. On the ground the canopy drags the {ops.MTOW_COMPOSED:.1f} kg aircraft above V10 = {ops.V10_DRAG_AIRCRAFT_LE:.1f} m/s; one person holds it to {ops.V10_CREW_ONE_LE:.1f} m/s. Gimbals stow in {ops.T_STOW_GIMBAL_S:.2f} s (az aft, el 0); the keep-out until stowed and unpowered is the {ops.R_SWEEP:.2f} m sweep disc.

### 5. Hazards

| Case | cells | heat MJ | burn s | mean kW | r ignition m | r escape m | r continuous m |
|---|---:|---:|---:|---:|---:|---:|---:|
{tr_rows}

The mean power belongs to the cell, so the distances stay the 26E's; the duration and the heat grow. The forward module vents {ops.GAS_NOSE_L:.0f} L of gas into a compartment of at most {ops.V_NOSE_COMPARTMENT * 1000:.0f} L: the vent must be ≥ {ops.A_VENT_NOSE_CM2:.0f} cm² (R-ops-LE-10). Storage: ≤ {ops.SETS_PER_GROUP} sets per group, {ops.SEP_STORAGE_LE:.2f} m apart, at {ops.ops26e.SOC_STORE:.0%} state of charge; quarantine ring {ops.R_QUARANTINE_LE:.0f} m for {ops.ops26e.T_QUARANTINE_MIN:.0f} min.

Radio-frequency off-distance is a distance scale only: r = {ops.RF_OFF_M_PER_SQRT_W:.3f} m × √(P_emit in W), from the {ops.S_RF_FLOOR_W_M2:.0f} W/m² general-public reference level (ICNIRP 1998, CITED), applied to the emitted power the integrator cites. The reference row (one mast at F.7A's {ops.RF_PEAK_MAST_W_F7A:.0f} W, {ops.RF_OFF_REF_MAST_M:.2f} m) is a floor, not the crew distance. The transmit inhibit is `pay`'s hardware.

### 6. What operations change in the aircraft

| pd.MASS_ITEMS row | kg | pd.MASS_BASIS | ops delta kg |
|---|---:|---|---:|
{mass_rows}

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
{delta_rows}

### 8. Requirements issued (R-ops-LE-n)

| Id | Requirement and acceptance |
|---|---|
{req_rows}

### 9. Findings

| Id | Parent symbol | What it binds | What was done |
|---|---|---|---|
{papi_rows}

| Id | Layer 1-2 symbol | Published | This module | Note |
|---|---|---|---|---|
{up_rows}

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
