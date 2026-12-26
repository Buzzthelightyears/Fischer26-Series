#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — NAVIGATION AND CONTROL UNDER DENIAL, LAYER 3 (`nav`)
=====================================================================

Port of the 26E's revision-8 `fischer26e_nav.py` (HANDOVER 2026-11-02, class B). The
26E-LE flies 3-5 km behind a front where satellite navigation is jammed as a matter of
routine and its one command link is jammed in episodes. `fcs` section 6 treats a loss of
GNSS as a dead-reckoning contingency that ends in a return home; nothing in the package
says what the aircraft does when there is no fix from the rail to the canopy. This
module makes denial the DESIGN CASE and computes what the aircraft can still do.

WHAT THIS IS
------------
* 1. The denial baseline: GNSS absent for the whole sortie, the link absent in
  episodes, stated as requirements (R-NAV-LE-1, R-NAV-LE-2).
* 2. Unaided dead reckoning over the sortie: `fcs`'s velocity error integrated to the
  station's end and to the canopy.
* 3. The denied-mode chains, each as an error model with its ASSUMED inputs named:
  (a) visual-inertial odometry with loop closure on the station orbit — which needs a
  nadir navigation camera THE 26E-LE DOES NOT CARRY (the turret left with the payload
  swap; there is no camera in layer 1): the chain is computed for the camera `hard`
  puts in the fit, and the position floor WITHOUT it is dead reckoning;
  (c) GNSS under jamming with and without a controlled reception-pattern antenna (J/S
  against jammer power and stand-off); (d) the heading reference each chain rests on.
* 6. The link-denied policy. Operator decision 2026-11-01: a return to home reveals the
  launch team, so there is no RTL. The aircraft continues its planned mission
  autonomously through any link outage and recovers at a pre-planned RALLY point at a
  stand-off from the launch site. The energy the rally transit costs against `fcs`'s
  lost-link bingo home, and the recovery-zone size under each chain.
* 7. The backhaul under denial: the 26E-LE has no satellite path; its one link and the
  mesh node are stated, not computed (D7).
* 8. The ArduPilot mapping: the parameter rows the policy needs (failsafe actions,
  rally, the external-navigation EKF sources). Class A: copied verbatim from the 26E.

WHAT THIS IS NOT
----------------
Not a threat assessment and not an EW study: jammer powers appear only as the
independent variable of a J/S table on the AIRCRAFT'S OWN GNSS receiver (a platform
item, as `sys`'s co-site section treats it); nothing about the RF payload's reception
or emission is computed (D7). Not a VIO algorithm: the chain is an error model with
class figures, every one labelled ASSUMED, and ends in a REQUIREMENT that names the
flight test that replaces it. Not flight software: the ArduPilot rows in section 8 are a
mapping nobody has written to a 26E-LE parameter file (there is no `ardu` on the
26E-LE); nothing here is flight-cleared.

WHAT DID NOT PORT (HANDOVER section 3, class C)
-----------------------------------------------
Section 3b (image-referenced fixes with the turret): no gimballed camera, no `isr`.
Section 4 (geolocation re-budgeted): no mapping product on this aircraft; the payload's
own geolocation is out of scope (D7). Section 5 (the mesh with a navigation error): the
26E-LE has no `relay` link model; `msh` books the node's mass, power, heat and MAVLink
and, by D7, no range. Section 7 (Starlink): the terminal left with the payload swap.

METHOD AND SOURCES
------------------
Dead reckoning: `fcs.GNSS_DR` (the parent's three ASSUMED velocity errors at this
aircraft's cruise TAS), integrated linearly in time (a random-walk-in-velocity model
would grow as t^1.5 for the heading part; linear is the conservative envelope for a
wind step). VIO: drift as a fraction of distance flown, reset by loop closure once per
orbit (ASSUMED class figures for a monocular-inertial pipeline at this altitude; the
station orbit is a closed loop every lap, which is the one geometry where loop closure
is guaranteed). J/S: free-space path loss at L1 (`sys.GNSS_L1_HZ`, IS-GPS-200), the
specified minimum received C/A power -158.5 dBW (ICD-GPS-200 Table 3-V), a tracking
threshold J/S for a modern receiver and a CRPA null depth, both ASSUMED class figures.
Rally transit: `ops.P_BR_W` at `ops.V_BR` (best range), the model `ops` 2 uses for the
transit; the glide-down's ground distance at `ops.V_GLIDE` credited. Recovery footprint:
`rec.footprint_le`.
"""
import math
import fischer26e_pd as pd26e             # layer 0: the frozen frame (for the delta rows)
import fischer26e_sys as sys26e           # layer 0: C_LIGHT, radio_horizon_m, ORBIT_BANK_DEG
import fischer26e_fcs as fcs26e           # layer 0: the DR error sources (ASSUMED there)
import fischer26e_isr as isr26e           # layer 0: the GNSS receiver's horizontal class figure (GEO_GNSS_H) only
import fischer26ele_pd as pd              # layer 1 of THIS package
import fischer26ele_sd as sd              # layer 2 of THIS package
import fischer26ele_sys as sysm           # layer 3: GNSS_L1_HZ, the C2 link's fade-rule range
import fischer26ele_fcs as fcs            # layer 3: dead reckoning, the lost-link bingo
import fischer26ele_ops as ops            # layer 3: the composed aircraft's station, transit, best range, glide
import fischer26ele_rec as rec            # layer 3: the canopy footprint, the deployment height

G0 = pd.G0
MTOW = pd.MTOW
MTOW_COMPOSED = ops.MTOW_COMPOSED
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


# ───────────────────────────────────────────── 1. the denial baseline
# The theatre as the operator states it (2026-11-01): satellite navigation is denied along the
# front as a routine condition, not an incident; the command link is jammed in episodes.
# Durations are the operator's to state (R-NAV-LE-2); the sortie is the package's (ops: climb,
# the 8 km transit out and home, the composed station, the glide).
T_CLIMB_S = pd.MISSION["t_climb"]
T_TRANSIT_S = ops.SORTIE_CALM["t_tr"]        # s, the part of the 8 km transit the climb and glide do not cover (ops, calm)
T_STATION_S = ops.T_STATION_H * S_PER_H      # s, the composed aircraft's station, calm, after the transit (ops)
T_DESC_S = ops.T_DESC_S
T_SORTIE_S = T_CLIMB_S + T_TRANSIT_S + T_STATION_S + T_DESC_S   # s, climb + transit + station + glide
T_LINK_OUTAGE_DESIGN_S = 20.0 * S_PER_MIN    # s, the link outage the policy must ride through — ASSUMED
#                                               (a jamming episode; the operator states the real one, R-NAV-LE-2)

V_TAS = ops.V_STATION                        # m/s, station TAS (layer 1's cruise point, via ops)
ORBIT_BANK_DEG = sys26e.ORBIT_BANK_DEG       # deg, the station orbit `sys` carries (ASSUMED there)
R_ORBIT_M = V_TAS ** 2 / (G0 * math.tan(ORBIT_BANK_DEG * DEG))      # m, the station orbit radius
T_LAP_S = 2.0 * math.pi * R_ORBIT_M / V_TAS                         # s, one lap
LAPS_ON_STATION = T_STATION_S / T_LAP_S
D_STATION_M = V_TAS * T_STATION_S                                   # m flown on station


# ───────────────────────────────────────────── 2. unaided dead reckoning
SIGMA_V_DR = fcs.GNSS_DR["sigma_v"]          # m/s, 1-sigma velocity error of the unaided DR (fcs section 6)
T_DR_CASES = (5.0 * S_PER_MIN, 15.0 * S_PER_MIN, 30.0 * S_PER_MIN, T_STATION_S, T_SORTIE_S)


def dr_sigma(t_s):
    """Position 1-sigma (m) after t_s of unaided dead reckoning (fcs's rate, linear)."""
    return SIGMA_V_DR * t_s


DR_SIGMA_STATION_M = dr_sigma(T_STATION_S)
DR_SIGMA_SORTIE_M = dr_sigma(T_SORTIE_S)
DR_SIGMA_OUTAGE_M = dr_sigma(T_LINK_OUTAGE_DESIGN_S)


# ───────────────────────────────────────────── 3. the denied-mode chains
# 3a. visual-inertial odometry (VIO) with loop closure on the orbit — WITH A CAMERA.
# The 26E-LE carries no camera: the turret left with the payload swap and layer 1 fits
# none (pd: "no camera, no Starlink"). A monocular-inertial pipeline on a nadir
# navigation camera (the fit item `hard` carries, ASSUMED class figures there)
# accumulates position error as a fraction of distance flown; closing a loop resets
# the error to the closure's own residual. The station orbit is a closed loop every
# lap. In the climb and the transit there is no loop to close.
NAV_CAMERA_IN_LAYER1 = False  # layer 1 fits no camera; True only if pd.MASS_ITEMS ever carries one (checked in selfcheck)
VIO_DRIFT_FRAC = 0.01       # position drift / distance flown, open loop — ASSUMED (class figure
#                              for monocular-inertial odometry on a nadir camera; 0.5-2% in the literature)
VIO_CLOSURE_FRAC = 0.3      # error left after a loop closure, as a fraction of the lap's drift — ASSUMED
VIO_MIN_GSD_M = 1.0         # m, the camera GSD the pipeline is budgeted on — ASSUMED (a nadir EO camera by day;
#                              at night the same camera needs an illuminated scene or a thermal core, R-NAV-LE-4)


def vio_sigma(d_flown_m, closed=False):
    """Position 1-sigma (m) after d_flown_m of odometry; `closed` = the loop
    was just closed (the orbit lap), so only the closure residual remains."""
    drift = VIO_DRIFT_FRAC * d_flown_m
    return VIO_CLOSURE_FRAC * drift if closed else drift


VIO_SIGMA_LAP_OPEN_M = vio_sigma(2.0 * math.pi * R_ORBIT_M)          # worst point of a lap, before closure
VIO_SIGMA_LAP_CLOSED_M = vio_sigma(2.0 * math.pi * R_ORBIT_M, True)  # just after closure
VIO_SIGMA_CLIMB_M = vio_sigma(V_TAS * T_CLIMB_S)                     # the climb, no loop (an upper bound: the climb is
#                                                                        flown in a loiter over the field, which also closes)
VIO_SIGMA_TRANSIT_M = vio_sigma(ops.TRANSIT_M)                       # the 8 km transit to the station, no loop
# VIO is RELATIVE navigation: on station its loop closure bounds the drift within the orbit, but the
# orbit's own absolute position is the anchor (the surveyed launch site) plus everything accumulated
# since with no loop to close: the climb and the transit. The station error is the anchor error and
# the lap's open-loop drift, root-sum-squared.
VIO_SIGMA_STATION_M = math.sqrt(VIO_SIGMA_CLIMB_M ** 2 + VIO_SIGMA_TRANSIT_M ** 2 + VIO_SIGMA_LAP_OPEN_M ** 2)

# 3c. GNSS under jamming: J/S at the aircraft's own antenna, with and without a CRPA (a platform item)
F_L1_HZ = sysm.GNSS_L1_HZ   # Hz, GPS L1 — CITED (IS-GPS-200), as sys's co-site section carries it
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
    return 20.0 * math.log10(d_m) + 20.0 * math.log10(f_hz) + 20.0 * math.log10(4.0 * math.pi / sys26e.C_LIGHT)


def js_db(erp_w, d_m):
    """Jammer-to-signal ratio (dB) at the aircraft's antenna, free space, line of sight."""
    j_dbw = 10.0 * math.log10(erp_w) - fspl_db(d_m) + G_RX_L1_DBI
    return j_dbw - S_MIN_DBW


def jammer_standoff_m(erp_w, tolerated_js_db):
    """Range (m) at which J/S falls to the tolerated value: closer, the receiver loses track."""
    # J/S = 10 log ERP - FSPL(d) + G - S_min = tolerated  ->  FSPL(d) = 10 log ERP + G - S_min - tolerated
    fspl = 10.0 * math.log10(erp_w) + G_RX_L1_DBI - S_MIN_DBW - tolerated_js_db
    return 10.0 ** ((fspl - 20.0 * math.log10(F_L1_HZ) - 20.0 * math.log10(4.0 * math.pi / sys26e.C_LIGHT)) / 20.0)


JS_TABLE = [(erp, [js_db(erp, d * 1e3) for d in JAMMER_RANGES_KM]) for erp in JAMMER_ERP_W]
STANDOFF_BARE_M = {erp: jammer_standoff_m(erp, JS_TRACK_DB) for erp in JAMMER_ERP_W}
STANDOFF_CRPA_M = {erp: jammer_standoff_m(erp, JS_TRACK_DB + CRPA_NULL_DB) for erp in JAMMER_ERP_W}
JAMMER_H_M = 2.0            # m, a ground jammer's antenna — ASSUMED (a vehicle roof)
LOS_TO_GROUND_JAMMER_M = sys26e.radio_horizon_m(pd.H_AGL_STATION, JAMMER_H_M)   # m, a jammer at 2 m is in view to the horizon
STANDOFF_MIN_M = ops.STANDOFF_MIN_M                                              # m, the station's own stand-off behind the FLOT (layer 1)

# 3d. the heading reference every chain rests on
SIGMA_HDG_MAG_DEG = fcs26e.SIGMA_HDG_MAG_DEG    # deg, the parent fcs's magnetometer heading (ASSUMED there; fcs uses it)
HDG_CROSSTRACK_PER_KM_M = 1000.0 * SIGMA_HDG_MAG_DEG * DEG   # m of cross-track per km flown on heading alone


# ───────────────────────────────────────────── the chains, as the rest of the file uses them
GNSS_H_SIGMA_M = isr26e.GEO_GNSS_H           # m, L1+SBAS horizontal, a receiver class figure (the parent isr's; not a turret figure)
CHAINS = [
    ("GNSS L1+SBAS (receiver class figure)", GNSS_H_SIGMA_M),
    (f"unaided DR, {T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min", DR_SIGMA_OUTAGE_M),
    (f"unaided DR, {T_STATION_S/S_PER_H:.2f} h station", DR_SIGMA_STATION_M),
    ("VIO with the fit's nadir camera, orbit loop closed each lap", VIO_SIGMA_STATION_M),
]
K_SIGMA = 2.0               # the recovery zone is sized on the 2-sigma position error — ASSUMED design rule


# ───────────────────────────────────────────── 6. the link-denied policy: no RTL
# Operator decision 2026-11-01: a return to the launch site under a link failsafe tells an
# observer where the launch team is. The aircraft therefore (i) continues its planned mission
# autonomously through a link outage, and (ii) ends every sortie, nominal or degraded, at a
# pre-planned RALLY point at a stand-off from the launch site, chosen per sortie. Nothing the
# aircraft does on its own leads it to the launch site.
RALLY_STANDOFF_M = 10.0e3   # m, rally point to LAUNCH SITE — ASSUMED design value (the operator sets it per
#                              sortie, R-NAV-LE-7); it is what the policy protects, not what the transit costs
RALLY_RANGE_DESIGN_M = 30.0e3   # m, STATION to rally point, the leg the aircraft flies — ASSUMED design value
#                                  (the station's own stand-off behind the line is layer 1's 3-5 km); the table runs 0-60 km
RALLY_CASES_M = (0.0, 10.0e3, 20.0e3, 30.0e3, 40.0e3, 60.0e3)
W_TRANSIT_CASES = ops.W_TRANSIT          # m/s, ops's head/tail wind cases (0, 5, 10)
V_BR = ops.V_BR                          # m/s TAS, ops's best-range speed at the station altitude (composed mass)
P_TRANSIT_W = ops.P_BR_W                 # W at the pack, level flight at V_BR, hotel and trim included (ops)
P_STATION_W = ops.P_STATION_W            # W at the pack on station (ops, composed)
V_GLIDE_TAS = ops.V_GLIDE                # m/s TAS, ops's best-glide speed at the station (prop folded)
W_HOME_DESIGN = fcs26e.W_DESIGN          # m/s, the parent's design headwind for the return home (fcs uses it)
E_HOME_WH = fcs.energy_to_home_le(fcs.D_HOME_M, W_HOME_DESIGN)   # Wh, fcs's lost-link bingo: loiter + home against the design wind
#                                                                   (the 26E-LE's analogue of the 26E ardu's RTL allowance)


def rally_transit(d_m, w_ms=0.0, v=V_BR):
    """Station to rally: time (s) and energy (Wh) at V_BR against a headwind w (the station-to-rally leg
    is flown once; no return). The glide-down is already in the mission books (pd.MISSION['E_desc'], ops's
    T_DESC_S at V_GLIDE) and covers a ground distance, credited here."""
    gs = v - w_ms
    if gs <= 0.0:
        return dict(t=None, E=None, d_glide=0.0, d_rem=d_m)
    d_glide = max(0.0, T_DESC_S * (V_GLIDE_TAS - w_ms))   # ground covered by the booked glide
    d_rem = max(0.0, d_m - d_glide)
    t = d_rem / gs
    return dict(t=t, E=P_TRANSIT_W * t / S_PER_H, d_glide=d_glide, d_rem=d_rem)


RALLY_TABLE = [(d, [rally_transit(d, w) for w in W_TRANSIT_CASES]) for d in RALLY_CASES_M]
RALLY_DESIGN = rally_transit(RALLY_RANGE_DESIGN_M, W_TRANSIT_CASES[-1])  # the design leg at the worst wind
D_GLIDE_FREE_M = rally_transit(0.0, W_TRANSIT_CASES[-1])["d_glide"]      # m the glide covers into the worst wind
D_GLIDE_FREE_CALM_M = rally_transit(0.0, 0.0)["d_glide"]
E_RALLY_WH = RALLY_DESIGN["E"]
T_RALLY_S = RALLY_DESIGN["t"]
DT_STATION_RALLY_H = (E_HOME_WH - E_RALLY_WH) / P_STATION_W      # h of station the policy returns (+) or costs (-)
#                                                                   against fcs's bingo home (loiter + 8 km into the design wind)

# The outage itself: continue the mission. The energy is the planned mission's (nothing changes);
# what changes is where the aircraft is when the link returns, which is the navigation question
# (sections 2/3), and what the recovery needs if the outage never ends (below).
# The recovery zone under each chain: rec's footprint at ops's recovery wind limit plus the chain's
# position error at the sortie's end, 2-sigma.
V10_REC_M_S = ops.V10_RECOVERY_LIMIT_LE       # m/s at 10 m, the recovery limit in the required field (ops)
FOOT = rec.footprint_le(rec.H_DEPLOY_NOM, V10_REC_M_S)
R_FOOT_M = FOOT["R"]


def recovery_zone_r(s_nav_end_m):
    """Radius (m) of the cleared zone: the canopy footprint plus the 2-sigma navigation error at release."""
    return R_FOOT_M + K_SIGMA * s_nav_end_m


ZONE = [(name, s, recovery_zone_r(s)) for name, s in CHAINS]
ZONE_R_GNSS_M = recovery_zone_r(GNSS_H_SIGMA_M)
ZONE_R_DR_SORTIE_M = recovery_zone_r(DR_SIGMA_SORTIE_M)
ZONE_R_VIO_M = recovery_zone_r(VIO_SIGMA_STATION_M)

# The arming rule under denial: the recovery sequence must not need a link or a GNSS fix. It is
# time-and-energy triggered at the rally loiter (the mission's last waypoint), with a hard ceiling on
# time-since-launch (the sortie's planned duration plus the rally transit plus a margin) after which
# the aircraft deploys where it believes it is.
T_DEPLOY_CEILING_S = T_SORTIE_S + T_RALLY_S + T_LINK_OUTAGE_DESIGN_S


# ───────────────────────────────────────────── 7. the backhaul under denial (D7: stated, not computed)
C2_RANGE_FADE_M = sysm.C2_RANGE_FADE_M        # m, the single C2 path's fade-rule range (sys, the platform's own link)
T_SORTIE_SYS_H = sysm.T_SORTIE_LE_H           # h, sys's sortie (its own phase set), beside this file's


# ───────────────────────────────────────────── 8. the ArduPilot mapping (class A: verbatim from the 26E)
# What a 26E-LE `ardu` would write for the policy. Enumerations are ArduPlane 4.7's (the parameter
# documentation): FS_LONG_ACTN 0 = Continue (in AUTO the mission continues), FS_GCS_ENABL 1 = heartbeat
# failsafe armed (so the FC KNOWS the link is gone, for logging and for the Lua script), RALLY_TOTAL >= 1
# makes every RTL go to the nearest rally point and never home, RTL_AUTOLAND 0. EK3 sources for the
# Jetson's external navigation (VISION_POSITION_ESTIMATE): POSXY 6 / VELXY 6 / YAW 6 = ExternalNav,
# POSZ 1 = baro. Revision 10 of the 26E (hardening, operator 2026-11-01): the external-navigation chain
# is source set 1, the DEFAULT; GNSS is set 2 and is selected by the Jetson only when its fix agrees
# with the external chain (the anti-spoof rule; the 26E's `aj` is not ported here — see the handover). GNSS is never the aircraft's primary navigation. On the
# 26E-LE source set 1 has a sensor only when the fit's camera is carried (section 3a).
AP_FS_CONTINUE = 0
AP_FS_GCS_ENABLED = 1
AP_EK3_SRC_EXTNAV = 6
AP_EK3_SRC_BARO = 1
AP_EK3_SRC_GPS = 3
AP_EK3_SRC_COMPASS = 1
FS_LONG_TIMEOUT_S = T_LINK_OUTAGE_DESIGN_S      # s, a long failsafe is declared only after the design outage


def ardu_policy_rows():
    """(name, value, format, source): the rows a 26E-LE ardu appends to its parameter table."""
    return [
        ("FS_GCS_ENABL", AP_FS_GCS_ENABLED, "d", "nav R-NAV-LE-5: the FC declares the link loss (logging, Lua); the action is Continue"),
        ("FS_SHORT_ACTN", AP_FS_CONTINUE, "d", "nav: continue the mission through a link outage (no RTL: operator 2026-11-01)"),
        ("FS_LONG_ACTN", AP_FS_CONTINUE, "d", "nav: continue the mission through a link outage (no RTL: operator 2026-11-01)"),
        ("FS_LONG_TIMEOUT", FS_LONG_TIMEOUT_S, ".0f", f"nav T_LINK_OUTAGE_DESIGN_S: {T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min before a long failsafe is even declared"),
        ("RALLY_TOTAL", 1, "d", "nav: one rally point per sortie; any RTL (battery low) goes there, never home"),
        ("RALLY_LIMIT_KM", 0, "d", "nav: the rally point is used whatever its distance (0 = no limit)"),
        ("RTL_AUTOLAND", 0, "d", "nav: no autoland; the canopy is the landing (rec)"),
        ("EK3_SRC1_POSXY", AP_EK3_SRC_EXTNAV, "d", "source set 1 (DEFAULT): the Jetson's VIO solution (nav section 3a; needs the fit's camera)"),
        ("EK3_SRC1_VELXY", AP_EK3_SRC_EXTNAV, "d", "source set 1: external navigation velocity"),
        ("EK3_SRC1_POSZ", AP_EK3_SRC_BARO, "d", "baro-DEM altitude in both sets (fcs section 6)"),
        ("EK3_SRC1_YAW", AP_EK3_SRC_EXTNAV, "d", "the Jetson's heading from the inertial integration (replaces the magnetometer's 2 deg)"),
        ("EK3_SRC2_POSXY", AP_EK3_SRC_GPS, "d", "source set 2: GNSS (CRPA, R-NAV-LE-6), selected by the Jetson only when validated against set 1 (the anti-spoof rule; the 26E's `aj` is not ported here — see the handover)"),
        ("EK3_SRC2_VELXY", AP_EK3_SRC_GPS, "d", "source set 2: GNSS"),
        ("EK3_SRC2_POSZ", AP_EK3_SRC_BARO, "d", "baro-DEM altitude"),
        ("EK3_SRC2_YAW", AP_EK3_SRC_COMPASS, "d", "compass as the fallback heading (fcs SIGMA_HDG_MAG_DEG, the compass swing)"),
        ("EK3_SRC3_POSXY", 0, "d", "source set 3: dead reckoning (no position source): airspeed, wind estimate and compass only"),
        ("EK3_SRC3_VELXY", 0, "d", "source set 3: none"),
        ("EK3_SRC3_POSZ", AP_EK3_SRC_BARO, "d", "baro-DEM altitude"),
        ("EK3_SRC3_YAW", AP_EK3_SRC_COMPASS, "d", "compass"),
    ]


ARDU_POLICY_ROWS = ardu_policy_rows()


# ───────────────────────────────────────────── delta against the 26E (the parent's values read live)
_V26 = pd26e.V_CRUISE_DESIGN
_SV26 = math.sqrt(fcs26e.SIGMA_WIND_DR ** 2 + (fcs26e.SIGMA_TAS_FRAC * _V26) ** 2 + (_V26 * fcs26e.SIGMA_HDG_MAG_DEG * DEG) ** 2)
DELTA_ROWS = [
    ("DR velocity error, 1-sigma (m/s)", _SV26, SIGMA_V_DR, "the same three error sources at this aircraft's slower cruise TAS"),
    ("DR after 20 min (m)", _SV26 * T_LINK_OUTAGE_DESIGN_S, DR_SIGMA_OUTAGE_M, "proportional to the velocity error"),
    ("station orbit radius (m)", _V26 ** 2 / (G0 * math.tan(ORBIT_BANK_DEG * DEG)), R_ORBIT_M, "V^2 / (g tan phi) at sys's bank"),
    ("line of sight to a 2 m ground jammer (km)", sys26e.radio_horizon_m(pd26e.H_AGL_DESIGN, JAMMER_H_M) / 1e3, LOS_TO_GROUND_JAMMER_M / 1e3,
     "the lower station sees fewer jammers; the stand-offs of 3c are the same (free space)"),
    ("navigation sensor in layer 1", 1, 0, "the 26E's turret (image chain) left with the payload swap; the 26E-LE has no camera"),
]


# ───────────────────────────────────────────── requirements and assumptions
REQUIREMENTS = [
    ("R-NAV-LE-1", "operator/nav", "GNSS denial is the design case: the aircraft shall complete the planned sortie "
                                   f"({T_SORTIE_S/S_PER_H:.2f} h) and recover inside the rally zone with no satellite fix from "
                                   "the rail to the canopy. Acceptance: one full sortie flown with the GNSS antenna disconnected, "
                                   "release inside the zone of section 6 for the chain fitted."),
    ("R-NAV-LE-2", "operator", "State the link-outage duration the policy must ride through (design value "
                               f"{T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min, ASSUMED) and whether the mission continues or holds "
                               "position during it; the one C2 link and the mesh node are assumed jammed together."),
    ("R-NAV-LE-3", "nav/fcs", f"Unaided dead reckoning is a {DR_SIGMA_OUTAGE_M:,.0f} m 1-sigma error after the design outage and "
                              f"{DR_SIGMA_STATION_M/1e3:.1f} km after the station: it is the fallback below every chain, never the "
                              "chain. WITHOUT the fit's camera it is the only chain this aircraft has once GNSS is gone. "
                              "Acceptance: the drift measured in fcs's R-FCS-LE dead-reckoning test is at or below fcs's rate."),
    ("R-NAV-LE-4", "nav/programme", "Visual-inertial odometry on the fit's nadir camera: measure the open-loop drift fraction "
                                    f"(budgeted {VIO_DRIFT_FRAC:.0%} of distance) and the closure residual ({VIO_CLOSURE_FRAC:.0%} of "
                                    "a lap's drift) by day, at night (illumination or a thermal core), over snow (Nordic winter) and "
                                    "over featureless terrain (Sahel), on the station orbit; the chain is budgeted at "
                                    f"{VIO_SIGMA_STATION_M:,.0f} m 1-sigma on station. Below that it is DR at {DR_SIGMA_STATION_M/1e3:.1f} km."),
    ("R-NAV-LE-5", "nav/fcs/software", "No autonomous action leads the aircraft to the launch site: link-loss actions are Continue, "
                                       "every RTL resolves to the sortie's rally point, the recovery sequence is time-and-energy "
                                       "triggered and needs neither a link nor a fix. Acceptance: HIL with the link and the GNSS cut "
                                       "at the station, the aircraft completes the mission and releases at the rally loiter; the hard "
                                       f"ceiling T_DEPLOY_CEILING {T_DEPLOY_CEILING_S/S_PER_H:.2f} h after launch releases the canopy "
                                       "where the aircraft believes it is."),
    ("R-NAV-LE-6", "nav/sys", f"GNSS antenna: a {CRPA_ELEMENTS}-element CRPA with >= {CRPA_NULL_DB:.0f} dB null depth, so that a "
                              f"{JAMMER_ERP_W[2]:.0f} W jammer must be inside {STANDOFF_CRPA_M[JAMMER_ERP_W[2]]/1e3:.1f} km (bare antenna: "
                              f"{STANDOFF_BARE_M[JAMMER_ERP_W[2]]/1e3:.0f} km) to deny L1 — at a {STANDOFF_MIN_M/1e3:.0f} km stand-off "
                              "behind the line the bare antenna is denied by any jammer on the line; Galileo OSNMA or an equivalent "
                              "authenticated signal where available against spoofing. The CRPA's co-site with the payload's masts is "
                              "sys's (R-SYS-LE co-site rows). Acceptance: tracking held on a bench against a calibrated jammer at the "
                              "table's J/S."),
    ("R-NAV-LE-7", "operator/ops", f"Each sortie names its rally point at a stand-off from the launch site (design value "
                                   f"{RALLY_STANDOFF_M/1e3:.0f} km) and a cleared recovery zone of radius {ZONE_R_VIO_M/1e3:.1f} km (VIO "
                                   f"with the camera) or {ZONE_R_DR_SORTIE_M/1e3:.1f} km (dead reckoning only, the aircraft as layer 1 "
                                   f"fits it) at the {V10_REC_M_S:.1f} m/s surface-wind limit."),
    ("R-NAV-LE-8", "operator", "Decide the navigation sensor: the 26E-LE as layer 1 fits it has NO camera, so under GNSS denial its "
                               f"position is dead reckoning ({DR_SIGMA_STATION_M/1e3:.1f} km at the station's end) and the rally "
                               "point is a region, not a point. The hardened fit (`hard`) carries a nadir navigation camera as an "
                               "ASSUMED class item; adopt it (and its mass against the launcher ceiling) or accept the DR floor."),
]

ASSUMPTIONS = [
    (f"T_LINK_OUTAGE_DESIGN_S {T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min", "the link outage the policy rides through; R-NAV-LE-2"),
    (f"VIO_DRIFT_FRAC {VIO_DRIFT_FRAC:.0%} of distance, VIO_CLOSURE_FRAC {VIO_CLOSURE_FRAC:.0%}, VIO_MIN_GSD_M {VIO_MIN_GSD_M:.0f} m",
     "monocular-inertial odometry class figures on a camera the aircraft does not yet carry; R-NAV-LE-4, R-NAV-LE-8"),
    (f"JS_TRACK_DB {JS_TRACK_DB:.0f} dB, CRPA_NULL_DB {CRPA_NULL_DB:.0f} dB, G_RX_L1_DBI {G_RX_L1_DBI:.0f} dBi, JAMMER_H_M {JAMMER_H_M:.0f} m",
     "receiver tracking threshold, null depth, antenna gain toward the jammer, the jammer's height; R-NAV-LE-6"),
    (f"K_SIGMA {K_SIGMA:.0f}", "the recovery zone is sized on the 2-sigma error"),
    (f"RALLY_STANDOFF_M {RALLY_STANDOFF_M/1e3:.0f} km, RALLY_RANGE_DESIGN_M {RALLY_RANGE_DESIGN_M/1e3:.0f} km", "rally point to launch site; station to rally point; R-NAV-LE-7"),
    ("rally transit at ops.V_BR, no return leg", "the aircraft recovers at the rally point; the glide-down's ground distance at ops.V_GLIDE is credited"),
    ("DR grows linearly in time", "a wind step; a random walk would grow as t^1.5 for the heading part (fcs section 6)"),
    ("jammer in free space, line of sight", "at the station every ground jammer inside the radio horizon is in view"),
    ("GNSS_H_SIGMA_M = the parent isr's receiver class figure", "an L1+SBAS receiver's horizontal 1-sigma; not a turret figure"),
]


# ───────────────────────────────────────────── report
def report():
    _hdr("0. SUMMARY — denial as the design case")
    _wrap(f"The aircraft flies a {T_SORTIE_S/S_PER_H:.2f} h sortie with {T_STATION_S/S_PER_H:.2f} h on station in a "
          f"{R_ORBIT_M:.0f} m orbit ({ORBIT_BANK_DEG:.0f} deg bank, {T_LAP_S:.0f} s a lap, {LAPS_ON_STATION:.0f} laps). "
          f"Unaided dead reckoning at fcs's {SIGMA_V_DR:.2f} m/s is {DR_SIGMA_OUTAGE_M:,.0f} m after the "
          f"{T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min design outage, {DR_SIGMA_STATION_M/1e3:.1f} km after the station and "
          f"{DR_SIGMA_SORTIE_M/1e3:.1f} km at the canopy (1-sigma). THE 26E-LE CARRIES NO CAMERA: as layer 1 fits it, dead "
          f"reckoning is the only chain it has once GNSS is gone, and the recovery zone is {ZONE_R_DR_SORTIE_M/1e3:.1f} km. "
          f"With the nadir camera of the hardened fit, VIO closed every lap holds {VIO_SIGMA_STATION_M:,.0f} m "
          f"(zone {ZONE_R_VIO_M/1e3:.1f} km). A {CRPA_ELEMENTS}-element CRPA keeps L1 unless a {JAMMER_ERP_W[2]:.0f} W jammer "
          f"is inside {STANDOFF_CRPA_M[JAMMER_ERP_W[2]]/1e3:.1f} km (bare antenna {STANDOFF_BARE_M[JAMMER_ERP_W[2]]/1e3:.0f} km): "
          f"at a {STANDOFF_MIN_M/1e3:.0f} km stand-off the bare antenna is denied from the line itself. No RTL: the "
          f"station-to-rally leg of {RALLY_RANGE_DESIGN_M/1e3:.0f} km into {W_TRANSIT_CASES[-1]:.0f} m/s costs "
          f"{E_RALLY_WH:.0f} Wh against fcs's {E_HOME_WH:.0f} Wh bingo home ({DT_STATION_RALLY_H*S_PER_MIN:+.1f} min of station).")

    _hdr("1. THE DENIAL BASELINE (R-NAV-LE-1, R-NAV-LE-2)")
    print(f"  sortie {T_SORTIE_S/S_PER_H:.2f} h = climb {T_CLIMB_S/S_PER_MIN:.1f} min + transit {T_TRANSIT_S/S_PER_MIN:.1f} min "
          f"(the part the climb and glide do not cover, ops) + station {T_STATION_S/S_PER_MIN:.0f} min (composed, ops) + glide "
          f"{T_DESC_S/S_PER_MIN:.1f} min; sys's own phase set gives {T_SORTIE_SYS_H:.2f} h")
    print(f"  GNSS: absent rail to canopy (design case).  Link: the one C2 path and the mesh node jammed together in episodes of "
          f"{T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min (ASSUMED, R-NAV-LE-2).")
    print(f"  station orbit: V {V_TAS:.2f} m/s TAS, bank {ORBIT_BANK_DEG:.0f} deg (sys) -> R {R_ORBIT_M:.0f} m, lap "
          f"{T_LAP_S:.0f} s, {LAPS_ON_STATION:.0f} laps, {D_STATION_M/1e3:.0f} km flown on station")

    _hdr("2. UNAIDED DEAD RECKONING (fcs section 6, integrated to the sortie's end)")
    print(f"  velocity error 1-sigma {SIGMA_V_DR:.2f} m/s: wind {fcs.GNSS_DR['parts'][0]:.2f}, TAS {fcs.GNSS_DR['parts'][1]:.2f}, "
          f"heading {fcs.GNSS_DR['parts'][2]:.2f} m/s (fcs; the parent's three ASSUMED sources at this TAS)")
    print(f"  {'after':>22s}{'1-sigma m':>12s}{'2-sigma km':>12s}")
    for t in T_DR_CASES:
        s = dr_sigma(t)
        print(f"  {t/S_PER_MIN:18.0f} min{s:12,.0f}{K_SIGMA*s/1e3:12.1f}")
    _wrap(f"Against the orbit radius of {R_ORBIT_M:.0f} m and the {ops.BAND_WIDTH_M/1e3:.0f} km stand-off band, the station-end "
          f"error of {DR_SIGMA_STATION_M/1e3:.1f} km (1-sigma) means the aircraft no longer knows which side of the band it is on: "
          f"the 2-sigma error is {K_SIGMA*DR_SIGMA_STATION_M/ops.BAND_WIDTH_M:.0f}x the band. Dead reckoning is the floor under "
          "the chain of section 3a, not a chain — and on this aircraft as fitted, the floor is all there is.")

    _hdr("3a. VISUAL-INERTIAL ODOMETRY WITH LOOP CLOSURE ON THE ORBIT — with a camera the aircraft does not carry")
    print(f"  layer 1 fits no camera (pd: the turret left; nothing replaced it). The chain below assumes the nadir navigation")
    print(f"  camera of the hardened fit (`hard`, ASSUMED class figures) at GSD <= {VIO_MIN_GSD_M:.0f} m (ASSUMED).")
    print(f"  drift {VIO_DRIFT_FRAC:.1%} of distance flown (ASSUMED), closure leaves {VIO_CLOSURE_FRAC:.0%} of a lap's drift (ASSUMED)")
    print(f"  one lap {2*math.pi*R_ORBIT_M:,.0f} m: open-loop drift {VIO_SIGMA_LAP_OPEN_M:.0f} m at the lap's end, "
          f"{VIO_SIGMA_LAP_CLOSED_M:.0f} m just after closure")
    print(f"  the anchor: climb ({T_CLIMB_S/S_PER_MIN:.0f} min, {V_TAS*T_CLIMB_S/1e3:.1f} km) {VIO_SIGMA_CLIMB_M:.0f} m (an upper bound: "
          f"the climb is a loiter over the field, which closes) + transit {ops.TRANSIT_M/1e3:.0f} km {VIO_SIGMA_TRANSIT_M:.0f} m")
    print(f"  -> steady state on station {VIO_SIGMA_STATION_M:.0f} m (1-sigma, worst point of a lap, RSS of anchor and lap)")
    _wrap("VIO needs texture and light: a nadir EO camera by day; at night an illuminated scene or a thermal core. Over snow "
          "and over featureless sand the feature density falls and the drift fraction rises; R-NAV-LE-4 measures it in both. "
          "The image-referenced chain of the 26E (fixes against a georeferenced basemap through the turret) does not exist "
          "here: no gimballed camera, no `isr`, and the payload's own geolocation is out of scope (D7).")

    _hdr("3c. GNSS UNDER JAMMING — J/S AT THE AIRCRAFT'S OWN ANTENNA, BARE AND CRPA (a platform item, as in sys)")
    print(f"  L1 {F_L1_HZ/1e6:.2f} MHz (sys), S_min {S_MIN_DBW:.1f} dBW (ICD-GPS-200), tracking holds to J/S {JS_TRACK_DB:.0f} dB "
          f"(ASSUMED), CRPA null {CRPA_NULL_DB:.0f} dB on {CRPA_ELEMENTS - 1} jammers at most (ASSUMED)")
    print(f"  every ground jammer within {LOS_TO_GROUND_JAMMER_M/1e3:.0f} km is in line of sight of the {pd.H_AGL_STATION:,.0f} m station "
          f"(sys radio horizon); the station is {STANDOFF_MIN_M/1e3:.0f}-{ops.STANDOFF_MAX_M/1e3:.0f} km behind the line")
    print(f"  J/S dB at the antenna" + "".join(f"{d:>10.0f} km" for d in JAMMER_RANGES_KM))
    for erp, row in JS_TABLE:
        print(f"  {erp:8.0f} W ERP      " + "".join(f"{v:13.1f}" for v in row))
    print(f"  {'jammer ERP W':>14s}{'stand-off to deny, bare km':>30s}{'with CRPA km':>16s}")
    for erp in JAMMER_ERP_W:
        print(f"  {erp:14.0f}{STANDOFF_BARE_M[erp]/1e3:30.1f}{STANDOFF_CRPA_M[erp]/1e3:16.1f}")
    _wrap("A bare antenna loses L1 to a 1 W jammer anywhere inside its horizon, and this aircraft's horizon includes the "
          f"line it stands {STANDOFF_MIN_M/1e3:.0f} km behind. The CRPA buys a factor of {10 ** (CRPA_NULL_DB / 20):.0f} in range "
          "against one jammer and nothing against the fourth; at the front the expectation is several. GNSS is therefore a "
          "bonus the EKF takes when it is validated (source set 2) and the aircraft must be navigated on something else "
          "(3a) or accept dead reckoning (2). Spoofing is not a power question: an authenticated signal (Galileo OSNMA) or "
          "a consistency check against the external chain is the defence, R-NAV-LE-6. The co-site of the CRPA with the "
          "payload's own masts is sys's co-site section; nothing about the payload's reception is computed here (D7).")

    _hdr("3d. THE HEADING REFERENCE")
    print(f"  magnetometer {SIGMA_HDG_MAG_DEG:.1f} deg (the parent fcs, ASSUMED; mfg's compass swing at cruise current): "
          f"{HDG_CROSSTRACK_PER_KM_M:.0f} m of cross-track per km on heading alone")
    _wrap("VIO yields heading from the inertial integration and removes the magnetometer from the loop on station; the "
          "magnetometer remains the reference in the climb and the fallback. On the aircraft as fitted it is the reference "
          "throughout — and the seven masts and the DOM around it are the compass swing's problem (mfg).")

    _hdr("6. THE LINK-DENIED POLICY — NO RTL (operator decision 2026-11-01)")
    _wrap("A return to the launch site under a link failsafe tells an observer where the launch team is. The aircraft "
          "continues its planned mission through any outage (the energy is the planned mission's, unchanged) and ends "
          "every sortie at a pre-planned rally point at a stand-off from the launch site. An energy-low event also "
          "resolves to the rally point. Nothing the aircraft does on its own leads it home. fcs section 7's lost-link "
          "return home is superseded by this policy; its bingo energy is kept as the comparison.")
    print(f"  the leg that costs is STATION to rally (the rally point's {RALLY_STANDOFF_M/1e3:.0f} km from the launch site is "
          f"what the policy protects, R-NAV-LE-7); the station's own stand-off behind the line is layer 1's")
    print(f"  transit at ops.V_BR {V_BR:.2f} m/s TAS, {P_TRANSIT_W:.0f} W at the pack (composed, trim); the booked glide-down "
          f"({T_DESC_S/S_PER_MIN:.1f} min at ops.V_GLIDE {V_GLIDE_TAS:.1f} m/s) covers {D_GLIDE_FREE_CALM_M/1e3:.1f} km in calm air and "
          f"{D_GLIDE_FREE_M/1e3:.1f} km into {W_TRANSIT_CASES[-1]:.0f} m/s before a watt is spent")
    print(f"  fcs's bingo home: {fcs26e.T_LOST_LINK_LOITER:.0f} s loiter + {fcs.D_HOME_M/1e3:.0f} km into {W_HOME_DESIGN:.0f} m/s at "
          f"cruise = {E_HOME_WH:.0f} Wh (fcs.energy_to_home_le)")
    print(f"  {'station-rally km':>18s}" + "".join(f"{'Wh at W ' + format(w, '.0f') + ' m/s':>18s}" for w in W_TRANSIT_CASES)
          + f"{'min of station vs bingo':>26s}")
    for d, row in RALLY_TABLE:
        dt_min = (E_HOME_WH - row[-1]["E"]) / P_STATION_W * S_PER_MIN
        print(f"  {d/1e3:18.0f}" + "".join(f"{r['E']:18.0f}" for r in row) + f"{dt_min:26.1f}")
    _wrap(f"At the design leg of {RALLY_RANGE_DESIGN_M/1e3:.0f} km into {W_TRANSIT_CASES[-1]:.0f} m/s the rally leg costs "
          f"{E_RALLY_WH:.0f} Wh ({T_RALLY_S/S_PER_MIN:.1f} min), {DT_STATION_RALLY_H*S_PER_MIN:+.1f} min of station against "
          f"fcs's bingo home: the first {D_GLIDE_FREE_M/1e3:.0f} km are paid for by the glide-down the books already carry. "
          "The reserve fcs holds for the return (R-FCS-LE) is the reserve the rally leg spends; a 26E-LE `ardu` would take "
          "E_RALLY_WH in place of the home leg in its low-battery threshold.")
    print()
    print(f"  the recovery zone: rec's footprint at ops's {V10_REC_M_S:.1f} m/s recovery limit {R_FOOT_M/1e3:.2f} km "
          f"(release {rec.H_DEPLOY_NOM:.0f} m AGL) plus the 2-sigma navigation error at release")
    print(f"  {'chain':58s}{'nav 1-sigma m':>14s}{'zone radius km':>16s}")
    for name, s, r in ZONE:
        print(f"  {name:58s}{s:14,.1f}{r/1e3:16.2f}")
    _wrap(f"The deployment is time-and-energy triggered at the rally loiter and needs neither a link nor a fix; a hard "
          f"ceiling of {T_DEPLOY_CEILING_S/S_PER_H:.2f} h after launch (sortie + rally transit + the design outage) "
          "releases the canopy where the aircraft believes it is (R-NAV-LE-5). On dead reckoning alone that is a "
          f"{ZONE_R_DR_SORTIE_M/1e3:.1f} km zone, {ZONE_R_DR_SORTIE_M/R_FOOT_M:.0f}x the canopy's own footprint: the "
          "chain is what makes the rally point a point, and this aircraft has none unless the camera is fitted (R-NAV-LE-8).")

    _hdr("7. THE BACKHAUL UNDER DENIAL (D7: the links are stated, not computed)")
    _wrap(f"The 26E-LE has no satellite path. Its one command and telemetry link is the direct-RF C2 at the fade-rule range "
          f"sys computes ({C2_RANGE_FADE_M/1e3:.0f} km); its loss is Continue (section 6). The mesh node (msh) is booked as "
          "mass, power, heat and a MAVLink stream; what it reaches is the encyclopedia's claim and nothing here depends "
          "on it. The payload's own product leaves the aircraft by the payload's own means, which are the integrator's.")

    _hdr("8. THE ARDUPILOT MAPPING (class A, verbatim from the 26E; no 26E-LE parameter file exists yet)")
    for name, val, fmt, src in ARDU_POLICY_ROWS:
        print(f"  {name:18s}{format(val, fmt):>10s}   {src}")
    _wrap("The recovery Lua script releases at the rally loiter, not over home; it compares the aircraft's position with the "
          "rally point's and, failing that, fires on T_DEPLOY_CEILING. Source set 1 is the Jetson's external navigation and "
          "GNSS is set 2, selected by the Jetson only when its fix agrees with set 1; set 3 is dead reckoning. On the 26E-LE "
          "set 1 has a sensor only with the fit's camera; without it the Jetson has nothing to publish and the FC runs on set "
          "3 from the first jammed second. There is no `fischer26ele_ardu`: these rows are a specification for one (R-MODES-LE).")

    _hdr("DELTA AGAINST THE 26E (the parent's values read live)")
    print(f"  {'quantity':52s}{'26E':>12s}{'26E-LE':>12s}  cause")
    for q, a, b, c in DELTA_ROWS:
        print(f"  {q:52s}{a:12.2f}{b:12.2f}  {c}")
    _wrap("The parent has no `nav` module at its frozen revision (3); the 26E's revision-8 module is the source of this "
          "port and its figures are not in this package.")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(abs(SIGMA_V_DR - fcs.GNSS_DR["sigma_v"]) < 1e-12, "DR rate is fcs's")
    ok(dr_sigma(0.0) == 0.0 and DR_SIGMA_STATION_M > DR_SIGMA_OUTAGE_M, "DR grows from zero")
    ok(abs(dr_sigma(S_PER_MIN) - fcs.DR_DRIFT_M_PER_MIN) < 1e-9, "one minute of DR equals fcs's per-minute figure")
    ok(abs(T_SORTIE_S - (T_CLIMB_S + ops.SORTIE_CALM["t_tr"] + ops.T_STATION_H * S_PER_H + ops.T_DESC_S)) < 1e-9, "the sortie is ops's calm case")
    ok(not any(name.lower().startswith(("camera", "nadir camera", "eo camera")) for name, *_r in pd.MASS_ITEMS) == (not NAV_CAMERA_IN_LAYER1),
       "layer 1 carries no camera row (the premise of 3a)")
    ok(VIO_SIGMA_LAP_CLOSED_M < VIO_SIGMA_LAP_OPEN_M, "closure reduces the error")
    ok(vio_sigma(0.0) == 0.0, "no distance, no drift")
    ok(VIO_SIGMA_STATION_M > VIO_SIGMA_LAP_OPEN_M, "the anchor adds to the lap's drift")
    for erp in JAMMER_ERP_W:
        ok(abs(js_db(erp, STANDOFF_BARE_M[erp]) - JS_TRACK_DB) < 1e-6, "stand-off inverts J/S (bare)")
        ok(abs(js_db(erp, STANDOFF_CRPA_M[erp]) - (JS_TRACK_DB + CRPA_NULL_DB)) < 1e-6, "stand-off inverts J/S (CRPA)")
        ok(STANDOFF_CRPA_M[erp] < STANDOFF_BARE_M[erp], "the CRPA shortens the denial range")
    ok(abs(STANDOFF_BARE_M[JAMMER_ERP_W[2]] / STANDOFF_BARE_M[JAMMER_ERP_W[0]] - 10.0) < 1e-6,
       "100x the power is 10x the range (inverse square)")
    ok(abs(fspl_db(1.0e3) - (20 * math.log10(1e3) + 20 * math.log10(F_L1_HZ) - 147.55)) < 0.02, "FSPL closed form at 1 km")
    ok(abs(fspl_db(1.0e3) - sys26e.fspl_db(1.0e3, F_L1_HZ)) < 1e-9, "FSPL reproduces sys's")
    ok(STANDOFF_BARE_M[JAMMER_ERP_W[0]] > STANDOFF_MIN_M, "a 1 W jammer on the line denies the bare antenna at the stand-off")
    ok(GNSS_H_SIGMA_M < VIO_SIGMA_STATION_M < DR_SIGMA_OUTAGE_M < DR_SIGMA_STATION_M, "the chains are ordered")
    ok(rally_transit(0.0)["E"] == 0.0 and rally_transit(1.0e3, V_BR)["E"] is None, "transit limits")
    ok(E_RALLY_WH >= 0.0 and T_RALLY_S >= 0.0, "rally energy non-negative")
    ok(all(row[0]["E"] <= row[-1]["E"] for _d, row in RALLY_TABLE), "a headwind never helps the transit")
    ok(abs(rally_transit(0.0, 0.0)["d_glide"] - ops.SORTIE_CALM["D_glide"]) < 1e-9, "the glide credit is ops's D_glide in calm air")
    ok(E_HOME_WH > 0.0, "fcs's bingo home is a positive energy")
    ok(ZONE_R_GNSS_M > R_FOOT_M and ZONE_R_DR_SORTIE_M > ZONE_R_VIO_M > ZONE_R_GNSS_M, "the zone grows with the error")
    ok(T_DEPLOY_CEILING_S > T_SORTIE_S, "the ceiling is after the planned sortie")
    ok(all(r[0] != "FS_LONG_ACTN" or r[1] == AP_FS_CONTINUE for r in ARDU_POLICY_ROWS), "no RTL on link loss")
    ok(any(r[0] == "RALLY_TOTAL" and r[1] >= 1 for r in ARDU_POLICY_ROWS), "a rally point is declared")
    rows = dict((r[0], r[1]) for r in ARDU_POLICY_ROWS)
    ok(rows["EK3_SRC1_POSXY"] == AP_EK3_SRC_EXTNAV and rows["EK3_SRC2_POSXY"] == AP_EK3_SRC_GPS, "external navigation is the default source; GNSS is second")
    ok(len(ARDU_POLICY_ROWS) == 19, "the class-A row set is complete (19 rows, as the 26E's)")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E-LE — LAYER 3 `nav`: NAVIGATION AND CONTROL UNDER DENIAL (port of the 26E's revision 8)")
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
