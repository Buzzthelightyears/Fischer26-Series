#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — FLEET IDENTIFICATION SET, LAYER 3 (`idn`)
==========================================================

Layer 3 of the Fischer 26E-LE package, module `idn`. It books the one thing the package did
not carry: the identification set every Fischer 26 family aircraft now flies (the SWEUKR IFF beacon, and
on the 26E-LE the receive side that consumes the friendly picture). It is a physical,
electrical and thermal booking and nothing else.

WHAT THIS IS
------------
  * a bottom-up mass of the set: three radios (an ESP32-C3 for the 2.4 GHz hop, an E22-400T30S
    for 433 MHz, an E22-900T30S for 868/915 MHz), their antennas, local 12 V to 5 V converters,
    pigtails, brackets and potting, and the harness between them, with every length taken
    from the placement table (no retyped metre);
  * the placement: three sites, one band per site, on an airframe whose skin is carbon (so a
    chip antenna inside the shell is not an option, and each whip crosses the skin through a
    dielectric grommet). Sites are the forward crown and the two boom tops. The module checks the
    sites against the pylons, the dorsal dome, the C2 belly element, the GNSS antenna, the
    parachute riser line and each other;
  * the electrical load at the 12 V rail, per EMCON mode, as a mean and as a burst peak, with the
    beacon airtime computed from the Semtech LoRa formula (the IFF package's 226.3 ms, derived
    here, not copied) and the wire drop on every feed;
  * the heat, per site, mean and per burst, against the hot-air figure `env` holds for the
    nose;
  * the receive-blind window the half-duplex radios create, which is a logic fact the flight
    code has to know;
  * the register of what the 2026-10-06 handover asked of this package and what is done.

WHAT THIS IS NOT
----------------
D7 stays in force. No beam, no antenna pattern, no link budget, no reach, no direction, no
isolation figure between antennas is computed. Spacing is stated in metres and wavelengths
only. Whether the bands interfere with the aircraft's own C2 link or with each other is a
bench question the package says it cannot answer.

SHARED OR SEPARATE
------------------
The adopted build is ONE set: each radio is a transceiver, so the same three radios beacon and
receive the picture. A separate receive-only set would add the mass in `SEPARATE_RX_DELTA_KG`
and two more skin penetrations on a carbon shell. The package does not adopt it; the owner may.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
import contextlib
import io
import math

import fischer26e_pd as pd26e         # layer 0
import fischer26ele_pd as pd          # layer 1
import fischer26e_flutter as flutter26e   # layer 0: the tail-on-booms notch
import fischer26e_loft as loft26e     # layer 0: the pod's section (the 26E-LE's pod is this object), for the crown line only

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
SPEED_OF_LIGHT_MS = 299_792_458.0                        # m/s, exact

# band centres, MHz, from the IFF package's band table (ENGINEERING.md section 6.2)
F_433_HZ, F_868_HZ, F_915_HZ, F_24_HZ = 433.9e6, 868.1e6, 915.1e6, 2437.0e6
LAMBDA_433_M = SPEED_OF_LIGHT_MS / F_433_HZ              # 0.691 m, the longest wavelength in the set
LAMBDA_868_M = SPEED_OF_LIGHT_MS / F_868_HZ
LAMBDA_24_M = SPEED_OF_LIGHT_MS / F_24_HZ

# radio hardware, CITED from the vendor's product pages (cdebyte.com, retrieved 2026-10-06)
M_E22_400_KG = 5.7e-3                          # kg, E22-400T30S, "5.7 +/- 0.1 g"
M_E22_900_KG = 5.8e-3                          # kg, E22-900T30S, "5.8 +/- 0.1 g"
BOARD_T_M = 0.004                              # m, board plus shield thickness of the E22 and the converter — ASSUMED, class
E22_SIZE_M = (0.0405, 0.025, BOARD_T_M)        # m, "25 x 40.5 mm" (thickness ASSUMED, class)

# ASSUMED class masses (no part is chosen; replace with a weighed part)
M_C3_KG = 2.5e-3                               # ESP32-C3 SuperMini class board
M_BUCK_KG = 3.0e-3                             # 12 V to 5 V, 1 A class converter, one per site
M_ANT_433_KG = 14.0e-3                         # 433 MHz helical (shortened) antenna
M_ANT_868_KG = 9.0e-3                          # 868/915 MHz whip
M_ANT_24_KG = 4.0e-3                           # 2.4 GHz whip or helical
M_PIGTAIL_KG = 1.5e-3                          # u.FL pigtail to a bulkhead connector, per antenna
M_BRACKET_KG = 4.0e-3                          # bracket and dielectric grommet, per site
M_POT_KG = 2.0e-3                              # conformal coat and potting, per site
M_HEATER_KG = 6.0e-3                           # kg, film heater and thermostat, per heated unit — ASSUMED class
HEATED = ("F", "SB")                            # the two E22 units, which cannot hold the cold margin unaided (selfcheck proves it)
HEATER_RATED_W = 0.5                           # W at the 12 V rail per heated unit, thermostat-controlled, cold only — design value, selfcheck: >= the computed need
WHIP_LEN_M = {"F": 0.12, "SB": 0.087, "PB": 0.031}   # m above the grommet: shortened 433 helical (ASSUMED), quarter wave at 868 MHz, quarter wave at 2.4 GHz
YAW_DEPLOY_DEG = 25.0                          # deg, aircraft yaw to the relative wind at canopy line stretch — ASSUMED envelope
PITCH_DEPLOY_DEG = (5.0, 45.0)                 # deg, line direction above the aircraft axis during deployment — ASSUMED envelope
MIN_LINE_CLEAR_M = 0.10                        # m, whip tip to any suspension member — ASSUMED design rule
ID_HEATER_COLD_W = len(HEATED) * HEATER_RATED_W   # W at the 12 V rail, added in the cold corner only
M_CONNECTOR_KG = 1.0e-3                        # one harness connector
M_COAX_KG_M = 9.0e-3                           # kg/m, RG-178 class coax — ASSUMED

# wire, standard AWG formula and copper constants (CITED, ASTM B258 form)
RHO_CU_OHM_M = 1.724e-8                        # ohm m at 20 C
RHO_CU_KG_M3 = 8960.0
INSULATION_FACTOR = 1.40                       # insulated mass over copper mass, thin-wall — ASSUMED
ROUTE_FACTOR = 1.20                            # routed length over straight distance — ASSUMED
SLACK_PER_END_M = 0.10                         # service loop at each end — ASSUMED

# electrical, from the IFF package (ENGINEERING.md sections 4 and 6.2) unless marked
V_LOGIC = 5.0                                  # V, the converters' output
I_E22_TX_LO_A, I_E22_TX_HI_A = 0.460, 0.620    # A at 30 dBm — CITED (vendor figures, IFF section 6.2)
I_E22_TX_A = 0.5 * (I_E22_TX_LO_A + I_E22_TX_HI_A)
RF_OUT_W = 1.0                                 # W, the module's fixed 30 dBm output — CITED
I_E22_RX_A = 0.015                             # A receiving — ASSUMED (vendor page states none; class 6-15 mA)
I_C3_A = 0.085                                 # A, ESP32-C3 radio on and receiving — ASSUMED (class)
I_C3_TX_A = 0.130                              # A, ESP-NOW transmit — ASSUMED (class)
ESPNOW_FRAME_S = 0.001                         # s, "about 1 ms" — IFF package, assumed there
ESPNOW_FRAMES_PER_PERIOD = 3                   # IFF_HOP_K, three frames per 2 s slot — CITED
BUCK_ETA = 0.88                                # converter efficiency — ASSUMED
BUCK_IQ_W = 0.010                              # W, quiescent per converter — ASSUMED
N_BUCK = 3

# the beacon's air time, from the IFF configuration (iff_config.h) and the Semtech formula
LORA_SF, LORA_BW_HZ, LORA_CR, LORA_PREAMBLE = 9, 125e3, 1, 8   # SF9 / 125 kHz, CR 4/5 — IFF recommended
FRAME_BYTES = 30                               # the transport frame — CITED IFF
PERIOD_S = 2.0                                 # s, IFF_LORA_PERIOD_MS 2000, mean (jittered 75-125 %) — CITED
JITTER = (0.75, 1.25)


def lora_airtime_s(sf=LORA_SF, bw=LORA_BW_HZ, cr=LORA_CR, payload=FRAME_BYTES, preamble=LORA_PREAMBLE,
                   explicit_header=True, crc=True):
    """Semtech SX126x time on air: preamble plus payload symbols (AN1200.13 form)."""
    t_sym = (2 ** sf) / bw
    de = 1 if t_sym > 16e-3 else 0
    h = 0 if explicit_header else 1
    num = 8 * payload - 4 * sf + 28 + 16 * (1 if crc else 0) - 20 * h
    n_pay = 8 + max(math.ceil(num / (4 * (sf - 2 * de))) * (cr + 4), 0)
    return (preamble + 4.25 + n_pay) * t_sym


AIRTIME_S = lora_airtime_s()                   # 0.2263 s
DUTY = AIRTIME_S / PERIOD_S                    # 0.113, per sub-GHz radio, mean
AIRTIME_JITTER_S = (JITTER[0] * PERIOD_S, JITTER[1] * PERIOD_S)

# placement rules, ASSUMED design rules (stated, not derived)
SPACING_RULE_M = LAMBDA_433_M                  # >= one 433 MHz wavelength from any payload antenna or pylon
SEPARATION_RULE_M = 1.0                        # m, between any two identification sites (one casualty, one band)
MAX_DROP_FRAC = 0.03                           # of 12 V, at the burst peak, on any feed
T_MODULE_MAX_C = 85.0                          # C — E22 upper limit, CITED: vendor pages (E22-400M30S manual, E22-900T30S, E22-400T30D), 2026-10-06
T_MODULE_MIN_C = -40.0                         # C — E22 lower limit, CITED: same pages (industrial grade, -40 to +85 C)
COLD_DESIGN_MARGIN_K = 5.0                     # K above the lower limit that a heater holds — ASSUMED design rule
H_STILL_W_M2K = 8.0                            # W/m^2 K, still air plus radiation from a small board — ASSUMED
C_MODULE_J_KGK = 900.0                         # J/kg K, board and shield lumped — ASSUMED

# ═════════════════════════════════════════════════════════════ 2. the sites
X_AVIONICS = pd26e.X_AVIONICS                  # m, the avionics tray and power distribution
Z_AVIONICS = pd26e.Z_PACK
X_NOSE_SITE = pd26e.X_LE_ROOT - 0.15           # m aft of the nose tip: the forward crown, 0.15 m ahead of the wing-root leading edge — ASSUMED stand-off
#   (the first draft put the whip at the nose tip, x 0.12 m: 0.19 m from the belly C2 element and 0.33 m from the GNSS antenna)


def crown_z(x):
    """z of the pod's crown at station x, from the loft's own section (m)."""
    a, b, zc, _n = loft26e.POD.section(x)
    return zc + b


X_BOOM_SITE = pd26e.X_TAIL_QC - 0.25           # m, forward of the elevator hinge line — ASSUMED stand-off
Y_BOOM = 0.5 * pd26e.BOOM_SPACING
Z_BOOM = pd26e.Z_TAIL                          # the boom top
SITES = {
    "F": dict(name="forward crown", x=X_NOSE_SITE, y=0.0, z=crown_z(X_NOSE_SITE), band="433 MHz class",
              hw=("E22-400T30S", M_E22_400_KG), ant=("433 MHz helical", M_ANT_433_KG)),
    "SB": dict(name="starboard boom top", x=X_BOOM_SITE, y=+Y_BOOM, z=Z_BOOM, band="868/915 MHz class",
               hw=("E22-900T30S", M_E22_900_KG), ant=("868/915 MHz whip", M_ANT_868_KG)),
    "PB": dict(name="port boom top (ESP32-C3 and the 2.4 GHz hop)", x=X_BOOM_SITE, y=-Y_BOOM, z=Z_BOOM,
               band="2.4 GHz hop", hw=("ESP32-C3", M_C3_KG), ant=("2.4 GHz whip", M_ANT_24_KG)),
}
SITE_ORDER = ("F", "SB", "PB")
PDU = dict(x=X_AVIONICS, y=0.0, z=Z_AVIONICS)  # where the 12 V feed and the flight controller sit
# The nose WHIP is at site F; the 433 MHz MODULE is not. The nose bay's own hot-day air (env) is above the E22
# class limit before the module heats itself, so the module sits in the main bay at the avionics tray and a short
# coax runs to the whip. The boom sites carry the module at the whip base.
UNIT_PT = {"F": dict(x=X_AVIONICS, y=0.0, z=Z_AVIONICS), "SB": SITES["SB"], "PB": SITES["PB"]}


def dist(a, b):
    return math.sqrt((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 + (a["z"] - b["z"]) ** 2)


# what the sites are checked against (positions from the frame and the loft, never retyped)
PYLONS = {"pylon L": dict(x=pd26e.X_MAST_GIMBAL, y=-pd26e.Y_MAST_GIMBAL, z=pd26e.Z_WING - 0.12),
          "pylon R": dict(x=pd26e.X_MAST_GIMBAL, y=+pd26e.Y_MAST_GIMBAL, z=pd26e.Z_WING - 0.12)}
DOME = dict(x=pd26e.X_DOME, y=0.0, z=0.16)     # the dorsal antenna's station, layer 1's row
MAST_REACH_M = pd26e.MAST_L                    # a mast can sweep this far from its pylon


def clearances():
    """Rows of (site, item, distance m, distance less mast reach where it applies, in 433 MHz wavelengths)."""
    rows = []
    for s in SITE_ORDER:
        for nm, p in PYLONS.items():
            d = dist(SITES[s], p) - MAST_REACH_M
            rows.append((s, nm + " (mast swept)", d, d / LAMBDA_433_M))
        d = dist(SITES[s], DOME)
        rows.append((s, "dorsal dome", d, d / LAMBDA_433_M))
    return rows


def _platform_antennas():
    """The platform's own receivers a site must stay clear of: the C2 belly element (layer 1's closure-panel station) and
    the GNSS antenna (the 26E's dorsal station, imported lazily)."""
    out = {"C2 belly element": dict(x=pd.X_WELL_CLOSURE, y=0.0, z=pd.Z_WELL_CLOSURE)}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import fischer26e_sys as sys26e
        out["GNSS antenna (dorsal)"] = dict(x=sys26e.X_GNSS_ANT, y=0.0, z=pd26e.Z_STARLINK)
    except Exception:
        pass
    return out


def platform_clearances():
    """Rows of (site, antenna, distance m, in 433 MHz wavelengths); geometry only, coupling is a bench question (D7)."""
    rows = []
    for s in SITE_ORDER:
        for nm, p in _platform_antennas().items():
            d = dist(SITES[s], p)
            rows.append((s, nm, d, d / LAMBDA_433_M))
    return rows


def _seg_dist(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    t = max(0.0, min(1.0, sum(ap[i] * ab[i] for i in range(3)) / sum(c * c for c in ab)))
    return math.sqrt(sum((p[i] - (a[i] + t * ab[i])) ** 2 for i in range(3)))


def line_clearance():
    """Per site: the smallest distance, m, from the whip tip to the riser and bridle line during deployment, over the assumed
    yaw and pitch envelope. The line leaves the bay's centre, runs aft for the 26E's confluence length (the lines beyond
    it fan out aft of every site, and the canopy is further aft still)."""
    with contextlib.redirect_stdout(io.StringIO()):
        import fischer26e_rec as rec26e
    xh = 0.5 * (pd26e.X_REC + pd26e.X_DOME)
    a = (xh, 0.0, crown_z(xh))
    L = rec26e.BRIDLE_RISER_LEN
    out = {}
    for s in SITE_ORDER:
        tip = (SITES[s]["x"], SITES[s]["y"], SITES[s]["z"] + WHIP_LEN_M[s])
        best = 1e9
        for ip in range(11):
            th = math.radians(PITCH_DEPLOY_DEG[0] + (PITCH_DEPLOY_DEG[1] - PITCH_DEPLOY_DEG[0]) * ip / 10)
            for iy in range(-10, 11):
                ps = math.radians(YAW_DEPLOY_DEG * iy / 10)
                b = (a[0] + L * math.cos(th) * math.cos(ps), a[1] + L * math.cos(th) * math.sin(ps), a[2] + L * math.sin(th))
                best = min(best, _seg_dist(tip, a, b))
        out[s] = best
    return out


def site_separation():
    out = []
    for i, a in enumerate(SITE_ORDER):
        for b in SITE_ORDER[i + 1:]:
            out.append((a, b, dist(SITES[a], SITES[b])))
    return out


# ═════════════════════════════════════════════════════════════ 3. wire
def awg_d_m(n):
    return 0.127e-3 * 92.0 ** ((36 - n) / 39.0)


def awg_area_m2(n):
    return math.pi / 4.0 * awg_d_m(n) ** 2


def awg_ohm_per_m(n):
    return RHO_CU_OHM_M / awg_area_m2(n)


def awg_kg_per_m(n):
    return awg_area_m2(n) * RHO_CU_KG_M3 * INSULATION_FACTOR


# runs: (id, from, to, conductors, AWG, what)
RUNS = (
    ("R1", "PDU", "F", 2, 24, "12 V feed to the 433 MHz unit"),
    ("R2", "PDU", "SB", 2, 24, "12 V feed to the starboard boom unit"),
    ("R3", "PDU", "PB", 2, 24, "12 V feed to the port boom unit (ESP32-C3)"),
    ("R4", "PB", "F", 3, 26, "UART fan-out to the 433 MHz module: TX, RX, ground"),
    ("R5", "PB", "SB", 3, 26, "UART fan-out to the 868/915 MHz module: TX, RX, ground"),
    ("R6", "PDU", "PB", 3, 26, "flight-controller serial to the ESP32-C3 (MSP): TX, RX, ground"),
    ("R7", "F", "WF", 0, 0, "coax, 433 MHz module in the main bay to the forward whip"),
)


def _pt(k):
    if k == "PDU":
        return PDU
    if k.startswith("W"):                      # "WF": the nose whip itself
        return SITES[k[1:]]
    return UNIT_PT[k]


def run_geometry(run):
    _id, a, b, n, awg, _what = run
    straight = dist(_pt(a), _pt(b))
    length = ROUTE_FACTOR * straight + 2 * SLACK_PER_END_M
    if n == 0:                                 # coax: one cable, its own mass per metre, a connector each end
        mid0 = dict(x=0.5 * (_pt(a)["x"] + _pt(b)["x"]), y=0.5 * (_pt(a)["y"] + _pt(b)["y"]),
                    z=0.5 * (_pt(a)["z"] + _pt(b)["z"]))
        return dict(id=_id, length=length, straight=straight, kg=M_COAX_KG_M * length + 2 * M_CONNECTOR_KG,
                    mid=mid0, n=1, awg=0)
    mid = dict(x=0.5 * (_pt(a)["x"] + _pt(b)["x"]), y=0.5 * (_pt(a)["y"] + _pt(b)["y"]),
               z=0.5 * (_pt(a)["z"] + _pt(b)["z"]))
    kg = n * awg_kg_per_m(awg) * length + 2 * M_CONNECTOR_KG
    return dict(id=_id, length=length, straight=straight, kg=kg, mid=mid, n=n, awg=awg)


RUN_ROWS = [run_geometry(r) for r in RUNS]
M_HARNESS_KG = sum(r["kg"] for r in RUN_ROWS)


# ═════════════════════════════════════════════════════════════ 4. the mass, part by part
def unit_kg(s):
    """The module (or board), its converter and its potting."""
    return SITES[s]["hw"][1] + M_BUCK_KG + M_POT_KG


def whip_kg(s):
    """The antenna, its pigtail and its bracket and grommet."""
    return SITES[s]["ant"][1] + M_PIGTAIL_KG + M_BRACKET_KG


def site_hardware_kg(s):
    return unit_kg(s) + whip_kg(s)


def _parts():
    out = []
    for s in SITE_ORDER:
        d = SITES[s]
        u = UNIT_PT[s]
        out.append((f"{d['name']}: {d['hw'][0]}, converter, potting" + (" (main bay, avionics tray)" if s == "F" else ""),
                    unit_kg(s), u["x"], u["z"], "ESTIMATED"))
        out.append((f"{d['name']}: {d['ant'][0]}, pigtail, bracket and grommet", whip_kg(s), d["x"], d["z"], "ESTIMATED"))
    for s in HEATED:
        d = SITES[s]
        u = UNIT_PT[s]
        out.append((f"{d['name']}: film heater and thermostat (cold only)", M_HEATER_KG, u["x"], u["z"], "ESTIMATED"))
    for r in RUN_ROWS:
        run = [x for x in RUNS if x[0] == r["id"]][0]
        what = f"{r['n']} x {r['awg']} AWG" if r["awg"] else "coax"
        out.append((f"harness {r['id']}: {run[5]} ({what}, {r['length']:.2f} m)", r["kg"],
                    r["mid"]["x"], r["mid"]["z"], "CALCULATED"))
    return out


PARTS = _parts()
M_SET_KG = sum(p[1] for p in PARTS)
X_SET = sum(p[1] * p[2] for p in PARTS) / M_SET_KG
Z_SET = sum(p[1] * p[3] for p in PARTS) / M_SET_KG
M_HARDWARE_KG = M_SET_KG - M_HARNESS_KG
HANDOVER_ESTIMATE_KG = (0.100, 0.150)         # the handover's own estimate, "my number, not a computed one"

# the alternative the package does not adopt: a separate receive-only set (two more modules,
# their antennas, pigtails, brackets, potting and converters; the three runs to them)
SEPARATE_RX_DELTA_KG = (M_E22_400_KG + M_E22_900_KG + M_ANT_433_KG + M_ANT_868_KG + 2 * (M_PIGTAIL_KG + M_BRACKET_KG
                                                                                          + M_POT_KG + M_BUCK_KG)
                        + sum(r["kg"] for r in RUN_ROWS if r["id"] in ("R1", "R2", "R4", "R5", "R7")))


# ═════════════════════════════════════════════════════════════ 4b. cost and labour (USD in; `mfg` converts at its own rate)
# E22 prices are the IFF package's team quote ($7.50-$8.50 per module, "not independently verified"); the rest are ASSUMED.
# Cross-check the IFF package gives: $28-$32 per airframe for three E22 modules, antennas and passives.
E22_USD = (7.50, 8.50)
IFF_QUOTE_3_MODULE_USD = (28.0, 32.0)
BOM_ROWS = (
    # id, name, qty, kg, usd_lo, usd_hi, basis
    ("26ELE-781", "identification radios: E22-400T30S (433 MHz) and E22-900T30S (868/915 MHz)", 2,
     M_E22_400_KG + M_E22_900_KG, 2 * E22_USD[0], 2 * E22_USD[1], "IFF package team quote per module, unverified"),
    ("26ELE-782", "identification host: ESP32-C3 board with a u.FL antenna connector (2.4 GHz hop, signing)", 1,
     M_C3_KG, 2.0, 5.0, "ASSUMED class price; the standard SuperMini has a chip antenna only, a u.FL variant is needed"),
    ("26ELE-783", "identification whips: 433 MHz helical, 868/915 MHz whip, 2.4 GHz whip, with pigtails", 3,
     M_ANT_433_KG + M_ANT_868_KG + M_ANT_24_KG + 3 * M_PIGTAIL_KG, 6.0, 18.0, "ASSUMED"),
    ("26ELE-784", "identification converters 12 V to 5 V (3), brackets and grommets (3), potting", 3,
     3 * (M_BUCK_KG + M_BRACKET_KG + M_POT_KG), 10.0, 22.5, "ASSUMED"),
    ("26ELE-785", "identification harness set R1-R7: feeds, serial runs, coax to the forward whip", 1,
     M_HARNESS_KG, 4.0, 10.0, "ASSUMED; mass from the placement table"),
    ("26ELE-786", "identification film heaters with thermostat (2): the two E22 units, cold only", len(HEATED),
     len(HEATED) * M_HEATER_KG, 6.0, 16.0, "ASSUMED class price"),
)
INSTALL_H = 1.25                               # h per aircraft: three skin penetrations, bracket bonds, runs, provisioning — ASSUMED


# ═════════════════════════════════════════════════════════════ 5. power
def p5_mean_w(tx_on=True, duty=None):
    """Logic-side (5 V) mean power, W."""
    duty = DUTY if duty is None else duty
    rx = V_LOGIC * (I_C3_A + 2 * I_E22_RX_A)
    tx = 2 * V_LOGIC * (I_E22_TX_A - I_E22_RX_A) * duty if tx_on else 0.0
    es = (V_LOGIC * (I_C3_TX_A - I_C3_A) * ESPNOW_FRAME_S * ESPNOW_FRAMES_PER_PERIOD / PERIOD_S) if tx_on else 0.0
    return rx + tx + es


def rail_mean_w(tx_on=True, duty=None):
    """The 12 V rail's mean draw, W (converter loss and quiescent included)."""
    return p5_mean_w(tx_on, duty) / BUCK_ETA + N_BUCK * BUCK_IQ_W


# beacon policy per EMCON mode. The default is ON in every mode (identification is fleet-wide);
# EMCON-0's label says "0 W radiated", which a beacon contradicts: the owner rules (OWNER_DECISIONS).
BEACON_ON = {m: True for m in pd.EMCON}
ID_MODES = tuple(pd.EMCON)
ID_RAIL_MODE_W = {m: rail_mean_w(BEACON_ON[m]) for m in ID_MODES}
ID_RAIL_W = ID_RAIL_MODE_W[pd.EMCON_DESIGN]    # W at the 12 V rail, mean, the figure `sys` books
ID_RAIL_RX_ONLY_W = rail_mean_w(False)
P5_PEAK_W = V_LOGIC * (I_C3_A + 2 * I_E22_TX_HI_A)
RAIL_PEAK_W = P5_PEAK_W / BUCK_ETA + N_BUCK * BUCK_IQ_W   # both radios keyed together (fan-out), the worst case
RAIL_PEAK_A = RAIL_PEAK_W / 12.0
PEAK_FACTOR = RAIL_PEAK_W / ID_RAIL_W

RF_RADIATED_MEAN_W = 2 * RF_OUT_W * DUTY       # mean RF leaving the airframe, the two sub-GHz radios
BLIND_FRAC = DUTY                              # each sub-GHz receiver is deaf this fraction of the time (half duplex)


def feed_drop():
    """(run id, peak A, drop V, fraction of 12 V) for each 12 V feed at the burst peak."""
    peak = {"R1": V_LOGIC * I_E22_TX_HI_A, "R2": V_LOGIC * I_E22_TX_HI_A, "R3": V_LOGIC * I_C3_A}
    rows = []
    for r in RUN_ROWS:
        if r["id"] in peak:
            i = peak[r["id"]] / BUCK_ETA / 12.0 + (HEATER_RATED_W / 12.0 if (r["id"] == "R1" or r["id"] == "R2") else 0.0)
            v = i * 2 * r["length"] * awg_ohm_per_m(r["awg"])
            rows.append((r["id"], i, v, v / 12.0))
    return rows


# ═════════════════════════════════════════════════════════════ 5b. the tail
# Mass hung on the booms lowers the tail-on-booms modes. A bound, not a model run: f scales as 1/sqrt(m) on the tail
# row's mass (the empennage and the booms carry the generalized mass of the heave mode), and the set's boom-side
# mass is the two boom sites plus the aft half of every run that ends on a boom.
TAIL_ROW = "tail booms + empennage"
M_TAIL_ROW_KG = [m for n, m, _x, _z, _b in pd.mass_items(dP=pd.DP_NOSE, m_ballast=0.0) if n == TAIL_ROW][0]
BOOM_RUNS = ("R2", "R3", "R4", "R6")           # each spans pod to boom; half its mass is taken as boom-side
M_BOOM_SIDE_KG = (unit_kg("SB") + whip_kg("SB") + unit_kg("PB") + whip_kg("PB") + (M_HEATER_KG if "SB" in HEATED else 0.0)
                  + sum(r["kg"] for r in RUN_ROWS if r["id"] == "R5")
                  + 0.5 * sum(r["kg"] for r in RUN_ROWS if r["id"] in BOOM_RUNS))
TAIL_MODE_SHIFT_FRAC = -0.5 * M_BOOM_SIDE_KG / M_TAIL_ROW_KG
TAIL_NOTCH_HZ = flutter26e.NOTCH_TAIL_HZ
TAIL_NOTCH_BW_HZ = flutter26e.NOTCH_TAIL_BW_HZ
TAIL_MODE_SHIFT_HZ = TAIL_MODE_SHIFT_FRAC * TAIL_NOTCH_HZ


# ═════════════════════════════════════════════════════════════ 6. heat
# Lumped unit: the module or board plus its converter, one film coefficient. The still-air value bounds the hot
# case (least cooling); the bracket-coupled value bounds the cold case (least self-heating). Bench soak replaces both.
E22_BOARD_M = (0.0405, 0.025, BOARD_T_M)       # m
C3_BOARD_M = (0.0225, 0.018, 0.003)            # m, SuperMini class — ASSUMED
BUCK_BOARD_M = (0.015, 0.015, BOARD_T_M)       # m — ASSUMED


def _area(box):
    L, Wd, T = box
    return 2 * L * Wd + 2 * (L + Wd) * T


AREA_UNIT_M2 = {"F": _area(E22_BOARD_M) + _area(BUCK_BOARD_M), "SB": _area(E22_BOARD_M) + _area(BUCK_BOARD_M),
                "PB": _area(C3_BOARD_M) + _area(BUCK_BOARD_M)}
H_HI_W_M2K = 20.0                              # W/m^2 K, bracket-coupled and in moving air — ASSUMED


def site_dissipation_w(s):
    """(mean W, peak W while keyed) dissipated at one site: module plus its converter."""
    if s == "PB":
        p5 = V_LOGIC * I_C3_A
        mean = p5 / BUCK_ETA - p5 + BUCK_IQ_W + p5
        return mean, mean
    rx = V_LOGIC * I_E22_RX_A
    tx_in = V_LOGIC * I_E22_TX_HI_A
    mean5 = rx + (V_LOGIC * (I_E22_TX_A - I_E22_RX_A)) * DUTY
    mod_mean = mean5 - RF_OUT_W * DUTY
    mod_peak = tx_in - RF_OUT_W
    buck_mean = mean5 / BUCK_ETA - mean5 + BUCK_IQ_W
    buck_peak = tx_in / BUCK_ETA - tx_in + BUCK_IQ_W
    return mod_mean + buck_mean, mod_peak + buck_peak


def _env():
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import fischer26ele_env as env
        return env
    except Exception:
        return None


def air_c():
    """Hot-day and cold air at each unit, C, with the source. F sits in the main bay; the boom units are bounded by the
    static sun-soak figure `env` holds for the nose shell (a carbon enclosure in sun, core off)."""
    e = _env()
    if e is None:
        return dict(hot={"F": pd.T_AMB_MAX + 17.0, "SB": pd.T_AMB_MAX + 10.0, "PB": pd.T_AMB_MAX + 10.0},
                    cold=-40.0, src="env not importable: ASSUMED bounds")
    return dict(hot={"F": e.T_MAIN_BAY_HOT_C, "SB": e.T_NOSE_AIR_HOT_OFF_C, "PB": e.T_NOSE_AIR_HOT_OFF_C},
                cold=e.T_CLUSTER_MIN_C,
                src="env.T_MAIN_BAY_HOT_C (F, ground soak), env.T_NOSE_AIR_HOT_OFF_C (boom units, static sun soak); "
                    "env.T_CLUSTER_MIN_C (cold)")


def thermal_rows():
    """Per site: mean W, keyed W, steady rise at the two film coefficients, burst rise, hot margin at each, cold
    margin at the high coefficient (K against the class limits)."""
    A = air_c()
    rows = []
    for s in SITE_ORDER:
        pm, pk = site_dissipation_w(s)
        dt_lo = pm / (H_STILL_W_M2K * AREA_UNIT_M2[s])
        dt_hi = pm / (H_HI_W_M2K * AREA_UNIT_M2[s])
        m = SITES[s]["hw"][1] + M_BUCK_KG
        dt_b = (pk * AIRTIME_S) / (m * C_MODULE_J_KGK) if s != "PB" else 0.0
        hot_lo = T_MODULE_MAX_C - (A["hot"][s] + dt_lo + dt_b)
        hot_hi = T_MODULE_MAX_C - (A["hot"][s] + dt_hi + dt_b)
        cold0 = (A["cold"] + dt_hi) - T_MODULE_MIN_C
        hw = HEATER_RATED_W if s in HEATED else 0.0
        cold = cold0 + hw / (H_HI_W_M2K * AREA_UNIT_M2[s])
        rows.append(dict(s=s, pm=pm, pk=pk, dt_lo=dt_lo, dt_hi=dt_hi, dt_b=dt_b, hot_lo=hot_lo, hot_hi=hot_hi, cold=cold,
                         cold0=cold0, heater=hw, t_hot=A["hot"][s]))
    return rows


def cold_heater_w(s, T_goal_c=-35.0):
    """Electrical W that would hold the unit at T_goal in the cold-case air with the high coefficient (what a heater
    would have to add to the unit's own mean dissipation). Not booked: the owner decides."""
    A = air_c()
    pm, _pk = site_dissipation_w(s)
    return max(0.0, H_HI_W_M2K * AREA_UNIT_M2[s] * (T_goal_c - A["cold"]) - pm)


# ═════════════════════════════════════════════════════════════ 7. requirements and decisions
def requirements():
    sep = site_separation()
    clr = clearances()
    drops = feed_drop()
    th = thermal_rows()
    lc = line_clearance()
    plc = platform_clearances()
    return [
        ("R-IDN-1", "the set is booked in the weight statement (mass) and the hotel table (sys)",
         "BOOKED", f"{M_SET_KG * 1000:.0f} g, {ID_RAIL_W:.2f} W at the 12 V rail"),
        ("R-IDN-2", "three bands on three sites, no site carries two",
         "MET" if len({SITES[s]["band"] for s in SITE_ORDER}) == 3 else "NOT MET", "nose, starboard boom, port boom"),
        ("R-IDN-3", f"every site >= {SPACING_RULE_M:.2f} m (one 433 MHz wavelength) from every pylon (mast swept) and the dome",
         "MET" if min(c[2] for c in clr) >= SPACING_RULE_M else "NOT MET",
         f"smallest {min(c[2] for c in clr):.2f} m"),
        ("R-IDN-4", f"every pair of sites >= {SEPARATION_RULE_M:.1f} m apart (one strike, one band)",
         "MET" if min(s[2] for s in sep) >= SEPARATION_RULE_M else "NOT MET", f"smallest {min(s[2] for s in sep):.2f} m"),
        ("R-IDN-5", f"voltage drop on every 12 V feed <= {MAX_DROP_FRAC:.0%} at the burst peak",
         "MET" if max(d[3] for d in drops) <= MAX_DROP_FRAC else "NOT MET", f"worst {max(d[3] for d in drops):.2%}"),
        ("R-IDN-6", f"hot day: every unit <= {T_MODULE_MAX_C:.0f} C (vendor limit, cited), still-air bound; the port boom unit's bracket is a thermal pad to the boom skin",
         "MET" if min(r["hot_lo"] for r in th) > 0 else ("OPEN" if min(r["hot_hi"] for r in th) > 0 else "NOT MET"),
         "margin at h = %.0f / %.0f W/m^2 K: %s K (smallest by site: %s)" % (
             H_STILL_W_M2K, H_HI_W_M2K,
             " / ".join(f"{min(r['hot_lo'] for r in th):.0f}" if i == 0 else f"{min(r['hot_hi'] for r in th):.0f}" for i in range(2)),
             ", ".join(f"{r['s']} {r['hot_lo']:.0f}" for r in th))),
        ("R-IDN-7", f"cold: every unit >= {T_MODULE_MIN_C:.0f} C (vendor limit, cited) at the mountain station, with the booked thermostat heaters ({HEATER_RATED_W:.1f} W each on {', '.join(HEATED)}, {ID_HEATER_COLD_W:.1f} W in the cold corner only)",
         "MET" if min(r["cold"] for r in th) > 0 else "NOT MET",
         "margin at h = %.0f: %s K (without the heaters: %s K)" % (H_HI_W_M2K, ", ".join(f"{r['s']} {r['cold']:+.1f}" for r in th),
                                                                  ", ".join(f"{r['s']} {r['cold0']:+.1f}" for r in th))),
        ("R-IDN-10", f"the boom-side mass moves the tail heave mode inside the notch's half band ({TAIL_NOTCH_BW_HZ / 2:.2f} Hz)",
         "MET" if abs(TAIL_MODE_SHIFT_HZ) < 0.5 * TAIL_NOTCH_BW_HZ else "NOT MET",
         f"{M_BOOM_SIDE_KG * 1000:.0f} g on a {M_TAIL_ROW_KG:.2f} kg row: {TAIL_MODE_SHIFT_FRAC:.2%}, {TAIL_MODE_SHIFT_HZ:+.3f} Hz on "
         f"{TAIL_NOTCH_HZ:.2f} Hz (a bound; a ground vibration test replaces it)"),
        ("R-IDN-8", f"every whip tip >= {MIN_LINE_CLEAR_M:.2f} m from the riser and bridle line in deployment (yaw +/-{YAW_DEPLOY_DEG:.0f} deg, line pitch {PITCH_DEPLOY_DEG[0]:.0f}-{PITCH_DEPLOY_DEG[1]:.0f} deg, ASSUMED envelope)",
         "MET" if min(lc.values()) >= MIN_LINE_CLEAR_M else "NOT MET",
         "smallest by site: " + ", ".join(f"{k} {v:.2f} m" for k, v in lc.items()) + "; a drop test with the whips fitted confirms (geometry only)"),
        ("R-IDN-9", f"every site >= {SPACING_RULE_M:.2f} m (one 433 MHz wavelength) from the platform's C2 belly element and the GNSS antenna",
         "MET" if min(c[2] for c in plc) >= SPACING_RULE_M else "NOT MET",
         f"smallest {min(c[2] for c in plc):.2f} m (geometry only: coupling between the bands and the C2 or GNSS receivers is a bench question, D7)"),
    ]


OWNER_DECISIONS = (
    ("beacon in EMCON-0",
     "EMCON-0 SILENT is defined as 0 W radiated. A fleet-wide beacon radiates. The package books the beacon ON in every "
     "mode (the owner's stated position: identification is fleet-wide). If the owner wants it inhibited in EMCON-0 the "
     f"hotel falls by {ID_RAIL_MODE_W[pd.EMCON_DESIGN] - ID_RAIL_RX_ONLY_W:.2f} W."),
    ("shared radios or a separate receive set",
     f"Adopted: shared (each radio is a transceiver). A separate set adds {SEPARATE_RX_DELTA_KG * 1000:.0f} g and two skin "
     "penetrations on a carbon shell."),
    ("common-mode blind window",
     f"The IFF firmware keys both sub-GHz radios together, so both receivers are deaf for the same {AIRTIME_S * 1000:.0f} ms "
     f"every {PERIOD_S:.0f} s ({BLIND_FRAC:.1%}). Staggering the keying (IFF section 4 says it is not implemented) would "
     "keep one band listening. It is an IFF firmware change, not an airframe one."),
    ("cold remedy",
     f"Adopted: thermostat film heaters on the two E22 units ({ID_HEATER_COLD_W:.1f} W at the 12 V rail in the cold corner only, "
     f"{len(HEATED) * M_HEATER_KG * 1000:.0f} g). The vendor lists -40 C for every E22 and no wider-range variant, so a wider part is not an option. "
     "Without the heaters the two units sit 1.6 K below the limit at the mountain station."),
    ("one ESP32-C3 holds the keys for all three bands",
     "Placement separates the antennas and the modules. The C3 is common to all three bands by the IFF design, so one hit "
     "on the port boom site takes the 2.4 GHz hop and the signing for the other two. A second C3 is the IFF owner's call."),
)

NOT_COVERED = (
    "antenna patterns, isolation between antennas, interference with the aircraft's C2 link: D7, bench work",
    "range or reach of any band",
    "the E22 receive current: the vendors cite 13-14 mA, the figure here is a 15 mA bound above it",
    "the heater and thermostat parts: ASSUMED class mass and price; the E22 temperature limits are cited, the film coefficients are not",
    "the IFF firmware: never compiled with a real ESP-IDF (its own status)",
    "a drop test with the whips fitted (R-IDN-8 is geometry only), and the bench check of band-to-C2/GNSS coupling (R-IDN-9 is geometry only)",
)

ASSUMPTIONS = (
    ("every mass not marked CITED", "no part is chosen; weigh the parts"),
    ("sites: forward crown 0.15 m ahead of the wing-root leading edge, boom tops 0.25 m ahead of the tail quarter-chord", "a mounting study can move them; the module re-derives every figure"),
    ("converter efficiency 0.88, 10 mW quiescent", "class figures"),
    ("E22 receive current 15 mA, ESP32-C3 85 mA receiving and 130 mA transmitting", "vendors cite 13 and 14 mA for the E22: 15 mA is a bound; the C3 figures are class assumptions"),
    ("heaters 0.5 W each, 6 g each; whip lengths; deployment yaw and pitch envelope; the 0.10 m line clearance rule", "design values, stated; a drop test and a cold soak replace them"),
    ("h = 8 W/m^2 K still air, 900 J/kg K", "bounds the module temperature; a bench soak replaces it"),
)


# ═════════════════════════════════════════════════════════════ 8. the handover register
HANDOVER = (
    ("2.1", "identification receiver set mass", "DONE", f"{M_SET_KG * 1000:.0f} g bottom-up (handover estimate 100-150 g); in mass via `idn`"),
    ("2.2", "receiver hotel load per EMCON mode", "DONE", f"{ID_RAIL_W:.2f} W mean at the 12 V rail in every mode; in sys; peak {RAIL_PEAK_W:.1f} W for {AIRTIME_S * 1000:.0f} ms"),
    ("2.3", "receiver heat into the SDR tray", "DONE", "not in the tray: the units sit outside it; about 1.1 W in total; per-site heat and the hot and cold margins in `idn` (cold met with booked heaters)"),
    ("2.4", "antenna placement", "DONE", "three sites, one band each, clearances to pylons, dome, C2, GNSS and the parachute line tabulated (geometry only)"),
    ("2.5", "fail-closed on loss of companion", "OWNER", "logic position; goes in the pseudo code as a state with the owner's sign-off pending"),
    ("2.6", "stale vouches inhibit and never expire into permission", "OWNER", "same"),
    ("2.7", "FRIENDLY_GUARD_DEG", "OWNER", "cannot be set without a beam pattern (D7); the package states it is set operationally"),
    ("2.8", "mast stow interlock", "DONE", "specified: rec.STOW_RULE (azimuth aft, elevation 0, the stow time, started at upset detection, margin to the pilot chute), pay.STOW_TOL_DEG (the window, ASSUMED) and R-SD-LE-11; the pseudo code carries them as the interlock the flight code reads"),
)


# ═════════════════════════════════════════════════════════════ 9. reports
def mass_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3 `idn`: FLEET IDENTIFICATION SET")
    _hr()
    print()
    print("1. MASS, PART BY PART")
    for lab, kg, x, z, b in PARTS:
        print(f"  {kg * 1000:7.2f} g  x {x:5.2f} z {z:+6.3f}  {b:<11s}{lab}")
    print(f"  {'':9s}hardware {M_HARDWARE_KG * 1000:.1f} g, harness {M_HARNESS_KG * 1000:.1f} g ({sum(r['length'] for r in RUN_ROWS):.1f} m of run)")
    print(f"  set {M_SET_KG * 1000:.1f} g at x {X_SET:.3f} m, z {Z_SET:+.3f} m. The handover's own estimate was "
          f"{HANDOVER_ESTIMATE_KG[0] * 1000:.0f}-{HANDOVER_ESTIMATE_KG[1] * 1000:.0f} g, and said it was not computed.")
    say(f"The harness is the larger share because the three sites are metres apart on purpose (one band lost per hit). A separate "
        f"receive-only set would add {SEPARATE_RX_DELTA_KG * 1000:.0f} g.")
    print()


def placement_report():
    print("2. PLACEMENT (positions aft of the nose tip, y to starboard, z up)")
    for s in SITE_ORDER:
        d = SITES[s]
        print(f"  {s:3s} {d['name']:<46s} x {d['x']:5.2f} y {d['y']:+5.2f} z {d['z']:+6.3f}  {d['band']}")
    say("The airframe skin is carbon. A chip antenna inside it is shielded, so every band takes an external whip through a "
        "dielectric grommet. The forward site sits on the crown line the loft draws at that station.")
    print(f"  clearance to the pylons (mast swept, reach {MAST_REACH_M:.2f} m) and the dome; rule >= {SPACING_RULE_M:.2f} m "
          f"(one 433 MHz wavelength, ASSUMED):")
    for s, it, d, lam in clearances() + platform_clearances():
        print(f"    {s:3s} {it:<26s}{d:6.2f} m  {lam:5.2f} lambda_433")
    print(f"  whip tip to the riser and bridle line in deployment (yaw +/-{YAW_DEPLOY_DEG:.0f} deg, pitch {PITCH_DEPLOY_DEG[0]:.0f}-{PITCH_DEPLOY_DEG[1]:.0f} deg; rule >= {MIN_LINE_CLEAR_M:.2f} m):")
    for k, v in line_clearance().items():
        print(f"    {k:3s} {v:6.2f} m")
    print("  between sites (rule >= %.1f m):" % SEPARATION_RULE_M)
    for a, b, d in site_separation():
        print(f"    {a:3s} to {b:3s}{d:6.2f} m")
    print()


def power_report():
    print("3. ELECTRICAL LOAD")
    print(f"  beacon air time (Semtech formula, SF{LORA_SF}/{LORA_BW_HZ / 1e3:.0f} kHz, CR 4/5, {FRAME_BYTES} B): "
          f"{AIRTIME_S * 1000:.1f} ms every {PERIOD_S:.0f} s (jitter {AIRTIME_JITTER_S[0]:.2f}-{AIRTIME_JITTER_S[1]:.2f} s) = "
          f"{DUTY:.1%} per sub-GHz radio")
    print(f"  mean at the 12 V rail: {ID_RAIL_W:.2f} W with the beacon on, {ID_RAIL_RX_ONLY_W:.2f} W receive only")
    print(f"  burst peak, both sub-GHz radios keyed together: {RAIL_PEAK_W:.1f} W ({RAIL_PEAK_A:.2f} A at 12 V), "
          f"{PEAK_FACTOR:.1f} x the mean, for {AIRTIME_S * 1000:.0f} ms")
    print(f"  RF leaving the airframe, mean: {RF_RADIATED_MEAN_W:.2f} W (two radios at {RF_OUT_W:.0f} W, duty {DUTY:.1%})")
    print("  per EMCON mode (beacon ON in every mode, see the decisions):")
    for m in ID_MODES:
        print(f"    {m:<18s}{ID_RAIL_MODE_W[m]:6.2f} W")
    print("  feed drop at the burst peak:")
    for rid, i, v, f in feed_drop():
        print(f"    {rid}  {i:5.3f} A  {v * 1000:6.1f} mV  {f:.2%} of 12 V")
    print(f"  receive-blind window: both sub-GHz receivers are deaf together for {AIRTIME_S * 1000:.0f} ms every {PERIOD_S:.0f} s "
          f"({BLIND_FRAC:.1%} of the time); the 2.4 GHz hop is separate.")
    print()


def thermal_report():
    A = air_c()
    print("4. HEAT")
    say(f"Air: {A['src']}. The nose bay is NOT used: env's hot-day nose air is {_env().T_NOSE_AIR_HOT_FLIGHT_C:.0f} C in flight "
        f"(PAs in the tray, bounding), above the {T_MODULE_MAX_C:.0f} C class limit before the module heats itself, so the 433 MHz "
        "module sits in the main bay and only its whip is at the nose." if _env() is not None else "Air: assumed bounds.")
    print(f"  limits {T_MODULE_MIN_C:.0f} to {T_MODULE_MAX_C:.0f} C (E22, CITED from the vendor pages); film coefficient {H_STILL_W_M2K:.0f} (hot bound) "
          f"and {H_HI_W_M2K:.0f} (cold bound) W/m^2 K")
    print(f"  {'site':5s}{'mean W':>8s}{'keyed W':>9s}{'air hot C':>10s}{'dT lo K':>9s}{'dT hi K':>9s}{'burst K':>8s}{'hot m lo':>9s}{'hot m hi':>9s}{'cold m':>8s}{'cold m0':>9s}")
    for r in thermal_rows():
        print(f"  {r['s']:5s}{r['pm']:8.2f}{r['pk']:9.2f}{r['t_hot']:10.1f}{r['dt_lo']:9.1f}{r['dt_hi']:9.1f}{r['dt_b']:8.2f}"
              f"{r['hot_lo']:9.0f}{r['hot_hi']:9.0f}{r['cold']:+8.1f}{r['cold0']:+9.1f}")
    say("None of the three units sits in the SDR tray (the nose whip's module is in the main bay), so the tray's heat budget is unchanged: "
        "the set's whole dissipation is about 1.1 W. Hot margin is positive at the bracket-coupled coefficient and may go "
        "negative at the still-air bound; the port boom unit (the ESP32-C3 board, powered through its own regulator) is the tight one. "
        "A soak on the bench decides. Cold case: without a heater the two E22 units sit 1.6 K under the limit at the mountain station "
        f"(column cold m0). Holding them {COLD_DESIGN_MARGIN_K:.0f} K above it takes {', '.join(f'{s} {cold_heater_w(s, T_MODULE_MIN_C + COLD_DESIGN_MARGIN_K):.2f} W' for s in HEATED)} "
        f"of heater; {HEATER_RATED_W:.1f} W thermostat film heaters are booked on {', '.join(HEATED)} ({ID_HEATER_COLD_W:.1f} W, cold corner only, in sys).")
    print()


def requirements_report():
    print("5. REQUIREMENTS")
    for tag, what, st, why in requirements():
        print(f"  {tag}  {st:<7s} {what}")
        say(why, indent=14)
    print()
    print("6. OWNER DECISIONS THIS MODULE CANNOT TAKE")
    for k, v in OWNER_DECISIONS:
        say(f"* {k}: {v}")
    print()
    print("7. THE 2026-10-06 HANDOVER, ITEM BY ITEM (this package's items)")
    for n, what, st, how in HANDOVER:
        say(f"{n} {what}: {st}. {how}")


def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_idn selfcheck {n}: {msg}")

    ok(abs(AIRTIME_S - 0.2263) < 5e-4, "Semtech airtime reproduces the IFF package's 226.3 ms at SF9/125 kHz")
    ok(abs(lora_airtime_s(7, 500e3) - 0.0180) < 5e-4, "and its 18.0 ms at SF7/500 kHz")
    ok(abs(lora_airtime_s(12, 125e3) - 1.6466) < 5e-3, "and its 1646.6 ms at SF12/125 kHz")
    ok(abs(awg_area_m2(24) * 1e6 - 0.2047) < 0.005, "24 AWG area")
    ok(abs(awg_ohm_per_m(24) - 0.0842) < 0.002, "24 AWG resistance 25.67 ohm/kft = 84.2 ohm/km")
    ok(abs(awg_ohm_per_m(26) - 0.1339) < 0.003, "26 AWG resistance 40.81 ohm/kft = 133.9 ohm/km")
    ok(abs(sum(p[1] for p in PARTS) - M_SET_KG) < 1e-12, "parts sum to the set")
    ok(abs(X_SET - sum(p[1] * p[2] for p in PARTS) / M_SET_KG) < 1e-12, "centroid")
    ok(abs(M_SET_KG - M_HARDWARE_KG - M_HARNESS_KG) < 1e-12, "hardware plus harness")
    ok(abs(sum(r[3] for r in BOM_ROWS) - M_SET_KG) < 1e-9, "the BOM rows carry the set's whole mass")
    ok(ID_RAIL_W > ID_RAIL_RX_ONLY_W > 0, "beacon adds load")
    ok(RAIL_PEAK_W > ID_RAIL_W, "peak above mean")
    ok(abs(DUTY - AIRTIME_S / PERIOD_S) < 1e-15, "duty")
    ok(abs(SITES["F"]["z"] - crown_z(SITES["F"]["x"])) < 1e-12, "forward whip on the loft's crown")
    ok(SITES["F"]["z"] < SITES["SB"]["z"], "boom tops above the nose crown")
    ok(all(SITES[s]["band"] != SITES[t]["band"] for s in SITE_ORDER for t in SITE_ORDER if s != t), "one band per site")
    ok(all(st in ("MET", "OPEN", "BOOKED", "NOT MET") for _t, _w, st, _y in requirements()), "requirement statuses are the four words")
    ok(all(r["cold"] > 0 for r in thermal_rows()) == (requirements()[6][2] == "MET"), "cold status follows the margins")
    ok(all(r["cold0"] < COLD_DESIGN_MARGIN_K for r in thermal_rows() if r["s"] in HEATED), "the heated units are those that cannot hold the margin unaided")
    ok(all(r["cold0"] >= COLD_DESIGN_MARGIN_K for r in thermal_rows() if r["s"] not in HEATED), "the unheated unit holds it unaided")
    ok(all(HEATER_RATED_W >= cold_heater_w(s, T_MODULE_MIN_C + COLD_DESIGN_MARGIN_K) for s in HEATED), "the rated heater covers the computed need")
    ok(min(c[2] for c in platform_clearances()) > 0.5, "platform antennas are in the clearance table")
    ok(abs(rail_mean_w(True) - ID_RAIL_W) < 1e-12 or pd.EMCON_DESIGN not in BEACON_ON, "design-mode figure")
    if verbose:
        print(f"  idn selfcheck: {n} checks OK")
    return n


def main():
    mass_report()
    placement_report()
    power_report()
    thermal_report()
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
    print("NOT COVERED")
    _hr()
    for x in NOT_COVERED:
        say("- " + x)


if __name__ == "__main__":
    main()
