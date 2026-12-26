# How the Fischer 26E-LE works, and how this package models it

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

This guide explains the aircraft, each of its subsystems, and how the executable package in this
directory computes each one. Part 1 is in English; Part 2 carries the same content in Ukrainian,
with the same numbering and the same tables.

Every number below was read from the package: the generated pages `out/pages_fischer26ele_<tag>.md`,
the module docstrings, `out/26ele_base_motion_spec.csv`, `26ELE-DESIGN-REPORT.md`,
`26ELE-COMPLETION-STATUS.md`, `26ELE-BUILD-STATE.md` and `26ELE-CROSS-AUDIT.md`. Where a module
ran at an older aircraft state than the adopted one, the text says so. If a number here and a
module's output ever disagree, the module is right: run it.

Scope rule D7 applies to this guide as it applies to the package. The RF payload appears only as a
physical subsystem (mass, power, heat, mounting, cabling, interlocks). Nothing here describes how
the payload performs as a radio system, and the package does not model that.

---

# PART 1: ENGLISH

## 1. The aircraft in one page

### 1.1 Mission

The 26E-LE is a battery-electric uncrewed aircraft that loiters on a stand-off station at
**1,000 m AGL, 3 to 5 km behind the front line (FLOT)**. The design field is at 500 m, so the
station is 1,500 m MSL (`pd`, `ops`). It is launched from a pneumatic rail about 8 km behind the
station (11 to 13 km behind the FLOT, `ops` page), climbs, transits, holds a loiter turn inside a
2 km band, and comes home to be recovered under a parachute onto an airbag. Three aircraft on
station around the clock is the fleet case (`ops` rotation, `mass` fleet).

### 1.2 Configuration

The airframe is the Fischer 26E's, frozen (design decision D5 for the outer mould line):

| Item | Value | Source |
|---|---|---|
| Layout | high wing on a central pod, twin tail booms, horizontal tail between the booms, two fins at the boom ends, pusher propeller at the pod tail | parent `pd` page, section 3 |
| Wing | 4.450 m², span 6.671 m, aspect ratio 10.0, SD7062 airfoil, root/tip chord 0.861/0.473 m | parent `pd` |
| Pod | 2.76 m long, 0.265 m diameter | parent `pd` |
| Horizontal tail | 0.593 m², tail arm 2.057 m; fins 2 x 0.289 m² | parent `pd` |
| Propulsion | one motor (R-PD-MOTOR, 1.32x the T-Motor U11's power), 32 x 28.8 in three-blade folding pusher, 12S bus | parent `pd`, `prop` |
| Launch | pneumatic rail catapult, 3.00 m stroke, 0.2 m bore, peak at most 6.0 g | `ops` |
| Recovery | cross canopy with three reefed stages, landing on a belly airbag | `rec` |

Note: it is not a flying wing. It is a conventional high-wing, twin-boom pusher.

### 1.3 What changed from the Fischer 26E

| Removed | Added |
|---|---|
| cooled-MWIR camera turret (ball under the nose) | SDR unit on a tray in the former turret well |
| Starlink Mini terminal and fairing | two wing-pylon mast-gimbal pods and one dorsal antenna (the DOM) |
| | a turret-well closure panel, flush with the belly |
| | a forward battery module (3 strings of 12S) in the vacated nose, to restore balance and add energy |
| | payload coax and CAN runs, a nose power bus, hardware interlocks |
| | a Silvus StreamCaster mesh node with two boom-top whips and the MAVLink 2 interface (`msh`, rev 10) |

The station also moved down from the 26E's 3,200 m AGL to 1,000 m AGL. Of the 26E's 74 drawings,
49 stay unchanged, 21 are re-issued with a dash number and 4 are struck; 46 drawings are new; 89% of
the aircraft by mass is common or modified (`mfg`).

### 1.4 Headline numbers (the composed statement, `fischer26ele_mass.py`)

| Quantity | Value |
|---|---|
| MTOW | **62.688 kg** (+1.116 kg over the 26E's 61.573 kg, owner-accepted deviation) |
| Battery | **12S21P**, 252 cells: main 12S18P module plus 3 forward strings; **4,935 Wh usable** |
| Station time, trimmed | **3.38 h** (3.376 h, 157 s under the 3.42 h floor: R-mass-LE-5 NOT MET); `ops` plans 3.328 h per sortie after the homeward leg |
| Launcher margin | **+0.123 kg** under the 62.812 kg ceiling; corner peak 5.988 g against 6.0 g |
| Aft static margin | **0.1402 MAC** (14.02%) |
| Pylon base first mode, floor | **19.607 Hz** (nominal 20.576, ceiling 24.418) with 12 adapter-plate plies and 8 wing-pad plies per pylon |
| Station-time growth reserve | -0.538 kg (R-mass-LE-9 NOT MET) |
| Status | preliminary design, TRL 2; nothing built, weighed or flown |

---

## 2. The layered architecture, and how a number flows

### 2.1 The layers

| Layer | Files | Role |
|---|---|---|
| 0 | `fischer26e_*.py` | The frozen 26E: geometry, physics functions, its own layer-3 build-ups. Pinned by SHA-256 in `FROZEN-26E-MANIFEST.txt` (17 entries). Never edited. |
| 1 | `fischer26ele_pd.py` | Preliminary design: the payload swap, hotel power per EMCON mode, weight and balance, the balance closure (forward strings), the mission, the launch case, the fleet. Closed at 4 strings, 61.412 kg, 3.92 h. **Frozen and superseded by `mass`.** |
| 2 | `fischer26ele_sd.py` | Structures and dynamics: V-n, the frozen wing against the new loads, the new joints, trim, control, recovery sizing, aeroelastic requirements. Also frozen at layer 1's state. |
| 3 | 18 modules: `pay`, `prop`, `install`, `dyn`, `flutter`, `lam`, `loft`, `sys`, `env`, `rec`, `ops`, `sig`, `fcs`, `mass`, `mfg`, `stab`, `idn`, `msh` | One per discipline. Each imports the parent's layer-3 module and CALLS its functions at the 26E-LE's numbers, then builds what the swap adds. |

Three rules hold the structure together:

1. **Import, never retype.** A derivative module reads a parent, layer-1 or layer-2 number by
   name. When a parent function binds a 26E constant internally, the module rebuilds the smallest
   wrapper from the parent's own helpers and proves it reproduces the parent's figure at the
   parent's inputs (a "PARENT-API FINDING", asserted in `selfcheck()`).
2. **Mass is the adjudicator.** Several layer-3 modules re-price the same kilograms. `mass` splits
   every layer-1 row into parts, awards each part to exactly one owner with a stated reason, and
   publishes the composed statement that governs the aircraft.
3. **Cross-checks are separate programs.** `audit_crosscheck.py` compares the same quantity across
   modules; `provable_claims.py` recomputes headline claims by a second route; `test_26ele.py`
   tests structure, scope and license.

### 2.2 Diagram

```
  Layer 0   fischer26e_*.py  (frozen 26E, SHA-256 pinned)
                 |  imported and called, never edited
                 v
  Layer 1   fischer26ele_pd.py   swap, W&B, mission, launch      (4 strings, 61.412 kg)
                 |
                 v
  Layer 2   fischer26ele_sd.py   V-n, wing vs loads, joints, trim
                 |
                 v
  Layer 3   pay  prop  install  dyn  flutter  lam  loft  sys
            env  rec   ops      sig  fcs      stab  idn  msh
                 |  each re-prices some layer-1 mass rows
                 v
            fischer26ele_mass.py  one owner per part -> composed statement
                 |                (62.688 kg, 3 strings, 3.38 h)
                 +--> mfg  (BOM equals the statement row for row)
                 +--> ops  (launcher, sortie, recovery at the composed MTOW)

  Cross-checks:  sha256sum (manifest)   build_all.py (selfchecks)
                 test_26ele.py          provable_claims.py   audit_crosscheck.py
```

### 2.3 One number, followed: the payload harness

1. Layer 1 (`pd`) carries the payload coax at 0.450 kg, labeled ASSUMED (6 runs).
2. `pay` builds its own harness delta, 1.574 kg; `sys` builds the loom run by run by gauge and
   length: 1.994 kg added, 0.444 kg removed by the swap.
3. `mass` awards the harness to `sys` once (the audit lists the three values as X-1); the net
   effect on the composed statement is +1.100 kg against layer 1.
4. `mfg` writes the same kilograms into the BOM, and R-mass-LE-7 requires the built harness to be
   weighed within 5% of 1.994 kg.

Station time follows the same pattern. `mass` re-flies layer 1's mission at the composed mass,
adding one module's effect at a time:

| Chain | Station time, h | What is added |
|---|---:|---|
| L1 | 3.6117 | `pd.mission`, `pd` hotel |
| ETA | 3.6366 | `prop`'s propeller efficiency |
| HOTEL | 3.5200 | `sys` hotel, 158.1 W (includes the mesh node, `msh`) |
| FULL | 3.5008 | `prop`'s BEMT, motor, ESC and pack chain |
| TRIM | 3.3763 | `sd`'s trim drag recomputed at this mass and CG |

### 2.4 Which modules are on which aircraft state

`mass` and `mfg` carry the composed aircraft (3 strings, 62.688 kg). `ops` flies the composed
MTOW and reads the composed station time, but its climb and descent energies are still layer 1's
at 61.41 kg. `pd`, `sd`, `install`, `lam`, `loft`, `env`, `sys` and `prop` ran at layer 1's state
(4 strings; `pd.MTOW` 61.41 kg, 1.276 kg under the composed mass). Their figures are correct for
that state, and re-running them at 3 strings is an open item.

---

## 3. The subsystems

Each subsection gives: what it is, how it works, how the package calculates it, its limits, and
where its page and module are.

### 3.1 Structures and loads (`sd`, layer 2)

**What it is.** The frozen 26E wing spar (caps and webs), root lug, booms, catapult shoe and pod
structure, plus the joints the swap adds: the two mast-gimbal pylons, the DOM mount on the pod
crown, the forward tray in the nose and the closure panel.

**How it works.** In flight the wing carries the aircraft's weight times the load factor. A gust
raises the angle of attack and the load factor; a lighter aircraft on the same wing feels a larger
gust load factor. The spar's caps take bending, its webs take shear. Masses on the wing (the pods)
relieve the root bending moment.

**How the package calculates it.** The parent's functions run at the 26E-LE's mass, speed, CG and
fit. The V-n diagram uses the gust load-factor formula with the gust alleviation factor K_g, which
depends on the aircraft mass ratio mu (STANAG 4671 factors, as on the 26E). The spanwise lift is a
Schrenk distribution (the average of the elliptic and the planform chord loading), relieved by the
wing's own 15.25 kg and the 0.60 kg pod hung at y 1.501 m. Margins are margin of safety =
allowable / applied - 1.

| Output | Value |
|---|---|
| V_D | 24.02 m/s EAS |
| Limit load factor | +4.54 g / -2.28 g (gust-critical) |
| Root ultimate moment, governing fit (masts removed) | 2,229.46 Nm |
| Least wing margins | cap +0.749, web +0.728, root lug +0.667, booms +0.232 |
| Pylon slew torque | 0.23 Nm (new) |
| Trim drag at cruise, CD_TRIM_CRUISE | 0.00249 |
| Crosswind limit at rail exit | 3.48 m/s against 8 m/s required (XWIND_MET False) |

**Limits.** Frozen at layer 1's 4 strings and 61.41 kg. The fuse floor `sd.FUSE_LO` (40.1 N) sits
below the iced ultimate 45.4 N; the derivative's live band is in `rec` (audit X-16 adjudicated,
X-16b PASS). The tray arm in `sd` (139 mm) is not where `lam` finds the frame (250 mm), so the
tray case must be re-run (X-14).

**Where.** `fischer26ele_sd.py`, `out/pages_fischer26ele_sd.md`.

### 3.2 Laminates (`lam`)

**What it is.** The composite plies of every structural part. The 26E's laminates (wing caps,
webs, sandwich skins, ribs, pod shell, keel, booms, tails) are common parts. Four new parts are
laid: the closure panel, the forward-tray hangers with a keel-bulkhead doubler, the pylon
ground-strike fuse and the DOM doubler.

**How it works.** A laminate's strength and stiffness come from its ply stack. A sandwich panel
puts thin faces on a light core so it is stiff in bending. A designed fuse is a part sized to fail
at a known force so that something more expensive does not.

**How the package calculates it.** The parent's laminate functions are read back at layer 2's
loads, region by region, as a reserve factor RF = allowable / stress at ultimate. New parts use
handbook closed forms: simply supported circular plates under uniform pressure and a central patch
(Roark; Timoshenko), bonded overlaps by Hart-Smith, Schlichting's admissible roughness for
flushness, and the fuse pin's double-shear release F = n x 2 x tau x A with a 3-sigma band by
root-sum-square of material scatter and area tolerance.

| Output | Value |
|---|---|
| Least RF on the frozen laminates | 1.001 (26E 1.003): nothing re-laid |
| New parts, total mass | 0.375 kg |
| Closure panel | 1+1 plies QI on 3 mm PMI, 0.113 kg |
| Pylon fuse | 0.42 mm 6061-T6 pin in double shear, releases at 57.4 N (3-sigma 48.3 to 66.4 N) |
| Keel-bulkhead doubler | 0.089 kg; restores face RF from 0.98 to 2.35 |
| Coupon program | 510 specimens (26E 426), none cut |

**Limits.** No finite-element analysis here; flat and circular plate methods on the 26E's
allowables. Nothing tested. The closure panel stays sealed and flush; the nose vent is a proposed latched relief flap whose site is still open (audit X-25 and X-25b, see section 5).

**Where.** `fischer26ele_lam.py`, `out/pages_fischer26ele_lam.md`.

### 3.3 Geometry and CG (`loft`)

**What it is.** The outer mould line (unchanged from the 26E, D5), the packing of the nose, the
closure panel as a patch of the belly, and the new ground line.

**How it works.** Removing the turret ball removed its drag and left a hole in the belly; the
panel closes it flush. With the ball gone, the belly is the lowest point of the pod, so on a
rolled landing a wing pod is the first thing to touch.

**How the package calculates it.** The 26E's packer places boxes first-fit; for the
module-and-tray pair `loft` searches exhaustively on the packer's 5 mm grid, because a first-fit
packer cannot prove that something does not fit. Wetted areas are integrated on the closed
triangle meshes and the drag polar is re-run with the turret and Starlink removed. The ground
line is the roll angle at which each low point touches, on the real hull.

| Output | Value |
|---|---|
| CD0 | 0.02306 (26E 0.02666) |
| Closure panel relief | 0.00 mm (flush) |
| Lowest point of the pod | z -116.637 mm (the belly) |
| Roll to mast-pod strike, bag empty | 3.491 deg (26E 9.523) |
| Keel shift needed | 20 mm aft for 3 strings (`mass` closure table); `loft`'s own tables pack 4 strings with 45 mm |

**Limits.** `loft` still packs layer 1's 4 strings. Bond land around the aperture is 10 mm
against `sd`'s 15 mm (X-15). Geometry files are written under `out/` (OBJ, DXF, 3-view SVG,
station offsets).

**Where.** `fischer26ele_loft.py`, `out/pages_fischer26ele_loft.md`, `out/26ele_*`.

### 3.4 Mass (`mass`)

**What it is.** The composed weight statement: the aircraft's mass, CG envelope and the energy it
can carry.

**How it works.** Every item has a mass and a station. The sum gives MTOW; the moment sum gives
the CG; the CG against the neutral point gives the static margin. The launcher sets a mass
ceiling, the station-time floor sets an energy need, and the number of forward strings trades one
against the other.

**How the package calculates it.** (1) A parts engine splits every layer-1 row into parts; with no
substitution it reproduces `pd.cg_cases` and `pd.cg_envelope` exactly (error 0.0e+00). (2) Each
part gets one owner; the rejected claims are listed (16.708 kg in total: 6.372 kg of competing
claims across 7 items plus 10.336 kg of exclusions). (3) The recovery mass is converged as a fixed
point with `rec` (the canopy is sized by the mass it lowers). (4) The string count is chosen by
`STRINGS_RULE` 'station-time floor first' (owner ruling 2026-10-06): the least count that holds
the 3.42 h floor, if it stays under the launcher ceiling; if not (rev 10), the most strings the
launcher accepts. (5) The mission chain of section 2.3. (6) Growth gates: how much dead mass each
station can take before a limit trips.

| Output | Value |
|---|---|
| MTOW | 62.688 kg; 59.33 kg CALCULATED, 3.36 kg ESTIMATED |
| CG station, full set | 1.485 m (26.96% MAC); aft static margin 0.1402 MAC; forward 0.1700 |
| Growth gates, in order | station-time floor -0.538 kg (first to run out); launcher ceiling +0.123 kg; aft gate at the tail +1.56 kg |
| Station-time count (not adopted) | 4 strings, 12S22P, 63.657 kg, 3.456 h (+130 s), 0.845 kg over the ceiling |
| Rejected alternative | mass-matched 1 string, 12S19P: 60.751 kg (-0.821 kg against the 26E), 3.210 h, 754 s short of the floor, ceiling +2.060 kg, aft SM 0.0994 |

**The closure trade, rev 10.** The mesh node (0.452 kg, +17.4 W) moves the station-time count from 3
to 4 strings, and 4 strings break the launcher ceiling by 0.845 kg, so the owner's rule 'station-time
floor first' cannot be met. The rule's old fallback went straight to the mass match (1 string, 754 s
short): a cliff. Rev 10 changes the fallback in `mass`: adopt the most strings the launcher accepts,
which is again 3 strings. The adopted aircraft sits 157 s (about 1.3%) under the floor, so
R-mass-LE-5 and R-mass-LE-9 are NOT MET, and R-mass-LE-4 stays an owner-accepted deviation, now
+1.116 kg over the 26E. The owner confirmed the fallback on 2026-10-07: it extends the 2026-10-06 ruling, and the NOT MET is an accepted deviation.

**Limits.** Nothing weighed. The first-article band is +/-5% (59.55 to 65.82 kg).

**Where.** `fischer26ele_mass.py`, `out/pages_fischer26ele_mass.md`.

### 3.5 Propulsion (`prop`)

**What it is.** The 26E's motor, ESC and 32 x 28.8 in three-blade folding pusher propeller,
unchanged.

**How it works.** In steady cruise thrust equals drag. The propeller turns shaft power into
thrust with an efficiency that depends on the advance ratio J; the motor turns electrical power
into shaft power with copper, iron and ESC losses; the pack voltage sags with current.

**How the package calculates it.** Blade-element momentum theory (BEMT) on the frozen propeller,
the parent's loss-model motor (KV 81.7) and ESC, and the pack sag, solved for the operating point
where thrust equals the 26E-LE's drag. The efficiencies are handed back to layer 1's mission
through the parent's controlled swap.

| Output | Value |
|---|---|
| Cruise | 17.90 m/s TAS, 1,870 rpm, shaft 837.22 W, eta_prop 0.8039 |
| Electrical power at cruise incl. hotel | 1,055.00 W; 1,106.01 W with trim drag |
| Climb energy, field to station | 542.12 Wh |
| Blade-passing frequency at cruise | 93.51 Hz |
| Winding at the hot-and-high climb | 156.6 C against 150 C |

**Limits.** Runs at `pd.MTOW` 61.41 kg and the 12S22P pack (layer 1). Nothing on a dyno or
thrust stand.

**Where.** `fischer26ele_prop.py`, `out/pages_fischer26ele_prop.md`.

### 3.6 Power pack and installation (`install`)

**What it is.** The pusher mount and bulkhead, the ESC heat sink in its ram duct, the motor's
thermal network, the main 12S18P module (all common parts), and what the swap adds: the forward
battery module, the tray that hangs it from the keel bulkhead, the SDR tray's heat sink and the
nose power bus.

**How it works.** The forward module sits ahead of the keel bulkhead, so in a crash or a launch
its inertia load must reach the structure through two aluminium hangers. The SDR unit's heat goes
into a plate-fin sink cooled by a ram-air duct; on the ground with no airflow only natural
convection is left.

**How the package calculates it.** The parent's `heatsink_point`, `motor_point` and
`thermal_state` (a two-resistance winding network) at the 26E-LE's cases; the forward module built
cell by cell (holders, nickel, copper, BMS sense, heater film, foam, enclosure); hanger bending,
bearing and bolt loads at layer 2's load set.

| Output | Value |
|---|---|
| Forward module (4 strings, layer 1 state) | 3.545 kg, fits the well only as two layers of six rows |
| Tray hangers | 2 x 20 x 40 x 1.0 mm 6061-T6; tray 0.275 kg |
| Forward tray crash load | 565.45 N ultimate (new path) |
| Mount bolt margin (blade-out) | +1.19 (26E +0.99) |
| Motor winding, hot-field climb | 158.8 C against 150 C, held by a 79.2 A current limit costing 0.65 min |
| SDR sink | 0.115 kg in the duct; tray case 106.5 C on the +50 C ground soak against 85 C (design failure 5) |

**Limits.** Runs at 4 strings and 61.41 kg. The power amplifiers' heat cannot be sunk in the tray;
the design closes only with that heat in the mast pods (design failure 4).

**Where.** `fischer26ele_install.py`, `out/pages_fischer26ele_install.md`.

### 3.7 Thermal and environment (`env`)

**What it is.** The cold corner, the battery heaters, the hot day in the sun, and icing at the
lower station.

**How it works.** Lithium cells must stay above +5 C to deliver energy and below 60 C to stay safe.
At -40 C a heater film keeps them warm, at an energy cost. On a hot day the nose bay collects the
SDR unit's and converters' heat. At 1,000 m AGL the aircraft spends more time in cloud
temperatures where ice forms.

**How the package calculates it.** A lumped thermal network (main and forward modules as two
lumps) with the parent's convection correlations (Incropera and DeWitt: flat plate,
Churchill-Bernstein cylinder, Whitaker sphere, natural convection), radiation linearized at the
surface temperature; droplet collection by Finstad, Lozowski and Gates on every collector (wing,
tail, booms, masts, pods, DOM, nose) inside the FAR 25 Appendix C envelope, and the iced-airfoil
penalty band of Bragg, Broeren and Blumenthal.

| Output | Value |
|---|---|
| Heater energy per sortie (climb, station, descent) | 98.16 Wh |
| Ground power on the umbilical before launch | 476.33 W |
| Pack peak, hot sortie | 87.98 C against the cell's 60 C (if the amplifiers' heat is in the nose bay) |
| Icing exit time | 18.58 min; iced sortie 2.70 h |
| Pylon ice load | 80 g per pylon raises the flight ultimate to 45.4 N |
| Coldest cluster temperature | T_CLUSTER_MIN_C -46.5 C |

**Limits.** Not CFD, not an accretion code, not cell electrochemistry. The 20 min ice exposure is
ASSUMED. Runs at layer 1's state.

**Where.** `fischer26ele_env.py`, `out/pages_fischer26ele_env.md`.

### 3.8 Flight dynamics (`dyn`)

**What it is.** The aircraft as a rigid body: its inertia, its natural modes of motion, and how
it responds to disturbances.

**How it works.** A conventional aircraft has a short-period pitch mode, a slow phugoid
(speed-altitude exchange), a roll mode, a Dutch roll and a spiral mode. Moving mass from the nose
changes the inertia and the balance, so the modes move. A gimbal slewing on the wing pushes back
on the airframe with a reaction torque.

**How the package calculates it.** The inertia tensor is rolled up item by item from the mass
rows with the parent's element rules (wing strips, boom rods, plates, blocks). Linear stability
derivatives at cruise, at 1.2 Vs on station and at rail exit give the longitudinal and lateral
state matrices; their eigenvalues give the modes, graded against MIL-F-8785C Class I. The slew
torque is driven through the lateral plant in the time domain. Dryden turbulence gives the RMS
body rates.

| Output | Value |
|---|---|
| I_yy | 59.468 kg m² (R-DYN-LE-1 lists I_xx 57.43, I_yy 59.47, I_zz 115.24) |
| Short period damping | 0.769; CAP 1.966 1/(g s²) |
| Phugoid | unstable open loop at 1.2 Vs on station (zeta -0.0019); held by `fcs` |
| Spiral time to double | 5.716 s |
| Gimbal pair slew | 0.454 Nm yaw input, 0.61 arcmin heading open loop |
| Power-on trim step at rail exit | 2.51 deg against a 2 deg budget |
| Least servo torque margin | +0.045 (the 26E's servos, checked, not re-chosen) |

**Limits.** Not a 6-DOF, not flight-test validated. Runs at layer 1's state.

**Where.** `fischer26ele_dyn.py`, `out/pages_fischer26ele_dyn.md`.

### 3.9 Flight control (`fcs`)

**What it is.** The 26E's autopilot law (gains, notch filters, gain schedule), flown unchanged on
the 26E-LE's plants.

**How it works.** Inner rate loops damp the airframe; outer loops hold attitude, heading,
altitude and speed. Notch filters keep the loops from exciting the wing and tail bending modes.
Gains are scheduled with dynamic pressure.

**How the package calculates it.** `fcs26e.plant()` is rebuilt on `dyn`'s derivatives for every
CG fit and point; the parent's law is closed on them; broken-loop margins are checked against
MIL-F-9490D (6 dB / 45 deg rigid, -8 dB structural). Only the scheduled pitch gain may move, and
only as far as the structural criterion forces. Reversions (lost C2, GNSS loss, iced air data,
motor-out glide) are run with the parent's helpers.

| Output | Value |
|---|---|
| Worst rigid margins over 16 conditions | 48.0 deg / 7.96 dB: all met |
| Pitch structural peak as flown | -7.11 dB against -8 dB; re-tune x0.902 on the pitch scheduled gain |
| Notches | 6.99 Hz, width 2.57 Hz (wing); 5.39 Hz (tail heave) |
| Roll-rate loop crossover | 4.03 rad/s inside the 1.00 to 6.07 rad/s band |
| Lost C2, energy home | 470 Wh available against 333 Wh needed |
| GNSS-denied 15 min | dead-reckoning drift within 2,995 m (2-sigma) |

**Limits.** The roll law rests on the ground vibration test: before it, the same search admits
only 3.27 rad/s. A 1.5% gain loss removes the roll crossing.

**Where.** `fischer26ele_fcs.py`, `out/pages_fischer26ele_fcs.md`.

### 3.10 Aeroelasticity (`flutter`)

**What it is.** The interaction of the flexible wing and tail with the air: flutter, divergence,
aileron reversal, and fatigue.

**How it works.** Above a critical speed, bending and torsion can couple through the
aerodynamic forces and grow without bound (flutter). The requirement is that this speed sits at
least 1.2 x V_D. Repeated loads (launches, gusts) consume fatigue life.

**How the package calculates it.** The parent's beam finite elements (bending and torsion) give
the modes; Theodorsen unsteady aerodynamics with Jones' approximation to C(k), on strips, in a p-k
determinant iteration, gives the flutter speed. Divergence and roll effectiveness at the new
dynamic pressures; Miner's rule on stated S-N curves for fatigue.

| Output | Value |
|---|---|
| Requirement | 28.83 m/s EAS (1.2 x V_D) |
| Wing flutter speed | 210.6 m/s EAS (about +631%) |
| Tail on booms | 58.28 m/s EAS (+102%): the binding case |
| Divergence | 294 m/s EAS |
| Tip deflection at limit (masts-off fit) | 103.37 mm |
| Forward tray hanger life | 5.8e+04 sorties on an ASSUMED S-N |

**Limits.** The tail margin rests on a predicted boom-tube shear modulus; closure needs at least
3.85 GPa measured. No GVT.

**Where.** `fischer26ele_flutter.py`, `out/pages_fischer26ele_flutter.md`.

### 3.11 Electrical system and the aircraft's own C2 link (`sys`)

**What it is.** The power load by item, rail and flight phase; the nose bus; the harness; the
battery as a managed system; the aircraft's own command-and-control (C2) datalink and GNSS; the
functional hazard assessment; the requirements matrix.

**How it works.** The 12S pack feeds converters that make the rails each load needs. The nose bus
carries raw pack voltage to the SDR tray and converted power to the pylons and the DOM, each run
fused. The C2 link is a platform item (owner ruling 2026-10-06), not part of the RF payload. With
Starlink gone it is the aircraft's only link.

**How the package calculates it.** The parent's converter model, duty cycles, wire-gauge rules,
charger model, loop model and hazard rates, called at the 26E-LE's inputs.

| Output | Value |
|---|---|
| Station hotel at the pack, by mode | 94.4 W EMCON-0, 113.2 W EMCON-1, 158.1 W EMCON-2 (layer 1 124.5 W), 176.3 W EMCON-2 all six, 270.5 W EMCON-3 surge; cold corner EMCON-2 183.3 W; the mesh node's 17.4 W (8 W in EMCON-0) is in every row |
| Harness | 3.641 kg total; +1.994 kg added, 0.444 kg removed |
| Nose bus | raw 35.6 to 50.4 V at the tray; fuses 10 A tray, 5 A pylon, 2 A dorsal |
| Charge | 1.90 h at the cell limit (70 A); layer 1's 1.0 h turn-round is a pack swap |
| Aircraft links | 1 (26E: 2); loss of C2 1e-03 per flight hour; the mesh node is booked in `msh` |
| Catastrophic hazard sum | 2.4e-03 per flight hour against 1e-06 (design failure 2) |
| Roll-loop ceiling handed to `fcs` | 6.07 rad/s |

**Limits.** Runs at layer 1's 4 strings. The C2 link's budget lives in `sys` as a platform
calculation; this guide does not reproduce it. Not a certified safety assessment.

**Where.** `fischer26ele_sys.py`, `out/pages_fischer26ele_sys.md`.

### 3.12 The RF payload as a physical subsystem (`pay`, D7)

**What it is.** The SDR unit on its tray, two mast-gimbal pods on wing pylons, the DOM, their
cables and their hardware interlocks, seen only as the airframe sees them.

**What the package does NOT model.** The package does not model the payload's RF performance in
any form. It cites the integrator's figures by ledger key where a power or heat calculation needs
them, and tests the airframe's side of each interface. RF performance is the integrator's.

**How it works, physically.** The payload draws electrical power from the 12S bus that depends
on the operating mode (EMCON-0 to EMCON-3). The power that does not leave as radio energy becomes
heat, in the tray, in each pod and in the DOM. The pods hang on pylons and must keep their CG
inside a box so the wing pad's qualified moment is not exceeded. Interlocks are hardware lines
that cut the amplifier supply regardless of software.

**How the package calculates it.** Mass from class parts and geometry; power per mode decomposed
item by item and asserted to reproduce `pd.hotel_w(mode)` in every mode; heat as electrical input
minus the cited radiated part; cables by class mass per meter and bend radius.

| Output | Value |
|---|---|
| Payload mass | 4.600 kg (26E payload 6.92 kg) |
| SDR tray (core, enclosure, sink) | at most 1.265 kg, CG within 10 mm of x 0.200 m |
| Each mast-gimbal LRU / DOM | at most 0.593 kg / 0.332 kg |
| Harness delta (pay's own build-up) | 1.574 kg (`mass` awards the harness to `sys`) |
| Electrical input at the 12S bus | 74.2 W silent, 124.5 W EMCON-2, 230.2 W EMCON-3 (60 s) |
| Heat at EMCON-2 | 85.29 W, of which 17.8 W in the tray |
| Gimbal CG box | at most 121 mm below the pad, 243 mm fore/aft and sideways |
| Power protection | inrush at most 9.3 A; feed fuse 7 A, pylon fuses 5 A |
| Interlocks | TX inhibit on the launcher (weight-on-shoe plus crew key), amplifier over-temperature, pack under-voltage, EMCON-0 relay, gimbal stow before parachute deployment; each opens the amplifier contactor within 100 ms; total draw 0.95 W |
| Cabling | 7 coax runs, LMR-200 class, 4.95 mm, bend radius at least 25 mm |

**Limits.** Every class-part row waits for the integrator's measured mass, power and heat.

**Where.** `fischer26ele_pay.py`, `out/pages_fischer26ele_pay.md`.

### 3.13 Gimbal mounting base stability and turbulence (`stab`)

**What it is.** The airframe side of each pod's mount: a 16 mm spigot neck, an adapter plate
bolted with four bolts to a laminated pad on the wing, and the motion the pad sees in turbulent
air.

**How it works.** The pod on its base is a mass on a spring. If its first natural frequency
falls near the wing's first bending band (6.41 to 7.58 Hz), wing motion is amplified at the pod.
Keeping the base mode well above that band means the pod moves with the wing rather than
resonating. Stiffness comes from more plies in the plate and the pad.

**How the package calculates it.**

1. *Stiffness.* The compliance chain is neck, adapter plate, wing pad and bolts in series. Plate
   and pad are an in-house Kirchhoff plate finite element (Bogner-Fox-Schmit, full anisotropic D),
   validated on the textbook square-plate coefficients (0.01160 simply supported, 0.00560
   clamped) and within 2% of an independent fine-mesh FE.
2. *Modes.* The pod's six degrees of freedom on that flexibility solve a generalized
   eigenproblem at three elevations (stowed, working, nadir); the pad simply supported gives the
   floor, clamped the ceiling.
3. *Rule.* The floor must clear 2.0 x the wing band top (15.16 Hz) with a 1.10 adoption factor:
   16.68 Hz. The lightest ply pair that clears it is adopted.
4. *Turbulence.* Gusts drive the airframe through the closed `fcs` loops (so it moves as flown),
   plus the wing's first bending mode driven by a quasi-steady strip gust and lever-armed to the
   pad; the two add in quadrature. The governing spectrum is **von Karman**, scale length
   L = 2,500 ft, as MIL-F-8785C para 3.7.1 asks where structural analyses are made. The vertical
   gust spectrum is sigma² (L/(pi V)) [1 + 8/3 (1.339 L omega/V)²] / [1 + (1.339 L omega/V)²]^(11/6).
   Intensities are MIL-F-8785C Fig. 7 sigmas at 1,000 m AGL: light 2.220, moderate 3.159, severe
   6.624 m/s. Dryden (L = 1,750 ft) is kept as a comparison column; a Sears attenuation is the
   lower bracket only.

| Output | Value |
|---|---|
| Adopted base | 12 adapter-plate plies and 8 wing-pad plies per pylon, pad co-laid in one cure (R-STAB-LE-7) |
| Base first mode | floor 19.607 Hz, nominal 20.576 Hz, ceiling 24.418 Hz; floor / wing band top 2.59 |
| Transmissibility at the wing band top | 1.176 (1 / abs(1 - r²), undamped) |
| Added mass, cost | +92.7 g for both pylons; EUR 13 to 22 per aircraft |
| Skin credit (not taken) | 22.422 Hz (+14.4%), kept as a reserve |
| Bonded instead of co-laid, zero shear | 12.783 Hz: fails |
| Handover ceiling for the integrator's loop | 3.921 Hz (floor / 5, ratio ASSUMED) |

Base-motion table at the pad (RMS, governing von Karman; from `out/26ele_base_motion_spec.csv`):

| Channel | Light | Moderate | Severe | Governing point |
|---|---:|---:|---:|---|
| Roll rate, deg/s | 3.01 | 4.29 | 8.99 | design cruise |
| Pitch rate, deg/s | 1.36 | 1.93 | 4.06 | design cruise |
| Yaw rate, deg/s | 4.21 | 5.99 | 12.56 | 1.2 Vs, station |
| Roll acceleration, rad/s² | 1.94 | 2.76 | 5.78 | design cruise |
| Vertical acceleration, m/s² | 2.07 | 2.95 | 6.19 | design cruise |
| Lateral acceleration, m/s² | 0.36 | 0.51 | 1.06 | 1.2 Vs, station |
| Longitudinal acceleration, m/s² | 0.18 | 0.25 | 0.52 | 1.2 Vs, station |

**Limits.** Nothing measured. SHEAR_KD 0.95 ASSUMED. The FE is a lower bound (no bolt preload, no
plate-pad contact) but omits wing-box flexibility under the pad. The Fig. 7 altitude datum is
taken as AGL. Accelerations are inertial, not specific force. Not covered: propeller orders,
motor and ESC vibration, launch and landing shock, discrete gusts, orbit rates. R-STAB-LE-6
(propeller 1P inside the 20% guard at cold cruise) is deferred to prototype tuning.

**Where.** `fischer26ele_stab.py`, `out/pages_fischer26ele_stab.md`,
`out/26ele_base_motion_spec.csv`.

### 3.14 Launch and ground operations (`ops`)

**What it is.** The pneumatic launcher, the stand-off sortie, the three-up rotation, charging,
the recovery field and the ground hazards.

**How it works.** A reservoir pushes a piston along a 3.0 m stroke; the aircraft must leave at
1.2 Vs without exceeding 6.0 g on the carriage. Thinner, hotter air raises the needed exit speed,
so a density-altitude ceiling follows. Three aircraft on station need more airframes and packs
in rotation.

**How the package calculates it.** The parent's launch, charge, descent and turnaround functions
at the composed MTOW (`ops.MTOW_COMPOSED`) and the composed pack.

| Output | Value |
|---|---|
| Launcher at the corner (1,500 m, ISA+35) | 7.017 bar(g), peak 5.988 g, margin 0.012 g (used up by a 0.02 m/s tailwind) |
| Density-altitude ceiling | 2,710 m standard, 2,697 m on a +35 K day |
| Station time per sortie | 3.328 h |
| Dead-stick glide from station | 16.2 km still air |
| Rotation (option A2, 20 min turn) | 6 airframes, 9 pack sets, 6 chargers, 68 L fuel and 27 crew per 24 h, 22.8 sorties a day |
| Recovery field | 360 m, deployment 290 m AGL |
| Battery hazard | full set 23.22 MJ over 350 s; the forward module vents 346 L of gas into a compartment of at most 21 L |

**Limits.** Climb and descent energies are layer 1's at 61.41 kg. The shoe sees 5,521 N ultimate
at the corner against layer 2's 5,303 N. `ops` says 6 airframes; `mass` says 5 (X-11).

**Where.** `fischer26ele_ops.py`, `out/pages_fischer26ele_ops.md`.

### 3.15 Recovery and landing (`rec`)

**What it is.** A cross canopy deployed from a dorsal bay, reefed in three stages, and a belly
airbag that absorbs the landing.

**How it works.** Reefing limits the opening shock by opening the canopy in steps. The airbag
vents as it is crushed, turning sink speed into a controlled stroke. Before deployment the
gimbals must stow aft so a pod is not driven into the ground.

**How the package calculates it.** The parent's canopy area, reefing schedule, staged opening
integration, airbag impact model (one degree of freedom, vertical) and footprint, at the 26E-LE's
mass, solved as a fixed point (the canopy's mass is part of what it lowers; Knacke methods).
Rolled-touchdown statistics use a Rayleigh surface wind and an isotropic gust (stated assumptions).

| Output | Value |
|---|---|
| Recovery system | 6.915 kg at its own 61.295 kg; 6.963 kg re-converged in `mass` |
| Canopy S_o | 60.599 m² |
| Upset deployment floor | 413 m AGL; nominal deployment 290 m AGL |
| Airbag | 430 mm high, 0.773 kg |
| Mast-pod ground strike | 5.39 deg roll at the bottom of the stroke; strike probability 0.2731 per landing |
| Fuse band | holds to 45.45 N, releases by 80.2 N (X-16b PASS) |
| Gimbal stow | within 1.30 s, started at upset detection |

**Limits.** No drop test. The reefed drag-area law has no published source. Hang attitude window
-9.0 to -3.4 deg nose-up (R-rec-LE-11).

**Where.** `fischer26ele_rec.py`, `out/pages_fischer26ele_rec.md`.

### 3.16 Signatures (`sig`)

**What it is.** How the aircraft appears to radar, infrared sensors, the ear and the eye, from
passive physics only.

**How it works.** Removing the Starlink flat plate removed the 26E's largest specular radar
return. Flying lower shortens every slant range, so the aircraft is louder on the ground.

**How the package calculates it.** The parent's facet physical optics with an exact Mie sphere
(radar), Planck band radiance through a grey atmosphere (infrared), Gutin propeller tones with
ISO 9613-1 absorption (acoustic), and Koschmieder contrast (visual), on the 26E-LE's loft, heat
sources, propeller point and altitude.

| Output | Value |
|---|---|
| Worst ground RCS, X band | 5.946 m² |
| Acoustic margin overhead at night | -4.6 dB at 1,000 m |
| Altitude for inaudibility overhead | 696 m AGL computed floor |

**Limits.** Every detection range is a physics scale for a stated generic sensor class. The
payload's own emissions are not modeled (D7). Physical optics is not valid at L band for most
parts. All five requirements need a measurement.

**Where.** `fischer26ele_sig.py`, `out/pages_fischer26ele_sig.md`.

### 3.17 Manufacturing (`mfg`)

**What it is.** The production package for a third-party shop: what is common, modified, deleted
or new; the BOM; tooling; hours; tolerance stacks; the acceptance test plan (ATP); the handover.

**How the package calculates it.** The parent's drawing tree, BOM, tooling, part hours, ATP and
Wright learning curves, called and classified. The BOM mass is wired to the composed statement.

| Output | Value |
|---|---|
| BOM mass | 62.688 kg, equal to `mass` row for row |
| Drawings / BOM lines / ATP lines | 116 / 92 / 91 |
| Cells | 252 (forward module line 26ELE-551, 36 cells) |
| Avionics group | 20 lines, 5.603 kg, EUR 7,081 to 17,556; the mesh node, whips and harness are lines 26ELE-787, 788 and 789 |
| First unit | EUR 33,516 / 51,285 / 69,055 (lo / mid / hi); the node's price is ASSUMED (USD 3,000 to 9,000, quote only, ITAR) and is why cost rose |
| Lot of 10, average | EUR 27,237 / 42,392 / 57,547 |
| Tooling NRE | EUR 8,291 to 24,054 |

**Limits.** No quotation, no CAD. Payload LRUs are integrator-furnished: interface and mass only,
no price. The mesh node is priced as an assumption. ATP line PAY-20 cannot pass in still air (106.5 C) and passes on paper only with a ground-support fan of 1.0 m/s on the duct inlet (80 C; design failure 5, conditional).

**Where.** `fischer26ele_mfg.py`, `out/pages_fischer26ele_mfg.md`, `26ELE-MANUFACTURER-HANDOVER.md`.

---

### 3.18 Fleet identification set (`idn`)

**What it is.** The physical, electrical and thermal booking of the identification set (the SWEUKR
IFF beacon) that every Fischer 26 family aircraft carries, and on the 26E-LE the receive side that consumes the
friendly picture. Added in rev 8 from the 2026-10-06 handover.

**How the package calculates it.** Mass part by part (vendor-cited module masses, everything else
assumed), harness runs from the placement table with the AWG formula, the Semtech LoRa time-on-air
formula (reproduces the IFF package's 226.3 ms at SF9/125 kHz, 30 B), mean and burst load at the
12 V rail, lumped heat per site with a hot and a cold bound. Three radios on three separated sites
(forward crown, starboard boom top, port boom top), one band per site, whips through dielectric
grommets in the carbon skin. The 433 MHz module sits in the main bay because the nose bay's hot-day
air is above the module's class limit.

| Output | Value |
|---|---|
| Set mass | 179.7 g (hardware 84.5 g, harness 95.2 g); the handover estimated 100 to 150 g |
| Mean load | 1.36 W at the 12 V rail, beacon on in every EMCON mode |
| Burst | 7.6 W for 226 ms when both sub-GHz radios key together, every 2 s (11.3% duty) |
| Site separation | smallest 1.63 m between sites, 1.01 m to any pylon or the dome, 0.73 m to the platform's C2 and GNSS antennas |
| Tail heave mode | -0.88% (-0.047 Hz), inside the notch half-band |
| Open or not met | R-IDN-6 hot margin OPEN (bench soak). R-IDN-7 cold margin MET with two 0.5 W film heaters (26ELE-786); R-IDN-8 line clearance and R-IDN-9 C2/GNSS clearance MET by geometry only |

**Limits.** D7 holds: no pattern, isolation, link budget or reach is computed. E22 temperature limits
and receive current are the vendor's cited figures. The IFF firmware has never been compiled with a real
ESP-IDF. Decisions the module cannot take (beacon in EMCON-0, shared against separate receive set,
common-mode blind window, one ESP32-C3 holding all keys) are listed in the page and in
`26ELE-HANDOVER-2026-10-06-RESPONSE.md`.

**Where.** `fischer26ele_idn.py`, `out/pages_fischer26ele_idn.md`, `briefs/BRIEF-idn.md`,
`26ELE-HANDOVER-2026-10-06-RESPONSE.md`.

---

### 3.19 Mesh node and MAVLink 2 interface (`msh`)

**What it is.** The physical, electrical and thermal booking of the Silvus StreamCaster MANET
node through which every Fischer 26 family aircraft talks to the others and to the ground mesh, its
two whips, and the MAVLink 2 interface that rides on it. Added in rev 10 from the owner's
2026-10-07 instruction (page F.LE-MSH, requirements R-MSH-1 to R-MSH-12).

**Why it exists.** Before rev 10 the package had no mesh node: the 26E-LE carried only its own 915
MHz link (`sys.C2_LINK`). The node is a platform item like the identification set. It books mass,
hotel power, heat and station time, and it changes the string closure (section 3.4).

**How the package calculates it.** Mass part by part (the node and its mount estimated, harness
runs from the placement table with the AWG formula); the 12 V draw from the vendor's floor and
ceiling with the booked mean ASSUMED half way; station time from layer 1's mission function (14.1 s
per watt); case temperature from a lumped network at a bracket-coupled and a still-air coefficient,
against the +85 C limit of the standard SC4400E (2026 datasheet revision); the MAVLink 2 stream message
by message with the 13-byte signature on every frame. Two quarter-wave whips stand on the boom tops
at the first station that clears the dome, pylon, identification and C2/GNSS clearance rules.

| Output | Value |
|---|---|
| Set mass | 452.2 g (hardware 338.0 g, runs 114.2 g): node 258 g (standard single-band SC4400E), mount 40 g, two whips with brackets 20 g each, two coax runs 42.5 g each, 12 V feed 14.4 g, Ethernet to the SDR core 14.8 g; variant ruled 2026-10-07: standard single-band SC4400E, 258 g, -40 to +85 C, 9-20 V (the 2021 sheet's 1,134 g and +65 C is superseded, not a current standard variant); dual band would be 288 g (+30 g), not booked; R-MSH-11 MET, the purchase order names the SKU and Silvus confirms |
| Placement | node in the main bay on the avionics tray (x 0.89 m); whips on the boom tops at x 2.21 m, y +/-0.82 m, 0.250 m long (0.25 m at 300 MHz), 1.63 m apart |
| Power at the 12 V rail | 8.0 W receive-only in EMCON-0 (transmit inhibited); 17.4 W booked mean where transmit is permitted (mean position ASSUMED); 26.7 W ceiling at a 2 W setting |
| Station time | 14.1 s per watt of hotel; the node costs about 245 s (floor alone 113 s) |
| Heat, hot flight, mean draw | case 78 C at the bracket-coupled coefficient (+7 K to 85 C), 124 C in still air (-39 K) (R-MSH-8 OPEN, bench) |
| Heat, hot ground soak (67.1 C air) | transmit inhibited 82 C (+3 K); at the mean draw 98 C (-13 K). Rule: on the ground the node is powered only with transmit inhibited and the ground-support fan on the bay inlet (the same fan as PAY-20); mean-draw operation on the ground is not permitted. The bench measures the case with the fan (R-MSH-9 OPEN, bench) |
| Cold | bay air -46.5 C at switch-on is 6.5 K below the node's -40 C limit; on the floor draw the case then holds -31.4 C. Ruled: ground pre-warm, no heater, no added mass; the node stays off until the avionics tray air is at or above -35 C on a ground probe (5 K above the -40 C limit, margin ASSUMED); a launch-queue line goes in the ATP and the ops checklist and a bench cold soak proves it; a thermostat film heater is the fallback if the soak fails (R-MSH-10 BOOKED) |
| MAVLink 2 signed stream | 16.4 kbit/s (own 12.4 plus 8 peers re-published as ADSB_VEHICLE 4.0); signing adds 3.8 kbit/s; 2.2% of a 921,600 baud flight-controller-to-core serial link |
| Link ids | 0 mesh (primary), 1 the aircraft's own 915 MHz direct link (`sys.C2_LINK`, independent fallback), 2 USB maintenance |
| Loss timers | MESH_LOSS_TIMEOUT 5 s, BOTH_LOSS_TIMEOUT 45 s, both ASSUMED |
| System and component ids | proposal: relay 1-19, 26E 20-39, 26E-LE 40-59, ground 250-255; autopilot 1, SDR core router 191, UDP bridge 240, mesh node as radio 68 |
| Requirements | 2 BOOKED (R-MSH-1, R-MSH-10), 8 MET (R-MSH-2 to 7, 11, 12: geometry, voltage drop, serial link, variant), 2 OPEN (R-MSH-8, R-MSH-9, both bench) |
| Audit | X-38 (node mass: `msh` against `mass` and the `mfg` rows 26ELE-787 to 789) and X-39 (node load: `msh` against `sys`) PASS |

**Limits.** D7 holds: no range, link budget, antenna gain or pattern is computed. The encyclopedia's
range and throughput figures are quoted claims only (MANET 40 Mbps, under 45 ms, reconvergence 5 to
30 s, from Silvus published data; the first chapter read quoted a 2 Mbps MANET, so the encyclopedia
disagrees with itself). Both of its chapters (Sten 26 control, LTE mesh C2) are now read; neither
gives MAVLink routing, system ids or signing detail, so the identifier plan stays a PROPOSAL.
Signing is mandatory: 13-byte signature, 32-byte key; the router accepts nothing unsigned from the
mesh. Reference code for that router now exists (`toolkit/mesh_router_ref.py`, pure Python on
pymavlink 2.4.50, with 11 passing tests in `toolkit/test_mesh_router_ref.py`, and a pure Python loopback simulation of the router logic only (`toolkit/mesh_sim.py`: no radio, no mesh timing model, no range or rate figures, D7)): MAVLink 2 parse,
signature check, replay window, whitelist per source class, peer commands never forwarded, rate
limits, peer position re-published as ADSB_VEHICLE, MESH_LOSS and BOTH_LOSS supervision. It is
reference only: not compiled for the aircraft, not run in SITL, not on the SDR core, not on a bench,
no key provisioning. The stock mavlink-router lacks all of this; the Ukrainian side ports and proves
it. It is not part of the 18-module build and is not scanned by the build or the tests. The 26E-LE
carries no Starlink, and the Sten 26 chapter confirms it is deliberately Starlink-independent with a
wideband link: beyond the nearest relay only the 915 MHz link remains. LTE is not added (ruled): the
encyclopedia's link order is MANET, LTE (Quectel RM500Q-GL, EUR 125 per drone plus EUR 10 per month,
no mass or power given), host-nation LTE, then terrain-following GNSS; AES-256 covers the MANET only
and the LTE transport is unencrypted unless a VPN is layered on it; the 26E-LE keeps its own 915 MHz
link as the independent fallback. Engineering flag: the quoted 5 to 30 s reconvergence (a CITED claim, D7, nothing derived) puts
MESH_LOSS_TIMEOUT 5 s at the bottom of that span (a reconvergence can move the downlink to link 1 and
back; harmless). BOTH_LOSS_TIMEOUT 45 s (FS_LONG_TIMEOUT 45) is the top of that span plus 50 percent
(ASSUMED, owner ruling 2026-10-07), so a reconvergence with the 915 MHz link also out does not trip
the long failsafe. Cost: at the 17.90 m/s station cruise (ops page) the failsafe acts 15 s later, 806 m of flight instead of 537 m after the last heartbeat. The owner still replaces both after a bench
measurement. Ruled: the node variant and the cold start.
Decisions the module cannot take: whether a silent aircraft (EMCON-0) leaves the mesh or keeps
relaying, and the mean draw, which the owner replaces with a bench measurement.

**Where.** `fischer26ele_msh.py`, `gen_26ele_msh_page.py`, `out/pages_fischer26ele_msh.md`.

---

## 4. How the design is verified

| Gate | Command | Last logged result | What it proves | What it does not prove |
|---|---|---|---|---|
| Manifest | `sha256sum -c FROZEN-26E-MANIFEST.txt` | 17 of 17 match | The frozen 26E files are byte-identical to the pinned set | That the 26E itself is right |
| Build | `python3 build_all.py` | 40 steps OK; 20 modules, `selfcheck()` PASS; 20 pages written | Every module runs deterministically, its internal identities hold, and every page is generated from code | That two modules agree with each other |
| Tests | `python3 test_26ele.py` | 64 tests OK | Package structure, frozen parent, consistency rules, the D7 scope scan, the license notice | Physical correctness of any model |
| Claims | `python3 provable_claims.py --check` | 120 of 120 verified | Headline numbers recompute by a second route | That the inputs are right |
| Audit | `python3 audit_crosscheck.py` | 42 checks: 16 PASS, 26 FAIL, plus 7 literal shadows; 33 live contradictions; exit 0 (new X-38 and X-39, the mesh node's mass and load, PASS) | Where modules disagree on the same quantity, listed and adjudicated in `26ELE-CROSS-AUDIT.md` (22 adjudicated, 3 requirements, 1 open design failure) | Which side is right; a FAIL is information, not a build failure |

None of the gates is a measurement. Each requirement (R-...-LE-n) with an acceptance number is
the test that will verify the physical aircraft.

---

## 5. Known limits and open items

Read from `26ELE-COMPLETION-STATUS.md`, `26ELE-BUILD-STATE.md` section 6 and
`26ELE-DESIGN-REPORT.md` section 4.

| Item | State |
|---|---|
| Identification set (`idn`) | Hot margin OPEN (R-IDN-6, bench soak); cold margin, line clearance and C2/GNSS clearance MET on paper (R-IDN-7, 8, 9), geometry and heater only; the beacon in EMCON-0, the fail-closed gate, stale-vouch handling and FRIENDLY_GUARD_DEG need owner decisions (`26ELE-HANDOVER-2026-10-06-RESPONSE.md`) |
| Station-time floor and its growth gate (R-mass-LE-5, R-mass-LE-9) | NOT MET: 3.376 h against 3.42 h (-157 s, about 1.3%), gate -0.538 kg. The mesh node moves the station-time count to 4 strings (63.657 kg), which breaks the launcher ceiling by 0.845 kg; rev 10 adopts the most strings the launcher accepts (3). The owner confirmed this fallback on 2026-10-07; the NOT MET is an accepted deviation (the alternatives, a ceiling raised by 0.85 kg, mass taken out elsewhere, a node draw cut or a lower floor, are not taken) |
| Mass match to the 26E (R-mass-LE-4) | NOT MET, owner-accepted deviation: +1.116 kg over the 26E's 61.573 kg; the 26E's qualified load cases must be re-qualified at 62.688 kg |
| Mesh node (`msh`) | 2 BOOKED, 8 MET, 2 OPEN. R-MSH-8 hot flight OPEN, bench (case 78 C, +7 K to the 85 C limit); R-MSH-9 hot ground soak OPEN, bench (transmit inhibited and the ground fan; 82 C, +3 K); R-MSH-10 cold start BOOKED (ground pre-warm, tray air at or above -35 C, no heater, no mass; a bench cold soak proves it); R-MSH-11 variant MET (standard single-band SC4400E, 258 g, +85 C; the purchase order names the SKU and Silvus confirms); LTE ruled not added; Starlink none (confirmed); EMCON-0 and the mesh remains an owner decision; router reference code only (`toolkit/mesh_router_ref.py`); D7 |
| Pad co-laid in one cure (R-STAB-LE-7) | Needs the manufacturer's acceptance; a zero-shear bond gives 12.78 Hz and breaks the 16.68 Hz floor and the 15.16 Hz line |
| Nose vent (audit X-25, design failure 8) | `ops` requires 8.77 cm² (at least 9 cm² in R-ops-LE-10); `lam` now proposes a latched relief flap of 12 cm² (R-LAM-LE-9), sealed in flight, so X-25 passes on paper. X-25b FAILS: the panel limit 212 Pa equals the outward suction on the belly band at V_D (0.60 x q, q 353 Pa), so a belly flap has no opening window; with +/-20 % opening scatter (ASSUMED) the nominal opening pressure is at most 177 Pa and the site may see at most 0.40 x q, chosen by the structural lead from a measured Cp. Flap mass about 8 g, ESTIMATED, not booked. The closure panel is unchanged: sealed and flush. The only audit item dispositioned as an open design failure (now: the flap site) |
| Layer-3 re-runs at 3 strings | `install`, `prop`, `loft`, `lam`, `sd`, `env`, `sys` still at layer 1's state |
| Design failures still open | 1 C2 co-band coexistence (now two links); 2 catastrophic hazard rate; 3 the parent's roll-rate crossover rule (21.87 rad/s asked, 6.07 allowed); 4 amplifier heat in the nose bay; 5 tray at +50 C against ATP PAY-20 (passes only with a 1.0 m/s ground-support fan); 7 crosswind 3.48 m/s against 8; 8 nose vent (flap site). Failure 6 (fuse floor) is closed in the derivative |
| Other open items | pitch structural peak (-7.11 dB, re-tune x0.902); power-on trim step 2.51 deg against 2; forward tray at the 250 mm arm (re-run); winding 158.8 C against 150 C; gimbal stow 1.30 s; fleet 6 against 5; shoe 5,521 N against 5,303 N |

ASSUMED values that carry results:

| Value | Where it matters |
|---|---|
| SHEAR_KD 0.95 | `stab` base-mode floor |
| Gimbal handover ratio 5x (owner-accepted for prototype tuning) | `stab` handover 3.92 Hz |
| 20 min ice exposure | the 1.06 margin of the fuse's 48.3 N floor over 45.4 N |
| Adhesive 0.70 GPa / 0.20 mm | `stab` bonded-pad bracket |
| S-N curve of the tray hanger | `flutter` 5.8e+04 sorties |
| Fig. 7 altitude read as AGL | `stab` sigmas |
| EUR/USD 1.1225 (2026-10-02) | `mfg` prices |
| Every class-part row of the payload | `pay`, `mass` |
| Mesh node mean draw 17.4 W (half way between the 8 W floor and the 26.7 W ceiling) | `msh`, `sys` hotel, station time |
| MESH_LOSS_TIMEOUT 5 s, BOTH_LOSS_TIMEOUT 45 s | `msh` |
| Mesh node price USD 3,000 to 9,000 | `mfg` cost |

Nothing in the package has been measured: no cell, coupon, part on a scale, shaker, drop or
flight.

---

# ЧАСТИНА 2: УКРАЇНСЬКОЮ

# Як працює Fischer 26E-LE і як цей пакет його моделює

Цей посібник пояснює літальний апарат, кожну його підсистему і те, як виконуваний пакет у цьому
каталозі розраховує кожну з них. Нумерація розділів і таблиці ті самі, що й у Частині 1.

Кожне число нижче взято з пакета: зі згенерованих сторінок `out/pages_fischer26ele_<tag>.md`,
документаційних рядків модулів, `out/26ele_base_motion_spec.csv`, `26ELE-DESIGN-REPORT.md`,
`26ELE-COMPLETION-STATUS.md`, `26ELE-BUILD-STATE.md` і `26ELE-CROSS-AUDIT.md`. Числа подано в
нотації пакета (десяткова крапка, кома між тисячами), щоб їх можна було прямо звірити з виводом
модулів. Якщо модуль працював на старішому стані літального апарата, ніж прийнятий, це зазначено.
Якщо число тут розходиться з виводом модуля, правий модуль: запустіть його.

Правило обсягу D7 діє для цього посібника так само, як для пакета. Радіочастотне (РЧ) корисне
навантаження розглядається лише як фізична підсистема (маса, живлення, тепло, кріплення,
кабелі, блокування). Тут ніде не описано, як корисне навантаження працює як радіосистема, і пакет
цього не моделює.

---

## 1. Літальний апарат на одній сторінці

### 1.1 Завдання

26E-LE є безпілотним літальним апаратом з електричною силовою установкою на акумуляторах, що
барражує в зоні патрулювання на висоті **1,000 м над рівнем землі (AGL), за 3-5 км від лінії
фронту (FLOT)**. Розрахунковий майданчик розташований на висоті 500 м, тож
зона патрулювання лежить на 1,500 м над рівнем моря (`pd`, `ops`). Апарат стартує з пневматичної
напрямної приблизно за 8 км позаду зони (11-13 км від FLOT, сторінка `ops`), набирає висоту,
виходить у зону, тримає віраж барражування в смузі 2 км і повертається для посадки на парашуті з
надувною посадковою подушкою. Розрахунковий випадок для парку: три апарати в зоні цілодобово
(ротація `ops`, парк `mass`).

### 1.2 Компонування

Планер є замороженим планером Fischer 26E (рішення D5 щодо зовнішніх обводів):

| Елемент | Значення | Джерело |
|---|---|---|
| Схема | високоплан на центральній гондолі, дві хвостові балки, горизонтальне оперення між балками, два кілі на кінцях балок, штовхальний гвинт у хвості гондоли | сторінка батьківського `pd`, розділ 3 |
| Крило | 4.450 м², розмах 6.671 м, видовження 10.0, профіль SD7062, коренева/кінцева хорда 0.861/0.473 м | батьківський `pd` |
| Гондола | довжина 2.76 м, діаметр 0.265 м | батьківський `pd` |
| Горизонтальне оперення | 0.593 м², плече 2.057 м; кілі 2 x 0.289 м² | батьківський `pd` |
| Силова установка | один двигун (R-PD-MOTOR, 1.32x потужності T-Motor U11), складаний трилопатевий штовхальний гвинт 32 x 28.8 дюйма, шина 12S | батьківський `pd`, `prop` |
| Старт | пневматична катапульта з напрямною, хід 3.00 м, діаметр циліндра 0.2 м, пікове перевантаження не більше 6.0 g | `ops` |
| Посадка | хрестоподібний купол з трьома ступенями рифлення, посадка на черевну надувну подушку | `rec` |

Примітка: це не "літаюче крило". Це класичний високоплан двобалкової схеми зі штовхальним
гвинтом.

### 1.3 Що змінилося порівняно з Fischer 26E

| Знято | Додано |
|---|---|
| турель з охолоджуваною MWIR-камерою (куля під носом) | блок SDR на лотку в колишній ніші турелі |
| термінал Starlink Mini з обтічником | дві гондоли щогл на кардановому підвісі на пілонах крила і одна дорсальна антена (DOM) |
| | панель закриття ніші турелі, врівень з черевом |
| | передній акумуляторний модуль (3 гілки 12S) у звільненому носі, для відновлення центрування і додаткової енергії |
| | коаксіальні та CAN-лінії корисного навантаження, носова шина живлення, апаратні блокування |
| | вузол mesh-мережі Silvus StreamCaster з двома антенами-штирями на верхах балок і інтерфейс MAVLink 2 (`msh`, ред. 10) |

Зона патрулювання також опустилася з 3,200 м AGL у 26E до 1,000 м AGL. З 74 креслень 26E 49
лишаються без змін, 21 перевипущено з новим індексом, 4 скасовано; 46 креслень нові; 89% маси
апарата становлять спільні або модифіковані деталі (`mfg`).

### 1.4 Ключові показники (зведена масова відомість, `fischer26ele_mass.py`)

| Величина | Значення |
|---|---|
| Максимальна злітна маса (MTOW) | **62.688 кг** (+1.116 кг понад 61.573 кг у 26E, відхилення прийняте власником) |
| Акумулятор | **12S21P**, 252 елементи: основний модуль 12S18P плюс 3 передні гілки; **4,935 Вт·год корисної енергії** |
| Час у зоні з урахуванням балансування | **3.38 год** (3.376 год, на 157 с менше мінімуму 3.42 год: R-mass-LE-5 НЕ ВИКОНАНО); `ops` планує 3.328 год на виліт після зворотного переходу |
| Запас катапульти | **+0.123 кг** до межі 62.812 кг; пікове перевантаження в кутовій точці 5.988 g проти 6.0 g |
| Задній запас статичної стійкості | **0.1402 САХ** (14.02%) |
| Перша власна частота основи пілона, нижня межа | **19.607 Гц** (номінал 20.576, верхня межа 24.418) з 12 шарами перехідної плити і 8 шарами накладки крила на пілон |
| Резерв зростання маси за часом у зоні | -0.538 кг (R-mass-LE-9 НЕ ВИКОНАНО) |
| Статус | ескізний проєкт, TRL 2; нічого не виготовлено, не зважено, не облітано |

---

## 2. Шарова архітектура і шлях числа

### 2.1 Шари

| Шар | Файли | Роль |
|---|---|---|
| 0 | `fischer26e_*.py` | Заморожений 26E: геометрія, фізичні функції, власні розрахунки шару 3. Зафіксований хешами SHA-256 у `FROZEN-26E-MANIFEST.txt` (17 записів). Ніколи не редагується. |
| 1 | `fischer26ele_pd.py` | Ескізне проєктування: заміна корисного навантаження, бортове енергоспоживання за режимами EMCON, маса і центрування, замикання центрування (передні гілки), профіль польоту, випадок старту, парк. Замкнено на 4 гілках, 61.412 кг, 3.92 год. **Заморожений і замінений модулем `mass`.** |
| 2 | `fischer26ele_sd.py` | Міцність і динаміка: діаграма V-n, заморожене крило під новими навантаженнями, нові з'єднання, балансування, керованість, розрахунок парашутної системи, вимоги аеропружності. Також заморожений на стані шару 1. |
| 3 | 18 модулів: `pay`, `prop`, `install`, `dyn`, `flutter`, `lam`, `loft`, `sys`, `env`, `rec`, `ops`, `sig`, `fcs`, `mass`, `mfg`, `stab`, `idn`, `msh` | По одному на дисципліну. Кожен імпортує батьківський модуль шару 3 і ВИКЛИКАЄ його функції з числами 26E-LE, а потім будує те, що додає заміна. |

Структуру тримають три правила:

1. **Імпортувати, ніколи не передруковувати.** Похідний модуль читає число батьківського пакета,
   шару 1 або шару 2 за іменем. Коли батьківська функція всередині зв'язує константу 26E, модуль
   відтворює найменшу обгортку з власних допоміжних функцій батька і доводить, що вона дає
   батьківський результат на батьківських вхідних даних ("PARENT-API FINDING", перевіряється в
   `selfcheck()`).
2. **Маса є арбітром.** Кілька модулів шару 3 переоцінюють ті самі кілограми. `mass` розбиває
   кожен рядок шару 1 на деталі, присуджує кожну деталь рівно одному власнику з обґрунтуванням і
   публікує зведену відомість, яка визначає апарат.
3. **Перехресні перевірки є окремими програмами.** `audit_crosscheck.py` порівнює ту саму
   величину між модулями; `provable_claims.py` перераховує ключові твердження другим шляхом;
   `test_26ele.py` перевіряє структуру, обсяг і ліцензію.

### 2.2 Схема

```
  Шар 0   fischer26e_*.py  (заморожений 26E, хеші SHA-256)
               |  імпортується і викликається, не редагується
               v
  Шар 1   fischer26ele_pd.py   заміна, маса і центрування, політ, старт  (4 гілки, 61.412 кг)
               |
               v
  Шар 2   fischer26ele_sd.py   V-n, крило під навантаженнями, з'єднання, балансування
               |
               v
  Шар 3   pay  prop  install  dyn  flutter  lam  loft  sys
          env  rec   ops      sig  fcs      stab  idn  msh
               |  кожен переоцінює частину масових рядків шару 1
               v
          fischer26ele_mass.py  один власник на деталь -> зведена відомість
               |                (62.688 кг, 3 гілки, 3.38 год)
               +--> mfg  (специфікація BOM дорівнює відомості рядок у рядок)
               +--> ops  (катапульта, виліт, посадка при зведеній MTOW)

  Перевірки:   sha256sum (маніфест)   build_all.py (самоперевірки)
               test_26ele.py          provable_claims.py   audit_crosscheck.py
```

### 2.3 Шлях одного числа: джгут корисного навантаження

1. Шар 1 (`pd`) враховує коаксіальні лінії корисного навантаження як 0.450 кг з позначкою ASSUMED
   (6 ліній).
2. `pay` будує власну різницю джгута, 1.574 кг; `sys` будує джгут лінія за лінією за перерізом і
   довжиною: додано 1.994 кг, заміна прибирає 0.444 кг.
3. `mass` присуджує джгут модулю `sys` один раз (аудит показує три значення як X-1); чистий вплив
   на зведену відомість становить +1.100 кг відносно шару 1.
4. `mfg` записує ті самі кілограми в специфікацію BOM, а R-mass-LE-7 вимагає зважити виготовлений
   джгут з точністю 5% від 1.994 кг.

Час у зоні проходить той самий шлях. `mass` повторно розраховує профіль польоту шару 1 при
зведеній масі, додаючи вплив модулів по одному:

| Ланцюжок | Час у зоні, год | Що додано |
|---|---:|---|
| L1 | 3.6117 | `pd.mission`, енергоспоживання `pd` |
| ETA | 3.6366 | ККД гвинта з `prop` |
| HOTEL | 3.5200 | енергоспоживання `sys`, 158.1 Вт (враховує вузол mesh-мережі, `msh`) |
| FULL | 3.5008 | ланцюжок BEMT, двигун, ESC і акумулятор з `prop` |
| TRIM | 3.3763 | балансувальний опір `sd`, перерахований при цій масі і центруванні |

### 2.4 Який модуль на якому стані апарата

`mass` і `mfg` описують зведений апарат (3 гілки, 62.688 кг). `ops` використовує зведену MTOW і
читає зведений час у зоні, але енергія набору висоти і зниження в ньому досі з шару 1 при
61.41 кг. `pd`, `sd`, `install`, `lam`, `loft`, `env`, `sys` і `prop` розраховані на стані шару 1
(4 гілки; `pd.MTOW` 61.41 кг, на 1.276 кг менше зведеної маси). Їхні числа правильні для того
стану, а повторний розрахунок на 3 гілках є відкритим пунктом.

---

## 3. Підсистеми

Кожен підрозділ містить: що це, як воно працює, як пакет це розраховує, обмеження, і де
розташовані сторінка та модуль.

### 3.1 Конструкція і навантаження (`sd`, шар 2)

**Що це.** Заморожений лонжерон крила 26E (пояси і стінки), кореневий вузол, балки, башмак
катапульти і конструкція гондоли, а також з'єднання, які додає заміна: два пілони гондол щогл,
кріплення DOM на верхній частині гондоли, передній лоток у носі і панель закриття.

**Як працює.** У польоті крило несе вагу апарата, помножену на перевантаження. Порив збільшує
кут атаки і перевантаження; легший апарат на тому самому крилі відчуває більше перевантаження від
пориву. Пояси лонжерона сприймають згин, стінки сприймають зріз. Маси на крилі (гондоли)
розвантажують кореневий згинальний момент.

**Як розраховує пакет.** Батьківські функції виконуються при масі, швидкості, центруванні та
комплектації 26E-LE. Діаграма V-n використовує формулу перевантаження від пориву з коефіцієнтом
ослаблення пориву K_g, що залежить від відносної маси апарата mu (коефіцієнти STANAG 4671, як у
26E). Розподіл підйомної сили по розмаху за Шренком (середнє між еліптичним розподілом і
розподілом за хордою в плані) з розвантаженням власною масою крила 15.25 кг і гондолою 0.60 кг на
y 1.501 м. Запас міцності = допустиме / діюче - 1.

| Результат | Значення |
|---|---|
| V_D | 24.02 м/с (еквівалентна швидкість, EAS) |
| Експлуатаційне перевантаження | +4.54 g / -2.28 g (визначає порив) |
| Розрахунковий кореневий момент, визначальна комплектація (щогли зняті) | 2,229.46 Н·м |
| Найменші запаси крила | пояс +0.749, стінка +0.728, кореневий вузол +0.667, балки +0.232 |
| Момент повороту на пілоні | 0.23 Н·м (новий) |
| Балансувальний опір у крейсерському польоті, CD_TRIM_CRUISE | 0.00249 |
| Межа бокового вітру на сході з напрямної | 3.48 м/с проти потрібних 8 м/с (XWIND_MET False) |

**Обмеження.** Заморожено на 4 гілках шару 1 і 61.41 кг. Нижня межа зрізного елемента
`sd.FUSE_LO` (40.1 Н) лежить нижче розрахункового навантаження з обледенінням 45.4 Н; чинна смуга
похідного апарата міститься в `rec` (аудит X-16 вирішено арбітражем, X-16b PASS). Плече лотка в
`sd` (139 мм) не збігається з положенням шпангоута, яке знаходить `lam` (250 мм), тож випадок
лотка треба перерахувати (X-14).

**Де.** `fischer26ele_sd.py`, `out/pages_fischer26ele_sd.md`.

### 3.2 Ламінати (`lam`)

**Що це.** Шари композиту кожної силової деталі. Ламінати 26E (пояси крила, стінки, тришарові
обшивки, нервюри, оболонка гондоли, кіль, балки, оперення) є спільними деталями. Укладаються
чотири нові деталі: панель закриття, підвіски переднього лотка з накладкою на кільовий шпангоут,
зрізний елемент пілона на випадок удару об землю і накладка DOM.

**Як працює.** Міцність і жорсткість ламінату визначає його пакет шарів. Тришарова панель має
тонкі несучі шари на легкому заповнювачі, тому вона жорстка на згин. Зрізний елемент є деталлю,
розрахованою на руйнування при відомій силі, щоб не зруйнувалося щось дорожче.

**Як розраховує пакет.** Батьківські функції ламінатів зчитуються при навантаженнях шару 2 по
зонах як коефіцієнт запасу RF = допустиме / напруження при розрахунковому навантаженні. Нові
деталі розраховано замкненими формулами з довідників: шарнірно оперті круглі пластини під
рівномірним тиском і під центральною плямою (Roark; Timoshenko), клейові з'єднання внапуск за
Hart-Smith, допустима шорсткість за Шліхтінгом для врівнення з обводами, і зрізання штифта
запобіжника по двох площинах F = n x 2 x tau x A зі смугою 3-sigma як корінь суми квадратів
розкиду матеріалу і допуску площі.

| Результат | Значення |
|---|---|
| Найменший RF заморожених ламінатів | 1.001 (26E 1.003): нічого не переукладено |
| Нові деталі, загальна маса | 0.375 кг |
| Панель закриття | 1+1 шар QI на 3 мм PMI, 0.113 кг |
| Запобіжник пілона | штифт 0.42 мм з 6061-T6, зріз по двох площинах, спрацьовує при 57.4 Н (3-sigma від 48.3 до 66.4 Н) |
| Накладка кільового шпангоута | 0.089 кг; піднімає RF несучого шару з 0.98 до 2.35 |
| Програма зразків | 510 зразків (26E 426), жоден не вирізано |

**Обмеження.** Скінченно-елементного аналізу тут немає; методи плоских і круглих пластин на
допустимих значеннях 26E. Нічого не випробувано. Панель закриття лишається герметичною і заподлицо; носова вентиляція це
запропонований засувний запобіжний клапан, місце якого ще не обрано (аудит X-25 і X-25b, див.
розділ 5).

**Де.** `fischer26ele_lam.py`, `out/pages_fischer26ele_lam.md`.

### 3.3 Геометрія і центрування (`loft`)

**Що це.** Зовнішні обводи (без змін відносно 26E, D5), компонування носа, панель закриття як
ділянка черева, і нова лінія контакту з землею.

**Як працює.** Зняття кулі турелі прибрало її опір і залишило отвір у череві; панель закриває його
врівень. Без кулі найнижчою точкою гондоли стає черево, тож при посадці з креном першою торкається
землі гондола на крилі.

**Як розраховує пакет.** Батьківський алгоритм компонування розміщує габарити за принципом
"перше вдале місце"; для пари модуль і лоток `loft` виконує повний перебір на сітці 5 мм, бо
алгоритм першого вдалого місця не може довести, що щось не вміщується. Площі омивання
інтегруються на замкнених трикутних сітках, поляру перераховано без турелі і Starlink. Лінія
контакту з землею є кутом крену, при якому кожна нижня точка торкається землі, на реальному
корпусі.

| Результат | Значення |
|---|---|
| CD0 | 0.02306 (26E 0.02666) |
| Перепад на панелі закриття | 0.00 мм (врівень) |
| Найнижча точка гондоли | z -116.637 мм (черево) |
| Крен до удару гондоли щогл, подушка порожня | 3.491 град. (26E 9.523) |
| Потрібне зміщення кільового шпангоута | 20 мм назад для 3 гілок (таблиця замикання `mass`); власні таблиці `loft` компонують 4 гілки з 45 мм |

**Обмеження.** `loft` досі компонує 4 гілки шару 1. Поле склеювання навколо отвору 10 мм проти
15 мм у `sd` (X-15). Файли геометрії записано в `out/` (OBJ, DXF, три проєкції SVG, таблиця
ординат).

**Де.** `fischer26ele_loft.py`, `out/pages_fischer26ele_loft.md`, `out/26ele_*`.

### 3.4 Маса (`mass`)

**Що це.** Зведена масова відомість: маса апарата, діапазон центрувань і енергія, яку він може
нести.

**Як працює.** Кожен елемент має масу і координату. Сума дає MTOW; сума моментів дає центр мас;
центр мас відносно фокуса дає запас статичної стійкості. Катапульта задає межу маси, мінімальний
час у зоні задає потребу в енергії, а кількість передніх гілок урівноважує одне з іншим.

**Як розраховує пакет.** (1) Механізм деталей розбиває кожен рядок шару 1 на деталі; без заміни
він точно відтворює `pd.cg_cases` і `pd.cg_envelope` (похибка 0.0e+00). (2) Кожна деталь має
одного власника; відхилені заявки перелічено (разом 16.708 кг: 6.372 кг конкурентних заявок по 7
позиціях плюс 10.336 кг виключень). (3) Маса парашутної системи збігається як нерухома точка з
`rec` (купол розраховується на масу, яку він опускає). (4) Кількість гілок обирається за
`STRINGS_RULE` 'station-time floor first' (рішення власника 2026-10-06): найменша кількість, що
тримає мінімум 3.42 год, якщо вона не перевищує межу катапульти; якщо перевищує (ред. 10), то
найбільша кількість гілок, яку приймає катапульта. (5) Ланцюжок профілю польоту з розділу 2.3.
(6) Межі зростання: скільки баластної маси витримує кожна точка, поки не спрацює обмеження.

| Результат | Значення |
|---|---|
| MTOW | 62.688 кг; 59.33 кг РОЗРАХОВАНО (CALCULATED), 3.36 кг ОЦІНЕНО (ESTIMATED) |
| Координата центру мас, повна комплектація | 1.485 м (26.96% САХ); задній запас статичної стійкості 0.1402 САХ; передній 0.1700 |
| Межі зростання за порядком | мінімум часу в зоні -0.538 кг (вичерпується першою); межа катапульти +0.123 кг; задня межа в хвості +1.56 кг |
| Кількість за часом у зоні (не прийнята) | 4 гілки, 12S22P, 63.657 кг, 3.456 год (+130 с), на 0.845 кг понад межу катапульти |
| Відхилений варіант | 1 гілка за масою 26E, 12S19P: 60.751 кг (-0.821 кг відносно 26E), 3.210 год, на 754 с менше мінімуму, запас до межі +2.060 кг, задній запас стійкості 0.0994 |

**Замикання за гілками, ред. 10.** Вузол mesh-мережі (0.452 кг, +17.4 Вт) переводить кількість за
часом у зоні з 3 на 4 гілки, а 4 гілки перевищують межу катапульти на 0.845 кг, тож правило
власника 'station-time floor first' виконати неможливо. Колишній запасний варіант правила йшов
одразу до збігу за масою (1 гілка, на 754 с менше мінімуму): це урвище. У ред. 10 `mass` змінює
запасний варіант: приймається найбільша кількість гілок, яку приймає катапульта, тобто знову 3
гілки. Прийнятий апарат на 157 с (близько 1.3%) не дотягує до мінімуму, тому R-mass-LE-5 і
R-mass-LE-9 НЕ ВИКОНАНО, а R-mass-LE-4 лишається відхиленням, прийнятим власником, тепер
+1.116 кг понад 26E. Власник підтвердив запасний варіант 2026-10-07: він розширює рішення від
2026-10-06, а НЕ ВИКОНАНО є прийнятим відхиленням.

**Обмеження.** Нічого не зважено. Допуск першого зразка +/-5% (від 59.55 до 65.82 кг).

**Де.** `fischer26ele_mass.py`, `out/pages_fischer26ele_mass.md`.

### 3.5 Силова установка (`prop`)

**Що це.** Двигун, ESC і складаний трилопатевий штовхальний гвинт 32 x 28.8 дюйма від 26E, без
змін.

**Як працює.** У сталому крейсерському польоті тяга дорівнює опору. Гвинт перетворює потужність
на валу на тягу з ККД, що залежить від відносної поступі J; двигун перетворює електричну потужність
на потужність на валу з втратами в міді, залізі та ESC; напруга акумулятора просідає зі струмом.

**Як розраховує пакет.** Теорія елемента лопаті з імпульсом (BEMT) на замороженому гвинті,
батьківська модель втрат двигуна (KV 81.7) і ESC, просідання акумулятора, розв'язок для робочої
точки, де тяга дорівнює опору 26E-LE. ККД передаються назад у профіль польоту шару 1 через
керовану заміну батьківського пакета.

| Результат | Значення |
|---|---|
| Крейсерський режим | 17.90 м/с істинної швидкості, 1,870 об/хв, на валу 837.22 Вт, eta_prop 0.8039 |
| Електрична потужність у крейсерському режимі з бортовим споживанням | 1,055.00 Вт; 1,106.01 Вт з балансувальним опором |
| Енергія набору висоти, від майданчика до зони | 542.12 Вт·год |
| Лопатева частота в крейсерському режимі | 93.51 Гц |
| Обмотка на наборі висоти в спеку на висоті | 156.6 °C проти 150 °C |

**Обмеження.** Розраховано при `pd.MTOW` 61.41 кг і акумуляторі 12S22P (шар 1). Нічого не
перевірено на динамометрі чи стенді тяги.

**Де.** `fischer26ele_prop.py`, `out/pages_fischer26ele_prop.md`.

### 3.6 Акумулятор і встановлення обладнання (`install`)

**Що це.** Моторама штовхального гвинта і шпангоут, радіатор ESC у його каналі набігаючого
потоку, теплова модель двигуна, основний модуль 12S18P (усе спільні деталі), і те, що додає
заміна: передній акумуляторний модуль, лоток, що підвішує його до кільового шпангоута, радіатор
лотка SDR і носова шина живлення.

**Як працює.** Передній модуль стоїть попереду кільового шпангоута, тож при аварійному
навантаженні чи старті його інерційне навантаження має передаватися на конструкцію через дві
алюмінієві підвіски. Тепло блока SDR іде в пластинчасто-ребристий радіатор, що охолоджується
каналом набігаючого потоку; на землі без потоку лишається тільки природна конвекція.

**Як розраховує пакет.** Батьківські `heatsink_point`, `motor_point` і `thermal_state`
(теплова модель обмотки з двома тепловими опорами) у випадках 26E-LE; передній модуль зібрано елемент за
елементом (тримачі, нікель, мідь, лінії BMS, нагрівальна плівка, піна, корпус); згин підвісок,
зминання і навантаження на болти за набором навантажень шару 2.

| Результат | Значення |
|---|---|
| Передній модуль (4 гілки, стан шару 1) | 3.545 кг, вміщується в нішу тільки двома шарами по шість рядів |
| Підвіски лотка | 2 x 20 x 40 x 1.0 мм 6061-T6; лоток 0.275 кг |
| Аварійне навантаження переднього лотка | 565.45 Н розрахункове (новий шлях навантаження) |
| Запас міцності болтів кріплення двигуна (обрив лопаті) | +1.19 (26E +0.99) |
| Обмотка двигуна, набір висоти з гарячого майданчика | 158.8 °C проти 150 °C, утримується обмеженням струму 79.2 А ціною 0.65 хв |
| Радіатор SDR | 0.115 кг у каналі; корпус лотка 106.5 °C при витримці на землі +50 °C проти 85 °C (проєктна відмова 5) |

**Обмеження.** Розраховано на 4 гілках і 61.41 кг. Тепло підсилювачів потужності неможливо
відвести в лотку; проєкт замикається тільки якщо це тепло залишається в гондолах щогл (проєктна
відмова 4).

**Де.** `fischer26ele_install.py`, `out/pages_fischer26ele_install.md`.

### 3.7 Тепловий режим і середовище (`env`)

**Що це.** Холодний кут діапазону, нагрівачі акумулятора, спекотний день на сонці і обледеніння
на нижчій висоті патрулювання.

**Як працює.** Літієві елементи мають бути теплішими за +5 °C, щоб віддавати енергію, і
холоднішими за 60 °C, щоб бути безпечними. При -40 °C нагрівальна плівка тримає їх у теплі ціною
енергії. Спекотного дня носовий відсік накопичує тепло блока SDR і перетворювачів. На 1,000 м AGL
апарат довше перебуває при температурах хмар, у яких утворюється лід.

**Як розраховує пакет.** Зосереджена теплова мережа (основний і передній модулі як два
зосереджені тіла) з батьківськими кореляціями конвекції (Incropera і DeWitt: пластина, циліндр
Черчилля-Бернштейна, сфера Уітакера, природна конвекція), випромінювання, лінеаризоване при
температурі поверхні; уловлювання крапель за Finstad, Lozowski і Gates на кожному колекторі
(крило, оперення, балки, щогли, гондоли, DOM, ніс) в межах FAR 25 Appendix C, і смуга погіршення
характеристик обледенілого профілю за Bragg, Broeren і Blumenthal.

| Результат | Значення |
|---|---|
| Енергія нагрівачів на виліт (набір, зона, зниження) | 98.16 Вт·год |
| Наземне живлення по кабелю перед стартом | 476.33 Вт |
| Пік акумулятора, спекотний виліт | 87.98 °C проти 60 °C для елемента (якщо тепло підсилювачів у носовому відсіку) |
| Час виходу з обледеніння | 18.58 хв; виліт з обледенінням 2.70 год |
| Лід на пілоні | 80 г на пілон піднімає розрахункове навантаження в польоті до 45.4 Н |
| Найнижча температура кластера | T_CLUSTER_MIN_C -46.5 °C |

**Обмеження.** Не CFD, не код наростання льоду, не електрохімія елемента. Тривалість обледеніння
20 хв прийнята як ASSUMED. Розраховано на стані шару 1.

**Де.** `fischer26ele_env.py`, `out/pages_fischer26ele_env.md`.

### 3.8 Динаміка польоту (`dyn`)

**Що це.** Апарат як тверде тіло: його інерція, власні форми руху і реакція на збурення.

**Як працює.** Класичний літак має короткоперіодичний рух у тангажі, повільну фугоїду (обмін
швидкості та висоти), аперіодичний рух крену, "голландський крок" і спіральний рух. Перенесення
маси з носа змінює інерцію і центрування, тож форми руху зміщуються. Карданний підвіс, що
повертається на крилі, діє на планер реактивним моментом.

**Як розраховує пакет.** Тензор інерції підсумовується за елементами масових рядків за
батьківськими правилами (смуги крила, стрижні балок, пластини, блоки). Лінійні похідні
стійкості в крейсерському режимі, при 1.2 Vs у зоні і на сході з напрямної дають поздовжню і
бічну матриці стану; їхні власні значення дають форми руху, оцінені за MIL-F-8785C Class I.
Момент повороту підвісу подається в бічну модель у часовій області. Турбулентність Драйдена дає
СКЗ кутових швидкостей.

| Результат | Значення |
|---|---|
| I_yy | 59.468 кг·м² (R-DYN-LE-1: I_xx 57.43, I_yy 59.47, I_zz 115.24) |
| Демпфування короткоперіодичного руху | 0.769; CAP 1.966 1/(g·с²) |
| Фугоїда | нестійка в розімкненому контурі при 1.2 Vs у зоні (zeta -0.0019); утримується `fcs` |
| Час подвоєння спірального руху | 5.716 с |
| Поворот пари підвісів | 0.454 Н·м за рисканням, 0.61 кутової хвилини за курсом у розімкненому контурі |
| Стрибок балансування при ввімкненні тяги на сході з напрямної | 2.51 град. проти бюджету 2 град. |
| Найменший запас моменту рульової машинки | +0.045 (машинки 26E перевірено, не замінено) |

**Обмеження.** Не модель з 6 ступенями вільності, не підтверджено льотними випробуваннями.
Розраховано на стані шару 1.

**Де.** `fischer26ele_dyn.py`, `out/pages_fischer26ele_dyn.md`.

### 3.9 Система керування польотом (`fcs`)

**Що це.** Закон керування автопілота 26E (коефіцієнти підсилення, режекторні фільтри,
програма зміни коефіцієнтів), що працює без змін на моделях 26E-LE.

**Як працює.** Внутрішні контури за кутовими швидкостями демпфують планер; зовнішні контури
тримають кути, курс, висоту і швидкість. Режекторні фільтри не дають контурам збуджувати згинальні
форми крила й оперення. Коефіцієнти змінюються залежно від швидкісного напору.

**Як розраховує пакет.** `fcs26e.plant()` перебудовується на похідних `dyn` для кожного
центрування і кожної точки; на них замикається батьківський закон; запаси в розімкненому контурі
перевіряються за MIL-F-9490D (6 дБ / 45 град. для жорсткого планера, -8 дБ для пружних форм).
Змінюватися може лише програмний коефіцієнт тангажу і лише настільки, наскільки цього вимагає
критерій пружних форм. Резервні режими (втрата C2, втрата GNSS, обледеніння датчиків повітряних
параметрів, планування з відмовою двигуна) розраховуються батьківськими функціями.

| Результат | Значення |
|---|---|
| Найгірші запаси жорсткого планера за 16 умов | 48.0 град. / 7.96 дБ: виконано |
| Пружний пік у контурі тангажу як є | -7.11 дБ проти -8 дБ; перенастроювання x0.902 програмного коефіцієнта тангажу |
| Режекторні фільтри | 6.99 Гц, ширина 2.57 Гц (крило); 5.39 Гц (вертикальні коливання оперення) |
| Частота зрізу контуру кутової швидкості крену | 4.03 рад/с у смузі від 1.00 до 6.07 рад/с |
| Втрата C2, енергія на повернення | 470 Вт·год наявних проти 333 Вт·год потрібних |
| 15 хв без GNSS | дрейф числення шляху не більше 2,995 м (2-sigma) |

**Обмеження.** Закон крену спирається на наземні частотні випробування (GVT): до них той самий
пошук допускає лише 3.27 рад/с. Втрата 1.5% підсилення усуває перетин частоти зрізу за креном.

**Де.** `fischer26ele_fcs.py`, `out/pages_fischer26ele_fcs.md`.

### 3.10 Аеропружність (`flutter`)

**Що це.** Взаємодія пружного крила й оперення з потоком: флатер, дивергенція, реверс елеронів і
втома.

**Як працює.** Вище критичної швидкості згин і кручення можуть зв'язатися через аеродинамічні
сили й необмежено наростати (флатер). Вимога: ця швидкість має бути не менше 1.2 x V_D. Повторні
навантаження (старти, пориви) витрачають ресурс за втомою.

**Як розраховує пакет.** Батьківські балкові скінченні елементи (згин і кручення) дають форми
коливань; нестаціонарна аеродинаміка Теодорсена з апроксимацією Джонса для C(k), за смугами, в
ітерації детермінанта методом p-k, дає швидкість флатеру. Дивергенція і ефективність крену при
нових швидкісних напорах; правило Майнера на заданих кривих втоми S-N.

| Результат | Значення |
|---|---|
| Вимога | 28.83 м/с EAS (1.2 x V_D) |
| Швидкість флатеру крила | 210.6 м/с EAS (близько +631%) |
| Оперення на балках | 58.28 м/с EAS (+102%): визначальний випадок |
| Дивергенція | 294 м/с EAS |
| Прогин кінця крила при експлуатаційному навантаженні (без щогл) | 103.37 мм |
| Ресурс підвісок переднього лотка | 5.8e+04 вильотів за кривою S-N з позначкою ASSUMED |

**Обмеження.** Запас оперення спирається на розрахунковий модуль зсуву труби балки; для
замикання потрібно не менше 3.85 ГПа за вимірюванням. GVT немає.

**Де.** `fischer26ele_flutter.py`, `out/pages_fischer26ele_flutter.md`.

### 3.11 Електросистема і власна лінія C2 апарата (`sys`)

**Що це.** Навантаження за споживачами, шинами і фазами польоту; носова шина; джгут; акумулятор
як керована система; власна лінія командного керування (C2) і GNSS апарата; функціональна оцінка
небезпек; матриця вимог.

**Як працює.** Акумулятор 12S живить перетворювачі, що формують потрібні шини для кожного
споживача. Носова шина передає напругу акумулятора на лоток SDR і перетворену напругу на пілони та
DOM, кожна лінія із запобіжником. Лінія C2 є платформним елементом (рішення власника 2026-10-06),
а не частиною РЧ корисного навантаження. Після зняття Starlink вона єдина лінія зв'язку апарата.

**Як розраховує пакет.** Батьківська модель перетворювачів, коефіцієнти заповнення, правила
вибору перерізу проводів, модель зарядного пристрою, модель контуру і інтенсивності небезпек, що
викликаються з вхідними даними 26E-LE.

| Результат | Значення |
|---|---|
| Бортове споживання в зоні на акумуляторі, за режимами | 94.4 Вт EMCON-0, 113.2 Вт EMCON-1, 158.1 Вт EMCON-2 (шар 1: 124.5 Вт), 176.3 Вт EMCON-2 усі шість, 270.5 Вт пік EMCON-3; холодний кут EMCON-2 183.3 Вт; 17.4 Вт вузла mesh-мережі (8 Вт в EMCON-0) входять у кожен рядок |
| Джгут | загалом 3.641 кг; додано +1.994 кг, прибрано 0.444 кг |
| Носова шина | напруга акумулятора від 35.6 до 50.4 В на лотку; запобіжники 10 А лоток, 5 А пілон, 2 А дорсальна лінія |
| Заряджання | 1.90 год на межі струму елемента (70 А); 1.0 год обороту в шарі 1 є заміною акумулятора |
| Лінії зв'язку апарата | 1 (26E: 2); втрата C2 1e-03 на льотну годину; вузол mesh-мережі враховано в `msh` |
| Сума катастрофічних небезпек | 2.4e-03 на льотну годину проти 1e-06 (проєктна відмова 2) |
| Стеля контуру крену, передана в `fcs` | 6.07 рад/с |

**Обмеження.** Розраховано на 4 гілках шару 1. Енергетичний бюджет лінії C2 міститься в `sys` як
платформний розрахунок; цей посібник його не відтворює. Не сертифікована оцінка безпеки.

**Де.** `fischer26ele_sys.py`, `out/pages_fischer26ele_sys.md`.

### 3.12 РЧ корисне навантаження як фізична підсистема (`pay`, D7)

**Що це.** Блок SDR на лотку, дві гондоли щогл на кардановому підвісі на пілонах крила, DOM, їхні
кабелі та апаратні блокування, як їх бачить лише планер.

**Чого пакет НЕ моделює.** Пакет у жодній формі не моделює РЧ характеристики корисного
навантаження. Там, де розрахунку потужності чи тепла потрібне значення інтегратора, пакет
посилається на нього за ключем реєстру і перевіряє лише бік планера на кожному інтерфейсі. РЧ
характеристики належать інтегратору.

**Як працює фізично.** Корисне навантаження споживає з шини 12S електричну потужність, що
залежить від режиму роботи (від EMCON-0 до EMCON-3). Потужність, яка не виходить як радіоенергія,
стає теплом у лотку, в кожній гондолі та в DOM. Гондоли висять на пілонах і мають тримати свій
центр мас у межах заданого об'єму, щоб не перевищити кваліфікований момент накладки крила.
Блокування є апаратними лініями, що відключають живлення підсилювача незалежно від програмного
забезпечення.

**Як розраховує пакет.** Маса з типових деталей і геометрії; потужність за режимами розкладено
поелементно і перевірено, що вона відтворює `pd.hotel_w(mode)` у кожному режимі; тепло як
електричне споживання мінус процитована випромінена частина; кабелі за типовою масою на метр і
радіусом згину.

| Результат | Значення |
|---|---|
| Маса корисного навантаження | 4.600 кг (корисне навантаження 26E 6.92 кг) |
| Лоток SDR (ядро, корпус, радіатор) | не більше 1.265 кг, центр мас у межах 10 мм від x 0.200 м |
| Кожен блок підвісу щогл / DOM | не більше 0.593 кг / 0.332 кг |
| Різниця джгута (власний розрахунок pay) | 1.574 кг (`mass` присуджує джгут модулю `sys`) |
| Електричне споживання на шині 12S | 74.2 Вт тиша, 124.5 Вт EMCON-2, 230.2 Вт EMCON-3 (60 с) |
| Тепло в EMCON-2 | 85.29 Вт, з них 17.8 Вт у лотку |
| Об'єм центру мас підвісу | не більше 121 мм нижче накладки, 243 мм уздовж і вбік |
| Захист живлення | пусковий струм не більше 9.3 А; запобіжник живлення 7 А, запобіжники пілонів 5 А |
| Блокування | заборона передавання на катапульті (вага на башмаку плюс ключ екіпажу), перегрів підсилювача, низька напруга акумулятора, реле EMCON-0, складання підвісів перед випуском парашута; кожне розмикає контактор підсилювача протягом 100 мс; загальне споживання 0.95 Вт |
| Кабелі | 7 коаксіальних ліній класу LMR-200, 4.95 мм, радіус згину не менше 25 мм |

**Обмеження.** Кожен рядок типових деталей чекає на виміряні інтегратором масу, потужність і
тепло.

**Де.** `fischer26ele_pay.py`, `out/pages_fischer26ele_pay.md`.

### 3.13 Стійкість основи кріплення підвісу і турбулентність (`stab`)

**Що це.** Бік планера в кріпленні кожної гондоли: шийка-хвостовик 16 мм, перехідна плита,
прикручена чотирма болтами до ламінованої накладки на крилі, і рух, який накладка відчуває в
турбулентному повітрі.

**Як працює.** Гондола на основі є масою на пружині. Якщо її перша власна частота опиниться біля
смуги першої згинальної форми крила (від 6.41 до 7.58 Гц), рух крила на гондолі посилюється.
Утримання частоти основи значно вище цієї смуги означає, що гондола рухається разом з крилом, а не
резонує. Жорсткість дають додаткові шари в плиті та накладці.

**Як розраховує пакет.**

1. *Жорсткість.* Ланцюжок податливостей: шийка, перехідна плита, накладка крила і болти
   послідовно. Плита і накладка розраховані власним скінченним елементом пластини Кірхгофа
   (Bogner-Fox-Schmit, повна анізотропна матриця D), перевіреним на довідникових коефіцієнтах
   квадратної пластини (0.01160 шарнірне обпирання, 0.00560 защемлення) і в межах 2% від
   незалежної моделі з дрібною сіткою.
2. *Форми коливань.* Шість ступенів вільності гондоли на цій податливості дають узагальнену задачу
   на власні значення при трьох кутах місця (складене, робоче, надир); шарнірно оперта накладка
   дає нижню межу, защемлена верхню.
3. *Правило.* Нижня межа має перевищувати 2.0 x верх смуги крила (15.16 Гц) з коефіцієнтом
   прийняття 1.10: 16.68 Гц. Приймається найлегша пара кількостей шарів, що його виконує.
4. *Турбулентність.* Пориви збуджують планер через замкнені контури `fcs` (тож він рухається як
   у польоті), плюс перша згинальна форма крила, збуджена квазістаціонарним поривом за смугами і
   перенесена на накладку через плече; обидва внески складаються в квадратурі. Визначальний
   спектр **фон Кармана**, масштаб турбулентності L = 2,500 футів, як вимагає MIL-F-8785C
   para 3.7.1 там, де виконуються розрахунки міцності. Спектр вертикального пориву:
   sigma² (L/(pi V)) [1 + 8/3 (1.339 L omega/V)²] / [1 + (1.339 L omega/V)²]^(11/6).
   Інтенсивності є значеннями sigma з MIL-F-8785C Fig. 7 на 1,000 м AGL: слабка 2.220, помірна
   3.159, сильна 6.624 м/с. Спектр Драйдена (L = 1,750 футів) збережено як стовпець для
   порівняння; ослаблення за Сірсом є лише нижньою оцінкою.

| Результат | Значення |
|---|---|
| Прийнята основа | 12 шарів перехідної плити і 8 шарів накладки крила на пілон, накладка формується разом в одному циклі затвердіння (R-STAB-LE-7) |
| Перша частота основи | нижня межа 19.607 Гц, номінал 20.576 Гц, верхня межа 24.418 Гц; нижня межа / верх смуги крила 2.59 |
| Коефіцієнт передачі на верху смуги крила | 1.176 (1 / abs(1 - r²), без демпфування) |
| Додана маса, вартість | +92.7 г на обидва пілони; від EUR 13 до EUR 22 на апарат |
| Урахування обшивки (не взято) | 22.422 Гц (+14.4%), збережено як резерв |
| Вторинне склеювання замість спільного формування, нульовий зсув | 12.783 Гц: не проходить |
| Стеля передачі для контуру інтегратора | 3.921 Гц (нижня межа / 5, співвідношення ASSUMED) |

Таблиця руху основи на накладці (СКЗ, визначальний спектр фон Кармана; з
`out/26ele_base_motion_spec.csv`):

| Канал | Слабка | Помірна | Сильна | Визначальна точка |
|---|---:|---:|---:|---|
| Кутова швидкість крену, град./с | 3.01 | 4.29 | 8.99 | розрахунковий крейсерський режим |
| Кутова швидкість тангажу, град./с | 1.36 | 1.93 | 4.06 | розрахунковий крейсерський режим |
| Кутова швидкість рискання, град./с | 4.21 | 5.99 | 12.56 | 1.2 Vs, зона |
| Кутове прискорення крену, рад/с² | 1.94 | 2.76 | 5.78 | розрахунковий крейсерський режим |
| Вертикальне прискорення, м/с² | 2.07 | 2.95 | 6.19 | розрахунковий крейсерський режим |
| Бічне прискорення, м/с² | 0.36 | 0.51 | 1.06 | 1.2 Vs, зона |
| Поздовжнє прискорення, м/с² | 0.18 | 0.25 | 0.52 | 1.2 Vs, зона |

**Обмеження.** Нічого не виміряно. SHEAR_KD 0.95 прийнято як ASSUMED. Скінченно-елементна модель
дає нижню оцінку (без попереднього затягування болтів, без контакту плити й накладки), але не
враховує податливість кесона крила під накладкою. Висотну базу Fig. 7 прийнято як AGL. Прискорення
інерціальні, а не уявні (specific force). Не охоплено: гармоніки гвинта, вібрація двигуна й ESC,
удари при старті й посадці, дискретні пориви, кутові швидкості на віражі. R-STAB-LE-6 (перша
гармоніка гвинта в межах 20% захисної смуги в холодному крейсерському режимі) відкладено до
настроювання прототипу.

**Де.** `fischer26ele_stab.py`, `out/pages_fischer26ele_stab.md`,
`out/26ele_base_motion_spec.csv`.

### 3.14 Старт і наземна експлуатація (`ops`)

**Що це.** Пневматична катапульта, виліт у зону патрулювання, ротація "три в зоні", заряджання,
посадковий майданчик і наземні небезпеки.

**Як працює.** Ресивер штовхає поршень на ході 3.0 м; апарат має зійти при 1.2 Vs, не
перевищивши 6.0 g на каретці. Розріджене, гаряче повітря підвищує потрібну швидкість сходу, звідси
стеля за висотою за густиною. Три апарати в зоні потребують більше планерів і акумуляторів у
ротації.

**Як розраховує пакет.** Батьківські функції старту, заряджання, зниження і обороту при зведеній
MTOW (`ops.MTOW_COMPOSED`) і зведеному акумуляторі.

| Результат | Значення |
|---|---|
| Катапульта в кутовій точці (1,500 м, ISA+35) | 7.017 бар(надл.), пік 5.988 g, запас 0.012 g (вичерпується попутним вітром 0.02 м/с) |
| Стеля за висотою за густиною | 2,710 м у стандартний день, 2,697 м у день +35 K |
| Час у зоні на виліт | 3.328 год |
| Планування з вимкненим двигуном із зони | 16.2 км у штиль |
| Ротація (варіант A2, оборот 20 хв) | 6 планерів, 9 комплектів акумуляторів, 6 зарядних пристроїв, 68 л пального і 27 осіб на 24 год, 22.8 вильоту на добу |
| Посадковий майданчик | 360 м, випуск парашута на 290 м AGL |
| Небезпека акумулятора | повний комплект 23.22 МДж за 350 с; передній модуль виділяє 346 л газу у відсік об'ємом не більше 21 л |

**Обмеження.** Енергія набору і зниження з шару 1 при 61.41 кг. Башмак сприймає 5,521 Н
розрахункового навантаження в кутовій точці проти 5,303 Н у шарі 2. `ops` дає 6 планерів, `mass`
дає 5 (X-11).

**Де.** `fischer26ele_ops.py`, `out/pages_fischer26ele_ops.md`.

### 3.15 Парашутна система і посадка (`rec`)

**Що це.** Хрестоподібний купол, що випускається з дорсального відсіку, з рифленням у три
ступені, і черевна надувна подушка, що поглинає посадковий удар.

**Як працює.** Рифлення обмежує динамічний удар розкриття, розкриваючи купол поступово. Подушка
стравлює повітря при стисненні, перетворюючи вертикальну швидкість на керований хід. Перед
випуском парашута підвіси мають скластися назад, щоб гондолу не вдарило об землю.

**Як розраховує пакет.** Батьківські функції площі купола, графіка рифлення, інтегрування
поетапного розкриття, моделі удару подушки (один ступінь вільності, вертикальний) і зони
приземлення, при масі 26E-LE, розв'язані як нерухома точка (маса купола входить у масу, яку він
опускає; методи Knacke). Статистика посадки з креном використовує розподіл Релея для приземного
вітру та ізотропний порив (зазначені припущення).

| Результат | Значення |
|---|---|
| Парашутна система | 6.915 кг при власних 61.295 кг; 6.963 кг після повторного збігання в `mass` |
| Площа купола S_o | 60.599 м² |
| Мінімальна висота випуску при звалюванні | 413 м AGL; номінальний випуск 290 м AGL |
| Подушка | висота 430 мм, 0.773 кг |
| Удар гондоли щогл об землю | крен 5.39 град. у нижній точці ходу; імовірність удару 0.2731 на посадку |
| Смуга запобіжника | тримає до 45.45 Н, спрацьовує до 80.2 Н (X-16b PASS) |
| Складання підвісу | за 1.30 с, починається з виявлення звалювання |

**Обмеження.** Скидальних випробувань немає. Закон площі опору зарифленого купола не має
опублікованого джерела. Вікно положення в підвішеному стані від -9.0 до -3.4 град. носом угору
(R-rec-LE-11).

**Де.** `fischer26ele_rec.py`, `out/pages_fischer26ele_rec.md`.

### 3.16 Помітність (`sig`)

**Що це.** Як апарат виглядає для радіолокатора, інфрачервоних датчиків, на слух і на око, лише
з пасивної фізики.

**Як працює.** Зняття плоскої пластини Starlink прибрало найбільше дзеркальне відбиття 26E.
Політ нижче скорочує кожну похилу дальність, тож на землі апарат чути гучніше.

**Як розраховує пакет.** Батьківська фацетна фізична оптика з точною сферою Мі (радіолокація),
спектральна яскравість Планка через сіру атмосферу (ІЧ), тони гвинта за Гутіним з поглинанням за
ISO 9613-1 (акустика), і контраст за Кошмідером (візуальна помітність), на обводах, джерелах
тепла, робочій точці гвинта і висоті 26E-LE.

| Результат | Значення |
|---|---|
| Найгірша ЕПР з землі, діапазон X | 5.946 м² |
| Акустичний запас над головою вночі | -4.6 дБ на 1,000 м |
| Висота нечутності над головою | розрахункова межа 696 м AGL |

**Обмеження.** Кожна дальність виявлення є фізичним масштабом для заданого узагальненого класу
датчиків. Власне випромінювання корисного навантаження не моделюється (D7). Фізична оптика в
діапазоні L непридатна для більшості елементів. Усі п'ять вимог потребують вимірювань.

**Де.** `fischer26ele_sig.py`, `out/pages_fischer26ele_sig.md`.

### 3.17 Виробництво (`mfg`)

**Що це.** Виробничий пакет для стороннього виробника: що спільне, змінене, скасоване чи нове;
специфікація BOM; оснащення; трудомісткість; розмірні ланцюги; програма приймальних випробувань
(ATP); передавальна документація.

**Як розраховує пакет.** Батьківське дерево креслень, BOM, оснащення, трудомісткість деталей,
ATP і криві навчання Райта викликаються і класифікуються. Маса BOM прив'язана до зведеної
відомості.

| Результат | Значення |
|---|---|
| Маса за BOM | 62.688 кг, дорівнює `mass` рядок у рядок |
| Креслення / рядки BOM / рядки ATP | 116 / 92 / 91 |
| Елементи | 252 (рядок переднього модуля 26ELE-551, 36 елементів) |
| Група авіоніки | 20 рядків, 5.603 кг, від EUR 7,081 до EUR 17,556; вузол mesh-мережі, антени і джгут це рядки 26ELE-787, 788 і 789 |
| Перший екземпляр | EUR 33,516 / 51,285 / 69,055 (низ / середина / верх); ціна вузла прийнята (ASSUMED, від USD 3,000 до USD 9,000, лише запит, ITAR) і є причиною зростання вартості |
| Партія з 10, середнє | EUR 27,237 / 42,392 / 57,547 |
| Разові витрати на оснащення | від EUR 8,291 до EUR 24,054 |

**Обмеження.** Немає комерційної пропозиції, немає CAD. Блоки корисного навантаження постачає
інтегратор: лише інтерфейс і маса, без ціни. Вузол mesh-мережі оцінено за припущенням. Рядок ATP PAY-20 не проходить у нерухомому повітрі (106.5 °C) і
проходить на папері лише з наземним вентилятором 1.0 м/с на вході каналу (80 °C; проєктна відмова 5, умовна).

**Де.** `fischer26ele_mfg.py`, `out/pages_fischer26ele_mfg.md`, `26ELE-MANUFACTURER-HANDOVER.md`.

---

### 3.18 Комплект ідентифікації парку (`idn`)

**Що це.** Фізичний, електричний і тепловий облік комплекту ідентифікації (маяк SWEUKR IFF), який
несе кожен літак сімейства Fischer 26, а на 26E-LE ще й приймальна частина, що споживає картину «свій-чужий».
Додано в ред. 8 за передачею від 2026-10-06.

**Як розраховує пакет.** Маса по деталях (маси модулів за даними виробників, решта прийнята),
траси джгутів за таблицею розміщення за формулою AWG, формула часу в ефірі Semtech LoRa (відтворює
226,3 мс пакета IFF при SF9/125 кГц, 30 Б), середнє і пікове навантаження на шині 12 В, зосереджений
нагрів по місцях із верхньою і нижньою межею. Три радіомодулі в трьох рознесених місцях (ніс,
верх правої балки, верх лівої балки), по одному діапазону на місце, антени крізь діелектричні
втулки у вуглецевій обшивці. Модуль 433 МГц стоїть у головному відсіку, бо повітря носового
відсіку в спеку вище за класовий ліміт модуля.

| Результат | Значення |
|---|---|
| Маса комплекту | 179.7 г (апаратура 84.5 г, джгути 95.2 г); передача оцінювала 100 до 150 г |
| Середнє навантаження | 1.36 Вт на шині 12 В, маяк увімкнений у кожному режимі EMCON |
| Імпульс | 7.6 Вт протягом 226 мс, коли обидва суб-ГГц радіомодулі передають разом, кожні 2 с (11.3%) |
| Рознесення місць | найменше 1.63 м між місцями, 1.01 м до пілона чи купола, 0.73 м до антен C2 і GNSS платформи |
| Мода стрибання хвоста | -0.88% (-0.047 Гц), у межах напівсмуги режекторного фільтра |
| Відкрито або не виконано | R-IDN-6 запас у спеку ВІДКРИТО (стенд). R-IDN-7 запас на морозі ВИКОНАНО з двома плівковими нагрівачами по 0.5 Вт (26ELE-786); R-IDN-8 відстань до строп і R-IDN-9 відстань до C2/GNSS ВИКОНАНО лише геометрією |

**Обмеження.** D7 діє: діаграми, розв'язки, бюджету лінії чи дальності не рахується. Струм прийому
і температурні межі E22 це цитовані значення виробника. Прошивка IFF ніколи не компілювалася з реальним
ESP-IDF. Рішення, яких модуль не може ухвалити (маяк в EMCON-0, спільний чи окремий приймальний
комплект, спільне сліпе вікно, один ESP32-C3 з усіма ключами), перелічені на сторінці та в
`26ELE-HANDOVER-2026-10-06-RESPONSE.md`.

**Де.** `fischer26ele_idn.py`, `out/pages_fischer26ele_idn.md`, `briefs/BRIEF-idn.md`,
`26ELE-HANDOVER-2026-10-06-RESPONSE.md`.

---

### 3.19 Вузол mesh-мережі і інтерфейс MAVLink 2 (`msh`)

**Що це.** Фізичний, електричний і тепловий облік вузла MANET Silvus StreamCaster, через який
кожен літак родини Fischer 26 спілкується з іншими і з наземною мережею, двох його антен-штирів і
інтерфейсу MAVLink 2, що працює поверх нього. Додано в ред. 10 за вказівкою власника від
2026-10-07 (сторінка F.LE-MSH, вимоги R-MSH-1 до R-MSH-12).

**Навіщо він.** До ред. 10 у пакеті не було вузла mesh-мережі: 26E-LE мав лише власну лінію
915 МГц (`sys.C2_LINK`). Вузол є платформним елементом, як комплект ідентифікації. Він враховує
масу, бортове енергоспоживання, тепло і час у зоні та змінює замикання за гілками (розділ 3.4).

**Як розраховує пакет.** Маса по деталях (вузол і кріплення оцінено, траси джгутів за таблицею
розміщення за формулою AWG); споживання на шині 12 В від нижньої і верхньої меж виробника, середнє
значення ASSUMED на середині; час у зоні за функцією профілю польоту шару 1 (14.1 с на ват); температура
корпусу зі зосередженої мережі при коефіцієнті з тепловим мостом через кронштейн і при коефіцієнті
в нерухомому повітрі, проти межі +85 °C стандартного SC4400E (редакція даташиту 2026 року);
потік MAVLink 2 повідомлення за повідомленням з 13-байтовим підписом у кожному кадрі. Два
чвертьхвильові штирі стоять на верхах балок на першій станції, що виконує правила відстані до
купола, пілонів, місць ідентифікації та антен C2/GNSS.

| Результат | Значення |
|---|---|
| Маса комплекту | 452.2 г (апаратура 338.0 г, траси 114.2 г): вузол 258 г (стандартний одноканальний SC4400E), кріплення 40 г, два штирі з кронштейнами по 20 г, дві коаксіальні лінії по 42.5 г, живлення 12 В 14.4 г, Ethernet до ядра SDR 14.8 г; варіант вирішено 2026-10-07: стандартний одноканальний SC4400E, 258 г, від -40 до +85 °C, 9-20 В (1,134 г і +65 °C з даташиту 2021 року замінено новішими даними, це не поточний стандартний варіант); двоканальний був би 288 г (+30 г), не враховано; R-MSH-11 ВИКОНАНО, замовлення на закупівлю називає SKU, а Silvus підтверджує |
| Розміщення | вузол у головному відсіку на лотку авіоніки (x 0.89 м); штирі на верхах балок при x 2.21 м, y +/-0.82 м, довжина 0.250 м (0.25 м на 300 МГц), відстань між ними 1.63 м |
| Споживання на шині 12 В | 8.0 Вт лише прийом в EMCON-0 (передавання заборонене); 17.4 Вт прийняте середнє там, де передавання дозволене (положення середнього ASSUMED); 26.7 Вт верхня межа при налаштуванні 2 Вт |
| Час у зоні | 14.1 с на ват бортового споживання; вузол коштує близько 245 с (нижня межа сама 113 с) |
| Тепло, спекотний політ, середнє споживання | корпус 78 °C з тепловим мостом через кронштейн (+7 K до 85 °C), 124 °C у нерухомому повітрі (-39 K) (R-MSH-8 ВІДКРИТО, стенд) |
| Тепло, спекотна витримка на землі (повітря 67.1 °C) | передавання заборонене 82 °C (+3 K); при середньому споживанні 98 °C (-13 K). Правило: на землі вузол живиться лише із забороненим передаванням і наземним вентилятором на вході відсіку (тим самим, що для PAY-20); робота на землі при середньому споживанні не дозволена. Стенд вимірює корпус з вентилятором (R-MSH-9 ВІДКРИТО, стенд) |
| Холод | повітря відсіку -46.5 °C при вмиканні на 6.5 K нижче межі вузла -40 °C; на нижньому споживанні корпус потім тримає -31.4 °C. Вирішено: наземний прогрів, без нагрівача і без додаткової маси; вузол лишається вимкненим, доки повітря лотка авіоніки не буде на рівні -35 °C або вище за наземним зондом (на 5 K вище межі -40 °C, запас ASSUMED); рядок черги на старт іде в ATP і в контрольний перелік операцій, а холодне витримування на стенді це доводить; плівковий нагрівач з термостатом є запасним варіантом, якщо витримування не пройде (R-MSH-10 BOOKED) |
| Підписаний потік MAVLink 2 | 16.4 кбіт/с (власний 12.4 плюс 8 сусідів, повторно опублікованих як ADSB_VEHICLE, 4.0); підпис додає 3.8 кбіт/с; 2.2% послідовного каналу польотного контролера до ядра 921,600 бод |
| Ідентифікатори ліній | 0 mesh (основна), 1 власна пряма лінія апарата 915 МГц (`sys.C2_LINK`, незалежна резервна), 2 технічне обслуговування по USB |
| Таймери втрати | MESH_LOSS_TIMEOUT 5 с, BOTH_LOSS_TIMEOUT 45 с, обидва ASSUMED |
| Ідентифікатори систем і компонентів | пропозиція: ретранслятор 1-19, 26E 20-39, 26E-LE 40-59, наземні 250-255; автопілот 1, маршрутизатор ядра SDR 191, міст UDP 240, вузол mesh як радіо 68 |
| Вимоги | 2 BOOKED (R-MSH-1, R-MSH-10), 8 ВИКОНАНО (R-MSH-2 до 7, 11, 12: геометрія, падіння напруги, послідовний канал, варіант), 2 ВІДКРИТІ (R-MSH-8, R-MSH-9, обидві на стенді) |
| Аудит | X-38 (маса вузла: `msh` проти `mass` і рядків `mfg` 26ELE-787 до 789) і X-39 (навантаження вузла: `msh` проти `sys`) PASS |

**Обмеження.** D7 діє: дальність, бюджет лінії, коефіцієнт підсилення чи діаграма антени не
рахуються. Цифри дальності та пропускної здатності з енциклопедії є лише цитованими
твердженнями (MANET 40 Мбіт/с, менше 45 мс, перезбіжність 5-30 с, з опублікованих даних Silvus;
перший прочитаний розділ цитував MANET 2 Мбіт/с, тож енциклопедія суперечить сама собі). Обидва її
розділи (керування Sten 26, LTE mesh C2) тепер прочитано; жоден не дає маршрутизації MAVLink,
ідентифікаторів систем чи подробиць підпису, тож план ідентифікаторів лишається ПРОПОЗИЦІЄЮ.
Підпис обов'язковий: підпис 13 байтів, ключ 32 байти; маршрутизатор не приймає з mesh нічого
непідписаного. Еталонний код цього маршрутизатора тепер існує (`toolkit/mesh_router_ref.py`, чистий
Python на pymavlink 2.4.50, з 11 тестами, що проходять, у `toolkit/test_mesh_router_ref.py`, і імітація лише логіки маршрутизатора в петлі на чистому Python (`toolkit/mesh_sim.py`: без радіо, без моделі часу mesh, без цифр дальності чи швидкості, D7)):
розбір MAVLink 2, перевірка підпису, вікно повторів, білий список за класом джерела, команди сусідів
ніколи не пересилаються, обмеження частоти, позиція сусіда повторно публікується як ADSB_VEHICLE,
контроль MESH_LOSS і BOTH_LOSS. Це лише еталон: не скомпільований для літака, не запущений у SITL,
не на ядрі SDR, не на стенді, без видачі ключів. Стандартний mavlink-router нічого з цього не має;
українська сторона переносить і доводить це. Він не входить до збірки з 18 модулів, збірка і тести
його не скануюють. 26E-LE не має Starlink, і розділ Sten 26 підтверджує, що вона навмисно
незалежна від Starlink і має широкосмугову лінію: за межею найближчого ретранслятора лишається лише
лінія 915 МГц. LTE не додається (вирішено): порядок ліній в енциклопедії такий: MANET, LTE (Quectel
RM500Q-GL, EUR 125 на дрон плюс EUR 10 на місяць, маса і живлення не наведені), LTE країни
перебування, потім GNSS з огинанням рельєфу; AES-256 охоплює лише MANET, а транспорт LTE не
шифрований, якщо поверх нього не накласти VPN; 26E-LE зберігає власну лінію 915 МГц як незалежну
резервну. Інженерний прапорець: цитована перезбіжність 5-30 с (цитоване твердження, CITED, D7, нічого не виведено) ставить MESH_LOSS_TIMEOUT 5 с на
нижню межу цього діапазону (перезбіжність може перевести низхідну лінію на лінію 1 і назад; це
безпечно), а BOTH_LOSS_TIMEOUT 45 с (FS_LONG_TIMEOUT 45) дорівнює верхній межі цього діапазону плюс 50
відсотків (ASSUMED, рішення власника 2026-10-07), тож повторна збіжність при одночасно втраченій
лінії 915 МГц не спрацьовує довгу аварійну дію. Ціна: на станційному крейсері 17.90 м/с (сторінка ops) аварійна дія спрацьовує на 15 с пізніше: 806 м польоту замість 537 м після останнього серцебиття. Власник і далі замінює
обидва після вимірювання на стенді. Вирішено: варіант вузла і холодний пуск. Рішення, яких
модуль не може ухвалити: чи тихий апарат (EMCON-0) залишає mesh-мережу, чи далі ретранслює, і
середнє споживання, яке власник замінить стендовим вимірюванням.

**Де.** `fischer26ele_msh.py`, `gen_26ele_msh_page.py`, `out/pages_fischer26ele_msh.md`.

---

## 4. Як перевіряється проєкт

| Перевірка | Команда | Останній зафіксований результат | Що доводить | Чого не доводить |
|---|---|---|---|---|
| Маніфест | `sha256sum -c FROZEN-26E-MANIFEST.txt` | 17 з 17 збігаються | Файли замороженого 26E побайтово ідентичні зафіксованому набору | Що сам 26E правильний |
| Збірка | `python3 build_all.py` | 40 кроків OK; 20 модулів, `selfcheck()` PASS; 20 сторінок | Кожен модуль працює детерміновано, його внутрішні тотожності виконуються, кожна сторінка згенерована з коду | Що два модулі узгоджені між собою |
| Тести | `python3 test_26ele.py` | 64 тести OK | Структура пакета, заморожений батько, правила узгодженості, сканування обсягу D7, ліцензійне повідомлення | Фізичну правильність будь-якої моделі |
| Твердження | `python3 provable_claims.py --check` | 120 з 120 підтверджено | Ключові числа перераховуються другим шляхом | Що вхідні дані правильні |
| Аудит | `python3 audit_crosscheck.py` | 42 перевірки: 16 PASS, 26 FAIL, плюс 7 дубльованих літералів; 33 чинні суперечності; код виходу 0 (нові X-38 і X-39, маса і навантаження вузла mesh, PASS) | Де модулі розходяться щодо тієї самої величини, з переліком і арбітражем у `26ELE-CROSS-AUDIT.md` (22 вирішено арбітражем, 3 вимоги, 1 відкрита проєктна відмова) | Яка сторона права; FAIL є інформацією, а не помилкою збірки |

Жодна з перевірок не є вимірюванням. Кожна вимога (R-...-LE-n) з критерієм приймання є
випробуванням, яке перевірить фізичний апарат.

---

## 5. Відомі обмеження і відкриті питання

Взято з `26ELE-COMPLETION-STATUS.md`, `26ELE-BUILD-STATE.md` розділ 6 і
`26ELE-DESIGN-REPORT.md` розділ 4.

| Пункт | Стан |
|---|---|
| Комплект ідентифікації (`idn`) | Запас у спеку ВІДКРИТО (R-IDN-6, стенд); запас на морозі, відстань до строп і до C2/GNSS ВИКОНАНО на папері (R-IDN-7, 8, 9), лише геометрія і нагрівач; маяк в EMCON-0, ворота «закрито за замовчуванням», обробка застарілих поручительств і FRIENDLY_GUARD_DEG потребують рішень власника (`26ELE-HANDOVER-2026-10-06-RESPONSE.md`) |
| Мінімум часу в зоні і його межа зростання (R-mass-LE-5, R-mass-LE-9) | НЕ ВИКОНАНО: 3.376 год проти 3.42 год (-157 с, близько 1.3%), межа -0.538 кг. Вузол mesh переводить кількість за часом у зоні на 4 гілки (63.657 кг), що перевищує межу катапульти на 0.845 кг; ред. 10 приймає найбільшу кількість гілок, яку приймає катапульта (3). Власник підтвердив цей запасний варіант 2026-10-07; НЕ ВИКОНАНО є прийнятим відхиленням (альтернативи, межа, піднята на 0.85 кг, маса, знята деінде, зменшення споживання вузла чи нижчий мінімум, не обрано) |
| Відповідність маси 26E (R-mass-LE-4) | НЕ ВИКОНАНО, відхилення прийняте власником: +1.116 кг понад 61.573 кг у 26E; кваліфіковані випадки навантаження 26E треба перекваліфікувати при 62.688 кг |
| Накладка формується разом в одному циклі затвердіння (R-STAB-LE-7) | Потребує згоди виробника; склеювання з нульовою передачею зсуву дає 12.78 Гц і порушує межу 16.68 Гц і лінію 15.16 Гц |
| Дренажний отвір носа (аудит X-25, проєктна відмова 8) | `ops` вимагає 8.77 см² (не менше 9 см² у R-ops-LE-10); `lam` тепер пропонує засувний запобіжний клапан 12 см² (R-LAM-LE-9), герметичний у польоті, тож X-25 проходить на папері. X-25b НЕ ПРОХОДИТЬ: межа панелі 212 Па дорівнює зовнішньому розрідженню на смузі черева при V_D (0.60 x q, q 353 Па), тож на череві клапан не має вікна відкриття; при розкиді тиску відкриття +/-20 % (ASSUMED) номінальний тиск відкриття не більший за 177 Па, а місце може мати не більше 0.40 x q, його обирає керівник з міцності за виміряним Cp. Маса клапана близько 8 г, ESTIMATED, не враховано. Закривна панель без змін: герметична і заподлицо. Єдиний пункт аудиту з висновком "відкрита проєктна відмова" (тепер: місце клапана) |
| Вузол mesh (`msh`) | 2 BOOKED, 8 ВИКОНАНО, 2 ВІДКРИТІ. R-MSH-8 спекотний політ ВІДКРИТО, стенд (корпус 78 °C, +7 K до межі 85 °C); R-MSH-9 спекотна витримка на землі ВІДКРИТО, стенд (передавання заборонене і наземний вентилятор; 82 °C, +3 K); R-MSH-10 холодний пуск BOOKED (наземний прогрів, повітря лотка на рівні -35 °C або вище, без нагрівача і без маси; доводить холодне витримування на стенді); R-MSH-11 варіант ВИКОНАНО (стандартний одноканальний SC4400E, 258 г, +85 °C; замовлення на закупівлю називає SKU, а Silvus підтверджує); LTE вирішено не додавати; Starlink немає (підтверджено); EMCON-0 і mesh лишається рішенням власника; маршрутизатор має лише еталонний код (`toolkit/mesh_router_ref.py`); D7 |
| Повторні розрахунки шару 3 на 3 гілках | `install`, `prop`, `loft`, `lam`, `sd`, `env`, `sys` досі на стані шару 1 |
| Відкриті проєктні відмови | 1 співіснування з C2 в одному діапазоні (тепер дві лінії); 2 інтенсивність катастрофічних небезпек; 3 батьківське правило частоти зрізу крену (потрібно 21.87 рад/с, допустимо 6.07); 4 тепло підсилювачів у носовому відсіку; 5 лоток при +50 °C проти ATP PAY-20 (проходить лише з наземним вентилятором 1.0 м/с); 7 боковий вітер 3.48 м/с проти 8; 8 носова вентиляція (місце клапана). Відмову 6 (нижня межа запобіжника) закрито в похідному апараті |
| Інші відкриті питання | пружний пік тангажу (-7.11 дБ, перенастроювання x0.902); стрибок балансування при ввімкненні тяги 2.51 град. проти 2; передній лоток на плечі 250 мм (перерахувати); обмотка 158.8 °C проти 150 °C; складання підвісу 1.30 с; парк 6 проти 5; башмак 5,521 Н проти 5,303 Н |

Прийняті значення (ASSUMED), від яких залежать результати:

| Значення | Де впливає |
|---|---|
| SHEAR_KD 0.95 | нижня межа частоти основи в `stab` |
| Співвідношення передачі підвісу 5x (прийняте власником для настроювання прототипу) | передача 3.92 Гц у `stab` |
| Тривалість обледеніння 20 хв | запас 1.06 нижньої межі запобіжника 48.3 Н над 45.4 Н |
| Клей 0.70 ГПа / 0.20 мм | оцінка склеєної накладки в `stab` |
| Крива S-N підвіски лотка | 5.8e+04 вильотів у `flutter` |
| Висота Fig. 7 прочитана як AGL | значення sigma в `stab` |
| Курс EUR/USD 1.1225 (2026-10-02) | ціни `mfg` |
| Кожен рядок типових деталей корисного навантаження | `pay`, `mass` |
| Середнє споживання вузла mesh 17.4 Вт (посередині між нижньою межею 8 Вт і верхньою 26.7 Вт) | `msh`, бортове споживання `sys`, час у зоні |
| MESH_LOSS_TIMEOUT 5 с, BOTH_LOSS_TIMEOUT 45 с | `msh` |
| Ціна вузла mesh від USD 3,000 до USD 9,000 | вартість `mfg` |

У пакеті нічого не виміряно: жодного елемента, зразка, деталі на вагах, вібростенда, скидання чи
польоту.

---

*Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.*
