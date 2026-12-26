#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter ARDU.md from fischer26e_ardu.py (and the
recorded SITL runs in ardupilot/sitl_results.json, if present)."""
import io, json, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_ardu as ar

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter ARDU.md")
RESULTS = os.path.join(HERE, "ardupilot", "sitl_results.json")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ar.main()
    return buf.getvalue()


def sitl_section():
    if not os.path.exists(RESULTS):
        return "No recorded SITL run is in this tree (`ardupilot/sitl_results.json` absent).\n"
    runs = json.load(open(RESULTS))
    rows = []
    nan = float("nan")

    def g(d, *ks):
        for k in ks:
            d = d.get(k) if isinstance(d, dict) else None
            if d is None:
                return nan
        return d

    for r in runs:
        m = r["metrics"]
        mah = g(m, "energy", "ardupilot_mAh")

        def est(k):     # the model's truth airspeed on station when recorded, else the autopilot's
            v = g(m, "station", "eas_truth", k)
            return v if v == v else g(m, "station", "eas", k)
        rows.append(
            f"| {r['label']} | {m['end']} | {g(m, 'launch', 'exit_eas'):.2f} / {g(m, 'launch', 'min_eas_15s'):.2f} | "
            f"{g(m, 'climb', 'mean_roc'):.2f} | {est('mean'):.2f} ± {est('std'):.2f} | "
            f"{g(m, 'station', 'P_el_truth', 'mean'):,.0f} | {g(m, 'station', 'held_h'):.2f} | "
            f"{g(m, 'station', 'alt_err', 'std'):.2f} | "
            f"{g(m, 'station', 'roll_track_err', 'std'):.2f} | {g(m, 'auto', 'alpha_max'):.1f} | "
            f"{g(m, 'canopy', 'steady_sink', 'mean'):.2f} | {g(m, 'energy', 'model_Ah'):.2f} / "
            f"{(mah if mah == mah else nan)/1000:.2f} |".replace("nan", "—"))
    head = ("| run | end | rail exit / min EAS 15 s (m/s) | climb (m/s) | station EAS, truth (m/s) | station power (W) | "
            "station held (h) | alt err σ (m) | roll tracking σ (deg) | max α (deg) | canopy sink (m/s) | "
            "Ah model / ArduPilot |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    notes = "\n".join(f"* **{r['label']}** — {r['note']}" for r in runs if r.get("note"))
    status = ("**Rev 6 status.** ArduPilot SITL and pymavlink are not installed in the build environment, so no SITL run was made "
              "for the rev 6 aircraft. Every run above is for the rev 4 aircraft and its rev 4 descent. The rev 6 descent leg "
              "(DO_CHANGE_SPEED to V_Cmax, `TECS_SINK_MAX` and `TECS_*` from `pd.DESCENT`) is derived from the polar and "
              "is not yet exercised in SITL. Re-run `ardupilot/run_sitl.py` on a machine with ArduPlane SITL before relying on it.\n\n")
    return status + head + "\n".join(rows) + "\n\n" + notes + "\n"


def main():
    listing = capture()
    params_rows = "\n".join(f"| `{n}` | {format(v, f)} | {s} |" for n, v, f, s in ar.PARAMS)
    md = f"""<a id="fischer26e-ardu"></a>
<!-- page: /chapters/fischer26e-ardupilot.html | slug: fischer26e-ardupilot -->

```yaml
id: "F.E-ARDU"
title: Fischer 26E — ArduPlane parameters and SITL model
cluster: FISCHER26
source: /chapters/fischer26e-ardupilot.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-DYN", "F.E-FCS", "F.E-PROP", "F.E-REC", "F.E-OPS", "F.E-SYS"]
related: ["F.E-RELAY"]
influences: []
status: reference
trl: 3
```

## Fischer 26E — ArduPlane parameters and SITL model

*Source page:* `/chapters/fischer26e-ardupilot.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-ARDU
*Summary:* The package as an autopilot can load it: an ArduPlane {ar.ARDU_TAG} parameter file in which every line names its source, the {pd.MTOW:.2f} kg aircraft as a flight model for ArduPilot's SITL (JSON backend, `ardupilot/sim26e.py`), two Lua scripts and the design sortie. Computed by `fischer26e_ardu.py`; this page is generated from it.

> **KEY TAKEAWAY:** `fcs`'s design law maps onto ArduPlane's controllers exactly at the scaling speed ({ar.SCALING_SPEED:.2f} m/s EAS, so ArduPlane's scaler² *is* `fcs`'s q_ref/q schedule): RLL_RATE_P {ar.RLL_P:.3f}, PTCH_RATE_P {ar.PTCH_P:.3f}, YAW2SRV_DAMP {ar.YAW_DAMP:.3f}, with the attitude loops as time constants {ar.RLL_TCONST:.3f} / {ar.PTCH_TCONST:.3f} s. The structural notches go in ArduPilot's FILT notches at {ar.NOTCH_ROLL['f']:.2f} and {ar.NOTCH_PITCH['f']:.2f} Hz with parameter Q solved through ArduPilot's own bandwidth formula; `fcs`'s second pitch notch has no slot (R-ARDU-2). The first SITL run found what the hand mapping missed: without TECS_PITCH_MAX the takeoff climb held 12.4° nose-up at 12.5 m/s EAS, **under the {ar.V_STALL_EAS:.1f} m/s stall speed**. TECS_PITCH_MAX is now ArduPilot's own rule — the WOT climb angle at cruise speed, {ar.TECS_PITCH_MAX}° — and the recorded runs below fly the sortie from rail to canopy. The runs also found two defects in the simulator bridge, not the parameter file: ArduPilot's SITL takes the JSON airspeed as true airspeed (sent as EAS, the autopilot flew 20% fast at altitude and the sortie ran out of battery early), and the first turbulence model used one scale length at every height; the history rows record both. AIRSPEED_MAX is {ar.math.floor(ar.V_MAX_EAS)} m/s, {ar.math.floor(ar.V_MAX_EAS)/ar.math.ceil(ar.V_MIN_EAS) - 1:.0%} above AIRSPEED_MIN where ArduPilot asks for 50%: the 26E has no wider speed range below V_D.

### SITL runs (recorded)
{sitl_section()}
### The parameter file
| parameter | value | source |
|---|---|---|
{params_rows}

### Listing
```
{listing}
```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(owner_line.stamp(md))
    print(f"wrote {OUT} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
