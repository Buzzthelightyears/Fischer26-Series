---
id: "audit-26ele-design-report"
title: FISCHER 26E-LE DESIGN REPORT (revision 1)
cluster: TRANSPARENCY
source: /audits/26ele-design-report.html
depends_on: ["F.LE-PD", "F.LE-SD"]
related: ["F.7LE", "F.7A", "audit-26e-design-report", "audit-26ele-completion"]
influences: []
status: reference
trl: 2
---

# Fischer 26E-LE design report (revision 1)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Read this first. It states what the aircraft is, what each module added to it, how it
differs from the 26E, and what still fails. Every figure comes from a module in this
directory or from that module's page in `out/pages_fischer26ele_<tag>.md`; the module is
named at each table. The parent's own report is `parent/26E-DESIGN-REPORT.md`. The
completeness ledger is `26ELE-COMPLETION-STATUS.md`. Where two modules disagree, the live
list is the output of `audit_crosscheck.py`; the adjudications are in `26ELE-CROSS-AUDIT.md`.

**The short version.** The 26E-LE is the 26E airframe with the turret and the Starlink
terminal removed and an RF communications payload fitted, loitering at 1,000 m AGL. It also
carries a Silvus StreamCaster mesh node (module `msh`, section 3.19) through which it talks to
the rest of the Fischer 26 family. Layer 1 (`pd`) closed it at 61.412 kg with 4 forward strings and
3.92 h on station. That statement does not survive composition. `mass` substitutes every layer-3
build-up once and the 4-string aircraft weighs 63.657 kg, 0.845 kg over the launcher ceiling of
62.812 kg. The owner's rule of 2026-10-06 (`mass.STRINGS_RULE` 'station-time floor first') asks for
the string count that holds the 3.42 h floor. With the mesh node (0.452 kg, +17.4 W) that count is
4 strings (63.657 kg, 3.456 h), and it breaks the ceiling: the floor cannot be held under the
ceiling. The rule's fallback now adopts the most strings the launcher accepts. That is a package
decision of 2026-10-07 extending the 2026-10-06 ruling, and **the owner confirmed it on 2026-10-07**
(section 8, item i). It gives **3 forward strings (12S21P, 4,935 Wh usable): 62.688 kg, 3.38 h on station
with trim in level flight (3.376 h, 157 s under the 3.42 h floor), aft static margin 14.02%, launcher margin
+0.123 kg**. Revision 6 (2026-11-02, `26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`) books the station on the
racetrack hold pattern the aircraft is planned to fly: **3.35 h (3.346 h, 266 s under the floor)**; the string count
stays selected on the level chain, and every "3.376 h / 157 s" below is that level-chain figure. That is the composed statement (`mass.COMPOSED`). It supersedes layer 1's 61.41 kg,
4 strings and 3.92 h wherever the two differ. R-mass-LE-5 (station time) and R-mass-LE-9 (growth
reserve, station-time gate -0.538 kg) are NOT MET. R-mass-LE-4 (26E mass match) is NOT MET as an
owner-accepted deviation: +1.116 kg over the 26E's 61.573 kg, so the 26E's qualified load cases
must be re-qualified at 62.688 kg. The loft needs the keel bulkhead 20 mm aft. The rejected
alternative is the mass-matched 1 string (section 1.1). Seven of the eight numbered design failures
remain open; failure 6 (pylon fuse floor) is closed in the derivative by `rec`'s band (section 4).
Nothing has been weighed, built or flown (TRL 2).

**Scope rule D7.** The RF payload is integrated as a physical subsystem: mass, power per
mode, heat, mounting, cabling, coexistence with the aircraft's own GNSS and command link,
hardware interlocks. Its radiating performance and employment are the integrator's and are
cited from F.7A / F.7LE, never derived here (section 6, `26ELE-NOT-IN-SCOPE.md`).

---

## 1. The aircraft

### 1.1 The composed statement (`mass`) beside layer 1 (`pd`) and the 26E

| Quantity | 26E (frozen) | Layer 1 (`pd`, superseded) | **Composed (`mass`)** | Source |
|---|---:|---:|---:|---|
| MTOW, kg | 61.611 (composed), 61.573 (layer 1) | 61.412 | **62.688** | `mass.COMPOSED`, `pd.MTOW` |
| Forward strings | 0 | 4 | **3** | `mass.STRINGS_COMPOSED` |
| Pack | 12S18P | 12S22P | **12S21P** | `mass`, `pd` |
| Pack, Wh usable | 4,230 | 5,170 | **4,935** | `mass`, `pd` |
| On station, h | 1.60 | 3.92 | **3.38** (3.50 without trim) | `mass.T_ONSTATION_COMPOSED` |
| Aft static margin | 6.43% | 16.41% | **14.02%** | `mass.SM_AFT_COMPOSED` |
| Launcher margin at the corner, kg | 1.20 | 1.400 | **0.123** | `mass`, ceiling 62.812 kg |
| Fleet to hold three on station | 4 | 5 | **5** (`ops` says 6) | `mass.FLEET_COMPOSED`, `ops.N_AC_FLEET` |

The 4-string configuration on the composed statement is 63.657 kg: +0.845 kg against the
62.812 kg launcher ceiling and +2.084 kg against the 26E (`mass` section 8, finding 4). The
D4 fill option (12S23P, 5 strings) weighs 64.625 kg composed, 1.813 kg over the ceiling and not
flyable. The adopted 3 strings are the ceiling-limited count: the next string costs
+0.968 kg and puts the aircraft 0.845 kg over the ceiling. The 3-string loft needs the keel
bulkhead and main pack 20 mm aft (`mass` closure table; layer 1's 4 strings needed 45 mm).

**Why 3 strings now (rule fallback, owner confirmed 2026-10-07).** The owner's rule is 'station-time floor
first': adopt the string count that holds the 3.42 h floor, provided it fits the well, stays at or
under the launcher ceiling and holds the CG gate. Before the mesh node that count was 3 and every
gate held. The node (0.452 kg, +17.4 W) moves the station-time count to 4 strings: 63.657 kg,
3.456 h (+130 s), 0.845 kg over the ceiling. The floor cannot be met under the ceiling. The rule's
old fallback went straight to the 26E mass match, 1 string, 3.210 h, 754 s short of the floor: a
cliff. Rev 10 changes the fallback (`mass.CEIL_RULE_APPLIES`, `STATION_PRIORITY`) to the most
strings the launcher accepts, which is again 3 strings. This is a package decision of 2026-10-07
that extends the 2026-10-06 ruling. The owner confirmed it on 2026-10-07 (section 8, item i); R-mass-LE-5
and R-mass-LE-9 stay NOT MET as an accepted deviation.

**Rejected alternative.** 1 string (12S19P, 4,465 Wh), 60.751 kg, mass-matched to the 26E
(-0.821 kg), launcher margin +2.060 kg, aft margin 9.94%: station time 3.210 h, 754 s short of the
floor, station-time gate -2.574 kg. It would keep R-mass-LE-4 and misses the floor by 754 s, against
157 s for the adopted count. The station-time count (4 strings, 12S22P, 5,170 Wh, 63.657 kg, 3.456 h,
130 s over the floor) is not adopted: it is 0.845 kg over the ceiling.

**Options considered** (recommendation first; option 1 was confirmed by the owner on 2026-10-07): (1) accept 3.376 h (157 s, about 1.3% under the
floor) and confirm the ceiling-count fallback; (2) raise the launcher ceiling by 0.85 kg, or take
that mass out elsewhere, to hold the floor at 4 strings; (3) cut the node's draw: it cannot reach the
floor at 3 strings even at the vendor's 8 W floor (it needs about 11 W less, and the node's floor
alone costs 113 s); (4) relax the floor.

### 1.2 What is frozen and what is new

| Frozen with the frame (imported from the 26E, unchanged) | New or re-issued |
|---|---|
| wing 4.45 m², span 6.67 m, SD7062; pod 2.76 m; wing root 1.300 m; tail and booms; motor 1.32x U11 power; 32 in pusher; 12S18P module; 3.00 m catapult; canopy family | SDR core and tray, turret-well closure panel, forward pack module, mast-gimbal pylons (a designed fuse) with their base-stiffening plies, DOM mount, payload coax and CAN runs, nose bus, Silvus mesh node with two boom-top whips |

Source: `pd` section 1; `mfg`: of the 26E's 74 drawings 49 stand unchanged, 21 are re-issued
with a dash number and 4 are struck; 46 drawings are new; 89% common-or-modified by mass.

### 1.3 Envelope and station

| Quantity | Value | Source |
|---|---:|---|
| Station | 1,000 m AGL over the 500 m design field = 1,500 m MSL | `pd` |
| Cruise (layer 1) | 17.90 m/s TAS, 16.63 m/s EAS, L/D 16.01, 1,057 W at the pack | `pd` |
| Station hotel at EMCON-2 | 124.5 W (`pd`), 158.1 W (`sys` build-up) | `pd`, `sys` |
| V_D | 24.02 m/s EAS | `sd` |
| Limit load | +4.54 g (gust-critical) / -2.28 g | `sd` |
| Launch corner (1,500 m, ISA+35), composed 62.69 kg | peak 5.988 g against 6.0 g (margin 0.012 g), 7.017 bar(g); DA ceiling 2,710 m standard, 2,697 m +35 K | `ops` |
| Launch corner, layer 1 at 61.41 kg | peak 5.87 g | `pd` |
| Recovery | 6.915 kg at its own 61.295 kg; 7.008 kg re-converged in `mass` | `rec`, `mass` |
| Weighing band | first article +/-5% = +/-3.13 kg; 59.33 kg CALCULATED, 3.36 kg ESTIMATED | `mass` finding 10 |

### 1.4 Growth gates (`mass`)

| Gate | Dead mass to run out, kg |
|---|---:|
| (e) station-time floor, any station | -0.538 |
| (c) launcher ceiling, any station | +0.123 |
| (a) aft gate plus design margin, tail | +1.565 |
| (a) aft gate plus design margin, DOM LRU | +2.522 |
| (b) forward limit, nose | +4.070 |
| (d) airbag stroke, any station | +8.157 |

The first gate to run out is the station-time floor, at -0.538 kg: the aircraft is already past it
(3.376 h, 157 s short; secant step, `mass.time_gate()`), so R-mass-LE-9 is NOT MET. The launcher
ceiling follows at +0.123 kg. F.7LE should carry 3.38 h (trimmed, 3 strings, ISA, clear air, 158.1 W
hotel).

---

## 2. How the composed statement differs from layer 1

`mass` claims every layer-1 row once: 71 parts, 67 substituted. The adjudication table's
rejected column sums to 16.708 kg: 6.372 kg of competing claims rejected across 7 contested
items, plus 10.336 kg of exclusions (the forward pack module, pd 3.421 kg, and the recovery
system at `rec`'s own mass, 6.915 kg) where the figure replaced is layer 1's or the same
module's earlier one. The zero-substitution sweep reproduces `pd.cg_cases` and
`pd.cg_envelope` exactly (error 0.0e+00).

| Build-up | kg against layer 1 |
|---|---:|
| `sys` (harness) | +1.100 |
| `msh` (mesh node set) | +0.452 |
| `idn` (identification set) | +0.180 |
| `pay` | +0.159 |
| `install` | +0.139 |
| `stab` (pylon base plies) | +0.093 |
| `rec` | +0.089 |
| `lam` | +0.087 |
| `env` | -0.026 |
| `dyn` | -0.0004 |
| 26E's own revisions | -0.006 |
| **Build-ups, net** | **+2.266** |
| One fewer string | -0.990 |
| **Composed minus layer 1** | **+1.276** |

The build-up rows are against layer 1's rows re-evaluated at 3 strings (60.422 kg, `mass`
section 3); the bottom line is against layer 1 as published (4 strings, 61.412 kg).

The largest single finding of the derivative is the harness: layer 1 carried the payload coax
at 0.450 kg (ASSUMED, 6 runs); `sys` builds 1.994 kg of runs and credits 0.444 kg that the
swap removes. `pay` rebuilt the payload from class parts at 4.600 kg against the 3.050 kg of
the five layer-1 rows it replaces (+1.550 kg, which is +1.81 strings of energy). That growth is
why no closure both holds the station-time floor and stays under the launcher ceiling once the mesh node (0.452 kg, 17.4 W) is added.

Station time on the composed aircraft by chain (`mass` section 5):

| Chain | Composed, h | What is added |
|---|---:|---|
| L1 | 3.6117 | `pd.mission`, `pd` hotel |
| ETA | 3.6366 | `prop`'s eta, `pd` hotel |
| HOTEL | 3.5200 | `sys` hotel 158.1 W, mesh node included |
| FULL | 3.5008 | `prop` BEMT, motor, ESC and pack chain |
| TRIM | 3.376 | `sd` trim drag recomputed at this mass and CG (dCD 0.00195) |

---

## 3. Per-module headline results and DELTA against the 26E

Each module prints a DELTA table with the 26E read live from the frozen parent. The rows
below are the headline ones. Layer 3 modules other than `mass`, `mfg` and `ops` ran at layer
1's state (12S22P, `pd.MTOW` 61.41 kg, 1.276 kg under the composed 62.688 kg); `mass` and `mfg`
carry the composed 62.688 kg, and `ops` flies the composed MTOW (launcher, recovery, stand-off
sortie) and reads the composed station time from `mass`. `audit_crosscheck.py` lists the resulting disagreements
(X-1 to X-25b, X-35 to X-39); the status file tracks them.

### 3.1 `pd` (layer 1): payload swap, hotel, W&B, mission, launch, fleet

| Quantity | 26E | 26E-LE | Cause |
|---|---:|---:|---|
| MTOW, kg | 61.57 | 61.41 | swap plus forward strings, mass-matched (superseded by `mass`: 62.69) |
| Pack, Wh usable | 4,230.14 | 5,170.18 | 12S18P plus 4 forward strings (superseded) |
| Station hotel, W | 132.21 | 124.50 | camera and satellite out, EW in (EMCON-2) |
| Station altitude, m MSL | 3,700.00 | 1,500.00 | stand-off tier |
| Cruise TAS, m/s | 20.05 | 17.90 | density, mass, polar |
| Power at the pack, W | 1,258.40 | 1,057.47 | |
| L/D at cruise | 14.90 | 16.01 | turret and fairing gone |
| On station, h | 1.60 | 3.92 | superseded: 3.38 composed |
| Aft static margin, full set | 7.07% | 16.41% | R-LE-CG closure (superseded: 14.02%) |
| Peak rail g at the corner | 5.89 | 5.87 | |

Hotel per EMCON mode (`pd.HOTEL_W`, F.7A's decomposition): 74.2 W silent, 82.4 W EMCON-1,
124.5 W EMCON-2 NORMAL, 141.6 W all six, 230.2 W EMCON-3 surge (60 s maximum). Without the
closure, the balance on the most-aft fit is +5.74% (R-LE-CG).

### 3.2 `sd` (layer 2): V-n, frozen wing against its loads, new joints, trim

| Quantity | 26E | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
| V_D, m/s EAS | 24.05 | 24.02 | -0.03 | derived cruise, 1,500 m |
| n limit positive, g | 4.54 | 4.54 | +0.00 | gust |
| Root moment, ultimate, Nm (governing) | 2,221.29 | 2,229.46 | +8.17 | masts-off fit governs |
| Cap stress MS | 0.755 | 0.749 | -0.006 | frozen spar |
| Web shear MS | 0.733 | 0.728 | -0.005 | frozen web |
| Pylon slew torque, Nm | 0.00 | 0.23 | +0.23 | NEW |
| Nose item under crash, kg | 3.97 | 4.27 | +0.30 | turret to tray, new path |
| Trim drag at cruise, dCD | 0.00283 | 0.00249 | -0.00034 | CD_TRIM_CRUISE |
| Crosswind limit at exit, m/s | 3.48 | 3.48 | -0.00 | R-SD-XWIND stands |
| Roll to mast-pod strike, deg | 9.52 | 4.10 | -5.42 | belly is the low point |
| Pod height at bag contact, mm | 470.93 | 326.83 | -144.10 | no proud ball |

### 3.3 `pay`: the payload as a physical subsystem (replaces `ew`)

| Quantity | 26E | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
| Payload mass, kg | 6.92 | 4.60 | -2.32 | turret and Starlink out; core, panel, LRUs, coax in |
| Payload power at the design station, W | 105.00 | 97.29 | -7.71 | EMCON-2 against camera and satellite |
| Payload heat at the design station, W | 105.00 | 85.29 | -19.71 | less the RF radiated |
| Payload peak power, W | 140.00 | 203.00 | +63.00 | EMCON-3 surge against cryo cool-down |
| Payload cable mass, kg | 0.18 | 1.44 | +1.25 | seven LMR-200 class coax runs |
| Payload heat in the pod nose, W | 40.00 | 17.82 | -22.18 | tray |

SDR core 1.265 kg (layer 1: 0.85), harness delta 1.574 kg (layer 1: 0.45), mast-gimbal LRU
0.593 kg per side, DOM 0.332 kg. Electrical input reproduces `pd.hotel_w` in every mode by
construction. Heat at EMCON-2 is 85.3 W, of which 17.8 W in the tray. The airframe requires
70 dB of isolation from a mast port to its GNSS port; the geometric path gives 42.0 dB and the
airframe's filters make up the rest with +12.0 dB of margin (out-of-band carriers only; see
failure 1).

### 3.4 `prop`: BEMT and motor map at the new points

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| Cruise TAS, m/s | 20.05 | 17.90 | -2.15 |
| Cruise rpm | 2,132.68 | 1,870.22 | -262.46 |
| Cruise shaft power, W | 1,018.36 | 837.22 | -181.15 |
| eta_prop cruise | 0.7977 | 0.8039 | +0.0061 |
| P_el cruise incl. hotel, W | 1,258.15 | 1,055.00 | -203.15 |
| P_el cruise, trimmed, W | 1,258.15 | 1,106.01 | -152.14 |
| Climb energy, Wh | 1,797.34 | 542.12 | -1,255.22 |
| On station, h (full chain) | 1.60 | 3.93 | +2.33 |
| BPF at cruise, Hz | 106.63 | 93.51 | -13.12 |

The frozen propeller and motor are common parts; the 26E's P/D 0.90 is still the best pitch.
With trim drag the station is 3.75 h on layer 1's pack. `prop` runs at `pd.MTOW` 61.41 kg, 1.276 kg
under the composed 62.688 kg; `mass` re-flies its chain at the composed mass (section 2).

### 3.5 `install`: SDR cooling, forward module, nose bus, pusher installation

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| Pack modules | 1.00 | 2.00 | +1.00 |
| Pack mass as built, kg | 15.40 | 18.94 | +3.54 |
| Pack down case (6 g landing), N ult | 1,028.72 | 1,358.75 | +330.02 |
| Forward tray crash load, N ult | 0.00 | 565.45 | +565.45 |
| Motor winding, hot field, C | 158.80 | 158.82 | +0.02 |
| Hot-climb derate cost, min | 1.48 | 0.65 | -0.83 |
| Mount bolt MS (blade-out) | 0.99 | 1.19 | +0.20 |
| Sink mass, ESC plus SDR, kg | 0.15 | 0.27 | +0.12 |

The winding at 158.8 C against 150 C is the 26E's own open item (hot field), derated. The
forward module builds to 3.545 kg and fits the well only as two layers of six rows. `install`
runs at layer 1's 4 strings and `pd.MTOW` 61.41 kg, 1.276 kg under the composed 62.688 kg; its
loads and thermal cases are not re-run at 3 strings.

### 3.6 `dyn`: inertia, modes, slew as a disturbance, actuation

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| I_yy, kg m² | 59.885 | 59.468 | -0.417 |
| Short period zeta | 0.710 | 0.769 | +0.059 |
| CAP, 1/(g s²) | 1.850 | 1.966 | +0.116 |
| Phugoid zeta | 0.013 | 0.008 | -0.005 |
| Spiral T_double, s | 6.357 | 5.716 | -0.641 |
| Turbulence q_rms, deg/s | 2.802 | 3.232 | +0.429 |
| Slew yaw input, Nm | 0.000 | 0.454 | +0.454 |
| Least servo torque margin | 0.042 | 0.045 | +0.003 |

The phugoid goes unstable open-loop at 1.2 Vs on the station (zeta -0.0019); `fcs` holds it.
The power-on trim step at rail exit is predicted at 2.51 deg (thrust line 0.29 plus slipstream
upper bound 2.22) against a 2 deg budget, as the 26E's 2.95 deg was.

### 3.7 `flutter`: frozen wing and tail at the new V_D, fatigue

| Quantity | 26E | 26E-LE | Cause |
|---|---:|---:|---|
| 1.2 V_D requirement, m/s EAS | 28.87 | 28.83 | R-SD-LE-12 |
| Wing flutter speed, m/s EAS | 210.60 | 210.60 | same wing, same pods |
| Tail-on-booms flutter, m/s EAS | 58.28 | 58.28 | nose mass does not reach it |
| Tail flutter margin on 1.2 V_D | +101.9% | +102.2% | requirement moved |
| Tip deflection prediction at limit, mm | 103.96 | 103.37 | governing masts-off fit |
| Tray hanger laminate life, sorties | -- | 5.8e+04 | NEW (ASSUMED S-N) |

The tail margin closes on `lam`'s predicted tube modulus and stays open until the G is
measured (closure needs 3.85 GPa).

### 3.8 `lam`: delta laminates

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| New parts total, kg | 0.000 | 0.375 | +0.375 |
| Least RF, frozen laminates | 1.003 | 1.001 | -0.002 |
| Pack-forward bulkhead face RF | 1.906 | 2.353 | +0.447 |
| Coupon specimens | 426 | 510 | +84 |

Nothing frozen is re-laid (zero mass delta on wing, pod, tail and keel rows). The forward tray
cannot hang where layer 2 put it: the frame `lam26e` laid is at x 0.4825 m (250 mm arm), and
the bare disc is at face RF 0.98. A keel-bulkhead doubler (0.089 kg) restores 2.35. The pylon
fuse is a 0.42 mm 6061-T6 pin in double shear releasing at 57.4 N (3-sigma band 48.3 to 66.4 N,
inside `rec`'s live band 45.45 to 80.2 N; `lam`'s own acceptance still states `sd`'s 40.1 to 80.2 N).

### 3.9 `loft`: geometry, packing, ground line

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| CD0 at each design point | 0.02666 | 0.02306 | -0.00360 |
| Lowest point of the pod, z mm | -260.737 | -116.637 | +144.100 |
| Roll to mast-pod strike, deg | 9.523 | 3.491 | -6.032 |
| Strings housed in the nose | 0 | 4 | +4 |
| Aft margin as packed, % MAC | 7.05% | 13.65% | +6.60% |

The well closes flush (relief 0.00 mm). Layer 1's 4 strings and the tray fit together only
with the keel bulkhead 45 mm aft. The unmoved well holds 2 strings with the tray, so the composed
3 strings need the keel bulkhead and main pack 20 mm aft (`mass` closure table, on `loft`'s packer
grid). `loft` itself still packs layer 1's 4 strings; its tables are at that state.

### 3.10 `sys`: load by phase, nose bus, own links, FHA, requirements matrix

| Quantity | 26E | 26E-LE | Cause |
|---|---:|---:|---|
| Station hotel EMCON-2, W at the pack | 151 | 158.1 | four masts at EMCON-2 duty, both gimbals steer, the mesh node (17.4 W at the 12 V rail) |
| Hotel EMCON-3 surge, W at the pack | 167.7 | 270.5 | seven masts at surge duty |
| Harness mass, kg | 2.091 | 3.641 | coax to the masts and the dome |
| Aircraft links (count) | 2 | 1 | Starlink removed |
| C2 margin at the layer-1 range, dB | 20.33 | 17.32 | half the transmit power |
| FHA catastrophic sum, /FH | 0.004104 | 0.002435 | |
| Roll-loop crossover ceiling for `fcs`, rad/s | 5.807 | 6.071 | same wing mode, notch width searched continuously at the phase budget (post-GVT band) |
| On station, h | 1.602 | 3.796 | corrected hotel |

The parent's three-point notch grid returned 3.14 rad/s for the roll ceiling; the continuous search gives 6.07 rad/s, and `fcs` flies 4.03 rad/s inside the admissible band 1.00 to 6.07 rad/s (floor MIL-F-8785C para 3.3.1.2 Table VII p.23, Level 1 Class I Cat C, tau 1.0 s, read in the primary text; rail launch and recovery as Cat C is the package's analogy; the Cat B cruise/loiter floor 0.71 rad/s is reported separately; section 4, failure 3). The matrix holds 48 requirements (12 new). The aircraft's own C2 link is a platform item, not the RF payload (D7 ruling, section 6); its keys are `radiated_power_dbm` and `ant_gain_dbi`. The Silvus mesh node is a hotel row of 17.4 W at the 12 V rail (`msh`, section 3.19): at EMCON-2 it costs 18.9 W at the pack with the avionics conversion loss on it, which is why the build-up rose from 139.2 W to 158.1 W. Hotel at the pack by mode: 94.4 W EMCON-0, 113.2 W EMCON-1, 158.1 W EMCON-2, 176.3 W EMCON-2 all six, 270.5 W EMCON-3 surge; cold corner at EMCON-2 183.3 W. The pack cannot be recharged in 1.0 h: the cell
ceiling takes 1.90 h even on a 3.5 kW charger, so layer 1's turn-round is a pack swap.

### 3.11 `env`: cold corner, hot day, icing at the lower station

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| Heater energy, climb plus station plus descent, Wh | 14.53 | 98.16 | +83.64 |
| Ground power on the umbilical, W | 391.13 | 476.33 | +85.21 |
| On station, arctic, with environment, h | 1.62 | 4.12 | +2.50 |
| On station, arctic mountain, h | 1.50 | 3.89 | +2.40 |
| Pack peak temperature, hot sortie, C | 56.22 | 87.98 | +31.76 |
| On station iced, h | 1.03 | 2.70 | +1.67 |

T_CLUSTER_MIN_C is -46.5 C. Layer 1's cold row (4.26 h) is not an upper bound; the
environment-corrected figure is 4.12 h.

### 3.12 `rec`: canopy, reefing, airbag, ground line, gimbal stow

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| Recovery system mass, kg | 7.059 | 6.915 | -0.145 |
| Canopy S_o, m² | 60.919 | 60.599 | -0.320 |
| H_MIN_UPSET, m AGL | 410.976 | 412.807 | +1.831 |
| Airbag h0, mm | 623.633 | 430.005 | -193.628 |
| Airbag mass, kg | 0.895 | 0.773 | -0.122 |
| Sink at station, m/s | 5.586 | 4.994 | -0.592 |
| Descent time from station, min | 10.371 | 3.421 | -6.950 |

`rec` now takes the belly plane from `loft`'s drawn belly (-0.1166 m), not sd.Z_LOWEST_LE (-0.1327 m). The mast pod touches at 5.39 deg of roll at the bottom of the stroke (4.37 deg on the cooled bag at rest, 3.49 deg with the bag empty) and the wing tip at 6.70 deg (6.24, 5.85); the earlier 6.00 and 7.38 deg were on the wrong belly, and QA's estimated 7.11 deg for the tip is superseded by the run. Strike probability per landing inside the 5.0 m/s wind limit: pod 0.2731, tip 0.1939, so about one pylon-fuse release per 3.7 landings (the page rounds to 4) and 28 spare pins per 100 landings. Sign correction: at the bottom of the worst-corner stroke a down-pointed mast tip is 123 mm below the ground (one at el -45 deg, 35 mm below), so the bag does NOT keep a down-pointed mast off the ground, as earlier prose said; the stow clears the stroke. The gimbals must stow aft within 1.30 s.

### 3.13 `ops`: launcher, stand-off geometry, rotation, charging, hazards

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| Reservoir pressure, corner, bar(g) | 6.784 | 7.017 | +0.233 |
| Peak rail g, corner | 5.886 | 5.988 | +0.102 |
| g margin to 6.0 g, corner | 0.114 | 0.012 | -0.102 |
| Max tailwind at the corner, m/s | 0.178 | 0.019 | -0.158 |
| DA ceiling, g gate, standard / +35 K day, m | 2,887 / 2,874 | 2,710 / 2,697 | -177 |
| Station time per sortie, h | 1.500 | 3.328 | +1.828 |
| Dead-stick glide range, km | 47.68 | 16.19 | -31.49 |
| Sorties per 24 h | 18.00 | 22.77 | +4.774 |
| Airframes | 4 | 6 | +2 |
| Pack sets | 6 | 9 | +3 |
| Chargers (field class) | 3 | 6 | +3 |
| Fuel per 24 h, L | 47.11 | 68.16 | +21.05 |
| Crew per 24 h | 15 | 27 | +12 |
| Recovery field side, m | 360.0 | 360.0 | +0.000 |
| Nominal deployment height, m AGL | 290.0 | 290.0 | +0.000 |
| Runaway heat, full pack, MJ | 19.91 | 23.22 | +3.318 |
| Runaway burn time, s | 300.0 | 350.0 | +50.00 |

`ops` flies the composed MTOW (`ops.MTOW_COMPOSED`, 62.69 kg) through the launcher, the
recovery and the stand-off sortie, and reads the composed station time from `mass` (3.38 h, 21P,
trimmed) less the 54 Wh homeward cruise: 3.328 h per sortie (`ops.T_STATION_H` 3.328 h). The
launcher corner needs 7.017 bar(g) and peaks at 5.988 g, a margin of 0.012 g that a 0.02 m/s
tailwind uses up; the g gate caps launch at 2,710 m density altitude (2,697 m on a +35 K day,
1,522 m field elevation). The shoe sees 5,521 N ultimate at the corner peak against layer 2's
5,303 N: not covered (`ops` listing). Recovery: 360 m field, deployment at 290 m AGL, upset floor
413 m AGL. Climb and descent (`T_CLIMB_S`, `E_CLIMB_WH`, `E_DESC_WH`) still come from layer 1's
mission at 61.41 kg (climb 542 Wh) and are labelled so in the module. Rotation option A2 (both
modules swapped, two technicians, 20 min turn): 6 airframes, 9 pack sets of 21P, 6 x 1.5 kW
chargers, 2 x 10 kVA, 68 L of petrol and 27 crew per 24 h, 22.8 sorties a day; charging in place
needs 11 airframes. The hazard section is on the composed 21P set: 23.22 MJ over 350 s; the
forward module (3 strings, 36 cells) is 3.3 MJ over 50 s and vents 346 L of gas into a nose
compartment of at most 21 L (17x its volume). The vent it needs stays 9 cm² (8.77 cm²,
`ops.A_VENT_NOSE_CM2`): the area is set by the gas flow rate at one cell per 1.39 s, not by the
module's total volume, so the third string lengthens the venting but does not enlarge the vent.
`lam` proposes a 12 cm² latched relief flap (R-LAM-LE-9) rather than a cut-out, so the area passes on
paper (X-25); the site is open (X-25b), the flap is not booked in mass (about 8 g, ESTIMATED), and
the closure panel stays sealed and flush.

### 3.14 `sig`: passive signatures only (RF emission is not modelled, D7)

| Quantity | 26E | 26E-LE | Cause |
|---|---:|---:|---|
| Worst ground RCS X, m² | 5.591 | 5.946 | plate out, lower elevation |
| X-band cUAS-class range, km | 12.3 | 12.49 | RCS, aspect |
| Radar horizon, 10 m mast, km | 246.2 | 143.4 | altitude |
| Overhead margin, night, dB | -13.79 | -4.624 | altitude |
| Station time, h | 1.602 | 3.924 | `pd` |

The computed acoustic floor altitude is 696 m AGL; staying low is worth +84.4 min of station
against the same fit at 3,200 m.

### 3.15 `fcs`: margins at the new plants, notch, slew, reversion

| Quantity | 26E | 26E-LE | Delta |
|---|---:|---:|---:|
| Worst phase margin, deg | 48.246 | 47.995 | -0.250 |
| Worst gain margin, dB | 7.380 | 7.962 | +0.582 |
| Pitch scheduled-gain factor | 0.560 | 0.902 | +0.342 |
| Worst structural peak, pitch loop, as flown, dB | -8.000 | -7.108 | +0.892 |
| Roll-rate loop crossover, rad/s | 5.697 | 4.028 | -1.669 |
| Heading excursion from a gimbal slew, arcmin | 0.000 | 0.533 | +0.533 |

All rigid margins are met. The pitch inner loop's structural peak, -7.11 dB, fails the -8 dB
criterion as flown; the re-tune is x0.902 on the pitch scheduled gain. A lost C2 link with no
second path comes home on 470 Wh against 333 Wh needed (1.4x).

Roll-rate loop crossover is 4.03 rad/s, inside the 1.00 to 6.07 rad/s handling band (floor MIL-F-8785C para 3.3.1.2 Table VII Level 1 Cat C, by analogy; `sys` ceiling 6.07; `fcs` at its structural gain ceiling 6.30). The bounded quantity is the roll gain: the structural-ceiling K_p is x1.137 the flown K_p, and a 1.5% K_p loss removes the crossing. The roll law rests on the GVT: on the pre-GVT band the same search admits 3.27 rad/s, below the flown 4.03. The parent's roll-rate crossover rule (2 x break, 21.87 rad/s) is NOT MET; limits of the roll basis are in section 4, failure 3.

### 3.16 `mass`: the composed statement (section 1)

The module's own DELTA: composed MTOW 61.611 to 62.688 kg (+1.077), pack 4,230.144 to
4,935.168 Wh, payload group 5.234 to 4.736 kg, recovery 7.059 to 7.008 kg, CG aft limit
36.219 to 28.623% MAC, CG forward limit 23.740 to 25.650% MAC, on station 1.602 to 3.376 h,
station-time gate 1.659 to -0.538 kg. The mesh node (`msh`, 0.4522 kg) enters as a new part of the
avionics row. The closure section prints the owner ruling (2026-10-06) and its rev 10 consequence:
the station-time count (4 strings, 63.657 kg, 3.456 h) breaks the launcher ceiling by 0.845 kg, so
the most strings the launcher accepts are adopted, 3 (owner confirmed 2026-10-07); R-mass-LE-5 and
R-mass-LE-9 NOT MET, R-mass-LE-4 NOT MET as an owner-accepted deviation (+1.116 kg), the 1-string
mass match (60.751 kg, 3.210 h) rejected.

### 3.17 `mfg`: common parts, delta tree, BOM, tooling, ATP, handover

| Quantity | 26E | 26E-LE |
|---|---:|---:|
| Aircraft mass at the BOM, kg | 61.61 | 62.69 |
| Drawings in the tree | 74 | 116 |
| BOM lines | 52 | 92 |
| Cells in the pack | 216 | 252 |
| Acceptance lines | 61 | 91 |
| Touch hours, first unit | 223.50 | 274.44 |
| Build calendar, one unit, days | 14.96 | 16.27 |
| First unit, EUR (in-house scope) | 58,395 to 141,993 | 33,516 to 69,055 |
| Tooling NRE, new + modified, EUR | 0 | 8,291 to 24,054 |

Tooling NRE is EUR 8,291 to 24,054: 9 new tools at EUR 7,850 to 21,400 plus rework of 3
modified tools at EUR 441 to 2,654. First unit EUR 33,516 / 51,285 / 69,055 (lo / mid / hi; USD
mid 57,568); lot-of-10 average EUR 27,237 / 42,392 / 57,547. USD figures and the two USD-sourced
lines (cells, motor) are converted at 1.1225 USD/EUR (ECB reference rate for 2026-10-02, read from
the ECB USD graph page; ASSUMED until refreshed). The parent derived those lines from list prices
(Molicel P45B USD 6.99 per cell, T-Motor U11 II USD 349.90) at 1.1367, labelled 2026-09-25; the ECB
gives 1.1367 for 2026-09-24 and 1.1403 for 2026-09-25. Re-basing moves the first unit +68 / +113 /
+159 EUR (at 1.1367: 30,537 / 45,485 / 60,432) and the lot-of-10 average +101 mid. The 26E column
stays at the parent's 1.1367, so EUR 113 of the mid LE-against-26E change is currency, not design.
The forward-module cell line is 26ELE-551 (36 x 21700, 3 strings x 12S). **P45B price, information
only (closed by owner ruling 2026-10-06):** USD 6.99 is a vendor sale price (regular USD 9.99,
+43%); the P45B is a low-cost commodity part the builder sources at the best price, no design
action. At the regular price the first-unit mid moves +3,536 EUR (+6.9%). The
`stab` plies are in 26ELE-761: material EUR 8.2 to 14.5 inside the line's band plus 0.08 h of
layup (labour EUR 5 to 7, in the payload group's hours), EUR 13 to 22 per aircraft. The DOM
pad tolerance chain closes by 1.2 microns and the shop's tray station allowance is 104 mm. The
BOM aircraft is 1.28 kg heavier than layer 1 as published (3 strings against layer 1's 4, with
the build-ups). The mesh node is in 26ELE-787 (node), 788 (whips) and 789 (harness): the avionics
group is now 20 lines, 5.603 kg, EUR 7,081 to 17,556, and the node's price is ASSUMED (USD 3,000 to
9,000, quote only, ITAR), which is why the first-unit mid rose from EUR 45,744 to 51,285. Open: ATP
line PAY-20 (failure 5).

### 3.18 `stab`: airframe side of the gimbal mounting base

| Quantity | Baseline (4/4 plies) | Flown (12/8 plies) | Cause |
|---|---:|---:|---|
| Pod-on-base first mode, floor, Hz | 4.85 | 19.61 | plate and pad plies (plate FE) |
| Pod-on-base first mode, nominal, Hz | 5.11 | 20.58 | |
| Pod-on-base first mode, ceiling, Hz | 5.68 | 24.42 | pad edge condition and E +10% |
| Floor / wing band top (rule: >= 2.0) | 0.639 | 2.586 | separation rule, band top 7.58 Hz |
| Pod / pad motion at the wing band top | 0.691 | 1.176 | 1 / abs(1 - r^2), undamped |
| Gimbal-loop crossover ceiling, Hz | 0.970 | 3.921 | f_base / 5 |
| Added laminate mass, both pylons, kg | 0.000 | 0.093 | to `mass` as a new row, to `mfg` in 26ELE-761 |

**Model.** The beam-strip models overstated stiffness (plate 4.54x, pad 2.80x, kept as cross-check columns). Plate and pad are an own Kirchhoff plate FE (Bogner-Fox-Schmit, pure Python), validated on the square-plate centre-load coefficients (0.01160 simply supported, 0.00560 clamped) and within 2% of an independent QA fine-mesh FE. Transverse shear is taken as SHEAR_KD 0.95 on the plate's rocking stiffness (ASSUMED). The FE is a lower bound: no bolt preload, no plate-to-pad contact. The knockdowns KD_PLATE and KD_PAD are removed.

**Adoption.** The lightest pair whose FE floor (E -10%, pad simply supported, worst pose) clears 1.10 x 15.16 = 16.68 Hz: **12 plate plies and 8 wing-pad plies per pylon** (previously 8/8, before that 12/4), floor 19.61 Hz, nominal 20.58, ceiling 24.42, +92.7 g for the pair, EUR 13 to 22 per aircraft. 8/8 fails at 13.5 Hz. The baseline 4/4 floor is 4.85 Hz, BELOW the 6.41 to 7.58 Hz wing band, not above it. Gimbal handover (f/5) 3.92 Hz (24.6 rad/s); the 5x ratio has no source and is ASSUMED, accepted by the owner (2026-10-06) as an assumption for prototype tuning. Plies laid in blocks; repeated units carry about 0.85x of D (CLT check in section 9).

**Skin credit: quantified, not taken.** The parent's box skin at the pylon station (1 twill ply at 45 per face) stacked over and under the pad, full composite action, raises the floor from 19.607 to 22.422 Hz (+14.4% on the adopted 12/8 pair; +6.1% on 8/8, where QA's earlier '+7%' estimate was made; the pad carries 49% of the rocking compliance on 12/8 against 22% on 8/8). The adopted floor keeps no credit: the face-to-pad bond and the faces' continuity at the pad edge are not verified. Owner decision (2026-10-06): keep it uncredited; the floor stays at the no-credit 19.607 Hz and the +14.4% is a quantified reserve.

**Ply bond (R-STAB-LE-7).** The adopted floor assumes the 8 pad plies co-laid, one laminate, one cure, block order; R-STAB-LE-7 makes that a drawing requirement. A secondary-bonded 4-ply doubler over the parent's 4-ply pad brackets as: zero shear transfer 12.78 Hz (-34.8%, below both the 16.68 Hz adoption floor and the 15.16 Hz separation line), full transfer 21.02 Hz, adhesive by the gamma method at G_a 0.70 GPa / 0.20 mm (ASSUMED) 20.98 Hz, at 0.07 GPa 20.65 Hz. The bond's shear transfer cannot be inspected after cure, so a bonded doubler is a concession that re-opens R-STAB-LE-1 and -2.

**Flutter.** The wing-pad plies change the wing hardpoint layup (`lam` MAST_HP). QA re-ran flutter at the adopted mass (scratch script, not a module output): `stab.DM_ADOPTED` 92.72 g total = 46.36 g per pylon at 45% semi-span, 0.336 x/c. Wing bending moves -0.070% to -0.077%, flutter speed -0.059% to +0.092%, F_TARGET -0.012 Hz; at 1.25x (58.0 g per pylon) -0.087% to -0.096%, +/-0.115%, -0.015 Hz. The wing margin stays about +631% on the 1.2 x V_D requirement (28.83 m/s EAS); the tail sets the limit at 58.28 m/s, +102%. No double counting: the pod is already in the flutter model at 0.60 kg against the 0.593 kg payload gimbal. No module re-run needed.

**Turbulence: design basis decided.** The governing spectrum is von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit (`GUST_GOVERNING`). The primary documents govern it: MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 [678] both say the von Karman form shall be used where feasible, for consistency with the structural analyses. 14 CFR 25.341(b), FAA AC 25.341-1, Moorhouse and Heffley (NASA NTRS 19870012922) and the MathWorks von Karman block documentation agree. The wing line sits far above the integral-scale break, where von Karman's omega^-5/3 tail is the more correct form; Dryden (the parent's L = 1,750 ft) is kept as a column, not the basis. Sears is not credited because the modal model keeps quasi-steady aerodynamic damping, so attenuating only the gust force would not be a consistent bound; it is the lower bracket. Sigmas are MIL-F-8785C Fig. 7 p.49 ('Medium/High Altitude Only'; altitude axis in thousands of feet, MSL or AGL not stated, taken as AGL) at 1,000 m AGL (3,281 ft, above the 2,000 ft floor of the medium/high-altitude model): light 2.220, moderate 3.159, severe 6.624 m/s (P 1e-2, 1e-3, 1e-5). The table values are JSBSim's transcription (FGWinds.cpp POE_Table), CONFIRMED against the primary figure digitized at 3,281 ft: about 7.0 / 10.0 / 22 ft/s against the package's 7.28 / 10.36 / 21.73 ft/s, within reading accuracy. The severity mapping (Light/Moderate/Severe to 1e-2/1e-3/1e-5) is NOT in MIL-F-8785C; it is the MathWorks mapping, and MIL-HDBK-1797 Fig. 262 reads similarly. The parent's 0.1 x W20 set (0.772, 1.543, 2.315 m/s) is the low-altitude model (about 2,000 ft AGL and below, para 3.8.1 p.60; Fig. 10/11 scale-length formulas for 10 to 1,000 ft) and stays in the CSV as `rms_low_alt_sigma`.

| At the pad, RMS (governing point per channel) | light | moderate | severe |
|---|---:|---:|---:|
| vertical, m/s², von Karman (Dryden) | 2.07 (1.22) | 2.95 (1.74) | 6.19 (3.65) |
| roll rate, deg/s, von Karman (Dryden) | 3.01 (2.49) | 4.29 (3.55) | 8.99 (7.44) |
| yaw rate, deg/s, von Karman (Dryden) | 4.21 (4.36) | 5.99 (6.21) | 12.56 (13.03) |

At the parent's low-altitude moderate sigma (1.54 m/s) the governing table gives 1.44 m/s² vertical, 2.09 deg/s roll, 2.93 deg/s yaw. Band-limited to the wing-line window (4.81 to 9.48 Hz), von Karman is 2.11x Dryden on a_z and 2.14x on roll rate. The wing line itself (6.41 to 7.58 Hz, moderate): von Karman quasi-steady 1.92 m/s² and 3.11 deg/s (governing, in the spec table), Dryden 0.85 m/s² and 1.45 deg/s, von Karman x Sears |S| 0.42 at k 0.76: 0.75 m/s² and 1.39 deg/s. The Sears factor is the Liepmann approximation; the exact |S| at k 0.76 is 0.441 against 0.416, so the lower bracket is about 6% low in |S|. QA reimplemented the PSDs independently: maximum relative error 0.0. **Dryden convention.** The handbook's Dryden (L_w 875 ft in its 2 L_w/pi form) is the same spectrum as the 8785C/MathWorks Dryden at 1,750 ft, so there is no second Dryden; the von Karman spectrum is identical in both documents. The Dryden-to-von Karman gap is real: wing-line band RMS ratio Dryden over von Karman 0.475 on a_z (von Karman about 2.1x). Only the 8785C form fed 875 ft, which neither document specifies, would give 0.652. Accelerations are inertial, not specific force. Not covered (the integrator adds): propeller orders, motor and ESC content (MIL-STD-810H 514.8 Annex D Cat 13 kind), launch and landing shock, discrete gusts, orbit rates (18.1 deg/s at 30 deg bank), gimbal reaction torque, q_g, r_g and u_g, antisymmetric wing modes. The base-motion table is `out/26ele_base_motion_spec.csv`.

**Propeller orders (R-STAB-LE-6): DEFERRED by owner to prototype tuning (2026-10-06).** No order enters the predicted mode band 19.6 to 24.4 Hz. 1P sits inside the 20% guard (15.7 to 29.3 Hz) at 1,655 to 1,758 rpm: cold ISA-45 cruise 1,702 rpm (28.4 Hz, +16% from the band) and 1.2 Vs at the station, ISA-45, 1,655 rpm (27.6 Hz, +13%). The owner rules it out of the design; the prototype builder tunes it on the prototype. The clearances stay as information; the adopted pair is not changed.

Nothing is measured; the GVT (R-STAB-LE-1) and the stiffness test (R-STAB-LE-2, >= 481 N m/rad) decide.

### 3.19 `msh`: the Silvus mesh node and the MAVLink 2 interface

Every Fischer 26 family aircraft talks through a Silvus StreamCaster MANET (the owner's Fischer 26
technical documentation). The package had no node. `msh` (layer 3, page F.LE-MSH, generated by
`gen_26ele_msh_page.py`) books it; it is new, so there is no 26E column.

| Quantity | Value | Basis |
|---|---:|---|
| Node set mass, kg | 0.452 | node 258 g, mount 40 g, 2 whips with brackets 20 g each, 2 coax runs 42.5 g each, 12 V feed 14.4 g, Ethernet to the SDR core 14.8 g (parts ESTIMATED, runs CALCULATED) |
| Place | main bay, avionics tray, x 0.89 m; whips on the boom tops at x 2.21 m, y +/-0.82 m | two quarter-wave whips, 0.250 m at 300 MHz |
| Power at the 12 V rail, W | 17.4 mean where transmit is permitted; 8.0 receive-only in EMCON-0; ceiling 26.7 | vendor floor 8 W, ceiling at a 2 W setting; mean position ASSUMED |
| Cost in station time | 14.1 s per watt; about 245 s for the node (113 s at the floor, 377 s at the ceiling) | layer 1's mission function |
| Hot flight, bay air 46.5 C, mean draw | case 78 C (+7 K to 85 C) at the bracket-coupled coefficient; 124 C in still air | R-MSH-8 OPEN (bench) |
| Hot ground soak, 67.1 C | 82 C with transmit inhibited (+3 K); 98 C at the mean draw (-13 K) | R-MSH-9 OPEN (bench); ground rule: transmit inhibited and the ground-support fan on the bay inlet |
| Cold, bay air -46.5 C | 6.5 K below the -40 C limit at switch-on; -31.4 C running on the floor draw | R-MSH-10 BOOKED: ground pre-warm |
| MAVLink 2, signed | 16.4 kbit/s (own 12.4, 8 peers re-published as ADSB_VEHICLE 4.0); signing adds 3.8 | 2.2% of the 921600 baud FC to core link; R-MSH-12 MET |

**Variant (ruled 2026-10-07).** The node is the standard single-band SC4400E: 258 g, -40 to +85 C,
9 to 20 V, from the Silvus StreamCaster 4400 SC4400E Enhanced datasheet, 2026 revision, re-read on
2026-10-07 through a page summariser (standard 258 g, dual band 288 g, OEM short fin 861 g, OEM long
fin dual band 1009 g; 8 W receive, 8 to 24 W at 1 W transmit, 8 to 43 W at 8 W, 8 to 100 W at 20 W).
The 2021 sheet's 1134 g and +65 C is superseded and is not a current standard variant. R-MSH-11 is
MET. What remains: the purchase order names the SKU and Silvus confirms it, because the sheet was read
through a summariser. The dual band variant would be 288 g (+30 g) and is not booked.

**Cold start (ruled 2026-10-07).** R-MSH-10 is BOOKED as a ground pre-warm: no heater, no added mass.
The node stays off until the avionics tray air is at or above -35 C on a ground probe (5 K above the
-40 C limit, margin ASSUMED). A launch-queue line goes in the ATP and the ops checklist, and a bench
cold soak proves it. A thermostat film heater stays the fallback if the soak fails. Bay air of
-46.5 C at the corner is 6.5 K below the limit at switch-on; running on the floor draw the case
holds -31.4 C.

**Hot ground rule (ruled 2026-10-07).** On the ground the node is powered only with transmit inhibited
and the ground-support fan on the bay inlet (the same fan as PAY-20); mean-draw operation on the ground
is not permitted. The case is 82 C with transmit inhibited at the bracket-coupled coefficient (+3 K)
and 98 C at the mean draw (-13 K); the bench measures the case with the fan.

**Heat.** The node does not close in a still bay. The case holds 78 C only at the bracket-coupled
coefficient (h = 20 W/m² K); in still air (h = 8) it is 124 C. At the ceiling draw held for a whole
sortie (a bound) the case is 95 C (-10 K). R-MSH-8 and R-MSH-9 are the two open items (both bench).
R-MSH-1 and R-MSH-10 are booked and R-MSH-2 to 7, 11 and 12 are met: the whips stand at least 0.65 m from every pylon and the
dome, 1.07 m from every identification site and 1.97 m from the belly C2 element and the GNSS
antenna, and the 12 V feed drops 0.23% at the ceiling draw (geometry and electrical checks only).

**MAVLink 2 interface.** Signing is mandatory (13-byte signature, 32-byte key). Link id 0 is the mesh
(primary), link id 1 the aircraft's own 915 MHz direct link (`sys.C2_LINK`, the independent
fallback), link id 2 USB maintenance (bench only); one key set per fleet, distinct replay windows.
With no signed ground heartbeat on link 0 for 5 s (MESH_LOSS_TIMEOUT, ASSUMED) the router moves the
downlink to link 1; with none on either link for 45 s (BOTH_LOSS_TIMEOUT, ASSUMED) the flight
controller's long failsafe acts. System ids (a proposal): relay 1-19, 26E 20-39, 26E-LE 40-59,
ground 250-255. Component ids: autopilot 1, SDR core router 191, UDP bridge 240, mesh node as radio
68. The router accepts nothing unsigned from the mesh and forwards commands only from a whitelisted
system id.

**Router reference code.** `toolkit/mesh_router_ref.py` (about 250 lines, pymavlink 2.4.50, pure Python)
and `toolkit/test_mesh_router_ref.py` (11 tests, all pass: 10 router tests and one simulation test) implement: MAVLink 2 frame parse with CRC
extra; the 13-byte signature check (SHA-256, first 6 bytes, 32-byte key); a replay window per
(sysid, compid, link id) stream with a 60 s start window (ASSUMED); a whitelist per source class
(ground, peer), with peer commands never forwarded; a token-bucket rate limit per (sysid, msgid)
(ground 10/s burst 20, peer 2/s burst 4, ASSUMED); peer GLOBAL_POSITION_INT re-published as
ADSB_VEHICLE; frames to the flight controller stripped of the signature (the serial link is inside
the trust boundary); and the MESH_LOSS 5 s and BOTH_LOSS 45 s supervision. `toolkit/mesh_sim.py` is a pure Python loopback simulation of the router (ground heartbeat 1 Hz per up link, peers at 5 Hz, supervise sampled every 0.5 s). With the 5 s and 45 s timers: mesh out 25 s with 915 up gives MESH_LOST at 14.5 s, back to OK, never BOTH_LOST; mesh and 915 both out 30 s gives MESH_LOST at 14.5 s, no BOTH_LOST, recovery; both out 60 s gives BOTH_LOST at 54.5 s (last heartbeat 9 s plus 45 s), recovery; a replayed old heartbeat during a 20 s outage is dropped (32 replay drops) and does not reset the timers. Peer positions are re-published as ADSB_VEHICLE, rate limited at 2 per s per peer. It simulates router logic only: no radio, no mesh timing model, no range or rate figures (D7). Status: reference only.
It is not compiled for the aircraft, not run in SITL, not on the SDR core, not on a bench, and has no
key provisioning. The stock mavlink-router still lacks all of this; the Ukrainian side ports and
proves it. It is not part of the 18-module build and is not scanned by the build or the test suite.

**Encyclopedia chapters (read 2026-10-07).** Sten 26 control: FHSS 868/915 MHz ELRS plus the about
300 MHz Silvus, automatic failover, a per-vehicle lost-link action, EMCON modes, and the 26E-LE
deliberately Starlink-independent; it gives no MAVLink routing, system id or signing detail and is
consistent with this design. LTE mesh C2: link order MANET (300 MHz Silvus), LTE (Quectel RM500Q-GL,
EUR 125 per drone plus EUR 10 per month, no mass or power given), host-nation LTE, then
terrain-following GNSS. AES-256 covers the MANET only; the LTE transport is unencrypted unless a VPN
is layered on it. LTE is not added to the 26E-LE (owner ruling), which keeps its own 915 MHz link as
the independent fallback. Quoted claims, not derived (D7): MANET 40 Mbps, under 45 ms, reconvergence
5 to 30 s (Silvus published data); the first-read chapter quoted 2 Mbps, so the encyclopedia
disagrees with itself. Engineering flag: the quoted 5 to 30 s reconvergence (a CITED claim, D7, nothing derived) puts MESH_LOSS_TIMEOUT
(5 s) at the bottom of that span (a reconvergence can move the downlink to link 1 and back, which is
harmless). BOTH_LOSS_TIMEOUT (45 s, FS_LONG_TIMEOUT 45) is the top of that span plus 50 percent (ASSUMED,
owner ruling 2026-10-07), so a reconvergence with the 915 MHz link also out does not trip the long
failsafe. Cost: at the 17.90 m/s station cruise (ops page) the failsafe acts 15 s later, 806 m of flight instead of 537 m after the last heartbeat. The owner still replaces both timeouts after a bench measurement. Neither chapter gives MAVLink routing,
system ids or signing detail, so the identifier plan stays a PROPOSAL.

**Scope.** D7 unchanged: no range, link budget, antenna gain or pattern is computed, and the
encyclopedia's range figures are quoted claims only. Design failure 1 (co-band coexistence) now
covers two links, the 915 MHz C2 link and the mesh; nothing is computed for the mesh. The 26E-LE
still carries no Starlink (confirmed by the Sten 26 chapter, which states the 26E-LE is deliberately
Starlink-independent): beyond the nearest relay only the 915 MHz link remains (section 8, item m). Audit X-38 (node mass: `msh`, `mass`, `mfg` rows 26ELE-787 to 789) and X-39
(node load: `msh`, `sys`) PASS. Not covered: the two boom-root masses against the wing modes (a
ground vibration test with the whips fitted settles it), cable loss, the node's own configuration
and export control (the encyclopedia calls the SC4400 ITAR-controlled).

---

## 4. Open design failures

Stated plainly. Each is a computed failure of a requirement or a limit, not a missing input.
Failure 6 is closed in this revision (row 6); the other seven stay open.

| # | Failure | Requirement or limit | Computed | Where |
|---|---|---|---|---|
| 1 | **C2 co-band isolation.** If a payload carrier falls on the aircraft's own C2 band (915 MHz case), no filter closes it. | `pay` airframe-side requirement: 60 dB to the C2 port | 3 of 3 C2 pairs (pylon L, pylon R, DOM) are co-band and need 128 dB beyond the coupling (126 dB for the DOM); free-space coupling is 22.1 dB at 2.03 m | `sys` R-sys-LE-7, `pay` R-pay-LE-5 |
| 2 | **Catastrophic FHA.** | 1e-06 per FH | 2.4e-03 per FH (26E 4.1e-03): FAILED by 2435x; 2.7e-04 with a drop-tested recovery, still FAILED by 267x. H5, the recovery demanded on every flight, dominates. | `sys` R-sys-LE-11 |
| 3 | **Roll-rate crossover rule, `sys` against `fcs`.** The parent's rule (loop crossover at least 2 x the roll-mode break; its 'tracking' rule, an ASSUMED rule of thumb) is NOT MET. | crossover >= 21.87 rad/s | 21.87 rad/s asked against a 6.07 rad/s `sys` ceiling (post-GVT band), 3.6x short, and it cannot be met on the frozen 5.4 to 7 Hz modes; `fcs` flies 4.03 rad/s, inside the 1.00 to 6.07 rad/s handling band (floor MIL-F-8785C para 3.3.1.2 Table VII p.23, Level 1 Cat C, tau 1.0 s, by analogy; Cat B floor 0.71 rad/s kept separately), and crosses at 6.30 rad/s at its structural gain ceiling. The earlier `sys`/`fcs` disagreement (3.14 against 4.03 rad/s) was a grid artifact in `sys` and is closed | `sys` R-sys-LE-10, `fcs`, audit X-19, X-19b, X-19c |
| 4 | **PA heat in the nose bay.** The design closes only with the PA heat in the mast pods. | forward module held under the cell's 60 C | with the PAs bounded into the tray: bay air 98 C in flight, forward module peaks at 88 C; tray heat 38.7 W against 16.4 W with the PAs in the pods (`pay` carries 17.8 W) | `env` R-ENV-LE-5, R-ENV-LE-6, `install`, audit X-20 |
| 5 | **Install ground +50 C tray against the ATP limit.** ATP line PAY-20 cannot pass in still air; it passes on paper only with a ground-support fan of 1.0 m/s on the duct inlet (80 C, `install.GROUND_FAN_OK`). | tray case 85 C at +50 C ambient, EMCON-0, 1 h | case 106.5 C (sink 102.9 C), 22 K over; `install.GROUND_SILENT_OK` is False | `install` R-install-LE-7, `mfg` PAY-20 |
| 6 | **sd.FUSE_LO below the iced ultimate. CLOSED in the derivative.** | pylon fuse must not release below the iced flight ultimate | iced ultimate 45.45 N against layer 2's FUSE_LO 40.1 N (1.133x). R-rec-LE-5 now holds above the larger of the dry and iced ultimates (45.45 N) and releases by sd.FUSE_HI (80.2 N); the pin releases at 57.4 N (3-sigma band 48.3 to 66.4 N, inside 45.4 to 80.2 N). X-16b PASS; sd.FUSE_LO stays an adjudicated layer-2 contradiction (X-16 FAIL). Residual: the 48.3 N floor's 1.06 margin over 45.4 N rests on the ASSUMED 20 min ice exposure, and `lam`'s R-LAM-LE-2 acceptance still reads 40.1 to 80.2 N | `rec` R-rec-LE-5, `env` R-ENV-LE-8, `sd` R-SD-LE-3, audit X-16, X-16b |
| 7 | **sd.XWIND_MET is False.** | 8 m/s crosswind at rail exit | 3.48 m/s limit (rudder to hold 8 m/s: 53.9 deg); the 26E's 3.48 m/s | `sd` R-SD-XWIND, `ops` |
| 8 | **Nose vent unaccounted.** | vent of at least 9 cm² to hold the closure panel under 212 Pa (the 3-string forward module, 36 cells, vents 346 L of gas into a compartment of at most 21 L, 17x its volume; the area is set by the flow rate, so the third string lengthens the venting and leaves the area unchanged) | `ops` sizes 8.77 cm² and prices 0 kg for it. `lam` proposes a latched relief flap of 12 cm² (R-LAM-LE-9), not a cut-out: the area passes on paper (audit X-25) but the site is open (audit X-25b: the belly's Cp 0.60 exceeds the 0.40 a flap site may see, so the belly has no opening window; the structural lead must choose a site from a measured Cp). The flap is not booked in mass (about 8 g, ESTIMATED) and not drawn; the closure panel stays sealed and flush in `lam` and `loft` | `ops` R-ops-LE-10, `lam` R-LAM-LE-9, `loft`, audit X-25b |

**Numbering.** The failure numbers 1 to 8 belong to this report; they are not audit ids and this list is not the audit's count. `26ELE-CROSS-AUDIT.md` dispositions the 26 live X checks as 22 ADJUDICATED, 3 REQUIREMENT and 1 OPEN DESIGN FAILURE, and that one is X-25b (failure 8; X-25, the vent area, now passes on paper). Failure 4 is an audit row (X-20) ADJUDICATED as a contradiction between modules; the computed failure stays. Failure 6 is X-16 (layer 2's FUSE_LO, still FAIL and adjudicated) and is closed in the derivative by X-16b (PASS). Failure 3 is carried as an acceptance-basis item and is not an audit FAIL (X-19, X-19b and X-19c pass). Failures 1, 2, 5 and 7 are module verdicts with no audit row.

**Basis of the roll band (failure 3).** The floor is the roll-mode time constant of MIL-F-8785C para 3.3.1.2, Table VII p.23, read in the primary document (owner-supplied, 5 Nov 1980): Class I, Cat A 1.0 / 1.4 / 10 s, Cat B 1.4 / 3.0 / 10 s, Cat C 1.0 / 1.4 / 10 s for Levels 1 / 2 / 3. MIL-HDBK-1797 (19 Dec 1997) 4.5.1.1 Table XXIV p.522 [396] gives the same Level 1 limits. Cat C in MIL-F-8785C is takeoff, catapult takeoff, power approach, wave-off and landing; reading the rail launch and the recovery as Cat C is the package's analogy, and Class I is taken by analogy for a 61 kg UAV. The floor is the Level 1 Cat C 1.0 s, 1.00 rad/s; the Cat B cruise/loiter floor (1.4 s, 0.71 rad/s) is reported separately. Size: the handbook finds no strong evidence for letting the limit grow with airplane size or mission (p.523-524), which supports 1.0 s unscaled; it does not extend the limit to UAVs, and p.836 states 'Remotely piloted vehicles are not covered', so the UAV use stays an analogy. Upper bound, information only: the handbook reports roll ratcheting above 1/tau_R of 3 rad/s (p.533); the airframe (10.94 rad/s), the band top (6.07 rad/s) and the flown crossover (4.03 rad/s) are all above it, but ratcheting is a pilot-in-the-loop effect and the loop flies without a pilot, so it is not a gate. Secondary printings (NASA NTRS 19860021266 Table 5, FAA DOT 57625 Table 10, Cook) corroborate. Scope: STANAG 4671 starts at 150 kg; the binding code for this class is STANAG 4703 / AEP-83 (UL.47, UL.50.2, with UL.42 and UL.46), which is qualitative and sets no time-constant limit; Cotting (2010) and Kim (2016) say manned limits do not transfer directly to an autonomous UAV. Caveat: MIL-F-8785C puts reconnaissance in Cat A; the ISR orbit is taken as Cat B because the sensor loop flies it. Cat A equals Cat C at Level 1 (1.0 s), so the floor does not move either way.

**Limits of the roll basis (failure 3).** (1) The Level 1 floor of 1.00 rad/s is vacuous: the open-loop airframe time constant of about 0.09 s already beats 1.0 s, so the real gate is the 6.07 rad/s ceiling. (2) 6.07 rad/s is on the post-GVT band; on the pre-GVT band the same search gives 3.27 rad/s, below the flown 4.03 rad/s, so the flown law rests on the GVT (R-FCS-2, R-fcs-LE-2) and is not cleared before it. (3) The loop magnitude is flat at 0.955 to 1.016 over 3 to 5 rad/s and a gain loss of about 1.5% removes the crossing, so crossover is a fragile number; the quantity to bound is loop gain against the structural-ceiling gain (K_p x1.137: 0.5917 against the law's 0.5205). (4) MIL-F-8785C governs manned aircraft and MIL-HDBK-1797 p.836 excludes remotely piloted vehicles, so its use for this UAV is an analogy; the Level 1 values themselves are confirmed in the primary Table VII p.23. (5) The 6.30 rad/s of `fcs` at its ceiling agreeing with the 6.07 rad/s of `sys` is a consistency check at the same notch and phase edge, not an independent validation.

Other open items that gate a first flight article, each owned by a module:

* **Station time and mass match.** Station time 3.346 h booked on the racetrack hold (3.376 h level) against the 3.42 h floor (-266 s; -157 s level),
  station-time gate -0.538 kg: R-mass-LE-5 and R-mass-LE-9 NOT MET. R-mass-LE-4 NOT MET, owner-accepted:
  +1.116 kg over the 26E's 61.573 kg, so the 26E's qualified load cases are re-qualified at
  62.688 kg. The first growth gate is the station-time floor, -0.538 kg, then the launcher ceiling,
  +0.123 kg (`mass`). With the mesh node the floor cannot be held under the ceiling (4 strings:
  3.456 h, ceiling -0.845 kg); the owner confirmed the 3-string fallback on 2026-10-07 (section 8,
  item i).
* **Pylon base.** The 12/8-ply base clears the wing-separation line on the plate FE with the 1.10 margin (floor 19.61 Hz against 16.68 Hz); the FE is a lower bound but omits wing-box flexibility under the pad and part of the transverse shear (SHEAR_KD 0.95 ASSUMED); the skin credit (+14.4%, 22.42 Hz) is quantified and kept as a reserve (owner decision); the floor needs the pad co-laid in one cure (R-STAB-LE-7, awaiting the manufacturer's acceptance); nothing measured, GVT R-STAB-LE-1, stiffness R-STAB-LE-2 (`stab`). Flutter at the adopted mass: negligible (section 3.18).
* **Propeller 1P inside the base-mode guard.** 1P at 1,655 to 1,758 rpm (cold cruise 1,702 rpm, cold 1.2 Vs 1,655 rpm) sits inside the 20% guard of the 19.6 to 24.4 Hz mode band; no order enters the band; R-STAB-LE-6 DEFERRED by owner to prototype tuning (2026-10-06), clearances kept as information.
* **Pitch inner loop structural peak** -7.11 dB against -8 dB as flown; x0.902 re-tune (`fcs`).
* **Power-on trim step** 2.51 deg predicted against 2 deg (`dyn` R-DYN-LE-4).
* **Forward tray load path.** The 4.27 kg tray (the 4-string load case in `sd`) hangs 250 mm
  ahead of the retention disc, not 139 mm; the doubler closes it (`lam`). The tray hung at the
  composed 3 strings is 3.659 kg (`mass`): 0.61 kg lighter than `sd`'s case, but at the 250 mm arm
  its moment is 0.916 kg m against 0.594 kg m for `sd`'s 4.271 kg at 139 mm (54% higher; product
  of the `mass` tray mass and the audit's X-14 arms), so the case is conservative in mass only and
  must be re-run, not assumed (the `mass` page's 'conservative by 0.61 kg' holds for mass alone).
* **Motor winding at the hot-field climb** 158.8 C (`install`) against 150 C, derated; `prop`
  has 156.6 C on its own network (audit X-21).
* **Gimbal stow** takes 1.30 s against a 0.5 s deployment sequence in `rec`; it fits only if
  started at detection (audit X-22).
* **Fleet.** `ops`, on the composed station time (3.33 h per sortie after the homeward
  cruise), needs 6 airframes, 9 pack sets, 6 field chargers, 68 L of fuel and 27 crew per 24 h
  (option A2, two technicians, 20 min turn); layer 1 and `mass` say 5 airframes (audit X-11).
* **Launch margin and shoe.** At 62.69 kg the corner peaks at 5.988 g, 0.012 g under 6.0 g, used
  up by a 0.02 m/s tailwind (R-ops-LE-2); the shoe sees 5,521 N ultimate against layer 2's 5,303 N,
  not covered (`ops`).
* **Mesh node heat.** `msh` R-MSH-8 and R-MSH-9 are OPEN (bench). Hot flight: case 78 C at the
  bracket-coupled coefficient (+7 K to the 85 C limit of the March 2026 sheet), 124 C in still air.
  Hot ground soak: 82 C with transmit inhibited (+3 K), 98 C at the mean draw (-13 K), so on the ground
  the node runs only with transmit inhibited and the ground-support fan on the bay inlet. Cold
  switch-on at the bay's minimum air (-46.5 C) is 6.5 K below the -40 C limit: booked as a ground
  pre-warm (R-MSH-10, tray air at or above -35 C on a ground probe). The node variant is ruled
  (standard SC4400E, 258 g, -40 to +85 C, R-MSH-11 MET); the 2021 sheet's 1134 g and +65 C is
  superseded. The purchase order names the SKU and Silvus confirms.
* **Icing.** The iced sortie is 2.70 h if entered.
* **Nothing measured.** No cell, coupon, part on a scale, shaker, drop or flight.

---

## 5. Requirements issued

Layer 1 (`pd`) names R-LE-CG (balance closure: 4 forward strings in layer 1, 3 composed),
R-LE-PANEL (closure flush, `loft`) and R-LE-PAGES (the page changes listed in `pd`
section 10). Layers 2 and 3 issue the tables below, copied from each module's page
(`out/pages_fischer26ele_<tag>.md`). A requirement is an acceptance, not a result; status
columns appear where the module computes one.

### 5.1 `sd` (layer 2): R-SD-LE-n (12 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-SD-LE-1** | The frozen wing holds at the EW fit: least strength margin +0.728 (web_buckle) on the governing fit 'masts removed (workshop swap' at 2229 Nm; tip at 166.2 mm against the 166.8 mm target; no laminate change. `lam` re-reads its 26E wing unchanged. |
| **R-SD-LE-2** | `lam` qualifies the mast-gimbal hardpoint to: 40 N down (flight ult), 79 N fwd + 9.5 Nm (crash), 6.2 N drag at V_D, 0.34 Nm slew torque (ult). |
| **R-SD-LE-3** | The pylon-to-wing joint is a designed FUSE: releases upward between 40 and 80 N (1.0-2.0 x flight ult), so a mast-pod ground strike at 4.1 deg roll does not damage the wing pad. Drop-tested. |
| **R-SD-LE-4** | DOM: (a) a bonded doubler under the 4 x M4 base, face pull-through >= 27 N per bolt; (b) `rec` proves the canopy bridle clears the DOM 0.30 m behind the hatch at deployment. |
| **R-SD-LE-5** | Forward tray (4.27 kg: module + core) hangs from the gimbal bulkhead at x 0.371 m, 139 mm cantilever: 565 N fwd + 46 Nm, 283 N down + 39 Nm, 94 N side (ult); bears on neither shell nor panel. `install`/`lam`; sled or analysis. |
| **R-SD-LE-6** | Launch fatigue, new path: 246 N aft per launch on the tray (5.87 g corner peak); the main pack's 886 N (26E R-SD-SHOE-1) stands. `ops` states the launch count; `install` the spectrum. |
| **R-SD-LE-7** | Closure panel: proof to 318 Pa both ways (17 N, 8 fasteners), framed to the bulkhead, carrying the nose crush block's landing reaction `rec` computes; flush to the OML. |
| **R-SD-LE-8** | `prop`/`mass` carry CD_TRIM_CRUISE 0.00249 (+47 W, -9.9 min); a -1.72 deg tail shim (i_t -7.22) is the priced option (0.00236); `fcs` carries -3.13 deg steady elevator. |
| **R-SD-LE-9** | `dyn`/`fcs`: gimbal disturbances - 0.454 Nm yaw (pair slewing), 2.75 Nm yaw (one pod broadside at V_C) = 0.87 deg rudder; gyro 19.5 mNm. |
| **R-SD-LE-10** | `rec`: airbag stroke >= 327 mm at 0.65 efficiency onto 6 g (pack), contact plane = belly (held 327 mm up, 26E 471); canopy S_o 60.71 m^2; reefing as R-SD-REEF. |
| **R-SD-LE-11** | Gimbal stow interlock before deployment: az aft, el 0 (a mast at el -45 reaches z -202 mm, below the belly at -133); `fcs`/`ops`. |
| **R-SD-LE-12** | `flutter`: V_flutter >= 28.83 m/s EAS (1.2 V_D), mast pods as 0.60 kg at 1.50 m; R-SD-GVT-1 stands. |

### 5.2 `pay`: R-pay-LE-n (10 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-pay-LE-1** | Delivered SDR tray (core + enclosure + sink) <= 1.265 kg, weighed; CG within 10 mm of x 0.200 m. Each mast-gimbal LRU <= 0.593 kg and the DOM <= 0.332 kg, weighed; otherwise `mass` re-runs R-LE-CG. |
| **R-pay-LE-2** | Measured electrical input at the 12S bus per mode within 10 % of POWER_BY_MODE: 74.2 / 124.5 / 230.2 W (silent / design / surge); the F.7A 35 % read as bus-to-RF - if PA-only, the surge is +10.0 W and `pd.hotel_w` is re-issued. |
| **R-pay-LE-3** | Tray heat at EMCON-2 <= 17.8 W steady, surge 24.2 W for 60 s (0.40 Wh); each pod 31.4 W / 56.7 W; DOM 4.6 / 16.4 W. `install` holds the PA case <= 110 C at +50 C ground. |
| **R-pay-LE-4** | Converter soft-start holds inrush <= 9.3 A at the feed (t_ss >= 2 ms on 188 uF); feed fuse 7 A, pylon fuses 5 A; ripple injected <= 0.43 V pk-pk at the PDU. |
| **R-pay-LE-5** | Isolation mast port -> GNSS port >= 70 dB at the fundamental and -> C2 port >= 60 dB; the path gives 42.0 / 37.1 dB at 1.90 / 1.88 m, the airframe's filters add 40 / 30 dB: margin +12.0 / +7.1 dB. Tested with a 40 dBm source at the mast port (`mfg` ATP PAY-). |
| **R-pay-LE-6** | The payload's in-band level at 1575.42 MHz at its own port <= -68 dBm (integrator's measurement replaces the ASSUMED -110 dBm desense class). |
| **R-pay-LE-7** | Interlock function test: every line in INTERLOCKS opens the PA contactor within 100 ms; EMCON-0 and the key remove supply with the software held in TX; stow lines inhibit release outside +/-2 deg. Total interlock draw 0.95 W inside the 5 W idle. |
| **R-pay-LE-8** | Mast-gimbal LRU CG inside GIMBAL_CG_BOX: <= 121 mm below the pad (layout 120), <= 243 mm fore/aft and sideways of the pad centre, at <= 0.593 kg; outside it `lam` re-qualifies the pad. |
| **R-pay-LE-9** | Coax runs: 7 x LMR-200 class, 4.95 mm, 1.18 dB per pod run and 1.10 dB to the DOM at 915 MHz (cable property), bend radius >= 25 mm; harness delta 1.574 kg weighed within 5 %. |
| **R-pay-LE-10** | `mass` re-runs R-LE-CG with these rows: +1.550 kg on the statement is +1.81 forward strings; at the 26E's 61.57 kg mass match 2 of 4 strings remain (4,700 Wh, -21 min first order). The digital-pod loom (-0.634 kg) and a 1 mm enclosure (-0.214 kg) are the two levers. |

### 5.3 `prop`: R-PROP-LE-n (5 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-PROP-LE-1** | The 26E's 32x28.8 in 3-bl stays the common part: the best other pitch of the family (32x32.0 in 3-bl) buys -0.3 min against a 6 min threshold; no option is opened. Acceptance: the flight-test cruise (R-PROP-LE-3) within the band. |
| **R-PROP-LE-2** | Climb-energy acceptance: the measured pack energy from release to 1,500 m at 61.4 kg within 5% of 542 Wh (layer 1 flies 542); rate of climb at the top >= 1.66 m/s (90% of 1.85). |
| **R-PROP-LE-3** | Flight-test cruise at 17.9 m/s TAS, 1,500 m density, EMCON-2 NORMAL: pack power within 1033-1101 W (nominal 1055; trimmed 1106); bus current 21.1-22.7 A at 1,870 +/- 94 rpm. Outside it the on-station time (3.93 h) is re-published. |
| **R-PROP-LE-4** | Catapult release at the corner (1,500 m, ISA+35): thrust at 17.5 m/s >= 93 N on the stand (BEMT 103 N less the parent's 10% band), i.e. gradient >= 0.089 against the 0.08 gate; the 22P pack's sag at WOT 0.81 V measured within 20%. |
| **R-PROP-LE-5** | Winding at the hot-and-high climb: `install` (26E-LE) re-runs its network at 82.3 A / 2,673 rpm, +40 C ambient (this call: 157 C, EXCEEDED against 150; the 26E's hot-field climb 159 C carries install's derate, which applies here unchanged); the rail dwell at 82.3 A static is its. |

### 5.4 `install`: R-install-LE-n (10 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-install-LE-1** | Recovery sequence: motor braked and blades folded (< 100 rpm) within 2.0 s of the recovery command (R-INSTALL-1 stands); with no proud ball the unfolded tip sits 254 mm below the belly at full airbag stroke and clears by 73 mm at bag contact; `rec` proves the fold before the pilot chute at the 26E-LE's deployment height. |
| **R-install-LE-2** | Hot-field climb current limit (the 26E's R-INSTALL-5/-6 law): torque current <= 79.2 A (rating 82.3) at the 500 m field at ISA+35, winding <= 150 C, junction <= 110 C; costs 0.65 min of the 3.68 h hot-day station; `sys`/`fcs` carry the law, winding thermistor telemetry. |
| **R-install-LE-3** | lam.PACK_LOADS on the 26E-LE carries the landing down case 1359 N ult (6 g x 1.5) on the main module: keel cap MS +2.722, floor face MS +1.824 as checked here; crash retention proof 2038 N (R-INSTALL-10 stands). |
| **R-install-LE-4** | Forward tray: 2 x 20 x 40 x 1.0 mm 6061-T6 hangers from the keel bulkhead at x 0.371 m; static sled or analysis at 565 N fwd + 46 Nm, 377 N down + 52 Nm, 94 N side, no cell displacement; `lam` lays the 2-ply doubler and proves face pull-through >= 982 N per bolt and the 2+2 / 5 mm floor. |
| **R-install-LE-5** | Launch fatigue, new path (R-SD-LE-6): hanger-and-doubler coupon, 1,500 cycles at 246 N aft (corner-peak 5.87 g) on 4.27 kg, then ultimate 565 N; no crack, bolt preload within 10%. |
| **R-install-LE-6** | `loft` packs the forward module as 2 layer(s) of 6 x 4 cells (162 x 116 x 153 mm with walls) ahead of the bulkhead at x 0.371 m, centroid at x 0.24 m, z -0.14 m within 13 mm, or re-issues layer 1's station. |
| **R-install-LE-7** | SDR tray thermal soak at +50 C static, EMCON-0 heat 12.0 W, no duct flow: case <= 85 C (paper 107 C); then the hot-field climb at EMCON-2 (38.7 W, duct 9.0 m/s): case <= 85 C (paper 84 C); EMCON-3 pulse 31 W (PA heat in the pods) for 60 s from steady EMCON-2 at the hot station stays under the limit (paper > 600 s; with the PA heat in the tray 0 s - not accepted); the 9 x 28 mm sink's loss within 10% of the stated heat. |
| **R-install-LE-8** | TX inhibit on the ground is also a THERMAL interlock: EMCON-2 heat static at +50 C puts the case at 232 C; `pay`'s weight-on-shoe line shall hold the PA supply off until duct flow is confirmed (airspeed >= 1.2 V_s at release). |
| **R-install-LE-9** | Nose bus and tie: AWG 22 12S feed, AWG 14 28 V pylon feeds (3.69 m), AWG 20 DOM feed, AWG 18 tie; drop <= 1.0% at the pulse current, measured at the pylon connector under the EMCON-3 load; string fuse 20 A opens before the tie reaches 40 K. |
| **R-install-LE-10** | Forward module acceptance: mass 3.545 kg +/- 3%, branch resistance 71.6 mOhm +/- 10% at 20 C, share at 78 A within 2% of 15.0%, cell surface <= 60 C after a +50 C soak and the 9 min climb (paper 48.4 C). |

### 5.5 `dyn`: R-DYN-LE-n (7 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-DYN-LE-1** | Swing test on the built 26E-LE in the full EW set: I_yy and I_zz within 10%, I_xx within 15% of 59.47 / 115.24 / 57.43 kg m^2 (I_xz +4.04); else sections 2-3 re-run on the measured set. The 26E's swing test (R-DYN-1) does not transfer: the nose mass is different. |
| **R-DYN-LE-2** | `fcs` carries SLEW_DISTURBANCE: a 0.454 Nm yaw pulse (250 ms sin^2 ramps, 3 rad/s) gives 0.61 arcmin heading open loop at cruise, 0.61 at rail exit; acceptance: closed-loop heading excursion <= 1.2 arcmin and rudder <= 1.68 deg per slew at every point, measured by a slew-reaction test on the airframe (rate table). |
| **R-DYN-LE-3** | `fcs` yaw damper and attitude hold at the station: open-loop dutch roll zeta 0.258 (lowest 0.257 over fits/points), spiral T_double 5.7 s; acceptance: closed-loop dutch roll zeta >= 0.08, no bank divergence in 60 s hands-off, and RMS attitude in moderate turbulence (q_rms 3.23, p_rms 2.60, r_rms 3.41 deg/s open loop) below the open-loop 5.37 / 5.14 deg by >= 10 dB. |
| **R-DYN-LE-4** | Power-on/off trim test at rail-exit speed, EW fit: trim change < 2 deg of elevator (predicted 2.51 deg: thrust line 0.29 worst fit + slipstream upper bound 2.22, eta_t on 1.41) - the prediction is OUTSIDE the budget, as the 26E's was (2.95 deg); the slipstream term is a no-mixing upper bound and the test decides; `fcs` carries the step either way. |
| **R-DYN-LE-5** | The 26E's servos are common parts: each holds >= 1.5 x its 26E-LE design hinge moment (aileron 4.12, elevator 5.74, rudder 3.44 Nm; least margin +0.05) and reaches 60 deg in <= 1.5 x its class time at -40 C after a 2 h soak (R-DYN-SERVO-T); actuation 0.850 kg, 3.5 W avg / 150 W peak to `sys`. |
| **R-DYN-LE-6** | Aileron hinge moment measured on the built wing at the 26E-LE's V_D 24.02 m/s EAS: 60%-100% of 4.12 Nm (the 26E's R-DYN-HM-1 at the new V_D). |
| **R-DYN-LE-7** | C_n_beta 0.0707 and C_l_beta -0.0488 identified in flight at 1.2 Vs and V_C at the EW fit to 25% (the 26E's R-DYN-2 on the derivative; the fins, pod and wing are common, the CG is not). |

### 5.6 `flutter`: R-FLUT-LE-n (9 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-FLUT-LE-1** | V_flutter >= 28.83 m/s EAS (1.2 x the 26E-LE's V_D 24.02) on the as-measured GVT modes. On the numbers here: wing 210.6 (+631%), wing masts-off 212.0 (+636%), tail on booms 58.3 (+102%); binding tail -> MET; OPEN until R-FLUT-LE-3 is measured. |
| **R-FLUT-LE-2** | The masts-removed fit is a flight configuration: its wing modes (7.03 Hz bending, 58.06 Hz torsion) are GVT'd beside the full set's, and its flutter speed 212.0 m/s EAS is re-run on the measured modes before it flies without pods. |
| **R-FLUT-LE-3** | Boom tube shear modulus >= 3.85 GPa (the 26E needed 3.86), by the parent's torsion test (103.5 Nm on a 1 m sample); a GVT tail pitch frequency below 7.05 Hz grounds the aircraft. |
| **R-FLUT-LE-4** | Divergence and reversal at the new V_D: V_div 294 m/s EAS = 12.2 V_D (MET); roll effectiveness 0.996 at V_D, 0.998 at V_C - `dyn`/`fcs` carry the 0.4% loss at V_D. |
| **R-FLUT-LE-5** | First-article static proof on the GOVERNING EW case: 'masts removed (workshop swap', 60.06 kg at 4.59 g limit with the pods OFF (1486 Nm root); tip deflection inside 79-133 mm (prediction 103), permanent set < 1 mm, no acoustic emission above the noise (`mfg` ATP). |
| **R-FLUT-LE-6** | `fcs` notch 1 centred 6.99 Hz, width 2.57 Hz - the UNION of the full-set band 6.41-7.51 and the masts-off band 6.47-7.58 plus GVT tolerance (26E: 6.96 / 2.48); notch 2 centred 5.39 Hz, width 1.08 (tail heave, unchanged); rate-loop crossover below 1.8 Hz. Re-centred on the GVT result. |
| **R-FLUT-LE-7** | GVT acceptance bands (R-SD-GVT-1 stands, extended): 8 modes in the table above, +/-10% or the skin band where it is wider; surfaces balanced as the parent's R-FLUT-AIL-BAL (1.080 kg), servos powered. |
| **R-FLUT-LE-8** | Forward tray hangers (R-SD-LE-5/6): 4 x M5 class, bearing 3.1 MPa per launch and 3.1 MPa per landing in a 4 mm lug; life 5.8e+04 sorties on the ASSUMED S-N -> inspect for bearing elongation every 100 launches until 500 are logged (the parent's R-FLUT-FAT-2 rule, extended to the tray); `lam`'s R = 0.1 coupons re-run this life. |
| **R-FLUT-LE-9** | Fatigue life >= 1,000 sorties (222 days of continuous screen at 4.51 sorties/airframe/day): shortest tray_hanger_lam 5.8e+04 -> MET; the shoe path 3535 N per launch is -0.51% on the 26E's (R-SD-SHOE-1 stands). |

### 5.7 `lam`: R-LAM-LE-n (9 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-LAM-LE-1** | No frozen laminate is re-laid: the least reserve factor on the 26E-LE is 1.001 ('wing web front, strength+buckling, least over zones', 26E 1.003) at the governing fit 'masts removed (workshop swap),' (2229 Nm). First-article weights stand at lam26e's R-LAM-14 band: wing 15.25 kg, pod 5.05 kg, tail 5.53 kg. |
| **R-LAM-LE-2** | Pylon fuse (closes R-SD-LE-3): the adapter's 0.42 mm 6061-T6 pin releases at 57.4 N nominal; at -40 C, RTD and +50 C each 3-sigma band lies inside 40.1-80.2 N (3 sigma = +/-15.7%); n = 18 each; drop test at 4.1 deg roll releases in that band with the pad undamaged. Upward flight ultimate 20.2 N must not release (margin +1.40). A necked tension bolt is rejected: it discriminates 0.95. |
| **R-LAM-LE-3** | Closure panel (closes R-SD-LE-7 and R-LE-PANEL): 1+1 plies QI on 3 mm PMI, 0.113 kg; flush to the OML within 1.65 mm (step + waviness; admissible roughness at cruise), elastic deflection at the Cp band <= 0.83 mm; proof +/-318 Pa; slap 283 N on a 66 mm patch without core shear failure; bond flange >= 6.88 mm at 8.15 MPa. |
| **R-LAM-LE-4** | Tray carrier (closes R-SD-LE-5, R-SD-LE-6): the tray hangs from loft's pack-fwd retention frame at x 0.482 m (250 mm arm), 4 x M5 on 100 x 80 mm; 16-ply hangers, 4-ply doubler pads; element test: no yield below 1.5 x 590 N tension and 94 N shear per bolt at the soak; launch fatigue 246 N aft per launch on 0.60 x the soak bearing allowable (RF 36.5). |
| **R-LAM-LE-5** | Bulkhead and shell joint with the tray hung (closes R-SD-LE-5): bare disc face RF 0.98, core RF 0.54 (does not close); keel-bulkhead doubler 0 plies QI per face + 12 mm PMI -> face RF 2.35, core RF 1.29; the bulkhead-to-shell flange shall be >= 15.0 mm (laid width stands) at 4.83 kN/m. |
| **R-LAM-LE-6** | DOM doubler (closes R-SD-LE-4a): 4-ply QI pad, 64 mm diameter, under each of 4 x M4 bolts on the pod's real 0.49 mm face; pull-through no failure below 1.5 x 18 N per bolt (RF 29.5); the bond ramp 19.8 mm vs 8.84 mm required. |
| **R-LAM-LE-7** | Soak: every new laminate and bond is laid in lam26e's resin (R-LAM-5 stands: dry Tg >= 120 C, MOL 76.7 C); at 72.4 C the margin is +4.3 K; the family's post-cured resin is -26.7 K. `install` holds the tray laminate to <= 76.7 C. |
| **R-LAM-LE-8** | Coupon delta: 5 element tests, 84 specimens added to lam26e's 19 types / 426: total 24 / 510. |
| **R-LAM-LE-9** | Nose relief flap (closes R-ops-LE-10, audit X-25), PROPOSED: a latched flap of 12 cm^2, sealed in flight, NOT cut into the closure panel. Nominal opening pressure at most 177 Pa (so that +20% scatter stays at the panel's 212 Pa limit) and at least the flight suction at its site divided by 0.80. The site must see no more than 0.40 outward suction Cp at V_D; layer 2's belly band is 0.60, so the belly is NOT feasible. Acceptance: a measured Cp at the chosen site, then a blow-down test at the nominal opening pressure. Mass about 8 g, ESTIMATED, not booked. |

### 5.8 `loft`: R-loft-LE-n (6 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-loft-LE-1** | Closure panel flush and sealed (R-LE-PANEL): the belly is flat across the aperture (relief 0.00 mm), so the panel is a flat sandwich plate in the belly plane; its outer face meets the adjacent OML with a step <= k_adm = 92 um (Schlichting 100 nu/U at 1500 m MSL, 17.9 m/s) and a sealed gap, checked at 8 equally spaced stations round the circle on the first article; excrescence CD0 added 0.00000. Over k_adm the panel carries an excrescence this file does not price. |
| **R-loft-LE-2** | Bond land: the pod structure leaves 10.0 mm of land at 85 deg round the aperture against the 15 mm layer 2 assumes (19% of the circle is short); the panel's flange is drawn to the land available (>= 10 mm everywhere) with an inner doubler where more is wanted; acceptance: bond shear <= 10 MPa design on 117.0 cm2 (margin +6892). |
| **R-loft-LE-3** | Volume (R-LE-VOL): the forward module (4 strings, 48 cells) is one box 152 x 169 x 106 mm at x 0.336 m and the SDR tray 120 x 180 x 60 mm at x 0.195 m, both ahead of a keel bulkhead at x 0.416 m (the 26E's 0.371 m + 45 mm) with the main pack at x 0.590 m; acceptance: every face >= 5 mm from the inner skin and from its neighbour on the first article; bulkhead and pack stations within +/-5 mm; without the shift the well holds 2 strings with the tray. |
| **R-loft-LE-4** | Balance as packed (R-LE-CG): full-set CG 27.92% MAC, envelope 26.48%-29.00%, aft margin 13.65% (target 7%, gate 5%), forward 16.17% (limit 30%); acceptance: the first article's weighed most-aft CG <= 35.65% MAC (predicted 29.00%; the 6.65% MAC between them is the allowance for as-built mass and station scatter), no lead. |
| **R-loft-LE-5** | Ground line: the pod's lowest point is the belly at z -116.6 mm; the mast-gimbal pod touches at 3.49 deg of roll (3.86 on the chine), the wing tip at 5.85; acceptance: the pylon fuse (R-SD-LE-3) releases before the tip touches and the masts stow before touchdown; the propeller is parked horizontal on recovery or the bag stands >= 546 mm at contact (a prop stopped vertical is -217 mm at 327 mm). |
| **R-loft-LE-6** | OML (D5): the pod sections, wing, tail and booms are the 26E's: 64 frame sections and 19 meshes in out/; acceptance: first-article scan within 0 mm of the 26E's mould (the same 268.6 x 233.3 mm max section), the panel the only new surface on the belly. |

### 5.9 `sys`: R-sys-LE-n (12 requirements)

| Id | Owner | Status | Requirement and acceptance |
|---|---|---|---|
| **R-sys-LE-1** | sys/pay | open | station hotel at the pack on the bench, payload on its stated loads: EMCON-0 <= 99 W, EMCON-2 <= 166 W, EMCON-3 <= 284 W (+5%); layer 1 takes 158.1 W for 124.5 W (pd.mission(hotel=...), -7.7 min) |
| **R-sys-LE-2** | pay/install | open | nose bus: raw 35.6-50.4 V at the tray, 24 V within 3% at the pylon at burst; fuses 10 A tray, 5 A pylon, 2 A dorsal; soft start so a mode step (6.5 A) stays inside pay's inrush limit |
| **R-sys-LE-3** | sys/mass | analysis-only | harness: added runs 1.994 kg (layer 1 0.45), removed 0.444 kg, net +1.550 kg; the built loom within 5% of 3.641 kg |
| **R-sys-LE-4** | install/sys | open | forward module on its own sense: join at <= 0.57 V (4.8% SOC) open-circuit difference, join cable <= 16 mOhm, active balancing >= 1.5 A, IR-compensated cut at 3.0 V, SOC error <= 3% at recovery |
| **R-sys-LE-5** | sys/ops | open | charge: 1.90 h at the cell limit (70 A), 4.5 h on 1.5 kW; pd.T_RECHARGE_H 1.0 h is a swap; 7 packs and 3 chargers for 5 airframes; no charge below +5 C |
| **R-sys-LE-6** | sys/ops | open | C2 link: >= 10 dB at 50 km over 360 deg of azimuth and +/-20 deg of bank with the payload in EMCON-3 (Friis +17.3 dB; the ledger's 5.97 dB the floor); belly element in the closure panel |
| **R-sys-LE-7** | sys/pay | open | coexistence: GNSS port rejection >= 51 dB and C2 port >= 43 dB out of band; emitter out-of-band level <= -92 dBm at the GNSS port and -88 dBm at the C2 port; a payload carrier near 915 MHz is excluded by the frequency plan |
| **R-sys-LE-8** | pay/sys | open | EMCON-0 is a hardware line: asserted, the 24 V cluster rail is open at the tray, leakage <= 1.0 mA at each pylon connector; the shoe holds TX inhibit until separation |
| **R-sys-LE-9** | fcs/ops | open | loss of C2 (the only link, 1e-03/FH): autonomous return to the recovery point inside the 15 km glide radius, failure probability <= 1e-02, demonstrated in HIL and one live flight |
| **R-sys-LE-10** | fcs/flutter | open | roll loop crossover in 1.00-6.07 rad/s (0.16-0.97 Hz): the floor is MIL-F-8785C para 3.3.1.2 Level 1 Class I Cat C for rail launch and recovery (roll-mode lag <= 1.0 s; Cat B cruise/loiter <= 1.4 s, floor 0.71 rad/s), applied by analogy: the binding code below 150 kg is STANAG 4703 / AEP-83 UL.47 and UL.50.2, qualitative, with no time-constant limit; the ceiling the 5.39 Hz mode and the notch phase budget; |L| <= -8 dB at every GVT-measured mode, PM >= 45 deg, GM >= 6 dB. The parent's roll-rate crossover rule asks 21.9 rad/s and is not met by 3.6x on any loop this wing allows (informational) |
| **R-sys-LE-11** | ops/rec | does not comply | catastrophic rate 2.4e-03/FH vs 1e-06; recovery <= 1e-02/deployment (230 failure-free drops at 90%); a SORA ground-risk case replaces the 1309 number |
| **R-sys-LE-12** | install/sys | open | thermal barrier: a single-cell runaway in the forward module shall not propagate to the SDR tray (57 mm) or the main module (328 mm) in a nail test; vent sized for 48 cells; the tray's C2 chain stays up through the nail test |

### 5.10 `env`: R-ENV-LE-n (9 requirements)

| ID | Requirement |
|---|---|
| **R-ENV-LE-1** | GROUND POWER. Launch from the -40 C soak (pd.DT_COLD_GROUND, unchanged from the 26E: the soak is defined at the field, not the station) requires an umbilical: 382 W main film + 86 W forward film for 30 min (234 Wh), plus 4.9 W holding the SDR tray bay at -35 C and 4.0 W holding the pods and DOM at -32 C, all before power-on: 476 W on the umbilical. The baseline cell shall not be discharged below +5 C on either module. |
| **R-ENV-LE-2** | COLD CHAMBER, TWO LUMPS. Aircraft soaked 12 h at -40 C: both modules to +5 C (coldest NTC each) within 36 min at <= 420 W (main) and <= 94 W (forward); then a fan giving h >= 43 W/m^2 K on the pod at -40 C, the films hold +5 +/- 2 C at <= 26 W (main) and <= 3 W (forward) mean (model + 25%). Capacity at 0.2 C at +5 C >= 90% of +25 C, both modules. |
| **R-ENV-LE-3** | CLUSTER COLD. After 30 min at -46 C in a 17 m/s stream each mast-gimbal pod holds >= -32 C (class floor) with the heater <= 5 W (model worst mode 81.3 W for the cluster) and the DOM >= -32 C with <= 2 W; bearing torque of the adopted grease at the pod temperature <= 3.3 x the +20 C value. |
| **R-ENV-LE-4** | SDR TRAY COLD AND HOT. The core's ram-air duct is DAMPERED SHUT below -30 C ambient (its 12 W warms the bay); a tray film of <= 0 W (model + 25%) holds the bay at -35 C at the coldest corner. The core is NOT powered on the ground in the sun: bay air 81 C with the core on against the 85 C case limit, 60 C off; power-on at launch (weight-on-shoe release), shade before it. |
| **R-ENV-LE-5** | TRAY SINK AMBIENT (to `install`/`pay`): bay air 60 C static at +50 C (core off), 98 C in flight at ISA+35 with the PAs bounded into the tray, 208 C at EMCON-3 mean heat; the sink shall keep the case under 85 C: EMCON-2 flight (39 W): NO case-to-bay-air path can hold it (bay air already over the limit by 13 K): the case must be sunk outside the bay air; EMCON-3 mean (117 W): NO case-to-bay-air path can hold it (bay air already over the limit by 123 K): the case must be sunk outside the bay air. measured in a 50 C chamber. |
| **R-ENV-LE-6** | HOT SORTIE. BMS launch gate <= +45 C on either module's NTC; the aircraft shaded before launch; both modules end a hot sortie <= 93 C (model 88 C + 5) against the cell's 60 C, measured on the first hot-day flight. |
| **R-ENV-LE-7** | R-ENV-7 RESTATED AT 1,500 m MSL. No flight in visible moisture at 0 to -20 C static; at this station that is ISA-5.2 to ISA-25.2 K (the 26E's: ISA+9.0 to -11.0); an inadvertent entry is left within 19 min (1% chord), the autopilot holds 1.3 x the iced stall speed (19.7 m/s TAS at full penalty), and the sortie is planned on 2.70 h. ICING TUNNEL: wing section at LWC 0.5 g/m^3, MVD 20 um, -10 C, 17 m/s, 20 min: accretion <= 138 g/m of span, C_Lmax loss <= 30%. |
| **R-ENV-LE-8** | PYLON ICE LOAD (to `sd`, `lam`): 80 g of ice per pylon after 20 min (9 g on the pod, 71 g on the three masts) raises the flight ultimate from 40.1 to 45.4 N (+5.3 N): the fuse pin shall not release below 45.4 N (sd's band floor 40.1 N is below it); the iced slew torque is 0.267 Nm (+0.0405) against 0.227. |
| **R-ENV-LE-9** | PITOT heat 13 W dry-probe capability at 17.4 m/s TAS, proven in the icing tunnel with the section of R-ENV-LE-7; heat on whenever static air is below +5 C. |

### 5.11 `rec`: R-rec-LE-n (12 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-rec-LE-1** | Drop test of the cross canopy's reefed drag-area law at the 26E-LE's mass: 61.3 kg released at 24.0 m/s EAS, 3 reefed stages; ACCEPTANCE stage-1 riser peak <= 2.73 kN and each reefed stage's drag area within +/-15% of 2.5, 9.9, 39.2 m^2. Closes R-SD-REEF on test. |
| **R-rec-LE-2** | `mass` carries the recovery row at 6.915 kg (-0.117 kg on pd.MASS_ITEMS 'recovery system (canopy, bag, airbag)'), as three rows at layer 1's split stations (MASS_ROWS); MTOW 61.295 kg, +1.52 kg to the launcher ceiling. |
| **R-rec-LE-3** | Airbag drop test, no ball: 61.3 kg at 5.0 m/s on the 0.45 x 0.60 x 430 mm bag; ACCEPTANCE peak <= 6 g at the pack, belly >= 50 mm off the ground at the bottom of the stroke (50 mm predicted worst corner), flap reseals, no bottoming, at -40 and +50 C and at the 1,500 m field on a standard and an ISA+35 day. Closes R-SD-LE-10 (stroke >= 327 mm: 336 mm here). |
| **R-rec-LE-4** | STOW_RULE: gimbals to azimuth aft, elevation 0 deg, travel <= 1.30 s, started at upset detection (completes +0.20 s before pilot-chute launch) or 1.30 s before a planned deployment command; the deployment-stow line is `pay`'s interlock and drops the PA supply. Closes R-SD-LE-11; ground test: stow time from every pose <= 1.30 s. |
| **R-rec-LE-5** | Pylon fuse: the strike roll is 5.4 deg at the bottom of the stroke (3.5 deg bag empty); release rate <= 0.273 per landing inside the 5.0 m/s wind limit; the fuse HOLDS to 45.4 N upward (1.0 x the iced flight ultimate, env.P_PYLON_V_ULT_ICED; layer 2's floor sd.FUSE_LO 40.1 N is raised +5.3 N) and RELEASES by 80.2 N (sd.FUSE_HI): band 45.4..80.2 N, consistent (R-SD-LE-3, R-ENV-LE-8); stock 28 spare pylon pins per 100 landings. |
| **R-rec-LE-6** | Dome clearance (R-SD-LE-4b): the pilot chute launch point shall give w <= 8 m/s at V_D over the 80 mm dome + 50 mm: needs 20.6 m/s from layer 1's launch point, 8.2 m/s from the bay's centre, 5.9 m/s from the root trailing edge; the aft bridle leg shall leave the fitting above 27 deg or stand off 130 mm. Drop test R-rec-LE-1 films it. |
| **R-rec-LE-7** | Deployment floor: the autopilot commands deployment within 1.0 s of an unrecovered departure and never below 413 m AGL; from the 1,000 m station that is 587 m, 10.2 s of dive; nominal level deployment 290 m AGL at V_C. `fcs` arms on H_MIN_UPSET; `ops` draws its hazard areas from it. |
| **R-rec-LE-8** | The dorsal bay (A-31 CLOSED BY LAYOUT): 18.2 L hand-packed / 11.7 L pressure-packed vs 5.8 L drawn; `loft` gives the bay the full section for >= 303 mm behind the root TE and the canopy is pressure-packed to 500 kg/m^3. |
| **R-rec-LE-9** | Pack retention vertical case = the landing: 5.18 g x 1.5 on 18.82 kg = 1.43 kN, forward tray 326 N (both inside sd.P_MAIN_PACK_LAND_ULT / sd.P_FWD_TRAY_LAND_ULT at 6 g); a no-bag landing is 85 g: the blower and ram scoop redundancy (R-REC-7) stands. |
| **R-rec-LE-10** | Recovery from the station: the footprint stays inside the 3 km stand-off up to a surface wind of 8.6 m/s toward the FLOT; `ops` forbids recovery from the station above it and holds landing fields inside the bag's envelope (2,600 m ISA, 1,502 m ISA+35); landing wind limit 5.0 m/s at 10 m (R-REC-8). |
| **R-rec-LE-11** | Landing attitude: the bag is 0.63 m ahead of the CG (1.475 m vs 0.845 m); pitch rotation over the stroke 9.0-17.2 deg nose-up. ACCEPTANCE: hang attitude -9.0..-3.4 deg nose-up (the parent's 8 deg is outside), boom bottom and nose >= 50 mm off the ground at the bottom of the stroke; or `loft` moves the bag centre under the CG (arm zero: window +0.0..+5.7 deg). Drop test R-rec-LE-3 instruments pitch. |
| **R-rec-LE-12** | Closure panel and nose block (R-SD-LE-7): the 80 g crush block is carried; the panel/tray landing reaction is the forward tray at the bag's peak, 326 N ultimate; deleting the block (-0.080 kg) is a `loft`/`lam` decision once the nose pitch contact is measured in the drop test. |

### 5.12 `ops`: R-ops-LE-n (14 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-ops-LE-1** | Launcher: reservoir set per field from the table (corner 7.02 bar(g) for 17.71 m/s exit, <= the 8.0 bar design line); measured peak carriage g <= 6.0 g at the corner (computed 5.988 g, margin +0.012 g). Acceptance: instrumented launch at the corner within 3 % of the computed g. |
| **R-ops-LE-2** | Wind on the rail: head into the wind; the mean TAILWIND component never exceeds 0.02 m/s at the corner (1.83 m/s at the design field); crosswind limit 3.48 m/s at sea level (4.01 at the corner), so the rail axis is within the heading table's angle of the mean wind (+/- 28 deg at 5 m/s). |
| **R-ops-LE-3** | Density-altitude ceiling for launch: 2,710 m standard day, 2,697 m on a +35 K day (1,522 m field elevation); no launch above either. Acceptance: the g gate holds at the ceiling on a pressure-instrumented rail. |
| **R-ops-LE-4** | Stand-off sortie: plan 3.33 h on station (calm; 3.21 h in 10 m/s); climb covers the 8 km transit; hold the band at wind below 18 m/s; on a lost-power event glide directly away from the FLOT (16.2 km still air; reaches the site below 10.9 m/s headwind); never deploy at the station above V10 8.8 m/s toward the FLOT. |
| **R-ops-LE-5** | Modules are paralleled only matched to 70 mV per cell (0.84 V on the pack); each module's BMS read before it is seated. `pay`/`sys` carry the read-back. |
| **R-ops-LE-6** | Rotation for 3-up 24 h cover (option A2, 20 min turn): 6 airframes, 9 21P pack sets, 6 x 1.5 kW chargers, 2 x 10 kVA, 68 L petrol per 24 h, 27 crew per 24 h. Charging in place needs 11 airframes and is not adopted. |
| **R-ops-LE-7** | Recovery site 360 m square, V10 <= 5.1 m/s, deployment >= 290 m AGL level, 413 m AGL upset floor, 10 m clearance to obstacles. |
| **R-ops-LE-8** | After landing: both gimbals stowed (1.3 s) and the slew supply off before anyone is within 0.33 m of a pylon; approach from upwind to the tail side, never the nose side; one person holds the canopy below 14 m/s, two above. |
| **R-ops-LE-9** | Forward module: nobody within 1.0 m of the nose until the post-landing check reads its voltage and temperature; a landing above 6 g or any fault goes to the 5 m ring for 60 min. |
| **R-ops-LE-10** | Nose-compartment vent >= 9 cm^2 outboard and aft, holding the closure panel below its 212 Pa limit at 15 L/s of hot gas. Acceptance: blow-down test at that flow with the panel's pressure read. |
| **R-ops-LE-11** | Radio-frequency off-distance: r = 0.199 m x sqrt(P_emit in W) from the CITED emitted power the integrator supplies; a floor of 0.63 m (one mast at F.7A's 10 W) is not the crew distance. Transmit inhibited on shoe and rail (weight-on-shoe + crew key: `pay`). |
| **R-ops-LE-12** | Storage and transport: groups of <= 8 sets, 0.91 m apart, 30% state of charge, in a vented box (a set vents 12x the LFL of a 3 m^3 box). |
| **R-ops-LE-13** | Launch count for R-SD-LE-6: 22.8 per day for the fleet, 3.80 per airframe per day (1,385 per airframe-year); peak g spectrum 4.66 to 5.99 g by field. `install` fatigues the tray on it. |
| **R-ops-LE-14** | Propeller keep-out 19 m within +/-15 deg of the disc plane at run-up (the frame's, unchanged); cutter stock 957 for 7 days. |

### 5.13 `sig`: R-SIG-LE-n (5 requirements)

| Id | Channel | Measurement | Acceptance |
|---|---|---|---|
| **R-SIG-LE-1** | RCS | Monostatic RCS of the built aircraft, or a method-of-moments run on `loft`'s mesh of the EW fit, at X and L band, nose/side/tail/below, both polarisations, with the masts deployed and stowed. | Mean X-band ground-aspect RCS within +/-3 dB of 5.946 m^2 (side 5.95, nose 0.077); L band replaced outright by the measurement (16 of 18 groups are outside PO there). |
| **R-SIG-LE-2** | IR | Radiometric MWIR and LWIR measurement from below at a stated slant range, at EMCON-0 and EMCON-2, sky background logged, with the belly closure panel and the two mast-gimbal pods in view. | Contrast intensity within a factor 2 of 2.856 W/sr (MWIR) and 115.95 W/sr (LWIR) overhead at EMCON-2; pod surface at or below 31 K above ambient at EMCON-2. |
| **R-SIG-LE-3** | acoustic | Flyover at 1,000 m AGL over a ground microphone array, quiet night, spectra logged at the BPF harmonics; the measured pusher increment replaces sig26e.PUSHER_DB. | Overall level at the array at or below 30.2 dBA (computed 20.2 dBA plus 10 dB for the ASSUMED pusher increment); BPF 62 Hz +/- 3%. |
| **R-SIG-LE-4** | thermal path | Tray thermal soak with the closure panel on: measure the share of the SDR tray's and the forward module's heat that leaves through the belly panel, and the panel's outer-skin temperature in ram air at the cruise speed. | Panel outer skin at or below 11.6 K above the surrounding belly skin at EMCON-2 (18.8 W through it); `install` reports the duct share that replaces TRAY_PANEL_SHARE. |
| **R-SIG-LE-5** | visual/glint | Gloss of every outer surface a low sun can reach (pod shells, dome, mast tips, closure panel), reflectance at 550 nm; no glass or germanium window on the EW fit. | Specular reflectance at or below 0.005 (the 26E's R-SIG-4 coating figure) on every surface; the window glint is removed (0.315 lx on the 26E). |

### 5.14 `fcs`: R-fcs-LE-n (11 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-fcs-LE-1** | Broken-loop sweeps (chirp at each actuator and outer command) in HIL and in flight at the 16 conditions of section 1 (cruise, 1.2 Vs, rail exit, icing floor; fits 0 and 4 at least); acceptance >= 6 dB / 45 deg on every loop, measured; the model's worst are 48.0 deg / 8.0 dB. Roll-rate loop: the measured K_p shall sit at or below the structural ceiling (the model gives x1.137 the flown K_p as headroom) and the measured max|L| over 3-5 rad/s shall exceed 1 (the model leaves 1.5% of K_p before the crossing is lost); the crossover is reported, not graded, inside the sys band (R-sys-LE-10). |
| **R-fcs-LE-2** | GVT on the built 26E-LE airframe (masts, DOM and forward module fitted): inner-loop gain <= -8 dB over each measured mode with the notches in; the wing mode located within +/- 0.85 Hz of the notch centre 6.96 Hz and the tail-heave mode within +/- 0.54 Hz (the whole band) of 5.39 Hz; flutter's centre is 6.994 Hz (+0.033 Hz from the notch). The roll law rests on this GVT: on flutter's un-measured band the roll loop's structural peak is -5.4 dB. |
| **R-fcs-LE-3** | Gain table loaded in the autopilot: pitch surface gain K_q x (q_ref / q) x 0.902 for every fit (the five fits' rigid pitch gain spans x0.97-x1.06, roll x1.00-x1.00); measured rate-loop gain within 1 dB of the table at cruise and at rail exit. |
| **R-fcs-LE-4** | Gimbal slew in the loop (R-SD-LE-9): both masts slewing together at sd.T_SLEW_PAIR (0.454 N m) in HIL and on the aircraft: heading excursion <= 0.6 arcmin, rudder <= 0.02 deg, rudder rate <= 0.2 deg/s; SLEW_MARGIN >= 1 measured (model 1084, limited by rudder travel left after the one-pod-broadside trim). |
| **R-fcs-LE-5** | Terrain-following over a surveyed ridge at 1,000 m AGL: AGL minimum on the 40% flank >= 629 m reactive (rec's upset floor 413 m); Wh per metre from the pack log within 15% of 0.280 Wh/m. |
| **R-fcs-LE-6** | Lost C2 on a single link (no second path): energy-to-home logic in HIL with wind; the reserve (470 Wh) covers the 8 km home leg after the 120 s loiter at the 10 m/s design headwind with 1.4x to spare (333 Wh needed); lost-link flight test from 5 km behind the FLOT. |
| **R-fcs-LE-7** | GNSS-denied flight of 15 min: dead-reckoning drift within 2995 m (2-sigma, 100 m/min). |
| **R-fcs-LE-8** | Ice-flag input and the airspeed-command limiter in HIL: the law holds >= 19.71 m/s TAS within 0.5 m/s from the flag; exit flown inside env's 19 min; heated pitot >= 13.2 W (sys budgets 14.0 W). |
| **R-fcs-LE-9** | Motor-out glide and deployment arming on rec's floors in HIL: glide reach 9.4 km still air from 1,000 m AGL to 413 m (the wind-corrected reach circle holds the recovery point); the 234 s climb-out below the upset floor accepted by `ops`. |
| **R-fcs-LE-10** | Gimbal stow interlock before deployment (R-SD-LE-11), hardware: the deployment-stow line completes in <= 1.30 s against rec's 1.5 s window (0.20 s margin), release inhibited until both stow switches read az aft, el 0; tested with the crew key out and in. |
| **R-fcs-LE-11** | The 26E's R-FCS-3 (servo latency), R-FCS-4 (bank hold, rate-only reversion), R-FCS-10 (software assurance) and R-FCS-12 (arming) stand on the common parts; R-FCS-8 (turret stabilisation loop) is retired with the turret. |

### 5.15 `mass`: R-mass-LE-n (10 requirements)

| Id | Requirement | Acceptance | Value | Status |
|---|---|---|---|---|
| **R-mass-LE-1** | Composed MTOW at or under the launcher's ceiling at the hot-and-high corner | MTOW <= 62.812 kg | 62.688 kg, margin +0.123 kg | MET |
| **R-mass-LE-2** | Aft static margin on every pd.FITS fit at gate + design margin | SM >= 0.070 MAC | 0.1402 | MET |
| **R-mass-LE-3** | Forward limit on every fit | SM <= 0.30 MAC | 0.1700 | MET |
| **R-mass-LE-4** | Mass-match to the 26E: every load case the 26E qualified bounds this aircraft | MTOW <= 61.573 kg | 62.688 kg, margin -1.116 kg; owner-accepted deviation: +1.116 kg over the 26E mass match, in exchange for station time floor NOT met (3.3763 h against 3.42 h; owner ruling 2026-10-06, STRINGS_RULE 'station-time floor first'); the 26E's qualified load cases must be re-qualified at 62.688 kg | NOT MET |
| **R-mass-LE-5** | Station time on the full chain with trim holds the F.7LE figure to its resolution | t >= 3.42 - 0.005 h | 3.376 h, -157 s | NOT MET |
| **R-mass-LE-6** | First-article weighing: the built aircraft weighed in the EW fit, as launched | within +/-5% of 62.69 kg, i.e. 59.55-65.82 kg | OPEN until built | OPEN |
| **R-mass-LE-7** | The harness delta weighed as built (one claim, sys's) | 1.994 kg +/-5% = +/-0.100 kg | OPEN until built | OPEN |
| **R-mass-LE-8** | Every layer-1 row partitioned and substituted exactly once | 0 unclaimed or doubled | 0 | MET |
| **R-mass-LE-9** | A growth reserve: the station-time gate holds at the adopted strings with dead mass added | gate >= 0 kg (otherwise the next string is the reserve) | station-time gate -0.5380 kg; ceiling +0.12 kg | NOT MET |
| **R-mass-LE-10** | Recovery re-converged at the composed mass: the three rows carry rec's fixed point | /M_rec solve - composed MTOW/ < 1e-06 kg | 7.1e-15 kg | MET |

### 5.16 `mfg`: R-mfg-LE-n (10 requirements)

| Id | Requirement | Acceptance | Value | |
|---|---|---|---|---|
| **R-mfg-LE-1** | BOM mass equals the composed mass statement, row by row, and so the composed MTOW | |BOM - statement| <= 1e-06 kg | 0.00e+00 kg | pass |
| **R-mfg-LE-2** | every parent drawing is classified exactly once as COMMON, MODIFIED or DELETED | 74 drawings, sum of the three classes equals it | 74 of 74 | pass |
| **R-mfg-LE-3** | the derivative reuses the 26E airframe: COMMON + MODIFIED share of the LE mass | >= 0.80 | 0.891 | pass |
| **R-mfg-LE-4** | every new tolerance chain closes at its worst case | worst-case gap > 0 in all six stacks | smallest worst-case margin 1.23 um | pass |
| **R-mfg-LE-5** | no priced payload LRU: furnished rows carry interface and mass only | 0 furnished rows with a price | 0 | pass |
| **R-mfg-LE-6** | every supplier part number carries a status and a dated basis | 0 part numbers without a status row | 0 | pass |
| **R-mfg-LE-7** | acceptance list: every line has a numeric band, no turret or Starlink line remains | 91 lines, lo <= hi | 91 banded | pass |
| **R-mfg-LE-8** | build calendar for one unit stays within the 26E's by a bounded factor | <= 1.15 x the 26E | 1.088 x | pass |
| **R-mfg-LE-9** | first-unit cost falls against the 26E on the in-house scope (mid) | mid LE < mid 26E | 51,285 vs 100,194 EUR | pass |
| **R-mfg-LE-10** | the hand-over text names every call-the-designer number | 3 items present | 3 present | pass |


### 5.17 `stab`: R-STAB-LE-n (7 requirements)

| Id | Requirement and acceptance |
|---|---|
| **R-STAB-LE-1** | Ground vibration test of the airframe with both pods on, at the stowed, working and nadir elevations: the pod-on-base first mode in 19.6-24.4 Hz at the governing pose (90 deg) and, whatever the number, >= 2.0 x the measured top of the wing's first-bending band (predicted 6.41-7.58 Hz, floor target 15.2 Hz); below that the gimbal base shall not fly. |
| **R-STAB-LE-2** | Rocking stiffness of the built base (plate, bolts, pad) measured at the pylon pad with the pod mass simulated: >= 481 N m/rad (predicted floor from the plate FE: pad simply supported, E -10%, plate x 0.95 for transverse shear, no preload or contact credit); the 12-ply plate / 8-ply pad coupons pass the laminate bending modulus within 10% of the model's. |
| **R-STAB-LE-3** | Flight record of the pad's three rates and three accelerations in measured turbulence (sigma_w from the airspeed and vertical-accel record): RMS within a factor of 2 of BASE_MOTION_SPEC (von Karman, L = 2,500 ft) scaled to the measured sigma (the table is linear in sigma; at the MIL-F-8785C Fig. 7 moderate sigma 3.16 m/s at 1,000 m AGL: vertical 2.95 m/s^2 RMS at the pad; at the parent's low-altitude 1.54 m/s: 1.44); outside that, the table is re-issued from the measurement, and the measured sigma against the Fig. 7 value is reported. |
| **R-STAB-LE-4** | The gimbal loop's crossover at or below 3.92 Hz (24.6 rad/s) = f_base floor / 5, and its structural notch placed on the measured pod-on-base mode; the loop and its budget are the integrator's (D7) and this figure is the airframe's only claim on them. |
| **R-STAB-LE-5** | No gimbal servo or controller resonance in the wing's line 6.4-7.6 Hz, where the pad sees, in moderate turbulence (Fig. 7 sigma 3.16 m/s), 1.92 m/s^2 RMS vertical and 3.11 deg/s roll rate on the DESIGN BASIS (von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit); 0.85 m/s^2 and 1.45 deg/s on the parent's Dryden convention (not the basis); 0.75 m/s^2 and 1.39 deg/s with the Sears factor 0.42 at k 0.76 (damping 0.16 of critical, aerodynamic share included). |
| **R-STAB-LE-6** | The pod-on-base first mode measured in the GVT (R-STAB-LE-1) shall keep at least 20% clear of the propeller's 1P, 2P and blade-pass (propeller 32x28.8 in 3-bl, 3 blades) at every steady rpm of the flight envelope (1,655-2,810 rpm; cruise 1,870 +/- 5 % per R-PROP-LE-3), or the dwell through any crossing is limited (no steady rpm inside the band) and the integrator isolates the gimbal. Predicted mode band 19.6-24.4 Hz, guard 15.7-29.3 Hz: 1P 27.6-46.8 Hz (in the mode band: none; inside the 20% guard: 1,655-1,758 rpm); 2P 55.2-93.7 Hz (in the mode band: none; inside the 20% guard: none); 3P (blade pass) 82.8-140.5 Hz (in the mode band: none; inside the 20% guard: none) (clearances computed, kept as information). Status: DEFERRED by owner to prototype tuning (2026-10-06) |
| **R-STAB-LE-7** | The wing pad's 8 plies (the parent's 4-ply pad plus the 4-ply stiffening plies) shall be CO-LAID: one laminate, one cure, in the block order of the ply table; this is what the adopted floor 19.61 Hz assumes (adoption floor 16.68 Hz = 1.10 x 15.16 Hz). A secondary-bonded doubler is not accepted on the drawing: with zero shear transfer through the bondline the floor is 12.78 Hz (-35%), which BREAKS the adoption floor and the separation line; with full transfer 21.02 Hz and with the ASSUMED 0.70 GPa / 0.20 mm bondline 20.98 Hz (gamma 0.98), but the bond's shear transfer is not inspectable after cure. Manufacturing (mfg) and the handover shall state 'co-laid, one cure' on the pad's ply table; any change to a bonded doubler is a concession that re-opens R-STAB-LE-1 and R-STAB-LE-2 with the bond's lap-shear stiffness measured on coupons (G_a / t_a >= 3.5 x 10^12 N/m^3) and the pad's rocking stiffness measured on the article. |

### 5.18 `msh`: R-MSH-n (12 requirements)

| Id | Status | Requirement | Figure |
|---|---|---|---|
| **R-MSH-1** | BOOKED | the node set is booked in the weight statement (`mass`) and the hotel table (`sys`) | 452 g, 17.4 W mean at the 12 V rail (EMCON-2) |
| **R-MSH-2** | MET | the carrier's whip (a quarter wave) stands on a boom top, one per boom, in a diversity pair | x 2.21 m, y +/-0.82 m, whip 0.250 m; pair 1.63 m apart |
| **R-MSH-3** | MET | every whip >= 0.50 m (half a mesh wavelength) from the dome and every pylon (mast swept) | smallest 0.65 m (geometry only: whether the jammer and the mesh coexist is a bench question, D7) |
| **R-MSH-4** | MET | every whip >= 1.0 m from every identification site (one strike, one link) | smallest 1.07 m |
| **R-MSH-5** | MET | every whip >= 0.50 m from the belly C2 element and the GNSS antenna | smallest 1.97 m |
| **R-MSH-6** | MET | every whip tip >= 0.10 m from the riser and bridle line in deployment | smallest 0.90 m (geometry only; a drop test with the whips fitted confirms) |
| **R-MSH-7** | MET | voltage drop on the 12 V feed <= 3% at the ceiling draw (27 W, 2.2 A) | 28 mV over 0.60 m, 0.23% |
| **R-MSH-8** | OPEN (bench) | hot day, flight: the node's case stays under the vendor limit (85 C, 2026 SC4400E sheet) at the mean draw | case 78 C at h = 20 W/m^2 K (+7 K), 124 C at h = 8 (-39 K); the bench measures it |
| **R-MSH-9** | OPEN (bench) | hot ground soak: the node may be powered for the self-test and link check without a case over the limit | rule: on the ground powered only with transmit inhibited and the ground-support fan on the bay inlet (the PAY-20 fan); mean-draw operation on the ground not permitted. Transmit inhibited: 82 C at the bracket-coupled coefficient (+3 K), 105 C in still air (-20 K); at the mean draw 98 C (-13 K); the bench measures the case with the fan |
| **R-MSH-10** | BOOKED | cold: the node is at or above -40 C (vendor limit) when it is switched on at the bay's minimum air | bay air -46.5 C against -40 C (-6.5 K at switch-on); once running on the floor draw the case holds -31.4 C (+8.6 K); ground pre-warm, no heater, no added mass: the node stays off until the tray air is at or above -35 C on a ground probe (5 K margin, ASSUMED); ATP and ops checklist line; a bench cold soak proves it; a thermostat film heater is the fallback |
| **R-MSH-11** | MET | the node's hot-day case limit is known: the variant is ruled | standard single-band SC4400E, 258 g, -40 to +85 C, 9 to 20 V (2026 sheet, read through a summariser); the 2021 sheet's 1134 g and +65 C is superseded; the purchase order names the SKU and Silvus confirms |
| **R-MSH-12** | MET | the MAVLink stream with signing fits the FC-to-core serial link with room | 16.4 kbit/s signed (3.8 kbit/s of it signing) is 2.22% of 921600 baud |

---

## 6. Scope rule D7: what is cited, not analysed

| Cited, not derived | Where it enters |
|---|---|
| 10 W RF per mast, 35% bus-to-RF, duty per EMCON mode (F.7A) | `pd.EMCON`, `pay.POWER_BY_MODE`: power and heat only |
| The aircraft's own C2 PA at 0.5 W (`pd.LINK_TX_RF_W`), coax loss as a cable property | `sys`, `pay` |
| Isolation to the GNSS and C2 ports, as airframe requirements in dB | `pay.ISOLATION_REQ_DB`, `sys` R-sys-LE-7 |
| The mesh node's vendor draw, mass and case limits (Silvus SC4400E Enhanced datasheet, 2026 revision; the 2021 sheet is superseded) | `msh`: mass, power, heat and mounting only; no range, throughput, link budget, antenna gain or pattern |

No module computes antenna gain, pattern, EIRP, J/S, jamming or DF range, DF baseline,
pointing or tracking, or an employment figure. The `test_26ele` D7 scanner covers identifiers,
dict-key strings, subscripts, keyword arguments and getattr/setattr names. D7 ruling (owner
delegated, decided 2026-10-06): the aircraft's own C2 datalink is a platform item, not the RF
payload. Its keys are renamed `sys.C2_LINK` `radiated_power_dbm` and `ant_gain_dbi`,
`test_26ele.TestScopeRule.D7_KEY_ALLOWLIST` is empty (a test holds it empty), and the scanner has
no known hits. `audit_crosscheck.py` S-3 reports 0 scope findings across the 20 derivative
modules. `sig` carries passive signatures only.

The mesh figures in the Fischer 26 encyclopedia (2 Mbit/s MANET, 30 to 50 km relay range, a 7 ms
average latency on the vendor sheet) are quoted claims and nothing here derives from them. Two
encyclopedia chapters (Sten 26 control, LTE mesh C2) were read on 2026-10-07 (section 3.19).

---

## 7. What this package is, and is not

An executable design package at TRL 2: twenty executable modules (layers 1 and 2 and eighteen layer-3 modules, `msh` among them) (pure standard-library
Python, deterministic), each ending in a self-check, and a claims ledger that recomputes its
numbers by a second route (claim count: see `26ELE-BUILD-STATE.md`). The parent 26E is frozen and imported; no parent file is edited.
It is not a substantiation: nothing has been measured. It is not a CAD model or a drawing
set. It does not cover payload performance or employment, mesh range or link budget (D7), RF emission signatures, threat
assessment or flight software. Where it disagrees with the F.7LE, F.7A, F.3 and F.BLE pages,
those pages should change; the numbers they should carry are in sections 1 and 3 and in `pd`
section 10, with F.7LE carrying 3.38 h from `mass`, not 3.92 h.

---

## 8. Decisions and open items

Round 4 (2026-10-06): the owner decided or delegated every item that was waiting on a user
decision. Rev 10 (2026-10-07) adds the Silvus mesh node: items i to n below are new. Rev 10b
(2026-10-07) records the owner's rulings on items i, j, l and the LTE question; only item k, the
bench items and the purchase-order SKU confirmation remain. The rest stays open without waiting on the owner.

**Open.**

| # | Item | What it changes |
|---|---|---|
| a | D7: none open. | - |
| b | Co-laid pad, one cure (R-STAB-LE-7): needs the manufacturer's acceptance. A bonded doubler with zero shear transfer gives 12.78 Hz and breaks the 16.68 Hz adoption floor and the 15.16 Hz separation line. | `stab` floor, `lam` MAST_HP, `mfg` 26ELE-761 process |
| c | SHEAR_KD 0.95 on the plate's rocking stiffness, ASSUMED. | `stab` floor |
| d | The plate FE is a lower bound (no bolt preload, no plate-to-pad contact) and omits wing-box flexibility under the pad. | `stab` floor; GVT R-STAB-LE-1 and stiffness test R-STAB-LE-2 decide |
| e | X-25 and X-25b nose vent: `ops` requires 8.77 cm² (9 cm² in R-ops-LE-10); `lam` proposes a 12 cm² latched relief flap (R-LAM-LE-9), so the area passes on paper (X-25). The site is open (X-25b: belly Cp 0.60 against the 0.40 limit, no opening window on the belly), to be chosen from a measured Cp. Not booked in mass (about 8 g, ESTIMATED); the closure panel stays sealed and flush, `loft` draws no flap yet. 3 strings do not enlarge the vent (flow-rate sized) but raise the gas to 346 L, 17x the compartment. | structural lead (site), `lam`, `loft` OML (failure 8) |
| f | Audit: 42 checks, 16 PASS, 26 FAIL, plus 7 literal shadows: 33 live contradictions. `26ELE-CROSS-AUDIT.md` dispositions the 26 FAILs as 22 ADJUDICATED, 3 REQUIREMENT and 1 OPEN DESIGN FAILURE (X-25b). | the status file, section 3 |
| g | `install` and `prop` (and the other layer-3 owners except `mass`, `mfg`, `ops`) run at `pd.MTOW` 61.41 kg, 1.276 kg under the composed 62.688 kg, and `install` at 4 strings. | their loads, thermal cases and station figures; audit X-1 to X-14, X-24 |
| h | R-mass-LE-4 NOT MET, owner-accepted deviation (+1.116 kg over the 26E's 61.573 kg): the 26E's qualified load cases must be re-qualified at 62.688 kg. | every 26E load case the derivative inherits |
| i | **RULED 2026-10-07: ceiling-count fallback CONFIRMED by the owner** (3 strings, 157 s under the floor; R-mass-LE-5 and R-mass-LE-9 stay NOT MET, accepted deviation). With the mesh node the station-time floor cannot be held under the launcher ceiling (4 strings: 63.657 kg, 3.456 h, 0.845 kg over). The package adopts the most strings the launcher accepts, 3 strings, 3.376 h (157 s, about 1.3% under the floor), and drops the old fallback (1 string, 3.210 h, 754 s short). Options, recommendation first: accept and confirm; raise the ceiling by 0.85 kg or take that mass out elsewhere to hold the floor at 4 strings; cut the node's draw (cannot reach the floor at 3 strings even at the 8 W floor); relax the floor. | `mass.STRINGS_RULE`, `CEIL_RULE_APPLIES`; R-mass-LE-4, -5, -9; F.7LE 3.38 h |
| j | **RULED 2026-10-07: node variant.** Standard single-band SC4400E, 258 g (set 452.2 g), -40 to +85 C, 9 to 20 V (R-MSH-11 MET). The 2021 sheet's 1134 g and +65 C is superseded. Remaining: the purchase order names the SKU and Silvus confirms (the sheet was read through a summariser). Dual band would be 288 g (+30 g), not booked. | `mass`, `mfg` 26ELE-787 to 789, R-MSH-11 |
| k | **Owner: EMCON-0 and the mesh.** EMCON-0 is 0 W radiated; a transmitting node contradicts it and a silent node does not relay for its neighbours. Booked: receive-only in EMCON-0 (8 W), transmitting in every other mode. The owner rules whether a silent aircraft leaves the mesh or keeps relaying. | `msh`, `sys` hotel, R-sys-LE-8 |
| l | **RULED 2026-10-07: node cold start.** Ground pre-warm, no heater, no added mass (R-MSH-10 BOOKED): the node stays off until the tray air is at or above -35 C on a ground probe (5 K above the -40 C limit, margin ASSUMED). A launch-queue line goes in the ATP and the ops checklist; a bench cold soak proves it; a thermostat film heater is the fallback if the soak fails. | `msh`, `env`, R-MSH-10 |
| m | **Owner: node draw and mission rule.** The 17.4 W mean rests on an ASSUMED 50% position between 8 W and 26.7 W, and each watt costs 14.1 s of station time: bench-measure it. The 915 MHz direct link stays as the fallback (link id 1; adopted, keep). Starlink: none on the 26E-LE, confirmed by the Sten 26 chapter, so beyond the nearest relay only the 915 MHz link remains. LTE is not added (ruled 2026-10-07). | `msh`, R-MSH-1 |
| n | Mesh node heat: R-MSH-8 (hot flight, +7 K to 85 C on the bracket-coupled coefficient) and R-MSH-9 (hot ground soak; ground rule: transmit inhibited and the ground fan) stay OPEN, bench. | `msh`, `install` bracket, ground fan |

**Closed this round, with the evidence.**

| Item | Decision and evidence |
|---|---|
| String-count closure (3 strings) | Owner decision 2026-10-06, `mass.STRINGS_RULE` 'station-time floor first'. Rev 10 changes its basis: the node breaks the ceiling at the station-time count, so 3 strings are now adopted as the ceiling count (item i, confirmed by the owner 2026-10-07). Adopted: 3 strings, 12S21P, 62.688 kg, 3.376 h (-157 s), launcher margin +0.123 kg, aft margin 14.02%, keel shift 20 mm; R-mass-LE-5 and -9 NOT MET, R-mass-LE-4 NOT MET as accepted. Rejected: 1 string, 60.751 kg, 3.210 h (754 s short), gate -2.574 kg (section 1.1) |
| D7 ruling on the C2 link keys | Owner-delegated ruling 2026-10-06: the C2 datalink is a platform item; keys renamed `radiated_power_dbm`, `ant_gain_dbi`; `D7_KEY_ALLOWLIST` empty; scanner covers dict keys, subscripts, kwargs, getattr names; no known hits; audit S-3 0 findings (section 6) |
| MIL-F-8785C and MIL-HDBK-1797 originals | Read (owner-supplied, 5 Nov 1980 and 19 Dec 1997): roll-mode limit CONFIRMED in Table VII p.23 and Table XXIV p.522 [396]; von Karman-where-feasible in para 3.7.1 p.45 and p.804 [678]; UAV use stays an analogy (p.836) (sections 3.18, 4) |
| Fig. 7 sigma transcription | CONFIRMED: Fig. 7 p.49 digitized at 3,281 ft about 7.0 / 10.0 / 22 ft/s against the package's 7.28 / 10.36 / 21.73 ft/s, within reading accuracy; severity mapping is MathWorks', not 8785C (section 3.18) |
| P45B price | Closed as a non-issue (owner ruling 2026-10-06): low-cost part, the builder sources it at the best price. Information only: USD 6.99 sale against USD 9.99 regular, first-unit mid +3,536 EUR at the regular price (section 3.17) |
| Propeller 1P inside the guard (R-STAB-LE-6) | DEFERRED by owner to prototype tuning (2026-10-06); clearances kept as information (section 3.18) |
| Skin credit under the pad | Owner decision: kept uncredited; floor stays 19.607 Hz, +14.4% (22.422 Hz) kept as a quantified reserve |
| Gimbal handover ratio 5x | Owner accepted as an assumption for prototype tuning; still ASSUMED, no source (R-STAB-LE-4) |

Closed in earlier rounds: cell and motor prices re-based to 1.1225 (section 3.17); the D7 scanner not seeing dict keys (section 6); `ops`'s launcher at 61.41 kg (now the composed mass, X-7b PASS); the fuse band 40 to 80 N (now 45.45 to 80.2 N, X-16b PASS); the flutter check at 35 g per pylon (re-run at the adopted 46.36 g, section 3.18); the gust basis (von Karman, section 3.18).

## 9. Third-party verification

Round-2 to round-4 checks by independent QA agents against outside sources. QA provenance: the Fable model was rate limited (HTTP 429, 'Fable limit') in every round, including 2026-10-06, so all QA ran on Opus. Independent QA this round: primary-source verification of MIL-F-8785C and MIL-HDBK-1797 by two agents; earlier rounds: the independent reimplementation of the PSDs (zero relative error) and the ECB and price checks. 'Match' means within the stated tolerance. A source marked 'no URL located' was cited by QA but its page was not fetched for this document.

| Item | Claim in the package | Source | URL | Result |
|---|---|---|---|---|
| 6061-T6 E | 69 GPa | MMPDS (E 68.3 tension, 69.6 compression); nTop/MatWeb 68.9; Protolabs 68.3 (secondary) | https://docs.ntop.com/Product-Documentation/ntop/block-documentation/blocks/design-analysis/sample-materials/al-6061-t6.md ; https://www.protolabs.com/media/h54d0gnp/2026-026-cnc-material-data-sheet_aluminum-6061-t651_t6.pdf ; MMPDS no URL located | Match, within about 1% |
| 6061-T6 G | 26 GPa | nTop/MatWeb (secondary) | as above | Match |
| A2 bolt E | 193 GPa | standard handbook value | no page fetched | Match, unverified against a page |
| M5 stress area | 14.2 mm² | Engineering ToolBox citing ISO 898-1; own check 14.18 | https://www.engineeringtoolbox.com/bolt-threads-stress-d_856.html | Match |
| Beam formulas, k = 6EI(s/2)²/l³ | as coded | derivation | none | Derived and matched |
| CLT, block lay | block-laid D equals thickness scaling | own CLT | none | Match exactly; repeated unit D11 is 0.872 / 0.849 / 0.840 of block at n = 2 / 3 / 4, but along 45 deg the repeated unit is about 19% stiffer; twill 45 deg D is 0.66 D11 in block lay |
| Ply notation | QI unit written as 0, 45, -45, 90 plies | QA | none | Discrepancy in notation: the material is twill, unit [0,0,45,45,45,45,0,0], not UD |
| Plate FE | BFS Kirchhoff plate | textbook square-plate centre-load coefficients 0.01160 ss, 0.00560 clamped; QA fine-mesh FE | none | Match, within 2% of QA's FE |
| Transmissibility | 1.33 at r = 0.5 | closed form | none | Match |
| Separation 2x | octave rule | Steinberg (secondary) | no URL located | Match |
| Gimbal handover 5x | f_base / 5 | none found; forum 3x; patents 'below the first mode'; Rodin 2019: active stabilisation below 5 Hz | https://www.mdpi.com/1424-8220/19/21/4800 | No source for 5x: an engineering rule, stated as ASSUMED; owner accepted it as an assumption for prototype tuning (2026-10-06) |
| Dryden spectra | MIL-F-8785C form | MathWorks Dryden block | https://www.mathworks.com/help/aeroblks/drydenwindturbulencemodelcontinuous.html | Match; L = 1,750 ft = 533.4 m correct above 2,000 ft. MIL-HDBK-1797's Dryden (L_w 875 ft, 2 L_w/pi form) is the same spectrum: no second Dryden |
| Turbulence clause | MIL-F-8785C continuous model | MIL-F-8785C primary (owner-supplied) | no URL; owner-supplied PDF | Resolved in the primary: forms in para 3.7.1 p.45 and 3.7.1.1/3.7.1.2 p.47, scale lengths in 3.7.2.1 p.47-48; 0.1 x W20 is the low-altitude model (3.8.1 p.60) |
| Fig. 7 sigma | 2.220 / 3.159 / 6.624 m/s at 1,000 m AGL | MIL-F-8785C Fig. 7 p.49 (primary, digitized at 3,281 ft); JSBSim FGWinds.cpp POE_Table; severity mapping MathWorks | https://github.com/JSBSim-Team/jsbsim/blob/master/src/models/atmosphere/FGWinds.cpp ; https://www.mathworks.com/help/aeroblks/vonkarmanwindturbulencemodelcontinuous.html | CONFIRMED: primary about 7.0 / 10.0 / 22 ft/s against 7.28 / 10.36 / 21.73 ft/s, within reading accuracy. Fig. 7 is 'Medium/High Altitude Only' and does not state MSL or AGL (the package uses AGL). The 1e-2 / 1e-3 / 1e-5 mapping is MathWorks', not in 8785C; MIL-HDBK-1797 Fig. 262 reads similarly |
| Pad environment | gust band only | MIL-STD-810H 514.8 Annex D Cat 13; Rodin 2019 Sensors 19(21):4800; Gormus 2023 IJAST | https://www.mdpi.com/1424-8220/19/21/4800 ; MIL-STD-810H and Gormus no URL located | Plausible for the gust band only; propeller content dominates above about 20 Hz (in the not-covered list) |
| Roll rate per gust | 1.155 deg/s per m/s | MIL-F-8785C p_g benchmark, computed: 1.9 to 2.4 deg/s per m/s | none | Low side of the benchmark |
| Vertical accel per gust | 0.546 m/s² per m/s | benchmark 0.42 to 0.66 m/s² per m/s | none | Plausible |
| Roll-mode tau | Level 1 Class I: A 1.0, B 1.4, C 1.0 s | MIL-F-8785C para 3.3.1.2 Table VII p.23 and MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 [396] (primary, owner-supplied); NASA NTRS 19860021266 Table 5 (secondary) | https://ntrs.nasa.gov/citations/19860021266 (secondary); primaries owner-supplied | CONFIRMED in the primary: Class I Cat A 1.0 / 1.4 / 10 s, Cat B 1.4 / 3.0 / 10, Cat C 1.0 / 1.4 / 10 (Levels 1 / 2 / 3). Handbook: no strong evidence for scaling with size (p.523-524); ratcheting above 1/tau_R 3 rad/s (p.533, information); 'Remotely piloted vehicles are not covered' (p.836) |
| Manned limits for UAVs | analogy only | Cotting 2010 (ADA522745); Kim 2016 (AFIT) | https://apps.dtic.mil/sti/pdfs/ADA522745.pdf ; https://scholar.afit.edu/etd/434 | Match: both say manned limits do not transfer directly |
| USD rate | 1.1225 USD/EUR, 2026-10-02 | ECB USD graph page: 2026-09-24 1.1367, 2026-09-25 1.1403, 2026-10-02 1.1225 | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html | Match; the parent's 1.1367 is the 09-24 rate, not 09-25 as labelled; daily sheet not fetched; ASSUMED |
| P45B price | USD 6.99 per cell | 18650batterystore.com | no URL recorded in this document | A SALE price; regular USD 9.99 (+43%), sold out at QA. Closed by owner ruling 2026-10-06 as a non-issue (builder sources at best price); first-unit mid +3,536 EUR at the regular price, information only |
| Flutter, pad plies | no module re-run needed | QA scratch re-run at the adopted 46.36 g per pylon (and 58.0 g, 1.25x) | none | Wing bending -0.070% to -0.077%, flutter speed -0.059% to +0.092%, F_TARGET -0.012 Hz; wing margin about +631%, tail +102% governs; negligible |
| Gust basis | von Karman, L = 2,500 ft, quasi-steady, governing | 14 CFR 25.341(b); FAA AC 25.341-1; Moorhouse and Heffley, NASA NTRS 19870012922; MathWorks von Karman block | https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-25/subpart-C/subject-group-ECFR3e855ea22ea15d0/section-25.341 ; https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25_341-1.pdf ; https://ntrs.nasa.gov/api/citations/19870012922/downloads/19870012922.pdf ; https://www.mathworks.com/help/aeroblks/vonkarmanwindturbulencemodelcontinuous.html | Match; the primaries agree: MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 [678] require von Karman where feasible for consistency with the structural analyses |
| PSDs | von Karman and Dryden forms as coded | independent QA reimplementation | none | Match, maximum relative error 0.0 |
| Sears factor | Liepmann |S|^2 = 1/(1 + 2 pi k) | exact Sears function | none | Approximation: exact |S| 0.441 against 0.416 at k 0.76; the lower bracket is about 6% low in |S| |
| Skin credit | +14.4% on 12/8 | QA's +7% was on 8/8 | none | Consistent: the module gives +6.1% on 8/8 |

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
