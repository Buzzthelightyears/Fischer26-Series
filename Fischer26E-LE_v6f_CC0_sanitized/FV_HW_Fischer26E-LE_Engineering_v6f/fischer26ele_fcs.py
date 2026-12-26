#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — FLIGHT CONTROL, LAYER 3 (the 26E's control law on the 26E-LE's plants)
=======================================================================================

Layer-3 module `fcs` of the Fischer 26E-LE package (wave 2). The aircraft is the 26E's
frozen frame with the cooled-MWIR turret and the Starlink terminal replaced by an RF
communications payload; layers 1-2 (`fischer26ele_pd.py`, `fischer26ele_sd.py`) closed it
at the EW-fit mass, CG and station (1,500 m MSL, 1,000 m AGL). The flight-control law of
`fischer26e_fcs.py` — its gains, its notches, its schedule — is imported and run, unchanged,
on plants rebuilt from `fischer26ele_dyn.py`.

WHAT THIS IS
------------
The derivative aircraft's autopilot check (PDR level). It carries:
  * the plant set at the 26E-LE's own points — design cruise, 1.2 Vs at the station, 1.2 Vs
    at sea level (rail exit, power on) — for EVERY layer-1 CG fit, plus the R-ENV-7 icing
    speed floor, all from `dyn`'s derivatives and inertia through the parent's plant();
  * the 26E DESIGN LAW (`fcs26e.GAINS`, its notch sets, its q schedule) on those plants:
    the MIL-F-9490D margin table (6 dB / 45 deg rigid, 8 dB structural), closed-loop poles,
    the dutch roll;
  * where a criterion fails, a re-tune of the SCHEDULED gain only (the pitch surface-gain
    schedule), with what moved and why — a derivative should fly its parent's law, and the
    finding is either way;
  * the notch against `flutter`'s band and the ASE ceiling from `sys`;
  * the gimbal slew as a closed-loop disturbance, with SLEW_MARGIN exported;
  * altitude hold at 1,000 m AGL (ridge cases, Wh per metre of climb) and the reversions:
    lost C2 with no second link, GNSS loss, icing air-data loss, motor-out glide, and the
    gimbal-stow interlock timing (hardware only);
  * the DELTA AGAINST THE 26E and the requirements R-fcs-LE-n.

WHAT THIS IS NOT
----------------
Not a re-design of the law: no gain, notch, crossover target or servo is re-designed; the
only quantity that moves is the pitch-axis scheduled gain, and only by what the structural
criterion forces. Not a flight-test result (the requirements are the tests). Not the
payload: what the gimbals point at, and how the radio payload performs, are the
integrator's (D7). The slew is a torque on the airframe, nothing more.

METHOD AND SOURCES
------------------
Plants: `fcs26e.plant()` with its module global `dyn` rebound to `fischer26ele_dyn` for the
call (the LE dyn is interface-compatible by design); with `fischer26e_dyn` the same wrapper
reproduces `fcs26e.PLANTS` exactly (derivative identity, asserted). Loops, sweeps, margins,
eigenvalues, notch ceilings and the reversion helpers are the parent's, called on those
plants. Slew: the closed lateral model of the parent (all four lateral loops, servos, delay,
sensor lags, notch) driven by `dyn.slew_torque` through the I_xz-primed yaw column, exact
zero-order-hold discretisation by a matrix exponential. Climb, energy and glide: `prop`'s
BEMT/motor points and layer 1's drag at the 26E-LE's mass. Everything assumed is marked
ASSUMED and listed at the end.
"""
import math
import cmath
import fischer26e_pd as pd26e
import fischer26e_sd as sd26e
import fischer26e_fcs as fcs26e
import fischer26e_dyn as dyn26e
import fischer26e_env as env26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd

W = pd.W                              # the package's report width, layer 1's
DEG = fcs26e.DEG                      # rad per degree — unit conversion
S_PER_H = fcs26e.S_PER_H              # s per h — unit conversion
S_PER_MIN = fcs26e.S_PER_MIN          # s per min — unit conversion
TWO_PI = fcs26e.TWO_PI
G0 = pd.G0
MTOW = pd.MTOW


# ───────────────────────────────────────────────── layer-3 siblings, guarded
def _guard(tag):
    try:
        return __import__(f"fischer26ele_{tag}"), None
    except Exception as exc:           # ImportError, or a sibling that raises while importing
        return None, f"{type(exc).__name__}: {exc}"


dyn, _E_DYN = _guard("dyn")
flutter, _E_FLUTTER = _guard("flutter")
sysm, _E_SYS = _guard("sys")           # named sysm: `sys` is the stdlib module's name
env, _E_ENV = _guard("env")
prop, _E_PROP = _guard("prop")
rec, _E_REC = _guard("rec")
pay, _E_PAY = _guard("pay")
HAVE_DYN, HAVE_FLUTTER, HAVE_SYS = dyn is not None, flutter is not None, sysm is not None
HAVE_ENV, HAVE_PROP, HAVE_REC, HAVE_PAY = env is not None, prop is not None, rec is not None, pay is not None
if not HAVE_DYN:
    raise ImportError(f"fischer26ele_fcs: fischer26ele_dyn.py is this module's plant and did not import "
                      f"({_E_DYN}); there is no honest fallback")
SIBLINGS = [
    ("dyn", HAVE_DYN, _E_DYN, "state matrices, derivatives, inertia per fit, servos, slew torque"),
    ("flutter", HAVE_FLUTTER, _E_FLUTTER, "first wing / tail modes and the notch band"),
    ("sys", HAVE_SYS, _E_SYS, "ASE crossover ceiling, C2 range, roll rule"),
    ("env", HAVE_ENV, _E_ENV, "R-ENV-7 floor, pitot icing, glide"),
    ("prop", HAVE_PROP, _E_PROP, "full-throttle climb, trim power (BEMT + motor)"),
    ("rec", HAVE_REC, _E_REC, "upset and level deployment floors, stow time"),
    ("pay", HAVE_PAY, _E_PAY, "hardware interlock table (stow before deployment)"),
]
SIB_FOUND = [s[0] for s in SIBLINGS if s[1]]
SIB_MISSING = [s[0] for s in SIBLINGS if not s[1]]


def say(text, indent=2):
    """Print prose wrapped to W columns with a fixed left indent."""
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def _hr(ch="="):
    print(ch * W)


def _hdr(title):
    print()
    _hr()
    print(title)
    _hr()


# ───────────────────────────────────────────────── inputs from layers 0-2 and siblings
# the law's constants are the 26E's, by reference (never retyped)
GAINS = fcs26e.GAINS                  # the 26E design law: gains, notch sets, schedule flag
BREAKS = fcs26e.BREAKS
LONG_ALL, LAT_ALL = fcs26e.LONG_ALL, fcs26e.LAT_ALL
REV_LAT = fcs26e.REV_LAT
GM_REQ_DB, PM_REQ_DEG, GM_STRUCT_DB = fcs26e.GM_REQ_DB, fcs26e.PM_REQ_DEG, fcs26e.GM_STRUCT_DB
SERVO_BW_HZ, T_DELAY_S = fcs26e.SERVO_BW_HZ, fcs26e.T_DELAY_S
Q_REF = fcs26e.Q_REF                  # Pa: the 26E's gain-schedule datum — the law is unchanged
N_MODE_POS = fcs26e.N_MODE_POS

if HAVE_FLUTTER:
    F_WING_HZ, BW_WING_HZ = flutter.NOTCH_WING_HZ, flutter.NOTCH_WING_BW_HZ
    F_TAIL_HZ, BW_TAIL_HZ = flutter.NOTCH_TAIL_HZ, flutter.NOTCH_TAIL_BW_HZ
    F_TAIL_PITCH_HZ, TAIL_PITCH_BAND = flutter.NOTCH_TAIL_PITCH_HZ, tuple(flutter.TAIL_PITCH_ACCEPT)
    F_TAIL_ROLL_HZ, GVT_TOL = flutter.F_TAIL_ROLL, flutter.GVT_TOL
    F_SRC = "flutter (26E-LE)"
else:
    F_WING_HZ, BW_WING_HZ, F_TAIL_HZ, BW_TAIL_HZ = (fcs26e.F_WING_HZ, fcs26e.BW_WING_HZ,
                                                    fcs26e.F_TAIL_HZ, fcs26e.BW_TAIL_HZ)
    F_TAIL_PITCH_HZ, TAIL_PITCH_BAND = fcs26e.F_TAIL_PITCH_HZ, fcs26e.F_TAIL_PITCH_BAND
    F_TAIL_ROLL_HZ, GVT_TOL = fcs26e.F_TAIL_ROLL_HZ, fcs26e.GVT_TOL
    F_SRC = "the 26E's values (flutter absent)"
BAND_WING = (F_WING_HZ - BW_WING_HZ / 2, F_WING_HZ + BW_WING_HZ / 2)
BAND_TAIL = (F_TAIL_HZ - BW_TAIL_HZ / 2, F_TAIL_HZ + BW_TAIL_HZ / 2)
BAND_GVT = (F_WING_HZ * (1.0 - GVT_TOL), F_WING_HZ * (1.0 + GVT_TOL))
ROLL_ON_GVT = fcs26e.DL_SEARCH["roll_band_src"] != "flutter's band"     # the 26E's roll law rests on R-FCS-2
BAND_ROLL = BAND_GVT if ROLL_ON_GVT else BAND_WING                      # the band the roll law is checked on
F_MODE_LE = {"long": F_TAIL_HZ, "lat": F_WING_HZ}                       # Hz, modes at the LE flutter centre

if HAVE_SYS:
    SYS_WC_CEILING = sysm.WC_CEILING_LE           # rad/s, R-SYS-9 ceiling on the 26E-LE
    SYS_WC_MAX_OK = sysm.WC_MAX_OK_LE             # rad/s, sys's one-mode figure on the 26E-LE
    SYS_ROLL_RULE_MET = sysm.ROLL_RULE_MET_LE
    SYS_WC_DESIGN = sysm.WC_DESIGN_LE             # rad/s, the admissible crossover under both ceilings
    SYS_WC_NEED = sysm.WC_NEED_LE                 # rad/s, the handling floor (MIL-F-8785C 3.3.1.2 Table VII Level 1, strictest Category: C)
    SYS_WC_NEED_B = sysm.WC_NEED_B_LE             # rad/s, the Cat B (cruise, loiter) floor, reported separately
    SYS_ROLL_TAU_L1_B = sysm.ROLL_TAU_L1_S        # s, Cat B Level 1 roll-mode limit
    SYS_ROLL_TAU_L1_C = sysm.ROLL_TAU_L1_C_S      # s, Cat C Class I Level 1 roll-mode limit (rail launch, recovery)
    SYS_ROLL_BASIS_TXT = sysm.ROLL_BASIS_TXT
    SYS_WC_WANT = sysm.WC_WANT_LE                 # rad/s, the parent's roll-rate crossover rule (2 x break), informational
    SYS_WC_PREGVT = sysm.WC_PREGVT_LE             # rad/s, the pre-GVT limit (wider band)
    SYS_ROLL_BAND_OK = sysm.ROLL_BAND_OK_LE
    C2_RANGE_M = sysm.C2_RANGE_FADE_M             # m, the single C2 path's fade-rule range
    PITOT_HEAT_W = getattr(sysm, "PITOT_HEAT_W", fcs26e.PITOT_HEAT_W)
else:
    SYS_WC_CEILING, SYS_WC_MAX_OK, SYS_ROLL_RULE_MET = fcs26e.SYS_WC_CEILING, fcs26e.SYS_WC_MAX_OK, None
    SYS_WC_DESIGN, SYS_WC_NEED, SYS_WC_WANT, SYS_WC_PREGVT, SYS_ROLL_BAND_OK = fcs26e.SYS_WC_MAX_OK, None, None, None, None
    SYS_WC_NEED_B, SYS_ROLL_TAU_L1_B, SYS_ROLL_TAU_L1_C, SYS_ROLL_BASIS_TXT = None, None, None, ""
    C2_RANGE_M, PITOT_HEAT_W = fcs26e.C2_RANGE_M, fcs26e.PITOT_HEAT_W
SYS_WC_CEILING_26E, SYS_WC_MAX_OK_26E = fcs26e.SYS_WC_CEILING, fcs26e.SYS_WC_MAX_OK

if HAVE_REC:
    H_UPSET_FLOOR, H_LEVEL_DEPLOY = rec.H_MIN_UPSET, rec.H_DEPLOY_NOM
    T_STOW_S, T_DEPLOY_WINDOW_S = rec.T_STOW_S, rec.T_DEPLOY_WINDOW_S
else:
    H_UPSET_FLOOR, H_LEVEL_DEPLOY = fcs26e.H_UPSET_FLOOR, fcs26e.H_LEVEL_DEPLOY
    T_STOW_S = T_DEPLOY_WINDOW_S = None
H_AGL = pd.H_AGL_STATION              # m, the station height above ground: 1,000 m
HEADWINDS, W_DESIGN = fcs26e.HEADWINDS, fcs26e.W_DESIGN
T_LOST_LINK_LOITER = fcs26e.T_LOST_LINK_LOITER
V_CRUISE_TAS = pd.V_CRUISE_DESIGN     # m/s TAS at the station — layer 1
ID_TOL = 1e-9                         # relative tolerance of the derivative identities (code path is the same)


# ═════════════════════════════════════════ 1. THE PLANTS AT THE 26E-LE's POINTS
def plant_on(dyn_mod, fit_i, pt_j):
    """`fcs26e.plant()` with its module global `dyn` rebound to `dyn_mod` for the call.
    PARENT-API FINDING 1: plant() reads dyn (and HAVE_POWER_ON, Q_REF, S_REF, MAC, B_SPAN) as
    module globals and has no parameter for them; dyn_mod = fischer26e_dyn reproduces the
    parent's own set, dyn_mod = fischer26ele_dyn builds the 26E-LE's."""
    old = fcs26e.dyn
    fcs26e.dyn = dyn_mod
    try:
        return fcs26e.plant(fit_i, pt_j)
    finally:
        fcs26e.dyn = old


V_ICE_FLOOR_TAS = env.R_ENV_7["v_floor_iced_tas"] if HAVE_ENV else None
RHO_STATION = dyn.FLIGHT_POINTS[0][2]
NFIT = len(dyn.FIT_KW)
NPT = len(dyn.FLIGHT_POINTS)
CONDITIONS_LE = [(i, j) for i in range(NFIT) for j in range(NPT)]
ICE_POINT_LE = None
if V_ICE_FLOOR_TAS is not None:
    ICE_POINT_LE = (f"R-ENV-7 icing speed floor, {pd.STATION_ALT:,.0f} m", V_ICE_FLOOR_TAS, RHO_STATION, "B")
    CONDITIONS_LE = CONDITIONS_LE + [(0, ICE_POINT_LE)]
PLANTS = [plant_on(dyn, i, j) for i, j in CONDITIONS_LE]      # fit_e = fit_a = 1: the 26E law as flown
P_REF = PLANTS[0]
N_COND = len(PLANTS)
CI_ICE = N_COND - 1 if ICE_POINT_LE is not None else None


def cond_name(ci):
    P = PLANTS[ci]
    pt = {0: "cruise", 1: "1.2Vs stn", 2: "rail exit"}.get(P["pt"], "icing floor") if not isinstance(P["pt"], tuple) \
        else "icing floor"
    return f"fit{P['fit']} {pt}"


FIT_SPREAD = {}                       # fit -> rigid DC gain relative to the full set at cruise (pitch, roll)
for _P in PLANTS:
    if _P["pt"] == 0:
        FIT_SPREAD[_P["fit"]] = (_P["k_ref_e"] / P_REF["k_ref_e"], _P["k_ref_a"] / P_REF["k_ref_a"])
FIT_SPREAD_E = (min(v[0] for v in FIT_SPREAD.values()), max(v[0] for v in FIT_SPREAD.values()))
FIT_SPREAD_A = (min(v[1] for v in FIT_SPREAD.values()), max(v[1] for v in FIT_SPREAD.values()))
FIT_SCHED_26E = fcs26e.FIT_SCHED      # the 26E's fit table, read live: fit -> (pitch, roll) factor
FIT_E_26E_MIN = min(v[0] for v in FIT_SCHED_26E.values())


def build_le(P, axis, loops, brk=None, law=None, fmode=True, **kw):
    """The parent's build_long/build_lat with the structural mode placed at the 26E-LE's
    flutter frequency (fmode=True), at an explicit Hz (a number), or at the parent's own
    26E frequency (fmode=None) — PARENT-API FINDING 2: both build_* default f_mode_hz to the
    26E's F_TAIL_HZ / F_WING_HZ module globals."""
    law = GAINS if law is None else law
    if fmode is True:
        kw["f_mode_hz"] = F_MODE_LE[axis]
    elif fmode is not None:
        kw["f_mode_hz"] = fmode
    fn = fcs26e.build_long if axis == "long" else fcs26e.build_lat
    return fn(P, law, loops, brk, **kw)


def margin_table_le(plants, law=None, fmode=True, breaks=None):
    """Every loop at every condition. PARENT-API FINDING 3: fcs26e.margin_table() iterates its
    module global PLANTS and takes the law only; this takes the plant list."""
    breaks = BREAKS if breaks is None else breaks
    out = []
    for P in plants:
        row = {}
        for key, _lbl, axis, loops, brk in breaks:
            row[key] = fcs26e.margins(fcs26e.loop_tf(build_le(P, axis, loops, brk, law, fmode)))
        out.append(row)
    return out


def closed_loop_le(plants, law=None, fmode=True):
    """Closed-loop eigenvalues (all loops closed, both axes) per plant."""
    out = []
    for P in plants:
        el = fcs26e.eig(build_le(P, "long", LONG_ALL, None, law, fmode).matrices()[0])
        ea = fcs26e.eig(build_le(P, "lat", LAT_ALL, None, law, fmode).matrices()[0])
        out.append((el, ea))
    return out


def n_failed(table):
    return sum(1 for row in table for m in row.values() if not m["ok"])


def loop_stats(table):
    """Per loop key: worst phase margin, worst gain margin (up and down), the rigid crossover
    of the first plant, and the condition index that governs each."""
    out = {}
    for key, *_ in BREAKS:
        pm = [(m[key]["pm"][1], ci) for ci, m in enumerate(table) if m[key]["pm"]]
        gu = [(m[key]["gm_up"][1], ci) for ci, m in enumerate(table) if m[key]["gm_up"]]
        gd = [(-m[key]["gm_down"][1], ci) for ci, m in enumerate(table) if m[key]["gm_down"]]
        wc = [(m[key]["wc"][0], ci) for ci, m in enumerate(table) if m[key]["wc"]]
        out[key] = dict(pm=min(pm) if pm else None, gm_up=min(gu) if gu else None,
                        gm_down=min(gd) if gd else None, wc=wc[0] if wc else None,
                        ok=all(m[key]["ok"] for m in table))
    return out


def worst_margins(table):
    """(PM deg, GM dB) worst over every loop and condition."""
    pms = [m[k]["pm"][1] for m in table for k in m if m[k]["pm"]]
    gms = [g for m in table for k in m for g in
           ([m[k]["gm_up"][1]] if m[k]["gm_up"] else []) + ([-m[k]["gm_down"][1]] if m[k]["gm_down"] else [])]
    return min(pms), min(gms)


# ═════════════════════════════════ 2. THE 26E LAW ON THESE PLANTS: STRUCTURAL CRITERION, RE-TUNE
def _positions(band):
    return [band[0] + (band[1] - band[0]) * k / (N_MODE_POS - 1) for k in range(N_MODE_POS)]


def struct_peak_le(P, axis, f_mode_hz, notch=True, law=None):
    """Peak |L| (dB) of the inner rate loop over 0.7-1.4 x the mode placed at f_mode_hz.
    Same construction as fcs26e.struct_peak_db, on any plant, with the mode placed explicitly
    (PARENT-API FINDING 3)."""
    loops, brk = (frozenset(("q",)), "e") if axis == "long" else (REV_LAT, "a")
    tf = fcs26e.loop_tf(build_le(P, axis, loops, brk, law, f_mode_hz, notch=notch))
    return 20.0 * math.log10(fcs26e.win_peak(tf, f_mode_hz))


BANDS = {"long": (BAND_TAIL, TAIL_PITCH_BAND), "lat": (BAND_ROLL, (F_TAIL_ROLL_HZ, F_TAIL_ROLL_HZ))}


def struct_peaks(plants, law=None, bands=None, axes=("long", "lat")):
    """Worst structural peak (dB) per plant and axis over every band position the law claims."""
    bands = BANDS if bands is None else bands
    out = []
    for P in plants:
        out.append({ax: max(struct_peak_le(P, ax, fm, True, law) for b in bands[ax] for fm in _positions(b))
                    for ax in axes})
    return out


def ceiling_factor(peak_db):
    """The inner-gain factor at which a structural peak sits exactly at -GM_STRUCT_DB. The peak is
    linear in the scheduled surface gain (the loop is linear in it), so this is exact: > 1 is headroom."""
    return 10.0 ** ((-GM_STRUCT_DB - peak_db) / 20.0)


def gain_factor_needed(peak_db):
    """The schedule factor a plant needs: the ceiling factor, never above 1 (a re-tune only lowers)."""
    return min(1.0, ceiling_factor(peak_db))


FIT_E_RESOLUTION = 1000               # the schedule table holds three decimals — the factor is floored to it
PEAKS_AS_FLOWN = struct_peaks(PLANTS)
PEAKS_FLUTTER_BAND = struct_peaks(PLANTS, bands={"lat": (BAND_WING, (F_TAIL_ROLL_HZ,) * 2)}, axes=("lat",))
STRUCT_WORST_AS_FLOWN = {ax: max(p[ax] for p in PEAKS_AS_FLOWN) for ax in ("long", "lat")}
STRUCT_FLUTTER_BAND_LAT = max(p["lat"] for p in PEAKS_FLUTTER_BAND)       # dB, roll peak on flutter's un-measured band
NEED_E = [gain_factor_needed(p["long"]) for p in PEAKS_AS_FLOWN]
NEED_A = [gain_factor_needed(p["lat"]) for p in PEAKS_AS_FLOWN]
CI_STRUCT_WORST = max(range(N_COND), key=lambda i: PEAKS_AS_FLOWN[i]["long"])
FIT_E_RETUNE = math.floor(min(NEED_E) * FIT_E_RESOLUTION) / FIT_E_RESOLUTION      # the pitch scheduled gain
FIT_A_RETUNE = math.floor(min(NEED_A) * FIT_E_RESOLUTION) / FIT_E_RESOLUTION      # roll: 1.0 if it holds
RETUNE_NEEDED = FIT_E_RETUNE < 1.0 or FIT_A_RETUNE < 1.0
# the extreme fits at every point and the icing floor carry the as-flown rigid table (the structural peaks, which
# are what the re-tune answers, are taken on every condition above)
AS_FLOWN_IDX = [ci for ci, (f, p) in enumerate(CONDITIONS_LE) if isinstance(p, tuple) or f in (0, NFIT - 1)]
MARGINS_AS_FLOWN = margin_table_le([PLANTS[ci] for ci in AS_FLOWN_IDX])
CLOSED_AS_FLOWN = closed_loop_le(PLANTS)
N_FAIL_AS_FLOWN = n_failed(MARGINS_AS_FLOWN)
for _P in PLANTS:                     # the scheduled gains: the only thing that moves
    _P["fit_e"], _P["fit_a"] = FIT_E_RETUNE, FIT_A_RETUNE


def plant_le(fit_i, pt_j):
    """A 26E-LE plant carrying the re-tuned scheduled gains (for other modules): the parent's
    plant() on dyn, with the table's pitch and roll factors."""
    P = plant_on(dyn, fit_i, pt_j)
    P["fit_e"], P["fit_a"] = FIT_E_RETUNE, FIT_A_RETUNE
    return P


if FIT_A_RETUNE == 1.0:               # the pitch peak is linear in the gain: exact; the direct check is kept for selfcheck
    PEAKS = [dict(p, long=p["long"] + 20.0 * math.log10(FIT_E_RETUNE)) for p in PEAKS_AS_FLOWN]
    PEAKS_LINEAR_CHECK = (PEAKS[CI_STRUCT_WORST]["long"], struct_peaks([PLANTS[CI_STRUCT_WORST]])[0]["long"])
else:
    PEAKS = struct_peaks(PLANTS)
    PEAKS_LINEAR_CHECK = (PEAKS[CI_STRUCT_WORST]["long"],) * 2
STRUCT_WORST = {ax: max(p[ax] for p in PEAKS) for ax in ("long", "lat")}
STRUCT_MET = all(STRUCT_WORST[ax] <= -GM_STRUCT_DB + 1e-9 for ax in STRUCT_WORST)
MARGINS = margin_table_le(PLANTS)
N_FAIL = n_failed(MARGINS)
MARGINS_ALL_MET = N_FAIL == 0
STATS = loop_stats(MARGINS)
STATS_AS_FLOWN = loop_stats(MARGINS_AS_FLOWN)
PM_WORST, GM_WORST = worst_margins(MARGINS)
PM_WORST_26E, GM_WORST_26E = worst_margins(fcs26e.MARGINS)
PM_WORST_AS_FLOWN, GM_WORST_AS_FLOWN = worst_margins(MARGINS_AS_FLOWN)
STATS_26E = loop_stats(fcs26e.MARGINS)

CLOSED = closed_loop_le(PLANTS)
CL_MAX_RE = [max(z.real for z in el + ea) for el, ea in CLOSED]
CL_STABLE = [r < 0.0 for r in CL_MAX_RE]
CL_VERDICT = "ALL STABLE" if all(CL_STABLE) else "FAILED"
CL_MAX_RE_AS_FLOWN = [max(z.real for z in el + ea) for el, ea in CLOSED_AS_FLOWN]
CL_WORST_RE = max(CL_MAX_RE)
CL_WORST_RE_26E = max(fcs26e.CL_MAX_RE)
DR = [fcs26e.dutch_roll_of(ea, P["M"]["lat"]["dr"]["wn"]) for P, (el, ea) in zip(PLANTS, CLOSED)]
DR_ZETA_MIN = min(d["zeta"] for d in DR if d)
DR_WN_MIN = min(d["wn"] for d in DR if d)
DR_26E = [fcs26e.dutch_roll_of(ea, P["M"]["lat"]["dr"]["wn"]) for P, (el, ea) in zip(fcs26e.PLANTS, fcs26e.CLOSED)]
DR_ZETA_MIN_26E = min(d["zeta"] for d in DR_26E if d)
DR_WN_MIN_26E = min(d["wn"] for d in DR_26E if d)
DR_OPEN_ZETA_MIN = min(P["M"]["lat"]["dr"]["zeta"] for P in PLANTS)


# ═════════════════════════════════════════════ 3. THE NOTCHES, THE GVT PIN AND THE ASE CEILING
def notch_study_le(axis):
    """Notch phase cost at the rigid crossover, worst structural peak at the band edges and
    centre, and how closely the GVT must pin the mode for the (fixed) notch to hold -GM_STRUCT_DB
    on the worst plant. The parent's notch_study binds its own P_REF and band globals."""
    ns = fcs26e.notch_set(True, GAINS, axis)
    P = PLANTS[max(range(N_COND), key=lambda i: PEAKS[i][axis])]
    if axis == "long":
        loops, brk, band, f0 = frozenset(("q",)), "e", BAND_TAIL, ns[0][0] / TWO_PI
        pin_band = BAND_TAIL
    else:
        loops, brk, band, f0 = REV_LAT, "a", BAND_ROLL, ns[0][0] / TWO_PI
        pin_band = BAND_WING                    # the pin is searched across flutter's whole band, as the parent's
    m_on = fcs26e.margins(fcs26e.loop_tf(build_le(PLANTS[0], axis, loops, brk)))
    wc = m_on["wc"][0] if m_on["wc"] else None
    cost = None if wc is None else sum(math.degrees(cmath.phase(fcs26e.notch_tf(1j * wc, *n))) for n in ns)
    peaks = {}                                  # on the worst plant: the peak is linear in the gain, the plant sets it
    for lbl, f in (("low edge", band[0]), ("notch centre", f0), ("high edge", band[1])):
        peaks[lbl] = (f, struct_peak_le(P, axis, f, True), struct_peak_le(P, axis, f, False))

    def worst_fixed(delta):
        return max(struct_peak_le(P, axis, f0 - delta, True), struct_peak_le(P, axis, f0 + delta, True))

    half = 0.5 * (pin_band[1] - pin_band[0])
    delta_ok = None
    if worst_fixed(0.0) <= -GM_STRUCT_DB:
        lo, hi = 0.0, half
        if worst_fixed(hi) <= -GM_STRUCT_DB:
            delta_ok = hi
        else:
            for _ in range(16):
                mid = 0.5 * (lo + hi)
                if worst_fixed(mid) <= -GM_STRUCT_DB:
                    lo = mid
                else:
                    hi = mid
            delta_ok = lo
    return dict(axis=axis, ns=ns, wc=wc, cost=cost, peaks=peaks, f0=f0, band=band, half=half, delta_ok=delta_ok,
                m_on=m_on, plant=P)


NOTCH_PITCH = notch_study_le("long")
NOTCH_ROLL = notch_study_le("lat")
NOTCH_PHASE_COST_PITCH_DEG = NOTCH_PITCH["cost"]
NOTCH_PHASE_COST_ROLL_DEG = NOTCH_ROLL["cost"]
NOTCH_CENTRE_OFFSET_HZ = F_WING_HZ - NOTCH_ROLL["f0"]          # LE flutter centre against the notch's (the 26E's)
NOTCH_BAND_WIDEN_HZ = BW_WING_HZ - fcs26e.BW_WING_HZ

def _xover(P, axis, loops, brk, fn=build_le):
    m = fcs26e.margins(fcs26e.loop_tf(fn(P, axis, loops, brk)))
    return m["wc"][0] if m["wc"] else None


# the rate loops' crossovers on the design plant (fit 0 at cruise), the 26E's by its own builder
W_PITCH_XOVER = _xover(P_REF, "long", frozenset(("q",)), "e")                  # rad/s, pitch-rate loop
W_ROLL_XOVER = _xover(P_REF, "lat", REV_LAT, "a")                              # rad/s, roll-rate loop (+ yaw damper)
W_PITCH_XOVER_26E = _xover(fcs26e.P_REF, "long", frozenset(("q",)), "e", fcs26e.build)
W_ROLL_XOVER_26E = _xover(fcs26e.P_REF, "lat", REV_LAT, "a", fcs26e.build)
W_TARGET_26E = fcs26e.W_TARGET
ASE_CEILING_BINDS = W_ROLL_XOVER is not None and SYS_WC_CEILING is not None and W_ROLL_XOVER > SYS_WC_CEILING
ASE_HEADROOM = None if (W_ROLL_XOVER is None or not SYS_WC_CEILING) else SYS_WC_CEILING / W_ROLL_XOVER - 1.0
# the inner-gain ceilings the 26E's own notch search (fcs26e.notch_ceiling, PARENT-API FINDING 3) would return on
# these plants at unit schedule factor, as ratios to the law's gain: the peak is linear in the gain
CEILING_RATIO = {ax: ceiling_factor(STRUCT_WORST_AS_FLOWN[ax]) for ax in ("long", "lat")}
K_Q_LAW, K_P_LAW = GAINS["K_q"], GAINS["K_p"]
K_Q_CEILING_LE = K_Q_LAW * CEILING_RATIO["long"]
K_P_CEILING_LE = K_P_LAW * CEILING_RATIO["lat"]
# the roll loop's crossover on the same footing as sys's cross-check: at the structural gain ceiling (the largest K_p
# that holds the wing-mode peak at -GM_STRUCT_DB), on the full model with the law's notch
_TF_ROLL = fcs26e.loop_tf(build_le(P_REF, "lat", REV_LAT, "a"))
_XO_HI = 0.5 * 2 * math.pi * 5.0                                               # rad/s, the scan's top
W_ROLL_XOVER_CEIL = fcs26e.crossover_of(_TF_ROLL, CEILING_RATIO["lat"], 0.02, _XO_HI)   # rad/s, at K_p ceiling
# how soft the crossover is: the loop magnitude is nearly flat just below crossover, so a few percent of gain moves it
ROLL_XO_SENS = tuple(fcs26e.crossover_of(_TF_ROLL, k, 0.02, _XO_HI) for k in (0.95, 1.05))      # rad/s at -5 %, +5 % K_p
ROLL_L_FLAT = (min(abs(_TF_ROLL.jw(w)) for w in (3.0, 4.0, 5.0)), max(abs(_TF_ROLL.jw(w)) for w in (3.0, 4.0, 5.0)))   # |L| over 3-5 rad/s
ROLL_IN_BAND = (HAVE_SYS and W_ROLL_XOVER is not None and SYS_WC_NEED <= W_ROLL_XOVER <= SYS_WC_DESIGN)
ROLL_TRACK_MET = (HAVE_SYS and W_ROLL_XOVER is not None and W_ROLL_XOVER >= SYS_WC_WANT)   # the parent's rule: not met
# the bounded quantity is the loop gain, not the crossover: the flown K_p against the structural ceiling K_p, and the gain
# loss that drops |L| below 1 everywhere over 3-5 rad/s (no crossing left)
ROLL_GAIN_HEADROOM = K_P_CEILING_LE / K_P_LAW                                   # x, structural-ceiling K_p over the flown K_p
ROLL_GAIN_LOSS_TO_LOSE_XO = 1.0 - 1.0 / ROLL_L_FLAT[1]                          # fraction of K_p whose loss removes the crossing
def _fx(w):
    return "no crossover (|L| < 1 everywhere)" if w is None else f"{w:.2f} rad/s"


ROLL_LAG_EQ_S = None if W_ROLL_XOVER is None else 1.0 / W_ROLL_XOVER          # s, equivalent lag of the flown roll loop
K_Q_CEILING_26E = fcs26e.DL_SEARCH["pick_q"]["K_max"]
K_P_CEILING_26E = fcs26e.DL_SEARCH["pick_p"]["K_max"]


# ═════════════════════════════════════════════ 4. THE GIMBAL SLEW AS A CLOSED-LOOP DISTURBANCE
SLEW_DT_S = 2.0 * dyn.DT_SIM          # s, the exact-ZOH step (the sin^2 ramp is resolved in tens of steps)
SLEW_T_END_S = dyn.T_SIM_S            # s, dyn's window
SERVO_RATE_DEG_S = {p["surface"].split()[0]: 60.0 / p["servo"][3] for p in dyn.ACT_PICKS}   # deg/s no-load
T_SLEW_PAIR_NM = sd.T_SLEW_PAIR
N_ASYM_NM, DR_ASYM_DEG = sd.N_MAST_ASYM_VC, sd.DR_MAST_ASYM_DEG
DR_MAX_DEG, DA_MAX_DEG = sd26e.DR_MAX, sd26e.DA_MAX


def _mm(A, B):
    cols = list(zip(*B))
    return [[sum(a * b for a, b in zip(row, col)) for col in cols] for row in A]


def expm(M):
    """Matrix exponential, scaling and squaring on a Taylor series (n up to a few tens)."""
    n = len(M)
    nrm = max(sum(abs(x) for x in row) for row in M)
    s = 0 if nrm < 0.5 else int(math.ceil(math.log2(nrm / 0.5)))
    A = [[x / 2.0 ** s for x in row] for row in M]
    E = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    T = [row[:] for row in E]
    for k in range(1, 15):
        T = [[x / k for x in row] for row in _mm(T, A)]
        E = [[e + t for e, t in zip(re, rt)] for re, rt in zip(E, T)]
    for _ in range(s):
        E = _mm(E, E)
    return E


def slew_closed(P, T_peak, loops=LAT_ALL, t_end=None, dt=None):
    """One accelerate / dwell / decelerate slew of both gimbals (dyn.slew_torque, S-curve) as a
    yaw torque on the airframe, through the parent's closed lateral model of plant P.
    Returns peaks (deg, deg/s) of heading, sideslip, bank, yaw and roll rate, aileron and
    rudder deflection and rate, and the end-of-window residuals."""
    t_end = SLEW_T_END_S if t_end is None else t_end
    dt = SLEW_DT_S if dt is None else dt
    m = build_le(P, "lat", loops)
    A = m.matrices()[0]
    n = len(A)
    t = P["t"]
    Ixx, Izz, Ixz = t["Ixx"], t["Izz"], t["Ixz"]
    fac = 1.0 - Ixz * Ixz / (Ixx * Izz)
    b = [0.0] * n
    b[1], b[2] = (Ixz / Ixx) / (Izz * fac), 1.0 / (Izz * fac)       # per N m: dyn.lateral_response's columns
    aug = [[A[i][j] * dt for j in range(n)] + [b[i] * dt] for i in range(n)] + [[0.0] * (n + 1)]
    E = expm(aug)
    Ad = [row[:n] for row in E[:n]]
    Bd = [E[i][n] for i in range(n)]
    ix = {k: m.names.index(k) for k in ("servo a.x", "servo a.v", "servo r.x", "servo r.v")}
    keys = ("beta", "p", "r", "phi", "psi")
    pk = {k: 0.0 for k in keys + ("da", "dr", "da_rate", "dr_rate")}
    x = [0.0] * n
    for k in range(int(round(t_end / dt))):
        u = dyn.slew_torque((k + 0.5) * dt, T_peak)
        x = [sum(a * xi for a, xi in zip(row, x)) + bd * u for row, bd in zip(Ad, Bd)]
        for j, key in enumerate(keys):
            pk[key] = max(pk[key], abs(x[j]))
        pk["da"] = max(pk["da"], abs(x[ix["servo a.x"]]))
        pk["dr"] = max(pk["dr"], abs(x[ix["servo r.x"]]))
        pk["da_rate"] = max(pk["da_rate"], abs(x[ix["servo a.v"]]))
        pk["dr_rate"] = max(pk["dr_rate"], abs(x[ix["servo r.v"]]))
    out = {k: v / DEG for k, v in pk.items()}
    out.update(psi_end=x[4] / DEG, phi_end=x[3] / DEG, T_peak=T_peak, V=P["V"], label=P["label"])
    return out


SLEW_CASES = [(0, 0), (0, 1), (0, 2), (NFIT - 1, 0), (NFIT - 1, 1), (NFIT - 1, 2)]      # (fit, point)
SLEW_INDEX = [CONDITIONS_LE.index(c) for c in SLEW_CASES]
SLEW_CLOSED = [slew_closed(PLANTS[ci], T_SLEW_PAIR_NM) for ci in SLEW_INDEX]
SLEW_OPEN = slew_closed(PLANTS[0], T_SLEW_PAIR_NM, loops=frozenset())      # no loops: dyn's open-loop response
SLEW_OPEN_DYN_PSI_DEG = dyn.SLEW_CRUISE["psi_peak_deg"]                  # dyn's RK4, same torque, same plant


def slew_limits(s):
    """The torque multiples at which each limit is reached for one case (response is linear)."""
    return dict(
        rate_r=SERVO_RATE_DEG_S["rudder"] / s["dr_rate"] if s["dr_rate"] > 0 else math.inf,
        rate_a=SERVO_RATE_DEG_S["aileron"] / s["da_rate"] if s["da_rate"] > 0 else math.inf,
        travel_r=(DR_MAX_DEG - DR_ASYM_DEG) / s["dr"] if s["dr"] > 0 else math.inf,
        travel_a=DA_MAX_DEG / s["da"] if s["da"] > 0 else math.inf)


SLEW_LIMITS = [slew_limits(s) for s in SLEW_CLOSED]
_flat = [(v, k, ci) for ci, lim in zip(SLEW_INDEX, SLEW_LIMITS) for k, v in lim.items()]
SLEW_MARGIN, _SLEW_BY, _SLEW_AT = min(_flat)         # tolerated peak torque / sd.T_SLEW_PAIR (>= 1 means the loop holds)
SLEW_LIMITED_BY = {"rate_r": "rudder servo rate", "rate_a": "aileron servo rate",
                   "travel_r": "rudder travel left after the one-pod-broadside trim",
                   "travel_a": "aileron travel"}[_SLEW_BY]
SLEW_LIMITED_AT = cond_name(_SLEW_AT)
SLEW_T_MAX_NM = SLEW_MARGIN * T_SLEW_PAIR_NM               # N m, the pair's peak torque the loop tolerates
SLEW_ALPHA_MAX = SLEW_MARGIN * sd.ALPHA_SLEW * (T_SLEW_PAIR_NM / sd.T_SLEW)   # rad/s^2 per gimbal pair-equivalent
SLEW_OMEGA_MAX = SLEW_MARGIN * sd.OMEGA_SLEW               # rad/s at the same S-curve ramp time
SLEW_PSI_CRUISE_ARCMIN = SLEW_CLOSED[0]["psi"] * 60.0
SLEW_PSI_WORST_ARCMIN = max(s["psi"] for s in SLEW_CLOSED) * 60.0
SLEW_DR_WORST_DEG = max(s["dr"] for s in SLEW_CLOSED)
SLEW_DA_WORST_DEG = max(s["da"] for s in SLEW_CLOSED)
SLEW_DR_RATE_WORST = max(s["dr_rate"] for s in SLEW_CLOSED)
SLEW_LIN_X2 = slew_closed(PLANTS[0], 2.0 * T_SLEW_PAIR_NM)["psi"] / SLEW_CLOSED[0]["psi"]


# ═════════════════════════════════════ 5. ALTITUDE HOLD AT 1,000 m AGL
TERRAIN_ELEVS = (0.0, pd.FIELD_ELEV_DESIGN, fcs26e.TERRAIN_ELEVS[2], pd.FIELD_ELEV_MAX,
                 fcs26e.TERRAIN_ELEVS[4], fcs26e.TERRAIN_ELEVS[5])      # m MSL; the parent's list, LE field elevations
RIDGE_H, RIDGE_FLANKS, ROC_WH_PROBE = fcs26e.RIDGE_H, fcs26e.RIDGE_FLANKS, fcs26e.ROC_WH_PROBE


def climb_generic(pdm, mtow, wot_roc, h_msl, dT=0.0):
    """Cruise speed at h (layer 1's best-endurance point at that density) and the full-throttle
    rate of climb there: `wot_roc(V, h, dT)` is the BEMT/motor point. fcs26e.climb_at() with the
    layer-1 module, the mass and the climb source as arguments (PARENT-API FINDING 4)."""
    rho, T, mu = pdm.isa(h_msl, dT)
    V = pdm.cruise_point(mtow, rho, mu)[0]
    D = pdm.power_required_level(mtow, V, rho, mu, hotel=0.0)[3]
    roc = wot_roc(V, h_msl, dT)
    g = max(roc, 0.0) / V
    return dict(h=h_msl, dT=dT, V=V, rho=rho, D=D, roc=roc, gamma_deg=math.degrees(math.asin(min(1.0, g))),
                grad=math.tan(math.asin(min(1.0, g))))


def wh_generic(pdm, mtow, trim_fn, drag_fn, h_msl, roc=ROC_WH_PROBE):
    """Electrical Wh per metre of climb at cruise speed (fcs26e.wh_per_metre with the sources as
    arguments): trim power at T = D + W sin(gamma) against level, and the powered-back descent."""
    rho, T, mu = pdm.isa(h_msl)
    V = pdm.cruise_point(mtow, rho, mu)[0]
    Wt = mtow * G0
    P0 = trim_fn(V, h_msl, None)
    Pc = trim_fn(V, h_msl, drag_fn(V, rho, mu) + Wt * roc / V)
    Pd = trim_fn(V, h_msl, drag_fn(V, rho, mu) - Wt * roc / V)
    up = (Pc - P0) / roc / S_PER_H
    down = (P0 - Pd) / roc / S_PER_H if Pd is not None else 0.0
    ideal = Wt / S_PER_H
    return dict(V=V, P0=P0, Pc=Pc, Pd=Pd, up=up, down=down, ideal=ideal, eta_chain=ideal / up)


if HAVE_PROP:
    def _wot_roc(V, h, dT):
        return prop.wot_point_le(prop.PROP, V, h, dT)["roc"]

    def _trim_p(V, h, T_req):
        r = prop.trim_point_le(prop.PROP, V, h, T_req=T_req)
        return r["P_el_total"] if r else None

    _drag = prop.drag_le
    CLIMB_SRC = "prop.wot_point_le (BEMT + motor, full throttle)"
else:                                   # prop absent: layer 1's shaft-power model at the LE mass
    def _wot_roc(V, h, dT):
        rho = pd.isa(h, dT)[0]
        D = pd.power_required_level(MTOW, V, rho, pd.isa(h, dT)[2], hotel=0.0)[3]
        return (pd26e.shaft_power_available(V, rho, MTOW) * pd26e.ETA_PROP_CLIMB - D * V) / (MTOW * G0)

    def _trim_p(V, h, T_req):
        rho, T, mu = pd.isa(h)
        D = pd.power_required_level(MTOW, V, rho, mu, hotel=0.0)[3]
        return pd.power_required_level(MTOW, V, rho, mu)[0] + (0.0 if T_req is None else (T_req - D) * V / pd26e.ETA_PROP_CLIMB)

    def _drag(V, rho, mu):
        return pd.power_required_level(MTOW, V, rho, mu, hotel=0.0)[3]
    CLIMB_SRC = "pd shaft-power model (prop absent)"

CLIMB_TABLE = [climb_generic(pd, MTOW, _wot_roc, e + H_AGL) for e in TERRAIN_ELEVS]
CLIMB_DESIGN = climb_generic(pd, MTOW, _wot_roc, pd.STATION_ALT)
CLIMB_HOT = climb_generic(pd, MTOW, _wot_roc, pd.STATION_ALT, pd.DT_HOT)
MAX_TERRAIN_SLOPE_DEG, MAX_TERRAIN_GRAD = CLIMB_DESIGN["gamma_deg"], CLIMB_DESIGN["grad"]
WH_M = wh_generic(pd, MTOW, _trim_p, _drag, pd.STATION_ALT)
WH_PER_M_CLIMB = WH_M["up"]
STATION_S_PER_M = WH_PER_M_CLIMB * S_PER_H / pd.P_CRUISE_W


def ridge_generic(flank, c, wh_m, h_agl, mtow, ridge_h=RIDGE_H):
    """A `ridge_h` ridge rising at `flank` under cruise at `h_agl` (fcs26e.ridge_case with the
    climb point, Wh/m, station height and mass as arguments — PARENT-API FINDING 4):
    reactive loop, and the preview distance a DEM would need."""
    V, roc = c["V"], c["roc"]
    run = ridge_h / flank
    t_run = run / V
    climbed = min(ridge_h, roc * t_run)
    agl_loss = ridge_h - climbed
    t_climb = ridge_h / roc
    preview = max(0.0, V * t_climb - run)
    dw = c["D"] / (mtow * G0)
    g_d = min(flank, 0.9 * dw)
    return dict(flank=flank, run=run, t_run=t_run, agl_loss=agl_loss, agl_min=h_agl - agl_loss, preview=preview,
                t_climb=t_climb, E_up=ridge_h * wh_m["up"], E_back=ridge_h * wh_m["down"] * (g_d / flank), dw=dw)


RIDGES = [ridge_generic(f, CLIMB_DESIGN, WH_M, H_AGL, MTOW) for f in RIDGE_FLANKS]
RIDGE_FRAC_LE = RIDGE_H / H_AGL                  # the ridge as a fraction of the height above ground
RIDGE_FRAC_26E = fcs26e.RIDGE_H / fcs26e.H_AGL
RIDGE_AGL_MIN = min(r["agl_min"] for r in RIDGES)
RIDGE_AGL_MIN_26E = min(r["agl_min"] for r in fcs26e.RIDGES)
RIDGE_FRAC_LOST = max(r["agl_loss"] for r in RIDGES) / H_AGL
RIDGE_FRAC_LOST_26E = max(r["agl_loss"] for r in fcs26e.RIDGES) / fcs26e.H_AGL
RIDGE_MARGIN_TO_FLOOR = RIDGE_AGL_MIN - H_UPSET_FLOOR          # m above rec's upset floor, worst flank


def altitude_budget_le():
    """The altitude loop's ramp-following error (type 1: e = h-dot / K_v) and the AGL knowledge
    1-sigmas from the 26E's DEM budget (isr26e), expressed against the 1,000 m station."""
    tf = fcs26e.loop_tf(build_le(P_REF, "long", frozenset(("q", "theta", "h")), "h"))
    w = 1e-3
    Kv = w * abs(tf.jw(w))
    isr = fcs26e.isr
    s_nordic, s_gnss, s_baro = isr.F7E_AGL_SIGMA, isr.AGL_SIGMA_GNSS, isr.AGL_SIGMA_BARO
    e_ramp = CLIMB_DESIGN["roc"] / Kv
    return dict(Kv=Kv, e_ramp=e_ramp, s_nordic=s_nordic, s_gnss=s_gnss, s_baro=s_baro,
                w_h=STATS["h"]["wc"][0] if STATS["h"]["wc"] else None,
                frac_baro=s_baro / H_AGL, frac_baro_26E=s_baro / fcs26e.H_AGL,
                frac_ramp=e_ramp / H_AGL, frac_ramp_26E=fcs26e.ALT_BUDGET["e_ramp"] / fcs26e.H_AGL)


ALT_BUDGET = altitude_budget_le()


# ═════════════════════════════════════ 6. REVERSION
def rate_only_le(plants):
    return [fcs26e.rate_only(P) for P in plants]


RATE_ONLY_ALL = rate_only_le(PLANTS)
RATE_ONLY = RATE_ONLY_ALL[0]
REV_LONG_STABLE = all(r["long_max"] < 0.0 for r in RATE_ONLY_ALL)
RATE_ONLY_SPIRAL_T2 = RATE_ONLY["T2"]


def dr_drift_le():
    """Dead reckoning after GNSS loss at the 26E-LE's cruise speed (the parent's error sources)."""
    V = V_CRUISE_TAS
    sv = math.sqrt(fcs26e.SIGMA_WIND_DR ** 2 + (fcs26e.SIGMA_TAS_FRAC * V) ** 2
                   + (V * fcs26e.SIGMA_HDG_MAG_DEG * DEG) ** 2)
    rows = []
    for t in fcs26e.T_DR:
        e = sv * t
        rows.append((t, e, math.sqrt(ALT_BUDGET["s_baro"] ** 2 + (e * MAX_TERRAIN_GRAD) ** 2)))
    return dict(sigma_v=sv, rows=rows, parts=(fcs26e.SIGMA_WIND_DR, fcs26e.SIGMA_TAS_FRAC * V,
                                              V * fcs26e.SIGMA_HDG_MAG_DEG * DEG))


GNSS_DR = dr_drift_le()
DR_DRIFT_M_PER_MIN = GNSS_DR["sigma_v"] * S_PER_MIN
DR_DRIFT_M_PER_MIN_26E = fcs26e.DR_DRIFT_M_PER_MIN

# ── lost C2, no second link
D_HOME_M = pd.TRANSIT_KM * 1000.0       # m, the station to the launch / GCS site (layer 1's one-way transit)
D_STANDOFF_MAX_M = pd.STANDOFF_MAX_KM * 1000.0


def energy_to_home_le(d_m, headwind, P_w=None, V=None, loiter_s=None):
    """Wh to fly home d_m against a headwind at cruise, after the lost-link loiter (the bingo of
    R-FCS-7). fcs26e.energy_to_home() with the cruise speed a parameter — PARENT-API FINDING 4:
    it takes P but reads V_CRUISE_TAS from its module globals."""
    P_w = pd.P_CRUISE_W if P_w is None else P_w
    V = V_CRUISE_TAS if V is None else V
    loiter_s = T_LOST_LINK_LOITER if loiter_s is None else loiter_s
    gs = V - headwind
    return None if gs <= 0 else P_w * (loiter_s + d_m / gs) / S_PER_H


def lost_link_le():
    E_end = pd.E_USABLE_WH - pd.E_USABLE_WH / (1.0 + pd.RESERVE_FRAC)      # Wh: the reserve at the end of the sortie
    P_w, V = pd.P_CRUISE_W, V_CRUISE_TAS
    t_avail = E_end * S_PER_H / P_w - T_LOST_LINK_LOITER
    rows = []
    for Wd in HEADWINDS:
        gs = V - Wd
        rows.append((Wd, gs, t_avail * gs, energy_to_home_le(D_HOME_M, Wd), energy_to_home_le(D_STANDOFF_MAX_M, Wd),
                     energy_to_home_le(C2_RANGE_M, Wd)))
    n_home = sum(1 for r in rows if r[2] >= D_HOME_M)
    return dict(E_end=E_end, P=P_w, t_avail=t_avail, rows=rows, n_home=n_home,
                E_home_design=energy_to_home_le(D_HOME_M, W_DESIGN), reach_design=t_avail * (V - W_DESIGN),
                E_c2_design=energy_to_home_le(C2_RANGE_M, W_DESIGN),
                W_fail_c2=V - C2_RANGE_M / t_avail if t_avail > 0 else 0.0,
                n_c2=sum(1 for r in rows if r[2] >= C2_RANGE_M))


LOST_LINK = lost_link_le()
LOST_LINK_RESERVE_RATIO = LOST_LINK["E_end"] / LOST_LINK["E_home_design"]      # reserve / energy needed home, design wind


# ── icing: the floor limiter and air-data loss
V_MIN_CLEAN_TAS = dyn.V_12VS_CR
V_D_EAS = sd.V_D


def command_limit_le(v_cmd_tas, ice_flag):
    """The airspeed-command limiter: the clean floor (1.2 Vs at the station) always, R-ENV-7's iced
    floor while the ice flag is set, V_D above (fcs26e.airspeed_command_limit with the LE floors)."""
    floor = max(V_MIN_CLEAN_TAS, V_ICE_FLOOR_TAS) if (ice_flag and V_ICE_FLOOR_TAS) else V_MIN_CLEAN_TAS
    ceil = V_D_EAS * math.sqrt(pd.RHO_SL / RHO_STATION)
    return min(max(v_cmd_tas, floor), ceil), floor, ceil


def icing_envelope_le():
    rho, T, mu = pd.isa(pd.STATION_ALT)
    T_c = T - fcs26e.K_ZERO_C
    v_cmd, floor, ceil = command_limit_le(V_CRUISE_TAS, True)
    P_clean_floor = pd.power_required_level(MTOW, V_ICE_FLOOR_TAS, rho, mu)[0] if V_ICE_FLOOR_TAS else None
    ok_margins = all(MARGINS[CI_ICE][k]["ok"] for k, *_ in BREAKS) if CI_ICE is not None else None
    r7 = env.R_ENV_7 if HAVE_ENV else {}
    return dict(T_c=T_c, in_band=(env.icing_limit_applies(T_c, True) if HAVE_ENV else None), v_cmd=v_cmd, floor=floor,
                ceil=ceil, binds=bool(V_ICE_FLOOR_TAS and V_ICE_FLOOR_TAS > V_CRUISE_TAS),
                dv=(V_ICE_FLOOR_TAS - V_CRUISE_TAS) if V_ICE_FLOOR_TAS else None, P_clean_floor=P_clean_floor,
                exit_min=r7.get("exit_within_min"), t_iced_h=r7.get("t_station_iced_h"),
                dt_window=r7.get("dt_window_k"),
                vs_iced=r7.get("vs_iced_tas"), ok_margins=ok_margins,
                stable=CL_STABLE[CI_ICE] if CI_ICE is not None else None)


ICE_ENV = icing_envelope_le()


def air_data_loss_le():
    pit = env.PITOT_LE if HAVE_ENV else env26e.PITOT
    need = env.P_PITOT_DRY_W if HAVE_ENV else env26e.P_PITOT_ICING_W
    lwc, rho_ice = env26e.LWC_CM, env26e.RHO_ICE_RIME
    E, V_i = pit["E"], pit["V"]
    Vs_iced = ICE_ENV["vs_iced"]
    Vs_clean = pd.stall_speed(MTOW, RHO_STATION)
    rate = E * lwc * V_i / rho_ice
    t_block = 0.5 * fcs26e.PITOT_ORIFICE_D / rate
    s_syn = math.sqrt(fcs26e.SIGMA_WIND_DR ** 2 + fcs26e.SIGMA_GS_GNSS ** 2)
    V_floor_syn = fcs26e.STALL_FLOOR_FRAC * Vs_iced + 3.0 * s_syn
    V_floor = max(V_floor_syn, V_ICE_FLOOR_TAS)
    rho, T, mu = pd.isa(pd.STATION_ALT)
    P_floor = pd.power_required_level(MTOW, V_floor, rho, mu)[0]
    return dict(need=need, heater=PITOT_HEAT_W, short=need - PITOT_HEAT_W, E=E, rate=rate, t_block=t_block,
                Vs_iced=Vs_iced, Vs_clean=Vs_clean, V_clean=V_CRUISE_TAS, s_syn=s_syn, V_floor_syn=V_floor_syn,
                V_floor=V_floor, env_binds=V_ICE_FLOOR_TAS >= V_floor_syn, ok=V_CRUISE_TAS >= V_floor,
                P_floor=P_floor, P_ratio=P_floor / pd.P_CRUISE_W)


AIR_DATA = air_data_loss_le() if (HAVE_ENV and V_ICE_FLOOR_TAS) else None


# ── motor-out glide to the recovery floor
def motor_out_le():
    if HAVE_ENV:
        ld, rng_full, V_bg = env.GLIDE_LE
        cl = env.CL_GLIDE_LE
    else:
        ld, rng_full, V_bg, cl = pd26e.glide()
    h = H_AGL - H_UPSET_FLOOR
    rng = ld * h
    return dict(ld=ld, rng_full=rng_full, rng=rng, V_bg=V_bg, cl=cl, sink=V_bg / ld, t=h / (V_bg / ld),
                rows=[(Wd, rng * (V_bg - Wd) / V_bg) for Wd in HEADWINDS], h=h)


GLIDE = motor_out_le()
GLIDE_RANGE_M = GLIDE["rng"]
GLIDE_REACH_DESIGN_WIND_M = dict(GLIDE["rows"]).get(W_DESIGN)
GLIDE_GE_HOME = GLIDE_RANGE_M >= D_HOME_M


def deployment_arming_le():
    """Arming on rec's floors at the 26E-LE: climb-out exposure below the upset floor, the station margin
    over the worst reactive ridge (fcs26e.deployment_arming binds 26E prop/pd/RIDGES)."""
    h_f = pd.FIELD_ELEV_DESIGN
    if HAVE_PROP:
        V_c = prop.climb_speed_le(h_f)
        roc = prop.wot_point_le(prop.PROP, V_c, h_f)["roc"]
    else:
        V_c = pd.cruise_point(MTOW, *pd.isa(h_f)[0::2])[0]
        roc = _wot_roc(V_c, h_f, 0.0)
    t_exp = H_UPSET_FLOOR / roc
    return dict(h_field=h_f, V_climb=V_c, roc=roc, t_exposed=t_exp, dist_exposed=t_exp * V_c,
                ridge_min=RIDGE_AGL_MIN, station_margin=RIDGE_MARGIN_TO_FLOOR,
                order_ok=H_LEVEL_DEPLOY <= H_UPSET_FLOOR)


ARMING = deployment_arming_le()
ARMING_26E = fcs26e.ARMING


def stow_interlock():
    """The hardware stow-before-deployment interlock (pay.INTERLOCKS, R-SD-LE-11) against rec's
    window: no payload computation, only the timing of the stow line against the deployment."""
    row = None
    if HAVE_PAY:
        for r in pay.INTERLOCKS:
            if r[0].startswith("gimbal stow"):
                row = r
    if row is None or T_STOW_S is None:
        return None
    return dict(name=row[0], trip=row[2], action=row[3], t_stow=T_STOW_S, window=T_DEPLOY_WINDOW_S,
                margin=T_DEPLOY_WINDOW_S - T_STOW_S, ok=T_STOW_S < T_DEPLOY_WINDOW_S,
                t_climb_exposed=ARMING["t_exposed"], z_mast_down=sd.Z_MAST_TIP_DOWN, z_belly=sd.Z_LOWEST_LE)


STOW = stow_interlock()


# ═══════════════════════════════════════ 7. DELTA AGAINST THE 26E
def _delta_rows():
    r26 = fcs26e
    n26 = r26.NOTCH_ROLL
    rows = [
        ("worst phase margin, all loops, all conditions, deg", PM_WORST_26E, PM_WORST,
         f"{len(r26.PLANTS)} conditions on the 26E; {N_COND} here (every fit, three points, icing floor)"),
        ("worst gain margin, all loops, all conditions, dB", GM_WORST_26E, GM_WORST,
         "the same loops, the same law; the scheduled pitch gain is the only change"),
        ("pitch scheduled-gain factor (fit table)", FIT_E_26E_MIN, FIT_E_RETUNE,
         "26E: its lightest fit's factor; 26E-LE: the structural criterion's factor on the worst plant"),
        ("roll scheduled-gain factor (fit table)", min(v[1] for v in FIT_SCHED_26E.values()), FIT_A_RETUNE,
         "roll structural peak holds on the post-GVT band without a change"),
        ("worst structural peak, pitch loop, as flown, dB", r26.DL_STRUCT_PEAK_DB["long"], STRUCT_WORST_AS_FLOWN["long"],
         f"GM_STRUCT needs {-GM_STRUCT_DB:.0f} dB: the LE plants' inner loop sits higher before the re-tune"),
        ("worst structural peak, roll loop, as flown, dB", r26.DL_STRUCT_PEAK_DB["lat"], STRUCT_WORST_AS_FLOWN["lat"],
         f"on the {'post-GVT' if ROLL_ON_GVT else 'flutter'} band the law claims"),
        ("inner pitch gain ceiling on the plants (x the law's K_q)", 1.0, CEILING_RATIO["long"],
         "ceiling the 26E's own notch search would return on the LE plants, over the law's gain"),
        ("closed-loop worst real part, all conditions, 1/s", CL_WORST_RE_26E, CL_WORST_RE, "every loop closed, both axes"),
        ("dutch roll closed-loop zeta, worst", DR_ZETA_MIN_26E, DR_ZETA_MIN, "yaw damper unchanged"),
        ("dutch roll closed-loop wn, lowest, rad/s", DR_WN_MIN_26E, DR_WN_MIN, "open-loop frequency moves with q and the fit"),
        ("pitch-rate loop crossover, design plant, rad/s", W_PITCH_XOVER_26E, W_PITCH_XOVER,
         f"same K_q; the pitch scheduled gain x{FIT_E_RETUNE:.3f}"),
        ("roll-rate loop crossover, design plant, rad/s", W_ROLL_XOVER_26E, W_ROLL_XOVER,
         f"same K_p; the LE's rigid roll gain {P_REF['k_ref_a'] / fcs26e.P_REF['k_ref_a'] - 1:+.1%} on the 26E's; "
         f"sys ceiling {SYS_WC_CEILING:.2f} rad/s (26E {SYS_WC_CEILING_26E:.2f})"),
        ("notch phase cost, pitch inner loop, deg", r26.NOTCH_PHASE_COST_PITCH_DEG, NOTCH_PHASE_COST_PITCH_DEG,
         "the 26E's notch set at the LE crossover"),
        ("notch phase cost, roll inner loop, deg", r26.NOTCH_PHASE_COST_ROLL_DEG, NOTCH_PHASE_COST_ROLL_DEG,
         "the 26E's notch set at the LE crossover"),
        ("wing mode, flutter notch centre, Hz", r26.F_WING_HZ, F_WING_HZ, f"{F_SRC}; the notch stays at the 26E's"),
        ("wing mode, flutter notch band width, Hz", r26.BW_WING_HZ, BW_WING_HZ, "skin band + 2 x GVT tolerance"),
        ("GVT pin on the wing mode, +/- Hz", n26["delta_ok"] or 0.0, NOTCH_ROLL["delta_ok"] or 0.0,
         "how closely the GVT must locate the mode for the fixed notch to hold"),
        ("GVT pin on the tail heave mode, +/- Hz", r26.NOTCH_PITCH["delta_ok"] or 0.0, NOTCH_PITCH["delta_ok"] or 0.0,
         "same notch, LE plants"),
        ("heading excursion from a gimbal slew, closed loop, arcmin", 0.0, SLEW_PSI_CRUISE_ARCMIN,
         "26E: no repositioned masts, no slew torque; here sd.T_SLEW_PAIR at cruise"),
        ("altitude-loop ramp error at max climb, m", r26.ALT_BUDGET["e_ramp"], ALT_BUDGET["e_ramp"],
         "roc / K_v: the law's K_v, the LE's climb rate"),
        ("station height, m AGL", r26.H_AGL, H_AGL, "layer 1"),
        ("ridge / AGL fraction (500 m ridge)", RIDGE_FRAC_26E, RIDGE_FRAC_LE, "the same ridge is a larger part of the height"),
        ("worst reactive ridge AGL loss / AGL", RIDGE_FRAC_LOST_26E, RIDGE_FRAC_LOST, "climb rate against the flank"),
        ("full-throttle RoC at the station, m/s", r26.CLIMB_DESIGN["roc"], CLIMB_DESIGN["roc"], CLIMB_SRC),
        ("Wh per metre of climb at cruise, Wh/m", r26.WH_PER_M_CLIMB, WH_PER_M_CLIMB, "prop trim map at the LE mass"),
        ("energy to home from the C2 range edge, design headwind, Wh", r26.LOST_LINK["E_c2_design"],
         LOST_LINK["E_c2_design"], "like for like: sys's C2 range (26E / 26E-LE), loiter first, no second link"),
        ("reserve over energy-to-home from the C2 edge", r26.LOST_LINK["E_end"] / r26.LOST_LINK["E_c2_design"],
         LOST_LINK["E_end"] / LOST_LINK["E_c2_design"], "the reserve at the end of the sortie against the energy home"),
        ("motor-out glide reach to rec's floor, km", r26.GLIDE_RANGE_M / 1000.0, GLIDE_RANGE_M / 1000.0,
         "from the station height down to rec's upset floor"),
    ]
    return rows


DELTA_ROWS = _delta_rows()


# ═══════════════════════════════════════ 8. PARENT-API FINDINGS, UPSTREAM FINDINGS
PARENT_API_FINDINGS = [
    ("fischer26e_fcs.py", "plant(fit_i, pt_j)",
     "binds the module global `dyn` (and HAVE_POWER_ON, Q_REF, S_REF, MAC, B_SPAN)",
     "plant_on(dyn_mod, ...): rebinds fcs26e.dyn for the call in try/finally; identity with fischer26e_dyn exact"),
    ("fischer26e_fcs.py", "build_long / build_lat",
     "default the structural mode to the 26E's F_TAIL_HZ / F_WING_HZ module globals",
     "build_le(): passes f_mode_hz = flutter's 26E-LE centre explicitly; fmode=None gives the parent's"),
    ("fischer26e_fcs.py", "margin_table, closed_loop, notch_ceiling, notch_study, struct_peak_db",
     "iterate / default to the module globals PLANTS, P_REF, GAINS and the 26E bands",
     "margin_table_le / closed_loop_le / struct_peak_le / notch_study_le / inner_gain_ceiling take the plant list"),
    ("fischer26e_fcs.py", "climb_at, wh_per_metre, ridge_case, energy_to_home, lost_link, motor_out, "
     "air_data_loss, icing_envelope, deployment_arming",
     "bind pd26e, the 26E prop and env, MTOW, H_AGL, CLIMB_DESIGN, RIDGES, V_CRUISE_TAS as globals",
     "climb_generic / wh_generic / ridge_generic / energy_to_home_le / *_le take the module, mass and sources; "
     "each reproduces the parent's figure with the 26E arguments (selfcheck)"),
    ("fischer26e_fcs.py", "margins(tf)", "its rigid-crossover filter and W_GRID cluster use the 26E's F_WING_HZ / F_TAIL_HZ",
     "used as is: the grid's 0.6-1.4 x clusters contain the 26E-LE's modes (asserted in selfcheck)"),
]


def _upstream_rows():
    rows = []
    if HAVE_SYS:
        rows.append(("sys.WC_MAX_OK_LE", SYS_WC_MAX_OK, W_ROLL_XOVER_CEIL,
                     "sys's one-mode roll crossover at the structural margin (continuous notch search, post-GVT band), "
                     "against this file's crossover at its structural gain ceiling on the full model with the law's notch; "
                     "the law flies below both"))
        rows.append(("sys.ROLL_RULE_MET_LE", float(bool(SYS_ROLL_RULE_MET)), float(bool(ROLL_TRACK_MET)),
                     "the parent's roll-rate crossover rule (crossover >= 2 x break): sys's verdict against the flown law's (0 = not met)"))
        rows.append(("sys.ROLL_BAND_OK_LE", float(bool(SYS_ROLL_BAND_OK)), float(bool(ROLL_IN_BAND)),
                     "the handling band [Level 1 floor, ceiling]: sys's band is non-empty; the flown law's crossover is inside it"))
        for nm, mine in (("ROLL_TAU_LE_S", dyn.ROLL_TAU), ("I_XX_LE", dyn.I_XX)):
            theirs = getattr(sysm, nm, None)
            if isinstance(theirs, (int, float)):
                rows.append((f"sys.{nm}", theirs, mine, "sys's placeholder against dyn's live figure"))
    if HAVE_PROP:
        mr = pd.MISSION["roc"]
        rows.append(("pd.MISSION['roc'] (m/s)", mr, CLIMB_DESIGN["roc"],
                     "layer 1's mission climb rate against prop's full-throttle BEMT/motor RoC at the station"))
    if HAVE_REC:
        rows.append(("rec.H_MIN_UPSET (m AGL)", H_UPSET_FLOOR, RIDGE_AGL_MIN,
                     "the upset floor against the AGL the worst reactive ridge leaves: margin "
                     f"{RIDGE_MARGIN_TO_FLOOR:.0f} m"))
    return rows


UPSTREAM_ROWS = _upstream_rows()


# ═══════════════════════════════════════════════ 9. REQUIREMENTS
BANK_HOLD_DEG, BANK_HOLD_S = fcs26e.BANK_HOLD_DEG, fcs26e.BANK_HOLD_S
GNSS_TEST_S, ICE_FLOOR_TOL = fcs26e.GNSS_TEST_S, fcs26e.ICE_FLOOR_TOL
TOL_WHM_FRAC = fcs26e.TOL_WHM_FRAC


def _pin_txt(N):
    if N["delta_ok"] is None:
        return "(no offset: the notch misses the margin on the nominal mode)"
    if N["delta_ok"] >= N["half"] - 1e-9:
        return f"+/- {N['half']:.2f} Hz (the whole band)"
    return f"+/- {N['delta_ok']:.2f} Hz"


def requirements_list():
    return [
        ("R-fcs-LE-1", f"Broken-loop sweeps (chirp at each actuator and outer command) in HIL and in flight at the "
         f"{N_COND} conditions of section 1 (cruise, 1.2 Vs, rail exit, icing floor; fits 0 and {NFIT - 1} at least); "
         f"acceptance >= {GM_REQ_DB:.0f} dB / {PM_REQ_DEG:.0f} deg on every loop, measured; the model's worst are "
         f"{PM_WORST:.1f} deg / {GM_WORST:.1f} dB. Roll-rate loop: the measured K_p shall sit at or below the structural "
         f"ceiling (the model gives x{ROLL_GAIN_HEADROOM:.3f} the flown K_p as headroom) and the measured max|L| over 3-5 rad/s shall "
         f"exceed 1 (the model leaves {ROLL_GAIN_LOSS_TO_LOSE_XO * 100:.1f}% of K_p before the crossing is lost); the crossover is "
         f"reported, not graded, inside the sys band (R-sys-LE-10)."),
        ("R-fcs-LE-2", f"GVT on the built 26E-LE airframe (masts, DOM and forward module fitted): inner-loop gain <= "
         f"{-GM_STRUCT_DB:.0f} dB over each measured mode with the notches in; the wing mode located within "
         f"{_pin_txt(NOTCH_ROLL)} of the notch centre {NOTCH_ROLL['f0']:.2f} Hz and the tail-heave mode within "
         f"{_pin_txt(NOTCH_PITCH)} of {NOTCH_PITCH['f0']:.2f} Hz; flutter's centre is {F_WING_HZ:.3f} Hz "
         f"({NOTCH_CENTRE_OFFSET_HZ:+.3f} Hz from the notch)."
         + (" The roll law rests on this GVT: on flutter's un-measured band the roll loop's structural peak is "
            f"{STRUCT_FLUTTER_BAND_LAT:.1f} dB." if ROLL_ON_GVT else "")),
        ("R-fcs-LE-3", f"Gain table loaded in the autopilot: pitch surface gain K_q x (q_ref / q) x {FIT_E_RETUNE:.3f} "
         f"for every fit (the five fits' rigid pitch gain spans x{FIT_SPREAD_E[0]:.2f}-x{FIT_SPREAD_E[1]:.2f}, roll "
         f"x{FIT_SPREAD_A[0]:.2f}-x{FIT_SPREAD_A[1]:.2f}); measured rate-loop gain within 1 dB of the table at "
         f"cruise and at rail exit."),
        ("R-fcs-LE-4", f"Gimbal slew in the loop (R-SD-LE-9): both masts slewing together at sd.T_SLEW_PAIR "
         f"({T_SLEW_PAIR_NM:.3f} N m) in HIL and on the aircraft: heading excursion <= "
         f"{SLEW_PSI_WORST_ARCMIN:.1f} arcmin, rudder <= {SLEW_DR_WORST_DEG:.2f} deg, rudder rate <= "
         f"{SLEW_DR_RATE_WORST:.1f} deg/s; SLEW_MARGIN >= 1 measured (model {SLEW_MARGIN:.0f}, "
         f"limited by {SLEW_LIMITED_BY})."),
        ("R-fcs-LE-5", f"Terrain-following over a surveyed ridge at {H_AGL:,.0f} m AGL: AGL minimum on the "
         f"{100 * RIDGE_FLANKS[-1]:.0f}% flank >= {RIDGE_AGL_MIN:.0f} m reactive (rec's upset floor "
         f"{H_UPSET_FLOOR:.0f} m); Wh per metre from the pack log within {TOL_WHM_FRAC:.0%} of "
         f"{WH_PER_M_CLIMB:.3f} Wh/m."),
        ("R-fcs-LE-6", f"Lost C2 on a single link (no second path): energy-to-home logic in HIL with wind; the "
         f"reserve ({LOST_LINK['E_end']:.0f} Wh) covers the {D_HOME_M / 1000:.0f} km home leg after the "
         f"{T_LOST_LINK_LOITER:.0f} s loiter at the {W_DESIGN:.0f} m/s design headwind with "
         f"{LOST_LINK_RESERVE_RATIO:.1f}x to spare ({LOST_LINK['E_home_design']:.0f} Wh needed); lost-link flight "
         f"test from {D_STANDOFF_MAX_M / 1000:.0f} km behind the FLOT."),
        ("R-fcs-LE-7", f"GNSS-denied flight of {GNSS_TEST_S / S_PER_MIN:.0f} min: dead-reckoning drift within "
         f"{2 * GNSS_DR['sigma_v'] * GNSS_TEST_S:.0f} m (2-sigma, {DR_DRIFT_M_PER_MIN:.0f} m/min)."),
        ("R-fcs-LE-8", "Ice-flag input and the airspeed-command limiter in HIL: the law holds >= "
         + (f"{V_ICE_FLOOR_TAS:.2f} m/s TAS within {ICE_FLOOR_TOL:.1f} m/s from the flag" if V_ICE_FLOOR_TAS else
            "R-ENV-7's floor") + (f"; exit flown inside env's {ICE_ENV['exit_min']:.0f} min" if ICE_ENV['exit_min']
                                  else "") + (f"; heated pitot >= {AIR_DATA['need']:.1f} W (sys budgets "
                                              f"{PITOT_HEAT_W:.1f} W)" if AIR_DATA else "") + "."),
        ("R-fcs-LE-9", f"Motor-out glide and deployment arming on rec's floors in HIL: glide reach {GLIDE_RANGE_M / 1000:.1f} km "
         f"still air from {H_AGL:,.0f} m AGL to {H_UPSET_FLOOR:.0f} m (the wind-corrected reach circle holds the "
         f"recovery point); the {ARMING['t_exposed']:.0f} s climb-out below the upset floor accepted by `ops`."),
        ("R-fcs-LE-10", "Gimbal stow interlock before deployment (R-SD-LE-11), hardware: the deployment-stow line "
         + (f"completes in <= {T_STOW_S:.2f} s against rec's {T_DEPLOY_WINDOW_S:.1f} s window ({STOW['margin']:.2f} s "
            f"margin), release inhibited until both stow switches read az aft, el 0" if STOW else "of pay.INTERLOCKS")
         + "; tested with the crew key out and in."),
        ("R-fcs-LE-11", "The 26E's R-FCS-3 (servo latency), R-FCS-4 (bank hold, rate-only reversion), R-FCS-10 (software "
         "assurance) and R-FCS-12 (arming) stand on the common parts; R-FCS-8 (turret stabilisation loop) is retired "
         "with the turret."),
    ]


REQUIREMENTS = requirements_list()


# ═══════════════════════════════════════════════ 10. ASSUMPTIONS
ASSUMPTIONS = [
    ("the fit schedule keeps the 26E's rule (equalise the rigid DC gain) but no per-fit table is needed: the five LE fits "
     "span a few percent", "the table entry is one scalar per axis, floored to three decimals (FIT_E_RESOLUTION)"),
    ("the 26E's q schedule datum (Q_REF) is kept: the law is unchanged", "the 26E-LE's cruise q is within a percent of it"),
    ("the structural criterion is held with the mode anywhere in the claimed band (low edge, centre, high edge) on every "
     "plant, as the parent's search does", "N_MODE_POS positions per band, parent's value"),
    ("the roll band is the post-GVT band (+/- GVT_TOL of flutter's centre) iff the parent's roll law rests on it",
     "same rule as the 26E (R-FCS-2); flutter's un-measured band is printed beside it"),
    ("the icing-floor plant uses dyn's clean derivatives at R-ENV-7's speed", "iced derivatives are not modelled, as the 26E"),
    ("the slew is the 90 deg accelerate / dwell / decelerate of dyn, both masts together, S-curve ramp from sd",
     "dyn's ASSUMED duty; the response is linear in torque (asserted), so SLEW_MARGIN scales"),
    ("slew limits: servo no-load rate (60 / servo transit time, dyn.ACT_PICKS), sd26e's DR_MAX / DA_MAX travel with "
     "sd's one-pod-broadside rudder already spent", "no load rate-derating; a rate limit at load would lower the margin"),
    ("SLEW_ALPHA_MAX is the per-gimbal angular acceleration at the tolerated torque (sd.ALPHA_SLEW x the margin)",
     "same ramp time, so the tolerated rate scales with it"),
    ("lost link: the aircraft returns to the launch / GCS site, layer 1's one-way TRANSIT_KM, after a loiter; the second "
     "link does not exist", "loiter and winds are the parent's; the C2 edge case at sys.C2_RANGE_FADE_M is printed"),
    ("the end-of-sortie energy is the reserve fraction of layer 1's usable energy", "RESERVE_FRAC of pd"),
    ("GNSS loss uses the parent's dead-reckoning error sources at the 26E-LE's TAS", "parent's ASSUMED sources"),
    ("pitot icing catch and the stall floor rule are the parent's, with env's 26E-LE pitot and iced stall",
     "env owns the numbers"),
]


# ═══════════════════════════════════════════════════════════════ REPORTS
def _eigs_str(zs, k=6):
    zs = sorted(zs, key=lambda z: z.real, reverse=True)
    out, seen = [], set()
    for z in zs:
        if abs(z.imag) < 1e-9:
            out.append(f"{z.real:+.3f}")
        elif z.imag > 0:
            out.append(f"{z.real:+.3f}+/-{z.imag:.3f}j")
        if len(out) >= k:
            break
    return ", ".join(out)


def header_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3: FLIGHT CONTROL (the 26E's law on the 26E-LE's plants)")
    _hr()
    print()
    print("  Layer-3 siblings (guarded imports):")
    for tag, found, err, why in SIBLINGS:
        print(f"    {tag:<8}{'found' if found else 'ABSENT (' + str(err) + ')':<12} {why}")
    print(f"  found: {', '.join(SIB_FOUND)}" + (f"; absent: {', '.join(SIB_MISSING)}" if SIB_MISSING else ""))
    print()
    say(f"The 26E-LE: {MTOW:.2f} kg (26E {pd26e.MTOW:.2f}), station {pd.STATION_ALT:,.0f} m MSL = {H_AGL:,.0f} m AGL, "
        f"cruise {V_CRUISE_TAS:.2f} m/s TAS, {pd.P_CRUISE_W:.0f} W at the pack. The law is `fischer26e_fcs.GAINS`: "
        f"K_q {K_Q_LAW:.4f}, K_p {K_P_LAW:.4f}, K_r {GAINS['K_r']:.4f}, notch sets as designed on the 26E "
        f"(pitch {len(GAINS['notch_long'])}, roll {len(GAINS['notch_lat'])}), surface gains scheduled on q (datum "
        f"{Q_REF:.1f} Pa, the 26E's) and on the fit. Nothing is re-designed.")


def plants_report():
    _hdr(f"1. THE PLANTS — fischer26ele_dyn's derivatives and inertia through fcs26e.plant() ({N_COND} conditions)")
    print(f"  {'#':>2} {'condition':<24}{'V m/s':>7}{'q Pa':>8}{'q_ref/q':>8}{'k_e':>7}{'k_a':>7}{'sp wn':>7}{'sp z':>6}"
          f"{'dr wn':>7}{'dr z':>6}")
    for ci, P in enumerate(PLANTS):
        lg, lt = P["M"]["long"]["sp"], P["M"]["lat"]["dr"]
        print(f"  {ci + 1:>2} {cond_name(ci) + (' *' if P['power_on'] else ''):<24}{P['V']:7.2f}{P['q']:8.1f}"
              f"{P['sched']:8.3f}{P['k_ref_e']:7.3f}{P['k_ref_a']:7.3f}{lg['wn']:7.2f}{lg['zeta']:6.2f}"
              f"{lt['wn']:7.2f}{lt['zeta']:6.2f}")
    print("  (* power-on derivatives at rail exit, A-39). k_e, k_a: rigid DC gain, steady q per elevator, p per aileron.")
    say(f"Fit spread at cruise relative to the full set: pitch rigid gain x{FIT_SPREAD_E[0]:.3f}-x{FIT_SPREAD_E[1]:.3f}, "
        f"roll x{FIT_SPREAD_A[0]:.3f}-x{FIT_SPREAD_A[1]:.3f}. The 26E's own fit table runs down to "
        f"x{FIT_E_26E_MIN:.2f} in pitch (its salvage fit); the 26E-LE's five fits never leave the frame's CG envelope "
        f"by that much, so the fit schedule is not what moves.")


def margins_report():
    _hdr("2. THE 26E DESIGN LAW ON THE 26E-LE PLANTS — MIL-F-9490D margins, structural criterion, re-tune")
    say(f"Rigid loops: >= {GM_REQ_DB:.0f} dB gain margin and >= {PM_REQ_DEG:.0f} deg phase margin (sys / MIL-F-9490D "
        f"table III); structural: inner-loop gain <= {-GM_STRUCT_DB:.0f} dB over the mode anywhere in its band. The "
        f"structural mode is placed at {F_SRC}: wing {F_WING_HZ:.3f} Hz, tail heave {F_TAIL_HZ:.3f} Hz.")
    print()
    print(f"  STRUCTURAL PEAK of the inner rate loop, worst over the band positions, dB (needs <= {-GM_STRUCT_DB:.1f}):")
    print(f"  {'#':>2} {'condition':<24}{'pitch as flown':>15}{'x needed':>10}{'roll as flown':>15}{'x needed':>10}"
          f"{'pitch re-tuned':>16}{'roll re-tuned':>15}")
    for ci in range(N_COND):
        a, p = PEAKS_AS_FLOWN[ci], PEAKS[ci]
        print(f"  {ci + 1:>2} {cond_name(ci):<24}{a['long']:15.2f}{NEED_E[ci]:10.3f}{a['lat']:15.2f}{NEED_A[ci]:10.3f}"
              f"{p['long']:16.2f}{p['lat']:15.2f}")
    print(f"  26E: pitch {fcs26e.DL_STRUCT_PEAK_DB['long']:.2f} dB, roll {fcs26e.DL_STRUCT_PEAK_DB['lat']:.2f} dB (its law "
          f"capped to the criterion on its own plants).")
    say(f"AS FLOWN the law's pitch inner loop reaches {STRUCT_WORST_AS_FLOWN['long']:.2f} dB at "
        f"{cond_name(CI_STRUCT_WORST)}: {STRUCT_WORST_AS_FLOWN['long'] + GM_STRUCT_DB:+.2f} dB over the "
        f"{-GM_STRUCT_DB:.0f} dB criterion — "
        f"{'a FAILURE' if STRUCT_WORST_AS_FLOWN['long'] > -GM_STRUCT_DB else 'met'}; the roll loop reaches "
        f"{STRUCT_WORST_AS_FLOWN['lat']:.2f} dB on the {'post-GVT' if ROLL_ON_GVT else 'flutter'} band "
        f"({'met' if STRUCT_WORST_AS_FLOWN['lat'] <= -GM_STRUCT_DB else 'FAILED'}). "
        f"On flutter's own band the roll peak is {STRUCT_FLUTTER_BAND_LAT:.2f} dB — as on the 26E "
        f"the roll law rests on the GVT (R-fcs-LE-2).")
    print()
    print(f"  WHAT MOVED: the pitch scheduled surface gain x{FIT_E_RETUNE:.3f} on every plant (the worst plant needs "
          f"x{min(NEED_E):.4f}, floored to {1 / FIT_E_RESOLUTION:.3f});")
    print(f"  roll scheduled gain x{FIT_A_RETUNE:.3f}. K_q itself is unchanged: {K_Q_LAW:.4f} -> "
          f"{K_Q_LAW * FIT_E_RETUNE:.4f} at the schedule datum; the structural ceiling on these plants is "
          f"{K_Q_CEILING_LE:.4f} (26E {K_Q_CEILING_26E:.4f}).")
    print(f"  Re-tuned: pitch {STRUCT_WORST['long']:.2f} dB, roll {STRUCT_WORST['lat']:.2f} dB -> structural criterion "
          f"{'MET' if STRUCT_MET else 'FAILED'}.")
    Pw = PLANTS[CI_STRUCT_WORST]
    k_ratio = Pw["k_ref_e"] / P_REF["k_ref_e"]
    need_cruise = min(NEED_E[ci] for ci, P in enumerate(PLANTS) if P["pt"] == 0)
    say(f"Why: the structural path is modelled as G_MODE x the plant's rigid DC gain (sys's rule), so it follows the "
        f"gain the surface sees. At {cond_name(CI_STRUCT_WORST)} the q schedule has lifted the surface gain to "
        f"x{Pw['sched']:.3f} of its datum while the rigid pitch gain is x{k_ratio:.3f} of the design plant's: "
        f"x{Pw['sched'] * k_ratio:.3f}, {20 * math.log10(Pw['sched'] * k_ratio):+.2f} dB. The 26E capped K_q at its own "
        f"plants' worst and its fit table (down to x{FIT_E_26E_MIN:.2f}) kept each fit's rigid gain level; the 26E-LE's "
        f"five fits are within x{FIT_SPREAD_E[0]:.2f}-x{FIT_SPREAD_E[1]:.2f} and carry no entry, so the slow, aft-CG "
        f"plants set the ceiling. The cruise plants alone would need only x{need_cruise:.3f}: a schedule that stops "
        f"lifting the gain below the datum would keep the cruise loop whole — priced, not adopted (one scalar is the "
        f"smaller change to the 26E's table).", 2)
    print()
    print(f"  LOOP MARGINS (worst over {N_COND} conditions; 26E over its {len(fcs26e.PLANTS)}); rigid: "
          f">= {GM_REQ_DB:.0f} dB, >= {PM_REQ_DEG:.0f} deg")
    print(f"  {'loop':<8}{'26E PM':>8}{'26E GM':>8}{'LE flown PM':>13}{'GM':>7}{'LE tuned PM':>13}{'GM up':>7}{'GM dn':>7}"
          f"{'wc rad/s':>10}  {'at':<16}")
    labels = {k: lbl for k, lbl, *_ in BREAKS}

    def _w(s):
        pm = s["pm"][0] if s["pm"] else float("nan")
        gms = [x[0] for x in (s["gm_up"], s["gm_down"]) if x]
        return pm, (min(gms) if gms else None)
    for key, *_ in BREAKS:
        a, b = STATS_AS_FLOWN[key], STATS[key]
        s26 = STATS_26E.get(key)
        pm26, gm26 = _w(s26) if s26 else (None, None)
        pmf, gmf = _w(a)
        pmt, gmt = _w(b)
        gu = b["gm_up"][0] if b["gm_up"] else None
        gd = b["gm_down"][0] if b["gm_down"] else None
        wc = b["wc"][0] if b["wc"] else None
        ci = (b["pm"][1] if b["pm"] else (b["gm_up"][1] if b["gm_up"] else 0))
        f = lambda x, fmt: (format(x, fmt) if x is not None else "-")   # noqa: E731
        print(f"  {key:<8}{f(pm26, '8.1f'):>8}{f(gm26, '8.1f'):>8}{f(pmf, '13.1f'):>13}{f(gmf, '7.1f'):>7}"
              f"{f(pmt, '13.1f'):>13}{f(gu, '7.1f'):>7}{f(gd, '7.1f'):>7}{f(wc, '10.2f'):>10}  {cond_name(ci):<16}")
    print("  ('-': the loop has no crossover or no phase crossing there, so no margin of that kind exists.)")
    say(f"Rigid margins as flown ({len(AS_FLOWN_IDX)} conditions: the extreme fits at every point and the icing floor): "
        f"{N_FAIL_AS_FLOWN} of {len(AS_FLOWN_IDX) * len(BREAKS)} loop-conditions fail; re-tuned (all {N_COND}): {N_FAIL} "
        f"-> {'ALL MET' if MARGINS_ALL_MET else 'NOT all met'}. Worst: {PM_WORST:.1f} deg / {GM_WORST:.1f} dB (26E "
        f"{PM_WORST_26E:.1f} deg / {GM_WORST_26E:.1f} dB). The re-tune costs the pitch inner loop "
        f"{(1 - FIT_E_RETUNE) * 100:.1f}% of its gain, which is {20 * math.log10(FIT_E_RETUNE):+.2f} dB.")


def closed_loop_report():
    _hdr("3. CLOSED-LOOP POLES AND THE DUTCH ROLL (every loop closed, re-tuned law)")
    print(f"  {'#':>2} {'condition':<24}{'max Re 1/s':>12}{'as flown':>10}{'dr wn':>8}{'dr zeta':>9}{'open z':>8}  slowest roots")
    for ci, (P, (el, ea)) in enumerate(zip(PLANTS, CLOSED)):
        d = DR[ci]
        slow = sorted([z for z in el + ea if abs(z) > 1e-6], key=lambda z: z.real, reverse=True)[:2]
        print(f"  {ci + 1:>2} {cond_name(ci):<24}{CL_MAX_RE[ci]:12.5f}{CL_MAX_RE_AS_FLOWN[ci]:10.5f}"
              f"{(d['wn'] if d else float('nan')):8.2f}{(d['zeta'] if d else float('nan')):9.3f}"
              f"{P['M']['lat']['dr']['zeta']:8.3f}  "
              + ", ".join(f"{z.real:+.4f}{('%+.3fj' % z.imag) if abs(z.imag) > 1e-6 else ''}" for z in slow))
    say(f"Closed loop: {CL_VERDICT}; the rightmost root over all {N_COND} conditions is {CL_WORST_RE:+.5f} 1/s (26E "
        f"{CL_WORST_RE_26E:+.5f}; the h and psi integrators sit at the origin with their loops open and are pushed "
        f"left by the outer loops). The yaw damper holds the closed-loop dutch roll at zeta >= {DR_ZETA_MIN:.3f} "
        f"(26E {DR_ZETA_MIN_26E:.3f}, target {fcs26e.ZETA_DR_TARGET:.2f}; open loop {DR_OPEN_ZETA_MIN:.3f}), "
        f"wn >= {DR_WN_MIN:.2f} rad/s (26E {DR_WN_MIN_26E:.2f}).")


def notch_report():
    _hdr("4. THE NOTCHES ON FLUTTER'S BAND, THE GVT PIN AND sys's ASE CEILING")
    say(f"The notch sets are the law's (the 26E's): pitch {len(GAINS['notch_long'])} (tail heave "
        f"{NOTCH_PITCH['f0']:.3f} Hz and tail pitch {GAINS['notch_long'][-1][0] / TWO_PI:.3f} Hz), roll "
        f"{len(GAINS['notch_lat'])} (wing {NOTCH_ROLL['f0']:.3f} Hz). `flutter` puts the 26E-LE's wing mode at "
        f"{F_WING_HZ:.3f} Hz, band {BAND_WING[0]:.2f}-{BAND_WING[1]:.2f} Hz ({BW_WING_HZ:.3f} wide; 26E "
        f"{fcs26e.BW_WING_HZ:.3f}): the centre is {NOTCH_CENTRE_OFFSET_HZ:+.3f} Hz from the notch and the band "
        f"{NOTCH_BAND_WIDEN_HZ:+.3f} Hz wider. The tail modes are the 26E's ({F_TAIL_HZ:.3f}, "
        f"{F_TAIL_PITCH_HZ:.3f}, roll {F_TAIL_ROLL_HZ:.3f} Hz).")
    print()
    for N, nm in ((NOTCH_PITCH, "pitch / tail heave"), (NOTCH_ROLL, "roll / wing")):
        print(f"  {nm}: band {N['band'][0]:.2f}-{N['band'][1]:.2f} Hz, worst plant {cond_name(next(i for i, p in enumerate(PLANTS) if p is N['plant']))}")
        print(f"    {'mode at':<14}{'f Hz':>8}{'peak with notch dB':>20}{'without dB':>13}")
        for lbl, (f, a, b) in N["peaks"].items():
            print(f"    {lbl:<14}{f:8.3f}{a:20.2f}{b:13.2f}")
        cost = f"{N['cost']:+.1f} deg at {N['wc']:.2f} rad/s" if N["cost"] is not None else "no crossover: no phase cost"
        print(f"    phase cost of the notches at the rigid crossover: {cost}; GVT pin for the fixed notch to hold "
              f"{-GM_STRUCT_DB:.0f} dB: {_pin_txt(N)}")
    print()
    if SYS_WC_CEILING and HAVE_SYS:
        say(f"ASE ceilings (sys, R-SYS-9): the structural rule f_struct/5 gives {SYS_WC_CEILING:.2f} rad/s (26E "
            f"{SYS_WC_CEILING_26E:.2f}); sys's band-consistent crossover at the 20 deg notch budget, searched continuously "
            f"in the notch width, is {SYS_WC_MAX_OK:.2f} rad/s (the parent's three-point grid gave 3.14: a staircase), so the "
            f"design ceiling is {SYS_WC_DESIGN:.2f}. The law's roll-rate loop crosses at {W_ROLL_XOVER:.2f} rad/s (26E design "
            f"{W_ROLL_XOVER_26E:.2f}), {abs(SYS_WC_DESIGN / W_ROLL_XOVER - 1):.0%} {'below' if W_ROLL_XOVER <= SYS_WC_DESIGN else 'ABOVE'} the "
            f"design ceiling. At its own structural gain ceiling (K_p {K_P_CEILING_LE:.4f} vs the law's {K_P_LAW:.4f}, K_q ceiling "
            f"{K_Q_CEILING_LE:.4f} vs {K_Q_LAW:.4f}) the full model crosses at {W_ROLL_XOVER_CEIL:.2f} rad/s against sys's "
            f"{SYS_WC_MAX_OK:.2f}: the two modules agree on the ceiling within {abs(W_ROLL_XOVER_CEIL / SYS_WC_MAX_OK - 1):.0%}.")
        say(f"WHY THE NUMBERS MOVED: the loop magnitude is nearly flat below crossover (|L| {ROLL_L_FLAT[0]:.3f}-{ROLL_L_FLAT[1]:.3f} "
            f"over 3-5 rad/s), so the crossover is an ill-conditioned metric: K_p -5 % / +5 % gives {_fx(ROLL_XO_SENS[0])} / "
            f"{_fx(ROLL_XO_SENS[1])}. The 3.14 vs 4.03 disagreement was a definition, not physics: sys's grid fell to its "
            f"narrowest notch, the law flies a wider one.")
        say(f"THE ROLL RULE: the parent's roll-rate crossover rule asks {SYS_WC_WANT:.2f} rad/s (2 x the {1 / dyn.ROLL_TAU:.2f} rad/s break); "
            f"it is {'MET' if ROLL_TRACK_MET else 'NOT MET'} ({W_ROLL_XOVER:.2f} flown, {SYS_WC_DESIGN:.2f} allowed) and cannot be met "
            f"on the frozen wing: it sits {SYS_WC_WANT / SYS_WC_CEILING:.1f}x above the structural ceiling. The handling basis is the roll-mode "
            f"time constant, MIL-F-8785C para 3.3.1.2 Level 1 Class I: Category B (cruise, loiter) <= {SYS_ROLL_TAU_L1_B:.1f} s "
            f"(floor {SYS_WC_NEED_B:.2f} rad/s), Category C (rail launch, recovery) <= {SYS_ROLL_TAU_L1_C:.1f} s; the gate takes the "
            f"stricter, Cat C. The airframe is {dyn.ROLL_TAU:.3f} s, and the "
            f"flown loop's equivalent lag 1/w_c is {ROLL_LAG_EQ_S:.3f} s. The crossover must sit in {SYS_WC_NEED:.2f}-{SYS_WC_DESIGN:.2f} "
            f"rad/s: it is {'inside' if ROLL_IN_BAND else 'OUTSIDE'}. Before the GVT (wider band) the same search admits "
            f"{SYS_WC_PREGVT:.2f} rad/s, so the law as flown rests on R-FCS-2. THE GAIN, WHICH IS WHAT IS BOUNDED: the structural "
            f"ceiling K_p is x{ROLL_GAIN_HEADROOM:.3f} the flown K_p ({K_P_CEILING_LE:.4f} vs {K_P_LAW:.4f}), and a K_p loss of "
            f"{ROLL_GAIN_LOSS_TO_LOSE_XO * 100:.1f}% (1 - 1/max|L| over 3-5 rad/s) removes the crossing. LIMITS OF THIS BASIS: (1) the airframe "
            f"alone is already inside Level 1, so the {SYS_WC_NEED:.2f} rad/s floor constrains nothing and the real gate is the "
            f"{SYS_WC_DESIGN:.2f} rad/s ceiling, i.e. the x{ROLL_GAIN_HEADROOM:.3f} gain headroom; (2) the loop gain is "
            f"flat ({ROLL_L_FLAT[0]:.3f}-{ROLL_L_FLAT[1]:.3f} across the band), so a gain loss of only {ROLL_GAIN_LOSS_TO_LOSE_XO * 100:.1f}% removes the "
            f"crossing altogether and a few percent more moves it by tens of percent: it is a damper loop, and the crossover is a fragile "
            f"number; the quantity to bound is the loop gain against the structural ceiling gain; (3) MIL-F-8785C governs manned aircraft "
            f"and MIL-HDBK-1797 p.836 excludes remotely piloted vehicles, so the basis is an analogy, not a derivation; (4) the "
            f"flown crossover {W_ROLL_XOVER:.2f} rad/s is {'above' if W_ROLL_XOVER > 3.0 else 'below'} the 3 rad/s 1/tau_R at which "
            f"MIL-HDBK-1797 p.533 reports ratings degrading (roll ratcheting, a pilot-in-the-loop effect): information, not a gate.")
        if SYS_ROLL_BASIS_TXT:
            say(SYS_ROLL_BASIS_TXT)


def slew_report():
    _hdr("5. THE GIMBAL SLEW AS A CLOSED-LOOP DISTURBANCE — SLEW_MARGIN")
    say(f"Input: both mast gimbals slewing together, sd.T_SLEW_PAIR = {T_SLEW_PAIR_NM:.3f} N m peak (one gimbal "
        f"{sd.T_SLEW:.3f}), dyn.slew_torque's S-curve ({sd.T_SLEW_RAMP_MS:.0f} ms ramp, {dyn.SLEW_ANGLE_DEG:.0f} deg "
        f"reposition, ASSUMED duty), as a yaw torque through the I_xz-primed column; the lateral model is the "
        f"parent's with all four loops closed, servos, delay and sensor lags; exact ZOH step "
        f"{SLEW_DT_S * 1000:.0f} ms over {SLEW_T_END_S:.0f} s. Nothing here concerns what the gimbals point at (D7).")
    print(f"  {'case':<26}{'psi pk':>8}{'beta':>7}{'phi':>7}{'r pk':>7}{'rudder':>8}{'r rate':>8}{'aileron':>9}"
          f"{'a rate':>8}{'psi end':>9}")
    print(f"  {'':<26}{'arcmin':>8}{'deg':>7}{'deg':>7}{'deg/s':>7}{'deg':>8}{'deg/s':>8}{'deg':>9}{'deg/s':>8}{'arcmin':>9}")
    for ci, s in zip(SLEW_INDEX, SLEW_CLOSED):
        print(f"  {cond_name(ci):<26}{s['psi'] * 60:8.3f}{s['beta']:7.4f}{s['phi']:7.4f}{s['r']:7.4f}{s['dr']:8.4f}"
              f"{s['dr_rate']:8.3f}{s['da']:9.4f}{s['da_rate']:8.3f}{s['psi_end'] * 60:9.3f}")
    o = SLEW_OPEN
    print(f"  {'open loop (dyn check)':<26}{o['psi'] * 60:8.3f}{o['beta']:7.4f}{o['phi']:7.4f}{o['r']:7.4f}")
    say(f"Open loop the heading excursion is {o['psi'] * 60:.2f} arcmin at cruise ({SLEW_OPEN_DYN_PSI_DEG * 60:.2f} by "
        f"dyn's RK4: same plant, same torque); closed loop {SLEW_PSI_CRUISE_ARCMIN:.2f} arcmin at cruise and "
        f"{SLEW_PSI_WORST_ARCMIN:.2f} arcmin at worst, returned to {max(abs(s['psi_end']) for s in SLEW_CLOSED) * 60:.3f} "
        f"arcmin by the end of the window. Linear in torque (x2 torque -> x{SLEW_LIN_X2:.4f}, asserted).")
    print()
    print(f"  {'case':<26}{'rudder rate':>12}{'aileron rate':>14}{'rudder travel':>15}{'aileron travel':>16}   (torque multiples)")
    for ci, lim in zip(SLEW_INDEX, SLEW_LIMITS):
        print(f"  {cond_name(ci):<26}{lim['rate_r']:12.0f}{lim['rate_a']:14.0f}{lim['travel_r']:15.0f}{lim['travel_a']:16.0f}")
    say(f"SLEW_MARGIN = {SLEW_MARGIN:.0f}: the loop tolerates {SLEW_MARGIN:.0f} x sd.T_SLEW_PAIR = {SLEW_T_MAX_NM:.1f} N m "
        f"before the first limit — {SLEW_LIMITED_BY}, at {SLEW_LIMITED_AT} (servo no-load rates {SERVO_RATE_DEG_S['rudder']:.0f} "
        f"deg/s rudder, {SERVO_RATE_DEG_S['aileron']:.0f} deg/s aileron; travel {DR_MAX_DEG:.0f} / {DA_MAX_DEG:.0f} deg "
        f"with {DR_ASYM_DEG:.2f} deg of rudder already holding sd's one-pod-broadside {N_ASYM_NM:.2f} N m). Equivalent "
        f"slew acceleration {SLEW_ALPHA_MAX:.0f} rad/s^2 per gimbal at the same ramp ({SLEW_OMEGA_MAX:.0f} rad/s) "
        f"against sd's {sd.ALPHA_SLEW:.0f} rad/s^2 and {sd.OMEGA_SLEW:.0f} rad/s. The slew is a non-event for the loop; "
        f"R-SD-LE-9 is closed on the loop side.")


def altitude_report():
    _hdr(f"6. ALTITUDE HOLD AT {H_AGL:,.0f} m AGL — ridge cases and Wh per metre")
    print(f"  maximum followable slope = asin(RoC_max / V) at layer 1's cruise speed at each altitude; RoC: {CLIMB_SRC}")
    print(f"    {'terrain m':>10}{'MSL m':>8}{'V m/s':>8}{'RoC m/s':>9}{'slope deg':>11}{'grad %':>8}")
    for e, c in zip(TERRAIN_ELEVS, CLIMB_TABLE):
        print(f"    {e:10.0f}{c['h']:8.0f}{c['V']:8.2f}{c['roc']:9.2f}{c['gamma_deg']:11.2f}{100 * c['grad']:8.1f}")
    c, hot = CLIMB_DESIGN, CLIMB_HOT
    print(f"  design point {c['h']:,.0f} m: RoC {c['roc']:.2f} m/s (26E {fcs26e.CLIMB_DESIGN['roc']:.2f}), "
          f"{c['gamma_deg']:.1f} deg ({100 * c['grad']:.1f}%); hot day ISA {pd.DT_HOT:+.0f} K: {hot['roc']:.2f} m/s.")
    w = WH_M
    print(f"  ENERGY: {w['up']:.3f} Wh per metre of climb at cruise (prop trim map at {ROC_WH_PROBE:.1f} m/s: "
          f"{w['P0']:.0f} -> {w['Pc']:.0f} W); potential {w['ideal']:.3f} Wh/m -> {w['eta_chain']:.0%};")
    print(f"  a metre costs {STATION_S_PER_M:.2f} s of station at {pd.P_CRUISE_W:.0f} W; 100 m of AGL command = "
          f"{100 * WH_PER_M_CLIMB:.1f} Wh; powered-back descent saves {w['down']:.3f} Wh/m.")
    print()
    print(f"  THE {RIDGE_H:.0f} m RIDGE at design cruise ({RIDGE_FRAC_LE:.0%} of the {H_AGL:,.0f} m AGL; the 26E's was "
          f"{RIDGE_FRAC_26E:.0%} of {fcs26e.H_AGL:,.0f} m):")
    print(f"    {'flank':>7}{'run km':>8}{'reactive AGL min m':>20}{'AGL lost %':>12}{'preview km':>12}{'climb Wh':>10}"
          f"{'back Wh':>9}{'net Wh':>8}")
    for r in RIDGES:
        print(f"    {100 * r['flank']:6.0f}%{r['run'] / 1000:8.2f}{r['agl_min']:20.0f}{100 * r['agl_loss'] / H_AGL:12.0f}"
              f"{r['preview'] / 1000:12.2f}{r['E_up']:10.1f}{r['E_back']:9.1f}{r['E_up'] - r['E_back']:8.1f}")
    a = ALT_BUDGET
    say(f"A smaller height means a larger fraction of terrain variation is above you: the worst reactive flank costs "
        f"{RIDGE_FRAC_LOST:.0%} of the height (26E {RIDGE_FRAC_LOST_26E:.0%}) and leaves {RIDGE_AGL_MIN:.0f} m AGL, "
        f"{RIDGE_MARGIN_TO_FLOOR:+.0f} m against rec's {H_UPSET_FLOOR:.0f} m upset floor "
        f"({'above' if RIDGE_MARGIN_TO_FLOOR > 0 else 'BELOW'} it). The climb takes {RIDGES[0]['t_climb']:.0f} s whatever "
        f"the flank; with DEM preview the climb starts up to {RIDGES[-1]['preview'] / 1000:.1f} km before the flank foot.")
    say(f"Altitude loop (the law's, re-tuned): crossover {a['w_h']:.2f} rad/s, K_v {a['Kv']:.3f} 1/s: a ramp at max climb "
        f"is followed {a['e_ramp']:.0f} m low ({100 * a['frac_ramp']:.1f}% of the height; 26E "
        f"{100 * a['frac_ramp_26E']:.1f}%). AGL knowledge (isr): baro-DEM {a['s_baro']:.1f} m 1-sigma = "
        f"{100 * a['frac_baro']:.1f}% of {H_AGL:,.0f} m (26E {100 * a['frac_baro_26E']:.1f}% of its height), GNSS-DEM "
        f"{a['s_gnss']:.1f} m, against the F.7E's {a['s_nordic']:.0f} m Nordic figure.")


def reversion_report():
    _hdr("7. REVERSION — rate-only, GNSS loss, lost C2 on one link, icing, motor-out, stow interlock")
    r = RATE_ONLY
    print("  RATE-ONLY REVERSION (attitude reference lost; pitch-rate damper + airspeed on elevator, roll rate + yaw "
          "damper):")
    print("    slowest longitudinal root per condition: "
          + ", ".join(f"C{ci + 1} {x['long_max']:+.4f}" for ci, x in enumerate(RATE_ONLY_ALL)) + " 1/s")
    print(f"    -> {'stable at every condition' if REV_LONG_STABLE else 'NOT stable everywhere'}"
          + (f"; the cruise phugoid pair {r['ph'].real:+.3f}{r['ph'].imag:+.3f}j (zeta {r['ph_zeta']:.2f})" if r["ph"] else ""))
    if r["T2"]:
        print(f"    roll: spiral {r['lam_open']:+.4f} 1/s open loop -> {r['lam_spiral']:+.4f} with rate loops: doubles in "
              f"{r['T2']:.1f} s; a SHORT-TERM reversion, hand to a second attitude source.")
    else:
        print(f"    roll: spiral {r['lam_open']:+.4f} -> {r['lam_spiral']:+.4f} 1/s: stable hands-off.")
    d = GNSS_DR
    print()
    print("  LOSS OF GNSS (dead reckoning on TAS + magnetometer heading + the last wind estimate):")
    print(f"    velocity error 1-sigma: wind {d['parts'][0]:.2f}, TAS {d['parts'][1]:.2f}, heading {d['parts'][2]:.2f} "
          f"-> {d['sigma_v']:.2f} m/s")
    print(f"    {'after':>10}{'position 1-sigma m':>20}{'AGL 1-sigma m':>16}   ({100 * MAX_TERRAIN_GRAD:.0f}% terrain, "
          f"{H_AGL:,.0f} m AGL)")
    for t, e, agl in d["rows"]:
        print(f"    {t / S_PER_MIN:7.0f} min{e:20.0f}{agl:16.0f}   ({100 * agl / H_AGL:.1f}% of the height)")
    print(f"    {DR_DRIFT_M_PER_MIN:.0f} m/min (26E {DR_DRIFT_M_PER_MIN_26E:.0f}); GNSS loss on station is a return-home event.")
    ll = LOST_LINK
    print()
    print(f"  LOST C2, NO SECOND LINK (Starlink is not fitted; loiter {T_LOST_LINK_LOITER:.0f} s, then home at cruise):")
    print(f"    reserve at the end of the sortie {ll['E_end']:.0f} Wh = {ll['t_avail'] / S_PER_MIN:.0f} min at "
          f"{ll['P']:.0f} W after the loiter")
    print(f"    {'headwind':>10}{'ground speed':>14}{'reach km':>10}{'Wh home':>10}{'Wh from 5 km':>14}{'Wh from C2 edge':>17}")
    for Wd, gs, reach, E_h, E_s, E_c in ll["rows"]:
        print(f"    {Wd:8.0f} m/s{gs:12.1f} m/s{reach / 1000:10.1f}{E_h:10.0f}{E_s:14.0f}{E_c:17.0f}")
    say(f"'Home' is layer 1's {D_HOME_M / 1000:.0f} km station-to-site leg; '5 km' the standoff {D_STANDOFF_MAX_M / 1000:.0f} "
        f"km behind the FLOT; 'C2 edge' sys's {C2_RANGE_M / 1000:.0f} km fade range (26E {fcs26e.C2_RANGE_M / 1000:.0f}). "
        f"The reserve reaches home at {ll['n_home']} of {len(ll['rows'])} winds and covers the design headwind "
        f"{W_DESIGN:.0f} m/s {LOST_LINK_RESERVE_RATIO:.1f}x over; from the C2 edge it would reach at {ll['n_c2']} of "
        f"{len(ll['rows'])} — the aircraft is never that far out ({pd.LINK_RANGE_KM:.0f} km is layer 1's link range). "
        f"The logic works on energy-to-home, not a timer (R-fcs-LE-6).")
    e = ICE_ENV
    print()
    print("  ICING (R-ENV-7: `ops` owns the rule, fcs enforces the speed floor):")
    if AIR_DATA is None:
        print("    env absent: no icing floor to enforce here.")
    else:
        print(f"    ISA at {pd.STATION_ALT:,.0f} m is {e['T_c']:+.1f} C: {'INSIDE' if e['in_band'] else 'outside'} the band "
              f"(it applies on a day {e['dt_window'][0]:+.1f} to {e['dt_window'][1]:+.1f} K off ISA, env); "
              f"limiter floor {V_MIN_CLEAN_TAS:.2f} m/s TAS clean, {V_ICE_FLOOR_TAS:.2f} with the ice flag, ceiling "
              f"{e['ceil']:.2f} m/s TAS (V_D {V_D_EAS:.2f} EAS).")
        print(f"    cruise is {V_CRUISE_TAS:.2f} m/s: the floor {'BINDS, +' + format(e['dv'], '.2f') + ' m/s on entry' if e['binds'] else 'does not bind'}; "
              f"exit within {e['exit_min']:.0f} min (env); the law at the floor (condition {CI_ICE + 1}): margins "
              f"{'all MET' if e['ok_margins'] else 'NOT all met'}, closed loop {'stable' if e['stable'] else 'UNSTABLE'}.")
        a = AIR_DATA
        print(f"    air data: the probe needs {a['need']:.1f} W dry, sys budgets {a['heater']:.1f} W -> "
              f"{'SHORT by ' + format(a['short'], '.1f') + ' W' if a['short'] > 1e-9 else 'adequate, ' + format(-a['short'], '.2f') + ' W spare'}; "
              f"an under-heated probe closes in {a['t_block']:.0f} s")
        print(f"    synthetic airspeed 1-sigma {a['s_syn']:.2f} m/s; iced stall {a['Vs_iced']:.2f} m/s (clean "
              f"{a['Vs_clean']:.2f}); floor {a['V_floor']:.2f} m/s TAS "
              f"({'R-ENV-7' if a['env_binds'] else 'synthetic-airspeed rule'} binds), {a['P_ratio']:.2f}x cruise power "
              f"on the clean polar.")
    g = GLIDE
    print()
    print(f"  MOTOR OUT: best glide L/D {g['ld']:.2f} at {g['V_bg']:.2f} m/s TAS (C_L {g['cl']:.3f}), sink {g['sink']:.2f} m/s")
    print(f"    from {H_AGL:,.0f} m AGL to rec's {H_UPSET_FLOOR:.0f} m floor: {g['rng'] / 1000:.1f} km still air, "
          f"{g['t'] / S_PER_MIN:.0f} min aloft (full height {g['rng_full'] / 1000:.1f} km)")
    for Wd, rg in g["rows"]:
        print(f"      headwind {Wd:4.0f} m/s -> reach {rg / 1000:5.1f} km")
    say(f"The recovery point must lie inside the wind-corrected reach circle at all times; the {D_HOME_M / 1000:.0f} km home "
        f"leg is {'inside' if GLIDE_GE_HOME else 'OUTSIDE'} the still-air reach.")
    g = ARMING
    print()
    print(f"  DEPLOYMENT ARMING on rec's floors: upset floor {H_UPSET_FLOOR:.0f} m AGL, planned level deployment "
          f"{H_LEVEL_DEPLOY:.0f} m ({'ordered' if g['order_ok'] else 'ABOVE the upset floor: inconsistent'}).")
    print(f"    climb-out: WOT RoC {g['roc']:.2f} m/s at {g['V_climb']:.1f} m/s from a {g['h_field']:.0f} m field -> "
          f"{g['t_exposed']:.0f} s ({g['dist_exposed'] / 1000:.1f} km) below the upset floor (26E {ARMING_26E['t_exposed']:.0f} s).")
    print(f"    on station the worst reactive ridge keeps {g['station_margin']:,.0f} m above the floor (26E "
          f"{ARMING_26E['station_margin']:,.0f} m).")
    if STOW:
        s = STOW
        print()
        print(f"  GIMBAL STOW INTERLOCK (pay.INTERLOCKS, R-SD-LE-11; hardware only): trips when '{s['trip']}';")
        print(f"    action: {s['action']}.")
        print(f"    stow time {s['t_stow']:.2f} s against rec's {s['window']:.1f} s window: margin {s['margin']:.2f} s "
              f"-> {'met' if s['ok'] else 'NOT met'}; a mast at el -45 reaches z {s['z_mast_down'] * 1000:+.0f} mm, below the belly "
              f"at {s['z_belly'] * 1000:+.0f} mm.")


def delta_report():
    _hdr("8. DELTA AGAINST THE 26E (the 26E's values read live from fischer26e_fcs / dyn)")
    print(f"  {'quantity':<54}{'26E':>11}{'26E-LE':>11}{'delta':>10}")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name:<54}{a:11.3f}{b:11.3f}{b - a:+10.3f}")
        if cause:
            print(f"      {cause}")


def parent_api_report():
    _hdr("PARENT-API FINDING")
    for k, (fil, fn, binds, did) in enumerate(PARENT_API_FINDINGS, 1):
        print(f"  {k}. {fil}, {fn}")
        say(f"binds: {binds}", 6)
        say(f"done: {did}", 6)
    print("  No parent file was edited.")


def upstream_report():
    _hdr("UPSTREAM FINDING")
    for k, (sym, a, b, why) in enumerate(UPSTREAM_ROWS, 1):
        print(f"  {k}. {sym}: published {a:.4g}, this file {b:.4g}")
        say(why, 6)
    say(f"Layers 1-2 carry no flight-control snapshot (no mass, power or geometry row is fcs's): the numbers this file "
        f"contradicts are siblings' (sys, prop, rec). Layer 2's own statements (sd.DR_SLEW_PAIR_DEG "
        f"{sd.DR_SLEW_PAIR_DEG:.3f} deg static rudder; sd.DR_MAST_ASYM_DEG {DR_ASYM_DEG:.2f} deg) stand: the closed loop's "
        f"worst rudder is {SLEW_DR_WORST_DEG:.3f} deg in the transient.", 2)
    print("  No sibling file was edited.")


def requirements_report():
    _hdr("REQUIREMENTS ISSUED BY THIS MODULE (only a test answers them)")
    for rid, txt in REQUIREMENTS:
        words = (rid + "  " + txt).split()
        line = "  "
        ind = " " * 14
        for wd in words:
            if len(line) + 1 + len(wd) > W and line.strip():
                print(line)
                line = ind + wd
            else:
                line += ("" if line.endswith(" ") or not line.strip() else " ") + wd
        print(line)


def assumptions_report():
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        say(f"* {a}", 2)
        say(why, 6)


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW is layer 1's, not retyped")
    ok(HAVE_DYN and P_REF["V"] == dyn.FLIGHT_POINTS[0][1], "plant 1 is the 26E-LE's design cruise")
    # derivative identity: the rebind wrapper with the 26E's dyn reproduces the parent's plants exactly
    dmax = 0.0
    for ref in fcs26e.PLANTS:
        pt = ref["pt"]
        if isinstance(pt, tuple):
            pt = (pt[0], pt[1], pt[2], pt[3])
        P = plant_on(dyn26e, ref["fit"], pt)
        for key in ("A", "Al", "Be", "BT", "Ba", "Br"):
            a, b = P[key], ref[key]
            flat_a = [x for r in a for x in (r if isinstance(r, list) else [r])]
            flat_b = [x for r in b for x in (r if isinstance(r, list) else [r])]
            dmax = max(dmax, max(abs(x - y) for x, y in zip(flat_a, flat_b)))
        for key in ("k_ref_e", "k_ref_a", "sched", "q", "V"):
            dmax = max(dmax, abs(P[key] - ref[key]))
    ok(dmax == 0.0, f"plant_on(fischer26e_dyn) reproduces fcs26e.PLANTS exactly (max diff {dmax:g})")
    ok(fcs26e.dyn is dyn26e, "the parent's dyn global is restored after every rebind")
    # margin identity on the 26E's plants and the parent's mode frequencies
    tab = margin_table_le(fcs26e.PLANTS, fmode=None)
    worst = 0.0
    for ci, row in enumerate(tab):
        for key, m in row.items():
            r = fcs26e.MARGINS[ci][key]
            for fld in ("pm", "gm_up", "gm_down", "wc"):
                if (m[fld] is None) != (r[fld] is None):
                    ok(False, f"margin {fld} presence differs at {key}")
                if m[fld] is not None:
                    worst = max(worst, max(abs(x - y) / max(1.0, abs(y)) for x, y in zip(m[fld], r[fld])))
            ok(m["ok"] == r["ok"], f"margin verdict {key} reproduced")
    ok(worst < ID_TOL, f"margin_table_le on the 26E's plants reproduces fcs26e.MARGINS (rel diff {worst:.1e} < {ID_TOL:g})")
    for (el, ea), (el0, ea0) in zip(closed_loop_le(fcs26e.PLANTS, fmode=None), fcs26e.CLOSED):
        ok(max(abs(a - b) for a, b in zip(el + ea, el0 + ea0)) < 1e-6, "closed-loop poles on the 26E's plants reproduced")
    # the generic helpers reproduce the parent's figures with the 26E's arguments
    h = fcs26e.pd.CRUISE_ALT
    c26 = climb_generic(pd26e, pd26e.MTOW, lambda V, hh, dT: fcs26e.prop.wot_point(fcs26e.prop.PROP, V, hh, dT)["roc"], h) \
        if fcs26e.HAVE_PROP else None
    if c26:
        ok(abs(c26["roc"] - fcs26e.CLIMB_DESIGN["roc"]) < 1e-9 and abs(c26["D"] - fcs26e.CLIMB_DESIGN["D"]) < 1e-9,
           "climb_generic with the 26E arguments reproduces fcs26e.CLIMB_DESIGN")
        for r0 in fcs26e.RIDGES:
            r1 = ridge_generic(r0["flank"], fcs26e.CLIMB_DESIGN, fcs26e.WH_M, fcs26e.H_AGL, pd26e.MTOW)
            ok(all(abs(r1[k] - r0[k]) < 1e-9 for k in ("agl_min", "preview", "t_climb", "E_up", "E_back", "dw")),
               "ridge_generic with the 26E arguments reproduces fcs26e.RIDGES")
    for Wd in HEADWINDS:
        e0 = fcs26e.energy_to_home(fcs26e.C2_RANGE_M, Wd)
        e1 = energy_to_home_le(fcs26e.C2_RANGE_M, Wd, pd26e.P_CRUISE_W, fcs26e.V_CRUISE_TAS)
        ok((e0 is None and e1 is None) or abs(e0 - e1) < 1e-9, "energy_to_home_le with the 26E arguments reproduces the parent")
    # the parent's sweep grid clusters contain the LE modes
    for f in (F_WING_HZ, F_TAIL_HZ, F_TAIL_PITCH_HZ):
        ok(any(TWO_PI * f0 * 0.6 <= TWO_PI * f <= TWO_PI * f0 * 1.4 for f0 in (fcs26e.F_WING_HZ, fcs26e.F_TAIL_HZ,
                                                                                  fcs26e.F_TAIL_PITCH_HZ)),
           "the parent's sweep clusters contain the 26E-LE's modes")
    # poles: stable or FAILED
    ok(CL_VERDICT == "ALL STABLE", "FAILED: closed-loop poles not all left of the axis on the 26E-LE plants")
    ok(all(r < 0.0 for r in CL_MAX_RE_AS_FLOWN), "as flown the closed loop is also stable (the re-tune is structural, not rigid)")
    # the re-tune does what it says
    ok(STRUCT_MET, "after the re-tune the structural peak meets -GM_STRUCT_DB on every plant and band")
    ok(0.0 < FIT_E_RETUNE <= 1.0 and 0.0 < FIT_A_RETUNE <= 1.0, "scheduled-gain factors in (0, 1]")
    ok(all(abs(P["fit_e"] - FIT_E_RETUNE) < 1e-15 for P in PLANTS), "every plant carries the table's factor")
    # the table the report prints is the table the pass/fail rests on
    ok(n_failed(MARGINS) == N_FAIL and (N_FAIL == 0) == MARGINS_ALL_MET, "failure count is the table's")
    ok(all(math.isfinite(x) for m in MARGINS for r in m.values() for x in (r["peak_db"],)), "margin peaks finite")
    # reversion consistency
    ok(REV_LONG_STABLE or any(r["long_max"] >= 0 for r in RATE_ONLY_ALL), "reversion verdict consistent with its roots")
    # slew: linear, reproduces dyn's open-loop heading, closed loop reduces it, margin positive
    ok(abs(SLEW_OPEN["psi"] * 60 / (SLEW_OPEN_DYN_PSI_DEG * 60) - 1.0) < 0.02,
       "open-loop slew heading reproduces dyn.SLEW_CRUISE (ZOH vs RK4) to 2%")
    ok(abs(SLEW_LIN_X2 - 2.0) < 1e-6, "slew response is linear in torque (x2 -> x2)")
    ok(SLEW_CLOSED[0]["psi"] <= SLEW_OPEN["psi"] * 1.0 + 1e-12, "the closed loop does not worsen the heading excursion")
    ok(SLEW_MARGIN > 0.0 and math.isfinite(SLEW_MARGIN), "SLEW_MARGIN finite and positive")
    ok(abs(SLEW_T_MAX_NM - SLEW_MARGIN * sd.T_SLEW_PAIR) < 1e-12, "tolerated torque = margin x sd.T_SLEW_PAIR")
    # energy
    ok(abs(energy_to_home_le(D_HOME_M, 0.0) - pd.P_CRUISE_W * (T_LOST_LINK_LOITER + D_HOME_M / V_CRUISE_TAS) / S_PER_H) < 1e-9,
       "energy to home at no wind = P (loiter + d / V)")
    es = [r[3] for r in LOST_LINK["rows"]]
    ok(all(es[i] < es[i + 1] for i in range(len(es) - 1)), "energy to home rises with headwind")
    ok(WH_PER_M_CLIMB > WH_M["ideal"], "a metre of climb costs more than its potential energy")
    ok(all(r["agl_min"] <= H_AGL for r in RIDGES), "a reactive ridge never leaves more AGL than flown")
    ok(all(math.isfinite(b) and math.isfinite(a) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(len({rid for rid, _ in REQUIREMENTS}) == len(REQUIREMENTS), "requirement ids unique")
    # roll loop: the reconciliation (sys and fcs on one footing)
    ok(W_ROLL_XOVER_CEIL is not None and W_ROLL_XOVER is not None and W_ROLL_XOVER < W_ROLL_XOVER_CEIL,
       "the flown crossover is below the crossover at the structural gain ceiling")
    ok(ROLL_XO_SENS[1] is not None and ROLL_XO_SENS[1] > W_ROLL_XOVER and (ROLL_XO_SENS[0] is None or ROLL_XO_SENS[0] < W_ROLL_XOVER),
       "the crossover rises with the roll gain")
    ok(ROLL_L_FLAT[1] - ROLL_L_FLAT[0] < 0.1 and ROLL_L_FLAT[0] < 1.0 + 0.1, "loop magnitude flat over 3-5 rad/s (the ill-conditioning claim)")
    if HAVE_SYS:
        ok(abs(W_ROLL_XOVER_CEIL / SYS_WC_MAX_OK - 1.0) < 0.10, "sys and fcs ceilings agree within 10 %")
        ok(W_ROLL_XOVER <= SYS_WC_DESIGN + 1e-9 and ROLL_IN_BAND and not ROLL_TRACK_MET,
           "flown crossover in the band; the parent's roll-rate crossover rule is not met")
        ok(SYS_WC_NEED < W_ROLL_XOVER, "flown crossover above the handling floor")
        ok(SYS_ROLL_TAU_L1_C == 1.0 and SYS_ROLL_TAU_L1_B == 1.4 and abs(SYS_WC_NEED - 1.0) < 1e-12 and SYS_WC_NEED > SYS_WC_NEED_B,
           "the gate floor is Cat C (1.0 s -> 1.00 rad/s), above the Cat B floor")
        ok(dyn.ROLL_TAU <= SYS_ROLL_TAU_L1_C, "the airframe roll mode is inside the Cat C Level 1 limit")
    ok(abs(ROLL_GAIN_HEADROOM - CEILING_RATIO["lat"]) < 1e-12 and ROLL_GAIN_HEADROOM > 1.0, "roll gain headroom = the structural ceiling ratio, > 1")
    ok(0.0 < ROLL_GAIN_LOSS_TO_LOSE_XO < ROLL_GAIN_HEADROOM - 1.0, "the gain loss that removes the crossing is positive and smaller than the headroom")
    if verbose:
        print(f"  selfcheck: {n} checks passed — plants, margins and poles reproduce the 26E's on the 26E's own inputs "
              f"(identity {ID_TOL:g}); closed loop {CL_VERDICT}.")
    return n


def selfcheck_report():
    _hdr("SELF-CHECK")
    selfcheck(True)


def main():
    header_report()
    plants_report()
    margins_report()
    closed_loop_report()
    notch_report()
    slew_report()
    altitude_report()
    reversion_report()
    delta_report()
    parent_api_report()
    upstream_report()
    _hdr("SELF-CHECK")
    selfcheck(True)
    requirements_report()
    assumptions_report()


if __name__ == "__main__":
    main()
