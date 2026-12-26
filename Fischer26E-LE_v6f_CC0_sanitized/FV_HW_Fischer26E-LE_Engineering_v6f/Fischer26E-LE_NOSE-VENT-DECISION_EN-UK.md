# Fischer26E-LE, Fischer 26E-LE: nose vent decision and why

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, Fischer 26E-LE: рішення щодо вентиляції носа і чому

Revision 9b, 2026-10-07. Aircraft model / Модель літака: Fischer 26E-LE only. / Лише Fischer 26E-LE.

English first, then Ukrainian. / Спочатку англійською, потім українською.

Source modules: `fischer26ele_ops.py` (the need), `fischer26ele_lam.py` (the flap window, requirement R-LAM-LE-9), `fischer26ele_sd.py` (the panel loads), `audit_crosscheck.py` (checks X-25 and X-25b). Nothing here is tested. / Модулі-джерела: `fischer26ele_ops.py` (потреба), `fischer26ele_lam.py` (вікно клапана, вимога R-LAM-LE-9), `fischer26ele_sd.py` (навантаження панелі), `audit_crosscheck.py` (перевірки X-25 і X-25b). Нічого з цього не випробувано.

---

# ENGLISH

## 1. The decision

Use a latched relief flap, sealed in flight, of about 12 cm2, placed at a site where the outward suction at dive speed is at most 0.40 x q. Do not cut a vent into the closure panel. Do not put the flap on the belly. The site is chosen by the structural lead from a measured pressure coefficient (Cp). The package proposes the flap and states the window it must fit in. It does not choose the site, because it cannot.

## 2. The problem

The forward battery module sits in the nose well beside the crew. If one cell goes into thermal runaway, `ops` computes 3.3 MJ released in 50 s, hot gas at 15 L/s (600 K, ASSUMED), and about 346 L of gas, 17 times the compartment's volume. With no outlet the pressure rises until something gives. The closure panel is the weak point: it is proven to 212 Pa limit and 318 Pa ultimate. Holding it below 212 Pa takes an outlet of about 9 cm2 (8.77 cm2 computed, discharge coefficient 0.6, ASSUMED), outboard and aft, away from the crew side.

Today `lam` lays the panel with no vent and `loft` draws it flush and sealed. Audit check X-25 compares the 9 cm2 need with 0 cm2 provided and fails.

## 3. Why not simply cut slots in the panel

1. **The panel is laid without a cut.** Its laminate (plies, PMI core, bond flange) was sized as a closed disc. A cut-out removes net section and puts stress concentrations in a part that also carries the crush-block slap and the bond. That needs a new strength check by whoever signs the panel.
2. **It breaks the flush fit.** The panel is flush to the outer skin within 0.826 mm (R-LAM-LE-3). A slot, its edge and any grille are a step in the flow.
3. **It is open all the time.** The need is a rare event on the ground. An open slot is a permanent opening in flight, with flow, water ingress and thermal effects that no module models.

## 4. Why not a flap on the belly, which was my first advice

I first suggested a flap that opens between the flight loads and the 212 Pa panel limit. That window is empty on the belly, and `lam` now computes why.

- The 212 Pa limit is not an arbitrary strength. `sd` sets it as 0.60 x q at V_D (q is 353 Pa at V_D), because layer 2's belly band for the pressure coefficient is -0.60 to +0.40. So 212 Pa is also the outward suction on that belly in a dive.
- A flap that must stay shut at that suction needs an opening pressure above 212 Pa, with margin. A flap that must protect a panel limited to 212 Pa needs an opening pressure below 212 Pa, with margin. Both cannot be true.
- With a +/-20 percent scatter on the opening pressure (ASSUMED), the nominal opening pressure can be at most 212 / 1.2 = 177 Pa, and the low-scatter value (0.8 x 177 = 141 Pa) must still be above the flight suction. So the site may see at most 141 / 353 = 0.40 x q of outward suction. The belly band reaches 0.60. The belly fails, by 0.20 in Cp.

Check X-25b in the audit states exactly this and fails for the belly.

## 5. Options compared

| Option | Opens when | Problem | Verdict |
|---|---|---|---|
| A. Slots cut in the closure panel | always | needs new strength check, breaks flush fit, permanent flight opening | reject unless B to D all fail |
| B. Open vent elsewhere in the nose skin | always | permanent flight opening, effects unmodelled | reject |
| C. Latched flap on the belly | on overpressure | empty window (section 4) | reject |
| D. Latched flap at a low-suction site | on overpressure | needs a measured Cp at the site | **adopt** |
| E. Ground-only cover removed before flight | by hand | a person has to remember it; a gas event in flight is unprotected | fallback only |

## 6. What the package now holds

- `lam`: constants and the window (scatter, highest opening pressure 177 Pa, site limit 0.40, flag that the belly is not feasible), a design area of 12 cm2 (about a 1.4 times margin on 8.77 cm2, ASSUMED), requirement R-LAM-LE-9, and a short section in the page.
- Audit X-25 now compares the `ops` need with the flap area: it passes on paper. X-25b compares the belly suction with the site limit: it fails, as it should until a site is chosen.
- Mass: about 8 g for film, hinge and latch, ESTIMATED and **not booked**. The launcher margin is +0.123 kg, so it does not change any closure, but it is not in the weight statement and the BOM until a site and a drawing exist.

## 7. What is not decided, and who decides

1. The site. The structural lead picks it, from a measured Cp (wind tunnel, CFD with a stated method, or flight pressure taps). Its outward suction at V_D must be at most 0.40.
2. The opening pressure, at most 177 Pa nominal, at least the site's flight suction divided by 0.8.
3. The scatter. 20 percent is an assumption. A blow-down test replaces it.
4. The area. 12 cm2 rests on the gas flow (15 L/s at 600 K, both ASSUMED) and on a discharge coefficient of 0.6 (ASSUMED).
5. Drawing and mass. `loft` and `mfg` get the flap after the site exists.

## 8. Acceptance

Measured Cp at the chosen site, then a blow-down test at the nominal opening pressure and at the design gas flow with the panel's pressure read. A flap that opens in the wind tunnel at V_D fails.

## 9. Scope

D7 holds. No pointing, beam, reach, antenna-gain or link-budget figure appears here.

---

# УКРАЇНСЬКОЮ

## 1. Рішення

Застосувати засувний запобіжний клапан, герметичний у польоті, площею близько 12 см2, у місці, де зовнішнє розрідження при швидкості пікірування не перевищує 0.40 x q. Не прорізати отвір у закривній панелі. Не ставити клапан на черево. Місце обирає керівник з міцності за виміряним коефіцієнтом тиску (Cp). Пакет пропонує клапан і вказує вікно, у яке він має вкластися. Місце він не обирає, бо не може.

## 2. Проблема

Передній акумуляторний модуль стоїть у носовій ніші поруч з екіпажем. Якщо одна комірка входить у тепловий розгін, `ops` рахує 3.3 МДж за 50 с, гарячий газ 15 л/с (600 K, ASSUMED) і близько 346 л газу, у 17 разів більше за об'єм відсіку. Без виходу тиск росте, доки щось не здасться. Слабке місце це закривна панель: вона випробувана до 212 Па межі і 318 Па граничного. Щоб тримати її нижче 212 Па, потрібен вихід близько 9 см2 (8.77 см2 за розрахунком, коефіцієнт витікання 0.6, ASSUMED), назовні і назад, від боку екіпажу.

Зараз `lam` кладе панель без отвору, а `loft` малює її заподлицо і глухою. Перевірка аудиту X-25 порівнює потребу 9 см2 з 0 см2 наявних і не проходить.

## 3. Чому не просто прорізи в панелі

1. **Панель укладена без вирізу.** Її ламінат (шари, ядро PMI, фланець склеювання) розрахований як суцільний диск. Виріз прибирає чистий переріз і створює концентрації напружень у деталі, що ще й несе удар упорного блока та клейове з'єднання. Потрібна нова перевірка міцності від того, хто підписує панель.
2. **Він руйнує заподлицо.** Панель вирівняна з зовнішньою обшивкою в межах 0.826 мм (R-LAM-LE-3). Проріз, його край і будь-яка решітка це сходинка в потоці.
3. **Він відкритий постійно.** Потреба це рідкісна подія на землі. Відкритий проріз це постійний отвір у польоті з потоком, потраплянням води і тепловими наслідками, яких жоден модуль не моделює.

## 4. Чому не клапан на череві, як я радив спершу

Спершу я запропонував клапан, що відкривається між льотними навантаженнями і межею панелі 212 Па. На череві таке вікно порожнє, і `lam` тепер рахує чому.

- Межа 212 Па це не довільна міцність. `sd` задає її як 0.60 x q при V_D (q дорівнює 353 Па при V_D), бо смуга коефіцієнта тиску для черева шару 2 від -0.60 до +0.40. Тож 212 Па це ще й зовнішнє розрідження на череві під час пікірування.
- Клапан, що має лишатися закритим при цьому розрідженні, потребує тиску відкриття вище 212 Па із запасом. Клапан, що має захищати панель з межею 212 Па, потребує тиску відкриття нижче 212 Па із запасом. Обидва не можуть бути правдою.
- При розкиді +/-20 відсотків тиску відкриття (ASSUMED) номінальний тиск відкриття може бути не більше 212 / 1.2 = 177 Па, а нижнє значення (0.8 x 177 = 141 Па) усе ще має бути вищим за льотне розрідження. Отже місце може мати не більше 141 / 353 = 0.40 x q зовнішнього розрідження. Смуга черева сягає 0.60. Черево не проходить, на 0.20 за Cp.

Перевірка X-25b в аудиті каже саме це і для черева не проходить.

## 5. Порівняння варіантів

| Варіант | Відкривається | Проблема | Висновок |
|---|---|---|---|
| A. Прорізи в закривній панелі | завжди | нова перевірка міцності, руйнує заподлицо, постійний отвір у польоті | відхилити, якщо B до D не вдалися |
| B. Відкритий отвір в іншому місці обшивки носа | завжди | постійний отвір у польоті, наслідки не змодельовані | відхилити |
| C. Засувний клапан на череві | при надлишковому тиску | порожнє вікно (розділ 4) | відхилити |
| D. Засувний клапан у місці з малим розрідженням | при надлишковому тиску | потрібен виміряний Cp у місці | **прийняти** |
| E. Наземна кришка, знімається перед польотом | вручну | людина має пам'ятати; подія в польоті не захищена | лише запасний |

## 6. Що тепер тримає пакет

- `lam`: сталі та вікно (розкид, найвищий тиск відкриття 177 Па, межа місця 0.40, ознака, що черево неможливе), розрахункова площа 12 см2 (запас близько 1.4 до 8.77 см2, ASSUMED), вимога R-LAM-LE-9 і короткий розділ на сторінці.
- Аудит X-25 тепер порівнює потребу `ops` з площею клапана: проходить на папері. X-25b порівнює розрідження на череві з межею місця: не проходить, і так має бути, доки місце не обрано.
- Маса: близько 8 г на плівку, шарнір і засув, ESTIMATED і **не враховано**. Запас до стелі катапульти +0.123 кг, тож жодне замикання не змінюється, але у відомість маси і BOM клапана не внесено, доки не буде місця і креслення.

## 7. Що не вирішено і хто вирішує

1. Місце. Обирає керівник з міцності за виміряним Cp (аеродинамічна труба, CFD із заявленим методом або льотні датчики тиску). Його зовнішнє розрідження при V_D не більше 0.40.
2. Тиск відкриття: не більше 177 Па номінально, не менше льотного розрідження місця, поділеного на 0.8.
3. Розкид. 20 відсотків це припущення. Його замінює продувка.
4. Площа. 12 см2 спирається на витрату газу (15 л/с при 600 K, обидва ASSUMED) і коефіцієнт витікання 0.6 (ASSUMED).
5. Креслення і маса. `loft` і `mfg` отримують клапан після того, як з'явиться місце.

## 8. Приймання

Виміряний Cp у обраному місці, потім продувка при номінальному тиску відкриття і розрахунковій витраті газу зі зчитуванням тиску на панелі. Клапан, що відкривається в трубі при V_D, не проходить.

## 9. Обсяг

D7 діє. У цьому документі немає даних про наведення, промінь, дальність, підсилення антени чи бюджет лінії.
