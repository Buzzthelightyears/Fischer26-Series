# Fischer26E-LE, Fischer 26E-LE: response to the 2026-10-06 handover

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, Fischer 26E-LE: відповідь на передачу від 2026-10-06

English first, then Ukrainian. / Спочатку англійською, потім українською.

---

# ENGLISH

## 1. Result

The handover was right about the one thing that could break a closed requirement: the identification set was in no mass, power or placement table. It is now booked, and no closed requirement broke. The margins got thinner.

| Quantity | Before | After | Where |
|---|---:|---:|---|
| Identification set mass | not carried | 179.7 g (handover estimate 100-150 g, not computed) | `idn` |
| Composed MTOW | 62.012 kg | 62.204 kg | `mass` |
| Launcher margin at the hot-and-high corner | +0.80 kg | +0.607 kg | `mass` |
| Station time (trimmed, 3 strings) | 3.4975 h | 3.4828 h, +226 s over the 3.42 h floor (was +4.5 min) | `mass` |
| Station-time growth reserve (R-mass-LE-9) | MET | MET, +0.753 kg | `mass` |
| Deviation from the 26E mass match (R-mass-LE-4) | +0.439 kg, owner-accepted | +0.631 kg, owner-accepted | `mass` |
| The rejected 2-string alternative | 29 s short of the floor | 84 s short of the floor | `mass` |
| Aft static margin | 0.140 | 0.1367 | `mass` |
| Station hotel at the pack, EMCON-2 | 137.7 W | 139.2 W (set: 1.48 W of it) | `sys` |
| Identification load at the 12 V rail | not carried | 1.36 W mean, 7.6 W for 226 ms | `idn` |
| Bought parts for the set | not carried | EUR 33-65 plus 1.25 h of labour | `mfg` |

The 3-string closure stands, and the case for it is stronger: the mass-matched 2-string aircraft now misses the station-time floor by 84 s.

## 2. What the set is

The SWEUKR IFF beacon is an ESP32-C3 plus two UART LoRa modules (E22-400T30S at 433 MHz, E22-900T30S at 868/915 MHz), each with its own whip. Every radio is a transceiver, so the 26E-LE uses the same three radios to beacon and to receive the friendly picture. A separate receive-only set is not adopted; it would add 119 g and two more skin penetrations on a carbon shell.

Placement (D7 holds: spacing in metres only, no pattern, isolation, link budget or reach):

| Site | Where | Band | x, m | y, m |
|---|---|---|---:|---:|
| F | forward crown (module in the main bay) | 433 MHz class | 1.15 | 0.00 |
| SB | starboard boom top | 868/915 MHz class | 3.28 | +0.82 |
| PB | port boom top (ESP32-C3) | 2.4 GHz hop | 3.28 | -0.82 |

The skin is carbon, so a chip antenna inside it is shielded: every band takes an external whip through a dielectric grommet. All sites are at least 1.01 m from every pylon (mast swept) and the dorsal dome, at least 0.73 m from the platform's C2 and GNSS antennas, and at least 1.63 m from each other.

## 3. What the booking found

1. **The nose bay is too hot for the module.** `env` puts the hot-day nose air at 98 C in flight (PAs in the tray, bounding), above the E22's class limit of 85 C before it heats itself. The 433 MHz module therefore sits in the main bay at the avionics tray and a coax runs to the whip on the forward crown (x 1.15 m; the nose tip is within 0.69 m of the platform's C2 and GNSS antennas). The class limit (-40/+85 C) is now cited from the vendor pages.
2. **The cold case needs heaters.** At the mountain station (-46.5 C) the two E22 units end up 1.6 K under the -40 C vendor limit without heat. Holding them 5 K above it takes 0.43 W each. Two 0.5 W thermostat film heaters are booked (26ELE-786, 12 g, cold corner only): R-IDN-7 MET, margin +6.2 K.
3. **The hot case is open.** The port boom unit (the ESP32-C3 board, fed through its own regulator) goes 10 K over at the still-air bound and 11 K under at the bracket-coupled bound. A bench soak decides (R-IDN-6 OPEN).
4. **Both sub-GHz receivers go deaf together.** The IFF firmware keys both radios at once, so both are blind for 226 ms every 2 s (11.3% of the time). Staggering the keying keeps one band listening. It is an IFF firmware change.
5. **One ESP32-C3 holds the keys for all three bands.** Placement separates the antennas and modules, but the C3 is common to all three. Losing the port boom site loses the 2.4 GHz hop and the signing for the other two. A second C3 is the IFF owner's call.
6. **The tail modes barely move.** About 97 g sits on the booms: -0.88%, -0.047 Hz on the 5.39 Hz tail heave mode, against a 0.54 Hz notch half-band. This is a bound; a ground vibration test replaces it.
7. **EMCON-0 contradicts the beacon.** EMCON-0 SILENT is defined as 0 W radiated. The package books the beacon ON in every mode, per the owner's stated position that identification is fleet-wide. Inhibiting it in EMCON-0 would save 0.68 W.

## 4. Handover items, one by one

| Item | Status | What was done or what is needed |
|---|---|---|
| 2.1 receiver set mass | DONE | 179.7 g bottom-up, booked in the avionics row; mass re-closed |
| 2.2 hotel load per EMCON mode | DONE | 1.36 W at the 12 V rail in every mode (1.48 W at the pack); burst 7.6 W for 226 ms; in `sys`, waterfall and closure checks updated |
| 2.3 heat into the SDR tray | DONE | the units are not in the tray; about 1.1 W in total; per-site margins in `idn` (findings 1 to 3) |
| 2.4 antenna placement | DONE | three sites, one band each; R-IDN-8 (whip tip at least 0.10 m from the riser and bridle line; worst 0.43 m) and R-IDN-9 (at least 0.69 m from the platform's C2 and GNSS antennas; closest 0.73 m) are MET by geometry only: a drop test and a bench coupling check remain |
| 2.5 fail-closed on loss of companion | OWNER | recommend ADOPT: no mask means no emission, the aircraft keeps flying. Cost: the sortie is lost when the companion link drops. It is the safe default and it is in the pseudo code as a flagged state |
| 2.6 stale vouches never expire into permission | OWNER | recommend ADOPT, plus one addition: a platform that cannot emit has no sortie, so an owner-set maximum inhibit time ends in RETURN. The number is the owner's |
| 2.7 `FRIENDLY_GUARD_DEG` | OWNER | recommend do NOT relax D7: this package cannot set it without a beam pattern. State that the guard angle is set operationally from the payload supplier's beam data |
| 2.8 mast stow interlock | DONE | `rec.STOW_RULE` (azimuth aft, elevation 0, 1.30 s, started at upset detection), `pay.STOW_TOL_DEG` (2 deg, ASSUMED), R-SD-LE-11; the pseudo code carries it as the interlock |
| 3.1 relay duty as a power load (26E) | PARTLY | the parent 26E `sys` has a 2-pod relay transmit row (17.3 W at the rail, 18.84 W at the pack), but only on the 'station, relay-active' phase. Continuous, including the climb, raises the hotel from 132.2 W to 151.0 W (+14%) and takes the 26E's station time from 1.602 h to 1.568 h (its own `endurance_at`) against its 1.5 h requirement. The 26E is frozen; this is a new input for its owner |
| 3.2 burst transmit peak (26E) | NOT POSSIBLE HERE | the burst's RF power, rate and duration are in the wiki's AP.1 page, not in this package. The relay row is a 2 W RF mean per pod |
| 3.3 receiver set on the 26E | INCREMENT ONLY | same set: +0.173 kg on 61.573 kg, about +1.5 W at the pack. The 26E's own re-close is its owner's |
| 3.4 `RELAY_RESERVE` | NOT COMPUTED | a policy number. The energy rate is 18.84 Wh per hour of relaying above the station hotel |
| 3.5 Starlink pointing and re-acquisition | OPEN | no model exists in the 26E package; the 26E-LE has no Starlink |
| 3.6 `would_break_link_to()` | OPEN | needs a link budget, which D7 excludes here |
| 4.x Fischer 26-M | NOT THIS PACKAGE | the same set books as 0.173 kg and 1.5 W on the 26-M's 52.22 kg; 4.2 to 4.6 are the 26-M owner's |
| 5.x K4 mast | NOT THIS PACKAGE | 5.1 (saturated soil anchoring) is the handover's own first priority for the mast network |
| 6.x Lisa 26 | NOT THIS PACKAGE | wiki consistency items |
| 7.x cross-cutting | NOT OWNED | backhaul, Delta as a fielded service, the correlation layer, ArduPlane compile and SITL, provisioning at fleet scale. The pseudo code maps to ArduPilot and every gain in it is assumed |

## 5. The SWEUKR IFF package, what was checked

Two of the handover's IFF claims were checked against the code (`tools/delta.py`, `core/iff_vouch.h`):

- **1.1 is partly wrong.** The 37-byte capture envelope (`IFF_CAPTURE_TYPE` 0xB2) already carries a capturing-unit field and a 32-bit receipt timestamp (`capture_ts_s`). What it lacks is an ID space for masts and aircraft as couriers (the field is a 16-bit unit ID).
- **1.2 is right, and it is a code change.** `delta.handle_capture` calls `hb_verify(key, raw, now_s)` with the owning unit's own clock, so a frame forwarded late fails the +/-2 s window. It never reads `capture_ts`. The fix is to verify at the receipt time and bound staleness separately.
- 1.4: `rf_math.py airtime` already prints the collision table: at SF9/125 kHz one frame is 226.3 ms and 10 units on one channel collide 90% of the time, 25 units 100%. The package should state it in `ENGINEERING.md`, not only on the wiki.
- 1.3, 1.5, 1.6, 1.7 were not assessed beyond reading them. For 1.6, this package supplies the airborne hardware; what an airframe is given (verification keys and a picture, never a master) is the IFF owner's definition.

## 6. What is still open

- R-IDN-6 hot margin (bench soak). R-IDN-7, 8, 9 are MET on paper; the bench and the drop test confirm them.
- E22 operating limits and receive current are now cited from the vendor pages (-40/+85 C; 13 to 14 mA receive, the package keeps 15 mA).
- Owner decisions: EMCON-0 beacon, shared or separate receive set, 2.5, 2.6, 2.7.
- IFF firmware has never been compiled with a real ESP-IDF; nothing is measured on RF.

## 7. Where it is

`fischer26ele_idn.py`, `gen_26ele_idn_page.py`, `out/pages_fischer26ele_idn.md`, `briefs/BRIEF-idn.md`; `mass` row "identification set"; `sys` load row `id`; `mfg` BOM lines 26ELE-781 to 785; audit checks X-36 and X-37.

---

# УКРАЇНСЬКОЮ

## 1. Результат

Передача мала рацію щодо єдиного, що могло порушити закриту вимогу: набір ідентифікації не був ні в таблицях маси, ні живлення, ні розміщення. Тепер він врахований, і жодна закрита вимога не порушена. Запаси стали тоншими.

| Величина | Було | Стало | Де |
|---|---:|---:|---|
| Маса набору ідентифікації | не враховано | 179,7 г (оцінка в передачі 100-150 г, не розрахована) | `idn` |
| Зведена злітна маса | 62,012 кг | 62,204 кг | `mass` |
| Запас до стелі катапульти в точці жарко-високо | +0,80 кг | +0,607 кг | `mass` |
| Час на позиції (з балансуванням, 3 гілки) | 3,4975 год | 3,4828 год, +226 с понад межу 3,42 год (було +4,5 хв) | `mass` |
| Резерв зростання за часом на позиції (R-mass-LE-9) | ВИКОНАНО | ВИКОНАНО, +0,753 кг | `mass` |
| Відхилення від збігу мас з 26E (R-mass-LE-4) | +0,631 кг, прийнято власником | +0,631 кг, прийнято власником | `mass` |
| Відхилена альтернатива з 2 гілками | не дотягує 29 с | не дотягує 84 с | `mass` |
| Задній запас статичної стійкості | 0,140 | 0,1367 | `mass` |
| Споживання на позиції на клемах батареї, EMCON-2 | 137,7 Вт | 139,2 Вт (набір: 1,48 Вт) | `sys` |
| Навантаження ідентифікації на шині 12 В | не враховано | 1,36 Вт середнє, 7,6 Вт протягом 226 мс | `idn` |
| Купівні деталі набору | не враховано | 33-65 євро плюс 1,25 год праці | `mfg` |

Рішення з 3 гілками залишається, і тепер воно ще обґрунтованіше: літак з 2 гілками, що збігається за масою, не дотягує до межі часу на позиції на 84 с.

## 2. Що це за набір

Маяк SWEUKR IFF складається з ESP32-C3 і двох модулів UART LoRa (E22-400T30S на 433 МГц, E22-900T30S на 868/915 МГц), кожен зі своєю антеною-штирем. Кожне радіо є приймачем-передавачем, тому 26E-LE використовує ті самі три радіо і для маяка, і для прийому картини своїх. Окремий лише приймальний набір не прийнято: він додав би 119 г і ще два проходи крізь карбонову оболонку.

Розміщення (D7 діє: лише відстані в метрах, без діаграм, ізоляції, бюджету лінії чи дальності):

| Місце | Де | Діапазон | x, м | y, м |
|---|---|---|---:|---:|
| F | верх фюзеляжа перед коренем крила (модуль у головному відсіку) | клас 433 МГц | 1,15 | 0,00 |
| SB | верх правої балки | клас 868/915 МГц | 3,28 | +0,82 |
| PB | верх лівої балки (ESP32-C3) | стрибки 2,4 ГГц | 3,28 | -0,82 |

Оболонка карбонова, тому мікросмужкова антена всередині екранована: кожен діапазон використовує зовнішній штир через діелектричну втулку. Усі місця щонайменше за 1,01 м від кожного пілона (з урахуванням повороту щогли) і дорсального купола, щонайменше за 0,73 м від антен C2 і GNSS платформи та щонайменше за 1,63 м одне від одного.

## 3. Що виявило бронювання

1. **Носовий відсік занадто гарячий для модуля.** За даними `env` повітря в носі в жаркий день у польоті має 98 °C (підсилювачі в лотку, оцінка зверху), що вище класової межі E22 85 °C ще до власного нагріву. Тому модуль 433 МГц стоїть у головному відсіку біля лотка авіоніки, а коаксіал іде до штиря на верху фюзеляжа перед коренем крила (x 1,15 м; кінчик носа ближче 0,69 м до антен C2 і GNSS платформи). Класова межа (-40/+85 °C) тепер узята зі сторінок виробника.
2. **У холодному випадку потрібні нагрівачі.** На гірській позиції (-46,5 °C) два блоки E22 без підігріву лежать на 1,6 K нижче межі виробника -40 °C. Щоб тримати їх на 5 K вище межі, потрібно 0,43 Вт на блок. Враховано два термостатні плівкові нагрівачі по 0,5 Вт (26ELE-786, 12 г, лише в холодному куті): R-IDN-7 ВИКОНАНО, запас +6,2 K.
3. **Гарячий випадок відкритий.** Блок на лівій балці (плата ESP32-C3 через власний стабілізатор) виходить на 10 K за межу при оцінці нерухомого повітря і має 11 K запасу при оцінці з тепловідведенням через кронштейн. Вирішує стендове витримування (R-IDN-6 ВІДКРИТО).
4. **Обидва субгігагерцові приймачі глухнуть одночасно.** Прошивка IFF вмикає обидва радіо разом, тож обидва сліпі по 226 мс кожні 2 с (11,3% часу). Рознесення передачі в часі залишило б один діапазон на прийомі. Це зміна прошивки IFF.
5. **Один ESP32-C3 тримає ключі для всіх трьох діапазонів.** Розміщення розділяє антени і модулі, але C3 спільний для всіх трьох. Втрата правого місця балки означає втрату стрибків 2,4 ГГц і підпису для двох інших. Другий C3 вирішує власник IFF.
6. **Хвостові моди майже не зсуваються.** На балках близько 97 г: -0,88%, -0,047 Гц на моді хвостового підстрибування 5,39 Гц проти півсмуги фільтра 0,54 Гц. Це оцінка зверху; її замінить наземне вібраційне випробування.
7. **EMCON-0 суперечить маяку.** EMCON-0 SILENT визначено як 0 Вт випромінювання. Пакет враховує маяк УВІМКНЕНИМ у кожному режимі згідно з позицією власника, що ідентифікація діє для всього флоту. Вимкнення в EMCON-0 заощадило б 0,68 Вт.

## 4. Пункти передачі по одному

| Пункт | Стан | Що зроблено або що потрібно |
|---|---|---|
| 2.1 маса приймального набору | ЗРОБЛЕНО | 179,7 г знизу вгору, враховано в рядку авіоніки; масу перезакрито |
| 2.2 споживання за режимами EMCON | ЗРОБЛЕНО | 1,36 Вт на шині 12 В у кожному режимі (1,48 Вт на клемах батареї); сплеск 7,6 Вт протягом 226 мс; у `sys` оновлено водоспад і перевірки замикання |
| 2.3 тепло в лотку SDR | ЗРОБЛЕНО | блоки не в лотку; разом близько 1,1 Вт; запаси по місцях у `idn` (висновки 1-3) |
| 2.4 розміщення антен | ЗРОБЛЕНО | три місця, по одному діапазону; R-IDN-8 (кінець штиря не ближче 0,10 м до стропи й петлі; найгірше 0,43 м) і R-IDN-9 (не ближче 0,69 м до антен C2 і GNSS платформи; найближче 0,73 м) ВИКОНАНО лише геометрією: лишаються випробування скиданням і стендова перевірка зв'язку |
| 2.5 закрита відмова при втраті супутника | ВЛАСНИК | рекомендую ПРИЙНЯТИ: немає маски, немає випромінювання, літак продовжує політ. Ціна: місія втрачається, коли зникає зв'язок із супутником. Це безпечне значення за замовчуванням, і воно є в псевдокоді як позначений стан |
| 2.6 застарілі поручення ніколи не стають дозволом | ВЛАСНИК | рекомендую ПРИЙНЯТИ з одним доповненням: платформа, що не може випромінювати, не має місії, тож заданий власником максимальний час блокування завершується поверненням (RETURN). Значення задає власник |
| 2.7 `FRIENDLY_GUARD_DEG` | ВЛАСНИК | рекомендую НЕ послаблювати D7: цей пакет не може задати його без діаграми спрямованості. Зазначити, що кут захисту задається оперативно за даними про промінь від постачальника навантаження |
| 2.8 блокування складання щогл | ЗРОБЛЕНО | `rec.STOW_RULE` (азимут назад, кут місця 0, 1,30 с, старт при виявленні зриву), `pay.STOW_TOL_DEG` (2 град, ПРИПУЩЕННЯ), R-SD-LE-11; псевдокод містить це як блокування |
| 3.1 робота ретранслятора як навантаження (26E) | ЧАСТКОВО | у батьківського `sys` 26E є рядок передачі ретранслятора для 2 гондол (17,3 Вт на шині, 18,84 Вт на клемах батареї), але лише для фази «позиція, ретранслятор активний». Безперервно, разом зі зльотом, споживання зростає з 132,2 до 151,0 Вт (+14%), а час на позиції 26E падає з 1,602 до 1,568 год проти вимоги 1,5 год. 26E заморожений; це новий вхід для його власника |
| 3.2 пік передачі сплеском (26E) | ТУТ НЕМОЖЛИВО | потужність, частота і тривалість сплеску є на сторінці AP.1 вікі, а не в цьому пакеті. Рядок ретранслятора це середнє 2 Вт РЧ на гондолу |
| 3.3 приймальний набір на 26E | ЛИШЕ ПРИРІСТ | той самий набір: +0,173 кг до 61,573 кг, близько +1,5 Вт на клемах батареї. Власний перерахунок 26E за його власником |
| 3.4 `RELAY_RESERVE` | НЕ РОЗРАХОВАНО | це політичне значення. Швидкість витрати енергії 18,84 Вт·год на годину ретрансляції понад споживання на позиції |
| 3.5 наведення і повторне захоплення Starlink | ВІДКРИТО | у пакеті 26E такої моделі немає; у 26E-LE Starlink немає |
| 3.6 `would_break_link_to()` | ВІДКРИТО | потрібен бюджет лінії, який D7 тут виключає |
| 4.x Fischer 26-M | НЕ ЦЕЙ ПАКЕТ | той самий набір враховується як 0,173 кг і 1,5 Вт до 52,22 кг 26-M; пункти 4.2-4.6 за власником 26-M |
| 5.x щогла K4 | НЕ ЦЕЙ ПАКЕТ | 5.1 (кріплення в насиченому ґрунті) це власний перший пріоритет передачі для мережі щогл |
| 6.x Lisa 26 | НЕ ЦЕЙ ПАКЕТ | пункти узгодженості вікі |
| 7.x наскрізні | БЕЗ ВЛАСНИКА | магістральний зв'язок, Delta як діюча служба, шар кореляції, компіляція ArduPlane і SITL, налаштування на масштабі флоту. Псевдокод відповідає ArduPilot, і кожен коефіцієнт у ньому припущений |

## 5. Пакет SWEUKR IFF: що перевірено

Два твердження передачі щодо IFF перевірено за кодом (`tools/delta.py`, `core/iff_vouch.h`):

- **1.1 частково хибне.** 37-байтний конверт захоплення (`IFF_CAPTURE_TYPE` 0xB2) уже містить поле блоку, що захопив, і 32-бітну позначку часу прийому (`capture_ts_s`). Бракує простору ідентифікаторів для щогл і літаків як кур'єрів (поле є 16-бітним ідентифікатором блоку).
- **1.2 правильне, і це зміна коду.** `delta.handle_capture` викликає `hb_verify(key, raw, now_s)` з власним годинником блоку-власника, тож кадр, переданий із запізненням, не проходить вікно +/-2 с. Він ніколи не читає `capture_ts`. Виправлення: перевіряти за часом прийому і обмежити застарілість окремо.
- 1.4: `rf_math.py airtime` уже друкує таблицю колізій: при SF9/125 кГц один кадр триває 226,3 мс, 10 блоків на одному каналі стикаються в 90% випадків, 25 блоків у 100%. Пакет має зазначити це в `ENGINEERING.md`, а не лише у вікі.
- 1.3, 1.5, 1.6, 1.7 не оцінювалися далі за прочитання. Для 1.6 цей пакет надає бортове обладнання; що саме отримує літак (ключі перевірки і картину, ніколи не головний ключ) визначає власник IFF.

## 6. Що ще відкрито

- R-IDN-6 гарячий запас (стендове витримування). R-IDN-7, 8, 9 виконані на папері; стенд і скидання їх підтверджують.
- Робочі межі E22 і струм прийому тепер взяті зі сторінок виробника (-40/+85 °C; прийом 13 до 14 мА, пакет тримає 15 мА).
- Рішення власника: маяк в EMCON-0, спільний чи окремий приймальний набір, 2.5, 2.6, 2.7.
- Прошивка IFF ніколи не компілювалася з реальним ESP-IDF; нічого не виміряно на радіочастоті.

## 7. Де це

`fischer26ele_idn.py`, `gen_26ele_idn_page.py`, `out/pages_fischer26ele_idn.md`, `briefs/BRIEF-idn.md`; рядок `mass` «identification set»; рядок навантаження `id` в `sys`; рядки BOM `mfg` 26ELE-781-785; перевірки аудиту X-36 і X-37.

---

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
