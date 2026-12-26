# BRIEF — module `mass` : the composed statement, CG, mission re-run, growth (WAVE 2 — guarded imports of every wave-1 sibling; say which)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Compose
* Decompose `pd.MASS_ITEMS` into parts from `pd`/`pd26e` symbols (the 26E's common rows are
  `mass26e`'s decomposition — call `mass26e._parts_for_row` where it is parameterised, else
  PARENT-API FINDING), then substitute each 26E-LE layer-3 build-up for the row it replaces
  EXACTLY ONCE: `pay`'s core/gimbal/DOM/cables, `install`'s forward module + tray + nose bus,
  `lam`'s panel/hangers/fuse/doubler, `rec`'s recovery mass, `sys`'s harness delta,
  `env`'s heaters; the COMMON rows carry the 26E's composed figures (`mass26e.COMPOSED`),
  because the parts are the same parts. Assert the zero-substitution sweep reproduces
  `pd.MTOW` and `pd.cg_envelope()` to machine precision.
* `stab.DM_ADOPTED` (the pylon-base stiffening plies, both pylons) enters as one part of the
  mast-gimbal row, claimed once, with `lam`'s fuse adapters and the DOM doubler pads; `mfg` carries
  the same mass in 26ELE-761.
* `idn`'s identification set (0.180 kg) and `msh`'s mesh node set (0.452 kg: node, mount, two
  whips, coax, 12 V feed, Ethernet) enter as new parts of the avionics row, each claimed once;
  `mfg` carries them in 26ELE-781 to 786 and 26ELE-787 to 789.
* Publish the composed MTOW, delta per module, basis mix, the CG envelope through every
  `pd.CG_CASES` fit against `sd.X_NP`, and the claim registry (every row claimed once).

## 2. The mission at the composed mass
BY CALLING `pd.mission(...)` at the composed mass with `prop`'s eta and `sys`'s hotel if
present, plus `sd.CD_TRIM_CRUISE` (layer 2's trim penalty, which layer 1 does not carry —
publish the station time with and without it, and name it the number the F.7LE page should
carry). Launch at the composed mass against the launcher ceiling `pd.M_LAUNCH_CEILING`.

## 3. Growth gates and the fill option
* Not-to-exceed table: the payload (per `pay` item: `GROWTH_PAYLOAD`), the nose, the tail,
  the pack — before (a) the aft gate + design margin, (b) the forward limit (the EW fit is
  nose-heavy now), (c) the launcher ceiling, (d) the airbag stroke, (e) a stated station-time
  floor. Which runs out first. The D4 fill option (12S23P) re-priced at the composed mass.

## 4. DELTA AGAINST THE 26E
Composed MTOW, composed CG and margins, station time (with trim drag), growth to each gate.

## Round 2 note
`stab.DM_ADOPTED` is now 0.0927 kg (12/8 plies). The station-time gate is refined by a secant step
(`time_gate()`). The adjudication total is 16.708 kg with 10.336 kg of exclusions.

## Round 4 note (owner ruling 2026-10-06; the closure values are superseded by the round 5 note)
`STRINGS_RULE` 'station-time floor first': adopt the fewest strings that hold the station-time floor,
provided they fit `loft`'s well, stay under the launcher ceiling and hold the CG gate. R-mass-LE-4
is NOT MET as an owner-accepted deviation (over the 26E's 61.573 kg).

## Round 5 note (rev 10, mesh node, 2026-10-07)
`msh` adds the mesh node set (0.452 kg) and its 17.4 W at the 12 V rail (inside `sys`'s 158.1 W
hotel). The station-time count moves to 4 strings (12S22P, 63.657 kg, 3.456 h), which breaks the
launcher ceiling by 0.845 kg, so 'station-time floor first' cannot be met. The fallback changes
(`CEIL_RULE_APPLIES`, `STATION_PRIORITY`): adopt the most strings the launcher accepts, 3
(`STRINGS_COMPOSED`, 12S21P, 4,935 Wh). The old fallback, the mass match (1 string, 60.751 kg,
3.210 h, 754 s short), is the rejected alternative. At 3 strings: MTOW 62.688 kg, launcher margin
+0.123 kg, aft static margin 0.1402, CG 1.485 m (26.96% MAC), `loft`'s 20 mm keel shift, station time
3.376 h = -157 s against the 3.42 h floor, station-time gate -0.538 kg. R-mass-LE-5 and R-mass-LE-9
are NOT MET; R-mass-LE-4 stays NOT MET (+1.116 kg). The fallback is a package decision of
2026-10-07 that the owner must confirm. The first growth gate to run out is the station-time floor,
then the launcher ceiling. 71 parts, 67 substituted.

## selfcheck()
Zero-revision sweep reproduces layer 1 exactly; every row claimed once; composed MTOW = sum
of parts; the mission re-run at layer 1's inputs reproduces `pd.T_ONSTATION`.
