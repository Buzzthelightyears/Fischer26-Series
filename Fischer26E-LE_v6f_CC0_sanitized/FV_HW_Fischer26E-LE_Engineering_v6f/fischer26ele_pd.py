#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — PRELIMINARY DESIGN, FOUNDATION LAYER (the EW fit on the frozen LE frame)
=========================================================================================

Layer 1 of the Fischer 26E-LE package. It does NOT size an aircraft: the airframe is
the Fischer 26E's closed LE frame, imported from `fischer26e_pd.py` (revision 3,
frozen 2026-09-29) and never retyped here. What this file does is the thing the
encyclopedia says has not been done (fischer26e-build-26e-le §1, §7): it swaps the
payload — the cooled-MWIR turret and the Starlink terminal out, the AD9361 SDR core
and the seven-mast antenna cluster in — and RE-CLOSES mass, balance, energy and launch
for that fit at the stand-off station of 1,000 m AGL.

WHAT THIS IS
------------
The derivative-aircraft foundation (PDR level). It carries:
  * the frozen frame as `pd26e` — geometry, pack chemistry, drag build-up, motor,
    launcher rule, neutral point, stations: all read live from the 26E's layer 1;
  * the EW payload as a weight-and-power build-up, labelled ASSUMED where no
    specification exists (the SDR core's mass is stated nowhere in the published
    material) and CITED F.7A where the antenna-cluster page states a number;
  * the balance re-closure (R-LE-CG): removing 5.23 kg from the nose puts the CG aft
    of the gate, and the closure is solved — forward battery strings in the volume
    the turret vacates, ballast priced beside them — not asserted;
  * the mission at 1,000 m AGL: cruise point, climb, endurance per EMCON phase, the
    fleet rotation that follows, the launch case at the EW-fit mass, and the ceiling;
  * the DELTA AGAINST THE 26E, row by row, so the handover can list common and
    changed parts.

WHAT THIS IS NOT
----------------
Not a re-sizing. S_REF, the wing, the tail, the pod OML aft of the turret well, the
motor, the propeller, the pack module and the catapult are the 26E's and are frozen.
Not the EW payload's physics — `fischer26ele_ew.py` owns the antenna, J/S, pointing
and DF analysis and will replace the ASSUMED payload rows here with build-ups. Not a
substantiation: nothing has been weighed, flown or measured.

METHOD AND SOURCES
------------------
Every aerodynamic, propulsive and atmospheric function is the 26E's, called at the
26E-LE's mass, altitude and payload fit (`pd26e.drag_polar(..., gimbal=False,
starlink=False)`, `pd26e.cruise_point`, `pd26e.climb_energy_dT`,
`pd26e.shaft_power_available`, `pd26e.launch_case`, `pd26e.neutral_point`). Payload
figures: fischer26-antenna-cluster (F.7A, 2026-10-02), fischer26e-le (F.7LE,
2026-10-01), fischer26-build-26e-le (F.BLE). The cluster's power decomposition is
F.7A's own flagged note (50.29 / 67.43 / 156.00 W). Anything assumed is marked ASSUMED
in the output and listed at the end.

THE FINDINGS THIS FILE MAKES (R-LE-CG, R-LE-E, R-LE-PAGES)
----------------------------------------------------------
* R-LE-CG. The EW fit is nose-light. The 26E's pack station was solved to hold the
  balance gate plus a 2% design margin on ITS most-aft fit (a 1.2 kg salvage gimbal,
  masts off); the EW fit removes 5.23 kg from the nose and puts back ~1.1 kg, so it
  sits inside that design margin as the build page would have it built (section 6
  prints the margin it has, and selfcheck() asserts it is under gate + margin). The
  main pack cannot slide forward (the nose section is round and hangs below the
  pack's floor: `loft` shows 16 mm of travel). The closure adopted here is a FORWARD
  PACK MODULE of added parallel strings in the vacated turret well — mass that buys
  endurance — sized first to restore the design margin and then FILLED to the 26E's
  own launch mass, so that no load case the 26E qualified (catapult peak g, shoe,
  recovery) is exceeded by the derivative. Lead ballast is priced beside it and
  rejected; filling to the launcher's absolute ceiling is priced and not taken.
* R-LE-E. Endurance at 1,000 m AGL is a RESULT of that closure, published per EMCON
  phase and for the cold corner, with the fleet rotation recomputed. The F.7LE page's
  3.42 h / 2,500 Wh / 560 W and the F.3 addendum's 22 kg frame are pre-closure
  snapshots and are replaced.
* R-LE-PAGES. The numbers the F.7LE, F.7A and F.3 pages must change are listed in
  section 10, read from this file's own results.

DESIGN DECISIONS (26ELE-SPEC.md §3, operator 2026-10-03)
--------------------------------------------------------
D1 payload swap; D2 balance re-closed with energy, not lead; D3 station 1,000 m AGL;
D4 two energy fits published (common pack / filled); D5 the pod nose is re-used, not
re-lofted; D6 hotel load rebuilt by item and per EMCON phase.
"""
import math

import fischer26e_pd as pd26e   # the frozen LE frame — layer 0 of this package

# ─────────────────────────────────────────────────────────────── constants
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
isa = pd26e.isa

# ──────────────────────────────────────────────── 1. requirements of the EW role
# Everything CITED from the F.7LE / F.7A / F.BLE pages unless marked ASSUMED.
H_AGL_STATION = 1000.0      # m AGL — the stand-off tier (F.7LE §1, F.7A "1000 m AGL")
FIELD_ELEV_DESIGN = pd26e.FIELD_ELEV_DESIGN     # 500 m MSL, shared with the 26E
FIELD_ELEV_MAX = pd26e.FIELD_ELEV_MAX           # 1,500 m MSL, the mountain corner
STATION_ALT = FIELD_ELEV_DESIGN + H_AGL_STATION # 1,500 m MSL design station
STATION_ALT_MTN = FIELD_ELEV_MAX + H_AGL_STATION
RHO_ST, T_ST, MU_ST = isa(STATION_ALT)
SIGMA_ST = RHO_ST / RHO_SL
STANDOFF_MIN_KM, STANDOFF_MAX_KM = 3.0, 5.0     # km behind the FLOT (F.7LE §1)
TRANSIT_KM = 8.0            # km, GCS/launch site to station, one way — F.7LE §5's
#                             rotation ("2 x 8 km transit") — CITED, operational
THREE_UP = 3                # airframes held continuously on station (F.7LE §5)
N_AIRFRAMES_F7LE = 5        # the page's fleet answer, CITED, re-derived in section 9
T_RECHARGE_H = 1.0          # h, pack swap/recharge between sorties — F.7LE §5 (CITED)
T_ONSTATION_F7LE = 3.42     # h, the page's on-station figure (CITED, pre-closure)
E_USABLE_F7LE = 2500.0      # Wh, the page's pack (CITED, pre-closure)
P_AIRFRAME_F7LE = 560.0     # W, the page's airframe + servo draw (CITED, pre-closure)
T_AMB_MIN, T_AMB_MAX = pd26e.T_AMB_MIN, pd26e.T_AMB_MAX
DT_HOT = pd26e.DT_HOT
# the cold corner is the SAME rule as the 26E's (-40 C static at station altitude),
# evaluated at THIS station: a lower station means a smaller ISA offset
DT_COLD = (T_AMB_MIN + 273.15) - isa(STATION_ALT)[1]
DT_COLD_GROUND = pd26e.DT_COLD_GROUND
RESERVE_FRAC = pd26e.RESERVE_FRAC
DOD_USABLE = pd26e.DOD_USABLE

# The direct-RF link the airframe must close WITHOUT a satellite path — the
# acceptance criterion that separates the 26E-LE from the 26E (F.BLE §4). CITED from
# the ledger key named; `sys` recomputes the budget.
LINK_RANGE_KM = 50.0        # km
LINK_TX_RF_W = 0.5          # W, 500 mW conducted (F.7LE §4)
LINK_MARGIN_DB_LEDGER = 5.97   # dB, FISCHER26E_LINK_BUDGET_50KM (CITED)

# ─────────────────────────────────────── 2. the payload swap, defined not asserted
# OUT (the 26E's spec-card set): read from the frozen frame, not retyped.
M_TURRET_OUT = pd26e.GIMBAL_MASS                                   # 3.974 kg, x 0.22
M_STARLINK_OUT = (pd26e.STARLINK_MASS + pd26e.STARLINK_MOUNT_MASS
                  + pd26e.STARLINK_DCDC_MASS)                      # 1.260 kg, x 0.39
M_SWAP_OUT = M_TURRET_OUT + M_STARLINK_OUT                         # 5.234 kg (F.BLE)
X_TURRET_OUT, X_STARLINK_OUT = pd26e.X_GIMBAL, pd26e.X_STARLINK
# IN: the cluster. The frame already carries two mast gimbals and a dome (the 26E's
# own relay / counter-interceptor suite) at the 26E's masses and stations; they stay
# where the 26E's layout put them. F.7A's cluster roll-up is CARRIED BESIDE them so the
# disagreement is visible and `ew` can adjudicate it:
M_MAST_GIMBAL = pd26e.MAST_GIMBAL_MASS          # 0.60 kg each, the frame's figure (ASSUMED there)
M_DOME = pd26e.DOME_MAST_MASS                   # 0.30 kg, the frame's figure
M_MAST_GIMBAL_F7A = 0.550                       # kg each — CITED F.7A "total per gimbal 550 g"
M_DOME_F7A = 0.120                              # kg — CITED F.7A "120 g (element + SDR + base)"
M_CLUSTER_F7A = pd26e.MAST_GIMBAL_N * M_MAST_GIMBAL_F7A + M_DOME_F7A   # 1.22 kg (F.7A)
M_CLUSTER_FRAME = pd26e.MAST_GIMBAL_N * M_MAST_GIMBAL + M_DOME         # 1.50 kg (26E)
# The SDR CORE in the pod. F.7A puts an SDR front-end in every mast (the 100 g LRU);
# F.BLE §2 mounts a Zynq-7020 core "with heat-sinking ... connect to the Jetson". No
# page states its mass. Built up here from class figures and marked ASSUMED, row by
# row, so `ew` and `install` can replace each line:
SDR_CORE_ITEMS = [
    # (item, kg, note)
    ("Zynq-7020 SoM + carrier (baseband, hop state, C2 modem)", 0.120,
     "ASSUMED class: industrial SoM 60 g + carrier 60 g"),
    ("direct-RF C2 link chain (AD9361 + 0.5 W PA + filters)", 0.090,
     "ASSUMED class: AD9361 module 45 g + PA/filter 45 g"),
    ("cluster power conditioning (12S -> 28/12/5 V, 250 W peak)", 0.280,
     "ASSUMED class: 250 W isolated converters at ~1 kW/kg + fusing"),
    ("heatsink and ram-air duct for the core", 0.150,
     "ASSUMED: sized by `install` at the +50 C ground case"),
    ("enclosure, EMI gasketing, mounting tray", 0.210,
     "ASSUMED: a 2 mm aluminium box 180x120x60 mm with lid and tray"),
]
M_SDR_CORE = sum(m for _n, m, _s in SDR_CORE_ITEMS)        # 0.85 kg
X_SDR_CORE = 0.20           # m, in the former turret bay, as far forward as the nose
#                             section allows a 180 mm box — ASSUMED; `loft` places it
Z_SDR_CORE = -0.10
# The turret well, closed: a faired belly panel over the 262 mm aperture plus its
# frame — a DELTA PART `lam` lays and `mfg` tools.
M_WELL_CLOSURE = 0.25       # kg — ASSUMED: 0.10 m^2 of 2+2/3 mm sandwich at ~1.9 kg/m^2
#                             plus a bonded frame and fasteners
X_WELL_CLOSURE, Z_WELL_CLOSURE = pd26e.X_GIMBAL, -0.16
# Coax and CAN to the pylons and the DOM, and the PA feed: the harness DELTA against
# the 26E's loom, which already carries the mast suite's receive/relay runs.
M_HARNESS_DELTA = 0.45      # kg — ASSUMED: 6 x LMR-200-class coax runs (2 x 1.9 m to
#                             the pylons at ~45 g/m) + CAN-FD + 10 A PA feed; `sys` builds it
X_HARNESS_DELTA = 0.5 * (X_SDR_CORE + pd26e.X_MAST_GIMBAL)
# Cold heaters on the cluster (F.7A): 2 x 5 W gimbal + 2 W DOM below -20 C. Their
# MASS is inside the gimbal figure; their POWER enters the cold-corner hotel below.
P_CLUSTER_HEATERS_W = 2 * 5.0 + 2.0          # 12 W — CITED F.7A

# ─────────────────────────────────── 3. the hotel load, by item and by EMCON phase
# The 26E's hotel list is read from the frame and the camera/satellite items are
# REMOVED by name; the EW items are ADDED. Nothing is retyped.
_HOTEL_REMOVE = ("Starlink", "cryocooler", "gimbal electronics", "gimbal stabilisation")
HOTEL_BASE_ITEMS = [(n, w, s) for n, w, s in pd26e.HOTEL_ITEMS
                    if not any(k in n for k in _HOTEL_REMOVE)]
HOTEL_BASE_W = sum(w for _n, w, _s in HOTEL_BASE_ITEMS)       # 62.21 W
HOTEL_REMOVED_W = pd26e.HOTEL_W - HOTEL_BASE_W                 # 70.0 W leaves with the payload
# EW additions. The per-mast receive chains are ALREADY in the frame's "mast-gimbal RF
# suite, receive/relay steady" line (30 W, kept above). What is added is the core and
# the transmit duty.
P_CORE_W = 12.0             # W — ASSUMED: Zynq-7020 ~4 W + C2 link chain ~3 W +
#                             converter idle ~5 W; `sys` builds it up
# F.7A's own decomposition of the cluster (its flagged note), per EMCON mode:
P_MAST_ELEC_W = 10.0 / 0.35          # 28.57 W electrical per mast at 10 W RF, 35 % wall-to-RF
P_GIMBAL_SERVO_W = 8.0               # W per gimbal, steering (F.7A)
EMCON = {
    # mode: (masts transmitting, duty, servo W, note)
    "EMCON-0 SILENT":  (0, 0.00, 0.0,                  "all masts receive-only; 0 W radiated"),
    "EMCON-1 MINIMAL": (1, 0.05, P_GIMBAL_SERVO_W,     "one gimbal, 1 W peak, < 5 % duty"),
    "EMCON-2 NORMAL":  (4, 0.30, 2 * P_GIMBAL_SERVO_W, "both gimbals, masts A+B, 10 W peak, 30 % duty; mast C receive-only"),
    "EMCON-2 ALL-SIX": (6, 0.30, 2 * P_GIMBAL_SERVO_W, "both gimbals, all six masts (fuses broken)"),
    "EMCON-3 SURGE":   (7, 0.70, 2 * P_GIMBAL_SERVO_W, "all seven incl. DOM, 70 % duty, 60 s max"),
}
EMCON1_RF_W = 1.0           # W RF peak in EMCON-1 (F.7A)


def cluster_power(mode):
    """Cluster electrical draw in an EMCON mode, W — F.7A's decomposition."""
    n, duty, servo, _note = EMCON[mode]
    p_mast = (EMCON1_RF_W / 0.35) if mode == "EMCON-1 MINIMAL" else P_MAST_ELEC_W
    return n * p_mast * duty + servo


P_CLUSTER_EMCON2_W = cluster_power("EMCON-2 NORMAL")      # 50.29 W (F.7A decomposed)
P_CLUSTER_EMCON3_W = cluster_power("EMCON-3 SURGE")       # 156.00 W
P_CLUSTER_F7A_TABLE_W = 74.0        # W, the page's tabulated EMCON-2 figure (does not close)
P_CLUSTER_F7A_PEAK_TABLE_W = 207.0  # W, the page's tabulated EMCON-3 figure (does not close)
EMCON_DESIGN = "EMCON-2 NORMAL"     # the station is energy-budgeted for continuous EMCON-2


def hotel_w(mode=EMCON_DESIGN, cold=False):
    """Hotel load at the pack, W: base avionics + core + cluster in `mode`
    (+ cluster heaters at the cold corner)."""
    return (HOTEL_BASE_W + P_CORE_W + cluster_power(mode)
            + (P_CLUSTER_HEATERS_W if cold else 0.0))


HOTEL_W = hotel_w()                         # 124.5 W, the design station hotel
HOTEL_SILENT_W = hotel_w("EMCON-0 SILENT")  # 74.2 W
HOTEL_SURGE_W = hotel_w("EMCON-3 SURGE")    # 230.2 W, 60 s
HOTEL_COLD_W = hotel_w(cold=True)
# Gated radiation (F.7LE §5): radiating only with a contact in the beam. The page's
# 34.29 Wh/h is the four-mast EMCON-2 TX term alone; recomputed here from the same
# decomposition so the figure moves if the decomposition does.
P_TX_EMCON2_W = EMCON["EMCON-2 NORMAL"][0] * P_MAST_ELEC_W * EMCON["EMCON-2 NORMAL"][1]   # 34.29 W
GATED_DUTY_DESIGN = 0.152   # fraction of the sortie radiating at 60 engagements/h — CITED F.7LE §5


def hotel_gated_w(radiating_fraction=GATED_DUTY_DESIGN):
    """Hotel at EMCON-2 with the transmit term gated to a radiating fraction."""
    return HOTEL_W - P_TX_EMCON2_W * (1.0 - radiating_fraction)


# ──────────────────────────────────────────── 4. the drag polar of the EW fit
def drag_polar(V, rho, mu):
    """The 26E's build-up with the turret and the Starlink fairing removed and the
    mast gimbals and dome kept: the closed well is flush, so no excrescence is added
    for it (the panel is faired into the OML — R-LE-PANEL on `loft`)."""
    return pd26e.drag_polar(V, rho, mu, gimbal=False, masts=True, starlink=False)


def drag_polar_26e(V, rho, mu):
    return pd26e.drag_polar(V, rho, mu)


def power_required_level(m, V, rho, mu, hotel=None):
    """Electrical power at the pack to hold level flight at (m, V, rho) on the
    EW-fit polar, with the 26E's cruise drive chain."""
    hotel = HOTEL_W if hotel is None else hotel
    CD0, k, _e, _p = drag_polar(V, rho, mu)
    q = 0.5 * rho * V * V
    CL = m * G0 / (q * pd26e.S_REF)
    CD = CD0 + k * CL * CL
    D = q * pd26e.S_REF * CD
    P_shaft = D * V / pd26e.ETA_PROP_CRUISE
    return pd26e.electric_power_for(P_shaft, V, pd26e.ETA_PROP_CRUISE) + hotel, CL, CD, D


def cruise_point(m, rho, mu, hotel=None):
    """Best-endurance speed at (m, rho): minimum electrical power over V, bounded
    below by 1.3 Vs — the 26E's own construction on the EW-fit polar."""
    hotel = HOTEL_W if hotel is None else hotel
    V_s = pd26e.stall_speed(m, rho)
    V_lo = pd26e.CRUISE_VS_MARGIN * V_s
    best = None
    V = V_lo
    while V < 3.0 * V_s:
        P, CL, CD, D = power_required_level(m, V, rho, mu, hotel=hotel)
        if best is None or P < best[1]:
            best = (V, P, CL, CL / CD)
        V += 0.05
    return best


def climb_energy(m, h0, h1, dT=0.0, hotel=None):
    """The 26E's climb integration on the EW-fit polar: (Wh, s, RoC at the top)."""
    hotel = HOTEL_W if hotel is None else hotel
    E, t, h = 0.0, 0.0, h0
    roc_top = None
    while h < h1 - 1e-9:
        rho, _T, mu = isa(h, dT)
        V = pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(m, rho)
        CD0, k, _e, _p = drag_polar(V, rho, mu)
        q = 0.5 * rho * V * V
        CL = m * G0 / (q * pd26e.S_REF)
        D = q * pd26e.S_REF * (CD0 + k * CL * CL)
        P_sh_lvl = D * V / pd26e.ETA_PROP_CLIMB
        P_sh_avail = pd26e.shaft_power_available(V, rho, m)
        roc_avail = (P_sh_avail - P_sh_lvl) * pd26e.ETA_PROP_CLIMB / (m * G0)
        roc = min(pd26e.CLIMB_ROC_TARGET, roc_avail)
        if roc <= 0.05:
            return float("inf"), float("inf"), roc
        P_el = pd26e.electric_power_for(P_sh_lvl + m * G0 * roc / pd26e.ETA_PROP_CLIMB,
                                        V, pd26e.ETA_PROP_CLIMB) + hotel
        dt = pd26e.CLIMB_STEP_M / roc
        E += P_el * dt / 3600
        t += dt
        h += pd26e.CLIMB_STEP_M
        roc_top = roc
    return E, t, roc_top


# ───────────────────────────── 5. the weight statement, parametric in the closure
# Stations: the frame's. Datum pod nose, x aft, z up from the pod centreline.
X_NOSE_MODULE = 0.24        # m, centroid of a forward pack module in the former turret
#                             bay (the bay is round and hangs below the floor there:
#                             loft's section at x 0.20 is a 0.144 x 0.131 m ellipse
#                             centred 0.117 m below the datum) — ASSUMED; `loft` packs it
Z_NOSE_MODULE = -0.14
X_BALLAST = pd26e.X_BALLAST  # the nose, if lead is ever fitted (priced, not adopted)
NOSE_MODULE_FRAC = pd26e.PACK_CELL_FRAC   # the same module build as the main pack
NOSE_P_MAX_VOLUME = 8       # strings the vacated well holds in one layer — ASSUMED from
#                             the well's 0.26 m aperture and 0.20 m depth (8 cols x 12
#                             rows of 21.7 mm cells); `loft` confirms or corrects
CELL = pd26e.BASELINE_CELL
PACK_S = pd26e.PACK_S
P_MAIN = pd26e.PACK["P"]    # 18 strings, the common module
SM_GATE = pd26e.SM_GATE
SM_GATE_HI = pd26e.SM_GATE_HI
SM_DESIGN_MARGIN = pd26e.SM_DESIGN_MARGIN


def nose_module(dP):
    """A forward pack module of dP parallel strings of the frame's cell, built at
    the main module's cell fraction: (kg, Wh usable, Wh nominal, cells)."""
    n = PACK_S * dP
    m_cells = n * CELL["mass"]
    return dict(P=dP, n=n, m=m_cells / NOSE_MODULE_FRAC, E_nom=n * CELL["Wh"],
                E_usable=n * CELL["Wh"] * DOD_USABLE)


def _frame_rows(masts=True, dome=True):
    """The frozen frame's rows that the EW fit keeps, read live from the 26E's
    statement by name. The turret and Starlink rows are dropped; the recovery and
    pack-mounting rows are re-scaled below."""
    keep = []
    for name, m, x, z, basis in pd26e.MASS_ITEMS:
        if name.startswith("gimbal (") or name.startswith("Starlink"):
            continue
        if name.startswith("mast gimbals") and not masts:
            continue
        if name.startswith("dorsal dome") and not dome:
            continue
        if name.startswith("recovery system") or name.startswith("pack mounting"):
            continue        # re-scaled to the EW-fit mass below
        keep.append((name, m, x, z, "26E " + basis))
    return keep


def mass_items(dP=None, m_ballast=None, masts=True, dome=True, core=True,
               m_rec=None):
    """The EW-fit weight statement (name, kg, x, z, basis), parametric in the
    closure levers (nose strings dP, ballast) and in the fit (masts, dome, core).
    The recovery row scales with the fit's own mass at the 26E's fraction and is
    solved as a fixed point; the pack-mounting row scales with ALL the pack mass."""
    dP = DP_NOSE if dP is None else dP
    m_ballast = M_BALLAST if m_ballast is None else m_ballast
    rows = _frame_rows(masts, dome)
    nm = nose_module(dP)
    m_pack_total = pd26e.PACK_MASS + nm["m"]
    rows.append(("pack mounting + crash retention", pd26e.STRUCT_PACK_FRAC * m_pack_total,
                 pd26e.X_PACK_C, pd26e.Z_PACK - 0.03, "26E CITED install, scaled to the pack"))
    if dP > 0:
        rows.append(("forward pack module (balance strings)", nm["m"], X_NOSE_MODULE,
                     Z_NOSE_MODULE, f"R-LE-CG: {dP} x 12S strings in the former turret well"))
    if core:
        rows.append(("EW SDR core + power conditioning", M_SDR_CORE, X_SDR_CORE, Z_SDR_CORE,
                     "ASSUMED build-up, section 2; `ew`/`install` replace"))
    rows.append(("turret-well closure panel", M_WELL_CLOSURE, X_WELL_CLOSURE, Z_WELL_CLOSURE,
                 "ASSUMED; delta part, `lam`"))
    rows.append(("cluster coax + CAN + PA feed (harness delta)", M_HARNESS_DELTA,
                 X_HARNESS_DELTA, 0.0, "ASSUMED; `sys` builds it"))
    if m_ballast > 0:
        rows.append(("nose ballast", m_ballast, X_BALLAST, -0.05, "priced alternative"))
    # recovery: the 26E's fraction of the mass it lowers, fixed point in m
    base = sum(r[1] for r in rows)
    if m_rec is None:
        m_rec = pd26e.REC_FRAC * base / (1.0 - pd26e.REC_FRAC)
    rows.append(("recovery system (canopy, bag, airbag)", m_rec, pd26e.X_REC_ROW,
                 pd26e.REC_SPLIT[0] * 0.10 + pd26e.REC_SPLIT[1] * pd26e.Z_REC_BAG,
                 "26E CITED rec fraction at the EW-fit mass; stations loft"))
    return rows


def statement(rows):
    m = sum(r[1] for r in rows)
    x = sum(r[1] * r[2] for r in rows) / m
    z = sum(r[1] * r[3] for r in rows) / m
    return m, x, z


cg_frac = pd26e.cg_frac
X_NP = pd26e.neutral_point()[0]     # the frame's handbook neutral point (same pod, same tail)

FITS = (
    ("full EW set: core, 2 mast gimbals, DOM", dict()),
    ("masts removed (workshop swap), DOM on", dict(masts=False)),
    ("DOM removed, masts on", dict(dome=False)),
    ("masts and DOM removed (transit fit)", dict(masts=False, dome=False)),
    ("bare frame: core, masts and DOM all removed", dict(masts=False, dome=False, core=False)),
)


def cg_cases(dP=None, m_ballast=None):
    out = []
    for name, kw in FITS:
        m, x, z = statement(mass_items(dP=dP, m_ballast=m_ballast, **kw))
        out.append((name, m, x, cg_frac(x), z))
    return out


def cg_envelope(dP=None, m_ballast=None):
    cs = cg_cases(dP, m_ballast)
    return min(c[3] for c in cs), max(c[3] for c in cs), cs


def static_margin_aft(dP=None, m_ballast=None):
    return X_NP - cg_envelope(dP, m_ballast)[1]


def static_margin_fwd(dP=None, m_ballast=None):
    return X_NP - cg_envelope(dP, m_ballast)[0]


def mtow_of(dP=None, m_ballast=None):
    return statement(mass_items(dP=dP, m_ballast=m_ballast))[0]


# ──────────────────────────────── 6. the balance closure, solved (R-LE-CG)
# The launcher's ceiling: the mass at which the hot-and-high corner launch reaches
# the peak-g gate on the frozen catapult. a_g is linear in m on a fixed stroke.
def launcher_mass_ceiling():
    lc = pd26e.launch_case(m=pd26e.MTOW, h=FIELD_ELEV_MAX, dT=DT_HOT)
    return pd26e.MTOW * pd26e.CAT_A_MEAN_MAX_G / lc["a_g"]


M_LAUNCH_CEILING = launcher_mass_ceiling()      # kg, ~62.8


def strings_to_close(sm=SM_GATE + SM_DESIGN_MARGIN, p_max=40):
    """Least number of forward strings that puts the worst-fit aft margin at or
    above `sm` with no ballast; None if p_max does not reach it."""
    for dP in range(0, p_max + 1):
        if static_margin_aft(dP, 0.0) >= sm:
            return dP
    return None


def ballast_to_close(dP=0, sm=SM_GATE + SM_DESIGN_MARGIN, hi=12.0, n=100):
    """Nose ballast that puts the worst-fit aft margin on `sm` at dP strings."""
    if static_margin_aft(dP, 0.0) >= sm:
        return 0.0
    lo = 0.0
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if static_margin_aft(dP, mid) < sm:
            lo = mid
        else:
            hi = mid
    return hi


SM_UNCLOSED = static_margin_aft(0, 0.0)          # the build page's aircraft, as it stands
DP_CLOSE_GATE = strings_to_close(sm=SM_GATE)     # strings to the bare gate
DP_CLOSE = strings_to_close()                    # strings to gate + design margin
M_BALLAST_ALT = ballast_to_close(0)              # lead instead of strings, kg
# The balance closure: forward strings, bounded by the well's volume and the
# launcher's ceiling; if either bound bites, the remainder is ballast and the file
# says so loudly in the report and in selfcheck().
DP_BAL = DP_CLOSE if DP_CLOSE is not None else NOSE_P_MAX_VOLUME
DP_BAL = min(DP_BAL, NOSE_P_MAX_VOLUME)
while DP_BAL > 0 and mtow_of(DP_BAL, 0.0) > M_LAUNCH_CEILING:
    DP_BAL -= 1
M_BALLAST = ballast_to_close(DP_BAL)             # 0.0 if the strings close it
CLOSED_BY_STRINGS_ALONE = M_BALLAST == 0.0
# D2/D4 — THE ADOPTED FIT is MASS-MATCHED to the 26E: after the balance strings, the
# well is filled with further strings up to the 26E's own launch mass (not the
# launcher's absolute ceiling), so every load case the 26E qualified — catapult peak
# g, the shoe, the recovery system — bounds the derivative's, and the energy the
# nose has to carry anyway is bought as cells.
DP_NOSE = DP_BAL
while DP_NOSE < NOSE_P_MAX_VOLUME and mtow_of(DP_NOSE + 1, M_BALLAST) <= pd26e.MTOW:
    DP_NOSE += 1
# D4: the FILLED fit — strings to the launcher ceiling or the well, whichever first
DP_FILL = DP_NOSE
while DP_FILL < NOSE_P_MAX_VOLUME and mtow_of(DP_FILL + 1, M_BALLAST) <= M_LAUNCH_CEILING:
    DP_FILL += 1

# ─────────────────────────────────────────── 7. the FROZEN EW-fit aircraft
MASS_ITEMS = mass_items()
MTOW, X_CG, Z_CG = statement(MASS_ITEMS)
CG_FWD, CG_AFT, CG_CASES = cg_envelope()
SM_AFT = X_NP - CG_AFT
SM_FWD = X_NP - CG_FWD
NOSE_MODULE = nose_module(DP_NOSE)
P_TOTAL = P_MAIN + DP_NOSE                           # parallel strings, all told
PACK = dict(S=PACK_S, P=P_TOTAL, P_main=P_MAIN, P_nose=DP_NOSE,
            n=pd26e.PACK["n"] + NOSE_MODULE["n"],
            E_nom=pd26e.E_NOMINAL_WH + NOSE_MODULE["E_nom"],
            E_usable=pd26e.E_USABLE_WH + NOSE_MODULE["E_usable"],
            m_pack=pd26e.PACK_MASS + NOSE_MODULE["m"],
            I_cont=P_TOTAL * CELL["I_cont"],
            R_pack=PACK_S * CELL["R_dc"] / P_TOTAL)
E_USABLE_WH = PACK["E_usable"]
E_NOMINAL_WH = PACK["E_nom"]
PACK_MASS = PACK["m_pack"]
M_EMPTY_NO_PACK = MTOW - PACK_MASS
MTOW_26E = pd26e.MTOW
M_PAYLOAD_EW = (M_SDR_CORE + M_CLUSTER_FRAME + M_HARNESS_DELTA)   # what does the EW job
# the FILLED alternative
MASS_ITEMS_FILL = mass_items(dP=DP_FILL)
MTOW_FILL = statement(MASS_ITEMS_FILL)[0]
E_USABLE_FILL_WH = pd26e.E_USABLE_WH + nose_module(DP_FILL)["E_usable"]
# the COMMON-PACK alternative (no strings, ballast if it needs it)
MASS_ITEMS_COMMON = mass_items(dP=0, m_ballast=M_BALLAST_ALT)
MTOW_COMMON = statement(MASS_ITEMS_COMMON)[0]
# the BALANCE-ONLY alternative (the least strings that restore the design margin)
MASS_ITEMS_BAL = mass_items(dP=DP_BAL, m_ballast=M_BALLAST)
MTOW_BAL = statement(MASS_ITEMS_BAL)[0]
E_USABLE_BAL_WH = pd26e.E_USABLE_WH + nose_module(DP_BAL)["E_usable"]

MASS_BASIS = {}
for _n, _m, _x, _z, _b in MASS_ITEMS:
    if _b.startswith("ASSUMED") or _b.startswith("priced"):
        MASS_BASIS[_n] = "layer-1 estimate (this file)"
    elif "layer-1 estimate" in _b:
        MASS_BASIS[_n] = "26E layer-1 estimate"
    elif _b.startswith("R-LE-CG"):
        MASS_BASIS[_n] = "computed, cell-by-cell (cell ASSUMED)"
    else:
        MASS_BASIS[_n] = "26E build-up (cited)"


# ─────────────────────────────────────────── 8. performance of the EW fit
stall_speed = pd26e.stall_speed


def mission(m=None, h_field=FIELD_ELEV_DESIGN, h_agl=H_AGL_STATION, dT=0.0,
            hotel=None, E_usable=None):
    """Climb + station + glide-down with the reserve held: on-station hours and the
    cruise point at (m, field, AGL, dT, hotel). The 26E's bookkeeping."""
    m = MTOW if m is None else m
    hotel = HOTEL_W if hotel is None else hotel
    E_usable = E_USABLE_WH if E_usable is None else E_usable
    rho, _T, mu = isa(h_field + h_agl, dT)
    E_climb, t_climb, roc = climb_energy(m, h_field, h_field + h_agl, dT, hotel=hotel)
    if not math.isfinite(E_climb):
        return dict(t=0.0, V=float("nan"), P=float("nan"), CL=float("nan"),
                    LD=float("nan"), E_climb=E_climb, t_climb=t_climb, roc=roc,
                    E_desc=float("nan"), E_station=0.0)
    V, P, CL, LD = cruise_point(m, rho, mu, hotel=hotel)
    t_desc = h_agl / pd26e.DESCENT_RATE / 3600
    E_desc = hotel * t_desc
    E_station = E_usable / (1 + RESERVE_FRAC) - E_climb - E_desc
    return dict(t=E_station / P, V=V, P=P, CL=CL, LD=LD, E_climb=E_climb,
                t_climb=t_climb, roc=roc, E_desc=E_desc, E_station=E_station,
                V_s=stall_speed(m, rho), rho=rho)


MISSION = mission()
T_ONSTATION = MISSION["t"]
V_CRUISE_DESIGN = MISSION["V"]                  # m/s TAS at the station — DERIVED
V_CRUISE_EAS = V_CRUISE_DESIGN * math.sqrt(MISSION["rho"] / RHO_SL)
P_CRUISE_W = MISSION["P"]
CL_CRUISE = MISSION["CL"]
LD_CRUISE = MISSION["LD"]
MISSION_SILENT = mission(hotel=HOTEL_SILENT_W)
MISSION_GATED = mission(hotel=hotel_gated_w())
MISSION_COLD = mission(dT=DT_COLD, hotel=HOTEL_COLD_W)
MISSION_HOT = mission(h_field=FIELD_ELEV_MAX, dT=DT_HOT)
MISSION_MTN = mission(h_field=FIELD_ELEV_MAX)
MISSION_26E_ALT = mission(h_agl=pd26e.H_AGL_DESIGN)      # the frame's own 3,200 m AGL
MISSION_FILL = mission(m=MTOW_FILL, E_usable=E_USABLE_FILL_WH)
MISSION_COMMON = mission(m=MTOW_COMMON, E_usable=pd26e.E_USABLE_WH)
MISSION_BAL = mission(m=MTOW_BAL, E_usable=E_USABLE_BAL_WH)
# the 26E, on ITS polar at ITS hotel, flown down to this station: what the frame
# alone would do here, so the EW fit's gain is attributable
MISSION_26E_HERE = pd26e.endurance_at(FIELD_ELEV_DESIGN, h_agl=H_AGL_STATION)


def surge_cost_wh(t_surge_s=60.0):
    """Energy of one EMCON-3 surge above the design station load."""
    return (HOTEL_SURGE_W - HOTEL_W) * t_surge_s / 3600


def fleet_rotation(t_station=None, v_transit=None):
    """Airframes needed to hold THREE_UP continuously on station (F.7LE §5's
    construction): cycle = station + climb + 2 transits + recharge."""
    t_station = T_ONSTATION if t_station is None else t_station
    v_transit = V_CRUISE_DESIGN if v_transit is None else v_transit
    t_climb_h = MISSION["t_climb"] / 3600
    t_transit_h = 2 * TRANSIT_KM * 1000 / v_transit / 3600
    t_turn = t_climb_h + t_transit_h + T_RECHARGE_H
    cycle = t_station + t_turn
    need = THREE_UP * cycle / t_station
    return dict(t_turn=t_turn, cycle=cycle, need=need, n=math.ceil(need - 1e-9))


FLEET = fleet_rotation()
SERVICE_CEILING = pd26e.service_ceiling(m=MTOW)
SERVICE_CEILING_26E = pd26e.service_ceiling()
LAUNCH_SL = pd26e.launch_case(m=MTOW, h=0.0)
LAUNCH_FIELD = pd26e.launch_case(m=MTOW, h=FIELD_ELEV_DESIGN)
LAUNCH_CORNER = pd26e.launch_case(m=MTOW, h=FIELD_ELEV_MAX, dT=DT_HOT)
LAUNCH_CORNER_26E = pd26e.launch_case(m=pd26e.MTOW, h=FIELD_ELEV_MAX, dT=DT_HOT)
CAT_CLIMB_GATE = pd26e.CAT_CLIMB_GATE


def peak_rail_g(lc):
    """Peak rail load factor on `ops`'s stroke: peak/mean on (a/g + sin theta)."""
    return pd26e.CAT_PEAK_TO_MEAN * (lc["a_g"] + math.sin(math.radians(pd26e.CAT_RAIL_ELEV_DEG)))


# ═══════════════════════════════════════════════════════════════ reports
W = 96


def _hr(ch="="):
    print(ch * W)


def requirements_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 1: THE EW FIT ON THE FROZEN LE FRAME (F.7LE)")
    _hr()
    print()
    print("1. REQUIREMENTS OF THE EW ROLE (F.7LE, F.7A, F.BLE; the frame's own from fischer26e_pd)")
    print(f"  frame              Fischer 26E rev 3, FROZEN and IMPORTED: MTOW {pd26e.MTOW:.2f} kg, "
          f"S {pd26e.S_REF:.2f} m^2, b {pd26e.B_SPAN:.2f} m, {pd26e.AIRFOIL},")
    print(f"                     pod {pd26e.L_POD:.2f} m, 12S{P_MAIN}P ({pd26e.E_USABLE_WH:,.0f} Wh usable), "
          f"motor {pd26e.MOTOR_POWER_FACTOR:.2f}x U11, {pd26e.PROP_D_IN:.0f} in pusher")
    print(f"  station            {H_AGL_STATION:,.0f} m AGL over the {FIELD_ELEV_DESIGN:,.0f} m field = "
          f"{STATION_ALT:,.0f} m MSL, sigma {SIGMA_ST:.3f}; {STANDOFF_MIN_KM:.0f}-{STANDOFF_MAX_KM:.0f} km behind the FLOT")
    print(f"  the 26E's station  {pd26e.H_AGL_DESIGN:,.0f} m AGL ({pd26e.CRUISE_ALT:,.0f} m MSL) — kept as a cross-check")
    print(f"  climate            {T_AMB_MIN:+.0f} to {T_AMB_MAX:+.0f} C; cold corner -40 C static at THIS station: "
          f"ISA{DT_COLD:+.2f} K (the 26E's is ISA{pd26e.DT_COLD:+.2f} K)")
    print(f"  backhaul           Starlink-INDEPENDENT: direct-RF link {LINK_RANGE_KM:.0f} km at "
          f"{LINK_TX_RF_W*1000:.0f} mW, ledger margin {LINK_MARGIN_DB_LEDGER:.2f} dB — the acceptance test")
    print(f"  payload            AD9361 SDR core + 2 mast gimbals x 3 masts + 1 dorsal DOM = 7 masts; "
          f"no camera, no Starlink")
    print(f"  endurance          NOT a requirement — a RESULT of the balance closure (section 6)")
    print(f"  fleet              hold {THREE_UP} airframes on station continuously (F.7LE: {N_AIRFRAMES_F7LE} airframes)")
    print(f"  launch             the 26E's catapult, unchanged; peak {pd26e.CAT_G_MAX:.1f} g on the "
          f"{pd26e.CAT_STROKE:.2f} m stroke; mass ceiling {M_LAUNCH_CEILING:.2f} kg at the hot-and-high corner")
    print(f"  balance            aft static margin >= {SM_GATE:.0%} MAC on every fit, + {SM_DESIGN_MARGIN:.0%} design margin")


def payload_report():
    print()
    _hr()
    print("2. THE PAYLOAD SWAP — what leaves the nose, what arrives, and where")
    _hr()
    print(f"  {'OUT':<52}{'kg':>8}{'x m':>8}")
    print(f"  {'cooled-MWIR N6 turret (26E GIMBAL_MASS)':<52}{M_TURRET_OUT:8.3f}{X_TURRET_OUT:8.3f}")
    print(f"  {'Starlink Mini + mount + DC/DC':<52}{M_STARLINK_OUT:8.3f}{X_STARLINK_OUT:8.3f}")
    print(f"  {'total removed (F.BLE: 5.234 kg)':<52}{M_SWAP_OUT:8.3f}")
    print(f"\n  KEPT at the frame's stations: {pd26e.MAST_GIMBAL_N} mast gimbals at x {pd26e.X_MAST_GIMBAL:.3f} m, "
          f"y +/-{pd26e.Y_MAST_GIMBAL:.3f} m ({pd26e.Y_MAST_GIMBAL/(pd26e.B_SPAN/2):.0%} semi-span),")
    print(f"  {M_MAST_GIMBAL:.2f} kg each; DOM at x {pd26e.X_DOME:.3f} m, {M_DOME:.2f} kg. F.7A's roll-up is "
          f"{M_MAST_GIMBAL_F7A*1000:.0f} g per gimbal + {M_DOME_F7A*1000:.0f} g DOM = {M_CLUSTER_F7A:.2f} kg;")
    print(f"  the frame carries {M_CLUSTER_FRAME:.2f} kg ({M_CLUSTER_FRAME/M_CLUSTER_F7A-1:+.0%}). "
          f"The heavier figure is flown; `ew` adjudicates from a build-up.")
    print(f"\n  IN — the SDR core, built up (no page states its mass):")
    for n, m, s in SDR_CORE_ITEMS:
        print(f"    {n:<60}{m:6.3f} kg   {s}")
    print(f"    {'SDR CORE TOTAL':<60}{M_SDR_CORE:6.3f} kg   at x {X_SDR_CORE:.2f} m (former turret bay)")
    print(f"    {'turret-well closure panel (delta part)':<60}{M_WELL_CLOSURE:6.3f} kg   at x {X_WELL_CLOSURE:.2f} m")
    print(f"    {'cluster coax + CAN + PA feed (harness delta)':<60}{M_HARNESS_DELTA:6.3f} kg   at x {X_HARNESS_DELTA:.2f} m")
    print(f"  Net payload swap before any closure: {-M_SWAP_OUT + M_SDR_CORE + M_WELL_CLOSURE + M_HARNESS_DELTA:+.3f} kg, "
          f"all of it taken from the nose.")


def hotel_report():
    print()
    _hr()
    print("3. THE HOTEL LOAD — the 26E's list with the camera and the satellite removed, the EW added")
    _hr()
    print(f"  {'kept from the 26E (fischer26e_pd.HOTEL_ITEMS)':<64}{'W':>7}")
    for n, w, s in HOTEL_BASE_ITEMS:
        print(f"    {n:<62}{w:7.2f}   {s}")
    print(f"    {'base, kept':<62}{HOTEL_BASE_W:7.2f}")
    print(f"    {'removed with the turret and the Starlink':<62}{-HOTEL_REMOVED_W:7.2f}")
    print(f"    {'EW SDR core + C2 link chain + converter idle (ASSUMED)':<62}{P_CORE_W:7.2f}")
    print(f"\n  the cluster, per EMCON mode (F.7A's own decomposition: {P_MAST_ELEC_W:.2f} W electrical per "
          f"mast at 10 W RF / 35%)")
    print(f"  {'mode':<18}{'masts TX':>9}{'duty':>7}{'servo W':>9}{'cluster W':>11}{'hotel W':>9}   note")
    for mode, (n, duty, servo, note) in EMCON.items():
        print(f"  {mode:<18}{n:9d}{duty:7.2f}{servo:9.1f}{cluster_power(mode):11.2f}"
              f"{hotel_w(mode):9.1f}   {note}")
    print(f"\n  F.7A tabulates {P_CLUSTER_F7A_TABLE_W:.0f} W (EMCON-2) and {P_CLUSTER_F7A_PEAK_TABLE_W:.0f} W (EMCON-3) "
          f"and flags that neither closes against its own")
    print(f"  constants ({P_CLUSTER_EMCON2_W:.2f} / {P_CLUSTER_EMCON3_W:.2f} W). The decomposed figures are flown here.")
    print(f"  DESIGN STATION HOTEL ({EMCON_DESIGN}): {HOTEL_W:.1f} W   silent {HOTEL_SILENT_W:.1f} W   "
          f"surge {HOTEL_SURGE_W:.1f} W (60 s)   cold corner +{P_CLUSTER_HEATERS_W:.0f} W heaters")
    print(f"  the 26E's station hotel was {pd26e.HOTEL_W:.1f} W; the EW fit at EMCON-2 is {HOTEL_W-pd26e.HOTEL_W:+.1f} W against it,")
    print(f"  silent {HOTEL_SILENT_W-pd26e.HOTEL_W:+.1f} W. Gated radiation at {GATED_DUTY_DESIGN:.1%} of the sortie: "
          f"{hotel_gated_w():.1f} W ({P_TX_EMCON2_W:.2f} W is the EMCON-2 TX term, F.7LE's 34.29 Wh/h).")


def drag_report():
    print()
    _hr()
    print(f"4. THE DRAG POLAR OF THE EW FIT (V {V_CRUISE_DESIGN:.2f} m/s TAS at {STATION_ALT:,.0f} m)")
    _hr()
    cd0, k, e, parts = drag_polar(V_CRUISE_DESIGN, RHO_ST, MU_ST)
    cd0e, ke, ee, partse = drag_polar_26e(V_CRUISE_DESIGN, RHO_ST, MU_ST)
    print(f"  {'component':<34}{'26E fit':>10}{'EW fit':>10}")
    for n in sorted(set(parts) | set(partse), key=lambda n: -partse.get(n, 0.0)):
        print(f"  {n:<34}{partse.get(n, 0.0):10.5f}{parts.get(n, 0.0):10.5f}")
    print(f"  {'CD0':<34}{cd0e:10.5f}{cd0:10.5f}   ({cd0/cd0e-1:+.1%}); e {e:.3f}, k {k:.4f}")
    ldm = 0.5 * math.sqrt(1 / (k * cd0)); ldme = 0.5 * math.sqrt(1 / (ke * cd0e))
    print(f"  {'L/D max':<34}{ldme:10.2f}{ldm:10.2f}   ({ldm/ldme-1:+.1%})")
    print(f"  The turret and the Starlink fairing leave; the closed well is flush (R-LE-PANEL: `loft` fairs it")
    print(f"  into the OML, or this polar must be re-issued with an excrescence).")


def wb_report():
    print()
    _hr()
    print("5. WEIGHT AND BALANCE — the EW fit as ADOPTED (datum pod nose, x aft, z up)")
    _hr()
    print(f"  {'item':<46}{'kg':>8}{'x m':>8}{'z m':>8}   basis")
    for n, m, x, z, b in MASS_ITEMS:
        print(f"  {n:<46}{m:8.3f}{x:8.3f}{z:8.3f}   {b}")
    print(f"  {'MTOW, full EW set':<46}{MTOW:8.3f}{X_CG:8.3f}{Z_CG:8.3f}   CG {cg_frac(X_CG):.2%} MAC")
    print(f"  {'the 26E, full set':<46}{MTOW_26E:8.3f}   ({MTOW-MTOW_26E:+.3f} kg)")
    print(f"  {'launcher ceiling (6 g at the corner)':<46}{M_LAUNCH_CEILING:8.3f}   ({MTOW-M_LAUNCH_CEILING:+.3f} kg)")
    print(f"  {'pack, all strings 12S' + str(P_TOTAL) + 'P':<46}{PACK_MASS:8.3f}   "
          f"{E_USABLE_WH:,.0f} Wh usable ({PACK_MASS/MTOW:.1%} of MTOW)")
    print(f"  {'empty less pack':<46}{M_EMPTY_NO_PACK:8.3f}")
    print(f"  {'EW payload (core + cluster + coax)':<46}{M_PAYLOAD_EW:8.3f}")
    print(f"\n  CG ENVELOPE — what is fitted (an electric aircraft's CG moves with what is bolted on):")
    print(f"  {'fit':<48}{'kg':>8}{'CG m':>8}{'% MAC':>8}{'SM aft':>8}")
    for name, m, x, f, z in CG_CASES:
        print(f"  {name:<48}{m:8.3f}{x:8.3f}{f:8.2%}{X_NP-f:8.2%}")
    print(f"  neutral point (frame, handbook) {X_NP:.2%} MAC; aft margin {SM_AFT:.2%} (gate {SM_GATE:.0%} + "
          f"{SM_DESIGN_MARGIN:.0%} design), forward {SM_FWD:.2%} (limit {SM_GATE_HI:.0%})")
    print(f"  the 26E's full-set CG was {pd26e.cg_envelope()[1]:.2%} MAC with {pd26e.static_margin_aft():.2%} aft margin.")


def closure_report():
    print()
    _hr()
    print("6. R-LE-CG — THE BALANCE CLOSURE, SOLVED (why there is a forward pack module)")
    _hr()
    m0, x0, _z = statement(mass_items(dP=0, m_ballast=0.0))
    print(f"  THE AIRCRAFT THE BUILD PAGE WOULD HAVE BUILT: turret and Starlink out, core in, nothing else.")
    print(f"    MTOW {m0:.3f} kg, CG {cg_frac(x0):.2%} MAC, aft static margin {SM_UNCLOSED:+.2%} on the "
          f"{X_NP:.2%} neutral point")
    verdict = ("STATICALLY UNSTABLE" if SM_UNCLOSED < 0 else
               ("BELOW THE GATE" if SM_UNCLOSED < SM_GATE else
                ("inside the design margin" if SM_UNCLOSED < SM_GATE + SM_DESIGN_MARGIN
                 else "clears gate and design margin")))
    print(f"    -> {verdict} (gate {SM_GATE:.0%}, design margin to {SM_GATE+SM_DESIGN_MARGIN:.0%}). "
          f"{M_SWAP_OUT:.2f} kg left the nose at x ~{(M_TURRET_OUT*X_TURRET_OUT+M_STARLINK_OUT*X_STARLINK_OUT)/M_SWAP_OUT:.2f} m,")
    print(f"    ~{M_SDR_CORE+M_WELL_CLOSURE:.2f} kg came back, and the CG followed the difference aft. The 26E's pack station")
    print(f"    was solved to hold {SM_GATE+SM_DESIGN_MARGIN:.0%} on ITS most-aft fit; the EW fit spends "
          f"{SM_GATE+SM_DESIGN_MARGIN-SM_UNCLOSED:.2%} of that.")
    print(f"  WHY THE MAIN PACK CANNOT SLIDE FORWARD: the nose section is round and hangs below the floor")
    print(f"    (loft: at x 0.20 m a 0.144 x 0.131 m section centred 0.117 m below the datum; the full "
          f"{pd26e.D_POD_EQ:.3f} m")
    print(f"    section starts at x 0.37 m). The 12S{P_MAIN}P module is {pd26e.volume_closure()['L2']:.3f} m long; "
          f"it is already at loft's")
    print(f"    forward feasibility limit (X_PACK_FEAS_MIN {pd26e.X_PACK_MIN:.3f} m against X_PACK_C {pd26e.X_PACK_C:.3f} m).")
    print(f"  THE LEVERS, PRICED:")
    print(f"    {'strings forward to the bare gate (' + format(SM_GATE, '.0%') + ')':<54}"
          f"{(str(DP_CLOSE_GATE) + ' x 12S') if DP_CLOSE_GATE is not None else 'unreachable':>14}")
    print(f"    {'strings forward to gate + design margin':<54}"
          f"{(str(DP_CLOSE) + ' x 12S') if DP_CLOSE is not None else 'unreachable':>14}"
          f"   = {nose_module(DP_CLOSE or 0)['m']:.3f} kg, {nose_module(DP_CLOSE or 0)['E_usable']:,.0f} Wh usable")
    print(f"    {'lead at the nose (x ' + format(X_BALLAST, '.2f') + ' m) instead':<54}{M_BALLAST_ALT:14.3f} kg"
          f"   dead mass, {M_BALLAST_ALT/m0:.1%} of MTOW")
    print(f"    {'the well holds (ASSUMED, loft confirms)':<54}{str(NOSE_P_MAX_VOLUME) + ' x 12S':>14}")
    print(f"    {'the launcher ceiling allows':<54}{M_LAUNCH_CEILING:14.3f} kg")
    print(f"  BALANCE: {DP_BAL} forward string(s) restore the design margin "
          f"({nose_module(DP_BAL)['m']:.3f} kg) with {M_BALLAST:.3f} kg of ballast.")
    print(f"  ADOPTED (mass-matched to the 26E): {DP_NOSE} forward strings "
          f"({NOSE_MODULE['m']:.3f} kg, {NOSE_MODULE['E_usable']:,.0f} Wh usable) and {M_BALLAST:.3f} kg of ballast —")
    print(f"    the well filled to the 26E's own launch mass, so the catapult peak g, the shoe and the recovery")
    print(f"    loads the 26E qualified bound this aircraft's. MTOW {MTOW:.3f} kg against the 26E's "
          f"{MTOW_26E:.3f} ({MTOW-MTOW_26E:+.3f} kg)")
    print(f"    and the launcher ceiling {M_LAUNCH_CEILING:.3f} ({MTOW-M_LAUNCH_CEILING:+.3f} kg); aft margin {SM_AFT:+.2%} "
          f"against {SM_GATE+SM_DESIGN_MARGIN:.0%}.")
    if CLOSED_BY_STRINGS_ALONE:
        print(f"    Every gram added for balance is a cell: the EW fit carries "
              f"{E_USABLE_WH/pd26e.E_USABLE_WH-1:+.1%} more usable energy than the 26E")
        print(f"    BECAUSE it had to carry something in the nose, and lead would have bought nothing.")
    else:
        print(f"    THE WELL AND THE CEILING DO NOT HOLD ENOUGH CELLS: {M_BALLAST:.3f} kg of lead remains. "
              f"R-LE-CG-2: re-loft the nose")
        print(f"    (D5 broken) or move the avionics forward; priced in `loft`/`mass`.")
    print(f"  THE REJECTED ALTERNATIVE: re-lofting the nose to a full section so the main module slides "
          f"forward would")
    print(f"    need a new nose mould, break D5 and the 26E's OML commonality, and buy no energy; the "
          f"{nose_module(DP_NOSE)['m']:.2f} kg of cells")
    print(f"    cost {nose_module(DP_NOSE)['m']/MTOW:.1%} of MTOW and are repaid in station time (section 8).")
    print(f"  D4 — THE ENERGY FITS, all on the same frame, well and catapult:")
    print(f"    {'COMMON PACK   12S' + str(P_MAIN) + 'P + ' + format(M_BALLAST_ALT, '.2f') + ' kg lead':<56}"
          f"MTOW {MTOW_COMMON:7.3f} kg   {pd26e.E_USABLE_WH:7,.0f} Wh   {MISSION_COMMON['t']:.2f} h on station")
    print(f"    {'BALANCE ONLY  12S' + str(P_MAIN + DP_BAL) + 'P (' + str(DP_BAL) + ' forward)':<56}"
          f"MTOW {MTOW_BAL:7.3f} kg   {E_USABLE_BAL_WH:7,.0f} Wh   {MISSION_BAL['t']:.2f} h")
    print(f"    {'ADOPTED       12S' + str(P_TOTAL) + 'P (' + str(DP_NOSE) + ' forward, to the 26E mass)':<56}"
          f"MTOW {MTOW:7.3f} kg   {E_USABLE_WH:7,.0f} Wh   {T_ONSTATION:.2f} h")
    print(f"    {'FILLED        12S' + str(P_MAIN + DP_FILL) + 'P (' + str(DP_FILL) + ' forward, to the ceiling)':<56}"
          f"MTOW {MTOW_FILL:7.3f} kg   {E_USABLE_FILL_WH:7,.0f} Wh   {MISSION_FILL['t']:.2f} h")
    print(f"    The last {MTOW_FILL-MTOW:.2f} kg to the ceiling buy {MISSION_FILL['t']-T_ONSTATION:+.2f} h and spend the "
          f"catapult margin the 26E kept ({peak_rail_g(LAUNCH_CORNER_26E):.2f} -> {pd26e.CAT_G_MAX:.2f} g); not taken.")


def performance_report():
    print()
    _hr()
    print(f"7. PERFORMANCE AT THE STATION — {H_AGL_STATION:,.0f} m AGL, {STATION_ALT:,.0f} m MSL, ISA, clear air")
    _hr()
    ms = MISSION
    print(f"  stall at the station         {ms['V_s']:6.2f} m/s TAS   cruise floor 1.3 Vs {pd26e.CRUISE_VS_MARGIN*ms['V_s']:.2f} m/s")
    print(f"  cruise (min power)           {V_CRUISE_DESIGN:6.2f} m/s TAS = {V_CRUISE_EAS:.2f} m/s EAS, "
          f"CL {CL_CRUISE:.3f}, L/D {LD_CRUISE:.2f}")
    print(f"  electrical power at the pack {P_CRUISE_W:6.0f} W, of which hotel {HOTEL_W:.1f} W "
          f"({HOTEL_W/P_CRUISE_W:.0%})")
    print(f"  climb {FIELD_ELEV_DESIGN:,.0f} -> {STATION_ALT:,.0f} m   {ms['E_climb']:6.0f} Wh in {ms['t_climb']/60:.1f} min, "
          f"RoC at the top {ms['roc']:.2f} m/s")
    print(f"  glide-down                   {ms['E_desc']:6.0f} Wh (hotel only)")
    print(f"  usable after the {RESERVE_FRAC:.0%} reserve {E_USABLE_WH/(1+RESERVE_FRAC):6.0f} Wh -> station energy {ms['E_station']:.0f} Wh")
    print(f"  ON STATION                   {T_ONSTATION:6.2f} h  ({T_ONSTATION*60:.0f} min) at {EMCON_DESIGN}")
    print()
    print(f"  {'case':<58}{'hotel W':>8}{'P W':>7}{'V m/s':>7}{'h':>7}")
    rows = (("design: EMCON-2 continuous, ISA, design field", HOTEL_W, MISSION),
            ("EMCON-0 silent (listening only)", HOTEL_SILENT_W, MISSION_SILENT),
            (f"EMCON-2 gated to {GATED_DUTY_DESIGN:.1%} radiating (60 engagements/h)", hotel_gated_w(), MISSION_GATED),
            ("cold corner: -40 C at station, cluster heaters on (see note)", HOTEL_COLD_W, MISSION_COLD),
            (f"hot and high: {FIELD_ELEV_MAX:,.0f} m field, ISA+{DT_HOT:.0f}", HOTEL_W, MISSION_HOT),
            (f"mountain: {FIELD_ELEV_MAX:,.0f} m field, ISA", HOTEL_W, MISSION_MTN),
            (f"the frame's own station, {pd26e.H_AGL_DESIGN:,.0f} m AGL, EW fit", HOTEL_W, MISSION_26E_ALT))
    for name, h, m in rows:
        print(f"  {name:<58}{h:8.1f}{m['P']:7.0f}{m['V']:7.2f}{m['t']:7.2f}")
    t26, v26, p26, _r, _e = MISSION_26E_HERE
    print(f"  {'the 26E itself flown down to this station (its polar, its hotel)':<58}{pd26e.HOTEL_W:8.1f}{p26:7.0f}{v26:7.2f}{t26:7.2f}")
    print(f"  {'the 26E at its own 3,200 m AGL (fischer26e_pd)':<58}{pd26e.HOTEL_W:8.1f}{pd26e.P_CRUISE_W:7.0f}"
          f"{pd26e.V_CRUISE_DESIGN:7.2f}{pd26e.T_ONSTATION_AVAIL:7.2f}")
    print(f"  NOTE the cold corner: denser air cuts the propulsive power by more than the {P_CLUSTER_HEATERS_W:.0f} W of heaters")
    print(f"  add. What the cold really costs — pack heater energy and cell capacity at -40 C — is `env`'s, as on the 26E;")
    print(f"  the figure above is an upper bound, not a prediction.")
    print(f"\n  one EMCON-3 surge of 60 s costs {surge_cost_wh():.2f} Wh above the design load "
          f"({surge_cost_wh()/E_USABLE_WH:.3%} of the pack): {int(ms['E_station']*0.05/surge_cost_wh())} of them")
    print(f"  fit in 5% of the station energy. The EW fit is not energy-limited by engagements; it is "
          f"limited by the")
    print(f"  pack it carries for the loiter (F.3's conclusion holds at the closed mass).")
    print(f"\n  service ceiling (0.5 m/s)    {SERVICE_CEILING:,.0f} m at {MTOW:.2f} kg  "
          f"(26E: {SERVICE_CEILING_26E:,.0f} m at {MTOW_26E:.2f} kg); the station is {SERVICE_CEILING-STATION_ALT:,.0f} m below it")
    ld, rng, vg, clg = pd26e.glide(m=MTOW, h_agl=H_AGL_STATION)
    print(f"  dead-stick glide from station {rng/1000:.1f} km at L/D {ld:.1f} (frame polar, prop folded) — "
          f"from {STANDOFF_MAX_KM:.0f} km behind the FLOT it stays behind it")


def launch_report():
    print()
    _hr()
    print("8. LAUNCH ON THE 26E'S CATAPULT — at the EW-fit mass")
    _hr()
    print(f"  {'case':<40}{'kg':>8}{'Vs':>7}{'exit':>7}{'KE J':>8}{'mean g':>8}{'peak g':>8}{'grad':>7}")
    for name, lc, m in ((f"sea level, ISA", LAUNCH_SL, MTOW),
                        (f"design field {FIELD_ELEV_DESIGN:,.0f} m, ISA", LAUNCH_FIELD, MTOW),
                        (f"corner {FIELD_ELEV_MAX:,.0f} m, ISA+{DT_HOT:.0f}", LAUNCH_CORNER, MTOW),
                        (f"the 26E at the same corner", LAUNCH_CORNER_26E, MTOW_26E)):
        print(f"  {name:<40}{m:8.2f}{lc['V_s']:7.2f}{lc['V_exit']:7.2f}{lc['KE']:8.0f}{lc['a_g']:8.2f}"
              f"{peak_rail_g(lc):8.2f}{lc['grad']:7.3f}")
    ok_g = peak_rail_g(LAUNCH_CORNER) <= pd26e.CAT_G_MAX + 1e-9
    ok_grad = LAUNCH_CORNER["grad"] >= CAT_CLIMB_GATE
    print(f"  peak rail g at the corner {peak_rail_g(LAUNCH_CORNER):.2f} against {pd26e.CAT_G_MAX:.1f}: "
          f"{'CLOSES' if ok_g else 'DOES NOT CLOSE'}; climb gradient at release {LAUNCH_CORNER['grad']:.3f} "
          f"against {CAT_CLIMB_GATE:.2f}: {'MET' if ok_grad else 'NOT MET'}")
    print(f"  The same rail, the same reservoir, the same shoe: the EW fit launches {LAUNCH_CORNER['KE']-LAUNCH_CORNER_26E['KE']:+.0f} J "
          f"against the 26E at the corner.")


def fleet_report():
    print()
    _hr()
    print("9. THE SCREEN — airframes to hold three on station (F.7LE §5's construction, at the closed mass)")
    _hr()
    f = FLEET
    print(f"  on station {T_ONSTATION:.2f} h; turnaround {f['t_turn']:.2f} h = climb {MISSION['t_climb']/3600:.2f} + "
          f"2 x {TRANSIT_KM:.0f} km at {V_CRUISE_DESIGN*3.6:.0f} km/h {2*TRANSIT_KM*1000/V_CRUISE_DESIGN/3600:.2f} + recharge {T_RECHARGE_H:.2f}")
    print(f"  cycle {f['cycle']:.2f} h; {THREE_UP} x cycle / station = {f['need']:.2f} -> {f['n']} airframes "
          f"(F.7LE said {N_AIRFRAMES_F7LE} on {T_ONSTATION_F7LE:.2f} h)")
    fs = fleet_rotation(MISSION_SILENT["t"])
    fc = fleet_rotation(MISSION_COLD["t"])
    print(f"  silent sortie {MISSION_SILENT['t']:.2f} h -> {fs['n']} airframes; cold corner {MISSION_COLD['t']:.2f} h -> {fc['n']} airframes")
    print(f"  Hold-until-relief (F.7LE): an aircraft at the {RESERVE_FRAC:.0%} reserve holds station until relieved; the")
    print(f"  reserve is {E_USABLE_WH*RESERVE_FRAC/(1+RESERVE_FRAC):.0f} Wh = {E_USABLE_WH*RESERVE_FRAC/(1+RESERVE_FRAC)/P_CRUISE_W*60:.0f} min at the station load.")


def delta_report():
    print()
    _hr()
    print("10. DELTA AGAINST THE 26E — and the numbers the F.7LE / F.7A / F.3 pages must change")
    _hr()
    print(f"  {'quantity':<44}{'26E (frozen)':>16}{'26E-LE':>16}   cause")
    rows = [
        ("MTOW, kg", pd26e.MTOW, MTOW, "payload swap + forward strings, mass-matched"),
        ("pack, Wh usable", pd26e.E_USABLE_WH, E_USABLE_WH, f"12S{P_MAIN}P + {DP_NOSE} forward strings"),
        ("station hotel, W", pd26e.HOTEL_W, HOTEL_W, "camera/sat out, EW in (EMCON-2)"),
        ("station altitude, m MSL", pd26e.CRUISE_ALT, STATION_ALT, "stand-off tier"),
        ("cruise TAS, m/s", pd26e.V_CRUISE_DESIGN, V_CRUISE_DESIGN, "density, mass, polar"),
        ("cruise EAS, m/s", pd26e.V_CRUISE_EAS, V_CRUISE_EAS, "layer 2's V_C"),
        ("power at the pack, W", pd26e.P_CRUISE_W, P_CRUISE_W, ""),
        ("L/D at cruise", pd26e.LD_CRUISE, LD_CRUISE, "turret and fairing gone"),
        ("on station, h", pd26e.T_ONSTATION_AVAIL, T_ONSTATION, ""),
        ("aft static margin, full set", pd26e.static_margin_aft(), SM_AFT, "R-LE-CG closure"),
        ("CG aft limit, % MAC", pd26e.cg_envelope()[1], CG_AFT, ""),
        ("CG forward limit, % MAC", pd26e.cg_envelope()[0], CG_FWD, ""),
        ("launch KE at the corner, J", LAUNCH_CORNER_26E["KE"], LAUNCH_CORNER["KE"], ""),
        ("peak rail g at the corner", peak_rail_g(LAUNCH_CORNER_26E), peak_rail_g(LAUNCH_CORNER), ""),
        ("service ceiling, m", SERVICE_CEILING_26E, SERVICE_CEILING, ""),
    ]
    for n, a, b, c in rows:
        fa = f"{a:16.2%}" if "margin" in n or "% MAC" in n else f"{a:16.2f}"
        fb = f"{b:16.2%}" if "margin" in n or "% MAC" in n else f"{b:16.2f}"
        print(f"  {n:<44}{fa}{fb}   {c}")
    print()
    print("  WHAT THE PAGES MUST CHANGE (R-LE-PAGES):")
    print(f"  F.7LE §2 '~2,500 Wh'              -> {E_USABLE_WH:,.0f} Wh usable (12S{P_TOTAL}P, {PACK_MASS:.2f} kg)")
    print(f"  F.7LE §5 '560 W airframe + servo' -> {P_CRUISE_W:,.0f} W at the pack at the station (hotel {HOTEL_W:.0f} W)")
    print(f"  F.7LE §5 '3.42 h on station'      -> {T_ONSTATION:.2f} h ({EMCON_DESIGN}, ISA, clear air); "
          f"silent {MISSION_SILENT['t']:.2f} h; cold {MISSION_COLD['t']:.2f} h")
    print(f"  F.7LE §5 'five airframes'         -> {FLEET['n']} (cycle {FLEET['cycle']:.2f} h on {T_ONSTATION:.2f} h)")
    print(f"  F.7LE §5 '~109 Wh climb'          -> {MISSION['E_climb']:.0f} Wh to {H_AGL_STATION:,.0f} m AGL at {MTOW:.1f} kg")
    print(f"  F.7A 'cluster 74 W / 207 W'       -> {P_CLUSTER_EMCON2_W:.2f} W / {P_CLUSTER_EMCON3_W:.2f} W (its own decomposition, flown)")
    print(f"  F.7A '3.5 m wingspan, 1.3 m hardpoint, 2.6 m baseline' -> {pd26e.B_SPAN:.2f} m span, "
          f"{pd26e.Y_MAST_GIMBAL:.2f} m hardpoint, {2*pd26e.Y_MAST_GIMBAL:.2f} m baseline")
    print(f"  F.3 addendum '22 kg LE frame'     -> {MTOW:.2f} kg (the 26E's closed frame + the EW fit)")
    print(f"  F.BLE 'mass, CG, endurance not closed' -> closed here: {MTOW:.2f} kg, CG {CG_FWD:.1%}-{CG_AFT:.1%} MAC, "
          f"{T_ONSTATION:.2f} h; {DP_BAL} forward string(s) restore the design margin, {DP_NOSE} are fitted")


# ─────────────────────────────────────────────────────── self-check
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_pd selfcheck: {msg}")

    # 1. the frame is the frame: nothing retyped
    ok(abs(sum(m for _n, m, _x, _z, _b in pd26e.MASS_ITEMS) - pd26e.MTOW) < 1e-9,
       "the frozen 26E statement does not sum to its own MTOW")
    ok(abs(M_SWAP_OUT - 5.234) < 0.001, f"the swap removes {M_SWAP_OUT:.3f} kg, F.BLE says 5.234")
    # 2. statement arithmetic: the full-set rows sum to MTOW; every row has a basis
    ok(abs(sum(r[1] for r in MASS_ITEMS) - MTOW) < 1e-9, "MASS_ITEMS does not sum to MTOW")
    for r in MASS_ITEMS:
        ok(r[0] in MASS_BASIS, f"row '{r[0]}' has no basis")
        ok(r[1] > 0.0, f"row '{r[0]}' is not positive")
    # the kept frame rows are the 26E's, mass and station, to machine precision
    frame = {r[0]: r for r in pd26e.MASS_ITEMS}
    for name, m, x, z, b in MASS_ITEMS:
        if b.startswith("26E ") and name in frame and not (
                name.startswith("recovery") or name.startswith("pack mounting")):
            ok(abs(m - frame[name][1]) < 1e-12 and abs(x - frame[name][2]) < 1e-12,
               f"kept row '{name}' does not match the frozen frame")
    # the recovery row is the fixed point of the 26E's fraction
    m_rec = [r[1] for r in MASS_ITEMS if r[0].startswith("recovery")][0]
    ok(abs(m_rec - pd26e.REC_FRAC * MTOW) < 1e-9, "recovery row is not REC_FRAC x MTOW")
    # 3. the unclosed aircraft fails and the closed one clears — the whole point
    ok(SM_UNCLOSED < SM_GATE + SM_DESIGN_MARGIN,
       "the unclosed EW fit clears gate and design margin, so R-LE-CG has no basis")
    ok(MTOW <= pd26e.MTOW + 1e-9, "the adopted fit is heavier than the 26E: its load cases no longer bound this one")
    ok(DP_NOSE >= DP_BAL, "the adopted strings are fewer than balance needs")
    ok(SM_AFT >= SM_GATE - 1e-12, f"aft margin {SM_AFT:.2%} below the {SM_GATE:.0%} gate")
    ok(SM_AFT >= SM_GATE + SM_DESIGN_MARGIN - 1e-12 or not CLOSED_BY_STRINGS_ALONE,
       "strings adopted but the design margin is not met")
    ok(SM_FWD <= SM_GATE_HI, f"forward margin {SM_FWD:.2%} above {SM_GATE_HI:.0%}: too stiff")
    ok(MTOW <= M_LAUNCH_CEILING + 1e-9, "MTOW exceeds the launcher's corner ceiling")
    ok(peak_rail_g(LAUNCH_CORNER) <= pd26e.CAT_G_MAX + 1e-9, "peak rail g exceeds the gate")
    ok(DP_NOSE <= NOSE_P_MAX_VOLUME, "more strings than the well holds")
    # monotonicity of the levers
    ok(static_margin_aft(1, 0.0) > static_margin_aft(0, 0.0), "a forward string does not help")
    ok(static_margin_aft(0, 1.0) > static_margin_aft(0, 0.0), "nose ballast does not help")
    ok(M_BALLAST_ALT > 0.0, "ballast prices at zero, yet strings were needed")
    ok(DP_FILL >= DP_NOSE and MTOW_FILL <= M_LAUNCH_CEILING + 1e-9, "the filled fit is mis-sized")
    # 4. energy bookkeeping
    ok(abs(E_USABLE_WH - (pd26e.E_USABLE_WH + NOSE_MODULE["E_usable"])) < 1e-9, "energy does not add")
    ok(abs(PACK_MASS - (pd26e.PACK_MASS + NOSE_MODULE["m"])) < 1e-9, "pack mass does not add")
    ok(T_ONSTATION > 0.0 and math.isfinite(T_ONSTATION), "no finite station time")
    ok(MISSION_SILENT["t"] > T_ONSTATION > MISSION_HOT["t"], "silent/design/hot ordering broken")
    # the cold corner at layer 1 is DENSER air with the heaters on: power falls, the hotel
    # rises; the cold's real cost — pack heating and cell capacity at -40 C — is `env`'s
    ok(HOTEL_COLD_W > HOTEL_W and MISSION_COLD["P"] < P_CRUISE_W, "the cold corner's density/hotel signs are wrong")
    ok(MISSION_FILL["t"] >= T_ONSTATION >= MISSION_BAL["t"] >= MISSION_COMMON["t"],
       "filled/adopted/balance/common ordering broken")
    ok(MISSION_26E_ALT["t"] < T_ONSTATION, "the higher station does not cost endurance")
    ok(abs(HOTEL_W - (HOTEL_BASE_W + P_CORE_W + P_CLUSTER_EMCON2_W)) < 1e-9, "hotel does not sum")
    ok(abs(HOTEL_BASE_W + HOTEL_REMOVED_W - pd26e.HOTEL_W) < 1e-9, "hotel split does not reproduce the 26E")
    ok(abs(P_CLUSTER_EMCON2_W - 50.29) < 0.01 and abs(P_CLUSTER_EMCON3_W - 156.00) < 0.01,
       "the EMCON decomposition does not reproduce F.7A's flagged figures")
    ok(abs(P_TX_EMCON2_W - 34.29) < 0.01, "the TX term does not reproduce F.7LE's 34.29 Wh/h")
    ok(HOTEL_SURGE_W > HOTEL_W > HOTEL_SILENT_W, "EMCON ordering broken")
    # 5. the polar and the cruise point
    cd0, k, _e, _p = drag_polar(V_CRUISE_DESIGN, RHO_ST, MU_ST)
    cd0e, _ke, _ee, _pe = drag_polar_26e(V_CRUISE_DESIGN, RHO_ST, MU_ST)
    ok(cd0 < cd0e, "removing the turret does not reduce drag")
    ok(V_CRUISE_DESIGN >= pd26e.CRUISE_VS_MARGIN * MISSION["V_s"] - 1e-9, "cruise inside the stall margin")
    ok(P_CRUISE_W < pd26e.P_CRUISE_W, "the EW fit at a lower station needs more power than the 26E at 3,700 m")
    ok(power_required_level(2 * MTOW, V_CRUISE_DESIGN, RHO_ST, MU_ST)[0] > P_CRUISE_W,
       "power does not rise with mass")
    ok(SERVICE_CEILING > STATION_ALT, "the station is above the service ceiling")
    # 6. launch gates
    ok(LAUNCH_CORNER["grad"] >= CAT_CLIMB_GATE, "climb gradient at release below the gate")
    ok(LAUNCH_CORNER["KE"] < LAUNCH_CORNER_26E["KE"] * (MTOW / MTOW_26E) * 1.001 + 1.0,
       "launch energy does not scale with mass")
    # 7. the fleet
    ok(FLEET["n"] >= THREE_UP + 1, "fewer airframes than three-plus-one cannot hold three up")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("SDR core mass build-up, 0.85 kg in five rows", "no page states it; `ew` and `install` replace row by row"),
    ("SDR core station x 0.20 m, well closure 0.25 kg, harness delta 0.45 kg", "layout estimates; `loft`, `lam`, `sys` replace"),
    ("P_CORE_W 12 W", "Zynq + C2 chain + converter idle, class figures; `sys` builds it up"),
    ("forward module station x 0.24 m and 8 strings of capacity", "from loft's nose sections; `loft` packs it"),
    ("the forward module at the main module's cell fraction", "same holders, BMS sense, heater film; `install` builds it"),
    ("mast gimbal 0.60 kg and DOM 0.30 kg (the frame's), against F.7A's 0.55 / 0.12", "`ew` adjudicates"),
    ("the closed well is flush (no excrescence drag)", "R-LE-PANEL on `loft`"),
    ("transit 8 km, recharge 1.0 h, three-up", "F.7LE §5's operational construction; `ops` refines"),
    ("gated-radiation fraction 15.2%", "F.7LE §5 at 60 engagements/h; `ew` recomputes"),
]


def main():
    requirements_report()
    payload_report()
    hotel_report()
    drag_report()
    wb_report()
    closure_report()
    performance_report()
    launch_report()
    fleet_report()
    delta_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    _hr()
    print("NOT IN THIS LAYER — the next ones")
    _hr()
    for x in ("V-n at the EW-fit cruise speed and mass; the frozen wing against a lighter aircraft's gust g (sd)",
              "pylon, DOM and forward-module load paths; trim on the new envelope (sd)",
              "the antenna physics the mast dimensions allow, J/S, DF baseline, pointing budget (ew)",
              "the direct-RF link budget and EMC of 10 W masts beside the aircraft's own receivers (sys)",
              "SDR/PA thermal at +50 C on the ground and the forward module's retention (install, env)",
              "canopy and airbag at the EW-fit recovery mass with no proud ball (rec)",
              "the sortie rotation, the stand-off geometry and the catapult corner in detail (ops)",
              "what a deliberate emitter looks like to ESM and ARM (sig)",
              "the composed statement, growth gates and the fill option (mass); the production package (mfg)"):
        print(f"  - {x}")


if __name__ == "__main__":
    main()
