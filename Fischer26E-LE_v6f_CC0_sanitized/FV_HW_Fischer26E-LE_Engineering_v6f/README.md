# Fischer26E-LE

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Fischer 26E-LE executable design package. This README is bilingual: Part 1 is in English, Part 2 is
in Ukrainian; both parts carry the same sections.

Пакет виконуваної проєктної документації Fischer 26E-LE. Цей README двомовний: частина 1
англійською, частина 2 українською; обидві частини мають однакові розділи.

- [PART 1: ENGLISH](#part-1-english)
- [ЧАСТИНА 2: УКРАЇНСЬКОЮ](#частина-2-українською)

---

# PART 1: ENGLISH

## 1. Project name and package identity

**Fischer26E-LE** is the package name. The package is the **Fischer 26E-LE**
design: a derivative of the Fischer 26E, the same battery-electric, catapult-launched,
parachute-recovered twin-boom pusher, with the cooled-MWIR turret and the Starlink terminal removed
and an RF communications payload fitted (two wing-mounted antenna gimbals, a dorsal antenna, and an
SDR unit in the former turret well), plus the mesh datalink node every Fischer 26 family aircraft
carries (a Silvus StreamCaster class node with two whips on the boom tops), holding station at
1,000 m AGL.

Internal file and module names keep their `fischer26e_` and `fischer26ele_` prefixes (and the
`gen_26e_` and `gen_26ele_` page generators keep theirs). This is deliberate. The 17 frozen parent
modules (`fischer26e_*.py`) are pinned by SHA-256 in `FROZEN-26E-MANIFEST.txt`, so renaming one
breaks the first gate; the derivative modules import the parents by those names; and
`build_all.py` and `test_26ele.py` discover the derivative modules by the glob `fischer26ele_*.py`.
Renaming the project does not rename any file.

## 2. What it is and what it is not

**What it is.** An executable design package. Every number in every document is either a cited
input named on the same line or the output of a file in this directory that you can run. Pure
Python 3 standard library, deterministic. The aircraft is built up in layers:

| Layer | Files | What it holds |
|---|---|---|
| 0 | `fischer26e_*.py` (frozen) | the 26E: frame, physics functions, layer-3 build-ups. Pinned by `FROZEN-26E-MANIFEST.txt`; never edited |
| 1 | `fischer26ele_pd.py` | payload swap, hotel per EMCON mode, W&B and balance closure, mission, launch, fleet, delta against the 26E |
| 2 | `fischer26ele_sd.py` | V-n at the EW fit, frozen wing against its loads, changed joints, trim, control, recovery, aeroelastic requirements |
| 3 | `fischer26ele_<tag>.py` | one per discipline: the 26E's layer-3 module called at the 26E-LE's numbers, plus what the swap adds |

Layer-3 tags: `pay` (the RF payload as a physical subsystem), `prop`, `install`, `dyn`, `flutter`,
`lam`, `loft`, `sys`, `env`, `rec`, `ops`, `sig`, `fcs`, `mass` (the composed weight statement),
`mfg` (manufacturing package), `stab` (airframe side of the gimbal mounting base), `idn` (fleet identification set),
`msh` (the mesh datalink node: mass, whips, power, heat, MAVLink 2 interface), and the six **revision 8–11 ports**
(`26ELE-HANDOVER-2026-11-02-rev8-11-PORT.md`): `nav` (navigation under GNSS denial), `wind` (wind aloft and the
fleet), `modes` (flight-controller behaviour), `ftp` (the flight-test plan), `icd` (the interface document) and
`cell` (the cell measurement); 24 layer-3 modules in all. The 26E's `aj` (anti-jamming) and `hard` (hardened
configuration) of that revision are not built here — their content is payload-RF performance (D7) or a
re-convergence of a frozen airframe; their platform parts live in `nav`, `modes` and `sys`. Each module has
a page generator `gen_26ele_<tag>_page.py` that writes `out/pages_fischer26ele_<tag>.md`. Revision 6
(`26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`, 2026-11-02) books the station on the racetrack hold pattern
(legs along the wind, 20 deg turns; the orbit is the fallback) in `mass`, `ops`, `wind`, `modes` and `stab`.
Derivative modules import what they need and never retype a parent, layer-1 or layer-2 number.

**What it is not.**

- It is a **preliminary design at TRL 2**. Nothing has been built, weighed, tested or flown: not a
  cell, a coupon, a part on a scale, a shaker, a drop or a flight.
- **Scope rule D7.** The RF payload is integrated as a **physical subsystem only**: mass, drag,
  slew inertia, electrical power per operating mode, heat, mounting, cabling and hardware
  interlocks. The package **computes no RF performance**. Radiating performance, pointing,
  tracking and employment are the integrator's; where a page needs such a figure it cites it by
  ledger key and does not derive it. `test_26ele.py` (class `TestScopeRule`) enforces the rule with
  a scan of the derivative modules (identifiers, dict keys, subscripts, keyword arguments,
  `getattr` names). The aircraft's own C2 datalink is a platform item, not the RF payload (owner
  ruling 2026-10-06), and the scanner has no exceptions. The mesh node (`msh`) is booked the same
  way: mass, placement, power, heat and the MAVLink 2 interface, with no range, link budget or
  antenna figure. See `26ELE-NOT-IN-SCOPE.md`.
- It is not an engineering review. The gates prove the package is internally consistent and
  reproducible; they cannot prove the aerodynamics is right.

## 3. Headline numbers (read live)

These values are module outputs, not typed figures: they are what `python3 fischer26ele_mass.py`
prints on the final build (`out/build/mass.stdout.txt`, sections 3, 5 and 6). The string count
follows the owner's ruling of 2026-10-06 (`mass.STRINGS_RULE` 'station-time floor first') with the
ceiling-count fallback of 2026-10-07, which the owner confirmed (below the table). If an input
changes, rerun the module; the module moves, this table does not.

| Quantity | Value | Source |
|---|---|---|
| MTOW (composed statement) | 62.688 kg | `mass.MTOW_COMPOSED` |
| Pack | 12S21P (18P main module plus 3 forward strings) | `mass.STRINGS_COMPOSED` |
| Usable energy | 4,935 Wh | `mass.E_USABLE_COMPOSED` |
| Time on station | 3.35 h with trim, booked on the racetrack hold (3.346 h; 3.376 h in level flight, the revision-4 figure); 266 s under the 3.42 h floor, R-mass-LE-5 NOT MET (revision 6, `26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`) | `mass.T_ONSTATION_COMPOSED`, `mass.T_ONSTATION_LEVEL`, floor `pd.T_ONSTATION_F7LE` |
| Aft static margin | 0.1402 MAC | `mass.SM_AFT_COMPOSED` |
| Launcher margin | +0.123 kg under the 62.812 kg ceiling | `mass`, ceiling `pd.M_LAUNCH_CEILING` |
| Station-time growth gate | -0.538 kg | `mass`, section 6 |
| Station | 1,000 m AGL | layer 1 |
| Keel shift the 3 strings need | 20 mm aft | `mass`, from `loft` |
| Mass against the 26E | +1.116 kg over the 26E's 61.573 kg (R-mass-LE-4 NOT MET, owner-accepted deviation) | `mass.MTOW_26E` |
| Gimbal base | 12 adapter-plate plies and 8 wing-pad plies per pylon, +92.7 g for both | `stab` |
| Identification set (beacon) | 179.7 g, 1.36 W mean and 7.6 W burst at the 12 V rail; three radios on three sites; hot margin of the 433 MHz module OPEN (bench), cold margin MET with two 0.5 W heaters | `idn` |
| Mesh node set (Silvus StreamCaster class) | 452.2 g; 17.4 W mean at the 12 V rail where transmit is permitted (mean position ASSUMED), 8 W receive-only in EMCON-0; variant ruled: standard single-band SC4400E, 258 g, -40 to +85 C (R-MSH-11 MET; the purchase order names the SKU and Silvus confirms) | `msh` |

**The string closure changed in rev 10.** The mesh node (0.452 kg, +17.4 W) moves the station-time
count to 4 strings (63.657 kg, 3.456 h), which breaks the launcher ceiling by 0.845 kg, so the
owner's rule 'station-time floor first' cannot be met. The rule's old fallback went straight to the
mass match (1 string, 3.210 h, 754 s short of the floor), a cliff. Rev 10 changes the fallback to
the most strings the launcher accepts, which is again 3 strings. The owner confirmed this fallback
on 2026-10-07 (it extends the ruling of 2026-10-06); R-mass-LE-5 and R-mass-LE-9 stay NOT MET, an
accepted deviation. The rejected alternative is
the mass-matched 1 string (12S19P, 60.751 kg, 0.821 kg under the 26E, 754 s short of the floor).

Layers 1 and 2 (`pd`, `sd`) are frozen at 4 strings, 61.412 kg and 3.92 h and are superseded by
`mass`. Several layer-3 modules still run at layer 1's 4 strings and 61.41 kg; their own headline
figures must not be quoted for the aircraft (`26ELE-BUILD-STATE.md` section 6).

## 4. Document map

| File | Purpose |
|---|---|
| `README.md` | This file: entry point, bilingual |
| `00-FILE-GUIDE.md` | File-by-file guide to everything in the package |
| `HOW-IT-WORKS.md` | Plain-language explanation of the aircraft and of how the package computes it |
| `BUILD-GUIDE.md` | Step-by-step guide for the builder |
| `RUN-AND-VERIFY.md` | How to run every gate, what each prints, and how to change an input (bilingual) |
| `26ELE-SPEC.md` | Package specification, design decisions D1 to D7, the gates, the deliverables |
| `26ELE-NOT-IN-SCOPE.md` | What the package does not do and the interface numbers it hands the integrator |
| `26ELE-HANDOVER-2026-10-06-RESPONSE.md` | Item-by-item answer to the 2026-10-06 engineering-packages handover: what was added (identification set), what needs an owner decision, what belongs to other packages (English and Ukrainian) |
| `Fischer26E-LE_UNFINISHED-SECTIONS_EN-UK.md` | What is not finished, who finishes it, and the owner decisions that block the flight code (English and Ukrainian) |
| `Fischer26E-LE_OWNER-TOOLKIT_EN-UK.md` | Starter files for the Ukrainian side: ArduPlane parameter skeleton, IFF fleet provisioning plan, shop acceptance letter template, IFF first-unit bench facts (English and Ukrainian) |
| `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md` | Nose vent decision: why a latched relief flap and not slots in the closure panel, why not on the belly, what is decided and what the structural lead still decides (English and Ukrainian) |
| `Fischer26E-LE_PSEUDOCODE-FLIGHT-LOGIC_EN-UK.md` | Flight and mission logic as pseudo code for the Fischer 26E-LE, including the fail-closed identification gate (English and Ukrainian) |
| `toolkit/mesh_router_ref.py` | Reference code for the mesh MAVLink 2 router (pure Python, pymavlink 2.4.50): signature check, replay window, whitelist, rate limit, loss supervision; reference only, not in the 18-module build |
| `toolkit/test_mesh_router_ref.py` | Its 11 tests (10 router tests and one simulation test), all pass; run `cd toolkit && python3 -I -W ignore test_mesh_router_ref.py` |
| `toolkit/mesh_sim.py` | Loopback simulation of the router (pure Python): outage scenarios against the 5 s and 45 s timers; router logic only, no radio, no mesh timing model, no range or rate figures; run `cd toolkit && python3 -I -W ignore mesh_sim.py` |
| `26ELE-DESIGN-REPORT.md` | The design report: per-module results, open design failures, requirements issued |
| `26ELE-COMPLETION-STATUS.md` | What is closed, what is open, the live audit rows, outstanding work in order |
| `26ELE-CROSS-AUDIT.md` | The cross-module audit and its adjudication |
| `26ELE-BUILD-STATE.md` | File inventory with hashes, gate results and run times, known limitations |
| `26ELE-MANUFACTURER-HANDOVER.md` | Plain-language handover for a third-party manufacturer: BOM, tooling, hours, ATP |
| `LAYER3-SPEC.md` | Conventions and house rules every layer-3 module follows |
| `briefs/BRIEF-<tag>.md` | One brief per layer-3 module (17; `msh` has none): what the module had to compute |
| `out/pages_fischer26ele_<tag>.md` | Generated pages, one per module (20: `pd`, `sd` and the 18 layer-3 modules, including `msh`, page F.LE-MSH); written by the build, never edited by hand |
| `parent/*.md` | The 26E's own documents, for reference; not built here |

Other files: `FROZEN-26E-MANIFEST.txt` (SHA-256 of the 17 frozen parent modules); the gates
`build_all.py`, `test_26ele.py`, `provable_claims.py`, `audit_crosscheck.py`; the modules and
generators named in section 2; `out/` (pages, loft geometry, `26ele_base_motion_spec.csv`,
`build_manifest.json`, `build/`).

## 5. Where to start

| Reader | Read in this order |
|---|---|
| Builder | `HOW-IT-WORKS.md`, then `BUILD-GUIDE.md`, then `26ELE-MANUFACTURER-HANDOVER.md` (BOM, tooling, measure-first list, ATP), then `out/pages_fischer26ele_mfg.md` and the loft geometry in `out/` |
| Systems engineer | `26ELE-SPEC.md`, then `26ELE-DESIGN-REPORT.md`, then `out/pages_fischer26ele_mass.md`, then `26ELE-NOT-IN-SCOPE.md` for the interfaces, then `LAYER3-SPEC.md` and `briefs/` before changing a module |
| Auditor | `RUN-AND-VERIFY.md` (run the manifest check, the claims and the audit yourself), then `26ELE-BUILD-STATE.md` section 3, then `26ELE-COMPLETION-STATUS.md` and `26ELE-CROSS-AUDIT.md` |

Quick commands, run from this directory (details, times and expected output in `RUN-AND-VERIFY.md`):

```
sha256sum -c FROZEN-26E-MANIFEST.txt     # gate 1: 17 lines, every one OK
python3 build_all.py                     # 40 steps, about 58 min; fails loudly on any defect
python3 test_26ele.py                    # 64 tests, about 20 min on a built tree (add --fast for a short run)
python3 provable_claims.py --check       # 120 claims; exits 1 if any claim fails
python3 audit_crosscheck.py              # 42 checks; FAIL means a live contradiction, exit 0 is normal
```

## 6. Status and open items

From `26ELE-COMPLETION-STATUS.md` and `26ELE-BUILD-STATE.md` section 3, on the final tree:

- Manifest 17 of 17 OK. Build 40 steps, 40 OK, 20 modules with `selfcheck()` PASS, 20 pages.
  Claims 120 of 120 verified. Tests: 64, OK (rev 10 run, 1,046.9 s).
- Audit: 42 cross-module checks, 16 PASS, 26 FAIL, plus 7 structural literal shadows: **33 live
  contradictions**, all adjudicated in `26ELE-CROSS-AUDIT.md`. Exit 0 by convention. The two new
  checks, X-38 (mesh node mass: `msh` against `mass` and the `mfg` BOM rows 26ELE-787 to 789) and
  X-39 (mesh node load: `msh` against `sys`), both PASS.
- `mass`: 10 requirements, 5 MET, 3 NOT MET (R-mass-LE-4 as an owner-accepted deviation,
  R-mass-LE-5 and R-mass-LE-9 on the station-time floor), R-mass-LE-6 and 7 OPEN until built
  (first-article and harness weighing).
- `msh`: requirements R-MSH-1 to 12: 2 BOOKED (R-MSH-1, R-MSH-10 cold start by ground pre-warm), 8 MET
  (R-MSH-2 to 7, 11, 12), 2 OPEN (R-MSH-8 hot flight case and R-MSH-9 hot ground soak, both bench).

Outstanding, in dependency order (`26ELE-COMPLETION-STATUS.md` section 4):

1. String closure: CONFIRMED by the owner (3 strings, 3.376 h, 157 s or about 1.3 % under the
   floor); R-mass-LE-5 and R-mass-LE-9 remain NOT MET, an accepted deviation. No decision is
   waiting.
2. Mesh node. Ruled 2026-10-07: variant standard single-band SC4400E, 258 g, -40 to +85 C, 9-20 V
   (the 2021 sheet's 1134 g and 65 C is superseded; R-MSH-11 MET; the purchase order names the SKU
   and Silvus confirms; dual band would be 288 g, +30 g, not booked); cold start by ground pre-warm,
   no heater, no added mass (node off until the avionics tray air is at or above -35 C on a ground
   probe; ATP and ops checklist line; a bench cold soak proves it; a thermostat film heater is the
   fallback; R-MSH-10 BOOKED); LTE not added; no Starlink on the 26E-LE. Still open: the owner
   bench-measures the draw (the mean position is ASSUMED), the hot flight case (R-MSH-8) and the hot
   ground soak (R-MSH-9; on the ground the node is powered only with transmit inhibited and the
   ground-support fan on the bay inlet), and decides EMCON-0 (leave the mesh or keep relaying). The
   router has reference code only (`toolkit/mesh_router_ref.py`): the Ukrainian side ports it and
   proves it in SITL and on a bench. Both encyclopedia chapters (Sten 26 control, LTE mesh C2) are
   now read; neither gives MAVLink routing, system ids or signing detail, so the identifier plan
   stays a PROPOSAL.
3. Re-run the layer-3 owners (`install`, `prop`, `loft`, `lam`, `sd`, `env`, `sys`) at the composed
   3 strings and 62.688 kg; this closes most of X-1 to X-14 and X-24.
4. Re-qualify the 26E's load cases at 62.688 kg (R-mass-LE-4).
5. Decide the PA location (pods or tray) and re-run `install` and `env` (failures 4 and 5).
6. Decide the C2 frequency plan and the TX inhibit for the co-band case (failure 1; it now covers
   the mesh link and the 915 MHz link).
7. Roll acceptance basis (failure 3): the roll-rate crossover rule stays NOT MET on the frozen
   wing; the flown law rests on the GVT.
8. Nose vent (failure 8): a latched relief flap of 12 cm² is proposed in `lam` (R-LAM-LE-9; audit
   X-25 now passes on paper against 8.77 cm² required); the flap site is open (X-25b FAIL: the
   belly has no opening window, so the structural lead picks a site with at most 0.40 x q suction
   from a measured Cp); the flap mass (about 8 g, ESTIMATED) is not booked; the closure panel stays
   sealed and flush, unchanged. See the nose vent decision file.
9. Decide the crosswind requirement or the rail's training (failure 7).
10. Decide the safety objective: a SORA ground-risk case replaces the 1309 number (failure 2).

## 7. License

Proprietary. The Fischer 26E-LE drone and this package are the proprietary software and design of
Jan Fischer, Fischer Ventures EOOD, Bulgaria. All rights reserved. No part of this package may be copied,
redistributed, modified, built from, or used to manufacture, operate or market an aircraft without the written
permission of Fischer Ventures EOOD (`PROPRIETARY-NOTICE.md`). The notice is checked by `test_26ele.py`
(class `TestLicence`), which requires this README and `provable_claims.py` to carry the text "Proprietary" and to
name "Fischer Ventures EOOD".

---

# ЧАСТИНА 2: УКРАЇНСЬКОЮ

## 1. Назва проєкту та ідентичність пакета

**Fischer26E-LE** є назвою пакета. Пакет є проєктом **Fischer 26E-LE**:
похідною від Fischer 26E, того самого електричного двобалочного літака зі штовхальним гвинтом,
стартом із катапульти та парашутною посадкою, з якого знято охолоджувану MWIR-турель і термінал
Starlink та встановлено радіочастотне (РЧ) корисне навантаження зв'язку (два антенні карданні
підвіси на крилі, дорсальна антена і блок SDR у колишній ніші турелі), а також вузол mesh-каналу
даних, який несе кожен літак родини Fischer 26 (вузол класу Silvus StreamCaster із двома
штировими антенами на верхах балок). Висота чергування: 1000 м над рівнем землі (AGL).

Внутрішні імена файлів і модулів зберігають префікси `fischer26e_` і `fischer26ele_` (генератори
сторінок зберігають префікси `gen_26e_` і `gen_26ele_`). Це зроблено навмисно. 17 заморожених
батьківських модулів (`fischer26e_*.py`) закріплені хешами SHA-256 у `FROZEN-26E-MANIFEST.txt`,
тож перейменування будь-якого з них порушує перший контроль; похідні модулі імпортують батьківські
саме за цими іменами; а `build_all.py` і `test_26ele.py` знаходять похідні модулі за шаблоном
`fischer26ele_*.py`. Перейменування проєкту не перейменовує жодного файлу.

## 2. Що це таке і чим воно не є

**Що це таке.** Пакет виконуваної проєктної документації. Кожне число в кожному документі є або
цитованими вихідними даними з джерелом у тому самому рядку, або результатом роботи файлу з цього
каталогу, який можна запустити. Лише стандартна бібліотека Python 3, детерміновані результати.
Літак описано шарами:

| Шар | Файли | Що містить |
|---|---|---|
| 0 | `fischer26e_*.py` (заморожені) | 26E: планер, фізичні функції, розрахунки шару 3. Закріплені `FROZEN-26E-MANIFEST.txt`; ніколи не редагуються |
| 1 | `fischer26ele_pd.py` | заміна навантаження, енергоспоживання бортових систем за режимами EMCON, маса й центрування, балансування, місія, старт, парк, відмінності від 26E |
| 2 | `fischer26ele_sd.py` | діаграма V-n у конфігурації РЕБ, заморожене крило під його навантаженнями, змінені з'єднання, балансування, керування, посадка, аеропружні вимоги |
| 3 | `fischer26ele_<tag>.py` | по одному на дисципліну: модуль шару 3 від 26E, викликаний з числами 26E-LE, плюс те, що додає заміна |

Теги шару 3: `pay` (РЧ-навантаження лише як фізична підсистема), `prop`, `install`, `dyn`,
`flutter`, `lam`, `loft`, `sys`, `env`, `rec`, `ops`, `sig`, `fcs`, `mass` (зведена масова
відомість), `mfg` (виробничий пакет), `stab` (планерна частина основи кріплення карданного підвісу), `idn` (комплект ідентифікації парку),
`msh` (вузол mesh-каналу даних: маса, штирові антени, живлення, тепло, інтерфейс MAVLink 2; усього 18 модулів шару 3).
Кожен модуль має генератор сторінки `gen_26ele_<tag>_page.py`, який записує
`out/pages_fischer26ele_<tag>.md`. Похідні модулі імпортують потрібні числа і ніколи не
передруковують числа батьківського модуля, шару 1 чи шару 2.

**Чим воно не є.**

- Це **попередній (ескізний) проєкт на рівні технологічної готовності TRL 2**. Нічого не
  виготовлено, не зважено, не випробувано і не піднято в повітря: жодного елемента живлення,
  зразка матеріалу, деталі на вагах, вібростенда, скидання чи польоту.
- **Правило обсягу D7.** РЧ-навантаження інтегровано **лише як фізичну підсистему**: маса, опір,
  інерція повороту, електричне споживання за режимами роботи, тепловиділення, кріплення, кабелі та
  апаратні блокування. Пакет **не обчислює жодних РЧ-характеристик**. Характеристики випромінювання,
  наведення, супровід і бойове застосування належать інтегратору; якщо сторінці потрібне таке
  значення, вона цитує його за ключем реєстру і не виводить його. `test_26ele.py` (клас
  `TestScopeRule`) контролює це правило скануванням похідних модулів (ідентифікатори, ключі
  словників, індекси, іменовані аргументи, імена в `getattr`). Власна лінія керування C2 літака є
  елементом платформи, а не РЧ-навантаженням (рішення власника від 2026-10-06), і сканер не має
  винятків. Вузол mesh (`msh`) враховано так само: маса, розміщення, живлення, тепло та інтерфейс
  MAVLink 2, без жодних значень дальності, бюджету лінії чи характеристик антени.
  Див. `26ELE-NOT-IN-SCOPE.md`.
- Це не інженерна експертиза. Контролі доводять внутрішню узгодженість і відтворюваність пакета;
  вони не можуть довести, що аеродинаміка правильна.

## 3. Ключові числа (зчитані з модулів)

Ці значення є результатами модулів, а не набраними вручну числами: їх друкує
`python3 fischer26ele_mass.py` у фінальній збірці (`out/build/mass.stdout.txt`, розділи 3, 5 і 6);
кількість гілок визначає рішення власника від 2026-10-06 (`mass.STRINGS_RULE` 'station-time floor
first', тобто «спершу поріг часу на позиції») із запасним правилом за граничною масою від
2026-10-07, яке власник підтвердив (див. під таблицею). Якщо змінюються вихідні дані,
перезапустіть модуль; змінюється модуль, а не ця таблиця.

| Величина | Значення | Джерело |
|---|---|---|
| Максимальна злітна маса MTOW (зведена відомість) | 62,688 кг | `mass.MTOW_COMPOSED` |
| Батарея | 12S21P (основний модуль 18P плюс 3 передні паралельні гілки) | `mass.STRINGS_COMPOSED` |
| Корисна енергія | 4935 Вт·год | `mass.E_USABLE_COMPOSED` |
| Час на позиції | 3,35 год з урахуванням балансувального опору, обліковано на схемі «іподром» (3,346 год; 3,376 год у горизонтальному польоті, цифра редакції 4); на 266 с нижче порогу 3,42 год, R-mass-LE-5 НЕ ВИКОНАНО (редакція 6, `26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`) | `mass.T_ONSTATION_COMPOSED`, `mass.T_ONSTATION_LEVEL`, поріг `pd.T_ONSTATION_F7LE` |
| Запас статичної стійкості при задній центрівці | 0,1402 САХ | `mass.SM_AFT_COMPOSED` |
| Запас до граничної маси катапульти | +0,123 кг до межі 62,812 кг | `mass`, межа `pd.M_LAUNCH_CEILING` |
| Запас зростання маси за часом на позиції | -0,538 кг | `mass`, розділ 6 |
| Висота чергування | 1000 м AGL | шар 1 |
| Потрібний зсув кільового шпангоута для 3 гілок | 20 мм назад | `mass`, з `loft` |
| Маса порівняно з 26E | +1,116 кг понад 61,573 кг у 26E (R-mass-LE-4 НЕ ВИКОНАНО, відхилення прийняте власником) | `mass.MTOW_26E` |
| Основа карданного підвісу | 12 шарів перехідної пластини і 8 шарів крильової накладки на пілон, +92,7 г для обох | `stab` |
| Комплект ідентифікації (маяк) | 179,7 г, 1,36 Вт середнє і 7,6 Вт імпульс на шині 12 В; три радіомодулі в трьох місцях; запас модуля 433 МГц у спеку ВІДКРИТО (стенд), на морозі ВИКОНАНО з двома нагрівачами 0.5 Вт | `idn` |
| Комплект вузла mesh (клас Silvus StreamCaster) | 452,2 г; 17,4 Вт середнє на шині 12 В там, де передавання дозволене (середня позиція ASSUMED), 8 Вт лише на прийом в EMCON-0; варіант вирішено: стандартний одноканальний SC4400E, 258 г, від -40 до +85 C (R-MSH-11 ВИКОНАНО; замовлення на закупівлю називає SKU, а Silvus підтверджує) | `msh` |

**Замикання за кількістю гілок змінилося в ревізії 10.** Вузол mesh (0,452 кг, +17,4 Вт) переносить
кількість гілок за часом на позиції на 4 гілки (63,657 кг, 3,456 год), що перевищує граничну масу
катапульти на 0,845 кг, тож правило власника «спершу поріг часу на позиції» виконати неможливо.
Старе запасне правило одразу переходило до збігу мас (1 гілка, 3,210 год, на 754 с нижче порогу),
тобто до урвища. Ревізія 10 змінює запасне правило: приймається найбільша кількість гілок, яку
катапульта допускає, і це знову 3 гілки. Власник підтвердив це запасне правило
2026-10-07 (воно розширює рішення від 2026-10-06); R-mass-LE-5 і R-mass-LE-9 лишаються НЕ ВИКОНАНИМИ,
це прийняте відхилення. Відхилена альтернатива: 1 гілка за збігом мас
(12S19P, 60,751 кг, на 0,821 кг менше за 26E, на 754 с нижче порогу).

Шари 1 і 2 (`pd`, `sd`) заморожені на 4 гілках, 61,412 кг і 3,92 год і замінені модулем `mass`.
Кілька модулів шару 3 досі працюють на 4 гілках і 61,41 кг шару 1; їхні власні ключові числа не
можна наводити як характеристики літака (`26ELE-BUILD-STATE.md`, розділ 6).

## 4. Карта документів

| Файл | Призначення |
|---|---|
| `README.md` | Цей файл: точка входу, двомовний |
| `00-FILE-GUIDE.md` | Опис кожного файлу пакета |
| `HOW-IT-WORKS.md` | Пояснення простою мовою: як влаштований літак і як пакет його розраховує |
| `BUILD-GUIDE.md` | Покрокова інструкція для виробника |
| `RUN-AND-VERIFY.md` | Як запускати кожен контроль, що він друкує і як змінити вихідні дані (двомовний) |
| `26ELE-SPEC.md` | Специфікація пакета, проєктні рішення D1 до D7, контролі, результати робіт |
| `26ELE-NOT-IN-SCOPE.md` | Чого пакет не робить і які інтерфейсні числа він передає інтегратору |
| `26ELE-HANDOVER-2026-10-06-RESPONSE.md` | Покрокова відповідь на передачу інженерним пакетам від 2026-10-06: що додано (комплект ідентифікації), що потребує рішення власника, що належить іншим пакетам (англійською та українською) |
| `Fischer26E-LE_UNFINISHED-SECTIONS_EN-UK.md` | Що не завершено, хто це завершує, і рішення власника, що блокують код польоту (англійською та українською) |
| `Fischer26E-LE_OWNER-TOOLKIT_EN-UK.md` | Стартові файли для української сторони: каркас параметрів ArduPlane, план завантаження ключів IFF для парку, шаблон листа про згоду цеху, стендові факти для першого блока IFF (англійською та українською) |
| `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md` | Рішення щодо вентиляції носа: чому засувний запобіжний клапан, а не прорізи в закривній панелі, чому не на череві, що вирішено і що ще вирішує керівник з міцності (англійською та українською) |
| `Fischer26E-LE_PSEUDOCODE-FLIGHT-LOGIC_EN-UK.md` | Логіка польоту і місії у вигляді псевдокоду для Fischer 26E-LE, зокрема закриті за замовчуванням ворота ідентифікації (англійською та українською) |
| `toolkit/mesh_router_ref.py` | Еталонний код маршрутизатора MAVLink 2 для mesh (чистий Python, pymavlink 2.4.50): перевірка підпису, вікно повторів, білий список, обмеження частоти, контроль втрати каналу; лише еталон, не входить до збірки з 18 модулів |
| `toolkit/test_mesh_router_ref.py` | Його 11 тестів (10 тестів маршрутизатора й один тест імітації), усі проходять; запуск: `cd toolkit && python3 -I -W ignore test_mesh_router_ref.py` |
| `toolkit/mesh_sim.py` | Імітація маршрутизатора в петлі (чистий Python): сценарії відключень проти таймерів 5 с і 45 с; лише логіка маршрутизатора, без радіо, без моделі часу mesh, без цифр дальності чи швидкості; запуск: `cd toolkit && python3 -I -W ignore mesh_sim.py` |
| `26ELE-DESIGN-REPORT.md` | Проєктний звіт: результати за модулями, відкриті проєктні вади, видані вимоги |
| `26ELE-COMPLETION-STATUS.md` | Що закрито, що відкрито, живі рядки аудиту, залишок робіт по черзі |
| `26ELE-CROSS-AUDIT.md` | Перехресний аудит модулів і його вирішення |
| `26ELE-BUILD-STATE.md` | Перелік файлів із хешами, результати і тривалість контролів, відомі обмеження |
| `26ELE-MANUFACTURER-HANDOVER.md` | Передавальний документ простою мовою для стороннього виробника: специфікація матеріалів (BOM), оснастка, трудовитрати, програма приймальних випробувань (ATP) |
| `LAYER3-SPEC.md` | Правила, яких дотримується кожен модуль шару 3 |
| `briefs/BRIEF-<tag>.md` | Технічне завдання для кожного модуля шару 3 (17; для `msh` немає): що модуль мав обчислити |
| `out/pages_fischer26ele_<tag>.md` | Згенеровані сторінки, по одній на модуль (20: `pd`, `sd` і 18 модулів шару 3, зокрема `msh`, сторінка F.LE-MSH); пише збірка, вручну не редагуються |
| `parent/*.md` | Власні документи 26E, для довідки; тут не збираються |

Інші файли: `FROZEN-26E-MANIFEST.txt` (SHA-256 17 заморожених батьківських модулів); контролі
`build_all.py`, `test_26ele.py`, `provable_claims.py`, `audit_crosscheck.py`; модулі та генератори
з розділу 2; `out/` (сторінки, геометрія `loft`, `26ele_base_motion_spec.csv`,
`build_manifest.json`, `build/`).

## 5. З чого почати

| Читач | Порядок читання |
|---|---|
| Виробник | `HOW-IT-WORKS.md`, потім `BUILD-GUIDE.md`, потім `26ELE-MANUFACTURER-HANDOVER.md` (BOM, оснастка, що виміряти спочатку, ATP), потім `out/pages_fischer26ele_mfg.md` і геометрія `loft` в `out/` |
| Системний інженер | `26ELE-SPEC.md`, потім `26ELE-DESIGN-REPORT.md`, потім `out/pages_fischer26ele_mass.md`, потім `26ELE-NOT-IN-SCOPE.md` для інтерфейсів, потім `LAYER3-SPEC.md` і `briefs/` перед зміною модуля |
| Аудитор | `RUN-AND-VERIFY.md` (самостійно запустіть перевірку маніфесту, твердження й аудит), потім `26ELE-BUILD-STATE.md`, розділ 3, потім `26ELE-COMPLETION-STATUS.md` і `26ELE-CROSS-AUDIT.md` |

Основні команди, запуск із цього каталогу (подробиці, тривалість і очікуваний вивід у
`RUN-AND-VERIFY.md`):

```
sha256sum -c FROZEN-26E-MANIFEST.txt     # контроль 1: 17 рядків, кожен OK
python3 build_all.py                     # 40 кроків, близько 58 хв; голосно падає на будь-якій ваді
python3 test_26ele.py                    # 64 тести, близько 20 хв на зібраному дереві (--fast для короткого запуску)
python3 provable_claims.py --check       # 120 тверджень; код виходу 1, якщо хоч одне не підтверджено
python3 audit_crosscheck.py              # 42 перевірки; FAIL означає живу суперечність, код виходу 0 є нормою
```

## 6. Стан і відкриті питання

За `26ELE-COMPLETION-STATUS.md` і `26ELE-BUILD-STATE.md`, розділ 3, на фінальному дереві файлів:

- Маніфест: 17 з 17 OK. Збірка: 40 кроків, 40 OK, 20 модулів із `selfcheck()` PASS, 20 сторінок.
  Твердження: 120 з 120 підтверджено. Тести: 64, OK (запуск ревізії 10, 1 046,9 с).
- Аудит: 42 перехресні перевірки, 16 PASS, 26 FAIL, плюс 7 структурних затінень літералів:
  **33 живі суперечності**, усі вирішені в `26ELE-CROSS-AUDIT.md`. Код виходу 0 за домовленістю.
  Дві нові перевірки, X-38 (маса вузла mesh: `msh` проти `mass` і рядків BOM 26ELE-787 до 789 у
  `mfg`) та X-39 (навантаження вузла mesh: `msh` проти `sys`), обидві PASS.
- `mass`: 10 вимог, 5 виконано, 3 НЕ ВИКОНАНО (R-mass-LE-4 як відхилення, прийняте власником,
  R-mass-LE-5 і R-mass-LE-9 за порогом часу на позиції), R-mass-LE-6 і 7 ВІДКРИТІ до виготовлення
  (зважування першого зразка і джгута).
- `msh`: вимоги R-MSH-1 до 12: 2 враховано (BOOKED: R-MSH-1 і R-MSH-10, холодний пуск наземним
  прогрівом), 8 виконано (R-MSH-2 до 7, 11, 12), 2 ВІДКРИТІ (R-MSH-8 гарячий політ і R-MSH-9 гаряче
  наземне витримування, обидві на стенді).

Залишок робіт у порядку залежностей (`26ELE-COMPLETION-STATUS.md`, розділ 4):

1. Замикання за кількістю гілок: ПІДТВЕРДЖЕНО власником (3 гілки, 3,376 год, на 157 с, близько
   1,3 %, нижче порогу); R-mass-LE-5 і R-mass-LE-9 лишаються НЕ ВИКОНАНИМИ, це прийняте відхилення.
   Жодне рішення не очікується.
2. Вузол mesh. Вирішено 2026-10-07: варіант стандартний одноканальний SC4400E, 258 г, від -40 до
   +85 C, 9-20 В (1134 г і 65 C з листа 2021 року замінено новішими даними; R-MSH-11 ВИКОНАНО;
   замовлення на закупівлю називає SKU, а Silvus підтверджує; двоканальний був би 288 г, +30 г, не
   враховано); холодний пуск наземним прогрівом, без нагрівача і без додаткової маси (вузол вимкнений,
   доки повітря лотка авіоніки не буде на рівні -35 C або вище за наземним зондом; рядок в ATP і в
   контрольному переліку операцій; доводить це холодне витримування на стенді; запасний варіант:
   плівковий нагрівач з термостатом; R-MSH-10 BOOKED); LTE не додається; на 26E-LE немає Starlink.
   Лишається відкритим: власник вимірює споживання на стенді (середня позиція ASSUMED), гарячий
   політ (R-MSH-8) і гаряче наземне витримування (R-MSH-9; на землі вузол живиться лише із
   забороненим передаванням і наземним вентилятором на вході відсіку), та вирішує EMCON-0 (виходити
   з mesh чи далі ретранслювати). Маршрутизатор має лише еталонний код (`toolkit/mesh_router_ref.py`):
   українська сторона переносить і доводить його в SITL і на стенді. Обидва розділи енциклопедії
   (керування Sten 26, LTE mesh C2) тепер прочитано; жоден не дає маршрутизації MAVLink,
   ідентифікаторів систем чи подробиць підпису, тож план ідентифікаторів лишається ПРОПОЗИЦІЄЮ.
3. Перезапустити власників шару 3 (`install`, `prop`, `loft`, `lam`, `sd`, `env`, `sys`) на
   зведених 3 гілках і 62,688 кг; це закриває більшість X-1 до X-14 і X-24.
4. Повторно кваліфікувати розрахункові випадки навантаження 26E при 62,688 кг (R-mass-LE-4).
5. Визначити розташування підсилювачів потужності (PA): у гондолах чи в лотку; перезапустити
   `install` і `env` (вади 4 і 5).
6. Визначити частотний план C2 і заборону передавання (TX inhibit) для випадку спільного діапазону
   (вада 1; тепер вона охоплює канал mesh і лінію 915 МГц).
7. Основа приймання за креном (вада 3): правило частоти зрізу за кутовою швидкістю крену
   залишається НЕ ВИКОНАНИМ на замороженому крилі; закон керування в польоті спирається на наземні
   частотні випробування (GVT).
8. Носова вентиляція (вада 8): у `lam` запропоновано засувний запобіжний клапан 12 см²
   (R-LAM-LE-9; аудит X-25 тепер проходить на папері проти потрібних 8,77 см²); місце клапана
   відкрите (X-25b FAIL: на череві немає вікна відкриття, тож керівник з міцності обирає місце з
   розрідженням не більше 0,40 x q за виміряним Cp); масу клапана (близько 8 г, ESTIMATED) не
   враховано; закривна панель лишається герметичною і заподлицо, без змін. Див. файл рішення щодо
   вентиляції носа.
9. Визначити вимогу щодо бокового вітру або навчання на напрямній (вада 7).
10. Визначити ціль безпеки: оцінка наземного ризику SORA замінює число 1309 (вада 2).

## 7. Ліцензія

Пропрієтарно. Дрон Fischer 26E-LE і цей пакет є пропрієтарним програмним забезпеченням і конструкцією
Яна Фішера, Fischer Ventures EOOD, Болгарія. Усі права захищено. Жодну частину пакета не можна копіювати,
поширювати, змінювати, використовувати для побудови, виробництва, експлуатації чи продажу літального апарата без
письмового дозволу Fischer Ventures EOOD (`PROPRIETARY-NOTICE.md`). Наявність цього повідомлення перевіряє
`test_26ele.py` (клас `TestLicence`): цей README і `provable_claims.py` мають містити текст "Proprietary" і назву
"Fischer Ventures EOOD".

---

*Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.*
