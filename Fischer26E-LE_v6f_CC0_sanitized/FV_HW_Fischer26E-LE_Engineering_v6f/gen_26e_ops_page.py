#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Generate out/pages_fischer26e_ops.md from fischer26e_ops.py."""
import io, math, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_ops as op

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26e_ops.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        op.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    bar = op.PA_PER_BAR
    kj = op.KJ
    L = op.L_PER_M3
    fam = op.FAMILY["run"]
    rc = op.RUN_CORNER
    stroke_rows = []
    for s in op.STROKES_TABLE:
        d = op.size_launcher(s, op.V_EXIT_CORNER, *op.LAUNCH_CORNER)
        if d is None:
            continue
        r = d["run"]
        verdict = ("g OK" if r["n_pk"] <= op.CAT_G_MAX else "**g fails**") + ", " + \
                  ("folds" if d["sections"] <= op.RAIL_SECTIONS_MAX else "**does not fit**")
        mark = " (**adopted**)" if abs(s - op.STROKE) < 1e-9 else ""
        stroke_rows.append(
            f"| {n(s,2)}{mark} | {d['bore']*1000:.0f} | {n(d['V0']*L,1)} | {n(d['p0']/bar,2)} | {n(r['n_mean'],2)} | "
            f"{n(r['n_pk'],2)} | {n(r['t'],2)} | {n(d['rail'],2)} | {d['sections']} | {verdict} |")
    stroke_rows = "\n".join(stroke_rows)

    lim_rows = "\n".join(
        f"| {lbl} | {n(op.LIMITS_ISA[k][0],0)} | {n(op.LIMITS_ISA[k][1],0)} | {n(op.LIMITS_HOT[k][0],0)} | "
        f"{n(op.LIMITS_HOT[k][1],0)} |"
        for k, lbl in (("grad", f"launch climb gradient {op.CAT_CLIMB_GATE:.2f} (pd.launch_case)"),
                       ("g", f"gimbal {op.CAT_G_MAX:.1f} g on the adopted {op.STROKE:.2f} m rail"),
                       ("p", f"{op.P_WORK_MAX_BARG:.0f} bar(g) cylinder rating, adopted rail"),
                       ("family", f"energy of the {op.FAMILY_RAIL_L:.0f} m family rail")))

    wind_rows = "\n".join(
        f"| {n(W,0)} | {n(op.heading_tolerance(W),1)} | {n(op.headwind_credit(W, op.heading_tolerance(W)),2)} | "
        f"{n(op.launch_on(pd.FIELD_ELEV_DESIGN, 0.0, headwind=op.headwind_credit(W, op.heading_tolerance(W)))[0]/bar,2)} |"
        for W in (2.0, 4.0, 6.0, 8.0, op.W_LAUNCH_MAX))

    field_rows = []
    for V10 in (0.0, 2.0, 4.0, 6.0, 8.0, 10.0):
        side, dp, dr = op.field_needed(V10)
        field_rows.append(f"| {n(V10,0)} | {n(dp['drift'],0)} | {n(dp['sig'],1)} | {n(dp['R95'],0)} | {n(side,0)} |")
    field_rows = "\n".join(field_rows)
    field_lims = "; ".join(
        f"{s_:.0f} m: {('none' if op.wind_limit_for_field(s_) <= 0 else n(op.wind_limit_for_field(s_),1) + ' m/s')}"
        for s_ in op.FIELD_SIDES_TABLE)

    tl_rows = "\n".join(f"| {name} | {n(t/op.S_PER_MIN,1)} | {src} |" for name, t, _occ, src in op.TIMELINE)
    day_rows = "\n".join(f"| {name} | {n(v/kj,2)} |" for name, v in op.DAY_ROWS)
    transit_rows = "\n".join(
        f"| {R_km} | " + " | ".join(n(op.station_after_transit(R_km * kj, W), 2) for W in op.W_TRANSIT) + " |"
        for R_km in (0, 20, 40, 60, 80, 100))
    req_rows = "\n".join(f"| **{rid}** | {closes} | {text} |" for rid, closes, text in op.REQUIREMENTS)
    stroke_title = f"{n(op.STROKE,2)} m"
    a25 = op.LC_CORNER["V_exit"] ** 2 / (2 * pd.CAT_RAIL_L) / pd.G0 + math.sin(math.radians(op.RAIL_ELEV_DEG))
    cannot = "cannot" if a25 > op.CAT_G_MAX else "can"
    fam_can = "can" if op.FAMILY_MARGIN >= 1 else "cannot"
    small = op.FIELD_SIDES_TABLE[0]
    pitch = (f", and a {small:.0f} m football-pitch-class field does not hold a {op.H_DEPLOY:.0f} m deployment at any wind"
             if op.wind_limit_for_field(small) <= 0 else "")
    conv_rows = "\n".join(
        f"| {q} | {a:.4f} | {b:.4f} | {d:+.4f} | {'converged' if inside else '**outside tolerance**'} | {basis} |"
        for q, a, b, u, d, tol, inside, basis in op.CONVERGENCE)
    ice_rows = "\n".join(
        f"| ISA{r['dT']:+.0f} | {n(r['T_field'],1)} | {n(r['T_station'],1)} | "
        f"{(n(r['a'],0) + '–' + n(r['b'],0)) if r['a'] is not None else 'none below 11 km'} | {n(r['crossed'],0)} | "
        f"{'**in the band**' if r['station_in'] else 'clear'} |"
        for r in op.ICE_ROWS)
    same_da = abs(op.DA_GRAD_FAIL_HOT - op.DA_GRAD_FAIL_ISA) < op.DA_SAME_TOL
    da_txt = ("fails at the same density altitude on both days: `pd.launch_case` still depends on density alone"
              if same_da else
              f"fails at density altitude {n(op.DA_GRAD_FAIL_ISA,0)} m on a standard day and {n(op.DA_GRAD_FAIL_HOT,0)} m "
              f"on an ISA{pd.DT_HOT:+.0f} day — `pd.launch_case` now takes the field's (h, dT) and its viscosity (A-27 closed)")
    stated_txt = (f"the stated {op.FIELD_STATED:.0f} m field does not hold the recovery at any wind (a calm day needs "
                  f"{n(op.FIELD_CALM,0)} m), so the field is specified at **{n(op.FIELD_REQUIRED,0)} m**"
                  if op.FIELD_CALM > op.FIELD_STATED else
                  f"the stated {op.FIELD_STATED:.0f} m field holds it to {n(op.V10_FIELD_LIMIT,1)} m/s; the field is "
                  f"specified at **{n(op.FIELD_REQUIRED,0)} m**")
    rec_env_txt = (f" The airbag holds recovery fields up to {n(op.H_REC_ENV_HOT,0)} m on an ISA{pd.DT_HOT:+.0f} day "
                   f"(rec R-REC-11)." if op.H_REC_ENV_HOT is not None else "")
    floor_txt = (f" Below rec's {n(op.H_MIN_UPSET,0)} m AGL upset floor — {n(op.T_BELOW_FLOOR_S/op.S_PER_MIN,1)} min of "
                 f"every sortie — a departure is not recoverable by parachute (R-OPS-8)."
                 if math.isfinite(op.H_MIN_UPSET) else "")
    iced_txt = ""
    if op.T_ICED_STATION_H is not None:
        iced_txt = (f" `env` puts the station time in icing cloud at {n(op.T_ICED_STATION_H,2)} h against the "
                    f"{pd.T_ONSTATION_REQ:.1f} h requirement, so "
                    + ("the requirement survives an encounter." if op.T_ICED_STATION_H >= pd.T_ONSTATION_REQ
                       else "the requirement holds in clear air only."))
    syscmp = ""
    if op.HAVE_SYS:
        d_p = op.N_PACKS - op.sysm.PACKS_FOR_CONTINUOUS
        syscmp = (f" — {abs(d_p)} {'more' if d_p > 0 else 'fewer'} pack{'s' if abs(d_p) != 1 else ''} than `sys` counts"
                  if d_p else " — the same pack count `sys` gives")

    md = f"""<a id="fischer26e-ops"></a>
<!-- page: /chapters/fischer26e-ground-operations.html | slug: fischer26e-ground-operations -->

```yaml
id: "F.E-OPS"
title: Fischer 26E — Ground Operations
cluster: FISCHER26
source: /chapters/fischer26e-ground-operations.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-REC", "F.E-SYS"]
related: ["F.M-SD", "F.1", "F.9"]
influences: ["F.E-MASS", "F.E-ISR", "F.E-ENV", "F.E-LAM"]
status: reference
trl: 2
```

## Fischer 26E — Ground Operations

*Source page:* `/chapters/fischer26e-ground-operations.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-OPS

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The pneumatic rail catapult (stroke, bore, tackle, reservoir, carriage, the g on the cooled gimbal), whether the family's 26-M rail can launch the 26E, the launch envelope (crosswind rule, hold-down, hot-and-high), the recovery field and its wind limit, the sortie timeline and the charging, fleet, generator and fuel for 24 h overwatch, the transit radius against station time, and the ground-crew hazards (pack thermal runaway, propeller, pyrotechnics, pressure vessels). Computed by `fischer26e_ops.py`; this page is generated from it. Uses `fischer26e_rec.py` and `fischer26e_sys.py` when they import ({op.REC_SRC}; {op.SYS_SRC}).

> **KEY TAKEAWAY:** On the re-baselined {n(op.MTOW,2)} kg aircraft this file re-derives the launcher and lands on layer 1's snapshot: a **{stroke_title} stroke on a {n(op.RAIL_L,2)} m rail** ({'= pd.CAT_STROKE' if op.CONVERGENCE[0][6] else 'against pd.CAT_STROKE ' + n(pd.CAT_STROKE,2) + ' m'}), {op.BORE*1000:.0f} mm bore through a {op.TACKLE_N}:1 tackle from a {n(op.V_RES*L,0)} L reservoir. At the hot-and-high corner ({n(op.LAUNCH_CORNER[0],0)} m, ISA{pd.DT_HOT:+.0f}) it needs {n(op.P0_CORNER_G/bar,2)} bar(g) of the {op.P_WORK_MAX_BARG:.0f} bar rating, puts **{n(op.N_X_PEAK_CORNER,2)} g peak** on the gimbal against {n(op.CAT_G_MAX,1)} g, and releases at a {n(op.LC_CORNER['grad'],3)} climb gradient against the {op.CAT_CLIMB_GATE:.2f} gate — A-26 **{'closed' if op.A26_CLOSED else 'open'}** on this aircraft. The build page's {n(pd.CAT_RAIL_L,1)} m rail {cannot} do it ({n(a25,2)} g mean). **The 26-M's {op.FAMILY_RAIL_L:.0f} m rail {fam_can} launch the 26E**, with {n(op.FAMILY_MARGIN,2)}× its energy and a gentler {n(fam['n_pk'],2)} g, given an adapter cradle (R-OPS-2). The rail is trained into wind because the fins hold only {n(op.XWIND_LIMIT_L2,1)} m/s (R-OPS-3), and binds on the gimbal's g at density altitude **{n(op.DA_G_FAIL,0)} m**. Recovery: **V10 ≤ {n(op.V10_RECOVERY_LIMIT,1)} m/s into a ≥ {n(op.FIELD_REQUIRED,0)} m square**{pitch}. This file now owns `env`'s icing rule: **no flight in visible moisture at {op.ICE_T_HI_C:+.0f} to {op.ICE_T_LO_C:+.0f} °C** (R-OPS-16), a band the {n(pd.CRUISE_ALT,0)} m station sits in from ISA{op.DT_STATION_ICE[0]:+.0f} to ISA{op.DT_STATION_ICE[1]:+.0f}. Holding one aircraft on station for 24 h on {pd.T_ONSTATION_REQ:.1f} h sorties takes **{op.N_AC_FLEET} aircraft, {op.N_PACKS} packs, {op.N_CHARGERS} chargers, {n(op.E_DAY_WH/kj,0)} kWh and {n(op.FUEL_DAY_L,0)} L of fuel a day** ({n(op.SORTIES_PER_DAY,1)} sorties){syscmp} — clear-air figures.

### 1. The catapult

Layer 1's rule releases at {pd.CAT_EXIT_V_FACTOR:.1f} V_s at the field's altitude and temperature (`pd.launch_case(m, h=, dT=)`): {n(op.LC_SL['V_exit'],2)} m/s and {n(op.LC_SL['KE'],0)} J at sea level, {n(op.V_EXIT_CORNER,2)} m/s and {n(op.LC_CORNER['KE'],0)} J at the corner (density altitude {n(op.LC_CORNER['DA'],0)} m). The rail is designed at the corner. The model integrates Newton along the rail with the reservoir expanding isentropically into the swept volume, a {op.TACKLE_N}:1 tackle (η {n(op.ETA_TACKLE,3)}), cylinder seals (η {op.ETA_CYL:.2f}), valve pressure loss (η {op.ETA_VALVE:.2f}), rail friction, the {op.RAIL_ELEV_DEG:.0f}° rise, zero-lift drag and the motor's run-up thrust; a {n(op.CARRIAGE_MASS,2)} kg carriage ({op.CARRIAGE_MASS_FRAC:.0%} MTOW, ASSUMED) is stopped by a {op.BRAKE_G:.0f} g buffer. The bore is the smallest ISO 15552 size whose force at the design pressure ({op.P_DESIGN_FRAC:.0%} of {op.P_WORK_MAX_BARG:.0f} bar) delivers the exit speed; the reservoir holds the gauge-pressure droop to {op.DROOP_MIN:.0%}.

| stroke m | bore mm | reservoir L | p0 bar(g) | mean g | peak g | t s | rail m | sections | verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
{stroke_rows}

At the corner the gas does {n(rc['W_gas'],0)} J of work; × the chain η {n(op._chain_eta(),3)} = {n(rc['W_car'],0)} J at the carriage, plus {n(rc['W_thr'],0)} J from the motor, equals aircraft KE {n(rc['KE_ac'],0)} + carriage KE {n(rc['KE_car'],0)} (into the buffer) + rise {n(rc['PE'],0)} + friction {n(rc['W_fric'],0)} + drag {n(rc['W_drag'],0)} J — the balance `selfcheck()` asserts. The stroke uses {rc['W_gas']/op.E_STORED_CORNER:.0%} of the {n(op.E_STORED_CORNER/kj,1)} kJ the charged reservoir holds.

**The family launcher.** The 26-M's rail ({op.FAMILY_RAIL_L:.0f} m, {n(op.FAMILY_RAIL_E_J/kj,1)} kJ, cited) has a usable stroke of {n(op.FAMILY['stroke'],2)} m with this file's carriage and buffer; at the corner the carriage must deliver {n(op.FAMILY['need_net'],0)} J, so it launches the 26E with {n(op.FAMILY_MARGIN,2)}× energy margin (up to {n(op.FAMILY['V_max_work'],2)} m/s, density altitude {n(op.FAMILY_DA_LIMIT,0)} m) at {n(fam['n_pk'],2)} g peak. It folds into {op.FAMILY['sections']} sections of {op.VEHICLE_LOAD_L:.1f} m. It lacks only a cradle for the 26E's shoe.

### 2. The launch envelope

Layer 2's rudder-limited crosswind is V tan β_max: {n(op.XWIND_LIMIT_L2,2)} m/s at 1.2 V_S1, {n(op.XWIND_LIMIT_CORNER,2)} m/s at the corner's exit speed; on a gust factor of {op.GUST_FACTOR} the mean crosswind limit is {n(op.XWIND_MEAN_LIMIT,2)} m/s. The rail therefore trains into wind within a heading tolerance, never with a tailwind component, and the charge takes credit for only {op.LULL_FRAC:.0%} of the headwind (the aircraft may leave in a lull):

| mean wind m/s | heading tolerance ° | rail-speed credit m/s | charge at {n(pd.FIELD_ELEV_DESIGN,0)} m, bar(g) |
|---:|---:|---:|---:|
{wind_rows}

A gust from ahead lifts the aircraft off the carriage above {n(op.W_UPLIFT_ZERO,1)} m/s mean wind; at the {op.W_LAUNCH_MAX:.0f} m/s launch ceiling the shoe latch holds {n(op.HOLD_DOWN_N,0)} N ({n(op.P_HOLD_DOWN_ULT,0)} N ultimate — inside layer 2's {n(op.P_SHOE_SIDE_ULT_SD,0)} N side/vertical case).

| gate | field m (ISA) | DA m (ISA) | field m (ISA{pd.DT_HOT:+.0f}) | DA m (ISA{pd.DT_HOT:+.0f}) |
|---|---:|---:|---:|---:|
{lim_rows}

The launch climb gate {da_txt}; it is far from binding. The adopted rail binds on the gimbal's g, and on an ISA{pd.DT_HOT:+.0f} day it launches from fields up to {n(op.H_LAUNCH_LIMIT_HOT,0)} m (R-OPS-5).

### 2b. Weather operating limit — icing (R-OPS-16, from `env` R-ENV-7)

`env` finds that the aircraft cannot carry wing ice protection; the cross-audit (A-24) found no operating rule carrying its R-ENV-7. This file owns it (band source: {op.ICE_BAND_SRC}). Where the band sits relative to the sortie from the {n(pd.FIELD_ELEV_DESIGN,0)} m field:

| day | field °C | station °C | band, m MSL | climb inside it, m | station |
|---|---:|---:|---|---:|---|
{ice_rows}

No launch when visible moisture is forecast in the band anywhere between the field and station; on station, cloud in the band is left at once, with `fcs` holding {pd.CRUISE_VS_MARGIN:.1f} × the iced stall speed.{iced_txt} The {pd.T_ONSTATION_REQ:.1f} h requirement and the fleet count below are clear-air figures.

### 3. Recovery field operations

The aircraft glides down from station in {n(op.T_GLIDE_DOWN_S/op.S_PER_MIN,1)} min and deploys level at V_C at {op.H_DEPLOY:.0f} m AGL ({op.REC_SRC}); {n(op.DESCENT_NOM['t'],0)} s under a {n(op.S_O,1)} m² canopy. An emergency deployment at station altitude takes {n(op.DESCENT_STATION['t']/op.S_PER_MIN,1)} min and drifts kilometres. The touchdown dispersion sums navigation ({op.SIGMA_NAV:.0f} m), the wind-estimate error ({op.SIGMA_WIND_EST:.1f} m/s × t), a gust random walk (I {op.TURB_INTENSITY:.2f}, T_L {op.T_LAGR:.0f} s), canopy glide and the line-stretch distance; the field holds the 95 % circle ({op.K95_2D:.3f} σ), the canopy, {op.RELEASE_DELAY:.0f} s of drag and {op.OBSTACLE_CLEAR:.0f} m clearance:

| V10 m/s | drift m | σ m | R95 m | field side m |
|---:|---:|---:|---:|---:|
{field_rows}

Wind limit by field size — {field_lims}. {stated_txt[0].upper() + stated_txt[1:]}, where `rec`'s bag-first touchdown rule ({n(op.V_LAND_WIND_REC,1)} m/s) binds: **V10 ≤ {n(op.V10_RECOVERY_LIMIT,1)} m/s** (R-OPS-6).{rec_env_txt}{floor_txt} On the ground the canopy drags the {n(op.MTOW,1)} kg aircraft above {n(op.V10_DRAG_AIRCRAFT,1)} m/s ({n(op.V10_DRAG_AIRCRAFT_FULL,1)} if fully re-inflated); one crew member holds it to {n(op.V10_CREW_ONE,1)} m/s. The touchdown release is flight-critical all the same (R-OPS-7).

### 4. The sortie and the day

| phase | min | power |
|---|---:|---|
{tl_rows}

Aircraft cycle {n(op.T_AC_CYCLE_S/op.S_PER_H,2)} h. The pack gives {n(op.E_SORTIE_WH,0)} Wh per sortie; the {op.CHARGER_P_W/kj:.1f} kW charger returns it in {n(op.CHG['t']/op.S_PER_H,2)} h ({op.CHG['limited']}-limited; {n(op.CHG_BIG['t']/op.S_PER_H,2)} h on {op.CHARGER_P_BIG_W/kj:.1f} kW), and the pack cycle is {n(op.T_PACK_CYCLE_S/op.S_PER_H,2)} h. For 24 h overwatch with a {op.T_HANDOVER_S/op.S_PER_MIN:.0f} min handover a launch goes every {n(op.T_INTERVAL_S/op.S_PER_H,2)} h ({n(op.SORTIES_PER_DAY,2)} sorties/day): **{op.N_AC_FLEET} aircraft** at {op.AVAIL_AIRCRAFT:.0%} availability ({n(op.N_AC_ROTATION,2)} committed), **{op.N_PACKS} packs** at {op.AVAIL_PACK:.0%} ({n(op.N_PACK_ROTATION,2)} committed), **{op.N_CHARGERS} chargers**, {op.CREW_PER_DAY} crew, {n(op.CUTTERS_PER_DAY,0)} pyrotechnic cutters a day. The cryocooler cool-down runs on a ground umbilical (R-OPS-9).

| ground load per day | kWh |
|---|---:|
{day_rows}
| **total** | **{n(op.E_DAY_WH/kj,2)}** |

At {op.GENSET_L_PER_KWH:.2f} L/kWh that is **{n(op.FUEL_DAY_L,1)} L/day** ({n(op.FUEL_DAY_L/op.JERRYCAN_L,1)} jerrycans); the {n(op.P_PEAK_GROUND_W/kj,2)} kW peak needs a {op.GENSET_KVA:.1f} kVA set.

**Transit.** Best-range speed at {n(pd.CRUISE_ALT,0)} m is {n(op.V_BR,2)} m/s TAS. Station hours left after an out-and-back at that speed (head wind out, tail wind back):

| radius km | {' | '.join('W ' + format(W, '.0f') + ' m/s' for W in op.W_TRANSIT)} |
|---:|{'---:|' * len(op.W_TRANSIT)}
{transit_rows}

The {pd.T_ONSTATION_REQ:.1f} h requirement survives a {n(op.R_REQ_STATION/kj,1)} km radius in calm air; the climb and glide-down add {n(op.D_CLIMB_CREDIT/kj,1)} and {n(op.D_GLIDE_CREDIT/kj,1)} km for free.

### 5. Ground-crew hazards

* **Pack thermal runaway.** {n(pd.E_NOMINAL_WH/kj,2)} kWh nominal = {n(op.E_ELEC_KJ,0)} kJ electrical; a full-pack runaway at {op.TR_HEAT_KJ_PER_WH:.1f} kJ/Wh releases {n(op.E_TR_KJ,0)} kJ, {n(op.Q_TR_KW,0)} kW mean over {op.T_TR_PACK_S:.0f} s. Radiant distances (point source, χ {op.CHI_RAD:.2f}): {n(op.R_IGNITE,2)} m to {op.Q_IGNITE} kW/m², {n(op.R_ESCAPE,2)} m to {op.Q_ESCAPE}, {n(op.R_CONTINUOUS,2)} m to {op.Q_CONTINUOUS}. NFPA 855 caps a group at {op.NFPA855_GROUP_KWH:.0f} kWh = {op.PACKS_PER_GROUP} packs, {op.NFPA855_SPACING} m apart; storage at {op.SOC_STORE:.0%} SOC; quarantine ring {n(op.R_QUARANTINE,1)} m for {op.T_QUARANTINE_MIN:.0f} min. One pack's vent gas ({n(op.GAS_PACK_L/L,2)} m³) is {n(op.LFL_FRAC_BOX_PACK,1)}× the LFL in a sealed {op.VEHICLE_BOX_M3:.0f} m³ load box: packs ride ventilated (R-OPS-11).
* **Propeller at the run-up.** {pd.PROP_D_IN:.0f} in at {op.PROP_RPM_RAIL:.0f} rpm, tip {n(op.FRAG['v_tip'],0)} m/s; a released blade carries {n(op.FRAG['KE'],0)} J and travels {n(op.R_FRAG,0)} m with drag. Keep-out ±{op.PLANE_SECTOR_DEG:.0f}° of the disc plane; the panel {op.LAUNCH_PANEL_Y:.0f} m abeam stands ≥ {n(op.X_FWD_OF_DISC,2)} m forward of the disc (R-OPS-12).
* **Pyrotechnics.** {op.N_CUTTERS} reefing cutters per recovery, {op.CUTTER_STOCK} stocked for {op.STOCK_DAYS} days; unfired cutters are live and counted before any reefing line is touched (R-OPS-13).
* **Pressure vessels.** The rail reservoir is {n(op.PSV_BAR_L,0)} bar·L at PS, Brode energy {n(op.E_BRODE_MAX/kj,0)} kJ: a CE-marked 2014/29/EU receiver with a relief valve (R-OPS-14). The cryocooler's {op.CRYO_GAS_CM3:.0f} cm³ of helium at {op.CRYO_FILL_BARG:.0f} bar is {n(op.PSV_CRYO,2)} bar·L and {n(op.E_BRODE_CRYO,0)} J — a depot item, not a field hazard (R-OPS-15).

### 6. What it changes in the aircraft

Layer 2 sized the catapult shoe on pd's sea-level mean rail g ({n(pd.launch_case()['a_g'],2)} g on the {n(pd.CAT_STROKE,2)} m stroke, {n(op.P_SHOE_FWD_ULT_SD,0)} N ultimate); the adopted rail's corner peak {n(op.N_X_PEAK_CORNER,2)} g gives **{n(op.P_SHOE_FWD_ULT,0)} N** ({op.P_SHOE_FWD_ULT/op.P_SHOE_FWD_ULT_SD-1:+.0%}). Mass: the `{op.SHOE_ROW}` row ({n(op.SHOE_ROW_L1,2)} kg) stands; the `{op.HARNESS_ROW}` row already carries the {n(op.UMBILICAL_MASS,2)} kg ground-power umbilical connector ({op.DELTA_HARNESS:+.2f} kg from this file).

### 7. RE-BASELINE 2 convergence

| quantity | ops | layer-1 snapshot | delta | verdict | basis |
|---|---:|---:|---:|---|---|
{conv_rows}

A-26 {'closed' if op.A26_CLOSED else 'open'} at the corner; A-28 {'closed for the rail' if op.A28_PD_OK else 'open'} ({n(op.LC_CORNER_PD_G,2)} g mean on pd's stroke), while the shoe's corner peak ({n(op.P_SHOE_FWD_ULT,0)} N ultimate) remains a finding for `sd`/`lam`; A-27 closed upstream; A-24 owned here (R-OPS-16); A-33: {op.N_PACKS} packs, owned here.

### 8. Requirements

| id | closes / answers | requirement and acceptance |
|---|---|---|
{req_rows}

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
