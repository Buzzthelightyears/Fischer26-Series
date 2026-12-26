<a id="fischer26ele-mass"></a>
<!-- page: /chapters/fischer26ele-mass.html | slug: fischer26ele-mass -->

```yaml
id: "F.LE-MASS"
title: Fischer 26E-LE — Composed Mass Statement (adjudication of the layer-3 mass claims)
cluster: FISCHER26
source: /chapters/fischer26ele-mass.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-MASS"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7LE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Composed Mass Statement

*Source page:* `/chapters/fischer26ele-mass.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-MASS

*Summary:* Every layer-1 mass row split into owned parts, each part awarded to one claimant with a computed reason, the recovery re-converged, the forward-string closure re-run on the composed statement, the mission re-flown at the composed mass and CG with trim drag, and the dead mass each station can take. Computed by `fischer26ele_mass.py`; this page is generated from it. Siblings found: pay, prop, install, dyn, flutter, lam, loft, sys, env, rec, sig, stab, idn, msh; missing: none.

> **KEY TAKEAWAY:** Layer 1's 4 forward strings do not survive the composed statement: they weigh **63.657 kg**, +0.845 kg against the launcher ceiling (62.812 kg) and +2.084 kg against the 26E. The closure re-run, under the owner's selection rule (STRINGS_RULE 'station-time floor first', launcher-ceiling count (the floor cannot be held under the ceiling; owner to confirm)), steps to **3 forward strings** (12S21P, 4935 Wh; launcher-ceiling count: the station-time count fails the ceiling or CG gate, so the most strings the launcher accepts (the owner's station-time priority, followed as far as the ceiling allows)): MTOW **62.688 kg** (+1.276 kg on layer 1 as published (4 strings, 61.412 kg), of which -0.990 kg is the strings and +2.266 kg the build-ups), aft static margin **14.02%**, launcher margin +0.123 kg, and +1.116 kg against the 26E's 61.573 kg (R-mass-LE-4 NOT MET: owner-accepted deviation in exchange for the station-time floor). Station time with trim, booked on the racetrack hold (1.8 min for its turns; level flight 3.376 h, the orbit fallback 3.168 h), is **3.35 h** (F.7LE should carry this number), -266 s against the page's 3.42 h floor, so the aircraft has no growth reserve: the first gate to run out is (e) station-time floor at -0.5380 kg. The largest single finding is the harness: sys's computed runs replace pay's and install's claims once (+1.100 kg net). The D4 fill option (12S23P) weighs 64.625 kg composed, -1.813 kg to the ceiling: not flyable. The owner's ruling and the rejected 1-string mass-matched option are priced in section 4. TRL 2: nothing here has been weighed.

### 1. The delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| MTOW, kg (composed statement) | 61.611 | 62.688 | +1.077 | EW payload in, turret + Starlink out, 3 forward strings, every build-up substituted once |
| MTOW, kg (layer 1's statement) | 61.573 | 61.412 | -0.161 | layer 1 fitted 4 strings mass-matched; the composed aircraft fits 3 |
| forward strings fitted | 0.000 | 3.000 | +3.000 | R-LE-CG closure re-run on the composed statement |
| pack, Wh usable | 4,230.144 | 4,935.168 | +705.024 | 12S18P + 3 forward strings |
| payload group, kg | 5.234 | 4.736 | -0.498 | cooled gimbal + Starlink out; SDR core, LRUs, panel, payload runs in |
| harness incl. payload runs, kg | 2.121 | 3.671 | +1.550 | sys's added runs (1 claim) less the runs the swap removes |
| recovery system, kg | 7.059 | 7.008 | -0.051 | rec re-converged at the composed mass and CG |
| CG aft limit, % MAC | 36.219 | 28.623 | -7.596 | every pd.FITS fit; loft's as-packed stations |
| CG forward limit, % MAC | 23.740 | 25.650 | +1.910 | every pd.FITS fit |
| aft static margin, % MAC | 6.428 | 14.024 | +7.596 | against sd.X_NP 42.6 % MAC; gate 5 %, design 7 % |
| launcher margin at the corner, kg | 1.200 | 0.123 | -1.077 | pd.M_LAUNCH_CEILING less the composed mass |
| on station, h | 1.602 | 3.346 | +1.744 | the 26E's full chain (level flight) vs this one booked on the racetrack: EMCON-2 hotel, EW polar, trim drag, 2.5 km density, composed mass, the turns |
| growth: station-time gate, kg | 1.659 | -0.538 | -2.197 | 26E: its requirement; LE: the page's 3.42 h floor |
| growth: launcher / catapult gate, kg | 1.212 | 0.123 | -1.089 | 26E: ops rail; LE: pd.M_LAUNCH_CEILING |
| growth: airbag gate, kg | 15.289 | 8.157 | -7.133 | rec's bag as built, canopy frozen |

### 2. The adjudications

Each item is substituted once. The rejected claim is published, with its kilograms as its own module states them. The kg-rejected column sums to 16.708 kg. 6.372 kg of it is competing claims rejected across 7 contested items; the other 10.336 kg is in row 9 (forward pack module: rejected pd 3.4211, 3.4211 kg); row 11 (recovery system: rejected rec 6.9148 at its own mass, 6.9148 kg), excluded from the 6.372 kg because the figure replaced there is layer 1's or the same module's own earlier figure, not a competing module's claim.

| Item | Claimants | Adopted | Rejected | kg rejected | Reason |
|---|---|---|---|---:|---|
| SDR sink + ram duct | pay 0.3270 (class), install 0.1155 (sized) | install 0.1155 | pay 0.3270 | 0.3270 | install sizes the plate-fin sink on the tray's 38.7 W at the hot station and the 85 C case limit; pay's figure is 17.8 W at 60 W/kg (a class figure, its own words: `install` re-sizes). pay says so; the sized one stands |
| SDR tray plate | pay 0.1134 (1.5 mm Al plate), install 0.0393 (floor, PMI sandwich) | install floor 0.0393 (in the pack-mounting row) | pay plate 0.1134 | 0.1134 | one floor carries the SDR box and the forward module (sd.M_FWD_TRAY 4.27 kg hangs from the keel bulkhead); install sizes it on lam's allowables, pay's plate is geometry at 2700 kg/m^3 with no load case. pay's 0.0200 kg of box fasteners are kept. If the box needs its own heat-spreading plate the 0.1134 kg is the price |
| tray hangers | lam 0.0742 (laminate), install 0.1295 (6061-T6 tube) | lam 0.0742 | install 0.1295 | 0.1295 | lam sizes the hanger on the longer 0.250 m arm and closes at RF 1.07 (bend); install's tube is gauge-bound (MS +8.7, t floor 1.0 mm) so its mass is the gauge, not the load. One hanger per side exists |
| hanger doubler pads + adhesive | lam 0.0373, install 0.0225 | lam 0.0373 | install 0.0225 | 0.0225 | the pad is a laminate laid on lam's own bulkhead: lam sizes it for pull-through and bearing and adds the bond line; install's bearing-only pad is the same part |
| keel-bulkhead disc doubler | lam 0.0887 | lam 0.0887 | none | 0.0000 | the bare bulkhead fails at the tray's load (face RF 0.975 < 1), so the whole disc is doubled; install has no such item |
| floor, bolts, straps | install 0.1233 | install 0.1233 | none | 0.0000 | install's parts; lam builds no floor, bolts or straps |
| turret-well closure panel | lam 0.1134, loft 0.1986, pay 0.2432, pd 0.2500 | lam 0.1134 | loft 0.1986, pay 0.2432 | 0.4418 | lam lays the panel ply by ply and closes at RF 1.076; loft's and pay's are areal estimates (3.72 and 1.89 kg/m^2 on a skin loft draws at 0.0534 m^2) |
| harness delta: payload coax, feeds, CAN, interlocks, links | sys 1.9941 (15 runs, 35.0 m), pay 1.5737 (cables 1.4357 + connectors 0.1380, 10 runs), install 0.4132 (nose bus + tie), pd 0.4500 | sys 1.9941, with its credit -0.4438 | pay 1.5737, install 0.4132 | 1.9869 | CLAIMED ONCE. Like for like (the 9 sys runs pay also builds): sys 1.7712 kg against pay's 1.5737 kg (+0.197); sys also carries 6 runs pay lacks (0.2229 kg: Ethernet, FC link, BMS sense, shoe inhibit, belly C2, forward-module link) and credits the 9 runs the swap removes (-0.4438); pay credits none. install's bus is a subset of sys's power runs (same gauge rules, 0.4768 kg of feeds in sys; install itself says the delta row is `pay`/`sys`'s) |
| forward pack module | install 3.5449 (built), pd 3.4211 | install 3.5449 at P=4 | pd 3.4211 | 3.4211 | geometry: holders, collectors, box, foam, film, potting built part by part (+0.124 kg over layer 1's cell-fraction rule); scaled to the string count in `install_module` (section 4) |
| pod shell | 26E composed (lam + loft's fillet), loft 3.3510 (areal) | 26E composed 5.1602 | loft 3.3510 | 3.3510 | the 26E adjudicated this: lam lays the shell ply by ply, loft's pod is an areal figure at the floor gauge; the 26E's composed pod is inherited and loft's fillet stays |
| recovery system | rec 6.9148 at its own 61.30 kg, pd 6.9184 | rec 7.0076 RE-CONVERGED at 62.69 kg | rec 6.9148 at its own mass | 6.9148 | the canopy is sized by the mass it lowers: rec converged on 61.295 kg; the composed aircraft is +1.393 kg from that, and the three split rows move to rec's fixed point at the composed CG (2 outer passes) |
| mast-gimbal LRUs, DOM | pay 1.1857 + 0.3325, pd 1.5000 | pay 1.5182 | none | 0.0000 | pay builds the LRUs (build-up + 10%); lam's fuse adapters (0.0390), stab's base-stiffening plies (0.0927) and DOM doubler pads (0.0228) are additive parts, not in any pay or pd row |
| heater row | env 0.1088, pd 0.1350 | env 0.1088 | none | 0.0000 | env: pitot, window and controller kept, turret film removed, the SDR tray's film added (0.0238); install's module film is inside the forward module row, not here |
| servo row | dyn 0.8500, pd 0.8504 | dyn 0.8500 | none | 0.0000 | unchanged: the same five servos |
| identification set | none in pd (not a layer-1 row) | idn 0.1797 (new parts, avionics row) | none | 0.0000 | the fleet-wide beacon and the receive side: three radios, three whips, converters and 95 g of run; the handover's 100-150 g was not computed, this is; the shared set is adopted, a separate receive-only set would add 0.1143 |
| mesh node | none in pd (not a layer-1 row) | msh 0.4522 (new parts, avionics row) | none | 0.0000 | the Silvus MANET node the Fischer 26 family flies, its two whips and 114 g of run; the compact 258 g variant is booked, the 1134 g variant of the 2021 datasheet would make it 1.3282 |
| RX protection filters | pay 0.0160 | pay 0.0160 (new part, SDR-core row) | none | 0.0000 | pay's GNSS and C2 pre-filters and limiters are in no pay.PAYLOAD_ITEMS row and no pd row: PARENT-API FINDING 6 |

### 3. The composed statement at 3 strings

In this section "layer 1" means layer 1's rows at 3 strings (60.422 kg): pd.mass_items re-evaluated at the composed string count, not layer 1 as published (4 strings, 61.412 kg). The manufacturing page's "layer 1" is layer 1 as published (4 strings, 61.412 kg).

| Row | Layer 1 at 3 strings, kg | Layer 1 basis | Composed, kg | Δ kg | Owners |
|---|---:|---|---:|---:|---|
| wing structure incl. ailerons | 15.249 | 26E build-up (cited) | 15.249 | +0.001 | 26E:lam |
| fuselage pod | 5.163 | 26E build-up (cited) | 5.160 | -0.003 | 26E:lam, 26E:loft |
| tail booms + empennage | 5.525 | 26E build-up (cited) | 5.527 | +0.003 | 26E:lam |
| motor + ESC + propeller + mount | 2.300 | 26E build-up (cited) | 2.301 | +0.001 | 26E:prop, 26E:install |
| battery pack, as built | 15.395 | 26E build-up (cited) | 15.396 | +0.001 | 26E:install, 26E:env |
| mast gimbals (2) | 1.200 | 26E build-up (cited) | 1.317 | +0.117 | pay, lam, stab |
| dorsal dome mast | 0.300 | 26E build-up (cited) | 0.355 | +0.055 | pay, lam |
| avionics (Jetson, FC, GNSS, air data) | 0.450 | 26E layer-1 estimate | 1.082 | +0.632 | idn, msh |
| harness | 2.130 | 26E build-up (cited) | 1.677 | -0.453 | 26E:sys, 26E:ops, sys |
| servos + linkages | 0.850 | 26E build-up (cited) | 0.850 | -0.000 | dyn |
| catapult shoe | 0.250 | 26E layer-1 estimate | 0.250 | +0.000 | layer 1 stands |
| heaters (pitot, gimbal hold) | 0.135 | 26E build-up (cited) | 0.109 | -0.026 | env |
| pack mounting + crash retention | 0.442 | 26E build-up (cited) | 0.641 | +0.199 | 26E:install, install, lam |
| forward pack module (balance strings) | 2.566 | computed, cell-by-cell (cell ASSUMED) | 2.703 | +0.137 | install |
| EW SDR core + power conditioning | 0.850 | layer-1 estimate (this file) | 0.956 | +0.106 | pay, install |
| turret-well closure panel | 0.250 | layer-1 estimate (this file) | 0.113 | -0.137 | lam |
| cluster coax + CAN + PA feed (harness delta) | 0.450 | layer-1 estimate (this file) | 1.994 | +1.544 | sys |
| recovery system (canopy, bag, airbag) | 6.918 | 26E build-up (cited) | 7.008 | +0.089 | rec |

| Claimant | Δ kg against layer 1 at 3 strings |
|---|---:|
| 26E:lam | -0.1771 |
| 26E:loft | +0.1776 |
| 26E:prop | +0.0005 |
| 26E:install | +0.0019 |
| 26E:env | +0.0000 |
| pay | +0.1589 |
| lam | +0.0870 |
| stab | +0.0927 |
| idn | +0.1797 |
| msh | +0.4522 |
| 26E:sys | -0.0094 |
| 26E:ops | +0.0000 |
| sys | +1.1003 |
| dyn | -0.0004 |
| env | -0.0262 |
| install | +0.1392 |
| rec | +0.0892 |

### 4. The closure re-run on the composed statement

| Strings | Pack | MTOW, kg | Ceiling margin, kg | Usable, Wh | SM aft | Station, h | Marks |
|---:|---|---:|---:|---:|---:|---:|---|
| 0 | 12S18P | 59.512 | +3.300 | 4230 | 0.0693 | 3.139 |  |
| 1 | 12S19P | 60.751 | +2.060 | 4465 | 0.0994 | 3.210 | BAL, MATCH |
| 2 | 12S20P | 61.720 | +1.092 | 4700 | 0.1253 | 3.291 |  |
| 3 | 12S21P | 62.688 | +0.123 | 4935 | 0.1402 | 3.376 | CEIL, ADOPTED |
| 4 | 12S22P | 63.657 | -0.845 | 5170 | 0.1529 | 3.456 | TIME |
| 5 | 12S23P | 64.625 | -1.813 | 5405 | 0.1594 | 3.542 |  |
| 6 | 12S24P | 65.593 | -2.781 | 5640 | 0.1698 | 3.612 |  |
| 7 | 12S25P | 66.561 | -3.749 | 5875 | 0.1826 | 3.669 |  |

> **OWNER RULING 2026-10-06 (STRINGS_RULE 'station-time floor first'). The station-time count (4 strings, 63.657 kg, station time 3.456 h) is not adopted: it breaks the launcher ceiling by +0.845 kg. The package adopts the most strings the launcher accepts, the closest approach to the owner's priority; the owner confirms, or rules a different trade (a higher ceiling, less mass elsewhere, a lower floor). Adopted: 3 strings (12S21P, 4935 Wh), 62.688 kg: launcher ceiling +0.123 kg, station time 3.346 h (-266 s against the 3.42 h floor; R-mass-LE-5 NOT MET), station-time gate -0.538 kg (R-mass-LE-9 NOT MET), aft SM 0.1402; R-mass-LE-4 is NOT MET by owner-accepted deviation: +1.116 kg over the 26E's 61.573 kg, so the 26E's qualified load cases must be re-qualified at 62.688 kg. REJECTED: the mass-matched 1 strings (12S19P, 4465 Wh), 60.751 kg (-0.821 kg against the 26E, ceiling +2.060 kg): station time 3.210 h (level chain), 754 s short of the floor (R-mass-LE-5 would be NOT MET), station-time gate -2.574 kg, aft SM 0.0994.**

**Convergence loop** at 3 strings (composed mass feeds the recovery, the recovery feeds the mass):

| Pass | Airframe less recovery, kg | Recovery, kg | MTOW, kg | CG x, m |
|---:|---:|---:|---:|---:|
| 1 | 55.680926 | 7.007403 | 62.688329 | 1.48487 |
| 2 | 55.680926 | 7.007567 | 62.688493 | 1.48487 |
| 3 | 55.680926 | 7.007567 | 62.688493 | 1.48487 |

### 5. The mission at the composed mass

| Chain | Layer 1 aircraft, h | Composed, h | Pack power, kW | Hotel, W | Trim dCD | What is added |
|---|---:|---:|---:|---:|---:|---|
| L1 | 3.9238 | 3.6117 | 1.086 | 124.5 | 0.00000 | layer 1: pd.mission, pd eta, pd hotel |
| ETA | 3.9508 | 3.6366 | 1.078 | 124.5 | 0.00000 | + prop's eta (prop.mission_at), pd hotel |
| HOTEL | 3.8214 | 3.5200 | 1.112 | 158.1 | 0.00000 | + sys's hotel (sys.HOTEL_SYS_W) |
| FULL | 3.8048 | 3.5008 | 1.117 | 158.1 | 0.00000 | + prop's BEMT/motor/ESC/pack chain, pack resistance of this dP, no trim |
| TRIM | 3.6345 | 3.3763 | 1.158 | 158.1 | 0.00195 | FULL + sd's trim drag recomputed at this mass and CG |

On station **3.3462 h** with trim, booked on the racetrack hold pattern (section 5b: legs 1,817 m along the wind in the 2,000 m band, 20 deg turns, 13.7% of the lap turning at 1234 W; lap mean 1168 W). In level flight the same chain gives 3.3763 h (1.8 min for the turns; revision 4's figure), 3.5008 h without trim (-7.5 min). On the fallback orbit throughout: 3.1681 h (12.5 min). The string count and the growth gate (e) are on the level chain, as in revision 4.

### 6. Growth gates

| Gate | Dead mass, kg | Where |
|---|---:|---|
| (e) station-time floor | -0.538 | any station |
| (c) launcher ceiling | +0.123 | any station |
| (a) aft gate + design margin | +1.565 | tail (tail-boom row station) |
| (a) aft gate + design margin | +2.522 | pay: DOM LRU (adjudicated) |
| (b) forward limit | +4.070 | nose (pd.X_BALLAST) |
| (b) forward limit | +4.566 | pay: SDR core: SoM + carrier |
| (b) forward limit | +4.664 | pay: turret-well closure panel |
| (b) forward limit | +6.622 | pack (as-packed pack row) |
| (d) airbag stroke | +8.157 | any station |
| (b) forward limit | +11.259 | pay: coax + CAN + feed harness delta (cables) |
| (a) aft gate + design margin | +40.000 | pay: SDR core: SoM + carrier |
| (b) forward limit | +40.000 | pay: mast-gimbal LRU, left (adjudicated) |

| pay item | pay kg | Station, m | NTE, kg | First gate |
|---|---:|---:|---:|---|
| SDR core: SoM + carrier | 0.064 | 0.195 | -0.538 | (e) station-time floor |
| SDR core: C2 chain | 0.076 | 0.195 | -0.538 | (e) station-time floor |
| SDR core: power conditioning | 0.222 | 0.195 | -0.538 | (e) station-time floor |
| SDR core: heatsink + duct | 0.327 | 0.195 | -0.538 | (e) station-time floor |
| SDR core: enclosure + tray plate | 0.576 | 0.195 | -0.538 | (e) station-time floor |
| mast-gimbal LRU, left (adjudicated) | 0.593 | 1.574 | -0.538 | (e) station-time floor |
| mast-gimbal LRU, right (adjudicated) | 0.593 | 1.574 | -0.538 | (e) station-time floor |
| DOM LRU (adjudicated) | 0.332 | 2.692 | -0.538 | (e) station-time floor |
| turret-well closure panel | 0.243 | 0.220 | -0.538 | (e) station-time floor |
| coax + CAN + feed harness delta (cables) | 1.436 | 0.903 | -0.538 | (e) station-time floor |
| payload connectors | 0.138 | 0.903 | -0.538 | (e) station-time floor |

### 7. The D4 fill option repriced

| Option | Strings | MTOW, kg | Ceiling margin, kg | Usable, Wh | Station, h | SM aft | Chain |
|---|---:|---:|---:|---:|---:|---:|---|
| layer 1, as published | 4 | 61.412 | +1.400 | 5170 | 3.924 | 0.1641 | pd.mission, pd hotel, no trim |
| layer 1 D4 fill (12S23P) | 5 | 62.402 | +0.410 | 5405 | 4.032 | 0.1885 | pd.mission, pd hotel, no trim |
| composed, CG-closing strings = 26E mass-match (rejected) | 1 | 60.751 | +2.060 | 4465 | 3.210 | 0.0994 | full chain, sys hotel, trim |
| composed, ADOPTED (ceiling count) = ceiling fill | 3 | 62.688 | +0.123 | 4935 | 3.376 | 0.1402 | full chain, sys hotel, trim |
| composed, layer 1's string count | 4 | 63.657 | -0.845 | 5170 | 3.456 | 0.1529 | full chain, sys hotel, trim |
| composed, D4 fill (12S23P) | 5 | 64.625 | -1.813 | 5405 | 3.542 | 0.1594 | full chain, sys hotel, trim |

### 8. Findings for the design report

1. CLOSED. Every layer-1 row is claimed once (71 parts, 67 substituted); the zero-substitution sweep reproduces pd.cg_cases and pd.cg_envelope exactly (error 0.0e+00).
2. THE AIRCRAFT CHANGES. Composed MTOW 62.688 kg with 3 forward strings (12S21P, 4935 Wh): +1.276 kg against layer 1, of which -0.990 kg is 1 fewer string and +2.266 kg is the build-ups.
3. The build-ups: sys +1.100, pay +0.159, install +0.139, lam +0.087, rec +0.089, env -0.026, dyn -0.0004 kg; the 26E's own revisions -0.006 kg.
4. At layer 1's 4 strings the composed aircraft weighs 63.657 kg: +0.845 kg over the launcher's ceiling (62.812) and +2.084 kg over the 26E. The closure steps down to 3 strings by STRINGS_RULE 'station-time floor first': launcher-ceiling count: the station-time count fails the ceiling or CG gate, so the most strings the launcher accepts (the owner's station-time priority, followed as far as the ceiling allows); 62.688 kg, +1.116 kg against the 26E's 61.573 kg (R-mass-LE-4 NOT MET, owner-accepted deviation).
5. CG: 1 string closes the 7% design margin (aft SM 0.099); 3 give 0.140 aft and 0.170 forward (gate 0.30). Loft's 20 mm keel shift is needed at 3.
6. STATION TIME: 3.3462 h with trim, booked on the racetrack (3.3763 h in level flight, 1.8 min for the turns; 3.168 h if the whole station were the 20 deg orbit, 12.5 min; 3.501 h level without trim; layer 1 chain 3.612 h) against the page's 3.42 h: short by 266 s. F.7LE should carry 3.35 h (trimmed, racetrack, 3 strings, ISA, clear air, 158 W hotel); fleet 5 airframes.
7. The next string buys +0.080 h (level chain against level chain) and costs +0.968 kg (-0.845 kg to the ceiling): the adopted 3 strings are already the ceiling-limited count (0.123 kg under the ceiling). 5 strings (D4) are +1.813 kg over the ceiling.
8. GROWTH: the first gate to run out is (e) station-time floor: -0.5380 kg at every station (the aircraft sits on the page's floor). Next, in order: (c) launcher ceiling +0.12 kg (any station); (a) aft gate + design margin +1.56 kg (tail (tail-boom row station)); (a) aft gate + design margin +2.52 kg (pay: DOM LRU (adjudicated)). The airbag holds +8.2 kg. One kg of growth costs 1.071 kg if the recovery is re-sized (slope 0.071).
9. HARNESS (adjudicated pay vs sys): sys's 9 like-for-like runs weigh 1.771 kg against pay's 1.574; sys adds 6 runs pay lacks (0.223 kg) and credits 0.444 kg. One claim, sys's: 6.372 kg of competing claims rejected across 7 contested items.
10. BASIS: of the composed 62.69 kg, 59.33 kg is CALCULATED, 3.36 kg ESTIMATED (layer 1: 15.96 / 2.51); the first-article weighing band is +/-5% = +/-3.13 kg.

| Upstream finding | Text |
|---|---|
| pd.DP_NOSE / pd.MTOW | layer 1 fits 4 forward strings at 61.412 kg, mass-matched to the 26E (61.573 kg). On the composed statement 4 strings weigh 63.657 kg: +2.084 kg against the 26E and +0.845 kg against pd.M_LAUNCH_CEILING (62.812). The mass-match does not survive at 4; the most strings mass-matched to the 26E are 1 (60.751 kg). Adopted: 3 strings (62.688 kg), launcher-ceiling count: the station-time count fails the ceiling or CG gate, so the most strings the launcher accepts (the owner's station-time priority, followed as far as the ceiling allows). |
| pd.M_HARNESS_DELTA | 0.450 kg ASSUMED (6 coax runs); sys builds 1.994 kg of runs and credits 0.444 kg the swap removes: the row is +1.544 kg, the harness net +1.100 kg against layer 1's two rows. The one largest mass finding of the derivative. |
| pd.M_SDR_CORE | 0.850 kg ASSUMED; adopted 0.956 kg: pay's converters, enclosure and C2 chain (1.265 kg as pay states it) less pay's class heatsink and plate (install's sized sink and floor stand). |
| pd.M_WELL_CLOSURE | 0.250 kg ASSUMED; lam's ply-by-ply panel is 0.1134 kg (closes, RF 1.08). |
| sd.M_FWD_TRAY | layer 2 loads the tray with 4.271 kg (4 strings + 0.85 kg core). At 3 strings the tray hangs 3.659 kg: R-SD-LE-5's case is conservative by 0.61 kg, and lam/install sized on it. |
| sd.CD_TRIM_CRUISE | 0.00249 at layer 1's state; recomputed with sd.trim_drag at the composed mass and CG: 0.00195 (-0.00054). |
| pd.T_ONSTATION | 3.924 h (layer 1's chain, 4 strings, level) becomes 3.376 h with trim at 3 strings (3.501 h without) and 3.346 h booked on the racetrack: fewer strings (4935 Wh against 5170), sys's hotel 158.1 W against 124.5 W, the trim, the turns. |
| pd.DP_FILL (D4, 12S23P) | 64.625 kg composed: +1.813 kg against the launcher's ceiling. The D4 fill is not flyable at the hot-and-high corner; the ceiling-limited fill is 3 strings. |

| Parent-API finding | Text |
|---|---|
| mass26e._parts_for_row | private, and bound to the 26E's pd (its row names, pd26e.* constants). It is reused for the wing, pod, tail, motor, pack, mounting and harness-loom rows because layer 1 keeps those rows by name; every other row is decomposed here. |
| rec._outer_loop | module-private and binds M_AIRFRAME_LESS_REC at import, so the composed mass cannot be fed to it. `solve_rec` replicates the loop on rec's public functions with the airframe mass as an argument; at rec's own inputs it returns rec.M_REC. |
| install.NOSE_MODULE_MASS | built at a module-level P_NOSE = 4: no string-count parameter. `install_module` scales per-string rows with the strings and the skin rows with the box (W = strings x pitch); at P_NOSE it equals install's figure exactly. |
| loft.evaluate | returns no layout for dP = 0 or when the well cannot hold the tray (lay is None); dP = 0 uses loft.layout_l1(). Its minimum-shift search is repeated here per string count (cached). |
| rec26e.size_vent | its default g_target is the 26E's GIMBAL_G_LAND, bound at definition; the airbag gate passes sd.PACK_G_LAND. |
| pay.PAYLOAD_ITEMS | pay.M_RX_PROTECTION (0.016 kg) is in no PAYLOAD_ITEMS row and no pd row; composed here as a new part. |
| pd.fleet_rotation | reads layer 1's MISSION globals (climb time), so it cannot be called at another mass; `fleet` repeats its construction on the composed mission and reproduces pd.FLEET at layer 1's inputs. |
| sd.CD_TRIM_CRUISE | a constant at layer 1's state; sd.trim_drag is parameterised and is called at the composed state. |
| prop.shaft_power_available_le | ignores the mass it is passed (documented by prop): the composed climb uses the same WOT table. |

### 9. Requirements issued (R-mass-LE-n)

| Id | Requirement | Acceptance | Value | Status |
|---|---|---|---|---|
| **R-mass-LE-1** | Composed MTOW at or under the launcher's ceiling at the hot-and-high corner | MTOW <= 62.812 kg | 62.688 kg, margin +0.123 kg | MET |
| **R-mass-LE-2** | Aft static margin on every pd.FITS fit at gate + design margin | SM >= 0.070 MAC | 0.1402 | MET |
| **R-mass-LE-3** | Forward limit on every fit | SM <= 0.30 MAC | 0.1700 | MET |
| **R-mass-LE-4** | Mass-match to the 26E: every load case the 26E qualified bounds this aircraft | MTOW <= 61.573 kg | 62.688 kg, margin -1.116 kg; owner-accepted deviation: +1.116 kg over the 26E mass match, in exchange for station time floor NOT met (3.3462 h against 3.42 h; owner ruling 2026-10-06, STRINGS_RULE 'station-time floor first'); the 26E's qualified load cases must be re-qualified at 62.688 kg | NOT MET |
| **R-mass-LE-5** | Station time on the full chain with trim, booked on the racetrack hold pattern, holds the F.7LE figure to its resolution | t >= 3.42 - 0.005 h | 3.3462 h, -266 s | NOT MET |
| **R-mass-LE-6** | First-article weighing: the built aircraft weighed in the EW fit, as launched | within +/-5% of 62.69 kg, i.e. 59.55-65.82 kg | OPEN until built | OPEN |
| **R-mass-LE-7** | The harness delta weighed as built (one claim, sys's) | 1.994 kg +/-5% = +/-0.100 kg | OPEN until built | OPEN |
| **R-mass-LE-8** | Every layer-1 row partitioned and substituted exactly once | 0 unclaimed or doubled | 0 | MET |
| **R-mass-LE-9** | A growth reserve: the station-time gate holds at the adopted strings with dead mass added | gate >= 0 kg (otherwise the next string is the reserve) | station-time gate -0.5380 kg; ceiling +0.12 kg | NOT MET |
| **R-mass-LE-10** | Recovery re-converged at the composed mass: the three rows carry rec's fixed point | /M_rec solve - composed MTOW/ < 1e-06 kg | 7.1e-15 kg | MET |

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3, WAVE 2: THE COMPOSED WEIGHT STATEMENT, CG, MISSION AND GROWTH
================================================================================================

0. THE MODULES COMPOSED (guarded imports)
  found   : pay, prop, install, dyn, flutter, lam, loft, sys, env, rec, sig, stab, idn, msh
  missing : none
  flutter : not composed — stiffness model: its rows integrate lam's, it owns no statement row
  sig     : not composed — no mass row, no station, no power item
  ops     : not composed — not imported: owns no row; the launch corner is pd26e.launch_case; fi
  fcs     : not composed — consumes this statement (wave 2); not imported
  mfg     : not composed — consumes this statement (wave 2); not imported
  Layer 1: 61.412 kg, 4 forward strings, ceiling 62.812 kg, 26E 61.573 kg. This file decomposes
  layer 1's 18 rows into parts, lets each module's build-up replace the part it replaces exactly
  once, and re-runs the closure on the result.

================================================================================================
1. THE COMPOSED STATEMENT — 3 forward strings, full EW set, vs layer 1's rows
================================================================================================
  row                             L1, kg basis comp, kg   d, kg   x, m  owners
  wing structure incl. ailerons   15.249 CITED   15.249  +0.001  1.588  e:lam
  fuselage pod                     5.163 CITED    5.160  -0.003  1.392  e:lam, e:loft
  tail booms + empennage           5.525 CITED    5.527  +0.003  3.393  e:lam
  motor + ESC + propeller + moun   2.300 CITED    2.301  +0.001  2.758  e:prop, e:install
  battery pack, as built          15.395 CITED   15.396  +0.001  0.565  e:install, e:env
  mast gimbals (2)                 1.200 CITED    1.317  +0.117  1.574  pay, lam, stab
  dorsal dome mast                 0.300 CITED    0.355  +0.055  2.692  pay, lam
  avionics (Jetson, FC, GNSS, ai   0.450 ESTIM    1.082  +0.632  1.204  idn, msh
  harness                          2.130 CITED    1.677  -0.453  1.380  e:sys, e:ops, sys
  servos + linkages                0.850 CITED    0.850  -0.000  2.620  dyn
  catapult shoe                    0.250 ESTIM    0.250  +0.000  1.421  layer 1
  heaters (pitot, gimbal hold)     0.135 CITED    0.109  -0.026  0.565  env
  pack mounting + crash retentio   0.442 CITED    0.641  +0.199  0.506  e:install, install, lam
  forward pack module (balance s   2.566 CALCU    2.703  +0.137  0.325  install
  EW SDR core + power conditioni   0.850 ESTIM    0.956  +0.106  0.195  pay, install
  turret-well closure panel        0.250 ESTIM    0.113  -0.137  0.220  lam
  cluster coax + CAN + PA feed (   0.450 ESTIM    1.994  +1.544  0.903  sys
  recovery system (canopy, bag,    6.918 CITED    7.008  +0.089  2.194  rec
  TOTAL, kg                       60.422         62.688  +2.266  1.485  CG 27.0% MAC
  layer 1 as published (4 strings): 61.412 kg; the strings alone move it -0.990 kg to 60.422 kg;
  the build-ups +2.266 kg.

  delta by claimant, kg (sum of new - layer 1 over the parts it owns; e: = the 26E's own part):
    26E:lam       -0.1771 kg
    26E:loft      +0.1776 kg
    26E:prop      +0.0005 kg
    26E:install   +0.0019 kg
    26E:env       +0.0000 kg
    pay           +0.1589 kg
    lam           +0.0870 kg
    stab          +0.0927 kg
    idn           +0.1797 kg
    msh           +0.4522 kg
    26E:sys       -0.0094 kg
    26E:ops       +0.0000 kg
    sys           +1.1003 kg
    dyn           -0.0004 kg
    env           -0.0262 kg
    install       +0.1392 kg
    rec           +0.0892 kg
    sum           +2.2661 kg  = composed - layer 1 at 3 strings

  basis mix, kg (composed / layer 1's labels on the same parts):
    CALCULATED    59.331    15.958
    CITED          0.000    40.379
    ESTIMATED      3.357     2.513
    ALLOCATED      0.000     1.572

  the parts (every part of every row, one owner each):
    row                 part                                      owner          L1      kg
    wing structure incl wing structure, ailerons, balance         e:lam      15.249  15.249
    fuselage pod        pod shell, frames, carry-through, bulkhea e:lam       5.163   4.983
    fuselage pod        pod stretch to loft's length, +0.000 m    e:loft      0.000   0.000
    fuselage pod        pod shell on loft's drawn area (lam's cit e:loft      0.000  -0.046
    fuselage pod        wing-body fillet                          e:loft      0.000   0.223
    tail booms + empenn booms, h-tail, fins, balance              e:lam       5.525   5.527
    motor + ESC + prope motor (R-PD-MOTOR, torque-scaled)         e:prop      1.572   1.572
    motor + ESC + prope ESC                                       layer 1     0.200   0.200
    motor + ESC + prope propeller                                 e:prop      0.170   0.171
    motor + ESC + prope ESC heatsink + ram duct                   e:install   0.151   0.150
    motor + ESC + prope mount: plate, standoffs, bolts, motor bul e:install   0.207   0.208
    battery pack, as bu cells                                     layer 1    13.392  13.392
    battery pack, as bu pack overhead: holders, interconnect, BMS e:install   2.003   2.004
    battery pack, as bu pack foam beyond install's thickness      e:env       0.000   0.000
    mast gimbals (2)    mast-gimbal LRUs, 2                       pay         1.200   1.186
    mast gimbals (2)    pylon ground-strike fuse adapters, 2      lam         0.000   0.039
    mast gimbals (2)    pylon base stiffening plies (adapter plat stab        0.000   0.093
    dorsal dome mast    DOM LRU                                   pay         0.300   0.332
    dorsal dome mast    DOM doubler pads, 4                       lam         0.000   0.023
    avionics (Jetson, F avionics (Jetson, FC, GNSS, air data)     layer 1     0.450   0.450
    avionics (Jetson, F identification set: forward crown: E22-40 idn         0.000   0.011
    avionics (Jetson, F identification set: forward crown: 433 MH idn         0.000   0.019
    avionics (Jetson, F identification set: starboard boom top: E idn         0.000   0.011
    avionics (Jetson, F identification set: starboard boom top: 8 idn         0.000   0.014
    avionics (Jetson, F identification set: port boom top (ESP32- idn         0.000   0.007
    avionics (Jetson, F identification set: port boom top (ESP32- idn         0.000   0.009
    avionics (Jetson, F identification set: forward crown: film h idn         0.000   0.006
    avionics (Jetson, F identification set: starboard boom top: f idn         0.000   0.006
    avionics (Jetson, F identification set: harness R1: 12 V feed idn         0.000   0.003
    avionics (Jetson, F identification set: harness R2: 12 V feed idn         0.000   0.019
    avionics (Jetson, F identification set: harness R3: 12 V feed idn         0.000   0.019
    avionics (Jetson, F identification set: harness R4: UART fan- idn         0.000   0.018
    avionics (Jetson, F identification set: harness R5: UART fan- idn         0.000   0.012
    avionics (Jetson, F identification set: harness R6: flight-co idn         0.000   0.018
    avionics (Jetson, F identification set: harness R7: coax, 433 idn         0.000   0.007
    avionics (Jetson, F mesh node: Silvus StreamCaster 4400 Enhan msh         0.000   0.258
    avionics (Jetson, F mesh node: node mount: cold plate, therma msh         0.000   0.040
    avionics (Jetson, F mesh node: starboard boom top, mesh whip: msh         0.000   0.020
    avionics (Jetson, F mesh node: port boom top, mesh whip: whip msh         0.000   0.020
    avionics (Jetson, F mesh node: harness M1: coax, node to the  msh         0.000   0.043
    avionics (Jetson, F mesh node: harness M2: coax, node to the  msh         0.000   0.043
    avionics (Jetson, F mesh node: harness M3: 12 V feed, power d msh         0.000   0.014
    avionics (Jetson, F mesh node: harness M4: Ethernet, node to  msh         0.000   0.015
    harness             loom: power, signal, coax, install's prop e:sys       2.100   2.091
    harness             ground-power umbilical connector          e:ops       0.030   0.030
    harness             runs the swap removes: gimbal, Starlink,  sys         0.000  -0.444
    servos + linkages   servos + linkages                         dyn         0.850   0.850
    catapult shoe       catapult shoe                             layer 1     0.250   0.250
    heaters (pitot, gim pitot, window, controller, tray film      env         0.135   0.109
    pack mounting + cra keel (lam) + rails, straps, latches (inst e:install   0.379   0.379
    pack mounting + cra tray allowance in layer 1's scaled row    install     0.063   0.000
    pack mounting + cra hangers (lam, laminate)                   lam         0.000   0.060
    pack mounting + cra doubler pads under the hangers (lam)      lam         0.000   0.024
    pack mounting + cra adhesive under the pads (lam)             lam         0.000   0.007
    pack mounting + cra keel-bulkhead disc doubler (lam)          lam         0.000   0.072
    pack mounting + cra bond-flange widening (lam)                lam         0.000   0.000
    pack mounting + cra floor, 2+2 twill on PMI (install)         install     0.000   0.032
    pack mounting + cra bolts, 4 x M5 (install)                   install     0.000   0.019
    pack mounting + cra straps + buckles (install)                install     0.000   0.049
    forward pack module module: cells, holders, interconnect, BMS install     2.566   2.703
    EW SDR core + power SoM + carrier                             pay         0.120   0.064
    EW SDR core + power C2 chain                                  pay         0.090   0.076
    EW SDR core + power power conditioning (210 W rated)          pay         0.280   0.222
    EW SDR core + power heatsink + duct                           install     0.150   0.115
    EW SDR core + power enclosure + box fasteners (pay's plate re pay         0.210   0.463
    EW SDR core + power RX protection: GNSS and C2 filters + limi pay         0.000   0.016
    turret-well closure closure panel (disc, frame, bond, fastene lam         0.250   0.113
    cluster coax + CAN  payload runs: coax, feeds, CAN, interlock sys         0.450   1.994
    recovery system (ca canopy, lines, reefing, pilot chute, hatc rec         6.918   6.154
    recovery system (ca airbag, blower, doors, straps             rec         0.000   0.773
    recovery system (ca nose crush block under the closure panel  rec         0.000   0.080

================================================================================================
2. THE ADJUDICATIONS — item, claimants, adopted, rejected, kg rejected
================================================================================================
  1. SDR SINK + RAM DUCT
      claimants: pay 0.3270 (class), install 0.1155 (sized)
      adopted : install 0.1155
      rejected : pay 0.3270 — 0.3270 kg
      install sizes the plate-fin sink on the tray's 38.7 W at the hot station and the 85 C case
      limit; pay's figure is 17.8 W at 60 W/kg (a class figure, its own words: `install`
      re-sizes). pay says so; the sized one stands
  2. SDR TRAY PLATE
      claimants: pay 0.1134 (1.5 mm Al plate), install 0.0393 (floor, PMI sandwich)
      adopted : install floor 0.0393 (in the pack-mounting row)
      rejected : pay plate 0.1134 — 0.1134 kg
      one floor carries the SDR box and the forward module (sd.M_FWD_TRAY 4.27 kg hangs from the
      keel bulkhead); install sizes it on lam's allowables, pay's plate is geometry at 2700
      kg/m^3 with no load case. pay's 0.0200 kg of box fasteners are kept. If the box needs its
      own heat-spreading plate the 0.1134 kg is the price
  3. TRAY HANGERS
      claimants: lam 0.0742 (laminate), install 0.1295 (6061-T6 tube)
      adopted : lam 0.0742
      rejected : install 0.1295 — 0.1295 kg
      lam sizes the hanger on the longer 0.250 m arm and closes at RF 1.07 (bend); install's
      tube is gauge-bound (MS +8.7, t floor 1.0 mm) so its mass is the gauge, not the load. One
      hanger per side exists
  4. HANGER DOUBLER PADS + ADHESIVE
      claimants: lam 0.0373, install 0.0225
      adopted : lam 0.0373
      rejected : install 0.0225 — 0.0225 kg
      the pad is a laminate laid on lam's own bulkhead: lam sizes it for pull-through and
      bearing and adds the bond line; install's bearing-only pad is the same part
  5. KEEL-BULKHEAD DISC DOUBLER
      claimants: lam 0.0887
      adopted : lam 0.0887
      rejected : none — 0.0000 kg
      the bare bulkhead fails at the tray's load (face RF 0.975 < 1), so the whole disc is
      doubled; install has no such item
  6. FLOOR, BOLTS, STRAPS
      claimants: install 0.1233
      adopted : install 0.1233
      rejected : none — 0.0000 kg
      install's parts; lam builds no floor, bolts or straps
  7. TURRET-WELL CLOSURE PANEL
      claimants: lam 0.1134, loft 0.1986, pay 0.2432, pd 0.2500
      adopted : lam 0.1134
      rejected : loft 0.1986, pay 0.2432 — 0.4418 kg
      lam lays the panel ply by ply and closes at RF 1.076; loft's and pay's are areal estimates
      (3.72 and 1.89 kg/m^2 on a skin loft draws at 0.0534 m^2)
  8. HARNESS DELTA: PAYLOAD COAX, FEEDS, CAN, INTERLOCKS, LINKS
      claimants: sys 1.9941 (15 runs, 35.0 m), pay 1.5737 (cables 1.4357 + connectors 0.1380, 10
      runs), install 0.4132 (nose bus + tie), pd 0.4500
      adopted : sys 1.9941, with its credit -0.4438
      rejected : pay 1.5737, install 0.4132 — 1.9869 kg
      CLAIMED ONCE. Like for like (the 9 sys runs pay also builds): sys 1.7712 kg against pay's
      1.5737 kg (+0.197); sys also carries 6 runs pay lacks (0.2229 kg: Ethernet, FC link, BMS
      sense, shoe inhibit, belly C2, forward-module link) and credits the 9 runs the swap
      removes (-0.4438); pay credits none. install's bus is a subset of sys's power runs (same
      gauge rules, 0.4768 kg of feeds in sys; install itself says the delta row is
      `pay`/`sys`'s)
  9. FORWARD PACK MODULE
      claimants: install 3.5449 (built), pd 3.4211
      adopted : install 3.5449 at P=4
      rejected : pd 3.4211 — 3.4211 kg
      geometry: holders, collectors, box, foam, film, potting built part by part (+0.124 kg over
      layer 1's cell-fraction rule); scaled to the string count in `install_module` (section 4)
  10. POD SHELL
      claimants: 26E composed (lam + loft's fillet), loft 3.3510 (areal)
      adopted : 26E composed 5.1602
      rejected : loft 3.3510 — 3.3510 kg
      the 26E adjudicated this: lam lays the shell ply by ply, loft's pod is an areal figure at
      the floor gauge; the 26E's composed pod is inherited and loft's fillet stays
  11. RECOVERY SYSTEM
      claimants: rec 6.9148 at its own 61.30 kg, pd 6.9184
      adopted : rec 7.0076 RE-CONVERGED at 62.69 kg
      rejected : rec 6.9148 at its own mass — 6.9148 kg
      the canopy is sized by the mass it lowers: rec converged on 61.295 kg; the composed
      aircraft is +1.393 kg from that, and the three split rows move to rec's fixed point at the
      composed CG (2 outer passes)
  12. MAST-GIMBAL LRUS, DOM
      claimants: pay 1.1857 + 0.3325, pd 1.5000
      adopted : pay 1.5182
      rejected : none — 0.0000 kg
      pay builds the LRUs (build-up + 10%); lam's fuse adapters (0.0390), stab's base-stiffening
      plies (0.0927) and DOM doubler pads (0.0228) are additive parts, not in any pay or pd row
  13. HEATER ROW
      claimants: env 0.1088, pd 0.1350
      adopted : env 0.1088
      rejected : none — 0.0000 kg
      env: pitot, window and controller kept, turret film removed, the SDR tray's film added
      (0.0238); install's module film is inside the forward module row, not here
  14. SERVO ROW
      claimants: dyn 0.8500, pd 0.8504
      adopted : dyn 0.8500
      rejected : none — 0.0000 kg
      unchanged: the same five servos
  15. IDENTIFICATION SET
      claimants: none in pd (not a layer-1 row)
      adopted : idn 0.1797 (new parts, avionics row)
      rejected : none — 0.0000 kg
      the fleet-wide beacon and the receive side: three radios, three whips, converters and 95 g
      of run; the handover's 100-150 g was not computed, this is; the shared set is adopted, a
      separate receive-only set would add 0.1143
  16. MESH NODE
      claimants: none in pd (not a layer-1 row)
      adopted : msh 0.4522 (new parts, avionics row)
      rejected : none — 0.0000 kg
      the Silvus MANET node the Fischer 26 family flies, its two whips and 114 g of run; the
      compact 258 g variant is booked, the 1134 g variant of the 2021 datasheet would make it
      1.3282
  17. RX PROTECTION FILTERS
      claimants: pay 0.0160
      adopted : pay 0.0160 (new part, SDR-core row)
      rejected : none — 0.0000 kg
      pay's GNSS and C2 pre-filters and limiters are in no pay.PAYLOAD_ITEMS row and no pd row:
      PARENT-API FINDING 6

  The kg-rejected column sums to 16.708 kg. 6.372 kg of it is competing claims rejected across 7
  contested items; the other 10.336 kg is in row 9 (forward pack module: rejected pd 3.4211,
  3.4211 kg); row 11 (recovery system: rejected rec 6.9148 at its own mass, 6.9148 kg), excluded
  from the 6.372 kg because the figure replaced there is layer 1's or the same module's own
  earlier figure, not a competing module's claim.
  Competing claims rejected: 6.3721 kg across 7 contested items; every part of every layer-1 row
  has one owner (71 parts, 67 substituted, 0 unclaimed or doubled).

  The harness, like for like (kg; sys's runs that pay also builds, by name prefix):
                                      pay      sys
    coax                           1.2236   1.2944
    power                          0.1677   0.4768
    signal / CAN                   0.0444   0.0000
    connectors (pay only; sys inside runs)   0.1380        -
    like-for-like total            1.5737   1.7712
    runs only sys carries               -   0.2229
    credit, runs removed                -  -0.4438
    net on the aircraft            1.5737   1.5503

================================================================================================
3. THE R-LE-CG CLOSURE RE-RUN ON THE COMPOSED STATEMENT — strings, mass, margin, energy, time
================================================================================================
   P  shift    MTOW    ceil  SM aft  SM fwd   E Wh   t L1  t full  t trim  note
   0     0m  59.512  +3.300  0.0693  0.1017   4230  3.264   3.164   3.139  
   1     0m  60.751  +2.060  0.0994  0.1310   4465  3.371   3.268   3.210  CG 26E mass
   2     0m  61.720  +1.092  0.1253  0.1560   4700  3.494   3.387   3.291  
   3    20m  62.688  +0.123  0.1402  0.1700   4935  3.612   3.501   3.376  ceiling ADOPTED
   4    45m  63.657  -0.845  0.1529  0.1820   5170  3.724   3.609   3.456  pd
   5    75m  64.625  -1.813  0.1594  0.1878   5405  3.832   3.713   3.542  pd D4
   6   100m  65.593  -2.781  0.1698  0.1976   5640  3.935   3.812   3.612  
   7   115m  66.561  -3.749  0.1826  0.2098   5875  4.033   3.906   3.669  
  loft: the well holds no 8-string module with the tray (loft.evaluate fits False): not a
  candidate.

  CANDIDATES (pd's, on the composed statement): BAL = fewest strings with every fit's aft SM >=
  0.07 -> 1 (0 to the bare 0.05 gate). MATCH = most strings with MTOW <= the 26E's 61.573 kg ->
  1. The ceiling (62.812 kg) allows 3; the station floor (3.42 h) needs 4. STRINGS_RULE
  'station-time floor first': ADOPTED = TIME if it fits the well, is at or under the ceiling and
  holds the CG gate, else MATCH, else BAL, else the ceiling count -> 3 (launcher-ceiling count:
  the station-time count fails the ceiling or CG gate, so the most strings the launcher accepts
  (the owner's station-time priority, followed as far as the ceiling allows)). Owner ruling
  2026-10-06: adopt the least string count that holds the F.7LE station-time floor, provided it
  fits loft's well, stays at or under the launcher ceiling and holds the CG gate; the 26E mass
  match (R-mass-LE-4) is knowingly given up where that count exceeds the 26E's MTOW. Layer 1's 4
  is 63.657 kg, -0.845 kg to the ceiling; its D4 5 is -1.813 kg.

  OWNER RULING 2026-10-06 (STRINGS_RULE 'station-time floor first'). The station-time count (4
  strings, 63.657 kg, station time 3.456 h) is not adopted: it breaks the launcher ceiling by
  +0.845 kg. The package adopts the most strings the launcher accepts, the closest approach to
  the owner's priority; the owner confirms, or rules a different trade (a higher ceiling, less
  mass elsewhere, a lower floor). Adopted: 3 strings (12S21P, 4935 Wh), 62.688 kg: launcher
  ceiling +0.123 kg, station time 3.346 h (-266 s against the 3.42 h floor; R-mass-LE-5 NOT
  MET), station-time gate -0.538 kg (R-mass-LE-9 NOT MET), aft SM 0.1402; R-mass-LE-4 is NOT MET
  by owner-accepted deviation: +1.116 kg over the 26E's 61.573 kg, so the 26E's qualified load
  cases must be re-qualified at 62.688 kg. REJECTED: the mass-matched 1 strings (12S19P, 4465
  Wh), 60.751 kg (-0.821 kg against the 26E, ceiling +2.060 kg): station time 3.210 h (level
  chain), 754 s short of the floor (R-mass-LE-5 would be NOT MET), station-time gate -2.574 kg,
  aft SM 0.0994.

  CONVERGENCE LOOP at 3 strings: composed mass -> recovery -> composed mass
  pass       less rec, kg m_rec, kg       MTOW, kg  CG x, m
     1          55.680926  7.007403      62.688329  1.48487
     2          55.680926  7.007567      62.688493  1.48487
     3          55.680926  7.007567      62.688493  1.48487
  rec's own outer loop (2 passes: bag at the suspended mass, parachute fixed point on it,
  reefing schedule 4 stages) converged on 62.6885 kg suspended, canopy 61.98 m^2, bag 431 mm;
  rec's own figure was 6.915 kg at 61.295 kg. Strings: the rule above, applied to the converged
  statements; no string count changes the recovery's convergence.

================================================================================================
4. CG ENVELOPE — every pd.FITS fit at 3 strings, against sd.X_NP = 0.4265 MAC
================================================================================================
  fit                                              MTOW  CG %MAC      SM   L1 CG
  full EW set: core, 2 mast gimbals, DOM         62.688    26.96   15.69   27.69
  masts removed (workshop swap), DOM on          61.371    26.68   15.97   27.18
  DOM removed, masts on                          62.333    25.95   16.69   26.75
  masts and DOM removed (transit fit)            61.016    25.65   17.00   26.21
  bare frame: core, masts and DOM all removed    60.060    28.62   14.02   28.77
  Aft limit 28.62% MAC -> SM 14.02% (gate 5%, design 7%): MET; forward limit 25.65% -> SM 17.00%
  (gate 30%): MET. The pack sits at 0.565 m, the forward module at 0.325 m, the SDR core at
  0.195 m (loft's as-packed stations, keel shift 20 mm).

================================================================================================
5. THE MISSION AT THE COMPOSED MASS — station time, with and without trim
================================================================================================
  chain     L1 a/c, h   comp, h   P, kW hotel, W  dCD trim
  L1           3.9238    3.6117   1.086    124.5   0.00000
      layer 1: pd.mission, pd eta, pd hotel
  ETA          3.9508    3.6366   1.078    124.5   0.00000
      + prop's eta (prop.mission_at), pd hotel
  HOTEL        3.8214    3.5200   1.112    158.1   0.00000
      + sys's hotel (sys.HOTEL_SYS_W)
  FULL         3.8048    3.5008   1.117    158.1   0.00000
      + prop's BEMT/motor/ESC/pack chain, pack resistance of this dP, no trim
  TRIM         3.6345    3.3763   1.158    158.1   0.00195
      FULL + sd's trim drag recomputed at this mass and CG
  Units: hours on station. 'L1 a/c' is layer 1's aircraft (61.41 kg, 4 strings, 5170 Wh) through
  each chain; 'composed' is 62.688 kg, 3 strings, 4935 Wh. The trim is sd.trim_drag at the
  composed mass, CG (27.0%) and cruise speed: dCD 0.00195 (layer 2 at layer 1's state: 0.00249).

  ON STATION (level flight, zero radius): 3.3763 h with trim, 3.5008 h without (-7.5 min).
  HOLD PATTERN (section 5b): racetrack in the 2,000 m band, legs 1,817 m along the wind, turns 92 m at 20 deg (n 1.064) in 15.9 s each; calm lap 233 s, 13.7% of it turning. Pack power: legs 1158 W, turns 1234 W, lap mean 1168 W.
  ON STATION, BOOKED: 3.3462 h on the racetrack (+1.8 min against level flight); the orbit fallback would give 3.1681 h (+12.5 min); the page's 3.42 h: -266 s.
  THE NUMBER F.7LE SHOULD CARRY: 3.35 h (full chain, trim, racetrack hold, 3 forward strings,
  ISA, clear air). The string count (section 6) and the growth gate (e) were selected and are
  priced on the LEVEL chain, as in revision 4: the pattern debit is booked after adoption and
  does not change the count (no count holds the floor on either chain).
  cruise 18.08 m/s TAS at 1,500 m; pack power 1158 W; climb 566 Wh in 9.6 min.
  fleet: cycle 4.75 h, need 4.26 -> 5 airframes (pd.FLEET 5).

  LAUNCH at the hot-and-high corner (1,500 m, ISA+35) at 62.688 kg: mean 5.33 g, peak rail 5.99
  g; ceiling 62.812 kg, margin +0.123 kg.

================================================================================================
6. GROWTH — dead mass a station can take, kg, five gates (recovery hardware frozen)
================================================================================================
  location-free: (c) launcher ceiling +0.123 kg; (d) airbag stroke +8.157 kg (bag 431 mm, canopy
  frozen, g <= 6); (e) station-time floor 3.42 h: -0.5380 kg (slope -0.0795 h/kg, checked:
  -3.3e-09 h).
  station                                   x, m aft, kg fwd, kg NTE, kg  ex-(e) gate
  pay: SDR core: SoM + carrier             0.195  no lim    4.57  -0.538    0.12 (e)/(c)
  pay: SDR core: C2 chain                  0.195  no lim    4.57  -0.538    0.12 (e)/(c)
  pay: SDR core: power conditioning        0.195  no lim    4.57  -0.538    0.12 (e)/(c)
  pay: SDR core: heatsink + duct           0.195  no lim    4.57  -0.538    0.12 (e)/(c)
  pay: SDR core: enclosure + tray plate    0.195  no lim    4.57  -0.538    0.12 (e)/(c)
  pay: mast-gimbal LRU, left (adjudicated  1.574  no lim  no lim  -0.538    0.12 (e)/(c)
  pay: mast-gimbal LRU, right (adjudicate  1.574  no lim  no lim  -0.538    0.12 (e)/(c)
  pay: DOM LRU (adjudicated)               2.692    2.52  no lim  -0.538    0.12 (e)/(c)
  pay: turret-well closure panel           0.220  no lim    4.66  -0.538    0.12 (e)/(c)
  pay: coax + CAN + feed harness delta (c  0.903  no lim   11.26  -0.538    0.12 (e)/(c)
  pay: payload connectors                  0.903  no lim   11.26  -0.538    0.12 (e)/(c)
  nose (pd.X_BALLAST)                      0.050  no lim    4.07  -0.538    0.12 (e)/(c)
  tail (tail-boom row station)             3.393    1.56  no lim  -0.538    0.12 (e)/(c)
  pack (as-packed pack row)                0.565  no lim    6.62  -0.538    0.12 (e)/(c)

  FIRST GATE TO RUN OUT: (e) station-time floor at -0.5380 kg: the composed aircraft sits on the
  page's 3.42 h. In order: (e) station-time floor -0.54 kg; (c) launcher ceiling +0.12 kg; (a)
  aft gate + design margin +1.56 kg at tail (tail-boom row station); (a) aft gate + design
  margin +2.52 kg at pay: DOM LRU (adjudicated); (b) forward limit +4.07 kg at nose
  (pd.X_BALLAST).
  If the recovery is re-sized instead of frozen, each kg of growth costs 1.071 kg (rec's map
  slope 0.071); the ceiling then allows 0.11 kg.

  GROWTH_PAYLOAD per pay item: kg, x m, NTE kg, gate (a aft b fwd c ceil d bag e time)
    SDR core: SoM + carrier                        0.064  0.195  -0.538  (e)
    SDR core: C2 chain                             0.076  0.195  -0.538  (e)
    SDR core: power conditioning                   0.222  0.195  -0.538  (e)
    SDR core: heatsink + duct                      0.327  0.195  -0.538  (e)
    SDR core: enclosure + tray plate               0.576  0.195  -0.538  (e)
    mast-gimbal LRU, left (adjudicated)            0.593  1.574  -0.538  (e)
    mast-gimbal LRU, right (adjudicated)           0.593  1.574  -0.538  (e)
    DOM LRU (adjudicated)                          0.332  2.692  -0.538  (e)
    turret-well closure panel                      0.243  0.220  -0.538  (e)
    coax + CAN + feed harness delta (cables)       1.436  0.903  -0.538  (e)
    payload connectors                             0.138  0.903  -0.538  (e)

================================================================================================
7. THE D4 FILL OPTION REPRICED AT THE COMPOSED MASS (12S23P = 5 forward strings)
================================================================================================
  option                                      P    MTOW    ceil   E Wh    t h  SM aft
  layer 1, as published                       4  61.412  +1.400   5170  3.924  0.1641
  layer 1 D4 fill (12S23P)                    5  62.402  +0.410   5405  4.032  0.1885
  composed, CG-closing strings = 26E mass-m   1  60.751  +2.060   4465  3.210  0.0994
  composed, ADOPTED (ceiling count) = ceili   3  62.688  +0.123   4935  3.376  0.1402
  composed, layer 1's string count            4  63.657  -0.845   5170  3.456  0.1529
  composed, D4 fill (12S23P)                  5  64.625  -1.813   5405  3.542  0.1594
  Rows 1-2 are layer 1's own chain (no sys hotel, no trim); the composed rows use the full chain
  with trim.
  D4 at layer 1's 5 strings weighs 64.625 kg composed: OVER the launcher's ceiling by 1.813 kg;
  the ceiling-limited fill is 3 strings (62.688 kg, 3.376 h, +0.123 kg to the ceiling), which is
  the adopted count.

================================================================================================
8. DELTA AGAINST THE 26E (the 26E's figure is read from its own module)
================================================================================================
  quantity                                      26E     26E-LE   cause
  MTOW, kg (composed statement)              61.611     62.688   EW payload in, turret + Starli
  MTOW, kg (layer 1's statement)             61.573     61.412   layer 1 fitted 4 strings mass-
  forward strings fitted                      0.000      3.000   R-LE-CG closure re-run on the 
  pack, Wh usable                          4230.144   4935.168   12S18P + 3 forward strings
  payload group, kg                           5.234      4.736   cooled gimbal + Starlink out; 
  harness incl. payload runs, kg              2.121      3.671   sys's added runs (1 claim) les
  recovery system, kg                         7.059      7.008   rec re-converged at the compos
  CG aft limit, % MAC                        36.219     28.623   every pd.FITS fit; loft's as-p
  CG forward limit, % MAC                    23.740     25.650   every pd.FITS fit
  aft static margin, % MAC                    6.428     14.024   against sd.X_NP 42.6 % MAC; ga
  launcher margin at the corner, kg           1.200      0.123   pd.M_LAUNCH_CEILING less the c
  on station, h                               1.602      3.346   the 26E's full chain (level fl
  growth: station-time gate, kg               1.659     -0.538   26E: its requirement; LE: the 
  growth: launcher / catapult gate, kg        1.212      0.123   26E: ops rail; LE: pd.M_LAUNCH
  growth: airbag gate, kg                    15.289      8.157   rec's bag as built, canopy fro
    MTOW, kg (composed statement): EW payload in, turret + Starlink out, 3 forward strings,
    every build-up substituted once
    MTOW, kg (layer 1's statement): layer 1 fitted 4 strings mass-matched; the composed aircraft
    fits 3
    forward strings fitted: R-LE-CG closure re-run on the composed statement
    payload group, kg: cooled gimbal + Starlink out; SDR core, LRUs, panel, payload runs in
    harness incl. payload runs, kg: sys's added runs (1 claim) less the runs the swap removes
    recovery system, kg: rec re-converged at the composed mass and CG
    CG aft limit, % MAC: every pd.FITS fit; loft's as-packed stations
    aft static margin, % MAC: against sd.X_NP 42.6 % MAC; gate 5 %, design 7 %
    launcher margin at the corner, kg: pd.M_LAUNCH_CEILING less the composed mass
    on station, h: the 26E's full chain (level flight) vs this one booked on the racetrack:
    EMCON-2 hotel, EW polar, trim drag, 2.5 km density, composed mass, the turns
    growth: station-time gate, kg: 26E: its requirement; LE: the page's 3.42 h floor
    growth: launcher / catapult gate, kg: 26E: ops rail; LE: pd.M_LAUNCH_CEILING
    growth: airbag gate, kg: rec's bag as built, canopy frozen

================================================================================================
9. UPSTREAM FINDINGS — numbers that contradict layers 1-2
================================================================================================
  1. pd.DP_NOSE / pd.MTOW: layer 1 fits 4 forward strings at 61.412 kg, mass-matched to the 26E
  (61.573 kg). On the composed statement 4 strings weigh 63.657 kg: +2.084 kg against the 26E
  and +0.845 kg against pd.M_LAUNCH_CEILING (62.812). The mass-match does not survive at 4; the
  most strings mass-matched to the 26E are 1 (60.751 kg). Adopted: 3 strings (62.688 kg),
  launcher-ceiling count: the station-time count fails the ceiling or CG gate, so the most
  strings the launcher accepts (the owner's station-time priority, followed as far as the
  ceiling allows).
  2. pd.M_HARNESS_DELTA: 0.450 kg ASSUMED (6 coax runs); sys builds 1.994 kg of runs and credits
  0.444 kg the swap removes: the row is +1.544 kg, the harness net +1.100 kg against layer 1's
  two rows. The one largest mass finding of the derivative.
  3. pd.M_SDR_CORE: 0.850 kg ASSUMED; adopted 0.956 kg: pay's converters, enclosure and C2 chain
  (1.265 kg as pay states it) less pay's class heatsink and plate (install's sized sink and
  floor stand).
  4. pd.M_WELL_CLOSURE: 0.250 kg ASSUMED; lam's ply-by-ply panel is 0.1134 kg (closes, RF 1.08).
  5. sd.M_FWD_TRAY: layer 2 loads the tray with 4.271 kg (4 strings + 0.85 kg core). At 3
  strings the tray hangs 3.659 kg: R-SD-LE-5's case is conservative by 0.61 kg, and lam/install
  sized on it.
  6. sd.CD_TRIM_CRUISE: 0.00249 at layer 1's state; recomputed with sd.trim_drag at the composed
  mass and CG: 0.00195 (-0.00054).
  7. pd.T_ONSTATION: 3.924 h (layer 1's chain, 4 strings, level) becomes 3.376 h with trim at 3
  strings (3.501 h without) and 3.346 h booked on the racetrack: fewer strings (4935 Wh against
  5170), sys's hotel 158.1 W against 124.5 W, the trim, the turns.
  8. pd.DP_FILL (D4, 12S23P): 64.625 kg composed: +1.813 kg against the launcher's ceiling. The
  D4 fill is not flyable at the hot-and-high corner; the ceiling-limited fill is 3 strings.

================================================================================================
10. PARENT-API FINDINGS
================================================================================================
  1. mass26e._parts_for_row: private, and bound to the 26E's pd (its row names, pd26e.*
  constants). It is reused for the wing, pod, tail, motor, pack, mounting and harness-loom rows
  because layer 1 keeps those rows by name; every other row is decomposed here.
  2. rec._outer_loop: module-private and binds M_AIRFRAME_LESS_REC at import, so the composed
  mass cannot be fed to it. `solve_rec` replicates the loop on rec's public functions with the
  airframe mass as an argument; at rec's own inputs it returns rec.M_REC.
  3. install.NOSE_MODULE_MASS: built at a module-level P_NOSE = 4: no string-count parameter.
  `install_module` scales per-string rows with the strings and the skin rows with the box (W =
  strings x pitch); at P_NOSE it equals install's figure exactly.
  4. loft.evaluate: returns no layout for dP = 0 or when the well cannot hold the tray (lay is
  None); dP = 0 uses loft.layout_l1(). Its minimum-shift search is repeated here per string
  count (cached).
  5. rec26e.size_vent: its default g_target is the 26E's GIMBAL_G_LAND, bound at definition; the
  airbag gate passes sd.PACK_G_LAND.
  6. pay.PAYLOAD_ITEMS: pay.M_RX_PROTECTION (0.016 kg) is in no PAYLOAD_ITEMS row and no pd row;
  composed here as a new part.
  7. pd.fleet_rotation: reads layer 1's MISSION globals (climb time), so it cannot be called at
  another mass; `fleet` repeats its construction on the composed mission and reproduces pd.FLEET
  at layer 1's inputs.
  8. sd.CD_TRIM_CRUISE: a constant at layer 1's state; sd.trim_drag is parameterised and is
  called at the composed state.
  9. prop.shaft_power_available_le: ignores the mass it is passed (documented by prop): the
  composed climb uses the same WOT table.

================================================================================================
11. FINDINGS (for the design report)
================================================================================================
  F1. CLOSED. Every layer-1 row is claimed once (71 parts, 67 substituted); the
  zero-substitution sweep reproduces pd.cg_cases and pd.cg_envelope exactly (error 0.0e+00).
  F2. THE AIRCRAFT CHANGES. Composed MTOW 62.688 kg with 3 forward strings (12S21P, 4935 Wh):
  +1.276 kg against layer 1, of which -0.990 kg is 1 fewer string and +2.266 kg is the
  build-ups.
  F3. The build-ups: sys +1.100, pay +0.159, install +0.139, lam +0.087, rec +0.089, env -0.026,
  dyn -0.0004 kg; the 26E's own revisions -0.006 kg.
  F4. At layer 1's 4 strings the composed aircraft weighs 63.657 kg: +0.845 kg over the
  launcher's ceiling (62.812) and +2.084 kg over the 26E. The closure steps down to 3 strings by
  STRINGS_RULE 'station-time floor first': launcher-ceiling count: the station-time count fails
  the ceiling or CG gate, so the most strings the launcher accepts (the owner's station-time
  priority, followed as far as the ceiling allows); 62.688 kg, +1.116 kg against the 26E's
  61.573 kg (R-mass-LE-4 NOT MET, owner-accepted deviation).
  F5. CG: 1 string closes the 7% design margin (aft SM 0.099); 3 give 0.140 aft and 0.170
  forward (gate 0.30). Loft's 20 mm keel shift is needed at 3.
  F6. STATION TIME: 3.3462 h with trim, booked on the racetrack (3.3763 h in level flight, 1.8
  min for the turns; 3.168 h if the whole station were the 20 deg orbit, 12.5 min; 3.501 h level
  without trim; layer 1 chain 3.612 h) against the page's 3.42 h: short by 266 s. F.7LE should
  carry 3.35 h (trimmed, racetrack, 3 strings, ISA, clear air, 158 W hotel); fleet 5 airframes.
  F7. The next string buys +0.080 h (level chain against level chain) and costs +0.968 kg
  (-0.845 kg to the ceiling): the adopted 3 strings are already the ceiling-limited count (0.123
  kg under the ceiling). 5 strings (D4) are +1.813 kg over the ceiling.
  F8. GROWTH: the first gate to run out is (e) station-time floor: -0.5380 kg at every station
  (the aircraft sits on the page's floor). Next, in order: (c) launcher ceiling +0.12 kg (any
  station); (a) aft gate + design margin +1.56 kg (tail (tail-boom row station)); (a) aft gate +
  design margin +2.52 kg (pay: DOM LRU (adjudicated)). The airbag holds +8.2 kg. One kg of
  growth costs 1.071 kg if the recovery is re-sized (slope 0.071).
  F9. HARNESS (adjudicated pay vs sys): sys's 9 like-for-like runs weigh 1.771 kg against pay's
  1.574; sys adds 6 runs pay lacks (0.223 kg) and credits 0.444 kg. One claim, sys's: 6.372 kg
  of competing claims rejected across 7 contested items.
  F10. BASIS: of the composed 62.69 kg, 59.33 kg is CALCULATED, 3.36 kg ESTIMATED (layer 1:
  15.96 / 2.51); the first-article weighing band is +/-5% = +/-3.13 kg.

================================================================================================
12. REQUIREMENTS
================================================================================================
  R-mass-LE-1 [MET] Composed MTOW at or under the launcher's ceiling at the hot-and-high corner.
      acceptance: MTOW <= 62.812 kg; value: 62.688 kg, margin +0.123 kg
  R-mass-LE-2 [MET] Aft static margin on every pd.FITS fit at gate + design margin.
      acceptance: SM >= 0.070 MAC; value: 0.1402
  R-mass-LE-3 [MET] Forward limit on every fit.
      acceptance: SM <= 0.30 MAC; value: 0.1700
  R-mass-LE-4 [NOT MET] Mass-match to the 26E: every load case the 26E qualified bounds this
  aircraft.
      acceptance: MTOW <= 61.573 kg; value: 62.688 kg, margin -1.116 kg; owner-accepted
      deviation: +1.116 kg over the 26E mass match, in exchange for station time floor NOT met
      (3.3462 h against 3.42 h; owner ruling 2026-10-06, STRINGS_RULE 'station-time floor
      first'); the 26E's qualified load cases must be re-qualified at 62.688 kg
  R-mass-LE-5 [NOT MET] Station time on the full chain with trim, booked on the racetrack hold
  pattern, holds the F.7LE figure to its resolution.
      acceptance: t >= 3.42 - 0.005 h; value: 3.3462 h, -266 s
  R-mass-LE-6 [OPEN] First-article weighing: the built aircraft weighed in the EW fit, as
  launched.
      acceptance: within +/-5% of 62.69 kg, i.e. 59.55-65.82 kg; value: OPEN until built
  R-mass-LE-7 [OPEN] The harness delta weighed as built (one claim, sys's).
      acceptance: 1.994 kg +/-5% = +/-0.100 kg; value: OPEN until built
  R-mass-LE-8 [MET] Every layer-1 row partitioned and substituted exactly once.
      acceptance: 0 unclaimed or doubled; value: 0
  R-mass-LE-9 [NOT MET] A growth reserve: the station-time gate holds at the adopted strings
  with dead mass added.
      acceptance: gate >= 0 kg (otherwise the next string is the reserve); value: station-time
      gate -0.5380 kg; ceiling +0.12 kg
  R-mass-LE-10 [MET] Recovery re-converged at the composed mass: the three rows carry rec's
  fixed point.
      acceptance: |M_rec solve - composed MTOW| < 1e-06 kg; value: 7.1e-15 kg

  Exports for the other modules: MTOW_COMPOSED 62.688 kg, STRINGS_COMPOSED 3, SM_AFT_COMPOSED
  0.1402, T_ONSTATION_COMPOSED 3.3462 h (racetrack), T_ONSTATION_LEVEL 3.3763 h,
  T_ONSTATION_ORBIT 3.1681 h, pattern(), PATTERN_CALM, P_STATION_LAP_W, COMPOSED, CASES,
  CLAIM_REGISTRY, GROWTH_PAYLOAD, DELTA_ROWS, DELTA_BY_MODULE, ADJUDICATIONS, CANDS,
  GROWTH_ROWS, MISSION_ADOPTED, D4.

  selfcheck: 63 checks passed

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * The forward module for a string count other than install's P_NOSE scales per-string rows
  with the strings (cells, holders, collectors, potting) and the enclosure, foam and film with
  the box skin at W = strings x pitch; the slave BMS, fuse and connector are one each.
      install builds one module; the scaling is exact at P_NOSE and a first-order rule elsewhere
      (PARENT-API FINDING 3).
  * The tray structure scales with the mass it hangs (module + SDR core); hangers and pads sit
  at lam.X_TRAY_STRUCT, floor, bolts and straps at install.X_TRAY_STRUCT, both moved aft with
  loft's keel shift.
      lam and install each sized it once at P_NOSE.
  * pay's tray plate is rejected for install's floor: the SDR box rides on the one floor. If it
  needs its own spreader plate, add pay's 0.113 kg.
      thermal and load paths are unmodelled beyond install's case.
  * The overlap between pay's cable build-up and sys's runs is decided by run name (tray to
  pylon, tray to dorsal antenna, pack to tray).
      the two modules name their runs differently; the classification is a string prefix, listed
      in section 3.
  * The recovery's bridle geometry uses the composed CG; one parachute is sized on the full set
  and carried by every fit.
      as the 26E composed it.
  * Growth conventions are the 26E's: dead mass at a station, recovery hardware frozen (canopy
  area, bag height), the station-time gate linear in mass over a few kg (checked by one re-run),
  the trim drag held at the composed CG.
      published slopes are in the growth section.
  * The station-time floor is the F.7LE page's 3.42 h (pd.T_ONSTATION_F7LE); a time within 0.005
  h of it equals it at the page's two decimals.
      the 26E requirement is pd26e.T_ONSTATION_REQ, far below both.
  * prop's eta values (cruise, climb) are those prop computed at layer 1's mass and are reused
  at the composed mass; the BEMT cruise point is recomputed.
      prop.ETA_PROP_*_LE are module constants.
  * Adoption rule (STRINGS_RULE = 'station-time floor first'): ADOPTED = fewest strings holding
  the 3.42 h station floor, if loft's well holds them, the mass is at or under the launcher
  ceiling and every fit holds the CG gate; otherwise pd's order: most strings at or under the
  26E's MTOW, then BAL (fewest strings holding the design margin) if under the ceiling; the
  ceiling-limited count is the D4 fill.
      owner ruling 2026-10-06 (USER_RULING) ahead of pd.DP_NOSE / pd.DP_FILL logic, re-run; not
      derived.
  * loft's layout is its minimum keel-and-pack shift that holds the strings and the tray; dP = 0
  uses layout_l1.
      loft.evaluate, cached.
  * Nothing here computes antenna gain, pattern, EIRP, J/S, jamming, DF, pointing, tracking or
  employment (D7); the payload is a mass, a station and a power.
      see 26ELE-NOT-IN-SCOPE.md.
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
