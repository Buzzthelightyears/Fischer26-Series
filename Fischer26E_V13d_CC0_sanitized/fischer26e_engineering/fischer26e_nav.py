#!/usr/bin/env python3
"""
Fischer 26E — NAVIGATION AND CONTROL UNDER DENIAL, LAYER 3 (`nav`)
==================================================================

Revision 8 (operator direction 2026-11-01). The 26E is a flying mast along a
front where satellite navigation is jammed as a matter of routine and both of
its links are jammed in episodes. `fcs` section 8 treats a loss of GNSS as a
15-minute contingency that ends in a return home; `isr` section 10 budgets the
geolocation on an L1+SBAS fix; `relay` spaces the mesh on a node that is where
it says it is. None of that holds where the aircraft is going. This module
makes denial the DESIGN CASE and computes what the aircraft can still do.

WHAT THIS IS
------------
* 1. The denial baseline: GNSS absent for the whole sortie, links absent in
  episodes, stated as requirements (R-NAV-1, R-NAV-2).
* 2. Unaided dead reckoning over the sortie: `fcs`'s velocity error integrated
  to the station's end, and what it does to the relay orbit and the mapping.
* 3. The denied-mode chains, each as an error model with its ASSUMED inputs
  named: (a) visual-inertial odometry with loop closure on the station orbit,
  (b) terrain/image-referenced fixes with the MWIR turret against a
  georeferenced reference, (c) GNSS under jamming with and without a controlled
  reception-pattern antenna (J/S against jammer power and stand-off),
  (d) the heading reference each chain rests on.
* 4. Geolocation re-budgeted: `isr.geo_budget` with the GNSS term replaced by
  each chain's position error; CEP50/CEP90 at nadir and 45 deg.
* 5. The mesh with a navigation error: the ground radius a node can promise
  shrinks by its own position error, and the spacing and fleet follow.
* 6. The link-denied policy. Operator decision 2026-11-01: a return to home
  reveals the launch team, so there is no RTL. The aircraft continues its
  planned mission autonomously through any link outage and recovers at a
  pre-planned RALLY point at a stand-off from the launch site. The energy
  the rally transit costs, the station time it buys back against `ardu`'s
  600 s RTL allowance, and the recovery-zone size under each chain.
* 7. The Starlink Mini's own dependence on GNSS and on the provider's
  geofence, as requirements (the terminal's behaviour is not published).
* 8. The ArduPilot mapping: the parameters `ardu` must write for the policy
  (failsafe actions, rally, the external-navigation EKF sources).

WHAT THIS IS NOT
----------------
Not a threat assessment and not an EW study: jammer powers appear only as
the independent variable of a J/S table. Not a VIO or image-matching
algorithm: the chains are error models with class figures, every one of them
labelled ASSUMED, and each ends in a REQUIREMENT that names the flight test
that replaces it. Not flight software: the ArduPilot parameters in section 8
are a mapping that `ardu` writes and SITL flies; nothing here is flight-cleared.

METHOD AND SOURCES
------------------
Dead reckoning: `fcs.DR` (wind change, TAS, heading, ASSUMED there), integrated
linearly in time (a random-walk-in-velocity model would grow as t^1.5 for the
heading part; linear is the conservative envelope for a wind step).
VIO: drift as a fraction of distance flown, reset by loop closure once per
orbit (ASSUMED class figures for a monocular-inertial pipeline at this
altitude; the station orbit is a closed loop every lap, which is the one
geometry where loop closure is guaranteed).
Image-referenced fixes: reference accuracy (orthoimage CE90 of a commercial
basemap, converted to 1-sigma), matching residual in pixels of `isr`'s GSD,
attitude and AGL terms from `isr.geo_budget`'s own class figures; between
fixes the error grows at `fcs`'s DR rate with the wind re-estimated.
J/S: free-space path loss at L1 (1,575.42 MHz, ICD-GPS-200), the specified
minimum received C/A power -158.5 dBW (ICD-GPS-200 Table 3-V), a tracking
threshold J/S for a modern receiver and a CRPA null depth, both ASSUMED
class figures. Rally transit: `ops.transit_power` at `ops.V_BR` (best range),
the same model `ops` 3b uses. Recovery footprint: `rec.footprint`.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_fcs as fcs
import fischer26e_isr as isr
import fischer26e_sys as sysm
import fischer26e_relay as relay
import fischer26e_ops as ops
import fischer26e_rec as rec

G0 = pd.G0
MTOW = pd.MTOW
S_PER_H = 3600.0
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


# ───────────────────────────────────────────── 1. the denial baseline
# The theatre as the operator states it (2026-11-01): satellite navigation is
# denied along the front as a routine condition, not an incident; the mesh
# radio and the C2 link are jammed in episodes. Durations are the operator's
# to state (R-NAV-2); the sortie is the package's.
T_SORTIE_S = pd.MISSION["t_climb"] + pd.T_ONSTATION_REQ * S_PER_H + pd.MISSION["t_desc"]   # s, climb + station + glide
T_STATION_S = pd.T_ONSTATION_REQ * S_PER_H
T_LINK_OUTAGE_DESIGN_S = 20.0 * S_PER_MIN   # s, the link outage the policy must ride through — ASSUMED
#                                              (a jamming episode; the operator states the real one, R-NAV-2)

V_TAS = pd.V_CRUISE_DESIGN                  # m/s, station TAS (layer 1, R-PD-VC)
ORBIT_BANK_DEG = sysm.ORBIT_BANK_DEG        # deg, the station orbit `sys` carries (ASSUMED there)
R_ORBIT_M = V_TAS ** 2 / (G0 * math.tan(ORBIT_BANK_DEG * DEG))      # m, the station orbit radius
T_LAP_S = 2.0 * math.pi * R_ORBIT_M / V_TAS                         # s, one lap
LAPS_ON_STATION = T_STATION_S / T_LAP_S
D_STATION_M = V_TAS * T_STATION_S                                   # m flown on station


# ───────────────────────────────────────────── 2. unaided dead reckoning
SIGMA_V_DR = fcs.DR["sigma_v"]              # m/s, 1-sigma velocity error of the unaided DR (fcs section 8)
T_DR_CASES = (5.0 * S_PER_MIN, 15.0 * S_PER_MIN, 30.0 * S_PER_MIN, T_STATION_S, T_SORTIE_S)


def dr_sigma(t_s):
    """Position 1-sigma (m) after t_s of unaided dead reckoning (fcs's rate, linear)."""
    return SIGMA_V_DR * t_s


DR_SIGMA_STATION_M = dr_sigma(T_STATION_S)
DR_SIGMA_SORTIE_M = dr_sigma(T_SORTIE_S)
DR_SIGMA_OUTAGE_M = dr_sigma(T_LINK_OUTAGE_DESIGN_S)


# ───────────────────────────────────────────── 3. the denied-mode chains
# 3a. visual-inertial odometry (VIO) with loop closure on the orbit.
# A monocular-inertial pipeline (the `sys` BOM names ORB-SLAM3 on the Jetson)
# accumulates position error as a fraction of distance flown; closing a loop
# resets the error to the closure's own residual. The station orbit is a closed
# loop every lap. In the climb and the transit there is no loop to close.
VIO_DRIFT_FRAC = 0.01       # position drift / distance flown, open loop — ASSUMED (class figure
#                              for monocular-inertial odometry on a nadir camera; 0.5-2% in the literature)
VIO_CLOSURE_FRAC = 0.3      # error left after a loop closure, as a fraction of the lap's drift — ASSUMED
VIO_MIN_GSD_M = 1.0         # m, the camera GSD the pipeline is budgeted on — ASSUMED (a nadir EO camera
#                              or the EO channel of the turret at wide field; the MWIR at night, see R-NAV-4)


def vio_sigma(d_flown_m, closed=False):
    """Position 1-sigma (m) after d_flown_m of odometry; `closed` = the loop
    was just closed (the orbit lap), so only the closure residual remains."""
    drift = VIO_DRIFT_FRAC * d_flown_m
    return VIO_CLOSURE_FRAC * drift if closed else drift


VIO_SIGMA_LAP_OPEN_M = vio_sigma(2.0 * math.pi * R_ORBIT_M)          # worst point of a lap, before closure
VIO_SIGMA_LAP_CLOSED_M = vio_sigma(2.0 * math.pi * R_ORBIT_M, True)  # just after closure
VIO_SIGMA_CLIMB_M = vio_sigma(V_TAS * pd.MISSION["t_climb"])         # the climb, no loop (an upper bound:
#                                                                        the climb is flown in a loiter over
#                                                                        the field, which also closes)
# VIO is RELATIVE navigation: on station its loop closure bounds the drift
# within the orbit, but the orbit's own absolute position is the anchor (the
# surveyed launch site) plus everything accumulated since with no loop to
# close: the climb and the transit to the station. The station error is the
# anchor error and the lap's open-loop drift, root-sum-squared.
VIO_SIGMA_STATION_M = math.sqrt(VIO_SIGMA_CLIMB_M ** 2 + VIO_SIGMA_LAP_OPEN_M ** 2)   # 1-sigma, worst point of a lap

# 3b. image-referenced fixes with the turret against a georeferenced reference
REF_CE90_M = 5.0            # m, CE90 of a commercial orthoimage basemap — ASSUMED (class: 3-5 m CE90 for
#                              the common 0.3-0.5 m commercial basemaps; a national ortho is 0.5-1 m)
CE90_TO_SIGMA = 1.0 / 2.146 # CE90 -> 1-sigma per axis for a circular normal (sqrt(-2 ln 0.1) = 2.146)
MATCH_RESIDUAL_PX = 1.0     # px, image-to-reference registration residual — ASSUMED (sub-pixel is achievable
#                              in daylight EO; cross-spectral MWIR-to-EO is worse, R-NAV-4 measures it)
T_FIX_CASES_S = (1.0, 10.0, 60.0, 300.0)   # s between fixes
GSD_FIX_M = isr.GSD_MWIR_85                # m, the turret's wide-field MWIR GSD at nadir (isr)
SIGMA_WIND_REFIX = fcs.SIGMA_WIND_DR / 3.0  # m/s, the wind error once a fix stream re-estimates it — ASSUMED
#                                             (fcs's 1.5 m/s is the change over an UNAIDED leg)
SIGMA_V_AIDED = math.sqrt(SIGMA_WIND_REFIX ** 2 + (fcs.SIGMA_TAS_FRAC * V_TAS) ** 2
                          + (V_TAS * fcs.SIGMA_HDG_MAG_DEG * DEG) ** 2)     # m/s, DR velocity error between fixes


def fix_sigma(gsd_m=GSD_FIX_M, look_deg=0.0, h=pd.H_AGL_DESIGN):
    """1-sigma (m, per axis) of one image-referenced fix: reference, matching,
    attitude (isr's class figures) and AGL, root-sum-squared."""
    e = (math.sqrt(isr.GEO_ATT_PITCH_ROLL ** 2 + isr.GEO_ENCODER ** 2 + isr.GEO_BORESIGHT ** 2)) * DEG
    th = look_deg * DEG
    s_ref = REF_CE90_M * CE90_TO_SIGMA
    s_match = MATCH_RESIDUAL_PX * gsd_m
    s_att = h * e / math.cos(th) ** 2
    s_agl = math.tan(th) * isr.AGL_SIGMA_BARO
    return math.sqrt(s_ref ** 2 + s_match ** 2 + s_att ** 2 + s_agl ** 2), dict(
        reference=s_ref, matching=s_match, attitude=s_att, agl=s_agl)


FIX_SIGMA_M, FIX_PARTS = fix_sigma()


def aided_sigma(dt_fix_s, s_fix=FIX_SIGMA_M):
    """Mean 1-sigma over a fix interval: the fix's own error plus the DR growth
    to the middle of the interval (the error is a sawtooth; its RMS over the
    interval is taken at the mid-point)."""
    return math.sqrt(s_fix ** 2 + (SIGMA_V_AIDED * dt_fix_s / 2.0) ** 2)


AIDED = [(dt, aided_sigma(dt)) for dt in T_FIX_CASES_S]
TRN_DESIGN_DT_S = 10.0      # s, the fix interval the chain is budgeted at — ASSUMED (one match per
#                              10 s is a modest load for the Jetson at this GSD; R-NAV-4 measures it)
TRN_SIGMA_M = aided_sigma(TRN_DESIGN_DT_S)

# 3c. GNSS under jamming: J/S at the antenna, with and without a CRPA
F_L1_HZ = 1575.42e6         # Hz, GPS L1 — CITED (ICD-GPS-200)
S_MIN_DBW = -158.5          # dBW, minimum received C/A power at a 3 dBi linear antenna — CITED (ICD-GPS-200 Table 3-V)
JS_TRACK_DB = 40.0          # dB, J/S at which a modern receiver still tracks C/A code (narrowband) — ASSUMED
#                              (class figure; 30-45 dB depending on the receiver and the jammer waveform)
CRPA_NULL_DB = 30.0         # dB, null depth of a 4-element CRPA on one jammer — ASSUMED class figure
CRPA_ELEMENTS = 4           # a 4-element array nulls up to 3 jammers (N-1) — the antenna class ASSUMED
G_RX_L1_DBI = 0.0           # dBi, the aircraft's L1 antenna toward a ground jammer at a low elevation — ASSUMED
JAMMER_ERP_W = (1.0, 10.0, 100.0, 1000.0)      # W, the independent variable of the table
JAMMER_RANGES_KM = (5.0, 10.0, 30.0, 100.0)    # km, slant range to the jammer


def fspl_db(d_m, f_hz=F_L1_HZ):
    """Free-space path loss, dB."""
    return 20.0 * math.log10(d_m) + 20.0 * math.log10(f_hz) + 20.0 * math.log10(4.0 * math.pi / sysm.C_LIGHT)


def js_db(erp_w, d_m):
    """Jammer-to-signal ratio (dB) at the aircraft's antenna, free space, line of sight."""
    j_dbw = 10.0 * math.log10(erp_w) - fspl_db(d_m) + G_RX_L1_DBI
    return j_dbw - S_MIN_DBW


def jammer_standoff_m(erp_w, tolerated_js_db):
    """Range (m) at which J/S falls to the tolerated value: closer, the receiver loses track."""
    # J/S = 10 log ERP - FSPL(d) + G - S_min = tolerated  ->  FSPL(d) = 10 log ERP + G - S_min - tolerated
    fspl = 10.0 * math.log10(erp_w) + G_RX_L1_DBI - S_MIN_DBW - tolerated_js_db
    return 10.0 ** ((fspl - 20.0 * math.log10(F_L1_HZ) - 20.0 * math.log10(4.0 * math.pi / sysm.C_LIGHT)) / 20.0)


JS_TABLE = [(erp, [js_db(erp, d * 1e3) for d in JAMMER_RANGES_KM]) for erp in JAMMER_ERP_W]
STANDOFF_BARE_M = {erp: jammer_standoff_m(erp, JS_TRACK_DB) for erp in JAMMER_ERP_W}
STANDOFF_CRPA_M = {erp: jammer_standoff_m(erp, JS_TRACK_DB + CRPA_NULL_DB) for erp in JAMMER_ERP_W}
LOS_TO_GROUND_JAMMER_M = sysm.radio_horizon_m(pd.H_AGL_DESIGN, 2.0)   # m, a jammer at 2 m is in view to the horizon

# 3d. the heading reference every chain rests on
SIGMA_HDG_MAG_DEG = fcs.SIGMA_HDG_MAG_DEG    # deg, fcs's magnetometer heading (ASSUMED there)
HDG_CROSSTRACK_PER_KM_M = 1000.0 * SIGMA_HDG_MAG_DEG * DEG   # m of cross-track per km flown on heading alone


# ───────────────────────────────────────────── 4. geolocation re-budgeted
LOOKS_DEG = (0.0, 45.0)
CHAINS = [
    ("GNSS L1+SBAS (isr's baseline)", isr.GEO_GNSS_H),
    (f"unaided DR, {T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min", DR_SIGMA_OUTAGE_M),
    (f"unaided DR, {pd.T_ONSTATION_REQ:.1f} h station", DR_SIGMA_STATION_M),
    ("VIO, orbit loop closed each lap", VIO_SIGMA_STATION_M),
    (f"image-referenced fix every {TRN_DESIGN_DT_S:.0f} s", TRN_SIGMA_M),
]


def geo_with_nav(look_deg, gsd_m, s_nav_m):
    """isr.geo_budget with the GNSS horizontal term replaced by the chain's
    position error; AGL from baro-DEM (no GNSS height)."""
    sx, sy, px, py = isr.geo_budget(look_deg, gsd_m, agl_mode="baro")
    px = dict(px)
    py = dict(py)
    px["GNSS horizontal"] = s_nav_m
    py["GNSS horizontal"] = s_nav_m
    sx = math.sqrt(sum(v * v for v in px.values()))
    sy = math.sqrt(sum(v * v for v in py.values()))
    return sx, sy, isr.cep_numeric(sx, sy, 0.5), isr.cep_numeric(sx, sy, 0.9)


GEO = {(name, look): geo_with_nav(look, isr.GSD_MWIR_300, s) for name, s in CHAINS for look in LOOKS_DEG}
GEO_CEP50_GNSS_NADIR = GEO[(CHAINS[0][0], 0.0)][2]
GEO_CEP50_DR_STATION_NADIR = GEO[(CHAINS[2][0], 0.0)][2]
GEO_CEP50_TRN_NADIR = GEO[(CHAINS[4][0], 0.0)][2]
GEO_CEP50_VIO_NADIR = GEO[(CHAINS[3][0], 0.0)][2]


# ───────────────────────────────────────────── 5. the mesh with a navigation error
K_SIGMA_MESH = 2.0          # the mesh is spaced on the 2-sigma position error — ASSUMED design rule
RADIO = sysm.RADIO_BASELINE
R_GND_M = relay.MESH_T[RADIO][0]["r_gnd"]          # m, the node's ground radius at the base rate (relay)
A2A_M = relay.MESH_T[RADIO][0]["a2a"]


def mesh_with_error(eps_m, r_gnd=R_GND_M, a2a=A2A_M):
    """relay.mesh_row's spacing rule on a ground radius shortened by the node's
    own position error eps_m (the node promises a disk it can only centre to
    eps): the design spacing, nodes and aircraft per 100 km of front."""
    r = r_gnd - eps_m
    depth_req = relay.MESH_DEPTH_FRAC_N1 * r_gnd            # the forward reach promised across a lost node's gap
    # (i) the ground promise: sqrt(r_eff^2 - s^2) >= depth_req
    s_gnd = math.sqrt(r * r - depth_req ** 2) if r > depth_req else 0.0
    # (ii) the lost node's neighbours must still hear each other: two spacings plus the
    #      two nodes' independent errors (sqrt 2 x eps) inside the air-to-air hop
    s_a2a = (a2a - math.sqrt(2.0) * eps_m) / 2.0
    s_design = max(0.0, min(s_gnd, s_a2a))
    if s_design <= 0.0:
        return dict(eps=eps_m, r_eff=max(0.0, r), s_design=0.0, nodes=None, aircraft=None, binds="none")
    nodes = math.ceil(relay.FRONT_REF_M / s_design) + 1
    return dict(eps=eps_m, r_eff=r, s_design=s_design, nodes=nodes, aircraft=nodes * ops.N_AC_FLEET,
                binds="air-to-air" if s_a2a < s_gnd else "ground reach")


MESH_NAV = [(name, s, mesh_with_error(K_SIGMA_MESH * s)) for name, s in CHAINS]
MESH_BASE = mesh_with_error(0.0)
FLEET_GNSS = MESH_NAV[0][2]["aircraft"]
FLEET_DR_STATION = MESH_NAV[2][2]["aircraft"]
FLEET_TRN = MESH_NAV[4][2]["aircraft"]
FLEET_VIO = MESH_NAV[3][2]["aircraft"]


# ───────────────────────────────────────────── 6. the link-denied policy: no RTL
# Operator decision 2026-11-01: a return to the launch site under a link
# failsafe tells an observer where the launch team is. The aircraft therefore
# (i) continues its planned mission autonomously through a link outage, and
# (ii) ends every sortie, nominal or degraded, at a pre-planned RALLY point at
# a stand-off from the launch site, chosen per sortie. Nothing the aircraft
# does on its own leads it to the launch site.
RALLY_STANDOFF_M = 10.0e3   # m, rally point to LAUNCH SITE — ASSUMED design value (the operator sets it per
#                              sortie, R-NAV-7); it is what the policy protects, not what the transit costs
RALLY_RANGE_DESIGN_M = 30.0e3   # m, STATION to rally point, the leg the aircraft flies — ASSUMED design value
#                                  (the station's own stand-off behind the line is R-RELAY-8's); the table runs 0-60 km
RALLY_CASES_M = (0.0, 10.0e3, 20.0e3, 30.0e3, 40.0e3, 60.0e3)
SIGMA_DESC_MEAN = 0.5 * (pd.SIGMA_CR + 1.0)       # mean density ratio of the glide, station to the design field (ISA)
V_DESC_TAS_MEAN = pd.MISSION["V_desc"] / math.sqrt(SIGMA_DESC_MEAN)   # m/s TAS, the glide at V_Cmax EAS (pd.descent_glide)
W_TRANSIT_CASES = ops.W_TRANSIT          # m/s, ops's head/tail wind cases (0, 5, 10)
V_BR = ops.V_BR                          # m/s TAS, ops's best-range speed at the station altitude
P_TRANSIT_W = ops.transit_power(V_BR)    # W at the pack, level flight at V_BR, hotel included
P_STATION_W = pd.MISSION["P"]            # W at the pack on station (layer 1)
P_CRUISE_W = pd.P_CRUISE_W               # W, ardu's return-leg power (layer 1's cruise point)
RTL_ALLOW_S_ARDU = 600.0                 # s, ardu's RTL allowance at cruise power — CITED (fischer26e_ardu RTL_ALLOW_S, ASSUMED there)
E_RTL_ALLOW_WH = P_CRUISE_W * RTL_ALLOW_S_ARDU / S_PER_H


def rally_transit(d_m, w_ms=0.0, v=V_BR):
    """Station to rally: time (s) and energy (Wh) at V_BR against a headwind w
    (the station-to-rally leg is flown once; no return). The glide-down is
    already in the mission books (pd.MISSION['E_desc']) and covers
    pd.descent_glide's ground distance, credited here."""
    gs = v - w_ms
    if gs <= 0.0:
        return dict(t=float("inf"), E=float("inf"), d_glide=0.0)
    d_glide = max(0.0, pd.MISSION["t_desc"] * (V_DESC_TAS_MEAN - w_ms))   # ground covered by the booked glide
    d_rem = max(0.0, d_m - d_glide)
    t = d_rem / gs
    return dict(t=t, E=P_TRANSIT_W * t / S_PER_H, d_glide=d_glide, d_rem=d_rem)


RALLY_TABLE = [(d, [rally_transit(d, w) for w in W_TRANSIT_CASES]) for d in RALLY_CASES_M]
RALLY_DESIGN = rally_transit(RALLY_RANGE_DESIGN_M, W_TRANSIT_CASES[-1])  # the design leg at the worst wind
D_GLIDE_FREE_M = rally_transit(0.0, W_TRANSIT_CASES[-1])["d_glide"]      # m the glide covers into the worst wind
D_GLIDE_FREE_CALM_M = rally_transit(0.0, 0.0)["d_glide"]
E_RALLY_WH = RALLY_DESIGN["E"]
T_RALLY_S = RALLY_DESIGN["t"]
DT_STATION_RALLY_H = (E_RTL_ALLOW_WH - E_RALLY_WH) / P_STATION_W      # h of station the policy returns (+) or costs (-)
#                                                                       against ardu's 600 s RTL allowance

# The outage itself: continue the mission. The energy is the planned mission's
# (nothing changes); what changes is where the aircraft is when the link
# returns, which is the navigation question (section 2/3), and what the
# recovery needs if the outage never ends (below).
# The recovery zone under each chain: rec's footprint at the surface-wind limit
# plus the chain's position error at the sortie's end, 2-sigma.
V10_REC_M_S = rec.WIND_SURFACE_CASES[-1]      # m/s, rec's highest surface-wind case
FOOT = rec.footprint(rec.M_TOTAL_REC, rec.S_O, rec.H_DEPLOY_NOM, pd.FIELD_ELEV_DESIGN, V10_REC_M_S)
R_FOOT_M = FOOT["R"]


def recovery_zone_r(s_nav_end_m):
    """Radius (m) of the cleared zone: the canopy footprint plus the 2-sigma
    navigation error at release."""
    return R_FOOT_M + K_SIGMA_MESH * s_nav_end_m


ZONE = [(name, s, recovery_zone_r(s)) for name, s in CHAINS]
ZONE_R_GNSS_M = recovery_zone_r(isr.GEO_GNSS_H)
ZONE_R_DR_SORTIE_M = recovery_zone_r(DR_SIGMA_SORTIE_M)
ZONE_R_TRN_M = recovery_zone_r(TRN_SIGMA_M)
ZONE_R_VIO_M = recovery_zone_r(VIO_SIGMA_STATION_M)
T_SORTIE_SM = T_SORTIE_S                 # alias for the page (s)

# The arming rule under denial: the recovery sequence must not need a link or a
# GNSS fix. It is time-and-energy triggered at the rally loiter (the mission's
# last waypoint), with a hard ceiling on time-since-launch (the sortie's
# planned duration plus the rally transit plus a margin) after which the aircraft
# deploys where it believes it is.
T_DEPLOY_CEILING_S = T_SORTIE_S + T_RALLY_S + T_LINK_OUTAGE_DESIGN_S


# ───────────────────────────────────────────── 7. Starlink under denial
# The Mini carries its own GNSS receiver; what the terminal does without a fix
# is not published, and the provider geofences the service by policy near the
# front. Both are requirements, not computations. The mesh's Starlink-free
# chain is `relay.CHAIN` (a per-node share of the hop nearest Delta); on the
# baseline radio that is what the backhaul falls to when the Mini is down.
CHAIN_DENIED_BPS = {r: relay.CHAIN[RADIO][i][2] for i, r in enumerate(relay.MESH_RATES_BPS)}
CHAIN_DENIED_MAX_BPS = max(CHAIN_DENIED_BPS.values())
MAPPING_NEED_BPS = relay.MAPPING_NEED_BPS


# ───────────────────────────────────────────── 8. the ArduPilot mapping
# What `ardu` writes for the policy. Enumerations are ArduPlane 4.7's (the
# parameter documentation): FS_LONG_ACTN 0 = Continue (in AUTO the mission
# continues), FS_GCS_ENABL 1 = heartbeat failsafe armed (so the FC KNOWS the
# link is gone, for logging and for the Lua script), RALLY_TOTAL >= 1 makes
# every RTL go to the nearest rally point and never home, RTL_AUTOLAND 0.
# EK3 sources for the Jetson's external navigation (VISION_POSITION_ESTIMATE):
# POSXY 6 / VELXY 6 / YAW 6 = ExternalNav, POSZ 1 = baro. Revision 10 (hardening,
# operator 2026-11-01): the image chain is source set 1, the DEFAULT; GNSS is set 2 and
# is selected by the Jetson only when its fix agrees with the image chain (aj R-AJ-8).
# GNSS is never the aircraft's primary navigation.
AP_FS_CONTINUE = 0
AP_FS_GCS_ENABLED = 1
AP_EK3_SRC_EXTNAV = 6
AP_EK3_SRC_BARO = 1
AP_EK3_SRC_GPS = 3
AP_EK3_SRC_COMPASS = 1
FS_LONG_TIMEOUT_S = T_LINK_OUTAGE_DESIGN_S      # s, a long failsafe is declared only after the design outage


def ardu_policy_rows():
    """(name, value, format, source): the rows ardu appends to its parameter table."""
    return [
        ("FS_GCS_ENABL", AP_FS_GCS_ENABLED, "d", "nav R-NAV-5: the FC declares the link loss (logging, Lua); the action is Continue"),
        ("FS_SHORT_ACTN", AP_FS_CONTINUE, "d", "nav: continue the mission through a link outage (no RTL: operator 2026-11-01)"),
        ("FS_LONG_ACTN", AP_FS_CONTINUE, "d", "nav: continue the mission through a link outage (no RTL: operator 2026-11-01)"),
        ("FS_LONG_TIMEOUT", FS_LONG_TIMEOUT_S, ".0f", f"nav T_LINK_OUTAGE_DESIGN_S: {T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min before a long failsafe is even declared"),
        ("RALLY_TOTAL", 1, "d", "nav: one rally point per sortie; any RTL (battery low) goes there, never home"),
        ("RALLY_LIMIT_KM", 0, "d", "nav: the rally point is used whatever its distance (0 = no limit)"),
        ("RTL_AUTOLAND", 0, "d", "nav: no autoland; the canopy is the landing (rec)"),
        ("EK3_SRC1_POSXY", AP_EK3_SRC_EXTNAV, "d", "source set 1 (DEFAULT, rev 10): the Jetson's image-referenced / VIO solution (nav section 3)"),
        ("EK3_SRC1_VELXY", AP_EK3_SRC_EXTNAV, "d", "source set 1: external navigation velocity"),
        ("EK3_SRC1_POSZ", AP_EK3_SRC_BARO, "d", "baro-DEM altitude in both sets (fcs section 8)"),
        ("EK3_SRC1_YAW", AP_EK3_SRC_EXTNAV, "d", "the Jetson's heading from the image match (replaces the magnetometer's 2 deg)"),
        ("EK3_SRC2_POSXY", AP_EK3_SRC_GPS, "d", "source set 2: GNSS (CRPA, R-NAV-6), selected by the Jetson only when validated against the image chain (aj R-AJ-8)"),
        ("EK3_SRC2_VELXY", AP_EK3_SRC_GPS, "d", "source set 2: GNSS"),
        ("EK3_SRC2_POSZ", AP_EK3_SRC_BARO, "d", "baro-DEM altitude"),
        ("EK3_SRC2_YAW", AP_EK3_SRC_COMPASS, "d", "compass as the fallback heading (fcs SIGMA_HDG_MAG_DEG, ATP-49 swing)"),
        ("EK3_SRC3_POSXY", 0, "d", "source set 3: dead reckoning (no position source): airspeed, wind estimate and compass only"),
        ("EK3_SRC3_VELXY", 0, "d", "source set 3: none"),
        ("EK3_SRC3_POSZ", AP_EK3_SRC_BARO, "d", "baro-DEM altitude"),
        ("EK3_SRC3_YAW", AP_EK3_SRC_COMPASS, "d", "compass"),
    ]


ARDU_POLICY_ROWS = ardu_policy_rows()


# ───────────────────────────────────────────── requirements and assumptions
REQUIREMENTS = [
    ("R-NAV-1", "operator/nav", "GNSS denial is the design case: the aircraft shall complete the planned sortie "
                                f"({T_SORTIE_S/S_PER_H:.2f} h) and recover inside the rally zone with no satellite fix "
                                "from the rail to the canopy. Acceptance: one full sortie flown with the GNSS antenna "
                                "disconnected, release inside the zone of section 6 for the chain fitted."),
    ("R-NAV-2", "operator", "State the link-outage duration the policy must ride through (design value "
                            f"{T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min, ASSUMED) and whether the mission continues "
                            "or holds position during it; both links are assumed jammed together."),
    ("R-NAV-3", "nav/fcs", f"Unaided dead reckoning is a {DR_SIGMA_OUTAGE_M:,.0f} m 1-sigma error after the design outage "
                           f"and {DR_SIGMA_STATION_M/1e3:.1f} km after the station: it is the fallback below every chain, "
                           "never the chain. Acceptance: the drift measured in R-FCS-5 is at or below fcs's rate."),
    ("R-NAV-4", "nav/isr/programme", "Image-referenced navigation with the turret: measure the match success rate and "
                                     f"residual (budgeted {MATCH_RESIDUAL_PX:.0f} px of {GSD_FIX_M:.2f} m) at night in MWIR "
                                     "against an EO reference, over snow (Nordic winter) and over featureless terrain "
                                     f"(Sahel); a fix every {TRN_DESIGN_DT_S:.0f} s with >= 90% success over the theatre's "
                                     "worst 10 km square. Below that rate the chain is VIO (section 3a) at its "
                                     f"{VIO_SIGMA_STATION_M:,.0f} m, not the {TRN_SIGMA_M:.0f} m budgeted here."),
    ("R-NAV-5", "nav/ardu/fcs", "No autonomous action leads the aircraft to the launch site: link-loss actions are "
                                "Continue, every RTL resolves to the sortie's rally point, the recovery sequence is "
                                "time-and-energy triggered and needs neither a link nor a fix. Acceptance: HIL with both "
                                "links and the GNSS cut at the station, the aircraft completes the mission and releases "
                                f"at the rally loiter; the hard ceiling T_DEPLOY_CEILING {T_DEPLOY_CEILING_S/S_PER_H:.2f} h "
                                "after launch releases the canopy where the aircraft believes it is."),
    ("R-NAV-6", "nav/sys", f"GNSS antenna: a {CRPA_ELEMENTS}-element CRPA with >= {CRPA_NULL_DB:.0f} dB null depth, "
                           f"so that a {JAMMER_ERP_W[2]:.0f} W jammer must be inside "
                           f"{STANDOFF_CRPA_M[JAMMER_ERP_W[2]]/1e3:.1f} km (bare antenna: "
                           f"{STANDOFF_BARE_M[JAMMER_ERP_W[2]]/1e3:.0f} km) to deny L1; Galileo OSNMA or an "
                           "equivalent authenticated signal where available against spoofing. Acceptance: tracking "
                           "held on a bench against a calibrated jammer at the table's J/S."),
    ("R-NAV-7", "operator/ops", f"Each sortie names its rally point at a stand-off from the launch site (design value "
                                f"{RALLY_STANDOFF_M/1e3:.0f} km) and a cleared recovery zone of radius "
                                f"{ZONE_R_TRN_M/1e3:.1f} km (image-referenced chain), {ZONE_R_VIO_M/1e3:.1f} km (VIO) or "
                                f"{ZONE_R_DR_SORTIE_M/1e3:.1f} km (dead reckoning only) at the "
                                f"{V10_REC_M_S:.0f} m/s surface-wind limit."),
    ("R-NAV-8", "sys/programme", "Starlink Mini without a GNSS fix: measure whether the terminal acquires and holds "
                                 "service with its own GNSS jammed (bench, then one flight at the station); and confirm "
                                 "the provider's geofence and in-motion policy for the theatre before fielding. If "
                                 "either fails the backhaul is the mesh chain: "
                                 f"{CHAIN_DENIED_MAX_BPS/1e3:.0f} kbit/s per node against the "
                                 f"{MAPPING_NEED_BPS/1e6:.1f} Mbit/s mapping needs (R-RELAY-7)."),
    ("R-NAV-9", "relay/operator", f"The mesh is spaced on the chain fitted: on the baseline radio a 100 km front takes "
                                  f"{FLEET_GNSS} aircraft with GNSS, {FLEET_TRN} on the image-referenced chain, "
                                  f"{FLEET_VIO} on VIO and {FLEET_DR_STATION if FLEET_DR_STATION else 'no finite number of'} "
                                  "on dead reckoning (section 5). The operator states the chain per theatre."),
]

ASSUMPTIONS = [
    (f"T_LINK_OUTAGE_DESIGN_S {T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min", "the link outage the policy rides through; R-NAV-2"),
    (f"VIO_DRIFT_FRAC {VIO_DRIFT_FRAC:.0%} of distance, VIO_CLOSURE_FRAC {VIO_CLOSURE_FRAC:.0%}", "monocular-inertial odometry class figures; R-NAV-4"),
    (f"REF_CE90_M {REF_CE90_M:.0f} m, MATCH_RESIDUAL_PX {MATCH_RESIDUAL_PX:.0f} px", "commercial basemap accuracy and the registration residual; R-NAV-4"),
    (f"TRN_DESIGN_DT_S {TRN_DESIGN_DT_S:.0f} s, SIGMA_WIND_REFIX = fcs's wind change / 3", "fix interval and the re-estimated wind between fixes"),
    (f"JS_TRACK_DB {JS_TRACK_DB:.0f} dB, CRPA_NULL_DB {CRPA_NULL_DB:.0f} dB, G_RX_L1_DBI {G_RX_L1_DBI:.0f} dBi", "receiver tracking threshold, null depth, antenna gain toward the jammer; R-NAV-6"),
    (f"K_SIGMA_MESH {K_SIGMA_MESH:.0f}", "the mesh and the zone are sized on the 2-sigma error"),
    (f"RALLY_STANDOFF_M {RALLY_STANDOFF_M/1e3:.0f} km, RALLY_RANGE_DESIGN_M {RALLY_RANGE_DESIGN_M/1e3:.0f} km", "rally point to launch site; station to rally point; R-NAV-7"),
    ("rally transit at ops.V_BR, no return leg", "the aircraft recovers at the rally point; the glide-down's ground distance is credited"),
    ("DR grows linearly in time", "a wind step; a random walk would grow as t^1.5 for the heading part (fcs section 8)"),
    ("jammer in free space, line of sight", "at the station every ground jammer inside the radio horizon is in view"),
]


# ───────────────────────────────────────────── report
def report():
    _hdr("0. SUMMARY — denial as the design case")
    _wrap(f"The aircraft flies a {T_SORTIE_S/S_PER_H:.2f} h sortie with {pd.T_ONSTATION_REQ:.1f} h on station in a "
          f"{R_ORBIT_M:.0f} m orbit ({ORBIT_BANK_DEG:.0f} deg bank, {T_LAP_S:.0f} s a lap, {LAPS_ON_STATION:.0f} laps). "
          f"Unaided dead reckoning at fcs's {SIGMA_V_DR:.2f} m/s is {DR_SIGMA_OUTAGE_M:,.0f} m after the "
          f"{T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min design outage, {DR_SIGMA_STATION_M/1e3:.1f} km after the station and "
          f"{DR_SIGMA_SORTIE_M/1e3:.1f} km at the canopy (1-sigma): on it the mapping CEP50 at nadir is "
          f"{GEO_CEP50_DR_STATION_NADIR/1e3:.1f} km against {GEO_CEP50_GNSS_NADIR:.1f} m with GNSS, and the mesh has "
          f"{'no finite spacing' if not FLEET_DR_STATION else str(FLEET_DR_STATION) + ' aircraft per 100 km'}. "
          f"An image-referenced fix every {TRN_DESIGN_DT_S:.0f} s holds {TRN_SIGMA_M:.0f} m "
          f"(mapping CEP50 {GEO_CEP50_TRN_NADIR:.1f} m, fleet {FLEET_TRN}); VIO closed every lap holds "
          f"{VIO_SIGMA_STATION_M:,.0f} m (CEP50 {GEO_CEP50_VIO_NADIR:.0f} m, fleet {FLEET_VIO}). "
          f"A {CRPA_ELEMENTS}-element CRPA keeps L1 unless a {JAMMER_ERP_W[2]:.0f} W jammer is inside "
          f"{STANDOFF_CRPA_M[JAMMER_ERP_W[2]]/1e3:.1f} km (bare antenna {STANDOFF_BARE_M[JAMMER_ERP_W[2]]/1e3:.0f} km). "
          f"No RTL: the station-to-rally leg of {RALLY_RANGE_DESIGN_M/1e3:.0f} km into {W_TRANSIT_CASES[-1]:.0f} m/s costs "
          f"{E_RALLY_WH:.0f} Wh against ardu's {E_RTL_ALLOW_WH:.0f} Wh RTL allowance "
          f"({DT_STATION_RALLY_H*S_PER_MIN:+.1f} min of station). The recovery zone is {ZONE_R_TRN_M/1e3:.1f} km on "
          f"the image-referenced chain and {ZONE_R_DR_SORTIE_M/1e3:.1f} km on dead reckoning alone.")

    _hdr("1. THE DENIAL BASELINE (R-NAV-1, R-NAV-2)")
    print(f"  sortie {T_SORTIE_S/S_PER_H:.2f} h = climb {pd.MISSION['t_climb']/S_PER_MIN:.1f} min + station "
          f"{pd.T_ONSTATION_REQ*S_PER_MIN:.0f} min + glide {pd.MISSION['t_desc']/S_PER_MIN:.1f} min (pd.MISSION)")
    print(f"  GNSS: absent rail to canopy (design case).  Links: both jammed together in episodes of "
          f"{T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min (ASSUMED, R-NAV-2).")
    print(f"  station orbit: V {V_TAS:.2f} m/s TAS, bank {ORBIT_BANK_DEG:.0f} deg (sys) -> R {R_ORBIT_M:.0f} m, lap "
          f"{T_LAP_S:.0f} s, {LAPS_ON_STATION:.0f} laps, {D_STATION_M/1e3:.0f} km flown on station")

    _hdr("2. UNAIDED DEAD RECKONING (fcs section 8, integrated to the sortie's end)")
    print(f"  velocity error 1-sigma {SIGMA_V_DR:.2f} m/s: wind {fcs.DR['parts'][0]:.2f}, TAS {fcs.DR['parts'][1]:.2f}, "
          f"heading {fcs.DR['parts'][2]:.2f} m/s (fcs, ASSUMED there)")
    print(f"  {'after':>22s}{'1-sigma m':>12s}{'2-sigma km':>12s}")
    for t in T_DR_CASES:
        s = dr_sigma(t)
        print(f"  {t/S_PER_MIN:18.0f} min{s:12,.0f}{K_SIGMA_MESH*s/1e3:12.1f}")
    _wrap(f"Against the orbit radius of {R_ORBIT_M:.0f} m and the node's ground radius of {R_GND_M/1e3:.0f} km, the "
          f"station-end error of {DR_SIGMA_STATION_M/1e3:.1f} km (1-sigma) means the node no longer knows which "
          f"users it is over; the mapping product cannot be georeferenced (section 4). Dead reckoning is the floor "
          f"under the chains of section 3, not a chain.")

    _hdr("3a. VISUAL-INERTIAL ODOMETRY WITH LOOP CLOSURE ON THE ORBIT")
    print(f"  drift {VIO_DRIFT_FRAC:.1%} of distance flown (ASSUMED), closure leaves {VIO_CLOSURE_FRAC:.0%} of a lap's drift (ASSUMED)")
    print(f"  one lap {2*math.pi*R_ORBIT_M:,.0f} m: open-loop drift {VIO_SIGMA_LAP_OPEN_M:.0f} m at the lap's end, "
          f"{VIO_SIGMA_LAP_CLOSED_M:.0f} m just after closure -> steady state on station {VIO_SIGMA_STATION_M:.0f} m (1-sigma, worst point)")
    print(f"  the climb ({pd.MISSION['t_climb']/S_PER_MIN:.0f} min, {V_TAS*pd.MISSION['t_climb']/1e3:.1f} km) with no closure: "
          f"{VIO_SIGMA_CLIMB_M:.0f} m (an upper bound: the climb is a loiter over the field, which closes)")
    _wrap("VIO needs texture and light: a nadir EO camera by day, the MWIR channel by night. Over snow and over "
          "featureless sand the feature density falls and the drift fraction rises; R-NAV-4 measures it in both.")

    _hdr("3b. IMAGE-REFERENCED FIXES WITH THE TURRET (terrain / orthoimage matching)")
    print(f"  one fix, 1-sigma per axis {FIX_SIGMA_M:.1f} m: reference {FIX_PARTS['reference']:.1f} (CE90 {REF_CE90_M:.0f} m, "
          f"ASSUMED), matching {FIX_PARTS['matching']:.2f} ({MATCH_RESIDUAL_PX:.0f} px of {GSD_FIX_M:.2f} m, isr GSD_MWIR_85), "
          f"attitude {FIX_PARTS['attitude']:.1f} (isr class figures), AGL {FIX_PARTS['agl']:.1f} m")
    print(f"  between fixes the DR runs at {SIGMA_V_AIDED:.2f} m/s (wind re-estimated to {SIGMA_WIND_REFIX:.2f} m/s, ASSUMED)")
    print(f"  {'fix every s':>14s}{'mean 1-sigma m':>18s}")
    for dt, s in AIDED:
        print(f"  {dt:14.0f}{s:18.1f}" + ("   <- design (TRN_DESIGN_DT_S)" if dt == TRN_DESIGN_DT_S else ""))
    _wrap("The chain is bounded, not drifting: its error is the fix's own. It needs a clear line to the ground "
          "(the requirement is clear air already, A-24), a reference that matches the sensor's spectrum at night "
          "(an EO basemap matched by MWIR is a cross-spectral problem, R-NAV-4), and a Jetson budget for one "
          f"match every {TRN_DESIGN_DT_S:.0f} s.")

    _hdr("3c. GNSS UNDER JAMMING — J/S AT THE AIRCRAFT, BARE ANTENNA AND CRPA")
    print(f"  L1 {F_L1_HZ/1e6:.2f} MHz, S_min {S_MIN_DBW:.1f} dBW (ICD-GPS-200), tracking holds to J/S {JS_TRACK_DB:.0f} dB "
          f"(ASSUMED), CRPA null {CRPA_NULL_DB:.0f} dB on {CRPA_ELEMENTS - 1} jammers at most (ASSUMED)")
    print(f"  every ground jammer within {LOS_TO_GROUND_JAMMER_M/1e3:.0f} km is in line of sight of the station (sys radio horizon)")
    print(f"  J/S dB at the antenna" + "".join(f"{d:>10.0f} km" for d in JAMMER_RANGES_KM))
    for erp, row in JS_TABLE:
        print(f"  {erp:8.0f} W ERP      " + "".join(f"{v:13.1f}" for v in row))
    print(f"  {'jammer ERP W':>14s}{'stand-off to deny, bare km':>30s}{'with CRPA km':>16s}")
    for erp in JAMMER_ERP_W:
        print(f"  {erp:14.0f}{STANDOFF_BARE_M[erp]/1e3:30.1f}{STANDOFF_CRPA_M[erp]/1e3:16.1f}")
    _wrap("A bare antenna loses L1 to a 10 W jammer anywhere inside its horizon. The CRPA buys a factor of "
          f"{10 ** (CRPA_NULL_DB / 20):.0f} in range against one jammer and nothing against the fourth; at the "
          "front the expectation is several. GNSS is therefore a bonus the EKF takes when it is there "
          "(source set 1) and the aircraft is sized on the chains of 3a/3b (source set 2). Spoofing is not a "
          "power question: an authenticated signal (Galileo OSNMA) or a consistency check against the image "
          "chain is the defence, R-NAV-6.")

    _hdr("3d. THE HEADING REFERENCE")
    print(f"  magnetometer {SIGMA_HDG_MAG_DEG:.1f} deg (fcs, ASSUMED; mfg ATP-49 swings it at cruise current): "
          f"{HDG_CROSSTRACK_PER_KM_M:.0f} m of cross-track per km on heading alone")
    _wrap("The image chain yields heading from the match (EK3_SRC2_YAW external); VIO yields it from the inertial "
          "integration. Both remove the magnetometer from the loop on station; the magnetometer remains the "
          "reference in the climb and the fallback.")

    _hdr("4. GEOLOCATION RE-BUDGETED (isr.geo_budget with the chain's error in the GNSS term, baro-DEM AGL)")
    print(f"  MWIR 300 mm GSD {isr.GSD_MWIR_300:.3f} m; CEP numeric on the bivariate normal (isr.cep_numeric)")
    print(f"  {'chain':40s}{'nav 1-sigma m':>14s}{'look':>6s}{'sx m':>9s}{'sy m':>9s}{'CEP50 m':>10s}{'CEP90 m':>10s}")
    for name, s in CHAINS:
        for look in LOOKS_DEG:
            sx, sy, c50, c90 = GEO[(name, look)]
            print(f"  {name:40s}{s:14,.1f}{look:6.0f}{sx:9,.1f}{sy:9,.1f}{c50:10,.1f}{c90:10,.1f}")
    _wrap("The mapping product is georeferenced by the aircraft's own position: on dead reckoning it is a picture "
          "with no coordinates. The image-referenced chain restores a CEP of the order of the reference's own "
          "accuracy; VIO restores a product usable for the relay geometry and for cueing, not for targeting.")

    _hdr("5. THE MESH WITH A NAVIGATION ERROR (relay's spacing rule on a shortened ground radius)")
    print(f"  baseline radio {RADIO}: ground radius {R_GND_M/1e3:.1f} km, air-to-air {A2A_M/1e3:.1f} km at the base rate (relay); "
          f"2-sigma error subtracted (K_SIGMA_MESH {K_SIGMA_MESH:.0f})")
    print(f"  {'chain':40s}{'2-sigma km':>12s}{'r_eff km':>10s}{'spacing km':>12s}{'nodes':>7s}{'aircraft':>10s}  binds")
    for name, s, m in MESH_NAV:
        print(f"  {name:40s}{K_SIGMA_MESH*s/1e3:12.1f}{m['r_eff']/1e3:10.1f}{m['s_design']/1e3:12.1f}"
              f"{str(m['nodes']) if m['nodes'] else '-':>7s}{str(m['aircraft']) if m['aircraft'] else '-':>10s}  {m['binds']}")
    _wrap("Two constraints: the node must still promise the forward reach across a lost node's gap from where it "
          "actually is (ground reach), and a lost node's two neighbours, each in error, must still hear each other "
          "across two spacings (air-to-air). The spacing is the smaller; the column says which.")
    _wrap(f"On the baseline radio a 100 km front held 24 h takes {FLEET_GNSS} aircraft with GNSS and {FLEET_TRN} on the "
          f"image-referenced chain: that chain costs nothing the mesh can see. VIO costs {FLEET_VIO - FLEET_GNSS:+d} aircraft. "
          f"Dead reckoning at the station's end {'has no spacing at all' if not FLEET_DR_STATION else f'takes {FLEET_DR_STATION} aircraft'}: "
          "the relay role is sized by the chain fitted (R-NAV-9).")

    _hdr("6. THE LINK-DENIED POLICY — NO RTL (operator decision 2026-11-01)")
    _wrap("A return to the launch site under a link failsafe tells an observer where the launch team is. The "
          "aircraft continues its planned mission through any outage (the energy is the planned mission's, "
          "unchanged) and ends every sortie at a pre-planned rally point at a stand-off from the launch site. "
          "An energy-low event also resolves to the rally point. Nothing the aircraft does on its own leads it home.")
    print(f"  the leg that costs is STATION to rally (the rally point's {RALLY_STANDOFF_M/1e3:.0f} km from the launch site is "
          f"what the policy protects, R-NAV-7); the station's own stand-off behind the line is R-RELAY-8's")
    print(f"  transit at ops.V_BR {V_BR:.2f} m/s TAS, {P_TRANSIT_W:.0f} W at the pack; the booked glide-down "
          f"({pd.MISSION['t_desc']/S_PER_MIN:.1f} min at {V_DESC_TAS_MEAN:.1f} m/s TAS mean) covers {D_GLIDE_FREE_CALM_M/1e3:.1f} km "
          f"in calm air and {D_GLIDE_FREE_M/1e3:.1f} km into {W_TRANSIT_CASES[-1]:.0f} m/s before a watt is spent")
    print(f"  ardu's RTL allowance: {RTL_ALLOW_S_ARDU:.0f} s at {P_CRUISE_W:.0f} W = {E_RTL_ALLOW_WH:.0f} Wh (ASSUMED there)")
    print(f"  {'station-rally km':>18s}" + "".join(f"{'Wh at W ' + format(w, '.0f') + ' m/s':>18s}" for w in W_TRANSIT_CASES)
          + f"{'min of station vs RTL':>24s}")
    for d, row in RALLY_TABLE:
        dt_min = (E_RTL_ALLOW_WH - row[-1]["E"]) / P_STATION_W * S_PER_MIN
        print(f"  {d/1e3:18.0f}" + "".join(f"{r['E']:18.0f}" for r in row) + f"{dt_min:24.1f}")
    _wrap(f"At the design leg of {RALLY_RANGE_DESIGN_M/1e3:.0f} km into {W_TRANSIT_CASES[-1]:.0f} m/s the rally leg costs "
          f"{E_RALLY_WH:.0f} Wh ({T_RALLY_S/S_PER_MIN:.1f} min), {DT_STATION_RALLY_H*S_PER_MIN:+.1f} min of station against "
          f"ardu's 600 s allowance: the first {D_GLIDE_FREE_M/1e3:.0f} km are paid for by the glide-down the books already "
          "carry. ardu's BATT_LOW_MAH takes E_RALLY_WH in place of its 600 s.")
    print()
    print(f"  the recovery zone: rec's footprint at {V10_REC_M_S:.0f} m/s surface wind {R_FOOT_M/1e3:.2f} km "
          f"(release {rec.H_DEPLOY_NOM:.0f} m AGL) plus the 2-sigma navigation error at release")
    print(f"  {'chain':40s}{'nav 1-sigma m':>14s}{'zone radius km':>16s}")
    for name, s, r in ZONE:
        print(f"  {name:40s}{s:14,.1f}{r/1e3:16.2f}")
    _wrap(f"The deployment is time-and-energy triggered at the rally loiter and needs neither a link nor a fix; a hard "
          f"ceiling of {T_DEPLOY_CEILING_S/S_PER_H:.2f} h after launch (sortie + rally transit + the design outage) "
          "releases the canopy where the aircraft believes it is (R-NAV-5). On dead reckoning alone that is a "
          f"{ZONE_R_DR_SORTIE_M/1e3:.1f} km zone: the chain is what makes the rally point a point.")

    _hdr("7. THE STARLINK MINI UNDER DENIAL (R-NAV-8)")
    _wrap("The terminal carries its own GNSS receiver and the provider geofences the service by policy; what the "
          "terminal does without a fix is not published. Neither is computed here. If the Mini is down, the "
          "backhaul is the mesh chain to the rearmost node (relay.CHAIN on the baseline radio): per node "
          + ", ".join(f"{CHAIN_DENIED_BPS[r]/1e3:.0f} kbit/s at the {r/1e3:.0f} kbit/s rate" if r < 1e6 else
                      f"{CHAIN_DENIED_BPS[r]/1e3:.0f} kbit/s at {r/1e6:.0f} Mbit/s" for r in relay.MESH_RATES_BPS)
          + f", against {MAPPING_NEED_BPS/1e6:.1f} Mbit/s for mapping. The mesh survives; the mapping backhaul does not.")

    _hdr("8. THE ARDUPILOT MAPPING (rows ardu writes; enumerations per the ArduPlane 4.7 parameter list)")
    for name, val, fmt, src in ARDU_POLICY_ROWS:
        print(f"  {name:18s}{format(val, fmt):>10s}   {src}")
    _wrap("The recovery Lua script releases at the rally loiter, not over home; it compares the aircraft's "
          "position with the rally point's and, failing that, fires on T_DEPLOY_CEILING. The icing script is unchanged. "
          "Revision 10: source set 1 is the image chain and GNSS is set 2, selected by the Jetson only when its fix agrees "
          "with the image chain (aj R-AJ-8); set 3 is dead reckoning for a Jetson failure with no GNSS.")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(abs(SIGMA_V_DR - fcs.DR["sigma_v"]) < 1e-12, "DR rate is fcs's")
    ok(dr_sigma(0.0) == 0.0 and DR_SIGMA_STATION_M > DR_SIGMA_OUTAGE_M, "DR grows from zero")
    ok(abs(dr_sigma(S_PER_MIN) - fcs.DR_DRIFT_M_PER_MIN) < 1e-9, "one minute of DR equals fcs's per-minute figure")
    ok(VIO_SIGMA_LAP_CLOSED_M < VIO_SIGMA_LAP_OPEN_M, "closure reduces the error")
    ok(vio_sigma(0.0) == 0.0, "no distance, no drift")
    ok(FIX_SIGMA_M > FIX_PARTS["reference"] and FIX_SIGMA_M < sum(FIX_PARTS.values()), "RSS bounds")
    ok(all(a[1] <= b[1] for a, b in zip(AIDED, AIDED[1:])), "longer fix intervals never help")
    ok(abs(aided_sigma(0.0) - FIX_SIGMA_M) < 1e-12, "continuous fixes give the fix's own error")
    # J/S: the closed form inverts
    for erp in JAMMER_ERP_W:
        ok(abs(js_db(erp, STANDOFF_BARE_M[erp]) - JS_TRACK_DB) < 1e-6, "stand-off inverts J/S (bare)")
        ok(abs(js_db(erp, STANDOFF_CRPA_M[erp]) - (JS_TRACK_DB + CRPA_NULL_DB)) < 1e-6, "stand-off inverts J/S (CRPA)")
        ok(STANDOFF_CRPA_M[erp] < STANDOFF_BARE_M[erp], "the CRPA shortens the denial range")
    ok(abs(STANDOFF_BARE_M[JAMMER_ERP_W[2]] / STANDOFF_BARE_M[JAMMER_ERP_W[0]] - 10.0) < 1e-6,
       "100x the power is 10x the range (inverse square)")
    ok(abs(fspl_db(1.0e3) - (20 * math.log10(1e3) + 20 * math.log10(F_L1_HZ) - 147.55)) < 0.02, "FSPL closed form at 1 km")
    ok(GEO_CEP50_GNSS_NADIR < GEO_CEP50_TRN_NADIR < GEO_CEP50_VIO_NADIR < GEO_CEP50_DR_STATION_NADIR,
       "geolocation degrades down the chains")
    ok(abs(geo_with_nav(0.0, isr.GSD_MWIR_300, isr.GEO_GNSS_H)[0]
           - isr.geo_budget(0.0, isr.GSD_MWIR_300, agl_mode="baro")[0]) < 1e-9, "the GNSS chain reproduces isr's budget")
    ok(MESH_BASE["aircraft"] == relay.MESH_T[RADIO][0]["aircraft"], "zero error reproduces relay's fleet")
    ok(FLEET_GNSS == MESH_BASE["aircraft"], "GNSS's metre-level error does not change the fleet")
    ok((FLEET_DR_STATION is None) or FLEET_DR_STATION > FLEET_VIO >= FLEET_TRN >= FLEET_GNSS, "fleet grows down the chains")
    ok(rally_transit(0.0)["E"] == 0.0 and rally_transit(1.0e3, V_BR)["E"] == float("inf"), "transit limits")
    ok(E_RALLY_WH >= 0.0 and T_RALLY_S >= 0.0, "rally energy non-negative")
    ok(all(row[0]["E"] <= row[-1]["E"] for _d, row in RALLY_TABLE), "a headwind never helps the transit")
    ok(ZONE_R_GNSS_M > R_FOOT_M and ZONE_R_DR_SORTIE_M > ZONE_R_TRN_M, "the zone grows with the error")
    ok(T_DEPLOY_CEILING_S > T_SORTIE_S, "the ceiling is after the planned sortie")
    ok(all(r[0] != "FS_LONG_ACTN" or r[1] == AP_FS_CONTINUE for r in ARDU_POLICY_ROWS), "no RTL on link loss")
    ok(any(r[0] == "RALLY_TOTAL" and r[1] >= 1 for r in ARDU_POLICY_ROWS), "a rally point is declared")
    ok(dict((r[0], r[1]) for r in ARDU_POLICY_ROWS)["EK3_SRC1_POSXY"] == AP_EK3_SRC_EXTNAV
       and dict((r[0], r[1]) for r in ARDU_POLICY_ROWS)["EK3_SRC2_POSXY"] == AP_EK3_SRC_GPS, "the image chain is the default source; GNSS is second")
    ok(CHAIN_DENIED_MAX_BPS < MAPPING_NEED_BPS, "the Starlink-free chain cannot carry mapping")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `nav`: NAVIGATION AND CONTROL UNDER DENIAL (revision 8)")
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
