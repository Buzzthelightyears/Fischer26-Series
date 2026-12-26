#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
cell_bench_reduce.py — turn the cell bench's CSV into the package's symbols (fischer26e_cell section 7).

NOT part of the build (it reads a file). Usage:

    python3 cell_bench_reduce.py research/cell/bench.csv        # prints the symbols to put into pd / env / sys
    python3 cell_bench_reduce.py --format                       # prints the CSV format and exits

CSV, one row per sample, header:
    test,cell_id,lot,T_C,SOC,I_A,V,t_s,mass_g
  test    C1..C12 as in fischer26e_cell.TESTS
  cell_id a label; lot 1 or 2
  T_C     chamber temperature
  SOC     state of charge at the sample (C4, C5), else blank
  I_A     current, positive = discharge
  V       terminal voltage
  t_s     time since the start of the test step
  mass_g  C1 only

What it computes (per test, lot mean and 2-sigma):
  C1  mass -> BASELINE_CELL['mass'] and the pack cell fraction at the pack's own build-up (cells / pack mass)
  C2  Ah and Wh by trapezium integration of I x V over t to 2.5 V -> ['Ah'], ['Wh_kg'] (with C1's mass)
  C3  Wh above 3.0 V on the mission profile per temperature -> the cold-corner delivered fraction
  C4  R_dc = dV / dI across the 10 s pulse -> ['R_dc'] at +25 C and R_COLD_FACTOR = R(+5) / R(+25)
  C6  Wh between 3.0 V and 2.5 V -> DOD_USABLE = 1 - (Wh below the cut / Wh total)
  C8  Wh vs cycle -> fade per cycle and cycles to the fade budget
Everything else (C5, C7, C9-C12) is reported as the raw summary for the owner to read.
"""
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FORMAT = "test,cell_id,lot,T_C,SOC,I_A,V,t_s,mass_g"
V_CUT_SOFT = 3.0
V_CUT = 2.5


def mean_sd(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None, None
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / max(1, len(xs) - 1))
    return m, sd


def integrate_wh(rows, v_floor):
    """Wh delivered above v_floor by trapezium on I x V over t (rows sorted by t)."""
    rows = sorted(rows, key=lambda r: r["t"])
    wh = 0.0
    for a, b in zip(rows, rows[1:]):
        if a["V"] < v_floor:
            break
        wh += 0.5 * (a["I"] * a["V"] + b["I"] * b["V"]) * (b["t"] - a["t"]) / 3600.0
    return wh


def main():
    if "--format" in sys.argv or len(sys.argv) < 2:
        print("CSV header: " + FORMAT)
        print(__doc__)
        return
    path = sys.argv[1]
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(dict(test=r["test"].strip(), cell=r["cell_id"].strip(), lot=r.get("lot", "").strip(),
                             T=float(r["T_C"]) if r.get("T_C") else None, SOC=float(r["SOC"]) if r.get("SOC") else None,
                             I=float(r["I_A"]) if r.get("I_A") else 0.0, V=float(r["V"]) if r.get("V") else 0.0,
                             t=float(r["t_s"]) if r.get("t_s") else 0.0, mass=float(r["mass_g"]) if r.get("mass_g") else None))
    by = {}
    for r in rows:
        by.setdefault((r["test"], r["cell"], r["T"]), []).append(r)
    out = {}
    # C1
    masses = [r["mass"] for r in rows if r["test"] == "C1" and r["mass"]]
    m, sd = mean_sd(masses)
    if m:
        out["BASELINE_CELL['mass'] (kg)"] = (m / 1e3, sd / 1e3 if sd else None, len(masses))
    # C2
    whs, ahs = [], []
    for (t, c, T), rs in by.items():
        if t == "C2":
            whs.append(integrate_wh(rs, V_CUT))
            ahs.append(sum(0.5 * (a["I"] + b["I"]) * (b["t"] - a["t"]) / 3600.0 for a, b in zip(sorted(rs, key=lambda r: r["t"]), sorted(rs, key=lambda r: r["t"])[1:])))
    if whs:
        wm, wsd = mean_sd(whs)
        am, asd = mean_sd(ahs)
        out["BASELINE_CELL['Ah']"] = (am, asd, len(ahs))
        out["BASELINE_CELL['Wh'] (derived)"] = (wm, wsd, len(whs))
        if m:
            out["BASELINE_CELL['Wh_kg']"] = (wm / (m / 1e3), None, len(whs))
    # C3 per temperature
    c3 = {}
    for (t, c, T), rs in by.items():
        if t == "C3":
            c3.setdefault(T, []).append(integrate_wh(rs, V_CUT_SOFT))
    for T in sorted(c3, key=lambda x: (x is None, x)):
        wm, wsd = mean_sd(c3[T])
        out[f"C3 Wh above {V_CUT_SOFT} V at {T:+.0f} C (mission profile)"] = (wm, wsd, len(c3[T]))
    # C4 R_dc
    c4 = {}
    for (t, c, T), rs in by.items():
        if t == "C4" and len(rs) >= 2:
            rs = sorted(rs, key=lambda r: r["t"])
            dI = rs[-1]["I"] - rs[0]["I"]
            if abs(dI) > 1e-6:
                c4.setdefault(T, []).append(abs((rs[0]["V"] - rs[-1]["V"]) / dI))
    for T in sorted(c4, key=lambda x: (x is None, x)):
        rm, rsd = mean_sd(c4[T])
        out[f"R_dc at {T:+.0f} C (ohm)"] = (rm, rsd, len(c4[T]))
    if 25.0 in c4 and 5.0 in c4:
        out["env.R_COLD_FACTOR = R(+5)/R(+25)"] = (mean_sd(c4[5.0])[0] / mean_sd(c4[25.0])[0], None, min(len(c4[5.0]), len(c4[25.0])))
    # C6 knee
    knees = []
    for (t, c, T), rs in by.items():
        if t == "C6":
            tot = integrate_wh(rs, V_CUT)
            above = integrate_wh(rs, V_CUT_SOFT)
            if tot > 0:
                knees.append(1.0 - (tot - above) / tot)
    if knees:
        km, ksd = mean_sd(knees)
        out["pd.DOD_USABLE (1 - energy below the 3.0 V cut / total)"] = (km, ksd, len(knees))
    # C8 fade
    c8 = {}
    for (t, c, T), rs in by.items():
        if t == "C8":
            # convention: t_s carries the cycle number x 1e6 + seconds within the cycle; cycle = floor(t / 1e6)
            cyc = {}
            for r in rs:
                cyc.setdefault(int(r["t"] // 1e6), []).append(dict(r, t=r["t"] % 1e6))
            pts = sorted((k, integrate_wh(v, V_CUT_SOFT)) for k, v in cyc.items())
            if len(pts) >= 2 and pts[0][1] > 0:
                fade = (pts[0][1] - pts[-1][1]) / pts[0][1] / max(1, pts[-1][0] - pts[0][0])
                c8.setdefault("fade", []).append(fade)
    if c8:
        fm, fsd = mean_sd(c8["fade"])
        out["fade per cycle (fraction) -> cell.FADE_PER_CYCLE_CLASS"] = (fm, fsd, len(c8["fade"]))
    print("# cell_bench_reduce.py — symbols from", path)
    for k, (v, sd, n) in out.items():
        print(f"{k:64s} {v:12.6g}" + (f"  (sd {sd:.3g}, n {n})" if sd is not None else f"  (n {n})"))
    print("# paste into the owners named in fischer26e_cell section 7, then re-run the pd/mass loop and re-pin the claims (R-CELL-5)")


if __name__ == "__main__":
    main()
