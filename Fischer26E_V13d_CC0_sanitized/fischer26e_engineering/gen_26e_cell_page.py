#!/usr/bin/env python3
"""Generate out/Fischer26E - Chapter CELL.md from fischer26e_cell.py."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owner_line
import fischer26e_pd as pd
import fischer26e_cell as cell

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "Fischer26E - Chapter CELL.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cell.main()
    return buf.getvalue()


def main():
    listing = capture()
    tests = "\n".join(f"| {tid} | {p} | {n} | {cond} | {read} | {acc} | {repl} |" for tid, p, n, cond, read, acc, repl in cell.TESTS)
    sens = "\n".join(f"| {f:.0%} | {t:.3f} | {d:+.1f} | {(format(m, '.1f') if m else 'no fixed point')} |" for f, t, d, m in cell.SENS)
    md = f"""<a id="fischer26e-cell"></a>
<!-- page: /chapters/fischer26e-cell.html | slug: fischer26e-cell -->

```yaml
id: "F.E-CELL"
title: Fischer 26E — The cell measurement: test matrix, acceptance numbers, the fade budget
cluster: FISCHER26
source: /chapters/fischer26e-cell.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-ENV", "F.E-RELAY", "F.E-FLUTTER", "F.E-OPS"]
related: ["F.E-INSTALL", "F.E-MFG", "F.E-FTP"]
influences: ["F.E-PD", "F.E-ENV", "F.E-SYS", "F.E-OPS"]
status: reference
trl: 2
```

## Fischer 26E — The cell measurement

*Source page:* `/chapters/fischer26e-cell.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-CELL
*Summary:* "It needs to be measured" (operator, 2026-11-02). The package cannot measure the cell; this module turns its own numbers into the measurement: the chain from the announced {cell.WH_KG_CELL:.0f} Wh/kg to the {cell.WH_KG_FLOWN:.0f} Wh/kg actually flown, the current and temperature profile the cycler must replay, twelve tests with an acceptance number each derived from the mission, the fade budget, the sensitivity of the aircraft to what the cell delivers, the sample, the equipment and the duration, and the mapping from each measured quantity to the package symbol it replaces. `cell_bench_reduce.py` reads the bench's CSV and prints those symbols. Computed by `fischer26e_cell.py`; this page is generated from it.

> **KEY TAKEAWAY:** The mission needs {cell.FRAC_NEEDED_ZERO_MARGIN:.1%} of the announced cell energy at zero margin: the 5% design margin on station time is a **{cell.FADE_BUDGET:.1%} margin on energy** because the climb and the glide are fixed costs, so the cell may deliver {cell.FADE_BUDGET:.1%} less than announced, new or aged, before the 1.5 h fails. That makes the cycle-life test (C8) a hard, short number: at an assumed {cell.FADE_PER_CYCLE_CLASS:.2%}/cycle the cell reaches the budget in {cell.CYCLES_TO_FADE_BUDGET:.0f} cycles, about {cell.PACKS_PER_AIRFRAME_LIFE:.0f} packs per {cell.SORTIES_LIFE}-sortie airframe life. The screen (C1–C7, C9–C11, {cell.N_CELLS_SAMPLE} cells from {cell.N_LOTS} lots, {cell.T_SCREEN_DAYS} days) answers whether the cell exists at the announced energy and delivers the mission profile ({cell.E_PROFILE_WH_CELL:.2f} Wh per cell above {cell.sysm.V_CELL_CUT_SOFT:.1f} V) at +25, {cell.T_PACK_SET_C:+.0f} and {cell.T_CELL_RATED_MIN_C:+.0f} °C; the life test runs about {cell.T_LIFE_DAYS:.0f} days behind it. At 90% of the announcement the 1.5 h aircraft is {cell.resized_mtow(0.90):.1f} kg, at 80% {cell.resized_mtow(0.80):.1f} kg. Every measured quantity enters the package only through the reducer's printed symbols and a re-run of the pd/mass loop (R-CELL-5); no number is typed in.

### The test matrix

| id | purpose | cells | conditions | read | acceptance | replaces |
|---|---|---:|---|---|---|---|
{tests}

### Sensitivity to delivered energy

| delivered | station h (frozen) | vs 1.5 h, min | 1.5 h aircraft kg |
|---:|---:|---:|---:|
{sens}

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
