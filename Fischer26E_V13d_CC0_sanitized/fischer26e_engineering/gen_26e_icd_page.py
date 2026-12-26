#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter ICD.md from fischer26e_icd.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_icd as icd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter ICD.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        icd.main()
    return buf.getvalue()


def main():
    listing = capture()
    rails = "\n".join(f"| {r} | {v:.1f} | {eta:.2f} | {icd.RAIL_PEAK_W.get(r, 0.0):.0f} | {', '.join(k for k, _n, _p in icd.LOADS_BY_RAIL.get(r, []))} |"
                      for r, (v, eta) in icd.RAILS.items())
    links = "\n".join(f"| {a} | {b} | {bus} | {proto} | {rate} | {note} |" for a, b, bus, proto, rate, note in icd.DATA_LINKS)
    md = f"""<a id="fischer26e-icd"></a>
<!-- page: /chapters/fischer26e-icd.html | slug: fischer26e-icd -->

```yaml
id: "F.E-ICD"
title: Fischer 26E — Interface control document: rails, buses, channels, antennas, joints, ground
cluster: FISCHER26
source: /chapters/fischer26e-icd.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-INSTALL", "F.E-OPS", "F.E-RELAY", "F.E-REC", "F.E-NAV", "F.E-MODES", "F.E-ARDU"]
related: ["F.E-MFG", "F.E-FTP"]
influences: ["F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — Interface control document

*Source page:* `/chapters/fischer26e-icd.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-ICD
*Summary:* What plugs into what, at what voltage, on which bus, at what rate: the rails and loads (`sys`), the pack interface (`sys`/`ops`), {len(icd.DATA_LINKS)} data links with their protocols, the servo channel map (`ardu`), {len(icd.ANTENNAS)} antennas (`relay`/`sys`/`nav`), the structural joints (`sd`), the launcher and charger (`ops`) and the configuration items with their files. Composed from the owning modules by `fischer26e_icd.py`; this page is generated from it. Connector families are ASSUMED choices (R-ICD-1).

> **KEY TAKEAWAY:** One {pd.PACK['S']}S{pd.PACK['P']}P pack ({icd.V_BUS_NOM:.1f} V nominal, cut {icd.V_BUS_CUT:.1f} V) feeds the ESC directly and a PDU with regulated 48/24/12/5 V rails and the {icd.SERVO_REMOTE_V:.0f} V servo distribution; MAVLink{icd.MAVLINK_VERSION} signed at {icd.MAVLINK_BAUD} baud is the only command path into the Cube, on two routes (the Jetson, and the C2 radio without the Jetson); the Jetson's external-navigation stream feeds EK3 source set 2; ESC telemetry and a DroneCAN BMS are inputs the failsafe matrix depends on (R-ICD-2, R-ICD-3). The one configuration item that does not exist yet is named: `fischer26e_motorout.lua` (R-MODES-4).

### Rails

| rail | V | η | peak W | loads |
|---|---:|---:|---:|---|
{rails}

### Data links

| from | to | bus | protocol | rate | owner / note |
|---|---|---|---|---|---|
{links}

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
