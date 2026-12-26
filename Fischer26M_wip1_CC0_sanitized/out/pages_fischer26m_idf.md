<a id="fischer26m-idf"></a>
<!-- page: /chapters/fischer26m-identification.html | slug: fischer26m-identification -->

```yaml
id: "F.M-IDF"
title: Fischer 26-M — Identification, Release Gate and Store-Release Data
cluster: FISCHER26
source: /chapters/fischer26m-identification.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-MASS", "F.M-SYS", "F.M-CAV", "F.M-DYN", "F.M-REC", "F.M-INSTALL", "F.M-SIG", "F.M", "IFF.F1"]
related: ["F.BM", "F.LE-IFF", "AP.3"]
influences: ["F.M-MASS", "F.M-SYS"]
status: reference
trl: 2
```

## Fischer 26-M — Identification, Release Gate and Store-Release Data

*Source page:* `/chapters/fischer26m-identification.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-IDF

*Summary:* The 26-M side of the 2026-10-06 handover, section 4. The aircraft now carries the SWEUKR option-C identification beacon, booked in `sys` and `mass`; the release path has an identification gate with its decision logic, its computed keep-out inflation and a check of where in the chain it must sit; the two separation symbols AP.3 holds without values have analysis bounds; the CG envelope is a lookup table by release step and fuel band, plus every hung-store state; the empty and stuck-open bay cases and the engine-out jettison policy are priced from the same integrators the published radius comes from. Computed by `fischer26m_idf.py`; this page is generated from it.

> **KEY TAKEAWAY:** The beacon costs **56 g** (every part's mass is ASSUMED — no document states one), **1.37 W** through the DC/DC and **0.81 km** of radius (252.28 → 251.48 km), of which 0.30 km is its mass and 0.50 km is the shaft power the alternator draws for it. The aft gate on the adjudicated lattice still **closes**, at 5.115% against 5%, but only because the forward parts pay back what the tail antenna spends: the tail station has **11 g** of slack and the antenna is 10 g. **The 26-M is a tractor**, so the 'nose' antenna of the SWEUKR layout note has nowhere to go. The release gate was wired to nothing; the truth table shows **0 bypass states if it sits in series with both release paths and 1 if it sits on one**. And the airframe settles part of the jettison question that the handover calls doctrine: **recovery with the stores aboard loads the airbag to 6.53 g against a 4.72 g limit**, so stores-before-recovery is a requirement, not a preference.

### 1. The beacon, booked

The hardware is SWEUKR's default build: an ESP32-C3 on ESP-NOW plus two UART LoRa modules (433 MHz and 868/915 MHz), a 30-byte frame every 2 s at SF9/125 kHz. The airtime this package computes, 226.3 ms, equals SWEUKR's own figure for the same frame. Average load 1.23 W on the bus, peak 6.55 W for 226 ms. It is an essential load in every phase because the fleet-wide requirement has no off state.

| | without | with | change |
|---|---:|---:|---:|
| MTOW, kg | 52.188 | 52.244 | +0.056 |
| aft CG limit, % MAC | 38.038 | 38.017 | -0.021 |
| aft static margin, lattice, % | 5.094 | 5.115 | +0.021 |
| radius, km | 252.28 | 251.48 | -0.81 |

### 2. The release gate

`release_decision()` raises without a fratricide radius, because that radius is doctrine and nothing here computes it. The terms this package does compute: 400 ms of gate latency is 10.7 m of aircraft travel at cruise, and a contact's age widens the block at the assumed 25 m/s and never lifts it. Blocked states that still release, by wiring: operator display only **1**, one path only **1**, in series with both **0**. Two release paths are redundancy for release success, so only a gate in the common arm/enable ahead of the split is a gate.

### 3. Separation timing

Tandem stations: simultaneous release converges to 0.287 m inside the 0.99 m gate and the first interval that clears it is **400 ms**; the abreast pair is clean at 0.230 m. Short-period 2% settling after a pair leaves: **1.20 s**. Both are lower bounds that a test may only raise.

### 4. The CG table

18 nominal rows (release step × 6 fuel bands), 96 fault rows (all sixteen subsets of stores). Nominal rows outside the gate: **0**. Fault rows outside the gate: **12** — the worst is **aboard 34** at 0.60 kg, 1.88% aft margin: with the forward pair gone and the aft pair hung the aircraft is tail-heavy. The table is written to `out/26m_cg_table.csv` by this generator and the lookup rule never interpolates.

### 5. Empty and stuck-open bays

The published radius already carries every bay open, because the design has no doors. With every door working the radius would be 256.08 km against 251.48 km; each door stuck open gives back 1.15 km. With all stores hung: **228.38 km**.

### 6. Jettison under engine-out

Engine-out glide from 3,000 m: 41.5 km with the stores aboard, 44.9 km without. Decision altitude 174 m AGL. Three doctrine inputs are named and left open: the fratricide radius, the behaviour with no picture, and the override on a blocked jettison.

### 7. What this does not close

Nothing here is measured. Every beacon mass is assumed, both antenna stations are placeholders, the gate is arithmetic and not a safety case, and whether the 26-M also carries an identification receiver is open.

### 8. Data provenance

**CALCULATED / ASSUMED**, computed by `fischer26m_idf.py` and re-runnable. Beacon cadence, supply and current are SWEUKR's, cited in the source; the masses, the C3 and listen currents, the scan period and the fastest-friendly speed are marked ASSUMED there. Mass, CG, radius and glide are `mass`, `cav`, `dyn` and `rec`, imported.

<details>
<summary>Full calculator output</summary>

```

============================================================================================
1. THE BEACON, BOOKED (handover 4.1)
============================================================================================
    Layer 1 carries no identification beacon, and the SWEUKR package says every FSG-A
    aircraft fits one. The build booked here is SWEUKR option C, its default: an ESP32-C3
    on ESP-NOW (2.4 GHz) plus two UART LoRa modules, one at 433 MHz and one at 868/915 MHz,
    all keyed together every heartbeat. The frame is 30 bytes, the mean period 2 s, the
    LoRa setting SF9 at 125 kHz — all SWEUKR's own. Every MASS below is ASSUMED: neither
    package states one, and the first weighed unit replaces all of them.

  part                                            mass g   arm m       basis
    ID beacon: C3 + 2 LoRa modules + wiring         31.0   0.550     ASSUMED
    ID beacon antenna, 433 MHz (forward)            15.0   0.570     ASSUMED
    ID beacon antenna, 868/915 MHz (tail)           10.0   2.399     ASSUMED
    — total                                         56.0

  ELECTRICAL — booked in `sys`'s equipment table, essential, every phase
    LoRa airtime, 30 B at SF9/125 kHz      226.3 ms   (SWEUKR rf_math.py: 226.3 ms — agrees, asserted in selfcheck)
    duty at a 2 s period               11.3%
    average load, bus side                 1.23 W   (0.35 W C3 ASSUMED + 2 modules at 3.10 W TX / 0.10 W listen)
    through the DC/DC (x1/0.90)             1.37 W
    to the crankshaft (/0.55)                2.48 W
    peak, both modules + C3 keyed          6.55 W for 226 ms (1.31 A at the module rail — SWEUKR s4 warns of 1-2 A)
    share of the cruise electrical load    0.71%  — its dissipation is that same share; this package has no thermal module
    phase        load W    generator margin W
    launch        126.2                +123.8
    climb         116.0                +134.0
    cruise        191.3                 +33.8
    terminal      279.1                 -61.9   SHORT (pre-existing: the EW terminal load)
    recovery       89.0                 +68.5
    alternator requirement (terminal drives it)     385.6 W  vs 383.7 W without: +6.3 g of alternator at 300 W/kg

  WHAT IT COSTS THE AEROPLANE
                                         without      with    change
    MTOW, kg                              52.188    52.244    +0.056
    aft CG limit, % MAC                   38.038    38.017    -0.021
    forward CG limit, % MAC               26.736    26.734    -0.002
    aft static margin, handbook, %         6.735     6.756    +0.021
    aft static margin, lattice, %          5.094     5.115    +0.021   gate 5%
    radius, km                            252.28    251.48     -0.81   (-0.30 from mass, -0.50 from power)
    aft gate on the adjudicated lattice: CLOSES (+0.115 points against the gate)

  WHERE THE ANTENNAS GO — a finding the SWEUKR layout note cannot see
    SWEUKR s4 puts the two external antennas at opposite ends of the airframe, 'nose and
    tail', for survivability and for pattern independence. The 26-M is a tractor: its
    propeller is at x = 0.12 m, so there is no nose to put an antenna on. The booking
    carries the 433 MHz antenna at the forward RF-mast station (x = 0.57 m, behind the
    engine) and the 868/915 MHz one at the empennage quarter-chord (x = 2.40 m). Both
    stations are placeholders that `loft` and `install` must confirm, and the forward one
    is co-sited with the existing comms cluster, which is the desense case SWEUKR s4 says
    to avoid.
    the tail antenna sits 1.45 m behind the aft CG. The CG budget has 11 g of slack at that station on the lattice
    (212 g handbook) BEFORE the beacon, against 10 g of antenna: on its own it would consume the budget.
    The forward parts pay it back here (46 g at x <= 0.57 m), so the net is +0.021 points, but that is arithmetic about three placeholder
    stations and not a design. Putting the tail antenna on the wing instead (x = 0.97 m) gives 5.196% on the lattice (+0.081 points)
    and is untested for flutter.

============================================================================================
2. THE RELEASE GATE (handover 4.2)
============================================================================================
    A confirmed-ours return inside the fratricide radius must block release in code. The
    handover asks whether the gate is wired to the release path and not only to the
    operator's display. The answer for this package is that it was wired to neither: `sys`
    carries two independent release paths per bay and a safe/arm circuit, and none of them
    reads an identification state. What follows is the requirement, the decision logic the
    flight code runs, and a check of where in the chain the gate has to sit.

  WHERE IT HAS TO SIT — release outcome with the gate saying BLOCK
    wiring                                       blocked states that still release
    operator display only (no path)                                              1
    gate on path A only                                                          1
    gate on path B only                                                          1
    gate in series with BOTH paths                                               0
    Two independent paths are a redundancy for release SUCCESS, so a gate on one path is
    bypassed by the other. Only a gate in series with both — in practice, in the common
    arm/enable ahead of the split, which is the circuit `sys` already monitors — leaves no
    commanded state that releases through a block. A gate that only drives the display is
    not a gate.

  WHAT THIS PACKAGE CAN COMPUTE OF THE KEEP-OUT
    sequencer scan 100 ms (ASSUMED) + latch travel 300 ms (`sys`, ASSUMED) = 400 ms of gate latency
    aircraft travel in that time at 26.82 m/s            10.7 m
     contact age s  + position err m   inflation m
               0.0               5.0          15.7
               2.0               5.0          65.7
              10.0              10.0         270.7
              30.0              10.0         770.7
    R_FRATRICIDE_M has no value and the decision function raises if called without one.
    Whatever the doctrinal radius is, the keep-out the flight code must test is that radius
    PLUS the inflation above: at a 30 s old contact the friendly could have moved 750 m at
    the assumed 25 m/s, which is why age widens a block and never lifts one. The beacon
    period is 2 s, so a healthy contact is never older than a few seconds.

  POLICY INPUTS THE OWNER MUST SET (this module takes neither silently)
    D-ID-1  R_FRATRICIDE_M                     doctrinal radius, no default
    D-ID-2  behaviour with no / stale picture   HOLD (fail-closed, the default here) or PERMIT
    HOLD means a jammed or severed picture link stops every release; PERMIT means it
    removes the gate exactly when the radio environment is worst. That is a trade between
    fratricide and mission failure and it is the owner's. The default is fail-closed,
    matching the rule AP.2 sets for the 26E-LE, and it is one argument.

  REQUIREMENTS
    R-ID-REL-1
        The identification gate shall be a series element of the common arm/enable ahead of
        the split into the two independent release paths, evaluated in the FCC release
        sequencer. Wiring it to the operator display only, or to one path only, is
        non-compliant (section 2, truth table).
    R-ID-REL-2
        A confirmed-ours contact inside R_FRATRICIDE_M plus the computed inflation blocks
        release. Contact age widens the block and never lifts it. With no picture or a
        picture older than the window the behaviour is the owner's (D-ID-2); the default is
        HOLD.

============================================================================================
3. SEPARATION TIMING (handover 4.3)
============================================================================================
    AP.3 carries SEPARATION_SETTLE_S and SEPARATION_SPACING_S as symbols with no value. The
    handover says nothing computes them and that they need tunnel or sled work. That is
    true of the numbers the flight code should finally fly. It is not true that the package
    has nothing to say: `cav` already releases the stores in 6-DOF and `dyn` already has
    the carrier's short period, so each symbol has an analysis value, and each is a LOWER
    bound that a test is only allowed to raise.

  SPACING — tandem stations, `cav`'s 6-DOF release, gate 0.99 m centre to centre
     interval ms    min separation m   at t s  verdict
               0               0.287     1.09  CONTACT POSSIBLE
              50               0.427     0.05  CONTACT POSSIBLE
             100               0.472     0.10  CONTACT POSSIBLE
             200               0.700     0.20  inside the gate
             400               1.529     0.40  clear
             600               2.732     0.60  clear
    abreast pair, released together      0.230 m minimum — may be, and should be, simultaneous

  SETTLE — carrier short-period 2% settling, 4 / (zeta wn), at cruise
    load-out                      wn rad/s    zeta  settle s
    full stores, full fuel            5.27   0.562      1.35
    full stores, half fuel            5.18   0.586      1.32
    half stores (fwd pair)            5.89   0.565      1.20  <- the state a release leaves
    stores expended                   4.89   0.780      1.05  <- the state a release leaves
    empty fuel, no stores             4.78   0.819      1.02

    SEPARATION_SPACING_S  >= 0.40 s   between tandem stations (`cav`)
    SEPARATION_SETTLE_S   >= 1.20 s   after a pair leaves, before the next release
    The mapping of these two to AP.3's symbols is MINE: AP.3 is not in the files this
    package was given, so SPACING is read as the tandem ripple interval and SETTLE as the
    time before a step's CG row may be trusted. If AP.3 defines either differently the
    computation changes, not the method. Neither covers wake or store-to-store effects
    beyond `cav`'s gate, there is no CFD or tunnel behind either, and `cav` itself states
    the store's mass distribution is assumed. REQUIREMENT R-ID-SEP-1: a sled or drop test
    shall confirm the spacing, and the flight code takes the LARGER of the analysis value
    and the test value.

============================================================================================
4. THE CG LOOKUP TABLE (handover 4.4)
============================================================================================
    The flight code must not re-derive the balance closure, and this package should hand it
    the answer. The table below is indexed by release step and fuel band for the nominal
    aft-pair-first ripple, and a second table covers every other set of stores that could
    be aboard (all sixteen subsets) so a hung store or a forward-pair-first release is a
    lookup too. Both are written to out/ as CSV by the page generator. Mass and arms are
    `mass`'s composed statement, beacon included; the neutral points are the handbook and
    the adjudicated lattice; the aft gate is judged on the lattice because that is the end
    the package has adjudicated.

  fuel bands (kg): 0.60  1.40  2.20  3.00  3.80  4.60

  step                     fuel kg  mass kg  CG %MAC  SM hb %  SM lat %  de deg  gate
  0 all four aboard           0.60   48.244    31.70    13.07     11.43   -1.75  ok
  0 all four aboard           1.40   49.044    31.32    13.45     11.81   -2.02  ok
  0 all four aboard           2.20   49.844    30.96    13.81     12.17   -2.28  ok
  0 all four aboard           3.00   50.644    30.61    14.16     12.52   -2.55  ok
  0 all four aboard           3.80   51.444    30.27    14.50     12.86   -2.81  ok
  0 all four aboard           4.60   52.244    29.94    14.83     13.19   -3.08  ok
  1 aft pair released         0.60   41.244    27.39    17.38     15.74   -2.55  ok
  1 aft pair released         1.40   42.044    27.03    17.74     16.10   -2.81  ok
  1 aft pair released         2.20   42.844    26.69    18.08     16.44   -3.07  ok
  1 aft pair released         3.00   43.644    26.36    18.41     16.77   -3.34  ok
  1 aft pair released         3.80   44.444    26.05    18.73     17.09   -3.60  ok
  1 aft pair released         4.60   45.244    25.74    19.03     17.39   -3.87  ok
  2 all released              0.60   34.244    38.02     6.76      5.11    1.91  ok
  2 all released              1.40   35.044    37.35     7.42      5.78    1.64  ok
  2 all released              2.20   35.844    36.71     8.06      6.42    1.38  ok
  2 all released              3.00   36.644    36.10     8.67      7.03    1.12  ok
  2 all released              3.80   37.444    35.52     9.26      7.62    0.85  ok
  2 all released              4.60   38.244    34.96     9.82      8.18    0.59  ok

  nominal rows outside the gate: 0 of 18

  FAULT TABLE — every subset of stores, 96 rows, 12 outside the gate
    aboard    bands failing   worst aft margin %   state
    3                  3/6                 3.35   see table
    34                 6/6                 1.88   aft pair hung after the forward pair left
    4                  3/6                 3.35   see table
    least aft margin     1.88%  with aboard 34, fuel 0.60 kg
    largest lateral CG   19.5 mm  with aboard 13, fuel 0.60 kg  -> 3.9 N m of rolling moment per hung store at its bay
    The lateral column is the store-only offset about the keel. It is a hung-store trim
    demand, not a controllability result: whether the ailerons hold it is `dyn`'s question
    and nothing here answers it. REQUIREMENT R-ID-CG-2.

  LOOKUP RULE — no interpolation, worst of the two bracketing bands
    checked at 41 fuel states x 3 steps against the exact answer: the lookup is never optimistic;
    its largest conservatism is 0.668 points of aft static margin.
    The flight code selects the row by (stores aboard, fuel) and never evaluates the closure.
    The table is a function of the composed statement, so it is regenerated on EVERY mass change;
    the generator writes it beside the page and the build treats a stale copy as a failure.

============================================================================================
5. EMPTY AND STUCK-OPEN BAYS (handover 4.5)
============================================================================================
    The handover quotes an empty recess at 0.00209 of C_D0 for the whole return leg.
    Reproduced: `cav` builds 0.00209 for the FOUR bays together (0.00052 each) and `pd`
    carries 0.00210. The quoted figure is the four-bay total, not one recess, and the bay
    volume this package computes is 8.8 L each, not 4.1 L. The drag figure stands; the
    litre figure does not match anything here.
    THE PUBLISHED RADIUS ALREADY CARRIES THE STUCK-OPEN CASE. The design has no doors, so
    every return leg in this package is flown with all four bays open. A door that fails
    open therefore costs nothing against the published number; what a door WORKING is worth
    is the new information. Hung stores are a different failure and are priced last.

  bays open on return     CD0 return  radius km  vs published
  0                          0.02447     256.08         +4.60  <- doors fitted, all work
  1                          0.02500     254.93         +3.45
  2                          0.02552     253.76         +2.28
  3                          0.02605     252.62         +1.14
  4                          0.02657     251.48         +0.00  <- the published case (no doors)
  all stores hung           (loaded)     228.38        -23.10  <- no release, no turn-point drop

    doors add 0.56 kg (`sig`) and buy +4.60 km (+1.8%) on the radius with every door working; each door stuck open gives back 1.15 km.
    the radius with all stores hung is 228.4 km: the mission cannot be flown home at the published radius without releasing.
    REQUIREMENT R-ID-OPS-1: the flight-manual abort range with stores aboard is the 'all
    stores hung' row, not the published radius. The mass cost of the doors is not included
    in the door rows above, because the radius at the heavier mass is a second-order change
    and `sig` owns the trade.

============================================================================================
6. STORE JETTISON UNDER ENGINE-OUT (handover 4.6)
============================================================================================
    The handover calls this doctrine. Part of it is: whether a store may be dropped on a
    given footprint is not an airframe question. But the airframe forces more than the
    handover assumes, and `rec` has already written it down: recovery with the stores still
    aboard FAILS the airbag.

  WHAT THE AIRFRAME FORCES (`rec`, airbag, section 8)
    descent rate under the parachute     5.98 m/s clean     7.39 m/s with stores aboard
    airbag stroke sized for the clean case             689 mm
    stores aboard, same stroke:  6.53 g at touchdown against the 4.72 g limit  -> +38%
    stroke the stores-aboard case would need            954 mm  (does not fit under the 0.32 m fuselage)
    => stores-before-recovery is a design requirement, not a doctrinal preference.
    What is left to doctrine is WHERE and WHEN, and the engine-out numbers say how much
    room there is.

  ENGINE-OUT GLIDE FROM 3,000 m (power off, propeller drag NOT modelled — no module has it)
                          mass kg     L/D  best-glide m/s  sink m/s  range km  time min
    stores aboard           52.24   13.84           21.24      1.53      41.5      32.6
    stores jettisoned       38.24   14.95           18.89      1.26      44.9      39.6
    jettisoning at once buys +3.4 km of glide (+8.1%) and +7.0 min, because the open bays cost less than the stores did.

  WHAT A DROP FROM ALTITUDE COSTS IN FOOTPRINT (no drag: range is an upper bound)
     drop height m  fall time s  travel m
               114          4.8       129
               341          8.3       224
               500         10.1       271
              3000         24.7       663
    the sequence itself (spacing + settle, section 3) takes 1.60 s and costs 2.5 m of altitude in the glide

  DECISION ALTITUDE
    `rec` minimum safe recovery height       113.7 m AGL (from a V_D upset)
    + sequence loss x margin 1.5                  174.2 m AGL  = the altitude by which the release must have STARTED
    PROPOSED POLICY (for the owner's sign-off, D-ID-3): after an engine failure, glide with
    the stores aboard toward a recovery area while above the decision altitude and while
    one is reachable; release both pairs through the identification gate as soon as either
    condition fails; if the gate blocks, keep gliding for a clear footprint while altitude
    lasts; at the floor, release over an authorised override or deploy with the stores
    aboard and accept the airbag failure. The first branch is the one that matters: the
    stores are a mission asset and a late drop keeps the footprint near the recovery area
    at a cost of only the glide ratio the stores spoil. An early drop from 3,000 m buys 3.4
    km and puts the stores up to 663 m from the point of release.

  DECISION FUNCTION — test vectors the flight code must reproduce
    not an engine-out                             2000 m  gate PERMIT          -> CONTINUE
    engine-out, high, area in glide               2000 m  gate PERMIT          -> GLIDE_HOLD
    engine-out, high, no area in glide            2000 m  gate PERMIT          -> JETTISON
    engine-out, at the floor, gate clear           157 m  gate PERMIT          -> JETTISON
    engine-out, high, gate BLOCKS                 2000 m  gate BLOCK_FRIENDLY  -> JETTISON_BLOCKED_GLIDE
    engine-out, at the floor, gate BLOCKS          157 m  gate BLOCK_FRIENDLY  -> DEPLOY_STORES_ABOARD
    engine-out, below rec minimum, BLOCKS           57 m  gate BLOCK_FRIENDLY  -> DEPLOY_STORES_ABOARD

  REQUIREMENTS
    R-ID-JET-1
        Stores shall be released before recovery. Recovery with stores aboard is an
        emergency-only case that fails the airbag by the margin in section 6 and mandates a
        structural inspection.
    R-ID-JET-2
        The jettison decision follows `jettison_decision()` and its test vectors. The three
        doctrine inputs (D-ID-1 radius, D-ID-2 no-picture behaviour, D-ID-3 override) are
        set by the owner and nowhere in this package.

============================================================================================
7. UPSTREAM FINDINGS AND REQUIREMENTS
============================================================================================
  pd
      `pd.MASS_ITEMS` carries no beacon. The composed statement adds 56 g as ADDED content
      with a zero layer-1 baseline; layer 1 should adopt it, at which point the lines
      become revisions.
  sys
      The ledger's alternator figure of 389 W is not what the live code produces (385.6 W
      now, 383.7 W before the beacon). `pd.M_ALTERNATOR_UP` is a typed copy and will drift
      again.
  cav
      `cav.drag_polar_corrected(state='faired')` returns the same CD0 as 'empty_bays' minus
      its own bay term, i.e. it is NOT faired: it is built on
      `pd.drag_polar(stores=False)`, which already carries the open-bay term. A faired
      polar is `pd`'s clean polar less 'open bays'.
  handover
      4.5 quotes a 4.1 L recess; this package computes 8.8 L per bay. The 0.00209 C_D0
      matches the four-bay total.

  REQUIREMENTS, all of them
    R-ID-BCN-1
        Every 26-M carries the SWEUKR option-C beacon. Its mass, its stations and its
        electrical load are booked in `sys` and `mass`, never typed elsewhere, and the
        first unit built replaces the ASSUMED masses with weighed ones.
    R-ID-BCN-2
        The two external antennas shall be separated in x and in side, away from the
        existing comms cluster, with the station set by `loft`. The forward one is behind
        the propeller disc; the tail one is inside the CG budget stated in section 1.
    R-ID-REL-1
        The identification gate shall be a series element of the common arm/enable ahead of
        the split into the two independent release paths, evaluated in the FCC release
        sequencer. Wiring it to the operator display only, or to one path only, is
        non-compliant (section 2, truth table).
    R-ID-REL-2
        A confirmed-ours contact inside R_FRATRICIDE_M plus the computed inflation blocks
        release. Contact age widens the block and never lifts it. With no picture or a
        picture older than the window the behaviour is the owner's (D-ID-2); the default is
        HOLD.
    R-ID-SEP-1
        SEPARATION_SPACING_S and SEPARATION_SETTLE_S take the larger of the analysis bound
        in section 3 and a sled or drop measurement. Neither may be lowered by tuning.
    R-ID-CG-1
        The flight code reads mass and CG from the generated table by (stores aboard, fuel)
        with the conservative no-interpolation rule. The table is regenerated on every mass
        change and the build fails on a stale copy.
    R-ID-CG-2
        A hung-store lateral trim demand shall be shown controllable by `dyn` at every row
        of the fault table whose lateral CG offset is non-zero.
    R-ID-OPS-1
        The flight manual's abort range with stores aboard is the all-stores-hung radius in
        section 5. The stuck-open case is the published case: the design has no doors.
    R-ID-JET-1
        Stores shall be released before recovery. Recovery with stores aboard is an
        emergency-only case that fails the airbag by the margin in section 6 and mandates a
        structural inspection.
    R-ID-JET-2
        The jettison decision follows `jettison_decision()` and its test vectors. The three
        doctrine inputs (D-ID-1 radius, D-ID-2 no-picture behaviour, D-ID-3 override) are
        set by the owner and nowhere in this package.

  DOCTRINE INPUTS this package does not set
    D-ID-1  R_FRATRICIDE_M          (no value; `release_decision()` raises without one)
    D-ID-2  no / stale picture      HOLD or PERMIT
    D-ID-3  blocked jettison override

  NOT DONE HERE, because it is another package's
    receiver set for the 26E-LE and 26E (handover 2 and 3), the SWEUKR relay envelope (1.1), the K4 mast (5) and Lisa 26 (6).
    The 26-M carries a beacon and is given a picture over C2; whether it also carries a receiver is open (below).

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * mass of every beacon part
      56 g in total, built from class figures for an ESP32-C3 board, two E22-class modules,
      two antennas and installation hardware. No document in either package states a mass.
      It is the number to weigh first.
  * beacon electrical figures other than the E22 TX current
      C3 average 0.35 W and E22 listen current 20 mA are ASSUMED; the SWEUKR package says
      its own current figures are modelled and not measured. The TX current is the vendor
      upper bound.
  * beacon station of both antennas
      placeholders, not a layout. They fix the CG consequence and nothing else.
  * R_FRATRICIDE_M, D-ID-1 to D-ID-3
      deliberately not given a value.
  * gate timing terms
      scan period 100 ms and the fastest friendly 25 m/s are ASSUMED; the latch travel is
      `sys`'s own ASSUMED figure.
  * mapping of the two separation symbols to AP.3
      AP.3 is not in the files given; the mapping is this module's reading.
  * jettison altitude margin
      x1.5, a judgement.
  * engine-out glide
      the propeller's windmilling or stopped drag is in no module; the glide numbers are
      the airframe's alone and optimistic by that amount.

============================================================================================
WHAT THIS MODULE DOES NOT CLOSE
============================================================================================
    Nothing here is measured: the beacon has not been weighed or put on a bus, no antenna
    has been placed on an airframe, and no store has been dropped. Whether the 26-M carries
    an identification RECEIVER in addition to the beacon is not stated by either package
    and is open; this module books none. The gate is logic and timing arithmetic, not a
    safety case, and the doctrine inputs are the owner's. The 26-M still publishes its CG
    at 0.07 points of margin on a PDR-fidelity mass model, and every mass added here is an
    ASSUMED mass.

  selfcheck: PASS
```

</details>

*Related:* [Fischer 26-M](/chapters/fischer26m.html) · [26-M Operations](/chapters/fischer26m-operations.html) · [Honesty Standard](/chapters/honesty-standard.html)
