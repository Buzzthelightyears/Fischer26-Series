#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
 FISCHER 26-M — IDENTIFICATION, RELEASE GATE AND STORE-RELEASE DATA (layer 3)
 FSG-A Fjärrstridsgrupp Alfa — CC BY-SA 4.0

 WHAT THIS IS
   The 26-M side of the 2026-10-06 handover (section 4, items 4.1 - 4.6). The
   wiki now states that identification is fleet-wide: every FSG-A aircraft
   carries a beacon, and the 26-M's engineering files did not. This module
   closes what the 26-M package can close of that, in six parts:

     1  THE BEACON, BOOKED (4.1)   mass, electrical load, antenna stations and
                                   what each costs the CG, the generator and
                                   the radius. The hardware is the SWEUKR IFF
                                   package's default build (option C).
     2  THE RELEASE GATE (4.2)     a confirmed-ours contact inside the keep-out
                                   radius blocks release IN CODE. The decision
                                   logic, its timing terms, and a truth table
                                   over the two release paths proving where the
                                   gate has to sit for it to be a gate.
     3  SEPARATION TIMING (4.3)    the two symbols AP.3 holds with no value,
                                   given the values this package can compute,
                                   each labelled as an analysis bound that a
                                   test replaces.
     4  THE CG LOOKUP TABLE (4.4)  mass and CG by release step and fuel band,
                                   plus every hung-store fault state, with a
                                   conservative lookup rule and the proof that
                                   the rule bounds the exact answer.
     5  EMPTY AND STUCK-OPEN BAYS (4.5)  return-leg radius for every count of
                                   bays that are open, from the same integrator
                                   the published radius comes from.
     6  JETTISON UNDER ENGINE-OUT (4.6)  what the airframe forces, what it
                                   leaves to doctrine, and a decision function
                                   for the flight code with the doctrine inputs
                                   named.

 WHAT THIS IS NOT
   It is not a doctrine. Where the handover says an answer is the owner's (the
   fratricide radius, the policy when the picture is lost, whether a blocked
   jettison may be overridden) this module computes everything the airframe
   contributes, names the decision, and writes the code to take either answer.
   It is not a link budget for the beacon and it is not a measurement of
   anything: the SWEUKR package says in its own words that current draw, range
   and airtime are modelled and not bench-measured, and the mass of every
   beacon part is ASSUMED here because no document in either package states
   one.

 METHOD AND SOURCES
   Beacon hardware, cadence, supply and current: SWEUKR ENGINEERING.md sections
   4, 6.1 - 6.3 and iff_config.h, cited inline where used. Electrical and
   mass bookings are made in `sys` (the equipment table) and `mass` (the
   composed statement) so every downstream module reads one number; this file
   reads them back and reports what they did. CG, neutral point and gate are
   `mass`'s and `cav`'s. Release spacing is `cav`'s own 6-DOF release and
   miss-distance gate, re-run on the same grid. Short-period settling is
   `dyn`'s eigenvalues. Recovery constraints are `rec`'s. Nothing is retyped.

 FIDELITY
   Preliminary. Section 2 is logic and timing arithmetic, not a safety case.
   Sections 3 and 6 are analysis bounds that a sled, tunnel or drop test
   replaces. Section 4 is exact arithmetic on a PDR-fidelity mass model.
═══════════════════════════════════════════════════════════════════════════════
"""

import contextlib
import io
import itertools
import math

import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_sys as sysm
import fischer26m_cav as cav
import fischer26m_dyn as dyn
import fischer26m_rec as rec
import fischer26m_install as install
import fischer26m_mass as ms
import fischer26m_sig as sig

G0 = pd.G0
MAC = pd.MAC
V_CR = pd.V_CRUISE_DESIGN
H_CR = pd.CRUISE_ALT
SM_GATE = ms.SM_GATE_LO

# ── the gate's inputs. Values are cited, derived, ASSUMED, or deliberately absent.
R_FRATRICIDE_M = None       # NO VALUE ON PURPOSE. AP.3 s5's fratricide radius is
                            # a doctrinal input (what a store can do to a friendly
                            # at what range) and nothing in this package computes
                            # it. `release_decision()` refuses to run without one.
PICTURE_WINDOW_S = 30.0     # s, SWEUKR ENGINEERING.md s6.1: the 30 s BLUE window
                            # over which heartbeats are integrated. A contact older
                            # than this has lost its currency.
V_FRIEND_MAX = 25.0         # m/s, ASSUMED fastest a friendly ground element moves
                            # (a road vehicle); sets how far a stale contact may
                            # have travelled
GATE_CYCLE_S = 0.10         # s, ASSUMED release-sequencer scan period (10 Hz)
N_FUEL_BANDS = 6            # rows per release step in the CG table

# ── helpers ───────────────────────────────────────────────────────────────────
_CACHE = {}


def _quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def _hdr(n, title, w=92):
    print()
    print("=" * w)
    print(f"{n}. {title}")
    print("=" * w)


def _wrap(text, indent=4, width=92):
    out, line = [], " " * indent
    for word in text.split():
        if len(line) + len(word) + 1 > width and line.strip():
            out.append(line.rstrip())
            line = " " * indent
        line += word + " "
    if line.strip():
        out.append(line.rstrip())
    return out


def _p(text, indent=4):
    for ln in _wrap(text, indent):
        print(ln)


def _dw_adjudicated():
    """cav's adjudicated downwash gradient (not pd.DEPS_DA_VLM, the stale one)."""
    if "dw" not in _CACHE:
        _CACHE["dw"] = _quiet(cav.tail_downwash_gradient)[0]
    return _CACHE["dw"]


def _items_without_beacon(items):
    return [r for r in items if r[1] not in ms._ADDED]


# ═════════════════════════════════════════════════════ 1. THE BEACON, BOOKED
def beacon_state():
    """Everything the beacon changes, with and without it, in one dict."""
    if "bcn" in _CACHE:
        return _CACHE["bcn"]
    items = ms.statement()
    base = _items_without_beacon(items)
    dw = _dw_adjudicated()
    out = {}
    for tag, its in (("with", items), ("without", base)):
        out[tag] = dict(
            mtow=ms.mtow(its),
            hb=ms.envelope_stats(its),
            lat=ms.envelope_stats(its, deps_da=dw))
    # the tail antenna is the one part at a station that costs balance
    out["slack_tail_hb"] = ms.aft_mass_slack(base, sysm.BCN_X_ANT_TAIL)
    out["slack_tail_lat"] = ms.aft_mass_slack(base, sysm.BCN_X_ANT_TAIL, deps_da=dw)
    # an alternative home for the second antenna: out on the wing, at the wing
    # arm. `mass` already carries wing-following items at X_MAC_LE + 0.42 MAC.
    x_wing = pd.X_MAC_LE + 0.42 * MAC
    alt_items = []
    for g, n, m, a, src, basis in items:
        if n == "ID beacon antenna, 868/915 MHz (tail)":
            a = x_wing
        alt_items.append((g, n, m, a, src, basis))
    out["wingtip_variant"] = dict(hb=ms.envelope_stats(alt_items),
                                  lat=ms.envelope_stats(alt_items, deps_da=dw),
                                  x=x_wing)
    # the electrical consequence
    ph = sysm.PHASE_LOAD
    conv = sysm.BCN_P_AVG_W * (1.0 / sysm.DCDC_ETA)
    out["p_conv_w"] = conv
    out["p_shaft_w"] = conv / sysm.ALT_ETA
    out["load"] = {k: v["total"] for k, v in ph.items()}
    out["margin"] = {k: v["margin"] for k, v in ph.items()}
    # the alternator requirement is set by the driving phase: load / speed
    # fraction, with the design margin on top. The beacon's share of it:
    d_req = conv * (1.0 + sysm.GEN_MARGIN_TARGET) / sysm.GEN[sysm.ALT_DRIVER]["n_frac"]
    out["alt_req"] = sysm.ALT_REQ_MARGIN
    out["alt_req_without"] = sysm.ALT_REQ_MARGIN - d_req
    out["alt_mass_g"] = d_req / ms.ALT_SPECIFIC_W_PER_KG * 1000.0
    _CACHE["bcn"] = out
    return out


def beacon_radius():
    """Radius with and without the beacon, from the integrator that publishes it.

    Both legs of the cost are charged: the mass of the hardware and the shaft
    power the alternator draws to feed it.
    """
    if "rad" in _CACHE:
        return _CACHE["rad"]
    st = beacon_state()
    m_with = st["with"]["mtow"]
    m_wo = st["without"]["mtow"]
    p_with = ms.P_ACC_SHAFT
    p_wo = ms.P_ACC_SHAFT - st["p_shaft_w"]
    r_with = ms.mission(m_with, p_acc=p_with)
    r_wo = ms.mission(m_wo, p_acc=p_wo)
    # split the two charges: mass alone, power alone
    r_mass = ms.mission(m_with, p_acc=p_wo)
    r_pow = ms.mission(m_wo, p_acc=p_with)
    _CACHE["rad"] = dict(with_=r_with["radius_km"], without=r_wo["radius_km"],
                         mass_only=r_mass["radius_km"], power_only=r_pow["radius_km"])
    return _CACHE["rad"]


def beacon_report():
    _hdr(1, "THE BEACON, BOOKED (handover 4.1)")
    st = beacon_state()
    rd = beacon_radius()
    _p("Layer 1 carries no identification beacon, and the SWEUKR package says "
       "every FSG-A aircraft fits one. The build booked here is SWEUKR option C, "
       "its default: an ESP32-C3 on ESP-NOW (2.4 GHz) plus two UART LoRa modules, "
       "one at 433 MHz and one at 868/915 MHz, all keyed together every "
       f"heartbeat. The frame is {sysm.BCN_FRAME_BYTES} bytes, the mean period "
       f"{sysm.BCN_PERIOD_S:.0f} s, the LoRa setting SF{sysm.BCN_SF} at "
       f"{sysm.BCN_BW_HZ/1e3:.0f} kHz — all SWEUKR's own. Every MASS below is "
       "ASSUMED: neither package states one, and the first weighed unit replaces "
       "all of them.")

    print(f"\n  {'part':<46}{'mass g':>8}{'arm m':>8}{'basis':>12}")
    for n, m, a in sysm.beacon_items():
        print(f"    {n:<44}{m*1000:8.1f}{a:8.3f}{'ASSUMED':>12}")
    print(f"    {'— total':<44}{sysm.BEACON_MASS*1000:8.1f}")

    print(f"\n  ELECTRICAL — booked in `sys`'s equipment table, essential, every phase")
    print(f"    LoRa airtime, {sysm.BCN_FRAME_BYTES} B at SF{sysm.BCN_SF}/"
          f"{sysm.BCN_BW_HZ/1e3:.0f} kHz   {sysm.BCN_AIRTIME_S*1000:8.1f} ms"
          f"   (SWEUKR rf_math.py: 226.3 ms — agrees, asserted in selfcheck)")
    print(f"    duty at a {sysm.BCN_PERIOD_S:.0f} s period            "
          f"{sysm.BCN_DUTY:8.1%}")
    print(f"    average load, bus side             {sysm.BCN_P_AVG_W:8.2f} W"
          f"   ({sysm.BCN_P_MCU_W:.2f} W C3 ASSUMED + {sysm.BCN_N_LORA} modules at"
          f" {sysm.BCN_V_RAIL*sysm.BCN_I_TX_A:.2f} W TX / {sysm.BCN_V_RAIL*sysm.BCN_I_RX_A:.2f} W listen)")
    print(f"    through the DC/DC (x1/{sysm.DCDC_ETA:.2f})         "
          f"{st['p_conv_w']:8.2f} W")
    print(f"    to the crankshaft (/{sysm.ALT_ETA:.2f})            "
          f"{st['p_shaft_w']:8.2f} W")
    print(f"    peak, both modules + C3 keyed      {sysm.BCN_P_PEAK_W:8.2f} W"
          f" for {sysm.BCN_AIRTIME_S*1000:.0f} ms ({sysm.BCN_P_PEAK_W/sysm.BCN_V_RAIL:.2f} A at the module rail —"
          f" SWEUKR s4 warns of 1-2 A)")
    print(f"    share of the cruise electrical load  {st['p_conv_w']/st['load']['cruise']:7.2%}"
          f"  — its dissipation is that same share; this package has no thermal module")
    print(f"    {'phase':<10}{'load W':>9}{'generator margin W':>22}")
    for ph in sysm.PHASE_NAMES:
        flag = "" if st["margin"][ph] >= 0 else "   SHORT (pre-existing: the EW terminal load)"
        print(f"    {ph:<10}{st['load'][ph]:9.1f}{st['margin'][ph]:+22.1f}{flag}")
    print(f"    alternator requirement ({sysm.ALT_DRIVER} drives it)   {st['alt_req']:7.1f} W"
          f"  vs {st['alt_req_without']:.1f} W without: +{st['alt_mass_g']:.1f} g of alternator at"
          f" {ms.ALT_SPECIFIC_W_PER_KG:.0f} W/kg")

    print(f"\n  WHAT IT COSTS THE AEROPLANE")
    w, wo = st["with"], st["without"]
    print(f"    {'':<34}{'without':>10}{'with':>10}{'change':>10}")
    print(f"    {'MTOW, kg':<34}{wo['mtow']:10.3f}{w['mtow']:10.3f}{w['mtow']-wo['mtow']:+10.3f}")
    print(f"    {'aft CG limit, % MAC':<34}{wo['hb']['aft']*100:10.3f}{w['hb']['aft']*100:10.3f}"
          f"{(w['hb']['aft']-wo['hb']['aft'])*100:+10.3f}")
    print(f"    {'forward CG limit, % MAC':<34}{wo['hb']['fwd']*100:10.3f}{w['hb']['fwd']*100:10.3f}"
          f"{(w['hb']['fwd']-wo['hb']['fwd'])*100:+10.3f}")
    print(f"    {'aft static margin, handbook, %':<34}{wo['hb']['sm_aft']*100:10.3f}{w['hb']['sm_aft']*100:10.3f}"
          f"{(w['hb']['sm_aft']-wo['hb']['sm_aft'])*100:+10.3f}")
    print(f"    {'aft static margin, lattice, %':<34}{wo['lat']['sm_aft']*100:10.3f}{w['lat']['sm_aft']*100:10.3f}"
          f"{(w['lat']['sm_aft']-wo['lat']['sm_aft'])*100:+10.3f}"
          f"   gate {SM_GATE*100:.0f}%")
    print(f"    {'radius, km':<34}{rd['without']:10.2f}{rd['with_']:10.2f}{rd['with_']-rd['without']:+10.2f}"
          f"   ({rd['mass_only']-rd['without']:+.2f} from mass, {rd['power_only']-rd['without']:+.2f} from power)")
    verdict = "CLOSES" if w["lat"]["sm_aft"] >= SM_GATE else "DOES NOT CLOSE"
    print(f"    aft gate on the adjudicated lattice: {verdict}"
          f" ({(w['lat']['sm_aft']-SM_GATE)*100:+.3f} points against the gate)")

    print(f"\n  WHERE THE ANTENNAS GO — a finding the SWEUKR layout note cannot see")
    _p("SWEUKR s4 puts the two external antennas at opposite ends of the airframe, "
       "'nose and tail', for survivability and for pattern independence. The 26-M "
       f"is a tractor: its propeller is at x = {[a for n, m, a, _ in pd.MASS_ITEMS if n.startswith('propeller')][0]:.2f} m, so there is "
       "no nose to put an antenna on. The booking carries the 433 MHz antenna at "
       f"the forward RF-mast station (x = {sysm.BCN_X_ANT_FWD:.2f} m, behind the engine) and the "
       f"868/915 MHz one at the empennage quarter-chord (x = {sysm.BCN_X_ANT_TAIL:.2f} m). Both stations "
       "are placeholders that `loft` and `install` must confirm, and the forward one "
       "is co-sited with the existing comms cluster, which is the desense case SWEUKR "
       "s4 says to avoid.")
    behind = sysm.BCN_X_ANT_TAIL - (w["hb"]["aft"] * MAC + pd.X_MAC_LE)
    print(f"    the tail antenna sits {behind:.2f} m behind the aft CG. The CG budget has "
          f"{st['slack_tail_lat']*1000:.0f} g of slack at that station on the lattice")
    print(f"    ({st['slack_tail_hb']*1000:.0f} g handbook) BEFORE the beacon, against "
          f"{sysm.BCN_MASS_ANT_868*1000:.0f} g of antenna: on its own it would consume the budget.")
    print(f"    The forward parts pay it back here ({sysm.BEACON_MASS*1000 - sysm.BCN_MASS_ANT_868*1000:.0f} g at "
          f"x <= {sysm.BCN_X_ANT_FWD:.2f} m), so the net is "
          f"{(w['lat']['sm_aft']-wo['lat']['sm_aft'])*100:+.3f} points, but that is arithmetic about three placeholder")
    print(f"    stations and not a design. Putting the tail antenna on the wing instead "
          f"(x = {st['wingtip_variant']['x']:.2f} m) gives {st['wingtip_variant']['lat']['sm_aft']*100:.3f}% "
          f"on the lattice ({(st['wingtip_variant']['lat']['sm_aft']-w['lat']['sm_aft'])*100:+.3f} points)")
    print(f"    and is untested for flutter.")
    return st


# ═══════════════════════════════════════════════════ 2. THE RELEASE GATE
PERMIT = "PERMIT"
BLOCK = "BLOCK_FRIENDLY"
HOLD = "HOLD_NO_PICTURE"
NO_PICTURE_POLICIES = ("HOLD", "PERMIT")


def gate_latency_s():
    """Time between the gate being evaluated and the store leaving the latch.

    One sequencer scan plus the latch travel `sys` already carries. A friendly who
    enters the keep-out inside this interval is invisible to the decision."""
    return GATE_CYCLE_S + sysm.RELEASE_PULL_S


def keepout_inflation_m(contact_age_s=0.0, contact_err_m=0.0, v_ac=V_CR):
    """What must be added to the contact's range before comparing it with the
    fratricide radius: the aircraft's own travel through the gate latency, the
    contact's position error, and how far a contact of that age could have moved.
    These are the terms THIS package can compute; the radius itself is doctrine."""
    return (v_ac * gate_latency_s() + contact_err_m + V_FRIEND_MAX * contact_age_s)


def release_decision(contacts, picture_age_s, r_fratricide_m=None,
                     no_picture="HOLD", v_ac=V_CR):
    """The identification gate on the release path.

    contacts       iterable of dicts: dist_m (to the release footprint),
                   age_s, pos_err_m, confirmed_ours (bool)
    picture_age_s  age of the newest picture the aircraft holds, None if none
    r_fratricide_m the doctrinal keep-out radius — REQUIRED, there is no default

    Rules, in order:
      1. A confirmed-ours contact whose range, reduced by every uncertainty term,
         is inside the radius BLOCKS. A STALE contact keeps blocking: age widens
         the circle, it never clears it (the same rule F.LE-IFF applies to stale
         vouches — they keep inhibiting and never expire into permission).
      2. With no picture, or one older than the window, the answer is the
         owner's policy: HOLD (default, fail-closed) or PERMIT.
      3. Otherwise PERMIT.
    Unconfirmed contacts never clear a block and never cause one.
    """
    if r_fratricide_m is None:
        raise ValueError("R_FRATRICIDE_M has no value: it is a doctrinal input "
                         "(AP.3 s5) and this package does not set it")
    if no_picture not in NO_PICTURE_POLICIES:
        raise ValueError(no_picture)
    for c in contacts or ():
        if not c["confirmed_ours"]:
            continue
        reach = (c["dist_m"] - keepout_inflation_m(c["age_s"], c["pos_err_m"], v_ac))
        if reach <= r_fratricide_m:
            return BLOCK
    if picture_age_s is None or picture_age_s > PICTURE_WINDOW_S:
        return HOLD if no_picture == "HOLD" else PERMIT
    return PERMIT


def release_chain(cmd, armed, gate_ok, gate_on_a, gate_on_b):
    """Release outcome of one bay with two independent paths (sys: 'two
    independent release paths per bay'). A path fires if commanded, armed and, if
    the gate is wired into it, the gate is clear. EITHER path releases the store."""
    a = cmd and armed and (gate_ok or not gate_on_a)
    b = cmd and armed and (gate_ok or not gate_on_b)
    return a or b


def wiring_bypass_table():
    """For each way of wiring the gate, count the commanded-and-armed states in
    which the gate says BLOCK and the store releases anyway."""
    rows = []
    for tag, ga, gb in (("operator display only (no path)", False, False),
                        ("gate on path A only", True, False),
                        ("gate on path B only", False, True),
                        ("gate in series with BOTH paths", True, True)):
        bypass = 0
        for cmd, armed in itertools.product((False, True), repeat=2):
            if cmd and armed and release_chain(cmd, armed, False, ga, gb):
                bypass += 1
        # and the other failure: a clear gate that still blocks, for availability
        rows.append((tag, bypass))
    return rows


def gate_report():
    _hdr(2, "THE RELEASE GATE (handover 4.2)")
    _p("A confirmed-ours return inside the fratricide radius must block release "
       "in code. The handover asks whether the gate is wired to the release path "
       "and not only to the operator's display. The answer for this package is "
       "that it was wired to neither: `sys` carries two independent release paths "
       "per bay and a safe/arm circuit, and none of them reads an identification "
       "state. What follows is the requirement, the decision logic the flight "
       "code runs, and a check of where in the chain the gate has to sit.")

    print(f"\n  WHERE IT HAS TO SIT — release outcome with the gate saying BLOCK")
    print(f"    {'wiring':<40}{'blocked states that still release':>38}")
    for tag, n in wiring_bypass_table():
        print(f"    {tag:<40}{n:>38d}")
    _p("Two independent paths are a redundancy for release SUCCESS, so a gate on "
       "one path is bypassed by the other. Only a gate in series with both — in "
       "practice, in the common arm/enable ahead of the split, which is the "
       "circuit `sys` already monitors — leaves no commanded state that releases "
       "through a block. A gate that only drives the display is not a gate.")

    print(f"\n  WHAT THIS PACKAGE CAN COMPUTE OF THE KEEP-OUT")
    lat = gate_latency_s()
    print(f"    sequencer scan {GATE_CYCLE_S*1000:.0f} ms (ASSUMED) + latch travel {sysm.RELEASE_PULL_S*1000:.0f} ms"
          f" (`sys`, ASSUMED) = {lat*1000:.0f} ms of gate latency")
    print(f"    aircraft travel in that time at {V_CR:.2f} m/s        {V_CR*lat:8.1f} m")
    print(f"    {'contact age s':>14}{'+ position err m':>18}{'inflation m':>14}")
    for age, err in ((0.0, 5.0), (2.0, 5.0), (10.0, 10.0), (PICTURE_WINDOW_S, 10.0)):
        print(f"    {age:14.1f}{err:18.1f}{keepout_inflation_m(age, err):14.1f}")
    _p(f"R_FRATRICIDE_M has no value and the decision function raises if called "
       f"without one. Whatever the doctrinal radius is, the keep-out the flight "
       f"code must test is that radius PLUS the inflation above: at a {PICTURE_WINDOW_S:.0f} s "
       f"old contact the friendly could have moved {V_FRIEND_MAX*PICTURE_WINDOW_S:,.0f} m "
       f"at the assumed {V_FRIEND_MAX:.0f} m/s, which is why age widens a block "
       f"and never lifts one. The beacon period is {sysm.BCN_PERIOD_S:.0f} s, so a healthy contact is never "
       f"older than a few seconds.", indent=4)

    print(f"\n  POLICY INPUTS THE OWNER MUST SET (this module takes neither silently)")
    print(f"    D-ID-1  R_FRATRICIDE_M                     doctrinal radius, no default")
    print(f"    D-ID-2  behaviour with no / stale picture   HOLD (fail-closed, the default here)"
          f" or PERMIT")
    _p("HOLD means a jammed or severed picture link stops every release; PERMIT "
       "means it removes the gate exactly when the radio environment is worst. "
       "That is a trade between fratricide and mission failure and it is the "
       "owner's. The default is fail-closed, matching the rule AP.2 sets for the "
       "26E-LE, and it is one argument.", indent=4)

    print(f"\n  REQUIREMENTS")
    for rid, txt in REQUIREMENTS:
        if rid.startswith("R-ID-REL"):
            print(f"    {rid}")
            _p(txt, indent=8)


# ═══════════════════════════════════════════ 3. SEPARATION TIMING (4.3)
def tandem_min_interval_s():
    """Smallest interval, on cav's own grid, at which the tandem pair clears
    cav's stated miss gate. Same bays, same 6-DOF release, same gate."""
    if "ripple" in _CACHE:
        return _CACHE["ripple"]
    res = {b: _quiet(cav.separation_6dof, bay=b) for b in range(4)}
    aft, fwd = res[2], res[0]
    grid = (0.0, 0.05, 0.10, 0.20, 0.40, 0.60)
    rows, first = [], None
    for dt in grid:
        d, t = cav.pair_separation(aft, fwd, 2, 0, dt)
        rows.append((dt, d, t))
        if first is None and d >= cav.MISS_GATE:
            first = dt
    a, b = res[2], res[3]
    d_abreast = cav.pair_separation(a, b, 2, 3, 0.0)[0]
    _CACHE["ripple"] = dict(rows=rows, first=first, abreast=d_abreast,
                            gate=cav.MISS_GATE)
    return _CACHE["ripple"]


def settle_times():
    """Time for the carrier's short-period response to settle to 2% after a
    release step, 4 / (zeta * wn), over dyn's cruise conditions and every
    load-out the release can leave. A LOWER bound on the settle time of the
    whole transient (it ignores the elevator re-trim and the phugoid)."""
    if "settle" in _CACHE:
        return _CACHE["settle"]
    rows = []
    for c in _quiet(dyn.sweep):
        if c["fc"].tag != "cruise":
            continue
        sp = c["lm"]["sp"]
        rows.append((c["fc"].loadout.code, c["fc"].loadout.tag, sp["wn"], sp["zeta"],
                     4.0 / (sp["zeta"] * sp["wn"])))
    _CACHE["settle"] = rows
    return rows


def separation_symbols():
    """(SEPARATION_SPACING_S, SEPARATION_SETTLE_S): the values this package
    computes for the two symbols AP.3 holds with no value."""
    rp = tandem_min_interval_s()
    st = settle_times()
    spacing = rp["first"]
    # after the FIRST pair leaves the aircraft is in the half-stores state; the
    # settle that matters before the second pair is that one, and the larger of
    # the two post-release states is carried
    post = [r for r in st if r[0] in ("2S/fw", "0S")]
    settle = max(r[4] for r in post)
    return spacing, settle


def separation_report():
    _hdr(3, "SEPARATION TIMING (handover 4.3)")
    _p("AP.3 carries SEPARATION_SETTLE_S and SEPARATION_SPACING_S as symbols with "
       "no value. The handover says nothing computes them and that they need "
       "tunnel or sled work. That is true of the numbers the flight code should "
       "finally fly. It is not true that the package has nothing to say: `cav` "
       "already releases the stores in 6-DOF and `dyn` already has the carrier's "
       "short period, so each symbol has an analysis value, and each is a LOWER "
       "bound that a test is only allowed to raise.")
    rp = tandem_min_interval_s()
    print(f"\n  SPACING — tandem stations, `cav`'s 6-DOF release, gate {rp['gate']:.2f} m centre to centre")
    print(f"    {'interval ms':>12}{'min separation m':>20}{'at t s':>9}  verdict")
    for dt, d, t in rp["rows"]:
        v = "clear" if d >= rp["gate"] else ("inside the gate" if d >= 2 * cav.R_STORE
                                             else "CONTACT POSSIBLE")
        print(f"    {dt*1000:12.0f}{d:20.3f}{t:9.2f}  {v}")
    print(f"    abreast pair, released together      {rp['abreast']:.3f} m minimum"
          f" — may be, and should be, simultaneous")
    spacing, settle = separation_symbols()
    print(f"\n  SETTLE — carrier short-period 2% settling, 4 / (zeta wn), at cruise")
    print(f"    {'load-out':<28}{'wn rad/s':>10}{'zeta':>8}{'settle s':>10}")
    for code, tag, wn, ze, ts in settle_times():
        mark = "  <- the state a release leaves" if code in ("2S/fw", "0S") else ""
        print(f"    {tag:<28}{wn:10.2f}{ze:8.3f}{ts:10.2f}{mark}")
    print(f"\n    SEPARATION_SPACING_S  >= {spacing:.2f} s   between tandem stations (`cav`)")
    print(f"    SEPARATION_SETTLE_S   >= {settle:.2f} s   after a pair leaves, before the next release")
    _p("The mapping of these two to AP.3's symbols is MINE: AP.3 is not in the "
       "files this package was given, so SPACING is read as the tandem ripple "
       "interval and SETTLE as the time before a step's CG row may be trusted. "
       "If AP.3 defines either differently the computation changes, not the "
       "method. Neither covers wake or store-to-store effects beyond `cav`'s "
       "gate, there is no CFD or tunnel behind either, and `cav` itself states "
       "the store's mass distribution is assumed. REQUIREMENT R-ID-SEP-1: a sled "
       "or drop test shall confirm the spacing, and the flight code takes the "
       "LARGER of the analysis value and the test value.", indent=4)


# ═══════════════════════════════════════════ 4. THE CG LOOKUP TABLE (4.4)
BAYS = cav.BAY_STATIONS            # (name, x m, y m) per bay, +y starboard
NOMINAL_STEPS = (("0 all four aboard", (0, 1, 2, 3)),
                 ("1 aft pair released", (0, 1)),
                 ("2 all released", ()))


def fuel_bands():
    lo, hi = rec.FUEL_RESERVE, pd.FUEL_MASS
    return [lo + (hi - lo) * i / (N_FUEL_BANDS - 1) for i in range(N_FUEL_BANDS)]


def _dry():
    items = ms.statement()
    dry = [(m, a) for g, _, m, a, _, _ in items if g != "USEFUL LOAD"]
    return sum(m for m, _ in dry), sum(m * a for m, a in dry)


def cg_row(aboard, fuel):
    """Mass, CG and margins for one (stores aboard, fuel) state."""
    bm, bmom = _dry()
    m = bm + fuel
    mom = bmom + fuel * install.X_FUEL
    ymom = 0.0
    for i in aboard:
        m += pd.STORE_MASS
        mom += pd.STORE_MASS * BAYS[i][1]
        ymom += pd.STORE_MASS * BAYS[i][2]
    x = mom / m
    f = (x - ms.X_MAC_LE) / MAC
    y = ymom / m
    x_np_hb = sd.neutral_point()[0]
    x_np_lat = sd.neutral_point(_dw_adjudicated())[0]
    de, _cl = cav.elevator_deg(V_CR, pd.RHO_CR, m, f, x_np_hb)
    return dict(aboard=tuple(aboard), fuel=fuel, mass=m, x=x, cg=f, y=y,
                sm_hb=x_np_hb - f, sm_lat=x_np_lat - f, de=de,
                ok_aft=(x_np_lat - f) >= SM_GATE,
                ok_fwd=(x_np_hb - f) <= ms.SM_GATE_HI)


def cg_table():
    """Nominal table (step x fuel band) and the fault table (every subset)."""
    if "cgt" in _CACHE:
        return _CACHE["cgt"]
    bands = fuel_bands()
    nominal = []
    for si, (label, ab) in enumerate(NOMINAL_STEPS):
        for bi, fu in enumerate(bands):
            r = cg_row(ab, fu)
            r.update(step=si, band=bi, label=label)
            nominal.append(r)
    fault = []
    for k in range(5):
        for ab in itertools.combinations(range(4), k):
            for bi, fu in enumerate(bands):
                r = cg_row(ab, fu)
                r.update(band=bi, label="aboard " + ("".join(str(i + 1) for i in ab) or "none"))
                fault.append(r)
    _CACHE["cgt"] = dict(bands=bands, nominal=nominal, fault=fault)
    return _CACHE["cgt"]


def cg_lookup(rows, aboard, fuel_kg):
    """Conservative table lookup with NO interpolation.

    Select the two bands that bracket `fuel_kg` and return, field by field, the
    worse of the two: lowest aft margin, highest forward CG excursion. The state
    is linear between bands, so the worse end bounds every point between them.
    Outside the table it returns the nearest band (a fuel state below reserve is
    a fault the caller must treat as one)."""
    bands = sorted(set(r["fuel"] for r in rows))
    sel = [r for r in rows if r["aboard"] == tuple(aboard)]
    lo = max([b for b in bands if b <= fuel_kg], default=bands[0])
    hi = min([b for b in bands if b >= fuel_kg], default=bands[-1])
    two = [r for r in sel if r["fuel"] in (lo, hi)]
    return dict(sm_lat=min(r["sm_lat"] for r in two),
                sm_hb=min(r["sm_hb"] for r in two),
                cg_max=max(r["cg"] for r in two),
                cg_min=min(r["cg"] for r in two),
                mass=max(r["mass"] for r in two),
                y_abs=max(abs(r["y"]) for r in two))


def cg_table_csv():
    """The table as text, for the generator to write beside the page."""
    t = cg_table()
    cols = ("kind", "step_or_state", "stores_aboard", "fuel_kg", "mass_kg", "x_cg_m",
            "cg_pct_mac", "y_cg_mm", "sm_aft_handbook_pct", "sm_aft_lattice_pct",
            "elevator_trim_deg", "aft_gate_ok", "fwd_limit_ok")
    out = [",".join(cols)]
    for kind, rows in (("nominal", t["nominal"]), ("fault", t["fault"])):
        for r in rows:
            out.append(",".join([
                kind, r["label"].replace(",", ";"),
                "".join(str(i + 1) for i in r["aboard"]) or "-",
                f"{r['fuel']:.3f}", f"{r['mass']:.3f}", f"{r['x']:.4f}",
                f"{r['cg']*100:.3f}", f"{r['y']*1000:.2f}", f"{r['sm_hb']*100:.3f}",
                f"{r['sm_lat']*100:.3f}", f"{r['de']:.3f}",
                str(r["ok_aft"]).lower(), str(r["ok_fwd"]).lower()]))
    return "\n".join(out) + "\n"


def cg_table_report():
    _hdr(4, "THE CG LOOKUP TABLE (handover 4.4)")
    _p("The flight code must not re-derive the balance closure, and this package "
       "should hand it the answer. The table below is indexed by release step "
       "and fuel band for the nominal aft-pair-first ripple, and a second table "
       "covers every other set of stores that could be aboard (all sixteen subsets) so a "
       "hung store or a forward-pair-first release is a lookup too. Both are "
       "written to out/ as CSV by the page generator. Mass and arms are `mass`'s "
       "composed statement, beacon included; the neutral points are the "
       "handbook and the adjudicated lattice; the aft gate is judged on the "
       "lattice because that is the end the package has adjudicated.")
    t = cg_table()
    print(f"\n  fuel bands (kg): " + "  ".join(f"{b:.2f}" for b in t["bands"]))
    print(f"\n  {'step':<24}{'fuel kg':>8}{'mass kg':>9}{'CG %MAC':>9}{'SM hb %':>9}"
          f"{'SM lat %':>10}{'de deg':>8}  gate")
    for r in t["nominal"]:
        flag = "ok" if (r["ok_aft"] and r["ok_fwd"]) else "FAILS"
        print(f"  {r['label']:<24}{r['fuel']:8.2f}{r['mass']:9.3f}{r['cg']*100:9.2f}"
              f"{r['sm_hb']*100:9.2f}{r['sm_lat']*100:10.2f}{r['de']:8.2f}  {flag}")
    bad = [r for r in t["nominal"] if not (r["ok_aft"] and r["ok_fwd"])]
    print(f"\n  nominal rows outside the gate: {len(bad)} of {len(t['nominal'])}")
    for r in bad:
        why = []
        if not r["ok_aft"]:
            why.append(f"aft margin {r['sm_lat']*100:.2f}% < {SM_GATE*100:.0f}% on the lattice")
        if not r["ok_fwd"]:
            why.append(f"forward margin {r['sm_hb']*100:.2f}% > {ms.SM_GATE_HI*100:.0f}%")
        print(f"    {r['label']}, fuel {r['fuel']:.2f} kg: {'; '.join(why)}")

    f = t["fault"]
    n_bad = sum(1 for r in f if not (r["ok_aft"] and r["ok_fwd"]))
    worst_y = max(f, key=lambda r: abs(r["y"]))
    worst_aft = min(f, key=lambda r: r["sm_lat"])
    print(f"\n  FAULT TABLE — every subset of stores, {len(f)} rows, {n_bad} outside the gate")
    fails = {}
    for r in f:
        if not (r["ok_aft"] and r["ok_fwd"]):
            k = "".join(str(i + 1) for i in r["aboard"]) or "none"
            fails.setdefault(k, []).append(r)
    print(f"    {'aboard':<8}{'bands failing':>15}{'worst aft margin %':>21}   state")
    for k, rr in sorted(fails.items()):
        w_ = min(rr, key=lambda r: r["sm_lat"])
        print(f"    {k:<8}{len(rr):>12d}/{N_FUEL_BANDS}{w_['sm_lat']*100:21.2f}   "
              f"{'aft pair hung after the forward pair left' if k == '34' else 'see table'}")
    print(f"    least aft margin   {worst_aft['sm_lat']*100:6.2f}%  with {worst_aft['label']}, fuel {worst_aft['fuel']:.2f} kg")
    print(f"    largest lateral CG {abs(worst_y['y'])*1000:6.1f} mm  with {worst_y['label']}, fuel {worst_y['fuel']:.2f} kg"
          f"  -> {pd.STORE_MASS*G0*abs(BAYS[0][2]):.1f} N m of rolling moment per hung store at its bay")
    _p("The lateral column is the store-only offset about the keel. It is a "
       "hung-store trim demand, not a controllability result: whether the "
       "ailerons hold it is `dyn`'s question and nothing here answers it. "
       "REQUIREMENT R-ID-CG-2.", indent=4)

    print(f"\n  LOOKUP RULE — no interpolation, worst of the two bracketing bands")
    worst = 0.0
    for k in range(0, 41):
        fu = t["bands"][0] + (t["bands"][-1] - t["bands"][0]) * k / 40
        for _lab, ab in NOMINAL_STEPS:
            ex = cg_row(ab, fu)
            lk = cg_lookup(t["fault"], ab, fu)
            assert lk["sm_lat"] <= ex["sm_lat"] + 1e-12, (ab, fu)
            assert lk["cg_max"] >= ex["cg"] - 1e-12, (ab, fu)
            worst = max(worst, ex["sm_lat"] - lk["sm_lat"])
    print(f"    checked at 41 fuel states x 3 steps against the exact answer: the lookup is never optimistic;")
    print(f"    its largest conservatism is {worst*100:.3f} points of aft static margin.")
    print(f"    The flight code selects the row by (stores aboard, fuel) and never"
          f" evaluates the closure.")
    print(f"    The table is a function of the composed statement, so it is regenerated on EVERY"
          f" mass change;")
    print(f"    the generator writes it beside the page and the build treats a stale copy as a failure.")


# ═════════════════════════ 5. EMPTY AND STUCK-OPEN BAYS (4.5)
def bay_cases():
    """Radius for each count of bays still open on the return leg.

    The published polar charges the return leg for FOUR open cavities (`pd`'s
    'open bays' term, which `mass.polar(bays='empty')` reads). That is already
    the worst case a door could leave. What the package never priced is the
    other end: bays FAIRED over, and the cases between. Doors are not in the
    design; `sig` prices a set at the mass shown, and this module prices what a
    door that fails to close costs against one that works.
    """
    if "bays" in _CACHE:
        return _CACHE["bays"]
    rho, _, mu = pd.isa(H_CR)
    cd0_clean, k, _e, parts = pd.drag_polar(V_CR, rho, mu, stores=False)
    cd_open_all = parts["open bays"]
    cd_faired = cd0_clean - cd_open_all
    cavd = _quiet(cav.cavity_drag_empty, V_CR, rho, mu)
    cd_open_cav = pd.STORES_N * cavd["dCD0"]
    sg = _quiet(sig.mitigations)
    m0 = ms.mtow()
    rows = []
    for n_open in range(pd.STORES_N + 1):
        cd0 = cd_faired + cd_open_all * n_open / pd.STORES_N
        rows.append(dict(n_open=n_open, cd0=cd0))
    _CACHE["bays"] = dict(rows=rows, cd_faired=cd_faired, cd_open_all=cd_open_all,
                          cd_open_cav=cd_open_cav, k=k, m_door=sg["m_door"],
                          vol_bay=cav.L_CAV * cav.W_CAV * cav.D_CAV * 1000.0,
                          m0=m0)
    return _CACHE["bays"]


def bay_radius(n_open, hung=False):
    """Out-and-back radius with `n_open` open bays on the return leg, from the
    integrator that publishes the radius. Implemented by overriding the empty-bay
    zero-lift drag for the duration of one call and restoring it."""
    b = bay_cases()
    if hung:
        return ms.mission(ms.mtow(), store_release=False)["radius_km"]
    target = b["rows"][n_open]["cd0"]
    orig = ms.polar

    def patched(V, h, store_model="cav", geom="loft", bays="loaded"):
        cd0, k, e, parts = orig(V, h, store_model, geom, bays)
        if bays == "empty":
            delta = target - cd0
            parts = dict(parts)
            parts["open bays"] = parts.get("open bays", 0.0) + delta
            cd0 = cd0 + delta
        return cd0, k, e, parts

    ms.polar = patched
    try:
        return ms.mission(ms.mtow())["radius_km"]
    finally:
        ms.polar = orig


def bay_report():
    _hdr(5, "EMPTY AND STUCK-OPEN BAYS (handover 4.5)")
    b = bay_cases()
    _p(f"The handover quotes an empty recess at 0.00209 of C_D0 for the whole "
       f"return leg. Reproduced: `cav` builds {b['cd_open_cav']:.5f} for the FOUR "
       f"bays together ({b['cd_open_cav']/pd.STORES_N:.5f} each) and `pd` carries "
       f"{b['cd_open_all']:.5f}. The quoted figure is the four-bay total, not one "
       f"recess, and the bay volume this package computes is {b['vol_bay']:.1f} L "
       f"each, not 4.1 L. The drag figure stands; the litre figure does not match "
       f"anything here.")
    _p("THE PUBLISHED RADIUS ALREADY CARRIES THE STUCK-OPEN CASE. The design has "
       "no doors, so every return leg in this package is flown with all four bays "
       "open. A door that fails open therefore costs nothing against the "
       "published number; what a door WORKING is worth is the new information. "
       "Hung stores are a different failure and are priced last.")
    rows = []
    for r in b["rows"]:
        rows.append((r["n_open"], r["cd0"], bay_radius(r["n_open"])))
    base = [x for x in rows if x[0] == pd.STORES_N][0]
    print(f"\n  {'bays open on return':<22}{'CD0 return':>12}{'radius km':>11}{'vs published':>14}")
    for n, cd0, rad in rows:
        tag = "  <- the published case (no doors)" if n == pd.STORES_N else (
              "  <- doors fitted, all work" if n == 0 else "")
        print(f"  {n:<22d}{cd0:12.5f}{rad:11.2f}{rad-base[2]:+14.2f}{tag}")
    rh = bay_radius(0, hung=True)
    print(f"  {'all stores hung':<22}{'(loaded)':>12}{rh:11.2f}{rh-base[2]:+14.2f}"
          f"  <- no release, no turn-point drop")
    gain = rows[0][2] - base[2]
    print(f"\n    doors add {b['m_door']:.2f} kg (`sig`) and buy {gain:+.2f} km"
          f" ({gain/base[2]:+.1%}) on the radius with every door working;"
          f" each door stuck open gives back {gain/pd.STORES_N:.2f} km.")
    print(f"    the radius with all stores hung is {rh:.1f} km: the mission cannot be flown home at the"
          f" published radius without releasing.")
    _p("REQUIREMENT R-ID-OPS-1: the flight-manual abort range with stores "
       "aboard is the 'all stores hung' row, not the published radius. The "
       "mass cost of the doors is not included in the door rows above, because "
       "the radius at the heavier mass is a second-order change and `sig` owns "
       "the trade.", indent=4)


# ═════════════════════════ 6. JETTISON UNDER ENGINE-OUT (4.6)
def jettison_state():
    if "jet" in _CACHE:
        return _CACHE["jet"]
    m_all = ms.mtow()
    m_empty_of_stores = m_all - pd.STORE_MASS_TOTAL
    out = {}
    for tag, m, bays in (("stores aboard", m_all, "loaded"),
                         ("stores jettisoned", m_empty_of_stores, "empty")):
        cd0, k, _e, _p_ = ms.polar(V_CR, H_CR, bays=bays)
        ld = 0.5 * math.sqrt(1.0 / (k * cd0))
        cl = math.sqrt(cd0 / k)
        rho_m = pd.isa(H_CR / 2)[0]
        v = math.sqrt(2.0 * m * G0 / (rho_m * pd.S_REF * cl))
        out[tag] = dict(m=m, cd0=cd0, ld=ld, v=v, sink=v / ld,
                        range_km=ld * H_CR / 1000.0, time_s=H_CR / (v / ld))
    can = _quiet(rec.canopy_report)
    cds = can["cd_s"]
    bag = rec.airbag_design(rec.terminal_speed(cds))
    v_ab = rec.terminal_speed(cds, m=rec.M_REC_ABORT)
    ab = rec.airbag_design(v_ab, m=rec.M_REC_ABORT)
    n_ab = ab["v_td"] ** 2 / (2 * bag["stroke"] * G0)
    dep = _quiet(rec.deployment_report, can)[0]
    env = _quiet(rec.envelope_report, can, dep)
    out["rec"] = dict(stroke=bag["stroke"], n_abort=n_ab, v_ab=v_ab,
                      v_nom=rec.terminal_speed(cds), h_min=env["h_min"],
                      stroke_abort=ab["stroke"], m_abort=rec.M_REC_ABORT)
    spacing, settle = separation_symbols()
    out["seq_s"] = spacing + settle
    _CACHE["jet"] = out
    return out


def fall_footprint_m(h_agl, v_ac=V_CR):
    """Horizontal distance a released store travels from height h, NO drag:
    an upper bound on its range, and a LOWER bound on its time of fall."""
    t = math.sqrt(2.0 * h_agl / G0)
    return v_ac * t, t


JET_ALT_MARGIN = 1.5        # ASSUMED factor on the altitude the sequence costs


def jettison_decision(alt_agl_m, engine_out, gate_state, recovery_area_in_glide,
                      h_decision_m=None, override_authorised=False):
    """Flight-code decision for the stores after an engine failure.

    Returns one of:
      CONTINUE                 not an engine-out, nothing to decide
      GLIDE_HOLD               engine-out, stores kept, still above the decision
                               altitude and a recovery area is reachable
      JETTISON                 release the stores (both pairs, ripple per the
                               separation symbols) and then deploy
      JETTISON_BLOCKED_GLIDE   gate says BLOCK: do not release; keep gliding for
                               a clear footprint while altitude allows
      DEPLOY_STORES_ABOARD     last resort: out of altitude with the gate still
                               BLOCKing and no authorised override — recovery
                               with stores aboard, which `rec` rates a structural
                               failure of the airbag and an emergency-only case
    `gate_state` is release_decision()'s verdict for the intended footprint.
    The override flag is doctrine input D-ID-3."""
    if not engine_out:
        return "CONTINUE"
    j = jettison_state()
    h_dec = h_decision_m if h_decision_m is not None else decision_altitude_m()
    if alt_agl_m > h_dec and recovery_area_in_glide and gate_state != BLOCK:
        return "GLIDE_HOLD"
    if gate_state in (PERMIT, HOLD) or override_authorised:
        return "JETTISON"
    if alt_agl_m > j["rec"]["h_min"] * JET_ALT_MARGIN:
        return "JETTISON_BLOCKED_GLIDE"
    return "DEPLOY_STORES_ABOARD"


def decision_altitude_m():
    """The altitude at which the stores must already be on their way: `rec`'s
    minimum safe recovery height, plus the altitude the jettison sequence costs
    in the engine-out glide, with a stated margin."""
    j = jettison_state()
    sink = j["stores aboard"]["sink"]
    return (j["rec"]["h_min"] + sink * j["seq_s"]) * JET_ALT_MARGIN


def jettison_report():
    _hdr(6, "STORE JETTISON UNDER ENGINE-OUT (handover 4.6)")
    j = jettison_state()
    a, s = j["stores aboard"], j["stores jettisoned"]
    r = j["rec"]
    _p("The handover calls this doctrine. Part of it is: whether a store may be "
       "dropped on a given footprint is not an airframe question. But the "
       "airframe forces more than the handover assumes, and `rec` has already "
       "written it down: recovery with the stores still aboard FAILS the airbag.")
    print(f"\n  WHAT THE AIRFRAME FORCES (`rec`, airbag, section 8)")
    print(f"    descent rate under the parachute   {r['v_nom']:6.2f} m/s clean   {r['v_ab']:6.2f} m/s with stores aboard")
    print(f"    airbag stroke sized for the clean case          {r['stroke']*1000:6.0f} mm")
    print(f"    stores aboard, same stroke:  {r['n_abort']:.2f} g at touchdown against the {sd.N_LIMIT_POS:.2f} g limit"
          f"  -> {r['n_abort']/sd.N_LIMIT_POS - 1:+.0%}")
    print(f"    stroke the stores-aboard case would need         {r['stroke_abort']*1000:6.0f} mm"
          f"  (does not fit under the {pd.H_FUSE:.2f} m fuselage)")
    print(f"    => stores-before-recovery is a design requirement, not a doctrinal preference.")
    _p("What is left to doctrine is WHERE and WHEN, and the engine-out numbers "
       "say how much room there is.", indent=4)

    print(f"\n  ENGINE-OUT GLIDE FROM {H_CR:,.0f} m (power off, propeller drag NOT modelled — no module has it)")
    print(f"    {'':<20}{'mass kg':>9}{'L/D':>8}{'best-glide m/s':>16}{'sink m/s':>10}{'range km':>10}{'time min':>10}")
    for tag in ("stores aboard", "stores jettisoned"):
        x = j[tag]
        print(f"    {tag:<20}{x['m']:9.2f}{x['ld']:8.2f}{x['v']:16.2f}{x['sink']:10.2f}"
              f"{x['range_km']:10.1f}{x['time_s']/60:10.1f}")
    print(f"    jettisoning at once buys {s['range_km']-a['range_km']:+.1f} km of glide"
          f" ({s['range_km']/a['range_km']-1:+.1%}) and {(s['time_s']-a['time_s'])/60:+.1f} min,"
          f" because the open bays cost less than the stores did.")

    print(f"\n  WHAT A DROP FROM ALTITUDE COSTS IN FOOTPRINT (no drag: range is an upper bound)")
    print(f"    {'drop height m':>14}{'fall time s':>13}{'travel m':>10}")
    for h in (r["h_min"], 3 * r["h_min"], 500.0, H_CR):
        d, t = fall_footprint_m(h)
        print(f"    {h:14.0f}{t:13.1f}{d:10.0f}")
    print(f"    the sequence itself (spacing + settle, section 3) takes {j['seq_s']:.2f} s and costs"
          f" {j['seq_s']*a['sink']:.1f} m of altitude in the glide")

    hd = decision_altitude_m()
    print(f"\n  DECISION ALTITUDE")
    print(f"    `rec` minimum safe recovery height     {r['h_min']:7.1f} m AGL (from a V_D upset)")
    print(f"    + sequence loss x margin {JET_ALT_MARGIN:.1f}                {hd:7.1f} m AGL  = the altitude by which the release"
          f" must have STARTED")
    _p("PROPOSED POLICY (for the owner's sign-off, D-ID-3): after an engine "
       "failure, glide with the stores aboard toward a recovery area while "
       "above the decision altitude and while one is reachable; release both "
       "pairs through the identification gate as soon as either condition "
       "fails; if the gate blocks, keep gliding for a clear footprint while "
       "altitude lasts; at the floor, release over an authorised override or "
       "deploy with the stores aboard and accept the airbag failure. "
       "The first branch is the one that matters: the stores are a mission "
       "asset and a late drop keeps the footprint near the recovery area at "
       "a cost of only the glide ratio the stores spoil. An early drop from "
       f"{H_CR:,.0f} m buys {s['range_km']-a['range_km']:.1f} km and puts the stores "
       f"up to {fall_footprint_m(H_CR)[0]:,.0f} m from the point of release.", indent=4)
    print(f"\n  DECISION FUNCTION — test vectors the flight code must reproduce")
    vec = [
        ("not an engine-out", 2000.0, False, PERMIT, True),
        ("engine-out, high, area in glide", 2000.0, True, PERMIT, True),
        ("engine-out, high, no area in glide", 2000.0, True, PERMIT, False),
        ("engine-out, at the floor, gate clear", hd * 0.9, True, PERMIT, True),
        ("engine-out, high, gate BLOCKS", 2000.0, True, BLOCK, True),
        ("engine-out, at the floor, gate BLOCKS", hd * 0.9, True, BLOCK, True),
        ("engine-out, below rec minimum, BLOCKS", r["h_min"] * 0.5, True, BLOCK, True),
    ]
    for lab, alt, eo, gs, area in vec:
        print(f"    {lab:<42}{alt:8.0f} m  gate {gs:<16}-> "
              f"{jettison_decision(alt, eo, gs, area)}")
    print(f"\n  REQUIREMENTS")
    for rid, txt in REQUIREMENTS:
        if rid.startswith("R-ID-JET"):
            print(f"    {rid}")
            _p(txt, indent=8)


# ═════════════════════════════════════════════════ REQUIREMENTS AND FINDINGS
REQUIREMENTS = [
    ("R-ID-BCN-1",
     "Every 26-M carries the SWEUKR option-C beacon. Its mass, its stations and "
     "its electrical load are booked in `sys` and `mass`, never typed elsewhere, "
     "and the first unit built replaces the ASSUMED masses with weighed ones."),
    ("R-ID-BCN-2",
     "The two external antennas shall be separated in x and in side, away from the "
     "existing comms cluster, with the station set by `loft`. The forward one is "
     "behind the propeller disc; the tail one is inside the CG budget stated in "
     "section 1."),
    ("R-ID-REL-1",
     "The identification gate shall be a series element of the common arm/enable "
     "ahead of the split into the two independent release paths, evaluated in the "
     "FCC release sequencer. Wiring it to the operator display only, or to one path "
     "only, is non-compliant (section 2, truth table)."),
    ("R-ID-REL-2",
     "A confirmed-ours contact inside R_FRATRICIDE_M plus the computed inflation "
     "blocks release. Contact age widens the block and never lifts it. With no "
     "picture or a picture older than the window the behaviour is the owner's "
     "(D-ID-2); the default is HOLD."),
    ("R-ID-SEP-1",
     "SEPARATION_SPACING_S and SEPARATION_SETTLE_S take the larger of the analysis "
     "bound in section 3 and a sled or drop measurement. Neither may be lowered "
     "by tuning."),
    ("R-ID-CG-1",
     "The flight code reads mass and CG from the generated table by (stores aboard, "
     "fuel) with the conservative no-interpolation rule. The table is regenerated "
     "on every mass change and the build fails on a stale copy."),
    ("R-ID-CG-2",
     "A hung-store lateral trim demand shall be shown controllable by `dyn` at "
     "every row of the fault table whose lateral CG offset is non-zero."),
    ("R-ID-OPS-1",
     "The flight manual's abort range with stores aboard is the all-stores-hung "
     "radius in section 5. The stuck-open case is the published case: the design "
     "has no doors."),
    ("R-ID-JET-1",
     "Stores shall be released before recovery. Recovery with stores aboard is an "
     "emergency-only case that fails the airbag by the margin in section 6 and "
     "mandates a structural inspection."),
    ("R-ID-JET-2",
     "The jettison decision follows `jettison_decision()` and its test vectors. "
     "The three doctrine inputs (D-ID-1 radius, D-ID-2 no-picture behaviour, "
     "D-ID-3 override) are set by the owner and nowhere in this package."),
]


def upstream_findings():
    st = beacon_state()
    rows = []
    rows.append(("pd",
                 "`pd.MASS_ITEMS` carries no beacon. The composed statement adds "
                 f"{sysm.BEACON_MASS*1000:.0f} g as ADDED content with a zero layer-1 baseline; "
                 "layer 1 should adopt it, at which point the lines become revisions."))
    rows.append(("sys",
                 "The ledger's alternator figure of 389 W is not what the live "
                 f"code produces ({st['alt_req']:.1f} W now, "
                 f"{st['alt_req_without']:.1f} W before the beacon). "
                 "`pd.M_ALTERNATOR_UP` is a typed copy and will drift again."))
    rows.append(("cav",
                 "`cav.drag_polar_corrected(state='faired')` returns the same CD0 as "
                 "'empty_bays' minus its own bay term, i.e. it is NOT faired: it is "
                 "built on `pd.drag_polar(stores=False)`, which already carries the "
                 "open-bay term. A faired polar is `pd`'s clean polar less 'open bays'."))
    rows.append(("handover",
                 "4.5 quotes a 4.1 L recess; this package computes "
                 f"{cav.L_CAV*cav.W_CAV*cav.D_CAV*1000:.1f} L per bay. The 0.00209 C_D0 "
                 "matches the four-bay total."))
    return rows


def upstream_report():
    _hdr(7, "UPSTREAM FINDINGS AND REQUIREMENTS")
    for who, txt in upstream_findings():
        print(f"  {who}")
        _p(txt, indent=6)
    print(f"\n  REQUIREMENTS, all of them")
    for rid, txt in REQUIREMENTS:
        print(f"    {rid}")
        _p(txt, indent=8)
    print(f"\n  DOCTRINE INPUTS this package does not set")
    print(f"    D-ID-1  R_FRATRICIDE_M          (no value; `release_decision()` raises without one)")
    print(f"    D-ID-2  no / stale picture      HOLD or PERMIT")
    print(f"    D-ID-3  blocked jettison override")
    print(f"\n  NOT DONE HERE, because it is another package's")
    print(f"    receiver set for the 26E-LE and 26E (handover 2 and 3), the SWEUKR relay"
          f" envelope (1.1), the K4 mast (5) and Lisa 26 (6).")
    print(f"    The 26-M carries a beacon and is given a picture over C2; whether it also"
          f" carries a receiver is open (below).")


# ════════════════════════════════════════════════════════════════ SELF-CHECK
def selfcheck():
    tol = 1e-9
    # 1. the airtime reproduces SWEUKR's own figure for the same frame
    assert abs(sysm.BCN_AIRTIME_S * 1000 - 226.3) < 0.1, sysm.BCN_AIRTIME_S
    # a 7-symbol sanity limit: SF7/500 kHz, 30 B -> 18.0 ms (SWEUKR rf_math table)
    assert abs(sysm.lora_airtime_s(7, 500e3, 30) * 1000 - 18.0) < 0.1
    # 2. the beacon is in the statement exactly once, and the statement still
    #    reproduces layer 1 with every revision zero
    items = ms.statement()
    names = [r[1] for r in items]
    for n, m, a in sysm.beacon_items():
        assert names.count(n) == 1 and n in ms._ADDED
    assert abs(ms.mtow(ms.l1_baseline_items()) - pd.MTOW) < tol
    assert abs(sum(m for _, m, _ in sysm.beacon_items()) - sysm.BEACON_MASS) < tol
    # 3. the beacon is a load in `sys`'s table, essential, in every phase
    it = [x for x in sysm.ITEMS if x[0].startswith("ID beacon")]
    assert len(it) == 1 and it[0][2] is True
    for ph in sysm.PHASE_NAMES:
        assert abs(it[0][3][ph] - sysm.BCN_P_AVG_W) < tol
    assert sysm.BCN_P_PEAK_W > sysm.BCN_P_AVG_W
    # 4. the gate: refuses without a radius; blocks, never clears, on age
    try:
        release_decision([], 1.0)
        raise AssertionError("gate ran without a doctrinal radius")
    except ValueError:
        pass
    near = dict(dist_m=300.0, age_s=0.0, pos_err_m=5.0, confirmed_ours=True)
    assert release_decision([near], 1.0, 250.0) == PERMIT          # 300 m, 284 m after inflation
    edge = dict(near, dist_m=250.0 + keepout_inflation_m(0.0, 5.0) - 0.01)
    assert release_decision([edge], 1.0, 250.0) == BLOCK           # just inside, after inflation
    edge2 = dict(near, dist_m=250.0 + keepout_inflation_m(0.0, 5.0) + 0.01)
    assert release_decision([edge2], 1.0, 250.0) == PERMIT         # just outside
    inside = dict(dist_m=100.0, age_s=0.0, pos_err_m=5.0, confirmed_ours=True)
    assert release_decision([inside], 1.0, 250.0) == BLOCK
    stale = dict(inside, age_s=PICTURE_WINDOW_S * 2)
    assert release_decision([stale], 1.0, 250.0) == BLOCK          # age never clears
    far = dict(dist_m=1e5, age_s=0.0, pos_err_m=5.0, confirmed_ours=True)
    assert release_decision([far], 1.0, 250.0) == PERMIT
    unconf = dict(inside, confirmed_ours=False)
    assert release_decision([unconf], 1.0, 250.0) == PERMIT         # never causes a block
    assert release_decision([], None, 250.0) == HOLD
    assert release_decision([], None, 250.0, no_picture="PERMIT") == PERMIT
    assert release_decision([], PICTURE_WINDOW_S + 1, 250.0) == HOLD
    # inflation is monotone in every term
    assert keepout_inflation_m(1.0, 5.0) > keepout_inflation_m(0.0, 5.0)
    assert keepout_inflation_m(0.0, 6.0) > keepout_inflation_m(0.0, 5.0)
    # 5. wiring: only the both-paths gate has zero bypass states
    tab = dict(wiring_bypass_table())
    assert tab["gate in series with BOTH paths"] == 0
    assert tab["operator display only (no path)"] > 0
    assert tab["gate on path A only"] > 0 and tab["gate on path B only"] > 0
    # 6. separation: the tandem simultaneous case still fails, the interval clears
    rp = tandem_min_interval_s()
    assert rp["rows"][0][1] < rp["gate"], "simultaneous tandem release must still fail"
    assert rp["first"] is not None and rp["first"] > 0.0
    assert rp["abreast"] > 0.0
    sp, se = separation_symbols()
    assert sp == rp["first"] and se > 0.0
    # settle falls as damping rises: the stores-expended state is better damped
    st = {r[0]: r for r in settle_times()}
    assert st["0S"][3] > st["4S/ff"][3]
    # 7. the CG table: mass conservation, symmetric stores give y = 0, gate flags
    t = cg_table()
    assert len(t["nominal"]) == 3 * N_FUEL_BANDS
    assert len(t["fault"]) == 16 * N_FUEL_BANDS
    r0 = cg_row((0, 1, 2, 3), pd.FUEL_MASS)
    bm, _ = _dry()
    assert abs(r0["mass"] - (bm + pd.FUEL_MASS + pd.STORE_MASS_TOTAL)) < tol
    assert abs(r0["mass"] - ms.mtow()) < tol, (r0["mass"], ms.mtow())
    for r in t["fault"]:
        if set(r["aboard"]) in (set(), {0, 1, 2, 3}, {0, 1}, {2, 3}):
            assert abs(r["y"]) < 1e-12, r["label"]
    r_one = cg_row((0,), pd.FUEL_MASS)
    assert abs(r_one["y"]) > 0.0
    # nominal full state agrees with mass's own envelope (launch row)
    env = ms.envelope_stats(ms.statement())
    assert abs(max(r["cg"] for r in t["nominal"] if r["step"] == 0
                   and abs(r["fuel"] - pd.FUEL_MASS) < 1e-12) - env["rows"][0][2]) < 1e-12
    # a fuller tank at fixed stores moves the CG forward or aft monotonically
    cgs = [r["cg"] for r in t["nominal"] if r["step"] == 0]
    assert all(cgs[i] <= cgs[i + 1] + 1e-12 for i in range(len(cgs) - 1)) or \
        all(cgs[i] >= cgs[i + 1] - 1e-12 for i in range(len(cgs) - 1))
    # lookup bounds the exact answer at an off-grid fuel state
    for fu in (0.7, 1.9, 3.3, 4.4):
        for _l, ab in NOMINAL_STEPS:
            ex, lk = cg_row(ab, fu), cg_lookup(t["fault"], ab, fu)
            assert lk["sm_lat"] <= ex["sm_lat"] + 1e-12
    # 8. bays: monotone in the number of open bays; faired CD0 below published
    b = bay_cases()
    cds = [r["cd0"] for r in b["rows"]]
    assert all(cds[i] < cds[i + 1] for i in range(len(cds) - 1))
    assert abs(cds[-1] - ms.polar(V_CR, H_CR, bays="empty")[0]) < 1e-12
    assert abs(b["cd_open_cav"] - b["cd_open_all"]) / b["cd_open_all"] < 0.01, \
        "cav's four-bay figure and pd's carried one have drifted apart"
    # 9. jettison: the glide ratio improves when the stores go, the decision
    #    function is total and orders its branches as documented
    j = jettison_state()
    assert j["stores jettisoned"]["ld"] > j["stores aboard"]["ld"]
    assert j["rec"]["n_abort"] > sd.N_LIMIT_POS, "stores-aboard recovery must fail the airbag"
    assert jettison_decision(5000.0, False, BLOCK, True) == "CONTINUE"
    assert jettison_decision(5000.0, True, PERMIT, True) == "GLIDE_HOLD"
    assert jettison_decision(5000.0, True, BLOCK, True) == "JETTISON_BLOCKED_GLIDE"
    assert jettison_decision(5000.0, True, PERMIT, False) == "JETTISON"
    assert jettison_decision(1.0, True, BLOCK, True) == "DEPLOY_STORES_ABOARD"
    assert jettison_decision(1.0, True, BLOCK, True, override_authorised=True) == "JETTISON"
    assert decision_altitude_m() > j["rec"]["h_min"]
    d1, t1 = fall_footprint_m(100.0)
    d2, t2 = fall_footprint_m(400.0)
    assert abs(t2 / t1 - 2.0) < 1e-12 and abs(d2 / d1 - 2.0) < 1e-12
    return True


ASSUMPTIONS = [
    ("mass of every beacon part",
     f"{sysm.BEACON_MASS*1000:.0f} g in total, built from class figures for an ESP32-C3 board, "
     "two E22-class modules, two antennas and installation hardware. No document in "
     "either package states a mass. It is the number to weigh first."),
    ("beacon electrical figures other than the E22 TX current",
     f"C3 average {sysm.BCN_P_MCU_W:.2f} W and E22 listen current {sysm.BCN_I_RX_A*1000:.0f} mA are ASSUMED; the SWEUKR "
     "package says its own current figures are modelled and not measured. The TX "
     "current is the vendor upper bound."),
    ("beacon station of both antennas",
     "placeholders, not a layout. They fix the CG consequence and nothing else."),
    ("R_FRATRICIDE_M, D-ID-1 to D-ID-3",
     "deliberately not given a value."),
    ("gate timing terms",
     f"scan period {GATE_CYCLE_S*1000:.0f} ms and the fastest friendly {V_FRIEND_MAX:.0f} m/s are ASSUMED; the "
     "latch travel is `sys`'s own ASSUMED figure."),
    ("mapping of the two separation symbols to AP.3",
     "AP.3 is not in the files given; the mapping is this module's reading."),
    ("jettison altitude margin", f"x{JET_ALT_MARGIN:.1f}, a judgement."),
    ("engine-out glide",
     "the propeller's windmilling or stopped drag is in no module; the glide numbers "
     "are the airframe's alone and optimistic by that amount."),
]


def assumptions_report():
    print()
    print("=" * 92)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 92)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        _p(why, indent=6)
    print()
    print("=" * 92)
    print("WHAT THIS MODULE DOES NOT CLOSE")
    print("=" * 92)
    _p("Nothing here is measured: the beacon has not been weighed or put on a bus, "
       "no antenna has been placed on an airframe, and no store has been dropped. "
       "Whether the 26-M carries an identification RECEIVER in addition to the "
       "beacon is not stated by either package and is open; this module books "
       "none. The gate is logic and timing arithmetic, not a safety case, and the "
       "doctrine inputs are the owner's. The 26-M still publishes its CG at 0.07 "
       "points of margin on a PDR-fidelity mass model, and every mass added here "
       "is an ASSUMED mass.")


def main():
    beacon_report()
    gate_report()
    separation_report()
    cg_table_report()
    bay_report()
    jettison_report()
    upstream_report()
    selfcheck()
    assumptions_report()
    print("\n  selfcheck: PASS")


if __name__ == "__main__":
    main()
