#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — THE FLIGHT-TEST PLAN: BUILD-UP FROM THE BENCH TO THE 24 h OVERWATCH, LAYER 3 (`ftp`)
====================================================================================================

Port of the 26E's revision-8 `fischer26e_ftp.py` (HANDOVER 2026-11-02: the phase list is
class A in structure; every acceptance number re-derives from THIS package's modules).
The package names some sixty 26E-LE requirements whose only honest answer is a test, and
it names them one module at a time. This file orders them: what must be proven on the
ground before the first rail shot, what the first flights may and may not do, how the
envelope opens, and what each phase costs in flights, hours and packs. Every speed,
height, duration and energy is imported from the module that owns it; the number of
flights per phase is ASSUMED and labelled.

WHAT THIS IS
------------
* 1. Ground gates: the bench and rig tests that gate the first flight, in dependency
  order, with the requirement each closes — including the cell measurement (`cell`) and
  the payload's physical integration (mass, power, heat, interlocks: not its performance).
* 2. The rail: dummy-mass shots up to the corner, then the aircraft.
* 3. First flights: the reduced envelope, the handset in FBWA inside RC line of sight,
  every landing a parachute landing (the drop test precedes the first flight).
* 4. Envelope expansion: speed to V_Cmax, bank to the limit, the trim test, AUTOTUNE,
  flutter clearance by the GVT-validated model (never flown to V_D).
* 5. Altitude and endurance: the station height in steps, the composed station time.
* 6. Systems in flight: the payload integration in the orbit (mass, power, heat, the mast
  deploy/stow interlock — not RF performance, D7), GNSS-denied and link-denied sorties,
  the wind hold, the cold corner.
* 7. The operational demonstration: 24 h of overwatch with ops's fleet.
* 8. The programme: flights, hours, packs, and the FHA exposure.

WHAT THIS IS NOT
----------------
Not a test-card set and not a safety case: it is the order and the acceptance numbers,
from which the cards are written. Flight counts are planning figures. Nothing about what
the payload radiates is a test here (D7): the EW flight test is the integrator's.

METHOD AND SOURCES
------------------
Speeds from `pd`/`sd`'s ladder, heights from `rec`'s floors, sortie energy from `ops`,
drop count from `sys.drop_tests_for` (the parent's), GVT and flutter from `flutter`,
coupons from `lam`, denial tests from `nav`/`modes`, wind from `wind`, the cell from
`cell`.
"""
import math
import fischer26e_pd as pd26e             # layer 0: the catapult rule, the descent rate, PACK_WH_KG_USABLE
import fischer26e_sys as sys26e           # layer 0: the drop-test count, the canopy rate (ASSUMED there)
import fischer26ele_pd as pd              # layer 1 of THIS package
import fischer26ele_sd as sd              # layer 2 of THIS package
import fischer26ele_sys as sysm           # layer 3: the LE's own catastrophic rate and objective
import fischer26ele_rec as rec            # layer 3: the deployment floors, the sink speed
import fischer26ele_ops as ops            # layer 3: the sortie energy, the fleet, the corner exit
import fischer26ele_flutter as flutter    # layer 3: the flutter margin, the life
import fischer26ele_lam as lam            # layer 3: the coupon count
import fischer26ele_cell as cell          # layer 3: the cell screen and life test
import fischer26ele_nav as nav            # layer 3: the sortie time, the recovery zone
import fischer26ele_wind as wind          # layer 3: the hold wind and bank, the orbit power
import fischer26ele_modes as modes        # layer 3: the RC line of sight, the source-set switch

G0 = pd.G0
MTOW = pd.MTOW
MTOW_COMPOSED = ops.MTOW_COMPOSED
S_PER_H = float(sys26e.S_PER_H)      # 3600, from the frozen parent (hygiene: no literal shadow)
S_PER_MIN = 60.0
LISTING_W = 92


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


def _wrap(text, indent="  ", width=LISTING_W):
    words, line, out = text.split(), indent, []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line.rstrip())
            line = indent + w + " "
        else:
            line += w + " "
    out.append(line.rstrip())
    print("\n".join(out))


# ───────────────────────────────────────────── the ladder every phase is written on
V_STALL_EAS = pd.stall_speed(MTOW_COMPOSED, pd.RHO_SL)
V_MIN_EAS = pd26e.CAT_EXIT_V_FACTOR * V_STALL_EAS
V_CRUISE_EAS = pd.V_CRUISE_EAS
V_CMAX_EAS = sd.V_CMAX
V_D_EAS = sd.V_D
N_LIMIT = sd.N_LIMIT_POS
H_FLOOR = rec.H_MIN_UPSET            # m AGL, below which a deployment is not survivable from an upset
H_DEPLOY = rec.H_DEPLOY_NOM
H_STATION = pd.H_AGL_STATION
ROLL_LIMIT_DEG = math.floor(math.degrees(math.acos(1.0 / (V_CRUISE_EAS / V_MIN_EAS) ** 2)))   # the slow-trim bank rule, restated
FIRST_FLIGHT_V_MAX_EAS = 0.8 * V_CMAX_EAS       # first flights to 80% of V_Cmax — ASSUMED build-up rule
FIRST_FLIGHT_BANK_DEG = 30.0                    # deg — ASSUMED build-up rule
FIRST_FLIGHT_H_M = 2.0 * H_DEPLOY               # m AGL: twice the deployment height, inside RC line of sight — ASSUMED
FIRST_FLIGHT_T_S = 20.0 * S_PER_MIN             # s — ASSUMED
RC_LOS_M = modes.RC_LOS_RANGE_M
ALT_STEPS_M = tuple(sorted({FIRST_FLIGHT_H_M, round((FIRST_FLIGHT_H_M + H_STATION) / 2.0, -1), H_STATION}))   # rising to the 1,000 m AGL station (fewer steps than the 26E's 3,200 m)
E_SORTIE_WH = ops.E_SORTIE_WH
N_DROPS = sys26e.drop_tests_for(sys26e.P_CHUTE_FAIL)                 # failure-free drops for the ASSUMED canopy rate at 90% (parent sys)
N_DROPS_QUAL = sys26e.drop_tests_for(sys26e.P_CHUTE_FAIL_QUAL)
N_DROPS_FIRST_FLIGHT = 10                        # function drops (full sequence, reefing, airbag) that gate the FIRST flight — ASSUMED
N_COUPONS = lam.N_COUPONS_TOTAL                  # the 26E's coupons reused plus the LE's delta (lam)
FLUTTER_SPEED_FACTOR = flutter.FLUTTER_SPEED_FACTOR
V_FLUT_REQ_EAS = FLUTTER_SPEED_FACTOR * V_D_EAS
FLUTTER_FLOWN_MAX_EAS = V_CMAX_EAS              # the fastest the programme flies: V_D is cleared by analysis on the GVT model
T_STATION_FLOWN_H = ops.T_STATION_COMPOSED_H


def flight_energy(t_s, v_eas=V_CRUISE_EAS, h_agl=FIRST_FLIGHT_H_M):
    """Wh for a short test flight: climb to h_agl at the design climb rate, then t_s at level-flight power at
    v_eas near the field, then the glide. The design field's density."""
    rho = pd.isa(pd.FIELD_ELEV_DESIGN)[0]
    v_tas = v_eas / math.sqrt(rho / pd.RHO_SL)
    P_level = pd.power_required_level(MTOW_COMPOSED, v_tas, rho, pd.MU_ST)[0]
    E_climb = pd.MISSION["E_climb"] * h_agl / pd.H_AGL_STATION
    return E_climb + P_level * t_s / S_PER_H + pd.HOTEL_W * (h_agl / max(pd26e.DESCENT_RATE, 0.1)) / S_PER_H


# ───────────────────────────────────────────── the phases
# (phase, gate / entry, what is done, acceptance, closes, flights ASSUMED, hours per flight)
PHASES = [
    ("G1 materials", "none", f"cut and test the {N_COUPONS} coupons of lam's programme (the 26E's reused plus the LE delta); "
     "weigh a laid-up pylon and the closure panel", "allowables at or above lam's; delta-part mass within 5% of mass's rows",
     "R-LAM-LE, mass", 0, 0.0),
    ("G2 energy", "none", f"the cell measurement (cell): the {cell.N_CELLS_SAMPLE}-cell screen (C1-C7, C9-C11) and a 12S{pd.PACK['P']}P "
     "composed pack through the pack ATP and a nail test",
     f"usable Wh/kg at or above pd's {pd26e.PACK_WH_KG_USABLE:.0f}; C3 >= {cell.E_PROFILE_WH_CELL:.2f} Wh/cell; no propagation",
     "R-CELL-LE-1/2, sys/ops hazards", 0, 0.0),
    ("G3 propulsion", "G2", "motor and ESC on a dyno at the hot-field climb point; whirl rig for the folding prop",
     "winding below its limit; prop balanced", "install, prop", 0, 0.0),
    ("G4 structure", "G1", "static test of the wing to limit and ultimate at the composed mass; the pylon and DOM mounts; "
     "the closure panel; the shoe to the corner peak", f"no failure below {sd.SF_ULT:.1f} x limit at n {N_LIMIT:.2f}",
     "R-SD-LE, lam", 0, 0.0),
    ("G5 GVT", "G4", "ground vibration test of the full aircraft, the seven masts and the DOM fitted",
     "wing and pylon-base modes inside flutter's bands; notch centres re-pinned", "flutter, R-SD-LE-12", 0, 0.0),
    ("G6 recovery", "none", f"{N_DROPS_FIRST_FLIGHT} function drops at the composed mass (rec's reefing, the airbag, the stowed masts "
     f"clearing the belly) gate the first flight; the reliability demonstration of {N_DROPS} failure-free drops "
     f"(sys's {sys26e.P_CHUTE_FAIL:.0e} at 90%) continues through F1-F4, {N_DROPS_QUAL} for the qualified rate",
     f"opening load below {N_LIMIT:.2f} g; touchdown below {rec.V_SINK:.1f} m/s; no mast or bag strike", "R-REC-LE", 0, 0.0),
    ("G7 environment", "none", "bay, nose module and pack in the chamber at -40 C with the film heaters; the SDR core's "
     "ground soak at +50 C (install)", "parts above their floors after the warm-up; the SDR core's hot ground case resolved",
     "R-ENV-LE, install", 0, 0.0),
    ("G8 avionics and payload integration", "G5", "HIL of the whole state machine and the failsafe matrix; the compass swing at "
     "cruise current with the masts fitted; the C2 range on the ground; the GNSS CRPA on the jammer bench; the mesh node's "
     "MAVLink; the mast deploy/stow interlock",
     "modes' matrix; the compass swing inside tolerance; the stow interlock holds the canopy", "R-MODES-LE-1/2/3, R-NAV-LE-6, msh", 0, 0.0),
    ("R1 rail", "G4", f"dummy-mass shots from a low pressure up to the corner ({ops.V_EXIT_CORNER:.1f} m/s); then the aircraft "
     "restrained; then the aircraft free with the motor off and the canopy armed", f"exit speed within 3%, peak below {pd26e.CAT_G_MAX:.0f} g on the carriage",
     "ops, R-SD-LE", 6, 0.0),
    ("F1 first flights", "G2, G3, G5, G6, G7, G8, R1", f"FBWA on the handset inside {RC_LOS_M/1e3:.0f} km, {FIRST_FLIGHT_H_M:.0f} m AGL, "
     f"{V_MIN_EAS:.1f}-{FIRST_FLIGHT_V_MAX_EAS:.1f} m/s EAS, bank <= {FIRST_FLIGHT_BANK_DEG:.0f} deg, {FIRST_FLIGHT_T_S/S_PER_MIN:.0f} min, "
     "canopy at the field (every landing is a canopy landing)", "trim and control response as dyn/fcs predict; the canopy sequence as rec",
     "sd (trim, first look), modes", 4, FIRST_FLIGHT_T_S / S_PER_H),
    ("F2 envelope", "F1", f"speed to V_Cmax {V_CMAX_EAS:.1f} m/s EAS, bank to {ROLL_LIMIT_DEG:.0f} deg, the power-on/off trim step, "
     "AUTOTUNE, stall approach at altitude, the climb gradient", f"trim step inside sd's band; "
     f"no flutter sign to {FLUTTER_FLOWN_MAX_EAS:.1f} m/s EAS (V_D {V_D_EAS:.1f} cleared on the GVT model to {V_FLUT_REQ_EAS:.1f})",
     "sd, flutter", 8, 0.5),
    ("F3 autonomy", "F2", "AUTO from the rail: NAV_TAKEOFF, the climb loiter with the masts deploying, a short station, the glide, "
     "the rally loiter, the mast stow and the Lua release; the time ceiling exercised once",
     "glide-down and the rally loiter as nav; the masts stow before release; release inside 1.5 loiter radii", "R-NAV-LE-5, R-MODES-LE-1", 6, 0.75),
    ("F4 altitude", "F3", "the station height in steps " + ", ".join(f"{h:.0f}" for h in ALT_STEPS_M) + " m AGL; airspeed "
     "calibration at each; the payload's mass, power and heat in the orbit (not its RF, D7)", "climb time and station power within 5% of ops/pd",
     "R-PD-VC, install", 4, 1.0),
    ("F5 endurance", "F4", f"the design sortie: {T_STATION_FLOWN_H:.2f} h on station (the composed figure) at EMCON-2, at ISA",
     f"on station >= {T_STATION_FLOWN_H:.2f} h (NOT the {pd.T_ONSTATION_F7LE:.2f} h page floor, R-mass-LE-5), landing with "
     f">= {pd.RESERVE_FRAC:.0%} of usable", "the composed requirement; R-CELL-LE-3", 3, nav.T_SORTIE_S / S_PER_H),
    ("F6 denial", "F3", f"GNSS cut on the switch at the station ({modes.RC_OPTION['gps_disable']}), then the link cut: the mission "
     f"continues, the release at the rally inside the zone of section 6; WITHOUT the fit's camera the zone is "
     f"{nav.ZONE_R_DR_SORTIE_M/1e3:.1f} km (dead reckoning), WITH it {nav.ZONE_R_VIO_M/1e3:.2f} km (VIO)",
     "release inside the chain's zone; the mission continued through the outage", "R-NAV-LE-1/5, R-MODES-LE-2", 4, nav.T_SORTIE_S / S_PER_H),
    ("F7 systems", "F4", "the payload's physical integration under load: the SDR core's cooling at the station, the harness, the "
     "interlocks, the mesh node's link; the C2 range over a ground mast", "install/sys acceptance; the RF performance is the integrator's (D7)",
     "install, sys, msh", 4, 1.0),
    ("F8 wind", "F4", f"a ground-fixed orbit in a measured {wind.W_HOLD_CRUISE:.0f} m/s or more at the station height",
     f"track error <= 1 orbit radius, bank <= {wind.BANK_HOLD_MAX_DEG:.0f} deg, power within 5% of {wind.P_ORBIT_CALM_W:.0f} W", "R-WIND-LE-3", 2, 1.0),
    ("F9 cold", "F5, G7", "the arctic corner: a -40 C ground soak and a station at the -40 C air", f"station >= {T_STATION_FLOWN_H:.2f} h with the heaters",
     "env, R-CELL-LE-3 (cold)", 2, nav.T_SORTIE_S / S_PER_H),
    ("O1 overwatch", "F5, F6, F7", f"24 h of continuous station with ops's fleet of {ops.N_AC_FLEET} aircraft and {ops.N_PACKS} pack sets",
     "no gap longer than the handover; the sortie rate as ops", "ops, R-WIND-LE-4", int(math.ceil(ops.SORTIES_PER_DAY)), nav.T_SORTIE_S / S_PER_H),
]

N_FLIGHTS = sum(p[5] for p in PHASES)
HOURS = sum(p[5] * p[6] for p in PHASES)
E_PROGRAMME_WH = sum(p[5] * (E_SORTIE_WH if p[6] >= 1.0 else flight_energy(p[6] * S_PER_H)) for p in PHASES)
N_CANOPY_LANDINGS = sum(p[5] for p in PHASES if p[0].startswith(("F", "O")))
N_PACK_CYCLES = E_PROGRAMME_WH / E_SORTIE_WH
LAMBDA_CAT = sysm.LAMBDA_CAT_LE                   # the LE's own catastrophic rate (its FHA, with the single link and the payload)
HOURS_TO_SEE_ONE = 1.0 / LAMBDA_CAT               # FH at which one catastrophic event is expected at the LE's rate
P_LOSS_PROGRAMME = 1.0 - math.exp(-LAMBDA_CAT * HOURS)
OBJ_CAT = sysm.OBJ_CAT_LE


REQUIREMENTS = [
    ("R-FTP-LE-1", "programme", "No first flight before G2, G3, G5, G6, G7, G8 and R1 are closed: the drop test precedes the "
                                "first flight because the first landing is a canopy landing, and the mast-stow interlock (G8) "
                                "gates it because a mast out fouls the canopy."),
    ("R-FTP-LE-2", "programme", f"First flights inside the reduced envelope: {V_MIN_EAS:.1f}-{FIRST_FLIGHT_V_MAX_EAS:.1f} m/s EAS, "
                                f"bank <= {FIRST_FLIGHT_BANK_DEG:.0f} deg, {FIRST_FLIGHT_H_M:.0f} m AGL, inside {RC_LOS_M/1e3:.0f} km, "
                                "on the flight-test parameter overlay with the handset (modes R-MODES-LE-6)."),
    ("R-FTP-LE-3", "programme", f"V_D ({V_D_EAS:.1f} m/s EAS) is never flown: flutter is cleared to {V_FLUT_REQ_EAS:.1f} m/s on the "
                                f"GVT-validated model and the programme stops at V_Cmax {FLUTTER_FLOWN_MAX_EAS:.1f} m/s."),
    ("R-FTP-LE-4", "programme", f"The programme as planned is {N_FLIGHTS} flights, {HOURS:.0f} h and {N_CANOPY_LANDINGS} canopy landings "
                                f"(ASSUMED counts): at the LE's catastrophic rate of {LAMBDA_CAT:.1e}/FH the chance of losing an "
                                f"aircraft during it is {P_LOSS_PROGRAMME:.0%}; plan the airframes accordingly."),
    ("R-FTP-LE-5", "programme", "Every acceptance number above is the owning module's; when a test moves a number, the module is "
                                "re-pinned and the gates re-run before the next phase. F5 proves the COMPOSED station time, not the "
                                "page floor the aircraft does not meet (R-mass-LE-5)."),
    ("R-FTP-LE-6", "integrator", "The EW payload's flight test (what it receives, radiates, locates) is the integrator's and is not "
                                 "a phase here (D7); F4 and F7 prove only its mass, power, heat and integration."),
]

ASSUMPTIONS = [
    (f"flights per phase ({N_FLIGHTS} total)", "planning figures"),
    (f"FIRST_FLIGHT_V_MAX_EAS 0.8 V_Cmax, FIRST_FLIGHT_BANK_DEG {FIRST_FLIGHT_BANK_DEG:.0f}, FIRST_FLIGHT_H_M {FIRST_FLIGHT_H_M:.0f} m, {FIRST_FLIGHT_T_S/S_PER_MIN:.0f} min",
     "the reduced envelope of the first flights"),
    ("ALT_STEPS_M", "the altitude build-up steps to the 1,000 m AGL station (fewer than the 26E's 3,200 m)"),
    (f"N_DROPS_FIRST_FLIGHT {N_DROPS_FIRST_FLIGHT}", "function drops that gate the first flight; the reliability demonstration is the parent sys's count"),
    ("flight_energy()", "short-flight energy from the design climb and the level-flight polar at the field, composed mass"),
]


def report():
    _hdr("0. SUMMARY — the order of the tests")
    _wrap(f"Eight ground gates, one rail campaign and nine flight phases take the 26E-LE from the bench to a 24 h "
          f"overwatch: {N_FLIGHTS} flights and {HOURS:.0f} flight hours as planned (counts ASSUMED), {N_CANOPY_LANDINGS} of "
          f"them canopy landings, which is why {N_DROPS_FIRST_FLIGHT} function drops come before the first flight and the "
          f"{N_DROPS}-drop reliability demonstration runs alongside the early phases. G2 is the cell measurement (cell) and "
          f"G8 adds the payload's physical integration and the mast-stow interlock to the 26E's avionics gate. The programme "
          f"draws about {E_PROGRAMME_WH/1e3:.0f} kWh ({N_PACK_CYCLES:.0f} sortie-equivalents of pack energy). At the LE's "
          f"catastrophic rate of {LAMBDA_CAT:.1e}/FH one event is expected every {HOURS_TO_SEE_ONE:.0f} FH, so the chance of "
          f"losing an aircraft during the {HOURS:.0f} h is {P_LOSS_PROGRAMME:.0%}: the plan needs more than one airframe. V_D "
          f"is never flown; the fastest point is V_Cmax {FLUTTER_FLOWN_MAX_EAS:.1f} m/s EAS, with flutter cleared to "
          f"{V_FLUT_REQ_EAS:.1f} m/s on the GVT-validated model. F5 proves the composed {T_STATION_FLOWN_H:.2f} h, not the "
          f"{pd.T_ONSTATION_F7LE:.2f} h page floor the aircraft is under (R-mass-LE-5).")
    _hdr("THE LADDER (EAS, sea level)")
    print(f"  Vs {V_STALL_EAS:.2f}  V_min {V_MIN_EAS:.2f}  cruise {V_CRUISE_EAS:.2f}  first-flight max {FIRST_FLIGHT_V_MAX_EAS:.2f}  "
          f"V_Cmax {V_CMAX_EAS:.2f}  V_D {V_D_EAS:.2f} m/s; n_limit {N_LIMIT:.2f}; bank limit {ROLL_LIMIT_DEG} deg")
    print(f"  heights: deployment floor {H_FLOOR:.0f}, nominal deployment {H_DEPLOY:.0f}, first flights {FIRST_FLIGHT_H_M:.0f}, "
          f"station {H_STATION:.0f} m AGL")
    _hdr("1-7. THE PHASES (gate -> what -> acceptance -> closes; flights ASSUMED)")
    for ph, gate, what, acc, closes, nfl, hpf in PHASES:
        _wrap(f"{ph} [after {gate}] {what}. ACCEPT: {acc}. CLOSES: {closes}."
              + (f" {nfl} flights x {hpf:.2f} h." if nfl else ""))
    _hdr("8. THE PROGRAMME")
    print(f"  {'phase':24s}{'flights':>8s}{'h/flight':>10s}{'hours':>8s}{'Wh':>10s}")
    for ph, _g, _w, _a, _c, nfl, hpf in PHASES:
        if nfl:
            e = nfl * (E_SORTIE_WH if hpf >= 1.0 else flight_energy(hpf * S_PER_H))
            print(f"  {ph:24s}{nfl:8d}{hpf:10.2f}{nfl*hpf:8.1f}{e:10,.0f}")
    print(f"  {'total':24s}{N_FLIGHTS:8d}{'':10s}{HOURS:8.1f}{E_PROGRAMME_WH:10,.0f}")
    _wrap(f"the LE's FHA objective of {OBJ_CAT:.0e}/FH cannot be demonstrated by flying ({1/OBJ_CAT:,.0f} FH for one expected "
          "event); the programme demonstrates the recovery (G6) and the autonomy (F3, F6) and the SORA case carries the rest.")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(V_STALL_EAS < V_MIN_EAS < V_CRUISE_EAS < FIRST_FLIGHT_V_MAX_EAS < V_CMAX_EAS < V_D_EAS < V_FLUT_REQ_EAS, "the ladder is ordered")
    ok(FIRST_FLIGHT_H_M > H_FLOOR and FIRST_FLIGHT_H_M < H_STATION, "first flights above the floor, below the station")
    ok(all(a < b for a, b in zip(ALT_STEPS_M, ALT_STEPS_M[1:])) and ALT_STEPS_M[-1] == H_STATION, "altitude steps rise to the station")
    names = [p[0] for p in PHASES]
    ok(len(names) == len(set(names)), "phase ids unique")
    ok(all(p[5] == 0 for p in PHASES if p[0].startswith("G")), "ground gates fly nothing")
    ok(N_FLIGHTS > 0 and HOURS > 0 and E_PROGRAMME_WH > 0, "a programme exists")
    ok(0.0 < P_LOSS_PROGRAMME < 1.0, "loss probability bounded")
    ok(flight_energy(0.0) > 0.0 and flight_energy(S_PER_H) > flight_energy(0.0), "short-flight energy grows with time")
    ok(flight_energy(FIRST_FLIGHT_T_S) < E_SORTIE_WH, "a first flight costs less than a sortie")
    ok(N_DROPS_QUAL > N_DROPS > N_DROPS_FIRST_FLIGHT, "drop counts ordered")
    ok(any(p[0].startswith("G2") and "cell" in p[2] for p in PHASES), "the cell measurement is a ground gate")
    ok(any("stow interlock" in p[3] for p in PHASES), "the mast-stow interlock gates the first flight")
    ok(LAMBDA_CAT == sysm.LAMBDA_CAT_LE, "the catastrophic rate is the LE's own")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E-LE — LAYER 3 `ftp`: THE FLIGHT-TEST PLAN (port of the 26E's revision 8)")
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        _wrap(f"{t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
