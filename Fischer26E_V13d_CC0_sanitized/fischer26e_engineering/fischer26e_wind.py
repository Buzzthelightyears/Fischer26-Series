#!/usr/bin/env python3
"""
Fischer 26E — WIND ALOFT: STATION HOLDING, AVAILABILITY AND THE FLEET, LAYER 3 (`wind`)
======================================================================================

Revision 8. The aircraft holds station at 3,200 m AGL (about 650 hPa over the
design field) at 20 m/s TAS. Nothing in the package says in what wind the mast
stands: `ops` 3b tables the transit at 0, 5 and 10 m/s and books the station in
calm air; `rec` carries a 15 m/s wind at station height for the canopy drift and
nothing else. The free atmosphere at 650 hPa is not calm. This module states the
physics of holding a ground-fixed orbit in wind, what flying faster to hold it
costs in station time, and converts a wind climatology into an availability and
a fleet.

WHAT THIS IS
------------
* 1. Holding station in wind: the ground-track of a constant-TAS orbit closes
  only if V > W; the bank the downwind side needs; the wind the aircraft can
  hold at each speed with a margin for gusts and tracking (W_HOLD).
* 2. What holding costs: station time against the speed the wind forces,
  from layer 1's polar (`pd.power_required_level`), with the climb and the
  glide-down unchanged.
* 3. A wind climatology at station height for the two theatres as a monthly
  Weibull distribution. **The parameters are ASSUMED PLACEHOLDERS** (the
  package has no network and no ERA5 access): `research/era5_wind_650hPa.py`
  is the script that replaces them from ERA5, and R-WIND-2 is the requirement
  to run it. Every figure in sections 3-5 is conditional on that table.
* 4. Availability by month: the fraction of time the station can be held at
  cruise speed, at any cleared speed, and not at all; the expected station
  time per sortie when the aircraft flies as fast as the wind demands.
* 5. The fleet: `ops`'s 24 h rotation re-sized on the expected station time.
* 6. Transit in wind beyond `ops`'s 10 m/s: station time left at the
  requirement radius.
* 7. The surface: the launch and recovery wind limits `ops` and `rec` own,
  restated as the other half of the availability.

WHAT THIS IS NOT
----------------
Not a forecast and not a climatology: the Weibull parameters are placeholders
until R-WIND-2 replaces them, and the module says so on every line that depends
on them. Not a gust-load analysis (`sd`'s V-n is that). Not a controller study:
the hold margin is a single factor, ASSUMED, that a flight test replaces
(R-WIND-3).

METHOD AND SOURCES
------------------
Orbit kinematics in a uniform wind (ground-fixed circle of radius R at TAS V,
wind W: ground speed V+W downwind, V-W upwind; lateral acceleration (V+W)^2/R
at the downwind point). Power from `pd.power_required_level` at the station
density. Weibull P(W > w) = exp(-(w/c)^k), mean = c Gamma(1 + 1/k); k = 2
(Rayleigh) ASSUMED for free-atmosphere winds. Fleet from `ops`'s rotation
(T_AC_CYCLE_S / T_INTERVAL_S), with the launch interval shortened to the
expected station time less the handover.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_ops as ops
import fischer26e_rec as rec

G0 = pd.G0
MTOW = pd.MTOW
S_PER_H = 3600.0
LISTING_W = 92
DEG = math.pi / 180.0


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


def _wrap(text, indent="  ", width=LISTING_W):
    words, line, out = text.split(), indent, []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line.rstrip())
            line = indent + w + " "
        else:
            line += w + " "
    out.append(line.rstrip())
    print("\n".join(out))


# ───────────────────────────────────────────── 1. holding station in wind
V_CRUISE_TAS = pd.V_CRUISE_DESIGN                    # m/s TAS at the station (layer 1)
SIGMA_CR = pd.SIGMA_CR                               # density ratio at the station
V_CMAX_TAS = sd.V_CMAX / math.sqrt(SIGMA_CR)         # m/s TAS, the rough-air ceiling (layer 2's V_Cmax, EAS -> TAS)
V_D_TAS = sd.V_D / math.sqrt(SIGMA_CR)               # m/s TAS, the dive speed (never a holding speed)
V_STALL_TAS = pd.stall_speed(MTOW, pd.RHO_CR)
ORBIT_BANK_DEG = sysm.ORBIT_BANK_DEG                 # deg, the station orbit (ASSUMED in sys)
R_ORBIT_M = V_CRUISE_TAS ** 2 / (G0 * math.tan(ORBIT_BANK_DEG * DEG))
WIND_HOLD_FRAC = 0.75       # the wind the aircraft is credited with holding, as a fraction of TAS — ASSUMED
#                              (the remaining 25% covers gusts at station height and the track controller's
#                              lag; R-WIND-3 measures it)
BANK_HOLD_MAX_DEG = 45.0    # deg, the most bank the downwind side of a ground-fixed orbit may need — ASSUMED
#                              (at cruise CL 0.80 a 45 deg bank is n 1.41, inside the 1.3 Vs stall margin squared 1.69)


def w_hold(v_tas):
    """Wind (m/s) the aircraft is credited with holding a ground-fixed orbit in at TAS v."""
    return WIND_HOLD_FRAC * v_tas


def bank_downwind_deg(v_tas, w, r=R_ORBIT_M):
    """Bank (deg) the downwind point of a ground-fixed circle of radius r needs at TAS v in wind w."""
    return math.degrees(math.atan((v_tas + w) ** 2 / (G0 * r)))


def r_orbit_for_bank(v_tas, w, bank_deg=BANK_HOLD_MAX_DEG):
    """Smallest ground-fixed orbit radius (m) that keeps the downwind bank at or below bank_deg."""
    return (v_tas + w) ** 2 / (G0 * math.tan(bank_deg * DEG))


W_HOLD_CRUISE = w_hold(V_CRUISE_TAS)
W_HOLD_CMAX = w_hold(V_CMAX_TAS)
BANK_DOWNWIND_AT_HOLD = bank_downwind_deg(V_CRUISE_TAS, W_HOLD_CRUISE)
R_ORBIT_AT_HOLD = r_orbit_for_bank(V_CRUISE_TAS, W_HOLD_CRUISE)


def v_required(w):
    """TAS the wind w forces for holding station: cruise up to W_HOLD_CRUISE, then W / WIND_HOLD_FRAC,
    and None above the V_Cmax hold limit (the station cannot be held)."""
    if w <= W_HOLD_CRUISE:
        return V_CRUISE_TAS
    v = w / WIND_HOLD_FRAC
    return v if v <= V_CMAX_TAS else None


# ───────────────────────────────────────────── 2. what holding costs
E_STATION_WH = ops.E_STATION_AVAIL_WH                # Wh for the station after climb and glide-down (ops, pd's construction)
P_STATION_W = pd.MISSION["P"]                        # W at the pack on station at cruise (layer 1)
T_STATION_CALM_H = E_STATION_WH / P_STATION_W        # h, reproduces layer 1's on-station figure


def p_pack(v_tas, n=1.0):
    """Pack power (W) in level flight at TAS v at the station at load factor n, hotel included
    (layer 1's polar, with the lift n x W carried as a mass n x MTOW)."""
    return pd.power_required_level(MTOW * n, v_tas, pd.RHO_CR, pd.MU_CR)[0]


N_ORBIT_PTS = 72            # azimuth points around the orbit for the mean power


def orbit_radius(v_tas, w):
    """The orbit flown: the nominal R_ORBIT_M unless the downwind bank would exceed BANK_HOLD_MAX_DEG,
    in which case the orbit opens to the radius that holds that bank."""
    return max(R_ORBIT_M, r_orbit_for_bank(v_tas, w))


def p_orbit_mean(v_tas, w, r=None):
    """Orbit-averaged pack power (W) on a ground-fixed circle in wind w at TAS v: at azimuth theta the
    ground speed is about v + w cos(theta), the lateral acceleration (v + w cos theta)^2 / r, the load
    factor sqrt(1 + (a/g)^2), and the induced drag follows the load factor through the polar. The
    average is by time (weighted by the ground-track time at each azimuth, dt = r dtheta / ground speed)."""
    r = orbit_radius(v_tas, w) if r is None else r
    num = den = 0.0
    for i in range(N_ORBIT_PTS):
        th = 2.0 * math.pi * (i + 0.5) / N_ORBIT_PTS
        gs = max(1e-6, v_tas + w * math.cos(th))
        a = gs * gs / r
        n = math.sqrt(1.0 + (a / G0) ** 2)
        dt = r * (2.0 * math.pi / N_ORBIT_PTS) / gs
        num += p_pack(v_tas, n) * dt
        den += dt
    return num / den


def t_station(v_tas, w=0.0):
    """Station time (h) if the whole station is flown at TAS v on a ground-fixed orbit in wind w."""
    return E_STATION_WH / p_orbit_mean(v_tas, w)


P_ORBIT_CALM_W = p_orbit_mean(V_CRUISE_TAS, 0.0)       # W, the nominal orbit's mean power (bank 20 deg)
T_STATION_ORBIT_CALM_H = E_STATION_WH / P_ORBIT_CALM_W  # h, what the orbit's own bank costs against level flight
V_CASES = (V_CRUISE_TAS, 22.0, 24.0, V_CMAX_TAS)
HOLD_TABLE = [(v, w_hold(v), p_orbit_mean(v, w_hold(v)), t_station(v, w_hold(v))) for v in V_CASES]
T_STATION_CMAX_H = t_station(V_CMAX_TAS, W_HOLD_CMAX)


def t_station_in_wind(w):
    """Station time (h) in a steady wind w, flying the speed the wind forces on the orbit that
    holds the bank; 0 if it cannot be held."""
    v = v_required(w)
    return 0.0 if v is None else t_station(v, w)


W_CASES = (0.0, 5.0, 10.0, 15.0, 17.5, 20.0, 25.0)
WIND_TABLE = [(w, v_required(w), t_station_in_wind(w)) for w in W_CASES]


# ───────────────────────────────────────────── 3. the climatology (PLACEHOLDER)
# Monthly mean wind speed at station height, m/s. ASSUMED PLACEHOLDERS: the
# package has no network access and ERA5 was not read. The numbers are an
# engineer's prior for the 650 hPa level (a winter maximum over eastern
# Europe; the African Easterly Jet in the boreal summer over the Sahel) and
# are to be REPLACED by the output of research/era5_wind_650hPa.py (R-WIND-2).
# Every result below that depends on them says PLACEHOLDER.
WEIBULL_K = 2.0             # shape; Rayleigh for free-atmosphere winds — ASSUMED
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
CLIMATOLOGY_MEAN_MS = {
    "Eastern Ukraine (48 N 37 E), 650 hPa": (12.0, 12.0, 11.0, 10.0, 9.0, 8.0, 7.5, 7.5, 9.0, 10.0, 11.0, 12.0),
    "Central Sahel (14 N 2 E), 650 hPa":    (7.0, 7.0, 7.0, 7.0, 8.0, 10.0, 11.0, 11.0, 10.0, 8.0, 7.0, 7.0),
}
CLIMATOLOGY_BASIS = "ASSUMED PLACEHOLDER (R-WIND-2 replaces it from ERA5)"
THEATRES = tuple(CLIMATOLOGY_MEAN_MS)
GAMMA_1_1K = math.gamma(1.0 + 1.0 / WEIBULL_K)       # mean = c x Gamma(1 + 1/k)


def weibull_c(mean_ms):
    return mean_ms / GAMMA_1_1K


def p_exceed(w, mean_ms, k=WEIBULL_K):
    """P(W > w) for a Weibull with the given mean."""
    return math.exp(-((w / weibull_c(mean_ms)) ** k))


def pdf(w, mean_ms, k=WEIBULL_K):
    c = weibull_c(mean_ms)
    return (k / c) * (w / c) ** (k - 1) * math.exp(-((w / c) ** k))


# ───────────────────────────────────────────── 4. availability by month
W_STEP = 0.1                # m/s, integration step for the expectation
W_MAX_INT = 60.0            # m/s, upper limit of the integration


def availability(mean_ms):
    """For one month: P(hold at cruise), P(hold at some cleared speed), P(no station),
    and the expected station time per sortie flying the speed the wind forces."""
    a_cruise = 1.0 - p_exceed(W_HOLD_CRUISE, mean_ms)
    a_any = 1.0 - p_exceed(W_HOLD_CMAX, mean_ms)
    # expectation by the trapezium rule on the pdf
    n = int(W_MAX_INT / W_STEP)
    acc = 0.0
    for i in range(n):
        w0, w1 = i * W_STEP, (i + 1) * W_STEP
        f0, f1 = pdf(w0, mean_ms) * t_station_in_wind(w0), pdf(w1, mean_ms) * t_station_in_wind(w1)
        acc += 0.5 * (f0 + f1) * W_STEP
    return dict(a_cruise=a_cruise, a_any=a_any, a_none=1.0 - a_any, t_exp=acc,
                t_exp_given_held=acc / a_any if a_any > 0 else 0.0)


AVAIL = {th: [availability(m) for m in CLIMATOLOGY_MEAN_MS[th]] for th in THEATRES}
AVAIL_ANNUAL = {th: dict(a_cruise=sum(r["a_cruise"] for r in AVAIL[th]) / 12.0,
                         a_any=sum(r["a_any"] for r in AVAIL[th]) / 12.0,
                         t_exp=sum(r["t_exp"] for r in AVAIL[th]) / 12.0,
                         t_exp_given_held=sum(r["t_exp_given_held"] for r in AVAIL[th]) / 12.0)
                for th in THEATRES}
WORST_MONTH = {th: min(range(12), key=lambda i: AVAIL[th][i]["a_any"]) for th in THEATRES}
BEST_MONTH = {th: max(range(12), key=lambda i: AVAIL[th][i]["a_any"]) for th in THEATRES}


# ───────────────────────────────────────────── 5. the fleet on the expected station time
T_HANDOVER_S = ops.T_HANDOVER_S
T_AC_CYCLE_S = ops.T_AC_CYCLE_S                       # s, launch-ready to launch-ready (ops, calm, 1.5 h station)
T_STATION_REQ_S = pd.T_ONSTATION_REQ * S_PER_H


def fleet_for(t_station_h):
    """ops's rotation with the station shortened to t_station_h: the launch interval
    is the station less the handover; the aircraft cycle shortens by the same amount."""
    t_st = t_station_h * S_PER_H
    interval = t_st - T_HANDOVER_S
    if interval <= 0.0:
        return dict(interval=0.0, rotation=float("inf"), fleet=None, sorties_day=float("inf"))
    cycle = T_AC_CYCLE_S - (T_STATION_REQ_S - t_st)
    rotation = cycle / interval
    return dict(interval=interval, rotation=rotation, fleet=math.ceil(rotation / ops.AVAIL_AIRCRAFT),
                sorties_day=ops.H_PER_DAY * S_PER_H / interval)


FLEET_CALM = fleet_for(pd.T_ONSTATION_REQ)
FLEET_CMAX = fleet_for(T_STATION_CMAX_H)                      # every sortie flown at the hold limit
FLEET_EXP = {th: fleet_for(AVAIL_ANNUAL[th]["t_exp_given_held"]) for th in THEATRES}
FLEET_WORST = {th: fleet_for(AVAIL[th][WORST_MONTH[th]]["t_exp_given_held"]) for th in THEATRES}


# ───────────────────────────────────────────── 6. transit beyond ops's 10 m/s
W_TRANSIT_EXT = (0.0, 10.0, 15.0, 20.0)
R_REQ_M = ops.R_REQ_STATION                                   # m, the out-and-back that still holds the requirement, calm
TRANSIT_EXT = [(w, ops.station_after_transit(R_REQ_M, w)) for w in W_TRANSIT_EXT]
R_ZERO_W = {w: ops.radius_for_station(0.0, w) for w in W_TRANSIT_EXT}


# ───────────────────────────────────────────── 7. the surface limits (ops, rec)
W_LAUNCH_MAX = ops.W_LAUNCH_MAX                               # m/s mean, the launch ceiling (ops, trained rail)
V10_RECOVERY_LIMIT = ops.V10_RECOVERY_LIMIT                   # m/s, the recovery limit in the required field (ops)
W_SURFACE_LIMIT = min(W_LAUNCH_MAX, V10_RECOVERY_LIMIT)
SURFACE_MEAN_MS = 4.5       # m/s, mean 10 m wind, inland, annual — ASSUMED PLACEHOLDER (R-WIND-2 replaces it)
A_SURFACE = 1.0 - p_exceed(W_SURFACE_LIMIT, SURFACE_MEAN_MS)
A_COMBINED_INDEP = {th: A_SURFACE * AVAIL_ANNUAL[th]["a_any"] for th in THEATRES}      # if independent
A_COMBINED_MIN = {th: min(A_SURFACE, AVAIL_ANNUAL[th]["a_any"]) for th in THEATRES}    # if perfectly correlated


# ───────────────────────────────────────────── requirements and assumptions
REQUIREMENTS = [
    ("R-WIND-1", "operator", f"State the wind at station height the mast must stand in. The aircraft holds a "
                             f"ground-fixed orbit to {W_HOLD_CRUISE:.1f} m/s at cruise power and to {W_HOLD_CMAX:.1f} m/s "
                             f"at V_Cmax for {T_STATION_CMAX_H:.2f} h of station instead of {T_STATION_CALM_H:.2f} h; "
                             "above that there is no station. A requirement above the cruise figure re-sizes the "
                             "aircraft (a faster cruise or a larger pack)."),
    ("R-WIND-2", "programme", "Replace the PLACEHOLDER climatology (CLIMATOLOGY_MEAN_MS, SURFACE_MEAN_MS) with ERA5: "
                              "run research/era5_wind_650hPa.py for each theatre's station grid point (monthly "
                              "wind-speed distribution at the station's pressure level and at 10 m, 1991-2020), "
                              "paste its table here and re-run; the availability, the expected station time and the "
                              "fleet of sections 4-5 are not results until then."),
    ("R-WIND-3", "flight test", f"Hold a ground-fixed orbit of {R_ORBIT_AT_HOLD:.0f} m at the station height in a "
                                f"measured wind of {W_HOLD_CRUISE:.0f} m/s or more: track error <= 1 orbit radius, "
                                f"downwind bank <= {BANK_HOLD_MAX_DEG:.0f} deg, mean pack power within 5% of "
                                f"{P_STATION_W:.0f} W. The test replaces WIND_HOLD_FRAC."),
    ("R-WIND-4", "ops", "Re-size the 24 h rotation on the expected station time of the theatre's worst month "
                        "(section 5), not on the calm-air 1.5 h; the pack count and chargers follow."),
    ("R-WIND-5", "isr/relay", "State which roles survive a drifting orbit: the relay needs only to be in the area, "
                              "mapping needs the ground track; above W_HOLD_CRUISE the mapping product is flown at "
                              "V_Cmax's station time or not at all."),
]

ASSUMPTIONS = [
    (f"WIND_HOLD_FRAC {WIND_HOLD_FRAC:.2f}", "the wind credited at each TAS; the rest covers gusts and tracking; R-WIND-3"),
    (f"BANK_HOLD_MAX_DEG {BANK_HOLD_MAX_DEG:.0f}", "the most bank the downwind side of a ground-fixed orbit may need"),
    (f"WEIBULL_K {WEIBULL_K:.0f}", "Rayleigh shape for free-atmosphere winds"),
    ("CLIMATOLOGY_MEAN_MS, SURFACE_MEAN_MS", "PLACEHOLDERS, not a climatology: R-WIND-2 replaces them from ERA5"),
    ("surface and aloft winds independent / perfectly correlated", "the two bounds printed in section 7"),
    ("station height ~ 650 hPa", "3,200 m AGL over the design field; the mountain corner is nearer 570 hPa and windier"),
]


# ───────────────────────────────────────────── report
def report():
    _hdr("0. SUMMARY — what wind the mast stands in")
    _wrap(f"At cruise ({V_CRUISE_TAS:.2f} m/s TAS) the aircraft is credited with holding a ground-fixed orbit in "
          f"{W_HOLD_CRUISE:.1f} m/s of wind at station height (WIND_HOLD_FRAC {WIND_HOLD_FRAC:.2f}, ASSUMED); the "
          f"downwind side then needs {BANK_DOWNWIND_AT_HOLD:.0f} deg of bank on the {R_ORBIT_M:.0f} m orbit, so the orbit "
          f"opens to {R_ORBIT_AT_HOLD:.0f} m to stay inside {BANK_HOLD_MAX_DEG:.0f} deg. Flying faster holds more wind "
          f"and costs station: {W_HOLD_CMAX:.1f} m/s at V_Cmax ({V_CMAX_TAS:.1f} m/s TAS) for {T_STATION_CMAX_H:.2f} h "
          f"instead of {T_STATION_CALM_H:.2f} h (the {ORBIT_BANK_DEG:.0f} deg orbit itself costs "
          f"{(T_STATION_CALM_H - T_STATION_ORBIT_CALM_H)*60:.1f} min against layer 1's level-flight books). Above {W_HOLD_CMAX:.1f} m/s there is no station. On the PLACEHOLDER "
          f"climatology the station is held at cruise {AVAIL_ANNUAL[THEATRES[0]]['a_cruise']:.0%} of the year over "
          f"eastern Ukraine ({AVAIL[THEATRES[0]][WORST_MONTH[THEATRES[0]]]['a_cruise']:.0%} in "
          f"{MONTHS[WORST_MONTH[THEATRES[0]]]}) and {AVAIL_ANNUAL[THEATRES[1]]['a_cruise']:.0%} over the Sahel; it cannot "
          f"be held at all {1 - AVAIL_ANNUAL[THEATRES[0]]['a_any']:.0%} and {1 - AVAIL_ANNUAL[THEATRES[1]]['a_any']:.0%} "
          f"of the time. The expected station time when held is {AVAIL_ANNUAL[THEATRES[0]]['t_exp_given_held']:.2f} h "
          f"(Ukraine) against the calm-air {T_STATION_CALM_H:.2f} h, which takes the 24 h rotation from "
          f"{FLEET_CALM['fleet']} to {FLEET_EXP[THEATRES[0]]['fleet']} aircraft per station "
          f"({FLEET_WORST[THEATRES[0]]['fleet']} in the worst month). None of the section 3-5 figures is a result "
          f"until R-WIND-2 replaces the placeholder table.")

    _hdr("1. HOLDING A GROUND-FIXED ORBIT IN WIND")
    print(f"  station TAS: cruise {V_CRUISE_TAS:.2f}, V_Cmax {V_CMAX_TAS:.2f}, V_D {V_D_TAS:.2f} (never a holding speed), "
          f"stall {V_STALL_TAS:.2f} m/s; orbit {R_ORBIT_M:.0f} m at {ORBIT_BANK_DEG:.0f} deg (sys)")
    print(f"  the ground track closes only if V > W; credited hold W_HOLD = {WIND_HOLD_FRAC:.2f} x V (ASSUMED, R-WIND-3)")
    print(f"  level flight at cruise {p_pack(V_CRUISE_TAS):.0f} W; the nominal {ORBIT_BANK_DEG:.0f} deg orbit in calm air "
          f"{P_ORBIT_CALM_W:.0f} W ({T_STATION_ORBIT_CALM_H:.2f} h: the orbit's own bank, which layer 1 books as level flight)")
    print(f"  {'TAS m/s':>10s}{'W_hold m/s':>12s}{'orbit m':>9s}{'bank downwind':>15s}{'mean pack W':>13s}{'station h':>12s}")
    for v, w, p, t in HOLD_TABLE:
        print(f"  {v:10.2f}{w:12.1f}{orbit_radius(v, w):9.0f}{bank_downwind_deg(v, w, orbit_radius(v, w)):15.1f}{p:13.0f}{t:12.2f}")
    _wrap("The orbit is a ground-fixed circle, so the downwind side flies at V+W over the ground and needs the "
          "bank of that ground speed; the aircraft opens the orbit rather than exceed the bank. The relay does "
          "not care where in the orbit it is; the mapping does (R-WIND-5).")

    _hdr("2. WHAT THE WIND COSTS — station time at the speed the wind forces (layer 1's polar)")
    print(f"  station energy {E_STATION_WH:,.0f} Wh (ops, pd's construction); climb and glide-down unchanged")
    print(f"  {'wind m/s':>10s}{'TAS forced':>12s}{'orbit m':>9s}{'mean pack W':>13s}{'station h':>12s}")
    for w, v, t in WIND_TABLE:
        print(f"  {w:10.1f}{(format(v, '.2f') if v else 'no station'):>12s}"
              + (f"{orbit_radius(v, w):9.0f}{p_orbit_mean(v, w):13.0f}" if v else f"{'-':>9s}{'-':>13s}") + f"{t:12.2f}")
    _wrap("The wind costs energy even below the hold limit: the downwind side of a ground-fixed circle is flown "
          "at a higher bank and load factor, and the induced drag follows. Layer 1 books the station as level "
          "flight; the orbit's own bank is a small debit the books do not carry (UPSTREAM FINDING, section 8).")

    _hdr("3. THE CLIMATOLOGY AT STATION HEIGHT — " + CLIMATOLOGY_BASIS)
    _wrap("Monthly mean wind speed, m/s, as a Weibull of shape " + f"{WEIBULL_K:.0f}" + ". These numbers are an "
          "engineer's prior and nothing more; research/era5_wind_650hPa.py prints the table in this format "
          "from ERA5 (R-WIND-2). Treat every figure in sections 4 and 5 as conditional on them.")
    print(f"  {'theatre':42s}" + "".join(f"{m:>5s}" for m in MONTHS))
    for th in THEATRES:
        print(f"  {th:42s}" + "".join(f"{m:5.1f}" for m in CLIMATOLOGY_MEAN_MS[th]))

    _hdr("4. AVAILABILITY BY MONTH (PLACEHOLDER climatology)")
    for th in THEATRES:
        print(f"  {th}")
        print(f"  {'':8s}{'P(hold at cruise)':>20s}{'P(hold at any V)':>18s}{'P(no station)':>15s}{'E[t_st] h':>12s}{'E[t_st | held] h':>18s}")
        for i, m in enumerate(MONTHS):
            r = AVAIL[th][i]
            print(f"  {m:8s}{r['a_cruise']:20.0%}{r['a_any']:18.0%}{r['a_none']:15.0%}{r['t_exp']:12.2f}{r['t_exp_given_held']:18.2f}")
        a = AVAIL_ANNUAL[th]
        print(f"  {'year':8s}{a['a_cruise']:20.0%}{a['a_any']:18.0%}{1 - a['a_any']:15.0%}{a['t_exp']:12.2f}{a['t_exp_given_held']:18.2f}")
        print()

    _hdr("5. THE FLEET ON THE EXPECTED STATION TIME (ops's rotation; PLACEHOLDER climatology)")
    print(f"  ops: cycle {T_AC_CYCLE_S/S_PER_H:.2f} h, handover {T_HANDOVER_S/60:.0f} min, availability {ops.AVAIL_AIRCRAFT:.2f}")
    print(f"  {'case':52s}{'station h':>11s}{'interval min':>14s}{'rotation':>10s}{'fleet':>7s}{'sorties/day':>13s}")
    rows = [("calm air, 1.5 h (ops)", pd.T_ONSTATION_REQ, FLEET_CALM),
            (f"every sortie at V_Cmax ({W_HOLD_CMAX:.0f} m/s)", T_STATION_CMAX_H, FLEET_CMAX)]
    for th in THEATRES:
        rows.append((f"{th[:28]}: year, when held", AVAIL_ANNUAL[th]["t_exp_given_held"], FLEET_EXP[th]))
        rows.append((f"{th[:28]}: {MONTHS[WORST_MONTH[th]]}, when held", AVAIL[th][WORST_MONTH[th]]["t_exp_given_held"], FLEET_WORST[th]))
    for name, t, f in rows:
        print(f"  {name:52s}{t:11.2f}{f['interval']/60:14.1f}{f['rotation']:10.2f}{str(f['fleet']):>7s}{f['sorties_day']:13.1f}")

    _hdr("6. TRANSIT IN WIND BEYOND ops's 10 m/s (ops.station_after_transit at the requirement radius)")
    print(f"  requirement radius in calm air {R_REQ_M/1e3:.1f} km (ops)")
    print(f"  {'wind m/s':>10s}{'station h left':>16s}{'zero-station radius km':>24s}")
    for w, t in TRANSIT_EXT:
        print(f"  {w:10.0f}{t:16.2f}{R_ZERO_W[w]/1e3:24.1f}")

    _hdr("8. UPSTREAM FINDING")
    _wrap(f"fischer26e_pd: the station is booked as level flight at {p_pack(V_CRUISE_TAS):.0f} W. The {ORBIT_BANK_DEG:.0f} deg "
          f"orbit `sys`/`isr`/`ops` fly carries the load factor {1/math.cos(ORBIT_BANK_DEG*DEG):.3f} on the induced drag: "
          f"{P_ORBIT_CALM_W:.0f} W, {T_STATION_ORBIT_CALM_H:.3f} h against {T_STATION_CALM_H:.3f} h "
          f"({(T_STATION_CALM_H - T_STATION_ORBIT_CALM_H)*60:.1f} min, inside the 5% design margin of "
          f"{(pd.T_ONSTATION_DESIGN - pd.T_ONSTATION_REQ)*60:.1f} min). pd.mission_energy should carry the orbit's "
          "load factor, or the margin should name it. Not edited here.")

    _hdr("7. THE SURFACE — the other half of the availability (ops, rec)")
    print(f"  launch ceiling {W_LAUNCH_MAX:.0f} m/s mean (ops, rail trained into wind); recovery limit "
          f"{V10_RECOVERY_LIMIT:.1f} m/s (ops/rec); binding {W_SURFACE_LIMIT:.1f} m/s")
    print(f"  surface mean {SURFACE_MEAN_MS:.1f} m/s (PLACEHOLDER) -> P(surface inside limits) {A_SURFACE:.0%}")
    for th in THEATRES:
        print(f"  {th[:28]}: combined availability {A_COMBINED_INDEP[th]:.0%} (independent) to "
              f"{A_COMBINED_MIN[th]:.0%} (perfectly correlated)")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(abs(T_STATION_CALM_H - pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]) < 0.02, "calm station time reproduces layer 1's")
    ok(V_STALL_TAS < V_CRUISE_TAS < V_CMAX_TAS < V_D_TAS, "speed ladder")
    ok(W_HOLD_CRUISE < V_CRUISE_TAS and W_HOLD_CMAX < V_CMAX_TAS, "the credited wind is below the TAS")
    ok(all(a[3] > b[3] for a, b in zip(HOLD_TABLE, HOLD_TABLE[1:])), "station time falls with speed")
    ok(abs(p_orbit_mean(V_CRUISE_TAS, 0.0) - p_pack(V_CRUISE_TAS, 1.0 / math.cos(ORBIT_BANK_DEG * DEG))) < 1.0,
       "calm orbit: the mean power is level flight at the orbit's load factor")
    ok(p_orbit_mean(V_CRUISE_TAS, W_HOLD_CRUISE, R_ORBIT_M) > P_ORBIT_CALM_W, "on the same orbit, wind costs power")
    ok(all(p_orbit_mean(V_CRUISE_TAS, a, R_ORBIT_M) <= p_orbit_mean(V_CRUISE_TAS, b, R_ORBIT_M) + 1e-9
           for a, b in zip(W_CASES, W_CASES[1:]) if b <= W_HOLD_CRUISE), "on the same orbit, power never falls with wind")
    ok(orbit_radius(V_CRUISE_TAS, W_HOLD_CRUISE) > R_ORBIT_M, "the hold-limit orbit opens")
    ok(v_required(0.0) == V_CRUISE_TAS and v_required(W_HOLD_CMAX + 1.0) is None, "v_required limits")
    ok(abs(bank_downwind_deg(V_CRUISE_TAS, 0.0) - ORBIT_BANK_DEG) < 1e-9, "no wind: the downwind bank is the orbit bank")
    ok(abs(r_orbit_for_bank(V_CRUISE_TAS, 0.0, ORBIT_BANK_DEG) - R_ORBIT_M) < 1e-9, "orbit radius inverts")
    for th in THEATRES:
        for m in CLIMATOLOGY_MEAN_MS[th]:
            ok(abs(p_exceed(0.0, m) - 1.0) < 1e-12 and p_exceed(W_MAX_INT, m) < 1e-6, "Weibull limits")
            # the pdf integrates to one
            n_i = int(W_MAX_INT / W_STEP)
            tot = sum(0.5 * (pdf(i * W_STEP, m) + pdf((i + 1) * W_STEP, m)) * W_STEP for i in range(n_i))
            ok(abs(tot - 1.0) < 1e-3, "pdf integrates to one")
            # the Weibull mean reproduces the stated mean
            mean = sum(0.5 * ((i * W_STEP) * pdf(i * W_STEP, m) + ((i + 1) * W_STEP) * pdf((i + 1) * W_STEP, m)) * W_STEP
                       for i in range(n_i))
            ok(abs(mean - m) < 0.01, "Weibull mean reproduces the table")
        ok(all(0.0 <= r["a_cruise"] <= r["a_any"] <= 1.0 for r in AVAIL[th]), "availabilities ordered and bounded")
        ok(all(r["t_exp"] <= r["a_any"] * T_STATION_ORBIT_CALM_H + 1e-9 for r in AVAIL[th]), "expected station below the calm bound")
        ok(all(T_STATION_CMAX_H - 1e-9 <= r["t_exp_given_held"] <= T_STATION_ORBIT_CALM_H + 1e-9 for r in AVAIL[th]),
           "expected station when held between the V_Cmax and the calm-orbit figures")
    ok(FLEET_CALM["fleet"] == ops.N_AC_FLEET, "the calm fleet reproduces ops's")
    ok(FLEET_CMAX["fleet"] >= FLEET_CALM["fleet"], "a shorter station never needs fewer aircraft")
    ok(TRANSIT_EXT[0][1] >= pd.T_ONSTATION_REQ - 1e-6, "calm transit at the requirement radius holds the requirement")
    ok(all(a[1] >= b[1] for a, b in zip(TRANSIT_EXT, TRANSIT_EXT[1:])), "wind never adds station after a transit")
    ok(0.0 < A_SURFACE <= 1.0 and all(A_COMBINED_INDEP[th] <= A_COMBINED_MIN[th] + 1e-12 for th in THEATRES),
       "combined availability bounds ordered")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `wind`: WIND ALOFT, STATION HOLDING, AVAILABILITY, FLEET (revision 8)")
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        _wrap(f"{t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
