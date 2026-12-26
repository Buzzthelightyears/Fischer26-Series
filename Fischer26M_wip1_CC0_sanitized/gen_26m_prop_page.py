#!/usr/bin/env python3
"""Generate out/pages_fischer26m_prop.md from fischer26m_prop.py.

Every number in the prose below is interpolated from the module. Nothing is
typed twice: if the propeller changes, this page changes with it.
"""
import io
import math
import os
import sys
import contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd          # noqa: E402
import fischer26m_sd as sd          # noqa: E402
import fischer26m_prop as pr        # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "out", "pages_fischer26m_prop.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pr.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def rad(mi):
    """A radius, or an honest dash. A mission that does not close has no radius:
    zero kilometres is not a small number, it is a statement that the aircraft
    cannot fly the leg."""
    return f"{mi['radius_m'] / 1000:,.0f} km" if mi["ok"] else "**does not close**"


def hrs(mi, h):
    return f"{h:,.2f} h" if mi["ok"] else "—"


def ratio_pct(a, b):
    """a/b - 1 as a percentage, or 'n/a' when b is a radius that does not exist."""
    return f"{a / b - 1:+.0%}" if b > 0.0 else "n/a"


def main():
    listing = capture()

    blade, ev = pr.selected()
    # The cruise point has to be one the aircraft can hold. At the re-baselined
    # mass the design cruise speed is outside the power envelope, so the module
    # hands back the achievable best-range point instead and says which it is.
    V_ach, cr, at_design = pr.achievable_cruise(blade)
    cr_design = pr.level_flight_point(blade, pr.V_CRUISE, pr.CRUISE_ALT,
                                      blade["ratio"], blade["dbeta"])
    v_max_level = pr.max_level_speed(blade, pr.CRUISE_ALT, pr.MTOW)
    m_max_design = pr.max_mass_at_speed(blade, pr.V_CRUISE, pr.CRUISE_ALT)
    h_max_design = pr.max_alt_at_speed(blade, pr.V_CRUISE, pr.MTOW)
    h_service = pr.ceiling(blade, pr.MTOW, roc_target=pr.SERVICE_CEILING_ROC)
    h_absolute = pr.ceiling(blade, pr.MTOW, roc_target=0.0)
    la = ev["launch"]
    ratio, dbeta = blade["ratio"], blade["dbeta"]

    rows, _failed = pr.build_all()
    rows = sorted(rows, key=lambda r: -r[5])
    best = rows[0]
    geared = max((r for r in rows if r[0] != 1.0), key=lambda r: r[5])

    st = pr.equilibrium_rpm(blade, 0.0, 0.0, ratio, dbeta, throttle=1.0)
    vcl, roc_sl, rcl = pr.best_climb_speed(blade, 0.0)
    vcl3, roc3, rcl3 = pr.best_climb_speed(blade, pr.CRUISE_ALT)

    # peak efficiency and where it sits
    n_rated = pr.ENG_N_RATED / ratio
    peak = max(((pr.bemt(blade, J / 100.0 * n_rated * blade["D"], pd.RHO_SL,
                         pd.MU_SL, n_rated, dbeta), J / 100.0)
                for J in range(0, 121, 2)), key=lambda t: t[0]["eta"])
    eta_peak, J_peak = peak[0]["eta"], peak[1]

    bs = pr.best_speeds(blade, pr.CRUISE_ALT, m=pr.MTOW)
    cls = pr.classical_speeds(pr.CRUISE_ALT, pr.MTOW)
    v_rng, r_rng = bs["range"]
    v_end, r_end = bs["endurance"]

    # The ladder, at the DESIGN cruise speed — this is where the aircraft runs
    # out of power, and the rungs that do not close say so.
    mi_pub = pr.mission(blade, eta=pr.ETA_PUB_L1, bsfc_c=pr.BSFC_PUB_L1,
                        accessories=False)
    mi_acc = pr.mission(blade, eta=pr.ETA_PUB_L1, bsfc_c=pr.BSFC_PUB_L1,
                        accessories=True)
    mi_eta = pr.mission(blade, eta=None, bsfc_c=pr.BSFC_PUB_L1,
                        accessories=True)
    mi_design = pr.mission(blade)
    # and the mission that DOES close, flown at the searched best-range speed
    mi = pr.mission(blade, V_cr=V_ach)
    mi_rng = mi
    # the same pair at the achievable speed, so the accessory cost is a number
    # rather than a division by a radius that does not exist
    mi_pub_a = pr.mission(blade, eta=pr.ETA_PUB_L1, bsfc_c=pr.BSFC_PUB_L1,
                          accessories=False, V_cr=V_ach)
    mi_acc_a = pr.mission(blade, eta=pr.ETA_PUB_L1, bsfc_c=pr.BSFC_PUB_L1,
                          accessories=True, V_cr=V_ach)
    # the geared candidate that CAN still hold the design cruise speed
    geared_ok = [r for r in rows if r[0] != 1.0 and r[4]["cruise"]["feasible"]]
    g_best = max(geared_ok, key=lambda r: r[5]) if geared_ok else None
    mi_geared = pr.mission(g_best[3], V_cr=pr.V_CRUISE) if g_best else None

    # The sensitivity grid is flown at the achievable speed: at the design speed
    # every cell is power-limited and the table would measure the power gate
    # rather than the two assumptions it exists to measure.
    grid = [(e, b, pr.mission(blade, eta=e, bsfc_c=b, accessories=True,
                              V_cr=V_ach))
            for e in pr.ETA_BAND for b in pr.BSFC_BAND]
    closed_cells = [g[2]["radius_m"] for g in grid if g[2]["ok"]]
    n_open_cells = len(grid) - len(closed_cells)
    r_min = min(closed_cells) if closed_cells else 0.0
    r_max = max(closed_cells) if closed_cells else 0.0

    T_cr, P_thrust_cr, CL_cr, LD_cr = pr.thrust_required(pr.V_CRUISE,
                                                         pr.CRUISE_ALT)
    D_la, _, _, _ = pr.thrust_required(pr.V_LAUNCH, 0.0)
    a_cr = pr.sound_speed(pr.T_CR)
    v_tip_cr = 2.0 * math.pi * cr["n"] * blade["R"]
    M_hel_D = math.hypot(2.0 * math.pi
                         * pr.equilibrium_rpm(blade, sd.V_D, pr.CRUISE_ALT,
                                              ratio, dbeta, 1.0)["n"]
                         * blade["R"], sd.V_D) / a_cr
    T_l1_static = (2.0 * pd.RHO_SL * math.pi * blade["R"] ** 2
                   * pr.ENG_P_RATED ** 2) ** (1 / 3.0) * 0.65

    # BSFC map row for the cruise rpm, for the table in the prose
    rpm_cols = (4500, 5000, 5500, 6000, 6500)

    def bs_row(load):
        return " | ".join(f"{pr.bsfc(load * pr.eng_power_wot(rp / 60.0, 0.0), rp / 60.0):.3f}"
                          for rp in rpm_cols)

    md = f"""<a id="fischer26m-prop"></a>
<!-- page: /chapters/fischer26m-propeller-fuel-map.html | slug: fischer26m-propeller-fuel-map -->

```yaml
id: "F.M-PR"
title: Fischer 26-M — Propeller Map and Partial-Load Fuel Map
cluster: FISCHER26
source: /chapters/fischer26m-propeller-fuel-map.html
depends_on: ["F.M-PD", "F.M-SD", "F.M"]
related: ["F.BM", "F.B", "F.1"]
influences: ["F.M-PD"]
status: reference
trl: 2
```

## Fischer 26-M — Propeller Map and Partial-Load Fuel Map

*Source page:* `/chapters/fischer26m-propeller-fuel-map.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-PR

*Summary:* A blade-element momentum propeller designed, mapped and matched to the engine; a Willans-line partial-load fuel model; and the mission recomputed on both, at the re-baselined mass and with the alternator charged. Closes the two items the completion status named as the largest uncertainties in the design. Its own headline finding — that the design cruise speed no longer existed at the re-baselined mass — is now **closed**, because layer 1 derives that speed rather than publishing one; the launch thrust gate is **not**, and is published as a live failure. Computed by `fischer26m_prop.py`; this page is generated from it.

> **KEY TAKEAWAY:** {"**The design cruise speed CLOSES, and it was this module's headline failure.**" if cr_design['feasible'] else "**The design cruise speed no longer exists.**"} At the re-baselined MTOW of {n(pr.MTOW, 2)} kg, with the alternator's {n(pr.P_ACCESSORY, 0)} W charged to the crankshaft, the maximum level speed at {n(pr.CRUISE_ALT, 0)} m is **{n(v_max_level, 2)} m/s** against a design cruise of {n(pr.V_CRUISE, 2)} m/s, which is held on **{cr_design['throttle']:.1%}** of the throttle range — {1 - cr_design['throttle']:+.1%} in hand. It stays available up to {n(m_max_design, 2)} kg ({m_max_design - pr.MTOW:+.2f} kg of growth) and up to {n(h_max_design, 0)} m ({h_max_design - pr.CRUISE_ALT:+,.0f} m above the cruise altitude). **Nothing in the propulsion moved to achieve that**: layer 1 stopped publishing a cruise speed and started deriving it as {n(pd.VC_OVER_VH, 2)} V_h, and this module's independently searched best-range speed of {n(V_ach, 2)} m/s lands {abs(V_ach / pr.V_CRUISE - 1):.2%} away from it. This page previously reported no radius at all at the design speed; the altitude row it quoted was also an artefact of a search bracket that could not return an answer above the cruise altitude, and that is fixed.
>
> **The mission closes** at that speed — radius **{rad(mi)}**, {n(mi['cruise_time_s'] / 3600, 2)} h of cruise and {n((mi['cruise_time_s'] + mi['climb']['t'] + pr.LOITER_S) / 3600, 2)} h aloft. **The binding margin is now the ceiling, not the speed.** Climb at MTOW is **{n(roc_sl, 2)} m/s** at sea level and **{n(roc3, 2)} m/s** at the cruise altitude, giving a service ceiling of {n(h_service, 0)} m — **{n(h_service - pr.CRUISE_ALT, 0)} m** above the altitude the mission is flown at, on a standard day, which is a coincidence rather than a margin, and no hot-and-high case is run anywhere in this package.
>
> The propulsion assumptions themselves came out well: propeller efficiency at the cruise point is **{n(cr['eta'], 3)}** against layer 1's flat {n(pr.ETA_PUB_L1, 2)} ({cr['eta'] / pr.ETA_PUB_L1 - 1:+.0%}) and partial-load BSFC is **{n(cr['bsfc'], 3)} kg/kWh** against its conservative {n(pr.BSFC_PUB_L1, 2)} ({cr['bsfc'] / pr.BSFC_PUB_L1 - 1:+.0%}). Both add radius. What removes it is the {n(pr.ELEC_STEADY_W, 1)} W of continuous electrical load — {n(pr.P_ACCESSORY, 0)} W of shaft power, {pr.P_ACCESSORY / pd.power_available(pr.CRUISE_ALT):.0%} of everything the engine can make at {n(pr.CRUISE_ALT, 0)} m — worth **{ratio_pct(mi_acc_a['radius_m'], mi_pub_a['radius_m'])} of the radius on its own**, and the {n(pr.MTOW - pd.MASS_BASELINE_L1, 2)} kg of mass the aircraft has gained since the {n(pd.MASS_BASELINE_L1, 2)} kg baseline the {n(pr.RADIUS_PUB_L1_KM, 0)} km was published at. Layer 1's **catapult gate of T/W ≥ {n(pr.TW_LAUNCH_GATE, 2)} still does not close on any propeller in the trade**; the best is {n(pr.max_tw_in_trade(), 3)}, and the adopted one gives {n(la['T'] / pr.W_MTOW, 3)}.

### 1. What the propeller has to do, and what it is

The duty cycle is read off the aircraft, not chosen: layer 1's drag polar and layer 2's mass give **{n(T_cr, 1)} N** of thrust at {n(pr.V_CRUISE, 0)} m/s and {n(pr.CRUISE_ALT, 0)} m ({n(P_thrust_cr, 0)} W of thrust power, L/D {n(LD_cr, 2)}), against an engine lapsing to {n(pd.power_available(pr.CRUISE_ALT), 0)} W at that altitude and an accessory load of {n(pr.P_ACCESSORY, 0)} W.

The blade is designed by the **Betz minimum-induced-loss condition** in the Adkins & Liebeck formulation, then converted to the **constant geometric pitch** a moulded blade actually has, and the twist error that conversion costs is reported rather than hidden. The design section lift coefficient is chosen by sweep, not assumed: {n(pr._best_cl_design(), 2)}.

| | Adopted |
|---|---|
| Drive | {"direct" if ratio == 1.0 else f"{ratio:.1f}:1 belt"} |
| Diameter | {n(blade['D'] * 1000, 0)} mm ({n(blade['D'] * 39.3701, 1)} in) |
| Blades | {blade['B']} |
| Geometric pitch | {n(blade['P'] * 1000, 0)} mm ({n(blade['P'] * 39.3701, 1)} in), P/D {n(blade['PD'], 3)} |
| Pitch offset from the Betz design | {math.degrees(dbeta):+.2f}° |
| Activity factor per blade | {n(pr.activity_factor(blade), 1)} |
| Disc solidity | {n(pr.solidity(blade), 4)} |
| Nomenclature | a {blade['D'] * 39.3701:.0f} × {blade['P'] * 39.3701:.0f} propeller |

The fixed pitch is a **solve, not a preference**: it is set so that at wide-open throttle at layer 2's V_Cmax of {n(sd.V_CMAX, 0)} m/s at cruise altitude the engine turns exactly its rated {pd.ENG_RPM:,} rpm. Finer and it overspeeds in level flight; coarser and it can never reach rated power, losing both top speed and climb.

### 2. Direct drive against a reduction — decided on range, not on efficiency

A belt reduction is unambiguously the more *efficient* propeller: bigger disc, lower tip speed, better advance ratio.

| Drive | D (m) | η installed | Tip speed | Fuel | Screen range | Holds {n(pr.V_CRUISE, 0)} m/s? |
|---|---|---|---|---|---|
|---|---|---|---|---|---|---|
| **direct (adopted)** | {n(best[2], 2)} | **{n(best[4]['eta_installed'], 4)}** | {n(best[4]['v_tip'], 0)} m/s | {n(pd.FUEL_MASS, 2)} kg | **{n(best[5], 0)} km** | **no** ({best[4]['cruise']['throttle']:.2f} throttle) |
| {geared[0]:.1f}:1 belt | {n(geared[2], 2)} | {n(geared[4]['eta_installed'], 4)} | {n(geared[4]['v_tip'], 0)} m/s | {n(pd.FUEL_MASS - pr.BELT_MASS, 2)} kg | {n(geared[5], 0)} km | {"yes" if geared[4]['cruise']['feasible'] else "no"} ({geared[4]['cruise']['throttle']:.2f} throttle) |

The "screen range" column is specific range times fuel at the **design** cruise speed, computed for every candidate at one condition so the ranking is like for like. At {n(pr.MTOW, 2)} kg that condition is outside the power envelope for the direct-drive candidates, so those figures rank propellers — they are not missions. Section 5 flies the winner at a speed it can hold.

Efficiency alone is the wrong score. At a fixed MTOW set by the catapult, the {n(pr.BELT_MASS, 2)} kg the drive costs comes out of the fuel one for one, and {1 - pr.BELT_ETA:.0%} of the shaft power goes into the belt. The reduction wins **{geared[4]['eta_installed'] / best[4]['eta_installed'] - 1:+.1%}** on efficiency and loses **{1 - geared[5] / best[5]:.1%}** on range.

It wins decisively on one thing: tip speed falls from {n(best[4]['v_tip'], 0)} to {n(geared[4]['v_tip'], 0)} m/s, a {1 - geared[4]['v_tip'] / best[4]['v_tip']:.0%} reduction, which on the customary fifth-power scaling for loading noise is of order **{-10 * math.log10((geared[4]['v_tip'] / best[4]['v_tip']) ** 5):.0f} dB**. If acoustic signature is the binding requirement for an ISR platform, the reduction drive is the answer and it costs {1 - geared[5] / best[5]:.0%} of the range. **No acoustic requirement exists anywhere in this package for that number to be judged against.** The trade is stated here and deliberately left open; the range-optimal choice is adopted in its absence.

### 3. The map

Peak efficiency is **{n(eta_peak, 4)} at J {n(J_peak, 2)}**. Cruise runs at J {n(cr['J'], 3)}, giving **{n(cr['eta'], 4)}** — {n(eta_peak - cr['eta'], 4)} below the peak, which is precisely the price of pitching for rated rpm at V_Cmax rather than for the cruise point.

Efficiency is **not** a constant, which is what layer 1's flat {n(pr.ETA_PUB_L1, 2)} assumed. Across the operating points it runs from {n(la['eta'], 3)} at launch through {n(rcl['eta'], 3)} in the climb to {n(cr['eta'], 3)} at cruise. A flat value overstates climb and understates cruise, which is why layer 1's climb figures are optimistic and its range figures pessimistic at the same time.

**Static thrust carries its caveat.** At the wide-open-throttle static equilibrium ({n(st['rpm'], 0)} rpm, sea level) the model gives {n(st['T'], 1)} N at a figure of merit of {n(pr.static_fm(), 3)}, with {st['n_stall']} of {pr.NSEC} annuli stalled. Layer 1's actuator-disc expression with a figure of merit of 0.65 gives {n(T_l1_static, 1)} N for the same disc — {st['T'] / T_l1_static - 1:+.0%}. At J = 0 there is no through-flow to define the annulus streamtubes and most of the blade is past stall, which is exactly where a 2-D section table is least trustworthy; measured static thrust for propellers of this class typically falls 5–15% below a BEMT prediction. It is quoted as an upper bound, and R-PROP-2 sets the acceptance at {n(0.85 * st['T'], 0)} N.

**A fixed-pitch propeller sits at rated speed only at the one condition it was trimmed for.** Trimmed for rated at V_Cmax at altitude, it runs to {n(st['rpm'], 0)} rpm at the static sea-level point ({st['rpm'] / pd.ENG_RPM - 1:+.1%}, because at J = 0 it unloads) and only {n(la['rpm'], 0)} rpm at launch ({la['rpm'] / pd.ENG_RPM - 1:+.1%}, because there it is more heavily loaded). The overspeed is small enough to hold on the governor or to throttle back on the launcher — but it belongs in the flight manual, not in a surprise on the rail.

**Compressibility is not a driver.** The worst helical tip Mach anywhere in the envelope is {n(M_hel_D, 3)} (at V_D), against a design gate of {n(pr.M_TIP_GATE, 2)} and a drag-divergence figure near M 0.8 for a thin propeller section. Cruise tip speed {n(v_tip_cr, 1)} m/s, blade passage frequency {n(blade['B'] * cr['n'], 0)} Hz.

### 4. The partial-load fuel map

A two-stroke's part-load consumption is not a free parameter. Brake power is indicated power minus friction, and friction does not care about the throttle:

`BSFC = (1 / (η_i · LHV)) · (1 + P_friction / P_brake)`

Anchored on the manufacturer's published **{n(pr.ENG_BSFC_RATED, 3)} kg/kWh** at the rated point, with an assumed {n(pr.FMEP_RATED_BAR, 2)} bar of friction mean effective pressure, this gives an indicated efficiency of {n(pr.ETA_IND, 4)} and {n(pr.friction_power(pr.ENG_N_RATED), 0)} W of friction power at rated speed.

| Load | {" | ".join(f"{rp:,} rpm" for rp in rpm_cols)} |
|---|{"---|" * len(rpm_cols)}
| 25% | {bs_row(0.25)} |
| 50% | {bs_row(0.50)} |
| 75% | {bs_row(0.75)} |
| 100% | {bs_row(1.00)} |

**The cruise point is not where layer 1 thought it was — and it is not at the design cruise speed either.** At {n(pr.MTOW, 2)} kg the aircraft cannot hold {n(pr.V_CRUISE, 0)} m/s at {n(pr.CRUISE_ALT, 0)} m, so the point below is quoted at **{n(V_ach, 1)} m/s**, the searched best-range speed, which it can. There the engine can make {n(pr.eng_power_wot(cr['n_crank'], pr.CRUISE_ALT), 0)} W at the equilibrium {n(cr['rpm'], 0)} rpm and the propeller plus accessories want {n(cr['P_shaft'], 0)} W of it — **{cr['load_frac']:.0%} load, not the "~50%" layer 1's comment assumed**. That is only {cr['P_shaft'] / pr.ENG_P_RATED:.0%} of *sea-level* rated power, which is where the "~50%" came from, and it is the wrong ratio to use. At that load the engine burns **{n(cr['bsfc'], 4)} kg/kWh** — {cr['bsfc'] / pr.BSFC_PUB_L1 - 1:+.1%} against layer 1's conservative {n(pr.BSFC_PUB_L1, 2)}, {cr['bsfc'] / pd.ENG_BSFC_PARTIAL - 1:+.1%} against the {n(pd.ENG_BSFC_PARTIAL, 3)} layer 1 now carries, and {cr['bsfc'] / pr.ENG_BSFC_RATED - 1:+.1%} against the published full-load figure. Fuel flow {n(cr['mdot'] * 3600, 3)} kg/h.

The {n(pr.BSFC_PUB_L1, 2)} layer 1 assumed "at ~50% load" is what this engine would burn at a far deeper throttle setting than the aircraft ever uses. The assumption was not conservative; it was mis-placed on the map.

### 5. The mission, one correction at a time

At the **design cruise speed** of {n(pr.V_CRUISE, 0)} m/s at {n(pr.CRUISE_ALT, 0)} m, {n(pr.MTOW, 2)} kg:

| | Radius | Endurance | Cruise fuel |
|---|---:|---:|---:|
| layer 1's pair (η {n(pr.ETA_PUB_L1, 2)}, BSFC {n(pr.BSFC_PUB_L1, 2)}, accessories free) | {rad(mi_pub)} | {hrs(mi_pub, mi_pub['cruise_time_s'] / 3600)} | {n(mi_pub['f_cruise'], 2)} kg |
| + accessory load charged to the crankshaft | {rad(mi_acc)} | {hrs(mi_acc, mi_acc['cruise_time_s'] / 3600)} | {n(mi_acc['f_cruise'], 2)} kg |
| + computed propeller efficiency (BEMT map) | {rad(mi_eta)} | {hrs(mi_eta, mi_eta['cruise_time_s'] / 3600)} | {n(mi_eta['f_cruise'], 2)} kg |
| + computed BSFC (Willans line) | {rad(mi_design)} | {hrs(mi_design, mi_design['cruise_time_s'] / 3600)} | {n(mi_design['f_cruise'], 2)} kg |

{"**Read the dashes as what they are.** A rung that does not close has no radius, and the reason is not arithmetic — it is that the shaft power the aircraft needs exceeds what the engine can make. At the first cruise step the last rung wants " + n(mi_design['limit']['P_need'], 0) + " W against " + n(mi_design['limit']['P_avail'], 0) + " W available, a deficit of " + n(mi_design['limit']['deficit'], 0) + " W. The first rung closes only because it charges the alternator to nothing; charging it is what pushes the aircraft over the power line, and the propeller and fuel corrections are not large enough to pull it back." if mi_design.get('limit') else "**Every rung closes, and this table used to have dashes in it.** The last rung is the full model — computed propeller efficiency and computed BSFC, with the alternator charged — and it returns " + rad(mi_design) + " at the design cruise speed. The first rung is larger only because it generates " + n(pr.P_ACCESSORY, 0) + " W of accessory shaft power for free; charging it is the single largest correction on the ladder, and the propeller and fuel corrections together very nearly pull it back."}

Flown at the **searched best-range speed of {n(V_ach, 2)} m/s** — which is the design cruise speed to {abs(V_ach / pr.V_CRUISE - 1):.2%} — the mission closes:

| | Value |
|---|---:|
| Radius (range/2, layer 1's convention) | **{rad(mi)}** |
| Cruise endurance | {n(mi['cruise_time_s'] / 3600, 2)} h |
| Total time aloft, incl. climb and loiter | {n((mi['cruise_time_s'] + mi['climb']['t'] + pr.LOITER_S) / 3600, 2)} h |
| Ground distance covered in the climb (not credited) | {n(mi['climb']['dist'] / 1000, 0)} km |

The mission structure is layer 1's, kept deliberately: start, climb, 30-minute loiter, {pr.RESERVE_FRAC:.0%} reserve, cruise on what is left, radius = range/2. Computed budget: {n(mi['f_start'], 2)} kg start and launch, {n(mi['climb']['fuel'], 2)} kg to climb ({n(mi['climb']['t'] / 60, 1)} min), {n(mi['f_loiter'], 2)} kg loiter at {n(mi['V_loiter'], 1)} m/s, {n(mi['f_reserve'], 2)} kg reserve, **{n(mi['f_cruise'], 2)} kg for cruise** of {n(mi['fuel_total'], 2)} kg loaded.

**Climb and ceiling, at {n(pr.MTOW, 2)} kg on the real propeller.** These are the figures that have moved furthest, because climb spends power rather than saving fuel and the aircraft has gained {n(pr.MTOW - pd.MASS_BASELINE_L1, 2)} kg:

| | Value |
|---|---:|
| Best rate of climb, sea level | **{n(roc_sl, 2)} m/s** at {n(vcl, 1)} m/s |
| Best rate of climb, {n(pr.CRUISE_ALT, 0)} m | **{n(roc3, 2)} m/s** at {n(vcl3, 1)} m/s |
| Time to climb to {n(pr.CRUISE_ALT, 0)} m | **{n(mi['climb']['t'] / 60, 1)} min** ({n(mi['climb']['fuel'], 2)} kg) |
| Service ceiling ({n(pr.SERVICE_CEILING_ROC, 1)} m/s) | **{n(h_service, 0)} m** ({n(h_service - pr.CRUISE_ALT, 0)} m above cruise altitude) |
| Absolute ceiling | {n(h_absolute, 0)} m |

{n(h_service - pr.CRUISE_ALT, 0)} m of service-ceiling margin over the altitude the mission is flown at is not a margin; it is a rounding error. Any hot day or heavier load-out puts the cruise altitude above the ceiling, and that case has **not** been run here.

### 6. Best-range and best-endurance speeds — searched, not assumed

The classical answers hold only for a constant efficiency and a constant BSFC, and neither is constant here.

| | Searched | Classical |
|---|---|---|
| Best range | **{n(v_rng, 1)} m/s** ({n(v_rng / r_rng['mdot'] / 1000, 1)} km/kg) | max L/D at {n(cls['L/D max'][0], 1)} m/s |
| Best endurance | **{n(v_end, 1)} m/s** ({n(1 / r_end['mdot'] / 3600, 2)} h/kg) | max C_L^1.5/C_D at {n(cls['CL^1.5/CD max'][0], 1)} m/s |
| Design cruise | {n(pr.V_CRUISE, 1)} m/s — **unattainable**, above the {n(v_max_level, 2)} m/s maximum level speed | — |

Both searched speeds sit **above** the classical ones — {n(v_rng - cls['L/D max'][0], 1)} and {n(v_end - cls['CL^1.5/CD max'][0], 1)} m/s respectively — because the propeller and the engine both get worse as the throttle closes, which penalises flying slowly in a way the constant-efficiency form cannot see.

The search band itself now ends at the power limit rather than at an economic one. Every speed above {n(v_max_level, 2)} m/s is outside the aircraft's installed power at {n(pr.MTOW, 2)} kg, the design cruise speed included, so there is no specific range to quote there at all — the aircraft cannot hold it. Best endurance at {n(v_end, 1)} m/s gives a radius of {rad(pr.mission(blade, V_cr=v_end))} against {rad(mi)} at the best-range speed: the two are close, because the usable speed band has been squeezed to about {n(v_max_level - v_end, 1)} m/s wide.

Best endurance lands on the **lower bound of the search** ({n(v_end, 1)} m/s = 1.15 × stall), not on an interior optimum. Fuel flow is still falling there; what stops the aircraft going slower is stall margin against the {n(sd.N_LIMIT_POS, 2)} g gust case, not economy. The loiter speed is therefore a handling decision, and it should be recorded as one.

### 7. What the two assumptions were worth

Mission radius, km, with η and BSFC forced constant and the accessory load charged in every cell. **The grid is flown at {n(V_ach, 1)} m/s, not the design {n(pr.V_CRUISE, 0)} m/s** — at the design speed every cell is power-limited and the table would measure the power gate rather than the two assumptions it exists to measure:

| BSFC \\ η | {" | ".join(f"{e:.2f}" for e in pr.ETA_BAND)} |
|---|{"---:|" * len(pr.ETA_BAND)}
""" + "".join(
        f"| **{b:.3f}** | "
        + " | ".join(
            (f"{g[2]['radius_m'] / 1000:.0f}" if g[2]["ok"] else "—")
            for g in grid if abs(g[1] - b) < 1e-12) + " |\n"
        for b in pr.BSFC_BAND) + f"""
Across the {len(closed_cells)} cells that close, the radius spans **{n(r_min / 1000, 0)} to {n(r_max / 1000, 0)} km — a factor of {n(r_max / r_min, 2) if r_min > 0 else 'n/a'}**. No airframe change available at this stage of the design moves the radius that far.{" A further " + str(n_open_cells) + " cell(s) do not close at all, which is the sharper statement: at the low end of the credible efficiency band this aircraft has no cruise." if n_open_cells else ""} That is the argument for the dyno and the whirl rig being the cheapest engineering on the programme, and against quoting a radius to three figures before either has been run.

Against the {n(pr.RADIUS_PUB_L1_KM, 0)} km layer 1 published at the {n(pd.MASS_BASELINE_L1, 2)} kg baseline, the corrected figure is {rad(mi)} ({ratio_pct(mi['radius_m'] / 1000, pr.RADIUS_PUB_L1_KM)}). Three effects and they do not point the same way: BSFC was pessimistic by {1 - cr['bsfc'] / pr.BSFC_PUB_L1:.0%} and efficiency by {cr['eta'] / pr.ETA_PUB_L1 - 1:.0%}, both of which **add** radius; the electrical load was charged to nothing at all, worth {ratio_pct(mi_acc_a['radius_m'], mi_pub_a['radius_m'])}; and the aircraft has gained {n(pr.MTOW - pd.MASS_BASELINE_L1, 2)} kg. **The mass is the dominant term, and it is the only one that is a change to the aircraft rather than to the sums.**

### 8. Requirements — stated as measurements, not as margins

**R-PROP-1 — engine dyno map.** Full-load torque and power {2500:,}–{7000:,} rpm in 250 rpm steps (accept ≥ {n(pr.ENG_P_RATED, 0)} W at {pd.ENG_RPM:,} rpm within −3%; torque peak between {n(0.60 * pd.ENG_RPM, 0)} and {n(0.85 * pd.ENG_RPM, 0)} rpm — **the curve shape used here is assumed and this is the measurement that replaces it**). BSFC at five loads × five speeds; the single cell the radius rests on is **≤ {n(cr['bsfc'], 3)} kg/kWh at {n(cr['P_shaft'], 0)} W / {n(cr['rpm'], 0)} rpm** — quoted at {n(V_ach, 1)} m/s, because the design cruise speed is not a condition the aircraft can be tested against. Motoring friction within ±25% of {n(pr.friction_power(pr.ENG_N_RATED), 0)} W at rated speed. Alternator shaft power ≤ {n(pr.P_ACCESSORY, 0)} W at the {n(pr.ELEC_STEADY_W, 0)} W electrical load.

**R-PROP-2 — propeller characterisation.** Whirl rig or tunnel: static thrust ≥ {n(0.85 * st['T'], 0)} N (0.85 × the BEMT figure, because BEMT is known to run optimistic at J = 0); η ≥ {n(cr['eta'] - 0.05, 3)} at J = {n(cr['J'], 3)}; and the blade's own structural check, which is **not analysed anywhere in this package**.

**R-PROP-5 — the design cruise speed {"CLOSES at this mass, and it was this module's headline failure" if cr_design['feasible'] else "no longer exists at this mass"}.** It was a *requirements* failure, not a propeller one: layer 2 used to carry a hand-typed V_CRUISE inherited from the {n(pd.MASS_BASELINE_L1, 2)} kg baseline, where the same propeller and engine reach {n(pr.max_level_speed(blade, pr.CRUISE_ALT, pd.MASS_BASELINE_L1), 2)} m/s, and neither the {n(pr.MTOW - pd.MASS_BASELINE_L1, 2)} kg of mass nor the {n(pr.P_ACCESSORY, 0)} W of accessory load was ever fed back into it. {"It is CLOSED by option (a) below and by nothing this module did to the propeller: layer 2 now imports pd.V_CRUISE_DESIGN, which layer 1 derives as " + n(pd.VC_OVER_VH, 2) + " V_h = " + n(pr.V_CRUISE, 2) + " m/s, held on " + format(cr_design['throttle'], '.3f') + " of throttle against a maximum level speed of " + n(v_max_level, 2) + " m/s. The option list is kept because it is what closed it." if cr_design['feasible'] else "At " + n(pr.MTOW, 2) + " kg with the alternator charged the maximum is **" + n(v_max_level, 2) + " m/s**. Four ways to close it, each priced:"}

| Option | What it delivers |
|---|---|
| a) re-issue the cruise requirement at {n(V_ach, 2)} m/s | costs nothing, closes today, radius {rad(mi)} — a change to the **spec**{" — **ADOPTED**: layer 1 derived V_c to " + n(pr.V_CRUISE, 2) + " m/s, which is this speed to " + format(abs(V_ach / pr.V_CRUISE - 1), '.2%') if abs(V_ach / pr.V_CRUISE - 1) < 0.01 else ""} |
| b) cruise lower | {n(pr.V_CRUISE, 2)} m/s is available up to {n(h_max_design, 0)} m at MTOW ({h_max_design - pr.CRUISE_ALT:+,.0f} m); the survivability case for {n(pr.CRUISE_ALT, 0)} m is not this module's to overturn |
| c) take mass out | {"NOT NEEDED — the speed is held at " + n(pr.MTOW, 2) + " kg and stays held up to " + n(m_max_design, 2) + " kg (" + format(m_max_design - pr.MTOW, '+.2f') + " kg of growth)" if m_max_design >= pr.MTOW else n(pr.MTOW - m_max_design, 2) + " kg — the whole re-baseline and more"} |
| d) change the propeller | {("the " + n(g_best[0], 1) + ":1 geared " + n(g_best[2] * 1000, 0) + " mm candidate already in the trade holds " + n(pr.max_level_speed(g_best[3], pr.CRUISE_ALT, pr.MTOW), 2) + " m/s and its mission closes at " + n(pr.V_CRUISE, 2) + " m/s for radius " + rad(mi_geared) + " against " + rad(mi) + " — " + ("**not needed and not adopted**: the direct drive holds the design cruise speed itself, so the gearbox would buy " + n(pr.BELT_MASS, 2) + " kg and " + ratio_pct(mi_geared['radius_m'], mi['radius_m']) + " of the radius for a speed the aeroplane already has" if cr_design['feasible'] else "so the design cruise speed can be bought back for " + ratio_pct(mi_geared['radius_m'], mi['radius_m']) + " of the radius and " + n(pr.BELT_MASS, 2) + " kg of gearbox")) if (g_best and mi_geared and mi_geared['ok'] and mi['ok']) else "no candidate in the trade holds the design cruise speed"} |

The fifth option — more installed power — is not costed here, but note that the throttle at the design point is {cr_design['throttle']:.3f} ({1 - cr_design['throttle']:+.1%} in hand) while the service-ceiling margin is only {n(h_service - pr.CRUISE_ALT, 0)} m. {"**The radius at the design point may now be published, and it is " + rad(mi_design) + ".** This paragraph used to end 'no radius may be published at this speed, because there is not one'. There is one — and what remains open is the ceiling margin, not the speed." if cr_design['feasible'] else "**Until one of these is chosen, no radius may be published at " + n(pr.V_CRUISE, 2) + " m/s at " + n(pr.CRUISE_ALT, 0) + " m, because there is not one.**"}

**R-PROP-3 — the launch gate does not close.** Layer 1 states T/W ≥ {n(pr.TW_LAUNCH_GATE, 2)} at launch. The adopted propeller gives {n(la['T'], 1)} N at {n(pr.V_LAUNCH, 2)} m/s — **T/W {n(la['T'] / pr.W_MTOW, 3)}, a {1 - (la['T'] / pr.W_MTOW) / pr.TW_LAUNCH_GATE:.0%} shortfall** — and no configuration in the trade exceeds {n(pr.max_tw_in_trade(), 3)}. That is a genuine failure against layer 1's stated criterion and it is published as one.

It may, however, be a failure of the *gate*. T/W ≥ 0.30 is a conventional-takeoff rule; a catapult releases at 1.2 V_s with the aircraft already flying. The physical requirement is climb gradient at release: thrust {n(la['T'], 1)} N against drag {n(D_la, 1)} N gives an excess of {n(la['T'] - D_la, 1)} N, a gradient of **{n((la['T'] - D_la) / pr.W_MTOW, 3)}** ({n(math.degrees(math.asin((la['T'] - D_la) / pr.W_MTOW)), 1)}°) and {n(pr.rate_of_climb(blade, pr.V_LAUNCH, 0.0)[0], 2)} m/s of climb. **The requirement is to replace the static T/W gate with a stated climb-gradient gate** — layer 1 has since adopted exactly that as `CAT_CLIMB_GATE` = {n(pd.CAT_CLIMB_GATE, 2)} at MTOW on a 35 °C day — and to re-check it hot and high, which this module has not done.

### 8b. Findings against layers 1 and 2

Layers 1 and 2 are **not edited**; every finding is written against them with file, line and corrected number, and re-adjudicated on every run so that a regression upstream re-opens a closed one automatically.

**Closed since this module was first written.** Layer 1 has absorbed the large ones: the uncharged alternator is now `P_ACCESSORY` = {n(pd.P_ACCESSORY, 1)} W and is charged in the range integral, the propulsion match and the climb; the mis-placed partial-load BSFC is now `ENG_BSFC_PARTIAL` = {n(pd.ENG_BSFC_PARTIAL, 3)} with layer 1's own {n(pd.ENG_BSFC_CONS, 2)} kept as `ENG_BSFC_CONS`, published as a band; the flat efficiency is now `ETA_PROP` = {n(pd.ETA_PROP, 3)} with `ETA_PROP_L1` = {n(pd.ETA_PROP_L1, 2)} alongside; the electrical budget is at module scope where downstream modules can import it; and `weights()` now returns {n(pd.weights(), 2)} kg, which agrees with the long way round.

**This module had the same defect and it is recorded rather than quietly fixed.** An earlier revision of `fischer26m_prop.py` rebuilt the accessory load *locally* from the three integers layer 1 used to print, giving {n(pd.ELEC_L1_STEADY_W / pd.ALT_ETA, 1)} W of shaft power — {n(pd.P_ACCESSORY - pd.ELEC_L1_STEADY_W / pd.ALT_ETA, 1)} W light against layer 1's rebuilt budget of {n(pd.ELEC_STEADY_W, 1)} W electrical. It is imported now. A copied number does not stay right, which is the premise of the whole package.

**Still open.** The static-thrust figure of merit of 0.65 is still in `prop_match()` against a computed {n(pr.static_fm(), 3)}, which is what makes the launch gate above fail. And one more, created by the re-baseline: layer 1 imports *this module's* answers as literals (`ETA_PROP`, `ENG_BSFC_PARTIAL`, `ENG_CRUISE_LOAD_FRAC` = {n(pd.ENG_CRUISE_LOAD_FRAC, 2)}) which were computed at the {n(pd.MASS_BASELINE_L1, 2)} kg baseline and have since moved — the load fraction most of all, from {n(pd.ENG_CRUISE_LOAD_FRAC, 2)} to **{n(cr_design['load_frac'], 2)}**, which is {"still inside what the engine has, by " + format(1 - cr_design['load_frac'], '.0%') + " — a margin, not an exceedance" if cr_design['load_frac'] <= 1.0 else "more than the engine has, which is not a cruise condition"}. That sentence used to read "a load fraction above 1.00 is not a cruise condition" beside a figure below 1.00; it is generated from the comparison now. **UF-10 — `fischer26m_sd.py`'s V_CRUISE — is CLOSED**, and R-PROP-5 above says by what. Layer 2 is otherwise untouched: its loads, spar, stability and separation results depend on mass, geometry and the drag polar, none of which this module changes.

### 9. Data provenance

**CALCULATED**, by `fischer26m_prop.py`, re-runnable, pure standard library. The blade-element momentum solver, the Betz/Adkins–Liebeck blade design, the Prandtl tip and hub losses, the Glauert/Buhl high-inflow branch and the Willans-line fuel model are all written from scratch in that file and verified by {len(pr.selfcheck(verbose=False))} internal assertions, including that the solver reduces to actuator-disc momentum theory in the lightly loaded inviscid limit and never exceeds it.

Section data is NACA TR-502 (Clark-Y, full-scale tunnel) with an assumed low-Reynolds correction. Engine anchors are the manufacturer's, imported from layer 1; **the shape of the torque curve between them is assumed pending a dyno**, as is the {n(pr.FMEP_RATED_BAR, 2)} bar friction mean effective pressure and the {n(pr.ALT_ETA, 2)} alternator chain efficiency. **No propeller has been cut and no engine has been run.** Every figure above is a model output, and the three that carry the whole result are stated as requirements with acceptance numbers rather than as margins already demonstrated.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
