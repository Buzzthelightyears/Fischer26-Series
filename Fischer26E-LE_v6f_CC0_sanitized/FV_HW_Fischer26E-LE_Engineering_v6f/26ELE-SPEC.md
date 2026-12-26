# FISCHER 26E-LE — PACKAGE SPECIFICATION (revision 1, 2026-10-03)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The Fischer 26E-LE is a derivative of the Fischer 26E: the same battery-electric,
catapult-launched, parachute-recovered twin-boom pusher, with the cooled-MWIR turret
and the Starlink terminal removed and an RF communications payload fitted — two
wing-mounted antenna gimbals, a dorsal antenna (the DOM), and an SDR unit in the
former turret well — loitering at **1,000 m AGL**, 3–5 km behind the FLOT.

This package is an **executable design package** in the Fischer 26 family convention
(26-M, 26E): every number in every document is either a cited input named on the same
line or the output of a file in this directory that you can run. Pure Python 3
standard library, deterministic, Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.

## 1. The parent is frozen; the derivative imports it

`fischer26e_engineering_3.zip` (revision 3, frozen 2026-09-29) is vendored here as
the seventeen `fischer26e_*.py` modules and their `gen_26e_*_page.py` generators,
pinned by `FROZEN-26E-MANIFEST.txt` (SHA-256). **Nothing in the parent is edited.**
`sha256sum -c FROZEN-26E-MANIFEST.txt` is the first gate of every build and
`test_26ele.py` fails if any parent file changes. The parent's own documents and
harness are kept under `parent/` for reference; they are not built here.

The derivative is three layers on top of the parent:

| Layer | Files | What it holds |
|---|---|---|
| 0 | `fischer26e_*.py` (frozen) | the 26E — the frame, its physics functions, its layer-3 build-ups |
| 1 | `fischer26ele_pd.py` | the payload swap, the hotel per EMCON mode, W&B and the balance closure (R-LE-CG), the mission at 1,000 m AGL, launch, fleet, DELTA AGAINST THE 26E |
| 2 | `fischer26ele_sd.py` | V-n at the EW fit, the frozen wing against its loads, the changed/added joints, trim with CD_TRIM_CRUISE, control, recovery with no proud ball, aeroelastic requirements, R-SD-LE-1..12 |
| 3 | `fischer26ele_<tag>.py`, one per discipline | the 26E's layer-3 module **called at the 26E-LE's numbers**, plus the parts the swap adds |

Every derivative module imports what it needs (`import fischer26e_pd as pd26e`,
`import fischer26e_<tag> as <tag>26e`, `import fischer26ele_pd as pd`,
`import fischer26ele_sd as sd`) and **never retypes a parent or layer-1/2 number**.

## 2. The aircraft layers 1–2 closed (frozen for layer 3)

**This table is the layer-1 statement (4 forward strings) and is superseded.** The composed
statement (`fischer26ele_mass.py`, 3 forward strings; owner ruling 2026-10-06, STRINGS_RULE
'station-time floor first', with the ceiling-count fallback of 2026-10-07) governs: MTOW 62.688 kg,
12S21P, 4,935 Wh usable, 3.35 h on station booked on the racetrack hold (3.346 h; 3.376 h in level flight, hotel 158.1 W;
266 s under the 3.42 h floor — revision 6, `26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`; R-mass-LE-5 and R-mass-LE-9 NOT MET), aft static margin 0.140 MAC, launcher margin +0.123 kg,
`loft`'s 20 mm keel shift. R-mass-LE-4 (26E mass match) is NOT MET as an owner-accepted deviation
(+1.116 kg over the 26E's 61.573 kg). The mass-matched 1-string option (12S19P, 60.751 kg, 3.210 h,
754 s short of the floor) is the rejected alternative. The adjudication is in
`26ELE-CROSS-AUDIT.md`.

Read from `fischer26ele_pd.py` / `fischer26ele_sd.py` at the time of writing; the
modules are the authority, this table is a convenience:

| Quantity | Value | Where |
|---|---|---|
| MTOW, full EW set | 61.41 kg (26E: 61.57) | `pd.MTOW` |
| Pack | 12S22P = 12S18P main module + 4 forward strings in the turret well; 5,170 Wh usable; 18.82 kg | `pd.P_TOTAL`, `pd.E_USABLE_WH`, `pd.NOSE_MODULE` |
| Station | 1,000 m AGL over the 500 m design field = 1,500 m MSL | `pd.STATION_ALT` |
| Cruise | 17.90 m/s TAS (16.63 EAS), 1,057 W at the pack, L/D 16.0 | `pd.V_CRUISE_DESIGN`, `pd.P_CRUISE_W` |
| Hotel | 124.5 W at EMCON-2 NORMAL; 74.2 W silent; 230.2 W surge (60 s) | `pd.HOTEL_W`, `pd.EMCON` |
| On station | 3.92 h (EMCON-2, ISA, clear air); 4.13 h silent | `pd.T_ONSTATION`, `pd.MISSION_SILENT` |
| CG envelope | 23.8–26.2% MAC; aft margin +16.4% on the 42.65% neutral point | `pd.CG_FWD`, `pd.CG_AFT`, `pd.X_NP` |
| Limit load | +4.78 / −2.28 g class (gust-critical at the EW fit; read `sd.N_LIMIT_POS`) | `sd.ENV` |
| V_C / V_D | derived cruise EAS / USAR.335 from the frozen layer | `sd.V_CRUISE`, `sd.V_D` |
| Launch | the 26E's catapult unchanged; corner peak 5.87 g against 6.0 | `pd.LAUNCH_CORNER` |
| Fleet | 5 airframes to hold 3 on station | `pd.FLEET` |

## 3. Design decisions (operator, 2026-10-03)

D1 payload swap (turret + Starlink out, SDR core + cluster in); D2 balance re-closed
with cells, not lead; D3 station 1,000 m AGL; D4 two energy fits published (common
pack / filled), the mass-matched 12S22P adopted; D5 the pod nose is re-used, not
re-lofted; D6 hotel load rebuilt by item and per EMCON phase.

**Owner rulings, 2026-10-06.** D4 is superseded by the composed closure: 3 forward strings
(12S21P), section 2. D7: the aircraft's own C2 datalink is a platform item, not the RF payload
(`sys.C2_LINK` keys renamed; the scope test's allowlist is empty).

**Owner statement, 2026-10-07.** All Fischer 26 family aircraft talk through a Silvus StreamCaster
MANET (the owner's Fischer 26 technical documentation, Fischer Ventures EOOD). The new layer-3 module `msh` books the node
(452.2 g set, 17.4 W mean at the 12 V rail, two whips on the boom tops), its heat and the MAVLink 2
interface (page F.LE-MSH, requirements R-MSH-1 to 12, audit checks X-38 and X-39). D7 holds: no
range, link budget or antenna figure is computed.

**Package decision, 2026-10-07 (confirmed by the owner).** The node moves the station-time count to
4 strings (63.657 kg, 3.456 h), which breaks the launcher ceiling by 0.845 kg, so the 2026-10-06
rule 'station-time floor first' cannot be met. Its old fallback went straight to the mass match
(1 string, 3.210 h, 754 s short), a cliff. The fallback is now the most strings the launcher accepts
(`mass.CEIL_RULE_APPLIES`), which is again 3. Station time with trim is then 3.376 h, 157 s under
the floor. The owner confirmed the fallback; R-mass-LE-5 and R-mass-LE-9 stay NOT MET, an accepted
deviation. The alternatives (raise the ceiling by 0.85 kg or take mass out elsewhere to hold the
floor at 4 strings; cut the node's draw; relax the floor) are not taken.

**D7 — the scope rule (this revision).** The RF payload is integrated as a
**physical subsystem only**: mass, electrical power per operating mode, heat,
mounting, cabling, coexistence with the aircraft's own GNSS and command link, and
hardware safety interlocks. The aircraft is sized around it. Its radiating
performance (gain, EIRP, J/S, DF baseline, link ranges as a payload), any automated
pointing or tracking, and its employment are the integrator's. Page figures for them
are **cited, never re-derived**. See `26ELE-NOT-IN-SCOPE.md`.

## 4. The module map

| Tag | Module | Closes | Replaces / parent |
|---|---|---|---|
| `pay` | `fischer26ele_pay.py` | the payload as a subsystem: mass build-up row by row (replaces layer 1's ASSUMED SDR core, closure panel, harness delta), power and heat per EMCON mode, mounting interfaces, cabling, coexistence, interlocks | **replaces `ew`** (which layers 1–2 name in prose; `ew` is not built and will not be) — parent `isr` is its structural analogue |
| `prop` | `fischer26ele_prop.py` | the 26E's BEMT/motor map at the 26E-LE's cruise, climb and launch points | `fischer26e_prop` |
| `install` | `fischer26ele_install.py` | SDR core cooling at +50 °C, the forward module as a structure, the nose bus, the frozen pusher installation re-checked | `fischer26e_install` |
| `dyn` | `fischer26ele_dyn.py` | inertia with the swap, modes at the new cruise and CG, gimbal slew as a disturbance, actuation | `fischer26e_dyn` |
| `flutter` | `fischer26ele_flutter.py` | the frozen wing and tail at the new V_D, nose-mass change, fatigue with the forward tray | `fischer26e_flutter` |
| `lam` | `fischer26ele_lam.py` | the delta laminates: closure panel, forward tray, pylon fuse, DOM doubler; the frozen laminates checked at the new loads | `fischer26e_lam` |
| `loft` | `fischer26ele_loft.py` | the turret well closed and faired, the forward module packed, the SDR tray, the new ground line; geometry outputs | `fischer26e_loft` |
| `sys` | `fischer26ele_sys.py` | electrical load by phase and EMCON mode (including the mesh node's draw), the nose bus, the aircraft's own C2 link, FHA, requirements matrix | `fischer26e_sys` |
| `env` | `fischer26ele_env.py` | the cold corner at 1,000 m AGL, layer 1's 22P pack's heater energy, the SDR/PA at +50 °C, icing at the lower station | `fischer26e_env` |
| `rec` | `fischer26ele_rec.py` | canopy, reefing, airbag and ground line at the EW-fit mass with no proud ball; the gimbal stow rule | `fischer26e_rec` |
| `ops` | `fischer26ele_ops.py` | the 26E's launcher at the EW-fit mass, stand-off geometry, the three-up rotation, charging the pack, hazards; reads the composed station time and 21P pack from `mass` | `fischer26e_ops` |
| `sig` | `fischer26ele_sig.py` | passive signatures of the EW fit (RCS without turret/plate; IR with the PA; acoustic at the lower station). RF emission is NOT modelled (D7) | `fischer26e_sig` |
| `fcs` | `fischer26ele_fcs.py` (wave 2) | margins at the new plants, the notch, gimbal slew as a disturbance, reversion at 1,000 m | `fischer26e_fcs` |
| `mass` | `fischer26ele_mass.py` (wave 2) | the composed statement with every layer-3 build-up, CG through the fits, mission re-run, growth gates | `fischer26e_mass` |
| `mfg` | `fischer26ele_mfg.py` (wave 2, expanded) | common-part list against the 26E drawing tree, delta tree, three-tier BOM with supplier part numbers, tooling reuse/new, operations with hours, ATP with a number on every line, HANDOVER | `fischer26e_mfg` |
| `stab` | `fischer26ele_stab.py` (wave 2) | airframe side of the gimbal mounting base: pylon stiffness chain (Kirchhoff plate FE of the adapter plate and wing pad) and pod-on-base first mode against the wing band, the stiffened-laminate variant that meets the separation rule (adapter plate and wing pad plies, mass and cost), turbulence-driven rates and accelerations at the pad (MIL-F-8785C Fig. 7 sigma at 1,000 m AGL), the propeller-order clearance of the base mode, the base-motion spec table (`out/26ele_base_motion_spec.csv`); `mass` and `mfg` carry its added plies (`stab.DM_ADOPTED`). Pointing and the gimbal loop stay the integrator's (D7) | none (new in the 26E-LE) |
| `idn` | `fischer26ele_idn.py` (layer 3, imports layers 0 and 1 and the parent loft and flutter, `env` lazily) | the fleet identification set: bottom-up mass (179.7 g), harness runs, LoRa time on air, 1.36 W mean and 7.6 W burst at the 12 V rail, heat per site with hot and cold bounds, placement and clearances, tail-mode shift, BOM rows 26ELE-781 to 785, the 2026-10-06 handover register; D7 holds | (none: new in the family) |
| `msh` | `fischer26ele_msh.py` (layer 3, imports layers 0 and 1 and parent modules, `idn` and `env` lazily; page generator `gen_26ele_msh_page.py`, page F.LE-MSH) | the Silvus StreamCaster class mesh node every Fischer 26 family aircraft flies: part-by-part mass (node 258 g standard single-band SC4400E, mount, two whips, four harness runs; 452.2 g set), whip placement on the boom tops by wavelength rules, power at the 12 V rail (8 W floor, 17.4 W booked mean, 26.7 W ceiling), case temperature on the hot, soak and cold corners, the MAVLink 2 interface (signed stream 16.4 kbit/s, link ids, system and component ids, loss timeouts), requirements R-MSH-1 to 12, BOM rows 26ELE-787 to 789; node variant ruled (R-MSH-11 MET; the purchase order names the SKU and Silvus confirms), requirements 2 BOOKED, 8 MET, 2 OPEN (R-MSH-8 and R-MSH-9, bench); cold start by ground pre-warm (R-MSH-10 BOOKED); reference router code in `toolkit/mesh_router_ref.py`, outside the build; D7 holds: no range, link budget or antenna figure | (none: new in the family) |

`isr` has no derivative: the turret is gone. `ew` is not built (D7). Eighteen layer-3 modules are built (`pay`, `prop`, `install`, `dyn`, `flutter`, `lam`, `loft`, `sys`, `env`, `rec`, `ops`, `sig`, `fcs`, `mass`, `mfg`, `stab`, `idn`, `msh`).

## 5. House rules (the 26E's, plus three)

1–11 are `LAYER3-SPEC.md`'s. In addition:

12. **Reuse by call.** Every physics function is the 26E's, imported and called at
    the 26E-LE's state. A derivative module re-implements only what the parent does
    not parameterise, using the parent's own helpers, and records each such case as
    a `PARENT-API FINDING` (file, function, what it binds).
13. **DELTA AGAINST THE 26E.** Every module prints a table of its headline
    quantities, 26E (live, imported) beside 26E-LE, with the cause, and exports it
    as `DELTA_ROWS`.
14. **Payload performance and employment are out of scope.** No module computes
    antenna gain, pattern, EIRP, J/S, jamming or DF range, DF baseline accuracy,
    pointing or tracking law, or any employment figure. Where a page states one,
    it is cited with its ledger key. `test_26ele.py` greps for the forbidden
    computations.

## 6. The gates

| Gate | Command | Pass |
|---|---|---|
| Manifest | `sha256sum -c FROZEN-26E-MANIFEST.txt` | 17 OK |
| Build | `python3 build_all.py` | exit 0, every `selfcheck()` PASS, every page written |
| Tests | `python3 test_26ele.py` | OK, exit 0 (includes the manifest and the scope grep) |
| Claims | `python3 provable_claims.py --check` | every claim verified |
| Audit | `python3 audit_crosscheck.py` | live contradiction count printed; adjudications in `26ELE-CROSS-AUDIT.md` |

## 7. Deliverables of this revision

`26ELE-DESIGN-REPORT.md`, `26ELE-COMPLETION-STATUS.md`, `26ELE-CROSS-AUDIT.md`,
`26ELE-BUILD-STATE.md`, `README.md`, `26ELE-MANUFACTURER-HANDOVER.md`,
`26ELE-NOT-IN-SCOPE.md`, this file, `LAYER3-SPEC.md`, `briefs/`.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
