#!/usr/bin/env python3
"""
Fischer 26E — ANTI-JAMMING: THE LINKS AND THE NAVIGATION UNDER A JAMMER, LAYER 3 (`aj`)
=======================================================================================

Revision 9 (operator direction 2026-11-01: "continue improving the anti-jamming
capabilities"). `nav` budgets GNSS under a jammer and sets the policy for a link
outage; `relay` budgets the links in a quiet band. This module puts the jammer
into every link budget and asks, for each mitigation the aircraft can carry or
fly, how many decibels it buys and what it costs. A jammer appears only as a
power at a distance; the jammers themselves are the operator's problem.

WHAT THIS IS
------------
* 1. The jammer in the link budget: for the mesh (ground hop and air-to-air
  hop), the C2 link and GNSS, the jammer power at the receiver that breaks the
  link at the design range, and the stand-off at which a 1/10/100/1,000 W
  jammer does it. The receiver's own noise sets the ceiling: J/S tolerance is
  S - SNR_req, so a link with margin in a quiet band has that margin against a
  jammer too, and no more.
* 2. Mitigations, each as decibels and a cost: rate fallback (the lowest MCS),
  transmit power (1 to 8 W), directional gain at the ground end, a sectored
  aircraft antenna, the airframe as a shield (an antenna on the wing's upper
  surface against a ground jammer seen from below), altitude (the geometry
  that puts the jammer below the horizon of a top-mounted antenna versus the
  geometry that puts every jammer in view), frequency agility (a second band,
  L-band Tier B+ beside 2.4 GHz), and the mesh's own re-routing (a jammed
  node's users reached through the neighbour's air hop).
* 3. GNSS beyond the CRPA: a second frequency (L5/E5a, 1,176 MHz), the
  airframe as a shield for a top-mounted antenna, and the inertial grade as
  the thing that stretches the dead-reckoning between fixes.
* 4. The jammer as a target: what the mast can measure about a jammer
  (received power, bearing with a sectored antenna) and how well two nodes
  locate it by power ratio; the mesh as a jammer map for the operator.
* 5. Time: buffer-and-burst against a reactive jammer, and what the outage
  policy (`nav`) buys when the link is gone for minutes.
* 6. The anti-jamming fit: a recommended configuration with its mass, power
  and cost delta against the baseline, and the ladder of what each step buys.

WHAT THIS IS NOT
----------------
Not a waveform design and not a threat library: the processing gain of the
vendor's waveform is not public and is carried as an ASSUMED figure the bench
replaces (R-AJ-1); jammer ERPs are the independent variable of tables. Not an
EW survivability assessment: whether the aircraft is found by its own emissions
is out of scope, as it has been since revision 4.

METHOD AND SOURCES
------------------
Friis free-space loss (sys.fspl_db); receiver noise -174 dBm/Hz + 10 log BW + NF
(sys.NF_DB); the tier's operating points (sys.RADIO_TIERS: bandwidth, rate,
sensitivity); the C2 budget (sys.c2_budget); nav's J/S for GNSS; relay's
half-wave dipole pattern for the aircraft antenna; the airframe shield, the
sector antenna gain, the processing gain, the inertial grades and the second
GNSS band's jammer-coverage assumption are ASSUMED class figures and labelled.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_relay as relay
import fischer26e_nav as nav
import fischer26e_fcs as fcs
import fischer26e_ops as ops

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


# ───────────────────────────────────────────── 1. the jammer in the link budget
RADIO = sysm.RADIO_BASELINE                       # B8
TIER = sysm.RADIO_TIERS[RADIO]
F_MESH_HZ = TIER["f_hz"]
F_C2_HZ = sysm.F_C2_HZ
NF_DB = sysm.NF_DB
JAMMER_ERP_W = nav.JAMMER_ERP_W                   # (1, 10, 100, 1000) W
JAMMER_H_M = 2.0                                  # m, a ground jammer's antenna — ASSUMED (a vehicle roof)
LOS_JAMMER_M = sysm.radio_horizon_m(pd.H_AGL_DESIGN, JAMMER_H_M)   # m, every jammer inside this is in view of the station
H_AC = pd.H_AGL_DESIGN
MAST_H_M = relay.MAST_H_M
S_DESIGN_M = relay.MESH[0]["s_design"]            # m, the mesh spacing on the baseline (relay 3.7)
R_GND_M = relay.MESH[0]["r_gnd"]
A2A_M = relay.MESH[0]["a2a"]
RATE_BASE = relay.RATE_BASE_BPS
G_AC_DBI = sysm.G_AC_DBI
G_GCS_DBI = sysm.G_GCS_DBI
L_CABLE_DB = sysm.L_CABLE_DB
G_RX_TOWARD_JAMMER_DBI = 0.0     # dBi, a dipole's gain toward a ground jammer at a low elevation — ASSUMED (relay 3.9's pattern
#                                   gives about 0 to +2 dBi there; 0 is the round figure the J/S tables use, as in nav)


def noise_dbm(bw_hz):
    return -174.0 + 10.0 * math.log10(bw_hz) + NF_DB


def point_at(rate_bps, radio=RADIO):
    """(label, bw, rate, sens, note) of the most sensitive point that carries rate_bps."""
    return sysm.radio_point_for(rate_bps, radio)


def snr_req_db(pt):
    """The point's required SNR: its sensitivity above the receiver's noise floor in its bandwidth."""
    return pt[3] - noise_dbm(pt[1])


def s_rx_dbm(d_m, radio=RADIO, g_ac=G_AC_DBI, g_rx=G_AC_DBI, ptx_dbm=None):
    r = sysm.RADIO_TIERS[radio]
    p = r["ptx_dbm"] if ptx_dbm is None else ptx_dbm
    return p + g_ac + g_rx - 2.0 * L_CABLE_DB - sysm.fspl_db(d_m, r["f_hz"])


def j_max_dbm(s_dbm, pt):
    """The most jammer power (dBm, in the receiver's bandwidth) the link survives: S/(N+J) >= SNR_req,
    solved for J with N the receiver's own noise. Returns -inf if the link does not close in the quiet band."""
    n = noise_dbm(pt[1])
    allowed_total = s_dbm - snr_req_db(pt)                     # dBm, N + J may not exceed this
    j_lin = 10.0 ** (allowed_total / 10.0) - 10.0 ** (n / 10.0)
    return 10.0 * math.log10(j_lin) if j_lin > 0.0 else -float("inf")


def j_at_rx_dbm(erp_w, d_m, f_hz, g_rx_dbi=G_RX_TOWARD_JAMMER_DBI, bw_rx_hz=None, bw_j_hz=None):
    """Jammer power at the receiver (dBm). A barrage jammer spread over bw_j wider than the receiver's
    bw_rx is diluted by bw_rx / bw_j; a spot jammer (bw_j <= bw_rx) is not."""
    j = 10.0 * math.log10(erp_w * 1e3) - sysm.fspl_db(d_m, f_hz) + g_rx_dbi
    if bw_rx_hz and bw_j_hz and bw_j_hz > bw_rx_hz:
        j -= 10.0 * math.log10(bw_j_hz / bw_rx_hz)
    return j


def jammer_standoff_m(erp_w, j_max, f_hz, g_rx_dbi=G_RX_TOWARD_JAMMER_DBI):
    """Distance (m) inside which a jammer of erp_w puts more than j_max into the receiver."""
    if j_max == -float("inf"):
        return float("inf")
    fspl = 10.0 * math.log10(erp_w * 1e3) + g_rx_dbi - j_max
    return 10.0 ** ((fspl - 20.0 * math.log10(f_hz) - 20.0 * math.log10(4.0 * math.pi / sysm.C_LIGHT)) / 20.0)


def so_txt(d_m, w=10):
    """A stand-off column: the distance in km, or 'in view' when it exceeds the jammer's line of sight to the station
    (then any jammer the aircraft can see breaks the link)."""
    return f"{'in view':>{w}s}" if d_m >= LOS_JAMMER_M else f"{d_m/1e3:{w}.1f}"


def slant(d_gnd_m, h1, h2):
    return math.hypot(d_gnd_m, h1 - h2)


# the three mesh cases at the design geometry, base rate
PT_BASE = point_at(RATE_BASE)
PT_LOW = min(TIER["pts"], key=lambda p: p[3])     # the tier's most sensitive point (lowest MCS, narrowest channel)
PT_TOP = max(TIER["pts"], key=lambda p: p[2])     # the fastest point
CASES = [
    # (name, distance m, slant for S, who receives (aircraft / ground), the point)
    ("ground user at the disk edge, aircraft receiving", R_GND_M, slant(R_GND_M, H_AC, MAST_H_M), "aircraft", PT_BASE),
    ("ground user at the disk edge, ground receiving", R_GND_M, slant(R_GND_M, H_AC, MAST_H_M), "ground", PT_BASE),
    ("air-to-air hop at the design spacing", S_DESIGN_M, S_DESIGN_M, "aircraft", PT_BASE),
    ("air-to-air across a lost node (2 spacings)", 2.0 * S_DESIGN_M, 2.0 * S_DESIGN_M, "aircraft", PT_BASE),
]


def case_row(name, d, dsl, who, pt, ptx_dbm=None, g_ac=G_AC_DBI, g_gnd=G_AC_DBI, g_jam=G_RX_TOWARD_JAMMER_DBI):
    s = s_rx_dbm(dsl, ptx_dbm=ptx_dbm, g_ac=g_ac, g_rx=g_gnd)
    jm = j_max_dbm(s, pt)
    margin = s - pt[3]
    return dict(name=name, d=d, who=who, S=s, margin=margin, J_max=jm, JS_tol=jm - s,
                standoff={erp: jammer_standoff_m(erp, jm, F_MESH_HZ, g_jam) for erp in JAMMER_ERP_W})


MESH_ROWS = [case_row(*c) for c in CASES]

# the C2 link at its design range (sys), ground receiving (the GCS) and aircraft receiving
C2_RANGE_M = sysm.C2_RANGE_M
C2_SENS_DBM = sysm.sensitivity_dbm(sysm.RATE_C2_BPS)
C2_SNR_REQ_DB = C2_SENS_DBM - noise_dbm(sysm.BW_C2_HZ)
C2_S_DBM = sysm.c2_budget(C2_RANGE_M)[0]
C2_J_MAX_DBM = (lambda allowed: 10.0 * math.log10(max(1e-30, 10.0 ** (allowed / 10.0) - 10.0 ** (noise_dbm(sysm.BW_C2_HZ) / 10.0))))(C2_S_DBM - C2_SNR_REQ_DB)
C2_STANDOFF = {erp: jammer_standoff_m(erp, C2_J_MAX_DBM, F_C2_HZ, G_RX_TOWARD_JAMMER_DBI) for erp in JAMMER_ERP_W}
C2_STANDOFF_GCS_YAGI = {erp: jammer_standoff_m(erp, C2_J_MAX_DBM, F_C2_HZ, G_GCS_DBI - 20.0) for erp in JAMMER_ERP_W}
#   the GCS Yagi's side/back lobe toward a jammer off its boresight: 20 dB front-to-side — ASSUMED
GNSS_STANDOFF_BARE = nav.STANDOFF_BARE_M
GNSS_STANDOFF_CRPA = nav.STANDOFF_CRPA_M


# ───────────────────────────────────────────── 2. mitigations in decibels
PTX_1W_DBM = 30.0                                 # dBm, Tier B1's 1 W (sys)
PTX_8W_DBM = TIER["ptx_dbm"]                      # 39 dBm, the baseline's 8 W
G_SECTOR_DBI = 6.0          # dBi, a sectored pod antenna toward the user or the neighbour — ASSUMED class figure (a 2-element patch;
#                              relay's assumption list says 8 dBi does not fit the pod, 5 dBi fits the mast)
G_GCS_TOWARD_AC_DBI = G_GCS_DBI                   # the GCS Yagi (sys, ASSUMED there)
AIRFRAME_SHIELD_DB = 10.0   # dB, a top-of-wing antenna's attenuation toward a ground jammer seen from below through the wing,
#                              pod and turret — ASSUMED class figure (R-AJ-3 measures it); 0 dB for the belly/pod antennas
PROCESSING_GAIN_DB = 10.0   # dB, the waveform's spreading/coding gain against a spot jammer beyond what the sensitivity already
#                              carries — ASSUMED (not public for the Silvus MN-MIMO waveform; R-AJ-1 measures it on the bench)
BW_BARRAGE_HZ = 100e6       # Hz, a barrage jammer covering the whole 2.4 GHz ISM band — the dilution case
F_LBAND_HZ = sysm.RADIO_TIERS["Bp"]["f_hz"] if "Bp" in sysm.RADIO_TIERS else 1.4e9
DUAL_BAND_MASS_KG = sysm.RADIO_TIERS["Bp"]["mass_kg"] if "Bp" in sysm.RADIO_TIERS else 0.052
DUAL_BAND_W = pd.RADIO_DC_W_BY_TIER["Bp"] if "Bp" in pd.RADIO_DC_W_BY_TIER else 13.0


def standoff_with(delta_db, base_row, who="aircraft"):
    """Jammer stand-off (m) for each ERP when the link's J/S tolerance improves by delta_db (a mitigation at the
    receiving end): the stand-off shrinks by 10^(delta/20)."""
    return {erp: base_row["standoff"][erp] / 10.0 ** (delta_db / 20.0) for erp in JAMMER_ERP_W}


BASE_AC = MESH_ROWS[0]           # ground user -> aircraft, the aircraft receives, the jammer is on the ground
BASE_A2A = MESH_ROWS[2]
MITIGATIONS = [
    # (name, dB on the aircraft-receiving ground hop, cost / note)
    ("baseline B8: 8 W, 2 dBi both ends, base rate, belly antenna", 0.0, "the row above"),
    ("rate fallback to the tier's lowest point", snr_req_db(PT_BASE) - snr_req_db(PT_LOW),
     f"{PT_LOW[2]/1e3:.0f} kbit/s instead of {PT_BASE[2]/1e3:.0f}" + ("; the base rate already rides the lowest point: nothing to fall back to" if PT_BASE is PT_LOW else "")),
    ("ground end: the user's 15 m mast with a 12 dBi directional toward the node", G_GCS_DBI - G_AC_DBI, "the user must point it; a sector per node"),
    ("aircraft end: 6 dBi sectored pod antenna toward the user", G_SECTOR_DBI - G_AC_DBI, "two sectors per pod, steered by the mast gimbal (relay's note)"),
    ("airframe shield: antenna on the wing's upper surface (air-to-air and GNSS only)", AIRFRAME_SHIELD_DB, "cannot serve a ground user; ASSUMED, R-AJ-3"),
    ("waveform processing gain against a spot jammer", PROCESSING_GAIN_DB, "ASSUMED, not public; R-AJ-1"),
    ("barrage jammer diluted over 100 MHz vs the 5 MHz channel", 10.0 * math.log10(BW_BARRAGE_HZ / PT_BASE[1]), "the jammer's problem, not a fit"),
    ("transmit power 1 W -> 8 W (B1 -> B8), the far end's S", PTX_8W_DBM - PTX_1W_DBM, f"+{pd.RADIO_DC_W_BY_TIER['B8'] - pd.RADIO_DC_W_BY_TIER['B1']:.0f} W of hotel (already in the baseline)"),
]
MITIGATION_ROWS = [(n, db, note, standoff_with(db, BASE_AC)) for n, db, note in MITIGATIONS]
STACK_AC_GND_DB = (snr_req_db(PT_BASE) - snr_req_db(PT_LOW)) + (G_SECTOR_DBI - G_AC_DBI) + PROCESSING_GAIN_DB   # ground hop, aircraft receiving
STACK_A2A_DB = (snr_req_db(PT_BASE) - snr_req_db(PT_LOW)) + (G_SECTOR_DBI - G_AC_DBI) + AIRFRAME_SHIELD_DB + PROCESSING_GAIN_DB
STACK_GND_RX_DB = (snr_req_db(PT_BASE) - snr_req_db(PT_LOW)) + (G_GCS_DBI - G_AC_DBI) + PROCESSING_GAIN_DB     # ground end receiving
STANDOFF_STACK_AC = standoff_with(STACK_AC_GND_DB, BASE_AC)
STANDOFF_STACK_A2A = standoff_with(STACK_A2A_DB, BASE_A2A)
STANDOFF_STACK_GND = standoff_with(STACK_GND_RX_DB, MESH_ROWS[1])

# altitude: the geometry. A top-mounted antenna sees a ground jammer through the airframe at the depression
# angle; the depression at the horizon is small, so the shield is the whole story; a belly antenna sees it clear.
# What altitude buys against the jammer is nothing: every jammer inside LOS_JAMMER_M is in view.
DEPRESSION_AT_STANDOFF_DEG = {erp: math.degrees(math.atan2(H_AC - JAMMER_H_M, max(1.0, BASE_AC["standoff"][erp])))
                              for erp in JAMMER_ERP_W}

# ───────────────────────────────────────────── 1b. the Russian EW the aircraft flies against (rev 10)
# Reported characteristics from open sources (manufacturer brochures, Rosoboronexport, published analyses). The ERP figures
# are ASSUMED sizing classes: no primary source prints an ERP for any of them, and the operator's EW picture replaces this
# table (R-AJ-4). What the table decides is which LINK each class can reach at all: a set that stops at 2 GHz does not
# touch the 2.4 GHz mesh, whatever its power; the dedicated anti-drone sets that do reach 2.4 and 5.8 GHz are the low-power
# trench class.
#   (class, reported band, ERP W ASSUMED, role, note)
EW_CLASSES = [
    ("R-330Zh Zhitel", (100e6, 2.0e9), 10000.0, "GNSS and satphone denial, area",
     "reported 100 MHz-2 GHz; the figure most often quoted is 10 kW class; stops BELOW the 2.4 GHz mesh"),
    ("Pole-21 / Pole-21E", (1.1e9, 1.7e9), 20.0, "GNSS denial, networked modules on cell masts",
     "reported 20 W per module, many modules; GNSS bands only"),
    ("Borisoglebsk-2 (R-934 family)", (20e6, 2.0e9), 1000.0, "HF/VHF/UHF comms jamming, area",
     "reported to 2 GHz; kW class ASSUMED; covers the 915 MHz C2 and L-band, not the 2.4 GHz mesh"),
    ("trench anti-drone (Bukovel-AD, Stupor, Silok class)", (0.8e9, 6.0e9), 100.0, "drone link and GNSS denial, local",
     "reported bands 900 MHz, 1.2, 1.5-1.6, 2.4, 5.8 GHz; 10-100 W per band ASSUMED; the class that reaches the mesh"),
    ("Shipovnik-Aero", (0.1e9, 6.0e9), 300.0, "anti-UAV, local (reported 10 km)",
     "band coverage and power not published; 300 W ASSUMED on the reported reach"),
    ("Tirada-2S / Tobol class", (10.7e9, 14.5e9), 1000.0, "satcom (Ku) jamming",
     "reported against satellite uplinks/downlinks; the Starlink question, R-NAV-8; ERP ASSUMED"),
]
LINK_BANDS = {"mesh 2.4 GHz": F_MESH_HZ, "C2 915 MHz": F_C2_HZ, "GNSS L1": nav.F_L1_HZ, "GNSS L5": 1176.45e6,
              "second band 5.8 GHz": 5.8e9, "L-band (rejected hedge)": F_LBAND_HZ, "Starlink Ku": 11.7e9}


def covers(cls, f_hz):
    lo, hi = cls[1]
    return lo <= f_hz <= hi


COVERAGE = {name: [c[0] for c in EW_CLASSES if covers(c, f)] for name, f in LINK_BANDS.items()}
# stand-off of each class against the mesh ground hop and the air-to-air hop, where it covers the band
EW_STANDOFF = []
for c in EW_CLASSES:
    row = dict(cls=c[0], erp=c[2])
    row["mesh_gnd"] = jammer_standoff_m(c[2], BASE_AC["J_max"], F_MESH_HZ) if covers(c, F_MESH_HZ) else None
    row["mesh_a2a"] = jammer_standoff_m(c[2], BASE_A2A["J_max"], F_MESH_HZ) if covers(c, F_MESH_HZ) else None
    row["c2"] = jammer_standoff_m(c[2], C2_J_MAX_DBM, F_C2_HZ) if covers(c, F_C2_HZ) else None
    row["gnss_bare"] = nav.jammer_standoff_m(c[2], nav.JS_TRACK_DB) if covers(c, nav.F_L1_HZ) else None
    row["gnss_crpa"] = nav.jammer_standoff_m(c[2], nav.JS_TRACK_DB + nav.CRPA_NULL_DB) if covers(c, nav.F_L1_HZ) else None
    EW_STANDOFF.append(row)
ZHITEL = EW_STANDOFF[0]
TRENCH = EW_STANDOFF[3]

# frequency agility: the second band. L-band (Tier B+, 1.4 GHz) sits INSIDE the wideband sets' reported coverage and is
# rejected as a hedge; 5.8 GHz sits above every wideband set and is reached only by the trench anti-drone class. The
# second radio is the baseline part on its 5 GHz band code (sys: the SC4400 family is 300 MHz-6 GHz by band code), at
# the same sensitivity (ASSUMED) and 7.5 dB more free-space loss at the same range.
F_BAND2_HZ = LINK_BANDS["second band 5.8 GHz"]
DUAL_BAND_DELTA_KG = TIER["mass_kg"]                      # a second baseline radio
DUAL_BAND_DELTA_W = pd.RADIO_DC_W_BY_TIER[RADIO] * 0.25    # receive-mostly: keyed only when the first band is jammed — ASSUMED duty
DUAL_BAND_DT_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW + DUAL_BAND_DELTA_KG, pd.HOTEL_W + DUAL_BAND_DELTA_W)[0] - pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]
BAND2_FSPL_PENALTY_DB = 20.0 * math.log10(F_BAND2_HZ / F_MESH_HZ)    # dB more path loss at 5.8 GHz
BAND2_RANGE_GND_M = sysm.radio_range_at_margin(sysm.FADE_MARGIN_DB, RADIO, RATE_BASE) / 10.0 ** (BAND2_FSPL_PENALTY_DB / 20.0)
LBAND_FSPL_GAIN_DB = 20.0 * math.log10(F_MESH_HZ / F_LBAND_HZ)   # kept: the rejected hedge's path-loss advantage

# mesh re-routing: a node whose ground hop is jammed still reaches its neighbours' ground users? No: it reaches
# its NEIGHBOURS (air-to-air, shielded) and the neighbours' disks cover the jammed node's users out to the n-1
# depth. The reach the mesh keeps under one jammed node is relay's n-1 case; under a jammed AREA it is the
# ground-hop stand-off of section 1.
REACH_N1_M = relay.MESH[0]["depth_n1"]


# ───────────────────────────────────────────── 3. GNSS beyond the CRPA
F_L5_HZ = 1176.45e6                                # Hz, GPS L5 / Galileo E5a — CITED
L5_POWER_ADV_DB = 1.5        # dB, L5's higher specified minimum received power (-157 dBW vs -158.5) — CITED (IS-GPS-705)
L5_CHIP_ADV_DB = 10.0        # dB, L5's 10x chipping rate (10.23 vs 1.023 Mchip/s): processing gain against a narrowband jammer — CITED
P_JAMMER_COVERS_L5 = 0.5     # fraction of front-line GNSS jammers that also cover L5/E5 — ASSUMED (R-AJ-4: the operator's EW picture)
GNSS_L5_STANDOFF_BARE = {erp: nav.jammer_standoff_m(erp, nav.JS_TRACK_DB + L5_POWER_ADV_DB + L5_CHIP_ADV_DB) * (F_L5_HZ / nav.F_L1_HZ) for erp in JAMMER_ERP_W}
GNSS_TOP_SHIELD_STANDOFF = {erp: nav.STANDOFF_CRPA_M[erp] / 10.0 ** (AIRFRAME_SHIELD_DB / 20.0) for erp in JAMMER_ERP_W}

# the inertial grade: the DR between fixes (nav 3b) rests on fcs's magnetometer heading (2 deg). A tactical IMU with
# gyrocompassing-grade heading, or the image chain's heading, cuts the heading term; the wind term is the floor.
HDG_GRADES_DEG = {"magnetometer (fcs, ASSUMED)": fcs.SIGMA_HDG_MAG_DEG, "tactical IMU heading hold over the leg": 0.5,
                  "image-chain heading (nav EK3_SRC2_YAW)": 0.2}
IMU_TACTICAL_KG = 0.25       # kg, a tactical-grade IMU (1 deg/h class) — ASSUMED class figure
IMU_TACTICAL_W = 3.0         # W — ASSUMED class figure
V_TAS = pd.V_CRUISE_DESIGN


def dr_sigma_v(hdg_deg, wind_ms=fcs.SIGMA_WIND_DR, tas_frac=fcs.SIGMA_TAS_FRAC):
    return math.sqrt(wind_ms ** 2 + (tas_frac * V_TAS) ** 2 + (V_TAS * hdg_deg * DEG) ** 2)


DR_BY_GRADE = {k: dr_sigma_v(v) for k, v in HDG_GRADES_DEG.items()}
DR_OUTAGE_BY_GRADE = {k: v * nav.T_LINK_OUTAGE_DESIGN_S for k, v in DR_BY_GRADE.items()}
DR_GAIN_IMU = 1.0 - DR_BY_GRADE["tactical IMU heading hold over the leg"] / DR_BY_GRADE["magnetometer (fcs, ASSUMED)"]
DR_STATION_IMU_M = DR_BY_GRADE["tactical IMU heading hold over the leg"] * nav.T_STATION_S


# ───────────────────────────────────────────── 4. the jammer as a target
SIGMA_P_MEAS_DB = 1.0        # dB, the radio's RSSI measurement error — ASSUMED class figure
SIGMA_P_UNKNOWN_DB = 3.0     # dB, the jammer's unknown antenna pattern / ERP variation between two look angles — ASSUMED


def power_ratio_fix(d1_m, d2_m, sigma_db=math.sqrt(SIGMA_P_MEAS_DB ** 2 + SIGMA_P_UNKNOWN_DB ** 2)):
    """Two nodes at known positions measure the same jammer: the power ratio gives the range ratio d1/d2 =
    10^(dP/20) (free space). The 1-sigma error of the range ratio from the dB error, and the along-baseline
    position error it implies when the jammer is between the nodes at d1, d2: dx ~ (d1 d2 / (d1 + d2)) ln(10)/20 sigma."""
    r = d1_m / d2_m
    dr = r * math.log(10.0) / 20.0 * sigma_db
    dx = (d1_m * d2_m / (d1_m + d2_m)) * math.log(10.0) / 20.0 * sigma_db
    return dict(ratio=r, sigma_ratio=dr, sigma_x=dx)


JAMMER_FIX = power_ratio_fix(S_DESIGN_M / 2.0, S_DESIGN_M / 2.0)          # a jammer midway between two nodes
JAMMER_FIX_NEAR = power_ratio_fix(0.25 * S_DESIGN_M, 0.75 * S_DESIGN_M)
SECTOR_BEARING_SIGMA_DEG = 15.0   # deg, bearing from a 2-sector pod antenna by amplitude comparison — ASSUMED
BEARING_CROSS_M = S_DESIGN_M / 2.0 * SECTOR_BEARING_SIGMA_DEG * DEG    # m, the cross-range error at half a spacing


# ───────────────────────────────────────────── 5. time: burst and outage
T_SILENCE = sysm.SILENCE_S                        # s, sys 3b's buffer windows
TELEM_BPS = sysm.TELEM_RATE_BPS
BURST_T_S = {T: T * TELEM_BPS / PT_TOP[2] for T in T_SILENCE}     # s on the air to flush T of telemetry at the top rate
RANGE_TOP_M = sysm.radio_range_at_margin(sysm.FADE_MARGIN_DB, RADIO, PT_TOP[2])   # m, the hop at the top point (10 dB margin)
RANGE_BASE_M = sysm.radio_range_at_margin(sysm.FADE_MARGIN_DB, RADIO, RATE_BASE)
REACT_T_S = 0.5              # s, a reactive jammer's detect-and-key time — ASSUMED class figure
BURST_BEATS_REACTIVE = {T: BURST_T_S[T] < REACT_T_S for T in T_SILENCE}
OUTAGE_DESIGN_S = nav.T_LINK_OUTAGE_DESIGN_S
STORE_FWD_MB = OUTAGE_DESIGN_S * sysm.MWIR_STREAM_MBPS / 8.0     # MB of MWIR stream buffered over the design outage


# ───────────────────────────────────────────── 6. the anti-jamming fit
FIT = [
    # (item, dB bought (on the hop it serves), kg, W, EUR, basis)
    ("sectored pod antennas (2 per pod)", G_SECTOR_DBI - G_AC_DBI, 0.08, 0.0, 150.0, "ASSUMED class figures"),
    ("top-of-wing air-to-air antenna + diplexer/switch", AIRFRAME_SHIELD_DB, 0.06, 0.5, 120.0, "ASSUMED; R-AJ-3"),
    ("second mesh radio on 5.8 GHz (band agility; L-band rejected, inside the wideband sets)", 0.0, DUAL_BAND_DELTA_KG, DUAL_BAND_DELTA_W, 3000.0, "the baseline part on its 5 GHz band code; duty ASSUMED"),
    ("GNSS: 4-element CRPA, L1+L5, top-mounted", nav.CRPA_NULL_DB + AIRFRAME_SHIELD_DB, 0.35, 2.5, 4000.0, "ASSUMED class figures; nav R-NAV-6"),
    ("tactical IMU", 0.0, IMU_TACTICAL_KG, IMU_TACTICAL_W, 6000.0, "ASSUMED class figures"),
]
FIT_RECOMMENDED = [r for r in FIT if not r[0].startswith("tactical IMU")]
FIT_ADOPTED = True          # operator direction 2026-11-01 ("as hardened as possible"): the recommended fit is the aircraft's
#                              baseline from revision 10; layer 1 is NOT yet re-converged on it (UPSTREAM FINDING, section 6)
FIT_KG = sum(r[2] for r in FIT_RECOMMENDED)
FIT_W = sum(r[3] for r in FIT_RECOMMENDED)
FIT_EUR = sum(r[4] for r in FIT_RECOMMENDED)
FIT_DT_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW + FIT_KG, pd.HOTEL_W + FIT_W)[0] - pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]
FIT_MARGIN_LEFT_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW + FIT_KG, pd.HOTEL_W + FIT_W)[0] - pd.T_ONSTATION_REQ
FIT_HOLDS_REQ = FIT_MARGIN_LEFT_H >= 0.0
# the hardened configuration as flown (rev 10): what each link and the navigation do by default near the line
HARDENED_CONFIG = [
    ("navigation", "EKF source set 1 = the Jetson's image-referenced/VIO solution; GNSS is set 2, taken only when the Jetson "
                   "validates it against the image chain (anti-spoof); CRPA L1+L5 top-mounted; origin surveyed", "nav, ardu"),
    ("mesh radio", f"lowest operating point by default inside {ZHITEL['erp']/1e3:.0f} kW-class reach of the line (the base rate "
                   "already rides it); sectored pod antennas to the ground users; top-of-wing antenna for the air-to-air "
                   "backbone; second radio on 5.8 GHz keyed when 2.4 GHz is jammed", "aj, relay"),
    ("C2 915 MHz", "rear-area link only: inside the wideband sets' band, no jammer tolerance; its loss changes nothing (Continue)", "nav, modes"),
    ("Starlink", "keyed off (EMCON) on the transit legs and whenever the mesh backbone carries the traffic; the Ku question is R-NAV-8", "modes"),
    ("policy", "Continue through any outage, rally recovery, time ceiling; no autonomous action leads home", "nav, modes"),
    ("telemetry", "buffer-and-burst; store-and-forward of the MWIR product over the design outage", "sys 3b, aj 5"),
]


REQUIREMENTS = [
    ("R-AJ-1", "bench", f"Measure the baseline radio's J/S tolerance per operating point against a spot and a barrage jammer "
                        f"(the tier's lowest point is budgeted at {snr_req_db(PT_LOW):.1f} dB SNR, the base rate at "
                        f"{snr_req_db(PT_BASE):.1f} dB, with {PROCESSING_GAIN_DB:.0f} dB of processing gain ASSUMED on top); "
                        "replace PROCESSING_GAIN_DB and the sensitivity-derived SNR figures with the measured ones."),
    ("R-AJ-2", "operator", "State the jammer the mesh must survive: ERP class and minimum stand-off from the line "
                           f"(section 1's tables: a {JAMMER_ERP_W[2]:.0f} W jammer breaks the baseline ground hop inside "
                           f"{BASE_AC['standoff'][JAMMER_ERP_W[2]]/1e3:.0f} km and the air-to-air hop inside "
                           f"{BASE_A2A['standoff'][JAMMER_ERP_W[2]]/1e3:.0f} km). The fit of section 6 is sized to it."),
    ("R-AJ-3", "range", f"Measure the airframe shield: a top-of-wing antenna's gain toward a ground emitter at 0 to 10 deg "
                        f"depression, turret fitted, against the belly antenna's; budgeted {AIRFRAME_SHIELD_DB:.0f} dB (ASSUMED)."),
    ("R-AJ-4", "operator/EW", "Replace the EW class table (1b: reported bands, ASSUMED ERP classes) with the theatre's EW picture: "
                              "which sets, which bands (does anything above 2 GHz carry more than the trench class?), which "
                              f"ERP; the second band is chosen on it (5.8 GHz here); {P_JAMMER_COVERS_L5:.0%} of GNSS jammers "
                              "covering L5 is ASSUMED."),
    ("R-AJ-5", "software", "The radio reports RSSI and noise floor per link to the Jetson at >= 1 Hz; two nodes' reports are "
                           f"combined into a jammer fix by power ratio (sigma {JAMMER_FIX['sigma_x']/1e3:.1f} km midway between "
                           "nodes at the design spacing) and published to the operator as a jammer map; a sectored antenna adds "
                           f"a bearing (sigma {SECTOR_BEARING_SIGMA_DEG:.0f} deg ASSUMED)."),
    ("R-AJ-6", "flight test", "Fly the station with a calibrated jammer at the stand-offs of section 1: the ground hop drops to "
                              "the lowest point and holds; the air-to-air hop on the top antenna holds; the GNSS on the CRPA "
                              "holds; the mission continues (nav R-NAV-5) and the jammer fix of R-AJ-5 is within its sigma."),
    ("R-AJ-7", "pd/mass", f"The fit is ADOPTED (operator 2026-11-01): carry its {FIT_KG:.2f} kg and {FIT_W:.1f} W into pd.MASS_ITEMS "
                          "and sys.LOAD_ITEMS and re-run the pd/mass loop; until then the published station time is "
                          f"{FIT_DT_H*S_PER_MIN:+.1f} min optimistic."),
    ("R-AJ-8", "ardu/software", "GNSS is never the primary: EKF source set 1 is the Jetson's external navigation, set 2 is GNSS, "
                                "and the Jetson switches to set 2 only when the GNSS fix agrees with the image chain within "
                                f"{3 * nav.TRN_SIGMA_M:.0f} m (3 sigma of nav's fix) for 30 s; a disagreement is logged as a "
                                "spoofing event and set 1 is held. Acceptance: a spoofed fix injected in HIL never moves the "
                                "aircraft's position estimate."),
]

ASSUMPTIONS = [
    (f"PROCESSING_GAIN_DB {PROCESSING_GAIN_DB:.0f}", "the waveform's gain against a spot jammer beyond the sensitivity; not public; R-AJ-1"),
    (f"AIRFRAME_SHIELD_DB {AIRFRAME_SHIELD_DB:.0f}", "a top-of-wing antenna against a ground jammer from below; R-AJ-3"),
    (f"G_SECTOR_DBI {G_SECTOR_DBI:.0f}, G_RX_TOWARD_JAMMER_DBI {G_RX_TOWARD_JAMMER_DBI:.0f}", "sector antenna gain; dipole gain toward a low jammer"),
    (f"JAMMER_H_M {JAMMER_H_M:.0f} m, BW_BARRAGE_HZ {BW_BARRAGE_HZ/1e6:.0f} MHz, REACT_T_S {REACT_T_S:.1f} s", "the jammer's geometry, bandwidth and reaction time"),
    (f"P_JAMMER_COVERS_L5 {P_JAMMER_COVERS_L5:.0%}", "front-line GNSS jammers covering L5/E5; R-AJ-4"),
    (f"IMU_TACTICAL_KG {IMU_TACTICAL_KG:.2f}, IMU_TACTICAL_W {IMU_TACTICAL_W:.0f}, heading grades 0.5 / 0.2 deg", "inertial class figures"),
    (f"SIGMA_P_MEAS_DB {SIGMA_P_MEAS_DB:.0f}, SIGMA_P_UNKNOWN_DB {SIGMA_P_UNKNOWN_DB:.0f}, SECTOR_BEARING_SIGMA_DEG {SECTOR_BEARING_SIGMA_DEG:.0f}", "the jammer-fix error model"),
    ("GCS Yagi front-to-side 20 dB", "the C2 ground end's rejection of an off-axis jammer"),
    ("section 6 masses, powers and prices", "class figures for the fit; the second radio is the baseline part on its 5 GHz band code at an ASSUMED receive-mostly duty"),
    ("EW_CLASSES bands and ERP", "reported bands from open sources, ERP classes ASSUMED for sizing; R-AJ-4"),
]


def report():
    _hdr("0. SUMMARY — what a jammer does to the links, and what the aircraft can do about it")
    _wrap(f"In a quiet band the baseline mesh ({TIER['name']}) holds the ground hop at {R_GND_M/1e3:.0f} km with "
          f"{BASE_AC['margin']:.1f} dB of margin over a sensitivity that sits at the noise floor (SNR_req {snr_req_db(PT_BASE):.1f} dB), "
          f"so its J/S tolerance is {BASE_AC['JS_tol']:+.1f} dB: a jammer breaks it by matching the wanted signal, "
          f"{BASE_AC['S']:.0f} dBm at the disk edge. A {JAMMER_ERP_W[2]:.0f} W ground jammer breaks the hop from anywhere in the station's "
          f"{LOS_JAMMER_M/1e3:.0f} km line of sight (its stand-off, {BASE_AC['standoff'][JAMMER_ERP_W[2]]/1e3:.0f} km, is beyond the horizon) "
          f"and the air-to-air hop at the design spacing from {BASE_A2A['standoff'][JAMMER_ERP_W[2]]/1e3:.0f} km; the altitude that "
          f"buys the reach puts every jammer in view. The C2 link at {C2_RANGE_M/1e3:.0f} km is broken by any jammer in view "
          f"(J/S tolerance {C2_J_MAX_DBM - C2_S_DBM:+.0f} dB) and GNSS L1 on a bare antenna from {GNSS_STANDOFF_BARE[JAMMER_ERP_W[2]]/1e3:.0f} km. Stacked, the "
          f"mitigations the aircraft can carry buy {STACK_AC_GND_DB:.0f} dB on the ground hop (lowest rate, sectored pod antenna, "
          f"processing gain), {STACK_A2A_DB:.0f} dB on the air-to-air hop (plus the airframe shield of a top-of-wing antenna) "
          f"and {STACK_GND_RX_DB:.0f} dB at a directional ground end: the {JAMMER_ERP_W[2]:.0f} W jammer must then be inside "
          f"{STANDOFF_STACK_AC[JAMMER_ERP_W[2]]/1e3:.1f} km to break the ground hop and {STANDOFF_STACK_A2A[JAMMER_ERP_W[2]]/1e3:.1f} km "
          f"for the air-to-air hop. L5 and a top-mounted CRPA take GNSS denial to {GNSS_TOP_SHIELD_STANDOFF[JAMMER_ERP_W[2]]/1e3:.1f} km. "
          f"The fit costs {FIT_KG:.2f} kg, {FIT_W:.1f} W, about EUR {FIT_EUR:,.0f} and {FIT_DT_H*S_PER_MIN:+.1f} min of station, "
          f"leaving {FIT_MARGIN_LEFT_H*S_PER_MIN:+.1f} min over the requirement. Every decibel of it is a class figure until "
          f"R-AJ-1 and R-AJ-3 are measured; what the mesh must survive is the operator's to state (R-AJ-2).")

    _hdr("1. THE JAMMER IN THE LINK BUDGET (baseline radio, base rate, design geometry)")
    print(f"  receiver noise {noise_dbm(PT_BASE[1]):.1f} dBm in {PT_BASE[1]/1e6:.2f} MHz (NF {NF_DB:.0f} dB); base-rate point "
          f"'{PT_BASE[0]}' needs {snr_req_db(PT_BASE):.1f} dB SNR (sens {PT_BASE[3]:.0f} dBm); lowest point '{PT_LOW[0]}' "
          f"{snr_req_db(PT_LOW):.1f} dB")
    print(f"  jammer at {JAMMER_H_M:.0f} m, in view of the station to {LOS_JAMMER_M/1e3:.0f} km; aircraft gain toward it "
          f"{G_RX_TOWARD_JAMMER_DBI:.0f} dBi (ASSUMED)")
    print(f"  {'hop':50s}{'d km':>7s}{'S dBm':>8s}{'margin':>8s}{'J/S tol':>9s}" + "".join(f"{erp:>8.0f} W" for erp in JAMMER_ERP_W))
    for r in MESH_ROWS:
        print(f"  {r['name']:50s}{r['d']/1e3:7.1f}{r['S']:8.1f}{r['margin']:8.1f}{r['JS_tol']:9.1f}"
              + "".join(so_txt(r['standoff'][erp]) for erp in JAMMER_ERP_W))
    print(f"  (the last four columns: the stand-off in km inside which the jammer breaks the hop; 'in view' = beyond the "
          f"{LOS_JAMMER_M/1e3:.0f} km line of sight, so any jammer the station can see breaks it)")
    print(f"  C2 {F_C2_HZ/1e6:.0f} MHz at {C2_RANGE_M/1e3:.0f} km: S {C2_S_DBM:.1f} dBm, SNR_req {C2_SNR_REQ_DB:.1f} dB, J_max {C2_J_MAX_DBM:.1f} dBm; "
          f"stand-off km (aircraft end, dipole): " + ", ".join(so_txt(C2_STANDOFF[e], 1).strip() for e in JAMMER_ERP_W)
          + "; (GCS end, Yagi side lobe): " + ", ".join(so_txt(C2_STANDOFF_GCS_YAGI[e], 1).strip() for e in JAMMER_ERP_W))
    _wrap(f"The C2 link's J/S tolerance is {C2_J_MAX_DBM - C2_S_DBM:+.1f} dB: a 1 W link at {C2_RANGE_M/1e3:.0f} km is the weakest "
          "signal on the aircraft and the first thing a jammer takes. Its value (radio security 4) is a second path without "
          "the Jetson, not a path that survives jamming; the policy (nav) does not depend on it.")
    print(f"  GNSS L1 (nav): bare " + ", ".join(f"{GNSS_STANDOFF_BARE[e]/1e3:.1f}" for e in JAMMER_ERP_W)
          + " km; CRPA " + ", ".join(f"{GNSS_STANDOFF_CRPA[e]/1e3:.1f}" for e in JAMMER_ERP_W) + " km")
    _wrap(f"A link that closes with the design margin in a quiet band has that margin against a jammer and no more: at the "
          f"base rate the tier's lowest point needs {snr_req_db(PT_BASE):.1f} dB of SNR (sys's derived sensitivity sits at the "
          "noise floor), so the jammer only has to put the receiver's own signal level into it. The weak hops are the two "
          "long ones, the disk edge and the hop across a lost node; the air-to-air hop at the design spacing has 6 dB more.")

    _hdr("1b. THE RUSSIAN EW CLASSES (reported bands; ERP classes ASSUMED for sizing, R-AJ-4)")
    print(f"  {'class':46s}{'band GHz':>14s}{'ERP W':>8s}  reaches")
    for c in EW_CLASSES:
        reach = [n for n, f in LINK_BANDS.items() if covers(c, f)]
        print(f"  {c[0][:46]:46s}{c[1][0]/1e9:6.2f}-{c[1][1]/1e9:<7.2f}{c[2]:8.0f}  {', '.join(reach)}")
    print(f"  {'class':46s}{'mesh gnd':>10s}{'mesh a2a':>10s}{'C2':>10s}{'GNSS bare':>11s}{'GNSS CRPA':>11s}   (stand-off km inside which it breaks the link; - = not in its band)")
    for r in EW_STANDOFF:
        cells = []
        for k in ("mesh_gnd", "mesh_a2a", "c2", "gnss_bare", "gnss_crpa"):
            v = r[k]
            cells.append(f"{'-':>10s}" if v is None else (f"{'in view':>10s}" if v >= LOS_JAMMER_M else f"{v/1e3:10.1f}"))
        print(f"  {r['cls'][:46]:46s}" + "".join(cells[:3]) + cells[3].rjust(11) + cells[4].rjust(11))
    _wrap(f"The split that matters: the wideband area sets (Zhitel, Borisoglebsk class) stop at 2 GHz on their reported "
          f"coverage and so never touch the 2.4 GHz mesh, however many kilowatts they carry; they take GNSS L1 (bare antenna "
          f"anywhere in view; with the CRPA inside {ZHITEL['gnss_crpa']/1e3:.0f} km), the 915 MHz C2 and any L-band radio, which is "
          f"why the L-band hedge is rejected. The sets that reach 2.4 and 5.8 GHz are the trench anti-drone class at "
          f"{TRENCH['erp']:.0f} W (ASSUMED): they break the baseline ground hop from {TRENCH['mesh_gnd']/1e3:.0f} km and the "
          f"air-to-air hop from {TRENCH['mesh_a2a']/1e3:.0f} km, which the fit of section 2 cuts to "
          f"{standoff_with(STACK_AC_GND_DB, BASE_AC)[JAMMER_ERP_W[2]]/1e3:.0f} and {standoff_with(STACK_A2A_DB, BASE_A2A)[JAMMER_ERP_W[2]]/1e3:.1f} km. "
          "A second band at 5.8 GHz sits above every wideband set and is reached only by the trench class, at "
          f"{BAND2_FSPL_PENALTY_DB:.1f} dB more path loss ({BAND2_RANGE_GND_M/1e3:.0f} km ground hop at the design margin). "
          "The Ku satcom jammers are the Starlink question and are not computed here.")
    _hdr("2. MITIGATIONS IN DECIBELS (ground hop, aircraft receiving; the stand-off shrinks by 10^(dB/20))")
    print(f"  {'mitigation':78s}{'dB':>6s}" + "".join(f"{erp:>8.0f} W" for erp in JAMMER_ERP_W))
    for n, db, note, so in MITIGATION_ROWS:
        print(f"  {n[:78]:78s}{db:6.1f}" + "".join(so_txt(so[erp]) for erp in JAMMER_ERP_W))
        _wrap(note, indent="        ")
    print(f"  stacked on the ground hop (rate + sector + processing): {STACK_AC_GND_DB:.1f} dB -> " +
          ", ".join(so_txt(STANDOFF_STACK_AC[e], 1).strip() for e in JAMMER_ERP_W) + " km")
    print(f"  stacked on the air-to-air hop (+ airframe shield): {STACK_A2A_DB:.1f} dB -> " +
          ", ".join(so_txt(STANDOFF_STACK_A2A[e], 1).strip() for e in JAMMER_ERP_W) + " km")
    print(f"  stacked at a directional ground end (rate + 12 dBi + processing): {STACK_GND_RX_DB:.1f} dB -> " +
          ", ".join(so_txt(STANDOFF_STACK_GND[e], 1).strip() for e in JAMMER_ERP_W) + " km")
    _wrap(f"Altitude buys nothing against the jammer: the depression angle to a {JAMMER_ERP_W[2]:.0f} W jammer at its baseline "
          f"stand-off is {DEPRESSION_AT_STANDOFF_DEG[JAMMER_ERP_W[2]]:.1f} deg, so a belly antenna sees it clear and a top "
          f"antenna sees it through the airframe (the shield). Band agility: a second mesh radio on 5.8 GHz ({DUAL_BAND_DELTA_KG*1e3:.0f} g, "
          f"{DUAL_BAND_DELTA_W:.0f} W at the ASSUMED receive-mostly duty, {DUAL_BAND_DT_H*S_PER_MIN:+.1f} min of station) costs "
          f"{BAND2_FSPL_PENALTY_DB:.1f} dB of path loss and is reached only by the trench class (1b); the L-band option would have "
          f"gained {LBAND_FSPL_GAIN_DB:.1f} dB of path loss and sat inside the kilowatt sets' band, so it is rejected (R-AJ-4 confirms). Re-routing: a jammed node still hears its neighbours on the shielded "
          f"air-to-air hop, and their disks cover its users to {REACH_N1_M/1e3:.0f} km (relay's n-1 depth); a jammed AREA is the "
          "ground-hop stand-off above, and nothing re-routes a user the jammer sits next to.")

    _hdr("3. GNSS BEYOND THE CRPA — a second band, the airframe, the inertial grade")
    print(f"  L5/E5a {F_L5_HZ/1e6:.2f} MHz: +{L5_POWER_ADV_DB:.1f} dB power, +{L5_CHIP_ADV_DB:.0f} dB chipping rate against a narrowband "
          f"jammer, and a {F_L5_HZ/nav.F_L1_HZ:.3f}x longer wavelength: bare-antenna stand-off " +
          ", ".join(f"{GNSS_L5_STANDOFF_BARE[e]/1e3:.1f}" for e in JAMMER_ERP_W) + " km (L1: " +
          ", ".join(f"{GNSS_STANDOFF_BARE[e]/1e3:.1f}" for e in JAMMER_ERP_W) + f"); counts only against the {1-P_JAMMER_COVERS_L5:.0%} of jammers that stop at L1 (ASSUMED)")
    print(f"  top-mounted CRPA with the airframe shield ({AIRFRAME_SHIELD_DB:.0f} dB ASSUMED): " +
          ", ".join(f"{GNSS_TOP_SHIELD_STANDOFF[e]/1e3:.2f}" for e in JAMMER_ERP_W) + " km")
    print(f"  the DR between fixes (nav 3b) by heading reference, 1-sigma velocity and position after the {OUTAGE_DESIGN_S/S_PER_MIN:.0f} min outage:")
    for k in HDG_GRADES_DEG:
        print(f"    {k:46s}{HDG_GRADES_DEG[k]:5.1f} deg{DR_BY_GRADE[k]:8.2f} m/s{DR_OUTAGE_BY_GRADE[k]:10,.0f} m")
    _wrap(f"The wind term ({fcs.SIGMA_WIND_DR:.1f} m/s) is the floor: a tactical IMU ({IMU_TACTICAL_KG:.2f} kg, {IMU_TACTICAL_W:.0f} W, "
          f"ASSUMED) buys {DR_GAIN_IMU:.0%} of the DR rate and the image chain's heading buys the same for nothing once it runs. "
          f"What no inertial grade buys is a position without a fix: nav's {nav.DR_SIGMA_STATION_M/1e3:.1f} km at the station's end "
          f"becomes {DR_STATION_IMU_M/1e3:.1f} km. The IMU is not an anti-jamming item; it is dropped from the recommended fit "
          "(section 6) and kept in the table as the option it is.")

    _hdr("4. THE JAMMER AS A TARGET — the mast measures what jams it")
    print(f"  two nodes {S_DESIGN_M/1e3:.0f} km apart, RSSI error {SIGMA_P_MEAS_DB:.0f} dB, jammer pattern/ERP unknown {SIGMA_P_UNKNOWN_DB:.0f} dB (ASSUMED):")
    print(f"    jammer midway: range ratio {JAMMER_FIX['ratio']:.2f} +/- {JAMMER_FIX['sigma_ratio']:.2f}, position along the baseline +/- {JAMMER_FIX['sigma_x']/1e3:.1f} km")
    print(f"    jammer at a quarter: ratio {JAMMER_FIX_NEAR['ratio']:.2f} +/- {JAMMER_FIX_NEAR['sigma_ratio']:.2f}, +/- {JAMMER_FIX_NEAR['sigma_x']/1e3:.1f} km")
    print(f"    a sectored antenna's bearing ({SECTOR_BEARING_SIGMA_DEG:.0f} deg ASSUMED) gives +/- {BEARING_CROSS_M/1e3:.1f} km of cross-range at half a spacing")
    _wrap("Three nodes give a fix in two dimensions by power ratio alone, with no timing and no GNSS; the mesh is already a "
          "line of receivers at known positions (the image chain's positions, nav). The product is a jammer map for the "
          "operator and a stand-off the mission manager can plan around (R-AJ-5); it is not a targeting solution.")

    _hdr("5. TIME — buffer-and-burst against a reactive jammer; the outage")
    for T in T_SILENCE:
        print(f"  buffer {T/S_PER_MIN:4.0f} min of telemetry ({TELEM_BPS/1e3:.0f} kbit/s) -> {BURST_T_S[T]:.2f} s on the air at the top point "
              f"({PT_TOP[2]/1e6:.0f} Mbit/s): {'beats' if BURST_BEATS_REACTIVE[T] else 'does NOT beat'} a {REACT_T_S:.1f} s reactive jammer")
    print(f"  the top point reaches {RANGE_TOP_M/1e3:.1f} km at the design margin against {RANGE_BASE_M/1e3:.0f} km at the base rate: "
          f"a burst at the top rate is a short hop, so the burst is flown at the rate the range allows and lasts longer in proportion")
    _wrap(f"A burst shorter than the jammer's reaction gets through a reactive jammer; it does nothing against a barrage jammer "
          f"that is always on, which is the case the stand-offs of section 1 are written for. The design outage of "
          f"{OUTAGE_DESIGN_S/S_PER_MIN:.0f} min (nav) buffers {STORE_FWD_MB:.0f} MB of the MWIR stream on the Jetson for "
          "store-and-forward; the relay traffic of the ground users is lost for the outage, which is why the mesh's answer to "
          "a jammer is the neighbour's hop, not the buffer.")

    _hdr("6. THE ANTI-JAMMING FIT")
    print(f"  {'item':52s}{'dB':>6s}{'kg':>7s}{'W':>6s}{'EUR':>8s}  basis")
    for item, db, kg, w, eur, basis in FIT:
        print(f"  {item:52s}{db:6.1f}{kg:7.3f}{w:6.1f}{eur:8,.0f}  {basis}")
    print(f"  {'recommended (without the IMU)':52s}{'':6s}{FIT_KG:7.3f}{FIT_W:6.1f}{FIT_EUR:8,.0f}  station {FIT_DT_H*S_PER_MIN:+.1f} min -> "
          f"{FIT_MARGIN_LEFT_H*S_PER_MIN:+.1f} min over the requirement")
    _wrap("Order of value: the sectored pod antennas and the top-of-wing air-to-air antenna are cheap and buy the mesh its "
          "decibels; the CRPA is the GNSS answer and nav already requires it; the 5.8 GHz second radio is the band the "
          f"wideband sets do not reach (1b); the tactical IMU buys {DR_GAIN_IMU:.0%} of the DR rate for "
          f"{IMU_TACTICAL_KG:.2f} kg and is left out.")
    _hdr("6a. THE HARDENED CONFIGURATION AS FLOWN (rev 10: the recommended fit is ADOPTED as the baseline)")
    for what, how, owner in HARDENED_CONFIG:
        _wrap(f"* {what}: {how}. ({owner})")
    _wrap(f"The fit holds the requirement on the frozen aircraft: {FIT_MARGIN_LEFT_H*S_PER_MIN:+.1f} min over 1.5 h after its "
          f"{FIT_KG:.2f} kg and {FIT_W:.0f} W, inside layer 1's 5% design margin. "
          f"{'MET' if FIT_HOLDS_REQ else 'FAILED'}.")
    _hdr("UPSTREAM FINDING")
    _wrap(f"fischer26e_pd / fischer26e_sys: the adopted fit is not in layer 1's books. pd.MASS_ITEMS needs rows for the sectored "
          f"pod antennas (0.080 kg), the top-of-wing antenna and switch (0.060 kg), the second radio ({DUAL_BAND_DELTA_KG:.3f} kg) "
          f"and the CRPA (0.350 kg); sys.LOAD_ITEMS needs the switch (0.5 W), the second radio ({DUAL_BAND_DELTA_W:.1f} W at its duty) "
          f"and the CRPA (2.5 W): {FIT_KG:.3f} kg and {FIT_W:.1f} W in all. Until the pd/mass loop is re-run (REBASELINE-6 recipe) the "
          f"fit is an overlay that costs {-FIT_DT_H*S_PER_MIN:.1f} min of the published 1.595 h. Not edited here.")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(snr_req_db(PT_LOW) <= snr_req_db(PT_BASE) <= snr_req_db(PT_TOP), "SNR_req rises with the rate")
    for r in MESH_ROWS:
        ok(abs(r["JS_tol"] - (r["J_max"] - r["S"])) < 1e-9, "J/S tolerance is J_max - S")
        ok(r["J_max"] < r["S"], "the link needs S above J")
        ok(all(r["standoff"][a] < r["standoff"][b] for a, b in zip(JAMMER_ERP_W, JAMMER_ERP_W[1:])), "more power, more stand-off")
        ok(abs(r["standoff"][JAMMER_ERP_W[2]] / r["standoff"][JAMMER_ERP_W[0]] - 10.0) < 1e-6, "100x power = 10x range")
    ok(MESH_ROWS[2]["margin"] > MESH_ROWS[0]["margin"] and MESH_ROWS[2]["standoff"][JAMMER_ERP_W[2]] < MESH_ROWS[0]["standoff"][JAMMER_ERP_W[2]],
       "the shorter air-to-air hop has more margin and a shorter stand-off")
    ok(abs(MESH_ROWS[3]["margin"] - MESH_ROWS[0]["margin"]) < 0.5, "the lost-node hop and the disk edge are the same length and margin")
    ok(PT_BASE is PT_LOW or PT_BASE[3] >= PT_LOW[3], "the base rate rides the tier's lowest point or above")
    # J_max closed form: with J >> N, J_max = S - SNR_req
    ok(abs(j_max_dbm(-60.0, PT_BASE) - (-60.0 - snr_req_db(PT_BASE))) < 0.05, "J_max reduces to S - SNR_req when J >> N")
    ok(j_max_dbm(PT_BASE[3] - 1.0, PT_BASE) == -float("inf"), "a link below sensitivity has no jammer tolerance")
    ok(all(so[e] <= MITIGATION_ROWS[0][3][e] + 1e-9 for _n, _d, _no, so in MITIGATION_ROWS for e in JAMMER_ERP_W), "no mitigation lengthens the stand-off")
    ok(STACK_A2A_DB > STACK_AC_GND_DB, "the shielded hop stacks more")
    ok(abs(j_at_rx_dbm(100.0, 10e3, F_MESH_HZ, bw_rx_hz=5e6, bw_j_hz=100e6) - (j_at_rx_dbm(100.0, 10e3, F_MESH_HZ) - 10 * math.log10(20.0))) < 1e-9,
       "barrage dilution is the bandwidth ratio")
    ok(abs(LBAND_FSPL_GAIN_DB - 20 * math.log10(F_MESH_HZ / F_LBAND_HZ)) < 1e-12 and LBAND_FSPL_GAIN_DB > 0, "L-band path-loss advantage")
    ok(BAND2_FSPL_PENALTY_DB > 0 and BAND2_RANGE_GND_M < R_GND_M, "5.8 GHz is a shorter hop")
    ok(ZHITEL["mesh_gnd"] is None and ZHITEL["gnss_bare"] is not None, "the wideband set reaches GNSS, not the 2.4 GHz mesh")
    ok(TRENCH["mesh_gnd"] is not None and TRENCH["mesh_a2a"] is not None, "the trench class reaches the mesh")
    ok("L-band (rejected hedge)" in [k for k, v in COVERAGE.items() if ZHITEL["cls"] in v], "L-band sits inside the wideband set's band")
    ok(ZHITEL["cls"] not in COVERAGE["second band 5.8 GHz"], "5.8 GHz sits outside it")
    ok(FIT_HOLDS_REQ, "the adopted fit still meets 1.5 h on the frozen aircraft")
    ok(DUAL_BAND_DT_H < 0.0 and FIT_DT_H < 0.0, "mass and power cost station")
    ok(all(GNSS_L5_STANDOFF_BARE[e] < GNSS_STANDOFF_BARE[e] for e in JAMMER_ERP_W), "L5 shortens the bare stand-off")
    ok(all(GNSS_TOP_SHIELD_STANDOFF[e] < GNSS_STANDOFF_CRPA[e] for e in JAMMER_ERP_W), "the shield shortens the CRPA stand-off")
    ok(abs(DR_BY_GRADE["magnetometer (fcs, ASSUMED)"] - fcs.DR["sigma_v"]) < 1e-9, "the magnetometer grade reproduces fcs's DR rate")
    ok(min(DR_BY_GRADE.values()) > fcs.SIGMA_WIND_DR, "the wind term is the floor")
    ok(JAMMER_FIX["sigma_x"] < S_DESIGN_M / 2.0 and JAMMER_FIX_NEAR["sigma_x"] < JAMMER_FIX["sigma_x"], "the fix is inside the baseline and better off-centre")
    ok(all(BURST_T_S[T] > 0 for T in T_SILENCE), "bursts have a duration")
    ok(FIT_KG > 0 and FIT_W > 0 and len(FIT_RECOMMENDED) == len(FIT) - 1, "the fit weighs something and drops the IMU")
    ok(0.0 < DR_GAIN_IMU < 0.2, "the IMU buys less than a fifth of the DR rate (the wind term is the floor)")
    ok(RANGE_TOP_M < RANGE_BASE_M, "the top point is a shorter hop")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `aj`: ANTI-JAMMING — THE LINKS AND THE NAVIGATION UNDER A JAMMER (revision 9)")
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
