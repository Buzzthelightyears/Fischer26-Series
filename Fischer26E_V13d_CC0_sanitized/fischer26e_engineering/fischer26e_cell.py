#!/usr/bin/env python3
"""
Fischer 26E — THE CELL MEASUREMENT: WHAT TO TEST, HOW, AND WHAT EACH NUMBER MOVES, LAYER 3 (`cell`)
==================================================================================================

Revision 11 (operator, 2026-11-02: "it needs to be measured"). The whole energy book of
this package rests on a cell nobody has measured: a silicon-anode 21700 at an announced
372 Wh/kg, quote-only, with no published -40 C rating (pd.BASELINE_CELL, R-PD-CELL). The
aircraft holds 1.5 h by 5.7 min on it; on the cited fallback cell (Molicel P45B) the same
mission closes only at 129 kg. This module cannot measure anything. What it does is turn
the package's own numbers into the measurement: the current and temperature profile the
cell must deliver, the test matrix with an acceptance number for every test derived from
the mission, the sample and the equipment, the duration, and the mapping from each
measured quantity to the symbol in `pd`, `env`, `sys` and `ops` it replaces. The companion
`cell_bench_reduce.py` reads the bench's CSV and prints those symbols, so the measurement
enters the package as numbers, not as a re-typing.

WHAT THIS IS
------------
* 1. The chain from the announcement to the flown energy: 372 Wh/kg x cell fraction x
  depth of discharge / (1 + reserve), every factor with its owner, and what the mission
  needs of it.
* 2. The cell's duty in the sortie: current per cell and temperature by phase, the pulse
  profile the cycler must replay (climb, station, the relay burst, the glide), the cold
  soak and the warm-up.
* 3. The test matrix: twelve tests, each with purpose, conditions, the quantities read and
  an acceptance number from the package.
* 4. The fade budget: the 5% design margin is also the only allowance for capacity fade,
  which makes the cycle-life requirement a hard number and a short one.
* 5. Sensitivity: station time on the frozen aircraft and the re-sized aircraft against
  the fraction of the announced energy the cell delivers.
* 6. Sample, equipment, duration, and the order (a 2-week screen before the 4-month life
  test).
* 7. The mapping: measured quantity -> package symbol -> what moves.

WHAT THIS IS NOT
----------------
Not a measurement and not a datasheet: every acceptance number is derived from the
package's mission, and every number about the test itself (sample size, duration, rig)
is an ASSUMED planning figure. Not a cell selection: the fallback is `pd.FALLBACK_CELL`.

METHOD AND SOURCES
------------------
pd's pack chain (PACK_CELL_FRAC, DOD_USABLE, RESERVE_FRAC, mission_energy, size_design);
env's pack thermal set-point and cold resistance factor; sys's charge rules and burst;
flutter's 1,000-sortie life; IEC 62660-1 / UN 38.3 style procedures named where a
standard exists (procedure classes, not clauses).
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_env as env
import fischer26e_relay as relay
import fischer26e_flutter as flutter
import fischer26e_ops as ops

G0 = pd.G0
MTOW = pd.MTOW
S_PER_H = 3600.0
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
CELL = pd.BASELINE_CELL
PACK = pd.PACK
M = pd.MISSION
WH_CELL_NOM = CELL["Wh"]                          # 23.04 Wh, 6.4 Ah x 3.6 V (announced)
WH_KG_CELL = CELL["Wh_kg"]                        # 372
CELL_FRAC = pd.PACK_CELL_FRAC                     # 0.869: cells / pack mass
DOD = pd.DOD_USABLE                               # 0.85: the 3.0 V soft cut
RESERVE = pd.RESERVE_FRAC                         # 0.10
WH_KG_USABLE = pd.PACK_WH_KG_USABLE               # 274
WH_KG_FLOWN = WH_KG_USABLE / (1.0 + RESERVE)      # what the mission may spend per kg of pack
E_REQ_WH = M["E_req"]                             # Wh the mission needs of the pack (reserve included) at 1.5 h
E_USE_WH = M["E_use"]
FRAC_NEEDED_ZERO_MARGIN = E_REQ_WH / PACK["E_usable"]   # the fraction of the as-built usable energy that just holds 1.5 h
N_CELLS = PACK["n"]
CHAIN = [
    ("announced cell energy", f"{WH_KG_CELL:.0f} Wh/kg, {WH_CELL_NOM:.2f} Wh per cell", "pd.BASELINE_CELL (manufacturer announcement, ASSUMED)"),
    ("x cell fraction of the pack", f"{CELL_FRAC:.3f}", "pd.PACK_CELL_FRAC (busbars, BMS, film heater, case, keel share)"),
    ("x depth of discharge", f"{DOD:.2f} (cut at {sysm.V_CELL_CUT_SOFT:.1f} V/cell)", "pd.DOD_USABLE, sys.V_CELL_CUT_SOFT"),
    ("= usable per kg of pack", f"{WH_KG_USABLE:.0f} Wh/kg", "pd.PACK_WH_KG_USABLE"),
    ("/ (1 + reserve)", f"{WH_KG_FLOWN:.0f} Wh/kg flown", "pd.RESERVE_FRAC"),
    ("the mission needs", f"{E_REQ_WH:,.0f} of {PACK['E_usable']:,.0f} Wh usable = {FRAC_NEEDED_ZERO_MARGIN:.1%} of the announcement at ZERO margin", "pd.MISSION"),
]


# ───────────────────────────────────────────── 2. the cell's duty in the sortie
I_CLIMB_CELL_A = M["E_climb"] / (M["t_climb"] / S_PER_H) / pd.V_BUS_NOM / PACK["P"]    # mean over the climb
I_STATION_CELL_A = M["P"] / pd.V_BUS_NOM / PACK["P"]
I_GLIDE_CELL_A = pd.HOTEL_W / pd.V_BUS_NOM / PACK["P"]
I_BURST_CELL_A = relay.PEAK["I_cell"]
I_RATED_A = CELL["I_cont"]
C_RATE_CLIMB = I_CLIMB_CELL_A / CELL["Ah"]
C_RATE_STATION = I_STATION_CELL_A / CELL["Ah"]
T_PACK_SET_C = env.T_SET_PACK_C                   # +5 C, the film heater's set-point at the cold corner
T_PACK_HOT_GATE_C = env.T_PACK_LAUNCH_GATE_C      # +45 C, the launch gate on the hot day
T_SOAK_C = pd.T_AMB_MIN                           # -40 C ground soak
T_CELL_RATED_MIN_C = CELL["T_min_dis"]            # -20 C, the announced floor
PROFILE = [
    # (phase, duration s, current A per cell, note)
    ("climb (mean; WOT at the rail is higher)", M["t_climb"], I_CLIMB_CELL_A, f"{C_RATE_CLIMB:.2f} C"),
    ("station", pd.T_ONSTATION_REQ * S_PER_H, I_STATION_CELL_A, f"{C_RATE_STATION:.2f} C, with the burst below superposed every 10 min (ASSUMED cadence)"),
    ("relay burst", relay.BURST_S, I_BURST_CELL_A, "sys/relay peak case, superposed on the station"),
    ("glide", M["t_desc"], I_GLIDE_CELL_A, "hotel only"),
]
E_PROFILE_WH_CELL = sum(i * t / S_PER_H * CELL["V_nom"] for _p, t, i, _n in PROFILE[:2] + PROFILE[3:])   # per cell, without the bursts
TEMPS_C = (25.0, T_PACK_SET_C, T_CELL_RATED_MIN_C, T_SOAK_C, T_PACK_HOT_GATE_C)


# ───────────────────────────────────────────── 3. the test matrix
N_CELLS_SAMPLE = 30         # cells, from two lots — ASSUMED (enough for a mean and a spread, not a reliability number)
N_LOTS = 2
TESTS = [
    # (id, purpose, cells, conditions, read, acceptance, replaces)
    ("C1", "mass, dimensions, OCV on receipt", N_CELLS_SAMPLE, "as received", "g, mm, V",
     f"{CELL['mass']*1e3:.0f} g +/- 2% (the cell fraction rests on it); no cell outside the lot's 2-sigma", "pd.BASELINE_CELL['mass']; PACK_CELL_FRAC"),
    ("C2", "capacity and energy, standard rate", 10, "+25 C, 0.2 C CC discharge to 2.5 V after a 0.5 C CC-CV charge (IEC 62660-1 class)", "Ah, Wh, Wh/kg",
     f">= {WH_CELL_NOM:.2f} Wh ({WH_KG_CELL:.0f} Wh/kg) as announced; {FRAC_NEEDED_ZERO_MARGIN:.1%} of it is the zero-margin floor",
     "pd.BASELINE_CELL['Ah'], ['Wh_kg']"),
    ("C3", "the mission profile", 10, f"+25, {T_PACK_SET_C:+.0f}, {T_CELL_RATED_MIN_C:+.0f} C; the pulse profile of section 2 replayed to the {sysm.V_CELL_CUT_SOFT:.1f} V soft cut",
     "Wh delivered above the cut, V under the climb current, V sag in the burst",
     f">= {E_PROFILE_WH_CELL:.2f} Wh above {sysm.V_CELL_CUT_SOFT:.1f} V at +25 C (the mission per cell); at {T_PACK_SET_C:+.0f} C within the cold corner's books (env)",
     "pd.DOD_USABLE (via the knee), env's cold-corner endurance"),
    ("C4", "DC resistance", 10, f"10 s pulses at {I_STATION_CELL_A:.1f} and {I_CLIMB_CELL_A:.1f} A at 50% SOC, +25 / {T_PACK_SET_C:+.0f} / {T_CELL_RATED_MIN_C:+.0f} C", "mOhm",
     f"<= {CELL['R_dc']*1e3:.0f} mOhm at +25 C; <= {env.R_COLD_FACTOR:.1f} x that at {T_PACK_SET_C:+.0f} C (env.R_COLD_FACTOR)",
     "pd.BASELINE_CELL['R_dc'], env.R_COLD_FACTOR"),
    ("C5", "OCV-SOC curve and hysteresis", 5, "+25, +5, -20 C; 5% SOC steps, 1 h rest, charge and discharge directions", "V(SOC) both ways",
     "SOC estimator error <= 3% of nominal at recovery (R-SYS-5)", "sys SOC estimator (R-SYS-5)"),
    ("C6", "the lower knee", 10, f"station current from 3.2 V to 2.5 V at +25 and {T_PACK_SET_C:+.0f} C", "Wh between 3.0 and 2.5 V",
     f"the energy stranded below the {sysm.V_CELL_CUT_SOFT:.1f} V cut; DOD_USABLE {DOD:.2f} is re-set to the measured knee", "pd.DOD_USABLE, pd.CELL_V_CUT"),
    ("C7", "charge acceptance", 10, f"0.5 C CC-CV at {sysm.T_CHARGE_MIN_C:+.0f}, +25, {T_PACK_HOT_GATE_C:+.0f} C; 0.2 C at {sysm.T_CHARGE_MIN_C:+.0f} C", "time to full, Ah accepted, lithium-plating sign (voltage relaxation)",
     f"full charge in ops's {ops.CHG['t']/S_PER_H:.1f} h at +25 C; no plating sign at {sysm.T_CHARGE_MIN_C:+.0f} C or the inhibit moves up (R-SYS-6)",
     "sys.CHARGE_C_MAX, sys.T_CHARGE_MIN_C, ops.CHG"),
    ("C8", "cycle life at the mission", 10, "the C3 profile at +25 C, charged at 0.5 C, repeated; capacity check every 25 cycles", "Wh vs cycle",
     "see section 4: cycles to the fade budget; the airframe's life is 1,000 sorties", "pd's margin; the pack count in ops"),
    ("C9", "cold soak and warm-up", 5, f"{T_SOAK_C:+.0f} C soak 8 h, then env's film-heater warm-up to {T_PACK_SET_C:+.0f} C, then C3 at {T_PACK_SET_C:+.0f} C", "Wh after the soak",
     "within 3% of C3 at +5 C without the soak (no permanent loss from the soak)", "env section 2 (R-ENV-1 class)"),
    ("C10", "rate and the burst", 5, f"{I_RATED_A:.0f} A continuous at +25 and {T_CELL_RATED_MIN_C:+.0f} C; {I_BURST_CELL_A:.1f} A for {relay.BURST_S:.0f} s on top of the station current", "V, surface T",
     f"holds {I_RATED_A:.0f} A to the cut at +25 C with surface T <= +60 C (ASSUMED limit); burst sag inside the 12 V converter's input range (R-RELAY-6)",
     "pd.BASELINE_CELL['I_cont']; relay.PEAK"),
    ("C11", "storage and self-discharge", 5, f"{ops.SOC_STORE:.0%} SOC, +25 C and {T_PACK_HOT_GATE_C:+.0f} C, 30 days", "OCV drift, Wh after", "<= 3% per month (ASSUMED class figure)", "ops storage rule"),
    ("C12", "safety and propagation", 1 + 3, "one 1S20P module: nail penetration on one cell (UN 38.3 / SAE J2464 class); overcharge; external short on single cells",
     "propagation yes/no, vent gas volume, peak T", "no cell-to-cell propagation in the module; vent sized for the gas (R-SYS-10)", "sys R-SYS-10, ops section 4a"),
]
N_CELLS_TESTS = sum(t[2] for t in TESTS[1:]) + 20      # C1 is non-destructive on all; C12 consumes a module (20) + 3


# ───────────────────────────────────────────── 4. the fade budget
# station time on the frozen aircraft as the cell delivers a fraction f of its announced usable energy:
# t(f) = (f E_usable/(1+r) - E_climb - E_desc) / P
def t_station_at(frac, m=None):
    E = frac * PACK["E_usable"]
    return (E / (1.0 + RESERVE) - M["E_climb"] - M["E_desc"]) / M["P"]


T_DESIGN_H = t_station_at(1.0)
FRAC_AT_REQ = (pd.T_ONSTATION_REQ * M["P"] + M["E_climb"] + M["E_desc"]) * (1.0 + RESERVE) / PACK["E_usable"]
FADE_BUDGET = 1.0 - FRAC_AT_REQ                   # the fraction of the announced energy the cell may lose before 1.5 h fails
FADE_PER_CYCLE_CLASS = 0.0003                     # per cycle, a good Si-anode cell at 85% DoD — ASSUMED class figure (0.02-0.05%/cycle)
CYCLES_TO_FADE_BUDGET = FADE_BUDGET / FADE_PER_CYCLE_CLASS
SORTIES_LIFE = flutter.N_SORTIES_LIFE
PACKS_PER_AIRFRAME_LIFE = SORTIES_LIFE / CYCLES_TO_FADE_BUDGET
FADE_BUDGET_COLD = 1.0 - FRAC_AT_REQ / (env.T_ARCTIC_M40_WITH_HEATER_H / T_DESIGN_H) if env.T_ARCTIC_M40_WITH_HEATER_H < T_DESIGN_H else FADE_BUDGET
#   at the cold corner the station is already shorter, so the fade allowed before 1.5 h fails there is smaller


# ───────────────────────────────────────────── 5. sensitivity: what each percent of delivery costs
FRACS = (1.00, 0.97, 0.95, 0.90, 0.85, 0.80)


def resized_mtow(frac):
    s = pd.size_design(wh_kg_usable=WH_KG_USABLE * frac)
    return None if s is None else s["m"]


SENS = [(f, t_station_at(f), (t_station_at(f) - pd.T_ONSTATION_REQ) * S_PER_MIN, resized_mtow(f)) for f in FRACS]


# ───────────────────────────────────────────── 6. sample, equipment, duration, order
EQUIPMENT = [
    ("cell cycler, 8+ channels, 0-20 A, 0-5 V, 1 ms pulse timing", "C2-C8, C10"),
    ("thermal chamber -45..+60 C with cell fixtures and surface thermocouples", "C3, C4, C7, C9, C10, C11"),
    ("precision balance 0.01 g, calipers", "C1"),
    ("nail-penetration rig, overcharge supply, short-circuit contactor, gas-volume capture, in a bunker", "C12"),
    ("a 1S20P test module built to the pack's own busbar and film-heater design", "C12, and the pack-level ATP-22 later"),
]
T_SCREEN_DAYS = 14          # days, C1-C7 + C9-C11 on the first lot — ASSUMED planning figure
T_LIFE_DAYS = CYCLES_TO_FADE_BUDGET * (M["t_climb"] + pd.T_ONSTATION_REQ * S_PER_H + M["t_desc"] + ops.CHG["t"]) / S_PER_H / 24.0
#   the life test runs the sortie profile plus a charge per cycle, 24 h a day
COST_EUR = 12000.0          # EUR, 30 cells + a module + chamber time, no equipment purchase — ASSUMED planning figure


# ───────────────────────────────────────────── 7. the mapping
MAPPING = [
    ("C1 mass g", "pd.BASELINE_CELL['mass'] -> PACK_CELL_FRAC via the pack build-up", "Wh/kg usable, MTOW through size_design"),
    ("C2 Wh, Wh/kg", "pd.BASELINE_CELL['Ah'], ['Wh_kg']", "the fixed point: every mass and the wing"),
    ("C3 Wh above 3.0 V at +5 / -20 C", "env's cold-corner endurance; the pack set-point", "T at the arctic corner (A-25)"),
    ("C4 mOhm at +25 / +5 / -20", "pd.BASELINE_CELL['R_dc'], env.R_COLD_FACTOR", "I^2R on station, the climb sag, the burst (R-RELAY-6)"),
    ("C5 OCV(SOC)", "the SOC estimator (R-SYS-5)", "BATT_LOW / BATT_CRT thresholds in ardu"),
    ("C6 knee Wh", "pd.DOD_USABLE (and CELL_V_CUT if the knee is above 3.0 V)", "usable energy: 0.85 moves"),
    ("C7 charge time, plating floor", "sys.CHARGE_C_MAX, sys.T_CHARGE_MIN_C", "ops's pack and charger count"),
    ("C8 fade per cycle", "the fade budget of section 4", "packs per airframe life, the margin policy"),
    ("C9 post-soak Wh", "env section 2's soak model", "the -40 C corner"),
    ("C10 rating, burst sag", "pd.BASELINE_CELL['I_cont']", "R-RELAY-6, the climb current"),
    ("C11 self-discharge", "ops storage rule", "pack logistics"),
    ("C12 propagation", "R-SYS-10", "the FHA's H3 row, the pack vent"),
]


REQUIREMENTS = [
    ("R-CELL-1", "programme", f"Run C1-C7 and C9-C11 on {N_CELLS_SAMPLE} cells from {N_LOTS} lots within {T_SCREEN_DAYS} days of receipt "
                              "(the screen); no aircraft number is quoted as measured before C2 and C3 are in `pd` through cell_bench_reduce.py."),
    ("R-CELL-2", "programme", f"Acceptance of the cell: C2 >= {WH_CELL_NOM:.2f} Wh and C3 >= {E_PROFILE_WH_CELL:.2f} Wh above {sysm.V_CELL_CUT_SOFT:.1f} V at +25 C on the "
                              f"lot mean; a lot mean below {FRAC_NEEDED_ZERO_MARGIN:.1%} of the announcement does not fly the 1.5 h on this aircraft "
                              f"(section 5: at 90% the re-sized aircraft is {resized_mtow(0.90):.1f} kg)."),
    ("R-CELL-3", "programme", f"Cycle life C8 to the fade budget: the cell may lose {FADE_BUDGET:.1%} of its delivered energy before the 1.5 h fails "
                              f"on the design day ({FADE_BUDGET_COLD:.1%} at the arctic corner); report cycles to that point; at the ASSUMED "
                              f"{FADE_PER_CYCLE_CLASS:.2%}/cycle that is {CYCLES_TO_FADE_BUDGET:.0f} cycles and {PACKS_PER_AIRFRAME_LIFE:.1f} packs per "
                              f"{SORTIES_LIFE}-sortie airframe life."),
    ("R-CELL-4", "programme", "C12 on a 1S20P module built to the pack's design, not on a bare cell: propagation is a module property (R-SYS-10)."),
    ("R-CELL-5", "pd/env/sys", "Every measured quantity enters the package only through cell_bench_reduce.py's printed symbols (section 7), "
                               "then the pd/mass loop is re-run (REBASELINE-6 recipe) and the claims re-pinned; no measured number is typed into prose."),
]

ASSUMPTIONS = [
    (f"N_CELLS_SAMPLE {N_CELLS_SAMPLE} from {N_LOTS} lots", "a mean and a spread, not a reliability demonstration"),
    (f"FADE_PER_CYCLE_CLASS {FADE_PER_CYCLE_CLASS:.2%}/cycle", "Si-anode class figure; C8 replaces it"),
    (f"T_SCREEN_DAYS {T_SCREEN_DAYS}, COST_EUR {COST_EUR:,.0f}", "planning figures"),
    ("burst every 10 min on station, surface temperature limit +60 C, self-discharge 3%/month", "test-profile choices"),
    ("IEC 62660-1 / UN 38.3 / SAE J2464 as procedure classes", "named for the method, not cited by clause"),
]


def report():
    _hdr("0. SUMMARY — the measurement the package is waiting for")
    _wrap(f"The aircraft holds 1.5 h by {(T_DESIGN_H - pd.T_ONSTATION_REQ)*S_PER_MIN:.1f} min on an announced {WH_KG_CELL:.0f} Wh/kg cell that becomes "
          f"{WH_KG_USABLE:.0f} Wh/kg usable and {WH_KG_FLOWN:.0f} Wh/kg flown; the mission needs {FRAC_NEEDED_ZERO_MARGIN:.1%} of the "
          f"announcement at zero margin, so the cell may deliver {FADE_BUDGET:.1%} less than announced, at the start of its life or at the "
          f"end of it, before the requirement fails. Twelve tests on {N_CELLS_SAMPLE} cells from {N_LOTS} lots replace every cell number in "
          f"`pd`, `env`, `sys` and `ops`: a {T_SCREEN_DAYS}-day screen (C1-C7, C9-C11) answers whether the cell exists, the life test (C8) "
          f"takes about {T_LIFE_DAYS:.0f} days at the mission profile and answers how many packs an airframe life costs. At 90% of the "
          f"announcement the 1.5 h aircraft is {resized_mtow(0.90):.1f} kg; at 80% it is {resized_mtow(0.80):.1f} kg. The companion "
          "cell_bench_reduce.py turns the bench's CSV into the package's symbols.")

    _hdr("1. FROM THE ANNOUNCEMENT TO THE FLOWN ENERGY")
    for a, b, c in CHAIN:
        print(f"  {a:34s}{b:62s}")
        print(f"  {'':34s}  ({c})")

    _hdr("2. THE CELL'S DUTY IN THE SORTIE (the profile the cycler replays)")
    print(f"  {'phase':44s}{'s':>8s}{'A/cell':>9s}  note")
    for ph, t, i, note in PROFILE:
        print(f"  {ph:44s}{t:8.0f}{i:9.2f}  {note}")
    print(f"  per cell: {E_PROFILE_WH_CELL:.2f} Wh at nominal voltage over the mission (climb + station + glide), of {WH_CELL_NOM:.2f} announced; "
          f"rated {I_RATED_A:.0f} A continuous (the climb is {C_RATE_CLIMB:.2f} C)")
    print(f"  temperatures: +25 C (datasheet), {T_PACK_SET_C:+.0f} C (the film heater's set-point in the cold corner, env), "
          f"{T_CELL_RATED_MIN_C:+.0f} C (the announced floor), {T_SOAK_C:+.0f} C soak, {T_PACK_HOT_GATE_C:+.0f} C (the hot-day launch gate)")

    _hdr("3. THE TEST MATRIX")
    for tid, purpose, n, cond, read, acc, repl in TESTS:
        _wrap(f"{tid} {purpose} [{n} cells]: {cond}. READ: {read}. ACCEPT: {acc}. REPLACES: {repl}.")
    print(f"  cells consumed by the destructive tests and the module: about {N_CELLS_TESTS}; order {N_CELLS_SAMPLE + 20} from {N_LOTS} lots (ASSUMED)")

    _hdr("4. THE FADE BUDGET — the 5% margin is also the life")
    print(f"  station at 100% delivery {T_DESIGN_H:.3f} h; the requirement {pd.T_ONSTATION_REQ:.1f} h holds down to {FRAC_AT_REQ:.1%} of the "
          f"announced usable energy: a fade budget of {FADE_BUDGET:.1%} on the design day, {FADE_BUDGET_COLD:.1%} at the arctic corner")
    print(f"  at an ASSUMED {FADE_PER_CYCLE_CLASS:.2%} per cycle that is {CYCLES_TO_FADE_BUDGET:.0f} cycles: {PACKS_PER_AIRFRAME_LIFE:.1f} packs per "
          f"{SORTIES_LIFE}-sortie airframe; ops's {ops.N_PACKS} packs per station are rotation, not life")
    _wrap(f"This is the finding: the 5% design margin on station time is a {FADE_BUDGET:.1%} margin on energy (the climb and the "
          f"glide are fixed costs), so the cell is at end of life for this mission once it has faded {FADE_BUDGET:.1%}, which for a "
          "silicon-anode cell is early. A larger margin is a heavier aircraft (section 5); a shorter life is more packs. The "
          "operator picks; C8 gives the number.")

    _hdr("5. SENSITIVITY — the fraction of the announcement the cell delivers")
    print(f"  {'delivered':>10s}{'station h (frozen)':>20s}{'vs 1.5 h min':>14s}{'1.5 h aircraft kg':>19s}")
    for f, t, dmin, m in SENS:
        print(f"  {f:10.0%}{t:20.3f}{dmin:14.1f}{(format(m, '.1f') if m else 'no fixed point'):>19s}")

    _hdr("6. SAMPLE, EQUIPMENT, DURATION, ORDER")
    for eq, use in EQUIPMENT:
        print(f"  * {eq}  [{use}]")
    print(f"  screen C1-C7, C9-C11: {T_SCREEN_DAYS} days; life C8: {T_LIFE_DAYS:.0f} days ({CYCLES_TO_FADE_BUDGET:.0f} cycles of "
          f"{(M['t_climb'] + pd.T_ONSTATION_REQ*S_PER_H + M['t_desc'] + ops.CHG['t'])/S_PER_H:.1f} h); C12 after C2 passes; "
          f"cost about EUR {COST_EUR:,.0f} without equipment (ASSUMED)")
    _wrap("Order: C1 and C2 first (two days: does the cell exist at the announced energy); C3 and C4 at +25 C (does it deliver the "
          "mission profile); then the cold set (+5, -20, the soak); then charge, storage and the module. C8 starts the day C3 "
          "passes and runs in the background of everything else in the programme.")

    _hdr("7. THE MAPPING — measured quantity -> package symbol -> what moves")
    for q, sym, moves in MAPPING:
        print(f"  {q:36s}-> {sym}")
        print(f"  {'':36s}   moves: {moves}")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(abs(WH_KG_USABLE - WH_KG_CELL * CELL_FRAC * DOD) < 1e-9, "the chain reproduces pd's usable Wh/kg")
    ok(0.9 < FRAC_NEEDED_ZERO_MARGIN < 1.0, "the mission needs most of the announcement and not all of it")
    ok(abs(t_station_at(1.0) - pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]) < 0.02, "t(1.0) reproduces layer 1's station time")
    ok(abs(t_station_at(FRAC_AT_REQ) - pd.T_ONSTATION_REQ) < 1e-9, "the fade budget inverts the station time")
    ok(0.0 < FADE_BUDGET < 0.1 and FADE_BUDGET_COLD <= FADE_BUDGET + 1e-12, "fade budget small and smaller at the cold corner")
    ok(I_GLIDE_CELL_A < I_STATION_CELL_A < I_CLIMB_CELL_A < I_RATED_A, "currents ordered and inside the rating")
    ok(I_BURST_CELL_A < I_RATED_A, "the burst is inside the rating")
    ok(E_PROFILE_WH_CELL < WH_CELL_NOM, "the mission per cell is inside the announced energy")
    ok(abs(E_PROFILE_WH_CELL * N_CELLS - E_USE_WH) / E_USE_WH < 0.02, "the per-cell profile sums to the mission's E_use within 2%")
    ok(all(a[1] > b[1] for a, b in zip(SENS, SENS[1:])), "station falls with delivery")
    ok(SENS[0][3] is not None and all((m is None) or (m >= SENS[0][3]) for _f, _t, _d, m in SENS), "the re-sized aircraft never gets lighter")
    ok(len(set(t[0] for t in TESTS)) == len(TESTS) == 12, "twelve tests, unique ids")
    ok(T_LIFE_DAYS > T_SCREEN_DAYS, "the life test is the long one")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `cell`: THE CELL MEASUREMENT (revision 11)")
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
