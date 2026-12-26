#!/usr/bin/env python3
"""Generate out/Fischer26E - QA Plan.md: the quality plan, every inspection line from mfg.ATP, ftp, cell and the manual's intervals."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_mfg as mfg
import fischer26e_ftp as ftp
import fischer26e_cell as cell
import fischer26e_flutter as flutter
import fischer26e_icd as icd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - QA Plan.md")
from owner_line import OWNER_LINE, OWNER_LINE_SVG  # inventor + rights owner (rev 13c)


def band(a):
    lo, hi, u = a["lo"], a["hi"], a["unit"]
    if lo is None and hi is None:
        return "record"
    if lo is None:
        return f"<= {hi:.4g} {u}"
    if hi is None:
        return f">= {lo:.4g} {u}"
    return f"{lo:.4g} – {hi:.4g} {u}"


def main():
    atp = [a for a in mfg.ATP if a["id"].startswith("ATP")]
    ff = [a for a in mfg.ATP if a["id"].startswith("FF")]
    atp_rows = "\n".join(f"| {a['id']} | {a['item']} | {a['method']} | {band(a)} | {a['src']} |" for a in atp)
    ff_rows = "\n".join(f"| {a['id']} | {a['item']} | {a['method']} | {band(a)} | {a['src']} |" for a in ff)
    phases = "\n".join(f"| {ph[0]} | {ph[1]} | {ph[2]} | {ph[3]} |" for ph in ftp.PHASES)
    cells = "\n".join(f"| {t[0]} | {t[1]} | {t[2]} | {t[5]} |" for t in cell.TESTS)
    cfg = "\n".join(f"| {c[0]} | {c[1]} | {c[2]} |" for c in icd.CONFIG_ITEMS)
    fat = "\n".join(f"| {k} | {v:.2e} | {(format(flutter.life_sorties(k), ',.0f') if v > 0 else 'no damage at limit load')} |"
                    for k, v in sorted(flutter.FATIGUE.items(), key=lambda kv: -kv[1]))
    md = f"""# Fischer 26E — Quality plan (revision 13, generated)

{OWNER_LINE}

**Status: TRL 2.** This plan says what is inspected, measured and recorded on every airframe, pack and recovery set, and what
decides acceptance. Every limit is the package's own number (the module that owns it is named in each row); none has yet been
applied to a built article. Roles are the owner's to assign; the plan names functions, not people.

## 1. Scope and principle

Quality on the 26E is a measurement problem: the design is analysis, so every article is accepted by measuring the quantities the
analysis rests on, against the band the analysis tolerates. The acceptance test procedure (ATP) of `mfg` is the inspection record;
a line outside its band is a nonconformance, not a note. Nothing measured is typed into prose: measured values enter the package
through `cell_bench_reduce.py` (cells) and the build record, and the design is re-run.

## 2. Incoming inspection

| item | what is checked | by | acceptance |
|---|---|---|---|
| cells (lot) | the 14-day screen C1–C7, C9–C11 of `cell` on {cell.N_CELLS_SAMPLE} cells from {cell.N_LOTS} lots | bench, `cell_bench_reduce.py` | each test's acceptance number in `cell`; a lot failing C2 or C3 is rejected |
| laminate (batch) | {ftp.N_COUPONS} coupons per the G1 phase of `ftp`: tensile, compression, ILSS at RT and cold | coupon lab | `lam` allowables at the R-LAM-14 band |
| turret, radios, Starlink, Cube, Jetson | serial, firmware version, vendor ATP sheet, boresight at ATP-33/34 | receiving | serial recorded against the airframe; firmware per the configuration table below |
| canopy, cutters, airbag | lot certificates, cutter delay bench (ATP-40a–c), fabric lot strength | receiving | `rec` limits in the ATP rows |
| pyrotechnic cutters | lot, date, storage temperature log | magazine | within shelf life (ASSUMED 3 y, vendor sheet governs) |

## 3. Build record

One build record per airframe, pack and recovery set, carrying: part and lot numbers of every row of the `mass` parts list; cure
records (time, temperature, vacuum) per laminate; fastener torque per `sd` joint; the ATP sheet with every line's measured value; the
configuration table; photographs at closure of every bay. The record is the article's identity; an airframe without one is scrap.

## 4. Acceptance test procedure (`mfg.ATP`, {len(atp)} lines, {mfg.H_ATP:.0f} h at {mfg.ATP_H_PER_LINE:.1f} h/line ASSUMED)

| id | item | method | acceptance | source |
|---|---|---|---|---|
{atp_rows}

### First flight of each airframe ({len(ff)} lines)

| id | item | method | acceptance | source |
|---|---|---|---|---|
{ff_rows}

## 5. Configuration table (from `icd`)

| item | version | file |
|---|---|---|
{cfg}

A change to any row re-opens the ATP lines that depend on it (parameter set: ATP-32, -43, -47, -48, FF-5 to FF-9 at minimum).

## 6. Qualification programme gates (`ftp`)

| phase | depends on | what is done | pass |
|---|---|---|---|
{phases}

{ftp.N_FLIGHTS} flights, {ftp.HOURS:.0f} h, {ftp.N_DROPS} canopy drops ({ftp.N_DROPS_QUAL} qualification), {ftp.N_PACK_CYCLES:.0f} pack cycles.
No phase starts before its dependency's report is signed.

## 7. In-service inspection and life

Intervals follow the Miner sum in `flutter.FATIGUE`, accumulated over the {flutter.N_SORTIES_LIFE}-sortie design life
(life = {flutter.N_SORTIES_LIFE} / D, `flutter.life_sorties`) and the pack fade budget of `cell` ({cell.FADE_BUDGET:.1%} energy, about {cell.CYCLES_TO_FADE_BUDGET:.0f} cycles at the
class rate until C8 measures it). The operating manual carries the inspection table; a pack is retired when its measured usable
energy at +25 °C (ATP-22 repeated) falls below the announcement by the fade budget.

| location | Miner sum over the design life | life, sorties |
|---|---|---|
{fat}

## 8. Nonconformance

A measured value outside its band stops the article. Disposition is one of: rework and re-measure; use-as-is with a re-run of the
owning module at the measured value and a signed note that the design still closes (the claims ledger must still verify); scrap.
Every nonconformance is logged with the ATP line, the value, the disposition and who signed it. Use-as-is on a structural line
(ATP-5 to -12, -50) or a recovery line (ATP-38 to -42) requires the owner's signature.

## 9. Calibration

Scales, inclinometers, the reference manometer, the megger, the pack cycler, the thrust stand and the cutter-delay timer are
calibrated to a traceable standard at an interval the owner sets (ASSUMED 12 months); a measurement with an out-of-date instrument
is void.

## 10. Records and retention

Build records, ATP sheets, nonconformance log, cell bench CSVs and flight logs are kept for the life of the airframe plus a period
the owner sets (ASSUMED 10 years). They are the evidence base for the SORA OSOs #02, #03, #07 (`sora`).

## 11. What this plan does not do

It does not assert conformance to any design or production standard (no OSO #04 claim), it has not been applied to any article,
and the ASSUMED intervals above are the owner's decisions to make.

Generated by `make_26e_qa.py`; MTOW bound to `pd` ({pd.MTOW:.2f} kg).
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
