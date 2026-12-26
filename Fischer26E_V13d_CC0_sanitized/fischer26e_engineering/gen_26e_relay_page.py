#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter RELAY.md from fischer26e_relay.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_sys as sysm
import fischer26e_relay as rl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter RELAY.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rl.main()
    return buf.getvalue()


def main():
    listing = capture()
    p = rl.PEAK
    sky20 = rl.SKY[20.0]
    md = f"""<a id="fischer26e-relay"></a>
<!-- page: /chapters/fischer26e-relay.html | slug: fischer26e-relay -->

```yaml
id: "F.E-RELAY"
title: Fischer 26E — The mesh: flying masts along the front, identification set, relay arbitration
cluster: FISCHER26
source: /chapters/fischer26e-relay.html
depends_on: ["F.E-PD", "F.E-SYS"]
related: ["F.E-ARDU", "IFF.M4", "IFF.F1", "AP.1"]
influences: ["F.E-MASS", "F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — Mesh backbone, identification set and relay arbitration

*Source page:* `/chapters/fischer26e-relay.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-RELAY
*Summary:* The 26E as a line of flying masts backhauling to Delta (spacing, n-1, fleet, uplink), and what the backbone role costs the 26E and where it stops: continuous relay and the fleet identification set booked as load and mass, the burst as a peak-current case, RELAY_RESERVE computed and adjudicated, Starlink Mini pointing on a banked airframe, and `would_break_link_to()` with a link budget behind it. Computed by `fischer26e_relay.py`; this page is generated from it. Revision 5 (tiered radios, handover of 2026-10-07) on revision 4 (handover of 2026-10-06, section 3).

> **KEY TAKEAWAY:** The 26E's primary role is the mesh: a line of flying masts at {pd.H_AGL_DESIGN:,.0f} m AGL along the front, extending the ground radios forward and between nodes, so losing one node opens a gap and never isolates another. Altitude is what the mast buys: to a ground user behind a {rl.RIDGE_ILLUSTRATION[0]:.0f} m ridge a 15 m ground mast reaches {rl.MAST_VS_NODE[0][2]/1000:.1f} km, the 26E {rl.MAST_VS_NODE[1][2]/1000:.0f} km. Revision 5 budgets every link on the fleet's MANET radios by tier instead of the C2 placeholder, which was optimistic ({rl.RADII_REV4[0]/1000:.0f} km radius against {rl.RADII['A'][0]/1000:.0f} km for Tier A, {rl.RADII['B1'][0]/1000:.0f} km for the Silvus SC4400E class at 1 W, {rl.RADII['B8'][0]/1000:.0f} km at 8 W and {rl.RADII['Bp'][0]/1000:.0f} km for the SL5200 class). Spacing that survives a lost node at the {rl.MESH_T['A'][0]['rate']/1e3:.1f} kbit/s base rate is {rl.MESH_T['A'][0]['s_design']/1000:.0f} km (Tier A), {rl.MESH_T['B1'][0]['s_design']/1000:.0f} km (B), {rl.MESH_T['B8'][0]['s_design']/1000:.0f} km (B at 8 W) and {rl.MESH_T['Bp'][0]['s_design']/1000:.0f} km (B+), so a 100 km front held 24 h takes {rl.MESH_T['A'][0]['aircraft']}, {rl.MESH_T['B1'][0]['aircraft']}, {rl.MESH_T['B8'][0]['aircraft']} or {rl.MESH_T['Bp'][0]['aircraft']} aircraft. Tier A carries no Starlink, so its chain is the only backhaul and carries telemetry, not mapping (under {max(c[2] for c in rl.CHAIN['A'])/1e6:.1f} Mbit/s per node against {sysm.UPLINK_NEED_MBPS:.1f}). Against the aircraft, which is the Tier B8 baseline, the tiers move the station hotel to {rl.OVERLAY['A']['hotel']:.0f} (A), {rl.OVERLAY['B1']['hotel']:.0f} (B), {rl.OVERLAY['B8']['hotel']:.0f} (B at 8 W, the baseline) and {rl.OVERLAY['Bp']['hotel']:.0f} W (B+); the station margin to the {pd.T_ONSTATION_REQ:.1f} h requirement becomes {rl.OVERLAY['A']['margin']:+.3f}, {rl.OVERLAY['B1']['margin']:+.3f}, {rl.OVERLAY['B8']['margin']:+.3f} and {rl.OVERLAY['Bp']['margin']:+.3f} h, on the derived descent. The aircraft is re-converged on Tier B8; the other tiers are overlays on it (R-RELAY-2). The identification set is {sysm.ID_SET_KG*1000:.0f} g ({sysm.ID_RX_N} fixed-frequency receivers for {sysm.ID_SETS} channel sets, R-RELAY-5). The burst is a rail-sizing case ({p['I_cell']:.1f} A per cell against {p['I_cell_rated']:.0f} A; the 12 V converter is rated for it, R-RELAY-6). A separate RELAY_RESERVE is rejected at {rl.KG_PER_RELAY_H:.1f} kg per hour. The Starlink Mini keeps {sky20:.0%} of the above-mask sky in the 20° orbit; its tracking and re-acquisition are a flight test (R-RELAY-3).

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
