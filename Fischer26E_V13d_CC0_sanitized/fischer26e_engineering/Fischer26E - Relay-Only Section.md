## Relay-only airframe (fischer26e_ro.py, page F.E-RO) - revision 6, numbers re-run on the revision 7 baseline

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


The aircraft is a flying mast: no cooled-MWIR/EO turret (3.97 kg), no 25 W cryocooler, no gimbal power. It is re-converged through pd.size_design and re-frozen with pd's own sections 8-10, per radio tier, at 1.5 h on station. Baseline (rev 7): Tier B8, 65.08 kg frozen (64.83 kg converged), 4.70 m2, 12S20P, 183.5 W. The descent is pd's derived glide-down; no SITL energy is added.

| Tier | Converged (kg) | Frozen (kg) | Wing (m2 / m) | Pack | Hotel (W) |
|---|---:|---:|---|---|---:|
| A | 41.10 | 41.36 | 3.00 / 5.48 | 12S12P, 144 cells, 2,820 Wh | 71.3 |
| B1 | 47.54 | 48.37 | 3.45 / 5.87 | 12S15P, 180 cells, 3,525 Wh | 120.3 |
| B8 | 48.24 | 48.70 | 3.50 / 5.92 | 12S15P, 180 cells, 3,525 Wh | 140.9 |
| B+ | 46.47 | 46.90 | 3.35 / 5.79 | 12S14P, 168 cells, 3,290 Wh | 108.3 |

- 25-36% lighter than the frozen 65.08 kg baseline. The camera path costs 26-28% of the mapping aircraft at the same tier (mass alone about 13 kg, drag about 2 kg, camera power 1.4 kg).
- The turret cannot be unbolted from the frozen airframe: static margin falls to 0.025-0.028 MAC (gate 0.05). Fix: pack forward 101-109 mm into the freed nose, or 1.21-1.30 kg of nose ballast.
- Hold ladder (converged kg at 1.5 / 2 / 3 h): A 41.1 / 47.5 / 66.1; B1 47.5 / 55.2 / 77.8; B8 48.2 / 56.2 / 79.5; B+ 46.5 / 53.9 / 75.8. Marginal 12.8-15.9 kg/h (1.5 to 2 h), 18.6-23.3 kg/h (2 to 3 h). Mapping aircraft 18-22 and 28-33.
- Ops: no cooldown, cycle 213.5-213.7 vs 221 min; 4 aircraft per station at 1.5 h, 3 at 2 h and 3 h.
- Launcher: exit speed about 17.5 m/s unchanged; KE 6.4-7.6 kJ vs 10.0 kJ; 26-M rail work margin 0.90 baseline (short) vs 1.19-1.42.
- Price (first unit, option D re-sized, Ukrainian labour): A 17.6-43.3k, B1 21.4-49.8k, B8 21.4-49.9k, B+ 21.0-49.1k EUR; baseline option A (EU labour) 60.3-141.9k; turret row 44-51% of it. Attrition at 5% loss: Tier A EUR 15.8-39.0k per station-day.
- Open: wing, pod, recovery and harness are rows scaled, not re-run (R-RO-2); the glide-down to be checked in SITL (R-RO-3); Tier A 8 W radio draw ASSUMED upstream.
