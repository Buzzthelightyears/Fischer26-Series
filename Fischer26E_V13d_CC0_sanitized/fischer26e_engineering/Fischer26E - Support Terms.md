# Fischer 26E — Support and supply terms (revision 13, framework)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

This is the structure of the support offer with every technical quantity filled from the package and every commercial quantity
left to the owner, marked **[owner]**. It is not a contract and has not been reviewed by counsel. A buyer should read it as
"what the package can support" and "what the owner has yet to decide".

## 1. What is supplied

| line | content | state |
|---|---|---|
| the design package | this tree at the revision named on the invoice: source, generated pages, drawings, wiring, SCAD, ArduPlane parameters and Lua, ICD, test plan, QA plan, CM plan, manuals, claims ledger, requirements register | exists; TRL 2 |
| the airframe | per the drawing set and the parts list of `mass`; built to the QA plan; accepted by the 61-line ATP | none built |
| the pack | 12S20P silicon-anode, per `cell`'s measurement specification | no cell measured |
| the recovery set | canopy, cutters, airbag per `rec` | none qualified |
| the ground kit | launcher, chargers, genset, GCS per `ops` and `gcs` | class figures only |
| training | per `out/Fischer26E - Training Syllabus.md` | not delivered |

## 2. Warranty

| item | basis in the package | term |
|---|---|---|
| airframe structure | ATP-5 to -12, -50 passed; fatigue lives in the QA plan (shortest detail well beyond the 1,000-sortie design life by analysis) | **[owner]** sorties or months |
| pack | usable energy at ATP-22 on delivery; fade budget 3.0% of the announcement (`cell`); retirement rule in the manual | **[owner]** cycles; the package supports a cycle-count warranty only after C8 of `cell` is measured |
| recovery set | one deployment per cutter set; repack life per the canopy maker | **[owner]** |
| avionics, turret, radios, Starlink | vendor warranty passed through | vendor terms |
| software (parameters, Lua, Jetson reference) | re-generated from the package; updates per §4 | **[owner]** |

Exclusions the package can state: operation outside the limits table of the operating manual (wind, temperature, field elevation,
icing), loss in the theatre (attrition is modelled in `cost` at 2–10% per sortie and is the buyer's risk unless the owner prices it),
and any article whose build record is incomplete.

## 3. Spares

The consumption the package predicts per station-year (from `cost` at 60% utilisation; the owner sets the stocking level):

| item | per station-year | basis |
|---|---|---|
| airframes (attrition) | 79 / 197 / 394 at 2 / 5 / 10% loss per sortie | `cost` §4 |
| packs | ~39 at the class fade rate (~101 cycles); fewer if C8 measures better | `cost` §3, `cell` |
| reefing cutters | 108 per day of 18 sorties (6 per recovery) | `ops` |
| canopy repacks | one per sortie; replacement at the maker's repack life | `rec` |
| propellers, servos, pitot | not modelled; **[owner]** | — |

Recommended initial stock per station: `ops.STOCK_DAYS` = 7 days of cutters and packs; **[owner]** for the rest.

## 4. Software updates

The parameter set and Lua scripts are regenerated from the package at each revision and carry the revision number; an update is a
new revision passing the five gates (CM plan §2). Delivery channel, cadence and whether updates are included in the price:
**[owner]**. No over-the-air update path exists; the ICD carries the wired paths.

## 5. Response and availability

| service | package basis | term |
|---|---|---|
| technical query on the design | every number is traceable to a module; a query is answered by naming it | **[owner]** working days |
| nonconformance disposition (QA plan §8) | owner's signature required on structural and recovery lines | **[owner]** |
| field support | set-up and operation per the manual and the GCS definition | **[owner]** |
| aircraft availability | `ops` sizes 4 aircraft, 7 packs, 3 chargers per 24 h station in calm air; wind-adjusted in `wind` | availability guarantee: **[owner]**, and only after the field trial |

## 6. Training

Per `out/Fischer26E - Training Syllabus.md`: five seats, the ground crew, the maintainer. Hours are ASSUMED in the syllabus; price and
location **[owner]**.

## 7. Export, licence, ownership

See `Fischer26E - Ownership, Licence and Export Control.md`. No delivery outside Bulgaria is offered until the classification rows there are closed.
The design and software remain the owner's; the buyer receives a licence to operate and maintain, not to reproduce or
redistribute: scope and term **[owner]**.

## 8. What is not offered

No availability guarantee, no attrition replacement at fixed price, no certification support, no detect-and-avoid, no theatre
support, until the owner decides otherwise. This document lists the decisions; it does not make them.
