# Fischer 26E-LE: Step-by-Step Construction Guide

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Workshop build guide for the Fischer 26E-LE (twin-boom pusher, catapult-launched,
parachute-and-airbag recovered, battery-electric). Part 1 is in English, Part 2 is the same
content in Ukrainian with the same numbering and tables.

Every number in this guide is read from the package: `26ELE-MANUFACTURER-HANDOVER.md`
(primary), `out/pages_fischer26ele_mfg.md`, `out/pages_fischer26ele_lam.md`
(`fischer26ele_lam.py`), the `install`, `loft`, `stab`, `pay`, `rec`, `ops`, `sys`, `env`, `mass` and
`msh` pages of the 26E-LE, and the frozen parent pages `out/pages_fischer26e_mfg.md` and
`out/pages_fischer26e_lam.md`. Where the package gives no value, the guide says so. If this
guide and a module disagree, the module is right (the same rule the handover states for itself).

The RF payload (SDR core internals, mast gimbals, dorsal mast DOM) is treated as a black box:
mass, mount, cable, heat. The mesh datalink node (Silvus StreamCaster class, whips, runs) is
treated the same way (step 4.22a). This guide contains no RF design or RF performance content
(D7).

---

# PART 1: ENGLISH

## 0. Scope, prerequisites, common and new

### 0.1 Status of the design

- TRL 2. Nothing has been built, weighed, tested or flown. Every first article is a prototype.
- The prototype builder tunes and qualifies (section 6). The designer owns every open item in
  section 6.3; the shop cannot close them.
- No landing gear: launch is from a pneumatic catapult rail through the catapult shoe, recovery
  is by a reefed cross canopy and an airbag.

### 0.2 What you are building

| Item | Value | Source |
|---|---:|---|
| Aircraft mass, full set (BOM sum = composed statement) | 62.688 kg | handover 1, mfg 1 |
| Make / furnished split | 60.7923 kg / 1.8962 kg | mfg listing header |
| Parent 26E mass (BOM) | 61.611 kg | handover 1 |
| Pack | 12S21P: main 12S18P (216 cells) + forward 12S3P (36 cells), 252 cells | handover 1, 3 |
| Pack usable energy (composed) | 4,935 Wh | mass page, ops page |
| Station time on the full chain, with trim | 3.376 h, 157 s under the 3.42 h floor (R-mass-LE-5 NOT MET) | mass 5, 12 |
| Launcher ceiling margin, hot-and-high corner | +0.123 kg (62.688 of 62.812 kg) | mass 3 |
| Mesh node set (Silvus StreamCaster class) | 452.2 g; 17.4 W mean at the 12 V rail | msh |
| Drawings in the tree | 116 (parent 74) | handover 2 |
| BOM lines | 92 | handover 4 |
| GD&T callouts | 14 (9 kept, 5 new) | handover 3 |
| Acceptance lines | 91 (26 unchanged, 30 re-limited, 35 new), 45.5 h | handover 8 |
| Touch hours, first unit / tenth unit | 274.44 h / 160.0 h | handover 6 |
| Build calendar, one unit | 16.27 working days (8 h days, 2 people on the bench) | handover 6 |

String count. The station-time count is 4 strings (12S22P, 5,170 Wh, 63.657 kg, 3.456 h on
station). With the mesh node in the statement (0.452 kg, 17.4 W) it breaks the launcher ceiling
by 0.845 kg, so the owner's rule "station-time floor first" cannot be met. The package adopts the
most strings the launcher accepts: 3 (12S21P, the pack built in this guide). Cost: the station-time
floor is missed by 157 s (R-mass-LE-5 NOT MET) and the station-time growth gate is -0.538 kg
(R-mass-LE-9 NOT MET). The owner confirmed this fallback on 2026-10-07 (package decision of
2026-10-07 on top of the 2026-10-06 ruling; both requirements stay NOT MET as an accepted
deviation); a different ruling would change the pack and this guide (section 6.3, item 13).

### 0.3 Prerequisites

1. The frozen 26E drawings (`fischer26e_mfg.py` section 2, `out/pages_fischer26e_mfg.md`), pinned
   by checksum in `FROZEN-26E-MANIFEST.txt`. Nothing in the 26E-LE edits them.
2. The 26E-LE delta tree, BOM and ATP in `out/pages_fischer26ele_mfg.md`.
3. Written shop acceptance of the co-laid wing pad (R-STAB-LE-7) BEFORE the first wing is laid
   (step 4.5). This is the one open item on the shop's side.
4. Interface rows of the BOM sent to the integrator on day 1, with a request for the
   furnished-LRU delivery date (handover 6).
5. The pre-layup measurements of step 4.1 all passed.

### 0.4 Common with the 26E parent (built exactly as the 26E)

| Class | Drawings | Parts | Mass kg |
|---|---:|---:|---:|
| COMMON (same number, same part) | 49 | 45 | 41.183 |
| MODIFIED (same part, new dash number, e.g. 26E-211-1) | 21 | 12 | 14.667 |
| DELETED | 4 | 4 | 0.000 |
| NEW (26ELE-nnn) | 46 | 44 | 6.838 |

COMMON plus MODIFIED is 0.891 (89 %) of the LE mass; COMMON by part count is 0.446.

Built to the 26E drawings as they stand: wing pair 26E-100 (15.249 kg), tail group 26E-300
(5.527 kg), main 12S18P pack module (216 cells), motor, propeller, ESC, servos, avionics,
catapult shoe, the recovery items not re-sized, pitot probe and heater controller.

One exception on the wing: the two pylon hardpoint pads carry 4 extra plies each (4-ply pad to
8-ply pad, co-laid, step 4.5). The wing stays classed COMMON; this layup change is not a drawing
change in the tree.

### 0.5 What is new or modified

| Class | Drawing | What changes |
|---|---|---|
| MOD | 26E-000-1 | GA re-issued: turret well closed, forward module and SDR tray |
| MOD | 26E-200-1 | pod installation: well closed by the panel; keel bulkhead and main pack 20 mm aft |
| MOD | 26E-211-1 | pod shell halves: turret aperture closed, panel land cut |
| MOD | 26E-213-1 | gimbal/pack bulkhead re-stationed 20 mm aft, whole-disc doubler |
| MOD | 26E-500-1 | battery pack: main 12S18P module unchanged plus a 12S3P forward module |
| MOD | 26E-700-1 | payload installation: SDR tray, mast-gimbal pylons, DOM |
| MOD | 26E-703-1, 26E-704-1 | mast gimbals and DOM: integrator-furnished LRUs |
| MOD | 26E-800-1, 26E-802-1 | avionics and harness: loom loses 17.8 m and gains 35.0 m of runs |
| MOD | 26E-804-1 | umbilical rated for 476 W ground power (26E 391 W) |
| MOD | 26E-900-1 | environmental kit: turret heaters out, SDR tray film in |
| MOD | 26E-010-1, 26E-020-1 | GD&T drawing and ATP re-issued |
| MOD | 26E-600-1, 601-1, 603-1, 606-1, 607-1, 608-1, 612-1 | recovery parts re-sized at the LE mass |
| DEL | 26E-701, 26E-702, 26E-903, 26E-904 | turret, Starlink Mini and mount, turret window heater, turret base heater film |
| DEL | tool | turret-ring drill jig |
| NEW | 26ELE-211, 212 | turret-well closure panel, 8 captive M4 quarter-turn fasteners |
| NEW | 26ELE-231 to 236 | tray hangers, bulkhead pad doublers, keel-bulkhead doubler, tray floor, 4 x M5 bolts, straps |
| NEW | 26ELE-550 to 560 | forward pack module 12S3P, 36 cells |
| NEW | 26ELE-750, 754, 756, 757, 911 | SDR tray assembly: enclosure, milled heat sink, ram-air duct, heater film |
| NEW (furnished) | 26ELE-751, 752, 753, 758 | SDR core internals, interface and mass only |
| NEW | 26ELE-761 | pylon fuse adapters (2): spigot, socket, 12-ply plate, breakaway pin |
| NEW | 26ELE-771 | DOM doubler pads (4) |
| NEW | 26ELE-811 to 817 | cable sets and connectors: nose bus, pylon sets, dorsal set, data links, C2 coax, 6 connectors, 7 SMA jacks |
| NEW | 26ELE-781 to 786 | identification set: radios, host, whips, converters, harness, film heaters |
| NEW | 26ELE-787 to 789 | mesh datalink node set: node with mount, 2 boom-top whips, harness M1 to M4 (2 coax, 12 V feed, Ethernet to the SDR core) |

## 1. Materials and consumables

### 1.1 Laminating materials (from the parent `lam` and `mfg` pages)

| Material | Specification in the package | Source |
|---|---|---|
| Carbon twill | T700 class, 200 g/m^2 dry, cured ply 0.247 mm, 0.352 kg/m^2 per cured ply; ply thickness within +/-10 % (R-LAM-1) | parent mfg 2, parent lam |
| Carbon UD | T700S UD, 0.352 kg/m^2 per cured ply, 0.247 mm/ply | parent mfg 2, parent lam 3 |
| Core | PMI foam, 51 to 52 kg/m^3 class (Rohacell 51 WF class), rated >= 103 C, core shear >= 0.46 MPa at the soak (R-LAM-7); not PVC | parent lam |
| Laminating resin | epoxy, dry Tg >= 120 C and wet Tg >= 100.1 C by DMA (R-LAM-5); the family resin with dry Tg 85 C fails | parent lam R-LAM-5 |
| Structural adhesive | toughened two-part epoxy paste, room-temperature cure, Loctite EA 9394 class; lap shear B-basis >= 11.5 MPa flight, 8.2 MPa soak, dry Tg >= 100 C (R-LAM-8); new LE bonds are checked at 8.15 MPa soaked | parent lam 6, LE lam |
| Boom tubes | bought roll-wrapped prepreg, [45w]1 [0]10 [45w]1, wall 1.44 mm, to R-LAM-10 | parent lam 5 |
| Tooling resin (molds) | HDT >= 120 C (R-MFG-1) | parent mfg |
| External finish | solar absorptance <= 0.40 (R-LAM-6), light grey adopted | parent lam |
| Pack potting | 3M Scotch-Weld DP420 (low tier) | handover 4 |
| Pylon breakaway pin wire | 6061-T6 wire, 0.42 mm diameter, stocked to 0.01 mm | LE lam 2c |

Fiber volume >= 0.45, voids <= 3 % (ASTM D3171) on every panel (R-LAM-1).

Total ply area, core area and bagging area for the LE set: the parent's 26E parts total 48.44 m^2
of ply, 14.53 m^2 of core and 18.43 m^2 of bag (parent mfg 2). The added LE ply area: not
specified in the package: builder to define. Bagging film, peel ply, breather, release agent,
mixing and dosing equipment: not specified in the package: builder to define.

### 1.2 Bill of material (92 lines, 62.688 kg)

Status key: CITED (dated page price), SERIES (catalog family: confirm the ordering suffix
before a purchase order), QUOTE (no catalog part), RAW (stock), PRINT (made to print),
FURNISHED (integrator's, interface and mass only, no price). Class: COM common, MOD modified,
NEW new. kg is the line total.

| Id | Qty | kg | Class | Status | Item |
|---|---:|---:|---|---|---|
| 26E-100 | 1 | 15.249 | COM | - | wing pair, as laid (incl. flutter balance masses) |
| 26E-200-1 | 1 | 4.937 | MOD | - | pod: shell, frames, gimbal bulkhead, carry-through, pads |
| 26E-218 | 1 | 0.223 | COM | - | wing-body fillet, r 30 mm, both sides |
| 26E-220 | 1 | 0.206 | COM | - | keel beams + floor under the pack |
| 26E-221 | 1 | 0.073 | COM | RAW | pack rails, 2 x aluminum angle |
| 26E-222 | 1 | 0.060 | COM | SERIES | straps + buckles |
| 26E-223 | 1 | 0.040 | COM | SERIES | hatch latches |
| 26E-300 | 1 | 5.527 | COM | SERIES | tail group: h-tail, fins, sockets, tail posts, booms |
| 26E-950 | 1 | 0.250 | COM | - | catapult shoe (machined 7075) |
| 26E-190 | 1 | 0.000 | COM | - | adhesive + paint (materials only; mass inside the rows above) |
| 26E-191 | 1 | 0.000 | COM | SERIES | fasteners, inserts, hinges, bushings |
| 26E-501 | 216 | 13.392 | COM | QUOTE | cells, 216 + 5 % spares, Si-anode 21700, 370 Wh/kg class |
| 26E-502 | 4 | 0.674 | COM | PRINT | cell holders, 4 printed plates |
| 26E-503 | 1 | 0.638 | COM | RAW | nickel collectors + copper bridges + leads |
| 26E-504 | 1 | 0.160 | COM | QUOTE | BMS board + contactor + balance harness |
| 26E-511 | 1 | 0.240 | COM | - | enclosure, 2-ply carbon + insulating liner |
| 26E-512 | 1 | 0.047 | COM | SERIES | insulation at env's 5 mm |
| 26E-513 | 1 | 0.080 | COM | SERIES | heater film |
| 26E-514 | 1 | 0.150 | COM | SERIES | potting, adhesive, fasteners |
| 26E-515 | 1 | 0.015 | COM | SERIES | main connector, pack half |
| 26E-410 | 1 | 1.572 | COM | QUOTE | motor, R-PD-MOTOR outrunner |
| 26E-411 | 1 | 0.171 | COM | QUOTE | propeller, folding, 32 in |
| 26E-412 | 1 | 0.097 | COM | - | mount plate + standoffs + bolts |
| 26E-414 | 1 | 0.111 | COM | - | motor bulkhead, sandwich |
| 26E-415 | 1 | 0.200 | COM | QUOTE | ESC |
| 26E-416 | 1 | 0.150 | COM | - | ESC heatsink + ram duct |
| 26E-801 | 1 | 0.450 | COM | SERIES | avionics: Jetson Orin NX + carrier, FC, GNSS, air data, RC |
| 26E-804-1 | 1 | 0.030 | MOD | SERIES | ground-power umbilical, aircraft side |
| 26E-803 | 1 | 0.850 | COM | SERIES | servos (5, UAV industrial, 150 g) + linkages |
| 26E-600-1 | 1 | 2.805 | MOD | SERIES | canopy cloth (MIL-C-7020 Type I, 1.1 oz) |
| 26E-601-1 | 1 | 1.708 | MOD | SERIES | suspension lines, 24 x MIL-C-5040 Type II |
| 26E-602 | 1 | 0.022 | COM | SERIES | riser 1.0 m, MIL-W-4088 Type IV |
| 26E-603-1 | 1 | 0.059 | MOD | SERIES | bridle legs 1.09 + 1.57 m, MIL-W-4088 |
| 26E-604 | 1 | 0.060 | COM | - | swivel |
| 26E-605 | 1 | 0.080 | COM | - | bridle attachment fittings (2) |
| 26E-606-1 | 1 | 0.439 | MOD | SERIES | reefing: 48 rings, 3 reefing lines, 6 cutters |
| 26E-607-1 | 1 | 0.345 | MOD | - | pilot chute D_o 1.87 m + spring |
| 26E-608-1 | 1 | 0.406 | MOD | - | deployment bag |
| 26E-609 | 1 | 0.120 | COM | - | bay hatch, latch, release |
| 26E-610 | 1 | 0.060 | COM | - | canopy release at touchdown + contact switch |
| 26E-611 | 1 | 0.050 | COM | - | sequencer, cutter firing circuit |
| 26E-612-1 | 1 | 0.773 | MOD | - | airbag 0.45 x 0.60 x 0.43 m, blower, doors, straps |
| 26E-613 | 1 | 0.080 | COM | - | nose crush block |
| 26E-902 | 1 | 0.025 | COM | SERIES | heated pitot probe less a bare probe |
| 26E-905 | 1 | 0.060 | COM | - | heater controller, sensors, wiring |
| 26E-802-1 | 1 | 1.647 | MOD | SERIES | harness loom, 26E runs that stay |
| 26ELE-811 | 1 | 0.128 | NEW | SERIES | nose bus: pack to SDR tray raw feed, forward-module power link |
| 26ELE-812 | 1 | 1.491 | NEW | SERIES | pylon cable sets L + R: 24 V feed + CAN + interlocks |
| 26ELE-813 | 1 | 0.250 | NEW | SERIES | dorsal cable set: 24 V + CAN + interlocks, coax |
| 26ELE-814 | 1 | 0.103 | NEW | SERIES | core data links and inhibit |
| 26ELE-815 | 1 | 0.022 | NEW | SERIES | C2 coax, SDR core to belly element |
| 26ELE-816 | 6 | 0.000 | NEW | SERIES | payload connectors: circular size 9 x 4, XT60-class x 1, keyed |
| 26ELE-817 | 7 | 0.000 | NEW | SERIES | SMA bulkhead jacks x 7 (pylons 2 x 3, DOM 1) |
| 26ELE-211 | 1 | 0.089 | NEW | - | turret-well closure panel: sandwich disc, bonded ring frame |
| 26ELE-212 | 8 | 0.024 | NEW | SERIES | panel fasteners, 8 captive M4 quarter-turn |
| 26ELE-231 | 1 | 0.060 | NEW | - | tray hangers (2), 16 plies QI |
| 26ELE-232 | 1 | 0.030 | NEW | - | bulkhead pad doublers (2) + adhesive + bond-flange widening |
| 26ELE-233 | 1 | 0.072 | NEW | - | keel-bulkhead doubler, whole disc, PMI |
| 26ELE-234 | 1 | 0.032 | NEW | - | tray floor, 2+2 twill on 5 mm PMI |
| 26ELE-235 | 4 | 0.019 | NEW | SERIES | tray bolts, 4 x M5 A4-70 |
| 26ELE-236 | 2 | 0.049 | NEW | SERIES | tray straps + buckles (2) |
| 26ELE-551 | 36 | 2.232 | NEW | QUOTE | forward module: cells, 36 x 21700 (3 strings x 12S) |
| 26ELE-552 | 1 | 0.106 | NEW | PRINT | forward module: cell holders, 4 printed plates |
| 26ELE-553 | 1 | 0.109 | NEW | RAW | forward module: nickel collectors + copper bridges + leads |
| 26ELE-554 | 1 | 0.100 | NEW | QUOTE | forward module: BMS sense board (slave) + balance harness |
| 26ELE-555 | 1 | 0.072 | NEW | RAW | forward module: enclosure, 2-ply carbon |
| 26ELE-556 | 1 | 0.014 | NEW | SERIES | forward module: foam insulation |
| 26ELE-557 | 1 | 0.024 | NEW | SERIES | forward module: heater film |
| 26ELE-558 | 1 | 0.025 | NEW | SERIES | forward module: potting, adhesive, fasteners |
| 26ELE-559 | 1 | 0.005 | NEW | SERIES | forward module: string fuse + holder |
| 26ELE-560 | 1 | 0.015 | NEW | SERIES | forward module: connector, module half |
| 26ELE-751 | 1 | 0.064 | NEW | FURNISHED | SDR core: SoM + carrier (4 x M3 on the tray floor) |
| 26ELE-752 | 1 | 0.076 | NEW | FURNISHED | SDR core: C2 chain (SMA in, SMA out) |
| 26ELE-753 | 1 | 0.222 | NEW | FURNISHED | SDR core: power conditioning 43 V to 24/12/5 V (36 to 50 V in, 3 fused feeds) |
| 26ELE-754 | 1 | 0.463 | NEW | RAW | SDR tray enclosure, 2 mm Al box + lid, EMI gasket |
| 26ELE-756 | 1 | 0.089 | NEW | RAW | SDR heat sink, milled fins |
| 26ELE-757 | 1 | 0.027 | NEW | PRINT | SDR ram-air duct, printed |
| 26ELE-758 | 1 | 0.016 | NEW | FURNISHED | SDR core: protection and filter module (SMA in, SMA out) |
| 26E-703-1 | 2 | 1.186 | MOD | FURNISHED | mast-gimbal LRU (2) |
| 26ELE-761 | 2 | 0.132 | NEW | RAW | pylon fuse adapters (2): spigot, socket, plate, breakaway pin |
| 26ELE-781 | 2 | 0.011 | NEW | - | identification radios: E22-400T30S (433 MHz) and E22-900T30S (868/915 MHz) |
| 26ELE-782 | 1 | 0.003 | NEW | - | identification host: ESP32-C3 board with u.FL antenna connector |
| 26ELE-783 | 3 | 0.032 | NEW | - | identification whips: 433 MHz helical, 868/915 MHz whip, 2.4 GHz whip, pigtails |
| 26ELE-784 | 3 | 0.027 | NEW | - | identification converters 12 V to 5 V (3), brackets and grommets |
| 26ELE-785 | 1 | 0.095 | NEW | - | identification harness set R1 to R7: feeds, serial runs, coax to the forward-crown whip |
| 26ELE-786 | 2 | 0.012 | NEW | - | identification film heaters with thermostat (2): the two E22 units, cold corner |
| 26ELE-787 | 1 | 0.298 | NEW | - | mesh node: Silvus StreamCaster 4400 Enhanced class, with mount plate |
| 26ELE-788 | 2 | 0.040 | NEW | - | mesh whips (2): 0.25 m quarter wave at the carrier, TNC base, bracket, grommet |
| 26ELE-789 | 1 | 0.114 | NEW | - | mesh harness M1 to M4: two coax runs, the 12 V feed, the Ethernet run to the SDR core |
| 26E-704-1 | 1 | 0.332 | MOD | FURNISHED | dorsal-mast DOM LRU |
| 26ELE-771 | 1 | 0.023 | NEW | - | DOM doubler pads (4 plies, bonded under the pod crown) |
| 26ELE-911 | 1 | 0.024 | NEW | SERIES | SDR tray heater film + NTC |
| **Total** | | **62.688** | | | 92 lines |

BOM groups: airframe 19 lines 26.941 kg; pack 19 lines 18.099 kg; propulsion 6 lines 2.301 kg;
payload 11 lines 2.629 kg; avionics 20 lines 5.603 kg; recovery 14 lines 7.008 kg; env kit 3
lines 0.109 kg.

### 1.3 Named supplier families (low tier unless noted; confirm the ordering suffix)

| Item | Low-tier family | Note |
|---|---|---|
| Cells | Si-anode 21700, 370 Wh/kg class | QUOTE; priced at 3x the Molicel INR21700-P45B (USD 6.99 CITED, 18650batterystore.com, 2026-09-27); source the P45B at best price, no design action |
| Cell holders | PA12-CF, MJF/SLS bureau | PRINT |
| BMS | custom board on TI BQ76952 plus contactor driver | QUOTE |
| Main connector | Amass XT90-S anti-spark pair | SERIES |
| String fuse | Littelfuse MIDI 0498, 58 V DC (confirm amp suffix) | do NOT use the 0287 ATO blade family: 32 V DC |
| Potting | 3M Scotch-Weld DP420 | SERIES |
| Heater film | Omega KHLV Kapton, custom | SERIES |
| Foam | PE foam 5 mm (Plastazote LD33 class) | SERIES |
| Motor | scaled T-Motor U11 II class (U11 II USD 349.90 CITED, irlock.com, 2026-09-27) | QUOTE |
| Propeller | folding 32 in, 3 blade, 0.9 pitch ratio | QUOTE |
| ESC | 200 g class HV, 14S, 150 A | QUOTE |
| Servos | UAV industrial, 150 g, -40 C | SERIES |
| Boom tubes | roll-wrapped carbon, supplier cure, to R-LAM-10 | SERIES |
| Canopy cloth / cord / webbing | MIL-C-7020 Type I 1.1 oz ripstop / MIL-C-5040 Type II / MIL-W-4088 Type IV 1 in | SERIES |
| Hook-up wire | M22759/32 PTFE, silver-plated Cu | SERIES |
| Coax | Times LMR-200-UF | SERIES |
| Mesh node | Silvus StreamCaster 4400 SC4400E Enhanced, standard single-band variant, 258 g, -40 to +85 C, 9 to 20 V (2026 datasheet; ruled 2026-10-07) | QUOTE only; price ASSUMED USD 3,000 to 9,000 (EUR 2,673 to 8,018); ITAR-controlled (the owner's compliance question); the purchase order names the SKU and Silvus confirms (R-MSH-11 MET) |
| Mesh whips | 0.25 m quarter-wave rod, TNC base, bracket, dielectric grommet | ASSUMED class price, EUR 27 to 80 for the pair |
| Circular connector | size-9, 7-pin, IP67 (LEMO 0B class) | SERIES |
| SMA jack | 50 ohm, IP67 (Amphenol RF class) | SERIES |
| Fasteners | ISO 7380 / DIN 912 A2-70 / A4-70 | SERIES |
| Quarter-turn | PEM CLS-M4 class | SERIES |

### 1.4 Order by lead time (weeks, ASSUMED until a supplier quotes)

Cells 20 to 30; motor 12 to 20; folding propeller 10 to 16; furnished LRUs 8 to 16; boom tubes
8 to 12; recovery textiles and cutters 6 to 10; carbon and resin 4 to 8; catalog parts 2 to 8.
Mesh node: lead time not specified in the package; quote only.

## 2. Tooling and jigs

| Class | Tools | EUR (low to high) |
|---|---|---|
| REUSED | wing shell molds (4, 3.08 m^2 each), h-tail molds (2), fin molds (2), pack enclosure box mold; glass layup table 2.4 x 1.2 m; web mandrels (2); frame mandrel set; keel mandrel; boom-socket / tail-post mandrel; wing assembly jig; root-fitting drill jig; tail incidence + boom alignment jig (the 0.1 deg tool); drill jigs for catapult shoe and motor bulkhead; post-cure oven (interior >= 3.64 m, 100 C +/-3 K); vacuum pump, manifold, gauges; pack line (48-channel cell grader, DC-inverter spot welder + pull tester, ESD workstation, battery fire cabinet + AVD extinguisher + sand trays, 500 V insulation tester + hi-pot, 12S cycler 30 A + blast screen, thermal camera); whiffletree proof rig; catapult-shoe pull rig; three-point scales (3); digital inclinometer 0.01 deg | 52,784 to 135,097 |
| MODIFIED | pod half molds (2, 1.34 m^2 each, now carry the closure-panel land); pod / carry-through assembly jig | 4,407 to 10,616 (rework 441 to 2,654) |
| DELETED | turret-ring drill jig | 600 to 1,500 |
| NEW (9 tools, 139 h to make) | see table below | 7,850 to 21,400 |

| New tool | Purpose | EUR |
|---|---|---|
| closure-panel mold | 0.073 m^2 face, disc + ring frame | 400 to 1,000 |
| forward-module enclosure box mold (male) | 0.144 m^2 | 400 to 1,000 |
| closure-panel bond jig | panel held flush to the OML while bonded | 600 to 1,500 |
| tray jig | hangers and pad doublers bonded and drilled | 800 to 2,200 |
| forward-module fixture | 3 x 12 cell holder stack | 1,500 to 4,000 |
| pylon fuse calibration rig | pull rig, 100 N load cell | 1,200 to 3,500 |
| GNSS-port isolation fixture | shielded test fixture (for PAY-9/PAY-10) | 2,500 to 7,000 |
| pylon pad angle gauge | ground plate, gauge blocks | 300 to 800 |
| DOM pad bonding template | 4 doubler pads located to the pod crown | 150 to 400 |

Make the molds in this order: pod halves (the bottleneck, 104 h per pull), wing shells, tail,
then the small tools. Tooling NRE: EUR 8,291 to 24,054.

## 3. Facility and safety

### 3.1 Composites room and cure oven

| Item | Requirement | Source |
|---|---|---|
| Layup room | 20 to 25 C, RH <= 60 % at layup (parent R-MFG-2); the LE handover states the room at 18 to 30 C, RH below 60 % (see the note in 3.4) | parent mfg, handover 7 |
| Pot life | 59 min of wet layup on the worst mold (wing shells) for a 120 min pot life, crew of 2 | handover 7 |
| Vacuum bag | >= 80 kPa; leak-down under 5 kPa in 5 min | parent R-MFG-2, handover 7 |
| Oven | interior length >= 3.64 m; soak uniformity within +/-3 K at the last hold (100 C) | handover 7, parent R-MFG-1 |
| Molds | tooling resin HDT >= 120 C (20 K over the last hold) | parent R-MFG-1 |
| Composite dust, resin and adhesive exposure (PPE, extraction, skin protection) | not specified in the package: builder to define | - |

### 3.2 Lithium packs (12S21P, 252 cells, 4,935 Wh usable)

- Bus maximum 50.4 V, inside ISO 6469-3 class A (60 V DC). One parallel group of the main module
  holds 415 Wh and shorts at 3,240 A (parent mfg 3).
- Cells arrive and stay at <= 30 % state of charge until end-of-line (IATA PI 965 transport SoC).
  Damaged can: quarantine.
- EPA to IEC 61340-5-1: wrist strap system <= 35 MOhm, work surfaces <= 1 GOhm to ground; BMS in
  shielding bags. Insulated tools (IEC 60900).
- One group boundary open at a time, the rest under covers. Balance taps fused before connection.
- Weld energy qualified on pull coupons; can rise <= 10 K. Thermal camera on welding and cycling.
- Grader in a steel cabinet with smoke detector; end-of-line cycling behind a blast screen; no
  unattended charge outside the cabinet. AVD extinguisher and sand at the bench. Damaged or
  out-of-screen cells to a steel quarantine drum with vermiculite.
- Thermal runaway distances (ops 5a): ignition 0.36 m, escape 0.58 m, continuous 1.00 m. The full
  21P set releases 23.22 MJ over 350 s; the main module 19.91 MJ over 300 s; the forward module
  3.32 MJ over 50 s.
- Forward module vent gas: 346 L (17 x the nose compartment). Do not cut a vent into the closure
  panel: the proposed relief flap has no site yet (section 6.3, item 10).
- Storage: groups of <= 8 sets, 0.91 m apart, at 30 % state of charge; quarantine ring 5 m for
  60 min. A landing above 6 g, any module fault or swelling sends the aircraft to quarantine.
- Lifting: main module 15.39 kg, two-person lift; forward module one person.
- No charge below +5 C (sys R-sys-LE-5); the cells never see more than 60 C in potting cure.

### 3.3 Pneumatic launcher, propeller, cutters

- Cylinder rating 10 bar(g) (ISO 15552), design line 8.0 bar(g). Reservoir 212 L at 10 bar PS =
  2,123 bar L, Brode energy 531 kJ at PS, 372 kJ at the corner charge (7.017 bar(g)).
- Corner peak carriage 5.988 g against 6.0 g allowable: a tailwind of 0.02 m/s uses the margin,
  so point the rail into the wind.
- Propeller run-up: a released blade (85 g) leaves at 65 m/s; keep-out 19 m within +/-15 deg of
  the disc plane; launch panel 5 m abeam and >= 1.34 m forward of the disc.
- Pyrotechnic reefing cutters: 6 per recovery. Storage and handling rules for pyrotechnics: not
  specified in the package: builder to define.
- Payload transmit path: inhibited on the ground by weight-on-shoe and the crew key; keep out of
  the integrator's stated off-distance until the key is out (ops 5b). No distance is given in
  this guide.

### 3.4 Note on the layup room

The parent R-MFG-2 sets layup at 20 to 25 C; the LE handover section 7 says 18 to 30 C. The
common parts are built exactly as the 26E, so hold 20 to 25 C until the designer reconciles it.

## 4. Build steps in assembly order

Process plan of the LE (mfg section 6): M1 to M8 laminating in parallel, then A1 to A7
assembly, I1 integration (3.09 d), I2 final assembly, T1 acceptance (2.84 d). Critical path:
M5, A1, A4, A6, A7, I1, I2, T1. The pack line P1 (10.11 d) and the forward-module enclosure run
in parallel with slack.

### Cure cycles used in every step (parent mfg 2)

| Cycle | Use | Schedule |
|---|---|---|
| A | every laminate | layup 20 to 25 C, RH <= 60 %; bag >= 80 kPa; 24 h under vacuum at room temperature; post-cure IN THE MOLD: 50 C x 2 h, 65 C x 2 h, 80 C x 2 h, 95 C x 2 h, 100 C x 8 h; ramp 10 K/h; cool 20 K/h to 40 C; 26.8 h in the oven |
| B | bonded assemblies | 24 h at room temperature in the jig, then 50 C x 2 h, 65 C x 2 h, 80 C x 2 h, 95 C x 8 h (24.0 h); capped 5 K under the paste's 100 C Tg (R-MFG-12) |
| C | pack potting and heater bond | room temperature only; cells never above 60 C |
| D | booms | bought roll-wrapped prepreg tubes, supplier's cure, to R-LAM-10 |

Fastener torques: not specified anywhere in the package: builder to define for every bolted
joint (M3, M4, M5, M8). The parent marks copper bridge bolts "torque-marked"; the high-tier
fastener class is "A4-80, torque-marked". Bolt preload is in no stiffness model (`stab` takes no
preload credit).

### Step 4.1 Before the first layup, measure (handover 7)

1. Oven soak uniformity within +/-3 K at the last hold; interior length 3.64 m or more.
2. Resin pot life against the worst mold: 59 min of wet layup for a 120 min pot life.
3. A cured-ply coupon: thickness within +/-10 % of 0.247 mm.
4. Each mold face against its OML gauge within 0.3 mm. Panel mold and pod lip together decide the
   flush step (0.826 mm allowed).
5. Vacuum bag leak-down under 5 kPa in 5 minutes.
6. The three-point scales against a known mass.
7. One printed holder and one pylon pin wire against the drawing. The pin diameter (0.42 mm) sets
   the breakaway pull.

Acceptance: incoming group 1 (section 5). Coupons per `lam` (step 4.2 onward).

### Step 4.2 Wing spar webs and caps (26E-113, caps in 26E-111)

- Parts: 26E-113 spar webs front + rear, L + R (4.39 m^2 ply, 1.544 kg, 4.2 h, 33 wet min);
  UD caps wet-laid into the shells (26E-111).
- Tool: web mandrels (2), aluminum C, tapered. Cycle A.
- Webs: +/-45 twill, 0.247 mm/ply, floor 3 plies. Front web: 5 plies at y 0.00 m, 4 at 0.83 m,
  3 from 1.67 m outboard. Rear web: 3 plies throughout.
- Caps: 30 mm wide, UD200 at 0.247 mm/ply; ply-drop schedule (plies per cap from y, m): 15 at
  0.00, 14 at 0.08, 13 at 0.18, 12 at 0.30, 11 at 0.40, 10 at 0.53, 9 at 0.65, 8 at 0.80, 7 at
  0.95, 6 at 1.10, 5 at 1.28, 4 at 1.48. Root as laid 15 plies = 111.1 mm^2.
- Inspection: cured-ply thickness band (R-LAM-1); Vf and voids on coupons.
- Live numbers: least reserve factor of the frozen laminates at the LE loads 1.001 ("wing web
  front, strength+buckling", 26E 1.003); nothing is re-laid (R-LAM-LE-1).

### Step 4.3 Ribs (26E-114)

- Parts: 26E-114 ribs (18), 9 per wing incl. root and tip, cut from flat sandwich (1.84 m^2 ply,
  0.92 m^2 core, 0.973 kg, 3.2 h).
- Tool: glass layup table; CNC or template cut. Cycle A.
- Rib pitch: sandwich skin, ribs not buckling-driven; every zone at the 600 mm cap.
- Rib sandwich ply and core thickness: per drawing 26E-114; not stated on the pages: builder to
  read from the frozen drawing.

### Step 4.4 Root fitting pads (26E-116)

- Parts: 26E-116 root fitting pads, wing + pod side (8): 4 on the wing roots, 4 in the
  carry-through. 3.05 m^2 ply, 1.072 kg, 2.9 h.
- Layup: 24 plies [0/45]s twill = 5.93 mm; pad 80 x 199 mm including a 20:1 ramp, 134 g each.
  Glass table, Cycle A. Drilled in the root jig (step 4.7).
- Inspection: ATP-50 cured thickness 5.314 to 6.519 mm, each pad, micrometer at 4 points
  (R-MFG-14).

### Step 4.5 Pylon hardpoint pads, co-laid 8 plies (26E-117 with the LE layup change)

- Parts: 26E-117 mast-gimbal hardpoints (2), pad + rib pair, glass table (parent 0.258 kg for
  two). LE change: 4 added plies on each pad, giving 8 plies.
- HOLD POINT: written shop acceptance of co-laying (R-STAB-LE-7) BEFORE the first wing is laid.
  If the shop cannot co-lay, raise a concession before the first wing is laid. A secondary-bonded
  doubler is not accepted on the drawing.
- Ply table (stab, notation lam26e QI unit [0, 45, 45, 0]: "0" = 0/90 twill, "45" = +/-45 twill):

| Item | Plies | Cut | Qty per aircraft | Order, top to bottom |
|---|---:|---|---:|---|
| Wing pad (added plies co-laid) | 8 total (4 laid + 4 added) | 129.5 mm square twill | 2 pads (8 added cuts) | blocks: 0, 0 / 45, 45, 45, 45 / 0, 0 |

- Lay in blocks (each angle of the unit repeated n/4 times in a row), not as repeated 4-ply
  units. Repeated units give 0.872 / 0.849 of D11 at 2 / 3 units.
- One laminate, one cure (Cycle A). Pad thickness 1.98 mm at 0.247 mm/ply.
- Bolt interface: 4 x M5 on a 60 mm square (the plate bolts to the pad).
- Pad station: y 1.501 m (parent lam), about 45 % semi-span.
- Live numbers: adopted base floor 19.607 Hz (nominal 20.6, ceiling 24.4); secondary bond at zero
  shear transfer 12.78 Hz, below the 16.68 Hz adoption floor and the 15.16 Hz separation line.
  Mass added: pads +47.2 g per pair.
- Acceptance: R-STAB-LE-2 rocking stiffness >= 481 N m/rad at the pad; coupons of the 12-ply plate
  / 8-ply pad within 10 % of the model's bending modulus.

### Step 4.6 Wing shells (26E-111) with caps laid in

- Parts: 26E-111 wing shells, upper + lower, L + R (20.77 m^2 ply, 9.12 m^2 core, 9.205 kg,
  15.1 h, 59 wet min: the pot-life case).
- Tool: wing shell molds (4). Cycle A. Mold occupancy 53.1 h per aircraft.
- Skin construction by region (plies per face / PMI core, one semi-span):

| Zone | Span y, m | Nose 0 to 15 % c | Box 15 to 55 % c | Aft 55 to 100 % c |
|---|---|---|---|---|
| root | 0.00 to 0.75 | 1+1 / 1 mm | 1+1 / 2 mm | 1+1 / 2 mm |
| inner | 0.75 to 1.78 | 1+1 / 1 mm | 1+1 / 2 mm | 1+1 / 2 mm |
| mid | 1.78 to 2.07 | 1+1 / 1 mm | 1+1 / 2 mm | 1+1 / 2 mm |
| aileron | 2.07 to 3.34 | 1+1 / 1 mm | 1+1 / 1 mm | fixed 55 to 75 %: 1+1 / 1 mm; aileron 75 to 100 %: 1+1 / 2 mm |

- Inspection: mold face against OML gauge within 0.3 mm (step 4.1); first-article wing pair
  15.25 kg within +/-5 % (R-LAM-14).

### Step 4.7 Wing close-out, root fittings, ailerons (A1, A4, A6)

- A1 (3.53 d, critical): webs, ribs, pads and shells bonded in the wing assembly jig (handed
  saddles, root and tip gauges). Cycle B. Bond overlaps laid: front web flange to box skin 15.0
  mm; upper/lower shell joint 20.0 mm; spar cap into root-fitting pad 198.5 mm.
- A4 (0.19 d, critical): root fittings drilled and reamed in the root-fitting drill jig, wing and
  pod halves drilled together. 4 x M8 holes, H 8.05 mm, position at MMC dia 0.050 mm to A-B-C.
  Root rib chord line angularity to A +/-0.10 deg (1.50 mm over the root chord).
- Ailerons (2) and aileron balance masses: 254 g each on a 100 mm horn. ATP-20: 241.7 to 267.1 g.
- Live numbers: wing row 15.249 kg; skins 8.318 kg; caps 0.887 kg; webs 1.544 kg; ribs 0.973 kg.
- Acceptance: ATP-5 wing proof +4.54 g root moment 1457 to 1516 N m (held 3 s); ATP-6 tip
  deflection 79.19 to 132.9 mm; ATP-7 permanent set at most 2.659 mm; ATP-8 tip deflection at
  -2.28 g -66.85 to -39.82 mm; ATP-9 GVT first bending 6.265 to 7.657 Hz. If ATP-6 or ATP-9 is
  outside the band, stop before the next wing is laid and call the designer.

### Step 4.8 Tail group and booms (26E-300, A5)

- Parts: 26E-311 h-tail + elevator shells (h-tail molds, 2.41 m^2 ply, 1.704 kg); 26E-312 fins +
  rudders (2) (fin molds used twice, 2.34 m^2 ply, 1.651 kg); 26E-313 boom sockets + tail posts
  (2 + 2) (socket mandrel, QI sleeves, 0.256 kg); booms (2) bought.
- H-tail: caps 3 UD plies x 20 mm; skin 1+1 ply / 1 mm PMI; ribs at 409 mm.
- Fins (each): caps 2 UD plies x 20 mm; skin 1+1 ply / 1 mm PMI; ribs at 340 mm.
- Booms: 50 mm OD, roll-wrapped [45w]1 [0]10 [45w]1, wall 1.44 mm, 0.648 kg per boom bare;
  acceptance GJ >= 788 Nm^2 (B-basis), EI >= 6,260 Nm^2 measured (R-LAM-10).
- Boom socket bond: overlap 58 mm, QI sleeve. Socket bore axis over 58 mm: angularity 0.058 mm
  zone, jig-bonded.
- Balance masses: elevator 267 g, rudders 2 x 152 g.
- A5 (2.62 d): tail group bonded in the tail incidence + boom alignment jig, Cycle B. Tail posts
  / h-tail chord line profile 0.37 mm over the 363 mm chord.
- Acceptance: ATP-13 tail incidence -5.6 to -5.4 deg each boom; ATP-10 GVT tail heave 4.847 to
  5.924 Hz; tail group first article 5.53 kg +/-5 % (R-LAM-14).
- Mold note: the parent names the fin molds as its bottleneck (104.2 h per aircraft); the LE
  handover names the pod halves (104 h per pull). See section 6.3.

### Step 4.9 Pod shell, frames, keel and bulkheads (26E-200-1, A2)

- Parts and process (parent tools, Cycle A for laminates, Cycle B for the bond line):

| Dwg | Part | Construction | Tool |
|---|---|---|---|
| 26E-211-1 | pod shell halves, L + R; turret aperture closed, panel land cut | 2+2 twill / 4 mm PMI | pod half molds (2, modified) |
| 26E-212 | pod ring frames (5) | C-section; 4 x 2 ply + pack-aft retention frame 5 ply | frame mandrel |
| 26E-213-1 | gimbal/pack (keel) bulkhead, re-stationed 20 mm aft | 2+2 ply QI / 8 mm PMI + doubler 26ELE-233 (0 face plies + 12 mm added PMI, whole disc: 20 mm core total) | glass table |
| 26E-215 | wing carry-through (caps, web, 2 frames) | built in the pod jig | carry-through jig |
| 26E-216 | shoe hardpoint + cut-out doublers | QI pads, bonded; shoe pad 8 plies QI = 1.98 mm | glass table |
| 26E-217 / 26E-220 | pack keel beams (2) + floor | beams 40 mm deep, 485 mm long; UD caps 2 plies x 20 mm, web 3 plies +/-45; floor 2+2 QI on 5 mm PMI | keel mandrel + glass table |
| 26E-414 | pusher/motor bulkhead | 2+2 ply QI / 5 mm PMI | glass table |

- A2 (2.47 d): halves, frames, bulkheads, keel, carry-through bonded in the pod / carry-through
  assembly jig (modified). Bond overlaps: keel to shell 20.0 mm; pack-aft retention frame to shell
  15.0 mm; bulkhead to shell >= 15.0 mm (R-LAM-LE-5, 4.83 kN/m with the tray hung, needs 9.42 mm).
- Keel bulkhead station: CONFIRM WITH THE DESIGNER BEFORE DRILLING. The package carries four
  values: `sd` 0.371 m; handover 0.391 m (0.371 + the 20 mm shift); `loft` 4-string layout
  0.416 m; `lam` hangs the tray from the pack-forward retention disc at x 0.4825 m. The handover
  states the jig carries `sd`'s value.
- Inspection: pod first article 5.05 kg +/-5 % (R-LAM-14); OML gauge 0.3 mm; pod inner width
  stack (parent) closes worst case.

### Step 4.10 Turret-well closure panel (26ELE-211, 26ELE-212; M6, A3)

- Construction: sandwich disc 1+1 plies QI on 3 mm PMI; bonded frame ring 2 plies x 40 mm;
  aperture 262 mm (loft: radius 130.3 mm, 533.7 cm^2); bond flange 15 mm laid against 6.88 mm
  required at 8.15 MPa; 8 captive M4 quarter-turn fasteners (PEM CLS-M4 class).
- Mass build-up: disc 0.0571 kg, ring 0.0231 kg, adhesive 0.0048 kg, fasteners 0.0240 kg, paint
  0.0043 kg = 0.1134 kg (BOM: 26ELE-211 0.089 kg + 26ELE-212 0.024 kg).
- M6 (2.19 d): layup on the closure-panel mold, room-temperature cure, post-cure (Cycle A).
- A3 (1.08 d): panel bonded in the well on the closure-panel bond jig, held flush to the OML;
  room-temperature cure.
- Tolerance: OML step at the lip, all round, 0.826 mm allowed; stack worst 0.80 mm, worst-case
  margin 0.026 mm, RSS 0.41 mm.
- Acceptance: PAY-22 flushness at most 0.8264 mm (checked on the bond jig); PAY-21 bond and
  fasteners pull 282.7 to 288.4 N; panel proof +/-318 Pa and slap 283 N on a 66 mm patch
  (R-LAM-LE-3, element test).
- Vent: the `ops` page requires 8.77 cm^2 (R-ops-LE-10); `lam` proposes a latched relief flap of
  12 cm^2 (R-LAM-LE-9), sealed in flight, whose site is still open (audit X-25b). The panel itself
  stays sealed and flush, unchanged. Do not cut a vent or fit a flap until the structural lead has
  drawn the site.
- Nose crush block 26E-613 (80 g) is carried (R-rec-LE-12).

### Step 4.11 Forward tray structure (26ELE-231 to 236; M7)

- 26ELE-231 hangers (2): 16 plies QI, 30 x 110 mm, plate + leg (3.95 mm).
- 26ELE-232 pad doublers (2) on the bulkhead: 4 plies QI = 0.99 mm, 70 x 150 mm, 20:1 ramps,
  plus adhesive.
- 26ELE-233 keel-bulkhead doubler: 0 face plies + 12 mm added PMI core, whole disc (step 4.9).
- 26ELE-234 tray floor: 2+2 twill on 5 mm PMI.
- 26ELE-235 bolts: 4 x M5 A4-70 on a 100 x 80 mm pattern.
- 26ELE-236 straps + buckles (2).
- M7 (2.90 d): hangers, pads, tray floor, pylon plates and DOM doubler laminated on the table,
  Cycle A. Hangers and pad doublers bonded and drilled on the tray jig, Cycle B.
- Acceptance: LE-1 hangers proof at the forward crash case 565.4 to 576.8 N; LE-2 bolts launch
  cycle 245.9 to 250.8 N aft, 100 cycles then inspect; both on a sacrificial tray. PAY-24 tray
  station x against the keel bulkhead at most 103.8 mm. Element test: no yield below 1.5 x 590 N
  tension and 94 N shear per bolt at the soak (R-LAM-LE-4).

### Step 4.12 Pylon fuse adapters (26ELE-761) and DOM doubler pads (26ELE-771)

- 26ELE-761, two per aircraft (one per pylon): spigot-and-socket adapter between the wing pad and
  the pylon. 16 mm square 6061 spigot (1 mm wall x 25 mm); transverse breakaway pin, 6061-T6,
  0.42 mm, in double shear, release upward only. Stack height 26 mm, taken out of the pylon strut.
- Adapter plate ply table (stab, adopted 12 plies; lam baseline 4):

| Item | Plies | Cut | Qty per aircraft | Order, top to bottom |
|---|---:|---|---:|---|
| Adapter plate | 12 | 90 mm square twill | 2 plates (24 cuts) | blocks: 0, 0, 0 / 45, 45, 45, 45, 45, 45 / 0, 0, 0 |

- Plate 2.96 mm thick; bolts to the pad with 4 x M5 on a 60 mm square. Mass: plates +45.6 g per
  pair over lam's baseline; the 761 pair 0.132 kg.
- Pin: nominal release 57.4 N, 3-sigma band 48.3 to 66.4 N inside 40.1 to 80.2 N. Release goes
  with the square of the pin diameter, about 0.27 N per micrometer.
- 26ELE-771 DOM doubler pads (4): 4 plies QI = 0.99 mm, 64 mm diameter, 20:1 ramps, one under
  each of 4 x M4 on the pod crown at x 2.692 m; 22.8 g for four. Located with the DOM pad bonding
  template, Cycle B.
- Tolerance: DOM pad flatness 0.50 mm seal take-up (ASSUMED); stack worst 0.499 mm; the DOM pad
  chain closes by 1.2 micrometers: hold the template and the doubler face flatness tightly.
- Acceptance: PAY-16 breakaway pull 40.1 to 80.2 N each (calibration rig, see 6.3 item 6);
  PAY-17 no release at 20.17 N or more; PAY-25 DOM pad flatness at most 0.5 mm; PAY-26 DOM
  pull-through 18.25 to 18.62 N per bolt, held 3 s.

### Step 4.13 Fillet, hatches, paint (A6, A7)

- A6 (0.87 d, critical): wing-body fillet r 30 mm both sides (26E-218, 1.91 m); ailerons; hatches
  (2).
- A7 (1.36 d, critical): paint and cure. Parent external area 14.24 m^2. Finish absorptance <=
  0.40 (light grey). A dark finish needs a resin with dry Tg >= 149 C (R-LAM-6). Paint system and
  cure schedule: not specified in the package: builder to define.

### Step 4.14 Main battery module 12S18P (26E-500-1, main module as the 26E)

- Parts: 26E-501 to 26E-515 (15.396 kg as built). 216 cells in 12 groups of 18.
- Pack line (parent mfg 5), in order: incoming OCV, AC IR, visual, lot record; capacity grading
  (+/-2 %, AC IR +10 %, OCV +/-10 mV); 7-day rest, OCV re-read, reject if OCV drop > 10 mV; sort
  into 12 groups of 18, group sums within +/-0.5 %; cells into printed holders, polarity check;
  spot-weld nickel (1728 spots); copper bridges + terminal leads, torque-marked; BMS, balance
  leads, 8 NTCs; heater film + NTC bonded on the block (film hi-pot before bonding); liner,
  insulation (5 mm), enclosure, potting (Cycle C); end-of-line IR, balance, protection trips,
  capacity on the cycler behind a blast screen.
- Stack-up across the pod at the pack: module 196.80 mm in 206.80 mm pod inner width; worst-case
  gap 6.80 mm.
- Acceptance: ATP-21 grading -2 to +2 %; ATP-24 insulation >= 1 MOhm at 500 V DC; ATP-25 group
  spread at most 20 mV; ATP-26 BMS over-current trip 78.48 to 110 A; ATP-27 module mass 14.63 to
  16.17 kg; ATP-28 heater film 4.398 to 5.376 ohm; ATP-29 heater set-point 3 to 7 C.

### Step 4.15 Forward battery module 12S3P (26ELE-550 to 560; M8 and pack line)

- 36 cells (26ELE-551, 3 strings x 12S), 4 printed holder plates, nickel collectors + copper
  bridges, BMS sense board (slave) + balance harness, 2-ply carbon enclosure on the male box mold
  (M8, Cycle A), foam, heater film, potting (Cycle C), string fuse + holder (MIDI 0498, 58 V DC),
  module-half connector. Module mass 2.703 kg (BOM rows sum).
- Built on the same pack line as the main module, on the forward-module fixture (3 x 12 cell
  holder stack). Same ESD and runaway precautions.
- Fit: module width 168.8 mm in 232.185 mm (worst-case margin 60.185 mm); length 305 mm in 312 mm
  (worst-case margin 4.7 mm). Check the first box against the well before the second is molded.
- Mount: on the tray floor (26ELE-234) with straps (26ELE-236), hung from the keel bulkhead by the
  hangers (step 4.11). Module station x 0.325 m (mass page).
- Electrical join to the main module (before joining): FM-3 voltage difference at most 1.143 V;
  FM-4 state-of-charge difference at most 9.529 %; FM-5 link resistance at most 0.016 ohm.
- Acceptance: FM-1 mass 2.568 to 2.838 kg; FM-2 usable energy >= 690.9 Wh at +25 C, 0.2 C;
  FM-6 heater film 19.61 to 23.97 ohm; FM-7 swap without tools at most 500 s. Then on the joined
  12S21P pack: ATP-22 >= 4798 Wh at +25 C; ATP-23 >= 3455 Wh after a -20 C soak.
- Forward module access path for FM-7 (through the panel or otherwise): not specified in the
  package: builder to confirm with the designer.

### Step 4.16 Motor, pusher propeller, ESC (26E-400, common)

- Parts: 26E-410 motor 1.572 kg; 26E-411 folding 32 in propeller, 3 blades, 0.171 kg; 26E-412
  mount plate + standoffs + bolts; 26E-414 motor bulkhead; 26E-415 ESC 0.200 kg; 26E-416 ESC
  heatsink (13 fins x 30 mm, the 26E's) + ram duct.
- Motor bulkhead drilled in the motor bulkhead drill jig. Motor face PCD 60 mm perpendicular to
  the thrust axis within a 0.26 mm zone (0.25 deg); 4 x M5 on the PCD, H 5.05 mm, position at MMC
  dia 0.025 mm (standoffs).
- Acceptance: ATP-43 motor braked and propeller folded, < 100 rpm within 2.0 s of the recovery
  command; ATP-44 residual unbalance at most 3.471 g mm; ATP-46 static thrust >= 139.4 N,
  SL-corrected.
- Note: the mount rocking-frequency target is missed on both aircraft (MS -0.22); the 26E's
  R-INSTALL-2 tap test stands.

### Step 4.17 Catapult shoe (26E-950, common)

- Machined 7075, 0.250 kg. 4 x M8, H 8.05 mm, position at MMC dia 0.050 mm to A-B-C, into the
  keel pad (8 plies QI). Guide axis parallel to B within +/-0.2 deg; station x to C within +/-2
  mm. Drilled in the catapult-shoe drill jig.
- Acceptance: ATP-11 shoe pull proof at limit 3681 to 3755 N, held 3 s, on the shoe pull rig;
  ATP-12 permanent set at most 0.1 mm.

### Step 4.18 Recovery system (26E-600 group)

- Canopy 26E-600-1 (MIL-C-7020 Type I, 2.805 kg); 24 suspension lines (MIL-C-5040 Type II);
  riser 1.0 m and bridle legs 1.09 + 1.57 m (MIL-W-4088 Type IV); swivel; bridle fittings (2);
  reefing 48 rings, 3 lines, 6 cutters; pilot chute D_o 1.87 m + spring; deployment bag; bay
  hatch, latch, release; canopy release at touchdown + contact switch; sequencer and cutter firing
  circuit.
- Airbag 26E-612-1: 0.45 x 0.60 x 0.43 m, blower, doors, straps (0.773 kg); stroke 336 mm.
- Canopy pressure-packed to 500 kg/m^3 (R-rec-LE-8).
- Pylon fuse at landing: designed release rate 0.273 per landing; stock 28 spare pylon pins per
  100 landings (R-rec-LE-5).
- Acceptance: ATP-38 recovery pack mass 5.759 to 6.365 kg; ATP-39 packed canopy volume at most
  5.827 L; ATP-40a/b/c cutter delays 2.95 to 3.05 s, 2.45 to 2.55 s, 6.45 to 6.55 s; ATP-41
  pilot-chute spring >= 8 m/s; ATP-42 airbag pre-fill at most 10 s.

### Step 4.19 Wiring loom and nose bus (26E-802-1, 26ELE-811 to 817)

- Loom 26E-802-1 (1.647 kg): the 26E runs that stay; the LE loses 17.8 m and gains 35.0 m of runs.
  sys's built loom within 5 % of 3.641 kg (R-sys-LE-3).
- New cable sets: 811 nose bus (0.128 kg), 812 pylon sets L + R (1.491 kg), 813 dorsal set (0.250
  kg), 814 data links and inhibit (0.103 kg), 815 C2 coax (0.022 kg), 816 six payload connectors
  (circular size 9 x 4, XT60-class x 1, keyed), 817 seven SMA bulkhead jacks (pylons 2 x 3, DOM 1).
- Wire: M22759/32; coax LMR-200 class, bend radius >= 25 mm (R-pay-LE-9).
- Gauges as sized by `install` (at 4 strings): 12S feed to the tray AWG 22 (0.33 m); 28 V pylon
  feeds AWG 14 (3.69 m each); DOM feed AWG 20 (3.21 m); forward-module tie AWG 18 (0.28 m).
- Fuses: the package gives two values for the tray feed: `sys` 10 A tray, 5 A pylon, 2 A dorsal;
  `pay` 7 A feed, 5 A pylons. Builder to confirm with the designer.
- Umbilical 26E-804-1 rated 476 W.
- Mesh node runs M1 to M4 (26ELE-789) are routed and tested in step 4.22a.
- Acceptance: ATP-24 insulation; PAY-6 bus 36 to 50.4 V at the converter input; PAY-7 ripple at
  most 0.432 V; PAY-8 inrush at most 9.333 A.

### Step 4.19a Identification set (26ELE-781 to 785; `idn`, 1.25 h)

Fleet beacon: three radios on three separated sites. Positions are aft of the nose tip (x), to
starboard (y), up (z), from `out/pages_fischer26ele_idn.md`. D7: no antenna pattern or range figure
exists in this package.

- Sites: forward crown (433 MHz whip, x 1.15 m, 0.15 m ahead of the wing-root leading edge), starboard boom top (868/915 MHz whip, x 3.28 m, y +0.82
  m), port boom top (2.4 GHz whip and the ESP32-C3 host, x 3.28 m, y -0.82 m). No site carries two
  bands. Keep every site at least 1.0 m from the others and 0.69 m from any pylon or the dorsal dome.
- The 433 MHz radio module (26ELE-781) sits in the MAIN bay on the avionics tray (x 0.89 m), not in
  the nose bay: the nose bay's hot-day air is above the module's class limit. Run the coax (R7) to
  the forward-crown whip. The whip is NOT at the nose tip: the nose tip is within 0.69 m of the
  platform's C2 and GNSS antennas.
- Whips go through dielectric grommets in the carbon skin. Never let a whip or its pigtail touch
  bare carbon. Seal the grommet.
- Harness (26ELE-785, 95 g, 15.9 m of run): R1 and R2/R3 12 V feeds (24 AWG, voltage drop at the
  burst peak at most 3%, calculated worst 1.52%); R4 to R6 UART fan-out (26 AWG); R7 coax. Route with
  the boom wiring, strain-relieved at both ends.
- Converters 12 V to 5 V (26ELE-784, three): one per site, potted, on brackets.
- Before closing the booms: confirm the whips sit clear of the parachute lines on a deployment
  layout. The package checks it by geometry (R-IDN-8 MET: every whip tip at least 0.10 m from the
  riser and bridle line over yaw +/-25 deg and line pitch 5 to 45 deg, both ASSUMED); a drop test
  with the whips fitted is still needed.
- Cold heaters (26ELE-786): two 0.5 W thermostat film heaters, one on each E22 unit (forward crown
  and starboard boom). Cold corner only.
- Provisioning is a serial, one-at-a-time step per aircraft with an irreversible eFuse burn in the
  middle (SWEUKR IFF package). It is a production-line step, not part of the airframe build. Do not
  start it until the owner confirms the key policy. The airframe holds verification keys, never a master key.
- Hold points: (1) bench thermal soak of the three units at the extremes (R-IDN-6 hot margin OPEN; R-IDN-7
  cold margin MET with the booked heaters; E22 limits -40/+85 C are the vendor's); (2) ground vibration test of the tail with the
  boom-side mass fitted (bound is -0.047 Hz on 5.39 Hz); (3) owner sign-off on the beacon in EMCON-0.
- Acceptance: continuity and insulation on R1 to R7; 12 V at each converter input under the burst
  load; the beacon heartbeat is received by the ground station at the bench (no range or pattern
  claim).

### Step 4.20 SDR tray mechanical installation (26ELE-750; black box)

- Physical item only: enclosure 26ELE-754 (2 mm 6061-T6 box + lid, EMI gasket), milled heat sink
  26ELE-756 (9 fins x 28 mm, 0.089 kg), printed ram-air duct 26ELE-757 (0.027 kg), heater film +
  NTC 26ELE-911. Furnished core 26ELE-751 (4 x M3 on the tray floor), 752, 753, 758.
- Station: x 0.195 m (loft) to 0.200 m (pay); PAY-2 CG 0.19 to 0.21 m from datum C.
- Heat (install): 12.0 W in silent standby, 38.7 W in normal operation; case limit 85 C.
- Cold: the ram-air duct is dampered shut below -30 C ambient (R-ENV-LE-4). The damper is not a
  BOM line: not specified in the package: builder to confirm with the designer.
- Acceptance: PAY-1 delivered tray mass 0.9084 to 1.004 kg, weighed before install; PAY-20 at
  most 85 C after a +50 C soak. In still air it cannot pass (106.5 C on paper); with a
  ground-support fan of 1.0 m/s on the duct inlet it computes 80 C (margin 5 K assumed). Run the
  soak with the fan and record the fan speed on the ATP sheet.

### Step 4.21 Mast pylons, gimbal mounting base and DOM (26E-700-1)

- Base stack per wing: co-laid 8-ply pad (step 4.5), 12-ply adapter plate (step 4.12), 4 x M5 on
  60 mm, spigot-and-socket adapter, pylon, furnished mast-gimbal LRU 26E-703-1.
- Pad angle: slew axis (pad normal) angularity to the wing reference plane, 1.94 deg for the shop
  (RSS), of pay's 2.0 deg; checked with the pylon pad angle gauge.
- DOM 26E-704-1 (0.332 kg) on 4 x M4 over the 26ELE-771 pads at x 2.692 m.
- Acceptance: PAY-3 pylon mass each 0.6258 to 0.6916 kg; PAY-4 LRU CG offset from pad center at
  most 0.2429 m; PAY-5 DOM mass 0.3375 to 0.373 kg; PAY-18 slew-torque reaction proof 0.3405 to
  0.3473 Nm; PAY-19 permanent rotation at most 0.1 deg; PAY-23 pad angle at most 1.936 deg;
  PAY-15 gimbal stow switch -2 to +2 deg.

### Step 4.22 Avionics, servos, environmental kit, rigging (I1, I2)

- I1 (3.09 d): harness, avionics (26E-801), mesh node (step 4.22a), SDR tray, pylons, DOM,
  propulsion integrated.
- Servos 26E-803 (5) + linkages. Heated pitot 26E-902, heater controller 26E-905.
- I2 (0.50 d): pack modules fitted, final assembly, rigging and control throws.
- Acceptance: ATP-14 wing incidence 5.9 to 6.1 deg; ATP-15 L-R difference at most 0.05 deg;
  ATP-16 aileron 19 to 21 deg; ATP-17 elevator 24 to 26 deg; ATP-18 rudder 24 to 26 deg; ATP-19
  free play at most 0.25 deg; ATP-30 pitot heater >= 14 W; ATP-31 pitot-static leak at most
  5.302 Pa at 530 Pa; ATP-32 IAS error -0.5 to +0.5 m/s.

### Step 4.22a Mesh datalink node (26ELE-787 to 789; `msh`, 1.5 h)

Every Fischer 26 family aircraft talks through a Silvus StreamCaster MANET (owner, 2026-10-07).
The package books the node set as a mass, a station, a power and a heat load. D7: no range, link
budget, antenna gain or pattern is computed; the figures below are mass, geometry, power,
temperature and message rates.

- Parts: 26ELE-787 node with its mount (0.298 kg: node 258 g, the standard single-band SC4400E,
  plus mount 40 g); 26ELE-788 two whips with brackets, grommets and potting
  (0.040 kg); 26ELE-789 harness M1 to M4 (0.114 kg). Set 452.2 g at x 1.12 m. The owner ruled the
  variant on 2026-10-07 (R-MSH-11 MET): standard single band, 258 g, -40 to +85 C, 9 to 20 V. The
  2021 datasheet's 1134 g and +65 C is superseded and is not a current standard variant. The
  purchase order names the SKU and Silvus confirms it (the 2026 sheet was read through a
  summariser); the dual band variant would be 288 g (+30 g) and is not booked. Weigh the part
  received and tell the designer.
- Node mount: main bay, on the avionics tray at x 0.89 m, z -0.020 m. Cold plate with a thermal
  pad on four standoffs under the node; the cold plate is the bracket-coupled heat path every
  case temperature below assumes. Do not box the node in. Leave a clear path for a ground-support
  fan across the node and plate with the hatch open (see the soak below).
- Whips: two quarter-wave whips (0.250 m at the 300 MHz carrier) on the boom tops at x 2.21 m,
  y +/-0.82 m, z +0.200 m, 1.63 m apart. Each stands on a bracket bonded to the boom top and
  passes through a dielectric grommet in the carbon skin. The whip and its TNC base never touch
  bare carbon. Pot the grommet and the base (the 4 g of sealant is in 26ELE-788). The package
  gives no separate cure schedule for the bracket bond: use Cycle B and confirm with the
  designer. About 20 g per whip with bracket and potting. Do this with the identification whips
  (step 4.19a), before the booms are closed.
- Clearances (geometry only, R-MSH-3 to R-MSH-6): smallest distance to a pylon 0.65 m (0.65
  wavelengths), to the dorsal dome 0.95 m, to the nearest identification site 1.07 m (1.0 m
  required), to the belly C2 element and the GNSS antenna 1.97 m. Each whip tip is 0.90 m from
  the riser and bridle line in deployment against 0.10 m required. Check them on the airframe
  before the skin is drilled. Whether the node, the jammer, the 915 MHz link and the
  identification radios coexist is a bench question the package does not answer.
- Coax runs M1 and M2 (26ELE-789): node to each whip, 2.03 m and 42.5 g each. Route with the
  boom wiring and the identification runs, strain-relieved at both ends. Cable loss: a bench
  figure, not in the package.
- M3: 12 V feed from power distribution to the node, 0.60 m, 2 x 18 AWG, 14.4 g; drop 28 mV
  (0.23 %) at the 26.7 W ceiling (2.23 A). Feed fuse rating: not specified in the package:
  builder to confirm with the designer. M4: Ethernet, node to the SDR core (the MAVLink router),
  1.06 m, shielded two-pair, 14.8 g.
- Power at the 12 V rail: floor 8 W (vendor); ceiling 26.7 W at a 2 W transmit setting; booked
  mean 17.4 W where transmit is permitted (mean position ASSUMED); 8 W receive-only in EMCON-0.
  Each extra watt of hotel costs 14.1 s of station time; the node costs about 245 s.
- Ground rules for the node (owner rulings, 2026-10-07). Both are launch-queue and ops-checklist
  lines and belong on the ATP card for the node.
  - Ground pre-warm (R-MSH-10, BOOKED; no heater, no added mass). Do not switch the node on
    until the avionics tray air is at or above -35 C on a ground probe (5 K above the -40 C
    limit; the margin is ASSUMED). Place the probe in the tray air next to the node, not on the
    node case. Below that, the node stays off and the tray warms first. The bench cold soak
    (bench acceptance item 5) proves the rule; a thermostat film heater is the fallback only if
    the soak fails.
  - Ground fan only (R-MSH-9, OPEN, bench). On the ground the node is powered only with transmit
    inhibited and the ground-support fan running on the bay inlet (the same fan as PAY-20).
    Mean-draw operation on the ground is not permitted: on paper the case is 82 C with transmit
    inhibited (+3 K to 85 C) and 98 C at the mean draw (-13 K). No fan, no power.
- Bench acceptance. These are not among the 91 ATP lines; the limits come from `msh`. Run them
  before the first-flight card. The router on the SDR core does not exist as flight code: the
  package carries only a reference implementation (`toolkit/mesh_router_ref.py`, 11 tests pass in `toolkit/test_mesh_router_ref.py`, plus the
  loopback simulation `toolkit/mesh_sim.py`, router logic only),
  which is not compiled for the aircraft, not run in SITL and not proven on a bench; the
  Ukrainian side ports and proves it before item 1 can be run. The stock mavlink-router lacks the
  signing check, replay window, whitelist and rate limit.
  1. Signed MAVLink end to end: ground station, node, router on the SDR core (component id 191),
     flight controller. Signing is mandatory (13-byte signature, 32-byte key). An unsigned frame
     from the mesh must not reach the flight controller. System id in the 40 to 59 block
     (proposal). Link id 0 mesh, 1 the aircraft's own 915 MHz link, 2 USB maintenance (bench
     only, never in flight). Expected stream 16.4 kbit/s signed (own 12.4 plus 4.0 for 8 peers
     re-published as ADSB_VEHICLE), 2.2 % of the 921600 baud flight-controller-to-core link. Key
     material follows the owner's key policy; none is in this guide.
  2. Mesh-loss failover: break the mesh path with the aircraft powered. No signed ground
     heartbeat on link 0 for 5 s (ASSUMED) must move the downlink to the 915 MHz link; none on
     either link for 45 s (ASSUMED) lets the flight controller's long failsafe act. Record the
     measured times; they replace the assumed ones.
  3. Node case temperature: power the node on its mount with the ground fan running and record
     the fan speed and the case temperature at the receive-only draw and at the mean draw.
     Limit 85 C (2026 SC4400E sheet). On paper the case is 82 C transmit-inhibited (+3 K) and
     98 C at the mean draw (-13 K) on the ground, 105 C inhibited in still air, and 78 C in hot
     flight (+7 K). The ground rule holds: transmit inhibited and the fan on, never the mean draw
     on the ground, never powered in still air at the hot limit. The bench measures the case with
     the fan (R-MSH-9, R-MSH-8).
  4. Whip drop test with the parachute lines: deployment layout with both whips fitted, then the
     drop. No snag on a whip, grommet or bracket; each tip at least 0.10 m from the riser and
     bridle line (geometry gives 0.90 m; yaw +/-25 deg and line pitch 5 to 45 deg are ASSUMED).
  5. Cold soak of the pre-warm rule (R-MSH-10): soak the tray with the node at the bay's minimum
     air (-46.5 C at the corner), warm the tray air to -35 C on the ground probe, then switch the
     node on and confirm it starts and holds its case above -40 C on the floor draw (the
     calculation gives -31.4 C running). If the node fails to start or the case drops below
     -40 C, report to the designer: the fallback is a thermostat film heater.
- Hold points: the ground vibration test of the wing and booms with the whips fitted (two masses
  of about 20 g at the boom roots, far forward of the tail heave mode; the wing modes are
  `flutter`'s); the purchase order names the SKU and Silvus confirms (R-MSH-11); one owner decision
  stays open, whether a silent EMCON-0 aircraft leaves the mesh (booked receive-only, 8 W). The
  node variant (SC4400E, 258 g), the cold start (ground pre-warm) and LTE (not added) are ruled.
  The 26E-LE carries no Starlink, which the Sten 26 chapter confirms (deliberately
  Starlink-independent): beyond the nearest relay only the 915 MHz link remains. The quoted 5 to
  30 s MANET reconvergence (CITED, D7) is the basis of the 45 s both-loss timeout: the top of the span
  plus 50 percent (ASSUMED, owner ruling 2026-10-07), so a reconvergence with the 915 MHz link also
  out does not trip the long failsafe. Cost: at the 17.90 m/s station cruise (ops page) the failsafe acts 15 s later, 806 m of flight instead of 537 m after the last heartbeat. The owner replaces it after
  the failover measurement (item 2).

### Step 4.23 Weight and balance, CG check

- Three-point scales, datum C (carry-through front face).
- Composed statement (mass page): 62.688 kg, CG x 1.485 m, 27.0 % MAC (full set 26.96 %).
  Stations: main pack 0.565 m, forward module 0.325 m, SDR core 0.195 m (keel shift 20 mm); mesh
  node set at x 1.12 m (node 0.89 m, whips 2.21 m).

| Fit | Mass kg | CG % MAC |
|---|---:|---:|
| full set: core, 2 mast gimbals, DOM | 62.688 | 26.96 |
| masts removed (workshop swap), DOM on | 61.371 | 26.68 |
| DOM removed, masts on | 62.333 | 25.95 |
| masts and DOM removed (transit fit) | 61.016 | 25.65 |
| bare frame: core, masts and DOM removed | 60.060 | 28.62 |

- Acceptance: ATP-1 59.55 to 65.82 kg full set; ATP-2 42.36 to 46.82 kg both pack modules removed;
  ATP-3 CG 0.1265 to 0.3765 MAC full set; ATP-4 the same band, masts removed, DOM on.
- A surplus kilogram at the tray moves the CG 0.031 MAC forward; the band has about 4.1 kg of
  room before the forward bound. Outside ATP-1 or ATP-3: call the designer.

## 5. Acceptance tests and ground checks, in order

| Group | Lines | What |
|---|---|---|
| 1 Incoming | - | cells OCV and IR; furnished LRUs mass, CG and connector fit; printed holders; pin wire gauge; textile certificates |
| 2 Laminates | coupons per `lam`; ATP-50; PAY-22 | coupons, every part on its drawing, pad thickness, panel flushness on the bond jig |
| 3 Pack line | ATP-21, ATP-24 to 29, FM-1 to 6, then ATP-22/23 | before the modules are joined; ATP-22/23 on the joined 12S21P |
| 4 Weighing | ATP-1 to 4, PAY-1 to 5 | tray weighed before it is installed |
| 5 Structure | ATP-5 to 12; LE-1, LE-2; PAY-21, PAY-26 | proof, deflection, GVT, shoe pull; LE-1/LE-2 on a sacrificial tray |
| 6 Rigging | ATP-13 to 20; PAY-23 to 25 | incidence, throws, free play, balance masses, pad angle, tray station, DOM pad |
| 7 Payload interfaces | PAY-6 to 10; PAY-11 to 15; PAY-16 to 19; PAY-20 | bus, ripple, inrush, port isolation (GNSS-port fixture, integrator's stated test source); each interlock; pylon; tray soak |
| 7a Mesh node bench | none (not among the 91 lines); `msh` limits | signed MAVLink end to end, mesh-loss failover, node case temperature with the ground fan, whip drop test, cold soak of the pre-warm rule (step 4.22a) |
| 8 Recovery and propulsion | ATP-38 to 46; FM-7 | |
| 9 First-flight card | ATP-47 to 49, then FF-1 to FF-9 on the day | |

Key limits not already given in section 4:

| Line | Limit | What |
|---|---|---|
| PAY-11 | at most 0.05 s | interlock: transmit inhibit on the ground / launcher |
| PAY-12 | at most 0.45 s | interlock: EMCON-0 hard line |
| PAY-13 | 108 to 112 C | interlock: over-temperature trip threshold |
| PAY-14 | 35.5 to 36.5 V | interlock: pack under-voltage trip |
| PAY-9, PAY-10 | as printed in the ATP listing | port isolation; this guide carries no RF content (D7) |
| ATP-45 | at most 180 s | main pack swap, no tools |
| ATP-47 to 49 | as printed in the ATP listing | first-flight card ground checks |
| FF-1 | at most 10 m/s | mean surface wind at launch |
| FF-2 | at most 2.319 m/s | mean crosswind at launch |
| FF-3 | 5 to 45 C | pack temperature at launch |
| FF-4 | >= 95 % | state of charge at launch |
| FF-5 | >= 8 % | climb gradient after release |
| FF-6 | -5.128 to -1.128 deg | cruise elevator trim |
| FF-7 | 1074 to 1454 W | station power at V_C |
| FF-8 | 270 to 310 m | recovery deployment height AGL |
| FF-9 | 4.28 to 5.231 m/s | sink under canopy, design field |

Element tests added by `lam` (R-LAM-LE-8): breakaway-pin double-shear release (-40 C, RTD, +50 C,
18 each, 54); pylon drop test (3); closure-panel proof and slap (12); hanger + doubler bolted
joint (3); DOM insert pull-through (12). Total program 24 test types, 510 specimens.

## 6. First-flight preparation limits

### 6.1 Status

Nothing has been built or flown. The package is PDR-level, TRL 2. The first articles are
prototypes: the prototype builder tunes and qualifies them. No number in this guide is a flight
clearance.

### 6.2 Deferred to prototype tuning or measured on the prototype

| Item | Ref | What the prototype must do |
|---|---|---|
| Propeller order clearance | R-STAB-LE-6 (DEFERRED by owner, 2026-10-06) | 1P sits inside the 20 % guard (15.7 to 29.3 Hz) at 1,655 to 1,758 rpm; prototype builder tunes the clearance |
| Gimbal loop crossover and notch | R-STAB-LE-4; 5x handover ratio accepted as an assumption | crossover at or below 3.92 Hz; notch on the measured pod-on-base mode; the loop is the integrator's |
| Pod-on-base mode | R-STAB-LE-1 | GVT: 19.6 to 24.4 Hz and >= 2 x the measured wing band top; below 15.2 Hz the gimbal base does not fly |
| Base rocking stiffness | R-STAB-LE-2 | >= 481 N m/rad at the pad |
| Pad motion in turbulence | R-STAB-LE-3 | flight record within a factor of 2 of the base-motion spec |
| Wing skin over the pad | owner decision | not credited; +14.4 % kept as reserve |
| Flutter band | ATP-9 | not re-run for the pylon add; the GVT decides |
| Recovery canopy and airbag | R-rec-LE-1, R-rec-LE-3, R-rec-LE-11 | drop tests; landing pitch attitude |
| Hot sortie, pack temperature | R-ENV-LE-6 | measured on the first hot-day flight |
| Climb and cruise power | R-PROP-LE-2, R-PROP-LE-3 | flight-test values |
| Launcher g | R-ops-LE-1 | instrumented launch within 3 % of the computed g (computed peak 5.988 g against 6.0 g allowable) |
| Mesh node figures | R-MSH-8, R-MSH-9, R-MSH-10 | case temperature at the real mean draw (position ASSUMED) and with the ground fan, the cold soak of the pre-warm rule (tray air at or above -35 C), signed stream on real traffic, failover times (5 s and 45 s ASSUMED) |
| Shop rates and hours | R-MFG-10 | first-article time study |
| ASSUMED class values | mfg 14, lam assumptions | shop tolerances, adhesive class figures, SHEAR_KD 0.95, pin shear CV 5 %, crush-block footprint, sink pad 0.3 K/W and 85 C limit |

### 6.3 Open items the shop cannot fix (designer's)

1. Co-laid wing pad R-STAB-LE-7: shop acceptance needed before the first wing (shop's item).
2. PAY-20: still air 106.5 C against 85 C cannot pass; it passes on paper only with a ground-support fan of 1.0 m/s (80 C). The ATP line must say so.
3. R-mass-LE-4 NOT MET, owner-accepted: 62.688 kg, +1.116 kg over the 26E's 61.573 kg mass
   match; load cases re-qualified at 62.688 kg (designer).
4. Tray and module sized at 4 strings by `pay`, `sd`, `lam`, `install`, `loft`: their loads are
   conservative at 3.
5. Keel bulkhead station: confirm the jig station before drilling (step 4.9).
6. Pylon fuse floor against ice: `env` R-ENV-LE-8 raises the floor to 45.4 N; PAY-16 / PAY-17 are
   printed at dry values. Ask the designer which floor to calibrate to; do not choose it yourself.
7. Tray station: `pay` 0.2 m, `loft` 0.195 m; the tray chain carries the difference.
8. Bus sag: `sys` 35.62 V loaded low against `pay`'s 36 V soft cut-out.
9. Pylon base model is a lower bound (no preload, no contact, SHEAR_KD 0.95 ASSUMED).
10. Nose vent (cross-audit X-25 now passes on paper, X-25b FAIL): `ops` requires 8.77 cm^2; `lam`
    proposes a latched relief flap of 12 cm^2 (R-LAM-LE-9), sealed in flight. The site is open: the
    belly has no opening window (panel limit 212 Pa equals the belly suction 0.60 x q at V_D), so
    the structural lead picks a site with at most 0.40 x q from a measured Cp. Flap mass about 8 g,
    ESTIMATED, not booked. The closure panel is unchanged. Do not cut a vent the designer has
    not drawn.
11. Catapult shoe: `ops` finds the corner peak puts 5,521 N ultimate on the shoe against
    layer 2's 5,303 N, "NOT covered" (ops 6). Not listed in the handover.
12. Forward-module join limits: FM-3 / FM-4 allow 1.143 V / 9.529 %; `sys` R-sys-LE-4 asks
    <= 0.57 V (4.8 % SOC); `ops` says modules are matched to 70 mV per cell. Use the ATP and ask
    the designer.
13. String count and station time (owner confirmed 2026-10-07). The station-time count is 4 strings, 63.657
    kg, 3.456 h: it breaks the launcher ceiling by 0.845 kg, so "station-time floor first" cannot
    be met. The package adopts the most strings the launcher accepts, 3: 62.688 kg, ceiling margin
    +0.123 kg, station time 3.376 h, 157 s (about 1.3 %) under the 3.42 h floor (R-mass-LE-5 NOT
    MET), station-time growth gate -0.538 kg (R-mass-LE-9 NOT MET). Rejected: the mass-matched 1
    string (12S19P, 4,465 Wh, 60.751 kg), 3.210 h, 754 s short. Options: accept 3.376 h and confirm
    the ceiling-count fallback (recommended); raise the launcher ceiling by 0.85 kg or take mass
    out elsewhere to hold the floor at 4 strings; cut the node's draw (even at its 8 W floor 3
    strings stay short, about 11 W less is needed and the floor draw alone costs 113 s); relax the
    floor. The owner confirmed the ceiling-count fallback on 2026-10-07: the pack stays as built
    here (R-mass-LE-5 and R-mass-LE-9 stay NOT MET, accepted deviation).
14. Mesh node (`msh`): R-MSH-8 hot flight OPEN (bench), case 78 C at the bracket-coupled
    coefficient (+7 K to 85 C), 124 C in still air. R-MSH-9 hot ground soak OPEN (bench), 82 C
    transmit-inhibited (+3 K), 98 C at the mean draw (-13 K): on the ground the node is powered
    only with transmit inhibited and the ground fan on, never at the mean draw. R-MSH-10 cold
    BOOKED: bay air -46.5 C is 6.5 K below the -40 C limit at switch-on, so the node stays off
    until the tray air is at or above -35 C on a ground probe (ground pre-warm, bench cold soak
    proves it, thermostat film heater the fallback). R-MSH-11 MET (ruled 2026-10-07): standard
    single-band SC4400E, 258 g, -40 to +85 C; the 2021 sheet's 1134 g and +65 C is superseded; the
    purchase order names the SKU and Silvus confirms. The mean draw position and the 5 s and 45 s
    timeouts are ASSUMED. The package books the node receive-only in EMCON-0; the owner rules
    whether a silent aircraft leaves the mesh.

### 6.4 Call the designer if (handover 9)

1. Weighed mass outside 59.55 to 65.82 kg or CG outside 0.126 to 0.376 MAC (ATP-1, ATP-3).
2. Tip deflection at +4.54 g outside 79 to 133 mm, or GVT first bending outside 6.26 to 7.66 Hz
   (ATP-6, ATP-9). Stop before the next wing is laid.
3. A pylon fuse releases outside 40.1 to 80.2 N (PAY-16). Runner-up: the panel step (PAY-22).

## 7. Status of the key inputs

| Input | Value | Status | Source |
|---|---|---|---|
| Aircraft mass (composed) | 62.688 kg | CALCULATED | mass, mfg |
| CG, full set | 26.96 % MAC, x 1.485 m | CALCULATED | mass 1, 4 |
| Pack usable energy | 4,935 Wh (12S21P) | CALCULATED (cell ASSUMED) | mass, ops |
| Cell | Si-anode 21700, 370 Wh/kg class | ASSUMED | handover 4, mfg 4 |
| P45B price | USD 6.99 | CITED (18650batterystore.com, 2026-09-27) | handover 4 |
| T-Motor U11 II price | USD 349.90 | CITED (irlock.com, 2026-09-27) | handover 4 |
| EUR/USD | 1.1225 | ASSUMED until the ECB sheet is refreshed | handover 4 |
| All other prices, lead times | bands | ASSUMED | handover 4, 6 |
| Twill ply thickness | 0.247 mm | CITED from lam26e; confirm on the cured-ply coupon | handover 3 |
| Resin dry Tg | >= 120 C | requirement (R-LAM-5) | parent lam |
| Cure cycle holds, pot life, ramp | Cycle A/B | ASSUMED (laminating-resin TDS class) | parent mfg assumptions |
| Adhesive allowable at soak | 8.15 MPa | CALCULATED (B-basis on ASSUMED class figures) | LE lam |
| Wing, tail, pod laminates | frozen schedules | CALCULATED (parent lam), CITED into LE | parent lam, LE lam |
| Pad co-laid floor | 19.607 Hz | CALCULATED (FE lower bound) | stab |
| SHEAR_KD | 0.95 | ASSUMED | stab |
| Adhesive slip modulus (bonded option) | 0.7 GPa, 0.20 mm | ASSUMED | stab |
| Pin release | 57.4 N | CALCULATED (tau_u 207 MPa, MMPDS class) | LE lam |
| Pin shear scatter | CV 5 % | ASSUMED | LE lam |
| Turbulence basis | von Karman, L = 2,500 ft | CITED (MIL-F-8785C, MIL-HDBK-1797) | handover 10 |
| Launcher corner pressure | 7.017 bar(g) | CALCULATED | ops |
| Thermal runaway figures | 0.36 / 0.58 / 1.00 m | CALCULATED (parent's model) | ops 5a |
| Vent gas temperature, C_D | 600 K, 0.6 | ASSUMED | ops 5a |
| Storage group | <= 8 sets, 50 kWh | CITED (NFPA 855, by the parent) | ops 5a |
| Shop tolerances of new parts | class figures | ASSUMED | mfg 14 |
| Shop hours and rates | 274.44 h first unit | ASSUMED rates | mfg 14, parent mfg |
| SDR tray case model | 0.3 K/W, 85 C limit | ASSUMED | install 6 |
| Station time, 3 strings, trimmed | 3.376 h (3.42 h floor: -157 s) | CALCULATED; R-mass-LE-5 NOT MET, fallback confirmed by the owner 2026-10-07 | mass 5 |
| Launcher ceiling margin | +0.123 kg | CALCULATED | mass 3 |
| Mesh node set mass | 452.2 g (258 g node, standard single-band SC4400E) | ESTIMATED class masses; variant ruled 2026-10-07 (R-MSH-11 MET) | msh 1 |
| Mesh node power at the 12 V rail | 8 W floor, 17.4 W mean, 26.7 W ceiling | floor and ceiling vendor; mean position ASSUMED | msh 3 |
| Mesh node price | USD 3,000 to 9,000 | ASSUMED, quote only, ITAR | mfg |
| Mesh-loss and both-loss timeouts | 5 s / 45 s | ASSUMED | msh 5 |
| Bus sag loaded low | 35.62 V | CALCULATED | sys |
| Fastener torques | none | not specified in the package: builder to define | - |

---

# ЧАСТИНА 2: УКРАЇНСЬКОЮ

Числа подано з десятковою крапкою, як у пакеті; тисячі відокремлено пробілом. Назви файлів,
номери деталей, ідентифікатори вимог і рядків випробувань (ATP-n, FM-n, PAY-n, R-...) залишено
латиницею. Якщо цей посібник і модуль розходяться, правильний модуль.

## 0. Обсяг, передумови, спільне та нове

### 0.1 Статус проєкту

- TRL 2. Нічого не виготовлено, не зважено, не випробувано і не літало. Кожен перший виріб є
  прототипом.
- Виробник прототипу доводить і кваліфікує виріб (розділ 6). Усі відкриті питання розділу 6.3
  належать конструктору; цех не може їх закрити.
- Шасі немає (не застосовується): старт з пневматичної катапульти через башмак катапульти,
  посадка на рифлений хрестоподібний купол і повітряну подушку.

### 0.2 Що будується

| Параметр | Значення | Джерело |
|---|---:|---|
| Маса літака, повний комплект (сума BOM = зведений баланс мас) | 62.688 кг | handover 1, mfg 1 |
| Власне виготовлення / постачання інтегратора | 60.7923 кг / 1.8962 кг | заголовок лістингу mfg |
| Маса батьківського 26E (BOM) | 61.611 кг | handover 1 |
| Батарея | 12S21P: основний 12S18P (216 елементів) + передній 12S3P (36 елементів), 252 елементи | handover 1, 3 |
| Корисна енергія батареї (зведена) | 4 935 Вт·год | mass, ops |
| Час на патрулюванні, повна модель з триммуванням | 3.376 год, на 157 с менше за поріг 3.42 год (R-mass-LE-5 НЕ ВИКОНАНО) | mass 5, 12 |
| Запас до стелі катапульти, кутова точка (висока місцевість, спека) | +0.123 кг (62.688 з 62.812 кг) | mass 3 |
| Комплект вузла mesh-зв'язку (клас Silvus StreamCaster) | 452.2 г; 17.4 Вт середня на шині 12 В | msh |
| Креслень у дереві | 116 (батьківський 74) | handover 2 |
| Рядків BOM | 92 | handover 4 |
| Позначень GD&T | 14 (9 збережено, 5 нових) | handover 3 |
| Рядків приймальних випробувань | 91 (26 без змін, 30 з новими межами, 35 нових), 45.5 год | handover 8 |
| Трудомісткість, перший / десятий виріб | 274.44 год / 160.0 год | handover 6 |
| Календар виготовлення одного виробу | 16.27 робочого дня (зміна 8 год, 2 особи) | handover 6 |

Кількість ланцюгів. Кількість ланцюгів за часом на патрулюванні дорівнює 4 (12S22P, 5 170
Вт·год, 63.657 кг, 3.456 год на патрулюванні). Із вузлом mesh у балансі мас (0.452 кг, 17.4 Вт)
вона перевищує стелю катапульти на 0.845 кг, тому правило власника "спершу поріг часу на
патрулюванні" виконати неможливо. Пакет приймає найбільшу кількість ланцюгів, яку допускає
катапульта: 3 (12S21P, батарея, що будується в цьому посібнику). Ціна: поріг часу на
патрулюванні не досягнуто на 157 с (R-mass-LE-5 НЕ ВИКОНАНО), а межа приросту маси за часом на
патрулюванні становить -0.538 кг (R-mass-LE-9 НЕ ВИКОНАНО). Власник підтвердив цю запасну
норму 2026-10-07 (рішення пакета від 2026-10-07 на додачу до рішення від 2026-10-06; обидві
вимоги лишаються НЕ ВИКОНАНО як прийняте відхилення); інше рішення змінило б батарею і цей
посібник (розділ 6.3, пункт 13).

### 0.3 Передумови

1. Заморожені креслення 26E (`fischer26e_mfg.py` розділ 2, `out/pages_fischer26e_mfg.md`),
   зафіксовані контрольними сумами у `FROZEN-26E-MANIFEST.txt`. 26E-LE їх не змінює.
2. Дерево змін, BOM і ATP 26E-LE у `out/pages_fischer26ele_mfg.md`.
3. Письмова згода цеху на спільну викладку накладки крила (R-STAB-LE-7) ДО викладки першого
   крила (крок 4.5). Це єдине відкрите питання з боку цеху.
4. Інтерфейсні рядки BOM надіслано інтегратору в перший день із запитом дати постачання LRU.
5. Усі вимірювання кроку 4.1 пройдено.

### 0.4 Спільне з батьківським 26E (виготовляється точно як 26E)

| Клас | Креслень | Деталей | Маса, кг |
|---|---:|---:|---:|
| COMMON (той самий номер, та сама деталь) | 49 | 45 | 41.183 |
| MODIFIED (та сама деталь, новий дефісний номер, напр. 26E-211-1) | 21 | 12 | 14.667 |
| DELETED | 4 | 4 | 0.000 |
| NEW (26ELE-nnn) | 46 | 44 | 6.838 |

Частка COMMON плюс MODIFIED становить 0.891 (89 %) маси LE; COMMON за кількістю деталей 0.446.

За кресленнями 26E без змін: пара консолей крила 26E-100 (15.249 кг), хвостова група 26E-300
(5.527 кг), основний модуль батареї 12S18P (216 елементів), двигун, повітряний гвинт, регулятор
обертів (ESC), сервоприводи, авіоніка, башмак катапульти, не перераховані елементи системи
порятунку, трубка Піто та контролер нагрівачів.

Один виняток на крилі: дві посилені накладки під пілонами мають по 4 додаткові шари (з 4 шарів
до 8, спільна викладка, крок 4.5). Крило залишається в класі COMMON; ця зміна схеми викладки не
є зміною креслення в дереві.

### 0.5 Нове та змінене

| Клас | Креслення | Що змінюється |
|---|---|---|
| MOD | 26E-000-1 | загальний вид перевипущено: колодязь турелі закрито, передній модуль і лоток SDR |
| MOD | 26E-200-1 | монтаж гондоли: колодязь закрито панеллю; кільова перегородка й основна батарея на 20 мм назад |
| MOD | 26E-211-1 | половини оболонки гондоли: отвір турелі закрито, вирізано посадкову полку панелі |
| MOD | 26E-213-1 | перегородка гімбала/батареї переміщена на 20 мм назад, накладка по всьому диску |
| MOD | 26E-500-1 | батарея: основний модуль 12S18P без змін плюс передній модуль 12S3P |
| MOD | 26E-700-1 | монтаж корисного навантаження: лоток SDR, пілони щоглових гімбалів, DOM |
| MOD | 26E-703-1, 26E-704-1 | щоглові гімбали і DOM: LRU від інтегратора |
| MOD | 26E-800-1, 26E-802-1 | авіоніка і джгут: джгут втрачає 17.8 м і отримує 35.0 м трас |
| MOD | 26E-804-1 | наземний кабель живлення на 476 Вт (26E 391 Вт) |
| MOD | 26E-900-1 | комплект для умов середовища: нагрівачі турелі вилучено, додано плівку лотка SDR |
| MOD | 26E-010-1, 26E-020-1 | креслення GD&T і програма ATP перевипущені |
| MOD | 26E-600-1, 601-1, 603-1, 606-1, 607-1, 608-1, 612-1 | елементи системи порятунку перераховані під масу LE |
| DEL | 26E-701, 26E-702, 26E-903, 26E-904 | турель, Starlink Mini з кріпленням, нагрівач вікна турелі, плівковий нагрівач основи турелі |
| DEL | оснащення | кондуктор свердління кільця турелі |
| NEW | 26ELE-211, 212 | панель закриття колодязя турелі, 8 невипадних замків M4 на чверть оберту |
| NEW | 26ELE-231 до 236 | кронштейни-підвіски лотка, накладки на перегородку, накладка кільової перегородки, підлога лотка, 4 болти M5, стяжні ремені |
| NEW | 26ELE-550 до 560 | передній модуль батареї 12S3P, 36 елементів |
| NEW | 26ELE-750, 754, 756, 757, 911 | лоток SDR: корпус, фрезерований радіатор, повітрозабірний канал, плівковий нагрівач |
| NEW (від інтегратора) | 26ELE-751, 752, 753, 758 | внутрішні блоки ядра SDR, лише інтерфейс і маса |
| NEW | 26ELE-761 | зрізні адаптери пілонів (2): хвостовик, гніздо, 12-шарова пластина, зрізний штифт |
| NEW | 26ELE-771 | накладки під DOM (4) |
| NEW | 26ELE-811 до 817 | кабельні комплекти і роз'єми: носова шина, комплекти пілонів, дорсальний комплект, лінії даних, коаксіал C2, 6 роз'ємів, 7 роз'ємів SMA |
| NEW | 26ELE-781 до 786 | комплект ідентифікації: радіомодулі, хост, антени, перетворювачі, джгут, плівкові нагрівачі |
| NEW | 26ELE-787 до 789 | комплект вузла mesh-зв'язку: вузол з кріпленням, 2 антени на верхах балок, джгут M1 до M4 (2 коаксіали, живлення 12 В, Ethernet до ядра SDR) |

## 1. Матеріали та витратні матеріали

### 1.1 Матеріали для формування композитів (сторінки `lam` і `mfg` батьківського виробу)

| Матеріал | Специфікація в пакеті | Джерело |
|---|---|---|
| Вуглецеве волокно, саржа | клас T700, 200 г/м^2 сухої тканини, затверділий шар 0.247 мм, 0.352 кг/м^2 на затверділий шар; товщина шару в межах +/-10 % (R-LAM-1) | parent mfg 2, parent lam |
| Вуглецеве волокно, односпрямоване (UD) | T700S UD, 0.352 кг/м^2 на затверділий шар, 0.247 мм/шар | parent mfg 2, parent lam 3 |
| Заповнювач | PMI-пінопласт, клас 51 до 52 кг/м^3 (клас Rohacell 51 WF), робоча температура >= 103 °C, зсув заповнювача >= 0.46 МПа після прогріву (R-LAM-7); не PVC | parent lam |
| Сполучна смола | епоксидна, суха Tg >= 120 °C і волога Tg >= 100.1 °C за DMA (R-LAM-5); смола родини з сухою Tg 85 °C не відповідає | parent lam R-LAM-5 |
| Конструкційний клей | двокомпонентна зміцнена епоксидна паста, полімеризація при кімнатній температурі, клас Loctite EA 9394; міцність на зсув B-basis >= 11.5 МПа в польоті, 8.2 МПа після прогріву, суха Tg >= 100 °C (R-LAM-8); нові клейові з'єднання LE перевірено на 8.15 МПа | parent lam 6, LE lam |
| Труби хвостових балок | купуються, препрег намотуванням, [45w]1 [0]10 [45w]1, стінка 1.44 мм, за R-LAM-10 | parent lam 5 |
| Смола для форм | HDT >= 120 °C (R-MFG-1) | parent mfg |
| Зовнішнє покриття | сонячне поглинання <= 0.40 (R-LAM-6), прийнято світло-сірий колір | parent lam |
| Заливальний компаунд батареї | 3M Scotch-Weld DP420 (нижній рівень) | handover 4 |
| Дріт зрізного штифта пілона | дріт 6061-T6, діаметр 0.42 мм, запас з кроком 0.01 мм | LE lam 2c |

Об'ємна частка волокна >= 0.45, пористість <= 3 % (ASTM D3171) на кожній панелі (R-LAM-1).

Загальна площа шарів, заповнювача і вакуумного мішка для комплекту LE: деталі 26E разом мають
48.44 м^2 шарів, 14.53 м^2 заповнювача і 18.43 м^2 мішка (parent mfg 2). Додаткова площа шарів
LE: у пакеті не вказано: визначає виробник. Плівка для вакуумного мішка, жертовна тканина,
дренажний матеріал, роздільний засіб, обладнання для змішування і дозування: у пакеті не
вказано: визначає виробник.

### 1.2 Специфікація (BOM, 92 рядки, 62.688 кг)

Статуси: CITED (ціна з датованої сторінки), SERIES (каталожна серія: уточнити суфікс замовлення
перед замовленням), QUOTE (каталожної деталі немає), RAW (заготовка), PRINT (виготовлення за
кресленням друком), FURNISHED (постачає інтегратор, лише інтерфейс і маса, без ціни). Клас: COM
спільна, MOD змінена, NEW нова. Маса, кг, на весь рядок.

| Id | К-сть | кг | Клас | Статус | Позиція |
|---|---:|---:|---|---|---|
| 26E-100 | 1 | 15.249 | COM | - | пара консолей крила, як викладено (з балансирами від флатеру) |
| 26E-200-1 | 1 | 4.937 | MOD | - | гондола: оболонка, шпангоути, перегородка гімбала, центроплан, накладки |
| 26E-218 | 1 | 0.223 | COM | - | зализ крило-гондола, r 30 мм, обидва боки |
| 26E-220 | 1 | 0.206 | COM | - | кільові балки + підлога під батареєю |
| 26E-221 | 1 | 0.073 | COM | RAW | напрямні батареї, 2 алюмінієві кутники |
| 26E-222 | 1 | 0.060 | COM | SERIES | ремені + пряжки |
| 26E-223 | 1 | 0.040 | COM | SERIES | замки люків |
| 26E-300 | 1 | 5.527 | COM | SERIES | хвостова група: горизонтальне оперення, кілі, гнізда, хвостові стійки, балки |
| 26E-950 | 1 | 0.250 | COM | - | башмак катапульти (фрезерований 7075) |
| 26E-190 | 1 | 0.000 | COM | - | клей + фарба (лише матеріали; маса в рядках вище) |
| 26E-191 | 1 | 0.000 | COM | SERIES | кріплення, вставки, петлі, втулки |
| 26E-501 | 216 | 13.392 | COM | QUOTE | елементи, 216 + 5 % запасу, Si-анод 21700, клас 370 Вт·год/кг |
| 26E-502 | 4 | 0.674 | COM | PRINT | тримачі елементів, 4 друковані пластини |
| 26E-503 | 1 | 0.638 | COM | RAW | нікелеві шини + мідні перемички + виводи |
| 26E-504 | 1 | 0.160 | COM | QUOTE | плата BMS + контактор + джгут балансування |
| 26E-511 | 1 | 0.240 | COM | - | корпус, 2 шари вуглепластику + ізоляційна вкладка |
| 26E-512 | 1 | 0.047 | COM | SERIES | ізоляція 5 мм (за env) |
| 26E-513 | 1 | 0.080 | COM | SERIES | плівковий нагрівач |
| 26E-514 | 1 | 0.150 | COM | SERIES | компаунд, клей, кріплення |
| 26E-515 | 1 | 0.015 | COM | SERIES | основний роз'єм, половина батареї |
| 26E-410 | 1 | 1.572 | COM | QUOTE | двигун, зовнішній ротор R-PD-MOTOR |
| 26E-411 | 1 | 0.171 | COM | QUOTE | повітряний гвинт, складаний, 32 дюйми |
| 26E-412 | 1 | 0.097 | COM | - | монтажна плита + дистанційні стійки + болти |
| 26E-414 | 1 | 0.111 | COM | - | моторна перегородка, тришарова |
| 26E-415 | 1 | 0.200 | COM | QUOTE | ESC |
| 26E-416 | 1 | 0.150 | COM | - | радіатор ESC + повітряний канал |
| 26E-801 | 1 | 0.450 | COM | SERIES | авіоніка: Jetson Orin NX + носій, FC, GNSS, ППД, RC |
| 26E-804-1 | 1 | 0.030 | MOD | SERIES | наземний кабель живлення, бортова частина |
| 26E-803 | 1 | 0.850 | COM | SERIES | сервоприводи (5, промислові для БПЛА, 150 г) + тяги |
| 26E-600-1 | 1 | 2.805 | MOD | SERIES | тканина купола (MIL-C-7020 Type I, 1.1 oz) |
| 26E-601-1 | 1 | 1.708 | MOD | SERIES | стропи, 24 x MIL-C-5040 Type II |
| 26E-602 | 1 | 0.022 | COM | SERIES | вільний кінець 1.0 м, MIL-W-4088 Type IV |
| 26E-603-1 | 1 | 0.059 | MOD | SERIES | гілки вуздечки 1.09 + 1.57 м, MIL-W-4088 |
| 26E-604 | 1 | 0.060 | COM | - | вертлюг |
| 26E-605 | 1 | 0.080 | COM | - | вузли кріплення вуздечки (2) |
| 26E-606-1 | 1 | 0.439 | MOD | SERIES | рифлення: 48 кілець, 3 рифувальні шнури, 6 різаків |
| 26E-607-1 | 1 | 0.345 | MOD | - | витяжний парашут D_o 1.87 м + пружина |
| 26E-608-1 | 1 | 0.406 | MOD | - | камера купола |
| 26E-609 | 1 | 0.120 | COM | - | кришка відсіку, замок, розчеплення |
| 26E-610 | 1 | 0.060 | COM | - | відчеплення купола при приземленні + контактний датчик |
| 26E-611 | 1 | 0.050 | COM | - | секвенсор, коло підриву різаків |
| 26E-612-1 | 1 | 0.773 | MOD | - | повітряна подушка 0.45 x 0.60 x 0.43 м, вентилятор, стулки, ремені |
| 26E-613 | 1 | 0.080 | COM | - | носовий енергопоглинальний блок |
| 26E-902 | 1 | 0.025 | COM | SERIES | обігрівна трубка Піто (без простої трубки) |
| 26E-905 | 1 | 0.060 | COM | - | контролер нагрівачів, датчики, проводка |
| 26E-802-1 | 1 | 1.647 | MOD | SERIES | джгут проводів, траси 26E, що залишаються |
| 26ELE-811 | 1 | 0.128 | NEW | SERIES | носова шина: живлення від батареї до лотка SDR, з'єднання переднього модуля |
| 26ELE-812 | 1 | 1.491 | NEW | SERIES | кабельні комплекти пілонів L + R: живлення 24 В + CAN + блокування |
| 26ELE-813 | 1 | 0.250 | NEW | SERIES | дорсальний комплект: 24 В + CAN + блокування, коаксіал |
| 26ELE-814 | 1 | 0.103 | NEW | SERIES | лінії даних ядра і заборони |
| 26ELE-815 | 1 | 0.022 | NEW | SERIES | коаксіал C2, від ядра SDR до черевного елемента |
| 26ELE-816 | 6 | 0.000 | NEW | SERIES | роз'єми корисного навантаження: круглі розміру 9 x 4, клас XT60 x 1, з ключем |
| 26ELE-817 | 7 | 0.000 | NEW | SERIES | прохідні роз'єми SMA x 7 (пілони 2 x 3, DOM 1) |
| 26ELE-211 | 1 | 0.089 | NEW | - | панель закриття колодязя турелі: тришаровий диск, вклеєне кільце |
| 26ELE-212 | 8 | 0.024 | NEW | SERIES | кріплення панелі, 8 невипадних M4 на чверть оберту |
| 26ELE-231 | 1 | 0.060 | NEW | - | кронштейни-підвіски лотка (2), 16 шарів QI |
| 26ELE-232 | 1 | 0.030 | NEW | - | накладки на перегородку (2) + клей + розширення клейової полки |
| 26ELE-233 | 1 | 0.072 | NEW | - | накладка кільової перегородки, по всьому диску, PMI |
| 26ELE-234 | 1 | 0.032 | NEW | - | підлога лотка, саржа 2+2 на PMI 5 мм |
| 26ELE-235 | 4 | 0.019 | NEW | SERIES | болти лотка, 4 x M5 A4-70 |
| 26ELE-236 | 2 | 0.049 | NEW | SERIES | ремені лотка + пряжки (2) |
| 26ELE-551 | 36 | 2.232 | NEW | QUOTE | передній модуль: елементи, 36 x 21700 (3 ланцюги x 12S) |
| 26ELE-552 | 1 | 0.106 | NEW | PRINT | передній модуль: тримачі елементів, 4 друковані пластини |
| 26ELE-553 | 1 | 0.109 | NEW | RAW | передній модуль: нікелеві шини + мідні перемички + виводи |
| 26ELE-554 | 1 | 0.100 | NEW | QUOTE | передній модуль: плата контролю BMS (підлегла) + джгут балансування |
| 26ELE-555 | 1 | 0.072 | NEW | RAW | передній модуль: корпус, 2 шари вуглепластику |
| 26ELE-556 | 1 | 0.014 | NEW | SERIES | передній модуль: пінна ізоляція |
| 26ELE-557 | 1 | 0.024 | NEW | SERIES | передній модуль: плівковий нагрівач |
| 26ELE-558 | 1 | 0.025 | NEW | SERIES | передній модуль: компаунд, клей, кріплення |
| 26ELE-559 | 1 | 0.005 | NEW | SERIES | передній модуль: запобіжник ланцюга + тримач |
| 26ELE-560 | 1 | 0.015 | NEW | SERIES | передній модуль: роз'єм, половина модуля |
| 26ELE-751 | 1 | 0.064 | NEW | FURNISHED | ядро SDR: SoM + носій (4 x M3 на підлозі лотка) |
| 26ELE-752 | 1 | 0.076 | NEW | FURNISHED | ядро SDR: тракт C2 (вхід SMA, вихід SMA) |
| 26ELE-753 | 1 | 0.222 | NEW | FURNISHED | ядро SDR: перетворювач 43 В у 24/12/5 В (вхід 36 до 50 В, 3 захищені виходи) |
| 26ELE-754 | 1 | 0.463 | NEW | RAW | корпус лотка SDR, алюмінієва коробка 2 мм + кришка, ущільнювач EMI |
| 26ELE-756 | 1 | 0.089 | NEW | RAW | радіатор SDR, фрезеровані ребра |
| 26ELE-757 | 1 | 0.027 | NEW | PRINT | повітрозабірний канал SDR, друкований |
| 26ELE-758 | 1 | 0.016 | NEW | FURNISHED | ядро SDR: модуль захисту і фільтрів (вхід SMA, вихід SMA) |
| 26E-703-1 | 2 | 1.186 | MOD | FURNISHED | LRU щоглового гімбала (2) |
| 26ELE-761 | 2 | 0.132 | NEW | RAW | зрізні адаптери пілонів (2): хвостовик, гніздо, пластина, зрізний штифт |
| 26ELE-781 | 2 | 0.011 | NEW | - | радіомодулі ідентифікації: E22-400T30S (433 МГц) і E22-900T30S (868/915 МГц) |
| 26ELE-782 | 1 | 0.003 | NEW | - | хост ідентифікації: плата ESP32-C3 з роз'ємом антени u.FL |
| 26ELE-783 | 3 | 0.032 | NEW | - | антени ідентифікації: спіральна 433 МГц, штирьова 868/915 МГц, штирьова 2.4 ГГц, виводи |
| 26ELE-784 | 3 | 0.027 | NEW | - | перетворювачі ідентифікації 12 В у 5 В (3), кронштейни і втулки |
| 26ELE-785 | 1 | 0.095 | NEW | - | комплект джгутів ідентифікації R1 до R7: живлення, послідовні лінії, коаксіал до антени переднього гребеня |
| 26ELE-786 | 2 | 0.012 | NEW | - | плівкові нагрівачі ідентифікації з термостатом (2): два блоки E22, холодний кут |
| 26ELE-787 | 1 | 0.298 | NEW | - | вузол mesh: клас Silvus StreamCaster 4400 Enhanced, з монтажною плитою |
| 26ELE-788 | 2 | 0.040 | NEW | - | антени mesh (2): чвертьхвильові 0.25 м на несучій, основа TNC, кронштейн, втулка |
| 26ELE-789 | 1 | 0.114 | NEW | - | джгут mesh M1 до M4: два коаксіали, живлення 12 В, лінія Ethernet до ядра SDR |
| 26E-704-1 | 1 | 0.332 | MOD | FURNISHED | LRU дорсальної щогли DOM |
| 26ELE-771 | 1 | 0.023 | NEW | - | накладки під DOM (4 шари, вклеєні під верхом гондоли) |
| 26ELE-911 | 1 | 0.024 | NEW | SERIES | плівковий нагрівач лотка SDR + NTC |
| **Разом** | | **62.688** | | | 92 рядки |

Групи BOM: планер 19 рядків 26.941 кг; батарея 19 рядків 18.099 кг; силова установка 6 рядків
2.301 кг; корисне навантаження 11 рядків 2.629 кг; авіоніка 20 рядків 5.603 кг; система
порятунку 14 рядків 7.008 кг; комплект середовища 3 рядки 0.109 кг.

### 1.3 Названі серії постачальників (нижній рівень, якщо не зазначено; уточнити суфікс замовлення)

| Позиція | Серія нижнього рівня | Примітка |
|---|---|---|
| Елементи | Si-анод 21700, клас 370 Вт·год/кг | QUOTE; ціна як 3x Molicel INR21700-P45B (USD 6.99 CITED, 18650batterystore.com, 2026-09-27); P45B купувати за найкращою ціною, конструкторських дій не потрібно |
| Тримачі елементів | PA12-CF, бюро MJF/SLS | PRINT |
| BMS | власна плата на TI BQ76952 плюс драйвер контактора | QUOTE |
| Основний роз'єм | пара Amass XT90-S з іскрогасінням | SERIES |
| Запобіжник ланцюга | Littelfuse MIDI 0498, 58 В DC (уточнити суфікс струму) | НЕ використовувати серію 0287 ATO: 32 В DC |
| Компаунд | 3M Scotch-Weld DP420 | SERIES |
| Плівковий нагрівач | Omega KHLV Kapton, на замовлення | SERIES |
| Пінопласт | PE 5 мм (клас Plastazote LD33) | SERIES |
| Двигун | масштабований клас T-Motor U11 II (U11 II USD 349.90 CITED, irlock.com, 2026-09-27) | QUOTE |
| Повітряний гвинт | складаний 32 дюйми, 3 лопаті, відносний крок 0.9 | QUOTE |
| ESC | клас 200 г HV, 14S, 150 А | QUOTE |
| Сервоприводи | промислові для БПЛА, 150 г, -40 °C | SERIES |
| Труби хвостових балок | вуглепластик намотуванням, полімеризація постачальника, за R-LAM-10 | SERIES |
| Тканина купола / шнур / стрічка | MIL-C-7020 Type I 1.1 oz рип-стоп / MIL-C-5040 Type II / MIL-W-4088 Type IV 1 дюйм | SERIES |
| Монтажний провід | M22759/32 PTFE, посріблена мідь | SERIES |
| Коаксіал | Times LMR-200-UF | SERIES |
| Вузол mesh | Silvus StreamCaster 4400 SC4400E Enhanced, стандартний однодіапазонний варіант, 258 г, від -40 до +85 °C, 9 до 20 В (специфікація 2026; рішення 2026-10-07) | лише QUOTE; ціна ASSUMED USD 3 000 до 9 000 (EUR 2 673 до 8 018); ITAR (питання дотримання вимог, вирішує власник); замовлення на купівлю називає SKU, і Silvus підтверджує (R-MSH-11 ВИКОНАНО) |
| Антени mesh | чвертьхвильовий штир 0.25 м, основа TNC, кронштейн, діелектрична втулка | ціна класу ASSUMED, EUR 27 до 80 за пару |
| Круглий роз'єм | розмір 9, 7 контактів, IP67 (клас LEMO 0B) | SERIES |
| Роз'єм SMA | 50 Ом, IP67 (клас Amphenol RF) | SERIES |
| Кріплення | ISO 7380 / DIN 912 A2-70 / A4-70 | SERIES |
| Замок на чверть оберту | клас PEM CLS-M4 | SERIES |

### 1.4 Замовляти за терміном постачання (тижні, ASSUMED до пропозиції постачальника)

Елементи 20 до 30; двигун 12 до 20; складаний гвинт 10 до 16; LRU від інтегратора 8 до 16; труби
балок 8 до 12; текстиль системи порятунку і різаки 6 до 10; вуглецеве волокно і смола 4 до 8;
каталожні деталі 2 до 8.
Вузол mesh: термін постачання в пакеті не вказано; лише пропозиція постачальника.

## 2. Оснащення та стапелі

| Клас | Оснащення | EUR (від і до) |
|---|---|---|
| REUSED | форми оболонок крила (4, по 3.08 м^2), форми горизонтального оперення (2), форми кілів (2), пуансонна форма корпусу батареї; скляний стіл для викладки 2.4 x 1.2 м; оправки стінок лонжеронів (2); комплект оправок шпангоутів; оправка кільових балок; оправка гнізд балок / хвостових стійок; складальний стапель крила; кондуктор свердління кореневих вузлів; стапель кута установки оперення + вирівнювання балок (інструмент на 0.1 град); кондуктори свердління башмака катапульти і моторної перегородки; піч постполімеризації (внутрішня довжина >= 3.64 м, 100 °C +/-3 K); вакуумний насос, колектор, манометри; лінія батарей (тестер ємності на 48 каналів, апарат контактного точкового зварювання з інвертором DC + тестер на відрив, робоче місце ESD, вогнетривка шафа для батарей + вогнегасник AVD + лотки з піском, тестер ізоляції 500 В + високовольтний тестер, циклер 12S 30 А + захисний екран, тепловізор); важільна система випробувального навантаження; стенд на відрив башмака катапульти; триточкові ваги (3); цифровий інклінометр 0.01 град | 52 784 до 135 097 |
| MODIFIED | форми половин гондоли (2, по 1.34 м^2, тепер з посадковою полкою панелі); складальний стапель гондоли / центроплану | 4 407 до 10 616 (доопрацювання 441 до 2 654) |
| DELETED | кондуктор свердління кільця турелі | 600 до 1 500 |
| NEW (9 одиниць, 139 год на виготовлення) | див. таблицю нижче | 7 850 до 21 400 |

| Нове оснащення | Призначення | EUR |
|---|---|---|
| форма панелі закриття | робоча поверхня 0.073 м^2, диск + кільце | 400 до 1 000 |
| пуансонна форма корпусу переднього модуля | 0.144 м^2 | 400 до 1 000 |
| стапель вклеювання панелі закриття | утримує панель урівень з OML під час склеювання | 600 до 1 500 |
| стапель лотка | вклеювання і свердління кронштейнів і накладок | 800 до 2 200 |
| пристосування переднього модуля | стос тримачів 3 x 12 елементів | 1 500 до 4 000 |
| стенд калібрування зрізного запобіжника пілона | стенд на відрив, датчик сили 100 Н | 1 200 до 3 500 |
| пристосування перевірки розв'язки порту GNSS | екрановане пристосування (для PAY-9/PAY-10) | 2 500 до 7 000 |
| калібр кута накладки пілона | базова плита, калібрувальні плитки | 300 до 800 |
| шаблон вклеювання накладок DOM | 4 накладки, базовані на верх гондоли | 150 до 400 |

Порядок виготовлення форм: половини гондоли (вузьке місце, 104 год на один зйом), оболонки
крила, оперення, потім дрібне оснащення. NRE оснащення: EUR 8 291 до 24 054.

## 3. Приміщення та безпека

### 3.1 Дільниця композитів і піч полімеризації

| Параметр | Вимога | Джерело |
|---|---|---|
| Приміщення викладки | 20 до 25 °C, відносна вологість <= 60 % під час викладки (parent R-MFG-2); handover LE вказує 18 до 30 °C, вологість нижче 60 % (див. примітку 3.4) | parent mfg, handover 7 |
| Життєздатність смоли | 59 хв мокрої викладки на найгіршій формі (оболонки крила) при життєздатності 120 хв, бригада 2 особи | handover 7 |
| Вакуумний мішок | >= 80 кПа; падіння менше 5 кПа за 5 хв | parent R-MFG-2, handover 7 |
| Піч | внутрішня довжина >= 3.64 м; рівномірність прогріву в межах +/-3 K на останній витримці (100 °C) | handover 7, parent R-MFG-1 |
| Форми | смола для форм HDT >= 120 °C (на 20 K вище останньої витримки) | parent R-MFG-1 |
| Пил композитів, вплив смоли і клею (ЗІЗ, витяжка, захист шкіри) | у пакеті не вказано: визначає виробник | - |

### 3.2 Літієві батареї (12S21P, 252 елементи, 4 935 Вт·год корисної енергії)

- Максимальна напруга шини 50.4 В, у межах ISO 6469-3 клас A (60 В DC). Одна паралельна група
  основного модуля містить 415 Вт·год і замикається струмом 3 240 А (parent mfg 3).
- Елементи надходять і зберігаються при рівні заряду <= 30 % до кінцевого контролю (рівень для
  транспортування IATA PI 965). Пошкоджений корпус: карантин.
- Зона EPA за IEC 61340-5-1: система браслета <= 35 МОм, робочі поверхні <= 1 ГОм до землі; BMS
  в екранувальних пакетах. Ізольований інструмент (IEC 60900).
- Одночасно відкрита лише одна межа групи, решта під кришками. Відводи балансування захищені
  запобіжниками до підключення.
- Енергія зварювання кваліфікована на зразках на відрив; нагрів корпусу <= 10 K. Тепловізор під
  час зварювання і циклування.
- Тестер ємності у сталевій шафі з датчиком диму; кінцеве циклування за захисним екраном; без
  заряду без нагляду поза шафою. Вогнегасник AVD і пісок біля робочого місця. Пошкоджені або
  відбраковані елементи у сталеву карантинну бочку з вермикулітом.
- Відстані теплового розгону (ops 5a): займання 0.36 м, евакуація 0.58 м, тривале перебування
  1.00 м. Повний комплект 21P виділяє 23.22 МДж за 350 с; основний модуль 19.91 МДж за 300 с;
  передній модуль 3.32 МДж за 50 с.
- Гази переднього модуля: 346 л (17 об'ємів носового відсіку). Не вирізати вентиляційний отвір у
  закривній панелі: запропонований запобіжний клапан ще не має місця (розділ 6.3, пункт 10).
- Зберігання: групи <= 8 комплектів, на відстані 0.91 м, при рівні заряду 30 %; карантинне коло
  5 м на 60 хв. Посадка з перевантаженням понад 6 g, будь-яка несправність або здуття модуля
  відправляє літак у карантин.
- Піднімання: основний модуль 15.39 кг, двоє осіб; передній модуль одна особа.
- Не заряджати нижче +5 °C (sys R-sys-LE-5); під час полімеризації компаунду елементи не
  перевищують 60 °C.

### 3.3 Пневматична катапульта, повітряний гвинт, різаки

- Номінал циліндра 10 бар (надл.) (ISO 15552), розрахункова лінія 8.0 бар (надл.). Ресивер 212 л
  при 10 бар PS = 2 123 бар·л, енергія за Броуде 531 кДж при PS, 372 кДж при заряді для кутової
  точки (7.017 бар (надл.)).
- Пікове перевантаження каретки в кутовій точці 5.988 g при допустимих 6.0 g: попутний вітер
  0.02 м/с вичерпує запас, тому направляйте напрямну проти вітру.
- Запуск гвинта: відірвана лопать (85 г) вилітає зі швидкістю 65 м/с; заборонена зона 19 м у
  межах +/-15 град від площини диска; пульт запуску 5 м збоку і >= 1.34 м попереду диска.
- Піротехнічні різаки рифлення: 6 на одну посадку. Правила зберігання і поводження з
  піротехнікою: у пакеті не вказано: визначає виробник.
- Тракт передавання корисного навантаження заблокований на землі датчиком ваги на башмаку і
  ключем екіпажу; не заходити в зону, вказану інтегратором, доки ключ не вийнято (ops 5b). Ця
  інструкція відстаней не наводить.

### 3.4 Примітка щодо приміщення викладки

Parent R-MFG-2 задає викладку при 20 до 25 °C; розділ 7 handover LE вказує 18 до 30 °C. Спільні
деталі виготовляються точно як 26E, тому тримайте 20 до 25 °C, доки конструктор не узгодить.

## 4. Кроки виготовлення в порядку складання

Технологічний план LE (mfg розділ 6): M1 до M8 формування паралельно, потім складання A1 до A7,
інтеграція I1 (3.09 дн), остаточне складання I2, приймальні випробування T1 (2.84 дн).
Критичний шлях: M5, A1, A4, A6, A7, I1, I2, T1. Лінія батарей P1 (10.11 дн) і корпус переднього
модуля йдуть паралельно з резервом часу.

### Цикли полімеризації для всіх кроків (parent mfg 2)

| Цикл | Застосування | Режим |
|---|---|---|
| A | усі ламінати | викладка 20 до 25 °C, вологість <= 60 %; мішок >= 80 кПа; 24 год під вакуумом при кімнатній температурі; постполімеризація У ФОРМІ: 50 °C x 2 год, 65 °C x 2 год, 80 °C x 2 год, 95 °C x 2 год, 100 °C x 8 год; нагрів 10 K/год; охолодження 20 K/год до 40 °C; 26.8 год у печі |
| B | клеєні складання | 24 год при кімнатній температурі в стапелі, потім 50 °C x 2 год, 65 °C x 2 год, 80 °C x 2 год, 95 °C x 8 год (24.0 год); на 5 K нижче Tg пасти 100 °C (R-MFG-12) |
| C | компаунд батареї і вклеювання нагрівача | лише кімнатна температура; елементи не вище 60 °C |
| D | хвостові балки | куплені труби з препрегу, полімеризація постачальника, за R-LAM-10 |

Моменти затягування кріплень: у пакеті ніде не вказано: визначає виробник для кожного
болтового з'єднання (M3, M4, M5, M8). Батьківський виріб позначає болти мідних перемичок як
"з контрольною міткою затягування"; кріплення верхнього рівня "A4-80, з міткою затягування".
Попередній натяг болтів не враховано в жодній моделі жорсткості (`stab` його не зараховує).

### Крок 4.1 Перед першою викладкою виміряти (handover 7)

1. Рівномірність прогріву печі в межах +/-3 K на останній витримці; внутрішня довжина 3.64 м
   або більше.
2. Життєздатність смоли проти найгіршої форми: 59 хв мокрої викладки при 120 хв.
3. Зразок затверділого шару: товщина в межах +/-10 % від 0.247 мм.
4. Поверхня кожної форми проти калібру OML у межах 0.3 мм. Форма панелі і край гондоли разом
   визначають сходинку (допустимо 0.826 мм).
5. Падіння вакууму в мішку менше 5 кПа за 5 хвилин.
6. Триточкові ваги з відомою масою.
7. Один друкований тримач і один дріт штифта пілона проти креслення. Діаметр штифта (0.42 мм)
   задає зусилля зрізу.

Приймання: група вхідного контролю 1 (розділ 5). Зразки за `lam` (з кроку 4.2).

### Крок 4.2 Стінки і полиці лонжеронів крила (26E-113, полиці в 26E-111)

- Деталі: 26E-113 стінки лонжеронів передні + задні, L + R (4.39 м^2 шарів, 1.544 кг, 4.2 год,
  33 хв мокрої викладки); полиці UD викладаються мокрим способом в оболонки (26E-111).
- Оснащення: оправки стінок (2), алюмінієвий C-профіль, звужені. Цикл A.
- Стінки: саржа +/-45, 0.247 мм/шар, мінімум 3 шари. Передня стінка: 5 шарів при y 0.00 м, 4 при
  0.83 м, 3 від 1.67 м до кінця. Задня стінка: 3 шари по всій довжині.
- Полиці: ширина 30 мм, UD200 при 0.247 мм/шар; схема обриву шарів (шарів на полицю від y, м): 15
  при 0.00, 14 при 0.08, 13 при 0.18, 12 при 0.30, 11 при 0.40, 10 при 0.53, 9 при 0.65, 8 при
  0.80, 7 при 0.95, 6 при 1.10, 5 при 1.28, 4 при 1.48. Корінь: 15 шарів = 111.1 мм^2.
- Контроль: діапазон товщини затверділого шару (R-LAM-1); частка волокна і пористість на
  зразках.
- Актуальні значення: найменший коефіцієнт запасу заморожених ламінатів при навантаженнях LE
  1.001 ("wing web front, strength+buckling", 26E 1.003); нічого не перевикладається
  (R-LAM-LE-1).

### Крок 4.3 Нервюри (26E-114)

- Деталі: 26E-114 нервюри (18), по 9 на консоль з кореневою і кінцевою, вирізані з плоскої
  тришарової панелі (1.84 м^2 шарів, 0.92 м^2 заповнювача, 0.973 кг, 3.2 год).
- Оснащення: скляний стіл; різання на ЧПК або за шаблоном. Цикл A.
- Крок нервюр: обшивка тришарова, нервюри не визначаються стійкістю; у всіх зонах обмеження
  600 мм.
- Шари і товщина заповнювача нервюр: за кресленням 26E-114; на сторінках не наведено: виробник
  бере із замороженого креслення.

### Крок 4.4 Накладки кореневих вузлів (26E-116)

- Деталі: 26E-116 накладки кореневих вузлів, з боку крила + з боку гондоли (8): 4 на коренях
  крила, 4 у центроплані. 3.05 м^2 шарів, 1.072 кг, 2.9 год.
- Викладка: 24 шари саржі [0/45]s = 5.93 мм; накладка 80 x 199 мм зі скосом 20:1, по 134 г.
  Скляний стіл, цикл A. Свердлування в кондукторі кореня (крок 4.7).
- Контроль: ATP-50 товщина після полімеризації 5.314 до 6.519 мм, кожна накладка, мікрометр у 4
  точках (R-MFG-14).

### Крок 4.5 Посилені накладки під пілони, спільна викладка 8 шарів (26E-117 зі зміною LE)

- Деталі: 26E-117 вузли кріплення щоглових гімбалів (2), накладка + пара нервюр, скляний стіл
  (батьківський 0.258 кг на дві). Зміна LE: по 4 додаткові шари на кожну накладку, разом 8.
- ТОЧКА ЗУПИНКИ: письмова згода цеху на спільну викладку (R-STAB-LE-7) ДО викладки першого
  крила. Якщо цех не може викладати спільно, оформити відступ до викладки першого крила.
  Вторинно вклеєна накладка на кресленні не допускається.
- Таблиця шарів (stab, позначення квазіізотропної одиниці lam26e [0, 45, 45, 0]: "0" = саржа
  0/90, "45" = саржа +/-45):

| Позиція | Шарів | Розкрій | К-сть на літак | Порядок, зверху вниз |
|---|---:|---|---:|---|
| Накладка крила (додаткові шари викладаються спільно) | 8 разом (4 + 4 додані) | квадрат саржі 129.5 мм | 2 накладки (8 доданих заготовок) | блоки: 0, 0 / 45, 45, 45, 45 / 0, 0 |

- Викладати блоками (кожен кут одиниці повторено n/4 разів поспіль), а не повторенням
  4-шарових одиниць. Повторені одиниці дають 0.872 / 0.849 від D11 при 2 / 3 одиницях.
- Один ламінат, одна полімеризація (цикл A). Товщина накладки 1.98 мм при 0.247 мм/шар.
- Болтовий інтерфейс: 4 x M5 по квадрату 60 мм (пластина кріпиться до накладки).
- Станція накладки: y 1.501 м (parent lam), близько 45 % піврозмаху.
- Актуальні значення: прийнята нижня межа частоти основи 19.607 Гц (номінал 20.6, верхня 24.4);
  вторинне склеювання без передачі зсуву 12.78 Гц, нижче межі прийняття 16.68 Гц і лінії
  розділення 15.16 Гц. Додана маса: накладки +47.2 г на пару.
- Приймання: R-STAB-LE-2 жорсткість на перекидання >= 481 Н м/рад на накладці; зразки 12-шарової
  пластини / 8-шарової накладки в межах 10 % від модуля згину моделі.

### Крок 4.6 Оболонки крила (26E-111) з вкладеними полицями

- Деталі: 26E-111 оболонки крила, верхні + нижні, L + R (20.77 м^2 шарів, 9.12 м^2 заповнювача,
  9.205 кг, 15.1 год, 59 хв мокрої викладки: розрахунковий випадок життєздатності).
- Оснащення: форми оболонок крила (4). Цикл A. Зайнятість форм 53.1 год на літак.
- Конструкція обшивки за зонами (шарів на лицьовий шар / заповнювач PMI, один піврозмах):

| Зона | Розмах y, м | Носок 0 до 15 % хорди | Кесон 15 до 55 % хорди | Хвостова частина 55 до 100 % хорди |
|---|---|---|---|---|
| коренева | 0.00 до 0.75 | 1+1 / 1 мм | 1+1 / 2 мм | 1+1 / 2 мм |
| внутрішня | 0.75 до 1.78 | 1+1 / 1 мм | 1+1 / 2 мм | 1+1 / 2 мм |
| середня | 1.78 до 2.07 | 1+1 / 1 мм | 1+1 / 2 мм | 1+1 / 2 мм |
| елеронна | 2.07 до 3.34 | 1+1 / 1 мм | 1+1 / 1 мм | нерухома 55 до 75 %: 1+1 / 1 мм; елерон 75 до 100 %: 1+1 / 2 мм |

- Контроль: поверхня форми проти калібру OML у межах 0.3 мм (крок 4.1); пара консолей першого
  виробу 15.25 кг у межах +/-5 % (R-LAM-14).

### Крок 4.7 Закриття крила, кореневі вузли, елерони (A1, A4, A6)

- A1 (3.53 дн, критичний): стінки, нервюри, накладки та оболонки вклеюються в складальному
  стапелі крила (дзеркальні ложементи, кореневий і кінцевий калібри). Цикл B. Довжини нахлесту:
  полка передньої стінки до обшивки кесона 15.0 мм; шов верхньої і нижньої оболонок 20.0 мм;
  полиця лонжерона в накладку кореневого вузла 198.5 мм.
- A4 (0.19 дн, критичний): кореневі вузли свердлять і розвертають у кондукторі кореневих вузлів,
  половини крила і гондоли разом. 4 отвори M8, H 8.05 мм, позиційний допуск за MMC діаметр
  0.050 мм до A-B-C. Хорда кореневої нервюри: допуск кута до бази A +/-0.10 град (1.50 мм на
  кореневій хорді).
- Елерони (2) і балансувальні вантажі елеронів: по 254 г на важелі 100 мм. ATP-20: 241.7 до
  267.1 г.
- Актуальні значення: рядок крила 15.249 кг; обшивки 8.318 кг; полиці 0.887 кг; стінки 1.544
  кг; нервюри 0.973 кг.
- Приймання: ATP-5 випробувальне навантаження крила +4.54 g, кореневий момент 1457 до 1516 Н м
  (витримка 3 с); ATP-6 прогин кінця 79.19 до 132.9 мм; ATP-7 залишковий прогин не більше 2.659
  мм; ATP-8 прогин кінця при -2.28 g від -66.85 до -39.82 мм; ATP-9 GVT перша згинальна форма
  6.265 до 7.657 Гц. Якщо ATP-6 або ATP-9 поза межами, зупиніться до викладки наступного крила і
  зверніться до конструктора.

### Крок 4.8 Хвостова група і хвостові балки (26E-300, A5)

- Деталі: 26E-311 оболонки горизонтального оперення + руля висоти (форми ГО, 2.41 м^2 шарів,
  1.704 кг); 26E-312 кілі + рулі напрямку (2) (форми кілів, двічі, 2.34 м^2 шарів, 1.651 кг);
  26E-313 гнізда балок + хвостові стійки (2 + 2) (оправка гнізд, квазіізотропні втулки, 0.256
  кг); хвостові балки (2) купуються.
- Горизонтальне оперення: полиці 3 шари UD x 20 мм; обшивка 1+1 шар / PMI 1 мм; нервюри через
  409 мм.
- Кілі (кожен): полиці 2 шари UD x 20 мм; обшивка 1+1 шар / PMI 1 мм; нервюри через 340 мм.
- Балки: зовнішній діаметр 50 мм, намотування [45w]1 [0]10 [45w]1, стінка 1.44 мм, 0.648 кг на
  балку без арматури; приймання GJ >= 788 Н м^2 (B-basis), EI >= 6 260 Н м^2 за вимірюванням
  (R-LAM-10).
- Вклеювання балки в гніздо: нахлест 58 мм, квазіізотропна втулка. Вісь отвору гнізда на
  довжині 58 мм: поле допуску кута 0.058 мм, вклеювання в стапелі.
- Балансувальні вантажі: руль висоти 267 г, рулі напрямку 2 x 152 г.
- A5 (2.62 дн): хвостова група вклеюється в стапелі кута установки оперення і вирівнювання
  балок, цикл B. Профіль хорди хвостових стійок / ГО 0.37 мм на хорді 363 мм.
- Приймання: ATP-13 кут установки оперення від -5.6 до -5.4 град на кожній балці; ATP-10 GVT
  вертикальні коливання оперення на балках 4.847 до 5.924 Гц; хвостова група першого виробу
  5.53 кг +/-5 % (R-LAM-14).
- Примітка щодо форм: батьківський виріб називає вузьким місцем форми кілів (104.2 год на
  літак); handover LE називає половини гондоли (104 год на зйом). Див. розділ 6.3.

### Крок 4.9 Оболонка гондоли, шпангоути, кільові балки і перегородки (26E-200-1, A2)

- Деталі та процес (батьківське оснащення, цикл A для ламінатів, цикл B для клейового шва):

| Креслення | Деталь | Конструкція | Оснащення |
|---|---|---|---|
| 26E-211-1 | половини оболонки гондоли, L + R; отвір турелі закрито, вирізано полку панелі | саржа 2+2 / PMI 4 мм | форми половин гондоли (2, змінені) |
| 26E-212 | кільцеві шпангоути гондоли (5) | C-профіль; 4 x 2 шари + задній утримувальний шпангоут батареї 5 шарів | оправка шпангоутів |
| 26E-213-1 | перегородка гімбала/батареї (кільова), переміщена на 20 мм назад | 2+2 шари QI / PMI 8 мм + накладка 26ELE-233 (0 лицьових шарів + 12 мм доданого PMI, по всьому диску: разом 20 мм заповнювача) | скляний стіл |
| 26E-215 | центроплан (полиці, стінка, 2 шпангоути) | збирається в стапелі гондоли | стапель центроплану |
| 26E-216 | вузол башмака + накладки вирізів | квазіізотропні накладки, вклеєні; накладка башмака 8 шарів QI = 1.98 мм | скляний стіл |
| 26E-217 / 26E-220 | кільові балки батареї (2) + підлога | балки висотою 40 мм, довжиною 485 мм; полиці UD 2 шари x 20 мм, стінка 3 шари +/-45; підлога 2+2 QI на PMI 5 мм | оправка кільових балок + скляний стіл |
| 26E-414 | моторна перегородка | 2+2 шари QI / PMI 5 мм | скляний стіл |

- A2 (2.47 дн): половини, шпангоути, перегородки, кільові балки, центроплан вклеюються в
  складальному стапелі гондоли / центроплану (змінений). Нахлести: кіль до оболонки 20.0 мм;
  задній утримувальний шпангоут до оболонки 15.0 мм; перегородка до оболонки >= 15.0 мм
  (R-LAM-LE-5, 4.83 кН/м з підвішеним лотком, потрібно 9.42 мм).
- Станція кільової перегородки: УЗГОДИТИ З КОНСТРУКТОРОМ ДО СВЕРДЛІННЯ. У пакеті чотири значення:
  `sd` 0.371 м; handover 0.391 м (0.371 + зсув 20 мм); `loft` для 4 ланцюгів 0.416 м; `lam`
  підвішує лоток до переднього утримувального диска батареї при x 0.4825 м. Handover вказує, що
  стапель несе значення `sd`.
- Контроль: гондола першого виробу 5.05 кг +/-5 % (R-LAM-14); калібр OML 0.3 мм; розмірний
  ланцюг внутрішньої ширини гондоли (батьківський) замикається в найгіршому випадку.

### Крок 4.10 Панель закриття колодязя турелі (26ELE-211, 26ELE-212; M6, A3)

- Конструкція: тришаровий диск 1+1 шари QI на PMI 3 мм; вклеєне кільце 2 шари x 40 мм; отвір 262
  мм (loft: радіус 130.3 мм, 533.7 см^2); клейова полка 15 мм при потрібних 6.88 мм на 8.15 МПа;
  8 невипадних замків M4 на чверть оберту (клас PEM CLS-M4).
- Маса: диск 0.0571 кг, кільце 0.0231 кг, клей 0.0048 кг, кріплення 0.0240 кг, фарба 0.0043 кг =
  0.1134 кг (BOM: 26ELE-211 0.089 кг + 26ELE-212 0.024 кг).
- M6 (2.19 дн): викладка у формі панелі, полімеризація при кімнатній температурі,
  постполімеризація (цикл A).
- A3 (1.08 дн): панель вклеюється в колодязь у стапелі вклеювання, урівень з OML; полімеризація
  при кімнатній температурі.
- Допуск: сходинка OML на краю по всьому периметру, допустимо 0.826 мм; ланцюг у найгіршому
  випадку 0.80 мм, запас 0.026 мм, RSS 0.41 мм.
- Приймання: PAY-22 сходинка не більше 0.8264 мм (на стапелі вклеювання); PAY-21 відрив клею і
  кріплень 282.7 до 288.4 Н; панель витримує +/-318 Па і удар 283 Н на площадці 66 мм
  (R-LAM-LE-3, випробування елемента).
- Вентиляція: сторінка `ops` вимагає 8.77 см^2 (R-ops-LE-10); `lam` пропонує засувний запобіжний
  клапан 12 см^2 (R-LAM-LE-9), герметичний у польоті, місце якого ще відкрите (аудит X-25b). Сама
  панель лишається герметичною і заподлицо, без змін. Не вирізати отвір і не ставити клапан, доки
  керівник з міцності не накреслить місце.
- Носовий енергопоглинальний блок 26E-613 (80 г) зберігається (R-rec-LE-12).

### Крок 4.11 Конструкція переднього лотка (26ELE-231 до 236; M7)

- 26ELE-231 кронштейни-підвіски (2): 16 шарів QI, 30 x 110 мм, пластина + стійка (3.95 мм).
- 26ELE-232 накладки на перегородку (2): 4 шари QI = 0.99 мм, 70 x 150 мм, скоси 20:1, плюс клей.
- 26ELE-233 накладка кільової перегородки: 0 лицьових шарів + 12 мм доданого PMI, по всьому диску
  (крок 4.9).
- 26ELE-234 підлога лотка: саржа 2+2 на PMI 5 мм.
- 26ELE-235 болти: 4 x M5 A4-70 за схемою 100 x 80 мм.
- 26ELE-236 ремені + пряжки (2).
- M7 (2.90 дн): кронштейни, накладки, підлога лотка, пластини пілонів і накладки DOM викладаються
  на столі, цикл A. Кронштейни і накладки вклеюються і свердляться в стапелі лотка, цикл B.
- Приймання: LE-1 кронштейни, випробувальне навантаження при передньому аварійному випадку 565.4
  до 576.8 Н; LE-2 болти, стартовий цикл 245.9 до 250.8 Н назад, 100 циклів, потім огляд; обидва
  на жертовному лотку. PAY-24 станція x лотка відносно кільової перегородки не більше 103.8 мм.
  Випробування елемента: без текучості нижче 1.5 x 590 Н розтягу і 94 Н зсуву на болт після
  прогріву (R-LAM-LE-4).

### Крок 4.12 Зрізні адаптери пілонів (26ELE-761) і накладки DOM (26ELE-771)

- 26ELE-761, два на літак (по одному на пілон): адаптер хвостовик-гніздо між накладкою крила і
  пілоном. Квадратний хвостовик 6061 16 мм (стінка 1 мм x 25 мм); поперечний зрізний штифт 6061-T6
  0.42 мм на подвійний зріз, зрізання лише вгору. Висота пакета 26 мм, віднімається від стійки
  пілона.
- Таблиця шарів пластини адаптера (stab, прийнято 12 шарів; базове значення lam 4):

| Позиція | Шарів | Розкрій | К-сть на літак | Порядок, зверху вниз |
|---|---:|---|---:|---|
| Пластина адаптера | 12 | квадрат саржі 90 мм | 2 пластини (24 заготовки) | блоки: 0, 0, 0 / 45, 45, 45, 45, 45, 45 / 0, 0, 0 |

- Товщина пластини 2.96 мм; кріпиться до накладки 4 x M5 по квадрату 60 мм. Маса: пластини +45.6
  г на пару понад базове значення lam; пара 761 0.132 кг.
- Штифт: номінальне зусилля зрізу 57.4 Н, діапазон 3-сигма 48.3 до 66.4 Н у межах 40.1 до 80.2 Н.
  Зусилля пропорційне квадрату діаметра штифта, близько 0.27 Н на мікрометр.
- 26ELE-771 накладки DOM (4): 4 шари QI = 0.99 мм, діаметр 64 мм, скоси 20:1, по одній під кожним
  з 4 болтів M4 на верху гондоли при x 2.692 м; 22.8 г на чотири. Базуються шаблоном вклеювання
  накладок DOM, цикл B.
- Допуск: площинність накладки DOM 0.50 мм під обтиснення ущільнювача (ASSUMED); ланцюг у
  найгіршому випадку 0.499 мм; ланцюг накладки DOM замикається із запасом 1.2 мікрометра: суворо
  тримайте шаблон і площинність поверхні накладки.
- Приймання: PAY-16 зусилля зрізу 40.1 до 80.2 Н кожен (стенд калібрування, див. 6.3 пункт 6);
  PAY-17 без зрізання при 20.17 Н і більше; PAY-25 площинність накладки DOM не більше 0.5 мм;
  PAY-26 продавлювання DOM 18.25 до 18.62 Н на болт, витримка 3 с.

### Крок 4.13 Зализ, люки, фарбування (A6, A7)

- A6 (0.87 дн, критичний): зализ крило-гондола r 30 мм з обох боків (26E-218, 1.91 м); елерони;
  люки (2).
- A7 (1.36 дн, критичний): фарбування і сушіння. Зовнішня площа батьківського виробу 14.24 м^2.
  Поглинання покриття <= 0.40 (світло-сірий). Темне покриття потребує смоли із сухою Tg >= 149 °C
  (R-LAM-6). Система фарбування і режим сушіння: у пакеті не вказано: визначає виробник.

### Крок 4.14 Основний модуль батареї 12S18P (26E-500-1, основний модуль як у 26E)

- Деталі: 26E-501 до 26E-515 (15.396 кг у зборі). 216 елементів у 12 групах по 18.
- Лінія батарей (parent mfg 5), по порядку: вхідний контроль OCV, AC IR, огляд, облік партії;
  сортування за ємністю (+/-2 %, AC IR +10 %, OCV +/-10 мВ); 7 днів витримки, повторне OCV,
  брак при падінні OCV > 10 мВ; формування 12 груп по 18, суми груп у межах +/-0.5 %; елементи в
  друковані тримачі, перевірка полярності; точкове зварювання нікелю (1728 точок); мідні перемички
  + виводи з міткою затягування; BMS, відводи балансування, 8 NTC; плівковий нагрівач + NTC
  вклеєно на блок (високовольтна перевірка плівки до вклеювання); вкладка, ізоляція (5 мм),
  корпус, компаунд (цикл C); кінцевий контроль IR, балансування, спрацювання захистів, ємність на
  циклері за захисним екраном.
- Розмірний ланцюг поперек гондоли біля батареї: модуль 196.80 мм у внутрішній ширині 206.80 мм;
  зазор у найгіршому випадку 6.80 мм.
- Приймання: ATP-21 сортування від -2 до +2 %; ATP-24 ізоляція >= 1 МОм при 500 В DC; ATP-25
  розкид груп не більше 20 мВ; ATP-26 спрацювання BMS за струмом 78.48 до 110 А; ATP-27 маса модуля
  14.63 до 16.17 кг; ATP-28 опір плівкового нагрівача 4.398 до 5.376 Ом; ATP-29 уставка
  нагрівача 3 до 7 °C.

### Крок 4.15 Передній модуль батареї 12S3P (26ELE-550 до 560; M8 і лінія батарей)

- 36 елементів (26ELE-551, 3 ланцюги x 12S), 4 друковані пластини тримачів, нікелеві шини + мідні
  перемички, плата контролю BMS (підлегла) + джгут балансування, корпус з 2 шарів вуглепластику
  на пуансонній формі (M8, цикл A), пінопласт, плівковий нагрівач, компаунд (цикл C), запобіжник
  ланцюга + тримач (MIDI 0498, 58 В DC), роз'єм половини модуля. Маса модуля 2.703 кг (сума рядків
  BOM).
- Виготовляється на тій самій лінії, що й основний модуль, у пристосуванні переднього модуля
  (стос тримачів 3 x 12). Ті самі заходи ESD і проти теплового розгону.
- Посадка: ширина модуля 168.8 мм у 232.185 мм (запас у найгіршому випадку 60.185 мм); довжина
  305 мм у 312 мм (запас у найгіршому випадку 4.7 мм). Перевірте перший корпус у колодязі до
  формування другого.
- Кріплення: на підлозі лотка (26ELE-234) ременями (26ELE-236), лоток підвішено до кільової
  перегородки кронштейнами (крок 4.11). Станція модуля x 0.325 м (mass).
- Електричне з'єднання з основним модулем (до з'єднання): FM-3 різниця напруг не більше 1.143 В;
  FM-4 різниця рівня заряду не більше 9.529 %; FM-5 опір з'єднання не більше 0.016 Ом.
- Приймання: FM-1 маса 2.568 до 2.838 кг; FM-2 корисна енергія >= 690.9 Вт·год при +25 °C, 0.2 C;
  FM-6 опір плівкового нагрівача 19.61 до 23.97 Ом; FM-7 заміна без інструменту не більше 500 с.
  Потім на з'єднаній батареї 12S21P: ATP-22 >= 4798 Вт·год при +25 °C; ATP-23 >= 3455 Вт·год
  після витримки при -20 °C.
- Шлях доступу до переднього модуля для FM-7 (через панель чи інакше): у пакеті не вказано:
  виробник узгоджує з конструктором.

### Крок 4.16 Двигун, штовхальний гвинт, ESC (26E-400, спільні)

- Деталі: 26E-410 двигун 1.572 кг; 26E-411 складаний гвинт 32 дюйми, 3 лопаті, 0.171 кг; 26E-412
  монтажна плита + дистанційні стійки + болти; 26E-414 моторна перегородка; 26E-415 ESC 0.200 кг;
  26E-416 радіатор ESC (13 ребер x 30 мм, від 26E) + повітряний канал.
- Моторна перегородка свердлиться в кондукторі. Посадкова поверхня двигуна PCD 60 мм
  перпендикулярна осі тяги в полі 0.26 мм (0.25 град); 4 x M5 на PCD, H 5.05 мм, позиційний допуск
  за MMC діаметр 0.025 мм (стійки).
- Приймання: ATP-43 двигун загальмовано і гвинт складено, < 100 об/хв протягом 2.0 с після
  команди на порятунок; ATP-44 залишковий дисбаланс не більше 3.471 г мм; ATP-46 статична тяга
  >= 139.4 Н, приведена до рівня моря.
- Примітка: цільову частоту перекидання кріплення не досягнуто на обох літаках (MS -0.22);
  випробування простукуванням R-INSTALL-2 від 26E залишається.

### Крок 4.17 Башмак катапульти (26E-950, спільний)

- Фрезерований 7075, 0.250 кг. 4 x M8, H 8.05 мм, позиційний допуск за MMC діаметр 0.050 мм до
  A-B-C, у накладку кільової балки (8 шарів QI). Вісь напрямної паралельна B у межах +/-0.2 град;
  станція x до C у межах +/-2 мм. Свердлиться в кондукторі башмака.
- Приймання: ATP-11 відрив башмака, випробування на граничне навантаження 3681 до 3755 Н,
  витримка 3 с, на стенді; ATP-12 залишкова деформація не більше 0.1 мм.

### Крок 4.18 Система порятунку (група 26E-600)

- Купол 26E-600-1 (MIL-C-7020 Type I, 2.805 кг); 24 стропи (MIL-C-5040 Type II); вільний кінець
  1.0 м і гілки вуздечки 1.09 + 1.57 м (MIL-W-4088 Type IV); вертлюг; вузли вуздечки (2); рифлення
  48 кілець, 3 шнури, 6 різаків; витяжний парашут D_o 1.87 м + пружина; камера купола; кришка
  відсіку, замок, розчеплення; відчеплення купола при приземленні + контактний датчик; секвенсор і
  коло підриву різаків.
- Повітряна подушка 26E-612-1: 0.45 x 0.60 x 0.43 м, вентилятор, стулки, ремені (0.773 кг); хід
  336 мм.
- Купол укладається під тиском до 500 кг/м^3 (R-rec-LE-8).
- Зрізний запобіжник пілона при посадці: розрахункова частота зрізання 0.273 на посадку; запас 28
  штифтів на 100 посадок (R-rec-LE-5).
- Приймання: ATP-38 маса системи порятунку 5.759 до 6.365 кг; ATP-39 об'єм укладеного купола не
  більше 5.827 л; ATP-40a/b/c затримки різаків 2.95 до 3.05 с, 2.45 до 2.55 с, 6.45 до 6.55 с;
  ATP-41 швидкість викиду пружиною витяжного парашута >= 8 м/с; ATP-42 попереднє наповнення
  подушки не більше 10 с.

### Крок 4.19 Джгут проводів і носова шина (26E-802-1, 26ELE-811 до 817)

- Джгут 26E-802-1 (1.647 кг): траси 26E, що залишаються; LE втрачає 17.8 м і отримує 35.0 м трас.
  Виготовлений джгут sys у межах 5 % від 3.641 кг (R-sys-LE-3).
- Нові кабельні комплекти: 811 носова шина (0.128 кг), 812 комплекти пілонів L + R (1.491 кг), 813
  дорсальний (0.250 кг), 814 лінії даних і заборони (0.103 кг), 815 коаксіал C2 (0.022 кг), 816
  шість роз'ємів (круглі розміру 9 x 4, клас XT60 x 1, з ключем), 817 сім прохідних роз'ємів SMA
  (пілони 2 x 3, DOM 1).
- Провід: M22759/32; коаксіал класу LMR-200, радіус згину >= 25 мм (R-pay-LE-9).
- Перерізи за розрахунком `install` (для 4 ланцюгів): живлення 12S до лотка AWG 22 (0.33 м);
  живлення пілонів 28 В AWG 14 (по 3.69 м); живлення DOM AWG 20 (3.21 м); з'єднання переднього
  модуля AWG 18 (0.28 м).
- Запобіжники: у пакеті два значення для живлення лотка: `sys` 10 А лоток, 5 А пілон, 2 А
  дорсальний; `pay` 7 А живлення, 5 А пілони. Виробник узгоджує з конструктором.
- Наземний кабель живлення 26E-804-1 на 476 Вт.
- Траси вузла mesh M1 до M4 (26ELE-789) прокладаються і перевіряються в кроці 4.22a.
- Приймання: ATP-24 ізоляція; PAY-6 напруга шини 36 до 50.4 В на вході перетворювача; PAY-7
  пульсації не більше 0.432 В; PAY-8 пусковий струм не більше 9.333 А.

### Крок 4.19a Комплект ідентифікації (26ELE-781 до 785; `idn`, 1.25 год)

Маяк парку: три радіомодулі в трьох рознесених місцях. Положення відлічуються назад від носа (x),
праворуч (y), вгору (z), за `out/pages_fischer26ele_idn.md`. D7: у пакеті немає діаграми антени чи
дальності.

- Місця: верх фюзеляжа перед коренем крила (антена 433 МГц, x 1.15 м, на 0.15 м попереду передньої кромки кореня крила), верх правої балки (антена 868/915 МГц, x 3.28 м,
  y +0.82 м), верх лівої балки (антена 2.4 ГГц і хост ESP32-C3, x 3.28 м, y -0.82 м). Жодне місце
  не несе двох діапазонів. Кожне місце не ближче 1.0 м до інших і 0.69 м до пілона чи верхнього купола.
- Радіомодуль 433 МГц (26ELE-781) стоїть у ГОЛОВНОМУ відсіку на лотку авіоніки (x 0.89 м), а не в
  носовому: повітря носового відсіку в спеку вище за класовий ліміт модуля. Коаксіал R7 веде до
  антени на передньому верх фюзеляжаі. Антена НЕ на кінчику носа: кінчик носа ближче 0.69 м до антен
  C2 і GNSS платформи.
- Антени проходять крізь діелектричні втулки у вуглецевій обшивці. Антена чи її виводи не мають
  торкатися голого вуглецю. Втулку герметизувати.
- Джгут (26ELE-785, 95 г, 15.9 м траси): R1 і R2/R3 живлення 12 В (24 AWG, падіння напруги на
  піку імпульсу не більше 3%, розрахункове найгірше 1.52%); R4 до R6 розгалуження UART (26 AWG); R7
  коаксіал. Прокладати разом із проводкою балок, з розвантаженням на обох кінцях.
- Перетворювачі 12 В у 5 В (26ELE-784, три): по одному на місце, залиті компаундом, на кронштейнах.
- Перед закриттям балок: підтвердити, що антени не потрапляють на стропи парашута на розкладці
  розкриття. Пакет перевіряє це геометрією (R-IDN-8 ВИКОНАНО: кінець кожної антени не ближче 0.10 м
  до стропи й петлі при рисканні +/-25° і куті стропи 5 до 45°, обидва ASSUMED); випробування
  скиданням з установленими антенами все ще потрібне.
- Холодні нагрівачі (26ELE-786): два термостатні плівкові нагрівачі по 0.5 Вт, по одному на кожному
  блоці E22 (верх фюзеляжа перед коренем крила і права балка). Лише в холодному куті.
- Первинне завантаження ключів: послідовний крок для кожного літака окремо з незворотним
  випалюванням eFuse посередині (пакет SWEUKR IFF). Це крок виробничої лінії, а не збірки планера.
  Не починати, доки власник не підтвердить політику ключів. Літак має ключі перевірки, ніколи не
  головний ключ.
- Точки зупину: (1) стендове теплове витримування трьох блоків на межах (R-IDN-6 запас у спеку ВІДКРИТО;
  R-IDN-7 запас на морозі ВИКОНАНО з нагрівачами; ліміти E22 -40/+85 °C взяті від виробника); (2) наземні вібраційні випробування хвоста з
  встановленою масою на балках (оцінка -0.047 Гц на 5.39 Гц); (3) підпис власника щодо маяка в EMCON-0.
- Приймання: безперервність та ізоляція R1 до R7; 12 В на вході кожного перетворювача під
  імпульсним навантаженням; пульс маяка приймається наземною станцією на стенді (без тверджень про
  дальність чи діаграму).

### Крок 4.20 Механічний монтаж лотка SDR (26ELE-750; чорна скринька)

- Лише фізичний об'єкт: корпус 26ELE-754 (коробка 6061-T6 2 мм + кришка, ущільнювач EMI),
  фрезерований радіатор 26ELE-756 (9 ребер x 28 мм, 0.089 кг), друкований повітрозабірний канал
  26ELE-757 (0.027 кг), плівковий нагрівач + NTC 26ELE-911. Ядро від інтегратора 26ELE-751 (4 x M3
  на підлозі лотка), 752, 753, 758.
- Станція: x 0.195 м (loft) до 0.200 м (pay); PAY-2 центр мас 0.19 до 0.21 м від бази C.
- Тепло (install): 12.0 Вт у режимі тиші, 38.7 Вт у нормальному режимі; межа корпусу 85 °C.
- Холод: повітрозабірний канал перекривається заслінкою нижче -30 °C зовнішнього повітря
  (R-ENV-LE-4). Заслінки немає в BOM: у пакеті не вказано: виробник узгоджує з конструктором.
- Приймання: PAY-1 маса лотка в поставці 0.9084 до 1.004 кг, зважити до монтажу; PAY-20 не більше
  85 °C після витримки при +50 °C. У нерухомому повітрі не проходить (106.5 °C розрахунково); із
  наземним вентилятором 1.0 м/с на вході каналу розрахунок дає 80 °C (запас 5 K припущений).
  Проводьте витримку з вентилятором і записуйте його швидкість у протокол.

### Крок 4.21 Пілони щогл, основа кріплення гімбала і DOM (26E-700-1)

- Пакет основи на кожній консолі: спільно викладена 8-шарова накладка (крок 4.5), 12-шарова
  пластина адаптера (крок 4.12), 4 x M5 по 60 мм, адаптер хвостовик-гніздо, пілон, LRU щоглового
  гімбала від інтегратора 26E-703-1.
- Кут накладки: допуск кута осі повороту (нормалі накладки) до базової площини крила 1.94 град для
  цеху (RSS) з 2.0 град за pay; перевіряється калібром кута накладки пілона.
- DOM 26E-704-1 (0.332 кг) на 4 x M4 над накладками 26ELE-771 при x 2.692 м.
- Приймання: PAY-3 маса кожного пілона 0.6258 до 0.6916 кг; PAY-4 зміщення центру мас LRU від
  центру накладки не більше 0.2429 м; PAY-5 маса DOM 0.3375 до 0.373 кг; PAY-18 випробування
  реактивним моментом повороту 0.3405 до 0.3473 Н м; PAY-19 залишковий поворот не більше 0.1 град;
  PAY-23 кут накладки не більше 1.936 град; PAY-15 вимикач фіксації гімбала від -2 до +2 град.

### Крок 4.22 Авіоніка, сервоприводи, комплект середовища, регулювання (I1, I2)

- I1 (3.09 дн): інтеграція джгута, авіоніки (26E-801), вузла mesh (крок 4.22a), лотка SDR,
  пілонів, DOM, силової установки.
- Сервоприводи 26E-803 (5) + тяги. Обігрівна трубка Піто 26E-902, контролер нагрівачів 26E-905.
- I2 (0.50 дн): встановлення модулів батареї, остаточне складання, регулювання і відхилення рулів.
- Приймання: ATP-14 кут установки крила 5.9 до 6.1 град; ATP-15 різниця L-R не більше 0.05 град;
  ATP-16 елерон 19 до 21 град; ATP-17 руль висоти 24 до 26 град; ATP-18 руль напрямку 24 до 26 град;
  ATP-19 люфт не більше 0.25 град; ATP-30 обігрів трубки Піто >= 14 Вт; ATP-31 негерметичність
  системи ППД не більше 5.302 Па при 530 Па; ATP-32 похибка приладової швидкості від -0.5 до +0.5
  м/с.

### Крок 4.22a Вузол mesh-зв'язку (26ELE-787 до 789; `msh`, 1.5 год)

Кожен літак родини Fischer 26 обмінюється даними через MANET Silvus StreamCaster (власник,
2026-10-07). Пакет враховує комплект вузла як масу, станцію, потужність і тепловий потік. D7:
дальність, енергетичний бюджет лінії, коефіцієнт підсилення і діаграма антени не
розраховуються; нижче наведено масу, геометрію, потужність, температуру і частоти повідомлень.

- Деталі: 26ELE-787 вузол з кріпленням (0.298 кг: вузол 258 г, стандартний однодіапазонний
  SC4400E, плюс кріплення 40 г); 26ELE-788 дві антени з кронштейнами,
  втулками і компаундом (0.040 кг); 26ELE-789 джгут M1 до M4 (0.114 кг). Комплект 452.2 г при
  x 1.12 м. Власник визначив варіант 2026-10-07 (R-MSH-11 ВИКОНАНО): стандартний однодіапазонний,
  258 г, від -40 до +85 °C, 9 до 20 В. Значення 1134 г і +65 °C зі специфікації 2021 року
  замінено новішим і воно не є поточним стандартним варіантом. Замовлення на купівлю називає SKU,
  і Silvus підтверджує його (специфікацію 2026 року прочитано через засіб стислого переказу
  сторінок); дводіапазонний варіант мав би 288 г (+30 г) і не врахований. Зважте отриману
  деталь і повідомте конструктора.
- Кріплення вузла: головний відсік, на лотку авіоніки при x 0.89 м, z -0.020 м. Холодна плита з
  термопрокладкою на чотирьох дистанційних стійках під вузлом; холодна плита є шляхом
  тепловідведення через кронштейн, який припускають усі наведені нижче температури корпуса. Не
  закривайте вузол. Залиште вільний прохід для наземного вентилятора через вузол і плиту при
  відкритому люку (див. витримку нижче).
- Антени: дві чвертьхвильові штирьові антени (0.250 м на несучій 300 МГц) на верхах балок при
  x 2.21 м, y +/-0.82 м, z +0.200 м, на відстані 1.63 м одна від одної. Кожна стоїть на
  кронштейні, вклеєному на верх балки, і проходить крізь діелектричну втулку у вуглецевій
  обшивці. Антена та її основа TNC ніколи не торкаються голого вуглецю. Залийте втулку й основу
  компаундом (4 г герметика входить до 26ELE-788). Окремого режиму полімеризації клейового шва
  кронштейна в пакеті немає: використовуйте цикл B і узгодьте з конструктором. Близько 20 г на
  антену з кронштейном і компаундом. Виконуйте разом з антенами ідентифікації (крок 4.19a), до
  закриття балок.
- Відстані (лише геометрія, R-MSH-3 до R-MSH-6): найменша відстань до пілона 0.65 м (0.65 довжини
  хвилі), до дорсального купола 0.95 м, до найближчого місця ідентифікації 1.07 м (потрібно
  1.0 м), до черевного елемента C2 і антени GNSS 1.97 м. Кінець кожної антени за 0.90 м від
  вільного кінця (riser) і вуздечки при розкритті проти потрібних 0.10 м. Перевірте на планері
  до свердління обшивки. Чи співіснують вузол, станція завад, лінія 915 МГц і радіомодулі
  ідентифікації, це питання стенда, на яке пакет не відповідає.
- Коаксіальні траси M1 і M2 (26ELE-789): від вузла до кожної антени, по 2.03 м і 42.5 г.
  Прокладайте разом з проводкою балок і трасами ідентифікації, з розвантаженням на обох кінцях.
  Втрати в кабелі: стендова величина, у пакеті відсутня.
- M3: живлення 12 В від розподілу живлення до вузла, 0.60 м, 2 x 18 AWG, 14.4 г; падіння 28 мВ
  (0.23 %) при стелі 26.7 Вт (2.23 А). Номінал запобіжника лінії живлення: у пакеті не
  вказано: виробник узгоджує з конструктором. M4: Ethernet від вузла до ядра SDR (маршрутизатор
  MAVLink), 1.06 м, екранована, дві пари, 14.8 г.
- Потужність на шині 12 В: мінімум 8 Вт (виробник); стеля 26.7 Вт при налаштуванні передавача
  2 Вт; прийнята середня 17.4 Вт, коли передавання дозволено (середнє положення ASSUMED); 8 Вт
  лише на прийом у EMCON-0. Кожен додатковий ват споживання коштує 14.1 с часу на патрулюванні;
  вузол коштує близько 245 с.
- Наземні правила для вузла (рішення власника, 2026-10-07). Обидва є рядками черги на старт і
  контрольного списку експлуатації і входять до картки ATP для вузла.
  - Наземний попередній прогрів (R-MSH-10, ВРАХОВАНО; без нагрівача, без додаткової маси). Не
    вмикайте вузол, доки повітря лотка авіоніки не досягне -35 °C або вище за наземним зондом
    (на 5 K вище межі -40 °C; запас ASSUMED). Зонд ставте в повітря лотка поруч із вузлом, не на
    корпус вузла. Нижче цього вузол лишається вимкненим, а лоток прогрівається першим. Стендова
    холодна витримка (стендове приймання, пункт 5) доводить правило; термостатний плівковий
    нагрівач лишається запасним варіантом, лише якщо витримка не пройде.
  - Лише з наземним вентилятором (R-MSH-9, ВІДКРИТО, стенд). На землі вузол вмикають лише з
    блокованим передавачем і працюючим наземним вентилятором на вході відсіку (той самий
    вентилятор, що й у PAY-20). Робота при середньому споживанні на землі не дозволена: за
    розрахунком корпус має 82 °C без передавання (+3 K до 85 °C) і 98 °C при середньому
    споживанні (-13 K). Немає вентилятора, немає живлення.
- Стендове приймання. Це не рядки з 91 рядка ATP; межі взято з `msh`. Виконуйте до карти
  першого польоту. Маршрутизатор на ядрі SDR як льотний код не існує: пакет містить лише
  еталонну реалізацію (`toolkit/mesh_router_ref.py`, 11 тестів проходять у `toolkit/test_mesh_router_ref.py`, а також
  імітація в петлі `toolkit/mesh_sim.py`, лише логіка маршрутизатора), яку не зібрано для
  літака, не запущено в SITL і не перевірено на стенді; українська сторона переносить і
  перевіряє її до того, як можна виконати пункт 1. Типовий mavlink-router не має перевірки
  підпису, вікна повторів, білого списку і обмеження частоти.
  1. Підписаний MAVLink наскрізь: наземна станція, вузол, маршрутизатор на ядрі SDR
     (ідентифікатор компонента 191), польотний контролер. Підпис обов'язковий (підпис 13 байт,
     ключ 32 байти). Непідписаний кадр з mesh не повинен потрапляти до польотного контролера.
     Ідентифікатор системи в блоці 40 до 59 (пропозиція). Лінія 0 mesh, 1 власна лінія 915 МГц
     літака, 2 технічне USB (лише стенд, ніколи в польоті). Очікуваний потік 16.4 кбіт/с з
     підписом (власний 12.4 плюс 4.0 для 8 сусідів, повторно опублікованих як ADSB_VEHICLE),
     2.2 % послідовного каналу 921600 бод між польотним контролером і ядром. Ключ видається за
     політикою ключів власника; у цьому посібнику його немає.
  2. Перехід при втраті mesh: розірвіть шлях mesh при ввімкненому літаку. Відсутність
     підписаного серцебиття від землі на лінії 0 протягом 5 с (ASSUMED) має переключити
     низхідний потік на лінію 915 МГц; відсутність на обох лініях протягом 45 с (ASSUMED)
     дозволяє спрацювати довгій аварійній процедурі польотного контролера. Запишіть виміряні
     часи; вони замінюють припущені.
  3. Температура корпуса вузла: ввімкніть вузол на його кріпленні при працюючому наземному
     вентиляторі, запишіть швидкість вентилятора і температуру корпуса при споживанні лише на
     прийом і при середньому. Межа 85 °C (специфікація SC4400E 2026). На папері корпус на землі:
     82 °C без передавання (+3 K) і 98 °C при середньому споживанні (-13 K), 105 °C без
     передавання в нерухомому повітрі, 78 °C у польоті в спеку (+7 K). Наземне правило діє:
     передавач блоковано і вентилятор увімкнено, ніколи середнє споживання на землі, ніколи
     живлення в нерухомому повітрі на межі спеки. Стенд вимірює корпус із вентилятором
     (R-MSH-9, R-MSH-8).
  4. Випробування скиданням з антенами і стропами парашута: розкладка розкриття з обома
     антенами встановленими, потім скидання. Жодного зачеплення антени, втулки чи кронштейна;
     кінець кожної антени не ближче 0.10 м до вільного кінця (riser) і вуздечки (геометрія дає
     0.90 м; рискання +/-25 град і кут стропи 5 до 45 град ASSUMED).
  5. Холодна витримка правила попереднього прогріву (R-MSH-10): витримайте лоток із вузлом при
     мінімальній температурі повітря відсіку (-46.5 °C в кутку), прогрійте повітря лотка до
     -35 °C за наземним зондом, потім ввімкніть вузол і підтвердьте, що він запускається і
     тримає корпус вище -40 °C при мінімальному споживанні (розрахунок дає -31.4 °C під час
     роботи). Якщо вузол не запускається або корпус опускається нижче -40 °C, повідомте
     конструктора: запасний варіант це термостатний плівковий нагрівач.
- Точки зупину: наземні вібраційні випробування крила і балок з установленими антенами (дві
  маси близько 20 г біля коренів балок, далеко попереду форми вертикальних коливань оперення;
  форми крила належать `flutter`); замовлення на купівлю називає SKU, і Silvus
  підтверджує (R-MSH-11); відкритим лишається одне рішення власника, чи залишає mesh літак у
  тихому EMCON-0 (враховано лише на прийом, 8 Вт). Варіант вузла (SC4400E, 258 г), холодний
  пуск (наземний попередній прогрів) і LTE (не додається) вирішено. 26E-LE не несе Starlink,
  що підтверджує розділ Sten 26 (свідомо незалежний від Starlink): за межами досяжності
  найближчого ретранслятора лишається лише лінія 915 МГц. Наведений час повторної збіжності
  MANET від 5 до 30 с (цитоване твердження, CITED, D7) є основою тайм-ауту втрати обох ліній 45 с:
  верхня межа діапазону плюс 50 відсотків (ASSUMED, рішення власника 2026-10-07), тож повторна
  збіжність при одночасно втраченій лінії 915 МГц не спрацьовує довгу аварійну дію. Ціна: на станційному крейсері 17.90 м/с (сторінка ops) аварійна дія спрацьовує на 15 с пізніше: 806 м польоту замість 537 м після останнього серцебиття. Власник замінює його
  після вимірювання переходу (пункт 2).

### Крок 4.23 Зважування та центрування

- Триточкові ваги, база C (передня поверхня центроплану).
- Зведений баланс (mass): 62.688 кг, центр мас x 1.485 м, 27.0 % САХ (повний комплект 26.96 %).
  Станції: основна батарея 0.565 м, передній модуль 0.325 м, ядро SDR 0.195 м (зсув кільової
  перегородки 20 мм); комплект вузла mesh при x 1.12 м (вузол 0.89 м, антени 2.21 м).

| Комплектація | Маса, кг | Центрування, % САХ |
|---|---:|---:|
| повний комплект: ядро, 2 щоглові гімбали, DOM | 62.688 | 26.96 |
| щогли зняті (заміна в майстерні), DOM встановлено | 61.371 | 26.68 |
| DOM знято, щогли встановлено | 62.333 | 25.95 |
| щогли і DOM зняті (транспортна комплектація) | 61.016 | 25.65 |
| голий планер: ядро, щогли і DOM зняті | 60.060 | 28.62 |

- Приймання: ATP-1 59.55 до 65.82 кг, повний комплект; ATP-2 42.36 до 46.82 кг без обох модулів
  батареї; ATP-3 центрування 0.1265 до 0.3765 САХ, повний комплект; ATP-4 той самий діапазон,
  щогли зняті, DOM встановлено.
- Зайвий кілограм на лотку зміщує центрування на 0.031 САХ уперед; до передньої межі близько 4.1
  кг запасу. Поза ATP-1 або ATP-3: звертайтеся до конструктора.

## 5. Приймальні випробування і наземні перевірки, по порядку

| Група | Рядки | Зміст |
|---|---|---|
| 1 Вхідний контроль | - | OCV і IR елементів; маса, центр мас і посадка роз'ємів LRU від інтегратора; друковані тримачі; калібр дроту штифта; сертифікати текстилю |
| 2 Ламінати | зразки за `lam`; ATP-50; PAY-22 | зразки, кожна деталь за кресленням, товщина накладок, сходинка панелі на стапелі вклеювання |
| 3 Лінія батарей | ATP-21, ATP-24 до 29, FM-1 до 6, потім ATP-22/23 | до з'єднання модулів; ATP-22/23 на з'єднаній 12S21P |
| 4 Зважування | ATP-1 до 4, PAY-1 до 5 | лоток зважується до монтажу |
| 5 Конструкція | ATP-5 до 12; LE-1, LE-2; PAY-21, PAY-26 | випробувальне навантаження, прогин, GVT, відрив башмака; LE-1/LE-2 на жертовному лотку |
| 6 Регулювання | ATP-13 до 20; PAY-23 до 25 | кути установки, відхилення, люфт, балансири, кут накладки, станція лотка, накладка DOM |
| 7 Інтерфейси корисного навантаження | PAY-6 до 10; PAY-11 до 15; PAY-16 до 19; PAY-20 | шина, пульсації, пусковий струм, розв'язка портів (пристосування порту GNSS, тестове джерело за даними інтегратора); кожне блокування; пілон; прогрів лотка |
| 7a Стенд вузла mesh | немає (поза 91 рядком); межі з `msh` | підписаний MAVLink наскрізь, перехід при втраті mesh, температура корпуса вузла з наземним вентилятором, випробування скиданням з антенами, холодна витримка правила попереднього прогріву (крок 4.22a) |
| 8 Система порятунку і силова установка | ATP-38 до 46; FM-7 | |
| 9 Карта першого польоту | ATP-47 до 49, потім FF-1 до FF-9 у день польоту | |

Ключові межі, не наведені в розділі 4:

| Рядок | Межа | Зміст |
|---|---|---|
| PAY-11 | не більше 0.05 с | блокування: заборона передавання на землі / катапульті |
| PAY-12 | не більше 0.45 с | блокування: апаратна лінія EMCON-0 |
| PAY-13 | 108 до 112 °C | блокування: поріг відключення за перегрівом |
| PAY-14 | 35.5 до 36.5 В | блокування: відключення за зниженою напругою батареї |
| PAY-9, PAY-10 | як у лістингу ATP | розв'язка портів; ця інструкція не містить радіочастотного змісту (D7) |
| ATP-45 | не більше 180 с | заміна основної батареї без інструменту |
| ATP-47 до 49 | як у лістингу ATP | наземні перевірки карти першого польоту |
| FF-1 | не більше 10 м/с | середній приземний вітер при старті |
| FF-2 | не більше 2.319 м/с | середній бічний вітер при старті |
| FF-3 | 5 до 45 °C | температура батареї при старті |
| FF-4 | >= 95 % | рівень заряду при старті |
| FF-5 | >= 8 % | градієнт набору після відділення |
| FF-6 | від -5.128 до -1.128 град | балансувальне відхилення руля висоти на крейсерському режимі |
| FF-7 | 1074 до 1454 Вт | потужність на патрулюванні при V_C |
| FF-8 | 270 до 310 м | висота введення парашута над рельєфом |
| FF-9 | 4.28 до 5.231 м/с | вертикальна швидкість під куполом, розрахунковий майданчик |

Випробування елементів, додані `lam` (R-LAM-LE-8): зріз штифта на подвійний зріз (-40 °C, RTD,
+50 °C, по 18, разом 54); скидання пілона (3); випробування панелі закриття тиском і ударом (12);
болтове з'єднання кронштейн + накладка (3); продавлювання вставки DOM (12). Уся програма 24 типи
випробувань, 510 зразків.

## 6. Обмеження підготовки до першого польоту

### 6.1 Статус

Нічого не виготовлено і не літало. Пакет відповідає рівню PDR, TRL 2. Перші вироби є
прототипами: виробник прототипу їх доводить і кваліфікує. Жодне число в цьому посібнику не є
допуском до польоту.

### 6.2 Відкладено на доведення прототипу або вимірюється на прототипі

| Позиція | Посилання | Що має зробити прототип |
|---|---|---|
| Відстроювання від гармонік гвинта | R-STAB-LE-6 (ВІДКЛАДЕНО власником, 2026-10-06) | 1P у межах 20 % захисної смуги (15.7 до 29.3 Гц) при 1 655 до 1 758 об/хв; виробник прототипу доводить відстроювання |
| Частота зрізу і режекторний фільтр контуру гімбала | R-STAB-LE-4; співвідношення 5x прийнято як припущення | частота зрізу не вище 3.92 Гц; фільтр на виміряній формі "гімбал на основі"; контур належить інтегратору |
| Форма "гімбал на основі" | R-STAB-LE-1 | GVT: 19.6 до 24.4 Гц і >= 2 x виміряного верху смуги крила; нижче 15.2 Гц основа гімбала не літає |
| Жорсткість основи на перекидання | R-STAB-LE-2 | >= 481 Н м/рад на накладці |
| Рух накладки в турбулентності | R-STAB-LE-3 | запис у польоті в межах коефіцієнта 2 від специфікації руху основи |
| Обшивка крила над накладкою | рішення власника | не зараховується; +14.4 % залишено як резерв |
| Смуга флатеру | ATP-9 | не перераховано з урахуванням пілонів; вирішує GVT |
| Купол і повітряна подушка | R-rec-LE-1, R-rec-LE-3, R-rec-LE-11 | скидання; кут тангажу при посадці |
| Спекотний виліт, температура батареї | R-ENV-LE-6 | вимірюється в першому польоті в спеку |
| Потужність набору і крейсерського польоту | R-PROP-LE-2, R-PROP-LE-3 | значення льотних випробувань |
| Перевантаження катапульти | R-ops-LE-1 | старт з вимірюванням у межах 3 % від розрахункового g (розрахункове пікове 5.988 g при допустимих 6.0 g) |
| Показники вузла mesh | R-MSH-8, R-MSH-9, R-MSH-10 | температура корпуса при реальному середньому споживанні (положення ASSUMED) і з наземним вентилятором, холодна витримка правила попереднього прогріву (повітря лотка -35 °C або вище), підписаний потік на реальному трафіку, часи переходу (5 с і 45 с ASSUMED) |
| Норми часу цеху | R-MFG-10 | хронометраж першого виробу |
| Значення класу ASSUMED | mfg 14, припущення lam | допуски цеху, класові дані клею, SHEAR_KD 0.95, CV зрізу штифта 5 %, пляма контакту енергопоглинального блока, термопрокладка 0.3 K/Вт і межа 85 °C |

### 6.3 Відкриті питання, які цех не може закрити (конструктора)

1. Спільно викладена накладка крила R-STAB-LE-7: потрібна згода цеху до першого крила (питання
   цеху).
2. PAY-20: у нерухомому повітрі 106.5 °C проти 85 °C не проходить; на папері проходить лише з наземним вентилятором 1.0 м/с (80 °C). Рядок приймання має це вказувати.
3. R-mass-LE-4 НЕ ВИКОНАНО, прийнято власником: 62.688 кг, +1.116 кг понад масу 26E 61.573 кг;
   розрахункові випадки перекваліфікуються на 62.688 кг (конструктор).
4. Лоток і модуль розраховані на 4 ланцюги в `pay`, `sd`, `lam`, `install`, `loft`: їхні
   навантаження консервативні для 3.
5. Станція кільової перегородки: узгодити станцію стапеля до свердління (крок 4.9).
6. Нижня межа зрізного запобіжника з урахуванням обледеніння: `env` R-ENV-LE-8 піднімає її до
   45.4 Н; PAY-16 / PAY-17 надруковано для сухих умов. Запитайте конструктора, на яку межу
   калібрувати; не обирайте самостійно.
7. Станція лотка: `pay` 0.2 м, `loft` 0.195 м; різницю бере на себе розмірний ланцюг лотка.
8. Просідання шини: `sys` 35.62 В під навантаженням проти м'якого відключення `pay` 36 В.
9. Модель основи пілона є нижньою оцінкою (без натягу, без контакту, SHEAR_KD 0.95 ASSUMED).
10. Носова вентиляція (крос-аудит X-25 тепер проходить на папері, X-25b FAIL): `ops` вимагає
    8.77 см^2; `lam` пропонує засувний запобіжний клапан 12 см^2 (R-LAM-LE-9), герметичний у
    польоті. Місце відкрите: на череві немає вікна відкриття (межа панелі 212 Па дорівнює
    розрідженню на череві 0.60 x q при V_D), тож керівник з міцності обирає місце з розрідженням не
    більше 0.40 x q за виміряним Cp. Маса клапана близько 8 г, ESTIMATED, не враховано. Закривна
    панель без змін. Не вирізати отвір, якого конструктор не накреслив.
11. Башмак катапульти: `ops` визначає, що в кутовій точці на башмак діє 5 521 Н граничного
    навантаження проти 5 303 Н рівня 2, "NOT covered" (ops 6). У handover не згадано.
12. Межі з'єднання переднього модуля: FM-3 / FM-4 допускають 1.143 В / 9.529 %; `sys` R-sys-LE-4
    вимагає <= 0.57 В (4.8 % SOC); `ops` вказує узгодження модулів до 70 мВ на елемент.
    Використовуйте ATP і запитайте конструктора.
13. Кількість ланцюгів і час на патрулюванні (власник підтвердив 2026-10-07). Кількість ланцюгів за часом
    на патрулюванні дорівнює 4, 63.657 кг, 3.456 год: вона перевищує стелю катапульти на 0.845
    кг, тому "спершу поріг часу на патрулюванні" виконати неможливо. Пакет приймає найбільшу
    кількість ланцюгів, яку допускає катапульта, 3: 62.688 кг, запас до стелі +0.123 кг, час на
    патрулюванні 3.376 год, на 157 с (близько 1.3 %) менше за поріг 3.42 год (R-mass-LE-5 НЕ
    ВИКОНАНО), межа приросту маси за часом на патрулюванні -0.538 кг (R-mass-LE-9 НЕ ВИКОНАНО).
    Відхилено: збіг за масою з 1 ланцюгом (12S19P, 4 465 Вт·год, 60.751 кг), 3.210 год, не
    вистачає 754 с. Варіанти: прийняти 3.376 год і підтвердити запасну норму за стелею
    (рекомендовано); підняти стелю катапульти на 0.85 кг або зняти масу в іншому місці, щоб
    утримати поріг при 4 ланцюгах; зменшити споживання вузла (навіть на його мінімумі 8 Вт при 3
    ланцюгах порогу не досягти, потрібно близько 11 Вт менше, а мінімум сам коштує 113 с);
    послабити поріг. Власник підтвердив запасну норму за стелею 2026-10-07: батарея лишається
    такою, як побудована тут (R-mass-LE-5 і R-mass-LE-9 лишаються НЕ ВИКОНАНО, прийняте
    відхилення).
14. Вузол mesh (`msh`): R-MSH-8 політ у спеку ВІДКРИТО (стенд), корпус 78 °C при коефіцієнті
    тепловіддачі з урахуванням кронштейна (+7 K до 85 °C), 124 °C у нерухомому повітрі.
    R-MSH-9 наземна витримка в спеку ВІДКРИТО (стенд), 82 °C без передавання (+3 K), 98 °C при
    середньому споживанні (-13 K): на землі вузол вмикають лише з блокованим передавачем і
    наземним вентилятором, ніколи при середньому споживанні. R-MSH-10 холод ВРАХОВАНО: повітря
    відсіку -46.5 °C при вмиканні на 6.5 K нижче межі -40 °C, тому вузол лишається вимкненим,
    доки повітря лотка не досягне -35 °C або вище за наземним зондом (наземний попередній
    прогрів, стендова холодна витримка доводить, термостатний плівковий нагрівач запасний).
    R-MSH-11 ВИКОНАНО (рішення 2026-10-07): стандартний однодіапазонний SC4400E, 258 г, від -40
    до +85 °C; значення 1134 г і +65 °C зі специфікації 2021 замінено новішим; замовлення на
    купівлю називає SKU, і Silvus підтверджує. Середнє положення споживання і тайм-аути 5 с
    та 45 с ASSUMED. Пакет враховує вузол у EMCON-0 лише на прийом; власник вирішує, чи залишає
    mesh літак у тиші.

### 6.4 Звертайтеся до конструктора, якщо (handover 9)

1. Маса поза 59.55 до 65.82 кг або центрування поза 0.126 до 0.376 САХ (ATP-1, ATP-3).
2. Прогин кінця при +4.54 g поза 79 до 133 мм або перша згинальна форма GVT поза 6.26 до 7.66 Гц
   (ATP-6, ATP-9). Зупиніться до викладки наступного крила.
3. Зрізний запобіжник пілона спрацьовує поза 40.1 до 80.2 Н (PAY-16). Наступний за важливістю:
   сходинка панелі (PAY-22).

## 7. Статус ключових вхідних даних

| Вхідні дані | Значення | Статус | Джерело |
|---|---|---|---|
| Маса літака (зведена) | 62.688 кг | CALCULATED | mass, mfg |
| Центрування, повний комплект | 26.96 % САХ, x 1.485 м | CALCULATED | mass 1, 4 |
| Корисна енергія батареї | 4 935 Вт·год (12S21P) | CALCULATED (елемент ASSUMED) | mass, ops |
| Елемент | Si-анод 21700, клас 370 Вт·год/кг | ASSUMED | handover 4, mfg 4 |
| Ціна P45B | USD 6.99 | CITED (18650batterystore.com, 2026-09-27) | handover 4 |
| Ціна T-Motor U11 II | USD 349.90 | CITED (irlock.com, 2026-09-27) | handover 4 |
| EUR/USD | 1.1225 | ASSUMED до оновлення таблиці ECB | handover 4 |
| Усі інші ціни, терміни постачання | діапазони | ASSUMED | handover 4, 6 |
| Товщина шару саржі | 0.247 мм | CITED з lam26e; підтвердити на зразку затверділого шару | handover 3 |
| Суха Tg смоли | >= 120 °C | вимога (R-LAM-5) | parent lam |
| Витримки, життєздатність, швидкість нагріву | цикли A/B | ASSUMED (клас TDS сполучної смоли) | припущення parent mfg |
| Допустиме напруження клею після прогріву | 8.15 МПа | CALCULATED (B-basis на класових даних ASSUMED) | LE lam |
| Ламінати крила, оперення, гондоли | заморожені схеми | CALCULATED (parent lam), CITED у LE | parent lam, LE lam |
| Нижня межа частоти спільно викладеної накладки | 19.607 Гц | CALCULATED (нижня оцінка FE) | stab |
| SHEAR_KD | 0.95 | ASSUMED | stab |
| Модуль зсуву клею (варіант склеювання) | 0.7 ГПа, 0.20 мм | ASSUMED | stab |
| Зусилля зрізу штифта | 57.4 Н | CALCULATED (tau_u 207 МПа, клас MMPDS) | LE lam |
| Розкид зрізу штифта | CV 5 % | ASSUMED | LE lam |
| Модель турбулентності | фон Карман, L = 2 500 футів | CITED (MIL-F-8785C, MIL-HDBK-1797) | handover 10 |
| Тиск катапульти в кутовій точці | 7.017 бар (надл.) | CALCULATED | ops |
| Параметри теплового розгону | 0.36 / 0.58 / 1.00 м | CALCULATED (модель батьківського виробу) | ops 5a |
| Температура газів, C_D | 600 K, 0.6 | ASSUMED | ops 5a |
| Група зберігання | <= 8 комплектів, 50 кВт·год | CITED (NFPA 855, через батьківський виріб) | ops 5a |
| Допуски цеху на нові деталі | класові значення | ASSUMED | mfg 14 |
| Трудомісткість і норми | 274.44 год перший виріб | норми ASSUMED | mfg 14, parent mfg |
| Модель корпусу лотка SDR | 0.3 K/Вт, межа 85 °C | ASSUMED | install 6 |
| Час на патрулюванні, 3 ланцюги, з триммуванням | 3.376 год (поріг 3.42 год: -157 с) | CALCULATED; R-mass-LE-5 НЕ ВИКОНАНО, запасну норму підтвердив власник 2026-10-07 | mass 5 |
| Запас до стелі катапульти | +0.123 кг | CALCULATED | mass 3 |
| Маса комплекту вузла mesh | 452.2 г (вузол 258 г, стандартний однодіапазонний SC4400E) | ESTIMATED за класовими масами; варіант визначено 2026-10-07 (R-MSH-11 ВИКОНАНО) | msh 1 |
| Потужність вузла mesh на шині 12 В | мінімум 8 Вт, середня 17.4 Вт, стеля 26.7 Вт | мінімум і стеля від виробника; середнє положення ASSUMED | msh 3 |
| Ціна вузла mesh | USD 3 000 до 9 000 | ASSUMED, лише пропозиція, ITAR | mfg |
| Тайм-аути втрати mesh / втрати обох ліній | 5 с / 45 с | ASSUMED | msh 5 |
| Просідання шини під навантаженням | 35.62 В | CALCULATED | sys |
| Моменти затягування кріплень | відсутні | у пакеті не вказано: визначає виробник | - |

*Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.*
