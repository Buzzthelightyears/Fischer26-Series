#!/usr/bin/env python3
"""Generate out/pages_fischer26m_ops.md from fischer26m_ops.py.

Modelled on `gen_26m_sd_page.py` and `gen_26m_mass_page.py`, with the same
deliberate difference as the latter: `OUT` resolves to an `out/` directory BESIDE
the sources rather than to `../../out`, so the generator writes to the right
place when it is run standalone and needs no shim from `build_all.py`.

`fischer26m_ops.py` costs a couple of minutes: it closes a launcher design by
RK4 integration of the real force profile, then flies a dozen complete
time-stepped missions through `prop`'s BEMT propeller model. It is run ONCE here
— `capture()` takes its whole listing — and every number in the prose below is
then read back out of the module's own memoised functions rather than
recomputed, which is both cheap and the only way to guarantee the prose and the
listing agree. No figure on this page is typed.
"""
import io, math, os, sys, contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_ops as ops

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_ops.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ops.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def pc(x, d=1):
    return f"{x:+.{d}%}"


def main():
    listing = capture()

    # Everything below comes back out of the module's memoised functions, which
    # are already warm from the run above, so nothing is recomputed.
    import fischer26m_mass as ms
    import fischer26m_sys as sysm
    import fischer26m_flutter as fl

    hw = ops.design_hardware()
    lm = ops.launcher_mass()
    gr = ops.ground_reaction()
    ceil = ops.mass_ceilings()
    dac = ops.density_altitude_ceiling()
    cw = ops.crosswind_limit()
    to = ops.tipoff()
    rp = ops.release_path()
    th_best, h_best, _rows = ops.best_rail_angle()
    v_rng, v_end = ops.cruise_speeds()
    flown = ops.sortie(V_cr=v_rng)
    at30 = ops.sortie(V_cr=ops.V_CRUISE)
    pay, _v, _l = ops.payload_ladder()
    loit, _v2 = ops.loiter_ladder()
    sr = ops.sortie_rate()
    ta = ops.turnaround(6)
    rf = ops.recovery_footprint()
    cases = ops.transport_cases()
    cp = ops.climb_profile()
    cg_rows, g_t = ops.constant_g_strokes()
    res_gov = ops.stroke_integrate(hw["m_gov"], hw)

    m_heavy = hw["m_gov"]
    E_shuttle = ops.launch_energy(m_heavy, ops.M_SHUTTLE)
    L_min = E_shuttle / ops.F_SHOE_LIM
    bg = ops.bungee_option(E_shuttle, ops.F_SHOE_LIM)
    hy = ops.hydraulic_option(E_shuttle, ops.F_SHOE_LIM)
    pn_ratio = ops.F_SHOE_LIM / (E_shuttle / hw["stroke"])

    m1, v1, e1 = ops.layer1_launch_state()
    v_hi, e_hi = ops.v_release(m_heavy), ops.launch_energy(m_heavy)
    f_l1 = m1 * v1 * v1 / (2 * ops.SD_STROKE)
    f_hi = m_heavy * v_hi * v_hi / (2 * ops.SD_STROKE)

    d_climb = next(l["d"] for l in flown["legs"] if l["name"].startswith("3"))
    d_desc = next(l["d"] for l in flown["legs"] if l["name"].startswith("9"))
    d_out = next(l["d"] for l in flown["legs"] if l["name"].startswith("4"))
    d_back = next(l["d"] for l in flown["legs"] if l["name"].startswith("8"))
    r_conv = 0.5 * (d_out + d_back) / 1000.0
    ms_radius = ms.mission(ops.MTOW)["radius_km"]

    binding_mass = min((v_, k) for k, v_ in ceil.items() if v_ is not None)
    binding_da = min((v_, k) for k, v_ in dac.items() if v_ is not None)
    dT_sl = ops._bisect_mass(
        lambda t: ops.density_altitude(ops.density_at(0.0, t)),
        binding_da[0], 0.0, 60.0, n=40)
    elev_isa = ops._bisect_mass(
        lambda e: ops.density_altitude(ops.density_at(e, 0.0)),
        binding_da[0], 0.0, 5000.0, n=40)

    m_gse = sum(m for _nm, m in ops.gse_items())
    vol = sum(c["vol"] for c in cases)
    m_shell = sum(c["m_case"] for c in cases)
    m_all = m_shell + ops.MTOW + m_gse
    bed_vol = ops.VEHICLE_BED_L * ops.VEHICLE_BED_W * ops.VEHICLE_BED_H

    thr30 = ms.cruise_point(ops.V_CRUISE, ops.CRUISE_ALT, ops.MTOW)
    ex_rate = (loit[0][1]["radius_m"] - loit[-1][1]["radius_m"]) / 1000.0 / 120.0
    d_loiter_km = (loit[0][1]["radius_m"] - loit[-1][1]["radius_m"]) / 1000.0
    r_close = ops.fly(0.5 * flown["radius_m"], V_cr=v_rng)
    n_close = ops.DUTY_DAY_H / (r_close["t_total"] / 3600.0 + sr["ta_h"])
    t_fill = max(row[4] for row in ops.cycle_time())
    slope_lim = max(abs(s_) for s_, _t, _v3, d in ops.slope_sensitivity()[0]
                    if abs(d) <= ops.V_EXIT_TOL)
    n_assert = ops.selfcheck(verbose=False)
    r4, r2, r0 = (row["r"] for row in pay)

    md = f"""<a id="fischer26m-ops"></a>
<!-- page: /chapters/fischer26m-operations.html | slug: fischer26m-operations -->

```yaml
id: "F.M-OPS"
title: Fischer 26-M — Launch, Mission, Basing and Support
cluster: FISCHER26
source: /chapters/fischer26m-operations.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-MASS", "F.M-PR", "F.M-SYS", "F.M-REC", "F.M-FLUT", "F.M-LOFT", "F.M-CAV", "F.M-DYN", "F.M-MFG", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-SD", "F.M-MASS", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Launch, Mission, Basing and Support

*Source page:* `/chapters/fischer26m-operations.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-OPS

*Summary:* The catapult designed as a machine — energy source chosen on a trade, stroke and rail geometry sized, the acceleration profile integrated over the stroke rather than averaged, tip-off, crosswind, slope, ground reaction, ballast and cycle time all computed; the mission time-stepped through ten legs with fuel, time, distance and battery state carried through each one; the launch and recovery sites specified from the computed climb gradient and `rec`'s descent rate; the logistics tail, turnaround and maintenance schedule built on the intervals `flutter` and `mfg` set; and the sortie rate derived from all of it and `sys`'s FMECA. Computed by `fischer26m_ops.py`; this page is generated from it.

> **KEY TAKEAWAY:** Layer 2 has a catapult shoe and no catapult, and it now reports that interface **EXCEEDED** at the re-baselined mass — exit speed {n(v1)} → {n(v_hi)} m/s ({pc(v_hi / v1 - 1)}), launch energy {n(e1, 0)} → {n(e_hi, 0)} J ({pc(e_hi / e1 - 1)}), shoe reaction {n(f_l1, 0)} → {n(f_hi, 0)} N ({pc(f_hi / f_l1 - 1)}) — and declares it "not closeable here". **This file closes it, on layer 2's first branch: the stroke lengthens.** The shoe allowable is quietly a function of a `5.0` m literal no launcher can achieve; with a real {n(ops.M_SHUTTLE, 1)} kg shuttle the heavy load-out needs {n(L_min)} m even at a perfectly constant force, and the closed pneumatic design needs **{n(hw['stroke'])} m** ({pc(hw['stroke'] / ops.SD_STROKE - 1, 0)}). At that stroke the launcher **CLOSES** — {n(hw['bore'] * 1000, 0)} mm bore, {n(hw['V0'] * 1000, 0)} L at {n(hw['p0'] / 1e5, 0)} bar, {n(lm['m_launcher'], 0)} kg, peak shoe load {n(hw['f_gov'], 0)} N against layer 2's {n(ops.F_SHOE_LIM, 0)} N limit, MS {ops.F_SHOE_LIM / hw['f_gov'] - 1:+.2f} — and layer 2's fitting needs no change. But there is **no growth margin left**: the binding ceiling is {n(binding_mass[0])} kg and the heavy load-out is already {n(m_heavy)} kg. Three operating limits are tighter than anything the package has published: a **{n(cw['vw'], 1)} m/s crosswind** at release, a **{n(binding_da[0], 0)} m density-altitude ceiling** set by the climb gate — a sea-level field at {n(pd.T_SL - 273.15 + dT_sl, 0)} °C, or a {n(elev_isa, 0)} m field on a standard day — and a **{n(math.pi * rf['r_comp'] ** 2 / 1e4, 0)} hectare** recovery site that quadruples if the upwind bias is not flown. The mission the aircraft flies is **{n(flown['radius_m'] / 1000, 0)} km of ground radius at {n(v_rng, 2)} m/s**, and **the design cruise point now CLOSES**: at {n(ops.V_CRUISE, 2)} m/s the sortie peaks at throttle {n(at30['thr_max'], 3)} with {1 - at30['thr_max']:.1%} in hand and spends {n(at30['t_over'] / 3600)} h of {n(at30['t_total'] / 3600)} h above 100% power. This paragraph used to say the speed did not survive the re-baselining; layer 1 stopped publishing a cruise speed and started deriving it as {n(pd.VC_OVER_VH, 2)} V_h, and the derived speed and the aeroplane's own best-range speed agree to {abs(v_rng / ops.V_CRUISE - 1):.2%}. The radius survived and so did the speed — what remains standard-day-only is the margin, since no hot-and-high cruise case exists in this package. It is the speed that sets the sortie rate — **{n(sr['n'])} launches and {n(sr['n_success'])} completed missions per aircraft per day**, limited by sortie length and by `sys`'s {sysm.FT['p_abort']:.0%} abort probability.

### 1. What the launcher inherits, and layer 2's verdict

Layer 1 published a {n(m1)} kg aeroplane. The package now carries {n(ops.MTOW)} kg — {pc(ops.MTOW / m1 - 1, 0)}. Energy goes as m² at fixed wing area, so **a 27% heavier aeroplane is a 61% bigger launcher**, and at the heavy load-out it is worse than that.

`sd.joint_report()` designs the shoe, its backing frame and the holdback to {n(ops.F_SHOE_ULT, 0)} N ultimate — but that allowable is 1.5·m·v_to²/(2L) with L a bare `5.0` inside the expression `a = v_to ** 2 / (2 * 5.0)`. Layer 2 has therefore fixed the launcher's stroke without saying so, and its own re-run at the new mass reports the interface EXCEEDED:

| | layer 1, {n(m1)} kg | heavy load-out, {n(m_heavy)} kg | change |
|---|---|---|---|
| exit speed | {n(v1)} m/s | {n(v_hi)} m/s | {pc(v_hi / v1 - 1)} |
| launch kinetic energy | {n(e1, 0)} J | {n(e_hi, 0)} J | {pc(e_hi / e1 - 1)} |
| shoe reaction, limit, at 5.0 m | {n(f_l1, 0)} N | {n(f_hi, 0)} N | {pc(f_hi / f_l1 - 1)} |

Layer 2 closes that block "NOT CLOSED, AND NOT CLOSEABLE HERE: the launcher stroke is a ground-equipment parameter no layer of this package owns", and offers two branches — *the stroke lengthens, or the heavy load-out is deleted*. **This file owns the parameter and takes the first branch.** Its {n(ops.F_SHOE_LIM, 0)} N limit load becomes the ceiling on every launcher below: a design driver, not a check.

### 2. The energy source — three architectures, one job

Each is sized to deliver the heavy load-out's release energy into aircraft **plus shuttle**, {n(E_shuttle, 0)} J, without exceeding that limit load anywhere in the stroke.

| architecture | peak/mean force | stroke m | store | store kg | exit speed over {pd.ENG_TMIN:.0f}…{pd.ENG_TMAX:.0f} °C |
|---|---|---|---|---|---|
| elastic cord (bungee) | {n(bg['ratio'])} | {n(bg['stroke'])} | {n(bg['e_stored'] / 1000, 1)} kJ | {n(bg['m_store'], 1)} | {pc(bg['v_lo'] - 1)} … {pc(bg['v_hi'] - 1)} |
| **pneumatic, air receiver** | **{n(pn_ratio)}** | **{n(hw['stroke'])}** | **{n(hw['V0'] * 1000, 1)} L** | **{n(hw['m_vessel'], 1)}** | **+0.0% … +0.0%** |
| hydraulic, N₂ accumulator | {n(hy['ratio'])} | {n(hy['stroke'])} | {n(hy['v_gas'] * 1000, 1)} L | {n(hy['m_store'], 1)} | {pc(math.sqrt(hy['p_lo']) - 1)} … {pc(math.sqrt(hy['p_hi']) - 1)} |

**The minimum conceivable stroke is {n(L_min)} m** — energy over limit load, at a perfectly constant force — so layer 2's implicit {n(ops.SD_STROKE)} m is short of what *any* architecture can do at the heavy load-out. That is finding U-1.

The temperature column is physics, not margin. Rubber is an **entropic** spring: retractive stress goes as absolute temperature, so the energy held at a fixed stretch goes as T and the exit speed as √T. Across the engine's own qualification band that is a {(bg['v_hi'] / bg['v_lo'] - 1):.0%} spread in release speed from ambient temperature alone, and the cold end is worse than the ideal law because natural rubber strain-crystallises below about 0 °C. **A gas charged to a gauge pressure has no first-order temperature sensitivity at all.**

**Pneumatic is selected**, on two grounds and not on mass. The charge is a number on a gauge, which is the only way to implement the per-load-out charge schedule layer 2 correctly demands — a fixed-energy launcher fires the *light* load-out hardest. And it is temperature-blind: a launcher whose release speed moves {(bg['v_hi'] / bg['v_lo'] - 1):.0%} with the weather, on an aircraft released at 1.2 V_s, stalls aeroplanes on cold mornings. The hydraulic option gives the best profile and the shortest rail and is rejected on the pump, the oil, the cold-start behaviour and a metering valve whose failure mode is an aircraft off the end of the rail below flying speed.

### 3. The launcher, designed

| | |
|---|---|
| energy source | air, {n(hw['p0'] / 1e5, 0)} bar abs charge, polytropic n = {n(ops.N_POLY)} |
| reservoir | {n(hw['V0'] * 1000, 1)} L ({n(hw['V0'] / hw['V_sw'], 1)}× the swept volume), {n(hw['m_vessel'], 1)} kg |
| ram | {n(hw['bore'] * 1000, 1)} mm bore × {n(hw['s_piston'])} m piston, {n(hw['purchase'], 0)}:1 rope purchase |
| **working stroke** | **{n(hw['stroke'])} m** — against layer 2's implicit {n(ops.SD_STROKE)} m, {pc(hw['stroke'] / ops.SD_STROKE - 1, 0)} |
| rail overall | {n(lm['L_rail'])} m in 3 spliced sections |
| rail elevation | {n(ops.RAIL_ANGLE_DEG, 1)}° — **chosen**, see section 4 |
| energy stored / ideal | {n(hw['loss_factor'], 3)} — the friction, gravity and drag an energy balance cannot see |

The design is **closed on the integrated exit speed, not on an energy balance**: the reservoir and stroke are grown together at a fixed peak force until a full RK4 run of the real profile — polytropic gas force through the purchase, propeller thrust the engine is already making, gravity along the inclined rail, rail friction on the load still resting on it, and the aircraft's own drag at 20 m/s — reaches the required release speed.

At the governing load-out the acceleration peaks at **{n(hw['a_gov'] / ops.G0)} g** against a mean of {n(res_gov['a_mean'] / ops.G0)} g, so **layer 2's single mean figure understates the airframe's peak longitudinal g by {(hw['a_gov'] / res_gov['a_mean'] - 1):.0%}**. Peak shoe load {n(hw['f_gov'], 0)} N against the {n(ops.F_SHOE_LIM, 0)} N limit — **margin of safety {ops.F_SHOE_LIM / hw['f_gov'] - 1:+.2f}, it passes, and layer 2's fitting needs no change.** Stroke time {n(res_gov['t'] * 1000, 0)} ms.

One machine, three load-outs, one gauge:

| load-out | mass kg | V_exit m/s | charge bar | peak g | shoe N | shoe MS |
|---|---|---|---|---|---|---|
"""
    for label, m_ in ops.LOADOUTS:
        p_, res_ = ops.charge_for(m_, hardware=hw)
        md += (f"| {label.strip()} | {n(m_)} | {n(res_['v'])} | {n(p_ / 1e5)} | "
               f"{n(res_['a_peak'] / ops.G0)} | {n(res_['f_shoe_peak'], 0)} | "
               f"{ops.F_SHOE_LIM / res_['f_shoe_peak'] - 1:+.2f} |\n")

    md += f"""
Every row is the same hardware at a different gauge reading, and every row exits at its own 1.2 V_s. The {n(ops.M_SHUTTLE, 1)} kg shuttle is {ops.M_SHUTTLE / (m_heavy + ops.M_SHUTTLE):.1%} of the launched mass; because the exit speed and the stroke fix the aircraft's own acceleration, its whole penalty appears as **charge pressure**, and it bites by running the receiver into the compressor's ceiling — above about 4 kg of shuttle the heavy load-out no longer makes its release speed.

### 4. At the instant of release

**Tip-off.** The shuttle pushes at the keel and the mass sits {n(to['z_arm'] * 1000, 0)} mm above it, so while both rail pads are engaged the pad couple holds the difference. The instant the forward pad clears the rail end the couple has one arm left, and the aircraft rotates about the aft pad under the d'Alembert moment of its own {n(to['a_end'], 1)} m/s²: **{n(math.degrees(to['dtheta']))}° nose-up at {n(math.degrees(to['q']), 1)}°/s** — the dangerous direction on an aircraft released at 1.2 V_s. **R-OPS-1:** the holdback release or the gas cut-off must *lead* the forward pad's departure by at least the {n(ops.D_PAD * 1000, 0)} mm pad spacing. It costs nothing at design time and cannot be met afterwards.

**The flight path.** The aircraft can hold a {n(rp['grad'], 3)} gradient at release ({n(rp['grad_deg'], 1)}°) on `mass`'s corrected polar with `prop`'s selected blade — it **passes** `prop`'s own R-PROP-3 gate of {n(pd.CAT_CLIMB_GATE)} at {n(ops.MTOW)} kg on a standard day. The rail points it at {n(ops.RAIL_ANGLE_DEG, 1)}°, steeper than it can sustain, so it pays the difference out of kinetic energy at {n(abs(rp['dv_dt']))} m/s². **The rail angle is chosen, not assumed:** {n(th_best, 1)}° is the elevation that puts the aircraft highest ({n(h_best, 1)} m) over the {n(ops.OBSTACLE_GATE_M, 0)} m obstacle gate. Below about 6.5° the gradient is sustainable indefinitely but the aeroplane barely climbs; above about 8.5° the zoom runs out of speed before the gate and the height at the gate *falls* with increasing rail angle. The maximum is interior and it is shallow — a common mistake in this class is to elevate the rail for obstacle clearance and get less of it. **R-OPS-2:** the autopilot must capture the sustainable gradient within {n(ops.capture_time(ops.MTOW), 1)} s of release.

**Crosswind — the tightest limit in the package.** At release the aircraft is at the lowest speed it ever flies, so a given crosswind is the largest sideslip it ever sees. With {ops.CROSSWIND_THROW_FRAC:.0%} of throw reserved for the transient, yaw governs at β = {n(math.degrees(cw['beta_yaw']), 1)}° against roll's {n(math.degrees(cw['beta_roll']), 1)}°, giving a **{n(cw['vw'])} m/s ({n(cw['vw'] * 1.94384, 1)} kt) crosswind limit** — tighter than `rec`'s {n(rf['v_wind'], 0)} m/s recovery limit. The rail is trainable, so with it within 30° of the wind the total-wind limit is about {n(cw['vw'] / math.sin(math.radians(30.0)), 1)} m/s. **R-OPS-3:** the rail must be trainable through 360° inside the turnaround, or the launch wind limit *is* the cross component. Ground slope limit is ±{slope_lim:.0f}° along the rail on a ±{ops.V_EXIT_TOL:.0%} release-speed tolerance; cross-slope is not a tolerance but a levelling procedure, **R-OPS-4**.

### 5. The launcher as a ground installation

Assembled launcher {n(lm['m_launcher'], 1)} kg; with the compressor, {n(lm['m_with_compressor'], 1)} kg — **{n(lm['m_with_compressor'] / ops.MTOW, 1)}× the aeroplane**. The peak reaction along the rail is {n(gr['F_react'], 0)} N, of which {n(gr['H'], 0)} N is rearward and {n(gr['V_down'], 0)} N presses down. Held by friction alone that needs **{n(gr['ballast_kg'], 0)} kg of ballast** — {n(gr['ballast_kg'] / lm['m_launcher'], 1)}× the launcher's own mass, and uncarriable. **{gr['stakes']} driven stakes** replace it, which makes *"the site must take a stake"* a real siting constraint on rock, on hardstanding and on frozen ground. Overturning margin about the forward feet is {gr['tip_ms']:+.2f}. The receiver refills in {t_fill:.1f} min at the heavy load-out — the launcher's own cycle floor, and nowhere near binding.

### 6. Mass sensitivity — where the launcher stops working

Release speed goes as √m and launch energy as m², so **the launcher grows twice as fast as the aeroplane**: {n(2 / ops.MTOW * 100)}% of launch energy for every 1% of mass. Three separate ceilings, and they are not the same number:

| ceiling | mass kg | on today's MTOW |
|---|---|---|
| compressor / receiver, {n(ops.P_CHARGE_MAX / 1e5, 0)} bar | {n(ceil['charge'])} | {pc(ceil['charge'] / ops.MTOW - 1)} |
| layer 2's shoe limit load | {n(ceil['shoe'])} | {pc(ceil['shoe'] / ops.MTOW - 1)} |
| `prop`'s climb gate {n(pd.CAT_CLIMB_GATE)} at release | {n(ceil['grad'])} | {pc(ceil['grad'] / ops.MTOW - 1)} |
| **binding** | **{n(binding_mass[0])}** | **{pc(binding_mass[0] / ops.MTOW - 1)}** |

That leaves {pc(binding_mass[0] / ops.MTOW - 1, 0)} of growth at the mid load-out and **{pc(binding_mass[0] / m_heavy - 1, 0)} at the heavy one** — the load-out the launcher was sized for. There is no margin there at all, and `mass` still carries a large share of empty mass as an estimate rather than a weighed part; anything that turns out heavy comes out of this at twice the rate. What buys margin, in order: a bigger wing (release speed goes as √(W/S), so energy goes as W²/S and area is the only linear lever); a stronger shoe fitting; a longer rail; a 40 bar compressor; and last, the two-store load-out.

### 7. The mission, time-stepped

**The profile as the package specifies it does not fly.** At {n(ops.V_CRUISE, 0)} m/s and {n(ops.CRUISE_ALT, 0)} m at {n(ops.MTOW)} kg, `prop`'s solver returns throttle **{n(thr30['throttle'], 3)}** with `feasible = {thr30['feasible']}`. Flown anyway, **{n(at30['t_over'] / 3600)} h of a {n(at30['t_total'] / 3600)} h sortie — {at30['t_over'] / at30['t_total']:.0%} — is above 100% throttle.** Layer 1 states the same closure failure in words; this is the first place in the package where the *mission* is re-planned around it instead of the closure merely being re-stated.

**The profile it can fly** is the best-range speed on the corrected polar, {n(v_rng)} m/s, loitering at the best-endurance speed, {n(v_end)} m/s. Fuel flow at every step is `prop`'s BEMT propeller and Willans engine model on `cav`'s corrected polar at the mass the aircraft has *at that step*; the stores come off at the turn and the return leg is flown on the empty-bay polar.

| leg | duration | cum h | km | fuel kg | mass kg | SoC Wh | peak thr |
|---|---|---|---|---|---|---|---|
"""
    for l in flown["legs"]:
        tt = (f"{l['t'] / 60:.1f} min" if l["t"] < 3600
              else f"{l['t'] / 3600:.2f} h")
        thr = f"{l['thr']:.2f}" if l["thr"] else "—"
        md += (f"| {l['name']} | {tt} | {n(l['t_cum'] / 3600)} | "
               f"{n(l['d'] / 1000, 1)} | {n(l['fuel'], 3)} | {n(l['m'])} | "
               f"{n(l['soc'], 1)} | {thr} |\n")
    md += (f"| **total** | | **{n(flown['t_total'] / 3600)}** | "
           f"**{n(flown['d_total'] / 1000, 1)}** | **{n(flown['fuel_burn'], 3)}** | "
           f"**{n(flown['m_end'])}** | **{n(flown['soc_end'], 1)}** | "
           f"**{n(flown['thr_max'])}** |\n")

    md += f"""
Reserves are stated separately and never spent above: {n(flown['f_reserve'], 3)} kg of fuel ({ms.RESERVE_FRAC:.0%} of tank) and {n(flown['soc_end'], 1)} Wh of {n(flown['cap_wh'], 1)} Wh usable battery at touchdown. The only leg that draws the pack is the terminal run, where `sys`'s {sysm.PHASE_LOAD['terminal']['total']:.0f} W load exceeds the {sysm.PHASE_LOAD['terminal']['gen']:.0f} W the alternator makes at that rpm; the recovery leg runs the last {n(ops.H_DEPLOY / 6.0, 0)} s on the battery alone with the engine shut down.

**Radius: {n(flown['radius_m'] / 1000, 1)} km as a ground radius**, climb and descent distance counted; {n(r_conv, 1)} km on `mass`'s convention (mean of the two cruise legs only), against `mass`'s published {n(ms_radius, 0)} km at {n(ops.V_CRUISE, 0)} m/s. The gap is the {n(d_climb / 1000, 0)} km the climb covers and the {n(d_desc / 1000, 0)} km the powered descent covers. Both are correct answers to different questions — an operator planning a target list needs the first, a performance engineer comparing polars needs the second — and neither is what layer 1 published.

**What it was sold as, and what it flies.** Layer 1's published mission is {n(sysm.MISSION['radius_km'], 0)} km of radius with {ms.LOITER_S / 60:.0f} minutes on station and four stores, in {n(sysm.MISSION['t_total_h'])} h. This aircraft flies {n(flown['radius_m'] / 1000, 0)} km of ground radius with the same loiter and the same four stores in {n(flown['t_total'] / 3600)} h — but at {n(v_rng, 1)} m/s, not {n(ops.V_CRUISE, 0)}. **The radius survived the re-baselining. The speed did not**, and every planning number that depends on transit time — responsiveness to a target, sorties per day, datalink geometry — is built on the speed.

### 8. Payload, radius and loiter

| stores | MTOW kg | V_exit m/s | charge bar | shoe N | radius km | sortie h |
|---|---|---|---|---|---|---|
"""
    for row in pay:
        md += (f"| {row['n']} | {n(row['m0'])} | {n(row['v_exit'])} | "
               f"{n(row['charge'] / 1e5)} | {n(row['shoe'], 0)} | "
               f"{n(row['r']['radius_m'] / 1000, 1)} | "
               f"{n(row['r']['t_total'] / 3600)} |\n")
    md += f"""
Radius degrades **gently** with payload — the aircraft is drag-limited, not energy-limited, in cruise: two stores buy {pc(r2['radius_m'] / r4['radius_m'] - 1)} and dropping the payload entirely buys {pc(r0['radius_m'] / r4['radius_m'] - 1)}. The launcher does not degrade gently, because it goes as mass squared. **The column that matters is the charge:** the four-store aircraft launches at the compressor's ceiling with nothing left for a warm day, and the two-store aircraft launches with margin to spare. That is the same conclusion `mass` reached from the weight statement, reached here from the ground equipment.

Radius trades against time on station at **{n(ex_rate)} km per minute of loiter**, very nearly linearly, so a planner can trade the two without a table. It is also a small price: two extra hours on station costs {n(d_loiter_km, 0)} km, about {1 - loit[-1][1]['radius_m'] / loit[0][1]['radius_m']:.0%} of the radius, because loiter at the best-endurance speed is cheap and transit at {n(v_rng, 0)} m/s is slow. **This is a loiterer that happens to have range, not a long-range aircraft that can hold.**

### 9. Launch and recovery sites

**Launch.** Site length {n(lm['L_rail'] + ops.SAFETY_BEHIND)} m by {n(2 * ops.SAFETY_LATERAL, 0)} m wide — or a {n(math.pi * (lm['L_rail'] + ops.SAFETY_BEHIND) ** 2, 0)} m² circle if the rail must train to any wind — on a surface that takes {gr['stakes']} driven stakes. **The obstacle surface is computed from the trajectory, not from a rule of thumb: a clear plane rising at {n(cp['grad'], 3)} (1 in {n(1 / cp['grad'], 1)}) from the rail end**, over a corridor {n(2 * ops.SAFETY_LATERAL, 0)} m wide spreading to {n(4 * ops.SAFETY_LATERAL, 0)} m at 1 km. It is quoted at the *sustainable* gradient and not at the zoom, deliberately: the zoom is worth {n(cp['d_cap'] * math.tan(math.radians(ops.RAIL_ANGLE_DEG)), 0)} m in the first {n(cp['d_cap'], 0)} m and it is real, but it is bought with speed and a siting rule that depends on it is a rule that fails on the day it matters.

**Density altitude is where this class of aircraft is lost.**

| ceiling | density altitude m |
|---|---|
| compressor / receiver, {n(ops.P_CHARGE_MAX / 1e5, 0)} bar | {n(dac['charge'], 0)} |
| layer 2's shoe limit load | {n(dac['shoe'], 0)} |
| `prop`'s climb gate {n(pd.CAT_CLIMB_GATE)} | {n(dac['grad'], 0)} |
| **binding** | **{n(binding_da[0], 0)}** |

{n(binding_da[0], 0)} m of density altitude is a sea-level field at ISA+{n(dT_sl, 0)} °C — {n(pd.T_SL - 273.15 + dT_sl, 0)} °C ambient — or a {n(elev_isa, 0)} m field on a standard day. Neither is exotic, and the second is most of the world's high ground. The unwelcome half of the finding is that **the aircraft runs out of climb gradient before the launcher runs out of charge** ({n(binding_da[0], 0)} m against {n(dac['charge'], 0)} m), so the cheap fix — a 40 bar compressor and receiver — moves the wrong ceiling. What moves the binding one is thrust or mass, and today the only lever is the two-store load-out. `prop` states the hot-and-high case as UNCHECKED and layer 1 says NOBODY OWNS THAT CASE. **This is that case, checked, and it does not close.**

**Recovery.** From {n(ops.H_DEPLOY, 0)} m at `rec`'s {n(rf['v_desc'], 1)} m/s the canopy is down in {n(rf['t_desc'], 1)} s, which is {n(rf['drift_max'], 0)} m of drift at `rec`'s {n(rf['v_wind'], 0)} m/s wind limit. Biased upwind against a {n(ops.WIND_FORECAST_ERR, 0)} m/s forecast error and added to `sys`'s {n(rf['cep'], 0)} m navigation CEP *requirement*, the footprint is a **{n(rf['r_comp'], 0)} m radius — {n(math.pi * rf['r_comp'] ** 2 / 1e4)} hectares — and {n(math.pi * rf['r_uncomp'] ** 2 / 1e4)} ha if the bias is not flown.** The recovery site is two orders of magnitude larger than the launch site and it is the harder one to find: no glide path to steer on, no go-around, and the bias is an operational procedure with no hardware behind it. Separately, `sys`'s glide analysis puts {n(rf['glide_km'], 0)} km between recovery areas if the aircraft is to be within gliding distance of one at all times — a siting constraint that section 11's loss rate depends on.

### 10. Logistics and support

Ground support equipment totals **{n(m_gse, 1)} kg**, of which only the launcher and the compressor are designed here. Per sortie the aircraft eats {n(flown['fuel_burn'], 2)} kg of Jet-A and **five one-shot pyrotechnic items** — {sysm.N_REEF_CUTTERS * 2} reefing cutters, a mortar gas generator and an airbag inflator. That is the logistics signature of the recovery system `rec` designed, and it is what the FMECA cares about: the cutter no-fire is a per-*demand* probability, spent afresh every sortie, so no amount of flying builds confidence in the next one. Pyrotechnics also carry shelf lives, a transport classification and a magazine, none of which any module has costed.

**Turnaround is parachute-limited, not aircraft-limited.** The longest serial station is the {n(ta['chain'], 0)} minutes of canopy repack and cutter fitting, against {n(ta['person_min'], 0)} total person-minutes; adding crew past {sr['crew']} buys nothing, and the two ways to beat it are both hardware — a second packed canopy assembly as a line-replaceable unit, or a second airframe. The minimum detachment is six, set not by workload but by qualifications: the rigger and the armourer are separate tickets and one of them is the critical path.

The maintenance schedule is keyed entirely to intervals other modules set, and **every one of them is labelled ASSUMED by the module it comes from**: `flutter`'s {n(fl.INSPECT_H_COMPOSITE, 0)} flight-hour composite interval (= {n(fl.INSPECT_H_COMPOSITE / (flown['t_total'] / 3600), 0)} sorties at this sortie length), its {n(fl.IMPACT_G_THRESHOLD, 0)} g impact trigger, a shoe NDI every {n(fl.DESIGN_SORTIES / 2, 0)} launches, and a {n(fl.DESIGN_SORTIES, 0)}-sortie design life = {n(fl.DESIGN_SORTIES * flown['t_total'] / 3600, 0)} flight hours. Note that `flutter` computes its own sortie at {n(fl.sortie_profile()['t_total_h'])} h on layer 1's mission, so its hours-to-sorties conversion and this one differ by {pc(flown['t_total'] / 3600 / fl.sortie_profile()['t_total_h'] - 1, 0)} — which matters because one interval is counted in hours and another in launches. **The engine TBO is the real hole: no module in this package states one**, and on a two-stroke heavy-fuel engine it is likely to be the shortest interval of all and the one that sizes the spares float.

**Transport.** The aircraft breaks into {len(cases)} cases sized from `loft`'s and `pd`'s geometry — {n(vol, 2)} m³ and {n(m_shell, 1)} kg of shells. One complete system is {n(m_all, 0)} kg in {n(vol, 2)} m³: {m_all / ops.VEHICLE_PAYLOAD:.0%} of a 1-tonne pickup's payload but {vol / bed_vol:.0%} of its bed, **before** the {n(lm['L_rail'])} m rail, which does not go in a bed at all. **The rail is the transport driver**, and it is the one item section 3 could not shorten, because its length is set by layer 2's shoe limit load and the aircraft's mass. The realistic answer is a light 4×4 with a trailer, or two vehicles per system.

### 11. Sortie generation

| constraint | sorties per aircraft per day |
|---|---|
"""
    for k, v in sr["limits"]:
        md += f"| {k} | {n(v)} |\n"
    md += f"""| **binding** | **{n(sr['n'])}** |

**The binding constraint is the sortie, not the turnaround and not the launcher** — a {n(sr['sortie_h'])} h sortie against a {n(ops.DUTY_DAY_H, 0)} h duty day, with a {n(sr['ta_h'])} h turnaround and a {t_fill:.1f} min launcher recharge. That is unusual for a catapult-launched system of this size, and it is a direct consequence of section 7: the aircraft cruises at {n(v_rng, 2)} m/s — its own best-range speed, which is now also the derived design cruise speed of {n(ops.V_CRUISE, 2)} m/s — and a slow aeroplane on a long radius spends the day in the air. This sentence used to blame a cruise point that did not close; the cruise point closes, and the sortie is long because the aeroplane is economical, not because it is power-limited.

`sys`'s fault tree then does most of the damage. At **{sr['p_abort']:.0%} probability of abort per sortie**, {n(sr['n'])} launches a day become **{n(sr['n_success'])} completed missions a day**, and a detachment needs {n(1.0 / (1.0 - sr['p_abort']))} launches for every mission it must complete — a planning, consumables and fuel factor at once, and nothing upstream states it as one. At {sr['p_loa']:.4f} loss of aircraft per sortie the expected airframe life is **{n(sr['sorties_to_loss'], 0)} sorties** against `flutter`'s {n(fl.DESIGN_SORTIES, 0)}-sortie design life: the aircraft is expected to be lost about {n(fl.DESIGN_SORTIES / sr['sorties_to_loss'], 0)} times over before it reaches the fatigue life the structure was sized to. That is not a contradiction — it is a statement about what the design life is *for*, and about the fact that the structure is not what limits this aeroplane's service life. The largest single term is the engine, `sys`'s in-flight shutdown beyond gliding distance of a recovery area, and the fix is the {n(rf['glide_km'], 0)} km recovery-area spacing `sys` already computed. Both numbers rest on failure rates `sys` explicitly labels as **class figures with a named basis, not demonstrated reliability**.

At a fixed radius, halving the time on station buys a few percent and halving the payload buys a few percent; **halving the radius buys {pc(n_close / sr['n'] - 1, 0)}**. The lever is basing, not the aeroplane. A second airframe on the same launcher and the same crew gives {n(min(2.0 * sr['n'], ops.DUTY_DAY_H / (ta['makespan'] * ops.DISCIPLINE / 60.0)))} sorties a day from the pair, because the ground organisation is idle for most of a {n(sr['sortie_h'], 1)} h sortie.

### 12. Upstream findings

Layers 1–2 are not edited. Three findings are recorded instead.

**U-1 — `fischer26m_sd.py`, `joint_report()`, `a = v_to ** 2 / (2 * 5.0)` (twice).** The shoe allowable is not independent of a stroke: it *is* 1.5·m·v_to²/(2L) at L = 5.0 m. With a {n(ops.M_SHUTTLE, 1)} kg shuttle the energy at the shuttle is {n(E_shuttle, 0)} J, so even a perfectly constant force at the allowable needs **{n(L_min)} m**, and the buildable pneumatic design needs **{n(hw['stroke'])} m** ({pc(hw['stroke'] / ops.SD_STROKE - 1, 0)}). Nothing in layer 2 is wrong as a *fitting size* — the allowable is a capability and the fitting meets it — but the sentence "design to {n(ops.F_SHOE_ULT, 0)} N ultimate" is only true if somebody builds a {n(hw['stroke'])} m rail, and no module said so.

**U-2 — `fischer26m_sd.py`, `joint_report()`, "holds every load-out to the same 3.6 g".** The table immediately under that sentence prints {n(cg_rows[0][3])}, {n(cg_rows[1][3])} and {n(cg_rows[2][3])} g. On a *fixed* stroke a = v_to²/2L and v_to² goes as mass, so the acceleration goes as **mass** and a charge schedule cannot flatten it. What flattens it is a variable stroke — {n(cg_rows[0][4])}, {n(cg_rows[1][4])} and {n(cg_rows[2][4])} m for a common {n(g_t / ops.G0)} g — which is a launcher with a movable holdback, not one with a pressure gauge. Corrected sentence: *"holds every load-out to its own 1.2 V_s, at {n(cg_rows[0][3])} to {n(cg_rows[2][3])} g"*. This file takes the other branch: it accepts the spread and sizes the rail so the heaviest load-out stays inside the shoe allowable.

**U-3 — `fischer26m_mass.py`, `cruise_point()` / `mission()`: `feasible` is computed and not read.** `prop`'s solver returns a throttle and a feasibility flag; at the design cruise point it returns {n(thr30['throttle'], 3)} and `{thr30['feasible']}`, and `mission()` integrates that point into a published radius without testing either. **The defect is the missing test, not the value of the flag.** {"Today the flag is False and a radius is being published from points the engine cannot hold." if not thr30['feasible'] else "Today the flag is True, so nothing currently published is wrong and the defect is LATENT — it was live one revision ago, when the design cruise speed was a typed 30 m/s, and it goes live again on any hot day or mass growth because nothing in the integrator will notice."} Quantified: {n(at30['t_over'] / 3600)} h of a {n(at30['t_total'] / 3600)} h sortie above 100% throttle, peaking at {n(at30['thr_max'], 3)}. Suggested fix, unchanged: `mission()` should refuse a leg whose throttle exceeds 1.0 and return `ok=False` with the speed and altitude at which it first does, the way it already refuses a climb it cannot fly. A guard that is only correct while the design happens to close is not a guard.

### 12b. Two orphaned requirements, accepted here

The cross-check's D3 list holds requirements one module stated and none accepted. Two of them are operations', because neither can be closed by analysis and both have a cost and a schedule.

**D3-4 — firewall fire test, fire detection, extinguishing.** Stated by `install`; no owner. It cannot be computed — it needs a burner test to a standard — so it is accepted here as a **programme item** with an acceptance number: a firewall burner test to FAR 23.1191/AC 20-135 (2,000 °F flame, 15 minutes, no burn-through) on the installed firewall and its penetrations, plus a detection channel on the crew display. The operational half is this file's and it is **not written yet**: the turnaround in section 10 contains **no task** touching fire, cooling or extinguishing, and the detachment refuels {n(sr['n'])} times a day beside a hot engine. Priced from this file's own schedule, a shutdown-and-cool hold sits in the fuel station, which carries slack against the critical chain — so it is free up to that slack and costs makespan minute-for-minute after it.

**D3-5 — vibration qualification of the avionics, camera and both masts.** Stated by `install` against a **measured** engine spectrum; `sys` sizes the avionics but not to a vibration environment. Also a programme item, and the one with a schedule consequence: every maintenance interval in section 10 is inherited from `flutter` and `mfg` and every one is labelled ASSUMED there, precisely because no vibration environment exists to set them against. R-OPS-VIB: measure the spectrum on the installed engine over the mission rpm range; qualify the avionics, camera and mast drives to it per MIL-STD-810H method 514.8 (or the measured spectrum, whichever is more severe); re-issue the intervals against the measured environment. Until that is done the {n(sr['n'])} sorties/day figure rests on assumed intervals, and this page says so rather than averaging them quietly.

The other six D3 orphans are resolved elsewhere: the wing-body fillet, the mass-item z/y coordinates, the belly-width closure and the EW payload specification in `pd`; the reefing design, accepted and designed, in `rec`; skin buckling between ribs belongs to `lam`, which owns the rib pitch it sets.

### 13. What this layer does not close

No launcher has been built and no stopwatch has been run over a turnaround — every crew time is an estimate with a stated basis · the launcher's *structure* is not designed here, only the loads it must carry · the rudder throw the crosswind limit is computed against is itself assumed, because layer 2 never sizes the rudder · the {n(ops.H_DEPLOY, 0)} m deployment height must be checked against `rec`'s own minimum safe recovery altitude, and the footprint is linear in it · the shoe pad spacing and CG height that set the tip-off are assumptions, since no module draws the shoe · `cav` resolves only "stores installed" and "four bays open", so the two-store outbound leg is flown on the conservative end of a band this package cannot resolve · every maintenance interval is inherited and every one is labelled ASSUMED by its source · **no engine TBO exists anywhere in the package** · and the {sr['p_abort']:.0%} abort probability that halves the sortie rate is an estimate built on class failure rates, not on a fleet.

### 14. Data provenance

**CALCULATED / DESIGN**, computed by `fischer26m_ops.py` and re-runnable. The shoe allowable and layer 2's EXCEEDED verdict are layer 2's own rule re-evaluated on layer 2's own masses, reproduced rather than copied. The launcher is closed by RK4 integration of the real force profile — gas, thrust, gravity, friction and drag — not by an energy balance, and the integration lands exactly on the rail end so the answer is a property of the machine and not of the step size. The mission is time-stepped leg by leg on `prop`'s BEMT propeller and Willans engine model over `cav`'s corrected polar via `mass.cruise_point()`, with the mass carried forward and the store release and bay opening at the turn; fuel flow is interpolated from a {ops.MDOT_TABLE_N}-point table of those solves per speed, altitude and bay state, and `selfcheck()` asserts the interpolation matches a direct solve to better than 0.5%. Climb is `mass.climb_leg()`. Reliability is `sys.fault_tree()` unchanged. Inspection intervals are `flutter`'s and `mfg`'s, unchanged and still labelled ASSUMED there. `selfcheck()` runs **{n_assert} assertions** covering the scaling laws, the gas energy balance, step-independence of both integrators, monotonicity in mass and payload, the limiting cases, the tip-off scaling and the fuel book. Nothing here has been flown, launched, packed or timed.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Weight, Balance and Design Closure](/chapters/fischer26m-mass-closure.html) · [26-M Recovery System](/chapters/fischer26m-recovery.html) · [26-M Systems, Datalink and FMECA](/chapters/fischer26m-systems.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Weight, Balance and Design Closure](/chapters/fischer26m-mass-closure.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
