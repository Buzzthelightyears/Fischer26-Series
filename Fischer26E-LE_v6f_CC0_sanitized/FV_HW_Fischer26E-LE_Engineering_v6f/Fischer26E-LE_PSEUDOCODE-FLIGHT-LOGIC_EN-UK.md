# Fischer26E-LE, model Fischer 26E-LE: flight and mission logic, pseudo code

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

# Fischer26E-LE, модель Fischer 26E-LE: логіка польоту і місії, псевдокод

Aircraft model / Модель літака: Fischer 26E-LE (fixed wing, high wing, twin boom, pusher, 62.688 kg, 12S21P) | Fischer 26E-LE (літак, високоплан, дві балки, штовхальний гвинт, 62,204 кг, 12S21P). Not valid for other airframes, including the parent Fischer 26E. / Не придатний для інших планерів, зокрема батьківського Fischer 26E.
Status / Статус: DESIGN PSEUDO CODE, not firmware. Rev 10 (2026-10-07): the Silvus mesh node and MAVLink 2 on the mesh added (constants, two-link loss logic, ArduPilot mapping); the identification set stays as in rev 9 (179.7 g, 1.36 W). / ПРОЄКТНИЙ ПСЕВДОКОД, не прошивка. Ред. 10 (2026-10-07): додано вузол мережі Silvus і MAVLink 2 через мережу (константи, логіка втрати двох каналів, відповідність ArduPilot); комплект ідентифікації як у ред. 9 (179,7 г, 1,36 Вт). Rev 11 (2026-11-02): the STATION hold is a racetrack along the wind with the loiter circle as fallback (modes §2b, wind §1b). / Ред. 11 (2026-11-02): утримання на позиції — «іподром» уздовж вітру, коло очікування лишається резервом (modes §2b, wind §1b).
Nothing here has been simulated or flown. Validate in SITL, then on the bench, then in flight. / Нічого з цього не моделювалося і не літало. Перевіряйте в SITL, потім на стенді, потім у польоті.

How to read the values / Як читати значення:
- `[PKG]` comes from the package (live value on the named page). / береться з пакета (актуальне значення на вказаній сторінці).
- `[OWNER]` is a position the package proposes and the owner has not signed off. / це позиція, яку пропонує пакет і яку власник ще не підписав.
- `[ASSUMED]` is a placeholder the prototype builder must set. / це заглушка, яку має задати виробник прототипу.
- Comments are bilingual: `EN | UK`. / Коментарі двомовні: `EN | UK`.

Scope (D7) / Обсяг (D7): the RF payload is a black box. This logic only manages its power, EMCON mode and interlocks. It contains no RF, pointing or beam logic. / Радіонавантаження це чорна скринька. Ця логіка керує лише його живленням, режимом EMCON і блокуваннями. Радіочастотної логіки, наведення чи променя тут немає.

---

## 1. Constants and inputs / Константи і входи

```
# Aircraft / Літак
MTOW_KG            = 62.688            # [PKG] mass page, composed, 3 strings
BATTERY            = 12S21P, 4935 Wh   # [PKG] usable energy
STATION_ALT_AGL_M  = 1000              # [PKG] ops page (1,500 m MSL); station time 3.33 h after the 54 Wh homeward cruise
CRUISE_TAS_MS      = 17.90             # [PKG] ops page, station cruise
STANDOFF_KM        = 3..5              # [PKG] behind the line of contact | за лінією зіткнення
HOME_DIST_KM       = 8                 # [PKG] launch site behind station | майданчик за станцією

# Launch / Старт  (pneumatic rail, 3.0 m stroke) [PKG ops]
RAIL_EXIT_SPEED    = 1.2 * Vs          # [PKG] at field | на майданчику
RAIL_PEAK_G_MAX    = 6.0               # [PKG] allowable; corner case 5.99 g (margin 0.012 g)
LAUNCH_HEADING     = into_wind         # [PKG] tailwind margin only 0.02 m/s | запас по попутному вітру лише 0,02 м/с

# Recovery / Посадка (cross canopy + airbag) [PKG rec]
H_DEPLOY_FLOOR_M   = 413               # [PKG] never command below this AGL | ніколи нижче цієї висоти над землею
H_DEPLOY_NOMINAL_M = read("ops.H_DEPLOY_LE")   # [PKG] level deployment height | висота розкриття в горизонті
REEF_STAGES        = 4                 # [PKG] 6 cutters, schedule from rec page
STOW_TIME_S        = 1.30              # [PKG] gimbal stow travel | хід складання гімбалів
WIND_LIMIT_MS      = 5.0               # [PKG] V10 at landing | вітер на посадці

# Power / Живлення
EMCON_MODES        = {0:SILENT, 1:MINIMAL, 2:NORMAL, 3:SURGE}   # [PKG sys page]
HOTEL_W            = {0:94.4, 1:113.2, 2:158.1, 3:270.5}         # [PKG sys, station, at the pack, identification set included]
HOTEL_W_ALL_SIX    = 176.3             # [PKG sys] EMCON-2, all six PAs | усі шість ПП
HOTEL_W_COLD       = 183.3             # [PKG sys] cold corner, EMCON-2
E_TO_HOME_WH       = 333               # [PKG fcs page, current at rev 10 (fcs unchanged by the mesh node): energy from the station to home, 10 m/s headwind, 120 s loiter first]
HOME_MARGIN        = 1.4               # [PKG] reserve 470 Wh against 333 Wh
GNSS_DR_DRIFT_M_MIN= 100               # [PKG] dead reckoning drift | дрейф при втраті GNSS
GLIDE_RANGE_KM     = 9.4               # [PKG fcs] motor-out glide from 1,000 m AGL down to the 413 m recovery floor. NOT the ops figure: ops lists 16.18 km dead-stick all the way to the ground, a different definition

# Identification set (fleet beacon) / Комплект ідентифікації (маяк парку)   [PKG idn page]
ID_RAIL_W_MEAN     = 1.36              # [PKG idn] 12 V rail, beacon on, three radios
ID_BURST_PEAK_W    = 7.6               # [PKG idn] for 226 ms when both sub-GHz radios key together
ID_BEACON_PERIOD_S = 2.0               # [PKG idn] jitter 75..125 %
ID_AIRTIME_S       = 0.2263            # [PKG idn] SF9/125 kHz, 30 B
ID_BLIND_S         = 0.2263            # [PKG idn] both sub-GHz receivers deaf while keyed | обидва приймачі глухі під час передачі
ID_VOUCH_MAX_AGE_S = [OWNER]           # owner sets; see 3.1 | задає власник

# Mesh node (Silvus MANET) and MAVLink 2 / Вузол мережі (Silvus MANET) і MAVLink 2   [PKG msh page]
MESH_RAIL_W_MEAN   = 17.4              # [PKG msh] 12 V rail, transmit permitted (mean ASSUMED between the vendor floor and ceiling) | передача дозволена
MESH_RAIL_W_RX     = 8.0               # [PKG msh] vendor floor; EMCON-0, transmit inhibited | мінімум виробника; EMCON-0, передача заблокована
MESH_RAIL_W_CEIL   = 26.7              # [PKG msh] ceiling at a 2 W setting, a bound | стеля при налаштуванні 2 Вт, межа
MAV_STREAM_KBPS    = 16.4              # [PKG msh] signed stream incl. 8 peers re-published as ADSB_VEHICLE | підписаний потік з 8 сусідами як ADSB_VEHICLE
MAV_LINK_MESH      = 0                 # link id, primary (Silvus, Ethernet side of the router) | основний
MAV_LINK_C2        = 1                 # link id, own 915 MHz direct link, independent fallback | власний прямий канал 915 МГц, резервний
MAV_SIGNING        = True              # mandatory (Fischer 26 documentation, MAVLink-cybersecurity chapter); 32-byte key | обов'язково; ключ 32 байти
FRIENDLY_GUARD_DEG = [OPERATIONAL]     # not set by this package: needs a beam pattern, D7 excludes it | не задається пакетом

# Thresholds the package does not give / Пороги, яких пакет не дає
LOW_BATT_WARN_PCT  = [ASSUMED]
CELL_V_MIN         = [ASSUMED]
MESH_LOSS_TIMEOUT_S = 5.0            # [PKG msh, ASSUMED] s without a signed ground heartbeat on link 0 | с без підписаного серцебиття на каналі 0
BOTH_LOSS_TIMEOUT_S = 45.0           # [PKG msh, ASSUMED] s without one on either link: top of the cited 5 to 30 s mesh reconvergence plus 50 percent, owner ruling 2026-10-07 | с без нього на жодному каналі: верх цитованої повторної збіжності mesh 5-30 с плюс 50 відсотків, рішення власника 2026-10-07
GNSS_LOSS_TIMEOUT_S= [ASSUMED]
LOITER_RADIUS_M    = max([ASSUMED], read("ops.ORBIT_R_MIN_M"))   # [PKG] minimum orbit radius
```

## 2. Mode state machine / Автомат режимів

```
STATES = PREFLIGHT, ARMED_ON_RAIL, LAUNCH, CLIMB, TRANSIT, STATION,
         RETURN, RECOVERY_PLANNED, RECOVERY_UPSET, LANDED, FAULT_GROUND

on boot:
    state = PREFLIGHT
    emcon = 0                      # silent until airborne | мовчання до зльоту

loop every control tick (e.g. 50 Hz) / кожен такт керування:
    read sensors, battery, links, GNSS health
    run_failsafes()                # section 5 | розділ 5 
    run_power_manager()            # section 4 | розділ 4
    state_machine_step()
    run_control_law()              # section 6 | розділ 6
```

### 2.1 PREFLIGHT, ARMED_ON_RAIL, LAUNCH

```
PREFLIGHT:
    require pack_balance_ok               # modules paralleled matched to 70 mV per cell [PKG ops]
                                          # модулі паралелять із розбіжністю до 70 мВ на комірку
    require pyro_cutters_continuity_ok    # 6 cutters | 6 різаків
    require gimbal_stow_confirmed         # stowed on the ground | складені на землі
    require surface_check, motor_check(prop clear)
    require wind_ok: tailwind_component <= tailwind_limit  # [PKG] 0.09 m/s at the corner
    require rail_pressure within [PKG ops] band; heading = into_wind
    if all ok: state = ARMED_ON_RAIL else FAULT_GROUND

ARMED_ON_RAIL:
    motors disabled until rail release | двигун вимкнено до сходу з рейки
    on launch_command and operator_confirm:
        state = LAUNCH

LAUNCH:
    # catapult accelerates, aircraft leaves rail at about 1.2*Vs
    # катапульта розганяє, літак сходить з рейки на ≈1,2*Vs
    on rail_exit_detect (accel spike then free fall of g):
        enable motor at climb power; attitude hold wings level, pitch for climb
        t_launch = now
    if airspeed < 1.1 * Vs for T_DROP [ASSUMED]:   # missed launch | невдалий старт
        go RECOVERY_UPSET
    if altitude_agl > 30 m [ASSUMED] and airspeed >= climb_speed:
        state = CLIMB
```

### 2.2 CLIMB, TRANSIT, STATION

```
CLIMB:    # [PKG ops] about 9.3 min, 542 Wh to 1,500 m MSL
    fly climb schedule to STATION_ALT_AGL_M; navigate toward station waypoint
    emcon = 0 (SILENT) until station reached  | мовчання до прибуття на станцію
    if reached STATION_ALT_AGL_M - 20 m: state = TRANSIT

TRANSIT:
    fly route to station inside geofence; cruise at CRUISE_TAS_MS
    if distance_to_station < 500 m [ASSUMED]: state = STATION

STATION:
    # Rev 11 (2026-11-02): the planned hold is a RACETRACK along the wind, not a loiter circle (modes §2b, wind §1b).
    # Steady wind has no quiet direction (the gust input at the gimbal pad is the same on every heading); the straight
    # legs carry no commanded roll and no turn yaw. The loiter circle is the FALLBACK when the station box will not
    # take the legs, flown opened to hold the downwind bank (wind R-WIND-LE-7).
    legs = racetrack_along_wind(leg_m = read("wind.LEG_CALM_M") - ekf_wind_ms * read("wind.T_TURN_S"),   # [PKG] 1,821 m calm
                                turn_bank_deg = read("sys.ORBIT_BANK_DEG"), heading = ekf_wind_direction)
    if not fits(legs, station_box): loiter at LOITER_RADIUS_M (opened to BANK_HOLD_MAX_DEG), pattern_state = ORBIT
    else: fly legs; each lap re-align to ekf_wind if heading error > 10 deg [ASSUMED]
    altitude hold STATION_ALT_AGL_M
    payload_tell(pattern_state, time_to_next_transition)      # leg / turn (degraded window) / orbit, every second
    on EMCON_up: if pattern_state == TURN: queue until roll-out onto the leg; else apply at once; never re-point the aircraft
    payload_request(mode = mission_plan_emcon)      # operator command, 0..3
    each tick:
        E_needed = E_TO_HOME_WH * HOME_MARGIN * wind_factor   # section 4
        if battery_Wh_usable < E_needed:  state = RETURN
        if end_of_station_time_plan:      state = RETURN
```

### 2.3 RETURN and recovery

```
RETURN:
    payload_request(mode = 0)                       # silent on the way home | тихо додому
    route to recovery field upwind approach; use best-range speed (not station speed)
    descent: glide where possible [PKG ops: descent covers 4.8 km]
    if distance_to_field < R_DEPLOY and altitude_agl > H_DEPLOY_NOMINAL_M [ASSUMED approach]:
        state = RECOVERY_PLANNED

RECOVERY_PLANNED:                                   # [PKG rec]
    1. command gimbal STOW at T-1.30 s              # azimuth aft, elevation 0
    2. wait stow_confirmed or timeout (then proceed; log fault)
    3. cut propulsion, prop folds (as the parent aircraft)
    4. altitude must be >= H_DEPLOY_NOMINAL_M and wind <= WIND_LIMIT_MS
    5. fire drogue/pilot chute, then reefing stages 1..4 on the [PKG rec] schedule (cutters)
    6. on touchdown contact (airbag stroke): disable all power rails except logging; state = LANDED

RECOVERY_UPSET:                                     # unrecovered departure | некерований зрив
    on upset detect (attitude or rate beyond limits for T_UPSET [ASSUMED]):
        start gimbal STOW immediately               # completes 0.20 s before pilot chute [PKG rec]
        command deployment within 1.0 s of detection [PKG R-rec-LE-7]
        if altitude_agl < H_DEPLOY_FLOOR_M (413 m): do NOT rely on it; still fire (best effort), log
    same sequence as RECOVERY_PLANNED from step 3
```

## 3. Interlocks with the payload / Блокування з навантаженням

```
payload_request(mode):                 # D7: only power and EMCON bookkeeping
    if state in (PREFLIGHT, ARMED_ON_RAIL, LAUNCH, CLIMB): mode = 0
    if state in (RETURN, RECOVERY_*):                       mode = 0   # PA supply drops on the stow line
    if battery_low:                    mode = min(mode, 1)
    if sdr_tray_temp > T_MAX (see env page) : mode = min(mode, 1)
    if gnss_coexistence_violation:     mode = 0                       # [PKG sys: placed on any emitter]
    set payload power rail to HOTEL_W[mode]; log mode changes

deployment-stow line (hardware, [PKG pay.INTERLOCKS]):
    when asserted: gimbals go to stow AND the power amplifier supply drops (EMCON-0 hard line)
    # не залежить від програмного забезпечення | independent of software
```

### 3.1 Identification gate (fail closed) / Ворота ідентифікації (закриті за замовчуванням)  [OWNER]

```
# Positions below are the package's proposal; each needs the owner's sign-off (handover 2.5, 2.6, 2.7).
# Позиції нижче це пропозиція пакета; кожна потребує підпису власника.
# The airframe holds vouch-verification keys and a picture. It holds NO master key.
# Літак має ключі перевірки поручительств і картину. Головного ключа НЕМАЄ.

beacon_task():                          # runs in every EMCON mode, including 0 [OWNER]
    every ID_BEACON_PERIOD_S * jitter(0.75..1.25):
        transmit signed heartbeat on the three bands (one band per site)
        # both sub-GHz radios key together: receive is blind for ID_BLIND_S
    beacon is NOT shed by the power manager (1.36 W mean at the rail)  [OWNER]

emission_permitted(request):
    if companion_lost or picture_unavailable:           return False   # no mask, no emission; flight continues
    if friendly_in_mask(request):                       return False   # picture says friendly in the beam sector
    if any_vouch_stale (age > ID_VOUCH_MAX_AGE_S):      return False   # stale keeps inhibiting; never expires into permission
    return True

payload_request(mode):
    if mode > 0 and not emission_permitted(mode):  mode = 0            # hardware line EMCON-0 stays the backstop
    # FRIENDLY_GUARD_DEG is set operationally in the mission plan, not computed here (D7)

if no valid picture for longer than ID_MAX_INHIBIT_S [OWNER sets]:  state = RETURN   # a platform that cannot refresh its picture goes home
```

## 4. Power manager / Керування живленням

```
every second:
    P_total  = HOTEL_W[emcon] + P_motor + P_avionics_heaters   # HOTEL_W already includes ID_RAIL_W_MEAN
    E_used  += P_total * dt
    E_left   = E_usable - E_used                      # usable 4935 Wh at full pack | [PKG]
    cold = ambient < threshold:  add heater load      # [PKG env, sys: cold corner 163.4 W EMCON-2]

    wind_factor = f(headwind_estimate)                # the package assumes 10 m/s design headwind
    E_home_req  = E_TO_HOME_WH * HOME_MARGIN * wind_factor   # 333 Wh x 1.4 at station
    if E_left < E_home_req:                 command RETURN
    if E_left < 0.5 * E_home_req:           payload mode 0, climb power lockout
    if min_cell_voltage < CELL_V_MIN:       command RETURN, payload mode 0
    if bus_voltage_sag_event:               shed payload first, then heaters; never the beacon [OWNER]; size for ID_BURST_PEAK_W (7.6 W for 226 ms)
```

## 5. Failsafes / Аварійні дії

```
run_failsafes():
    # (a0) mesh lost, direct link alive | мережа втрачена, прямий канал живий
    if no_signed_hb(link=MAV_LINK_MESH) > MESH_LOSS_TIMEOUT_S and no_signed_hb(link=MAV_LINK_C2) <= MESH_LOSS_TIMEOUT_S:
        router.move_downlink(MAV_LINK_C2)               # telemetry at the C2 rate only; no peer picture | телеметрія лише на швидкості C2; без картини сусідів
        report("MESH_LOST")                             # keep flying the mission | політ за місією триває
    # (a) both links lost | обидва канали втрачені
    # 45 s at CRUISE_TAS_MS 17.90 m/s is 806 m of flight after the last heartbeat (537 m at 30 s) | 45 с при 17.90 м/с це 806 м польоту після останнього серцебиття (537 м при 30 с)
    if no_signed_hb(link=ANY) > BOTH_LOSS_TIMEOUT_S:
        if E_left >= E_home_req:  state = RETURN        # fly home autonomously | додому автономно
        else:                     state = RECOVERY_PLANNED at best reachable field
    # the mesh node is a hotel load of MESH_RAIL_W_MEAN: it is in HOTEL_W, no separate energy term | вузол мережі входить у HOTEL_W
    # (b) GNSS lost | втрата GNSS
    if no_gnss > GNSS_LOSS_TIMEOUT_S:
        dead reckon (drift ~100 m/min); heading to home bearing; cut payload to mode 0;
        limit time: if dr_time * 100 m/min > allowable_error: state = RECOVERY_PLANNED
    # (c) Motor out | двигун відмовив
    if motor_failed:
        glide toward recovery field (glide range ~9.4 km to recovery floor vs home 8 km)  [PKG fcs]
        if cannot reach field: RECOVERY_PLANNED at floor height, upwind
    # (d) Battery | батарея
    if over_temp or cell_fault: payload 0, RETURN
    # (e) Structural or control | конструкція або керування
    if stall or spin or attitude_exceeds: RECOVERY_UPSET
    if airspeed > V_D margin [PKG sd page]: reduce throttle, level wings, RECOVERY_UPSET if no response
    # (f) Icing | обмерзання
    if icing_detected: descend out of icing, payload 0, RETURN   # [PKG env: icing at lower station]
    # (g) Geofence | геозона
    if breach: RETURN (or RECOVERY_PLANNED if outside recovery reach)
```

## 6. Control law outline / Контур керування

```
# The package analyses, but does not implement, this law. Re-tune for the flight controller.
# Пакет аналізує цей закон, але не реалізує його. Налаштуйте під політний контролер.

pitch:   inner rate loop (K_q), outer attitude loop, scheduled gain x0.902 [PKG fcs: structural criterion]
roll:    inner rate loop (K_p), crossover target about 4.0 rad/s, allowed band 1.00..6.07 rad/s [PKG sys/fcs]
yaw:     damper + turn coordination
speed:   airspeed hold with energy compensation
notch:   wing bending notch at 6.99 Hz, tail heave notch at 5.39 Hz (boom-side set mass moves it by -0.047 Hz, inside the half-band) [PKG fcs]    # structural modes

rule: the roll-rate crossover must stay inside the band; if the loop gain drops by more than about 1.5 percent
      the crossover can vanish [PKG sys: loop gain is flat], so log gain checks on the bench.
правило: частота зрізу по крену має лишатися в смузі; зменшення підсилення більш ніж на ≈1,5 % може прибрати зріз.
```

## 7. Mapping to ArduPilot (for the builder) / Відповідність ArduPilot (для виробника)

| Pseudo code | Starting point in ArduPlane | Note |
|---|---|---|
| Mode machine | AUTO mission, NAV_LOITER_TO_ALT, RTL, QRTL not used | Custom state needs Lua scripting or a companion computer |
| Catapult launch | `TKOFF_*` with `TKOFF_THR_MINACC`, rail detect | Tune on the rail test; motor off until detect |
| Parachute | `CHUTE_ENABLED`, `CHUTE_ALT_MIN`, `CHUTE_DELAY_MS` | Set min alt from [PKG] 413 m for upset deployment; reefing stages need a custom relay or Lua sequence |
| Gimbal stow | relay or servo function triggered before `CHUTE` | Hardware interlock stays independent |
| Failsafes | `FS_SHORT_ACTN`, `FS_LONG_ACTN`, `BATT_LOW_*`, `BATT_CRT_*`, `FENCE_*` | Values: builder to define |
| Dead reckoning | EKF3 with airspeed and compass; `AHRS_OPTIONS` | Test GNSS-denied behavior in SITL |
| Notches | `INS_HNTCH_*` harmonic notch, `RLL_RATE_*`, `PTCH_RATE_*` | The package notch frequencies are structural-mode targets, not motor harmonics |
| EMCON | Lua or companion command to payload power rail | Payload logic is outside the package |
| Mesh and MAVLink 2 | `SERIAL<n>_PROTOCOL 2`, `SERIAL<n>_BAUD 921`, `SYSID_THISMAV`, `MAV_GCS_SYSID`, `FS_GCS_ENABL`; the SDR core runs a MAVLink router (for example mavlink-router) with the rules on the msh page; signing through `SETUP_SIGNING` | Owner toolkit section F; check where your firmware version stores the signing key (the encyclopedia says volatile RAM) |

All ArduPlane parameter names and defaults must be checked against the version you run. / Усі назви й типові значення параметрів ArduPlane слід перевірити за вашою версією.

## 8. What to validate first / Що перевірити першим

1. Rail detect and launch abort in SITL with the launcher's acceleration profile.
2. Recovery sequence timing on the bench: stow, cut, drogue, reefing stages, with dummy cutters.
3. Failsafe tree: each branch in SITL, then on the bench with the real power rails.
4. Energy-to-home estimator against logged flights; adjust `wind_factor`.
5. Roll-loop gain margin on the real aircraft (ground resonance test, then flight).
6. Fail-closed gate (3.1) in SITL: drop the companion, stale a vouch, confirm an emission request goes to mode 0 and the aircraft keeps flying.
7. Mesh bench: two nodes, signed MAVLink end to end on link 0, pull the mesh and watch the router move the downlink to link 1, then pull both and watch the long failsafe. Then the Fischer 26E on the same carrier: peer positions arrive as ADSB_VEHICLE and no peer command is forwarded. Node case temperature on the real bay (R-MSH-8, 9, 10).
8. Identification bench soak: the 433 MHz module is the hot-margin and cold-margin item (R-IDN-6 open; R-IDN-7 met on paper with the booked heaters).

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
