#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter NAV.md from fischer26e_nav.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_nav as nav

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter NAV.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        nav.main()
    return buf.getvalue()


def main():
    listing = capture()
    M = nav.S_PER_MIN
    chains = "\n".join(
        f"| {name} | {s:,.1f} | {nav.GEO[(name, 0.0)][2]:,.1f} | {nav.GEO[(name, 45.0)][2]:,.1f} | "
        f"{m['s_design']/1e3:.1f} | {m['aircraft'] if m['aircraft'] else '-'} | {r/1e3:.2f} |"
        for (name, s), (_n, _s, m), (_n2, _s2, r) in zip(nav.CHAINS, nav.MESH_NAV, nav.ZONE))
    js = "\n".join(f"| {erp:.0f} | {nav.STANDOFF_BARE_M[erp]/1e3:.1f} | {nav.STANDOFF_CRPA_M[erp]/1e3:.1f} |"
                   for erp in nav.JAMMER_ERP_W)
    rally = "\n".join(
        f"| {d/1e3:.0f} | " + " | ".join(f"{r['E']:.0f}" for r in row)
        + f" | {(nav.E_RTL_ALLOW_WH - row[-1]['E']) / nav.P_STATION_W * M:+.1f} |"
        for d, row in nav.RALLY_TABLE)
    params = "\n".join(f"| `{n}` | {format(v, f)} | {src} |" for n, v, f, src in nav.ARDU_POLICY_ROWS)
    md = f"""<a id="fischer26e-nav"></a>
<!-- page: /chapters/fischer26e-nav.html | slug: fischer26e-nav -->

```yaml
id: "F.E-NAV"
title: Fischer 26E — Navigation and control under denial: GNSS-denied chains, no-RTL policy, rally recovery
cluster: FISCHER26
source: /chapters/fischer26e-nav.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-FCS", "F.E-ISR", "F.E-RELAY", "F.E-OPS", "F.E-REC"]
related: ["F.E-ARDU", "F.E-SYS", "F.E-WIND"]
influences: ["F.E-ARDU", "F.E-OPS", "F.E-FTP"]
status: reference
trl: 2
```

## Fischer 26E — Navigation and control under denial

*Source page:* `/chapters/fischer26e-nav.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-NAV
*Summary:* Denial as the design case (revision 8, operator direction 2026-11-01): no satellite navigation from the rail to the canopy, both links jammed in episodes. Unaided dead reckoning integrated over the sortie, the three denied-mode chains (visual-inertial odometry anchored at the launch site, image-referenced fixes with the turret, GNSS under jamming with a CRPA) as error models with every input labelled, the mapping geolocation and the mesh spacing re-budgeted on each, and the link-denied policy: no return to home, the mission continues, every sortie ends at a pre-planned rally point. Computed by `fischer26e_nav.py`; this page is generated from it.

> **KEY TAKEAWAY:** `fcs` treats a GNSS loss as a {nav.T_LINK_OUTAGE_DESIGN_S/M:.0f}-minute contingency that ends in a return home; where the aircraft is going, GNSS is absent for the whole {nav.T_SORTIE_S/3600:.2f} h sortie and a return home gives the launch team away. On dead reckoning alone the aircraft is {nav.DR_SIGMA_STATION_M/1e3:.1f} km out (1σ) at the end of the station and {nav.DR_SIGMA_SORTIE_M/1e3:.1f} km at the canopy: the mapping product has no coordinates (CEP50 {nav.GEO_CEP50_DR_STATION_NADIR/1e3:.1f} km against {nav.GEO_CEP50_GNSS_NADIR:.1f} m with GNSS), the mesh needs {nav.FLEET_DR_STATION} aircraft per 100 km instead of {nav.FLEET_GNSS}, and the recovery zone is a {nav.ZONE_R_DR_SORTIE_M/1e3:.1f} km circle. An image-referenced fix every {nav.TRN_DESIGN_DT_S:.0f} s with the turret holds {nav.TRN_SIGMA_M:.0f} m (CEP50 {nav.GEO_CEP50_TRN_NADIR:.1f} m, fleet {nav.FLEET_TRN}, zone {nav.ZONE_R_TRN_M/1e3:.2f} km); VIO anchored at the launch site holds {nav.VIO_SIGMA_STATION_M:.0f} m on station because the climb and transit have no loop to close (CEP50 {nav.GEO_CEP50_VIO_NADIR:.0f} m). A bare GNSS antenna loses L1 to a {nav.JAMMER_ERP_W[1]:.0f} W jammer anywhere inside {nav.STANDOFF_BARE_M[nav.JAMMER_ERP_W[1]]/1e3:.0f} km; a {nav.CRPA_ELEMENTS}-element CRPA shortens that to {nav.STANDOFF_CRPA_M[nav.JAMMER_ERP_W[1]]/1e3:.1f} km against one jammer and does nothing against the fourth, so GNSS is a bonus the EKF takes when present (EK3 source set 1) and the aircraft is sized on the image chain (source set 2). The policy: link-loss actions are *Continue*, every RTL resolves to the sortie's rally point, the recovery is time-and-energy triggered with a hard ceiling {nav.T_DEPLOY_CEILING_S/3600:.2f} h after launch. The station-to-rally leg costs nothing for the first {nav.D_GLIDE_FREE_M/1e3:.0f} km into {nav.W_TRANSIT_CASES[-1]:.0f} m/s (the booked glide-down covers it) and {nav.E_RALLY_WH:.0f} Wh at the {nav.RALLY_RANGE_DESIGN_M/1e3:.0f} km design leg, {nav.DT_STATION_RALLY_H*M:+.1f} min of station against `ardu`'s 600 s RTL allowance. Every chain input is ASSUMED and ends in a requirement (R-NAV-1 to -9); nothing here has been flown.

### The chains, side by side (baseline radio {nav.RADIO}, MWIR 300 mm at nadir and 45°)

| chain | nav 1σ m | CEP50 nadir m | CEP50 45° m | mesh spacing km | aircraft / 100 km | recovery zone km |
|---|---:|---:|---:|---:|---:|---:|
{chains}

### GNSS under jamming: stand-off at which L1 is denied (J/S {nav.JS_TRACK_DB:.0f} dB, CRPA null {nav.CRPA_NULL_DB:.0f} dB, both ASSUMED)

| jammer ERP W | bare antenna km | with CRPA km |
|---:|---:|---:|
{js}

### The station-to-rally leg (ops.V_BR {nav.V_BR:.2f} m/s TAS; glide credit {nav.D_GLIDE_FREE_CALM_M/1e3:.1f} km calm, {nav.D_GLIDE_FREE_M/1e3:.1f} km into {nav.W_TRANSIT_CASES[-1]:.0f} m/s)

| station→rally km | Wh at 0 m/s | Wh at 5 m/s | Wh at 10 m/s | min of station vs ardu's 600 s RTL |
|---:|---:|---:|---:|---:|
{rally}

### The ArduPilot mapping `ardu` writes for the policy

| parameter | value | source |
|---|---:|---|
{params}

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
