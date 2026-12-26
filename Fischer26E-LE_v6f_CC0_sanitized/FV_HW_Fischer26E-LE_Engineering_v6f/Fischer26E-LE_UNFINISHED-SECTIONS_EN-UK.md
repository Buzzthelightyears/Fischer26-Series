# Fischer26E-LE, Fischer 26E-LE: unfinished sections and handoff to the Ukrainian side

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, Fischer 26E-LE: незавершені розділи і передача українській стороні

Revision 10, 2026-10-07. Aircraft model / Модель літака: Fischer 26E-LE only. / Лише Fischer 26E-LE.

English first, then Ukrainian. / Спочатку англійською, потім українською.

---

# ENGLISH

## 1. Position

The package is an executable design at TRL 2. It leads the builder to the right path and states where its numbers end. Nothing here has been built, simulated in SITL or flown. What follows is what is not finished and who has to finish it.

## 2. Unfinished sections, in order of priority (revision 10, after the mesh node)

Status key: FIXED = closed in the package. NARROWED = part closed, the remainder needs the Ukrainian side. OPEN = nothing more can be done in this package.

| # | Section | State now | What the Ukrainian side still does | Where |
|---|---|---|---|---|
| 1 | 433 MHz module temperature (R-IDN-6, R-IDN-7) | NARROWED. Vendor limits (-40/+85 C) now cited. Cold: two 0.5 W thermostat film heaters booked (26ELE-786, 12 g, cold corner only), margin +6.2 K, R-IDN-7 MET. Hot margin still OPEN, bounded only | Bench thermal soak of the three units at both extremes | `out/pages_fischer26ele_idn.md` sections 3 and 4 |
| 2 | IFF firmware | NARROWED. Vendor figures recorded: 433 channel base 410.125 MHz at 1 MHz spacing (CH 0 to 83), receive current 13 to 14 mA. Firmware still never compiled, eFuse HMAC never compared to software HMAC | First compile, one sacrificial board for the HMAC comparison, first link on a channel above 0 and below 83, then set `verified=True` in `channel_plan.py` | `OWNER-TOOLKIT` section D |
| 3 | ArduPlane | NARROWED. Starter parameter file drafted (battery, failsafe, parachute, catapult). No gains, no frame file, nothing compiled, no SITL run | SITL first, then bench, rail, flight | `OWNER-TOOLKIT` section A, pseudo code section 8 |
| 4 | Tail heave mode with the boom-side set | OPEN, bound only: 97 g on a 5.52 kg row, -0.88 percent, -0.047 Hz on 5.39 Hz, inside the 0.54 Hz notch half-band | Ground vibration test of the tail with the set fitted | `idn` R-IDN-10 |
| 5 | Whip clearance to the parachute lines (R-IDN-8) | FIXED on paper. Geometry check added: every whip tip at least 0.10 m from riser and bridle line over yaw +/-25 deg and line pitch 5 to 45 deg (both ASSUMED); worst 0.43 m. MET | Drop test with the whips fitted | `idn` |
| 6 | Clearance to the platform's C2 and GNSS antennas (R-IDN-9) | FIXED on paper. The 433 MHz whip moved from the nose tip to the forward crown (x 1.15 m); closest approach 0.73 m against the 0.69 m rule (one wavelength, ASSUMED). The margin is thin, 0.04 m. MET by geometry only | Bench coupling check of band to C2 and GNSS | `idn` |
| 7 | Provisioning at fleet scale | NARROWED. Plan drafted: about 13 min of bench work per set, about 35 sets per bench shift, 10 percent spares, sacrificial-board gate before any batch. Times ASSUMED | Time the first ten units and replace the assumed times | `OWNER-TOOLKIT` section B |
| 8 | Pylon base co-laid pad (R-STAB-LE-7) | NARROWED. Acceptance letter template drafted. The shop's written answer cannot come from the package | Send the letter, file the signed answer before the first wing is laid | `OWNER-TOOLKIT` section C |
| 9 | PAY-20 acceptance line | FIXED on paper, with a condition. Still air: 106.5 C, cannot pass. With a ground-support fan of 1.0 m/s on the duct inlet: 80 C against 85 C (margin 5 K assumed). ATP line now states the fan | Run the soak with the fan and record its speed; confirm the margin on the bench | `install`, `mfg` PAY-20 |
| 10 | Nose vent (audit X-25) | NARROWED. Decision made: a latched relief flap, sealed in flight, at a low-suction site. ops requires 8.77 cm2; lam proposes 12 cm2 (R-LAM-LE-9), so X-25 passes on paper. Slots in the closure panel were rejected (the panel is laid without a cut and stays sealed and flush). X-25b FAILS: the belly has no opening window, so the site is open; it may see at most 0.40 x q. Flap mass about 8 g, ESTIMATED, not booked | Structural lead chooses the site from a measured Cp, then the blow-down test, the drawing and the mass booking | `NOSE-VENT-DECISION`, `OWNER-TOOLKIT` section E, `26ELE-CROSS-AUDIT.md` |
| 11 | Home-energy and glide figures in the pseudo code | FIXED. The figures were current, but two definitions looked like a conflict. 9.4 km is the glide from 1,000 m down to the 413 m recovery floor (fcs); 16.18 km is dead-stick all the way to the ground (ops). Both now labelled. Cold hotel load updated to 183.3 W | None | pseudo code section 1 |
| 12 | Detail tables in the cross audit and status documents | FIXED. Values re-read from the live audit and page outputs (mass, ops, mfg, idn, CG fit table). Counts now (live audit): 42 checks, PASS 16, FAIL 26, 7 literal shadows, 33 live in total | None | `26ELE-CROSS-AUDIT.md`, status documents |
| 13 | String closure after the mesh node | NARROWED. Owner confirmed the fallback on 2026-10-07: the node (0.452 kg, 17.4 W mean) moves the station-time count to 4 strings, 0.845 kg over the launcher ceiling, so the package takes the most strings the launcher accepts. 3 strings, 12S21P, MTOW 62.688 kg, station time 3.376 h, 157 s (about 1.3 percent) under the 3.42 h floor. R-mass-LE-5 and R-mass-LE-9 stay NOT MET as an accepted deviation; R-mass-LE-4 is +1.116 kg over the 26E | Nothing to decide. If the floor must be held, raise the launcher ceiling by 0.85 kg or take mass out elsewhere | `out/pages_fischer26ele_mass.md` |
| 14 | Mesh node variant, mass and price | NARROWED. Variant FIXED (R-MSH-11 MET): the Silvus 2026 datasheet lists the standard SC4400E at 258 g and -40 to +85 C (dual band 288 g, OEM fin variants 861 g and 1009 g); the 2021 sheet's 1134 g is not a current standard variant. Owner ruled standard single band. The sheet was read through a summariser. Price OPEN: USD 3,000 to 9,000 is ASSUMED, no public price was found, quote only, ITAR | Name the SKU on the purchase order and have Silvus confirm mass; obtain a quote and the export status | `SILVUS-QUOTE-REQUEST` (draft request and checklist), `fischer26ele_msh.py`, `out/pages_fischer26ele_msh.md` |
| 15 | Mesh node heat | NARROWED. Cold (R-MSH-10 BOOKED): owner ruled a ground pre-warm, no heater, no mass; the node stays off until tray air is at or above -35 C on a ground probe (5 K margin ASSUMED), a line in the ATP and the ops checklist. Hot ground (R-MSH-9 OPEN): the node is powered on the ground only with transmit inhibited and the ground fan on (82 C, +3 K; 98 C at the mean draw is not permitted). Hot flight (R-MSH-8 OPEN): 78 C, +7 K at the bracket-coupled coefficient, 124 C in still air | Bench: hot soak with the fan, flight-case measurement with the real bracket coupling, cold soak to prove the pre-warm; a heater is the fallback | `msh` |
| 16 | Mesh router code and bench | NARROWED. Reference code written and unit-tested: `toolkit/mesh_router_ref.py` with `toolkit/test_mesh_router_ref.py` (11 tests pass: 10 router tests and one simulation test). It does the signature check, replay windows, per-class whitelist, rate limit, ADSB_VEHICLE re-publish of peer positions, no forwarding of peer commands, and the 5 s and 45 s link supervision. It is not compiled for the aircraft, not on the SDR core, not run in SITL, no key provisioning. Stock mavlink-router still lacks all of it. Timeouts and rate limits are ASSUMED. `toolkit/mesh_sim.py` is a pure Python loopback simulation of the router logic only (no radio, no mesh timing model, no range or rate figures, D7). The encyclopedia's 5 to 30 s mesh reconvergence (CITED, D7) is the basis of the 45 s both-links timeout, the top of the span plus 50 percent (ASSUMED, owner ruling 2026-10-07); the failsafe acts 15 s later than at 30 s, 806 m of flight instead of 537 m at the 17.90 m/s station cruise | Port the logic to the SDR core, run it in SITL with two vehicles, then bench and rail; measure reconvergence and set the timeouts | `toolkit/`, `OWNER-TOOLKIT` section F, pseudo code |
| 17 | Encyclopedia chapters | FIXED. Both chapters (Sten 26 control, LTE mesh C2) were read on 2026-10-07. They agree with the design: Silvus 300 MHz primary with a 868/915 MHz fallback, the 26E-LE Starlink-independent. They give no MAVLink routing, system ids or signing detail, so the id plan stays a proposal. The encyclopedia quotes 2 Mbps in one chapter and 40 Mbps in another; both are quoted claims only (D7) | Confirm the id plan against the 26E's own plan | `MESH-LINK-REENGINEERING` |

What this round could not do, stated plainly: compile firmware, run SITL, run a ground vibration test, get a shop's signature, run a thermal soak or a drop test. Those are hardware and people.

## 3. Owner decisions that block the flight code

| Decision | Recommendation |
|---|---|
| Beacon on in EMCON-0 (EMCON-0 is defined as zero radiated) | Decide explicitly. The package books the beacon on in every mode |
| Fail closed on loss of companion (2.5) | Adopt |
| Stale vouches keep inhibiting, never expire into permission (2.6) | Adopt, plus an owner-set maximum inhibit time that sends the aircraft to RETURN |
| `FRIENDLY_GUARD_DEG` (2.7) | Keep D7. State that it is set operationally, not by this package |
| Shared radios for beacon and receive, or a separate receive set (+119 g) | Shared (adopted) |
| Cold-case fix for the 433 MHz module | Heaters adopted and booked (two 0.5 W film heaters). Confirm, or choose a wider-temperature part |
| String closure fallback (3 strings, 157 s under the station-time floor) | RULED 2026-10-07: confirmed. Raising the ceiling is blocked by the 0.012 g launcher margin, and the node cannot be cut enough even at its 8 W floor |
| Mesh node variant | RULED 2026-10-07: standard single band, 258 g, +85 C (2026 datasheet). The purchase order names the SKU. Price still needs a quote |
| Mesh in EMCON-0 (receive only at 8 W, transmit inhibited) | Adopt |
| Cold start of the node (6.5 K below its limit) | RULED 2026-10-07: ground pre-warm, no heater. Tray air at or above -35 C before switch-on. Heater is the fallback if the bench cold soak fails |
| LTE as a further link | RULED 2026-10-07: not added. Keep the 915 MHz link as the fallback |
| Keep the aircraft's own 915 MHz link as the independent fallback | Keep (the Sten 26 chapter has the same arrangement) |
| Starlink on the 26E-LE (none booked) | Keep none: the Sten 26 chapter states the 26E-LE is Starlink-independent. Beyond the nearest relay only the 915 MHz link remains |

## 4. Outside this package

Fischer 26E relay and burst power (3.1 to 3.6), Fischer 26-M items (4.1 to 4.6), K4 mast saturated-soil anchoring and head-cartridge transmit (5.1 to 5.5), Lisa 26 (6.1 to 6.3), backhaul, Delta as a fielded service, the correlation layer. Item by item: `26ELE-HANDOVER-2026-10-06-RESPONSE.md`. A frozen 26E module is never edited to do any of this.

## 5. Scope

D7 holds. No pointing, beam, reach, antenna-gain or link-budget figure exists in this package. The RF payload is a black-box physical subsystem.

---

# УКРАЇНСЬКОЮ

## 1. Позиція

Пакет це виконуваний проєкт на рівні TRL 2. Він веде виробника правильним шляхом і вказує, де закінчуються його числа. Нічого не побудовано, не промодельовано в SITL і не випробувано в польоті. Нижче те, що не завершено, і хто має це завершити.

## 2. Незавершені розділи за пріоритетом (ред. 10, після вузла mesh)

Позначки: ВИПРАВЛЕНО = закрито в пакеті. ЗВУЖЕНО = частину закрито, решту робить українська сторона. ВІДКРИТО = у пакеті більше нічого зробити не можна.

| № | Розділ | Стан тепер | Що ще робить українська сторона | Де |
|---|---|---|---|---|
| 1 | Температура модуля 433 МГц (R-IDN-6, R-IDN-7) | ЗВУЖЕНО. Межі виробника (-40/+85 °C) тепер процитовані. На морозі враховано два термостатні плівкові нагрівачі по 0.5 Вт (26ELE-786, 12 г, лише холодний кут), запас +6.2 K, R-IDN-7 ВИКОНАНО. Запас у спеку ВІДКРИТО, лише оцінка зверху | Стендове теплове витримування трьох блоків на обох межах | `out/pages_fischer26ele_idn.md`, розділи 3 і 4 |
| 2 | Прошивка IFF | ЗВУЖЕНО. Дані виробника записано: база каналів 433 МГц 410.125 МГц з кроком 1 МГц (CH 0 до 83), струм прийому 13 до 14 мА. Прошивка досі ніколи не компілювалася, eFuse HMAC не порівнювався з програмним | Перша компіляція, одна жертовна плата для порівняння HMAC, перший зв'язок на каналі вище 0 і нижче 83, потім `verified=True` у `channel_plan.py` | `OWNER-TOOLKIT`, розділ D |
| 3 | ArduPlane | ЗВУЖЕНО. Складено стартовий файл параметрів (батарея, аварійні дії, парашут, катапульта). Коефіцієнтів немає, файлу рамки немає, нічого не скомпільовано, SITL не запускався | Спершу SITL, потім стенд, напрямна, політ | `OWNER-TOOLKIT`, розділ A, псевдокод, розділ 8 |
| 4 | Мода стрибання хвоста з комплектом на балках | ВІДКРИТО, лише оцінка: 97 г на рядку 5.52 кг, -0.88 відсотка, -0.047 Гц на 5.39 Гц, у межах напівсмуги фільтра 0.54 Гц | Наземні вібраційні випробування хвоста з комплектом | `idn` R-IDN-10 |
| 5 | Відстань антен до строп парашута (R-IDN-8) | ВИПРАВЛЕНО на папері. Додано геометричну перевірку: кінець кожної антени не ближче 0.10 м до стропи й петлі при рисканні +/-25° і куті стропи 5 до 45° (обидва ASSUMED); найгірше 0.43 м. ВИКОНАНО | Випробування скиданням з установленими антенами | `idn` |
| 6 | Відстань до антен C2 і GNSS платформи (R-IDN-9) | ВИПРАВЛЕНО на папері. Антену 433 МГц перенесено з кінчика носа на верх фюзеляжа перед коренем крила (x 1.15 м); найближча відстань 0.73 м проти правила 0.69 м (одна довжина хвилі, ASSUMED). Запас малий, 0.04 м. ВИКОНАНО лише геометрією | Стендова перевірка зв'язку діапазону з C2 і GNSS | `idn` |
| 7 | Первинне завантаження ключів у масштабі парку | ЗВУЖЕНО. План складено: близько 13 хв стендової роботи на комплект, близько 35 комплектів на стенд за зміну, запас 10 відсотків, перевірка на жертовній платі перед кожною партією. Час ASSUMED | Хронометраж перших десяти блоків і заміна припущених часів | `OWNER-TOOLKIT`, розділ B |
| 8 | Спільно формована накладка основи пілона (R-STAB-LE-7) | ЗВУЖЕНО. Складено шаблон листа про згоду. Письмову відповідь цеху пакет дати не може | Надіслати лист, підшити підписану відповідь до викладки першого крила | `OWNER-TOOLKIT`, розділ C |
| 9 | Рядок приймання PAY-20 | ВИПРАВЛЕНО на папері, з умовою. У нерухомому повітрі 106.5 °C, не проходить. З наземним вентилятором 1.0 м/с на вході каналу: 80 °C проти 85 °C (запас 5 K припущений). Рядок ATP тепер вказує вентилятор | Провести витримку з вентилятором і записати його швидкість; підтвердити запас на стенді | `install`, `mfg` PAY-20 |
| 10 | Вентиляційний отвір носа (аудит X-25) | ЗВУЖЕНО. Рішення прийнято: засувний запобіжний клапан, герметичний у польоті, у місці з малим розрідженням. ops вимагає 8.77 см2; lam пропонує 12 см2 (R-LAM-LE-9), тож X-25 проходить на папері. Прорізи в закривній панелі відхилено (панель укладена без вирізу і лишається герметичною та заподлицо). X-25b НЕ ПРОХОДИТЬ: на череві немає вікна відкриття, тож місце відкрите; воно має мати не більше 0.40 x q. Маса клапана близько 8 г, ESTIMATED, не враховано | Керівник з міцності обирає місце за виміряним Cp, далі продувка, креслення і облік маси | `NOSE-VENT-DECISION`, `OWNER-TOOLKIT`, розділ E, `26ELE-CROSS-AUDIT.md` |
| 11 | Числа енергії на повернення і дальності планерування в псевдокоді | ВИПРАВЛЕНО. Числа були актуальні, але два визначення виглядали як конфлікт. 9.4 км це планерування з 1 000 м до порогу порятунку 413 м (fcs); 16.18 км це планерування до землі (ops). Обидва тепер підписані. Холодне споживання оновлено до 183.3 Вт | Нічого | псевдокод, розділ 1 |
| 12 | Детальні таблиці в аудиті і документах стану | ВИПРАВЛЕНО. Значення перечитано з актуальних виводів аудиту і сторінок (mass, ops, mfg, idn, таблиця центрування). Лічильники зараз (актуальний аудит): 42 перевірки, PASS 16, FAIL 26, 7 затінень літералів, 33 живі загалом | Нічого | `26ELE-CROSS-AUDIT.md`, документи стану |
| 13 | Замикання за рядами акумуляторів після вузла mesh | ЗВУЖЕНО. Власник підтвердив запасне правило 2026-10-07: вузол (0.452 кг, середнє 17.4 Вт) переводить підрахунок за часом на станції на 4 ряди, на 0.845 кг понад стелю пускової установки, тож пакет бере найбільше рядів, які установка допускає. 3 ряди, 12S21P, MTOW 62.688 кг, час на станції 3.376 год, на 157 с (близько 1.3 відсотка) менше за поріг 3.42 год. R-mass-LE-5 і R-mass-LE-9 лишаються НЕ ВИКОНАНО як прийняте відхилення; R-mass-LE-4 це +1.116 кг відносно 26E | Вирішувати нічого. Якщо поріг треба втримати, підняти стелю на 0.85 кг або зняти масу деінде | `out/pages_fischer26ele_mass.md` |
| 14 | Варіант вузла mesh, маса і ціна | ЗВУЖЕНО. Варіант ВИПРАВЛЕНО (R-MSH-11 ВИКОНАНО): паспорт Silvus 2026 року дає стандартний SC4400E 258 г і -40 до +85 °C (двохдіапазонний 288 г, OEM варіанти 861 г і 1009 г); 1134 г з паспорта 2021 року не є чинним стандартним варіантом. Власник обрав стандартний однодіапазонний. Паспорт прочитано через засіб стислого переказу. Ціна ВІДКРИТО: 3 000 до 9 000 USD це ASSUMED, публічної ціни не знайдено, лише запит, ITAR | Вказати SKU в замовленні і підтвердити масу в Silvus; отримати пропозицію і статус експорту | `SILVUS-QUOTE-REQUEST` (чернетка запиту і перелік), `fischer26ele_msh.py`, `out/pages_fischer26ele_msh.md` |
| 15 | Нагрівання вузла mesh | ЗВУЖЕНО. Холод (R-MSH-10 BOOKED): власник обрав наземний прогрів, без нагрівача, без маси; вузол вимкнений, доки повітря лотка не досягне -35 °C або вище за наземним датчиком (запас 5 K ASSUMED), рядок в ATP і чекліст ops. Спека на землі (R-MSH-9 ВІДКРИТО): вузол живиться на землі лише із забороненою передачею і наземним вентилятором (82 °C, +3 K; 98 °C при середньому споживанні не допускається). Політ у спеку (R-MSH-8 ВІДКРИТО): 78 °C, +7 K з тепловим зв'язком із кронштейном, 124 °C у нерухомому повітрі | Стенд: гаряча витримка з вентилятором, вимір у польотному випадку з реальним кронштейном, холодна витримка для перевірки прогріву; нагрівач як резерв | `msh` |
| 16 | Код маршрутизатора mesh і стенд | ЗВУЖЕНО. Написано й перевірено юніт-тестами еталонний код: `toolkit/mesh_router_ref.py` з `toolkit/test_mesh_router_ref.py` (11 тестів проходять: 10 тестів маршрутизатора й один тест імітації). Він перевіряє підпис, вікна проти повтору, білий список за класом, обмеження частоти, повторну публікацію позицій сусідів як ADSB_VEHICLE, не пересилає команд сусідів і стежить за таймерами 5 с і 45 с. Не скомпільовано для літака, не на ядрі SDR, не запущено в SITL, ключі не завантажено. Стандартний mavlink-router усього цього досі не має. Тайм-аути і обмеження ASSUMED. `toolkit/mesh_sim.py` це імітація лише логіки маршрутизатора в петлі на чистому Python (без радіо, без моделі часу mesh, без цифр дальності чи швидкості, D7). Повторне зведення mesh 5 до 30 с з енциклопедії (CITED, D7) є основою тайм-ауту 45 с для обох ліній: верхня межа діапазону плюс 50 відсотків (ASSUMED, рішення власника 2026-10-07); аварійна дія спрацьовує на 15 с пізніше, ніж при 30 с: 806 м польоту замість 537 м на станційному крейсері 17.90 м/с | Перенести логіку на ядро SDR, запустити в SITL з двома апаратами, потім стенд і напрямна; виміряти повторне зведення і задати тайм-аути | `toolkit/`, `OWNER-TOOLKIT`, розділ F, псевдокод |
| 17 | Розділи енциклопедії | ВИПРАВЛЕНО. Обидва розділи (керування Sten 26, LTE mesh C2) прочитано 2026-10-07. Вони узгоджуються з проєктом: Silvus 300 МГц основний із резервом 868/915 МГц, 26E-LE без залежності від Starlink. Вони не дають маршрутизації MAVLink, ідентифікаторів систем чи підпису, тож план ідентифікаторів лишається пропозицією. Енциклопедія подає 2 Мбіт/с в одному розділі і 40 Мбіт/с в іншому; обидва лише цитовані твердження (D7) | Звірити план ідентифікаторів із власним планом 26E | `MESH-LINK-REENGINEERING` |

Чого цей раунд зробити не міг, прямо: скомпілювати прошивку, запустити SITL, провести наземні вібраційні випробування, отримати підпис цеху, провести термічну витримку чи випробування скиданням. Це апаратура і люди.

## 3. Рішення власника, що блокують код польоту

| Рішення | Рекомендація |
|---|---|
| Маяк увімкнений в EMCON-0 (EMCON-0 визначено як нуль випромінювання) | Вирішити явно. Пакет враховує маяк увімкненим у кожному режимі |
| Закрито за замовчуванням при втраті супутнього комп'ютера (2.5) | Прийняти |
| Застарілі поручительства далі блокують, ніколи не переходять у дозвіл (2.6) | Прийняти, плюс заданий власником максимальний час блокування, після якого літак іде в RETURN |
| `FRIENDLY_GUARD_DEG` (2.7) | Зберегти D7. Зазначити, що значення задається оперативно, а не цим пакетом |
| Спільні радіомодулі для маяка і прийому чи окремий приймальний комплект (+119 г) | Спільні (прийнято) |
| Усунення проблеми модуля 433 МГц на морозі | Нагрівачі прийняті й враховані (два плівкові по 0.5 Вт). Підтвердити або обрати модуль з ширшим діапазоном |
| Запасне правило замикання за рядами (3 ряди, на 157 с менше за поріг часу на станції) | РІШЕННЯ 2026-10-07: підтверджено. Підняття стелі блокує запас 0.012 g на пусковій установці, а вузол не можна урізати достатньо навіть до його мінімуму 8 Вт |
| Варіант вузла mesh | РІШЕННЯ 2026-10-07: стандартний однодіапазонний, 258 г, +85 °C (паспорт 2026). Замовлення вказує SKU. Ціна ще потребує пропозиції |
| Mesh в EMCON-0 (лише прийом на 8 Вт, передача заборонена) | Прийняти |
| Холодний запуск вузла (на 6.5 K нижче межі) | РІШЕННЯ 2026-10-07: наземний прогрів, без нагрівача. Повітря лотка -35 °C або вище перед вмиканням. Нагрівач це резерв, якщо стендова холодна витримка не пройде |
| LTE як додатковий канал | РІШЕННЯ 2026-10-07: не додається. Канал 915 МГц лишається резервним |
| Залишити власний канал 915 МГц літака як незалежний резервний | Залишити (розділ Sten 26 має таку саму схему) |
| Starlink на 26E-LE (не враховано) | Не ставити: розділ Sten 26 стверджує, що 26E-LE не залежить від Starlink. За найближчим ретранслятором лишається лише канал 915 МГц |

## 4. Поза цим пакетом

Живлення ретрансляції і імпульсної передачі Fischer 26E (3.1 до 3.6), пункти Fischer 26-M (4.1 до 4.6), анкерування щогли K4 у насиченому ґрунті і передача з головного картриджа (5.1 до 5.5), Lisa 26 (6.1 до 6.3), магістральний зв'язок, Delta як експлуатована служба, шар кореляції. По пунктах: `26ELE-HANDOVER-2026-10-06-RESPONSE.md`. Заморожений модуль 26E ніколи не редагується для цього.

## 5. Обсяг

D7 діє. У пакеті немає жодних даних про наведення, промінь, дальність, підсилення антени чи бюджет лінії. РЧ навантаження це фізична підсистема-чорна скринька.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
