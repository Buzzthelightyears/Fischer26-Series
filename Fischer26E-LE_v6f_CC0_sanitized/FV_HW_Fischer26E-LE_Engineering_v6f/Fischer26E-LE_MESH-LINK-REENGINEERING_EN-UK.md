# Fischer26E-LE, Fischer 26E-LE: mesh link reengineering (Silvus MANET, MAVLink 2)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, Fischer 26E-LE: переробка каналу mesh (Silvus MANET, MAVLink 2)

Revision 10, 2026-10-07. Aircraft model / Модель літака: Fischer 26E-LE only. / Лише Fischer 26E-LE.

English first, then Ukrainian. / Спочатку англійською, потім українською.

---

# ENGLISH

## 1. Conclusion

The package had no mesh node. That was a miss. Rev 10 adds a Silvus StreamCaster 4400 class node (layer-3 module `msh`, page F.LE-MSH, requirements R-MSH-1..12, audit checks X-38 and X-39) so the 26E-LE talks to the Fischer 26E over the same carrier, with MAVLink 2 signing, and keeps its own 915 MHz link as an independent fallback.

The cost is 452 g, 17.4 W mean, about 245 s of station time and about EUR 5.5k on the mid first-unit price. The price is mostly an ASSUMED node price (USD 3,000 to 9,000, quote only, ITAR).

The cost breaks the string closure. The aircraft now ends 157 s under the 3.42 h station-time floor with 3 strings. The owner confirmed the new fallback rule and accepted the 157 s on 2026-10-07 (section 4).

Owner rulings, 2026-10-07: standard single-band node at 258 g; ground pre-warm for the cold start; no LTE modem; closure fallback confirmed. Router reference code now exists (section 7).

## 2. Source

The owner's Fischer 26 technical documentation (Fischer Ventures EOOD): the Fischer 26 whitepaper and the relay, MAVLink-cybersecurity and mesh-topology chapters. Claims taken from them, all quoted and not verified here:

- Fischer 26 family aircraft use a Silvus StreamCaster SC4400 at 300 MHz in the mil-band, AES-256 on the backbone.
- The 26 acts as an airborne relay at 300 m AGL; Starlink Mini is on the baseline; Tier A uses Chinese substitutes.
- MAVLink 2 signing is mandatory: 13-byte signature, 32-byte key, key held in volatile RAM.
- A 2 Mbps MANET is quoted.

Both remaining chapters were read on 2026-10-07 (Sten 26 control, LTE mesh C2). They agree with the design: Silvus 300 MHz primary, 868/915 MHz fallback, the 26E-LE Starlink-independent. The LTE chapter orders the links MANET, LTE, host-nation LTE, then terrain-following GNSS; AES-256 covers the MANET only and LTE transport is unencrypted unless tunneled. It quotes 40 Mbps, under 45 ms and a 5 to 30 s mesh reconvergence (against 2 Mbps in the first chapter), all quoted claims (D7). Neither chapter has MAVLink routing, system ids or signing detail, so the id plan stays a proposal.

## 3. What was added

| Item | Value |
|---|---|
| Node | Silvus SC4400E standard single band, 258 g, -40 to +85 C (2026 sheet, read through a summariser). Owner ruled this variant. The 2021 sheet's 1134 g and +65 C is not a current standard variant; dual band is 288 g, OEM fin variants 861 g and 1009 g (R-MSH-11 MET). The purchase order names the SKU |
| Set mass | 452.2 g: node 258, mount 40, two whips with brackets 20 each, two coax runs 42.5 each, 12 V feed 14.4, Ethernet 14.8. Main bay, avionics tray, x 1.12 m |
| Antennas | Two quarter-wave whips, 0.250 m at 300 MHz, on the boom tops at x 2.21 m, y +/-0.82 m. Placed by rule: 0.5 wavelength from the dome, pylons and platform antennas, 1.0 m from the idn sites. Worst line clearance 0.90 m. No gain or pattern is computed (D7) |
| Power at the 12 V rail | Floor 8 W, ceiling 26.7 W at a 2 W transmit setting, booked mean 17.4 W (mean position ASSUMED). EMCON-0 inhibits transmit and leaves 8 W receive |
| BOM | 26ELE-787 node and mount, 788 whips and potting, 789 harness. BOM 92 lines, 116 drawings, 62.688 kg |
| MAVLink load | Signed stream 16.4 kbit/s (own 12.4 plus peers 4.0). Signing adds 3.8 kbit/s, 2.2 percent of a 921600 baud link |
| Link ids | 0 mesh (primary), 1 own 915 MHz link (independent fallback), 2 USB maintenance |
| System ids (proposal) | Relay 1-19, 26E 20-39, 26E-LE 40-59, ground 250-255. Components: autopilot 1, SDR core router 191, UDP bridge 240, mesh node as radio 68 |
| Loss logic | MESH_LOSS_TIMEOUT 5 s: fall back to link 1. BOTH_LOSS_TIMEOUT 45 s: failsafe (was 30 s). Both ASSUMED. FS_LONG_TIMEOUT is 45 in the owner toolkit. The quoted 5 to 30 s mesh reconvergence (a CITED claim, D7, nothing derived) puts the 5 s timeout at the bottom of that span (a harmless switch to link 1 and back); the 45 s timeout is the top of the span plus 50 percent (ASSUMED, owner ruling 2026-10-07), so a reconvergence with the 915 MHz link also out does not trip the long failsafe. Cost: at the 17.90 m/s station cruise (ops page) the failsafe acts 15 s later, 806 m of flight instead of 537 m after the last heartbeat. The owner replaces both after a bench measurement |

## 4. The closure change

| | Rev 9 | Rev 10 |
|---|---|---|
| Strings | 3 | 3 (by the new fallback) |
| MTOW | 62.204 kg | 62.688 kg |
| Launcher margin | +0.607 kg | +0.123 kg |
| Station time, trimmed | 3.483 h (+226 s) | 3.376 h (-157 s) |
| R-mass-LE-5, R-mass-LE-9 | MET | NOT MET |
| Over the 26E (R-mass-LE-4) | +0.631 kg | +1.116 kg |

With the node the station-time rule wants 4 strings (63.657 kg, 3.456 h), which is 0.845 kg over the launcher ceiling. The old fallback jumped to a 1-string mass match, 60.751 kg, 3.210 h, 754 s short. That is a cliff, not a design.

The new fallback (`CEIL_RULE_APPLIES`): take the most strings the launcher accepts. That is 3 strings again.

Confirmed by the owner. Why accept 157 s: raising the ceiling is blocked by the launcher g margin, now 0.012 g. Cutting the node does not close it either. Even at the 8 W floor the node costs 113 s of station time, and about 11 W would have to come out. Options, in order: (1) accept 157 s, about 1.3 percent under the floor; (2) raise the launcher ceiling by 0.85 kg or take mass out elsewhere to hold 4 strings; (3) relax the floor.

## 5. How the 26E-LE talks to the 26E

Same carrier, one key set. The node joins the mesh the 26E uses. The router on the SDR core carries MAVLink 2 signed frames. Peer positions come in as ADSB_VEHICLE messages re-published to the flight controller. No peer commands are forwarded to the flight controller. The 26E frozen modules are not edited.

## 6. Heat

| Case | Result |
|---|---|
| Flight, bracket-coupled coefficient | 78 C, +7 K to 85 C (R-MSH-8 OPEN, bench) |
| Flight, still air | 124 C |
| Hot ground soak, transmit inhibited | 82 C, +3 K |
| Hot ground soak, mean draw | 98 C, not permitted on the ground. Rule: node powered on the ground only with transmit inhibited and the ground fan on (R-MSH-9 OPEN, bench) |
| Cold switch-on | 6.5 K below the -40 C limit. Ruled: ground pre-warm, node off until tray air is at or above -35 C on a ground probe (5 K margin ASSUMED); no heater, no mass; bench cold soak proves it (R-MSH-10 BOOKED) |

## 7. Open items

R-MSH-8 and R-MSH-9 are OPEN (bench). R-MSH-10 is BOOKED (procedure), R-MSH-11 MET. Requirements now stand at 2 BOOKED, 8 MET, 2 OPEN.

Router: reference code written, `toolkit/mesh_router_ref.py` with 11 passing tests in `toolkit/test_mesh_router_ref.py` (10 router tests: signature check, replay windows, whitelist, rate limit, ADSB_VEHICLE re-publish, no peer commands forwarded, 5 s and 45 s supervision; plus one simulation test). It is not on the SDR core, not run in SITL, not benched, no key provisioning; stock mavlink-router still lacks all of it. Rates and timeouts are ASSUMED. `toolkit/mesh_sim.py` is a pure Python loopback simulation of the router (ground heartbeat 1 Hz per up link, peers at 5 Hz, supervise sampled every 0.5 s). With the 5 s and 45 s timers: mesh out 25 s with 915 up gives MESH_LOST at 14.5 s, back to OK, never BOTH_LOST; mesh and 915 both out 30 s gives MESH_LOST at 14.5 s, no BOTH_LOST, recovery; both out 60 s gives BOTH_LOST at 54.5 s (last heartbeat 9 s plus 45 s), recovery; a replayed old heartbeat during a 20 s outage is dropped (32 replay drops) and does not reset the timers. Peer positions are re-published as ADSB_VEHICLE, rate limited at 2 per s per peer. It simulates router logic only: no radio, no mesh timing model, no range or rate figures (D7).

Node price stays ASSUMED (USD 3,000 to 9,000; no public price found; quote only). See `UNFINISHED-SECTIONS` items 13 to 17 and `OWNER-TOOLKIT` section F.

## 8. Not covered

- D7: no range, link budget, antenna gain or pattern. The encyclopedia's range and rate figures are quoted claims.
- The LTE option (ruled out; no mass or power in the chapter).
- ITAR and export status of the node.
- Starlink: the 26E-LE carries none. Beyond the nearest relay only the 915 MHz link remains.

---

# УКРАЇНСЬКОЮ

## 1. Висновок

У пакеті не було вузла mesh. Це був пропуск. Ред. 10 додає вузол класу Silvus StreamCaster 4400 (модуль рівня 3 `msh`, сторінка F.LE-MSH, вимоги R-MSH-1..12, перевірки аудиту X-38 і X-39), тож 26E-LE говорить із Fischer 26E тією самою несучою, з підписом MAVLink 2, і зберігає власний канал 915 МГц як незалежний резервний.

Ціна: 452 г, середнє 17.4 Вт, близько 245 с часу на станції і близько 5.5 тис. EUR за середньою ціною першого екземпляра. Ціна здебільшого визначається ASSUMED ціною вузла (3 000 до 9 000 USD, лише запит, ITAR).

Ця ціна ламає замикання за рядами акумуляторів. Літак тепер на 157 с нижче порогу 3.42 год часу на станції з 3 рядами. Власник підтвердив нове запасне правило і прийняв 157 с 2026-10-07 (розділ 4).

Рішення власника, 2026-10-07: стандартний однодіапазонний вузол 258 г; наземний прогрів для холодного запуску; без LTE-модема; запасне правило замикання підтверджено. Еталонний код маршрутизатора тепер існує (розділ 7).

## 2. Джерело

Технічна документація Fischer 26 власника (Fischer Ventures EOOD): whitepaper Fischer 26 та розділи про ретранслятор, кібербезпеку MAVLink і топологію mesh. Твердження звідти, усі цитовані і тут не перевірені:

- Літаки родини Fischer 26 використовують Silvus StreamCaster SC4400 на 300 МГц у військовому діапазоні, AES-256 на магістралі.
- 26 діє як повітряний ретранслятор на висоті 300 м AGL; Starlink Mini є в базовій комплектації; Tier A використовує китайські замінники.
- Підпис MAVLink 2 обов'язковий: підпис 13 байт, ключ 32 байти, ключ у енергозалежній RAM.
- Згадується MANET на 2 Мбіт/с.

Обидва решта розділів прочитано 2026-10-07 (керування Sten 26, LTE mesh C2). Вони узгоджуються з проєктом: Silvus 300 МГц основний, резерв 868/915 МГц, 26E-LE без залежності від Starlink. Розділ LTE впорядковує канали так: MANET, LTE, LTE країни перебування, потім GNSS з огинанням рельєфу; AES-256 стосується лише MANET, а транспорт LTE не шифрований без тунелю. Він дає 40 Мбіт/с, менше 45 мс і повторне зведення mesh 5 до 30 с (проти 2 Мбіт/с у першому розділі), усе це цитовані твердження (D7). Жоден розділ не дає маршрутизації MAVLink, ідентифікаторів систем чи підпису, тож план ідентифікаторів лишається пропозицією.

## 3. Що додано

| Пункт | Значення |
|---|---|
| Вузол | Silvus SC4400E стандартний однодіапазонний, 258 г, -40 до +85 °C (паспорт 2026, прочитано через засіб стислого переказу). Власник обрав цей варіант. 1134 г і +65 °C з паспорта 2021 року не є чинним стандартним варіантом; двохдіапазонний 288 г, OEM варіанти 861 г і 1009 г (R-MSH-11 ВИКОНАНО). Замовлення вказує SKU |
| Маса комплекту | 452.2 г: вузол 258, кріплення 40, дві антени з кронштейнами по 20, два коаксіальні траси по 42.5, живлення 12 В 14.4, Ethernet 14.8. Головний відсік, лоток авіоніки, x 1.12 м |
| Антени | Дві чвертьхвильові антени, 0.250 м на 300 МГц, на верху балок, x 2.21 м, y +/-0.82 м. Розміщені за правилом: 0.5 довжини хвилі від купола, пілонів і антен платформи, 1.0 м від точок idn. Найгірша відстань до лінії 0.90 м. Підсилення чи діаграма не обчислюються (D7) |
| Живлення на шині 12 В | Мінімум 8 Вт, максимум 26.7 Вт при потужності передачі 2 Вт, облікове середнє 17.4 Вт (середня позиція ASSUMED). EMCON-0 забороняє передачу і лишає прийом 8 Вт |
| Специфікація | 26ELE-787 вузол і кріплення, 788 антени і заливка, 789 джгут. Специфікація 92 рядки, 116 креслень, 62.688 кг |
| Навантаження MAVLink | Підписаний потік 16.4 кбіт/с (власний 12.4 плюс сусіди 4.0). Підпис додає 3.8 кбіт/с, 2.2 відсотка лінії 921600 бод |
| Ідентифікатори каналів | 0 mesh (основний), 1 власний канал 915 МГц (незалежний резервний), 2 USB обслуговування |
| Ідентифікатори систем (пропозиція) | Ретранслятор 1-19, 26E 20-39, 26E-LE 40-59, наземні 250-255. Компоненти: автопілот 1, маршрутизатор на ядрі SDR 191, міст UDP 240, вузол mesh як радіо 68 |
| Логіка втрати | MESH_LOSS_TIMEOUT 5 с: перехід на канал 1. BOTH_LOSS_TIMEOUT 45 с: аварійна дія (було 30 с). Обидва ASSUMED. FS_LONG_TIMEOUT у наборі власника 45. Цитоване повторне зведення mesh 5 до 30 с (цитоване твердження, CITED, D7, нічого не виведено) ставить тайм-аут 5 с на нижню межу (нешкідливий перехід на канал 1 і назад); тайм-аут 45 с дорівнює верхній межі діапазону плюс 50 відсотків (ASSUMED, рішення власника 2026-10-07), тож повторне зведення при одночасно втраченому каналі 915 МГц не спрацьовує довгу аварійну дію. Ціна: на станційному крейсері 17.90 м/с (сторінка ops) аварійна дія спрацьовує на 15 с пізніше: 806 м польоту замість 537 м після останнього серцебиття. Власник замінює обидва після вимірювання на стенді |

## 4. Зміна замикання

| | Ред. 9 | Ред. 10 |
|---|---|---|
| Ряди | 3 | 3 (за новим запасним правилом) |
| MTOW | 62.204 кг | 62.688 кг |
| Запас пускової установки | +0.607 кг | +0.123 кг |
| Час на станції з тримуванням | 3.483 год (+226 с) | 3.376 год (-157 с) |
| R-mass-LE-5, R-mass-LE-9 | ВИКОНАНО | НЕ ВИКОНАНО |
| Понад 26E (R-mass-LE-4) | +0.631 кг | +1.116 кг |

З вузлом правило часу на станції вимагає 4 ряди (63.657 кг, 3.456 год), що на 0.845 кг перевищує стелю пускової установки. Старий запасний варіант стрибав до збігу мас з 1 рядом: 60.751 кг, 3.210 год, нестача 754 с. Це обрив, а не проєкт.

Нове запасне правило (`CEIL_RULE_APPLIES`): брати найбільше рядів, які пускова установка допускає. Це знову 3 ряди.

Підтверджено власником. Чому прийняти 157 с: підняття стелі блокує запас по перевантаженню пускової установки, тепер 0.012 g. Урізання вузла теж не закриває розрив. Навіть на мінімумі 8 Вт вузол коштує 113 с часу на станції, а треба прибрати близько 11 Вт. Варіанти за порядком: (1) прийняти 157 с, близько 1.3 відсотка нижче порогу; (2) підняти стелю пускової установки на 0.85 кг або зняти масу деінде, щоб утримати 4 ряди; (3) послабити поріг.

## 5. Як 26E-LE говорить із 26E

Та сама несуча, один набір ключів. Вузол входить у mesh, яким користується 26E. Маршрутизатор на ядрі SDR несе підписані кадри MAVLink 2. Позиції сусідів надходять як повідомлення ADSB_VEHICLE, повторно опубліковані для польотного контролера. Команди сусідів на польотний контролер не передаються. Заморожені модулі 26E не редагуються.

## 6. Нагрівання

| Випадок | Результат |
|---|---|
| Політ, коефіцієнт із тепловим зв'язком із кронштейном | 78 °C, +7 K до 85 °C (R-MSH-8 ВІДКРИТО, стенд) |
| Політ, нерухоме повітря | 124 °C |
| Гаряча стоянка, передача заборонена | 82 °C, +3 K |
| Гаряча стоянка, середнє споживання | 98 °C, на землі не допускається. Правило: вузол живиться на землі лише із забороненою передачею і наземним вентилятором (R-MSH-9 ВІДКРИТО, стенд) |
| Холодне вмикання | на 6.5 K нижче межі -40 °C. Рішення: наземний прогрів, вузол вимкнений, доки повітря лотка не досягне -35 °C або вище за наземним датчиком (запас 5 K ASSUMED); без нагрівача, без маси; стендова холодна витримка це доводить (R-MSH-10 BOOKED) |

## 7. Відкриті питання

R-MSH-8 і R-MSH-9 ВІДКРИТО (стенд). R-MSH-10 BOOKED (процедура), R-MSH-11 ВИКОНАНО. Вимоги тепер: 2 BOOKED, 8 ВИКОНАНО, 2 ВІДКРИТО.

Маршрутизатор: еталонний код написано, `toolkit/mesh_router_ref.py` з 11 успішними тестами в `toolkit/test_mesh_router_ref.py` (10 тестів маршрутизатора: перевірка підпису, вікна проти повтору, білий список, обмеження частоти, повторна публікація ADSB_VEHICLE, команди сусідів не пересилаються, таймери 5 с і 45 с; плюс один тест імітації). Він не на ядрі SDR, не запущений у SITL, не на стенді, ключі не завантажено; стандартний mavlink-router усього цього досі не має. Частоти й тайм-аути ASSUMED. `toolkit/mesh_sim.py` це імітація маршрутизатора в петлі на чистому Python (серцебиття землі 1 Гц на кожну активну лінію, сусіди 5 Гц, стан контролю вибирається кожні 0.5 с). З таймерами 5 с і 45 с: mesh вимкнено на 25 с при живій лінії 915: MESH_LOST на 14.5 с, повернення в OK, жодного BOTH_LOST; mesh і 915 разом вимкнено на 30 с: MESH_LOST на 14.5 с, без BOTH_LOST, відновлення; обидві вимкнено на 60 с: BOTH_LOST на 54.5 с (останнє серцебиття на 9 с плюс 45 с), відновлення; відтворене старе серцебиття під час відключення на 20 с відкидається (32 відкидання повторів) і не скидає таймери. Позиції сусідів повторно публікуються як ADSB_VEHICLE з обмеженням 2 на с на сусіда. Імітується лише логіка маршрутизатора: без радіо, без моделі часу mesh, без цифр дальності чи швидкості (D7).

Ціна вузла лишається ASSUMED (3 000 до 9 000 USD; публічної ціни не знайдено; лише запит). Див. `UNFINISHED-SECTIONS`, пункти 13 до 17, і `OWNER-TOOLKIT`, розділ F.

## 8. Не охоплено

- D7: немає дальності, бюджету лінії, підсилення чи діаграми антени. Дальності й швидкості з енциклопедії це цитовані твердження.
- Варіант LTE (відхилено; у розділі немає маси чи потужності).
- ITAR і експортний статус вузла.
- Starlink: 26E-LE не несе його. За найближчим ретранслятором лишається лише канал 915 МГц.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
