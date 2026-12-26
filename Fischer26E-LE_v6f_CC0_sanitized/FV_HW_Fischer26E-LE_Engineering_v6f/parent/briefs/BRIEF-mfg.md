# BRIEF — module `mfg` : manufacturing plan, tooling, BOM, cost, acceptance tests

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).
(WAVE 2 — you may import `lam`, `loft`, `rec`, `install`, `isr`, `prop` if they exist;
check with a guarded import and say which you found)

## 1. Plan
* Drawing tree; process per part (wet layup in female moulds, vacuum bag, post-cure
  cycle with times and temperatures); tooling list with masses and costs; a shop
  operations list with hours; the pack assembly (cell grading, spot welding, BMS,
  heater film, potting) as its own line with ESD and thermal-runaway precautions.
* GD&T callouts for the interfaces that matter: wing root, boom sockets, the tail
  incidence (sd.I_TAIL_DEG — a tenth of a degree matters), the turret ring, the
  catapult shoe, the prop bulkhead. Stack-ups on the pack bay (cells + holders +
  heater + walls) against the pod's inside width.

## 2. BOM and cost
* Every part with mass, material, source; the pack cells (288 of them) at a stated
  price band; the cooled gimbal band (€22-40k per F.7E); Starlink Mini; the motor, ESC,
  prop; avionics; recovery; the two mast gimbals and dome. Roll up a unit cost and
  compare with the F.7E's "€25,000-45,000" — say plainly what the airframe costs and
  what the pack costs, because a Si-anode pack is not a €500 item.
* Recurring vs non-recurring; a 10-unit lot.

## 3. Acceptance test procedure
* Every line with a number it can be failed against: mass and CG per pd.cg_envelope,
  wing proof load to sd.N_LIMIT_POS with the tip deflection judged against `flutter`'s
  prediction and band (if the module exists; otherwise sd's figure with a caveat),
  control throws, pack capacity at +25 and at -20 C, insulation resistance, the
  heater, the gimbal boresight, the pitot, the parachute pack and cutter test, the
  Starlink sky-view, the catapult shoe pull, RF radiated checks, a first-flight card.

## selfcheck()
BOM mass sums to the composed statement to within a stated tolerance (or the
report says how far off and why); every ATP line has a numeric acceptance; costs
positive; the stack-up arithmetic closes.
