#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter AJ.md from fischer26e_aj.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_aj as aj

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter AJ.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        aj.main()
    return buf.getvalue()


def main():
    listing = capture()
    E = aj.JAMMER_ERP_W
    hops = "\n".join(f"| {r['name']} | {r['d']/1e3:.1f} | {r['S']:.1f} | {r['margin']:.1f} | {r['JS_tol']:+.1f} | "
                     + " | ".join(aj.so_txt(r['standoff'][e], 1).strip() for e in E) + " |" for r in aj.MESH_ROWS)
    mit = "\n".join(f"| {n} | {db:.1f} | " + " | ".join(aj.so_txt(so[e], 1).strip() for e in E) + f" | {note} |"
                    for n, db, note, so in aj.MITIGATION_ROWS)
    fit = "\n".join(f"| {i} | {db:.1f} | {kg:.3f} | {w:.1f} | {eur:,.0f} | {b} |" for i, db, kg, w, eur, b in aj.FIT)
    md = f"""<a id="fischer26e-aj"></a>
<!-- page: /chapters/fischer26e-aj.html | slug: fischer26e-aj -->

```yaml
id: "F.E-AJ"
title: Fischer 26E — Anti-jamming: the links and the navigation under a jammer
cluster: FISCHER26
source: /chapters/fischer26e-aj.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-RELAY", "F.E-NAV", "F.E-FCS", "F.E-OPS"]
related: ["F.E-MODES", "F.E-FTP", "F.E-ICD"]
influences: ["F.E-RELAY", "F.E-NAV", "F.E-ICD"]
status: reference
trl: 2
```

## Fischer 26E — Anti-jamming

*Source page:* `/chapters/fischer26e-aj.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-AJ
*Summary:* The jammer put into every link budget: for the mesh's ground and air-to-air hops, the C2 link and GNSS, the jammer power that breaks the link and the stand-off at which a 1/10/100/1,000 W jammer does it; each mitigation the aircraft can carry or fly as decibels and a cost (rate, power, directional and sectored antennas, the airframe as a shield, altitude, band agility, mesh re-routing); GNSS beyond the CRPA (L5, the shield, the inertial grade); the jammer as a target the mesh locates by power ratio; buffer-and-burst against a reactive jammer; and a recommended anti-jamming fit with its mass, power, price and station cost. Computed by `fischer26e_aj.py`; this page is generated from it. Every decibel of waveform gain and airframe shielding is ASSUMED until R-AJ-1 and R-AJ-3 are measured.

> **KEY TAKEAWAY:** A link that closes with the design margin in a quiet band tolerates a jammer only to the level of its own wanted signal: the baseline mesh's lowest operating point sits at the noise floor (SNR_req {aj.snr_req_db(aj.PT_BASE):.1f} dB, from `sys`'s derived sensitivity), so its J/S tolerance is {aj.BASE_AC['JS_tol']:+.1f} dB and a {E[2]:.0f} W ground jammer anywhere inside the station's {aj.LOS_JAMMER_M/1e3:.0f} km line of sight breaks the ground hop at the disk edge, and breaks the air-to-air hop at the design spacing from {aj.BASE_A2A['standoff'][E[2]]/1e3:.0f} km. The C2 link (J/S tolerance {aj.C2_J_MAX_DBM - aj.C2_S_DBM:+.0f} dB) is the first thing any jammer takes, which is why the policy (`nav`) does not depend on it. The altitude that buys the reach puts every jammer in view; what the aircraft can do is stack decibels at the receiver: a sectored pod antenna (+{aj.G_SECTOR_DBI - aj.G_AC_DBI:.0f} dB), a top-of-wing antenna for the air-to-air hop shielded by the airframe (+{aj.AIRFRAME_SHIELD_DB:.0f} dB, ASSUMED, R-AJ-3), the waveform's processing gain (+{aj.PROCESSING_GAIN_DB:.0f} dB, ASSUMED, R-AJ-1), a directional antenna at the ground user (+{aj.G_GCS_DBI - aj.G_AC_DBI:.0f} dB). Stacked, the {E[2]:.0f} W jammer must be inside {aj.STANDOFF_STACK_AC[E[2]]/1e3:.0f} km to break the ground hop and {aj.STANDOFF_STACK_A2A[E[2]]/1e3:.1f} km to break the air-to-air hop; the mesh then survives a jammed node through its neighbours' hops to {aj.REACH_N1_M/1e3:.0f} km. GNSS: L5/E5a buys {aj.L5_POWER_ADV_DB + aj.L5_CHIP_ADV_DB:.0f} dB against the jammers that stop at L1, and a top-mounted CRPA with the shield takes the {E[2]:.0f} W denial stand-off from {aj.GNSS_STANDOFF_BARE[E[2]]/1e3:.0f} km (bare) to {aj.GNSS_TOP_SHIELD_STANDOFF[E[2]]/1e3:.1f} km. A tactical IMU buys {aj.DR_GAIN_IMU:.0%} of the dead-reckoning rate (the wind term is the floor) and is left out. The mesh itself locates a jammer by power ratio to ±{aj.JAMMER_FIX['sigma_x']/1e3:.0f} km between two nodes, with no timing and no GNSS (R-AJ-5). The recommended fit is {aj.FIT_KG:.2f} kg, {aj.FIT_W:.0f} W, about EUR {aj.FIT_EUR:,.0f} and {aj.FIT_DT_H*60:+.1f} min of station, leaving {aj.FIT_MARGIN_LEFT_H*60:+.1f} min over the requirement; what the mesh must survive is the operator's to state (R-AJ-2).

### The jammer in the link budget (baseline radio, base rate; stand-off in km inside which the jammer breaks the hop)

| hop | d km | S dBm | margin dB | J/S tol dB | 1 W | 10 W | 100 W | 1,000 W |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{hops}

### Mitigations (ground hop, aircraft receiving)

| mitigation | dB | 1 W | 10 W | 100 W | 1,000 W | cost / note |
|---|---:|---:|---:|---:|---:|---|
{mit}

### The fit

| item | dB | kg | W | EUR | basis |
|---|---:|---:|---:|---:|---|
{fit}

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
