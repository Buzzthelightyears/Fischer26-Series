# Fischer26E-LE, Fischer 26E-LE: starter files for the Ukrainian side

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, Fischer 26E-LE: стартові файли для української сторони

Revision 10, 2026-10-07. Aircraft model / Модель літака: Fischer 26E-LE only. / Лише Fischer 26E-LE.

English first, then Ukrainian. / Спочатку англійською, потім українською.

Nothing in this file has been compiled, simulated or flown. Every value marked ASSUMED is a starting point to be replaced by a measurement. / Нічого з цього файлу не компілювалося, не моделювалося і не літало. Кожне значення з позначкою ASSUMED це відправна точка, яку замінює вимірювання.

---

# ENGLISH

## A. ArduPlane starting parameter file (unfinished section 3)

This is a skeleton. Names are ArduPlane 4.5 class; check each against the version you run. Gains are deliberately not given: they come from SITL, then the rail test, then the first flight. Values below come from the package or are plain safe defaults.

```
# Fischer 26E-LE, ArduPlane starter, UNTESTED
# --- battery (12S21P, 4,935 Wh, ~114 Ah at 43.2 V nominal; PKG sys/mass)
BATT_MONITOR      4          # analog V and I; sensor scale from your power module
BATT_CAPACITY     114000     # mAh, from 4,935 Wh / 43.2 V; confirm on a discharge test
BATT_LOW_VOLT     38.4       # 3.2 V per cell x 12, ASSUMED
BATT_CRT_VOLT     36.0       # 3.0 V per cell x 12, ASSUMED
BATT_LOW_MAH      22800      # 20 percent, ASSUMED; the package home reserve is 470 Wh (fcs page)
BATT_FS_LOW_ACT   2          # RTL
BATT_FS_CRT_ACT   2          # RTL; glide and chute logic stays in the pseudo code
# --- failsafes (pseudo code section on loss of C2)
FS_SHORT_ACTN     0            # continue in AUTO on short loss
FS_LONG_ACTN      1            # RTL on long loss
FS_LONG_TIMEOUT   45          # s, ASSUMED; equals BOTH_LOSS_TIMEOUT_S (msh page, section F); top of the cited 5 to 30 s mesh reconvergence plus 50 percent (owner ruling 2026-10-07)
THR_FAILSAFE      1
FS_GCS_ENABL      1
# --- parachute (recovery floor 413 m from the package, rec page)
CHUTE_ENABLED     1
CHUTE_ALT_MIN     413          # m, PKG; check against the live rec page
CHUTE_DELAY_MS    500          # ASSUMED
# --- notches: structural-mode targets are on the flutter and dyn pages, not motor harmonics
INS_HNTCH_ENABLE  0            # set after the ground vibration test, not before
# --- catapult
TKOFF_THR_MINACC  15           # m/s2, ASSUMED, set on the rail test
TKOFF_THR_DELAY   2            # ASSUMED
# --- not set here: ARSPD_*, TECS_*, PTCH2SRV_*, RLL2SRV_*, STAB_PITCH_DOWN, LIM_*, FENCE_*
#     (all need SITL and flight data; speeds and limits are on the ops and fcs pages)
```

What is missing and cannot be written here: the aircraft SITL frame file, the control-surface mapping, the servo limits, the airspeed sensor calibration, the EKF compass and GNSS-denied options, the Lua EMCON and gimbal-stow scripts. Order of work stays as in section 8 of the pseudo code: SITL, bench, rail, flight.

## B. Fleet provisioning plan for the IFF set (unfinished section 7)

Source: the SWEUKR IFF package, ENGINEERING.md section 5. Provisioning is serial, one aircraft at a time, with an irreversible eFuse burn. Times below are ASSUMED and are to be replaced by a timed trial on the first ten units.

| Step | Where | ASSUMED time | Note |
|---|---|---|---|
| 0 | Ground host, offline | once | `provision.py init-master`, `init-plan`. The master key never leaves an offline host. Back it up on two offline media in two places |
| 1 | Bench | 3 min | `provision.py node --id N`; records the fingerprint in `roster.csv` only |
| 2 | Bench | 5 min | Flash firmware, burn the key to eFuse (irreversible), verify the burn readback |
| 3 | Bench | 2 min | `provision.py load --id N --plan plan.key` within 120 s of boot |
| 4 | Bench | 3 min | Sign a frame, compare to `tools/ref_iff.py hb`, tag the unit with its ID |
| 5 | Aircraft | 10 min | Install in the airframe, check the three bands on the bench |

About 13 min of bench work per set, serial, so one bench does roughly 35 sets in an 8 hour shift if nothing fails. For a fleet of 40 that is a bit over one shift per bench. The burn is the point of no return: do not start a batch until the first unit passes step 4 on a sacrificial board (ENGINEERING.md section 10). Keep a spare of at least 10 percent of the set count, since a failed burn kills the board. Roster, channel plan and key fingerprints stay in one version-controlled file held on the ground host.

## C. Shop acceptance letter for the co-laid wing pad (unfinished section 8)

Template. Fill the brackets and send before the first wing is laid. The hold point for R-STAB-LE-7 in `BUILD-GUIDE.md` stays closed until the signed answer is on file.

> To: [shop name, quality manager]
> Re: Fischer 26E-LE wing, pylon base pad co-laid with the wing skin, requirement R-STAB-LE-7
> 1. The pad is laid in the same cure as the wing skin, over the pylon base station, as drawn in `BUILD-GUIDE.md` Step 4 and the loft page (`out/pages_fischer26ele_loft.md`).
> 2. Please confirm in writing: (a) your layup tooling and cure cycle allow the extra plies at that station; (b) the pad is inspected by [method] before the pylon fitting is bonded; (c) the reject rule if a void is found under the pad.
> 3. If you refuse co-laying, state the alternative you accept (secondary bond with a stated surface preparation). The package then re-checks the bond with its own pages before the wing is laid.
> Signed: [name, date]    Answer: ACCEPT / ACCEPT WITH CHANGE / REFUSE

## D. First-unit bench facts for the IFF set (unfinished section 2)

Checked against the Ebyte E22-T series user manual (hosted by rotorama.com, read through a summariser, so confirm against the PDF; it is a series manual, not a T30S-only sheet): supply 2.6 to 5.5 V (30 dBm parts need 5 V or more), temperature -40 to +85 C, receive about 13 mA, transmit 460 to 620 mA at 30 dBm, 400 MHz band 410.125 MHz + CH x 1 MHz with CH 0 to 83, 900 MHz band 850.125 MHz + CH x 1 MHz with CH 0 to 80. Sibling modules (M30S, T30E) quote 14 to 17 mA receive and 650 mA transmit, so the package's 15 mA receive bound holds and a 650 mA keyed peak is a 5 percent risk on the burst figure. Also checked against the vendor product pages this session: E22-400T30S temperature range −40 to +85 C, 433 MHz class channel base 410.125 MHz at 1 MHz spacing (CH 0 to 83, upper end 493.125 MHz), receive current about 13 to 14 mA (the package keeps 15 mA as a bound). Recommended change in the IFF package: set `verified=True` for the 400 family in `tools/channel_plan.py` only after the first unit confirms a link on a channel above 0 and below 83. Still not done and cannot be done here: ESP-IDF compile, eFuse HMAC against software HMAC on one sacrificial board, any RF measurement.

## E. Nose vent (unfinished section 10): decision made, site open

The decision is a latched relief flap of about 12 cm2, sealed in flight (requirement R-LAM-LE-9), at a site where the outward suction at V_D is at most 0.40 x q. The earlier recommendation of two outboard and aft slots of 4.5 cm2 each is superseded: slots in the closure panel were rejected because the panel is laid without a cut, must stay flush, and would stay open in flight. The ops need is 8.77 cm2, so cross audit X-25 now passes on paper. X-25b is a live FAIL: the panel limit of 212 Pa equals the belly suction at V_D (0.60 x q, q 353 Pa), so a flap on the belly has no opening window; with +/-20 percent opening scatter (ASSUMED) the nominal opening pressure is at most 177 Pa. What the structural lead still does: choose the site from a measured Cp, set the opening pressure, run a blow-down test, draw the flap and book its mass (about 8 g, ESTIMATED, not booked now). The closure panel is unchanged. Full reasoning in `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md`.

## F. Mesh link and MAVLink 2 (added 2026-10-07)

The Fischer 26 family talks through a Silvus StreamCaster MANET (the owner's Fischer 26 technical documentation, Fischer Ventures EOOD: the Fischer 26 whitepaper and the relay, MAVLink-cybersecurity and mesh-topology chapters). The package now carries a Silvus node on the 26E-LE (module `msh`, page F.LE-MSH): 452 g, 17.4 W mean at the 12 V rail, two quarter-wave whips on the boom tops. The aircraft's own 915 MHz direct link stays as the independent fallback. Two chapters of the encyclopedia (Sten 26 control, LTE mesh C2) could not be read when this was written; read them before you freeze the architecture.

Data path, one endpoint for both links: flight controller serial to the SDR core, a MAVLink router on the core, Ethernet to the Silvus node (link id 0), the existing 915 MHz chain (link id 1). One signing key set, distinct replay windows per link id.

```
# --- mesh and MAVLink 2, UNTESTED. ArduPlane 4.5 class names; check each against your version
SERIAL2_PROTOCOL  2            # MAVLink 2 to the SDR core (the router)
SERIAL2_BAUD      921          # 921600; the signed stream is about 2 percent of it (R-MSH-12)
SYSID_THISMAV     40           # one per tail; 40-59 for the 26E-LE is a PROPOSAL, the fleet registry rules
SYSID_MYGCS       255          # newer firmware names this MAV_GCS_SYSID: the station FS_GCS_ENABL listens to
FS_GCS_ENABL      1            # heartbeat loss from that station starts the long failsafe
FS_SHORT_TIMEOUT  5            # s, ASSUMED; equals MESH_LOSS_TIMEOUT_S, short action continues the mission
FS_LONG_TIMEOUT   45           # s, ASSUMED; equals BOTH_LOSS_TIMEOUT_S, as in section A
# stream rates: set the SR2_* parameters to the rates in the msh page's message table
#   (confirm which stream each message belongs to in your firmware version)
```

Router. The stock mavlink-router joins the three endpoints and nothing more. It does not implement the whitelist, the rate limit, the ADSB_VEHICLE re-publish of peer positions or the per-link replay windows; those rules (msh page, router rules) are a small script or a patch on the core. A reference implementation is in `toolkit/mesh_router_ref.py` with 11 tests in `toolkit/test_mesh_router_ref.py` (10 router tests: signature check, replay windows, whitelist, rate limit, ADSB_VEHICLE re-publish, link supervision; plus one simulation test). `toolkit/mesh_sim.py` is a pure Python loopback simulation of the router (ground heartbeat 1 Hz per up link, peers at 5 Hz, supervise sampled every 0.5 s): with the 5 s and 45 s timers a 30 s outage of both links gives MESH_LOST and no BOTH_LOST, and 60 s gives BOTH_LOST at 54.5 s. It simulates router logic only: no radio, no mesh timing model, no range or rate figures (D7). It is reference code only: port it to the core, run it in SITL, and replace its ASSUMED rates and timeouts after a bench measurement. The encyclopedia quotes a 5 to 30 s mesh reconvergence (a CITED claim, D7, nothing derived). The 45 s both-links timeout is the top of that span plus 50 percent (ASSUMED, owner ruling 2026-10-07), so a reconvergence with the 915 MHz link also out does not trip the long failsafe. Cost: at the 17.90 m/s station cruise (ops page) the failsafe acts 15 s later, 806 m of flight instead of 537 m after the last heartbeat. MESH_LOSS_TIMEOUT stays 5 s (a reconvergence can move the downlink to link 1 and back; harmless). Replace both timeouts after a bench measurement. The flight controller's own signing check is the second wall, not the first.

```
[General]
MavlinkDialect = common
[UartEndpoint fc]
Device = /dev/ttyPS1           # ASSUMED path on the core
Baud = 921600
[UdpEndpoint mesh]
Mode = Normal
Address = 10.0.0.255           # ASSUMED: the ground station or broadcast address on the Silvus subnet
Port = 14550
```

Signing. Load the 32-byte key into the flight controller and the ground station with SETUP_SIGNING over USB, never over the air. The encyclopedia says the key lives in volatile RAM and is erased at power loss; check what your firmware version does (some store it in non-volatile memory) and decide which behavior the fleet wants. A key that survives power loss is easier to operate and worse to lose with a captured airframe.

Bench acceptance, in this order:
1. Two nodes on the bench, signed MAVLink end to end on link 0, an unsigned frame injected from the mesh side is dropped by the router and again by the flight controller.
2. Pull the mesh: the router declares MESH_LOST after the timeout and moves the downlink to link 1.
3. Pull both: the long failsafe acts after the second timeout.
4. A second airframe of the family (a Fischer 26E) on the same carrier: peer positions arrive as ADSB_VEHICLE, and no peer command reaches the flight controller.
5. Node case temperature in the real bay: hot flight (R-MSH-8), hot ground soak with transmit inhibited and the ground fan on (R-MSH-9), and a cold soak that proves the ground pre-warm: the node stays off until the tray air is at or above -35 C on a ground probe (R-MSH-10). If the cold soak fails, fit a thermostat film heater.
6. Name the SKU on the purchase order and ask Silvus to confirm the standard single-band unit: 258 g and +85 C on the 2026 datasheet. The 2021 datasheet's 1134 g and +65 C is not a current standard variant (R-MSH-11 is MET on the owner's ruling).

---

# УКРАЇНСЬКОЮ

## A. Стартовий файл параметрів ArduPlane (незавершений розділ 3)

Це каркас. Назви відповідають класу ArduPlane 4.5; перевірте кожну за вашою версією. Коефіцієнти навмисно не наведені: вони походять із SITL, потім зі стендових випробувань на напрямній, потім з першого польоту. Значення нижче взяті з пакета або є звичайними безпечними типовими.

```
# Fischer 26E-LE, стартовий ArduPlane, НЕ ПЕРЕВІРЕНО
# --- акумулятор (12S21P, 4 935 Вт·год, ~114 А·год при 43.2 В; PKG sys/mass)
BATT_MONITOR      4
BATT_CAPACITY     114000     # мА·год, з 4 935 Вт·год / 43.2 В; підтвердити розрядом
BATT_LOW_VOLT     38.4       # 3.2 В на комірку x 12, ASSUMED
BATT_CRT_VOLT     36.0       # 3.0 В на комірку x 12, ASSUMED
BATT_LOW_MAH      22800      # 20 відсотків, ASSUMED; резерв на повернення в пакеті 470 Вт·год (сторінка fcs)
BATT_FS_LOW_ACT   2
BATT_FS_CRT_ACT   2
# --- аварійні дії
FS_SHORT_ACTN     0
FS_LONG_ACTN      1
FS_LONG_TIMEOUT   45          # с, ASSUMED; дорівнює BOTH_LOSS_TIMEOUT_S (сторінка msh, розділ F); верх цитованої повторної збіжності mesh 5-30 с плюс 50 відсотків (рішення власника 2026-10-07)
THR_FAILSAFE      1
FS_GCS_ENABL      1
# --- парашут (поріг порятунку 413 м з пакета, сторінка rec)
CHUTE_ENABLED     1
CHUTE_ALT_MIN     413          # м, PKG; звірити з актуальною сторінкою rec
CHUTE_DELAY_MS    500          # ASSUMED
# --- фільтри: цілі структурних мод на сторінках flutter і dyn, не гармоніки двигуна
INS_HNTCH_ENABLE  0            # вмикати після наземних вібраційних випробувань
# --- катапульта
TKOFF_THR_MINACC  15           # м/с2, ASSUMED, уточнити на напрямній
TKOFF_THR_DELAY   2            # ASSUMED
# --- тут не задано: ARSPD_*, TECS_*, PTCH2SRV_*, RLL2SRV_*, STAB_PITCH_DOWN, LIM_*, FENCE_*
```

Чого не вистачає і що не можна написати тут: файл рамки літака для SITL, відповідність рулів, межі серво, калібрування датчика швидкості, опції EKF для компаса та режиму без GNSS, скрипти Lua для EMCON і складання гімбала. Порядок робіт той самий, що в розділі 8 псевдокоду: SITL, стенд, напрямна, політ.

## B. План первинного завантаження ключів IFF для парку (незавершений розділ 7)

Джерело: пакет SWEUKR IFF, ENGINEERING.md, розділ 5. Завантаження послідовне, по одному літаку, з незворотним випалюванням eFuse. Час нижче ASSUMED, його замінює хронометраж на перших десяти комплектах.

| Крок | Де | Час ASSUMED | Примітка |
|---|---|---|---|
| 0 | Наземний хост, офлайн | один раз | `provision.py init-master`, `init-plan`. Головний ключ не залишає офлайн-хоста. Копія на двох офлайн-носіях у двох місцях |
| 1 | Стенд | 3 хв | `provision.py node --id N`; у `roster.csv` лише відбиток ключа |
| 2 | Стенд | 5 хв | Прошивка, випалювання ключа в eFuse (незворотно), перевірка зчитуванням |
| 3 | Стенд | 2 хв | `provision.py load --id N --plan plan.key` протягом 120 с після завантаження |
| 4 | Стенд | 3 хв | Підписати кадр, порівняти з `tools/ref_iff.py hb`, позначити блок його ID |
| 5 | Літак | 10 хв | Встановити в планер, перевірити три діапазони на стенді |

Близько 13 хв стендової роботи на комплект, послідовно, тож один стенд робить приблизно 35 комплектів за 8-годинну зміну, якщо нічого не ламається. Для парку з 40 це трохи більше однієї зміни на стенд. Випалювання це точка неповернення: не починайте партію, доки перший блок не пройде крок 4 на жертовній платі (ENGINEERING.md, розділ 10). Тримайте запас не менше 10 відсотків від кількості комплектів, бо невдале випалювання знищує плату. Реєстр, план каналів і відбитки ключів зберігайте в одному файлі під контролем версій на наземному хості.

## C. Лист цеху про згоду на спільно формовану накладку крила (незавершений розділ 8)

Шаблон. Заповніть дужки і надішліть до викладки першого крила. Точка зупинки для R-STAB-LE-7 у `BUILD-GUIDE.md` лишається закритою, доки підписана відповідь не лежить у справі.

> Кому: [назва цеху, менеджер якості]
> Тема: крило Fischer 26E-LE, накладка основи пілона, що формується разом із обшивкою крила, вимога R-STAB-LE-7
> 1. Накладка формується в тому самому циклі полімеризації, що й обшивка крила, над місцем основи пілона, як на кресленні в `BUILD-GUIDE.md`, крок 4, і на сторінці loft (`out/pages_fischer26ele_loft.md`).
> 2. Прошу письмово підтвердити: (а) ваша оснастка і цикл полімеризації дозволяють додаткові шари в цьому місці; (б) накладка перевіряється методом [метод] до приклеювання кріплення пілона; (в) правило браку, якщо під накладкою знайдено пустоту.
> 3. Якщо ви відмовляєте у спільній викладці, вкажіть прийнятну альтернативу (вторинне склеювання із зазначеною підготовкою поверхні). Тоді пакет перевіряє з'єднання власними сторінками до викладки крила.
> Підпис: [ім'я, дата]    Відповідь: ПОГОДЖЕНО / ПОГОДЖЕНО ЗІ ЗМІНОЮ / ВІДМОВА

## D. Стендові факти для першого блока IFF (незавершений розділ 2)

Звірено з посібником Ebyte E22-T (розміщений на rotorama.com, прочитаний через підсумовувач, тож підтвердіть за PDF; це посібник серії, не лише T30S): живлення 2.6 до 5.5 В (модулі 30 дБм потребують 5 В і більше), температура від -40 до +85 °C, прийом близько 13 мА, передача 460 до 620 мА при 30 дБм, діапазон 400 МГц 410.125 МГц + CH x 1 МГц, CH 0 до 83, діапазон 900 МГц 850.125 МГц + CH x 1 МГц, CH 0 до 80. Споріднені модулі (M30S, T30E) вказують 14 до 17 мА на прийом і 650 мА на передачу, тож межа 15 мА на прийом тримається, а піковий струм 650 мА це ризик близько 5 відсотків для імпульсної потужності. Також звірено зі сторінками виробника в цьому сеансі: діапазон температур E22-400T30S від −40 до +85 C, база каналів класу 433 МГц 410.125 МГц з кроком 1 МГц (CH 0 до 83, верхня межа 493.125 МГц), струм прийому приблизно 13 до 14 мА (пакет тримає 15 мА як межу). Рекомендована зміна в пакеті IFF: виставити `verified=True` для родини 400 у `tools/channel_plan.py` лише після того, як перший блок підтвердить зв'язок на каналі вище 0 і нижче 83. Досі не зроблено і тут не можна зробити: компіляція ESP-IDF, порівняння eFuse HMAC із програмним HMAC на одній жертовній платі, будь-які радіовимірювання.

## E. Вентиляція носа (незавершений розділ 10): рішення прийнято, місце відкрите

Рішення це засувний запобіжний клапан близько 12 см2, герметичний у польоті (вимога R-LAM-LE-9), у місці, де зовнішнє розрідження при V_D не більше 0.40 x q. Попередня рекомендація, два бічні кормові прорізи по 4.5 см2, скасована: прорізи в закривній панелі відхилено, бо панель укладена без вирізу, має лишатися заподлицо, а прорізи залишалися б відкритими в польоті. Потреба ops 8.77 см2, тож перехресний аудит X-25 тепер проходить на папері. X-25b це чинна ВІДМОВА: межа панелі 212 Па дорівнює розрідженню на череві при V_D (0.60 x q, q 353 Па), тож на череві клапан не має вікна відкриття; при розкиді тиску відкриття +/-20 відсотків (ASSUMED) номінальний тиск відкриття не більший за 177 Па. Що ще робить керівник з міцності: обирає місце за виміряним Cp, задає тиск відкриття, проводить продувку, креслить клапан і вносить його масу (близько 8 г, ESTIMATED, зараз не враховано). Закривна панель без змін. Повні міркування в `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md`.

## F. Мережа і MAVLink 2 (додано 2026-10-07)

Парк Fischer 26 спілкується через MANET Silvus StreamCaster (технічна документація Fischer 26 власника, Fischer Ventures EOOD: whitepaper Fischer 26 та розділи про ретранслятор, кібербезпеку MAVLink і топологію mesh). Пакет тепер враховує вузол Silvus на 26E-LE (модуль `msh`, сторінка F.LE-MSH): 452 г, 17,4 Вт у середньому на шині 12 В, два чвертьхвильові штирі на верхах балок. Власний прямий канал 915 МГц лишається незалежним резервом. Два розділи енциклопедії (керування Sten 26, LTE-мережа C2) не вдалося прочитати під час написання; прочитайте їх, перш ніж фіксувати архітектуру.

Шлях даних, одна кінцева точка для обох каналів: послідовний порт польотного контролера до ядра SDR, маршрутизатор MAVLink на ядрі, Ethernet до вузла Silvus (ідентифікатор каналу 0), наявний ланцюг 915 МГц (ідентифікатор каналу 1). Один набір ключів підпису, окремі вікна повтору на кожен канал.

```
# --- мережа і MAVLink 2, НЕ ПЕРЕВІРЕНО. Назви класу ArduPlane 4.5; звірте з вашою версією
SERIAL2_PROTOCOL  2            # MAVLink 2 до ядра SDR (маршрутизатор)
SERIAL2_BAUD      921          # 921600; підписаний потік це близько 2 відсотків (R-MSH-12)
SYSID_THISMAV     40           # по одному на бортовий номер; 40-59 для 26E-LE це ПРОПОЗИЦІЯ, вирішує реєстр парку
SYSID_MYGCS       255          # у новіших прошивках MAV_GCS_SYSID: станція, яку слухає FS_GCS_ENABL
FS_GCS_ENABL      1            # втрата серцебиття від цієї станції запускає довгий аварійний режим
FS_SHORT_TIMEOUT  5            # с, ASSUMED; дорівнює MESH_LOSS_TIMEOUT_S, коротка дія продовжує місію
FS_LONG_TIMEOUT   45           # с, ASSUMED; дорівнює BOTH_LOSS_TIMEOUT_S, як у розділі A
# швидкості потоків: задайте параметри SR2_* за таблицею повідомлень на сторінці msh
#   (з'ясуйте, до якого потоку належить кожне повідомлення у вашій версії прошивки)
```

Маршрутизатор. Стандартний mavlink-router лише з'єднує три кінцеві точки. Він не реалізує білий список, обмеження частоти, повторну публікацію позицій сусідів як ADSB_VEHICLE і окремі вікна повтору для каналів; ці правила (сторінка msh, правила маршрутизатора) це невеликий скрипт або латка на ядрі. Власна перевірка підпису польотного контролера це друга стіна, не перша. Еталонна реалізація є в `toolkit/mesh_router_ref.py` з 11 тестами в `toolkit/test_mesh_router_ref.py` (10 тестів маршрутизатора: перевірка підпису, вікна проти повтору, білий список, обмеження частоти, повторна публікація ADSB_VEHICLE, стеження за каналами; плюс один тест імітації). `toolkit/mesh_sim.py` це імітація маршрутизатора в петлі на чистому Python (серцебиття землі 1 Гц на кожну активну лінію, сусіди 5 Гц, стан контролю вибирається кожні 0.5 с): з таймерами 5 с і 45 с відключення обох ліній на 30 с дає MESH_LOST без BOTH_LOST, а на 60 с дає BOTH_LOST на 54.5 с. Імітується лише логіка маршрутизатора: без радіо, без моделі часу mesh, без цифр дальності чи швидкості (D7). Це лише еталонний код: перенесіть його на ядро, запустіть у SITL і замініть ASSUMED частоти й тайм-аути після стендового виміру. Енциклопедія дає повторне зведення mesh 5 до 30 с (цитоване твердження, CITED, D7, нічого не виведено). Тайм-аут 45 с для обох каналів дорівнює верхній межі цього діапазону плюс 50 відсотків (ASSUMED, рішення власника 2026-10-07), тож повторне зведення при одночасно втраченій лінії 915 МГц не спрацьовує довгу аварійну дію. Ціна: на станційному крейсері 17.90 м/с (сторінка ops) аварійна дія спрацьовує на 15 с пізніше: 806 м польоту замість 537 м після останнього серцебиття. MESH_LOSS_TIMEOUT лишається 5 с (повторне зведення може перевести низхідну лінію на лінію 1 і назад; це безпечно). Замініть обидва тайм-аути після вимірювання на стенді.

```
[General]
MavlinkDialect = common
[UartEndpoint fc]
Device = /dev/ttyPS1           # ASSUMED шлях на ядрі
Baud = 921600
[UdpEndpoint mesh]
Mode = Normal
Address = 10.0.0.255           # ASSUMED: адреса станції або широкомовна в підмережі Silvus
Port = 14550
```

Підпис. Завантажте 32-байтовий ключ у польотний контролер і наземну станцію через SETUP_SIGNING по USB, ніколи по радіо. Енциклопедія каже, що ключ живе в енергозалежній пам'яті і стирається при втраті живлення; перевірте, що робить ваша версія прошивки (деякі зберігають його в енергонезалежній пам'яті), і вирішіть, яку поведінку хоче парк. Ключ, що переживає вимкнення, зручніший в експлуатації і гірший у разі захоплення літака.

Стендова приймальна перевірка, у такому порядку:
1. Два вузли на стенді, підписаний MAVLink наскрізь на каналі 0; неналежний (непідписаний) кадр з боку мережі відкидається маршрутизатором і ще раз польотним контролером.
2. Відключіть мережу: маршрутизатор оголошує MESH_LOST після таймауту і переносить низхідний потік на канал 1.
3. Відключіть обидва: довгий аварійний режим спрацьовує після другого таймауту.
4. Другий літак парку (Fischer 26E) на тій самій несучій: позиції сусідів надходять як ADSB_VEHICLE, жодна команда сусіда не доходить до польотного контролера.
5. Температура корпусу вузла в справжньому відсіку: гарячий політ (R-MSH-8), гаряче стояння на землі із забороненою передачею і наземним вентилятором (R-MSH-9) та холодна витримка, що доводить наземний прогрів: вузол вимкнений, доки повітря лотка не досягне -35 °C або вище за наземним датчиком (R-MSH-10). Якщо холодна витримка не пройде, встановіть термостатний плівковий нагрівач.
6. Вкажіть SKU в замовленні і попросіть Silvus підтвердити стандартний однодіапазонний вузол: 258 г і +85 °C за даташитом 2026 року. 1134 г і +65 °C з даташита 2021 року не є чинним стандартним варіантом (R-MSH-11 ВИКОНАНО за рішенням власника).
