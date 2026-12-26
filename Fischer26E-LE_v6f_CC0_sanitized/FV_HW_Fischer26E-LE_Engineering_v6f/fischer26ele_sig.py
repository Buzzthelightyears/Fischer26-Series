#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — PASSIVE SIGNATURES, LAYER 3 (`sig`): the EW fit seen by radar, infrared, ear and eye
=====================================================================================================

Layer 3 of the Fischer 26E-LE package, module `sig`. The aircraft is the Fischer 26E's
closed LE frame carrying the EW fit (layers 1-2: `fischer26ele_pd.py`, `fischer26ele_sd.py`)
and loitering at 1,000 m AGL instead of the 26E's 3,200 m. The signature physics is the
26E's (`fischer26e_sig.py`, revision 3, frozen 2026-09-29): facet physical optics with the
exact Mie sphere, Planck band radiance with a grey slant-path atmosphere, Gutin tones with
ISO 9613-1 absorption, Koschmieder contrast with a Blackwell/Ricco threshold. Nothing in it
is retyped. This file CALLS it on the 26E-LE's loft, heat sources, propeller point and
altitude, and prices the altitude argument on station time by calling layer 1's
`pd.mission(h_agl=...)`.

WHAT THIS IS
------------
  * radar: the 26E's facet model with the cooled-MWIR turret and the Starlink flat plate
    REMOVED (the plate was the 26E's largest single specular return; this file publishes
    its removal) and the masts and the dome kept; the closed turret well is flush, so it
    adds no facet. Nose, side, tail, below and look-down, at X and L band, at the ground
    radar's new elevation from 1,000 m AGL, with the removal-only effect separated from
    the lower-altitude effect;
  * infrared: no cryocooler warm end, no Starlink box. The sources are rebuilt for this
    aircraft: the skin against the sky from 1,000 m AGL, the motor can and the ESC
    heatsink at the 26E-LE's cruise (the parent's thermal network called at this cruise),
    the SDR tray's heat leaving through the closure panel on the belly together with the
    forward pack module's cell loss, the main pack's skin, and the two mast-gimbal pods
    carrying their receive suite, servos and transmit-chain heat. Contrast intensity and
    ground-sensor detection range, per EMCON mode, for the parent's stated sensor classes
    at the shorter slant range;
  * acoustic: the blade-passing frequency, tip speed and torque from the parent's BEMT
    called at the 26E-LE's cruise, spreading and absorption from 1,000 m instead of
    3,200 m: the audibility on the ground. This is the finding of the module. What
    1,000 m costs against 3,200 m is quantified, and the altitude at which the aircraft
    is inaudible overhead is solved and priced in station time;
  * visual: angular size and contrast at 1,000 m, and the removal of the window glint
    (the EW fit has no glass or germanium window);
  * the altitude argument, priced on energy only by calling `pd.mission` at 1,000 m and
    at 3,200 m AGL (`pd.MISSION_26E_ALT`), with every signature beside it;
  * the DELTA AGAINST THE 26E, the 26E's figures read live from the parent.

WHAT THIS IS NOT
----------------
Not an assessment of any real sensor: every detection range is a physics scale for a
STATED generic sensor class, as in the parent. Not a threat laydown, not a survivability
or vulnerability analysis, not a mission plan. The RF payload is integrated as a physical
subsystem only (design decision D7): its emission, and the ESM/ARM detectability of the
payload when it radiates, are NOT modelled and nothing here computes a radiated figure.
The payload enters this file as HEAT only: layer 1's electrical power per EMCON mode, with
the part a mast amplifier radiates away taken out of the heat and counted nowhere. No RCS here is
a measured or method-of-moments number: physical optics is not valid at L band for most
parts of this aircraft, and the file says so part by part. No IR figure replaces a
radiometric measurement, no acoustic figure a flyover (R-SIG-LE-1..5).

METHOD AND SOURCES
------------------
Radar: `sig26e.SCATTERERS` minus the two removed entries, summed incoherently over the
parent's aspect-jitter window (`sig26e.JITTER_*`); detection range by the parent's
fourth-root scaling capped by the 4/3-earth horizon (`sig26e.radar_range`). Infrared: the
parent's `skin_balance`, `h_plate`, `h_sphere`, `planck_band`, `contrast_intensity` and
`ir_detect_ground_range`; the motor can by `fischer26e_install.motor_point` and the ESC
sink by `heatsink_point` at the cruise `fischer26e_prop.trim_point` finds on the EW-fit
drag; the pack's cell loss as I^2 R with the 22P resistance layer 1 closed
(`pd.PACK`). Acoustic: `sig26e.gutin_prms`, `absorption_db`, `ambient_in_cb`,
`hearing_threshold`, `a_weight` called on the 26E-LE's own propeller point. Visual:
`sig26e.visual_range` (the airframe's projected area is the common frame's). Altitude:
`pd.mission`. Anything assumed is marked ASSUMED in the output and listed at the end.

THE FINDINGS THIS FILE MAKES
----------------------------
* Radar: the two removed parts move the ground-aspect means by a fraction of a decibel (the
  wing, tail, pod and fins carry the returns); what moves the radar picture is the viewing
  elevation, which falls with the altitude, and the 4/3-earth horizon from a 10 m mast, which
  now caps the long-range class. The Starlink plate's removal is visible only from above.
* Infrared: the airframe skin is still nearly all of the contrast. The cryocooler's warm end
  and the Starlink fairing are gone and three small warm things the 26E did not have appear,
  listed and ranked per EMCON mode: the belly closure patch, the mast-gimbal pods and the
  forward module's cell heat behind the panel. The payload swap leaves the overhead contrast
  within a percent or so of the 26E flown to the same height; the altitude raises it.
* Acoustic: 1,000 m costs about ten decibels of spreading on every tone and the propeller
  point changes too. On the parent's assumptions the aircraft stays inaudible overhead, but
  with a margin that two ASSUMED numbers can erase; the floor altitude below which it
  becomes audible is solved and priced in station time, with the sensitivity cases.
* Visual: the span subtends several times the angle it did at 3,200 m; the window glint is
  removed with the window.
"""
import math

import fischer26e_pd as pd26e         # layer 0: the frozen LE frame, its layer 1
import fischer26e_prop as prop26e     # layer 0: BEMT, motor, ESC (parent module, frozen)
import fischer26e_install as inst26e  # layer 0: thermal networks (parent module, frozen)
import fischer26e_sig as sig26e       # layer 0: THIS module's parent, frozen
import fischer26ele_pd as pd          # layer 1 of THIS package: the EW fit, closed
import fischer26ele_sd as sd          # layer 2 of THIS package: loads and speeds

W = pd.W                              # the package's report width, layer 1's


def _hr(ch="="):
    print(ch * W)


def _head(title):
    print()
    _hr()
    print(title)
    _hr()


def say(text, indent=2, hang=None):
    """Prose wrapped to W columns with a fixed left indent (tables are laid out by hand)."""
    hang = indent if hang is None else hang
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * hang + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def db(x):
    return 10 * math.log10(x)


# ─────────────────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd.G0
MTOW = pd.MTOW                              # the EW fit as adopted — asserted == pd.MTOW
MTOW_26E = pd26e.MTOW
H_AGL = pd.H_AGL_STATION                    # 1,000 m AGL, the stand-off tier
H_AGL_26E = pd26e.H_AGL_DESIGN              # 3,200 m AGL, the 26E's design altitude
H_FIELD = pd.FIELD_ELEV_DESIGN
Z_STATION = pd.STATION_ALT                  # m MSL
V_TAS = pd.V_CRUISE_DESIGN                  # m/s TAS, derived by layer 1
RHO_ST, T_ST_K, MU_ST = pd.RHO_ST, pd.T_ST, pd.MU_ST
V_CMAX_TAS = sd.V_CMAX / math.sqrt(pd.SIGMA_ST)   # the fastest this aircraft flies, TAS at the station
H_RADAR = sig26e.H_RADAR                    # m, the parent's ground-sensor mast, all channels
R_GROUND_RADAR = sig26e.R_GROUND_RADAR      # m, the parent's reference ground range
SIGMA_SB = sig26e.SIGMA_SB
T_REF_K = sig26e.T_REF_K
BANDS = sig26e.BANDS
H_MID_AGL = 0.5 * (H_AGL + H_AGL_26E)       # m AGL, the midpoint of the altitude trade
ALTS_TRADE = (sig26e.H_LOW_AGL, H_AGL, H_MID_AGL, H_AGL_26E, sig26e.H_HIGH_AGL)   # m AGL
MODES = (list(pd.EMCON)[0], pd.EMCON_DESIGN, list(pd.EMCON)[-1])   # silent, normal, surge
MODE_SHORT = {MODES[0]: "EMCON-0", MODES[1]: "EMCON-2", MODES[2]: "EMCON-3"}
N_MASTS_PODS = 3 * pd26e.MAST_GIMBAL_N      # masts carried on the two pods (the seventh is the DOM)


# ═══════════════════════════════════════════════════════════════ 1. radar cross-section
# The facet model is the parent's, entry by entry. What the EW fit changes is exactly two
# entries: the turret sphere (Mie) and the Starlink flat plate leave. The closed well is a
# flush panel faired into the OML (R-LE-PANEL, layer 1): no facet is added. The masts, the
# mast-gimbal pods, the dome, the booms, the wing and the tail are the 26E's, unchanged.
REMOVED = tuple(n for n, _fn, _d in sig26e.SCATTERERS
                if n.startswith("turret") or n.startswith("Starlink"))
SC_LE = [s for s in sig26e.SCATTERERS if s[0] not in REMOVED]
SC_26E = list(sig26e.SCATTERERS)


def rcs_total_le(u, lam, scatterers=None, detail=False):
    """Incoherent sum over the 26E-LE's scatterers (m^2). The parent's rcs_total binds its
    module-level SCATTERERS and has no parameter for them (PARENT-API FINDING 1)."""
    sc = SC_LE if scatterers is None else scatterers
    parts = [(name, fn(u, lam)) for name, fn, _d in sc]
    tot = sum(v for _, v in parts)
    return (tot, parts) if detail else tot


def rcs_mean_le(az, el, lam, scatterers=None, detail=False):
    """The parent's rcs_mean on a chosen scatterer list: mean over the aspect-jitter window,
    the window and the grid being sig26e's (JITTER_AZ, JITTER_EL, JITTER_STEP)."""
    J = sig26e
    n_az = int(round(2 * J.JITTER_AZ / J.JITTER_STEP)) + 1
    n_el = int(round(2 * J.JITTER_EL / J.JITTER_STEP)) + 1
    acc, acc_parts, cnt = 0.0, {}, 0
    for i in range(n_az):
        for j in range(n_el):
            e = max(-90.0, min(90.0, el - J.JITTER_EL + j * J.JITTER_STEP))
            u = J.look(az - J.JITTER_AZ + i * J.JITTER_STEP, e)
            t, parts = rcs_total_le(u, lam, scatterers, detail=True)
            acc += t
            for nm, v in parts:
                acc_parts[nm] = acc_parts.get(nm, 0.0) + v
            cnt += 1
    if detail:
        return acc / cnt, {k: v / cnt for k, v in acc_parts.items()}
    return acc / cnt


def aspects_at(h_agl):
    """The parent's five aspects with the ground radar's elevation at the given altitude:
    the three ground aspects look up at atan((h - mast) / ground range)."""
    el = -math.degrees(math.atan2(h_agl - H_RADAR, R_GROUND_RADAR))
    return tuple((n, az, el if e == sig26e.EL_GROUND_RADAR else e) for n, az, e in sig26e.ASPECTS)


def rcs_table_le(aspects, scatterers=None):
    """{(aspect, band): (mean m^2, peak m^2, parts)} on the chosen scatterers."""
    out = {}
    for name, az, el in aspects:
        for band, f in BANDS:
            lam = sig26e._lam(f)
            mean, parts = rcs_mean_le(az, el, lam, scatterers, detail=True)
            peak = rcs_total_le(sig26e.look(az, el), lam, scatterers)
            out[(name, band)] = (mean, peak, parts)
    return out


ASPECTS_LE = aspects_at(H_AGL)
EL_GROUND_RADAR_LE = ASPECTS_LE[0][2]
RCS_LE = rcs_table_le(ASPECTS_LE)                     # the design: LE scatterers at 1,000 m AGL
RCS_LE_AT_26E_EL = rcs_table_le(sig26e.ASPECTS)       # removal only: LE scatterers, 26E's aspects
RCS_26E = sig26e.RCS                                  # the parent's published table, live


def worst_ground_rcs(table, band):
    """Largest mean RCS over the nose, side and tail aspects (the aircraft orbits: every
    ground aspect comes round) — what the parent's range table is built on."""
    return max(table[(a, band)][0] for a in ("nose", "side", "tail"))


RCS_WORST_X_LE = worst_ground_rcs(RCS_LE, "X")
RCS_WORST_L_LE = worst_ground_rcs(RCS_LE, "L")
RCS_WORST_X_26E = worst_ground_rcs(RCS_26E, "X")
RCS_WORST_L_26E = worst_ground_rcs(RCS_26E, "L")
RCS_SIDE_X_LE = RCS_LE[("side", "X")][0]
RCS_NOSE_X_LE = RCS_LE[("nose", "X")][0]
RCS_BELOW_X_LE = RCS_LE[("below (nadir)", "X")][0]
RCS_SIDE_L_LE = RCS_LE[("side", "L")][0]
RCS_NOSE_L_LE = RCS_LE[("nose", "L")][0]
RCS_BELOW_L_LE = RCS_LE[("below (nadir)", "L")][0]
RCS_LOOKDOWN_X_LE = RCS_LE[("above (look-down)", "X")][0]
STARLINK_X_NORMAL_REMOVED = sig26e.RCS_STARLINK_X_NORMAL      # m^2, 4 pi A^2 / lambda^2, from above only


def radar_range_uncapped(sigma, R_ref, sigma_ref):
    return R_ref * (sigma / sigma_ref) ** 0.25


RADAR_RANGES_LE = []
for _name, _band, _s_ref, _R_ref in sig26e.RADARS:
    _sig = worst_ground_rcs(RCS_LE, _band)
    RADAR_RANGES_LE.append(dict(
        name=_name, band=_band, R_ref=_R_ref, sigma=_sig,
        R_unc=radar_range_uncapped(_sig, _R_ref, _s_ref),
        R=sig26e.radar_range(_sig, _R_ref, _s_ref, h_target=H_AGL),
        R_26E=[r[3] for r in sig26e.RADAR_RANGES if r[0] == _name][0]))
RADAR_HORIZON_LE = sig26e.radio_horizon_m(H_RADAR, H_AGL)
RADAR_HORIZON_26E = sig26e.radio_horizon_m(H_RADAR, H_AGL_26E)
RADAR_X_CUAS_LE = RADAR_RANGES_LE[0]["R"]
RADAR_X_CUAS_26E = RADAR_RANGES_LE[0]["R_26E"]

PO_VALIDITY_LE = [r for r in sig26e.PO_VALIDITY if r[0] not in REMOVED]
PO_INVALID_L_LE = [r[0] for r in PO_VALIDITY_LE if not r[4]]
PO_INVALID_X_LE = [r[0] for r in PO_VALIDITY_LE if not r[3]]


def radar_report():
    _head("1. RADAR CROSS-SECTION — the 26E's facet model without the turret and the Starlink plate")
    say(f"Facets: the parent's {len(SC_26E)} scatterer groups less {len(REMOVED)} removed "
        f"({'; '.join(REMOVED)}) = {len(SC_LE)}. The closed turret well is a flush panel faired into the "
        f"pod OML and adds no facet; the wing, tail, pod, booms, {N_MASTS_PODS} masts, the "
        f"{pd26e.MAST_GIMBAL_N} mast-gimbal pods and the dome are the 26E's, unchanged. Reflectivity, "
        f"aspect-jitter window and reference radar are the parent's (sig26e.REFL_CFRP, sig26e.JITTER_*, "
        f"{R_GROUND_RADAR/1000:.0f} km ground range, {H_RADAR:.0f} m mast). The ground radar sees the "
        f"aircraft at {-EL_GROUND_RADAR_LE:.1f} deg elevation from {H_AGL:,.0f} m AGL (the 26E at "
        f"{H_AGL_26E:,.0f} m: {-sig26e.EL_GROUND_RADAR:.1f} deg). Columns: the 26E (parent, live); the EW "
        f"loft at the 26E's aspects (removal only); the EW loft at its own aspects (the design).")
    print()
    print(f"  {'aspect':18s}{'band':>3s}{'26E m^2':>10s}{'rm only':>10s}{'LE m^2':>10s}{'dBsm':>7s}{'vs 26E':>8s}"
          f"  largest contributor")
    for name, _az, _el in ASPECTS_LE:
        for band, _f in BANDS:
            m26 = RCS_26E[(name, band)][0]
            mrm = RCS_LE_AT_26E_EL[(name, band)][0]
            mle, _pk, parts = RCS_LE[(name, band)]
            k1, v1 = max(parts.items(), key=lambda kv: kv[1])
            flag = " [PO!]" if band == "L" else ""
            print(f"  {name:18s}{band:>3s}{m26:10.4g}{mrm:10.4g}{mle:10.4g}{db(mle):7.1f}{db(mle / m26):+8.2f}"
                  f"  {k1[:13]} {v1:.3g}{flag}")
    print()
    say("what the removal took out of the 26E's mean, aspect by aspect (the parent's own parts, live), m^2:")
    short = [n.split(" (")[0] for n in REMOVED]
    print(f"  {'aspect':20s}{'band':>5s}" + "".join(f"{n[:24]:>26s}" for n in short))
    for name, _az, _el in sig26e.ASPECTS:
        for band, _f in BANDS:
            parts26 = RCS_26E[(name, band)][2]
            print(f"  {name:20s}{band:>5s}" + "".join(f"{parts26.get(n, 0.0):26.4g}" for n in REMOVED))
    d_look = db(RCS_LOOKDOWN_X_LE / RCS_26E[("above (look-down)", "X")][0])
    say(f"The Starlink array at normal incidence from directly above is {STARLINK_X_NORMAL_REMOVED:.1f} m^2 "
        f"({db(STARLINK_X_NORMAL_REMOVED):+.1f} dBsm) at X band (4 pi A^2 / lambda^2, the parent's figure): the "
        f"26E's largest single specular, and it is visible only from above. Removed, the look-down mean falls "
        f"from {RCS_26E[('above (look-down)', 'X')][0]:.4g} to {RCS_LOOKDOWN_X_LE:.4g} m^2 ({d_look:+.2f} dB) at "
        f"the parent's look-down elevation; the ground aspects never saw it. The turret sphere is the part of "
        f"the nadir, side, nose and tail means that the removal changes.")
    rm_x = db(worst_ground_rcs(RCS_LE_AT_26E_EL, "X") / RCS_WORST_X_26E)
    tot_x = db(RCS_WORST_X_LE / RCS_WORST_X_26E)
    rm_l = db(worst_ground_rcs(RCS_LE_AT_26E_EL, "L") / RCS_WORST_L_26E)
    tot_l = db(RCS_WORST_L_LE / RCS_WORST_L_26E)
    who_x = "the viewing elevation" if abs(tot_x - rm_x) > abs(rm_x) else "the removal"
    who_l = "the viewing elevation" if abs(tot_l - rm_l) > abs(rm_l) else "the removal"
    say(f"Largest mean ground-aspect RCS: X {RCS_WORST_X_26E:.3f} -> {RCS_WORST_X_LE:.3f} m^2 ({tot_x:+.2f} dB), of "
        f"which the removal alone is {rm_x:+.2f} dB; L {RCS_WORST_L_26E:.3f} -> {RCS_WORST_L_LE:.3f} m^2 "
        f"({tot_l:+.2f} dB), the removal alone {rm_l:+.2f} dB. At X the larger part is {who_x}; at L, where PO "
        f"is not valid, {who_l}. The aspect the radar sees moves the number more than the hardware does.")
    print()
    print("  PO validity: k x (half the governing dimension) >= pi, i.e. the dimension >= lambda/2")
    print(f"  {'scatterer':38s}{'ka X':>8s}{'ka L':>8s}   X     L")
    for name, kx, kl, vx, vl in PO_VALIDITY_LE:
        print(f"  {name:38s}{kx:8.2f}{kl:8.2f}   {'ok' if vx else 'NO':5s} {'ok' if vl else 'NO'}")
    say(f"PO IS NOT VALID AT L-BAND for this aircraft: {len(PO_INVALID_L_LE)} of {len(SC_LE)} scatterer groups "
        f"are below half a wavelength in their governing dimension at {sig26e._lam(sig26e.F_LBAND)*100:.0f} cm "
        f"(and {len(PO_INVALID_X_LE)} at X). The turret, which the parent carried by the exact Mie series, is "
        f"gone, so the L column is now entirely facet PO plus the wire-length bound on the masts: an "
        f"order-of-magnitude figure. A method-of-moments run or a range measurement is the only honest "
        f"L-band number (R-SIG-LE-1).")
    print()
    say(f"detection range, the parent's fourth-root scaling from each CLASS reference radar, on the largest "
        f"mean ground-aspect RCS, capped at the {RADAR_HORIZON_LE/1000:.0f} km 4/3-earth horizon from the "
        f"{H_RADAR:.0f} m mast (the 26E's cap was {RADAR_HORIZON_26E/1000:.0f} km):")
    print(f"  {'radar class':38s}{'band':>5s}{'sigma m^2':>10s}{'uncapped':>10s}{'LE km':>8s}{'26E km':>8s}  note")
    for r in RADAR_RANGES_LE:
        capped = r["R"] < r["R_unc"] - 1e-6
        print(f"  {r['name']:38s}{r['band']:>5s}{r['sigma']:10.4g}{r['R_unc']/1000:10.1f}{r['R']/1000:8.1f}"
              f"{r['R_26E']/1000:8.1f}  {'H-CAPPED' if capped else ''}")
    say(f"Radial speed is at most {V_TAS:.1f} m/s TAS at cruise and {V_CMAX_TAS:.1f} m/s at V_Cmax "
        f"(sd.V_CMAX at the station density): the speed band of birds. Radars that reject slow targets as "
        f"clutter or birds may not DECLARE the aircraft at the ranges above; that is a classification "
        f"question and no credit is taken for it.")


# ═══════════════════════════════════════════════════════════════ 2. infrared
# The 26E's section 2 built its source list from the 26E's own layer 1 (mass, polar, hotel,
# the cryocooler's warm end, the Starlink's power). None of that is this aircraft. The
# helpers are the parent's; the list is rebuilt (PARENT-API FINDING 2).
_EM1 = list(pd.EMCON)[1]    # the EMCON-1 row: one mast, RF peak pd.EMCON1_RF_W, its duty, its servo
ETA_PA = (pd.EMCON1_RF_W * pd.EMCON[_EM1][1] * pd.EMCON[_EM1][0]
          / (pd.cluster_power(_EM1) - pd.EMCON[_EM1][2]))   # wall-to-RF of one mast amplifier — DERIVED
#                             from layer 1's EMCON-1 row (CITED F.7A's 35 %, pd's divisor); used ONLY to
#                             split the cluster's electrical draw into heat and what leaves as RF
ETA_CONV = 0.90             # cluster power-conditioning efficiency in the SDR tray — ASSUMED class
#                             figure for a 250 W isolated converter (layer 1 states the unit's mass
#                             but not its efficiency); the loss is heat in the tray
TRAY_PANEL_SHARE = 1.0      # share of the tray's and the forward module's heat that leaves through
#                             the belly closure panel — ASSUMED at the BOUND (none to the core's
#                             ram-air duct); sensitivity printed. `install` owns the real split
PANEL_A = math.pi / 4 * pd26e.GIMBAL_D ** 2    # m^2, the 262 mm turret-well aperture the panel closes
PANEL_R = math.sqrt(PANEL_A / math.pi)
L_PANEL_RUN = pd.X_WELL_CLOSURE + PANEL_R      # m, boundary-layer run from the pod nose to the panel's aft edge
POD_A_SURF = math.pi * pd26e.MAST_GIMBAL_D ** 2          # m^2, one pod's wetted surface
POD_A_PROJ = math.pi / 4 * pd26e.MAST_GIMBAL_D ** 2      # m^2, one pod's projected area
RX_SUITE_W = [w for n, w, _s in pd.HOTEL_BASE_ITEMS if n.startswith("mast-gimbal")][0]
IR_BANDS = sig26e.IR_BANDS
IR_SENSORS = sig26e.IR_SENSORS
R_PACK_CELLS_LE = pd.PACK["R_pack"]            # ohm, the 12S22P cells (layer 1)
R_PACK_CELLS_26E = inst26e.R_PACK_CELLS        # ohm, the 12S18P cells (the parent's install)
R_PACK_BUS = inst26e.R_INTERCONNECT + inst26e.R_CONNECTOR      # ohm, busbar and connector (common)


def propulsion_at(h_agl, dT=0.0, hotel=None):
    """The 26E-LE's cruise equilibrium at (altitude AGL, dT): layer 1's best-endurance
    speed on the EW-fit polar, then the parent's BEMT/motor/ESC trim point on that drag
    (fischer26e_prop.trim_point with T_req and m given). Returns a dict with the point,
    the density, the speed of sound and the loads the acoustic and thermal sections use."""
    z = H_FIELD + h_agl
    rho, T_K, mu = pd.isa(z, dT)
    V = pd.cruise_point(MTOW, rho, mu, hotel=hotel)[0]
    D = pd.power_required_level(MTOW, V, rho, mu, hotel=0.0)[3]
    tp = prop26e.trim_point(prop26e.PROP, V, z, dT, T_req=D, m=MTOW)
    omega = tp["rpm"] * 2 * math.pi / 60
    return dict(h=h_agl, z=z, rho=rho, T_K=T_K, mu=mu, V=V, D=D, tp=tp, rpm=tp["rpm"], omega=omega,
                Q=tp["Q"], P_shaft=tp["P_shaft"], I_bus=tp["I_bus"],
                V_tip=omega * prop26e.PROP.D / 2, M_tip=omega * prop26e.PROP.D / 2 / sig26e.speed_of_sound(T_K),
                V_tip_helical=tp["V_tip"], bpf=prop26e.B_BLADES * tp["rpm"] / 60,
                c=sig26e.speed_of_sound(T_K), R_tip=prop26e.PROP.D / 2, T=tp["T"])


PROP_DESIGN = propulsion_at(H_AGL)


def motor_can_K(I_bus, rpm, T_air, rho, V_cool):
    """Motor can (bell) temperature, K: the parent's install.motor_point at the given point."""
    return inst26e.motor_point(I_bus, rpm, T_air, rho, V_cool)["T_bell"] + T_REF_K


def esc_sink_K(I_bus, T_air, rho, V_duct):
    """ESC heatsink temperature, K: install.heatsink_point at the ESC package loss."""
    return inst26e.heatsink_point(inst26e.esc_loss_pkg(I_bus), T_air, rho, V_duct)["T_s"]


def skin_state(h_agl, V, dT=0.0):
    """Air, ground and skin temperatures and the wing-chord convection coefficient at the
    given altitude and speed: the parent's lines from ir_sources, parameterised on V."""
    z = H_FIELD + h_agl
    rho, T_air, mu = pd.isa(z, dT)
    T_gnd = pd.isa(H_FIELD, dT)[1]
    E_gnd = sig26e.EPS_GROUND * SIGMA_SB * T_gnd ** 4
    E_sky = SIGMA_SB * (T_air - sig26e.DT_SKY_EFFECTIVE_K) ** 4
    h_w = sig26e.h_plate(sig26e._MGC, V, rho, mu, T_air)
    return dict(z=z, rho=rho, T_air=T_air, mu=mu, T_gnd=T_gnd, h_w=h_w,
                T_belly=sig26e.skin_balance(T_air, E_gnd, h_w),
                T_top=sig26e.skin_balance(T_air, E_sky, h_w))


def cluster_heat(mode):
    """Heat the EW fit dissipates per EMCON mode, W, from layer 1's own power table:
    the SDR core and the cluster converters in the tray, the transmit chains and servos
    and the receive suite in the pods, the dome's transmit share. The transmit chains'
    electrical draw (pd.cluster_power less the servo term) is split into heat and RF by
    ETA_PA; the RF that leaves the aircraft is not heat and is not counted anywhere here."""
    n_tx, duty, servo_total, _note = pd.EMCON[mode]
    p_clu = pd.cluster_power(mode)
    tx_elec = p_clu - servo_total
    tx_heat = tx_elec * (1.0 - ETA_PA)
    share_pods = min(n_tx, N_MASTS_PODS) / n_tx if n_tx else 0.0
    pod_each = (RX_SUITE_W + servo_total + tx_heat * share_pods) / pd26e.MAST_GIMBAL_N
    return dict(mode=mode, core=pd.P_CORE_W, conv=p_clu * (1.0 / ETA_CONV - 1.0),
                pod_each=pod_each, dome=tx_heat * (1.0 - share_pods),
                rx=RX_SUITE_W / pd26e.MAST_GIMBAL_N, servo=servo_total / pd26e.MAST_GIMBAL_N,
                tx=tx_heat * share_pods / pd26e.MAST_GIMBAL_N, p_cluster=p_clu, tx_elec=tx_elec)


def pack_heat_le(I_total):
    """Pack loss by location, W: cells I^2 R split by strings between the main module and
    the forward module, the busbar and connector with the main module. install.pack_heat
    binds the 12S18P cell resistance (PARENT-API FINDING 4); the 22P value is layer 1's."""
    q_cells = I_total ** 2 * R_PACK_CELLS_LE
    q_bus = I_total ** 2 * R_PACK_BUS
    f_nose = pd.DP_NOSE / pd.P_TOTAL
    return dict(cells=q_cells, bus=q_bus, nose=q_cells * f_nose, main=q_cells * (1.0 - f_nose) + q_bus,
                total=q_cells + q_bus, I=I_total)


def ir_sources_le(h_agl=H_AGL, dT=0.0, mode=pd.EMCON_DESIGN, panel_share=TRAY_PANEL_SHARE):
    """The warm sources and the skin of the 26E-LE at altitude, in the parent's structure
    (so sig26e.contrast_intensity and ir_detect_ground_range consume it unchanged)."""
    pp = propulsion_at(h_agl, dT, hotel=pd.hotel_w(mode))
    V, rho = pp["V"], pp["rho"]
    st = skin_state(h_agl, V, dT)
    T_air, T_belly = st["T_air"], st["T_belly"]
    ht = cluster_heat(mode)
    I_tot = pp["I_bus"] + pd.hotel_w(mode) / pd26e.V_BUS_NOM
    ph = pack_heat_le(I_tot)
    skin26 = sig26e.IR_DESIGN["sources"][0]            # the airframe is common: same wetted areas
    eps = sig26e.EPS_SKIN
    src = [dict(name="airframe skin (belly / flanks)", T=T_belly, eps=eps, A_plan=skin26["A_plan"],
                A_side=skin26["A_side"], basis="convective + radiative balance", P=0.0)]
    # motor can and ESC sink at THIS cruise (the parent's networks, called)
    V_cool = inst26e.WAKE_VELOCITY_FRAC * V + inst26e.induced_velocity(pp["D"], rho)
    mp = inst26e.motor_point(pp["I_bus"], pp["rpm"], T_air, rho, V_cool)
    src.append(dict(name="motor can (outrunner, external)", T=mp["T_bell"] + T_REF_K, eps=sig26e.EPS_MOTOR,
                    A_plan=sig26e.MOTOR_D * sig26e.MOTOR_L, A_side=sig26e.MOTOR_D * sig26e.MOTOR_L,
                    basis="install.motor_point at this cruise", P=mp["P"]))
    p_esc = inst26e.esc_loss_pkg(pp["I_bus"])
    A_out = inst26e.HS_W * inst26e.HS_FIN_H
    src.append(dict(name="ESC heatsink through the duct outlet",
                    T=inst26e.heatsink_point(p_esc, T_air, rho, inst26e.DUCT_V_RATIO * V)["T_s"], eps=eps,
                    A_plan=A_out, A_side=A_out, basis="install.heatsink_point at this cruise", P=p_esc))
    # the belly closure patch: SDR tray (core + converters) and the forward pack module
    q_panel = panel_share * (ht["core"] + ht["conv"] + ph["nose"])
    h_pan = sig26e.h_plate(L_PANEL_RUN, V, rho, st["mu"], T_air) + sig26e.h_rad(T_air, eps)
    src.append(dict(name="belly closure panel (SDR tray + fwd module)", T=T_belly + q_panel / (h_pan * PANEL_A),
                    eps=eps, A_plan=PANEL_A, A_side=PANEL_A * 0.5, basis=f"{q_panel:.1f} W through the panel",
                    P=q_panel, overlay=T_belly))
    # the main pack's skin, as the parent models it
    h_p = sig26e.h_plate(pd26e.L_POD, V, rho, st["mu"], T_air) + sig26e.h_rad(T_air, eps)
    A_pk = inst26e.BLOCK_L * inst26e.BLOCK_W
    src.append(dict(name="pod skin over the main pack", T=T_belly + ph["main"] / (h_p * inst26e.A_PACK_SURF),
                    eps=eps, A_plan=A_pk, A_side=A_pk * 0.5, basis=f"{ph['main']:.1f} W cell + bus loss",
                    P=ph["main"], overlay=T_belly))
    # the two mast-gimbal pods: bare spheres on the wing pylons
    h_pod = sig26e.h_sphere(pd26e.MAST_GIMBAL_D, V, rho, st["mu"], T_air) + sig26e.h_rad(T_air, eps)
    src.append(dict(name="mast-gimbal pods (2, bare spheres)", T=T_air + ht["pod_each"] / (h_pod * POD_A_SURF),
                    eps=eps, A_plan=pd26e.MAST_GIMBAL_N * POD_A_PROJ, A_side=pd26e.MAST_GIMBAL_N * POD_A_PROJ,
                    basis=f"{ht['pod_each']:.1f} W per pod", P=ht["pod_each"]))
    return dict(sources=src, T_air=T_air, T_belly=T_belly, T_top=st["T_top"], T_gnd=st["T_gnd"], z=st["z"],
                V=V, h_wing=st["h_w"], heat=ht, pack=ph, prop=pp, mode=mode, h_panel=h_pan, h_pod=h_pod)


IR_LE = {m: ir_sources_le(H_AGL, 0.0, m) for m in MODES}
IR_DESIGN_LE = IR_LE[pd.EMCON_DESIGN]
T_PANEL_PATCH_K = IR_DESIGN_LE["sources"][3]["T"]
DT_PANEL_PATCH_K = T_PANEL_PATCH_K - IR_DESIGN_LE["T_belly"]
T_POD_K = IR_DESIGN_LE["sources"][5]["T"]
DT_POD_K = T_POD_K - IR_DESIGN_LE["T_air"]


def ir_breakdown_le(S, h_agl=H_AGL):
    """{band: [(source, dJ W/sr)]} for a ground sensor directly below."""
    return {band: [(s["name"], sig26e.contrast_intensity(band, h_agl, 0.0, 0.0, S, which=s["name"])[0])
                   for s in S["sources"]] for band, _l, _h in IR_BANDS}


IR_BREAKDOWN_LE = {m: ir_breakdown_le(IR_LE[m]) for m in MODES}
DJ_MWIR_LE = {m: sum(v for _, v in IR_BREAKDOWN_LE[m]["MWIR"]) for m in MODES}
DJ_LWIR_LE = {m: sum(v for _, v in IR_BREAKDOWN_LE[m]["LWIR"]) for m in MODES}
DJ_MWIR_OVERHEAD_LE = DJ_MWIR_LE[pd.EMCON_DESIGN]
DJ_LWIR_OVERHEAD_LE = DJ_LWIR_LE[pd.EMCON_DESIGN]
# the 26E flown down to this altitude: attributes altitude and payload separately
IR_26E_LOW = sig26e.ir_sources(H_AGL)
IR_26E_LOW_BREAKDOWN = ir_breakdown_le(IR_26E_LOW)
DJ_MWIR_26E_LOW = sum(v for _, v in IR_26E_LOW_BREAKDOWN["MWIR"])
DJ_LWIR_26E_LOW = sum(v for _, v in IR_26E_LOW_BREAKDOWN["LWIR"])
IR_RANGES_LE = {m: [(s[0], s[1]) + sig26e.ir_detect_ground_range(s, H_AGL, 0.0, srcs=IR_LE[m])
                    for s in IR_SENSORS] for m in MODES}
IR_RANGES_26E_LOW = [(s[0], s[1]) + sig26e.ir_detect_ground_range(s, H_AGL, 0.0, srcs=IR_26E_LOW)
                     for s in IR_SENSORS]
IR_RANGES_26E = sig26e.IR_RANGES[H_AGL_26E]


def panel_share_sweep(shares=(1.0, 0.5, 0.0)):
    """Belly-patch temperature rise and MWIR/LWIR contrast against the share of the tray's
    heat that leaves through the panel (the rest goes to the core's duct, which is not a
    belly patch). Same mode, same sources otherwise."""
    rows = []
    for sh in shares:
        S = ir_sources_le(H_AGL, 0.0, pd.EMCON_DESIGN, panel_share=sh)
        name = S["sources"][3]["name"]
        rows.append((sh, S["sources"][3]["P"], S["sources"][3]["T"] - S["T_belly"],
                     sig26e.contrast_intensity("MWIR", H_AGL, 0.0, 0.0, S, which=name)[0],
                     sig26e.contrast_intensity("LWIR", H_AGL, 0.0, 0.0, S, which=name)[0]))
    return rows


PANEL_SWEEP = panel_share_sweep()


def ir_report():
    _head("2. INFRARED — no cryocooler, no Starlink box: the skin against the sky, and the new warm parts")
    S = IR_DESIGN_LE
    say(f"Air at {Z_STATION:,.0f} m ISA is {S['T_air']-T_REF_K:.1f} C (the 26E's, at {pd26e.CRUISE_ALT:,.0f} m: "
        f"{sig26e.IR_DESIGN['T_air']-T_REF_K:.1f} C). Belly skin balance at the cruise {V_TAS:.2f} m/s TAS "
        f"(h {S['h_wing']:.1f} W/m^2K on the wing chord, radiation to the {sig26e.EPS_GROUND:.2f}-emissive "
        f"ground at {S['T_gnd']-T_REF_K:.1f} C): {S['T_belly']-T_REF_K:+.2f} C, {S['T_belly']-S['T_air']:+.2f} K "
        f"above the air. Top skin against a sky {sig26e.DT_SKY_EFFECTIVE_K:.0f} K below the air (the parent's "
        f"ASSUMED depression): {S['T_top']-T_REF_K:+.2f} C. Ram rise at {V_TAS:.1f} m/s is "
        f"{V_TAS**2/(2*inst26e.CP_AIR):.2f} K: aerodynamic heating does not exist on this aircraft.")
    pp = S["prop"]
    say(f"Propulsion at this cruise (fischer26e_prop.trim_point on the EW-fit drag {pp['D']:.2f} N): "
        f"{pp['rpm']:,.0f} rpm, shaft {pp['P_shaft']:.0f} W, bus {pp['I_bus']:.1f} A; the motor can's loss "
        f"{S['sources'][1]['P']:.1f} W and the ESC package loss {S['sources'][2]['P']:.1f} W come from the "
        f"parent's thermal networks called at that point.")
    print()
    say(f"heat dissipated by the EW fit per EMCON mode, W: layer 1's power table, split into heat and "
        f"radiated RF by the amplifier efficiency {ETA_PA:.2f} derived from pd.EMCON (F.7A); the RF that leaves "
        f"is not heat and is counted nowhere.")
    print(f"  {'item':52s}" + "".join(f"{MODE_SHORT[m]:>10s}" for m in MODES))
    rows = (("SDR core + C2 link chain (pd.P_CORE_W), in the tray", lambda m: IR_LE[m]["heat"]["core"]),
            (f"cluster converters, (1/{ETA_CONV:.2f}-1) x cluster draw, tray", lambda m: IR_LE[m]["heat"]["conv"]),
            ("forward pack module cell loss, behind the panel", lambda m: IR_LE[m]["pack"]["nose"]),
            ("  => through the closure panel (x panel share)", lambda m: IR_LE[m]["sources"][3]["P"]),
            ("main pack cell + bus loss, under the pod", lambda m: IR_LE[m]["pack"]["main"]),
            ("each mast-gimbal pod: receive suite", lambda m: IR_LE[m]["heat"]["rx"]),
            ("each mast-gimbal pod: servos", lambda m: IR_LE[m]["heat"]["servo"]),
            ("each mast-gimbal pod: transmit-chain heat", lambda m: IR_LE[m]["heat"]["tx"]),
            ("  => each pod, total", lambda m: IR_LE[m]["heat"]["pod_each"]),
            ("dome mast transmit-chain heat (EMCON-3 only)", lambda m: IR_LE[m]["heat"]["dome"]),
            ("motor can loss at cruise", lambda m: IR_LE[m]["sources"][1]["P"]),
            ("ESC package loss at cruise", lambda m: IR_LE[m]["sources"][2]["P"]),
            ("hotel at the pack, pd.hotel_w", lambda m: pd.hotel_w(m)))
    for label, fn in rows:
        print(f"  {label:52s}" + "".join(f"{fn(m):10.2f}" for m in MODES))
    w_base = sum(w for n, w, _s in pd.HOTEL_BASE_ITEMS if not n.startswith("mast-gimbal"))
    say(f"The base avionics (the Jetson, flight controller, BMS and the rest of the kept hotel lines: {w_base:.1f} W) "
        f"warm the pod interior; layer 1 and the parent's IR section place no station for them, so they are not "
        f"a separate patch here (ASSUMED; `install` and `loft` place them).")
    print()
    print(f"  {'source (EMCON-2 NORMAL)':44s}{'T C':>6s}{'dT K':>6s}{'eps':>5s}{'A below':>9s}{'A side':>8s}  basis")
    for s_ in S["sources"]:
        ref = S["T_belly"] if "overlay" in s_ else S["T_air"]
        print(f"  {s_['name'][:44]:44s}{s_['T']-T_REF_K:6.1f}{s_['T']-ref:6.1f}{s_['eps']:5.2f}"
              f"{s_['A_plan']:9.4f}{s_['A_side']:8.4f}  {s_['basis'][:14]}")
    say("A below / A side in m^2. dT is above the local air, or above the belly skin for the two overlay "
        "patches (closure panel, main-pack skin).")
    print()
    say(f"contrast intensity dJ, W/sr, against the sky behind it, sensor directly below, {H_AGL:,.0f} m AGL "
        f"(MW = MWIR, LW = LWIR; E0, E2, E3 = EMCON-0, 2, 3):")
    print(f"  {'source':34s}" + "".join(f"{MODE_SHORT[m][0] + MODE_SHORT[m][-1] + ' ' + b[:2]:>10s}"
                                        for m in MODES for b in ("MWIR", "LWIR")))
    for i, s_ in enumerate(S["sources"]):
        print(f"  {s_['name'][:33]:34s}" + "".join(f"{IR_BREAKDOWN_LE[m][b][i][1]:10.4g}" for m in MODES
                                                    for b in ("MWIR", "LWIR")))
    print(f"  {'TOTAL, EW fit':34s}" + "".join(f"{(DJ_MWIR_LE if b == 'MWIR' else DJ_LWIR_LE)[m]:10.4g}" for m in MODES
                                               for b in ("MWIR", "LWIR")))
    print(f"  {'TOTAL, the 26E at its own 3,200 m':34s}{sig26e.DJ_MWIR_OVERHEAD:10.4g}{sig26e.DJ_LWIR_OVERHEAD:10.4g}"
          "   (parent, live)")
    print(f"  {'TOTAL, the 26E flown down to 1,000 m':34s}{DJ_MWIR_26E_LOW:10.4g}{DJ_LWIR_26E_LOW:10.4g}"
          "   (parent, at this height)")
    sk_m = IR_BREAKDOWN_LE[pd.EMCON_DESIGN]["MWIR"][0][1] / DJ_MWIR_OVERHEAD_LE
    sk_l = IR_BREAKDOWN_LE[pd.EMCON_DESIGN]["LWIR"][0][1] / DJ_LWIR_OVERHEAD_LE
    top_m = max(IR_BREAKDOWN_LE[pd.EMCON_DESIGN]["MWIR"][1:], key=lambda kv: kv[1])
    pod0 = IR_LE[MODES[0]]["sources"][5]
    say(f"The skin is {sk_m:.1%} of the MWIR and {sk_l:.1%} of the LWIR contrast at EMCON-2: the signature is "
        f"still the airframe AREA. Of the warm parts the largest in MWIR is the {top_m[0]} ({top_m[1]:.3g} W/sr, "
        f"{top_m[1]/DJ_MWIR_OVERHEAD_LE:.2%} of the total). The belly patch rises {DT_PANEL_PATCH_K:.1f} K above "
        f"the belly skin on {S['sources'][3]['P']:.1f} W (h {S['h_panel']:.1f} W/m^2K); a patch's contrast "
        f"intensity is set by its heat flow over h, not by its area, so the {pd26e.GIMBAL_D*1000:.0f} mm aperture "
        f"and the larger faired panel give the same dJ. The pods rise {DT_POD_K:.1f} K above the air on "
        f"{S['heat']['pod_each']:.1f} W each at EMCON-2 and {pod0['T']-IR_LE[MODES[0]]['T_air']:.1f} K at "
        f"EMCON-0: receive-only is not thermally silent.")
    say(f"Against the 26E: its turret shell rose {sig26e.IR_DESIGN['sources'][3]['T']-sig26e.IR_DESIGN['T_air']:.2f} K "
        f"on {sig26e.IR_DESIGN['sources'][3]['P']:.0f} W; that and the Starlink fairing are gone. The EW fit's "
        f"overhead contrast is {DJ_MWIR_OVERHEAD_LE/sig26e.DJ_MWIR_OVERHEAD:.2f}x the 26E's own in MWIR and "
        f"{DJ_LWIR_OVERHEAD_LE/sig26e.DJ_LWIR_OVERHEAD:.2f}x in LWIR at EMCON-2; the 26E flown to the same "
        f"altitude shows {DJ_MWIR_26E_LOW/sig26e.DJ_MWIR_OVERHEAD:.2f}x / {DJ_LWIR_26E_LOW/sig26e.DJ_LWIR_OVERHEAD:.2f}x, "
        f"so the payload swap itself moves the contrast by {DJ_MWIR_OVERHEAD_LE/DJ_MWIR_26E_LOW-1:+.2%} (MWIR) and "
        f"{DJ_LWIR_OVERHEAD_LE/DJ_LWIR_26E_LOW-1:+.2%} (LWIR); the shorter path is the rest.")
    print()
    say(f"ground sensor detection range, km (SNR {sig26e.SNR_DET_IR:.0f}; the parent's CLASS sensors, ASSUMED): "
        f"26E at its 3,200 m, the 26E flown to 1,000 m, the EW fit per EMCON mode.")
    print(f"  {'sensor':40s}{'band':>5s}{'26E':>7s}{'26E low':>8s}" + "".join(f"{MODE_SHORT[m]:>8s}" for m in MODES))
    for i, sn in enumerate(IR_SENSORS):
        print(f"  {sn[0][:39]:40s}{sn[1]:>5s}{IR_RANGES_26E[i][2]/1000:7.1f}{IR_RANGES_26E_LOW[i][2]/1000:8.1f}"
              + "".join(f"{IR_RANGES_LE[m][i][2]/1000:8.1f}" for m in MODES))
    print()
    say("the belly patch against the share of the tray's heat that leaves through the panel "
        "(EMCON-2; the rest goes to the core's duct, which is not a belly patch):")
    print(f"  {'share':>7s}{'W':>8s}{'dT K':>8s}{'dJ MWIR':>11s}{'dJ LWIR':>11s}")
    for sh, q, dt, dm, dl in PANEL_SWEEP:
        print(f"  {sh:7.2f}{q:8.2f}{dt:8.2f}{dm:11.4g}{dl:11.4g}")
    say("Sunlit top surface and glint in the infrared are the parent's; the EW fit changes none of them "
        "(the top skin is the same laminate, and the Starlink fairing that sat on it is gone).")


# ═══════════════════════════════════════════════════════════════ 3. acoustic
# The parent's acoustic_at binds the 26E's blade-passing frequency, thrust, torque, shaft
# power and the cruise-altitude density and speed of sound at module level. Rebuilt with
# those as arguments (PARENT-API FINDING 3); with the 26E's own values it reproduces
# sig26e.acoustic_at (asserted in selfcheck).
N_HARMONICS = sig26e.N_HARMONICS
AMBIENTS = tuple(sig26e.AMBIENT_OCT)             # quiet rural night, rural day light wind
NIGHT, DAY = AMBIENTS[0], AMBIENTS[1]


def acoustic_at_le(h_agl, d_ground, ambient=NIGHT, pusher_db=sig26e.PUSHER_DB, eta_ac=sig26e.ETA_ACOUSTIC,
                   dT=0.0, src=None):
    """Received tones and broadband octaves at a listener at ground distance d (lateral,
    theta = 90 deg from the propeller axis) under an aircraft at h_agl with propeller
    state `src` (default: the 26E-LE's own cruise point at that altitude)."""
    src = propulsion_at(h_agl, dT) if src is None else src
    S = sig26e
    z_obs = H_FIELD + 1.5
    z_src = H_FIELD + h_agl
    R = math.hypot(d_ground, z_src - z_obs)
    theta = math.pi / 2
    tones = []
    for m in range(1, N_HARMONICS + 1):
        f = m * src["bpf"]
        L_src = S.spl(S.gutin_prms(m, R, theta, src["T"], src["Q"], src["omega"], src["c"], src["R_tip"])) + pusher_db
        L = L_src - S.absorption_db(f, z_src, z_obs, R, dT) + S.GROUND_GAIN_DB
        thr = S.hearing_threshold(f)
        amb = S.ambient_in_cb(f, ambient) + S.MASK_OFFSET_DB
        tones.append(dict(m=m, f=f, L=L, thr=thr, amb=amb, audible=L > max(thr, amb)))
    W_bb = eta_ac * src["P_shaft"]
    rho_c = src["rho"] * src["c"]
    I_oct = W_bb / len(S.BB_OCTAVES) / (4 * math.pi * R * R)
    bb = []
    for f in S.BB_OCTAVES:
        L = 10 * math.log10(I_oct * rho_c / S.P_REF ** 2) - S.absorption_db(f, z_src, z_obs, R, dT) + S.GROUND_GAIN_DB
        amb = S.AMBIENT_OCT[ambient][S.OCTAVES.index(f)]
        thr = S.hearing_threshold(f)
        bb.append(dict(f=f, L=L, amb=amb, thr=thr, audible=L > max(thr, amb)))
    LA = 10 * math.log10(sum(10 ** ((t["L"] + S.a_weight(t["f"])) / 10) for t in tones)
                         + sum(10 ** ((b["L"] + S.a_weight(b["f"])) / 10) for b in bb))
    return dict(R=R, tones=tones, bb=bb, LA=LA,
                audible=any(t["audible"] for t in tones) or any(b["audible"] for b in bb))


def overhead_margin(a):
    """Best component's level over its limit (threshold or masked ambient), dB."""
    return max([t["L"] - max(t["thr"], t["amb"]) for t in a["tones"]]
               + [b["L"] - max(b["thr"], b["amb"]) for b in a["bb"]])


def audible_ground_range_le(h_agl, ambient=NIGHT, src=None, **kw):
    """Largest lateral ground distance at which anything is audible; 0 if not even
    overhead (then the second value is the overhead margin, negative)."""
    src = propulsion_at(h_agl) if src is None else src
    a0 = acoustic_at_le(h_agl, 0.0, ambient, src=src, **kw)
    margin0 = overhead_margin(a0)
    if not a0["audible"]:
        return 0.0, margin0
    lo, hi = 0.0, 60e3
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if acoustic_at_le(h_agl, mid, ambient, src=src, **kw)["audible"]:
            lo = mid
        else:
            hi = mid
    return lo, margin0


ACOUSTIC_OVERHEAD_LE = acoustic_at_le(H_AGL, 0.0, NIGHT, src=PROP_DESIGN)
LA_OVERHEAD_LE = ACOUSTIC_OVERHEAD_LE["LA"]
ACOUSTIC_LE = {amb: audible_ground_range_le(H_AGL, amb, src=PROP_DESIGN) for amb in AMBIENTS}
AUDIBLE_RANGE_NIGHT_LE = ACOUSTIC_LE[NIGHT][0]
AUDIBLE_MARGIN_NIGHT_LE = ACOUSTIC_LE[NIGHT][1]
AUDIBLE_SENS_LE = [(lbl, audible_ground_range_le(H_AGL, NIGHT, src=PROP_DESIGN, **kw))
                   for lbl, kw in (("no pusher increment", dict(pusher_db=0.0)),
                                   ("pusher +20 dB", dict(pusher_db=2 * sig26e.PUSHER_DB)),
                                   ("broadband eta x4", dict(eta_ac=4 * sig26e.ETA_ACOUSTIC)),
                                   ("broadband eta / 5", dict(eta_ac=sig26e.ETA_ACOUSTIC / 5)))]
# the 26E, live from the parent, at its own altitude
AUDIBLE_RANGE_NIGHT_26E = sig26e.ACOUSTIC[(H_AGL_26E, NIGHT)][0]
AUDIBLE_MARGIN_NIGHT_26E = sig26e.ACOUSTIC[(H_AGL_26E, NIGHT)][1]
LA_OVERHEAD_26E = sig26e.LA_OVERHEAD_DESIGN
# tone-level cost of the lower altitude on one tone, same source: spreading + absorption only
SPREAD_COST_DB = 20 * math.log10((H_AGL_26E - 1.5) / (H_AGL - 1.5))
BPF_LE, TIP_LE, RPM_LE = PROP_DESIGN["bpf"], PROP_DESIGN["V_tip"], PROP_DESIGN["rpm"]


def floor_altitude(ambient=NIGHT, h_lo=sig26e.H_LOW_AGL, h_hi=2 * sig26e.H_HIGH_AGL, **kw):
    """Lowest altitude AGL at which the aircraft is inaudible directly overhead, searched between
    the parent's low trade point and twice its high one, the propeller point re-solved at every
    altitude (the margin falls monotonically with altitude). Returns (h, margin at h, status),
    status 'floor' when a crossing exists, 'inaudible at h_lo' when even the lowest height is
    inaudible, 'audible at h_hi' when the highest is not."""
    def m(h):
        return overhead_margin(acoustic_at_le(h, 0.0, ambient, src=propulsion_at(h), **kw))
    if m(h_lo) <= 0:
        return h_lo, m(h_lo), "inaudible at h_lo"
    if m(h_hi) > 0:
        return h_hi, m(h_hi), "audible at h_hi"
    lo, hi = h_lo, h_hi
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if m(mid) > 0:
            lo = mid
        else:
            hi = mid
    return hi, m(hi), "floor"


H_FLOOR = {amb: floor_altitude(amb) for amb in AMBIENTS}
H_FLOOR_NIGHT = H_FLOOR[NIGHT][0]
H_FLOOR_SENS = [(lbl, floor_altitude(NIGHT, **kw))
                for lbl, kw in (("no pusher increment", dict(pusher_db=0.0)),
                                ("pusher +20 dB", dict(pusher_db=2 * sig26e.PUSHER_DB)),
                                ("broadband eta x4", dict(eta_ac=4 * sig26e.ETA_ACOUSTIC)),
                                ("broadband eta / 5", dict(eta_ac=sig26e.ETA_ACOUSTIC / 5)))]


def _floor_sentence(label, res):
    h, mg, status = res
    if status == "inaudible at h_lo":
        return f"{label}: inaudible overhead at every height searched, down to {h:,.0f} m AGL (margin {mg:+.1f} dB there)."
    if status == "audible at h_hi":
        return f"{label}: still audible overhead at {h:,.0f} m AGL (margin {mg:+.1f} dB)."
    ms = pd.mission(h_agl=h)
    d_min = (ms["t"] - pd.T_ONSTATION) * 60
    return (f"{label}: the floor is {h:,.0f} m AGL ({H_FIELD + h:,.0f} m MSL; residual margin {mg:+.2f} dB, "
            f"propeller point re-solved there). The design altitude, {H_AGL:,.0f} m, is {abs(H_AGL - h):,.0f} m "
            f"{'above' if H_AGL > h else 'below'} it, i.e. {'inaudible' if H_AGL >= h else 'AUDIBLE'} overhead. "
            f"pd.mission prices the floor at {ms['t']:.2f} h on station against {pd.T_ONSTATION:.2f} h at "
            f"{H_AGL:,.0f} m ({d_min:+.0f} min) and {pd.MISSION_26E_ALT['t']:.2f} h at {H_AGL_26E:,.0f} m.")


def acoustic_report():
    _head("3. ACOUSTIC — what 1,000 m AGL costs against 3,200 m: propeller tones, broadband, ground")
    pp = PROP_DESIGN
    say(f"Propeller (fischer26e_prop, the frozen pair, trim_point on the EW-fit drag): {prop26e.B_BLADES} blades, "
        f"D {prop26e.PROP.D:.3f} m, {RPM_LE:,.0f} rpm at the cruise point (the 26E: "
        f"{sig26e.RPM_CRUISE:,.0f}), rotational tip {TIP_LE:.1f} m/s (M {pp['M_tip']:.3f}; the 26E {sig26e.TIP_SPEED:.1f}, as the parent defines it), BPF "
        f"{BPF_LE:.1f} Hz (the 26E {sig26e.BPF_HZ:.1f}). Thrust {pp['T']:.1f} N (= EW-fit drag), shaft "
        f"{pp['P_shaft']:.0f} W, torque {pp['Q']:.2f} N m (the 26E {sig26e.THRUST_CRUISE_N:.1f} N, "
        f"{sig26e.P_SHAFT_CRUISE_W:.0f} W, {sig26e.TORQUE_CRUISE_NM:.2f} N m). Pusher increment +"
        f"{sig26e.PUSHER_DB:.0f} dB, broadband eta {sig26e.ETA_ACOUSTIC:.0e}, RH {sig26e.RH_ACOUSTIC:.0%}, "
        f"ground +{sig26e.GROUND_GAIN_DB:.0f} dB: all the parent's ASSUMED values, unchanged.")
    a = ACOUSTIC_OVERHEAD_LE
    print()
    print(f"  listener directly below at {H_AGL:,.0f} m AGL (slant {a['R']:,.0f} m), {NIGHT}:")
    print(f"  {'component':14s}{'f Hz':>8s}{'L dB':>8s}{'thresh':>8s}{'masked':>8s}{'dBA':>8s}   heard?")
    for t in a["tones"]:
        print(f"  {'tone m=' + str(t['m']):14s}{t['f']:8.1f}{t['L']:8.1f}{t['thr']:8.1f}{t['amb']:8.1f}"
              f"{t['L'] + sig26e.a_weight(t['f']):8.1f}   {'YES' if t['audible'] else 'no'}")
    for b in a["bb"]:
        print(f"  {'broadband oct':14s}{b['f']:8.0f}{b['L']:8.1f}{b['thr']:8.1f}{b['amb']:8.1f}"
              f"{b['L'] + sig26e.a_weight(b['f']):8.1f}   {'YES' if b['audible'] else 'no'}")
    print(f"  overall {LA_OVERHEAD_LE:.1f} dBA at the listener (the 26E at {H_AGL_26E:,.0f} m: {LA_OVERHEAD_26E:.1f} dBA)")
    print()
    say("audible lateral ground range (0 = not audible even overhead) and margin (best component over its "
        "limit; negative = inaudible):")
    print(f"  {'aircraft, altitude AGL':26s}" + "".join(f"{amb:>33s}" for amb in AMBIENTS))
    for lbl, get in ((f"26E at {H_AGL_26E:,.0f} m (parent)", lambda amb: sig26e.ACOUSTIC[(H_AGL_26E, amb)]),
                     (f"26E-LE at {H_AGL:,.0f} m", lambda amb: ACOUSTIC_LE[amb])):
        print(f"  {lbl:26s}" + "".join(f"{get(amb)[0]/1000:11.2f} km, margin {get(amb)[1]:+6.1f} dB" for amb in AMBIENTS))
    print()
    say("sensitivity at the design altitude, " + NIGHT + " (audible range, overhead margin, and the floor altitude "
        "below which the aircraft becomes audible overhead):")
    print(f"  {'case':26s}{'audible km':>12s}{'margin dB':>11s}{'floor m AGL':>13s}")
    print(f"  {'as published (parent values)':26s}{AUDIBLE_RANGE_NIGHT_LE/1000:12.2f}{AUDIBLE_MARGIN_NIGHT_LE:+11.1f}"
          f"{H_FLOOR_NIGHT:13,.0f}")
    for (lbl, r), (_l2, fl) in zip(AUDIBLE_SENS_LE, H_FLOOR_SENS):
        print(f"  {lbl:26s}{r[0]/1000:12.2f}{r[1]:+11.1f}{fl[0]:13,.0f}")
    lost = AUDIBLE_MARGIN_NIGHT_LE - AUDIBLE_MARGIN_NIGHT_26E
    audible_now = AUDIBLE_RANGE_NIGHT_LE > 0 or AUDIBLE_MARGIN_NIGHT_LE > 0
    say(f"THE FINDING. Between {H_AGL_26E:,.0f} m and {H_AGL:,.0f} m the spreading alone costs {SPREAD_COST_DB:.1f} dB "
        f"on every tone (20 log of the slant ratio); the lower, denser station also moves the propeller point "
        f"({RPM_LE:,.0f} rpm against {sig26e.RPM_CRUISE:,.0f}), which the tone model weights through the Bessel "
        f"argument. The best component's margin over its limit overhead on a quiet night goes from "
        f"{AUDIBLE_MARGIN_NIGHT_26E:+.1f} dB to {AUDIBLE_MARGIN_NIGHT_LE:+.1f} dB: the lower station spends "
        f"{lost:.1f} dB of the inaudibility margin and "
        f"{'leaves ' + format(-AUDIBLE_MARGIN_NIGHT_LE, '.1f') + ' dB of it' if not audible_now else 'overspends it by ' + format(AUDIBLE_MARGIN_NIGHT_LE, '.1f') + ' dB'}. "
        f"Overhead level {LA_OVERHEAD_26E:.1f} -> {LA_OVERHEAD_LE:.1f} dBA. Rural day, light wind: margin "
        f"{ACOUSTIC_LE[DAY][1]:+.1f} dB. The verdict rests on two ASSUMED numbers, the pusher increment and the "
        f"broadband efficiency (rows above): a flyover answers it (R-SIG-LE-3).")
    for amb in AMBIENTS:
        say(_floor_sentence(amb, H_FLOOR[amb]))
    say("floor altitude under the sensitivity cases, quiet night: " + "; ".join(
        f"{lbl} {fl[0]:,.0f} m" for lbl, fl in H_FLOOR_SENS) + ".")


# ═══════════════════════════════════════════════════════════════ 4. visual
# The airframe's projected area is the common frame's, and the parent's visual functions
# take it from the frame, so they are called as they stand at the new altitude.
ALPHA_SPAN_LE = pd26e.B_SPAN / H_AGL
A_PLAN_FRAME = sig26e.IR_DESIGN["sources"][0]["A_plan"]
ALPHA_DISC_LE = math.sqrt(4 * sig26e.projected_area(1.0) / math.pi) / H_AGL
ALPHA_DISC_26E = math.sqrt(4 * sig26e.projected_area(1.0) / math.pi) / H_AGL_26E
VISUAL_LE = {(vn, fn, mag): sig26e.visual_range(H_AGL, vis, sig26e.C0_BELLY, fac, mag)
             for vn, vis in (("clear", sig26e.VIS_CLEAR), ("haze", sig26e.VIS_HAZE))
             for fn, fac in sig26e.SEARCH_FACTOR.items() for mag in (1.0, sig26e.BINOC_MAG)}
VISUAL_COUNTERSHADED_LE = {fn: sig26e.visual_range(H_AGL, sig26e.VIS_CLEAR, sig26e.C0_COUNTERSHADED, fac)
                           for fn, fac in sig26e.SEARCH_FACTOR.items()}
_UNALERTED, _ALERTED = list(sig26e.SEARCH_FACTOR)[1], list(sig26e.SEARCH_FACTOR)[0]
VISUAL_UNALERTED_LE = VISUAL_LE[("clear", _UNALERTED, 1.0)]
VISUAL_ALERTED_BINOC_LE = VISUAL_LE[("clear", _ALERTED, sig26e.BINOC_MAG)]
VISUAL_UNALERTED_26E = sig26e.VISUAL[(H_AGL_26E, "clear", _UNALERTED, 1.0)]
VISUAL_ALERTED_BINOC_26E = sig26e.VISUAL[(H_AGL_26E, "clear", _ALERTED, sig26e.BINOC_MAG)]
GLINT_LX_26E = sig26e.GLINT_SLANT_DESIGN[0]       # lx, the 26E's germanium window at its slant range
GLINT_MAG_26E = sig26e.GLINT_MAG_GE_DESIGN
GLINT_LX_LE = 0.0                                 # lx: the EW fit has no optical window at all


def visual_report():
    _head("4. VISUAL — angular size and contrast at 1,000 m, and the end of the window glint")
    say(f"From directly below at {H_AGL:,.0f} m the {pd26e.B_SPAN:.2f} m span subtends "
        f"{math.degrees(ALPHA_SPAN_LE)*60:.1f} arcmin (the 26E at {H_AGL_26E:,.0f} m: "
        f"{math.degrees(pd26e.B_SPAN/H_AGL_26E)*60:.1f}) and the plan area {A_PLAN_FRAME:.2f} m^2 an equal-area "
        f"disc of {math.degrees(ALPHA_DISC_LE)*60:.1f} arcmin ({math.degrees(ALPHA_DISC_26E)*60:.1f} at the "
        f"26E's altitude) against the {math.degrees(sig26e.ALPHA_RICCO)*60:.0f} arcmin Ricco angle: "
        f"{'above' if ALPHA_DISC_LE > sig26e.ALPHA_RICCO else 'below'} it, so the eye "
        f"{'resolves the aircraft as an extended object and contrast alone sets detection' if ALPHA_DISC_LE > sig26e.ALPHA_RICCO else 'integrates it as a point and contrast x area sets detection'}. "
        f"Inherent contrast {sig26e.C0_BELLY:+.2f}, Koschmieder transmission, threshold, field factors "
        f"and visibilities are the parent's (ASSUMED there). The airframe is the 26E's, so at the same "
        f"altitude the visual range is the 26E's.")
    print()
    print(f"  detection ground range km (0 = not seen even overhead), inherent contrast {sig26e.C0_BELLY:+.2f}:")
    combos = [(vn, fn, m) for vn in ("clear", "haze") for fn in sig26e.SEARCH_FACTOR
              for m in (1.0, sig26e.BINOC_MAG)]
    print(f"  {'':22s}" + "".join(f"{vn:>9s}" for vn, fn, m in combos))
    print(f"  {'':22s}" + "".join(f"{fn.split()[0][:5]:>9s}" for vn, fn, m in combos))
    print(f"  {'':22s}" + "".join(f"{str(int(m)) + 'x':>9s}" for vn, fn, m in combos))
    print(f"  {'26E at ' + format(H_AGL_26E, ',.0f') + ' m':22s}" + "".join(
        f"{sig26e.VISUAL[(H_AGL_26E, vn, fn, m)]/1000:9.1f}" for vn, fn, m in combos))
    print(f"  {'26E-LE at ' + format(H_AGL, ',.0f') + ' m':22s}" + "".join(
        f"{VISUAL_LE[(vn, fn, m)]/1000:9.1f}" for vn, fn, m in combos))
    say(f"countershaded belly (C0 {sig26e.C0_COUNTERSHADED:+.2f}), clear, naked eye, 26E-LE at {H_AGL:,.0f} m: "
        + "; ".join(f"{fn.split()[0]} {VISUAL_COUNTERSHADED_LE[fn]/1000:.1f} km" for fn in sig26e.SEARCH_FACTOR))
    print()
    say(f"Window glint: the 26E's germanium MWIR window threw a flash of magnitude {GLINT_MAG_26E:.1f} "
        f"({GLINT_LX_26E:.3g} lx at the 26E's slant range, the parent's figure, CITED sig26e.GLINT_SLANT_DESIGN) "
        f"and its R-SIG-4 asked for a coated or shuttered window. The EW fit has no turret and no optical window "
        f"at all: the glint channel is removed, not reduced, and R-SIG-4 is retired. The surfaces that remain "
        f"specular candidates are the carbon pod shells and the dome; R-SIG-LE-5 limits their gloss.")


# ═══════════════════════════════════════════════════════════════ 5. what altitude costs
def altitude_row(h):
    """Every signature and the station time at one altitude AGL, the 26E-LE."""
    src = propulsion_at(h)
    asp = aspects_at(h)
    tab = rcs_table_le(tuple(a for a in asp if a[0] in ("nose", "side", "tail")))
    sx = worst_ground_rcs(tab, "X")
    ms = pd.mission(h_agl=h)
    return dict(h=h, hor=sig26e.radio_horizon_m(H_RADAR, h), sx=sx,
                radar_x=sig26e.radar_range(sx, sig26e.RADARS[0][3], sig26e.RADARS[0][2], h_target=h),
                aud_night=audible_ground_range_le(h, NIGHT, src=src), aud_day=audible_ground_range_le(h, DAY, src=src),
                la=acoustic_at_le(h, 0.0, NIGHT, src=src)["LA"],
                margin=overhead_margin(acoustic_at_le(h, 0.0, NIGHT, src=src)),
                eye=sig26e.visual_range(h, sig26e.VIS_CLEAR, sig26e.C0_BELLY, sig26e.SEARCH_FACTOR[_UNALERTED], 1.0),
                bino=sig26e.visual_range(h, sig26e.VIS_CLEAR, sig26e.C0_BELLY, sig26e.SEARCH_FACTOR[_ALERTED],
                                         sig26e.BINOC_MAG),
                t=ms["t"], E_climb=ms["E_climb"], t_climb=ms["t_climb"], P=ms["P"], V=ms["V"])


ALT_ROWS = [altitude_row(h) for h in ALTS_TRADE]
ALT_DESIGN = [r for r in ALT_ROWS if r["h"] == H_AGL][0]
ALT_26E = [r for r in ALT_ROWS if r["h"] == H_AGL_26E][0]
T_STATION_DESIGN = pd.MISSION["t"]
T_STATION_26E_ALT = pd.MISSION_26E_ALT["t"]
STATION_GAIN_MIN = (T_STATION_DESIGN - T_STATION_26E_ALT) * 60      # min bought by staying low
STATION_GAIN_PER_KM_MIN = STATION_GAIN_MIN / ((H_AGL_26E - H_AGL) / 1000.0)


def altitude_report():
    _head("5. WHAT ALTITUDE COSTS — signature against station time, the 26E-LE flown at five heights")
    say(f"Station time is layer 1's: pd.mission(h_agl=...) on the EW-fit polar, the 12S{pd.P_TOTAL}P pack's "
        f"{pd.E_USABLE_WH:,.0f} Wh usable, {pd.RESERVE_FRAC:.0%} reserve, hotel {pd.HOTEL_W:.1f} W "
        f"({pd.EMCON_DESIGN}), climbing from the {H_FIELD:,.0f} m field. At the 26E's own height the same call "
        f"is pd.MISSION_26E_ALT. Every signature column is this module's section 1, 3 or 4 re-run at that "
        f"height (the propeller point re-solved at each).")
    print()
    print(f"  {'AGL m':>7s}{'climb Wh':>10s}{'climb min':>11s}{'V m/s':>8s}{'P W':>7s}{'station h':>11s}{'vs design':>12s}")
    for r in ALT_ROWS:
        print(f"  {r['h']:>7,.0f}{r['E_climb']:>10.0f}{r['t_climb']/60:>11.1f}{r['V']:>8.2f}{r['P']:>7.0f}"
              f"{r['t']:>11.2f}{(r['t'] - ALT_DESIGN['t']) * 60:>+8.0f} min")
    print()
    print(f"  {'AGL m':>7s}{'X cUAS':>8s}{'horizon':>9s}{'X m^2':>8s}{'dBA':>7s}{'margin':>8s}{'aud night':>11s}"
          f"{'eye km':>8s}{'7x km':>7s}")
    for r in ALT_ROWS:
        print(f"  {r['h']:>7,.0f}{r['radar_x']/1e3:>8.1f}{r['hor']/1e3:>9.0f}{r['sx']:>8.3f}{r['la']:>7.1f}"
              f"{r['margin']:>+8.1f}{r['aud_night'][0]/1e3:>11.2f}{r['eye']/1e3:>8.1f}{r['bino']/1e3:>7.1f}")
    say("km columns: X cUAS = the parent's X-band counter-UAS class range, horizon = 4/3-earth cap from the "
        "10 m mast, X m^2 = largest mean ground-aspect RCS at that elevation, dBA = overhead level, margin = best "
        "acoustic component over its limit overhead (dB, quiet night), aud night = audible ground range, eye = "
        "unaided unalerted, 7x = alerted with binoculars.")
    say(f"Read across, {H_AGL:,.0f} m against {H_AGL_26E:,.0f} m: staying low BUYS {STATION_GAIN_MIN:+.0f} min of "
        f"station ({STATION_GAIN_PER_KM_MIN:.0f} min per km of height; pd.mission at both ends, "
        f"{T_STATION_DESIGN:.2f} h against {T_STATION_26E_ALT:.2f} h) and COSTS: overhead level "
        f"{ALT_26E['la']:.1f} -> {ALT_DESIGN['la']:.1f} dBA ({ALT_DESIGN['la'] - ALT_26E['la']:+.1f} dB), "
        f"inaudibility margin {ALT_26E['margin']:+.1f} -> {ALT_DESIGN['margin']:+.1f} dB, unaided unalerted eye "
        f"{ALT_26E['eye']/1e3:.1f} -> {ALT_DESIGN['eye']/1e3:.1f} km, alerted 7x {ALT_26E['bino']/1e3:.1f} -> "
        f"{ALT_DESIGN['bino']/1e3:.1f} km; the X-band counter-UAS class range moves "
        f"{ALT_26E['radar_x']/1e3:.1f} -> {ALT_DESIGN['radar_x']/1e3:.1f} km (the viewing aspect), and the "
        f"{ALT_DESIGN['hor']/1e3:.0f} km horizon caps only the long-range class. The ear and the infrared "
        f"detection range pay for the altitude; the radar range barely notices it, and the eye's naked range "
        f"does not change much because the contrast path through the haze shortens as fast as the angle grows.")
    say("The altitude is the operator's decision (D3); this section prices it, it does not choose it. The "
        "altitude that restores or keeps acoustic inaudibility is priced in section 3 by the same pd.mission call.")


# ═══════════════════════════════════════════════════════════════ 6. scope
SCOPE_NOTE = ("RF emission, the ESM/ARM detectability of the payload when it radiates, and any threat "
              "laydown against a radiating platform are NOT in this module and are not computed anywhere in "
              "this package (D7). The sections above are the passive channels only, at the new altitude. "
              "The detection ranges are physics scales for stated generic sensor classes, given so each "
              "signature has a unit; they are not an assessment of any real system. The payload enters "
              "section 2 as heat (the electrical power layer 1 books per EMCON mode) and nothing else.")


def scope_report():
    _head("6. WHAT THIS MODULE DOES NOT CONTAIN")
    say(SCOPE_NOTE)
    print("  absent by design: an RF-emission section; ESM/ARM detection of the payload; threat laydown.")
    print("  present by call:  sig26e's passive channels (radar, IR, acoustic, visual), at 1,000 m AGL.")


# ═══════════════════════════════════════════════════════════════ 7. PARENT-API and UPSTREAM findings
def _delta_pack_r():
    """What the 26E's pack resistance in the parent's motor_state does to the cruise bus
    current at the EW fit: one trim point on each resistance."""
    return PROP_DESIGN["I_bus"], R_PACK_CELLS_26E, R_PACK_CELLS_LE


def findings_report():
    _head("7. PARENT-API FINDINGS and UPSTREAM FINDINGS")
    I, r26, rle = _delta_pack_r()
    say("PARENT-API FINDING 1 — fischer26e_sig.py, rcs_total / rcs_mean / rcs_table: they iterate the "
        "module-level SCATTERERS list and have no parameter for it. The EW loft is the same list less two "
        "entries. Done: rcs_total_le / rcs_mean_le / rcs_table_le take the scatterer list as an argument "
        "and use the parent's look(), JITTER_* and per-scatterer functions; with the parent's full list "
        "they reproduce sig26e.RCS to machine precision (selfcheck).")
    say("PARENT-API FINDING 2 — fischer26e_sig.py, ir_sources: it binds the 26E's layer 1 (pd.MTOW, "
        "pd.cruise_point on the 26E polar, pd.HOTEL_ITEMS for the cryocooler and the Starlink, the turret "
        "and Starlink dimensions) and the parent's installed prop/inst cruise constants (RPM_CRUISE, "
        "I_CRUISE_A, P_ESC_CRUISE_W). None is a parameter. Done: ir_sources_le builds the source list for "
        "this aircraft from the parent's lower-level helpers (skin_balance, h_plate, h_sphere, "
        "install.motor_point, install.heatsink_point, prop.trim_point), in the parent's structure so "
        "sig26e.contrast_intensity and ir_detect_ground_range consume it unchanged; the helpers reproduce "
        "the parent's skin, motor and ESC temperatures at the 26E's inputs (selfcheck).")
    say("PARENT-API FINDING 3 — fischer26e_sig.py, acoustic_at / audible_ground_range: they bind BPF_HZ, "
        "THRUST_CRUISE_N, TORQUE_CRUISE_NM, OMEGA_CRUISE, P_SHAFT_CRUISE_W and the cruise-altitude RHO_CR and "
        "T_CR_K (the source medium's density and speed of sound). Done: acoustic_at_le / "
        "audible_ground_range_le take the propeller state as an argument; with the 26E's own state they "
        "reproduce sig26e.acoustic_at and sig26e.ACOUSTIC (selfcheck).")
    say(f"PARENT-API FINDING 4 — fischer26e_install.py, pack_heat: it binds R_PACK_CELLS, the 12S18P cell "
        f"resistance ({r26*1000:.2f} mohm), while the aircraft carries 12S{pd.P_TOTAL}P ({rle*1000:.2f} mohm, "
        f"pd.PACK['R_pack']). Done: pack_heat_le uses layer 1's resistance with the parent's busbar and "
        f"connector; at the {I:.1f} A cruise bus current the cell loss differs by "
        f"{I**2*(r26-rle):.2f} W. The same binding sits in fischer26e_prop.trim_point (motor_state's R_PACK "
        f"and drag_at's polar): trim_point is called with T_req and m given, so the drag is the EW fit's, "
        f"and the 26E pack's sag on the motor point is a second-order error in rpm that `prop` quantifies.")
    say("PARENT-API FINDING 5 — fischer26e_sig.py, visual_detect / visual_range / projected_area: they bind "
        "IR_DESIGN['sources'][0], the 26E's airframe skin areas. The airframe is common (wing, pod, booms "
        "unchanged), so they are called as they stand and need no wrapper.")
    say("UPSTREAM FINDING — none against layers 0-2 that moves a published number. One note for `sys` "
        "and `install`: layer 1 books the mast-gimbal receive suite as one 'steady' hotel line "
        "(F.7A, ASSUMED) that this file takes as heat in the two pods (it is the largest reason a pod is "
        "warm at EMCON-0); a measured split of that line between the pod and the SDR tray replaces it.")


# ═══════════════════════════════════════════════════════════════ 8. DELTA against the 26E
DELTA_ROWS = [
    ("flight altitude, m AGL", H_AGL_26E, H_AGL, "stand-off tier (D3)"),
    ("worst ground RCS X, m^2", RCS_WORST_X_26E, RCS_WORST_X_LE, "plate out; lower elevation"),
    ("worst ground RCS L, m^2", RCS_WORST_L_26E, RCS_WORST_L_LE, "PO invalid; elevation"),
    ("nose RCS X, m^2", RCS_26E[("nose", "X")][0], RCS_NOSE_X_LE, "elevation, no turret"),
    ("side RCS X, m^2", RCS_26E[("side", "X")][0], RCS_SIDE_X_LE, "elevation, no turret"),
    ("nadir RCS X, m^2", RCS_26E[("below (nadir)", "X")][0], RCS_BELOW_X_LE, "turret sphere out"),
    ("look-down RCS X, m^2", RCS_26E[("above (look-down)", "X")][0], RCS_LOOKDOWN_X_LE, "Starlink plate out"),
    ("X-band cUAS class range, km", RADAR_X_CUAS_26E / 1000, RADAR_X_CUAS_LE / 1000, "RCS, aspect"),
    ("radar horizon, 10 m mast, km", RADAR_HORIZON_26E / 1000, RADAR_HORIZON_LE / 1000, "4/3 earth, altitude"),
    ("IR contrast overhead MWIR, W/sr", sig26e.DJ_MWIR_OVERHEAD, DJ_MWIR_OVERHEAD_LE, "shorter path; patch, pods"),
    ("IR contrast overhead LWIR, W/sr", sig26e.DJ_LWIR_OVERHEAD, DJ_LWIR_OVERHEAD_LE, "shorter path; patch, pods"),
    ("cooled MWIR sensor range, km", IR_RANGES_26E[0][2] / 1000, IR_RANGES_LE[pd.EMCON_DESIGN][0][2] / 1000,
     "shorter slant range"),
    ("uncooled LWIR sight range, km", IR_RANGES_26E[1][2] / 1000, IR_RANGES_LE[pd.EMCON_DESIGN][1][2] / 1000,
     "shorter slant range"),
    ("LWIR wide-area range, km", IR_RANGES_26E[2][2] / 1000, IR_RANGES_LE[pd.EMCON_DESIGN][2][2] / 1000,
     "shorter slant range"),
    ("cruise rpm", sig26e.RPM_CRUISE, RPM_LE, "lighter loading, denser air"),
    ("blade-passing frequency, Hz", sig26e.BPF_HZ, BPF_LE, "rpm"),
    ("propeller tip speed, m/s", sig26e.TIP_SPEED, TIP_LE, "rpm"),
    ("overhead level, dBA", LA_OVERHEAD_26E, LA_OVERHEAD_LE, "altitude, source"),
    ("audible range, quiet night, km", AUDIBLE_RANGE_NIGHT_26E / 1000, AUDIBLE_RANGE_NIGHT_LE / 1000, "see margin"),
    ("overhead margin, night, dB", AUDIBLE_MARGIN_NIGHT_26E, AUDIBLE_MARGIN_NIGHT_LE, "THE FINDING (altitude)"),
    ("unaided unalerted eye range, km", VISUAL_UNALERTED_26E / 1000, VISUAL_UNALERTED_LE / 1000, "altitude"),
    ("alerted 7x binocular range, km", VISUAL_ALERTED_BINOC_26E / 1000, VISUAL_ALERTED_BINOC_LE / 1000, "altitude"),
    ("span angular size, arcmin", math.degrees(pd26e.B_SPAN / H_AGL_26E) * 60, math.degrees(ALPHA_SPAN_LE) * 60,
     "altitude"),
    ("window glint level, lx", GLINT_LX_26E, GLINT_LX_LE, "no optical window"),
    ("station time, h", pd26e.T_ONSTATION_AVAIL, T_STATION_DESIGN, "EW fit at 1,000 m (pd)"),
]


def delta_report():
    _head("8. DELTA AGAINST THE 26E — 26E live from fischer26e_sig / fischer26e_pd, 26E-LE this module")
    print(f"  {'quantity':<34}{'26E (frozen)':>12}{'26E-LE':>10}{'delta':>9}   cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name[:33]:<34}{a:12.4g}{b:10.4g}{b - a:+9.3g}   {cause[:24]}")


# ═══════════════════════════════════════════════════════════════ 9. requirements
REQUIREMENTS = [
    ("R-SIG-LE-1", "RCS",
     f"Monostatic RCS of the built aircraft, or a method-of-moments run on `loft`'s mesh of the EW fit, at X and "
     f"L band, nose/side/tail/below, both polarisations, with the masts deployed and stowed.",
     f"Mean X-band ground-aspect RCS within +/-3 dB of {RCS_WORST_X_LE:.3f} m^2 (side {RCS_SIDE_X_LE:.2f}, nose "
     f"{RCS_NOSE_X_LE:.3f}); L band replaced outright by the measurement ({len(PO_INVALID_L_LE)} of {len(SC_LE)} "
     f"groups are outside PO there)."),
    ("R-SIG-LE-2", "IR",
     "Radiometric MWIR and LWIR measurement from below at a stated slant range, at EMCON-0 and EMCON-2, "
     "sky background logged, with the belly closure panel and the two mast-gimbal pods in view.",
     f"Contrast intensity within a factor 2 of {DJ_MWIR_OVERHEAD_LE:.3f} W/sr (MWIR) and "
     f"{DJ_LWIR_OVERHEAD_LE:.2f} W/sr (LWIR) overhead at EMCON-2; pod surface at or below "
     f"{DT_POD_K:.0f} K above ambient at EMCON-2."),
    ("R-SIG-LE-3", "acoustic",
     "Flyover at 1,000 m AGL over a ground microphone array, quiet night, spectra logged at the BPF "
     "harmonics; the measured pusher increment replaces sig26e.PUSHER_DB.",
     f"Overall level at the array at or below {LA_OVERHEAD_LE + sig26e.PUSHER_DB:.1f} dBA (computed "
     f"{LA_OVERHEAD_LE:.1f} dBA plus {sig26e.PUSHER_DB:.0f} dB for the ASSUMED pusher increment); BPF "
     f"{BPF_LE:.0f} Hz +/- 3%."),
    ("R-SIG-LE-4", "thermal path",
     "Tray thermal soak with the closure panel on: measure the share of the SDR tray's and the forward "
     "module's heat that leaves through the belly panel, and the panel's outer-skin temperature in "
     "ram air at the cruise speed.",
     f"Panel outer skin at or below {DT_PANEL_PATCH_K:.1f} K above the surrounding belly skin at EMCON-2 "
     f"({IR_DESIGN_LE['sources'][3]['P']:.1f} W through it); `install` reports the duct share that "
     f"replaces TRAY_PANEL_SHARE."),
    ("R-SIG-LE-5", "visual/glint",
     "Gloss of every outer surface a low sun can reach (pod shells, dome, mast tips, closure panel), "
     "reflectance at 550 nm; no glass or germanium window on the EW fit.",
     f"Specular reflectance at or below {sig26e.R_AR_COATED:.3f} (the 26E's R-SIG-4 coating figure) on "
     f"every surface; the window glint is removed ({GLINT_LX_26E:.3g} lx on the 26E)."),
]


def requirements_report():
    _head("9. REQUIREMENTS ISSUED BY THIS MODULE (R-SIG-LE-n) — where only a measurement answers")
    for tag, ch, what, acc in REQUIREMENTS:
        print(f"  {tag} ({ch})")
        say(what, indent=6)
        say("acceptance: " + acc, indent=6)
    say("The 26E's R-SIG-1..3 stand on the common airframe; R-SIG-4 (the turret window's coating) is "
        "RETIRED with the window and replaced by R-SIG-LE-5.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_sig selfcheck {n}: {msg}")

    # 1. the frame is upstream
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    ok(H_AGL == pd.H_AGL_STATION and Z_STATION == pd.STATION_ALT, "station not layer 1's")
    ok(len(REMOVED) == 2 and len(SC_LE) == len(SC_26E) - 2, "exactly the turret and the Starlink plate are removed")
    ok(all(("turret" in r) or ("Starlink" in r) for r in REMOVED), "the removed entries are the right two")
    # 2. radar: the derivative identity and the textbook closed forms
    lam_x = sig26e._lam(sig26e.F_XBAND)
    ident = rcs_table_le(sig26e.ASPECTS, SC_26E)
    for key, (mean, peak, _p) in sig26e.RCS.items():
        ok(abs(ident[key][0] - mean) <= 1e-9 * max(mean, 1e-30) and abs(ident[key][1] - peak) <= 1e-9 * max(peak, 1e-30),
           f"rcs_table_le with the 26E's list does not reproduce sig26e.RCS at {key}")
    A = pd26e.STARLINK_L * pd26e.STARLINK_W
    ok(abs(STARLINK_X_NORMAL_REMOVED - 4 * math.pi * A * A / lam_x ** 2) < 1e-9 * STARLINK_X_NORMAL_REMOVED,
       "the removed plate is 4 pi A^2 / lambda^2 at normal incidence")
    for key, (mean, _pk, parts) in RCS_26E.items():
        removed = sum(parts.get(r, 0.0) for r in REMOVED)
        ok(abs((mean - removed) - RCS_LE_AT_26E_EL[key][0]) <= 1e-9 * max(mean, 1e-30),
           f"mean(26E) less the removed parts is not the LE mean at {key}")
        ok(RCS_LE_AT_26E_EL[key][0] <= mean + 1e-12, f"removal raised the RCS at {key}")
    ok(all(v[0] >= 0 for v in RCS_LE.values()), "RCS non-negative")
    ok(all(r["R"] <= RADAR_HORIZON_LE + 1e-6 for r in RADAR_RANGES_LE), "radar range above the horizon")
    ok(all(r["R"] <= r["R_unc"] + 1e-9 for r in RADAR_RANGES_LE), "capped range above uncapped")
    ok(RADAR_HORIZON_LE < RADAR_HORIZON_26E, "the horizon does not fall with altitude")
    ok(abs(sig26e.radar_range(16.0, 10e3, h_target=1e5) - 20e3) < 1e-6, "radar range is the fourth root")
    ok(len(PO_INVALID_L_LE) >= len(PO_INVALID_X_LE), "PO fails more often at L than at X")
    # 3. infrared: shared helpers reproduce the parent at the 26E's inputs
    V26 = sig26e.IR_DESIGN["V"]
    sk = skin_state(H_AGL_26E, V26)
    ok(abs(sk["T_belly"] - sig26e.IR_DESIGN["T_belly"]) < 1e-9 and abs(sk["T_top"] - sig26e.IR_DESIGN["T_top"]) < 1e-9,
       "skin_state does not reproduce the parent's skin balance at the 26E's speed")
    Dcr = sig26e.THRUST_CRUISE_N
    Vc = inst26e.WAKE_VELOCITY_FRAC * sig26e.V_TAS + inst26e.induced_velocity(Dcr, sig26e.RHO_CR)
    ok(abs(motor_can_K(inst26e.I_CRUISE_A, sig26e.RPM_CRUISE, sig26e.T_CR_K, sig26e.RHO_CR, Vc)
           - sig26e.T_MOTOR_CRUISE_K) < 1e-9,
       "motor_can_K does not reproduce the parent's motor can temperature at the 26E's inputs")
    ok(abs(esc_sink_K(inst26e.I_CRUISE_A, sig26e.T_CR_K, sig26e.RHO_CR, inst26e.DUCT_V_RATIO * sig26e.V_TAS)
           - sig26e.T_ESC_CRUISE_K) < 1e-9,
       "esc_sink_K does not reproduce the parent's ESC sink temperature at the 26E's inputs")
    for m in MODES:
        S = IR_LE[m]
        h = S["heat"]
        ok(h["core"] + h["conv"] + 2 * h["pod_each"] + h["dome"] <= pd.hotel_w(m) + 1e-9,
           f"heat dissipated in the cluster exceeds the hotel at {m}")
        ok(abs(S["pack"]["total"] - S["pack"]["I"] ** 2 * (R_PACK_CELLS_LE + R_PACK_BUS)) < 1e-9, "pack heat I^2 R")
        ok(abs(S["pack"]["nose"] + S["pack"]["main"] - S["pack"]["total"]) < 1e-9, "pack heat split does not close")
        ok(all(abs(s["T"] - S["T_air"]) < 80.0 for s in S["sources"]), f"a source is absurdly hot at {m}")
    ok(abs(IR_LE[MODES[1]]["T_belly"] - IR_LE[MODES[0]]["T_belly"]) < 0.5, "skin moves with EMCON mode")
    ok(IR_LE[MODES[2]]["sources"][5]["T"] > IR_LE[MODES[1]]["sources"][5]["T"] > IR_LE[MODES[0]]["sources"][5]["T"],
       "pod temperature does not rise with EMCON mode")
    ok(DJ_MWIR_LE[MODES[2]] >= DJ_MWIR_LE[MODES[1]] >= DJ_MWIR_LE[MODES[0]] > 0, "IR contrast does not rise with mode")
    ok(DJ_LWIR_OVERHEAD_LE > DJ_MWIR_OVERHEAD_LE > 0, "an ambient-temperature body is brighter in LWIR than MWIR")
    ok(abs(IR_DESIGN_LE["T_belly"] - IR_DESIGN_LE["T_air"]) < 10.0, "skin within 10 K of the air")
    ok(PANEL_SWEEP[0][2] > PANEL_SWEEP[1][2] > PANEL_SWEEP[2][2] >= -1e-9, "patch temperature falls with the panel share")
    ok(PANEL_SWEEP[0][3] > PANEL_SWEEP[1][3] > PANEL_SWEEP[2][3], "patch contrast falls with the panel share")
    ok(abs(PANEL_SWEEP[1][3] - 0.5 * PANEL_SWEEP[0][3]) < 0.05 * PANEL_SWEEP[0][3],
       "patch contrast is not linear (5%) in the heat through it")
    for lst in list(IR_RANGES_LE.values()) + [IR_RANGES_26E_LOW]:
        ok(all(r[2] >= 0 for r in lst), "IR range undefined")
    # 4. acoustic: the derivative identity and the closed forms
    src26 = dict(bpf=sig26e.BPF_HZ, T=sig26e.THRUST_CRUISE_N, Q=sig26e.TORQUE_CRUISE_NM, omega=sig26e.OMEGA_CRUISE,
                 c=sig26e.speed_of_sound(sig26e.T_CR_K), R_tip=sig26e.PROP_D / 2, P_shaft=sig26e.P_SHAFT_CRUISE_W,
                 rho=sig26e.RHO_CR)
    for h in (H_AGL_26E, sig26e.H_LOW_AGL):
        a_me = acoustic_at_le(h, 0.0, NIGHT, src=src26)
        a_p = sig26e.acoustic_at(h, 0.0, NIGHT)
        ok(abs(a_me["LA"] - a_p["LA"]) < 1e-9 and a_me["audible"] == a_p["audible"],
           f"acoustic_at_le with the 26E's state does not reproduce sig26e.acoustic_at at {h:,.0f} m")
    ok(abs(audible_ground_range_le(sig26e.H_LOW_AGL, NIGHT, src=src26)[0] - sig26e.ACOUSTIC[(sig26e.H_LOW_AGL, NIGHT)][0]) < 1e-6,
       "audible range does not reproduce the parent's at the 26E's state")
    ok(abs(BPF_LE - prop26e.B_BLADES * RPM_LE / 60) < 1e-12, "BPF = B x rpm / 60")
    ok(abs(TIP_LE - PROP_DESIGN["omega"] * prop26e.PROP.D / 2) < 1e-6 * TIP_LE, "tip speed = omega R")
    ok(abs(PROP_DESIGN["P_shaft"] - PROP_DESIGN["Q"] * PROP_DESIGN["omega"]) < 1e-6 * PROP_DESIGN["P_shaft"],
       "shaft power = torque x omega")
    ok(abs(PROP_DESIGN["T"] - PROP_DESIGN["D"]) < 1e-3, "trim thrust is not the drag")
    ok(abs(spl_diff_per_doubling(PROP_DESIGN) - 20 * math.log10(2)) < 1e-6, "Gutin far field: 6 dB per doubling")
    ok(acoustic_at_le(H_AGL, 0.0, NIGHT, pusher_db=0.0, src=PROP_DESIGN)["LA"] < LA_OVERHEAD_LE,
       "lower source level, lower received level")
    ok(audible_ground_range_le(H_AGL, NIGHT, src=PROP_DESIGN, pusher_db=0.0)[0] <= AUDIBLE_RANGE_NIGHT_LE,
       "audible range falls with source level")
    ok(all(ALT_ROWS[i]["la"] > ALT_ROWS[i + 1]["la"] for i in range(len(ALT_ROWS) - 1)), "level does not fall with altitude")
    ok(all(ALT_ROWS[i]["aud_night"][0] >= ALT_ROWS[i + 1]["aud_night"][0] for i in range(len(ALT_ROWS) - 1)),
       "audible range does not fall with altitude")
    ok(AUDIBLE_RANGE_NIGHT_LE >= ACOUSTIC_LE[DAY][0], "audible range longer by day than by quiet night")
    for amb, (h, mg, status) in H_FLOOR.items():
        ok(status != "floor" or mg <= 1e-9, f"floor altitude does not reach inaudibility ({amb})")
        ok(status != "floor" or overhead_margin(acoustic_at_le(h - 1.0, 0.0, amb, src=propulsion_at(h - 1.0))) > -1e-9,
           f"audible just below the floor altitude ({amb})")
    ok(H_FLOOR_NIGHT >= H_FLOOR[DAY][0], "the floor is lower by day than by quiet night")
    # 5. visual
    ok(VISUAL_LE[("clear", _UNALERTED, 1.0)] <= VISUAL_LE[("clear", _ALERTED, sig26e.BINOC_MAG)], "alerted + 7x shorter than naked unalerted")
    ok(VISUAL_LE[("haze", _UNALERTED, 1.0)] <= VISUAL_UNALERTED_LE, "haze lengthened the range")
    ok(sig26e.visual_range(H_AGL_26E, sig26e.VIS_CLEAR, sig26e.C0_BELLY, sig26e.SEARCH_FACTOR[_UNALERTED], 1.0)
       == VISUAL_UNALERTED_26E, "visual_range at the 26E's altitude is not the parent's published figure")
    ok(max(VISUAL_COUNTERSHADED_LE.values()) <= max(VISUAL_LE.values()), "countershading lengthened the range")
    # 6. altitude: layer 1's mission, called
    ok(abs(pd.mission(h_agl=H_AGL)["t"] - pd.T_ONSTATION) < 1e-12, "pd.mission at the station is not pd.T_ONSTATION")
    ok(abs(ALT_DESIGN["t"] - pd.T_ONSTATION) < 1e-12, "design-altitude row is not layer 1's station time")
    ok(abs(ALT_26E["t"] - pd.MISSION_26E_ALT["t"]) < 1e-12, "26E-altitude row is not pd.MISSION_26E_ALT")
    ok(all(ALT_ROWS[i]["t"] > ALT_ROWS[i + 1]["t"] for i in range(len(ALT_ROWS) - 1)), "station time does not fall with altitude")
    ok(STATION_GAIN_MIN > 0, "the lower station does not buy endurance")
    # 7. delta and requirements
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(len(REQUIREMENTS) == 5 and all(r[0].startswith("R-SIG-LE-") for r in REQUIREMENTS), "R-SIG-LE-1..5 stated")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def spl_diff_per_doubling(src):
    r1 = 1000.0
    return (sig26e.spl(sig26e.gutin_prms(1, r1, math.pi / 2, src["T"], src["Q"], src["omega"], src["c"], src["R_tip"]))
            - sig26e.spl(sig26e.gutin_prms(1, 2 * r1, math.pi / 2, src["T"], src["Q"], src["omega"], src["c"], src["R_tip"])))


ASSUMPTIONS = [
    ("ETA_PA 0.35 wall-to-RF of one mast amplifier", "CITED F.7A as the figure behind pd.P_MAST_ELEC_W; used only to split the cluster's "
     "electrical draw into heat and radiated RF; the RF is not computed here (D7)"),
    ("ETA_CONV 0.90 cluster power-conditioning efficiency in the SDR tray", "class figure for a 250 W isolated converter; layer 1 gives "
     "its mass, not its efficiency; `pay`/`install` replace"),
    ("TRAY_PANEL_SHARE 1.0 of the tray's and the forward module's heat leaves through the closure panel",
     "the BOUND (none to the core's duct); sensitivity printed; `install` owns the split; R-SIG-LE-4"),
    ("the closure panel's warm area is the 262 mm turret-well aperture", "the patch's dJ is set by heat over h, not area; `loft` draws the panel"),
    ("the mast-gimbal receive suite (the 'steady' hotel line) is heat in the two pods, split equally", "layer 1 books one line; "
     "a measured split replaces it"),
    ("base avionics (Jetson, flight controller, BMS) are not a separate warm patch", "layer 1 and the parent place no station for them; `install`/`loft`"),
    ("the dome's transmit heat is counted at EMCON-3 only and is not a patch", "the dome transmits only in the 60 s surge"),
    ("all of the parent's signature assumptions: REFL_CFRP, jitter window, 10 m sensor mast, 10 km ground range, "
     "grey IR extinction, DT_SKY, ENSQUARED, SNR threshold, sensor and radar CLASSES, PUSHER_DB, ETA_ACOUSTIC, "
     "ambient spectra, RH, ground gain, masking offset, inherent contrast, Blackwell/Ricco thresholds, field "
     "factors, visibilities", "imported from fischer26e_sig unchanged; its ASSUMPTIONS list stands; R-SIG-LE-1..5"),
    ("the altitude trade points: the parent's low and high (sig26e.H_LOW_AGL, H_HIGH_AGL), layer 1's station, "
     "the 26E's altitude and their midpoint", "the brief's trade, as the parent's"),
    ("the closed turret well is flush and adds no radar facet", "R-LE-PANEL on `loft`, as layer 1 assumes for drag"),
]


def main():
    radar_report()
    ir_report()
    acoustic_report()
    visual_report()
    altitude_report()
    scope_report()
    findings_report()
    delta_report()
    requirements_report()
    selfcheck()
    _head("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        say("* " + a, indent=2, hang=4)
        say(why, indent=6)


if __name__ == "__main__":
    main()
