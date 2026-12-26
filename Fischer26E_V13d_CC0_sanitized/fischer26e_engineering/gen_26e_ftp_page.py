#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter FTP.md from fischer26e_ftp.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_ftp as ftp

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter FTP.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ftp.main()
    return buf.getvalue()


def main():
    listing = capture()
    phases = "\n".join(f"| {ph} | {gate} | {what} | {acc} | {closes} | {nfl if nfl else '-'} |"
                       for ph, gate, what, acc, closes, nfl, hpf in ftp.PHASES)
    md = f"""<a id="fischer26e-ftp"></a>
<!-- page: /chapters/fischer26e-ftp.html | slug: fischer26e-ftp -->

```yaml
id: "F.E-FTP"
title: Fischer 26E — The flight-test plan: build-up from the bench to the 24 h overwatch
cluster: FISCHER26
source: /chapters/fischer26e-ftp.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-REC", "F.E-OPS", "F.E-SYS", "F.E-FLUTTER", "F.E-LAM", "F.E-NAV", "F.E-WIND", "F.E-MODES"]
related: ["F.E-ARDU", "audit-26e-completion"]
influences: []
status: reference
trl: 2
```

## Fischer 26E — The flight-test plan

*Source page:* `/chapters/fischer26e-ftp.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-FTP
*Summary:* The package's sixty-odd test requirements put in the order their dependencies force: eight ground gates, the rail campaign and nine flight phases from a {ftp.FIRST_FLIGHT_T_S/60:.0f}-minute FBWA first flight at {ftp.FIRST_FLIGHT_H_M:.0f} m to 24 h of overwatch, each with its entry gate, its acceptance numbers (the owning module's) and the requirement it closes; the programme's flights, hours, energy and the chance of losing an airframe on the way. Computed by `fischer26e_ftp.py`; this page is generated from it.

> **KEY TAKEAWAY:** No first flight before the cell, the motor, the GVT, the function drops, the chamber and the HIL are closed (R-FTP-1): every landing is a canopy landing, so {ftp.N_DROPS_FIRST_FLIGHT} function drops gate the first flight and the {ftp.N_DROPS}-drop reliability demonstration (sys's {ftp.sysm.P_CHUTE_FAIL:.0e} at 90%) runs alongside the early phases. First flights stay inside {ftp.V_MIN_EAS:.1f}–{ftp.FIRST_FLIGHT_V_MAX_EAS:.1f} m/s EAS, {ftp.FIRST_FLIGHT_BANK_DEG:.0f}° of bank and {ftp.FIRST_FLIGHT_H_M:.0f} m AGL on the handset; the envelope opens to V_Cmax {ftp.V_CMAX_EAS:.1f} m/s and never to V_D {ftp.V_D_EAS:.1f} m/s, which is cleared to {ftp.V_FLUT_REQ_EAS:.1f} m/s on the GVT-validated flutter model (R-FTP-3). As planned (counts ASSUMED) the programme is {ftp.N_FLIGHTS} flights, {ftp.HOURS:.0f} h and {ftp.N_CANOPY_LANDINGS} canopy landings for {ftp.E_PROGRAMME_WH/1e3:.0f} kWh; at sys's catastrophic rate of {ftp.LAMBDA_CAT:.1e}/FH the chance of losing an aircraft during it is {ftp.P_LOSS_PROGRAMME:.0%} (R-FTP-4). The FHA objective of {ftp.sysm.OBJ_CAT:.0e}/FH cannot be flown out; the programme proves the recovery and the autonomy and the SORA case carries the rest.

### The phases

| phase | after | what | acceptance | closes | flights |
|---|---|---|---|---|---:|
{phases}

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
