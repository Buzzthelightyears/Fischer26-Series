#!/usr/bin/env python3
"""
Fischer 26E — PRELIMINARY DESIGN, FOUNDATION LAYER
==================================================

Geometry, battery pack, drag, weight-and-balance, electric propulsion match and
performance at the design altitude for the 26E high-altitude ISR mapper.
Re-runnable: every number below is computed here, and the page text is
generated from this file rather than typed alongside it.

WHAT THIS IS
------------
A preliminary design (PDR level). It takes the mission the encyclopedia states
for the 26E — a cooled-MWIR zoom gimbal, a Starlink backhaul, two wing mast
gimbals and a dorsal dome mast, held on station at 3,200 m AGL for the required time
over Nordic terrain — and SIZES an aircraft that flies it, rather than restating
the ~29 kg / 3,340 Wh / 16.4 m/s table the encyclopedia carries. It fixes the
external geometry, builds the pack from a named cell, produces a real drag
polar, closes the weight and balance with a CG envelope, matches a motor and
propeller, and re-derives performance from those. It is the layer everything
downstream imports.

RE-BASELINE 2 (2026-09-28)
--------------------------
v1 of this file froze a 44.22 kg aircraft for 4 h. Its layer-3 round composed
55.24 kg, 2.33 h and a -6% aft static margin, and showed the 4 h mission has
no fixed point once the build-ups are in the loop. The operator first set
2.0 h; two layer-3 passes grew that aircraft 58 -> 74 -> 90 kg without
settling. The operator then set 1.5 h with the wing loading bounded by the
launcher `ops` designed (hot-and-high corner, peak g at CAT_G_MAX). This file
carries every layer-3 build-up as a CITED snapshot in the sizing loop
(section 4), sizes the motor at constant power loading (R-PD-MOTOR), adopts
the 24 V servo distribution (R-SYS-16) and solves the wing station for balance
(R-PD-CG). The snapshots were iterated with `mass`'s composed statement until
the two agree (last pass: `mass` composes 62.21 kg against 62.16 kg here, 5 of 5
convergence rows inside tolerance; the loop was relaxed by half after it
limit-cycled on discrete choices — pack strings, servo class, ply counts).

REVISION 4 (2026-10-06)
-----------------------
The engineering-package handover of 2026-10-06 (section 3) makes the 26E the
mesh backbone: relay transmit is continuous in every flight phase, climb
included, and the aircraft carries the fleet identification set (SWEUKR IFF
beacon, option C, and the airborne courier's receive bank). Both are booked
here as layer-1 inputs CITED from `sys` (HOTEL_ITEMS rows, ID_SET_MASS in the
avionics row); `fischer26e_relay.py` carries the burst, RELAY_RESERVE, the
Starlink pointing and the relay arbitration. Re-converged: 12S19P on a
4.55 m^2 wing. The loop limit-cycled between `prop`'s two- and three-blade
32 in props (a near-tie in its screen at this mass) and is frozen at the state
where `mass` composes inside all five bands, layer 1 carrying the heavier
motor group.

REVISION 3 (2026-09-29)
-----------------------
Operator decisions: the pack is sized for T_ONSTATION_DESIGN = the 1.5 h
requirement + 5% (ENDURANCE_DESIGN_MARGIN); the requirement is stated in clear
air on an ISA day; the cold corner is -40 C static at station altitude
(DT_COLD), with the ground cold-soak case at the field (DT_COLD_GROUND). Cruise
flies `prop`'s motor x ESC efficiency (ETA_M_CRUISE_CITED x ETA_ESC_CRUISE_CITED, A-48),
so this file and `mass` fly one on-station chain. The nose stations follow
`loft` (A-51). size_design() no longer reports a slow-but-closing map as "no
fixed point" (found by the claims ledger): it brackets and bisects when the
relaxed iteration runs out of steps. Re-converged: `mass` composes within its
bands on all 5 convergence rows (section 8 of `mass`).

WHAT THIS IS NOT
----------------
Not a manufacturing package and not a substantiation. No drawings, no layups,
no acceptance test, and nothing here has been weighed, flown or put on a bench.
Structures, stability derivatives, the propeller map, the thermal case and the
sensor geometry are the next layers and are deliberately NOT in this file.

METHOD AND SOURCES
------------------
Component drag build-up follows the flat-plate/form-factor method (Raymer,
*Aircraft Design: A Conceptual Approach*, ch. 12). Airfoil data is the SD7062
from the UIUC Low-Speed Airfoil Tests (Selig, Guglielmo, Broeren, Giguère,
*Summary of Low-Speed Airfoil Data* vol. 1, 1995) — wind-tunnel data at the
Reynolds number this wing actually flies at, which a NACA 4-digit section from
Abbott & von Doenhoff does not give below Re 3e6. Cell data is the Molicel
INR-21700-P45B datasheet. Motor data is T-Motor's published U-series class
figures and is marked where a loss constant is assumed. Anything assumed rather
than derived or cited is marked ASSUMED in the output and listed at the end.

THE THREE FINDINGS THIS FILE MAKES AGAINST THE ENCYCLOPEDIA (R-PD-MASS, R-PD-VC,
R-PD-CELL)
-------------------------------------------------------------------------------
* R-PD-MASS. The published ~29 kg table gives the pack 20.7 kg and leaves 8.3 kg
  for everything else. The payload set the spec-card calls canonical — the
  cooled gimbal, the Starlink terminal, two mast gimbals and a dome mast — is
  itself about 6 kg before any airframe, motor, pack structure, recovery
  system or wiring exists. The non-pack empty mass built up in section 4 is
  roughly 1.5x the figure the table leaves room for, and the pack fraction the
  table implies (71%) has not been achieved by any fixed-wing battery aircraft
  that carries a payload. The mass is therefore SOLVED here as a fixed point of
  the mission, not asserted.
* R-PD-VC. The published 16.4 m/s cruise is 1.3x the SEA-LEVEL stall speed. At
  3,200 m AGL over 500 m terrain the density ratio is 0.85 and the same
  aircraft stalls at 1.09x that speed; 16.4 m/s TAS at the design altitude is
  inside the stall band. Cruise is DERIVED here at the design altitude from the
  polar and the stall margin, and every power and endurance figure follows it.
* R-PD-CELL. On the cell this file baselines — the one cited cell that is
  rated to discharge at the -40 C the climate envelope demands — the mission
  closes at the mass section 7 solves, which is well above the encyclopedia's
  table. On a silicon-anode cell it closes near the encyclopedia's mass class,
  and that cell is quote-only, has no published -40 C rating, and has not been
  on this programme's bench. Both closures are printed. The BASELINE is the
  cited cell; the alternative is carried as a priced decision, not adopted.

DESIGN DECISIONS FIXED BY THE OPERATOR (from the F.7E spec-card, 2026-09-07)
---------------------------------------------------------------------------
* payload: one cooled-MWIR 640x512 EO/IR zoom gimbal on the belly, one Starlink
  Mini terminal, two wing mast gimbals (three masts each), one dorsal dome mast
* battery-electric, Western outrunner, pusher
* pneumatic rail catapult launch; parachute + airbag recovery (the airframe is
  survivable and is built to be recovered — spec-card)
* climate envelope -40 C to +50 C; terrain-following at 3,200 m AGL
"""
import math

# ─────────────────────────────────────────────────────────────── constants
G0 = 9.80665
RHO_SL, T_SL, P_SL = 1.225, 288.15, 101325.0
MU_SL = 1.789e-5
R_AIR, LAPSE, GAMMA = 287.053, 0.0065, 1.4


def isa(h, dT=0.0):
    """ISA density, temperature and dynamic viscosity at geopotential altitude
    h (m). `dT` is a temperature offset from standard (K) applied at constant
    pressure — the hot-day / cold-day construction."""
    T_std = T_SL - LAPSE * h
    p = P_SL * (T_std / T_SL) ** (G0 / (R_AIR * LAPSE))
    T = T_std + dT
    rho = p / (R_AIR * T)
    mu = MU_SL * (T / T_SL) ** 1.5 * (T_SL + 110.4) / (T + 110.4)   # Sutherland
    return rho, T, mu


def density_altitude(h, dT):
    """The standard altitude with the same density as (h, dT). Bisection."""
    rho_t = isa(h, dT)[0]
    lo, hi = -1000.0, 15000.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if isa(mid)[0] > rho_t:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ────────────────────────────────────────────────────────── 1. requirements
# Everything in this section is CITED from the F.7E pages (fischer26e.html,
# the executive brief and the build page, all 2026-09-07) unless marked.
H_AGL_DESIGN = 3200.0     # m AGL — the design point the spec-card states
FIELD_ELEV_DESIGN = 500.0 # m MSL — Nordic inland terrain the use-case D page
#                           describes ("AGL and MSL diverge by 500-1500 m")
FIELD_ELEV_MAX = 1500.0   # m MSL — the top of that band, the mountain corner
CRUISE_ALT = H_AGL_DESIGN + FIELD_ELEV_DESIGN      # 3,700 m MSL design point
CRUISE_ALT_MAX = H_AGL_DESIGN + FIELD_ELEV_MAX     # 4,700 m MSL mountain corner
RHO_CR, T_CR, MU_CR = isa(CRUISE_ALT)
SIGMA_CR = RHO_CR / RHO_SL
T_ONSTATION_F7E = 4.0     # h on station with the cooled camera live — the F.7E
#                           page's figure (CITED). Once the layer-3 build-ups are
#                           composed it has no fixed point at a buildable mass (v1
#                           cross-audit A-17; rev 3: it closes only past 2x, _SIZED_F7E).
T_ONSTATION_REQ = 1.5     # h — the REQUIREMENT this file sizes to: operator
#                           decision 2026-09-28. 2.0 h was tried first; two layer-3
#                           passes grew the aircraft 58 -> 74 -> 90 kg without
#                           settling (the published trade is in section 7), and
#                           the operator took 1.5 h with the launcher-bounded
#                           wing loading below
ENDURANCE_DESIGN_MARGIN = 0.05   # the pack is sized for the requirement x 1.05
#                           (operator decision 2026-09-29): rev 2 froze at zero
#                           margin and every live mass/energy contradiction then
#                           decided the requirement. The requirement stays 1.5 h.
T_ONSTATION_DESIGN = T_ONSTATION_REQ * (1 + ENDURANCE_DESIGN_MARGIN)
# The requirement is stated for an ISA day at the design field, in clear air; the
# hot (ISA+35) and cold (-40 C at station) corners are published against it by
# section 9 and `env`, not folded into it. (Rev-3 finding by `install`: the hot
# day holds about the requirement on this bookkeeping, not the design margin.)
T_AMB_MIN, T_AMB_MAX = -40.0, 50.0    # C, the dual-climate envelope
DT_HOT = 35.0             # K above ISA at the field: a +50 C sea-level day,
#                           or +45 C at 500 m. The hot-and-high corner.
# The cold corner (operator decision 2026-09-28, closing v1/rev-2 cross-audit
# A-25): the spec card's -40 C is the STATIC AIR TEMPERATURE AT STATION ALTITUDE.
# DT_COLD is the uniform ISA offset that puts the cruise air at T_AMB_MIN; the
# field under it is then warmer. The ground cold-soak case — a pack and turret
# at -40 C on the ground before launch — is DT_COLD_GROUND at the field. Rev 1-2
# carried -55 K everywhere (-64 C at cruise), which no one had specified.
DT_COLD = (T_AMB_MIN + 273.15) - isa(CRUISE_ALT)[1]              # K: -40 C at station
DT_COLD_GROUND = (T_AMB_MIN + 273.15) - isa(FIELD_ELEV_DESIGN)[1]   # K: -40 C at the field
RESERVE_FRAC = 0.10       # of usable energy held in reserve at recovery — ASSUMED,
#                           the customary 10% for a battery aircraft with a
#                           parachute recovery that needs no go-around energy
DOD_USABLE = 0.85         # usable fraction of nominal pack energy — the
#                           encyclopedia's 161.5/190 = 0.85; the same figure
#                           falls out of a 3.0 V cut-off on a P45B curve

# ── THE RELAY RADIO: ONE NAMED CONSTANT (revision 6, R-RELAY-2 decided by the lead) ──────────
# RADIO_TIER names the MANET radio this airframe flies. It is the single constant that drives
#   * this file's hotel row (RADIO_DC_W, at the 12 V rail) and its avionics mass row (RADIO_KG),
#   * `sys`'s load phases (sys.RADIO_BASELINE = RADIO_TIER; key 'manet_<tier>'),
#   * `mfg`'s BOM line and price (sys.RADIO_TIERS[sys.RADIO_BASELINE]),
#   * `relay`'s tier table, which shows every other tier as an overlay on THIS baseline.
# TO CHANGE THE TIER: edit RADIO_TIER here (one of RADIO_TIERS_SELECTABLE), then re-run the loop
# (`mass` section 7 prints the snapshots to paste into section 4; REBASELINE-6 lists them in order),
# `python3 build_all.py`, `test_26e.py`, `provable_claims.py --check` (re-pin the ledger) and
# `audit_crosscheck.py`. Tier A has no Starlink on the airframe, which this file's Starlink hotel
# and mass rows and `sys`'s phases do not model: it stays a `relay` overlay and is not selectable here.
# Tiers: A = Microhard pMDDL2450 class 1 W; B1 = Silvus SC4400E class at 1 W; B8 = SC4480 class at 8 W;
# Bp = SL5200 class (L-band, 2 W). Draws are the vendor datasheet's UPPER figure at the stated
# transmit power, booked continuous (sys.RADIO_TIERS carries the sources); Tier A's 8 W is ASSUMED (analogue radios, no DC figure printed).
RADIO_TIER = "B8"          # Silvus SC4480 class: 8 W RF, 43 W DC, 258 g, 2.4 GHz, Starlink Mini kept
RADIO_TIERS_SELECTABLE = ("B1", "B8", "Bp")
RADIO_DC_W_BY_TIER = {"A": 8.0, "B1": 24.0, "B8": 43.0, "Bp": 13.0}       # W at the 12 V rail (datasheet upper figure)
RADIO_KG_BY_TIER = {"A": 0.165, "B1": 0.258, "B8": 0.258, "Bp": 0.052}   # kg, datasheet mass of the unit
assert RADIO_TIER in RADIO_TIERS_SELECTABLE
RADIO_DC_W = RADIO_DC_W_BY_TIER[RADIO_TIER]
RADIO_KG = RADIO_KG_BY_TIER[RADIO_TIER]
RAIL_12V_ETA = 0.92        # 12 V converter efficiency — CITED fischer26e_sys RAILS_BASE['12V']
HOTEL_DCDC_EX_RADIO_W = 2.9108   # W of converter and duty-cycle loss on every OTHER hotel row — CITED
#                          fischer26e_sys: PHASE_LOADS['station'] total less the rows above and the radio's
#                          pack-side draw (rev 6; rev 4 carried this and the radio's own 1.5 W as one 4.16 W plug)

# The hotel load, by item, from the F.7E energy table. 90 W "base" is not
# itemised anywhere in the published material; it is decomposed here so that
# `sys` can build it up properly, and the decomposition is ASSUMED.
HOTEL_ITEMS = [
    ("Starlink Mini terminal, mean draw", 30.0, "Starlink Mini spec: 25-40 W"),
    ("Jetson Orin Nano Super compute (mesh manager + ORB-SLAM3), 15 W mode", 15.0, "NVIDIA Super-mode reference mode (rev 5; was Orin NX 15 W)"),
    ("flight controller, GNSS, air data, pitot heat idle", 5.0, "ASSUMED"),
    ("mast-gimbal RF suite, receive (v1 class figure; relay transmit below)", 30.0, "ASSUMED, F.7A"),
    ("dome mast, standby", 5.0, "ASSUMED"),
    ("servo quiescent + BMS + telemetry", 5.0, "ASSUMED"),
    ("MANET radio, tier %s, continuous incl. climb (rev 6; handover 3.1)" % RADIO_TIER, RADIO_DC_W,
     "CITED fischer26e_sys manet_%s 'on' at the 12 V rail (vendor datasheet upper figure)" % RADIO_TIER),
    ("identification beacon + courier receive bank (rev 4, handover 3.3)", 3.84,
     "CITED fischer26e_sys ID_BEACON_W + ID_RX_W at the 5 V rail"),
    ("cooled-MWIR cryocooler, steady state", 25.0, "F.7E table"),
    ("gimbal electronics", 5.0, "F.7E table"),
    ("gimbal stabilisation motors, mean", 10.0, "F.7E table"),
    ("DC/DC conversion losses and duty cycles (layer-3 correction)",
     HOTEL_DCDC_EX_RADIO_W + RADIO_DC_W * (1.0 / RAIL_12V_ETA - 1.0),
     "CITED fischer26e_sys station phase: the other rows' loss plus the radio's at the 12 V rail"),
]
HOTEL_W = sum(w for _, w, _s in HOTEL_ITEMS)          # 131 W
HOTEL_BASE_W = HOTEL_W - 40.0                         # the 90 W camera-less figure
HOTEL_CAMERA_W = 40.0                                  # what the cooled block adds
CRYO_COOLDOWN_W = 60.0    # W for the first minutes, before the dewar is at
#                           temperature — ASSUMED, typical 2-3x steady for a
#                           640x512 rotary cooler; sequenced BEFORE launch

# Launch and recovery rules
CAT_EXIT_V_FACTOR = 1.2   # release at 1.2 Vs — the catapult exit-speed rule
CAT_RAIL_L = 2.5          # m, the LE catapult rail on the build page (F.1); it
#                           sets the wing-loading RULE below and nothing else
CAT_STROKE = 3.00         # m, the stroke of the rail `ops` designed (3.00 m on a
#                           4.61 m rail) — CITED fischer26e_ops; every launch g
#                           in this file is on it
CAT_EXIT_V_L1 = 15.0      # m/s, the exit speed the build page sizes on (CITED)
CAT_G_MAX = 6.0           # g, allowable on the gimbal and pack — ASSUMED; the
#                           cooled-MWIR gimbal's own shock rating governs and is
#                           quote-only (R-PD-GIMBAL-G)
RECOVERY_SINK_V = 5.0     # m/s, descent under canopy — a parachute + airbag
#                           recovery on a gimbal-carrying belly; ASSUMED (Knacke
#                           ch. 6 lands airbag-protected vehicles at 5-6 m/s),
#                           `rec` sizes the bag against the gimbal's landing load

# ─────────────────────────────────────────── the payload, defined not asserted
# Masses and envelopes are what the encyclopedia's own class comparators give;
# no unit has been weighed. Every row is ASSUMED unless a spec is named.
# (name, mass kg, steady W, note)
GIMBAL_MASS = 3.9742       # kg, the night-NIIRS-6 turret (cooled MWIR through a
#                           175 mm-class lens + 4K EO) — CITED fischer26e_isr
#                           GIMBAL_MASS_N6, adopted by the operator 2026-09-28
#                           (R-ISR-6). v1 carried a 3.00 kg class figure.
GIMBAL_D = 0.262          # m, the N6 turret ball — CITED fischer26e_isr
GIMBAL_EXPOSED = 0.55     # fraction of the sphere below the belly line — ASSUMED,
#                           it needs a clear nadir and forward-oblique field
STARLINK_MASS = 1.10      # kg, Starlink Mini, manufacturer spec
STARLINK_MOUNT_MASS = 0.10    # kg, bracket and fairing — ASSUMED
STARLINK_DCDC_MASS = 0.06     # kg, 50.4 -> 48 V converter the 12S bus needs
#                               (v1 cross-audit A-40) — ASSUMED class figure
STARLINK_L, STARLINK_W, STARLINK_T = 0.2985, 0.259, 0.0385   # m, spec
STARLINK_T_MIN = -30.0    # C, Starlink Mini operating minimum, spec —
#                           it is OUT OF SPEC at the -40 C envelope (R-PD-SL-T)
MAST_GIMBAL_MASS = 0.60   # kg each, rotating pod with three masts — ASSUMED
MAST_GIMBAL_N = 2
MAST_GIMBAL_D = 0.070     # m, pod diameter — ASSUMED
MAST_L = 0.30             # m, mast length — ASSUMED
MAST_D = 0.012            # m
DOME_MAST_MASS = 0.30     # kg, dorsal dome — ASSUMED
DOME_D, DOME_H = 0.120, 0.080    # m — ASSUMED
JETSON_MASS = 0.25        # kg, Orin Nano Super module + carrier + heatsink — ASSUMED (same SODIMM module footprint as the NX it replaces, so the rev 4 figure stands)
FC_MASS = 0.20            # kg, autopilot, GNSS, air data, magnetometer, RC rx
PAYLOAD_SET_MASS = (GIMBAL_MASS + STARLINK_MASS + MAST_GIMBAL_N * MAST_GIMBAL_MASS
                    + DOME_MAST_MASS)                 # the spec-card set

# The salvage alternative the encyclopedia names: a Supercam EO gimbal in the
# same bay. Lighter, which is what makes it a CG case rather than a curiosity.
SUPERCAM_GIMBAL_MASS = 1.20   # kg — ASSUMED, bench-characterised on the salvage page

# ───────────────────────────────────────────────────────── 2. the cell and pack
# TWO cells are carried, and the roles they play were decided by the fixed
# point in section 7, not by preference:
#
#   FALLBACK — Molicel INR-21700-P45B. Datasheet figures. The one cell in the
#   class with a PUBLISHED -40 C discharge rating. At pack level it reproduces
#   the encyclopedia's own 190 / 161.5 Wh/kg exactly. And on it, the mission
#   as written — 4 h on station at 3,200 m AGL with the cooled camera — HAS NO
#   FIXED POINT at any mass: the pack fraction it needs exceeds what any
#   airframe carrying this payload leaves. Two hours closes near 40 kg;
#   three hours diverges. The fixed point is printed for every case.
#
#   BASELINE — a silicon-anode 21700 of the Amprius SiCore class. Manufacturer-
#   announced 370 Wh/kg cell; quote-only; NO published -40 C rating; not on
#   this programme's bench. It is the baseline for one reason: it is the only
#   cell class on which the stated mission exists. The pack it needs is 20.5 kg
#   — the encyclopedia's own 20.7 kg pack, which is therefore a Si-anode pack
#   whether the page says so or not. Every figure about it is ASSUMED until a
#   cell is measured, and R-PD-CELL is the qualification it requires.
#
# The -40 C rating is less decisive than it looks: the pack is held above +5 C
# by its own heater film in either case (R-PD-PACK-T), so what the cold
# envelope costs is heater ENERGY, which `env` computes, not a cell that
# cannot discharge.
CELLS = {
    "P45B": dict(name="Molicel INR-21700-P45B (FALLBACK, datasheet)", Ah=4.5,
                 V_nom=3.6, mass=0.070, I_cont=45.0, T_min_dis=-40.0,
                 R_dc=0.012, basis="datasheet"),
    "SiCore": dict(name="Si-anode 21700, 370 Wh/kg class (BASELINE, ASSUMED)",
                   Ah=6.4, V_nom=3.6, mass=0.062, I_cont=12.0, T_min_dis=-20.0,
                   R_dc=0.020, basis="manufacturer announcement — ASSUMED"),
}
for _c in CELLS.values():
    _c["Wh"] = _c["Ah"] * _c["V_nom"]
    _c["Wh_kg"] = _c["Wh"] / _c["mass"]
BASELINE_CELL = CELLS["SiCore"]
FALLBACK_CELL = CELLS["P45B"]
CELL_D, CELL_L = 0.0211, 0.0704      # m, the 21700 format, both cells
CELL_V_MAX, CELL_V_CUT = 4.2, 2.5    # V; the pack cuts at 3.0 (DOD_USABLE)
PACK_CELL_FRAC_TABLE = 0.82   # cell mass / pack mass the encyclopedia's own
#                           231 -> 190 Wh/kg implies — used ONLY to reproduce the
#                           table (R-PD-MASS), never to size
PACK_CELL_FRAC = 0.8689    # cell mass / pack mass of the module as BUILT: BMS,
#                           busbars, 0.30 mm nickel, holders, 5 mm foam, heater
#                           film, potting, enclosure — CITED fischer26e_install
#                           (pass 1, 12S20P; v1 0.884 at 24P)
PACK_S = 12               # series count: 43.2 V nominal, 50.4 V max — the
#                           12S bus the U11-class motor is rated for
V_BUS_NOM = PACK_S * BASELINE_CELL["V_nom"]
V_BUS_MAX = PACK_S * CELL_V_MAX


def pack_wh_kg_usable(cell):
    return cell["Wh_kg"] * PACK_CELL_FRAC * DOD_USABLE


PACK_WH_KG_USABLE = pack_wh_kg_usable(BASELINE_CELL)        # 278 usable, as built
FALLBACK_WH_KG_USABLE = pack_wh_kg_usable(FALLBACK_CELL)    # 174 as built
FALLBACK_WH_KG_USABLE_TABLE = (FALLBACK_CELL["Wh_kg"] * PACK_CELL_FRAC_TABLE
                               * DOD_USABLE)                  # 161.5 — the
#                                                             encyclopedia's figure
PACK_WH_KG = BASELINE_CELL["Wh_kg"] * PACK_CELL_FRAC          # gross
# Names kept for the fallback so its identity with the published table is
# asserted in selfcheck(), not just claimed in a comment.
CELL_WH_KG_P45B = FALLBACK_CELL["Wh_kg"]                     # 231
PACK_WH_KG_P45B = CELL_WH_KG_P45B * PACK_CELL_FRAC_TABLE     # 190


def pack_design(E_usable_Wh, cell=None):
    """Round a usable-energy requirement UP to whole parallel strings of the
    cell, and return the pack as built: cell count, mass, energy, volume, and
    the continuous current it can source."""
    cell = BASELINE_CELL if cell is None else cell
    E_nom = E_usable_Wh / DOD_USABLE
    n_cells_min = E_nom / cell["Wh"]
    P = math.ceil(n_cells_min / PACK_S)
    n = PACK_S * P
    E_nom_built = n * cell["Wh"]
    m_cells = n * cell["mass"]
    m_pack = m_cells / PACK_CELL_FRAC
    vol_cells = n * math.pi * (CELL_D / 2) ** 2 * CELL_L
    vol_pack = vol_cells / 0.62     # cylinders on a square pitch 0.785, x0.79
    #                                 for BMS, busbars and heater — ASSUMED
    return dict(S=PACK_S, P=P, n=n, E_nom=E_nom_built,
                E_usable=E_nom_built * DOD_USABLE, m_cells=m_cells,
                m_pack=m_pack, vol=vol_pack, I_cont=P * cell["I_cont"],
                R_pack=PACK_S * cell["R_dc"] / P, cell=cell,
                wh_kg_usable=pack_wh_kg_usable(cell))


# ───────────────────────────────────────────────────────────── 3. geometry
# Airfoil: SD7062, UIUC LSAT vol. 1. 14% thick, ~4% camber. At Re 3e5-5e5 —
# where this wing flies — cl_max ~1.50, cd_min ~0.011 at cl 0.6-0.9, cm_c/4
# ~ -0.10. The 26-M's NACA 4415 loses a quarter of its cl_max below Re 5e5
# (Abbott & von Doenhoff fig. 63 is at Re 3e6 and above), so a low-Re section
# was chosen and its data is at the right Reynolds number.
AIRFOIL = "SD7062"
CLMAX_2D = 1.50           # Re ~3e5-5e5, UIUC
CD_MIN_2D = 0.011         # UIUC, Re 3e5, cl 0.7 — used only as a cross-check
CM0_AIRFOIL = -0.10       # quarter-chord pitching moment
A0_2D = 5.9               # per rad, ~0.103/deg at low Re — UIUC lift curve
TC_WING = 0.14
XC_MAX_T = 0.28           # chordwise position of max thickness, SD7062
AR = 10.0                 # endurance-biased; the same AR the 26-M carries
TAPER = 0.55
SWEEP_C4 = 0.0
DIHEDRAL = 2.0            # deg — high wing supplies effective dihedral already
INCIDENCE = 6.0           # deg — set to the cruise alpha at the endurance CL
#                           (CL ~0.80 on a 4.78/rad wing from a -3.5 deg
#                           zero-lift line is ~6 deg), asserted in selfcheck()
#                           so the pod flies level with the gimbal at nadir
TWIST = -2.5              # deg washout — tips fly at the root's stall with an
#                           SD7062's gentle stall; 2.5 not 2.0 because the
#                           cruise CL is high (endurance flight)
CLMAX_3D_FACTOR = 0.90    # 3-D from 2-D, AR 10, taper 0.55, washout — ASSUMED,
#                           Raymer eq. 12.15 gives 0.90 for this planform
CLMAX_3D = CLMAX_2D * CLMAX_3D_FACTOR              # 1.35
CL_CRUISE_MAX = CLMAX_3D / CAT_EXIT_V_FACTOR ** 2 * (CAT_EXIT_V_FACTOR / 1.3) ** 2
# ... which reduces to CLMAX_3D / 1.3^2: the cruise CL the 1.3 Vs stall margin
# permits. Written so the two rules are visibly separate.
CRUISE_VS_MARGIN = 1.3
CL_CRUISE_MAX = CLMAX_3D / CRUISE_VS_MARGIN ** 2   # 0.799

# Wing loading is set by the CATAPULT, exactly as on the 26-M: the release is at
# 1.2 Vs, the rail's exit speed is bounded by its stroke and the g the gimbal
# tolerates, so W/S follows at CLMAX_3D. v1 and pass 1-2 took the build page's
# 2.5 m rail at 15 m/s (sea level). Re-baseline 2 pass 3 bounds it by the rail
# `ops` designed (CAT_STROKE) at its WORST corner: the hot-and-high field, where
# the density is lowest and the exit speed highest, with the peak rail g held to
# CAT_G_MAX through `ops`'s peak-to-mean ratio.
#   v_exit^2 = 2 a L  ->  a = v^2 / 2L
CAT_ACCEL_G = CAT_EXIT_V_L1 ** 2 / (2 * CAT_RAIL_L) / G0     # 4.59 g, the build page
V_STALL_SL_RULE = CAT_EXIT_V_L1 / CAT_EXIT_V_FACTOR          # 12.5 m/s, the build page
WS_RULE_L1 = 0.5 * RHO_SL * V_STALL_SL_RULE ** 2 * CLMAX_3D / G0   # kg/m^2, v1's rule
CAT_PEAK_TO_MEAN = 1.0878   # peak / mean rail g of `ops`'s pneumatic stroke at the
#                                   corner — CITED fischer26e_ops RUN_CORNER n_pk / n_mean
CAT_RAIL_ELEV_DEG = 10.0  # deg, rail elevation — CITED fischer26e_ops RAIL_ELEV_DEG
RHO_LAUNCH_CORNER = isa(FIELD_ELEV_MAX, DT_HOT)[0]
# ops's peak-to-mean is a ratio of LOAD FACTORS along the rail, n = a/g + sin(theta):
# the peak n is held to CAT_G_MAX, so the mean ACCELERATION is (CAT_G_MAX / ratio
# - sin theta) g. (Pass 3 omitted the sin term; the ledger found it, 6.10 g.)
CAT_A_MEAN_MAX_G = CAT_G_MAX / CAT_PEAK_TO_MEAN - math.sin(math.radians(CAT_RAIL_ELEV_DEG))
V_EXIT_CORNER_MAX = math.sqrt(2 * CAT_A_MEAN_MAX_G * G0 * CAT_STROKE)
WS_RULE = (0.5 * RHO_LAUNCH_CORNER * (V_EXIT_CORNER_MAX / CAT_EXIT_V_FACTOR) ** 2
           * CLMAX_3D / G0)                                  # kg/m^2, the launcher's bound
WS_ROUNDING_MARGIN = 0.98 # the sizing loop solves at 98% of the bound: the frozen
#                           statement is heavier than the fixed point by the pack's
#                           whole-string rounding (up to one string) and the wing is
#                           rounded to 0.05 m^2 — selfcheck asserts the FROZEN
#                           aircraft is at or under WS_RULE
WS_DESIGN = WS_RULE * WS_ROUNDING_MARGIN

# Tail: twin boom, high-mounted horizontal tail between two fins. Pusher.
# Volume coefficients from Raymer table 6.4 for a twin-boom pusher, then to be
# CORRECTED by layer 2 — the same loop the 26-M ran. A pusher with the pack
# forward of the wing and the motor behind it has a CG envelope that moves with
# what is fitted, not with what burns, so Vh is set a little generous.
VH, VV = 0.40, 0.040
TC_TAIL = 0.10
AR_HT, AR_VT = 4.5, 1.6
FRAC_AILERON_C, FRAC_ELEVATOR_C, FRAC_RUDDER_C = 0.25, 0.35, 0.35
FRAC_AILERON_B = 0.38     # of semi-span, outboard


# ───────────────────────────────────── 4. the parametric mass model (layer 1)
# Every row that is not the pack or the wing is a layer-1 layout ESTIMATE and
# says so in MASS_BASIS. The wing scales with area, the recovery system and the
# pack structure with the mass they carry. `lam`, `rec`, `install`, `sys` and
# `loft` replace these one by one; until they do, the basis label is the truth.
#
# THE LAYER-3 CLOSURE PACKAGE (re-baseline 2, 2026-09-28). v1 of this file
# carried a layer-1 estimate in every row below; the v1 layer-3 round built
# each one up and `mass` composed them (55.24 kg against v1's 44.22). The
# figures are adopted here as CITED snapshots of those modules' v1 outputs,
# because layer 1 may not import layer 3. Each re-run of the owning module
# re-derives its number on THIS aircraft, and a disagreement is its finding.
WING_KG_M2 = 3.4197        # kg/m^2 — ply-built wing: UD caps, +/-45 webs, PMI-
#                           cored skins at minimum gauge, ribs, ailerons, balance
#                           masses, paint — CITED fischer26e_mass NEXT_PD_SNAPSHOTS
#                           (lam, re-baseline 2 pass 1; v1 1.70 ASSUMED)
POD_MASS_REF = 5.1548      # kg, the pod at POD_L_REF: lam's 2+2/5 mm shell (the
#                           thinner one buckles between frames, R-LAM-16) and
#                           frames less the bulkhead install owns, plus loft's
#                           fillet — CITED fischer26e_mass NEXT_PD_SNAPSHOTS
POD_L_REF = 2.7536         # m, the pod length POD_MASS_REF was built on (loft)
POD_SHELL_KG_M = 1.4728    # kg per metre of pod length change — CITED mass (lam's
#                           laminate per metre of pod)
BOOM_TAIL_KG_M2 = 4.6907   # kg per m^2 of tail area, two [45w]1[0]9 wound booms
#                           included — CITED fischer26e_mass NEXT_PD_SNAPSHOTS (lam)
# R-PD-MOTOR (operator decision 2026-09-28). On the U11 class the 2.0 h aircraft
# closes at 61.3 kg and spends 52 min and 2.2 kWh climbing: the motor is torque-
# limited and the climb, not the station, is what the extra mass buys. The
# baseline therefore carries a motor that delivers MOTOR_POWER_FACTOR x the
# U11's WOT shaft power at every density, as a REQUIREMENT on the motor/prop
# pair, not a selected part. Pass 1 of the re-baseline held the factor fixed
# (1.25) and the aircraft diverged: the motor did not grow with the mass it
# lifts, so every kilogram lengthened the climb (mass NEXT PD ITERATION). The
# motor is therefore sized at a constant power loading — the one `prop` built
# and verified for pass 1 (1.25 x U11 at 58.20 kg: kq 1.315, 1.026 kg) —
# and its mass scales with its torque as `prop`'s motor did.
MOTOR_FACTOR_REF, MOTOR_FACTOR_REF_M = 1.25, 58.20   # CITED fischer26e_prop pass 1
MOTOR_MASS_U11 = 0.78     # kg, T-Motor U11 II class — manufacturer
MOTOR_KG_PER_FACTOR = 0.9852   # kg of motor per unit factor — CITED fischer26e_prop MOTOR_MASS
#                           (1.376 kg at the converged aircraft, factor 1.397; rev 6. Rev <= 5 carried
#                           1.5798 / 1.33 from prop's pass 1, which left prop 0.29 kg under this row)


def motor_power_factor(m):
    """R-PD-MOTOR: WOT shaft power as a multiple of the U11's, at constant power
    loading."""
    return MOTOR_FACTOR_REF * m / MOTOR_FACTOR_REF_M


def motor_mass(m):
    return MOTOR_KG_PER_FACTOR * motor_power_factor(m)
ESC_MASS = 0.20           # kg, 12S 80 A ESC — class figure
ESC_HEATSINK_MASS = 0.1668 # kg, fins + ram duct at the up-rated current — CITED mass
PROP_MASS = 0.1287        # kg, 28 x 22.4 in folding CF as built — CITED prop
MOTOR_GROUP_MASS_U11 = 1.4868  # kg, the motor group with a U11 in it — CITED
#                           fischer26e_mass NEXT_PD_SNAPSHOTS (install ITEMS)


def motor_group_mass(m):
    return MOTOR_GROUP_MASS_U11 + (motor_mass(m) - MOTOR_MASS_U11)


MOTOR_MOUNT_MASS = MOTOR_GROUP_MASS_U11 - (MOTOR_MASS_U11 + ESC_MASS + PROP_MASS
                                           + ESC_HEATSINK_MASS)   # bulkhead + standoffs
# Rev 4 (handover 2026-10-06, 3.3): the fleet identification set — SWEUKR IFF
# beacon (option C) and the airborne courier's receive bank, two boxes at
# opposite boom roots — booked in the avionics row.
ID_SET_MASS = 0.3219      # kg — CITED fischer26e_sys ID_SET_KG (rev 6: cable run follows the wing move X_LE_ROOT 1.270; was 0.3222)
AVIONICS_MASS = JETSON_MASS + FC_MASS + ID_SET_MASS + RADIO_KG   # rev 6: the MANET radio's own mass, once (the pod rows are the pods)
HARNESS_MASS_12S_SERVO = 3.2127  # kg — the loom by gauge with 8 V servo power run
#                           from the pod: CITED fischer26e_mass (sys loom, install
#                           bus, ops umbilical), re-baseline 2 pass 1
HARNESS_R_SYS_16_SAVING = 1.1097  # kg — servo power distributed at 24 V to a local
#                           regulator per servo (sys R-SYS-16) — CITED mass
HARNESS_MASS = HARNESS_MASS_12S_SERVO - HARNESS_R_SYS_16_SAVING   # R-SYS-16 ADOPTED
#                           here (pass 2): the 8 V runs to the tail cost 1.9 kg
SERVO_MASS = 0.9000        # kg, 5 servos of the 150 g class on the hinge moments
#                           of this wing, + linkages — CITED fischer26e_dyn
REC_FRAC = 0.1120         # recovery system as a fraction of MTOW — CITED
#                           fischer26e_mass (rec re-converged, pass 1)
CAT_SHOE_MASS = 0.25      # kg — ASSUMED
HEATER_MASS = 0.1718       # kg, pitot heat and gimbal hold heater, the avionics bay
#                           (foam box + film, rev 7); the pack film now sits in the
#                           pack module — CITED env/install (env.HEATER_ROW_KG)
STRUCT_PACK_FRAC = 0.0229 # pack mounting, frames and crash keel as a fraction
#                           of pack mass — CITED fischer26e_install (pass 1)


def pod_mass(L_pod):
    """Pod mass at a pod length: the reference build plus shell per metre."""
    return POD_MASS_REF + POD_SHELL_KG_M * (L_pod - POD_L_REF)


def _mass_rows(S, m_pack, mtow_for_frac):
    """Rows (name, mass) of the empty aircraft for a given wing area, pack mass
    and the MTOW that the fractional items scale with."""
    S_ht, S_vt = _tail_areas(S)
    return [
        ("wing structure incl. ailerons", WING_KG_M2 * S),
        ("fuselage pod", pod_mass(pod_length(S))),
        ("tail booms + empennage", BOOM_TAIL_KG_M2 * (S_ht + 2 * S_vt)),
        ("motor + ESC + propeller + mount", motor_group_mass(mtow_for_frac)),
        ("battery pack, as built", m_pack),
        ("pack mounting + crash retention", STRUCT_PACK_FRAC * m_pack),
        ("cooled-MWIR zoom gimbal", GIMBAL_MASS),
        ("Starlink Mini + mount", STARLINK_MASS + STARLINK_MOUNT_MASS + STARLINK_DCDC_MASS),
        ("mast gimbals (2)", MAST_GIMBAL_N * MAST_GIMBAL_MASS),
        ("dorsal dome mast", DOME_MAST_MASS),
        ("avionics (Jetson, FC, GNSS, air data, ID set, MANET radio)", AVIONICS_MASS),
        ("harness", HARNESS_MASS),
        ("servos + linkages", SERVO_MASS),
        ("recovery system (canopy, bag, airbag)", REC_FRAC * mtow_for_frac),
        ("catapult shoe", CAT_SHOE_MASS),
        ("heaters (pitot, pack film, gimbal)", HEATER_MASS),
    ]


def _tail_areas(S, b=None):
    b = math.sqrt(AR * S) if b is None else b
    c_root = 2 * S / (b * (1 + TAPER))
    mac = (2 / 3) * c_root * (1 + TAPER + TAPER ** 2) / (1 + TAPER)
    l_tail = _tail_arm(mac)
    S_ht = VH * S * mac / l_tail
    S_vt = 0.5 * VV * S * b / l_tail          # per fin, two fins
    return S_ht, S_vt


def _tail_arm(mac):
    """Tail arm scales with MAC: 3.0 MAC from wing c/4 to tail c/4 — the
    twin-boom layout this file draws (section 5)."""
    return 3.0 * mac


# ───────────────────────────────────────────── 5. drag build-up (parametric)
def cf_turbulent(Re, M=0.0):
    return 0.455 / (math.log10(Re) ** 2.58 * (1 + 0.144 * M ** 2) ** 0.65)


def cf_laminar(Re):
    return 1.328 / math.sqrt(Re)


def cf_mixed(Re, x_tr):
    """Flat-plate skin friction with transition at fraction x_tr of the length
    — a low-Re wing on a smooth composite skin is NOT fully turbulent."""
    return x_tr * cf_laminar(max(Re * x_tr, 1e3)) + (1 - x_tr) * cf_turbulent(Re)


def ff_wing(tc, xc, M=0.0, sweep=0.0):
    return ((1 + 0.6 / xc * tc + 100 * tc ** 4)
            * (1.34 * M ** 0.18 * math.cos(math.radians(sweep)) ** 0.28 if M > 0 else 1.0))


def ff_body(f):
    return 1 + 60 / f ** 3 + f / 400


def reynolds(rho, V, L, mu):
    return rho * V * L / mu


X_TR_WING = 0.40          # transition at 40% chord on the upper surface of a
#                           smooth SD7062 at Re 4e5 — ASSUMED from the UIUC
#                           drag polars (cd_min 0.011 is not a turbulent number)
X_TR_TAIL = 0.30
X_TR_BODY = 0.10
Q_INTERFERENCE = {"wing": 1.00, "pod": 1.00, "boom": 1.05, "ht": 1.04, "vt": 1.04}
# Raymer table 12.6: Q 1.00 at a FILLETED wing-body junction. The 26-M found
# this was an unbilled dependency; it is billed here from the start.
Q_WING_UNFILLETED = 1.10
CD_TURRET = 0.4117        # Cd on the exposed frontal area of the partly-buried
#                           sphere with its windows — CITED fischer26e_isr
#                           CD_TURRET_BARE (v1 0.35 ASSUMED, +18%)
CD_STARLINK = 0.12        # Cd on frontal area of the faired dorsal terminal —
#                           ASSUMED, a flat plate in a 6:1 fairing
CD_MAST_POD = 0.25        # Cd on the mast-gimbal pod frontal area — ASSUMED
CD_MAST = 1.0             # Cd on a cylinder mast, Re ~1e4 — Hoerner
CD_DOME = 0.25            # Cd on the dome frontal area — ASSUMED
D_POD_EQ = 0.2654         # m, equivalent round diameter of the pod max section,
#                           solved round the insulated pack module — CITED
#                           fischer26e_loft D_POD_EQ_LOFT (v1 0.245)
X_LE_ROOT = 1.270         # m, wing-root leading edge from the pod nose — SOLVED
#                           (re-baseline 2) as the most-forward wing station at
#                           which the pack, packed hard against the turret well,
#                           clears the aft static-margin gate plus
#                           SM_DESIGN_MARGIN on the most-aft fit. selfcheck()
#                           asserts both halves: the gate is met, and the wing is
#                           within 20 mm of the station that just meets it. v1
#                           carried 0.70 m and its composed aircraft sat at -6%
#                           static margin (A-2); the pack alone cannot close it.
#                           Rev 6: 1.270 m (rev 4: 1.285). The Tier B8 radio forward at the
#                           avionics tray let the pack sit 40 mm aft; the wing moved forward
#                           to bring it back, stopping 15 mm short of the turret well's end
#                           (the strict solution is 1.262 m with the pack at 0.550 m) so
#                           that `loft` can place the pack where layer 1 carries it (A-51).
POD_AFT_OF_TE = 0.5990     # m, pod behind the wing-root trailing edge: the dorsal
#                           recovery bay (17.6 L packed), the ESC and the motor
#                           bulkhead — CITED fischer26e_loft (pass 1; v1 0.439)


def pod_length(S, b=None):
    """Pod nose to motor bulkhead: the root chord plus what must sit aft of the
    trailing edge. v1 fixed it at 1.45 m, which left the recovery bay under the
    wing where no canopy could leave it (v1 cross-audit A-11/A-31)."""
    b = math.sqrt(AR * S) if b is None else b
    c_root = 2 * S / (b * (1 + TAPER))
    return X_LE_ROOT + c_root + POD_AFT_OF_TE
BOOM_D, BOOM_L_FRAC = 0.050, 1.0    # boom diameter; length = tail arm
BAY_L_FRAC = 0.55         # share of the pod length the pack bay may occupy once
#                           the gimbal/avionics nose and the recovery/ESC tail
#                           are allowed for — ASSUMED; `loft` draws it
X_HARNESS_FRAC = 0.50     # harness centroid as a fraction of the pod length


def drag_polar(V, rho, mu, S=None, b=None, gimbal=True, masts=True,
               starlink=True, q_wing=None):
    """Component drag build-up -> (CD0, k, e, parts). Parametric in wing area
    so the sizing loop can call it; every published figure calls it at the
    frozen S_REF."""
    S = S_REF if S is None else S
    b = math.sqrt(AR * S) if b is None else b
    c_root = 2 * S / (b * (1 + TAPER))
    mac = (2 / 3) * c_root * (1 + TAPER + TAPER ** 2) / (1 + TAPER)
    S_ht, S_vt = _tail_areas(S, b)
    l_tail = _tail_arm(mac)
    q_wing = Q_INTERFERENCE["wing"] if q_wing is None else q_wing
    swet_wing = 2 * S * (1 + 0.2 * TC_WING)
    swet_ht = 2 * S_ht * (1 + 0.2 * TC_TAIL)
    swet_vt = 2 * (2 * S_vt) * (1 + 0.2 * TC_TAIL)
    L_pod = pod_length(S, b)
    swet_pod = math.pi * D_POD_EQ * L_pod * 0.80       # 0.80 for the taper
    swet_boom = 2 * math.pi * BOOM_D * l_tail * BOOM_L_FRAC
    parts = {}
    for name, L_ref, swet, tc, q, xtr in (
            ("wing", mac, swet_wing, TC_WING, q_wing, X_TR_WING),
            ("pod", L_pod, swet_pod, None, Q_INTERFERENCE["pod"], X_TR_BODY),
            ("booms (2)", l_tail, swet_boom, None, Q_INTERFERENCE["boom"], X_TR_BODY),
            ("h-tail", math.sqrt(S_ht / AR_HT), swet_ht, TC_TAIL, Q_INTERFERENCE["ht"], X_TR_TAIL),
            ("fins (2)", math.sqrt(S_vt / AR_VT), swet_vt, TC_TAIL, Q_INTERFERENCE["vt"], X_TR_TAIL)):
        Re = reynolds(rho, V, L_ref, mu)
        cf = cf_mixed(Re, xtr)
        if tc is None:
            f = L_ref / (D_POD_EQ if name == "pod" else BOOM_D)
            ff = ff_body(f)
        else:
            ff = ff_wing(tc, XC_MAX_T if name == "wing" else 0.30)
        parts[name] = cf * ff * q * swet / S
    # excrescences: CdA items, each stated on its own frontal area
    if gimbal:
        A_turret = math.pi * (GIMBAL_D / 2) ** 2 * GIMBAL_EXPOSED
        parts["gimbal turret"] = CD_TURRET * A_turret / S
    if starlink:
        parts["Starlink fairing"] = CD_STARLINK * (STARLINK_W * STARLINK_T * 2.5) / S
    if masts:
        A_mast_pod = math.pi * (MAST_GIMBAL_D / 2) ** 2
        A_masts = 3 * MAST_L * MAST_D
        parts["mast gimbals (2)"] = MAST_GIMBAL_N * (CD_MAST_POD * A_mast_pod
                                                     + CD_MAST * A_masts) / S
        parts["dome mast"] = CD_DOME * (DOME_D * DOME_H) / S
    clean = sum(v for k, v in parts.items()
                if k in ("wing", "pod", "booms (2)", "h-tail", "fins (2)"))
    parts["motor cooling + pusher inflow"] = 0.02 * clean   # ASSUMED, electric
    parts["protuberances, seams, hatches"] = 0.06 * clean    # ASSUMED
    CD0 = sum(parts.values())
    e = 1.78 * (1 - 0.045 * AR ** 0.68) - 0.64                # Raymer 12.49
    k = 1 / (math.pi * AR * e)
    return CD0, k, e, parts


# ──────────────────────────────────────── 6. electric propulsion (parametric)
# T-Motor U-series class figures. KV, mass and the 12S rating are published;
# the loss constants are ASSUMED and marked; `prop` replaces the whole thing
# with a BEMT propeller and a measured-class motor model.
MOTOR_NAME = "T-Motor U11 II KV120 class"
MOTOR_KV = 120.0          # rpm/V, published
MOTOR_RM = 0.030          # ohm, phase-to-phase — ASSUMED, class figure
MOTOR_I0 = 1.5            # A, no-load at 43 V — ASSUMED, class figure
MOTOR_I_MAX = 60.0        # A continuous, published class figure at 12S
MOTOR_P_MAX_W = V_BUS_NOM * MOTOR_I_MAX          # 2,592 W electrical at nominal
ETA_ESC = 0.97            # ASSUMED, a 12S FOC ESC — now used for the CLIMB only
# Rev 3 (A-48): the cruise drive losses are prop's motor and ESC model at its
# cruise trim point, so layer 1 and `mass` fly one on-station chain.
ETA_M_CRUISE_CITED = 0.9268     # CITED fischer26e_prop ETA_MOTOR_CRUISE (rev 3)
ETA_ESC_CRUISE_CITED = 0.9801   # CITED fischer26e_prop ETA_ESC_CRUISE (rev 3)
ETA_PROP_CRUISE = 0.7878   # BEMT cruise efficiency of the 28x22.4 in folding
#                           two-blade, band 0.740-0.775 — CITED fischer26e_prop
#                           (pass 1; v1 0.78 ASSUMED)
ETA_PROP_CLIMB = 0.6893    # BEMT at the climb point — CITED fischer26e_prop (pass 1)
PROP_D_IN = 32.0          # in — CITED fischer26e_prop (pass 1; v1 24)
# Wide-open-throttle shaft power against density, from `prop`'s BEMT on the
# 26 in prop with the motor at its 60 A TORQUE limit (4.77 N m) and its back-
# EMF ceiling — CITED fischer26e_prop SHAFT_SURROGATE (v1 run). A 60 A rating is
# a torque limit, not a power at any rpm (v1 cross-audit A-19): at sea level the
# prop holds the motor to 1.79 kW, and it spins up in thin air, so the power
# available RISES to 5 km and only then lapses. v1's lapse model (a flat
# 2.04 kW) was 12% optimistic at the field and pessimistic at altitude.
# (density kg/m^3, shaft W), ascending density
SHAFT_WOT_TABLE = ((0.4127, 1374.1), (0.4663, 1561.1), (0.5252, 1750.6),
                   (0.5895, 1940.6), (0.6597, 2128.7), (0.7361, 2279.9),
                   (0.8191, 2169.2), (0.9091, 2065.5), (1.0065, 1968.2),
                   (1.1116, 1877.1), (1.2250, 1791.7))
PROP_D = PROP_D_IN * 0.0254
PROP_FOM_STATIC = 0.70    # figure of merit at J = 0 — ASSUMED, momentum-theory
#                           static thrust x FoM; `prop` computes it


def motor_efficiency(P_shaft, rpm):
    """Simple KV/Rm/I0 model. Returns (eta_motor, I_bus, V_bus_needed)."""
    if P_shaft <= 0:
        return 0.0, 0.0, 0.0
    omega = rpm * 2 * math.pi / 60
    T_shaft = P_shaft / omega
    kt = 60 / (2 * math.pi * MOTOR_KV)                 # Nm/A
    I = T_shaft / kt + MOTOR_I0
    V = omega / (MOTOR_KV * 2 * math.pi / 60) + I * MOTOR_RM
    P_el = V * I
    return P_shaft / P_el, I, V


def prop_rpm_at(V_air, P_shaft, D=PROP_D, J_target=0.70):
    """The rpm a fixed-pitch prop of diameter D turns at a given airspeed for a
    design advance ratio — a placeholder for the BEMT map `prop` builds."""
    n = V_air / (J_target * D) if V_air > 0 else 3000 / 60
    return max(n * 60, 1500.0)


def static_thrust(P_shaft, rho, D=PROP_D):
    """Momentum-theory static thrust x FoM: T = FoM * (2 rho A)^(1/3) P^(2/3)."""
    A = math.pi * (D / 2) ** 2
    return PROP_FOM_STATIC * (2 * rho * A) ** (1 / 3) * P_shaft ** (2 / 3)


def electric_power_for(P_shaft, V_air, eta_prop):
    """Electrical power at the pack terminals for a given SHAFT power. Cruise
    (any eta but the climb eta) flies prop's cited motor x ESC efficiency; the
    climb keeps the U11-class KV/Rm/I0 model and the flat ETA_ESC."""
    if eta_prop != ETA_PROP_CLIMB:
        return P_shaft / (ETA_M_CRUISE_CITED * ETA_ESC_CRUISE_CITED)
    rpm = prop_rpm_at(V_air, P_shaft)
    eta_m, _, _ = motor_efficiency(P_shaft, rpm)
    return P_shaft / (eta_m * ETA_ESC)


PROP_RPM_MATCH_SL = 3800.0   # rpm at which the prop absorbs the motor's full
#                              rating at sea level, static — ASSUMED, `prop`'s
#                              BEMT map replaces it
RPM_CAP_FRAC = 0.92          # of the no-load KV x V_bus speed, under load —
#                              ASSUMED; the back-EMF ceiling
RPM_CAP = RPM_CAP_FRAC * MOTOR_KV * V_BUS_NOM
SIGMA_FULL_POWER = (PROP_RPM_MATCH_SL / RPM_CAP) ** 3   # density ratio below
#                              which the fixed-pitch prop can no longer absorb
#                              full power at the rpm ceiling


SHAFT_EL_FRAC_L1 = 0.85  # v1's shaft/electrical guess used only to pick the rpm the
#                          motor-efficiency lookup is evaluated at — ASSUMED


def shaft_power_available_l1(V_air, rho):
    """Shaft power the powertrain can deliver at (V, rho). An electric motor
    does not lapse with density, but a fixed-pitch propeller's absorbed power
    at the rpm the motor can reach does: P_abs ~ rho n^3 D^5 at fixed J, so
    once the motor is at its back-EMF ceiling the available power falls as
    sigma. Below that ceiling the motor's continuous rating governs. `prop`
    replaces this with its map; the construction is stated so it can be
    audited, and it is what sets the service ceiling in section 9."""
    sigma = rho / RHO_SL
    lapse = min(1.0, sigma / SIGMA_FULL_POWER)
    P_el = MOTOR_P_MAX_W * lapse
    rpm = min(RPM_CAP, prop_rpm_at(V_air, P_el * SHAFT_EL_FRAC_L1))
    eta_m, _, _ = motor_efficiency(P_el * SHAFT_EL_FRAC_L1, rpm)
    return P_el * ETA_ESC * eta_m


def shaft_power_available(V_air, rho, m=None):
    """Shaft power available at (V, rho): linear in density through `prop`'s
    WOT table, held flat outside it. The climb speed is 1.3 Vs at that density,
    which is where the table was computed; V is accepted for the interface.
    shaft_power_available_l1() keeps v1's construction for comparison."""
    f = MOTOR_POWER_FACTOR if m is None else motor_power_factor(m)
    return f * shaft_power_available_u11(V_air, rho)


def shaft_power_available_u11(V_air, rho):
    """`prop`'s WOT table on the U11 class, interpolated in density."""
    tab = SHAFT_WOT_TABLE
    if rho <= tab[0][0]:
        return tab[0][1]
    if rho >= tab[-1][0]:
        return tab[-1][1]
    for (r0, p0), (r1, p1) in zip(tab, tab[1:]):
        if r0 <= rho <= r1:
            return p0 + (p1 - p0) * (rho - r0) / (r1 - r0)
    return tab[-1][1]


# ───────────────────────────────────── 7. the design fixed point (R-PD-MASS)
def power_required_level(m, V, rho, mu, S=None, hotel=None, eta_prop=None):
    """Electrical power at the pack to hold level flight at (m, V, rho)."""
    S = S_REF if S is None else S
    hotel = HOTEL_W if hotel is None else hotel
    eta_prop = ETA_PROP_CRUISE if eta_prop is None else eta_prop
    CD0, k, e, _ = drag_polar(V, rho, mu, S=S)
    q = 0.5 * rho * V * V
    CL = m * G0 / (q * S)
    CD = CD0 + k * CL * CL
    D = q * S * CD
    P_shaft = D * V / eta_prop
    return electric_power_for(P_shaft, V, eta_prop) + hotel, CL, CD, D


def cruise_point(m, rho, mu, S=None, hotel=None):
    """Best-endurance speed at (m, rho): minimum electrical power over V,
    bounded below by 1.3 Vs at that density. Returns (V, P_el, CL, L/D)."""
    S = S_REF if S is None else S
    hotel = HOTEL_W if hotel is None else hotel
    V_s = math.sqrt(2 * m * G0 / (rho * S * CLMAX_3D))
    V_lo = CRUISE_VS_MARGIN * V_s
    best = None
    V = V_lo
    while V < 3.0 * V_s:
        P, CL, CD, D = power_required_level(m, V, rho, mu, S=S, hotel=hotel)
        if best is None or P < best[1]:
            best = (V, P, CL, CL / CD)
        V += 0.05
    return best


CLIMB_ROC_TARGET = 3.0    # m/s, the climb the mission plans on — ASSUMED; the
#                           actual is computed and the smaller of the two is
#                           integrated
CLIMB_STEP_M = 100.0
# REVISION 6: the glide-down is DERIVED from the polar, not assumed. Rev 4's 4 m/s was ASSUMED and the
# SITL sortie found it unreachable: the clean aircraft (no drag device, prop folded at zero throttle)
# sinks 1.34 m/s at cruise speed and 1.92 m/s at V_Cmax at station altitude. The descent now flies at
# V_Cmax (the fastest speed the structure is cleared to in rough air, `sd`'s 1.3 V_C), at constant EAS,
# gliding on the drag polar at each height's density, with the hotel load drawn throughout. Energy is
# the hotel x the time; nothing is drawn by the motor (rail-off throttle).
DESCENT_V_FACTOR = 1.30   # descent speed / cruise EAS = V_Cmax / V_C — CITED fischer26e_sd V_CMAX_FACTOR (ASSUMED there)
DESCENT_STEP_M = 100.0    # m, height step of the glide integration


def descent_glide(m, S, h_field, h_agl, dT=0.0, v_cruise_tas=None, rho_top=None, hotel=None, v_eas=None):
    """Glide from h_field + h_agl down to h_field at constant EAS = DESCENT_V_FACTOR x the cruise EAS,
    no thrust, on drag_polar() at every height's density and viscosity: the sink rate is
    V_TAS x CD / CL (lift = weight, small-angle). The cruise speed is the best-endurance point at the
    station (passed in, or found with cruise_point at `hotel`); `v_eas` overrides the descent speed. Returns dict(t_s, rate_mean m/s,
    rate_top, rate_bottom, V_eas m/s, ld at the descent CL, CL)."""
    S = S_REF if S is None else S
    if v_cruise_tas is None:
        rho_t, _, mu_t = isa(h_field + h_agl, dT)
        v_cruise_tas = cruise_point(m, rho_t, mu_t, S=S, hotel=hotel)[0]
        rho_top = rho_t
    elif rho_top is None:
        rho_top = isa(h_field + h_agl, dT)[0]
    if v_eas is None:
        v_eas = DESCENT_V_FACTOR * v_cruise_tas * math.sqrt(rho_top / RHO_SL)
    t, rates = 0.0, []
    n = max(1, int(math.ceil(h_agl / DESCENT_STEP_M - 1e-9)))
    dz = h_agl / n
    CL = LD = None
    for i in range(n):
        h = h_field + h_agl - (i + 0.5) * dz
        rho, _, mu = isa(h, dT)
        V = v_eas * math.sqrt(RHO_SL / rho)
        CD0, k, _e, _p = drag_polar(V, rho, mu, S=S)
        CL = 2 * m * G0 / (rho * V * V * S)
        CD = CD0 + k * CL * CL
        LD = CL / CD
        rate = V * CD / CL
        rates.append(rate)
        t += dz / rate
    V_top = v_eas * math.sqrt(RHO_SL / isa(h_field + h_agl - 0.5 * dz, dT)[0])
    return dict(t_s=t, rate_mean=h_agl / t, rate_top=rates[0], rate_bottom=rates[-1], V_eas=v_eas, ld=LD, CL=CL,
                V_tas_top=V_top, gamma_top=math.asin(rates[0] / V_top))


def climb_energy(m, h0, h1, S=None, hotel=None):
    """Integrate the climb from h0 to h1 in CLIMB_STEP_M steps at the best-
    endurance CL: energy = (level power + m g RoC/eta) dt, with RoC the smaller
    of the target and what the motor can give. Returns (Wh, s, RoC_top)."""
    S = S_REF if S is None else S
    hotel = HOTEL_W if hotel is None else hotel
    E, t, h = 0.0, 0.0, h0
    roc_top = None
    while h < h1 - 1e-9:
        rho, _, mu = isa(h)
        V_s = math.sqrt(2 * m * G0 / (rho * S * CLMAX_3D))
        V = CRUISE_VS_MARGIN * V_s
        P_lvl, CL, CD, D = power_required_level(m, V, rho, mu, S=S, hotel=0.0,
                                                eta_prop=ETA_PROP_CLIMB)
        P_sh_avail = shaft_power_available(V, rho, m)
        P_sh_lvl = D * V / ETA_PROP_CLIMB
        excess = (P_sh_avail - P_sh_lvl) * ETA_PROP_CLIMB
        roc_avail = excess / (m * G0)
        roc = min(CLIMB_ROC_TARGET, roc_avail)
        if roc <= 0.05:
            return float("inf"), float("inf"), roc
        P_climb_shaft = P_sh_lvl + m * G0 * roc / ETA_PROP_CLIMB
        P_el = electric_power_for(P_climb_shaft, V, ETA_PROP_CLIMB) + hotel
        dt = CLIMB_STEP_M / roc
        E += P_el * dt / 3600
        t += dt
        h += CLIMB_STEP_M
        roc_top = roc
    return E, t, roc_top


def mission_energy(m, S, h_field=FIELD_ELEV_DESIGN, t_station=None,
                   hotel=None):
    """Usable energy the mission needs at (m, S): climb + station + reserve.
    Descent is a glide at V_Cmax (descent_glide: rev 6, from the polar) and is charged only its hotel load."""
    t_station = T_ONSTATION_REQ if t_station is None else t_station
    hotel = HOTEL_W if hotel is None else hotel
    rho, _, mu = isa(h_field + H_AGL_DESIGN)
    E_climb, t_climb, _ = climb_energy(m, h_field, h_field + H_AGL_DESIGN, S=S,
                                       hotel=hotel)
    V, P, CL, LD = cruise_point(m, rho, mu, S=S, hotel=hotel)
    E_station = P * t_station
    dsc = descent_glide(m, S, h_field, H_AGL_DESIGN, 0.0, v_cruise_tas=V, rho_top=rho)
    t_desc = dsc["t_s"] / 3600
    E_desc = hotel * t_desc
    E_use = E_climb + E_station + E_desc
    return dict(E_climb=E_climb, t_climb=t_climb, E_station=E_station,
                E_desc=E_desc, t_desc=dsc["t_s"], V_desc=dsc["V_eas"], rate_desc=dsc["rate_mean"],
                E_use=E_use, E_req=E_use * (1 + RESERVE_FRAC),
                V=V, P=P, CL=CL, LD=LD)


M_SIZE_CAP = 400.0    # kg, above this the loop reports no fixed point — a search bound, not a design value
M_SIZE_STEP = 2.0     # kg, bracket step of the fallback root search


def size_design(wh_kg_usable=None, ws=None, n_iter=200, relax=0.5,
                cell=None, t_station=None, hotel=None):
    """Solve the mass fixed point: m = empty(S, m_pack) with S = m / (W/S) and
    the pack sized for the mission at m. Returns the converged state or None
    if it diverges (the pack fraction the mission needs exceeds what the
    airframe leaves)."""
    cell = BASELINE_CELL if cell is None else cell
    t_station = T_ONSTATION_DESIGN if t_station is None else t_station
    wh_kg_usable = pack_wh_kg_usable(cell) if wh_kg_usable is None else wh_kg_usable
    ws = WS_DESIGN if ws is None else ws
    def mapped(m):
        """The mass the rows sum to at trial mass m (None: no finite mission)."""
        S = m / ws
        me = mission_energy(m, S, t_station=t_station, hotel=hotel)
        if not math.isfinite(me["E_req"]):
            return None
        return sum(v for _, v in _mass_rows(S, me["E_req"] / wh_kg_usable, m))

    m = 30.0
    for _ in range(n_iter):
        m_new = mapped(m)
        if m_new is None or m_new > M_SIZE_CAP:
            return None
        if abs(m_new - m) < 1e-7:
            m = m_new
            break
        m = (1 - relax) * m + relax * m_new
    else:
        # n_iter used up without closing. v1 returned the last iterate as if it
        # were a fixed point (found by `mass` and the claims ledger); rev 2
        # returned None, which reported "no fixed point" for slow maps that do
        # close (found by the claims ledger in rev 3: the F.7E 4 h case closes
        # near 152 kg). The relaxed iterate rises monotonically from below the
        # first root of g(m) = map(m) - m, so bracket g upward from it and bisect.
        lo, hi = m, None
        while lo < M_SIZE_CAP:
            x = min(lo + M_SIZE_STEP, M_SIZE_CAP)
            g = mapped(x)
            if g is None:
                return None
            if g - x <= 0:
                hi = x
                break
            lo = x
        if hi is None:
            return None
        while hi - lo > 1e-7:
            mid = 0.5 * (lo + hi)
            g = mapped(mid)
            if g is None:
                return None
            if g - mid > 0:
                lo = mid
            else:
                hi = mid
        m = hi
    S = m / ws
    me = mission_energy(m, S, t_station=t_station, hotel=hotel)
    m_pack = me["E_req"] / wh_kg_usable
    pk = pack_design(me["E_req"], cell)
    return dict(m=m, S=S, m_pack=m_pack, pack=pk, mission=me,
                pack_frac=m_pack / m, rows=_mass_rows(S, m_pack, m))


# The BASELINE closure, solved at import so the frozen geometry below is a
# function of it and not a number typed beside it.
_SIZED = size_design()
assert _SIZED is not None, "the baseline mission does not close on the baseline cell"
_SIZED_FB = size_design(cell=FALLBACK_CELL)          # expected: None (diverges)
FB_T_SHORT, FB_T_MID = 1.0, 1.25    # h, the P45B trade points printed in section 7:
#                           on the cited cell (P45B closes only at a very large mass)
_SIZED_FB_T1 = size_design(cell=FALLBACK_CELL, t_station=FB_T_SHORT)
_SIZED_FB_T2 = size_design(cell=FALLBACK_CELL, t_station=FB_T_MID)
_SIZED_F7E = size_design(t_station=T_ONSTATION_F7E)   # the F.7E's 4 h, baseline cell

# ─────────────────────────────────────────────────── 8. the FROZEN aircraft
# Wing area rounded UP to the next 0.05 m^2 of layout; the pack rounded UP to
# whole parallel strings. Both roundings add margin, and both are visible.
S_REF = math.ceil(_SIZED["S"] / 0.05) * 0.05
B_SPAN = math.sqrt(AR * S_REF)
C_ROOT = 2 * S_REF / (B_SPAN * (1 + TAPER))
C_TIP = C_ROOT * TAPER
MAC = (2 / 3) * C_ROOT * (1 + TAPER + TAPER ** 2) / (1 + TAPER)
Y_MAC = (B_SPAN / 6) * (1 + 2 * TAPER) / (1 + TAPER)
L_TAIL = _tail_arm(MAC)
S_HT, S_VT = _tail_areas(S_REF)       # S_VT is PER FIN
VH_EFF = S_HT * L_TAIL / (S_REF * MAC)
VV_EFF = 2 * S_VT * L_TAIL / (S_REF * B_SPAN)
B_HT = math.sqrt(AR_HT * S_HT)
C_HT = S_HT / B_HT
B_VT = math.sqrt(AR_VT * S_VT)
C_VT = S_VT / B_VT
BOOM_SPACING = B_HT       # the fins sit at the tail tips, the booms under them
MOTOR_POWER_FACTOR = math.ceil(motor_power_factor(_SIZED["m"]) / 0.01) * 0.01   # frozen
MOTOR_MASS = MOTOR_KG_PER_FACTOR * MOTOR_POWER_FACTOR
MOTOR_GROUP_MASS_L3 = MOTOR_GROUP_MASS_U11 + (MOTOR_MASS - MOTOR_MASS_U11)
L_POD = pod_length(S_REF)     # m, nose to motor bulkhead (v1 1.45; loft 1.88)
POD_MASS = pod_mass(L_POD)     # kg, the pod row at the frozen length
PACK = pack_design(_SIZED["mission"]["E_req"])
PACK_MASS = PACK["m_pack"]
E_USABLE_WH = PACK["E_usable"]
E_NOMINAL_WH = PACK["E_nom"]


def _fallback_pack():
    """The P45B pack that fits the SAME mass as the baseline pack: the drop-in
    the fallback cell gives, and the endurance that goes with it."""
    n = int(PACK_MASS * PACK_CELL_FRAC / FALLBACK_CELL["mass"])
    P = n // PACK_S
    n = P * PACK_S
    E_nom = n * FALLBACK_CELL["Wh"]
    return dict(S=PACK_S, P=P, n=n, E_nom=E_nom, E_usable=E_nom * DOD_USABLE,
                m_pack=n * FALLBACK_CELL["mass"] / PACK_CELL_FRAC)


PACK_FALLBACK = _fallback_pack()

# ───────────────────────────────────────── 9. layout, arms, weight and balance
# Datum: pod nose tip, x positive aft, z positive up from the pod centreline.
# The pod holds, nose to tail: the gimbal turret (belly, forward), the avionics
# tray above it, the pack (the heaviest item, on the CG), the wing carry-through,
# the recovery bay (dorsal, aft of the wing), the ESC and the motor bulkhead.
X_GIMBAL = 0.22           # m, turret centre — forward-oblique field clear of
#                           the pack bay
X_AVIONICS = 0.890        # m, the avionics tray aft of the pack, where `loft` packs it
#                           — CITED fischer26e_loft (rev 1-2: 0.30, inside the N6
#                           ball's footprint; rev-2 cross-audit A-51)
X_STARLINK = 0.39         # dorsal, ahead of the wing so the wing does not
#                           shadow its sky view aft — CITED fischer26e_loft
#                           (v1 0.55 put it under the rotated wing-root LE)
X_NOSE_KIT_AFT = X_GIMBAL + 0.5 * GIMBAL_D + 0.02   # aft face of the turret well
X_PACK_MIN = 0.550        # m, the most-forward pack CENTROID the drawn pod holds:
#                           the built module behind the N6 well and the avionics
#                           tray — CITED fischer26e_loft X_PACK_FEAS_MIN
# X_PACK_C — the pack centroid — is SOLVED after the weight statement below:
# it is the one station this file moves, and it is set to clear the aft
# static-margin gate by SM_DESIGN_MARGIN on the most-aft fit (v1 A-2).
X_MAC_LE = X_LE_ROOT + Y_MAC * math.tan(math.radians(SWEEP_C4))
X_QC_MAC = X_MAC_LE + 0.25 * MAC
REC_BAY_X_AFT_TE = 0.2367  # m, recovery-bay centroid behind the root TE — CITED
#                           fischer26e_loft's packed bay (rev 2: 0.12 ASSUMED, A-51)
#                           from loft's layout (bay 0.24 m long from the TE)
X_REC = X_LE_ROOT + C_ROOT + REC_BAY_X_AFT_TE    # dorsal bay, aft of the root TE,
#                           where a canopy can leave (v1 A-31: it sat under the wing)
# The recovery ROW is not all in the bay (rev 3, A-51): the canopy, lines and
# pilot chute are; the landing airbag sits on the belly near the CG and the
# crush block under the turret. Split and stations CITED fischer26e_loft
# (REC_SPLIT from rec's item list; LAYOUT 'bag'). Before this, the row centroid
# was 220 mm forward of X_REC in loft's packed pod and loft moved the pack 95 mm
# aft to hold this file's CG.
REC_SPLIT = (0.8619, 0.1268, 0.0113)   # canopy system / airbag / nose crush block — CITED loft
X_REC_BAG, Z_REC_BAG = 0.845, -0.056   # m, the packed airbag — CITED loft LAYOUT['bag']
X_REC_ROW = REC_SPLIT[0] * X_REC + REC_SPLIT[1] * X_REC_BAG + REC_SPLIT[2] * X_GIMBAL
X_ESC = L_POD - 0.12
X_MOTOR = L_POD + 0.03    # pusher, behind the bulkhead
X_TAIL_QC = X_QC_MAC + L_TAIL
DOME_FWD_OF_ROOT_TE = 0.0786   # m — CITED fischer26e_loft (A-51, rev 6): the dome centre sits this far ahead of the
#                           root trailing edge, on the wing centre-section's upper surface (r + 15 mm hatch clearance
#                           + the root's incidence rotation). Rev 4 put it 0.303 m behind the recovery-bay centroid,
#                           where the pod is 7 mm too short to take it clear of the hatch: loft moved it, pd now follows
X_DOME = X_LE_ROOT + C_ROOT - DOME_FWD_OF_ROOT_TE   # dorsal, on the centre-section, ahead of the hatch
X_MAST_GIMBAL = X_MAC_LE + 0.40 * MAC    # under the wing at 45% semi-span
Y_MAST_GIMBAL = 0.45 * B_SPAN / 2
X_HINGE_AIL = X_MAC_LE + (1.0 - FRAC_AILERON_C) * MAC
X_HINGE_ELEV = X_TAIL_QC + (0.75 - FRAC_ELEVATOR_C) * C_HT
X_HINGE_RUDD = X_TAIL_QC + (0.75 - FRAC_RUDDER_C) * C_VT
X_SERVO_WING = X_MAC_LE + 0.60 * MAC
X_BALLAST = 0.05          # the nose, if ballast is ever needed
Z_GIMBAL = -0.12
Z_PACK = -0.02
Z_WING = 0.13             # high wing on the pod crown
Z_STARLINK = 0.14
Z_TAIL = 0.20             # tail on the boom tops
TAIL_ROW_ARM_FRAC = 0.934 # centroid of booms + surfaces as a fraction of L_TAIL
#                           aft of the wing c/4 — CITED fischer26e_dyn's
#                           distributed boom and tail (v1 lumped it at 0.70:
#                           0.39 m too far forward, A-3)
SERVO_ROW_ARM_FRAC = 0.6212   # servo row centroid, as a fraction of the way from the wing servo station
#                           to the tail c/4 — CITED fischer26e_dyn's servos at their surfaces (rev 6; v1-rev 5
#                           lumped the row halfway, 0.5, which put 0.44% MAC of CG error in the composed statement)
SM_DESIGN_MARGIN = 0.02   # of MAC, held above the aft gate when the pack station
#                           is solved: growth allowance for layer 3 — ASSUMED


def mass_items(m_pack=None, gimbal=GIMBAL_MASS, masts=True, starlink=True,
               x_pack=None):
    """The weight statement as (name, kg, x m, z m, basis). Parametric in the
    payload fit, because on an electric aircraft the CG moves with what is
    BOLTED ON, not with what burns."""
    m_pack = PACK_MASS if m_pack is None else m_pack
    x_pack = X_PACK_C if x_pack is None else x_pack
    mtow_guess = _SIZED["m"]
    rows = []
    rows.append(("wing structure incl. ailerons", WING_KG_M2 * S_REF,
                 X_MAC_LE + 0.42 * MAC, Z_WING, "CITED lam, ply-built areal density"))
    rows.append(("fuselage pod", POD_MASS, 0.50 * L_POD, 0.0,
                 "CITED lam + loft, scaled to pod length"))
    rows.append(("tail booms + empennage",
                 BOOM_TAIL_KG_M2 * (S_HT + 2 * S_VT),
                 X_QC_MAC + TAIL_ROW_ARM_FRAC * L_TAIL, 0.5 * Z_TAIL,
                 "CITED lam, ply-built areal density"))
    rows.append(("motor + ESC + propeller + mount", MOTOR_GROUP_MASS_L3,
                 X_MOTOR - 0.02, 0.02, "CITED install ITEMS + prop"))
    rows.append(("battery pack, as built", m_pack, x_pack, Z_PACK,
                 "computed, cell-by-cell (cell ASSUMED)"))
    rows.append(("pack mounting + crash retention", STRUCT_PACK_FRAC * m_pack,
                 x_pack, Z_PACK - 0.03, "CITED install"))
    rows.append(("gimbal (cooled-MWIR zoom, or salvage fit)", gimbal, X_GIMBAL,
                 Z_GIMBAL, "CITED isr N6 build-up"))
    if starlink:
        rows.append(("Starlink Mini + mount", STARLINK_MASS + STARLINK_MOUNT_MASS
                     + STARLINK_DCDC_MASS, X_STARLINK, Z_STARLINK,
                     "manufacturer spec + ASSUMED mount, DC/DC"))
    if masts:
        rows.append(("mast gimbals (2)", MAST_GIMBAL_N * MAST_GIMBAL_MASS,
                     X_MAST_GIMBAL, Z_WING - 0.12, "ASSUMED, F.7A"))
        rows.append(("dorsal dome mast", DOME_MAST_MASS, X_DOME, 0.16, "ASSUMED"))
    rows.append(("avionics (Jetson, FC, GNSS, air data, ID set, MANET radio)", AVIONICS_MASS,
                 X_AVIONICS, 0.06, "layer-1 estimate"))
    rows.append(("harness", HARNESS_MASS, X_HARNESS_FRAC * L_POD, 0.0, "CITED sys + ops"))
    rows.append(("servos + linkages", SERVO_MASS, X_SERVO_WING + SERVO_ROW_ARM_FRAC * (X_TAIL_QC - X_SERVO_WING),
                 0.10, "CITED dyn"))
    rows.append(("recovery system (canopy, bag, airbag)", REC_FRAC * mtow_guess,
                 X_REC_ROW, REC_SPLIT[0] * 0.10 + REC_SPLIT[1] * Z_REC_BAG,
                 "CITED rec fraction; stations loft (A-51)"))
    rows.append(("catapult shoe", CAT_SHOE_MASS, X_QC_MAC - 0.05, -0.12,
                 "layer-1 estimate"))
    rows.append(("heaters (pitot, gimbal hold)", HEATER_MASS, x_pack,
                 0.0, "CITED env/install"))
    return rows


# X_PACK_C is solved here, before the frozen statement is taken: the most-aft
# pack station that clears the aft gate plus the design margin on the most-aft
# fit, rounded FORWARD to 5 mm. pack_station_to_close() reads mass_items() with
# an explicit x_pack, so nothing below depends on X_PACK_C before it exists.
X_PACK_C = None
MASS_BASELINE_L1 = 29.0   # kg, the encyclopedia's table (CITED)
E_BASELINE_L1 = 3340.0    # Wh usable, the same table (CITED)
V_CRUISE_L1 = 16.4        # m/s, the same table (CITED)
NONPACK_L1 = MASS_BASELINE_L1 - E_BASELINE_L1 / FALLBACK_WH_KG_USABLE_TABLE   # 8.3 kg, the table's own P45B


def statement(rows=None):
    rows = MASS_ITEMS if rows is None else rows
    m = sum(r[1] for r in rows)
    x = sum(r[1] * r[2] for r in rows) / m
    z = sum(r[1] * r[3] for r in rows) / m
    return m, x, z


def cg_frac(x):
    return (x - X_MAC_LE) / MAC


# ─────────────────────────────────────────────── 10. stability (handbook)
OSWALD_HT = 0.90
ETA_TAIL = 0.90           # dynamic-pressure ratio at a high tail behind a
#                           pusher: OUT of the prop wash, so 0.90 not 1.0+
X_AC_WING = 0.25
SM_GATE = 0.05            # aft static-margin gate, fraction of MAC — layer 2
SM_GATE_HI = 0.30         # forward limit: stiffer than this and the elevator
#                           cannot flare it


def wing_lift_slope():
    return A0_2D * AR / (AR + 2 * (AR + 4) / (AR + 2))    # Helmbold-ish


def tail_lift_slope():
    return A0_2D * AR_HT / (AR_HT + 2 * (AR_HT + 4) / (AR_HT + 2))


def deps_da_handbook():
    return 2 * wing_lift_slope() / (math.pi * AR)


def neutral_point(deps_da=None):
    """x_np as a fraction of MAC, stick-fixed, handbook. The pod's own
    destabilising term is Multhopp-style: (k2-k1) w^2 L / (36.5 S c a_w)."""
    deps = deps_da_handbook() if deps_da is None else deps_da
    a_w, a_t = wing_lift_slope(), tail_lift_slope()
    k2k1 = 0.90
    dcm_da_fuse = k2k1 * D_POD_EQ ** 2 * L_POD / (36.5 * S_REF * MAC) * 57.3 / a_w
    # ... in per-rad units divided by a_w gives a shift in x_ac (fraction MAC)
    x_np = (X_AC_WING - dcm_da_fuse
            + ETA_TAIL * VH_EFF * (a_t / a_w) * (1 - deps))
    return x_np, a_w, a_t, deps, dcm_da_fuse


def cg_cases():
    """The CG envelope of an electric aircraft: what is fitted. Six cases."""
    cases = [
        ("full set: cooled gimbal, Starlink, masts, dome", dict()),
        ("salvage EO gimbal, Starlink, masts, dome", dict(gimbal=SUPERCAM_GIMBAL_MASS)),
        ("full set, masts removed (workshop swap)", dict(masts=False)),
        ("salvage gimbal, masts removed", dict(gimbal=SUPERCAM_GIMBAL_MASS, masts=False)),
        ("full set, no Starlink (LOS-only sortie)", dict(starlink=False)),
        ("salvage gimbal, no Starlink, masts removed",
         dict(gimbal=SUPERCAM_GIMBAL_MASS, starlink=False, masts=False)),
    ]
    out = []
    for name, kw in cases:
        m, x, z = statement(mass_items(**kw))
        out.append((name, m, x, cg_frac(x), z))
    return out


def cg_envelope():
    cs = cg_cases()
    return min(c[3] for c in cs), max(c[3] for c in cs), cs


def static_margin_aft(deps_da=None):
    return neutral_point(deps_da)[0] - cg_envelope()[1]


def static_margin_fwd(deps_da=None):
    return neutral_point(deps_da)[0] - cg_envelope()[0]


def pack_station_to_close(sm=SM_GATE, hi=0.25, n=200):
    """The most-aft pack station that still clears the aft gate on the most
    aft fit — bisection on x_pack, the one station this file moves."""
    x_np = neutral_point()[0]
    lo_x, hi_x = 0.20, 1.60
    for _ in range(n):
        mid = 0.5 * (lo_x + hi_x)
        worst = max(cg_frac(statement(mass_items(x_pack=mid, **kw))[1])
                    for kw in (dict(), dict(gimbal=SUPERCAM_GIMBAL_MASS),
                               dict(masts=False),
                               dict(gimbal=SUPERCAM_GIMBAL_MASS, masts=False),
                               dict(starlink=False),
                               dict(gimbal=SUPERCAM_GIMBAL_MASS, starlink=False,
                                    masts=False)))
        if x_np - worst >= sm:
            lo_x = mid
        else:
            hi_x = mid
    return lo_x


X_PACK_CLOSE = pack_station_to_close()                       # the gate itself
X_PACK_C = math.floor(pack_station_to_close(sm=SM_GATE + SM_DESIGN_MARGIN)
                      / 0.005) * 0.005                      # adopted, 5 mm grid
MASS_ITEMS = mass_items()
MTOW = sum(r[1] for r in MASS_ITEMS)
M_EMPTY_NO_PACK = MTOW - PACK_MASS


# ─────────────────────────────────────────────────── 11. performance
def stall_speed(m, rho, cl=None):
    cl = CLMAX_3D if cl is None else cl
    return math.sqrt(2 * m * G0 / (rho * S_REF * cl))


CRUISE_DESIGN = cruise_point(MTOW, RHO_CR, MU_CR)
V_CRUISE_DESIGN = CRUISE_DESIGN[0]          # m/s TAS at 3,700 m — DERIVED
V_CRUISE_EAS = V_CRUISE_DESIGN * math.sqrt(SIGMA_CR)
P_CRUISE_W = CRUISE_DESIGN[1]
CL_CRUISE = CRUISE_DESIGN[2]
LD_CRUISE = CRUISE_DESIGN[3]
MISSION = mission_energy(MTOW, S_REF)
DESCENT = descent_glide(MTOW, S_REF, FIELD_ELEV_DESIGN, H_AGL_DESIGN, 0.0, v_cruise_tas=MISSION["V"], rho_top=RHO_CR)
DESCENT_RATE = DESCENT["rate_mean"]   # m/s, the mean glide-down of the frozen aircraft at V_Cmax, DERIVED (rev 6; rev 4 ASSUMED 4 m/s)
assert abs(DESCENT["t_s"] - MISSION["t_desc"]) < 1e-6 * MISSION["t_desc"]
E_MARGIN_WH = E_USABLE_WH - MISSION["E_req"]
T_ONSTATION_AVAIL = ((E_USABLE_WH / (1 + RESERVE_FRAC) - MISSION["E_climb"]
                      - MISSION["E_desc"]) / P_CRUISE_W)
T_ONSTATION_FALLBACK = ((PACK_FALLBACK["E_usable"] / (1 + RESERVE_FRAC)
                         - MISSION["E_climb"] - MISSION["E_desc"]) / P_CRUISE_W)


def endurance_at(h_field, dT=0.0, m=None, hotel=HOTEL_W, h_agl=H_AGL_DESIGN):
    """On-station hours at a field elevation, temperature offset and station
    height. v1 had no h_agl argument and charged the design climb whatever
    altitude was wanted (v1 cross-audit A-20, found by `sig`)."""
    m = MTOW if m is None else m
    rho, _, mu = isa(h_field + h_agl, dT)
    E_climb, t_climb, roc = climb_energy_dT(m, h_field, h_field + h_agl, dT,
                                            hotel=hotel)
    if not math.isfinite(E_climb):
        return 0.0, float("nan"), float("nan"), roc, E_climb
    V, P, CL, LD = cruise_point(m, rho, mu)
    P = P - HOTEL_W + hotel
    t_desc = descent_glide(m, S_REF, h_field, h_agl, dT, v_cruise_tas=V, rho_top=rho)["t_s"] / 3600
    t = (E_USABLE_WH / (1 + RESERVE_FRAC) - E_climb - hotel * t_desc) / P
    return t, V, P, roc, E_climb


def climb_energy_dT(m, h0, h1, dT, S=None, hotel=HOTEL_W):
    """climb_energy() on a non-standard day."""
    S = S_REF if S is None else S
    E, t, h = 0.0, 0.0, h0
    roc_top = None
    while h < h1 - 1e-9:
        rho, _, mu = isa(h, dT)
        V_s = math.sqrt(2 * m * G0 / (rho * S * CLMAX_3D))
        V = CRUISE_VS_MARGIN * V_s
        P_lvl, CL, CD, D = power_required_level(m, V, rho, mu, S=S, hotel=0.0,
                                                eta_prop=ETA_PROP_CLIMB)
        P_sh_avail = shaft_power_available(V, rho, m)
        P_sh_lvl = D * V / ETA_PROP_CLIMB
        roc_avail = (P_sh_avail - P_sh_lvl) * ETA_PROP_CLIMB / (m * G0)
        roc = min(CLIMB_ROC_TARGET, roc_avail)
        if roc <= 0.05:
            return float("inf"), float("inf"), roc
        P_el = electric_power_for(P_sh_lvl + m * G0 * roc / ETA_PROP_CLIMB, V,
                                  ETA_PROP_CLIMB) + hotel
        dt = CLIMB_STEP_M / roc
        E += P_el * dt / 3600
        t += dt
        h += CLIMB_STEP_M
        roc_top = roc
    return E, t, roc_top


def _h_of_sigma(sigma):
    lo, hi = 0.0, 20000.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if isa(mid)[0] / RHO_SL > sigma:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def service_ceiling(m=None, dT=0.0, roc_min=0.5):
    """Standard-day altitude at which the best RoC falls to roc_min."""
    m = MTOW if m is None else m
    h = 0.0
    while h < 12000:
        rho, _, mu = isa(h, dT)
        V = CRUISE_VS_MARGIN * stall_speed(m, rho)
        _, CL, CD, D = power_required_level(m, V, rho, mu, hotel=0.0,
                                            eta_prop=ETA_PROP_CLIMB)
        roc = (shaft_power_available(V, rho, m) - D * V / ETA_PROP_CLIMB) \
            * ETA_PROP_CLIMB / (m * G0)
        if roc < roc_min:
            return h
        h += 50.0
    return h


def glide(m=None, h_agl=H_AGL_DESIGN):
    """Best-glide L/D and dead-stick range from h_agl, prop folded."""
    m = MTOW if m is None else m
    rho, _, mu = isa(CRUISE_ALT)
    CD0, k, e, _ = drag_polar(V_CRUISE_DESIGN, rho, mu)
    cl = math.sqrt(CD0 / k)
    ld = cl / (2 * CD0)
    V = math.sqrt(2 * m * G0 / (rho * S_REF * cl))
    return ld, ld * h_agl, V, cl


def launch_case(m=None, rho=None, h=None, dT=0.0):
    """Catapult: exit speed at 1.2 Vs, kinetic energy, mean rail acceleration
    on the adopted stroke, and the thrust-minus-drag climb gradient at release
    with the motor at its continuous rating. Give the field as (h, dT); a bare
    rho is still accepted and is read as a standard-day density altitude. v1
    took rho alone and evaluated the drag on sea-level viscosity (A-27)."""
    m = MTOW if m is None else m
    if h is not None:
        rho, _, mu = isa(h, dT)
    else:
        rho = RHO_SL if rho is None else rho
        mu = isa(_h_of_sigma(rho / RHO_SL))[2]
    V_s = stall_speed(m, rho)
    V_exit = CAT_EXIT_V_FACTOR * V_s
    KE = 0.5 * m * V_exit ** 2
    a_g = V_exit ** 2 / (2 * CAT_STROKE) / G0
    P_sh = shaft_power_available(V_exit, rho, m)
    # thrust at exit: momentum theory with forward speed, T = P eta / V, capped
    # by the static value
    T = min(P_sh * ETA_PROP_CLIMB / V_exit, static_thrust(P_sh, rho))
    _, CL, CD, D = power_required_level(m, V_exit, rho, mu, hotel=0.0)
    grad = (T - D) / (m * G0)
    return dict(V_s=V_s, V_exit=V_exit, KE=KE, a_g=a_g, T=T, D=D, grad=grad,
                TW=T / (m * G0), T_static=static_thrust(P_sh, rho))


CAT_CLIMB_GATE = 0.08     # climb gradient at release — the same gate the 26-M
#                           carries (prop R-PROP-3 there); ASSUMED here
CAT_KE_L1 = 3227.0        # J, the build page's launch energy (CITED)


# ─────────────────────────────────────────────────────── 12. volume closure
PACK_WALL_ALLOW = 0.0130   # m per side: 5 mm foam, 3 mm enclosure and film, 5 mm
#                            clearance — CITED fischer26e_mfg WALL_ALLOW_MFG (pass 1;
#                            v1's 7.6 mm was half a width difference, not a build)


def volume_closure():
    """Does the pack fit in the pod? Cells vertical, in a rectangular block of
    P columns x S rows on a 22.5 mm pitch, two layers if it must."""
    pitch = CELL_D + 0.0015
    n = PACK["n"]
    W_in = D_POD_EQ * 0.88 - 2 * 0.012 - 2 * PACK_WALL_ALLOW   # inside width
    #                                  for CELLS: skin, frame, foam, film, wall
    cols = int(W_in // pitch)
    per_layer_rows = math.ceil(n / cols)
    L_block_1 = per_layer_rows * pitch
    # two layers
    L_block_2 = math.ceil(n / (2 * cols)) * pitch
    H_block_2 = 2 * (CELL_L + 0.006)
    H_in = D_POD_EQ * 0.88 - 2 * 0.012
    fits_1 = L_block_1 <= BAY_L_FRAC * L_POD and CELL_L + 0.006 <= H_in
    fits_2 = L_block_2 <= BAY_L_FRAC * L_POD and H_block_2 <= H_in
    return dict(cols=cols, L1=L_block_1, L2=L_block_2, H2=H_block_2, W_in=W_in,
                H_in=H_in, fits_1=fits_1, fits_2=fits_2, pitch=pitch,
                pod_bay=BAY_L_FRAC * L_POD)


# ═══════════════════════════════════════════════════════════════ reports
def geometry_report():
    print("=" * 78)
    print("FISCHER 26E — LAYER 1: PRELIMINARY DESIGN (ELECTRIC HIGH-ALTITUDE ISR MAPPER)")
    print("=" * 78)
    print()
    print("1. REQUIREMENTS (F.7E spec-card and pages, 2026-09-07)")
    print(f"  design point       {H_AGL_DESIGN:,.0f} m AGL over {FIELD_ELEV_DESIGN:,.0f} m terrain = "
          f"{CRUISE_ALT:,.0f} m MSL, sigma {SIGMA_CR:.3f}")
    print(f"  mountain corner    {CRUISE_ALT_MAX:,.0f} m MSL (terrain {FIELD_ELEV_MAX:,.0f} m)")
    print(f"  on station         {T_ONSTATION_REQ:.1f} h with the cooled camera live, IN CLEAR AIR, ISA DAY "
          f"(R-ENV-7 / R-OPS-16); sized to {T_ONSTATION_DESIGN:.3f} h (+{ENDURANCE_DESIGN_MARGIN:.0%} margin)")
    print(f"  hotel load         {HOTEL_W:.0f} W = {HOTEL_BASE_W:.0f} base + {HOTEL_CAMERA_W:.0f} cooled block")
    print(f"  climate            {T_AMB_MIN:+.0f} to {T_AMB_MAX:+.0f} C")
    print(f"  launch             pneumatic rail, {CAT_RAIL_L:.1f} m, exit {CAT_EXIT_V_L1:.1f} m/s "
          f"({CAT_ACCEL_G:.2f} g), release at {CAT_EXIT_V_FACTOR:.1f} Vs")
    print(f"  recovery           parachute + airbag, sink {RECOVERY_SINK_V:.1f} m/s (ASSUMED)")
    print(f"  payload set        {PAYLOAD_SET_MASS:.2f} kg: gimbal {GIMBAL_MASS:.2f}, Starlink "
          f"{STARLINK_MASS:.2f}, {MAST_GIMBAL_N} mast gimbals {MAST_GIMBAL_N*MAST_GIMBAL_MASS:.2f}, dome {DOME_MAST_MASS:.2f}")
    print()
    print("2. GEOMETRY (frozen from the section-7 fixed point)")
    print(f"  airfoil            {AIRFOIL}, cl_max {CLMAX_2D:.2f} (UIUC, Re 3e5-5e5), "
          f"CLmax_3D {CLMAX_3D:.3f}")
    print(f"  wing loading rule  W/S <= {WS_RULE:.2f} kg/m^2: exit {V_EXIT_CORNER_MAX:.2f} m/s at the "
          f"{FIELD_ELEV_MAX:,.0f} m ISA{DT_HOT:+.0f} corner = {CAT_EXIT_V_FACTOR:.1f} Vs,")
    print(f"                     peak {CAT_G_MAX:.1f} g on the {CAT_STROKE:.2f} m stroke (peak/mean "
          f"{CAT_PEAK_TO_MEAN:.3f}); v1's build-page rule gave {WS_RULE_L1:.2f}")
    print(f"  S_REF {S_REF:.3f} m^2   b {B_SPAN:.3f} m   AR {AR:.1f}   taper {TAPER:.2f}   "
          f"c_root {C_ROOT:.3f}  c_tip {C_TIP:.3f}  MAC {MAC:.4f} m at y {Y_MAC:.3f}")
    print(f"  t/c {TC_WING:.2f}  dihedral {DIHEDRAL:.1f} deg  incidence {INCIDENCE:.1f} deg  "
          f"twist {TWIST:.1f} deg")
    print(f"  h-tail  S {S_HT:.4f} m^2  b {B_HT:.3f}  c {C_HT:.3f}  AR {AR_HT:.1f}  Vh {VH_EFF:.3f} "
          f"(design {VH:.2f})")
    print(f"  fins x2 S {S_VT:.4f} m^2 each  b {B_VT:.3f}  c {C_VT:.3f}  Vv {VV_EFF:.4f} "
          f"(design {VV:.3f})")
    print(f"  tail arm {L_TAIL:.3f} m = 3.0 MAC   booms {BOOM_D*1000:.0f} mm dia, spacing {BOOM_SPACING:.3f} m")
    print(f"  pod L {L_POD:.2f} m, d_eq {D_POD_EQ:.3f} m, fineness {L_POD/D_POD_EQ:.2f}")
    print(f"  pusher {MOTOR_NAME}, prop {PROP_D_IN:.0f} in ({PROP_D:.3f} m)")
    print(f"  encyclopedia table {MASS_BASELINE_L1:.0f} kg / 1.95 m^2 / 4.4 m span — "
          f"NOT what this file builds; see section 7")


def sizing_report():
    s = _SIZED
    print()
    print("=" * 78)
    print("7. THE DESIGN FIXED POINT — R-PD-MASS, R-PD-VC, R-PD-CELL")
    print("=" * 78)
    print("  The mission is held. The mass is solved: m = empty(S, pack) with")
    print(f"  S = m / {WS_DESIGN:.2f} kg/m^2 and the pack sized for climb + {T_ONSTATION_REQ:.1f} h + "
          f"{RESERVE_FRAC:.0%} reserve at m.")
    print()
    print(f"  {'':40s}{'BASELINE':>16s}{'FALLBACK':>16s}{'FALLBACK':>16s}{'FALLBACK':>16s}")
    print(f"  {'cell':40s}{'Si-anode':>16s}{'P45B':>16s}{'P45B':>16s}{'P45B':>16s}")
    print(f"  {'on-station requirement, h':40s}{T_ONSTATION_REQ:16.1f}{T_ONSTATION_REQ:16.1f}"
          f"{FB_T_MID:16.2f}{FB_T_SHORT:16.2f}")
    print(f"  {'usable pack Wh/kg':40s}{PACK_WH_KG_USABLE:16.1f}{FALLBACK_WH_KG_USABLE:16.1f}"
          f"{FALLBACK_WH_KG_USABLE:16.1f}{FALLBACK_WH_KG_USABLE:16.1f}")
    cols = (s, _SIZED_FB, _SIZED_FB_T2, _SIZED_FB_T1)
    for lbl, key, fmt in (("MTOW at the fixed point, kg", "m", "16.2f"),
                          ("wing area, m^2", "S", "16.3f"),
                          ("span, m", None, "16.2f"),
                          ("pack, kg", "m_pack", "16.2f"),
                          ("pack fraction", "pack_frac", "16.1%")):
        line = f"  {lbl:40s}"
        for c in cols:
            if c is None:
                line += f"{'NO FIXED POINT':>16s}"
            elif key is None:
                line += format(math.sqrt(AR * c["S"]), fmt)
            else:
                line += format(c[key], fmt)
        print(line)
    for lbl, key, fmt in (("cruise TAS at 3,700 m, m/s", "V", "16.2f"),
                          ("cruise electrical power, W", "P", "16.0f"),
                          ("cruise CL", "CL", "16.3f"),
                          ("cruise L/D", "LD", "16.2f"),
                          ("climb energy to 3,200 m AGL, Wh", "E_climb", "16.0f"),
                          ("climb time, s", "t_climb", "16.0f"),
                          ("station energy, Wh", "E_station", "16.0f"),
                          ("required usable, Wh", "E_req", "16.0f")):
        line = f"  {lbl:40s}"
        for c in cols:
            line += f"{'':>16s}" if c is None else format(c["mission"][key], fmt)
        print(line)
    print()
    print(f"  R-PD-CELL. On the P45B — the cited, -40 C-rated cell — the {T_ONSTATION_REQ:.1f} h mission")
    if _SIZED_FB is None:
        print(f"  has NO fixed point: every iteration adds pack faster than pack adds endurance.")
    else:
        print(f"  closes only at {_SIZED_FB['m']:.1f} kg on {_SIZED_FB['S']:.2f} m^2 "
              f"({_SIZED_FB['m'] / _SIZED['m']:.1f}x the baseline): not an aircraft this programme builds.")
    t1 = "none" if _SIZED_FB_T1 is None else f"{_SIZED_FB_T1['m']:.1f} kg"
    t2 = "none" if _SIZED_FB_T2 is None else f"{_SIZED_FB_T2['m']:.1f} kg"
    print(f"  It closes at {t1} for {FB_T_SHORT:.1f} h and {t2} for {FB_T_MID:.1f} h. The baseline is the")
    print(f"  Si-anode class because it is the only cell class on which the required mission")
    print(f"  exists; its {BASELINE_CELL['Wh_kg']:.0f} Wh/kg is a manufacturer announcement, it is quote-only,")
    print(f"  and it has no published -40 C rating. Qualification is the requirement.")
    f7 = ("has NO fixed point" if _SIZED_F7E is None else
          f"closes only at {_SIZED_F7E['m']:.1f} kg ({_SIZED_F7E['m'] / _SIZED['m']:.1f}x the design aircraft)")
    print(f"  The F.7E's own {T_ONSTATION_F7E:.0f} h on the BASELINE cell, with the layer-3 build-ups in the")
    print(f"  loop, {f7} — which is why the requirement is {T_ONSTATION_REQ:.1f} h (operator, 2026-09-28).")
    print()
    print(f"  Encyclopedia table: {MASS_BASELINE_L1:.0f} kg, {E_BASELINE_L1:,.0f} Wh usable "
          f"-> pack {E_BASELINE_L1/FALLBACK_WH_KG_USABLE_TABLE:.1f} kg at the P45B density, leaving "
          f"{NONPACK_L1:.1f} kg for")
    nonpack_here = sum(v for n_, v in s["rows"] if "battery" not in n_)
    print(f"  everything else. This file's non-pack empty mass at the fixed point is {nonpack_here:.2f} kg "
          f"({nonpack_here/NONPACK_L1:.2f}x);")
    print(f"  the payload set alone is {PAYLOAD_SET_MASS:.2f} kg. R-PD-MASS: the table's mass does not hold the")
    print(f"  table's payload. FAILED as published; SOLVED here at {MTOW:.2f} kg (frozen, rounded).")
    print(f"  The table's {E_BASELINE_L1/FALLBACK_WH_KG_USABLE_TABLE:.1f} kg pack against the "
          f"{PACK_MASS:.1f} kg Si-anode pack this file builds for {T_ONSTATION_REQ:.1f} h:")
    print(f"  the table's airframe, not its pack, is what could not exist.")
    print()
    print("  What the encyclopedia's own 29 kg / 1.95 m^2 aircraft does at the design point,")
    print("  evaluated on THIS polar and motor (R-PD-VC):")
    rho, _, mu = isa(CRUISE_ALT)
    V_s_alt = math.sqrt(2 * MASS_BASELINE_L1 * G0 / (rho * 1.95 * CLMAX_3D))
    V_s_sl = math.sqrt(2 * MASS_BASELINE_L1 * G0 / (RHO_SL * 1.95 * CLMAX_3D))
    print(f"    Vs at sea level {V_s_sl:.2f} m/s -> 1.3 Vs = {1.3*V_s_sl:.2f} m/s  (the table's {V_CRUISE_L1:.1f})")
    print(f"    Vs at 3,700 m   {V_s_alt:.2f} m/s -> the table's {V_CRUISE_L1:.1f} m/s TAS is "
          f"{V_CRUISE_L1/V_s_alt:.2f} Vs: INSIDE the stall margin")
    cp = cruise_point(MASS_BASELINE_L1, rho, mu, S=1.95)
    print(f"    best-endurance point at altitude: {cp[0]:.2f} m/s, {cp[1]:.0f} W electrical "
          f"(table: 728 W), L/D {cp[3]:.2f}")
    me29 = mission_energy(MASS_BASELINE_L1, 1.95)
    t29 = (E_BASELINE_L1 / (1 + RESERVE_FRAC) - me29["E_climb"] - me29["E_desc"]) / me29["P"]
    print(f"    on-station on {E_BASELINE_L1:,.0f} Wh: {t29:.2f} h against {T_ONSTATION_REQ:.1f} h "
          f"required, IF the {NONPACK_L1:.1f} kg airframe existed — it does not.")


def sensitivity_report():
    print()
    print("  SENSITIVITY OF THE FIXED POINT (baseline cell unless stated)")
    print(f"  {'lever':46s}{'MTOW kg':>10s}{'S m^2':>8s}{'pack kg':>9s}{'P_cr W':>8s}")
    base = _SIZED
    print(f"  {'baseline':46s}{base['m']:10.2f}{base['S']:8.3f}{base['m_pack']:9.2f}"
          f"{base['mission']['P']:8.0f}")
    saved = dict(GIMBAL_MASS=GIMBAL_MASS, ETA_PROP_CRUISE=ETA_PROP_CRUISE, WING_KG_M2=WING_KG_M2,
                 MOTOR_FACTOR_REF=MOTOR_FACTOR_REF)
    rows = (("gimbal 2.0 kg (light end of the class)", dict(GIMBAL_MASS=2.0), {}),
            ("gimbal 4.5 kg (heavy end)", dict(GIMBAL_MASS=4.5), {}),
            ("hotel 100 W (Starlink duty-cycled)", {}, dict(hotel=100.0)),
            ("hotel 160 W (cryocooler at -40 C)", {}, dict(hotel=160.0)),
            ("eta_prop cruise 0.72 (low end)", dict(ETA_PROP_CRUISE=0.72), {}),
            ("eta_prop cruise 0.82 (high end)", dict(ETA_PROP_CRUISE=0.82), {}),
            ("wing 2.2 kg/m^2 (a lighter face fabric, `lam`)", dict(WING_KG_M2=2.2), {}),
            ("motor power loading -20% (R-PD-MOTOR not met)", dict(MOTOR_FACTOR_REF=MOTOR_FACTOR_REF * 0.8), {}),
            ("1.75 h on station", {}, dict(t_station=1.75)),
            ("2.25 h on station", {}, dict(t_station=2.25)),
            ("Wh/kg usable -10% (cell under-delivers)", {}, dict(wh_kg_usable=PACK_WH_KG_USABLE * 0.90)),
            ("Wh/kg usable -20%", {}, dict(wh_kg_usable=PACK_WH_KG_USABLE * 0.80)),
            ("W/S 11.0 kg/m^2 (bigger wing, slower)", {}, dict(ws=11.0)),
            ("W/S 15.0 kg/m^2 (smaller wing, faster rail)", {}, dict(ws=15.0)))
    for lbl, sets, kw in rows:
        for k_, v_ in sets.items():
            globals()[k_] = v_
        r = size_design(**kw)
        for k_, v_ in saved.items():
            globals()[k_] = v_
        if r is None:
            print(f"  {lbl:46s}{'NO FIXED POINT':>10s}")
        else:
            print(f"  {lbl:46s}{r['m']:10.2f}{r['S']:8.3f}{r['m_pack']:9.2f}"
                  f"{r['mission']['P']:8.0f}")


def pack_report():
    p = PACK
    c = p["cell"]
    print()
    print("=" * 78)
    print("3. THE BATTERY PACK")
    print("=" * 78)
    print(f"  BASELINE cell  {c['name']}")
    print(f"     {c['Ah']:.1f} Ah, {c['V_nom']:.1f} V, {c['mass']*1000:.0f} g, {c['Wh']:.1f} Wh, "
          f"{c['Wh_kg']:.0f} Wh/kg, {c['I_cont']:.0f} A cont, discharge to {c['T_min_dis']:.0f} C — {c['basis']}")
    f = FALLBACK_CELL
    print(f"  FALLBACK cell  {f['name']}")
    print(f"     {f['Ah']:.1f} Ah, {f['V_nom']:.1f} V, {f['mass']*1000:.0f} g, {f['Wh']:.1f} Wh, "
          f"{f['Wh_kg']:.0f} Wh/kg, {f['I_cont']:.0f} A cont, discharge to {f['T_min_dis']:.0f} C — {f['basis']}")
    print(f"     at the table's cell fraction {PACK_WH_KG_P45B:.0f} Wh/kg gross, "
          f"{FALLBACK_WH_KG_USABLE_TABLE:.1f} usable = the encyclopedia's own figures;")
    print(f"     at the built cell fraction ({PACK_CELL_FRAC:.3f}, `install`) {FALLBACK_WH_KG_USABLE:.1f} usable")
    print(f"  pack   {p['S']}S{p['P']}P = {p['n']} cells, {V_BUS_NOM:.1f} V nom / {V_BUS_MAX:.1f} V max")
    print(f"         nominal {p['E_nom']:,.0f} Wh, usable {p['E_usable']:,.0f} Wh at {DOD_USABLE:.0%} DoD")
    print(f"         cells {p['m_cells']:.2f} kg, pack {p['m_pack']:.2f} kg at {PACK_CELL_FRAC:.0%} cell fraction "
          f"-> {PACK_WH_KG:.0f} Wh/kg gross, {PACK_WH_KG_USABLE:.1f} usable")
    print(f"         volume {p['vol']*1000:.1f} L, continuous {p['I_cont']:.0f} A, "
          f"R_pack {p['R_pack']*1000:.1f} mOhm")
    I_cr = P_CRUISE_W / V_BUS_NOM
    print(f"  cruise current {I_cr:.1f} A = {I_cr/(p['P']*c['Ah']):.2f} C; I^2R loss {I_cr**2*p['R_pack']:.1f} W "
          f"({I_cr**2*p['R_pack']/P_CRUISE_W:.1%} of cruise)")
    I_max = MOTOR_P_MAX_W / V_BUS_NOM
    print(f"  motor max {I_max:.0f} A = {I_max/(p['P']*c['Ah']):.2f} C against the pack's {p['I_cont']:.0f} A "
          f"continuous -> {'OK' if p['I_cont'] >= I_max else 'FAILED: the Si-anode cell cannot source the climb'}")
    print(f"  margin: usable {E_USABLE_WH:,.0f} - required {MISSION['E_req']:,.0f} = "
          f"{E_MARGIN_WH:+,.0f} Wh (string rounding)")
    fb = PACK_FALLBACK
    print(f"  FALLBACK pack in the same bay at the same mass: {fb['S']}S{fb['P']}P P45B, "
          f"{fb['m_pack']:.2f} kg, {fb['E_usable']:,.0f} Wh usable -> {T_ONSTATION_FALLBACK:.2f} h on station")
    print(f"  cold: neither cell publishes its 0.2 C capacity at {T_AMB_MIN:.0f} C —")
    print(f"        R-PD-PACK-T: the pack shall be held above +5 C by its own heater film;")
    print(f"        the heater energy is `env`'s to compute and is NOT in this budget.")


def volume_report():
    v = volume_closure()
    print()
    print("=" * 78)
    print("4. VOLUME CLOSURE — does the pack fit the pod?")
    print("=" * 78)
    print(f"  pod inside width {v['W_in']*1000:.0f} mm, height {v['H_in']*1000:.0f} mm, "
          f"pack bay {v['pod_bay']*1000:.0f} mm of the {L_POD*1000:.0f} mm pod")
    print(f"  cells vertical on a {v['pitch']*1000:.1f} mm pitch: {v['cols']} across")
    print(f"  one layer:  {v['L1']*1000:.0f} mm long  -> {'FITS' if v['fits_1'] else 'DOES NOT FIT'}")
    print(f"  two layers: {v['L2']*1000:.0f} mm long x {v['H2']*1000:.0f} mm tall -> "
          f"{'FITS' if v['fits_2'] else 'DOES NOT FIT'}")
    if not (v["fits_1"] or v["fits_2"]):
        print("  R-PD-VOL: the pod as drawn does not hold the pack. `loft` must re-section it.")
    print(f"  gimbal turret {GIMBAL_D*1000:.0f} mm sphere at x {X_GIMBAL:.2f} m, {GIMBAL_EXPOSED:.0%} exposed")
    print(f"  Starlink Mini {STARLINK_L*1000:.0f}x{STARLINK_W*1000:.0f}x{STARLINK_T*1000:.1f} mm dorsal at x "
          f"{X_STARLINK:.2f} m — R-PD-SL-T: rated to {STARLINK_T_MIN:.0f} C, envelope is {T_AMB_MIN:.0f} C")


def drag_report(V=None):
    V = V_CRUISE_DESIGN if V is None else V
    print()
    print("=" * 78)
    print(f"5. DRAG BUILD-UP  (V = {V:.2f} m/s TAS, {CRUISE_ALT:,.0f} m, rho {RHO_CR:.3f})")
    print("=" * 78)
    for label, kw in (("full payload set", dict()),
                      ("masts removed", dict(masts=False)),
                      ("clean airframe (no gimbal, masts, Starlink)",
                       dict(gimbal=False, masts=False, starlink=False)),
                      ("full set, UNFILLETED wing-body", dict(q_wing=Q_WING_UNFILLETED))):
        CD0, k, e, parts = drag_polar(V, RHO_CR, MU_CR, **kw)
        print(f"\n  {label}")
        for n, v in sorted(parts.items(), key=lambda x: -x[1]):
            print(f"     {n:<34}{v:8.5f}   ({v/CD0:5.1%})")
        print(f"     {'TOTAL CD0':<34}{CD0:8.5f}    e {e:.3f}   k {k:.4f}")
        ldmax = 0.5 * math.sqrt(1 / (k * CD0))
        print(f"     L/D max {ldmax:6.2f} at CL {math.sqrt(CD0/k):.3f};  "
              f"min-power CL {math.sqrt(3*CD0/k):.3f} (cruise CL cap {CL_CRUISE_MAX:.3f})")
    Re_w = reynolds(RHO_CR, V, MAC, MU_CR)
    band = "inside" if 3e5 <= Re_w <= 5e5 else ("above" if Re_w > 5e5 else "below")
    print(f"\n  wing Re at cruise {Re_w:,.0f} — {band} the UIUC data band (3e5-5e5); "
          f"{'cl_max and cd_min are conservative above it' if band == 'above' else 'section data must be re-read'}")


def wb_report():
    print()
    print("=" * 78)
    print("6. WEIGHT AND BALANCE  (datum: pod nose, x aft, z up)")
    print("=" * 78)
    print(f"  {'item':44s}{'kg':>8s}{'x m':>8s}{'z m':>7s}{'%MAC':>7s}  basis")
    for n_, m, x, z, b in MASS_ITEMS:
        print(f"  {n_:44s}{m:8.3f}{x:8.3f}{z:7.3f}{cg_frac(x):7.1%}  {b}")
    m, x, z = statement()
    print(f"  {'MTOW, full set':44s}{m:8.3f}{x:8.3f}{z:7.3f}{cg_frac(x):7.1%}")
    est = sum(r[1] for r in MASS_ITEMS if "estimate" in r[4] or "ASSUMED" in r[4])
    print(f"  {est/m:.0%} of MTOW ({est:.2f} kg) is a layer-1 estimate or an assumed class figure;")
    print(f"  the pack ({PACK_MASS/m:.0%}) is built cell-by-cell, on a cell whose figures are an announcement.")
    print()
    print("  CG ENVELOPE — set by what is FITTED (no fuel burns on this aircraft)")
    lo, hi, cs = cg_envelope()
    for name, mm, xx, f, zz in cs:
        print(f"    {name:52s}{mm:7.2f} kg  x {xx:.3f}  {f:6.2%} MAC")
    x_np, a_w, a_t, deps, dfuse = neutral_point()
    print(f"  neutral point {x_np:.2%} MAC (handbook: a_w {a_w:.3f}, a_t {a_t:.3f}, "
          f"deps/da {deps:.3f}, pod {-dfuse:+.2%})")
    print(f"  static margin  fwd {static_margin_fwd():.2%}  aft {static_margin_aft():.2%}  "
          f"against gates {SM_GATE:.0%} (aft) / {SM_GATE_HI:.0%} (fwd)")
    x_close = pack_station_to_close()
    print(f"  the pack station is the closure lever: most-aft x_pack for the {SM_GATE:.0%} gate "
          f"is {x_close:.3f} m; adopted X_PACK_C {X_PACK_C:.3f} m "
          f"({'inside' if X_PACK_C <= x_close else 'OUTSIDE'})")
    return m, x, lo, hi


def propulsion_report():
    print()
    print("=" * 78)
    print("8. PROPULSION MATCH (placeholder for `prop`'s BEMT)")
    print("=" * 78)
    print(f"  motor {MOTOR_NAME}: KV {MOTOR_KV:.0f}, Rm {MOTOR_RM*1000:.0f} mOhm (ASSUMED), I0 {MOTOR_I0:.1f} A "
          f"(ASSUMED), {MOTOR_I_MAX:.0f} A cont -> {MOTOR_P_MAX_W:,.0f} W electrical at {V_BUS_NOM:.1f} V")
    print(f"  climb: ESC eta {ETA_ESC:.2f} (ASSUMED) on the motor above; cruise: prop's motor x ESC "
          f"{ETA_M_CRUISE_CITED:.4f} x {ETA_ESC_CRUISE_CITED:.4f} (CITED fischer26e_prop, A-48)")
    print(f"  prop {PROP_D_IN:.0f} in, cruise eta {ETA_PROP_CRUISE:.4f}, climb eta {ETA_PROP_CLIMB:.4f} "
          f"(CITED fischer26e_prop BEMT)")
    D_cr = power_required_level(MTOW, V_CRUISE_DESIGN, RHO_CR, MU_CR)[3]
    P_sh = D_cr * V_CRUISE_DESIGN / ETA_PROP_CRUISE
    rpm = prop_rpm_at(V_CRUISE_DESIGN, P_sh)
    eta_m, I, Vn = motor_efficiency(P_sh, rpm)
    print(f"  cruise: drag {D_cr:.2f} N, shaft {P_sh:.0f} W at ~{rpm:.0f} rpm (J 0.70), "
          f"motor eta {eta_m:.3f} at {I:.1f} A, {Vn:.1f} V of {V_BUS_NOM:.1f}")
    print(f"          electrical {P_CRUISE_W - HOTEL_W:.0f} W propulsion + {HOTEL_W:.0f} W hotel = "
          f"{P_CRUISE_W:.0f} W = {P_CRUISE_W/MOTOR_P_MAX_W:.1%} of the motor's continuous rating")
    for D_in in (22.0, 24.0, 26.0):
        D = D_in * 0.0254
        T0 = static_thrust(shaft_power_available(0.0, RHO_SL), RHO_SL, D)
        tip = math.pi * D * prop_rpm_at(0.0, MOTOR_P_MAX_W * SHAFT_EL_FRAC_L1, D) / 60
        print(f"  {D_in:.0f} in static thrust (FoM {PROP_FOM_STATIC:.2f}) {T0:6.1f} N, T/W {T0/(MTOW*G0):.3f}"
              f"  (build page: 111 N on 22 in at 29 kg -> T/W 0.39 there, {111/(MTOW*G0):.2f} here)")
    lc = launch_case()
    print(f"  launch at 1.2 Vs: V_exit {lc['V_exit']:.2f} m/s, KE {lc['KE']:,.0f} J "
          f"(build page {CAT_KE_L1:,.0f} J -> {lc['KE']/CAT_KE_L1:.2f}x), rail {lc['a_g']:.2f} g (mean) on the {CAT_STROKE:.2f} m stroke")
    print(f"          thrust at exit {lc['T']:.1f} N, drag {lc['D']:.1f} N, T/W {lc['TW']:.3f}, "
          f"climb gradient {lc['grad']:.3f} against gate {CAT_CLIMB_GATE:.2f} -> "
          f"{'MET' if lc['grad'] >= CAT_CLIMB_GATE else 'FAILED'}")
    print(f"  R-PD-PROP: the propeller is a diameter and two efficiencies here. `prop` shall")
    print(f"  produce a BEMT map, the static thrust and the cruise eta with a band; every")
    print(f"  endurance figure in this file moves with that cruise eta.")


def performance_report():
    print()
    print("=" * 78)
    print("9. PERFORMANCE AT THE FROZEN MASS")
    print("=" * 78)
    for lbl, h, dT in (("sea level, ISA", 0.0, 0.0),
                       ("design point 3,700 m MSL, ISA", CRUISE_ALT, 0.0),
                       ("mountain corner 4,700 m, ISA", CRUISE_ALT_MAX, 0.0),
                       (f"design point, ISA{DT_HOT:+.0f} (hot)", CRUISE_ALT, DT_HOT),
                       (f"design point, ISA{DT_COLD:+.0f} (cold)", CRUISE_ALT, DT_COLD)):
        rho, T, mu = isa(h, dT)
        Vs = stall_speed(MTOW, rho)
        V, P, CL, LD = cruise_point(MTOW, rho, mu)
        print(f"  {lbl:34s} rho {rho:.3f}  Vs {Vs:5.2f}  V_endur {V:5.2f} m/s TAS "
              f"({V*math.sqrt(rho/RHO_SL):5.2f} EAS)  P {P:5.0f} W  L/D {LD:5.2f}")
    print()
    print(f"  DESIGN CRUISE (R-PD-VC, derived): {V_CRUISE_DESIGN:.2f} m/s TAS = {V_CRUISE_EAS:.2f} m/s EAS "
          f"at {CRUISE_ALT:,.0f} m, CL {CL_CRUISE:.3f}, L/D {LD_CRUISE:.2f}, {P_CRUISE_W:.0f} W")
    print(f"  the encyclopedia's {V_CRUISE_L1:.1f} m/s is {V_CRUISE_L1/stall_speed(MTOW, RHO_CR):.2f} Vs at this "
          f"mass and altitude")
    m_ = MISSION
    print(f"  climb {FIELD_ELEV_DESIGN:,.0f} -> {CRUISE_ALT:,.0f} m: {m_['E_climb']:.0f} Wh in {m_['t_climb']/60:.1f} min "
          f"(RoC target {CLIMB_ROC_TARGET:.1f} m/s)")
    print(f"  on station: {m_['E_station']:.0f} Wh for {T_ONSTATION_REQ:.1f} h;  descent {m_['E_desc']:.0f} Wh;  "
          f"reserve {RESERVE_FRAC:.0%}")
    print(f"  usable {E_USABLE_WH:,.0f} Wh -> on-station available {T_ONSTATION_AVAIL:.2f} h "
          f"({'MET' if T_ONSTATION_AVAIL >= T_ONSTATION_REQ else 'FAILED'} against {T_ONSTATION_REQ:.1f} h)")
    print()
    print("  ENDURANCE ACROSS THE ENVELOPE (on-station hours at the frozen pack)")
    print(f"  {'case':44s}{'h':>6s}{'V TAS':>8s}{'P W':>7s}{'RoC top':>9s}{'E_climb':>9s}")
    for lbl, hf, dT in (("design, 500 m field, ISA", FIELD_ELEV_DESIGN, 0.0),
                        ("sea-level field, ISA", 0.0, 0.0),
                        ("1,500 m mountain field, ISA", FIELD_ELEV_MAX, 0.0),
                        (f"500 m field, ISA{DT_HOT:+.0f} (Sahel)", FIELD_ELEV_DESIGN, DT_HOT),
                        (f"1,500 m field, ISA{DT_HOT:+.0f}", FIELD_ELEV_MAX, DT_HOT),
                        (f"500 m field, ISA{DT_COLD:+.0f} (arctic)", FIELD_ELEV_DESIGN, DT_COLD),
                        ("design, camera-less (90 W hotel)", FIELD_ELEV_DESIGN, 0.0)):
        hotel = HOTEL_BASE_W if "camera-less" in lbl else HOTEL_W
        t, V, P, roc, Ec = endurance_at(hf, dT, hotel=hotel)
        if t <= 0:
            print(f"  {lbl:44s}{'CANNOT CLIMB':>6s}")
        else:
            print(f"  {lbl:44s}{t:6.2f}{V:8.2f}{P:7.0f}{roc:9.2f}{Ec:9.0f}")
    print()
    print("  SENSITIVITY OF ON-STATION TIME (design point, frozen pack)")
    for lbl, kw in (("eta_prop 0.72", dict(eta=0.72)), ("eta_prop 0.82", dict(eta=0.82)),
                    ("hotel 160 W", dict(hotel=160.0)), ("hotel 100 W", dict(hotel=100.0)),
                    ("MTOW +2 kg", dict(m=MTOW + 2.0)), ("MTOW -2 kg", dict(m=MTOW - 2.0))):
        global ETA_PROP_CRUISE
        e0 = ETA_PROP_CRUISE
        if "eta" in kw:
            ETA_PROP_CRUISE = kw["eta"]
        t, V, P, roc, Ec = endurance_at(FIELD_ELEV_DESIGN, 0.0, m=kw.get("m"),
                                        hotel=kw.get("hotel", HOTEL_W))
        ETA_PROP_CRUISE = e0
        print(f"    {lbl:20s} {t:5.2f} h  ({t - T_ONSTATION_AVAIL:+.2f})")
    print()
    sc = service_ceiling()
    sc_hot = service_ceiling(dT=DT_HOT)
    print(f"  service ceiling (RoC 0.5 m/s): {sc:,.0f} m ISA, {sc_hot:,.0f} m ISA{DT_HOT:+.0f} — "
          f"{sc - CRUISE_ALT_MAX:+,.0f} m above the mountain corner on a standard day;")
    print(f"     set by the back-EMF rpm ceiling {RPM_CAP:,.0f} rpm: full power holds to sigma "
          f"{SIGMA_FULL_POWER:.3f} ({density_altitude(0, 0) if SIGMA_FULL_POWER >= 1 else _h_of_sigma(SIGMA_FULL_POWER):,.0f} m), then lapses as sigma")
    ld, rng, Vg, clg = glide()
    print(f"  glide: L/D {ld:.2f} at CL {clg:.3f}, {Vg:.2f} m/s -> {rng/1000:.1f} km dead-stick from "
          f"{H_AGL_DESIGN:,.0f} m AGL (build page: 38 km)")
    print(f"  wing loading {MTOW/S_REF:.2f} kg/m^2 (rule {WS_RULE:.2f}); power loading "
          f"{MTOW/(MOTOR_P_MAX_W/1000):.1f} kg/kW")


def orphan_report():
    print()
    print("=" * 78)
    print("10. REQUIREMENTS THIS FILE ISSUES AND DOES NOT CLOSE")
    print("=" * 78)
    lc = launch_case()
    for r in (
        f"R-PD-MASS   the encyclopedia's {MASS_BASELINE_L1:.0f} kg does not carry its own payload; "
        f"frozen at {MTOW:.2f} kg. Owner: `mass` composes the layer-3 build-ups.",
        f"R-PD-VC     cruise derived at altitude: {V_CRUISE_DESIGN:.2f} m/s TAS. Owner: `sd` builds the V-n on it.",
        f"R-PD-CELL   baseline is a Si-anode cell class on announcement figures; on the cited P45B the "
        f"{T_ONSTATION_DESIGN:.3f} h design mission "
        + ("has no fixed point" if _SIZED_FB is None else f"closes only at {_SIZED_FB['m']:.1f} kg")
        + f" and the same pack gives {T_ONSTATION_FALLBACK:.2f} h. "
        f"Owner: programme — a cell on the bench, capacity at 0.2 C from +25 to {T_AMB_MIN:.0f} C, cycle life.",
        f"R-PD-PROP   eta_prop {ETA_PROP_CRUISE:.3f}/{ETA_PROP_CLIMB:.3f} and the WOT table are `prop`'s v1 BEMT "
        f"on the U11; re-run on this aircraft. Owner: `prop`.",
        f"R-PD-MOTOR  the baseline needs {MOTOR_POWER_FACTOR:.2f}x the U11's WOT shaft power at every density "
        f"({shaft_power_available(15.0, RHO_SL):,.0f} W at sea level) at an ASSUMED {MOTOR_MASS:.2f} kg; on the U11 the "
        f"{T_ONSTATION_REQ:.1f} h aircraft is heavier (section 7 sensitivity). Owner: `prop`/`install` name a motor.",
        f"R-PD-CG     the wing root LE sits at {X_LE_ROOT:.3f} m (v1 0.70) so the pack, hard against the turret "
        f"well at {X_PACK_C:.3f} m, clears the aft gate by {static_margin_aft() - SM_GATE:+.1%}. Owner: `loft`/`mass`.",
        f"R-PD-PACK-T pack heater energy at {T_AMB_MIN:.0f} C is NOT in the budget. Owner: `env`.",
        f"R-PD-SL-T   Starlink Mini is rated to {STARLINK_T_MIN:.0f} C; the envelope is {T_AMB_MIN:.0f} C. Owner: `env`/`sys`.",
        f"R-PD-GIMBAL-G rail acceleration {lc['a_g']:.2f} g against an unpublished gimbal shock rating. Owner: `isr`/`ops`.",
        f"R-PD-FILLET the polar charges Q = {Q_INTERFERENCE['wing']:.2f} (filleted); unfilleted costs "
        f"{(drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR, q_wing=Q_WING_UNFILLETED)[0] / drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR)[0] - 1):.1%} of CD0. Owner: `loft`.",
        f"R-PD-TURRET C_D {CD_TURRET:.2f} on the {GIMBAL_D*1000:.0f} mm N6 turret is `isr`'s bare figure; the faired "
        f"turret is worth a re-run. Owner: `isr`.",
        f"R-PD-MAST   the two mast gimbals are "
        f"{drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR)[3]['mast gimbals (2)'] / drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR)[0]:.0%} of CD0 "
        f"on six bare 12 mm masts; faired or retractable masts are worth a re-run. Owner: `sys`/`loft`.",
        f"R-PD-MWIR   the ~7.5 cm/px 'ID' GSD is the EO channel; the 640x512 MWIR at 15 um through 85 mm gives "
        f"{H_AGL_DESIGN*15e-6/0.085*100:.0f} cm/px. Owner: `isr`.",
    ):
        print(f"  {r}")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    # ISA
    ok(abs(isa(0)[0] - RHO_SL) < 1e-4, "ISA sea level density")
    ok(abs(isa(11000)[0] - 0.3639) < 0.002, "ISA at 11 km")
    ok(abs(density_altitude(CRUISE_ALT, 0.0) - CRUISE_ALT) < 1.0, "density altitude identity")
    ok(density_altitude(0.0, DT_HOT) > 1000, "hot day raises density altitude")
    # geometry identities
    ok(abs(B_SPAN ** 2 / S_REF - AR) < 1e-9, "AR identity")
    ok(abs(0.5 * (C_ROOT + C_TIP) * B_SPAN - S_REF) < 1e-9, "trapezoid area")
    ok(C_TIP < MAC < C_ROOT, "MAC between tip and root")
    ok(abs(VH_EFF - VH) < 1e-9 and abs(VV_EFF - VV) < 1e-9, "tail volumes as designed")
    # pack
    ok(PACK["n"] == PACK["S"] * PACK["P"], "cell count")
    ok(E_USABLE_WH >= MISSION["E_req"] - 1e-9, "the built pack holds the mission")
    ok(abs(FALLBACK_WH_KG_USABLE_TABLE - 161.5) < 1.0,
       "the fallback cell at the table's cell fraction must reproduce the encyclopedia's 161.5 Wh/kg")
    ok(_SIZED_FB is None or _SIZED_FB["m"] > 2 * _SIZED["m"],
       "R-PD-CELL: on the P45B the required mission has no fixed point, or one at more than twice the baseline mass")
    ok(_SIZED_FB_T1 is not None and (_SIZED_FB_T2 is None or _SIZED_FB_T1["m"] < _SIZED_FB_T2["m"]),
       "the P45B closes at the short trade point, and grows with endurance")
    ok(_SIZED_F7E is None or _SIZED_F7E["m"] > 2 * _SIZED["m"],
       "the F.7E's 4 h has no fixed point with the layer-3 build-ups, or one at more than twice the design mass")
    ok(size_design(t_station=T_ONSTATION_REQ - 0.25)["m"] < _SIZED["m"],
       "the fixed-point mass rises with the station requirement")
    # re-baseline 2: the balance closure
    v = volume_closure()
    L_block = v["L2"] if v["fits_2"] else v["L1"]
    x_pack_min = max(X_NOSE_KIT_AFT + 0.5 * L_block, X_PACK_MIN)
    ok(X_PACK_C >= x_pack_min - 1e-9, f"pack centroid {X_PACK_C:.3f} m inside the turret well "
       f"(min {x_pack_min:.3f}): move X_LE_ROOT aft")
    ok(X_PACK_C - x_pack_min < 0.02, "the wing station is within 20 mm of the one that just closes "
       "the balance: move X_LE_ROOT forward")
    ok(static_margin_aft() >= SM_GATE + SM_DESIGN_MARGIN - 0.005,
       "the adopted pack station holds the design margin above the aft gate")
    ok(shaft_power_available(15.0, RHO_SL) == MOTOR_POWER_FACTOR * shaft_power_available_u11(15.0, RHO_SL),
       "R-PD-MOTOR scales the U11 table")
    ok(shaft_power_available_u11(15.0, 0.7361) > shaft_power_available_u11(15.0, RHO_SL),
       "a torque-limited motor on a fixed prop gains power in thin air (prop's table)")
    ok(abs(L_POD - (X_LE_ROOT + C_ROOT + POD_AFT_OF_TE)) < 1e-12, "pod length follows the wing")
    ok(X_REC > X_LE_ROOT + C_ROOT, "recovery bay aft of the root trailing edge (a canopy can leave)")
    ok(abs(endurance_at(FIELD_ELEV_DESIGN)[0] - T_ONSTATION_AVAIL) < 1e-6,
       "endurance_at reproduces the design station time")
    ok(endurance_at(FIELD_ELEV_DESIGN, h_agl=H_AGL_DESIGN + 1000)[0] < T_ONSTATION_AVAIL,
       "endurance_at charges the climb to the altitude asked for")
    lc_h = launch_case(h=FIELD_ELEV_MAX, dT=DT_HOT)
    lc_r = launch_case(rho=isa(FIELD_ELEV_MAX, DT_HOT)[0])
    ok(abs(lc_h["V_exit"] - lc_r["V_exit"]) < 1e-9, "launch_case: exit speed depends on density only")
    ok(T_ONSTATION_FALLBACK < T_ONSTATION_REQ, "the fallback pack falls short of the requirement")
    ok(0 <= PACK_MASS - PACK_FALLBACK["m_pack"] <= PACK_S * FALLBACK_CELL["mass"] / PACK_CELL_FRAC + 1e-9,
       "the fallback pack is a same-mass drop-in to within one P45B string")
    # mass statement
    ok(abs(sum(r[1] for r in MASS_ITEMS) - MTOW) < 1e-9, "MTOW is the sum of its rows")
    ok(all(r[1] > 0 for r in MASS_ITEMS), "every mass row positive")
    ok(M_EMPTY_NO_PACK > NONPACK_L1, "R-PD-MASS: non-pack mass exceeds the table's 8.3 kg")
    ok(abs(MTOW / S_REF - WS_RULE) / WS_RULE < 0.10,
       "frozen wing loading within 10% of the catapult rule (rounding only)")
    ok(MTOW / S_REF <= WS_RULE + 1e-9,
       f"frozen W/S {MTOW / S_REF:.3f} above the launcher bound {WS_RULE:.3f}: the hot-high "
       f"corner peak g exceeds CAT_G_MAX — raise S_REF or WS_ROUNDING_MARGIN")
    # fixed point reproduces itself at the frozen numbers
    me = mission_energy(_SIZED["m"], _SIZED["S"], t_station=T_ONSTATION_DESIGN)
    ok(abs(me["E_req"] / PACK_WH_KG_USABLE - _SIZED["m_pack"]) < 1e-6, "fixed point self-consistent")
    ok(abs(sum(v for _, v in _SIZED["rows"]) - _SIZED["m"]) < 1e-4, "fixed point mass closes")
    # cruise
    ok(V_CRUISE_DESIGN >= CRUISE_VS_MARGIN * stall_speed(MTOW, RHO_CR) - 1e-9,
       "design cruise at or above 1.3 Vs at altitude")
    ok(V_CRUISE_L1 < CRUISE_VS_MARGIN * stall_speed(MTOW, RHO_CR),
       "R-PD-VC: the encyclopedia's 16.4 m/s is below 1.3 Vs at the design point at this mass")
    ok(CL_CRUISE <= CL_CRUISE_MAX + 1e-9, "cruise CL respects the stall margin")
    ok(P_CRUISE_W > HOTEL_W, "cruise power exceeds hotel")
    ok(T_ONSTATION_AVAIL >= T_ONSTATION_REQ - 1e-9, "the on-station requirement is met at the frozen pack")
    # polar limits
    CD0, k, e, parts = drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR)
    ok(0 < e < 1 and CD0 > 0 and k > 0, "polar physical")
    ok(all(v >= 0 for v in parts.values()), "no negative drag part")
    CD0_clean = drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR, gimbal=False, masts=False,
                           starlink=False)[0]
    ok(CD0_clean < CD0, "removing the payload reduces CD0")
    ok(drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR, q_wing=Q_WING_UNFILLETED)[0] > CD0,
       "unfilleted junction costs drag")
    # motor model limits
    ok(motor_efficiency(0.0, 5000)[0] == 0.0, "zero shaft power -> zero efficiency")
    eta1 = motor_efficiency(400.0, 2500)[0]
    ok(0.70 < eta1 < 0.97, f"motor efficiency at a cruise point is {eta1:.3f}, outside (0.70, 0.97)")
    ok(static_thrust(0.0, RHO_SL) == 0.0, "zero power -> zero static thrust")
    ok(static_thrust(1000.0, RHO_SL) > static_thrust(1000.0, RHO_CR), "static thrust falls with density")
    # stability
    x_np = neutral_point()[0]
    lo, hi, _ = cg_envelope()
    ok(x_np > hi, "neutral point aft of the most-aft CG")
    ok(static_margin_aft() >= SM_GATE - 1e-12,
       f"aft static margin {static_margin_aft():.2%} below the {SM_GATE:.0%} gate: move X_PACK_C forward")
    ok(static_margin_fwd() <= SM_GATE_HI,
       f"forward static margin {static_margin_fwd():.2%} above {SM_GATE_HI:.0%}: too stiff")
    ok(X_PACK_C <= pack_station_to_close() + 1e-9, "the adopted pack station clears the aft gate")
    # incidence vs cruise alpha (SD7062 zero-lift ~ -3.5 deg at low Re; UIUC)
    alpha_cr = math.degrees(CL_CRUISE / wing_lift_slope()) - 3.5
    ok(abs(alpha_cr - INCIDENCE) < 1.5,
       f"wing incidence {INCIDENCE:.1f} deg vs cruise alpha {alpha_cr:.2f} deg: re-set INCIDENCE")
    # climb
    ok(math.isfinite(MISSION["E_climb"]) and MISSION["E_climb"] > 0, "climb closes on a standard day")
    ok(climb_energy(MTOW, 0.0, 100.0)[0] < climb_energy(MTOW, 0.0, 200.0)[0],
       "climb energy monotone in height")
    # launch
    lc = launch_case()
    ok(abs(lc["a_g"] - CAT_ACCEL_G * (lc["V_exit"] / CAT_EXIT_V_L1) ** 2 * CAT_RAIL_L / CAT_STROKE) < 1e-9,
       "rail g scales with V^2 / stroke")
    ok(lc["KE"] > CAT_KE_L1, "launch energy exceeds the build page's 3,227 J at this mass")
    # glide
    ld, rng, _, _ = glide()
    ok(ld > LD_CRUISE * 0.9, "best-glide L/D is not below cruise L/D")
    # service ceiling above the corner
    ok(service_ceiling() > CRUISE_ALT_MAX, "service ceiling above the mountain corner (ISA)")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("R-PD-MOTOR at constant power loading (1.25 x U11 at 58.2 kg), motor mass per unit factor from `prop`",
     "R-PD-MOTOR: a requirement on the motor/prop pair, not a selected part."),
    ("Motor Rm 30 mOhm, I0 1.5 A, ESC eta 0.97",
     "T-Motor U11-class loss constants are not published; class figures."),
    ("PROP_FOM_STATIC 0.70",
     "momentum-theory static thrust times a figure of merit for the launch case."),
    ("Mast gimbals 0.60 kg each, dome 0.30 kg, their C_D and dimensions; Starlink mount 0.10 kg, DC/DC 0.06 kg",
     "F.7A gives no masses; class figures."),
    ("HOTEL_ITEMS decomposition of the 90 W base",
     "the encyclopedia states 90 W without itemising it; `sys` builds it up (its correction is a row)."),
    ("CITED layer-3 snapshots: WING_KG_M2, POD_MASS_REF, BOOM_TAIL_KG_M2, HARNESS, SERVO, REC_FRAC, "
     "STRUCT_PACK_FRAC, HEATER, PACK_CELL_FRAC, GIMBAL N6, CD_TURRET, D_POD_EQ, POD_AFT_OF_TE, TAIL_ROW_ARM_FRAC, "
     "eta_prop, SHAFT_WOT_TABLE, CAT_STROKE",
     "v1 outputs of lam/loft/sys/ops/dyn/rec/install/env/isr/prop/mfg; each owner re-derives its figure on this "
     "aircraft and publishes the difference."),
    ("DOD_USABLE 0.85, pack packing factor 0.62, PACK_CELL_FRAC_TABLE 0.82",
     "pack-level overheads; the table fraction reproduces the encyclopedia's 190/161.5 Wh/kg on the P45B."),
    ("BASELINE cell: 372 Wh/kg, 6.4 Ah, 62 g, 12 A continuous, -20 C, 20 mOhm",
     "a silicon-anode 21700 class on manufacturer announcements; quote-only; every figure to be measured (R-PD-CELL)."),
    ("CLMAX_3D_FACTOR 0.90, X_TR 0.40/0.30/0.10, Q factors, 2%/6% cooling and protuberance",
     "handbook factors (Raymer ch. 12) on a wing whose section data is at the right Re."),
    ("CRUISE_VS_MARGIN 1.3, RESERVE_FRAC 0.10, CLIMB_ROC_TARGET 3.0 m/s, DESCENT_V_FACTOR 1.30 (descent at V_Cmax; the rate itself is DERIVED, rev 6), SM_DESIGN_MARGIN 0.02",
     "operating and design rules; each is a decision and is written as one."),
    (f"Tail arm 3.0 MAC, VH {VH:.2f}, VV {VV:.3f}, ETA_TAIL {ETA_TAIL:.2f}, Multhopp k2-k1 0.90",
     "twin-boom pusher handbook values; layer 2 corrects them; ETA_TAIL in the slipstream is R-LOFT-6."),
    ("REC_BAY_X_AFT_TE 0.12 m, turret-well clearance 0.02 m",
     "layout figures from `loft`'s drawing; `loft` re-draws them on this aircraft."),
    ("FIELD_ELEV_DESIGN 500 m, FIELD_ELEV_MAX 1,500 m, DT_HOT +35 K, DT_COLD -55 K",
     "the envelope corners; the pages give the AGL/MSL band, not a design field."),
]


def main():
    geometry_report()
    pack_report()
    volume_report()
    drag_report()
    wb_report()
    sizing_report()
    sensitivity_report()
    propulsion_report()
    performance_report()
    orphan_report()
    selfcheck()
    print()
    print("=" * 78)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 78)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    print("=" * 78)
    print("NOT IN THIS LAYER — the next one")
    print("=" * 78)
    for x in ("V-n diagram and limit/ultimate load cases at the derived cruise speed",
              "Schrenk lift distribution, spar shear/moment/deflection, cap sizing",
              "wing-root joint, boom attachments, catapult shoe, pack crash retention",
              "neutral point with a computed downwash, static margin, derivatives, control authority",
              "flutter and divergence on a 6+ m span",
              "parachute and airbag sizing against the gimbal's landing load",
              "the propeller map, the motor's measured losses, the pack's cold capacity",
              "the sensor geometry: GSD, NIIRS, coverage, the MWIR focal length the ID role needs",
              "the cold-soak and hot-day thermal cases: pack heater energy, ESC and cryocooler"):
        print(f"  - {x}")


if __name__ == "__main__":
    main()
