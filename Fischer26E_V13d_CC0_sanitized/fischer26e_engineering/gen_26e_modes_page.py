#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter MODES.md from fischer26e_modes.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_modes as modes

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter MODES.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        modes.main()
    return buf.getvalue()


def main():
    listing = capture()
    M = modes.S_PER_MIN
    states = "\n".join(
        f"| {ph} | {mode} | {ent} | {lv} | {(t / M if t is not None else 0):.1f}{'' if t is not None else ' (-)'} | {b[0]:.0f}–{b[1]:.0f} |"
        for ph, mode, ent, lv, t, b in modes.STATES)
    fs = "\n".join(f"| {ev} | {det} | {act} | {by} | {cost} |" for ev, det, act, by, cost in modes.FAILSAFES)
    cmds = "\n".join(f"| {nm} | {who} | {what} | {how} | {g} |" for nm, who, what, how, g in modes.COMMANDS)
    rows = "\n".join(f"| `{n}` | {format(v, f)} | {src} |" for n, v, f, src in modes.MODE_ROWS)
    md = f"""<a id="fischer26e-modes"></a>
<!-- page: /chapters/fischer26e-modes.html | slug: fischer26e-modes -->

```yaml
id: "F.E-MODES"
title: Fischer 26E — Flight-controller behaviour: modes, the sortie state machine, failsafes, the operator's command set
cluster: FISCHER26
source: /chapters/fischer26e-modes.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-FCS", "F.E-NAV", "F.E-REC", "F.E-OPS", "F.E-SYS"]
related: ["F.E-ARDU", "F.E-FTP"]
influences: ["F.E-ARDU", "F.E-FTP"]
status: reference
trl: 2
```

## Fischer 26E — What the autopilot does

*Source page:* `/chapters/fischer26e-modes.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-MODES
*Summary:* The flight controller's behaviour as a specification: the ArduPlane modes the 26E uses and the ones it never enters airborne, the sortie as a state machine (phase, mode, trigger in, trigger out, duration from `ops`, altitude band from `rec`), a failsafe matrix of {len(modes.FAILSAFES)} events with detection, action and the parameter or script that carries each, arming without GNSS, the operator's MAVLink command set, the RC handset's place (bench and flight test only) and the parameter rows `ardu` writes for all of it. Computed by `fischer26e_modes.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26E flies the whole sortie in AUTO, {modes.T_SORTIE_PLANNED_S/3600:.2f} h from the rail to the rally loiter; the operator's modes are LOITER (hold), GUIDED (go to) and RTL (recover now, to the rally point, never home). It arms without GNSS on a surveyed origin (ARMING_CHECK {modes.ARMING_CHECK_OPS}: all checks except GPS lock, GPS configuration and RC), carries no RC receiver on operations (THR_FAILSAFE 0; the handset shares the mesh radio's {modes.F_MESH_HZ/1e9:.1f} GHz band and a 65 kg aircraft at 1.3 Vs is not hand-flown), and treats every link loss as *Continue* (`nav`). Every detectable failure has one action and none of them leads to the launch site; four end in the canopy, and the Lua time ceiling {modes.T_CEILING_S/3600:.2f} h after arming is the last line against a fly-away under denial. Two scripts are still requirements, not code: the motor-out glide-to-rally (R-MODES-4) and the Jetson's degradation ladder (R-MODES-5). A flight-test overlay (`fischer26e_flighttest.param`) puts the handset, FBWA and the GPS-disable switch back for the first flights and is never loaded on an operational airframe (R-MODES-6). Mode numbers, aux functions and bitmask bits are ArduPilot facts cited to the 4.7 parameter list and re-checked against the exact build before HIL (R-MODES-7).

### The sortie as a state machine

| phase | mode | enters on | leaves on | min | m AGL |
|---|---|---|---|---:|---:|
{states}

### The failsafe matrix

| event | detected by | action | carried by | cost / note |
|---|---|---|---|---|
{fs}

### The operator's command set

| command | who | what | how | guard |
|---|---|---|---|---|
{cmds}

### Parameter rows issued to `ardu` (operations)

| parameter | value | source |
|---|---:|---|
{rows}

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
