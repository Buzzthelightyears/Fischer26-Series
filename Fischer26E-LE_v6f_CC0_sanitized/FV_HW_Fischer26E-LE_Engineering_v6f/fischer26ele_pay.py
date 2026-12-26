#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — THE RF PAYLOAD AS A PHYSICAL SUBSYSTEM, LAYER 3 (`pay`)
========================================================================

Layer 3 of the Fischer 26E-LE package, module `pay`. It is the module layers 1–2
name `ew` where they ascribe MASS, POWER, HEAT, MOUNTING, CABLING, COEXISTENCE and
INTERLOCKS to it; everything else they ascribe to `ew` is out of scope (design
decision D7, `26ELE-SPEC.md` §3, `26ELE-NOT-IN-SCOPE.md`) and is not built. The
parent's structural analogue is `fischer26e_isr.py` (the 26E's payload module: a
build-up of a turret as a mass, a power and a volume handed back to layer 1); no
turret-specific function of it is imported here, because the turret is gone.

WHAT THIS IS
------------
The payload as the airframe sees it, closed row by row where layer 1 ASSUMED:
  * MASS. The SDR core (`pd.SDR_CORE_ITEMS`, 0.85 kg ASSUMED in five rows) rebuilt
    from stated class parts with their dimensions; the mast-gimbal LRU built up from
    F.7A's three 100 g mast LRUs plus pod, drives, slip ring and fitting and
    ADJUDICATED against the frame's 0.60 kg and F.7A's 0.55 kg; the DOM the same
    against 0.30 / 0.12 kg; the turret-well closure panel from the pod's own laid
    laminate (`fischer26e_lam.POD_CAND`) over the frozen aperture; the harness
    delta run by run from the stations. `PAYLOAD_ITEMS` carries every row with its
    station (x, y, z) in the pod datum; `GIMBAL_CG_BOX` the CG range the LRU may
    occupy on the pylon before layer 2's qualified moment is exceeded.
  * POWER. The electrical input at the 12S bus per EMCON mode, decomposed by item
    (base avionics, core, receive chains, transmit chains at F.7A's 35 % wall-to-RF,
    servos, converters with an idle + proportional loss curve), asserted to
    reproduce `pd.hotel_w(mode)` in every mode; the inrush limit at a mode step and
    the payload feed fuse.
  * HEAT. Electrical minus RADIATED (F.7A's 10 W per mast at duty — the single use of
    the RF figure, CITED) = dissipated, split tray / each pylon pod / DOM per mode;
    the EMCON-3 surge as an energy over its 60 s for `install`.
  * MOUNTING, CABLING, CONNECTORS. The tray in the former turret well, the pylon pad
    and the DOM base as interfaces with their layer-2 loads; coax, CAN and the PA
    feed as cable runs with a stated cable class (mass per metre, loss per metre as
    a CABLE property at a stated band, bend radius); the connector class per
    interface.
  * COEXISTENCE. The airframe's own GNSS antenna and C2 receiver against the payload's
    emitters: geometric separation, the free-space path between isotropic reference
    points at the receiver's own band (the AIRFRAME's coupling path), the isolation
    the airframe REQUIRES at each port from a stated receiver tolerance, and the
    filter it fits on its own receivers.
  * INTERLOCKS. Hardware lines: TX inhibit on the launcher, PA over-temperature,
    pack under-voltage, EMCON-0 as a relay, gimbal stow before deployment, each
    with its sensor, threshold, action, fail-safe state and the power it costs.
  * DELTA AGAINST THE 26E, requirements R-pay-LE-n, PARENT-API and UPSTREAM findings.

WHAT THIS IS NOT
----------------
Not the payload's function. No antenna figure, no link, no range, no baseline
accuracy, no steering law and no use case is computed here or anywhere in the
package (D7). Where F.7A states such a figure and this report needs to mention it,
it is cited by ledger key and not re-derived. The payload's actual out-of-band
emission at the airframe's receiver ports is the integrator's number; this file
states the level the airframe can tolerate. Not a measured anything: no LRU has
been weighed, no converter curve traced, no filter swept. Every class figure is
marked ASSUMED in the output and listed at the end.

METHOD AND SOURCES
------------------
Masses from stated class parts and geometry (sheet-metal boxes at the frame's
aluminium density `fischer26e_install.RHO_AL_KG_M3`, laminates at
`fischer26e_lam.panel_areal`, PCBs at a stated areal density). Power from layer 1's
own EMCON table (`pd.EMCON`, `pd.cluster_power`, `pd.hotel_w`) and F.7A's
decomposition, with the converter rails and efficiencies of `fischer26e_sys.RAILS`.
Cable runs Manhattan-routed with `fischer26e_sys`'s routing factor, service loop,
gauge chooser, copper and insulation rules (the stations are this file's — see the
PARENT-API FINDING). Free-space path by `fischer26e_sys.fspl_db`. Receiver
tolerances are stated class figures (an active GNSS antenna's LNA compression and a
C/A-code receiver's continuous-wave desense; a GFSK C2 radio's blocking level).
Interlock thresholds are the frozen layers' own numbers (`fischer26e_install`
junction policy, `fischer26e_sys` bus cut, `sd` R-SD-LE-11). Nothing in layers 0–2
is retyped; the 26E's figures in the DELTA table are read live.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
import io
import math
import contextlib

import fischer26e_pd as pd26e          # layer 0: the frozen frame
import fischer26e_sd as sd26e          # layer 0: the frozen structures
with contextlib.redirect_stdout(io.StringIO()):
    import fischer26e_sys as sys26e        # layer 0: rails, loom rules, stations, FSPL
    import fischer26e_install as inst26e   # layer 0: junction policy, aluminium, fuse rule
    import fischer26e_lam as lam26e        # layer 0: the pod's laid laminate
import fischer26ele_pd as pd           # layer 1: the EW fit, closed
import fischer26ele_sd as sd           # layer 2: the joints, the loads, R-SD-LE-n

# ──────────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd26e.G0
MTOW = pd.MTOW                          # bound; asserted == pd.MTOW in selfcheck()
W = pd.W
say = sd.say
V_BUS_NOM = pd26e.V_BUS_NOM
V_BUS_MAX = pd26e.V_BUS_MAX
V_BUS_CUT_SOFT = sys26e.V_BUS_CUT_SOFT  # 12 x 3.0 V: the pack cut layer 1's DOD is built on
RHO_AL = inst26e.RHO_AL_KG_M3
SF_ULT = sd26e.SF_ULT
MAST_ROW = sd.MAST_ROW
DOM_ROW = sd.DOM_ROW
PANEL_ROW = sd.PANEL_ROW
CORE_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("EW SDR core")][0]
HARN_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("cluster coax")][0]
N_GIMBALS = pd26e.MAST_GIMBAL_N
N_MASTS_PER_GIMBAL = sd.N_MASTS_PER_GIMBAL         # 3, CITED F.7A (via layer 2)
M_MAST_LRU = sd.M_MAST_LRU_G / 1000                # kg, F.7A's 100 g mast LRU (via layer 2)
EMCON = pd.EMCON
MODES = list(EMCON)
MODE_DESIGN = pd.EMCON_DESIGN
MODE_SILENT = "EMCON-0 SILENT"
MODE_SURGE = "EMCON-3 SURGE"
MODE_MIN = "EMCON-1 MINIMAL"
MODE_TAG = dict(zip(MODES, ("EMCON-0", "EMCON-1", "EMCON-2", "E2-ALL6", "EMCON-3")))

# ═══════════════════════════════════════════════════ 1. MASS, row by row
# 1a. THE SDR CORE on the forward tray. Every part a stated class with its dims.
PCB_KG_M2 = 3.5          # kg/m^2, populated 1.6 mm FR4, 6-layer, class figure — ASSUMED
T_BOX_M = 0.002          # m, the enclosure sheet — ASSUMED (layer 1's '2 mm box')
BOX_L, BOX_W, BOX_H = 0.18, 0.12, 0.06   # m, the enclosure layer 1 drew — ASSUMED there, kept (`loft` packs it)
T_TRAY_M = 0.0015        # m, the tray plate under box and forward module — ASSUMED
TRAY_L, TRAY_W = 0.20, 0.14   # m, the plate the box and the module's saddle sit on — ASSUMED
SOM_KG = 0.020           # kg, Zynq-7020 industrial SoM 4 x 5 cm with shield — class figure
SOM_CARRIER_AREA_M2 = 0.10 * 0.08   # m^2, the carrier board — ASSUMED
XCVR_MODULE_KG = 0.040   # kg, AD9361 2x2 transceiver module with shield can — class figure
C2_PA_KG = 0.012         # kg, a 0.5 W PA + driver on its own board (F.7LE: 500 mW conducted) — class
C2_FILTER_KG = 0.014     # kg, two SAW/ceramic band filters + a TX low-pass — class figure
C2_SWITCH_KG = 0.010     # kg, T/R switch, limiter and diplexer — class figure
CONV_W_PER_KG = 1200.0   # W/kg, isolated 36-50 V DC/DC bricks with their input filter — class figure (ASSUMED)
CONV_RATING_MARGIN = 1.25    # rating over the EMCON-3 peak — a design rule, ASSUMED
CONV_FILTER_KG = 0.035   # kg, common-mode choke, bulk capacitors, TVS at the input — class figure
FUSE_HOLDER_KG = 0.004   # kg per fuse with its holder — class figure
N_PAYLOAD_FUSES = 3      # feed, each pylon rail — a layout choice
HS_W_PER_KG = 60.0       # W/kg, a forced-air finned aluminium sink at a 30 K rise — class figure (ASSUMED;
#                          `install` sizes the sink at the +50 C ground case and replaces this row)
DUCT_KG = 0.030          # kg, a ram-air duct and exit, GRP — ASSUMED
GASKET_KG = 0.015        # kg, EMI gasket and lid seal — class figure
FASTENERS_BOX_KG = 0.020 # kg, box and tray fasteners, inserts — ASSUMED
PCB_HEAT_SPREADER_KG = 0.016   # kg, a 2 mm aluminium plate under the SoM — computed class (60 x 50 mm)


def box_shell_mass(L, Wd, H, t, rho=RHO_AL):
    """A closed rectangular sheet-metal box with its lid: six faces."""
    return 2 * (L * Wd + L * H + Wd * H) * t * rho


M_SOM_CARRIER = SOM_KG + SOM_CARRIER_AREA_M2 * PCB_KG_M2 + PCB_HEAT_SPREADER_KG
M_C2_CHAIN = XCVR_MODULE_KG + C2_PA_KG + C2_FILTER_KG + C2_SWITCH_KG

# power and heat are needed to size the converters and the sink: section 2 computes
# them from layer 1's table; the mass rows below read them. Defined early, used below.
ETA_WALL_RF_F7A = 0.35               # F.7A's wall-to-RF efficiency, CITED (the one RF ratio used)
P_RF_MAST_W = pd.P_MAST_ELEC_W * ETA_WALL_RF_F7A     # 10 W RF per mast at peak — CITED F.7A
P_ZYNQ_W = 4.0                       # W, Zynq-7020 SoM at the hop/C2 load — class figure (layer 1's note)
P_C2_CHAIN_W = 3.0                   # W, AD9361 + 0.5 W PA + modem RX — class figure (layer 1's note)
P_CONV_IDLE_W = pd.P_CORE_W - P_ZYNQ_W - P_C2_CHAIN_W   # 5 W, the converter idle layer 1 budgets
ETA_RAIL_PA = sys26e.RAILS["24V"][1]     # 0.94, the frozen 24 V rail class — the PA/servo rail
ETA_RAIL_CORE = sys26e.RAILS["12V"][1]   # 0.92, the 12 V rail (core, receive chains)
ETA_RAIL_LOGIC = sys26e.RAILS["5V"][1]   # 0.90, the 5 V rail
V_PA_RAIL = sys26e.RAILS["24V"][0]       # V, the PA/servo rail at the pylon connector
V_CORE_RAIL = sys26e.RAILS["12V"][0]
P_PAYLOAD_PEAK_BUS_W = pd.P_CORE_W + pd.cluster_power(MODE_SURGE)   # W at the bus, EMCON-3
P_CONV_RATED_W = CONV_RATING_MARGIN * P_PAYLOAD_PEAK_BUS_W
M_CONVERTERS = P_CONV_RATED_W / CONV_W_PER_KG + CONV_FILTER_KG + N_PAYLOAD_FUSES * FUSE_HOLDER_KG
# the sink is sized on the STEADY tray heat at the design mode (section 3); the
# 60 s surge is absorbed by the sink's thermal mass (section 3 states the energy)
_RX_SUITE_W = next(w for n_, w, _s in pd.HOTEL_BASE_ITEMS if "mast-gimbal RF suite" in n_)   # 30 W, 26E
_DOM_STANDBY_W = next(w for n_, w, _s in pd.HOTEL_BASE_ITEMS if "dome mast" in n_)           # 5 W, 26E
P_DOM_HEATER_W = 2.0                 # W, the DOM's cold heater — CITED F.7A ('2 W DOM')
P_GIMBAL_HEATER_W = (pd.P_CLUSTER_HEATERS_W - P_DOM_HEATER_W) / N_GIMBALS   # 5 W each — F.7A


def tx_masts_in_pods(mode):
    """How many of the transmitting masts in `mode` sit in the wing pods (the
    seventh, in EMCON-3, is the DOM)."""
    n = EMCON[mode][0]
    return min(n, N_GIMBALS * N_MASTS_PER_GIMBAL), max(0, n - N_GIMBALS * N_MASTS_PER_GIMBAL)


def p_mast_elec(mode):
    """Electrical input per transmitting mast at peak in `mode`, W (layer 1's rule)."""
    return (pd.EMCON1_RF_W / ETA_WALL_RF_F7A) if mode == MODE_MIN else pd.P_MAST_ELEC_W


def p_rf_mast(mode):
    return pd.EMCON1_RF_W if mode == MODE_MIN else P_RF_MAST_W


def heat_split(mode, cold=False):
    """Payload electrical at the bus, radiated RF, and the dissipation split
    tray / each pod / DOM in `mode`. The transmit chain draws p_mast_elec at the
    bus (F.7A's wall-to-RF ratio); the converter's proportional loss (1 - eta)
    of that is in the TRAY, the remainder less the RF leaves as heat in the POD
    (or the DOM) — the only use of the RF figure."""
    n, duty, servo, _note = EMCON[mode]
    n_pod, n_dom = tx_masts_in_pods(mode)
    p_tx_bus = n * p_mast_elec(mode) * duty                    # W at the bus, the TX term
    p_rf = n * p_rf_mast(mode) * duty                          # W radiated, mean
    tray_conv = p_tx_bus * (1 - ETA_RAIL_PA) + servo * (1 - ETA_RAIL_PA) \
        + (_RX_SUITE_W + _DOM_STANDBY_W) * (1 - ETA_RAIL_CORE)
    tray = pd.P_CORE_W + tray_conv                              # core + every converter loss
    pod_tx_each = (n_pod * p_mast_elec(mode) * duty * ETA_RAIL_PA - n_pod * p_rf_mast(mode) * duty) / N_GIMBALS
    pod_each = (_RX_SUITE_W * ETA_RAIL_CORE / N_GIMBALS + servo * ETA_RAIL_PA / N_GIMBALS + pod_tx_each
                + (P_GIMBAL_HEATER_W if cold else 0.0))
    dom = (_DOM_STANDBY_W * ETA_RAIL_CORE + n_dom * p_mast_elec(mode) * duty * ETA_RAIL_PA
           - n_dom * p_rf_mast(mode) * duty + (P_DOM_HEATER_W if cold else 0.0))
    p_el = pd.P_CORE_W + _RX_SUITE_W + _DOM_STANDBY_W + pd.cluster_power(mode) \
        + (pd.P_CLUSTER_HEATERS_W if cold else 0.0)
    return dict(electrical=p_el, radiated=p_rf, tray=tray, pod_each=pod_each, dom=dom,
                total=tray + N_GIMBALS * pod_each + dom, tx_bus=p_tx_bus, conv_loss=tray_conv)


Q_TRAY_DESIGN_W = heat_split(MODE_DESIGN)["tray"]
M_HEATSINK_DUCT = Q_TRAY_DESIGN_W / HS_W_PER_KG + DUCT_KG
M_ENCLOSURE = box_shell_mass(BOX_L, BOX_W, BOX_H, T_BOX_M) + GASKET_KG
M_TRAY_PLATE = TRAY_L * TRAY_W * T_TRAY_M * RHO_AL + FASTENERS_BOX_KG
M_ENCLOSURE_1MM = box_shell_mass(BOX_L, BOX_W, BOX_H, 0.001)     # the priced alternative shell (no gasket)
SDR_CORE_ITEMS = [
    # (name, kg, basis) — the five rows layer 1 ASSUMED, rebuilt
    ("Zynq-7020 SoM + carrier + heat spreader", M_SOM_CARRIER,
     f"SoM {SOM_KG*1000:.0f} g class + {SOM_CARRIER_AREA_M2*1e4:.0f} cm^2 carrier at {PCB_KG_M2} kg/m^2 + spreader"),
    ("direct-RF C2 chain (AD9361 module, 0.5 W PA, filters, T/R)", M_C2_CHAIN,
     "class parts: module, PA board, two band filters + LPF, switch/limiter"),
    (f"cluster power conditioning ({V_BUS_NOM:.0f} V -> {V_PA_RAIL:.0f}/{V_CORE_RAIL:.0f}/5 V, "
     f"{P_CONV_RATED_W:.0f} W rated)", M_CONVERTERS,
     f"{CONV_RATING_MARGIN:.2f} x EMCON-3 peak {P_PAYLOAD_PEAK_BUS_W:.1f} W at {CONV_W_PER_KG:.0f} W/kg + filter + fuses"),
    ("heatsink and ram-air duct for the tray", M_HEATSINK_DUCT,
     f"{Q_TRAY_DESIGN_W:.1f} W tray heat at {HS_W_PER_KG:.0f} W/kg + duct; `install` re-sizes at +50 C"),
    ("enclosure (2 mm Al box + lid, EMI gasket) and tray plate", M_ENCLOSURE + M_TRAY_PLATE,
     f"{BOX_L*1000:.0f}x{BOX_W*1000:.0f}x{BOX_H*1000:.0f} mm shell {M_ENCLOSURE:.3f} + plate {M_TRAY_PLATE:.3f}"),
]
M_SDR_CORE = sum(m for _n, m, _b in SDR_CORE_ITEMS)
M_SDR_CORE_PD = pd.M_SDR_CORE
DELTA_SDR_CORE = M_SDR_CORE - M_SDR_CORE_PD

# 1b. THE MAST-GIMBAL LRU, per side: F.7A's 550 g against the frame's 0.60 kg.
L_POD_GIMBAL = 0.12      # m, the rotating pod's length (D is the frame's MAST_GIMBAL_D) — ASSUMED
POD_SHELL_AREAL = lam26e.panel_areal((1, 0.0)) * 2   # kg/m^2: two twill plies, monolithic (the frame's ply)
AZ_DRIVE_KG = 0.060      # kg, azimuth drive: gearmotor + encoder, continuous rotation — class figure
EL_DRIVE_KG = 0.045      # kg, elevation drive on the triplet's cradle — class figure
SLIP_RING_KG = 0.025     # kg, 12-way slip ring with three coax channels — class figure
HUB_BEARINGS_KG = 0.030  # kg, hub, two thin-section bearings, cradle — ASSUMED
PYLON_FITTING_KG = 0.035 # kg, the pylon's aluminium fitting on lam's 4 x M5 pad — ASSUMED
POD_HARNESS_KG = 0.020   # kg, the pod's internal coax and power jumpers — ASSUMED
LRU_GROWTH_ALLOW = 0.10  # growth allowance carried on an unweighed LRU — a design rule, ASSUMED
A_POD_SHELL = math.pi * pd26e.MAST_GIMBAL_D * L_POD_GIMBAL + 2 * math.pi * (pd26e.MAST_GIMBAL_D / 2) ** 2
M_POD_SHELL = A_POD_SHELL * POD_SHELL_AREAL
M_MAST_TRIPLET = N_MASTS_PER_GIMBAL * M_MAST_LRU
GIMBAL_LRU_ITEMS = [
    (f"mast LRUs, {N_MASTS_PER_GIMBAL} x {sd.M_MAST_LRU_G} g", M_MAST_TRIPLET, "CITED F.7A"),
    (f"pod shell {pd26e.MAST_GIMBAL_D*1000:.0f} x {L_POD_GIMBAL*1000:.0f} mm, 2 plies", M_POD_SHELL,
     f"{A_POD_SHELL*1e4:.0f} cm^2 at {POD_SHELL_AREAL:.2f} kg/m^2 (lam's twill ply)"),
    ("azimuth drive + encoder", AZ_DRIVE_KG, "class figure"),
    ("elevation drive", EL_DRIVE_KG, "class figure"),
    ("slip ring (power, CAN, 3 coax)", SLIP_RING_KG, "class figure"),
    ("hub, bearings, cradle", HUB_BEARINGS_KG, "ASSUMED"),
    ("pylon fitting on the 4 x M5 pad", PYLON_FITTING_KG, "ASSUMED"),
    ("pod internal harness", POD_HARNESS_KG, "ASSUMED"),
]
M_GIMBAL_LRU_BUILD = sum(m for _n, m, _b in GIMBAL_LRU_ITEMS)
M_GIMBAL_LRU = M_GIMBAL_LRU_BUILD * (1 + LRU_GROWTH_ALLOW)     # ADJUDICATED: build-up + allowance, per side
M_GIMBAL_FRAME = pd.M_MAST_GIMBAL                               # 0.60 kg, the frame's
M_GIMBAL_F7A = pd.M_MAST_GIMBAL_F7A                             # 0.55 kg, F.7A's
DELTA_GIMBAL_ROW = N_GIMBALS * M_GIMBAL_LRU - MAST_ROW[1]       # kg, against pd row 'mast gimbals (2)'
GIMBAL_VERDICT = ("the frame's figure stands (build-up + allowance within it)"
                  if M_GIMBAL_LRU <= M_GIMBAL_FRAME else "the frame's figure is EXCEEDED")

# 1c. THE DOM: F.7A's 120 g (element + SDR + base) against the frame's 0.30 kg.
T_RADOME_M = 0.0015      # m, a GRP radome wall — ASSUMED
RHO_GRP = 1900.0         # kg/m^3, E-glass/epoxy laminate — class figure
DOM_ELEMENT_KG = 0.015   # kg, the element and its feed — class figure
DOM_BASE_T_M = 0.002     # m, aluminium base plate on sd's 4 x M4 — ASSUMED
DOM_GASKET_KG = 0.008    # kg, seal, gasket, fasteners — ASSUMED
A_RADOME = math.pi * pd26e.DOME_D * pd26e.DOME_H + math.pi * (pd26e.DOME_D / 2) ** 2
M_RADOME = A_RADOME * T_RADOME_M * RHO_GRP
M_DOM_BASE = math.pi * (pd26e.DOME_D / 2) ** 2 * DOM_BASE_T_M * RHO_AL
DOM_LRU_ITEMS = [
    ("element + feed", DOM_ELEMENT_KG, "class figure"),
    (f"SDR front-end LRU ({sd.M_MAST_LRU_G} g, as a mast's)", M_MAST_LRU, "CITED F.7A"),
    (f"radome {pd26e.DOME_D*1000:.0f} x {pd26e.DOME_H*1000:.0f} mm, {T_RADOME_M*1000:.1f} mm GRP", M_RADOME,
     f"{A_RADOME*1e4:.0f} cm^2 at {RHO_GRP:.0f} kg/m^3"),
    (f"base plate {DOM_BASE_T_M*1000:.0f} mm Al on {sd.DOM_BOLTS} x M{sd.DOM_BOLT_D_MM}", M_DOM_BASE, "computed"),
    ("seal, gasket, fasteners", DOM_GASKET_KG, "ASSUMED"),
]
M_DOM_LRU_BUILD = sum(m for _n, m, _b in DOM_LRU_ITEMS)
M_DOM_LRU = M_DOM_LRU_BUILD * (1 + LRU_GROWTH_ALLOW)
DELTA_DOM_ROW = M_DOM_LRU - DOM_ROW[1]
DOM_VERDICT = ("the frame's figure stands" if M_DOM_LRU <= pd.M_DOME else "the frame's figure is EXCEEDED")

# 1d. THE CLOSURE PANEL: the pod's own laid laminate over the frozen aperture.
PANEL_AREAL = lam26e.panel_areal(lam26e.POD_CAND) + lam26e.PAINT_KG_M2   # kg/m^2, the shell as laid + paint
FRAME_RING_W_M = 0.020   # m, a bonded aluminium frame ring under the flange — ASSUMED
FRAME_RING_T_M = 0.002
PANEL_FASTENER_KG = 0.003   # kg each, M4 quarter-turn — class figure
A_PANEL_FLANGE = math.pi * pd26e.GIMBAL_D * (sd.PANEL_FLANGE_MM / 1000)
A_PANEL_SKIN = sd.A_PANEL_APERTURE + A_PANEL_FLANGE
M_PANEL_SKIN = A_PANEL_SKIN * PANEL_AREAL
M_PANEL_BOND = A_PANEL_FLANGE * lam26e.ADH_AREAL
M_PANEL_RING = math.pi * pd26e.GIMBAL_D * FRAME_RING_W_M * FRAME_RING_T_M * RHO_AL
M_PANEL_FASTENERS = sd.PANEL_FASTENERS * PANEL_FASTENER_KG
M_WELL_CLOSURE = M_PANEL_SKIN + M_PANEL_BOND + M_PANEL_RING + M_PANEL_FASTENERS
DELTA_PANEL_ROW = M_WELL_CLOSURE - PANEL_ROW[1]

# 1e. THE HARNESS DELTA, run by run (section 5 builds it; the row is summed there).
# Stations (pod datum): the tray, the two pods, the DOM, the GNSS antenna, the PDU.
X_TRAY, Z_TRAY = pd.X_SDR_CORE, pd.Z_SDR_CORE
STATIONS = {
    "tray": (X_TRAY, 0.0, Z_TRAY),
    "pod_L": (pd26e.X_MAST_GIMBAL, -pd26e.Y_MAST_GIMBAL, MAST_ROW[3]),
    "pod_R": (pd26e.X_MAST_GIMBAL, pd26e.Y_MAST_GIMBAL, MAST_ROW[3]),
    "dom": (pd26e.X_DOME, 0.0, DOM_ROW[3]),
    "gnss": sys26e.STATIONS["gnss"],
    "pdu": sys26e.STATIONS["pdu"],
}


def run_length(a, b):
    """Manhattan route with the frozen loom's routing factor and service loops —
    the same construction as sys26e.run_length on THIS file's stations."""
    xa, ya, za = STATIONS[a]
    xb, yb, zb = STATIONS[b]
    return sys26e.ROUTE_FACTOR * (abs(xb - xa) + abs(yb - ya) + abs(zb - za)) + 2 * sys26e.SERVICE_LOOP_M


# ═══════════════════════════════════════ 2. POWER at the 12S bus, per EMCON mode
def power_decomposition(mode, cold=False):
    """Every term of layer 1's hotel in `mode`, W at the bus: (label, W)."""
    n, duty, servo, _note = EMCON[mode]
    aircraft_own = pd.HOTEL_BASE_W - _RX_SUITE_W - _DOM_STANDBY_W
    rows = [
        ("aircraft's own avionics (Jetson, FC/GNSS, servos idle, conversion)", aircraft_own),
        ("mast receive chains, both pods (26E suite, kept)", _RX_SUITE_W),
        ("DOM standby (26E, kept)", _DOM_STANDBY_W),
        ("SDR core: Zynq", P_ZYNQ_W),
        ("SDR core: C2 chain (AD9361, 0.5 W PA, modem)", P_C2_CHAIN_W),
        ("converter idle (all rails)", P_CONV_IDLE_W),
        (f"transmit chains: {n} x {p_mast_elec(mode):.2f} W x {duty:.2f} duty (wall-to-RF {ETA_WALL_RF_F7A:.0%})",
         n * p_mast_elec(mode) * duty),
        ("gimbal steering servos", servo),
    ]
    if cold:
        rows.append(("cluster cold heaters (2 x gimbal + DOM)", pd.P_CLUSTER_HEATERS_W))
    return rows


POWER_BY_MODE = {m: sum(w for _l, w in power_decomposition(m)) for m in MODES}
POWER_BY_MODE_COLD = {m: sum(w for _l, w in power_decomposition(m, cold=True)) for m in MODES}
P_PAYLOAD_BY_MODE = {m: heat_split(m)["electrical"] for m in MODES}       # payload only, at the bus
P_AIRCRAFT_OWN_W = pd.HOTEL_BASE_W - _RX_SUITE_W - _DOM_STANDBY_W


def converter_eta(p_out, eta_rated, p_idle):
    """Efficiency of a rail at an output p_out: a fixed idle loss plus a loss
    proportional to the load at the rated efficiency; tends to eta_rated at a large load."""
    if p_out <= 0.0:
        return 0.0
    return p_out / (p_out + p_idle + p_out * (1 / eta_rated - 1))


# the converter curve at each mode's PA-rail load (the TX term + servos, at the rail)
CONV_CURVE = {m: converter_eta((EMCON[m][0] * p_mast_elec(m) * EMCON[m][1] + EMCON[m][2]) * ETA_RAIL_PA,
                               ETA_RAIL_PA, P_CONV_IDLE_W) for m in MODES}
# UPSTREAM note (interpretation, not a contradiction): if F.7A's 35 % is PA-only
# (DC at the PA input to RF), the bus sees the proportional converter loss ON TOP:
P_CONV_PROP_SURGE_W = pd.cluster_power(MODE_SURGE) * (1 / ETA_RAIL_PA - 1)
P_CONV_PROP_DESIGN_W = pd.cluster_power(MODE_DESIGN) * (1 / ETA_RAIL_PA - 1)

# per-rail currents at the connectors (peak, at the soft-cut bus voltage for the feed)
I_PYLON_PEAK_A = (N_MASTS_PER_GIMBAL * pd.P_MAST_ELEC_W * ETA_RAIL_PA + pd.P_GIMBAL_SERVO_W * ETA_RAIL_PA) / V_PA_RAIL
#   A at the pylon connector, all three masts at peak + the servo (the rail delivers eta x bus draw)
I_FEED_PEAK_A = P_PAYLOAD_PEAK_BUS_W / V_BUS_CUT_SOFT       # A, the payload feed at the pack's soft cut
I_FEED_DESIGN_A = (pd.P_CORE_W + pd.cluster_power(MODE_DESIGN)) / V_BUS_NOM
FUSE_RULE = inst26e.FUSE_RULE                                # 1.33 x, the frame's pack rule, re-used
FUSE_FEED_A = math.ceil(FUSE_RULE * I_FEED_PEAK_A)           # A, next whole amp
FUSE_PYLON_A = math.ceil(FUSE_RULE * I_PYLON_PEAK_A)
# inrush at a mode step: the converters' bulk input capacitance (class) is already
# charged — the step is the LOAD step, plus the capacitance re-charge if the bus sags.
C_IN_PAYLOAD_F = 4 * 47e-6                                   # F, four 47 uF 63 V bulk capacitors — class figure
DI_STEP_SURGE_A = (POWER_BY_MODE[MODE_SURGE] - POWER_BY_MODE[MODE_DESIGN]) / V_BUS_CUT_SOFT   # A, EMCON-2 -> 3
INRUSH_FACTOR = 2.0                                          # a soft-start holds inrush to 2 x the surge current — design rule
INRUSH_LIMIT_A = INRUSH_FACTOR * I_FEED_PEAK_A               # A, the limit the converter soft-start shall hold
T_SOFTSTART_S = C_IN_PAYLOAD_F * V_BUS_MAX / (INRUSH_LIMIT_A - I_FEED_PEAK_A)   # s, charging C at the margin
E_CAP_J = 0.5 * C_IN_PAYLOAD_F * V_BUS_MAX ** 2              # J stored at the full bus
DV_SAG_STEP_V = DI_STEP_SURGE_A * pd.PACK["R_pack"]          # V, the pack's sag on the step (pd.PACK R_pack)
RIPPLE_LIMIT_V = 0.01 * V_BUS_NOM                            # V pk-pk ripple the payload may inject on the bus — 1 %, a design rule

# ═══════════════════════════════════════════════ 3. HEAT, per mode, split
HEAT_BY_MODE = {m: heat_split(m) for m in MODES}
HEAT_BY_MODE_COLD = {m: heat_split(m, cold=True) for m in MODES}
T_SURGE_S = 60.0                                             # s, EMCON-3 '60 s max' — CITED F.7A (pd.EMCON note)
E_SURGE_TRAY_WH = HEAT_BY_MODE[MODE_SURGE]["tray"] * T_SURGE_S / 3600
E_SURGE_POD_WH = HEAT_BY_MODE[MODE_SURGE]["pod_each"] * T_SURGE_S / 3600
E_SURGE_DOM_WH = HEAT_BY_MODE[MODE_SURGE]["dom"] * T_SURGE_S / 3600
E_SURGE_TOTAL_WH = HEAT_BY_MODE[MODE_SURGE]["total"] * T_SURGE_S / 3600
Q_SURGE_ABOVE_DESIGN_W = HEAT_BY_MODE[MODE_SURGE]["total"] - HEAT_BY_MODE[MODE_DESIGN]["total"]
# the sink's thermal mass against the surge: aluminium c_p, a stated allowable rise
CP_AL_J_KGK = 900.0      # J/kg K, aluminium — handbook
DT_SINK_SURGE_ALLOW_K = 15.0    # K the sink may rise over a 60 s surge before `install`'s steady sink T — ASSUMED
M_SINK_ONLY = M_HEATSINK_DUCT - DUCT_KG
DT_SINK_SURGE_K = (HEAT_BY_MODE[MODE_SURGE]["tray"] - HEAT_BY_MODE[MODE_DESIGN]["tray"]) * T_SURGE_S / (M_SINK_ONLY * CP_AL_J_KGK)
T_PA_CASE_LIMIT_C = inst26e.T_J_SILICON - inst26e.T_J_MARGIN    # 110 C, the frame's junction policy, applied to the PA case

# ═══════════════════════════════════ 4. MOUNTING interfaces (drawing numbers for `mfg`)
MOUNTS = [
    # (interface, drawing, station, fastening, loads handed (from layer 2), owner)
    ("SDR tray + forward module, former turret well", "26ELE-PAY-001",
     f"x {sd.X_FWD_TRAY:.3f} m, z {sd.Z_FWD_TRAY:+.3f} m, hung {sd.TRAY_ARM*1000:.0f} mm ahead of the bulkhead at x {sd.X_KEEL_BULKHEAD:.3f}",
     "hangs from the gimbal bulkhead; bears on neither shell nor panel (R-SD-LE-5)",
     f"{sd.P_TRAY_FWD:.0f} N fwd + {sd.M_TRAY_ROOT_FWD:.0f} Nm; {sd.P_TRAY_DOWN:.0f} N down + {sd.M_TRAY_ROOT_DOWN:.0f} Nm; "
     f"{sd.P_TRAY_LAUNCH:.0f} N aft per launch; {sd.P_FWD_TRAY_LAND_ULT:.0f} N landing ult", "install / lam"),
    ("mast-gimbal pylon pad, each wing", "26ELE-PAY-002",
     f"x {pd26e.X_MAST_GIMBAL:.3f} m, y +/-{pd26e.Y_MAST_GIMBAL:.3f} m, {sd.PYLON_DROP*1000:.0f} mm below the wing",
     f"{sd.PYLON_BOLTS} x M{sd.PYLON_BOLT_D_MM} inserts on a {sd.PYLON_SPACING_MM} mm square (lam's pad); fuse per R-SD-LE-3",
     f"{sd.P_PYLON_V_ULT:.0f} N down (flight ult), {sd.P_PYLON_X_CRASH:.0f} N fwd + {sd.M_PYLON_DROP_CRASH:.1f} Nm, "
     f"{sd.T_SLEW*SF_ULT:.2f} Nm slew (ult); release {sd.FUSE_LO:.0f}-{sd.FUSE_HI:.0f} N upward", "lam"),
    ("DOM base, pod crown", "26ELE-PAY-003",
     f"x {pd26e.X_DOME:.3f} m, z {DOM_ROW[3]:+.3f} m",
     f"{sd.DOM_BOLTS} x M{sd.DOM_BOLT_D_MM} through a bonded doubler (R-SD-LE-4a)",
     f"{sd.T_DOM_BOLT*sd.SF_ATT:.0f} N pull-through per bolt; {sd.P_DOM_X_CRASH:.0f} N fwd, {sd.M_DOM_CRASH:.2f} Nm", "lam"),
    ("turret-well closure panel", "26ELE-PAY-004",
     f"x {pd.X_WELL_CLOSURE:.3f} m, belly, over the {pd26e.GIMBAL_D*1000:.0f} mm aperture",
     f"{sd.PANEL_FASTENERS} x M4 quarter-turn + bonded {sd.PANEL_FLANGE_MM} mm flange (R-SD-LE-7)",
     f"{sd.P_PANEL_ULT:.0f} Pa both ways; crush-block reaction (`rec`)", "lam"),
]
VIBRATION_ENV = [
    ("launch, corner peak along the rail", sd.N_RAIL_PEAK, "g, limit, every launch — sd.N_RAIL_PEAK"),
    ("landing on the airbag, on the pack and the tray", sd.PACK_G_LAND, "g, limit — sd.PACK_G_LAND"),
    ("forward crash (USAR.561), ultimate", sd.N_CRASH_FWD_ULT, "g — sd.N_CRASH_FWD_ULT"),
    ("gimbal slew reaction into the pylon", sd.T_SLEW, "Nm per gimbal — sd.T_SLEW"),
    ("roll to mast-pod ground strike", sd.ROLL_STRIKE_POD_LE, "deg — sd.ROLL_STRIKE_POD_LE (R-SD-LE-3/11)"),
]

# GIMBAL_CG_BOX: how far the LRU's CG may sit from the pad centre before the moment
# layer 2 qualified the pad to (R-SD-LE-2: M_PYLON_DROP_CRASH, at M_PYLON) is exceeded,
# at the ADJUDICATED LRU mass; and, for reference, the drop at which the bolts' own
# least margin reaches zero (sd.pylon_bolts at the crash case).
P_LRU_X_CRASH = SF_ULT * sd26e.N_CRASH_FWD * M_GIMBAL_LRU * G0
P_LRU_Z_CRASH = SF_ULT * sd26e.N_CRASH_DOWN * M_GIMBAL_LRU * G0
P_LRU_Y_CRASH = SF_ULT * sd26e.N_CRASH_SIDE * M_GIMBAL_LRU * G0
Z_DROP_MAX_QUAL = sd.M_PYLON_DROP_CRASH / P_LRU_X_CRASH         # m below the pad, at the qualified moment
X_OFFSET_MAX_QUAL = sd.M_PYLON_DROP_CRASH / P_LRU_Z_CRASH       # m fore/aft of the pad centre
Y_OFFSET_MAX_QUAL = sd.M_PYLON_DROP_CRASH / P_LRU_Z_CRASH       # m, the pad is square


def drop_to_bolt_zero():
    """Bisection on the drop at which sd.pylon_bolts' least margin (crash case,
    LRU mass) reaches zero — a reference, far outside the qualified box."""
    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        c = sd.pylon_bolts(math.hypot(P_LRU_X_CRASH, P_LRU_Y_CRASH), P_LRU_X_CRASH * mid, 0.0, P_LRU_Z_CRASH)
        if min(c["ms_shear"], c["ms_tension"], c["ms_brg"]) > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


Z_DROP_BOLT_ZERO = drop_to_bolt_zero()
GIMBAL_CG_BOX = dict(
    m_lru_kg=M_GIMBAL_LRU, z_below_pad_max_m=Z_DROP_MAX_QUAL, x_offset_max_m=X_OFFSET_MAX_QUAL,
    y_offset_max_m=Y_OFFSET_MAX_QUAL, z_qualified_m=sd.PYLON_DROP, z_bolt_zero_m=Z_DROP_BOLT_ZERO,
    basis=f"pad qualified to {sd.M_PYLON_DROP_CRASH:.2f} Nm (R-SD-LE-2) at {sd.M_PYLON:.2f} kg; "
          f"box at the adjudicated {M_GIMBAL_LRU:.3f} kg under {sd.N_CRASH_FWD_ULT:.1f} g fwd / {sd.N_CRASH_DOWN_ULT:.2f} g down")
CG_BOX_HOLDS_LAYOUT = sd.PYLON_DROP <= Z_DROP_MAX_QUAL

# ═══════════════════════════════════════════ 5. CABLING and CONNECTORS
# A stated cable class per run. The coax loss is a CABLE property at the aircraft's
# own C2 band (sys26e.F_C2_HZ); the integrator scales it to F.7A's bands.
COAX_CLASS = "LMR-200 class, 4.95 mm"
COAX_LMR_KG_M = 0.044        # kg/m — datasheet class (layer 1's note: ~45 g/m); sys26e.COAX_KG_M is RG-316
COAX_LOSS_DB_M = 0.33        # dB/m at the C2 band (sys26e.F_C2_HZ) — datasheet class, a cable property
COAX_BEND_R_M = 0.025        # m, minimum bend radius — datasheet class
COAX_PER_MAST = 1            # one feed per mast LRU (F.7A: an SDR front-end per mast)
CAN_PAIR_KG_M = sys26e.awg_area_mm2(sys26e.AWG_SIGNAL) * 1e-6 * sys26e.DENS_CU * 2 * sys26e.INSUL_MASS_FACTOR
#   kg/m of a twisted signal pair at the loom's signal gauge, insulated
COAX_RUN_F_HZ = sys26e.F_C2_HZ


def cable_mass_at_gauge(awg, L, n_cond=2):
    """Copper, insulation and sleeving of n_cond conductors of `awg` over L —
    sys26e.size_run's arithmetic, linear in L."""
    m_cu = n_cond * sys26e.awg_area_mm2(awg) * 1e-6 * L * sys26e.DENS_CU
    return m_cu * sys26e.INSUL_MASS_FACTOR * (1 + sys26e.SLEEVE_FACTOR)


def power_run_mass(I, V, L, n_cond=2):
    """Gauge by the frozen loom's rule (sys26e.choose_gauge), then the mass at it."""
    awg, drop, J = sys26e.choose_gauge(I, V, L, "power")
    return awg, drop, J, cable_mass_at_gauge(awg, L, n_cond)


def cable_runs():
    runs = []
    for side in ("pod_L", "pod_R"):
        L = run_length("tray", side)
        n_coax = N_MASTS_PER_GIMBAL * COAX_PER_MAST
        runs.append(dict(name=f"tray -> {side}: {n_coax} x coax ({COAX_CLASS})", kind="coax", L=L,
                         n=n_coax, m=n_coax * COAX_LMR_KG_M * L * (1 + sys26e.SLEEVE_FACTOR),
                         loss_db=COAX_LOSS_DB_M * L, x=0.5 * (X_TRAY + pd26e.X_MAST_GIMBAL)))
        awg, drop, J, m = power_run_mass(I_PYLON_PEAK_A, V_PA_RAIL, L)
        runs.append(dict(name=f"tray -> {side}: {V_PA_RAIL:.0f} V PA/servo feed, AWG {awg}", kind="power", L=L,
                         n=2, m=m, awg=awg, drop=drop, J=J, I=I_PYLON_PEAK_A, x=0.5 * (X_TRAY + pd26e.X_MAST_GIMBAL)))
        runs.append(dict(name=f"tray -> {side}: CAN-FD pair + stow/inhibit line", kind="signal", L=L,
                         n=3, m=1.5 * CAN_PAIR_KG_M * L * (1 + sys26e.SLEEVE_FACTOR), x=0.5 * (X_TRAY + pd26e.X_MAST_GIMBAL)))
    L = run_length("tray", "dom")
    runs.append(dict(name=f"tray -> DOM: 1 x coax ({COAX_CLASS})", kind="coax", L=L, n=1,
                     m=COAX_LMR_KG_M * L * (1 + sys26e.SLEEVE_FACTOR), loss_db=COAX_LOSS_DB_M * L,
                     x=0.5 * (X_TRAY + pd26e.X_DOME)))
    awg, drop, J, m = power_run_mass(pd.P_MAST_ELEC_W * ETA_RAIL_PA / V_PA_RAIL, V_PA_RAIL, L)
    runs.append(dict(name=f"tray -> DOM: {V_PA_RAIL:.0f} V feed + CAN pair, AWG {awg}", kind="power", L=L,
                     n=4, m=m + CAN_PAIR_KG_M * L * (1 + sys26e.SLEEVE_FACTOR), awg=awg, drop=drop, J=J,
                     I=pd.P_MAST_ELEC_W * ETA_RAIL_PA / V_PA_RAIL, x=0.5 * (X_TRAY + pd26e.X_DOME)))
    L = run_length("pdu", "tray")
    awg, drop, J, m = power_run_mass(I_FEED_PEAK_A, V_BUS_CUT_SOFT, L)
    runs.append(dict(name=f"PDU -> tray: 12S payload feed ({FUSE_FEED_A} A fuse), AWG {awg}", kind="power", L=L,
                     n=2, m=m, awg=awg, drop=drop, J=J, I=I_FEED_PEAK_A, x=0.5 * (X_TRAY + STATIONS["pdu"][0])))
    runs.append(dict(name="PDU/FC <-> tray: CAN-FD, EMCON-0 line, inhibit, stow (4 signal)", kind="signal", L=L,
                     n=4, m=2 * CAN_PAIR_KG_M * L * (1 + sys26e.SLEEVE_FACTOR), x=0.5 * (X_TRAY + STATIONS["pdu"][0])))
    return runs


CABLE_RUNS = cable_runs()


def cable_runs_digital():
    """The ALTERNATIVE F.7A's architecture allows: the SDR front-end sits IN each
    100 g mast LRU, so the pod-to-tray link is one reference/C2 coax plus a
    digital pair per mast, not a coax per mast. Priced beside the flown runs."""
    runs = []
    for r in CABLE_RUNS:
        if r["kind"] == "coax" and "pod" in r["name"]:
            L = r["L"]
            runs.append(dict(r, name=r["name"].split(":")[0] + f": 1 x coax + {N_MASTS_PER_GIMBAL} digital pairs", n=1,
                             m=COAX_LMR_KG_M * L * (1 + sys26e.SLEEVE_FACTOR)
                             + N_MASTS_PER_GIMBAL * CAN_PAIR_KG_M * L * (1 + sys26e.SLEEVE_FACTOR)))
        else:
            runs.append(r)
    return runs


CABLE_RUNS_DIGITAL = cable_runs_digital()
M_CABLES_DIGITAL = sum(r["m"] for r in CABLE_RUNS_DIGITAL)
DELTA_CABLES_DIGITAL = M_CABLES_DIGITAL - sum(r["m"] for r in CABLE_RUNS)   # kg, what the digital pods save (< 0)
# connectors: (interface, class, pins / coax, mating cycles, IP, kg) — class figures
CONN_CIRCULAR_KG = 0.018     # kg, a 38999-class size-9 circular pair (or M12-class) — class figure
CONN_SMA_KG = 0.006          # kg, an SMA pair with its bulkhead — class figure
CONN_CYCLES_CIRCULAR = 500   # mating cycles, 38999 class — spec class
CONN_CYCLES_SMA = 500        # SMA, spec class
CONN_IP = "IP67 mated"       # class
CONNECTORS = [
    ("pylon L: PA/servo feed + CAN + stow/inhibit", "circular, size 9, 7-pin", 7, 0, CONN_CYCLES_CIRCULAR, CONN_IP, CONN_CIRCULAR_KG),
    ("pylon R: PA/servo feed + CAN + stow/inhibit", "circular, size 9, 7-pin", 7, 0, CONN_CYCLES_CIRCULAR, CONN_IP, CONN_CIRCULAR_KG),
    ("pylon L: 3 x coax", "SMA bulkhead x 3", 0, 3, CONN_CYCLES_SMA, CONN_IP, 3 * CONN_SMA_KG),
    ("pylon R: 3 x coax", "SMA bulkhead x 3", 0, 3, CONN_CYCLES_SMA, CONN_IP, 3 * CONN_SMA_KG),
    ("DOM: feed + CAN", "circular, size 9, 5-pin", 5, 0, CONN_CYCLES_CIRCULAR, CONN_IP, CONN_CIRCULAR_KG),
    ("DOM: coax", "SMA bulkhead", 0, 1, CONN_CYCLES_SMA, CONN_IP, CONN_SMA_KG),
    ("tray: 12S feed from the PDU", f"XT60-class, {FUSE_FEED_A} A fused", 2, 0, CONN_CYCLES_CIRCULAR, "IP40 in the pod", CONN_CIRCULAR_KG),
    ("tray: aircraft CAN / EMCON-0 / inhibit / stow", "circular, size 9, 7-pin", 7, 0, CONN_CYCLES_CIRCULAR, "IP40 in the pod", CONN_CIRCULAR_KG),
    ("tray: ground-crew key + weight-on-shoe", "2-pin keyed, lanyard", 2, 0, CONN_CYCLES_CIRCULAR, CONN_IP, CONN_SMA_KG),
]
M_CONNECTORS = sum(c[6] for c in CONNECTORS)
M_CABLES = sum(r["m"] for r in CABLE_RUNS)
M_HARNESS_DELTA = M_CABLES + M_CONNECTORS
X_HARNESS_DELTA_PAY = sum(r["m"] * r["x"] for r in CABLE_RUNS) / M_CABLES
DELTA_HARNESS_ROW = M_HARNESS_DELTA - HARN_ROW[1]
L_CABLE_TOTAL = sum(r["L"] * r["n"] for r in CABLE_RUNS)
COAX_LOSS_POD_DB = [r["loss_db"] for r in CABLE_RUNS if r["kind"] == "coax" and "pod_L" in r["name"]][0]
COAX_LOSS_DOM_DB = [r["loss_db"] for r in CABLE_RUNS if r["kind"] == "coax" and "DOM" in r["name"]][0]
N_INTERFACES = len(CONNECTORS)
# the 26E's payload connectors, for the DELTA: the loom runs sys26e lists to the
# turret, the Starlink, the two pods and the dome (two ends each)
N_INTERFACES_26E = sum(1 for r in sys26e.HARNESS_RUNS if r[2] in ("gimbal", "starlink", "mast_L", "mast_R", "dome"))
M_COAX_26E = sum(r["m"] for r in sys26e.HARNESS if r["kind"] == "coax")

# ═══════════════════════════════════ 1f. PAYLOAD_ITEMS — the rows, with stations
PAYLOAD_ITEMS = [
    # (name, kg, x, y, z, basis)
    ("SDR core: SoM + carrier", M_SOM_CARRIER, X_TRAY, 0.0, Z_TRAY, "class build-up, section 1a"),
    ("SDR core: C2 chain", M_C2_CHAIN, X_TRAY, 0.0, Z_TRAY, "class build-up"),
    ("SDR core: power conditioning", M_CONVERTERS, X_TRAY, 0.0, Z_TRAY, f"sized on {P_CONV_RATED_W:.0f} W"),
    ("SDR core: heatsink + duct", M_HEATSINK_DUCT, X_TRAY, 0.0, Z_TRAY, "class; `install` replaces"),
    ("SDR core: enclosure + tray plate", M_ENCLOSURE + M_TRAY_PLATE, X_TRAY, 0.0, Z_TRAY, "geometry at RHO_AL"),
    ("mast-gimbal LRU, left (adjudicated)", M_GIMBAL_LRU, pd26e.X_MAST_GIMBAL, -pd26e.Y_MAST_GIMBAL, MAST_ROW[3],
     f"build-up {M_GIMBAL_LRU_BUILD:.3f} + {LRU_GROWTH_ALLOW:.0%}"),
    ("mast-gimbal LRU, right (adjudicated)", M_GIMBAL_LRU, pd26e.X_MAST_GIMBAL, pd26e.Y_MAST_GIMBAL, MAST_ROW[3],
     f"build-up {M_GIMBAL_LRU_BUILD:.3f} + {LRU_GROWTH_ALLOW:.0%}"),
    ("DOM LRU (adjudicated)", M_DOM_LRU, pd26e.X_DOME, 0.0, DOM_ROW[3], f"build-up {M_DOM_LRU_BUILD:.3f} + {LRU_GROWTH_ALLOW:.0%}"),
    ("turret-well closure panel", M_WELL_CLOSURE, pd.X_WELL_CLOSURE, 0.0, pd.Z_WELL_CLOSURE, "pod laminate over the aperture"),
    ("coax + CAN + feed harness delta (cables)", M_CABLES, X_HARNESS_DELTA_PAY, 0.0, 0.0, "run by run, section 5"),
    ("payload connectors", M_CONNECTORS, X_HARNESS_DELTA_PAY, 0.0, 0.0, "class, section 5"),
]
M_PAYLOAD_LE = sum(r[1] for r in PAYLOAD_ITEMS)
X_PAYLOAD_LE = sum(r[1] * r[2] for r in PAYLOAD_ITEMS) / M_PAYLOAD_LE
M_PAYLOAD_PD = CORE_ROW[1] + MAST_ROW[1] + DOM_ROW[1] + PANEL_ROW[1] + HARN_ROW[1]    # the layer-1 rows replaced
DELTA_PAYLOAD_TOTAL = M_PAYLOAD_LE - M_PAYLOAD_PD
M_PAYLOAD_26E = pd26e.PAYLOAD_SET_MASS + pd26e.STARLINK_MOUNT_MASS + pd26e.STARLINK_DCDC_MASS + M_COAX_26E
MASS_DELTAS = [
    # (pd.MASS_ITEMS row, pd basis, pd kg, this file kg, delta)
    (CORE_ROW[0], pd.MASS_BASIS[CORE_ROW[0]], CORE_ROW[1], M_SDR_CORE, DELTA_SDR_CORE),
    (MAST_ROW[0], pd.MASS_BASIS[MAST_ROW[0]], MAST_ROW[1], N_GIMBALS * M_GIMBAL_LRU, DELTA_GIMBAL_ROW),
    (DOM_ROW[0], pd.MASS_BASIS[DOM_ROW[0]], DOM_ROW[1], M_DOM_LRU, DELTA_DOM_ROW),
    (PANEL_ROW[0], pd.MASS_BASIS[PANEL_ROW[0]], PANEL_ROW[1], M_WELL_CLOSURE, DELTA_PANEL_ROW),
    (HARN_ROW[0], pd.MASS_BASIS[HARN_ROW[0]], HARN_ROW[1], M_HARNESS_DELTA, DELTA_HARNESS_ROW),
]
# what the deltas do to the balance, by layer 1's own statement: the rows replaced
# at the rows' own stations (the gimbal/DOM/panel stations are the frame's)
X_CG_PAY = (pd.X_CG * MTOW + DELTA_SDR_CORE * X_TRAY + DELTA_GIMBAL_ROW * pd26e.X_MAST_GIMBAL
            + DELTA_DOM_ROW * pd26e.X_DOME + DELTA_PANEL_ROW * pd.X_WELL_CLOSURE
            + DELTA_HARNESS_ROW * X_HARNESS_DELTA_PAY) / (MTOW + DELTA_PAYLOAD_TOTAL)
MTOW_PAY = MTOW + DELTA_PAYLOAD_TOTAL               # what `mass` will compose (not bound as MTOW)
SM_AFT_PAY = pd.X_NP - pd.cg_frac(X_CG_PAY)         # on the full set — `mass` runs every fit
DSM_PAY = SM_AFT_PAY - (pd.X_NP - pd.cg_frac(pd.X_CG))
# the mass-matched closure (D2/D4) holds MTOW at the 26E's: every gram this file adds
# must come out of the forward strings, which are energy. Priced in strings and hours:
M_STRING = pd.nose_module(1)["m"]                   # kg per forward 12S string
E_STRING_WH = pd.nose_module(1)["E_usable"]         # Wh usable per string
STRINGS_TO_SHED = DELTA_PAYLOAD_TOTAL / M_STRING    # strings' worth of the delta (fractional)
OVER_26E_KG = MTOW_PAY - pd26e.MTOW                 # kg over the 26E's launch mass (mass-matched gate)
OVER_CEILING_KG = MTOW_PAY - pd.M_LAUNCH_CEILING    # kg over the launcher's corner ceiling
DP_NOSE_PAY = max(0, pd.DP_NOSE - math.ceil(max(0.0, OVER_26E_KG) / M_STRING))   # strings left at the 26E mass
E_USABLE_PAY_WH = pd.E_USABLE_WH - (pd.DP_NOSE - DP_NOSE_PAY) * E_STRING_WH
DT_STATION_PAY_H = pd.T_ONSTATION * (E_USABLE_PAY_WH / pd.E_USABLE_WH - 1)     # h, first-order (station energy ~ pack)
MASS_MATCH_HOLDS = OVER_26E_KG <= 0.0

# ═══════════════════════════ 6. COEXISTENCE with the aircraft's own GNSS and C2
F_GNSS_L1_HZ = 1575.42e6     # Hz, GPS L1 / Galileo E1 — IS-GPS-200 (CITED standard)
F_C2_HZ = sys26e.F_C2_HZ     # the aircraft's own C2 band, the frozen `sys` figure
P_GNSS_OOB_MAX_DBM = -30.0   # dBm at the GNSS port: active-antenna LNA 1 dB compression — class figure (ASSUMED)
P_GNSS_INBAND_MAX_DBM = -110.0   # dBm continuous wave in-band at the port before C/A-code desense — class figure (ASSUMED)
P_C2_BLOCK_MAX_DBM = -20.0   # dBm out-of-band at the C2 receiver port before blocking — GFSK class figure (ASSUMED)
P_TX_MAST_PEAK_DBM = 10 * math.log10(P_RF_MAST_W * 1000)     # 40 dBm, F.7A's 10 W conducted (CITED)
P_C2_SENS_DBM = sys26e.sensitivity_dbm()                       # the frozen C2 radio's sensitivity (sys26e)


def separation(a, b):
    xa, ya, za = STATIONS[a]
    xb, yb, zb = STATIONS[b]
    return math.sqrt((xb - xa) ** 2 + (yb - ya) ** 2 + (zb - za) ** 2)


D_GNSS_POD = separation("gnss", "pod_L")
D_GNSS_DOM = separation("gnss", "dom")
D_POD_DOM = separation("pod_L", "dom")
D_POD_POD = separation("pod_L", "pod_R")
# the AIRFRAME's coupling path: free space between isotropic reference points at the
# RECEIVER's band, at the geometric separation — sys26e.fspl_db, the frozen function
FSPL_GNSS_POD_DB = sys26e.fspl_db(D_GNSS_POD, F_GNSS_L1_HZ)
FSPL_GNSS_DOM_DB = sys26e.fspl_db(D_GNSS_DOM, F_GNSS_L1_HZ)
FSPL_C2_POD_DOM_DB = sys26e.fspl_db(D_POD_DOM, F_C2_HZ)
FSPL_C2_POD_POD_DB = sys26e.fspl_db(D_POD_POD, F_C2_HZ)
# the isolation the airframe REQUIRES port to port (emitter port to receiver port):
ISOLATION_REQ_GNSS_DB = P_TX_MAST_PEAK_DBM - P_GNSS_OOB_MAX_DBM     # fundamental, out of the GNSS band
ISOLATION_REQ_C2_DB = P_TX_MAST_PEAK_DBM - P_C2_BLOCK_MAX_DBM       # fundamental, at the C2 receiver
ISOLATION_REQ_DB = max(ISOLATION_REQ_GNSS_DB, ISOLATION_REQ_C2_DB)  # the governing figure, EXPORT
# what the path gives at the nearest emitter, and what the airframe's own filter must add
FILTER_REQ_GNSS_DB = max(0.0, ISOLATION_REQ_GNSS_DB - FSPL_GNSS_POD_DB)
FILTER_REQ_C2_DB = max(0.0, ISOLATION_REQ_C2_DB - FSPL_C2_POD_DOM_DB)
# the level the payload may NOT exceed IN the GNSS band at its own port (the number
# handed to the integrator; the payload's actual level is theirs):
P_OOB_AT_L1_MAX_DBM = P_GNSS_INBAND_MAX_DBM + FSPL_GNSS_POD_DB
# the airframe's own receiver protection: stated class parts
RX_PROTECTION = [
    # (receiver, part class, insertion loss dB, rejection dB outside its band, kg)
    ("GNSS L1/E1 (FC)", "SAW band-pass pre-filter + PIN limiter at the antenna LNA input", 1.2, 40.0, 0.007),
    (f"C2 radio ({F_C2_HZ/1e6:.0f} MHz)", "SAW band-pass + PIN limiter at the receiver port", 2.5, 30.0, 0.009),
]
M_RX_PROTECTION = sum(r[4] for r in RX_PROTECTION)
GNSS_FILTER_OK = RX_PROTECTION[0][3] >= FILTER_REQ_GNSS_DB
C2_FILTER_OK = RX_PROTECTION[1][3] >= FILTER_REQ_C2_DB
MARGIN_GNSS_DB = FSPL_GNSS_POD_DB + RX_PROTECTION[0][3] - ISOLATION_REQ_GNSS_DB
MARGIN_C2_DB = FSPL_C2_POD_DOM_DB + RX_PROTECTION[1][3] - ISOLATION_REQ_C2_DB
C2_SENS_LOSS_DB = RX_PROTECTION[1][2]        # the filter's insertion loss comes straight off the C2 sensitivity
# the mast coax runs' loss is a cable property handed over, not a link figure

# ═══════════════════════════════════════════════ 7. HARDWARE INTERLOCKS
RELAY_COIL_W = 0.45          # W, a 30 A DC contactor's coil held — class figure
SENSOR_W = 0.05              # W, a thermistor/divider chain — class figure
ENCODER_STOW_W = 0.10        # W, the stow-position switch logic per gimbal — class figure
STOW_TOL_DEG = 2.0           # deg, el 0 / az aft stow window — ASSUMED
INTERLOCKS = [
    # (name, sensor, threshold, action, fail-safe state, W)
    ("TX inhibit on the ground / launcher", "weight-on-shoe microswitch AND ground-crew key",
     "shoe loaded OR key out", "PA rail contactor open (hardware, in series with EMCON-0)",
     "open = no PA supply", SENSOR_W),
    ("EMCON-0 hard line", "FC discrete, pulled to inhibit by default",
     "line asserted", "PA rail contactor open by relay, not software; SDR keeps receiving",
     "open = no PA supply", RELAY_COIL_W),
    ("PA over-temperature", "thermistor on each PA case (pods, DOM, C2 PA)",
     f"{T_PA_CASE_LIMIT_C:.0f} C case (install's junction policy)", "that chain's PA rail dropped",
     "open above threshold; latched until reset on the ground", 4 * SENSOR_W),
    ("pack under-voltage", "payload feed voltage at the converter input",
     f"< {V_BUS_CUT_SOFT:.1f} V (the pack's soft cut) for 1 s", "PA rails dropped; core stays up on the bus",
     "open below threshold", SENSOR_W),
    ("gimbal stow before deployment", f"stow switch per gimbal: az aft, el 0 +/-{STOW_TOL_DEG:.0f} deg",
     "recovery armed AND not stowed", "stow commanded on the CAN line; recovery release waits for both stow lines (R-SD-LE-11)",
     "release inhibited until stowed; override by the crew key", N_GIMBALS * ENCODER_STOW_W),
    ("ground RF-off distance", "crew procedure (ops)", "ops's figure, from the CITED emitter power only",
     "no radiation with the key out", "key out on the ground", 0.0),
]
P_INTERLOCKS_W = sum(i[5] for i in INTERLOCKS)
INTERLOCKS_IN_IDLE_BUDGET = P_INTERLOCKS_W <= P_CONV_IDLE_W

# ═══════════════════════════════════════════════ 8. DELTA AGAINST THE 26E
P_PAYLOAD_26E_W = pd.HOTEL_REMOVED_W + _RX_SUITE_W + _DOM_STANDBY_W   # the 26E's payload hotel, live
DELTA_ROWS = [
    ("payload mass, kg", M_PAYLOAD_26E, M_PAYLOAD_LE, "turret + Starlink out; core, panel, LRUs, coax in"),
    ("payload power at the design station, W", P_PAYLOAD_26E_W, P_PAYLOAD_BY_MODE[MODE_DESIGN], "EMCON-2 vs camera + sat"),
    ("payload heat at the design station, W", P_PAYLOAD_26E_W, HEAT_BY_MODE[MODE_DESIGN]["total"], "less the RF radiated"),
    ("payload peak power, W", pd.HOTEL_REMOVED_W + _RX_SUITE_W + _DOM_STANDBY_W + pd26e.CRYO_COOLDOWN_W
     - next(w for n_, w, _s in pd26e.HOTEL_ITEMS if "cryocooler" in n_),
     P_PAYLOAD_BY_MODE[MODE_SURGE], "cryo cool-down vs EMCON-3"),
    ("payload cable mass, kg", M_COAX_26E, M_CABLES, "RG-316 C2 coax vs 7 LMR-200 + feeds"),
    ("payload interfaces (connector pairs)", float(N_INTERFACES_26E), float(N_INTERFACES), "sys26e runs vs CONNECTORS"),
    ("payload heat in the pod nose, W", pd.HOTEL_REMOVED_W - next(w for n_, w, _s in pd26e.HOTEL_ITEMS if "Starlink" in n_),
     HEAT_BY_MODE[MODE_DESIGN]["tray"], "turret/cryo vs the tray"),
]

# ═══════════════════════════════════════════════ 9. REQUIREMENTS R-pay-LE-n
REQUIREMENTS = [
    ("R-pay-LE-1", f"Delivered SDR tray (core + enclosure + sink) <= {M_SDR_CORE:.3f} kg, weighed; CG within 10 mm of "
                   f"x {X_TRAY:.3f} m. Each mast-gimbal LRU <= {M_GIMBAL_LRU:.3f} kg and the DOM <= {M_DOM_LRU:.3f} kg, "
                   f"weighed; otherwise `mass` re-runs R-LE-CG."),
    ("R-pay-LE-2", f"Measured electrical input at the 12S bus per mode within 10 % of POWER_BY_MODE: "
                   f"{POWER_BY_MODE[MODE_SILENT]:.1f} / {POWER_BY_MODE[MODE_DESIGN]:.1f} / {POWER_BY_MODE[MODE_SURGE]:.1f} W "
                   f"(silent / design / surge); the F.7A 35 % read as bus-to-RF — if PA-only, the surge is "
                   f"+{P_CONV_PROP_SURGE_W:.1f} W and `pd.hotel_w` is re-issued."),
    ("R-pay-LE-3", f"Tray heat at EMCON-2 <= {HEAT_BY_MODE[MODE_DESIGN]['tray']:.1f} W steady, surge "
                   f"{HEAT_BY_MODE[MODE_SURGE]['tray']:.1f} W for {T_SURGE_S:.0f} s ({E_SURGE_TRAY_WH:.2f} Wh); each pod "
                   f"{HEAT_BY_MODE[MODE_DESIGN]['pod_each']:.1f} W / {HEAT_BY_MODE[MODE_SURGE]['pod_each']:.1f} W; DOM "
                   f"{HEAT_BY_MODE[MODE_DESIGN]['dom']:.1f} / {HEAT_BY_MODE[MODE_SURGE]['dom']:.1f} W. `install` holds the PA "
                   f"case <= {T_PA_CASE_LIMIT_C:.0f} C at +{pd26e.T_AMB_MAX:.0f} C ground."),
    ("R-pay-LE-4", f"Converter soft-start holds inrush <= {INRUSH_LIMIT_A:.1f} A at the feed (t_ss >= {T_SOFTSTART_S*1000:.0f} ms "
                   f"on {C_IN_PAYLOAD_F*1e6:.0f} uF); feed fuse {FUSE_FEED_A} A, pylon fuses {FUSE_PYLON_A} A; ripple injected "
                   f"<= {RIPPLE_LIMIT_V:.2f} V pk-pk at the PDU."),
    ("R-pay-LE-5", f"Isolation mast port -> GNSS port >= {ISOLATION_REQ_GNSS_DB:.0f} dB at the fundamental and "
                   f"-> C2 port >= {ISOLATION_REQ_C2_DB:.0f} dB; the path gives {FSPL_GNSS_POD_DB:.1f} / {FSPL_C2_POD_DOM_DB:.1f} dB "
                   f"at {D_GNSS_POD:.2f} / {D_POD_DOM:.2f} m, the airframe's filters add {RX_PROTECTION[0][3]:.0f} / "
                   f"{RX_PROTECTION[1][3]:.0f} dB: margin {MARGIN_GNSS_DB:+.1f} / {MARGIN_C2_DB:+.1f} dB. Tested with a "
                   f"{P_TX_MAST_PEAK_DBM:.0f} dBm source at the mast port (`mfg` ATP PAY-)."),
    ("R-pay-LE-6", f"The payload's in-band level at {F_GNSS_L1_HZ/1e6:.2f} MHz at its own port <= {P_OOB_AT_L1_MAX_DBM:.0f} dBm "
                   f"(integrator's measurement replaces the ASSUMED {P_GNSS_INBAND_MAX_DBM:.0f} dBm desense class)."),
    ("R-pay-LE-7", f"Interlock function test: every line in INTERLOCKS opens the PA contactor within 100 ms; EMCON-0 and "
                   f"the key remove supply with the software held in TX; stow lines inhibit release outside "
                   f"+/-{STOW_TOL_DEG:.0f} deg. Total interlock draw {P_INTERLOCKS_W:.2f} W inside the {P_CONV_IDLE_W:.0f} W idle."),
    ("R-pay-LE-8", f"Mast-gimbal LRU CG inside GIMBAL_CG_BOX: <= {Z_DROP_MAX_QUAL*1000:.0f} mm below the pad "
                   f"(layout {sd.PYLON_DROP*1000:.0f}), <= {X_OFFSET_MAX_QUAL*1000:.0f} mm fore/aft and sideways of the pad "
                   f"centre, at <= {M_GIMBAL_LRU:.3f} kg; outside it `lam` re-qualifies the pad."),
    ("R-pay-LE-9", f"Coax runs: {N_GIMBALS*N_MASTS_PER_GIMBAL + 1} x {COAX_CLASS}, {COAX_LOSS_POD_DB:.2f} dB per pod run and "
                   f"{COAX_LOSS_DOM_DB:.2f} dB to the DOM at {COAX_RUN_F_HZ/1e6:.0f} MHz (cable property), bend radius >= "
                   f"{COAX_BEND_R_M*1000:.0f} mm; harness delta {M_HARNESS_DELTA:.3f} kg weighed within 5 %."),
    ("R-pay-LE-10", f"`mass` re-runs R-LE-CG with these rows: {DELTA_PAYLOAD_TOTAL:+.3f} kg on the statement is "
                    f"{STRINGS_TO_SHED:+.2f} forward strings; at the 26E's {pd26e.MTOW:.2f} kg mass match "
                    f"{DP_NOSE_PAY} of {pd.DP_NOSE} strings remain ({E_USABLE_PAY_WH:,.0f} Wh, {DT_STATION_PAY_H*60:+.0f} min first order). "
                    f"The digital-pod loom ({DELTA_CABLES_DIGITAL:+.3f} kg) and a 1 mm enclosure "
                    f"({M_ENCLOSURE_1MM - (M_ENCLOSURE - GASKET_KG):+.3f} kg) are the two levers."),
]

# ═══════════════════════════════════════════════════════════════ REPORTS


def _hr(ch="="):
    print(ch * W)


def mass_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3 `pay`: THE RF PAYLOAD AS A PHYSICAL SUBSYSTEM (the `ew` of layers 1-2, D7)")
    _hr()
    print()
    print("1. MASS, ROW BY ROW — the layer-1 ASSUMED rows rebuilt from class parts (datum pod nose, x aft, z up)")
    print(f"  1a SDR CORE on the forward tray at x {X_TRAY:.2f} m, z {Z_TRAY:+.2f} m")
    print(f"  {'row':<56}{'kg':>7}   basis")
    for n_, m, b in SDR_CORE_ITEMS:
        print(f"  {n_[:56]:<56}{m:7.3f}   {b}")
    print(f"  {'SDR CORE':<56}{M_SDR_CORE:7.3f}   layer 1 ASSUMED {M_SDR_CORE_PD:.3f} -> {DELTA_SDR_CORE:+.3f} kg")
    print()
    print(f"  1b MAST-GIMBAL LRU, per side (F.7A {M_GIMBAL_F7A*1000:.0f} g; frame {M_GIMBAL_FRAME:.2f} kg)")
    for n_, m, b in GIMBAL_LRU_ITEMS:
        print(f"  {n_[:56]:<56}{m:7.3f}   {b}")
    print(f"  {'build-up':<56}{M_GIMBAL_LRU_BUILD:7.3f}")
    print(f"  {'ADJUDICATED (build-up + ' + format(LRU_GROWTH_ALLOW, '.0%') + ' allowance)':<56}{M_GIMBAL_LRU:7.3f}")
    say(f"{GIMBAL_VERDICT}; row 'mast gimbals (2)' {MAST_ROW[1]:.2f} -> {N_GIMBALS*M_GIMBAL_LRU:.3f} kg "
        f"({DELTA_GIMBAL_ROW:+.3f}); F.7A's {M_GIMBAL_F7A*1000:.0f} g against the {M_GIMBAL_LRU_BUILD*1000:.0f} g build-up "
        f"({M_GIMBAL_LRU_BUILD/M_GIMBAL_F7A-1:+.1%}).", indent=4)
    print()
    print(f"  1c DOM (F.7A {pd.M_DOME_F7A*1000:.0f} g 'element + SDR + base'; frame {pd.M_DOME:.2f} kg)")
    for n_, m, b in DOM_LRU_ITEMS:
        print(f"  {n_[:56]:<56}{m:7.3f}   {b}")
    print(f"  {'build-up':<56}{M_DOM_LRU_BUILD:7.3f}")
    print(f"  {'ADJUDICATED':<56}{M_DOM_LRU:7.3f}")
    say(f"{DOM_VERDICT}; row 'dorsal dome mast' {DOM_ROW[1]:.2f} -> {M_DOM_LRU:.3f} kg ({DELTA_DOM_ROW:+.3f}). "
        f"F.7A's {pd.M_DOME_F7A*1000:.0f} g omits the radome and the base.", indent=4)
    print()
    print(f"  1d CLOSURE PANEL: the pod's own laid laminate ({lam26e.POD_CAND[0]} ply/face on {lam26e.POD_CAND[1]*1000:.0f} mm core, "
          f"{PANEL_AREAL:.2f} kg/m^2 painted) over {sd.A_PANEL_APERTURE:.4f} m^2 + {A_PANEL_FLANGE:.4f} m^2 flange")
    print(f"  {'skin':<30}{M_PANEL_SKIN:7.3f}   {'bond':<10}{M_PANEL_BOND:7.3f}   {'frame ring':<12}{M_PANEL_RING:7.3f}   "
          f"{'fasteners':<10}{M_PANEL_FASTENERS:7.3f}   PANEL {M_WELL_CLOSURE:.3f} kg (layer 1 {PANEL_ROW[1]:.2f}, {DELTA_PANEL_ROW:+.3f})")
    print()
    print(f"  1e HARNESS DELTA: cables {M_CABLES:.3f} + connectors {M_CONNECTORS:.3f} = {M_HARNESS_DELTA:.3f} kg at x "
          f"{X_HARNESS_DELTA_PAY:.2f} m (layer 1 {HARN_ROW[1]:.2f}, {DELTA_HARNESS_ROW:+.3f}) — section 5")
    print()
    print(f"  PAYLOAD_ITEMS (EXPORT) — every row with its station:")
    print(f"  {'item':<38}{'kg':>7}{'x m':>8}{'y m':>8}{'z m':>8}   basis")
    for n_, m, x, y, z, b in PAYLOAD_ITEMS:
        print(f"  {n_[:38]:<38}{m:7.3f}{x:8.3f}{y:8.3f}{z:8.3f}   {b[:22]}")
    print(f"  {'PAYLOAD, this file':<38}{M_PAYLOAD_LE:7.3f}{X_PAYLOAD_LE:8.3f}")
    print(f"  {'the five layer-1 rows it replaces':<38}{M_PAYLOAD_PD:7.3f}   -> {DELTA_PAYLOAD_TOTAL:+.3f} kg")
    print()
    print(f"  MASS DELTAS AGAINST pd.MASS_ITEMS (row, pd.MASS_BASIS, pd kg, pay kg, delta):")
    for row, basis, a, b, d in MASS_DELTAS:
        print(f"    {row[:36]:<38}{basis[:30]:<31}{a:7.3f}{b:8.3f}{d:+8.3f}")
    say(f"On layer 1's statement the deltas move the full-set CG to {pd.cg_frac(X_CG_PAY):.2%} MAC "
        f"({pd.cg_frac(pd.X_CG):.2%} published) and the aft margin by {DSM_PAY:+.2%} to {SM_AFT_PAY:.2%} at "
        f"{MTOW_PAY:.3f} kg; `mass` composes every fit and re-runs R-LE-CG. MTOW is NOT re-bound here.")
    say(f"WHAT IT COSTS THE AIRCRAFT: the closure is mass-matched to the 26E's {pd26e.MTOW:.3f} kg (D2/D4) with "
        f"{pd.DP_NOSE} forward strings of {M_STRING:.3f} kg / {E_STRING_WH:.0f} Wh each. The payload grows "
        f"{DELTA_PAYLOAD_TOTAL:+.3f} kg = {STRINGS_TO_SHED:+.2f} strings; {MTOW_PAY:.3f} kg is {OVER_26E_KG:+.3f} kg "
        f"against the 26E's mass and {OVER_CEILING_KG:+.3f} kg against the launcher ceiling {pd.M_LAUNCH_CEILING:.3f}. "
        f"{'The mass match HOLDS.' if MASS_MATCH_HOLDS else 'The mass match is BROKEN: ' + str(pd.DP_NOSE - DP_NOSE_PAY) + ' forward string(s) come out (' + format(DP_NOSE_PAY) + ' remain), ' + format(E_USABLE_PAY_WH, ',.0f') + ' Wh usable, ' + format(DT_STATION_PAY_H * 60, '+.0f') + ' min of station, first order.'} "
        f"`mass` re-runs the closure (R-pay-LE-10).")
    say(f"The enclosure governs the core: a {T_BOX_M*1000:.0f} mm shell is {M_ENCLOSURE - GASKET_KG:.3f} kg; at 1 mm it would be "
        f"{M_ENCLOSURE_1MM:.3f} kg ({M_ENCLOSURE_1MM - (M_ENCLOSURE - GASKET_KG):+.3f}); "
        f"`install` decides against the crash case and the EMI need. The harness is governed by seven coax of "
        f"{COAX_LMR_KG_M*1000:.0f} g/m over {run_length('tray', 'pod_L'):.2f} m routed runs; with F.7A's SDR front-end IN "
        f"each mast LRU the pod link is digital and the cables fall to {M_CABLES_DIGITAL:.3f} kg "
        f"({DELTA_CABLES_DIGITAL:+.3f}) — priced, not flown (the brief's coax-per-mast is flown).")


def power_report():
    print()
    _hr()
    print("2. ELECTRICAL POWER AT THE 12S BUS, PER EMCON MODE — layer 1's decomposition, item by item")
    _hr()
    print(f"  {'term (W at the 12S bus)':<49}" + "".join(f"{MODE_TAG[m]:>9}" for m in MODES))
    labels = [l for l, _w in power_decomposition(MODE_DESIGN)]
    for i, lbl in enumerate(labels):
        vals = [power_decomposition(m)[i][1] for m in MODES]
        lbl_short = lbl if "transmit" not in lbl else f"transmit chains: n x W/mast x duty ({ETA_WALL_RF_F7A:.0%} wall-RF)"
        print(f"  {lbl_short[:49]:<49}" + "".join(f"{v:9.2f}" for v in vals))
    print(f"  {'POWER_BY_MODE':<49}" + "".join(f"{POWER_BY_MODE[m]:9.2f}" for m in MODES))
    print(f"  {'pd.hotel_w(mode)':<49}" + "".join(f"{pd.hotel_w(m):9.2f}" for m in MODES))
    print(f"  {'payload share (core, chains, servos)':<49}" + "".join(f"{P_PAYLOAD_BY_MODE[m]:9.2f}" for m in MODES))
    print(f"  {'cold corner, heaters on':<49}" + "".join(f"{POWER_BY_MODE_COLD[m]:9.2f}" for m in MODES))
    print(f"  {'PA-rail converter efficiency at the load':<49}" + "".join(f"{CONV_CURVE[m]:9.3f}" for m in MODES))
    say(f"Rails: {V_PA_RAIL:.0f} V (PA, servos) at {ETA_RAIL_PA:.2f}, {V_CORE_RAIL:.0f} V (core, receive) at "
        f"{ETA_RAIL_CORE:.2f}, 5 V at {ETA_RAIL_LOGIC:.2f} — the frozen sys26e.RAILS classes. The converter curve is a "
        f"fixed idle ({P_CONV_IDLE_W:.0f} W, layer 1's budget) plus a proportional loss at the rated efficiency. "
        f"F.7A's {ETA_WALL_RF_F7A:.0%} is read as BUS-to-RF; if it is PA-only the bus draws a further "
        f"{P_CONV_PROP_DESIGN_W:.1f} W at EMCON-2 and {P_CONV_PROP_SURGE_W:.1f} W at EMCON-3 (R-pay-LE-2 measures which).")
    print()
    say(f"CURRENTS AND PROTECTION: payload feed {I_FEED_DESIGN_A:.2f} A at {V_BUS_NOM:.1f} V (design), "
        f"{I_FEED_PEAK_A:.2f} A at the {V_BUS_CUT_SOFT:.0f} V soft cut (surge) -> fuse {FUSE_FEED_A} A ({FUSE_RULE:.2f} x, "
        f"install's rule); each pylon connector {I_PYLON_PEAK_A:.2f} A at {V_PA_RAIL:.0f} V -> fuse {FUSE_PYLON_A} A. "
        f"Mode step EMCON-2 -> 3: {DI_STEP_SURGE_A:+.2f} A, pack sag {DV_SAG_STEP_V:.3f} V on R_pack "
        f"{pd.PACK['R_pack']*1000:.1f} mohm. Bulk input capacitance {C_IN_PAYLOAD_F*1e6:.0f} uF holds {E_CAP_J:.2f} J at "
        f"{V_BUS_MAX:.1f} V; INRUSH_LIMIT_A {INRUSH_LIMIT_A:.1f} A ({INRUSH_FACTOR:.0f} x the surge current) needs a "
        f"soft-start of >= {T_SOFTSTART_S*1000:.0f} ms. Ripple injected on the bus <= {RIPPLE_LIMIT_V:.2f} V pk-pk.")


def heat_report():
    print()
    _hr()
    print("3. HEAT — electrical minus radiated, split tray / pylon pod / DOM (the ONE use of the RF figure)")
    _hr()
    print(f"  {'mode':<18}{'elec W':>8}{'RF W':>7}{'tray W':>8}{'pod W':>7}{'DOM W':>7}{'total W':>9}   note")
    for m in MODES:
        h = HEAT_BY_MODE[m]
        print(f"  {m:<18}{h['electrical']:8.2f}{h['radiated']:7.2f}{h['tray']:8.2f}{h['pod_each']:7.2f}{h['dom']:7.2f}"
              f"{h['total']:9.2f}   {EMCON[m][3][:28]}")
    hc = HEAT_BY_MODE_COLD[MODE_DESIGN]
    print(f"  {'EMCON-2, cold corner':<18}{hc['electrical']:8.2f}{hc['radiated']:7.2f}{hc['tray']:8.2f}{hc['pod_each']:7.2f}"
          f"{hc['dom']:7.2f}{hc['total']:9.2f}   + {pd.P_CLUSTER_HEATERS_W:.0f} W heaters (F.7A), all heat")
    say(f"Radiated: n masts x {P_RF_MAST_W:.0f} W x duty (EMCON-1: {pd.EMCON1_RF_W:.0f} W) — CITED F.7A. The transmit "
        f"chain draws {pd.P_MAST_ELEC_W:.2f} W per mast at the bus; {1-ETA_RAIL_PA:.0%} of it is converter loss in the "
        f"TRAY, the rest less the RF is PA heat in the POD (or the DOM for the seventh mast). Receive chains "
        f"({_RX_SUITE_W:.0f} W, the 26E suite) and servos sit in the pods; DOM standby {_DOM_STANDBY_W:.0f} W in the DOM.")
    say(f"EMCON-3 SURGE for {T_SURGE_S:.0f} s: tray {E_SURGE_TRAY_WH:.2f} Wh, each pod {E_SURGE_POD_WH:.2f} Wh, DOM "
        f"{E_SURGE_DOM_WH:.2f} Wh, total {E_SURGE_TOTAL_WH:.2f} Wh ({Q_SURGE_ABOVE_DESIGN_W:+.1f} W above the design "
        f"mode). The {M_SINK_ONLY:.3f} kg sink rises {DT_SINK_SURGE_K:.1f} K over the surge from its thermal mass alone "
        f"(c_p {CP_AL_J_KGK:.0f} J/kg K) against a {DT_SINK_SURGE_ALLOW_K:.0f} K allowance: "
        f"{'absorbed' if DT_SINK_SURGE_K <= DT_SINK_SURGE_ALLOW_K else 'NOT absorbed — install must size for the surge'}. "
        f"`install` sets the steady sink temperature at +{pd26e.T_AMB_MAX:.0f} C and the PA case limit is "
        f"{T_PA_CASE_LIMIT_C:.0f} C (the frame's junction policy).")


def mounting_report():
    print()
    _hr()
    print("4. MOUNTING INTERFACES — stations, fastening, the loads layer 2 hands over, drawing numbers for `mfg`")
    _hr()
    for name, dwg, station, fastening, loads, owner in MOUNTS:
        print(f"  {dwg}  {name}  [{owner}]")
        say(station, indent=6)
        say(fastening, indent=6)
        say("loads: " + loads, indent=6)
    print(f"  VIBRATION / SHOCK ENVIRONMENT handed to the integrator:")
    for name, v, unit in VIBRATION_ENV:
        print(f"    {name:<52}{v:9.3f}  {unit}")
    print()
    say(f"GIMBAL_CG_BOX (EXPORT): at the adjudicated {M_GIMBAL_LRU:.3f} kg the pad's qualified crash moment "
        f"{sd.M_PYLON_DROP_CRASH:.2f} Nm (R-SD-LE-2) allows the LRU CG {Z_DROP_MAX_QUAL*1000:.0f} mm below the pad "
        f"(layout {sd.PYLON_DROP*1000:.0f} mm: {'inside' if CG_BOX_HOLDS_LAYOUT else 'OUTSIDE'}) and "
        f"{X_OFFSET_MAX_QUAL*1000:.0f} mm fore/aft or sideways of the pad centre under {sd.N_CRASH_DOWN_ULT:.2f} g down. "
        f"The bolts themselves reach zero margin only at {Z_DROP_BOLT_ZERO:.2f} m of drop (sd.pylon_bolts): the box is "
        f"set by what `lam` qualifies, not by the fasteners.")


def cable_report():
    print()
    _hr()
    print("5. CABLING AND CONNECTORS — runs from the tray, a stated cable class, the frozen loom's rules")
    _hr()
    print(f"  {'run':<52}{'L m':>6}{'n':>3}{'kg':>7}   gauge / drop / loss")
    for r in CABLE_RUNS:
        extra = (f"AWG {r['awg']}, drop {r['drop']:.1%}, {r['J']:.1f} A/mm^2" if r["kind"] == "power" else
                 f"{r['loss_db']:.2f} dB at {COAX_RUN_F_HZ/1e6:.0f} MHz" if r["kind"] == "coax" else "signal gauge")
        print(f"  {r['name'][:52]:<52}{r['L']:6.2f}{r['n']:3d}{r['m']:7.3f}   {extra}")
    print(f"  {'cables':<52}{L_CABLE_TOTAL:6.1f}{'':>3}{M_CABLES:7.3f}   conductor-metres / kg")
    say(f"Coax class {COAX_CLASS}: {COAX_LMR_KG_M*1000:.0f} g/m, {COAX_LOSS_DB_M:.2f} dB/m at {COAX_RUN_F_HZ/1e6:.0f} MHz (the "
        f"aircraft's own C2 band, a CABLE property — the integrator scales it to F.7A's bands), bend radius "
        f"{COAX_BEND_R_M*1000:.0f} mm. Routing factor {sys26e.ROUTE_FACTOR}, service loops {sys26e.SERVICE_LOOP_M} m each "
        f"end, gauge by sys26e.choose_gauge ({sys26e.DROP_LIMIT_POWER:.0%} drop, {sys26e.J_MAX_A_MM2:.0f} A/mm^2).")
    print(f"  CONNECTORS (EXPORT):")
    print(f"  {'interface':<40}{'class':<24}{'pins':>5}{'coax':>5}{'cycles':>7}  IP          kg")
    for name, cls, pins, coax, cycles, ip, kg in CONNECTORS:
        print(f"  {name[:40]:<40}{cls[:24]:<24}{pins:5d}{coax:5d}{cycles:7d}  {ip[:11]:<12}{kg:.3f}")
    print(f"  {N_INTERFACES} interfaces, {M_CONNECTORS:.3f} kg; HARNESS DELTA {M_HARNESS_DELTA:.3f} kg against layer 1's "
          f"{HARN_ROW[1]:.2f} ({DELTA_HARNESS_ROW:+.3f}); the 26E's payload loom had {N_INTERFACES_26E} runs, "
          f"{M_COAX_26E:.3f} kg of coax.")


def coexistence_report():
    print()
    _hr()
    print("6. COEXISTENCE WITH THE AIRCRAFT'S OWN GNSS AND C2 — the airframe's coupling path and what it requires")
    _hr()
    say(f"GNSS antenna at x {STATIONS['gnss'][0]:.2f} m, z {STATIONS['gnss'][2]:+.2f} m (sys26e.X_GNSS_ANT, dorsal); "
        f"the C2 receiver's antenna is on the mast pods (sys26e's loom). Emitters: the two pods at x "
        f"{pd26e.X_MAST_GIMBAL:.2f} m, y +/-{pd26e.Y_MAST_GIMBAL:.2f} m and the DOM at x {pd26e.X_DOME:.2f} m.")
    print(f"  {'pair':<40}{'sep m':>7}{'band MHz':>10}{'free-space dB':>15}")
    for name, d, f, l in (("GNSS <- nearest pod", D_GNSS_POD, F_GNSS_L1_HZ, FSPL_GNSS_POD_DB),
                          ("GNSS <- DOM", D_GNSS_DOM, F_GNSS_L1_HZ, FSPL_GNSS_DOM_DB),
                          ("C2 on a pod <- DOM", D_POD_DOM, F_C2_HZ, FSPL_C2_POD_DOM_DB),
                          ("C2 on a pod <- other pod", D_POD_POD, F_C2_HZ, FSPL_C2_POD_POD_DB)):
        print(f"  {name:<40}{d:7.2f}{f/1e6:10.2f}{l:15.1f}")
    say(f"The path is free space between isotropic reference points at the RECEIVER's band (sys26e.fspl_db at the "
        f"geometric separation) — the airframe's number. The mast's conducted {P_RF_MAST_W:.0f} W ({P_TX_MAST_PEAK_DBM:.0f} dBm, "
        f"CITED F.7A) against the stated receiver tolerances ({P_GNSS_OOB_MAX_DBM:.0f} dBm at the GNSS LNA, "
        f"{P_C2_BLOCK_MAX_DBM:.0f} dBm at the C2 port, both class figures) sets the isolation the airframe REQUIRES:")
    print(f"  {'ISOLATION_REQ (EXPORT), mast port -> GNSS port':<56}{ISOLATION_REQ_GNSS_DB:8.1f} dB   path {FSPL_GNSS_POD_DB:.1f}, "
          f"filter must add {FILTER_REQ_GNSS_DB:.1f}")
    print(f"  {'ISOLATION_REQ, mast port -> C2 port':<56}{ISOLATION_REQ_C2_DB:8.1f} dB   path {FSPL_C2_POD_DOM_DB:.1f}, "
          f"filter must add {FILTER_REQ_C2_DB:.1f}")
    print(f"  {'governing ISOLATION_REQ_DB':<56}{ISOLATION_REQ_DB:8.1f} dB")
    print(f"  RX_PROTECTION (EXPORT) — what the airframe fits on its OWN receivers:")
    for rx, part, il, rej, kg in RX_PROTECTION:
        print(f"    {rx:<22}{part[:44]:<44}IL {il:.1f} dB, rej {rej:.0f} dB, {kg*1000:.0f} g")
    say(f"Margins with the filters: GNSS {MARGIN_GNSS_DB:+.1f} dB ({'MET' if GNSS_FILTER_OK else 'NOT MET'}), C2 "
        f"{MARGIN_C2_DB:+.1f} dB ({'MET' if C2_FILTER_OK else 'NOT MET'}); the C2 filter costs {C2_SENS_LOSS_DB:.1f} dB of "
        f"the radio's {P_C2_SENS_DBM:.1f} dBm sensitivity (sys26e) — `sys` carries it in the aircraft's own budget. "
        f"IN the GNSS band the payload may not exceed {P_OOB_AT_L1_MAX_DBM:.0f} dBm at its own port "
        f"(desense class {P_GNSS_INBAND_MAX_DBM:.0f} dBm + the path); the payload's actual out-of-band level is the "
        f"INTEGRATOR's number and replaces this requirement's class input. The masts' own bands are F.7A's and are "
        f"not restated here.")


def interlock_report():
    print()
    _hr()
    print("7. HARDWARE SAFETY INTERLOCKS — sensor, threshold, action, fail-safe state, power")
    _hr()
    for name, sensor, thr, action, safe, w in INTERLOCKS:
        print(f"  {name}  ({w:.2f} W)")
        say(f"sensor: {sensor}; threshold: {thr}", indent=6)
        say(f"action: {action}; fail-safe: {safe}", indent=6)
    say(f"Total {P_INTERLOCKS_W:.2f} W, inside the {P_CONV_IDLE_W:.0f} W converter idle layer 1 budgets "
        f"({'yes' if INTERLOCKS_IN_IDLE_BUDGET else 'NO — the hotel grows'}). EMCON-0 is a relay in the PA supply, not "
        f"a software state: with the line asserted no PA has supply, whatever the SDR commands.")


def delta_report():
    print()
    _hr()
    print("8. DELTA AGAINST THE 26E — 26E live from the frozen layers, 26E-LE from this file")
    _hr()
    print(f"  {'quantity':<44}{'26E':>10}{'26E-LE':>10}{'delta':>10}   cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name:<44}{a:10.2f}{b:10.2f}{b-a:+10.2f}   {cause}")


def findings_report():
    print()
    _hr()
    print("PARENT-API FINDING")
    _hr()
    say("fischer26e_sys.run_length / size_run bind sys26e.STATIONS (the 26E's PDU, turret, Starlink, pods, dome) "
        "and have no station argument; the 26E-LE's runs start at the SDR tray (pd.X_SDR_CORE), which the frozen "
        "table does not hold. Rebuilt here as run_length() on this file's STATIONS and power_run_mass() from "
        "sys26e.choose_gauge, awg_area_mm2, DENS_CU, INSUL_MASS_FACTOR, SLEEVE_FACTOR — the same arithmetic on "
        "new endpoints. The pods' and DOM's stations are the frame's; the GNSS and PDU stations are sys26e's.")
    say("fischer26e_sys.c2_budget binds P_C2_TX_DBM (1 W) and the 26E's mast figures; the 26E-LE's own C2 chain is "
        "pd.LINK_TX_RF_W (0.5 W, F.7LE). Not wrapped here: the aircraft's own link budget is `sys`'s (D7).")
    say("fischer26e_install.heatsink_size / heatsink_mass bind the ESC's loss and footprint; the tray's sink is "
        "carried as a class W/kg row until `install` sizes it at the +50 C ground case.")
    print()
    _hr()
    print("UPSTREAM FINDING")
    _hr()
    say(f"fischer26ele_pd.P_CORE_W carries the converters as a fixed {P_CONV_IDLE_W:.0f} W idle and reads F.7A's "
        f"{ETA_WALL_RF_F7A:.0%} as wall-to-RF. If the page's ratio is PA-only, pd.hotel_w under-reads the bus by "
        f"{P_CONV_PROP_DESIGN_W:.1f} W at EMCON-2 ({pd.HOTEL_W:.1f} -> {pd.HOTEL_W + P_CONV_PROP_DESIGN_W:.1f} W) and "
        f"{P_CONV_PROP_SURGE_W:.1f} W at EMCON-3; POWER_BY_MODE reproduces pd.hotel_w on the wall-to-RF reading and "
        f"R-pay-LE-2 measures which holds. Not edited; recorded.")
    say(f"fischer26ele_pd.SDR_CORE_ITEMS (0.85 kg ASSUMED) -> {M_SDR_CORE:.3f} kg here ({DELTA_SDR_CORE:+.3f}); "
        f"M_WELL_CLOSURE 0.25 -> {M_WELL_CLOSURE:.3f} ({DELTA_PANEL_ROW:+.3f}); M_HARNESS_DELTA 0.45 -> "
        f"{M_HARNESS_DELTA:.3f} ({DELTA_HARNESS_ROW:+.3f}); 'mast gimbals (2)' {MAST_ROW[1]:.2f} -> "
        f"{N_GIMBALS*M_GIMBAL_LRU:.3f} ({DELTA_GIMBAL_ROW:+.3f}); 'dorsal dome mast' {DOM_ROW[1]:.2f} -> {M_DOM_LRU:.3f} "
        f"({DELTA_DOM_ROW:+.3f}): net {DELTA_PAYLOAD_TOTAL:+.3f} kg on the statement, aft margin {DSM_PAY:+.2%}. "
        f"`mass` composes; layer 1 is not edited.")


def requirements_report():
    print()
    _hr()
    print("9. REQUIREMENTS ISSUED (R-pay-LE-n) — each with its acceptance number")
    _hr()
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<13}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 15 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_pay selfcheck {n}: {msg}")

    tol = 1e-9
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    # 1. mass rows sum; every row positive; the LRU build-ups hold their parts
    ok(abs(sum(m for _n, m, _b in SDR_CORE_ITEMS) - M_SDR_CORE) < tol, "SDR core rows do not sum")
    ok(abs(sum(r[1] for r in PAYLOAD_ITEMS) - M_PAYLOAD_LE) < tol, "PAYLOAD_ITEMS does not sum")
    ok(all(r[1] > 0 for r in PAYLOAD_ITEMS), "a payload row is not positive")
    ok(abs(sum(r[1] for r in PAYLOAD_ITEMS if r[0].startswith("SDR core")) - M_SDR_CORE) < tol, "core rows != M_SDR_CORE")
    ok(abs(M_GIMBAL_LRU_BUILD - sum(m for _n, m, _b in GIMBAL_LRU_ITEMS)) < tol, "gimbal build-up does not sum")
    ok(M_GIMBAL_LRU_BUILD > M_MAST_TRIPLET, "the LRU is lighter than its masts")
    ok(abs(M_PAYLOAD_PD - (pd.M_SDR_CORE + N_GIMBALS * pd.M_MAST_GIMBAL + pd.M_DOME + pd.M_WELL_CLOSURE
                           + pd.M_HARNESS_DELTA)) < tol, "the layer-1 rows replaced are not layer 1's")
    ok(abs(sum(d for _r, _b, _a, _c, d in MASS_DELTAS) - DELTA_PAYLOAD_TOTAL) < tol, "mass deltas do not sum")
    ok(abs(box_shell_mass(1, 1, 1, 1, 1.0) - 6.0) < tol, "box shell: a unit cube has six unit faces")
    ok(abs(M_WELL_CLOSURE - (M_PANEL_SKIN + M_PANEL_BOND + M_PANEL_RING + M_PANEL_FASTENERS)) < tol, "panel does not sum")
    ok(M_PANEL_SKIN > sd.A_PANEL_APERTURE * lam26e.panel_areal(lam26e.POD_CAND), "the panel is lighter than its aperture")
    # 2. power reproduces layer 1 in EVERY mode, cold included
    for m in MODES:
        ok(abs(POWER_BY_MODE[m] - pd.hotel_w(m)) < tol, f"POWER_BY_MODE[{m}] != pd.hotel_w")
        ok(abs(POWER_BY_MODE_COLD[m] - pd.hotel_w(m, cold=True)) < tol, f"cold POWER_BY_MODE[{m}] != pd.hotel_w(cold)")
        ok(abs(P_PAYLOAD_BY_MODE[m] + P_AIRCRAFT_OWN_W - POWER_BY_MODE[m]) < tol, "payload + aircraft != hotel")
    ok(abs(P_ZYNQ_W + P_C2_CHAIN_W + P_CONV_IDLE_W - pd.P_CORE_W) < tol, "core decomposition != pd.P_CORE_W")
    ok(abs(P_RF_MAST_W - 10.0) < tol, "the RF figure does not read back F.7A's 10 W")
    ok(POWER_BY_MODE[MODE_SURGE] > POWER_BY_MODE[MODE_DESIGN] > POWER_BY_MODE[MODE_SILENT], "mode ordering")
    # the converter curve: 0 at no load, -> rated at infinite load, monotone
    ok(converter_eta(0.0, ETA_RAIL_PA, P_CONV_IDLE_W) == 0.0, "eta at zero load")
    ok(abs(converter_eta(1e9, ETA_RAIL_PA, P_CONV_IDLE_W) - ETA_RAIL_PA) < 1e-6, "eta -> rated at large load")
    ok(converter_eta(10.0, ETA_RAIL_PA, P_CONV_IDLE_W) < converter_eta(100.0, ETA_RAIL_PA, P_CONV_IDLE_W), "eta monotone")
    ok(0.0 < CONV_CURVE[MODE_SURGE] < ETA_RAIL_PA, "surge efficiency inside (0, rated)")
    ok(INRUSH_LIMIT_A > I_FEED_PEAK_A and T_SOFTSTART_S > 0, "inrush limit above the load")
    ok(FUSE_FEED_A >= FUSE_RULE * I_FEED_PEAK_A and FUSE_PYLON_A >= FUSE_RULE * I_PYLON_PEAK_A, "fuse rule")
    ok(abs(E_CAP_J - 0.5 * C_IN_PAYLOAD_F * V_BUS_MAX ** 2) < tol, "capacitor energy")
    # 3. heat <= electrical in every mode; == electrical at EMCON-0; the split sums
    for m in MODES:
        h = HEAT_BY_MODE[m]
        ok(abs(h["tray"] + N_GIMBALS * h["pod_each"] + h["dom"] - h["total"]) < tol, f"heat split does not sum in {m}")
        ok(abs(h["electrical"] - h["radiated"] - h["total"]) < 1e-6, f"heat != electrical - radiated in {m}")
        ok(h["total"] <= h["electrical"] + tol, f"heat exceeds electrical in {m}")
        ok(h["radiated"] >= 0 and h["tray"] > 0 and h["pod_each"] > 0 and h["dom"] > 0, f"a heat term is not positive in {m}")
    ok(HEAT_BY_MODE[MODE_SILENT]["radiated"] == 0.0, "EMCON-0 radiates")
    ok(abs(HEAT_BY_MODE[MODE_SILENT]["total"] - HEAT_BY_MODE[MODE_SILENT]["electrical"]) < tol, "EMCON-0: heat != electrical")
    ok(HEAT_BY_MODE_COLD[MODE_DESIGN]["total"] - HEAT_BY_MODE[MODE_DESIGN]["total"] - pd.P_CLUSTER_HEATERS_W < tol,
       "the cold heaters are not all heat")
    ok(HEAT_BY_MODE[MODE_SURGE]["dom"] > HEAT_BY_MODE[MODE_DESIGN]["dom"], "the DOM's seventh mast adds no heat in EMCON-3")
    ok(tx_masts_in_pods(MODE_SURGE) == (6, 1) and tx_masts_in_pods(MODE_DESIGN) == (4, 0), "mast count split")
    ok(abs(E_SURGE_TOTAL_WH - HEAT_BY_MODE[MODE_SURGE]["total"] * T_SURGE_S / 3600) < tol, "surge energy")
    ok(DT_SINK_SURGE_K > 0, "surge rise")
    # 4. mounting and the CG box
    ok(Z_DROP_MAX_QUAL > 0 and X_OFFSET_MAX_QUAL > 0 and Z_DROP_BOLT_ZERO > Z_DROP_MAX_QUAL, "CG box ordering")
    _cz = sd.pylon_bolts(math.hypot(P_LRU_X_CRASH, P_LRU_Y_CRASH), P_LRU_X_CRASH * Z_DROP_BOLT_ZERO, 0.0, P_LRU_Z_CRASH)
    ok(abs(min(_cz["ms_shear"], _cz["ms_tension"], _cz["ms_brg"])) < 1e-3, "bolt-zero drop does not zero a margin")
    ok(abs(sd.pylon_bolts(math.hypot(sd.P_PYLON_X_CRASH, sd.P_PYLON_Y_CRASH), sd.M_PYLON_DROP_CRASH, 0.0, sd.P_PYLON_Z_CRASH)
           ["ms_tension"] - sd.PYLON_CRASH["ms_tension"]) < tol, "sd.pylon_bolts regression at layer 2's own case")
    ok(abs(P_LRU_X_CRASH / sd.P_PYLON_X_CRASH - M_GIMBAL_LRU / sd.M_PYLON) < tol, "crash load scales with the LRU mass")
    # 5. cables: mass scales with length; gauge rule reproduces sys26e's chooser
    L0 = run_length("tray", "pod_L")
    ok(L0 > separation("tray", "pod_L"), "a routed run is longer than the straight line")
    ok(abs(cable_mass_at_gauge(16, 2 * L0) - 2 * cable_mass_at_gauge(16, L0)) < tol, "cable mass does not scale with length")
    ok(power_run_mass(I_PYLON_PEAK_A, V_PA_RAIL, 2 * L0)[3] > power_run_mass(I_PYLON_PEAK_A, V_PA_RAIL, L0)[3], "longer run, more copper")
    ok(power_run_mass(I_PYLON_PEAK_A, V_PA_RAIL, L0)[0] == sys26e.choose_gauge(I_PYLON_PEAK_A, V_PA_RAIL, L0, "power")[0],
       "gauge is sys26e's chooser")
    ok(abs(M_HARNESS_DELTA - (M_CABLES + M_CONNECTORS)) < tol and M_CABLES > 0, "harness delta does not sum")
    ok(all(r["drop"] <= sys26e.DROP_LIMIT_POWER + tol for r in CABLE_RUNS if r["kind"] == "power"), "a power run exceeds the drop rule")
    ok(sum(1 for r in CABLE_RUNS if r["kind"] == "coax") == 3 and
       sum(r["n"] for r in CABLE_RUNS if r["kind"] == "coax") == N_GIMBALS * N_MASTS_PER_GIMBAL + 1, "seven coax feeds")
    ok(N_INTERFACES == len(CONNECTORS) and M_CONNECTORS > 0, "connector count")
    # 6. coexistence: the path loss falls with separation squared (20 dB per decade), the isolation is a difference
    ok(abs(sys26e.fspl_db(10 * D_GNSS_POD, F_GNSS_L1_HZ) - FSPL_GNSS_POD_DB - 20.0) < 1e-9, "FSPL: +20 dB per decade of distance")
    ok(abs(sys26e.fspl_db(D_GNSS_POD, 10 * F_GNSS_L1_HZ) - FSPL_GNSS_POD_DB - 20.0) < 1e-9, "FSPL: +20 dB per decade of frequency")
    ok(FSPL_GNSS_DOM_DB > FSPL_GNSS_POD_DB, "the DOM is the farther emitter from the GNSS antenna")
    ok(abs(ISOLATION_REQ_GNSS_DB - (P_TX_MAST_PEAK_DBM - P_GNSS_OOB_MAX_DBM)) < tol, "isolation is the difference")
    ok(ISOLATION_REQ_DB >= ISOLATION_REQ_GNSS_DB and ISOLATION_REQ_DB >= ISOLATION_REQ_C2_DB, "governing isolation")
    ok(abs(P_TX_MAST_PEAK_DBM - 40.0) < tol, "10 W is 40 dBm")
    ok(P_OOB_AT_L1_MAX_DBM < P_GNSS_OOB_MAX_DBM, "the in-band limit is tighter than the out-of-band one")
    ok(GNSS_FILTER_OK == (MARGIN_GNSS_DB >= 0) and C2_FILTER_OK == (MARGIN_C2_DB >= 0), "filter verdicts match margins")
    # 7. interlocks and bookkeeping
    ok(P_INTERLOCKS_W > 0 and INTERLOCKS_IN_IDLE_BUDGET == (P_INTERLOCKS_W <= P_CONV_IDLE_W), "interlock power")
    ok(all(len(i) == 6 for i in INTERLOCKS) and any("EMCON-0" in i[0] for i in INTERLOCKS), "EMCON-0 is a hardware line")
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(MASS_MATCH_HOLDS == (OVER_26E_KG <= 0.0) and 0 <= DP_NOSE_PAY <= pd.DP_NOSE, "mass-match bookkeeping")
    ok(abs(STRINGS_TO_SHED * M_STRING - DELTA_PAYLOAD_TOTAL) < tol and E_USABLE_PAY_WH <= pd.E_USABLE_WH + tol, "strings priced")
    ok(DELTA_CABLES_DIGITAL < 0.0 and M_CABLES_DIGITAL > 0.0, "the digital loom is lighter, not free")
    ok(all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "every requirement carries a number")
    ok(len(ASSUMPTIONS) >= 10, "assumptions listed")
    # 8. the scope rule: no forbidden computation is exported from this module
    for name in vars(__import__(__name__)):
        up = name.upper()
        ok(not any(k in up for k in ("GAIN", "EIRP", "JAMM", "DF_", "_DF", "POINTING", "TRACKING")),
           f"forbidden symbol exported: {name}")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"SDR core class parts: SoM {SOM_KG*1000:.0f} g, carrier {SOM_CARRIER_AREA_M2*1e4:.0f} cm^2 at {PCB_KG_M2} kg/m^2, "
     f"AD9361 module {XCVR_MODULE_KG*1000:.0f} g, PA/filters/switch {(C2_PA_KG+C2_FILTER_KG+C2_SWITCH_KG)*1000:.0f} g",
     "no part is on a bench; the integrator's measured LRU masses replace each row (R-pay-LE-1)"),
    (f"converters at {CONV_W_PER_KG:.0f} W/kg rated {CONV_RATING_MARGIN:.2f} x the EMCON-3 peak; bulk capacitance "
     f"{C_IN_PAYLOAD_F*1e6:.0f} uF; soft-start at {INRUSH_FACTOR:.0f} x the surge current; 1 % ripple rule",
     "class figures and design rules; the converter's data sheet replaces them"),
    (f"the rail efficiencies are sys26e.RAILS' ({ETA_RAIL_PA:.2f}/{ETA_RAIL_CORE:.2f}/{ETA_RAIL_LOGIC:.2f}) and F.7A's "
     f"{ETA_WALL_RF_F7A:.0%} is read as bus-to-RF", "the one interpretation of F.7A's ratio; R-pay-LE-2 measures it"),
    (f"heatsink {HS_W_PER_KG:.0f} W/kg forced air, {DT_SINK_SURGE_ALLOW_K:.0f} K surge rise allowance, duct {DUCT_KG*1000:.0f} g",
     "`install` sizes the sink at the +50 C ground case and replaces the row"),
    (f"enclosure {BOX_L*1000:.0f}x{BOX_W*1000:.0f}x{BOX_H*1000:.0f} mm at {T_BOX_M*1000:.0f} mm, tray plate "
     f"{TRAY_L*1000:.0f}x{TRAY_W*1000:.0f} mm at {T_TRAY_M*1000:.1f} mm", "layer 1's box; `loft` packs it, `install` details it"),
    (f"gimbal LRU: pod {L_POD_GIMBAL*1000:.0f} mm long in two plies, drives {AZ_DRIVE_KG*1000:.0f}/{EL_DRIVE_KG*1000:.0f} g, "
     f"slip ring {SLIP_RING_KG*1000:.0f} g, hub/fitting/harness {(HUB_BEARINGS_KG+PYLON_FITTING_KG+POD_HARNESS_KG)*1000:.0f} g, "
     f"{LRU_GROWTH_ALLOW:.0%} growth", "class parts; F.7A gives only the 100 g mast LRU and the 550 g total"),
    (f"DOM: {T_RADOME_M*1000:.1f} mm GRP radome at {RHO_GRP:.0f} kg/m^3, {DOM_BASE_T_M*1000:.0f} mm Al base, element {DOM_ELEMENT_KG*1000:.0f} g",
     "class parts around F.7A's 120 g; the frame's 0.30 kg is the adjudicated figure"),
    (f"closure panel: the pod's laid laminate + paint, a {FRAME_RING_W_M*1000:.0f}x{FRAME_RING_T_M*1000:.0f} mm Al frame ring, "
     f"{sd.PANEL_FASTENERS} quarter-turns at {PANEL_FASTENER_KG*1000:.0f} g", "`lam` lays it (R-SD-LE-7)"),
    (f"coax {COAX_CLASS}: {COAX_LMR_KG_M*1000:.0f} g/m, {COAX_LOSS_DB_M:.2f} dB/m at {COAX_RUN_F_HZ/1e6:.0f} MHz, "
     f"{COAX_BEND_R_M*1000:.0f} mm bend; one coax per mast; connector classes and masses",
     "datasheet class; the integrator's part numbers replace them"),
    (f"receiver tolerances: GNSS LNA {P_GNSS_OOB_MAX_DBM:.0f} dBm out-of-band, {P_GNSS_INBAND_MAX_DBM:.0f} dBm in-band; "
     f"C2 blocking {P_C2_BLOCK_MAX_DBM:.0f} dBm; filters {RX_PROTECTION[0][3]:.0f}/{RX_PROTECTION[1][3]:.0f} dB rejection",
     "class figures; the receivers' data sheets and a swept filter replace them (R-pay-LE-5/6)"),
    (f"interlock parts: contactor coil {RELAY_COIL_W:.2f} W, sensors {SENSOR_W:.2f} W, stow window +/-{STOW_TOL_DEG:.0f} deg",
     "class figures; `sys` carries the lines in the FHA"),
    ("the PA case limit is the frame's junction policy (T_J_SILICON - T_J_MARGIN) applied to a PA case",
     "a policy transfer; `install` sets the sink temperature"),
]


def main():
    mass_report()
    power_report()
    heat_report()
    mounting_report()
    cable_report()
    coexistence_report()
    interlock_report()
    delta_report()
    findings_report()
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
    print("NOT IN THIS MODULE — out of scope (D7) or the next ones")
    _hr()
    for x in ("every radiating figure of the payload (CITED F.7A / F.7LE where a page states one); steering; use",
              "the sink at +50 C, the tray as a structure, the nose bus (install); the pod's cold corner (env)",
              "the composed statement with these rows and the growth gates (mass); the aircraft's own C2 link and FHA (sys)",
              "the pylon pad, the DOM doubler and the panel laminate (lam); the ATP PAY- lines (mfg)"):
        say("- " + x)


if __name__ == "__main__":
    main()
