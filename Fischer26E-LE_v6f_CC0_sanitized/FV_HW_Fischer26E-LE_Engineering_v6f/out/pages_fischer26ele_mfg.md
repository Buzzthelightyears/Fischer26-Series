<a id="fischer26ele-mfg"></a>
<!-- page: /chapters/fischer26ele-manufacturing.html | slug: fischer26ele-manufacturing -->

```yaml
id: "F.LE-MFG"
title: Fischer 26E-LE — Manufacturing Delta, BOM, Tooling, Cost and Acceptance Test
cluster: FISCHER26
source: /chapters/fischer26ele-manufacturing.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-MFG"]
related: ["F.LE-MASS", "F.7LE", "F.7A"]
influences: ["F.7LE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Manufacturing Delta, BOM, Tooling, Cost and Acceptance Test

*Source page:* `/chapters/fischer26ele-manufacturing.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-MFG

*Summary:* How a composite shop that has never seen the Fischer 26E builds the 26E-LE: every 26E drawing classified as common, modified or struck, the new drawings, the bill of material wired row for row to the mass statement with supplier identities and dated price bands, the tooling reused against new, the shop hours and build sequence, GD&T and the tolerance chains of the new interfaces, the 91-line acceptance test, ROM cost on the in-house scope, and the hand-over text. The payload line-replaceable units are integrator-furnished and carry interface and mass only. Computed by `fischer26ele_mfg.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26E-LE is **89% common-or-modified by mass**: of the 26E's 74 drawings 49 stand unchanged, 21 are re-issued with a dash number and 4 are struck with the turret and Starlink; 46 drawings are new. The BOM weighs **62.688 kg** against layer 1 as published (4 forward strings), 61.412 kg (the 26E: 61.611 kg) because it is wired to the composed statement of `fischer26ele_mass.py`. The first unit is **EUR 33,516–69,055** in-house scope (USD 37,621–77,514; the 26E: EUR 58,395–141,993, which bought a turret and a terminal) and needs 274 touch hours against 223; one unit takes 16.3 working days. Tooling NRE is EUR 8,291–24,054: 9 new tools at EUR 7,850–21,400 plus rework of 3 modified tools at EUR 441–2,654. Every new tolerance chain closes at its worst case, but the DOM pad chain closes by only 1.2 µm and the shop's tray station allowance is 104 mm. **Open:** the tray's +50 °C silent ground soak exceeds its case limit in still air (ATP line PAY-20 passes only with the ground-support fan that `install` specifies), and the weighed aircraft is 1.28 kg heavier than layer 1 as published (4 forward strings): the composed statement fits 3 forward strings against layer 1's 4, so the owners that sized the tray at 4 strings must re-run it. TRL 2: nothing here has been built. USD at 1.1225 USD/EUR (ECB euro foreign exchange reference rate for 2026-10-02, read from the ECB USD graph page; the daily sheet could not be fetched; ASSUMED until refreshed); the cells and motor, whose prices are cited in USD, are converted to EUR at the same rate (+EUR 113 mid on the first unit against the parent's 1.1367, section 3a). Here 'layer 1' is always layer 1 as published (4 forward strings), 61.412 kg; the mass page's 'layer 1' column is the same rows re-evaluated at its 3 strings (60.422 kg).

### 1. Mass: the BOM against the statement

Mass statement source: the composed statement of `fischer26ele_mass.py`. kg per row; the 'layer 1' column is layer 1 as published (4 forward strings):

| Row (pd.MASS_ITEMS) | layer 1 (4 strings) | now (3 strings) | Δ | basis (MASS_BASIS) |
|---|---:|---:|---:|---|
| wing structure incl. ailerons | 15.2488 | 15.2494 | +0.0006 | 26E build-up (cited) |
| fuselage pod | 5.1628 | 5.1602 | -0.0027 | 26E build-up (cited) |
| tail booms + empennage | 5.5245 | 5.5272 | +0.0027 | 26E build-up (cited) |
| motor + ESC + propeller + mount | 2.2998 | 2.3010 | +0.0012 | 26E build-up (cited) |
| battery pack, as built | 15.3949 | 15.3957 | +0.0008 | 26E build-up (cited) |
| mast gimbals (2) | 1.2000 | 1.3174 | +0.1174 | 26E build-up (cited) |
| dorsal dome mast | 0.3000 | 0.3552 | +0.0552 | 26E build-up (cited) |
| avionics (Jetson, FC, GNSS, air data) | 0.4500 | 1.0819 | +0.6319 | 26E layer-1 estimate |
| harness | 2.1301 | 1.6769 | -0.4532 | 26E build-up (cited) |
| servos + linkages | 0.8504 | 0.8500 | -0.0004 | 26E build-up (cited) |
| catapult shoe | 0.2500 | 0.2500 | +0.0000 | 26E layer-1 estimate |
| heaters (pitot, gimbal hold) | 0.1350 | 0.1088 | -0.0262 | 26E build-up (cited) |
| pack mounting + crash retention | 0.4629 | 0.6407 | +0.1778 | 26E build-up (cited) |
| forward pack module (balance strings) | 3.4211 | 2.7029 | -0.7182 | computed, cell-by-cell (cell ASSUMED) |
| EW SDR core + power conditioning | 0.8500 | 0.9562 | +0.1062 | layer-1 estimate (this file) |
| turret-well closure panel | 0.2500 | 0.1134 | -0.1366 | layer-1 estimate (this file) |
| cluster coax + CAN + PA feed (harness delta) | 0.4500 | 1.9941 | +1.5441 | layer-1 estimate (this file) |
| recovery system (canopy, bag, airbag) | 7.0317 | 7.0076 | -0.0241 | 26E build-up (cited) |

### 2. Drawing tree

| Class | drawings | parts | mass kg |
|---|---:|---:|---:|
| COMMON | 49 | 45 | 41.183 |
| MODIFIED | 21 | 12 | 14.667 |
| DELETED | 4 | 4 | 0.000 |
| NEW | 46 | 44 | 6.838 |

### 3. BOM by group, and the furnished rows

| Group | lines | kg | EUR (lo–hi, incl. labour) |
|---|---:|---:|---:|
| airframe | 19 | 26.941 | 10,392–17,429 |
| pack | 19 | 18.099 | 7,547–16,277 |
| propulsion | 6 | 2.301 | 1,299–2,926 |
| payload | 11 | 2.629 | 1,045–1,905 |
| avionics | 20 | 5.603 | 7,081–17,556 |
| recovery | 14 | 7.008 | 3,153–8,034 |
| env kit | 3 | 0.109 | 495–1,060 |

Stab's stiffened pylon base (plate 12 plies, pad 8 plies, 0.093 kg) adds EUR 13-22 per aircraft (stab.variant_cost): material EUR 8.2-14.5, inside BOM line 26ELE-761's price band, plus 0.08 h of layup = labour EUR 5-7, inside the payload group's hours (not in the line's band).

| Row | Integrator-furnished (interface and mass only, no price) | qty | kg |
|---|---|---:|---:|
| 26ELE-751 | SDR core: SoM + carrier (interface: 24/12/5 V, CAN, Ethernet, 4 x M3 on the tray floor) | 1 | 0.064 |
| 26ELE-752 | SDR core: C2 chain (SMA in, SMA out) | 1 | 0.076 |
| 26ELE-753 | SDR core: power conditioning 43 V -> 24/12/5 V (36-50 V in, 3 fused feeds) | 1 | 0.222 |
| 26ELE-758 | SDR core: RX protection, GNSS and C2 filters + limiters (SMA in, SMA out) | 1 | 0.016 |
| 26E-703-1 | mast-gimbal LRU (2), three mast LRUs each: furnished | 2 | 1.186 |
| 26E-704-1 | dorsal-mast DOM LRU: furnished | 1 | 0.332 |

### 3a. Currency re-base of the USD-priced lines

The parent (`fischer26e_mfg`) prices two lines from cited USD list prices: the Molicel P45B at USD 6.99 per cell (18650batterystore.com, 2026-09-27; the Si-anode cell is 3–7× that, ASSUMED) and the T-Motor U11 II at USD 349.90 (irlock.com, 2026-09-27; × EU uplift 1.25 and quote factor 1.5–3.0, ASSUMED). It converts both with its `EUR_USD` = 1.1367, labelled the ECB rate of 2026-09-25; the ECB sheet gives 1.1367 for 2026-09-24 and 1.1403 for 2026-09-25. This page converts the same USD sources at 1.1225 (ECB, 2026-10-02): EUR = USD / 1.1225, i.e. the parent's band × 1.01265. Every other parent price is a native-EUR band (ASSUMED or EUR-quoted) and is not re-based. EUR:

| Line | Name | qty | parent (1.1367) | re-based (1.1225) | Δ lo / hi |
|---|---|---:|---:|---:|---:|
| 26E-501 | cells, 216 + 5% spares, Si-anode 21700, 370 Wh/kg class (B | 216 | 4,184.0–9,762.8 | 4,237.0–9,886.3 | +52.9 / +123.5 |
| 26E-410 | motor, R-PD-MOTOR outrunner (quote-only) | 1 | 461.7–1,154.3 | 467.6–1,168.9 | +5.8 / +14.6 |
| 26ELE-551 | forward module: cells, 36 x 21700 (3 strings x 12S) | 36 | 697.3–1,627.1 | 706.2–1,647.7 | +8.8 / +20.6 |
| **cell pack (main + forward)** | | | 4,881.4–11,389.9 | 4,943.1–11,534.0 | +61.8 / +144.1 |
| **motor** | | | 461.7–1,154.3 | 467.6–1,168.9 | +5.8 / +14.6 |
| **first unit, in-house scope** | | | 33,448–68,896 | 33,516–69,055 | +68 / +159 |
| **lot-of-10 average** | | | 27,176–57,405 | 27,237–57,547 | +61 / +142 |

The 26E column of section 6 is the parent's frozen figure at 1.1367: +113 EUR of the mid first-unit change against it is currency, not design.

**P45B price.** The cited USD 6.99 is a vendor sale price; the regular price is USD 9.99 (+43%). The P45B is a low-cost commodity part: the builder sources it at the best available price, no design action (owner ruling 2026-10-06). For information, the regular price on the cell band moves the first-unit mid by +3,536 EUR (+6.9%).

### 4. Tooling

| Class | EUR (lo–hi) |
|---|---:|
| REUSED | 52,784–135,097 |
| MODIFIED | 4,407–10,616 |
| DELETED | 600–1,500 |
| NEW | 7,850–21,400 |

Tooling NRE EUR 8,291-24,054: the new tools EUR 7,850-21,400 plus rework of the modified tools EUR 441-2,654.

### 5. Tolerance chains of the new interfaces

| Chain | available mm | nominal mm | worst-case margin mm | RSS margin mm |
|---|---:|---:|---:|---:|
| module width | 232.185 | 168.800 | 60.1855 | 61.570 |
| module length | 312.000 | 305.000 | 4.7000 | 5.633 |
| panel flush | 0.826 | 0.000 | 0.0264 | 0.420 |
| pad angle | 1936.492 | 0.000 | 807.3098 | 1302.044 |
| tray position | 103.801 | 0.000 | 102.5009 | 103.069 |
| DOM pad | 0.500 | 0.000 | 0.0012 | 0.169 |

### 6. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Cause |
|---|---:|---:|---|
| aircraft mass at the BOM [kg] | 61.61 | 62.69 | turret and Starlink out; gimbal pylons, DOM, SDR tray, 252-cell pack in (statement: fischer26ele_mass.COMPOSED) |
| drawings in the tree [-] | 74 | 116 | 46 new, 21 re-issued -1, 4 struck, 49 unchanged |
| BOM lines [-] | 52 | 92 | new tray, panel and forward-module lines; turret and Starlink lines struck |
| cells in the pack [-] | 216 | 252 | the forward module adds 36 cells |
| acceptance lines [-] | 61 | 91 | 35 new, 30 re-limited, 5 struck with the turret |
| acceptance hours [h] | 30.50 | 45.50 | per-line time from the parent's rule, times the longer list |
| GD&T callouts [-] | 11 | 14 | turret ring struck; panel, tray, pads, DOM plate, module added |
| tooling, all kept + new [EUR] | 57,791–147,213 | 65,041–167,113 | moulds and jigs reused; 9 new tools; turret drill jig struck |
| tooling NRE, new + modified [EUR] | 0–0 | 8,291–24,054 | 9 new tools EUR 7,850-21,400 plus rework of 3 modified tools EUR 441-2,654 (the parent tooling is paid for) |
| laminating hours, one set [h] | 58.14 | 74.10 | panel, tray and hanger laminates added |
| pack-line hours [h] | 21.18 | 28.88 | 252 cells, not 216; the forward module is built on the same line |
| assembly hours [h] | 113.67 | 123.21 | pylon, panel, tray, SDR and DOM fitting added; turret fitting struck |
| touch hours, first unit [h] | 223.50 | 274.44 | sum of the above plus the longer test |
| touch hours, 10th unit [h] | 130.26 | 159.95 | parent learning-curve rules |
| build calendar, one unit [d] | 14.96 | 16.27 | critical path through the longer test; the forward module is parallel |
| unit cost, first, in-house scope [EUR] | 58,395–141,993 | 33,516–69,055 | the parent's turret and Starlink purchases are out; payload LRUs are furnished and unpriced; cells and motor re-based to 1.1225 USD/EUR (+113 EUR mid; the 26E column is at the parent's 1.1367) |
| unit cost, lot-of-10 average [EUR] | 50,030–123,655 | 27,237–57,547 | same, with the parent's learning rules |
| qualification [EUR] | 44,560–121,400 | 19,040–55,100 | recovery, pack and structure tests carried; PAY/FM lines added |
| engineering [EUR] | 48,840–125,800 | 44,220–113,900 | drawing work over the re-issued and new sheets |

### 7. Requirements issued (R-mfg-LE-n)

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

### 8. Findings

| Symbol | value | Symbol | value | Settled |
|---|---:|---|---:|---|
| `lam.M_PANEL` | 0.1134 | `pd row turret-well closure panel` | 0.25 | lam owns the panel: adopted |
| `lam.M_PANEL` | 0.1134 | `loft.M_PANEL_LOFT` | 0.1986 | loft sizes from skin area and frame rules; lam from the laminate |
| `lam.M_HANGERS` | 0.07424 | `install.M_HANGERS` | 0.1295 | CFRP hangers (lam) adopted over aluminium |
| `install.M_SDR_SINK` | 0.08882 | `pay.M_SINK_ONLY` | 0.297 | the designed fin stack (install) adopted over pay's class figure |
| `sys.HARNESS_LE_KG` | 3.641 | `pd row harness` | 2.13 | sys owns the loom; install's nose bus is inside it |
| `sd.X_KEEL_BULKHEAD` | 0.371 | `loft.X_KEEL_BULKHEAD_LOFT` | 0.416 | jig drawings carry sd's; loft to confirm |
| `pay.X_TRAY` | 0.2 | `loft.TRAY_STATION` | 0.195 | the tray tolerance chain carries the difference |
| `sys.V_BUS_LOW_LOADED_V` | 35.62 | `pay.V_BUS_CUT_SOFT` | 36 | ATP bus-sag line uses sys; pay's cut-out sits above it |
| `BOM mass (composed)` | 62.69 | `pd.MTOW` | 61.41 | layer 1's closure moves when the owners' figures are composed |
| `pd.DP_NOSE (forward strings)` | 4 | `mass.STRINGS_COMPOSED` | 3 | the BOM follows the composed statement |
| `pd.T_ONSTATION (h)` | 3.924 | `mass.T_ONSTATION_COMPOSED` | 3.346 | mass: the number F.7LE should carry |
| `sd.M_FWD_TRAY (kg)` | 4.271 | `tray hung mass at the statement's strings` | 3.659 | sd loaded the 4-string tray; its load case is conservative here |
| `loft.X_KEEL_BULKHEAD_LOFT (m)` | 0.416 | `keel station at the statement's layout` | 0.391 | re-stationed |

**Parent-API findings**

- mfg26e computes every table at import and atp_lines() takes no parameters, so the LE acceptance list is re-derived here from the parent's rows by id rather than by call.
- mfg26e.drawing_tree() returns a fixed list: it cannot be extended by call, so the LE tree is the parent's list plus the classification tables here.
- mfg26e.cost_split() reads module-level hours, so the LE cost is rebuilt here with the parent's rates and learning exponents imported.
- mfg26e mould cost rules have no floor: a small insert prices at near zero, so the new-tooling rows here carry a stated minimum (TOOL_MIN_EUR, ASSUMED).
- the parent prices the suspension line, riser and bridle at zero inside the canopy row, so those lines show no cost of their own.

**Upstream findings**

- mass: pd.MASS_ITEMS is replaced row by row by the statement (MASS_DELTAS); the sum differs from layer 1's MTOW by +1.276 kg.
- mass fits 3 forward strings where layer 1 fits 4; pay, sd, lam, install and loft sized the tray and module at 4, so their tray loads, stations and tray-structure sizes are conservative or off-station here (pay.X_TRAY against the tray at 195 mm centre); they should be re-run at 3.
- loft: its pod mass delta is not adopted here (lam's laminate rules own the pod).
- install.GROUND_SILENT_OK is False in still air; install.GROUND_FAN_OK is the ground-support-fan remedy: see OPEN_ISSUES.
- sd and loft keel-bulkhead stations differ by 45 mm; the jig carries sd's value.

### Listing

```

========================================================================================
26E-LE MANUFACTURING PACKAGE: header
========================================================================================
Hand-over of the 26E-LE build to a composite shop that has not seen the 26E. Frozen parent:
fischer26e_mfg.py (reused by call). Layers: 1 fischer26ele_pd, 2 fischer26ele_sd, 3 the wave-1
owners, then fcs and mass.
  siblings found   : pay, prop, install, dyn, flutter, lam, loft, sys, env, rec, ops, sig, fcs,
      mass, stab, idn, msh
  siblings missing : none
  fcs              : FOUND
  mass             : FOUND
  MASS STATEMENT SOURCE: fischer26ele_mass.COMPOSED
  BOM mass 62.6885 kg = make 60.7923 + furnished 1.8962; statement 62.6885 kg; layer 1 MTOW
      61.4120 kg

========================================================================================
1. MASS: the BOM against the statement it is wired to
========================================================================================
  'layer 1' here is pd.MASS_ITEMS as published: 4 forward strings, 61.412 kg
      (fischer26ele_mass's 'layer 1' column is the same rows at its 3 strings, 60.422 kg).
  row (pd.MASS_ITEMS name)                   layer 1      now    delta  basis
  wing structure incl. ailerons              15.2488  15.2494  +0.0006  26E build-up (cited)
  fuselage pod                                5.1628   5.1602  -0.0027  26E build-up (cited)
  tail booms + empennage                      5.5245   5.5272  +0.0027  26E build-up (cited)
  motor + ESC + propeller + mount             2.2998   2.3010  +0.0012  26E build-up (cited)
  battery pack, as built                     15.3949  15.3957  +0.0008  26E build-up (cited)
  mast gimbals (2)                            1.2000   1.3174  +0.1174  26E build-up (cited)
  dorsal dome mast                            0.3000   0.3552  +0.0552  26E build-up (cited)
  avionics (Jetson, FC, GNSS, air data)       0.4500   1.0819  +0.6319  26E layer-1 estimate
  harness                                     2.1301   1.6769  -0.4532  26E build-up (cited)
  servos + linkages                           0.8504   0.8500  -0.0004  26E build-up (cited)
  catapult shoe                               0.2500   0.2500  +0.0000  26E layer-1 estimate
  heaters (pitot, gimbal hold)                0.1350   0.1088  -0.0262  26E build-up (cited)
  pack mounting + crash retention             0.4629   0.6407  +0.1778  26E build-up (cited)
  forward pack module (balance strings)       3.4211   2.7029  -0.7182  computed, cell-by-cell
      (cel~
  EW SDR core + power conditioning            0.8500   0.9562  +0.1062  layer-1 estimate (this
      file)
  turret-well closure panel                   0.2500   0.1134  -0.1366  layer-1 estimate (this
      file)
  cluster coax + CAN + PA feed (harness d~    0.4500   1.9941  +1.5441  layer-1 estimate (this
      file)
  recovery system (canopy, bag, airbag)       7.0317   7.0076  -0.0241  26E build-up (cited)
  sum                                        61.4120  62.6885  +1.2765
  wiring residual per row (kg moved onto the balancing part of the row), largest first:
    recovery system (canopy, bag, airbag)                 +9.272e-02
    battery pack, as built                                -1.776e-15
    avionics (Jetson, FC, GNSS, air data)                 -2.220e-16
    wing structure incl. ailerons                         +0.000e+00
    fuselage pod                                          +0.000e+00
  forward pack module 2.7029 kg; main pack 15.3957 kg; tray assembly 3.8722 kg

========================================================================================
2. DRAWING TREE: the 26E drawings, classified, and the new ones
========================================================================================
  parent drawings 74; LE drawings 116; parts 101
  class      all drawings   parts
  COMMON              49      45   mass   41.183 kg
  MODIFIED            21      12   mass   14.667 kg
  DELETED              4       4   mass    0.000 kg
  NEW                 46      44   mass    6.838 kg
  share of LE mass that is COMMON or MODIFIED: 0.891; COMMON by part count 0.446
  MODIFIED, DELETED and NEW (COMMON drawings keep their frozen numbers and are in COMMON_PARTS):
    MOD 26E-000    26E-000-1   GA re-issued: turret well closed, forward module and SDR tray~
    MOD 26E-200    26E-200-1   pod installation: well closed by the panel; keel bulkhead and~
    MOD 26E-500    26E-500-1   battery pack: main 12S18P module unchanged, a 12S3P forward m~
    MOD 26E-600    26E-600-1   rec re-sizes it at the LE mass: 2.7261 -> 2.7121 kg; band sca~
    MOD 26E-700    26E-700-1   payload installation replaced: EW SDR tray, mast-gimbal pylon~
    MOD 26E-800    26E-800-1   avionics and harness: the loom loses 17.8 m and gains 35.0 m ~
    MOD 26E-900    26E-900-1   environmental kit: turret heaters leave, the SDR tray film jo~
    MOD 26E-010    26E-010-1   GD&T drawing: turret ring callouts struck; panel, pylon, tray~
    MOD 26E-020    26E-020-1   acceptance test procedure: turret and Starlink lines struck, ~
    MOD 26E-211    26E-211-1   pod shell halves: turret aperture closed, panel land cut; the~
    MOD 26E-213    26E-213-1   gimbal/pack bulkhead re-stationed 20 mm aft + whole-disc doub~
    MOD 26E-601    26E-601-1   rec re-sizes it at the LE mass: 1.7125 -> 1.7081 kg; band sca~
    MOD 26E-603    26E-603-1   rec re-sizes it at the LE mass: 0.0590 -> 0.0587 kg; band sca~
    MOD 26E-606    26E-606-1   rec re-sizes it at the LE mass: 0.4410 -> 0.4395 kg; band sca~
    MOD 26E-607    26E-607-1   rec re-sizes it at the LE mass: 0.3454 -> 0.3451 kg; band sca~
    MOD 26E-608    26E-608-1   rec re-sizes it at the LE mass: 0.4080 -> 0.4064 kg; band sca~
    MOD 26E-612    26E-612-1   rec re-sizes it at the LE mass: 0.8949 -> 0.7729 kg; band sca~
    DEL 26E-701    -           cooled-MWIR / EO turret leaves with D1 (the EW fit replaces t~
    DEL 26E-702    -           Starlink Mini, mount and DC/DC leave (no uplink on the LE)
    MOD 26E-703    26E-703-1   mast gimbals: the EW LRUs, integrator-furnished, on lam's fus~
    MOD 26E-704    26E-704-1   dorsal mast: the DOM LRU, integrator-furnished, on lam's doub~
    MOD 26E-802    26E-802-1   harness loom re-issued by sys
    MOD 26E-804    26E-804-1   umbilical rated for env's ground power 476 W (26E 391 W)
    DEL 26E-903    -           turret window heater leaves with the turret
    DEL 26E-904    -           turret base heater film leaves with the turret
    NEW 26ELE-550  26ELE-550   forward pack module, 12S3P (36 cells), in the former turret w~
    NEW 26ELE-750  26ELE-750   EW SDR tray assembly (enclosure, sink, duct, floor, furnished~
    NEW 26ELE-811  26ELE-811   nose bus: pack -> SDR tray raw feed, forward-module power lin~
    NEW 26ELE-812  26ELE-812   pylon cable sets L + R: 24 V feed + CAN + interlocks, 12 V re~
    NEW 26ELE-813  26ELE-813   dorsal antenna cable set: 24 V + CAN + interlocks, coax
    NEW 26ELE-814  26ELE-814   core data links and inhibit: Jetson and flight controller to ~
    NEW 26ELE-815  26ELE-815   C2 coax, SDR core -> belly element
    NEW 26ELE-816  26ELE-816   payload connectors, circular size 9 x4, XT60-class x1, keyed ~
    NEW 26ELE-817  26ELE-817   SMA bulkhead jacks x7 (pylons 2 x 3, DOM 1; mass inside the c~
    NEW 26ELE-211  26ELE-211   turret-well closure panel: sandwich disc, bonded ring frame, ~
    NEW 26ELE-212  26ELE-212   panel fasteners, 8 captive M4 quarter-turn
    NEW 26ELE-231  26ELE-231   tray hangers (2), 16 plies QI, bolted to the keel bulkhead
    NEW 26ELE-232  26ELE-232   bulkhead pad doublers (2) + adhesive + bond-flange widening
    NEW 26ELE-233  26ELE-233   keel-bulkhead doubler, whole disc, PMI
    NEW 26ELE-234  26ELE-234   tray floor, 2+2 twill on 5 mm PMI
    NEW 26ELE-235  26ELE-235   tray bolts, 4 x M5 A4-70
    NEW 26ELE-236  26ELE-236   tray straps + buckles (2)
    NEW 26ELE-551  26ELE-551   forward module: cells, 36 x 21700 (3 strings x 12S)
    NEW 26ELE-552  26ELE-552   forward module: cell holders, 4 printed plates
    NEW 26ELE-553  26ELE-553   forward module: nickel collectors + copper bridges + leads
    NEW 26ELE-554  26ELE-554   forward module: BMS sense board (slave) + balance harness
    NEW 26ELE-555  26ELE-555   forward module: enclosure, 2-ply carbon
    NEW 26ELE-556  26ELE-556   forward module: foam insulation (env's thickness)
    NEW 26ELE-557  26ELE-557   forward module: heater film (env sizes the power)
    NEW 26ELE-558  26ELE-558   forward module: potting, adhesive, fasteners
    NEW 26ELE-559  26ELE-559   forward module: string fuse + holder
    NEW 26ELE-560  26ELE-560   forward module: connector, module half
    NEW 26ELE-751  26ELE-751   SDR core: SoM + carrier (interface: 24/12/5 V, CAN, Ethernet,~
    NEW 26ELE-752  26ELE-752   SDR core: C2 chain (SMA in, SMA out)
    NEW 26ELE-753  26ELE-753   SDR core: power conditioning 43 V -> 24/12/5 V (36-50 V in, 3~
    NEW 26ELE-754  26ELE-754   SDR tray enclosure, 2 mm Al box + lid, EMI gasket, box fasten~
    NEW 26ELE-756  26ELE-756   SDR heat sink, milled fins (install's, replaces pay's class s~
    NEW 26ELE-757  26ELE-757   SDR ram-air duct, printed
    NEW 26ELE-758  26ELE-758   SDR core: RX protection, GNSS and C2 filters + limiters (SMA ~
    NEW 26ELE-761  26ELE-761   pylon fuse adapters (2): spigot, socket, plate, breakaway pin~
    NEW 26ELE-781  26ELE-781   identification radios: E22-400T30S (433 MHz) and E22-900T30S ~
    NEW 26ELE-782  26ELE-782   identification host: ESP32-C3 board with a u.FL antenna conne~
    NEW 26ELE-783  26ELE-783   identification whips: 433 MHz helical, 868/915 MHz whip, 2.4 ~
    NEW 26ELE-784  26ELE-784   identification converters 12 V to 5 V (3), brackets and gromm~
    NEW 26ELE-785  26ELE-785   identification harness set R1-R7: feeds, serial runs, coax to~
    NEW 26ELE-786  26ELE-786   identification film heaters with thermostat (2): the two E22 ~
    NEW 26ELE-787  26ELE-787   mesh node: Silvus StreamCaster 4400 Enhanced class, with moun~
    NEW 26ELE-788  26ELE-788   mesh whips (2): 0.25 m quarter wave at the carrier, TNC base,~
    NEW 26ELE-789  26ELE-789   mesh harness M1-M4: two coax runs, the 12 V feed, the Etherne~
    NEW 26ELE-771  26ELE-771   DOM doubler pads (4 plies, bonded under the pod crown)
    NEW 26ELE-911  26ELE-911   SDR tray heater film + NTC (env)

========================================================================================
3. BILL OF MATERIAL: every line, mass, class, supplier identity and price band
========================================================================================
  status: CITED price from a dated page; SERIES catalogue family; QUOTE no catalogue part; RAW
      stock;
  PRINT service bureau; FURNISHED by the integrator (interface and mass only, no price).
  kg is the line total (qty included).
  prices ASSUMED unless the status column says CITED; price date 2026-10-04; EUR; USD at 1.1225
      USD/EUR (ECB euro foreign exchange reference rate for 2026-10-02, read from the ECB USD
      graph page; the daily sheet could not be fetched; ASSUMED until refreshed).
  id         qty      kg cls  grp      status     price EUR lo-hi  name
  26E-100      1  15.249 COM  airframe -              1,211-2,196  wing pair, as laid (incl.
      flutter bal~
  26E-200-1    1   4.937 MOD  airframe -                  448-812  pod: shell, frames, gimbal
      bulkhead, ~
  26E-218      1   0.223 COM  airframe -                    20-60  wing-body fillet, r 30 mm,
      both sides
  26E-220      1   0.206 COM  airframe -                    19-34  keel beams + floor under the
      pack (la~
  26E-221      1   0.073 COM  airframe RAW                 40-100  pack rails, 2 x aluminium
      angle
  26E-222      1   0.060 COM  airframe SERIES               25-70  straps + buckles
  26E-223      1   0.040 COM  airframe SERIES               25-70  hatch latches
  26E-300      1   5.527 COM  airframe SERIES           513-1,086  tail group: h-tail, fins,
      sockets, ta~
  26E-950      1   0.250 COM  airframe -                  150-400  catapult shoe (machined 7075)
  26E-190      1   0.000 COM  airframe -                  144-316  adhesive + paint (materials
      only; mas~
  26E-191      1   0.000 COM  airframe SERIES             150-400  fasteners, inserts, hinges,
      bushings
  26E-501    216  13.392 COM  pack     QUOTE          4,237-9,886  cells, 216 + 5% spares,
      Si-anode 2170~
  26E-502      4   0.674 COM  pack     PRINT              101-202  cell holders, 4 printed
      plates
  26E-503      1   0.638 COM  pack     RAW                  26-57  nickel collectors + copper
      bridges + ~
  26E-504      1   0.160 COM  pack     QUOTE              250-600  BMS board + contactor +
      balance harne~
  26E-511      1   0.240 COM  pack     -                    39-95  enclosure, 2-ply carbon +
      insulating ~
  26E-512      1   0.047 COM  pack     SERIES               20-60  insulation at env's 5 mm
  26E-513      1   0.080 COM  pack     SERIES              80-250  heater film (env sizes the
      power)
  26E-514      1   0.150 COM  pack     SERIES               30-80  potting, adhesive, fasteners
  26E-515      1   0.015 COM  pack     SERIES                5-12  main connector, pack half
  26E-410      1   1.572 COM  propuls~ QUOTE            468-1,169  motor, R-PD-MOTOR outrunner
      (quote-on~
  26E-411      1   0.171 COM  propuls~ QUOTE              150-400  propeller, folding, 32 in
  26E-412      1   0.097 COM  propuls~ -                   80-200  mount plate + standoffs +
      bolts
  26E-414      1   0.111 COM  propuls~ -                     7-12  motor bulkhead, sandwich
  26E-415      1   0.200 COM  propuls~ QUOTE              150-400  ESC
  26E-416      1   0.150 COM  propuls~ -                   60-150  ESC heatsink + ram duct
  26E-801      1   0.450 COM  avionics SERIES         1,300-2,700  avionics: Jetson Orin NX +
      carrier, F~
  26E-804-1    1   0.030 MOD  avionics SERIES              40-120  ground-power umbilical,
      aircraft side
  26E-803      1   0.850 COM  avionics SERIES           750-2,250  servos (5, UAV industrial,
      150 g) + l~
  26E-600-1    1   2.805 MOD  recovery SERIES         1,194-2,985  canopy cloth (MIL-C-7020 Type
      I, 1.1 ~
  26E-601-1    1   1.708 MOD  recovery SERIES                 0-0  suspension lines, 24 x
      MIL-C-5040 Typ~
  26E-602      1   0.022 COM  recovery SERIES                 0-0  riser 1.0 m, MIL-W-4088 Type
      IV nylon~
  26E-603-1    1   0.059 MOD  recovery SERIES                 0-0  bridle legs 1.09 + 1.57 m,
      MIL-W-4088~
  26E-604      1   0.060 COM  recovery -                   40-120  swivel
  26E-605      1   0.080 COM  recovery -                   40-120  bridle attachment fittings
      (2)
  26E-606-1    1   0.439 MOD  recovery SERIES           528-1,315  reefing: 48 rings, 3 reefing
      lines, 6~
  26E-607-1    1   0.345 MOD  recovery -                  150-400  pilot chute D_o 1.87 m +
      spring
  26E-608-1    1   0.406 MOD  recovery -                   80-249  deployment bag
  26E-609      1   0.120 COM  recovery -                   80-250  bay hatch, latch, release
  26E-610      1   0.060 COM  recovery -                  100-300  canopy release at touchdown +
      contact~
  26E-611      1   0.050 COM  recovery -                  150-400  sequencer, cutter firing
      circuit
  26E-612-1    1   0.773 MOD  recovery -                432-1,296  airbag 0.45 x 0.60 x 0.43 m,
      blower, ~
  26E-613      1   0.080 COM  recovery -                    30-90  nose crush block under the
      turret
  26E-902      1   0.025 COM  env kit  SERIES             150-400  heated pitot probe less a
      bare probe
  26E-905      1   0.060 COM  env kit  -                  100-250  heater controller, sensors,
      wiring
  26E-802-1    1   1.647 MOD  avionics SERIES             200-521  harness loom, 26E runs that
      stay (sys~
  26ELE-811    1   0.128 NEW  avionics SERIES               16-41  nose bus: pack -> SDR tray
      raw feed, ~
  26ELE-812    1   1.491 NEW  avionics SERIES             181-471  pylon cable sets L + R: 24 V
      feed + C~
  26ELE-813    1   0.250 NEW  avionics SERIES               30-79  dorsal antenna cable set: 24
      V + CAN ~
  26ELE-814    1   0.103 NEW  avionics SERIES               13-33  core data links and inhibit:
      Jetson a~
  26ELE-815    1   0.022 NEW  avionics SERIES                 3-7  C2 coax, SDR core -> belly
      element
  26ELE-816    6   0.000 NEW  avionics SERIES             267-666  payload connectors, circular
      size 9 x~
  26ELE-817    7   0.000 NEW  avionics SERIES              56-175  SMA bulkhead jacks x7 (pylons
      2 x 3, ~
  26ELE-211    1   0.089 NEW  airframe -                     8-15  turret-well closure panel:
      sandwich d~
  26ELE-212    8   0.024 NEW  airframe SERIES               16-48  panel fasteners, 8 captive M4
      quarter~
  26ELE-231    1   0.060 NEW  airframe -                     5-10  tray hangers (2), 16 plies
      QI, bolted~
  26ELE-232    1   0.030 NEW  airframe -                      3-5  bulkhead pad doublers (2) +
      adhesive ~
  26ELE-233    1   0.072 NEW  airframe -                     7-12  keel-bulkhead doubler, whole
      disc, PMI
  26ELE-234    1   0.032 NEW  airframe -                      3-5  tray floor, 2+2 twill on 5 mm
      PMI
  26ELE-235    4   0.019 NEW  airframe SERIES               12-30  tray bolts, 4 x M5 A4-70
  26ELE-236    2   0.049 NEW  airframe SERIES               20-57  tray straps + buckles (2)
  26ELE-551   36   2.232 NEW  pack     QUOTE            706-1,648  forward module: cells, 36 x
      21700 (3 ~
  26ELE-552    1   0.106 NEW  pack     PRINT                16-32  forward module: cell holders,
      4 print~
  26ELE-553    1   0.109 NEW  pack     RAW                   4-10  forward module: nickel
      collectors + c~
  26ELE-554    1   0.100 NEW  pack     QUOTE              156-375  forward module: BMS sense
      board (slav~
  26ELE-555    1   0.072 NEW  pack     RAW                  12-29  forward module: enclosure,
      2-ply carb~
  26ELE-556    1   0.014 NEW  pack     SERIES                6-18  forward module: foam
      insulation (env'~
  26ELE-557    1   0.024 NEW  pack     SERIES               24-76  forward module: heater film
      (env size~
  26ELE-558    1   0.025 NEW  pack     SERIES                5-13  forward module: potting,
      adhesive, fa~
  26ELE-559    1   0.005 NEW  pack     SERIES                 3-8  forward module: string fuse +
      holder
  26ELE-560    1   0.015 NEW  pack     SERIES                5-12  forward module: connector,
      module half
  26ELE-751    1   0.064 NEW  payload  FURNISHED        furnished  SDR core: SoM + carrier
      (interface: 2~
  26ELE-752    1   0.076 NEW  payload  FURNISHED        furnished  SDR core: C2 chain (SMA in,
      SMA out)
  26ELE-753    1   0.222 NEW  payload  FURNISHED        furnished  SDR core: power conditioning
      43 V -> ~
  26ELE-754    1   0.463 NEW  payload  RAW                120-320  SDR tray enclosure, 2 mm Al
      box + lid~
  26ELE-756    1   0.089 NEW  payload  RAW                  30-90  SDR heat sink, milled fins
      (install's~
  26ELE-757    1   0.027 NEW  payload  PRINT                 8-25  SDR ram-air duct, printed
  26ELE-758    1   0.016 NEW  payload  FURNISHED        furnished  SDR core: RX protection, GNSS
      and C2 ~
  26E-703-1    2   1.186 MOD  payload  FURNISHED        furnished  mast-gimbal LRU (2), three
      mast LRUs ~
  26ELE-761    2   0.132 NEW  payload  RAW                 88-235  pylon fuse adapters (2):
      spigot, sock~
  26ELE-781    2   0.011 NEW  avionics -                    13-15  identification radios:
      E22-400T30S (4~
  26ELE-782    1   0.003 NEW  avionics -                      2-4  identification host: ESP32-C3
      board w~
  26ELE-783    3   0.032 NEW  avionics -                     5-16  identification whips: 433 MHz
      helical~
  26ELE-784    3   0.027 NEW  avionics -                     9-20  identification converters 12
      V to 5 V~
  26ELE-785    1   0.095 NEW  avionics -                      4-9  identification harness set
      R1-R7: fee~
  26ELE-786    2   0.012 NEW  avionics -                     5-14  identification film heaters
      with ther~
  26ELE-787    1   0.298 NEW  avionics -              2,673-8,018  mesh node: Silvus
      StreamCaster 4400 E~
  26ELE-788    2   0.040 NEW  avionics -                    27-80  mesh whips (2): 0.25 m
      quarter wave a~
  26ELE-789    1   0.114 NEW  avionics -                    22-53  mesh harness M1-M4: two coax
      runs, th~
  26E-704-1    1   0.332 MOD  payload  FURNISHED        furnished  dorsal-mast DOM LRU:
      furnished
  26ELE-771    1   0.023 NEW  payload  -                      2-4  DOM doubler pads (4 plies,
      bonded und~
  26ELE-911    1   0.024 NEW  env kit  SERIES               25-70  SDR tray heater film + NTC
      (env)
  total 92 lines, 62.688 kg
  FX re-base (cells, motor: EUR = USD source / 1.1225; parent column at 1.1367, x1.01265):
  id          qty    parent EUR lo-hi    re-based EUR lo-hi     delta EUR lo/hi
  26E-501     216   4,184.0-9,762.8       4,237.0-9,886.3       +52.9/+123.5   
  26E-410       1     461.7-1,154.3         467.6-1,168.9        +5.8/+14.6    
  26ELE-551    36     697.3-1,627.1         706.2-1,647.7        +8.8/+20.6    
  cell pack         4,881.4-11,389.9      4,943.1-11,534.0      +61.8/+144.1   
  motor               461.7-1,154.3         467.6-1,168.9        +5.8/+14.6    
  every other parent price is a native-EUR band (ASSUMED or EUR-quoted) and is not re-based.
  stab's stiffened pylon base (plate 12 plies, pad 8 plies, 0.093 kg) adds EUR 13-22 per
      aircraft (stab.variant_cost): material EUR 8.2-14.5, inside BOM line 26ELE-761's price
      band, plus 0.08 h of layup = labour EUR 5-7, inside the payload group's hours (not in the
      line's band).

========================================================================================
4. SUPPLIER IDENTITIES: what each status means and where the price comes from
========================================================================================
  Al_machined RAW       6061-T6 machined to print (CNC shop)
                        price: ASSUMED, class band
  Al_sheet    RAW       6061-T6 sheet 2 mm, folded/welded box to print
                        price: ASSUMED, class band
  FURN        FURNISHED integrator-furnished LRU: interface and mass only
                        price: no price: not the manufacturer's
  avionics    SERIES    NVIDIA Jetson Orin NX module on a carrier + FC + GNSS + air data + RC
                        price: ASSUMED, parent class band
  bms         QUOTE     custom board around the TI BQ76952 (3S-16S monitor IC) + contactor
      driver
                        price: ASSUMED, PCBA quote class
  boom        SERIES    roll-wrapped carbon tube, supplier cure, to R-LAM-10
                        price: ASSUMED, parent class band
  captive     SERIES    PEM CLS-M4 self-clinching nut class + quarter-turn receptacle
                        price: ASSUMED
  cell        QUOTE     Si-anode 21700, 370 Wh/kg class: no catalogue part; price at 3x Molicel
      I~
                        price: P45B USD 6.99 CITED (18650batterystore.com, 2026-09-27, a sale
                            pr~
  circ        SERIES    Amphenol / LEMO size-9 circular, 7-pin, IP67 (LEMO 0B series class)
                        price: ASSUMED
  coax        SERIES    Times Microwave LMR-200-UF (pay COAX_CLASS)
                        price: ASSUMED
  collector   RAW       Ni201 strip 0.15 mm, 99.6 % + Cu-ETP 0.2 mm bridge, cut to drawing
                        price: ASSUMED, stock class
  connector   SERIES    Amass XT90-S (anti-spark) pair
                        price: ASSUMED, distributor list class
  cutter      SERIES    pyrotechnic reefing cutter, 1 s-class delay (Pioneer Aerospace/Vector
      Aer~
                        price: ASSUMED, parent class band
  esc         QUOTE     200 g class HV ESC, 14S, 150 A continuous: quote
                        price: ASSUMED, parent class band
  fastener    SERIES    ISO 7380 / DIN 912 A2-70 / A4-70 stainless, per drawing
                        price: ASSUMED
  foam        SERIES    closed-cell PE foam 5 mm (Zotefoams Plastazote LD33 class)
                        price: ASSUMED
  fuse        SERIES    Littelfuse MIDI 0498 series, 58 V DC (rated for the 12S bus; confirm the
      ~
                        price: ASSUMED; NOT the 0287 ATO blade: that family is 32 V DC
                            (littelfu~
  heater_film SERIES    Kapton polyimide film heater, Omega KHLV series, custom shape
                        price: ASSUMED
  holder      PRINT     PA12-CF plate printed to drawing (MJF/SLS service bureau)
                        price: ASSUMED, service-bureau class
  motor       QUOTE     scaled T-Motor U11 II class (U11 II cited USD 349.90, irlock.com,
      2026-09~
                        price: parent MOTOR_QUOTE_FACTOR on the cited U11 II price
  pin         RAW       6061-T6 wire dia per lam.PIN_D, cut and gauged
                        price: ASSUMED
  pitot       SERIES    heated pitot-static probe, 12 V, class figure (env)
                        price: ASSUMED, parent class band
  potting     SERIES    3M Scotch-Weld DP420 (structural epoxy)
                        price: ASSUMED
  prop        QUOTE     folding 32 in x 3-blade, 0.9 pitch ratio: bespoke, quote
                        price: ASSUMED, parent class band
  rec_cloth   SERIES    MIL-C-7020 Type I, 1.1 oz ripstop nylon
                        price: ASSUMED, parent class band scaled on mass
  rec_cord    SERIES    MIL-C-5040 Type II nylon cord
                        price: ASSUMED, parent class band
  rec_web     SERIES    MIL-W-4088 Type IV nylon webbing, 1 in
                        price: ASSUMED
  servo       SERIES    UAV industrial servo, 150 g class, -40 C rated (dyn's SERVO_CLASS)
                        price: ASSUMED, parent class band (dyn)
  sma         SERIES    SMA bulkhead jack, 50 ohm, IP67 (Amphenol RF class)
                        price: ASSUMED
  umbilical   SERIES    ground-power connector + lead, ops's rating
                        price: ASSUMED, parent class band
  wire        SERIES    M22759/32 (PTFE, silver-plated copper) hook-up wire, gauge per run
                        price: ASSUMED
  identity read on a dated page (no price taken from it):
    fuse littelfuse.com ATO 287 page: 32 V DC, so the 58 V family is chosen instead (2026-10-04)
    bms ti.com/product/BQ76952: the 3-16 series monitor (2026-10-04)
    potting farnell.com 3M Scotch-Weld DP420 cartridge listing (2026-10-04)
    connector gator-rc.com Amass XT90-S anti-spark pair listing (2026-10-04)
  CITED prices in this file: P45B USD 6.99 (18650batterystore.com, 2026-09-27) and the T-Motor
      U11 II USD 349.9 (irlock.com, 2026-09-27), both read from the parent and converted here at
      1.1225 (P45B EUR 6.227, U11 II EUR 311.71; the parent's 6.149 and 307.82 at 1.1367).

========================================================================================
5. TOOLING: reused, modified, struck and new
========================================================================================
  class    qty group           EUR lo-hi  tool
  REUSED     4 mould     11,087-25,869    wing shell moulds, 3.08 m^2 each
  MODIFIED   2 mould      2,407-5,616     pod half moulds, 1.34 m^2 each
  REUSED     2 mould      1,462-3,412     h-tail moulds, 0.81 m^2 each
  REUSED     2 mould        712-1,660     fin moulds, 0.40 m^2 each
  REUSED     1 mould        324-755       pack enclosure box mould, 0.36 m^2 each
  REUSED     1 tool/jig     800-1,500     glass layup table 2.4 x 1.2 m (ribs, pads, bulkhead~
  REUSED     2 tool/jig   1,200-3,000     web mandrels, aluminium C, tapered (front, rear)
  REUSED     1 tool/jig     500-1,200     frame mandrel set (pod ring frames)
  REUSED     1 tool/jig     400-900       keel mandrel
  REUSED     1 tool/jig     200-500       boom-socket / tail-post mandrel
  REUSED     1 tool/jig   2,500-6,000     wing assembly jig (handed saddles, root and tip gau~
  REUSED     1 tool/jig   1,500-3,500     root-fitting drill jig (wing and pod halves drilled~
  REUSED     1 tool/jig   3,000-7,000     tail incidence + boom alignment jig (the 0.1 deg to~
  MODIFIED   1 tool/jig   2,000-5,000     pod / carry-through assembly jig
  REUSED     2 tool/jig   1,200-3,000     drill jigs: catapult shoe, motor bulkhead
  DELETED    1 tool/jig     600-1,500     drill jig, turret ring
  REUSED     1 tool/jig  12,000-30,000    post-cure oven, interior >= 3.64 m, 100 C +/-3 K
  REUSED     1 tool/jig   1,500-4,000     vacuum pump + manifold + gauges
  REUSED     1 pack li~   2,000-8,000     cell grader, 48 channels
  REUSED     1 pack li~   2,500-8,000     DC-inverter spot welder + weld heads + pull tester
  REUSED     1 pack li~     800-2,000     ESD workstation: mats, wrist straps, monitor, ioniz~
  REUSED     1 pack li~   1,500-4,000     battery fire cabinet, AVD extinguisher, sand trays
  REUSED     1 pack li~     800-2,500     insulation tester (500 V) + hi-pot
  REUSED     1 pack li~   1,500-4,000     12S pack cycler 30 A + blast screen
  REUSED     1 pack li~     600-2,000     thermal camera (weld and cycler watch)
  REUSED     1 test rig   3,000-8,000     whiffletree proof-load rig + load cells + tip trans~
  REUSED     1 test rig     800-2,000     catapult-shoe pull rig
  REUSED     3 test rig     600-1,500     three-point weighing scales (CG)
  REUSED     1 test rig     300-800       digital inclinometer, 0.01 deg resolution
  NEW        1 mould        400-1,000     closure-panel mould, 0.073 m^2 face (disc + ring-fr~
  NEW        1 mould        400-1,000     forward-module enclosure box mould (male), 0.144 m^2
  NEW        1 tool/jig     600-1,500     closure-panel bond jig: panel held flush to the OML~
  NEW        1 tool/jig     800-2,200     tray jig: hangers and pad doublers bonded and drill~
  NEW        1 tool/jig   1,500-4,000     forward-module fixture: 3 x 12 cell holder stack, w~
  NEW        1 test rig   1,200-3,500     pylon fuse calibration rig: pull rig, 100 N load ce~
  NEW        1 test rig   2,500-7,000     GNSS-port isolation test fixture: shielded fixture,~
  NEW        1 tool/jig     300-800       pylon pad angle gauge: ground plate, gauge blocks, ~
  NEW        1 tool/jig     150-400       DOM pad bonding template: 4 doubler pads located to~
  REUSED    total EUR 52,784-135,097
  MODIFIED  total EUR 4,407-10,616
  DELETED   total EUR 600-1,500
  NEW       total EUR 7,850-21,400
  tooling NRE EUR 8,291-24,054: the new tools EUR 7,850-21,400 plus rework of the modified tools
      EUR 441-2,654; same tools from scratch EUR 65,041-167,113; 9 new tools, 139 h to make.

========================================================================================
6. HOURS AND THE BUILD SEQUENCE
========================================================================================
  group                     hours
  airframe                  137.7
  pack                       33.1
  propulsion                  7.0
  payload                    14.5
  avionics                   26.6
  recovery                    6.0
  env kit                     4.0
  touch hours: first 274.4 h, tenth 160.0 h; pack line 28.9 h (elapsed 242.6 h); laminating 74.1
      h; assembly 123.2 h
  critical path 16.27 working days at 8 h and 2 on the bench (the 26E: 14.96)
  op     days  start    end  slack crit  work
  M1     2.21   0.00   2.21   1.69       wing shells, 4 moulds: layup, RT cure, post-cure,
      demould
  M2     2.20   0.00   2.20   2.73       pod halves, 2 moulds
  M3     2.19   0.00   2.19   3.67       h-tail shells, 2 moulds
  M4     4.34   0.00   4.34   1.52       fins and rudders, 2 moulds x 2 pulls
  M5     3.90   0.00   3.90   0.00 *     webs, ribs, pads, frames, bulkheads, keel, sockets on
      the~
  B1     2.00   0.00   2.00   3.86       booms: bought tubes received, sockets bonded
  P1    10.11   0.00  10.11   2.82       pack line: grade, 7-day rest, sort, weld, assemble,
      end-o~
  M6     2.19   0.00   2.19   5.21       closure panel on its mould: layup, RT cure, post-cure
  M7     2.90   0.00   2.90   2.04       hangers, pads, tray floor, pylon plates, DOM doubler on
      t~
  M8     2.19   0.00   2.19  14.08       forward-module enclosure on its box mould
  A1     3.53   3.90   7.43   0.00 *     wing close-out: webs, ribs, pads, shells bonded; RT +
      bon~
  A2     2.47   3.90   6.37   1.03       pod close-out: halves, frames, bulkheads, keel,
      carry-thr~
  A3     1.08   6.37   7.45   1.03       closure panel bonded in the well on its jig; RT cure
  A4     0.19   7.43   7.62   0.00 *     root fittings drilled and reamed in the jig
  A5     2.62   4.34   6.97   1.52       tail group in the incidence jig; bond cure
  A6     0.87   7.62   8.49   0.00 *     wing-body fillet; ailerons; hatches
  A7     1.36   8.49   9.84   0.00 *     paint and cure
  I1     3.09   9.84  12.93   0.00 *     integration: harness, avionics, SDR tray, pylons, DOM,
      pr~
  I2     0.50  12.93  13.43   0.00 *     pack(s) fitted, final assembly, rigging and control
      throws
  T1     2.84  13.43  16.27   0.00 *     acceptance test, 91 lines

========================================================================================
7. GD&T AND TOLERANCE STACKS
========================================================================================
  14 callouts (9 kept from the 26E, 5 new; the turret ring is struck).
  wing root fittings 4 x M8 holes, H 8.05 mm        position at MMC to A-B-C
    dia 0.050 mm
  wing root rib      chord line                     angularity to A
    +/-0.10 deg (1.50 mm over the root chord)
  boom sockets       bore axis over 58 mm           angularity to A (pitch), jig-bonded
    0.058 mm zone
  tail posts / h-ta~ chord line, c 363 mm           profile to the incidence jig
    0.37 mm over the chord
  catapult shoe      4 x M8, H 8.05 mm              position at MMC to A-B-C
    dia 0.050 mm
  catapult shoe      guide axis                     parallelism to B (yaw)
    +/-0.2 deg
  catapult shoe      station x                      position to C
    +/-2 mm
  prop bulkhead      motor face, PCD 60 mm          perpendicularity to the thrust axis
    0.26 mm zone (0.25 deg)
  prop bulkhead      4 x M5 on PCD, H 5.05 mm       position at MMC to the thrust axis
    dia 0.025 mm
  closure panel      OML step at the lip, all round profile of a surface to the OML dat~
    0.826 mm allowed (lam W_FLUSH_ALLOW); stack worst 0.80 mm, RSS 0.41 mm
  pylon pad, each w~ slew axis (pad normal)         angularity to the wing reference pl~
    1.94 deg for the shop (RSS), of pay.STOW_TOL_DEG 2.0 deg
  SDR tray / hangers tray station x on the keel bu~ position to datum C
    +/-0.73 mm RSS shop, allowance +/-104 mm (CG band), pay asks +/-10 mm
  DOM pad            pad flatness, pod crown        flatness of the bonded doubler face
    0.50 mm seal take-up (ASSUMED); stack worst 0.499 mm, RSS 0.33 mm
  forward module     outer box in the well          size, with clearance to the pod's i~
    W 168.8 mm; gap 63.39 mm nominal, 60.19 worst
  stacks: available less the nominals; worst case subtracts every tolerance; RSS in
      root-sum-square.
  chain             avail mm   nominal     worst       RSS  closes
  module width       232.185   168.800    60.185    61.570  yes
  module length      312.000   305.000     4.700     5.633  yes
  panel flush          0.826     0.000     0.026     0.420  yes
  pad angle         1936.492     0.000   807.310  1302.044  yes
  tray position      103.801     0.000   102.501   103.069  yes
  DOM pad              0.500     0.000     0.001     0.169  yes
  tray station allowance 103.8 mm against the pay CG tolerance of 10.0 mm (pay R-pay-LE-1); pad
      angle budget 1.94 deg; the DOM pad stack closes by 1.2 um.

========================================================================================
8. ACCEPTANCE TEST: every line, with its limits
========================================================================================
  91 lines: 26 unchanged, 30 re-limited, 35 new; 45.5 h. A line with one number is a one-sided
      limit.
  id              lo        hi unit  cls   item
  ATP-1        59.55     65.82 kg    RESET aircraft mass, full set, pack fitted
  ATP-2        42.36     46.82 kg    RESET aircraft mass, both pack modules removed
  ATP-3       0.1265    0.3765 MAC   RESET CG, full set (x/MAC)
  ATP-4       0.1265    0.3765 MAC   RESET CG, masts removed (workshop fit), DOM on (x/MAC)
  ATP-5         1457      1516 N m   RESET wing proof +4.54 g: applied root moment, one wing
  ATP-6        79.19     132.9 mm    RESET tip deflection at +4.54 g
  ATP-7            -     2.659 mm    RESET permanent tip set after unloading
  ATP-8       -66.85    -39.82 mm    RESET tip deflection at -2.28 g
  ATP-9        6.265     7.657 Hz    RESET GVT: wing first bending
  ATP-10       4.847     5.924 Hz    RESET GVT: tail heave on the booms
  ATP-11        3681      3755 N     RESET catapult shoe pull, proof at limit
  ATP-12           -       0.1 mm    COMMO catapult shoe permanent set
  ATP-50       5.314     6.519 mm    COMMO root lug (fitting pad) cured thickness, each pad (24
      pl~
  ATP-13        -5.6      -5.4 deg   COMMO tail incidence, each boom
  ATP-14         5.9       6.1 deg   COMMO wing incidence, L and R root
  ATP-15           -      0.05 deg   COMMO wing incidence, L-R difference
  ATP-16          19        21 deg   COMMO aileron throw, each direction
  ATP-17          24        26 deg   COMMO elevator throw, each direction
  ATP-18          24        26 deg   COMMO rudder throw, each direction
  ATP-19           -      0.25 deg   COMMO free play, every surface
  ATP-20       241.7     267.1 g     COMMO aileron balance mass, each
  ATP-21          -2         2 %     COMMO cell grading: capacity about the lot median
  ATP-22        4798         - Wh    RESET pack usable energy, +25 C, 0.2 C to cut-off
  ATP-23        3455         - Wh    RESET pack usable energy, -20 C soak, 0.2 C
  ATP-24           1         - MOhm  COMMO insulation, pack +/- to airframe at 500 V DC
  ATP-25           -        20 mV    COMMO series-group voltage spread after balance
  ATP-26       78.48       110 A     RESET BMS over-current trip
  ATP-27       14.63     16.17 kg    RESET main pack module mass (12S18P)
  ATP-28       4.398     5.376 ohm   RESET main pack heater film resistance
  ATP-29           3         7 C     RESET pack heater set-point
  ATP-30          14         - W     COMMO pitot heater power at bus voltage
  ATP-31           -     5.302 Pa    RESET pitot-static leak at 530 Pa
  ATP-32        -0.5       0.5 m/s   COMMO indicated airspeed error, 3 points to V_D
  ATP-38       5.759     6.365 kg    RESET recovery pack mass
  ATP-39           -     5.827 L     RESET packed canopy volume
  ATP-40a       2.95      3.05 s     RESET reefing cutter delay, stage 1 (2 cutters)
  ATP-40b       2.45      2.55 s     RESET reefing cutter delay, stage 2 (2 cutters)
  ATP-40c       6.45      6.55 s     RESET reefing cutter delay, stage 3 (2 cutters)
  ATP-41           8         - m/s   COMMO pilot-chute spring launch velocity
  ATP-42           -        10 s     COMMO airbag pre-fill time to rec's pressure
  ATP-43           -       100 rpm   COMMO motor braked, prop folded after the recovery command
  ATP-44           -     3.471 g mm  COMMO propeller residual unbalance
  ATP-45           -       180 s     COMMO pack swap, no tools
  ATP-46       139.4         - N     RESET static thrust, full power, SL-corrected
  ATP-47           -         3 dB    RESET GNSS C/N0 loss, SDR core keyed in each EMCON state
  ATP-48           -         1 %     COMMO C2 packet loss at 100 m with 10 dB inserted
  ATP-49           -         5 deg   COMMO magnetometer deviation, motor at cruise current
  FF-2             -     2.319 m/s   RESET mean crosswind at launch
  FF-1             -        10 m/s   COMMO mean surface wind at launch
  FF-3             5        45 C     COMMO pack temperature at launch
  FF-4            95         - %     COMMO state of charge at launch
  FF-5             8         - %     COMMO climb gradient after release
  FF-6        -5.128    -1.128 deg   RESET cruise elevator trim
  FF-7          1074      1454 W     RESET station power at V_C
  FF-8           270       310 m     RESET recovery deployment height AGL
  FF-9          4.28     5.231 m/s   RESET sink under canopy, design field
  PAY-1       0.9084     1.004 kg    NEW   SDR tray delivered mass: core, enclosure, sink, duct
  PAY-2         0.19      0.21 m     NEW   SDR tray CG, x from datum C
  PAY-3       0.6258    0.6916 kg    NEW   pylon mass each: furnished LRU + adapter
  PAY-4            -    0.2429 m     NEW   pylon LRU CG offset from the pad centre, x or y
  PAY-5       0.3375     0.373 kg    NEW   DOM mass: furnished LRU + doubler pads
  PAY-6           36      50.4 V     NEW   bus voltage at the SDR converter input, EMCON-3
      surge, ~
  PAY-7            -     0.432 V     NEW   bus ripple at the converter input, EMCON-3 surge
      (peak ~
  PAY-8            -     9.333 A     NEW   inrush current at tray power-up
  PAY-9           70         - dB    NEW   GNSS-port isolation, mast port to GNSS port, stated
      tes~
  PAY-10          60         - dB    NEW   C2-port isolation, mast port to C2 port, stated test
      so~
  PAY-11           -      0.05 s     NEW   interlock: TX inhibit on the ground / launcher: PA
      cont~
  PAY-12           -      0.45 s     NEW   interlock: EMCON-0 hard line: PA contactor opens by
      rel~
  PAY-13         108       112 C     NEW   interlock: PA over-temperature trip threshold, each
      PA ~
  PAY-14        35.5      36.5 V     NEW   interlock: pack under-voltage trip threshold at the
      con~
  PAY-15          -2         2 deg   NEW   interlock: gimbal stow switch, azimuth aft and
      elevatio~
  PAY-16        40.1      80.2 N     NEW   pylon ground-strike fuse: breakaway pull, upward,
      each ~
  PAY-17       20.17         - N     NEW   pylon fuse: no release at the flight-up ultimate
  PAY-18      0.3405    0.3473 Nm    NEW   pylon pad: slew-torque reaction proof about the slew
      ax~
  PAY-19           -       0.1 deg   NEW   pylon pad: permanent rotation after the torque proof
  PAY-20           -        85 C     NEW   SDR tray thermal soak, +50 C ambient, EMCON-0, 1 h,
      gro~
  PAY-21       282.7     288.4 N     NEW   closure panel bond and fasteners: pull to the
      landing-s~
  PAY-22           -    0.8264 mm    NEW   closure panel flushness: OML step at the lip, all
      round
  PAY-23           -     1.936 deg   NEW   pylon pad angle to the wing reference, each wing
  PAY-24           -     103.8 mm    NEW   tray station x against the keel bulkhead
  PAY-25           -       0.5 mm    NEW   DOM pad flatness, pod crown
  PAY-26       18.25     18.62 N     NEW   DOM pull-through, per bolt, held 3 s
  FM-1         2.568     2.838 kg    NEW   forward module mass (12S3P, 36 cells)
  FM-2         690.9         - Wh    NEW   forward module usable energy, +25 C, 0.2 C to cut-off
  FM-3             -     1.143 V     NEW   module-to-module voltage difference before joining
  FM-4             -     9.529 %     NEW   module-to-module state-of-charge difference before
      join~
  FM-5             -     0.016 ohm   NEW   module-to-module link resistance, end to end
  FM-6         19.61     23.97 ohm   NEW   forward module heater film resistance
  FM-7             -       500 s     NEW   forward module swap, no tools
  LE-1         565.4     576.8 N     NEW   tray hangers: proof at the forward crash case,
      ultimate
  LE-2         245.9     250.8 N     NEW   tray bolts: launch cycle load, aft, 100 cycles then
      ins~

========================================================================================
9. COST: ROM, in-house scope (furnished payload LRUs carry no price)
========================================================================================
  group                   bought lo-hi   hours       total lo-hi EUR
  airframe              2,819-5,724      137.7    10,392-17,429     
  pack                  5,726-13,463      33.1     7,547-16,277     
  propulsion              914-2,331        7.0     1,299-2,926      
  payload                 248-673         14.5     1,045-1,905      
  avionics              5,616-15,292      26.6     7,081-17,556     
  recovery              2,823-7,524        6.0     3,153-8,034      
  env kit                 275-720          4.0       495-1,060      
  ATP + first-flight        0-0           45.5     2,502-3,868      
  first unit          EUR 33,516 / 51,285 / 69,055  (lo / mid / hi)  USD mid 57,568
  lot-of-10 average   EUR 27,237 / 42,392 / 57,547  (lo / mid / hi)  USD mid 47,585
  tenth unit          EUR 24,333 / 38,246 / 52,159  (lo / mid / hi)  USD mid 42,931
  against the 26E first unit EUR 58,395 / 100,194 / 141,993: change -48,909 mid. The 26E bought
      its turret and Starlink; the LE's payload is furnished.
  FX re-base of cells + motor to 1.1225: first unit +68 / +113 / +159 EUR (at the parent's
      1.1367: 33,448 / 51,172 / 68,896); lot-of-10 average +101 mid. The 26E column stays the
      parent's frozen figures at 1.1367, so +113 of the mid change is currency, not design.
  P45B at its regular USD 9.99 (+43% on the cell band): first unit mid +3,536 EUR (+6.9%).
      Information only: a low-cost part, the builder sources it at the best available price, no
      design action (owner ruling 2026-10-06).
  NRE of the derivative EUR 71,551-193,054 (from scratch 191,201-498,313); qualification EUR
      19,040-55,100.
  lot of 10, all-in per unit, derivative EUR 34,392-76,852; from scratch 46,357-107,378.
  FURNISHED rows (interface and mass only):
    26ELE-751   1 x   0.064 kg  SDR core: SoM + carrier (interface: 24/12/5 V, CAN, Ethernet, 4
        x~
    26ELE-752   1 x   0.076 kg  SDR core: C2 chain (SMA in, SMA out)
    26ELE-753   1 x   0.222 kg  SDR core: power conditioning 43 V -> 24/12/5 V (36-50 V in, 3
        fus~
    26ELE-758   1 x   0.016 kg  SDR core: RX protection, GNSS and C2 filters + limiters (SMA in,
        ~
    26E-703-1   2 x   1.186 kg  mast-gimbal LRU (2), three mast LRUs each: furnished
    26E-704-1   1 x   0.332 kg  dorsal-mast DOM LRU: furnished

========================================================================================
10. HAND-OVER: what the shop reads first
========================================================================================
This package lets a shop that has never seen the Fischer 26E build the 26E-LE. Read it as three
layers. The FROZEN 26E drawings are the numbered drawings in the parent (`fischer26e_mfg.py`,
section 2, and its page `out/pages_fischer26e_mfg.md`); `FROZEN-26E-MANIFEST.txt` pins them by
checksum and nothing in this package edits them. Every part this file calls COMMON is a frozen
26E part under its own number. MODIFIED parts carry the same number with a dash (26E-211-1); NEW
parts are numbered 26ELE-nnn and listed in the delta tree.

WHAT TO ORDER FIRST. Order by lead time, longest first (weeks, ASSUMED until a supplier quotes):
Si-anode 21700 cells 20-30; drive motor 12-20; folding propeller 10-16; integrator-furnished
LRUs: gimbals 8-16; carbon twill and UD 4-8. The furnished LRUs (mast gimbals, DOM, the SDR
core's internals) come from the integrator, not from you: send the integrator the interface rows
of the BOM on day 1 and ask for the date. They carry no price in your cost. Every supplier part
number marked SERIES is a catalogue family: confirm the ordering suffix against the maker's page
before you raise a purchase order; those marked QUOTE have no catalogue part.

WHAT TO MAKE FIRST. The moulds, in this order: the pod half moulds (they are the bottleneck, 104
h per pull, and they now carry the closure-panel land), the wing shell moulds, the tail moulds,
then the small tools: the closure-panel mould (5 cm^2 of panel), the closure-panel bond jig, the
tray jig, the forward-module fixture and box mould, the pylon fuse calibration rig and the
GNSS-port isolation fixture. 9 tools are new, 3 are modified, one is struck (the turret-ring
drill jig); 53-135 k EUR of the parent's tooling is reused as it is.

WHAT TO MEASURE BEFORE THE FIRST LAYUP. (1) The oven: soak uniformity within +/-3 K at the last
hold and the interior length (3.64 m or more). (2) The resin: pot life against the worst mould,
59 min of wet layup for a 120 min pot life; the room at 18-30 C, RH below 60%. (3) A cured-ply
coupon: thickness within +/-10%. (4) Each mould's face against its OML gauge within 0.3 mm; the
panel mould and the pod lip together decide the flush step (0.826 mm allowed). (5) The vacuum
bag: leak-down under 5 kPa in 5 minutes. (6) The three-point scales with a known mass. (7) One
printed holder and one pylon pin wire against the drawing: the pin diameter (0.42 mm) sets the
breakaway pull.

THREE NUMBERS TO CALL THE DESIGNER ABOUT, if they miss: (1) WEIGHED MASS AND CG: The weighed
aircraft is outside 59.6-65.8 kg, or its CG outside 0.126-0.376 MAC (ATP-1, ATP-3). A surplus
kilogram at the tray station moves the CG 0.031 MAC forward; the band has about 4.1 kg of room
before the forward bound. The BOM weighs 62.69 kg; layer 1 closed at 61.41 kg. (2) WING TIP
DEFLECTION AND FIRST BENDING FREQUENCY: The tip deflection at +4.54 g is outside 79-133 mm, or
the GVT's first bending outside 6.26-7.66 Hz (ATP-6, ATP-9). The band is flutter's, set by the
skin modulus scatter of +/-10%; outside it the laminate is not the one the structure was checked
on. Stop before the next wing is laid. (3) PYLON BREAKAWAY PULL: A pylon fuse releases outside
40.1-80.2 N (PAY-16). Release goes with the square of the pin diameter: about 0.27 N per
micrometre. Below the band a gust can drop a gimbal; above it the pylon does not protect the
wing on a rolled touchdown (sd R-SD-LE-3). The panel step (PAY-22, 0.826 mm) is the runner-up.

THE ACCEPTANCE SEQUENCE, in the order the aircraft is built: 1 Incoming: cells (OCV, IR),
furnished LRUs (mass, CG, connector fit), printed holders, pin wire gauge, textiles'
certificates. 2 Laminates: coupons per lam, then every part on its drawing; ATP-50 pad
thickness; panel flushness checked on the bond jig (PAY-22). 3 Pack line: ATP-21 grading,
ATP-24..29, FM-1..6 before the modules are joined; ATP-22/23 on the joined 21P. 4 Weighing:
ATP-1..4, PAY-1..5 with the tray weighed before it is installed. 5 Structure: ATP-5..12 (proof,
deflection, GVT, shoe pull); LE-1, LE-2 on a sacrificial tray; PAY-21, PAY-26. 6 Rigging:
ATP-13..20 incidence, throws, free play, balance masses; PAY-23, PAY-24, PAY-25. 7 Payload
interfaces: PAY-6..10 bus, ripple, inrush, port isolation; PAY-11..15 each interlock; PAY-16..19
pylon; PAY-20 soak. 8 Recovery and propulsion: ATP-38..46, FM-7. 9 First-flight card: ATP-47..49
then FF-1..FF-9 on the day. Every one of the 91 lines has a number; a line with one number is a
one-sided limit.

TWO THINGS THE SHOP CANNOT FIX. The tray's +50 C ground soak (PAY-20) exceeds its case limit in
still air with the sink and duct as drawn, so it is run with a ground-support fan of at least
1.0 m/s on the duct inlet (a ground rule, no aircraft mass); and the weighed aircraft will be
1.28 kg heavier than layer 1's closure, at 3 forward strings against layer 1's 4. Both are the
designer's, and both are printed again in the findings.


========================================================================================
11. DELTA AGAINST THE 26E
========================================================================================
  quantity                                              26E             26E-LE
  aircraft mass at the BOM [kg]                       61.61              62.69
      cause: turret and Starlink out; gimbal pylons, DOM, SDR tray, 252-cell pack in (statement:
          fischer26ele_mass.COMPOSED)
  drawings in the tree [-]                               74                116
      cause: 46 new, 21 re-issued -1, 4 struck, 49 unchanged
  BOM lines [-]                                          52                 92
      cause: new tray, panel and forward-module lines; turret and Starlink lines struck
  cells in the pack [-]                                 216                252
      cause: the forward module adds 36 cells
  acceptance lines [-]                                   61                 91
      cause: 35 new, 30 re-limited, 5 struck with the turret
  acceptance hours [h]                                30.50              45.50
      cause: per-line time from the parent's rule, times the longer list
  GD&T callouts [-]                                      11                 14
      cause: turret ring struck; panel, tray, pads, DOM plate, module added
  tooling, all kept + new [EUR]              57,791-147,213     65,041-167,113
      cause: moulds and jigs reused; 9 new tools; turret drill jig struck
  tooling NRE, new + modified [EUR]                     0-0       8,291-24,054
      cause: 9 new tools EUR 7,850-21,400 plus rework of 3 modified tools EUR 441-2,654 (the
          parent tooling is paid for)
  laminating hours, one set [h]                       58.14              74.10
      cause: panel, tray and hanger laminates added
  pack-line hours [h]                                 21.18              28.88
      cause: 252 cells, not 216; the forward module is built on the same line
  assembly hours [h]                                 113.67             123.21
      cause: pylon, panel, tray, SDR and DOM fitting added; turret fitting struck
  touch hours, first unit [h]                        223.50             274.44
      cause: sum of the above plus the longer test
  touch hours, 10th unit [h]                         130.26             159.95
      cause: parent learning-curve rules
  build calendar, one unit [d]                        14.96              16.27
      cause: critical path through the longer test; the forward module is parallel
  unit cost, first, in-house scope [EU~      58,395-141,993      33,516-69,055
      cause: the parent's turret and Starlink purchases are out; payload LRUs are furnished and
          unpriced; cells and motor re-based to 1.1225 USD/EUR (+113 EUR mid; the 26E column is
          at the parent's 1.1367)
  unit cost, lot-of-10 average [EUR]         50,030-123,655      27,237-57,547
      cause: same, with the parent's learning rules
  qualification [EUR]                        44,560-121,400      19,040-55,100
      cause: recovery, pack and structure tests carried; PAY/FM lines added
  engineering [EUR]                          48,840-125,800     44,220-113,900
      cause: drawing work over the re-issued and new sheets

========================================================================================
12. REQUIREMENTS
========================================================================================
  R-mfg-LE-1  PASS  BOM mass equals the composed mass statement, row by row, and so the composed
      MTOW
      acceptance: |BOM - statement| <= 1e-06 kg;  value: 0.00e+00 kg
  R-mfg-LE-2  PASS  every parent drawing is classified exactly once as COMMON, MODIFIED or
      DELETED
      acceptance: 74 drawings, sum of the three classes equals it;  value: 74 of 74
  R-mfg-LE-3  PASS  the derivative reuses the 26E airframe: COMMON + MODIFIED share of the LE
      mass
      acceptance: >= 0.80;  value: 0.891
  R-mfg-LE-4  PASS  every new tolerance chain closes at its worst case
      acceptance: worst-case gap > 0 in all six stacks;  value: smallest worst-case margin 1.23
          um
  R-mfg-LE-5  PASS  no priced payload LRU: furnished rows carry interface and mass only
      acceptance: 0 furnished rows with a price;  value: 0
  R-mfg-LE-6  PASS  every supplier part number carries a status and a dated basis
      acceptance: 0 part numbers without a status row;  value: 0
  R-mfg-LE-7  PASS  acceptance list: every line has a numeric band, no turret or Starlink line
      remains
      acceptance: 91 lines, lo <= hi;  value: 91 banded
  R-mfg-LE-8  PASS  build calendar for one unit stays within the 26E's by a bounded factor
      acceptance: <= 1.15 x the 26E;  value: 1.088 x
  R-mfg-LE-9  PASS  first-unit cost falls against the 26E on the in-house scope (mid)
      acceptance: mid LE < mid 26E;  value: 51,285 vs 100,194 EUR
  R-mfg-LE-10  PASS  the hand-over text names every call-the-designer number
      acceptance: 3 items present;  value: 3 present

========================================================================================
13. FINDINGS
========================================================================================
  numbers that contradict layers 1-2 or a sibling (symbol, value; symbol, value; how settled):
    lam.M_PANEL = 0.1134  vs  pd row turret-well closure panel = 0.25: lam owns the panel:
        adopted
    lam.M_PANEL = 0.1134  vs  loft.M_PANEL_LOFT = 0.1986: loft sizes from skin area and frame
        rules; lam from the laminate
    lam.M_HANGERS = 0.07424  vs  install.M_HANGERS = 0.1295: CFRP hangers (lam) adopted over
        aluminium
    install.M_SDR_SINK = 0.08882  vs  pay.M_SINK_ONLY = 0.297: the designed fin stack (install)
        adopted over pay's class figure
    sys.HARNESS_LE_KG = 3.641  vs  pd row harness = 2.13: sys owns the loom; install's nose bus
        is inside it
    sd.X_KEEL_BULKHEAD = 0.371  vs  loft.X_KEEL_BULKHEAD_LOFT = 0.416: jig drawings carry sd's;
        loft to confirm
    pay.X_TRAY = 0.2  vs  loft.TRAY_STATION = 0.195: the tray tolerance chain carries the
        difference
    sys.V_BUS_LOW_LOADED_V = 35.62  vs  pay.V_BUS_CUT_SOFT = 36: ATP bus-sag line uses sys;
        pay's cut-out sits above it
    BOM mass (composed) = 62.69  vs  pd.MTOW = 61.41: layer 1's closure moves when the owners'
        figures are composed
    pd.DP_NOSE (forward strings) = 4  vs  mass.STRINGS_COMPOSED = 3: the BOM follows the
        composed statement
    pd.T_ONSTATION (h) = 3.924  vs  mass.T_ONSTATION_COMPOSED = 3.346: mass: the number F.7LE
        should carry
    sd.M_FWD_TRAY (kg) = 4.271  vs  tray hung mass at the statement's strings = 3.659: sd loaded
        the 4-string tray; its load case is conservative here
    loft.X_KEEL_BULKHEAD_LOFT (m) = 0.416  vs  keel station at the statement's layout = 0.391:
        re-stationed
  OPEN ISSUE (the aircraft, not the shop):
    install.GROUND_FAN_OK = True: the tray case exceeds its limit hot-soaked in silent ground
        standby in still air (install.GROUND_SILENT_OK is False); ATP line PAY-20 is run with a
        ground-support fan on the duct inlet, and the aircraft is not left powered in still air
        at the hot limit: a ground rule for the operator
  PARENT-API FINDING:
    - mfg26e computes every table at import and atp_lines() takes no parameters, so the LE
    acceptance list is re-derived here from the parent's rows by id rather than by call.
    - mfg26e.drawing_tree() returns a fixed list: it cannot be extended by call, so the LE tree
    is the parent's list plus the classification tables here.
    - mfg26e.cost_split() reads module-level hours, so the LE cost is rebuilt here with the
    parent's rates and learning exponents imported.
    - mfg26e mould cost rules have no floor: a small insert prices at near zero, so the
    new-tooling rows here carry a stated minimum (TOOL_MIN_EUR, ASSUMED).
    - the parent prices the suspension line, riser and bridle at zero inside the canopy row, so
    those lines show no cost of their own.
  UPSTREAM FINDING:
    - mass: pd.MASS_ITEMS is replaced row by row by the statement (MASS_DELTAS); the sum differs
    from layer 1's MTOW by +1.276 kg.
    - mass fits 3 forward strings where layer 1 fits 4; pay, sd, lam, install and loft sized the
    tray and module at 4, so their tray loads, stations and tray-structure sizes are
    conservative or off-station here (pay.X_TRAY against the tray at 195 mm centre); they should
    be re-run at 3.
    - loft: its pod mass delta is not adopted here (lam's laminate rules own the pod).
    - install.GROUND_SILENT_OK is False in still air; install.GROUND_FAN_OK is the
    ground-support-fan remedy: see OPEN_ISSUES.
    - sd and loft keel-bulkhead stations differ by 45 mm; the jig carries sd's value.

========================================================================================
14. ASSUMPTIONS
========================================================================================
   1. Prices not cited are ASSUMED: every supplier band in PN (price basis column),
   FASTENER_QT_EUR, ENCL_EUR, SINK_EUR, DUCT_EUR, ADAPTER_EUR, BOLT_TRAY_EUR, FUSE_NOSE_EUR,
   FILM_TRAY_EUR, CIRC_EUR, SMA_EUR, XT_EUR, KEYED_EUR. Only the cell and motor prices are CITED
   (read from the parent, in USD); this file converts them at EURUSD_ECB 1.1225 (2026-10-02,
   ASSUMED until the ECB sheet is refreshed), not the parent's 1.1367; price date 2026-10-04.
   2. Payload LRUs (mast gimbals, DOM, SDR core internals) are INTEGRATOR-FURNISHED: interface
   and mass only, no price; the unit cost here is the in-house scope.
   3. New tooling costs follow the parent's rate rules with a floor TOOL_MIN_EUR (400.0,
   1000.0); modified tooling carries TOOL_MOD_FRAC (0.1, 0.25) of the tool's cost; labour share
   of tooling 0.6.
   4. Fit and build hours for the new work (PANEL_FIT_H 1.0, TRAY_FIT_H 2.0, SDR_BUILD_H 6.0,
   PYLON_FIT_H 1.5, DOM_FIT_H 1.5) are ASSUMED; the forward module's fixed share is
   FWD_FIXED_FRAC 0.5.
   5. Shift model: WORK_H_DAY 8.0 h, CREW_ASSY 2, PAINT_CURE_D 1.0 d, WEEK_FACTOR 1.4 (calendar
   per working day).
   6. Shop tolerances for the new parts (panel mould, bond line, jig flush, preload, pad jig
   angle, adapter, hanger and plate holes, DOM plate flatness, gasket take-up, well edge, tray
   box, bulkhead jig, pad location) are ASSUMED class figures; the stacks in section 7 show
   which one closes last.
   7. Lead times (LEADS) are ASSUMED weeks until a supplier quotes.
   8. Acceptance hours per line follow the parent's per-line rule; the limits come from the
   owners' modules by symbol.
   9. The owners' figures are taken as the statement while fischer26ele_mass is absent; once it
   is present the BOM is wired to its composed rows and the residual per row is printed.
  10. No payload performance is computed here: gain, pattern, EIRP, J/S, ranges, accuracies,
  pointing, tracking and employment are cited by ledger key where the page needs them (CITED
  F.7A).

========================================================================================
SELFCHECK
========================================================================================
  selfcheck passed: 10 requirements, 92 BOM lines, 91 ATP lines; statement source:
      fischer26ele_mass.COMPOSED.
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
