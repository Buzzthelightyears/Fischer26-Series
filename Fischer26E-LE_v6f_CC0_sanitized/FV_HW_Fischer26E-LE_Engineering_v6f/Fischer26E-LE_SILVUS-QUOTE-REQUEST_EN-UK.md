# Fischer26E-LE, Fischer 26E-LE: Silvus quote and export request pack

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, Fischer 26E-LE: пакет запиту пропозиції та експортного статусу Silvus

Revision 10b, 2026-10-07. Aircraft model / Модель літака: Fischer 26E-LE only. / Лише Fischer 26E-LE.

English first, then Ukrainian. / Спочатку англійською, потім українською.

---

# ENGLISH

## 1. Purpose and recommendation

The node price (USD 3,000 to 9,000) is the one number in the mesh booking with nothing behind it, and the node is ITAR-controlled according to the encyclopedia. Send one request that settles the price, the SKU, the lead time and the export route together, because the export route decides whether the other three matter. Ask first about the route, then about the price.

This document drafts the request. It does not send anything. Who signs it, which legal entity buys, and whether the end user is a Ukrainian unit through a government channel are the owner's compliance decisions, and counsel should review the route before the first email goes out. This package gives no advice on how to obtain a controlled item outside a licensed route.

## 2. What the package needs from Silvus

| # | Question | Why the package needs it | Closes |
|---|---|---|---|
| 1 | Is the standard single-band SC4400E (258 g, 109 x 84 x 21 mm, -40 to +85 C, 9 to 20 VDC) the part sold under the 2026 datasheet, and what is its exact SKU and frequency-band code for the 300 MHz class band? | The package books 258 g from a datasheet read through a summariser | R-MSH-11 |
| 2 | Unit price at quantities 1, 10 and 100, and for the dual-band variant (288 g) | The price is ASSUMED at USD 3,000 to 9,000; it drives about EUR 5.5k of the first-unit cost | cost |
| 3 | Lead time, warranty, and whether a development or evaluation unit is offered | Schedule | none |
| 4 | Export classification (ITAR or EAR, category and ECCN or USML entry), the license route and the end-use and end-user paperwork Silvus requires for the intended end user and destination | Decides whether the part can be bought at all | none |
| 5 | Is -40 C the operating limit at the case or the ambient, and does the node self-heat to start below it? Is there a case-temperature reading in telemetry? | The cold start is 6.5 K below the limit at switch-on; the package rules a ground pre-warm | R-MSH-10 |
| 6 | Thermal design guidance: the case temperature limit, the thermal path (bracket coupling) to use, and any derating at the 2 W transmit setting | Flight case 78 C (+7 K) at an assumed bracket coupling; 124 C in still air | R-MSH-8, R-MSH-9 |
| 7 | Power at the 12 V rail at a 2 W transmit setting under a light MAVLink telemetry load, and the receive-only power with transmit inhibited | The booked mean 17.4 W rests on an assumed position between the 8 W floor and the 26.7 W ceiling | node cost |
| 8 | Can transmit be inhibited by a hardware line or a command, and how fast does it resume | EMCON-0 books the node receive-only at 8 W | EMCON-0 |
| 9 | Mesh reconvergence time after a node loses and regains the mesh, with the aircraft's expected node count; any published figure | The router uses a 5 s and a 45 s timer against a quoted 5 to 30 s | timeouts |
| 10 | Interfaces: Ethernet to the SDR core, serial, and how the node's key management (AES-256) is loaded and cleared | Signing and key handling | none |
| 11 | Mounting and cabling: whether two TNC ports with a 2x2 pair of quarter-wave whips is a supported use | The package assumes two of four ports | R-MSH-2 |

Do not ask Silvus for range, throughput or link-budget figures for this package. D7 keeps them out; any figure the owner needs for planning is the owner's.

## 3. Draft email (English)

Subject: Request for quotation and export route, StreamCaster 4400 Enhanced (SC4400E), standard single band, 300 MHz class

Hello,

We are integrating a StreamCaster 4400 Enhanced node into a fixed-wing unmanned aircraft and need a quotation and the export route before we order.

1. Part: SC4400E standard variant, single band in the 300 MHz class. Please confirm the SKU and band code against your 2026 datasheet (258 g, -40 to +85 C, 9 to 20 VDC).
2. Quantity: 1 for evaluation, then 10 and 100. Please also quote the dual-band variant.
3. Please state the export classification, the license route, the end-use and end-user documents you require, and your lead time.
4. Technical questions: the cold-start behavior below -40 C, the case-temperature limit and recommended thermal path, power at a 2 W transmit setting and with transmit inhibited, whether a case-temperature reading is available in telemetry, and any published mesh reconvergence time.

Please tell us if you would rather route this through an authorized reseller.

Regards,
[name, entity, address, contact: the owner fills in]

## 4. Owner checklist before sending

- Counsel has reviewed the route, the buying entity and the end user.
- The request names no end user until counsel has agreed the wording.
- The answers are filed against R-MSH-8 to 11 and the cost line, and the ASSUMED price in `fischer26ele_msh.py` (`NODE_USD`) is replaced by the quote on the next rebuild.

---

# УКРАЇНСЬКОЮ

## 1. Мета і рекомендація

Ціна вузла (3 000 до 9 000 USD) це єдине число в обліку mesh, за яким нічого немає, а вузол, за енциклопедією, підпадає під ITAR. Надішліть один запит, що разом закриває ціну, SKU, строк постачання і експортний маршрут, бо експортний маршрут вирішує, чи решта взагалі має значення. Питайте спершу про маршрут, потім про ціну.

Цей документ готує запит. Він нічого не надсилає. Хто підписує, яка юридична особа купує і чи кінцевий користувач це українська частина через державний канал, це рішення власника щодо відповідності, і юрист має перевірити маршрут до першого листа. Пакет не дає порад, як отримати контрольований виріб поза ліцензованим маршрутом.

## 2. Що пакету потрібно від Silvus

| № | Питання | Навіщо пакету | Закриває |
|---|---|---|---|
| 1 | Чи стандартний однодіапазонний SC4400E (258 г, 109 x 84 x 21 мм, -40 до +85 °C, 9 до 20 В постійного) це виріб за паспортом 2026 року, і який його точний SKU та код діапазону для діапазону класу 300 МГц? | Пакет враховує 258 г з паспорта, прочитаного через засіб стислого переказу | R-MSH-11 |
| 2 | Ціна за одиницю при кількостях 1, 10 і 100 та для двохдіапазонного варіанта (288 г) | Ціна ASSUMED 3 000 до 9 000 USD; вона дає близько 5.5 тис. EUR вартості першого екземпляра | вартість |
| 3 | Строк постачання, гарантія, чи пропонується розробницький або оцінювальний екземпляр | Графік | немає |
| 4 | Експортна класифікація (ITAR чи EAR, категорія та ECCN або позиція USML), ліцензійний маршрут і документи про кінцеве використання та кінцевого користувача, які Silvus вимагає для передбаченого користувача і призначення | Вирішує, чи виріб можна купити взагалі | немає |
| 5 | Чи -40 °C це межа роботи для корпусу чи для довкілля, і чи вузол розігрівається сам, щоб стартувати нижче неї? Чи є показання температури корпусу в телеметрії? | Холодний старт на 6.5 K нижче межі при вмиканні; пакет приймає наземний прогрів | R-MSH-10 |
| 6 | Настанови з теплового проєктування: межа температури корпусу, тепловий шлях (зв'язок із кронштейном), зниження параметрів при потужності передачі 2 Вт | Корпус у польоті 78 °C (+7 K) при припущеному зв'язку з кронштейном; 124 °C у нерухомому повітрі | R-MSH-8, R-MSH-9 |
| 7 | Споживання на шині 12 В при потужності передачі 2 Вт і легкому навантаженні телеметрією MAVLink та споживання лише на прийом із забороненою передачею | Облікове середнє 17.4 Вт спирається на припущену позицію між мінімумом 8 Вт і максимумом 26.7 Вт | вартість вузла |
| 8 | Чи можна заборонити передачу апаратною лінією або командою і як швидко вона відновлюється | EMCON-0 враховує вузол лише на прийом при 8 Вт | EMCON-0 |
| 9 | Час повторного зведення mesh після втрати й відновлення мережі вузлом, при очікуваній кількості вузлів; будь-яка опублікована цифра | Маршрутизатор має таймери 5 с і 45 с проти цитованих 5 до 30 с | тайм-аути |
| 10 | Інтерфейси: Ethernet до ядра SDR, послідовний порт, як завантажується і стирається ключ вузла (AES-256) | Підпис і поводження з ключами | немає |
| 11 | Монтаж і кабелі: чи підтримується використання двох портів TNC з парою чвертьхвильових антен 2x2 | Пакет припускає два з чотирьох портів | R-MSH-2 |

Не просіть у Silvus для цього пакета дальність, пропускну здатність чи бюджет лінії. D7 тримає їх поза пакетом; будь-яка цифра для планування це справа власника.

## 3. Чернетка листа

Тема і текст дзеркалять англійський лист вище. Надсилайте англійською: [підставляє власник]. Український варіант потрібен лише для внутрішнього користування.

## 4. Перелік власника перед надсиланням

- Юрист перевірив маршрут, купуючу особу і кінцевого користувача.
- У запиті не названо кінцевого користувача, доки юрист не погодив формулювання.
- Відповіді підшито до R-MSH-8 до 11 і рядка вартості, а ASSUMED ціну в `fischer26ele_msh.py` (`NODE_USD`) замінюють пропозицією при наступній збірці.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
