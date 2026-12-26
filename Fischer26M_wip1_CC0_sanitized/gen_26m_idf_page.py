#!/usr/bin/env python3
"""Generate out/pages_fischer26m_idf.md from fischer26m_idf.py.

Also writes the CG lookup table the flight code reads, beside the page:
out/26m_cg_table.csv. The table is a function of the composed weight statement,
so it is rewritten on every build and `test_26m.py` fails if the copy on disk
is not byte-identical to what the module produces now.

Modelled on `gen_26m_mass_page.py`: `OUT` is resolved to `out/` beside the
sources, the module is run once and every number in the prose is read back out
of it. No figure on this page is typed.
"""
import contextlib
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_sys as sysm
import fischer26m_mass as ms
import fischer26m_idf as idf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_idf.md")
OUT_TABLE = os.path.join(HERE, "out", "26m_cg_table.csv")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        idf.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()
    bs = idf.beacon_state()
    rd = idf.beacon_radius()
    w, wo = bs["with"], bs["without"]
    rp = idf.tandem_min_interval_s()
    spacing, settle = idf.separation_symbols()
    cg = idf.cg_table()
    bays = idf.bay_cases()
    jt = idf.jettison_state()
    hd = idf.decision_altitude_m()
    fault_bad = [r for r in cg["fault"] if not (r["ok_aft"] and r["ok_fwd"])]
    nom_bad = [r for r in cg["nominal"] if not (r["ok_aft"] and r["ok_fwd"])]
    worst_fault = min(cg["fault"], key=lambda r: r["sm_lat"])
    r_open4 = idf.bay_radius(pd.STORES_N)
    r_open0 = idf.bay_radius(0)
    r_hung = idf.bay_radius(0, hung=True)
    a, s = jt["stores aboard"], jt["stores jettisoned"]
    tab = dict(idf.wiring_bypass_table())

    md = f"""<a id="fischer26m-idf"></a>
<!-- page: /chapters/fischer26m-identification.html | slug: fischer26m-identification -->

```yaml
id: "F.M-IDF"
title: Fischer 26-M — Identification, Release Gate and Store-Release Data
cluster: FISCHER26
source: /chapters/fischer26m-identification.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-MASS", "F.M-SYS", "F.M-CAV", "F.M-DYN", "F.M-REC", "F.M-INSTALL", "F.M-SIG", "F.M", "IFF.F1"]
related: ["F.BM", "F.LE-IFF", "AP.3"]
influences: ["F.M-MASS", "F.M-SYS"]
status: reference
trl: 2
```

## Fischer 26-M — Identification, Release Gate and Store-Release Data

*Source page:* `/chapters/fischer26m-identification.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-IDF

*Summary:* The 26-M side of the 2026-10-06 handover, section 4. The aircraft now carries the SWEUKR option-C identification beacon, booked in `sys` and `mass`; the release path has an identification gate with its decision logic, its computed keep-out inflation and a check of where in the chain it must sit; the two separation symbols AP.3 holds without values have analysis bounds; the CG envelope is a lookup table by release step and fuel band, plus every hung-store state; the empty and stuck-open bay cases and the engine-out jettison policy are priced from the same integrators the published radius comes from. Computed by `fischer26m_idf.py`; this page is generated from it.

> **KEY TAKEAWAY:** The beacon costs **{n(sysm.BEACON_MASS * 1000, 0)} g** (every part's mass is ASSUMED — no document states one), **{n(bs['p_conv_w'])} W** through the DC/DC and **{rd['without'] - rd['with_']:.2f} km** of radius ({n(rd['without'])} → {n(rd['with_'])} km), of which {rd['without'] - rd['mass_only']:.2f} km is its mass and {rd['without'] - rd['power_only']:.2f} km is the shaft power the alternator draws for it. The aft gate on the adjudicated lattice still **closes**, at {w['lat']['sm_aft'] * 100:.3f}% against {idf.SM_GATE * 100:.0f}%, but only because the forward parts pay back what the tail antenna spends: the tail station has **{n(bs['slack_tail_lat'] * 1000, 0)} g** of slack and the antenna is {n(sysm.BCN_MASS_ANT_868 * 1000, 0)} g. **The 26-M is a tractor**, so the 'nose' antenna of the SWEUKR layout note has nowhere to go. The release gate was wired to nothing; the truth table shows **{tab['gate in series with BOTH paths']} bypass states if it sits in series with both release paths and {tab['gate on path A only']} if it sits on one**. And the airframe settles part of the jettison question that the handover calls doctrine: **recovery with the stores aboard loads the airbag to {jt['rec']['n_abort']:.2f} g against a {sd.N_LIMIT_POS:.2f} g limit**, so stores-before-recovery is a requirement, not a preference.

### 1. The beacon, booked

The hardware is SWEUKR's default build: an ESP32-C3 on ESP-NOW plus two UART LoRa modules (433 MHz and 868/915 MHz), a {sysm.BCN_FRAME_BYTES}-byte frame every {sysm.BCN_PERIOD_S:.0f} s at SF{sysm.BCN_SF}/{sysm.BCN_BW_HZ / 1e3:.0f} kHz. The airtime this package computes, {sysm.BCN_AIRTIME_S * 1000:.1f} ms, equals SWEUKR's own figure for the same frame. Average load {n(sysm.BCN_P_AVG_W)} W on the bus, peak {n(sysm.BCN_P_PEAK_W)} W for {sysm.BCN_AIRTIME_S * 1000:.0f} ms. It is an essential load in every phase because the fleet-wide requirement has no off state.

| | without | with | change |
|---|---:|---:|---:|
| MTOW, kg | {n(wo['mtow'], 3)} | {n(w['mtow'], 3)} | {w['mtow'] - wo['mtow']:+.3f} |
| aft CG limit, % MAC | {wo['hb']['aft'] * 100:.3f} | {w['hb']['aft'] * 100:.3f} | {(w['hb']['aft'] - wo['hb']['aft']) * 100:+.3f} |
| aft static margin, lattice, % | {wo['lat']['sm_aft'] * 100:.3f} | {w['lat']['sm_aft'] * 100:.3f} | {(w['lat']['sm_aft'] - wo['lat']['sm_aft']) * 100:+.3f} |
| radius, km | {n(rd['without'])} | {n(rd['with_'])} | {rd['with_'] - rd['without']:+.2f} |

### 2. The release gate

`release_decision()` raises without a fratricide radius, because that radius is doctrine and nothing here computes it. The terms this package does compute: {idf.gate_latency_s() * 1000:.0f} ms of gate latency is {n(idf.V_CR * idf.gate_latency_s(), 1)} m of aircraft travel at cruise, and a contact's age widens the block at the assumed {idf.V_FRIEND_MAX:.0f} m/s and never lifts it. Blocked states that still release, by wiring: operator display only **{tab['operator display only (no path)']}**, one path only **{tab['gate on path A only']}**, in series with both **{tab['gate in series with BOTH paths']}**. Two release paths are redundancy for release success, so only a gate in the common arm/enable ahead of the split is a gate.

### 3. Separation timing

Tandem stations: simultaneous release converges to {n(rp['rows'][0][1], 3)} m inside the {n(rp['gate'], 2)} m gate and the first interval that clears it is **{spacing * 1000:.0f} ms**; the abreast pair is clean at {n(rp['abreast'], 3)} m. Short-period 2% settling after a pair leaves: **{n(settle)} s**. Both are lower bounds that a test may only raise.

### 4. The CG table

{len(cg['nominal'])} nominal rows (release step × {idf.N_FUEL_BANDS} fuel bands), {len(cg['fault'])} fault rows (all sixteen subsets of stores). Nominal rows outside the gate: **{len(nom_bad)}**. Fault rows outside the gate: **{len(fault_bad)}** — the worst is **{worst_fault['label']}** at {n(worst_fault['fuel'])} kg, {worst_fault['sm_lat'] * 100:.2f}% aft margin: with the forward pair gone and the aft pair hung the aircraft is tail-heavy. The table is written to `out/26m_cg_table.csv` by this generator and the lookup rule never interpolates.

### 5. Empty and stuck-open bays

The published radius already carries every bay open, because the design has no doors. With every door working the radius would be {n(r_open0)} km against {n(r_open4)} km; each door stuck open gives back {(r_open0 - r_open4) / pd.STORES_N:.2f} km. With all stores hung: **{n(r_hung)} km**.

### 6. Jettison under engine-out

Engine-out glide from {pd.CRUISE_ALT:,.0f} m: {n(a['range_km'], 1)} km with the stores aboard, {n(s['range_km'], 1)} km without. Decision altitude {n(hd, 0)} m AGL. Three doctrine inputs are named and left open: the fratricide radius, the behaviour with no picture, and the override on a blocked jettison.

### 7. What this does not close

Nothing here is measured. Every beacon mass is assumed, both antenna stations are placeholders, the gate is arithmetic and not a safety case, and whether the 26-M also carries an identification receiver is open.

### 8. Data provenance

**CALCULATED / ASSUMED**, computed by `fischer26m_idf.py` and re-runnable. Beacon cadence, supply and current are SWEUKR's, cited in the source; the masses, the C3 and listen currents, the scan period and the fastest-friendly speed are marked ASSUMED there. Mass, CG, radius and glide are `mass`, `cav`, `dyn` and `rec`, imported.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [Fischer 26-M](/chapters/fischer26m.html) · [26-M Operations](/chapters/fischer26m-operations.html) · [Honesty Standard](/chapters/honesty-standard.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    with open(OUT_TABLE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(idf.cg_table_csv())
    print(f"wrote {OUT}  ({len(md):,} chars)")
    print(f"wrote {OUT_TABLE}")


if __name__ == "__main__":
    main()
