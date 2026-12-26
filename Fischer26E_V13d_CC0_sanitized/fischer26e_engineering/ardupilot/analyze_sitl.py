#!/usr/bin/env python3
"""
analyze_sitl.py — verdicts from a run_sitl.py run directory
===========================================================

Reads `sim26e_truth.csv` (the model's own state) and `telemetry.csv` (what
ArduPlane reported) and prints the flight's figures of merit against the
numbers the package and the parameter file set. Writes `metrics.json`.

Usage: python3 analyze_sitl.py RUN_DIR
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(os.path.dirname(HERE), "out", "ardupilot")


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def stats(xs):
    if not xs:
        return dict(n=0, mean=float("nan"), std=float("nan"), min=float("nan"), max=float("nan"))
    m = sum(xs) / len(xs)
    return dict(n=len(xs), mean=m, std=math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs)), min=min(xs), max=max(xs))


def params():
    vals = {}
    for line in open(os.path.join(GEN, "fischer26e.param")):
        line = line.split("#")[0].strip()
        if line:
            k, v = line.split(",")[:2]
            vals[k] = float(v)
    return vals


def main():
    run = sys.argv[1]
    tr = load(os.path.join(run, "sim26e_truth.csv"))
    te = load(os.path.join(run, "telemetry.csv"))
    res = json.load(open(os.path.join(run, "result.json")))
    P = params()
    f = lambda r, k: float(r[k])
    out = dict(end=res.get("end"), params_wrong=res.get("params_wrong"), params_missing=res.get("params_missing"))

    # launch: from the first FLIGHT row
    i0 = next(i for i, r in enumerate(tr) if r["mode"] == "FLIGHT")
    t_exit = f(tr[i0], "t")
    first = [r for r in tr[i0:] if f(r, "t") < t_exit + 15]
    out["launch"] = dict(exit_eas=f(tr[i0], "eas"), min_eas_15s=min(f(r, "eas") for r in first),
                         min_climb_15s=min(-(f(b, "d") - f(a, "d")) / 0.1 for a, b in zip(first, first[1:])),
                         alt_15s=-f(first[-1], "d"), max_pitch_15s=max(f(r, "pitch_deg") for r in first))
    # climb: truth altitude from 15 s after the rail to the first time the aircraft is within 2% of
    # its highest altitude (the station); the throttle is not used to find it, because in turbulence
    # it saturates on station too
    fl_tr = [r for r in tr if r["mode"] == "FLIGHT"]
    h_top = max(-f(r, "d") for r in fl_tr)
    c0 = next((r for r in fl_tr if f(r, "t") >= t_exit + 15), None)
    c1 = next((r for r in fl_tr if -f(r, "d") >= 0.98 * h_top), None)
    if c0 is not None and c1 is not None and f(c1, "t") > f(c0, "t") + 10:
        climb = [r for r in fl_tr if f(c0, "t") <= f(r, "t") <= f(c1, "t")]
        dt = f(c1, "t") - f(c0, "t")
        out["climb"] = dict(mean_roc=(f(c0, "d") - f(c1, "d")) / dt, from_m=-f(c0, "d"), to_m=-f(c1, "d"),
                            t_s=dt, eas=stats([f(r, "eas") for r in climb]),
                            thr=stats([f(r, "thr") for r in climb]), TECS_CLMB_MAX=P.get("TECS_CLMB_MAX"))
    # station: telemetry on mission item 3, after 60 s settling
    st = [r for r in te if r["wp"] == "3"]
    if st:
        t_s = float(st[0]["t_boot"]) + 60
        st = [r for r in st if float(r["t_boot"]) > t_s]
        out["station"] = dict(
            eas=stats([float(r["eas"]) for r in st]),
            alt_err=stats([float(r["alt_err"]) for r in st]),
            roll=stats([float(r["roll"]) for r in st]),
            roll_track_err=stats([float(r["roll"]) - float(r["nav_roll"]) for r in st]),
            pitch_track_err=stats([float(r["pitch"]) - float(r["nav_pitch"]) for r in st]),
            xtrack=stats([float(r["xtrack"]) for r in st]),
            thr=stats([float(r["thr"]) for r in st]),
            AIRSPEED_CRUISE=P.get("AIRSPEED_CRUISE"), TRIM_THROTTLE=P.get("TRIM_THROTTLE"))
        # the same window in the model's truth: what the aircraft flew, not what the autopilot read
        a3 = [r for r in st if r["mode"] == "AUTO"]
        t0w, t1w = t_s, float((a3 or st)[-1]["t_boot"])
        trw = [r for r in tr if t0w <= float(r["t"]) <= t1w and r["mode"] == "FLIGHT"]
        if trw:
            out["station"]["eas_truth"] = stats([float(r["eas"]) for r in trw])
            out["station"]["P_el_truth"] = stats([float(r["P_el_W"]) for r in trw])   # station window only
        auto3 = [r for r in te if r["wp"] == "3" and r["mode"] == "AUTO"]
        if auto3:
            out["station"]["held_h"] = (float(auto3[-1]["t_boot"]) - float(auto3[0]["t_boot"])) / 3600.0
            out["station"]["ended_by"] = next((r["mode"] for r in te
                                               if float(r["t_boot"]) > float(auto3[-1]["t_boot"])), "end")
    # all flight: roll tracking and saturation
    fl = [r for r in te if r["mode"] == "AUTO" and float(r["alt_rel"]) > 30]
    out["auto"] = dict(roll_track_err=stats([float(r["roll"]) - float(r["nav_roll"]) for r in fl]),
                       pitch_track_err=stats([float(r["pitch"]) - float(r["nav_pitch"]) for r in fl]),
                       eas=stats([float(r["eas"]) for r in fl]),
                       alpha_max=max(f(r, "alpha_deg") for r in tr if r["mode"] == "FLIGHT"),
                       da_max=max(abs(f(r, "da_deg")) for r in tr if r["mode"] == "FLIGHT"),
                       de_range=(min(f(r, "de_deg") for r in tr if r["mode"] == "FLIGHT"),
                                 max(f(r, "de_deg") for r in tr if r["mode"] == "FLIGHT")),
                       dr_max=max(abs(f(r, "dr_deg")) for r in tr if r["mode"] == "FLIGHT"))
    # canopy
    can = [r for r in tr if r["mode"] == "CANOPY"]
    if can:
        last30 = [r for r in can if f(r, "t") > f(can[-1], "t") - 20]
        sinks = [(f(b, "d") - f(a, "d")) / 0.1 for a, b in zip(last30, last30[1:])]
        out["canopy"] = dict(release_alt=-f(can[0], "d"), release_eas=f(can[0], "eas"),
                             duration=f(can[-1], "t") - f(can[0], "t"), steady_sink=stats(sinks),
                             drift_m=math.hypot(f(can[-1], "n") - f(can[0], "n"), f(can[-1], "e") - f(can[0], "e")))
    # energy: model's Ah vs ArduPilot's mAh
    ah = f(tr[-1], "Ah")
    mah = [float(r["mah"]) for r in te if float(r["mah"]) > 0]
    out["energy"] = dict(model_Ah=ah, ardupilot_mAh=(mah[-1] if mah else None),
                         flight_s=f(tr[-1], "t") - t_exit)
    json.dump(out, open(os.path.join(run, "metrics.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
