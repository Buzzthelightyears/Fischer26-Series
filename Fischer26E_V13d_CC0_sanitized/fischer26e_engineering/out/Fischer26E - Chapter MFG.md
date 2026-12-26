<a id="fischer26e-mfg"></a>
<!-- page: /chapters/fischer26e-manufacturing.html | slug: fischer26e-manufacturing -->

```yaml
id: "F.E-MFG"
title: Fischer 26E — Manufacturing Plan, Tooling, BOM, Cost and Acceptance Test
cluster: FISCHER26
source: /chapters/fischer26e-manufacturing.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-LAM", "F.E-LOFT", "F.E-REC", "F.E-INSTALL", "F.E-ISR", "F.E-PROP", "F.E-FLUTTER", "F.E-ENV", "F.E-SYS", "F.E-OPS", "F.E-DYN", "F.7E"]
related: ["F.E-MASS", "F.M-SD"]
influences: ["F.E-MASS", "F.7E"]
status: reference
trl: 2
```

## Fischer 26E — Manufacturing Plan, Tooling, BOM, Cost and Acceptance Test

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-manufacturing.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-MFG

*Summary:* The drawing tree, the process sheet and cure cycle for every laminated part, the tooling list with masses and costs, the shop-hour build-up, the 12S20P pack assembly line with its ESD and thermal-runaway precautions, GD&T on the interfaces that set how the aircraft flies, the pack-bay stack-up against the pod's inner mould line, a costed bill of materials, the unit cost against the F.7E's €25,000–45,000, recurring and non-recurring cost for a 10-unit lot, and a 61-line acceptance test procedure. Computed by `fischer26e_mfg.py`; this page is generated from it. Wave-1 modules found: `lam`, `loft`, `rec`, `install`, `isr`, `prop`, `flutter`, `env`, `sys`, `ops`, `dyn` (absent: none). `fischer26e_mass.py` and `fischer26e_fcs.py` are deliberately not imported — `mass` owns the composed MTOW. Re-baseline 2: the aircraft is layer 1's 65.08 kg, 4.70 m² / 6.86 m wing for 1.5 h on station, with the N6 turret built and priced. EUR throughout, USD in parentheses at 1.1367 USD/EUR (ECB euro reference rate, 2026-09-25).

> **KEY TAKEAWAY:** The F.7E's **€25,000–45,000 per aircraft does not hold** on the re-baselined aircraft. The first unit costs **€60,318–141,908 ($68,564–161,307)**, and the 10-unit lot average on an 85% labour curve is **€51,722–123,532 ($58,792–140,419)** before tooling. The payload — the N6 turret, quote-only at €26,400–72,000 ($30,009–81,842) (1.2–1.8× the F.7E's cited gimbal band), the Starlink Mini, two mast gimbals and the dome — is **€33,660–88,767 ($38,261–100,901)** on its own. The **airframe is €9,771–16,425 ($11,107–18,670)** in materials and 126 shop hours; the **pack is €6,554–14,304 ($7,450–16,259)**, driven by 240 quote-only Si-anode cells at 3–7× the cited commodity 21700. The BOM composed from the re-run build-ups weighs **65.11 kg, +0.03 kg on layer 1's 65.08 kg — inside the ±5% first-article weigh band** (largest movers: none); at that mass the 1.5 h mission needs 4,560 Wh and the 12S20P pack's 4,700 Wh **passes** ATP-22 (1.59 h on station). The pack bay closes worst case with 6.8 mm to spare; the tenth of a degree of tail incidence costs 0.18° of elevator trim against a 13.7° reserve.

### 1. Drawing tree and process

77 drawings: the general arrangement, 12 installation and control drawings (wing, pod, tail group, propulsion, pack, recovery, payload, avionics and harness, environmental kit, launch interfaces, the GD&T interface control drawing, the ATP) and 64 details taken from `lam`'s ply schedule and the BOM. Every laminated part is wet-laid in a female mould or on a flat table, vacuum-bagged at ≥ 80 kPa, gelled 24 h at room temperature and post-cured **in the mould**.

| Dwg | Part | Tool | ply m² | core m² | kg | T1 h |
|---|---|---|---:|---:|---:|---:|
| 26E-111 | wing shells, upper + lower, L + R (caps laid in) | wing shell moulds (4) | 21.95 | 9.64 | 9.725 | 15.8 |
| 26E-113 | spar webs, front + rear, L + R | web mandrels (2) | 4.65 | 0.00 | 1.635 | 4.3 |
| 26E-114 | ribs (18), cut from flat sandwich | glass table | 1.93 | 0.97 | 1.024 | 3.2 |
| 26E-116 | root fitting pads, wing + pod side (8) | glass table | 3.05 | 0.00 | 1.072 | 2.9 |
| 26E-117 | mast-gimbal hardpoints (2) | glass table | 0.77 | 0.00 | 0.270 | 2.2 |
| 26E-211 | pod shell halves, L + R | pod half moulds (2) | 7.88 | 1.97 | 3.576 | 5.8 |
| 26E-212 | pod ring frames (5) | frame mandrel | 0.52 | 0.00 | 0.182 | 2.2 |
| 26E-213 | gimbal/pack bulkhead | glass table | 0.15 | 0.04 | 0.078 | 2.0 |
| 26E-414 | pusher/motor bulkhead | glass table | 0.15 | 0.04 | 0.111 | 2.0 |
| 26E-215 | wing carry-through (caps, web, 2 frames) | carry-through jig | 2.19 | 0.00 | 0.769 | 2.8 |
| 26E-216 | shoe hardpoint + cut-out doublers | glass table | 0.21 | 0.00 | 0.075 | 2.0 |
| 26E-217 | pack keel beams (2) + floor | keel mandrel + glass table | 0.53 | 0.06 | 0.213 | 2.2 |
| 26E-311 | h-tail + elevator shells | h-tail moulds (2) | 2.54 | 1.27 | 1.793 | 3.6 |
| 26E-312 | fins + rudders (2) | fin moulds (2), used twice | 2.46 | 1.23 | 1.737 | 3.6 |
| 26E-313 | boom sockets + tail posts (2 + 2) | socket mandrel | 0.76 | 0.00 | 0.268 | 2.2 |
| 26E-511 | pack enclosure (2-ply carbon + liner) | pack box mould (male) | 0.56 | 0.00 | 0.253 | 2.2 |

**Cure cycle A (laminate):** layup 20–25 °C, RH ≤ 60%; then 50 °C × 2 h → 65 °C × 2 h → 80 °C × 2 h → 95 °C × 2 h → 100 °C × 8 h, ramp 10 K/h, cool 20 K/h to 40 °C — 26.8 h in the oven. Each hold sits 5 K under the Tg the previous hold produced (lam: a hold raises Tg 20 K above itself), and the last is `lam`'s stress-free 100 °C. The moulds therefore need a tooling resin with HDT ≥ 120 °C (R-MFG-1). **Cycle B (bonded assemblies):** 50 °C × 2 h → 65 °C × 2 h → 80 °C × 2 h → 95 °C × 8 h, capped under the paste's 100 °C Tg. **Cycle C:** the pack's potting and heater bond cure at room temperature only. **Cycle D:** the booms are bought roll-wrapped prepreg to R-LAM-10. Pot life: the worst mould is laid wet in 63 min by 2 laminators against 120 min. The busiest tool is the fin moulds at 104 h per aircraft: a 10-unit lot occupies it for 43 days.

### 2. Tooling and shop hours

| Group | Item | qty | kg | € lo | € hi |
|---|---|---:|---:|---:|---:|
| mould | wing shell moulds, 3.25 m^2 each | 4 | 346 | 11,710 | 27,323 |
| mould | pod half moulds, 1.33 m^2 each | 2 | 71 | 2,395 | 5,588 |
| mould | h-tail moulds, 0.86 m^2 each | 2 | 46 | 1,544 | 3,604 |
| mould | fin moulds, 0.42 m^2 each | 2 | 22 | 748 | 1,744 |
| mould | pack enclosure box mould, 0.38 m^2 each | 1 | 10 | 342 | 798 |
| tool/jig | glass layup table 2.4 x 1.2 m (ribs, pads, bulkheads, floor) | 1 | 120 | 800 | 1,500 |
| tool/jig | web mandrels, aluminium C, tapered (front, rear) | 2 | 24 | 1,200 | 3,000 |
| tool/jig | frame mandrel set (pod ring frames) | 1 | 8 | 500 | 1,200 |
| tool/jig | keel mandrel | 1 | 6 | 400 | 900 |
| tool/jig | boom-socket / tail-post mandrel | 1 | 2 | 200 | 500 |
| tool/jig | wing assembly jig (handed saddles, root and tip gauges) | 1 | 90 | 2,500 | 6,000 |
| tool/jig | root-fitting drill jig (wing and pod halves drilled together) | 1 | 15 | 1,500 | 3,500 |
| tool/jig | tail incidence + boom alignment jig (the 0.1 deg tool) | 1 | 70 | 3,000 | 7,000 |
| tool/jig | pod / carry-through assembly jig | 1 | 60 | 2,000 | 5,000 |
| tool/jig | drill jigs: catapult shoe, turret ring, motor bulkhead | 3 | 12 | 1,800 | 4,500 |
| tool/jig | post-cure oven, interior >= 3.73 m, 100 C +/-3 K | 1 | 400 | 12,000 | 30,000 |
| tool/jig | vacuum pump + manifold + gauges | 1 | 30 | 1,500 | 4,000 |
| pack line | cell grader, 48 channels | 1 | 25 | 2,000 | 8,000 |
| pack line | DC-inverter spot welder + weld heads + pull tester | 1 | 30 | 2,500 | 8,000 |
| pack line | ESD workstation: mats, wrist straps, monitor, ionizer | 1 | 20 | 800 | 2,000 |
| pack line | battery fire cabinet, AVD extinguisher, sand trays | 1 | 150 | 1,500 | 4,000 |
| pack line | insulation tester (500 V) + hi-pot | 1 | 3 | 800 | 2,500 |
| pack line | 12S pack cycler 30 A + blast screen | 1 | 15 | 1,500 | 4,000 |
| pack line | thermal camera (weld and cycler watch) | 1 | 1 | 600 | 2,000 |
| test rig | whiffletree proof-load rig + load cells + tip transducers | 1 | 250 | 3,000 | 8,000 |
| test rig | catapult-shoe pull rig | 1 | 60 | 800 | 2,000 |
| test rig | three-point weighing scales (CG) | 3 | 24 | 600 | 1,500 |
| test rig | digital inclinometer, 0.01 deg resolution | 1 | 0 | 300 | 800 |

Tooling, jigs, pack line and rigs: **€58,538–148,956 ($66,541–169,319)**, 1,910 kg of it, 18.60 m² of mould face. Laminating is 59.3 h of the first unit's **226 h**; assembly and installation:

| Operation | h |
|---|---:|
| wing close-out: webs, ribs, pads, shells (bond line) | 25.1 |
| ailerons (2) | 6.0 |
| pod: halves, frames, bulkheads, keel, carry-through (bond line) | 5.2 |
| root fittings drilled and reamed in the jig | 3.0 |
| wing-body fillet, 1.95 m (loft) | 1.9 |
| tail group in the incidence jig | 10.0 |
| hatches (2) | 6.0 |
| paint, 14.88 m^2 external | 6.0 |
| harness, 51.7 m of loom | 10.3 |
| avionics tray | 10.0 |
| payload set | 8.0 |
| propulsion | 5.0 |
| recovery system: pack and install | 6.0 |
| heater kit | 4.0 |
| final assembly and rigging | 8.0 |
| pack assembly line | 22.1 |
| acceptance test (61 lines) | 30.5 |

Unit 10 on the 85% curve takes 132 h. Every rate is ASSUMED and is what the first-article time study replaces (R-MFG-10).

### 3. The pack line

One parallel group holds **461 Wh and shorts at 3,600 A**; the pack holds 5,530 Wh at 50.4 V maximum, inside ISO 6469-3 class A. Cells are worked at ≤ 30% state of charge until end-of-line, in an EPA to IEC 61340-5-1 (wrist strap ≤ 35 MΩ, surfaces ≤ 1 GΩ), with one group boundary open at a time.

| Step | labour h | elapsed h | precaution |
|---|---:|---:|---|
| incoming: OCV, AC IR, visual, lot record | 2.10 | 2.1 | cells arrive and stay at <= 30% SoC; damaged can -> quarantine |
| capacity grading on the channel bank | 2.10 | 30.0 | grader in a steel cabinet, smoke detector, unattended runs thermally monitored |
| 7-day rest, OCV re-read (self-discharge screen) | 1.05 | 168.0 | reject if OCV drop > 10 mV |
| sort into 12 groups of 20, capacity-matched | 1.00 | 1.0 | group sums within +/-0.5% |
| cells into printed holders, polarity check | 1.20 | 1.2 | ESD-safe (IEC 61340-5-1) bench; insulated tools; covers on every open group |
| spot-weld nickel (1920 spots) | 3.20 | 3.2 | weld schedule qualified on pull coupons; can rise <= 10 K |
| copper bridges + terminal leads | 2.00 | 2.0 | one group boundary open at a time; torque-marked |
| BMS, balance leads, NTCs | 3.00 | 3.0 | BMS handled ESD-protected; balance taps fused before connection |
| heater film + NTC bonded on the block | 1.50 | 1.5 | film hi-pot before bonding |
| liner, insulation, enclosure, potting | 3.00 | 3.0 | potting cures at room temperature only |
| end-of-line: IR, balance, protection trips, capacity | 2.00 | 11.0 | EOL on the cycler behind a blast screen |

### 4. GD&T and the pack-bay stack-up

Datums: A the pack-rail plane, B the plane of symmetry, C the carry-through front face (ASME Y14.5-2018).

| Interface | Feature | Control | Tolerance | Why (computed) |
|---|---|---|---|---|
| wing root fittings | 4 x M8 holes, H 8.05 mm | position at MMC to A-B-C | dia 0.050 mm | floating fastener T = H - F on a 0.05 mm net fit: the bearing joint of sd 4a |
| wing root rib | chord line | angularity to A | +/-0.10 deg (1.54 mm over the root chord) | incidence 6.0 deg sets the pod attitude and the turret's nadir |
| boom sockets | bore axis over 60 mm | angularity to A (pitch), jig-bonded | 0.061 mm zone | one of 3 RSS contributors of +/-0.10 deg tail incidence |
| tail posts / h-tail | chord line, c 373 mm | profile to the incidence jig | 0.38 mm over the chord | i_t -5.5 deg; 0.1 deg = 0.18 deg elevator trim |
| turret ring | face on dia 210 mm | flatness / parallelism to A | 0.05 mm / 1.83 mm | 0.5 deg tilt, calibrated to 0.03 deg residual (isr) |
| turret ring | M4 bolt circle, H 4.05 mm | position at MMC to A-B | dia 0.025 mm | fixed fastener (threaded inserts) |
| catapult shoe | 4 x M8, H 8.05 mm | position at MMC to A-B-C | dia 0.050 mm | floating fastener, into lam's keel pad |
| catapult shoe | guide axis | parallelism to B (yaw) | +/-0.2 deg | 9 N side load on the rail at the limit 2567 N |
| catapult shoe | station x | position to C | +/-2 mm | 5.1 Nm of pitch on the rail per tolerance |
| prop bulkhead | motor face, PCD 60 mm | perpendicularity to the thrust axis | 0.26 mm zone (0.25 deg) | 0.70 N side thrust x 1.34 m = 0.94 Nm yaw at static |
| prop bulkhead | 4 x M5 on PCD, H 5.05 mm | position at MMC to the thrust axis | dia 0.025 mm | fixed fastener (standoffs) |

Tail incidence: the elevator moves -1.82° per degree of `sd.I_TAIL_DEG` (`sd.trim`, mid CG, V_C), so 0.1° costs 0.18° of trim against a 13.7° reserve — a trim-drag and first-flight-prediction item, not an authority item.

Stack-up across the pod at the pack module's corner height (z = ±89.4 mm), where `loft`'s superellipse is tightest:

| Contributor | nominal mm | tolerance | source |
|---|---:|---:|---|
| cells, 8 x dia 21.1 mm | 168.80 | ±0.00 | pd.CELL_D; the holder pitch, not the can, sets the width |
| holder webs, 8 x 1.5 mm | 12.00 | ±0.20 | pd.volume_closure() pitch |
| insulation, 2 x 5.0 mm | 10.00 | ±1.00 | env adopted, via loft |
| heater film, 2 x 0.3 mm | 0.60 | ±0.06 | ASSUMED, inside loft's enclosure allowance |
| enclosure + liner, 2 x 2.7 mm | 5.40 | ±0.54 | loft PACK_ENCL_T less the film; lam's ply band |
| **module** | **196.80** | | |
| pod inner width | 206.80 | ±1.40 | loft + lam ply band |

Gap: nominal 10.00 mm, worst case **6.80 mm**, RSS 8.18 mm — closes. Layer 1's `volume_closure()` counts 8 cell columns in 183.6 mm after a 13.0 mm-a-side allowance cited from this file's v1 stack; the module as built needs **13.0 mm a side** (196.8 mm module plus clearance), and 8 columns still fit (no consequence on this aircraft; UPSTREAM FINDING below).

### 5. Bill of materials and mass

| Dwg | Item | kg | material | source | € lo | € hi | price basis |
|---|---|---:|---|---|---:|---:|---|
| 26E-100 | wing pair, as laid (incl. flutter balance masses) | 16.073 | T700 twill/UD, PMI core, epoxy | MAKE — lam | 1,274 | 2,310 | ply area x ASSUMED rates |
| 26E-200 | pod: shell, frames, gimbal bulkhead, carry-through, pads (motor bulkhead: install's, 26E-414); shell on loft's 1.971 m^2, -0.055 kg on lam's cited 2.002 m^2 | 4.927 | T700 twill, PMI core, epoxy | MAKE — lam (laminate) on loft's area | 448 | 811 | ply area x ASSUMED rates |
| 26E-218 | wing-body fillet, r 30 mm, both sides | 0.228 | microballoon/epoxy + carbon strip | MAKE — loft | 20 | 60 | ASSUMED |
| 26E-220 | keel beams + floor under the pack (lam, in install's row) | 0.213 | CFRP | MAKE — lam | 20 | 35 | ply area x ASSUMED rates |
| 26E-221 | pack rails, 2 x aluminium angle | 0.079 | Al / aramid / steel | MAKE/BUY — install | 40 | 100 | ASSUMED |
| 26E-222 | straps + buckles | 0.060 | Al / aramid / steel | MAKE/BUY — install | 25 | 70 | ASSUMED |
| 26E-223 | hatch latches | 0.040 | Al / aramid / steel | MAKE/BUY — install | 25 | 70 | ASSUMED |
| 26E-300 | tail group: h-tail, fins, sockets, tail posts, booms (2 bought) | 5.799 | T700 twill, PMI, prepreg tubes | MAKE + BUY (booms) — lam | 524 | 1,106 | ply area x rates + 2 tubes ASSUMED |
| 26E-950 | catapult shoe (machined 7075) | 0.250 | Al 7075-T6 | MAKE (CNC) — layer 1 mass | 150 | 400 | ASSUMED |
| 26E-190 | adhesive + paint (materials only; masses inside the rows above) | 0.000 | epoxy paste, 2K PU | BUY | 149 | 329 | kg / m^2 x ASSUMED |
| 26E-191 | fasteners, inserts, hinges, bushings | 0.000 | A4-70, Ti, Al | BUY | 150 | 400 | ASSUMED (masses inside the rows) |
| 26E-501 | cells, 240 + 5% spares, Si-anode 21700, 370 Wh/kg class (B | 14.880 | Si-anode 21700 | BUY — quote-only | 4,649 | 10,848 | 3-7x the cited P45B price |
| 26E-502 | cell holders, 4 printed plates | 0.709 | PA-CF | BUY (printed) | 106 | 213 | kg x ASSUMED |
| 26E-503 | nickel collectors + copper bridges + leads | 0.824 | Ni 200, Cu | BUY + MAKE | 33 | 74 | kg x ASSUMED |
| 26E-504 | BMS board + contactor + balance harness | 0.160 | PCBA | BUY | 250 | 600 | ASSUMED |
| 26E-511 | enclosure, 2-ply carbon + insulating liner | 0.253 | CFRP + polyimide | MAKE | 40 | 97 | ply area x rates + liner ASSUMED |
| 26E-512 | insulation at env's 5 mm | 0.049 | closed-cell foam | BUY | 20 | 60 | ASSUMED |
| 26E-513 | heater film (env sizes the power) | 0.084 | polyimide film heater | BUY | 80 | 250 | ASSUMED |
| 26E-514 | potting, adhesive, fasteners | 0.150 | epoxy / PU | BUY | 30 | 80 | ASSUMED |
| 26E-515 | main connector, pack half | 0.015 | XT90-S class | BUY | 5 | 12 | ASSUMED |
| 26E-410 | motor, R-PD-MOTOR outrunner (quote-only) | 1.376 |  | BUY/MAKE — install (prop (R-PD-MOTOR solved)) | 462 | 1,154 | QUOTE-ONLY: 1.5-3.0x the cited U11 II (irlock.com) + ASSUMED EU uplift |
| 26E-411 | propeller, folding, 32 in | 0.129 |  | BUY/MAKE — install (prop (BEMT selection)) | 150 | 400 | ASSUMED, folding CF + hub |
| 26E-412 | mount plate + standoffs + bolts | 0.101 |  | BUY/MAKE — install (geometry, blade-out sized) | 80 | 200 | ASSUMED, machined 6061 + A4 hardware |
| 26E-414 | motor bulkhead, sandwich | 0.111 |  | BUY/MAKE — install (geometry, frequency sized) | 7 | 12 | ply area x ASSUMED rates (part 26E-414) |
| 26E-415 | ESC | 0.200 |  | BUY/MAKE — install (class figure (layer 1)) | 150 | 400 | ASSUMED, 12S 80 A FOC class |
| 26E-416 | ESC heatsink + ram duct | 0.167 |  | BUY/MAKE — install (geometry, thermal sized) | 60 | 150 | ASSUMED, machined + laminated duct |
| 26E-701 | cooled-MWIR / EO turret, N6: 175 mm MWIR, 262 mm ball | 3.974 | COTS turret | BUY — quote (isr N6 build-up) | 26,400 | 72,000 | CITED F.7E band x ASSUMED N6 uplift 1.2-1.8 |
| 26E-702 | Starlink Mini + mount + DC/DC | 1.260 | COTS | BUY | 220 | 587 | CITED + ASSUMED mount |
| 26E-703 | mast gimbals (2), three masts each, F.7A class | 1.200 | rotating pods + receive suite | BUY/MAKE — F.7A | 2,600 | 7,000 | ASSUMED pods |
| 26E-705 | MANET radio, tier B8: Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8 W | 0.258 | COTS radio module | BUY — quote (whitepaper band) | 2,500 | 3,500 | CITED radio price band (whitepaper) |
| 26E-704 | dorsal dome mast | 0.300 | radome + emitter | BUY/MAKE | 1,500 | 5,000 | ASSUMED |
| 26E-801 | avionics: Jetson Orin Nano Super + carrier, Cube Orange+ FC, GNSS, air data, RC, ID set | 0.772 | COTS | BUY | 1,300 | 2,300 | CITED Jetson (whitepaper EUR 400-600) + ASSUMED rest |
| 26E-802 | harness loom, 51.7 m (sys, incl. AWG 4 propulsion bus) | 2.073 | PTFE/ETFE wire, connectors | MAKE — sys | 253 | 659 | m x ASSUMED + connectors |
| 26E-804 | ground-power umbilical, aircraft side | 0.030 | wire + connector | MAKE — ops | 40 | 120 | ASSUMED |
| 26E-803 | servos (5, UAV industrial, 150 g, UAV industrial, 200 g) + linkages, -40 C rated | 0.900 | COTS | BUY — dyn | 750 | 2,250 | ASSUMED (R-ENV-5 class) |
| 26E-600 | canopy cloth (MIL-C-7020 Type I, 1.1 oz) incl. seams/tapes | 2.881 | nylon / Al / pyro | MAKE/BUY — rec | 1,200 | 3,000 | ASSUMED |
| 26E-601 | suspension lines, 24 x MIL-C-5040 Type II nylon cord | 1.760 | nylon / Al / pyro | MAKE/BUY — rec | 0 | 0 | in the canopy assembly price |
| 26E-602 | riser 1.0 m, MIL-W-4088 Type IV nylon webbing (1 in) | 0.022 | nylon / Al / pyro | MAKE/BUY — rec | 0 | 0 | in the canopy assembly price |
| 26E-603 | bridle legs 1.10 + 1.60 m, MIL-W-4088 Type IV nylon webbing (1 in) | 0.059 | nylon / Al / pyro | MAKE/BUY — rec | 0 | 0 | in the canopy assembly price |
| 26E-604 | swivel | 0.060 | nylon / Al / pyro | MAKE/BUY — rec | 40 | 120 | ASSUMED |
| 26E-605 | bridle attachment fittings (2) | 0.080 | nylon / Al / pyro | MAKE/BUY — rec | 40 | 120 | ASSUMED |
| 26E-606 | reefing: 48 rings, 3 reefing lines, 6 cutters | 0.441 | nylon / Al / pyro | MAKE/BUY — rec | 530 | 1,320 | ASSUMED |
| 26E-607 | pilot chute D_o 1.90 m + spring | 0.355 | nylon / Al / pyro | MAKE/BUY — rec | 150 | 400 | ASSUMED |
| 26E-608 | deployment bag | 0.424 | nylon / Al / pyro | MAKE/BUY — rec | 80 | 250 | ASSUMED |
| 26E-609 | bay hatch, latch, release | 0.120 | nylon / Al / pyro | MAKE/BUY — rec | 80 | 250 | ASSUMED |
| 26E-610 | canopy release at touchdown + contact switch | 0.060 | nylon / Al / pyro | MAKE/BUY — rec | 100 | 300 | ASSUMED |
| 26E-611 | sequencer, cutter firing circuit | 0.050 | nylon / Al / pyro | MAKE/BUY — rec | 150 | 400 | ASSUMED |
| 26E-612 | airbag 0.45 x 0.60 x 0.63 m, blower, doors, straps | 0.896 | nylon / Al / pyro | MAKE/BUY — rec | 500 | 1,500 | ASSUMED |
| 26E-613 | nose crush block under the turret | 0.080 | nylon / Al / pyro | MAKE/BUY — rec | 30 | 90 | ASSUMED |
| 26E-902 | heated pitot probe less a bare probe | 0.025 |  | BUY — env (class figure) | 150 | 400 | ASSUMED |
| 26E-903 | turret window heater | 0.020 |  | BUY — env (class figure) | 50 | 150 | ASSUMED |
| 26E-904 | turret base heater film | 0.030 |  | BUY — env (class figure) | 50 | 150 | ASSUMED |
| 26E-905 | heater controller, sensors, wiring | 0.060 |  | BUY — env (ASSUMED) | 100 | 250 | ASSUMED |
| 26E-906 | avionics bay foam box, 5 mm (Jetson + Cube) | 0.014 |  | BUY — env (computed: foam volume x RHO_FOAM) | 50 | 150 | ASSUMED |
| 26E-907 | avionics bay film heater (lining) | 0.022 |  | BUY — env (computed: install's film kg/m^2 x inside area) | 50 | 150 | ASSUMED |

**Total 65.106 kg, €47,861–122,656 ($54,403–139,423) in materials and bought parts.**

| `pd.MASS_ITEMS` row | layer 1 kg | BOM kg | delta | source |
|---|---:|---:|---:|---|
| wing structure incl. ailerons | 16.073 | 16.073 | +0.000 | lam |
| fuselage pod | 5.155 | 5.155 | +0.000 | lam less its motor bulkhead + loft's area + loft's fillet |
| tail booms + empennage | 5.799 | 5.799 | +0.000 | lam |
| motor + ESC + propeller + mount | 2.086 | 2.084 | -0.002 | install items (prop's motor + prop, bulkhead) |
| battery pack, as built | 17.125 | 17.125 | +0.000 | install + env foam |
| pack mounting + crash retention | 0.392 | 0.392 | -0.000 | install.PACK_STRUCT_MASS: lam keel + install rails/straps/latches |
| gimbal (cooled-MWIR zoom, or salvage fit) | 3.974 | 3.974 | -0.000 | isr N6 build-up |
| Starlink Mini + mount | 1.260 | 1.260 | +0.000 | layer 1 (not replaced) |
| mast gimbals (2) | 1.200 | 1.200 | +0.000 | layer 1 (not replaced) |
| dorsal dome mast | 0.300 | 0.300 | +0.000 | layer 1 (not replaced) |
| avionics (Jetson, FC, GNSS, air data, ID set, MANET radio) | 1.030 | 1.030 | +0.000 | layer 1 (not replaced) |
| harness | 2.103 | 2.103 | +0.000 | sys loom + ops umbilical |
| servos + linkages | 0.900 | 0.900 | +0.000 | dyn |
| recovery system (canopy, bag, airbag) | 7.261 | 7.289 | +0.029 | rec |
| catapult shoe | 0.250 | 0.250 | +0.000 | layer 1 (not replaced) |
| heaters (pitot, gimbal hold) | 0.172 | 0.172 | +0.000 | env kit |
| **total** | **65.079** | **65.106** | **+0.027** | |

The BOM equals its composed statement to 0.0000 g (asserted), is +0.03 kg on layer 1 and +0.31 kg on the ply-built statement (64.80 kg). It is every wave-1 build-up at once, none iterated; `mass` owns the reconciliation and the fixed point.

### 6. Unit cost, the lot, and the F.7E claim

| Group | bought € | T1 h | T1 € |
|---|---:|---:|---:|
| airframe | 2,825–5,691 | 126.3 | 9,771–16,425 |
| pack | 5,214–12,233 | 24.4 | 6,554–14,304 |
| propulsion | 908–2,316 | 7.0 | 1,293–2,912 |
| payload | 33,220–88,087 | 8.0 | 33,660–88,767 |
| avionics | 2,343–5,329 | 20.3 | 3,463–7,058 |
| recovery | 2,900–7,750 | 6.0 | 3,230–8,260 |
| env kit | 450–1,250 | 4.0 | 670–1,590 |
| ATP + first-flight | 0–0 | 30.5 | 1,678–2,592 |
| **first unit** | 47,861–122,656 | 226.5 | **60,318–141,908** |

Airframe €9,771–16,425 ($11,107–18,670); pack €6,554–14,304 ($7,450–16,259); payload €33,660–88,767 ($38,261–100,901); everything else €10,334–22,413 ($11,746–25,476). Recurring on a 85% labour / 95% bought-parts curve: unit 10 €47,623–114,661 ($54,133–130,335), lot average €51,722–123,532 ($58,792–140,419).

| Non-recurring | € |
|---|---:|
| tooling, jigs, pack line, rigs | 58,538–148,956 |
| lam coupon programme, 426 specimens (R-LAM-15) | 25,560–63,900 |
| recovery drop tests: reefed canopy + airbag (R-REC-1, R-REC-3) | 8,000–25,000 |
| cold chamber, 5 days, soak and warm-up (R-ENV-2, ATP-23) | 3,000–7,500 |
| GVT, first article (R-FLUT-GVT-1) | 3,000–10,000 |
| Si-anode cell bench qualification, 20 cells at -20/+5/+25 C (R-PD-CELL) | 5,000–15,000 |
| drawings, 77 × 12–20 h | 50,820–130,900 |
| **NRE total** | **153,918–401,256** |

**A lot of 10: €671,135–1,636,580 ($762,879–1,860,301), or €67,114–163,658 ($76,288–186,030) per aircraft with the NRE amortised.** Cited prices: Molicel P45B $6.99/cell (18650batterystore.com), T-Motor U11 II $349.90 (irlock.com), Starlink Mini €200–230 (spacelink-systems.com, 2026-03-16) and $599 at launch (TechCrunch, 2024-06-20), the gimbal band from the F.7E pages. Quote-only and priced as ASSUMED multiples of a cited part: the N6 turret €26,400–72,000 ($30,009–81,842) and the R-PD-MOTOR motor €462–1,154 ($525–1,312) (1.5–3.0× the U11 II) — R-MFG-15. Every other band is ASSUMED and listed in the module.

### 7. Acceptance test procedure

| Id | Item | Method | lower | upper | unit | basis |
|---|---|---|---:|---:|---|---|
| ATP-1 | aircraft mass, full set, pack fitted | 3-point scales | 61.85 | 68.36 | kg | this BOM +/-5% (R-LAM-14 band) |
| ATP-2 | aircraft mass, pack removed | 3-point scales | 45.58 | 50.38 | kg | this BOM less the pack module |
| ATP-3 | CG, full set (x/MAC) | 3-point scales, datum C | 0.128 | 0.378 | MAC | static margin 0.05-0.30 on x_np 0.428 (pd.cg_envelope, sd) |
| ATP-4 | CG, salvage gimbal, no Starlink, masts off (x/MAC) | 3-point scales | 0.128 | 0.378 | MAC | the lightest fit in pd.cg_cases() |
| ATP-5 | wing proof +4.50 g: applied root moment, one wing | whiffletree, Schrenk | 1,565 | 1,629 | N m | sd.spanwise_loads, held 3 s |
| ATP-6 | tip deflection at +4.50 g | tip transducer | 82.87 | 139 | mm | flutter's band about 108 mm on this wing (R-FLUT-PROOF) |
| ATP-7 | permanent tip set after unloading | tip transducer | – | 2.78 | mm | 2% of the band top |
| ATP-8 | tip deflection at -2.28 g | inverted whiffletree | -70.56 | -42.07 | mm | flutter's box at the negative limit |
| ATP-9 | GVT: wing first bending | shaker, soft supports | 6.112 | 7.471 | Hz | flutter F1_BEND, GVT_TOL (R-FLUT-GVT-1) |
| ATP-10 | GVT: tail heave on the booms | shaker | 4.538 | 5.546 | Hz | flutter F_TAIL_HEAVE |
| ATP-11 | catapult shoe pull, proof at limit | pull rig, held 3 s | 3,758 | 3,834 | N | max(pd launch g, ops peak at the corner) x 65.11 kg (the heavier of MTOW and the BOM) |
| ATP-12 | catapult shoe permanent set | dial gauge | – | 0.1 | mm | ASSUMED |
| ATP-50 | root lug (fitting pad) cured thickness, each pad (24 plies) | micrometer at 4 points | 5.578 | 6.519 | mm | lam t_req 5.58 mm (ETW soak, fitting factor) to lam ROOT_FIT_T 5.93 mm + the ply band |
| ATP-13 | tail incidence, each boom | inclinometer on the jig datum | -5.6 | -5.4 | deg | sd.I_TAIL_DEG +/- the GD&T tolerance |
| ATP-14 | wing incidence, L and R root | inclinometer to datum A | 5.9 | 6.1 | deg | pd.INCIDENCE |
| ATP-15 | wing incidence, L-R difference | inclinometer | – | 0.05 | deg | ASSUMED half band |
| ATP-16 | aileron throw, each direction | protractor at the hinge | 19 | 21 | deg | sd.DA_MAX |
| ATP-17 | elevator throw, each direction | protractor at the hinge | 24 | 26 | deg | sd.DE_MAX |
| ATP-18 | rudder throw, each direction | protractor at the hinge | 24 | 26 | deg | sd.DR_MAX |
| ATP-19 | free play, every surface | dial gauge at the trailing edge | – | 0.25 | deg | ASSUMED |
| ATP-20 | aileron balance mass, each | scale | 262.3 | 289.9 | g | flutter M_BAL_AIL_EACH (R-FLUT-AIL-BAL) |
| ATP-21 | cell grading: capacity about the lot median | grader, 0.5 C | -2 | 2 | % | ASSUMED |
| ATP-22 | pack usable energy, +25 C, 0.2 C to cut-off | pack cycler | 4,560 | – | Wh | the 1.5 h mission at this BOM's 65.11 kg (A-42); nominal 4,700 Wh leaves 140 Wh (+3.1%; +5.6 min on station) |
| ATP-23 | pack usable energy, -20 C soak, 0.2 C | chamber + cycler | 3,290 | – | Wh | ASSUMED 70% of nominal; the heater-failure case (R-PD-CELL) |
| ATP-24 | insulation, pack +/- to airframe at 500 V DC | megger | 1 | – | MOhm | max(ISO 6469-1 100 ohm/V, production 1 MOhm) |
| ATP-25 | series-group voltage spread after balance | BMS readout | – | 20 | mV | ASSUMED |
| ATP-26 | BMS over-current trip | load bank | 84.73 | 120 | A | above the R-PD-MOTOR climb current (install I_MAX_A), below install's fuse |
| ATP-27 | pack module mass | scale | 16.27 | 17.98 | kg | install + env |
| ATP-28 | pack heater film resistance | 4-wire ohmmeter | 3.968 | 4.85 | ohm | V_BUS_NOM^2 / env P_FILM_W 423 W |
| ATP-29 | pack heater set-point | NTC + chamber | 3 | 7 | C | env T_SET_PACK_C (R-PD-PACK-T) |
| ATP-30 | pitot heater power at bus voltage | wattmeter | 14.01 | – | W | env P_PITOT_ICING_W (R-ENV-10) |
| ATP-31 | pitot-static leak at 532 Pa | pressure hold, 1 min | – | 5.32 | Pa | 1.5 x q at V_D |
| ATP-32 | indicated airspeed error, 3 points to V_D | reference manometer | -0.5 | 0.5 | m/s | ASSUMED |
| ATP-33 | EO-to-MWIR boresight registration | collimator target | – | 85.91 | urad | one MWIR IFOV at the N6's 175 mm |
| ATP-34 | turret-to-INS boresight residual after calibration | surveyed targets | – | 0.03 | deg | isr GEO_BORESIGHT |
| ATP-35 | turret ring tilt as installed | inclinometer to datum A | – | 0.5 | deg | GD&T, the calibratable range |
| ATP-36 | Starlink sky view: highest obstruction elevation | inclinometer from the dish centre | – | 40 | deg | loft STARLINK_SKY_ELEV |
| ATP-37 | Starlink uplink throughput on the ground | iperf to the GCS | 11.2 | – | Mbit/s | sys UPLINK_NEED_MBPS |
| ATP-38 | recovery pack mass | scale | 5.998 | 6.629 | kg | rec m_para |
| ATP-39 | packed canopy volume | displacement | – | -6.064 | L | rec bay_volume() (R-REC-5) |
| ATP-40a | reefing cutter delay, stage 1 (2 cutters) | firing on the bench | 2.95 | 3.05 | s | rec DELAYS |
| ATP-40b | reefing cutter delay, stage 2 (2 cutters) | firing on the bench | 2.45 | 2.55 | s | rec DELAYS |
| ATP-40c | reefing cutter delay, stage 3 (2 cutters) | firing on the bench | 6.45 | 6.55 | s | rec DELAYS |
| ATP-41 | pilot-chute spring launch velocity | high-speed video | 8 | – | m/s | rec PILOT_SPRING_V |
| ATP-42 | airbag pre-fill time to rec's pressure | stopwatch + gauge | – | 10 | s | rec P_PREFILL 500 Pa |
| ATP-43 | motor braked, prop folded after the recovery command | tachometer | – | 100 | rpm | within 2.0 s (R-INSTALL-1) |
| ATP-44 | propeller residual unbalance | balancing stand | – | 2.171 | g mm | G6.3 at 3,567 rpm (R-INSTALL-3) |
| ATP-45 | pack swap, no tools | stopwatch | – | 180 | s | R-INSTALL-8 |
| ATP-46 | static thrust, full power, SL-corrected | thrust stand | 144.8 | – | N | prop, less its BEMT optimism |
| ATP-47 | GNSS C/N0 loss, every transmitter keyed | receiver log | – | 3 | dB | ASSUMED |
| ATP-48 | C2 packet loss at 100 m with 10 dB inserted | range check | – | 1 | % | sys FADE_MARGIN_DB |
| ATP-49 | magnetometer deviation, motor at cruise current | compass swing | – | 5 | deg | ASSUMED |
| FF-1 | mean surface wind at launch | anemometer | – | 10 | m/s | ops W_LAUNCH_MAX |
| FF-2 | mean crosswind at launch | anemometer | – | 2.323 | m/s | ops (R-SD-XWIND) |
| FF-3 | pack temperature at launch | BMS | 5 | 45 | C | env (R-ENV-8) |
| FF-4 | state of charge at launch | BMS | 95 | – | % | ASSUMED |
| FF-5 | climb gradient after release | air data log | 8 | – | % | pd CAT_CLIMB_GATE |
| FF-6 | cruise elevator trim | servo log | -5.294 | -1.294 | deg | sd.trim at the full-set CG |
| FF-7 | station power at V_C | BMS power log | 1,163 | 1,574 | W | pd.mission_energy at this BOM's mass (pd's 1368 W at MTOW) |
| FF-8 | recovery deployment height AGL | log | 270 | 310 | m | rec H_DEPLOY_NOM |
| FF-9 | sink under canopy, design field | log | 4.279 | 5.23 | m/s | rec V_SINK_DESIGN_FIELD |

Every line has a number it fails against (asserted in `selfcheck()`). At this BOM's mass ATP-22 **passes** on a nominal pack: the mission needs 4,560 Wh.

### 8. Re-baseline 2 convergence

| Figure | this file | layer 1 | delta | tolerance | verdict |
|---|---:|---:|---:|---:|---|
| BOM mass vs `pd.MTOW`, kg | 65.106 | 65.079 | +0.027 | ±3.254 | converged |
| pack-wall allowance a side, mm | 13.0 | 13.0 | +0.0 | ±0.5 | converged |
| mission energy at the mass, Wh | 4,560 | 4,558 | +2 | – | pack 4,700 Wh holds it |

Rows that moved by more than 5% of themselves:

| `pd.MASS_ITEMS` row | BOM − layer 1, kg | source |
|---|---:|---|
| none | – | – |

The R-SYS-16 option (servo power at 24 V to a local regulator at each servo) would take the loom to 2.073 kg (+0.000 kg) for €125–350 ($142–398); it is not in the BOM until `sys` adopts it.

### 9. Requirements and findings

| Requirement | acceptance |
|---|---|
| **R-MFG-1** | TOOLING: every female mould in a tooling resin with HDT >= 120 C; parts post-cured IN the mould on the stepped cycle (5 holds to 100 C, 26.8 h in the oven); oven interior >= 3.73 m, +/-3 K. |
| **R-MFG-2** | PROCESS: layup 20-25 C, RH <= 60%; bag >= 80 kPa, leak <= 5 kPa in 5 min; wet time per mould <= pot life (worst 63 min vs 120 min, crew of 2). |
| **R-MFG-3** | CELLS: 252 cells from one production lot; the supplier states capacity at -20 C and +5 C at 0.2 C; grading to ATP-21, self-discharge <= 10 mV / 7 d. |
| **R-MFG-4** | PACK LINE: EPA to IEC 61340-5-1 (wrist <= 35 MOhm, surfaces <= 1 GOhm to ground); cells worked at <= 30% SoC; one group boundary open at a time — a bolted short across one group is 3,600 A. |
| **R-MFG-5** | TAIL INCIDENCE: jig-bonded to +/-0.10 deg as 3 RSS contributors of +/-0.058 deg; verified on each boom (ATP-13). |
| **R-MFG-6** | PACK ISOLATION: the carbon enclosure is conductive; an insulating liner is fitted and the pack isolation is >= 1 MOhm at 500 V (ATP-24). |
| **R-MFG-7** | PRICE: the F.7E's EUR 25,000-45,000 is NOT MET: the canonical payload alone is EUR 33,660-88,767; the F.7E pages shall carry the band of report section 9. |
| **R-MFG-8** | FIRST ARTICLE WEIGHED against this BOM (65.11 kg +/-5%, ATP-1). Layer 1's 65.08 kg is +0.03 kg off it — inside that band; `mass` composes the statement and pd re-runs the fixed point on it. |
| **R-MFG-9** | PACK ENERGY (ATP-22, re-set per A-42): >= 4,560 Wh usable at +25 C, the 1.5 h mission at the BOM's 65.11 kg. The 12S20P pack's nominal 4,700 Wh passes it (1.59 h on station). |
| **R-MFG-10** | TIME STUDY on the first article: every shop rate of section 4 is ASSUMED; T1 226 h is the figure it replaces. |
| **R-MFG-11** | ROOT FITTINGS drilled and reamed through wing and pod pads together in the jig: position dia 0.050 mm at MMC to A-B-C. |
| **R-MFG-12** | BONDED ASSEMBLIES post-cured at <= 95 C (5 K under the paste's 100 C dry Tg), not on the laminate's 100 C cycle. |
| **R-MFG-13** | STACK-UP: pack module <= 205.4 mm wide (the worst-case pod, zero clearance) at the corner height; measured on every pack (worst-case gap 6.8 mm). |
| **R-MFG-14** | ROOT LUG: each fitting pad laid 24 plies QI to lam's 5.93 mm (sd's 4.0 mm fitting fails bearing with the fitting factor); cured thickness >= 5.58 mm on every pad (ATP-50). |
| **R-MFG-15** | QUOTES before the lot is priced: the R-PD-MOTOR motor (priced EUR 462-1,154, 1.5-3.0x the U11), the N6 turret (EUR 26,400-72,000) and the Si-anode cell; all three are quote-only and together set most of the unit cost's spread. |

| Kind | File | Symbol | as published | this module | why |
|---|---|---|---|---|---|
| sibling | `fischer26e_lam.py` | `POD['rows'] pusher/motor bulkhead (A-14)` | lam 0.072 kg in the pod row | install 0.111 kg | one bulkhead exists; the BOM removes lam's from the pod and carries install's (v1 carried both) |
| sibling | `fischer26e_lam.py` | `A_POD_WET (A-10)` | 2.002 m^2 | 1.971 m^2 (loft's) | lam lays the shell on a cited snapshot of loft's area; loft draws 1.971 m^2 (LOFT_POD_WET_FRAC 0.8585, pod +0 mm on pd's). The BOM carries lam's areal mass on loft's area (-1.5%, -0.055 kg in the pod row); lam re-cites |

### Calculator listing

```
========================================================================================
FISCHER 26E — LAYER 3: MANUFACTURING PLAN, TOOLING, BOM, COST, ACCEPTANCE (`mfg`)
========================================================================================
  aircraft (layer 1): MTOW 65.08 kg, S 4.70 m^2, b 6.86 m, 12S20P = 240 cells, n 4.50 / -2.28 g,
      pod 2.75 m, wing root LE x 1.27 m; requirement 1.5 h on station, turret N6
  wave-1 modules imported under guards:
    lam FOUND   loft FOUND   rec FOUND   install FOUND   isr FOUND   prop FOUND   flutter FOUND
        env FOUND   sys FOUND   ops FOUND   dyn FOUND
  NOT imported: fischer26e_mass.py, fischer26e_fcs.py (re-baselined concurrently; `mass` owns
      the composed MTOW)
  currency: EUR, USD in parentheses at 1.1367 USD/EUR (ECB euro reference rate, 2026-09-25)

========================================================================================
1. DRAWING TREE
========================================================================================
  26E-000  Fischer 26E, general arrangement (loft's GA sheet)
    26E-010  GD&T datum and interface control drawing (report section 6)
    26E-020  acceptance test procedure (report section 10)
    26E-100  wing installation
      26E-111  wing shells, upper + lower, L + R (caps laid in)
      26E-113  spar webs, front + rear, L + R
      26E-114  ribs (18), cut from flat sandwich
      26E-116  root fitting pads, wing + pod side (8)
      26E-117  mast-gimbal hardpoints (2)
      26E-190  adhesive + paint (materials only; masses inside the rows above)
      26E-191  fasteners, inserts, hinges, bushings
    26E-200  pod installation
      26E-211  pod shell halves, L + R
      26E-212  pod ring frames (5)
      26E-213  gimbal/pack bulkhead
      26E-215  wing carry-through (caps, web, 2 frames)
      26E-216  shoe hardpoint + cut-out doublers
      26E-217  pack keel beams (2) + floor
      26E-218  wing-body fillet, r 30 mm, both sides
      26E-220  keel beams + floor under the pack (lam, in install's row)
      26E-221  pack rails, 2 x aluminium angle
      26E-222  straps + buckles
      26E-223  hatch latches
    26E-300  tail group
      26E-311  h-tail + elevator shells
      26E-312  fins + rudders (2)
      26E-313  boom sockets + tail posts (2 + 2)
    26E-400  propulsion installation
      26E-410  motor, R-PD-MOTOR outrunner (quote-only)
      26E-411  propeller, folding, 32 in
      26E-412  mount plate + standoffs + bolts
      26E-414  pusher/motor bulkhead
      26E-415  ESC
      26E-416  ESC heatsink + ram duct
    26E-500  battery pack, 12S
      26E-501  cells, 240 + 5% spares, Si-anode 21700, 370 Wh/kg class (B
      26E-502  cell holders, 4 printed plates
      26E-503  nickel collectors + copper bridges + leads
      26E-504  BMS board + contactor + balance harness
      26E-511  pack enclosure (2-ply carbon + liner)
      26E-512  insulation at env's 5 mm
      26E-513  heater film (env sizes the power)
      26E-514  potting, adhesive, fasteners
      26E-515  main connector, pack half
    26E-600  recovery system
      26E-601  suspension lines, 24 x MIL-C-5040 Type II nylon cord
      26E-602  riser 1.0 m, MIL-W-4088 Type IV nylon webbing (1 in)
      26E-603  bridle legs 1.10 + 1.60 m, MIL-W-4088 Type IV nylon webbing (1 in)
      26E-604  swivel
      26E-605  bridle attachment fittings (2)
      26E-606  reefing: 48 rings, 3 reefing lines, 6 cutters
      26E-607  pilot chute D_o 1.90 m + spring
      26E-608  deployment bag
      26E-609  bay hatch, latch, release
      26E-610  canopy release at touchdown + contact switch
      26E-611  sequencer, cutter firing circuit
      26E-612  airbag 0.45 x 0.60 x 0.63 m, blower, doors, straps
      26E-613  nose crush block under the turret
    26E-700  payload installation
      26E-701  cooled-MWIR / EO turret, N6: 175 mm MWIR, 262 mm ball
      26E-702  Starlink Mini + mount + DC/DC
      26E-703  mast gimbals (2), three masts each, F.7A class
      26E-704  dorsal dome mast
      26E-705  MANET radio, tier B8: Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8
    26E-800  avionics and harness
      26E-801  avionics: Jetson Orin Nano Super + carrier, Cube Orange+ FC, GNSS, air dat
      26E-802  harness loom, 51.7 m (sys, incl. AWG 4 propulsion bus)
      26E-803  servos (5, UAV industrial, 150 g, UAV industrial, 200 g) + linkages, -40 C
      26E-804  ground-power umbilical, aircraft side
    26E-900  environmental kit
      26E-902  heated pitot probe less a bare probe
      26E-903  turret window heater
      26E-904  turret base heater film
      26E-905  heater controller, sensors, wiring
      26E-906  avionics bay foam box, 5 mm (Jetson + Cube)
      26E-907  avionics bay film heater (lining)
    26E-950  launch and ground interfaces
  77 drawings (level 0: 1, level 1: 12, details: 64)

========================================================================================
2. PROCESS PER PART — wet layup in female moulds, vacuum bag, stepped post-cure
========================================================================================
  laminae from lam: twill 0.352 kg/m^2 per cured ply (200 g/m^2 dry, t 0.247 mm), UD 0.352
      kg/m^2; core 52 kg/m^3 PMI
  dwg      part                                   ply m2 core m2 bag m2     kg     h wet min
  26E-111  wing shells, upper + lower, L + R (cap  21.95    9.64   9.64  9.725  15.8      63
  26E-113  spar webs, front + rear, L + R           4.65    0.00   2.33  1.635   4.3      35
  26E-114  ribs (18), cut from flat sandwich        1.93    0.97   0.97  1.024   3.2      23
  26E-116  root fitting pads, wing + pod side (8)   3.05    0.00   0.13  1.072   2.9      23
  26E-117  mast-gimbal hardpoints (2)               0.77    0.00   0.19  0.270   2.2       6
  26E-211  pod shell halves, L + R                  7.88    1.97   1.97  3.576   5.8      38
  26E-212  pod ring frames (5)                      0.52    0.00   0.26  0.182   2.2       4
  26E-213  gimbal/pack bulkhead                     0.15    0.04   0.04  0.078   2.0       2
  26E-414  pusher/motor bulkhead                    0.15    0.04   0.04  0.111   2.0       2
  26E-215  wing carry-through (caps, web, 2 frame   2.19    0.00   0.55  0.769   2.8      16
  26E-216  shoe hardpoint + cut-out doublers        0.21    0.00   0.11  0.075   2.0       2
  26E-217  pack keel beams (2) + floor              0.53    0.06   0.10  0.213   2.2       5
  26E-311  h-tail + elevator shells                 2.54    1.27   1.27  1.793   3.6      15
  26E-312  fins + rudders (2)                       2.46    1.23   1.23  1.737   3.6      15
  26E-313  boom sockets + tail posts (2 + 2)        0.76    0.00   0.19  0.268   2.2       6
  26E-511  pack enclosure (2-ply carbon + liner)    0.56    0.00   0.28  0.253   2.2       4
  TOTAL                                            50.32   15.22  19.28 22.781  59.3
  (wet min: minutes of layup on the wet resin per mould, the pot-life figure)
  moulds and notes:
    26E-111: wing shell moulds (4); sandwich per lam regions; UD caps wet-laid into the shell
    26E-113: web mandrels (2); C-section, +/-45 twill
    26E-114: glass table; flat panel, CNC or template cut
    26E-116: glass table; 24-ply QI, drilled in the root jig
    26E-117: glass table; pad + rib pair
    26E-211: pod half moulds (2); 2+2 twill / 4 mm PMI; loft's area, lam's areal mass
    26E-212: frame mandrel; C-section
    26E-213: glass table; 2+2 ply QI / 8 mm PMI
    26E-414: glass table; 2+2 ply QI / 5 mm PMI; install's part and mass (A-14), lam's layup for
        the ply area
    26E-215: carry-through jig; built in the pod jig
    26E-216: glass table; QI pads, bonded
    26E-217: keel mandrel + glass table; 485 mm beams (lam.KEEL_L), UD caps 2 plies, web 3
        plies, floor 2+2 / 5 mm
    26E-311: h-tail moulds (2); 1+1 / 1 mm
    26E-312: fin moulds (2), used twice; 1+1 / 1 mm
    26E-313: socket mandrel; QI sleeves
    26E-511: pack box mould (male); insulating liner inside, R-MFG-6

  CURE CYCLE A — laminate (the resin R-LAM-5 specifies):
    layup at 20-25 C, RH <= 60%; bag >= 80 kPa, leak-down <= 5 kPa / 5 min; 24 h under vacuum at
        room temperature
    stepped post-cure IN THE MOULD, ramp 10 K/h, each hold 5 K under the Tg the last produced
    (lam: a hold raises Tg to 20 K above itself -> 15 K steps from the RT-cured Tg of 55 C):
      50 C x 2 h  ->  65 C x 2 h  ->  80 C x 2 h  ->  95 C x 2 h  ->  100 C x 8 h
    cool 20 K/h to 40 C; oven time 26.8 h; the last hold is lam's stress-free 100 C
    mould: resin HDT >= 120 C (20 K over the hold) — R-MFG-1
  CURE CYCLE B — bonded assemblies (paste, lam's ADH):
    24 h RT in the jig, then 50 C x 2 h  ->  65 C x 2 h  ->  80 C x 2 h  ->  95 C x 8 h (24.0
        h), capped 5 K under the paste's 100 C Tg
  CURE CYCLE C — pack potting and heater bond: room temperature only; the cells never see more
      than 60 C
  CURE CYCLE D — booms: roll-wrapped prepreg tubes bought to R-LAM-10 (supplier's cure)

  pot life: the worst mould is laid wet in 63 min by 2 laminators against a 120 min pot life ->
      MET
  mould occupancy per aircraft (layup + 24 h RT + 26.8 h oven + demould):
    wing shell moulds (L/R x upper/lower)              53.2 h
    pod half moulds (L/R)                              52.9 h
    h-tail moulds (upper/lower)                        52.5 h
    fin moulds (L/R halves, one fin)                  104.2 h   <- the bottleneck
    pack enclosure box mould (male)                    52.7 h
  a 10-unit lot on one mould set: 43 days on fin moulds; a second set of those halves it

========================================================================================
3. TOOLING, JIGS, RIGS — non-recurring
========================================================================================
  mould construction: 10 mm tooling laminate at 1900 kg/m^3 + 40% backing = 26.6 kg/m^2; face =
      1.35 x part surface
  plug EUR 600-1,400/m^2 + mould EUR 300-700/m^2 (ASSUMED); life 50 pulls vs 20 for the lot
  group     item                                                   qty     kg   EUR lo   EUR hi
  mould     wing shell moulds, 3.25 m^2 each                         4    346   11,710   27,323
  mould     pod half moulds, 1.33 m^2 each                           2     71    2,395    5,588
  mould     h-tail moulds, 0.86 m^2 each                             2     46    1,544    3,604
  mould     fin moulds, 0.42 m^2 each                                2     22      748    1,744
  mould     pack enclosure box mould, 0.38 m^2 each                  1     10      342      798
  tool/jig  glass layup table 2.4 x 1.2 m (ribs, pads, bulkheads,    1    120      800    1,500
  tool/jig  web mandrels, aluminium C, tapered (front, rear)         2     24    1,200    3,000
  tool/jig  frame mandrel set (pod ring frames)                      1      8      500    1,200
  tool/jig  keel mandrel                                             1      6      400      900
  tool/jig  boom-socket / tail-post mandrel                          1      2      200      500
  tool/jig  wing assembly jig (handed saddles, root and tip gauges   1     90    2,500    6,000
  tool/jig  root-fitting drill jig (wing and pod halves drilled to   1     15    1,500    3,500
  tool/jig  tail incidence + boom alignment jig (the 0.1 deg tool)   1     70    3,000    7,000
  tool/jig  pod / carry-through assembly jig                         1     60    2,000    5,000
  tool/jig  drill jigs: catapult shoe, turret ring, motor bulkhead   3     12    1,800    4,500
  tool/jig  post-cure oven, interior >= 3.73 m, 100 C +/-3 K         1    400   12,000   30,000
  tool/jig  vacuum pump + manifold + gauges                          1     30    1,500    4,000
  pack line cell grader, 48 channels                                 1     25    2,000    8,000
  pack line DC-inverter spot welder + weld heads + pull tester       1     30    2,500    8,000
  pack line ESD workstation: mats, wrist straps, monitor, ionizer    1     20      800    2,000
  pack line battery fire cabinet, AVD extinguisher, sand trays       1    150    1,500    4,000
  pack line insulation tester (500 V) + hi-pot                       1      3      800    2,500
  pack line 12S pack cycler 30 A + blast screen                      1     15    1,500    4,000
  pack line thermal camera (weld and cycler watch)                   1      1      600    2,000
  test rig  whiffletree proof-load rig + load cells + tip transduc   1    250    3,000    8,000
  test rig  catapult-shoe pull rig                                   1     60      800    2,000
  test rig  three-point weighing scales (CG)                         3     24      600    1,500
  test rig  digital inclinometer, 0.01 deg resolution                1      0      300      800
  TOTAL                                                                  1910   58,538  148,956
  = EUR 58,538-148,956 (USD 66,541-169,319); mould faces 18.60 m^2, 495 kg of moulds

========================================================================================
4. SHOP OPERATIONS AND HOURS — first unit (T1)
========================================================================================
  rates (ASSUMED): cut 0.04 h/m^2 ply, lay 0.25 h/m^2 ply, core 0.30 h/m^2, bag 1.0 h + 0.15
      h/m^2,
  trim 0.20 h/m^2, mould prep 0.75 h/pull, inspection 10%
  operation                                                            h
  laminating: cut and kit plies                                      2.0
  laminating: wet layup                                             12.6
  laminating: core cut and fit                                       4.6
  laminating: bagging                                               18.9
  laminating: demould, trim, edge seal                               3.9
  laminating: mould preparation                                     12.0
  laminating: inspection                                             5.4
  wing close-out: webs, ribs, pads, shells (bond line)              25.1
  ailerons (2)                                                       6.0
  pod: halves, frames, bulkheads, keel, carry-through (bond line     5.2
  root fittings drilled and reamed in the jig                        3.0
  wing-body fillet, 1.95 m (loft)                                    1.9
  tail group in the incidence jig                                   10.0
  hatches (2)                                                        6.0
  paint, 14.88 m^2 external                                          6.0
  harness, 51.7 m of loom                                           10.3
  avionics tray                                                     10.0
  payload set                                                        8.0
  propulsion                                                         5.0
  recovery system: pack and install                                  6.0
  heater kit                                                         4.0
  final assembly and rigging                                         8.0
  pack assembly line (section 5)                                    22.1
  acceptance test, 61 lines x 0.5 h                                 30.5
  TOTAL, first unit                                                226.5
  unit 10 on a 85% curve: 132 h; lot average 161 h

========================================================================================
5. PACK ASSEMBLY LINE — 12S20P, 240 cells, 5,530 Wh nominal
========================================================================================
  cell: Si-anode 21700, 370 Wh/kg class (BASELINE, ASSUMED)
  hazard on the bench: one parallel group holds 461 Wh and shorts at 3,600 A (V_nom /
      (R_dc/20));
  the pack holds 5,530 Wh and shorts at 3,600 A (S cancels); bus max 50.4 V is inside ISO 6469-3
      class A (60 V DC)
  step                                                      labour h  elapsed h
  incoming: OCV, AC IR, visual, lot record                      2.10        2.1
      precaution: cells arrive and stay at <= 30% SoC; damaged can -> quarantine
  capacity grading on the channel bank                          2.10       30.0
      precaution: grader in a steel cabinet, smoke detector, unattended runs thermally monitored
  7-day rest, OCV re-read (self-discharge screen)               1.05      168.0
      precaution: reject if OCV drop > 10 mV
  sort into 12 groups of 20, capacity-matched                   1.00        1.0
      precaution: group sums within +/-0.5%
  cells into printed holders, polarity check                    1.20        1.2
      precaution: ESD-safe (IEC 61340-5-1) bench; insulated tools; covers on every open group
  spot-weld nickel (1920 spots)                                 3.20        3.2
      precaution: weld schedule qualified on pull coupons; can rise <= 10 K
  copper bridges + terminal leads                               2.00        2.0
      precaution: one group boundary open at a time; torque-marked
  BMS, balance leads, NTCs                                      3.00        3.0
      precaution: BMS handled ESD-protected; balance taps fused before connection
  heater film + NTC bonded on the block                         1.50        1.5
      precaution: film hi-pot before bonding
  liner, insulation, enclosure, potting                         3.00        3.0
      precaution: potting cures at room temperature only
  end-of-line: IR, balance, protection trips, capacity          2.00       11.0
      precaution: EOL on the cycler behind a blast screen
  TOTAL (elapsed is dominated by the 7-day screen)             22.15      226.0
  ESD: EPA per IEC 61340-5-1 — wrist-strap system <= 35 MOhm, worksurface <= 1 GOhm to ground;
      BMS in shielding bags
  THERMAL RUNAWAY: cells at <= 30% SoC until end-of-line (IATA PI 965 transport SoC);
    insulated tools (IEC 60900); one group boundary open at a time, the rest under covers; weld
    energy qualified on coupons, can rise <= 10 K; thermal camera on welding and cycling;
    damaged or out-of-screen cells to a steel quarantine drum with vermiculite; AVD extinguisher
    and sand at the bench; EOL cycling behind a blast screen; no unattended charge outside the
        cabinet.
  grading: capacity +/-2%, AC IR +10%, OCV +/-10 mV; groups matched to +/-0.5%; 8 NTCs on the
      block

========================================================================================
6. GD&T — datums A (pack-rail plane), B (symmetry), C (carry-through front face)
========================================================================================
  wing root fittings  4 x M8 holes, H 8.05 mm                 
                      position at MMC to A-B-C                dia 0.050 mm
                      -> floating fastener T = H - F on a 0.05 mm net fit: the bearing joint of
                          sd 4a
  wing root rib       chord line                              
                      angularity to A                         +/-0.10 deg (1.54 mm over the root
                          chord)
                      -> incidence 6.0 deg sets the pod attitude and the turret's nadir
  boom sockets        bore axis over 60 mm                    
                      angularity to A (pitch), jig-bonded     0.061 mm zone
                      -> one of 3 RSS contributors of +/-0.10 deg tail incidence
  tail posts / h-tail chord line, c 373 mm                    
                      profile to the incidence jig            0.38 mm over the chord
                      -> i_t -5.5 deg; 0.1 deg = 0.18 deg elevator trim
  turret ring         face on dia 210 mm                      
                      flatness / parallelism to A             0.05 mm / 1.83 mm
                      -> 0.5 deg tilt, calibrated to 0.03 deg residual (isr)
  turret ring         M4 bolt circle, H 4.05 mm               
                      position at MMC to A-B                  dia 0.025 mm
                      -> fixed fastener (threaded inserts)
  catapult shoe       4 x M8, H 8.05 mm                       
                      position at MMC to A-B-C                dia 0.050 mm
                      -> floating fastener, into lam's keel pad
  catapult shoe       guide axis                              
                      parallelism to B (yaw)                  +/-0.2 deg
                      -> 9 N side load on the rail at the limit 2567 N
  catapult shoe       station x                               
                      position to C                           +/-2 mm
                      -> 5.1 Nm of pitch on the rail per tolerance
  prop bulkhead       motor face, PCD 60 mm                   
                      perpendicularity to the thrust axis     0.26 mm zone (0.25 deg)
                      -> 0.70 N side thrust x 1.34 m = 0.94 Nm yaw at static
  prop bulkhead       4 x M5 on PCD, H 5.05 mm                
                      position at MMC to the thrust axis      dia 0.025 mm
                      -> fixed fastener (standoffs)
  tail incidence: d(delta_e)/d(i_t) = -1.82 deg/deg (sd.trim, mid CG, V_C): the brief's 0.1 deg
  costs 0.18 deg of elevator trim against a 13.7 deg reserve (DE_MAX x DE_RESERVE - worst trim
      3.77 deg). It is not an authority
  item; it is the trim drag and the first-flight trim prediction (FF-6, +/-2 deg) that it moves.

========================================================================================
7. STACK-UP — pack module across the pod at the corner height
========================================================================================
  section at x = 0.560 m (loft's pack station), z = +/-89.4 mm from the section centre;
  loft's inner mould line there is 206.8 mm wide (260.6 mm at mid-height)
  contributor                                  nominal mm  +/- mm  source
  cells, 8 x dia 21.1 mm                           168.80    0.00  pd.CELL_D; the holder pitch,
      not the can, sets the width
  holder webs, 8 x 1.5 mm                           12.00    0.20  pd.volume_closure() pitch
  insulation, 2 x 5.0 mm                            10.00    1.00  env adopted, via loft
  heater film, 2 x 0.3 mm                            0.60    0.06  ASSUMED, inside loft's
      enclosure allowance
  enclosure + liner, 2 x 2.7 mm                      5.40    0.54  loft PACK_ENCL_T less the
      film; lam's ply band
  module width                                     196.80
  pod inner width (wall +/-0.40, OML +/-0.30 a side)     206.80    1.40  loft + lam's ply band
  gap: nominal 10.00 mm (= 2 x loft's ITEM_CLEAR: loft drew the section on this module), worst
      case 6.80 mm, RSS 8.18 mm -> CLOSES
  against layer 1: pd.volume_closure() counts 8 columns (180.8 mm of cells) in 183.6 mm after
      13.0 mm a side;
  the module as built needs 13.0 mm a side outside the columns (196.8 mm module + 2 x 5.0 mm
      clearance) -> 8 columns fit (no column lost)

========================================================================================
8. BILL OF MATERIALS — mass, material, source, price band
========================================================================================
  dwg      item                                           kg   EUR lo   EUR hi  source
  -- airframe
  26E-100  wing pair, as laid (incl. flutter balance  16.073    1,274    2,310  MAKE — lam
  26E-200  pod: shell, frames, gimbal bulkhead, carry  4.927      448      811  MAKE — lam
  26E-218  wing-body fillet, r 30 mm, both sides       0.228       20       60  MAKE — loft
  26E-220  keel beams + floor under the pack (lam, in  0.213       20       35  MAKE — lam
  26E-221  pack rails, 2 x aluminium angle             0.079       40      100  MAKE/BUY — insta
  26E-222  straps + buckles                            0.060       25       70  MAKE/BUY — insta
  26E-223  hatch latches                               0.040       25       70  MAKE/BUY — insta
  26E-300  tail group: h-tail, fins, sockets, tail po  5.799      524    1,106  MAKE + BUY
  26E-950  catapult shoe (machined 7075)               0.250      150      400  MAKE
  26E-190  adhesive + paint (materials only; masses i  0.000      149      329  BUY
  26E-191  fasteners, inserts, hinges, bushings        0.000      150      400  BUY
           subtotal airframe                          27.668    2,825    5,691
  -- pack
  26E-501  cells, 240 + 5% spares, Si-anode 21700, 37 14.880    4,649   10,848  BUY — quote-only
  26E-502  cell holders, 4 printed plates              0.709      106      213  BUY
  26E-503  nickel collectors + copper bridges + leads  0.824       33       74  BUY + MAKE
  26E-504  BMS board + contactor + balance harness     0.160      250      600  BUY
  26E-511  enclosure, 2-ply carbon + insulating liner  0.253       40       97  MAKE
  26E-512  insulation at env's 5 mm                    0.049       20       60  BUY
  26E-513  heater film (env sizes the power)           0.084       80      250  BUY
  26E-514  potting, adhesive, fasteners                0.150       30       80  BUY
  26E-515  main connector, pack half                   0.015        5       12  BUY
           subtotal pack                              17.125    5,214   12,233
  -- propulsion
  26E-410  motor, R-PD-MOTOR outrunner (quote-only)    1.376      462    1,154  BUY/MAKE — insta
  26E-411  propeller, folding, 32 in                   0.129      150      400  BUY/MAKE — insta
  26E-412  mount plate + standoffs + bolts             0.101       80      200  BUY/MAKE — insta
  26E-414  motor bulkhead, sandwich                    0.111        7       12  BUY/MAKE — insta
  26E-415  ESC                                         0.200      150      400  BUY/MAKE — insta
  26E-416  ESC heatsink + ram duct                     0.167       60      150  BUY/MAKE — insta
           subtotal propulsion                         2.084      908    2,316
  -- payload
  26E-701  cooled-MWIR / EO turret, N6: 175 mm MWIR,   3.974   26,400   72,000  BUY — quote
  26E-702  Starlink Mini + mount + DC/DC               1.260      220      587  BUY
  26E-703  mast gimbals (2), three masts each, F.7A c  1.200    2,600    7,000  BUY/MAKE — F.7A
  26E-705  MANET radio, tier B8: Tier B (full power):  0.258    2,500    3,500  BUY — quote
  26E-704  dorsal dome mast                            0.300    1,500    5,000  BUY/MAKE
           subtotal payload                            6.992   33,220   88,087
  -- avionics
  26E-801  avionics: Jetson Orin Nano Super + carrier  0.772    1,300    2,300  BUY
  26E-802  harness loom, 51.7 m (sys, incl. AWG 4 pro  2.073      253      659  MAKE — sys
  26E-804  ground-power umbilical, aircraft side       0.030       40      120  MAKE — ops
  26E-803  servos (5, UAV industrial, 150 g, UAV indu  0.900      750    2,250  BUY — dyn
           subtotal avionics                           3.775    2,343    5,329
  -- recovery
  26E-600  canopy cloth (MIL-C-7020 Type I, 1.1 oz) i  2.881    1,200    3,000  MAKE/BUY — rec
  26E-601  suspension lines, 24 x MIL-C-5040 Type II   1.760        0        0  MAKE/BUY — rec
  26E-602  riser 1.0 m, MIL-W-4088 Type IV nylon webb  0.022        0        0  MAKE/BUY — rec
  26E-603  bridle legs 1.10 + 1.60 m, MIL-W-4088 Type  0.059        0        0  MAKE/BUY — rec
  26E-604  swivel                                      0.060       40      120  MAKE/BUY — rec
  26E-605  bridle attachment fittings (2)              0.080       40      120  MAKE/BUY — rec
  26E-606  reefing: 48 rings, 3 reefing lines, 6 cutt  0.441      530    1,320  MAKE/BUY — rec
  26E-607  pilot chute D_o 1.90 m + spring             0.355      150      400  MAKE/BUY — rec
  26E-608  deployment bag                              0.424       80      250  MAKE/BUY — rec
  26E-609  bay hatch, latch, release                   0.120       80      250  MAKE/BUY — rec
  26E-610  canopy release at touchdown + contact swit  0.060      100      300  MAKE/BUY — rec
  26E-611  sequencer, cutter firing circuit            0.050      150      400  MAKE/BUY — rec
  26E-612  airbag 0.45 x 0.60 x 0.63 m, blower, doors  0.896      500    1,500  MAKE/BUY — rec
  26E-613  nose crush block under the turret           0.080       30       90  MAKE/BUY — rec
           subtotal recovery                           7.289    2,900    7,750
  -- env kit
  26E-902  heated pitot probe less a bare probe        0.025      150      400  BUY — env
  26E-903  turret window heater                        0.020       50      150  BUY — env
  26E-904  turret base heater film                     0.030       50      150  BUY — env
  26E-905  heater controller, sensors, wiring          0.060      100      250  BUY — env
  26E-906  avionics bay foam box, 5 mm (Jetson + Cube  0.014       50      150  BUY — env
  26E-907  avionics bay film heater (lining)           0.022       50      150  BUY — env
           subtotal env kit                            0.172      450    1,250
           TOTAL (materials and bought parts)         65.106   47,861  122,656
  price basis by row:
    26E-100  T700 twill/UD, PMI core, epoxy ply area x ASSUMED rates
    26E-200  T700 twill, PMI core, epoxy    ply area x ASSUMED rates
    26E-218  microballoon/epoxy + carbon st ASSUMED
    26E-220  CFRP                           ply area x ASSUMED rates
    26E-221  Al / aramid / steel            ASSUMED
    26E-222  Al / aramid / steel            ASSUMED
    26E-223  Al / aramid / steel            ASSUMED
    26E-300  T700 twill, PMI, prepreg tubes ply area x rates + 2 tubes ASSUMED
    26E-950  Al 7075-T6                     ASSUMED
    26E-190  epoxy paste, 2K PU             kg / m^2 x ASSUMED
    26E-191  A4-70, Ti, Al                  ASSUMED (masses inside the rows)
    26E-501  Si-anode 21700                 3-7x the cited P45B price
    26E-502  PA-CF                          kg x ASSUMED
    26E-503  Ni 200, Cu                     kg x ASSUMED
    26E-504  PCBA                           ASSUMED
    26E-511  CFRP + polyimide               ply area x rates + liner ASSUMED
    26E-512  closed-cell foam               ASSUMED
    26E-513  polyimide film heater          ASSUMED
    26E-514  epoxy / PU                     ASSUMED
    26E-515  XT90-S class                   ASSUMED
    26E-410                                 QUOTE-ONLY: 1.5-3.0x the cited U11 II (irlock.com) +
        ASSUMED EU uplift
    26E-411                                 ASSUMED, folding CF + hub
    26E-412                                 ASSUMED, machined 6061 + A4 hardware
    26E-414                                 ply area x ASSUMED rates (part 26E-414)
    26E-415                                 ASSUMED, 12S 80 A FOC class
    26E-416                                 ASSUMED, machined + laminated duct
    26E-701  COTS turret                    CITED F.7E band x ASSUMED N6 uplift 1.2-1.8
    26E-702  COTS                           CITED + ASSUMED mount
    26E-703  rotating pods + receive suite  ASSUMED pods
    26E-705  COTS radio module              CITED radio price band (whitepaper)
    26E-704  radome + emitter               ASSUMED
    26E-801  COTS                           CITED Jetson (whitepaper EUR 400-600) + ASSUMED rest
    26E-802  PTFE/ETFE wire, connectors     m x ASSUMED + connectors
    26E-804  wire + connector               ASSUMED
    26E-803  COTS                           ASSUMED (R-ENV-5 class)
    26E-600  nylon / Al / pyro              ASSUMED
    26E-601  nylon / Al / pyro              in the canopy assembly price
    26E-602  nylon / Al / pyro              in the canopy assembly price
    26E-603  nylon / Al / pyro              in the canopy assembly price
    26E-604  nylon / Al / pyro              ASSUMED
    26E-605  nylon / Al / pyro              ASSUMED
    26E-606  nylon / Al / pyro              ASSUMED
    26E-607  nylon / Al / pyro              ASSUMED
    26E-608  nylon / Al / pyro              ASSUMED
    26E-609  nylon / Al / pyro              ASSUMED
    26E-610  nylon / Al / pyro              ASSUMED
    26E-611  nylon / Al / pyro              ASSUMED
    26E-612  nylon / Al / pyro              ASSUMED
    26E-613  nylon / Al / pyro              ASSUMED
    26E-902                                 ASSUMED
    26E-903                                 ASSUMED
    26E-904                                 ASSUMED
    26E-905                                 ASSUMED
    26E-906                                 ASSUMED
    26E-907                                 ASSUMED
  cited prices: P45B USD 6.99/cell (18650batterystore.com), U11 II USD 349.90 (irlock.com),
      Starlink Mini EUR 200-230 (spacelink-systems.com, 2026-03-16) /
  USD 599 (TechCrunch, 2024-06-20), F.7E gimbal EUR 22,000-40,000; the Si-anode cell at EUR
      18-43 each is ASSUMED (3-7x the P45B): quote-only
  QUOTE-ONLY, priced as ASSUMED multiples of a cited part: the N6 turret EUR 26,400-72,000
      (1.2-1.8x the F.7E band), the R-PD-MOTOR motor EUR 462-1,154 (1.5-3.0x the U11 II)
  KIT (env, cold theatre): Starlink cold radome box 0.038 kg, EUR 40-120 — NOT in the baseline
      BOM (env.HEATER_ROW_KG excludes it; A-14)
  OPTION R-SYS-16 (sys): servo power at 24 V to a local regulator at each of the 5 servos: loom
      2.073 kg (+0.000 kg) for EUR 125-350 of regulators; BOM 65.11 kg. NOT in the BOM
  until sys adopts it; at that mass the mission needs 4,560 Wh (+0 Wh).

  MASS AGAINST LAYER 1 — every pd.MASS_ITEMS row and what the BOM carries for it
  pd.MASS_ITEMS row                               layer 1      BOM    delta  source
  wing structure incl. ailerons                    16.073   16.073   +0.000  lam
  fuselage pod                                      5.155    5.155   +0.000  lam less its motor
      bulkhead + loft's area + loft's fillet
  tail booms + empennage                            5.799    5.799   +0.000  lam
  motor + ESC + propeller + mount                   2.086    2.084   -0.002  install items
      (prop's motor + prop, bulkhead)
  battery pack, as built                           17.125   17.125   +0.000  install + env foam
  pack mounting + crash retention                   0.392    0.392   -0.000
      install.PACK_STRUCT_MASS: lam keel + install rails/straps/latches
  gimbal (cooled-MWIR zoom, or salvage fit)         3.974    3.974   -0.000  isr N6 build-up
  Starlink Mini + mount                             1.260    1.260   +0.000  layer 1 (not
      replaced)
  mast gimbals (2)                                  1.200    1.200   +0.000  layer 1 (not
      replaced)
  dorsal dome mast                                  0.300    0.300   +0.000  layer 1 (not
      replaced)
  avionics (Jetson, FC, GNSS, air data, ID set,     1.030    1.030   +0.000  layer 1 (not
      replaced)
  harness                                           2.103    2.103   +0.000  sys loom + ops
      umbilical
  servos + linkages                                 0.900    0.900   +0.000  dyn
  recovery system (canopy, bag, airbag)             7.261    7.289   +0.029  rec
  catapult shoe                                     0.250    0.250   +0.000  layer 1 (not
      replaced)
  heaters (pitot, gimbal hold)                      0.172    0.172   +0.000  env kit
  TOTAL                                            65.079   65.106   +0.027  kg
  the BOM rows sum to 65.1056 kg = the composed statement to 0.0000 g (tolerance 0.0010 g,
      asserted)
  EXPLANATION: layer 1 now carries the v1 build-ups as snapshots, so the BOM's +0.03 kg (+0.0%)
  on it is how far the re-run build-ups have moved on THIS aircraft. Rows that moved by more
  than 5% of themselves: none. Against the ply-built statement (layer 1 with lam's rows, 64.80
  kg) the BOM is +0.31 kg. It is a statement of what the parts weigh, not a converged aircraft:
  a heavier aircraft needs more pack, which pd and `mass` compute (R-MFG-8, section 12).

========================================================================================
9. UNIT COST AGAINST THE F.7E'S EUR 25,000-45,000
========================================================================================
  labour EUR 55-85/h (ASSUMED); bought/material from section 8
  group                  bought lo bought hi  hours     T1 lo     T1 hi
  airframe                   2,825     5,691  126.3     9,771    16,425
  pack                       5,214    12,233   24.4     6,554    14,304
  propulsion                   908     2,316    7.0     1,293     2,912
  payload                   33,220    88,087    8.0    33,660    88,767
  avionics                   2,343     5,329   20.3     3,463     7,058
  recovery                   2,900     7,750    6.0     3,230     8,260
  env kit                      450     1,250    4.0       670     1,590
  ATP + first-flight             0         0   30.5     1,678     2,592
  FIRST UNIT (T1)           47,861   122,656  226.5    60,318   141,908
  AIRFRAME (structure, materials + labour): EUR 9,771-16,425 (USD 11,107-18,670)
  PACK (240 Si-anode cells + module + line): EUR 6,554-14,304 (USD 7,450-16,259)
  PAYLOAD (gimbal, Starlink, masts, dome):     EUR 33,660-88,767 (USD 38,261-100,901)
  everything else (propulsion, avionics, recovery, heaters, ATP): EUR 10,334-22,413 (USD
      11,746-25,476)
  T1 = EUR 60,318-141,908 (USD 68,564-161,307): 1.3-5.7x the F.7E band; the payload alone is
      135%-197% of it

  11a. FIRST-UNIT COST BY MANET RADIO TIER AND OPTION (rev 5; aircraft NOT re-sized; EUR)
    A as designed (N6 turret, EU labour 55-85 EUR/h); B at Ukrainian labour 10-20 EUR/h
        (ASSUMED); C = B with a COTS 640x512 gimbal (6,158-8,000); D = relay-only, no turret (an
        upper bound: it is lighter).
    EUR thousands                 A                B                C                D
    A                 57.7 - 138.0     47.5 - 123.3     27.2 -  59.3     21.1 -  51.3
    B1                60.3 - 141.9     50.1 - 127.2     29.9 -  63.2     23.7 -  55.2
    B8                60.3 - 141.9     50.1 - 127.2     29.9 -  63.2     23.7 -  55.2
    Bp                60.3 - 141.9     50.1 - 127.2     29.9 -  63.2     23.7 -  55.2
    Parts set the price: labour at Ukrainian rates saves 10,192-14,722 EUR on 226 h; the N6
        turret is 26,400-72,000. The radio tier moves a unit by at most 3,887 EUR at the top of
        the band.
    ATTRITION, EUR per station-day = 18 sorties x loss rate per sortie x unit cost (loss rate
        ASSUMED sweep; the operator's figure is owed):
    EUR thousands                   2%                  5%                 10%
    A/A                   20.8 -  49.7         51.9 - 124.2        103.8 - 248.4
    A/D                    7.6 -  18.5         19.0 -  46.2         38.0 -  92.3
    B1/A                  21.7 -  51.1         54.3 - 127.7        108.6 - 255.4
    B1/D                   8.5 -  19.9         21.4 -  49.7         42.7 -  99.3
    B8/A                  21.7 -  51.1         54.3 - 127.7        108.6 - 255.4
    B8/D                   8.5 -  19.9         21.4 -  49.7         42.7 -  99.3
    Bp/A                  21.7 -  51.1         54.3 - 127.7        108.6 - 255.4
    Bp/D                   8.5 -  19.9         21.4 -  49.7         42.7 -  99.3

  RECURRING, 10-unit lot: labour on a 85% Wright curve (lot-average factor 0.712), bought parts
      on 95% (0.895)
    unit 10: EUR 47,623-114,661 (USD 54,133-130,335);  lot average EUR 51,722-123,532 (USD
        58,792-140,419)
  NON-RECURRING:
    tooling, jigs, pack line, rigs (section 3)  EUR 58,538-148,956 (USD 66,541-169,319)
    lam coupon programme, 426 specimens (R-LAM-15)                 25,560-63,900
    recovery drop tests: reefed canopy + airbag (R-REC-1, R-REC-    8,000-25,000
    cold chamber, 5 days, soak and warm-up (R-ENV-2, ATP-23)        3,000-7,500
    GVT, first article (R-FLUT-GVT-1)                               3,000-10,000
    Si-anode cell bench qualification, 20 cells at -20/+5/+25 C     5,000-15,000
    drawings, 77 x 12-20 h        EUR 50,820-130,900 (USD 57,767-148,794)
    NRE total EUR 153,918-401,256 (USD 174,959-456,108)
  LOT OF 10: recurring EUR 517,217-1,235,324 (USD 587,920-1,404,193) + NRE = EUR
      671,135-1,636,580 (USD 762,879-1,860,301)
    per aircraft with NRE amortised over the lot: EUR 67,114-163,658 (USD 76,288-186,030)
  the F.7E claim DOES NOT HOLD: even the lot-average LOW end (EUR 51,722) is above its top (EUR
      45,000)

========================================================================================
10. ACCEPTANCE TEST PROCEDURE — 61 lines, every one with a number it fails against
========================================================================================
  id      item                                               lower     upper unit   
  ATP-1   aircraft mass, full set, pack fitted               61.85     68.36 kg
            method: 3-point scales; basis: this BOM +/-5% (R-LAM-14 band)
  ATP-2   aircraft mass, pack removed                        45.58     50.38 kg
            method: 3-point scales; basis: this BOM less the pack module
  ATP-3   CG, full set (x/MAC)                               0.128     0.378 MAC
            method: 3-point scales, datum C; basis: static margin 0.05-0.30 on x_np 0.428
                (pd.cg_envelope, sd)
  ATP-4   CG, salvage gimbal, no Starlink, masts off (x/     0.128     0.378 MAC
            method: 3-point scales; basis: the lightest fit in pd.cg_cases()
  ATP-5   wing proof +4.50 g: applied root moment, one w     1,565     1,629 N m
            method: whiffletree, Schrenk; basis: sd.spanwise_loads, held 3 s
  ATP-6   tip deflection at +4.50 g                          82.87       139 mm
            method: tip transducer; basis: flutter's band about 108 mm on this wing
                (R-FLUT-PROOF)
  ATP-7   permanent tip set after unloading                      -      2.78 mm
            method: tip transducer; basis: 2% of the band top
  ATP-8   tip deflection at -2.28 g                         -70.56    -42.07 mm
            method: inverted whiffletree; basis: flutter's box at the negative limit
  ATP-9   GVT: wing first bending                            6.112     7.471 Hz
            method: shaker, soft supports; basis: flutter F1_BEND, GVT_TOL (R-FLUT-GVT-1)
  ATP-10  GVT: tail heave on the booms                       4.538     5.546 Hz
            method: shaker; basis: flutter F_TAIL_HEAVE
  ATP-11  catapult shoe pull, proof at limit                 3,758     3,834 N
            method: pull rig, held 3 s; basis: max(pd launch g, ops peak at the corner) x 65.11
                kg (the heavier of MTOW and the BOM)
  ATP-12  catapult shoe permanent set                            -       0.1 mm
            method: dial gauge; basis: ASSUMED
  ATP-50  root lug (fitting pad) cured thickness, each p     5.578     6.519 mm
            method: micrometer at 4 points; basis: lam t_req 5.58 mm (ETW soak, fitting factor)
                to lam ROOT_FIT_T 5.93 mm + the ply band
  ATP-13  tail incidence, each boom                           -5.6      -5.4 deg
            method: inclinometer on the jig datum; basis: sd.I_TAIL_DEG +/- the GD&T tolerance
  ATP-14  wing incidence, L and R root                         5.9       6.1 deg
            method: inclinometer to datum A; basis: pd.INCIDENCE
  ATP-15  wing incidence, L-R difference                         -      0.05 deg
            method: inclinometer; basis: ASSUMED half band
  ATP-16  aileron throw, each direction                         19        21 deg
            method: protractor at the hinge; basis: sd.DA_MAX
  ATP-17  elevator throw, each direction                        24        26 deg
            method: protractor at the hinge; basis: sd.DE_MAX
  ATP-18  rudder throw, each direction                          24        26 deg
            method: protractor at the hinge; basis: sd.DR_MAX
  ATP-19  free play, every surface                               -      0.25 deg
            method: dial gauge at the trailing edge; basis: ASSUMED
  ATP-20  aileron balance mass, each                         262.3     289.9 g
            method: scale; basis: flutter M_BAL_AIL_EACH (R-FLUT-AIL-BAL)
  ATP-21  cell grading: capacity about the lot median           -2         2 %
            method: grader, 0.5 C; basis: ASSUMED
  ATP-22  pack usable energy, +25 C, 0.2 C to cut-off        4,560         - Wh
            method: pack cycler; basis: the 1.5 h mission at this BOM's 65.11 kg (A-42); nominal
                4,700 Wh leaves 140 Wh (+3.1%; +5.6 min on station)
  ATP-23  pack usable energy, -20 C soak, 0.2 C              3,290         - Wh
            method: chamber + cycler; basis: ASSUMED 70% of nominal; the heater-failure case
                (R-PD-CELL)
  ATP-24  insulation, pack +/- to airframe at 500 V DC           1         - MOhm
            method: megger; basis: max(ISO 6469-1 100 ohm/V, production 1 MOhm)
  ATP-25  series-group voltage spread after balance              -        20 mV
            method: BMS readout; basis: ASSUMED
  ATP-26  BMS over-current trip                              84.73       120 A
            method: load bank; basis: above the R-PD-MOTOR climb current (install I_MAX_A),
                below install's fuse
  ATP-27  pack module mass                                   16.27     17.98 kg
            method: scale; basis: install + env
  ATP-28  pack heater film resistance                        3.968      4.85 ohm
            method: 4-wire ohmmeter; basis: V_BUS_NOM^2 / env P_FILM_W 423 W
  ATP-29  pack heater set-point                                  3         7 C
            method: NTC + chamber; basis: env T_SET_PACK_C (R-PD-PACK-T)
  ATP-30  pitot heater power at bus voltage                  14.01         - W
            method: wattmeter; basis: env P_PITOT_ICING_W (R-ENV-10)
  ATP-31  pitot-static leak at 532 Pa                            -      5.32 Pa
            method: pressure hold, 1 min; basis: 1.5 x q at V_D
  ATP-32  indicated airspeed error, 3 points to V_D           -0.5       0.5 m/s
            method: reference manometer; basis: ASSUMED
  ATP-33  EO-to-MWIR boresight registration                      -     85.91 urad
            method: collimator target; basis: one MWIR IFOV at the N6's 175 mm
  ATP-34  turret-to-INS boresight residual after calibra         -      0.03 deg
            method: surveyed targets; basis: isr GEO_BORESIGHT
  ATP-35  turret ring tilt as installed                          -       0.5 deg
            method: inclinometer to datum A; basis: GD&T, the calibratable range
  ATP-36  Starlink sky view: highest obstruction elevati         -        40 deg
            method: inclinometer from the dish centre; basis: loft STARLINK_SKY_ELEV
  ATP-37  Starlink uplink throughput on the ground            11.2         - Mbit/s
            method: iperf to the GCS; basis: sys UPLINK_NEED_MBPS
  ATP-38  recovery pack mass                                 5.998     6.629 kg
            method: scale; basis: rec m_para
  ATP-39  packed canopy volume                                   -    -6.064 L
            method: displacement; basis: rec bay_volume() (R-REC-5)
  ATP-40a reefing cutter delay, stage 1 (2 cutters)           2.95      3.05 s
            method: firing on the bench; basis: rec DELAYS
  ATP-40b reefing cutter delay, stage 2 (2 cutters)           2.45      2.55 s
            method: firing on the bench; basis: rec DELAYS
  ATP-40c reefing cutter delay, stage 3 (2 cutters)           6.45      6.55 s
            method: firing on the bench; basis: rec DELAYS
  ATP-41  pilot-chute spring launch velocity                     8         - m/s
            method: high-speed video; basis: rec PILOT_SPRING_V
  ATP-42  airbag pre-fill time to rec's pressure                 -        10 s
            method: stopwatch + gauge; basis: rec P_PREFILL 500 Pa
  ATP-43  motor braked, prop folded after the recovery c         -       100 rpm
            method: tachometer; basis: within 2.0 s (R-INSTALL-1)
  ATP-44  propeller residual unbalance                           -     2.171 g mm
            method: balancing stand; basis: G6.3 at 3,567 rpm (R-INSTALL-3)
  ATP-45  pack swap, no tools                                    -       180 s
            method: stopwatch; basis: R-INSTALL-8
  ATP-46  static thrust, full power, SL-corrected            144.8         - N
            method: thrust stand; basis: prop, less its BEMT optimism
  ATP-47  GNSS C/N0 loss, every transmitter keyed                -         3 dB
            method: receiver log; basis: ASSUMED
  ATP-48  C2 packet loss at 100 m with 10 dB inserted            -         1 %
            method: range check; basis: sys FADE_MARGIN_DB
  ATP-49  magnetometer deviation, motor at cruise curren         -         5 deg
            method: compass swing; basis: ASSUMED
  FF-1    mean surface wind at launch                            -        10 m/s
            method: anemometer; basis: ops W_LAUNCH_MAX
  FF-2    mean crosswind at launch                               -     2.323 m/s
            method: anemometer; basis: ops (R-SD-XWIND)
  FF-3    pack temperature at launch                             5        45 C
            method: BMS; basis: env (R-ENV-8)
  FF-4    state of charge at launch                             95         - %
            method: BMS; basis: ASSUMED
  FF-5    climb gradient after release                           8         - %
            method: air data log; basis: pd CAT_CLIMB_GATE
  FF-6    cruise elevator trim                              -5.294    -1.294 deg
            method: servo log; basis: sd.trim at the full-set CG
  FF-7    station power at V_C                               1,163     1,574 W
            method: BMS power log; basis: pd.mission_energy at this BOM's mass (pd's 1368 W at
                MTOW)
  FF-8    recovery deployment height AGL                       270       310 m
            method: log; basis: rec H_DEPLOY_NOM
  FF-9    sink under canopy, design field                    4.279      5.23 m/s
            method: log; basis: rec V_SINK_DESIGN_FIELD
  ATP-22 at this BOM's mass (65.11 kg): the mission needs 4,560 Wh against a nominal 4,700 Wh ->
      PASSES;
  margin +140 Wh (+3.1%); on station 1.593 h against the 1.5 h requirement (+5.6 min; layer 1's
      chain; R-MFG-9).
  ATP-6 band 83-139 mm about 108 mm is flutter's on this wing; outside it the stiffness
      flutter's margin rests on is not the one built.

========================================================================================
11. REQUIREMENTS ISSUED, FINDINGS, UPSTREAM FINDING
========================================================================================
  R-MFG-1  TOOLING: every female mould in a tooling resin with HDT >= 120 C; parts post-cured IN
      the mould on the stepped cycle (5 holds to 100 C, 26.8 h in the oven); oven interior >=
      3.73 m, +/-3 K.
  R-MFG-2  PROCESS: layup 20-25 C, RH <= 60%; bag >= 80 kPa, leak <= 5 kPa in 5 min; wet time
      per mould <= pot life (worst 63 min vs 120 min, crew of 2).
  R-MFG-3  CELLS: 252 cells from one production lot; the supplier states capacity at -20 C and
      +5 C at 0.2 C; grading to ATP-21, self-discharge <= 10 mV / 7 d.
  R-MFG-4  PACK LINE: EPA to IEC 61340-5-1 (wrist <= 35 MOhm, surfaces <= 1 GOhm to ground);
      cells worked at <= 30% SoC; one group boundary open at a time — a bolted short across one
      group is 3,600 A.
  R-MFG-5  TAIL INCIDENCE: jig-bonded to +/-0.10 deg as 3 RSS contributors of +/-0.058 deg;
      verified on each boom (ATP-13).
  R-MFG-6  PACK ISOLATION: the carbon enclosure is conductive; an insulating liner is fitted and
      the pack isolation is >= 1 MOhm at 500 V (ATP-24).
  R-MFG-7  PRICE: the F.7E's EUR 25,000-45,000 is NOT MET: the canonical payload alone is EUR
      33,660-88,767; the F.7E pages shall carry the band of report section 9.
  R-MFG-8  FIRST ARTICLE WEIGHED against this BOM (65.11 kg +/-5%, ATP-1). Layer 1's 65.08 kg is
      +0.03 kg off it — inside that band; `mass` composes the statement and pd re-runs the fixed
      point on it.
  R-MFG-9  PACK ENERGY (ATP-22, re-set per A-42): >= 4,560 Wh usable at +25 C, the 1.5 h mission
      at the BOM's 65.11 kg. The 12S20P pack's nominal 4,700 Wh passes it (1.59 h on station).
  R-MFG-10 TIME STUDY on the first article: every shop rate of section 4 is ASSUMED; T1 226 h is
      the figure it replaces.
  R-MFG-11 ROOT FITTINGS drilled and reamed through wing and pod pads together in the jig:
      position dia 0.050 mm at MMC to A-B-C.
  R-MFG-12 BONDED ASSEMBLIES post-cured at <= 95 C (5 K under the paste's 100 C dry Tg), not on
      the laminate's 100 C cycle.
  R-MFG-13 STACK-UP: pack module <= 205.4 mm wide (the worst-case pod, zero clearance) at the
      corner height; measured on every pack (worst-case gap 6.8 mm).
  R-MFG-14 ROOT LUG: each fitting pad laid 24 plies QI to lam's 5.93 mm (sd's 4.0 mm fitting
      fails bearing with the fitting factor); cured thickness >= 5.58 mm on every pad (ATP-50).
  R-MFG-15 QUOTES before the lot is priced: the R-PD-MOTOR motor (priced EUR 462-1,154, 1.5-3.0x
      the U11), the N6 turret (EUR 26,400-72,000) and the Si-anode cell; all three are
      quote-only and together set most of the unit cost's spread.

  finding (sibling): fischer26e_lam.py `POD['rows'] pusher/motor bulkhead (A-14)`: lam 0.072 kg
      in the pod row -> install 0.111 kg
      one bulkhead exists; the BOM removes lam's from the pod and carries install's (v1 carried
          both)
  finding (sibling): fischer26e_lam.py `A_POD_WET (A-10)`: 2.002 m^2 -> 1.971 m^2 (loft's)
      lam lays the shell on a cited snapshot of loft's area; loft draws 1.971 m^2
          (LOFT_POD_WET_FRAC 0.8585, pod +0 mm on pd's). The BOM carries lam's areal mass on
          loft's area (-1.5%, -0.055 kg in the pod row); lam re-cites

========================================================================================
12. RE-BASELINE 2 CONVERGENCE — this file's figures against the snapshots layer 1 now carries
========================================================================================
  figure                           this file        pd    delta     tol  verdict
  BOM mass vs pd.MTOW, kg             65.106    65.079   +0.027   3.254  CONVERGED
  pack-wall allowance a side, mm      13.000    13.000   +0.000   0.500  CONVERGED
  mission energy at the mass, Wh       4,560     4,558       +2       -  pack 4,700 Wh holds it
  on station on pd pack, h              1.59      1.50    +0.09       -  meets the requirement
  the pod row, the largest mover: lam's pod 5.054 kg (shell 3.631 kg at 2+2 ply / 4 mm PMI on
  2.002 m^2) -0.072 motor bulkhead (install's) -0.055 loft's area +0.228 loft's fillet = 5.155
  kg against pd's 5.155 kg cited snapshot (+0.000).
  tolerances: mass = ATP-1's first-article band (5% of MTOW, lam WEIGH_TOL); allowance = one
      cut-foam tolerance a side (ASSUMED)
  rows that moved by more than that fraction of themselves (BOM - pd):
    none
  VERDICT: the BOM is inside the weigh-in band of layer 1's MTOW. The loop has closed.

  selfcheck: 172 assertions passed.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * Every shop rate of section 4 (cut, lay, core, bag, trim, prep, inspection, assembly hours)
      class figures for hand wet layup; a time study on the first article replaces them
          (R-MFG-10).
  * Cure: pot life 120 min, crew 2, 80 kPa bag, 24 h RT, 5 K under Tg per hold, 10 K/h ramp, 2 h
      / 8 h holds
      laminating-resin TDS class; the Tg rule's 20 K step is lam's POSTCURE_BELOW_TG_K.
  * Tooling: 10 mm tooling laminate, 1,900 kg/m^3, 40 % backing, face 1.35 x part, plug and
      mould EUR/m^2
      mould-shop class figures; the resin HDT requirement is derived (R-MFG-1).
  * Every fixed tool, jig, pack-line and rig price
      catalogue class, not quoted.
  * Si-anode cell at 3-7x the P45B price
      the cell is quote-only; no public price exists (R-PD-CELL).
  * Gimbal EUR 22-40k, Starlink EUR 200-527
      CITED (F.7E; spacelink-systems.com / TechCrunch).
  * rev 5: pods EUR 1,300-3,500 each without the radio
      ASSUMED; the old EUR 4,000-12,000 mast RF line is split into pods and the MANET radio
  * rev 5: MANET radio A EUR 80-200, B/B8/B+ EUR 2,500-3,500
      CITED fischer26-whitepaper class figures; B+ (SL5200) is quote-only
  * rev 5: Ukrainian labour EUR 10-20/h; COTS gimbal EUR 6,160-8,000; Orin Nano Super EUR
      400-600 + EUR 900-1,700 rest of the avionics
      labour/gimbal from handover 5, Jetson CITED whitepaper, rest ASSUMED
  * N6 turret at 1.2-1.8x the F.7E gimbal band; R-PD-MOTOR motor at 1.5-3.0x the cited U11 II
      (+25 % EU)
      both parts are quote-only (R-MFG-15); the multiples are placeholders a vendor quote
          replaces.
  * Servos EUR 150-450 each (dyn's class), R-SYS-16 regulators EUR 25-70, umbilical, fillet
      filler, prop
      class figures.
  * Fillet 1.0 h per metre; pack-only resize scales the module and its mounting linearly with
      cells
      shop class figure; the resize is a stated lower bound, the real one is pd's fixed point.
  * Convergence tolerances: ATP-1's weigh band on MTOW, one cut-foam tolerance on the wall
      allowance
      acceptance numbers written here.
  * Mast gimbals, dome, avionics, servos, recovery, heater-kit, ESC, prop price bands
      class figures; F.7A gives no prices for the masts and dome.
  * Labour EUR 55-85/h burdened; learning 85 % labour, 95 % bought
      an EU small-shop rate and a hand-layup-class curve; both are decisions to be replaced by a
          quote.
  * Qualification bands: coupons EUR 60-150 each, drop tests, chamber, GVT, cell bench; 12-20 h
      per drawing
      test-house and engineering class figures.
  * GD&T: 0.05 mm net fit, 0.5 deg turret tilt, 0.2 deg shoe yaw, 2 mm shoe station, 0.25 deg
      thrust line
      interface practice; the 0.1 deg incidence is the brief's, and its trim cost is computed.
  * Stack-up: holder +/-0.2 mm, foam +/-0.5 mm/face, film 0.3 mm, OML +/-0.3 mm/side
      process class figures; the wall band is lam's cured-ply band.
  * ATP acceptance bands marked ASSUMED (load +/-2 %, 2 % set, throws +/-1 deg, 0.25 deg free
      play, -20 C at 70 %, IR 1 MOhm, heater +/-10 %, IAS +/-0.5 m/s, RF, first-flight
      tolerances)
      written here as acceptance numbers; every other ATP number is imported from the module
          named.
  * Pack line: grading +/-2 % / +10 % IR / 10 mV, 5 h per channel cycle, 48 channels, 4 spots
      per end
      production practice for 21700 packs; the hazard figures are computed from the cell.

```
