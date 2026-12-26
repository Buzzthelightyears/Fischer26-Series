#!/usr/bin/env python3
"""
Fischer 26E — THE HARDENED ISR CONFIGURATION: FLYING THROUGH JAMMING ON THE UKRAINIAN FRONT,
LAYER 3 (`hard`)
==========================================================================================

Revision 10 (operator direction 2026-11-02: "make sure the aircraft is as hardened as
possible to resist and fly during jamming conditions in the Ukraine war, since it is a
non-payload aircraft and purely ISR"). The pieces exist: `nav` makes GNSS denial the design
case and sets the no-RTL rally policy, `modes` makes every link loss a Continue, `aj` puts
the jammer into every link budget and prices the mitigations one at a time and stops at a
"recommended" fit that protects the station margin. This module takes the direction
literally: every dependency on something outside the airframe is either removed or
duplicated, the full fit is carried whatever it costs, the aircraft is re-converged to
carry it with its margin, and a silent sortie (no emission at all) is defined for the
days when resisting is not enough.

"Non-payload" is read as: no weapon, no dispensable store; the sensor is the payload and
stays. The mass and power that would have gone to a store go to hardening.

WHAT THIS IS
------------
* 1. The threat as the front presents it, stated as the design case: every GNSS band
  jammed continuously, the 2.4 GHz and the 900 MHz bands jammed continuously over the
  line, Starlink degraded in episodes, and every emission a direction-finding target.
* 2. The dependency audit: everything the sortie depends on outside the airframe, what
  happens when it is taken, and which module closes it. The sortie must survive the loss
  of ALL of them at once.
* 3. The full fit: every item of `aj` section 6 including the IMU it left out (its case is
  the featureless or cloud-covered ground where the image chain has nothing), plus the
  onboard reference map that makes the image chain independent of any link, the top-mounted
  antennas, and the silent-sortie recorder. Mass, power, price; station on the frozen
  aircraft.
* 4. The re-converged hardened aircraft: `pd.size_design` with the fit's mass and power in
  the books, so the 1.5 h with its 5% margin is carried, not spent.
* 5. The silent sortie: no transmitter keyed from the rail to the canopy, product recorded
  onboard and offloaded at the rally point; the station time it buys and the latency it costs.
* 6. The denied-day sortie, step by step: what the aircraft does with no GNSS, no link and
  nothing to say, and what each step rests on.
* 7. What "as hardened as possible" still does not buy: the list that stays open.

WHAT THIS IS NOT
----------------
Not a new aircraft: the airframe, the pack cell and the turret are the revision 7 ones;
the re-convergence adds strings and area for the fit the way `ro` does. Not a threat
study: the front's jammers appear as `aj`'s power classes. Not flown.

METHOD AND SOURCES
------------------
`aj` for the decibels and the fit items; `nav` for the chains and the policy; `relay` for
the mesh; `sys.phase_load` for the silent hotel; `ro.pd_state` + `pd.size_design` for the
re-convergence (the pattern `ro` established in revision 6); reference-map and recorder
sizing from `isr`'s GSD and `sys`'s stream rate with ASSUMED storage figures.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_relay as relay
import fischer26e_nav as nav
import fischer26e_aj as aj
import fischer26e_modes as modes
import fischer26e_isr as isr
import fischer26e_ro as ro

G0 = pd.G0
MTOW = pd.MTOW
BASE_HOTEL_W = pd.HOTEL_W                           # captured before any re-sizing context; restored-state check
S_PER_H = 3600.0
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


# ───────────────────────────────────────────── 1. the threat as the design case
THREAT = [
    ("GNSS L1/E1", "jammed continuously along the line; spoofed in places", "nav 3c, aj 3"),
    ("GNSS L5/E5a", f"jammed by a share of the sets (aj assumes {aj.P_JAMMER_COVERS_L5:.0%}, R-AJ-4)", "aj 3"),
    ("2.4 GHz (mesh, RC)", "jammed continuously over the line (the FPV control band)", "aj 1-2"),
    ("868/915 MHz (C2, ID set)", "jammed continuously (the other FPV band); the 915 MHz choice is also a band question", "aj 1, radio security 9"),
    ("L-band 1.4 GHz", "inside the wideband sets' reported coverage: rejected as a second band (aj 1b)", "aj 1b"),
    ("5.8 GHz (second mesh band)", "above the wideband sets; reached only by the trench anti-drone class (aj 1b)", "aj 1b, 6a"),
    ("Starlink Ku", "degraded in episodes; the terminal's own GNSS is the easier attack; provider geofence", "nav R-NAV-8"),
    ("every emission", "a direction-finding target for the EW and the artillery behind it", "modes EMCON, section 5 here"),
]


# ───────────────────────────────────────────── 2. the dependency audit
DEPENDENCIES = [
    # (dependency, lost -> what happens, closed by, status)
    ("GNSS position", f"EKF source set 2: image-referenced fixes with the turret ({nav.TRN_SIGMA_M:.0f} m) or VIO ({nav.VIO_SIGMA_STATION_M:.0f} m); "
                      f"DR floor {nav.DR_SIGMA_OUTAGE_M/1e3:.1f} km per {nav.T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min", "nav 3, modes", "ASSUMED chain; R-NAV-4"),
    ("GNSS time", "the Cube's clock free-runs; the mission is time-triggered on arming time, not UTC (Lua millis)", "ardu Lua, nav R-NAV-5", "closed in design"),
    ("magnetometer heading", "image-chain heading (EK3_SRC2_YAW) on station; magnetometer in the climb; a 30 A bus swing (ATP-49)", "nav 3d, mfg", "closed in design"),
    ("C2 link", "Continue; no action depends on it", "modes 3, nav 6", "closed in design"),
    ("mesh link", "Continue; relay role suspended; neighbours' hops cover the users to the n-1 depth", "modes 3, aj 2", "closed in design"),
    ("Starlink", "Continue; mapping backhaul lost; product recorded onboard (section 5)", "nav 7, this file", "recorder ASSUMED"),
    ("the operator", "nothing on the aircraft waits for a command after ARM; the rally and the time ceiling end the sortie", "modes 2, nav 6", "closed in design"),
    ("the launch site", "never revisited by any autonomous action; the rally point is elsewhere", "nav 6, ardu", "closed in design"),
    ("a georeferenced reference", "needed by the image chain: carried ONBOARD (section 3), not fetched", "this file", "sized here"),
    ("a DEM", "baro-DEM altitude (fcs): carried onboard with the reference", "fcs 8, this file", "sized here"),
    ("the Jetson", "the FC continues on set 1 (GNSS if any) else DR; the time ceiling still fires", "modes 3", "closed in design; HIL R-MODES-2"),
    ("air data", "synthetic airspeed at fcs's floor; 1.32x cruise power", "fcs 8, modes 3", "closed in design"),
]


# ───────────────────────────────────────────── 3. the full fit
# aj's items, ALL of them (the IMU included), plus the three this file adds.
FRONT_KM = relay.FRONT_REF_M / 1e3
MAP_DEPTH_KM = 2.0 * relay.MESH[0]["r_gnd"] / 1e3       # km, the strip the mesh's disks cover across the line (both sides)
MAP_GSD_M = 0.5             # m, the reference orthoimage GSD carried — ASSUMED (commercial basemap class)
MAP_BYTES_PER_PX = 0.5      # B/px, compressed 8-bit imagery — ASSUMED
MAP_LAYERS = 3              # EO ortho, a MWIR night reference (own collection), a DEM — ASSUMED
MAP_GB = FRONT_KM * 1e3 * MAP_DEPTH_KM * 1e3 / MAP_GSD_M ** 2 * MAP_BYTES_PER_PX * MAP_LAYERS / 1e9
SSD_TB = 2.0                # TB, an NVMe module on the Jetson carrier — ASSUMED
SSD_KG = 0.012              # kg — ASSUMED class figure
SSD_W = 3.0                 # W while active — ASSUMED class figure
SSD_EUR = 250.0             # ASSUMED
RECORDER_GB_PER_SORTIE = sysm.MWIR_STREAM_MBPS / 8.0 * pd.T_ONSTATION_REQ * S_PER_H / 1e3   # GB of MWIR stream per station
RECORDER_SORTIES_ON_SSD = (SSD_TB * 1e3 - MAP_GB) / RECORDER_GB_PER_SORTIE

FULL_FIT = list(aj.FIT) + [
    ("onboard reference map + DEM (NVMe) for the image chain, no link needed", 0.0, SSD_KG, SSD_W, SSD_EUR, "ASSUMED; sized below"),
    ("silent-sortie recorder (same NVMe), product offloaded at the rally", 0.0, 0.0, 0.0, 0.0, "shares the SSD"),
    ("top-mounted antenna farm: GNSS CRPA + air-to-air on the wing upper surface, belly sectors for users", 0.0, 0.05, 0.0, 80.0, "mounts, coax; ASSUMED"),
]
FIT_KG = sum(r[2] for r in FULL_FIT)
FIT_W = sum(r[3] for r in FULL_FIT)
FIT_EUR = sum(r[4] for r in FULL_FIT)
T_BASE_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]
T_FROZEN_FIT_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW + FIT_KG, pd.HOTEL_W + FIT_W)[0]
MARGIN_FROZEN_FIT_H = T_FROZEN_FIT_H - pd.T_ONSTATION_REQ
MARGIN_BASE_H = T_BASE_H - pd.T_ONSTATION_REQ

# what the full fit resists (aj's stacked stand-offs; the IMU and the map add no decibel, they remove dependencies)
ERP_REF = aj.JAMMER_ERP_W[2]                       # the 100 W class aj sizes on
RESIST = [
    ("mesh ground hop, baseline", aj.BASE_AC["standoff"][ERP_REF]),
    ("mesh ground hop, hardened (sector + processing)", aj.STANDOFF_STACK_AC[ERP_REF]),
    ("mesh air-to-air hop, baseline", aj.BASE_A2A["standoff"][ERP_REF]),
    ("mesh air-to-air hop, hardened (sector + shield + processing)", aj.STANDOFF_STACK_A2A[ERP_REF]),
    ("GNSS L1, bare antenna", nav.STANDOFF_BARE_M[ERP_REF]),
    ("GNSS, top-mounted CRPA with the shield", aj.GNSS_TOP_SHIELD_STANDOFF[ERP_REF]),
    ("C2 915 MHz, any fit", aj.C2_STANDOFF[ERP_REF]),
]


# ───────────────────────────────────────────── 4. the re-converged hardened aircraft
def _size(hotel_w, avionics_kg, hold_h=pd.T_ONSTATION_REQ):
    over = dict(HOTEL_W=hotel_w, AVIONICS_MASS=avionics_kg)
    with ro.pd_state(over):
        s = pd.size_design(t_station=hold_h * (1 + pd.ENDURANCE_DESIGN_MARGIN), hotel=hotel_w)
    if s is None:
        return None
    return dict(m=s["m"], S=s["S"], b=math.sqrt(pd.AR * s["S"]), strings=s["pack"]["P"], m_pack=s["m_pack"],
                wh=s["pack"]["E_usable"], hotel=hotel_w)


SIZED_BASE = _size(pd.HOTEL_W, pd.AVIONICS_MASS)                      # reproduces pd's own fixed point (unfrozen)
SIZED_HARD = _size(pd.HOTEL_W + FIT_W, pd.AVIONICS_MASS + FIT_KG)      # the fit carried with the margin
DM_HARD = (SIZED_HARD["m"] - SIZED_BASE["m"]) if SIZED_HARD and SIZED_BASE else None
DSTRINGS_HARD = (SIZED_HARD["strings"] - SIZED_BASE["strings"]) if SIZED_HARD and SIZED_BASE else None


# ───────────────────────────────────────────── 5. the silent sortie
EMITTERS = ("starlink", sysm.RADIO_KEY, "c2", "id_beacon", "dome")
SILENT_ASSIGN = {k: v for k, v in relay.STATION_ASSIGN.items() if k not in EMITTERS}
HOTEL_SILENT_W = sysm.phase_load(SILENT_ASSIGN)["total"]
HOTEL_SILENT_FIT_W = HOTEL_SILENT_W + FIT_W - aj.DUAL_BAND_DELTA_W     # the second radio is off too; the CRPA, SSD, IMU stay
T_SILENT_FROZEN_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, 0.0, pd.MTOW + FIT_KG, HOTEL_SILENT_FIT_W)[0]
SIZED_SILENT = _size(HOTEL_SILENT_FIT_W, pd.AVIONICS_MASS + FIT_KG)    # an aircraft sized for silent ISR only
LATENCY_SILENT_H = nav.T_SORTIE_S / S_PER_H + nav.T_RALLY_S / S_PER_H   # the product reaches the ground at the rally
ID_OFF_NOTE = "the identification beacon is an emitter: silent means the fleet picture does not show the aircraft (IFF risk, operator's call)"


# ───────────────────────────────────────────── 6. the denied-day sortie
DENIED_DAY = [
    ("pre-flight", "origin set from the surveyed launch point (SET_GPS_GLOBAL_ORIGIN); map tiles for the sortie area verified "
                   "on the SSD; rally point and fence uploaded; ARMING_CHECK without GPS/RC; radios keyed OFF if silent", "modes 4-5"),
    ("rail", "NAV_TAKEOFF on acceleration; attitude on the IMU, altitude on baro; no fix needed", "modes 2, ardu"),
    ("climb", "loiter over the field: VIO closes the loop on the field every lap; magnetometer heading; the image chain "
              "takes over as soon as the ground is in the turret's field", "nav 3a-3b"),
    ("transit", "image-referenced fixes against the onboard map every 10 s; DR between; wind re-estimated", "nav 3b"),
    ("station", f"{pd.T_ONSTATION_REQ:.1f} h mapping on the image chain ({nav.TRN_SIGMA_M:.0f} m); product recorded; if the mesh is up, "
                "relay on the shielded air-to-air hop and the sector to the users; if not, silent", "nav 4, aj 2, this file 5"),
    ("link outage", "nothing changes (Continue); the mission manager logs it", "modes 3"),
    ("GNSS spoof attempt", "set 2 is the truth; a GNSS fix inconsistent with the image chain is dropped", "nav 3c, modes 3"),
    ("jammer in view", "RSSI logged per link; two nodes' reports give a fix by power ratio (R-AJ-5); rate falls to the lowest point", "aj 4"),
    ("energy low or planned end", "RTL resolves to the rally; the glide covers the first 25 km into 10 m/s", "nav 6, ardu"),
    ("rally loiter", "release on position (image chain) or on the time ceiling; never on a command", "nav 6, ardu Lua"),
    ("ground", "product offloaded by cable at the rally; the SSD's map stays; pack swap; the aircraft never goes home", "this file 5"),
]


# ───────────────────────────────────────────── 7. what hardening does not buy
NOT_BOUGHT = [
    ("a user the jammer sits next to", "no decibel at the aircraft reaches a ground radio under a jammer's own antenna; the neighbour's hop does not either"),
    ("mapping backhaul under Starlink denial", f"{relay.CHAIN[sysm.RADIO_BASELINE][0][2]/1e3:.0f} kbit/s per node through the chain against {sysm.UPLINK_NEED_MBPS:.1f} Mbit/s: the product waits for the rally"),
    ("featureless or cloud-covered ground", "the image chain needs the ground; VIO's anchor error and then DR take over (nav 3a); the IMU is in the fit for this case"),
    ("a jammer that also covers L5 and L-band", "the second bands are hedges, not guarantees (R-AJ-4)"),
    ("being found", "a silent aircraft is not emitting; it is still a 6.9 m aircraft at 3,200 m to a radar; out of scope since rev 4"),
    ("proof", "every decibel of the fit is a class figure (R-AJ-1, R-AJ-3) and nothing here has flown (R-AJ-6, R-NAV-1)"),
]


REQUIREMENTS = [
    ("R-HARD-1", "programme", f"Carry the full fit of section 3 ({FIT_KG:.2f} kg, {FIT_W:.0f} W, about EUR {FIT_EUR:,.0f}) on every "
                              f"airframe and re-converge the aircraft on it (section 4: {SIZED_HARD['m']:.2f} kg, "
                              f"{SIZED_HARD['strings']}P) so the 1.5 h keeps its 5% margin; on the frozen airframe the fit leaves "
                              f"{MARGIN_FROZEN_FIT_H*S_PER_MIN:+.1f} min, which is not a margin."),
    ("R-HARD-2", "programme", f"The reference map and DEM for the theatre are carried ONBOARD ({MAP_GB:.0f} GB for a "
                              f"{FRONT_KM:.0f} x {MAP_DEPTH_KM:.0f} km strip at {MAP_GSD_M:.1f} m in {MAP_LAYERS} layers, ASSUMED) and "
                              "refreshed by cable at the rally; the image chain never fetches a tile in flight."),
    ("R-HARD-3", "modes/software", "A SILENT sortie profile: no transmitter keyed from the rail to the canopy (radios, Starlink, "
                                   "ID beacon, dome), product recorded onboard, EMCON as the default and the mesh role as the "
                                   f"exception; station {T_SILENT_FROZEN_H:.2f} h on the frozen airframe with the fit."),
    ("R-HARD-4", "HIL then flight", "The denied-day sortie of section 6 flown end to end with GNSS cut, both links cut, Starlink "
                                    "off and the radios silent: release inside the image chain's zone, product on the SSD; "
                                    "this is the acceptance of the hardened configuration (R-NAV-1, R-NAV-5, R-AJ-6 together)."),
    ("R-HARD-5", "operator", ID_OFF_NOTE + "; state whether the beacon stays on in the silent profile."),
]

ASSUMPTIONS = [
    (f"MAP_GSD_M {MAP_GSD_M:.1f}, MAP_BYTES_PER_PX {MAP_BYTES_PER_PX:.1f}, MAP_LAYERS {MAP_LAYERS}, SSD {SSD_TB:.0f} TB / {SSD_KG*1e3:.0f} g / {SSD_W:.0f} W / EUR {SSD_EUR:.0f}",
     "the onboard reference map and its storage; class figures"),
    ("antenna farm 50 g, EUR 80", "mounts and coax for the top-mounted and belly antennas"),
    ("silent profile: every emitter off, the IMU, CRPA and SSD on", "the hotel of section 5"),
    ("the re-convergence puts the fit in the avionics row", "the way ro books a radio swap; the CG shift is inside the design margin as for the ID set (relay 3.3) — to be re-checked by mass"),
]


def report():
    _hdr("0. SUMMARY — the hardened ISR aircraft")
    _wrap(f"Every dependency the sortie has on anything outside the airframe is listed in section 2 and each is either removed "
          f"or duplicated: {sum(1 for d in DEPENDENCIES if d[3].startswith('closed'))} of {len(DEPENDENCIES)} are closed in the "
          f"design, the rest are sized here or rest on an ASSUMED chain. The full fit (section 3: everything `aj` priced, the "
          f"IMU and the 5.8 GHz second radio included, plus an onboard {MAP_GB:.0f} GB reference map so the image chain needs no link, "
          f"a top-mounted antenna farm and a recorder) is {FIT_KG:.2f} kg, {FIT_W:.0f} W, about EUR {FIT_EUR:,.0f}. On the frozen "
          f"airframe it leaves {MARGIN_FROZEN_FIT_H*S_PER_MIN:+.1f} min over the 1.5 h (the baseline has {MARGIN_BASE_H*S_PER_MIN:+.1f}); "
          f"re-converged to carry it with the 5% margin the aircraft is {SIZED_HARD['m']:.2f} kg on {SIZED_HARD['S']:.2f} m^2 and "
          f"{SIZED_HARD['strings']}P ({DM_HARD:+.2f} kg, {DSTRINGS_HARD:+d} strings). With it a {ERP_REF:.0f} W jammer must be "
          f"inside {aj.STANDOFF_STACK_AC[ERP_REF]/1e3:.0f} km to break the ground hop, {aj.STANDOFF_STACK_A2A[ERP_REF]/1e3:.1f} km "
          f"to break the air-to-air hop and {aj.GNSS_TOP_SHIELD_STANDOFF[ERP_REF]/1e3:.1f} km to deny GNSS; and when that is "
          f"not enough the aircraft flies SILENT: no emitter keyed, {T_SILENT_FROZEN_H:.2f} h on station on the frozen airframe "
          f"(the hardened aircraft's pack is sized for the full hotel, so silent it holds longer still), the product on the SSD and on the ground {LATENCY_SILENT_H:.1f} h "
          f"after launch. Nothing here has flown; R-HARD-4 is the sortie that proves it.")

    _hdr("1. THE THREAT AS THE DESIGN CASE")
    for band, what, where in THREAT:
        _wrap(f"* {band}: {what} ({where})")

    _hdr("2. THE DEPENDENCY AUDIT — the sortie must survive losing all of these at once")
    for dep, lost, by, status in DEPENDENCIES:
        _wrap(f"* {dep} -> {lost}. [{by}; {status}]")

    _hdr("3. THE FULL FIT (aj section 6, everything, plus the map, the antenna farm and the recorder)")
    print(f"  {'item':78s}{'kg':>7s}{'W':>6s}{'EUR':>8s}")
    for item, db, kg, w, eur, basis in FULL_FIT:
        print(f"  {item[:78]:78s}{kg:7.3f}{w:6.1f}{eur:8,.0f}")
    print(f"  {'total':78s}{FIT_KG:7.3f}{FIT_W:6.1f}{FIT_EUR:8,.0f}")
    print(f"  reference map: {FRONT_KM:.0f} x {MAP_DEPTH_KM:.0f} km at {MAP_GSD_M:.1f} m, {MAP_LAYERS} layers, {MAP_BYTES_PER_PX:.1f} B/px -> {MAP_GB:.0f} GB "
          f"(ASSUMED); recorder {RECORDER_GB_PER_SORTIE:.1f} GB per station; the {SSD_TB:.0f} TB SSD holds the map and "
          f"{RECORDER_SORTIES_ON_SSD:.0f} sorties")
    print(f"  on the frozen airframe: station {T_FROZEN_FIT_H:.3f} h ({MARGIN_FROZEN_FIT_H*S_PER_MIN:+.1f} min over the requirement; "
          f"baseline {T_BASE_H:.3f} h, {MARGIN_BASE_H*S_PER_MIN:+.1f} min)")
    print(f"  what it resists ({ERP_REF:.0f} W jammer, stand-off inside which the link breaks):")
    for name, d in RESIST:
        print(f"    {name:62s}{aj.so_txt(d, 10)} km")

    _hdr("4. THE RE-CONVERGED HARDENED AIRCRAFT (pd.size_design with the fit in the books, 1.5 h + 5%)")
    print(f"  {'aircraft':36s}{'MTOW kg':>9s}{'S m^2':>8s}{'span m':>8s}{'pack':>8s}{'pack kg':>9s}{'Wh usable':>11s}{'hotel W':>9s}")
    for name, s in (("baseline (pd's fixed point, unfrozen)", SIZED_BASE), ("hardened: full fit", SIZED_HARD),
                    ("silent-only ISR (emitters off, fit on)", SIZED_SILENT)):
        if s:
            print(f"  {name:36s}{s['m']:9.2f}{s['S']:8.2f}{s['b']:8.2f}{'12S' + str(s['strings']) + 'P':>8s}{s['m_pack']:9.2f}{s['wh']:11,.0f}{s['hotel']:9.1f}")
        else:
            print(f"  {name:36s}  no fixed point")
    _wrap(f"The hardened aircraft is {DM_HARD:+.2f} kg and {DSTRINGS_HARD:+d} pack strings on the unfrozen fixed point; freezing it "
          "(wing on the layout grid, whole strings, CG and pack station) is the REBASELINE-6 loop, to be run as revision 11 "
          f"if the operator adopts R-HARD-1. The silent-only aircraft is {SIZED_SILENT['m'] - SIZED_BASE['m']:+.2f} kg against the "
          f"baseline and {SIZED_SILENT['m'] - SIZED_HARD['m']:+.2f} kg against the hardened one: it carries the fit's mass and "
          "not the radios' hotel.")

    _hdr("5. THE SILENT SORTIE — no emitter keyed from the rail to the canopy")
    print(f"  station hotel: baseline {pd.HOTEL_W:.1f} W; emitters off ({', '.join(EMITTERS)}) {HOTEL_SILENT_W:.1f} W; with the fit's "
          f"CRPA, SSD and IMU {HOTEL_SILENT_FIT_W:.1f} W")
    print(f"  station: frozen airframe + fit {T_SILENT_FROZEN_H:.2f} h against {T_BASE_H:.2f} h baseline (the hardened aircraft's pack is "
          f"sized for {pd.HOTEL_W + FIT_W:.0f} W, so silent it holds longer still; not computed on the unfrozen point)")
    print(f"  product: {RECORDER_GB_PER_SORTIE:.1f} GB on the SSD, on the ground {LATENCY_SILENT_H:.1f} h after launch (sortie + rally leg)")
    _wrap("Silent is the hardest configuration there is against jamming and direction finding: nothing to jam, nothing to find. "
          "It costs the live product and the mesh role, which is why `modes` carries EMCON as a command and this file makes "
          f"it a profile. {ID_OFF_NOTE} (R-HARD-5).")

    _hdr("6. THE DENIED-DAY SORTIE, STEP BY STEP")
    for step, what, by in DENIED_DAY:
        _wrap(f"* {step}: {what}. [{by}]")

    _hdr("7. WHAT 'AS HARDENED AS POSSIBLE' DOES NOT BUY")
    for what, why in NOT_BOUGHT:
        _wrap(f"* {what}: {why}")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1 (and restored after the re-sizing contexts)")
    ok(pd.HOTEL_W == BASE_HOTEL_W and pd.AVIONICS_MASS == pd.JETSON_MASS + pd.FC_MASS + pd.ID_SET_MASS + pd.RADIO_KG, "pd's hotel and avionics row restored")
    ok(len(FULL_FIT) == len(aj.FIT) + 3 and FIT_KG > aj.FIT_KG and FIT_W > aj.FIT_W, "the full fit is more than aj's recommended fit")
    ok(T_FROZEN_FIT_H < T_BASE_H, "the fit costs station on the frozen airframe")
    ok(SIZED_BASE is not None and abs(SIZED_BASE["m"] / pd.MTOW - 1.0) < 0.03, "the unfrozen baseline fixed point is within 3% of the frozen aircraft")
    ok(SIZED_HARD is not None and SIZED_HARD["m"] > SIZED_BASE["m"] and SIZED_HARD["strings"] >= SIZED_BASE["strings"], "hardening makes the aircraft heavier")
    ok(SIZED_SILENT is not None and SIZED_SILENT["m"] < SIZED_HARD["m"], "the silent-only aircraft is lighter than the hardened one")
    ok(HOTEL_SILENT_W < pd.HOTEL_W and T_SILENT_FROZEN_H > T_FROZEN_FIT_H, "silence saves power and buys station")
    ok(all(k not in SILENT_ASSIGN for k in EMITTERS), "no emitter in the silent profile")
    ok(MAP_GB > 0 and RECORDER_SORTIES_ON_SSD > 1, "the SSD holds the map and more than one sortie")
    ok(all(d < 1e9 for _n, d in RESIST), "resist table finite")
    ok(RESIST[1][1] < RESIST[0][1] and RESIST[3][1] < RESIST[2][1] and RESIST[5][1] < RESIST[4][1], "hardening shortens every stand-off")
    ok(len(DENIED_DAY) >= 10 and len(DEPENDENCIES) >= 10, "the audit and the sortie are written out")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `hard`: THE HARDENED ISR CONFIGURATION (revision 10)")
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
