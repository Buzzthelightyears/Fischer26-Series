#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — WIND ALOFT: STATION HOLDING, AVAILABILITY AND THE FLEET, LAYER 3 (`wind`)
=========================================================================================

Port of the 26E's revision-8 `fischer26e_wind.py` (HANDOVER 2026-11-02, class B: the code
ports, every number re-derives from THIS package's layers). The 26E-LE holds station at
1,000 m AGL (about 850 hPa over the design field) at layer 1's cruise point. `ops` tables
the transit at 0, 5 and 10 m/s and the orbit's drift at 10 m/s, and books the station in
calm air; `rec` carries the surface wind for the canopy and nothing else. The free
atmosphere at 850 hPa is not calm. This module states the physics of holding a
ground-fixed orbit in wind, what flying faster to hold it costs in station time on the
composed aircraft, and converts a wind climatology into an availability and a fleet.

WHAT THIS IS
------------
* 1. Holding station in wind: the ground track of a constant-TAS orbit closes only
  if V > W; the bank the downwind side needs; the wind the aircraft can hold at each
  speed with a margin for gusts and tracking (W_HOLD).
* 2. What holding costs: station time against the speed the wind forces, from layer
  1's polar through `ops.p_level_w` (the composed MTOW, layer 2's trim drag), with
  the climb, the transit and the glide-down unchanged (`ops.SORTIE_CALM`).
* 3. A wind climatology at station height for the two theatres as a monthly Weibull
  distribution. **The parameters are ASSUMED PLACEHOLDERS** (the package has no
  network and no ERA5 access): `research/era5_wind_650hPa.py --level 850` is the
  script that replaces them, and R-WIND-LE-2 is the requirement to run it. Every
  figure in sections 3-5 is conditional on that table.
* 4. Availability by month: the fraction of time the station can be held at cruise
  speed, at any cleared speed, and not at all; the expected station time per sortie
  when the aircraft flies as fast as the wind demands.
* 5. The fleet: `ops`'s rotation (THREE_UP continuously on station) re-sized on the
  expected station time.
* 6. Transit in wind beyond `ops`'s 10 m/s: station time left on the 8 km transit.
* 7. The surface: the launch and recovery wind limits `ops` owns, restated as the
  other half of the availability.

WHAT THIS IS NOT
----------------
Not a forecast and not a climatology: the Weibull parameters are placeholders until
R-WIND-LE-2 replaces them, and the module says so on every line that depends on them.
Not a gust-load analysis (`sd`'s V-n is that). Not a controller study: the hold
margin is a single factor, ASSUMED, that a flight test replaces (R-WIND-LE-3). Nothing
about the RF payload (D7): the wind moves the aircraft, and whether the payload's role
survives a drifting orbit is the integrator's question (R-WIND-LE-5).

METHOD AND SOURCES
------------------
Orbit kinematics in a uniform wind (ground-fixed circle of radius R at TAS V, wind W:
ground speed V+W downwind, V-W upwind; lateral acceleration (V+W)^2/R at the downwind
point). Power from `ops.p_level_w` (layer 1's `power_required_level` at the composed
MTOW with layer 2's trim drag) at the station density. Weibull P(W > w) =
exp(-(w/c)^k), mean = c Gamma(1 + 1/k); k = 2 (Rayleigh) ASSUMED for free-atmosphere
winds. Fleet from `ops`'s rotation (cycle / interval, THREE_UP up), with the launch
interval shortened to the expected station time less the handover.

HANDOVER NOTE (what did not port). The 26E's `wind` reproduces layer 1's endurance_at;
the 26E-LE's station time is the composed aircraft's (`mass`, via `ops`), so the calm
reference here is `ops.T_STATION_H` (composed, after the calm transit). The 26E's
650 hPa placeholder means are NOT copied: the station moved to 850 hPa, so the
placeholders are re-stated for that level and labelled the same way.
"""
import math
import fischer26e_pd as pd26e             # layer 0: the frozen frame (its cruise point, for the delta)
import fischer26e_sys as sys26e           # layer 0: the station orbit's bank (ASSUMED there)
import fischer26e_ops as ops26e           # layer 0: the launch wind ceiling, the availability figure
import fischer26ele_pd as pd              # layer 1 of THIS package: the EW fit, closed
import fischer26ele_sd as sd              # layer 2 of THIS package: V_Cmax, V_D, trim drag
import fischer26ele_ops as ops            # layer 3: the composed aircraft's station, transit, rotation

G0 = pd.G0
MTOW = pd.MTOW                            # layer 1's statement (bound for the consistency tests)
MTOW_COMPOSED = ops.MTOW_COMPOSED         # the composed aircraft the station is flown at
S_PER_H = float(sys26e.S_PER_H)      # 3600, from the frozen parent (hygiene: no literal shadow)
S_PER_MIN = 60.0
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
V_CRUISE_TAS = ops.V_STATION                          # m/s TAS at the station (layer 1's cruise point, via ops)
SIGMA_ST = pd.SIGMA_ST                                # density ratio at the station
V_CMAX_TAS = sd.V_CMAX / math.sqrt(SIGMA_ST)          # m/s TAS, the rough-air ceiling (layer 2's V_Cmax, EAS -> TAS)
V_D_TAS = sd.V_D / math.sqrt(SIGMA_ST)                # m/s TAS, the dive speed (never a holding speed)
V_STALL_TAS = ops.V_S_ST                              # m/s TAS, 1 g stall at the station, composed mass (ops)
ORBIT_BANK_DEG = sys26e.ORBIT_BANK_DEG                # deg, the station orbit `sys` carries (ASSUMED in the parent)
R_ORBIT_M = V_CRUISE_TAS ** 2 / (G0 * math.tan(ORBIT_BANK_DEG * DEG))
WIND_HOLD_FRAC = 0.75       # the wind the aircraft is credited with holding, as a fraction of TAS — ASSUMED
#                              (the remaining 25% covers gusts at station height and the track controller's
#                              lag; R-WIND-LE-3 measures it)
PHI_MAX_DEG = ops.PHI_MAX_DEG                         # deg, ops's bank limit at the station speed (stall at 1.1 V_S, or structure)
BANK_HOLD_MAX_DEG = float(math.floor(PHI_MAX_DEG))    # deg, the most bank the downwind side of a ground-fixed orbit may need:
#                              the 26E used 45 deg (ASSUMED there); on this aircraft ops's stall-limited bank at the station
#                              speed is below 45, so the hold bank is DERIVED from it (the whole degree inside the limit)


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
BAND_WIDTH_M = ops.BAND_WIDTH_M                       # m, the stand-off band the orbit must fit (ops)


def v_required(w):
    """TAS the wind w forces for holding station: cruise up to W_HOLD_CRUISE, then W / WIND_HOLD_FRAC,
    and None above the V_Cmax hold limit (the station cannot be held)."""
    if w <= W_HOLD_CRUISE:
        return V_CRUISE_TAS
    v = w / WIND_HOLD_FRAC
    return v if v <= V_CMAX_TAS else None


# ───────────────────────────────────────────── 1b. the hold pattern the aircraft is BOOKED on: the racetrack (revision 6)
# Steady wind has no quiet direction: the airframe flies in the air mass, so airspeed, drag and the gust spectrum the
# gimbal pad sees are the same on every heading (turbulence is advected with the wind and met at TAS whatever the
# heading; at the station height MIL-F-8785C treats it as isotropic). What heading DOES change is the base motion
# the aircraft makes itself: a ground-fixed orbit holds a steady bank (a steady body yaw rate) and in wind its bank
# swings with ground speed every lap. The planned hold is therefore a RACETRACK: straight legs along the wind, flown
# wings-level (no commanded roll, no turn yaw on the legs), a 180 deg turn at sys's orbit bank at each end, legs
# sized by mass.pattern() to fit the stand-off band on any heading. The payload is told when a turn is in progress
# (modes); the orbit is the fallback when the footprint forces it. Legs along the wind: the drift in the turns stays
# on the pattern's own axis, the legs need no crab, and the upwind leg (ground speed V - w) is the long dwell.
PATTERN_CALM = ops.PATTERN_CALM                       # the racetrack at cruise, calm (mass's geometry at ops's speed)
LEG_CALM_M = PATTERN_CALM["leg"]                      # m, the straight leg in calm air
R_TURN_M = PATTERN_CALM["R"]                          # m, the turn radius (== R_ORBIT_M: the same turn closed on itself)
T_TURN_S = PATTERN_CALM["t_turn"]                     # s, one 180 deg turn
F_TURN_CALM = PATTERN_CALM["f_turn"]                  # fraction of the calm lap spent turning
N_TURN = ops.N_TURN                                   # load factor in the turns and on the orbit


def racetrack(v_tas, w):
    """mass.pattern at TAS v in a wind w along the legs: leg shortened by the turns' drift, upwind and downwind leg
    times, the turning fraction. fits=False when the leg closes or the upwind leg does not progress."""
    return ops.mass.pattern(v_tas, w)


# ───────────────────────────────────────────── 2. what holding costs
E_STATION_WH = ops.E_AVAIL_WH - ops.E_TRANSIT_WH      # Wh for the station after the calm transit (ops.SORTIE_CALM)
P_STATION_W = ops.P_STATION_W                         # W at the pack on station: the racetrack's lap mean at cruise, composed MTOW, trim (ops)
P_LEVEL_W = ops.P_LEVEL_W                             # W at the pack in level flight at cruise (what revision 4 booked)
T_STATION_CALM_H = E_STATION_WH / P_STATION_W         # h, reproduces ops.T_STATION_H (the composed aircraft, calm, racetrack)
T_STATION_LEVEL_CALM_H = E_STATION_WH / P_LEVEL_W     # h, the same energy in level flight (the un-booked bound)


def p_pack(v_tas, n=1.0):
    """Pack power (W) in level flight at TAS v at the station at load factor n, hotel and trim included
    (layer 1's polar through ops.p_level_w, with the lift n x W carried as a mass n x MTOW_COMPOSED)."""
    return ops.p_level_w(v_tas, m=MTOW_COMPOSED * n)


def p_racetrack_mean(v_tas, w):
    """Lap-mean pack power (W) on the racetrack at TAS v in a wind w along the legs: the legs at n = 1, the two
    turns at N_TURN, weighted by the time each takes over the ground. None if the pattern does not fit."""
    pat = racetrack(v_tas, w)
    if not pat["fits"]:
        return None
    return pat["f_leg"] * p_pack(v_tas) + pat["f_turn"] * p_pack(v_tas, pat["n"])


def t_station_racetrack(v_tas, w=0.0):
    """Station time (h) if the whole station is flown on the racetrack at TAS v in wind w; 0 if it does not fit."""
    p = p_racetrack_mean(v_tas, w)
    return 0.0 if p is None else E_STATION_WH / p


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


P_ORBIT_CALM_W = p_orbit_mean(V_CRUISE_TAS, 0.0)        # W, the fallback orbit's mean power (bank ORBIT_BANK_DEG)
T_STATION_ORBIT_CALM_H = E_STATION_WH / P_ORBIT_CALM_W   # h, the whole station on the fallback orbit (the lower bound the books do NOT carry)
P_RACETRACK_CALM_W = p_racetrack_mean(V_CRUISE_TAS, 0.0)  # W, the racetrack's lap mean: reproduces ops.P_STATION_W (selfcheck)
RACETRACK_W_CASES = (0.0, 5.0, 10.0, W_HOLD_CRUISE)
RACETRACK_TABLE = [(w, racetrack(V_CRUISE_TAS, w), p_racetrack_mean(V_CRUISE_TAS, w), t_station_racetrack(V_CRUISE_TAS, w))
                   for w in RACETRACK_W_CASES]
V_CASES = (V_CRUISE_TAS, 0.5 * (V_CRUISE_TAS + V_CMAX_TAS), V_CMAX_TAS)
HOLD_TABLE = [(v, w_hold(v), p_orbit_mean(v, w_hold(v)), t_station(v, w_hold(v))) for v in V_CASES]
T_STATION_CMAX_H = t_station(V_CMAX_TAS, W_HOLD_CMAX)


def t_station_in_wind(w):
    """Station time (h) in a steady wind w, flying the speed the wind forces on the orbit that
    holds the bank; 0 if it cannot be held."""
    v = v_required(w)
    return 0.0 if v is None else t_station(v, w)


W_CASES = (0.0, 5.0, 10.0, 12.5, 15.0, 17.5, 20.0)
WIND_TABLE = [(w, v_required(w), t_station_in_wind(w)) for w in W_CASES]


# ───────────────────────────────────────────── 3. the climatology (PLACEHOLDER)
# Monthly mean wind speed at station height, m/s. ASSUMED PLACEHOLDERS: the
# package has no network access and ERA5 was not read. The numbers are an
# engineer's prior for the 850 hPa level over the design field (the 26E's table
# was for 650 hPa and is NOT copied: a lower station is a less windy one; a
# winter maximum over eastern Europe, the Harmattan and the monsoon flow over the
# Sahel) and are to be REPLACED by the output of research/era5_wind_650hPa.py
# run with --level 850 (R-WIND-LE-2). Every result below that depends on them
# says PLACEHOLDER.
WEIBULL_K = 2.0             # shape; Rayleigh for free-atmosphere winds — ASSUMED
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
STATION_LEVEL_HPA = 850     # hPa, the pressure level nearest the station's 1,500 m MSL — the ERA5 --level to request
CLIMATOLOGY_MEAN_MS = {
    "Eastern Ukraine (48 N 37 E), 850 hPa": (9.0, 9.0, 8.5, 7.5, 6.5, 6.0, 5.5, 5.5, 6.5, 7.5, 8.5, 9.0),
    "Central Sahel (14 N 2 E), 850 hPa":    (6.0, 6.0, 6.0, 6.0, 6.5, 7.5, 8.0, 8.0, 7.5, 6.0, 6.0, 6.0),
}
CLIMATOLOGY_BASIS = "ASSUMED PLACEHOLDER (R-WIND-LE-2 replaces it from ERA5 at 850 hPa)"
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
N_INT = int(W_MAX_INT / W_STEP)
# the station time at each wind of the grid, computed ONCE (it does not depend on the month): the 26E's
# module evaluated it inside every month's integral; the same trapezium, the same numbers, 24 x fewer calls
T_IN_WIND_GRID = [t_station_in_wind(i * W_STEP) for i in range(N_INT + 1)]


def availability(mean_ms):
    """For one month: P(hold at cruise), P(hold at some cleared speed), P(no station),
    and the expected station time per sortie flying the speed the wind forces."""
    a_cruise = 1.0 - p_exceed(W_HOLD_CRUISE, mean_ms)
    a_any = 1.0 - p_exceed(W_HOLD_CMAX, mean_ms)
    # expectation by the trapezium rule on the pdf
    acc = 0.0
    for i in range(N_INT):
        w0, w1 = i * W_STEP, (i + 1) * W_STEP
        f0, f1 = pdf(w0, mean_ms) * T_IN_WIND_GRID[i], pdf(w1, mean_ms) * T_IN_WIND_GRID[i + 1]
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
T_AC_CYCLE_S = ops.T_AC_CYCLE_S                       # s, launch-ready to launch-ready (ops's adopted turnaround option)
T_STATION_OPS_S = ops.T_STATION_H * S_PER_H           # s, the calm station ops's rotation is built on
THREE_UP = pd.THREE_UP                                # aircraft continuously on station (layer 1, F.7LE)
AVAIL_AIRCRAFT = ops26e.AVAIL_AIRCRAFT                # the parent's availability figure ops uses


def fleet_for(t_station_h):
    """ops's rotation with the station shortened to t_station_h: the launch interval is the station
    less the handover over THREE_UP; the aircraft cycle shortens by the same station difference."""
    t_st = t_station_h * S_PER_H
    interval = (t_st - T_HANDOVER_S) / THREE_UP
    if interval <= 0.0:
        return dict(interval=0.0, rotation=None, fleet=None, sorties_day=None)
    cycle = T_AC_CYCLE_S - (T_STATION_OPS_S - t_st)
    rotation = cycle / interval
    return dict(interval=interval, rotation=rotation, fleet=math.ceil(rotation / AVAIL_AIRCRAFT - 1e-9),
                sorties_day=ops.H_PER_DAY * S_PER_H / interval)


FLEET_CALM = fleet_for(ops.T_STATION_H)
FLEET_CMAX = fleet_for(T_STATION_CMAX_H)                      # every sortie flown at the hold limit
FLEET_EXP = {th: fleet_for(AVAIL_ANNUAL[th]["t_exp_given_held"]) for th in THEATRES}
FLEET_WORST = {th: fleet_for(AVAIL[th][WORST_MONTH[th]]["t_exp_given_held"]) for th in THEATRES}


# ───────────────────────────────────────────── 6. transit in wind beyond ops's 10 m/s
W_TRANSIT_EXT = (0.0, 10.0, 12.5, 15.0)
TRANSIT_EXT = [(w, ops.sortie_case(w), ops.sortie_case(-w)) for w in W_TRANSIT_EXT]   # headwind out / headwind home


# ───────────────────────────────────────────── 7. the surface limits (ops)
W_LAUNCH_MAX = ops26e.W_LAUNCH_MAX                            # m/s mean, the launch ceiling (the parent's rail rule, ops uses it)
TAILWIND_MAX_DESIGN = ops.TAILWIND_MAX_DESIGN                 # m/s, the tailwind the rail accepts at the design field (ops)
V10_RECOVERY_LIMIT = ops.V10_RECOVERY_LIMIT_LE                # m/s at 10 m, the recovery limit in the required field (ops)
W_SURFACE_LIMIT = min(W_LAUNCH_MAX, V10_RECOVERY_LIMIT)
SURFACE_MEAN_MS = 4.5       # m/s, mean 10 m wind, inland, annual — ASSUMED PLACEHOLDER (R-WIND-LE-2 replaces it)
A_SURFACE = 1.0 - p_exceed(W_SURFACE_LIMIT, SURFACE_MEAN_MS)
A_COMBINED_INDEP = {th: A_SURFACE * AVAIL_ANNUAL[th]["a_any"] for th in THEATRES}      # if independent
A_COMBINED_MIN = {th: min(A_SURFACE, AVAIL_ANNUAL[th]["a_any"]) for th in THEATRES}    # if perfectly correlated


# ───────────────────────────────────────────── delta against the 26E (read live from the frozen parent)
_V26 = pd26e.V_CRUISE_DESIGN
DELTA_ROWS = [
    ("station TAS (m/s)", _V26, V_CRUISE_TAS, "the EW fit's cruise point at 1,000 m AGL (layer 1) against the 26E's at 3,200 m"),
    ("credited hold wind at cruise (m/s), same WIND_HOLD_FRAC", w_hold(_V26), W_HOLD_CRUISE, "proportional to the TAS"),
    ("station orbit radius (m) at sys's bank", _V26 ** 2 / (G0 * math.tan(ORBIT_BANK_DEG * DEG)), R_ORBIT_M, "V^2 / (g tan phi)"),
    ("station height (m AGL)", pd26e.H_AGL_DESIGN, pd.H_AGL_STATION, "a lower, less windy level: the placeholder table is re-stated for 850 hPa"),
    ("rotation held (aircraft on station)", 1, THREE_UP, "F.7LE's rotation (layer 1) against the 26E's single aircraft"),
]


# ───────────────────────────────────────────── requirements and assumptions
REQUIREMENTS = [
    ("R-WIND-LE-1", "operator", f"State the wind at station height the EW aircraft must stand in. It holds a ground-fixed "
                                f"orbit to {W_HOLD_CRUISE:.1f} m/s at cruise power and to {W_HOLD_CMAX:.1f} m/s at V_Cmax for "
                                f"{T_STATION_CMAX_H:.2f} h of station instead of {T_STATION_CALM_H:.2f} h; above that there is no "
                                "station. A requirement above the cruise figure cannot be met by a larger pack on this airframe "
                                "(the launcher ceiling, mass): it is a faster cruise point or a lower station."),
    ("R-WIND-LE-2", "programme", "Replace the PLACEHOLDER climatology (CLIMATOLOGY_MEAN_MS, SURFACE_MEAN_MS) with ERA5: run "
                                 f"research/era5_wind_650hPa.py --level {STATION_LEVEL_HPA} for each theatre's station grid point "
                                 "(monthly wind-speed distribution at the station's pressure level and at 10 m, 1991-2020), "
                                 "paste its table here and re-run; the availability, the expected station time and the "
                                 "fleet of sections 4-5 are not results until then."),
    ("R-WIND-LE-3", "flight test", f"Hold a ground-fixed orbit of {R_ORBIT_AT_HOLD:.0f} m at the station height in a measured "
                                   f"wind of {W_HOLD_CRUISE:.0f} m/s or more: track error <= 1 orbit radius, downwind bank <= "
                                   f"{BANK_HOLD_MAX_DEG:.0f} deg, mean pack power within 5% of {P_ORBIT_CALM_W:.0f} W. The test "
                                   "replaces WIND_HOLD_FRAC."),
    ("R-WIND-LE-4", "ops", "Re-size the 24 h rotation on the expected station time of the theatre's worst month (section 5), "
                           f"not on the calm-air {ops.T_STATION_H:.2f} h; the pack sets and chargers follow."),
    ("R-WIND-LE-5", "integrator", "State whether the EW role survives a drifting, opened orbit: the mast pointing and the "
                                  f"stand-off band ({BAND_WIDTH_M/1e3:.0f} km wide) are the integrator's (D7); above "
                                  f"W_HOLD_CRUISE the orbit opens to {R_ORBIT_AT_HOLD:.0f} m radius and the band use follows."),
    ("R-WIND-LE-6", "fcs/modes", f"The planned hold on station is the racetrack of section 1b, not the orbit: legs of {LEG_CALM_M:,.0f} m "
                                 f"(calm; shortened by the turns' drift in wind) aligned to the wind at station height from the EKF wind "
                                 f"estimate, wings-level on the legs, {ORBIT_BANK_DEG:.0f} deg turns of {T_TURN_S:.1f} s at each end. On a "
                                 "command to emit the aircraft does not turn 'into less turbulence' (there is none to turn into: the gust "
                                 "input is the same on every heading); it completes the turn in progress, flies the upwind leg first and "
                                 "emits on the legs. Flight test: leg heading within 10 deg of the measured wind, bank on the legs <= 3 deg "
                                 f"RMS, lap-mean pack power within 5% of {P_RACETRACK_CALM_W:.0f} W in calm air."),
    ("R-WIND-LE-7", "fcs/modes", "The orbit is flown only when the footprint forces it (the racetrack does not fit the station box the "
                                 f"operator assigns), and then OPENED to hold the downwind bank at or below {BANK_HOLD_MAX_DEG:.0f} deg "
                                 "(orbit_radius); the payload is told the pattern is an orbit so that the steady body yaw rate and the "
                                 "bank swing of stab's orbit-rate table are expected at the pad."),
]

ASSUMPTIONS = [
    (f"WIND_HOLD_FRAC {WIND_HOLD_FRAC:.2f}", "the wind credited at each TAS; the rest covers gusts and tracking; R-WIND-LE-3"),
    (f"BANK_HOLD_MAX_DEG {BANK_HOLD_MAX_DEG:.0f} = floor(ops.PHI_MAX_DEG)", "the hold bank is ops's stall-limited bank at the station speed, not the 26E's 45 deg"),
    (f"WEIBULL_K {WEIBULL_K:.0f}", "Rayleigh shape for free-atmosphere winds"),
    ("CLIMATOLOGY_MEAN_MS, SURFACE_MEAN_MS", "PLACEHOLDERS, not a climatology: R-WIND-LE-2 replaces them from ERA5 at 850 hPa"),
    ("surface and aloft winds independent / perfectly correlated", "the two bounds printed in section 7"),
    (f"station height ~ {STATION_LEVEL_HPA} hPa", f"{pd.H_AGL_STATION:,.0f} m AGL over the design field; the mountain corner is nearer 750 hPa and windier"),
    ("the trim drag held at its cruise value at every speed and load factor", "ops.p_level_w's own assumption, inherited"),
    ("the racetrack's turns are flown in the air mass at the orbit bank; its legs are ground-fixed", "mass.pattern; the controller's roll-in/out is not priced (R-WIND-LE-6 measures the lap power)"),
    ("the availability and the fleet (sections 4-5) stay on the ORBIT", "the conservative bound: the racetrack holds the same credited wind at less power"),
]


# ───────────────────────────────────────────── report
def report():
    _hdr("0. SUMMARY — what wind the mast stands in")
    _wrap(f"At cruise ({V_CRUISE_TAS:.2f} m/s TAS) the aircraft is credited with holding a ground-fixed orbit in "
          f"{W_HOLD_CRUISE:.1f} m/s of wind at station height (WIND_HOLD_FRAC {WIND_HOLD_FRAC:.2f}, ASSUMED); the "
          f"downwind side then needs {BANK_DOWNWIND_AT_HOLD:.0f} deg of bank on the {R_ORBIT_M:.0f} m orbit, so the orbit "
          f"opens to {R_ORBIT_AT_HOLD:.0f} m to stay inside {BANK_HOLD_MAX_DEG:.0f} deg. Flying faster holds more wind "
          f"and costs station: {W_HOLD_CMAX:.1f} m/s at V_Cmax ({V_CMAX_TAS:.1f} m/s TAS) for {T_STATION_CMAX_H:.2f} h "
          f"instead of {T_STATION_CALM_H:.2f} h. The books (ops, mass) carry the RACETRACK hold of section 1b at "
          f"{P_STATION_W:.0f} W lap mean ({(T_STATION_LEVEL_CALM_H - T_STATION_CALM_H)*60:.1f} min against level flight); the "
          f"fallback {ORBIT_BANK_DEG:.0f} deg orbit would cost {(T_STATION_LEVEL_CALM_H - T_STATION_ORBIT_CALM_H)*60:.1f} min. "
          f"Above {W_HOLD_CMAX:.1f} m/s there is no station. On the PLACEHOLDER climatology the station is held at "
          f"cruise {AVAIL_ANNUAL[THEATRES[0]]['a_cruise']:.0%} of the year over eastern Ukraine "
          f"({AVAIL[THEATRES[0]][WORST_MONTH[THEATRES[0]]]['a_cruise']:.0%} in {MONTHS[WORST_MONTH[THEATRES[0]]]}) and "
          f"{AVAIL_ANNUAL[THEATRES[1]]['a_cruise']:.0%} over the Sahel; it cannot be held at all "
          f"{1 - AVAIL_ANNUAL[THEATRES[0]]['a_any']:.0%} and {1 - AVAIL_ANNUAL[THEATRES[1]]['a_any']:.0%} of the time. "
          f"The expected station time when held is {AVAIL_ANNUAL[THEATRES[0]]['t_exp_given_held']:.2f} h (Ukraine) "
          f"against the calm-air {T_STATION_CALM_H:.2f} h, which takes the rotation holding {THREE_UP} aircraft up from "
          f"{FLEET_CALM['fleet']} to {FLEET_EXP[THEATRES[0]]['fleet']} aircraft "
          f"({FLEET_WORST[THEATRES[0]]['fleet']} in the worst month). None of the section 3-5 figures is a result "
          f"until R-WIND-LE-2 replaces the placeholder table.")

    _hdr("1. HOLDING A GROUND-FIXED ORBIT IN WIND")
    print(f"  station TAS: cruise {V_CRUISE_TAS:.2f}, V_Cmax {V_CMAX_TAS:.2f}, V_D {V_D_TAS:.2f} (never a holding speed), "
          f"stall {V_STALL_TAS:.2f} m/s; orbit {R_ORBIT_M:.0f} m at {ORBIT_BANK_DEG:.0f} deg (sys)")
    print(f"  the ground track closes only if V > W; credited hold W_HOLD = {WIND_HOLD_FRAC:.2f} x V (ASSUMED, R-WIND-LE-3)")
    print(f"  level flight at cruise {p_pack(V_CRUISE_TAS):.0f} W (ops, composed {MTOW_COMPOSED:.2f} kg with trim); the nominal "
          f"{ORBIT_BANK_DEG:.0f} deg orbit in calm air {P_ORBIT_CALM_W:.0f} W ({T_STATION_ORBIT_CALM_H:.2f} h: the orbit's own bank)")
    print(f"  {'TAS m/s':>10s}{'W_hold m/s':>12s}{'orbit m':>9s}{'bank downwind':>15s}{'mean pack W':>13s}{'station h':>12s}")
    for v, w, p, t in HOLD_TABLE:
        print(f"  {v:10.2f}{w:12.1f}{orbit_radius(v, w):9.0f}{bank_downwind_deg(v, w, orbit_radius(v, w)):15.1f}{p:13.0f}{t:12.2f}")
    _wrap(f"The orbit is a ground-fixed circle, so the downwind side flies at V+W over the ground and needs the bank "
          f"of that ground speed; the aircraft opens the orbit rather than exceed the bank. ops's bank limit at the "
          f"station speed is {PHI_MAX_DEG:.1f} deg (stall or structure, whichever binds), below the 26E's 45 deg: BANK_HOLD_MAX_DEG is derived from it, not assumed. "
          f"The opened orbit at the hold limit uses {2 * R_ORBIT_AT_HOLD / 1e3:.2f} km of the {BAND_WIDTH_M / 1e3:.0f} km "
          f"stand-off band before any drift (R-WIND-LE-5).")

    _hdr("1b. THE HOLD PATTERN THE BOOKS CARRY — the racetrack along the wind (mass.pattern at ops's speed)")
    _wrap(f"Legs {LEG_CALM_M:,.0f} m in calm air (the {BAND_WIDTH_M:,.0f} m band less two turn radii of {R_TURN_M:.0f} m), turns "
          f"{T_TURN_S:.1f} s at {ORBIT_BANK_DEG:.0f} deg (n {N_TURN:.3f}); calm lap {PATTERN_CALM['lap']:.0f} s, {F_TURN_CALM:.1%} turning. "
          f"Level flight {P_LEVEL_W:.0f} W, the turns {p_pack(V_CRUISE_TAS, N_TURN):.0f} W, lap mean {P_RACETRACK_CALM_W:.0f} W = ops.P_STATION_W. "
          "In wind along the legs the turns drift downwind by w x T_turn, the leg shortens to keep the footprint in the band, the "
          "upwind leg lengthens in time and the downwind leg shortens, so the turns' share of the lap FALLS and the lap-mean power "
          "does not rise with the wind (the orbit's does); the bank in the turns does not change (they are flown in the air mass), "
          "which is why the racetrack has no downwind-bank limit where the orbit has one. The hold limit is the credited W_HOLD "
          "on the upwind leg's ground speed, the same figure as the orbit's.")
    print(f"  {'wind m/s':>10s}{'leg m':>8s}{'upwind s':>10s}{'downwind s':>12s}{'turning':>9s}{'lap mean W':>12s}{'station h':>12s}{'orbit h':>10s}")
    for w, pat, p, t in RACETRACK_TABLE:
        if pat["fits"]:
            print(f"  {w:10.1f}{pat['leg']:8.0f}{pat['t_up']:10.0f}{pat['t_dn']:12.0f}{pat['f_turn']:9.1%}{p:12.0f}{t:12.2f}{t_station(V_CRUISE_TAS, w):10.2f}")
        else:
            print(f"  {w:10.1f}{'does not fit the band':>51s}{t_station(V_CRUISE_TAS, w):10.2f}")
    _wrap("Steady wind has no quiet direction: the airframe flies in the air mass, and the gust input at the pad is the same on "
          "every heading (met at TAS, isotropic at station height in MIL-F-8785C). The heading rule buys base motion, not "
          "turbulence: straight legs carry no commanded roll and no turn yaw, where the orbit carries a steady body yaw rate and, "
          "in wind, a bank swing every lap (stab's orbit-rate table). Below about 600 m the along-wind gust component is the "
          "largest and legs along the wind also keep it out of sideslip; that applies to the climb and the recovery, not the station.")

    _hdr("2. WHAT THE WIND COSTS — station time at the speed the wind forces, on the fallback ORBIT (layer 1's polar via ops)")
    print(f"  station energy {E_STATION_WH:,.0f} Wh (ops: the composed aircraft's {ops.E_AVAIL_WH:,.0f} Wh less the calm transit's "
          f"{ops.E_TRANSIT_WH:,.0f} Wh); climb and glide-down unchanged")
    print(f"  {'wind m/s':>10s}{'TAS forced':>12s}{'orbit m':>9s}{'mean pack W':>13s}{'station h':>12s}")
    for w, v, t in WIND_TABLE:
        print(f"  {w:10.1f}{(format(v, '.2f') if v else 'no station'):>12s}"
              + (f"{orbit_radius(v, w):9.0f}{p_orbit_mean(v, w):13.0f}" if v else f"{'-':>9s}{'-':>13s}") + f"{t:12.2f}")
    _wrap("The wind costs energy even below the hold limit: the downwind side of a ground-fixed circle is flown at a "
          "higher bank and load factor, and the induced drag follows. These are the ORBIT's figures, the fallback; the "
          "books carry the racetrack (section 1b), and the availability of sections 4-5 is computed on the orbit as the "
          "conservative bound (section 8).")

    _hdr("3. THE CLIMATOLOGY AT STATION HEIGHT — " + CLIMATOLOGY_BASIS)
    _wrap("Monthly mean wind speed, m/s, as a Weibull of shape " + f"{WEIBULL_K:.0f}" + ". These numbers are an "
          f"engineer's prior for {STATION_LEVEL_HPA} hPa and nothing more; research/era5_wind_650hPa.py --level "
          f"{STATION_LEVEL_HPA} prints the table in this format from ERA5 (R-WIND-LE-2). Treat every figure in "
          "sections 4 and 5 as conditional on them.")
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

    _hdr("5. THE FLEET ON THE EXPECTED STATION TIME (ops's rotation, THREE_UP up; PLACEHOLDER climatology)")
    print(f"  ops: cycle {T_AC_CYCLE_S/S_PER_H:.2f} h, handover {T_HANDOVER_S/60:.0f} min, availability {AVAIL_AIRCRAFT:.2f}, "
          f"{THREE_UP} aircraft continuously on station")
    print(f"  {'case':52s}{'station h':>11s}{'interval min':>14s}{'rotation':>10s}{'fleet':>7s}{'sorties/day':>13s}")
    rows = [(f"calm air, {ops.T_STATION_H:.2f} h (ops, after the transit)", ops.T_STATION_H, FLEET_CALM),
            (f"every sortie at V_Cmax ({W_HOLD_CMAX:.0f} m/s)", T_STATION_CMAX_H, FLEET_CMAX)]
    for th in THEATRES:
        rows.append((f"{th[:28]}: year, when held", AVAIL_ANNUAL[th]["t_exp_given_held"], FLEET_EXP[th]))
        rows.append((f"{th[:28]}: {MONTHS[WORST_MONTH[th]]}, when held", AVAIL[th][WORST_MONTH[th]]["t_exp_given_held"], FLEET_WORST[th]))
    for name, t, f in rows:
        rot = f"{f['rotation']:10.2f}" if f["rotation"] is not None else f"{'-':>10s}"
        sd_ = f"{f['sorties_day']:13.1f}" if f["sorties_day"] is not None else f"{'-':>13s}"
        print(f"  {name:52s}{t:11.2f}{f['interval']/60:14.1f}{rot}{str(f['fleet']):>7s}{sd_}")

    _hdr("6. TRANSIT IN WIND BEYOND ops's 10 m/s (ops.sortie_case on the 8 km transit)")
    print(f"  transit {ops.TRANSIT_M/1e3:.0f} km one way (layer 1), best-range speed {ops.V_BR:.2f} m/s TAS (ops)")
    print(f"  {'wind m/s':>10s}{'station h, headwind out':>26s}{'station h, headwind home':>26s}")
    for w, a, b in TRANSIT_EXT:
        ta = f"{a['t_on']:26.2f}" if a["ok"] else f"{'no transit':>26s}"
        tb = f"{b['t_on']:26.2f}" if b["ok"] else f"{'no transit':>26s}"
        print(f"  {w:10.0f}{ta}{tb}")

    _hdr("8. WHAT THE BOOKS CARRY (the revision-5 UPSTREAM FINDING, closed in revision 6)")
    _wrap(f"Until revision 5 ops and mass booked the station as level flight ({P_LEVEL_W:.0f} W here) and this section reported the "
          f"{ORBIT_BANK_DEG:.0f} deg orbit's load factor {N_TURN:.3f} as a debit the books did not carry. From revision 6 the books "
          f"carry the hold pattern: ops.P_STATION_W is the racetrack's lap mean ({P_RACETRACK_CALM_W:.0f} W, "
          f"{(T_STATION_LEVEL_CALM_H - T_STATION_CALM_H)*60:.1f} min against level flight) and mass.T_ONSTATION_COMPOSED is the "
          f"trimmed chain on the same pattern, so the composed aircraft is now {(pd.T_ONSTATION_F7LE - ops.T_STATION_COMPOSED_H)*60:.1f} min "
          f"under the {pd.T_ONSTATION_F7LE:.2f} h floor (R-mass-LE-5, NOT MET, owner-accepted). The orbit remains the fallback: flown "
          f"throughout it would cost {(T_STATION_LEVEL_CALM_H - T_STATION_ORBIT_CALM_H)*60:.1f} min ({T_STATION_ORBIT_CALM_H:.3f} h), and "
          "the availability and fleet of sections 4-5 are still computed on the orbit, the conservative bound. The string count "
          "(mass section 6) was selected on the level chain and is unchanged.")

    _hdr("7. THE SURFACE — the other half of the availability (ops)")
    print(f"  launch ceiling {W_LAUNCH_MAX:.0f} m/s mean (the parent's rail rule), tailwind at the design field {TAILWIND_MAX_DESIGN:.1f} m/s (ops); "
          f"recovery limit {V10_RECOVERY_LIMIT:.1f} m/s at 10 m (ops); binding {W_SURFACE_LIMIT:.1f} m/s")
    print(f"  surface mean {SURFACE_MEAN_MS:.1f} m/s (PLACEHOLDER) -> P(surface inside limits) {A_SURFACE:.0%}")
    for th in THEATRES:
        print(f"  {th[:28]}: combined availability {A_COMBINED_INDEP[th]:.0%} (independent) to "
              f"{A_COMBINED_MIN[th]:.0%} (perfectly correlated)")

    _hdr("DELTA AGAINST THE 26E (the parent's values read live)")
    print(f"  {'quantity':52s}{'26E':>12s}{'26E-LE':>12s}  cause")
    for q, a, b, c in DELTA_ROWS:
        print(f"  {q:52s}{a:12.2f}{b:12.2f}  {c}")
    _wrap("The parent has no `wind` module at its frozen revision (3); the 26E's revision-8 module is the source of this "
          "port and its figures are not in this package. The rows above compare the frame-level inputs only.")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(MTOW_COMPOSED == ops.MTOW_COMPOSED, "the composed mass is ops's")
    ok(abs(T_STATION_CALM_H - ops.T_STATION_H) < 1e-9, "calm station time reproduces ops's (composed, after the transit)")
    ok(abs(p_pack(V_CRUISE_TAS) - P_LEVEL_W) < 1e-9, "level flight at cruise reproduces ops.P_LEVEL_W")
    ok(abs(P_RACETRACK_CALM_W - P_STATION_W) < 1e-9, "the racetrack's lap mean reproduces ops.P_STATION_W (the booked station power)")
    ok(abs(R_TURN_M - R_ORBIT_M) < 1e-9, "the racetrack's turn is the orbit")
    ok(P_LEVEL_W < P_RACETRACK_CALM_W < P_ORBIT_CALM_W, "level < racetrack < orbit power")
    ok(T_STATION_ORBIT_CALM_H < T_STATION_CALM_H < T_STATION_LEVEL_CALM_H, "orbit < racetrack < level station time")
    ok(all(a[2] >= b[2] - 1e-9 and a[1]["f_turn"] > b[1]["f_turn"] for a, b in zip(RACETRACK_TABLE, RACETRACK_TABLE[1:])
           if a[1]["fits"] and b[1]["fits"]),
       "on the racetrack, wind along the legs never raises the lap power (the slow upwind leg shrinks the turns' share)")
    ok(all(r[3] > t_station(V_CRUISE_TAS, r[0]) for r in RACETRACK_TABLE if r[1]["fits"]), "the racetrack beats the orbit at every wind it fits")
    ok(not racetrack(V_CRUISE_TAS, V_CRUISE_TAS)["fits"], "no racetrack at wind = TAS")
    ok(V_STALL_TAS < V_CRUISE_TAS < V_CMAX_TAS < V_D_TAS, "speed ladder")
    ok(W_HOLD_CRUISE < V_CRUISE_TAS and W_HOLD_CMAX < V_CMAX_TAS, "the credited wind is below the TAS")
    ok(BANK_HOLD_MAX_DEG <= PHI_MAX_DEG < 45.0, "the hold bank sits inside ops's bank limit, which is below the 26E's 45 deg")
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
    ok(abs(T_IN_WIND_GRID[0] - T_STATION_ORBIT_CALM_H) < 1e-12, "the grid starts at the calm orbit")
    for th in THEATRES:
        for m in CLIMATOLOGY_MEAN_MS[th]:
            ok(abs(p_exceed(0.0, m) - 1.0) < 1e-12 and p_exceed(W_MAX_INT, m) < 1e-6, "Weibull limits")
            tot = sum(0.5 * (pdf(i * W_STEP, m) + pdf((i + 1) * W_STEP, m)) * W_STEP for i in range(N_INT))
            ok(abs(tot - 1.0) < 1e-3, "pdf integrates to one")
            mean = sum(0.5 * ((i * W_STEP) * pdf(i * W_STEP, m) + ((i + 1) * W_STEP) * pdf((i + 1) * W_STEP, m)) * W_STEP
                       for i in range(N_INT))
            ok(abs(mean - m) < 0.01, "Weibull mean reproduces the table")
        ok(all(0.0 <= r["a_cruise"] <= r["a_any"] <= 1.0 for r in AVAIL[th]), "availabilities ordered and bounded")
        ok(all(r["t_exp"] <= r["a_any"] * T_STATION_ORBIT_CALM_H + 1e-9 for r in AVAIL[th]), "expected station below the calm bound")
        ok(all(T_STATION_CMAX_H - 1e-9 <= r["t_exp_given_held"] <= T_STATION_ORBIT_CALM_H + 1e-9 for r in AVAIL[th]),
           "expected station when held between the V_Cmax and the calm-orbit figures")
    ok(FLEET_CALM["fleet"] == ops.N_AC_FLEET, "the calm fleet reproduces ops's")
    ok(abs(FLEET_CALM["interval"] - ops.T_INTERVAL_S) < 1e-6, "the calm launch interval reproduces ops's")
    ok(FLEET_CMAX["fleet"] >= FLEET_CALM["fleet"], "a shorter station never needs fewer aircraft")
    ok(abs(TRANSIT_EXT[0][1]["t_on"] - ops.T_STATION_H) < 1e-9, "calm transit reproduces ops's station")
    ok(all(a[1]["t_on"] >= b[1]["t_on"] for a, b in zip(TRANSIT_EXT, TRANSIT_EXT[1:]) if a[1]["ok"] and b[1]["ok"]),
       "a headwind out never adds station")
    ok(0.0 < A_SURFACE <= 1.0 and all(A_COMBINED_INDEP[th] <= A_COMBINED_MIN[th] + 1e-12 for th in THEATRES),
       "combined availability bounds ordered")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E-LE — LAYER 3 `wind`: WIND ALOFT, STATION HOLDING, AVAILABILITY, FLEET (port of the 26E's revision 8)")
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
