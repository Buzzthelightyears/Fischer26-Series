<a id="fischer26e-prop"></a>
<!-- page: /chapters/fischer26e-propulsion.html | slug: fischer26e-propulsion -->

```yaml
id: "F.E-PROP"
title: Fischer 26E — Propulsion
cluster: FISCHER26
source: /chapters/fischer26e-propulsion.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.1"]
related: ["F.M-PROP", "F.E-SIG", "F.E-OPS"]
influences: ["F.E-PD", "F.E-SYS", "F.E-REC", "F.E-SIG"]
status: reference
trl: 2
```

## Fischer 26E — Propulsion

*Source page:* `/chapters/fischer26e-propulsion.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-PROP

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* A blade-element/momentum propeller map for a folding two-blade and three-blade family, the motor that layer 1's R-PD-MOTOR requirement asks for (the U11-II class scaled in torque and KV, solved here), a loss-model motor with its winding thermal limit, the ESC and the pack sag behind it, the powertrain equilibria at every mission flight point, and layer 1's mission re-run on the efficiencies that come out — on the re-baselined 61.6 kg, 4.45 m² aircraft. Closes R-PD-PROP. Computed by `fischer26e_prop.py`; this page is generated from it.

> **KEY TAKEAWAY:** The family now runs to 32 in and covers two-blade and three-blade props with the tip Mach a gate; the 32 in choice holds. R-PD-MOTOR is realisable: a U11-class outrunner with **2.016× the torque (9.62 Nm) and KV 81.7** delivers layer 1's 1.32× table to within **0.8%** at every density on the **32x28.8 in 3-bl**, at a torque-scaled 1.572 kg against the 1.572 kg layer 1 carries (+0 g: the torque a pair needs is set by the prop it turns). The 32x28.8 in 3-bl meets every gate (launch gradient 0.103 against 0.08, hot-corner climb 1.73 m/s against 1.5, tip M 0.397 against 0.5). On 61.6 kg the cruise efficiency is **0.798** [0.767 .. 0.808] against layer 1's 0.798 snapshot (inside the 0.010 tolerance), and on the full chain the aircraft holds station **1.60 h** [1.47 .. 1.66] against layer 1's 1.60: the 1.5 h requirement is **met by +0.10 h at nominal and FAILED at the low band**. Launch releases at gradient 0.103 (met against 0.08; on the U11 it would be 0.006); the winding verdict, the hot-climb current limit and the rail dwell are now `fischer26e_install.py`'s (one thermal model, on this file's losses; A-46) — this file evaluates its copper at 138 °C (static ISA) / 195 °C (ISA+35); R-PROP-5 is now the ESC loss map on the bench.

### 1. The propeller family and the choice

A folding three-blade, because the aircraft is recovered under a parachute onto an airbag with the pusher hub at the back of the pod, glides down from 3,200 m AGL prop-folded, and must clear the 1.634 m boom spacing (the 32x28.8 in 3-bl leaves 386 mm to each boom). Constant geometric pitch on the chord line, a stated parabolic chord law (solidity 0.0979, blade aspect ratio 8.29), Clark-Y class section. 6 diameters (22–32 in) at 5 pitch ratios and 2 blade counts were screened, each prop on its own R-PD-MOTOR motor (the similarity laws applied per prop, the chosen pair then solved exactly); the rule is the lowest cruise electrical power among those that hold cruise below the modulation ceiling, deliver layer 1's WOT table at both ends to within 3%, make the launch gate (gradient ≥ 0.08), keep the tip Mach at every screened WOT point (launch, static, hot corner, ISA climb at 4,700 m) inside the section model's 0.5, and hold 1.5 m/s at the hot mountain corner (an ASSUMED operational floor). On the exact motor the chosen pair's gate verdict is unchanged.

| Prop | P/D | η cruise | P_el W | launch gradient | static N | static T_w °C | tip M | corner RoC m/s | verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 22x13.2 in | 0.60 | 0.706 | 1391 | 0.085 | 126.9 | 163 | 0.676 | 1.32 | tip M 0.676 > 0.5; corner RoC 1.32 < 1.5 |
| 22x15.4 in | 0.70 | 0.709 | 1384 | 0.081 | 124.1 | 160 | 0.625 | 1.26 | tip M 0.625 > 0.5; corner RoC 1.26 < 1.5 |
| 22x17.6 in | 0.80 | 0.708 | 1385 | 0.078 | 121.0 | 158 | 0.587 | 1.21 | launch gradient 0.078 < 0.08; tip M 0.587 > 0.5; corner RoC 1.21 < 1.5 |
| 22x19.8 in | 0.90 | 0.704 | 1394 | 0.076 | 116.9 | 158 | 0.559 | 1.13 | launch gradient 0.076 < 0.08; tip M 0.559 > 0.5; corner RoC 1.13 < 1.5 |
| 22x22.0 in | 1.00 | 0.696 | 1408 | 0.073 | 110.8 | 159 | 0.536 | 1.04 | launch gradient 0.073 < 0.08; tip M 0.536 > 0.5; corner RoC 1.04 < 1.5 |
| 24x14.4 in | 0.60 | 0.725 | 1357 | 0.087 | 131.8 | 156 | 0.639 | 1.38 | R-PD-MOTOR table short 3.2%; tip M 0.639 > 0.5; corner RoC 1.38 < 1.5 |
| 24x16.8 in | 0.70 | 0.730 | 1348 | 0.085 | 129.9 | 153 | 0.592 | 1.37 | tip M 0.592 > 0.5; corner RoC 1.37 < 1.5 |
| 24x19.2 in | 0.80 | 0.731 | 1348 | 0.083 | 127.8 | 152 | 0.556 | 1.31 | tip M 0.556 > 0.5; corner RoC 1.31 < 1.5 |
| 24x21.6 in | 0.90 | 0.728 | 1354 | 0.081 | 124.2 | 152 | 0.529 | 1.23 | tip M 0.529 > 0.5; corner RoC 1.23 < 1.5 |
| 24x24.0 in | 1.00 | 0.722 | 1364 | 0.079 | 118.1 | 153 | 0.506 | 1.14 | launch gradient 0.079 < 0.08; tip M 0.506 > 0.5; corner RoC 1.14 < 1.5 |
| 26x15.6 in | 0.60 | 0.741 | 1331 | 0.090 | 137.1 | 152 | 0.609 | 1.49 | tip M 0.609 > 0.5; corner RoC 1.49 < 1.5 |
| 26x18.2 in | 0.70 | 0.748 | 1320 | 0.089 | 136.5 | 149 | 0.564 | 1.48 | tip M 0.564 > 0.5; corner RoC 1.48 < 1.5 |
| 26x20.8 in | 0.80 | 0.749 | 1319 | 0.088 | 134.8 | 148 | 0.530 | 1.42 | tip M 0.530 > 0.5; corner RoC 1.42 < 1.5 |
| 26x23.4 in | 0.90 | 0.747 | 1323 | 0.087 | 131.3 | 149 | 0.503 | 1.33 | tip M 0.503 > 0.5; corner RoC 1.33 < 1.5 |
| 26x26.0 in | 1.00 | 0.743 | 1331 | 0.085 | 125.1 | 150 | 0.480 | 1.24 | corner RoC 1.24 < 1.5 |
| 28x16.8 in | 0.60 | 0.754 | 1311 | 0.094 | 143.5 | 149 | 0.584 | 1.61 | tip M 0.584 > 0.5 |
| 28x19.6 in | 0.70 | 0.763 | 1299 | 0.094 | 143.1 | 147 | 0.541 | 1.58 | tip M 0.541 > 0.5 |
| 28x22.4 in | 0.80 | 0.766 | 1296 | 0.093 | 141.6 | 146 | 0.507 | 1.51 | tip M 0.507 > 0.5 |
| 28x25.2 in | 0.90 | 0.765 | 1299 | 0.092 | 138.2 | 146 | 0.480 | 1.42 | corner RoC 1.42 < 1.5 |
| 28x28.0 in | 1.00 | 0.761 | 1305 | 0.090 | 131.9 | 148 | 0.457 | 1.33 | corner RoC 1.33 < 1.5 |
| 30x18.0 in | 0.60 | 0.765 | 1296 | 0.098 | 149.6 | 147 | 0.562 | 1.72 | tip M 0.562 > 0.5 |
| 30x21.0 in | 0.70 | 0.775 | 1282 | 0.098 | 149.4 | 145 | 0.520 | 1.67 | tip M 0.520 > 0.5 |
| 30x24.0 in | 0.80 | 0.779 | 1278 | 0.097 | 148.1 | 145 | 0.486 | 1.59 | ok |
| 30x27.0 in | 0.90 | 0.779 | 1279 | 0.096 | 144.8 | 145 | 0.460 | 1.49 | corner RoC 1.49 < 1.5 |
| 30x30.0 in | 1.00 | 0.777 | 1285 | 0.095 | 138.5 | 146 | 0.437 | 1.41 | corner RoC 1.41 < 1.5 |
| 32x19.2 in | 0.60 | 0.774 | 1284 | 0.101 | 155.4 | 146 | 0.543 | 1.82 | tip M 0.543 > 0.5 |
| 32x22.4 in | 0.70 | 0.786 | 1268 | 0.102 | 155.5 | 145 | 0.501 | 1.73 | tip M 0.501 > 0.5 |
| 32x25.6 in | 0.80 | 0.791 | 1263 | 0.101 | 154.3 | 144 | 0.468 | 1.61 | ok |
| 32x28.8 in | 0.90 | 0.792 | 1264 | 0.100 | 151.2 | 145 | 0.442 | 1.55 | ok |
| 32x32.0 in | 1.00 | 0.790 | 1268 | 0.099 | 145.0 | 146 | 0.422 | 1.53 | ok |
| 22x13.2 in 3-bl | 0.60 | 0.707 | 1390 | 0.084 | 125.5 | 150 | 0.610 | 1.36 | R-PD-MOTOR table short 4.7%; tip M 0.610 > 0.5; corner RoC 1.36 < 1.5 |
| 22x15.4 in 3-bl | 0.70 | 0.716 | 1373 | 0.082 | 124.1 | 147 | 0.561 | 1.37 | tip M 0.561 > 0.5; corner RoC 1.37 < 1.5 |
| 22x17.6 in 3-bl | 0.80 | 0.719 | 1368 | 0.081 | 123.1 | 145 | 0.524 | 1.34 | tip M 0.524 > 0.5; corner RoC 1.34 < 1.5 |
| 22x19.8 in 3-bl | 0.90 | 0.718 | 1369 | 0.080 | 121.6 | 144 | 0.496 | 1.28 | launch gradient 0.080 < 0.08; corner RoC 1.28 < 1.5 |
| 22x22.0 in 3-bl | 1.00 | 0.716 | 1374 | 0.078 | 118.4 | 145 | 0.474 | 1.20 | launch gradient 0.078 < 0.08; corner RoC 1.20 < 1.5 |
| 24x14.4 in 3-bl | 0.60 | 0.723 | 1360 | 0.086 | 130.0 | 146 | 0.577 | 1.48 | R-PD-MOTOR table short 3.1%; tip M 0.577 > 0.5; corner RoC 1.48 < 1.5 |
| 24x16.8 in 3-bl | 0.70 | 0.735 | 1342 | 0.087 | 130.3 | 143 | 0.533 | 1.49 | tip M 0.533 > 0.5; corner RoC 1.49 < 1.5 |
| 24x19.2 in 3-bl | 0.80 | 0.739 | 1335 | 0.086 | 130.1 | 141 | 0.498 | 1.46 | corner RoC 1.46 < 1.5 |
| 24x21.6 in 3-bl | 0.90 | 0.740 | 1335 | 0.085 | 128.9 | 141 | 0.470 | 1.39 | corner RoC 1.39 < 1.5 |
| 24x24.0 in 3-bl | 1.00 | 0.738 | 1339 | 0.084 | 125.8 | 141 | 0.449 | 1.31 | corner RoC 1.31 < 1.5 |
| 26x15.6 in 3-bl | 0.60 | 0.737 | 1339 | 0.091 | 136.3 | 143 | 0.553 | 1.62 | tip M 0.553 > 0.5 |
| 26x18.2 in 3-bl | 0.70 | 0.750 | 1318 | 0.091 | 136.8 | 140 | 0.509 | 1.61 | tip M 0.509 > 0.5 |
| 26x20.8 in 3-bl | 0.80 | 0.756 | 1310 | 0.091 | 136.9 | 139 | 0.475 | 1.57 | ok |
| 26x23.4 in 3-bl | 0.90 | 0.758 | 1308 | 0.091 | 135.8 | 139 | 0.448 | 1.50 | corner RoC 1.50 < 1.5 |
| 26x26.0 in 3-bl | 1.00 | 0.757 | 1311 | 0.089 | 132.9 | 139 | 0.427 | 1.41 | corner RoC 1.41 < 1.5 |
| 28x16.8 in 3-bl | 0.60 | 0.747 | 1323 | 0.095 | 142.2 | 141 | 0.531 | 1.75 | tip M 0.531 > 0.5 |
| 28x19.6 in 3-bl | 0.70 | 0.763 | 1300 | 0.095 | 142.9 | 139 | 0.489 | 1.72 | ok |
| 28x22.4 in 3-bl | 0.80 | 0.771 | 1290 | 0.096 | 143.2 | 138 | 0.455 | 1.66 | ok |
| 28x25.2 in 3-bl | 0.90 | 0.774 | 1287 | 0.095 | 142.4 | 138 | 0.428 | 1.56 | ok |
| 28x28.0 in 3-bl | 1.00 | 0.774 | 1289 | 0.094 | 139.6 | 138 | 0.407 | 1.48 | corner RoC 1.48 < 1.5 |
| 30x18.0 in 3-bl | 0.60 | 0.755 | 1312 | 0.098 | 147.9 | 141 | 0.512 | 1.87 | tip M 0.512 > 0.5 |
| 30x21.0 in 3-bl | 0.70 | 0.773 | 1287 | 0.099 | 148.8 | 139 | 0.471 | 1.80 | ok |
| 30x24.0 in 3-bl | 0.80 | 0.783 | 1275 | 0.099 | 149.2 | 138 | 0.438 | 1.65 | R-PD-MOTOR table short 3.4% |
| 30x27.0 in 3-bl | 0.90 | 0.787 | 1271 | 0.099 | 148.6 | 137 | 0.411 | 1.59 | R-PD-MOTOR table short 3.5% |
| 30x30.0 in 3-bl | 1.00 | 0.788 | 1272 | 0.099 | 146.1 | 138 | 0.390 | 1.57 | ok |
| 32x19.2 in 3-bl | 0.60 | 0.761 | 1305 | 0.101 | 153.2 | 141 | 0.495 | 1.90 | ok |
| 32x22.4 in 3-bl | 0.70 | 0.781 | 1277 | 0.103 | 154.3 | 139 | 0.455 | 1.71 | R-PD-MOTOR table short 5.9% |
| 32x25.6 in 3-bl | 0.80 | 0.792 | 1263 | 0.103 | 154.9 | 138 | 0.422 | 1.66 | R-PD-MOTOR table short 6.1% |
| 32x28.8 in 3-bl | 0.90 | 0.798 | 1258 | 0.103 | 154.9 | 138 | 0.397 | 1.73 | **chosen** |
| 32x32.0 in 3-bl | 1.00 | 0.800 | 1260 | 0.090 | 142.8 | 140 | 0.366 | 1.87 | R-PD-MOTOR table short 8.9% |

The chosen **32x28.8 in 3-bl** (P/D 0.90) weighs 171 g by geometry (blades 126 g at an ASSUMED fill, hub 45 g) against the 170 g snapshot in layer 1's *motor + ESC + propeller + mount* row: **+0 g**. The best hot-corner climb in the family is the 32x19.2 in 3-bl at 1.90 m/s (every gate met). The best three-blade pair is the 32x28.8 in 3-bl at 1258 W (every gate met). The choice sits on the family's largest diameter and the tip Mach at its P/D falls with diameter (0.411 → 0.397), so a larger disc is not excluded by the model — it is simply not screened.

### 2. Section model and BEMT

Clark-Y / RAF-6 class: lift slope 5.7/rad from α₀ -3.5°, cl_max 1.30 at Re 5e+05 falling 0.25 per decade below it, cd_min 0.0085 (Re_ref/Re)^0.30 + 0.020 (cl − 0.45)², Viterna–Corrigan past stall — fits to the UIUC Clark-Y polars, valid Re 5e+04–1e+06. The blade at cruise runs Re 3.4e+04 (hub) to 2.1e+05 (tip): the inboard annuli below Re 5e+04 extrapolate the fit (R-PROP-8). BEMT in the inflow-angle residual form with Prandtl tip and hub loss, swirl, and the Buhl relation for a_w > 0.4; 24 annuli, root bracketed by a 2° scan and refined (Illinois, inside the bracket) to 1e-11 rad (worst residual at cruise 8.1e-12). The Buhl branch never fires on this prop — a 9.8%-solidity three-blade in the brake state stops at most 8.8% of the flow through the disc — and is exercised in `selfcheck()` on a synthetic turbine blade.

| J | C_T | C_P | η | stalled annuli |
|---:|---:|---:|---:|---:|
| 0.00 | 0.1658 | 0.0802 | 0.000 | 15 |
| 0.20 | 0.1606 | 0.0910 | 0.353 | 12 |
| 0.40 | 0.1432 | 0.0960 | 0.597 | 7 |
| 0.50 | 0.1283 | 0.0937 | 0.684 | 0 |
| 0.55 | 0.1189 | 0.0908 | 0.720 | 0 |
| 0.60 | 0.1088 | 0.0868 | 0.753 | 0 |
| 0.65 | 0.0981 | 0.0817 | 0.781 | 0 |
| 0.70 | 0.0871 | 0.0758 | 0.804 | 0 |
| 0.80 | 0.0641 | 0.0613 | 0.836 | 0 |

*32x28.8 in 3-bl at 3,000 rpm, 3,700 m density.* The cruise point sits at J 0.69, 2,133 rpm.

### 3. The R-PD-MOTOR motor, ESC, pack, heat

Layer 1 requires 1.32× the U11's wide-open-throttle shaft power at every density. The motor is the U11 class (KV 120, 60 A published; Rm 30 mΩ and I0 1.5 A layer 1's ASSUMED class figures) scaled by stated similarity laws: torque × kq (Rm / kq, iron loss × kq, mass × kq) and KV × kkv (KT / kkv, Rm / kkv²). kq is solved so the 32x28.8 in 3-bl meets layer 1's table at sea level (the torque rating governs there) and kkv so it meets it at 10,000 m (the back-EMF ceiling governs); the interior of the table is the check.

| | U11 class | R-PD-MOTOR | torque only |
|---|---:|---:|---:|
| KV, rpm/V | 120.0 | 81.7 | 120.0 |
| continuous torque, Nm | 4.775 | 9.624 | 9.624 |
| torque current, A | 60.0 | 82.3 | 120.9 |
| Rm at 20 °C, mΩ | 30.0 | 32.1 | 14.9 |
| mass, kg (torque-scaled) | 0.780 | 1.572 | 1.572 |

Keeping the U11's KV and scaling torque alone meets the dense end and lands between -0.0% and +119.0% of the table elsewhere; the solved pair lowers KV ×0.680 to hold the thin end exactly. ESC: conduction 15 mΩ, switching 6 mW/VA, quiescent 5 W — 0.980 at the cruise current against layer 1's flat 0.97. Pack sag on 13 mΩ moves the back-EMF ceiling from 3,908 rpm (full, unloaded) to 2,770 rpm (end of mission, 82 A); layer 1 used a flat 4,769. Cruise turns 2,133 rpm and holds to the end of the pack. The copper temperature at which the losses are evaluated is a single node with R_th 0.225 K/W at sea level and 25 m/s inflow, anchored so the 82 A rating is 110 °C at 25 °C ambient — a loss-model input, not a verdict: the winding against its 150 °C limit is judged by `fischer26e_install.py` (A-46).

### 4. Equilibria

| Point | V m/s | rpm | J | T N | η_prop | P_shaft W | I_q A | η_motor | P_el W | T_wind °C | limiter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| cruise 3,700 m ISA | 20.05 | 2,133 | 0.69 | 40.5 | 0.798 | 1018 | 39.0 | 0.923 | 1258 | 13 | thrust = drag |
| cruise, end-of-mission pack | 20.05 | 2,133 | 0.69 | 40.5 | 0.798 | 1018 | 39.0 | 0.923 | 1260 | 13 | thrust = drag |
| cruise ISA-31 | 20.05 | 2,057 | 0.72 | 40.0 | 0.811 | 989 | 39.2 | 0.927 | 1220 | -21 | thrust = drag |
| cruise ISA+35 | 20.05 | 2,222 | 0.67 | 41.6 | 0.783 | 1064 | 39.1 | 0.918 | 1315 | 52 | thrust = drag |
| launch WOT, 1.2 Vs, SL | 15.37 | 2,325 | 0.49 | 103.2 | 0.677 | 2343 | 82.3 | 0.881 | 2877 | 87 | rating |
| static WOT, SL | 0.00 | 2,515 | 0.00 | 154.9 | 0.000 | 2535 | 82.3 | 0.874 | 3131 | 138 | rating |
| climb WOT 1.3 Vs, 500 m | 17.06 | 2,403 | 0.52 | 99.9 | 0.704 | 2421 | 82.3 | 0.885 | 2958 | 82 | rating |
| climb WOT 1.3 Vs, 2,000 m | 18.37 | 2,582 | 0.53 | 99.7 | 0.704 | 2603 | 82.3 | 0.893 | 3148 | 75 | rating |
| climb WOT 1.3 Vs, 3,700 m | 20.05 | 2,810 | 0.53 | 99.4 | 0.704 | 2832 | 82.3 | 0.901 | 3391 | 67 | rating |
| corner WOT 4,700 m ISA | 21.14 | 2,957 | 0.53 | 99.2 | 0.704 | 2980 | 82.3 | 0.905 | 3549 | 62 | rating |
| corner WOT ISA+35 | 22.53 | 3,020 | 0.55 | 87.5 | 0.718 | 2746 | 74.2 | 0.904 | 3276 | 98 | torque match |
| corner WOT, +50 °C ambient | 23.68 | 3,038 | 0.58 | 76.6 | 0.733 | 2477 | 66.6 | 0.905 | 2958 | 122 | torque match |

P_el includes the 132 W hotel. The rate of climb rises with altitude (1.69 m/s at 500 m, 1.96 at 3,700 m): thinner air lets a torque-limited prop turn faster. At static WOT the losses are evaluated with the copper at 138 °C (ISA) / 195 °C (ISA+35); whether the winding holds, and for how long on the rail, is `fischer26e_install.py`'s verdict on these losses (A-46). Service ceiling 9,702 m ISA, 8,307 m ISA+35, 8,011 m on the end-of-mission pack (layer 1: 9,200 m).

### 5. The band, and what it does to the mission

| Model choice | η cruise | P_el W | η climb | RoC 3,700 m |
|---|---:|---:|---:|---:|
| nominal | 0.798 | 1258 | 0.704 | 1.96 |
| section cd_min +20% (rougher blade, lower Re than the fit) | 0.788 | 1273 | 0.699 | 1.92 |
| section cd_min -20% (cleaner blade) | 0.808 | 1243 | 0.709 | 1.99 |
| roughness +0.003 on cd (field-worn leading edge) | 0.785 | 1277 | 0.697 | 1.91 |
| pitch quoted on the flat bottom: chord-line pitch -2 deg | 0.794 | 1261 | 0.702 | 2.09 |
| cl_max -0.10 (section data scatter at Re 1e5) | 0.798 | 1258 | 0.703 | 1.96 |
| LOW: cd_min +20%, +0.003, cl_max -0.10, pitch -2 deg | 0.767 | 1301 | 0.685 | 2.04 |
| HIGH: cd_min -20% | 0.808 | 1243 | 0.709 | 1.99 |

| Construction | h on station | Δ vs layer 1 |
|---|---:|---:|
| layer 1 as published (η 0.798 / 0.704, its R-PD-MOTOR table and motor model) | 1.60 | +0.00 |
| `pd.endurance_at` with η 0.798 / 0.704 swapped in | 1.60 | +0.00 |
| … + the BEMT WOT shaft power in place of `pd.shaft_power_available` | 1.60 | +0.00 |
| **full chain**: that climb + this module's cruise P_el | 1.60 | +0.00 |
| full chain, LOW band | 1.47 | -0.13 |
| full chain, HIGH band | 1.66 | +0.05 |

Layer 1's mission is re-run by calling `pd.endurance_at()` with its `ETA_PROP_CRUISE` / `ETA_PROP_CLIMB` — and, in the third row on, `shaft_power_available` — swapped for this module's `ETA_PROP_CRUISE_BEMT` / `ETA_PROP_CLIMB_BEMT` / `SHAFT_SURROGATE` and restored afterwards; the full chain then substitutes this module's cruise electrical power (1258 W = 1018 W shaft / (0.923 × 0.980) + 132 W) into the same bookkeeping, which reproduces layer 1's 1.60 h exactly on layer 1's own numbers. The prop costs -0 W and the motor/ESC model returns -0 W; the climb costs -3 Wh.

| η band \ losses | ×0.9 | ×1.0 | ×1.1 |
|---|---:|---:|---:|
| eta LOW (0.767) | 1.57 h (1289 W) | 1.55 h (1301 W) | 1.54 h (1313 W) |
| eta nominal (0.798) | 1.62 h (1247 W) | 1.60 h (1258 W) | 1.59 h (1270 W) |
| eta HIGH (0.808) | 1.64 h (1232 W) | 1.62 h (1243 W) | 1.61 h (1255 W) |

The cruise-η band alone is worth 0.07 h, the ±10% loss band 0.03 h. Every cell uses the nominal BEMT climb (1797 Wh).

### 6. For `sig`, `rec`, `ops`

Cruise 2,133 rpm: tip 93 m/s (M 0.29), **BPF 106.6 Hz**, disc loading 78 N/m². Climb at 3,700 m: BPF 140.5 Hz, tip M 0.37. Static WOT on the rail: tip 107 m/s, M 0.31, the loudest state. An unfolded prop at V_D 24.05 m/s EAS freewheels at 1,635 rpm for 2.9 N of drag; locked, 13.4 N (27% of the airframe); a failed fold at best glide turns L/D 14.9 into 12.9 (R-PROP-6).

### 7. RE-BASELINE 2 convergence

Layer 1 carries this module's v1 outputs as CITED snapshots; each is re-derived here on the 61.6 kg aircraft. A difference outside the stated tolerance is a finding.

| Figure | this module | pd snapshot | Δ | tolerance | verdict | symbol |
|---|---:|---:|---:|---:|---|---|
| cruise eta_prop | 0.7977 | 0.7976 | +0.000 | 0.010 | inside | `pd.ETA_PROP_CRUISE` |
| climb eta_prop (mean of 3 altitudes) | 0.7039 | 0.7037 | +0.000 | 0.010 | inside | `pd.ETA_PROP_CLIMB` |
| propeller diameter, in | 32 | 32 | +0.000 | 0.000 | inside | `pd.PROP_D_IN` |
| propeller mass, kg | 0.1706 | 0.1702 | +0.2% | 5.0% | inside | `pd.PROP_MASS` |
| U11 on v1's 32x25.6 in, worst node | 1.379 | 1 | +37.9% | 3.0% | **outside** | `pd.SHAFT_WOT_TABLE` |
| R-PD-MOTOR WOT table, worst node | 1.008 | 1 | +0.8% | 3.0% | inside | `pd.shaft_power_available` |
| motor mass, kg (torque-scaled) | 1.572 | 1.572 | +0.0% | 5.0% | inside | `pd.MOTOR_MASS` |
| launch gradient at release | 0.1031 | 0.1118 | -7.8% | 5.0% | **outside** | `pd.launch_case()` |
| static thrust SL, N | 154.9 | 134.8 | +14.9% | 5.0% | **outside** | `pd.launch_case()` |
| top-of-climb RoC, m/s (A-19) | 1.956 | 1.943 | +0.7% | 5.0% | inside | `pd.climb_energy()` |
| climb energy, Wh | 1797 | 1800 | -0.2% | 5.0% | inside | `pd.MISSION` |
| on-station, h (full chain) | 1.605 | 1.602 | +0.2% | 2.5% | inside | `pd.T_ONSTATION_AVAIL` |

The WOT table node by node (1.3 Vs, ISA, W) — the table converges (worst 0.8% against 3%); the end nodes are matched by construction, the interior is the check:

| ρ kg/m³ | R-PD-MOTOR | pd table | Δ | U11 on v1's 32x25.6 in | pd U11 (v1) | torque-only |
|---:|---:|---:|---:|---:|---:|---:|
| 0.4127 | 1814 | 1814 | -0.0% | 1895 | 1374 | 3972 |
| 0.4663 | 2073 | 2061 | +0.6% | 1790 | 1561 | 3755 |
| 0.5252 | 2330 | 2311 | +0.8% | 1693 | 1750 | 3553 |
| 0.5895 | 2581 | 2562 | +0.8% | 1602 | 1941 | 3365 |
| 0.6597 | 2822 | 2810 | +0.4% | 1518 | 2129 | 3190 |
| 0.7361 | 3027 | 3009 | +0.6% | 1440 | 2280 | 3027 |
| 0.8191 | 2876 | 2863 | +0.4% | 1368 | 2169 | 2876 |
| 0.9091 | 2734 | 2726 | +0.3% | 1300 | 2065 | 2734 |
| 1.0065 | 2603 | 2598 | +0.2% | 1238 | 1968 | 2603 |
| 1.1116 | 2480 | 2478 | +0.1% | 1179 | 1877 | 2480 |
| 1.2250 | 2365 | 2365 | -0.0% | 1124 | 1792 | 2365 |

### 8. Requirements and upstream findings

R-PROP-1 thrust-stand map (static within 10% of 155 N, C_T/C_P at J 0.69 within 8%); R-PROP-2 motor dyno (η at 4.56 Nm / 2,133 rpm within 2 points of 0.923); R-PROP-3 measured cruise shaft power inside 1005–1059 W; R-PROP-4 cold chamber at -40 °C to 82 A for 10 min; R-PROP-5 the ESC loss map on the bench (the package's ESC loss model); R-PROP-6 fold confirmation; R-PROP-7 the hot-and-high launch limit; R-PROP-8 section data below Re 5e+04; **R-PROP-9 the R-PD-MOTOR motor as a part**: KV 81.7, ≥ 9.62 Nm continuous, ≤ 32.1 mΩ, ≤ 1.572 kg, its WOT table on the 32x28.8 in 3-bl within 3% of layer 1's. The upstream findings against `fischer26e_pd.py` are in the listing: `MOTOR_MASS` 1.572 → 1.572 kg, `ETA_PROP_CRUISE` 0.798 → 0.798, `ETA_PROP_CLIMB` 0.704 → 0.704, `T_ONSTATION_AVAIL` 1.60 → 1.60 h, the top-of-climb rate 1.94 → 1.96 m/s, `launch_case()`, the flat `RPM_CAP`, `PROP_FOM_STATIC` 0.70 → 0.769, and `ETA_ESC`.

### Calculator listing

```
====================================================================================
FISCHER 26E — LAYER 3 `prop`: PROPELLER MAP, MOTOR MODEL, POWERTRAIN EQUILIBRIA
====================================================================================

1. THE PROPELLER FAMILY — folding two- and three-blade, constant geometric pitch, Clark-Y class
  blades 2 (also screened: 3), hub at 15% R, solidity 0.0653 per 2 blades, blade aspect ratio 8.29 (all diameters)
  chord law c/D = 0.030 + 0.042 * 4(x-0.15)(1.10-x)/(1.10-0.15)^2  (ASSUMED planform)
  pitch law beta(x) = atan(P / 2 pi r) + 0.0 deg, chord-line datum
    x=r/R     c/D  c mm (24in)    t/c   beta P/D 0.60   beta P/D 0.70   beta P/D 0.80   beta P/D 0.90   beta P/D 1.00
     0.20  0.0384         23.4  0.118           43.68           48.09           51.85           55.08           57.86
     0.30  0.0523         31.9  0.113           32.48           36.60           40.33           43.68           46.70
     0.40  0.0626         38.1  0.108           25.52           29.12           32.48           35.61           38.51
     0.50  0.0691         42.1  0.104           20.91           24.02           26.99           29.81           32.48
     0.60  0.0719         43.8  0.099           17.66           20.37           23.00           25.52           27.95
     0.70  0.0710         43.3  0.094           15.26           17.66           19.99           22.26           24.45
     0.75  0.0691         42.1  0.092           14.29           16.55           18.75           20.91           23.00
     0.80  0.0663         40.4  0.089           13.43           15.56           17.66           19.70           21.70
     0.90  0.0579         35.3  0.085           11.98           13.91           15.80           17.66           19.48
     1.00  0.0458         27.9  0.080           10.81           12.56           14.29           15.99           17.66
  disc vs booms: boom spacing 1.634 m (layer 1), inside-to-inside 1.584 m
    22 in = 0.559 m: clearance to each boom  512.6 mm OK;  mass  72.2 g (blades 27.2 + hub 45), 3-bl  85.8 g; layer 1 row 170 g
    24 in = 0.610 m: clearance to each boom  487.2 mm OK;  mass  80.3 g (blades 35.3 + hub 45), 3-bl  98.0 g; layer 1 row 170 g
    26 in = 0.660 m: clearance to each boom  461.8 mm OK;  mass  89.9 g (blades 44.9 + hub 45), 3-bl 112.4 g; layer 1 row 170 g
    28 in = 0.711 m: clearance to each boom  436.4 mm OK;  mass 101.1 g (blades 56.1 + hub 45), 3-bl 129.2 g; layer 1 row 170 g
    30 in = 0.762 m: clearance to each boom  411.0 mm OK;  mass 114.0 g (blades 69.0 + hub 45), 3-bl 148.5 g; layer 1 row 170 g
    32 in = 0.813 m: clearance to each boom  385.6 mm OK;  mass 128.7 g (blades 83.7 + hub 45), 3-bl 170.6 g; layer 1 row 170 g

====================================================================================
2. SECTION AERODYNAMICS — Clark-Y class model with Reynolds correction and Viterna post-stall
====================================================================================
  lift slope 5.70/rad, alpha_0 -3.5 deg (chord line), cl_max 1.30 at Re 5e+05 falling 0.25/decade, cl_min -0.75
  cd_min = 0.0085 (Re_ref/Re)^0.30 + 0.020 (cl - 0.45)^2;  Viterna cd_max 1.259;  model valid Re 5e+04-1e+06, M < 0.5
         Re  cl_max  cd_min alpha_s deg  L/D max cl at L/Dmax
      5e+04   1.050  0.0170       10.22     43.5        1.027
      1e+05   1.125  0.0138       11.20     50.6        0.945
      2e+05   1.201  0.0112       12.19     59.1        0.870
      3e+05   1.245  0.0099       12.76     64.9        0.846
      5e+05   1.300  0.0085       13.49     73.1        0.796
      1e+06   1.300  0.0069       13.49     86.2        0.746
   alpha deg     -10      -5       0       4       8      12      16      20      30      45      60      90
  cl Re 1e+05  -0.630  -0.149   0.348   0.746   1.050   1.094   0.986   0.927   0.859   0.755   0.552   0.000
  cd Re 1e+05  0.0371  0.0210  0.0140  0.0155  0.0210  0.0319  0.0836  0.1450  0.3334  0.6664  0.9816  1.2592
  cl Re 3e+05  -0.630  -0.149   0.348   0.746   1.094   1.241   1.129   1.041   0.926   0.786   0.564   0.000
  cd Re 3e+05  0.0332  0.0171  0.0101  0.0117  0.0182  0.0224  0.0655  0.1274  0.3174  0.6537  0.9731  1.2592

====================================================================================
3. BEMT MAP — C_T, C_P, eta vs J at 3000 rpm, 3,700 m ISA (cruise density)
====================================================================================
  24 annuli, Prandtl tip + hub loss, swirl, Buhl for a_w > 0.4; root scan 2 deg, Illinois to 1e-11 rad; the 2-blade family, plus the chosen prop's other blade counts

  22x13.2 in     P/D 0.60   Re band at J 0.6: 2.09e+04-1.36e+05   tip M at J 0: 0.269   worst residual 1.0e-11
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.0958  0.0904  0.0825  0.0718  0.0581  0.0423  0.0340  0.0254  0.0166  0.0077 -0.0015 -0.0109 -0.0302 -0.0496
   C_P   0.0337  0.0356  0.0366  0.0361  0.0333  0.0279  0.0243  0.0202  0.0153  0.0099  0.0037 -0.0032 -0.0191 -0.0376
   eta    0.000   0.254   0.451   0.598   0.699   0.758   0.768   0.756   0.705   0.544   0.000   0.000   0.000   0.000
   stalled annuli       11       9       7       4       0       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  22x15.4 in     P/D 0.70   Re band at J 0.6: 2.09e+04-1.36e+05   tip M at J 0: 0.269   worst residual 3.6e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1016  0.0986  0.0934  0.0854  0.0741  0.0596  0.0516  0.0434  0.0349  0.0263  0.0175  0.0085 -0.0100 -0.0291
   C_P   0.0388  0.0417  0.0441  0.0450  0.0438  0.0397  0.0366  0.0328  0.0285  0.0234  0.0178  0.0114 -0.0033 -0.0210
   eta    0.000   0.236   0.424   0.569   0.676   0.751   0.776   0.793   0.798   0.785   0.737   0.593   0.000   0.000
   stalled annuli       13      12       9       7       3       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  22x17.6 in     P/D 0.80   Re band at J 0.6: 2.09e+04-1.36e+05   tip M at J 0: 0.269   worst residual 2.7e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1035  0.1029  0.1005  0.0957  0.0876  0.0757  0.0685  0.0607  0.0525  0.0442  0.0357  0.0271  0.0093 -0.0090
   C_P   0.0430  0.0468  0.0503  0.0531  0.0539  0.0518  0.0494  0.0462  0.0423  0.0378  0.0327  0.0269  0.0133 -0.0031
   eta    0.000   0.220   0.399   0.541   0.650   0.731   0.762   0.787   0.806   0.818   0.820   0.806   0.634   0.000
   stalled annuli       16      14      12      10       7       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  22x19.8 in     P/D 0.90   Re band at J 0.6: 2.09e+04-1.36e+05   tip M at J 0: 0.269   worst residual 4.8e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1022  0.1038  0.1040  0.1022  0.0976  0.0893  0.0836  0.0768  0.0693  0.0614  0.0532  0.0449  0.0278  0.0103
   C_P   0.0468  0.0509  0.0553  0.0595  0.0626  0.0631  0.0621  0.0599  0.0568  0.0528  0.0482  0.0429  0.0305  0.0153
   eta    0.000   0.204   0.376   0.515   0.624   0.707   0.741   0.769   0.793   0.813   0.828   0.836   0.822   0.669
   stalled annuli       19      17      15      12      10       6       1       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  22x22.0 in     P/D 1.00   Re band at J 0.6: 2.09e+04-1.36e+05   tip M at J 0: 0.269   worst residual 8.6e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.0987  0.1017  0.1041  0.1051  0.1038  0.0992  0.0955  0.0906  0.0845  0.0774  0.0698  0.0619  0.0455  0.0286
   C_P   0.0508  0.0546  0.0593  0.0645  0.0693  0.0725  0.0731  0.0726  0.0709  0.0680  0.0641  0.0594  0.0481  0.0342
   eta    0.000   0.186   0.351   0.489   0.599   0.684   0.719   0.749   0.775   0.798   0.817   0.833   0.850   0.835
   stalled annuli       22      20      18      15      12       9       7       4       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  24x14.4 in     P/D 0.60   Re band at J 0.6: 2.48e+04-1.61e+05   tip M at J 0: 0.294   worst residual 1.1e-11
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.0968  0.0911  0.0830  0.0721  0.0583  0.0425  0.0341  0.0255  0.0167  0.0077 -0.0015 -0.0109 -0.0302 -0.0497
   C_P   0.0339  0.0358  0.0367  0.0361  0.0332  0.0278  0.0243  0.0201  0.0152  0.0097  0.0035 -0.0034 -0.0194 -0.0379
   eta    0.000   0.255   0.453   0.600   0.703   0.763   0.773   0.763   0.714   0.556   0.000   0.000   0.000   0.000
   stalled annuli       10       9       7       4       0       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  24x16.8 in     P/D 0.70   Re band at J 0.6: 2.48e+04-1.61e+05   tip M at J 0: 0.294   worst residual 3.7e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1030  0.0997  0.0942  0.0859  0.0745  0.0598  0.0518  0.0435  0.0351  0.0264  0.0176  0.0085 -0.0100 -0.0292
   C_P   0.0392  0.0421  0.0443  0.0452  0.0439  0.0397  0.0365  0.0328  0.0284  0.0234  0.0177  0.0113 -0.0035 -0.0213
   eta    0.000   0.237   0.425   0.571   0.679   0.754   0.780   0.797   0.803   0.791   0.745   0.604   0.000   0.000
   stalled annuli       13      11       9       7       2       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  24x19.2 in     P/D 0.80   Re band at J 0.6: 2.48e+04-1.61e+05   tip M at J 0: 0.294   worst residual 3.5e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1054  0.1045  0.1018  0.0966  0.0882  0.0761  0.0687  0.0609  0.0527  0.0444  0.0359  0.0272  0.0094 -0.0090
   C_P   0.0436  0.0473  0.0508  0.0534  0.0541  0.0519  0.0495  0.0462  0.0423  0.0378  0.0326  0.0268  0.0131 -0.0033
   eta    0.000   0.221   0.401   0.542   0.652   0.733   0.764   0.790   0.810   0.822   0.825   0.812   0.645   0.000
   stalled annuli       16      14      12       9       6       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  24x21.6 in     P/D 0.90   Re band at J 0.6: 2.48e+04-1.61e+05   tip M at J 0: 0.294   worst residual 7.7e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1045  0.1058  0.1058  0.1036  0.0986  0.0899  0.0840  0.0771  0.0696  0.0616  0.0534  0.0451  0.0280  0.0103
   C_P   0.0474  0.0516  0.0560  0.0602  0.0631  0.0634  0.0622  0.0600  0.0568  0.0528  0.0482  0.0429  0.0304  0.0152
   eta    0.000   0.205   0.377   0.516   0.625   0.709   0.743   0.771   0.796   0.816   0.831   0.840   0.828   0.680
   stalled annuli       19      17      15      12       9       6       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  24x24.0 in     P/D 1.00   Re band at J 0.6: 2.48e+04-1.61e+05   tip M at J 0: 0.294   worst residual 9.0e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1012  0.1042  0.1063  0.1069  0.1052  0.1003  0.0963  0.0912  0.0849  0.0778  0.0701  0.0621  0.0456  0.0287
   C_P   0.0513  0.0553  0.0601  0.0654  0.0701  0.0732  0.0736  0.0729  0.0711  0.0681  0.0642  0.0594  0.0481  0.0342
   eta    0.000   0.188   0.353   0.491   0.600   0.685   0.720   0.751   0.777   0.800   0.819   0.836   0.854   0.840
   stalled annuli       21      20      17      15      12       9       7       2       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  26x15.6 in     P/D 0.60   Re band at J 0.6: 2.91e+04-1.89e+05   tip M at J 0: 0.318   worst residual 1.1e-11
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.0977  0.0918  0.0835  0.0725  0.0585  0.0426  0.0342  0.0256  0.0168  0.0078 -0.0015 -0.0109 -0.0303 -0.0498
   C_P   0.0341  0.0359  0.0368  0.0361  0.0332  0.0278  0.0242  0.0200  0.0151  0.0096  0.0034 -0.0035 -0.0196 -0.0382
   eta    0.000   0.256   0.454   0.602   0.705   0.767   0.778   0.770   0.722   0.567   0.000   0.000   0.000   0.000
   stalled annuli       10       8       6       4       0       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  26x18.2 in     P/D 0.70   Re band at J 0.6: 2.91e+04-1.89e+05   tip M at J 0: 0.318   worst residual 6.0e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1044  0.1008  0.0950  0.0865  0.0748  0.0600  0.0520  0.0437  0.0352  0.0265  0.0177  0.0086 -0.0100 -0.0292
   C_P   0.0396  0.0424  0.0446  0.0454  0.0440  0.0397  0.0365  0.0327  0.0283  0.0233  0.0176  0.0112 -0.0037 -0.0215
   eta    0.000   0.238   0.426   0.572   0.681   0.757   0.783   0.801   0.808   0.797   0.753   0.615   0.000   0.000
   stalled annuli       13      11       9       6       2       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  26x20.8 in     P/D 0.80   Re band at J 0.6: 2.91e+04-1.89e+05   tip M at J 0: 0.318   worst residual 6.0e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1072  0.1061  0.1031  0.0975  0.0887  0.0764  0.0690  0.0611  0.0529  0.0445  0.0360  0.0273  0.0095 -0.0089
   C_P   0.0441  0.0478  0.0513  0.0538  0.0544  0.0520  0.0495  0.0463  0.0423  0.0378  0.0326  0.0267  0.0130 -0.0035
   eta    0.000   0.222   0.402   0.544   0.653   0.734   0.766   0.792   0.813   0.825   0.829   0.817   0.655   0.000
   stalled annuli       15      14      11       9       6       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  26x23.4 in     P/D 0.90   Re band at J 0.6: 2.91e+04-1.89e+05   tip M at J 0: 0.318   worst residual 8.1e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1067  0.1078  0.1074  0.1049  0.0995  0.0905  0.0845  0.0774  0.0698  0.0618  0.0536  0.0452  0.0281  0.0104
   C_P   0.0480  0.0523  0.0567  0.0608  0.0635  0.0637  0.0624  0.0601  0.0569  0.0529  0.0482  0.0429  0.0304  0.0151
   eta    0.000   0.206   0.379   0.517   0.626   0.710   0.744   0.773   0.798   0.818   0.834   0.843   0.833   0.689
   stalled annuli       18      16      14      12       9       4       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  26x26.0 in     P/D 1.00   Re band at J 0.6: 2.91e+04-1.89e+05   tip M at J 0: 0.318   worst residual 6.3e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1037  0.1064  0.1083  0.1087  0.1066  0.1012  0.0971  0.0918  0.0853  0.0781  0.0704  0.0623  0.0458  0.0289
   C_P   0.0519  0.0561  0.0610  0.0662  0.0709  0.0737  0.0740  0.0733  0.0713  0.0682  0.0643  0.0595  0.0481  0.0342
   eta    0.000   0.190   0.355   0.492   0.601   0.686   0.721   0.752   0.778   0.801   0.821   0.838   0.857   0.845
   stalled annuli       21      19      17      14      12       8       5       1       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  28x16.8 in     P/D 0.60   Re band at J 0.6: 3.38e+04-2.20e+05   tip M at J 0: 0.343   worst residual 1.2e-11
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.0986  0.0925  0.0840  0.0728  0.0587  0.0428  0.0344  0.0257  0.0169  0.0078 -0.0014 -0.0109 -0.0304 -0.0500
   C_P   0.0344  0.0361  0.0369  0.0362  0.0332  0.0278  0.0242  0.0199  0.0151  0.0095  0.0033 -0.0037 -0.0198 -0.0385
   eta    0.000   0.256   0.455   0.604   0.708   0.770   0.783   0.775   0.729   0.577   0.000   0.000   0.000   0.000
   stalled annuli       10       8       6       3       0       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  28x19.6 in     P/D 0.70   Re band at J 0.6: 3.38e+04-2.20e+05   tip M at J 0: 0.343   worst residual 4.4e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1056  0.1018  0.0958  0.0870  0.0752  0.0603  0.0522  0.0439  0.0354  0.0266  0.0177  0.0087 -0.0100 -0.0293
   C_P   0.0399  0.0428  0.0449  0.0455  0.0441  0.0397  0.0365  0.0327  0.0283  0.0232  0.0175  0.0111 -0.0038 -0.0217
   eta    0.000   0.238   0.427   0.573   0.682   0.759   0.786   0.804   0.812   0.802   0.760   0.625   0.000   0.000
   stalled annuli       12      11       9       6       1       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  28x22.4 in     P/D 0.80   Re band at J 0.6: 3.38e+04-2.20e+05   tip M at J 0: 0.343   worst residual 5.5e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1089  0.1075  0.1042  0.0983  0.0893  0.0767  0.0693  0.0613  0.0531  0.0447  0.0362  0.0275  0.0096 -0.0089
   C_P   0.0446  0.0484  0.0518  0.0542  0.0546  0.0521  0.0496  0.0463  0.0424  0.0378  0.0326  0.0267  0.0130 -0.0036
   eta    0.000   0.222   0.402   0.544   0.654   0.736   0.768   0.795   0.815   0.829   0.833   0.822   0.665   0.000
   stalled annuli       15      13      11       9       6       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  28x25.2 in     P/D 0.90   Re band at J 0.6: 3.38e+04-2.20e+05   tip M at J 0: 0.343   worst residual 4.4e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1088  0.1096  0.1089  0.1061  0.1004  0.0911  0.0849  0.0778  0.0701  0.0621  0.0538  0.0454  0.0283  0.0105
   C_P   0.0487  0.0530  0.0574  0.0614  0.0640  0.0640  0.0627  0.0603  0.0570  0.0530  0.0483  0.0430  0.0304  0.0150
   eta    0.000   0.207   0.379   0.518   0.627   0.711   0.745   0.774   0.800   0.820   0.836   0.846   0.838   0.698
   stalled annuli       18      16      14      11       9       4       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  28x28.0 in     P/D 1.00   Re band at J 0.6: 3.38e+04-2.20e+05   tip M at J 0: 0.343   worst residual 8.9e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1060  0.1086  0.1103  0.1103  0.1078  0.1021  0.0978  0.0923  0.0857  0.0784  0.0707  0.0626  0.0461  0.0290
   C_P   0.0525  0.0569  0.0619  0.0671  0.0716  0.0743  0.0745  0.0736  0.0715  0.0684  0.0644  0.0596  0.0482  0.0342
   eta    0.000   0.191   0.357   0.493   0.602   0.687   0.722   0.753   0.779   0.803   0.823   0.840   0.860   0.849
   stalled annuli       21      19      17      14      11       8       5       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  30x18.0 in     P/D 0.60   Re band at J 0.6: 3.88e+04-2.52e+05   tip M at J 0: 0.367   worst residual 8.4e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.0995  0.0932  0.0845  0.0731  0.0590  0.0429  0.0345  0.0259  0.0170  0.0079 -0.0014 -0.0109 -0.0305 -0.0502
   C_P   0.0346  0.0363  0.0370  0.0362  0.0332  0.0278  0.0241  0.0199  0.0150  0.0094  0.0032 -0.0038 -0.0200 -0.0388
   eta    0.000   0.257   0.456   0.605   0.710   0.774   0.787   0.780   0.736   0.586   0.000   0.000   0.000   0.000
   stalled annuli       10       8       6       3       0       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  30x21.0 in     P/D 0.70   Re band at J 0.6: 3.88e+04-2.52e+05   tip M at J 0: 0.367   worst residual 5.8e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1069  0.1028  0.0966  0.0876  0.0755  0.0605  0.0524  0.0441  0.0355  0.0268  0.0178  0.0087 -0.0100 -0.0294
   C_P   0.0403  0.0431  0.0451  0.0457  0.0442  0.0398  0.0366  0.0327  0.0283  0.0232  0.0175  0.0110 -0.0040 -0.0220
   eta    0.000   0.239   0.428   0.574   0.684   0.761   0.788   0.807   0.815   0.807   0.766   0.634   0.000   0.000
   stalled annuli       12      10       9       6       1       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  30x24.0 in     P/D 0.80   Re band at J 0.6: 3.88e+04-2.52e+05   tip M at J 0: 0.367   worst residual 1.2e-11
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1105  0.1088  0.1053  0.0992  0.0899  0.0771  0.0696  0.0616  0.0534  0.0449  0.0364  0.0276  0.0096 -0.0089
   C_P   0.0452  0.0489  0.0523  0.0546  0.0549  0.0523  0.0497  0.0464  0.0424  0.0378  0.0326  0.0267  0.0129 -0.0038
   eta    0.000   0.223   0.403   0.545   0.655   0.737   0.770   0.796   0.817   0.831   0.836   0.827   0.673   0.000
   stalled annuli       15      13      11       9       6       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  30x27.0 in     P/D 0.90   Re band at J 0.6: 3.88e+04-2.52e+05   tip M at J 0: 0.367   worst residual 4.9e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1108  0.1113  0.1104  0.1073  0.1012  0.0917  0.0853  0.0781  0.0704  0.0623  0.0541  0.0457  0.0284  0.0106
   C_P   0.0493  0.0537  0.0581  0.0620  0.0645  0.0644  0.0629  0.0605  0.0571  0.0531  0.0484  0.0430  0.0304  0.0150
   eta    0.000   0.208   0.380   0.519   0.628   0.712   0.746   0.776   0.801   0.822   0.838   0.849   0.842   0.706
   stalled annuli       18      16      14      11       8       4       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  30x30.0 in     P/D 1.00   Re band at J 0.6: 3.88e+04-2.52e+05   tip M at J 0: 0.367   worst residual 7.6e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1083  0.1107  0.1121  0.1118  0.1091  0.1030  0.0985  0.0929  0.0862  0.0788  0.0710  0.0629  0.0463  0.0292
   C_P   0.0532  0.0576  0.0627  0.0679  0.0724  0.0749  0.0750  0.0740  0.0718  0.0686  0.0646  0.0598  0.0483  0.0342
   eta    0.000   0.192   0.357   0.494   0.603   0.688   0.723   0.753   0.780   0.804   0.824   0.841   0.862   0.853
   stalled annuli       20      18      16      14      11       8       5       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  32x19.2 in     P/D 0.60   Re band at J 0.6: 4.41e+04-2.87e+05   tip M at J 0: 0.392   worst residual 7.2e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1004  0.0938  0.0850  0.0735  0.0592  0.0431  0.0347  0.0260  0.0171  0.0080 -0.0014 -0.0109 -0.0306 -0.0504
   C_P   0.0348  0.0365  0.0372  0.0363  0.0333  0.0278  0.0241  0.0199  0.0150  0.0094  0.0031 -0.0040 -0.0202 -0.0391
   eta    0.000   0.257   0.457   0.607   0.712   0.777   0.790   0.785   0.742   0.595   0.000   0.000   0.000   0.000
   stalled annuli       10       8       6       3       0       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  32x22.4 in     P/D 0.70   Re band at J 0.6: 4.41e+04-2.87e+05   tip M at J 0: 0.392   worst residual 5.4e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1080  0.1038  0.0973  0.0881  0.0759  0.0608  0.0526  0.0443  0.0357  0.0269  0.0179  0.0088 -0.0100 -0.0295
   C_P   0.0407  0.0435  0.0454  0.0460  0.0443  0.0398  0.0366  0.0328  0.0283  0.0232  0.0174  0.0110 -0.0041 -0.0222
   eta    0.000   0.239   0.428   0.575   0.685   0.763   0.790   0.810   0.819   0.811   0.772   0.642   0.000   0.000
   stalled annuli       12      10       8       6       0       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  32x25.6 in     P/D 0.80   Re band at J 0.6: 4.41e+04-2.87e+05   tip M at J 0: 0.392   worst residual 5.2e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1121  0.1102  0.1063  0.1000  0.0904  0.0775  0.0699  0.0619  0.0536  0.0452  0.0365  0.0278  0.0097 -0.0089
   C_P   0.0457  0.0494  0.0528  0.0550  0.0552  0.0525  0.0498  0.0465  0.0425  0.0379  0.0327  0.0267  0.0128 -0.0039
   eta    0.000   0.223   0.403   0.546   0.656   0.738   0.771   0.798   0.819   0.834   0.839   0.831   0.681   0.000
   stalled annuli       14      13      11       8       5       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  32x28.8 in     P/D 0.90   Re band at J 0.6: 4.41e+04-2.87e+05   tip M at J 0: 0.392   worst residual 7.6e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1127  0.1130  0.1118  0.1084  0.1021  0.0922  0.0858  0.0785  0.0707  0.0626  0.0543  0.0459  0.0286  0.0107
   C_P   0.0500  0.0544  0.0588  0.0626  0.0650  0.0647  0.0632  0.0607  0.0573  0.0532  0.0485  0.0431  0.0304  0.0150
   eta    0.000   0.208   0.380   0.519   0.628   0.713   0.747   0.777   0.802   0.824   0.840   0.851   0.845   0.714
   stalled annuli       17      15      13      11       8       3       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  32x32.0 in     P/D 1.00   Re band at J 0.6: 4.41e+04-2.87e+05   tip M at J 0: 0.392   worst residual 6.4e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1105  0.1127  0.1139  0.1133  0.1102  0.1039  0.0993  0.0934  0.0866  0.0792  0.0713  0.0632  0.0465  0.0294
   C_P   0.0539  0.0584  0.0636  0.0688  0.0731  0.0755  0.0755  0.0744  0.0721  0.0689  0.0648  0.0600  0.0484  0.0343
   eta    0.000   0.193   0.358   0.494   0.603   0.688   0.723   0.754   0.781   0.805   0.825   0.843   0.864   0.857
   stalled annuli       20      18      16      14      11       8       4       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

  32x28.8 in 3-bl P/D 0.90   Re band at J 0.6: 4.41e+04-2.87e+05   tip M at J 0: 0.392   worst residual 4.7e-12
   J       0.00    0.10    0.20    0.30    0.40    0.50    0.55    0.60    0.65    0.70    0.75    0.80    0.90    1.00
   C_T   0.1658  0.1644  0.1606  0.1538  0.1432  0.1283  0.1189  0.1088  0.0981  0.0871  0.0757  0.0641  0.0400  0.0150
   C_P   0.0802  0.0859  0.0910  0.0947  0.0960  0.0937  0.0908  0.0868  0.0817  0.0758  0.0690  0.0613  0.0433  0.0215
   eta    0.000   0.191   0.353   0.487   0.597   0.684   0.720   0.753   0.781   0.804   0.823   0.836   0.832   0.698
   stalled annuli       15      13      12       9       7       0       0       0       0       0       0       0       0       0   (Buhl annuli: 0, multi-root annuli: 0)

====================================================================================
4. MOTOR (R-PD-MOTOR), ESC AND PACK MODELS
====================================================================================
  U11 class (T-Motor U11 II KV120 class): KV 120 and 60 A continuous (published), Rm 30 mOhm at 20 C and I0 1.5 A (layer 1, ASSUMED)
  iron loss 64.8 W at the U11's 5,184 rpm no-load speed, split 50% hysteresis / 50% eddy (ASSUMED)
  R-PD-MOTOR: layer 1 requires 1.32 x the U11's WOT shaft power at every density. Scaling rules (ASSUMED):
    torque x kq (stack length): Rm / kq, iron x kq, mass x kq;  KV x kkv (rewind): KT / kkv, Rm / kkv^2
  first guess from the similarity laws: kq = F^(2/3) = 1.2033, kkv = F^(1/3) = 1.0970; every prop in
  the family is given its own motor by 2 law steps (section 5), and the chosen pair is solved exactly:
    32x28.8 in 3-bl: kq 2.0157, kkv 0.6805 (the law steps were -0.78% / -0.74% off); the gate verdict is unchanged on the exact motor
    anchors: 0 m residual -0.000 W, 10,000 m residual -0.000 W (root tolerance 0.01 W)
                                         U11 class    R-PD-MOTOR   torque only
  KV, rpm/V                                 120.00         81.66        120.00
  KT, Nm/A                                  0.0796        0.1169        0.0796
  Rm at 20 C, mOhm                           30.00         32.14         14.88
  continuous torque current, A               60.00         82.30        120.94
  continuous torque, Nm                      4.775         9.624         9.624
  I0 at its no-load speed, A (derived)         1.500         1.729         3.024
  rated copper loss at 20 C, W               108.0         217.7         217.7
  mass, kg (torque-scaled, ASSUMED)          0.780         1.572         1.572
  R_th at the anchor, K/W                   0.4537        0.2251        0.2251
  layer 1 carries MOTOR_MASS 1.572 kg (the U11 x 1.32: torque scaled by the POWER factor). The torque
  the pair needs is set by the prop it turns: x2.016 on the 32x28.8 in 3-bl (x1.693 on v1's 32x25.6 in; on a fixed prop P ~ Q^1.5,
  so x1.203 would do) -> 1.572 kg (+0 g against layer 1's row)
  KV FALLS x0.680 to 81.7 rpm/V: the larger disc absorbs the thin-end power at a lower speed, and the
  torque-only motor (KV 120 kept) would over-run the table there (worst node -0.0%, best +119.0%); the rewind
  trades that speed for torque per amp
  ESC: R_on 15 mOhm, switching 6.0 mW/VA, quiescent 5 W (ASSUMED); modulation limit 0.95; highest bus current at any WOT point 81.1 A vs the 80 A class -> FAILED: a larger ESC
  pack: R 13.3 mOhm (12S18P, cell 20 mOhm), V_oc full 50.4 / nominal 43.2 / end 39.6 V (3.3 V/cell ASSUMED)

  R-PD-MOTOR EFFICIENCY MAP eta_m (shaft / motor input), winding at 20 C, nominal pack
    rpm / Nm    0.96    1.92    2.89    3.85    5.77    7.70    9.62    I_q A
        1500   0.850   0.901   0.912   0.911   0.898   0.881   0.862     8.2 16.4 24.7 32.9 49.3 65.8 82.3
        2000   0.844   0.902   0.917   0.920   0.914   0.902   0.889     8.2 16.4 24.7 32.9 49.3 65.8 82.3
        2500   0.837   0.901   0.919   0.925   0.924   0.916   0.905     8.2 16.4 24.7 32.9 49.3 65.8 82.3
        3000   0.830   0.898   0.920   0.928   0.929   0.924   0.916     8.2 16.4 24.7 32.9 49.3 65.8 82.3
        3500      --      --      --      --      --      --      --     8.2 16.4 24.7 32.9 49.3 65.8 82.3
        4000      --      --      --      --      --      --      --     8.2 16.4 24.7 32.9 49.3 65.8 82.3
        4500      --      --      --      --      --      --      --     8.2 16.4 24.7 32.9 49.3 65.8 82.3
        5000      --      --      --      --      --      --      --     8.2 16.4 24.7 32.9 49.3 65.8 82.3
  ('--': the modulation limit does not allow that speed at that torque on the nominal pack)

  ESC EFFICIENCY vs bus current at nominal pack voltage
         5 A      10 A      20 A      30 A      40 A      60 A      80 A
       0.969     0.979     0.981     0.980     0.977     0.971     0.965   (layer 1 assumed a flat 0.97)

  BACK-EMF CEILING (rpm) vs torque current and pack state — the rpm above which the
  motor cannot be driven; layer 1 used a flat RPM_CAP of 4,769 rpm (the U11's KV)
     I_q A              full           nominal    end of mission
       0.0             3,908             3,350             3,070
      20.6             3,834             3,275             2,996
      41.2             3,759             3,200             2,921
      61.7             3,684             3,125             2,846
      82.3             3,609             3,050             2,770

  COPPER TEMPERATURE for the losses (NOT a thermal verdict, A-46): single node, R_th 0.225 K/W at sea level
  and 24.6 m/s inflow, scaling (rho V_cool)^-1/2 (ASSUMED), anchored so 82.3 A continuous at sea level
  = 110 C winding at 25 C ambient (the rating anchor install's network also uses). The winding
  VERDICT against the 150 C limit (class H less 30 K, ASSUMED), the derate and the rail dwell are
  fischer26e_install.py's, on these losses at its own winding temperature.

====================================================================================
5. THE FAMILY AT THE SELECTION POINTS, ON THE R-PD-MOTOR MOTOR, AND THE CHOICE
====================================================================================
  cruise: thrust = drag at 20.05 m/s TAS, 3,700 m (drag 40.53 N, layer 1 polar, 61.57 kg)
  launch: WOT at 15.37 m/s (1.2 Vs, pd.launch_case), sea level;  static: WOT at J = 0, sea level
  corner: WOT at 1.3 Vs = 22.53 m/s at 4,700 m, ISA+35 K (T_amb +19.4 C)
  table: the pair's WOT shaft power at 0 and 10,000 m against layer 1's R-PD-MOTOR table
  tip M: the highest helical tip Mach at launch, static, the hot corner and the ISA climb at 4,700 m
  rule: lowest cruise electrical power among the props that hold cruise below the modulation ceiling,
  meet layer 1's table to within 3%, make the launch gate (gradient >= 0.08), keep the
  tip inside the section model (M <= 0.5) and hold the corner gate (RoC >= 1.5 m/s, ASSUMED).
  6 diameters x 5 pitch ratios x 2 blade counts; each prop flies on its OWN
  R-PD-MOTOR motor (kq, kkv below)

  prop              P/D    kq   kkv cr rpm eta_cr P_el W  short   grad st T N st T_w  tip M  corner  verdict
  22x13.2 in       0.60 0.825 1.622   5407  0.706   1391   1.4%  0.085  126.9    163  0.676    1.32  tip M 0.676 > 0.5; corner RoC 1.32 < 1.5
  22x15.4 in       0.70 0.875 1.497   4968  0.709   1384   1.6%  0.081  124.1    160  0.625    1.26  tip M 0.625 > 0.5; corner RoC 1.26 < 1.5
  22x17.6 in       0.80 0.923 1.405   4631  0.708   1385   0.4%  0.078  121.0    158  0.587    1.21  launch gradient 0.078 < 0.08; tip M 0.587 > 0.5; corner RoC 1.21 < 1.5
  22x19.8 in       0.90 0.965 1.330   4374  0.704   1394   0.0%  0.076  116.9    158  0.559    1.13  launch gradient 0.076 < 0.08; tip M 0.559 > 0.5; corner RoC 1.13 < 1.5
  22x22.0 in       1.00 1.001 1.272   4184  0.696   1408   0.1%  0.073  110.8    159  0.536    1.04  launch gradient 0.073 < 0.08; tip M 0.536 > 0.5; corner RoC 1.04 < 1.5
  24x14.4 in       0.60 0.932 1.414   4694  0.725   1357   3.2%  0.087  131.8    156  0.639    1.38  R-PD-MOTOR table short 3.2%; tip M 0.639 > 0.5; corner RoC 1.38 < 1.5
  24x16.8 in       0.70 0.997 1.312   4301  0.730   1348   1.1%  0.085  129.9    153  0.592    1.37  tip M 0.592 > 0.5; corner RoC 1.37 < 1.5
  24x19.2 in       0.80 1.060 1.228   3997  0.731   1348   0.3%  0.083  127.8    152  0.556    1.31  tip M 0.556 > 0.5; corner RoC 1.31 < 1.5
  24x21.6 in       0.90 1.116 1.159   3760  0.728   1354   0.0%  0.081  124.2    152  0.529    1.23  tip M 0.529 > 0.5; corner RoC 1.23 < 1.5
  24x24.0 in       1.00 1.160 1.105   3580  0.722   1364   0.0%  0.079  118.1    153  0.506    1.14  launch gradient 0.079 < 0.08; tip M 0.506 > 0.5; corner RoC 1.14 < 1.5
  26x15.6 in       0.60 1.046 1.259   4130  0.741   1331   1.9%  0.090  137.1    152  0.609    1.49  tip M 0.609 > 0.5; corner RoC 1.49 < 1.5
  26x18.2 in       0.70 1.132 1.165   3776  0.748   1320   0.4%  0.089  136.5    149  0.564    1.48  tip M 0.564 > 0.5; corner RoC 1.48 < 1.5
  26x20.8 in       0.80 1.209 1.087   3500  0.749   1319   0.0%  0.088  134.8    148  0.530    1.42  tip M 0.530 > 0.5; corner RoC 1.42 < 1.5
  26x23.4 in       0.90 1.275 1.023   3282  0.747   1323   0.0%  0.087  131.3    149  0.503    1.33  tip M 0.503 > 0.5; corner RoC 1.33 < 1.5
  26x26.0 in       1.00 1.329 0.973   3112  0.743   1331   0.0%  0.085  125.1    150  0.480    1.24  corner RoC 1.24 < 1.5
  28x16.8 in       0.60 1.177 1.133   3676  0.754   1311   0.4%  0.094  143.5    149  0.584    1.61  tip M 0.584 > 0.5
  28x19.6 in       0.70 1.275 1.044   3354  0.763   1299   0.0%  0.094  143.1    147  0.541    1.58  tip M 0.541 > 0.5
  28x22.4 in       0.80 1.364 0.972   3102  0.766   1296   0.0%  0.093  141.6    146  0.507    1.51  tip M 0.507 > 0.5
  28x25.2 in       0.90 1.442 0.912   2901  0.765   1299   0.0%  0.092  138.2    146  0.480    1.42  corner RoC 1.42 < 1.5
  28x28.0 in       1.00 1.506 0.865   2742  0.761   1305   0.0%  0.090  131.9    148  0.457    1.33  corner RoC 1.33 < 1.5
  30x18.0 in       0.60 1.312 1.028   3304  0.765   1296   0.0%  0.098  149.6    147  0.562    1.72  tip M 0.562 > 0.5
  30x21.0 in       0.70 1.424 0.944   3008  0.775   1282   0.1%  0.098  149.4    145  0.520    1.67  tip M 0.520 > 0.5
  30x24.0 in       0.80 1.526 0.876   2777  0.779   1278   0.0%  0.097  148.1    145  0.486    1.59  ok
  30x27.0 in       0.90 1.616 0.819   2592  0.779   1279   0.7%  0.096  144.8    145  0.460    1.49  corner RoC 1.49 < 1.5
  30x30.0 in       1.00 1.692 0.778   2444  0.777   1285   0.0%  0.095  138.5    146  0.437    1.41  corner RoC 1.41 < 1.5
  32x19.2 in       0.60 1.451 0.939   2995  0.774   1284   0.1%  0.101  155.4    146  0.543    1.82  tip M 0.543 > 0.5
  32x22.4 in       0.70 1.577 0.857   2722  0.786   1268   0.1%  0.102  155.5    145  0.501    1.73  tip M 0.501 > 0.5
  32x25.6 in       0.80 1.693 0.789   2509  0.791   1263   2.5%  0.101  154.3    144  0.468    1.61  ok
  32x28.8 in       0.90 1.797 0.742   2337  0.792   1264   1.5%  0.100  151.2    145  0.442    1.55  ok
  32x32.0 in       1.00 1.885 0.708   2199  0.790   1268   0.0%  0.099  145.0    146  0.422    1.53  ok
  22x13.2 in 3-bl  0.60 0.908 1.472   4923  0.707   1390   4.7%  0.084  125.5    150  0.610    1.36  R-PD-MOTOR table short 4.7%; tip M 0.610 > 0.5; corner RoC 1.36 < 1.5
  22x15.4 in 3-bl  0.70 0.973 1.363   4492  0.716   1373   1.8%  0.082  124.1    147  0.561    1.37  tip M 0.561 > 0.5; corner RoC 1.37 < 1.5
  22x17.6 in 3-bl  0.80 1.036 1.271   4155  0.719   1368   0.7%  0.081  123.1    145  0.524    1.34  tip M 0.524 > 0.5; corner RoC 1.34 < 1.5
  22x19.8 in 3-bl  0.90 1.097 1.195   3888  0.718   1369   0.1%  0.080  121.6    144  0.496    1.28  launch gradient 0.080 < 0.08; corner RoC 1.28 < 1.5
  22x22.0 in 3-bl  1.00 1.149 1.132   3675  0.716   1374   0.0%  0.078  118.4    145  0.474    1.20  launch gradient 0.078 < 0.08; corner RoC 1.20 < 1.5
  24x14.4 in 3-bl  0.60 1.023 1.299   4291  0.723   1360   3.1%  0.086  130.0    146  0.577    1.48  R-PD-MOTOR table short 3.1%; tip M 0.577 > 0.5; corner RoC 1.48 < 1.5
  24x16.8 in 3-bl  0.70 1.111 1.199   3906  0.735   1342   0.9%  0.087  130.3    143  0.533    1.49  tip M 0.533 > 0.5; corner RoC 1.49 < 1.5
  24x19.2 in 3-bl  0.80 1.193 1.115   3605  0.739   1335   0.1%  0.086  130.1    141  0.498    1.46  corner RoC 1.46 < 1.5
  24x21.6 in 3-bl  0.90 1.265 1.046   3365  0.740   1335   0.0%  0.085  128.9    141  0.470    1.39  corner RoC 1.39 < 1.5
  24x24.0 in 3-bl  1.00 1.328 0.988   3171  0.738   1339   0.0%  0.084  125.8    141  0.449    1.31  corner RoC 1.31 < 1.5
  26x15.6 in 3-bl  0.60 1.160 1.161   3790  0.737   1339   1.2%  0.091  136.3    143  0.553    1.62  tip M 0.553 > 0.5
  26x18.2 in 3-bl  0.70 1.262 1.068   3443  0.750   1318   0.0%  0.091  136.8    140  0.509    1.61  tip M 0.509 > 0.5
  26x20.8 in 3-bl  0.80 1.356 0.991   3172  0.756   1310   0.0%  0.091  136.9    139  0.475    1.57  ok
  26x23.4 in 3-bl  0.90 1.442 0.926   2954  0.758   1308   0.0%  0.091  135.8    139  0.448    1.50  corner RoC 1.50 < 1.5
  26x26.0 in 3-bl  1.00 1.517 0.873   2777  0.757   1311   0.1%  0.089  132.9    139  0.427    1.41  corner RoC 1.41 < 1.5
  28x16.8 in 3-bl  0.60 1.301 1.048   3386  0.747   1323   0.1%  0.095  142.2    141  0.531    1.75  tip M 0.531 > 0.5
  28x19.6 in 3-bl  0.70 1.418 0.961   3070  0.763   1300   0.1%  0.095  142.9    139  0.489    1.72  ok
  28x22.4 in 3-bl  0.80 1.526 0.888   2823  0.771   1290   0.1%  0.096  143.2    138  0.455    1.66  ok
  28x25.2 in 3-bl  0.90 1.626 0.826   2624  0.774   1287   1.1%  0.095  142.4    138  0.428    1.56  ok
  28x28.0 in 3-bl  1.00 1.715 0.778   2463  0.774   1289   1.3%  0.094  139.6    138  0.407    1.48  corner RoC 1.48 < 1.5
  30x18.0 in 3-bl  0.60 1.447 0.954   3055  0.755   1312   0.2%  0.098  147.9    141  0.512    1.87  tip M 0.512 > 0.5
  30x21.0 in 3-bl  0.70 1.578 0.869   2765  0.773   1287   0.2%  0.099  148.8    139  0.471    1.80  ok
  30x24.0 in 3-bl  0.80 1.702 0.793   2538  0.783   1275   3.4%  0.099  149.2    138  0.438    1.65  R-PD-MOTOR table short 3.4%
  30x27.0 in 3-bl  0.90 1.816 0.740   2356  0.787   1271   3.5%  0.099  148.6    137  0.411    1.59  R-PD-MOTOR table short 3.5%
  30x30.0 in 3-bl  1.00 1.919 0.702   2207  0.788   1272   0.9%  0.099  146.1    138  0.390    1.57  ok
  32x19.2 in 3-bl  0.60 1.597 0.867   2779  0.761   1305   0.3%  0.101  153.2    141  0.495    1.90  ok
  32x22.4 in 3-bl  0.70 1.744 0.777   2511  0.781   1277   5.9%  0.103  154.3    139  0.455    1.71  R-PD-MOTOR table short 5.9%
  32x25.6 in 3-bl  0.80 1.882 0.717   2301  0.792   1263   6.1%  0.103  154.9    138  0.422    1.66  R-PD-MOTOR table short 6.1%
  32x28.8 in 3-bl  0.90 2.016 0.680   2133  0.798   1258   0.0%  0.103  154.9    138  0.397    1.73  CHOSEN
  32x32.0 in 3-bl  1.00 2.000 0.690   1995  0.800   1260   8.9%  0.090  142.8    140  0.366    1.87  R-PD-MOTOR table short 8.9%
  ('short': the pair's worst shortfall against layer 1's table at the two ends; corner: RoC m/s)

  CHOSEN: 32x28.8 in 3-bl (P/D 0.90, pitch 28.8 in), folding three-blade, solidity 0.0979; highest tip Mach at any WOT point 0.397 (inside the section model's M 0.5)
  at layer 1's 32 in snapshot diameter the best pair is 32x25.6 in at 1263 W (every gate met); the chosen pair saves 5 W at cruise
  best three-blade pair 32x28.8 in 3-bl: 1258 W (every gate met) — it is the choice
  the choice sits on the family's largest diameter. At its P/D each 2 in step (on its own, re-wound motor) moves
  the tip Mach 0.411 (30 in) -> 0.397 (32 in): the tip Mach FALLS with diameter here, so it does not bound the family from above — a larger disc is NOT
  screened and the cruise optimum may lie beyond it, against a prop mass growing 22 g per 2 in and a motor at kq 2.02 (the pair search stops at kq 2.0)
  the optimum is flat: 32x25.6 in is within 4.7 W of 32x28.8 in 3-bl at cruise
  every gate MET: launch gradient 0.103 (1.29x the gate), corner 1.73 m/s, tip M 0.397
  on the U11 itself this aircraft would release at gradient 0.006 (FAILED against 0.08) and climb 0.05 m/s at the hot corner on 32x28.8 in 3-bl
  mass 170.6 g (blades 125.6 + hub 45) against layer 1's 170.2 g snapshot: +0.4 g
  the 22 in family: best static thrust on any 22 in pitch 126.9 N against the build page's 111 N (T/W 0.210): MET on this motor

====================================================================================
6. POWERTRAIN EQUILIBRIA ON THE CHOSEN 32x28.8 in 3-bl — nominal pack unless stated
====================================================================================
  point                              V m/s    rho    rpm     J    T N  eta_p P_sh W I_q A  V_pk  eta_m e_esc P_el W T_w C  limiter
  cruise 3,700 m ISA                 20.05  0.845   2133  0.69   40.5  0.798   1018  39.0  42.8  0.923 0.980   1258    13  thrust=drag
  cruise, end-of-mission pack        20.05  0.845   2133  0.69   40.5  0.798   1018  39.0  39.2  0.923 0.979   1260    13  thrust=drag
  cruise ISA-31 (cold)               20.05  0.958   2057  0.72   40.0  0.811    989  39.2  42.9  0.927 0.981   1220   -21  thrust=drag
  cruise ISA+35 (hot)                20.05  0.746   2222  0.67   41.6  0.783   1064  39.1  42.8  0.918 0.980   1315    52  thrust=drag
  cruise corner 4,700 m ISA          21.14  0.760   2249  0.69   40.6  0.797   1078  39.1  42.8  0.925 0.980   1321     8  thrust=drag
  launch WOT, SL, 1.2 Vs             15.37  1.225   2325  0.49  103.2  0.677   2343  82.3  42.3  0.881 0.969   2877    87  rating
  static WOT, SL ISA                  0.00  1.225   2515  0.00  154.9  0.000   2535  82.3  42.3  0.874 0.967   3131   138  rating
  static WOT, SL ISA+35               0.00  1.092   2673  0.00  154.4  0.000   2694  82.3  42.2  0.866 0.965   3356   195  rating
  climb WOT 1.3 Vs 500 m ISA         17.06  1.167   2403  0.52   99.9  0.704   2421  82.3  42.3  0.885 0.969   2958    82  rating
  climb WOT 1.3 Vs 2,000 m ISA       18.37  1.006   2582  0.53   99.7  0.704   2603  82.3  42.2  0.893 0.967   3148    75  rating
  climb WOT 1.3 Vs 3,700 m ISA       20.05  0.845   2810  0.53   99.4  0.704   2832  82.3  42.2  0.901 0.965   3391    67  rating
  corner WOT 4,700 m ISA             21.14  0.760   2957  0.53   99.2  0.704   2980  82.3  42.1  0.905 0.964   3549    62  rating
  corner WOT ISA+35                  22.53  0.669   3020  0.55   87.5  0.718   2746  74.2  42.2  0.904 0.966   3276    98  torque match
  corner WOT, +50 C ambient          23.68  0.606   3038  0.58   76.6  0.733   2477  66.6  42.3  0.905 0.969   2958   122  torque match
  (I_q is the torque current; V_pk the sagged pack voltage; P_el includes the 132 W hotel; T_w the copper
   temperature the losses are evaluated at — the winding verdict is install's)

  RATE OF CLIMB AT WOT, 1.3 Vs — against layer 1's power-available construction
  altitude / day                     V    T N    D N  RoC m/s  eta_p  P_sh W L1 P_sh W  L1 RoC  governs
  500 m ISA                      17.06   99.9   40.2     1.69  0.704    2421      2422    1.69  rating
  2,000 m ISA                    18.37   99.7   40.3     1.81  0.704    2603      2598    1.80  rating
  3,700 m ISA                    20.05   99.4   40.5     1.96  0.704    2832      2823    1.94  rating
  4,700 m ISA                    21.14   99.2   40.6     2.05  0.704    2980      2967    2.03  rating
  4,700 m ISA+35                 22.53   87.5   41.2     1.73  0.718    2746      2835    1.77  torque match
  4,700 m, +50 C                 23.68   76.6   41.7     1.37  0.733    2477      2620    1.42  torque match
  a 82.3 A rating is a TORQUE limit (9.62 Nm); the shaft power at the rpm this prop turns is what
  the table shows, and layer 1's column is its R-PD-MOTOR table (1.32 x the U11's).
  the rate of climb RISES with altitude (1.69 m/s at 500 m, 1.96 at 3,700 m): thinner air lets the prop turn faster at the torque limit, so the slowest
  part of the climb is the first thousand metres, right after release.

  THERMAL (rev 3, A-46): not decided here. The copper at static WOT is evaluated at 138 C (ISA) / 195 C (ISA+35);
  the winding verdict, the hot-climb current limit and the rail dwell are fischer26e_install.py's (its network on these
  losses, R-INSTALL-5/-6). Rev 2's thermal current limit, winding-limited points and dwell are withdrawn from this file.
  copper at -40 C: Rm x0.764 — more torque per volt, and an ESC current loop tuned warm; R-PROP-4 is the cold-chamber run

  BACK-EMF CEILING at the cruise current: 3,211 rpm on the nominal pack, 2,932 at end of mission; cruise turns 2,133
  (layer 1's flat RPM_CAP 4,769). Cruise holds to the end of the pack: MET

====================================================================================
7. STATIC THRUST, LAUNCH, CEILING — against layer 1's placeholders
====================================================================================
                                             this module       layer 1     delta
  static thrust, SL, N                               155           135        20
    T/W at MTOW                                    0.256         0.223     0.033
    shaft power at static, W                        2535          2365       170
    FoM, thrust ratio (layer 1's definition)         0.769         0.700     0.069
    FoM as a power ratio (FoM_T^1.5)               0.674         0.586     0.089
  thrust at catapult exit, N                         103           108        -5
    T/W at exit                                    0.171         0.180    -0.009
    climb gradient at release                      0.103         0.112    -0.009
  cruise eta_prop                                  0.798         0.798     0.000
  climb eta_prop (mean of 3 altitudes)             0.704         0.704     0.000
  cruise motor eta                                 0.923         0.885     0.037
  cruise ESC eta                                   0.980         0.970     0.010
  cruise electrical, W incl. hotel                  1258          1258        -0
  service ceiling ISA, m                            9702          9200       502
  service ceiling ISA+35, m                         8307          7950       357
  service ceiling, end-of-mission pack, m           8011          9200     -1189
  propeller diameter, in                              32            32         0
  launch gate 0.08: gradient 0.103 nominal / 0.111 at the LOW band -> MET
  static thrust caveat: BEMT at J = 0 is momentum theory on a stalled inboard blade (15 of 24 annuli stalled);
  against a thrust stand it reads high by up to 10% (ASSUMED band) -> 139-155 N, LOW-band section model 160 N. R-PROP-1 measures it.
  the momentum ideal at the same shaft power is 201.4 N; layer 1's FoM 0.70 on its own 2365 W gave 134.8 N
  layer 1's service ceiling with the BEMT power-available and a constant eta_climb: 9,200 m (its own construction, its own loop); the direct bisection here 9,702 m
  the lowest ceiling clears the 4,700 m corner: +3,311 m

====================================================================================
8. THE BAND — cruise and climb eta under the named model choices
====================================================================================
  model choice                                                   eta_cr   rpm P_el W eta_cl   RoC la grad st T N
  nominal                                                         0.798  2133   1258  0.704  1.96   0.103  154.9
  section cd_min +20% (rougher blade, lower Re than the fit)      0.788  2134   1273  0.699  1.92               
  section cd_min -20% (cleaner blade)                             0.808  2132   1243  0.709  1.99               
  roughness +0.003 on cd (field-worn leading edge)                0.785  2134   1277  0.697  1.91               
  pitch quoted on the flat bottom: chord-line pitch -2 deg        0.794  2282   1261  0.702  2.09               
  cl_max -0.10 (section data scatter at Re 1e5)                   0.798  2133   1258  0.703  1.96               
  LOW: cd_min +20%, +0.003, cl_max -0.10, pitch -2 deg            0.767  2285   1301  0.685  2.04   0.111  160.0
  HIGH: cd_min -20%                                               0.808  2132   1243  0.709  1.99   0.105  156.2
  PUBLISHED: eta_prop cruise 0.798 [0.767 .. 0.808];  climb 0.704 [0.685 .. 0.709]
  layer 1 carries 0.798 and 0.704 (v1 snapshots): the cruise figure holds inside this band, +0.000 at nominal
  blade Re at cruise 3.4e+04 (hub) to 2.1e+05 (tip): 2 of 24 annuli are below the section model's 5e+04 floor and extrapolate

====================================================================================
9. WHAT IT DOES TO THE AIRCRAFT — layer 1's mission re-run with these efficiencies
====================================================================================
  construction                                                                       h on station   delta
  layer 1 as published (eta 0.798 / 0.704, its R-PD-MOTOR table, its motor model)            1.60   +0.00
  pd.endurance_at with eta 0.798 / 0.704 swapped in (the brief's letter)                     1.60   +0.00
    + the BEMT WOT shaft power in place of pd.shaft_power_available (climb)                  1.60   +0.00
  FULL CHAIN: that climb + this module's cruise P_el (BEMT prop, motor, ESC, sag)            1.60   +0.00
    full chain, LOW band (section pessimistic, losses +10%)                                  1.47   -0.13
    full chain, HIGH band (section optimistic, losses -10%)                                  1.66   +0.05
  requirement 1.5 h: nominal MET by +0.10 h; LOW band FAILED by -0.03 h
  climb energy 1797 Wh on the BEMT power-available against layer 1's 1800 Wh (-0%); RoC at the top of the climb 1.96 m/s
  cruise P_el: this module 1258 W = 1018 shaft / (0.923 x 0.980) + 132 hotel;
  layer 1's chain with this eta_prop 1258 W; layer 1 as published 1258 W — the prop takes -0 W and the motor/ESC model gives -0 W back

  SENSITIVITY — on-station hours, full chain, cruise-eta band x +/-10% on every motor and ESC loss
                             losses x0.9           losses x1.0           losses x1.1
  eta LOW             1.57 h ( 1289 W)      1.55 h ( 1301 W)      1.54 h ( 1313 W)     eta_prop 0.767
  eta nominal         1.62 h ( 1247 W)      1.60 h ( 1258 W)      1.59 h ( 1270 W)     eta_prop 0.798
  eta HIGH            1.64 h ( 1232 W)      1.62 h ( 1243 W)      1.61 h ( 1255 W)     eta_prop 0.808
  every cell uses the nominal BEMT climb (1797 Wh); the cruise-eta band alone is worth 0.07 h, the loss band 0.03 h

====================================================================================
10. TIP SPEED, BLADE-PASSING FREQUENCY, AND THE UNFOLDED PROP — for `sig`, `rec`, `ops`
====================================================================================
  cruise: 2,133 rpm, tip 93.0 m/s (M 0.285), BPF 106.6 Hz, shaft 1018 W, disc loading 78.1 N/m^2
  climb 3,700 m WOT: 2,810 rpm, tip 121.3 m/s (M 0.372), BPF 140.5 Hz
  static WOT SL: 2,515 rpm, tip 107.0 m/s (M 0.315) — the loudest state, on the rail
  a three-blade at 0.29 tip Mach is in the regime where loading noise, not thickness noise, dominates
  (Gutin/Deming; tip M < 0.5 keeps the compressibility terms out of the section model too)
  UNFOLDED prop at V_D 24.05 m/s EAS, sea level:
    freewheeling (Q = 0): 1,635 rpm, J 1.09, thrust -2.9 N (6.0% of the aircraft's 48.7 N)
    LOCKED (motor braked, blades out): thrust -13.4 N = 27% of aircraft drag; a_w max 0.088 (Buhl threshold 0.4)
    LOCKED at best glide 20.06 m/s, 3,700 m: -6.4 N vs 40.5 N airframe -> L/D 14.9 becomes 12.9
  the Buhl branch never fires on this prop: a 9.8%-solidity three-blade in the brake state stops at most
  8.8% of the flow through the disc, against the 40% the turbulent-wake state needs. The branch is in the
  code, is continuous with momentum theory at the threshold, and is exercised in selfcheck() on a synthetic
  turbine-pitched blade. A failed fold is a glide-range item for `rec`/`ops` (R-PROP-6).

====================================================================================
11. REQUIREMENTS THIS MODULE ISSUES — where a test is the only honest answer
====================================================================================
  R-PROP-1  Thrust-stand / whirl-rig map of the 32x28.8 in 3-bl on the R-PD-MOTOR motor at 12S: static thrust within 10% of the BEMT 155 N (accept >= 139 N at 82 A); C_T and C_P at J 0.69 within 8% of the map (C_T 0.0869, C_P 0.0756).
  R-PROP-2  Motor dyno: efficiency at the cruise torque 4.56 Nm and 2,133 rpm within 2 points of 0.923; Rm(T) and I0 measured (the 32.1 mOhm / 1.73 A are the U11 class figures scaled; the winding's thermal resistance is install's R-INSTALL-6).
  R-PROP-3  Wind-tunnel or flight-test cruise: measured shaft power at 20.0 m/s TAS, 3,700 m density within the band 1005-1059 W (eta 0.767-0.808); outside it the on-station time is re-published.
  R-PROP-4  Cold chamber at -40 C: ESC and motor started and run to 82 A for 10 min after a 4 h soak; FOC current loop stable with copper at x0.76 Rm; no ESC capacitor derating below 50 V.
  R-PROP-5  ESC loss map on the bench (the package's ESC loss model, A-46): loss at 82 A and 43.2 V within 10% of 128 W, at the cruise current within 10% of 22.2 W, quiescent within 2 W of 5 W; the rail dwell and the thermal limits are install's (R-INSTALL-5/-6).
  R-PROP-6  Fold confirmation: a locked unfolded prop costs 6.4 N at best glide; `rec`/`ops` carry the reduced L/D 12.9 as the failed-fold glide case.
  R-PROP-7  Hot-and-high climb: the +50 C corner gives 1.37 m/s WOT; `ops` writes the field-elevation / temperature launch limit on RoC >= 1.5 m/s (ASSUMED floor) — FAILED at that corner: the limit is real.
  R-PROP-8  Section data: the inboard blade runs at Re 3e+04-5e+04, below the model; a Clark-Y polar at Re 3e4-1e5 (UIUC-style) or a measured blade map closes it.
  R-PROP-9  R-PD-MOTOR, stated as a part: a 12S outrunner of KV 81.7 rpm/V (+/-2%), continuous torque >= 9.62 Nm (82.3 A at KT 0.1169 Nm/A) with the winding <= 110 C at 25 C ambient, phase resistance <= 32.1 mOhm, mass <= 1.572 kg; accepted when its WOT table on the 32x28.8 in 3-bl meets layer 1's within 3% at every density (this model: 0.8% worst).

====================================================================================
RE-BASELINE 2 CONVERGENCE — this module on the new aircraft vs the snapshot layer 1 carries
====================================================================================
  aircraft: 61.57 kg, S 4.45 m^2, 12S18P, requirement 1.5 h on station; motor: R-PD-MOTOR as solved in section 4
  figure                                     this module pd snapshot    delta    tol  verdict  (pd symbol)
  cruise eta_prop                                 0.7977      0.7976   +0.000  0.010  inside   (ETA_PROP_CRUISE)
  climb eta_prop (mean of 3 altitudes)            0.7039      0.7037   +0.000  0.010  inside   (ETA_PROP_CLIMB)
  propeller diameter, in                              32          32   +0.000  0.000  inside   (PROP_D_IN)
  propeller mass, kg                              0.1706      0.1702    +0.2%   5.0%  inside   (PROP_MASS)
  U11 on v1's 32x25.6 in, worst node               1.379           1   +37.9%   3.0%  OUTSIDE  (SHAFT_WOT_TABLE)
  R-PD-MOTOR WOT table, worst node                 1.008           1    +0.8%   3.0%  inside   (shaft_power_available)
  motor mass, kg (torque-scaled)                   1.572       1.572    +0.0%   5.0%  inside   (MOTOR_MASS)
  launch gradient at release                      0.1031      0.1118    -7.8%   5.0%  OUTSIDE  (launch_case())
  static thrust SL, N                              154.9       134.8   +14.9%   5.0%  OUTSIDE  (launch_case())
  top-of-climb RoC, m/s (A-19)                     1.956       1.943    +0.7%   5.0%  inside   (climb_energy())
  climb energy, Wh                                  1797        1800    -0.2%   5.0%  inside   (MISSION)
  on-station, h (full chain)                       1.605       1.602    +0.2%   2.5%  inside   (T_ONSTATION_AVAIL)
  the WOT table node by node (1.3 Vs, ISA; W):
    rho kg/m^3  R-PD-MOTOR  pd table   delta U11 v1 prop   pd U11  torque-only
        0.4127        1814      1814   -0.0%        1895     1374         3972
        0.4663        2073      2061   +0.6%        1790     1561         3755
        0.5252        2330      2311   +0.8%        1693     1750         3553
        0.5895        2581      2562   +0.8%        1602     1941         3365
        0.6597        2822      2810   +0.4%        1518     2129         3190
        0.7361        3027      3009   +0.6%        1440     2280         3027
        0.8191        2876      2863   +0.4%        1368     2169         2876
        0.9091        2734      2726   +0.3%        1300     2065         2734
        1.0065        2603      2598   +0.2%        1238     1968         2603
        1.1116        2480      2478   +0.1%        1179     1877         2480
        1.2250        2365      2365   -0.0%        1124     1792         2365
  the table CONVERGES: worst node 0.8% against 3%; the two end nodes are matched by construction, the interior is the check
  outside tolerance (findings, carried in the UPSTREAM FINDING section): U11 on v1's 32x25.6
     in, worst node; launch gradient at release; static thrust SL, N

====================================================================================
UPSTREAM FINDING — fischer26e_pd.py
====================================================================================
  * R-PD-MOTOR on the 32x28.8 in 3-bl: KV 81.7 (x0.680), 9.62 Nm continuous (x2.016 torque),
    WOT table within 0.8% of layer 1's at every density (inside 3%). MOTOR_MASS 1.572 kg
    (the U11 x the POWER factor 1.32) -> 1.572 kg (x the TORQUE this pair needs), +0 g in
    the 'motor + ESC + propeller + mount' row.
  * ETA_PROP_CRUISE = 0.798 (v1 snapshot) -> 0.798 [0.767..0.808] at 61.6 kg; ETA_PROP_CLIMB
    = 0.704 -> 0.704. The heavier aircraft loads the same disc harder (cruise C_T 0.0869, J
    0.69).
  * T_ONSTATION_AVAIL = 1.60 h -> 1.60 h [1.47..1.66] on the full chain: the 1.5 h
    requirement is MET by +0.10 h.
  * climb (A-19): top-of-climb RoC 1.94 m/s in pd.climb_energy vs 1.96 m/s WOT here
    (rating); climb energy 1800 -> 1797 Wh.
  * launch_case(): T at exit 108.5 N / gradient 0.112 (FoM 0.70, eta_climb) -> 103.2 N /
    0.103 by BEMT; static 134.8 -> 154.9 N (PROP_FOM_STATIC 0.70 -> 0.769).
  * RPM_CAP = 4,769 rpm (flat, the U11's KV) -> a ceiling that moves with KV, sag and
    current: 2,770 rpm at end of mission and 82 A, 3,908 rpm full and unloaded.
  * ETA_ESC = 0.97 flat -> 0.980 at the cruise current, 0.969 at launch (loss model, ASSUMED
    constants).
  * PROP_D_IN = 32 in, PROP_MASS 170.2 g -> 32 in, 170.6 g (the selection holds).

  selfcheck: 914 assertions passed.

====================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
====================================================================================
  * chord law (c/D 0.030 + 0.042 parabola), hub 15% R, t/c 0.12->0.08, blade fill 0.55, hub 45 g
      a stated planform approximating the carbon folding blades in the class; no blade has been measured or weighed.
  * pitch measured to the chord line; constant geometric pitch
      manufacturers of flat-bottomed sections quote the flat; the -2 deg case is in the band.
  * Clark-Y section model: a0 5.7/rad, alpha_0 -3.5 deg, cl_max 1.30 at Re 5e5 falling 0.25/decade, cd_min 0.0085 (5e5/Re)^0.30, K 0.020 about cl 0.45, cl_min -0.75, Viterna beyond stall
      fits to the UIUC Clark-Y polars, not the polars themselves; the inboard blade is below the fit's Re floor.
  * BEMT: 24 annuli, Re and Mach on the geometric resultant, Buhl at a_w > 0.4, the highest-phi root
      numerical choices; the static case is momentum theory on a stalled inboard blade and reads high by an ASSUMED 10%.
  * iron loss = V_nom I0 at no-load speed, split 50/50 hysteresis/eddy; Rm 30 mOhm and I0 1.5 A are layer 1's class figures
      T-Motor publishes KV, mass and the rating, not the loss constants; R-PROP-2 measures them.
  * modulation limit 0.95; ESC R_on 15 mOhm, switching 6 mW/VA, quiescent 5 W
      a 12S FOC controller of the class; the ESC has not been on a bench.
  * winding limit 150 C (class H less 30 K), rating point 110 C at 25 C ambient, R_th ~ (rho V_cool)^-1/2, V_cool = V + v_i
      the copper temperature the losses are evaluated at, anchored on the rating; the thermal VERDICT is install's (A-46).
  * end-of-mission cell voltage 3.3 V
      a Si-anode discharge knee; the cell is itself ASSUMED (R-PD-CELL).
  * R-PD-MOTOR motor = the U11 scaled: torque x kq (Rm / kq, iron x kq, mass x kq), KV x kkv (KT / kkv, Rm / kkv^2); the winding anchored on its scaled rating by the U11's rule
      fixed-diameter similarity laws at the same airgap flux, current density and fill; a named part's datasheet replaces them (R-PROP-9).
  * ESC class 80 A continuous
      the class layer 1's ESC_MASS row names; the highest WOT bus current is checked against it.
  * WOT_TABLE_TOL 3% on the power table; convergence tolerances 0.01 on an eta, 5% on a mass or force, 2.5% on an endurance; 2 similarity-law steps per prop in the screen
      stated policies; each is printed where it decides something, and the chosen pair is re-solved exactly.
  * gate (e): tip Mach <= 0.5 at launch, static, the hot corner and the ISA climb at the top of the envelope
      the section model's Prandtl-Glauert validity used as a selection gate: a prop whose tip leaves the model cannot be chosen on the model's numbers; a measured map (R-PROP-1) would replace the gate with the real compressibility loss.
  * three-blade candidates carry the two-blade hub mass (45 g) and the same chord law per blade
      a folding three-blade hub is a special and heavier; the error favours the three-blade in the screen, never the choice against it.
  * ROC_CORNER_GATE 1.5 m/s at the hot mountain corner; SC_ROC_MIN 0.5 m/s
      operating decisions written as decisions; the family's selection depends on the first.
  * the band: cd_min +/-20%, +0.003 roughness, cl_max -0.10, pitch -2 deg; losses +/-10%
      named model choices, not a statistical uncertainty; a measured map (R-PROP-1) collapses it.

====================================================================================
NOT IN THIS MODULE
====================================================================================
  - blade structure, the folding hub's kinematics and its fatigue on every launch
  - prop-wash on the tail (none: the tail is out of the wash on this pusher) and on the booms
  - the acoustic signature itself — `sig` builds it on the tip speed and BPF published here
  - the harness, connector and BMS current path — `sys` — and the pack heater energy — `env`
  - a measured cell under load at -40 C: the sag here is on an ASSUMED R_dc

```
