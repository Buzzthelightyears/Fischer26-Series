#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — THE CELL MEASUREMENT: WHAT TO TEST, HOW, AND WHAT EACH NUMBER MOVES, LAYER 3 (`cell`)
=====================================================================================================

Port of the 26E's revision-11 `fischer26e_cell.py` (HANDOVER 2026-11-02: "same cell on the
target — the test matrix is the same tests; only the acceptance numbers re-derive"). The
26E-LE flies the 26E's frozen pack cell (pd.BASELINE_CELL, a silicon-anode 21700 at an
announced 372 Wh/kg, quote-only, with no published -40 C rating). The whole energy book of
this package rests on it, and it has not been measured. The aircraft's station depends on
it more sharply than the 26E's did: the composed aircraft is already under the 3.42 h page
floor (R-mass-LE-5), so the energy the measurement must confirm is the energy the aircraft
does not have to spare. This module cannot measure anything. It turns the package's own
numbers into the measurement: the current and temperature profile the cell must deliver on
THIS aircraft, the test matrix with an acceptance number for every test derived from the
26E-LE's mission, the fade budget, the sensitivity, the sample and the mapping from each
measured quantity to the symbol in `pd`, `env`, `sys` and `ops` it replaces. The companion
`cell_bench_reduce.py` reads the bench's CSV and prints those symbols.

WHAT THIS IS
------------
* 1. The chain from the announcement to the flown energy: 372 Wh/kg x cell fraction x
  depth of discharge / (1 + reserve), every factor with its owner, and what the 26E-LE's
  mission needs of it.
* 2. The cell's duty in the sortie: current per cell and temperature by phase on the
  COMPOSED pack (21P, not the 26E's 20P), the pulse profile the cycler must replay.
* 3. The test matrix: twelve tests, each with purpose, conditions, the quantities read
  and an acceptance number from THIS package.
* 4. The fade budget: the design margin is also the only allowance for capacity fade,
  and on this aircraft the margin is already spent (the station is under the floor), so
  the budget is the smallest in the family.
* 5. Sensitivity: station time on the composed aircraft against the fraction of the
  announced energy the cell delivers.
* 6. Sample, equipment, duration, and the order.
* 7. The mapping: measured quantity -> package symbol -> what moves.

WHAT THIS IS NOT
----------------
Not a measurement and not a datasheet: every acceptance number is derived from THIS
package's mission, and every number about the test itself (sample size, duration, rig) is
an ASSUMED planning figure. Not a cell selection: the fallback is `pd.FALLBACK_CELL`.
Nothing about the RF payload (D7): the burst current the 26E's `cell` superposed came from
its mesh `relay.PEAK`, which the 26E-LE does not model; the node's and the masts' draw
enter only as the station current they add to the pack (`sys`), not as a payload figure.

METHOD AND SOURCES
------------------
pd's pack chain (PACK_CELL_FRAC, DOD_USABLE, RESERVE_FRAC, mission, PACK); env's pack
thermal set-point and cold resistance factor; sys's charge rules; flutter's life in
sorties; the station current from `sys`'s own station load on the composed pack; IEC
62660-1 / UN 38.3 / SAE J2464 named as procedure classes, not clauses.

HANDOVER NOTE (what did not port). The 26E's `cell` imported `relay` for the mesh burst
current (PEAK["I_cell"], BURST_S) and superposed it on the station profile. The 26E-LE has
no `relay`; the node's transmit is a steady station draw booked in `sys`, not a pack burst,
so the burst row of section 2 and test C10's burst column are re-stated as the station
current the composed pack carries, and there is no `relay.PEAK` anywhere in this file.
"""
import math
import fischer26e_pd as pd26e             # layer 0: the frozen cell and the pack chemistry
import fischer26e_env as env26e           # layer 0: the pack set-point, the cold resistance factor, the cell max
import fischer26e_sys as sys26e           # layer 0: V_CELL_CUT_SOFT, the charge rules
import fischer26e_flutter as flutter26e   # layer 0: the airframe life in sorties
import fischer26ele_pd as pd              # layer 1 of THIS package: the composed mission, pack and reserve
import fischer26ele_sd as sd              # layer 2 of THIS package
import fischer26ele_sys as sysm           # layer 3: the station current per cell on the composed pack
import fischer26ele_env as env            # layer 3: the cold-corner delivered energy, the pack set-point
import fischer26ele_ops as ops            # layer 3: the composed pack, the charge case, the sortie energy

# ops charges the composed set as two modules in its adopted turnaround; the set's charge time is the longer leg
_T_CHARGE_SET_S = max(ops.FLEET_ADOPTED['c_main']['t'], ops.FLEET_ADOPTED['c_nose']['t'])

G0 = pd.G0
MTOW = pd.MTOW
S_PER_H = float(sys26e.S_PER_H)      # 3600, from the frozen parent (hygiene: no literal shadow)
S_PER_MIN = 60.0
LISTING_W = 92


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


# ───────────────────────────────────────────── 1. the chain from the announcement to the flown energy
CELL = pd.CELL                                   # the frozen BASELINE_CELL, via layer 1
PACK = pd.PACK                                   # the COMPOSED pack (12S21P, layer 1's statement)
M = pd.MISSION                                   # layer 1's mission at the composed aircraft
WH_CELL_NOM = CELL["Wh"]                          # Wh per cell (announced)
WH_KG_CELL = CELL["Wh_kg"]                        # 372
CELL_FRAC = pd26e.PACK_CELL_FRAC                  # cells / pack mass (the frozen pack build-up)
DOD = pd26e.DOD_USABLE                            # the 3.0 V soft cut
RESERVE = pd.RESERVE_FRAC
WH_KG_USABLE = pd26e.PACK_WH_KG_USABLE            # Wh/kg usable of the pack
WH_KG_FLOWN = WH_KG_USABLE / (1.0 + RESERVE)      # what the mission may spend per kg of pack
E_CLIMB_WH = M["E_climb"]
E_DESC_WH = M["E_desc"]
E_STATION_WH = M["E_station"]                     # layer 1's station energy bookkeeping (superseded by ops for the AIRCRAFT, used here per cell)
E_USE_WH = E_CLIMB_WH + E_STATION_WH + E_DESC_WH  # Wh the mission draws from the pack (reserve untouched)
E_REQ_WH = pd.T_ONSTATION_F7LE * M["P"] + E_CLIMB_WH + E_DESC_WH   # Wh to hold the 3.42 h PAGE FLOOR (reserve not included yet)
#   NOTE: the composed aircraft does NOT hold the floor (R-mass-LE-5); FRAC_AT_REQ below is > 1 at the floor,
#   so the fade budget against the FLOOR is negative. The budget that matters is against the FLOWN station time.
E_REQ_FLOWN_WH = ops.T_STATION_COMPOSED_H * ops.P_STATION_W + E_CLIMB_WH + E_DESC_WH   # Wh to hold the composed station
FRAC_NEEDED_ZERO_MARGIN = E_REQ_FLOWN_WH * (1.0 + RESERVE) / PACK["E_usable"]   # fraction of as-built usable energy at the flown station, zero margin
N_CELLS = PACK["n"]
CHAIN = [
    ("announced cell energy", f"{WH_KG_CELL:.0f} Wh/kg, {WH_CELL_NOM:.2f} Wh per cell", "pd.BASELINE_CELL (manufacturer announcement, ASSUMED)"),
    ("x cell fraction of the pack", f"{CELL_FRAC:.3f}", "pd.PACK_CELL_FRAC (busbars, BMS, film heater, case, keel share)"),
    ("x depth of discharge", f"{DOD:.2f} (cut at {sys26e.V_CELL_CUT_SOFT:.1f} V/cell)", "pd.DOD_USABLE, sys.V_CELL_CUT_SOFT"),
    ("= usable per kg of pack", f"{WH_KG_USABLE:.0f} Wh/kg", "pd.PACK_WH_KG_USABLE"),
    ("/ (1 + reserve)", f"{WH_KG_FLOWN:.0f} Wh/kg flown", "pd.RESERVE_FRAC"),
    ("the composed mission needs", f"{E_REQ_FLOWN_WH:,.0f} of {PACK['E_usable']:,.0f} Wh usable = {FRAC_NEEDED_ZERO_MARGIN:.1%} of the announcement at ZERO margin for the FLOWN station", "ops, pd.MISSION"),
]


# ───────────────────────────────────────────── 2. the cell's duty in the sortie (composed pack, no payload burst)
I_CLIMB_CELL_A = sysm.I_CLIMB_CELL_LE_A          # A per cell in the climb (sys, composed pack)
I_STATION_CELL_A = sysm.I_CRUISE_CELL_LE_A       # A per cell on station (sys, composed pack, EMCON-2 hotel in P_CRUISE_SYS_W)
I_GLIDE_CELL_A = (pd.HOTEL_SILENT_W / pd26e.V_BUS_NOM) / PACK["P"]   # A per cell, hotel only, in the glide
I_RATED_A = CELL["I_cont"]
C_RATE_CLIMB = I_CLIMB_CELL_A / CELL["Ah"]
C_RATE_STATION = I_STATION_CELL_A / CELL["Ah"]
T_PACK_SET_C = env26e.T_SET_PACK_C                # +5 C, the film heater's set-point at the cold corner
T_PACK_HOT_GATE_C = env26e.T_PACK_LAUNCH_GATE_C   # +45 C, the launch gate on the hot day
T_SOAK_C = pd.T_AMB_MIN                           # -40 C ground soak
T_CELL_RATED_MIN_C = CELL["T_min_dis"]            # the announced floor
T_STATION_FLOWN_S = ops.T_STATION_COMPOSED_H * S_PER_H
PROFILE = [
    # (phase, duration s, current A per cell, note)
    ("climb (mean; WOT at the rail is higher)", M["t_climb"], I_CLIMB_CELL_A, f"{C_RATE_CLIMB:.2f} C"),
    ("station (EMCON-2, masts + node steady)", T_STATION_FLOWN_S, I_STATION_CELL_A, f"{C_RATE_STATION:.2f} C; the payload's draw is in the station current, not a pack burst (D7)"),
    ("glide", ops.T_DESC_S, I_GLIDE_CELL_A, "hotel only, silent"),
]
E_PROFILE_WH_CELL = sum(i * t / S_PER_H * CELL["V_nom"] for _p, t, i, _n in PROFILE)   # per cell, over the mission
TEMPS_C = (25.0, T_PACK_SET_C, T_CELL_RATED_MIN_C, T_SOAK_C, T_PACK_HOT_GATE_C)


# ───────────────────────────────────────────── 3. the test matrix (same tests; acceptance numbers re-derived)
N_CELLS_SAMPLE = 30         # cells, from two lots — ASSUMED (enough for a mean and a spread, not a reliability number)
N_LOTS = 2
TESTS = [
    # (id, purpose, cells, conditions, read, acceptance, replaces)
    ("C1", "mass, dimensions, OCV on receipt", N_CELLS_SAMPLE, "as received", "g, mm, V",
     f"{CELL['mass']*1e3:.0f} g +/- 2% (the cell fraction rests on it); no cell outside the lot's 2-sigma", "pd.BASELINE_CELL['mass']; PACK_CELL_FRAC"),
    ("C2", "capacity and energy, standard rate", 10, "+25 C, 0.2 C CC discharge to 2.5 V after a 0.5 C CC-CV charge (IEC 62660-1 class)", "Ah, Wh, Wh/kg",
     f">= {WH_CELL_NOM:.2f} Wh ({WH_KG_CELL:.0f} Wh/kg) as announced; {FRAC_NEEDED_ZERO_MARGIN:.1%} of it is the zero-margin floor for the flown station",
     "pd.BASELINE_CELL['Ah'], ['Wh_kg']"),
    ("C3", "the mission profile", 10, f"+25, {T_PACK_SET_C:+.0f}, {T_CELL_RATED_MIN_C:+.0f} C; the pulse profile of section 2 replayed to the {sys26e.V_CELL_CUT_SOFT:.1f} V soft cut",
     "Wh delivered above the cut, V under the climb current",
     f">= {E_PROFILE_WH_CELL:.2f} Wh above {sys26e.V_CELL_CUT_SOFT:.1f} V at +25 C (the composed mission per cell); at {T_PACK_SET_C:+.0f} C within the cold corner's books (env)",
     "pd.DOD_USABLE (via the knee), env's cold-corner endurance"),
    ("C4", "DC resistance", 10, f"10 s pulses at {I_STATION_CELL_A:.1f} and {I_CLIMB_CELL_A:.1f} A at 50% SOC, +25 / {T_PACK_SET_C:+.0f} / {T_CELL_RATED_MIN_C:+.0f} C", "mOhm",
     f"<= {CELL['R_dc']*1e3:.0f} mOhm at +25 C; <= {env26e.R_COLD_FACTOR:.1f} x that at {T_PACK_SET_C:+.0f} C (env.R_COLD_FACTOR)",
     "pd.BASELINE_CELL['R_dc'], env.R_COLD_FACTOR"),
    ("C5", "OCV-SOC curve and hysteresis", 5, "+25, +5, -20 C; 5% SOC steps, 1 h rest, charge and discharge directions", "V(SOC) both ways",
     "SOC estimator error <= 3% of nominal at recovery (sys's SOC estimator)", "sys SOC estimator (R-SYS-LE)"),
    ("C6", "the lower knee", 10, f"station current from 3.2 V to 2.5 V at +25 and {T_PACK_SET_C:+.0f} C", "Wh between 3.0 and 2.5 V",
     f"the energy stranded below the {sys26e.V_CELL_CUT_SOFT:.1f} V cut; DOD_USABLE {DOD:.2f} is re-set to the measured knee", "pd.DOD_USABLE, pd.CELL_V_CUT"),
    ("C7", "charge acceptance", 10, f"0.5 C CC-CV at {sys26e.T_CHARGE_MIN_C:+.0f}, +25, {T_PACK_HOT_GATE_C:+.0f} C; 0.2 C at {sys26e.T_CHARGE_MIN_C:+.0f} C", "time to full, Ah accepted, lithium-plating sign",
     f"full charge in ops's {_T_CHARGE_SET_S/S_PER_H:.1f} h at +25 C (composed set); no plating sign at {sys26e.T_CHARGE_MIN_C:+.0f} C or the inhibit moves up",
     "sys.CHARGE_C_MAX, sys.T_CHARGE_MIN_C, ops charge"),
    ("C8", "cycle life at the mission", 10, "the C3 profile at +25 C, charged at 0.5 C, repeated; capacity check every 25 cycles", "Wh vs cycle",
     "see section 4: cycles to the fade budget; the airframe's life is the fleet's sortie count", "pd's margin; the pack count in ops"),
    ("C9", "cold soak and warm-up", 5, f"{T_SOAK_C:+.0f} C soak 8 h, then env's film-heater warm-up to {T_PACK_SET_C:+.0f} C, then C3 at {T_PACK_SET_C:+.0f} C", "Wh after the soak",
     "within 3% of C3 at +5 C without the soak (no permanent loss from the soak)", "env section 2 (cold corner)"),
    ("C10", "rate at the station current", 5, f"{I_RATED_A:.0f} A continuous at +25 and {T_CELL_RATED_MIN_C:+.0f} C; the station current {I_STATION_CELL_A:.1f} A held to the cut", "V, surface T",
     f"holds {I_RATED_A:.0f} A to the cut at +25 C with surface T <= +60 C (ASSUMED limit); the station current's sag inside the 12 V bus window",
     "pd.BASELINE_CELL['I_cont']; the composed station current (sys)"),
    ("C11", "storage and self-discharge", 5, f"{ops.ops26e.SOC_STORE:.0%} SOC, +25 C and {T_PACK_HOT_GATE_C:+.0f} C, 30 days", "OCV drift, Wh after", "<= 3% per month (ASSUMED class figure)", "ops storage rule"),
    ("C12", "safety and propagation", 1 + 3, "one 1S21P module (the composed nose+main strings): nail penetration on one cell (UN 38.3 / SAE J2464 class); overcharge; external short on single cells",
     "propagation yes/no, vent gas volume, peak T", "no cell-to-cell propagation in the module; vent sized for the gas (sys/ops hazards)", "sys R-SYS-LE, ops hazards"),
]
N_CELLS_TESTS = sum(t[2] for t in TESTS[1:]) + 20      # C1 non-destructive on all; C12 consumes a module (~20) + 3


# ───────────────────────────────────────────── 4. the fade budget — there is none against the floor
# The composed aircraft's station (ops.T_STATION_COMPOSED_H, mass's trimmed figure at EMCON-2) is what the cell
# delivers at f = 1 (full announced energy). To stay consistent with mass, the usable energy is ANCHORED so that
# t_station_at(1.0) reproduces the composed station exactly; a delivery f < 1 scales the usable energy by f.
E_NET_FLOWN_WH = ops.T_STATION_COMPOSED_H * ops.P_STATION_W + E_CLIMB_WH + E_DESC_WH   # Wh the composed sortie consumes net of reserve
E_USABLE_EFF_WH = E_NET_FLOWN_WH * (1.0 + RESERVE)   # the usable energy that yields the composed station at f = 1


def t_station_at(frac):
    """Station time (h) if the cell delivers a fraction `frac` of the announced energy, on the composed
    aircraft (anchored so frac = 1 reproduces ops.T_STATION_COMPOSED_H)."""
    return (frac * E_USABLE_EFF_WH / (1.0 + RESERVE) - E_CLIMB_WH - E_DESC_WH) / ops.P_STATION_W


T_DESIGN_H = t_station_at(1.0)                   # == ops.T_STATION_COMPOSED_H by construction
# the fraction of the announced energy the 3.42 h PAGE FLOOR would need (it needs MORE than the aircraft carries:
# the composed station is already under the floor, R-mass-LE-5):
FRAC_AT_FLOOR = (pd.T_ONSTATION_F7LE * ops.P_STATION_W + E_CLIMB_WH + E_DESC_WH) / E_NET_FLOWN_WH
FADE_BUDGET_FLOOR = 1.0 - FRAC_AT_FLOOR          # NEGATIVE: the deficit against the page floor at full delivery
FLOOR_DEFICIT_MIN = (pd.T_ONSTATION_F7LE - ops.T_STATION_COMPOSED_H) * 60.0   # min the composed station is under the floor
FADE_PER_CYCLE_CLASS = 0.0003                    # per cycle, a good Si-anode cell at 85% DoD — ASSUMED class figure (0.02-0.05%/cycle)
# There is no positive fade budget against the requirement (the floor is unmet at f = 1), so the life test is run to
# an ASSUMED capacity-fade target, and every cycle of fade below f = 1 drops the composed station further (section 5).
LIFE_TEST_FADE_TARGET = 0.20                     # fraction of capacity, the C8 life test's end point — ASSUMED planning target
CYCLES_TO_LIFE_TARGET = LIFE_TEST_FADE_TARGET / FADE_PER_CYCLE_CLASS
SORTIES_LIFE = flutter26e.N_SORTIES_LIFE
PACKS_PER_AIRFRAME_LIFE = SORTIES_LIFE / CYCLES_TO_LIFE_TARGET
# the cold corner is shorter still (env), so the deficit against the floor is larger there
T_COLD_FLOWN_H = env.T_COLD_HEATED["t"]          # h, the cold-corner station with the environment charged (env)
FLOOR_DEFICIT_COLD_MIN = (pd.T_ONSTATION_F7LE - T_COLD_FLOWN_H) * 60.0


# ───────────────────────────────────────────── 5. sensitivity: what each percent of delivery costs
FRACS = (1.00, 0.97, 0.95, 0.90, 0.85, 0.80)
SENS = [(f, t_station_at(f), (t_station_at(f) - ops.T_STATION_COMPOSED_H) * S_PER_MIN) for f in FRACS]


# ───────────────────────────────────────────── 6. sample, equipment, duration, order
EQUIPMENT = [
    ("cell cycler, 8+ channels, 0-20 A, 0-5 V, 1 ms pulse timing", "C2-C8, C10"),
    ("thermal chamber -45..+60 C with cell fixtures and surface thermocouples", "C3, C4, C7, C9, C10, C11"),
    ("precision balance 0.01 g, calipers", "C1"),
    ("nail-penetration rig, overcharge supply, short-circuit contactor, gas-volume capture, in a bunker", "C12"),
    ("a 1S21P test module built to the composed pack's busbar and film-heater design", "C12, and the pack-level ATP later"),
]
T_SCREEN_DAYS = 14          # days, C1-C7 + C9-C11 on the first lot — ASSUMED planning figure
T_LIFE_DAYS = CYCLES_TO_LIFE_TARGET * (M["t_climb"] + T_STATION_FLOWN_S + ops.T_DESC_S + _T_CHARGE_SET_S) / S_PER_H / 24.0
COST_EUR = 12000.0          # EUR, 30 cells + a module + chamber time, no equipment purchase — ASSUMED planning figure


# ───────────────────────────────────────────── 7. the mapping
MAPPING = [
    ("C1 mass g", "pd.BASELINE_CELL['mass'] -> PACK_CELL_FRAC via the pack build-up", "Wh/kg usable, MTOW through the composed statement (mass)"),
    ("C2 Wh, Wh/kg", "pd.BASELINE_CELL['Ah'], ['Wh_kg']", "the composed pack's usable energy: the station time and the floor"),
    ("C3 Wh above 3.0 V at +5 / -20 C", "env's cold-corner endurance; the pack set-point", "the arctic corner (env)"),
    ("C4 mOhm at +25 / +5 / -20", "pd.BASELINE_CELL['R_dc'], env.R_COLD_FACTOR", "I^2R on station, the climb sag"),
    ("C5 OCV(SOC)", "the SOC estimator (sys)", "the low-battery and critical thresholds the 26E-LE ardu will carry (modes)"),
    ("C6 knee Wh", "pd.DOD_USABLE (and CELL_V_CUT if the knee is above 3.0 V)", "usable energy: 0.85 moves"),
    ("C7 charge time, plating floor", "sys.CHARGE_C_MAX, sys.T_CHARGE_MIN_C", "ops's pack set and charger count"),
    ("C8 fade per cycle", "the fade budget of section 4", "packs per airframe life, the margin policy"),
    ("C9 post-soak Wh", "env section 2's soak model", "the -40 C corner"),
    ("C10 rating, station sag", "pd.BASELINE_CELL['I_cont']", "the climb current, the station current on the composed pack"),
    ("C11 self-discharge", "ops storage rule", "pack logistics"),
    ("C12 propagation", "sys/ops hazards", "the FHA, the nose and main pack vents"),
]


REQUIREMENTS = [
    ("R-CELL-LE-1", "programme", f"Run C1-C7 and C9-C11 on {N_CELLS_SAMPLE} cells from {N_LOTS} lots within {T_SCREEN_DAYS} days of "
                                 "receipt (the screen); no aircraft number is quoted as measured before C2 and C3 are in `pd` through "
                                 "cell_bench_reduce.py."),
    ("R-CELL-LE-2", "programme", f"Acceptance of the cell: C2 >= {WH_CELL_NOM:.2f} Wh and C3 >= {E_PROFILE_WH_CELL:.2f} Wh above "
                                 f"{sys26e.V_CELL_CUT_SOFT:.1f} V at +25 C on the lot mean; a lot mean below {FRAC_NEEDED_ZERO_MARGIN:.1%} of "
                                 f"the announcement does not even hold the composed {ops.T_STATION_COMPOSED_H:.2f} h, which is already "
                                 f"{(pd.T_ONSTATION_F7LE - ops.T_STATION_COMPOSED_H)*S_PER_MIN:.0f} min under the {pd.T_ONSTATION_F7LE:.2f} h page floor "
                                 "(R-mass-LE-5). There is no fade budget against the floor on this aircraft (section 4)."),
    ("R-CELL-LE-3", "programme", f"There is no fade budget against the page floor: the composed station ({ops.T_STATION_COMPOSED_H:.2f} h) is "
                                 f"{FLOOR_DEFICIT_MIN:.0f} min under the {pd.T_ONSTATION_F7LE:.2f} h floor at FULL delivery ({FADE_BUDGET_FLOOR:+.1%} of "
                                 f"energy, {FLOOR_DEFICIT_COLD_MIN:+.0f} min against the floor at the arctic corner (sign: cold air can help or hurt, env). Run C8 to an ASSUMED {LIFE_TEST_FADE_TARGET:.0%} "
                                 f"capacity fade ({CYCLES_TO_LIFE_TARGET:.0f} cycles at the ASSUMED {FADE_PER_CYCLE_CLASS:.2%}/cycle, "
                                 f"{PACKS_PER_AIRFRAME_LIFE:.1f} packs per {SORTIES_LIFE:.0f}-sortie life) and report the station lost per cycle: any "
                                 "fade drops the station below the accepted deviation from cycle one."),
    ("R-CELL-LE-4", "programme", "C12 on a 1S21P module built to the composed pack's design (the main and nose strings), not on a bare cell: "
                                 "propagation is a module property (sys/ops hazards)."),
    ("R-CELL-LE-5", "pd/env/sys", "Every measured quantity enters the package only through cell_bench_reduce.py's printed symbols (section 7), "
                                  "then the composed statement (mass) and the pd chain are re-run and the claims re-pinned; no measured number "
                                  "is typed into prose."),
]

ASSUMPTIONS = [
    (f"N_CELLS_SAMPLE {N_CELLS_SAMPLE} from {N_LOTS} lots", "a mean and a spread, not a reliability demonstration"),
    (f"FADE_PER_CYCLE_CLASS {FADE_PER_CYCLE_CLASS:.2%}/cycle", "Si-anode class figure; C8 replaces it"),
    (f"T_SCREEN_DAYS {T_SCREEN_DAYS}, COST_EUR {COST_EUR:,.0f}", "planning figures"),
    ("surface temperature limit +60 C, self-discharge 3%/month", "test-profile choices"),
    ("IEC 62660-1 / UN 38.3 / SAE J2464 as procedure classes", "named for the method, not cited by clause"),
    ("the glide current is the silent hotel on the composed pack", "the glide is flown with the payload keyed off (modes)"),
]


def report():
    _hdr("0. SUMMARY — the measurement the package is waiting for")
    _wrap(f"The composed aircraft holds {ops.T_STATION_COMPOSED_H:.2f} h on an announced {WH_KG_CELL:.0f} Wh/kg cell that becomes "
          f"{WH_KG_USABLE:.0f} Wh/kg usable and {WH_KG_FLOWN:.0f} Wh/kg flown; the mission needs {FRAC_NEEDED_ZERO_MARGIN:.1%} of the "
          f"announcement at zero margin just to hold THAT, and the aircraft is already "
          f"{(pd.T_ONSTATION_F7LE - ops.T_STATION_COMPOSED_H)*S_PER_MIN:.0f} min under the {pd.T_ONSTATION_F7LE:.2f} h page floor "
          f"(R-mass-LE-5): {FLOOR_DEFICIT_MIN:.0f} min under the floor at full delivery, a {FADE_BUDGET_FLOOR:+.1%} energy deficit the cell cannot make up by fading — "
          f"so the fade budget against the requirement is NEGATIVE and every cycle of fade only widens it. "
          f"Twelve tests on {N_CELLS_SAMPLE} cells from {N_LOTS} lots replace every cell number in `pd`, `env`, `sys` and `ops`: a "
          f"{T_SCREEN_DAYS}-day screen (C1-C7, C9-C11) answers whether the cell exists, the life test (C8) takes about "
          f"{T_LIFE_DAYS:.0f} days at the mission profile and answers how many packs an airframe life costs. At 90% of the "
          f"announcement the composed station is {t_station_at(0.90):.2f} h; at 80% it is {t_station_at(0.80):.2f} h. The companion "
          "cell_bench_reduce.py turns the bench's CSV into the package's symbols.")

    _hdr("1. FROM THE ANNOUNCEMENT TO THE FLOWN ENERGY")
    for a, b, c in CHAIN:
        print(f"  {a:40s}{b:56s}")
        print(f"  {'':40s}  ({c})")

    _hdr("2. THE CELL'S DUTY IN THE SORTIE (the profile the cycler replays; composed pack, no payload burst)")
    print(f"  {'phase':44s}{'s':>8s}{'A/cell':>9s}  note")
    for ph, t, i, note in PROFILE:
        print(f"  {ph:44s}{t:8.0f}{i:9.2f}  {note}")
    print(f"  per cell: {E_PROFILE_WH_CELL:.2f} Wh over the mission (climb + station + glide), of {WH_CELL_NOM:.2f} announced; "
          f"rated {I_RATED_A:.0f} A continuous (the climb is {C_RATE_CLIMB:.2f} C, the station {C_RATE_STATION:.2f} C)")
    print(f"  temperatures: +25 C (datasheet), {T_PACK_SET_C:+.0f} C (the film heater's set-point, env), "
          f"{T_CELL_RATED_MIN_C:+.0f} C (the announced floor), {T_SOAK_C:+.0f} C soak, {T_PACK_HOT_GATE_C:+.0f} C (the hot-day launch gate)")

    _hdr("3. THE TEST MATRIX")
    for tid, purpose, n, cond, read, acc, repl in TESTS:
        _wrap(f"{tid} {purpose} [{n} cells]: {cond}. READ: {read}. ACCEPT: {acc}. REPLACES: {repl}.")
    print(f"  cells consumed by the destructive tests and the module: about {N_CELLS_TESTS}; order {N_CELLS_SAMPLE + 20} from {N_LOTS} lots (ASSUMED)")

    _hdr("4. THE FADE BUDGET — the margin is already spent")
    print(f"  station at 100% delivery {T_DESIGN_H:.3f} h (= the composed aircraft's, ops); the {pd.T_ONSTATION_F7LE:.2f} h PAGE FLOOR "
          f"would need {FRAC_AT_FLOOR:.1%} of the announced energy the pack carries -> MORE than it has")
    print(f"  so the fade budget against the floor is {FADE_BUDGET_FLOOR:+.1%}: the floor is NOT met at full delivery (R-mass-LE-5), "
          f"the composed station is {FLOOR_DEFICIT_MIN:.0f} min short ({FLOOR_DEFICIT_COLD_MIN:+.0f} min against the floor at the arctic corner)")
    print(f"  the C8 life test runs to an ASSUMED {LIFE_TEST_FADE_TARGET:.0%} capacity fade ({CYCLES_TO_LIFE_TARGET:.0f} cycles at the "
          f"ASSUMED {FADE_PER_CYCLE_CLASS:.2%}/cycle, {PACKS_PER_AIRFRAME_LIFE:.1f} packs per {SORTIES_LIFE:.0f}-sortie airframe); ops's pack sets are rotation, not life")
    _wrap("This is the finding, sharper than the 26E's: the 26E had a 3.0% fade budget against its requirement; the 26E-LE has "
          "NONE, because the composed aircraft is already under the page floor at the cell's full announced energy (the node and "
          "the three forward strings cost the station time, mass). Any capacity fade drops the station below the accepted "
          "deviation from cycle one. The only ways up are a better cell (C2 must first confirm the announcement) or more energy "
          "the launcher ceiling will not take (section 5). C8 gives the station lost per cycle.")

    _hdr("5. SENSITIVITY — the fraction of the announcement the cell delivers")
    print(f"  {'delivered':>10s}{'station h (composed)':>22s}{'vs composed min':>18s}")
    for f, t, dmin in SENS:
        print(f"  {f:10.0%}{t:22.3f}{dmin:18.1f}")
    _wrap("Re-sizing the aircraft for a weaker cell (the 26E's section-5 column) is not open to the 26E-LE: the launcher ceiling and "
          "the frozen frame fix the mass, so a weaker cell is a shorter station, not a bigger aircraft. The column above is the "
          "composed aircraft's station at each delivery, nothing re-sized.")

    _hdr("6. SAMPLE, EQUIPMENT, DURATION, ORDER")
    for eq, use in EQUIPMENT:
        print(f"  * {eq}  [{use}]")
    print(f"  screen C1-C7, C9-C11: {T_SCREEN_DAYS} days; life C8: {T_LIFE_DAYS:.0f} days ({CYCLES_TO_LIFE_TARGET:.0f} cycles of "
          f"{(M['t_climb'] + T_STATION_FLOWN_S + ops.T_DESC_S + _T_CHARGE_SET_S)/S_PER_H:.1f} h); C12 after C2 passes; "
          f"cost about EUR {COST_EUR:,.0f} without equipment (ASSUMED)")
    _wrap("Order: C1 and C2 first (two days: does the cell exist at the announced energy); C3 and C4 at +25 C (does it deliver the "
          "composed mission profile); then the cold set (+5, -20, the soak); then charge, storage and the module. C8 starts the day "
          "C3 passes and runs in the background of everything else.")

    _hdr("7. THE MAPPING — measured quantity -> package symbol -> what moves")
    for q, sym, moves in MAPPING:
        print(f"  {q:36s}-> {sym}")
        print(f"  {'':36s}   moves: {moves}")

    _hdr("DELTA AGAINST THE 26E")
    print(f"  the cell is the 26E's, frozen: {WH_KG_CELL:.0f} Wh/kg, {CELL['mass']*1e3:.0f} g, {CELL['Ah']:.1f} Ah, "
          f"R_dc {CELL['R_dc']*1e3:.0f} mOhm — the test matrix is the 26E's. What re-derives is the acceptance:")
    print(f"  {'quantity':44s}{'what moves':>14s}")
    print(f"  {'pack strings (composed)':44s}{'12S' + str(PACK['P']) + 'P':>14s}  (the 26E flies 12S20P; the node forced 21P, mass)")
    print(f"  {'station current per cell (A)':44s}{I_STATION_CELL_A:14.3f}  (the composed pack and the EMCON-2 hotel, sys)")
    print(f"  {'mission per cell (Wh)':44s}{E_PROFILE_WH_CELL:14.3f}  (the composed station time)")
    print(f"  {'fade budget vs the page floor':44s}{FADE_BUDGET_FLOOR:14.1%}  (NEGATIVE: the 26E had +3.0%; the LE starts under the floor)")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(CELL is pd26e.BASELINE_CELL, "the cell is the frozen BASELINE_CELL")
    ok(abs(WH_KG_USABLE - WH_KG_CELL * CELL_FRAC * DOD) < 1e-9, "the chain reproduces pd's usable Wh/kg")
    ok(0.5 < FRAC_NEEDED_ZERO_MARGIN < 1.0, "the composed mission needs most of the announcement and not all of it")
    ok(abs(t_station_at(1.0) - ops.T_STATION_COMPOSED_H) < 1e-9, "t(1.0) reproduces the composed station (anchored)")
    ok(FRAC_AT_FLOOR > 1.0, "the page floor needs more than the pack carries (R-mass-LE-5)")
    ok(FADE_BUDGET_FLOOR < 0.0, "there is NO fade budget against the page floor")
    ok(FLOOR_DEFICIT_MIN > 0.0, "the composed station is under the page floor at full delivery (R-mass-LE-5)")
    ok(I_GLIDE_CELL_A < I_STATION_CELL_A < I_CLIMB_CELL_A, "currents ordered")
    ok(I_CLIMB_CELL_A < I_RATED_A, "the climb current is inside the cell rating")
    ok(E_PROFILE_WH_CELL < WH_CELL_NOM, "the mission per cell is inside the announced energy")
    ok(all(a[1] > b[1] for a, b in zip(SENS, SENS[1:])), "station falls with delivery")
    ok(abs(SENS[0][2]) < 1e-6, "at 100% delivery the station is the composed one (zero delta)")
    ok(len(set(t[0] for t in TESTS)) == len(TESTS) == 12, "twelve tests, unique ids")
    ok(not any("relay" in (t[3] + t[5] + t[6]).lower() for t in TESTS), "no mesh/relay burst in the matrix (D7)")
    ok(CYCLES_TO_LIFE_TARGET > 0 and T_LIFE_DAYS > T_SCREEN_DAYS, "the life test exists and is the long one")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E-LE — LAYER 3 `cell`: THE CELL MEASUREMENT (port of the 26E's revision 11)")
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
