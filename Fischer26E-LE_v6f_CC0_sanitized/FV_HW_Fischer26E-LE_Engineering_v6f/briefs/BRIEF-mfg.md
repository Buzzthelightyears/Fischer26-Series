# BRIEF — module `mfg` : the production package for a THIRD-PARTY manufacturer (WAVE 2 — guarded imports of every sibling; say which) — EXPANDED

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The 26E-LE is the family member a third party will build. This module is the package's
largest deliverable and feeds `26ELE-MANUFACTURER-HANDOVER.md` directly. `mfg26e` holds the
26E's drawing tree, process plan, tooling, BOM, cost split, GD&T, stack-ups and ATP: import
all of it; the common parts ARE those rows.

## 1. Common-part list and the delta drawing tree
* Walk `mfg26e.drawing_tree()` and `mfg26e.bom_rows()`: classify every drawing COMMON
  (unchanged, same number), MODIFIED (same part, a new dash number: e.g. the pod with the
  closure panel bonded, the nose with the tray hangers), DELETED (turret ring, Starlink
  mount), NEW (26ELE-xxx: closure panel, forward module, tray, hangers, pylon fuse, DOM
  doubler, SDR tray, nose bus, pylon cable sets, the identification set, the mesh node set). Publish `COMMON_PARTS`, `DELTA_TREE`
  with parent numbers, and the count of each class — the commonality fraction by mass and
  by part count.

## 2. BOM at three cost tiers, with supplier part numbers
* Every row: dwg, name, qty, kg (from `mass`'s composed statement — row for row, as the 26E's
  A-14), material, MAKE/BUY, and for BUY a supplier part number at three tiers (lo / mid / hi
  — e.g. cells, connectors, converters, cable, bolts, bag, cutters, servos, motor, ESC): the
  part-number STRING is a cited catalogue identity, the price band is stated with its source
  date. Where no catalogue part exists (the Si-anode cell: quote-only) say so on the row.
  Group sums, unit cost per tier, a 10-unit lot with the 26E's Wright curve; the delta
  against the 26E's unit cost (`mfg26e`'s). Payload LRUs (gimbal, DOM, SDR core) are
  INTEGRATOR-FURNISHED rows: mass and interface only, no price.

* `stab` wiring: BOM 26ELE-761 carries `lam.M_FUSE_PAIR + stab.DM_ADOPTED` (round 2: the 12-ply adapter plate and
  4 extra plies on each 4-ply wing pad, 0.0927 kg both pylons), its layup hours and price from `stab.variant_cost`; ATP PAY-3
  (pylon mass each) includes half of the stab plies. The row's mass equals `mass`'s stab part.

## 3. Tooling: reuse vs new
From `mfg26e.tooling_rows()`: every 26E tool REUSED as is, MODIFIED (the belly mould's
turret-well insert replaced by a closure-panel jig), NEW (panel mould, tray jig, forward
module fixture, pylon fuse calibration rig, GNSS-port isolation test fixture). Masses,
costs, hours to make.

## 4. Operations with hours
`mfg26e.part_hours`, `labour_by_group` on the common parts; new operations for every NEW/
MODIFIED part with hours per the parent's rates; the ATP hours; a Gantt-style sequence
(text) with the critical path and the elapsed days per aircraft.

## 5. GD&T and stack-ups
The parent's callouts that still matter (tail incidence, root, booms, shoe, prop bulkhead)
plus the new: the closure-panel flushness (R-LE-PANEL, a tolerance on the OML step), the
pylon pad angle (the slew axis vs the wing reference), the tray position vs the keel
bulkhead, the DOM pad. Stack-up of the forward module in the well (cells + holders + film +
tray + panel) against the well's inside dimensions from `loft` (or `sd`'s stations).

## 6. ATP — a number on every line
Every `mfg26e.atp_lines()` line that applies to a common part (same number, or the
26E-LE's mass/CG from `mass`), plus the PAY- lines of `26ELE-NOT-IN-SCOPE.md` §2.8: delivered
tray and pylon mass/CG, bus voltage and ripple under the EMCON-3 load, GNSS-port isolation
with a test source at the stated level, each interlock (sensor, threshold, action), pylon
fuse pull within `sd.FUSE_LO..FUSE_HI`, slew-torque reaction at `sd.T_SLEW`, tray thermal
soak at +50 C to `install`'s limit, pack capacity at +25 and -20 C (as built: the joined 12S21P), wing proof to
`sd.N_LIMIT_POS` with `flutter`'s tip-deflection band, panel bond pull. Publish `ATP_LINES`;
selfcheck asserts every line has lo/hi.

## 7. HANDOVER (printed section)
Plain language, for a shop that has never seen the 26E: what to order first (lead times),
what to make first (the moulds), what to measure before the first layup, which three
numbers to call the designer about if they miss, where the frozen parent's drawings live,
and the acceptance sequence. `26ELE-MANUFACTURER-HANDOVER.md` is generated from this text
plus the tables.

## 8. DELTA AGAINST THE 26E
Part count, common fraction, new tools, unit cost per tier, hours, ATP lines.

## Round 2 note
USD at `EURUSD_ECB` 1.1225 (ECB reference rate 2026-10-02, read from the ECB USD graph page, daily
sheet not fetched, ASSUMED); the parent's 1.1367 stays frozen in `fischer26e_mfg`. Round 3: the cell
and motor EUR prices are re-based to 1.1225. Tooling NRE split new (9 tools) vs modified rework (3
tools). Stab cost (`stab.variant_cost`, material plus labour) is read live. 26ELE-551 name fixed.

## Round 4 note (3-string closure, owner ruling 2026-10-06)
The BOM follows `mass.STRINGS_COMPOSED` = 3: 62.688 kg, 36 forward cells (26ELE-551, 12S3P, 252 cells
in the pack), keel bulkhead and main pack 20 mm aft (26E-200-1, 26E-213-1). First unit EUR 33,516 /
51,285 / 69,055 (FX re-base +68 / +113 / +159), lot-of-10 average 27,237 / 42,392 / 57,547; USD at
1.1225 first unit 37,621 / 57,568 / 77,514. ATP: ATP-1 59.55 to 65.82 kg, ATP-22 >= 4798 Wh on the
joined 21P, FM-1 2.568 to 2.838 kg (36 cells), FM-2 >= 690.9 Wh. P45B (sale USD 6.99, regular 9.99,
+43 %) is closed: the builder sources it at best price; its first-unit mid effect (+EUR 3,536) is
information only.

## Round 5 note (rev 10, mesh node, 2026-10-07)
`msh` adds three BOM lines, 92 in all (89 before): 26ELE-787 mesh node with mount (Silvus StreamCaster
4400 Enhanced class, 0.298 kg, EUR 2,673 to 8,018 from an ASSUMED USD 3,000 to 9,000, quote only,
ITAR), 26ELE-788 two whips (0.040 kg, EUR 27 to 80), 26ELE-789 harness M1 to M4 (0.114 kg, EUR 22 to
53). Their sum, 0.452 kg, equals `msh.M_SET_KG` and `mass`'s composed part (audit X-38). Drawing tree
116 (46 new, 21 re-issued, 4 struck, 49 unchanged); avionics group 20 lines, 5.603 kg, EUR 7,081 to
17,556. BOM mass 62.688 kg. First unit EUR 33,516 / 51,285 / 69,055 (30,712 / 45,744 / 60,776 before;
the node's price is the reason), lot-of-10 average 27,237 / 42,392 / 57,547; touch hours 274.44 h
first unit, 159.95 h tenth. The acceptance list stays at 91 lines: the module has no ATP line for the
node (case temperature on the bench, signed MAVLink 2 bench run, whip drop test are the designer's to
issue; `26ELE-MANUFACTURER-HANDOVER.md` section 10, item 11).

## selfcheck()
BOM mass = `mass`'s composed statement within a stated tolerance; every ATP line numeric;
costs positive and lo <= mid <= hi; commonality fractions in [0,1]; every parent drawing
classified exactly once; stack-up arithmetic closes.
