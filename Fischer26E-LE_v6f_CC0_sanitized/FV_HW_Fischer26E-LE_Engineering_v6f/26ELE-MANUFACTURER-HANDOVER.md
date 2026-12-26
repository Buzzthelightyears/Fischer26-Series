# Fischer 26E-LE: Manufacturer Handover

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

For a shop that has never seen the Fischer 26E. Every number below is read from
`fischer26ele_mfg.py` (its listing is `out/pages_fischer26ele_mfg.md`). If this sheet and
the module disagree, the module is right. Status of the design: TRL 2, nothing has been built.

## 1. What you are building

The 26E-LE is a derivative of the 26E, a battery-electric, catapult-launched,
parachute-recovered twin-boom pusher. The 26E's cooled-MWIR turret and Starlink terminal are
removed. In their place the LE carries two wing-mounted gimbal pylons, a dorsal mast (the DOM),
and an SDR tray in the former turret well; the main bay also carries a fleet identification set and a mesh node (section 3). The weighed aircraft is 62.688 kg (BOM sum, equal to
the composed mass statement); the 26E is 61.611 kg. The pack is 12S21P: the 26E's 12S18P main
module plus a 3-string forward module (12S3P, 36 cells) in the former turret well. The closure is 3 forward strings; the owner confirmed it on 2026-10-07 (section 10, item 3).

The payload line-replaceable units (mast gimbals, DOM, SDR core internals) are
INTEGRATOR-FURNISHED. You get their interface and mass only. They carry no price in your cost
and their function is not part of this package or of your acceptance test. Your test checks
the airframe's side of each interface: mass, CG, bus voltage and ripple, inrush, interlock
action, pylon fuse, slew reaction, thermal soak, port isolation with a stated test source.

## 2. What is common with the 26E

The frozen 26E drawings are the numbered drawings in the parent (`fischer26e_mfg.py`, its
section 2, and `out/pages_fischer26e_mfg.md`). `FROZEN-26E-MANIFEST.txt` pins them by
checksum. Nothing here edits them.

| Class | Drawings | Parts | Mass kg |
|---|---:|---:|---:|
| COMMON (same number, same part) | 49 | 45 | 41.183 |
| MODIFIED (same part, new dash number, e.g. 26E-211-1) | 21 | 12 | 14.667 |
| DELETED | 4 | 4 | 0.000 |
| NEW (26ELE-nnn) | 46 | 44 | 6.838 |

The 26E has 74 drawings; the LE tree has 116. The COMMON plus MODIFIED share of the LE mass is
0.891 (89 %). By part count COMMON is 0.446.

Common in practice: wing pair (26E-100, 15.249 kg), tail group (26E-300, 5.527 kg), the main
12S18P pack module (216 cells), motor, propeller, ESC, servos, avionics, catapult shoe, the
recovery items not re-sized, pitot probe and heater controller. The wing, tail, motor and
pack are built to the 26E drawings as they stand, with one exception: the wing hardpoint pads
under the two pylons carry 4 extra plies each, 4-ply pad to 8-ply pad (section 3, 26ELE-761). The wing stays
classed COMMON in the tree above; that layup change is not a drawing change in it.

## 3. What is new

**Modified (same part, dash number).** GA (26E-000-1), pod installation (26E-200-1, the well
is closed by a panel; keel bulkhead and main pack 20 mm aft per `loft`'s 3-string layout),
pod shell halves (26E-211-1, turret aperture closed, panel land cut), gimbal/pack bulkhead
(26E-213-1, re-stationed 20 mm aft, whole-disc doubler), battery pack (26E-500-1, main 12S18P
module unchanged plus a 12S3P forward module), payload installation (26E-700-1), harness loom (26E-802-1, loses 17.8 m
and gains 35.0 m of runs), umbilical (26E-804-1, rated for 476 W ground power against the 26E's
391 W), GD&T and ATP drawings, and seven recovery parts re-sized at the LE mass (26E-600-1,
601-1, 603-1, 606-1, 607-1, 608-1, 612-1).

**Struck.** Turret (26E-701), Starlink Mini and mount (26E-702), turret window heater
(26E-903), turret base heater film (26E-904). Also struck: the turret-ring drill jig.

**New.**
- Closure panel for the well (26ELE-211, 0.089 kg) with 8 captive M4 quarter-turn fasteners (26ELE-212).
- Tray structure: hangers (231), bulkhead pad doublers (232), keel-bulkhead doubler (233), tray floor (234), 4 x M5 bolts (235), straps (236).
- Forward pack module, 12S3P, 36 cells, 2.703 kg (26ELE-550..560; cells line 26ELE-551, 36 x 21700, 3 strings x 12S). The main 12S18P module, as built, is 15.396 kg; the pack group in the BOM is 18.099 kg.
- SDR tray: enclosure (754), milled heat sink (756), ram-air duct (757), heater film (911), plus the furnished core (751, 752, 753, 758).
- Fleet identification set (26ELE-781 to 786, 0.180 kg, 1.25 h to fit; the SWEUKR IFF beacon): two E22 radios, one ESP32-C3 host, three whips through dielectric grommets in the carbon skin, three 12 V to 5 V converters and harness runs R1 to R7. The 433 MHz module sits in the main bay (the nose bay is too hot on a hot day) with a coax to the whip on the forward crown (x 1.15 m; the nose tip is too close to the platform's C2 and GNSS antennas). Two 0.5 W thermostat film heaters (26ELE-786) sit on the E22 units. Whips and clearances: `out/pages_fischer26ele_idn.md`. Open: bench thermal soak (R-IDN-6 hot margin); R-IDN-7 (cold, with the heaters), R-IDN-8 (parachute lines) and R-IDN-9 (platform C2 and GNSS antennas) are met by calculation and geometry only, so a drop test and a bench coupling check remain. Provisioning (serial, with an irreversible eFuse burn) is a production-line step per aircraft, not shop work on the airframe.
- Fleet mesh node set (26ELE-787 to 789, 0.452 kg; the Silvus StreamCaster MANET through which the Fischer 26 family talks to itself and to the ground mesh). 26ELE-787: the node (Silvus StreamCaster 4400 SC4400E Enhanced, the standard single-band variant) with its mount (cold plate, thermal pad, standoffs), 0.298 kg, one, on the avionics tray in the main bay. 26ELE-788: two quarter-wave whips (0.250 m) with TNC bases, brackets and grommets on the two boom tops at x 2.21 m, y +/-0.82 m, 0.040 kg for the pair. 26ELE-789: harness M1 to M4, 0.114 kg: two coax runs of 2.03 m, the 12 V feed and the Ethernet run to the SDR core. The node is a bought, quote-only part (ITAR; the price is ASSUMED at USD 3,000 to 9,000, EUR 2,673 to 8,018) and is not furnished. Booked power at the 12 V rail: 17.4 W where transmit is permitted, 8 W receive-only. The node variant is ruled (2026-10-07): standard single-band SC4400E, 258 g, -40 to +85 C, 9 to 20 V, from the 2026 datasheet revision (the 2021 sheet's 1134 g and +65 C is superseded); the purchase order names the SKU and Silvus confirms (the sheet was read through a summariser). Open: the node case temperature on the bench (hot flight, hot ground soak) and a drop test with both whips fitted. Signing keys for the MAVLink 2 link are a production-line step, not shop work on the airframe. Listing: `out/pages_fischer26ele_msh.md` (R-MSH-1 to R-MSH-12); the BOM lines are priced in `out/pages_fischer26ele_mfg.md`.
- Pylon fuse adapters, 2 (26ELE-761, 0.132 kg for the pair: lam's 0.0390 kg plus 0.0927 kg of stiffening plies from `stab`), and DOM doubler pads (26ELE-771). The 761 adapter plate is a 12-ply block-laid plate (lam's baseline is 4 plies), plus 4 extra plies on each wing pad (the 4-ply hardpoint becomes an 8-ply pad). The pad plies are a wing hardpoint layup change, not a bought part; see the ply table after this list.
- 26ELE-761 ply table (`stab`, +0.0927 kg both pylons: plates +45.6 g, pads +47.2 g per pair; floor 19.6 Hz, nominal 20.6, ceiling 24.4; layup 0.08 h, material EUR 8.2 to 14.5 inside the 761 band, labour EUR 5 to 7 inside the payload group's hours, EUR 13 to 22 per aircraft). Notation is lam26e's twill QI unit [0, 45, 45, 0]: a "0" ply is 0/90 twill, a "45" ply is +/-45 twill (not UD angles).

| Item | Plies | Cut | Qty per aircraft | Order of plies, top to bottom |
|---|---:|---|---:|---|
| Adapter plate | 12 (lam baseline 4) | 90 mm square twill | 2 plates (24 cuts) | blocks: 0, 0, 0 / 45, 45, 45, 45, 45, 45 / 0, 0, 0 |
| Wing pad, added plies | 4 added to the 4 laid (8 total) | 129.5 mm square twill (the pad the FE models) | 2 pads (8 cuts) | co-laid, one cure (R-STAB-LE-7): the 8-ply pad is blocks: 0, 0 / 45, 45, 45, 45 / 0, 0 |

  Lay in blocks (each angle of the unit repeated n/4 times in a row), not as repeated 4-ply units.
  Block order gives exactly the thickness-cubed D the model uses; repeated units give 0.872 / 0.849
  of D11 at 2 / 3 units (QA CLT check; along 45 deg they are about 19 % stiffer). Ply thickness 0.247 mm
  (lam26e's twill; confirm on the cured-ply coupon): plate 2.96 mm, pad 1.98 mm. The plate bolts to
  the pad with 4 x M5 on a 60 mm square.

  **Co-laid, one cure (R-STAB-LE-7).** Lay the 4 added pad plies with the 4 laid plies as one
  laminate, one cure, in the block order above. This needs your written acceptance before the
  first wing is laid: it is the one open item on the shop's side. The adopted floor 19.607 Hz assumes this. A
  secondary-bonded doubler on a cured 4-ply pad is not accepted on the drawing: with zero shear
  transfer through the bondline the floor is 12.78 Hz, below the 16.68 Hz adoption floor and the
  15.16 Hz separation line. Full transfer gives 21.02 Hz; an ASSUMED 0.7 GPa adhesive (0.20 mm
  bondline) 20.98 Hz; 0.07 GPa 20.65 Hz. Bond shear transfer cannot be inspected after cure. If the
  shop cannot co-lay, raise a concession before the first wing is laid: it re-opens R-STAB-LE-1 and
  R-STAB-LE-2 and needs coupon lap-shear stiffness (G_a / t_a at least 3.5 x 10^12 N/m^3) and a pad
  rocking test on the article.

  Flutter: the band (ATP-9, 6.265 to 7.657 Hz) was not re-run. An independent QA check put +35 g per
  pylon at 45 % semi-span: wing first bending -0.06 %, flutter speed within +/-0.07 %, F_TARGET
  -0.009 Hz: negligible. The adopted add is about 46 g per pylon (24 g pad, 23 g plate); the QA
  figures were not re-run at that mass. The GVT (ATP-9 and R-STAB-LE-1) decides.
- Cable sets and connectors (26ELE-811..817): nose bus, pylon sets, dorsal set, data links, C2 coax, 6 connectors, 7 SMA jacks.

New and re-issued GD&T: 14 callouts (9 kept, 5 new). Drawings in the tree: 116.

## 4. BOM in three cost tiers

92 lines, 62.688 kg (make 60.7923 kg, furnished 1.8962 kg). Prices are EUR, in-house scope,
labour included, price date 2026-10-04. They are bands, not quotations. Only two prices are
CITED: the Molicel INR21700-P45B at USD 6.99 (18650batterystore.com, 2026-09-27) and the T-Motor
U11 II at USD 349.90 (irlock.com, 2026-09-27). Everything else is ASSUMED.

P45B: a low-cost commodity part. Source it at the best price you can get; no design action
(owner ruling 2026-10-06). For information only: USD 6.99 is the vendor's sale price, the
regular price is USD 9.99 (+43 %), and the regular price on the cell band moves the first-unit
mid by EUR +3,536 (+6.9 %). The cell lines are priced on the sale figure.

USD figures use EUR/USD 1.1225, the ECB euro reference rate for 2026-10-02, read from the ECB USD
graph page (https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html);
the daily sheet was not fetched, so the rate is ASSUMED until refreshed. The parent's 1.1367 is
kept frozen in `fischer26e_mfg.py`. The cell and motor EUR prices are re-based from the cited USD
prices to 1.1225 (EUR = USD / 1.1225, the parent's band x 1.01265; P45B EUR 6.227, U11 II EUR
311.71). The re-base adds EUR +68 / +113 / +159 to the first unit (at the parent's 1.1367 it is
30,537 / 45,485 / 60,432). Every other price is a native-EUR band and is not re-based.

| Tier | First unit EUR | Lot-of-10 average EUR | Tenth unit EUR |
|---|---:|---:|---:|
| Low | 33,516 | 27,237 | 24,333 |
| Mid | 51,285 | 42,392 | 38,246 |
| High | 69,055 | 57,547 | 52,159 |

USD at 1.1225 (low / mid / high): first unit 37,621 / 57,568 / 77,514; lot-of-10 average 30,574 /
47,585 / 64,597; tenth unit 27,314 / 42,931 / 58,549. The 26E first unit was EUR 58,395 / 100,194 / 141,993
(low / mid / high), because it bought a turret and a terminal.

| Group | Lines | kg | EUR (low to high, labour included) |
|---|---:|---:|---:|
| airframe | 19 | 26.941 | 10,392 to 17,429 |
| pack | 19 | 18.099 | 7,547 to 16,277 |
| propulsion | 6 | 2.301 | 1,299 to 2,926 |
| payload | 11 | 2.629 | 1,045 to 1,905 |
| avionics | 20 | 5.603 | 7,081 to 17,556 |
| recovery | 14 | 7.008 | 3,153 to 8,034 |
| env kit | 3 | 0.109 | 495 to 1,060 |
| ATP and first flight | n/a | n/a | 2,502 to 3,868 |

Supplier identities by tier. Status key: CITED (read on a dated page), SERIES (a catalogue
family; confirm the ordering suffix before a purchase order), QUOTE (no catalogue part exists),
RAW (stock, specified by material), PRINT (made to print), FURNISHED (the integrator's).

| Item | Status | Low tier | Mid tier | High tier |
|---|---|---|---|---|
| Cells | QUOTE | Si-anode 21700, 370 Wh/kg class, 3x P45B price | same, 5x | same, 7x |
| Cell holders | PRINT | PA12-CF, MJF/SLS bureau | PA12-CF, FDM (Markforged class) | PA12-CF, SLS, vapour smoothed |
| BMS | QUOTE | custom board on TI BQ76952 plus contactor driver | same, assembled and tested lot of 10 | same, redundant monitor, conformal coat |
| Main connector | SERIES | Amass XT90-S anti-spark pair | XT90-S plus AS150U class pre-charge | TE DEUTSCH DT04-2P / DT06-2S (IP68) |
| String fuse | SERIES | Littelfuse MIDI 0498, 58 V DC (confirm amp suffix) | same, potted holder | same, bolt-down holder, lot-certified |
| Potting | SERIES | 3M Scotch-Weld DP420 | 3M Scotch-Cast 2131 | Henkel Loctite EA 9466 |
| Heater film | SERIES | Omega KHLV Kapton, custom | same, NTC bonded | Minco HK5xxx thermofoil with sensor |
| Foam | SERIES | PE foam 5 mm (Plastazote LD33 class) | Rogers PORON 4701 class | Aspen Pyrogel XT class, 5 mm |
| Motor | QUOTE | scaled T-Motor U11 II class | same, mid quote | same, torque/KV re-wind quote |
| Propeller | QUOTE | folding 32 in, 3 blade, 0.9 pitch ratio | same, lot of 10 | same, balanced G2.5 set |
| ESC | QUOTE | 200 g class HV, 14S, 150 A | same, lot of 10 | same, CAN telemetry |
| Servos | SERIES | UAV industrial, 150 g, -40 C | same, metal gear, conformal | same, redundant potentiometer |
| Avionics | SERIES | Jetson Orin NX on carrier plus FC, GNSS, air data, RC | same, rugged carrier | same, redundant FC |
| Boom tubes | SERIES | roll-wrapped carbon, supplier cure, to R-LAM-10 | same, 100 % ultrasonic | same, lot-certified |
| Canopy cloth | SERIES | MIL-C-7020 Type I, 1.1 oz ripstop nylon | same, lot-certified | same, silicone-coated |
| Cord | SERIES | MIL-C-5040 Type II nylon | same, lot-certified | same, test certificate |
| Webbing | SERIES | MIL-W-4088 Type IV, 1 in | same | same, lot-certified |
| Hook-up wire | SERIES | M22759/32 PTFE, silver-plated Cu | same, shielded pairs M27500 | same, braid, lot-certified |
| Coax | SERIES | Times LMR-200-UF | Times LMR-240-UF | Huber+Suhner SUCOFLEX 104 |
| Circular connector | SERIES | size-9, 7-pin, IP67 (LEMO 0B class) | LEMO FGG.0B series, 7-pin | LEMO FGG.0B.307.CLAD52Z class, IP68 |
| SMA jack | SERIES | 50 ohm, IP67 (Amphenol RF class) | Huber+Suhner 23_SMA-50-0-1/111_NE class | same, gold, torque-marked |
| Fasteners | SERIES | ISO 7380 / DIN 912 A2-70 / A4-70 | A4-80, torque-marked | A286 aerospace (MS/NAS) |
| Quarter-turn | SERIES | PEM CLS-M4 class | captive screw | Southco 82 series class |

Dated identity checks (2026-10-04, no price taken): Littelfuse ATO 287 is 32 V DC, so it cannot
sit on the 50 V bus and the 58 V MIDI 0498 family is specified instead; TI BQ76952 is the 3 to
16 series monitor; 3M DP420 and Amass XT90-S anti-spark listings exist.

Furnished rows, interface and mass only, no price: 26ELE-751 (0.064 kg), 752 (0.076 kg),
753 (0.222 kg), 758 (0.016 kg), 26E-703-1 (2 x, 1.186 kg), 26E-704-1 (0.332 kg).

## 5. Tooling: reuse against new

| Class | EUR (low to high) |
|---|---|
| REUSED (wing, h-tail, fin and pack-box moulds; layup table; mandrels; wing, root-fitting and tail jigs; post-cure oven; vacuum; pack-line equipment; proof rig; shoe pull rig; scales; inclinometer) | 52,784 to 135,097 |
| MODIFIED (pod half moulds, 2; pod / carry-through assembly jig) | 4,407 to 10,616 |
| DELETED (turret-ring drill jig) | 600 to 1,500 |
| NEW (9 tools) | 7,850 to 21,400 |

Tooling NRE is EUR 8,291 to 24,054: the 9 new tools EUR 7,850 to 21,400 (139 h to make) plus
rework of the 3 modified tools (2 pod half moulds, the pod / carry-through jig) EUR 441 to 2,654.
The same tools from scratch would be EUR 65,041 to 167,113. The 9 new tools: closure-panel mould (400 to 1,000), forward-module
box mould (400 to 1,000), closure-panel bond jig (600 to 1,500), tray jig (800 to 2,200),
forward-module fixture (1,500 to 4,000), pylon fuse calibration rig (1,200 to 3,500), GNSS-port
isolation fixture (2,500 to 7,000), pylon pad angle gauge (300 to 800), DOM pad bonding
template (150 to 400).

Make the moulds in this order: pod halves (the bottleneck, 104 h per pull), wing shells, tail,
then the small tools.

## 6. Hours and calendar

| | 26E | 26E-LE |
|---|---:|---:|
| Touch hours, first unit | 223.50 | 274.44 |
| Touch hours, tenth unit | 130.26 | 159.95 |
| Laminating, one set | 58.14 | 74.10 |
| Pack line | 21.18 | 28.88 |
| Assembly | 113.67 | 123.21 |
| Acceptance test | 30.50 | 45.50 |
| Build calendar, one unit (working days) | 14.96 | 16.27 |

First-unit hours by group: airframe 137.7, pack 33.1, propulsion 7.0, payload 14.5, avionics
26.6, recovery 6.0, env kit 4.0. Calendar assumes 8 h days and 2 people on the bench; the
critical path runs M5 (webs, ribs, frames) to A1 wing close-out, A4 root fittings, A6, A7
paint, I1 integration (3.09 d), I2, and T1 acceptance (2.84 d). The pack line (10.11 d) and the
forward-module enclosure run in parallel with slack.

Lead times in weeks, ASSUMED until a supplier quotes: cells 20 to 30, motor 12 to 20, folding
propeller 10 to 16, furnished LRUs 8 to 16, boom tubes 8 to 12, recovery textiles and cutters
6 to 10, carbon and resin 4 to 8, catalogue parts 2 to 8. Ask the integrator for the
furnished-LRU date on day 1.

## 7. Before the first layup, measure

1. Oven soak uniformity within +/-3 K at the last hold; interior length 3.64 m or more.
2. Resin pot life against the worst mould: 59 min of wet layup for a 120 min pot life; room 18 to 30 C, RH below 60 %.
3. A cured-ply coupon, thickness within +/-10 %.
4. Each mould face against its OML gauge within 0.3 mm. The panel mould and pod lip together decide the flush step (0.826 mm allowed).
5. Vacuum bag leak-down under 5 kPa in 5 minutes.
6. The three-point scales against a known mass.
7. One printed holder and one pylon pin wire against the drawing. The pin diameter (0.42 mm) sets the breakaway pull.

## 8. Acceptance test (ATP), with numbers

91 lines: 26 unchanged, 30 re-limited, 35 new; 45.5 h. A line with one number is a one-sided
limit. Every line is in the listing; the ones you will watch most:

| Line | Limit | What |
|---|---|---|
| ATP-1 | 59.55 to 65.82 kg | aircraft mass, full set (62.688 kg +/-5 %) |
| ATP-3 | 0.1265 to 0.3765 MAC | CG, full set |
| ATP-5 | 1457 to 1516 N m | wing proof at +4.54 g, root moment |
| ATP-6 | 79.19 to 132.9 mm | tip deflection at +4.54 g |
| ATP-9 | 6.265 to 7.657 Hz | GVT wing first bending |
| ATP-22 | at least 4798 Wh | pack usable energy, +25 C, joined 12S21P |
| ATP-23 | at least 3455 Wh | pack usable energy, -20 C soak, joined 12S21P |
| ATP-27 | 14.63 to 16.17 kg | main pack module mass (12S18P) |
| PAY-1 | 0.9084 to 1.004 kg | SDR tray delivered mass |
| PAY-3 | 0.6258 to 0.6916 kg | pylon mass each: furnished LRU plus half the 761 pair, stiffening plies included |
| PAY-6 | 36 to 50.4 V | bus at converter input, EMCON-3 surge |
| PAY-7 | at most 0.432 V | bus ripple |
| PAY-8 | at most 9.333 A | inrush at tray power-up |
| PAY-9 / PAY-10 | at least 70 / 60 dB | GNSS-port / C2-port isolation, stated test source |
| PAY-11 / PAY-12 | at most 0.05 s / 0.45 s | interlock actions |
| PAY-16 | 40.1 to 80.2 N | pylon breakaway pull, each |
| PAY-20 | at most 85 C | SDR tray +50 C soak, EMCON-0, 1 h (see open items) |
| PAY-22 | at most 0.8264 mm | closure panel flushness |
| PAY-23 | at most 1.936 deg | pylon pad angle |
| PAY-24 | at most 103.8 mm | tray station against keel bulkhead |
| FM-1 | 2.568 to 2.838 kg | forward module mass (12S3P, 36 cells) |
| FM-2 | at least 690.9 Wh | forward module usable energy, +25 C |
| FM-3 | at most 1.143 V | module-to-module voltage difference before joining |
| FM-4 | at most 9.529 % | module-to-module state-of-charge difference before joining |
| FM-5 | at most 0.016 ohm | module-to-module link resistance, end to end |
| FM-6 | 19.61 to 23.97 ohm | forward module heater film resistance |
| FM-7 | at most 500 s | forward module swap, no tools |

Sequence, in build order: 1 incoming (cells OCV and IR, furnished LRUs mass and connector fit,
holders, pin wire, textile certificates); 2 laminates (coupons, ATP-50 pad thickness, PAY-22 on
the bond jig); 3 pack line (ATP-21, ATP-24..29, FM-1..6 before the modules are joined, ATP-22/23
on the joined 12S21P pack); 4 weighing (ATP-1..4, PAY-1..5, tray weighed before install); 5 structure
(ATP-5..12; LE-1 and LE-2 on a sacrificial tray; PAY-21, PAY-26); 6 rigging (ATP-13..20, PAY-23..25);
7 payload interfaces (PAY-6..10, PAY-11..15 each interlock, PAY-16..19 pylon, PAY-20 soak);
8 recovery and propulsion (ATP-38..46, FM-7); 9 first-flight card (ATP-47..49, FF-1..FF-9).

Tolerance chains of the new interfaces all close at worst case: module width margin 60.185 mm,
module length 4.700 mm, panel flush 0.026 mm, pad angle 807.310, tray
position 102.501 mm, DOM pad 0.001 mm (1.2 micrometres). The DOM pad chain is the tightest; hold
the pad bond template and the doubler face flatness tightly. The 36-cell module leaves 4.7 mm
of length at worst case: check the first box against the well before the second is moulded.

## 9. Call the designer if

1. Weighed mass is outside 59.55 to 65.82 kg or CG outside 0.126 to 0.376 MAC (ATP-1, ATP-3). A surplus kilogram at the tray moves the CG 0.031 MAC forward; the band has about 4.1 kg of room before the forward bound.
2. Tip deflection at +4.54 g is outside 79 to 133 mm, or GVT first bending outside 6.26 to 7.66 Hz (ATP-6, ATP-9). Stop before the next wing is laid.
3. A pylon fuse releases outside 40.1 to 80.2 N (PAY-16). Release goes with the square of the pin diameter, about 0.27 N per micrometre. The panel step (PAY-22, 0.826 mm) is the runner-up.

## 10. Open and closed items

The designer owns these unless marked as the shop's. The shop cannot fix the designer's items.

**Open**

1. **Co-laid wing pad (R-STAB-LE-7): the shop's acceptance is needed.** Section 3. The adopted
   base floor (19.607 Hz) assumes the 4 added pad plies are co-laid with the 4 laid plies in one
   cure. A secondary bond at zero shear transfer gives 12.78 Hz, below the 16.68 Hz adoption floor
   and the 15.16 Hz separation line. Confirm in writing that you can co-lay, or raise a concession
   before the first wing is laid.
2. **PAY-20 passes only with a ground-support fan.** `install.GROUND_SILENT_OK` is False: in still air the tray case exceeds its 85 C limit when hot-soaked at +50 C in silent ground standby (106.5 C on paper). With a ground-support fan of 1.0 m/s on the duct inlet it computes 80 C (`install.GROUND_FAN_OK` True, margin 5 K assumed). Run the soak with the fan and record its speed.
3. **R-mass-LE-4 and R-mass-LE-5 NOT MET; the owner confirmed the string count on 2026-10-07.** The
   3-string aircraft is 62.688 kg, +1.116 kg over the 26E's 61.573 kg mass match (accepted by the
   owner on 2026-10-06; the 26E's qualified load cases are re-qualified at 62.688 kg, designer's
   work, not the shop's). With the mesh node (0.452 kg, 17.4 W) the 3.42 h station-time floor
   cannot be held under the launcher ceiling: 4 strings (12S22P, 5,170 Wh) hold it at 3.456 h
   but weigh 63.657 kg, 0.845 kg over the ceiling. The package adopts the most strings the
   launcher accepts, 3, at 3.376 h, 157 s (about 1.3 %) under the floor; the growth reserve
   (R-mass-LE-9) is also NOT MET, -0.538 kg. That fallback is a package decision of 2026-10-07
   that the owner confirmed on 2026-10-07 (an accepted deviation: R-mass-LE-5 and R-mass-LE-9 stay
   NOT MET). This BOM is the 3-string build.
4. **Tray sized at 4 strings.** `pay`, `sd`, `lam`, `install` and `loft` sized the tray and module at
   layer 1's 4 strings; at 3 the tray hangs 3.659 kg against the 4.271 kg `sd` loaded, so their
   tray loads are conservative. `install` and `prop` run at layer 1's `pd.MTOW` 61.412 kg, 1.276 kg
   under the composed 62.688 kg.
5. **Keel bulkhead station.** At 3 strings `loft`'s layout needs the 20 mm keel shift: 26E-200-1
   and 26E-213-1 move the keel bulkhead and main pack 20 mm aft, keel station 0.391 m (`sd` carries
   0.371 m; `loft`'s 4-string layout 0.416 m). The module's findings table still says the jig
   carries `sd`'s value: confirm the jig station with the designer before drilling.
6. **Fuse band against ice.** The PAY-16 band is 40.1 to 80.2 N. Its floor is the dry flight-up ultimate (40.10 N, `sd.FUSE_LO`). `env` finds that with ice on the pylon the flight-up ultimate is 45.4 N, so a pin that releases near the floor would let go in an iced gust. `env` requirement R-ENV-LE-8 raises the floor to the iced figure; the ATP lines PAY-16 and PAY-17 (no release at 20.17 N or more) are still printed at the dry values. Ask the designer which floor to calibrate to and do not choose it yourself. This number comes from `fischer26ele_env.py`, not from the manufacturing module.
7. **Tray station.** `pay` asks for 0.2 m and `loft` shows 0.195 m. The shop's tray allowance is 103.8 mm against `pay`'s CG tolerance of 10.0 mm; the tray position chain carries the difference.
8. **Bus sag.** `sys` gives 35.62 V loaded low; `pay`'s soft cut-out is 36 V, above it. The ATP bus line (PAY-6, 36 to 50.4 V) uses `sys`.
9. **Pylon base model.** `stab`'s Kirchhoff plate FE (Bogner-Fox-Schmit, validated on the square-plate coefficients; it replaced beam strips that overstated stiffness 4.5x on the plate and 2.8x on the pad) is a lower bound: no bolt preload, no plate-to-pad contact, transverse shear as SHEAR_KD 0.95 (ASSUMED). Adopted: 12-ply plate, 8-ply pad, +0.0927 kg both pylons; floor 19.6 Hz, nominal 20.6, ceiling 24.4 (adoption floor 1.10 x 15.16 Hz = 16.7 Hz; 8/8 fails at 13.5 Hz; 4/4 baseline 4.85 Hz). Measure the pod-on-base mode on the GVT (R-STAB-LE-1, 19.6 to 24.4 Hz and at least 2 x the measured wing band top) and the base rocking stiffness at the pad (R-STAB-LE-2, at least 481 N m/rad); below 15.2 Hz the gimbal base does not fly.
10. **Nose vent (cross-audit X-25 passes on paper, X-25b FAIL).** `ops` requires an 8.77 cm2 (about 9 cm2) vent in the nose compartment so forward-module vent gas keeps the closure panel under its 212 Pa limit (R-ops-LE-10). The area is unchanged at 3 strings (it is set by the per-cell gas flow, 15 L/s); the gas volume grows to 346 L, 17 x the compartment. `lam` now proposes a latched relief flap of 12 cm2 (R-LAM-LE-9), sealed in flight, so the area passes on paper. The panel (26ELE-211) is unchanged: sealed and flush, with no cut-out. The flap site is open: the panel limit 212 Pa equals the outward suction on the belly band at V_D (0.60 x q, q 353 Pa), so a belly flap has no opening window; with +/-20 % opening scatter (ASSUMED) the nominal opening pressure is at most 177 Pa and the site may see at most 0.40 x q, chosen by the structural lead from a measured Cp. Flap mass about 8 g, ESTIMATED, not booked. Do not cut a vent or fit a flap that the designer has not drawn.
11. **Mesh node (26ELE-787 to 789; R-MSH-1 to R-MSH-12 in `out/pages_fischer26ele_msh.md`).** Booked in the BOM and the weight statement (0.452 kg, 17.4 W at the 12 V rail). Ruled by the owner on 2026-10-07: (a) the node is the standard single-band SC4400E, 258 g, -40 to +85 C (R-MSH-11 MET; the 2021 sheet's 1134 g and +65 C is superseded; the purchase order names the SKU and Silvus confirms); (c) the cold start is a ground pre-warm (R-MSH-10 BOOKED): no heater, no added mass, the node stays off until the avionics tray air is at or above -35 C on a ground probe, with a launch-queue line in the ATP and the ops checklist and a bench cold soak to prove it (a thermostat film heater is the fallback if the soak fails). Open, the designer's: (b) the node case temperature: hot flight 78 C at the bracket-coupled coefficient, 7 K under 85 C (R-MSH-8, bench); hot ground soak (R-MSH-9, bench), where on the ground the node is powered only with transmit inhibited and the ground-support fan on the bay inlet (82 C at +3 K; 98 C at the mean draw, so mean-draw operation on the ground is not permitted). The module has no ATP lines for the node, so the first-article checks below are for the designer to issue as lines, not shop-set limits: node case temperature on the bench with the fan, a bench cold soak with the pre-warm rule, a signed MAVLink 2 bench run (the router accepts nothing unsigned from the mesh; the signed stream is 16.4 kbit/s, 2.2 % of the 921600 baud flight-controller link), and a drop test with both whips fitted (the whip tips clear the riser and bridle by 0.90 m by geometry only, R-MSH-6). D7: no range, link budget, antenna gain or pattern is computed in this package.

**Closed (for the record)**

- **P45B price.** Builder sources at best price (section 4); information only.
- **Propeller 1P guard (R-STAB-LE-6).** DEFERRED by owner to prototype tuning (2026-10-06): the
  prototype builder fine-tunes the propeller order clearance on the prototype. For information:
  no order enters the predicted band; 1P sits inside the 20 % guard (15.7 to 29.3 Hz) at 1,655 to
  1,758 rpm (cold cruise 1,702 rpm, cold 1.2 Vs 1,655 rpm).
- **Skin credit.** Owner decision: the wing skin over the pad stays uncredited; its +14.4 %
  (19.607 to 22.422 Hz) is kept as a quantified reserve.
- **Handover ratio.** The 5x crossover rule (f/5 = 3.92 Hz) is accepted by the owner as an
  assumption for prototype tuning.
- **Turbulence basis.** The base-motion spec the integrator receives (`out/26ele_base_motion_spec.csv`) is on von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit: MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 require von Karman where feasible for consistency with structural analyses. The Fig. 7 sigma is confirmed against the primary figure. At the moderate sigma 3.16 m/s the pad sees 2.95 m/s2 RMS vertical and 4.29 deg/s roll, of which the wing line is 1.92 m/s2 (R-STAB-LE-3, R-STAB-LE-5).

**Shop notes, not open**

- **Fuse rating.** The 0287 ATO blade family is 32 V DC and cannot be used on the 50 V bus. Use the 58 V MIDI 0498 family and confirm the amp suffix.
- **Panel mass.** `lam` 0.1134 kg is adopted over `loft` 0.1986 kg and layer 1's 0.25 kg. Hangers are CFRP at 0.07424 kg (`lam`), not aluminium (0.1295 kg). SDR sink 0.08882 kg (`install`) over `pay`'s 0.297 kg class figure.
- **Prices.** All prices except the cell and motor references are ASSUMED; the ECB rate is ASSUMED until refreshed. The cell and motor EUR prices are re-based to this package's 1.1225; the 26E column stays at the parent's 1.1367 (section 4). The recovery suspension line, riser and bridle show no cost of their own because the parent prices them inside the canopy row.

Requirements R-mfg-LE-1 to R-mfg-LE-10 all pass in the module; the full list is in the listing.

*Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.*
