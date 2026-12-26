<a id="fischer26e-cost"></a>
<!-- page: /chapters/fischer26e-cost.html | slug: fischer26e-cost -->

```yaml
id: "F.E-COST"
title: Fischer 26E — The fleet life-cost model: one station-year by line
cluster: FISCHER26
source: /chapters/fischer26e-cost.html
depends_on: ["F.E-MFG", "F.E-OPS", "F.E-CELL", "F.E-AJ", "F.E-FTP"]
related: ["F.E-RO", "F.E-HARD"]
influences: []
status: reference
trl: 2
owner: "Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved."
```

## Fischer 26E — The fleet life-cost model

*Source page:* `/chapters/fischer26e-cost.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-COST
*Owner:* Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

`mfg` prices a unit, `ops` sizes a station, `cell` finds the pack lasts about 101 cycles at the class fade
rate, `aj` prices the hardening fit. This page rolls them into one station held 24 h/day for
60% of a year (3942 sorties, 5,256 station-hours). Every planning figure that is not
the owner's is ASSUMED and listed at the end; nothing here is a quotation.

### The finding

At `mfg`'s middle loss rate of 5% per sortie the station loses 197 aircraft a
year and attrition is 88% of the year's cost. Nothing else is close: the per-sortie loss rate the
buyer assumes is the price of the station. At 2% the year halves; at 10% it doubles. The pack-life
finding of `cell` is real but small against it (2%); the hardening fit adds
EUR 1,465k a year at the low unit price because it is lost with every airframe.

| | EUR low | EUR high |
|---|---|---|
| Year, one station | **13,171,890** | **27,944,403** |
| Per station-hour | 2,506 | 5,317 |
| Per sortie | 3,341 | 7,089 |

### Unit prices (from `mfg`, fit from `aj`)

| | EUR low | EUR high |
|---|---|---|
| First unit | 60,318 | 141,908 |
| 10th unit | 47,623 | 114,661 |
| Lot average (10) | 51,722 | 123,532 |
| Lot unit with the hardening fit (+7,270 †) | 58,992 | 130,802 |
| Pack | 6,554 | 14,304 |

### The year by line (loss 5%, pack life 101 cycles)

| Line | EUR low | EUR high | share (low) |
|---|---|---|---|
| aircraft capital (initial set) | 235,967 | 523,210 | 2% |
| packs, initial set | 45,875 | 100,128 | 0% |
| ground kit | 23,200 | 23,200 | 0% |
| packs consumed beyond the set (pack life) | 210,044 | 458,440 | 2% |
| attrition | 11,627,255 | 25,781,151 | 88% |
| fuel | 20,453 | 20,453 | 0% |
| crew | 394,200 | 394,200 | 3% |
| reefing cutters | 591,300 | 591,300 | 4% |
| spares and consumables | 23,597 | 52,321 | 0% |
| **Total** | **13,171,890** | **27,944,403** | |

Station: 4 aircraft, 7 packs, 3 chargers, 18 sorties/day,
52 L fuel/day, 15 crew-days/day, 108 reefing cutters/day (from `ops`).
Packs consumed in the year: 39 against the initial set of 7.

### Sensitivity

| Case | EUR/year low | EUR/year high | EUR per station-hour (low) |
|---|---|---|---|
| loss 2% per sortie | 6,195,538 | 12,475,712 | 1,179 |
| loss 5% per sortie | 13,171,890 | 27,944,403 | 2,506 |
| loss 10% per sortie | 24,799,145 | 53,725,554 | 4,718 |
| pack life 101 cycles | 13,171,890 | 27,944,403 | 2,506 |
| pack life 300 cycles | 13,002,086 | 27,573,789 | 2,474 |
| pack life 1000 cycles | 12,961,847 | 27,485,962 | 2,466 |

Test programme (`ftp`): expected loss 29% of an airframe, EUR 16,958 at the low unit price.

### Requirements

- **R-COST-1** [programme] Replace the ASSUMED ground-kit, crew, fuel and spares figures with quotes before any price is quoted to a buyer; the unit band stays `mfg`'s until the BOM is quoted (A-41).
- **R-COST-2** [programme] The pack is a consumable: at the class fade rate (C8 of `cell` replaces it) a station consumes 39 packs a year, EUR 256k-559k, 2% of the year at 5% loss; quote nothing on pack cost before C8.
- **R-COST-3** [operator] State the loss rate per sortie (`mfg` sweeps 2%, 5%, 10%): at 5% attrition is EUR 11627k-25781k a year per station and the largest line.

### Assumptions (not derived or cited)

- UTILISATION 60%: fraction of the year a station is held
- LAUNCHER_EUR 12,000, CHARGER_EUR 900, GENSET_EUR 2,500, GCS_EUR 6,000: ground kit class figures
- FUEL_EUR_L 1.8, CREW_EUR_DAY 120, CUTTER_EUR 25, SPARES_FRAC_YEAR 10%: running-cost class figures
- pack life at cell's class fade rate: C8 replaces it
- the hardening fit at aj's class prices: R-AJ-7

† class figure, not quoted. Computed by `fischer26e_cost.py`; this page is generated from it. MTOW bound to `pd` (65.08 kg).

### Listing
```
FISCHER 26E — LAYER 3 `cost`: THE FLEET LIFE-COST MODEL (revision 12)

============================================================================================
0. SUMMARY — what a station costs for a year
============================================================================================
  one station held 24 h/day for 60% of the year: 3942 sorties, 5,256 station-hours
  total EUR 13,172k - 27,944k: EUR 2,506 - 5,317 per station-hour, EUR 3,341 - 7,089 per sortie; the largest line is 'attrition'

============================================================================================
1. UNIT PRICES (mfg; the fit from aj)
============================================================================================
  first unit EUR 60,318 - 141,908 (turret 56% of the low figure); 10th EUR 47,623 - 114,661; lot average EUR 51,722 - 123,532
  hardening fit + EUR 7,270 (class figures) -> lot unit as flown EUR 58,992 - 130,802; pack EUR 6,554 - 14,304

============================================================================================
2. THE STATION (ops)
============================================================================================
  4 aircraft, 7 packs, 3 chargers, 18 sorties/day, 52 L fuel/day, 15 crew-days/day, 108 cutters/day; ground kit EUR 23,200 (ASSUMED)

============================================================================================
3. PACK LIFE (cell) — the pack is a consumable
============================================================================================
  101 cycles to the fade budget (class rate, C8 replaces it) -> 39 packs a year per station, EUR 256k - 559k; at 300 cycles 13 packs, at 1,000 4

============================================================================================
4. ATTRITION (mfg's loss-rate sweep, unit as flown)
============================================================================================
    2% per sortie:  78.8 aircraft/year, EUR 4,651k - 10,312k
    5% per sortie: 197.1 aircraft/year, EUR 11,627k - 25,781k
   10% per sortie: 394.2 aircraft/year, EUR 23,255k - 51,562k

============================================================================================
5. THE YEAR, BY LINE (loss 5%, pack life 101 cycles)
============================================================================================
  line                                               EUR low      EUR high share (low)
  aircraft capital (initial set)                     235,967       523,210          2%
  packs, initial set                                  45,875       100,128          0%
  ground kit                                          23,200        23,200          0%
  packs consumed beyond the set (pack life)          210,044       458,440          2%
  attrition                                       11,627,255    25,781,151         88%
  fuel                                                20,453        20,453          0%
  crew                                               394,200       394,200          3%
  reefing cutters                                    591,300       591,300          4%
  spares and consumables                              23,597        52,321          0%
  TOTAL                                           13,171,890    27,944,403
  without the hardening fit: EUR 11,707k - 26,479k (+1,465k low)

============================================================================================
6. SENSITIVITY
============================================================================================
  case                                      EUR/year low  EUR/year high  per hour low
  loss 2% per sortie                           6,195,538     12,475,712         1,179
  loss 5% per sortie                          13,171,890     27,944,403         2,506
  loss 10% per sortie                         24,799,145     53,725,554         4,718
  pack life 101 cycles                        13,171,890     27,944,403         2,506
  pack life 300 cycles                        13,002,086     27,573,789         2,474
  pack life 1000 cycles                       12,961,847     27,485,962         2,466
  crew at 2x                                  13,566,090     28,338,603         2,581
  the test programme (ftp): expected loss 29% of an airframe = EUR 16,958 at the low unit price
  Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

============================================================================================
REQUIREMENTS
============================================================================================
  R-COST-1 [programme] Replace the ASSUMED ground-kit, crew, fuel and spares figures with quotes before any price is quoted to a buyer; the unit band stays `mfg`'s until the BOM is quoted (A-41).
  R-COST-2 [programme] The pack is a consumable: at the class fade rate (C8 of `cell` replaces it) a station consumes 39 packs a year, EUR 256k-559k, 2% of the year at 5% loss; quote nothing on pack cost before C8.
  R-COST-3 [operator] State the loss rate per sortie (`mfg` sweeps 2%, 5%, 10%): at 5% attrition is EUR 11627k-25781k a year per station and the largest line.

  selfcheck: 10 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * UTILISATION 60%
      fraction of the year a station is held
  * LAUNCHER_EUR 12,000, CHARGER_EUR 900, GENSET_EUR 2,500, GCS_EUR 6,000
      ground kit class figures
  * FUEL_EUR_L 1.8, CREW_EUR_DAY 120, CUTTER_EUR 25, SPARES_FRAC_YEAR 10%
      running-cost class figures
  * pack life at cell's class fade rate
      C8 replaces it
  * the hardening fit at aj's class prices
      R-AJ-7

```
