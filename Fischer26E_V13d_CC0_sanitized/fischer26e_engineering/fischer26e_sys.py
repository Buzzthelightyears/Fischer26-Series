#!/usr/bin/env python3
"""
Fischer 26E — ELECTRICAL LOAD, POWER SYSTEM, LINKS, RF, SAFETY AND
REQUIREMENTS, LAYER 3 (`sys`)
====================================================================

The electrical system of the 26E ISR mapper as a system: the hotel load built
up item by item and phase by phase from stated component specifications, the
DC/DC rails and their losses, a harness computed by gauge and length from
layer 1's layout stations, the pack as a managed system (balancing, cut-off,
state-of-charge estimation on a silicon-anode cell, the heater-film interface,
field charging and its generator fuel), the Starlink backhaul and the C2 /
telemetry links re-derived from geometry and a Friis budget, an EMCON
buffer-and-burst trade, the aeroservoelastic question between the roll loop
and the first structural modes, a top-level functional hazard assessment with
stated failure rates against a stated objective, and the requirements-
compliance matrix for the whole package. Imports layer 1 (`fischer26e_pd.py`)
and layer 2 (`fischer26e_sd.py`) and never redefines a number that exists
there. Re-baseline 2 (2026-09-28): the layer-3 siblings that own numbers this
file uses are now GUARDED imports — `dyn` (servo power, roll mode, I_xx),
`flutter` (the wing and loaded-boom modes), `env` (the pitot icing power and
the pack film), `ops` (the field pack count, the umbilical). When a sibling
is absent or fails to import, the placeholder computed here from layer 1-2
data is used and the listing says which source each figure came from.
Pass 2: layer 1 ADOPTED this file's R-SYS-16, so the loom drawn here sends
servo power out of the pod at the 24 V rail to a local 8 V regulator at each
servo (regulator mass in the loom, its conversion and idle losses in the
hotel); the centralised 8 V loom is published beside it as the rejected
alternative, and the raw-12S feed as an option. The pack -> ESC cable is
`install`'s: the run here is a check at R-PD-MOTOR's current that `mass`
removes when it composes the row.

WHAT THIS IS
------------
The layer that closes layer 1's `HOTEL_ITEMS` decomposition (which layer 1
marks ASSUMED) with a build-up, hands layer 1 the corrected steady hotel figure
BY CALLING `pd.endurance_at(hotel=...)`, replaces the `harness` row of
`pd.MASS_ITEMS` with a loom by gauge, states what the BMS must do and what it
costs, re-derives the encyclopedia's "0.9 dB" Starlink-at-altitude figure from
slant range, gaseous absorption and rain height, budgets the C2 link against
the radio horizon from 3,200 m, puts a number on the roll-loop crossover the
wing and boom modes allow, and enumerates every requirement layers 1-2 issue
together with this module's own, with an owner and a status each.

WHAT THIS IS NOT
----------------
Not a wiring diagram, not a certified safety assessment, not an RF site survey.
Every failure rate in the FHA is a class figure and says so; the structural
modes are `flutter`'s (a Rayleigh placeholder is kept beside them as the
fallback and the cross-check); the servo power is `dyn`'s; the Starlink
terminal's scan cone and cold-weather behaviour are manufacturer statements
and a bench is the only honest answer. Where that is so, the file states a
REQUIREMENT `R-SYS-<n>` with an acceptance number rather than a computed margin.

METHOD AND SOURCES
------------------
Component draws: Starlink Mini (manufacturer: 25-40 W, 12-48 V DC input),
NVIDIA Jetson Orin Nano Super reference power modes (15 W, 25 W, MAXN SUPER; developer.nvidia.com JetPack 6.2 Super-mode post), layer 1's F.7E energy
table for the cooled-MWIR block, class figures marked ASSUMED for the rest.
Wire gauge from the ASTM B258 AWG definition (d = 0.127 mm x 92^((36-n)/39)),
annealed-copper resistivity 1.72e-8 ohm m (IEC 60028), a stated bundled-wire
current-density limit in the spirit of MIL-W-5088 (now AS50881). Slant range
by spherical geometry; gaseous absorption by the ITU-R P.676 zenith figures
with exponential scale heights; rain by ITU-R P.838-3 specific attenuation and
the ITU-R P.618 horizontal reduction factor with ITU-R P.839 rain heights;
radio horizon on a 4/3-Earth. Friis free-space loss, thermal noise at
-174 dBm/Hz. Roll mode by the dimensional roll damping from layer 2's Clp and
an inertia summed from layer 1's mass statement; the loop is a rate loop with
a second-order servo, a transport delay and a biquad notch, evaluated with
`cmath`; the structural-mode gain-margin rule is MIL-F-9490D's -8 dB and the
rigid-loop margins are its 6 dB / 45 deg. Hazard objectives from the JARUS
AMC RPAS.1309 issue-2 table for the light class, ASSUMED as this programme's
objective. Layer 2's report functions are called for their return values
through a stdout capture (io + contextlib, stdlib). Everything assumed rather
than derived or cited is marked ASSUMED in the output and listed at the end.
"""
import math
import cmath
import io
import re
import contextlib
import fischer26e_pd as pd
import fischer26e_sd as sd


def _import_sibling(name):
    """Guarded import of a layer-3 sibling: the module, or None if it is
    absent, fails to import, or is only partly initialised (an import cycle —
    `ops` imports this file). Other agents edit siblings concurrently; a broken
    sibling must never break this file."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return __import__(name)
    except Exception:
        return None


dyn = _import_sibling("fischer26e_dyn")          # servo power, roll mode, I_xx
flutter = _import_sibling("fischer26e_flutter")  # wing and loaded-boom modes
env = _import_sibling("fischer26e_env")          # pitot icing power, pack film
ops = _import_sibling("fischer26e_ops")          # field pack count, umbilical
install = _import_sibling("fischer26e_install")  # the propulsion bus (pack -> ESC) it owns; env loads it already


def _sib(mod, attr, fallback, tag):
    """(value, source) — the sibling's figure when it is present and finite,
    else the fallback computed or stated in this file."""
    if mod is not None:
        v = getattr(mod, attr, None)
        if isinstance(v, (int, float)) and math.isfinite(v):
            return v, f"{tag}.{attr}"
    return fallback, "sys fallback (sibling absent)"


def _wrap(text, indent="  ", hang="     ", width=96):
    """Word-fill a prose line to the listing width."""
    lines, cur, filled = [], indent, False
    for w in text.split():
        if filled and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = hang + w
        else:
            cur = cur + (" " if filled else "") + w
        filled = True
    lines.append(cur)
    return "\n".join(lines)


def _quiet(fn, *a, **kw):
    """Call a layer-1/2 report function for its return value without its listing."""
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def _capture(fn, *a, **kw):
    """Call a layer-1/2 report function and return what it PRINTED."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*a, **kw)
    return buf.getvalue()


def db(x):
    return 10.0 * math.log10(x)


def undb(x):
    return 10.0 ** (x / 10.0)


# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
RHO_SL = pd.RHO_SL
V_BUS_NOM = pd.V_BUS_NOM
V_BUS_MAX = pd.V_BUS_MAX
V_BUS_CUT = pd.PACK_S * (pd.CELL_V_MAX - (pd.CELL_V_MAX - pd.CELL_V_CUT))  # 12 x 2.5 V, the hard floor
V_CELL_CUT_SOFT = pd.CELL_V_MAX - 1.2       # 3.0 V — the pack cut layer 1's DOD_USABLE is built on
V_BUS_CUT_SOFT = pd.PACK_S * V_CELL_CUT_SOFT
PACK = pd.PACK
CELL = pd.BASELINE_CELL
E_NOM_WH = pd.E_NOMINAL_WH
E_USABLE_WH = pd.E_USABLE_WH
HOTEL_L1_W = pd.HOTEL_W                     # layer 1's figure: v1's build-up adopted as a snapshot (re-baseline 2)
HOTEL_L1 = {name: w for name, w, _src in pd.HOTEL_ITEMS}   # layer 1's decomposition, by name


def _hotel_l1(prefix):
    """Layer 1's hotel row whose name starts with `prefix` (W): rows are looked
    up by prefix so a re-worded row name does not break this file."""
    for name, w, _src in pd.HOTEL_ITEMS:
        if name.startswith(prefix):
            return w
    raise KeyError(prefix)


HOTEL_L1_CORRECTION_W = sum(w for name, w, _s in pd.HOTEL_ITEMS if "layer-3 correction" in name)
P_CRUISE_W = pd.P_CRUISE_W
V_CRUISE_TAS = pd.V_CRUISE_DESIGN
V_CRUISE = sd.V_CRUISE                      # EAS, layer 2's V_C
T_CLIMB_S = pd.MISSION["t_climb"]
T_STATION_S = pd.T_ONSTATION_REQ * 3600
T_DESCENT_S = pd.MISSION["t_desc"]   # s, the glide-down layer 1 charges (its mission_energy(); rev 6: derived from the polar at V_Cmax)
I_CRUISE_PROP_A = (P_CRUISE_W - HOTEL_L1_W) / V_BUS_NOM
I_CLIMB_A = pd.MOTOR_I_MAX * pd.MOTOR_POWER_FACTOR   # A, WOT climb on the R-PD-MOTOR motor (MOTOR_POWER_FACTOR x the U11 at the same bus)
T_AMB_CRUISE_COLD_C = pd.isa(pd.CRUISE_ALT, pd.DT_COLD)[1] - 273.15   # the terminal's cold case
T_AMB_CRUISE_HOT_C = pd.isa(pd.CRUISE_ALT, pd.DT_HOT)[1] - 273.15
S_PER_H = 3600.0

# Sibling layer-3 figures are IMPORTED (guarded) where they are used, never
# typed: v1 carried five `dyn` literals and two `env` literals here (v1
# cross-audit A-23, A-35). Each binding below names its source in SIB_SOURCES
# and falls back to this file's own placeholder when the sibling is absent.
SIB_SOURCES = {}


def _bind(key, mod, attr, fallback, tag):
    v, src = _sib(mod, attr, fallback, tag)
    SIB_SOURCES[key] = src
    return v


# ──────────────────────────────────────────── 1. the load, item by item
# Every row: key, name, rail, {mode: W}, source. Rails are the DC/DC outputs
# defined in RAILS below; "PACK" is the raw bus. The steady figures that layer
# 1 carries are IMPORTED from pd.HOTEL_ITEMS by name so the two files cannot
# drift; the min/peak figures around them are the manufacturer's or ASSUMED.
STARLINK_P_MIN_W = 25.0     # W, Starlink Mini spec floor
STARLINK_P_MAX_W = 40.0     # W, Starlink Mini spec ceiling (acquisition, heavy uplink)
STARLINK_V_IN_MAX = 48.0    # V DC, Starlink Mini input ceiling (spec) — compared with V_BUS_MAX below
STARLINK_V_IN_MIN = 12.0    # V DC, spec floor
JETSON_MODES_W = {"15W": 15.0, "25W": 25.0}   # NVIDIA Orin Nano Super reference modes (rev 5: the family core's companion, replacing rev 4's Orin NX; 10 W was an NX mode and does not exist on the Nano)
JETSON_CARRIER_W = 2.5      # W, carrier board + NVMe — ASSUMED
FC_W = 2.5                  # W, autopilot (Cube-class) — ASSUMED class figure
GNSS_W = 0.8                # W, dual-band GNSS receiver — ASSUMED class figure
AIRDATA_W = 0.4             # W, air-data + magnetometer + RC receiver — ASSUMED
PITOT_HEAT_W_CLASS = 12.0   # W, a small heated pitot at 12 V when ON — ASSUMED class figure (fallback only)
PITOT_HEAT_W = _bind("pitot", env, "P_PITOT_ICING_W", PITOT_HEAT_W_CLASS, "env")
#   W, the probe's heater budget = env's dry-probe power in icing (v1 cross-audit A-23)
ENV_PITOT_ICING_W = PITOT_HEAT_W            # the same figure under the name v1 siblings read
PITOT_DUTY_STD = 0.25       # duty at ISA (anti-ice standby cycling) — ASSUMED
PITOT_DUTY_COLD = 1.0       # duty at the cold corner
SERVO_N = 5                 # two ailerons, elevator, two rudders — layer 1's servo count
SERVO_QUIESCENT_W = 0.35    # W each, digital servo holding — ASSUMED class figure (fallback only)
SERVO_AVG_W_PLACEHOLDER = 6.0   # W, all five, station actuation mean — ASSUMED (fallback only)
SERVO_ACTIVE_W = 14.0       # W, all five, launch/climb in turbulence above quiescent — ASSUMED
SERVO_PEAK_EACH_W_PLACEHOLDER = 20.0   # W each at stall on the 8 V rail — ASSUMED (fallback only)
DYN_ACTUATION_P_AVG_W = _bind("servo_avg", dyn, "ACTUATION_P_AVG_W",
                              SERVO_N * SERVO_QUIESCENT_W + SERVO_AVG_W_PLACEHOLDER, "dyn")
#   W, all servos, station mean INCLUDING their idle draw (dyn's construction)
DYN_ACTUATION_P_PEAK_W = _bind("servo_peak", dyn, "ACTUATION_P_PEAK_W",
                               SERVO_N * SERVO_PEAK_EACH_W_PLACEHOLDER, "dyn")
_act = getattr(dyn, "ACT_POWER", None) if dyn is not None else None
if isinstance(_act, dict) and isinstance(_act.get("P_idle"), (int, float)):
    SERVO_IDLE_W = _act["P_idle"]           # W, all servos holding (dyn's selected servos)
    SIB_SOURCES["servo_idle"] = "dyn.ACT_POWER['P_idle']"
else:
    SERVO_IDLE_W = SERVO_N * SERVO_QUIESCENT_W
    SIB_SOURCES["servo_idle"] = "sys fallback (sibling absent)"
MAST_POD_N = pd.MAST_GIMBAL_N
RADIO_BASELINE = pd.RADIO_TIER   # the MANET radio tier this airframe flies: ONE constant, owned by layer 1 (pd.RADIO_TIER; how to change it is stated there)
RADIO_KEY = "manet_" + RADIO_BASELINE   # its load key: the station, launch, climb and descent phases carry it

# ── IDENTIFICATION SET (rev 4, handover 2026-10-06 items 3.3 / 2.1-2.4) ─────────
# Fleet-wide identification: every Fischer 26 aircraft carries the SWEUKR IFF beacon,
# and the 26E is the airborne courier that captures raw heartbeats and forwards
# them with its own receipt time (SWEUKR ENGINEERING.md §6.3, "airborne relay").
# Hardware is the IFF package's default build (§6.3 option C: ESP-NOW hop at
# 2.4 GHz + one EBYTE E22-xxxT30 UART LoRa module at 433 MHz + one at 868/915
# MHz) for the BEACON, and the same parts as a receive bank for the COURIER.
# The courier's bank is sized to hear every channel set of the IFF fleet plan
# (fixed-frequency modules cannot hop; channel_plan.py spreads nodes over sets).
ID_V = 5.0                  # V, the modules' and board's supply (IFF §4: FC 5 V pad / board 5 V pin)
ID_C3_RX_A = 0.082          # A, ESP32-C3 RX 802.11b/g/n HT20 — CITED Espressif ESP32-C3-MINI-1 datasheet
ID_C3_TX_A = 0.350          # A, ESP32-C3 TX 802.11b 20.5 dBm, an upper bound at the 8.5 dBm IFF uses — CITED same
ID_E22_RX_A = 0.015         # A, E22-400T30D-V2 receive current — CITED EBYTE product page
ID_E22_TX_A = 0.620         # A, E22-xxxT30 at 30 dBm, top of the vendor's 460-620 mA — CITED SWEUKR §6.2
ID_E22_KG = 0.0058          # kg, E22-900T30S — CITED EBYTE product page (433 MHz part ASSUMED equal)
ID_C3_KG = 0.0025           # kg, ESP32-C3 SuperMini-class board — ASSUMED class figure
ID_ANT_433_KG = 0.015       # kg, 433 MHz helical rubber-duck whip, SMA — ASSUMED class figure
ID_ANT_900_KG = 0.010       # kg, 868/915 MHz whip, SMA — ASSUMED class figure
ID_SPLIT_KG = 0.025         # kg, 1:N sub-GHz splitter feeding a receive bank, housed — ASSUMED class figure
ID_BOX_KG = 0.020           # kg per ID box: enclosure, mounting, strain relief (IFF §4) — ASSUMED class figure
ID_CABLE_KG_M = 0.012       # kg/m, 4-core UART + 5 V cable to a boom-root box — ASSUMED class figure
ID_PERIOD_S = 2.0           # s, IFF_LORA_PERIOD_MS mean heartbeat period — CITED SWEUKR iff_config.h
ID_SETS = 10                # channel sets in the IFF fleet plan — CITED SWEUKR §6.2 (40 nodes over 10 sets);
#                             the IFF owner's choice: the receive bank scales with it
ID_LORA_SF, ID_LORA_BW, ID_LORA_CR = 10, 125e3, 1   # SF10/125 kHz, 4/5: the slow end of IFF §6.3's SF9-SF10
ID_FRAME_B = 30             # bytes on air: 0xD3 | len | 27-byte heartbeat | crc8 — SWEUKR §3 transport framing
ID_PREAMBLE = 8             # LoRa preamble symbols (Semtech default) — ASSUMED module default


def lora_airtime_s(n_bytes, sf, bw, cr=1, preamble=ID_PREAMBLE, explicit=True, crc=True):
    """Semtech LoRa time on air (AN1200.13): preamble + header + payload symbols."""
    t_sym = (2 ** sf) / bw
    de = 1 if t_sym > 0.016 else 0                       # low-data-rate optimise above 16 ms symbols
    h = 0 if explicit else 1
    num = 8 * n_bytes - 4 * sf + 28 + (16 if crc else 0) - 20 * h
    n_pay = 8 + max(math.ceil(num / (4 * (sf - 2 * de))) * (cr + 4), 0)
    return (preamble + 4.25) * t_sym + n_pay * t_sym


ID_AIRTIME_S = lora_airtime_s(ID_FRAME_B, ID_LORA_SF, ID_LORA_BW, ID_LORA_CR)
ID_DUTY = ID_AIRTIME_S / ID_PERIOD_S
ID_E22_TX_W, ID_E22_RX_W = ID_E22_TX_A * ID_V, ID_E22_RX_A * ID_V
ID_C3_RX_W, ID_C3_TX_W = ID_C3_RX_A * ID_V, ID_C3_TX_A * ID_V     # board LDO: 5 V in, current through
ID_E22_BEACON_W = ID_DUTY * ID_E22_TX_W + (1 - ID_DUTY) * ID_E22_RX_W   # keyed every period, else listening for sync
ID_BEACON_W = ID_C3_RX_W + 2 * ID_E22_BEACON_W                           # mean: C3 listening, two LoRa modules
ID_BEACON_PEAK_W = ID_C3_TX_W + 2 * ID_E22_TX_W                          # firmware keys every module together (IFF §4)
ID_RX_N = 2 * ID_SETS                                                    # receive bank: one module per set per family
ID_RX_W = ID_C3_RX_W + ID_RX_N * ID_E22_RX_W                             # courier: C3 bridge + bank
# two ID boxes, one per sub-GHz band, at opposite boom roots (IFF §4 placement:
# one casualty must not take two bands): beacon module + receive bank + splitter
# + two antennas (beacon, receive) + box + cable from the avionics tray
ID_CABLE_M = 2.0 * (pd.BOOM_SPACING / 2.0 + abs(pd.X_LE_ROOT - pd.X_AVIONICS))   # two runs, tray -> boom root
ID_BOX_433_KG = (1 + ID_SETS) * ID_E22_KG + ID_SPLIT_KG + 2 * ID_ANT_433_KG + ID_BOX_KG
ID_BOX_900_KG = (1 + ID_SETS) * ID_E22_KG + ID_SPLIT_KG + 2 * ID_ANT_900_KG + ID_BOX_KG
ID_C3_PAIR_KG = 2 * ID_C3_KG + ID_BOX_KG        # beacon C3 + bridge C3 in the avionics tray, onboard antennas
ID_SET_KG = ID_BOX_433_KG + ID_BOX_900_KG + ID_C3_PAIR_KG + ID_CABLE_M * ID_CABLE_KG_M
ID_SECTOR_KG = ID_SET_KG - 2 * (ID_SETS - 1) * ID_E22_KG - 2 * ID_SPLIT_KG   # alternative: ONE set per family
MAST_RX_W = 5.0             # W per pod, SDR receiver + LNA + filters (F.7A suite) — ASSUMED
MAST_STEER_W = 2.0          # W per pod, mast-gimbal steering motors, mean — ASSUMED
RELAY_RF_W = 2.0            # W RF, the relay transmitter per pod when relaying — ASSUMED (F.7A)
PA_ETA = 0.30               # power-added efficiency of a small linear PA — ASSUMED class figure
RELAY_MODEM_W = 2.0         # W per pod, relay modem/baseband when active — ASSUMED
DOME_STANDBY_W = _hotel_l1("dome mast")     # 5 W, layer 1
DOME_RF_W = 10.0            # W RF, the dome's EW emitter when active — ASSUMED (F.7A class)
C2_RX_W = 3.0               # W, the C2/telemetry radio receiving — ASSUMED class figure
C2_TX_RF_W = 1.0            # W RF, conducted, the stated C2 transmit power — ASSUMED
CRYO_STEADY_W = _hotel_l1("cooled-MWIR cryocooler")   # 25 W, F.7E table
CRYO_HOT_W = 35.0           # W steady at the +50 C corner — ASSUMED, a rotary cooler's lift falls with rejection T
CRYO_COOLDOWN_MIN = 8.0     # min to reach the dewar set point before launch — ASSUMED (640x512 rotary: 5-10)
GIMBAL_ELEC_W = _hotel_l1("gimbal electronics")                # 5 W, F.7E
GIMBAL_MOTORS_W = _hotel_l1("gimbal stabilisation")   # 10 W, F.7E
GIMBAL_MOTORS_PEAK_W = 30.0 # W, slewing — ASSUMED
BMS_QUIESCENT_W = 1.5       # W, a 12S BMS with CAN and a balancer idle — ASSUMED
ESC_STANDBY_W = 1.0         # W, ESC logic at zero throttle — ASSUMED
STARLINK_HEATER_H_W_M2K = 30.0   # W/m^2K, external convection on the fairing at cruise speed — ASSUMED; `env`
STARLINK_T_MIN_C = pd.STARLINK_T_MIN

# rails: name -> (V_out, eta) — the converters from the 12S bus. ASSUMED
# class efficiencies for synchronous bucks at these ratios and loads.
STARLINK_DCDC_ETA = 0.95    # a 4-switch buck-boost holding 48 V from a 36-50.4 V bus — ASSUMED class figure
SERVO_V = 8.0               # V, the HV servos' supply (the servo class `dyn` selects)
SERVO_CENTRAL_ETA = 0.93    # a central 8 V buck at the PDU (v1's servo rail) — ASSUMED class figure
RAILS_BASE = {
    "48V": (STARLINK_V_IN_MAX, STARLINK_DCDC_ETA),   # the Starlink's own converter: its mass is pd.STARLINK_DCDC_MASS (A-40)
    "24V": (24.0, 0.94),     # cryocooler, gimbal, dome — and, under R-SYS-16, the servo feed
    "12V": (12.0, 0.92),     # Jetson, mast pods, C2 radio, pitot heat
    "5V": (5.0, 0.90),       # FC, GNSS, air data
    "PACK": (V_BUS_NOM, 1.0),   # BMS, ESC logic — on the raw bus
}

# R-SYS-16 (ADOPTED by layer 1, pass 2: pd.HARNESS_R_SYS_16_SAVING): servo power
# leaves the pod at a distribution voltage and is regulated to SERVO_V by a
# small potted buck at each servo. Three architectures are carried so the
# choice is a computed trade, not a label: the drawn design, the rejected
# centralised 8 V loom (v1's, published with its mass) and the raw-bus option.
SERVO_BEC_ETA = 0.90        # 24 V -> 8 V local synchronous buck at a servo's load — ASSUMED class figure
SERVO_BEC_KG = 0.012        # kg per local regulator, potted, with its leads — ASSUMED class figure
SERVO_BEC_IDLE_W = 0.15     # W per regulator at no load (controller Iq + gate drive at 24 V) — ASSUMED class figure
SERVO_BEC_ETA_12S = 0.88    # 36-50 V -> 8 V local buck (a larger step-down ratio) — ASSUMED class figure
SERVO_BEC_KG_12S = 0.015    # kg, the 60 V-rated part — ASSUMED class figure
SERVO_BEC_IDLE_12S_W = 0.25 # W per regulator at no load on the raw bus — ASSUMED class figure
SERVO_ARCHS = {
    # key: label, distribution V the run is sized at, feeding rail (None = own
    # central converter from the bus), servo-rail efficiency, kg and idle W per regulator
    "8V": dict(label="8 V centralised at the PDU (v1's loom)", v_dist=SERVO_V, feed=None,
               eta=SERVO_CENTRAL_ETA, reg_kg=0.0, idle_w=0.0),
    "24V": dict(label="24 V rail to a local 8 V regulator per servo", v_dist=RAILS_BASE["24V"][0],
                feed="24V", eta=SERVO_BEC_ETA, reg_kg=SERVO_BEC_KG, idle_w=SERVO_BEC_IDLE_W),
    "12S": dict(label="raw 12S bus to a local 8 V regulator per servo", v_dist=V_BUS_CUT_SOFT,
                feed="PACK", eta=SERVO_BEC_ETA_12S, reg_kg=SERVO_BEC_KG_12S, idle_w=SERVO_BEC_IDLE_12S_W),
}
SERVO_ARCH = "24V"          # the drawn design: layer 1 adopted R-SYS-16 at 24 V (pd pass 2)
SERVO_ARCH_REJECTED = "8V"


def rails_for(arch=SERVO_ARCH):
    """(rails, feeds, idle): the rail table with the servo rail for `arch`,
    {fed rail: feeding rail} and {fed rail: fixed regulator loss W}."""
    a = SERVO_ARCHS[arch]
    rails = dict(RAILS_BASE)
    rails["8V"] = (SERVO_V, a["eta"])      # HV servos: central buck, or the local regulators
    feeds = {} if a["feed"] is None else {"8V": a["feed"]}
    idle = {"8V": SERVO_N * a["idle_w"]} if a["feed"] is not None else {}   # one regulator per servo
    return rails, feeds, idle


RAILS, RAIL_FEEDS, RAIL_IDLE_W = rails_for(SERVO_ARCH)

# component modes. "off" is always 0 and need not be listed.
LOAD_ITEMS = [
    ("starlink", "Starlink Mini terminal", "48V",
     dict(idle=STARLINK_P_MIN_W, mean=_hotel_l1("Starlink Mini"), peak=STARLINK_P_MAX_W),
     "Starlink Mini spec 25-40 W"),
    ("jetson", "Jetson Orin Nano Super + carrier (mesh/FHSS/whitelist manager, ORB-SLAM3 nav correction)", "12V",
     {k: v + JETSON_CARRIER_W for k, v in JETSON_MODES_W.items()},
     "NVIDIA power modes + ASSUMED carrier"),
    ("fc", "flight controller + GNSS + air data", "5V",
     dict(on=FC_W + GNSS_W + AIRDATA_W), "ASSUMED class figures"),
    ("pitot", "pitot heat", "12V", dict(on=PITOT_HEAT_W), SIB_SOURCES["pitot"]),
    ("servos", "servos (5), quiescent + actuation", "8V",
     dict(quiescent=SERVO_IDLE_W,
          station=DYN_ACTUATION_P_AVG_W,
          active=SERVO_IDLE_W + SERVO_ACTIVE_W),
     SIB_SOURCES["servo_avg"] + "; active ASSUMED"),
    ("mast_rx", "mast-gimbal RF suite, receive (2 pods)", "12V",
     dict(on=MAST_POD_N * (MAST_RX_W + MAST_STEER_W)), "ASSUMED, F.7A"),
    (RADIO_KEY, "MANET radio, tier %s (the mast pods' antennas; rev 6 baseline)" % RADIO_BASELINE, "12V",
     dict(on=pd.RADIO_DC_W_BY_TIER[RADIO_BASELINE]), "vendor datasheet upper figure at the stated TX power, see RADIO_TIERS"),
    ("dome", "dorsal dome mast", "24V",
     dict(standby=DOME_STANDBY_W, ew=DOME_STANDBY_W + DOME_RF_W / PA_ETA), "layer 1 + ASSUMED"),
    ("c2", "C2 / telemetry radio", "12V",
     dict(rx=C2_RX_W, tx=C2_RX_W + C2_TX_RF_W / PA_ETA), "ASSUMED class figure"),
    ("cryo", "cooled-MWIR cryocooler", "24V",
     dict(cooldown=pd.CRYO_COOLDOWN_W, steady=CRYO_STEADY_W, hot=CRYO_HOT_W), "F.7E table + layer 1"),
    ("gimbal", "gimbal electronics + stabilisation", "24V",
     dict(on=GIMBAL_ELEC_W + GIMBAL_MOTORS_W, slew=GIMBAL_ELEC_W + GIMBAL_MOTORS_PEAK_W), "F.7E table"),
    ("id_beacon", "identification beacon, 3 bands (IFF option C)", "5V",
     dict(on=ID_BEACON_W, peak=ID_BEACON_PEAK_W), "SWEUKR IFF + vendor data, rev 4"),
    ("id_rx", "identification receive bank (courier)", "5V",
     dict(on=ID_RX_W), "SWEUKR IFF + vendor data, rev 4"),
    ("bms", "BMS quiescent", "PACK", dict(on=BMS_QUIESCENT_W), "ASSUMED"),
    ("esc", "ESC logic, zero throttle", "PACK", dict(on=ESC_STANDBY_W), "ASSUMED"),
]
LOAD_BY_KEY = {k: (name, rail, modes, src) for k, name, rail, modes, src in LOAD_ITEMS}

# phases: name, duration s, {key: (mode, duty)}. A key absent from a phase is
# off. The pre-launch phase is on INTERNAL power (ASSUMED — the field charger
# exists but the sequence is written to be independent of it).
T_PRELAUNCH_S = CRYO_COOLDOWN_MIN * 60
T_LAUNCH_S = 60.0           # rail, release, first turn — ASSUMED
T_POSTLAND_S = 300.0        # download, safe, power down — ASSUMED
_STATION_BASE = {"starlink": ("mean", 1.0), "jetson": ("15W", 1.0), "fc": ("on", 1.0),
                 "pitot": ("on", PITOT_DUTY_STD), "servos": ("station", 1.0),
                 "mast_rx": ("on", 1.0), "dome": ("standby", 1.0), "c2": ("rx", 1.0),
                 "cryo": ("steady", 1.0), "gimbal": ("on", 1.0), "bms": ("on", 1.0),
                 "esc": ("on", 1.0),
                 # rev 4: the 26E is the mesh backbone (handover 3.1): relay
                 # transmit continuous in every flight phase (rev 6: the baseline tier's
                 # MANET radio, pd.RADIO_TIER, in place of the rev 4 placeholder), and the
                 # identification beacon and courier bank always on
                 RADIO_KEY: ("on", 1.0), "id_beacon": ("on", 1.0), "id_rx": ("on", 1.0)}
PHASES = [
    ("pre-launch, cryocooler cool-down", T_PRELAUNCH_S,
     dict(_STATION_BASE, starlink=("peak", 1.0), pitot=("on", 1.0), servos=("quiescent", 1.0),
          cryo=("cooldown", 1.0), gimbal=("slew", 0.3), c2=("tx", 0.2))),
    ("launch", T_LAUNCH_S,
     dict(_STATION_BASE, servos=("active", 1.0), gimbal=("slew", 0.5), c2=("tx", 0.2))),
    ("climb", T_CLIMB_S,
     dict(_STATION_BASE, servos=("active", 0.5), c2=("tx", 0.1))),
    ("station", T_STATION_S, dict(_STATION_BASE)),
    ("station, relay off (mapping only)", T_STATION_S,
     {k: v for k, v in _STATION_BASE.items() if k != RADIO_KEY}),
    ("station, EW-active on the dome", T_STATION_S,
     dict(_STATION_BASE, dome=("ew", 1.0))),
    ("station, cold corner", T_STATION_S,
     dict(_STATION_BASE, pitot=("on", PITOT_DUTY_COLD))),
    ("station, hot corner", T_STATION_S,
     dict(_STATION_BASE, cryo=("hot", 1.0))),
    ("descent, glide", T_DESCENT_S,
     dict(_STATION_BASE, servos=("active", 0.3), c2=("tx", 0.1))),
    ("post-landing", T_POSTLAND_S,
     dict(_STATION_BASE, servos=("quiescent", 1.0), cryo=("steady", 0.0), gimbal=("on", 0.0),
          pitot=("on", 0.0), jetson=("25W", 1.0), c2=("tx", 0.3))),
]
MISSION_PHASES = ("pre-launch, cryocooler cool-down", "launch", "climb", "station",
                  "descent, glide", "post-landing")   # the ones that sum to a sortie


def phase_load(assign, arch=SERVO_ARCH):
    """Load of one phase: per-item W, per-rail load W (`rails`), each
    converter's output W including any rail it feeds (`conv_out`), its input W
    (`rails_in`), and the total at the pack terminals. A fed rail (R-SYS-16's
    local servo regulators) draws out/eta + its fixed idle loss from the rail
    that feeds it, whenever its loads are powered; only unfed converters draw
    from the pack. `reg_loss` is the local regulators' loss, idle included."""
    rails, feeds, idle = rails_for(arch)
    per_item, per_rail = {}, {r: 0.0 for r in rails}
    for key, (mode, duty) in assign.items():
        name, rail, modes, _ = LOAD_BY_KEY[key]
        w = modes[mode] * duty
        per_item[key] = w
        per_rail[rail] += w
    powered = {LOAD_BY_KEY[k][1] for k in assign}
    conv_out = dict(per_rail)
    rail_in = {}
    for r, parent in feeds.items():
        rail_in[r] = per_rail[r] / rails[r][1] + (idle.get(r, 0.0) if r in powered else 0.0)
        conv_out[parent] += rail_in[r]
    for r in rails:
        if r not in feeds:
            rail_in[r] = conv_out[r] / rails[r][1]
    total = sum(rail_in[r] for r in rails if r not in feeds)
    reg_loss = sum(rail_in[r] - per_rail[r] for r in feeds)
    return dict(items=per_item, rails=per_rail, conv_out=conv_out, rails_in=rail_in, total=total,
                dcdc_loss=total - sum(per_rail.values()), reg_loss=reg_loss, arch=arch)


PHASE_LOADS = {name: phase_load(a) for name, _t, a in PHASES}
PHASE_T = {name: t for name, t, _a in PHASES}
HOTEL_STATION_W = PHASE_LOADS["station"]["total"]            # the corrected steady figure
HOTEL_STATION_NORELAY_W = PHASE_LOADS["station, relay off (mapping only)"]["total"]
HOTEL_STATION_EW_W = PHASE_LOADS["station, EW-active on the dome"]["total"]
HOTEL_STATION_COLD_W = PHASE_LOADS["station, cold corner"]["total"]
HOTEL_STATION_HOT_W = PHASE_LOADS["station, hot corner"]["total"]
HOTEL_PRELAUNCH_W = PHASE_LOADS["pre-launch, cryocooler cool-down"]["total"]
HOTEL_PEAK_W = max(v["total"] for v in PHASE_LOADS.values())
E_HOTEL_SORTIE_WH = sum(PHASE_LOADS[n]["total"] * PHASE_T[n] / S_PER_H for n in MISSION_PHASES)
E_HOTEL_L1_SORTIE_WH = HOTEL_L1_W * sum(PHASE_T[n] for n in ("climb", "station", "descent, glide")) / S_PER_H
E_PRELAUNCH_WH = HOTEL_PRELAUNCH_W * T_PRELAUNCH_S / S_PER_H
# the Starlink's 48 V converter (v1 cross-audit A-40): layer 1 now carries its
# mass (pd.STARLINK_DCDC_MASS in the 'Starlink Mini + mount' row); its LOSS is
# the 48 V rail's input less its output in this build-up
STARLINK_DCDC_LOSS_W = (PHASE_LOADS["station"]["rails_in"]["48V"]
                        - PHASE_LOADS["station"]["rails"]["48V"])
STARLINK_DCDC_LOSS_PEAK_W = STARLINK_P_MAX_W * (1 / STARLINK_DCDC_ETA - 1)
# RE-BASELINE 2 convergence of the hotel: layer 1 now carries v1's build-up
# (its HOTEL_ITEMS + a correction row); this build-up re-run on the new aircraft
# with dyn's servos, env's probe and the 48 V converter should land on it
HOTEL_TOL_FRAC = 0.02       # |build-up - pd.HOTEL_W| <= 2% is "converged" — ASSUMED (~ +/-0.02 h at the design point)
HOTEL_DELTA_W = HOTEL_STATION_W - HOTEL_L1_W
HOTEL_CONVERGED = abs(HOTEL_DELTA_W) <= HOTEL_TOL_FRAC * HOTEL_L1_W
# R-SYS-16 in the hotel: the local regulators' conversion and idle losses, and
# the same station on the rejected central 8 V rail and on the raw-bus option
PHASE_ASSIGN = {name: a for name, _t, a in PHASES}
HOTEL_STATION_BY_ARCH = {k: phase_load(PHASE_ASSIGN["station"], k)["total"] for k in SERVO_ARCHS}
HOTEL_STATION_8V_W = HOTEL_STATION_BY_ARCH[SERVO_ARCH_REJECTED]   # the rejected loom's station hotel
SERVO_REG_IDLE_W = RAIL_IDLE_W.get("8V", 0.0)                     # W, all regulators at no load
SERVO_REG_LOSS_STATION_W = PHASE_LOADS["station"]["reg_loss"]      # W, regulators on station, idle incl.
SERVO_REG_LOSS_PEAK_W = (DYN_ACTUATION_P_PEAK_W * (1 / RAILS["8V"][1] - 1) + SERVO_REG_IDLE_W
                         if RAIL_FEEDS else 0.0)                   # W, at dyn's all-servo peak
SERVO_PEAK_FEED_W = DYN_ACTUATION_P_PEAK_W + SERVO_REG_LOSS_PEAK_W  # W the feeding rail delivers at the servo peak
R_SYS_16_HOTEL_DELTA_W = HOTEL_STATION_W - HOTEL_STATION_8V_W     # W at the pack, adopted - rejected


def starlink_cold_heater_w(T_amb_c, h=STARLINK_HEATER_H_W_M2K):
    """The heater the terminal needs to sit at its rated minimum in a fairing
    washed by cruise-speed air at T_amb: h A (T_min - T_amb) less its own
    dissipation. A single-node bound; `env` refines it."""
    A = 2 * pd.STARLINK_L * pd.STARLINK_W
    need = h * A * (STARLINK_T_MIN_C - T_amb_c) - _hotel_l1("Starlink Mini")
    return max(0.0, need), A


STARLINK_HEATER_COLD_W = starlink_cold_heater_w(T_AMB_CRUISE_COLD_C)[0]
HOTEL_STATION_COLD_SL_W = HOTEL_STATION_COLD_W + STARLINK_HEATER_COLD_W / RAILS["12V"][1]


def endurance_with(hotel_w, dT=0.0, h_field=pd.FIELD_ELEV_DESIGN):
    """Hand layer 1 the corrected hotel: pd.endurance_at() at the frozen pack."""
    return pd.endurance_at(h_field, dT, hotel=hotel_w)


ENDURANCE_L1 = endurance_with(HOTEL_L1_W)
ENDURANCE_SYS = endurance_with(HOTEL_STATION_W)
ENDURANCE_SYS_NORELAY = endurance_with(HOTEL_STATION_NORELAY_W)
ENDURANCE_SYS_EW = endurance_with(HOTEL_STATION_EW_W)
ENDURANCE_SYS_COLD = endurance_with(HOTEL_STATION_COLD_SL_W, dT=pd.DT_COLD)
ENDURANCE_SYS_COLD_NOSL = endurance_with(HOTEL_STATION_COLD_W, dT=pd.DT_COLD)   # terminal in env's box instead
ENV_PACK_HEATER_STEADY_W = _bind("film", env, "P_PACK_FILM_STATION_W", 0.0, "env")
#   W, env's pack film on station at the layer-1 cold corner (0 = not charged: env absent)
HOTEL_STATION_COLD_FILM_W = HOTEL_STATION_COLD_W + ENV_PACK_HEATER_STEADY_W       # + env's pack film (raw bus)
ENDURANCE_SYS_COLD_FILM = endurance_with(HOTEL_STATION_COLD_FILM_W, dT=pd.DT_COLD)
ENDURANCE_SYS_HOT = endurance_with(HOTEL_STATION_HOT_W, dT=pd.DT_HOT)
ENV_T_ARCTIC_H = _bind("env_arctic", env, "T_ARCTIC_WITH_HEATER_H", float("nan"), "env")
ENV_T_ARCTIC_M40_H = _bind("env_arctic_m40", env, "T_ARCTIC_M40_WITH_HEATER_H", float("nan"), "env")
ENDURANCE_EXCURSIONS = [("station", ENDURANCE_SYS), ("relay off", ENDURANCE_SYS_NORELAY),
                        ("EW-active", ENDURANCE_SYS_EW), ("cold boxed+film", ENDURANCE_SYS_COLD_FILM),
                        ("cold bare-fairing", ENDURANCE_SYS_COLD), ("hot", ENDURANCE_SYS_HOT)]



def id_report():
    print()
    print("=" * 96)
    print("1b. IDENTIFICATION SET AND RELAY DUTY (rev 4, handover 2026-10-06 items 3.1 and 3.3)")
    print("=" * 96)
    print(_wrap(f"Beacon: the SWEUKR IFF default build (option C) — an ESP32-C3 on the ESP-NOW hop and two "
                f"EBYTE E22 30 dBm UART LoRa modules (433 and 868/915 MHz), keyed together every "
                f"{ID_PERIOD_S:.0f} s. A {ID_FRAME_B}-byte frame at SF{ID_LORA_SF}/{ID_LORA_BW/1e3:.0f} kHz is "
                f"{ID_AIRTIME_S*1000:.0f} ms on air: duty {ID_DUTY:.1%}. Mean {ID_BEACON_W:.2f} W on the 5 V "
                f"rail, peak {ID_BEACON_PEAK_W:.2f} W with both modules keyed."))
    print(_wrap(f"Courier receive bank: fixed-frequency modules cannot hop, so hearing every node of a "
                f"{ID_SETS}-set fleet plan needs {ID_RX_N} E22 receivers (one per set per family) behind two "
                f"splitters, plus a second C3 on the ESP-NOW hop: {ID_RX_W:.2f} W. A bank of one set per "
                f"family would weigh {ID_SECTOR_KG*1000:.0f} g against {ID_SET_KG*1000:.0f} g, and hear "
                f"1/{ID_SETS} of the fleet's sub-GHz heartbeats (all of its ESP-NOW ones)."))
    print(_wrap(f"Mass booked (pd.ID_SET_MASS): two boxes at opposite boom roots — "
                f"433 MHz {ID_BOX_433_KG*1000:.0f} g, 868/915 MHz {ID_BOX_900_KG*1000:.0f} g, each with its "
                f"band's beacon module, receive bank, splitter and two whips — the C3 pair in the avionics tray "
                f"{ID_C3_PAIR_KG*1000:.0f} g, and {ID_CABLE_M:.1f} m of cable {ID_CABLE_M*ID_CABLE_KG_M*1000:.0f} g: "
                f"{ID_SET_KG*1000:.0f} g. One casualty takes one sub-GHz band, never two (IFF §4)."))
    st, nr = PHASE_LOADS["station"]["total"], HOTEL_STATION_NORELAY_W
    print(_wrap(f"Relay duty (3.1): the baseline MANET radio, tier {RADIO_BASELINE} ({LOAD_BY_KEY[RADIO_KEY][2]['on']:.1f} W at "
                f"the 12 V rail; the rev 4 placeholder was {RELAY_PLACEHOLDER_W:.1f} W) is now in every flight phase, climb included. Station hotel {st:.1f} W at the "
                f"pack, {st - nr:+.1f} W over mapping only ({nr:.1f} W); the identification set adds "
                f"{(ID_BEACON_W + ID_RX_W) / RAILS['5V'][1]:.1f} W at the pack."))


def load_report():
    print("=" * 96)
    print("FISCHER 26E — LAYER 3 `sys`: ELECTRICAL LOAD, POWER SYSTEM, LINKS, RF, SAFETY, REQUIREMENTS")
    print("=" * 96)
    print()
    print("1. ELECTRICAL LOAD BY ITEM AND PHASE (W at the rail; the pack sees rail / eta_DCDC)")
    print(f"  {'item':44s}{'rail':>6s}  modes (W)")
    for key, name, rail, modes, src in LOAD_ITEMS:
        ms = ", ".join(f"{m} {w:.1f}" for m, w in modes.items())
        print(f"  {name:44s}{rail:>6s}  {ms}   [{src}]")
    print()
    print(f"  {'phase':38s}{'s':>6s}{'48V':>6s}{'24V':>6s}{'12V':>6s}{'8V':>6s}{'5V':>6s}{'raw':>5s}{'DC/DC':>6s}{'PACK W':>8s}{'Wh':>7s}")
    for name, t, _a in PHASES:
        L = PHASE_LOADS[name]
        r = L["rails"]
        print(f"  {name:38s}{t:6.0f}{r['48V']:6.1f}{r['24V']:6.1f}{r['12V']:6.1f}{r['8V']:6.1f}{r['5V']:6.1f}"
              f"{r['PACK']:5.1f}{L['dcdc_loss']:6.1f}{L['total']:8.1f}{L['total']*t/S_PER_H:7.1f}")
    print(f"  sortie hotel energy (pre-launch + launch + climb + station + descent + post-landing): "
          f"{E_HOTEL_SORTIE_WH:.0f} Wh")
    print(f"  layer 1 charges {HOTEL_L1_W:.0f} W over climb + station + descent = {E_HOTEL_L1_SORTIE_WH:.0f} Wh; "
          f"this build-up: {E_HOTEL_SORTIE_WH - E_HOTEL_L1_SORTIE_WH:+.0f} Wh, of which the pre-launch "
          f"cool-down on internal power is {E_PRELAUNCH_WH:.0f} Wh")
    print()
    print(f"  STATION STEADY LOAD: {HOTEL_STATION_W:.1f} W at the pack vs layer 1's HOTEL_W {HOTEL_L1_W:.0f} W "
          f"({HOTEL_STATION_W - HOTEL_L1_W:+.1f} W, {HOTEL_STATION_W/HOTEL_L1_W - 1:+.1%}); "
          f"DC/DC loss {PHASE_LOADS['station']['dcdc_loss']:.1f} W of it")
    print(f"  bus current at the hotel: {HOTEL_STATION_W/V_BUS_NOM:.2f} A at {V_BUS_NOM:.1f} V nominal, "
          f"{HOTEL_PEAK_W/V_BUS_CUT_SOFT:.2f} A at the {V_BUS_CUT_SOFT:.0f} V cut on the peak phase")
    print()
    print("  HANDED TO LAYER 1 — pd.endurance_at(hotel=...) at the frozen pack, on-station hours:")
    print(f"  {'case':52s}{'hotel W':>9s}{'h':>7s}{'delta h':>9s}{'P W':>7s}")
    for lbl, hw, e in (("layer 1 HOTEL_W (reference)", HOTEL_L1_W, ENDURANCE_L1),
                       ("this build-up, station", HOTEL_STATION_W, ENDURANCE_SYS),
                       ("station, relay off (mapping only)", HOTEL_STATION_NORELAY_W, ENDURANCE_SYS_NORELAY),
                       ("station, EW-active throughout", HOTEL_STATION_EW_W, ENDURANCE_SYS_EW),
                       (f"station, cold corner ISA{pd.DT_COLD:+.0f}, terminal boxed (env)", HOTEL_STATION_COLD_W, ENDURANCE_SYS_COLD_NOSL),
                       (f"  ... boxed + env's {ENV_PACK_HEATER_STEADY_W:.0f} W pack film", HOTEL_STATION_COLD_FILM_W, ENDURANCE_SYS_COLD_FILM),
                       (f"station, cold corner ISA{pd.DT_COLD:+.0f} + bare-fairing heater", HOTEL_STATION_COLD_SL_W, ENDURANCE_SYS_COLD),
                       (f"station, hot corner ISA{pd.DT_HOT:+.0f}", HOTEL_STATION_HOT_W, ENDURANCE_SYS_HOT)):
        print(f"  {lbl:52s}{hw:9.1f}{e[0]:7.2f}{e[0]-ENDURANCE_L1[0]:+9.2f}{e[2]:7.0f}")
    req = pd.T_ONSTATION_REQ
    verdicts = ", ".join(f"{lbl} {'MET' if e[0] >= req else 'FAILED'} ({e[0] - req:+.3f} h)"
                         for lbl, e in ENDURANCE_EXCURSIONS)
    print(_wrap(f"against the {req:.1f} h requirement (pd.T_ONSTATION_REQ): {verdicts}."))
    if math.isfinite(ENV_T_ARCTIC_H):
        print(_wrap(f"the cold rows above carry this build-up's items and env's pack film only; env's full corner "
                    f"(turret hold heater, bearing drag, cold I^2R, probe) is {ENV_T_ARCTIC_H:.2f} h at ISA{pd.DT_COLD:+.0f} "
                    f"and {ENV_T_ARCTIC_M40_H:.2f} h at a static {pd.T_AMB_MIN:+.0f} C [{SIB_SOURCES['env_arctic']}] — "
                    f"env owns that corner, and its definition (A-25)."))
    fails = [lbl for lbl, e in ENDURANCE_EXCURSIONS if e[0] < req]
    print(_wrap(f"{len(fails)} of {len(ENDURANCE_EXCURSIONS)} cases fall short"
                + (f": {', '.join(fails)}. " if fails else ". ")
                + f"The base case holds {ENDURANCE_SYS[0] - req:+.2f} h of margin; an excursion that costs more "
                  f"than about {ENDURANCE_SYS[2] * (ENDURANCE_SYS[0] - req) / req:.0f} W of steady hotel for the whole "
                  f"station fails it."))
    _, A_sl = starlink_cold_heater_w(T_AMB_CRUISE_COLD_C)
    print(_wrap(f"Starlink at the cold corner: the air at {pd.CRUISE_ALT:,.0f} m on an ISA{pd.DT_COLD:+.0f} day is "
                f"{T_AMB_CRUISE_COLD_C:.1f} C against the terminal's {STARLINK_T_MIN_C:.0f} C rating (R-PD-SL-T). "
                f"On {A_sl:.3f} m^2 of fairing at {STARLINK_HEATER_H_W_M2K:.0f} W/m^2K (ASSUMED) its own "
                f"{_hotel_l1('Starlink Mini'):.0f} W lifts it "
                f"{_hotel_l1('Starlink Mini')/(STARLINK_HEATER_H_W_M2K*A_sl):.1f} K; holding "
                f"{STARLINK_T_MIN_C:.0f} C needs {STARLINK_HEATER_COLD_W:.0f} W of heater or an insulated "
                f"fairing — R-SYS-1; `env` refines the fairing."))


def rail_report():
    print()
    print("  DC/DC RAILS (ASSUMED class efficiencies; the loss is heat `env` carries in the pod)")
    L = PHASE_LOADS["station"]
    for r, (v, eta) in RAILS.items():
        if r == "PACK":
            continue
        out = L["conv_out"][r]
        fed = [k for k, p in RAIL_FEEDS.items() if p == r]
        tag = " *" if (r in RAIL_FEEDS or fed) else ""
        print(f"    {r:>4s} {v:5.1f} V  eta {eta:.2f}  station {out:6.1f} W out, {L['rails_in'][r]:6.1f} W in, "
              f"loss {L['rails_in'][r]-out:5.1f} W, {out/v:5.2f} A{tag}")
    for k, p in RAIL_FEEDS.items():
        print(f"    * {k}: the {SERVO_N} local servo regulators, {RAIL_IDLE_W[k]:.2f} W idle incl.; their "
              f"{L['rails_in'][k]:.1f} W input is in the {p} output")
    raw_feed = sum(L["rails_in"][k] for k, p in RAIL_FEEDS.items() if p == "PACK")
    print(f"    raw bus {L['rails']['PACK']:.1f} W (BMS + ESC logic)"
          + (f" + {raw_feed:.1f} W to the servo regulators" if raw_feed else ""))
    a = SERVO_ARCHS[SERVO_ARCH]
    print(_wrap(f"R-SYS-16 ADOPTED, {a['label']}: {SERVO_N} regulators at eta {a['eta']:.2f} and {a['idle_w']:.2f} W "
                f"idle each (ASSUMED class figures) cost {SERVO_REG_LOSS_STATION_W:.2f} W on station "
                f"({SERVO_REG_IDLE_W:.2f} W of it idle) and {SERVO_REG_LOSS_PEAK_W:.1f} W at dyn's "
                f"{DYN_ACTUATION_P_PEAK_W:.0f} W all-servo peak; at the pack the station hotel is "
                f"{HOTEL_STATION_W:.2f} W against {HOTEL_STATION_8V_W:.2f} W on the rejected central "
                f"{SERVO_V:.0f} V rail (eta {SERVO_CENTRAL_ETA:.2f}): {R_SYS_16_HOTEL_DELTA_W:+.2f} W, the price of "
                f"regulating twice."))
    over = V_BUS_MAX > STARLINK_V_IN_MAX
    print(_wrap(f"A-40 {'CLOSED' if over else 'NOT RAISED'}: V_BUS_MAX {V_BUS_MAX:.1f} V is "
                f"{'above' if over else 'within'} the Starlink Mini's {STARLINK_V_IN_MAX:.0f} V input ceiling "
                f"({V_BUS_MAX - STARLINK_V_IN_MAX:+.1f} V). Layer 1 now carries the converter's MASS "
                f"({pd.STARLINK_DCDC_MASS*1000:.0f} g, pd.STARLINK_DCDC_MASS, in the 'Starlink Mini + mount' row); "
                f"this build-up carries its LOSS: a {RAILS['48V'][0]:.0f} V buck-boost at eta "
                f"{STARLINK_DCDC_ETA:.2f} (ASSUMED) costs {STARLINK_DCDC_LOSS_W:.2f} W at the "
                f"{_hotel_l1('Starlink Mini'):.0f} W mean draw and {STARLINK_DCDC_LOSS_PEAK_W:.2f} W at the "
                f"{STARLINK_P_MAX_W:.0f} W peak, inside the {PHASE_LOADS['station']['dcdc_loss']:.1f} W station DC/DC "
                f"loss above; layer 1's {HOTEL_L1_CORRECTION_W:.2f} W correction row is where it lives in pd.HOTEL_W."))
    print()
    print("  SIBLING FIGURES, IMPORTED (guarded) — source of every figure a sibling owns:")
    for key, lbl in (("servo_avg", "servo actuation, station mean incl. idle"), ("servo_idle", "servo idle (holding)"),
                     ("servo_peak", "servo peak (all at once)"), ("pitot", "pitot heater budget"),
                     ("film", "pack film, station, layer-1 cold corner")):
        val = {"servo_avg": DYN_ACTUATION_P_AVG_W, "servo_idle": SERVO_IDLE_W, "servo_peak": DYN_ACTUATION_P_PEAK_W,
               "pitot": PITOT_HEAT_W, "film": ENV_PACK_HEATER_STEADY_W}[key]
        print(f"    {lbl:44s}{val:8.2f} W   [{SIB_SOURCES[key]}]")
    ph = SERVO_N * SERVO_QUIESCENT_W + SERVO_AVG_W_PLACEHOLDER
    print(_wrap(f"v1's placeholders beside them: servos {ph:.2f} W on station ({DYN_ACTUATION_P_AVG_W - ph:+.2f} W), "
                f"pitot {PITOT_HEAT_W_CLASS:.1f} W ({PITOT_HEAT_W - PITOT_HEAT_W_CLASS:+.2f} W when ON, "
                f"{(PITOT_HEAT_W - PITOT_HEAT_W_CLASS) * PITOT_DUTY_STD:+.2f} W at the {PITOT_DUTY_STD:.0%} ISA duty). "
                f"The {DYN_ACTUATION_P_PEAK_W:.0f} W servo peak is {DYN_ACTUATION_P_PEAK_W/SERVO_N/SERVO_V:.1f} A out of "
                f"each local regulator and {SERVO_PEAK_FEED_W:.0f} W ({SERVO_PEAK_FEED_W/SERVO_ARCHS[SERVO_ARCH]['v_dist']:.1f} A) "
                f"on the {SERVO_ARCHS[SERVO_ARCH]['v_dist']:.0f} V feed: the regulators and the feeding converter are "
                f"sized on it, not on the mean (R-SYS-2)."))


# ─────────────────────────────────────────────────── 2a. the harness, by gauge
# Datum and stations are layer 1's (pod nose, x aft, z up); y is spanwise.
# The power-distribution unit (PDU) sits on the avionics tray. Runs are
# Manhattan-routed (|dx|+|dy|+|dz|) with a stated service loop at each end
# and a routing factor. Gauge is the smallest AWG that meets BOTH a voltage-
# drop limit on the round trip and a bundled current-density limit.
RHO_CU = 1.72e-8            # ohm m, annealed copper at 20 C (IEC 60028)
DENS_CU = 8960.0            # kg/m^3
J_MAX_A_MM2 = 10.0          # A/mm^2, bundled wire in a closed pod — ASSUMED, in the spirit of AS50881 derating
DROP_LIMIT_POWER = 0.03     # 3% round-trip drop on a power run — ASSUMED design rule
DROP_LIMIT_BUS = 0.01       # 1% on the propulsion bus (install's rule, restated for the loom total)
AWG_MIN, AWG_MAX = 8, 28    # the gauges the loom may use
AWG_MIN_BUS = 4             # the propulsion cable may go to AWG 4 (silicone, 12S class) — a stated design choice
AWG_SIGNAL = 26             # signal, data and sense wires
INSUL_MASS_FACTOR = 1.30    # wire mass / copper mass, PTFE/ETFE-insulated hook-up — ASSUMED
SLEEVE_FACTOR = 0.12        # sleeving, lacing, clamps as a fraction of wire mass — ASSUMED
CONN_SHELL_KG = 0.006       # kg per connector shell — ASSUMED
CONN_PIN_KG = 0.0005        # kg per contact — ASSUMED
COAX_KG_M = 0.020           # kg/m, RG-316-class coax — class figure
ROUTE_FACTOR = 1.10         # routing around frames — ASSUMED
SERVICE_LOOP_M = 0.15       # m at each end — ASSUMED
Y_AIL_SERVO = (1.0 - 0.5 * pd.FRAC_AILERON_B) * pd.B_SPAN / 2    # mid-aileron span
Y_BOOM = pd.BOOM_SPACING / 2
X_PDU, Z_PDU = pd.X_AVIONICS, 0.06
X_PITOT = 0.02              # m, the probe at the nose — ASSUMED
X_GNSS_ANT = 0.42           # m, dorsal, ahead of the Starlink — ASSUMED
STATIONS = {
    "pack": (pd.X_PACK_C, 0.0, pd.Z_PACK),
    "esc": (pd.X_ESC, 0.0, 0.0),
    "pdu": (X_PDU, 0.0, Z_PDU),
    "starlink": (pd.X_STARLINK, 0.0, pd.Z_STARLINK),
    "gimbal": (pd.X_GIMBAL, 0.0, pd.Z_GIMBAL),
    "jetson": (pd.X_AVIONICS, 0.0, Z_PDU),
    "fc": (pd.X_AVIONICS + 0.05, 0.0, Z_PDU),
    "mast_L": (pd.X_MAST_GIMBAL, -pd.Y_MAST_GIMBAL, pd.Z_WING - 0.12),
    "mast_R": (pd.X_MAST_GIMBAL, pd.Y_MAST_GIMBAL, pd.Z_WING - 0.12),
    "dome": (pd.X_DOME, 0.0, 0.16),
    "ail_L": (pd.X_SERVO_WING, -Y_AIL_SERVO, pd.Z_WING),
    "ail_R": (pd.X_SERVO_WING, Y_AIL_SERVO, pd.Z_WING),
    "elev": (pd.X_HINGE_ELEV, 0.0, pd.Z_TAIL),
    "rud_L": (pd.X_HINGE_RUDD, -Y_BOOM, pd.Z_TAIL),
    "rud_R": (pd.X_HINGE_RUDD, Y_BOOM, pd.Z_TAIL),
    "pitot": (X_PITOT, 0.0, 0.0),
    "gnss": (X_GNSS_ANT, 0.0, pd.Z_STARLINK),
    "rec": (pd.X_REC, 0.0, 0.10),
}
# runs: name, from, to, kind, I_A, V, n_power_conductors (out+back), n_signal, n_coax
_I_STARLINK = STARLINK_P_MAX_W / RAILS["48V"][0]
_I_GIMBAL = (pd.CRYO_COOLDOWN_W + GIMBAL_ELEC_W + GIMBAL_MOTORS_PEAK_W) / RAILS["24V"][0]
_I_JETSON = (JETSON_MODES_W["25W"] + JETSON_CARRIER_W) / RAILS["12V"][0]
_I_MAST = (MAST_RX_W + MAST_STEER_W + RELAY_RF_W / PA_ETA + RELAY_MODEM_W) / RAILS["12V"][0]
_I_DOME = (DOME_STANDBY_W + DOME_RF_W / PA_ETA) / RAILS["24V"][0]
_I_SERVO_PEAK = DYN_ACTUATION_P_PEAK_W / SERVO_N / SERVO_V   # A per servo at 8 V, `dyn`'s peak shared
_I_PITOT = PITOT_HEAT_W / RAILS["12V"][0]
_I_HOTEL_BUS = HOTEL_PEAK_W / V_BUS_CUT_SOFT
# The propulsion bus (pack -> ESC) is NOT a run of sys's loom (cross-audit A-45):
# install owns and sizes that cable; sys carries install's row as built (see
# _bus_row below) and keeps only its three signal conductors alongside it.
HARNESS_RUNS = [
    ("pack -> ESC signal (BMS enable, sense)", "pack", "esc", "signal", 0.0, 0.0, 0, 3, 0),
    ("pack -> PDU hotel feed", "pack", "pdu", "power", _I_HOTEL_BUS, V_BUS_CUT_SOFT, 2, 0, 0),
    ("pack BMS sense + heater control", "pack", "pdu", "signal", 0.0, 0.0, 0, 4, 0),
    ("PDU -> Starlink 48 V (its converter at the PDU)", "pdu", "starlink", "power", _I_STARLINK, RAILS["48V"][0], 2, 0, 0),
    ("Jetson <-> Starlink Ethernet", "jetson", "starlink", "signal", 0.0, 0.0, 0, 8, 0),
    ("PDU -> gimbal 24 V (cryo cool-down + slew)", "pdu", "gimbal", "power", _I_GIMBAL, RAILS["24V"][0], 2, 0, 0),
    ("Jetson <-> gimbal Ethernet + control", "jetson", "gimbal", "signal", 0.0, 0.0, 0, 12, 0),
    ("PDU -> Jetson 12 V", "pdu", "jetson", "power", _I_JETSON, RAILS["12V"][0], 2, 0, 0),
    ("Jetson <-> FC serial, FC -> ESC signal", "fc", "esc", "signal", 0.0, 0.0, 0, 6, 0),
    ("PDU -> mast pod L 12 V + data", "pdu", "mast_L", "power", _I_MAST, RAILS["12V"][0], 2, 4, 0),
    ("PDU -> mast pod R 12 V + data", "pdu", "mast_R", "power", _I_MAST, RAILS["12V"][0], 2, 4, 0),
    ("C2 radio -> mast antenna L (coax)", "pdu", "mast_L", "coax", 0.0, 0.0, 0, 0, 1),
    ("C2 radio -> mast antenna R (coax)", "pdu", "mast_R", "coax", 0.0, 0.0, 0, 0, 1),
    ("PDU -> dome mast 24 V + CAN", "pdu", "dome", "power", _I_DOME, RAILS["24V"][0], 2, 2, 0),
    # servo power runs: written at the servo (8 V, its peak current); harness_buildup()
    # re-states each at the architecture's distribution voltage (R-SYS-16)
    ("PDU -> aileron servo L {V}", "pdu", "ail_L", "power", _I_SERVO_PEAK, SERVO_V, 2, 1, 0),
    ("PDU -> aileron servo R {V}", "pdu", "ail_R", "power", _I_SERVO_PEAK, SERVO_V, 2, 1, 0),
    ("PDU -> elevator servo {V} (via boom)", "pdu", "elev", "power", _I_SERVO_PEAK, SERVO_V, 2, 1, 0),
    ("PDU -> rudder servo L {V} (via boom)", "pdu", "rud_L", "power", _I_SERVO_PEAK, SERVO_V, 2, 1, 0),
    ("PDU -> rudder servo R {V} (via boom)", "pdu", "rud_R", "power", _I_SERVO_PEAK, SERVO_V, 2, 1, 0),
    ("PDU -> pitot heat 12 V", "pdu", "pitot", "power", _I_PITOT, RAILS["12V"][0], 2, 0, 0),
    ("GNSS antenna coax", "fc", "gnss", "coax", 0.0, 0.0, 0, 0, 1),
    ("recovery release + pilot-chute firing", "pdu", "rec", "signal", 0.0, 0.0, 0, 4, 0),
]


def awg_area_mm2(n):
    """ASTM B258: d(mm) = 0.127 x 92^((36 - n)/39)."""
    d = 0.127 * 92.0 ** ((36 - n) / 39.0)
    return math.pi * (d / 2) ** 2


def run_length(a, b, scale=1.0):
    xa, ya, za = STATIONS[a]
    xb, yb, zb = STATIONS[b]
    return scale * (ROUTE_FACTOR * (abs(xb - xa) + abs(yb - ya) + abs(zb - za)) + 2 * SERVICE_LOOP_M)


def choose_gauge(I, V, L, kind):
    """Smallest AWG (largest number) meeting drop and density. Returns (awg, drop_frac, J)."""
    if I <= 0:
        return AWG_SIGNAL, 0.0, 0.0
    limit = DROP_LIMIT_BUS if kind == "bus" else DROP_LIMIT_POWER
    n_min = AWG_MIN_BUS if kind == "bus" else AWG_MIN
    for n in range(AWG_MAX, n_min - 1, -1):
        A = awg_area_mm2(n)
        R = RHO_CU * (2 * L) / (A * 1e-6)
        drop = I * R / V
        J = I / A
        if drop <= limit and J <= J_MAX_A_MM2:
            return n, drop, J
    n = n_min
    A = awg_area_mm2(n)
    return n, I * RHO_CU * 2 * L / (A * 1e-6) / V, I / A


SERVO_REMOTE_V = SERVO_ARCHS[SERVO_ARCH]["v_dist"]   # V, the adopted servo distribution voltage (R-SYS-16)
SERVO_STATIONS = ("ail_L", "ail_R", "elev", "rud_L", "rud_R")


def _is_servo_run(name):
    return name.startswith("PDU -> ") and "servo" in name


def size_run(name, a, b, kind, I, V, n_pwr, n_sig, n_coax, scale=1.0):
    """One run of the loom by this file's rules: gauge, drop, density, mass."""
    L = run_length(a, b, scale)
    awg, drop, J = choose_gauge(I, V, L, kind)
    m_cu = 0.0
    if n_pwr:
        m_cu += n_pwr * awg_area_mm2(awg) * 1e-6 * L * DENS_CU
    m_cu += n_sig * awg_area_mm2(AWG_SIGNAL) * 1e-6 * L * DENS_CU
    m_wire = m_cu * INSUL_MASS_FACTOR + n_coax * COAX_KG_M * L
    pins = n_pwr + n_sig + n_coax
    m_conn = 2 * CONN_SHELL_KG + 2 * pins * CONN_PIN_KG
    xa, xb = STATIONS[a][0], STATIONS[b][0]
    return dict(name=name, L=L, awg=awg if n_pwr else None, drop=drop, J=J, I=I,
                m_wire=m_wire, m_conn=m_conn, m=m_wire * (1 + SLEEVE_FACTOR) + m_conn,
                x=0.5 * (xa + xb), kind=kind, n_pwr=n_pwr, n_sig=n_sig, n_coax=n_coax,
                loss=I * I * RHO_CU * 2 * L / (awg_area_mm2(awg) * 1e-6) if n_pwr else 0.0)


# ── the propulsion bus (pack -> ESC): ONE owner, `install` (A-45). sys does not
# size it into the loom; it carries install's row as built and keeps its own
# sizing at the R-PD-MOTOR rating as a labelled CROSS-CHECK only. R-PD-MOTOR
# scales the U11's electrical rating by MOTOR_POWER_FACTOR at the same bus, so
# the rating the cable must carry is I_CLIMB_A = MOTOR_POWER_FACTOR x MOTOR_I_MAX.
BUS_I_RATED_A = I_CLIMB_A
BUS_CHECK_ROW = size_run("pack -> ESC bus: sys CROSS-CHECK at the rating (not carried)", "pack", "esc", "bus",
                         BUS_I_RATED_A, V_BUS_NOM, 2, 0, 0)
BUS_CHECK_KG = BUS_CHECK_ROW["m"]
INSTALL_BUS = None
if install is not None:
    try:
        _bw = [r for r in install.ITEMS["bus_group"] if r[0].startswith("HV bus")][0]
        _ok, _tab = install.select_gauge((install.BUS_AWG,), BUS_I_RATED_A, install.L_BUS_ROUND_TRIP,
                                         install.V_DROP_FRAC * V_BUS_NOM)
        _rated = _tab[0]
        INSTALL_BUS = dict(kg=_bw[1], x=_bw[2], awg=install.BUS_AWG, I=install.I_MAX_A, L1=install.L_BUS_ONE_WAY,
                           ok_at_rated=_ok is not None, drop_rated=_rated["drop"] / V_BUS_NOM,
                           dT_rated=_rated["dT"], closed=bool(install.BUS_CLOSED))
    except Exception:
        INSTALL_BUS = None
SIB_SOURCES["bus"] = "install.ITEMS['bus_group'] HV bus" if INSTALL_BUS else "sys fallback (sibling absent)"


def _bus_row():
    """The propulsion bus as the loom CARRIES it: install's cable (gauge, run,
    mass, station) when install is present — not re-sized here; else this
    file's cross-check sizing as a stated fallback."""
    if not INSTALL_BUS:
        return dict(BUS_CHECK_ROW, name="pack -> ESC bus (install ABSENT: sys fallback sizing)")
    ib = INSTALL_BUS
    A = awg_area_mm2(ib["awg"])
    R = RHO_CU * 2 * ib["L1"] / (A * 1e-6)
    return dict(name=f"pack -> ESC bus, install's AWG {ib['awg']} (as built)",
                L=ib["L1"], awg=ib["awg"], drop=ib["I"] * R / V_BUS_NOM, J=ib["I"] / A, I=ib["I"],
                m_wire=ib["kg"], m_conn=0.0, m=ib["kg"], x=ib["x"], kind="bus", n_pwr=2, n_sig=0, n_coax=0,
                loss=ib["I"] ** 2 * R)


def harness_buildup(scale=1.0, arch=SERVO_ARCH):
    """The loom, run by run, for a servo-power architecture (SERVO_ARCHS).
    Under a local-regulator architecture each servo run carries the servo's
    peak power over the regulator's efficiency plus its idle, at the
    distribution voltage, sized by the same drop / density / gauge rules as
    every other power run; the regulators are one row of the loom. The
    propulsion bus is install's row, carried unchanged (it does not scale:
    install owns its length)."""
    ar = SERVO_ARCHS[arch]
    rows = []
    for name, a, b, kind, I, V, n_pwr, n_sig, n_coax in HARNESS_RUNS:
        if _is_servo_run(name):
            if ar["feed"] is not None:
                I, V = (I * V / ar["eta"] + ar["idle_w"]) / ar["v_dist"], ar["v_dist"]
            name = name.format(V=f"{V:.0f} V")
        rows.append(size_run(name, a, b, kind, I, V, n_pwr, n_sig, n_coax, scale))
    rows.append(_bus_row())
    if ar["reg_kg"] > 0:
        xs = [STATIONS[k][0] for k in SERVO_STATIONS]
        m_reg = SERVO_N * ar["reg_kg"]
        rows.append(dict(name=f"local {SERVO_V:.0f} V regulators at the servos, {SERVO_N} x {ar['reg_kg']*1000:.0f} g",
                         L=0.0, awg=None, drop=0.0, J=0.0, I=0.0, m_wire=0.0, m_conn=0.0, m=m_reg,
                         x=sum(xs) / len(xs), kind="regulator", n_pwr=0, n_sig=0, n_coax=0, loss=0.0))
    return rows


HARNESS = harness_buildup()                      # THE DESIGN: R-SYS-16 at SERVO_ARCH (layer 1 adopted it)
HARNESS_MASS_KG = sum(r["m"] for r in HARNESS)   # kg, the installed loom: sys's runs + regulators + install's
#   propulsion bus AS INSTALL BUILDS IT (HARNESS_BUS_KG = install's HV bus row). Nothing is
#   to be subtracted: `mass` and `mfg` both take HARNESS_COMPOSED_KG (= this + ops's umbilical).
HARNESS_MASS_NO_BUS_KG = sum(r["m"] for r in HARNESS if r["kind"] != "bus")
HARNESS_LOOM_KG = HARNESS_MASS_NO_BUS_KG         # kg, what sys owns in the row: every run but the bus
HARNESS_X = sum(r["m"] * r["x"] for r in HARNESS) / HARNESS_MASS_KG
HARNESS_L_TOTAL = sum(r["L"] for r in HARNESS)
HARNESS_LOSS_STATION_W = sum(r["loss"] for r in HARNESS if r["kind"] == "power") * \
    (HOTEL_STATION_W / HOTEL_PEAK_W) ** 2        # peak-current losses scaled to the station load
UMBILICAL_MASS_KG = _bind("umbilical", ops, "UMBILICAL_MASS", 0.0, "ops")
#   kg, the ground-power umbilical layer 1's harness row now also carries (0 = unknown: ops absent)
HARNESS_L1_LOOM_KG = pd.HARNESS_MASS - UMBILICAL_MASS_KG     # the loom's share of layer 1's row (bus incl.)
HARNESS_DELTA_KG = HARNESS_MASS_KG - HARNESS_L1_LOOM_KG      # this file's delta on the `harness` row (install's bus incl.)
HARNESS_TOL_FRAC = 0.05     # |composed loom - pd's row| <= 5% is "converged" — ASSUMED (a routing-factor class)
HARNESS_OVER_DROP = [r["name"] for r in HARNESS if r["n_pwr"]
                     and r["drop"] > (DROP_LIMIT_BUS if r["kind"] == "bus" else DROP_LIMIT_POWER) + 1e-12]
HARNESS_BY_ARCH = {k: harness_buildup(arch=k) for k in SERVO_ARCHS}
HARNESS_MASS_BY_ARCH = {k: sum(r["m"] for r in rows) for k, rows in HARNESS_BY_ARCH.items()}
HARNESS_8V = HARNESS_BY_ARCH[SERVO_ARCH_REJECTED]          # the rejected alternative, published
HARNESS_MASS_8V_KG = HARNESS_MASS_BY_ARCH[SERVO_ARCH_REJECTED]
HARNESS_8V_DELTA_KG = HARNESS_MASS_8V_KG - HARNESS_MASS_KG  # kg the rejected 8 V loom would add
HARNESS_REMOTE = HARNESS                                     # kept for `mass`: the R-SYS-16 loom IS the design,
HARNESS_MASS_REMOTE_KG = HARNESS_MASS_KG                     # so mass's "R-SYS-16 alternative" delta is now zero
HARNESS_SERVO_KG = sum(r["m"] for r in HARNESS if _is_servo_run(r["name"]))
HARNESS_SERVO_8V_KG = sum(r["m"] for r in HARNESS_8V if _is_servo_run(r["name"]))
HARNESS_REG_KG = sum(r["m"] for r in HARNESS if r["kind"] == "regulator")
HARNESS_BUS_KG = sum(r["m"] for r in HARNESS if r["kind"] == "bus")
HARNESS_R_SYS_16_SAVING_KG = HARNESS_8V_DELTA_KG            # vs pd.HARNESS_R_SYS_16_SAVING
R_SYS_16_LIGHTER = HARNESS_MASS_KG < HARNESS_MASS_8V_KG

BUS_ROW = [r for r in HARNESS if r["kind"] == "bus"][0]     # the bus as CARRIED: install's cable
BUS_OWNER_KG = BUS_ROW["m"]                                   # = HARNESS_BUS_KG = install's HV bus row
BUS_SYS_OK = BUS_CHECK_ROW["drop"] <= DROP_LIMIT_BUS + 1e-12 and BUS_CHECK_ROW["J"] <= J_MAX_A_MM2 + 1e-9
BUS_CHECK_DELTA_KG = BUS_CHECK_KG - BUS_OWNER_KG              # what the rev-2 double sizing put in the BOM (A-45)
# the whole row, adopted and rejected, like-for-like with pd's snapshots: the loom as
# installed plus ops's umbilical. `mass` and `mfg` read THIS; nothing is subtracted.
HARNESS_COMPOSED_KG = HARNESS_MASS_KG + UMBILICAL_MASS_KG
HARNESS_COMPOSED_8V_KG = HARNESS_COMPOSED_KG + HARNESS_8V_DELTA_KG
HARNESS_COMPOSED_DELTA_KG = HARNESS_COMPOSED_KG - pd.HARNESS_MASS
HARNESS_CONVERGED = abs(HARNESS_COMPOSED_DELTA_KG) <= HARNESS_TOL_FRAC * pd.HARNESS_MASS


def harness_report():
    print()
    print("=" * 96)
    print("2a. THE HARNESS — a loom by gauge and length from layer 1's stations")
    print("=" * 96)
    print(f"  rules: {DROP_LIMIT_POWER:.0%} round-trip drop (power), {DROP_LIMIT_BUS:.0%} (propulsion bus), "
          f"J <= {J_MAX_A_MM2:.0f} A/mm^2 bundled (ASSUMED), AWG {AWG_MIN}-{AWG_MAX} (bus to {AWG_MIN_BUS}), signal AWG {AWG_SIGNAL}; "
          f"Manhattan route x {ROUTE_FACTOR:.2f} + {2*SERVICE_LOOP_M:.2f} m loops")
    print(f"  {'run':50s}{'m':>6s}{'A':>6s}{'AWG':>5s}{'drop':>6s}{'A/mm2':>7s}{'wires':>6s}{'kg':>7s}")
    for r in HARNESS:
        awg = f"{r['awg']:d}" if r["awg"] else "-"
        wires = r["n_pwr"] + r["n_sig"] + r["n_coax"]
        print(f"  {r['name']:50s}{r['L']:6.2f}{r['I']:6.1f}{awg:>5s}{r['drop']:6.1%}{r['J']:7.1f}{wires:6d}{r['m']:7.3f}")
    print(f"  {'TOTAL':50s}{HARNESS_L_TOTAL:6.1f}{'':24s}{HARNESS_MASS_KG:7.3f}")
    if HARNESS_OVER_DROP:
        print(_wrap(f"FINDING: {len(HARNESS_OVER_DROP)} run(s) exceed their drop limit at the heaviest gauge allowed: "
                    f"{', '.join(HARNESS_OVER_DROP)}"))
    arch = SERVO_ARCHS[SERVO_ARCH]
    print(_wrap(f"SERVO POWER (R-SYS-16, ADOPTED by layer 1 in pass 2): {arch['label']}. Each run carries dyn's "
                f"{DYN_ACTUATION_P_PEAK_W/SERVO_N:.0f} W per-servo peak [{SIB_SOURCES['servo_peak']}] over the "
                f"regulator's eta {arch['eta']:.2f} plus its {arch['idle_w']:.2f} W idle at {arch['v_dist']:.0f} V, "
                f"sized by the same drop / density / gauge rules; the {SERVO_N} regulators "
                f"({HARNESS_REG_KG:.3f} kg) are a row of the loom."))
    print(_wrap(f"the {SERVO_N} servo runs are {HARNESS_SERVO_KG:.3f} kg + {HARNESS_REG_KG:.3f} kg of regulators, against "
                f"{HARNESS_SERVO_8V_KG:.3f} kg of {SERVO_V:.0f} V runs from the pod: the loom is "
                f"{HARNESS_MASS_KG:.3f} kg against {HARNESS_MASS_8V_KG:.3f} kg for the centralised {SERVO_V:.0f} V loom "
                + (f"({-HARNESS_8V_DELTA_KG:+.3f} kg)." if R_SYS_16_LIGHTER else
                   f"({-HARNESS_8V_DELTA_KG:+.3f} kg): on this aircraft the regulators outweigh the copper they save, "
                   f"and R-SYS-16 does NOT pay for itself in mass (FINDING).")))
    print()
    print("  SERVO-POWER ARCHITECTURES (same stations, same rules; the drawn design first)")
    print(f"  {'architecture':48s}{'':10s}{'AWG':>7s}{'servo kg':>9s}{'loom kg':>9s}{'hotel W':>9s}")
    for k in [SERVO_ARCH] + [k for k in SERVO_ARCHS if k != SERVO_ARCH]:
        rows = HARNESS_BY_ARCH[k]
        srv = [r for r in rows if _is_servo_run(r["name"])]
        awgs = sorted({r["awg"] for r in srv})
        m_srv = sum(r["m"] for r in srv) + sum(r["m"] for r in rows if r["kind"] == "regulator")
        tag = "ADOPTED" if k == SERVO_ARCH else ("REJECTED" if k == SERVO_ARCH_REJECTED else "option")
        print(f"  {SERVO_ARCHS[k]['label'][:48]:48s}{tag:>10s}{'/'.join(str(n) for n in awgs):>7s}{m_srv:9.3f}"
              f"{HARNESS_MASS_BY_ARCH[k]:9.3f}{HOTEL_STATION_BY_ARCH[k]:9.2f}")
    k12 = "12S"
    d12m = HARNESS_MASS_BY_ARCH[k12] - HARNESS_MASS_KG
    d12w = HOTEL_STATION_BY_ARCH[k12] - HOTEL_STATION_W
    if d12m < 0 and d12w < 0:
        verdict = ("it is lighter AND cheaper on station: a lever for R-SYS-16's detail design (its regulators "
                   "see the whole discharge on a 60 V part).")
    elif d12m < 0:
        verdict = (f"it saves copper but costs station power ({d12w * pd.T_ONSTATION_REQ:+.2f} Wh over the "
                   f"{pd.T_ONSTATION_REQ:.1f} h station) and puts the whole discharge on a 60 V part at each "
                   f"servo; the regulated {SERVO_REMOTE_V:.0f} V feed stands.")
    else:
        verdict = f"the regulated {SERVO_REMOTE_V:.0f} V feed stands."
    print(_wrap(f"the raw-bus option is {d12m:+.3f} kg and {d12w:+.2f} W against the adopted "
                f"{SERVO_REMOTE_V:.0f} V feed; " + verdict))
    print()
    bc = BUS_CHECK_ROW
    print(_wrap(f"PROPULSION BUS (pack -> ESC): ONE OWNER, install (A-45). The loom above carries install's cable "
                f"as built, {BUS_OWNER_KG:.3f} kg [{SIB_SOURCES['bus']}]; sys does not size it into the loom. "
                f"CROSS-CHECK only (not carried): at R-PD-MOTOR's rating {pd.MOTOR_POWER_FACTOR:.2f} x "
                f"{pd.MOTOR_I_MAX:.0f} A = {BUS_I_RATED_A:.1f} A on sys's own route ({bc['L']:.2f} m, pack centre to "
                f"ESC) and loom rules, sys would take AWG {bc['awg']} at {bc['drop']:.2%} drop and {bc['J']:.1f} "
                f"A/mm^2 ({'meets' if BUS_SYS_OK else 'FAILS'} the {DROP_LIMIT_BUS:.0%} / {J_MAX_A_MM2:.0f} A/mm^2 "
                f"rules), {BUS_CHECK_KG:.3f} kg with sleeving and routing — {BUS_CHECK_DELTA_KG:+.3f} kg on install's "
                f"figure, the double count rev 2's BOM carried."))
    if INSTALL_BUS:
        ib = INSTALL_BUS
        print(_wrap(f"install sizes its bus on {ib['I']:.1f} A (prop's worst WOT point; {ib['I'] - BUS_I_RATED_A:+.1f} A "
                    f"against the rating), {ib['L1']:.2f} m per conductor, AWG {ib['awg']}, {ib['kg']:.3f} kg "
                    f"[{SIB_SOURCES['bus']}]. At the full {BUS_I_RATED_A:.1f} A its AWG {ib['awg']} gives "
                    f"{ib['drop_rated']:.2%} drop and a {ib['dT_rated']:.1f} K rise: "
                    + ("it MEETS install's own rules at the up-rated current." if ib["ok_at_rated"] else
                       "it FAILS install's own rules at the up-rated current (FINDING for install: size on the "
                       "rating, not the operating point).")))
    print(_wrap(f"THE ROW, one figure for `mass` and `mfg`: HARNESS_MASS_KG {HARNESS_MASS_KG:.3f} kg is the loom as "
                f"installed (sys's runs {HARNESS_LOOM_KG:.3f} = HARNESS_LOOM_KG, install's bus {BUS_OWNER_KG:.3f} = "
                f"HARNESS_BUS_KG); + ops's umbilical {UMBILICAL_MASS_KG:.3f} = HARNESS_COMPOSED_KG "
                f"{HARNESS_COMPOSED_KG:.3f} kg. Nothing is to be subtracted."))
    print(f"  sleeving/lacing {SLEEVE_FACTOR:.0%}, connectors {sum(r['m_conn'] for r in HARNESS):.3f} kg; "
          f"centroid x {HARNESS_X:.3f} m (layer 1: {pd.X_HARNESS_FRAC*pd.L_POD:.3f} m)")
    print(f"  I^2R at the station load {HARNESS_LOSS_STATION_W:.2f} W (not in the hotel: the rail figures are at the load)")
    print(_wrap(f"pd.MASS_ITEMS 'harness' {pd.HARNESS_MASS:.3f} kg = pd.HARNESS_MASS_12S_SERVO "
                f"{pd.HARNESS_MASS_12S_SERVO:.3f} - R-SYS-16 saving {pd.HARNESS_R_SYS_16_SAVING:.3f} (pass-1 aircraft); "
                f"on the {pd.B_SPAN:.2f} m span and {pd.L_POD:.2f} m pod the composed row is {HARNESS_COMPOSED_KG:.3f} kg "
                f"({HARNESS_COMPOSED_DELTA_KG:+.3f} kg) and the saving {HARNESS_R_SYS_16_SAVING_KG:.3f} kg "
                f"({HARNESS_R_SYS_16_SAVING_KG - pd.HARNESS_R_SYS_16_SAVING:+.3f} kg) — `mass` composes it."))
    longest = max(HARNESS, key=lambda r: r["L"])
    print(_wrap(f"the longest run is '{longest['name']}' at {longest['L']:.2f} m: the servo runs along the booms "
                f"and out to {Y_AIL_SERVO:.2f} m of semi-span are where the copper went on the {SERVO_V:.0f} V loom; "
                f"at {SERVO_REMOTE_V:.0f} V the same {DYN_ACTUATION_P_PEAK_W:.0f} W peak takes AWG {longest['awg']} on a "
                f"run that carries {DYN_ACTUATION_P_AVG_W/SERVO_N:.2f} W on average."))


# ─────────────────────────────────────────────── 2b. the pack as a system
GROUP_AH = PACK["P"] * CELL["Ah"]           # Ah per series group, 24P
BAL_PASSIVE_A = 0.15                        # A, a 12S passive (bleed) balancer — ASSUMED class figure
BAL_ACTIVE_A = 1.5                          # A, an active (inductive/capacitive) balancer — ASSUMED class figure
CELL_MATCH_FRAC = 0.01                      # capacity mismatch between graded groups — ASSUMED (1% grading)
DV_DSOC_LOW_V = 0.030                       # V per 1% SOC below ~15% SOC on a Si-anode cell — ASSUMED (steep knee)
DV_DSOC_MID_V = 0.010                       # V per 1% SOC in the mid band — ASSUMED (the Si slope, not the LFP plateau)
HYST_V = 0.080                              # V, Si-anode OCV hysteresis charge/discharge — ASSUMED class figure
R_COLD_FACTOR = 2.5                         # R_dc at +5 C / R_dc at +25 C — ASSUMED
SHUNT_GAIN_ERR = 0.005                      # 0.5% current-sense gain error — ASSUMED class figure
SHUNT_OFFSET_A = 0.03                       # A offset — ASSUMED
ETA_COULOMB = 0.985                         # Ah out / Ah in — ASSUMED
ETA_CHARGER = 0.92                          # AC -> DC — ASSUMED class figure
CHARGER_P_W = 1500.0                        # W, a 12S field charger — ASSUMED choice (30 A at 50.4 V)
CHARGER_P_BIG_W = 3000.0                    # W, the alternative
CHARGE_C_MAX = 0.5                          # C, Si-anode charge-rate ceiling — ASSUMED (announcement-class)
CV_TAIL_FRAC = 0.10                         # of the CC time, spent in constant voltage — ASSUMED
GENSET_L_PER_KWH = 0.55                     # L/kWh, a 2 kVA petrol inverter genset at 3/4 load — class figure
TURNAROUND_MIN = 20.0                       # min pack swap + pre-flight — ASSUMED
T_CHARGE_MIN_C = 5.0                        # C, no lithium charging below this — cell-class rule
I_CRUISE_CELL_A = (P_CRUISE_W / V_BUS_NOM) / PACK["P"]
I_CLIMB_CELL_A = I_CLIMB_A / PACK["P"]
E_RESERVE_WH = pd.MISSION["E_req"] - pd.MISSION["E_use"]     # the 10% held at recovery


def balance_time_h(I_bal):
    return CELL_MATCH_FRAC * GROUP_AH / I_bal


def cutoff_capacity_loss(I_cell, r_factor=1.0):
    """Capacity stranded above the 3.0 V cut by the IR drop under load, as a
    fraction of nominal: dV / (dV/dSOC at the knee)."""
    dv = I_cell * CELL["R_dc"] * r_factor
    return dv, dv / DV_DSOC_LOW_V / 100.0


def soc_error():
    """Coulomb-counting error over a sortie and voltage-lookup error, as
    fractions of nominal capacity and of the reserve."""
    ah_sortie = pd.MISSION["E_use"] / V_BUS_NOM
    t_sortie = (T_CLIMB_S + T_STATION_S + T_DESCENT_S) / S_PER_H
    err_cc_ah = SHUNT_GAIN_ERR * ah_sortie + SHUNT_OFFSET_A * t_sortie
    err_cc = err_cc_ah / GROUP_AH
    err_v_low = HYST_V / DV_DSOC_LOW_V / 100.0
    err_v_mid = HYST_V / DV_DSOC_MID_V / 100.0
    return dict(ah=ah_sortie, t=t_sortie, cc=err_cc, v_low=err_v_low, v_mid=err_v_mid,
                cc_wh=err_cc * E_NOM_WH, v_low_wh=err_v_low * E_NOM_WH)


def charge_case(P_charger):
    ah = pd.DOD_USABLE * GROUP_AH / ETA_COULOMB
    I_lim_cell = CHARGE_C_MAX * CELL["Ah"] * PACK["P"]
    I_charger = P_charger / V_BUS_MAX
    I = min(I_lim_cell, I_charger)
    t_cc = ah / I
    t = t_cc * (1 + CV_TAIL_FRAC)
    E_dc = E_USABLE_WH / ETA_COULOMB
    E_ac = E_dc / ETA_CHARGER
    fuel = E_ac / 1000 * GENSET_L_PER_KWH
    return dict(I=I, I_lim_cell=I_lim_cell, I_charger=I_charger, t=t, E_dc=E_dc, E_ac=E_ac, fuel=fuel,
                limited_by="cell C-rate" if I_lim_cell < I_charger else "charger")


CHARGE = charge_case(CHARGER_P_W)
CHARGE_BIG = charge_case(CHARGER_P_BIG_W)
T_SORTIE_H = (T_PRELAUNCH_S + T_LAUNCH_S + T_CLIMB_S + T_STATION_S + T_DESCENT_S + T_POSTLAND_S) / S_PER_H
PACKS_FOR_CONTINUOUS = math.ceil((CHARGE["t"] + TURNAROUND_MIN / 60) / T_SORTIE_H) + 1
#   sys's own count: ONE aircraft, one charger, no availability or retrieval — a floor
PACKS_FIELD = _bind("packs", ops, "N_PACKS", PACKS_FOR_CONTINUOUS, "ops")
#   the number the field kit carries: `ops` owns it (fleet rotation + availability, v1 cross-audit A-33)
SOC = soc_error()


def pack_system_report():
    print()
    print("=" * 96)
    print("2b. THE PACK AS A SYSTEM — BMS, cut-off, SOC, heater interface, field charging")
    print("=" * 96)
    print(f"  {PACK['S']}S{PACK['P']}P, {GROUP_AH:.1f} Ah per group, {E_NOM_WH:,.0f} Wh nominal / {E_USABLE_WH:,.0f} usable; "
          f"cell current {I_CRUISE_CELL_A:.2f} A cruise, {I_CLIMB_CELL_A:.2f} A climb (rated {CELL['I_cont']:.0f} A)")
    tb_p, tb_a = balance_time_h(BAL_PASSIVE_A), balance_time_h(BAL_ACTIVE_A)
    print(f"  balancing: {CELL_MATCH_FRAC:.0%} group mismatch = {CELL_MATCH_FRAC*GROUP_AH:.2f} Ah; passive {BAL_PASSIVE_A:.2f} A "
          f"needs {tb_p:.1f} h, active {BAL_ACTIVE_A:.1f} A needs {tb_a:.2f} h, against a {CHARGE['t']:.1f} h charge -> "
          f"{'passive suffices' if tb_p <= CHARGE['t'] else 'ACTIVE BALANCING REQUIRED (R-SYS-3)'}")
    for lbl, I, rf in (("cruise, +25 C", I_CRUISE_CELL_A, 1.0), ("climb, +25 C", I_CLIMB_CELL_A, 1.0),
                       (f"cruise, +{T_CHARGE_MIN_C:.0f} C floor (R x {R_COLD_FACTOR})", I_CRUISE_CELL_A, R_COLD_FACTOR),
                       (f"climb, +{T_CHARGE_MIN_C:.0f} C floor", I_CLIMB_CELL_A, R_COLD_FACTOR)):
        dv, loss = cutoff_capacity_loss(I, rf)
        print(f"  cut-off at {V_CELL_CUT_SOFT:.1f} V/cell under load, {lbl:36s}: IR drop {dv*1000:5.1f} mV -> "
              f"{loss:.1%} of nominal stranded ({loss*E_NOM_WH:.0f} Wh)")
    print(_wrap(f"The cut-off is therefore a LOADED-voltage cut on the cruise current, not a rest-OCV cut; "
                f"a BMS that cuts on loaded voltage during a climb at the cold floor would strand "
                f"{cutoff_capacity_loss(I_CLIMB_CELL_A, R_COLD_FACTOR)[1]:.1%} — the cut shall be taken on "
                f"IR-compensated voltage (R-SYS-4)."))
    print()
    s = SOC
    print(f"  SOC estimation over a {s['t']:.2f} h sortie of {s['ah']:.1f} Ah:")
    print(f"    coulomb counting: {SHUNT_GAIN_ERR:.1%} gain + {SHUNT_OFFSET_A*1000:.0f} mA offset -> {s['cc']:.2%} of capacity "
          f"({s['cc_wh']:.0f} Wh)")
    print(f"    voltage lookup:   {HYST_V*1000:.0f} mV hysteresis on {DV_DSOC_LOW_V*1000:.0f} mV/% at the knee -> "
          f"{s['v_low']:.1%} ({s['v_low_wh']:.0f} Wh); on {DV_DSOC_MID_V*1000:.0f} mV/% mid-band -> {s['v_mid']:.0%}")
    print(f"    the reserve is {E_RESERVE_WH:.0f} Wh ({pd.RESERVE_FRAC:.0%}); the coulomb-count error consumes "
          f"{s['cc_wh']/E_RESERVE_WH:.0%} of it, a knee-voltage cross-check {s['v_low_wh']/E_RESERVE_WH:.0%}")
    print(_wrap(f"RISK: every SOC figure above assumes a Si-anode OCV curve stated here as slopes and a "
                f"hysteresis; the curve is unpublished for the cell class (R-PD-CELL). The estimator is a "
                f"coulomb counter re-zeroed at full charge with a knee-voltage backstop; a mid-band voltage "
                f"estimate is worth {s['v_mid']:.0%} and is not used. R-SYS-5 measures the curve."))
    print()
    vc = pd.volume_closure()
    print(f"  heater film interface: two layers, {vc['L2']*1000:.0f} x {vc['W_in']*1000:.0f} x {vc['H2']*1000:.0f} mm block; "
          f"`env` sizes the energy: {ENV_PACK_HEATER_STEADY_W:.1f} W on station at the cold corner [{SIB_SOURCES['film']}];")
    print(f"    the film is switched from the raw bus at {ENV_PACK_HEATER_STEADY_W/V_BUS_NOM:.2f} A steady; the BMS owns the "
          f"+{T_CHARGE_MIN_C:.0f} C charge inhibit and the {pd.T_AMB_MIN:+.0f} C discharge inhibit on the cell sensors")
    print()
    for lbl, c in (("field charger", CHARGE), ("bigger charger", CHARGE_BIG)):
        P_ = CHARGER_P_W if c is CHARGE else CHARGER_P_BIG_W
        print(f"  {lbl} {P_/1000:.1f} kW: {c['I']:.1f} A ({c['limited_by']}-limited; cell allows {c['I_lim_cell']:.0f} A), "
              f"{c['t']:.2f} h to full, {c['E_ac']/1000:.2f} kWh AC, {c['fuel']:.2f} L petrol at {GENSET_L_PER_KWH:.2f} L/kWh")
    print(_wrap(f"sortie {T_SORTIE_H:.2f} h gate to gate; one aircraft on one {CHARGER_P_W/1000:.1f} kW charger "
                f"cycles at least {PACKS_FOR_CONTINUOUS} packs (sys's floor). The field kit carries {PACKS_FIELD} "
                f"[{SIB_SOURCES['packs']}] = {PACKS_FIELD*pd.PACK_MASS:.0f} kg and "
                f"{PACKS_FIELD*E_USABLE_WH/1000:.1f} kWh of packs: `ops` owns the count (A-33)"
                + (f"; its rotation and availability add {PACKS_FIELD - PACKS_FOR_CONTINUOUS:+d} to the floor."
                   if PACKS_FIELD != PACKS_FOR_CONTINUOUS else ".")))
    print(_wrap(f"{E_USABLE_WH/1000:.2f} kWh usable is a lot of energy for a field: the generator runs "
                f"{CHARGE['E_ac']/CHARGER_P_W:.1f} h per sortie at {CHARGER_P_W/1000:.1f} kW, and below "
                f"+{T_CHARGE_MIN_C:.0f} C the pack must be brought up on its own film before the charger is "
                f"allowed to start (R-SYS-6: charge inhibit below +{T_CHARGE_MIN_C:.0f} C cell temperature)."))


# ─────────────────────────────────────────────────────────── 3a. Starlink
R_EARTH = 6371e3
H_SAT = 550e3               # m, Starlink shell 1 altitude (public FCC filing)
EL_MIN_DEG = 25.0           # deg, Starlink user-terminal minimum elevation (public)
F_DN_HZ = 12.0e9            # Ku user downlink, mid-band
F_UP_HZ = 14.25e9           # Ku user uplink, mid-band
C_LIGHT = 299792458.0
A_DRY_ZENITH_DB = 0.04      # dB, ITU-R P.676 dry-air zenith at 12 GHz, sea level — cited curve value
A_WV_ZENITH_DB = 0.10       # dB, water-vapour zenith at 12 GHz, 7.5 g/m^3 — cited curve value
H_DRY_KM = 6.0              # km, dry scale height (P.676 annex 2)
H_WV_KM = 2.0               # km, water-vapour scale height (P.676 annex 2)
K_RAIN_12 = 0.02386         # ITU-R P.838-3, 12 GHz, horizontal
ALPHA_RAIN_12 = 1.1825      # ITU-R P.838-3, 12 GHz, horizontal
RAIN_R001 = {"Nordic (P.837 zone E)": 22.0, "Sahel (P.837 zone N)": 95.0}   # mm/h exceeded 0.01%
RAIN_H_KM = {"Nordic (P.837 zone E)": 2.9, "Sahel (P.837 zone N)": 4.9}     # km, P.839 rain height
SL_FOV_HALF_DEG = 55.0      # deg, the Mini's field of view is 110 deg: half-cone — CITED Starlink Mini spec sheet (rev 6, A-56: was an ASSUMED 50 deg)
SL_UPLINK_MBPS = 12.0       # Mbit/s, sustained uplink a Mini delivers — ASSUMED class figure (spec: "up to")
MWIR_STREAM_MBPS = 3.0      # Mbit/s, 640x512 H.265 — ASSUMED
EO_STREAM_MBPS = 8.0        # Mbit/s, 4K H.265 — ASSUMED
META_MBPS = 0.2             # Mbit/s, KLV metadata + C2 — ASSUMED
ORBIT_BANK_DEG = 20.0       # deg, the station orbit `isr`/`ops` fly — ASSUMED
ENC_SL_GAIN_DB = 0.9        # dB, the encyclopedia's stated altitude gain (CITED, to be re-derived)


def slant_range(el_deg, h_obs):
    e = math.radians(el_deg)
    r0 = R_EARTH + h_obs
    r1 = R_EARTH + H_SAT
    return math.sqrt(r1 * r1 - (r0 * math.cos(e)) ** 2) - r0 * math.sin(e)


def fspl_db(d, f):
    return 20 * math.log10(4 * math.pi * d * f / C_LIGHT)


def gas_atten_db(el_deg, h_obs):
    h_km = h_obs / 1000
    z = A_DRY_ZENITH_DB * math.exp(-h_km / H_DRY_KM) + A_WV_ZENITH_DB * math.exp(-h_km / H_WV_KM)
    return z / math.sin(math.radians(el_deg))


def rain_atten_db(el_deg, h_obs, R, h_rain_km):
    """ITU-R P.838 specific attenuation on the slant path through rain above
    the observer, with the P.618 horizontal reduction factor r = 1/(1+L_G/L_0)."""
    gamma = K_RAIN_12 * R ** ALPHA_RAIN_12
    dh = max(0.0, h_rain_km - h_obs / 1000)
    e = math.radians(el_deg)
    L_s = dh / math.sin(e)
    L_G = L_s * math.cos(e)
    L_0 = 35 * math.exp(-0.015 * min(R, 100.0))
    r = 1 / (1 + L_G / L_0)
    return gamma * L_s * r, gamma, L_s


def starlink_gain_at_altitude(el_deg, climate, h_air=pd.CRUISE_ALT, h_gnd=pd.FIELD_ELEV_DESIGN):
    fs = fspl_db(slant_range(el_deg, h_gnd), F_UP_HZ) - fspl_db(slant_range(el_deg, h_air), F_UP_HZ)
    gas = gas_atten_db(el_deg, h_gnd) - gas_atten_db(el_deg, h_air)
    R, hr = RAIN_R001[climate], RAIN_H_KM[climate]
    rain = rain_atten_db(el_deg, h_gnd, R, hr)[0] - rain_atten_db(el_deg, h_air, R, hr)[0]
    return dict(fspl=fs, gas=gas, rain=rain, total=fs + gas + rain,
                rain_gnd=rain_atten_db(el_deg, h_gnd, R, hr)[0], rain_air=rain_atten_db(el_deg, h_air, R, hr)[0])


SL_GAIN = {c: {el: starlink_gain_at_altitude(el, c) for el in (EL_MIN_DEG, 45.0, 90.0)} for c in RAIN_R001}


def sky_fraction(bank_deg, mask_deg=EL_MIN_DEG, fov_half=SL_FOV_HALF_DEG, n_az=180, n_el=120):
    """Fraction of the sky above the mask that a dorsal flat array (boresight =
    body -z) still sees at a bank angle, by quadrature on solid angle. A proxy
    for satellite availability with a uniform constellation. (Moved here from
    `relay` in rev 6, A-56: `sys` owns the terminal's field of view and `relay`
    imports this; `relay` is downstream of `sys`.)"""
    b = math.radians(bank_deg)
    bore = (0.0, -math.sin(b), math.cos(b))          # tilted toward the low wing (local-level frame, z up)
    cmin = math.cos(math.radians(fov_half))
    seen = total = 0.0
    m = math.radians(mask_deg)
    for i in range(n_el):
        el = m + (math.pi / 2 - m) * (i + 0.5) / n_el
        w = math.cos(el)                               # solid angle weight
        for j in range(n_az):
            az = 2 * math.pi * (j + 0.5) / n_az
            d = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
            total += w
            if d[0] * bore[0] + d[1] * bore[1] + d[2] * bore[2] >= cmin:
                seen += w
    return seen / total


# R-SYS-7 (rev 6, A-56): the station bank is limited by AVAILABILITY, not by a cone angle. Rev 4 took
# the bank at which a 25 deg satellite leaves an ASSUMED 50 deg half-cone (15 deg), which has no
# geometric basis: a 25 deg satellite is outside the cited 55 deg half-cone in LEVEL flight (the cone
# reaches 35 deg elevation) and enters it only on the low-wing side. What the terminal needs is
# satellites in view: the share of the above-mask sky it sees, by solid angle (a uniform-constellation
# proxy, ASSUMED; Starlink's real geometry favours the polar shells overhead).
SKY_AVAIL_MIN = 0.50        # share of the above-mask sky the array must see on station — ASSUMED floor; R-SYS-8 / R-RELAY-3 measure the real one
SKY_LEVEL = sky_fraction(0.0)                       # level flight: closed form (1 - sin(90 - fov)) / (1 - sin mask)
SKY_AT_ORBIT_BANK = sky_fraction(ORBIT_BANK_DEG)    # the station orbit `isr`/`ops` fly


def bank_limit_for_availability(floor=SKY_AVAIL_MIN, hi=80.0):
    """The largest bank (deg) at which sky_fraction() is still at least `floor`: bisection
    (the fraction never rises with bank). 0 if even level flight is below the floor."""
    if sky_fraction(0.0) < floor:
        return 0.0
    lo = 0.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if sky_fraction(mid) >= floor:
            lo = mid
        else:
            hi = mid
    return lo


BANK_LIMIT_SL_DEG = bank_limit_for_availability()     # deg, R-SYS-7: the bank that keeps SKY_AVAIL_MIN of the sky
ORBIT_R_AT_BANK_LIMIT = V_CRUISE_TAS ** 2 / (G0 * math.tan(math.radians(BANK_LIMIT_SL_DEG)))
ORBIT_R_AT_DESIGN_BANK = V_CRUISE_TAS ** 2 / (G0 * math.tan(math.radians(ORBIT_BANK_DEG)))
EL_REACH_LEVEL_DEG = 90.0 - SL_FOV_HALF_DEG          # lowest elevation the array sees in level flight
EL_MIN_IN_DESIGN_BANK = EL_REACH_LEVEL_DEG + ORBIT_BANK_DEG    # on the high-wing side
DOPPLER_AC_HZ = V_CRUISE_TAS / C_LIGHT * F_UP_HZ
V_SAT = math.sqrt(G0 * R_EARTH ** 2 / (R_EARTH + H_SAT))
DOPPLER_SAT_HZ = V_SAT / C_LIGHT * F_UP_HZ
UPLINK_NEED_MBPS = MWIR_STREAM_MBPS + EO_STREAM_MBPS + META_MBPS


def wing_shadow():
    """Elevation, seen from the terminal's top face centre, of the wing's
    crest at the root (max thickness station) and of the tip."""
    z_t = pd.Z_STARLINK + pd.STARLINK_T / 2
    x_t = pd.X_STARLINK
    x_crest = pd.X_LE_ROOT + pd.XC_MAX_T * pd.C_ROOT
    z_crest = pd.Z_WING + 0.5 * pd.TC_WING * pd.C_ROOT
    el_aft = math.degrees(math.atan2(z_crest - z_t, x_crest - x_t))
    z_tip = pd.Z_WING + (pd.B_SPAN / 2) * math.tan(math.radians(pd.DIHEDRAL)) + 0.5 * pd.TC_WING * pd.C_TIP
    el_side = math.degrees(math.atan2(z_tip - z_t, math.hypot(pd.B_SPAN / 2, x_crest - x_t)))
    return el_aft, el_side


def starlink_report():
    print()
    print("=" * 96)
    print("3a. STARLINK FROM 3,200 m AGL — the encyclopedia's 0.9 dB, re-derived")
    print("=" * 96)
    print(f"  shell {H_SAT/1000:.0f} km, min elevation {EL_MIN_DEG:.0f} deg, uplink {F_UP_HZ/1e9:.2f} GHz; "
          f"aircraft at {pd.CRUISE_ALT:,.0f} m vs a ground terminal at {pd.FIELD_ELEV_DESIGN:,.0f} m")
    print(f"  {'climate':26s}{'el':>5s}{'slant km':>10s}{'dFSPL':>7s}{'dGas':>7s}{'rain gnd':>9s}{'rain air':>9s}{'dRain':>7s}{'TOTAL dB':>9s}")
    for c in RAIN_R001:
        for el in (EL_MIN_DEG, 45.0, 90.0):
            g = SL_GAIN[c][el]
            print(f"  {c:26s}{el:5.0f}{slant_range(el, pd.CRUISE_ALT)/1000:10.0f}{g['fspl']:7.3f}{g['gas']:7.3f}"
                  f"{g['rain_gnd']:9.2f}{g['rain_air']:9.2f}{g['rain']:7.2f}{g['total']:9.2f}")
    nord = SL_GAIN["Nordic (P.837 zone E)"][EL_MIN_DEG]
    sah = SL_GAIN["Sahel (P.837 zone N)"][EL_MIN_DEG]
    print(_wrap(f"Free-space and gaseous gains are {nord['fspl']+nord['gas']:.2f} dB at {EL_MIN_DEG:.0f} deg — "
                f"the altitude buys almost nothing in clear air. The link is 'nearly free' at altitude for one "
                f"reason: at {pd.CRUISE_ALT:,.0f} m the aircraft is ABOVE the {RAIN_H_KM['Nordic (P.837 zone E)']:.1f} km "
                f"Nordic rain height, so the {nord['rain_gnd']:.1f} dB of 0.01%-rain fade a ground terminal "
                f"sees at {EL_MIN_DEG:.0f} deg does not exist for it; in the Sahel it is still inside the "
                f"{RAIN_H_KM['Sahel (P.837 zone N)']:.1f} km rain column and keeps {sah['rain_air']:.1f} of "
                f"{sah['rain_gnd']:.1f} dB. The encyclopedia's {ENC_SL_GAIN_DB:.1f} dB matches neither corner "
                f"as a fade figure; it is of the order of the clear-air gain at zenith plus a fraction of a dB "
                f"of cloud, and should be read as 'clear air, zenith', not as a rain margin."))
    print()
    el_aft, el_side = wing_shadow()
    print(f"  field of view: array half-cone {SL_FOV_HALF_DEG:.0f} deg (CITED, Starlink Mini spec sheet: 110 deg) -> clear sky needed above "
          f"{90-SL_FOV_HALF_DEG:.0f} deg elevation; wing crest aft at {el_aft:.1f} deg, wing tip at {el_side:.1f} deg "
          f"-> {'CLEAR' if max(el_aft, el_side) < 90 - SL_FOV_HALF_DEG else 'SHADOWED'} in level flight")
    print(f"  availability (R-SYS-7, rev 6): the array sees {SKY_LEVEL:.1%} of the sky above the {EL_MIN_DEG:.0f} deg mask in level flight "
          f"(the cone reaches {EL_REACH_LEVEL_DEG:.0f} deg elevation, so a {EL_MIN_DEG:.0f} deg satellite is outside it) and "
          f"{SKY_AT_ORBIT_BANK:.1%} in the {ORBIT_BANK_DEG:.0f} deg orbit (ASSUMED bank): on the high-wing side the reach rises to "
          f"{EL_MIN_IN_DESIGN_BANK:.0f} deg")
    print(f"        floor {SKY_AVAIL_MIN:.0%} of the above-mask sky (ASSUMED; R-SYS-8 measures it) holds to {BANK_LIMIT_SL_DEG:.1f} deg of bank: "
          f"orbit radius at {V_CRUISE_TAS:.1f} m/s {ORBIT_R_AT_DESIGN_BANK:.0f} m at {ORBIT_BANK_DEG:.0f} deg, "
          f"{ORBIT_R_AT_BANK_LIMIT:.0f} m at the availability limit -> R-SYS-7 (`ops`/`isr`)")
    print(f"  Doppler: aircraft {DOPPLER_AC_HZ:.0f} Hz at {V_CRUISE_TAS:.1f} m/s vs the satellite's own "
          f"{DOPPLER_SAT_HZ/1000:.0f} kHz at {V_SAT/1000:.2f} km/s ({DOPPLER_AC_HZ/DOPPLER_SAT_HZ:.2%}) — trivial, "
          f"the modem tracks the satellite")
    print(f"  uplink: MWIR {MWIR_STREAM_MBPS:.0f} + EO {EO_STREAM_MBPS:.0f} + metadata {META_MBPS:.1f} = "
          f"{UPLINK_NEED_MBPS:.1f} Mbit/s against {SL_UPLINK_MBPS:.0f} Mbit/s sustained (ASSUMED) -> margin "
          f"{SL_UPLINK_MBPS/UPLINK_NEED_MBPS - 1:+.0%}; R-SYS-8 measures it at {EL_MIN_DEG:.0f} deg with the fairing on")


# ───────────────────────────────────────────────────── 3b. C2 / telemetry
F_C2_HZ = 915e6             # Hz, the stated C2 band — ASSUMED (allocation is `ops`' problem)
P_C2_TX_DBM = 10 * math.log10(C2_TX_RF_W * 1000)
G_AC_DBI = 2.0              # dBi, a mast dipole/monopole — ASSUMED
G_GCS_DBI = 12.0            # dBi, a GCS Yagi on a mast — ASSUMED
L_CABLE_DB = 1.0            # dB each end — ASSUMED
NF_DB = 5.0                 # dB receiver noise figure — ASSUMED class figure
BW_C2_HZ = 200e3            # Hz, the modem's noise bandwidth at the base rate
RATE_C2_BPS = 115200.0      # bit/s, GFSK base rate — ASSUMED class figure
SNR_REQ_DB = 12.0           # dB for the base waveform at 1e-5 BER — ASSUMED class figure
FADE_MARGIN_DB = 10.0       # dB, LOS air-ground with ground multipath — ASSUMED design rule
H_GCS_M = 10.0              # m, the GCS antenna mast — ASSUMED
H_LOW_UAV_AGL = 300.0       # m, the low Fischer 26 the relay serves — ASSUMED
K_EARTH = 4.0 / 3.0
TELEM_RATE_BPS = 2000.0     # bit/s, the mean telemetry the aircraft must emit — ASSUMED (2 Hz x ~125 B)
BURST_RATES_BPS = (RATE_C2_BPS, 1.0e6, 4.0e6)
SILENCE_S = (60.0, 300.0, 900.0)


def radio_horizon_m(h1, h2):
    return math.sqrt(2 * K_EARTH * R_EARTH * h1) + math.sqrt(2 * K_EARTH * R_EARTH * h2)


def sensitivity_dbm(rate_bps=RATE_C2_BPS):
    bw = BW_C2_HZ * rate_bps / RATE_C2_BPS
    return -174 + 10 * math.log10(bw) + NF_DB + SNR_REQ_DB


def c2_budget(d_m, g_rx=G_GCS_DBI, rate_bps=RATE_C2_BPS, f=F_C2_HZ):
    rx = P_C2_TX_DBM + G_AC_DBI + g_rx - 2 * L_CABLE_DB - fspl_db(d_m, f)
    return rx, rx - sensitivity_dbm(rate_bps)


def range_at_margin(margin_db, g_rx=G_GCS_DBI, rate_bps=RATE_C2_BPS):
    """Bisection on distance for a stated margin over sensitivity."""
    lo, hi = 1.0, 1e7
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        if c2_budget(mid, g_rx, rate_bps)[1] > margin_db:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


# ───────────────────────────────────────────────────── 3c. MANET radio tiers (rev 5)
# Handover 2026-10-07 section 2.2: the relay is budgeted on the fleet's MANET
# radios by procurement tier (fischer26-whitepaper / fischer26-avionics), not on
# the C2 placeholder above. The radio's interface to the airframe is common
# (Ethernet to the Jetson, MAVLink2 on the Cube's SERIAL2), so a tier is a part
# swap. Each point is (label, bandwidth Hz, user throughput bit/s, sensitivity
# dBm, provenance). CITED = printed in the vendor document named in `src`;
# DERIVED = scaled from a cited figure by the stated rule; ASSUMED = class figure.
# A tier is the radio only: antennas stay the 2 dBi omni of the C2 budget at both
# ends so that the tables isolate what the radio changes.
def _pts_microhard():
    # pMDDL2450 brochure Rev 1.3.0 prints a throughput and an 'optimal MRC' sensitivity for every
    # modulation at 8 and 4 MHz, 2x2 MIMO on, 30 dBm (read through a text extraction of the PDF in
    # revision 6, cross-checked against the ARK-hosted Rev 1.2.0 and the SWP Rev 1.0.1 brochures;
    # re-read the PDF pages before quoting). Revision 5 held only three of these points.
    t8 = [("BPSK 1/2", 3.0, -99.5), ("QPSK 1/2", 5.9, -98.0), ("QPSK 3/4", 8.8, -96.0), ("16QAM 1/2", 11.6, -92.0),
          ("16QAM 3/4", 17.1, -90.0), ("64QAM 2/3", 22.8, -85.0), ("64QAM 3/4", 25.5, -83.5), ("64QAM 5/6", 27.8, -81.0)]
    t4 = [("BPSK 1/2", 1.51, -102.5), ("QPSK 1/2", 2.98, -101.0), ("QPSK 3/4", 4.4, -99.0), ("16QAM 1/2", 5.8, -95.5),
          ("16QAM 3/4", 8.6, -93.0), ("64QAM 2/3", 11.4, -88.0), ("64QAM 3/4", 12.8, -86.0), ("64QAM 5/6", 14.0, -83.5)]
    src = "CITED (Microhard pMDDL2450 brochure Rev 1.3.0 table, 2x2 MIMO on)"
    return ([("4 MHz " + m, 4e6, r * 1e6, s, src) for m, r, s in t4] +
            [("8 MHz " + m, 8e6, r * 1e6, s, src) for m, r, s in t8])


def _pts_silvus(sens_5mhz, label):
    # Silvus datasheets print sensitivity at 5 MHz (and an optional 1.25 MHz figure) and
    # "up to 100 Mbit/s (adaptive)" at 20 MHz. The MCS table is not public. Noise-limited
    # scaling 10 log(BW) from the 5 MHz figure (DERIVED; Silvus's own 5 MHz to 1.25 MHz step is
    # exactly 6.02 dB, 802.11 has the same 3 dB per halving); the lowest MCS carries 1/20 of the
    # adaptive maximum at that bandwidth (DERIVED; revision 5 used 1/10, which holds only for a
    # single-stream radio: extra spatial streams raise the top rate and leave the lowest alone, and
    # Silvus's 100 Mbit/s at 20 MHz is 77% of a 2-stream or 38% of a 4-stream PHY rate, which
    # puts the lowest MCS at about 4-5 Mbit/s; the bracket is 1/10 to 1/40, so 1/20 is central,
    # not a datasheet figure); the top point carries the 18.5 dB SNR step Microhard's table shows
    # from BPSK 1/2 to 64QAM 5/6 (the 802.11 minimum-sensitivity spread is 17 dB, theory 19-20 dB;
    # a 2- or 4-stream top rate may need 3-6 dB more, so the top point is an optimistic single-stream figure).
    r20 = 100.0e6
    LOWEST = 1.0 / 20.0
    s20 = sens_5mhz + 10 * math.log10(20 / 5)
    return [("1.25 MHz lowest MCS", 1.25e6, r20 * (1.25 / 20) * LOWEST, sens_5mhz - 10 * math.log10(5 / 1.25) - 0.0, "DERIVED from the 5 MHz figure (datasheet prints -108 dBm for SC4400E, -107 dBm for SL5200)"),
            ("5 MHz lowest MCS", 5e6, r20 * (5 / 20) * LOWEST, sens_5mhz, "CITED (%s datasheet)" % label),
            ("20 MHz lowest MCS", 20e6, r20 * LOWEST, s20, "DERIVED"),
            ("20 MHz top MCS", 20e6, r20, s20 + 18.5, "ASSUMED SNR step; 100 Mbit/s CITED")]


RADIO_TIERS = {
    "A": dict(
        name="Tier A: pMDDL2450 class, 2.4 GHz, 1 W",
        f_hz=2.44e9, ptx_dbm=30.0, dc_w=pd.RADIO_DC_W_BY_TIER["A"], mass_kg=pd.RADIO_KG_BY_TIER["A"], eur=(80.0, 200.0), itar=False,
        starlink=False, pts=_pts_microhard(),
        src=("Microhard pMDDL2450 brochure Rev 1.3.0 (microhardcorp.com): 2.402-2.478 GHz, up to 1 W, 7-30 V enclosed, "
             "165 g enclosed. DC draw is NOT printed by Microhard in any brochure or manual retrieved; the closest "
             "measured and claimed analogues (UAVOS pMDDL carrier 11-12 W at 30 dBm, Doodle Labs Mini-OEM 2.4 GHz 8 W peak, "
             "Radioforce RFOB-302 8 W typical, Mobilicom 12-13 W) put a continuously transmitting 1 W radio at about 8 W "
             "(11 W peak): 8 W is booked, ASSUMED on those analogues; the unit must be bench-logged (R-RELAY-9). EUR 80-200 is the whitepaper's class figure for Chinese-built units; Microhard itself is "
             "Canadian, so the datasheet figures are the class reference, not the fitted part's"),
        note="no Starlink on the airframe: the chain is the only backhaul"),
    "B1": dict(
        name="Tier B (low power): Silvus SC4400E class, 2.4 GHz, 1 W",
        f_hz=2.44e9, ptx_dbm=30.0, dc_w=pd.RADIO_DC_W_BY_TIER["B1"], mass_kg=pd.RADIO_KG_BY_TIER["B1"], eur=(2500.0, 3500.0), itar=True,
        starlink=True, pts=_pts_silvus(-102.0, "SC4400E"),
        src=("Silvus StreamCaster 4400E datasheet (2026-03): 300 MHz-6 GHz by band code, 1 mW-8 W native (SC4480), "
             "-102 dBm at 5 MHz, up to 100 Mbit/s adaptive, 9-20 VDC, 8-24 W at 1 W TX, 258 g. Band 2.4 GHz is an "
             "assumed band-code choice. EUR 2,500-3,500 from the whitepaper"),
        note="Starlink Mini egress per node"),
    "B8": dict(
        name="Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8 W",
        f_hz=2.44e9, ptx_dbm=39.0, dc_w=pd.RADIO_DC_W_BY_TIER["B8"], mass_kg=pd.RADIO_KG_BY_TIER["B8"], eur=(2500.0, 3500.0), itar=True,
        starlink=True, pts=_pts_silvus(-102.0, "SC4400E"),
        src="same datasheet: 8 W native on the SC4480, 8-43 W at 8 W TX",
        note="Starlink Mini egress per node"),
    "Bp": dict(
        name="Tier B+: Silvus SL5200 class, L-band 1.4 GHz, 2 W",
        f_hz=1.395e9, ptx_dbm=33.0, dc_w=pd.RADIO_DC_W_BY_TIER["Bp"], mass_kg=pd.RADIO_KG_BY_TIER["Bp"], eur=(2500.0, 3500.0), itar=True,
        starlink=True, pts=_pts_silvus(-101.0, "SL5200"),
        src=("Silvus StreamCaster LITE 5200 SL5200 datasheet: L-band 1350-1440 MHz, S-band 2200-2500 MHz, 1 mW-2 W native "
             "(4 W effective with beamforming), -101 dBm at 5 MHz, 100 Mbit/s adaptive, 9-32 VDC, 4-13 W at 2 W TX, "
             "52 g with shields; the datasheet marks the spectrum-dominance features ITAR-controlled. The handover's '12 W mil-band' is NOT "
             "on this datasheet; price is quote-only, the SC4400 band is ASSUMED"),
        note="Starlink Mini egress per node"),
}
# RADIO_BASELINE (set near the top of this file from pd.RADIO_TIER) is the tier `mfg` prices, the phases carry and `relay` measures the other tiers against.
RELAY_PLACEHOLDER_W = MAST_POD_N * (RELAY_RF_W / PA_ETA + RELAY_MODEM_W)   # the rev 4 mast_relay row, 12 V rail
# One MANET radio per airframe, on the 12 V rail, in the load table under its own key so that
# phase_load() can price a tier without touching the frozen rev 4 phases. The datasheet's
# upper draw at the stated transmit power is booked as continuous (conservative: the relay
# is on in every phase).
for _k, _r in RADIO_TIERS.items():
    LOAD_BY_KEY["manet_" + _k] = ("MANET radio, " + _r["name"], "12V", dict(on=_r["dc_w"]), "vendor datasheet, see RADIO_TIERS")


def radio_rx_dbm(d_m, radio, g_ac=G_AC_DBI, g_rx=G_AC_DBI):
    r = RADIO_TIERS[radio]
    return r["ptx_dbm"] + g_ac + g_rx - 2 * L_CABLE_DB - fspl_db(d_m, r["f_hz"])


def radio_point_for(rate_bps, radio):
    """The most sensitive operating point whose user throughput is at least rate_bps."""
    ok = [p for p in RADIO_TIERS[radio]["pts"] if p[2] >= rate_bps]
    return min(ok, key=lambda p: p[3]) if ok else None


def radio_range_at_margin(margin_db, radio, rate_bps, g_ac=G_AC_DBI, g_rx=G_AC_DBI):
    """Free-space range at a margin over the sensitivity of the best point that carries rate_bps; 0 if none does."""
    pt = radio_point_for(rate_bps, radio)
    if pt is None:
        return 0.0
    lo, hi = 1.0, 1e7
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        if radio_rx_dbm(mid, radio, g_ac, g_rx) - pt[3] > margin_db:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


D_HORIZON_GCS = radio_horizon_m(pd.H_AGL_DESIGN, H_GCS_M)
D_HORIZON_RELAY = radio_horizon_m(pd.H_AGL_DESIGN, H_LOW_UAV_AGL)
C2_RANGE_M = min(D_HORIZON_GCS, range_at_margin(FADE_MARGIN_DB))
RELAY_RANGE_M = min(D_HORIZON_RELAY, range_at_margin(FADE_MARGIN_DB, g_rx=G_AC_DBI))


def burst_case(T_silent, R_burst):
    """Buffer for T_silent, then burst the backlog at R_burst."""
    bits = TELEM_RATE_BPS * T_silent
    t_burst = bits / R_burst
    duty = t_burst / (T_silent + t_burst)
    P_tx = C2_RX_W + C2_TX_RF_W / PA_ETA
    e_per_h = (P_tx * duty + C2_RX_W * (1 - duty))          # W mean
    rng = min(D_HORIZON_GCS, range_at_margin(FADE_MARGIN_DB, rate_bps=R_burst))
    return dict(t_burst=t_burst, duty=duty, P_mean=e_per_h, rng=rng)


def c2_report():
    print()
    print("=" * 96)
    print("3b. C2 / TELEMETRY VIA THE MAST GIMBALS — Friis at a stated band, and EMCON")
    print("=" * 96)
    print(f"  {F_C2_HZ/1e6:.0f} MHz, {C2_TX_RF_W:.0f} W ({P_C2_TX_DBM:.0f} dBm) into a {G_AC_DBI:.0f} dBi mast; GCS {G_GCS_DBI:.0f} dBi "
          f"on a {H_GCS_M:.0f} m mast; cables {L_CABLE_DB:.0f} dB each; NF {NF_DB:.0f} dB, {RATE_C2_BPS/1000:.1f} kbit/s in "
          f"{BW_C2_HZ/1000:.0f} kHz, SNR {SNR_REQ_DB:.0f} dB -> sensitivity {sensitivity_dbm():.1f} dBm")
    print(f"  radio horizon from {pd.H_AGL_DESIGN:,.0f} m AGL to a {H_GCS_M:.0f} m mast: {D_HORIZON_GCS/1000:.0f} km "
          f"(4/3 Earth); to a {H_LOW_UAV_AGL:.0f} m AGL relay client: {D_HORIZON_RELAY/1000:.0f} km")
    for lbl, d, g in (("at the GCS horizon", D_HORIZON_GCS, G_GCS_DBI),
                      ("at 100 km", 100e3, G_GCS_DBI), ("at 50 km", 50e3, G_GCS_DBI),
                      ("relay-down at 100 km (dipole to dipole)", 100e3, G_AC_DBI)):
        rx, m = c2_budget(d, g)
        print(f"    {lbl:40s} FSPL {fspl_db(d, F_C2_HZ):6.1f} dB  rx {rx:7.1f} dBm  margin {m:+6.1f} dB "
              f"{'MET' if m >= FADE_MARGIN_DB else 'below the ' + format(FADE_MARGIN_DB, '.0f') + ' dB fade rule'}")
    print(f"  C2 range at {FADE_MARGIN_DB:.0f} dB fade margin: {C2_RANGE_M/1000:.0f} km "
          f"({'horizon-limited' if C2_RANGE_M >= D_HORIZON_GCS - 1 else 'power-limited'}); relay-down "
          f"{RELAY_RANGE_M/1000:.0f} km ({'horizon' if RELAY_RANGE_M >= D_HORIZON_RELAY - 1 else 'power'}-limited)")
    print()
    print(f"  EMCON buffer-and-burst: {TELEM_RATE_BPS/1000:.0f} kbit/s of telemetry, buffered T_s then burst at R_b")
    print(f"  {'T_s s':>8s}{'R_b kbit/s':>12s}{'burst s':>9s}{'emit duty':>11s}{'radio W':>9s}{'range km':>10s}")
    for Ts in SILENCE_S:
        for Rb in BURST_RATES_BPS:
            b = burst_case(Ts, Rb)
            print(f"  {Ts:8.0f}{Rb/1000:12.0f}{b['t_burst']:9.2f}{b['duty']:11.2%}{b['P_mean']:9.2f}{b['rng']/1000:10.0f}")
    b0 = burst_case(SILENCE_S[0], BURST_RATES_BPS[0])
    b2 = burst_case(SILENCE_S[2], BURST_RATES_BPS[2])
    print(_wrap(f"Emission time falls from {b0['duty']:.1%} to {b2['duty']:.2%} of the sortie between the first and "
                f"last rows; the energy cost is {b0['P_mean']-b2['P_mean']:+.2f} W of mean radio draw — nothing. What a "
                f"wide burst costs is SENSITIVITY: at {BURST_RATES_BPS[2]/1e6:.0f} Mbit/s the same 1 W reaches "
                f"{b2['rng']/1000:.0f} km at the fade rule, not {C2_RANGE_M/1000:.0f}. The EMCON trade is range "
                f"for silence, not energy for silence."))


# ───────────────────────────────────────────────── 4. aeroservoelastic
# The roll loop against the first antisymmetric wing bending and the boom
# bending. Placeholders: the roll mode from layer 2's Clp on an inertia summed
# from layer 1's mass statement (`dyn` publishes the real one, CITED beside
# it), the wing mode by Rayleigh on layer 2's spar (`flutter` publishes it).
SERVO_BW_HZ = 6.0           # Hz, -3 dB small-signal bandwidth of a digital servo — ASSUMED class figure
SERVO_ZETA = 0.7
T_DELAY_S = 0.0175          # s, IMU sample + control frame + servo pulse latency — ASSUMED
ZETA_STRUCT = 0.02          # structural damping ratio — ASSUMED class figure
G_MODE = 0.15               # modal gain at the gyro relative to the rigid DC roll-rate gain — ASSUMED
NOTCH_ZETA_Z = 0.02         # notch numerator damping (depth with the denominator)
NOTCH_ZETA_P = 0.30         # notch denominator damping (width)
GM_STRUCT_DB = 8.0          # dB, MIL-F-9490D structural-mode gain margin
GM_RIGID_DB, PM_RIGID_DEG = 6.0, 45.0    # MIL-F-9490D rigid-loop margins
XOVER_RULE = 5.0            # crossover no higher than f1 / 5 — ASSUMED design rule
ROLL_CTRL_RULE = 2.0        # crossover at least this x the roll-mode break to control it — ASSUMED
RHO_CR = pd.RHO_CR
Q_CRUISE = 0.5 * RHO_CR * V_CRUISE_TAS ** 2


def roll_inertia():
    """I_xx = sum m (y^2 + z^2) from layer 1's mass statement with the wing
    and tail rows spread spanwise. A placeholder for `dyn`'s figure."""
    ys = [pd.B_SPAN / 2 * i / (sd.NSTATION - 1) for i in range(sd.NSTATION)]
    dy = ys[1] - ys[0]
    num = sum(sd.chord_planform(y) * y * y * dy for y in ys)
    den = sum(sd.chord_planform(y) * dy for y in ys)
    y2_wing = num / den
    _, _, z_cg = pd.statement()
    I = 0.0
    parts = {}
    for name, m, x, z, _b in pd.MASS_ITEMS:
        dz = z - z_cg
        if name.startswith("wing structure"):
            y2 = y2_wing
        elif name.startswith("mast gimbals"):
            y2 = pd.Y_MAST_GIMBAL ** 2
        elif name.startswith("tail booms"):
            y2 = Y_BOOM ** 2
        elif name.startswith("servos"):
            y2 = 0.4 * Y_AIL_SERVO ** 2
        else:
            y2 = (pd.D_POD_EQ / 4) ** 2
        parts[name] = m * (y2 + dz * dz)
        I += parts[name]
    return I, parts, y2_wing


def _parts(parts, prefix):
    """Sum of the inertia parts whose mass-row name starts with `prefix` (rows
    are looked up by prefix: re-baseline 2 renamed the wing row)."""
    return sum(v for k, v in parts.items() if k.startswith(prefix))


I_XX_PLACEHOLDER, I_XX_PARTS, _Y2_WING = roll_inertia()
I_XX_WING = _parts(I_XX_PARTS, "wing structure") + _parts(I_XX_PARTS, "mast gimbals")
CL_DA, CLP, PB2V, _P = sd.roll_authority()
L_P_DIM = CLP * Q_CRUISE * pd.S_REF * pd.B_SPAN * pd.B_SPAN / (2 * V_CRUISE_TAS)   # N m / (rad/s)
L_DA_DIM = CL_DA * Q_CRUISE * pd.S_REF * pd.B_SPAN                                   # N m / rad
ROLL_TAU_PLACEHOLDER = I_XX_PLACEHOLDER / (-L_P_DIM)
DYN_I_XX = _bind("ixx", dyn, "I_XX", I_XX_PLACEHOLDER, "dyn")          # kg m^2 (v1 cross-audit A-35)
DYN_ROLL_TAU_S = _bind("tau_r", dyn, "ROLL_TAU", ROLL_TAU_PLACEHOLDER, "dyn")   # s
DYN_SPIRAL_T2_S = _bind("spiral", dyn, "SPIRAL_T2", float("nan"), "dyn")      # s, reported only
ROLL_TAU_S = DYN_ROLL_TAU_S                 # the roll mode the loop is shaped on: dyn's, else the placeholder
ROLL_BREAK_RAD_S = 1 / ROLL_TAU_S
K_RIGID_DC = L_DA_DIM / (-L_P_DIM)          # rad/s of roll rate per rad of aileron, steady


def wing_f1_rayleigh():
    """First cantilever bending of one wing by Rayleigh's quotient on the
    static self-weight deflection, with layer 2's spar cap taper and the mast
    gimbal as a point mass. PLACEHOLDER — `flutter` publishes the real one."""
    ys, w, sh, mo = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    spar = sd.spar_size(mo[0], sh[0])
    dy = ys[1] - ys[0]
    M0 = mo[0]
    EI = []
    for y, M in zip(ys, mo):
        h = 0.86 * pd.TC_WING * sd.chord_planform(y)
        A = spar["A_cap"] * max(sd.CAP_TAPER_FLOOR, M / M0)
        EI.append(sd.E_UD * 2 * A * (h / 2) ** 2)
    m_lin = [pd.WING_KG_M2 * sd.chord_planform(y) for y in ys]
    pm = {min(range(len(ys)), key=lambda i: abs(ys[i] - pd.Y_MAST_GIMBAL)): pd.MAST_GIMBAL_MASS}
    # shear and moment from self weight (tip inboard)
    shear, moment = [0.0] * len(ys), [0.0] * len(ys)
    acc = 0.0
    for i in range(len(ys) - 1, -1, -1):
        acc += m_lin[i] * G0 * dy + pm.get(i, 0.0) * G0
        shear[i] = acc
    acc = 0.0
    for i in range(len(ys) - 1, -1, -1):
        acc += shear[i] * dy
        moment[i] = acc
    slope, defl, w_y = 0.0, 0.0, []
    for i in range(len(ys)):
        slope += moment[i] / EI[i] * dy
        defl += slope * dy
        w_y.append(defl)
    num = sum((m_lin[i] * dy + pm.get(i, 0.0)) * G0 * w_y[i] for i in range(len(ys)))
    den = sum((m_lin[i] * dy + pm.get(i, 0.0)) * w_y[i] ** 2 for i in range(len(ys)))
    f_cant = math.sqrt(num / den) / (2 * math.pi)
    return f_cant, w_y[-1]


WING_F1_HZ_PLACEHOLDER, _TIP_SAG = wing_f1_rayleigh()
# antisymmetric bending on a fuselage of finite roll inertia: two-inertia model
WING_F1_ANTI_HZ = WING_F1_HZ_PLACEHOLDER * math.sqrt(1 + I_XX_WING / (I_XX_PLACEHOLDER - I_XX_WING))
BOOM_F1_HZ = sd.boom_sizing(sd.tail_load_ult()[0] / 2)["f1"]     # layer 2's BARE tube (no tail on it)
# the modes the loop is shaped on (re-baseline 2, v1 cross-audit A-34): `flutter`'s
# published wing notch and its LOADED boom mode (the tail on the booms); the
# placeholders above are the fallback and the cross-check
WING_F1_HZ = _bind("wing_f1", flutter, "NOTCH_WING_HZ", WING_F1_ANTI_HZ, "flutter")
BOOM_F1_LOADED_HZ = _bind("boom_f1", flutter, "F_TAIL_HEAVE", BOOM_F1_HZ, "flutter")
TAIL_ROLL_HZ = _bind("tail_roll", flutter, "F_TAIL_ROLL", float("nan"), "flutter")   # reported only
F_STRUCT_HZ = min(WING_F1_HZ, BOOM_F1_LOADED_HZ)
F_STRUCT_PLACEHOLDER_HZ = min(WING_F1_ANTI_HZ, BOOM_F1_HZ)          # what v1 shaped the loop on
# the wing mode's BAND (cross-audit A-49): the loop must hold its structural margin
# with the mode anywhere in it — flutter's skin band + 2 x the GVT tolerance, and,
# after R-FCS-2 / R-SD-GVT-1, +/- the GVT tolerance about the measured mode
GVT_TOL = _bind("gvt_tol", flutter, "GVT_TOL", 0.10, "flutter")                 # the customary GVT acceptance
WING_BAND_BW_HZ = _bind("wing_bw", flutter, "NOTCH_WING_BW_HZ", 2 * 2 * GVT_TOL * WING_F1_HZ, "flutter")
F_WING_BAND = (WING_F1_HZ - WING_BAND_BW_HZ / 2, WING_F1_HZ + WING_BAND_BW_HZ / 2)
F_WING_BAND_GVT = (WING_F1_HZ * (1 - GVT_TOL), WING_F1_HZ * (1 + GVT_TOL))


def loop(s, K, wc_notch=None, with_struct=True, f_mode_hz=None, zz=NOTCH_ZETA_Z, zp=NOTCH_ZETA_P):
    """Open-loop roll-rate transfer function at complex s: gyro/aileron plant
    (rigid + structural path, the mode at f_mode_hz — default the nominal wing
    mode) x servo x delay x notch (centre wc_notch, damping zz/zp) x K."""
    plant = K_RIGID_DC * ROLL_BREAK_RAD_S / (s + ROLL_BREAK_RAD_S)
    if with_struct:
        w1 = 2 * math.pi * (WING_F1_HZ if f_mode_hz is None else f_mode_hz)
        plant += G_MODE * K_RIGID_DC * (s * w1) / (s * s + 2 * ZETA_STRUCT * w1 * s + w1 * w1)
    ws = 2 * math.pi * SERVO_BW_HZ
    servo = ws * ws / (s * s + 2 * SERVO_ZETA * ws * s + ws * ws)
    delay = cmath.exp(-s * T_DELAY_S)
    notch = 1.0
    if wc_notch is not None:
        wn = wc_notch
        notch = (s * s + 2 * zz * wn * s + wn * wn) / (s * s + 2 * zp * wn * s + wn * wn)
    return K * plant * servo * delay * notch


def gain_for_crossover(wc, notch=None):
    return 1.0 / abs(loop(1j * wc, 1.0, notch, with_struct=False))


def margins(K, notch=None):
    """Phase margin at crossover, gain at the structural mode, gain margin at
    the -180 crossing. Frequencies swept on a log grid."""
    ws = [10 ** (-1 + 4 * i / 1200) for i in range(1201)]
    mags = [abs(loop(1j * w, K, notch)) for w in ws]
    phs = [math.degrees(cmath.phase(loop(1j * w, K, notch))) for w in ws]
    # unwrap phase
    for i in range(1, len(phs)):
        while phs[i] - phs[i - 1] > 180:
            phs[i] -= 360
        while phs[i] - phs[i - 1] < -180:
            phs[i] += 360
    i_c = next((i for i in range(len(ws)) if mags[i] < 1.0), len(ws) - 1)
    pm = 180 + phs[i_c]
    w1 = 2 * math.pi * WING_F1_HZ
    g_struct = max(mags[i] for i in range(len(ws)) if 0.8 * w1 <= ws[i] <= 1.25 * w1)
    i_180 = next((i for i in range(i_c, len(ws)) if phs[i] <= -180), None)
    gm = -20 * math.log10(mags[i_180]) if i_180 is not None else float("inf")
    return dict(wc=ws[i_c], pm=pm, g_struct_db=20 * math.log10(g_struct), gm_db=gm)


def design_loop():
    """Crossover from the roll-control rule, checked against the structural
    rule; notch at the wing mode; back the crossover off until the rigid
    margins hold. Returns the case table."""
    wc_want = ROLL_CTRL_RULE * ROLL_BREAK_RAD_S
    wc_allow = 2 * math.pi * F_STRUCT_HZ / XOVER_RULE
    wn = 2 * math.pi * WING_F1_HZ
    cases = []
    for lbl, wc, notch in (("roll rule, no notch", wc_want, None),
                           ("roll rule, notch at f1", wc_want, wn),
                           ("structural rule, no notch", wc_allow, None),
                           ("structural rule, notch at f1", wc_allow, wn)):
        K = gain_for_crossover(wc, notch)
        m = margins(K, notch)
        cases.append((lbl, wc, K, m))
    # the largest crossover with a notch that meets all three margins
    wc = wc_want
    ok_wc = None
    for i in range(60):
        K = gain_for_crossover(wc, wn)
        m = margins(K, wn)
        if m["pm"] >= PM_RIGID_DEG and m["gm_db"] >= GM_RIGID_DB and m["g_struct_db"] <= -GM_STRUCT_DB:
            ok_wc = (wc, K, m)
            break
        wc *= 0.93
    return cases, ok_wc, wc_want, wc_allow


ASE_CASES, ASE_OK, WC_WANT, WC_ALLOW = design_loop()
WC_NOMINAL_MODE_RAD_S = ASE_OK[0] if ASE_OK else 0.0
#   rad/s: v1's rule — the largest crossover meeting the margins with the wing mode FIXED at
#   its nominal frequency. SUPERSEDED as a ceiling (A-49): it ignores where the mode may be.

# ── the band-consistent admissible crossover (A-49): fcs's construction on this
# file's one-mode loop. The structural criterion |L| <= -GM_STRUCT_DB over
# 0.7-1.4 f of the mode must hold with the mode at both edges and the centre of
# the band; L is linear in K, so the admissible gain is 10^(-GM/20) / max|L_unit|
# and the crossover follows from it, searched below half the band's lower edge.
# One notch at the nominal mode, NOTCH_DEPTH_DB deep, its width searched; the
# notch may spend at most NOTCH_PHASE_BUDGET_DEG of phase at the crossover.
NOTCH_DEPTH_DB = 20.0                  # dB at the centre — the same ASSUMED design choice as fcs
NOTCH_ZP_GRID = (1.0, 1.5, 2.0)        # notch denominator damping (width) searched — as fcs's DL_ZP_MAIN
NOTCH_PHASE_BUDGET_DEG = 20.0          # deg of loop phase the notch may spend at crossover — as fcs, ASSUMED
N_BAND_POS = 3                         # mode positions per band: both edges and the centre
STRUCT_WIN = (0.7, 1.4)                # x f_mode, the window the structural gain is read over (fcs's)


def _struct_peak_unit(f_mode_hz, zp, n=240):
    """max |L(K=1)| over STRUCT_WIN x f_mode with the mode at f_mode_hz and a
    notch of width zp at the nominal wing mode."""
    wn = 2 * math.pi * WING_F1_HZ
    zz = zp * 10 ** (-NOTCH_DEPTH_DB / 20)
    w0 = 2 * math.pi * f_mode_hz
    lo, hi = STRUCT_WIN
    return max(abs(loop(1j * w0 * (lo + (hi - lo) * i / (n - 1)), 1.0, wn, True, f_mode_hz, zz, zp))
               for i in range(n))


def band_crossover(band, zp):
    """Admissible gain and roll-rate crossover with the wing mode anywhere in
    `band` (Hz), notch width zp. Returns dict(K_max, wc or None, cost deg, pm, gm_db)."""
    pos = [band[0] + (band[1] - band[0]) * k / (N_BAND_POS - 1) for k in range(N_BAND_POS)]
    pk = max(_struct_peak_unit(f, zp) for f in pos)
    K_max = 10 ** (-GM_STRUCT_DB / 20) / pk
    wn = 2 * math.pi * WING_F1_HZ
    zz = zp * 10 ** (-NOTCH_DEPTH_DB / 20)
    w_lo, w_hi = 0.02, 0.5 * 2 * math.pi * band[0]
    ws = [math.exp(math.log(w_lo) + (math.log(w_hi) - math.log(w_lo)) * i / 399) for i in range(400)]
    g = [abs(loop(1j * w, K_max, wn, False, None, zz, zp)) - 1.0 for w in ws]
    wc = None
    for i in range(len(ws) - 1, 0, -1):
        if g[i - 1] > 0.0 >= g[i]:
            a, b = ws[i - 1], ws[i]
            for _ in range(50):
                mid = math.sqrt(a * b)
                if abs(loop(1j * mid, K_max, wn, False, None, zz, zp)) > 1.0:
                    a = mid
                else:
                    b = mid
            wc = math.sqrt(a * b)
            break
    cost = None
    if wc is not None:
        s = 1j * wc
        cost = math.degrees(cmath.phase((s * s + 2 * zz * wn * s + wn * wn) / (s * s + 2 * zp * wn * s + wn * wn)))
    return dict(zp=zp, K_max=K_max, wc=wc, cost=cost, peak_unit_db=20 * math.log10(pk))


def band_search():
    """flutter's band first; if no notch width leaves the roll-rate loop a
    crossover there, the post-GVT band (the law then rests on the GVT)."""
    out = {}
    pick, pick_src = None, None
    for key, band in (("flutter", F_WING_BAND), ("gvt", F_WING_BAND_GVT)):
        rows = [band_crossover(band, zp) for zp in NOTCH_ZP_GRID]
        ok = [r for r in rows if r["wc"] and -r["cost"] <= NOTCH_PHASE_BUDGET_DEG]
        out[key] = dict(band=band, rows=rows, best=max(ok, key=lambda r: r["wc"]) if ok else None)
        if pick is None and out[key]["best"]:
            pick, pick_src = out[key]["best"], key
    return out, pick, pick_src


BAND_SEARCH, BAND_PICK, BAND_PICK_SRC = band_search()
WC_FLUTTER_BAND_RAD_S = BAND_SEARCH["flutter"]["best"]["wc"] if BAND_SEARCH["flutter"]["best"] else 0.0
WC_GVT_BAND_RAD_S = BAND_SEARCH["gvt"]["best"]["wc"] if BAND_SEARCH["gvt"]["best"] else 0.0
WC_MAX_OK = BAND_PICK["wc"] if BAND_PICK else 0.0
#   rad/s, KEPT because fcs and the audit read it: the band-consistent admissible roll-rate
#   crossover on this file's one-mode loop — on flutter's band if one exists, else on the
#   post-GVT band. A CROSS-CHECK, not a published ceiling: the roll law is fcs's
#   (fcs.W_TARGET['p']) and R-FCS-2 / R-SD-GVT-1 (the GVT) gates it before first flight.
WC_MAX_OK_SRC = {"flutter": "flutter's band", "gvt": "post-GVT band (R-FCS-2 gate)", None: "none"}[BAND_PICK_SRC]
ROLL_LAW_REQUIRES_GVT = BAND_PICK_SRC != "flutter"
# the crossover CEILING the structural rule allows: v1 on the placeholders vs now
WC_CEILING_RAD_S = WC_ALLOW
WC_CEILING_PLACEHOLDER_RAD_S = 2 * math.pi * F_STRUCT_PLACEHOLDER_HZ / XOVER_RULE
WC_DESIGN_RAD_S = min(WC_MAX_OK, WC_CEILING_RAD_S)   # what the loop may use: the band AND the f_struct rule
ROLL_RULE_MET = WC_DESIGN_RAD_S >= ROLL_CTRL_RULE * ROLL_BREAK_RAD_S


def ase_report():
    print()
    print("=" * 96)
    print("4. AEROSERVOELASTIC — the roll loop against the first structural modes")
    print("=" * 96)
    print(f"  roll inertia I_xx {DYN_I_XX:.2f} kg m^2 [{SIB_SOURCES['ixx']}]; the sum over pd.MASS_ITEMS here gives "
          f"{I_XX_PLACEHOLDER:.2f} (wing + mast pods {I_XX_WING:.2f}) -> {I_XX_PLACEHOLDER/DYN_I_XX:.2f}x")
    print(f"  Clp {CLP:.3f} (sd), q {Q_CRUISE:.1f} Pa at {V_CRUISE_TAS:.2f} m/s -> L_p {L_P_DIM:.1f} N m s/rad; "
          f"tau_R {ROLL_TAU_S:.3f} s [{SIB_SOURCES['tau_r']}] (placeholder {ROLL_TAU_PLACEHOLDER:.3f} s), "
          f"break {ROLL_BREAK_RAD_S:.1f} rad/s")
    print(f"  aileron: Cl_da {CL_DA:.4f}/rad -> {L_DA_DIM:.1f} N m/rad, steady roll rate {math.degrees(K_RIGID_DC):.0f} deg/s per rad")
    print(f"  STRUCTURAL MODES (v1 cross-audit A-34):")
    print(f"    wing first bending {WING_F1_HZ:.2f} Hz [{SIB_SOURCES['wing_f1']}]; v1's Rayleigh placeholder on sd's spar: "
          f"cantilever {WING_F1_HZ_PLACEHOLDER:.2f}, antisymmetric {WING_F1_ANTI_HZ:.2f} Hz ({WING_F1_HZ/WING_F1_ANTI_HZ:.2f}x)")
    print(f"    boom with the tail on it {BOOM_F1_LOADED_HZ:.2f} Hz [{SIB_SOURCES['boom_f1']}]"
          + (f", tail roll {TAIL_ROLL_HZ:.2f} Hz" if math.isfinite(TAIL_ROLL_HZ) else "")
          + f"; sd's bare tube {BOOM_F1_HZ:.2f} Hz ({BOOM_F1_LOADED_HZ/BOOM_F1_HZ:.2f}x)")
    print(f"  binding mode {F_STRUCT_HZ:.2f} Hz ({'wing' if F_STRUCT_HZ == WING_F1_HZ else 'loaded boom'}); "
          f"servo {SERVO_BW_HZ:.0f} Hz, delay {T_DELAY_S*1000:.1f} ms, structural zeta {ZETA_STRUCT}, modal gain {G_MODE} (ASSUMED)")
    print(f"  crossover CEILING f_struct/{XOVER_RULE:.0f}: {WC_CEILING_RAD_S:.1f} rad/s ({WC_CEILING_RAD_S/2/math.pi:.2f} Hz) on these "
          f"modes vs {WC_CEILING_PLACEHOLDER_RAD_S:.1f} rad/s on v1's placeholders "
          f"({WC_CEILING_PLACEHOLDER_RAD_S/WC_CEILING_RAD_S:.1f}x too permissive)")
    print(f"  crossover wanted (>= {ROLL_CTRL_RULE:.0f} x roll break) {WC_WANT:.1f} rad/s = {WC_WANT/2/math.pi:.2f} Hz; "
          f"allowed (<= f1/{XOVER_RULE:.0f}) {WC_ALLOW:.1f} rad/s = {WC_ALLOW/2/math.pi:.2f} Hz -> "
          f"{'COMPATIBLE' if WC_WANT <= WC_ALLOW else 'CONFLICT: the roll mode is faster than the structure allows'}")
    print(f"  {'case':32s}{'wc rad/s':>10s}{'K':>8s}{'PM deg':>8s}{'GM dB':>8s}{'|L| at f1 dB':>14s}  rule")
    for lbl, wc, K, m in ASE_CASES:
        verdict = ("MET" if m["pm"] >= PM_RIGID_DEG and m["gm_db"] >= GM_RIGID_DB and m["g_struct_db"] <= -GM_STRUCT_DB
                   else "FAILED")
        print(f"  {lbl:32s}{wc:10.1f}{K:8.3f}{m['pm']:8.1f}{m['gm_db']:8.1f}{m['g_struct_db']:14.1f}  {verdict}")
    if ASE_OK:
        wc, K, m = ASE_OK
        print(_wrap(f"v1's rule (SUPERSEDED as a ceiling, A-49): with the wing mode FIXED at {WING_F1_HZ:.2f} Hz the "
                    f"largest crossover meeting {PM_RIGID_DEG:.0f} deg / {GM_RIGID_DB:.0f} dB / -{GM_STRUCT_DB:.0f} dB "
                    f"with the notch is {wc:.1f} rad/s ({wc/2/math.pi:.2f} Hz) = WC_NOMINAL_MODE_RAD_S, reported only."))
    else:
        print(f"  v1's rule: NO crossover meets the three margins with a single notch at the nominal mode")
    print(_wrap(f"THE BAND-CONSISTENT CROSSOVER (A-49, fcs's construction on this one-mode loop): |L| <= "
                f"-{GM_STRUCT_DB:.0f} dB over {STRUCT_WIN[0]}-{STRUCT_WIN[1]} f with the mode at both edges and the "
                f"centre of the band, one {NOTCH_DEPTH_DB:.0f} dB notch at {WING_F1_HZ:.2f} Hz of searched width, "
                f"<= {NOTCH_PHASE_BUDGET_DEG:.0f} deg of notch phase at crossover:"))
    print(f"  {'band':34s}{'Hz':>13s}{'notch zp':>9s}{'K_max':>8s}{'|L1| dB':>9s}{'wc rad/s':>10s}{'notch deg':>10s}")
    for key, lbl in (("flutter", f"flutter's (skin + 2 x {GVT_TOL:.0%} GVT)"), ("gvt", f"post-GVT (+/-{GVT_TOL:.0%} measured)")):
        bs = BAND_SEARCH[key]
        for r in bs["rows"]:
            wc_t = f"{r['wc']:10.2f}" if r["wc"] else f"{'none':>10s}"
            c_t = f"{r['cost']:10.1f}" if r["cost"] is not None else f"{'-':>10s}"
            print(f"  {lbl:34s}{bs['band'][0]:6.2f}-{bs['band'][1]:<6.2f}{r['zp']:9.1f}{r['K_max']:8.3f}"
                  f"{r['peak_unit_db']:9.1f}{wc_t}{c_t}")
    wf = BAND_SEARCH["flutter"]["best"]
    print(_wrap(f"on flutter's band {F_WING_BAND[0]:.2f}-{F_WING_BAND[1]:.2f} Hz "
                + (f"the admissible crossover is {wf['wc']:.2f} rad/s" if wf else
                   "NO notch width leaves the roll-rate loop a crossover")
                + f"; on the post-GVT band {F_WING_BAND_GVT[0]:.2f}-{F_WING_BAND_GVT[1]:.2f} Hz it is "
                + (f"{WC_GVT_BAND_RAD_S:.2f} rad/s" if WC_GVT_BAND_RAD_S else "none")
                + f". WC_MAX_OK = {WC_MAX_OK:.2f} rad/s [{WC_MAX_OK_SRC}], "
                f"{WC_MAX_OK/ROLL_BREAK_RAD_S:.2f} x the roll break: the loop is "
                + ("a rate DAMPER below the roll mode, not a shaper of it" if WC_MAX_OK < ROLL_BREAK_RAD_S else
                   "above the roll break")
                + f"; with the f_struct/{XOVER_RULE:.0f} rule the design crossover is {WC_DESIGN_RAD_S:.2f} rad/s -> "
                f"{'the roll-control rule is MET' if ROLL_RULE_MET else 'the roll-control rule is NOT met'}."))
    print(_wrap(f"THE ROLL LAW IS fcs's (fcs.W_TARGET['p'], on its full plants, every condition and the fit "
                f"schedule); this figure is sys's cross-check of it, not a published ceiling. "
                + ("The law rests on the GVT: R-FCS-2 / R-SD-GVT-1 must land the wing mode inside the post-GVT band "
                   "before first flight — a GATE, not a test to schedule later." if ROLL_LAW_REQUIRES_GVT else
                   "flutter's band admits the law; the GVT confirms it.")
                + f" The {BOOM_F1_LOADED_HZ:.2f} Hz loaded-boom mode is not in this loop model; the f_struct rule "
                f"carries it."))
    reach = WC_WANT <= WC_CEILING_RAD_S
    print(_wrap(f"On a {pd.B_SPAN:.2f} m span at {pd.WING_KG_M2:.2f} kg/m^2 the wing mode is {WING_F1_HZ:.2f} Hz and "
                f"the loaded boom {BOOM_F1_LOADED_HZ:.2f} Hz: the structure, not the servo, sets the roll loop. The "
                f"structural rule allows {WC_CEILING_RAD_S:.1f} rad/s against the {WC_WANT:.1f} rad/s the roll-control "
                f"rule wants -> {'the rule can be met' if reach else 'the loop CANNOT shape the roll mode inside the structural rule'}; "
                f"{'' if reach else 'the roll mode is left to its own damping (tau_R ' + format(ROLL_TAU_S, '.3f') + ' s) and the loop closes on attitude below the ceiling. '}"
                f"The notch is centred on a GVT-measured frequency (R-SD-GVT-1) and R-SYS-9 states the margins it must show."))


# ───────────────────────────────────── 5a. functional hazard assessment
# Objectives: JARUS AMC RPAS.1309 issue 2, light class, ASSUMED as the
# programme's objective per flight hour. Failure rates are class figures.
OBJ_CAT = 1e-6
OBJ_HAZ = 1e-5
OBJ_MAJ = 1e-4
LAMBDA = {                  # per flight hour, ASSUMED class figures
    "ESC": 3e-4, "motor": 1e-4, "propeller/hub": 5e-5, "propulsion bus/connector": 1e-4,
    "Starlink terminal (consumer hardware)": 1e-3, "C2 link (LOS, terrain, interference)": 1e-3,
    "flight controller hardware": 1e-4, "servo, each": 2e-4,
    "gimbal (mission)": 5e-4, "BMS/pack electrical": 2e-4,
}
LAMBDA_CELL_TR = 1.1e-11    # per cell-hour, ~1 in 1e7 cells per year field rate for qualified Li-ion — class figure
TR_UNQUAL_FACTOR = 100.0    # penalty on an unqualified, quote-only cell — ASSUMED
P_CHUTE_FAIL = 1e-2         # per deployment, no drop-test history — ASSUMED
P_CHUTE_FAIL_QUAL = 1e-3    # per deployment after a drop-test programme — ASSUMED target
P_AUTONOMY_FAIL = 1e-2      # the lost-link contingency logic fails to bring it to the recovery point — ASSUMED
P_TR_PROPAGATE = 0.5        # a single-cell event propagates without a barrier — ASSUMED
TR_HEAT_KJ_PER_WH = 4.0     # kJ of heat release per Wh of stored energy in runaway — class figure
T_SORTIE_FH = T_SORTIE_H
V_IMPACT = sd.V_D / math.sqrt(pd.RHO_SL / pd.RHO_SL)   # V_D EAS at sea level, the worst dive-in


def fha():
    lam_thrust = LAMBDA["ESC"] + LAMBDA["motor"] + LAMBDA["propeller/hub"] + LAMBDA["propulsion bus/connector"]
    lam_sl, lam_c2 = LAMBDA["Starlink terminal (consumer hardware)"], LAMBDA["C2 link (LOS, terrain, interference)"]
    lam_both = 2 * lam_sl * lam_c2 * T_SORTIE_FH        # both lost within the same sortie, no repair
    lam_tr = LAMBDA_CELL_TR * PACK["n"] * TR_UNQUAL_FACTOR * P_TR_PROPAGATE
    lam_rec = P_CHUTE_FAIL / T_SORTIE_FH                # one demand per sortie
    lam_rec_q = P_CHUTE_FAIL_QUAL / T_SORTIE_FH
    lam_ctrl = LAMBDA["flight controller hardware"] + SERVO_N * LAMBDA["servo, each"]
    rows = [
        ("H1 loss of thrust", lam_thrust, "hazardous", "glide + forced recovery", lam_thrust * P_CHUTE_FAIL),
        ("H2 loss of both links", lam_both, "hazardous", "autonomous return + recovery", lam_both * P_AUTONOMY_FAIL),
        ("H3 pack thermal runaway", lam_tr, "catastrophic", "none in flight (barriers: R-SYS-10)", lam_tr),
        ("H4 gimbal failure", LAMBDA["gimbal (mission)"], "minor", "mission abort", 0.0),
        ("H5 recovery failure", lam_rec, "catastrophic", "none (it IS the landing)", lam_rec),
        ("H6 loss of control (FC, servo)", lam_ctrl, "catastrophic", "parachute if commanded", lam_ctrl * P_CHUTE_FAIL),
    ]
    cat = sum(r[4] for r in rows)
    cat_q = cat - lam_rec + lam_rec_q
    return rows, cat, cat_q, lam_rec, lam_rec_q


FHA_ROWS, LAMBDA_CAT, LAMBDA_CAT_QUAL, LAMBDA_REC, LAMBDA_REC_QUAL = fha()
TR_HEAT_MJ = E_NOM_WH * TR_HEAT_KJ_PER_WH / 1000
KE_IMPACT_KJ = 0.5 * MTOW * V_IMPACT ** 2 / 1000
KE_CANOPY_KJ = 0.5 * MTOW * pd.RECOVERY_SINK_V ** 2 / 1000
GLIDE_KM = pd.glide()[1] / 1000


def drop_tests_for(p, conf=0.90):
    """Deployments with zero failures to demonstrate p at confidence conf."""
    return math.ceil(math.log(1 - conf) / math.log(1 - p))


def fha_report():
    print()
    print("=" * 96)
    print("5a. FUNCTIONAL HAZARD ASSESSMENT — top level, stated rates against a stated objective")
    print("=" * 96)
    print(f"  objectives (JARUS AMC RPAS.1309 issue 2, light class, ASSUMED): catastrophic {OBJ_CAT:.0e}, "
          f"hazardous {OBJ_HAZ:.0e}, major {OBJ_MAJ:.0e} per FH; sortie {T_SORTIE_FH:.2f} FH")
    print(f"  {'hazard':34s}{'rate /FH':>10s}  {'class':14s}{'mitigation':36s}{'cat /FH':>10s}")
    for name, lam, cls, mit, cat in FHA_ROWS:
        print(f"  {name:34s}{lam:10.1e}  {cls:14s}{mit:36s}{cat:10.1e}")
    print(f"  {'SUM catastrophic':34s}{'':10s}  {'':14s}{'':36s}{LAMBDA_CAT:10.1e}  vs {OBJ_CAT:.0e} -> "
          f"{'MET' if LAMBDA_CAT <= OBJ_CAT else 'FAILED by ' + format(LAMBDA_CAT/OBJ_CAT, '.0f') + 'x'}")
    print(f"  with a drop-tested recovery at {P_CHUTE_FAIL_QUAL:.0e}/deployment: {LAMBDA_CAT_QUAL:.1e} /FH -> "
          f"{'MET' if LAMBDA_CAT_QUAL <= OBJ_CAT else 'STILL FAILED by ' + format(LAMBDA_CAT_QUAL/OBJ_CAT, '.0f') + 'x'}")
    print(_wrap(f"The recovery system is demanded on EVERY flight, so its per-deployment reliability divided by "
                f"a {T_SORTIE_FH:.1f} h sortie is the aircraft's catastrophic rate whatever else is done: "
                f"{LAMBDA_REC:.1e}/FH now, {LAMBDA_REC_QUAL:.1e} after qualification. Demonstrating "
                f"{P_CHUTE_FAIL:.0e} at 90% confidence with no failures takes {drop_tests_for(P_CHUTE_FAIL)} drops; "
                f"{P_CHUTE_FAIL_QUAL:.0e} takes {drop_tests_for(P_CHUTE_FAIL_QUAL)}. A 1309-style {OBJ_CAT:.0e} is "
                f"therefore not reachable by this architecture; the honest objective is a ground-risk one (SORA): "
                f"a cleared recovery zone and an uninvolved-population exposure, which `ops` owns (R-SYS-11)."))
    print(f"  loss of thrust: glide {GLIDE_KM:.1f} km from {pd.H_AGL_DESIGN:,.0f} m AGL (pd), so a recovery point inside "
          f"{GLIDE_KM:.0f} km is reachable on {1 - P_CHUTE_FAIL:.0%} of thrust losses")
    print(f"  loss of both links: {LAMBDA['Starlink terminal (consumer hardware)']:.0e} x "
          f"{LAMBDA['C2 link (LOS, terrain, interference)']:.0e} x 2 x {T_SORTIE_FH:.1f} h = {FHA_ROWS[1][1]:.1e}/FH; "
          f"the contingency is autonomous and needs no link (R-SYS-12: lost-link logic tested in HIL)")
    print(f"  the pack: {E_NOM_WH/1000:.2f} kWh nominal stored, {TR_HEAT_MJ:.0f} MJ of heat in a full runaway at "
          f"{TR_HEAT_KJ_PER_WH:.0f} kJ/Wh; {PACK['n']} cells at {LAMBDA_CELL_TR:.0e}/cell-h x {TR_UNQUAL_FACTOR:.0f} (unqualified) "
          f"x {P_TR_PROPAGATE:.1f} propagation = {FHA_ROWS[2][1]:.1e}/FH — {'inside' if FHA_ROWS[2][1] <= OBJ_CAT else 'ABOVE'} "
          f"the objective on its own; R-SYS-10 is the cell-to-cell barrier and the vent")
    print(f"  ground impact: {KE_IMPACT_KJ:.0f} kJ at V_D {V_IMPACT:.1f} m/s, {KE_CANOPY_KJ:.2f} kJ under canopy at "
          f"{pd.RECOVERY_SINK_V:.0f} m/s; the airframe is {MTOW:.1f} kg")


# ─────────────────────────────────────────── 5b. requirements matrix
# (id, owner, status, statement). Status vocabulary: complied / analysis-only
# / open / does not comply / not raised (a conditional the frozen design does
# not trigger). Layers 1-2's IDs are captured from what they PRINT and
# asserted covered in selfcheck().
def _l12_printed_ids():
    text = _capture(pd.orphan_report) + _capture(pd.pack_report) + _capture(pd.volume_report) + _capture(sd.main)
    return sorted(set(re.findall(r"R-(?:PD|SD)-[A-Z0-9]+(?:-[A-Z0-9]+)*", text)))


L12_IDS = _l12_printed_ids()
S_COMP, S_ANA, S_OPEN, S_NC, S_NR = "complied", "analysis-only", "open", "does not comply", "not raised"
REQUIREMENTS = [
    ("R-PD-MASS", "mass", S_ANA, f"MTOW solved at {MTOW:.2f} kg; layer-3 rows replace layer-1 estimates one by one (this file: harness {HARNESS_DELTA_KG:+.2f} kg)"),
    ("R-PD-VC", "sd", S_COMP, f"cruise derived {V_CRUISE_TAS:.2f} m/s TAS; V-n built on it"),
    ("R-PD-CELL", "programme", S_OPEN, "Si-anode cell on the bench: capacity at 0.2 C from +25 to -40 C, OCV curve (R-SYS-5), cycle life"),
    ("R-PD-MOTOR", "prop/install", S_OPEN, f"a motor/prop pair giving {pd.MOTOR_POWER_FACTOR:.2f}x the U11's WOT shaft power at every density; the propulsion bus carries {I_CLIMB_A:.0f} A of climb here"),
    ("R-PD-CG", "pd/mass", S_ANA, f"wing root LE at {pd.X_LE_ROOT:.3f} m solved for balance with the pack against the turret well; mass re-composes it"),
    ("R-PD-PROP", "prop", S_ANA, "BEMT map replaces the two assumed efficiencies"),
    ("R-PD-PACK-T", "env", S_ANA, f"heater film {ENV_PACK_HEATER_STEADY_W:.1f} W on station at the layer-1 cold corner ({SIB_SOURCES['film']}); interface in 2b"),
    ("R-PD-SL-T", "env/sys", S_NC, f"terminal rated {STARLINK_T_MIN_C:.0f} C, cruise air {T_AMB_CRUISE_COLD_C:.0f} C at the cold corner; bare-fairing heater {STARLINK_HEATER_COLD_W:.0f} W (R-SYS-1), env's cold box"),
    ("R-PD-GIMBAL-G", "isr/ops", S_OPEN, "gimbal shock rating quote-only against the rail g"),
    ("R-PD-FILLET", "loft", S_OPEN, "filleted junction assumed in the polar"),
    ("R-PD-TURRET", "isr", S_OPEN, "turret C_D build-up"),
    ("R-PD-MAST", "sys/loft", S_ANA, f"mast pods are {pd.MAST_GIMBAL_N} x ({MAST_RX_W + MAST_STEER_W:.0f} W) electrically; the drag re-run with faired masts is loft's"),
    ("R-PD-MWIR", "isr", S_OPEN, "MWIR GSD vs the ID role"),
    ("R-PD-VOL", "loft", S_NR, "pack fits the pod in two layers at the frozen design"),
    ("R-SD-NP", "dyn/isr", S_OPEN, "lattice downwash to band the neutral point"),
    ("R-SD-SHOE-1", "install/lam", S_OPEN, "shoe-through-pack fatigue spectrum"),
    ("R-SD-PACK-1", "install/lam", S_ANA, "crash keel sized by install"),
    ("R-SD-BOOM", "flutter", S_ANA, f"boom f1 {BOOM_F1_HZ:.1f} Hz bare (sd), {BOOM_F1_LOADED_HZ:.2f} Hz with the tail on it ({SIB_SOURCES['boom_f1']}); GVT measures it"),
    ("R-SD-FLUT-1", "flutter", S_OPEN, f"V_flutter >= 1.2 V_D = {1.2*sd.V_D:.1f} m/s EAS"),
    ("R-SD-GVT-1", "programme", S_OPEN, "four modes measured before flight; the notch in section 4 is centred on them"),
    ("R-SD-REEF", "rec", S_ANA, "full-open deployment below 1.1 V_S1; reefing"),
    ("R-SD-GIMBAL-LAND", "isr/rec", S_OPEN, "turret retracts or is qualified to the landing g"),
    ("R-SD-XWIND", "ops", S_NC, f"fins hold {sd.crosswind_limit():.1f} m/s against {sd.V_XWIND_LAUNCH:.0f} m/s"),
    ("R-SD-REC-MASS", "rec/mass", S_ANA, "recovery mass fixed point"),
    ("R-SD-TRIM", "sd", S_NR, "trim within the elevator reserve at the frozen design"),
    ("R-SYS-1", "env/sys", S_OPEN, f"Starlink held >= {STARLINK_T_MIN_C:.0f} C at the cold corner: heater <= {STARLINK_HEATER_COLD_W:.0f} W on a bare fairing, or env's box; acceptance: -40 C chamber, 30 min at cruise airflow, terminal online"),
    ("R-SYS-2", "sys", S_ANA, f"servo supply rated for dyn's {DYN_ACTUATION_P_PEAK_W:.0f} W peak with 20% headroom: each local regulator {DYN_ACTUATION_P_PEAK_W/SERVO_N/SERVO_V:.1f} A at {SERVO_V:.0f} V, the {SERVO_REMOTE_V:.0f} V converter {SERVO_PEAK_FEED_W:.0f} W of servo feed on top of its own loads"),
    ("R-SYS-3", "sys", S_OPEN, f"active balancing >= {BAL_ACTIVE_A:.1f} A: a {CELL_MATCH_FRAC:.0%} group mismatch balanced within one charge ({CHARGE['t']:.1f} h)"),
    ("R-SYS-4", "sys", S_OPEN, f"low-voltage cut on IR-compensated cell voltage at {V_CELL_CUT_SOFT:.1f} V; stranded capacity <= 1% at the climb current at +{T_CHARGE_MIN_C:.0f} C"),
    ("R-SYS-5", "programme", S_OPEN, "OCV-SOC curve and hysteresis of the baseline cell measured at +25, +5 and -20 C; SOC estimator error <= 3% of nominal at recovery"),
    ("R-SYS-6", "sys/ops", S_OPEN, f"charge inhibit below +{T_CHARGE_MIN_C:.0f} C cell temperature; field charger {CHARGER_P_W/1000:.1f} kW, {CHARGE['t']:.1f} h; {PACKS_FIELD} packs in the field kit ({SIB_SOURCES['packs']})"),
    ("R-SYS-7", "ops/isr", S_OPEN, f"station bank <= {BANK_LIMIT_SL_DEG:.0f} deg (orbit radius >= {ORBIT_R_AT_BANK_LIMIT:.0f} m): the array sees at least {SKY_AVAIL_MIN:.0%} of the sky above the {EL_MIN_DEG:.0f} deg mask (sky fraction, cone {SL_FOV_HALF_DEG:.0f} deg half-angle CITED; floor ASSUMED), or a tilted/gimballed terminal mount; the {ORBIT_BANK_DEG:.0f} deg station orbit gives {SKY_AT_ORBIT_BANK:.0%}; acceptance is the measured availability of R-SYS-8 / R-RELAY-3"),
    ("R-SYS-8", "sys", S_OPEN, f"sustained uplink >= {UPLINK_NEED_MBPS:.0f} Mbit/s measured airborne at {EL_MIN_DEG:.0f} deg elevation with the fairing fitted"),
    ("R-SYS-9", "fcs/flutter", S_OPEN, f"roll loop: |L| <= -{GM_STRUCT_DB:.0f} dB at every GVT-measured mode below 30 Hz, PM >= {PM_RIGID_DEG:.0f} deg, GM >= {GM_RIGID_DB:.0f} dB; crossover <= f_struct/{XOVER_RULE:.0f} ({WC_ALLOW/2/math.pi:.2f} Hz on the {F_STRUCT_HZ:.2f} Hz {'wing' if F_STRUCT_HZ == WING_F1_HZ else 'loaded-boom'} mode, {SIB_SOURCES['boom_f1'] if F_STRUCT_HZ == BOOM_F1_LOADED_HZ else SIB_SOURCES['wing_f1']}); the roll law is fcs's: sys's band-consistent cross-check admits {WC_MAX_OK:.2f} rad/s on the {WC_MAX_OK_SRC}{' — the GVT (R-FCS-2 / R-SD-GVT-1) is a gate before first flight' if ROLL_LAW_REQUIRES_GVT else ''}"),
    ("R-SYS-10", "install/sys", S_OPEN, f"cell-to-cell propagation barrier: a single-cell runaway shall not propagate in a nail test; pack vent sized for {PACK['n']} x cell gas; rate <= {OBJ_CAT:.0e}/FH"),
    ("R-SYS-11", "ops", S_NC, f"catastrophic rate {LAMBDA_CAT:.1e}/FH vs {OBJ_CAT:.0e} objective; a SORA ground-risk case with a cleared recovery zone replaces the 1309 number"),
    ("R-SYS-12", "fcs/ops", S_OPEN, "lost-link (both links) contingency: autonomous return to the recovery point and deploy, demonstrated in HIL and one live flight"),
    ("R-SYS-13", "rec/programme", S_OPEN, f"recovery reliability demonstrated <= {P_CHUTE_FAIL:.0e}/deployment: {drop_tests_for(P_CHUTE_FAIL)} failure-free drops at 90% confidence"),
    ("R-SYS-14", "sys/mass", S_ANA, f"R-SYS-16 loom {HARNESS_LOOM_KG:.3f} kg by gauge (bus excluded) + install's bus + ops's umbilical = {HARNESS_COMPOSED_KG:.3f} kg against layer 1's {pd.HARNESS_MASS:.3f} kg row ({HARNESS_COMPOSED_DELTA_KG:+.3f} kg); `mass` composes it"),
    ("R-SYS-16", "sys/install", S_OPEN, f"ADOPTED (layer 1, pass 2): servo power distributed at {SERVO_REMOTE_V:.0f} V to a local {SERVO_V:.0f} V regulator per servo: loom {HARNESS_MASS_KG:.3f} kg vs {HARNESS_MASS_8V_KG:.3f} kg centralised (rejected), regulators {SERVO_REG_LOSS_STATION_W:.2f} W on station; open until accepted: regulator input >= {SERVO_REMOTE_V*(1-DROP_LIMIT_POWER):.2f} V and output {SERVO_V:.0f} V +/-{DROP_LIMIT_POWER:.0%} at the {DYN_ACTUATION_P_PEAK_W:.0f} W all-servo peak on the built loom, no-load loss <= {SERVO_BEC_IDLE_W:.2f} W each"),
    ("R-SYS-15", "sys", S_OPEN, f"C2 link: {FADE_MARGIN_DB:.0f} dB fade margin at {C2_RANGE_M/1000:.0f} km demonstrated on a ground-to-air range test at {F_C2_HZ/1e6:.0f} MHz"),
]
REQ_IDS = [r[0] for r in REQUIREMENTS]
REQ_COUNT = {s: sum(1 for r in REQUIREMENTS if r[2] == s) for s in (S_COMP, S_ANA, S_OPEN, S_NC, S_NR)}


def matrix_report():
    print()
    print("=" * 96)
    print("5b. REQUIREMENTS-COMPLIANCE MATRIX — every R-PD-*, R-SD-* layers 1-2 print, plus R-SYS-*")
    print("=" * 96)
    print(f"  layers 1-2 print {len(L12_IDS)} distinct IDs: {', '.join(L12_IDS)}")
    print(f"  {'id':18s}{'owner':16s}{'status':16s} statement")
    for rid, owner, status, stmt in REQUIREMENTS:
        body = _wrap(stmt, indent="", hang=" " * 52, width=96)
        print(f"  {rid:18s}{owner:16s}{status:16s} {body}")
    print()
    print(f"  COUNT: {len(REQUIREMENTS)} requirements — " +
          ", ".join(f"{k} {v}" for k, v in REQ_COUNT.items()))
    print(f"  of which layer 1: {sum(1 for r in REQ_IDS if r.startswith('R-PD'))}, layer 2: "
          f"{sum(1 for r in REQ_IDS if r.startswith('R-SD'))}, this file: {sum(1 for r in REQ_IDS if r.startswith('R-SYS'))}")


# ───────────────────────────────────── RE-BASELINE 2: what moved the hotel
V1_STARLINK_RAIL_ETA = RAILS["24V"][1]      # v1 hung the terminal on the shared 24 V rail
HOTEL_DELTA_ITEMS = [
    ("servos: dyn's station mean vs v1's placeholder (8 V rail)",
     (DYN_ACTUATION_P_AVG_W - (SERVO_N * SERVO_QUIESCENT_W + SERVO_AVG_W_PLACEHOLDER)) / SERVO_CENTRAL_ETA),
    ("servos: R-SYS-16 regulators (+ idle) vs v1's 8 V rail",
     R_SYS_16_HOTEL_DELTA_W),
    ("pitot: env's icing figure vs v1's class figure, at the ISA duty",
     (PITOT_HEAT_W - PITOT_HEAT_W_CLASS) * PITOT_DUTY_STD / RAILS["12V"][1]),
    ("Starlink: own 48 V converter vs v1's 24 V rail",
     _hotel_l1("Starlink Mini") * (1 / STARLINK_DCDC_ETA - 1 / V1_STARLINK_RAIL_ETA)),
]
HOTEL_DELTA_RESIDUAL_W = HOTEL_DELTA_W - sum(w for _, w in HOTEL_DELTA_ITEMS)


def _conv_row(lbl, a, b, tol):
    return (lbl, a, b, tol, abs(a - b) <= tol * abs(b))


CONVERGENCE_ROWS = [
    ("station hotel W (pd.HOTEL_W)", HOTEL_STATION_W, HOTEL_L1_W, HOTEL_TOL_FRAC, HOTEL_CONVERGED),
    ("R-SYS-16 harness row kg (pd.HARNESS_MASS)", HARNESS_COMPOSED_KG, pd.HARNESS_MASS,
     HARNESS_TOL_FRAC, HARNESS_CONVERGED),
    _conv_row("8 V loom row kg (HARNESS_MASS_12S_SERVO)", HARNESS_COMPOSED_8V_KG, pd.HARNESS_MASS_12S_SERVO,
              HARNESS_TOL_FRAC),
    _conv_row("saving kg (HARNESS_R_SYS_16_SAVING)", HARNESS_R_SYS_16_SAVING_KG, pd.HARNESS_R_SYS_16_SAVING,
              HARNESS_TOL_FRAC),
]


def convergence_report():
    print()
    print("=" * 96)
    print("RE-BASELINE 2 CONVERGENCE — this file's owned numbers re-derived on the new aircraft")
    print("=" * 96)
    print(f"  aircraft {MTOW:.2f} kg, span {pd.B_SPAN:.2f} m, pod {pd.L_POD:.2f} m, {PACK['S']}S{PACK['P']}P, "
          f"requirement {pd.T_ONSTATION_REQ:.1f} h on station")
    print(f"  {'figure':44s}{'sys':>10s}{'pd snapshot':>13s}{'delta':>10s}{'tol':>7s}  verdict")
    for lbl, a, b, tol, conv in CONVERGENCE_ROWS:
        print(f"  {lbl:44s}{a:10.3f}{b:13.3f}{a - b:+10.3f}{tol:7.0%}  {'CONVERGED' if conv else 'DIFFERS (finding)'}")
    print(_wrap(f"the harness rows compare like with like: pd's row is the composed loom (sys's runs, "
                f"install's bus {BUS_OWNER_KG:.3f} kg [{SIB_SOURCES['bus']}], ops's umbilical); pd's hotel "
                f"snapshot predates R-SYS-16, whose regulators add {SERVO_REG_LOSS_STATION_W:.2f} W on station "
                f"({R_SYS_16_HOTEL_DELTA_W:+.2f} W at the pack against the {SERVO_V:.0f} V rail); the rejected loom's "
                f"station hotel is {HOTEL_STATION_8V_W:.2f} W."))
    print(f"  on-station hours at the build-up: {ENDURANCE_SYS[0]:.3f} h vs {ENDURANCE_L1[0]:.3f} h at pd.HOTEL_W "
          f"({ENDURANCE_SYS[0] - ENDURANCE_L1[0]:+.3f} h)")
    print(f"  what moved the hotel from v1's build-up (which pd now carries):")
    for lbl, w in HOTEL_DELTA_ITEMS:
        print(f"    {lbl:62s}{w:+8.2f} W")
    print(f"    {'residual (every other change)':62s}{HOTEL_DELTA_RESIDUAL_W:+8.2f} W")
    print(_wrap(f"A-40 closed: pd carries the {pd.STARLINK_DCDC_MASS*1000:.0f} g converter; its {STARLINK_DCDC_LOSS_W:.2f} W "
                f"loss is in the build-up. A-23 closed: the pitot budget is env's {PITOT_HEAT_W:.2f} W "
                f"[{SIB_SOURCES['pitot']}]. A-35 closed: servo power, I_xx and tau_R are imported "
                f"[{SIB_SOURCES['servo_avg']}, {SIB_SOURCES['ixx']}, {SIB_SOURCES['tau_r']}]. A-34 closed: the loop is "
                f"shaped on {WING_F1_HZ:.2f} / {BOOM_F1_LOADED_HZ:.2f} Hz [{SIB_SOURCES['wing_f1']}, "
                f"{SIB_SOURCES['boom_f1']}], ceiling {WC_CEILING_RAD_S:.1f} rad/s. A-33 deferred: {PACKS_FIELD} packs "
                f"[{SIB_SOURCES['packs']}]."))


def upstream_report():
    print()
    print("=" * 96)
    print("UPSTREAM FINDING")
    print("=" * 96)
    ass = [a for a, _w in pd.ASSUMPTIONS if "REC_FRAC" in a]
    txt = ass[0] if ass else ""
    m = re.search(r"REC_FRAC ([0-9.]+)", txt)
    stated = float(m.group(1)) if m else float("nan")
    n = 1
    if math.isfinite(stated) and abs(stated - pd.REC_FRAC) > 1e-9:
        print(_wrap(f"{n}. fischer26e_pd.py, ASSUMPTIONS: the entry reads 'REC_FRAC {stated:g}' while the symbol "
                    f"pd.REC_FRAC = {pd.REC_FRAC:g} ({pd.REC_FRAC*MTOW:.2f} kg at MTOW). Corrected text: "
                    f"REC_FRAC {pd.REC_FRAC:g}. No number in the aircraft changes; the list misstates its input."))
        n += 1
    t_l1_cold = pd.endurance_at(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[0]
    print(_wrap(f"{n}. fischer26e_pd.py, HOTEL_ITEMS: 'flight controller...' at "
                f"{_hotel_l1('flight controller'):.0f} W folds the pitot heater into an idle figure; at the cold "
                f"corner the heater alone is {PITOT_HEAT_W:.1f} W [{SIB_SOURCES['pitot']}] and the station load is "
                f"{HOTEL_STATION_COLD_W:.1f} W before the Starlink question. Layer 1's cold-day endurance "
                f"({t_l1_cold:.2f} h) is optimistic by {t_l1_cold - ENDURANCE_SYS_COLD_NOSL[0]:.2f} h on the pitot and "
                f"duty cycles alone, by {t_l1_cold - ENDURANCE_SYS_COLD_FILM[0]:.2f} h with env's pack film, and by "
                f"{t_l1_cold - ENDURANCE_SYS_COLD[0]:.2f} h if the terminal is heated on a bare fairing rather "
                f"than boxed (env owns the full corner, heaters included)."))
    n += 1
    if not HOTEL_CONVERGED:
        print(_wrap(f"{n}. fischer26e_pd.py, HOTEL_ITEMS correction row: the build-up on this aircraft is "
                    f"{HOTEL_STATION_W:.2f} W against pd.HOTEL_W {HOTEL_L1_W:.2f} W ({HOTEL_DELTA_W:+.2f} W, outside "
                    f"the {HOTEL_TOL_FRAC:.0%} tolerance; R-SYS-16's regulators are {SERVO_REG_LOSS_STATION_W:.2f} W of the "
                    f"build-up). Corrected row: {HOTEL_L1_CORRECTION_W + HOTEL_DELTA_W:.2f} W."))
        n += 1
    if not HARNESS_CONVERGED:
        print(_wrap(f"{n}. fischer26e_pd.py, HARNESS_MASS / HARNESS_MASS_12S_SERVO / HARNESS_R_SYS_16_SAVING: the "
                    f"R-SYS-16 row composed on this aircraft ({pd.B_SPAN:.2f} m span, {pd.L_POD:.2f} m pod) is "
                    f"{HARNESS_COMPOSED_KG:.3f} kg against {pd.HARNESS_MASS:.3f} kg ({HARNESS_COMPOSED_DELTA_KG:+.3f} kg, "
                    f"outside {HARNESS_TOL_FRAC:.0%}); the pass-1 snapshots were taken on the smaller aircraft. "
                    f"Corrected: HARNESS_MASS_12S_SERVO {HARNESS_COMPOSED_8V_KG:.3f}, HARNESS_R_SYS_16_SAVING "
                    f"{HARNESS_R_SYS_16_SAVING_KG:.3f}, HARNESS_MASS {HARNESS_COMPOSED_KG:.3f} kg "
                    f"(sys loom {HARNESS_LOOM_KG:.3f} + install bus {BUS_OWNER_KG:.3f} + umbilical {UMBILICAL_MASS_KG:.3f})."))
        n += 1


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    # 1. loads
    for name, _t, assign in PHASES:
        L = PHASE_LOADS[name]
        ok(abs(sum(L["items"].values()) - sum(L["rails"].values())) < 1e-9,
           f"phase '{name}': items sum to rails")
        ok(L["total"] >= sum(L["rails"].values()) - 1e-9, f"phase '{name}': DC/DC loss non-negative")
        ok(abs(L["total"] - sum(L["conv_out"][r] / RAILS[r][1] for r in RAILS if r not in RAIL_FEEDS)) < 1e-9,
           f"phase '{name}': total is the efficiency-weighted sum of the converters on the pack")
        for r, parent in RAIL_FEEDS.items():
            ok(abs(L["rails_in"][r] - (L["rails"][r] / RAILS[r][1] + RAIL_IDLE_W[r])) < 1e-9,
               f"phase '{name}': the {r} regulators draw load/eta + idle from the {parent} rail")
            ok(L["reg_loss"] >= RAIL_IDLE_W[r] - 1e-12, f"phase '{name}': regulator loss at least its idle")
        L8 = phase_load(assign, SERVO_ARCH_REJECTED)
        rails8 = rails_for(SERVO_ARCH_REJECTED)[0]
        ok(abs(L8["total"] - sum(L8["rails"][r] / rails8[r][1] for r in rails8)) < 1e-9 and L8["reg_loss"] == 0.0,
           f"phase '{name}': the central 8 V architecture reduces to the plain rail sum")
    ok(phase_load({})["total"] == 0.0, "no items -> zero load (unpowered regulators draw no idle)")
    # R-SYS-16 in the hotel
    ok(SERVO_REG_IDLE_W > 0 and SERVO_REG_LOSS_STATION_W > SERVO_REG_IDLE_W and SERVO_REG_LOSS_PEAK_W > SERVO_REG_LOSS_STATION_W,
       "regulator losses positive: idle > 0, station > idle, peak > station")
    Ls = PHASE_LOADS["station"]
    srv = Ls["rails"]["8V"]
    ok(abs(R_SYS_16_HOTEL_DELTA_W - ((srv / SERVO_BEC_ETA + SERVO_REG_IDLE_W) / RAILS["24V"][1]
                                     - srv / SERVO_CENTRAL_ETA)) < 1e-9,
       "R-SYS-16 hotel delta = servo power through regulator + 24 V converter, less the 8 V rail's draw")
    ok(abs(HOTEL_STATION_W - HOTEL_STATION_BY_ARCH[SERVO_ARCH]) < 1e-12, "the station hotel is the adopted architecture's")
    ok(HOTEL_STATION_NORELAY_W < HOTEL_STATION_W < HOTEL_STATION_EW_W,
       "the relay is in the design hotel (rev 4); EW adds load")
    ok(ENDURANCE_SYS_NORELAY[0] > ENDURANCE_SYS[0], "less hotel -> more endurance")
    ok(all(RADIO_KEY in a and "id_beacon" in a and "id_rx" in a
           for n, _t, a in PHASES if n in ("launch", "climb", "station", "descent, glide")),
       "relay and identification set on in every flight phase (handover 3.1, 3.3)")
    ok(abs(lora_airtime_s(30, 9, 125e3) - 0.2263) < 0.002 and abs(lora_airtime_s(30, 10, 125e3) - 0.4526) < 0.003,
       "LoRa airtime reproduces SWEUKR §6.3's 200-450 ms at SF9-SF10")
    ok(0 < ID_DUTY < 1 and ID_BEACON_PEAK_W > ID_BEACON_W, "beacon duty and peak physical")
    ok(abs(ENDURANCE_L1[0] - pd.T_ONSTATION_AVAIL) < 1e-6,
       "pd.endurance_at at HOTEL_W reproduces layer 1's T_ONSTATION_AVAIL")
    ok(starlink_cold_heater_w(STARLINK_T_MIN_C)[0] == 0.0, "no heater needed at the rated minimum")
    ok(STARLINK_HEATER_COLD_W > 0, "the cold corner needs a heater (R-SYS-1 is real)")
    ok(abs(E_HOTEL_SORTIE_WH - sum(PHASE_LOADS[n]["total"] * PHASE_T[n] for n in MISSION_PHASES) / S_PER_H) < 1e-9,
       "sortie energy is the phase sum")
    # 2a. harness
    ok(abs(STARLINK_DCDC_LOSS_W - _hotel_l1("Starlink Mini") * (1 / STARLINK_DCDC_ETA - 1)) < 1e-9,
       "the 48 V converter loss is the mean draw over its efficiency")
    ok(abs(sum(w for _, w in HOTEL_DELTA_ITEMS) + HOTEL_DELTA_RESIDUAL_W - HOTEL_DELTA_W) < 1e-9,
       "the hotel delta is the sum of its explained items and the residual")
    ok(HOTEL_CONVERGED == (abs(HOTEL_STATION_W - pd.HOTEL_W) <= HOTEL_TOL_FRAC * pd.HOTEL_W),
       "hotel convergence is a computed branch")
    ok(PITOT_HEAT_W > 0 and (env is None or SIB_SOURCES["pitot"] == "sys fallback (sibling absent)"
                             or PITOT_HEAT_W == env.P_PITOT_ICING_W), "pitot budget is env's when env is present")
    ok(dyn is None or SIB_SOURCES["servo_avg"].startswith("sys") or DYN_ACTUATION_P_AVG_W == dyn.ACTUATION_P_AVG_W,
       "servo power is dyn's when dyn is present")
    ok(SERVO_IDLE_W <= DYN_ACTUATION_P_AVG_W <= DYN_ACTUATION_P_PEAK_W, "servo idle <= mean <= peak")
    ok(PACKS_FIELD >= 1 and PACKS_FOR_CONTINUOUS >= 2, "pack counts positive")
    ok(abs(awg_area_mm2(10) - 5.26) < 0.05 and abs(awg_area_mm2(20) - 0.518) < 0.01, "AWG 10 / 20 areas per ASTM B258")
    ok(all(awg_area_mm2(n) > awg_area_mm2(n + 1) for n in range(AWG_MIN, AWG_MAX)), "area falls with gauge number")
    ok(HARNESS_MASS_KG > 0 and all(r["m"] > 0 for r in HARNESS), "every run has positive mass")
    ok(abs(HARNESS_DELTA_KG - (HARNESS_MASS_KG + UMBILICAL_MASS_KG - pd.HARNESS_MASS)) < 1e-12,
       "the harness delta is taken on the loom share of layer 1's row")
    ok(HARNESS_CONVERGED == (abs(HARNESS_COMPOSED_KG - pd.HARNESS_MASS) <= HARNESS_TOL_FRAC * pd.HARNESS_MASS),
       "harness convergence is a computed branch on the composed row")
    ok(abs(HARNESS_COMPOSED_KG - (HARNESS_MASS_KG + UMBILICAL_MASS_KG)) < 1e-12
       and abs(HARNESS_MASS_KG - (HARNESS_LOOM_KG + HARNESS_BUS_KG)) < 1e-12,
       "composed row = the installed loom + the umbilical; the loom = sys's runs + the bus it carries (nothing subtracted)")
    ok(abs(HARNESS_BUS_KG - BUS_OWNER_KG) < 1e-12 and sum(1 for r in HARNESS if r["kind"] == "bus") == 1,
       "exactly one propulsion bus in the loom, and it is the owner's cable (A-45)")
    ok(install is None or INSTALL_BUS is None or (BUS_ROW["awg"] == install.BUS_AWG
                                                  and abs(BUS_ROW["m"] - INSTALL_BUS["kg"]) < 1e-12),
       "the carried bus is install's gauge and mass, not re-sized here")
    ok(all(sum(1 for r in rows if r["kind"] == "bus") == 1 for rows in HARNESS_BY_ARCH.values()),
       "every architecture's loom carries the same single bus row")
    ok(abs(HARNESS_MASS_KG - HARNESS_MASS_BY_ARCH[SERVO_ARCH]) < 1e-12 and HARNESS_MASS_REMOTE_KG == HARNESS_MASS_KG,
       "the exported loom is the adopted architecture's (and mass's R-SYS-16 alternative is it)")
    ok(abs((HARNESS_MASS_8V_KG - HARNESS_MASS_KG) - (HARNESS_SERVO_8V_KG - HARNESS_SERVO_KG - HARNESS_REG_KG)) < 1e-12,
       "the architectures differ only in the servo runs and the regulators")
    ok(abs(HARNESS_REG_KG - SERVO_N * SERVO_BEC_KG) < 1e-12 and HARNESS_REG_KG > 0, "five regulators in the loom")
    ok(R_SYS_16_LIGHTER == (HARNESS_MASS_KG < HARNESS_MASS_8V_KG),
       "R-SYS-16 lighter-or-not is a computed branch (the report prints the finding when it is not)")
    ok(R_SYS_16_LIGHTER or "does NOT pay for itself" in _capture(harness_report),
       "R-SYS-16 loom lighter than the 8 V loom, or the report says why not")
    srv_rows = [r for r in HARNESS if _is_servo_run(r["name"])]
    ok(len(srv_rows) == SERVO_N and all(f"{SERVO_REMOTE_V:.0f} V" in r["name"] for r in srv_rows),
       "every servo run is stated at the distribution voltage")
    ok(all(r["I"] < _I_SERVO_PEAK for r in srv_rows), "distribution at a higher voltage carries less current")
    # the propulsion bus at the up-rated motor current
    ok(abs(BUS_I_RATED_A - pd.MOTOR_POWER_FACTOR * pd.MOTOR_I_MAX) < 1e-12 and abs(BUS_CHECK_ROW["I"] - BUS_I_RATED_A) < 1e-12,
       "the bus cross-check carries MOTOR_POWER_FACTOR x MOTOR_I_MAX")
    ok(BUS_SYS_OK, "sys's bus cross-check meets the 1% drop and density rules at the rating")
    ok(BUS_CHECK_ROW not in HARNESS, "the cross-check is not carried in the loom")
    ok(install is None or INSTALL_BUS is None or SIB_SOURCES["bus"].startswith("install"), "bus owner is install when present")
    m2 = sum(r["m"] for r in harness_buildup(scale=2.0))
    ok(m2 > HARNESS_MASS_KG, "the loom mass grows with length")
    ok(all(r["drop"] <= (DROP_LIMIT_BUS if r["kind"] == "bus" else DROP_LIMIT_POWER) + 1e-12
           or r["awg"] == (AWG_MIN_BUS if r["kind"] == "bus" else AWG_MIN) for r in HARNESS if r["n_pwr"]),
       "every power run meets its drop limit, or sits at its heaviest gauge and is reported (HARNESS_OVER_DROP)")
    ok(all(r["J"] <= J_MAX_A_MM2 + 1e-9 for r in HARNESS), "every run meets the density limit")
    ok(choose_gauge(0.0, 12.0, 1.0, "power")[0] == AWG_SIGNAL, "zero current -> signal gauge")
    ok(choose_gauge(20.0, 12.0, 3.0, "power")[0] < choose_gauge(2.0, 12.0, 3.0, "power")[0],
       "more current -> heavier gauge")
    ok(run_length("pdu", "pdu") == 2 * SERVICE_LOOP_M, "a zero-length run is two service loops")
    ok(0 < HARNESS_X < pd.L_POD + pd.L_TAIL, "harness centroid inside the airframe")
    # 2b. pack system
    ok(balance_time_h(BAL_ACTIVE_A) < balance_time_h(BAL_PASSIVE_A), "more balance current -> less time")
    ok(cutoff_capacity_loss(0.0)[1] == 0.0, "no current -> nothing stranded")
    ok(cutoff_capacity_loss(I_CLIMB_CELL_A)[1] > cutoff_capacity_loss(I_CRUISE_CELL_A)[1], "climb strands more")
    ok(CHARGE["t"] > CHARGE_BIG["t"], "a bigger charger is faster")
    ok(abs(CHARGE["E_ac"] * ETA_CHARGER * ETA_COULOMB - E_USABLE_WH) < 1e-6, "charge energy balance")
    ok(CHARGE["I"] <= CHARGE["I_lim_cell"] + 1e-9 and CHARGE["I"] <= CHARGE["I_charger"] + 1e-9, "charge current bounded")
    ok(PACKS_FOR_CONTINUOUS >= 2, "continuous operation needs at least two packs")
    ok(E_RESERVE_WH > 0 and abs(E_RESERVE_WH - pd.RESERVE_FRAC * pd.MISSION["E_use"]) < 1e-6, "reserve is 10% of use")
    # 3a. Starlink
    ok(abs(slant_range(90.0, 0.0) - H_SAT) < 1e-6, "zenith slant range from the ground is the shell altitude")
    ok(slant_range(EL_MIN_DEG, 0.0) > slant_range(90.0, 0.0), "low elevation -> longer path")
    ok(abs(fspl_db(1000.0, F_UP_HZ) - (20 * math.log10(F_UP_HZ / 1e9) + 20 * math.log10(1.0) + 92.45)) < 0.01,
       "Friis reproduces the 92.45 + 20log f(GHz) + 20log d(km) closed form")
    ok(rain_atten_db(EL_MIN_DEG, 0.0, 0.0, 4.0)[0] == 0.0, "no rain -> no rain fade")
    ok(rain_atten_db(EL_MIN_DEG, 10e3, 95.0, 4.9)[0] == 0.0, "above the rain height -> no rain fade")
    ok(rain_atten_db(EL_MIN_DEG, 0.0, 95.0, 4.9)[0] > rain_atten_db(EL_MIN_DEG, 0.0, 22.0, 4.9)[0], "more rain -> more fade")
    ok(gas_atten_db(EL_MIN_DEG, 0.0) > gas_atten_db(90.0, 0.0), "gas fade grows toward the horizon")
    ok(all(SL_GAIN[c][el]["total"] >= 0 for c in SL_GAIN for el in SL_GAIN[c]), "altitude never costs link")
    ok(SL_GAIN["Nordic (P.837 zone E)"][EL_MIN_DEG]["rain_air"] == 0.0, "above the Nordic rain height")
    ok(0 < BANK_LIMIT_SL_DEG < 90 and ORBIT_BANK_DEG <= BANK_LIMIT_SL_DEG and ORBIT_R_AT_BANK_LIMIT <= ORBIT_R_AT_DESIGN_BANK, "the station orbit sits inside the availability bank limit (steeper bank, tighter orbit)")
    ok(abs(SKY_LEVEL - (1 - math.sin(math.radians(EL_REACH_LEVEL_DEG))) / (1 - math.sin(math.radians(EL_MIN_DEG)))) < 0.01,
       "level sky fraction matches the closed form")
    ok(abs(sky_fraction(BANK_LIMIT_SL_DEG) - SKY_AVAIL_MIN) < 0.005 and sky_fraction(0.0) >= sky_fraction(ORBIT_BANK_DEG) >= sky_fraction(BANK_LIMIT_SL_DEG) - 1e-9,
       "the availability bank limit is where the sky fraction crosses its floor, and banking never adds sky")
    ok(RADIO_BASELINE in RADIO_TIERS and RADIO_TIERS[RADIO_BASELINE]["dc_w"] == LOAD_BY_KEY[RADIO_KEY][2]["on"] == pd.RADIO_DC_W
       and RADIO_TIERS[RADIO_BASELINE]["mass_kg"] == pd.RADIO_KG, "one radio constant: pd's hotel row and mass, sys's phases, mfg's BOM agree")
    ok(DOPPLER_AC_HZ < 0.01 * DOPPLER_SAT_HZ, "aircraft Doppler is trivial beside the satellite's")
    # 3b. C2
    ok(abs(radio_horizon_m(0.0, 0.0)) == 0.0, "zero heights -> zero horizon")
    ok(abs(c2_budget(1000.0)[0] - (P_C2_TX_DBM + G_AC_DBI + G_GCS_DBI - 2 * L_CABLE_DB - fspl_db(1000.0, F_C2_HZ))) < 1e-9,
       "budget is the Friis sum")
    d1 = range_at_margin(FADE_MARGIN_DB)
    ok(abs(c2_budget(d1)[1] - FADE_MARGIN_DB) < 0.01, "range_at_margin inverts the budget")
    ok(abs(range_at_margin(FADE_MARGIN_DB - 6.0206) / d1 - 2.0) < 1e-3, "6 dB less margin doubles the range (inverse square)")
    ok(sensitivity_dbm(4 * RATE_C2_BPS) - sensitivity_dbm() - 6.0206 < 1e-3, "4x the rate costs 6 dB of sensitivity")
    b = burst_case(SILENCE_S[0], BURST_RATES_BPS[0])
    ok(0 < b["duty"] < 1 and burst_case(SILENCE_S[0], BURST_RATES_BPS[2])["duty"] < b["duty"], "faster burst -> less emission")
    ok(burst_case(SILENCE_S[0], BURST_RATES_BPS[2])["rng"] < b["rng"], "faster burst -> less range")
    # 4. ASE
    ok(I_XX_PLACEHOLDER > 0 and I_XX_WING < I_XX_PLACEHOLDER, "roll inertia positive, wing a part of it")
    ok(L_P_DIM < 0 and ROLL_TAU_PLACEHOLDER > 0, "roll damping negative, time constant positive")
    ok(0.3 < I_XX_PLACEHOLDER / DYN_I_XX < 3.0, "placeholder inertia within 3x of dyn's figure")
    ok(F_STRUCT_HZ <= WING_F1_HZ and F_STRUCT_HZ <= BOOM_F1_LOADED_HZ and F_STRUCT_HZ > 0, "binding mode is the lowest")
    ok(abs(WC_CEILING_RAD_S - 2 * math.pi * F_STRUCT_HZ / XOVER_RULE) < 1e-12, "ceiling is f_struct over the rule")
    ok(flutter is None or SIB_SOURCES["wing_f1"].startswith("sys") or WING_F1_HZ == flutter.NOTCH_WING_HZ,
       "wing mode is flutter's when flutter is present")
    ok(WING_F1_ANTI_HZ > WING_F1_HZ_PLACEHOLDER > 0, "antisymmetric mode above the cantilever mode")
    ok(abs(BOOM_F1_HZ - sd.boom_sizing(sd.tail_load_ult()[0] / 2)["f1"]) < 1e-12, "boom f1 is sd's")
    K1 = gain_for_crossover(WC_WANT)
    ok(abs(abs(loop(1j * WC_WANT, K1, None, with_struct=False)) - 1.0) < 1e-9, "gain sets |L| = 1 at crossover")
    ok(abs(loop(1j * 2 * math.pi * WING_F1_HZ, 1.0, 2 * math.pi * WING_F1_HZ, with_struct=False)) <
       abs(loop(1j * 2 * math.pi * WING_F1_HZ, 1.0, None, with_struct=False)), "the notch attenuates at f1")
    ok(abs(abs(loop(1e-9j, 1.0, 2 * math.pi * WING_F1_HZ, with_struct=False)) - K_RIGID_DC) < 1e-6,
       "DC gain is the rigid steady roll rate per radian (notch unity, servo unity)")
    for lbl, wc, K, m in ASE_CASES:
        if m["g_struct_db"] <= -GM_STRUCT_DB and wc <= 2 * math.pi * WING_F1_HZ / XOVER_RULE:
            # gain-stabilised AND separated by the structural rule: the mode cannot move the crossover
            ok(abs(m["wc"] / wc - 1) < 0.06, f"measured crossover (with the structural path) within 6% of the set one ({lbl})")
        nt = 2 * math.pi * WING_F1_HZ if "notch at f1" in lbl else None
        ok(abs(abs(loop(1j * wc, K, nt, with_struct=False)) - 1.0) < 1e-9, f"rigid |L| = 1 at the set crossover ({lbl})")
    ok(ASE_CASES[1][3]["g_struct_db"] < ASE_CASES[0][3]["g_struct_db"], "the notch lowers the gain at f1")
    # A-49: the band-consistent crossover
    ok(F_WING_BAND[0] < F_WING_BAND_GVT[0] <= WING_F1_HZ <= F_WING_BAND_GVT[1] < F_WING_BAND[1],
       "the post-GVT band sits inside flutter's band, about the nominal mode")
    ok(flutter is None or SIB_SOURCES["wing_bw"].startswith("sys") or WING_BAND_BW_HZ == flutter.NOTCH_WING_BW_HZ,
       "the band is flutter's when flutter is present")
    for key in ("flutter", "gvt"):
        for r in BAND_SEARCH[key]["rows"]:
            ok(r["K_max"] > 0 and abs(20 * math.log10(r["K_max"]) + r["peak_unit_db"] + GM_STRUCT_DB) < 1e-9,
               f"admissible gain puts the band's structural peak at -GM_STRUCT_DB ({key}, zp {r['zp']})")
    for zp in NOTCH_ZP_GRID:
        wide = [r for r in BAND_SEARCH["flutter"]["rows"] if r["zp"] == zp][0]
        narrow = [r for r in BAND_SEARCH["gvt"]["rows"] if r["zp"] == zp][0]
        ok(narrow["K_max"] >= wide["K_max"] - 1e-12, f"a narrower band admits at least the gain of a wider one (zp {zp})")
    ok(WC_MAX_OK <= WC_NOMINAL_MODE_RAD_S + 1e-9, "the band-consistent crossover is no higher than the fixed-mode figure")
    ok((WC_MAX_OK == 0.0) == (BAND_PICK is None) and ROLL_LAW_REQUIRES_GVT == (BAND_PICK_SRC != "flutter"),
       "the published crossover and its source are computed")
    if BAND_PICK:
        wn_ = 2 * math.pi * WING_F1_HZ
        zz_ = BAND_PICK["zp"] * 10 ** (-NOTCH_DEPTH_DB / 20)
        ok(abs(abs(loop(1j * BAND_PICK["wc"], BAND_PICK["K_max"], wn_, False, None, zz_, BAND_PICK["zp"])) - 1.0) < 1e-6,
           "the admissible crossover is where the rigid loop at K_max crosses unity")
    # 5. FHA + matrix
    ok(LAMBDA_CAT > 0 and LAMBDA_CAT_QUAL < LAMBDA_CAT, "qualification lowers the catastrophic rate")
    ok(drop_tests_for(0.5) == 4 and drop_tests_for(P_CHUTE_FAIL) > drop_tests_for(0.1), "zero-failure demonstration counts")
    ok(abs(sum(r[4] for r in FHA_ROWS) - LAMBDA_CAT) < 1e-18, "catastrophic sum is the row sum")
    ok(len(REQ_IDS) == len(set(REQ_IDS)), "no duplicate requirement IDs")
    missing = [i for i in L12_IDS if i not in REQ_IDS]
    ok(not missing, f"layer 1-2 IDs missing from the matrix: {missing}")
    ok(len(L12_IDS) >= 20, f"expected at least 20 layer 1-2 IDs captured, got {len(L12_IDS)}")
    ok(all(r[2] in (S_COMP, S_ANA, S_OPEN, S_NC, S_NR) for r in REQUIREMENTS), "status vocabulary")
    ok(sum(REQ_COUNT.values()) == len(REQUIREMENTS), "the count is the matrix")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("Component draws: Starlink 25/30/40 W, Jetson modes + 2.5 W carrier, FC 2.5 / GNSS 0.8 / air data 0.4 W, "
     "servos +14 W active over idle, mast pods 5 + 2 W, relay 2 W RF, dome 10 W RF, "
     "PA eta 0.30, C2 3 W rx + 1 W RF, cryocooler 35 W hot, gimbal 30 W slewing, BMS 1.5 W, ESC logic 1 W; "
     "fallbacks used only when a sibling is absent: pitot 12 W, servos 0.35 W each + 6 W, 20 W each peak",
     "manufacturer figures where named; class figures otherwise. Servo mean/idle/peak are dyn's, the pitot env's."),
    ("DC/DC rail efficiencies 0.95 (Starlink 48 V buck-boost) / 0.94 / 0.92 / 0.90, servo regulators as below; phases 8 min cool-down, 60 s launch, 5 min post-landing; "
     "pitot duty 0.25 at ISA; pre-launch on internal power",
     "the phase construction; each duty is a decision written as one."),
    ("Harness: J 10 A/mm^2 bundled, 3% / 1% drop rules, insulation x1.30, sleeving 12%, 6 g shells + 0.5 g pins, "
     "RG-316 20 g/m, routing x1.10 + 0.15 m loops, PDU on the avionics tray, pitot at 0.02 m, GNSS at 0.42 m, "
     "propulsion cable to AWG 4; R-SYS-16 (adopted): 24 V to a 12 g local regulator per servo at eta 0.90 and "
     "0.15 W idle; the raw-bus option's 60 V part 15 g / eta 0.88 / 0.25 W idle; the rejected central 8 V buck eta 0.93",
     "loom rules and two stations layer 1 does not draw; `loft` draws them."),
    ("Pack system: 0.15 A passive / 1.5 A active balancers, 1% grading, 30 / 10 mV per % SOC slopes, 80 mV hysteresis, "
     "R x2.5 at +5 C, 0.5% / 30 mA shunt, eta 0.985 / 0.92, 1.5 and 3 kW chargers, 0.5 C charge, 10% CV tail, "
     "0.55 L/kWh genset, 20 min turnaround, +5 C charge floor",
     "a Si-anode OCV curve is unpublished (R-PD-CELL, R-SYS-5); the rest are class figures and choices."),
    ("Starlink: 550 km shell, 25 deg minimum, 12 / 14.25 GHz, P.676 zenith 0.04 + 0.10 dB with 6 / 2 km scale heights, "
     "P.838 k 0.02386 / alpha 1.1825, R_0.01 22 / 95 mm/h, rain heights 2.9 / 4.9 km, 55 deg half-cone (CITED spec sheet), 50% sky-fraction availability floor (R-SYS-7), "
     "12 Mbit/s sustained uplink, 3 + 8 + 0.2 Mbit/s of streams, 20 deg orbit bank",
     "public constellation figures and ITU-R tabulated values; the availability floor, the uniform-constellation proxy and the sustained uplink are unverified."),
    ("C2: 915 MHz, 1 W, 2 / 12 dBi, 1 dB cables, NF 5 dB, 115.2 kbit/s in 200 kHz at 12 dB SNR, 10 dB fade margin, "
     "10 m GCS mast, 300 m AGL relay client, 2 kbit/s telemetry",
     "a stated radio; the allocation and the GCS are `ops`'."),
    ("ASE: servo 6 Hz / 0.7, 17.5 ms delay, structural zeta 0.02, modal gain 0.15, notch 0.02 / 0.30, crossover <= "
     "f_struct/5 and >= 2x the roll break, MIL-F-9490D margins; band-consistent crossover (A-49): 20 dB notch, "
     "zeta_p 1.0/1.5/2.0, 20 deg notch-phase budget, 0.7-1.4 f window, mode at band edges and centre (fcs's choices)",
     "`dyn` gives tau_R and I_xx, `flutter` the wing and loaded-boom modes (imported); the loop is a rate loop with "
     "the wing mode and one notch — the boom mode enters through the f_struct rule only."),
    ("Convergence tolerances: hotel 2% of pd.HOTEL_W, harness row 5% of pd's composed snapshot",
     "the bands inside which a re-derived figure is called converged with layer 1's snapshot; a decision."),
    ("FHA: JARUS light-class objectives, component rates 1e-4..1e-3/FH, cell 1.1e-11/cell-h x100 unqualified x0.5 "
     "propagation, parachute 1e-2 -> 1e-3 per deployment, autonomy 1e-2, 4 kJ/Wh runaway heat",
     "class figures; no fleet history exists for any of them."),
]


def main():
    load_report()
    id_report()
    rail_report()
    harness_report()
    pack_system_report()
    starlink_report()
    c2_report()
    ase_report()
    fha_report()
    matrix_report()
    convergence_report()
    upstream_report()
    selfcheck()
    print()
    print("=" * 96)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 96)
    for a, why in ASSUMPTIONS:
        print(_wrap("* " + a, indent="  ", hang="    "))
        print(_wrap(why, indent="      ", hang="      "))


if __name__ == "__main__":
    main()
