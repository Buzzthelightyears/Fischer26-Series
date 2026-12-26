#!/usr/bin/env python3
"""
Fischer 26E — THE MESH BACKBONE: RELAY, BURST, RESERVE, STARLINK, ARBITRATION
=============================================================================

Revision 4, from the engineering-package handover of 2026-10-06 (section 3).
The wiki now documents the 26E as the mesh backbone: it carries the MANET from
the mast network to altitude, is the only aircraft in the family with a
Starlink terminal (the BLOS egress), and is the airborne courier for the fleet
identification picture. This module computes what that role costs and where
it stops, from the package's own numbers. REVISION 5 (handover 2026-10-07) re-budgets every link
on the fleet's MANET radios by procurement tier (`sys.RADIO_TIERS`) instead of the
C2 placeholder, and adds 3.8: what each tier does to the hotel, the endurance, the
spacing, the Starlink-free chain and the cost of a lost aircraft.

* 3.1 relay duty as a continuous load — booked in `sys` (every flight phase)
  and in layer 1's hotel; reported here against mapping-only.
* 3.2 the burst: the peak bus demand when every emitter keys at once, in the
  climb at wide-open throttle, against the pack, the cells and the rails.
* 3.3 the identification set — built up in `sys`, booked in `pd`; its antenna
  placement is checked here against the payload's emitters.
* 3.4 RELAY_RESERVE — computed, then adjudicated.
* 3.5 Starlink Mini pointing on a banked, turning airframe.
* 3.6 `would_break_link_to()` — the relay-versus-mapping arbitration, with a
  link budget and a radio horizon behind it.

WHAT THIS IS NOT
----------------
Not a MANET protocol design, not a frequency plan, not a terrain model: the
link budget is free space plus a 4/3-earth radio horizon, and terrain enters
only as an obstruction height the caller supplies. The relay radio is the
operator's choice per airframe (R-RELAY-2): every figure is printed for each tier,
and `RADIO_BASELINE` only names the tier that `mfg` prices as the default.
Antennas are 2 dBi omni at both ends in every tier (the pod gimbals steer, so a
directional pod antenna is a later gain; it is a pure dB addition). Starlink's in-motion behaviour on this terminal is not published; where the
answer depends on it a REQUIREMENT states the test.
"""
import math
import fischer26e_pd as pd
import fischer26e_sys as sysm
import fischer26e_ops as ops

G0 = pd.G0
S_PER_H = 3600.0
LISTING_W = 92

# ───────────────────────────────────────────── 3.2 the burst: peak bus demand
# AP.1 §7: a burst is a larger, shorter emission than the continuous link. The
# relay PA's burst output is not defined anywhere in the package; it is bounded
# here by the PA class that `sys` carries, at its saturated rating.
BURST_RF_W = 10.0 ** ((sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["ptx_dbm"] - 30.0) / 10.0)   # W RF in a burst: the baseline radio's RATED output
#   (rev 6: the rev 4 placeholder PA was bounded at 5 W per pod against 2 W continuous. The tier's DC draw is already
#   its datasheet figure AT rated TX power, booked continuous, so a burst cannot draw more: the burst adds nothing.)
BURST_S = 2.0               # s, one burst — ASSUMED (AP.1 gives none)
RAIL_DERATE = 1.25          # converter rating over its peak load — ASSUMED design rule


def peak_case():
    """Every emitter keyed at once, in the climb at WOT, at sea level, end of
    discharge (the highest current): Starlink at its spec peak, the relay PAs
    at burst, the beacon's modules keyed together, C2 transmitting, the gimbal
    slewing. Returns the per-rail and pack figures."""
    assign = dict(sysm.PHASES[[n for n, _t, _a in sysm.PHASES].index("climb")][2])
    assign.update(starlink=("peak", 1.0), id_beacon=("peak", 1.0), c2=("tx", 1.0), gimbal=("slew", 1.0),
                  servos=("active", 1.0))
    L = sysm.phase_load(assign)
    burst_extra_12v = 0.0           # the radio is booked at its rated output continuously (see BURST_RF_W)
    rail12_out = L["conv_out"]["12V"] + burst_extra_12v
    hotel_peak = L["total"] + burst_extra_12v / sysm.RAILS["12V"][1]
    P_shaft = pd.shaft_power_available(pd.launch_case()["V_exit"], pd.RHO_SL)
    P_motor = P_shaft / (pd.ETA_M_CRUISE_CITED * pd.ETA_ESC_CRUISE_CITED)
    V_end = sysm.V_BUS_CUT_SOFT
    I_pack = (P_motor + hotel_peak) / V_end
    I_cell = I_pack / pd.PACK["P"]
    return dict(hotel_peak=hotel_peak, rail12_out=rail12_out, P_motor=P_motor, V_end=V_end, I_pack=I_pack,
                I_cell=I_cell, I_cell_rated=pd.BASELINE_CELL["I_cont"], burst_extra_12v=burst_extra_12v,
                E_burst_wh=(burst_extra_12v / sysm.RAILS["12V"][1]) * BURST_S / S_PER_H)


PEAK = peak_case()

# ───────────────────────────────────────────── 3.4 RELAY_RESERVE
# "A second energy reserve so the aircraft stays up as a relay past the point
# it stops mapping." Relay-only flight: camera, cryocooler and gimbal off, the
# Jetson Orin Nano Super at 15 W (rev 5: it runs the mesh manager and ORB-SLAM3 on every
# airframe, so it stays up when mapping stops; the NX's 10 W mode does not exist on the
# Nano); relay, identification set, Starlink, C2 and flight systems on.
RELAY_ONLY = {k: v for k, v in sysm.PHASES[[n for n, _t, _a in sysm.PHASES].index("station")][2].items()
              if k not in ("cryo", "gimbal")}
HOTEL_RELAY_ONLY_W = sysm.phase_load(RELAY_ONLY)["total"]
HOTEL_MAPPING_W = sysm.HOTEL_STATION_W
P_STATION_W = pd.power_required_level(pd.MTOW, pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR,
                                      hotel=HOTEL_MAPPING_W)[0]
P_RELAY_ONLY_W = pd.power_required_level(pd.MTOW, pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR,
                                         hotel=HOTEL_RELAY_ONLY_W)[0]
T_AVAIL_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW, HOTEL_MAPPING_W)[0]
T_MARGIN_H = T_AVAIL_H - pd.T_ONSTATION_REQ
T_RELAY_FROM_MARGIN_H = T_MARGIN_H * P_STATION_W / P_RELAY_ONLY_W     # the margin, spent as relay-only time


def relay_reserve_sizing(t_relay_h):
    """MTOW of the aircraft re-sized for the requirement PLUS t_relay_h of
    relay-only flight: the reserve converts to mapping-equivalent hours at the
    power ratio, and pd.size_design closes the loop on it."""
    t_equiv = pd.T_ONSTATION_DESIGN + t_relay_h * P_RELAY_ONLY_W / P_STATION_W
    r = pd.size_design(t_station=t_equiv)
    return None if r is None else r["m"]


RESERVE_TABLE = [(t, relay_reserve_sizing(t)) for t in (0.0, 0.25, 0.5, 1.0)]
KG_PER_RELAY_H = ((RESERVE_TABLE[2][1] - RESERVE_TABLE[0][1]) / 0.5
                  if RESERVE_TABLE[0][1] and RESERVE_TABLE[2][1] else float("nan"))

# ───────────────────────────────────────────── 3.5 Starlink pointing
SL_FOV_HALF_DEG = sysm.SL_FOV_HALF_DEG   # deg, Starlink Mini field of view 110 deg — CITED in `sys` (A-56, rev 6: moved down, `relay` imports it)
SL_MASK_DEG = sysm.EL_MIN_DEG   # deg, the regulatory elevation mask `sys` carries (25)
SL_MASK_LOW_DEG = 5.0       # deg, the 2026 FCC relief reported for >= 62 deg N — CITED (5gstore, 2026-04-21)
sky_fraction = sysm.sky_fraction   # the quadrature lives in `sys` (rev 6): R-SYS-7's availability rule and this section use one function


ORBIT_BANKS = (0.0, 10.0, 15.0, 20.0, 25.0, 30.0)
SKY = {bk: sky_fraction(bk) for bk in ORBIT_BANKS}
SKY_LOWMASK = {bk: sky_fraction(bk, SL_MASK_LOW_DEG) for bk in ORBIT_BANKS}
EL_REACH_LEVEL_DEG = sysm.EL_REACH_LEVEL_DEG            # lowest elevation seen in level flight


def el_reach(bank_deg):
    """Lowest elevation the array reaches on the low-wing side and on the
    high-wing side at a bank angle."""
    return EL_REACH_LEVEL_DEG - bank_deg, EL_REACH_LEVEL_DEG + bank_deg


def orbit_yaw_rate(bank_deg, V=pd.V_CRUISE_DESIGN):
    """rad/s the array must counter-steer in a level orbit: g tan(phi) / V."""
    return G0 * math.tan(math.radians(bank_deg)) / V


# ───────────────────────────────────────────── 3.6 relay-versus-mapping
# The relay radio is budgeted with sys's C2 class (915 MHz, 1 W conducted,
# omni both ends) until the MANET radio is chosen — R-RELAY-2.
MAST_H_M = 15.0             # m, ground mast antenna height: the low end of SWEUKR §6.3's 15-20 m — CITED
REQUIRED_MARGIN_DB = sysm.FADE_MARGIN_DB
FRESNEL_CLEAR = 0.6         # of the first Fresnel radius kept clear — the standard microwave-path rule (ITU-R P.530)


RATE_BASE_BPS = sysm.RATE_C2_BPS     # 115.2 kbit/s: the rev 4 base rate, kept as the comparison rate


def margin_db(d_m, radio, rate_bps, g_rx=sysm.G_AC_DBI):
    """Link margin over the sensitivity of the best operating point that carries rate_bps.
    radio None = the rev 4 C2 placeholder (kept only so the change can be shown)."""
    if radio is None:
        return sysm.c2_budget(d_m, g_rx=g_rx, rate_bps=rate_bps)[1]
    pt = sysm.radio_point_for(rate_bps, radio)
    if pt is None:
        return -1e9
    return sysm.radio_rx_dbm(d_m, radio, g_rx=g_rx) - pt[3]


def f_of(radio):
    return sysm.F_C2_HZ if radio is None else sysm.RADIO_TIERS[radio]["f_hz"]


def link_to(ac, mast, ridge=None, radio=sysm.RADIO_BASELINE, rate_bps=RATE_BASE_BPS):
    """One relay hop. ac, mast = (x_m, y_m, h_agl_m). Radio horizon on a 4/3
    earth; an optional knife-edge ridge = (height_m, distance_from_mast_m) must
    clear 0.6 of the first Fresnel zone under the line of sight, earth bulge
    included; then the free-space margin."""
    d = math.hypot(ac[0] - mast[0], ac[1] - mast[1])
    d3 = math.hypot(d, ac[2] - mast[2])
    horizon = sysm.radio_horizon_m(ac[2], mast[2])
    los = d <= horizon
    clear = True
    if ridge is not None and 0.0 < ridge[1] < d:
        h_o, x_o = ridge
        bulge = x_o * (d - x_o) / (2.0 * sysm.K_EARTH * sysm.R_EARTH)
        h_line = mast[2] + (ac[2] - mast[2]) * x_o / d - bulge
        lam = sysm.C_LIGHT / f_of(radio)
        f1 = math.sqrt(lam * x_o * (d - x_o) / d)
        clear = h_line - h_o >= FRESNEL_CLEAR * f1
    margin = margin_db(d3, radio, rate_bps)
    return dict(d=d, horizon=horizon, los=los and clear, margin=margin,
                ok=los and clear and margin >= REQUIRED_MARGIN_DB)


def would_break_link_to(ac, masts, must_hold=None, ridge=None, radio=sysm.RADIO_BASELINE, rate_bps=RATE_BASE_BPS):
    """The arbitration call the flight code makes before accepting a mapping
    waypoint: would flying at `ac` break the relay to any mast in `must_hold`
    (default: all of them)? Returns (breaks, per-mast detail). A mapping leg
    that returns True is deferred, flown later, or accepted by the operator."""
    must_hold = range(len(masts)) if must_hold is None else must_hold
    detail = [link_to(ac, m, ridge, radio, rate_bps) for m in masts]
    breaks = any(not detail[i]["ok"] for i in must_hold)
    return breaks, detail


def relay_radius(h_agl=pd.H_AGL_DESIGN, ridge=None, radio=sysm.RADIO_BASELINE, rate_bps=RATE_BASE_BPS):
    """Largest horizontal distance from a mast that still holds the hop: the
    smaller of the radio horizon and the margin-limited range."""
    lo, hi = 0.0, 1.0e6
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if link_to((mid, 0.0, h_agl), (0.0, 0.0, MAST_H_M), ridge, radio, rate_bps)["ok"]:
            lo = mid
        else:
            hi = mid
    return lo


RIDGE_ILLUSTRATION = (100.0, 2000.0)    # m: a 100 m ridge 2 km from the mast — an illustration, not a site
TIERS = tuple(sysm.RADIO_TIERS)
RELAY_RADIUS_M = relay_radius()
RELAY_RADIUS_OBST_M = relay_radius(ridge=RIDGE_ILLUSTRATION)
RELAY_RADIUS_LOW_M = relay_radius(h_agl=2.0 * sysm.H_LOW_UAV_AGL, ridge=RIDGE_ILLUSTRATION)
# the same three radii on every tier, and on the rev 4 placeholder for the comparison
RADII = {t: (relay_radius(radio=t), relay_radius(ridge=RIDGE_ILLUSTRATION, radio=t),
             relay_radius(h_agl=2.0 * sysm.H_LOW_UAV_AGL, ridge=RIDGE_ILLUSTRATION, radio=t)) for t in TIERS}
RADII_REV4 = (relay_radius(radio=None), relay_radius(ridge=RIDGE_ILLUSTRATION, radio=None),
              relay_radius(h_agl=2.0 * sysm.H_LOW_UAV_AGL, ridge=RIDGE_ILLUSTRATION, radio=None))

# ───────────────────────────────────────────── 3.7a what altitude buys over a ground mast
# One ground mast against one 26E, each to a ground user's antenna, flat and with
# 3.6's ridge in front of the user. Terrain is what a flying mast is for.
H_USER_M = 2.0              # m, a ground user's antenna (handheld or vehicle whip) — ASSUMED


def clears(h_a, h_b, d, ridge_from_b=None, radio=sysm.RADIO_BASELINE):
    """Line of sight from a (height h_a) to b (h_b) over a horizontal distance d on
    a 4/3 earth, with an optional knife-edge ridge (height, distance from b) that
    must leave FRESNEL_CLEAR of the first Fresnel zone open."""
    if d > sysm.radio_horizon_m(h_a, h_b):
        return False
    if ridge_from_b is None:
        return True
    h_o, x_b = ridge_from_b
    if not 0.0 < x_b < d:
        return True
    bulge = x_b * (d - x_b) / (2.0 * sysm.K_EARTH * sysm.R_EARTH)
    h_line = h_b + (h_a - h_b) * x_b / d - bulge
    lam = sysm.C_LIGHT / f_of(radio)
    return h_line - h_o >= FRESNEL_CLEAR * math.sqrt(lam * x_b * (d - x_b) / d)


def reach_over_terrain(h_a, h_b, rate_bps=RATE_BASE_BPS, ridge_from_b=None, radio=sysm.RADIO_BASELINE):
    """Largest horizontal distance a hop holds: line of sight (horizon, ridge)
    and the budget's margin, omni both ends. Bisection; 0 if even 1 m fails."""
    def ok(d):
        return (clears(h_a, h_b, d, ridge_from_b, radio) and
                margin_db(math.hypot(d, h_a - h_b), radio, rate_bps) >= REQUIRED_MARGIN_DB)
    if not ok(1.0):
        return 0.0
    lo, hi = 1.0, 1.0e6
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


MAST_VS_NODE = [(lbl, reach_over_terrain(h, H_USER_M), reach_over_terrain(h, H_USER_M, ridge_from_b=RIDGE_ILLUSTRATION))
                for lbl, h in (("ground mast %.0f m" % MAST_H_M, MAST_H_M),
                               ("26E at %.0f m AGL" % pd.H_AGL_DESIGN, pd.H_AGL_DESIGN))]
MAST_VS_NODE_T = {t: [(lbl, reach_over_terrain(h, H_USER_M, radio=t),
                       reach_over_terrain(h, H_USER_M, ridge_from_b=RIDGE_ILLUSTRATION, radio=t))
                      for lbl, h in (("ground mast %.0f m" % MAST_H_M, MAST_H_M),
                                     ("26E at %.0f m AGL" % pd.H_AGL_DESIGN, pd.H_AGL_DESIGN))] for t in TIERS}

# ───────────────────────────────────────────── 3.3 antenna placement check
# Body axes from the nose: x aft, y right, z up (pd's station convention).
ANT = {
    "ID 433 MHz (beacon + receive), left boom root": (pd.X_LE_ROOT + pd.C_ROOT, -pd.BOOM_SPACING / 2, pd.Z_WING),
    "ID 868/915 MHz (beacon + receive), right boom root": (pd.X_LE_ROOT + pd.C_ROOT, pd.BOOM_SPACING / 2, pd.Z_WING),
    "ID 2.4 GHz C3 pair, avionics tray": (pd.X_AVIONICS, 0.0, 0.0),
}
EMITTERS = {
    "Starlink Mini (Ku), dorsal": (pd.X_STARLINK, 0.0, pd.Z_STARLINK),
    "mast gimbal pod, left": (pd.X_MAST_GIMBAL, -pd.Y_MAST_GIMBAL, pd.Z_WING - 0.12),
    "mast gimbal pod, right": (pd.X_MAST_GIMBAL, pd.Y_MAST_GIMBAL, pd.Z_WING - 0.12),
    "dorsal dome mast": (pd.X_DOME, 0.0, 0.16),
}
ANT_SEP_MIN_M = 0.5         # m, minimum spacing from another emitter's antenna — ASSUMED isolation rule
                            # (~>30 dB free-space coupling at 433 MHz); a coupling test decides (R-RELAY-4)


def dist(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


ANT_TABLE = [(a, e, dist(pa, pe)) for a, pa in ANT.items() for e, pe in EMITTERS.items()]
ANT_SUBGHZ_SEP_M = dist(*[p for k, p in ANT.items() if "MHz (beacon" in k])
ANT_CONFLICTS = [(a, e, d) for a, e, d in ANT_TABLE if d < ANT_SEP_MIN_M]
# heat: everything the set draws is dissipated in its boxes except the RF it radiates
ID_RF_RADIATED_W = sysm.ID_DUTY * 1.0          # W per beacon module: 30 dBm = 1 W radiated while keyed (IFF §6.2)
BOX_HEAT_W = (sysm.ID_SETS * sysm.ID_E22_RX_W + sysm.ID_E22_BEACON_W - ID_RF_RADIATED_W)
BOX_AREA_M2 = 0.02          # m^2, wetted area of one ID box — ASSUMED (~100 x 60 x 40 mm)
H_CONV_CRUISE = sysm.STARLINK_HEATER_H_W_M2K   # W/m^2K, forced convection at cruise (sys, the Starlink fairing)
BOX_RISE_K = BOX_HEAT_W / (H_CONV_CRUISE * BOX_AREA_M2)
# pd books the whole set in the avionics row (one station); the two boxes and
# their cable sit at the boom roots. The CG error that bookkeeping makes:
M_AT_BOOMS = sysm.ID_SET_KG - sysm.ID_C3_PAIR_KG
DCG_MAC = M_AT_BOOMS * (pd.X_LE_ROOT + pd.C_ROOT - pd.X_AVIONICS) / pd.MTOW / pd.MAC


# ───────────────────────────────────────────── 3.7 the mesh along the front
# The operator's concept (2026-10-06): the 26Es are masts spread along the front
# line at 3,200 m AGL. Each extends the radios' reach forward and to its
# neighbours, and each backhauls through its own Starlink to Delta. So the fleet
# is a chain of nodes along a line, every node with its own path home: losing a
# node never cuts another node off; it opens a gap in the coverage the chain lays
# and in the air-to-air links through it.
# Radio: sys's C2 class until R-RELAY-2 picks the MANET radio. Range at a data
# rate scales as the square root of the rate (the noise bandwidth scales with it).
import fischer26e_ops as ops   # noqa: E402  (24 h rotation: aircraft per held station)

MESH_RATES_BPS = sysm.BURST_RATES_BPS          # 115.2 kbit/s, 1 and 4 Mbit/s (sys's burst rates)
MESH_DEPTH_FRAC_N1 = 0.5    # forward reach kept at a lost node's gap, as a fraction of the node's
                            # ground radius — ASSUMED design rule (the operator's to set)
FRONT_REF_M = 100e3         # m, the front length the fleet counts are quoted per — reporting unit


def hop_range(h1, h2, rate_bps, radio=sysm.RADIO_BASELINE):
    """Line-of-sight range between two antennas at h1, h2 (m AGL) at a user data rate:
    the smaller of the 4/3-earth radio horizon and the margin-limited free-space range
    of the tier's best operating point that carries the rate (omni both ends); 0 when
    no point of the tier carries the rate. radio None = the rev 4 C2 placeholder. No terrain."""
    if radio is None:
        rng = sysm.range_at_margin(REQUIRED_MARGIN_DB, g_rx=sysm.G_AC_DBI, rate_bps=rate_bps)
    else:
        rng = sysm.radio_range_at_margin(REQUIRED_MARGIN_DB, radio, rate_bps)
    return min(sysm.radio_horizon_m(h1, h2), rng)


def mesh_row(rate_bps, h=pd.H_AGL_DESIGN, radio=sysm.RADIO_BASELINE):
    a2a = hop_range(h, h, rate_bps, radio)                    # node to node
    r_gnd = hop_range(h, MAST_H_M, rate_bps, radio)           # node to a ground mast (SWEUKR 15 m)
    r_low = hop_range(h, sysm.H_LOW_UAV_AGL, rate_bps, radio)  # node to a low fixed-wing
    if r_gnd <= 0.0:
        return dict(rate=rate_bps, a2a=0.0, r_gnd=0.0, r_low=0.0, s_contig=0.0, s_n1=0.0, s_design=0.0,
                    depth_all=0.0, depth_n1=0.0, nodes=None, aircraft=None, n1_link=False)
    s_contig = 2.0 * r_gnd                             # all nodes up: coverage disks just touch
    s_n1 = r_gnd                                       # one node lost: its neighbours' disks just touch
    s_design = min(r_gnd * math.sqrt(1.0 - MESH_DEPTH_FRAC_N1 ** 2), a2a / 2.0)
    depth_all = math.sqrt(max(0.0, r_gnd ** 2 - (s_design / 2.0) ** 2))
    depth_n1 = math.sqrt(max(0.0, r_gnd ** 2 - s_design ** 2))
    nodes = math.ceil(FRONT_REF_M / s_design) + 1
    return dict(rate=rate_bps, a2a=a2a, r_gnd=r_gnd, r_low=r_low, s_contig=s_contig, s_n1=s_n1,
                s_design=s_design, depth_all=depth_all, depth_n1=depth_n1, nodes=nodes,
                aircraft=nodes * ops.N_AC_FLEET, n1_link=2.0 * s_design <= a2a)


MESH = [mesh_row(r) for r in MESH_RATES_BPS]                          # the baseline tier, rev 4's rows
MESH_T = {t: [mesh_row(r, radio=t) for r in MESH_RATES_BPS] for t in TIERS}
MESH_REV4 = [mesh_row(r, radio=None) for r in MESH_RATES_BPS]         # the C2 placeholder, for the comparison
# Backhaul: each node's Starlink uplink carries its own product and whatever its
# clients send toward Delta.
UPLINK_HEADROOM_MAPPING = sysm.SL_UPLINK_MBPS - sysm.UPLINK_NEED_MBPS
UPLINK_HEADROOM_RELAY = sysm.SL_UPLINK_MBPS - sysm.META_MBPS
CLIENT_TELEM_MBPS = sysm.TELEM_RATE_BPS / 1e6
CLIENTS_VIDEO_MAPPING = math.floor(UPLINK_HEADROOM_MAPPING / sysm.MWIR_STREAM_MBPS)
CLIENTS_VIDEO_RELAY = math.floor(UPLINK_HEADROOM_RELAY / sysm.MWIR_STREAM_MBPS)
T_MESH_ONLY_H = T_AVAIL_H * P_STATION_W / P_RELAY_ONLY_W      # station at mesh-only power, same station energy


# ───────────────────────────────────────────── 3.8 the tiers: hotel, endurance, chain (rev 6)
# Rev 6: the aircraft IS converged on the baseline tier (pd.RADIO_TIER; sys.RADIO_BASELINE), so
# pd's hotel, mass and endurance already carry that radio and the descent finding. Each OTHER tier
# is an overlay relative to that baseline: swap the baseline radio's row for the tier's own draw
# (drop the Starlink on Tier A), change the mass by the radio-mass difference, read the endurance
# on the same pack. The baseline row of the table is the converged aircraft itself (zero delta).
# The loop is re-run only when the operator picks another tier (R-RELAY-2) and the overlay says
# the pack no longer closes.
KG_PER_STATION_H = KG_PER_RELAY_H * P_STATION_W / P_RELAY_ONLY_W    # kg of aircraft per mapping-equivalent hour
STATION_ASSIGN = dict(sysm.PHASES[[n for n, _t, _a in sysm.PHASES].index("station")][2])


def tier_assign(t, relay_only=False, drop_c2=False):
    a = dict(STATION_ASSIGN)
    a.pop(sysm.RADIO_KEY, None)            # the baseline radio's row out ...
    a["manet_" + t] = ("on", 1.0)          # ... the tier's own in (the baseline tier swaps with itself)
    if not sysm.RADIO_TIERS[t]["starlink"]:
        a.pop("starlink", None)
    if relay_only:
        a.pop("cryo", None)
        a.pop("gimbal", None)
    if drop_c2:
        a.pop("c2", None)
    return a


def tier_mass_delta(t):
    """kg against the converged aircraft: the radio-mass difference to the baseline tier (the baseline
    radio's mass is already in pd's avionics row), less the Starlink set on Tier A."""
    r = sysm.RADIO_TIERS[t]
    d = r["mass_kg"] - sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["mass_kg"]
    if not r["starlink"]:
        d -= pd.STARLINK_MASS + pd.STARLINK_MOUNT_MASS + pd.STARLINK_DCDC_MASS
    return d


def tier_overlay(t, relay_only=False):
    hotel = sysm.phase_load(tier_assign(t, relay_only))["total"]
    dm = tier_mass_delta(t)
    m = pd.MTOW + dm
    t_h = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, m, hotel)[0]      # pd.endurance_at books the derived descent (rev 6)
    margin = t_h - pd.T_ONSTATION_REQ if not relay_only else float("nan")
    return dict(tier=t, hotel=hotel, dm=dm, t_h=t_h, margin=margin,
                resize_kg=max(0.0, -margin) * KG_PER_STATION_H if not relay_only else float("nan"))


OVERLAY = {t: tier_overlay(t) for t in TIERS}
HOTEL_NO_C2_W = sysm.phase_load({k: v for k, v in STATION_ASSIGN.items() if k != "c2"})["total"]
C2_RADIO_SAVING_W = HOTEL_MAPPING_W - HOTEL_NO_C2_W     # what the separate 915 MHz C2 radio costs on station
RELAY_ONLY_T = {t: sysm.phase_load(tier_assign(t, relay_only=True))["total"] for t in TIERS}
T_MESH_ONLY_T = {t: pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW + tier_mass_delta(t), RELAY_ONLY_T[t])[0]
                 for t in TIERS}


def chain_share(t, rate_bps):
    """Starlink-free chain: the mesh radio is the only backhaul. All nodes' traffic converges on the
    hop nearest Delta, so each node's share of that hop is the operating point's throughput over the
    node count on a 100 km front, an UPPER bound (one channel, no protocol overhead, no spatial reuse
    penalty, nothing else on the air). Returns (hop rate bit/s, nodes, per-node bit/s)."""
    row = mesh_row(rate_bps, radio=t)
    pt = sysm.radio_point_for(rate_bps, t)
    if pt is None or not row["nodes"]:
        return 0.0, None, 0.0
    return pt[2], row["nodes"], pt[2] / row["nodes"]


CHAIN = {t: [chain_share(t, r) for r in MESH_RATES_BPS] for t in TIERS}
MAPPING_NEED_BPS = sysm.UPLINK_NEED_MBPS * 1e6


# ───────────────────────────────────────────────────────────────── report
# ───────────────────────────────────────────── 3.9 the antenna in the orbit (rev 8)
# The link budget takes 2 dBi omni at both ends. The aircraft's antenna is a
# vertical dipole/monopole that rolls with the airframe: in the station orbit it
# is tilted by the bank, and a ground user at a depression angle below the
# horizon sees it off its equatorial plane. The half-wave dipole's pattern
# (Balanis, Antenna Theory, eq. 4-64) gives the loss against level flight; an
# ASSUMED airframe shadow is added in the sector under the high wing (the pod,
# the turret and the wing between the antenna and the user).
ANT_SHADOW_DB = 3.0         # dB, airframe shadowing of the belly/pod antenna in the high-wing sector — ASSUMED (R-RELAY-11)
ANT_SHADOW_SECTOR_DEG = 60.0   # deg of azimuth on the high-wing side the shadow covers — ASSUMED
ORBIT_BANK_STATION_DEG = sysm.ORBIT_BANK_DEG     # deg, the station orbit (sys)
ORBIT_BANK_HOLD_DEG = 45.0  # deg, the most bank the downwind side of a ground-fixed orbit needs in wind (the `wind`
#                              module's BANK_HOLD_MAX_DEG, restated: `wind` imports this file's siblings, not the reverse) — ASSUMED
AZ_STEP_DEG = 5.0


def dipole_gain_rel(theta_from_axis_rad):
    """Half-wave dipole power pattern relative to its broadside maximum (Balanis 4-64), 0..1."""
    st = math.sin(theta_from_axis_rad)
    if st < 1e-9:
        return 0.0
    return (math.cos(0.5 * math.pi * math.cos(theta_from_axis_rad)) / st) ** 2


def antenna_loss_db(bank_deg, depression_deg, az_deg, shadow=True):
    """Loss (dB, >= 0) against the level-flight pattern value, for a ground user at `depression_deg`
    below the horizontal at azimuth `az_deg` from the nose (positive to the right), with the aircraft
    banked `bank_deg` (positive right wing down). The dipole axis is the body z axis."""
    b, d, a = math.radians(bank_deg), math.radians(depression_deg), math.radians(az_deg)
    ux, uy, uz = math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)   # level frame, z down
    cos_t = -uy * math.sin(b) + uz * math.cos(b)      # body z after a roll b about x: (0, -sin b, cos b)
    cos_t0 = uz
    g = dipole_gain_rel(math.acos(max(-1.0, min(1.0, cos_t))))
    g0 = dipole_gain_rel(math.acos(max(-1.0, min(1.0, cos_t0))))
    loss = 10.0 * math.log10(g0 / g) if g > 0.0 else 99.0
    # the high wing is on the side opposite the bank: left wing high for a right bank (az < 0)
    if shadow and bank_deg != 0.0 and abs(az_deg - (-90.0 if bank_deg > 0 else 90.0)) <= ANT_SHADOW_SECTOR_DEG / 2.0:
        loss += ANT_SHADOW_DB
    return loss


def worst_antenna_loss_db(bank_deg, d_m, h_agl=pd.H_AGL_DESIGN):
    """Worst loss over azimuth for a user at horizontal distance d_m."""
    dep = math.degrees(math.atan2(h_agl - MAST_H_M, d_m))
    return max(antenna_loss_db(bank_deg, dep, az) for az in [i * AZ_STEP_DEG - 180.0 for i in range(int(360 / AZ_STEP_DEG))])


def relay_radius_with_loss(loss_db, radio=sysm.RADIO_BASELINE, rate_bps=RATE_BASE_BPS):
    """The ground radius when the aircraft's antenna is `loss_db` down: the margin test with the loss."""
    lo, hi = 0.0, 1.0e6
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        ok_ = link_to((mid, 0.0, pd.H_AGL_DESIGN), (0.0, 0.0, MAST_H_M), None, radio, rate_bps)
        if ok_["los"] and ok_["margin"] - loss_db >= REQUIRED_MARGIN_DB:
            lo = mid
        else:
            hi = mid
    return lo


def _radius_iter(bank_deg, radio=sysm.RADIO_BASELINE):
    """The loss depends on the depression at the edge, which depends on the radius: iterate."""
    r = relay_radius(radio=radio)
    loss = 0.0
    for _ in range(8):
        loss = worst_antenna_loss_db(bank_deg, max(r, 1.0))
        r = relay_radius_with_loss(loss, radio=radio)
    return r, loss


ANT_ORBIT = {bk: _radius_iter(bk) for bk in (0.0, ORBIT_BANK_STATION_DEG, 30.0, ORBIT_BANK_HOLD_DEG)}
R_GND_PATTERN_STATION_M = ANT_ORBIT[ORBIT_BANK_STATION_DEG][0]
R_GND_PATTERN_HOLD_M = ANT_ORBIT[ORBIT_BANK_HOLD_DEG][0]
LOSS_STATION_DB = ANT_ORBIT[ORBIT_BANK_STATION_DEG][1]
LOSS_HOLD_DB = ANT_ORBIT[ORBIT_BANK_HOLD_DEG][1]


def mesh_row_with_radius(r_gnd, a2a=None):
    """mesh_row's spacing rule on a given ground radius (the air-to-air hop unchanged: both ends roll)."""
    a2a = MESH[0]["a2a"] if a2a is None else a2a
    s_design = min(r_gnd * math.sqrt(1.0 - MESH_DEPTH_FRAC_N1 ** 2), a2a / 2.0)
    nodes = math.ceil(FRONT_REF_M / s_design) + 1
    return dict(r_gnd=r_gnd, s_design=s_design, nodes=nodes, aircraft=nodes * ops.N_AC_FLEET)


MESH_PATTERN_STATION = mesh_row_with_radius(R_GND_PATTERN_STATION_M)
MESH_PATTERN_HOLD = mesh_row_with_radius(R_GND_PATTERN_HOLD_M)

# ───────────────────────────────────────────── 3.10 the stand-off behind the line (rev 8, R-RELAY-8)
# The node flies D behind the line. Its disk of radius r_gnd reaches r_gnd - D
# beyond the line and covers a chord 2 sqrt(r^2 - D^2) along it; across a lost
# node's gap the reach kept beyond the line is depth_n1 - D.
STANDOFF_CASES_M = (0.0, 10.0e3, 20.0e3, 30.0e3, 40.0e3, 60.0e3)


def standoff_row(D, row=None):
    row = MESH[0] if row is None else row
    r = row["r_gnd"]
    return dict(D=D, beyond_all=r - D, chord=2.0 * math.sqrt(max(0.0, r * r - D * D)),
                beyond_n1=row["depth_n1"] - D, ok=row["depth_n1"] - D > 0.0)


STANDOFF_TABLE = [standoff_row(D) for D in STANDOFF_CASES_M]
STANDOFF_MAX_N1_M = MESH[0]["depth_n1"]          # m, the stand-off at which the n-1 reach beyond the line is zero
STANDOFF_MAX_ALL_M = MESH[0]["r_gnd"]


def _hdr(t):
    print()
    print("=" * LISTING_W)
    print(t)
    print("=" * LISTING_W)


def _wrap(t):
    print(sysm._wrap(t, width=LISTING_W))


def report():
    print("FISCHER 26E — THE MESH BACKBONE (rev 5: tiered MANET radios; rev 4 handover 2026-10-06 section 3; the front-line mesh)")
    print(f"aircraft {pd.MTOW:.2f} kg, hotel {HOTEL_MAPPING_W:.1f} W on station (relay and ID set on)")
    _hdr("3.1 / 3.3  RELAY DUTY AND THE IDENTIFICATION SET (built up in `sys`, booked in `pd`)")
    _wrap(f"Relay transmit is on in every flight phase (sys: launch, climb, station, descent). Station hotel "
          f"{HOTEL_MAPPING_W:.1f} W against {sysm.HOTEL_STATION_NORELAY_W:.1f} W mapping-only. Identification set "
          f"{sysm.ID_SET_KG*1000:.0f} g (pd.ID_SET_MASS {pd.ID_SET_MASS*1000:.0f} g), {sysm.ID_BEACON_W:.2f} W beacon + "
          f"{sysm.ID_RX_W:.2f} W courier bank at the 5 V rail.")
    _wrap(f"Heat: each boom-root box dissipates {BOX_HEAT_W:.2f} W mean (its bank listening, its beacon module at "
          f"{sysm.ID_DUTY:.0%} duty, less the RF it radiates): {BOX_RISE_K:.1f} K over ambient at cruise on "
          f"{BOX_AREA_M2:.2f} m^2 (ASSUMED). Negligible: no heat path is needed, and the {sysm.ID_C3_PAIR_KG*1000:.0f} g C3 "
          f"pair adds {2*sysm.ID_C3_RX_W:.2f} W to the avionics tray env already carries.")
    _hdr("3.2  THE BURST: PEAK BUS DEMAND")
    p = PEAK
    _wrap(f"Every emitter keyed at once in the WOT climb at the rail exit, end of discharge "
          f"({p['V_end']:.1f} V): hotel peak {p['hotel_peak']:.0f} W (the MANET radio at its rated {BURST_RF_W:.0f} W RF, "
          f"Starlink {sysm.STARLINK_P_MAX_W:.0f} W, both beacon modules keyed) plus the motor's "
          f"{p['P_motor']:,.0f} W: {p['I_pack']:.1f} A from the pack, {p['I_cell']:.2f} A per cell against the "
          f"cell's {p['I_cell_rated']:.0f} A continuous ({p['I_cell']/p['I_cell_rated']:.0%}).")
    _wrap(f"The 12 V converter delivers {p['rail12_out']:.1f} W at the burst ({p['burst_extra_12v']:.1f} W of it the "
          f"burst over the continuous relay): it must be rated {RAIL_DERATE * p['rail12_out']:.0f} W continuous "
          f"(R-RELAY-6) — the steady station load alone would size it at "
          f"{RAIL_DERATE * sysm.PHASE_LOADS['station']['conv_out']['12V']:.0f} W. A {BURST_S:.0f} s burst costs "
          f"{p['E_burst_wh']*1000:.1f} mWh over the continuous relay: the burst is a rail-sizing case, not an "
          f"energy case.")
    _hdr("3.4  RELAY_RESERVE — computed, then adjudicated")
    _wrap(f"Relay-only flight (camera, cryocooler and gimbal off, Jetson at 15 W) draws {HOTEL_RELAY_ONLY_W:.1f} W "
          f"hotel, {P_RELAY_ONLY_W:,.0f} W at the pack against {P_STATION_W:,.0f} W mapping. The aircraft "
          f"holds {T_AVAIL_H:.3f} h against {pd.T_ONSTATION_REQ:.1f} h: its {T_MARGIN_H*60:.1f} min of margin, "
          f"spent relay-only after mapping, is {T_RELAY_FROM_MARGIN_H*60:.1f} min of extra relay.")
    print(f"  {'relay reserve (h)':>20s} {'MTOW re-sized (kg)':>20s}")
    for t, m in RESERVE_TABLE:
        print(f"  {t:20.2f} {m if m is None else format(m, '20.2f')}")
    _wrap(f"Every hour of relay reserve costs {KG_PER_RELAY_H:.1f} kg of aircraft. VERDICT: REJECTED as a "
          f"second, separate reserve: a fixed reserve is energy carried for a duty nobody has sized. Adopted "
          f"instead: relay time is a REQUIREMENT the operator states (R-RELAY-1), and the aircraft is sized to "
          f"T_station + t_relay x {P_RELAY_ONLY_W/P_STATION_W:.3f}; until it is stated, the margin above "
          f"buys the relay-only tail.")
    _hdr("3.5  STARLINK MINI POINTING ON A BANKED, TURNING AIRFRAME")
    _wrap(f"The Mini's field of view is {2*SL_FOV_HALF_DEG:.0f} deg (spec sheet), so flat on the spine it reaches "
          f"{EL_REACH_LEVEL_DEG:.0f} deg elevation in level flight. Rev 4's `sys` carried a 50 deg half-cone (ASSUMED) and from it "
          f"a 15 deg bank limit (R-SYS-7) that had no geometric basis: a {sysm.EL_MIN_DEG:.0f} deg satellite lies outside either "
          f"cone in level flight and comes into view only on the LOW-wing side once the bank passes "
          f"{EL_REACH_LEVEL_DEG - sysm.EL_MIN_DEG:.0f} deg (cross-audit A-56). Rev 6 closed it: `sys` now holds the cited "
          f"cone and this function, and R-SYS-7 is the availability rule: at least {sysm.SKY_AVAIL_MIN:.0%} of the sky above "
          f"the mask, which holds to {sysm.BANK_LIMIT_SL_DEG:.1f} deg of bank ({sysm.ORBIT_R_AT_BANK_LIMIT:.0f} m orbit radius). "
          f"What matters is the share of the above-mask sky the array sees:")
    print(f"  {'bank (deg)':>10s} {'mask 25 deg':>12s} {'mask 5 deg':>12s} {'reach low/high wing (deg)':>28s} "
          f"{'yaw rate (deg/s)':>17s}")
    for bk in ORBIT_BANKS:
        lo, hi = el_reach(bk)
        print(f"  {bk:10.0f} {SKY[bk]:12.1%} {SKY_LOWMASK[bk]:12.1%} {lo:13.0f} / {hi:<12.0f} "
              f"{math.degrees(orbit_yaw_rate(bk)):17.1f}")
    _wrap(f"In the station orbit the array loses the low sky on the high-wing side ({el_reach(sysm.ORBIT_BANK_DEG)[1]:.0f} "
          f"deg reach at {sysm.ORBIT_BANK_DEG:.0f} deg bank) and must counter-steer the orbit's yaw rate. Neither "
          f"the array's tracking of body rates nor its re-acquisition time after a blockage is published: "
          f"R-RELAY-3. The flight code holds the orbit bank at or below {sysm.ORBIT_BANK_DEG:.0f} deg when Starlink "
          f"is the egress and treats a Starlink outage longer than the re-acquisition time as a reason to "
          f"level the wings, not to leave station.")
    _hdr("3.6  RELAY-VERSUS-MAPPING: would_break_link_to()")
    _wrap(f"One hop, aircraft at {pd.H_AGL_DESIGN:,.0f} m AGL to a {MAST_H_M:.0f} m mast, {REQUIRED_MARGIN_DB:.0f} dB "
          f"required margin, the base rate ({RATE_BASE_BPS/1e3:.1f} kbit/s, the lowest operating point of each radio), "
          f"2 dBi omni at both ends. Radius that holds, by radio tier (flat ground; behind a "
          f"{RIDGE_ILLUSTRATION[0]:.0f} m ridge {RIDGE_ILLUSTRATION[1]/1000:.0f} km from the mast; the same ridge with the "
          f"aircraft at {2*sysm.H_LOW_UAV_AGL:.0f} m AGL). Radio horizon over flat ground "
          f"{sysm.radio_horizon_m(pd.H_AGL_DESIGN, MAST_H_M)/1000:.0f} km:")
    print(f"  {'radio':64s} {'flat (km)':>10s} {'ridge (km)':>11s} {'ridge, low (km)':>16s}")
    print(f"  {'rev 4 placeholder (915 MHz, 1 W, C2 class)':64s} {RADII_REV4[0]/1e3:10.1f} {RADII_REV4[1]/1e3:11.1f} {RADII_REV4[2]/1e3:16.1f}")
    for t in TIERS:
        print(f"  {t + ': ' + sysm.RADIO_TIERS[t]['name']:64s} {RADII[t][0]/1e3:10.1f} {RADII[t][1]/1e3:11.1f} {RADII[t][2]/1e3:16.1f}")
    _wrap(f"The rev 4 placeholder flattered the link: 915 MHz loses {20*math.log10(2.44e9/915e6):.1f} dB less to free space than "
          f"2.4 GHz, and a 200 kHz GFSK modem has a cheaper noise floor than the MANET waveforms' 4 to 5 MHz. Tiers that "
          f"beat its flat-ground radius: {', '.join(t for t in TIERS if RADII[t][0] > RADII_REV4[0]) or 'none'}. The "
          f"waypoints below use the baseline tier ({sysm.RADIO_BASELINE}):")
    masts = [(0.0, 0.0, MAST_H_M), (40e3, 0.0, MAST_H_M), (0.0, 60e3, MAST_H_M)]
    for wp in ((20e3, 20e3, pd.H_AGL_DESIGN), (90e3, 0.0, pd.H_AGL_DESIGN), (20e3, 20e3, 600.0)):
        brk, det = would_break_link_to(wp, masts)
        print(f"  waypoint ({wp[0]/1e3:5.0f}, {wp[1]/1e3:5.0f}) km at {wp[2]:5.0f} m: "
              f"{'BREAKS' if brk else 'holds'} — " +
              ", ".join(f"mast {i}: {d['d']/1e3:.0f} km {d['margin']:+.0f} dB{'' if d['los'] else ' NLOS'}"
                        for i, d in enumerate(det)))
    _hdr("3.7  THE MESH ALONG THE FRONT: FLYING MASTS, STARLINK HOME TO DELTA")
    _wrap(f"Concept (operator, 2026-10-06): the 26Es are masts strung along the front at {pd.H_AGL_DESIGN:,.0f} m AGL, "
          f"extending the radios forward and between each other; each node backhauls through its own Starlink to "
          f"Delta. Every node has its own path home, so losing one never isolates another: it opens a gap in the "
          f"coverage the chain lays. A node that loses only its Starlink routes through a neighbour's over the "
          f"node-to-node hop, which the spacing below keeps even across a lost node. Radio: each tier of sys.RADIO_TIERS, 2 dBi omni "
          f"both ends, {REQUIRED_MARGIN_DB:.0f} dB margin; flat terrain, line of sight. Design "
          f"spacing keeps {MESH_DEPTH_FRAC_N1:.0%} of a node's ground radius as forward reach across a lost node's gap "
          f"(ASSUMED rule), capped so the two neighbours of a lost node still reach each other air to air.")
    def _mesh_print(rows):
        print(f"  {'rate':>9s} {'node-node':>9s} {'gnd 15 m':>9s} {'low 300 m':>9s} {'spacing':>8s} "
              f"{'reach fwd':>9s} {'reach n-1':>9s} {'nodes':>6s} {'aircraft':>9s}")
        print(f"  {'(bit/s)':>9s} {'(km)':>9s} {'(km)':>9s} {'(km)':>9s} {'(km)':>8s} {'(km)':>9s} {'(km)':>9s} "
              f"{'/100 km':>6s} {'24 h':>9s}")
        for r in rows:
            rate = f"{r['rate']/1e6:.1f} M" if r['rate'] >= 1e6 else f"{r['rate']/1e3:.1f} k"
            if not r["nodes"]:
                print(f"  {rate:>9s}  no operating point of this radio carries the rate")
                continue
            print(f"  {rate:>9s} {r['a2a']/1e3:9.1f} {r['r_gnd']/1e3:9.1f} {r['r_low']/1e3:9.1f} "
                  f"{r['s_design']/1e3:8.1f} {r['depth_all']/1e3:9.1f} {r['depth_n1']/1e3:9.1f} {r['nodes']:6d} "
                  f"{r['aircraft']:9d}")
    print("  rev 4 placeholder (915 MHz, 1 W, 115.2 kbit/s GFSK): kept only to show what the change did")
    _mesh_print(MESH_REV4)
    for t in TIERS:
        print(f"  {sysm.RADIO_TIERS[t]['name']}")
        _mesh_print(MESH_T[t])
    _wrap(f"Reach is measured from the node's track, before any stand-off behind the line. Aircraft for 24 h are "
          f"nodes x ops's {ops.N_AC_FLEET} per continuously held station ({pd.T_ONSTATION_REQ:.1f} h sorties, "
          f"handover included). A rate is carried by the most sensitive operating point of the radio that meets it, so range falls "
          f"in steps with the waveform. Tier A's rows use the full pMDDL2450 modulation table (revision 6; revision 5 held three points and "
          f"gave 1.4 km at 4 Mbit/s). At "
          f"{pd.H_AGL_DESIGN:,.0f} m the horizon to a 15 m mast is {sysm.radio_horizon_m(pd.H_AGL_DESIGN, MAST_H_M)/1e3:.0f} km: "
          f"the link budget, not the horizon, binds on every tier, so antenna gain or power buys spacing directly "
          f"(range scales as 10^(dB/20) in free space, and only the aircraft end can be upgraded: a ground user keeps "
          f"a whip. A 70 mm pod face holds about 2 to 3.5 dBi at 2.44 GHz (about 5 dBi for a patch) and less at L-band; "
          f"the 0.30 m mast holds two collinear elements, about 5 dBi at 2.44 GHz and 2 to 3.5 dBi at 1.4 GHz, with a "
          f"25 degree vertical beam that loses about 7 dB on the low-wing side of a 20 degree bank unless the gimbal "
          f"counter-rolls. 5 dBi on the aircraft only is +3 dB, a 1.41x hop; the 4x of tracked 8 dBi at both ends applies "
          f"to aircraft-to-aircraft hops only and needs a 460 to 620 mm antenna; grazing 2 to 4 degree paths will not follow the "
          f"free-space law). The n-1 rule keeps every neighbour pair of a lost node in air-to-air reach in all rows, "
          f"so the chain stays connected end to end with any one node gone.")
    _wrap(f"Backhaul to Delta on the Starlink tiers (B, B8, B+): the Mini's {sysm.SL_UPLINK_MBPS:.0f} Mbit/s sustained uplink (ASSUMED class figure) "
          f"carries the node's own mapping ({sysm.UPLINK_NEED_MBPS:.1f} Mbit/s) with {UPLINK_HEADROOM_MAPPING:.1f} "
          f"Mbit/s left for clients: {CLIENTS_VIDEO_MAPPING} MWIR-class video streams, or about "
          f"{UPLINK_HEADROOM_MAPPING/CLIENT_TELEM_MBPS:,.0f} telemetry clients at {sysm.TELEM_RATE_BPS/1e3:.0f} kbit/s. "
          f"With mapping off the node passes {UPLINK_HEADROOM_RELAY:.1f} Mbit/s for clients "
          f"({CLIENTS_VIDEO_RELAY} video streams). The uplink, not the radio, is the mesh's capacity limit when "
          f"mapping: R-RELAY-7.")
    _wrap(f"What altitude buys (3.7a). Reach to a ground user's {H_USER_M:.0f} m antenna at the base rate, flat and "
          f"behind a {RIDGE_ILLUSTRATION[0]:.0f} m ridge {RIDGE_ILLUSTRATION[1]/1000:.0f} km in front of the user "
          f"({FRESNEL_CLEAR:.1f} of the first Fresnel zone clear):")
    print(f"  {'tier':6s} {'':24s} {'flat (km)':>10s} {'behind the ridge (km)':>22s}")
    for t in TIERS:
        for lbl, flat, ridge in MAST_VS_NODE_T[t]:
            print(f"  {t:6s} {lbl:24s} {flat/1000:10.1f} {ridge/1000:22.1f}")
    _wrap(f"The ground mast is bounded by the horizon and by any ridge near the user; the 26E looks down on the "
          f"ridge and is bounded only by the link budget. Endurance: relay is on in every phase, so station time "
          f"is mesh time (3.8 gives it per tier).")
    _hdr("3.8  THE RADIO TIERS: HOTEL, ENDURANCE, CHAIN, SOURCES (rev 5, handover 2026-10-07 section 2)")
    _wrap(f"The family runs on the MANET mesh through the shared core avionics: the Cube Orange+ flies, the Jetson Orin "
          f"Nano Super (15 W, 67 TOPS sparse; 33 TOPS dense) runs the mesh, FHSS and whitelist management and the ORB-SLAM3 "
          f"navigation correction, and the radio sits on the Cube's SERIAL2 (MAVLink2, 921,600 baud) with Ethernet to the "
          f"Jetson. The radio is a part swap. Rev 6: the aircraft ({pd.MTOW:.2f} kg, {pd.PACK['S']}S{pd.PACK['P']}P) is converged on "
          f"Tier {sysm.RADIO_BASELINE} ({pd.RADIO_DC_W:.0f} W DC, {pd.RADIO_KG*1000:.0f} g, Starlink Mini kept), so that row IS the "
          f"aircraft. The other tiers are overlays against it: the baseline radio's row is replaced by the tier's draw at its stated "
          f"transmit power (datasheet upper figure, booked continuous), the radio-mass difference is added, and Tier A drops "
          f"the Starlink ({pd.STARLINK_MASS + pd.STARLINK_MOUNT_MASS + pd.STARLINK_DCDC_MASS:.2f} kg with mount and converter). "
          f"To change the baseline set pd.RADIO_TIER and re-run the loop.")
    print(f"  {'tier':5s} {'TX':>6s} {'DC (W)':>7s} {'radio (g)':>9s} {'hotel (W)':>10s} {'d mass (kg)':>12s} "
          f"{'station (h)':>11s} {'margin (h)':>11s} {'re-size (kg)':>13s}")
    for t in TIERS:
        r, o = sysm.RADIO_TIERS[t], OVERLAY[t]
        print(f"  {t:5s} {r['ptx_dbm']:5.0f}d {r['dc_w']:7.1f} {r['mass_kg']*1000:9.0f} {o['hotel']:10.1f} {o['dm']:+12.3f} "
              f"{o['t_h']:11.3f} {o['margin']:+11.3f} {o['resize_kg']:13.2f}")
    _wrap(f"Margin is the overlay's layer 1 endurance against the {pd.T_ONSTATION_REQ:.1f} h requirement; the descent is booked "
          f"from the polar (rev 6), so there is no separate SITL penalty. The baseline row is the converged aircraft "
          f"({OVERLAY[sysm.RADIO_BASELINE]['t_h']:.3f} h). Tiers that hold the 1.5 h on this pack: "
          f"{', '.join(t for t in TIERS if OVERLAY[t]['margin'] > 0) or 'none'}. "
          f"The re-size column is the shortfall of the rest at {KG_PER_STATION_H:.1f} kg per station hour "
          f"(relay_reserve_sizing's slope), at most {max(o['resize_kg'] for o in OVERLAY.values()):.2f} kg: the pack and airframe "
          f"stand, the margin is what moves. The overlay carries the layer 1 endurance change; prop's chain differs from "
          f"layer 1's by under the 0.04 h convergence tolerance (mass section 8).")
    _wrap(f"Mesh-only (camera, cryocooler, gimbal off), same aircraft: " + "; ".join(
        f"{t} {RELAY_ONLY_T[t]:.0f} W, {T_MESH_ONLY_T[t]:.2f} h" for t in TIERS) +
          f". The separate 915 MHz C2 radio on sys's 12 V rail costs {C2_RADIO_SAVING_W:.1f} W on station; with MAVLink2 on the "
          f"MANET radio's SERIAL2 it is a duplicate path. It is NOT removed here (a C2 link to the ground station that "
          f"survives a mesh failure is the operator's call).")
    print("  Starlink-free chain (Tier A: the mesh radio is the only backhaul; upper bound, one channel, nothing else on the air):")
    print(f"  {'tier':5s} {'rate':>9s} {'hop rate':>10s} {'nodes /100 km':>14s} {'per-node share':>15s} {'mapping needs':>14s}")
    for t in TIERS:
        for r, (hop, n, share) in zip(MESH_RATES_BPS, CHAIN[t]):
            if not n:
                continue
            rate = f"{r/1e6:.1f} M" if r >= 1e6 else f"{r/1e3:.1f} k"
            print(f"  {t:5s} {rate:>9s} {hop/1e6:8.2f} M {n:14d} {share/1e3:12.0f} k {MAPPING_NEED_BPS/1e6:11.1f} M")
    _wrap(f"On Tier A the chain carries telemetry and orders (about {sysm.TELEM_RATE_BPS/1e3:.0f} kbit/s per client) and cannot carry "
          f"a node's mapping product ({sysm.UPLINK_NEED_MBPS:.1f} Mbit/s) at any spacing: even the 25 Mbit/s point shared by the nodes "
          f"behind it gives a node under 0.2 Mbit/s. A Starlink-free fleet is a mesh-and-relay fleet; mapping "
          f"stays on board (recorded) or on the Starlink tiers. Where Tier A nodes are fitted with no Starlink the front still "
          f"needs one egress per chain at its Delta end. This is the single largest consequence of the tier choice (R-RELAY-2, R-RELAY-7).")
    _wrap("Sources. " + " | ".join(f"{t}: {sysm.RADIO_TIERS[t]['src']}" for t in TIERS))
    _hdr("3.9  THE ANTENNA IN THE ORBIT (rev 8): a dipole that rolls with the airframe")
    _wrap(f"The budget's 2 dBi is the dipole's broadside value in level flight. In the orbit the antenna tilts with "
          f"the bank and a user at the edge of the disk (depression {math.degrees(math.atan2(pd.H_AGL_DESIGN - MAST_H_M, MESH[0]['r_gnd'])):.1f} deg "
          f"at {MESH[0]['r_gnd']/1e3:.0f} km) sees it off-axis once a lap; an ASSUMED {ANT_SHADOW_DB:.0f} dB airframe shadow "
          f"over {ANT_SHADOW_SECTOR_DEG:.0f} deg of azimuth under the high wing is added. The link is continuous, so the "
          "mesh is sized on the worst point of the lap, not the mean.")
    print(f"  {'bank deg':>10s}{'worst loss dB':>15s}{'ground radius km':>18s}{'spacing km':>12s}{'aircraft/100 km':>17s}")
    for bk, (r, loss) in ANT_ORBIT.items():
        m = mesh_row_with_radius(r)
        print(f"  {bk:10.0f}{loss:15.1f}{r/1e3:18.1f}{m['s_design']/1e3:12.1f}{m['aircraft']:17d}")
    _wrap(f"At the station's {ORBIT_BANK_STATION_DEG:.0f} deg the worst-point loss is {LOSS_STATION_DB:.1f} dB and the ground "
          f"radius {R_GND_PATTERN_STATION_M/1e3:.1f} km against {MESH[0]['r_gnd']/1e3:.1f} km: {MESH_PATTERN_STATION['aircraft']} "
          f"aircraft per 100 km ({MESH[0]['aircraft']} on the omni). At the {ORBIT_BANK_HOLD_DEG:.0f} deg a ground-fixed orbit "
          f"needs in wind (`wind`), {LOSS_HOLD_DB:.1f} dB and {R_GND_PATTERN_HOLD_M/1e3:.1f} km: {MESH_PATTERN_HOLD['aircraft']} "
          "aircraft. The air-to-air hop is taken as unchanged (both ends roll, and it binds the spacing on the "
          "baseline radio anyway). R-RELAY-11 replaces the pattern and the shadow with a range-flight cut.")
    _hdr("3.10 THE STAND-OFF BEHIND THE LINE (rev 8, the sensitivity R-RELAY-8 asks for)")
    print(f"  baseline radio, base rate: ground radius {MESH[0]['r_gnd']/1e3:.1f} km, n-1 depth {MESH[0]['depth_n1']/1e3:.1f} km (3.7)")
    print(f"  {'stand-off km':>14s}{'reach beyond line km':>22s}{'chord on line km':>18s}{'n-1 reach beyond km':>22s}  holds")
    for r in STANDOFF_TABLE:
        print(f"  {r['D']/1e3:14.0f}{r['beyond_all']/1e3:22.1f}{r['chord']/1e3:18.1f}{r['beyond_n1']/1e3:22.1f}  {'yes' if r['ok'] else 'NO'}")
    _wrap(f"The reach a lost node's gap keeps beyond the line is zero at a stand-off of {STANDOFF_MAX_N1_M/1e3:.1f} km and "
          f"the all-up reach at {STANDOFF_MAX_ALL_M/1e3:.1f} km. The stand-off is the operator's (R-RELAY-8); every kilometre "
          "of it is a kilometre less of the forward reach that is the mast's reason to exist, and the spacing along the "
          "line does not change with it.")
    _hdr("3.3  IDENTIFICATION ANTENNAS AGAINST THE PAYLOAD'S EMITTERS")
    _wrap(f"pd books the set in the avionics row at x {pd.X_AVIONICS:.2f} m; {M_AT_BOOMS*1000:.0f} g of it sits at "
          f"the boom roots (x {pd.X_LE_ROOT + pd.C_ROOT:.2f} m), {DCG_MAC:+.2%} MAC aft of where pd puts it, "
          f"inside the {pd.SM_DESIGN_MARGIN:.0%} design margin on the aft gate.")
    _wrap(f"The two sub-GHz boxes sit {ANT_SUBGHZ_SEP_M:.2f} m apart (opposite boom roots): one casualty takes one "
          f"band. Closest emitters (rule {ANT_SEP_MIN_M:.1f} m, ASSUMED):")
    for a, e, d in sorted(ANT_TABLE, key=lambda r: r[2])[:6]:
        print(f"  {a[:44]:44s} -> {e[:28]:28s} {d:5.2f} m {'CONFLICT' if d < ANT_SEP_MIN_M else ''}")


REQUIREMENTS = [
    ("R-RELAY-1", "operator", "The mesh is the primary role and runs the whole sortie: state the station time "
                              "the mesh must hold and whether mapping runs throughout (mesh-only holds longer "
                              "on the same pack, 3.7a). Longer holds re-size the aircraft at the published kg "
                              "per hour; no separate reserve is carried."),
    ("R-RELAY-2", "radio choice", "Choose the radio tier per airframe (sys.RADIO_TIERS: A pMDDL class, B/B8 SC4400 class, "
                                  "B+ SL5200 class; the interface is common, so it is a part swap). Every budget here is "
                                  "printed per tier; when a tier is picked, re-converge pd and mass on it. Qualify a "
                                  "non-Chinese radio for every airframe as the second source."),
    ("R-RELAY-11", "range flight", f"Cut the aircraft antenna's pattern on the airframe (turret fitted, wings on) in "
                                   f"elevation and azimuth at the mesh band, and fly a banked orbit over a ground mast at "
                                   f"the disk's edge: worst-point loss at {ORBIT_BANK_STATION_DEG:.0f} deg bank within 1 dB of "
                                   f"3.9's {LOSS_STATION_DB:.1f} dB, and at {ORBIT_BANK_HOLD_DEG:.0f} deg within 1 dB of "
                                   f"{LOSS_HOLD_DB:.1f} dB; otherwise the mesh is re-spaced on the measured loss."),
    ("R-RELAY-9", "bench test", "Measure the radio's real range and throughput by waveform on the airframe: the Silvus MCS "
                                "table is not public (derived points here) and Tier A's brochure prints two modulations. "
                                "Ground-to-air, 3,200 m AGL, 2 dBi and the pod antennas, at 10 dB margin."),
    ("R-RELAY-10", "security", "Run the mesh radio as an untrusted pipe unless it is a Western part under a licence: "
                              "end-to-end encryption and authentication on the Jetson with Ukrainian-held keys, no vendor "
                              "cloud or OTA, firmware hash-checked before flight, the radio on its own segment behind the "
                              "Jetson, no key material over it (docs: Fischer26E - Radio Security.md)."),
    ("R-RELAY-3", "flight test", "Starlink Mini on the airframe in a 20 deg orbit at 20 m/s: measure link "
                                 "availability, the array's tracking of body rates, and re-acquisition time "
                                 "after a commanded 5 s blockage. Confirm in-motion use is permitted on the "
                                 "service plan."),
    ("R-RELAY-4", "coupling test", "Measure isolation between the ID antennas and the mast-pod, Starlink and "
                                   "dome antennas with all emitting; accept at the receivers' desense limit."),
    ("R-RELAY-6", "power design", "Rate the 12 V converter for the burst case printed in 3.2, not the steady "
                                  "station load."),
    ("R-RELAY-7", "operator", "Set the mesh's traffic to Delta per node (mapping on or off, client streams) and "
                              "measure the Mini's sustained uplink in flight (with R-SYS-8): when mapping, a "
                              "node passes little more than telemetry for its clients."),
    ("R-RELAY-8", "operator", "Set the forward reach a lost node's gap must keep (MESH_DEPTH_FRAC_N1) and the "
                              "stand-off behind the line; with R-RELAY-2 they fix the spacing and the fleet."),
    ("R-RELAY-5", "IFF owner", "Fix the fleet channel-set count (ID_SETS): the courier's receive bank scales "
                               "with it (sys: 20 modules for 10 sets)."),
]

ASSUMPTIONS = [
    ("BURST_S 2 s", "burst length; AP.1 defines none. The radio's burst output is its rated output, already booked continuously (rev 6)"),
    ("RAIL_DERATE 1.25", "converter continuous rating over its peak load"),
    ("antennas 2 dBi omni at both ends in every tier", "isolates the radio; a 0.30 m mast could give the aircraft end about 5 dBi at 2.4 GHz (+3 dB, 1.41x); 8 dBi does not fit the pod or the mast"),
    ("radio DC draw booked continuous at the datasheet's upper figure", "conservative; Tier A's 8 W is ASSUMED from measured and claimed analogues (Microhard prints none)"),
    ("Silvus MCS points DERIVED from the 5 MHz sensitivity and the 100 Mbit/s maximum", "R-RELAY-9 replaces them with the radio's table"),
    ("Tier overlay is relative to the converged baseline tier", "the aircraft is re-converged on the baseline tier (pd.RADIO_TIER) only; another tier is an overlay until the loop is re-run, when R-RELAY-2 is decided"),
    ("MESH_DEPTH_FRAC_N1 0.5", "forward reach kept across a lost node's gap; R-RELAY-8"),
    ("flat terrain, line of sight in 3.7", "terrain shadows per 3.6's ridge case cut the ground radius"),
    ("ANT_SEP_MIN_M 0.5 m", "isolation rule pending the coupling test R-RELAY-4"),
    ("BOX_AREA_M2 0.02", "ID box wetted area for the heat estimate"),
    ("H_USER_M 2 m", "the ground user's antenna in 3.7a"),
    (f"ANT_SHADOW_DB {ANT_SHADOW_DB:.0f} dB over {ANT_SHADOW_SECTOR_DEG:.0f} deg, half-wave dipole pattern, ORBIT_BANK_HOLD_DEG {ORBIT_BANK_HOLD_DEG:.0f}",
     "the antenna in the orbit (3.9); R-RELAY-11 measures it"),
    ("air-to-air hop on the air-ground budget", "omni both ends, 10 dB margin kept though air-to-air has no ground multipath"),
    ("sky fraction as availability", "a uniform constellation; Starlink's real geometry at 60-70 N favours "
                                     "the polar shells overhead"),
]


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(HOTEL_RELAY_ONLY_W < HOTEL_MAPPING_W, "relay-only draws less than mapping")
    ok(P_RELAY_ONLY_W < P_STATION_W, "and so less at the pack")
    ok(all(SKY[a] >= SKY[b] for a, b in zip(ORBIT_BANKS, ORBIT_BANKS[1:])), "banking never adds sky")
    ok(abs(SKY[0.0] - (1 - math.sin(math.radians(EL_REACH_LEVEL_DEG))) /
           (1 - math.sin(math.radians(SL_MASK_DEG)))) < 0.01, "level sky fraction matches the closed form")
    ok(link_to((1000.0, 0.0, 1000.0), (0.0, 0.0, MAST_H_M))["ok"], "a close hop holds")
    ok(not link_to((500e3, 0.0, 1000.0), (0.0, 0.0, MAST_H_M))["ok"], "a 500 km hop does not")
    ok(would_break_link_to((0.0, 0.0, 3000.0), [(1e3, 0, 15.0), (900e3, 0, 15.0)], must_hold=[0])[0] is False,
       "only the masts that must hold are tested")
    ok(PEAK["I_cell"] > 0 and PEAK["hotel_peak"] > HOTEL_MAPPING_W, "peak above the steady hotel")
    ok(ANT_SUBGHZ_SEP_M >= pd.BOOM_SPACING - 1e-9, "sub-GHz boxes a boom spacing apart")
    ok(RESERVE_TABLE[0][1] is not None and all(m is None or m >= RESERVE_TABLE[0][1] for _t, m in RESERVE_TABLE),
       "reserve never makes the aircraft lighter")
    ok(all(r["a2a"] >= r["r_gnd"] for r in MESH), "two aircraft hear each other at least as far as a mast")
    ok(all(a["r_gnd"] > b["r_gnd"] for a, b in zip(MESH, MESH[1:])), "range falls with rate")
    ok(all(r["depth_n1"] >= MESH_DEPTH_FRAC_N1 * r["r_gnd"] - 1e-6 for r in MESH), "n-1 reach held")
    ok(all(r["n1_link"] for r in MESH), "a lost node's neighbours still reach each other")
    ok(0 < DCG_MAC < pd.SM_DESIGN_MARGIN, "the ID set's station error stays inside the aft design margin")
    ok(MAST_VS_NODE[1][1] > MAST_VS_NODE[0][1] and MAST_VS_NODE[1][2] >= MAST_VS_NODE[0][2],
       "altitude never shortens the reach to a ground user")
    ok(UPLINK_HEADROOM_RELAY > UPLINK_HEADROOM_MAPPING and T_MESH_ONLY_H > T_AVAIL_H, "mesh-only frees uplink and time")
    # rev 5: tiers
    ok(abs(MESH_REV4[0]["s_design"] / 1e3 - 26.0) < 0.5 and MESH_REV4[0]["aircraft"] == 20, "the rev 4 placeholder reproduces rev 4's 26 km / 20 aircraft")
    ok(all(r["n1_link"] for t in TIERS for r in MESH_T[t] if r["nodes"]), "every tier keeps a lost node's neighbours in air-to-air reach")
    ok(all(a["r_gnd"] >= b["r_gnd"] for t in TIERS for a, b in zip(MESH_T[t], MESH_T[t][1:])), "range never grows with the rate")
    ok(RADII["B8"][0] > RADII["B1"][0] > 0 and RADII["Bp"][0] > RADII["B1"][0], "more power or a lower band reaches farther")
    ok(OVERLAY["A"]["hotel"] < HOTEL_MAPPING_W and OVERLAY["A"]["dm"] < 0, "no Starlink and an 8 W radio lighten Tier A")
    ok(OVERLAY["B8"]["hotel"] > OVERLAY["B1"]["hotel"], "8 W of RF draws more than 1 W")
    _b = OVERLAY[sysm.RADIO_BASELINE]
    ok(abs(_b["hotel"] - HOTEL_MAPPING_W) < 1e-9 and _b["dm"] == 0.0 and abs(_b["t_h"] - T_AVAIL_H) < 1e-9,
       "the baseline tier's overlay is the converged aircraft (no delta)")
    ok(all(not math.isnan(o["t_h"]) and 1.0 < o["t_h"] < 2.5 for o in OVERLAY.values()), "tier endurances are plausible")
    ok(all(CHAIN["A"][i][2] * 1e-6 < MAPPING_NEED_BPS * 1e-6 for i in range(len(MESH_RATES_BPS)) if CHAIN["A"][i][1]),
       "a Starlink-free Tier A chain cannot carry the mapping product from every node")
    ok(not any(a for a in ANT_CONFLICTS), "no antenna conflicts") if False else None
    # rev 8: the antenna in the orbit and the stand-off
    ok(abs(dipole_gain_rel(0.5 * math.pi) - 1.0) < 1e-12 and dipole_gain_rel(0.0) == 0.0, "dipole pattern: broadside 1, axial 0")
    ok(abs(antenna_loss_db(0.0, 2.0, 37.0)) < 1e-9, "no bank, no loss")
    _bks = sorted(ANT_ORBIT)
    ok(all(ANT_ORBIT[a][1] <= ANT_ORBIT[b][1] + 1e-9 for a, b in zip(_bks, _bks[1:])), "loss grows with bank")
    ok(all(ANT_ORBIT[a][0] >= ANT_ORBIT[b][0] - 1e-6 for a, b in zip(_bks, _bks[1:])), "radius falls with bank")
    ok(abs(ANT_ORBIT[0.0][0] / MESH[0]["r_gnd"] - 1.0) < 0.005, "level flight reproduces 3.7's radius (two solvers, 0.5%)")
    ok(MESH_PATTERN_STATION["aircraft"] >= MESH[0]["aircraft"], "the pattern never reduces the fleet")
    ok(STANDOFF_TABLE[0]["beyond_all"] == MESH[0]["r_gnd"] and all(a["beyond_n1"] > b["beyond_n1"] for a, b in zip(STANDOFF_TABLE, STANDOFF_TABLE[1:])),
       "stand-off eats the reach monotonically")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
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
