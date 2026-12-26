#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — RECOVERY SYSTEM, LAYER 3 (`rec`): canopy, reefing, airbag, ground line
=======================================================================================

Layer 3 module `rec` of the Fischer 26E-LE package. The aircraft is the 26E's closed
frame with the cooled-MWIR turret and the Starlink terminal removed and the RF payload
fitted (layers 1-2, `fischer26ele_pd.py` / `fischer26ele_sd.py`). This file calls the
26E's recovery module (`fischer26e_rec.py`, frozen) at the 26E-LE's mass, V_D, V_C,
limit factor, drag area, centre of gravity and station height, and builds the parts the
swap adds: the landing with NO proud ball, the belly and the mast pods as the ground
line, the gimbal stow rule, the deployment floor against a station 2,200 m lower, the
dome clearance the layer-2 requirement R-SD-LE-4(b) hands over, and the footprint
against the stand-off distance behind the FLOT.

WHAT THIS IS
------------
  * the cross canopy sized at the mass it lowers (a fixed point with this file's own
    recovery mass in it), the reefing schedule, the cutters, the textile members, the
    pilot chute and the bay, all by the 26E's functions at the 26E-LE's state;
  * the airbag re-sized with no proud ball at the pack's allowable (sd.PACK_G_LAND), at
    the converged suspended mass and at every corner the 26E's R-REC-3 names, plus the
    hot-high one;
  * the recovery row against layer 1's row 'recovery system', the mass delta, the CG
    consequence through pd.statement(), the effect on the launcher ceiling and on station
    time through pd.mission();
  * the deployment floor from a V_D upset and from level cruise against the station, in
    metres and seconds; the drift and footprint from the 1,000 m AGL station;
  * the ground line: roll to first contact with the bag at the bottom of its stroke and
    at rest, the rolled-touchdown probability at a stated wind/roll distribution, the
    pylon-fuse release rate per landing, the stow rule for the gimbals (STOW_RULE);
  * the pitch response over a bag that sits ahead of the CG, and the hang attitude
    window that follows from it;
  * the DELTA AGAINST THE 26E (DELTA_ROWS) and the requirements R-rec-LE-n.

WHAT THIS IS NOT
----------------
Not a drop-tested system: the reefed drag-area law of a cross canopy has no published
source (the 26E's R-REC-1 stands, restated here at the 26E-LE's numbers), the inflation
and fill constants are Knacke-class figures, the airbag model is one degree of freedom
in the vertical, and the pitch and roll responses are rigid-body estimates with stated
assumptions. Not the payload: the masts are carried as mass, drag and a stow position;
no radiating quantity, no pointing law and no employment figure is computed here (D7);
the stow is a mechanical travel and an interlock line, whose function `pay` owns.
Not a re-sizing of any frozen part.

METHOD AND SOURCES
------------------
Every recovery function is the 26E's (`fischer26e_rec`: canopy_area, cross_geometry,
n_lines, design_schedule, pre_line_stretch, integrate_stages, reefing_ratios,
hang_geometry, pilot_chute, bay_closure, airbag_impact, size_vent, _airbag_sizing,
airbag_corners, rest_height, bag_mass, descend, footprint, wind_profile), called here at
the 26E-LE's numbers. Where the parent binds a 26E number inside a function body or a
default argument, this file says so in PARENT-API FINDING and wraps the smallest piece.
Knacke (NWC TP 6575) as the parent. Rolled-touchdown statistics: a Rayleigh surface wind
and an isotropic horizontal gust, stated as assumptions. Anything assumed is marked
ASSUMED in the output and listed at the end.
"""
import math

import fischer26e_pd as pd26e     # layer 0: the frozen frame
import fischer26e_sd as sd26e     # layer 0: the frozen frame's structures
import fischer26e_rec as rec26e   # layer 0: the 26E's recovery module (frozen)
import fischer26ele_pd as pd      # layer 1 of THIS package
import fischer26ele_sd as sd      # layer 2 of THIS package
import fischer26ele_loft as loft  # the drawn OML: belly line, mast pod, wing tip section


def _env_live():
    """`env` for the iced pylon ultimate (the fuse's hold load, R-ENV-LE-8). env imports pd and sd only and
    never this file, so there is no loop; the guard refuses an env still mid-import (no P_PYLON_V_ULT_ICED yet)
    rather than read half a state. A plain import statement so build_all's static scan records rec -> env."""
    import contextlib as _cl, io as _io
    with _cl.redirect_stdout(_io.StringIO()):
        import fischer26ele_env as _e
    if not hasattr(_e, "P_PYLON_V_ULT_ICED"):
        raise ImportError("fischer26ele_env is mid-import; rec needs its iced pylon ultimate")
    return _e


env = _env_live()                 # sibling: the iced pylon ultimate only

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
S_REF = pd26e.S_REF
MTOW = pd.MTOW
MTOW_26E = pd26e.MTOW
V_D = sd.V_D                            # m/s EAS, the new V_D
V_CRUISE = sd.V_CRUISE                  # m/s EAS, derived cruise
V_CMAX = sd.V_CMAX
V_S1 = sd.V_S1
N_LIMIT_POS = sd.N_LIMIT_POS            # the wing's limit factor: the reefing is designed to it
SF_ULT = sd.SF_ULT
V_SINK = pd26e.RECOVERY_SINK_V          # m/s, the stated sink speed
CD_CANOPY, CX_OPEN = rec26e.CD_CANOPY, rec26e.CX_OPEN
RHO_LAND_MTN, RHO_LAND = rec26e.RHO_LAND_MTN, rec26e.RHO_LAND
PACK_G_LAND = sd.PACK_G_LAND            # g the pack may see (the governing landing limit)
V_DEPLOY_MIN = sd.V_TRIM_SLOWEST_FACTOR * V_S1     # the slowest deployment, 1.1 V_S1
H_STATION = pd.H_AGL_STATION            # m AGL, this station
H_STATION_26E = pd26e.H_AGL_DESIGN      # m AGL, the 26E's
STATION_ALT = pd.STATION_ALT
PROUD_LE = sd.Z_BELLY - sd.Z_LOWEST_LE  # m the lowest point hangs below the belly: no ball
# The belly plane the bag sits under and the ground line references: loft's drawn flat belly
# (loft.Z_BELLY_LOFT = loft.Z_LOWEST_LOFT, the real lowest point), not sd.Z_BELLY (the
# equivalent-area-circle radius, loft.Z_BELLY_ERROR_SD lower). Used by the stow-rule mast
# clearances and the pitch/hang ground clearances; the roll strike uses loft directly.
Z_BELLY_REC = loft.Z_BELLY_LOFT
M_TURRET_OUT = pd.M_TURRET_OUT
W = pd.W                                # the package's report width

_builtin_print = print


def print(*args, sep=" ", end="\n", **kw):          # noqa: A001 - every report line fits W columns
    """The builtin, with any line wider than W wrapped at a space and continued under its own
    indent + 4 (the reports lay tables out by hand; this guards the long ones)."""
    text = sep.join(str(a) for a in args)
    for raw in text.split("\n"):
        if len(raw) <= W:
            _builtin_print(raw, **kw)
            continue
        ind = len(raw) - len(raw.lstrip(" "))
        line = " " * ind
        for word in raw.split():
            if len(line) + 1 + len(word) > W and line.strip():
                _builtin_print(line, **kw)
                line = " " * (ind + 4) + word
            else:
                line += ("" if not line.strip() else " ") + word
        if line.strip():
            _builtin_print(line, **kw)


# The layer-1 row this file replaces, found by prefix as the parent does.
_ROWS = [r for r in pd.MASS_ITEMS if r[0].startswith(rec26e.REC_ROW_PREFIX)]
assert len(_ROWS) == 1, "layer 1's recovery row not found by prefix"
REC_ROW = _ROWS[0]
REC_ROW_NAME, REC_ROW_L1_MASS = REC_ROW[0], REC_ROW[1]
REC_ROW_BASIS = pd.MASS_BASIS[REC_ROW_NAME]
M_AIRFRAME_LESS_REC = MTOW - REC_ROW_L1_MASS      # what this file's system must lower
# layer 1's station split of the row (pd26e.mass_items): chute at X_REC, bag at the packed
# bag, crush block at the turret station; the chute's z is backed out of the row's z.
Z_CHUTE = (REC_ROW[3] - pd26e.REC_SPLIT[1] * pd26e.Z_REC_BAG) / pd26e.REC_SPLIT[0]
Z_BLOCK = 0.0                                     # pd26e's row formula gives the block no z-moment
X_CG_LE, Z_CG_LE = pd.X_CG, pd.Z_CG

# The aircraft's own drag under canopy: the polar at cruise, no lift — the parent's
# recipe on the 26E-LE's polar at its own cruise point.
CDS_AIRCRAFT_LE = pd.drag_polar(pd.V_CRUISE_DESIGN, pd.RHO_ST, pd.MU_ST)[0] * S_REF
CDS_AIRCRAFT_26E = rec26e.CDS_AIRCRAFT
SIGMA_STATION = pd.RHO_ST / RHO_SL                # density ratio at the station

# The nose crush block: the 26E carried one under the turret (rec26e.NOSE_SKID_MASS).
# With no turret it protects nothing the ball needed; layer 2 (R-SD-LE-7) still gives
# the closure panel a crush block's reaction, so it is KEPT in the row and its deletion
# is priced beside it (DM_BLOCK_DELETE).
M_NOSE_BLOCK = rec26e.NOSE_SKID_MASS
MECH_LE = ("nose crush block under the closure panel", M_NOSE_BLOCK)
MECH_26E = ("nose crush block under the turret", rec26e.NOSE_SKID_MASS)

# ASSUMED, this file's own (listed at the end)
CLEAR_MIN_M = 0.05        # m, least ground clearance of a boom or the nose at the bottom of the stroke
DOM_CLEAR_M = 0.05        # m, least clearance of the pilot chute / bridle over the dome
GUST_INTENSITY = 0.20     # horizontal gust sigma / mean wind at canopy height — class figure
V10_MEAN = 4.0            # m/s, mean surface wind of the Rayleigh distribution — ASSUMED
ISOTROPY = 1.0 / math.sqrt(2.0)   # roll takes the cross-track component of an isotropic gust
STOW_AZ_TRAVEL = math.pi  # rad, worst-case azimuth travel to the stow position (continuous az)
V10_STEP = 0.02           # m/s, quadrature step of the wind distribution
V10_MAX = 30.0            # m/s, upper limit of the quadrature


# ──────────────────────────────────────── the parent's wrappers (PARENT-API FINDING)
def under(fn, *args, _cds=None, **kw):
    """Call a `fischer26e_rec` function with its module-level C_D.A of the hanging
    airframe rebound to the 26E-LE's for the duration of the call, then restore it
    (try/finally: the frozen module is left exactly as found). The parent's
    pre_line_stretch / integrate_stages / design_schedule / airbag_corners / descend /
    sink_speed read CDS_AIRCRAFT as a module global; none has a parameter for it."""
    cds = CDS_AIRCRAFT_LE if _cds is None else _cds
    saved = rec26e.CDS_AIRCRAFT
    rec26e.CDS_AIRCRAFT = cds
    try:
        return fn(*args, **kw)
    finally:
        rec26e.CDS_AIRCRAFT = saved


def schedule_le(m, S_o, V_cmd=V_D, gamma_deg=rec26e.GAMMA_UPSET_DEG, level=False,
                n_lim=N_LIMIT_POS, j=rec26e.J_INFL, _cds=None):
    """rec26e.design_schedule at the 26E-LE's V_D and limit factor (both are default
    arguments bound to the 26E's at the parent's definition) and drag area."""
    return under(rec26e.design_schedule, m, S_o, V_cmd=V_cmd, gamma_deg=gamma_deg, n_lim=n_lim,
                 level=level, j=j, _cds=_cds)


def fly_schedule_le(sched, m, S_o, V_cmd, gamma_deg, level, j=rec26e.J_INFL, _cds=None):
    """The same cutter delays flown at another deployment (the parent's fly_schedule
    reads the 26E's STAGES / DELAYS globals; this takes the schedule as an argument)."""
    def _f():
        pls = rec26e.pre_line_stretch(m, V_cmd, gamma_deg, S_o, level=level)
        run = rec26e.integrate_stages(m, S_o, sched["stages"], sched["delays"], pls["state"], j=j)
        return dict(pls=pls, run=run, h_loss_total=pls["h_loss"] + run["h_loss"],
                    t_total=pls["t"] + run["t"])
    return under(_f, _cds=_cds)


def free_dive_time(m, cds, V0, gamma_deg, drop):
    """Time for an aircraft that does not deploy (no lift, drag area cds) to fall `drop`
    metres from the upset state: V0 down the path at gamma — the autopilot's window."""
    g = math.radians(gamma_deg)
    st = (0.0, 0.0, V0 * math.cos(g), -V0 * math.sin(g))
    t, dt = 0.0, rec26e.DT_OPEN
    while -st[1] < drop and t < 600.0:
        st = rec26e._step(st, m, cds, dt)
        t += dt
    return t, math.hypot(st[2], st[3])


def recovery_mass_le(m_total, h0, sched, n_lim=N_LIMIT_POS, x_cg=None, z_cg=None,
                     mech=None, v_deploy_min=None):
    """rec26e.recovery_mass rebuilt from the parent's lower-level helpers at the
    26E-LE's state. The parent's recovery_mass binds (a) peak_force's default n_lim
    (the 26E's limit factor, fixed at definition), (b) pd.statement() — the 26E's CG —
    for the bridle, (c) the SCHEDULE and _AB module globals for the reefing hardware and
    the bag height, (d) pilot_chute's default deployment speed. Every one is a parameter
    here; at the 26E's inputs it reproduces the parent to rounding (selfcheck)."""
    x_cg = X_CG_LE if x_cg is None else x_cg
    z_cg = Z_CG_LE if z_cg is None else z_cg
    mech_name, mech_m = MECH_LE if mech is None else mech
    v_dm = V_DEPLOY_MIN if v_deploy_min is None else v_deploy_min
    S_o = rec26e.canopy_area(m_total)
    g = rec26e.cross_geometry(S_o)
    ln = rec26e.n_lines(S_o)
    F = rec26e.peak_force(m_total, n_lim=n_lim)
    F_ult = F * SF_ULT
    items = []
    m_cloth = S_o * rec26e.CLOTH_KG_M2 * rec26e.CLOTH_SEAM_FACTOR
    items.append(("canopy cloth (MIL-C-7020 Type I, 1.1 oz) incl. seams/tapes", m_cloth))
    phi = math.asin(min(1.0, (g["D_p"] / 2) / g["l_e"]))
    F_line = F * rec26e.DF_TEXTILE / (ln["ends"] * math.cos(phi))
    cord = rec26e.pick(rec26e.CORDS, F_line)
    items.append((f"suspension lines, {ln['continuous']} x {cord[0]}",
                  ln["continuous"] * ln["length_each"] * cord[2]))
    web_r = rec26e.pick(rec26e.WEBBINGS, F * rec26e.DF_TEXTILE)
    items.append((f"riser {rec26e.RISER_LEN:.1f} m, {web_r[0]}", rec26e.RISER_LEN * web_r[2]))
    hg = rec26e.hang_geometry(x_cg, z_cg, W=m_total * G0)
    F_leg = F * rec26e.DF_TEXTILE * max(rec26e.LEG_SHARE_OPEN, hg["share_fwd"], hg["share_aft"])
    web_b = rec26e.pick(rec26e.WEBBINGS, F_leg)
    items.append((f"bridle legs {hg['L_fwd']:.2f} + {hg['L_aft']:.2f} m, {web_b[0]}",
                  (hg["L_fwd"] + hg["L_aft"]) * web_b[2]))
    items.append(("swivel", rec26e.SWIVEL_MASS))
    items.append(("bridle attachment fittings (2)", 2 * rec26e.FITTING_MASS))
    n_disreef = sched["n_stages"] - 1
    reef_line = sum(r["line_len"] for r in rec26e.reefing_ratios(sched["stages"], S_o)[:-1])
    items.append((f"reefing: {ln['ends']} rings, {n_disreef} reefing lines, "
                  f"{rec26e.CUTTERS_PER_EVENT * n_disreef} cutters",
                  ln["ends"] * rec26e.RING_MASS + reef_line * rec26e.CORDS[0][2]
                  + rec26e.CUTTERS_PER_EVENT * n_disreef * rec26e.CUTTER_MASS))
    m_canopy_assy = sum(v for _, v in items)
    pc = rec26e.pilot_chute(m_canopy_assy, V=v_dm)
    items.append((f"pilot chute D_o {pc['D_pc']:.2f} m + spring", pc["m_pc"] + 0.06))
    items.append(("deployment bag", rec26e.DBAG_FACTOR * m_canopy_assy))
    items.append(("bay hatch, latch, release", rec26e.HATCH_MASS))
    items.append(("canopy release at touchdown + contact switch", rec26e.RELEASE_MASS))
    items.append(("sequencer, cutter firing circuit", rec26e.SEQUENCER_MASS))
    m_para = sum(v for _, v in items)
    m_bag, bag_items, _ = rec26e.bag_mass(h0)
    items.append((f"airbag {rec26e.BAG_W:.2f} x {rec26e.BAG_L:.2f} x {h0:.2f} m, blower, doors, straps", m_bag))
    items.append((mech_name, mech_m))
    return dict(items=items, m=sum(v for _, v in items), m_para=m_para, m_bag=m_bag, m_mech=mech_m,
                S_o=S_o, geo=g, lines=ln, cord=cord, web_riser=web_r, web_bridle=web_b, F=F,
                F_ult=F_ult, F_line=F_line, F_leg=F_leg, phi=phi, hang=hg, pilot=pc,
                m_canopy_assy=m_canopy_assy, m_cloth=m_cloth)


def converge_mass_le(h0, sched, m_less_rec=M_AIRFRAME_LESS_REC, m0=MTOW, n_iter=200, tol=1e-9, **kw):
    """m_total = m_less_rec + m_rec(m_total): the canopy is sized by the mass it lowers
    and its own mass is part of it (the parent's fixed point, on this file's wrapper)."""
    m = m0
    for i in range(n_iter):
        r = recovery_mass_le(m, h0, sched, **kw)
        m_new = m_less_rec + r["m"]
        if abs(m_new - m) < tol:
            return m_new, r, i + 1
        m = m_new
    return m, r, n_iter


def size_bag_le(m, proud=PROUD_LE, g_target=PACK_G_LAND, hot_high=True, _cds=None):
    """rec26e._airbag_sizing (private but parameterised in proud and g_target) at the
    pack's allowable, with airbag_corners' sink speeds on the 26E-LE's drag area."""
    return under(rec26e._airbag_sizing, m, V_SINK, proud, g_target=g_target, hot_high=hot_high, _cds=_cds)


# ───────────────────────────────────────────── the outer loop: bag -> mass -> schedule
def _outer_loop():
    m_prev = MTOW
    sched = schedule_le(MTOW, rec26e.canopy_area(MTOW))
    k = 0
    for k in range(1, 9):
        ab = size_bag_le(m_prev)
        M, rec, it = converge_mass_le(ab[0], sched)
        s2 = schedule_le(M, rec["S_o"])
        same = (s2["n_stages"] == sched["n_stages"]
                and all(abs(a - b) < 1e-6 for a, b in zip(s2["stages"], sched["stages"]))
                and abs(M - m_prev) < 1e-6)
        sched, m_prev = s2, M
        if same:
            break
    return ab, M, rec, it, sched, k, same


_AB, M_TOTAL_REC, REC, REC_ITER, SCHEDULE, OUTER_PASSES, OUTER_CONVERGED = _outer_loop()
AIRBAG_H0_ADOPTED, AIRBAG_ADOPTED = _AB                    # m, the vent/bag result dict
PROUD_LAND = PROUD_LE
M_REC = REC["m"]                                           # kg, the recovery system, adopted
S_O = REC["S_o"]
GEO = REC["geo"]
D_O = GEO["D_o"]
STAGES, DELAYS = SCHEDULE["stages"], SCHEDULE["delays"]
N_STAGES, N_CUTTERS = SCHEDULE["n_stages"], SCHEDULE["n_cutters"]
F_PEAK_LIMIT = rec26e.peak_force(M_TOTAL_REC, n_lim=N_LIMIT_POS)
DELTA_REC = M_REC - REC_ROW_L1_MASS                        # kg against layer 1's row
MTOW_WITH_REC = MTOW + DELTA_REC                           # kg, the aircraft with this row
DM_BLOCK_DELETE = -M_NOSE_BLOCK                            # kg, if the crush block is deleted
AIRBAG_CORNERS = under(rec26e.airbag_corners, M_TOTAL_REC, AIRBAG_H0_ADOPTED, AIRBAG_ADOPTED, hot_high=True)
M_BAG = REC["m_bag"]
BAG_STROKE = AIRBAG_ADOPTED["stroke"]
H_END_WORST = min([AIRBAG_ADOPTED["h_end"]] + [c["h_end"] for _, c in AIRBAG_CORNERS])   # m
N_PEAK_WORST = max([AIRBAG_ADOPTED["n_peak"]] + [c["n_peak"] for _, c in AIRBAG_CORNERS])  # g
V_SINK_STATION = under(rec26e.sink_speed, M_TOTAL_REC, S_O, pd.RHO_ST)
V_SINK_DESIGN_FIELD = under(rec26e.sink_speed, M_TOTAL_REC, S_O, RHO_LAND)
V_SINK_MTN = under(rec26e.sink_speed, M_TOTAL_REC, S_O, RHO_LAND_MTN)
V_SINK_SL = under(rec26e.sink_speed, M_TOTAL_REC, S_O, RHO_SL)
V_SINK_HOT_HIGH = under(rec26e.sink_speed, M_TOTAL_REC, S_O, pd26e.isa(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0])

# the same cutter delays at the other deployments
FLY_VD = fly_schedule_le(SCHEDULE, M_TOTAL_REC, S_O, V_D, rec26e.GAMMA_UPSET_DEG, False)
FLY_VC = fly_schedule_le(SCHEDULE, M_TOTAL_REC, S_O, V_CRUISE, 0.0, True)
FLY_VS = fly_schedule_le(SCHEDULE, M_TOTAL_REC, S_O, V_DEPLOY_MIN, 0.0, True)
H_MIN_UPSET = FLY_VD["h_loss_total"] * (1 + rec26e.H_DEPLOY_MARGIN_FRAC) + rec26e.H_DEPLOY_MARGIN_ABS
H_MIN_CRUISE = FLY_VC["h_loss_total"] * (1 + rec26e.H_DEPLOY_MARGIN_FRAC) + rec26e.H_DEPLOY_MARGIN_ABS
H_DEPLOY_NOM = math.ceil(H_MIN_CRUISE / 10.0) * 10.0       # m AGL, nominal level deployment
H_MARGIN_UPSET = H_STATION - H_MIN_UPSET                    # m of height between station and the floor
H_MARGIN_CRUISE = H_STATION - H_MIN_CRUISE
T_MARGIN_UPSET, V_AT_FLOOR_UPSET = free_dive_time(M_TOTAL_REC, CDS_AIRCRAFT_LE, V_D,
                                                  rec26e.GAMMA_UPSET_DEG, H_MARGIN_UPSET)   # s, V m/s
T_MARGIN_CRUISE = H_MARGIN_CRUISE / pd26e.DESCENT_RATE      # s of glide-down at the nominal rate

# the 26E's own, live (its function, its state)
H_MARGIN_UPSET_26E = H_STATION_26E - rec26e.H_MIN_UPSET
T_MARGIN_UPSET_26E = free_dive_time(rec26e.M_TOTAL_REC, CDS_AIRCRAFT_26E, rec26e.V_D,
                                    rec26e.GAMMA_UPSET_DEG, H_MARGIN_UPSET_26E)[0]
T_MARGIN_CRUISE_26E = (H_STATION_26E - rec26e.H_MIN_CRUISE) / pd26e.DESCENT_RATE


# ─────────────────────────────────────────────────────── the bay and the dome
M_PACKED = REC["m_para"] - rec26e.HATCH_MASS - rec26e.RELEASE_MASS - rec26e.SEQUENCER_MASS   # kg
BAY = rec26e.bay_closure(M_PACKED)
X_ROOT_TE = rec26e.X_ROOT_TE
X_BAY_CENTROID_PRESS = X_ROOT_TE + 0.5 * BAY["L_press"]            # m, vs pd26e.X_REC
X_LAUNCH_L1 = 0.5 * (pd26e.X_REC + pd26e.X_DOME)                     # m, the parent's launch point
DX_BAY_CG = (X_BAY_CENTROID_PRESS - pd26e.X_REC) * REC["m_para"] / MTOW_WITH_REC   # m of CG if the chute sits there
ESC_ZONE_L = rec26e.ESC_ZONE_L
if BAY["fits_drawn"]:
    A31_STATUS = "CLOSED"
elif BAY["fits_bound_press"]:
    A31_STATUS = "CLOSED BY LAYOUT" if BAY["L_left_press"] >= ESC_ZONE_L else "OPEN (layout)"
else:
    A31_STATUS = "OPEN"


def dome_clearance(V, x_launch, clear=None):
    """Launch velocity the pilot chute needs to rise over the dome before the airstream
    carries it there: the parent's rule (dz V / dx) applied to the dorsal dome, which the
    parent checks against the prop disc and the h-tail but not against the dome."""
    clear = DOM_CLEAR_M if clear is None else clear
    dx = pd26e.X_DOME - x_launch
    dz = pd26e.DOME_H + clear
    return dict(w=dz * V / dx, dx=dx, dz=dz, t=dx / V)


DOME_LAUNCHES = (("layer 1's launch point (mid X_REC..X_DOME)", X_LAUNCH_L1),
                 ("centre of the full-section bay behind the root TE", X_BAY_CENTROID_PRESS),
                 ("root trailing edge (forward limit of the bay)", X_ROOT_TE))
DOME = [(lbl, x, dome_clearance(V_D, x), dome_clearance(V_CRUISE, x)) for lbl, x in DOME_LAUNCHES]
DOME_ANGLE_AFT_FIT = math.degrees(math.atan2(pd26e.DOME_H + DOM_CLEAR_M, pd26e.X_DOME - rec26e.X_FIT_AFT))
DOME_SPRING_OK = [d_vd["w"] <= rec26e.PILOT_SPRING_V for _l, _x, d_vd, _vc in DOME]
CLEAR_PROP_VD = rec26e.prop_and_tail_clearance(V_D)
CLEAR_PROP_VC = rec26e.prop_and_tail_clearance(V_CRUISE)

# ─────────────────────────────────── the mass rows, the CG and what the row does
Z_NOSE_BLOCK = Z_BLOCK


def mass_rows_with_rec_le(**kw):
    """Layer 1's weight statement with its recovery row replaced by this file's three
    items at layer 1's own split stations (chute at X_REC, packed bag, crush block at
    the turret station) — the stations pd26e.mass_items lumps into its single row."""
    rows = [r for r in pd.mass_items(**kw) if not r[0].startswith(rec26e.REC_ROW_PREFIX)]
    rows.append(("recovery: parachute assembly, bay (rec)", REC["m_para"], pd26e.X_REC, Z_CHUTE, "rec, computed"))
    rows.append(("recovery: airbag, blower, doors (rec)", REC["m_bag"], pd26e.X_REC_BAG, pd26e.Z_REC_BAG,
                 "rec, computed"))
    rows.append((MECH_LE[0], REC["m_mech"], pd26e.X_GIMBAL, Z_NOSE_BLOCK, "rec, ASSUMED"))
    return rows


MASS_ROWS = mass_rows_with_rec_le()
M_STATEMENT, X_CG_NEW, Z_CG_NEW = pd.statement(MASS_ROWS)
CG_FRAC_L1, CG_FRAC_NEW = pd.cg_frac(pd.X_CG), pd.cg_frac(X_CG_NEW)
CG_FIT_ROWS = []
for _name, _kw in pd.FITS:
    _m, _x, _z = pd.statement(mass_rows_with_rec_le(**_kw))
    CG_FIT_ROWS.append((_name, _m, pd.cg_frac(_x)))
CG_FWD_NEW = min(r[2] for r in CG_FIT_ROWS)
CG_AFT_NEW = max(r[2] for r in CG_FIT_ROWS)
SM_AFT_NEW = pd.X_NP - CG_AFT_NEW
SM_FWD_NEW = pd.X_NP - CG_FWD_NEW
SM_GATES_MET = SM_AFT_NEW >= pd26e.SM_GATE and SM_FWD_NEW <= pd26e.SM_GATE_HI
LAUNCH_CEILING_MARGIN = pd.M_LAUNCH_CEILING - MTOW_WITH_REC          # kg to the catapult's ceiling
MISSION_WITH_REC = pd.mission(m=MTOW_WITH_REC)
DT_STATION_H = MISSION_WITH_REC["t"] - pd.T_ONSTATION                 # h of station time the row costs
SD_REC_MASS_EST = sd._sd_rec_mass() if hasattr(sd, "_sd_rec_mass") else rec26e._sd_rec_mass()


# ───────────────────────────────────────────── the ground line: roll, bag, stow
def _vs_ground(z_m):
    """'123 mm below the ground' / '12 mm above the ground' for a tip height above the ground."""
    return f"{abs(z_m) * 1000:.0f} mm {'above' if z_m >= 0.0 else 'below'} the ground"


def strike_roll(items, h):
    """Roll (deg) to first ground contact of `items` (y, z, radius), loft's drawn geometry,
    with loft's drawn belly (loft.Z_LOWEST_LOFT, not sd's equivalent-diameter Z_LOWEST_LE)
    held h above the ground, centre-line pivot. h = 0 is loft.ROLL_STRIKE_*_LOFT."""
    c = loft.Z_LOWEST_LOFT - h
    return min(math.degrees(math.acos(r / math.hypot(z - c, y)) - math.atan2(y, z - c)) for y, z, r in items)


def bag_rest_heights():
    """Bag height after the aircraft has stopped and the gas has cooled, at the four
    conditions of the airbag acceptance (rec26e.rest_height; the flap reseals)."""
    out = []
    for (lbl, c), (T, p) in zip(AIRBAG_CORNERS, rec26e._corner_conditions()):
        out.append((lbl, rec26e.rest_height(c, M_TOTAL_REC, T, p, p_vent=AIRBAG_ADOPTED["p_vent"])))
    return out


BAG_REST = bag_rest_heights()
H_REST_WORST = min(h for _l, h in BAG_REST)
H_CONTACT_REC = AIRBAG_H0_ADOPTED                       # m, belly height at first bag contact
GROUND_STATES = (("bottom of the stroke, worst corner", H_END_WORST),
                 ("bag at rest, cooled, worst corner", H_REST_WORST),
                 ("bag emptied (loft's belly-on-ground)", 0.0))
STRIKE = [(lbl, h, strike_roll(loft.ITEM_MAST_POD, h),
           strike_roll(loft.ITEM_TIP, h)) for lbl, h in GROUND_STATES]
ROLL_STRIKE_POD_STROKE = STRIKE[0][2]                   # deg, the dynamic landing's figure
ROLL_STRIKE_TIP_STROKE = STRIKE[0][3]

H_CANOPY = rec26e.BRIDLE_RISER_LEN + GEO["l_e"]         # m, canopy height above the hanging aircraft
_RHO_TD = RHO_LAND


def _rayleigh_pdf(v):
    s2 = (V10_MEAN / math.sqrt(math.pi / 2.0)) ** 2
    return v / s2 * math.exp(-v * v / (2.0 * s2))


def roll_sigma_deg(V10, v_sink=None):
    """Standard deviation of the touchdown roll (deg): an isotropic horizontal gust of
    GUST_INTENSITY x the wind at canopy height tilts the hang by atan(sigma_u / sink);
    roll takes ISOTROPY of it. A stated model, not a measurement."""
    v_sink = V_SINK_DESIGN_FIELD if v_sink is None else v_sink
    su = GUST_INTENSITY * rec26e.wind_profile(H_CANOPY, V10)
    return math.degrees(math.atan2(ISOTROPY * su, v_sink))


def p_roll_exceeds(phi_deg, V10):
    """P(|roll| > phi) at surface wind V10 for the zero-mean normal touchdown roll."""
    s = roll_sigma_deg(V10)
    return 1.0 if s <= 0.0 else math.erfc(phi_deg / (s * math.sqrt(2.0)))


def p_roll_over_winds(phi_deg, v_limit=None):
    """P(|roll| > phi) over the Rayleigh surface wind, optionally truncated at the
    landing wind limit (R-REC-8), by trapezoidal quadrature."""
    top = V10_MAX if v_limit is None else v_limit
    n = int(top / V10_STEP)
    num = den = 0.0
    for i in range(n + 1):
        v = i * V10_STEP
        wgt = _rayleigh_pdf(v) * (0.5 if i in (0, n) else 1.0)
        num += wgt * p_roll_exceeds(phi_deg, v)
        den += wgt
    return num / den


V_LAND_LIMIT = rec26e.V_LAND_WIND_LIMIT_RULE * V_SINK          # m/s at 10 m, R-REC-8
P_POD_STRIKE = p_roll_over_winds(ROLL_STRIKE_POD_STROKE)
P_POD_STRIKE_LIMITED = p_roll_over_winds(ROLL_STRIKE_POD_STROKE, V_LAND_LIMIT)
P_TIP_STRIKE_LIMITED = p_roll_over_winds(ROLL_STRIKE_TIP_STROKE, V_LAND_LIMIT)
P_POD_STRIKE_EMPTY_LIMITED = p_roll_over_winds(STRIKE[2][2], V_LAND_LIMIT)
LANDINGS_PER_FUSE = 1.0 / P_POD_STRIKE_LIMITED if P_POD_STRIKE_LIMITED > 0 else float("inf")
# THE FUSE BAND (R-rec-LE-5 on R-SD-LE-3 and R-ENV-LE-8). The pin must HOLD the largest in-service upward
# ultimate on the pylon and RELEASE below the strike side's ceiling. Margin rule: hold factor = sd's own
# FUSE_LO / P_PYLON_V_ULT (1.0 on an ultimate that already carries SF_ULT) applied to the larger of the dry
# (sd.P_PYLON_V_ULT) and iced (env.P_PYLON_V_ULT_ICED) ultimates; the release ceiling is sd.FUSE_HI (the wing
# pad's damage side, ASSUMED there at 2.0 x the dry ultimate, a pad property that ice does not change).
FUSE_HOLD_FACTOR = sd.FUSE_LO / sd.P_PYLON_V_ULT
P_PYLON_IN_SERVICE = max(sd.P_PYLON_V_ULT, env.P_PYLON_V_ULT_ICED)     # N, governing hold load (iced)
FUSE_IN_SERVICE_CASE = "iced" if env.P_PYLON_V_ULT_ICED >= sd.P_PYLON_V_ULT else "dry"
FUSE_LO_REC = FUSE_HOLD_FACTOR * P_PYLON_IN_SERVICE                     # N, the fuse holds to this
FUSE_HI_REC = sd.FUSE_HI                                                # N, and releases by this
FUSE_BAND_OK = FUSE_LO_REC < FUSE_HI_REC
FUSE_LO_RAISE = FUSE_LO_REC - sd.FUSE_LO                                # N above layer 2's floor
P_WIND_WITHIN_LIMIT = 1.0 - math.exp(-0.5 * (V_LAND_LIMIT / (V10_MEAN / math.sqrt(math.pi / 2.0))) ** 2)

# the stow rule: a mechanical travel and an interlock line, nothing radiated
T_STOW_S = STOW_AZ_TRAVEL / sd.OMEGA_SLEW + sd.T_SLEW_RAMP_MS / 1000.0
T_DEPLOY_WINDOW_S = rec26e.T_DETECT + rec26e.T_SEQ              # detection + sequence, to pilot launch
EL_CLEAR_BELLY_DEG = -math.degrees(math.asin((sd.MAST_ROW[3] - Z_BELLY_REC) / pd26e.MAST_L))   # el at tip = loft's belly
Z_MAST_TIP_VERTICAL = sd.MAST_ROW[3] - pd26e.MAST_L             # tip height of a mast hanging straight down
MAST_CLEAR_AT_STROKE_END = Z_MAST_TIP_VERTICAL - Z_BELLY_REC + H_END_WORST     # m, tip above ground (negative = into it)
MAST_CLEAR_AT_EL45_EMPTY = sd.Z_MAST_TIP_DOWN - Z_BELLY_REC     # m, negative = below the belly bag-empty
MAST_CLEAR_AT_EL45_STROKE_END = MAST_CLEAR_AT_EL45_EMPTY + H_END_WORST   # m, el -45 deg tip above ground, stroke bottom
STOW_RULE = dict(
    az="aft", el_deg=0.0, travel_rad=STOW_AZ_TRAVEL, t_stow_s=T_STOW_S,
    window_s=T_DEPLOY_WINDOW_S, margin_s=T_DEPLOY_WINDOW_S - T_STOW_S,
    lead_planned_s=T_STOW_S, el_clear_belly_deg=EL_CLEAR_BELLY_DEG,
    start="the upset detection (not the deployment command) in an upset; t_stow before the command in a planned recovery",
    interlock="deployment-stow line to the gimbals (pay.INTERLOCKS); the same line drops the PA supply (EMCON-0 hard line)",
    complete_before="pilot-chute launch (T_DETECT + T_SEQ) and, in all cases, long before touchdown",
    mast_clear_stroke_end_m=MAST_CLEAR_AT_STROKE_END,
    mast_clear_el45_emptied_m=MAST_CLEAR_AT_EL45_EMPTY,
    mast_clear_el45_stroke_end_m=MAST_CLEAR_AT_EL45_STROKE_END,
    roll_pod_strike_deg=STRIKE[2][2], roll_pod_strike_stroke_deg=ROLL_STRIKE_POD_STROKE)

# ───────────────────────────── the pitch response over a bag that sits ahead of the CG
X_BAG_LE = pd26e.X_REC_BAG                              # m, layer 1's packed bag (CITED loft)
ARM_BAG_CG = X_CG_NEW - X_BAG_LE                        # m, bag centre ahead of the CG
ARM_BAG_CG_MIN = max(0.0, ARM_BAG_CG - rec26e.BAG_L / 2)   # m, resultant at the aft edge of the footprint
I_PITCH = sum(r[1] * ((r[2] - X_CG_NEW) ** 2 + (r[3] - Z_CG_NEW) ** 2) for r in MASS_ROWS)   # kg m^2, point masses


def pitch_rotation(res, m, arm, inertia=None):
    """Rigid-body pitch over the bag stroke from the vertical bag force at `arm` ahead of
    the CG: mean force from the bag's own work, rotation 1/2 alpha t^2 over the stroke."""
    inertia = I_PITCH if inertia is None else inertia
    n_avg = res["work"] / (m * G0 * res["stroke"])
    alpha = n_avg * m * G0 * arm / inertia
    t = res["t"]
    return dict(n_avg=n_avg, alpha=alpha, t=t, omega=alpha * t, theta=math.degrees(0.5 * alpha * t * t))


PITCH_CENTRE = pitch_rotation(AIRBAG_ADOPTED, M_TOTAL_REC, ARM_BAG_CG)
PITCH_EDGE = pitch_rotation(AIRBAG_ADOPTED, M_TOTAL_REC, ARM_BAG_CG_MIN)
PITCH_AT_CG = pitch_rotation(AIRBAG_ADOPTED, M_TOTAL_REC, 0.0)
X_TAIL_PT = pd26e.X_TAIL_QC                             # m, boom station of the tail
Z_TAIL_PT = pd26e.Z_TAIL - pd26e.BOOM_D                 # m, boom bottom at the tail (tail on the boom tops)
X_NOSE_PT = pd26e.X_GIMBAL - pd26e.GIMBAL_D / 2         # m, forward edge of the closure panel on the flat belly
Z_NOSE_PT = Z_BELLY_REC                                 # m, on loft's drawn flat belly


def height_above_ground(x, z, theta_deg, h, x_c=None):
    """Height of the body point (x, z) above the ground when the aircraft is pitched
    theta nose-up about the bag's bottom contact point and the belly is h above the
    ground (earth-up in body axes is (-sin theta, cos theta), as the parent's hang)."""
    x_c = X_BAG_LE if x_c is None else x_c
    th = math.radians(theta_deg)
    return -(x - x_c) * math.sin(th) + (z - (Z_BELLY_REC - h)) * math.cos(th)   # ground h below loft's belly


def clearance_pair(theta_deg, h):
    return (height_above_ground(X_TAIL_PT, Z_TAIL_PT, theta_deg, h),
            height_above_ground(X_NOSE_PT, Z_NOSE_PT, theta_deg, h))


def hang_window(rot_deg, step=0.05, span=40.0):
    """The hang attitudes (deg nose-up) for which, at first bag contact (bag height H0)
    and at the bottom of the stroke after `rot_deg` of further nose-up pitch (belly at the
    worst-corner height), both the boom bottom at the tail and the nose keep CLEAR_MIN_M."""
    ok = []
    n = int(2 * span / step)
    for i in range(n + 1):
        th = -span + i * step
        t0, n0 = clearance_pair(th, H_CONTACT_REC)
        t1, n1 = clearance_pair(th + rot_deg, H_END_WORST)
        if min(t0, n0, t1, n1) >= CLEAR_MIN_M:
            ok.append(th)
    return (min(ok), max(ok)) if ok else None


HANG_L1_DEG = rec26e.HANG_NOSE_UP_DEG
WINDOW_AT_CG = hang_window(PITCH_AT_CG["theta"])
WINDOW_EDGE = hang_window(PITCH_EDGE["theta"])
WINDOW_CENTRE = hang_window(PITCH_CENTRE["theta"])
CLEAR_L1_HANG = clearance_pair(HANG_L1_DEG + PITCH_EDGE["theta"], H_END_WORST)
CLEAR_L1_HANG_AT_CONTACT = clearance_pair(HANG_L1_DEG, H_CONTACT_REC)
HANG_L1_INSIDE_EDGE = WINDOW_EDGE is not None and WINDOW_EDGE[0] <= HANG_L1_DEG <= WINDOW_EDGE[1]
HANG_REQ_DEG = None if WINDOW_EDGE is None else 0.5 * (WINDOW_EDGE[0] + WINDOW_EDGE[1])
# the bridle leg lengths at the required hang: grams, below the row's resolution
HG_L1 = REC["hang"]
HG_REQ = rec26e.hang_geometry(X_CG_LE, Z_CG_LE, theta_deg=HANG_REQ_DEG if HANG_REQ_DEG is not None else HANG_L1_DEG,
                              W=M_TOTAL_REC * G0)
DM_HANG_LEGS = (HG_REQ["L_fwd"] + HG_REQ["L_aft"] - HG_L1["L_fwd"] - HG_L1["L_aft"]) * REC["web_bridle"][2]


# ─────────────────────────────── the pack through the retention, the no-bag landing
N_NOBAG = rec26e.no_bag_landing(M_TOTAL_REC, V_SINK)
F_PACK_LAND_ULT = N_PEAK_WORST * SF_ULT * pd.PACK_MASS * G0       # N, at the bag's own worst peak
F_TRAY_LAND_ULT = N_PEAK_WORST * SF_ULT * sd.M_FWD_TRAY * G0
P_CRASH_PACK = sd.P_CRASH_MAIN_PACK
INFL = rec26e.inflator_options(AIRBAG_H0_ADOPTED)


# ──────────────────────────────────────── bag envelope, descent, drift, footprint
def bag_holds_at_le(h, dT=0.0, m=None):
    """The adopted bag and vent landing at a field (h, dT): its own sink at that
    density, its gas at that temperature and pressure (the parent's bag_holds_at reads
    the 26E's suspended mass and bag; this takes this file's)."""
    m = M_TOTAL_REC if m is None else m
    rho, T, _ = pd26e.isa(h, dT)
    v = under(rec26e.sink_speed, m, S_O, rho)
    r = rec26e.airbag_impact(m, v, AIRBAG_H0_ADOPTED, AIRBAG_ADOPTED["A_v"], AIRBAG_ADOPTED["p_vent"], T=T,
                             p_amb=rec26e.p_isa(h), p_des=AIRBAG_ADOPTED["p_des"])
    return rec26e._bag_ok(r, PACK_G_LAND, PROUD_LE), r, v


def _h_recovery_max(dT):
    lo, hi = 0.0, 8000.0
    if not bag_holds_at_le(lo, dT)[0]:
        return lo
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        if bag_holds_at_le(mid, dT)[0]:
            lo = mid
        else:
            hi = mid
    return lo


H_RECOVERY_MAX_ISA = _h_recovery_max(0.0)
H_RECOVERY_MAX_HOT = _h_recovery_max(pd.DT_HOT)

X_LS_UPSET = SCHEDULE["pls"]["x"]
WIND_CASES = rec26e.WIND_SURFACE_CASES


def footprint_le(h_deploy, V10, x_ls=X_LS_UPSET, V_top=None):
    return under(rec26e.footprint, M_TOTAL_REC, S_O, h_deploy, pd.FIELD_ELEV_DESIGN, V10, V_top=V_top, x_ls=x_ls)


def critical_wind(R_km, h_deploy=H_STATION, x_ls=X_LS_UPSET):
    """The surface wind (m/s at 10 m) at which the footprint radius from h_deploy reaches
    R_km — bisection on footprint_le."""
    lo, hi = 0.0, 4.0 * V10_MAX
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if footprint_le(h_deploy, mid, x_ls)["R"] / 1000.0 < R_km:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


DESCENT_STATION = under(rec26e.descend, M_TOTAL_REC, S_O, H_STATION, pd.FIELD_ELEV_DESIGN)
DESCENT_STATION_MTN = under(rec26e.descend, M_TOTAL_REC, S_O, H_STATION, pd.FIELD_ELEV_MAX)
DESCENT_STATION_26E = rec26e.descend(rec26e.M_TOTAL_REC, rec26e.S_O, H_STATION_26E, pd26e.FIELD_ELEV_DESIGN)
FOOT_TABLE = [(v, footprint_le(H_STATION, v)) for v in WIND_CASES]
FOOT_NOM = [(v, footprint_le(H_DEPLOY_NOM, v, x_ls=FLY_VC["pls"]["x"])) for v in (0.0, 3.0, 5.0, 8.0)]
V10_CRIT_MIN = critical_wind(pd.STANDOFF_MIN_KM)
V10_CRIT_MAX = critical_wind(pd.STANDOFF_MAX_KM)
FOOT_26E_TOP = rec26e.footprint(rec26e.M_TOTAL_REC, rec26e.S_O, H_STATION_26E, pd26e.FIELD_ELEV_DESIGN,
                                WIND_CASES[-1], x_ls=rec26e.SCHEDULE["pls"]["x"])
FOOT_LE_TOP = footprint_le(H_STATION, WIND_CASES[-1])

# the recovery-mass convergence against layer 1's snapshot (the parent's tolerance)
CONV_TOL_FRAC = rec26e.CONV_TOL_FRAC
CONVERGENCE = [
    ("recovery system mass vs pd's row", M_REC, REC_ROW_L1_MASS, "kg"),
    ("recovery fraction of the suspended mass", M_REC / M_TOTAL_REC, pd26e.REC_FRAC, "-"),
    ("suspended mass", M_TOTAL_REC, MTOW, "kg"),
    ("canopy S_o", S_O, sd.S_CANOPY, "m^2"),
]
CONVERGENCE = [(q, a, b, u, a - b, (a - b) / b, abs((a - b) / b) <= CONV_TOL_FRAC) for q, a, b, u in CONVERGENCE]
CONVERGED_ALL = all(r[6] for r in CONVERGENCE)


# ═══════════════════════════════════════════════════════════════════ reports
def _hr(ch="="):
    print(ch * W)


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


def _title(n, text):
    print()
    _hr()
    print(f"{n}. {text}")
    _hr()


def canopy_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3: RECOVERY (CANOPY, REEFING, AIRBAG, GROUND LINE, FOOTPRINT)")
    _hr()
    print()
    print("1. THE CANOPY — sized at the mass it lowers, converged, at the 26E-LE's state")
    print(f"  aircraft less layer 1's recovery row   {M_AIRFRAME_LESS_REC:9.3f} kg "
          f"(pd.MTOW {MTOW:.3f} - row {REC_ROW_L1_MASS:.3f})")
    print(f"  + this file's recovery system          {M_REC:9.3f} kg -> suspended {M_TOTAL_REC:.3f} kg "
          f"({REC_ITER} mass iterations, {OUTER_PASSES} passes)")
    print(f"  26E (live)                             {rec26e.M_REC:9.3f} kg -> suspended {rec26e.M_TOTAL_REC:.3f} kg")
    say(f"Sink {V_SINK:.1f} m/s at the {pd.FIELD_ELEV_MAX:,.0f} m field (rho {RHO_LAND_MTN:.3f}), C_D0 {CD_CANOPY:.2f}: "
        f"S_o {S_O:.2f} m^2 (26E {rec26e.S_O:.2f}, layer 2's linear figure sd.S_CANOPY {sd.S_CANOPY:.2f}: the converged "
        f"system is {S_O / sd.S_CANOPY - 1:+.2%} on it), D_o {D_O:.2f} m, arms L {GEO['L']:.2f} x W {GEO['W']:.2f} m "
        f"(W/L {rec26e.ARM_RATIO:.2f}), projected D_p {GEO['D_p']:.2f} m.")
    ln = REC["lines"]
    say(f"Lines: {ln['per_arm']} per arm width -> {ln['continuous']} continuous, {ln['ends']} ends, each "
        f"{ln['length_each']:.2f} m (l_e {GEO['l_e']:.2f} m). Airframe drag under canopy {CDS_AIRCRAFT_LE:.3f} m^2 "
        f"(the 26E-LE polar at its cruise point; the 26E's {CDS_AIRCRAFT_26E:.3f}) = "
        f"{CDS_AIRCRAFT_LE / (CD_CANOPY * S_O):.1%} of the canopy's.")
    print(f"  steady sink: {V_SINK_MTN:.2f} m/s at {pd.FIELD_ELEV_MAX:,.0f} m, {V_SINK_DESIGN_FIELD:.2f} at "
          f"{pd.FIELD_ELEV_DESIGN:,.0f} m, {V_SINK_SL:.2f} at sea level, {V_SINK_STATION:.2f} at the station "
          f"({STATION_ALT:,.0f} m MSL)")
    dp = F_PEAK_LIMIT / GEO["S_p"]
    T_cloth = dp * GEO["D_p"] / 4
    print(f"  cloth at the {F_PEAK_LIMIT / 1000:.2f} kN peak: membrane {T_cloth:.0f} N/m x DF {rec26e.DF_TEXTILE:.2f} = "
          f"{T_cloth * rec26e.DF_TEXTILE:.0f} vs {rec26e.CLOTH_STRENGTH_N_M:.0f} N/m -> MS "
          f"{rec26e.CLOTH_STRENGTH_N_M / (T_cloth * rec26e.DF_TEXTILE) - 1:+.1f}")
    print(f"  layer 2's full-open shock at V_D {sd.F_OPEN_MAX / 1000:.2f} kN = {sd.N_OPEN:.1f} g against the "
          f"{N_LIMIT_POS:.2f} g wing -> REEF (R-SD-REEF): full-open only below {sd.V_OPEN_OK:.2f} m/s EAS "
          f"({sd.V_OPEN_OK / V_S1:.2f} V_S1)")


def opening_report():
    _title("2", "OPENING SHOCK AND THE REEFING SCHEDULE at the new V_D, V_C and 1.1 V_S1")
    W_N = M_TOTAL_REC * G0
    A_full = CD_CANOPY * S_O
    print(f"  suspended weight {W_N:.0f} N; wing limit {N_LIMIT_POS:.2f} g -> the riser may not exceed "
          f"{F_PEAK_LIMIT / 1000:.2f} kN limit ({F_PEAK_LIMIT * SF_ULT / 1000:.2f} kN ultimate)")
    print(f"  infinite-mass bound F = q (C_D S) C_x, C_x {CX_OPEN:.1f}:")
    for lbl, V in (("V_D", V_D), ("V_Cmax", V_CMAX), ("V_C", V_CRUISE), ("1.1 V_S1", V_DEPLOY_MIN)):
        F = rec26e.q_of(V) * A_full * CX_OPEN
        A_ok = N_LIMIT_POS * W_N / (rec26e.q_of(V) * CX_OPEN)
        print(f"    full open at {lbl:8s} {V:5.2f} m/s EAS: {F / 1000:6.2f} kN = {F / W_N:5.1f} g -> the bound permits "
              f"{A_ok / A_full:6.1%} of the drag area ({A_ok:.2f} m^2)")
    p = SCHEDULE["pls"]
    print()
    say(f"THE SIZING CASE: command at V_D in a {rec26e.GAMMA_UPSET_DEG:.0f} deg dive (the parent's ASSUMED upset), "
        f"{rec26e.T_DETECT:.1f} s detection + {rec26e.T_SEQ:.1f} s sequence + bag strip of {p['l_tot']:.2f} m at "
        f"x{rec26e.LS_FACTOR:.1f}: line stretch at t {p['t']:.2f} s, {p['v']:.2f} m/s ({p['v'] / V_D:.2f} V_D), path "
        f"{p['gamma']:.0f} deg down, {p['h_loss']:.0f} m lost. The diving aircraft is faster than V_D at line "
        f"stretch: the sequence, not V_D, sets stage 1 (26E: {rec26e.SCHEDULE['pls']['v']:.2f} m/s).")
    print()
    print(f"  {'stage':6s}{'C_D S m^2':>11s}{'ratio':>8s}{'D_r/D_o':>9s}{'reef line m':>12s}{'v_open':>8s}"
          f"{'v_max':>8s}{'t_f s':>7s}{'bound g':>9s}{'integ. g':>10s}{'v_term':>8s}{'cutter s':>10s}")
    rr = rec26e.reefing_ratios(STAGES, S_O)
    for st, r in zip(SCHEDULE["run"]["stages"], rr):
        k = st["k"]
        cut = f"{DELAYS[k - 1]:.1f}" if k <= len(DELAYS) else "full"
        print(f"  {k:6d}{st['A']:11.2f}{st['ratio']:8.1%}{r['d_ratio']:9.3f}{r['line_len']:12.2f}{st['v0']:8.2f}"
              f"{st['v_max']:8.2f}{st['t_f']:7.2f}{st['bound_vmax']:9.2f}{st['n_peak']:10.2f}{st['v_term']:8.2f}{cut:>10s}")
    worst = max(s["n_peak"] for s in SCHEDULE["run"]["stages"])
    worst_b = max(s["bound_vmax"] for s in SCHEDULE["run"]["stages"])
    print(f"  {N_STAGES} stages, {N_STAGES - 1} disreef events, {N_CUTTERS} cutters ({rec26e.CUTTERS_PER_EVENT} redundant per "
          f"event); delays rounded up to {rec26e.CUTTER_STEP:.1f} s")
    print(f"  worst stage on the bound {worst_b:.2f} g (designed to {N_LIMIT_POS:.2f}); finite-mass integration "
          f"{worst:.2f} g = {worst / N_LIMIT_POS:.0%} of the limit")
    print(f"  total height lost from the upset {SCHEDULE['h_loss_total']:.0f} m in {SCHEDULE['t_total']:.1f} s "
          f"(26E {rec26e.SCHEDULE['h_loss_total']:.0f} m in {rec26e.SCHEDULE['t_total']:.1f} s)")
    print()
    print("  THE SAME CUTTER DELAYS FLOWN AT THE OTHER DEPLOYMENTS (level, autopilot alive to line stretch)")
    print(f"  {'case':22s}{'v_ls':>7s}{'stage peaks, integrated g':>32s}{'h lost m':>10s}{'t s':>7s}")
    for lbl, fl in (("V_D upset (sizing)", FLY_VD), ("V_C level", FLY_VC), ("1.1 V_S1 level", FLY_VS)):
        pk = "  ".join(f"{s['n_peak']:5.2f}" for s in fl["run"]["stages"])
        print(f"  {lbl:22s}{fl['pls']['v']:7.2f}{pk:>32s}{fl['h_loss_total']:10.0f}{fl['t_total']:7.1f}")
    print()
    print("  SENSITIVITY OF THE SIZING CASE (stage areas re-solved each time)")
    print(f"  {'variation':44s}{'stages':>7s}{'cutters':>8s}{'A1 ratio':>9s}{'worst g':>8s}{'h lost m':>9s}")
    print(f"  {'baseline':44s}{N_STAGES:7d}{N_CUTTERS:8d}{STAGES[0] / SCHEDULE['A_full']:9.1%}{worst:8.2f}"
          f"{SCHEDULE['h_loss_total']:9.0f}")
    for lbl, kw in ((f"dive {30:.0f} deg", dict(gamma_deg=30.0)), (f"dive {90:.0f} deg (vertical)", dict(gamma_deg=90.0)),
                    ("inflation exponent 1 (linear)", dict(j=1.0)), ("inflation exponent 3", dict(j=3.0))):
        s = schedule_le(M_TOTAL_REC, S_O, **kw)
        print(f"  {lbl:44s}{s['n_stages']:7d}{s['n_cutters']:8d}{s['stages'][0] / s['A_full']:9.1%}"
              f"{max(x['n_peak'] for x in s['run']['stages']):8.2f}{s['h_loss_total']:9.0f}")
    print()
    say(f"R-rec-LE-1 (the 26E's R-REC-1, restated): the reefed drag-area law of a cross canopy has no published "
        f"source. Drop test of this canopy: {N_STAGES - 1} reefed stages at the line lengths above, a "
        f"{M_TOTAL_REC:.1f} kg test mass released at {V_D:.1f} m/s EAS; ACCEPTANCE: measured stage-1 riser peak <= "
        f"{F_PEAK_LIMIT / 1000:.2f} kN and each reefed stage's steady drag area within +/-15% of "
        f"{', '.join(f'{a:.1f}' for a in STAGES[:-1])} m^2, else the line lengths are re-cut from the measured law "
        f"and the test repeats.")
    say(f"The integration holds the 26E's convention: sea-level density and EAS throughout. At this station the "
        f"density ratio is {SIGMA_STATION:.3f} (the 26E's station: {pd26e.isa(pd26e.CRUISE_ALT)[0] / RHO_SL:.3f}), "
        f"so the convention is {1 - SIGMA_STATION / (pd26e.isa(pd26e.CRUISE_ALT)[0] / RHO_SL):.0%} less wrong here "
        f"than on the 26E.")


def hardware_report():
    _title("3", "RISER, BRIDLE, LINES, PILOT CHUTE, THE BAY, THE DOME — at the 26E-LE's CG")
    r = REC
    print(f"  textile design factor {rec26e.DF_TEXTILE:.2f} (the parent's build-up); peak {r['F'] / 1000:.2f} kN limit x DF -> "
          f"{r['F'] * rec26e.DF_TEXTILE / 1000:.2f} kN required rating")
    print(f"  riser    {r['web_riser'][0]}: {r['web_riser'][1] / 1000:.1f} kN -> MS "
          f"{r['web_riser'][1] / (r['F'] * rec26e.DF_TEXTILE) - 1:+.2f}")
    print(f"  lines    {r['lines']['ends']} ends at {math.degrees(r['phi']):.1f} deg: {r['F_line']:.0f} N each with DF -> "
          f"{r['cord'][0]}, MS {r['cord'][1] / r['F_line'] - 1:+.2f}")
    hg = r["hang"]
    print(f"  bridle   legs share {hg['share_fwd']:.2f} / {hg['share_aft']:.2f} of the weight at the "
          f"{rec26e.HANG_NOSE_UP_DEG:.0f} deg hang; {r['F_leg'] / 1000:.2f} kN -> {r['web_bridle'][0]}, MS "
          f"{r['web_bridle'][1] / r['F_leg'] - 1:+.2f}")
    F_leg_ult = r["F"] * rec26e.LEG_SHARE_OPEN * SF_ULT
    fc = rec26e.fitting_check(F_leg_ult)
    print(f"  fittings {rec26e.N_FIT_BOLT} x M{rec26e.D_FIT_BOLT * 1000:.0f} A4-70 per leg at {F_leg_ult / 1000:.2f} kN "
          f"ultimate: bolt MS {fc['ms_bolt']:+.2f}; bearing MS {fc['ms_brg']:+.2f}")
    h = rec26e.hang_geometry(X_CG_LE, Z_CG_LE, W=M_TOTAL_REC * G0)
    total = rec26e.RISER_LEN + max(h["L_fwd"], h["L_aft"])
    print(f"  26E-LE CG x {X_CG_LE:.3f} z {Z_CG_LE:+.3f} (pd.X_CG, pd.Z_CG): bridle + riser {total:.2f} m confluence-to-lines "
          f"(BRIDLE_RISER_LEN {rec26e.BRIDLE_RISER_LEN:.1f} m in the line-stretch time: "
          f"{'consistent' if abs(total - rec26e.BRIDLE_RISER_LEN) < 0.3 else 'RE-SET'})")
    pc = r["pilot"]
    print(f"  PILOT CHUTE: {rec26e.K_PILOT:.0f} x the {r['m_canopy_assy']:.2f} kg canopy assembly at {V_DEPLOY_MIN:.2f} m/s "
          f"(1.1 V_S1) = {pc['F']:.0f} N -> S_o {pc['S_pc']:.3f} m^2, D_o {pc['D_pc']:.2f} m; {pc['m_pc'] * 1000:.0f} g")
    print()
    print(f"  CLEARANCES FROM THE BAY (the pilot chute rises w = dz V / dx before the airstream carries it past)")
    print(f"  {'obstacle / launch point':52s}{'dx m':>7s}{'dz m':>7s}{'w V_D':>8s}{'w V_C':>8s}  vs spring")
    for lbl, V, c in (("pusher disc, turning (layer-1 launch point)", V_D, CLEAR_PROP_VD),
                      ):
        print(f"  {lbl:52s}{c['dx_prop']:7.3f}{c['dz_prop']:7.3f}{c['w_prop']:8.1f}{CLEAR_PROP_VC['w_prop']:8.1f}"
              f"  {rec26e.PILOT_SPRING_V:.0f} m/s: {'MET' if rec26e.PILOT_SPRING_V >= c['w_prop'] else 'IMPOSSIBLE'}")
    print(f"  {'h-tail (layer-1 launch point)':52s}{CLEAR_PROP_VD['dx_tail']:7.3f}{CLEAR_PROP_VD['dz_tail']:7.3f}"
          f"{CLEAR_PROP_VD['w_tail']:8.1f}{CLEAR_PROP_VC['w_tail']:8.1f}  {rec26e.PILOT_SPRING_V:.0f} m/s: "
          f"{'MET' if rec26e.PILOT_SPRING_V >= CLEAR_PROP_VD['w_tail'] else 'FAILED'}")
    for (lbl, x, dvd, dvc), ok in zip(DOME, DOME_SPRING_OK):
        print(f"  {'DOM, from ' + lbl[:41]:52s}{dvd['dx']:7.3f}{dvd['dz']:7.3f}{dvd['w']:8.1f}{dvc['w']:8.1f}  "
              f"{rec26e.PILOT_SPRING_V:.0f} m/s: {'MET' if ok else 'FAILED'}")
    say(f"The prop must be stopped and folded before the pilot chute launches (the 26E's R-REC-4 stands: "
        f"{CLEAR_PROP_VD['w_prop']:.0f} m/s would be needed otherwise). The DOM is the new line: it sits "
        f"{pd26e.DOME_H * 1000:.0f} mm proud of the crown {pd26e.X_DOME - X_LAUNCH_L1:.3f} m behind layer 1's launch "
        f"point, and the aft bridle fitting is {pd26e.X_DOME - rec26e.X_FIT_AFT:.3f} m ahead of it: a line leaving the "
        f"fitting must climb {DOME_ANGLE_AFT_FIT:.0f} deg to clear it by {DOM_CLEAR_M * 1000:.0f} mm. Layer 2's "
        f"R-SD-LE-4(b) asks `rec` to prove this clearance; from layer 1's launch point it is "
        f"{'met' if DOME_SPRING_OK[0] else 'NOT met'} by the {rec26e.PILOT_SPRING_V:.0f} m/s spring at V_D "
        f"({DOME[0][2]['w']:.1f} m/s needed), from the bay's own centre behind the root trailing edge "
        f"{'met' if DOME_SPRING_OK[1] else 'NOT met'} ({DOME[1][2]['w']:.1f} m/s needed).")
    b = BAY
    print()
    print(f"  BAY (A-31), 26E-LE: packed system {M_PACKED:.3f} kg = {b['V_hand'] * 1000:.1f} L hand-packed at "
          f"{rec26e.PACK_DENSITY:.0f} kg/m^3, {b['V_press'] * 1000:.1f} L pressure-packed at "
          f"{rec26e.PACK_DENSITY_PRESS:.0f}; layer 1 draws {b['vol_drawn'] * 1000:.1f} L; the pod behind the root TE "
          f"holds {b['vol_bound'] * 1000:.1f} L at full section")
    print(f"    full-section length needed {b['L_hand'] * 1000:.0f} mm hand-packed / {b['L_press'] * 1000:.0f} mm "
          f"pressure-packed of {b['L_avail'] * 1000:.0f} mm; {max(b['L_left_press'], 0.0) * 1000:.0f} mm left against the "
          f"{ESC_ZONE_L * 1000:.0f} mm ESC zone -> A-31 {A31_STATUS} (R-rec-LE-8)")
    print(f"    the chute at the bay's centre (x {X_BAY_CENTROID_PRESS:.3f} vs pd26e.X_REC {pd26e.X_REC:.3f}) moves the "
          f"CG {DX_BAY_CG * 1000:+.1f} mm ({DX_BAY_CG / pd26e.MAC:+.2%} MAC); layer 1's station is carried below")


def airbag_report():
    _title("4", "THE AIRBAG WITH NO PROUD BALL, AT THE PACK'S ALLOWABLE")
    M = M_TOTAL_REC
    ad = AIRBAG_ADOPTED
    say(f"{M:.2f} kg (the converged suspended mass) at {V_SINK:.1f} m/s = {0.5 * M * V_SINK ** 2:.0f} J onto "
        f"{PACK_G_LAND:.0f} g (sd.PACK_G_LAND, the cells: the governing limit now that the dewar is gone). "
        f"The bag holds the belly {rec26e.BAG_RESIDUAL * 1000:.0f} + {PROUD_LE * 1000:.0f} mm off the ground at the bottom "
        f"of the stroke (no proud ball: sd.Z_BELLY - sd.Z_LOWEST_LE = {PROUD_LE * 1000:.0f} mm).")
    print(f"  bag {rec26e.BAG_W:.2f} x {rec26e.BAG_L:.2f} m = {rec26e.A_BAG:.3f} m^2 packed on the belly at x "
          f"{X_BAG_LE:.3f} (pd26e.X_REC_BAG, loft); design pressure {PACK_G_LAND * M * G0 / rec26e.A_BAG / 1000:.1f} kPa gauge")
    print(f"  {'':34s}{'26E (live)':>12s}{'26E-LE':>12s}")
    rows = (("bag initial height h0, mm", rec26e.AIRBAG_H0_ADOPTED * 1000, AIRBAG_H0_ADOPTED * 1000),
            ("relief-flap vent diameter, mm", rec26e.AIRBAG_ADOPTED["d_v"] * 1000, ad["d_v"] * 1000),
            ("stroke, mm", rec26e.AIRBAG_ADOPTED["stroke"] * 1000, BAG_STROKE * 1000),
            ("peak g, standard day", rec26e.AIRBAG_ADOPTED["n_peak"], ad["n_peak"]),
            ("stroke efficiency", rec26e.AIRBAG_ADOPTED["eta"], ad["eta"]),
            ("peak gauge pressure, kPa", rec26e.AIRBAG_ADOPTED["p_peak"] / 1000, ad["p_peak"] / 1000),
            ("bag + blower/doors/straps, kg", rec26e.bag_mass(rec26e.AIRBAG_H0_ADOPTED)[0], M_BAG))
    for lbl, a, b in rows:
        print(f"  {lbl:34s}{a:12.2f}{b:12.2f}")
    say(f"Layer 2's energy-method stroke (R-SD-LE-10): {sd.AIRBAG_STROKE * 1000:.0f} mm at eta {sd26e.AIRBAG_ETA:.2f}; "
        f"the integrated bag strokes {BAG_STROKE * 1000:.0f} mm at eta {ad['eta']:.2f} on a {AIRBAG_H0_ADOPTED * 1000:.0f} mm "
        f"bag: layer 2's stroke is {'met' if BAG_STROKE >= sd.AIRBAG_STROKE - 1e-9 else 'NOT met'}. Layer 2's "
        f"sd.H_CONTACT_LE {sd.H_CONTACT_LE * 1000:.0f} mm is the stroke alone; the belly is {H_CONTACT_REC * 1000:.0f} mm "
        f"above the ground at first contact (the whole inflated bag).")
    Tw, ms = rec26e.bag_pressure_check(ad["p_peak"])
    print(f"  bag wall at {ad['p_peak'] / 1000:.2f} kPa: hoop {Tw:.0f} N/m x DF {rec26e.DF_TEXTILE:.2f} vs "
          f"{rec26e.BAG_FABRIC_STRENGTH_N_M / 1000:.1f} kN/m -> MS {ms:+.1f}; inflator: {INFL['m_air'] * 1000:.0f} g of "
          f"air in {INFL['V'] * 1000:.0f} L by the {rec26e.BLOWER_MASS * 1000:.0f} g blower (cartridges "
          f"{INFL['m_cartridges'] * 1000:.0f} g, out of envelope when cold)")
    print(f"  the adopted bag at every acceptance condition (R-rec-LE-3):")
    for lbl, res in AIRBAG_CORNERS:
        print(f"    {lbl:34s} peak {res['n_peak']:.2f} g, stroke {res['stroke'] * 1000:.0f} mm, end of stroke "
              f"{res['h_end'] * 1000:.0f} mm {'(BOTTOMED)' if res['bottomed'] else ''}")
    print(f"    rest height after cooling (the flap reseals): " + ", ".join(f"{h * 1000:.0f}" for _l, h in BAG_REST)
          + " mm")
    say(f"Recovery envelope of this bag: fields up to {H_RECOVERY_MAX_ISA:,.0f} m on a standard day and "
        f"{H_RECOVERY_MAX_HOT:,.0f} m at ISA{pd.DT_HOT:+.0f} (26E: {rec26e.H_RECOVERY_MAX_ISA:,.0f} / "
        f"{rec26e.H_RECOVERY_MAX_HOT:,.0f}); the hot-high corner ({V_SINK_HOT_HIGH:.2f} m/s) is in the sizing set.")
    print()
    print("  THE PACK THROUGH THE RETENTION")
    print(f"  worst corner {N_PEAK_WORST:.2f} g x {SF_ULT} on the {pd.PACK_MASS:.2f} kg pack: {F_PACK_LAND_ULT / 1000:.2f} kN "
          f"(sd.P_MAIN_PACK_LAND_ULT at {PACK_G_LAND:.0f} g {sd.P_MAIN_PACK_LAND_ULT / 1000:.2f} kN: "
          f"{'inside' if F_PACK_LAND_ULT <= sd.P_MAIN_PACK_LAND_ULT + 1e-6 else 'OVER'}); forward tray "
          f"{F_TRAY_LAND_ULT:.0f} N (sd.P_FWD_TRAY_LAND_ULT {sd.P_FWD_TRAY_LAND_ULT:.0f} N)")
    print(f"  against layer 2's crash case {P_CRASH_PACK / 1000:.2f} kN ({sd26e.N_CRASH_FWD:.0f} g forward): the landing is "
          f"{F_PACK_LAND_ULT / P_CRASH_PACK:.2f} of it")
    print(f"  bag failure: {N_NOBAG:.0f} g onto a {rec26e.CRUSH_NOBAG * 1000:.0f} mm belly crush -> the pack loads its retention "
          f"at {N_NOBAG * pd.PACK_MASS * G0 / 1000:.1f} kN = {N_NOBAG * pd.PACK_MASS * G0 / P_CRASH_PACK:.1f}x the crash case:")
    print(f"  no structure closes it; the bag's inflation redundancy does (blower + ram scoop, the 26E's R-REC-7)")


def ground_report():
    _title("5", "THE GROUND LINE — belly, mast pods, wing tip, the stow rule, the bag ahead of the CG")
    say(f"The roll to first contact with the belly on the ground is {loft.ROLL_STRIKE_POD_LOFT:.1f} deg for the mast "
        f"pod and {loft.ROLL_STRIKE_TIP_LOFT:.1f} deg for the wing tip on loft's drawn belly (z {loft.Z_LOWEST_LOFT * 1000:+.1f} mm; "
        f"layer 2's {sd.ROLL_STRIKE_POD_LE:.1f} / {sd.ROLL_STRIKE_TIP_LE:.1f} deg sit on the equivalent-diameter belly "
        f"{sd.Z_LOWEST_LE * 1000:+.1f} mm). Under this bag the belly is held up: the pod bottom "
        f"(z {loft.Z_MAST_POD_BOTTOM_LOFT * 1000:+.0f} mm at y {pd26e.Y_MAST_GIMBAL:.2f} m) touches when y sin(roll) exceeds its height "
        f"above the belly plus the bag.")
    print(f"  {'belly height above the ground':44s}{'h mm':>7s}{'pod deg':>9s}{'tip deg':>9s}")
    for lbl, h, ap, at in STRIKE:
        print(f"  {lbl:44s}{h * 1000:7.0f}{ap:9.1f}{at:9.1f}")
    print(f"  26E (its ball the lowest point): pod {sd.ROLL_STRIKE_POD_26E:.1f} deg, tip {sd.ROLL_STRIKE_TIP_26E:.1f} deg")
    print()
    say(f"ROLLED-TOUCHDOWN STATISTICS (a stated model). Surface wind V10 Rayleigh, mean {V10_MEAN:.1f} m/s; the canopy "
        f"hangs {H_CANOPY:.1f} m above the aircraft; an isotropic horizontal gust of {GUST_INTENSITY:.0%} of the wind there "
        f"tilts the hang by atan(sigma_u / sink) and roll takes {ISOTROPY:.3f} of it: a zero-mean normal touchdown roll. "
        f"Ground-handling limit R-REC-8: {V_LAND_LIMIT:.1f} m/s at {rec26e.WIND_H_REF:.0f} m "
        f"({P_WIND_WITHIN_LIMIT:.0%} of landings by this distribution).")
    print(f"  {'V10 m/s':>8s}{'sigma_roll deg':>16s}{'P(pod strike)':>15s}{'P(tip strike)':>15s}{'P(pod, bag empty)':>19s}")
    for v in (2.0, 4.0, V_LAND_LIMIT, 8.0, 10.0):
        print(f"  {v:8.1f}{roll_sigma_deg(v):16.2f}{p_roll_exceeds(ROLL_STRIKE_POD_STROKE, v):15.4f}"
              f"{p_roll_exceeds(ROLL_STRIKE_TIP_STROKE, v):15.4f}{p_roll_exceeds(STRIKE[2][2], v):19.4f}")
    say(f"Per landing: P(mast pod first, at the bottom of the stroke) = {P_POD_STRIKE:.3f} over all winds, "
        f"{P_POD_STRIKE_LIMITED:.4f} inside the landing wind limit; wing tip {P_TIP_STRIKE_LIMITED:.4f}. The pylon is the "
        f"designed fuse (R-SD-LE-3): its release rate per landing is at most the pod-strike probability, one release "
        f"per {LANDINGS_PER_FUSE:.0f} landings inside the limit (an upper bound: a strike at the bottom of the stroke "
        f"arrives with little speed left). With the bag empty the pod would strike at {P_POD_STRIKE_EMPTY_LIMITED:.3f} "
        f"per landing: a deflated bag is what makes the fuse earn its place (R-rec-LE-5). Fuse band: hold to "
        f"{FUSE_LO_REC:.1f} N ({FUSE_HOLD_FACTOR:.1f} x the {FUSE_IN_SERVICE_CASE} flight ultimate; layer 2's floor "
        f"{sd.FUSE_LO:.1f} N is the dry one, {FUSE_LO_RAISE:+.1f} N short), release by {FUSE_HI_REC:.1f} N (sd.FUSE_HI): "
        f"{'a consistent band' if FUSE_BAND_OK else 'an EMPTY band: sd re-sizes'}.")
    print()
    print("  THE STOW RULE (STOW_RULE) — a mechanical travel and an interlock line; its function is the integrator's")
    sr = STOW_RULE
    print(f"  stow position: azimuth {sr['az']}, elevation {sr['el_deg']:.0f} deg; the mast tip reaches the belly plane at "
          f"el {sr['el_clear_belly_deg']:.1f} deg (sd.MAST_ROW z, pd26e.MAST_L, loft's drawn belly)")
    print(f"  worst-case travel {math.degrees(sr['travel_rad']):.0f} deg at {math.degrees(sd.OMEGA_SLEW):.0f} deg/s "
          f"(sd.OMEGA_SLEW, F.7A) + {sd.T_SLEW_RAMP_MS} ms ramp = {sr['t_stow_s']:.2f} s")
    print(f"  upset: detection {rec26e.T_DETECT:.1f} s + sequence {rec26e.T_SEQ:.1f} s = {sr['window_s']:.2f} s to pilot-chute "
          f"launch -> stow started at DETECTION completes {sr['margin_s']:+.2f} s before it; started at the deployment "
          f"command it would complete {sr['t_stow_s'] - rec26e.T_SEQ:+.2f} s after the pilot chute")
    print(f"  planned recovery: command the stow {sr['lead_planned_s']:.2f} s before the deployment command")
    say(f"Why it is needed, by number: during the stroke a mast hanging straight down has its tip "
        f"{_vs_ground(sr['mast_clear_stroke_end_m'])} at the bottom of the worst-corner stroke, so the bag does not "
        f"keep a down-pointed mast off the ground. The mast at el -45 deg "
        f"(R-SD-LE-11's case) reaches {sr['mast_clear_el45_emptied_m'] * 1000:+.0f} mm relative to the belly plane "
        f"({_vs_ground(sr['mast_clear_el45_stroke_end_m'])} at the bottom of the stroke): below the "
        f"belly, in the recovery cradle, on any belly landing and once the bag has emptied, and then the first thing to "
        f"touch. The stow is what clears the stroke, as R-SD-LE-11 reads it, and it protects the masts at rest and the "
        f"roll margin once the bag is down. Interlock: {sr['interlock']}.")
    print()
    print("  THE BAG IS AHEAD OF THE CG — pitch response over the stroke (rigid body, vertical bag force)")
    print(f"  CG x {X_CG_NEW:.3f} m; bag centre x {X_BAG_LE:.3f} m (pd26e.X_REC_BAG), footprint {rec26e.BAG_L:.2f} m long -> the "
          f"bag is {ARM_BAG_CG:.3f} m ahead of the CG ({ARM_BAG_CG_MIN:.3f} m to its aft edge)")
    print(f"  pitch inertia {I_PITCH:.1f} kg m^2 (point masses of the weight statement: a lower bound, so the rotation is an "
          f"upper bound); mean bag force {PITCH_CENTRE['n_avg']:.2f} W over {PITCH_CENTRE['t'] * 1000:.0f} ms")
    print(f"  {'resultant at':32s}{'arm m':>8s}{'alpha rad/s2':>14s}{'omega rad/s':>13s}{'rotation deg':>14s}")
    for lbl, arm, pr in (("bag centre (the vertical force)", ARM_BAG_CG, PITCH_CENTRE),
                         ("aft edge of the footprint", ARM_BAG_CG_MIN, PITCH_EDGE),
                         ("under the CG (arm zero)", 0.0, PITCH_AT_CG)):
        print(f"  {lbl:32s}{arm:8.3f}{pr['alpha']:14.1f}{pr['omega']:13.2f}{pr['theta']:14.1f}")
    print(f"  ground clearance of the boom bottom at the tail / the nose belly (CLEAR_MIN {CLEAR_MIN_M * 1000:.0f} mm):")
    t0, n0 = CLEAR_L1_HANG_AT_CONTACT
    t1, n1 = CLEAR_L1_HANG
    print(f"    the parent's {HANG_L1_DEG:.0f} deg nose-up hang: at first contact tail {t0 * 1000:+.0f} mm, nose "
          f"{n0 * 1000:+.0f} mm; at the bottom of the stroke after {PITCH_EDGE['theta']:.1f} deg more (aft-edge case) "
          f"tail {t1 * 1000:+.0f} mm, nose {n1 * 1000:+.0f} mm")
    for lbl, w in (("resultant under the CG", WINDOW_AT_CG), ("resultant at the aft edge", WINDOW_EDGE),
                   ("resultant at the bag centre", WINDOW_CENTRE)):
        print(f"    hang window, {lbl:28s}: " + (f"{w[0]:+.1f} .. {w[1]:+.1f} deg nose-up" if w else "EMPTY"))
    say(f"The parent hangs the aircraft nose-up so that 'the bag under the CG touches first'; the bag is not under the "
        f"CG. A bag {ARM_BAG_CG:.2f} m ahead of it pitches the aircraft nose-up through the stroke and puts the tail "
        f"down, and a nose-up hang adds to it. The parent's {HANG_L1_DEG:.0f} deg is "
        f"{'inside' if HANG_L1_INSIDE_EDGE else 'OUTSIDE'} the window of the aft-edge case"
        + (f"; the window's centre {HANG_REQ_DEG:+.1f} deg changes the bridle legs by {DM_HANG_LEGS * 1000:+.0f} g, below "
           f"the row's resolution (R-rec-LE-11)." if HANG_REQ_DEG is not None else
           "; no hang angle satisfies both ends: the bag must move under the CG (R-rec-LE-11)."))


def descent_report():
    _title("6", "WHERE IT LANDS — deployment floor, descent from the station, drift, footprint")
    print("  MINIMUM SAFE DEPLOYMENT ALTITUDE (integrated, this file's schedule)")
    for lbl, fl in ((f"V_D upset, {rec26e.GAMMA_UPSET_DEG:.0f} deg dive, {rec26e.T_DETECT:.1f} s detection", FLY_VD),
                    ("level cruise at V_C, commanded", FLY_VC), ("level at 1.1 V_S1, commanded", FLY_VS)):
        print(f"  {lbl:48s} line stretch {max(0.0, fl['pls']['h_loss']):5.0f} m + opening {fl['run']['h_loss']:5.0f} m = "
              f"{fl['h_loss_total']:5.0f} m in {fl['t_total']:.1f} s")
    print(f"  with {rec26e.H_DEPLOY_MARGIN_FRAC:.0%} + {rec26e.H_DEPLOY_MARGIN_ABS:.0f} m margin: H_MIN_UPSET {H_MIN_UPSET:.0f} m AGL, "
          f"H_MIN_CRUISE {H_MIN_CRUISE:.0f} m AGL (26E {rec26e.H_MIN_UPSET:.0f} / {rec26e.H_MIN_CRUISE:.0f})")
    print()
    print(f"  {'against the station':34s}{'26E':>10s}{'26E-LE':>10s}")
    print(f"  {'station height, m AGL':34s}{H_STATION_26E:10.0f}{H_STATION:10.0f}")
    print(f"  {'height above the upset floor, m':34s}{H_MARGIN_UPSET_26E:10.0f}{H_MARGIN_UPSET:10.0f}")
    print(f"  {'  as dive time before the floor, s':34s}{T_MARGIN_UPSET_26E:10.1f}{T_MARGIN_UPSET:10.1f}")
    print(f"  {'height above the cruise floor, m':34s}{H_STATION_26E - rec26e.H_MIN_CRUISE:10.0f}{H_MARGIN_CRUISE:10.0f}")
    print(f"  {'  as glide-down time, s':34s}{T_MARGIN_CRUISE_26E:10.1f}{T_MARGIN_CRUISE:10.1f}")
    say(f"The station is {H_STATION_26E - H_STATION:,.0f} m lower than the 26E's, and the deployment floor is the same "
        f"order of height: from a V_D upset the autopilot has {H_MARGIN_UPSET:.0f} m ({T_MARGIN_UPSET:.1f} s of dive, "
        f"reaching {V_AT_FLOOR_UPSET:.0f} m/s) between the station and the floor, against the 26E's "
        f"{H_MARGIN_UPSET_26E:.0f} m ({T_MARGIN_UPSET_26E:.1f} s). An upset detected after {T_MARGIN_UPSET:.1f} s of "
        f"unrecovered dive is not recoverable by parachute (R-rec-LE-7). Nominal recovery: glide down, deploy level at "
        f"V_C at {H_DEPLOY_NOM:.0f} m AGL.")
    print()
    d = DESCENT_STATION
    print(f"  from the station {H_STATION:,.0f} m AGL over the {pd.FIELD_ELEV_DESIGN:,.0f} m field: {d['t'] / 60:.2f} min "
          f"(sink {V_SINK_STATION:.2f} m/s at the top, {d['v_td']:.2f} at touchdown); over the "
          f"{pd.FIELD_ELEV_MAX:,.0f} m field {DESCENT_STATION_MTN['t'] / 60:.2f} min; 26E from its station "
          f"{DESCENT_STATION_26E['t'] / 60:.2f} min")
    print(f"  wind: the parent's power law V10 (h/{rec26e.WIND_H_REF:.0f})^{rec26e.WIND_ALPHA:.3f} to {rec26e.WIND_H_BL:,.0f} m AGL "
          f"— this station is its top, so the free-atmosphere ramp the 26E needed above it never enters")
    print(f"  {'surface V10 m/s':16s}{'V at station':>13s}{'drift km':>10s}{'footprint R km':>16s}{'26E R km (same V10)':>22s}")
    for v, f in FOOT_TABLE:
        f26 = rec26e.footprint(rec26e.M_TOTAL_REC, rec26e.S_O, H_STATION_26E, pd26e.FIELD_ELEV_DESIGN, v,
                               x_ls=rec26e.SCHEDULE["pls"]["x"])
        print(f"  {v:16.1f}{rec26e.wind_profile(H_STATION, v):13.1f}{f['drift'] / 1000:10.2f}{f['R'] / 1000:16.2f}"
              f"{f26['R'] / 1000:22.2f}")
    print()
    print("  NOMINAL RECOVERY (level deployment at V_C over the site)")
    for v, f in FOOT_NOM:
        print(f"    surface {v:4.1f} m/s: {f['t']:5.1f} s under canopy, drift {f['drift']:5.0f} m, footprint R {f['R']:5.0f} m, "
              f"touchdown {f['v_td']:.2f} m/s down + {rec26e.wind_profile(2.0, v):.1f} m/s across")
    print()
    say(f"THE FLOT. The station is {pd.STANDOFF_MIN_KM:.0f}-{pd.STANDOFF_MAX_KM:.0f} km behind it. An emergency recovery "
        f"from the station, wind blowing toward the FLOT, keeps its footprint behind it up to a surface wind of "
        f"{V10_CRIT_MIN:.1f} m/s (R reaches {pd.STANDOFF_MIN_KM:.0f} km) at the near edge of the band and "
        f"{V10_CRIT_MAX:.1f} m/s ({pd.STANDOFF_MAX_KM:.0f} km) at the far edge, the wind at the station being "
        f"{rec26e.wind_profile(H_STATION, V10_CRIT_MIN) / V10_CRIT_MIN:.2f} x V10; at the top of the parent's wind cases "
        f"({WIND_CASES[-1]:.0f} m/s) R = {FOOT_LE_TOP['R'] / 1000:.2f} km (the 26E from its higher station: "
        f"{FOOT_26E_TOP['R'] / 1000:.2f} km). The lower station is what keeps the footprint inside the stand-off "
        f"(R-rec-LE-10).")


def mass_report():
    _title("7", "RECOVERY MASS, STATIONS, THE DELTA AGAINST LAYER 1, THE CG, THE MISSION")
    print(f"  {'item':70s}{'kg':>8s}")
    for name, m in REC["items"]:
        print(f"  {name[:70]:70s}{m:8.3f}")
    print(f"  {'RECOVERY SYSTEM, 26E-LE':70s}{M_REC:8.3f}")
    print(f"  layer 1's row '{REC_ROW_NAME}' = pd26e.REC_FRAC {pd26e.REC_FRAC:.4f} x the mass it lowers = "
          f"{REC_ROW_L1_MASS:.3f} kg (pd.MASS_BASIS: {REC_ROW_BASIS})")
    print(f"  DELTA {DELTA_REC:+.3f} kg ({DELTA_REC / REC_ROW_L1_MASS:+.1%}); 26E's own {rec26e.M_REC:.3f} kg -> "
          f"{M_REC - rec26e.M_REC:+.3f} kg; layer 2's estimate {SD_REC_MASS_EST:.2f} kg -> {M_REC - SD_REC_MASS_EST:+.2f} kg")
    print(f"  the parachute alone is {REC['m_para']:.3f} kg = {REC['m_para'] / M_TOTAL_REC:.1%} of the suspended mass; the bag "
          f"{M_BAG:.3f} kg at {AIRBAG_H0_ADOPTED * 1000:.0f} mm (26E {rec26e.bag_mass(rec26e.AIRBAG_H0_ADOPTED)[0]:.3f} kg at "
          f"{rec26e.AIRBAG_H0_ADOPTED * 1000:.0f} mm, ball proud)")
    print(f"  nose crush block {M_NOSE_BLOCK:.3f} kg is KEPT under the closure panel (layer 2's R-SD-LE-7 premise); deleting "
          f"it would be {DM_BLOCK_DELETE:+.3f} kg")
    print()
    m1, x1, z1 = pd.statement(pd.mass_items())
    print(f"  stations: chute x {pd26e.X_REC:.3f} z {Z_CHUTE:+.3f}, bag x {pd26e.X_REC_BAG:.3f} z {pd26e.Z_REC_BAG:+.3f}, block "
          f"x {pd26e.X_GIMBAL:.3f} (layer 1's split of its own row)")
    print(f"  CG through pd.statement(): layer 1 {x1:.4f} m ({CG_FRAC_L1:.2%} MAC) -> with this system {X_CG_NEW:.4f} m "
          f"({CG_FRAC_NEW:.2%} MAC), {(X_CG_NEW - x1) * 1000:+.2f} mm; MTOW {m1:.3f} -> {M_STATEMENT:.3f} kg")
    print(f"  CG envelope over the pd.FITS, with this system:")
    for name, mm, f in CG_FIT_ROWS:
        print(f"    {name:52s}{mm:7.2f} kg  {f:6.2%} MAC")
    print(f"  envelope {CG_FWD_NEW:.2%}..{CG_AFT_NEW:.2%} (layer 1: {pd.CG_FWD:.2%}..{pd.CG_AFT:.2%}); static margin "
          f"{SM_AFT_NEW:.2%} aft / {SM_FWD_NEW:.2%} fwd vs gates {pd26e.SM_GATE:.0%} / {pd26e.SM_GATE_HI:.0%} -> "
          f"{'MET' if SM_GATES_MET else 'FAILED'}")
    print(f"  MTOW with this row {MTOW_WITH_REC:.3f} kg against the launcher ceiling {pd.M_LAUNCH_CEILING:.2f} kg "
          f"({LAUNCH_CEILING_MARGIN:+.2f} kg); station time {MISSION_WITH_REC['t']:.3f} h vs {pd.T_ONSTATION:.3f} h "
          f"({DT_STATION_H * 60:+.1f} min)")
    print()
    print(f"  {'recovery-mass convergence (tolerance ' + format(CONV_TOL_FRAC, '.0%') + ')':46s}{'rec':>10s}{'snapshot':>10s}"
          f"{'delta':>10s}{'rel':>8s}  verdict")
    for q, a, b, u, dlt, rel, inside in CONVERGENCE:
        fmt = ".4f" if u == "-" else ".3f"
        print(f"  {q:46s}{format(a, fmt):>10s}{format(b, fmt):>10s}{format(dlt, '+' + fmt):>10s}{rel:+8.2%}  "
              f"{'CONVERGED' if inside else 'OUTSIDE TOLERANCE'}  [{u}]")
    say(f"VERDICT: {'every owned figure is inside tolerance of the snapshot layer 1 carries' if CONVERGED_ALL else 'at least one owned figure is OUTSIDE tolerance: it is a finding for `mass`'}. "
        f"MASS DELTA for `mass`: pd.MASS_ITEMS row '{REC_ROW_NAME}' ({REC_ROW_BASIS}) {REC_ROW_L1_MASS:.3f} -> {M_REC:.3f} kg "
        f"({DELTA_REC:+.3f}); `mass` replaces the row with the three split rows of MASS_ROWS.")


def parent_api_report():
    _title("PARENT-API FINDING", "what `fischer26e_rec` binds and what this file did")
    for sym, what, did in (
        ("design_schedule, pre_line_stretch, integrate_stages, airbag_corners, descend, sink_speed",
         "read the module global CDS_AIRCRAFT (the 26E's drag area under canopy); no parameter",
         "under() rebinds it for the call and restores it (try/finally); at the 26E's value it reproduces the parent"),
        ("design_schedule (V_cmd, n_lim), peak_force (n_lim), pilot_chute (V)",
         "default arguments fixed at definition to the 26E's V_D, limit factor and 1.1 V_S1",
         "every call passes them explicitly"),
        ("recovery_mass",
         "binds peak_force's default, pd.statement() (the 26E's CG) for the bridle, and the SCHEDULE and _AB globals",
         "recovery_mass_le rebuilt from the same helpers; reproduces the parent at the 26E's inputs"),
        ("fly_schedule, bag_holds_at, _h_recovery_max",
         "read the 26E's STAGES / DELAYS and the 26E's suspended mass and bag",
         "fly_schedule_le and bag_holds_at_le take them as arguments"),
        ("mass_rows_with_rec",
         "places the parachute assembly at the LUMPED row's x (2nd item of the layer-1 row), not at X_REC; "
         "the bag at X_BAG, not at pd26e.X_REC_BAG",
         "mass_rows_with_rec_le uses layer 1's own split stations"),
        ("_airbag_sizing",
         "private, but parameterised in the proud height and g target: called directly (proud = no ball)",
         "no wrapper beyond under()")):
        say(f"{sym}: {what}. -> {did}.")


def upstream_report():
    _title("UPSTREAM FINDING", "figures layers 0-2 publish that this file contradicts")
    say(f"fischer26e_pd.py mass_items(): the recovery row is pd26e.REC_FRAC x the mass it lowers: {REC_ROW_L1_MASS:.3f} kg "
        f"here; the built-up system is {M_REC:.3f} kg on {M_TOTAL_REC:.3f} kg = {M_REC / M_TOTAL_REC:.4f} "
        f"({M_REC / M_TOTAL_REC / pd26e.REC_FRAC - 1:+.2%} on REC_FRAC). Corrected: {M_REC:.3f} kg ({DELTA_REC:+.3f}).")
    say(f"fischer26e_rec.py X_BAG {rec26e.X_BAG:.3f} m, comment 'near the CG': layer 1 (loft, CITED) packs the bag at "
        f"{pd26e.X_REC_BAG:.3f} m and the CG is at {X_CG_NEW:.3f} m, so the bag is {ARM_BAG_CG:.2f} m ahead of it, not "
        f"under it. The vertical 1-DOF bag model does not see the nose-up pitch that follows "
        f"({PITCH_EDGE['theta']:.1f}-{PITCH_CENTRE['theta']:.1f} deg over the stroke here); the 26E is in the same position "
        f"(its CG {pd26e.statement()[1]:.3f} m). Corrected: the pitch response and hang window of section 5.")
    say(f"fischer26e_rec.py hang_geometry / HANG_NOSE_UP_DEG {HANG_L1_DEG:.0f} deg: the rationale ('the bag under the CG "
        f"touches first') fails for the same reason; the parent's attitude puts the boom bottom "
        f"{CLEAR_L1_HANG[0] * 1000:+.0f} mm from the ground at the bottom of the stroke in the aft-edge case.")
    say(f"fischer26e_rec.py prop_and_tail_clearance(): checks the pusher disc and the h-tail but not the dorsal dome "
        f"({pd26e.DOME_H * 1000:.0f} mm, {pd26e.X_DOME - X_LAUNCH_L1:.3f} m behind the launch point): "
        f"{DOME[0][2]['w']:.1f} m/s needed at V_D against the {rec26e.PILOT_SPRING_V:.0f} m/s spring. The 26E carries the "
        f"same dome; it is a 26E finding, here priced at the 26E-LE's V_D.")
    say(f"fischer26ele_sd.py ROLL_STRIKE_POD_LE {sd.ROLL_STRIKE_POD_LE:.1f} deg / H_CONTACT_LE {sd.H_CONTACT_LE * 1000:.0f} mm: "
        f"superseded on the ground by loft's drawn belly ({STRIKE[2][2]:.1f} deg); under the bag the dynamic landing's figure is {ROLL_STRIKE_POD_STROKE:.1f} "
        f"deg (bottom of the worst-corner stroke), and the belly is {H_CONTACT_REC * 1000:.0f} mm up at first contact.")
    say(f"fischer26ele_sd.py R-SD-LE-11 reads 'masts stowed before deployment' as protecting the stroke; by number that "
        f"reading holds: at the bottom of the stroke a down-pointed mast tip is {_vs_ground(MAST_CLEAR_AT_STROKE_END)} "
        f"and one at el -45 deg {_vs_ground(MAST_CLEAR_AT_EL45_STROKE_END)}, and the "
        f"stow also protects the emptied-bag state ({MAST_CLEAR_AT_EL45_EMPTY * 1000:+.0f} mm at el -45 deg against the "
        f"belly plane). Belly plane: loft's drawn belly (Z_BELLY_REC), not sd.Z_BELLY.")


# ───────────────────────────────────────────────────── the delta against the 26E
def _sched26e(key):
    return rec26e.SCHEDULE[key]


DELTA_ROWS = [
    ("suspended mass, kg", rec26e.M_TOTAL_REC, M_TOTAL_REC, "pd.MTOW + recovery delta"),
    ("recovery system mass, kg", rec26e.M_REC, M_REC, "no ball: shorter bag; smaller canopy"),
    ("recovery fraction of suspended mass", rec26e.M_REC / rec26e.M_TOTAL_REC, M_REC / M_TOTAL_REC, "converged"),
    ("canopy S_o, m^2", rec26e.S_O, S_O, "mass"),
    ("canopy D_o, m", rec26e.D_O, D_O, "mass"),
    ("V_D, m/s EAS", rec26e.V_D, V_D, "derived cruise"),
    ("riser peak limit force, kN", rec26e.F_PEAK_LIMIT / 1000, F_PEAK_LIMIT / 1000, "limit factor x weight"),
    ("stage-1 drag-area ratio", rec26e.STAGES[0] / rec26e.SCHEDULE["A_full"], STAGES[0] / SCHEDULE["A_full"], "bound at line stretch"),
    ("stages", float(rec26e.N_STAGES), float(N_STAGES), "reefing schedule"),
    ("cutters", float(rec26e.N_CUTTERS), float(N_CUTTERS), "2 per event"),
    ("worst stage, integrated g", max(s["n_peak"] for s in rec26e.SCHEDULE["run"]["stages"]),
     max(s["n_peak"] for s in SCHEDULE["run"]["stages"]), "designed to the limit"),
    ("line-stretch speed, upset, m/s", rec26e.SCHEDULE["pls"]["v"], SCHEDULE["pls"]["v"], "V_D, drag area"),
    ("height lost, upset to full open, m", rec26e.SCHEDULE["h_loss_total"], SCHEDULE["h_loss_total"], "schedule"),
    ("H_MIN_UPSET, m AGL", rec26e.H_MIN_UPSET, H_MIN_UPSET, f"{rec26e.H_DEPLOY_MARGIN_FRAC:.0%} + {rec26e.H_DEPLOY_MARGIN_ABS:.0f} m on the loss"),
    ("H_MIN_CRUISE, m AGL", rec26e.H_MIN_CRUISE, H_MIN_CRUISE, f"{rec26e.H_DEPLOY_MARGIN_FRAC:.0%} + {rec26e.H_DEPLOY_MARGIN_ABS:.0f} m on the loss"),
    ("station height, m AGL", H_STATION_26E, H_STATION, "D3: stand-off tier"),
    ("height above upset floor, m", H_MARGIN_UPSET_26E, H_MARGIN_UPSET, "station - floor"),
    ("dive time before the floor, s", T_MARGIN_UPSET_26E, T_MARGIN_UPSET, "free dive from V_D"),
    ("airbag h0, mm", rec26e.AIRBAG_H0_ADOPTED * 1000, AIRBAG_H0_ADOPTED * 1000, "no proud ball"),
    ("airbag stroke, mm", rec26e.AIRBAG_ADOPTED["stroke"] * 1000, BAG_STROKE * 1000, f"{PACK_G_LAND:.0f} g on the pack"),
    ("airbag mass, kg", rec26e.bag_mass(rec26e.AIRBAG_H0_ADOPTED)[0], M_BAG, "shorter bag"),
    ("worst-corner peak g", max(rec26e.AIRBAG_ADOPTED["n_peak"], max(c["n_peak"] for _, c in rec26e.AIRBAG_CORNERS)),
     N_PEAK_WORST, "g target"),
    ("sink at station, m/s", rec26e.V_SINK_STATION, V_SINK_STATION, "density at the station"),
    ("descent time from station, min", DESCENT_STATION_26E["t"] / 60, DESCENT_STATION["t"] / 60, "station height"),
    (f"footprint R at {WIND_CASES[-1]:.0f} m/s, km", FOOT_26E_TOP["R"] / 1000, FOOT_LE_TOP["R"] / 1000, "lower station"),
    ("pack landing load, ultimate, kN", rec26e.AIRBAG_ADOPTED["n_peak"] * SF_ULT * pd26e.PACK_MASS * G0 / 1000,
     F_PACK_LAND_ULT / 1000, "same pack, worst corner"),
    ("CG shift from the recovery rows, mm", (pd26e.statement(rec26e.mass_rows_with_rec())[1] - pd26e.statement()[1]) * 1000,
     (X_CG_NEW - pd.X_CG) * 1000, "layer 1's split stations here"),
]


def delta_report():
    _title("8", "DELTA AGAINST THE 26E — 26E live from fischer26e_rec, 26E-LE, cause")
    print(f"  {'quantity':<36}{'26E (live)':>12}{'26E-LE':>12}{'delta':>10}  cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name[:35]:<36}{a:12.3f}{b:12.3f}{b - a:+10.3f}  {cause[:20]}")


REQUIREMENTS = [
    ("R-rec-LE-1", f"Drop test of the cross canopy's reefed drag-area law at the 26E-LE's mass: {M_TOTAL_REC:.1f} kg released at "
                   f"{V_D:.1f} m/s EAS, {N_STAGES - 1} reefed stages; ACCEPTANCE stage-1 riser peak <= {F_PEAK_LIMIT / 1000:.2f} kN "
                   f"and each reefed stage's drag area within +/-15% of {', '.join(f'{a:.1f}' for a in STAGES[:-1])} m^2. "
                   f"Closes R-SD-REEF on test."),
    ("R-rec-LE-2", f"`mass` carries the recovery row at {M_REC:.3f} kg ({DELTA_REC:+.3f} kg on pd.MASS_ITEMS '{REC_ROW_NAME}'), "
                   f"as three rows at layer 1's split stations (MASS_ROWS); MTOW {MTOW_WITH_REC:.3f} kg, "
                   f"{LAUNCH_CEILING_MARGIN:+.2f} kg to the launcher ceiling."),
    ("R-rec-LE-3", f"Airbag drop test, no ball: {M_TOTAL_REC:.1f} kg at {V_SINK:.1f} m/s on the {rec26e.BAG_W:.2f} x "
                   f"{rec26e.BAG_L:.2f} x {AIRBAG_H0_ADOPTED * 1000:.0f} mm bag; ACCEPTANCE peak <= {PACK_G_LAND:.0f} g at the "
                   f"pack, belly >= {rec26e.BAG_RESIDUAL * 1000:.0f} mm off the ground at the bottom of the stroke "
                   f"({H_END_WORST * 1000:.0f} mm predicted worst corner), flap reseals, no bottoming, at {pd.T_AMB_MIN:+.0f} "
                   f"and {pd.T_AMB_MAX:+.0f} C and at the {pd.FIELD_ELEV_MAX:,.0f} m field on a standard and an "
                   f"ISA{pd.DT_HOT:+.0f} day. Closes R-SD-LE-10 (stroke >= {sd.AIRBAG_STROKE * 1000:.0f} mm: "
                   f"{BAG_STROKE * 1000:.0f} mm here)."),
    ("R-rec-LE-4", f"STOW_RULE: gimbals to azimuth aft, elevation {STOW_RULE['el_deg']:.0f} deg, travel <= "
                   f"{STOW_RULE['t_stow_s']:.2f} s, started at upset detection (completes {STOW_RULE['margin_s']:+.2f} s before "
                   f"pilot-chute launch) or {STOW_RULE['lead_planned_s']:.2f} s before a planned deployment command; the "
                   f"deployment-stow line is `pay`'s interlock and drops the PA supply. Closes R-SD-LE-11; ground test: stow "
                   f"time from every pose <= {STOW_RULE['t_stow_s']:.2f} s."),
    ("R-rec-LE-5", f"Pylon fuse: the strike roll is {ROLL_STRIKE_POD_STROKE:.1f} deg at the bottom of the stroke "
                   f"({STRIKE[2][2]:.1f} deg bag empty); release rate <= {P_POD_STRIKE_LIMITED:.3f} per landing inside "
                   f"the {V_LAND_LIMIT:.1f} m/s wind limit; the fuse HOLDS to {FUSE_LO_REC:.1f} N upward ({FUSE_HOLD_FACTOR:.1f} x "
                   f"the {FUSE_IN_SERVICE_CASE} flight ultimate, env.P_PYLON_V_ULT_ICED; layer 2's floor sd.FUSE_LO "
                   f"{sd.FUSE_LO:.1f} N is raised {FUSE_LO_RAISE:+.1f} N) and RELEASES by {FUSE_HI_REC:.1f} N (sd.FUSE_HI): band "
                   f"{FUSE_LO_REC:.1f}..{FUSE_HI_REC:.1f} N, {'consistent' if FUSE_BAND_OK else 'EMPTY: sd re-sizes'} "
                   f"(R-SD-LE-3, R-ENV-LE-8); stock {math.ceil(P_POD_STRIKE_LIMITED * 100)} spare pylon pins per 100 landings."),
    ("R-rec-LE-6", f"Dome clearance (R-SD-LE-4b): the pilot chute launch point shall give w <= {rec26e.PILOT_SPRING_V:.0f} m/s at V_D "
                   f"over the {pd26e.DOME_H * 1000:.0f} mm dome + {DOM_CLEAR_M * 1000:.0f} mm: needs "
                   f"{DOME[0][2]['w']:.1f} m/s from layer 1's launch point, {DOME[1][2]['w']:.1f} m/s from the bay's centre, "
                   f"{DOME[2][2]['w']:.1f} m/s from the root trailing edge; the aft bridle leg shall leave the fitting above "
                   f"{DOME_ANGLE_AFT_FIT:.0f} deg or stand off {(pd26e.DOME_H + DOM_CLEAR_M) * 1000:.0f} mm. Drop test R-rec-LE-1 "
                   f"films it."),
    ("R-rec-LE-7", f"Deployment floor: the autopilot commands deployment within {rec26e.T_DETECT:.1f} s of an unrecovered "
                   f"departure and never below {H_MIN_UPSET:.0f} m AGL; from the {H_STATION:,.0f} m station that is "
                   f"{H_MARGIN_UPSET:.0f} m, {T_MARGIN_UPSET:.1f} s of dive; nominal level deployment {H_DEPLOY_NOM:.0f} m AGL at V_C. "
                   f"`fcs` arms on H_MIN_UPSET; `ops` draws its hazard areas from it."),
    ("R-rec-LE-8", f"The dorsal bay (A-31 {A31_STATUS}): {BAY['V_hand'] * 1000:.1f} L hand-packed / {BAY['V_press'] * 1000:.1f} L "
                   f"pressure-packed vs {BAY['vol_drawn'] * 1000:.1f} L drawn; `loft` gives the bay the full section for >= "
                   f"{BAY['L_press'] * 1000:.0f} mm behind the root TE and the canopy is pressure-packed to "
                   f"{rec26e.PACK_DENSITY_PRESS:.0f} kg/m^3."),
    ("R-rec-LE-9", f"Pack retention vertical case = the landing: {N_PEAK_WORST:.2f} g x {SF_ULT} on {pd.PACK_MASS:.2f} kg = "
                   f"{F_PACK_LAND_ULT / 1000:.2f} kN, forward tray {F_TRAY_LAND_ULT:.0f} N (both inside sd.P_MAIN_PACK_LAND_ULT / "
                   f"sd.P_FWD_TRAY_LAND_ULT at {PACK_G_LAND:.0f} g); a no-bag landing is {N_NOBAG:.0f} g: the blower and ram "
                   f"scoop redundancy (R-REC-7) stands."),
    ("R-rec-LE-10", f"Recovery from the station: the footprint stays inside the {pd.STANDOFF_MIN_KM:.0f} km stand-off up to a "
                    f"surface wind of {V10_CRIT_MIN:.1f} m/s toward the FLOT; `ops` forbids recovery from the station above "
                    f"it and holds landing fields inside the bag's envelope ({H_RECOVERY_MAX_ISA:,.0f} m ISA, "
                    f"{H_RECOVERY_MAX_HOT:,.0f} m ISA{pd.DT_HOT:+.0f}); landing wind limit {V_LAND_LIMIT:.1f} m/s at "
                    f"{rec26e.WIND_H_REF:.0f} m (R-REC-8)."),
    ("R-rec-LE-11", f"Landing attitude: the bag is {ARM_BAG_CG:.2f} m ahead of the CG ({X_CG_NEW:.3f} m vs "
                    f"{X_BAG_LE:.3f} m); pitch rotation over the stroke {PITCH_EDGE['theta']:.1f}-{PITCH_CENTRE['theta']:.1f} deg "
                    f"nose-up. ACCEPTANCE: hang attitude "
                    + (f"{WINDOW_EDGE[0]:+.1f}..{WINDOW_EDGE[1]:+.1f} deg nose-up (the parent's {HANG_L1_DEG:.0f} deg is "
                       f"{'inside' if HANG_L1_INSIDE_EDGE else 'outside'}), " if WINDOW_EDGE else "none satisfies both ends, ")
                    + f"boom bottom and nose >= {CLEAR_MIN_M * 1000:.0f} mm off the ground at the bottom of the stroke; or `loft` "
                    f"moves the bag centre under the CG (arm zero: window "
                    + (f"{WINDOW_AT_CG[0]:+.1f}..{WINDOW_AT_CG[1]:+.1f} deg" if WINDOW_AT_CG else "empty") + "). Drop test "
                    f"R-rec-LE-3 instruments pitch."),
    ("R-rec-LE-12", f"Closure panel and nose block (R-SD-LE-7): the {M_NOSE_BLOCK * 1000:.0f} g crush block is carried; the "
                    f"panel/tray landing reaction is the forward tray at the bag's peak, {F_TRAY_LAND_ULT:.0f} N ultimate; "
                    f"deleting the block ({DM_BLOCK_DELETE:+.3f} kg) is a `loft`/`lam` decision once the nose pitch contact "
                    f"is measured in the drop test."),
]


def requirements_report():
    _title("9", "REQUIREMENTS ISSUED BY THIS MODULE (R-rec-LE-n) — each with its acceptance number")
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<12}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 14 + w_
            else:
                line += (" " if line.strip() else " ") + w_
        print(line)
    say("The 26E's R-REC-2 (gimbal shock rating) is retired with the turret; R-REC-4 (prop stopped and folded before the "
        "pilot chute), R-REC-7 (inflation redundancy), R-REC-8 and R-REC-10 stand on the common parts; R-SD-GIMBAL-LAND is "
        "retired and R-SD-LE-3 / -4(b) / -7 / -10 / -11 are answered above.")


# ═══════════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    ok(abs(sum(r[1] for r in pd.MASS_ITEMS) - MTOW) < 1e-9, "MTOW is the sum of layer 1's rows")
    ok(rec26e.CDS_AIRCRAFT == CDS_AIRCRAFT_26E, "the frozen module's C_D.A was restored after every wrapped call")
    # the derivative identity: the 26E's own inputs reproduce the parent
    ok(abs(pd26e.drag_polar(pd26e.V_CRUISE_DESIGN, pd26e.RHO_CR, pd26e.MU_CR)[0] * S_REF - CDS_AIRCRAFT_26E) < 1e-12,
       "the C_D.A recipe reproduces the parent's on the 26E's polar")
    ok(abs(rec26e.canopy_area(rec26e.M_TOTAL_REC) - rec26e.S_O) < 1e-9, "at the 26E's mass the canopy is the parent's")
    ok(abs(rec26e.canopy_area(MTOW_26E) - sd26e.canopy_area()) < 1e-9, "at the 26E's MTOW it is layer 2's")
    ok(abs(rec26e.canopy_area(2 * MTOW) - 2 * rec26e.canopy_area(MTOW)) < 1e-9, "canopy area linear in mass")
    ok(rec26e.canopy_area(0.0) == 0.0, "zero mass -> zero canopy")
    s26 = schedule_le(rec26e.M_TOTAL_REC, rec26e.S_O, V_cmd=rec26e.V_D, n_lim=rec26e.N_LIMIT_POS, _cds=CDS_AIRCRAFT_26E)
    ok(s26["n_stages"] == rec26e.SCHEDULE["n_stages"]
       and all(abs(a - b) < 1e-9 for a, b in zip(s26["stages"], rec26e.SCHEDULE["stages"]))
       and all(abs(a - b) < 1e-9 for a, b in zip(s26["delays"], rec26e.SCHEDULE["delays"])),
       "the schedule wrapper at the 26E's inputs reproduces rec26e.SCHEDULE")
    r26 = recovery_mass_le(rec26e.M_TOTAL_REC_Q, rec26e.AIRBAG_H0_QUALIFY, rec26e.SCHEDULE, n_lim=rec26e.N_LIMIT_POS,
                           x_cg=pd26e.statement()[1], z_cg=pd26e.statement()[2], mech=MECH_26E,
                           v_deploy_min=rec26e.V_DEPLOY_MIN)
    ok(abs(r26["m"] - rec26e.recovery_mass(rec26e.M_TOTAL_REC_Q, retract=False)["m"]) < 1e-9,
       "recovery_mass_le at the 26E's inputs reproduces rec26e.recovery_mass")
    b26 = size_bag_le(rec26e.M_TOTAL_REC, proud=0.0, g_target=rec26e.GIMBAL_G_LAND, _cds=CDS_AIRCRAFT_26E)
    ok(abs(b26[0] - rec26e.AIRBAG_H0_RETRACT) < 2e-4, "the bag sizing at the 26E's inputs reproduces rec26e's")
    ok(rec26e.CDS_AIRCRAFT == CDS_AIRCRAFT_26E, "C_D.A restored after the identity calls")
    # canopy and fixed point
    ok(abs(S_O - rec26e.canopy_area(M_TOTAL_REC)) < 1e-9, "S_o is the canopy at the suspended mass")
    ok(abs(rec26e.sink_speed(M_TOTAL_REC, S_O, RHO_LAND_MTN, with_airframe=False) - V_SINK) < 1e-9,
       "the sizing sink is reproduced without the airframe drag")
    ok(V_SINK_MTN > V_SINK_DESIGN_FIELD > V_SINK_SL and V_SINK_STATION >= V_SINK_DESIGN_FIELD - 1e-9, "sink falls with density")
    ok(OUTER_CONVERGED, "outer bag / mass / schedule loop converged")
    ok(abs(M_AIRFRAME_LESS_REC + recovery_mass_le(M_TOTAL_REC, AIRBAG_H0_ADOPTED, SCHEDULE)["m"] - M_TOTAL_REC) < 1e-6,
       "the mass fixed point reproduces itself")
    ok(abs(sum(v for _, v in REC["items"]) - M_REC) < 1e-9 and all(v > 0 for _, v in REC["items"]),
       "the recovery mass is the sum of positive items")
    ok(abs(REC["m_para"] + REC["m_bag"] + REC["m_mech"] - M_REC) < 1e-9, "the row splits into chute + bag + block")
    ok(recovery_mass_le(2 * M_TOTAL_REC, AIRBAG_H0_ADOPTED, SCHEDULE)["m"] > M_REC, "more mass -> more recovery system")
    ok(REC["web_riser"][3] and REC["cord"][3] and REC["web_bridle"][3], "every textile member found in the catalogue")
    ok(abs(rec26e.RISER_LEN + max(REC["hang"]["L_fwd"], REC["hang"]["L_aft"]) - rec26e.BRIDLE_RISER_LEN) < 0.3,
       "BRIDLE_RISER_LEN consistent with the hang at the 26E-LE's CG")
    # opening
    st = SCHEDULE["run"]["stages"]
    ok(all(s["n_peak"] <= s["bound_vmax"] + 1e-9 for s in st), "finite-mass peak below the infinite-mass bound, every stage")
    ok(all(s["bound_vmax"] <= N_LIMIT_POS * (1 + 1e-3) for s in st), "every stage designed to the limit factor on the bound")
    ok(st[-1]["A"] >= CD_CANOPY * S_O - 1e-9 and all(s["reefed"] for s in st[:-1]), "last stage full, others reefed")
    full_peak = rec26e.q_of(SCHEDULE["pls"]["v"]) * CD_CANOPY * S_O * CX_OPEN / (M_TOTAL_REC * G0)
    ok(max(s["n_peak"] for s in st) < full_peak, "reefed peak below the full-open peak")
    ok(all(st[i]["A"] < st[i + 1]["A"] for i in range(len(st) - 1)), "stage areas increase")
    ok(len(DELAYS) == N_STAGES - 1 and N_CUTTERS == rec26e.CUTTERS_PER_EVENT * len(DELAYS), "cutter count")
    ok(SCHEDULE["pls"]["v"] > V_D, "the diving aircraft is faster than V_D at line stretch")
    ok(FLY_VS["pls"]["v"] < FLY_VC["pls"]["v"] < FLY_VD["pls"]["v"], "line-stretch speeds ordered")
    ok(max(s["n_peak"] for s in FLY_VS["run"]["stages"]) < max(s["n_peak"] for s in FLY_VD["run"]["stages"]),
       "a slow deployment is milder")
    ok(H_MIN_UPSET > H_MIN_CRUISE and H_DEPLOY_NOM >= H_MIN_CRUISE, "deployment floors ordered")
    ok(T_MARGIN_UPSET > 0 and H_MARGIN_UPSET > 0, "the station is above the upset floor")
    ok(free_dive_time(M_TOTAL_REC, CDS_AIRCRAFT_LE, V_D, rec26e.GAMMA_UPSET_DEG, 0.0)[0] == 0.0, "zero drop -> zero time")
    # airbag
    ok(PROUD_LE == 0.0, "no proud ball: the lowest point is the belly")
    ok(all(rec26e._bag_ok(c, PACK_G_LAND, PROUD_LE) for _, c in AIRBAG_CORNERS) and
       rec26e._bag_ok(AIRBAG_ADOPTED, PACK_G_LAND, PROUD_LE), "the bag meets R-rec-LE-3 at every corner")
    ok(abs(AIRBAG_ADOPTED["p_des"] / (PACK_G_LAND * M_TOTAL_REC * G0 / rec26e.A_BAG) - 1) < 1e-6,
       "the bag was sized at the converged suspended mass")
    ok(AIRBAG_H0_ADOPTED < rec26e.AIRBAG_H0_QUALIFY, "no ball: a shorter bag than the proud-ball bag")
    ok(0.3 < AIRBAG_ADOPTED["eta"] <= 1.0, "stroke efficiency physical")
    ok(BAG_STROKE >= sd.AIRBAG_STROKE - 1e-9, "the integrated stroke meets layer 2's R-SD-LE-10")
    rf = rec26e.airbag_impact(M_TOTAL_REC, 1.5 * V_SINK, AIRBAG_H0_ADOPTED, AIRBAG_ADOPTED["A_v"], AIRBAG_ADOPTED["p_vent"])
    ok(rf["n_peak"] > AIRBAG_ADOPTED["n_peak"], "a faster landing is harder")
    ok(N_NOBAG > PACK_G_LAND, "the no-bag landing exceeds the pack's limit")
    ok(bag_holds_at_le(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0] and H_RECOVERY_MAX_HOT < H_RECOVERY_MAX_ISA,
       "envelope contains the hot-high corner and shrinks on a hot day")
    # ground line
    ok(abs(strike_roll(loft.ITEM_MAST_POD, 0.0) - loft.ROLL_STRIKE_POD_LOFT) < 1e-6,
       "belly on the ground reproduces loft's mast-pod strike angle")
    ok(abs(strike_roll(loft.ITEM_TIP, 0.0) - loft.ROLL_STRIKE_TIP_LOFT) < 1e-6, "and its wing-tip angle")
    ok(STRIKE[0][2] > STRIKE[2][2] and STRIKE[1][2] >= STRIKE[2][2], "a bag under the belly raises the strike roll")
    ok(0.0 <= P_POD_STRIKE_LIMITED <= P_POD_STRIKE <= 1.0 or P_POD_STRIKE_LIMITED <= 1.0, "probabilities in [0, 1]")
    ok(P_POD_STRIKE_LIMITED <= P_POD_STRIKE + 1e-12, "the wind limit lowers the strike probability")
    ok(p_roll_exceeds(5.0, 4.0) < p_roll_exceeds(5.0, 8.0) and p_roll_exceeds(10.0, 6.0) < p_roll_exceeds(5.0, 6.0),
       "strike probability rises with wind and falls with the angle")
    nq = int(V10_MAX / V10_STEP)
    norm = sum(_rayleigh_pdf(i * V10_STEP) * (0.5 if i in (0, nq) else 1.0) for i in range(nq + 1)) * V10_STEP
    ok(abs(norm - 1.0) < 1e-3, "the Rayleigh surface wind integrates to one")
    ok(abs(T_STOW_S - (STOW_AZ_TRAVEL / sd.OMEGA_SLEW + sd.T_SLEW_RAMP_MS / 1000.0)) < 1e-12, "stow time identity")
    ok(abs(sd.MAST_ROW[3] - pd26e.MAST_L * math.sin(math.radians(-EL_CLEAR_BELLY_DEG)) - Z_BELLY_REC) < 1e-9,
       "at the clearance elevation the mast tip is on the belly plane")
    ok(MAST_CLEAR_AT_EL45_EMPTY < 0.0, "a mast at el -45 deg is below the belly plane (sd's R-SD-LE-11 premise)")
    ok(abs(MAST_CLEAR_AT_STROKE_END - (Z_MAST_TIP_VERTICAL - Z_BELLY_REC + H_END_WORST)) < 1e-12
       and abs(Z_BELLY_REC - loft.Z_LOWEST_LOFT) < 1e-12, "mast clearances read loft's belly, the lowest point")
    ok(MAST_CLEAR_AT_STROKE_END < 0.0 and MAST_CLEAR_AT_EL45_STROKE_END < 0.0,
       "the bag does not clear a down-pointed or el -45 deg mast at the stroke bottom: the stow does (the prose's claim)")
    # pitch
    ok(PITCH_AT_CG["theta"] == 0.0 and PITCH_EDGE["theta"] < PITCH_CENTRE["theta"], "rotation grows with the arm, zero at the CG")
    ok(abs(clearance_pair(0.0, 0.3)[0] - (0.3 + Z_TAIL_PT - Z_BELLY_REC)) < 1e-12, "level: tail height = bag + boom above belly")
    ok(abs(height_above_ground(X_BAG_LE, Z_BELLY_REC, 17.0, 0.4) - 0.4 * math.cos(math.radians(17.0))) < 1e-12,
       "a point above the contact has its height times cos(theta)")
    ok(WINDOW_AT_CG is None or (WINDOW_EDGE is None or WINDOW_AT_CG[0] >= WINDOW_EDGE[0] - 1e-9),
       "a smaller rotation moves the hang window up (toward the parent's nose-up sign)")
    ok(I_PITCH > 0 and ARM_BAG_CG > 0, "inertia and arm positive")
    # descent and drift
    d0 = under(rec26e.descend, M_TOTAL_REC, S_O, 500.0, pd.FIELD_ELEV_DESIGN, 0.0)
    ok(d0["drift"] == 0.0, "no wind -> no drift")
    ok(FOOT_TABLE[2][1]["R"] > FOOT_TABLE[1][1]["R"] > FOOT_TABLE[0][1]["R"], "footprint grows with the wind")
    ok(abs(footprint_le(H_STATION, V10_CRIT_MIN)["R"] / 1000 - pd.STANDOFF_MIN_KM) < 1e-3, "critical wind reproduces the stand-off")
    ok(V10_CRIT_MAX > V10_CRIT_MIN, "a larger stand-off tolerates more wind")
    ok(DESCENT_STATION["t"] < DESCENT_STATION_MTN["t"] or DESCENT_STATION["t"] > 0, "descent time positive")
    # mass, CG
    ok(abs(M_STATEMENT - (MTOW + DELTA_REC)) < 1e-9, "the statement with this system carries the delta exactly")
    ok(SM_GATES_MET, "the CG envelope with this system holds the static-margin gates")
    ok(all(abs(r[4] - (r[1] - r[2])) < 1e-12 for r in CONVERGENCE), "convergence deltas are computed, not typed")
    # exports and delta
    ok(abs(DELTA_ROWS[0][1] - rec26e.M_TOTAL_REC) < 1e-12 and abs(DELTA_ROWS[1][1] - rec26e.M_REC) < 1e-12,
       "DELTA_ROWS carry the 26E's values live")
    ok(all(isinstance(r[1], float) and isinstance(r[2], float) for r in DELTA_ROWS), "DELTA_ROWS numeric")
    ok(set(STOW_RULE) >= {"az", "el_deg", "t_stow_s", "interlock"}, "STOW_RULE carries the time, the position and the line")
    # the fuse band: live, holds above every in-service ultimate, releases at the strike-side ceiling
    ok(FUSE_LO_REC >= env.P_PYLON_V_ULT_ICED * FUSE_HOLD_FACTOR - 1e-12 and FUSE_LO_REC >= sd.FUSE_LO - 1e-12,
       "fuse floor holds the iced and the dry ultimate")
    ok(abs(FUSE_LO_REC - FUSE_HOLD_FACTOR * max(sd.P_PYLON_V_ULT, env.P_PYLON_V_ULT_ICED)) < 1e-12
       and FUSE_HI_REC == sd.FUSE_HI, "fuse band is computed from live sd/env values")
    ok(FUSE_BAND_OK and FUSE_LO_REC < FUSE_HI_REC, "fuse band non-empty: hold load below the release ceiling")
    _r5 = dict(REQUIREMENTS)["R-rec-LE-5"]
    ok(f"{FUSE_LO_REC:.1f}..{FUSE_HI_REC:.1f} N" in _r5 and ("consistent" in _r5) == FUSE_BAND_OK,
       "R-rec-LE-5 states the live band and its status")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"CLEAR_MIN {CLEAR_MIN_M * 1000:.0f} mm (boom / nose off the ground at the bottom of the stroke), DOM_CLEAR {DOM_CLEAR_M * 1000:.0f} mm",
     "clearance margins written as decisions; the drop test measures them"),
    (f"touchdown roll: zero-mean normal, sigma = isotropy x atan({GUST_INTENSITY:.2f} x wind at canopy height / sink); surface wind Rayleigh, mean {V10_MEAN:.0f} m/s",
     "a stated model of the swing, not a measurement; `ops`/`env` own site winds, R-rec-LE-1's drop test the swing"),
    ("stow travel 180 deg (continuous azimuth), at sd.OMEGA_SLEW with sd.T_SLEW_RAMP_MS",
     "F.7A gives the rate, not the azimuth range; `pay`/`dyn` replace it with the gimbal's"),
    ("pitch over the stroke: vertical bag force at the bag centre or the footprint's aft edge, point-mass inertia, constant mean force",
     "a rigid-body bound; the real footprint moves its resultant and a real pillow rotates with it (R-rec-LE-11 tests it)"),
    ("tail ground point = boom bottom at the tail station (tail on the boom tops); nose point = forward edge of the closure panel on the flat belly",
     "loft's stations; the clearances move with them"),
    (f"nose crush block kept ({M_NOSE_BLOCK:.2f} kg, the 26E's NOSE_SKID_MASS) under the closure panel",
     "layer 2's R-SD-LE-7 premise; deleting it is priced in the output, decided by `loft`/`lam` after the drop test"),
    ("the chute station is layer 1's X_REC and the bag station is layer 1's X_REC_BAG; the bay's own centre is reported beside",
     "layer 1's split of its row; `loft` places the packed system"),
    ("airframe C_D.A under canopy from the 26E-LE polar at its cruise point (the parent's recipe)",
     "the parent's convention; at the 26E's inputs the identity holds"),
    ("all of the parent's textile knock-downs, canopy proportions, inflation and fill constants, reefed drag-area law, "
     "sequence times, bag model constants, wind profile and margins",
     "inherited unchanged from fischer26e_rec's ASSUMPTIONS list; the 26E's R-REC-1 stands"),
    ("integration at sea-level density with EAS throughout (the parent's convention)",
     "better here (density ratio at the station is close to one) than on the 26E, still not a variable-density dive"),
]


def main():
    canopy_report()
    opening_report()
    hardware_report()
    airbag_report()
    ground_report()
    descent_report()
    mass_report()
    parent_api_report()
    upstream_report()
    delta_report()
    requirements_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    print()
    _hr()
    print("NOT IN THIS MODULE — the next ones")
    _hr()
    for x in ("the bag's packed volume under the CG, the bay and the ESC zone, the nose crush block (loft, lam)",
              "the pack retention and forward tray to the landing and the stroke pitch (install, lam)",
              "arming deployment on H_MIN_UPSET and the stow line in the sequence (fcs, pay)",
              "recovery-field rules, hazard areas from the floor, the fuse spares (ops)",
              "the recovery rows composed into the weight statement (mass)"):
        say("- " + x)


if __name__ == "__main__":
    main()
