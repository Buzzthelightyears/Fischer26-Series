#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — OPERATIONS (layer 3, module `ops`): the 26E's launcher, stand-off geometry,
three-up rotation, charging, recovery field and ground hazards, at the EW mass and station
===========================================================================================

Layer 3, wave 1. The parent is `fischer26e_ops.py` (frozen): the pneumatic launcher, the
launch envelope, the recovery field and its wind limit, the sortie/charging/fleet/fuel
model, the transit model and the ground-crew hazards of the 26E. This file calls them at the
26E-LE's mass (the composed MTOW, mass.MTOW_COMPOSED: launcher, sortie and recovery), pack (the composed pack of fischer26ele_mass: the 12S18P
main module plus mass.STRINGS_COMPOSED forward strings, read live; layer 1 fits pd.DP_NOSE strings),
station time (mass.T_ONSTATION_COMPOSED), station (1,000 m AGL = 1,500 m MSL, 3-5 km behind
the FLOT) and EW hotel, and rebuilds the few functions that bind the 26E's constants (section PARENT-API FINDING).

WHAT THIS IS
------------
  * the adopted launcher (3.0 m stroke, 0.2 m bore, the 26E's reservoir) at the EW mass:
    reservoir pressure at sea level, the design field and the corner, peak rail g against
    the gimbal/pack allowable, the density-altitude ceilings on a standard and a hot day,
    tail- and head-wind effect, the crosswind limit and the heading rule, shoe loads;
  * the stand-off sortie: climb, transit to the station, the loiter turn inside the 2 km
    band, wind effect on transit energy, the station time that is LEFT, the dead-stick glide
    against the FLOT distance and the parachute drift against it;
  * the three-up rotation on the ops turnaround model: the forward-module question (swap
    two modules or charge in place, priced both ways), the charge of the composed set, the
    airframes, pack sets, chargers, crews, fuel per sortie and per 24 h;
  * the recovery field for the EW canopy, the gimbals-stowed rule and the crew approach;
  * the ground hazards of the composed pack, the forward module beside the crew, the RF-off
    distance as a pure distance scale from a CITED emitted power, the propeller, cutters;
  * the DELTA AGAINST THE 26E and the requirements R-ops-LE-n.

WHAT THIS IS NOT
----------------
Not the payload. No antenna, no emitted-power model, no jamming or direction-finding figure,
no aiming or following law: D7 of 26ELE-SPEC.md. The one radio-frequency number here is a ground
DISTANCE scale from a power CITED by F.7A (a free-space inverse-square exposure distance);
the integrator supplies the emitted power. Not the aircraft's own link budget (`sys`), not the
interlock hardware (`pay` owns INTERLOCKS: this file states the crew-side rule), not the
canopy (`rec`), not the shoe (`install`). Nothing here has been flown or weighed.

METHOD AND SOURCES
------------------
Every launch, charge, descent and radiant-distance function is the parent's, called with the
EW mass or the EW pack. Where the parent binds a 26E constant with no parameter for it, the
smallest wrapper is rebuilt from the parent's lower-level helpers and listed under PARENT-API
FINDING; each wrapper is checked to reproduce the parent's published figure when fed the 26E's
own inputs (selfcheck). Procedure times, availability, crew ratios are the parent's (ASSUMED
there) unless this file adds one, in which case it is ASSUMED here and listed at the end.
Cited: ISO 15552 (cylinder rating), NFPA 855 / SFPE / API 521 (hazard distances) through the
parent; the 2 W/m^2 exposure floor is the ICNIRP general-public reference level (CITED, the
band-independent floor); F.7A's 10 W RF peak per mast (CITED F.7A).
"""
import math

import fischer26e_pd as pd26e       # layer 0: the frozen frame
import fischer26e_sd as sd26e       # layer 0
import fischer26e_ops as ops26e     # the parent of this module
import fischer26e_rec as rec26e     # layer 0: the canopy and its schedule
import fischer26ele_pd as pd        # layer 1
import fischer26ele_sd as sd        # layer 2


def _mass_composed():
    """The composed aircraft (X-9/X-11/X-12 QA). fischer26ele_mass no longer imports this file (its
    SIBLING_TAGS drop "ops"), so there is no loop in either order: ops first runs mass to completion
    here; mass first is finished before anything imports ops. The guard stays for a mass that is
    still mid-import (it would have no FLEET_COMPOSED): refuse rather than read half a state.
    The import is a plain statement so build_all's static scan records the edge ops -> mass."""
    import contextlib as _cl, io as _io
    with _cl.redirect_stdout(_io.StringIO()):
        import fischer26ele_mass as _m
    if not hasattr(_m, "FLEET_COMPOSED"):
        raise ImportError("fischer26ele_mass is mid-import; ops needs its composed state")
    return _m


mass = _mass_composed()                # the composed aircraft: station time, strings, usable energy
MTOW_COMPOSED = mass.MTOW_COMPOSED     # kg, the composed 26E-LE (live): the launcher and recovery sections fly this

W = pd.W                            # the package's report width
S_PER_H, S_PER_MIN, MIN_PER_H = ops26e.S_PER_H, ops26e.S_PER_MIN, ops26e.MIN_PER_H
H_PER_DAY, KJ, J_PER_WH = ops26e.H_PER_DAY, ops26e.KJ, ops26e.J_PER_WH
PA_PER_BAR, L_PER_M3, G0 = ops26e.PA_PER_BAR, ops26e.L_PER_M3, pd.G0
# (no module-level MTOW here: the package-wide MTOW test and the S-2 audit expect that name to be layer 1's; the sortie flies MTOW_COMPOSED)
S_REF = pd26e.S_REF


def _hr(ch="="):
    print(ch * W)


def _sec(title):
    print()
    _hr()
    print(title)
    _hr()


def say(text, indent=2):
    """Prose wrapped to W columns with a fixed left indent."""
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def _bisect(fn, lo, hi, n=40):
    """Root of fn on [lo, hi] where fn(lo) > 0 >= fn(hi); lo/hi returned if no sign change."""
    if fn(lo) <= 0:
        return lo
    if fn(hi) > 0:
        return hi
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if fn(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ────────────────────────────────────────────────────── 1. the launcher at the EW mass
def launch_le(h, dT=0.0, headwind=0.0, m=None):
    """The ADOPTED launcher (the parent's stroke, bore and reservoir) at a field (h, dT):
    the parent's launch_on at the EW mass (the composed MTOW), with layer 1's own peak-g rule beside it."""
    m = MTOW_COMPOSED if m is None else m
    p0, run, lc = ops26e.launch_on(h, dT, headwind, m)
    return dict(p0=p0, run=run, lc=lc, n_pk=run["n_pk"], n_rule=pd.peak_rail_g(lc), V_exit=lc["V_exit"],
                DA=lc["DA"], h=h, dT=dT)


FIELDS = (("sea level, ISA", 0.0, 0.0),
          ("design field, ISA", pd.FIELD_ELEV_DESIGN, 0.0),
          ("corner: highest field, hot", pd.FIELD_ELEV_MAX, pd.DT_HOT))
LAUNCH_ROWS = [dict(name=nm, **launch_le(h, dT)) for nm, h, dT in FIELDS]
LAUNCH_ROWS_26E = [dict(name=nm, **ops26e.launch_on(h, dT)[2], p0=ops26e.launch_on(h, dT)[0],
                        n_pk=ops26e.launch_on(h, dT)[1]["n_pk"]) for nm, h, dT in FIELDS]
P0_SL_G, P0_DESIGN_G, P0_CORNER_G = (r["p0"] for r in LAUNCH_ROWS)           # Pa gauge
N_X_PEAK_SL, N_X_PEAK_DESIGN, N_X_PEAK_CORNER = (r["n_pk"] for r in LAUNCH_ROWS)   # g
V_EXIT_CORNER = LAUNCH_ROWS[2]["V_exit"]                                      # m/s airspeed at the corner
P_WORK_G = ops26e.P_WORK_MAX_BARG * PA_PER_BAR                                # Pa gauge, cylinder rating (ISO 15552)
P_DESIGN_LINE_G = ops26e.P_DESIGN_FRAC * P_WORK_G                             # Pa gauge, design line
CAT_G_MAX = pd26e.CAT_G_MAX                                                   # g allowable on gimbal and pack
N_X_MARGIN_CORNER = CAT_G_MAX - N_X_PEAK_CORNER                               # g

# the launch gates on field elevation: where each fails, on a standard and a hot day
GATES = ("g", "p", "pdes", "grad")
GATE_BISECT_N = 14                       # bisection steps on field elevation: 12 km / 2^14 = 0.7 m
GATE_TEXT = {"g": "peak g > CAT_G_MAX", "p": "reservoir > ISO 15552 rating", "pdes": "reservoir > design line",
             "grad": "climb gradient < gate"}


def _gate_margin(key, h, dT, m=None):
    r = launch_le(h, dT, 0.0, m)
    if key == "g":
        return CAT_G_MAX - r["n_pk"]
    if key == "p":
        return P_WORK_G - r["p0"]
    if key == "pdes":
        return P_DESIGN_LINE_G - r["p0"]
    return r["lc"]["grad"] - pd.CAT_CLIMB_GATE


def launch_limits_le(dT, m=None, keys=GATES):
    """Field elevation and density altitude at which each gate fails on a dT day, at mass m (default the EW
    mass): the parent's launch_limits rebuilt with the mass a parameter (PARENT-API FINDING P-1)."""
    out = {}
    for key in keys:
        h = ops26e._bisect_h(lambda hh, d, k=key: _gate_margin(k, hh, d, m), dT, n=GATE_BISECT_N)
        out[key] = (h, pd26e.density_altitude(h, dT) if math.isfinite(h) else float("inf"))
    return out


LIMITS_LE_ISA = launch_limits_le(0.0)
LIMITS_LE_HOT = launch_limits_le(pd.DT_HOT)
DA_G_CEILING_ISA, DA_G_CEILING_HOT = LIMITS_LE_ISA["g"][1], LIMITS_LE_HOT["g"][1]       # m density altitude
DA_P_CEILING_ISA, DA_P_CEILING_HOT = LIMITS_LE_ISA["p"][1], LIMITS_LE_HOT["p"][1]
DA_CEILING_ISA = min(v[1] for v in LIMITS_LE_ISA.values())      # m: the tightest gate, standard day
DA_CEILING_HOT = min(v[1] for v in LIMITS_LE_HOT.values())      # m: the tightest gate, +35 K day
H_LAUNCH_LIMIT_ISA = min(v[0] for v in LIMITS_LE_ISA.values())  # m field elevation, standard day
H_LAUNCH_LIMIT_HOT = min(v[0] for v in LIMITS_LE_HOT.values())  # m field elevation, +35 K day
GATE_BINDS_HOT = min(GATES, key=lambda k: LIMITS_LE_HOT[k][1])
GATE_BINDS_ISA = min(GATES, key=lambda k: LIMITS_LE_ISA[k][1])

# wind on the rail at the corner: the lull credit for a headwind (the parent's rule), the full
# mean for a tailwind
WIND_CASES = (-5.0, 0.0, 5.0, 10.0)        # m/s mean headwind component on the rail (negative = tailwind)


def wind_credit(Wm):
    return ops26e.headwind_credit(Wm) if Wm >= 0 else Wm


WIND_ROWS = [(Wm, launch_le(pd.FIELD_ELEV_MAX, pd.DT_HOT, wind_credit(Wm))) for Wm in WIND_CASES]


def _tail_margin(Wt, h, dT, m=None):
    r = launch_le(h, dT, -Wt, m)
    return min(CAT_G_MAX - r["n_pk"], P_DESIGN_LINE_G - r["p0"])


TAILWIND_MAX_CORNER = _bisect(lambda Wt: _tail_margin(Wt, pd.FIELD_ELEV_MAX, pd.DT_HOT), 0.0, ops26e.W_LAUNCH_MAX)   # m/s
TAILWIND_MAX_DESIGN = _bisect(lambda Wt: _tail_margin(Wt, pd.FIELD_ELEV_DESIGN, 0.0), 0.0, ops26e.W_LAUNCH_MAX)     # m/s
TAILWIND_MAX_CORNER_26E = _bisect(lambda Wt: _tail_margin(Wt, pd.FIELD_ELEV_MAX, pd.DT_HOT, ops26e.MTOW), 0.0,
                                  ops26e.W_LAUNCH_MAX)                 # m/s, the same rule at the 26E's mass
# the g gate's field limit on a standard, a mid and a hot day: it must fall as the day gets hotter
G_LIMIT_BY_DT = [(dT, *launch_limits_le(dT, keys=("g",))["g"]) for dT in ops26e.DT_TABLE]

# crosswind: the fins' rudder limit scales with the exit airspeed (the parent's crosswind_limit_at)
XWIND_LIMIT = sd.XWIND_LIMIT                                   # m/s at layer 2's sea-level exit speed
XWIND_LIMIT_CORNER = ops26e.crosswind_limit_at(V_EXIT_CORNER)  # m/s at the corner's exit speed
XWIND_REQ = ops26e.XWIND_REQ_L2                                # m/s, layer 2's stated requirement
XWIND_MET = sd.XWIND_MET
XWIND_MEAN_LIMIT = XWIND_LIMIT / ops26e.GUST_FACTOR            # m/s mean crosswind, sea level
HEADING_WINDS = (3.0, 5.0, 8.0, ops26e.W_LAUNCH_MAX)           # m/s mean wind for the heading table
HEADING_ROWS = [(Wm, ops26e.heading_tolerance(Wm, sd.V_EXIT)) for Wm in HEADING_WINDS]

# hold-down: the uplift on the aircraft sitting on the carriage in a gust, at the EW mass
RAIL_ELEV = math.radians(ops26e.RAIL_ELEV_DEG)


def hold_down_le(W_mean, h=0.0, dT=0.0, m=None):
    """Uplift on the latch (N), the parent's construction at mass m (default the EW mass); negative = weight
    holds it (PARENT-API FINDING P-2)."""
    m = MTOW_COMPOSED if m is None else m
    rho = pd26e.isa(h, dT)[0]
    V = ops26e.GUST_FACTOR * W_mean
    return 0.5 * rho * V * V * S_REF * pd26e.CLMAX_3D - m * G0 * math.cos(RAIL_ELEV)


W_UPLIFT_ZERO = math.sqrt(2 * MTOW_COMPOSED * G0 * math.cos(RAIL_ELEV) / (pd26e.isa(0.0)[0] * S_REF * pd26e.CLMAX_3D)) \
    / ops26e.GUST_FACTOR                                       # m/s mean wind at which the weight stops holding it
HOLD_DOWN_N = hold_down_le(ops26e.W_LAUNCH_MAX)                # N, at the wind ceiling written for launch
P_SHOE_FWD_ULT = sd.SF_ULT * N_X_PEAK_CORNER * MTOW_COMPOSED * G0       # N ultimate, the adopted rail at the corner
P_SHOE_SIDE_ULT = sd.SF_ULT * 0.5 * MTOW_COMPOSED * G0                  # N ultimate, joint 4b's 0.5 g side/vertical case
#   (a literal local to sd26e.joint_report: no symbol upstream; quoted here as that case)
P_HOLD_DOWN_ULT = sd.SF_ULT * max(HOLD_DOWN_N, 0.0)            # N ultimate
SHOE_TOL = ops26e.CONV_TOL_FRAC / 4                           # the parent's 0.5 % cover tolerance on the shoe
SHOE_COVERED = P_SHOE_FWD_ULT <= sd.P_SHOE_ULT_LE * (1 + SHOE_TOL)

# the g spectrum a tray or a pack sees: peak rail g by field, standard and hot
SPECTRUM_H = (0.0, 500.0, 1000.0, 1500.0)
G_SPECTRUM = [(h, dT, launch_le(h, dT)["n_pk"]) for dT in (0.0, pd.DT_HOT) for h in SPECTRUM_H]
N_X_PEAK_MAX = max(g for _, _, g in G_SPECTRUM)                # g, the largest peak the envelope produces

# the rail's stored energy and the compressor
E_STORED_CORNER, E_BRODE_CORNER = ops26e.stored_energy(P0_CORNER_G, ops26e.V_RES, LAUNCH_ROWS[2]["lc"]["p"])
COMP_LE = ops26e.compressor_per_launch(P0_DESIGN_G, pd.FIELD_ELEV_DESIGN)    # the design-field charge, EW mass


def launcher_report():
    _sec("1. THE LAUNCHER AT THE EW MASS — the parent's adopted rail, mass " + f"{MTOW_COMPOSED:.2f} kg composed (26E {pd26e.MTOW:.2f})")
    say(f"Adopted rail (frozen hardware): stroke {ops26e.STROKE:.1f} m, bore {ops26e.BORE * 1000:.0f} mm, reservoir "
        f"{ops26e.V_RES * L_PER_M3:.1f} L, carriage {ops26e.CARRIAGE_MASS:.2f} kg, rail {ops26e.RAIL_ELEV_DEG:.0f} deg. "
        f"Cylinder rating {ops26e.P_WORK_MAX_BARG:.0f} bar(g) (ISO 15552), design line "
        f"{P_DESIGN_LINE_G / PA_PER_BAR:.1f} bar(g). Exit speed is layer 1's {pd26e.CAT_EXIT_V_FACTOR:.1f} V_S at the field.")
    print(f"  {'field':<27}{'h m':>6}{'dT K':>5}{'DA m':>6}{'V_exit':>7}{'p0 bar(g)':>10}{'n_pk g':>8}{'rule g':>7}"
          f"{'26E bar':>8}{'26E g':>7}")
    for r, r26 in zip(LAUNCH_ROWS, LAUNCH_ROWS_26E):
        print(f"  {r['name']:<27}{r['h']:6.0f}{r['dT']:5.0f}{round(r['DA']):6d}{r['V_exit']:7.2f}{r['p0'] / PA_PER_BAR:10.3f}"
              f"{r['n_pk']:8.3f}{r['n_rule']:7.3f}{r26['p0'] / PA_PER_BAR:8.3f}{r26['n_pk']:7.3f}")
    say(f"Reservoir pressure for the corner's exit speed {V_EXIT_CORNER:.2f} m/s (layer 1's exit rule at the composed {MTOW_COMPOSED:.2f} kg): "
        f"{P0_CORNER_G / PA_PER_BAR:.3f} bar(g) = {P0_CORNER_G / P_WORK_G:.0%} of the cylinder rating, "
        f"{P0_CORNER_G / P_DESIGN_LINE_G:.0%} of the design line. Peak g {N_X_PEAK_CORNER:.3f} against the "
        f"{CAT_G_MAX:.1f} g gimbal/pack allowable: margin {N_X_MARGIN_CORNER:+.3f} g (layer 1's peak-to-mean rule "
        f"gives {LAUNCH_ROWS[2]['n_rule']:.3f}; the stroke integration is the authority). Stored energy at the corner charge "
        f"{E_STORED_CORNER / KJ:.1f} kJ, Brode {E_BRODE_CORNER / KJ:.1f} kJ.")
    print()
    print("  GATES — where each launch limit fails (EW mass, adopted rail)")
    print(f"  {'gate':<32}{'std h m':>9}{'std DA m':>10}{'+' + format(pd.DT_HOT, '.0f') + ' K h m':>11}{'hot DA m':>10}")
    for k in GATES:
        a, b = LIMITS_LE_ISA[k], LIMITS_LE_HOT[k]
        fa = f"{a[0]:9.0f}{a[1]:10.0f}" if math.isfinite(a[0]) else f"{'none':>9}{'none':>10}"
        fb = f"{b[0]:11.0f}{b[1]:10.0f}" if math.isfinite(b[0]) else f"{'none':>11}{'none':>10}"
        print(f"  {GATE_TEXT[k]:<32}{fa}{fb}")
    say(f"DENSITY-ALTITUDE CEILING (tightest gate): {DA_CEILING_ISA:,.0f} m on a standard day ({GATE_TEXT[GATE_BINDS_ISA]}), "
        f"{DA_CEILING_HOT:,.0f} m on a +{pd.DT_HOT:.0f} K day ({GATE_TEXT[GATE_BINDS_HOT]}), i.e. a field at "
        f"{H_LAUNCH_LIMIT_HOT:,.0f} m elevation that day; the 26E's own: {ops26e.LIMITS_ISA['g'][1]:,.0f} m (g, standard), "
        f"{ops26e.H_LAUNCH_LIMIT_HOT:,.0f} m field (hot). The stated field envelope tops at {pd.FIELD_ELEV_MAX:,.0f} m: "
        f"{'inside' if H_LAUNCH_LIMIT_HOT >= pd.FIELD_ELEV_MAX else 'OUTSIDE'} the hot-day launch limit.")
    print()
    print(f"  WIND ON THE RAIL at the corner (headwind credited at {ops26e.LULL_FRAC:.0%} of the mean; a tailwind in full)")
    print(f"  {'mean headwind m/s':>18}{'credit m/s':>12}{'p0 bar(g)':>11}{'n_pk g':>9}{'g margin':>10}")
    for Wm, r in WIND_ROWS:
        print(f"  {Wm:18.1f}{wind_credit(Wm):12.2f}{r['p0'] / PA_PER_BAR:11.3f}{r['n_pk']:9.3f}{CAT_G_MAX - r['n_pk']:10.3f}")
    say(f"Largest TAILWIND component the rail accepts (g and the design line both held): {TAILWIND_MAX_CORNER:.2f} m/s at the "
        f"corner, {TAILWIND_MAX_DESIGN:.2f} m/s at the design field. The launch heading is chosen into the wind, not for "
        f"convenience (R-ops-LE-2).")
    print()
    say(f"CROSSWIND. The fins' rudder limit is {XWIND_LIMIT:.2f} m/s at the sea-level exit speed {sd.V_EXIT:.2f} m/s "
        f"({XWIND_LIMIT_CORNER:.2f} m/s at the corner's {V_EXIT_CORNER:.2f} m/s) against the {XWIND_REQ:.0f} m/s "
        f"requirement: {'MET' if XWIND_MET else 'NOT MET, as on the 26E'}; with the parent's gust factor "
        f"{ops26e.GUST_FACTOR:.1f} the mean crosswind is {XWIND_MEAN_LIMIT:.2f} m/s. Heading rule: rail axis within")
    for Wm, tol in HEADING_ROWS:
        print(f"    mean wind {Wm:4.1f} m/s -> +/- {tol:5.1f} deg of the wind" + ("  (any heading)" if tol >= 90.0 else ""))
    print()
    say(f"SHOE AND LATCH. Hold-down: the weight stops holding the aircraft on the carriage above a {W_UPLIFT_ZERO:.2f} m/s "
        f"mean wind (gust x{ops26e.GUST_FACTOR:.1f}, C_Lmax {pd26e.CLMAX_3D:.2f}); at the {ops26e.W_LAUNCH_MAX:.0f} m/s ceiling "
        f"the latch carries {HOLD_DOWN_N:,.0f} N = {P_HOLD_DOWN_ULT:,.0f} N ultimate against joint 4b's side/vertical case "
        f"{P_SHOE_SIDE_ULT:,.0f} N: {'inside it' if P_HOLD_DOWN_ULT <= P_SHOE_SIDE_ULT else 'ABOVE it: re-size'}. Forward: "
        f"the corner peak {N_X_PEAK_CORNER:.3f} g = {P_SHOE_FWD_ULT:,.0f} N ultimate against layer 2's "
        f"{sd.P_SHOE_ULT_LE:,.0f} N ({P_SHOE_FWD_ULT / sd.P_SHOE_ULT_LE - 1:+.2%}): "
        f"{'covered' if SHOE_COVERED else 'NOT covered: sd re-sizes'}.")
    print()
    say("g SPECTRUM (peak rail g per launch, EW mass, field elevation / day): " + "; ".join(
        f"{h:,.0f} m {'std' if dT == 0 else '+' + format(dT, '.0f') + ' K'} {g:.2f}" for h, dT, g in G_SPECTRUM)
        + ". The g gate's field limit falls with the day's temperature: " + "; ".join(
        f"dT {dT:+.0f} K {h:,.0f} m" for dT, h, _ in G_LIMIT_BY_DT) + ".")


# ─────────────────────────────────────────── 2. stand-off geometry and the sortie
RHO_ST, MU_ST = pd.RHO_ST, pd.MU_ST
STANDOFF_MIN_M, STANDOFF_MAX_M = pd.STANDOFF_MIN_KM * KJ, pd.STANDOFF_MAX_KM * KJ   # m behind the FLOT
BAND_WIDTH_M = STANDOFF_MAX_M - STANDOFF_MIN_M
TRANSIT_M = pd.TRANSIT_KM * KJ                      # m, launch/recovery site to the station, one way
V_S_ST = pd26e.stall_speed(MTOW_COMPOSED, RHO_ST)            # m/s, 1 g stall at the station
V_STATION = pd.V_CRUISE_DESIGN                      # m/s TAS, layer 1's cruise point
P_STATION_PD_W = pd.P_CRUISE_W                      # W, layer 1's station power at pd.MTOW (reported beside)
P_LEVEL_W = pd.power_required_level(MTOW_COMPOSED, V_STATION, RHO_ST, MU_ST, hotel=pd.HOTEL_W)[0] + sd.DP_TRIM_W
#   W at the pack in LEVEL flight: layer 1's polar and hotel at the composed MTOW, with layer 2's trim drag
# The station is BOOKED on the hold pattern mass defines (mass section 5b, revision 6): a ground-fixed racetrack with
# its legs along the wind, wings-level on the legs, 180 deg turns at sys's orbit bank at each end, sized to the
# stand-off band. The lap-mean power on this file's polar is the station power; the orbit is the fallback pattern.
PATTERN_CALM = mass.pattern(V_STATION)              # the racetrack at this file's station speed, calm (mass's geometry)
ORBIT_BANK_DEG = mass.ORBIT_BANK_DEG                # deg, the turns' bank and the fallback orbit's (sys, ASSUMED there)
N_TURN = mass.N_TURN                                # load factor in the turns
P_TURN_W = pd.power_required_level(MTOW_COMPOSED * N_TURN, V_STATION, RHO_ST, MU_ST, hotel=pd.HOTEL_W)[0] + sd.DP_TRIM_W
#   W at the pack in the turns (lift N_TURN x W through the polar; trim held); also the fallback orbit's steady power
P_STATION_W = PATTERN_CALM["f_leg"] * P_LEVEL_W + PATTERN_CALM["f_turn"] * P_TURN_W
#   W at the pack, lap mean on the racetrack: the station power the books carry from revision 6
P_ORBIT_W = P_TURN_W                                # W, the fallback orbit (the whole station at the turns' load factor)
T_CLIMB_S = pd.MISSION["t_climb"]                   # s, layer 1's climb to the station
E_CLIMB_WH = pd.MISSION["E_climb"]
T_DESC_S = pd.H_AGL_STATION / pd26e.DESCENT_RATE    # s, layer 1's controlled descent from station
E_DESC_WH = pd.MISSION["E_desc"]
T_STATION_COMPOSED_H = mass.T_ONSTATION_COMPOSED      # h, the composed aircraft on the racetrack (trim, its strings, sys's hotel)
T_STATION_LEVEL_H = mass.T_ONSTATION_LEVEL            # h, the same chain in level flight at zero radius (revision 4's figure)
E_AVAIL_WH = T_STATION_COMPOSED_H * P_STATION_W      # Wh for transit + station: the composed aircraft's racetrack station
#   time at this file's lap-mean power (layer 1's bookkeeping, pd.MISSION["E_station"], is superseded). The same energy
#   as revision 4's level booking to the extent the two polars agree on the pattern debit (selfcheck).
T_STATION_ORBIT_H = E_AVAIL_WH / P_ORBIT_W           # h, the whole station on the fallback orbit, before the transit
V_CLIMB = pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(
    MTOW_COMPOSED, pd26e.isa(0.5 * (pd.FIELD_ELEV_DESIGN + pd.STATION_ALT))[0])   # m/s airspeed in the climb (the parent's)


def p_level_w(V, m=MTOW_COMPOSED, hotel=None, trim=True):
    """Pack power for level flight at the station on the EW polar (layer 1), with the trim drag
    layer 2 prices at cruise carried unchanged at other speeds (ASSUMED)."""
    hotel = pd.HOTEL_W if hotel is None else hotel
    return pd.power_required_level(m, V, RHO_ST, MU_ST, hotel=hotel)[0] + (sd.DP_TRIM_W if trim else 0.0)


def best_range_speed():
    """Speed of minimum energy per metre at the station, hotel included (the parent's scan)."""
    V, best = pd26e.CRUISE_VS_MARGIN * V_S_ST, None
    while V <= 2.5 * V_S_ST:
        P = p_level_w(V)
        if best is None or P / V < best[1] / best[0]:
            best = (V, P)
        V += 0.05
    return best


V_BR, P_BR_W = best_range_speed()


def _ld_at(m, V, rho, mu, polar):
    CD0, k, _e, _p = polar(V, rho, mu)
    CL = m * G0 / (0.5 * rho * V * V * S_REF)
    return CL / (CD0 + k * CL * CL)


def best_glide(m, rho, mu, Wh=0.0, polar=None):
    """Airspeed and ground range per metre of height of the steepest-ratio glide into a headwind Wh
    (negative = tailwind): maximises (1 - Wh/V) L/D over airspeed. Prop folded."""
    polar = pd.drag_polar if polar is None else polar
    Vs, V, best = pd26e.stall_speed(m, rho), None, None
    V = sd.V_TRIM_SLOWEST_FACTOR * Vs
    while V <= 3.0 * Vs:
        if V > Wh:
            ld = _ld_at(m, V, rho, mu, polar)
            r = (1.0 - Wh / V) * ld
            if best is None or r > best[1]:
                best = (V, r, ld)
        V += 0.1
    return best if best is not None else (float("nan"), 0.0, 0.0)


def glide_range(h_agl, h_field, m=MTOW_COMPOSED, Wh=0.0, polar=None, step=50.0, fixed_rho=False):
    """Ground distance (m) of a dead-stick glide from h_agl into a headwind Wh, integrated down in
    steps of `step` m with the density of each layer (fixed_rho: the start height's, as layer 1's)."""
    n = max(1, int(round(h_agl / step)))
    dh, x = h_agl / n, 0.0
    for i in range(n):
        h_mid = h_agl - (i + 0.5) * dh
        rho, _T, mu = pd26e.isa(h_field + (h_agl if fixed_rho else h_mid))
        x += dh * best_glide(m, rho, mu, Wh, polar)[1]
    return x


V_GLIDE, _R_GL, LD_GLIDE = best_glide(MTOW_COMPOSED, RHO_ST, MU_ST)           # m/s, ratio at the station
GLIDE_STILL_M = glide_range(pd.H_AGL_STATION, pd.FIELD_ELEV_DESIGN)    # m, still air, from 1,000 m AGL
GLIDE_26E_LAYER1_M = pd26e.glide()[1]                                  # m, layer 1/26E: its own station, polar and mass
GLIDE_26E_REPRO_M = glide_range(pd26e.H_AGL_DESIGN, pd26e.CRUISE_ALT - pd26e.H_AGL_DESIGN, m=pd26e.MTOW,
                                polar=pd.drag_polar_26e, fixed_rho=True)   # the wrapper on the 26E's inputs
GLIDE_26E_RATIO = GLIDE_26E_REPRO_M / GLIDE_26E_LAYER1_M


def sortie_case(Wh=0.0):
    """The transit bookkeeping layer 1 leaves out. Wh: headwind on the OUTBOUND leg (m/s; negative = the
    headwind is on the way home). The climb flies toward the station and covers D_climb of the TRANSIT;
    the descent is flown toward the site and covers D_glide; the rest is cruised at best-range speed."""
    if V_BR - Wh <= 0 or V_BR + Wh <= 0 or V_CLIMB - Wh <= 0:
        return dict(Wh=Wh, ok=False, t_on=float("-inf"), E_tr=float("inf"), d_out=float("nan"), d_in=float("nan"),
                    t_tr=float("nan"), D_climb=float("nan"), D_glide=float("nan"))
    D_climb = (V_CLIMB - Wh) * T_CLIMB_S
    D_glide = max(0.0, (V_GLIDE + Wh)) * T_DESC_S
    d_out, d_in = max(0.0, TRANSIT_M - D_climb), max(0.0, TRANSIT_M - D_glide)
    t_tr = d_out / (V_BR - Wh) + d_in / (V_BR + Wh)
    E_tr = P_BR_W * t_tr / S_PER_H
    return dict(Wh=Wh, ok=True, t_on=(E_AVAIL_WH - E_tr) / P_STATION_W, E_tr=E_tr, d_out=d_out, d_in=d_in, t_tr=t_tr,
                D_climb=D_climb, D_glide=D_glide)


SORTIE_CALM = sortie_case(0.0)
T_STATION_PD_H = pd.T_ONSTATION                                     # h, layer 1: zero radius, no trim drag
T_STATION_TRIM_H = pd.T_ONSTATION + sd.DT_TRIM_H                    # h, after layer 2's trim drag (sd.DT_TRIM_H)
T_STATION_H = SORTIE_CALM["t_on"]                                   # h on station, calm, composed aircraft less the transit
E_TRANSIT_WH = SORTIE_CALM["E_tr"]                                  # Wh the transit costs, calm
W_TRANSIT = ops26e.W_TRANSIT                                        # m/s wind cases
TRANSIT_WIND_ROWS = [(Wm, sortie_case(Wm), sortie_case(-Wm)) for Wm in W_TRANSIT]
T_STATION_WORST_H = min(c["t_on"] for _, a, b in TRANSIT_WIND_ROWS for c in (a, b))   # h, worst case of the table
W_HOLD_M_S = V_STATION                                              # m/s: above this the aircraft cannot hold the station

# the loiter turn
N_STALL = (V_STATION / (sd.V_TRIM_SLOWEST_FACTOR * V_S_ST)) ** 2   # load factor at which V = 1.1 V_S sqrt(n)
PHI_STALL_DEG = math.degrees(math.acos(1.0 / N_STALL))
PHI_STRUCT_DEG = math.degrees(math.acos(1.0 / sd.N_LIMIT_POS))
PHI_MAX_DEG = min(PHI_STALL_DEG, PHI_STRUCT_DEG)                   # deg, the bank limit at the station speed
PHI_ROWS_DEG = (ops26e.RAIL_ELEV_DEG * 1.5, 2 * ops26e.RAIL_ELEV_DEG * 1.5, PHI_MAX_DEG)   # 15, 30 deg and the limit
W_ORBIT = ops26e.W_TRANSIT[-1]                                     # m/s wind for the drift column


def orbit(phi_deg, Wm=0.0, V=None):
    V = V_STATION if V is None else V
    phi = math.radians(phi_deg)
    n = 1.0 / math.cos(phi)
    R = V * V / (G0 * math.tan(phi))
    T = 2.0 * math.pi * R / V
    return dict(phi=phi_deg, n=n, R=R, T=T, drift=Wm * T, band_use=2.0 * R + Wm * T,
                P=p_level_w(V, m=MTOW_COMPOSED * n), V_g_up=V - Wm)


ORBITS = [orbit(p, W_ORBIT) for p in PHI_ROWS_DEG]
ORBIT_R_MIN_M = ORBITS[-1]["R"]                                    # m, tightest turn at the station speed
ORBIT_R_15_M = ORBITS[0]["R"]
ORBIT_FITS_BAND = all(o_["band_use"] <= BAND_WIDTH_M for o_ in ORBITS)

# dead-stick and parachute against the FLOT
V10_ROWS = (0.0, 3.0, 5.0, 8.0, 10.0)                               # m/s wind at 10 m for the dead-stick table
M_SUSP_LE = MTOW_COMPOSED + (ops26e.M_SUSP - ops26e.MTOW)           # kg under the canopy: the composed MTOW + the parent's recovery-module step
S_CANOPY_LE, D_CANOPY_LE = sd.S_CANOPY, sd.D_CANOPY


def w_aloft(V10):
    """Mean wind at the station height for a 10 m wind V10 (rec's profile, the parent's)."""
    return rec26e.wind_profile(pd.H_AGL_STATION, V10)


def canopy_drift_station(V10):
    """Drift (m) of an emergency deployment AT the station height, in the wind V10 (rec's integration)."""
    return rec26e.descend(M_SUSP_LE, S_CANOPY_LE, pd.H_AGL_STATION, pd.FIELD_ELEV_DESIGN, V10)["drift"]


DEADSTICK_ROWS = []
for _v10 in V10_ROWS:
    _wa = w_aloft(_v10)
    _rg = glide_range(pd.H_AGL_STATION, pd.FIELD_ELEV_DESIGN, Wh=_wa)
    DEADSTICK_ROWS.append(dict(V10=_v10, W_aloft=_wa, glide=_rg, behind=STANDOFF_MIN_M + _rg,
                               drift=canopy_drift_station(_v10), chute_behind=STANDOFF_MIN_M - canopy_drift_station(_v10)))
GLIDE_HOME_WIND_M_S = _bisect(lambda Wh: glide_range(pd.H_AGL_STATION, pd.FIELD_ELEV_DESIGN, Wh=Wh) - TRANSIT_M, 0.0, V_STATION, 20)
#   m/s mean headwind aloft above which a dead-stick glide no longer reaches the launch/recovery site
V10_CHUTE_FLOT = _bisect(lambda V10: STANDOFF_MIN_M - canopy_drift_station(V10), 0.0, 30.0, 30)
#   m/s 10 m wind at which an emergency canopy from the station drifts to the FLOT from the near edge of the band


def standoff_report():
    _sec("2. STAND-OFF GEOMETRY AND THE SORTIE — transit, loiter, dead stick, drift")
    say(f"Station {pd.STATION_ALT:,.0f} m MSL, rho {RHO_ST:.4f} kg/m^3, stall {V_S_ST:.2f} m/s, cruise "
        f"{V_STATION:.2f} m/s TAS at {P_LEVEL_W - sd.DP_TRIM_W:.0f} W level (layer 1's polar at the composed {MTOW_COMPOSED:.2f} kg; "
        f"{P_STATION_PD_W:.0f} W at pd.MTOW) + {sd.DP_TRIM_W:.1f} W trim (layer 2) = "
        f"{P_LEVEL_W:.0f} W; BOOKED on the racetrack hold (legs {PATTERN_CALM['leg']:,.0f} m, turns {PATTERN_CALM['R']:.0f} m at "
        f"{ORBIT_BANK_DEG:.0f} deg, {PATTERN_CALM['f_turn']:.1%} of the calm lap turning at {P_TURN_W:.0f} W): lap mean "
        f"{P_STATION_W:.0f} W. The fallback orbit would be {P_ORBIT_W:.0f} W throughout. Launch/recovery site {pd.TRANSIT_KM:.0f} km behind the station "
        f"({(TRANSIT_M + STANDOFF_MIN_M) / KJ:.0f}-{(TRANSIT_M + STANDOFF_MAX_M) / KJ:.0f} km behind the FLOT). "
        f"Best-range speed {V_BR:.2f} m/s at {P_BR_W:.0f} W (hotel included).")
    print()
    print(f"  CLIMB {pd.FIELD_ELEV_DESIGN:,.0f} -> {pd.STATION_ALT:,.0f} m: {T_CLIMB_S / S_PER_MIN:.1f} min, "
          f"{E_CLIMB_WH:.0f} Wh (layer 1), flown at {V_CLIMB:.2f} m/s -> {SORTIE_CALM['D_climb'] / KJ:.1f} km of track")
    say(f"The climb covers {'MORE' if SORTIE_CALM['D_climb'] >= TRANSIT_M else 'LESS'} than the {pd.TRANSIT_KM:.0f} km transit: "
        f"outbound cruise {SORTIE_CALM['d_out'] / KJ:.1f} km; the climb is finished on station in orbit.", indent=4)
    print(f"  DESCENT {pd.H_AGL_STATION:,.0f} m at {pd26e.DESCENT_RATE:.0f} m/s: {T_DESC_S / S_PER_MIN:.1f} min, {E_DESC_WH:.1f} Wh "
          f"(layer 1), at {V_GLIDE:.2f} m/s -> {SORTIE_CALM['D_glide'] / KJ:.1f} km of track")
    say(f"Homeward cruise {SORTIE_CALM['d_in'] / KJ:.1f} km at {V_BR:.2f} m/s = {SORTIE_CALM['t_tr'] / S_PER_MIN:.1f} min, "
        f"{E_TRANSIT_WH:.0f} Wh: the transit energy layer 1 does not carry.", indent=4)
    say(f"STATION TIME THAT IS LEFT: layer 1 publishes {T_STATION_PD_H:.2f} h (zero radius, no trim drag, "
        f"{pd.PACK['P']}P); layer 2's trim drag ({sd.DP_TRIM_W:+.1f} W) takes it to {T_STATION_TRIM_H:.2f} h; the composed "
        f"aircraft (fischer26ele_mass: {N_STR}P, its mass, trim and hotel) flies {T_STATION_LEVEL_H:.3f} h level and "
        f"{T_STATION_COMPOSED_H:.3f} h booked on the racetrack ({(T_STATION_LEVEL_H - T_STATION_COMPOSED_H) * S_PER_MIN:.1f} min for the turns), i.e. "
        f"{E_AVAIL_WH:,.0f} Wh at this file's lap-mean {P_STATION_W:,.0f} W; this file's transit takes the Wh above: "
        f"{T_STATION_H:.2f} h calm, {T_STATION_WORST_H:.2f} h in the worst wind case below (UPSTREAM FINDING U-1). On the fallback "
        f"orbit the whole station would be {T_STATION_ORBIT_H - E_TRANSIT_WH / P_ORBIT_W:.2f} h after the transit.")
    print()
    print("  WIND AND THE TRANSIT (wind W aloft; outbound leg headwind / tailwind)")
    print(f"  {'W m/s':>7}{'out headwind: E_tr Wh':>23}{'station h':>11}{'out tailwind: E_tr Wh':>23}{'station h':>11}")
    for Wm, a, b in TRANSIT_WIND_ROWS:
        print(f"  {Wm:7.1f}{a['E_tr']:23.0f}{a['t_on']:11.2f}{b['E_tr']:23.0f}{b['t_on']:11.2f}")
    say(f"Station keeping ends where the wind equals the airspeed: {W_HOLD_M_S:.1f} m/s at the cruise point (a faster speed "
        f"costs power the pack rate does not hold for hours); the ground speed against W = {W_ORBIT:.0f} m/s is "
        f"{V_STATION - W_ORBIT:.1f} m/s.")
    print()
    print(f"  LOITER TURN at {V_STATION:.2f} m/s in the {BAND_WIDTH_M / KJ:.0f} km band (stall margin: {PHI_STALL_DEG:.1f} deg; "
          f"structure: {PHI_STRUCT_DEG:.1f} deg)")
    print(f"  {'bank deg':>9}{'n g':>7}{'R m':>8}{'T s':>7}{'drift/orbit @' + format(W_ORBIT, '.0f') + ' m/s':>20}{'band used m':>13}{'P W':>8}")
    for o_ in ORBITS:
        print(f"  {o_['phi']:9.1f}{o_['n']:7.3f}{o_['R']:8.0f}{o_['T']:7.0f}{o_['drift']:20.0f}{o_['band_use']:13.0f}{o_['P']:8.0f}")
    say(f"Every orbit above fits the {BAND_WIDTH_M:,.0f} m band with its drift: {'yes' if ORBIT_FITS_BAND else 'NO'}. The orbit is the "
        f"FALLBACK pattern: the station is held on a racetrack with its legs ALONG the wind (mass section 5b, wind section 1b, "
        f"modes state 4) — wings-level legs of {PATTERN_CALM['leg']:,.0f} m, {ORBIT_BANK_DEG:.0f} deg turns of {PATTERN_CALM['t_turn']:.1f} s; "
        f"the pad under the gimbals sees no commanded roll and no turn yaw on the legs, and the lap costs {P_STATION_W - P_LEVEL_W:.0f} W "
        f"against level flight where the orbit costs {P_ORBIT_W - P_LEVEL_W:.0f} W.")
    print()
    say(f"DEAD STICK from {pd.H_AGL_STATION:,.0f} m AGL: still-air glide {GLIDE_STILL_M / KJ:.1f} km at L/D {LD_GLIDE:.1f} "
        f"({V_GLIDE:.1f} m/s). pd26e.glide() gives {GLIDE_26E_LAYER1_M / KJ:.1f} km for the 26E at ITS station; this wrapper on "
        f"the 26E's own inputs gives {GLIDE_26E_REPRO_M / KJ:.1f} km ({GLIDE_26E_RATIO - 1:+.1%}).")
    print(f"  {'V10 m/s':>8}{'wind aloft':>11}{'glide away km':>15}{'lands behind FLOT km':>22}{'chute drift km':>16}"
          f"{'chute lands km':>16}")
    for r in DEADSTICK_ROWS:
        print(f"  {r['V10']:8.1f}{r['W_aloft']:11.1f}{r['glide'] / KJ:15.1f}{r['behind'] / KJ:22.1f}{r['drift'] / KJ:16.2f}"
              f"{r['chute_behind'] / KJ:16.2f}")
    say(f"Rule: on a lost-power event glide DIRECTLY AWAY from the FLOT (reciprocal of the FLOT bearing), landing "
        f"{STANDOFF_MIN_M / KJ:.0f} km plus the glide behind it from the near edge; the glide reaches the launch site up to a "
        f"{GLIDE_HOME_WIND_M_S:.1f} m/s headwind aloft. A canopy deployed AT the station drifts to the FLOT from the near "
        f"edge at V10 = {V10_CHUTE_FLOT:.1f} m/s toward it: the nominal recovery glides down to the deployment height first "
        f"and deploys over the rear (the drift column is the cost of not doing so).")


# ───────────────────────────────────────────────── 3. rotation, swap, charging, the day
# 3a. the canopy at the EW mass: the deployment height every later section uses. rec's integration with the
# frozen reefing schedule (rec26e.STAGES/DELAYS), called at the EW mass and canopy (PARENT-API FINDING P-4).
FLY_VC_LE = rec26e.fly_schedule(M_SUSP_LE, S_CANOPY_LE, sd.V_CRUISE, 0.0, True)
FLY_VD_LE = rec26e.fly_schedule(M_SUSP_LE, S_CANOPY_LE, sd.V_D, rec26e.GAMMA_UPSET_DEG, False)
H_STEP = ops26e.FIELD_STEP                                   # m, deployment heights are set in 10 m steps (rec)
H_MIN_CRUISE_LE = FLY_VC_LE["h_loss_total"] * (1 + rec26e.H_DEPLOY_MARGIN_FRAC) + rec26e.H_DEPLOY_MARGIN_ABS
H_MIN_UPSET_LE = FLY_VD_LE["h_loss_total"] * (1 + rec26e.H_DEPLOY_MARGIN_FRAC) + rec26e.H_DEPLOY_MARGIN_ABS
H_DEPLOY_LE = math.ceil(H_MIN_CRUISE_LE / H_STEP) * H_STEP   # m AGL, nominal deployment, level at V_C
CD0_LE_ST = pd.drag_polar(V_STATION, RHO_ST, MU_ST)[0]
CD0_26E_ST = pd.drag_polar_26e(V_STATION, RHO_ST, MU_ST)[0]
CDS_AIRCRAFT_LE = rec26e.CDS_AIRCRAFT * CD0_LE_ST / CD0_26E_ST   # m^2, the airframe's drag area under canopy, EW polar (ASSUMED ratio)
RHO_FIELD = pd26e.isa(pd.FIELD_ELEV_DESIGN)[0]


def sink_le(rho, m=None, S_o=None, cds=None):
    m = M_SUSP_LE if m is None else m
    S_o = S_CANOPY_LE if S_o is None else S_o
    cds = CDS_AIRCRAFT_LE if cds is None else cds
    return math.sqrt(2 * m * G0 / (rho * (rec26e.CD_CANOPY * S_o + cds)))


V_SINK_FIELD_26E = rec26e.sink_speed(ops26e.M_SUSP, ops26e.S_O, RHO_FIELD)       # m/s, rec's at the design field
V_SINK_FIELD_LE = sink_le(RHO_FIELD)                                              # m/s, EW mass and canopy, EW polar
V_SINK_LE = rec26e.V_SINK * V_SINK_FIELD_LE / V_SINK_FIELD_26E                    # m/s, rec's design sink scaled by the ratio
V_LAND_WIND_LE = rec26e.V_LAND_WIND_LIMIT_RULE * V_SINK_LE                         # m/s at 10 m, bag-first landing rule


def descent_le(h_deploy, V10, h_field=None):
    h_field = pd.FIELD_ELEV_DESIGN if h_field is None else h_field
    return rec26e.descend(M_SUSP_LE, S_CANOPY_LE, h_deploy, h_field, V10)


DESCENT_NOM_LE = descent_le(H_DEPLOY_LE, 0.0)

# 3b. procedure times: the parent's, plus the forward-module swap this file adds (ASSUMED)
T_PREFLIGHT_S, T_LAUNCH_S, T_RETRIEVE_S = ops26e.T_PREFLIGHT_S, ops26e.T_LAUNCH_S, ops26e.T_RETRIEVE_S
T_POSTLAND_S, T_TURNAROUND_S, T_HANDOVER_S = ops26e.T_POSTLAND_S, ops26e.T_TURNAROUND_S, ops26e.T_HANDOVER_S
T_PACK_REST_S, T_PACK_HANDLE_S, T_REPACK_S = ops26e.T_PACK_REST_S, ops26e.T_PACK_HANDLE_S, ops26e.T_REPACK_S
T_FASTENER_S = 20.0           # s per closure-panel fastener, off or on (quarter-turn or screw) — ASSUMED
T_MODULE_HANDLE_S = 120.0     # s to lift the forward module, mate its connector, seat it, read its balance leads — ASSUMED
T_PANEL_CHECK_S = 60.0        # s flush and torque-stripe check of the closure panel — ASSUMED
T_FWD_SWAP_S = 2 * sd.PANEL_FASTENERS * T_FASTENER_S + T_MODULE_HANDLE_S + T_PANEL_CHECK_S   # s, forward module out and in
CREW_UTIL = 0.70              # share of a shift a ground-crew member is on task — ASSUMED
MATCH_I_FRAC = 0.25           # modules are paralleled below this share of the smaller module's I_cont — ASSUMED
SHIFTS = math.ceil(H_PER_DAY / ops26e.SHIFT_H)

# 3c. the pack as two modules
CELL = pd26e.BASELINE_CELL
N_STR_MAIN, N_STR_NOSE = pd.PACK["P_main"], mass.STRINGS_COMPOSED   # the composed pack (layer 1: pd.PACK["P_nose"])
N_STR = N_STR_MAIN + N_STR_NOSE                               # parallel strings of the composed set
NOSE_MODULE_C = pd.nose_module(N_STR_NOSE)                    # the composed forward module (layer 1's builder)
N_CELLS_SET = pd26e.PACK["n"] + NOSE_MODULE_C["n"]            # cells in one composed set
E_NOMINAL_SET_WH = pd26e.E_NOMINAL_WH + NOSE_MODULE_C["E_nom"]   # Wh nominal, one composed set
M_SET_KG = pd26e.PACK_MASS + NOSE_MODULE_C["m"]               # kg, main module + forward module
E_SORTIE_WH = mass.E_USABLE_COMPOSED / (1 + pd.RESERVE_FRAC)   # Wh drawn from the pack per sortie (reserve untouched)
E_MAIN_WH, E_NOSE_WH = E_SORTIE_WH * N_STR_MAIN / N_STR, E_SORTIE_WH * N_STR_NOSE / N_STR
R_MODULE_MAIN = pd.PACK_S * CELL["R_dc"] / N_STR_MAIN          # ohm
R_MODULE_NOSE = pd.PACK_S * CELL["R_dc"] / N_STR_NOSE
I_MODULE_NOSE_MAX = N_STR_NOSE * CELL["I_cont"]               # A, the smaller module's continuous rating
DV_MATCH_V = MATCH_I_FRAC * I_MODULE_NOSE_MAX * (R_MODULE_MAIN + R_MODULE_NOSE)   # V across the pack at paralleling
DV_MATCH_CELL_MV = DV_MATCH_V / pd.PACK_S * 1000.0            # mV per cell


def charge_le(E_wh, P_ch, P_str):
    """The parent's CC-CV charge with the string count a parameter (it binds pd.PACK['P']): the current is the
    smaller of the cell C-rate on P_str strings and the charger's power at V_BUS_MAX; the CV tail adds the
    parent's fraction. At P_str = the 26E's strings it IS ops26e.charge."""
    ah = E_wh / pd26e.V_BUS_NOM / ops26e.ETA_COULOMB
    I_cell = ops26e.CHARGE_C_MAX * CELL["Ah"] * P_str
    I_ch = P_ch / pd26e.V_BUS_MAX
    I = min(I_cell, I_ch)
    return dict(t=ah / I * (1 + ops26e.CV_TAIL_FRAC) * S_PER_H, I=I, E_ac=E_wh / (ops26e.ETA_COULOMB * ops26e.ETA_CHARGER),
                limited="cell C-rate" if I_cell < I_ch else "charger", E=E_wh, P_str=P_str, P_ch=P_ch)


def rotation(cycle_s, interval_s, avail):
    """Committed units and the fleet that holds them at the availability (the parent's construction)."""
    committed = cycle_s / interval_s
    return committed, math.ceil(committed / avail - 1e-9)


T_INTERVAL_S = (T_STATION_H * S_PER_H - T_HANDOVER_S) / pd.THREE_UP     # s between launches, THREE_UP continuously up
SORTIES_PER_DAY = H_PER_DAY * S_PER_H / T_INTERVAL_S
E_AC_SORTIE_WH = E_SORTIE_WH / (ops26e.ETA_COULOMB * ops26e.ETA_CHARGER)   # Wh AC to refill one sortie

OPTIONS = (("A", "swap both modules, one technician", "swap2", ops26e.CHARGER_P_W),
           ("A2", "swap both modules, two technicians", "swap2p", ops26e.CHARGER_P_W),
           ("B", "swap main, charge the forward module in place", "main_swap", ops26e.CHARGER_P_W),
           ("C", f"charge the whole {N_STR}P set in place", "in_place", ops26e.CHARGER_P_W),
           ("A2/3kW", "as A2 with the bigger charger", "swap2p", ops26e.CHARGER_P_BIG_W),
           ("C/3kW", "as C with the bigger charger", "in_place", ops26e.CHARGER_P_BIG_W))


def timeline_le(t_turn_s):
    return [("pre-flight: pack in, rail loaded, checks, umbilical", T_PREFLIGHT_S, "aircraft+pack", "ground"),
            ("launch: run-up, rail, first turn", T_LAUNCH_S, "aircraft+pack", "pack"),
            ("climb to station (covers the transit)", T_CLIMB_S, "aircraft+pack", "pack"),
            ("ON STATION", T_STATION_H * S_PER_H, "aircraft+pack", "pack"),
            ("homeward cruise at best-range speed", SORTIE_CALM["t_tr"], "aircraft+pack", "pack"),
            (f"glide-down (layer 1's {pd26e.DESCENT_RATE:.0f} m/s descent)", T_DESC_S, "aircraft+pack", "pack"),
            ("under canopy from the deployment height", DESCENT_NOM_LE["t"], "aircraft+pack", "pack"),
            ("retrieval: safe cutters, collapse, drive back", T_RETRIEVE_S, "aircraft+pack", "-"),
            ("post-landing: download, safe, power down", T_POSTLAND_S, "aircraft+pack", "pack"),
            ("turnaround (option)", t_turn_s, "aircraft", "-")]


def fleet_case(key, label, mode, P_ch):
    """One way of turning the aircraft round, priced in time, airframes, pack sets, chargers, labour."""
    c_main, c_nose = charge_le(E_MAIN_WH, P_ch, N_STR_MAIN), charge_le(E_NOSE_WH, P_ch, N_STR_NOSE)
    c_set = charge_le(E_SORTIE_WH, P_ch, N_STR)
    if mode == "swap2":
        t_turn, jobs, spare = T_TURNAROUND_S + T_FWD_SWAP_S, [c_main["t"], c_nose["t"]], True
        t_set = max(c_main["t"], c_nose["t"])
    elif mode == "swap2p":
        t_turn, jobs, spare = max(T_TURNAROUND_S, T_FWD_SWAP_S), [c_main["t"], c_nose["t"]], True
        t_set = max(c_main["t"], c_nose["t"])
    elif mode == "main_swap":
        t_turn, jobs, spare = max(T_TURNAROUND_S, T_PACK_REST_S + c_nose["t"]), [c_main["t"], c_nose["t"]], True
        t_set = c_main["t"]
    else:
        t_turn, jobs, spare = T_PACK_REST_S + c_set["t"] + T_PACK_HANDLE_S, [c_set["t"]], False
        t_set = c_set["t"]
    tl = timeline_le(t_turn)
    cycle = sum(t for _, t, _, _ in tl)
    in_ac = sum(t for _, t, occ, _ in tl if "pack" in occ)
    committed, n_ac = rotation(cycle, T_INTERVAL_S, ops26e.AVAIL_AIRCRAFT)
    if spare:
        set_cycle = in_ac + T_PACK_REST_S + t_set + T_PACK_HANDLE_S
        sets_c, n_sets = rotation(set_cycle, T_INTERVAL_S, ops26e.AVAIL_PACK)
    else:                                          # the set never leaves the airframe: one per airframe
        set_cycle, sets_c, n_sets = cycle, committed, n_ac
    n_ch = math.ceil(SORTIES_PER_DAY * sum(jobs) / (H_PER_DAY * S_PER_H * ops26e.CHARGER_DUTY) - 1e-9)
    pm = (T_PREFLIGHT_S * 2 + T_RETRIEVE_S * 2 + T_POSTLAND_S + T_TURNAROUND_S * 2 + T_PACK_HANDLE_S * 2 + T_REPACK_S
          + (T_FWD_SWAP_S if mode in ("swap2", "swap2p") else 0.0)) / S_PER_MIN        # person-min per sortie
    return dict(key=key, label=label, mode=mode, P_ch=P_ch, t_turn=t_turn, cycle=cycle, committed=committed, n_ac=n_ac,
                set_cycle=set_cycle, sets_c=sets_c, n_sets=n_sets, jobs=jobs, n_ch=n_ch, tl=tl, c_main=c_main,
                c_nose=c_nose, c_set=c_set, person_min=pm, spare=spare)


FLEET_CASES = [fleet_case(*o_) for o_ in OPTIONS]
ADOPTED = min((c for c in FLEET_CASES if c["P_ch"] == ops26e.CHARGER_P_W), key=lambda c: (c["n_ac"], c["n_sets"], c["n_ch"]))
FLEET_ADOPTED = ADOPTED
N_AC_FLEET, N_PACKS, N_CHARGERS = ADOPTED["n_ac"], ADOPTED["n_sets"], ADOPTED["n_ch"]    # airframes, composed pack SETS, chargers
T_TURN_S = ADOPTED["t_turn"]
T_AC_CYCLE_S = ADOPTED["cycle"]
CHARGE_MAIN_H, CHARGE_NOSE_H = ADOPTED["c_main"]["t"] / S_PER_H, ADOPTED["c_nose"]["t"] / S_PER_H
LAUNCHES_PER_AIRFRAME_DAY = SORTIES_PER_DAY / N_AC_FLEET            # average, the fleet shared out
LAUNCHES_PER_AIRFRAME_DAY_MAX = H_PER_DAY * S_PER_H / T_AC_CYCLE_S  # the cycle's ceiling
LAUNCHES_FLEET_DAY = SORTIES_PER_DAY
DAYS_PER_YEAR = 365.0                                              # unit conversion
LAUNCHES_PER_YEAR_AIRFRAME = LAUNCHES_PER_AIRFRAME_DAY * DAYS_PER_YEAR   # per airframe-year at the 24 h tempo

# 3d. the day: ground energy, fuel, generator, crew
PREFLIGHT_UMBILICAL_WH = pd.HOTEL_SILENT_W * T_PREFLIGHT_S / S_PER_H / ops26e.ETA_CHARGER   # Wh AC per pre-flight (EMCON-0, no cool-down)
DAY_ROWS = [("pack charging (AC, both modules)", SORTIES_PER_DAY * E_AC_SORTIE_WH),
            ("pre-flight on the umbilical (SDR core, no cool-down)", SORTIES_PER_DAY * PREFLIGHT_UMBILICAL_WH),
            ("rail compressor", SORTIES_PER_DAY * COMP_LE["E_wh"]),
            ("ground control station, 24 h", ops26e.GCS_W * H_PER_DAY)]
E_DAY_WH = sum(v for _, v in DAY_ROWS)
FUEL_DAY_L = E_DAY_WH / KJ * ops26e.GENSET_L_PER_KWH
FUEL_SORTIE_L = FUEL_DAY_L / SORTIES_PER_DAY
P_PEAK_GROUND_W = (N_CHARGERS * ADOPTED["P_ch"] / ops26e.ETA_CHARGER + ops26e.COMPRESSOR_W + ops26e.GCS_W
                   + pd.HOTEL_SILENT_W / ops26e.ETA_CHARGER)
GENSET_KVA = next((k for k in ops26e.GENSETS_KVA if k * KJ * ops26e.GENSET_LOAD_MAX >= P_PEAK_GROUND_W), None)
GENSET_KVA_MAX = max(ops26e.GENSETS_KVA)
N_GENSETS = 1 if GENSET_KVA else math.ceil(P_PEAK_GROUND_W / (GENSET_KVA_MAX * KJ * ops26e.GENSET_LOAD_MAX) - 1e-9)
GENSET_KVA_EACH = GENSET_KVA if GENSET_KVA else GENSET_KVA_MAX          # kVA of each set
GROUND_PERSON_H_DAY = ADOPTED["person_min"] * SORTIES_PER_DAY / MIN_PER_H
GROUND_CREW_DAY = math.ceil(GROUND_PERSON_H_DAY / (ops26e.SHIFT_H * CREW_UTIL) - 1e-9)   # persons across the day
GROUND_PER_SHIFT = math.ceil(GROUND_CREW_DAY / SHIFTS)
GCS_PER_SHIFT = pd.THREE_UP + 1                                      # one operator per aircraft on station + a supervisor (ASSUMED)
CREW_PER_SHIFT = GROUND_PER_SHIFT + GCS_PER_SHIFT
CREW_PER_DAY = CREW_PER_SHIFT * SHIFTS
CUTTERS_PER_DAY = SORTIES_PER_DAY * rec26e.N_CUTTERS


def rotation_report():
    _sec("3. THE THREE-UP ROTATION, THE FORWARD-MODULE QUESTION, CHARGING AND THE DAY")
    say(f"Layer 1 holds {pd.THREE_UP} aircraft up at all times: launch interval = (station time - handover) / {pd.THREE_UP}. "
        f"Station time here is the {T_STATION_H:.2f} h LEFT after trim and transit (section 2), handover "
        f"{T_HANDOVER_S / S_PER_MIN:.0f} min (the parent's): {T_INTERVAL_S / S_PER_H:.2f} h between launches, "
        f"{SORTIES_PER_DAY:.1f} sorties per 24 h. Layer 1's pd.FLEET: cycle {pd.FLEET['cycle']:.2f} h, {pd.FLEET['need']:.2f} "
        f"airframes -> {pd.FLEET['n']} (recharge {pd.T_RECHARGE_H:.1f} h ASSUMED there, no availability, transit time without "
        f"transit energy: UPSTREAM FINDING U-2).")
    print()
    say(f"PACK: {pd.PACK['S']}S{N_STR}P = {N_STR_MAIN}P main + {N_STR_NOSE}P forward module; {E_SORTIE_WH:,.0f} Wh drawn per sortie "
        f"(= {mass.E_USABLE_COMPOSED:,.0f} Wh usable / (1 + {pd.RESERVE_FRAC:.2f}): main {E_MAIN_WH:,.0f} Wh, forward {E_NOSE_WH:,.0f} Wh). "
        f"Module resistance: main {R_MODULE_MAIN * 1000:.1f} mohm, forward {R_MODULE_NOSE * 1000:.1f} mohm; the forward module is "
        f"{I_MODULE_NOSE_MAX:.0f} A continuous. Paralleling two modules inside {MATCH_I_FRAC:.0%} of that needs them matched to "
        f"{DV_MATCH_V:.2f} V = {DV_MATCH_CELL_MV:.0f} mV per cell (R-ops-LE-5).")
    print()
    print(f"  TIMELINE of the adopted option ({ADOPTED['key']}: {ADOPTED['label']})")
    print(f"  {'phase':<58}{'min':>7}{'cum h':>7}  holds")
    cum = 0.0
    for name, t, occ, _src in ADOPTED["tl"]:
        cum += t
        print(f"  {name:<58}{t / S_PER_MIN:7.1f}{cum / S_PER_H:7.2f}  {occ}")
    print()
    say(f"THE FORWARD MODULE: out and in = 2 x {sd.PANEL_FASTENERS} fasteners x {T_FASTENER_S:.0f} s + {T_MODULE_HANDLE_S:.0f} s "
        f"module + {T_PANEL_CHECK_S:.0f} s check = {T_FWD_SWAP_S / S_PER_MIN:.1f} min (ASSUMED) beside the parent's "
        f"{T_TURNAROUND_S / S_PER_MIN:.0f} min turnaround. The {M_FWD_TRAY_KG:.2f} kg tray carries the SDR core with the module "
        f"(layer 2): each swap disturbs its coax unless `install` splits it ({LAUNCHES_PER_YEAR_AIRFRAME:,.0f} mating cycles per "
        f"airframe-year at this tempo).")
    print(f"  {'option':<8}{'charger':>8}{'turn min':>9}{'cycle h':>8}{'airframes':>10}{'sets':>6}{'chargers':>9}"
          f"{'main h':>8}{'fwd h':>7}{'person-min':>11}")
    for c in FLEET_CASES:
        print(f"  {c['key']:<8}{c['P_ch'] / KJ:7.1f}k{c['t_turn'] / S_PER_MIN:9.1f}{c['cycle'] / S_PER_H:8.2f}{c['n_ac']:10d}"
              f"{c['n_sets']:6d}{c['n_ch']:9d}{c['c_main']['t'] / S_PER_H:8.2f}{c['c_nose']['t'] / S_PER_H:7.2f}{c['person_min']:11.0f}")
    for c in FLEET_CASES:
        print(f"    {c['key']:<8}{c['label']}")
    say(f"Charge current per module is the smaller of {ops26e.CHARGE_C_MAX:.1f} C on its strings and the charger's power at "
        f"{pd26e.V_BUS_MAX:.1f} V; the 18P main module needs {ops26e.CHARGE_C_MAX * CELL['Ah'] * N_STR_MAIN:.1f} A "
        f"({ops26e.CHARGE_C_MAX * CELL['Ah'] * N_STR_MAIN * pd26e.V_BUS_MAX / KJ:.2f} kW) to be cell-limited, so the field "
        f"{ops26e.CHARGER_P_W / KJ:.1f} kW charger is charger-limited on it ({ADOPTED['c_main']['t'] / S_PER_H:.2f} h) and "
        f"cell-limited on the forward module ({ADOPTED['c_nose']['t'] / S_PER_H:.2f} h at {ADOPTED['c_nose']['I']:.1f} A).")
    say(f"ADOPTED: option {ADOPTED['key']} on the field charger (fewest airframes, then sets, then chargers): "
        f"{N_AC_FLEET} airframes ({ADOPTED['committed']:.2f} committed at {ops26e.AVAIL_AIRCRAFT:.0%}), {N_PACKS} {N_STR}P pack sets "
        f"({ADOPTED['sets_c']:.2f} committed at {ops26e.AVAIL_PACK:.0%}, set cycle {ADOPTED['set_cycle'] / S_PER_H:.2f} h), "
        f"{N_CHARGERS} x {ADOPTED['P_ch'] / KJ:.1f} kW chargers. Charging in place ties each airframe up for "
        f"{(FLEET_CASES[3]['t_turn']) / S_PER_H:.2f} h and needs {FLEET_CASES[3]['n_ac']} airframes; swapping only the main "
        f"module waits on the forward module's {CHARGE_NOSE_H:.2f} h.")
    print()
    print(f"  GROUND ENERGY PER DAY (AC at the generator; {SORTIES_PER_DAY:.1f} sorties, {E_AC_SORTIE_WH / KJ:.2f} kWh AC per sortie)")
    for name, v in DAY_ROWS:
        print(f"    {name:<60}{v / KJ:8.2f} kWh")
    print(f"    {'TOTAL':<60}{E_DAY_WH / KJ:8.2f} kWh")
    say(f"FUEL: {ops26e.GENSET_L_PER_KWH:.2f} L/kWh -> {FUEL_DAY_L:.1f} L per 24 h = {FUEL_SORTIE_L:.2f} L per sortie "
        f"({FUEL_DAY_L / ops26e.JERRYCAN_L:.1f} cans); peak load {P_PEAK_GROUND_W / KJ:.2f} kW -> "
        f"{N_GENSETS} x {GENSET_KVA_EACH:.1f} kVA set{'s' if N_GENSETS > 1 else ''} at <= {ops26e.GENSET_LOAD_MAX:.0%} load"
        + (f" (no single set in the list holds it; the parent's {ops26e.N_CHARGERS} chargers fitted one)" if N_GENSETS > 1 else "") + ".")
    print(f"  RAIL AIR at the design field: {COMP_LE['V_fa'] * L_PER_M3:,.0f} L free air per launch, {COMP_LE['E_wh']:.0f} Wh, "
          f"{COMP_LE['t'] / S_PER_MIN:.1f} min at {ops26e.COMPRESSOR_FAD_LPM:.0f} L/min")
    say(f"CREW: {ADOPTED['person_min']:.0f} person-min of ground work per sortie x {SORTIES_PER_DAY:.1f} = "
        f"{GROUND_PERSON_H_DAY:.0f} person-h/day at {CREW_UTIL:.0%} on task -> {GROUND_CREW_DAY} ground crew over {SHIFTS} shifts "
        f"({GROUND_PER_SHIFT} per shift) + {GCS_PER_SHIFT} at the ground station per shift = {CREW_PER_SHIFT} per shift, "
        f"{CREW_PER_DAY} per day.")
    say(f"LAUNCHES: {LAUNCHES_FLEET_DAY:.1f} per day for the fleet = {LAUNCHES_PER_AIRFRAME_DAY:.2f} per airframe per day "
        f"(cycle ceiling {LAUNCHES_PER_AIRFRAME_DAY_MAX:.2f}), {LAUNCHES_PER_YEAR_AIRFRAME:,.0f} per airframe-year at this tempo; "
        f"{CUTTERS_PER_DAY:.0f} reefing cutters and {SORTIES_PER_DAY:.1f} canopy repacks per day (R-SD-LE-6).")


# ─────────────────────────────────────────────────────────── 4. recovery operations
X_LS_LE = FLY_VC_LE["pls"]["x"]                                    # m flown from command to line stretch, level at V_C
D_P_LE = rec26e.GEO["D_p"] * D_CANOPY_LE / rec26e.D_O                # m, inflated projected diameter (scales with D_o)
V10_REC_ROWS = (0.0, 2.0, 4.0, 6.0, 8.0, 10.0)


def dispersion_le(V10, h_deploy=None, h_field=None, m=None, S_o=None, x_ls=None):
    """The parent's touchdown dispersion at the EW mass and canopy (overridable: PARENT-API FINDING P-3): rec's
    descent, the parent's error terms."""
    h_deploy = H_DEPLOY_LE if h_deploy is None else h_deploy
    h_field = pd.FIELD_ELEV_DESIGN if h_field is None else h_field
    x_ls = X_LS_LE if x_ls is None else x_ls
    d = rec26e.descend(M_SUSP_LE if m is None else m, S_CANOPY_LE if S_o is None else S_o, h_deploy, h_field, V10)
    t = d["t"]
    s_u = ops26e.TURB_INTENSITY * V10
    terms = dict(nav=ops26e.SIGMA_NAV, wind=ops26e.SIGMA_WIND_EST * t,
                 gust=math.sqrt(2 * s_u * s_u * ops26e.T_LAGR * t), glide=ops26e.SIGMA_GLIDE * t,
                 ls=ops26e.LS_FRAC * x_ls)
    sig = math.sqrt(sum(v * v for v in terms.values()))
    return dict(sig=sig, R95=ops26e.K95_2D * sig, terms=terms, t=t, drift=d["drift"], v_td=d["v_td"])


def field_needed_le(V10, h_deploy=None, m=None, S_o=None, D_o=None, x_ls=None):
    """Side of the square field (m): the 95 % touchdown circle, the canopy downwind of it, the drag run
    before the release fires, the clearance (the parent's construction)."""
    dp = dispersion_le(V10, h_deploy, None, m, S_o, x_ls)
    drag_run = rec26e.wind_profile(ops26e.H_HANG, V10) * ops26e.RELEASE_DELAY
    D_o = D_CANOPY_LE if D_o is None else D_o
    return 2 * (dp["R95"] + D_o / 2 + ops26e.OBSTACLE_CLEAR) + drag_run, dp, drag_run


def wind_limit_for_field_le(side, h_deploy=None):
    if field_needed_le(0.0, h_deploy)[0] > side:
        return 0.0
    if field_needed_le(30.0, h_deploy)[0] <= side:
        return 30.0
    return _bisect(lambda v: side - field_needed_le(v, h_deploy)[0], 0.0, 30.0, 30)


FIELD_CALM_LE = field_needed_le(0.0)[0]                              # m, calm-day field
FIELD_AT_REC_LIMIT_LE = field_needed_le(V_LAND_WIND_LE)[0]
FIELD_REQUIRED_LE = math.ceil(FIELD_AT_REC_LIMIT_LE / ops26e.FIELD_STEP) * ops26e.FIELD_STEP   # m, side of the square field
V10_RECOVERY_LIMIT_LE = min(wind_limit_for_field_le(FIELD_REQUIRED_LE), V_LAND_WIND_LE)         # m/s at 10 m
FOOTPRINT_LIMIT_M = rec26e.footprint(M_SUSP_LE, S_CANOPY_LE, H_DEPLOY_LE, pd.FIELD_ELEV_DESIGN, V10_RECOVERY_LIMIT_LE,
                                     x_ls=X_LS_LE)["R"]               # m, rec's footprint radius at the limit
RECOVERY_SITE_AREA_HA = FIELD_REQUIRED_LE ** 2 / 1.0e4              # hectares (unit conversion m^2 -> ha)
T_BELOW_FLOOR_LE_S = H_MIN_UPSET_LE / pd26e.CLIMB_ROC_TARGET + max(0.0, H_MIN_UPSET_LE - H_DEPLOY_LE) / pd26e.DESCENT_RATE

# the canopy on the ground: the composed aircraft in wind
CD_GROUND, MU_GROUND, CREW_PULL_N = ops26e.CD_GROUND, ops26e.MU_GROUND, ops26e.CREW_PULL_N


def canopy_ground_drag_le(V10, cd=None, S_o=None, D_p=None):
    cd = CD_GROUND if cd is None else cd
    V = rec26e.wind_profile((D_P_LE if D_p is None else D_p) / 2, V10)
    return 0.5 * RHO_FIELD * V * V * cd * (S_CANOPY_LE if S_o is None else S_o)


def _wind_for_force_le(F, cd=None):
    return _bisect(lambda v: F - canopy_ground_drag_le(v, cd), 0.0, 40.0, 50)


F_SLIDE_N = MU_GROUND * MTOW_COMPOSED * G0                                    # N to slide the aircraft on grass
V10_DRAG_AIRCRAFT_LE = _wind_for_force_le(F_SLIDE_N)
V10_CREW_ONE_LE = _wind_for_force_le(CREW_PULL_N)
V10_CREW_TWO_LE = _wind_for_force_le(2 * CREW_PULL_N)

# gimbals stowed before the crew approach (R-SD-LE-11)
R_SWEEP = sd.R_OFF + pd26e.MAST_L                                    # m, mast tip radius about the gimbal axis
T_STOW_GIMBAL_S = math.pi / sd.OMEGA_SLEW + sd.T_SLEW_RAMP_MS / 1000.0   # s, a half turn at peak rate plus the ramp
V_TIP_SLEW = sd.OMEGA_SLEW * R_SWEEP                                 # m/s at the mast tip
E_SLEW_J = 0.5 * sd.I_SLEW * sd.OMEGA_SLEW ** 2                      # J, one gimbal's slew kinetic energy
STOW_MARGIN_CANOPY = DESCENT_NOM_LE["t"] / T_STOW_GIMBAL_S           # time under canopy / stow time
STOW_BEFORE_STRETCH = FLY_VC_LE["pls"]["t"] / T_STOW_GIMBAL_S        # time command -> line stretch / stow time
MAST_BELOW_BELLY_M = sd.Z_LOWEST_LE - sd.Z_MAST_TIP_DOWN             # m the unstowed (el -45 deg) mast reaches below the belly


def recovery_report():
    _sec(f"4. RECOVERY OPERATIONS — field, wind limit, {MTOW_COMPOSED:.0f} kg on the ground, gimbals stowed")
    say(f"Canopy at the EW mass: {M_SUSP_LE:.2f} kg under a {S_CANOPY_LE:.2f} m^2 ({D_CANOPY_LE:.2f} m) canopy (26E "
        f"{ops26e.M_SUSP:.2f} kg, {ops26e.S_O:.2f} m^2). rec's schedule (the frozen reefing stages) re-flown at the EW inputs: level at "
        f"V_C height lost {FLY_VC_LE['h_loss_total']:.0f} m (26E {rec26e.FLY_VC['h_loss_total']:.0f}), V_D upset "
        f"{FLY_VD_LE['h_loss_total']:.0f} m ({rec26e.FLY_VD['h_loss_total']:.0f}); with rec's margin: H_MIN_CRUISE "
        f"{H_MIN_CRUISE_LE:.0f} m, H_MIN_UPSET {H_MIN_UPSET_LE:.0f} m ({rec26e.H_MIN_UPSET:.0f}), nominal deployment "
        f"{H_DEPLOY_LE:.0f} m AGL ({ops26e.H_DEPLOY:.0f}). Design sink {V_SINK_LE:.2f} m/s (rec {rec26e.V_SINK:.2f}; the airframe's "
        f"drag area under canopy scaled by the EW polar's C_D0, {CDS_AIRCRAFT_LE:.3f} vs {rec26e.CDS_AIRCRAFT:.3f} m^2): "
        f"bag-first landing wind limit {V_LAND_WIND_LE:.2f} m/s at 10 m.")
    print()
    print(f"  {'V10 m/s':>8}{'t s':>7}{'drift m':>9}{'sigma m':>9}{'R95 m':>8}{'drag m':>8}{'field m':>9}{'v_td m/s':>10}")
    for V10 in V10_REC_ROWS:
        side, dp, dr = field_needed_le(V10)
        print(f"  {V10:8.1f}{dp['t']:7.1f}{dp['drift']:9.0f}{dp['sig']:9.1f}{dp['R95']:8.1f}{dr:8.1f}{side:9.0f}{dp['v_td']:10.2f}")
    say(f"SITE: a {FIELD_REQUIRED_LE:.0f} m square ({RECOVERY_SITE_AREA_HA:.1f} ha) holds the 95 % touchdown circle, the canopy "
        f"downwind and {ops26e.OBSTACLE_CLEAR:.0f} m of clearance up to the bag-first limit; calm-day need {FIELD_CALM_LE:.0f} m "
        f"(26E field {ops26e.FIELD_REQUIRED:.0f} m, calm {ops26e.FIELD_CALM:.0f} m). BINDING WIND LIMIT in it: V10 <= "
        f"{V10_RECOVERY_LIMIT_LE:.2f} m/s (26E {ops26e.V10_RECOVERY_LIMIT:.2f}); rec's footprint radius there {FOOTPRINT_LIMIT_M:.0f} m "
        f"(drift plus the {X_LS_LE:.0f} m flown to line stretch). Every sortie spends {T_BELOW_FLOOR_LE_S / S_PER_MIN:.1f} min below the "
        f"upset floor ({H_MIN_UPSET_LE:.0f} m AGL): launch and recovery areas are ground-risk areas for an unrecovered impact too.")
    print()
    say(f"{MTOW_COMPOSED:.0f} KG ON THE GROUND IN WIND. Mass {MTOW_COMPOSED:.2f} kg (composed) slides on grass at mu {MU_GROUND:.2f} under {F_SLIDE_N:.0f} N; the canopy "
        f"re-inflating as a sail (C_D {CD_GROUND:.2f} on {S_CANOPY_LE:.1f} m^2, ASSUMED by the parent) drags it above V10 = "
        f"{V10_DRAG_AIRCRAFT_LE:.1f} m/s. One crew member ({CREW_PULL_N:.0f} N) holds the canopy to {V10_CREW_ONE_LE:.1f} m/s, two to "
        f"{V10_CREW_TWO_LE:.1f} m/s, against a recovery limit of {V10_RECOVERY_LIMIT_LE:.1f} m/s: "
        f"{'both above it' if V10_CREW_ONE_LE >= V10_RECOVERY_LIMIT_LE else 'one is NOT enough; two are above it' if V10_CREW_TWO_LE >= V10_RECOVERY_LIMIT_LE else 'NOT held'}. "
        f"Approach from upwind and collapse by a skirt line, never the riser; the release fires {ops26e.RELEASE_DELAY:.0f} s after "
        f"touchdown, and the aircraft is NOT approached on the nose side (R-ops-LE-8).")
    print()
    say(f"GIMBALS STOWED FIRST (R-SD-LE-11). Stow = az aft, el 0: a half turn at {sd.OMEGA_SLEW} rad/s peak plus the "
        f"{sd.T_SLEW_RAMP_MS} ms ramp = {T_STOW_GIMBAL_S:.2f} s; the descent from {H_DEPLOY_LE:.0f} m is {DESCENT_NOM_LE['t']:.0f} s "
        f"({STOW_MARGIN_CANOPY:.0f}x) and command to line stretch {FLY_VC_LE['pls']['t']:.2f} s ({STOW_BEFORE_STRETCH:.2f}x): the stow "
        f"is complete under canopy but {'before' if STOW_BEFORE_STRETCH >= 1 else 'AFTER'} line stretch; an unstowed mast at el -45 deg "
        f"reaches {MAST_BELOW_BELLY_M * 1000:.0f} mm below the belly. On the ground the crew do not approach until the telemetry "
        f"shows both gimbals stowed AND the slew supply off (the {T_POSTLAND_S / S_PER_MIN:.0f} min post-landing power-down); until "
        f"then the keep-out is the sweep disc, radius {R_SWEEP:.3f} m about each pylon (tip {V_TIP_SLEW:.2f} m/s, "
        f"{E_SLEW_J * 1000:.0f} mJ per gimbal: a bruise, not a fracture; the radiated-field rule of section 5 is larger).")


# ───────────────────────────────────────────────────────── 5. ground-crew hazards
# 5a. the composed set and its two modules. The parent's runaway model: heat = TR_HEAT x nominal energy, released as a
# propagating front at a fixed time per cell (T_TR_PACK_S over the 26E pack's cells), so the mean power is set by
# the cell and the DURATION by the cell count.
T_TR_CELL_S = ops26e.T_TR_PACK_S / pd26e.PACK["n"]                  # s per cell, the parent's front
Q_IGNITE, Q_ESCAPE, Q_CONTINUOUS = ops26e.Q_IGNITE, ops26e.Q_ESCAPE, ops26e.Q_CONTINUOUS
TR_CASES = []
for _lbl, _n, _E in ((f"{N_STR}P set (both modules)", N_CELLS_SET, E_NOMINAL_SET_WH),
                     (f"main module {N_STR_MAIN}P", N_STR_MAIN * pd.PACK_S, N_STR_MAIN * pd.PACK_S * CELL["Wh"]),
                     (f"forward module {N_STR_NOSE}P", NOSE_MODULE_C["n"], NOSE_MODULE_C["E_nom"])):
    _E_kj = _E * ops26e.TR_HEAT_KJ_PER_WH
    _T = T_TR_CELL_S * _n
    _Q = _E_kj / _T
    TR_CASES.append(dict(label=_lbl, n=_n, E_nom=_E, E_kJ=_E_kj, T=_T, Q=_Q,
                         r_ign=ops26e.radiant_distance(Q_IGNITE, _Q), r_esc=ops26e.radiant_distance(Q_ESCAPE, _Q),
                         r_con=ops26e.radiant_distance(Q_CONTINUOUS, _Q), E_rad=ops26e.CHI_RAD * _E_kj))
TR_SET, TR_MAIN, TR_NOSE = TR_CASES
E_TR_KJ_LE = TR_SET["E_kJ"]                                          # kJ of heat in a full-set runaway
T_TR_SET_S = TR_SET["T"]                                             # s, propagation across the set
R_IGNITE_LE, R_ESCAPE_LE, R_CONTINUOUS_LE = TR_SET["r_ign"], TR_SET["r_esc"], TR_SET["r_con"]   # m
R_NOSE_ESCAPE = TR_NOSE["r_esc"]                                     # m from the forward module at the escape level
SEP_STORAGE_LE = max(ops26e.NFPA855_SPACING, R_IGNITE_LE)            # m between storage groups
R_QUARANTINE_LE = max(R_CONTINUOUS_LE, ops26e.QUARANTINE_FLOOR)      # m
SETS_PER_GROUP = int(ops26e.NFPA855_GROUP_KWH * KJ // E_NOMINAL_SET_WH)  # composed sets per 50 kWh storage group
GROUPS_NEEDED = math.ceil(N_PACKS / SETS_PER_GROUP)
GAS_CELL_L = CELL["Ah"] * ops26e.GAS_L_PER_AH
GAS_SET_L, GAS_NOSE_L = GAS_CELL_L * N_CELLS_SET, GAS_CELL_L * NOSE_MODULE_C["n"]
LFL_FRAC_BOX_SET = GAS_SET_L / L_PER_M3 / ops26e.VEHICLE_BOX_M3 / ops26e.LFL_VENT     # x LFL, one set in the load box
V_NOSE_COMPARTMENT = math.pi / 4 * pd26e.D_POD_EQ ** 2 * sd.X_KEEL_BULKHEAD            # m^3, an UPPER bound: the max section to the bulkhead
GAS_TO_COMPARTMENT = GAS_NOSE_L / L_PER_M3 / V_NOSE_COMPARTMENT                      # vent gas volume / compartment volume
CD_VENT_ORIFICE = 0.6        # discharge coefficient of a sharp vent opening — ASSUMED (handbook orifice)
T_VENT_GAS_K = 600.0         # K, vent gas temperature as it leaves the cells — ASSUMED (the 1.5 L/Ah is at ambient)
RHO_VENT_GAS = ops26e.p_ambient(pd.FIELD_ELEV_DESIGN) / (rec26e.R_AIR * T_VENT_GAS_K)    # kg/m^3 at the design field
Q_VENT_NOSE_M3S = GAS_CELL_L / L_PER_M3 / T_TR_CELL_S * T_VENT_GAS_K / pd26e.isa(pd.FIELD_ELEV_DESIGN)[1]   # m^3/s hot gas, one cell per front step
A_VENT_NOSE_M2 = Q_VENT_NOSE_M3S / (CD_VENT_ORIFICE * math.sqrt(2 * sd.P_PANEL_LIM / RHO_VENT_GAS))   # m^2 to hold the closure panel's limit load
A_VENT_NOSE_CM2 = A_VENT_NOSE_M2 * 1.0e4                                                    # cm^2 (unit conversion)
M_FWD_MODULE_ON_NOSE_G = sd.M_FWD_TRAY                                                    # kg, the tray/module row layer 2 sizes the joint for

# 5b. radio-frequency off-distance: a DISTANCE scale only (free-space inverse square), never a transmitter model
S_RF_FLOOR_W_M2 = 2.0        # W/m^2 — ICNIRP 1998 general-public reference level, the lowest over 10 MHz-300 GHz (CITED)
RF_OFF_M_PER_SQRT_W = 1.0 / math.sqrt(4 * math.pi * S_RF_FLOOR_W_M2)   # m per sqrt(W emitted), far field
RF_PEAK_MAST_W_F7A = 10.0    # W RF peak per mast — CITED F.7A (layer 1's P_MAST_ELEC_W is its wall-plug equivalent)


def rf_off_distance_m(P_emit_W):
    """Free-space distance (m) at which the power density of an emitter of P_emit_W (the CITED emitted power the
    integrator supplies) falls to the floor level: r = sqrt(P / (4 pi S)). A DISTANCE only; far field only."""
    return RF_OFF_M_PER_SQRT_W * math.sqrt(P_emit_W)


RF_OFF_REF_MAST_M = rf_off_distance_m(RF_PEAK_MAST_W_F7A)            # m, one mast at F.7A's peak RF power: a FLOOR
RF_CREW_FLOOR_M = max(RF_OFF_REF_MAST_M, R_SWEEP)                    # m, nothing smaller is ever the crew distance

# 5c. the propeller at the rail run-up and the pyrotechnics: the frame's, unchanged
R_FRAG_LE, TH_FRAG_LE = ops26e.R_FRAG, ops26e.TH_FRAG
X_FWD_OF_DISC = ops26e.X_FWD_OF_DISC
N_CUTTERS_LE = rec26e.N_CUTTERS
CUTTER_STOCK_LE = math.ceil(CUTTERS_PER_DAY * ops26e.STOCK_DAYS)


def hazards_report():
    _sec(f"5. GROUND-CREW HAZARDS — the {N_STR}P set, forward module, RF off-distance, propeller, cutters")
    say(f"5a THERMAL RUNAWAY (the parent's front model: {ops26e.TR_HEAT_KJ_PER_WH:.1f} kJ/Wh, {T_TR_CELL_S:.2f} s per cell, "
        f"radiated fraction {ops26e.CHI_RAD:.2f}, point source; r in m at {Q_IGNITE:.1f} / {Q_ESCAPE:.1f} / {Q_CONTINUOUS:.1f} kW/m^2)")
    print(f"  {'case':<24}{'cells':>6}{'heat MJ':>9}{'burn s':>8}{'mean kW':>9}{'r ign':>8}{'r esc':>7}{'r cont':>8}")
    for c in TR_CASES:
        print(f"  {c['label']:<24}{c['n']:6d}{c['E_kJ'] / KJ:9.2f}{c['T']:8.0f}{c['Q']:9.1f}{c['r_ign']:8.2f}{c['r_esc']:7.2f}"
              f"{c['r_con']:8.2f}")
    say(f"The mean power is a property of the cell ({TR_SET['Q']:.1f} kW), so the distances do not grow with the {N_STR}P set "
        f"(26E {ops26e.R_ESCAPE:.2f} m escape, {ops26e.R_CONTINUOUS:.2f} m continuous); the DURATION does: {T_TR_SET_S:.0f} s for "
        f"the set against the 26E's {ops26e.T_TR_PACK_S:.0f} s, the total heat {E_TR_KJ_LE / KJ:.1f} MJ against "
        f"{ops26e.E_TR_KJ / KJ:.1f} MJ. THE FORWARD MODULE sits in the nose well, {NOSE_MODULE_C['m']:.2f} kg of cells under a "
        f"flush panel, in the place the crew's hands go (nose skid, pitot, carrying). It burns {TR_NOSE['T']:.0f} s and "
        f"releases {TR_NOSE['E_kJ'] / KJ:.1f} MJ; inside {R_NOSE_ESCAPE:.2f} m of it escape is the only action. Nobody works within "
        f"{R_CONTINUOUS_LE:.1f} m of the nose from landing until the post-landing check has read the module's voltage and "
        f"temperature, and a landing above {sd.PACK_G_LAND:.0f} g, any module fault or swelling sends the aircraft to the quarantine "
        f"ring ({R_QUARANTINE_LE:.1f} m) for {ops26e.T_QUARANTINE_MIN:.0f} min (R-ops-LE-9).")
    say(f"VENTING. {GAS_CELL_L:.1f} L of gas per cell ({ops26e.GAS_L_PER_AH:.1f} L/Ah): the forward module's {NOSE_MODULE_C['n']} cells "
        f"give {GAS_NOSE_L:.0f} L = {GAS_TO_COMPARTMENT:.0f}x the volume of the nose compartment (at most {V_NOSE_COMPARTMENT * L_PER_M3:.0f} L: "
        f"the pod's maximum section to the {sd.X_KEEL_BULKHEAD:.2f} m bulkhead). The closure panel is proven to {sd.P_PANEL_ULT:.0f} Pa "
        f"({sd.P_PANEL_LIM:.0f} Pa limit): at one cell per {T_TR_CELL_S:.2f} s the hot gas ({T_VENT_GAS_K:.0f} K, ASSUMED) "
        f"flows {Q_VENT_NOSE_M3S * L_PER_M3:.0f} L/s, and holding the limit load takes a vent of {A_VENT_NOSE_CM2:.0f} cm^2 "
        f"(C_D {CD_VENT_ORIFICE:.1f} ASSUMED) leading outboard and aft, not into the pod and not toward a hand on the nose "
        f"(R-ops-LE-10). A whole {N_STR}P set ({GAS_SET_L / L_PER_M3:.2f} m^3) in a {ops26e.VEHICLE_BOX_M3:.1f} m^3 load box is "
        f"{LFL_FRAC_BOX_SET:.1f}x the lower flammability limit: sets ride in a vented box.")
    say(f"STORAGE. Groups of <= {SETS_PER_GROUP} sets ({ops26e.NFPA855_GROUP_KWH:.0f} kWh, NFPA 855 CITED by the parent), "
        f"{SEP_STORAGE_LE:.2f} m apart (the larger of {ops26e.NFPA855_SPACING:.3f} m and the {R_IGNITE_LE:.2f} m ignition "
        f"distance), at {ops26e.SOC_STORE:.0%} state of charge; {N_PACKS} sets need {GROUPS_NEEDED} group{'s' if GROUPS_NEEDED != 1 else ''}. A set is "
        f"{pd26e.PACK_MASS:.2f} kg + {NOSE_MODULE_C['m']:.2f} kg: two-person lift for the main module "
        f"({ops26e.MAN_LIFT_CLOSE:.0f} kg close-to-body reference), one for the forward module.")
    print()
    print("  5b RF OFF-DISTANCE — a distance scale from a CITED emitted power; no transmitter is modelled")
    say(f"Free-space inverse square: r = sqrt(P / (4 pi S)) with S the {S_RF_FLOOR_W_M2:.0f} W/m^2 general-public reference level "
        f"(ICNIRP 1998, the lowest over 10 MHz-300 GHz: CITED, band-independent), i.e. {RF_OFF_M_PER_SQRT_W:.3f} m per square root "
        f"of the emitted power in watts, far field. The emitted power is the integrator's CITED figure; this file does not "
        f"derive it. REFERENCE ROW, a floor and NOT the crew distance: one mast at F.7A's {RF_PEAK_MAST_W_F7A:.0f} W RF peak "
        f"gives {RF_OFF_REF_MAST_M:.2f} m; with the mast sweep radius {R_SWEEP:.2f} m the crew distance is never below "
        f"{RF_CREW_FLOOR_M:.2f} m.")
    say("Crew rule (hardware owned by `pay`: INTERLOCKS): on the ground and on the rail the transmit path is inhibited by "
        "weight-on-shoe and the crew key; nobody is inside the integrator's off-distance of a mast until the key is out and the "
        "EMCON-0 line is read back on the ground station; after landing the same, before the sweep disc of section 4 is entered.")
    print()
    f = ops26e.FRAG
    say(f"5c PROPELLER AT THE RAIL RUN-UP (the frame's pusher, unchanged): a released blade ({f['m'] * KJ:.0f} g) leaves at "
        f"{f['v']:.0f} m/s with {f['KE']:.0f} J, range {R_FRAG_LE:.0f} m at {TH_FRAG_LE:.0f} deg; keep-out {R_FRAG_LE:.0f} m within +/-"
        f"{ops26e.PLANE_SECTOR_DEG:.0f} deg of the disc plane, the launch panel {ops26e.LAUNCH_PANEL_Y:.0f} m abeam and >= "
        f"{X_FWD_OF_DISC:.2f} m forward of the disc.")
    say(f"5d CUTTERS AND VESSELS: {N_CUTTERS_LE} cutters per recovery, {CUTTERS_PER_DAY:.0f} per day, {CUTTER_STOCK_LE} held for "
        f"{ops26e.STOCK_DAYS} days; rail reservoir {ops26e.V_RES * L_PER_M3:.0f} L at {ops26e.P_WORK_MAX_BARG:.0f} bar PS = "
        f"{ops26e.PSV_BAR_L:,.0f} bar L, Brode {ops26e.E_BRODE_MAX / KJ:.0f} kJ at PS, {E_BRODE_CORNER / KJ:.0f} kJ at the corner "
        f"charge.")


# ─────────────────────────────────────── 6. what operations change in the aircraft (mass rows)
UMBILICAL_MASS = ops26e.UMBILICAL_MASS                 # kg, ground-power umbilical connector + pigtail (the parent's figure)
HARNESS_ROW = next(r for r in pd.MASS_ITEMS if r[0].startswith(ops26e.HARNESS_ROW_PREFIX))
SHOE_ROW = next(r for r in pd.MASS_ITEMS if r[0].startswith(ops26e.SHOE_ROW_PREFIX))
PANEL_ROW = next(r for r in pd.MASS_ITEMS if r[0].startswith("turret-well closure"))
DELTA_HARNESS = UMBILICAL_MASS - ops26e.UMBILICAL_IN_PD     # kg this file adds to pd's `harness` row: it already carries it
DELTA_SHOE = 0.0 * SHOE_ROW[1]                              # kg: the shoe stands (forward and uplift cases covered)
DELTA_PANEL_VENT = 0.0 * PANEL_ROW[1]                       # kg: the nose vent is a cut-out in the closure panel's estimate
MASS_DELTAS = [(HARNESS_ROW[0], HARNESS_ROW[1], pd.MASS_BASIS[HARNESS_ROW[0]], DELTA_HARNESS),
               (SHOE_ROW[0], SHOE_ROW[1], pd.MASS_BASIS[SHOE_ROW[0]], DELTA_SHOE),
               (PANEL_ROW[0], PANEL_ROW[1], pd.MASS_BASIS[PANEL_ROW[0]], DELTA_PANEL_VENT)]
DELTA_MASS_TOTAL_KG = sum(d for *_, d in MASS_DELTAS)             # kg: operations adds no mass to the aircraft


def aircraft_report():
    _sec("6. WHAT OPERATIONS CHANGE IN THE AIRCRAFT — mass rows, loads on the shoe")
    print(f"  {'pd.MASS_ITEMS row':<30}{'kg':>7}{'ops delta kg':>13}   pd.MASS_BASIS")
    for name, kg, basis, d in MASS_DELTAS:
        print(f"  {name[:29]:<30}{kg:7.3f}{d:13.3f}   {basis}")
    say(f"Operations add {DELTA_MASS_TOTAL_KG:.3f} kg. The {UMBILICAL_MASS:.3f} kg ground-power umbilical is already inside the "
        f"kept harness row; the shoe carries the corner peak {N_X_PEAK_CORNER:.3f} g "
        f"({P_SHOE_FWD_ULT:,.0f} N ult against layer 2's {sd.P_SHOE_ULT_LE:,.0f} N: "
        f"{'covered' if SHOE_COVERED else 'NOT covered'}) and the latch's side/vertical load; the nose vent of "
        f"{A_VENT_NOSE_CM2:.0f} cm^2 is a cut-out in the closure panel layer 1 already prices. What ops REQUIRE of other modules, "
        f"mass-free here: the shoe-switch and the radio-frequency inhibit key (`pay`), the stow and nose-temperature read-back "
        f"(`pay`/`sys`), a quick-release for the forward module that leaves the SDR core and its coax in the tray if the swap is "
        f"adopted ({M_FWD_TRAY_KG:.2f} kg tray with the core, one-person lift under the {ops26e.MAN_LIFT_REACH:.0f} kg arm's-length "
        f"reference: {'inside' if M_FWD_TRAY_KG <= ops26e.MAN_LIFT_REACH else 'OVER'}) (`install`).")


M_FWD_TRAY_KG = sd.M_FWD_TRAY                                # kg, module + SDR core on its tray (layer 2)

# ─────────────────────────────────────────────────────────── 7. delta against the 26E


def _row(q, a, b, cause):
    return (q, a, b, cause)


DELTA_ROWS = [
    _row("reservoir pressure, corner, bar(g)", ops26e.P0_CORNER_G / PA_PER_BAR, P0_CORNER_G / PA_PER_BAR,
         f"mass {ops26e.MTOW:.2f} -> {MTOW_COMPOSED:.2f}"),
    _row("reservoir pressure, design field, bar(g)", ops26e.P0_DESIGN_G / PA_PER_BAR, P0_DESIGN_G / PA_PER_BAR, "mass"),
    _row("reservoir pressure, sea level, bar(g)", ops26e.P0_SL_G / PA_PER_BAR, P0_SL_G / PA_PER_BAR, "mass"),
    _row("peak rail g, corner", ops26e.N_X_PEAK_CORNER, N_X_PEAK_CORNER, "mass"),
    _row("g margin to CAT_G_MAX, corner, g", CAT_G_MAX - ops26e.N_X_PEAK_CORNER, N_X_MARGIN_CORNER, "mass"),
    _row("DA ceiling, g gate, standard day, m", ops26e.LIMITS_ISA["g"][1], DA_G_CEILING_ISA, "mass"),
    _row(f"DA ceiling, g gate, +{pd.DT_HOT:.0f} K day, m", ops26e.LIMITS_HOT["g"][1], DA_G_CEILING_HOT, "mass"),
    _row("launch limit, hot-day field elev, m", ops26e.H_LAUNCH_LIMIT_HOT, H_LAUNCH_LIMIT_HOT, "mass"),
    _row("max tailwind at the corner, m/s", TAILWIND_MAX_CORNER_26E, TAILWIND_MAX_CORNER, "mass"),
    _row("crosswind limit at the corner, m/s", ops26e.XWIND_LIMIT_CORNER, XWIND_LIMIT_CORNER, "V_exit"),
    _row("latch hold-down at the ceiling, N", ops26e.HOLD_DOWN_N, HOLD_DOWN_N, "mass"),
    _row("station time per sortie, h (26E: req)", pd26e.T_ONSTATION_REQ, T_STATION_H, f"{N_STR}P, {pd.H_AGL_STATION:,.0f} m AGL"),
    _row("energy drawn per sortie, Wh", ops26e.E_SORTIE_WH, E_SORTIE_WH, f"{N_STR}P pack"),
    _row("dead-stick glide range, km", pd26e.glide()[1] / KJ, GLIDE_STILL_M / KJ, "station height"),
    _row("launch interval, h", ops26e.T_INTERVAL_S / S_PER_H, T_INTERVAL_S / S_PER_H, f"3-up, {T_STATION_H:.2f} h"),
    _row("sorties per 24 h", ops26e.SORTIES_PER_DAY, SORTIES_PER_DAY, "3-up"),
    _row("aircraft cycle, h", ops26e.T_AC_CYCLE_S / S_PER_H, T_AC_CYCLE_S / S_PER_H, "longer sortie"),
    _row("turnaround, min", ops26e.T_TURNAROUND_S / S_PER_MIN, T_TURN_S / S_PER_MIN, "fwd module swap"),
    _row("airframes", ops26e.N_AC_FLEET, N_AC_FLEET, "3-up, cycle"),
    _row("pack sets", ops26e.N_PACKS, N_PACKS, "set cycle, charge"),
    _row("charge time, main / pack, h", ops26e.CHG["t"] / S_PER_H, CHARGE_MAIN_H, f"{N_STR_MAIN}P, {E_MAIN_WH:,.0f} Wh"),
    _row("chargers (field class)", ops26e.N_CHARGERS, N_CHARGERS, "2 jobs / sortie"),
    _row("ground energy per 24 h, kWh", ops26e.E_DAY_WH / KJ, E_DAY_WH / KJ, "charge, no cryo"),
    _row("fuel per 24 h, L", ops26e.FUEL_DAY_L, FUEL_DAY_L, "charge energy"),
    _row("generator capacity, kVA", ops26e.GENSET_KVA, N_GENSETS * GENSET_KVA_EACH, "chargers"),
    _row("crew per 24 h", ops26e.CREW_PER_DAY, CREW_PER_DAY, "3 up, labour"),
    _row("recovery field side, m", ops26e.FIELD_REQUIRED, FIELD_REQUIRED_LE, "canopy, mass"),
    _row("recovery wind limit V10, m/s", ops26e.V10_RECOVERY_LIMIT, V10_RECOVERY_LIMIT_LE, "sink"),
    _row("nominal deployment height, m AGL", ops26e.H_DEPLOY, H_DEPLOY_LE, "rec schedule"),
    _row("upset floor, m AGL", ops26e.H_MIN_UPSET, H_MIN_UPSET_LE, "rec schedule"),
    _row("runaway heat, full pack, MJ", ops26e.E_TR_KJ / KJ, E_TR_KJ_LE / KJ, f"{N_CELLS_SET} cells"),
    _row("runaway burn time, s", ops26e.T_TR_PACK_S, T_TR_SET_S, f"{N_CELLS_SET} cells"),
    _row("escape distance, m", ops26e.R_ESCAPE, R_ESCAPE_LE, "per-cell power"),
    _row("umbilical delta on harness row, kg", ops26e.DELTA_HARNESS, DELTA_HARNESS, "kept row"),
]


def _fmt(v, w):
    if isinstance(v, int):
        return f"{v:{w}d}"
    if abs(v) >= 1000:
        return f"{v:{w},.0f}"
    if abs(v) >= 100:
        return f"{v:{w}.1f}"
    if abs(v) >= 10:
        return f"{v:{w}.2f}"
    return f"{v:{w}.3f}"


def delta_report():
    _sec("7. DELTA AGAINST THE 26E — every quantity, 26E live from fischer26e_ops, 26E-LE, cause")
    print(f"  {'quantity':<40}{'26E (frozen)':>12}{'26E-LE':>10}{'delta':>10}   cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name[:39]:<40}{_fmt(a, 12)}{_fmt(b, 10)}{_fmt(b - a, 10)}   {cause}")
    say("COMMON: the rail, cylinder, reservoir, carriage, charger class, generator list, procedure times, runaway model and "
        f"reefing hardware. CHANGED: everything above that moves with the mass, the {N_STR}P pack, the 3-up tempo, the stand-off "
        "station and the missing cryocooler.")


# ───────────────────────────────────────────── 8. requirements issued
REQUIREMENTS = [
    ("R-ops-LE-1", f"Launcher: reservoir set per field from the table (corner {P0_CORNER_G / PA_PER_BAR:.2f} bar(g) for "
                   f"{V_EXIT_CORNER:.2f} m/s exit, <= the {P_DESIGN_LINE_G / PA_PER_BAR:.1f} bar design line); measured peak "
                   f"carriage g <= {CAT_G_MAX:.1f} g at the corner (computed {N_X_PEAK_CORNER:.3f} g, margin "
                   f"{N_X_MARGIN_CORNER:+.3f} g). Acceptance: instrumented launch at the corner within 3 % of the computed g."),
    ("R-ops-LE-2", f"Wind on the rail: head into the wind; the mean TAILWIND component never exceeds {TAILWIND_MAX_CORNER:.2f} m/s "
                   f"at the corner ({TAILWIND_MAX_DESIGN:.2f} m/s at the design field); crosswind limit {XWIND_LIMIT:.2f} m/s at sea "
                   f"level ({XWIND_LIMIT_CORNER:.2f} at the corner), so the rail axis is within the heading table's angle of the "
                   f"mean wind (+/- {HEADING_ROWS[1][1]:.0f} deg at {HEADING_ROWS[1][0]:.0f} m/s)."),
    ("R-ops-LE-3", f"Density-altitude ceiling for launch: {DA_CEILING_ISA:,.0f} m standard day, {DA_CEILING_HOT:,.0f} m on a "
                   f"+{pd.DT_HOT:.0f} K day ({H_LAUNCH_LIMIT_HOT:,.0f} m field elevation); no launch above either. Acceptance: "
                   f"the g gate holds at the ceiling on a pressure-instrumented rail."),
    ("R-ops-LE-4", f"Stand-off sortie: plan {T_STATION_H:.2f} h on station (calm; {T_STATION_WORST_H:.2f} h in "
                   f"{W_TRANSIT[-1]:.0f} m/s); climb covers the {pd.TRANSIT_KM:.0f} km transit; hold the band at wind below "
                   f"{W_HOLD_M_S:.0f} m/s; on a lost-power event glide directly away from the FLOT ({GLIDE_STILL_M / KJ:.1f} km "
                   f"still air; reaches the site below {GLIDE_HOME_WIND_M_S:.1f} m/s headwind); never deploy at the station above "
                   f"V10 {V10_CHUTE_FLOT:.1f} m/s toward the FLOT."),
    ("R-ops-LE-5", f"Modules are paralleled only matched to {DV_MATCH_CELL_MV:.0f} mV per cell ({DV_MATCH_V:.2f} V on the pack); "
                   f"each module's BMS read before it is seated. `pay`/`sys` carry the read-back."),
    ("R-ops-LE-6", f"Rotation for {pd.THREE_UP}-up 24 h cover (option {ADOPTED['key']}, {T_TURN_S / S_PER_MIN:.0f} min turn): "
                   f"{N_AC_FLEET} airframes, {N_PACKS} {N_STR}P pack sets, {N_CHARGERS} x {ADOPTED['P_ch'] / KJ:.1f} kW chargers, "
                   f"{N_GENSETS} x {GENSET_KVA_EACH:.0f} kVA, {FUEL_DAY_L:.0f} L petrol per 24 h, {CREW_PER_DAY} crew per 24 h. "
                   f"Charging in place needs {FLEET_CASES[3]['n_ac']} airframes and is not adopted."),
    ("R-ops-LE-7", f"Recovery site {FIELD_REQUIRED_LE:.0f} m square, V10 <= {V10_RECOVERY_LIMIT_LE:.1f} m/s, deployment >= "
                   f"{H_DEPLOY_LE:.0f} m AGL level, {H_MIN_UPSET_LE:.0f} m AGL upset floor, "
                   f"{ops26e.OBSTACLE_CLEAR:.0f} m clearance to obstacles."),
    ("R-ops-LE-8", f"After landing: both gimbals stowed ({T_STOW_GIMBAL_S:.1f} s) and the slew supply off before anyone is within "
                   f"{R_SWEEP:.2f} m of a pylon; approach from upwind to the tail side, never the nose side; one person holds "
                   f"the canopy below {V10_CREW_ONE_LE:.0f} m/s, two above."),
    ("R-ops-LE-9", f"Forward module: nobody within {R_CONTINUOUS_LE:.1f} m of the nose until the post-landing check reads its "
                   f"voltage and temperature; a landing above {sd.PACK_G_LAND:.0f} g or any fault goes to the {R_QUARANTINE_LE:.0f} m "
                   f"ring for {ops26e.T_QUARANTINE_MIN:.0f} min."),
    ("R-ops-LE-10", f"Nose-compartment vent >= {A_VENT_NOSE_CM2:.0f} cm^2 outboard and aft, holding the closure panel below its "
                    f"{sd.P_PANEL_LIM:.0f} Pa limit at {Q_VENT_NOSE_M3S * L_PER_M3:.0f} L/s of hot gas. Acceptance: blow-down test "
                    f"at that flow with the panel's pressure read."),
    ("R-ops-LE-11", f"Radio-frequency off-distance: r = {RF_OFF_M_PER_SQRT_W:.3f} m x sqrt(P_emit in W) from the CITED emitted power "
                    f"the integrator supplies; a floor of {RF_CREW_FLOOR_M:.2f} m (one mast at F.7A's {RF_PEAK_MAST_W_F7A:.0f} W) "
                    f"is not the crew distance. Transmit inhibited on shoe and rail (weight-on-shoe + crew key: `pay`)."),
    ("R-ops-LE-12", f"Storage and transport: groups of <= {SETS_PER_GROUP} sets, {SEP_STORAGE_LE:.2f} m apart, {ops26e.SOC_STORE:.0%} "
                    f"state of charge, in a vented box (a set vents {LFL_FRAC_BOX_SET:.0f}x the LFL of a {ops26e.VEHICLE_BOX_M3:.0f} m^3 box)."),
    ("R-ops-LE-13", f"Launch count for R-SD-LE-6: {LAUNCHES_FLEET_DAY:.1f} per day for the fleet, {LAUNCHES_PER_AIRFRAME_DAY:.2f} per "
                    f"airframe per day ({LAUNCHES_PER_YEAR_AIRFRAME:,.0f} per airframe-year); peak g spectrum {N_X_PEAK_SL:.2f} to "
                    f"{N_X_PEAK_MAX:.2f} g by field. `install` fatigues the tray on it."),
    ("R-ops-LE-14", f"Propeller keep-out {R_FRAG_LE:.0f} m within +/-{ops26e.PLANE_SECTOR_DEG:.0f} deg of the disc plane at run-up "
                    f"(the frame's, unchanged); cutter stock {CUTTER_STOCK_LE} for {ops26e.STOCK_DAYS} days."),
]


def requirements_report():
    _sec("8. REQUIREMENTS ISSUED BY THIS MODULE (R-ops-LE-n) — each with its acceptance number")
    for rid, text in REQUIREMENTS:
        line = f"  {rid:<13}"
        for w_ in text.split():
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 16 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)
    say("The parent's R-OPS-6 (field), 7, 8, 9, 11, 12, 13, 14, 15 and 16 (icing) stand on the common parts; R-OPS-1 to 5 are "
        "superseded by R-ops-LE-1 to 4 at the EW mass.")


# ───────────────────────────────────────────── 9. findings
PARENT_API_FINDINGS = [
    ("P-1", "fischer26e_ops.launch_limits, _g_margin, _p_margin, _grad_margin",
     "call launch_on / launch_point at the module's MTOW", "launch_limits_le(dT, m) on ops26e._bisect_h and launch_on(m=)"),
    ("P-2", "fischer26e_ops.hold_down, W_UPLIFT_ZERO, HOLD_DOWN_N", "MTOW", "hold_down_le(W, m=)"),
    ("P-3", "fischer26e_ops.dispersion, field_needed, wind_limit_for_field, descent, canopy_ground_drag",
     "M_SUSP, S_O, D_O, D_P, H_DEPLOY, X_LINE_STRETCH", "dispersion_le / field_needed_le / canopy_ground_drag_le with overrides"),
    ("P-4", "fischer26e_rec.fly_schedule", "the 26E canopy's STAGES and DELAYS (absolute drag areas)",
     f"called at the EW mass and canopy with those stages; rec's design_schedule would regenerate them (the stage fit is for {rec26e.S_O:.2f} m^2)"),
    ("P-5", "fischer26e_ops.charge", "pd.PACK['P'] (the 26E's 18 strings)", "charge_le(E, P_ch, P_str)"),
    ("P-6", "fischer26e_ops.sortie_energy, timeline, day_energy and the fleet block",
     "pd26e.MISSION['E_use'], T_ONSTATION_REQ, the cryocooler cool-down, import-time results",
     "E_SORTIE_WH from mass.E_USABLE_COMPOSED, timeline_le, fleet_case, rotation()"),
    ("P-7", "fischer26e_ops.transit_power, best_range_speed, station_after_transit, radius_for_station",
     f"pd26e's polar, RHO_CR/MU_CR at {pd26e.CRUISE_ALT:,.0f} m and the 26E's E_STATION_AVAIL", "p_level_w, best_range_speed, sortie_case"),
    ("P-8", "fischer26e_rec.sink_speed / descend", "CDS_AIRCRAFT (the 26E polar's drag area)",
     "CDS_AIRCRAFT_LE scaled by the EW polar's C_D0; rec.descend itself still uses the 26E's"),
    ("P-9", "fischer26e_ops.E_TR_KJ, Q_TR_KW, R_IGNITE, R_ESCAPE, R_CONTINUOUS, GAS_PACK_L", "pd.E_NOMINAL_WH, pd.PACK['n']",
     "TR_CASES per cell count, radiant_distance(q, Q_kw=) called per case"),
]
UPSTREAM_FINDINGS = [
    ("U-1", "pd.T_ONSTATION", f"{pd.T_ONSTATION:.2f} h", f"{T_STATION_H:.2f} h",
     f"Layer 1 takes zero radius, no trim drag and its {pd.PACK['P']}P fit: sd.DT_TRIM_H {sd.DT_TRIM_H * 60:+.1f} min, the composed "
     f"aircraft ({N_STR}P, {T_STATION_LEVEL_H:.2f} h at zero radius, {T_STATION_COMPOSED_H:.2f} h booked on the racetrack) and the {E_TRANSIT_WH:.0f} Wh homeward cruise are not in it"),
    ("U-2", "pd.FLEET['n']", f"{pd.FLEET['n']} airframes", f"{N_AC_FLEET} airframes",
     f"cycle {pd.FLEET['cycle']:.2f} h vs {T_AC_CYCLE_S / S_PER_H:.2f} h; no availability; recharge {pd.T_RECHARGE_H:.1f} h ASSUMED vs a "
     f"{CHARGE_MAIN_H:.2f} h charge of the main module (the turn is the module swap, {T_TURN_S / S_PER_MIN:.0f} min)"),
    ("U-3", "pd.peak_rail_g at sea level", f"{LAUNCH_ROWS[0]['n_rule']:.3f} g", f"{N_X_PEAK_SL:.3f} g",
     f"Layer 1's peak/mean rule is {LAUNCH_ROWS[0]['n_rule'] / N_X_PEAK_SL - 1:+.1%} low at sea level; at the corner "
     f"{LAUNCH_ROWS[2]['n_rule']:.3f} vs {N_X_PEAK_CORNER:.3f} g agree"),
    ("U-4", "sd.XWIND_MET", f"{XWIND_MET}", f"limit {XWIND_LIMIT:.2f} m/s vs {XWIND_REQ:.0f}",
     "The fins' crosswind requirement is NOT met, as on the 26E: the rail heading rule of R-ops-LE-2 is the mitigation"),
    ("U-5", "sd.M_FWD_TRAY vs pd 'forward pack module'", f"{pd.NOSE_MODULE['m']:.2f} kg module", f"{M_FWD_TRAY_KG:.2f} kg tray",
     "Layer 2 hangs the module AND the SDR core on one tray; a per-sortie module swap handles the core's coax unless `install` splits it"),
    ("U-6", "pd26e.glide() (26E)", f"{pd26e.glide()[1] / KJ:.1f} km", f"{GLIDE_STILL_M / KJ:.1f} km",
     f"Its default height is the 26E's {pd26e.H_AGL_DESIGN:,.0f} m AGL; layer 1 publishes no dead-stick range at the {pd.H_AGL_STATION:,.0f} m station"),
]


def findings_report():
    _sec("9. PARENT-API FINDING — where the parent's function binds a 26E constant")
    for fid, where, binds, did in PARENT_API_FINDINGS:
        say(f"{fid}  {where}: binds {binds}. Done: {did}.", indent=2)
    _sec("9b. UPSTREAM FINDING — figures layers 1-2 publish that this module contradicts")
    for fid, sym, a, b, why in UPSTREAM_FINDINGS:
        say(f"{fid}  {sym}: published {a}; this module {b}. {why}.", indent=2)


# ───────────────────────────────────────────── selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_ops selfcheck {n}: {msg}")

    def near(a, b, rel, msg):
        ok(abs(a - b) <= rel * max(abs(a), abs(b), 1e-300), f"{msg}: {a!r} vs {b!r}")

    # 1. bound to layer 1; the frame is upstream
    ok(MTOW_COMPOSED == mass.MTOW_COMPOSED, "MTOW_COMPOSED is the composed mass.MTOW_COMPOSED (either side of the 26E's)")
    ok(MTOW_COMPOSED == mass.MTOW_COMPOSED and 0 < MTOW_COMPOSED <= pd.M_LAUNCH_CEILING + 1e-9,
       "the launcher/recovery mass is mass.MTOW_COMPOSED, live, and under the launch ceiling")
    near(launch_le(pd.FIELD_ELEV_MAX, pd.DT_HOT)["p0"], P0_CORNER_G, 1e-12, "launch_le defaults to the composed MTOW")
    near(launch_le(pd.FIELD_ELEV_MAX, pd.DT_HOT, 0.0, MTOW_COMPOSED)["p0"], P0_CORNER_G, 1e-12, "corner row is at MTOW_COMPOSED")
    near(M_SUSP_LE - MTOW_COMPOSED, ops26e.M_SUSP - ops26e.MTOW, 1e-12, "canopy load = composed MTOW + the parent's step")
    near(F_SLIDE_N, MU_GROUND * MTOW_COMPOSED * G0, 1e-12, "slide force at the composed MTOW")
    near(P_SHOE_SIDE_ULT, sd.SF_ULT * 0.5 * MTOW_COMPOSED * G0, 1e-12, "shoe side case at the composed MTOW")
    near(LAUNCH_ROWS[2]["V_exit"], pd.LAUNCH_CORNER["V_exit"] * math.sqrt(MTOW_COMPOSED / pd.MTOW), 1e-9,
         "the corner exit speed is layer 1's launch case scaled to the composed MTOW (V_S ~ sqrt(m))")
    # 2. REGRESSION: at the 26E's mass the wrappers reproduce the parent's published numbers
    r26 = launch_le(pd.FIELD_ELEV_MAX, pd.DT_HOT, 0.0, ops26e.MTOW)
    near(r26["p0"], ops26e.P0_CORNER_G, 1e-9, "corner pressure at the 26E mass")
    near(r26["n_pk"], ops26e.N_X_PEAK_CORNER, 1e-9, "corner peak g at the 26E mass")
    for dT, ref in ((0.0, ops26e.LIMITS_ISA), (pd.DT_HOT, ops26e.LIMITS_HOT)):
        lim = launch_limits_le(dT, ops26e.MTOW, keys=("g", "p"))
        for k in ("g", "p"):
            ok(abs(lim[k][1] - ref[k][1]) < 3.0, f"{k} gate DA ceiling at the 26E mass vs the parent's ({lim[k][1]:.1f} vs {ref[k][1]:.1f})")
    near(hold_down_le(ops26e.W_LAUNCH_MAX, m=ops26e.MTOW), ops26e.HOLD_DOWN_N, 1e-9, "hold-down at the 26E mass")
    ok(0 < TAILWIND_MAX_CORNER < TAILWIND_MAX_DESIGN, "a tailwind limit exists and is tighter at the corner")
    # 3. rail energy balance, the rail's g scaling, the gas-side chain
    for r in LAUNCH_ROWS:
        run = r["run"]
        lhs = run["W_car"] + run["W_thr"]
        rhs = run["KE_ac"] + run["KE_car"] + run["PE"] + run["W_drag"] + run["W_fric"]
        near(lhs, rhs, 2e-3, f"rail energy balance at {r['name']}")
        near(run["W_car"], ops26e._chain_eta() * run["W_gas"], 2e-3, "carriage work = chain efficiency x gas work")
        near(run["a_mean"], run["V"] ** 2 / (2 * ops26e.STROKE), 2e-3, "mean acceleration = V^2 / 2L")
    a0, a1 = LAUNCH_ROWS[0]["run"], LAUNCH_ROWS[2]["run"]
    near(a0["a_mean"] / a0["V"] ** 2, a1["a_mean"] / a1["V"] ** 2, 2e-3, "g scales as v^2 / 2L between fields")
    ok(0 < N_X_PEAK_CORNER < CAT_G_MAX, "the corner peak g is inside the allowable")
    # 4. density-altitude ceiling monotone in dT
    hs = [h for _, h, _ in G_LIMIT_BY_DT]
    ok(all(hs[i] > hs[i + 1] for i in range(len(hs) - 1)), "g-gate field limit is not monotone in dT")
    ok(DA_CEILING_HOT <= DA_CEILING_ISA + 1.0 and H_LAUNCH_LIMIT_HOT < H_LAUNCH_LIMIT_ISA, "hot day does not tighten the ceiling")
    # 5. transit, glide and the orbit
    near(p_level_w(V_STATION, m=pd.MTOW, trim=False), pd.P_CRUISE_W, 1e-6, "p_level_w at layer 1's mass is layer 1's P_CRUISE_W")
    near(V_S_ST, pd26e.stall_speed(MTOW_COMPOSED, RHO_ST), 1e-12, "station stall speed at the composed MTOW")
    near(P_LEVEL_W, p_level_w(V_STATION), 1e-6, "level station power with trim")
    near(P_TURN_W, p_level_w(V_STATION, m=MTOW_COMPOSED * N_TURN), 1e-6, "turn power is level flight at the turn's load factor")
    near(P_STATION_W, PATTERN_CALM["f_leg"] * P_LEVEL_W + PATTERN_CALM["f_turn"] * P_TURN_W, 1e-9, "booked station power is the lap mean")
    ok(P_LEVEL_W < P_STATION_W < P_ORBIT_W, "level < racetrack < orbit power")
    ok(abs(PATTERN_CALM["R"] - V_STATION ** 2 / (G0 * math.tan(math.radians(ORBIT_BANK_DEG)))) < 1e-9, "the racetrack's turn is the orbit at this speed")
    ok(abs(P_STATION_W / P_LEVEL_W - mass.P_STATION_LAP_W / mass.MISSION_ADOPTED["TRIM"]["P"]) < 0.02,
       "this file's polar and mass's prop chain agree on the pattern debit to 2 %")
    near(E_AVAIL_WH, E_TRANSIT_WH + T_STATION_H * P_STATION_W, 1e-9, "transit + station energy sums to the composed aircraft's available energy")
    ok(TRANSIT_WIND_ROWS[0][1]["t_on"] == TRANSIT_WIND_ROWS[0][2]["t_on"], "calm transit is direction-independent")
    near(GLIDE_26E_REPRO_M, GLIDE_26E_LAYER1_M, 0.02, "glide wrapper vs pd26e.glide on the 26E's inputs")
    ok(all(ORBITS[i]["R"] > ORBITS[i + 1]["R"] for i in range(len(ORBITS) - 1)), "orbit radius falls with bank")
    for o_ in ORBITS:
        near(o_["n"], 1.0 / math.cos(math.radians(o_["phi"])), 1e-12, "load factor in the turn")
    near(rf_off_distance_m(4.0 * RF_PEAK_MAST_W_F7A), 2.0 * RF_OFF_REF_MAST_M, 1e-12, "RF distance scales with sqrt(P)")
    # 6. charging, rotation, day
    for P in (ops26e.CHARGER_P_W, ops26e.CHARGER_P_BIG_W):
        near(charge_le(ops26e.E_SORTIE_WH, P, pd26e.PACK["P"])["t"], ops26e.charge(ops26e.E_SORTIE_WH, P)["t"], 1e-12,
             "charge_le at the 26E's strings is ops26e.charge")
    c, nn = rotation(ops26e.T_AC_CYCLE_S, ops26e.T_INTERVAL_S, ops26e.AVAIL_AIRCRAFT)
    ok(nn == ops26e.N_AC_FLEET and abs(c - ops26e.N_AC_ROTATION) < 1e-12, "rotation() reproduces the parent's airframes")
    ok(rotation(ops26e.T_PACK_CYCLE_S, ops26e.T_INTERVAL_S, ops26e.AVAIL_PACK)[1] == ops26e.N_PACKS, "rotation() reproduces the parent's packs")
    near(E_MAIN_WH + E_NOSE_WH, E_SORTIE_WH, 1e-12, "module energies sum to the sortie energy")
    near(pd26e.E_USABLE_WH + NOSE_MODULE_C["E_usable"], mass.E_USABLE_COMPOSED, 1e-12,
         "the composed set's usable energy is mass's (main module + its forward strings)")
    near(sum(v for _, v in DAY_ROWS), E_DAY_WH, 1e-12, "the day's energy sums")
    near(E_DAY_WH - ops26e.GCS_W * H_PER_DAY,
         SORTIES_PER_DAY * (E_AC_SORTIE_WH + PREFLIGHT_UMBILICAL_WH + COMP_LE["E_wh"]), 1e-12, "day energy = per-sortie loads x sorties + GCS")
    near(FUEL_DAY_L, E_DAY_WH / KJ * ops26e.GENSET_L_PER_KWH, 1e-12, "fuel from energy")
    ok(ADOPTED["committed"] <= N_AC_FLEET * ops26e.AVAIL_AIRCRAFT + 1e-9 and ADOPTED["sets_c"] <= N_PACKS * ops26e.AVAIL_PACK + 1e-9,
       "fleet and pack sets cover the committed units")
    near(sum(t for _, t, _, _ in ADOPTED["tl"]), T_AC_CYCLE_S, 1e-12, "timeline sums to the cycle")
    ok(FLEET_CASES[3]["n_ac"] > ADOPTED["n_ac"], "charging in place needs more airframes than swapping")
    # 7. recovery wrappers at the 26E's inputs
    kw26 = dict(m=ops26e.M_SUSP, S_o=ops26e.S_O, D_o=ops26e.D_O, x_ls=ops26e.X_LINE_STRETCH, h_deploy=ops26e.H_DEPLOY)
    for V10 in (0.0, 5.0):
        near(field_needed_le(V10, **kw26)[0], ops26e.field_needed(V10)[0], 1e-9, "field_needed_le at the 26E's canopy")
    near(canopy_ground_drag_le(4.0, S_o=ops26e.S_O, D_p=ops26e.D_P), ops26e.canopy_ground_drag(4.0), 1e-9, "ground drag at the 26E's canopy")
    near(rec26e.fly_schedule(rec26e.M_TOTAL_REC, rec26e.S_O, rec26e.V_CRUISE, 0.0, True)["h_loss_total"],
         rec26e.FLY_VC["h_loss_total"], 1e-12, "fly_schedule at rec's inputs")
    ok(H_DEPLOY_LE >= H_MIN_CRUISE_LE and H_MIN_UPSET_LE > H_MIN_CRUISE_LE, "deployment above the level minimum, upset floor above it")
    ok(wind_limit_for_field_le(FIELD_REQUIRED_LE) >= V10_RECOVERY_LIMIT_LE - 1e-9, "the required field holds the recovery limit")
    # 8. hazards at the 26E's cell count
    near(TR_MAIN["E_kJ"], ops26e.E_TR_KJ, 1e-9, "main module = the 26E pack's runaway heat")
    near(TR_MAIN["r_esc"], ops26e.R_ESCAPE, 1e-9, "main module escape distance = the parent's")
    ok(TR_SET["T"] > TR_MAIN["T"] > TR_NOSE["T"], "burn time grows with the cell count")
    near(TR_SET["E_kJ"], TR_MAIN["E_kJ"] + TR_NOSE["E_kJ"], 1e-9, "set heat = main + forward module")
    # 9. mass: operations add none
    ok(DELTA_MASS_TOTAL_KG == 0.0, "operations add mass")
    ok(all(math.isfinite(v) for v in (P0_CORNER_G, N_X_PEAK_CORNER, T_STATION_H, FUEL_DAY_L, E_DAY_WH, FIELD_REQUIRED_LE)), "finite results")
    if verbose:
        print()
        _hr("-")
        print(f"selfcheck: {n} checks passed (26E regression, energy balances, scalings, monotonicity, sums)")


# ───────────────────────────────────────────── assumptions and main
ASSUMPTIONS = [
    (f"transit and glide on the EW polar at the {pd.RESERVE_FRAC * 100:.0f} % reserve, trim drag carried at every speed, hotel at EMCON-2 in transit",
     "conservative; `prop` replaces with a speed-resolved trim drag"),
    (f"forward-module swap time: {T_FASTENER_S:.0f} s per fastener, {T_MODULE_HANDLE_S:.0f} s module handling, {T_PANEL_CHECK_S:.0f} s panel check", "procedure times; `mfg` replaces by a time study"),
    (f"ground-crew time on task {CREW_UTIL:.0%}; one ground-station operator per aircraft on station plus a supervisor",
     "a staffing ratio; the integrator's concept of operations replaces it"),
    (f"paralleling inrush limit {MATCH_I_FRAC:.0%} of the forward module's continuous rating", "a design choice written as a requirement; `sys` sets the BMS"),
    (f"vent gas leaves the cells at {T_VENT_GAS_K:.0f} K through a sharp opening (C_D {CD_VENT_ORIFICE})", "handbook orifice; a blow-down test replaces it"),
    ("the runaway front's time per cell is the parent's (ASSUMED there) and is held for the forward module",
     f"a {NOSE_MODULE_C['n']}-cell module may propagate faster; a cell test replaces it"),
    ("the mean wind aloft at the station is rec's profile of the 10 m wind; glide is flown at constant wind", "rec's profile is a power law then linear"),
    ("the airframe's drag area under canopy scales with the EW polar's C_D0", "a ratio of two polars; `rec` replaces it"),
    ("tailwind on the rail counted in full, a headwind at the parent's lull credit", "the parent's gust rule"),
    (f"the parent's availability ({ops26e.AVAIL_AIRCRAFT:.2f} aircraft, {ops26e.AVAIL_PACK:.2f} packs), charger duty, procedure times and canopy ground-drag figures", "ASSUMED in fischer26e_ops"),
    (f"ICNIRP 1998 floor of {S_RF_FLOOR_W_M2:.0f} W/m^2 as the band-independent reference level, far field, free space", "CITED; band-specific limits and the near field are the integrator's"),
]


def main():
    launcher_report()
    standoff_report()
    rotation_report()
    recovery_report()
    hazards_report()
    aircraft_report()
    delta_report()
    requirements_report()
    findings_report()
    selfcheck()
    _sec("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    _sec("NOT IN THIS MODULE — the next ones")
    for x in ("the ground-station concept of operations and the payload's employment (the integrator)",
              "the interlock hardware and the RF-inhibit key (`pay`); the BMS read-back (`sys`)",
              "the tray's fatigue on the launch spectrum and a module-only quick release (`install`)",
              "a re-fitted reefing schedule at the EW canopy (`rec`)"):
        say("- " + x)


if __name__ == "__main__":
    main()
