# BRIEF — module `idn` : fleet identification set (LAYER 3; imports `pd` and the parent's `loft` and `flutter`; `env` lazily for the temperature figures)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Scope
The physical, electrical and thermal booking of the identification set every Fischer 26 family aircraft carries
(the SWEUKR IFF beacon) and, on the 26E-LE, the receive side that consumes the friendly picture.
D7 stays in force: no pattern, isolation, link budget, reach or direction figure. Spacing is in
metres and wavelengths. Whether the bands disturb the aircraft's own C2 link is a bench question.

## 2. Content
* Hardware: ESP32-C3 host (2.4 GHz hop, signing), E22-400T30S (433 MHz class), E22-900T30S
  (868/915 MHz class), three whips, three 12 V to 5 V converters, pigtails, brackets, grommets.
  Module masses CITED from the vendor pages (5.7 g and 5.8 g); every other mass ASSUMED.
* One shared set: each radio is a transceiver, so the same three radios beacon and receive. A
  separate receive-only set is computed (`SEPARATE_RX_DELTA_KG`, 119 g) and not adopted.
* Placement: three sites, one band each (forward crown at x 1.15 m, starboard boom top, port boom top), on a carbon
  airframe (whips through dielectric grommets). The 433 MHz module sits in the main bay (the nose bay's
  hot-day air in `env` is above the E22 class limit) with a coax to the forward-crown whip. Clearances to the
  pylons (mast swept), the dorsal dome and between sites are tabulated against ASSUMED rules.
* Harness: seven runs from the placement table (AWG formula, copper constants, route factor 1.20,
  slack 0.10 m per end); wire drop at the burst peak on every 12 V feed.
* Load: the Semtech time-on-air formula reproduces the IFF package's 226.3 ms (SF9/125 kHz, 30 B);
  period 2 s; mean 1.36 W at the 12 V rail, burst peak 7.6 W for 226 ms with both sub-GHz radios keyed
  together; per EMCON mode (beacon ON in every mode, owner decision flagged); receive-blind window.
* Heat: per site, mean and per burst; hot bound (still air) and cold bound (bracket-coupled);
  hot-day and cold air from `env`. Hot margin OPEN (bench soak), cold margin MET with booked 0.5 W heaters on the two E22 units (26ELE-786).
* Tail: the boom-side mass moves the tail heave mode by -0.88 % (-0.047 Hz), a bound inside the
  notch half-band.
* BOM rows 26ELE-781 to 785 (USD in, `mfg` converts at its own rate) and 1.25 h of installation.
* The 2026-10-06 handover register for this package's items.

## 3. Requirements issued
R-IDN-1 booked; R-IDN-2 one band per site (MET); R-IDN-3 clearance to pylons and dome (MET); R-IDN-4
site separation (MET); R-IDN-5 feed drop (MET); R-IDN-6 hot margin (OPEN, bench soak); R-IDN-7 cold
margin (MET with the booked heaters); R-IDN-8 whip clear of the riser and bridle line (MET, geometry);
R-IDN-9 clearance to the platform's own C2 and GNSS antennas (MET, geometry); R-IDN-10 tail mode (MET).

## 4. Consumers
`mass` (avionics row parts, owner `idn`), `sys` (load row `id`, waterfall and closure), `mfg` (BOM
lines, labour), `audit_crosscheck.py` (X-36, X-37). `sys` imports `idn` directly; `idn` imports
only layer 0, layer 1 and, lazily, `env`.

## 5. Not covered
Antenna patterns, isolation, interference with the C2 link, range; E22 receive current and
temperature limits (class figures); the IFF firmware (never compiled with a real ESP-IDF); the
canopy-line snag check.
