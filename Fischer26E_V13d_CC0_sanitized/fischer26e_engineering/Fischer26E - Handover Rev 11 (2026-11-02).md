# HANDOVER: Fischer 26E engineering package, after revision 11 (2026-11-02)

Baseline: this tree; read the rev 8-10 handovers first. Operator: "it needs to be measured" (the cell). The aircraft is unchanged.

## Done
* **`fischer26e_cell.py` (new):** the chain from the announced 372 Wh/kg to the 250 Wh/kg flown; the cell's duty (climb 4.59 A =
  0.72 C mean, station 1.58 A = 0.25 C, burst 4.2 A, glide 0.03 A; +25 / +5 / -20 / -40 soak / +45 C); twelve tests with an
  acceptance number each from the package (C2 >= 23.04 Wh; C3 >= 17.26 Wh per cell above 3.0 V on the profile; C4 <= 20 mOhm and
  the 1.8 cold factor; C6 re-sets DOD_USABLE to the measured knee; C7 the 0.5 C / +5 C charge rules; C12 propagation on a 1S20P
  module); the fade budget (97.0% of the announcement holds 1.5 h at zero margin: the cell may fade 3.0%, which at an ASSUMED
  0.03%/cycle is 101 cycles and 9.9 packs per 1,000-sortie airframe); sensitivity (71.8 kg at 90%, 82.9 kg at 80% through
  pd.size_design); sample 30 cells from 2 lots, the equipment, a 14-day screen and a 26-day life test; the mapping from each measured
  quantity to the pd/env/sys/ops symbol it replaces. R-CELL-1 to -5.
* **`cell_bench_reduce.py` (new, not in the build):** reads the bench CSV (`--format` prints the header) and prints
  BASELINE_CELL['mass'/'Ah'/'Wh_kg'/'R_dc'], env.R_COLD_FACTOR, pd.DOD_USABLE from the knee, fade per cycle; tested on a synthetic
  file in `TestCellMeasurement`.
* Claims 221 (2 new, both live from pd), tests 96 (5 new), pages 28.

## What does not close
1. Nothing is measured. This revision is the specification and the tool; the bench is the operator's.
2. The fade budget is 3.0% of energy: the operator should decide, before the cells are ordered, whether to buy more margin with a
   heavier aircraft (section 5) or accept ~100-cycle packs; C8 gives the real number.
3. The fade-per-cycle, the sample size, the durations and the cost are ASSUMED planning figures.
4. Everything open from revisions 8-10 (the frozen hardened aircraft, R-NAV-4, R-AJ-1/3, R-HARD-4).

## Facts to carry
* When the measurement arrives: run cell_bench_reduce.py, paste its symbols into the owners (section 7 of cell), re-run the pd/mass
  loop (REBASELINE-6 recipe), re-pin the claims (`provable_claims.py --snapshots` lists them), re-run the gates. That is R-CELL-5.
* `cell` imports pd, sd, sys, env, relay, flutter, ops; runtime about 85 s (size_design at six fractions).

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
