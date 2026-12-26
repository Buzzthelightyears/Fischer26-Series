#!/usr/bin/env python3
"""
Fischer 26E — THE FLEET LIFE-COST MODEL, LAYER 3 (`cost`)
=========================================================

Revision 12. `mfg` prices the first unit and the 10th, `ro` prices the relay-only variant and an
attrition per station-day, `ops` counts the aircraft, packs, chargers, fuel and crew of a station,
`cell` finds that a pack lasts about 100 cycles at the current margin. Nothing rolls these into
what a buyer decides on: the cost of holding one station for a year, by line, and the cost per
station-hour. This module does, with every input the owner's and every planning figure ASSUMED
and labelled.

* 1. Unit prices: first unit, 10th unit, lot average; the hardening fit's delta.
* 2. The station: `ops`'s rotation (aircraft, packs, chargers) and its per-day consumables.
* 3. Pack life: `cell`'s cycles-to-fade-budget turns the pack from capital into a consumable.
* 4. Attrition: aircraft lost per day at `mfg`'s loss-rate sweep.
* 5. The year: capital, packs, attrition, fuel, crew, spares, per station per year; the cost
     per station-hour and per sortie; what dominates.
* 6. Sensitivity: loss rate, pack life, labour rate, unit price band.

WHAT THIS IS NOT
----------------
Not a quotation: the unit price band is `mfg`'s BOM at quote-less rates, the hardening fit is
class figures, crew and overhead rates are ASSUMED. Not a procurement model: no financing, no
spares pipeline, no training.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_mfg as mfg
import fischer26e_ops as ops
import fischer26e_cell as cell
import fischer26e_aj as aj
import fischer26e_ftp as ftp

G0 = pd.G0
MTOW = pd.MTOW
LISTING_W = 92
S_PER_H = 3600.0
from owner_line import OWNER_LINE, OWNER_LINE_SVG  # inventor + rights owner (rev 13c)


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


# ───────────────────────────────────────────── 1. unit prices (mfg)
UNIT_T1 = (mfg.UNIT_T1_LO, mfg.UNIT_T1_HI)
UNIT_10 = mfg.UNIT_10TH
UNIT_LOT = mfg.UNIT_LOT_AVG
PACK_EUR = mfg.COST["pack"]["total"]                 # (lo, hi) per pack
PAYLOAD_EUR = mfg.COST["payload"]["total"]
FIT_EUR = aj.FIT_EUR                                 # the adopted hardening fit, class figures (rev 10)
UNIT_HARD = (UNIT_LOT[0] + FIT_EUR, UNIT_LOT[1] + FIT_EUR)   # lot-average unit with the fit
TURRET_SHARE = PAYLOAD_EUR[0] / UNIT_T1[0]

# ───────────────────────────────────────────── 2. the station (ops)
N_AC = ops.N_AC_FLEET
N_PACKS = ops.N_PACKS
N_CHARGERS = ops.N_CHARGERS
SORTIES_DAY = ops.SORTIES_PER_DAY
FUEL_DAY_L = ops.FUEL_DAY_L
CREW_DAY = ops.CREW_PER_DAY
CUTTERS_DAY = ops.CUTTERS_PER_DAY
STATION_H_DAY = ops.H_PER_DAY
DAYS_YEAR = 365.0
UTILISATION = 0.60          # fraction of the year a station is actually held — ASSUMED planning figure
LAUNCHER_EUR = 12000.0      # pneumatic rail, turntable base, compressor — ASSUMED class figure
CHARGER_EUR = 900.0         # 1.5 kW 12S field charger — ASSUMED class figure
GENSET_EUR = 2500.0         # 5-7 kVA inverter genset — ASSUMED class figure
GCS_EUR = 6000.0            # laptop, C2 radio, mesh node, mast — ASSUMED class figure
FUEL_EUR_L = 1.8            # EUR per litre, field delivered — ASSUMED
CREW_EUR_DAY = 120.0        # EUR per crew-day, all-in — ASSUMED (UA labour class, mfg's 10-20 EUR/h x 8 h + overhead)
CUTTER_EUR = 25.0           # pyrotechnic reefing cutter — ASSUMED class figure
SPARES_FRAC_YEAR = 0.10     # spares and consumables as a fraction of airframe capital per year — ASSUMED
GROUND_KIT_EUR = LAUNCHER_EUR + N_CHARGERS * CHARGER_EUR + GENSET_EUR + GCS_EUR

# ───────────────────────────────────────────── 3. pack life (cell)
CYCLES_PER_PACK = cell.CYCLES_TO_FADE_BUDGET         # at the ASSUMED class fade rate; C8 replaces it
SORTIES_YEAR = SORTIES_DAY * DAYS_YEAR * UTILISATION
PACKS_CONSUMED_YEAR = SORTIES_YEAR / CYCLES_PER_PACK
PACK_EUR_YEAR = (PACKS_CONSUMED_YEAR * PACK_EUR[0], PACKS_CONSUMED_YEAR * PACK_EUR[1])

# ───────────────────────────────────────────── 4. attrition (mfg's sweep)
LOSS_RATES = mfg.LOSS_RATES                          # per sortie
LOSS_DESIGN = LOSS_RATES[1]                          # the middle of mfg's sweep, 5% — the case the tables lead with
AC_LOST_YEAR = {r: SORTIES_YEAR * r for r in LOSS_RATES}
ATTRITION_EUR_YEAR = {r: (AC_LOST_YEAR[r] * UNIT_HARD[0], AC_LOST_YEAR[r] * UNIT_HARD[1]) for r in LOSS_RATES}


# ───────────────────────────────────────────── 5. the year
def year(loss=LOSS_DESIGN, cycles=CYCLES_PER_PACK, crew_eur_day=CREW_EUR_DAY, unit=UNIT_HARD):
    sorties = SORTIES_DAY * DAYS_YEAR * UTILISATION
    days = DAYS_YEAR * UTILISATION
    cap_ac = (N_AC * unit[0], N_AC * unit[1])
    cap_packs = (N_PACKS * PACK_EUR[0], N_PACKS * PACK_EUR[1])
    packs_cons = sorties / cycles
    packs = (max(0.0, packs_cons - N_PACKS) * PACK_EUR[0], max(0.0, packs_cons - N_PACKS) * PACK_EUR[1])   # beyond the initial set
    attr = (sorties * loss * unit[0], sorties * loss * unit[1])
    fuel = FUEL_DAY_L * days * FUEL_EUR_L
    crew = CREW_DAY * days * crew_eur_day
    cutters = CUTTERS_DAY * days * CUTTER_EUR
    spares = (SPARES_FRAC_YEAR * cap_ac[0], SPARES_FRAC_YEAR * cap_ac[1])
    rows = [("aircraft capital (initial set)", cap_ac), ("packs, initial set", cap_packs), ("ground kit", (GROUND_KIT_EUR, GROUND_KIT_EUR)),
            ("packs consumed beyond the set (pack life)", packs), ("attrition", attr), ("fuel", (fuel, fuel)), ("crew", (crew, crew)),
            ("reefing cutters", (cutters, cutters)), ("spares and consumables", spares)]
    tot = (sum(r[1][0] for r in rows), sum(r[1][1] for r in rows))
    hours = STATION_H_DAY * days
    return dict(rows=rows, total=tot, per_hour=(tot[0] / hours, tot[1] / hours), per_sortie=(tot[0] / sorties, tot[1] / sorties),
                sorties=sorties, days=days, packs_cons=packs_cons, hours=hours)


YEAR = year()
DOMINANT = max(YEAR["rows"], key=lambda r: r[1][0])[0]
YEAR_BY_LOSS = {r: year(loss=r) for r in LOSS_RATES}
PACK_LIFE_CASES = (CYCLES_PER_PACK, 300.0, 1000.0)
YEAR_BY_PACK = {c: year(cycles=c) for c in PACK_LIFE_CASES}
YEAR_BARE = year(unit=UNIT_LOT)                      # without the hardening fit
PROGRAMME_LOSS_EUR = ftp.P_LOSS_PROGRAMME * UNIT_HARD[0]        # expected loss during the test programme, EUR (low unit)


REQUIREMENTS = [
    ("R-COST-1", "programme", "Replace the ASSUMED ground-kit, crew, fuel and spares figures with quotes before any price is "
                              "quoted to a buyer; the unit band stays `mfg`'s until the BOM is quoted (A-41)."),
    ("R-COST-2", "programme", f"The pack is a consumable: at the class fade rate (C8 of `cell` replaces it) a station consumes "
                              f"{PACKS_CONSUMED_YEAR:.0f} packs a year, EUR {PACK_EUR_YEAR[0]/1e3:.0f}k-{PACK_EUR_YEAR[1]/1e3:.0f}k, "
                              f"{YEAR['rows'][3][1][0]/YEAR['total'][0]:.0%} of the year at {LOSS_DESIGN:.0%} loss; quote nothing on pack cost before C8."),
    ("R-COST-3", "operator", f"State the loss rate per sortie (`mfg` sweeps {', '.join(f'{r:.0%}' for r in LOSS_RATES)}): at "
                             f"{LOSS_DESIGN:.0%} attrition is EUR {ATTRITION_EUR_YEAR[LOSS_DESIGN][0]/1e3:.0f}k-"
                             f"{ATTRITION_EUR_YEAR[LOSS_DESIGN][1]/1e3:.0f}k a year per station and "
                             f"{'the largest line' if DOMINANT == 'attrition' else 'not the largest line'}."),
]

ASSUMPTIONS = [
    (f"UTILISATION {UTILISATION:.0%}", "fraction of the year a station is held"),
    (f"LAUNCHER_EUR {LAUNCHER_EUR:,.0f}, CHARGER_EUR {CHARGER_EUR:,.0f}, GENSET_EUR {GENSET_EUR:,.0f}, GCS_EUR {GCS_EUR:,.0f}", "ground kit class figures"),
    (f"FUEL_EUR_L {FUEL_EUR_L}, CREW_EUR_DAY {CREW_EUR_DAY:.0f}, CUTTER_EUR {CUTTER_EUR:.0f}, SPARES_FRAC_YEAR {SPARES_FRAC_YEAR:.0%}", "running-cost class figures"),
    ("pack life at cell's class fade rate", "C8 replaces it"),
    ("the hardening fit at aj's class prices", "R-AJ-7"),
]


def report():
    Y = YEAR
    _hdr("0. SUMMARY — what a station costs for a year")
    print(f"  one station held {STATION_H_DAY:.0f} h/day for {UTILISATION:.0%} of the year: {Y['sorties']:.0f} sorties, {Y['hours']:,.0f} station-hours")
    print(f"  total EUR {Y['total'][0]/1e3:,.0f}k - {Y['total'][1]/1e3:,.0f}k: EUR {Y['per_hour'][0]:,.0f} - {Y['per_hour'][1]:,.0f} per station-hour, "
          f"EUR {Y['per_sortie'][0]:,.0f} - {Y['per_sortie'][1]:,.0f} per sortie; the largest line is '{DOMINANT}'")
    _hdr("1. UNIT PRICES (mfg; the fit from aj)")
    print(f"  first unit EUR {UNIT_T1[0]:,.0f} - {UNIT_T1[1]:,.0f} (turret {TURRET_SHARE:.0%} of the low figure); 10th EUR {UNIT_10[0]:,.0f} - {UNIT_10[1]:,.0f}; "
          f"lot average EUR {UNIT_LOT[0]:,.0f} - {UNIT_LOT[1]:,.0f}")
    print(f"  hardening fit + EUR {FIT_EUR:,.0f} (class figures) -> lot unit as flown EUR {UNIT_HARD[0]:,.0f} - {UNIT_HARD[1]:,.0f}; pack EUR {PACK_EUR[0]:,.0f} - {PACK_EUR[1]:,.0f}")
    _hdr("2. THE STATION (ops)")
    print(f"  {N_AC} aircraft, {N_PACKS} packs, {N_CHARGERS} chargers, {SORTIES_DAY:.0f} sorties/day, {FUEL_DAY_L:.0f} L fuel/day, {CREW_DAY} crew-days/day, "
          f"{CUTTERS_DAY:.0f} cutters/day; ground kit EUR {GROUND_KIT_EUR:,.0f} (ASSUMED)")
    _hdr("3. PACK LIFE (cell) — the pack is a consumable")
    print(f"  {CYCLES_PER_PACK:.0f} cycles to the fade budget (class rate, C8 replaces it) -> {PACKS_CONSUMED_YEAR:.0f} packs a year per station, "
          f"EUR {PACK_EUR_YEAR[0]/1e3:,.0f}k - {PACK_EUR_YEAR[1]/1e3:,.0f}k; at 300 cycles {YEAR_BY_PACK[300.0]['packs_cons']:.0f} packs, at 1,000 {YEAR_BY_PACK[1000.0]['packs_cons']:.0f}")
    _hdr("4. ATTRITION (mfg's loss-rate sweep, unit as flown)")
    for r in LOSS_RATES:
        print(f"  {r:4.0%} per sortie: {AC_LOST_YEAR[r]:5.1f} aircraft/year, EUR {ATTRITION_EUR_YEAR[r][0]/1e3:,.0f}k - {ATTRITION_EUR_YEAR[r][1]/1e3:,.0f}k")
    _hdr(f"5. THE YEAR, BY LINE (loss {LOSS_DESIGN:.0%}, pack life {CYCLES_PER_PACK:.0f} cycles)")
    print(f"  {'line':44s}{'EUR low':>14s}{'EUR high':>14s}{'share (low)':>12s}")
    for name, (lo, hi) in Y["rows"]:
        print(f"  {name:44s}{lo:14,.0f}{hi:14,.0f}{lo / Y['total'][0]:12.0%}")
    print(f"  {'TOTAL':44s}{Y['total'][0]:14,.0f}{Y['total'][1]:14,.0f}")
    print(f"  without the hardening fit: EUR {YEAR_BARE['total'][0]/1e3:,.0f}k - {YEAR_BARE['total'][1]/1e3:,.0f}k "
          f"({(Y['total'][0] - YEAR_BARE['total'][0])/1e3:+,.0f}k low)")
    _hdr("6. SENSITIVITY")
    print(f"  {'case':40s}{'EUR/year low':>14s}{'EUR/year high':>15s}{'per hour low':>14s}")
    for r in LOSS_RATES:
        y = YEAR_BY_LOSS[r]
        print(f"  {'loss ' + format(r, '.0%') + ' per sortie':40s}{y['total'][0]:14,.0f}{y['total'][1]:15,.0f}{y['per_hour'][0]:14,.0f}")
    for c in PACK_LIFE_CASES:
        y = YEAR_BY_PACK[c]
        print(f"  {'pack life ' + format(c, '.0f') + ' cycles':40s}{y['total'][0]:14,.0f}{y['total'][1]:15,.0f}{y['per_hour'][0]:14,.0f}")
    y = year(crew_eur_day=2 * CREW_EUR_DAY)
    print(f"  {'crew at 2x':40s}{y['total'][0]:14,.0f}{y['total'][1]:15,.0f}{y['per_hour'][0]:14,.0f}")
    print(f"  the test programme (ftp): expected loss {ftp.P_LOSS_PROGRAMME:.0%} of an airframe = EUR {PROGRAMME_LOSS_EUR:,.0f} at the low unit price")
    print(f"  {OWNER_LINE}")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(abs(YEAR["total"][0] - sum(r[1][0] for r in YEAR["rows"])) < 1e-6, "the year sums")
    ok(YEAR["total"][0] < YEAR["total"][1], "band ordered")
    ok(all(YEAR_BY_LOSS[a]["total"][0] < YEAR_BY_LOSS[b]["total"][0] for a, b in zip(LOSS_RATES, LOSS_RATES[1:])), "more loss costs more")
    ok(all(YEAR_BY_PACK[a]["total"][0] >= YEAR_BY_PACK[b]["total"][0] for a, b in zip(PACK_LIFE_CASES, PACK_LIFE_CASES[1:])), "longer pack life costs less")
    ok(YEAR_BARE["total"][0] < YEAR["total"][0], "the fit costs money")
    ok(abs(YEAR["per_hour"][0] * YEAR["hours"] - YEAR["total"][0]) < 1e-6, "per-hour inverts")
    ok(UNIT_10[0] < UNIT_T1[0] and UNIT_LOT[0] < UNIT_T1[0], "learning curve lowers the unit price")
    ok(PACKS_CONSUMED_YEAR > N_PACKS, "at the class fade rate the station eats more packs than its initial set in a year")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `cost`: THE FLEET LIFE-COST MODEL (revision 12)")
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        print(f"  {t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
