# Fischer 26E-LE: change log, 2026-11-02 to 2026-11-03 (revisions 5, 6, 6b and V6c to V6f)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

English first, Ukrainian below. Every figure here comes from the package's own modules and gate runs; the
detailed records are `26ELE-HANDOVER-2026-11-02-rev8-11-PORT.md`, `26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`
and `26ELE-BUILD-STATE.md`.

---

## Summary

| revision | date | what changed | effect on the aircraft |
|---|---|---|---|
| 5 | 2026-11-02 | the 26E's revision 8–11 analysis ported onto the 26E-LE: 6 new modules, 6 pages, 6 claims, 2 test classes, requirements register, cell-bench reducer | none to the airframe; new findings (no navigation camera, no fade budget against the floor) |
| 6 | 2026-11-02 | the station is booked on the racetrack hold pattern (legs along the wind), the orbit is the fallback; emit-command behaviour specified | station time 3.376 h → **3.346 h**; floor gap 157 s → **266 s** |
| 6 | 2026-11-02 | a licence notice added to the package in error, without the owner's knowledge, erased and replaced by the proprietary notice | none (text only); frozen-parent manifest re-pinned |
| 6 | 2026-11-02 | hygiene fix: `S_PER_H` imported from the frozen parent in 5 modules instead of a literal | none (module output byte-identical) |
| 6b | 2026-11-03 | every reference to the former organisation removed; sole owner and inventor stated | none (text only) |

Not changed in any revision: MTOW 62.688 kg, 12S21P pack, 4,935 Wh usable, aft static margin 0.1402 MAC,
launcher margin +0.123 kg, the string count, the CG, every growth gate.

Not implemented (declined by the owner on 2026-11-02): the F.7A cluster mass (1.22 kg), the `fcs` yaw-damper gain,
promotion of the planned opened orbit and co-laid plies to mandatory items.

---

## Revision 5: the 26E's revision 8–11 work ported onto the 26E-LE

**Added modules and pages**

| module | what it covers |
|---|---|
| `fischer26ele_nav.py` | navigation and control under GNSS denial |
| `fischer26ele_wind.py` | wind aloft, station holding, availability, fleet |
| `fischer26ele_modes.py` | flight modes, sortie state machine, failsafe matrix, arming without GNSS, MAVLink command set |
| `fischer26ele_ftp.py` | the flight-test plan |
| `fischer26ele_icd.py` | the interface control document |
| `fischer26ele_cell.py` | the cell measurement and acceptance numbers |

Each has a `gen_26ele_<tag>_page.py` generator and a page in `out/`.

**Verification layer:** 6 new claims in `provable_claims.py` (126 total), `TestRevision8Port` (7 tests) and
`TestCellMeasurementPort` (4 tests), new `requirements_register.py` (writes `out/26ELE-REQUIREMENTS.md`),
`cell_bench_reduce.py` (cell bench CSV to package symbols).

**Not ported, by design rule D7:** `aj` (anti-jamming) and `hard` (hardened configuration). Their platform parts
live in `nav`, `modes` and `sys`; their payload-RF content is out of scope.

**Findings this revision made:**
* The aircraft carries no navigation camera, so under GNSS denial position is dead reckoning only: 19.9 km 1-sigma
  at the station's end, recovery zone 43.5 km (R-NAV-LE-8).
* There is no cell-fade budget against the 3.42 h floor: the floor needs more energy than the pack holds at the
  cell's full announced delivery.
* The orbit's load factor was not in the station books (`wind` UPSTREAM FINDING). Closed in revision 6.
* No parameter file, no Lua, no HIL: `modes`/`nav` specify the ArduPilot rows, nothing is written or flown.

---

## Revision 6: the station hold pattern enters the books

**Why.** The owner asked for (1) the orbit's load factor to be carried in the station books and (2) a strategy for
how the aircraft behaves when commanded to emit in wind. The premise "turn into the direction of least turbulence"
was corrected in the modules: steady wind has no quiet direction (the aircraft flies in the air mass; turbulence is
met at airspeed on every heading and is isotropic at station height per MIL-F-8785C). What heading does change is
the base motion the aircraft makes itself: a ground-fixed orbit holds a steady bank, and in wind a bank that swings
every lap. A straight leg carries none of that.

**The pattern.** A racetrack with its legs along the wind: wings-level legs, a 180° turn at the 20° orbit bank at
each end, upwind leg first (the long dwell). On an emit command the aircraft does not re-point: it completes the
turn in progress, emits on the legs, and tells the payload when a turn (degraded window) is in progress. An EMCON-up
command received in a turn is queued to roll-out. The orbit is flown only when the station box will not take the
legs, and then opened to hold the downwind bank.

**Numbers (composed aircraft, 62.688 kg, ISA, clear air, EMCON-2):**

| quantity | level (rev 4–5) | **racetrack (rev 6, booked)** | orbit (fallback) |
|---|---:|---:|---:|
| `mass` station power at the pack, W | 1,158 | **1,168** (lap mean) | 1,234 |
| `mass` station time, h | 3.3763 | **3.3462** | 3.1681 |
| against the 3.42 h floor | −157 s | **−266 s, NOT MET** | −907 s |
| `ops` station power, W | 1,125 | **1,134** | 1,194 |
| `ops` station after calm transit, h | 3.33 | **3.30** | 3.13 |

Pattern: legs 1,817–1,821 m, turns 15.8–15.9 s on a 90 m radius, 13.4–13.7 % of the calm lap turning. In wind
along the legs the lap power does not rise (the slow upwind leg shrinks the turns' share: 13.4 % at 0 m/s, 7.1 % at
the 13.4 m/s hold limit). The orbit's base motion, now quantified in `stab`: at 5 m/s the bank swings 10.7–30.8°
with 2.2 deg/s peak roll rate; at 10 m/s 4.1–41.5° and 4.9 deg/s.

**R-mass-LE-5 remains NOT MET** and remains the owner-accepted deviation of 2026-10-07. Booked on the pattern it
will fly, the aircraft is 266 s under the floor, not 157 s.

**Module changes:**

| file | change |
|---|---|
| `fischer26ele_mass.py` | section 5b `pattern()`, `mission_pattern()`; `T_ONSTATION_COMPOSED` is now the racetrack time, `T_ONSTATION_LEVEL` the rev-4 figure, `T_ONSTATION_ORBIT` the fallback |
| `fischer26ele_ops.py` | `P_LEVEL_W`, `P_TURN_W`, `P_ORBIT_W`; `P_STATION_W` is the lap mean; selfcheck requires `mass` and `ops` to agree on the pattern debit to 2 % |
| `fischer26ele_wind.py` | racetrack table at 0/5/10/13.4 m/s; new R-WIND-LE-6 (racetrack is the planned hold; flight-test pass: leg heading within 10° of wind, bank ≤ 3° RMS on legs, lap power within 5 %) and R-WIND-LE-7 (orbit fallback, opened, announced to payload) |
| `fischer26ele_modes.py` | station state is AUTO / RACETRACK; `PATTERN_STATES` (leg upwind / turn / leg downwind / orbit) with payload messages and the EMCON guard; new R-MODES-LE-9 (HIL proof); `WIND_REALIGN_DEG` 10 (ASSUMED) |
| `fischer26ele_stab.py` | orbit bank from the frozen parent (20°; rev 5 had assumed 30°); `ORBIT_RATE_ROWS` |
| `provable_claims.py` | +2 claims (`LE_WIND_RACETRACK_TURN_FRACTION`, `LE_WIND_RACETRACK_POWER_RATIO`): 128 total |
| `test_26ele.py` | +`TestHoldPatternBooking` (5 tests) |
| pages and documents | wind/mass/ops/modes pages, README (EN/UK), spec, design report, flight-logic pseudocode, file guide, completion status, run-and-verify |

**Licence correction (same revision).** A licence notice that had been added to the package in error, without the
owner's knowledge, was erased from the modules, generators, parent, toolkit, documents and generated pages and
replaced with: *"Proprietary software of Jan
Fischer, Fischer Ventures EOOD, Bulgaria. All rights reserved."* New `PROPRIETARY-NOTICE.md` (EN/UK). README and
RUN-AND-VERIFY licence sections rewritten (EN/UK). Three frozen parent files (`fischer26e_loft.py`,
`fischer26e_mass.py`, `fischer26e_sig.py`) carried the footer string, so `FROZEN-26E-MANIFEST.txt` was re-pinned;
nothing numeric in the parent changed. The parent's loft exports (`out/26e_loft.obj`, `out/26e_station_offsets.txt`)
were regenerated with the new header. The env page, which had no footer at all, now carries it.

**Hygiene fix (same revision).** The first full test run failed one test: `cell`, `ftp`, `modes`, `nav`, `wind`
each defined `S_PER_H = 3600.0` as a literal while importing the parent that owns it. Fixed by
`S_PER_H = float(sys26e.S_PER_H)`; each module re-run and its output compared byte-for-byte with the build
(identical); suite re-run from scratch.

**Gates (revision 6):** frozen manifest 17/17 OK; `build_all.py` 52/52 OK (4,648 s); claims 128/128 VERIFIED;
`test_26ele.py` 86/86 OK (5,507 s, all 26 modules byte-reproducible); audit 35 live contradictions (same as
revision 5, none added); register 238 IDs, 77 cited-but-unattributed.

---

## Revision 6b: sole ownership (2026-11-03)

On the owner's instruction that only Fischer Ventures EOOD, with inventor Jan Fischer, may appear as owner:

* All 90 references to the former organisation removed from sources, documents and generated pages.
* Page banner on 37 generators: `FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // <page>`.
* "every … aircraft" sentences (`idn`, `msh`, HOW-IT-WORKS EN/UK, brief, page) now read "every Fischer 26 family
  aircraft".
* The former external encyclopedia citations (`msh`, design report, spec, mesh-link and owner-toolkit documents,
  pseudocode) now cite "the owner's Fischer 26 technical documentation (Fischer Ventures EOOD)". The quoted figures
  are unchanged and remain CITED claims (D7).
* `PROPRIETARY-NOTICE.md` (EN/UK) adds: *"Inventor and sole owner: Jan Fischer, Fischer Ventures EOOD (Bulgaria).
  No other person or organisation holds any right in this design or package."*

**Gates (revision 6b):** frozen manifest 17/17 OK (no parent change); `idn` and `msh` re-run byte-identical; all 43
pages regenerated; `TestPackageStructure`, `TestSourceHygiene`, `TestFrozenParent`, `TestScopeRule`, `TestPages`,
`TestLicence` 25/25 OK; zero matches for the former organisation's name in any file.

**Left as is:** the generic word "encyclopedia" in the frozen 26E parent (names no organisation; changing it would
alter the frozen parent). The folder/document prefix was renamed in V6d (below).

---

## V6c and V6d: package and document names (2026-11-03)

* **V6c:** the package is named `Fischer26E-LE V<revision>` from now on. The zip and its root folder are
  `Fischer26E-LE V6c`. Content identical to 6b plus this change log.
* **V6d:** the six documents formerly prefixed `Sweukr_EW_Drone_Fischer-26E-LE_` are renamed:

| old name | new name |
|---|---|
| `Sweukr_EW_Drone_Fischer-26E-LE_MESH-LINK-REENGINEERING_EN-UK.md` | `Fischer26E-LE_MESH-LINK-REENGINEERING_EN-UK.md` |
| `Sweukr_EW_Drone_Fischer-26E-LE_NOSE-VENT-DECISION_EN-UK.md` | `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md` |
| `Sweukr_EW_Drone_Fischer-26E-LE_OWNER-TOOLKIT_EN-UK.md` | `Fischer26E-LE_OWNER-TOOLKIT_EN-UK.md` |
| `Sweukr_EW_Drone_Fischer-26E-LE_PSEUDOCODE-FLIGHT-LOGIC_EN-UK.md` | `Fischer26E-LE_PSEUDOCODE-FLIGHT-LOGIC_EN-UK.md` |
| `Sweukr_EW_Drone_Fischer-26E-LE_SILVUS-QUOTE-REQUEST_EN-UK.md` | `Fischer26E-LE_SILVUS-QUOTE-REQUEST_EN-UK.md` |
| `Sweukr_EW_Drone_Fischer-26E-LE_UNFINISHED-SECTIONS_EN-UK.md` | `Fischer26E-LE_UNFINISHED-SECTIONS_EN-UK.md` |

  All 18 references to them were updated. The former project name "Sweukr EW Drone Blueprints" in the titles of
  README, the file guide, RUN-AND-VERIFY and the 2026-10-06 handover response (EN/UK) now reads Fischer26E-LE; the
  owner-toolkit ArduPlane starter header reads "Fischer 26E-LE". The `SWEUKR IFF beacon` is the owner's own identification-beacon package and keeps its name.

* **V6d, rights statement in every document:** every document (63 `.md` files: the package root, `briefs/`,
  `parent/` and `parent/briefs/`) opens with a bilingual block stating that the Fischer 26E-LE drone and the
  Fischer 26 family designs were invented by Jan Fischer and that all rights are owned by Fischer Ventures EOOD,
  Bulgaria (owner: Jan Fischer). `PROPRIETARY-NOTICE.md` already states it and is unchanged. All 43 generated pages
  and `out/26ELE-REQUIREMENTS.md` carry the same statement in one bilingual line (it replaces the former
  proprietary footer, or follows the page banner where a page had no footer). The Python sources followed in V6e (below).

## V6e: rights statement in every source file and export (2026-11-03)

* **Every Python file** (99: modules, frozen parent, page generators, build, tests, claims, audit, register,
  toolkit, `parent/`) opens with the rights header: *"Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All
  rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved."*
* **Every footer and printed rights line** (43, in modules, scripts and documents) now carries that same full
  statement instead of the shorter "Proprietary software of Jan Fischer, Fischer Ventures EOOD" line. Every page,
  which embeds its module's report, carries the statement (V6d).
* **Every export** states it too: the OBJ meshes and station-offset tables (header line), the DXF section sheets (a
  DXF comment, group 999), the SVG general-arrangement and inboard drawings (an XML comment and a visible line at the
  foot of each sheet), and the gimbal base-motion CSV (a `note_rights` row).
* The frozen parent's three-line rights header and its new rights marks changed `fischer26e_*.py`, so
  `FROZEN-26E-MANIFEST.txt` was re-pinned again. No number, function or export value changed anywhere.
* Gates: see `26ELE-BUILD-STATE.md`, revision V6e.

## V6f: erroneous licence notice erased from the records (2026-11-03)

The licence notice that had been added to the package in error was already gone from every source, page and
document; this change log and the build record still named it when describing its removal. Both now describe it
without naming it, so the name appears nowhere in the package. Text only; no source, module output or page changed.

## What none of these revisions do

Nothing has been flown, simulated or measured. R-WIND-LE-6 and R-MODES-LE-9 are the tests for the hold pattern.
No parameter file, Lua script, HIL rig or `ardu` module exists. No RF performance of the payload is computed (D7).
The availability and fleet figures in `wind` stay on the orbit as the conservative bound. The growth gate (e)
stays on the level chain and is 1.8 min optimistic against the booked station.

---
---

# Fischer 26E-LE: журнал змін, 2026-11-02 до 2026-11-03 (редакції 5, 6, 6b і V6c–V6f)

**Пропрієтарне програмне забезпечення та конструкція Яна Фішера, Fischer Ventures EOOD, Болгарія. Усі права
захищено (`PROPRIETARY-NOTICE.md`).**

Усі цифри взято з власних модулів пакета та прогонів перевірок; детальні записи:
`26ELE-HANDOVER-2026-11-02-rev8-11-PORT.md`, `26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md` і
`26ELE-BUILD-STATE.md`.

---

## Підсумок

| редакція | дата | що змінено | вплив на літальний апарат |
|---|---|---|---|
| 5 | 2026-11-02 | аналіз редакцій 8–11 моделі 26E перенесено на 26E-LE: 6 нових модулів, 6 сторінок, 6 тверджень, 2 класи тестів, реєстр вимог, обробник даних стенду комірок | планер не змінено; нові висновки (немає навігаційної камери, немає запасу на деградацію комірок відносно порогу) |
| 6 | 2026-11-02 | час на позиції обліковано на схемі утримання «іподром» (прямі вздовж вітру), коло є резервом; визначено поведінку за командою на випромінювання | час на позиції 3,376 год → **3,346 год**; відставання від порогу 157 с → **266 с** |
| 6 | 2026-11-02 | помилково додане без відома власника повідомлення про ліцензію видалено й замінено повідомленням про право власності | немає (лише текст); маніфест замороженого батьківського пакета перезакріплено |
| 6 | 2026-11-02 | виправлення гігієни коду: `S_PER_H` у 5 модулях імпортується із замороженого пакета замість літерала | немає (вивід модулів побайтно ідентичний) |
| 6b | 2026-11-03 | видалено всі згадки колишньої організації; зазначено єдиного власника та винахідника | немає (лише текст) |

Не змінено в жодній редакції: злітна маса 62,688 кг, батарея 12S21P, 4 935 Вт·год корисної енергії, задній запас
статичної стійкості 0,1402 САХ, запас катапульти +0,123 кг, кількість гілок, центрування, жодна межа росту.

Не впроваджено (власник відхилив 2026-11-02): маса кластера F.7A (1,22 кг), коефіцієнт демпфера рискання `fcs`,
переведення запланованого відкритого кола та спільно укладених шарів в обов'язкові пункти.

---

## Редакція 5: роботу редакцій 8–11 моделі 26E перенесено на 26E-LE

**Додані модулі та сторінки**

| модуль | зміст |
|---|---|
| `fischer26ele_nav.py` | навігація та керування за придушення GNSS |
| `fischer26ele_wind.py` | вітер на висоті, утримання позиції, готовність, парк |
| `fischer26ele_modes.py` | режими польоту, автомат станів вильоту, матриця аварійних реакцій, взведення без GNSS, набір команд MAVLink |
| `fischer26ele_ftp.py` | програма льотних випробувань |
| `fischer26ele_icd.py` | документ контролю інтерфейсів |
| `fischer26ele_cell.py` | вимірювання комірки та числа приймання |

Кожен має генератор `gen_26ele_<tag>_page.py` і сторінку в `out/`.

**Рівень перевірки:** 6 нових тверджень у `provable_claims.py` (усього 126), `TestRevision8Port` (7 тестів) і
`TestCellMeasurementPort` (4 тести), новий `requirements_register.py` (пише `out/26ELE-REQUIREMENTS.md`),
`cell_bench_reduce.py` (CSV стенду комірок у символи пакета).

**Не перенесено за правилом D7:** `aj` (протидія завадам) і `hard` (захищена конфігурація). Їхні платформні
частини містяться в `nav`, `modes` і `sys`; радіочастотна частина корисного навантаження поза межами пакета.

**Висновки цієї редакції:**
* Апарат не несе навігаційної камери, тож за придушення GNSS положення визначається лише численням шляху:
  19,9 км (1 сигма) наприкінці роботи на позиції, зона повернення 43,5 км (R-NAV-LE-8).
* Запасу на деградацію комірок відносно порогу 3,42 год немає: поріг потребує більше енергії, ніж батарея містить
  за повної заявленої віддачі комірки.
* Коефіцієнт перевантаження на колі не був урахований в обліку позиції (`wind`, UPSTREAM FINDING). Закрито в
  редакції 6.
* Немає файлу параметрів, Lua чи HIL: `modes`/`nav` специфікують рядки ArduPilot, нічого не написано і не
  перевірено в польоті.

---

## Редакція 6: схема утримання входить в облік

**Чому.** Власник попросив (1) урахувати коефіцієнт перевантаження кола в обліку позиції і (2) стратегію поведінки
апарата за командою на випромінювання у вітрі. Передумову «повернути в напрямку найменшої турбулентності»
виправлено в модулях: сталий вітер не має тихого напрямку (апарат летить у повітряній масі; турбулентність
зустрічається на повітряній швидкості за будь-якого курсу і на висоті позиції ізотропна за MIL-F-8785C). Курс
змінює лише власний базовий рух апарата: коло, прив'язане до землі, тримає сталий крен, а у вітрі крен, що
коливається кожне коло. Пряма ділянка нічого з цього не несе.

**Схема.** «Іподром» з прямими вздовж вітру: прямі з горизонтальними крилами, розворот на 180° з креном кола 20°
на кожному кінці, спершу пряма проти вітру (довше перебування). За командою на випромінювання апарат не
перенаправляється: завершує поточний розворот, випромінює на прямих і повідомляє корисне навантаження, коли триває
розворот (погіршене вікно). Команда підвищення EMCON, отримана в розвороті, ставиться в чергу до виходу з крену.
Коло виконується лише тоді, коли зона позиції не вміщує прямих, і тоді відкривається, щоб утримати крен за вітром.

**Числа (зібраний апарат, 62,688 кг, МСА, ясне небо, EMCON-2):**

| величина | горизонтально (ред. 4–5) | **іподром (ред. 6, обліковано)** | коло (резерв) |
|---|---:|---:|---:|
| потужність на позиції на батареї (`mass`), Вт | 1 158 | **1 168** (середнє за коло) | 1 234 |
| час на позиції (`mass`), год | 3,3763 | **3,3462** | 3,1681 |
| відносно порогу 3,42 год | −157 с | **−266 с, НЕ ВИКОНАНО** | −907 с |
| потужність на позиції (`ops`), Вт | 1 125 | **1 134** | 1 194 |
| позиція після переходу в штиль (`ops`), год | 3,33 | **3,30** | 3,13 |

Схема: прямі 1 817–1 821 м, розвороти 15,8–15,9 с на радіусі 90 м, 13,4–13,7 % кола в штиль припадає на
розвороти. У вітрі вздовж прямих потужність за коло не зростає (повільна пряма проти вітру зменшує частку
розворотів: 13,4 % при 0 м/с, 7,1 % на межі утримання 13,4 м/с). Базовий рух кола, тепер кількісно в `stab`: при
5 м/с крен коливається 10,7–30,8° з піковою кутовою швидкістю крену 2,2 °/с; при 10 м/с 4,1–41,5° і 4,9 °/с.

**R-mass-LE-5 залишається НЕ ВИКОНАНОЮ** і залишається прийнятим власником відхиленням від 2026-10-07. За обліку
на схемі, яку він реально літатиме, апарат на 266 с нижче порогу, а не на 157 с.

**Зміни модулів:**

| файл | зміна |
|---|---|
| `fischer26ele_mass.py` | розділ 5b `pattern()`, `mission_pattern()`; `T_ONSTATION_COMPOSED` тепер час на іподромі, `T_ONSTATION_LEVEL` цифра ред. 4, `T_ONSTATION_ORBIT` резерв |
| `fischer26ele_ops.py` | `P_LEVEL_W`, `P_TURN_W`, `P_ORBIT_W`; `P_STATION_W` середнє за коло; самоперевірка вимагає, щоб `mass` і `ops` збігалися щодо витрат схеми з точністю 2 % |
| `fischer26ele_wind.py` | таблиця іподрому при 0/5/10/13,4 м/с; нова R-WIND-LE-6 (іподром є плановою схемою утримання; критерії льотного випробування: курс прямої в межах 10° від вітру, крен ≤ 3° СКВ на прямих, потужність за коло в межах 5 %) і R-WIND-LE-7 (коло як резерв, відкрите, повідомлене корисному навантаженню) |
| `fischer26ele_modes.py` | стан на позиції AUTO / RACETRACK; `PATTERN_STATES` (пряма проти вітру / розворот / пряма за вітром / коло) з повідомленнями корисному навантаженню та захистом EMCON; нова R-MODES-LE-9 (доведення на HIL); `WIND_REALIGN_DEG` 10 (ПРИПУЩЕННЯ) |
| `fischer26ele_stab.py` | крен кола із замороженого пакета (20°; ред. 5 припускала 30°); `ORBIT_RATE_ROWS` |
| `provable_claims.py` | +2 твердження (`LE_WIND_RACETRACK_TURN_FRACTION`, `LE_WIND_RACETRACK_POWER_RATIO`): усього 128 |
| `test_26ele.py` | +`TestHoldPatternBooking` (5 тестів) |
| сторінки та документи | сторінки wind/mass/ops/modes, README (англ./укр.), специфікація, звіт про проєкт, псевдокод логіки польоту, путівник файлами, статус завершеності, інструкція запуску й перевірки |

**Виправлення ліцензії (та сама редакція).** Повідомлення про ліцензію, помилково додане до пакета без відома
власника, видалено з модулів, генераторів, батьківського пакета, інструментарію, документів і згенерованих сторінок
та замінено на: *«Пропрієтарне
програмне забезпечення Яна Фішера, Fischer Ventures EOOD, Болгарія. Усі права захищено.»* Новий
`PROPRIETARY-NOTICE.md` (англ./укр.). Розділи про ліцензію в README і RUN-AND-VERIFY переписано (англ./укр.).
Три файли замороженого батьківського пакета (`fischer26e_loft.py`, `fischer26e_mass.py`, `fischer26e_sig.py`)
містили рядок колонтитула, тому `FROZEN-26E-MANIFEST.txt` перезакріплено; жодне число в батьківському пакеті не
змінено. Експорти обводів батьківського пакета (`out/26e_loft.obj`, `out/26e_station_offsets.txt`) перегенеровано
з новим заголовком. Сторінка env, яка взагалі не мала колонтитула, тепер його має.

**Виправлення гігієни коду (та сама редакція).** Перший повний прогін тестів провалив один тест: `cell`, `ftp`,
`modes`, `nav`, `wind` визначали `S_PER_H = 3600.0` як літерал, імпортуючи при цьому пакет, якому ця константа
належить. Виправлено на `S_PER_H = float(sys26e.S_PER_H)`; кожен модуль перезапущено, його вивід побайтно
порівняно зі збіркою (ідентичний); набір тестів прогнано заново з нуля.

**Перевірки (редакція 6):** заморожений маніфест 17/17 OK; `build_all.py` 52/52 OK (4 648 с); твердження 128/128
ПІДТВЕРДЖЕНО; `test_26ele.py` 86/86 OK (5 507 с, усі 26 модулів побайтно відтворювані); аудит 35 живих
суперечностей (як у ред. 5, нових немає); реєстр 238 ідентифікаторів, 77 цитованих без атрибуції.

---

## Редакція 6b: одноосібне право власності (2026-11-03)

За вказівкою власника, що власником може бути зазначено лише Fischer Ventures EOOD із винахідником Яном Фішером:

* Видалено всі 90 згадок колишньої організації з вихідних кодів, документів і згенерованих сторінок.
* Банер сторінок у 37 генераторах: `FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // <сторінка>`.
* Речення «кожен … апарат» (`idn`, `msh`, HOW-IT-WORKS англ./укр., бриф, сторінка) тепер звучать «кожен апарат
  сімейства Fischer 26».
* Посилання на колишню зовнішню енциклопедію (`msh`, звіт про проєкт, специфікація, документи про mesh-лінію та
  інструментарій власника, псевдокод) тепер посилаються на «технічну документацію Fischer 26 власника (Fischer
  Ventures EOOD)». Процитовані цифри не змінено, вони залишаються ЦИТОВАНИМИ твердженнями (D7).
* `PROPRIETARY-NOTICE.md` (англ./укр.) доповнено: *«Винахідник і єдиний власник: Ян Фішер, Fischer Ventures EOOD
  (Болгарія). Жодна інша особа чи організація не має прав на цю конструкцію чи пакет.»*

**Перевірки (редакція 6b):** заморожений маніфест 17/17 OK (батьківський пакет не змінено); `idn` і `msh`
перезапущено, вивід побайтно ідентичний; усі 43 сторінки перегенеровано; `TestPackageStructure`,
`TestSourceHygiene`, `TestFrozenParent`, `TestScopeRule`, `TestPages`, `TestLicence` 25/25 OK; жодного збігу з
назвою колишньої організації в жодному файлі.

**Залишено без змін:** загальне слово «encyclopedia» у замороженому батьківському пакеті 26E (не називає жодної
організації; його зміна змінила б заморожений пакет). Префікс теки й документів перейменовано у V6d (нижче).

---

## V6c і V6d: назви пакета та документів (2026-11-03)

* **V6c:** відтепер пакет називається `Fischer26E-LE V<редакція>`. Архів і його коренева тека мають назву
  `Fischer26E-LE V6c`. Вміст ідентичний 6b плюс цей журнал змін.
* **V6d:** шість документів із колишнім префіксом `Sweukr_EW_Drone_Fischer-26E-LE_` перейменовано на
  `Fischer26E-LE_<НАЗВА>_EN-UK.md` (MESH-LINK-REENGINEERING, NOSE-VENT-DECISION, OWNER-TOOLKIT,
  PSEUDOCODE-FLIGHT-LOGIC, SILVUS-QUOTE-REQUEST, UNFINISHED-SECTIONS).

  Усі 18 посилань на них оновлено. Колишня назва проєкту «Sweukr EW Drone Blueprints» у заголовках README,
  путівника файлами, RUN-AND-VERIFY і відповіді на передачу від 2026-10-06 (англ./укр.) тепер Fischer26E-LE;
  заголовок стартового ArduPlane в інструментарії власника тепер «Fischer 26E-LE». `SWEUKR IFF beacon` є власним пакетом маяка ідентифікації власника і зберігає свою назву.

* **V6d, заява про права в кожному документі:** кожен документ (63 файли `.md`: корінь пакета, `briefs/`,
  `parent/` і `parent/briefs/`) починається двомовним блоком: дрон Fischer 26E-LE і конструкції сімейства
  Fischer 26 винайшов Ян Фішер, усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер).
  `PROPRIETARY-NOTICE.md` уже містить це і не змінювався. Усі 43 згенеровані сторінки та
  `out/26ELE-REQUIREMENTS.md` містять ту саму заяву одним двомовним рядком (замість колишнього колонтитула або
  після банера сторінки, якщо колонтитула не було). Вихідні файли Python оновлено у V6e (нижче).

## V6e: заява про права в кожному вихідному файлі та експорті (2026-11-03)

* **Кожен файл Python** (99: модулі, заморожений батьківський пакет, генератори сторінок, збірка, тести,
  твердження, аудит, реєстр, інструментарій, `parent/`) починається заголовком про права: винахідник Ян Фішер,
  усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер); пропрієтарно, усі права захищено.
* **Кожен колонтитул і друкований рядок про права** (43, у модулях, скриптах і документах) тепер містить цю саму
  повну заяву замість короткого рядка. Кожна сторінка, що містить звіт свого модуля, несе заяву (V6d).
* **Кожен експорт** також її містить: сітки OBJ і таблиці зміщень станцій (рядок заголовка), аркуші перерізів DXF
  (коментар DXF, група 999), креслення SVG загального виду та внутрішнього компонування (коментар XML і видимий
  рядок унизу аркуша), CSV базового руху підвісу (рядок `note_rights`).
* Заголовок і позначки прав змінили файли `fischer26e_*.py`, тому `FROZEN-26E-MANIFEST.txt` знову
  перезакріплено. Жодне число, функція чи експортоване значення ніде не змінилися.
* Перевірки: див. `26ELE-BUILD-STATE.md`, редакція V6e.

## V6f: помилкове повідомлення про ліцензію видалено із записів (2026-11-03)

Помилково додане повідомлення про ліцензію вже було видалене з усіх вихідних файлів, сторінок і документів; цей
журнал змін і запис збірки ще називали його, описуючи видалення. Тепер обидва описують його без назви, тож назва
ніде в пакеті не з'являється. Лише текст; жоден вихідний файл, вивід модуля чи сторінка не змінилися.

## Чого жодна з цих редакцій не робить

Нічого не перевірено в польоті, не змодельовано і не виміряно. R-WIND-LE-6 і R-MODES-LE-9 є випробуваннями схеми
утримання. Файлу параметрів, скрипта Lua, стенда HIL чи модуля `ardu` не існує. Радіочастотні характеристики
корисного навантаження не обчислюються (D7). Цифри готовності та парку в `wind` залишаються на колі як консервативна
межа. Межа росту (e) залишається на горизонтальному ланцюжку і на 1,8 хв оптимістичніша за обліковану позицію.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
