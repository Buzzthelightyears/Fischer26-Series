#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — MESH DATALINK NODE, LAYER 3 (`msh`)
====================================================

Layer 3 of the Fischer 26E-LE package, module `msh`. It books the one thing the package did
not carry and the Fischer 26 family cannot fly without: the Silvus StreamCaster MANET node
through which every Fischer 26 family aircraft talks to the other aircraft and to the ground mesh, and the
MAVLink 2 interface that rides on it. It is a physical, electrical, thermal and protocol-budget
booking and nothing else.

WHY IT EXISTS
-------------
The owner's Fischer 26 technical documentation (Fischer Ventures EOOD: the Fischer 26 whitepaper, the relay,
MAVLink-cybersecurity and mesh-topology chapters; read 2026-10-07) puts the Fischer 26 family on a
Silvus StreamCaster MANET (SC4400, 300 MHz mil-band in Tier B/C fits, AES-256 backbone), makes
MAVLink 2 signing a mandatory configuration parameter, and names the Fischer 26E-LE as the
dedicated stand-off jammer of the family. The package carried only the aircraft's own 915 MHz
direct C2 link (`sys.C2_LINK`) and, on the 26E, a Starlink backhaul that the LE left behind with
the turret. This module adds the mesh node and keeps the direct link as the independent fallback.

WHAT THIS IS
------------
  * the node (Silvus StreamCaster 4400 Enhanced class), two quarter-wave whips at the mesh carrier,
    coax, the 12 V feed and the Ethernet run to the SDR core, every length taken from the placement
    table (no retyped metre) and every mass built part by part;
  * the placement of the two whips (boom tops, a diversity pair) checked against the dome, the
    pylons (mast swept), the identification set's three sites, the GNSS antenna, the belly C2
    element and the parachute riser line, in metres and wavelengths only;
  * the electrical load at the 12 V rail per EMCON mode from the vendor's three published power
    points, the heat against the vendor's case limit, and what a watt costs in station time;
  * the MAVLink 2 interface: message budget (frame sizes taken from the MAVLink common message set
    with the signature included), identifier plan, signing, router rules and the loss logic the flight
    code has to know;
  * the register of what the owner's 2026-10-07 instruction asked of this package and what is done.

WHAT THIS IS NOT
----------------
D7 stays in force. No beam, no antenna pattern, no gain, no link budget, no range, no isolation
figure is computed. The vendor's and the site's range and throughput statements appear only as
quoted site claims, labelled, and no figure here derives from them. Whether the mesh carrier
and the aircraft's own jammer coexist is a bench question this package says it cannot answer.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
import contextlib
import io
import math

import fischer26e_pd as pd26e             # layer 0
import fischer26ele_pd as pd              # layer 1
import fischer26e_loft as loft26e         # layer 0: the pod section, for the crown line only

with contextlib.redirect_stdout(io.StringIO()):
    import fischer26e_sys as sys26e       # layer 0: coax mass per metre, route factor, service loop

WIDTH = 100


def _hr(ch="="):
    print(ch * WIDTH)


def say(text, indent=2):
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > WIDTH and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


# ═════════════════════════════════════════════════════════════ 1. inputs, each with its basis
SPEED_OF_LIGHT_MS = 299_792_458.0                       # m/s, exact

# the mesh carrier. CITED: the owner's Fischer 26 whitepaper ("Silvus StreamCaster SC4400 ... operating at 300 MHz in the
# mil-band"). The vendor's 4400 family is offered in several bands from 300 MHz to 6 GHz; the SKU the owner buys sets this.
F_MESH_HZ = 300.0e6
LAMBDA_MESH_M = SPEED_OF_LIGHT_MS / F_MESH_HZ           # 0.9993 m
WHIP_LEN_M = 0.25 * LAMBDA_MESH_M                       # quarter wave, 0.250 m above the grommet
N_WHIPS = 2                                             # a 2x2 MIMO pair on two of the four ports (vendor: 4 TNC ports) — ASSUMED fit

# node hardware. CITED: Silvus StreamCaster 4400 Enhanced datasheet (silvustechnologies.com, March 2026 revision, read
# through a page summariser 2026-10-07): standard 109 x 84 x 21 mm, 258 g; 9-20 VDC; 1x Ethernet, 1x RS232, USB 2.0 host
# and OTG; 4x TNC(f); -40 to +85 C; IP68. The 2021 revision of the same datasheet lists ONE variant, 133.35 x 114.3 x 45.72 mm,
# 1134 g, -40 to +65 C. The two revisions disagree; the booking uses the 2026 figures and prices the other.
# CITED, re-read 2026-10-07 (silvustechnologies.com, 2026/01 revision, again through a page summariser): standard 258 g, dual-band
# 288 g, OEM short fin 861 g, OEM long fin dual band 1009 g; -40 to +85 C; 9-20 VDC; power 8 W receive, 8-24 W at 1 W transmit,
# 8-43 W at 8 W, 8-100 W at 20 W. The 1134 g figure is not a current standard variant. OWNER RULING 2026-10-07: standard single-band 258 g.
VARIANT_RULED = True
DUAL_BAND_KG = 0.288                                    # the dual-band variant, +30 g, not booked
M_NODE_KG = 0.258
M_NODE_OEM_KG = 1.134                                   # the 2021 revision's variant: the heavier case, a sensitivity
NODE_BOX_M = (0.109, 0.084, 0.021)
V_IN_MIN, V_IN_MAX = 9.0, 20.0                          # V, vendor input window
T_CASE_MAX_C = 85.0                                     # C, 2026 revision
T_CASE_MAX_OLD_C = 65.0                                 # C, 2021 revision
T_CASE_MIN_C = -40.0                                    # C, both revisions

# power. CITED, same sheet: input draw range "8-24 W at 1 W TX, 8-43 W at 8 W TX, 8-100 W at 20 W TX".
# Reading: the floor is the node's receive/idle draw, the ceiling its draw at that transmit setting.
P_FLOOR_W = 8.0
POINTS_W = ((1.0, 24.0), (8.0, 43.0), (20.0, 100.0))   # (transmit setting W, ceiling draw W)
TX_SET_W = 2.0                                          # W, the transmit setting the booking assumes: the encyclopedia's own
#                                                         figure for node-to-node range at 300 MHz (lisa26-mesh-topology)
ACTIVE_FRAC = 0.5                                       # mean position between floor and ceiling in a traffic-carrying mode — ASSUMED
EMCON_TX = {m: not v[3].startswith("all masts receive-only") for m, v in pd.EMCON.items()}   # EMCON-0 inhibits the node's transmit


def ceiling_w(tx_w=TX_SET_W):
    """Ceiling input draw at a transmit setting, W: linear between the vendor's published points."""
    pts = POINTS_W
    if tx_w <= pts[0][0]:
        return pts[0][1]
    for (a, pa), (b, pb) in zip(pts, pts[1:]):
        if tx_w <= b:
            return pa + (pb - pa) * (tx_w - a) / (b - a)
    return pts[-1][1]


P_CEIL_W = ceiling_w()
P_MEAN_ACTIVE_W = P_FLOOR_W + ACTIVE_FRAC * (P_CEIL_W - P_FLOOR_W)     # W at the 12 V feed
P_RX_ONLY_W = P_FLOOR_W                                # EMCON-0: transmit inhibited, the node listens
V_RAIL = 12.0                                          # V, the avionics rail the node hangs on (inside the 9-20 V window)

# ASSUMED class masses (no part is chosen; replace with a weighed part)
M_WHIP_KG = 0.012                                      # kg, a 0.25 m rod whip with its TNC base
M_WHIP_BRACKET_KG = 0.006                              # bracket, dielectric grommet and bond, per whip
M_NODE_MOUNT_KG = 0.040                                # cold plate, thermal pad and four standoffs under the node
M_POTTING_KG = 0.004                                   # sealant on the two skin penetrations and the connectors
M_CONN_KG = 0.001                                      # one harness connector
M_ETH_KG_M = 0.012                                     # kg/m, thin shielded two-pair Ethernet (100BASE-TX)
INSUL_OVER_CU = 1.40                                   # insulated over copper mass, thin wall
RHO_CU_KG_M3 = 8960.0                                  # CITED, copper
RHO_CU_OHM_M = 1.724e-8                                # CITED, ASTM B258 form
AWG18_AREA_M2 = 0.823e-6                               # CITED, 18 AWG
FEED_AWG_N = 2                                         # conductors in the 12 V feed
MAX_DROP_FRAC = 0.03                                   # of the rail, at the ceiling draw — design rule
NODE_TO_PDU_M = 0.30                                   # m, the node sits against the avionics tray's power distribution — ASSUMED

# thermal. The two film coefficients are the ones the identification module uses for a small unit (still air; bracket-coupled and in moving air).
H_STILL_W_M2K = 8.0
H_HI_W_M2K = 20.0
COLD_BAY_SWITCHON_MARGIN_K = 0.0                       # a vendor lower limit must hold at switch-on: no margin is claimed below it

# ═════════════════════════════════════════════════════════════ 2. the sites
X_AVIONICS = pd26e.X_AVIONICS
Z_AVIONICS = pd26e.Z_PACK
NODE_PT = dict(x=X_AVIONICS, y=0.0, z=Z_AVIONICS)
CORE_PT = dict(x=pd.X_SDR_CORE, y=0.0, z=pd.Z_SDR_CORE)
Y_BOOM = 0.5 * pd26e.BOOM_SPACING
Z_BOOM = pd26e.Z_TAIL
X_BOOM_START = pd26e.X_LE_ROOT + pd26e.C_ROOT + 0.05  # m, the earliest boom-top station: the root trailing edge plus 0.05 m — ASSUMED
RULE_PAYLOAD_M = 0.5 * LAMBDA_MESH_M                   # >= half a mesh wavelength from the dome and every pylon (mast swept) — design rule
RULE_OTHER_M = 1.0                                     # >= 1 m from every identification site (one strike, one link): the identification module's own rule
MIN_LINE_CLEAR_M = 0.10                                # m, whip tip to any suspension member — the identification module's rule
YAW_DEPLOY_DEG = 25.0                                  # deg, envelope, the identification module's
PITCH_DEPLOY_DEG = (5.0, 45.0)


def dist(a, b):
    return math.sqrt((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 + (a["z"] - b["z"]) ** 2)


def _idn():
    """The identification module, imported lazily: its site positions are the references this module's rules are measured from."""
    with contextlib.redirect_stdout(io.StringIO()):
        import fischer26ele_idn as idn
    return idn


def _rules_ok(x):
    idn = _idn()
    s = dict(x=x, y=Y_BOOM, z=Z_BOOM)
    if dist(s, idn.DOME) < RULE_PAYLOAD_M:
        return False
    if any(dist(s, p) - idn.MAST_REACH_M < RULE_PAYLOAD_M for p in idn.PYLONS.values()):
        return False
    if any(dist(s, v) < RULE_OTHER_M for v in idn.SITES.values()):
        return False
    if any(dist(s, v) < RULE_PAYLOAD_M for v in idn._platform_antennas().values()):
        return False
    return True


def _pick_x():
    """The first station on a 0.05 m grid, from the boom start aft, at which every rule holds (None if none does)."""
    k = 0
    while True:
        x = round(X_BOOM_START + 0.05 * k, 3)
        if x > pd26e.X_TAIL_QC - 0.25:
            return None
        if _rules_ok(x):
            return x
        k += 1


X_MESH_SITE = _pick_x()
SITES = {"SB": dict(name="starboard boom top, mesh whip", x=X_MESH_SITE, y=+Y_BOOM, z=Z_BOOM),
         "PB": dict(name="port boom top, mesh whip", x=X_MESH_SITE, y=-Y_BOOM, z=Z_BOOM)}
SITE_ORDER = ("SB", "PB")


def clearances():
    """Rows (site, item, distance m, wavelengths of the mesh carrier)."""
    idn = _idn()
    rows = []
    for s in SITE_ORDER:
        P = SITES[s]
        for nm, p in idn.PYLONS.items():
            d = dist(P, p) - idn.MAST_REACH_M
            rows.append((s, nm + " (mast swept)", d, d / LAMBDA_MESH_M))
        d = dist(P, idn.DOME)
        rows.append((s, "dorsal dome (the jammer's antenna)", d, d / LAMBDA_MESH_M))
        for k, v in idn.SITES.items():
            d = dist(P, v)
            rows.append((s, f"identification site {k} ({v['band']})", d, d / LAMBDA_MESH_M))
        for nm, p in idn._platform_antennas().items():
            d = dist(P, p)
            rows.append((s, nm, d, d / LAMBDA_MESH_M))
    d = dist(SITES["SB"], SITES["PB"])
    rows.append(("SB", "the other mesh whip (diversity pair)", d, d / LAMBDA_MESH_M))
    return rows


def line_clearance():
    """Per site, the smallest distance (m) from the whip tip to the riser and bridle line during deployment over the assumed
    yaw and pitch envelope (the identification module's geometry, applied to these sites)."""
    idn = _idn()
    with contextlib.redirect_stdout(io.StringIO()):
        import fischer26e_rec as rec26e
    xh = 0.5 * (pd26e.X_REC + pd26e.X_DOME)
    a = (xh, 0.0, idn.crown_z(xh))
    L = rec26e.BRIDLE_RISER_LEN
    out = {}
    for s in SITE_ORDER:
        tip = (SITES[s]["x"], SITES[s]["y"], SITES[s]["z"] + WHIP_LEN_M)
        best = 1e9
        for ip in range(11):
            th = math.radians(PITCH_DEPLOY_DEG[0] + (PITCH_DEPLOY_DEG[1] - PITCH_DEPLOY_DEG[0]) * ip / 10)
            for iy in range(-10, 11):
                ps = math.radians(YAW_DEPLOY_DEG * iy / 10)
                b = (a[0] + L * math.cos(th) * math.cos(ps), a[1] + L * math.cos(th) * math.sin(ps), a[2] + L * math.sin(th))
                best = min(best, idn._seg_dist(tip, a, b))
        out[s] = best
    return out


# ═════════════════════════════════════════════════════════════ 3. the runs and the mass
def _run_len(a, b):
    return sys26e.ROUTE_FACTOR * dist(a, b) + 2 * sys26e.SERVICE_LOOP_M


def _mid(a, b):
    return dict(x=0.5 * (a["x"] + b["x"]), y=0.5 * (a["y"] + b["y"]), z=0.5 * (a["z"] + b["z"]))


FEED_KG_M = FEED_AWG_N * RHO_CU_KG_M3 * AWG18_AREA_M2 * INSUL_OVER_CU
FEED_OHM_M = RHO_CU_OHM_M / AWG18_AREA_M2
RUNS = []        # (id, what, a, b, length m, kg, mid)


def _runs():
    out = []
    for i, s in enumerate(SITE_ORDER, 1):
        a, b = NODE_PT, SITES[s]
        L = _run_len(a, b)
        out.append((f"M{i}", f"coax, node to the {SITES[s]['name']}", a, b, L, sys26e.COAX_KG_M * L + 2 * M_CONN_KG, _mid(a, b)))
    a = dict(x=X_AVIONICS - NODE_TO_PDU_M, y=0.0, z=Z_AVIONICS)
    L = 2 * sys26e.SERVICE_LOOP_M + NODE_TO_PDU_M
    out.append(("M3", "12 V feed, power distribution to the node (2 x 18 AWG)", a, NODE_PT, L, FEED_KG_M * L + 2 * M_CONN_KG, _mid(a, NODE_PT)))
    L = _run_len(NODE_PT, CORE_PT)
    out.append(("M4", "Ethernet, node to the SDR core (the MAVLink router)", NODE_PT, CORE_PT, L, M_ETH_KG_M * L + 2 * M_CONN_KG, _mid(NODE_PT, CORE_PT)))
    return out


RUNS = _runs()
M_RUNS_KG = sum(r[5] for r in RUNS)


def _parts(m_node=None):
    m_node = M_NODE_KG if m_node is None else m_node
    out = [("Silvus StreamCaster 4400 Enhanced class node (compact variant), main bay on the avionics tray", m_node,
            NODE_PT["x"], NODE_PT["z"], "ESTIMATED"),
           ("node mount: cold plate, thermal pad, standoffs", M_NODE_MOUNT_KG, NODE_PT["x"], NODE_PT["z"], "ESTIMATED")]
    for s in SITE_ORDER:
        d = SITES[s]
        out.append((f"{d['name']}: whip, TNC base, bracket, grommet, potting", M_WHIP_KG + M_WHIP_BRACKET_KG + M_POTTING_KG / N_WHIPS,
                    d["x"], d["z"], "ESTIMATED"))
    for rid, what, _a, _b, L, kg, mid in RUNS:
        out.append((f"harness {rid}: {what} ({L:.2f} m)", kg, mid["x"], mid["z"], "CALCULATED"))
    return out


PARTS = _parts()
M_SET_KG = sum(p[1] for p in PARTS)
X_SET = sum(p[1] * p[2] for p in PARTS) / M_SET_KG
Z_SET = sum(p[1] * p[3] for p in PARTS) / M_SET_KG
M_SET_OEM_KG = sum(p[1] for p in _parts(M_NODE_OEM_KG))      # the 1134 g variant, for the owner's decision
M_HARDWARE_KG = M_SET_KG - M_RUNS_KG

NODE_USD = (3000.0, 9000.0)       # USD per node — ASSUMED class: quote-only, no published price; a placeholder to be replaced by a quote
BOM_ROWS = (
    # id, name, qty, kg, usd_lo, usd_hi, basis
    ("26ELE-787", "mesh node: Silvus StreamCaster 4400 Enhanced class, with mount plate", 1, M_NODE_KG + M_NODE_MOUNT_KG, NODE_USD[0], NODE_USD[1],
     "ASSUMED: quote-only, ITAR-controlled; the encyclopedia's Tier A substitutes cost about 20 % of it (fischer26-whitepaper)"),
    ("26ELE-788", "mesh whips (2): 0.25 m quarter wave at the carrier, TNC base, bracket, grommet", N_WHIPS,
     N_WHIPS * (M_WHIP_KG + M_WHIP_BRACKET_KG) + M_POTTING_KG, 30.0, 90.0, "ASSUMED class price; the sealant on the two skin penetrations is in this row"),
    ("26ELE-789", "mesh harness M1-M4: two coax runs, the 12 V feed, the Ethernet run to the SDR core", 1,
     M_RUNS_KG, 25.0, 60.0, "ASSUMED; mass from the placement table"),
)
INSTALL_H = 1.5                   # h per aircraft: two skin penetrations, bracket bonds, runs, node mount, provisioning — ASSUMED


# ═════════════════════════════════════════════════════════════ 4. power
def draw_w(tx_on=True):
    """The node's mean draw at the 12 V feed, W, in a mode where transmit is permitted or inhibited."""
    return P_MEAN_ACTIVE_W if tx_on else P_RX_ONLY_W


MSH_MODES = tuple(pd.EMCON)
MSH_MODE_W = {m: draw_w(EMCON_TX[m]) for m in MSH_MODES}
MSH_RAIL_W = MSH_MODE_W[pd.EMCON_DESIGN]                 # W at the rail, the figure `sys` books
RAIL_PEAK_W = P_CEIL_W
RAIL_PEAK_A = RAIL_PEAK_W / V_RAIL


def feed_drop():
    """Voltage drop on the 12 V feed at the ceiling draw: (run, metres, current A, volts, fraction of the rail)."""
    L = [r for r in RUNS if r[0] == "M3"][0][4]
    R = FEED_OHM_M * L * 2.0 / FEED_AWG_N
    v = RAIL_PEAK_A * R
    return L, RAIL_PEAK_A, v, v / V_RAIL


def station_time_cost_s_per_w():
    """Seconds of station time one extra watt of hotel costs on layer 1's mission (a difference of layer 1's own function)."""
    h = pd.HOTEL_W
    return (pd.mission(hotel=h)["t"] - pd.mission(hotel=h + 1.0)["t"]) * 3600.0


# ═════════════════════════════════════════════════════════════ 5. heat
def _area(box):
    a, b, c = box
    return 2.0 * (a * b + a * c + b * c)


AREA_NODE_M2 = _area(NODE_BOX_M)
RF_OUT_MEAN_W = TX_SET_W * ACTIVE_FRAC                   # mean RF leaving the node through the whips (the rest of the draw is heat)


def _env():
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import fischer26ele_env as env
        return env
    except Exception:
        return None


def air_c():
    """Bay air, C, with the source. Hot flight and hot ground soak are the main bay's; cold is the cluster-bay minimum."""
    e = _env()
    if e is None:
        return dict(flight=pd.T_AMB_MAX + 17.0, soak=pd.T_AMB_MAX + 17.0, cold=-40.0, src="env not importable: ASSUMED bounds")
    return dict(flight=e.T_MAIN_BAY_HOT_FLIGHT_C, soak=e.T_MAIN_BAY_HOT_C, cold=e.T_CLUSTER_MIN_C,
                src="env.T_MAIN_BAY_HOT_FLIGHT_C, env.T_MAIN_BAY_HOT_C (ground soak), env.T_CLUSTER_MIN_C")


def heat_w(draw):
    return draw - (RF_OUT_MEAN_W if draw > P_FLOOR_W else 0.0)


def thermal_rows():
    """Case temperature cases: (label, air C, node draw W, heat W, case C at the still and at the bracket-coupled coefficient,
    margin K to the March 2026 limit at each, margin K to the 2021 limit at the bracket-coupled coefficient)."""
    A = air_c()
    cases = (("hot flight, mean draw", A["flight"], P_MEAN_ACTIVE_W),
             ("hot flight, ceiling draw (a bound: held for the whole sortie)", A["flight"], P_CEIL_W),
             ("hot ground soak, transmit inhibited (self-test, link check)", A["soak"], P_RX_ONLY_W),
             ("hot ground soak, mean draw", A["soak"], P_MEAN_ACTIVE_W))
    rows = []
    for lab, T, p in cases:
        q = heat_w(p)
        lo = T + q / (H_STILL_W_M2K * AREA_NODE_M2)
        hi = T + q / (H_HI_W_M2K * AREA_NODE_M2)
        rows.append(dict(label=lab, T=T, p=p, q=q, case_lo=lo, case_hi=hi, m_lo=T_CASE_MAX_C - lo, m_hi=T_CASE_MAX_C - hi,
                         m_old_hi=T_CASE_MAX_OLD_C - hi))
    return rows


def cold_rows():
    """Cold: switch-on at the bay's minimum air (no self-heat yet) and steady state on the floor draw."""
    A = air_c()
    q = heat_w(P_RX_ONLY_W)
    steady = A["cold"] + q / (H_HI_W_M2K * AREA_NODE_M2)
    return dict(T_air=A["cold"], switch_on_margin=A["cold"] - T_CASE_MIN_C, steady_c=steady, steady_margin=steady - T_CASE_MIN_C)


# ═════════════════════════════════════════════════════════════ 6. the MAVLink 2 interface
# Frame size in MAVLink 2: 10 header + payload + 2 checksum, + 13 signature when signed. Payload lengths are the full (untrimmed)
# lengths from the common message set, taken from pymavlink 2.4.50's generated dialect on 2026-10-07 (the wire trims trailing zeros,
# so these are an upper bound).
HEADER_B, CRC_B, SIG_B = 10, 2, 13
MSG_ROWS = (
    # name, message id, payload bytes, rate Hz, direction, purpose
    ("HEARTBEAT", 0, 9, 1.0, "both", "liveness; the loss logic's clock"),
    ("SYS_STATUS", 1, 43, 2.0, "air to ground", "battery, sensors, load"),
    ("GPS_RAW_INT", 24, 52, 2.0, "air to ground", "fix and accuracy"),
    ("ATTITUDE", 30, 28, 10.0, "air to ground", "attitude for the operator"),
    ("GLOBAL_POSITION_INT", 33, 28, 5.0, "both", "position; also the peer picture"),
    ("VFR_HUD", 74, 20, 4.0, "air to ground", "airspeed, altitude, throttle"),
    ("BATTERY_STATUS", 147, 54, 1.0, "air to ground", "cell data, the 3 strings"),
    ("RADIO_STATUS", 109, 9, 1.0, "air to ground", "the router's own link counters"),
    ("COMMAND_LONG", 76, 33, 1.0, "ground to air", "commands; signed, whitelisted"),
    ("COMMAND_ACK", 77, 10, 1.0, "air to ground", "command answers"),
    ("STATUSTEXT", 253, 54, 0.5, "air to ground", "events"),
)
N_PEERS = 8                                              # peer aircraft whose positions this node re-publishes to its flight controller — ASSUMED
PEER_MSG = ("ADSB_VEHICLE", 246, 38, 1.0)                # one per peer per second, re-published by the router for deconfliction


def frame_bytes(payload, signed=True):
    return HEADER_B + payload + CRC_B + (SIG_B if signed else 0)


def stream_bps(signed=True):
    own = sum(frame_bytes(p, signed) * hz for _n, _i, p, hz, _d, _w in MSG_ROWS) * 8.0
    peers = N_PEERS * frame_bytes(PEER_MSG[2], signed) * PEER_MSG[3] * 8.0
    return own, peers


MAV_OWN_BPS, MAV_PEER_BPS = stream_bps(True)
MAV_OWN_UNSIGNED_BPS, MAV_PEER_UNSIGNED_BPS = stream_bps(False)
MAV_TOTAL_BPS = MAV_OWN_BPS + MAV_PEER_BPS
SIGNING_OVERHEAD_BPS = MAV_TOTAL_BPS - (MAV_OWN_UNSIGNED_BPS + MAV_PEER_UNSIGNED_BPS)
SITE_MESH_RATE_BPS = 2.0e6        # the encyclopedia's "2 Mbps MANET", quoted for the ratio only (cybersecurity-mavlink)
MAV_SHARE_OF_SITE_RATE = MAV_TOTAL_BPS / SITE_MESH_RATE_BPS
SITE_SIGNING_OVERHEAD_BPS = 5200.0                       # the site's own signing overhead figure, for comparison
MAV_SERIAL_BAUD = 921600          # bit/s, FC to SDR core serial; the stream at 10 bits per byte needs a small fraction of it
MAV_SERIAL_LOAD = MAV_TOTAL_BPS * 10.0 / 8.0 / MAV_SERIAL_BAUD

# identifier plan (a PROPOSAL for the fleet registry; the owner's registry rules). System IDs 1-250 are unicast; 255 is the ground station by convention.
SYSID_PLAN = (
    ("Fischer 26 relay aircraft", "1-19"),
    ("Fischer 26E aircraft", "20-39"),
    ("Fischer 26E-LE aircraft", "40-59"),
    ("ground and TOC stations", "250-255 (255: the operator's station by the MAVLink convention)"),
)
COMPONENT_PLAN = (
    ("flight controller (ArduPlane)", 1, "MAV_COMP_ID_AUTOPILOT1"),
    ("SDR core, MAVLink router and mesh gateway", 191, "MAV_COMP_ID_ONBOARD_COMPUTER"),
    ("the router's UDP side", 240, "MAV_COMP_ID_UDP_BRIDGE"),
    ("the mesh node, as a radio (the node itself speaks no MAVLink; its status is read over its own API)", 68, "MAV_COMP_ID_TELEMETRY_RADIO"),
)
LINK_PLAN = (
    ("link id 0", "mesh (Silvus, Ethernet side of the router)", "primary"),
    ("link id 1", "own 915 MHz direct C2 link (sys.C2_LINK)", "independent fallback"),
    ("link id 2", "USB maintenance", "bench only; never in flight"),
)
T_MESH_LOSS_S = 5.0               # s without a signed heartbeat from the ground station on link 0 before the router declares the mesh lost — ASSUMED
MESH_RECONV_QUOTED_S = (5.0, 30.0)   # s, CITED claim: the encyclopedia's LTE chapter, 'Silvus published data'; nothing here derives from it (D7)
BOTH_LOSS_MARGIN_FRAC = 0.5       # ASSUMED: margin over the top of the quoted span, so a reconvergence with the 915 MHz link also out does not trip the failsafe
T_BOTH_LOSS_S = MESH_RECONV_QUOTED_S[1] * (1.0 + BOTH_LOSS_MARGIN_FRAC)   # 45 s without one on either link before the long failsafe — ASSUMED, a mission rule (owner ruling 2026-10-07)
KEY_BYTES = 32                    # the signing key, CITED (cybersecurity-mavlink; MAVLink 2 specification)
TIMESTAMP_UNIT_S = 10e-6          # the signing timestamp's unit, CITED (MAVLink 2 specification)
ROUTER_RULES = (
    "accept nothing unsigned from the mesh (the flight controller's own signing check is the second wall, not the first)",
    "forward COMMAND_LONG, MISSION_* and PARAM_SET to the flight controller only from a system ID on the TOC whitelist, rate-limited",
    "forward the flight controller's stream to link 0 and, at the telemetry rate sys books, to link 1",
    "re-publish each peer's GLOBAL_POSITION_INT as ADSB_VEHICLE to the flight controller for deconfliction; never forward a peer's command",
    "tag every outbound frame with the link id of its path, so one key set works on both links with distinct replay windows",
)


# ═════════════════════════════════════════════════════════════ 7. requirements and decisions
def requirements():
    clr = clearances()
    lc = line_clearance()
    th = thermal_rows()
    cd = cold_rows()
    Ld, Ia, Vd, fd = feed_drop()
    payload_rows = [c for c in clr if "pylon" in c[1] or "dome" in c[1]]
    other_rows = [c for c in clr if c[1].startswith("identification site")]
    plat_rows = [c for c in clr if c[1].startswith(("C2", "GNSS"))]
    return [
        ("R-MSH-1", "the node set is booked in the weight statement (mass) and the hotel table (sys)",
         "BOOKED", f"{M_SET_KG * 1000:.0f} g, {MSH_RAIL_W:.1f} W mean at the 12 V rail (EMCON-2)"),
        ("R-MSH-2", "the carrier's whip (a quarter wave) stands on a boom top, one per boom, in a diversity pair",
         "MET" if X_MESH_SITE is not None else "NOT MET",
         f"x {X_MESH_SITE:.2f} m, y +/-{Y_BOOM:.2f} m, whip {WHIP_LEN_M:.3f} m; pair {dist(SITES['SB'], SITES['PB']):.2f} m apart"),
        ("R-MSH-3", f"every whip >= {RULE_PAYLOAD_M:.2f} m (half a mesh wavelength) from the dome and every pylon (mast swept)",
         "MET" if min(c[2] for c in payload_rows) >= RULE_PAYLOAD_M else "NOT MET",
         f"smallest {min(c[2] for c in payload_rows):.2f} m, {min(c[3] for c in payload_rows):.2f} wavelengths (geometry only: whether the jammer "
         f"and the mesh coexist is a bench question, D7)"),
        ("R-MSH-4", f"every whip >= {RULE_OTHER_M:.1f} m from every identification site (one strike, one link)",
         "MET" if min(c[2] for c in other_rows) >= RULE_OTHER_M else "NOT MET", f"smallest {min(c[2] for c in other_rows):.2f} m"),
        ("R-MSH-5", f"every whip >= {RULE_PAYLOAD_M:.2f} m from the belly C2 element and the GNSS antenna",
         "MET" if min(c[2] for c in plat_rows) >= RULE_PAYLOAD_M else "NOT MET", f"smallest {min(c[2] for c in plat_rows):.2f} m"),
        ("R-MSH-6", f"every whip tip >= {MIN_LINE_CLEAR_M:.2f} m from the riser and bridle line in deployment",
         "MET" if min(lc.values()) >= MIN_LINE_CLEAR_M else "NOT MET",
         "smallest by site: " + ", ".join(f"{k} {v:.2f} m" for k, v in lc.items()) + " (geometry only; a drop test with the whips fitted confirms)"),
        ("R-MSH-7", f"voltage drop on the 12 V feed <= {MAX_DROP_FRAC:.0%} at the ceiling draw ({RAIL_PEAK_W:.0f} W, {RAIL_PEAK_A:.1f} A)",
         "MET" if fd <= MAX_DROP_FRAC else "NOT MET", f"{Vd * 1000:.0f} mV over {Ld:.2f} m, {fd:.2%}"),
        ("R-MSH-8", f"hot day, flight: the node's case stays under the vendor limit ({T_CASE_MAX_C:.0f} C, March 2026 sheet) at the mean draw",
         "MET" if th[0]["m_lo"] > 0 else ("OPEN" if th[0]["m_hi"] > 0 else "NOT MET"),
         f"case {th[0]['case_hi']:.0f} C at h = {H_HI_W_M2K:.0f} W/m^2 K ({th[0]['m_hi']:+.0f} K), {th[0]['case_lo']:.0f} C at h = {H_STILL_W_M2K:.0f} "
         f"({th[0]['m_lo']:+.0f} K); against the 2021 sheet's {T_CASE_MAX_OLD_C:.0f} C: {th[0]['m_old_hi']:+.0f} K"),
        ("R-MSH-9", "hot ground soak: the node may be powered for the self-test and link check without a case over the limit",
         "MET" if th[2]["m_lo"] > 0 else ("OPEN" if th[2]["m_hi"] > 0 else "NOT MET"),
         f"transmit inhibited: case {th[2]['case_hi']:.0f} C at the bracket-coupled coefficient ({th[2]['m_hi']:+.0f} K), {th[2]['case_lo']:.0f} C in still air "
         f"({th[2]['m_lo']:+.0f} K); at the mean draw {th[3]['case_hi']:.0f} C ({th[3]['m_hi']:+.0f} K). Ground rule: transmit inhibited and the ground-support fan "
         "on the bay inlet (the PAY-20 fan) whenever the node is powered on the ground; mean-draw operation on the ground is not permitted. The bench measures the case with the fan"),
        ("R-MSH-10", f"cold: the node is at or above {T_CASE_MIN_C:.0f} C (vendor limit) when it is switched on at the bay's minimum air",
         "MET" if cd["switch_on_margin"] >= 0 else "BOOKED",
         f"bay air {cd['T_air']:.1f} C at the corner against {T_CASE_MIN_C:.0f} C ({cd['switch_on_margin']:+.1f} K at switch-on); once running on the "
         f"floor draw the case holds {cd['steady_c']:.1f} C ({cd['steady_margin']:+.1f} K). OWNER RULING 2026-10-07: ground pre-warm, no heater, no mass. "
         "Procedure: the node is not switched on until the avionics tray air is at or above -35 C on a ground probe (5 K above the limit, ASSUMED margin); "
         "a launch-queue line in the ATP and the ops checklist, bench-proven by a cold soak"),
        ("R-MSH-11", "the node's variant and hot-day case limit are known: the vendor's two datasheet revisions disagree",
         "MET" if VARIANT_RULED else "OPEN", f"2026 sheet: standard unit {M_NODE_KG * 1000:.0f} g, {T_CASE_MAX_C:.0f} C; 2021 sheet: {M_NODE_OEM_KG * 1000:.0f} g, {T_CASE_MAX_OLD_C:.0f} C, not a current "
                     f"standard variant (the OEM fin variants are 861 g and 1009 g). Owner ruled 2026-10-07: standard single-band, {M_NODE_KG * 1000:.0f} g, {T_CASE_MAX_C:.0f} C. "
                     f"Dual band would be {DUAL_BAND_KG * 1000:.0f} g. A purchase-order SKU check with Silvus remains (the sheet was read through a summariser)"),
        ("R-MSH-12", "the MAVLink stream with signing fits the FC-to-core serial link with room",
         "MET" if MAV_SERIAL_LOAD < 0.1 else "NOT MET",
         f"{MAV_TOTAL_BPS / 1000:.1f} kbit/s signed ({SIGNING_OVERHEAD_BPS / 1000:.1f} kbit/s of it signing) is {MAV_SERIAL_LOAD:.2%} of {MAV_SERIAL_BAUD} baud"),
    ]


OWNER_DECISIONS = (
    ("node variant and mass (RULED 2026-10-07)",
     f"Standard single-band {M_NODE_KG * 1000:.0f} g, per the 2026 datasheet. The 2021 sheet's single variant at "
     f"{M_NODE_OEM_KG * 1000:.0f} g (set {M_SET_OEM_KG * 1000:.0f} g, {(M_SET_OEM_KG - M_SET_KG) * 1000:+.0f} g) is not a current standard variant. Dual band is "
     f"{DUAL_BAND_KG * 1000:.0f} g. The purchase order names the SKU and Silvus confirms the mass."),
    ("EMCON-0 and the mesh",
     "EMCON-0 SILENT is defined as 0 W radiated. A mesh node that transmits contradicts it, and a silent node is not relaying for its neighbours. The package "
     f"books the node receive-only in EMCON-0 ({P_RX_ONLY_W:.0f} W) and transmitting in every other mode. The owner rules whether a silent aircraft leaves "
     "the mesh or keeps relaying."),
    ("what the node costs in station time",
     f"Each watt of hotel costs {station_time_cost_s_per_w():.1f} s of station time. The booked mean draw rests on an ASSUMED {ACTIVE_FRAC:.0%} position between the "
     f"vendor's floor ({P_FLOOR_W:.0f} W) and its ceiling at a {TX_SET_W:.0f} W setting ({P_CEIL_W:.1f} W). The owner bench-measures the node on the real traffic and "
     "replaces the fraction."),
    ("node cold start (RULED 2026-10-07)",
     f"At the cluster bay's minimum air ({air_c()['cold']:.1f} C) the node is below its {T_CASE_MIN_C:.0f} C limit at switch-on. Ruling: ground pre-warm, no heater, no mass. "
     "The node stays off until the tray air is at or above -35 C on a ground probe; the ATP and the ops checklist carry the line. A heater stays the fallback if the bench cold soak fails."),
    ("LTE as a further link (RULED 2026-10-07)",
     "Not added. The encyclopedia's LTE chapter orders the links MANET, then LTE, then host-nation LTE, then terrain-following GNSS, and states the LTE transport is not "
     "encrypted unless a tunnel is layered on it. The 26E-LE keeps its 915 MHz link as the fallback; an LTE modem has no mass or power in the chapter and the closure has no room."),
    ("string closure fallback (RULED 2026-10-07)",
     "Confirmed: when the station-time count breaks the launcher ceiling, take the most strings the launcher accepts (3 strings, 157 s under the 3.42 h floor)."),
    ("keep the 915 MHz direct link",
     "Adopted: the aircraft's own 915 MHz C2 link (`sys.C2_LINK`) stays as the independent fallback on link id 1. Removing it saves the C2 chain's share of the "
     "core and PA draw but leaves a single link on an aircraft that carries a jammer; the package does not recommend it."),
    ("Starlink",
     "The 26E-LE does not carry a Starlink terminal (layer 1). The encyclopedia has the baseline Fischer 26 carry one for a global backhaul and the 26E-LE work "
     "inside the mesh. Beyond the nearest relay's reach the 26E-LE has only its 915 MHz link. The owner confirms that is the mission rule."),
)

NOT_COVERED = (
    "Range, throughput and latency of the mesh: D7. The site's figures (2 Mbit/s MANET in one chapter, 40 Mbit/s and under 45 ms in the LTE chapter, 30-50 km relay range, a 7 ms average latency on the vendor sheet at 20 MHz) are quoted claims that disagree with each other, and nothing here derives from them.",
    "Mesh reconvergence: the LTE chapter quotes 5 to 30 s (Silvus published data). The 5 s mesh-loss timeout is at the bottom of that span, so a reconvergence can move the downlink to link 1 and back; that is harmless. The both-links timeout is set to the top of the span plus 50 percent (45 s, ASSUMED, owner ruling 2026-10-07) so a reconvergence with the 915 MHz link also out does not trip the long failsafe; the owner replaces it after a bench measurement.",
    "The Sten 26 chapter (read 2026-10-07) is consistent with this design: FHSS 868/915 MHz plus the 300 MHz Silvus, auto-failover, per-vehicle lost-link action, and the 26E-LE stated as Starlink-independent with a wideband link. It gives no MAVLink routing, system ids or signing detail.",
    "Whether the node, the aircraft's own jammer, the 915 MHz C2 link and the identification radios coexist: a bench question, and the package's design failure 1 now covers two links.",
    "The node's own software configuration (waveform, channel plan, key set): the owner's radio planning, per the encyclopedia's frequency-planning chapter.",
    "Wing and boom flexural modes with two 18 g masses at the boom roots: the tail heave mode is not touched (they sit far forward of it), the wing modes are `flutter`'s; a ground vibration test with the whips fitted settles it.",
    "Cable loss in the two coax runs: a bench figure, kept out under D7.",
    "Export control: the encyclopedia calls the SC4400 ITAR-controlled; that is the owner's compliance question.",
)

ASSUMPTIONS = (
    ("compact variant, 258 g, 109 x 84 x 21 mm", "CITED March 2026 datasheet via a summariser; the 2021 sheet disagrees"),
    ("transmit setting 2 W", "CITED: the encyclopedia's mesh-topology chapter; used for the draw only"),
    ("mean draw at 50 % between floor and ceiling", "ASSUMED"),
    ("two whips on two of four ports", "ASSUMED fit"),
    ("whip, mount, Ethernet and potting masses", "ASSUMED class"),
    ("boom start and the 0.5 wavelength and 1 m rules", "ASSUMED design rules"),
    ("film coefficients 8 and 20 W/m^2 K", "ASSUMED, the identification module's"),
    ("8 peers re-published, signing on every frame", "ASSUMED; the encyclopedia mandates signing"),
    ("identifier plan", "a PROPOSAL for the fleet registry"),
    ("node price", "ASSUMED, quote-only"),
)

HANDOVER = (
    ("owner, 2026-10-07", "the Fischer 26 family communicates through the Silvus MANET; the 26E-LE must too", "DONE in the booking",
     "node, whips, runs, power, heat and the MAVLink 2 interface are booked and checked; the bench items remain the owner's"),
    ("owner, 2026-10-07", "the aircraft must be able to communicate with the Fischer 26E", "INTERFACE DEFINED",
     "same node class, same carrier, one key set per fleet, peer positions through the router; a two-airframe bench test proves it"),
    ("encyclopedia", "MAVLink 2 signing is mandatory", "DEFINED", "link ids, key size, whitelist, replay windows; firmware compile and a signed bench link remain"),
)


# ═════════════════════════════════════════════════════════════ 8. reports
def mass_report():
    _hr("-")
    print("1. MASS, PART BY PART")
    for lab, kg, x, z, b in PARTS:
        print(f"  {kg * 1000:8.2f} g   x {x:5.2f}  z {z:+.3f}  {b:11s} {lab}")
    say(f"Set {M_SET_KG * 1000:.1f} g ({M_HARDWARE_KG * 1000:.1f} g hardware, {M_RUNS_KG * 1000:.1f} g of run) at x {X_SET:.2f} m. The 1134 g variant would make it "
        f"{M_SET_OEM_KG * 1000:.0f} g.")


def placement_report():
    _hr("-")
    print("2. WHIP PLACEMENT (metres and wavelengths only; D7)")
    say(f"Carrier {F_MESH_HZ / 1e6:.0f} MHz, wavelength {LAMBDA_MESH_M:.3f} m, quarter-wave whip {WHIP_LEN_M:.3f} m. The site is the first boom-top station aft of "
        f"x {X_BOOM_START:.2f} m on a 0.05 m grid at which every rule holds: x {X_MESH_SITE:.2f} m.")
    for s, item, d, w in clearances():
        print(f"  {s}  {item:58s} {d:5.2f} m  {w:5.2f} wavelengths")
    for k, v in line_clearance().items():
        print(f"  {k}  whip tip to the riser line, worst case {v:.2f} m")


def power_report():
    _hr("-")
    print("3. POWER AT THE 12 V RAIL")
    say(f"Vendor floor {P_FLOOR_W:.0f} W; ceiling at a {TX_SET_W:.0f} W setting {P_CEIL_W:.1f} W (linear between the 1 W and 8 W points). Mean {P_MEAN_ACTIVE_W:.1f} W "
        f"where transmit is permitted, {P_RX_ONLY_W:.0f} W where it is inhibited.")
    for m in MSH_MODES:
        print(f"  {m:18s} {MSH_MODE_W[m]:6.2f} W   transmit {'on' if EMCON_TX[m] else 'inhibited'}")
    L, I, V, f = feed_drop()
    print(f"  feed {L:.2f} m, {I:.2f} A at the ceiling, drop {V * 1000:.0f} mV ({f:.2%})")
    print(f"  one extra watt of hotel costs {station_time_cost_s_per_w():.1f} s of station time (layer 1's mission function)")
    print(f"  the booked mean costs {MSH_RAIL_W * station_time_cost_s_per_w():.0f} s; the floor alone {P_FLOOR_W * station_time_cost_s_per_w():.0f} s; "
          f"the ceiling {P_CEIL_W * station_time_cost_s_per_w():.0f} s")


def thermal_report():
    _hr("-")
    print("4. HEAT")
    A = air_c()
    say(f"Case area {AREA_NODE_M2 * 1e4:.0f} cm^2. Air: {A['src']}. Limits: {T_CASE_MIN_C:.0f} / {T_CASE_MAX_C:.0f} C (March 2026), {T_CASE_MAX_OLD_C:.0f} C upper (2021).")
    for r in thermal_rows():
        print(f"  {r['label']:62s} air {r['T']:5.1f}  draw {r['p']:5.1f}  heat {r['q']:5.1f} W  case {r['case_hi']:5.1f}/{r['case_lo']:5.1f} C  "
              f"margin {r['m_hi']:+5.1f}/{r['m_lo']:+5.1f} K  (2021 limit {r['m_old_hi']:+5.1f} K)")
    c = cold_rows()
    print(f"  cold: air {c['T_air']:.1f} C, switch-on margin {c['switch_on_margin']:+.1f} K, steady on the floor draw {c['steady_c']:.1f} C ({c['steady_margin']:+.1f} K)")


def mavlink_report():
    _hr("-")
    print("5. MAVLINK 2 INTERFACE")
    print(f"  {'message':22s}{'id':>5s}{'payload':>9s}{'frame':>7s}{'Hz':>6s}{'bit/s':>8s}  direction / purpose")
    for n, i, p, hz, d, w in MSG_ROWS:
        print(f"  {n:22s}{i:5d}{p:9d}{frame_bytes(p):7d}{hz:6.1f}{frame_bytes(p) * hz * 8:8.0f}  {d}: {w}")
    print(f"  {PEER_MSG[0]:22s}{PEER_MSG[1]:5d}{PEER_MSG[2]:9d}{frame_bytes(PEER_MSG[2]):7d}{PEER_MSG[3]:6.1f}"
          f"{N_PEERS * frame_bytes(PEER_MSG[2]) * 8:8.0f}  re-published for {N_PEERS} peers")
    say(f"Own stream {MAV_OWN_BPS / 1000:.2f} kbit/s, peers {MAV_PEER_BPS / 1000:.2f} kbit/s, total {MAV_TOTAL_BPS / 1000:.2f} kbit/s signed; signing adds "
        f"{SIGNING_OVERHEAD_BPS / 1000:.2f} kbit/s ({HEADER_B}+{CRC_B}+{SIG_B}-byte frames). Against the site's 2 Mbit/s that is {MAV_SHARE_OF_SITE_RATE:.2%}; "
        f"the site quotes {SITE_SIGNING_OVERHEAD_BPS / 1000:.1f} kbit/s of signing overhead for its own stream. On the {MAV_SERIAL_BAUD}-baud serial link to the core it is "
        f"{MAV_SERIAL_LOAD:.2%}.")
    print("  system ids (proposal):")
    for a, b in SYSID_PLAN:
        print(f"    {a:34s} {b}")
    print("  component ids:")
    for a, b, c in COMPONENT_PLAN:
        print(f"    {b:4d}  {c:30s} {a}")
    print("  links:")
    for a, b, c in LINK_PLAN:
        print(f"    {a:10s} {b:50s} {c}")
    say(f"Loss logic: no signed ground heartbeat on link 0 for {T_MESH_LOSS_S:.0f} s declares the mesh lost and the router moves the downlink to link 1; no signed "
        f"heartbeat on either link for {T_BOTH_LOSS_S:.0f} s lets the flight controller's long failsafe act (the mission rule).")
    for r in ROUTER_RULES:
        say("- " + r, indent=4)


def requirements_report():
    _hr("-")
    print("6. REQUIREMENTS")
    for t, what, st, why in requirements():
        say(f"{t}  [{st}]  {what}.  {why}")
    print("\n  OWNER DECISIONS")
    for k, v in OWNER_DECISIONS:
        say(f"{k}: {v}", indent=4)
    print("\n  NOT COVERED")
    for v in NOT_COVERED:
        say("- " + v, indent=4)


# ═════════════════════════════════════════════════════════════ 9. self-check
def selfcheck(verbose=True):
    n = [0]

    def ok(c, msg):
        n[0] += 1
        assert c, "SELF-CHECK FAILED: " + msg

    ok(abs(WHIP_LEN_M - 0.25 * SPEED_OF_LIGHT_MS / F_MESH_HZ) < 1e-12, "whip is a quarter wave")
    ok(X_MESH_SITE is not None and _rules_ok(X_MESH_SITE), "a boom-top site satisfying every rule exists")
    ok(not _rules_ok(round(X_MESH_SITE - 0.05, 3)) or X_MESH_SITE == round(X_BOOM_START, 3), "the site is the first on the grid that satisfies the rules")
    ok(ceiling_w(1.0) == 24.0 and ceiling_w(8.0) == 43.0 and ceiling_w(20.0) == 100.0, "the vendor's three points are reproduced")
    ok(24.0 < P_CEIL_W < 43.0, "the 2 W ceiling lies between the 1 W and 8 W points")
    ok(P_FLOOR_W < P_MEAN_ACTIVE_W < P_CEIL_W, "mean between floor and ceiling")
    ok(V_IN_MIN <= V_RAIL <= V_IN_MAX, "the 12 V rail is inside the vendor's window")
    ok(not EMCON_TX["EMCON-0 SILENT"] and all(EMCON_TX[m] for m in MSH_MODES if m != "EMCON-0 SILENT"), "transmit inhibited only in EMCON-0")
    ok(abs(M_SET_KG - sum(p[1] for p in PARTS)) < 1e-12, "set mass is the sum of the parts")
    bom_kg = sum(r[3] for r in BOM_ROWS)
    ok(abs(bom_kg - M_SET_KG) < 1e-9, f"BOM mass {bom_kg:.6f} equals the parts' {M_SET_KG:.6f}")
    ok(M_SET_OEM_KG > M_SET_KG, "the heavy variant is heavier")
    ok(frame_bytes(9) == 34 and frame_bytes(9, False) == 21, "a heartbeat frame is 21 bytes unsigned and 34 signed")
    ok(MAV_SERIAL_LOAD < 0.1, "the stream is a small fraction of the serial link")
    ok(0.0 < MAV_TOTAL_BPS < 0.05 * SITE_MESH_RATE_BPS, "the stream is a few per cent of the site's quoted rate at most")
    ok(all(HEADER_B + p + CRC_B <= 280 for _n, _i, p, _h, _d, _w in MSG_ROWS), "frames fit the MAVLink 2 maximum")
    ok(station_time_cost_s_per_w() > 0, "a watt costs station time")
    th = thermal_rows()
    ok(all(r["case_lo"] >= r["case_hi"] for r in th), "still air is hotter than moving air")
    ok(th[1]["case_hi"] > th[0]["case_hi"], "the ceiling draw is hotter than the mean")
    if verbose:
        print(f"  self-check: {n[0]} assertions OK")
    return n[0]


def main():
    _hr()
    print("FISCHER 26E-LE — MESH DATALINK NODE (layer 3, `msh`)")
    _hr()
    say("Books the Silvus StreamCaster MANET node every Fischer 26 family aircraft flies, its two whips and runs, its power and heat, and the MAVLink 2 interface "
        "that rides on it. D7: no range, no link budget, no antenna figure.")
    mass_report()
    placement_report()
    power_report()
    thermal_report()
    mavlink_report()
    requirements_report()
    _hr("-")
    selfcheck()


if __name__ == "__main__":
    main()
