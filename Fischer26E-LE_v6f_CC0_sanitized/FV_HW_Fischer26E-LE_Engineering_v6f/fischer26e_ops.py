#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — GROUND OPERATIONS, LAYER 3 (`ops`)
================================================

The pneumatic catapult, the launch envelope, the recovery field, the day's
sortie timeline and its charging logistics, and the ground-crew hazards for
the 26E ISR mapper. Imports layer 1 (`fischer26e_pd.py`) and layer 2
(`fischer26e_sd.py`) and never redefines a number that exists there; uses the
layer-3 `rec` and `sys` modules when they import, with a stated fallback.

WHAT THIS IS
------------
The layer that turns the aircraft into a sortie. It designs the pneumatic rail
catapult the 26E leaves on — stroke, ISO bore, rope tackle, reservoir volume
and charge pressure, carriage and buffer — by integrating the stroke with an
isentropically drooping reservoir, friction, the rail's rise, drag and the
motor's run-up thrust, and it publishes the g the cooled gimbal sees against
stroke (R-PD-GIMBAL-G). It asks whether the family's 26-M rail can do the job
and answers with energy and g. It writes the launch envelope: the crosswind
rule that layer 2's fins force (R-SD-XWIND), the carriage hold-down, and the
density altitude at which each launch gate fails on a standard and a hot day.
It sizes the recovery field from the descent `rec` integrates and a stated
dispersion model, sets the recovery wind limit, and prices the canopy on the
ground. It lays out the sortie minute by minute, charges the pack on a stated
charger, counts the aircraft, packs, chargers, generator and fuel that hold
one aircraft on station for 24 h, and gives the out-and-back radius against
station time. It closes with the ground-crew hazards: the pack's runaway
energy and storage separation, the propeller at the rail run-up, the
pyrotechnic cutters and the two pressure vessels.

RE-BASELINE 2 (2026-09-28)
--------------------------
Layer 1 now sizes the aircraft to pd.T_ONSTATION_REQ, launches it on this
file's v1 stroke (pd.CAT_STROKE) through pd.launch_case(m, h=, dT=) with the
field's own viscosity (A-27), and carries this file's umbilical in its harness
row. This revision re-sizes the launcher on the new mass and publishes the
stroke against pd's snapshot, re-checks the hot-high corner (A-26/A-28), counts
the 24 h fleet on the shorter sorties, reads `rec`'s re-converged canopy, upset
floor and airbag envelope, and takes ownership of `env`'s icing rule R-ENV-7 as
an operating limit (A-24), importing it when `env` exports it. The comparison
is in a section named RE-BASELINE 2 CONVERGENCE.

WHAT THIS IS NOT
----------------
Not a launcher drawing, not a SORA, not a safety case. The pneumatic chain,
the carriage and the dispersion terms are class figures and say so; the
thermal-runaway figures are battery-fire class numbers and the separation is
a point-source radiation estimate; the procedure times are stated, not timed.
Where only a test or a rehearsal can answer, the file writes a requirement
R-OPS-<n> with its acceptance number.

METHOD AND SOURCES
------------------
Rail: Newton along the rail integrated in distance (RK2) with the reservoir
expanding isentropically (gamma from layer 1) into the swept volume; ISO 15552
bore series and its 10 bar rating; the exit speed, thrust law and climb gate
are layer 1's pd.launch_case() at the field (h, dT). Crosswind: layer 2's
sd.crosswind_limit(), which is V tan(beta_max). Density altitude: pd.isa and
pd.density_altitude. Recovery: `rec`'s descent, wind profile and deployment
height; the touchdown dispersion is a sum of independent errors with the gust
term as a random walk (Taylor: variance 2 sigma_u^2 T_L t) and the 95 % radius
of a circular normal. Charging: `sys`'s charger, coulombic and generator
figures through a CC-CV law that reproduces sys.charge_case(). Transit:
pd.power_required_level() at the cruise density. Hazards: NFPA 855 (2023) for
the storage group and spacing, SFPE and API 521 radiant thresholds with a
point-source model, NFPA 69's 25 % LFL rule, IATA PI 965's 30 % SOC,
ISO 11228-1 lifting reference, FAA AC 20-128A's fragment sector, 2014/29/EU and
2014/68/EU for the vessels, the Brode expression for stored pressure energy.
Everything assumed rather than derived or cited is marked ASSUMED and listed
at the end.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd

try:                                   # layer-3 sibling: used when present, never required
    import fischer26e_rec as rec
    HAVE_REC = True
except Exception:                      # ImportError, or a sibling that fails to import
    rec = None
    HAVE_REC = False
_SYS_NEEDS = ("CRYO_COOLDOWN_MIN", "T_LAUNCH_S", "T_POSTLAND_S", "TURNAROUND_MIN", "HOTEL_PRELAUNCH_W",
              "HOTEL_STATION_W", "CHARGER_P_W", "CHARGER_P_BIG_W", "ETA_CHARGER", "ETA_COULOMB", "CHARGE_C_MAX",
              "CV_TAIL_FRAC", "GENSET_L_PER_KWH", "T_CHARGE_MIN_C", "TR_HEAT_KJ_PER_WH", "C2_RANGE_M",
              "PACKS_FOR_CONTINUOUS", "T_SORTIE_H", "CHARGE")
try:
    import fischer26e_sys as sysm      # named sysm: `sys` is the stdlib module's name
    # `sys` imports this file too (for the umbilical and the pack count): when it
    # is the one importing, it is only partly initialised here — treat it as
    # absent so this file completes and hands sys real numbers, not a crash.
    HAVE_SYS = all(hasattr(sysm, a) for a in _SYS_NEEDS)
    if not HAVE_SYS:
        sysm = None
except Exception:
    sysm = None
    HAVE_SYS = False
try:                                   # env owns the icing physics; ops owns the operating limit (A-24)
    import fischer26e_env as env
    HAVE_ENV = True
except Exception:
    env = None
    HAVE_ENV = False

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
RHO_SL = pd.RHO_SL
SF_ULT = sd.SF_ULT
V_S1 = sd.V_S1                              # m/s, 1 g stall at sea level, MTOW
CAT_G_MAX = pd.CAT_G_MAX                    # g allowable on gimbal and pack (ASSUMED in pd)
CAT_CLIMB_GATE = pd.CAT_CLIMB_GATE          # climb gradient at release (pd)
XWIND_LIMIT_L2 = sd.crosswind_limit()       # m/s at 1.2 V_S1, sea level (R-SD-XWIND)
XWIND_REQ_L2 = sd.V_XWIND_LAUNCH            # m/s, layer 2's stated requirement
REC_SRC = "rec (layer 3)" if HAVE_REC else "own integration on sd.canopy_area() (rec absent)"
SYS_SRC = "sys (layer 3)" if HAVE_SYS else "fallback values restated from sys (sys absent)"
ENV_SRC = "env (layer 3)" if HAVE_ENV else "env absent: its R-ENV-7 rule restated from its text"
LISTING_W = 96                              # columns of the printed listing (house style 80-96)
_builtin_print = print


def print(*args, sep=" ", end="\n"):
    """The listing's print: any line wider than LISTING_W is wrapped at word
    boundaries with a hanging indent, so the listing stays inside the house
    width without every report line being hand-broken."""
    text = sep.join(str(a) for a in args)
    for line in text.split("\n"):
        if len(line) <= LISTING_W:
            _builtin_print(line, end=end if line is text.split("\n")[-1] else "\n")
            continue
        ind = len(line) - len(line.lstrip(" "))
        hang = " " * (ind + 4)
        cur = line[:ind]
        first = True
        for w in line.split():
            lead = "" if cur.strip() == "" else " "
            if len(cur) + len(lead) + len(w) > LISTING_W and cur.strip():
                _builtin_print(cur)
                cur = hang + w
                first = False
            else:
                cur = cur + lead + w
        _builtin_print(cur, end=end)
        del first


def _z(x):
    """Print -0 as 0."""
    return 0.0 if abs(x) < 0.5 else x


KJ = 1000.0                                 # J per kJ — unit conversion
S_PER_MIN, S_PER_H, MIN_PER_H, H_PER_DAY = 60.0, 3600.0, 60.0, 24.0
PA_PER_BAR = 1.0e5                          # unit conversion
L_PER_M3 = 1000.0                           # unit conversion
J_PER_WH = 3600.0                           # unit conversion
TNT_J_PER_KG = 4.184e6                      # J per kg TNT — the conventional equivalence


def _hdr(title):
    print()
    print("=" * 88)
    print(title)
    print("=" * 88)


def p_ambient(h, dT=0.0):
    """Static pressure (Pa) at geopotential altitude h on a dT day. pd.isa()
    returns density and temperature at constant pressure, so p = rho R T."""
    rho, T, _ = pd.isa(h, dT)
    return rho * pd.R_AIR * T


# ─────────────────────────────────────── 1. the pneumatic catapult (R-PD-GIMBAL-G)
# The launcher: a rolling carriage on a rail, pulled through a rope tackle by a
# single double-acting pneumatic cylinder fed from an air reservoir through a
# large poppet valve. The tackle turns a short cylinder stroke into a long rail
# stroke; the reservoir volume sets how far the force droops as the gas
# expands. The aircraft sits on the carriage by its catapult shoe (layer 1's
# `catapult shoe` row, layer 2's joint 4b) and leaves it at the end of stroke;
# a hydraulic buffer stops the carriage.
CARRIAGE_MASS_FRAC = 0.15   # carriage / launched aircraft mass — ASSUMED: 10-20%
#                             is the band for aluminium shuttles on 25-75 kg
#                             pneumatic UAV launchers (cradle, rollers, hook)
CARRIAGE_MASS = CARRIAGE_MASS_FRAC * MTOW
CARRIAGE_L = 0.60           # m of rail the carriage occupies — ASSUMED
MU_RAIL = 0.05              # rolling carriage on the rail, rollers + wipers — ASSUMED
RAIL_ELEV_DEG = 10.0        # rail elevation above the horizon — ASSUMED, the
#                             customary 8-15 deg of pneumatic UAV rails
TACKLE_N = 4                # rope tackle ratio, rail travel / cylinder travel — ASSUMED
ETA_SHEAVE = 0.975          # per sheave pass, a ball-bearing sheave on Dyneema — ASSUMED
ETA_TACKLE = ETA_SHEAVE ** TACKLE_N
ETA_CYL = 0.92              # cylinder force / p A: seal and guide friction — ASSUMED,
#                             ISO 15552 cylinders lose 5-10 % to seals
ETA_VALVE = 0.90            # piston gauge pressure / reservoir gauge pressure at
#                             the stroke's flow rate, a 1-in poppet valve — ASSUMED
V_DEAD_FRAC = 0.10          # cylinder dead volume + hose / swept volume — ASSUMED
P_WORK_MAX_BARG = 10.0      # bar gauge — ISO 15552 cylinder maximum working
#                             pressure, CITED (the standard's rating class)
P_DESIGN_FRAC = 0.80        # the design corner is flown at <= this x P_WORK_MAX,
#                             leaving pressure for the envelope above it — a decision
DROOP_MIN = 0.85            # reservoir gauge pressure at end of stroke / at start
#                             — a decision: bounds peak/mean force near 1.08
BORES_MM = (32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 320)   # ISO 15552 bore series
BRAKE_G = 15.0              # carriage deceleration in the buffer (carriage alone) — ASSUMED
VEHICLE_LOAD_L = 3.2        # m, load length of a 1-t utility trailer / light-4x4
#                             pickup bed with the tailgate down — ASSUMED
RAIL_SECTIONS_MAX = 2       # the rail folds once for transport — a decision
STROKE_STEP = 0.25          # m, stroke resolution the design picks on
N_X_STEPS = 200             # integration steps along the stroke (RK2 in x)

# The family launcher (the 26-M's rail) and the build page's rail
FAMILY_RAIL_L = 6.0         # m, the 26-M's launcher rail — CITED (brief / F.M build)
FAMILY_RAIL_E_J = 10500.0   # J, its rated launch energy — CITED (same)
LAUNCH_CORNER = (pd.FIELD_ELEV_MAX, pd.DT_HOT)   # the worst field: 1,500 m, ISA+35


def _chain_eta():
    """Reservoir gauge pressure -> force on the carriage, per unit (p A / N)."""
    return ETA_VALVE * ETA_CYL * ETA_TACKLE


def launch_point(h, dT=0.0, m=None):
    """Layer 1's launch case at a field (h, dT): pd.launch_case(m, h=, dT=),
    which since re-baseline 2 takes the field's own temperature and viscosity
    (A-27; v1 took a bare density). Returns its dict plus rho, T, p, and the
    density altitude."""
    m = MTOW if m is None else m
    rho, T, mu = pd.isa(h, dT)
    lc = dict(pd.launch_case(m=m, h=h, dT=dT))
    lc.update(rho=rho, T_amb=T, mu=mu, p=p_ambient(h, dT), h=h, dT=dT,
              DA=pd.density_altitude(h, dT))
    return lc


def launch_grad_true_mu(h, dT=0.0, m=None):
    """The launch climb gradient with the viscosity OF THE FIELD, rebuilt here
    from pd's thrust and pd.power_required_level(). v1 of pd evaluated the
    drag on sea-level viscosity (U-1 / A-27); pd now takes (h, dT), and this
    is the check that it does: the two must agree."""
    m = MTOW if m is None else m
    lc = launch_point(h, dT, m)
    _, _, _, D = pd.power_required_level(m, lc["V_exit"], lc["rho"], lc["mu"], hotel=0.0)
    return (lc["T"] - D) / (m * G0), D


_TD_CACHE = {}


def _td_coeffs(rho, mu):
    """Shaft power, static thrust and zero-lift CD0 at a field, evaluated once
    at the sea-level exit speed (the rail run spans 0..V_exit; CD0 moves with
    Re by a few per cent over it and the drag is ~0.3 % of the energy)."""
    key = (round(rho, 9), round(mu, 15))
    if key not in _TD_CACHE:
        V_ref = pd.CAT_EXIT_V_FACTOR * V_S1
        P_sh = pd.shaft_power_available(V_ref, rho)
        _TD_CACHE[key] = (P_sh, pd.static_thrust(P_sh, rho), pd.drag_polar(V_ref, rho, mu)[0])
    return _TD_CACHE[key]


def _thrust_drag(V_air, rho, mu, m):
    """Motor thrust (layer 1's construction: P eta / V capped by the static
    value, the motor at its continuous rating on the rail) and zero-lift drag
    of the aircraft on the carriage, at the airspeed V_air."""
    P_sh, T_st, CD0 = _td_coeffs(rho, mu)
    T = T_st if V_air <= 1e-9 else min(P_sh * pd.ETA_PROP_CLIMB / V_air, T_st)
    D = 0.5 * rho * V_air * V_air * pd.S_REF * CD0
    return T, D


def reservoir_for_droop(bore, stroke, droop=DROOP_MIN, p0_g=None, p_atm=None):
    """The reservoir volume (m^3) at which the gauge pressure has fallen to
    `droop` x its start value at the end of stroke, isentropic expansion into
    the swept + dead volume. Bisection on V0."""
    p_atm = pd.P_SL if p_atm is None else p_atm
    p0_g = P_DESIGN_FRAC * P_WORK_MAX_BARG * PA_PER_BAR if p0_g is None else p0_g
    A = math.pi * bore ** 2 / 4
    Vs = A * stroke / TACKLE_N
    Vd = V_DEAD_FRAC * Vs

    def ratio(V0):
        p_end = (p0_g + p_atm) * ((V0 + Vd) / (V0 + Vd + Vs)) ** pd.GAMMA
        return (p_end - p_atm) / p0_g

    lo, hi = 1e-5, 10.0
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        if ratio(mid) < droop:
            lo = mid
        else:
            hi = mid
    return hi


def stroke_run(p0_g, bore, V0, stroke, h=0.0, dT=0.0, headwind=0.0, m=None,
               m_car=None, n_steps=N_X_STEPS):
    """Integrate one launch along the rail in distance x. State: v^2. The
    reservoir + dead volume expands isentropically into the swept cylinder; the
    piston sees ETA_VALVE of the reservoir gauge pressure; the cylinder loses
    1-ETA_CYL to its seals; the tackle multiplies travel by TACKLE_N at
    ETA_TACKLE. Resisted by rail friction, gravity along the rail, and the
    aircraft's zero-lift drag; helped by the motor at full power (the rail
    run-up). Returns exit speed, time, peak and mean specific force on the
    aircraft, and every energy term so the balance can be asserted."""
    m = MTOW if m is None else m
    m_car = CARRIAGE_MASS if m_car is None else m_car
    rho, T_amb, mu = pd.isa(h, dT)
    p_atm = p_ambient(h, dT)
    M = m + m_car
    th = math.radians(RAIL_ELEV_DEG)
    A = math.pi * bore ** 2 / 4
    Vd = V_DEAD_FRAC * A * stroke / TACKLE_N
    Vg0 = V0 + Vd
    p_abs0 = p0_g + p_atm
    F_fric = MU_RAIL * M * G0 * math.cos(th)
    F_grav = M * G0 * math.sin(th)
    dx = stroke / n_steps

    def gauge(x):
        return p_abs0 * (Vg0 / (Vg0 + A * x / TACKLE_N)) ** pd.GAMMA - p_atm

    def accel(x, v2):
        v = math.sqrt(max(v2, 0.0))
        F_car = gauge(x) * A * _chain_eta() / TACKLE_N
        T, D = _thrust_drag(v + headwind, rho, mu, m)
        return (F_car + T - D - F_fric - F_grav) / M, T, D, F_car

    v2, t, x = 0.0, 0.0, 0.0
    W_gas = W_thr = W_drag = 0.0
    a_pk = -1e9
    a0 = accel(0.0, 0.0)[0]
    if a0 <= 0:
        return dict(ok=False, V=0.0, t=float("inf"), n_pk=0.0, n_mean=0.0)
    for i in range(n_steps):
        a1, T1, D1, F1 = accel(x, v2)
        a2, T2, D2, F2 = accel(x + 0.5 * dx, v2 + a1 * dx)     # midpoint (RK2) in x
        v2_new = v2 + 2 * a2 * dx
        if v2_new <= 0:
            return dict(ok=False, V=0.0, t=float("inf"), n_pk=0.0, n_mean=0.0)
        v_avg = 0.5 * (math.sqrt(max(v2, 0.0)) + math.sqrt(v2_new))
        t += dx / v_avg
        W_gas += gauge(x + 0.5 * dx) * A * dx / TACKLE_N
        W_thr += T2 * dx
        W_drag += D2 * dx
        a_pk = max(a_pk, a1, a2)
        x += dx
        v2 = v2_new
    V = math.sqrt(v2)
    a_pk = max(a_pk, accel(stroke, v2)[0])
    W_fric = F_fric * stroke
    PE = F_grav * stroke
    KE_ac = 0.5 * m * v2
    KE_car = 0.5 * m_car * v2
    sin_th = math.sin(th)
    return dict(ok=True, V=V, V_air=V + headwind, t=t, a_pk=a_pk,
                a_mean=v2 / (2 * stroke),
                n_pk=a_pk / G0 + sin_th, n_mean=v2 / (2 * stroke) / G0 + sin_th,
                W_gas=W_gas, W_car=W_gas * _chain_eta(), W_thr=W_thr, W_drag=W_drag,
                W_fric=W_fric, PE=PE, KE_ac=KE_ac, KE_car=KE_car,
                p_end_g=gauge(stroke), p0_g=p0_g, p_atm=p_atm,
                F0=gauge(0.0) * A * _chain_eta() / TACKLE_N)


def solve_p0(V_target, bore, V0, stroke, h=0.0, dT=0.0, headwind=0.0, m=None,
             m_car=None):
    """Reservoir gauge pressure (Pa) that puts the aircraft off the end of the
    rail at the airspeed V_target. Bisection on p0; the exit speed is monotone
    in it. Returns (p0_g, run dict)."""
    lo, hi = 0.0, 5 * P_WORK_MAX_BARG * PA_PER_BAR
    run = None
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        r = stroke_run(mid, bore, V0, stroke, h, dT, headwind, m, m_car)
        if (not r["ok"]) or r["V_air"] < V_target:
            lo = mid
        else:
            hi, run = mid, r
    if run is None:
        run = stroke_run(hi, bore, V0, stroke, h, dT, headwind, m, m_car)
    return hi, run


def brake_length(V, g_brake=BRAKE_G):
    """Buffer run-out to stop the empty carriage from V at g_brake."""
    return V * V / (2 * g_brake * G0)


def rail_length(stroke, V):
    return stroke + CARRIAGE_L + brake_length(V)


def size_launcher(stroke, V_target, h, dT, m=None):
    """Pick the smallest ISO bore whose force at the design pressure (droop
    taken at its mean) delivers V_target over `stroke`, size the reservoir for
    the droop, and solve the pressure the launch actually needs."""
    m = MTOW if m is None else m
    M = m + CARRIAGE_MASS
    th = math.radians(RAIL_ELEV_DEG)
    rho, _, mu = pd.isa(h, dT)
    a_mean = V_target ** 2 / (2 * stroke)
    T, D = _thrust_drag(0.7 * V_target, rho, mu, m)       # a representative mid-stroke value
    F_need = M * a_mean + MU_RAIL * M * G0 * math.cos(th) + M * G0 * math.sin(th) + D - T
    p_design_g = P_DESIGN_FRAC * P_WORK_MAX_BARG * PA_PER_BAR
    p_mean_g = p_design_g * 0.5 * (1 + DROOP_MIN)
    A_req = F_need * TACKLE_N / (_chain_eta() * p_mean_g)
    d_req = math.sqrt(4 * A_req / math.pi)
    bore = None
    for b in BORES_MM:
        if b / 1000.0 >= d_req:
            bore = b / 1000.0
            break
    if bore is None:
        return None
    V0 = reservoir_for_droop(bore, stroke, p_atm=p_ambient(h, dT))
    p0, run = solve_p0(V_target, bore, V0, stroke, h, dT, m=m)
    return dict(stroke=stroke, bore=bore, d_req=d_req, V0=V0, p0=p0, run=run,
                cyl_stroke=stroke / TACKLE_N, rail=rail_length(stroke, run["V"]),
                sections=math.ceil(rail_length(stroke, run["V"]) / VEHICLE_LOAD_L),
                F_need=F_need)


def stored_energy(p0_g, V0, p_atm=None):
    """Isentropic expansion work of the reservoir to ambient (the energy the
    charged reservoir holds) and the Brode blast energy (p - p_a) V / (gamma-1)
    the pressure-vessel hazard is judged on."""
    p_atm = pd.P_SL if p_atm is None else p_atm
    p0 = p0_g + p_atm
    g = pd.GAMMA
    W_isen = p0 * V0 / (g - 1) * (1 - (p_atm / p0) ** ((g - 1) / g)) - p_atm * V0 * \
        ((p0 / p_atm) ** (1 / g) - 1)
    brode = p0_g * V0 / (g - 1)
    return W_isen, brode


# The design: the launch corner's exit speed, the smallest stroke that holds
# the gimbal's g at that corner and folds onto the vehicle.
LC_SL = launch_point(0.0, 0.0)
LC_DESIGN = launch_point(pd.FIELD_ELEV_DESIGN, 0.0)
LC_CORNER = launch_point(*LAUNCH_CORNER)
V_EXIT_CORNER = LC_CORNER["V_exit"]           # m/s airspeed the rail must give at the corner
STROKES_TABLE = tuple(2.0 + 0.5 * i for i in range(9))    # 2.0 .. 6.0 m


def _pick_stroke():
    s = 1.0
    while s <= FAMILY_RAIL_L + 1e-9:
        d = size_launcher(s, V_EXIT_CORNER, *LAUNCH_CORNER)
        if d is not None and d["run"]["n_pk"] <= CAT_G_MAX and d["sections"] <= RAIL_SECTIONS_MAX:
            return d
        s += STROKE_STEP
    return None


LAUNCHER = _pick_stroke()
assert LAUNCHER is not None, "no stroke both holds the g limit and folds onto the vehicle"
STROKE = LAUNCHER["stroke"]                 # m, the rail stroke adopted
BORE = LAUNCHER["bore"]                     # m, ISO 15552 bore adopted
V_RES = LAUNCHER["V0"]                      # m^3, reservoir volume
P0_CORNER_G = LAUNCHER["p0"]                # Pa gauge, reservoir charge at the corner
RAIL_L = LAUNCHER["rail"]                   # m, rail length overall
CYL_STROKE = LAUNCHER["cyl_stroke"]         # m, the cylinder's own stroke
N_X_PEAK_CORNER = LAUNCHER["run"]["n_pk"]   # g, peak specific force on the aircraft
RUN_CORNER = LAUNCHER["run"]


def launch_on(h, dT=0.0, headwind=0.0, m=None):
    """The ADOPTED launcher at a field: the pressure it needs for layer 1's exit
    speed there, and the resulting run."""
    lc = launch_point(h, dT, m)
    p0, run = solve_p0(lc["V_exit"], BORE, V_RES, STROKE, h, dT, headwind, m)
    return p0, run, lc


P0_SL_G, RUN_SL, _ = launch_on(0.0, 0.0)
P0_DESIGN_G, RUN_DESIGN, _ = launch_on(pd.FIELD_ELEV_DESIGN, 0.0)
E_STORED_CORNER, E_BRODE_CORNER = stored_energy(P0_CORNER_G, V_RES, LC_CORNER["p"])
E_STORED_MAX, E_BRODE_MAX = stored_energy(P_WORK_MAX_BARG * PA_PER_BAR, V_RES)
PSV_BAR_L = P_WORK_MAX_BARG * V_RES * L_PER_M3      # bar L, the vessel's PS.V


def catapult_report():
    _hdr("1. THE PNEUMATIC CATAPULT — stroke, bore, reservoir, carriage, g on the gimbal")
    print(f"  layer 1's launch rule: release at {pd.CAT_EXIT_V_FACTOR:.1f} Vs (pd.launch_case at the field's h and dT)")
    print(f"  {'field':34s}{'rho':>7s}{'DA m':>8s}{'Vs':>7s}{'V_exit':>8s}{'KE J':>8s}{'grad':>7s}")
    for lbl, lc in (("sea level, ISA", LC_SL), (f"{pd.FIELD_ELEV_DESIGN:,.0f} m design field, ISA", LC_DESIGN),
                    (f"{LAUNCH_CORNER[0]:,.0f} m, ISA{LAUNCH_CORNER[1]:+.0f} (THE CORNER)", LC_CORNER)):
        print(f"  {lbl:34s}{lc['rho']:7.3f}{_z(lc['DA']):8.0f}{lc['V_s']:7.2f}{lc['V_exit']:8.2f}{lc['KE']:8.0f}"
              f"{lc['grad']:7.3f}")
    print(f"  the build page sized its {pd.CAT_RAIL_L:.1f} m LE rail on {pd.CAT_KE_L1:,.0f} J at {pd.CAT_EXIT_V_L1:.0f} m/s; "
          f"at the frozen {MTOW:.2f} kg the sea-level launch is {LC_SL['KE']:,.0f} J "
          f"({LC_SL['KE']/pd.CAT_KE_L1:.2f}x) and the corner {LC_CORNER['KE']:,.0f} J ({LC_CORNER['KE']/pd.CAT_KE_L1:.2f}x)")
    a25 = LC_CORNER["V_exit"] ** 2 / (2 * pd.CAT_RAIL_L) / G0 + math.sin(math.radians(RAIL_ELEV_DEG))
    print(f"  on the build page's {pd.CAT_RAIL_L:.1f} m rail the corner needs {a25:.2f} g mean even with an ideal constant "
          f"force -> {'within' if a25 <= CAT_G_MAX else 'ABOVE'} the {CAT_G_MAX:.1f} g allowable (R-PD-GIMBAL-G)")
    print()
    print(f"  LAUNCHER MODEL: carriage {CARRIAGE_MASS:.2f} kg ({CARRIAGE_MASS_FRAC:.0%} MTOW, ASSUMED) on a rail at "
          f"{RAIL_ELEV_DEG:.0f} deg, mu {MU_RAIL:.2f}; {TACKLE_N}:1 rope tackle (eta {ETA_TACKLE:.3f} = "
          f"{ETA_SHEAVE}^{TACKLE_N}); ISO 15552 cylinder (seal eta {ETA_CYL:.2f}); poppet valve (pressure eta "
          f"{ETA_VALVE:.2f}); reservoir sized so the gauge pressure droops to {DROOP_MIN:.0%} at end of stroke "
          f"(isentropic, gamma {pd.GAMMA}), dead volume {V_DEAD_FRAC:.0%} of swept; the motor at its continuous "
          f"rating on the rail (layer 1's thrust law); zero-lift drag charged. Reservoir-to-carriage chain eta "
          f"{_chain_eta():.3f}; design pressure <= {P_DESIGN_FRAC:.0%} x the {P_WORK_MAX_BARG:.0f} bar(g) ISO 15552 "
          f"rating at the corner.")
    print()
    print(f"  STROKE vs g at the corner ({V_EXIT_CORNER:.2f} m/s, zero wind), vehicle load length {VEHICLE_LOAD_L:.1f} m, "
          f"rail folds into <= {RAIL_SECTIONS_MAX} sections")
    print(f"  {'stroke m':>9s}{'bore mm':>8s}{'V_res L':>8s}{'p0 bar':>7s}{'mean g':>7s}{'peak g':>7s}{'t s':>6s}"
          f"{'rail m':>7s}{'sect':>5s}  verdict")
    rows = []
    for s in STROKES_TABLE:
        d = size_launcher(s, V_EXIT_CORNER, *LAUNCH_CORNER)
        if d is None:
            print(f"  {s:9.2f}  no ISO bore large enough")
            continue
        r = d["run"]
        okg = r["n_pk"] <= CAT_G_MAX
        okv = d["sections"] <= RAIL_SECTIONS_MAX
        rows.append((s, d))
        print(f"  {s:9.2f}{d['bore']*1000:8.0f}{d['V0']*L_PER_M3:8.1f}{d['p0']/PA_PER_BAR:7.2f}{r['n_mean']:7.2f}"
              f"{r['n_pk']:7.2f}{r['t']:6.2f}{d['rail']:7.2f}{d['sections']:5d}  "
              f"{'g OK' if okg else 'g FAILS'}, {'folds' if okv else 'does NOT fit'}")
    print()
    r = RUN_CORNER
    print(f"  ADOPTED: stroke {STROKE:.2f} m, rail {RAIL_L:.2f} m ({LAUNCHER['sections']} sections of <= "
          f"{VEHICLE_LOAD_L:.1f} m), bore {BORE*1000:.0f} mm (required {LAUNCHER['d_req']*1000:.1f}), cylinder stroke "
          f"{CYL_STROKE*1000:.0f} mm, reservoir {V_RES*L_PER_M3:.1f} L, carriage buffer "
          f"{brake_length(r['V'])*1000:.0f} mm at {BRAKE_G:.0f} g")
    print(f"  {'field':16s}{'p0 bar(g)':>10s}{'V m/s':>8s}{'t s':>7s}{'mean g':>8s}{'peak g':>8s}{'end bar(g)':>12s}")
    for lbl, p0, rr in (("sea level ISA", P0_SL_G, RUN_SL), (f"{pd.FIELD_ELEV_DESIGN:,.0f} m ISA", P0_DESIGN_G, RUN_DESIGN),
                        ("the corner", P0_CORNER_G, RUN_CORNER)):
        print(f"  {lbl:16s}{p0/PA_PER_BAR:10.2f}{rr['V_air']:8.2f}{rr['t']:7.2f}{rr['n_mean']:8.2f}{rr['n_pk']:8.2f}"
              f"{rr['p_end_g']/PA_PER_BAR:12.2f}")
    print(f"  ENERGY at the corner: gas work {r['W_gas']:,.0f} J x chain eta {_chain_eta():.3f} = {r['W_car']:,.0f} J at "
          f"the carriage, + motor {r['W_thr']:,.0f} J = aircraft KE {r['KE_ac']:,.0f} + carriage KE {r['KE_car']:,.0f} "
          f"(into the buffer) + rise {r['PE']:,.0f} + rail friction {r['W_fric']:,.0f} + drag {r['W_drag']:,.0f} J. The "
          f"reservoir holds {E_STORED_CORNER/KJ:.1f} kJ isentropic at the corner charge ({E_STORED_MAX/KJ:.1f} kJ at "
          f"{P_WORK_MAX_BARG:.0f} bar); the stroke uses {r['W_gas']/E_STORED_CORNER:.0%} of it.")
    print(f"  R-PD-GIMBAL-G is now a number, not a rail length: the gimbal sees {N_X_PEAK_CORNER:.2f} g peak at the "
          f"corner and {RUN_DESIGN['n_pk']:.2f} g at the design field; the turret's shock rating shall be >= "
          f"{N_X_PEAK_CORNER:.2f} g x {SF_ULT} = {N_X_PEAK_CORNER*SF_ULT:.2f} g along x for "
          f"{RUN_CORNER['t']*1000:.0f} ms (R-OPS-1)")
    return rows


# ───────────────────────────────────────── 1b. can the family launcher do it?
def family_rail():
    """The 26-M's rail (6 m, 10.5 kJ, CITED) with the 26E on it. Its usable
    stroke is the rail less this file's carriage and buffer (the 26-M's own
    carriage figures are not in this package — ASSUMED equal). Its 10.5 kJ is
    read two ways, because the citation does not say which: as the work it can
    put into carriage + aircraft, and as launched-aircraft kinetic energy."""
    V = V_EXIT_CORNER
    st = FAMILY_RAIL_L - CARRIAGE_L - brake_length(V)
    d = size_launcher(st, V, *LAUNCH_CORNER)
    r = d["run"]
    need_car = r["W_car"] + r["W_thr"]              # everything the carriage must deliver, less the motor's help
    need_car_net = r["W_car"]
    M = MTOW + CARRIAGE_MASS
    th = math.radians(RAIL_ELEV_DEG)
    loss = (MU_RAIL * math.cos(th) + math.sin(th)) * M * G0 * st
    V_max_work = math.sqrt(max(0.0, 2 * (FAMILY_RAIL_E_J + r["W_thr"] - loss - r["W_drag"]) / M))
    V_max_ke = math.sqrt(2 * FAMILY_RAIL_E_J / MTOW)
    return dict(stroke=st, run=r, need=need_car, need_net=need_car_net, V_max_work=V_max_work,
                V_max_ke=V_max_ke, sections=math.ceil(FAMILY_RAIL_L / VEHICLE_LOAD_L), d=d)


FAMILY = family_rail()
FAMILY_MARGIN = FAMILY_RAIL_E_J / FAMILY["need_net"]     # rated / needed at the corner


def rho_for_exit(V_exit, m=None):
    """The density at which layer 1's 1.2 Vs rule asks for V_exit."""
    m = MTOW if m is None else m
    V_s = V_exit / pd.CAT_EXIT_V_FACTOR
    return 2 * m * G0 / (pd.S_REF * pd.CLMAX_3D * V_s ** 2)


def da_of_rho(rho):
    """Standard altitude with density rho (the density altitude). Bisection."""
    lo, hi = -2000.0, 20000.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if pd.isa(mid)[0] > rho:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


FAMILY_DA_LIMIT = da_of_rho(rho_for_exit(FAMILY["V_max_work"]))


def family_report():
    _hdr("1b. THE FAMILY LAUNCHER — can the 26-M's rail launch the 26E?")
    f = FAMILY
    r = f["run"]
    print(f"  26-M rail: {FAMILY_RAIL_L:.1f} m, {FAMILY_RAIL_E_J/KJ:.1f} kJ (CITED). Usable stroke with this file's carriage "
          f"({CARRIAGE_L:.2f} m) and buffer ({brake_length(V_EXIT_CORNER):.2f} m): {f['stroke']:.2f} m")
    print(f"  at the corner ({V_EXIT_CORNER:.2f} m/s): n_x mean {r['n_mean']:.2f} / peak {r['n_pk']:.2f} g "
          f"(vs {N_X_PEAK_CORNER:.2f} g on this file's {STROKE:.2f} m stroke)")
    print(f"  work the carriage must deliver: {f['need_net']:,.0f} J (aircraft KE {r['KE_ac']:,.0f} + carriage "
          f"{r['KE_car']:,.0f} + rise + friction + drag - motor {r['W_thr']:,.0f})")
    print(f"    read as carriage work: {FAMILY_RAIL_E_J:,.0f} / {f['need_net']:,.0f} = {FAMILY_MARGIN:.2f}x -> "
          f"{'IT CAN' if FAMILY_MARGIN >= 1 else 'IT CANNOT'}; it runs out at {f['V_max_work']:.2f} m/s = "
          f"density altitude {FAMILY_DA_LIMIT:,.0f} m")
    print(f"    read as launched KE: up to {f['V_max_ke']:.2f} m/s for {MTOW:.2f} kg -> "
          f"{'IT CAN' if f['V_max_ke'] >= V_EXIT_CORNER else 'IT CANNOT'} ({FAMILY_RAIL_E_J/LC_CORNER['KE']:.2f}x the corner KE)")
    print(f"  transport: {FAMILY_RAIL_L:.1f} m folds into {f['sections']} x {VEHICLE_LOAD_L:.1f} m sections -> "
          f"{'fits' if f['sections'] <= RAIL_SECTIONS_MAX else 'does not fit'} the stated vehicle")
    whole = FAMILY_DA_LIMIT > LC_CORNER["DA"]
    print(f"  VERDICT: the 26-M's rail {'CAN' if FAMILY_MARGIN >= 1 else 'CANNOT'} launch the 26E"
          f"{' across the whole field envelope' if whole else ''} on energy, at {r['n_pk']:.2f} g instead of "
          f"{N_X_PEAK_CORNER:.2f} g — the gentler launch for the cooled gimbal. What it does not have is a cradle "
          f"for the 26E's catapult shoe (layer 1 row 'catapult shoe', layer 2 joint 4b); an adapter cradle is "
          f"R-OPS-2. This file's {STROKE:.2f} m stroke / {RAIL_L:.2f} m rail is the minimum-length alternative, the one "
          f"to build only if the family rail is not in theatre. Both are in the launch-limit table below.")


# ───────────────────────────────────────────── 1c. the launch envelope
GUST_FACTOR = 1.5           # 3-s gust / 10-min mean, open terrain at 10 m — ASSUMED
#                             (ESDU 83045 / WMO band 1.4-1.6)
LULL_FRAC = 0.5             # share of the mean headwind credited to the rail speed
#                             (the aircraft may leave the rail in a lull) — a decision
W_LAUNCH_MAX = 10.0         # m/s, the mean-wind ceiling written for launch — a
#                             decision, bounded below by the hold-down it implies
FIELD_TABLE_H = (0.0, 500.0, 1000.0, 1500.0, 2000.0, 2500.0, 3000.0)
DT_TABLE = (0.0, 15.0, pd.DT_HOT)
H_SEARCH_MAX = 12000.0
DA_SAME_TOL = 5.0           # m: two density altitudes closer than this are "the same" — a reporting threshold


def crosswind_limit_at(V_air):
    """Layer 2's rudder-limited crosswind is V tan(beta_max): beta_max is set by
    the fins alone, so the limit scales with the exit airspeed."""
    return sd.crosswind_limit(V_air)


XWIND_LIMIT_CORNER = crosswind_limit_at(V_EXIT_CORNER)          # m/s, at the corner's exit speed
XWIND_MEAN_LIMIT = XWIND_LIMIT_L2 / GUST_FACTOR                  # m/s mean crosswind, sea level


def heading_tolerance(W_mean, V_air=None):
    """Largest angle (deg) between the rail and the mean wind so the GUST
    crosswind stays inside layer 2's rudder limit; 90 if any heading works."""
    V_air = pd.CAT_EXIT_V_FACTOR * V_S1 if V_air is None else V_air
    lim = crosswind_limit_at(V_air) / GUST_FACTOR
    if W_mean <= lim:
        return 90.0
    return math.degrees(math.asin(lim / W_mean))


def hold_down(W_mean, h=0.0, dT=0.0):
    """Uplift on the aircraft sitting on the carriage in a gust of GUST_FACTOR x
    W_mean at CLmax (the rail incidence puts the wing near its stall angle when
    the gust arrives from ahead) less its weight component: the load the shoe
    latch must hold, N. Negative means the weight holds it."""
    rho = pd.isa(h, dT)[0]
    V = GUST_FACTOR * W_mean
    L = 0.5 * rho * V * V * pd.S_REF * pd.CLMAX_3D
    return L - MTOW * G0 * math.cos(math.radians(RAIL_ELEV_DEG))


W_UPLIFT_ZERO = math.sqrt(2 * MTOW * G0 * math.cos(math.radians(RAIL_ELEV_DEG))
                          / (pd.isa(0.0)[0] * pd.S_REF * pd.CLMAX_3D)) / GUST_FACTOR   # m/s mean, sea level
HOLD_DOWN_N = hold_down(W_LAUNCH_MAX)          # N limit on the shoe latch at the wind ceiling


def headwind_credit(W_mean, delta_deg=0.0):
    return LULL_FRAC * W_mean * math.cos(math.radians(delta_deg))


def _bisect_h(fn, dT, lo=0.0, hi=H_SEARCH_MAX, n=18):
    """The field elevation at which fn(h, dT) crosses zero (fn > 0 below)."""
    if fn(lo, dT) <= 0:
        return lo
    if fn(hi, dT) > 0:
        return float("inf")
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if fn(mid, dT) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _grad_margin(h, dT):
    return launch_point(h, dT)["grad"] - CAT_CLIMB_GATE


def _g_margin(h, dT):
    return CAT_G_MAX - launch_on(h, dT)[1]["n_pk"]


def _p_margin(h, dT):
    return P_WORK_MAX_BARG * PA_PER_BAR - launch_on(h, dT)[0]


def _family_margin(h, dT):
    return FAMILY["V_max_work"] - launch_point(h, dT)["V_exit"]


def launch_limits(dT):
    """Field elevation (and its density altitude) at which each launch gate
    fails on a dT day: layer 1's climb gradient, the gimbal's g on the adopted
    rail, the adopted rail's pressure rating, the family rail's energy."""
    out = {}
    for key, fn in (("grad", _grad_margin), ("g", _g_margin), ("p", _p_margin), ("family", _family_margin)):
        h = _bisect_h(fn, dT)
        out[key] = (h, pd.density_altitude(h, dT) if math.isfinite(h) else float("inf"))
    return out


LIMITS_ISA = launch_limits(0.0)
LIMITS_HOT = launch_limits(pd.DT_HOT)
DA_GRAD_FAIL_ISA = LIMITS_ISA["grad"][1]       # m, density altitude where the launch climb gate fails
DA_GRAD_FAIL_HOT = LIMITS_HOT["grad"][1]
H_GRAD_FAIL_ISA = LIMITS_ISA["grad"][0]        # m field elevation, standard day
H_GRAD_FAIL_HOT = LIMITS_HOT["grad"][0]        # m field elevation, ISA+35
DA_G_FAIL = LIMITS_ISA["g"][1]                 # m, where the adopted rail exceeds CAT_G_MAX
DA_P_FAIL = LIMITS_ISA["p"][1]                 # m, where it runs out of pressure rating
H_LAUNCH_LIMIT_HOT = min(LIMITS_HOT[k][0] for k in ("grad", "g", "p"))   # m field, ISA+35, adopted rail


def envelope_report():
    _hdr("1c. THE LAUNCH ENVELOPE — crosswind, rail heading, hold-down, hot-and-high")
    print(f"  CROSSWIND. Layer 2's fins hold {XWIND_LIMIT_L2:.2f} m/s at 1.2 V_S1 = {pd.CAT_EXIT_V_FACTOR*V_S1:.2f} m/s "
          f"(sd.crosswind_limit; requirement {XWIND_REQ_L2:.0f} m/s -> R-SD-XWIND "
          f"{'FAILED' if XWIND_LIMIT_L2 < XWIND_REQ_L2 else 'MET'} upstream). The limit is V tan(beta_max), so at the "
          f"corner's {V_EXIT_CORNER:.2f} m/s exit it is {XWIND_LIMIT_CORNER:.2f} m/s. On a GUST crosswind "
          f"(x{GUST_FACTOR} of the mean, ESDU band) the MEAN crosswind limit is {XWIND_MEAN_LIMIT:.2f} m/s. The "
          f"{XWIND_REQ_L2:.0f} m/s requirement is therefore met the only way a {XWIND_LIMIT_L2:.1f} m/s aircraft can "
          f"meet it: the rail is TRAINED INTO WIND (a turntable rail base, R-OPS-3), inside the heading tolerance "
          f"below, never with a tailwind component.")
    print(f"  {'mean wind m/s':>14s}{'heading tol deg':>17s}{'gust xwind at tol':>19s}{'rail-speed credit':>19s}"
          f"{'p0 at 500 m':>13s}{'peak g':>8s}")
    for W in (2.0, 4.0, 6.0, 8.0, W_LAUNCH_MAX, 12.0):
        tol = heading_tolerance(W)
        cr = headwind_credit(W, tol)
        p0, rr, _ = launch_on(pd.FIELD_ELEV_DESIGN, 0.0, headwind=cr)
        print(f"  {W:14.1f}{tol:17.1f}{GUST_FACTOR*W*math.sin(math.radians(min(tol, 90.0))):19.2f}{cr:19.2f}"
              f"{p0/PA_PER_BAR:10.2f} bar{rr['n_pk']:8.2f}")
    print(f"    (credit = {LULL_FRAC:.0%} of the headwind component: the charge is set for a lull, not the mean)")
    print(f"  HOLD-DOWN. A gust from ahead lifts the aircraft off the carriage at CLmax above "
          f"{W_UPLIFT_ZERO:.1f} m/s mean wind; at the {W_LAUNCH_MAX:.0f} m/s launch ceiling the shoe latch holds "
          f"{HOLD_DOWN_N:,.0f} N of uplift ({HOLD_DOWN_N/(MTOW*G0):.2f} W) and releases only at end of stroke (R-OPS-4).")
    print()
    print("  HOT-AND-HIGH on the ADOPTED rail (p0 needed, peak g; layer 1's climb gradient at release)")
    print(f"  {'field':>6s}" + "".join(f"{'DA ISA%+.0f' % dT:>10s}{'p0 bar':>7s}{'g':>6s}{'grad':>6s}" for dT in DT_TABLE))
    for h in FIELD_TABLE_H:
        cells = []
        for dT in DT_TABLE:
            p0, rr, lc = launch_on(h, dT)
            flag = ("P" if p0 > P_WORK_MAX_BARG * PA_PER_BAR else "") + ("G" if rr["n_pk"] > CAT_G_MAX else "") + \
                   ("C" if lc["grad"] < CAT_CLIMB_GATE else "")
            cells.append(f"{_z(lc['DA']):9.0f}{flag:1s}{p0/PA_PER_BAR:7.2f}{rr['n_pk']:6.2f}{lc['grad']:6.3f}")
        print(f"  {h:6.0f}" + "".join(cells))
    print("    flag after the DA: P over the cylinder's pressure rating, G over the gimbal's g, C under the "
          "climb gate")
    print()
    print(f"  WHERE EACH GATE FAILS             {'standard day':>26s}{'ISA+%.0f day' % pd.DT_HOT:>28s}")
    print(f"  {'':34s}{'field m':>12s}{'DA m':>12s}{'field m':>14s}{'DA m':>12s}")
    for key, lbl in (("grad", f"climb gradient {CAT_CLIMB_GATE:.2f} (pd.launch_case)"),
                     ("g", f"gimbal {CAT_G_MAX:.1f} g on the {STROKE:.2f} m rail"),
                     ("p", f"{P_WORK_MAX_BARG:.0f} bar(g) on the {STROKE:.2f} m rail"),
                     ("family", f"energy of the {FAMILY_RAIL_L:.0f} m family rail")):
        a, b = LIMITS_ISA[key], LIMITS_HOT[key]
        print(f"  {lbl:34s}{a[0]:12,.0f}{a[1]:12,.0f}{b[0]:14,.0f}{b[1]:12,.0f}")
    binding = min(("the gimbal's g", DA_G_FAIL), ("the cylinder's pressure rating", DA_P_FAIL),
                  ("the climb gate", DA_GRAD_FAIL_ISA), key=lambda kv: kv[1])
    dda = DA_GRAD_FAIL_HOT - DA_GRAD_FAIL_ISA
    same_da = abs(dda) < DA_SAME_TOL
    print(f"  The launch climb gate fails at density altitude {DA_GRAD_FAIL_ISA:,.0f} m on a standard day and "
          f"{DA_GRAD_FAIL_HOT:,.0f} m on an ISA{pd.DT_HOT:+.0f} day (field {H_GRAD_FAIL_ISA:,.0f} m vs "
          f"{H_GRAD_FAIL_HOT:,.0f} m): "
          + (f"the two DAs coincide to {DA_SAME_TOL:.0f} m, i.e. pd.launch_case still depends on density alone. "
             if same_da else
             f"{dda:+,.0f} m apart — pd.launch_case now takes (h, dT) and the hot day's viscosity (A-27 closed); "
             f"the gap is small because viscosity enters only through Re. ")
          + f"The adopted rail binds first on {binding[0]}, at DA {binding[1]:,.0f} m, "
          f"{binding[1] - LC_CORNER['DA']:+,.0f} m from the corner's DA {LC_CORNER['DA']:,.0f} m the rail was sized on. "
          f"On an ISA{pd.DT_HOT:+.0f} day it launches from fields up to {H_LAUNCH_LIMIT_HOT:,.0f} m (R-OPS-5).")
    g_true, _ = launch_grad_true_mu(*LAUNCH_CORNER)
    print(f"  (this file's own drag with the field's viscosity gives a corner gradient of {g_true:.5f} vs pd's "
          f"{LC_CORNER['grad']:.5f}: {'the same — U-1 is closed upstream' if abs(g_true - LC_CORNER['grad']) < 1e-9 else 'DIFFERENT: U-1 is open'})")


# ──────────────────────── 1d. weather operating limit: icing (R-ENV-7, owned here)
# `env` computes the icing (accretion, iced stall, iced endurance) and writes
# R-ENV-7: no flight in visible moisture between 0 and -20 C. The cross-audit
# (A-24) found no operating rule carrying it; this file owns it as R-OPS-16 and
# `fcs` enforces the iced speed floor. The band is imported when env exports it.
def _env_get(names):
    """The first of `names` env exports (a value, or the result of calling it
    if it is a function), or None. Guarded: env is a sibling that may be
    absent or mid-edit."""
    if not HAVE_ENV:
        return None
    for nm in names:
        try:
            v = getattr(env, nm)
        except AttributeError:
            continue
        try:
            return v() if callable(v) else v
        except Exception:
            return None
    return None


_ICE_BAND = _env_get(("R_ENV7_BAND_C", "ICING_BAND_C", "ICING_LIMIT_BAND_C"))
if _ICE_BAND is not None:
    ICE_T_HI_C, ICE_T_LO_C = max(_ICE_BAND), min(_ICE_BAND)
    ICE_BAND_SRC = "imported from env"
else:
    ICE_T_HI_C = 0.0        # C, top of the visible-moisture band — CITED env R-ENV-7 (its text)
    ICE_T_LO_C = -20.0      # C, bottom of the band — CITED env R-ENV-7 (its text)
    ICE_BAND_SRC = ("env R-ENV-7's text, restated: env exports no band symbol" if HAVE_ENV
                    else "env R-ENV-7's text, restated: env absent")
T_ICED_STATION_H = _env_get(("T_ICING_H",))            # h on station with the icing penalty (env)
T_EXIT_ICE_S = _env_get(("T_TO_FULL_PENALTY_S",))      # s, cloud entry to full ice penalty (env)
_ICED = _env_get(("iced_cruise",))
V_ICED_FLOOR = _ICED.get("V") if isinstance(_ICED, dict) else None   # m/s TAS, 1.3 Vs_iced (env)
ICE_DT_CASES = (pd.DT_COLD, -20.0, -10.0, 0.0, 15.0, pd.DT_HOT)   # K, the days tabled


K_AT_0C = 273.15            # K at 0 C — unit conversion


def t_static_c(h, dT=0.0):
    """Static air temperature (C) at h on a dT day, from pd.isa."""
    return pd.isa(h, dT)[1] - K_AT_0C


def h_of_temp(T_c, dT=0.0):
    """Geopotential altitude (m) at which the static temperature is T_c on a
    dT day; None if it is outside 0..11 km. Bisection on pd.isa."""
    lo, hi = 0.0, 11000.0
    t_lo, t_hi = t_static_c(lo, dT), t_static_c(hi, dT)
    if not (t_hi <= T_c <= t_lo):
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if t_static_c(mid, dT) > T_c:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def icing_band(dT, h_field=None, h_station=None):
    """Where R-ENV-7's band sits on a dT day relative to the sortie: the
    altitude interval [a, b] (MSL, troposphere) in which the static
    temperature is inside the band, the part of the climb from the field to
    station that lies in it, and whether the station is in it."""
    h_field = pd.FIELD_ELEV_DESIGN if h_field is None else h_field
    h_station = pd.CRUISE_ALT if h_station is None else h_station
    H_TOP = 11000.0
    T0, T11 = t_static_c(0.0, dT), t_static_c(H_TOP, dT)
    if T0 < ICE_T_LO_C or T11 > ICE_T_HI_C:
        a = b = None                                   # the band is not in the troposphere this day
    else:
        a = 0.0 if T0 <= ICE_T_HI_C else h_of_temp(ICE_T_HI_C, dT)
        b = H_TOP if T11 >= ICE_T_LO_C else h_of_temp(ICE_T_LO_C, dT)
    crossed = 0.0 if a is None else max(0.0, min(b, h_station) - max(a, h_field))
    T_st = t_static_c(h_station, dT)
    return dict(dT=dT, a=a, b=b, crossed=crossed, T_field=t_static_c(h_field, dT),
                T_station=T_st, station_in=ICE_T_LO_C <= T_st <= ICE_T_HI_C)


T_STATION_ISA_C = t_static_c(pd.CRUISE_ALT)          # C, the design station on a standard day
DT_STATION_ICE = (ICE_T_LO_C - T_STATION_ISA_C, ICE_T_HI_C - T_STATION_ISA_C)   # K: days that put the station in the band
T_STATION_MTN_ISA_C = t_static_c(pd.CRUISE_ALT_MAX)
DT_STATION_ICE_MTN = (ICE_T_LO_C - T_STATION_MTN_ISA_C, ICE_T_HI_C - T_STATION_MTN_ISA_C)
ICE_ROWS = [icing_band(dT) for dT in ICE_DT_CASES]


def icing_report():
    _hdr("1d. WEATHER OPERATING LIMIT — icing in visible moisture (env R-ENV-7, owned here as R-OPS-16)")
    print(f"  band: visible moisture at {ICE_T_HI_C:+.0f} to {ICE_T_LO_C:+.0f} C ({ICE_BAND_SRC}). env finds the aircraft "
          f"cannot carry wing ice protection; ops therefore owns the rule and `fcs` the iced speed floor (A-24).")
    print(f"  {'day':>9s}{'field C':>9s}{'station C':>11s}{'band from m':>12s}{'band to m':>15s}{'climb in band m':>17s}  station")
    for r in ICE_ROWS:
        top = f"{r['a']:,.0f}" if r["a"] is not None else "-"
        bot = f"{r['b']:,.0f}" if r["b"] is not None else "-"
        print(f"  {'ISA%+.0f' % r['dT']:>9s}{r['T_field']:9.1f}{r['T_station']:11.1f}{top:>12s}{bot:>15s}"
              f"{r['crossed']:17,.0f}  {'IN THE BAND' if r['station_in'] else 'clear of it'}")
    print(f"  the {pd.CRUISE_ALT:,.0f} m station sits in the band on days from ISA{DT_STATION_ICE[0]:+.0f} to "
          f"ISA{DT_STATION_ICE[1]:+.0f} ({pd.CRUISE_ALT_MAX:,.0f} m mountain station: ISA{DT_STATION_ICE_MTN[0]:+.0f} to "
          f"ISA{DT_STATION_ICE_MTN[1]:+.0f}); the climb from the {pd.FIELD_ELEV_DESIGN:,.0f} m field crosses it on "
          f"{sum(1 for r in ICE_ROWS if r['crossed'] > 0)} of the {len(ICE_ROWS)} days tabled.")
    if T_ICED_STATION_H is not None:
        print(f"  env: in icing cloud the station time is {T_ICED_STATION_H:.2f} h against the {pd.T_ONSTATION_REQ:.1f} h requirement "
              f"-> {'the requirement survives an encounter' if T_ICED_STATION_H >= pd.T_ONSTATION_REQ else 'the requirement is NOT met in cloud: it holds in clear air only'}")
    if T_EXIT_ICE_S is not None:
        print(f"  env: an inadvertent entry reaches the full ice penalty in {T_EXIT_ICE_S/S_PER_MIN:.1f} min"
              + (f"; the iced speed floor is {V_ICED_FLOOR:.1f} m/s TAS ({pd.CRUISE_VS_MARGIN:.1f} Vs_iced)" if V_ICED_FLOOR else ""))
    print(f"  R-OPS-16: no launch when visible moisture is forecast at {ICE_T_HI_C:+.0f} to {ICE_T_LO_C:+.0f} C anywhere "
          f"between the field and station; on station, leave cloud in that band"
          + (f" within {T_EXIT_ICE_S/S_PER_MIN:.0f} min" if T_EXIT_ICE_S is not None else "")
          + f"; the {pd.T_ONSTATION_REQ:.1f} h requirement and the 24 h fleet below are CLEAR-AIR figures.")


# ─────────────────────────────────────────── 2. recovery field operations
# The canopy, its deployment height and the wind profile come from `rec` when
# it imports; otherwise layer 2's canopy at MTOW and a stated power law.
if HAVE_REC:
    M_SUSP = rec.M_TOTAL_REC                 # kg under the canopy, rec's fixed point
    S_O = rec.S_O                            # m^2
    D_O = rec.D_O                            # m
    D_P = rec.GEO["D_p"]                     # m, inflated projected diameter
    H_DEPLOY = rec.H_DEPLOY_NOM              # m AGL, nominal deployment, level at V_C
    X_LINE_STRETCH = rec.FLY_VC["pls"]["x"]  # m flown between command and line stretch
    V_LAND_WIND_REC = rec.V_LAND_WIND_LIMIT_RULE * rec.V_SINK   # m/s at 10 m, rec's R-REC-8
    WIND_H_REF = rec.WIND_H_REF
    N_CUTTERS = rec.N_CUTTERS
    E_PILOT_SPRING_J = rec.REC["pilot"]["E_spring"]
    H_MIN_UPSET = rec.H_MIN_UPSET            # m AGL, rec's integrated V_D-upset floor (A-30: the authority)
else:
    M_SUSP = MTOW
    S_O = sd.canopy_area()
    D_O = math.sqrt(4 * S_O / math.pi)
    D_P = 0.70 * D_O                         # fallback: Knacke table 5-2 mid-band (rec's DP_DO)
    H_DEPLOY = 200.0                         # fallback deployment height — ASSUMED (rec absent)
    X_LINE_STRETCH = 0.0
    V_LAND_WIND_REC = pd.RECOVERY_SINK_V     # fallback: touchdown horizontal <= sink
    WIND_H_REF = 10.0
    N_CUTTERS = 4                            # fallback: two reefing stages x two cutters — ASSUMED
    E_PILOT_SPRING_J = 0.0
    H_MIN_UPSET = float("nan")               # rec owns it; unknown without rec (sd's placeholder is deleted)
# rec's recovery envelope (R-REC-11), when this rec exports it
H_REC_ENV_ISA = getattr(rec, "H_RECOVERY_MAX_ISA", None) if HAVE_REC else None   # m field, standard day
H_REC_ENV_HOT = getattr(rec, "H_RECOVERY_MAX_HOT", None) if HAVE_REC else None   # m field, ISA+35

WIND_ALPHA_OWN = 0.143      # 1/7 power law — used only when `rec` is absent
H_HANG = 2.0                # m, height of the aircraft's CG under the canopy at touchdown
#                             (the wind it drifts in over the last seconds) — ASSUMED


def wind_at(h_agl, V10, V_top=None):
    """Wind speed at h_agl for a 10 m wind V10 — rec's profile when present."""
    if HAVE_REC:
        return rec.wind_profile(h_agl, V10, V_top)
    if h_agl <= 0:
        return 0.0
    return V10 * (max(h_agl, 1.0) / WIND_H_REF) ** WIND_ALPHA_OWN


def sink_own(rho, m=None, S_o=None):
    """Canopy-only steady sink (layer 2's construction): sqrt(2 m g / rho C_D S_o)."""
    m = M_SUSP if m is None else m
    S_o = S_O if S_o is None else S_o
    return math.sqrt(2 * m * G0 / (rho * sd.CD_CANOPY * S_o))


def descent_own(h_deploy, h_field, V10, dt=0.05):
    """This file's own quasi-steady descent: canopy-only sink at each height's
    density, drift in the wind profile. The fallback when `rec` is absent, and
    a cross-check on it when present (rec also counts the airframe's drag)."""
    h, t, drift, v = h_deploy, 0.0, 0.0, None
    while h > 0:
        v = sink_own(pd.isa(h_field + h)[0])
        step = min(dt, h / v)
        drift += wind_at(h, V10) * step
        t += step
        # the last step lands exactly: h - v * (h / v) can round to a positive
        # residue that the loop would chase forever
        h = 0.0 if step < dt else h - v * step
    return dict(t=t, drift=drift, v_td=v)


def descent(h_deploy, h_field, V10, V_top=None):
    if HAVE_REC:
        return rec.descend(M_SUSP, S_O, h_deploy, h_field, V10, V_top)
    return descent_own(h_deploy, h_field, V10)


# Dispersion of the touchdown point about the aim point — the recovery field.
SIGMA_NAV = 3.0             # m per axis, GNSS position at the deployment command — ASSUMED
SIGMA_WIND_EST = 1.0        # m/s, error of the autopilot's estimate of the MEAN wind
#                             through the descent (it measures aloft, not below) — ASSUMED
TURB_INTENSITY = 0.15       # sigma_u / mean wind, open terrain near the ground — ASSUMED
T_LAGR = 5.0                # s, Lagrangian integral time scale of the gusts — ASSUMED
SIGMA_GLIDE = 0.3           # m/s, a cross canopy's persistent random glide — ASSUMED
LS_FRAC = 0.20              # uncertainty of the command-to-line-stretch distance — ASSUMED
K95_2D = math.sqrt(-2 * math.log(0.05))   # radius / sigma containing 95 % of a circular normal
RELEASE_DELAY = 3.0         # s, touchdown -> canopy release fired (contact switch + debounce) — ASSUMED
OBSTACLE_CLEAR = 10.0       # m beyond the canopy's reach to trees, wires, vehicles — a decision
FIELD_STATED = 300.0        # m, side of the stated square recovery field — a decision
#                             (a short-strip-class clearing; the table prices smaller ones)
FIELD_SIDES_TABLE = (100.0, 150.0, 200.0, 250.0, FIELD_STATED)


def dispersion(V10, h_deploy=None, h_field=None):
    """Per-axis sigma and the 95 % radius of the touchdown point for a
    deployment aimed from the forecast drift. Terms: navigation, the wind-
    estimate error integrated over the descent, the gust random walk
    (variance 2 sigma_u^2 T_L t), canopy glide, the line-stretch distance."""
    h_deploy = H_DEPLOY if h_deploy is None else h_deploy
    h_field = pd.FIELD_ELEV_DESIGN if h_field is None else h_field
    d = descent(h_deploy, h_field, V10)
    t = d["t"]
    s_u = TURB_INTENSITY * V10
    terms = dict(nav=SIGMA_NAV, wind=SIGMA_WIND_EST * t, gust=math.sqrt(2 * s_u * s_u * T_LAGR * t),
                 glide=SIGMA_GLIDE * t, ls=LS_FRAC * X_LINE_STRETCH)
    sig = math.sqrt(sum(v * v for v in terms.values()))
    return dict(sig=sig, R95=K95_2D * sig, terms=terms, t=t, drift=d["drift"], v_td=d["v_td"])


def field_needed(V10, h_deploy=None):
    """Side of the square field that holds the 95 % touchdown circle, the canopy
    lying downwind of it, the drag before the release fires, and the clearance."""
    dp = dispersion(V10, h_deploy)
    drag_run = wind_at(H_HANG, V10) * RELEASE_DELAY
    return 2 * (dp["R95"] + D_O / 2 + OBSTACLE_CLEAR) + drag_run, dp, drag_run


def wind_limit_for_field(side, h_deploy=None):
    """Largest 10 m wind at which the stated field holds the recovery."""
    if field_needed(0.0, h_deploy)[0] > side:
        return 0.0
    lo, hi = 0.0, 30.0
    if field_needed(hi, h_deploy)[0] <= side:
        return hi
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if field_needed(mid, h_deploy)[0] <= side:
            lo = mid
        else:
            hi = mid
    return lo


FIELD_STEP = 10.0           # m, fields are specified in 10 m steps — a decision
V10_FIELD_LIMIT = wind_limit_for_field(FIELD_STATED)       # m/s, the stated field's limit
FIELD_CALM = field_needed(0.0)[0]                           # m, the field a calm-day recovery needs
FIELD_AT_REC_LIMIT = field_needed(V_LAND_WIND_REC)[0]       # m, the field the bag-first limit needs
FIELD_REQUIRED = math.ceil(FIELD_AT_REC_LIMIT / FIELD_STEP) * FIELD_STEP   # m, the recovery field R-OPS-6 specifies
V10_RECOVERY_LIMIT = min(wind_limit_for_field(FIELD_REQUIRED), V_LAND_WIND_REC)  # m/s, binding, in that field
# Time below rec's upset floor per sortie: the climb-out to it and the glide-down
# from it to the nominal deployment.
T_BELOW_FLOOR_CLIMB_S = (H_MIN_UPSET / pd.CLIMB_ROC_TARGET) if math.isfinite(H_MIN_UPSET) else float("nan")
T_BELOW_FLOOR_GLIDE_S = (max(0.0, H_MIN_UPSET - H_DEPLOY) / pd.DESCENT_RATE) if math.isfinite(H_MIN_UPSET) \
    else float("nan")
T_BELOW_FLOOR_S = T_BELOW_FLOOR_CLIMB_S + T_BELOW_FLOOR_GLIDE_S       # s per sortie
DESCENT_STATION = descent(pd.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, 0.0)
DESCENT_STATION_OWN = descent_own(pd.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, 0.0)
DESCENT_NOM = descent(H_DEPLOY, pd.FIELD_ELEV_DESIGN, 0.0)
T_GLIDE_DOWN_S = pd.MISSION["E_desc"] / pd.HOTEL_W * S_PER_H   # layer 1's glide-down time, derived
#                                                                  from its own E_desc = hotel x t

# Ground handling: the canopy on the ground in wind.
CD_GROUND = 0.40            # drag coefficient on S_o of a cross canopy lying on
#                             its side, re-inflating as a sail — ASSUMED (no source;
#                             the flying 0.75 of sd.CD_CANOPY is the upper bound)
MU_GROUND = 0.40            # pod belly / deflated bag sliding on grass — ASSUMED
CREW_PULL_N = 250.0         # N, a sustained two-handed pull one trained adult
#                             holds (ISO 11228-2 class figure) — ASSUMED


def canopy_ground_drag(V10, cd=CD_GROUND):
    rho = pd.isa(pd.FIELD_ELEV_DESIGN)[0]
    V = wind_at(D_P / 2, V10)
    return 0.5 * rho * V * V * cd * S_O


def _wind_for_force(F, cd=CD_GROUND):
    lo, hi = 0.0, 40.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if canopy_ground_drag(mid, cd) < F:
            lo = mid
        else:
            hi = mid
    return lo


F_SLIDE_N = MU_GROUND * MTOW * G0
V10_DRAG_AIRCRAFT = _wind_for_force(F_SLIDE_N)                # m/s: the canopy drags the aircraft
V10_DRAG_AIRCRAFT_FULL = _wind_for_force(F_SLIDE_N, sd.CD_CANOPY)
V10_CREW_ONE = _wind_for_force(CREW_PULL_N)
V10_CREW_TWO = _wind_for_force(2 * CREW_PULL_N)


def recovery_report():
    _hdr("2. RECOVERY FIELD OPERATIONS — descent, drift, field, wind limit, canopy on the ground")
    print(f"  source: {REC_SRC}. Suspended {M_SUSP:.2f} kg under S_o {S_O:.2f} m^2 (D_o {D_O:.2f} m); the "
          f"nominal recovery glides down from {pd.H_AGL_DESIGN:,.0f} m AGL in {T_GLIDE_DOWN_S/S_PER_MIN:.1f} min "
          f"(layer 1's E_desc / hotel) and deploys level at V_C at {H_DEPLOY:.0f} m AGL: {DESCENT_NOM['t']:.0f} s "
          f"under canopy.")
    print(f"  An emergency deployment at station altitude takes {DESCENT_STATION['t']/S_PER_MIN:.1f} min under "
          f"canopy (this file's canopy-only integration {DESCENT_STATION_OWN['t']/S_PER_MIN:.2f} min: "
          f"{DESCENT_STATION['t']/DESCENT_STATION_OWN['t']-1:+.1%}, the airframe's own drag in rec's sink).")
    if HAVE_REC:
        print(f"  {'V10 m/s':>8s}{'station drift km':>18s}{'with ' + format(rec.WIND_UPPER_STATED, '.0f') + ' m/s aloft km':>24s}")
        for V10 in (0.0, 3.0, 5.0, 8.0):
            a = descent(pd.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V10)["drift"]
            b = descent(pd.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V10, rec.WIND_UPPER_STATED)["drift"]
            print(f"  {V10:8.1f}{a/KJ:18.2f}{b/KJ:24.2f}")
        print("  An emergency deployment at altitude lands kilometres downwind: a hazard-area problem (R-OPS-8), "
              "not a field problem.")
    print()
    print(f"  TOUCHDOWN DISPERSION of the nominal recovery. Per-axis sigma terms: nav {SIGMA_NAV:.0f} m; "
          f"wind-estimate {SIGMA_WIND_EST:.1f} m/s x t; gusts sqrt(2 (I V10)^2 T_L t) with I {TURB_INTENSITY:.2f}, "
          f"T_L {T_LAGR:.0f} s; glide {SIGMA_GLIDE:.1f} m/s x t; line-stretch {LS_FRAC:.0%} of "
          f"{X_LINE_STRETCH:.1f} m. 95 % radius = {K95_2D:.3f} sigma (circular normal). Field side = 2 (R95 + D_o/2 "
          f"+ {OBSTACLE_CLEAR:.0f} m) + {RELEASE_DELAY:.0f} s of ground drag.")
    print(f"  {'V10 m/s':>8s}{'t s':>7s}{'drift m':>9s}{'sigma m':>9s}{'R95 m':>8s}{'drag m':>8s}{'field m':>9s}"
          f"{'touchdown v, h m/s':>22s}")
    for V10 in (0.0, 2.0, 4.0, 6.0, 8.0, 10.0):
        side, dp, dr = field_needed(V10)
        print(f"  {V10:8.1f}{dp['t']:7.1f}{dp['drift']:9.0f}{dp['sig']:9.1f}{dp['R95']:8.1f}{dr:8.1f}{side:9.0f}"
              f"{dp['v_td']:14.2f}, {wind_at(H_HANG, V10):4.1f}")
    print("  wind limit by field size: " + ";  ".join(
        f"{sd_:.0f} m {('none' if wind_limit_for_field(sd_) <= 0 else format(wind_limit_for_field(sd_), '.1f') + ' m/s')}"
        for sd_ in FIELD_SIDES_TABLE))
    if wind_limit_for_field(FIELD_SIDES_TABLE[0]) <= 0:
        print(f"  A {FIELD_SIDES_TABLE[0]:.0f} m (football-pitch-class) field does not hold a {H_DEPLOY:.0f} m "
              f"deployment at any wind: the wind-estimate term ({SIGMA_WIND_EST:.1f} m/s x {DESCENT_NOM['t']:.0f} s) "
              f"dominates, and the lever is a lower deployment, not a calmer day.")
    if FIELD_CALM > FIELD_STATED:
        stated = (f"The stated {FIELD_STATED:.0f} x {FIELD_STATED:.0f} m field does NOT hold the recovery at any wind: "
                  f"a calm day needs {FIELD_CALM:.0f} m.")
    else:
        stated = (f"The stated {FIELD_STATED:.0f} x {FIELD_STATED:.0f} m field holds the recovery up to V10 = "
                  f"{V10_FIELD_LIMIT:.1f} m/s.")
    binder = "rec's landing rule" if V10_RECOVERY_LIMIT >= V_LAND_WIND_REC - 1e-9 else "the field"
    print(f"  {stated} rec's bag-first landing rule (touchdown horizontal <= sink) limits the wind to "
          f"{V_LAND_WIND_REC:.1f} m/s, where the field needed is {FIELD_AT_REC_LIMIT:.0f} m. ADOPTED: a "
          f"{FIELD_REQUIRED:.0f} m square recovery field; BINDING RECOVERY WIND LIMIT in it: V10 <= "
          f"{V10_RECOVERY_LIMIT:.1f} m/s ({binder} binds; R-OPS-6).")
    if H_REC_ENV_HOT is not None:
        print(f"  Recovery field elevation (rec R-REC-11, the airbag's envelope): <= {H_REC_ENV_ISA:,.0f} m on a standard day, "
              f"<= {H_REC_ENV_HOT:,.0f} m at ISA{pd.DT_HOT:+.0f} -> "
              f"{'the whole field envelope (' + format(pd.FIELD_ELEV_MAX, ',.0f') + ' m) is inside it' if H_REC_ENV_HOT >= pd.FIELD_ELEV_MAX - 1.0 else 'the hot-high corner is OUTSIDE it: no recovery there on a hot day'}.")
    if math.isfinite(H_MIN_UPSET):
        print(f"  Upset floor (rec H_MIN_UPSET, A-30): {H_MIN_UPSET:.0f} m AGL. Every sortie spends {T_BELOW_FLOOR_S/S_PER_MIN:.1f} min "
              f"below it (climb-out {T_BELOW_FLOOR_CLIMB_S/S_PER_MIN:.1f} min at layer 1's {pd.CLIMB_ROC_TARGET:.0f} m/s target, "
              f"glide-down {T_BELOW_FLOOR_GLIDE_S/S_PER_MIN:.1f} min at {pd.DESCENT_RATE:.0f} m/s to the {H_DEPLOY:.0f} m deployment), "
              f"where a departure is not recoverable by parachute: the launch and recovery areas are ground-risk areas "
              f"for an unrecovered impact, not only for a canopy landing (R-OPS-8).")
    print()
    dragged = V10_DRAG_AIRCRAFT < V10_RECOVERY_LIMIT
    print(f"  THE CANOPY ON THE GROUND. {S_O:.1f} m^2 lying on its side re-inflates as a sail (C_D {CD_GROUND:.2f} "
          f"on S_o, ASSUMED; {sd.CD_CANOPY:.2f} flying). The aircraft slides on grass at mu {MU_GROUND:.2f}: "
          f"{F_SLIDE_N:.0f} N, so the canopy drags it above V10 = {V10_DRAG_AIRCRAFT:.1f} m/s "
          f"({V10_DRAG_AIRCRAFT_FULL:.1f} if fully re-inflated). One crew member ({CREW_PULL_N:.0f} N) holds it to "
          f"{V10_CREW_ONE:.1f} m/s, two to {V10_CREW_TWO:.1f} m/s — "
          f"{'both above' if V10_CREW_ONE >= V10_RECOVERY_LIMIT else 'NOT both above'} the "
          f"{V10_RECOVERY_LIMIT:.1f} m/s landing limit.")
    print(f"  -> {'the aircraft IS dragged inside the landing limit; ' if dragged else 'not dragged inside the landing limit, but '}"
          f"the touchdown canopy release (rec's RELEASE row) stays a flight-critical item, and the crew approach "
          f"from upwind and collapse the canopy by a skirt line, never by the riser (R-OPS-7).")


# ───────────────────────────────── 3. the sortie, the day, the fleet, the fuel
# Charging and hotel figures come from `sys` when it imports (it owns them);
# the fallback restates sys's values so the file runs without it.
if HAVE_SYS:
    T_COOLDOWN_S = sysm.CRYO_COOLDOWN_MIN * S_PER_MIN
    T_LAUNCH_S = sysm.T_LAUNCH_S
    T_POSTLAND_S = sysm.T_POSTLAND_S
    T_TURNAROUND_S = sysm.TURNAROUND_MIN * S_PER_MIN
    P_PRELAUNCH_W = sysm.HOTEL_PRELAUNCH_W
    HOTEL_STATION_W = sysm.HOTEL_STATION_W
    CHARGER_P_W = sysm.CHARGER_P_W
    CHARGER_P_BIG_W = sysm.CHARGER_P_BIG_W
    ETA_CHARGER = sysm.ETA_CHARGER
    ETA_COULOMB = sysm.ETA_COULOMB
    CHARGE_C_MAX = sysm.CHARGE_C_MAX
    CV_TAIL_FRAC = sysm.CV_TAIL_FRAC
    GENSET_L_PER_KWH = sysm.GENSET_L_PER_KWH
    T_CHARGE_MIN_C = sysm.T_CHARGE_MIN_C
    TR_HEAT_KJ_PER_WH = sysm.TR_HEAT_KJ_PER_WH
    C2_RANGE_M = sysm.C2_RANGE_M
else:                                   # sys's values, restated only because sys is absent
    T_COOLDOWN_S = 8.0 * S_PER_MIN
    T_LAUNCH_S = 60.0
    T_POSTLAND_S = 300.0
    T_TURNAROUND_S = 20.0 * S_PER_MIN
    P_PRELAUNCH_W = pd.HOTEL_BASE_W + pd.CRYO_COOLDOWN_W
    HOTEL_STATION_W = pd.HOTEL_W
    CHARGER_P_W = 1500.0
    CHARGER_P_BIG_W = 3000.0
    ETA_CHARGER = 0.92
    ETA_COULOMB = 0.985
    CHARGE_C_MAX = 0.5
    CV_TAIL_FRAC = 0.10
    GENSET_L_PER_KWH = 0.55
    T_CHARGE_MIN_C = 5.0
    TR_HEAT_KJ_PER_WH = 4.0
    C2_RANGE_M = 0.0                     # unknown without sys: the C2 line is skipped

# This file's own timeline items — ASSUMED, each a stated procedure time
T_PREFLIGHT_S = 15.0 * S_PER_MIN    # pack in, rail loaded, checks, arming — ASSUMED
T_RETRIEVE_S = 20.0 * S_PER_MIN     # drive to the field, safe the cutters, collapse, load — ASSUMED
T_REPACK_S = 45.0 * S_PER_MIN       # rigger repack of canopy + airbag + pilot spring — ASSUMED;
#                                     OFF the aircraft's critical path: a spare packed
#                                     recovery module is swapped in the turnaround (a decision)
T_HANDOVER_S = 10.0 * S_PER_MIN     # the relief is on station this long before the
#                                     outgoing aircraft leaves — a decision
T_PACK_REST_S = 20.0 * S_PER_MIN    # pack rests after landing before charge (temperature
#                                     equalisation into the charge window) — ASSUMED
T_PACK_HANDLE_S = 10.0 * S_PER_MIN  # pack out, carried, connected — ASSUMED
AVAIL_AIRCRAFT = 0.75               # mission-capable rate of a small-UAS fleet — ASSUMED
AVAIL_PACK = 0.90                   # packs serviceable (cells within balance, no fault) — ASSUMED
CHARGER_DUTY = 0.90                 # charger-hours usable per clock-hour — ASSUMED
GCS_W = 400.0                       # W, ground station: laptops, radios, Starlink ground
#                                     router, lighting, 24 h — ASSUMED
COMPRESSOR_W = 1500.0               # W, a 230 V piston compressor for the rail — ASSUMED
COMPRESSOR_FAD_LPM = 200.0          # L/min free air delivered at the rail pressure — ASSUMED
ETA_COMPRESSOR = 0.45               # isothermal work / electrical input — ASSUMED
P_RETURN_BARG = 2.0                 # bar(g) to return the carriage — ASSUMED
GENSETS_KVA = (2.0, 3.5, 5.5, 7.0, 10.0)   # inverter generator ratings on the market — a list
GENSET_LOAD_MAX = 0.80              # continuous load / rating — a decision
JERRYCAN_L = 20.0                   # L, the NATO jerrycan
CREW_PER_SHIFT = 5                  # 2 launch/recovery, 1 rigger/pack, 2 GCS — ASSUMED
SHIFT_H = 8.0                       # h per shift — a decision


def sortie_energy():
    """Energy drawn from the pack per sortie: layer 1's mission (climb +
    station + descent) with sys's station hotel in place of layer 1's (they
    are equal since re-baseline 2 carries sys's hotel). The cool-down is on
    GROUND power (R-OPS-9), so not in it."""
    E = pd.MISSION["E_use"] + (HOTEL_STATION_W - pd.HOTEL_W) * pd.T_ONSTATION_REQ
    return E


E_SORTIE_WH = sortie_energy()               # Wh drawn from the pack per sortie
E_PRELAUNCH_WH = P_PRELAUNCH_W * T_COOLDOWN_S / S_PER_H     # Wh the cool-down costs (on ground power)


def charge(E_wh, P_ch=None):
    """CC-CV charge of E_wh back into the pack: the current is the smaller of
    the cell C-rate ceiling and the charger's power at V_BUS_MAX; the CV tail
    adds CV_TAIL_FRAC; the AC energy carries the coulombic and charger losses.
    With E_wh = the usable energy it reproduces sys.charge_case()."""
    P_ch = CHARGER_P_W if P_ch is None else P_ch
    ah = E_wh / pd.V_BUS_NOM / ETA_COULOMB
    I_cell = CHARGE_C_MAX * pd.BASELINE_CELL["Ah"] * pd.PACK["P"]
    I_ch = P_ch / pd.V_BUS_MAX
    I = min(I_cell, I_ch)
    t = ah / I * (1 + CV_TAIL_FRAC) * S_PER_H
    E_ac = E_wh / (ETA_COULOMB * ETA_CHARGER)
    return dict(t=t, I=I, E_ac=E_ac, limited="cell C-rate" if I_cell < I_ch else "charger")


CHG = charge(E_SORTIE_WH)
CHG_BIG = charge(E_SORTIE_WH, CHARGER_P_BIG_W)


def timeline():
    """The sortie, phase by phase: (name, seconds, what it occupies, power source)."""
    t_canopy = DESCENT_NOM["t"]
    return [
        ("pre-flight: pack in, rail loaded, checks", T_PREFLIGHT_S, "aircraft+pack", "ground"),
        ("cryocooler cool-down on the umbilical", T_COOLDOWN_S, "aircraft+pack", "ground"),
        ("launch: run-up, rail, first turn", T_LAUNCH_S, "aircraft+pack", "pack"),
        ("climb to station", pd.MISSION["t_climb"], "aircraft+pack", "pack"),
        ("ON STATION", pd.T_ONSTATION_REQ * S_PER_H, "aircraft+pack", "pack"),
        ("glide-down to the deployment height", T_GLIDE_DOWN_S, "aircraft+pack", "pack"),
        ("under canopy", t_canopy, "aircraft+pack", "pack"),
        ("retrieval: safe cutters, collapse, drive back", T_RETRIEVE_S, "aircraft+pack", "-"),
        ("post-landing: download, safe, power down", T_POSTLAND_S, "aircraft+pack", "pack"),
        ("turnaround: pack swap, recovery module swap, inspection", T_TURNAROUND_S, "aircraft", "-"),
    ]


TIMELINE = timeline()
T_AC_CYCLE_S = sum(t for _, t, _, _ in TIMELINE)                    # s, launch-ready to launch-ready
T_PACK_IN_AC_S = sum(t for _, t, occ, _ in TIMELINE if "pack" in occ)
T_PACK_CYCLE_S = T_PACK_IN_AC_S + T_PACK_REST_S + CHG["t"] + T_PACK_HANDLE_S
T_INTERVAL_S = pd.T_ONSTATION_REQ * S_PER_H - T_HANDOVER_S          # s between launches, 24 h cover
SORTIES_PER_DAY = H_PER_DAY * S_PER_H / T_INTERVAL_S
N_AC_ROTATION = T_AC_CYCLE_S / T_INTERVAL_S                         # aircraft committed at once
N_AC_FLEET = math.ceil(N_AC_ROTATION / AVAIL_AIRCRAFT)
N_PACK_ROTATION = T_PACK_CYCLE_S / T_INTERVAL_S
N_PACKS = math.ceil(N_PACK_ROTATION / AVAIL_PACK)
N_CHARGERS = math.ceil(SORTIES_PER_DAY * CHG["t"] / (H_PER_DAY * S_PER_H * CHARGER_DUTY))
SORTIE_RATE_AC = H_PER_DAY * S_PER_H / T_AC_CYCLE_S                 # sorties / aircraft / day, max
SORTIE_RATE_PACK = H_PER_DAY * S_PER_H / T_PACK_CYCLE_S


def compressor_per_launch(p0_g=None, h=None, dT=0.0):
    """Air and electrical energy to re-charge the rail after one launch: the
    reservoir back from its end-of-stroke pressure, the cylinder's swept + dead
    volume re-filled, and the return stroke; isothermal work / ETA_COMPRESSOR."""
    h = pd.FIELD_ELEV_DESIGN if h is None else h
    p0_g = P0_DESIGN_G if p0_g is None else p0_g
    p_atm = p_ambient(h, dT)
    A = math.pi * BORE ** 2 / 4
    Vs = A * CYL_STROKE
    Vd = V_DEAD_FRAC * Vs
    p0 = p0_g + p_atm
    p_end = p0 * ((V_RES + Vd) / (V_RES + Vd + Vs)) ** pd.GAMMA
    V_fa = (V_RES * (p0 - p_end) + (Vs + Vd) * p0 + Vs * (P_RETURN_BARG * PA_PER_BAR)) / p_atm
    W_iso = p_atm * V_fa * math.log(p0 / p_atm)
    E_el = W_iso / ETA_COMPRESSOR
    t_fill = V_fa * L_PER_M3 / COMPRESSOR_FAD_LPM * S_PER_MIN
    t_first = V_RES * p0 / p_atm * L_PER_M3 / COMPRESSOR_FAD_LPM * S_PER_MIN
    return dict(V_fa=V_fa, W_iso=W_iso, E_wh=E_el / J_PER_WH, t=t_fill, t_first=t_first)


COMP = compressor_per_launch()


def day_energy():
    """Every ground electrical load of the 24 h day, Wh AC at the generator."""
    rows = [
        ("pack charging (AC)", SORTIES_PER_DAY * CHG["E_ac"]),
        ("cryocooler cool-down + pre-flight avionics on the umbilical",
         SORTIES_PER_DAY * P_PRELAUNCH_W * (T_COOLDOWN_S + T_PREFLIGHT_S) / S_PER_H / ETA_CHARGER),
        ("rail compressor", SORTIES_PER_DAY * COMP["E_wh"]),
        ("ground control station, 24 h", GCS_W * H_PER_DAY),
    ]
    return rows, sum(v for _, v in rows)


DAY_ROWS, E_DAY_WH = day_energy()
FUEL_DAY_L = E_DAY_WH / KJ * GENSET_L_PER_KWH
P_PEAK_GROUND_W = (N_CHARGERS * CHARGER_P_W / ETA_CHARGER + COMPRESSOR_W + GCS_W
                   + P_PRELAUNCH_W / ETA_CHARGER)
GENSET_KVA = next((k for k in GENSETS_KVA if k * KJ * GENSET_LOAD_MAX >= P_PEAK_GROUND_W), None)
CUTTERS_PER_DAY = SORTIES_PER_DAY * N_CUTTERS
CREW_PER_DAY = CREW_PER_SHIFT * math.ceil(H_PER_DAY / SHIFT_H)


def day_report():
    _hdr("3. THE SORTIE AND THE DAY — timeline, charging, fleet for 24 h overwatch, energy and fuel")
    print(f"  source for hotel / charger / genset figures: {SYS_SRC}")
    print(f"  {'phase':58s}{'min':>7s}{'cum h':>7s}  holds         power")
    cum = 0.0
    for name, t, occ, src in TIMELINE:
        cum += t
        print(f"  {name:58s}{t/S_PER_MIN:7.1f}{cum/S_PER_H:7.2f}  {occ:13s} {src}")
    print(f"  aircraft cycle (launch-ready to launch-ready) {T_AC_CYCLE_S/S_PER_H:.2f} h; the canopy repack "
          f"({T_REPACK_S/S_PER_MIN:.0f} min) runs off the critical path on a spare module")
    print(f"  the cool-down ({T_COOLDOWN_S/S_PER_MIN:.0f} min at {P_PRELAUNCH_W:.0f} W = {E_PRELAUNCH_WH:.0f} Wh) runs on a GROUND "
          f"umbilical: on the pack it is {E_PRELAUNCH_WH/HOTEL_STATION_W*MIN_PER_H:.1f} min of station (R-OPS-9)")
    print()
    hotel_txt = ("sys's station hotel, which layer 1 now carries" if abs(HOTEL_STATION_W - pd.HOTEL_W) < 1e-9
                 else f"sys's station hotel {HOTEL_STATION_W:.1f} W vs layer 1's {pd.HOTEL_W:.1f} W")
    print(f"  PACK: {E_SORTIE_WH:,.0f} Wh drawn per sortie (layer 1's {pd.T_ONSTATION_REQ:.1f} h mission, {hotel_txt}), "
          f"{pd.E_USABLE_WH - E_SORTIE_WH:,.0f} Wh left of {pd.E_USABLE_WH:,.0f} usable")
    for lbl, c, P in (("field charger", CHG, CHARGER_P_W), ("bigger charger", CHG_BIG, CHARGER_P_BIG_W)):
        print(f"    {lbl:15s} {P/KJ:.1f} kW: {c['I']:.1f} A ({c['limited']}-limited) -> {c['t']/S_PER_H:.2f} h, "
              f"{c['E_ac']/KJ:.2f} kWh AC at eta {ETA_CHARGER:.2f} x {ETA_COULOMB:.3f}")
    print(f"    charge window: cells >= +{T_CHARGE_MIN_C:.0f} C (R-SYS-6); the pack rests {T_PACK_REST_S/S_PER_MIN:.0f} min "
          f"and is handled {T_PACK_HANDLE_S/S_PER_MIN:.0f} min -> pack cycle {T_PACK_CYCLE_S/S_PER_H:.2f} h")
    print()
    print(f"  24 h OVERWATCH (use case A): one aircraft on station at all times, relief on station "
          f"{T_HANDOVER_S/S_PER_MIN:.0f} min before handover")
    print(f"    launch every {T_INTERVAL_S/S_PER_H:.2f} h -> {SORTIES_PER_DAY:.2f} sorties/day")
    print(f"    aircraft: {T_AC_CYCLE_S/S_PER_H:.2f} h cycle / {T_INTERVAL_S/S_PER_H:.2f} h = {N_AC_ROTATION:.2f} committed; at "
          f"{AVAIL_AIRCRAFT:.0%} availability -> FLEET {N_AC_FLEET} aircraft ({SORTIE_RATE_AC:.2f} sorties/aircraft/day max)")
    print(f"    packs: {T_PACK_CYCLE_S/S_PER_H:.2f} h cycle / {T_INTERVAL_S/S_PER_H:.2f} h = {N_PACK_ROTATION:.2f} committed; at "
          f"{AVAIL_PACK:.0%} -> {N_PACKS} PACKS ({SORTIE_RATE_PACK:.2f} sorties/pack/day)")
    print(f"    chargers: {SORTIES_PER_DAY:.2f} x {CHG['t']/S_PER_H:.2f} h = {SORTIES_PER_DAY*CHG['t']/S_PER_H:.1f} charger-h/day at "
          f"{CHARGER_DUTY:.0%} duty -> {N_CHARGERS} x {CHARGER_P_W/KJ:.1f} kW")
    print(f"    crew: {CREW_PER_SHIFT} per shift x {math.ceil(H_PER_DAY/SHIFT_H)} shifts = {CREW_PER_DAY}; consumables: "
          f"{SORTIES_PER_DAY:.1f} canopy repacks and {CUTTERS_PER_DAY:.0f} pyrotechnic cutters per day")
    print()
    print(f"  RAIL AIR: {COMP['V_fa']*L_PER_M3:,.0f} L free air per launch at {P0_DESIGN_G/PA_PER_BAR:.2f} bar(g) + "
          f"{P_RETURN_BARG:.0f} bar return -> {COMP['t']/S_PER_MIN:.1f} min at {COMPRESSOR_FAD_LPM:.0f} L/min, "
          f"{COMP['E_wh']:.0f} Wh; first fill {COMP['t_first']/S_PER_MIN:.1f} min")
    print("  GROUND ENERGY PER DAY (AC at the generator)")
    for name, v in DAY_ROWS:
        print(f"    {name:60s}{v/KJ:8.2f} kWh")
    print(f"    {'TOTAL':60s}{E_DAY_WH/KJ:8.2f} kWh")
    print(f"  generator: {GENSET_L_PER_KWH:.2f} L/kWh -> {FUEL_DAY_L:.1f} L petrol/day = "
          f"{FUEL_DAY_L/JERRYCAN_L:.1f} jerrycans; peak ground load {P_PEAK_GROUND_W/KJ:.2f} kW -> "
          f"{'a ' + format(GENSET_KVA, '.1f') + ' kVA set' if GENSET_KVA else 'NO single set in the list'} "
          f"at <= {GENSET_LOAD_MAX:.0%}")
    if HAVE_SYS:
        print(f"  sys's own count: {sysm.PACKS_FOR_CONTINUOUS} packs on a {sysm.T_SORTIE_H:.2f} h sortie and a "
              f"{sysm.CHARGE['t']:.2f} h full-pack charge, one aircraft, no availability, no")
        print(f"    retrieval or handover: this file's {N_PACKS} packs replace it (UPSTREAM FINDING U-3)")


# Transit: out and back at a steady speed, the station time that is left.
E_STATION_AVAIL_WH = (pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC) - pd.MISSION["E_climb"]
                      - pd.MISSION["E_desc"])          # Wh for transit + station (pd's construction)
P_STATION_W = pd.P_CRUISE_W


def transit_power(V):
    return pd.power_required_level(MTOW, V, pd.RHO_CR, pd.MU_CR)[0]


def best_range_speed():
    Vs = pd.stall_speed(MTOW, pd.RHO_CR)
    V = pd.CRUISE_VS_MARGIN * Vs
    best = None
    while V <= 2.5 * Vs:
        P = transit_power(V)
        if best is None or P / V < best[1] / best[0]:
            best = (V, P)
        V += 0.05
    return best


V_BR, P_BR_W = best_range_speed()


def station_after_transit(R, W=0.0, V=None):
    """Hours on station left after flying R out and R back at airspeed V into a
    headwind W out (tailwind back), transit at the level-flight power at V."""
    V = V_BR if V is None else V
    if W >= V:
        return -float("inf")
    t_tr = R / (V - W) + R / (V + W)
    E_tr = transit_power(V) * t_tr / S_PER_H
    return (E_STATION_AVAIL_WH - E_tr) / P_STATION_W


def radius_for_station(t_st, W=0.0, V=None):
    """Radius (m) at which exactly t_st hours on station remain. Bisection."""
    if station_after_transit(0.0, W, V) < t_st:
        return 0.0
    lo, hi = 0.0, 1.0e6
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if station_after_transit(mid, W, V) >= t_st:
            lo = mid
        else:
            hi = mid
    return lo


D_CLIMB_CREDIT = pd.MISSION["t_climb"] * pd.CRUISE_VS_MARGIN * pd.stall_speed(
    MTOW, pd.isa(0.5 * (pd.FIELD_ELEV_DESIGN + pd.CRUISE_ALT))[0])     # m flown outbound while climbing
D_GLIDE_CREDIT = T_GLIDE_DOWN_S * pd.glide()[2]                        # m flown inbound while gliding down
R_ZERO_STATION = radius_for_station(0.0)            # m, out-and-back with nothing left for station
W_TRANSIT = (0.0, 5.0, 10.0)                        # m/s head/tail wind cases for the transit table
R_REQ_STATION = radius_for_station(pd.T_ONSTATION_REQ)   # m, out-and-back that still holds the requirement
T_STATION_CASES = (pd.T_ONSTATION_REQ, 0.5 * pd.T_ONSTATION_REQ, 0.0)   # h, the wind-case radii


def transit_report():
    _hdr("3b. TRANSIT — how far out and back, and what station time is left")
    print(f"  energy for transit + station: {pd.E_USABLE_WH:,.0f}/(1+{pd.RESERVE_FRAC:.2f}) - climb "
          f"{pd.MISSION['E_climb']:.0f} - descent {pd.MISSION['E_desc']:.0f} = {E_STATION_AVAIL_WH:,.0f} Wh; "
          f"station at {P_STATION_W:.0f} W")
    print(f"  best-range speed at {pd.CRUISE_ALT:,.0f} m: {V_BR:.2f} m/s TAS at {P_BR_W:.0f} W "
          f"({P_BR_W/V_BR:.1f} J/m) vs best-endurance {pd.V_CRUISE_DESIGN:.2f} m/s at {pd.P_CRUISE_W:.0f} W "
          f"({pd.P_CRUISE_W/pd.V_CRUISE_DESIGN:.1f} J/m)")
    print(f"  {'radius km':>10s}" + "".join(f"{'station h, W ' + format(W, '.0f') + ' m/s':>20s}" for W in W_TRANSIT)
          + f"{'at V_endur, calm':>18s}")
    for R_km in (0, 10, 20, 30, 40, 60, 80, 100):
        R = R_km * KJ
        cells = "".join(f"{station_after_transit(R, W):20.2f}" for W in W_TRANSIT)
        print(f"  {R_km:10.0f}{cells}{station_after_transit(R, 0.0, pd.V_CRUISE_DESIGN):18.2f}")
    print(f"  radius that keeps the {pd.T_ONSTATION_REQ:.1f} h requirement on station: {R_REQ_STATION/KJ:.1f} km — the "
          f"{pd.T_ONSTATION_AVAIL - pd.T_ONSTATION_REQ:.2f} h layer 1 holds above it ({pd.T_ONSTATION_AVAIL:.2f} h at zero "
          f"radius) is all the transit there is; out-and-back limit: {R_ZERO_STATION/KJ:.1f} km")
    print(f"    in a {W_TRANSIT[-1]:.0f} m/s wind: " + ";  ".join(
        f"{t:.1f} h -> {radius_for_station(t, W_TRANSIT[-1])/KJ:.1f} km" for t in T_STATION_CASES))
    print(f"  free distance: the climb covers {D_CLIMB_CREDIT/KJ:.1f} km outbound and the glide-down "
          f"{D_GLIDE_CREDIT/KJ:.1f} km inbound, add to every radius above")
    if C2_RANGE_M > 0:
        R_far = R_ZERO_STATION + D_CLIMB_CREDIT
        print(f"  C2 line of sight (sys): {C2_RANGE_M/KJ:.0f} km vs the farthest out-and-back point {R_far/KJ:.0f} km -> "
              f"{'inside it: Starlink is the backhaul, not the only link' if R_far <= C2_RANGE_M else 'BEYOND it: Starlink becomes the only C2 path (R-SYS-12)'}")


# ─────────────────────────────────────────────── 4. ground-crew hazards
# 4a. The pack: thermal-runaway energy, the storage rule, the separation.
E_ELEC_KJ = pd.E_NOMINAL_WH * J_PER_WH / KJ              # kJ stored electrically, full charge
E_TR_KJ = pd.E_NOMINAL_WH * TR_HEAT_KJ_PER_WH            # kJ of heat in a full-pack runaway (sys's class figure)
E_TR_CELL_KJ = pd.BASELINE_CELL["Wh"] * TR_HEAT_KJ_PER_WH  # kJ, one cell
T_TR_PACK_S = 300.0         # s, a propagating full-pack runaway without barriers — ASSUMED
#                             (cell-to-cell propagation ~1 s per cell across 288 cells)
CHI_RAD = 0.30              # radiative fraction of the heat release — ASSUMED
#                             (SFPE Handbook pool/jet-fire band 0.2-0.4)
Q_IGNITE = 12.5             # kW/m^2, piloted ignition of wood and plastics — SFPE, CITED
Q_ESCAPE = 4.7              # kW/m^2, personnel, emergency action for minutes — API 521, CITED
Q_CONTINUOUS = 1.6          # kW/m^2, personnel, continuous exposure — API 521, CITED
NFPA855_GROUP_KWH = 50.0    # kWh per storage group — NFPA 855 (2023) group limit, CITED
NFPA855_SPACING = 0.914     # m (3 ft) between groups — NFPA 855 (2023), CITED
GAS_L_PER_AH = 1.5          # L of vent gas per Ah at 100 % SOC — ASSUMED, the
#                             1-2 L/Ah band measured on NMC 18650/21700 cells
LFL_VENT = 0.065            # lower flammability limit of Li-ion vent gas — ASSUMED
#                             (6-8 vol % reported for H2/CO/CO2/hydrocarbon mixtures)
LFL_ALARM_FRAC = 0.25       # design to 25 % of LFL — NFPA 69 practice, CITED
VEHICLE_BOX_M3 = 3.0        # m^3, free volume of the vehicle load box the packs ride in — ASSUMED
SOC_STORE = 0.30            # state of charge for storage and transport — IATA PI 965
#                             air-transport ceiling, adopted as the ground storage rule
MAN_LIFT_CLOSE = 25.0       # kg, one-person lift close to the body at waist — ISO 11228-1 / HSE
MAN_LIFT_REACH = 10.0       # kg, the same at arm's length — HSE guideline figure
T_QUARANTINE_MIN = 60.0     # min a suspect pack is watched in the quarantine ring — a decision

Q_TR_KW = E_TR_KJ / T_TR_PACK_S                          # kW mean heat release, full pack


def radiant_distance(q_kw_m2, Q_kw=None):
    """Point-source radiation: q'' = chi Q / (4 pi r^2) -> r. Over-predicts
    inside a few flame lengths; the conservative side for a separation."""
    Q_kw = Q_TR_KW if Q_kw is None else Q_kw
    return math.sqrt(CHI_RAD * Q_kw / (4 * math.pi * q_kw_m2))


R_IGNITE = radiant_distance(Q_IGNITE)            # m, pack-to-pack / pack-to-combustibles
R_ESCAPE = radiant_distance(Q_ESCAPE)            # m
R_CONTINUOUS = radiant_distance(Q_CONTINUOUS)    # m, the quarantine ring
SEP_STORAGE = max(NFPA855_SPACING, R_IGNITE)     # m, the adopted storage separation between groups
QUARANTINE_FLOOR = 5.0      # m — a decision: vent jet flames and ejected cells reach
#                             beyond what the radiant point source gives
R_QUARANTINE = max(R_CONTINUOUS, QUARANTINE_FLOOR)   # m, the quarantine ring
PACKS_PER_GROUP = int(NFPA855_GROUP_KWH * KJ // pd.E_NOMINAL_WH)
GAS_CELL_L = pd.BASELINE_CELL["Ah"] * GAS_L_PER_AH
GAS_PACK_L = GAS_CELL_L * pd.PACK["n"]
V_BOX_ONE_CELL = GAS_CELL_L / L_PER_M3 / (LFL_ALARM_FRAC * LFL_VENT)   # m^3 to hold one cell below 25 % LFL
LFL_FRAC_BOX_PACK = GAS_PACK_L / L_PER_M3 / VEHICLE_BOX_M3 / LFL_VENT  # full pack in the load box, x LFL

# 4b. The propeller at the rail run-up.
PROP_RPM_RAIL = pd.PROP_RPM_MATCH_SL        # rpm, full static power at sea level (pd, ASSUMED there)
BLADE_R_CG_FRAC = 0.40      # blade CG radius / tip radius — ASSUMED, a tapered blade
BLADE_CHORD_MEAN = 0.040    # m — ASSUMED, 24-in folding CF blade class
CD_TUMBLE = 1.2             # tumbling flat plate — Hoerner band 0.8-1.2, top taken
H_RELEASE = 1.5             # m, the prop hub height on the rail — ASSUMED
PLANE_SECTOR_DEG = 15.0     # fragment spread either side of the disc plane — ASSUMED,
#                             the rotor-burst sector convention of FAA AC 20-128A
LAUNCH_PANEL_Y = 5.0        # m lateral stand-off of the launch panel from the rail — a decision


def blade_fragment():
    m = pd.PROP_MASS / 2
    R = pd.PROP_D / 2
    omega = PROP_RPM_RAIL * 2 * math.pi / S_PER_MIN
    v = omega * BLADE_R_CG_FRAC * R
    A = BLADE_CHORD_MEAN * R
    return dict(m=m, v=v, KE=0.5 * m * v * v, v_tip=omega * R, A=A)


def ballistic_range(v0, m, A, cd=CD_TUMBLE, h0=H_RELEASE, dt=0.001):
    """Largest ground range of a fragment thrown at v0 with quadratic drag,
    over launch elevations 0-60 deg in 2-deg steps. Sea-level density."""
    best = (0.0, 0.0)
    k = 0.5 * RHO_SL * cd * A / m
    for i in range(31):
        th = math.radians(2.0 * i)
        x, y, vx, vy = 0.0, h0, v0 * math.cos(th), v0 * math.sin(th)
        while y > 0:
            v = math.hypot(vx, vy)
            vx -= k * v * vx * dt
            vy -= (G0 + k * v * vy) * dt
            x += vx * dt
            y += vy * dt
        if x > best[0]:
            best = (x, 2.0 * i)
    return best


FRAG = blade_fragment()
R_FRAG, TH_FRAG = ballistic_range(FRAG["v"], FRAG["m"], FRAG["A"])
R_FRAG_VAC = FRAG["v"] ** 2 / G0                        # m, the no-drag bound
X_FWD_OF_DISC = LAUNCH_PANEL_Y * math.tan(math.radians(PLANE_SECTOR_DEG))

# 4c. Pyrotechnic reefing-line cutters and the pilot-chute spring.
STOCK_DAYS = 7              # days of consumables held at the site — a decision
CUTTER_STOCK = math.ceil(CUTTERS_PER_DAY * STOCK_DAYS)

# 4d. Pressure vessels: the rail reservoir and the cryocooler.
SPVD_PSV_LOW = 50.0         # bar L — 2014/29/EU simple pressure vessels: above this a
#                             CE-marked, EU-type-examined receiver; CITED
SPVD_PSV_MAX = 10000.0      # bar L — the directive's upper bound, CITED
SPVD_PS_MAX_BAR = 30.0      # bar — the directive's pressure ceiling, CITED
PED_ART43_PSV = 50.0        # bar L — 2014/68/EU art. 4(3) (sound engineering practice)
#                             ceiling for a group-2 gas vessel, CITED
CRYO_FILL_BARG = 30.0       # bar(g) helium fill of a tactical rotary Stirling cooler — ASSUMED
#                             (class band 20-40 bar)
CRYO_GAS_CM3 = 20.0         # cm^3 internal gas volume — ASSUMED
GAMMA_HE = 5.0 / 3.0        # monatomic
E_BRODE_CRYO = CRYO_FILL_BARG * PA_PER_BAR * CRYO_GAS_CM3 * 1e-6 / (GAMMA_HE - 1)
PSV_CRYO = CRYO_FILL_BARG * CRYO_GAS_CM3 / L_PER_M3      # bar L


def hazards_report():
    _hdr("4. GROUND-CREW HAZARDS — pack thermal runaway, propeller, pyrotechnics, pressure vessels")
    print(f"  4a PACK THERMAL RUNAWAY ({pd.PACK['S']}S{pd.PACK['P']}P, {pd.PACK['n']} cells, {pd.E_NOMINAL_WH/KJ:.2f} kWh nominal)")
    print(f"    electrical energy {E_ELEC_KJ:,.0f} kJ; heat of a full-pack runaway at {TR_HEAT_KJ_PER_WH:.1f} kJ/Wh "
          f"({SYS_SRC.split(' (')[0]}): {E_TR_KJ:,.0f} kJ ({E_TR_KJ/E_ELEC_KJ:.2f}x the electrical: the electrolyte burns)")
    print(f"    one cell: {E_TR_CELL_KJ:.0f} kJ. Over {T_TR_PACK_S:.0f} s of propagation the pack releases "
          f"{Q_TR_KW:.0f} kW mean; radiated at chi {CHI_RAD:.2f} (point source):")
    print(f"      {Q_IGNITE:5.1f} kW/m^2 (piloted ignition, adjacent packs / stores) at {R_IGNITE:5.2f} m")
    print(f"      {Q_ESCAPE:5.1f} kW/m^2 (personnel, emergency action)          at {R_ESCAPE:5.2f} m")
    print(f"      {Q_CONTINUOUS:5.1f} kW/m^2 (personnel, continuous)                at {R_CONTINUOUS:5.2f} m")
    print(f"    NFPA 855: <= {NFPA855_GROUP_KWH:.0f} kWh per group = {PACKS_PER_GROUP} packs, groups {NFPA855_SPACING:.3f} m apart;"
          f" the radiant criterion is {'larger' if R_IGNITE > NFPA855_SPACING else 'smaller'} ->")
    print(f"    STORAGE RULE: groups of <= {PACKS_PER_GROUP} packs, {SEP_STORAGE:.1f} m apart, on non-combustible ground, "
          f"at {SOC_STORE:.0%} SOC ({SOC_STORE*pd.E_NOMINAL_WH/KJ:.2f} kWh electrical per pack) (R-OPS-11)")
    print(f"    vent gas: {GAS_L_PER_AH:.1f} L/Ah -> {GAS_CELL_L:.1f} L per cell, {GAS_PACK_L/L_PER_M3:.2f} m^3 per pack; one cell "
          f"stays below {LFL_ALARM_FRAC:.0%} LFL ({LFL_VENT:.1%}) in {V_BOX_ONE_CELL:.2f} m^3,")
    print(f"      a full pack in a {VEHICLE_BOX_M3:.1f} m^3 load box is {LFL_FRAC_BOX_PACK:.1f}x the LFL: packs ride in a "
          f"vented, open-topped or ventilated box, never a sealed one")
    print(f"    a pack from any landing above the airbag's design g, any BMS fault or any visible swelling goes to "
          f"the quarantine ring ({R_QUARANTINE:.1f} m: the larger of the {R_CONTINUOUS:.1f} m radiant figure and a "
          f"{QUARANTINE_FLOOR:.0f} m jet/ejecta floor) for {T_QUARANTINE_MIN:.0f} min")
    print(f"    handling: {pd.PACK_MASS:.2f} kg is {'inside' if pd.PACK_MASS <= MAN_LIFT_CLOSE else 'OVER'} the "
          f"{MAN_LIFT_CLOSE:.0f} kg close-to-body reference and {pd.PACK_MASS/MAN_LIFT_REACH:.1f}x the {MAN_LIFT_REACH:.0f} kg "
          f"arm's-length figure: two handles, a two-person lift into the bay")
    print()
    f = FRAG
    print(f"  4b PROPELLER AT THE RAIL RUN-UP (pusher, {pd.PROP_D_IN:.0f} in, {PROP_RPM_RAIL:.0f} rpm full static power)")
    print(f"    tip speed {f['v_tip']:.0f} m/s; a released blade ({f['m']*KJ:.0f} g, CG at {BLADE_R_CG_FRAC:.0%} R) leaves at "
          f"{f['v']:.0f} m/s with {f['KE']:.0f} J")
    print(f"    ballistic range with drag (C_D {CD_TUMBLE}, {f['A']*1e4:.0f} cm^2 tumbling): {R_FRAG:.0f} m at {TH_FRAG:.0f} deg "
          f"(vacuum bound {R_FRAG_VAC:.0f} m)")
    print(f"    KEEP-OUT during run-up: nobody inside {R_FRAG:.0f} m within +/-{PLANE_SECTOR_DEG:.0f} deg of the disc plane; the "
          f"launch panel {LAUNCH_PANEL_Y:.0f} m abeam the rail stands")
    print(f"    >= {X_FWD_OF_DISC:.2f} m FORWARD of the disc (outside the sector), never aft of the wing trailing edge; the "
          f"motor is armed only from the panel (R-OPS-12)")
    print()
    print(f"  4c PYROTECHNICS AND SPRINGS: {N_CUTTERS} reefing-line cutters per recovery ({REC_SRC.split(' (')[0]}), "
          f"{CUTTERS_PER_DAY:.0f} per day, {CUTTER_STOCK} held for {STOCK_DAYS} days")
    print(f"    a canopy whose stage record shows a disreef that did not happen carries LIVE cutters: the crew counts "
          f"fired cutters against the record")
    print(f"    before touching a reefing line, and never cuts one by hand (R-OPS-13). Pilot-chute spring: "
          f"{E_PILOT_SPRING_J:.1f} J stored; the hatch is pinned on the ground.")
    print()
    print(f"  4d PRESSURE VESSELS")
    print(f"    rail reservoir: {V_RES*L_PER_M3:.1f} L at PS {P_WORK_MAX_BARG:.0f} bar -> PS.V {PSV_BAR_L:,.0f} bar L "
          f"({'above' if PSV_BAR_L > SPVD_PSV_LOW else 'below'} the {SPVD_PSV_LOW:.0f} bar L line of 2014/29/EU, "
          f"{'inside' if PSV_BAR_L <= SPVD_PSV_MAX and P_WORK_MAX_BARG <= SPVD_PS_MAX_BAR else 'OUTSIDE'} its scope)")
    print(f"      Brode energy at PS {E_BRODE_MAX/KJ:.0f} kJ = {E_BRODE_MAX/TNT_J_PER_KG*KJ:.0f} g TNT; at the corner charge "
          f"{E_BRODE_CORNER/KJ:.0f} kJ. A CE-marked receiver, relief valve at PS, hose-whip restraints,")
    print(f"      drained and vented to 0 bar before any work on the carriage or tackle (R-OPS-14)")
    print(f"    cryocooler: {CRYO_GAS_CM3:.0f} cm^3 of helium at {CRYO_FILL_BARG:.0f} bar(g) (ASSUMED class) -> PS.V "
          f"{PSV_CRYO:.2f} bar L, {PSV_CRYO/PED_ART43_PSV:.1%} of the PED art. 4(3) line;")
    print(f"      Brode energy {E_BRODE_CRYO:.0f} J. Not a field hazard; a field-serviceable item it is NOT: never opened, "
          f"never recharged outside the depot (R-OPS-15)")


# ─────────────────────────────────── 5. what this file changes in the aircraft
UMBILICAL_MASS = 0.03       # kg, ground-power umbilical connector + 0.3 m of pigtail — ASSUMED
#                             (this file owns it; layer 1's `harness` row carries it since re-baseline 2)
HARNESS_ROW_PREFIX = "harness"      # rows are looked up by prefix (re-baseline 2)
_HARNESS_ROWS = [r for r in pd.MASS_ITEMS if r[0].startswith(HARNESS_ROW_PREFIX)]
HARNESS_ROW = _HARNESS_ROWS[0][0] if _HARNESS_ROWS else HARNESS_ROW_PREFIX
HARNESS_ROW_L1 = _HARNESS_ROWS[0][1] if _HARNESS_ROWS else 0.0
UMBILICAL_IN_PD = UMBILICAL_MASS                # pd.HARNESS_MASS cites this file's figure (its comment,
#                                                 "ops 0.030"); pd exports no separate symbol for it
UMBILICAL_IN_PD_SRC = "pd.HARNESS_MASS's cited 'ops 0.030' (no exported symbol)"
DELTA_HARNESS = UMBILICAL_MASS - UMBILICAL_IN_PD                  # kg this file still adds to the `harness` row
SHOE_ROW_PREFIX = "catapult shoe"
_SHOE_ROWS = [r for r in pd.MASS_ITEMS if r[0].startswith(SHOE_ROW_PREFIX)]
SHOE_ROW = _SHOE_ROWS[0][0] if _SHOE_ROWS else SHOE_ROW_PREFIX
SHOE_ROW_L1 = _SHOE_ROWS[0][1] if _SHOE_ROWS else 0.0
P_SHOE_SIDE_ULT_SD = SF_ULT * 0.5 * MTOW * G0      # layer 2's 0.5 g side/vertical rail case, ultimate (joint 4b)
P_HOLD_DOWN_ULT = SF_ULT * max(HOLD_DOWN_N, 0.0)
P_SHOE_FWD_ULT = SF_ULT * N_X_PEAK_CORNER * MTOW * G0   # the adopted rail's peak, ultimate
P_SHOE_FWD_ULT_SD = sd.P_SHOE_ULT      # layer 2's joint 4b, on the corner PEAK since rev 3 (A-28)


def aircraft_report():
    _hdr("5. WHAT OPERATIONS CHANGE IN THE AIRCRAFT — loads on the shoe, the mass rows")
    print(f"  catapult shoe, forward: layer 2 sizes joint 4b on the corner PEAK ({sd.A_RAIL_SHOE:.2f} g at pd.MTOW): "
          f"{P_SHOE_FWD_ULT_SD:,.0f} N ult;")
    print(f"    this file's rail at the corner peaks at {N_X_PEAK_CORNER:.2f} g: {P_SHOE_FWD_ULT:,.0f} N ult "
          f"({P_SHOE_FWD_ULT/P_SHOE_FWD_ULT_SD-1:+.1%}) — "
          f"{'covered (A-28 closed)' if P_SHOE_FWD_ULT <= P_SHOE_FWD_ULT_SD * 1.005 else 'NOT covered: sd re-sizes (U-2)'}")
    print(f"  catapult shoe, uplift: the latch's {HOLD_DOWN_N:,.0f} N limit = {P_HOLD_DOWN_ULT:,.0f} N ult vs layer 2's "
          f"{P_SHOE_SIDE_ULT_SD:,.0f} N side/vertical case -> "
          f"{'INSIDE it, no change' if P_HOLD_DOWN_ULT <= P_SHOE_SIDE_ULT_SD else 'ABOVE it: re-size'}")
    print(f"  mass: `{SHOE_ROW}` {SHOE_ROW_L1:.2f} kg stands (the latch and cradle are carriage-side);")
    print(f"        `{HARNESS_ROW}` {HARNESS_ROW_L1:.3f} kg already carries the {UMBILICAL_MASS:.3f} kg ground-power "
          f"umbilical connector (R-OPS-9; {UMBILICAL_IN_PD_SRC}: {UMBILICAL_IN_PD:.3f} kg) -> this file's delta on the row "
          f"{DELTA_HARNESS:+.3f} kg")


# ─────────────────────────────────────── RE-BASELINE 2 CONVERGENCE
CONV_TOL_FRAC = 0.02        # within 2 % of layer 1's snapshot is converged — a decision
LC_CORNER_PD_G = LC_CORNER["a_g"]            # g, pd.launch_case's mean rail g at the corner on CAT_STROKE
N_MEAN_CORNER_ALONG = RUN_CORNER["n_mean"] - math.sin(math.radians(RAIL_ELEV_DEG))   # g, the same quantity here


def convergence_rows():
    """(quantity, ops, snapshot, unit, tolerance (abs), inside, basis) for each
    number this file owns that layer 1 now carries."""
    g_true = launch_grad_true_mu(*LAUNCH_CORNER)[0]
    rows = [
        ("catapult stroke", STROKE, pd.CAT_STROKE, "m", 0.5 * STROKE_STEP,
         f"pd.CAT_STROKE; this file picks on a {STROKE_STEP:.2f} m step"),
        ("mean rail g at the corner (along the rail)", N_MEAN_CORNER_ALONG, LC_CORNER_PD_G, "g",
         CONV_TOL_FRAC * LC_CORNER_PD_G, "pd.launch_case(h, dT)['a_g'] on CAT_STROKE"),
        ("launch climb gradient at the corner", g_true, LC_CORNER["grad"], "-",
         CONV_TOL_FRAC * LC_CORNER["grad"], "pd.launch_case(h, dT)['grad'] (A-27)"),
    ]
    return [(q, a, b, u, a - b, tol, abs(a - b) <= tol, basis) for q, a, b, u, tol, basis in rows]


CONVERGENCE = convergence_rows()
CONVERGED_ALL = all(r[6] for r in CONVERGENCE)
# A-26 on THIS aircraft: the adopted launcher at the hot-high corner
A26_P_OK = P0_CORNER_G <= P_WORK_MAX_BARG * PA_PER_BAR
A26_P_DESIGN_OK = P0_CORNER_G <= P_DESIGN_FRAC * P_WORK_MAX_BARG * PA_PER_BAR
A26_G_OK = N_X_PEAK_CORNER <= CAT_G_MAX
A26_GRAD_OK = LC_CORNER["grad"] >= CAT_CLIMB_GATE
A26_CLOSED = A26_P_OK and A26_G_OK and A26_GRAD_OK
A28_PD_OK = LC_CORNER_PD_G <= CAT_G_MAX


def convergence_report():
    _hdr("RE-BASELINE 2 CONVERGENCE — this file's numbers vs the snapshot layer 1 now carries")
    print(f"  tolerance: {CONV_TOL_FRAC:.0%} of the snapshot, or half the stroke step for the stroke (decisions)")
    print(f"  {'quantity':44s}{'ops':>10s}{'snapshot':>10s}{'delta':>10s}  verdict")
    for q, a, b, u, d, tol, inside, basis in CONVERGENCE:
        fmt = ".4f" if u in ("-", "g") else ".3f"
        print(f"  {q:44s}{format(a, fmt):>10s}{format(b, fmt):>10s}{format(d, '+' + fmt):>10s}  "
              f"{'CONVERGED' if inside else 'OUTSIDE TOL.'}")
        print(f"      [{u}; {basis}]")
    print(f"  A-26 at the corner on the {MTOW:.2f} kg aircraft ({LAUNCH_CORNER[0]:,.0f} m, ISA{LAUNCH_CORNER[1]:+.0f}): charge "
          f"{P0_CORNER_G/PA_PER_BAR:.2f} bar(g) vs {P_WORK_MAX_BARG:.0f} rating ({'OK' if A26_P_OK else 'OVER'}; design line "
          f"{P_DESIGN_FRAC*P_WORK_MAX_BARG:.0f} {'OK' if A26_P_DESIGN_OK else 'OVER'}), peak {N_X_PEAK_CORNER:.2f} g vs "
          f"{CAT_G_MAX:.1f} ({'OK' if A26_G_OK else 'OVER'}), release gradient {LC_CORNER['grad']:.3f} vs {CAT_CLIMB_GATE:.2f} "
          f"({'OK' if A26_GRAD_OK else 'UNDER'}) -> {'CLOSED: the ' + format(STROKE, '.2f') + ' m stroke / ' + format(RAIL_L, '.2f') + ' m rail holds' if A26_CLOSED else 'OPEN'}")
    print(f"  A-28: pd.launch_case at the corner now gives {LC_CORNER_PD_G:.2f} g mean on CAT_STROKE {pd.CAT_STROKE:.2f} m vs "
          f"{CAT_G_MAX:.1f} g -> {'CLOSED for the rail' if A28_PD_OK else 'OPEN'}; the shoe finding (corner PEAK, not sea-level "
          f"mean) stands for sd/lam (U-2).")
    print(f"  not owned here, used here: the station hotel {HOTEL_STATION_W:.1f} W ({SYS_SRC}) vs pd.HOTEL_W {pd.HOTEL_W:.1f} W "
          f"({HOTEL_STATION_W - pd.HOTEL_W:+.1f} W, {'inside' if abs(HOTEL_STATION_W / pd.HOTEL_W - 1) <= CONV_TOL_FRAC else 'OUTSIDE'} "
          f"{CONV_TOL_FRAC:.0%}: sys's finding against layer 1, carried into the sortie energy); the umbilical "
          f"{UMBILICAL_MASS:.3f} kg is in pd's harness row ({UMBILICAL_IN_PD_SRC}).")
    print(f"  A-27: {'CLOSED — pd.launch_case takes (h, dT)' if CONVERGENCE[2][6] else 'OPEN'}; A-24: owned here as R-OPS-16 "
          f"(band {ICE_BAND_SRC}).")
    if HAVE_SYS:
        print(f"  A-33: packs for 24 h — ops {N_PACKS} (fleet rotation, {AVAIL_PACK:.0%} availability) vs sys "
              f"{sysm.PACKS_FOR_CONTINUOUS}; ops owns the number.")
    else:
        print(f"  A-33: packs for 24 h — ops {N_PACKS} (fleet rotation, {AVAIL_PACK:.0%} availability); ops owns the number "
              f"(sys absent, no comparison).")
    print(f"  VERDICT: {'every owned figure is inside tolerance of the snapshot' if CONVERGED_ALL else 'at least one owned figure is OUTSIDE tolerance'}")


# ─────────────────────────────────────── 6. requirements and upstream findings
def requirements():
    """R-OPS-<n>: (id, closes / answers, text with its acceptance number)."""
    fam = FAMILY["run"]
    return [
        ("R-OPS-1", "R-PD-GIMBAL-G",
         f"the cooled-MWIR turret (and its mount) qualified to {N_X_PEAK_CORNER:.2f} g x {SF_ULT} = "
         f"{N_X_PEAK_CORNER*SF_ULT:.2f} g along x for {RUN_CORNER['t']*1000:.0f} ms, half-sine or worse; on the "
         f"family rail {fam['n_pk']:.2f} g suffices. Acceptance: shock table, boresight shift and dewar vacuum unchanged."),
        ("R-OPS-2", "reuse",
         f"an adapter cradle carries the 26E's catapult shoe on the 26-M's {FAMILY_RAIL_L:.0f} m rail; proof-loaded to "
         f"{SF_ULT} x {fam['n_pk']:.2f} g x {MTOW:.1f} kg = {SF_ULT*fam['n_pk']*MTOW*G0/KJ:.2f} kN; ten live launches with "
         f"accelerometer record <= {fam['n_pk']*1.1:.1f} g peak."),
        ("R-OPS-3", "R-SD-XWIND",
         f"the rail base trains through 360 deg; launch only with the rail within the heading tolerance of the mean wind "
         f"({heading_tolerance(W_LAUNCH_MAX):.0f} deg at {W_LAUNCH_MAX:.0f} m/s) and no tailwind component; the "
         f"{XWIND_REQ_L2:.0f} m/s requirement is met by the rail, not the fins ({XWIND_LIMIT_L2:.1f} m/s)."),
        ("R-OPS-4", "sd joint 4b",
         f"the shoe latch holds {HOLD_DOWN_N:,.0f} N uplift limit ({P_HOLD_DOWN_ULT:,.0f} N ult) and releases at end of "
         f"stroke only; launch mean-wind ceiling {W_LAUNCH_MAX:.0f} m/s."),
        ("R-OPS-5", "R-PROP-7 (limit)",
         f"launch envelope on the adopted {STROKE:.2f} m rail: density altitude <= {DA_G_FAIL:,.0f} m (gimbal g binds; "
         f"field <= {LIMITS_HOT['g'][0]:,.0f} m at ISA{pd.DT_HOT:+.0f}); on the family rail <= {FAMILY_DA_LIMIT:,.0f} m. "
         f"The launch climb gate is not binding below {DA_GRAD_FAIL_ISA:,.0f} m DA."),
        ("R-OPS-6", "R-REC-8 (field)",
         f"recovery only with V10 <= {V10_RECOVERY_LIMIT:.1f} m/s into a field of >= {FIELD_REQUIRED:.0f} m square "
         f"(95 % touchdown circle {dispersion(V_LAND_WIND_REC)['R95']:.0f} m from a {H_DEPLOY:.0f} m deployment); "
         f"demonstrated: 20 recoveries, all inside the circle."),
        ("R-OPS-7", "rec RELEASE row",
         f"the touchdown canopy release fires within {RELEASE_DELAY:.0f} s of contact on every landing; ground-drag "
         f"threshold {V10_DRAG_AIRCRAFT:.1f} m/s. Procedure: approach from upwind, collapse by a skirt line."),
        ("R-OPS-8", "R-SYS-11",
         f"an emergency deployment at station altitude drifts up to "
         f"{(descent(pd.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V_LAND_WIND_REC)['drift'])/KJ:.1f} km at V10 "
         f"{V_LAND_WIND_REC:.0f} m/s: the SORA ground-risk buffer is drawn from that drift, per flight, on the forecast"
         + (f"; below rec's {H_MIN_UPSET:.0f} m AGL upset floor ({T_BELOW_FLOOR_S/S_PER_MIN:.1f} min per sortie) the launch "
            f"and recovery areas carry the unrecovered-impact risk." if math.isfinite(H_MIN_UPSET) else ".")),
        ("R-OPS-9", "env/sys",
         f"a ground-power umbilical carries the {T_COOLDOWN_S/S_PER_MIN:.0f} min cryocooler cool-down "
         f"({E_PRELAUNCH_WH:.0f} Wh) and pre-flight; with a blower on the umbilical cart for the +50 C cool-down "
         f"(closes env's R-ENV-3 hand-off); the {UMBILICAL_MASS:.2f} kg connector is in layer 1's harness row ({DELTA_HARNESS:+.2f} kg)."),
        ("R-OPS-10", "use case A",
         f"24 h overwatch needs {N_AC_FLEET} aircraft, {N_PACKS} packs, {N_CHARGERS} x {CHARGER_P_W/KJ:.1f} kW chargers, "
         f"a {GENSET_KVA:.1f} kVA generator, {FUEL_DAY_L:.0f} L of fuel and {CREW_PER_DAY} crew per day; replaces "
         f"sys's R-SYS-6 pack count."),
        ("R-OPS-11", "R-SYS-10 (ground)",
         f"packs stored in groups of <= {PACKS_PER_GROUP}, {SEP_STORAGE:.1f} m apart, at {SOC_STORE:.0%} SOC; carried in a "
         f"ventilated box (a sealed {VEHICLE_BOX_M3:.0f} m^3 box reaches {LFL_FRAC_BOX_PACK:.0f}x LFL on one pack); "
         f"quarantine ring {R_QUARANTINE:.0f} m, {T_QUARANTINE_MIN:.0f} min."),
        ("R-OPS-12", "prop",
         f"run-up keep-out {R_FRAG:.0f} m within +/-{PLANE_SECTOR_DEG:.0f} deg of the disc; panel {LAUNCH_PANEL_Y:.0f} m "
         f"abeam and >= {X_FWD_OF_DISC:.1f} m forward of the disc; motor armed only from the panel."),
        ("R-OPS-13", "rec cutters",
         f"cutter accounting after every recovery; {CUTTER_STOCK} cutters stocked as UN 1.4S-class articles; "
         f"no reefing line cut by hand."),
        ("R-OPS-14", "rail",
         f"the {V_RES*L_PER_M3:.0f} L reservoir is a CE-marked 2014/29/EU receiver ({PSV_BAR_L:,.0f} bar L), "
         f"relief valve at {P_WORK_MAX_BARG:.0f} bar, proof {SF_ULT} PS; drained to 0 bar before work on the carriage."),
        ("R-OPS-15", "isr",
         f"the cryocooler ({PSV_CRYO:.2f} bar L) is a depot item: never opened or recharged in the field."),
        ("R-OPS-16", "R-ENV-7 (A-24)",
         f"no launch when visible moisture is forecast at {ICE_T_HI_C:+.0f} to {ICE_T_LO_C:+.0f} C anywhere between the field and "
         f"station (the {pd.CRUISE_ALT:,.0f} m station is in that band from ISA{DT_STATION_ICE[0]:+.0f} to "
         f"ISA{DT_STATION_ICE[1]:+.0f}); an inadvertent entry leaves cloud"
         + (f" within {T_EXIT_ICE_S/S_PER_MIN:.0f} min" if T_EXIT_ICE_S is not None else "")
         + f" with `fcs` holding {pd.CRUISE_VS_MARGIN:.1f} Vs_iced; the {pd.T_ONSTATION_REQ:.1f} h requirement and R-OPS-10 are "
         f"clear-air figures. Acceptance: the launch checklist carries the forecast freezing level and cloud tops."),
    ]


REQUIREMENTS = requirements()
BRIEF_KE_RATIO = 1.47       # the ops brief's ratio of layer 1's launch energy to 3,227 J — CITED (brief)
REQ_IDS = tuple(r[0] for r in REQUIREMENTS)


def requirements_report():
    _hdr("6. REQUIREMENTS ISSUED BY THIS FILE (R-OPS-n) — each with its acceptance number")
    for rid, closes, text in REQUIREMENTS:
        words, line, lines = text.split(), "", []
        for w in words:
            if len(line) + len(w) + 1 > 70:
                lines.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        print(f"  {rid:9s}[{closes}]")
        for ln in lines:
            print(f"            {ln}")


def upstream_report():
    _hdr("7. UPSTREAM FINDINGS (the upstream files are not edited; the corrected numbers are here)")
    g_true, D_true = launch_grad_true_mu(*LAUNCH_CORNER)
    if abs(g_true - LC_CORNER["grad"]) < 1e-9:
        print(f"  U-1 CLOSED upstream: pd.launch_case(m, h=, dT=) now evaluates the release drag on the field's own "
              f"viscosity (A-27); this file's rebuild gives the same corner gradient, {g_true:.5f}.")
    else:
        print(f"  U-1 fischer26e_pd.py, launch_case(): the release drag is not on the field's viscosity: gradient "
              f"{g_true:.5f} with it vs {LC_CORNER['grad']:.5f} as published ({g_true/LC_CORNER['grad']-1:+.2%}).")
    a25 = LC_CORNER["V_exit"] ** 2 / (2 * pd.CAT_RAIL_L) / G0 + math.sin(math.radians(RAIL_ELEV_DEG))
    if abs(pd.CAT_STROKE - STROKE) < 1e-9:
        print(f"  U-2 (rail) CLOSED upstream: the build page's {pd.CAT_RAIL_L:.1f} m rail needs {a25:.2f} g mean at the "
              f"corner, over CAT_G_MAX {CAT_G_MAX:.1f}; pd.launch_case now launches on CAT_STROKE {pd.CAT_STROKE:.2f} m, "
              f"which is this file's re-derived stroke on this aircraft (RE-BASELINE 2 CONVERGENCE).")
    else:
        print(f"  U-2 fischer26e_pd.py, CAT_STROKE = {pd.CAT_STROKE:.2f} m: this file's stroke on this aircraft is {STROKE:.2f} m "
              f"({RAIL_L:.2f} m rail); pd.launch_case()['a_g'] is on the wrong stroke.")
    print(f"  U-2 (shoe) fischer26e_sd.py joint 4b sizes the catapult shoe on pd.launch_case()['a_g'], the SEA-LEVEL "
          f"MEAN {pd.launch_case()['a_g']:.2f} g on the {pd.CAT_STROKE:.2f} m stroke; the design value is the corner PEAK "
          f"{N_X_PEAK_CORNER:.2f} g ({P_SHOE_FWD_ULT:,.0f} N ult, {P_SHOE_FWD_ULT/P_SHOE_FWD_ULT_SD-1:+.0%}; A-28). "
          f"`lam`/`sd` re-check the shoe bolts and keel bearing on it.")
    if HAVE_SYS:
        print(f"  U-3 fischer26e_sys.py, PACKS_FOR_CONTINUOUS = {sysm.PACKS_FOR_CONTINUOUS}: one aircraft, a {sysm.T_SORTIE_H:.2f} h "
              f"sortie with no retrieval, handover,")
        print(f"      rest or availability, and a full-pack charge. With them the count is {N_PACKS} packs "
              f"({N_PACK_ROTATION:.2f} committed / {AVAIL_PACK:.0%}), on {N_AC_FLEET} aircraft.")
        print(f"      sys also runs the cool-down on the pack ({E_PRELAUNCH_WH:.0f} Wh); this file moves it to the "
              f"umbilical (R-OPS-9).")
    print(f"  U-4 fischer26e_sd.py, V_XWIND_LAUNCH = {XWIND_REQ_L2:.0f} m/s is written as an AIRCRAFT requirement the fins "
          f"cannot meet ({XWIND_LIMIT_L2:.2f} m/s);")
    print(f"      it is an OPERATING requirement, met by training the rail (R-OPS-3). The aircraft's own number stands.")
    print(f"  U-5 the brief quotes {BRIEF_KE_RATIO:.2f} x {pd.CAT_KE_L1:,.0f} J = {BRIEF_KE_RATIO*pd.CAT_KE_L1:,.0f} J for "
          f"layer 1's launch energy; pd.launch_case() gives {LC_SL['KE']:,.0f} J at sea level")
    print(f"      ({LC_SL['KE']/pd.CAT_KE_L1:.2f}x) at the frozen {MTOW:.2f} kg. This file uses pd's number.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    # imported, not retyped
    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    ok(CAT_G_MAX == pd.CAT_G_MAX and CAT_CLIMB_GATE == pd.CAT_CLIMB_GATE, "gates imported")
    ok(abs(LC_SL["KE"] / pd.launch_case()["KE"] - 1) < 1e-5, "sea-level launch point is layer 1's (isa(0) vs RHO_SL)")
    # 1. rail energy balance: work at the carriage + motor = KE (both) + rise + friction + drag
    for r in (RUN_CORNER, RUN_SL, FAMILY["run"]):
        lhs = r["W_car"] + r["W_thr"]
        rhs = r["KE_ac"] + r["KE_car"] + r["PE"] + r["W_fric"] + r["W_drag"]
        ok(abs(lhs - rhs) / rhs < 5e-3, f"rail energy balance {lhs:.1f} vs {rhs:.1f} J")
        ok(abs(r["W_car"] - r["W_gas"] * _chain_eta()) < 1e-6, "stored work x chain eta = carriage work")
    # stored = (KE + rise + friction + drag - motor) / eta
    r = RUN_CORNER
    ok(abs(r["W_gas"] - (r["KE_ac"] + r["KE_car"] + r["PE"] + r["W_fric"] + r["W_drag"] - r["W_thr"]) / _chain_eta())
       / r["W_gas"] < 5e-3, "gas work = (KE + losses - motor) / eta")
    ok(E_STORED_CORNER > r["W_gas"] and E_BRODE_CORNER > E_STORED_CORNER * 0.5, "the reservoir holds what the stroke uses")
    # 2. g scales as v^2 / 2L (mean, by definition of a uniform-acceleration equivalent) ...
    s_th = math.sin(math.radians(RAIL_ELEV_DEG))
    for rr, L in ((RUN_CORNER, STROKE), (FAMILY["run"], FAMILY["stroke"])):
        ok(abs((rr["n_mean"] - s_th) * G0 - rr["V"] ** 2 / (2 * L)) < 1e-9, "mean g = V^2 / 2L")
    ok(abs((RUN_CORNER["n_mean"] - s_th) / (FAMILY["run"]["n_mean"] - s_th)
           - FAMILY["stroke"] / STROKE * (RUN_CORNER["V"] / FAMILY["run"]["V"]) ** 2) < 1e-9, "g ratio = L ratio at equal V")
    # ... and a stiff reservoir tends to the constant-force closed form: peak -> mean, t -> 2L/V
    stiff = stroke_run(P0_CORNER_G * 0.8, BORE, 1.0e3, STROKE, *LAUNCH_CORNER)
    ok(stiff["n_pk"] / stiff["n_mean"] - 1 < 0.03, "infinite reservoir: peak g within 3 % of mean")
    ok(abs(stiff["t"] / (2 * STROKE / stiff["V"]) - 1) < 0.03, "infinite reservoir: t = 2L/V")
    ok(RUN_CORNER["n_pk"] > RUN_CORNER["n_mean"], "a drooping reservoir peaks above its mean")
    # exit speed monotone in pressure; zero pressure does not launch
    v1 = stroke_run(0.6 * P0_CORNER_G, BORE, V_RES, STROKE, *LAUNCH_CORNER)["V"]
    v2 = stroke_run(0.8 * P0_CORNER_G, BORE, V_RES, STROKE, *LAUNCH_CORNER)["V"]
    ok(0 < v1 < v2 < RUN_CORNER["V"] + 1e-9, "exit speed monotone in reservoir pressure")
    ok(not stroke_run(0.0, BORE, V_RES, STROKE)["ok"], "zero pressure: motor alone does not climb the rail")
    ok(abs(RUN_CORNER["V_air"] - V_EXIT_CORNER) < 1e-3, "the solved charge hits layer 1's exit speed")
    # the adopted stroke is the smallest that works
    ok(N_X_PEAK_CORNER <= CAT_G_MAX and LAUNCHER["sections"] <= RAIL_SECTIONS_MAX, "adopted rail meets g and folds")
    ok(P0_CORNER_G <= P_DESIGN_FRAC * P_WORK_MAX_BARG * PA_PER_BAR + 1e-6, "corner charge inside the design pressure")
    sm = size_launcher(STROKE - STROKE_STEP, V_EXIT_CORNER, *LAUNCH_CORNER)
    ok(sm is None or sm["run"]["n_pk"] > CAT_G_MAX or sm["sections"] > RAIL_SECTIONS_MAX, "one step shorter fails")
    ok(FAMILY["run"]["n_pk"] < N_X_PEAK_CORNER, "the longer family rail is gentler")
    # 3. launch envelope
    ok(abs(crosswind_limit_at(2 * V_S1) - 2 * crosswind_limit_at(V_S1)) < 1e-9, "crosswind limit linear in V")
    ok(heading_tolerance(0.0) == 90.0 and heading_tolerance(12.0) < heading_tolerance(6.0), "heading tolerance falls with wind")
    ok(abs(hold_down(W_UPLIFT_ZERO)) < 1e-6 and hold_down(0.0) < 0, "hold-down zero at the lift-off wind")
    ok(launch_on(0.0, 0.0, headwind=4.0)[0] < P0_SL_G, "a headwind needs less charge")
    ok(abs(launch_grad_true_mu(*LAUNCH_CORNER)[0] - LC_CORNER["grad"]) < 1e-9,
       "pd.launch_case evaluates the field's own viscosity (A-27 / U-1 closed upstream)")
    h_dT = [_bisect_h(_grad_margin, dT) for dT in DT_TABLE]
    ok(all(h_dT[i] > h_dT[i + 1] for i in range(len(h_dT) - 1)), "the field-elevation ceiling is monotone in dT")
    ok(LIMITS_HOT["g"][0] < LIMITS_ISA["g"][0] and LIMITS_HOT["p"][0] < LIMITS_ISA["p"][0], "hot day lowers every limit")
    ok(DA_G_FAIL >= LC_CORNER["DA"] - 1.0, "the rail holds the corner it was sized on")
    # 4. recovery
    ok(field_needed(8.0)[0] > field_needed(2.0)[0], "field grows with wind")
    ok(wind_limit_for_field(FIELD_STATED) >= wind_limit_for_field(FIELD_SIDES_TABLE[-2]), "limit grows with field")
    ok(abs(DESCENT_STATION["t"] / DESCENT_STATION_OWN["t"] - 1) < 0.05, "own descent within 5 % of rec's")
    ok(dispersion(0.0)["drift"] == 0.0, "no wind, no drift")
    ok(abs(canopy_ground_drag(V10_DRAG_AIRCRAFT) - F_SLIDE_N) / F_SLIDE_N < 1e-6, "drag threshold solves")
    ok(V10_CREW_TWO > V10_CREW_ONE, "two crew hold more")
    # 5. the day
    ok(abs(sum(v for _, v in DAY_ROWS) - E_DAY_WH) < 1e-9, "the day's energy sums")
    ok(abs(SORTIES_PER_DAY * T_INTERVAL_S - H_PER_DAY * S_PER_H) < 1e-6, "sorties x interval = 24 h")
    ok(N_AC_FLEET * AVAIL_AIRCRAFT >= N_AC_ROTATION and N_PACKS * AVAIL_PACK >= N_PACK_ROTATION, "fleet covers rotation")
    ok(abs(sum(t for _, t, _, _ in TIMELINE) - T_AC_CYCLE_S) < 1e-9, "timeline sums")
    ok(E_SORTIE_WH < pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC), "the sortie leaves the reserve in the pack")
    ok(abs(charge(2 * E_SORTIE_WH)["t"] - 2 * CHG["t"]) < 1e-6, "charge time linear in energy")
    if HAVE_SYS:
        full = charge(pd.E_USABLE_WH)
        ok(abs(full["t"] / S_PER_H - sysm.CHARGE["t"]) < 1e-9 and abs(full["E_ac"] - sysm.CHARGE["E_ac"]) < 1e-6,
           "this file's charge law reproduces sys.charge_case at the usable energy")
    ok(abs(FUEL_DAY_L - E_DAY_WH / KJ * GENSET_L_PER_KWH) < 1e-12, "fuel = kWh x L/kWh")
    ok(GENSET_KVA is not None and GENSET_KVA * KJ * GENSET_LOAD_MAX >= P_PEAK_GROUND_W, "a generator carries the peak")
    # 6. transit
    ok(abs(station_after_transit(0.0) - pd.T_ONSTATION_AVAIL) < 1e-9, "zero radius reproduces pd's on-station hours")
    ok(station_after_transit(3.0e4, 5.0) < station_after_transit(3.0e4, 0.0), "a wind costs an out-and-back")
    ok(abs(station_after_transit(R_ZERO_STATION)) < 1e-6, "zero-station radius solves")
    ok(P_BR_W / V_BR <= pd.P_CRUISE_W / pd.V_CRUISE_DESIGN + 1e-9, "best-range beats best-endurance per metre")
    # 7. hazards
    ok(E_TR_KJ > E_ELEC_KJ > 0, "runaway heat exceeds the electrical energy (the electrolyte burns)")
    ok(abs(radiant_distance(Q_IGNITE / 4) - 2 * R_IGNITE) < 1e-9, "radiant distance ~ q^-1/2")
    ok(R_FRAG < R_FRAG_VAC, "drag shortens the fragment range")
    ok(ballistic_range(1e-6, FRAG["m"], FRAG["A"])[0] < 1e-3, "zero speed, zero range")
    ok(PACKS_PER_GROUP * pd.E_NOMINAL_WH <= NFPA855_GROUP_KWH * KJ, "group inside the NFPA 855 limit")
    ok(R_QUARANTINE >= R_CONTINUOUS and SEP_STORAGE >= NFPA855_SPACING, "rules no looser than their criteria")
    ok(len(set(REQ_IDS)) == len(REQ_IDS), "requirement ids unique")
    # 8. icing band and convergence
    fl = [r["a"] for r in ICE_ROWS if r["a"] is not None and r["a"] > 0]
    ok(all(fl[i] < fl[i + 1] for i in range(len(fl) - 1)), "the freezing level rises with a warmer day")
    ok(DT_STATION_ICE[1] - DT_STATION_ICE[0] == ICE_T_HI_C - ICE_T_LO_C, "station band width in dT = band width in C")
    ok(abs(t_static_c(pd.CRUISE_ALT, DT_STATION_ICE[1]) - ICE_T_HI_C) < 1e-9, "station at the band top on its dT")
    ok(all(abs(r[4] - (r[1] - r[2])) < 1e-12 for r in CONVERGENCE), "convergence deltas computed")
    ok(abs(STROKE - pd.CAT_STROKE) <= 0.5 * STROKE_STEP or not CONVERGENCE[0][6], "stroke verdict consistent")
    ok(abs(LC_CORNER_PD_G - V_EXIT_CORNER ** 2 / (2 * pd.CAT_STROKE) / G0) < 1e-9, "pd's a_g = V^2 / 2 L on CAT_STROKE")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("carriage 15 % MTOW, 0.60 m long; rail mu 0.05; rail elevation 10 deg; buffer 15 g",
     "launcher class figures; the carriage mass sets 13 % of the rail's work (its KE goes into the buffer)."),
    ("4:1 tackle at 0.975 per sheave, cylinder seal eta 0.92, valve pressure eta 0.90, dead volume 10 %",
     "the pneumatic chain; together they are the 0.75 between stored gas work and carriage work."),
    ("P_DESIGN_FRAC 0.80 of the ISO 15552 10 bar rating; droop to 85 %; 3.2 m vehicle load length, one fold",
     "decisions: they choose the stroke, the bore and the reservoir; each is priced in the stroke table."),
    ("26-M rail 6 m / 10.5 kJ with this file's carriage and buffer",
     "the family figures are CITED; its carriage is not in this package and is assumed equal to this one."),
    ("gust factor 1.5, lull credit 50 %, launch mean-wind ceiling 10 m/s, uplift at CLmax",
     "the launch wind rules; ESDU band for the gust factor, the rest are decisions."),
    ("dispersion: nav 3 m, wind estimate 1 m/s, turbulence 0.15 / 5 s, glide 0.3 m/s, line stretch 20 %",
     "the recovery field is linear in the wind-estimate term; a measured-wind descent profile is the fix."),
    ("canopy on the ground C_D 0.40 on S_o, grass mu 0.40, 250 N per crew member, 3 s release delay, 10 m clearance",
     "no source gives a cross canopy's ground drag; the flying C_D is printed as the bound."),
    ("timeline: pre-flight 15, retrieval 20, repack 45 (off path), handover 10, pack rest 20, handling 10 min",
     "procedure times, to be replaced by timed rehearsals."),
    ("availability 0.75 aircraft / 0.90 packs, charger duty 0.90, GCS 400 W, compressor 1.5 kW / 200 L/min / eta 0.45",
     "fleet and ground-equipment class figures; the fleet count is ceil() of them and moves in whole aircraft."),
    ("crew 5 per 8 h shift", "a staffing decision, printed so the day's total can be audited."),
    ("TR heat 4 kJ/Wh (sys), 300 s propagation, chi_r 0.30, 1.5 L/Ah vent gas, LFL 6.5 %, 3 m^3 load box",
     "battery-fire class figures; the separation is a point-source radiation estimate, conservative near field."),
    ("prop blade: 50 % of PROP_MASS, CG at 40 % R, 40 mm mean chord, C_D 1.2 tumbling, 1.5 m hub, +/-15 deg sector",
     "fragment class figures; the sector is the AC 20-128A rotor-burst convention."),
    ("cryocooler helium 30 bar(g) in 20 cm^3", "a tactical rotary Stirling class figure; quote-only (R-PD-GIMBAL-G's vendor)."),
    ("umbilical connector 0.03 kg", "the only mass this file owns on the aircraft; layer 1's harness row now carries it."),
]
if not HAVE_SYS:
    ASSUMPTIONS.append(("sys absent: its charger, genset, hotel and TR figures restated", "rerun with sys present."))
if not HAVE_REC:
    ASSUMPTIONS.append(("rec absent: 200 m deployment, 4 cutters, canopy at MTOW", "rerun with rec present."))


def summary_report():
    _hdr("0. SUMMARY — what ground operations close, and what they find")
    print(f"  catapult: {STROKE:.2f} m stroke / {RAIL_L:.2f} m rail, {BORE*1000:.0f} mm bore, {TACKLE_N}:1 tackle, "
          f"{V_RES*L_PER_M3:.0f} L reservoir at {P0_CORNER_G/PA_PER_BAR:.2f} bar(g) for the corner;")
    print(f"    gimbal sees {N_X_PEAK_CORNER:.2f} g peak at the corner, {RUN_DESIGN['n_pk']:.2f} g at the design field "
          f"(R-PD-GIMBAL-G -> R-OPS-1). The 26-M's {FAMILY_RAIL_L:.0f} m rail does it at "
          f"{FAMILY['run']['n_pk']:.2f} g with {FAMILY_MARGIN:.2f}x energy margin.")
    print(f"  launch envelope: rail trained into wind (fins hold {XWIND_LIMIT_L2:.1f} m/s); adopted rail to DA "
          f"{DA_G_FAIL:,.0f} m, family rail to DA {FAMILY_DA_LIMIT:,.0f} m; climb gate fails only at DA {DA_GRAD_FAIL_ISA:,.0f} m.")
    print(f"  recovery: V10 <= {V10_RECOVERY_LIMIT:.1f} m/s into >= {FIELD_REQUIRED:.0f} m square; canopy drags the "
          f"aircraft above {V10_DRAG_AIRCRAFT:.1f} m/s; emergency drift from station up to "
          f"{descent(pd.H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V_LAND_WIND_REC)['drift']/KJ:.1f} km.")
    print(f"  24 h overwatch: {N_AC_FLEET} aircraft, {N_PACKS} packs, {N_CHARGERS} chargers, {E_DAY_WH/KJ:.0f} kWh and "
          f"{FUEL_DAY_L:.0f} L fuel/day, {GENSET_KVA:.1f} kVA set; out-and-back {R_REQ_STATION/KJ:.1f} km keeps {pd.T_ONSTATION_REQ:.1f} h on station.")
    print(f"  weather: no flight in visible moisture at {ICE_T_HI_C:+.0f} to {ICE_T_LO_C:+.0f} C (R-OPS-16, env R-ENV-7); the "
          f"station is in that band from ISA{DT_STATION_ICE[0]:+.0f} to ISA{DT_STATION_ICE[1]:+.0f}.")
    print(f"  re-baseline 2: {'every owned figure converged on the layer-1 snapshot' if CONVERGED_ALL else 'NOT every owned figure converged'}; "
          f"A-26 {'closed' if A26_CLOSED else 'OPEN'} at {MTOW:.2f} kg.")
    print(f"  hazards: {E_TR_KJ/KJ:.1f} MJ in a pack runaway, storage groups of {PACKS_PER_GROUP} at {SEP_STORAGE:.1f} m; "
          f"prop keep-out {R_FRAG:.0f} m in-plane; reservoir {E_BRODE_MAX/KJ:.0f} kJ Brode.")


def main():
    print("=" * 88)
    print("FISCHER 26E — GROUND OPERATIONS (ops): catapult, launch, recovery, the day, hazards")
    print("=" * 88)
    print(f"  MTOW {MTOW:.2f} kg (pd); recovery data: {REC_SRC}; charging / hotel data: {SYS_SRC}")
    summary_report()
    catapult_report()
    family_report()
    envelope_report()
    icing_report()
    recovery_report()
    day_report()
    transit_report()
    hazards_report()
    aircraft_report()
    convergence_report()
    requirements_report()
    upstream_report()
    selfcheck()
    print()
    print("=" * 88)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 88)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    print("=" * 88)
    print("NOT IN THIS FILE")
    print("=" * 88)
    for x in ("the carriage and rail structure (a launcher is ground equipment with its own design file)",
              "the cold-soak pack warm-up energy and time before charge (`env` owns the film and its energy)",
              "the SORA itself: this file gives the drift and the field; the ground-risk class is the operator's",
              "the C2 spectrum allocation and the lost-link procedure (`sys` R-SYS-12)",
              "timed rehearsals: every procedure time above is a stated figure until a crew is timed doing it"):
        print(f"  - {x}")


if __name__ == "__main__":
    main()
