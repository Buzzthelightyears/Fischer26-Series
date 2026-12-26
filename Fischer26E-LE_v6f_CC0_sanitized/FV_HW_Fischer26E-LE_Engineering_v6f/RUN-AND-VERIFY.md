# Fischer26E-LE: Run and Verify

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

How to run the Fischer 26E-LE package, check that it is intact, and read what it prints. This file is
bilingual: Part 1 is in English, Part 2 is in Ukrainian; both parts carry the same sections. For what
the files are, see `README.md` and `00-FILE-GUIDE.md`; for how the package works, `HOW-IT-WORKS.md`.

Як запускати пакет Fischer 26E-LE, перевіряти його цілісність і читати те, що він друкує. Цей файл
двомовний: частина 1 англійською, частина 2 українською; обидві частини мають однакові розділи.

- [PART 1: ENGLISH](#part-1-english)
- [ЧАСТИНА 2: УКРАЇНСЬКОЮ](#частина-2-українською)

---

# PART 1: ENGLISH

Every command below runs from the package root, the directory that holds `build_all.py`. Times are
the logged ones from `26ELE-BUILD-STATE.md` section 3 and `out/build_manifest.json`.

## 1. Prerequisites

- **Python 3.13** (`python3`). The package was run on Python 3.13.
- **Standard library only.** No `pip install`, no virtual environment, no third-party package.
- **`sha256sum`** on the `PATH` (GNU coreutils). `build_all.py` runs it as step 0 and fails the
  build if it is missing.
- **2 CPU cores** are enough. `build_all.py` runs one module at a time; the determinism test in
  `test_26ele.py` uses up to `min(4, CPU count)` worker threads.
- Disk: the final build wrote 1,620.4 kB of output.

## 2. Unpacking

Unpack the archive into an empty directory and change into the directory that holds `build_all.py`.
Keep the layout as shipped: `out/`, `briefs/` and `parent/` sit beside the modules, and every script
resolves its paths relative to its own location. Do not rename any `fischer26e_*`,
`fischer26ele_*` or `gen_26ele_*` file: the manifest, the imports and the discovery globs depend on
those names.

## 3. Gate 1: the frozen-manifest check

```
sha256sum -c FROZEN-26E-MANIFEST.txt
```

Expected: **17 lines**, one per frozen parent module, each ending in `: OK`
(`fischer26e_dyn.py: OK` through `fischer26e_sys.py: OK`). Any `FAILED` line means a frozen parent
file has changed; stop there and restore it from the original archive. `build_all.py` refuses to
build on a mismatch, and `TestFrozenParent` fails on a one-byte change.

## 4. Running one module

```
python3 fischer26ele_pd.py
```

Each module prints its fixed-width report listing and ends by running its own `selfcheck()`; a
failed assert stops it with a non-zero exit. `fischer26ele_pd.py` takes about 6 s. Logged times per
module (seconds): sd 5.6, pd 6.2, lam 6.5, dyn 20.2, install 39.1, env 40.3, prop 40.8, flutter 45.5,
loft 62.9, rec 72.5, pay 86.4, idn 90.6, sys 92.9, msh 94.3, sig 99.8, fcs 161.7, stab 169.3,
mass 181.4, ops 195.5, mfg 229.9. A module writes nothing to disk except `fischer26ele_loft.py`, which writes its five
geometry files into `out/`. To see the order and the dependencies without running anything:

```
python3 build_all.py --list
```

## 5. Regenerating one page

```
python3 gen_26ele_pd_page.py
```

This runs the module, captures its listing and writes `out/pages_fischer26ele_pd.md` (it prints the
path and the character count). The time is about the module's own. `gen_26ele_stab_page.py` also
writes `out/26ele_base_motion_spec.csv`. The build runs generators with `PYTHONHASHSEED=0`; to
compare a page byte for byte with the build's copy, run `PYTHONHASHSEED=0 python3 gen_26ele_<tag>_page.py`
and compare `sha256sum` before and after.

## 6. The full build

```
python3 build_all.py
```

Step 0 is the manifest check. Then the 26 modules run in dependency order, each in its own
interpreter (`msh` runs before `sys`, which books its draw), followed by the 20 page generators:
**52 steps** (26 modules + 26 pages); the rev-5 port build logged 52 steps, 52 OK, 0 FAILED in 4,834 s on 2 cores. It fails on any non-zero exit, any traceback, any `nan` or `inf`
in a listing, a missing or empty page, an unformatted placeholder, or a failed `selfcheck()`. On
success the last block starts with `BUILD OK` and names 17 frozen files, 26 modules and 26 pages;
the exit code is 0. Options: `--list` (print the build order and stop, no manifest check),
`--modules-only`, `--quiet` (summary table only). Outputs land in `out/` (section 10).

## 7. Tests

```
python3 test_26ele.py            # full suite
python3 test_26ele.py --fast     # skips re-running modules slower than 5.0 s; skips are reported
python3 -m unittest test_26ele.TestFrozenParent test_26ele.TestScopeRule
```

The full suite plus the two ported classes (`TestRevision8Port`, `TestCellMeasurementPort`), on a built tree (logged for rev 10: 1,046.9 s, ran 64, OK; rev 9: 974.9 s on a fresh build tree, 3,878.8 s on a cold tree, ran 63, OK). The suite
reuses the build's captured output (`out/build/`, `out/build_manifest.json`) when that build is newer
than the sources; on a cold tree it runs the modules itself and takes longer. The header line
`build manifest` says which case applies. `FISCHER_FAST=1` is the same as `--fast`. The usual loop
is `python3 build_all.py && python3 test_26ele.py --fast`. A failing test names the file, the line
and the authority the value should come from; fix the module, do not weaken the test.

## 8. Claims

```
python3 provable_claims.py --check
```

**128 claims** (120 + 8 `LE_*`: 6 ported, 2 for the revision-6 hold pattern): a second, independent implementation of the layer-1 and layer-2 headline numbers
(imports `fischer26ele_pd`, `fischer26ele_sd` and the frozen `fischer26e_pd`, `fischer26e_sd` only).
`--check` exits 1 if any claim fails; the last logged run verified 120 of 120. Other options:
`--verbose`, `--markdown`, `--json`, `--snapshots` (the claims that pin a design number, the
re-baseline checklist), `--help`.

## 9. The audit

```
python3 audit_crosscheck.py
```

**42 cross-module checks**, plus three structural checks (S-1 manifest, S-2 literal shadows, S-3 D7
scope). The convention is the opposite of the usual one: **PASS means two modules agree; FAIL means
a live contradiction is present in the code today. Exit 0 is normal**, whatever the count. Only a
crash exits otherwise. The summary prints `cross-module checks: 42   PASS 16   FAIL 26` and a total
of **33 live contradictions** (26 cross-module plus 7 shadows) on the final tree; each is adjudicated
in `26ELE-CROSS-AUDIT.md`. The two mesh checks, X-38 (mesh node mass: `msh`, `mass` and the `mfg` BOM
rows 26ELE-787 to 789) and X-39 (mesh node load: `msh` and `sys`), both PASS. A check that flips after an edit is a fix landing, or a fix breaking
another module. The audit writes nothing. Module import dominates its run time (the first logged
run took 5 min 25 s).

## 10. Reading the output files

| Path | Written by | What it is |
|---|---|---|
| `out/pages_fischer26ele_<tag>.md` | `gen_26ele_<tag>_page.py` | The published page per module (20, including `pages_fischer26ele_msh.md`, F.LE-MSH) |
| `out/build/<tag>.stdout.txt` | `build_all.py` | Each module's full captured listing; the headline numbers are read here |
| `out/build_manifest.json` | `build_all.py` | Machine-readable build result: `ok`, order, dependencies, per-module `seconds`, `selfcheck`, `sha256`, `source_mtime`, failures, warnings, frozen check |
| `out/26ele_loft.obj`, `26ele_sections.dxf`, `26ele_ga_3view.svg`, `26ele_inboard.svg`, `26ele_station_offsets.txt` | `fischer26ele_loft.py` | Geometry: mesh, sections, three-view, inboard profile, station offsets |
| `out/26ele_base_motion_spec.csv` | `gen_26ele_stab_page.py` | Base-motion spec table at the gimbal pad |
| `out/pages_fischer26e_*.md`, `out/26e_*` | not `build_all.py` | The 26E parent's pages and geometry, kept for comparison |

## 11. Typical problems

- **`TIMEOUT after 900 s`.** `build_all.py` gives each module `TIMEOUT_S` = 900 s. The slowest
  logged module, `mfg`, takes 229.9 s, so a timeout means a much slower machine or a hung module.
  Run the module alone (section 4) to see its real time.
- **"It hangs" on import.** It does not. The parent imports cost 30 to 90 s each, `ops` imports
  `mass` (195.5 s for `ops`), and `mfg` takes 229.9 s. `python3 -c "import fischer26ele_ops"` or the
  audit can sit silent for minutes.
- **`pip` errors or a missing package.** Nothing needs installing; if a tool asks for one, it is not
  part of this package.
- **Manifest `FAILED`.** A frozen file was edited (or line endings were converted). Restore it from
  the archive; do not regenerate the manifest.
- **Tests much slower than 65 minutes.** The build in `out/` is older than a source file, so the
  suite re-runs the modules. Run `python3 build_all.py` first.
- **A page differs by a byte from the build's copy.** Regenerate with `PYTHONHASHSEED=0`, as the
  build does.

## 12. Changing an input and watching it propagate

**The rule.** The frozen `fischer26e_*` files are never edited: they are pinned by
`FROZEN-26E-MANIFEST.txt`, and gate 1, `build_all.py` step 0 and `TestFrozenParent` fail on a
one-byte change. Layers 1 and 2 (`fischer26ele_pd.py`, `fischer26ele_sd.py`) are frozen for layer 3.
Derivative modules **import** numbers, they never **copy** them: `TestSourceHygiene` and the audit's
S-2 check fail when a literal duplicates or shadows an upstream constant (LAYER3-SPEC rule 2).

**Where the constants live.**

| Kind of input | Lives in | Examples |
|---|---|---|
| Frame, pack chemistry, drag, motor, launcher, neutral point | `fischer26e_*.py` (frozen, do not edit) | `pd26e.PACK`, `pd26e.SM_GATE`, `pd26e.MTOW` |
| Payload swap mass rows, EMCON hotel, mission, launch, station-time floor | `fischer26ele_pd.py` (layer 1) | `pd.MASS_ITEMS`, `pd.EMCON`, `pd.T_ONSTATION_F7LE` (cited 3.42 h), `pd.M_LAUNCH_CEILING` (computed) |
| Loads, joints, trim, fuse band | `fischer26ele_sd.py` (layer 2) | `sd.CD_TRIM_CRUISE`, `sd.FUSE_LO` |
| A discipline's own assumed inputs | `fischer26ele_<tag>.py`, listed in its `ASSUMPTIONS` list | `stab.SHEAR_KD` (ASSUMED 0.95) |
| The string-count rule of the composed aircraft | `fischer26ele_mass.py` | `mass.STRINGS_RULE`, the ceiling-count fallback `mass.CEIL_RULE_APPLIES`, `mass.STATION_PRIORITY` |
| The mesh node's own inputs (vendor mass and power points, whip site, signing and loss timeouts) | `fischer26ele_msh.py`, listed in its `ASSUMPTIONS` list | the mean draw position (ASSUMED), `T_MESH_LOSS_S` 5 s and `T_BOTH_LOSS_S` 45 s (both ASSUMED) |

**The loop.**

1. Edit the input in the one module that owns it. Never paste its value anywhere else.
2. `python3 fischer26ele_<tag>.py`: the listing changes and `selfcheck()` must still pass.
3. `python3 build_all.py --list` shows who depends on it (for example `ops` reads `mass`; `rec`
   reads `env` and `loft`; `stab` reads `fcs`, `flutter`, `lam`, `pay` and `prop`; `msh` reads `env`,
   `idn` and `pd`, and `sys` reads `msh` and `idn`; everything reads `pd` and `sd`). Re-run those, or run `python3 build_all.py`.
4. `python3 provable_claims.py --check` (a change in `pd` or `sd` can break a claim; `--snapshots`
   lists the claims that pin a design number), `python3 audit_crosscheck.py` (watch for checks that
   flip), then `python3 test_26ele.py`.
5. Prose does not update itself: recheck the numbers in the `26ELE-*` documents against the new
   `out/` pages.

## 13. License

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved. See `README.md` and `PROPRIETARY-NOTICE.md`.

---

# ЧАСТИНА 2: УКРАЇНСЬКОЮ

Усі команди нижче виконуються з кореня пакета, тобто з каталогу, де лежить `build_all.py`.
Тривалості взято з журналів: `26ELE-BUILD-STATE.md`, розділ 3, і `out/build_manifest.json`.

## 1. Передумови

- **Python 3.13** (`python3`). Пакет запускали на Python 3.13.
- **Лише стандартна бібліотека.** Жодного `pip install`, віртуального середовища чи сторонніх
  пакетів.
- **`sha256sum`** у `PATH` (GNU coreutils). `build_all.py` запускає його як крок 0 і зупиняє збірку,
  якщо його немає.
- **2 ядра процесора** достатньо. `build_all.py` запускає модулі по одному; тест детермінованості в
  `test_26ele.py` використовує до `min(4, кількість ядер)` робочих потоків.
- Диск: фінальна збірка записала 1620,4 кБ вихідних даних.

## 2. Розпакування

Розпакуйте архів у порожній каталог і перейдіть у каталог, де лежить `build_all.py`. Зберігайте
структуру як є: `out/`, `briefs/` і `parent/` лежать поруч із модулями, а кожен скрипт обчислює шляхи
відносно власного розташування. Не перейменовуйте жодного файлу `fischer26e_*`, `fischer26ele_*` чи
`gen_26ele_*`: від цих імен залежать маніфест, імпорти і шаблони пошуку модулів.

## 3. Контроль 1: перевірка маніфесту заморожених файлів

```
sha256sum -c FROZEN-26E-MANIFEST.txt
```

Очікується: **17 рядків**, по одному на кожен заморожений батьківський модуль, кожен закінчується
на `: OK` (від `fischer26e_dyn.py: OK` до `fischer26e_sys.py: OK`). Будь-який рядок `FAILED` означає,
що заморожений файл змінено; зупиніться і відновіть його з оригінального архіву. `build_all.py` не
збирає пакет при розбіжності, а `TestFrozenParent` падає від зміни навіть одного байта.

## 4. Запуск одного модуля

```
python3 fischer26ele_pd.py
```

Кожен модуль друкує звіт фіксованої ширини і наприкінці виконує власну самоперевірку
`selfcheck()`; невдалий assert зупиняє його з ненульовим кодом виходу. `fischer26ele_pd.py` працює
близько 6 с. Зафіксована тривалість за модулями (с): sd 5,6, pd 6,2, lam 6,5, dyn 20,2, install 39,1,
env 40,3, prop 40,8, flutter 45,5, loft 62,9, rec 72,5, pay 86,4, idn 90,6, sys 92,9, msh 94,3,
sig 99,8, fcs 161,7, stab 169,3, mass 181,4, ops 195,5, mfg 229,9. Модуль нічого не записує на диск, окрім
`fischer26ele_loft.py`, який записує п'ять файлів геометрії в `out/`. Щоб побачити порядок і
залежності, нічого не запускаючи:

```
python3 build_all.py --list
```

## 5. Повторне створення однієї сторінки

```
python3 gen_26ele_pd_page.py
```

Генератор запускає модуль, перехоплює його звіт і записує `out/pages_fischer26ele_pd.md` (друкує шлях
і кількість символів). Тривалість приблизно дорівнює тривалості самого модуля.
`gen_26ele_stab_page.py` додатково записує `out/26ele_base_motion_spec.csv`. Збірка запускає
генератори з `PYTHONHASHSEED=0`; щоб порівняти сторінку побайтово з копією збірки, запустіть
`PYTHONHASHSEED=0 python3 gen_26ele_<tag>_page.py` і порівняйте `sha256sum` до і після.

## 6. Повна збірка

```
python3 build_all.py
```

Крок 0: перевірка маніфесту. Далі 20 модулів у порядку залежностей, кожен в окремому інтерпретаторі
(`msh` виконується перед `sys`, який враховує його споживання), потім 20 генераторів сторінок:
**40 кроків**, близько **53 хвилин** (зафіксована фінальна збірка: 3201 с, 53,4 хв). Збірка падає на будь-якому ненульовому коді виходу, будь-якому traceback,
будь-якому `nan` чи `inf` у звіті, відсутній чи порожній сторінці, неформатованому заповнювачі або
невдалій `selfcheck()`. У разі успіху останній блок починається з `BUILD OK` і називає 17
заморожених файлів, 20 модулів і 20 сторінок; код виходу 0. Параметри: `--list` (надрукувати
порядок збірки і зупинитися, без перевірки маніфесту), `--modules-only`, `--quiet` (лише підсумкова
таблиця). Результати записуються в `out/` (розділ 10).

## 7. Тести

```
python3 test_26ele.py            # повний набір
python3 test_26ele.py --fast     # не перезапускає модулі, повільніші за 5,0 с; пропуски показуються
python3 -m unittest test_26ele.TestFrozenParent test_26ele.TestScopeRule
```

**64 тести**, близько **20 хвилин** для повного набору на зібраному дереві (зафіксовано для ревізії 10: 1 046,9 с, ran 64, OK; ревізія 9: 974,9 с на свіжій збірці, 3878,8 с на холодному дереві, ran 63, OK).
Набір повторно використовує перехоплений вивід збірки (`out/build/`, `out/build_manifest.json`), якщо
збірка новіша за вихідні файли; на «холодному» дереві він сам запускає модулі і працює довше. Рядок
заголовка `build manifest` показує, який випадок діє. `FISCHER_FAST=1` рівнозначне `--fast`. Звичний
цикл: `python3 build_all.py && python3 test_26ele.py --fast`. Тест, що впав, називає файл, рядок і
джерело, з якого мало братися значення; виправляйте модуль, а не послаблюйте тест.

## 8. Твердження

```
python3 provable_claims.py --check
```

**120 тверджень**: друга, незалежна реалізація ключових чисел шарів 1 і 2 (імпортує лише
`fischer26ele_pd`, `fischer26ele_sd` і заморожені `fischer26e_pd`, `fischer26e_sd`). `--check`
повертає код виходу 1, якщо хоч одне твердження не підтверджено; останній зафіксований запуск
підтвердив 120 з 120. Інші параметри: `--verbose`, `--markdown`, `--json`, `--snapshots` (твердження,
що фіксують проєктне число, тобто контрольний перелік для зміни базової конфігурації), `--help`.

## 9. Аудит

```
python3 audit_crosscheck.py
```

**42 перехресні перевірки між модулями** плюс три структурні (S-1 маніфест, S-2 затінення
літералів, S-3 обсяг D7). Домовленість протилежна звичній: **PASS означає, що два модулі згодні;
FAIL означає живу суперечність, наявну в коді зараз. Код виходу 0 є нормою** за будь-якої кількості.
Інший код можливий лише при аварійному завершенні. На фінальному дереві підсумок друкує
`cross-module checks: 42   PASS 16   FAIL 26` і загалом **33 живі суперечності** (26 між модулями
плюс 7 затінень); кожну вирішено в `26ELE-CROSS-AUDIT.md`. Обидві перевірки mesh, X-38 (маса вузла
mesh: `msh`, `mass` і рядки BOM 26ELE-787 до 789 у `mfg`) та X-39 (навантаження вузла mesh: `msh` і
`sys`), мають PASS. Перевірка, що змінила стан після
редагування, означає або виправлення, або виправлення, яке зламало інший модуль. Аудит нічого не
записує. Тривалість визначає імпорт модулів (перший зафіксований запуск: 5 хв 25 с).

## 10. Як читати вихідні файли

| Шлях | Хто записує | Що це |
|---|---|---|
| `out/pages_fischer26ele_<tag>.md` | `gen_26ele_<tag>_page.py` | Опублікована сторінка кожного модуля (20, зокрема `pages_fischer26ele_msh.md`, F.LE-MSH) |
| `out/build/<tag>.stdout.txt` | `build_all.py` | Повний перехоплений звіт кожного модуля; ключові числа зчитуються звідси |
| `out/build_manifest.json` | `build_all.py` | Машинозчитуваний результат збірки: `ok`, порядок, залежності, для кожного модуля `seconds`, `selfcheck`, `sha256`, `source_mtime`, помилки, попередження, перевірка заморожених файлів |
| `out/26ele_loft.obj`, `26ele_sections.dxf`, `26ele_ga_3view.svg`, `26ele_inboard.svg`, `26ele_station_offsets.txt` | `fischer26ele_loft.py` | Геометрія: сітка, перерізи, три проєкції, внутрішнє компонування, координати за станціями |
| `out/26ele_base_motion_spec.csv` | `gen_26ele_stab_page.py` | Таблиця специфікації руху основи на накладці карданного підвісу |
| `out/pages_fischer26e_*.md`, `out/26e_*` | не `build_all.py` | Сторінки і геометрія батьківського 26E, збережені для порівняння |

## 11. Типові проблеми

- **`TIMEOUT after 900 s`.** `build_all.py` дає кожному модулю `TIMEOUT_S` = 900 с. Найповільніший
  зафіксований модуль, `mfg`, працює 229,9 с, тож перевищення означає значно повільнішу машину або
  завислий модуль. Запустіть модуль окремо (розділ 4), щоб побачити реальну тривалість.
- **«Зависає» під час імпорту.** Ні. Імпорт кожного батьківського модуля коштує від 30 до 90 с,
  `ops` імпортує `mass` (195,5 с для `ops`), а `mfg` працює 229,9 с.
  `python3 -c "import fischer26ele_ops"` або аудит можуть мовчати кілька хвилин.
- **Помилки `pip` чи відсутній пакет.** Встановлювати нічого не треба; якщо інструмент цього вимагає,
  він не є частиною пакета.
- **`FAILED` у маніфесті.** Заморожений файл змінено (або перетворено кінці рядків). Відновіть його з
  архіву; не перегенеровуйте маніфест.
- **Тести значно довші за 65 хвилин.** Збірка в `out/` старша за якийсь вихідний файл, тож набір
  перезапускає модулі. Спершу запустіть `python3 build_all.py`.
- **Сторінка відрізняється на байт від копії збірки.** Створіть її з `PYTHONHASHSEED=0`, як це робить
  збірка.

## 12. Як змінити вихідні дані і простежити поширення зміни

**Правило.** Заморожені файли `fischer26e_*` ніколи не редагуються: їх закріплено в
`FROZEN-26E-MANIFEST.txt`, і контроль 1, крок 0 `build_all.py` та `TestFrozenParent` падають від
зміни одного байта. Шари 1 і 2 (`fischer26ele_pd.py`, `fischer26ele_sd.py`) заморожені для шару 3.
Похідні модулі **імпортують** числа і ніколи їх **не копіюють**: `TestSourceHygiene` і перевірка S-2
аудиту падають, коли літерал дублює або затінює константу вищого рівня (LAYER3-SPEC, правило 2).

**Де живуть константи.**

| Вид вихідних даних | Де | Приклади |
|---|---|---|
| Планер, хімія батареї, опір, двигун, катапульта, нейтральна точка | `fischer26e_*.py` (заморожені, не редагувати) | `pd26e.PACK`, `pd26e.SM_GATE`, `pd26e.MTOW` |
| Масові рядки заміни навантаження, споживання за EMCON, місія, старт, поріг часу на позиції | `fischer26ele_pd.py` (шар 1) | `pd.MASS_ITEMS`, `pd.EMCON`, `pd.T_ONSTATION_F7LE` (цитовано 3,42 год), `pd.M_LAUNCH_CEILING` (обчислюється) |
| Навантаження, з'єднання, балансування, діапазон зрізного запобіжника | `fischer26ele_sd.py` (шар 2) | `sd.CD_TRIM_CRUISE`, `sd.FUSE_LO` |
| Власні прийняті вихідні дані дисципліни | `fischer26ele_<tag>.py`, перелічені в його списку `ASSUMPTIONS` | `stab.SHEAR_KD` (ASSUMED 0,95) |
| Правило кількості гілок зведеного літака | `fischer26ele_mass.py` | `mass.STRINGS_RULE`, запасне правило за граничною масою `mass.CEIL_RULE_APPLIES`, `mass.STATION_PRIORITY` |
| Власні вихідні дані вузла mesh (точки маси й потужності виробника, місце антен, тайм-аути підпису й втрати каналу) | `fischer26ele_msh.py`, перелічені в його списку `ASSUMPTIONS` | положення середнього споживання (ASSUMED), `T_MESH_LOSS_S` 5 с і `T_BOTH_LOSS_S` 45 с (обидва ASSUMED) |

**Цикл.**

1. Змініть вихідне значення в тому єдиному модулі, якому воно належить. Ніде більше не вставляйте
   його значення.
2. `python3 fischer26ele_<tag>.py`: звіт змінюється, а `selfcheck()` має й надалі проходити.
3. `python3 build_all.py --list` показує, хто від нього залежить (наприклад, `ops` читає `mass`;
   `rec` читає `env` і `loft`; `stab` читає `fcs`, `flutter`, `lam`, `pay` і `prop`; `msh` читає `env`,
   `idn` і `pd`, а `sys` читає `msh` і `idn`; усі читають `pd` і `sd`). Перезапустіть їх або запустіть `python3 build_all.py`.
4. `python3 provable_claims.py --check` (зміна в `pd` чи `sd` може зламати твердження; `--snapshots`
   показує твердження, що фіксують проєктне число), `python3 audit_crosscheck.py` (стежте за
   перевірками, що змінили стан), потім `python3 test_26ele.py`.
5. Текст документів сам не оновлюється: звірте числа в документах `26ELE-*` з новими сторінками в
   `out/`.

## 13. Ліцензія

Пропрієтарне програмне забезпечення Яна Фішера, Fischer Ventures EOOD, Болгарія. Усі права захищено. Див. `README.md` і `PROPRIETARY-NOTICE.md`.

---

*Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.*
