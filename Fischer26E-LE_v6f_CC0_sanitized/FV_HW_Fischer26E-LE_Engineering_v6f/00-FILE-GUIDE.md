# Fischer26E-LE, file guide (revision 10)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, путівник по файлах (ревізія 10)

---

# PART 1: ENGLISH

## 1. What this package is

Fischer26E-LE is the design package of the Fischer 26E-LE, a fixed-wing drone. Internal file and module names keep their `fischer26e` / `fischer26ele` prefixes, because the frozen parent files are pinned by a SHA-256 manifest. It reuses the frozen Fischer 26E airframe and swaps the cooled infrared turret and Starlink terminal for an RF communications payload: a software-defined radio (SDR) unit in the nose, two wing pylons with three masts each, and a dorsal antenna. It also carries the mesh datalink node (a Silvus StreamCaster class node) that every Fischer 26 family aircraft flies. It loiters at 1,000 m above ground, 3 to 5 km behind the front line.

The package is an executable engineering design at preliminary-design level (TRL 2). Nothing has been built or flown. Every module is a Python program that calculates one discipline, writes a report page, and checks itself. It uses only the Python standard library.

## 2. What it tells you (live results, revision 10)

- Takeoff mass 62.688 kg, with a 12S21P battery (3 forward strings), 4,935 Wh.
- Time on station 3.38 h (3.376 h) at 1,000 m AGL. The floor is 3.42 h, so it is not met: 157 s short, about 1.3 %. R-mass-LE-5 and R-mass-LE-9 are NOT MET.
- Launcher ceiling 62.81 kg. Margin +0.12 kg.
- Aft static margin 0.140 of the mean chord.
- Pylon base first-mode floor 19.6 Hz, against a required 16.68 Hz and a wing bending band that tops out at 7.58 Hz.
- First-unit cost about EUR 33.5k to 69.1k in-house scope (USD at 1.1225). The mesh node's price is ASSUMED (USD 3,000 to 9,000, quote only), which is why the cost rose.
- Fleet identification set (the beacon): 179.7 g, 1.36 W mean and 7.6 W burst at the 12 V rail, three sites on the airframe; the cold-day margin of the 433 MHz module is met with two 0.5 W film heaters, the hot-day margin stays open until a bench soak.
- Mesh datalink node (`msh`, page F.LE-MSH): set 452.2 g, 17.4 W mean at the 12 V rail where transmit is permitted, 8 W receive-only in EMCON-0; MAVLink 2 with mandatory signing, 16.4 kbit/s on the flight-controller link (2.2 % of 921600 baud). Node variant ruled: standard single-band SC4400E, 258 g, -40 to +85 C (R-MSH-11 MET; the purchase order names the SKU and Silvus confirms). Cold start by ground pre-warm, no heater, no added mass (R-MSH-10 BOOKED). Requirements: 2 BOOKED, 8 MET, 2 OPEN (R-MSH-8 hot flight, R-MSH-9 hot ground soak, both bench).
- Deviation accepted by the owner: +1.116 kg over the 26E mass match (requirement R-mass-LE-4 is marked NOT MET on purpose).
- Why 3 strings: the mesh node moves the station-time count to 4 strings (63.657 kg, 3.456 h), which breaks the launcher ceiling by 0.845 kg. The package adopts the most strings the launcher accepts, which is 3. The owner confirmed this fallback (a package decision of 2026-10-07 extending the 2026-10-06 ruling); R-mass-LE-5 and R-mass-LE-9 stay NOT MET, an accepted deviation.

## 3. What it does NOT do

- It does not compute any RF performance: no antenna gain, EIRP, jamming, direction finding, pointing or beam figures. This is design rule D7. The payload is treated only as mass, power, heat, mounting, cabling and interlocks.
- It has no wind-tunnel, flight-test or weighing data. Weights are estimated or calculated. Many inputs are marked ASSUMED.
- Several results are bounds, not predictions (for example the pylon finite-element model is a lower bound).

## 4. How the files fit together

Layer 0 is frozen (the 26E parent, 17 files named `fischer26e_*.py`, protected by a SHA-256 manifest). Layer 1 `pd` and layer 2 `sd` set the aircraft and its loads. Layer 3 has 18 modules, one per discipline. A page generator `gen_26ele_*_page.py` turns each module's results into a report page in `out/`.

## 5. The 26 derivative modules (`fischer26ele_*.py`)

The six marked **(rev 8–11 port)** carry the 26E's revision 8–11 work onto this airframe
(`26ELE-HANDOVER-2026-11-02-rev8-11-PORT.md`): operations, denial, wind, the flight-test plan,
the interface document and the cell measurement. Revision 6 (`26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`) books the
station on the racetrack hold pattern in `mass`, `ops`, `wind`, `modes` and `stab`. Two 26E modules of that revision — `aj`
(anti-jamming) and `hard` (the hardened configuration) — are **not** built here, because their
content is payload-RF performance (out of scope, D7) or a re-convergence of a frozen airframe;
their platform parts live in `nav`, `modes` and `sys`. See the handover.

| Module | What it does |
|---|---|
| pd | Layer 1. Swaps the payload and re-closes mass, balance, energy and launch for the stand-off mission. |
| sd | Layer 2. Loads, V-n diagram and what the added parts must carry. |
| dyn | Inertia, flight dynamics, slew disturbance and actuation. |
| env | Cold corner, battery heater, SDR tray in the sun, icing. |
| fcs | Flight-control law checked on the new aircraft's plants. |
| flutter | Aeroelasticity and fatigue of the frozen wing and tail at the new mass and speed. |
| idn | Fleet identification set (the beacon): mass, load, heat, placement on the airframe, harness. |
| install | Forward battery module, SDR tray cooling, nose power bus, pusher and pack. |
| lam | Composite laminates: checks the frozen ones, lays the four new parts ply by ply. |
| loft | Geometry: closed turret well, packed forward module, new ground line, CG. |
| mass | The composed weight statement; picks the string count and publishes the final mass. |
| mfg | Production package for a third-party shop: drawing tree, tooling, BOM, cost, tolerances, tests. |
| msh | The mesh datalink node (`fischer26ele_msh.py`, generator `gen_26ele_msh_page.py`, page `out/pages_fischer26ele_msh.md`, F.LE-MSH): node, mount, two whips and harness mass (BOM rows 26ELE-787 to 789), whip placement, power, heat, MAVLink 2 interface, requirements R-MSH-1 to 12. No range or antenna figure (D7). |
| ops | Launcher, stand-off geometry, rotation of airframes, charging, recovery field, ground hazards. |
| pay | The RF payload as a physical object only: mass, power, heat, mounting, cabling. |
| prop | Propeller and motor at the new operating points. |
| rec | Parachute, airbag, gimbal stow rule, landing and the pylon fuse. |
| sig | Radar, infrared, acoustic and visual signatures of the aircraft. |
| sys | Electrical load by phase, EMCON modes (including the mesh node's draw), the aircraft's own C2 link, hazards, requirements. |
| stab | Stiffness and first mode of the gimbal's mounting base; turbulence motion at the pad; base-motion table. |
| nav | **(rev 8–11 port)** Navigation and control under GNSS denial: dead reckoning, the GNSS CRPA J/S, the no-RTL rally policy, the recovery zone. The aircraft as fitted has no camera, so dead reckoning is the only chain once GNSS is gone (R-NAV-LE-8). |
| wind | **(rev 8–11 port)** Holding a ground-fixed orbit in wind at 1,000 m AGL: the hold wind, the station time it costs, a PLACEHOLDER climatology (ERA5, R-WIND-LE-2), the availability and the fleet. |
| modes | **(rev 8–11 port)** Flight-controller behaviour: the mode set, the sortie state machine, the failsafe matrix (with the mast-stow and payload interlocks), arming without GNSS, the operator's command set. No parameter file is written yet (R-MODES-LE-7). |
| ftp | **(rev 8–11 port)** The flight-test plan: eight ground gates (G2 the cell, G8 the payload integration), a rail campaign and nine flight phases to a 24 h overwatch. The EW payload's own flight test is the integrator's (D7). |
| icd | **(rev 8–11 port)** The interface control document: rails, buses, the servo map, the aircraft's own C2 and GNSS links, the mesh node's MAVLink, the joints and the launcher. The payload's internals are physical items only (D7). |
| cell | **(rev 8–11 port)** The cell measurement: the twelve-test matrix with acceptance numbers for the composed aircraft. The finding: no fade budget against the page floor — the station is under it at full delivery (R-mass-LE-5). |

## 6. Tools

- `build_all.py`: runs all 52 steps (26 modules plus 26 pages) in dependency order.
- `test_26ele.py`: the regression suite (structure, physics sanity, scope rule, repeatability) plus the two ported classes `TestRevision8Port` and `TestCellMeasurementPort`, and `TestHoldPatternBooking` (revision 6: the racetrack station booking across mass/ops/wind/modes/stab).
- `provable_claims.py --check`: re-derives 128 headline claims (120 plus 8 `LE_*`) from live values.
- `requirements_register.py [--check]`: indexes every `R-<TAG>-n` and `R-<TAG>-LE-n` from the pages and the modules into `out/26ELE-REQUIREMENTS.md`; `--check` exits non-zero on an orphan.
- `cell_bench_reduce.py`: turns the cell bench CSV into the `pd`/`env`/`sys` symbols the measurement replaces (cell-agnostic; the 26E-LE flies the frozen cell).
- `audit_crosscheck.py`: compares every shared number across modules. It reports 42 checks, 16 pass, 26 live contradictions plus 7 re-bound constants (33 live in total). Each is explained in the cross-audit. The new checks X-38 (mesh node mass: `msh`, `mass` and BOM rows 26ELE-787 to 789) and X-39 (mesh node load: `msh` and `sys`) both pass. A FAIL means a live contradiction, not a crash.
- `toolkit/mesh_router_ref.py`: reference code for the mesh MAVLink 2 router (pure Python, pymavlink 2.4.50, about 250 lines). Reference only: not in the 18-module build, not scanned by the build or the tests.
- `toolkit/test_mesh_router_ref.py`: its 11 tests (10 router tests and one simulation test), all pass. Run `cd toolkit && python3 -I -W ignore test_mesh_router_ref.py`.
- `toolkit/mesh_sim.py`: loopback simulation of the router (pure Python) against the 5 s and 45 s timers. Router logic only: no radio, no mesh timing model, no range or rate figures. Run `cd toolkit && python3 -I -W ignore mesh_sim.py`.
- `FROZEN-26E-MANIFEST.txt`: SHA-256 hashes of the 17 frozen parent files. `sha256sum -c` must show 17 OK.

## 7. Documents (`*.md`)

- `README.md`: start here (English and Ukrainian).
- `BUILD-GUIDE.md`: step-by-step construction guide (English and Ukrainian).
- `HOW-IT-WORKS.md`: how the aircraft and each subsystem work, and how the package models them (English and Ukrainian).
- `RUN-AND-VERIFY.md`: how to run, test and verify the package (English and Ukrainian).
- `00-FILE-GUIDE.md`: this file.
- `26ELE-DESIGN-REPORT.md`: the full design, decisions, requirements and verification.
- `26ELE-COMPLETION-STATUS.md`: what is done, what is open.
- `26ELE-CROSS-AUDIT.md`: every cross-module contradiction and how it was settled.
- `26ELE-BUILD-STATE.md`: gate results, file hashes, run times.
- `26ELE-MANUFACTURER-HANDOVER.md`: what a shop needs to build the aircraft.
- `26ELE-NOT-IN-SCOPE.md` and `26ELE-SPEC.md`, `LAYER3-SPEC.md`: scope rules and module specifications.
- `26ELE-CHANGELOG-2026-11-02-to-11-03_EN-UK.md`: change log for revisions 5, 6 and 6b (the rev 8–11 port, the racetrack hold pattern, the proprietary licence, sole ownership). English and Ukrainian.
- `26ELE-HANDOVER-2026-10-06-RESPONSE.md`: answer to the 2026-10-06 handover (identification set added, owner decisions, items for other packages). English and Ukrainian.
- `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md`: the nose vent decision (latched relief flap, not slots in the closure panel; site left to the structural lead). English and Ukrainian. Read next to `Fischer26E-LE_OWNER-TOOLKIT_EN-UK.md` section E.
- `Fischer26E-LE_PSEUDOCODE-FLIGHT-LOGIC_EN-UK.md`: flight and mission logic as pseudo code for the Fischer 26E-LE.
- `briefs/BRIEF-*.md`: one short brief per module (17; `msh` has none).

## 8. Output files (`out/`)

- `pages_fischer26ele_*.md`: the report page of each module (20, including `pages_fischer26ele_msh.md`).
- `26ele_ga_3view.svg`, `26ele_inboard.svg`: drawings.
- `26ele_loft.obj`: 3D mesh of the outer shape. `26ele_sections.dxf`: cross-sections for CAD. `26ele_station_offsets.txt`: station table.
- `26ele_base_motion_spec.csv`: turbulence motion at the pylon pad (rate, acceleration) for light, moderate and severe air. This is the input for whoever designs the gimbal loop.
- `build_manifest.json`, `build/`: record of the last build.
- The `26e_*` files are the parent aircraft's equivalents, for comparison.

## 9. How to run it

1. Python 3.13, nothing to install.
2. `sha256sum -c FROZEN-26E-MANIFEST.txt` (expect 17 OK).
3. `python3 build_all.py` (about 58 min), then `python3 test_26ele.py`, `python3 provable_claims.py --check`, `python3 audit_crosscheck.py`.
4. To run one module: `python3 fischer26ele_mass.py`. Each prints its results and runs its own self-checks.

## 10. Open items

- String closure: confirmed by the owner (3 strings, 157 s under the floor); R-mass-LE-5 and R-mass-LE-9 stay NOT MET, an accepted deviation. No decision is waiting.
- Mesh node: ruled 2026-10-07 are the variant (standard single-band SC4400E; the purchase order names the SKU and Silvus confirms), the cold start (ground pre-warm, node off until the tray air is at or above -35 C; a bench cold soak proves it; heater only as fallback), no LTE and no Starlink. Still open: the owner bench-measures the draw (the mean position is ASSUMED), the hot flight case (R-MSH-8) and the hot ground soak (R-MSH-9, with transmit inhibited and the ground fan), and decides EMCON-0. Both encyclopedia chapters (Sten 26 control, LTE mesh C2) are now read. The router has reference code only (`toolkit/mesh_router_ref.py`); the Ukrainian side ports and proves it.
- The manufacturer must accept the co-laid cure of the pylon pad plies (requirement R-STAB-LE-7).
- The nose vent (X-25, X-25b): a latched relief flap of 12 cm2 is proposed (R-LAM-LE-9); the area passes on paper, the flap site is open (the belly has no opening window; the structural lead picks a site from a measured Cp), the flap mass (about 8 g, ESTIMATED) is not booked, and the closure panel is unchanged, sealed and flush. Vent gas is 17 times the compartment volume.
- Some inputs are assumptions (shear factor 0.95, 5x gimbal handover ratio). Propeller 1P guard is deferred to prototype tuning.
- Install and prop still run at the parent's 61.41 kg.
- The 26ELE-* documents, the handover and the briefs are English only. README, BUILD-GUIDE, HOW-IT-WORKS, RUN-AND-VERIFY and this guide are bilingual.
- Inconsistencies found while writing the guides, not fixed in the code: the `pd` docstring says an `ew` module owns antenna and pointing analysis (contradicts D7; no such module exists); the `stab` docstring still describes Dryden turbulence (the adopted basis is von Karman, L = 2,500 ft); R-sys-LE-2 says 24 V at the pylon but R-install-LE-9 says 28 V; R-sys-LE-12 sizes the vent for 48 cells but the adopted forward module has 36; the keel bulkhead station has four values across documents (0.371, 0.391, 0.416, 0.4825 m); the handover omits the 5,405 N catapult shoe load that ops reports as not covered. The builder must resolve these with the designer before cutting parts.

---

# ЧАСТИНА 2: УКРАЇНСЬКОЮ

## 1. Що це за пакет

Fischer26E-LE це пакет проєктування Fischer 26E-LE, безпілотника літакового типу. Внутрішні імена файлів і модулів зберігають префікси `fischer26e` / `fischer26ele`, бо заморожені батьківські файли закріплені маніфестом SHA-256. Він використовує незмінну конструкцію планера Fischer 26E, а охолоджувану інфрачервону турель і термінал Starlink замінює на радіочастотне навантаження зв'язку: блок програмно-визначуваного радіо (SDR) у носі, два пілони на крилі по три щогли кожен і спинну антену. Він також несе вузол mesh-каналу даних (клас Silvus StreamCaster), який використовує кожен літак родини Fischer 26. Літак патрулює на висоті 1 000 м над землею, за 3-5 км від лінії фронту.

Пакет це виконуваний інженерний проєкт на рівні попереднього проєктування (TRL 2). Нічого не збудовано і не облітано. Кожен модуль це програма на Python, яка розраховує одну дисципліну, пише сторінку звіту і перевіряє себе сама. Потрібна лише стандартна бібліотека Python.

## 2. Що він показує (актуальні результати, ревізія 10)

- Злітна маса 62,688 кг, батарея 12S21P (3 передні гілки), 4 935 Вт·год.
- Час на позиції 3,38 год (3,376 год) на висоті 1 000 м над землею. Мінімум 3,42 год, тобто не виконано: бракує 157 с, близько 1,3 %. R-mass-LE-5 і R-mass-LE-9 НЕ ВИКОНАНО.
- Стеля катапульти 62,81 кг. Запас +0,12 кг.
- Запас задньої статичної стійкості 0,140 середньої хорди.
- Нижня межа першої моди основи пілона 19,6 Гц, за вимоги 16,68 Гц і смуги згину крила до 7,58 Гц.
- Вартість першого екземпляра приблизно 33,5-69,1 тис. євро (власний обсяг робіт, долар за курсом 1,1225). Ціна вузла mesh є припущенням (ASSUMED: 3 000-9 000 доларів, лише запит), через що вартість зросла.
- Комплект ідентифікації парку (маяк): 179,7 г, 1,36 Вт середнє і 7,6 Вт імпульс на шині 12 В, три місця на планері; запас модуля 433 МГц на морозі на межі не виконано.
- Вузол mesh-каналу даних (`msh`, сторінка F.LE-MSH): комплект 452,2 г, 17,4 Вт середнє на шині 12 В там, де передавання дозволене, 8 Вт лише на прийом в EMCON-0; MAVLink 2 з обов'язковим підписом, 16,4 кбіт/с на лінії польотний контролер-ядро (2,2 % від 921600 бод). Варіант вирішено: стандартний одноканальний SC4400E, 258 г, від -40 до +85 C (R-MSH-11 ВИКОНАНО; замовлення на закупівлю називає SKU, а Silvus підтверджує). Холодний пуск наземним прогрівом, без нагрівача і без додаткової маси (R-MSH-10 BOOKED). Вимоги: 2 BOOKED, 8 виконано, 2 ВІДКРИТІ (R-MSH-8 гарячий політ, R-MSH-9 гаряче наземне витримування, обидві на стенді).
- Відхилення, прийняте власником: +1,116 кг понад масу 26E (вимога R-mass-LE-4 навмисно позначена як НЕ ВИКОНАНА).
- Чому 3 гілки: вузол mesh переносить кількість гілок за часом на позиції на 4 гілки (63,657 кг, 3,456 год), що перевищує граничну масу катапульти на 0,845 кг. Пакет приймає найбільшу кількість гілок, яку катапульта допускає, тобто 3. Власник підтвердив це запасне правило (рішення пакета від 2026-10-07, що розширює рішення від 2026-10-06); R-mass-LE-5 і R-mass-LE-9 лишаються НЕ ВИКОНАНИМИ, це прийняте відхилення.

## 3. Чого він НЕ робить

- Він не розраховує жодних радіочастотних характеристик: ні посилення антени, ні ЕІВП, ні глушіння, ні пеленгування, ні наведення, ні параметрів променя. Це правило проєкту D7. Навантаження розглядається лише як маса, живлення, тепло, кріплення, кабелі та блокування.
- У нього немає даних аеродинамічної труби, льотних випробувань чи зважування. Маси оціночні або розрахункові. Багато вхідних даних позначено ASSUMED (припущення).
- Частина результатів це межі, а не прогнози (наприклад, скінченно-елементна модель пілона дає нижню межу).

## 4. Як файли пов'язані між собою

Шар 0 заморожений (батьківський 26E, 17 файлів `fischer26e_*.py`, захищених маніфестом SHA-256). Шар 1 `pd` і шар 2 `sd` задають літак і навантаження. Шар 3 має 18 модулів, по одному на дисципліну. Генератор сторінок `gen_26ele_*_page.py` перетворює результати модуля на сторінку звіту в `out/`.

## 5. 20 похідних модулів (`fischer26ele_*.py`)

| Модуль | Що робить |
|---|---|
| pd | Шар 1. Міняє навантаження і заново замикає масу, центрування, енергію та старт для місії на дистанції. |
| sd | Шар 2. Навантаження, діаграма V-n і те, що мають витримувати додані деталі. |
| dyn | Інерція, динаміка польоту, збурення від повороту і приводи. |
| env | Холодний кут, нагрівач батареї, лоток SDR на сонці, обмерзання. |
| fcs | Закон керування польотом, перевірений на моделях нового літака. |
| flutter | Аеропружність і втома незмінного крила та хвоста при новій масі та швидкості. |
| idn | Комплект ідентифікації парку (маяк): маса, навантаження, нагрів, розміщення на планері, джгути. |
| install | Передній модуль батареї, охолодження лотка SDR, шина живлення носа, штовхальний гвинт і батарея. |
| lam | Композитні пакети: перевірка незмінних, пошарова укладка чотирьох нових деталей. |
| loft | Геометрія: закритий отвір турелі, упакований передній модуль, нова лінія землі, центрування. |
| mass | Зведена відомість мас; обирає кількість гілок і публікує остаточну масу. |
| mfg | Виробничий пакет для стороннього цеху: дерево креслень, оснащення, специфікація, вартість, допуски, випробування. |
| msh | Вузол mesh-каналу даних (`fischer26ele_msh.py`, генератор `gen_26ele_msh_page.py`, сторінка `out/pages_fischer26ele_msh.md`, F.LE-MSH): маса вузла, кріплення, двох штирових антен і джгутів (рядки BOM 26ELE-787 до 789), розміщення антен, живлення, тепло, інтерфейс MAVLink 2, вимоги R-MSH-1 до 12. Жодних значень дальності чи антени (D7). |
| ops | Катапульта, геометрія стояння на дистанції, ротація літаків, заряджання, майданчик посадки, наземні небезпеки. |
| pay | Радіонавантаження лише як фізичний об'єкт: маса, живлення, тепло, кріплення, кабелі. |
| prop | Гвинт і двигун у нових робочих точках. |
| rec | Парашут, подушка безпеки, правило складання гімбала, посадка і запобіжник пілона. |
| sig | Радіолокаційна, інфрачервона, акустична і візуальна помітність. |
| sys | Електричне навантаження за фазами, режими EMCON (зокрема споживання вузла mesh), власний канал C2, небезпеки, вимоги. |
| stab | Жорсткість і перша мода основи гімбала; рух від турбулентності в місці кріплення; таблиця руху основи. |

## 6. Інструменти

- `build_all.py`: запускає всі 40 кроків (20 модулів і 20 сторінок) у порядку залежностей. Близько 58 хвилин.
- `test_26ele.py`: 64 тести (структура, правдоподібність фізики, правило обсягу, відтворюваність). Близько 20 хвилин на зібраному дереві.
- `provable_claims.py --check`: заново виводить 120 ключових тверджень з актуальних значень.
- `audit_crosscheck.py`: порівнює кожне спільне число між модулями. Дає 42 перевірки, 16 пройдено, 26 живих суперечностей і 7 перевизначених констант (33 живі загалом). Кожну пояснено в перехресному аудиті. Нові перевірки X-38 (маса вузла mesh: `msh`, `mass` і рядки BOM 26ELE-787 до 789) та X-39 (навантаження вузла mesh: `msh` і `sys`) обидві пройдено. FAIL означає живу суперечність, а не збій програми.
- `toolkit/mesh_router_ref.py`: еталонний код маршрутизатора MAVLink 2 для mesh (чистий Python, pymavlink 2.4.50, близько 250 рядків). Лише еталон: не входить до збірки з 18 модулів, збірка і тести його не скануюють.
- `toolkit/test_mesh_router_ref.py`: його 11 тестів (10 тестів маршрутизатора й один тест імітації), усі проходять. Запуск: `cd toolkit && python3 -I -W ignore test_mesh_router_ref.py`.
- `toolkit/mesh_sim.py`: імітація маршрутизатора в петлі (чистий Python) проти таймерів 5 с і 45 с. Лише логіка маршрутизатора: без радіо, без моделі часу mesh, без цифр дальності чи швидкості. Запуск: `cd toolkit && python3 -I -W ignore mesh_sim.py`.
- `FROZEN-26E-MANIFEST.txt`: хеші SHA-256 17 заморожених батьківських файлів. `sha256sum -c` має показати 17 OK.

## 7. Документи (`*.md`)

- `README.md`: почніть звідси (англійською та українською).
- `BUILD-GUIDE.md`: покрокова інструкція зі збирання (англійською та українською).
- `HOW-IT-WORKS.md`: як працюють літак і кожна підсистема та як їх моделює пакет (англійською та українською).
- `RUN-AND-VERIFY.md`: як запускати, тестувати й перевіряти пакет (англійською та українською).
- `00-FILE-GUIDE.md`: цей файл.
- `26ELE-DESIGN-REPORT.md`: повний проєкт, рішення, вимоги і верифікація.
- `26ELE-COMPLETION-STATUS.md`: що зроблено, що відкрите.
- `26ELE-CROSS-AUDIT.md`: кожна суперечність між модулями і як її розв'язано.
- `26ELE-BUILD-STATE.md`: результати перевірок, хеші файлів, час виконання.
- `26ELE-MANUFACTURER-HANDOVER.md`: що потрібно цеху, щоб збудувати літак.
- `26ELE-CHANGELOG-2026-11-02-to-11-03_EN-UK.md`: журнал змін редакцій 5, 6 і 6b (перенесення ред. 8–11, схема утримання «іподром», пропрієтарна ліцензія, одноосібне право власності). Англійською та українською.
- `26ELE-HANDOVER-2026-10-06-RESPONSE.md`: відповідь на передачу від 2026-10-06 (додано комплект ідентифікації, рішення власника, питання інших пакетів). Англійською та українською.
- `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md`: рішення щодо вентиляції носа (засувний запобіжний клапан, а не прорізи в закривній панелі; місце за керівником з міцності). Англійською та українською. Читати поруч з `Fischer26E-LE_OWNER-TOOLKIT_EN-UK.md`, розділ E.
- `Fischer26E-LE_PSEUDOCODE-FLIGHT-LOGIC_EN-UK.md`: логіка польоту і місії у вигляді псевдокоду для Fischer 26E-LE.
- `26ELE-NOT-IN-SCOPE.md`, `26ELE-SPEC.md`, `LAYER3-SPEC.md`: правила обсягу і специфікації модулів.
- `briefs/BRIEF-*.md`: коротка довідка на кожен модуль (17; для `msh` немає).

## 8. Вихідні файли (`out/`)

- `pages_fischer26ele_*.md`: сторінка звіту кожного модуля (20, зокрема `pages_fischer26ele_msh.md`).
- `26ele_ga_3view.svg`, `26ele_inboard.svg`: креслення.
- `26ele_loft.obj`: 3D-сітка зовнішньої форми. `26ele_sections.dxf`: перерізи для CAD. `26ele_station_offsets.txt`: таблиця станцій.
- `26ele_base_motion_spec.csv`: рух від турбулентності в місці кріплення пілона (швидкість кута, прискорення) для слабкої, помірної та сильної турбулентності. Це вхідні дані для того, хто проєктує контур керування гімбалом.
- `build_manifest.json`, `build/`: запис останньої збірки.
- Файли `26e_*` це відповідники батьківського літака для порівняння.

## 9. Як запустити

1. Python 3.13, нічого встановлювати не треба.
2. `sha256sum -c FROZEN-26E-MANIFEST.txt` (очікується 17 OK).
3. `python3 build_all.py` (близько 58 хв), потім `python3 test_26ele.py`, `python3 provable_claims.py --check`, `python3 audit_crosscheck.py`.
4. Щоб запустити один модуль: `python3 fischer26ele_mass.py`. Кожен друкує результати і виконує власні самоперевірки.

## 10. Відкриті питання

- Замикання за кількістю гілок: підтверджено власником (3 гілки, на 157 с нижче порогу); R-mass-LE-5 і R-mass-LE-9 лишаються НЕ ВИКОНАНИМИ, це прийняте відхилення. Жодне рішення не очікується.
- Вузол mesh: 2026-10-07 вирішено варіант (стандартний одноканальний SC4400E; замовлення на закупівлю називає SKU, а Silvus підтверджує), холодний пуск (наземний прогрів, вузол вимкнений, доки повітря лотка не буде на рівні -35 C або вище; доводить це холодне витримування на стенді; нагрівач лише як запасний варіант), без LTE і без Starlink. Лишається відкритим: власник вимірює споживання на стенді (середня позиція ASSUMED), гарячий політ (R-MSH-8) і гаряче наземне витримування (R-MSH-9, із забороненим передаванням і наземним вентилятором) та вирішує EMCON-0. Обидва розділи енциклопедії (керування Sten 26, LTE mesh C2) тепер прочитано. Маршрутизатор має лише еталонний код (`toolkit/mesh_router_ref.py`); українська сторона переносить і доводить його.
- Виробник має погодити спільну полімеризацію шарів майданчика пілона (вимога R-STAB-LE-7).
- Носова вентиляція (X-25, X-25b): запропоновано засувний запобіжний клапан 12 см2 (R-LAM-LE-9); площа проходить на папері, місце клапана відкрите (на череві немає вікна відкриття; керівник з міцності обирає місце за виміряним Cp), маса клапана (близько 8 г, ESTIMATED) не враховано, закривна панель без змін, герметична і заподлицо. Об'єм газу у 17 разів перевищує об'єм відсіку.
- Деякі вхідні дані є припущеннями (коефіцієнт зсуву 0,95, співвідношення передачі гімбала 5:1). Перевірка гвинта 1P відкладена до налаштування прототипу.
- Install і prop досі розраховані на масу батьківського літака 61,41 кг.
- Документи 26ELE-*, handover і briefs існують лише англійською. README, BUILD-GUIDE, HOW-IT-WORKS, RUN-AND-VERIFY і цей путівник двомовні.
- Невідповідності, виявлені під час написання путівників, у коді не виправлено: у docstring `pd` сказано, що модуль `ew` відповідає за антену й наведення (суперечить D7; такого модуля немає); docstring `stab` досі описує турбулентність Драйдена (прийнята основа Кармана, L = 2 500 ft); R-sys-LE-2 вимагає 24 В на пілоні, а R-install-LE-9 28 В; R-sys-LE-12 розраховує отвір скидання на 48 елементів, а прийнятий передній модуль має 36; станція кілевої перебірки має чотири значення в різних документах (0,371, 0,391, 0,416, 0,4825 м); handover не містить навантаження 5 405 Н на башмак катапульти, яке ops позначає як непокрите. Виробник має узгодити це з проєктантом до різання деталей.
