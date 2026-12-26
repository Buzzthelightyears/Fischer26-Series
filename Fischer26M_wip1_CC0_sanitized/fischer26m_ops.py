#!/usr/bin/env python3
"""
Fischer 26-M — LAUNCH, MISSION, BASING AND SUPPORT (the operations layer)
========================================================================

The catapult designed as a machine; the mission integrated leg by leg instead of
estimated; the launch and recovery sites specified; the logistics tail costed;
and the sortie rate derived from turnaround, maintenance and the FMECA.

WHAT THIS IS
------------
The layer that asks how the aeroplane is *used*. Thirteen modules design the
aircraft and nothing in the package designs the ground half of it. Layer 2 has a
catapult shoe load path and one energy figure; it has no launcher. Layers 1-3
publish a mission RADIUS from a fuel budget; no module walks the aircraft through
a mission with a clock on it. Nobody has stated what a launch site has to look
like, what the detachment carries, how long a turnaround takes, or how many
sorties a day one airframe can generate. Each of those is closed here, by
computation, at the re-baselined mass.

Specifically:
  1. a launcher DESIGN — energy source chosen on a trade, stroke and rail
     geometry sized, the acceleration profile integrated over the stroke (not
     averaged), exit speed checked against release speed, peak shoe force checked
     against layer 2's own shoe allowable, shuttle mass and its energy penalty,
     tip-off rotation at release, crosswind and slope limits, ground reaction and
     the ballast that holds it, cycle time, crew and transport footprint;
  2. the MISSION time-stepped through nine legs with fuel, time, distance and
     battery state carried through each one, reserves stated separately, and a
     payload-radius-loiter trade run at three store counts;
  3. LAUNCH AND RECOVERY SITE requirements including the obstacle surface implied
     by the computed climb gradient, the recovery footprint implied by `rec`'s
     descent rate and drift, wind limits from both ends, and the density-altitude
     derating that is where this class of aircraft is actually lost;
  4. LOGISTICS: ground support equipment, per-sortie consumables, the turnaround
     sequence with times, a maintenance schedule keyed to `flutter`'s inspection
     intervals and `mfg`'s acceptance inspections, the field tool list, and a
     transport case set sized from `loft`'s geometry with the vehicle that
     carries it;
  5. SORTIE GENERATION — sorties per aircraft per day and the binding constraint.

WHAT THIS IS NOT
----------------
Not a flight manual, not a technical order, and not a training syllabus. No
launcher has been built, no stopwatch has been run over a real turnaround, and
every crew time in section 10 is an ESTIMATE with a stated basis, not measured
figure. The launcher structure is sized to a load and a stroke here; its frame,
its rail extrusion, its sheaves and its brake are NOT designed — that is a
separate machine-design package and section 4 says what it has to survive. The
maintenance intervals are inherited from `flutter` and `mfg`, both of which label
their own intervals ASSUMED; nothing here makes them measured.

METHOD AND SOURCES
------------------
* Launcher gas dynamics: polytropic expansion of a fixed gas charge, integrated
  in time by RK4 with the rail friction, the gravity component along an inclined
  rail and the aircraft's own aerodynamic drag carried through the stroke. No
  mean-acceleration shortcut anywhere.
* Pressure-vessel mass: thin-wall membrane result m = 2 rho p V / sigma for the
  cylindrical shell, x1.3 for the heads, x a stated realisation factor for
  flanges, bosses, valves and minimum wall.
* Elastomer energy density and its temperature coefficient: rubber-spring
  handbook practice, band stated inline; this is the weakest input in section 1
  and the trade is re-run at both ends of the band.
* Tip-off: rigid-body rotation about the aft shoe pad over the time the forward
  pad takes to clear the rail end, with Iyy from `sys.inertias()`.
* Mission: `mass.cruise_point()` (prop's BEMT propeller on cav's corrected polar
  with prop's Willans-line BSFC) evaluated at every step of every leg, with the
  mass carried forward. `mass.climb_leg()` for the climb. Battery state from
  `sys`'s phase load table against `sys`'s generator capacity.
* Reliability: `sys.FMECA` and `sys.fault_tree()`, unchanged.
* Obstacle surface: the climb gradient the aircraft actually computes at release,
  reduced to a plane at the standard 1.2 gradient-margin convention stated inline.

Anything assumed rather than derived or cited is marked ASSUMED in the output and
listed in ASSUMPTIONS at the end.
"""
import math

import fischer26m_pd as pd
import fischer26m_sd as sd

G0 = pd.G0

# ───────────────────────────────────────── design state, imported not restated
MTOW = sd.MTOW                       # kg — pd's weight statement, layer 2's sum
M_EMPTY = sd.M_EMPTY
S = sd.S
B = sd.B
MAC = pd.MAC
CLMAX = sd.CLMAX
FUEL = pd.FUEL_MASS
STORE_M = pd.STORE_MASS
STORES_N = pd.STORES_N
RHO_SL = pd.RHO_SL
V_CRUISE = sd.V_CRUISE          # DERIVED in layer 1 as 0.9 Vh, R-PD-VC
V_CRUISE_L1 = sd.V_CRUISE_L1    # the 30 m/s layers 1-2 used to PUBLISH.
#                                 Used only where this file re-flies the
#                                 superseded profile to show what changed.
CRUISE_ALT = pd.CRUISE_ALT

# The three load-outs layer 2's catapult section already uses, rebuilt from
# imported masses instead of the retyped 4.60 literal that appears there.
LOADOUTS = (("light  (8 kg stores)", M_EMPTY + FUEL + 8.0),
            ("mid    (14 kg stores)", MTOW),
            ("heavy  (20 kg stores)", M_EMPTY + FUEL + 20.0))


def v_release(m, rho=None):
    """Catapult exit speed = 1.2 Vs, layer 1's and layer 2's own convention."""
    rho = RHO_SL if rho is None else rho
    return 1.2 * pd.stall_speed(m, rho, CLMAX)


def density_at(elev_m, dT=0.0):
    """Density at a field elevation on an ISA+dT day, from layer 1's own ISA."""
    _rho, T_isa, _mu = pd.isa(elev_m)
    p = pd.P_SL * (T_isa / pd.T_SL) ** (G0 / (pd.R_AIR * pd.LAPSE))
    return p / (pd.R_AIR * (T_isa + dT))


def density_altitude(rho, lo=-1000.0, hi=12000.0):
    """The ISA altitude with this density — bisected on layer 1's ISA."""
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if pd.isa(mid)[0] > rho:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _wrap(text, indent=4, width=92):
    pad, out, line = " " * indent, [], ""
    for w in text.split():
        if line and len(pad) + len(line) + 1 + len(w) > width:
            out.append(pad + line); line = w
        else:
            line = (line + " " + w) if line else w
    if line:
        out.append(pad + line)
    return "\n".join(out)


_MEMO = {}


def _memo(fn):
    """Tiny keyword-aware memo. `functools` is outside the package's stdlib list,
    so this is written out; every memoised function here is deterministic and
    pure, and selfcheck() re-derives the results it depends on."""
    def wrapper(*a, **kw):
        try:
            key = (fn.__name__, a, tuple(sorted(kw.items())))
            hash(key)
        except TypeError:
            return fn(*a, **kw)          # an unhashable argument: do not cache
        if key not in _MEMO:
            _MEMO[key] = fn(*a, **kw)
        return _MEMO[key]
    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    return wrapper


def _hdr(n, title, w=92):
    print()
    print("=" * w)
    print(f"{n}. {title}")
    print("=" * w)


# ═════════════════════════════════ 1. WHAT LAYER 2 LEFT, AND WHAT IT CONSTRAINS
# `sd.joint_report()` sizes the catapult shoe, its backing frame and the holdback
# to the largest of three load-outs with the 1.5 ultimate factor. It does that on
# a stroke length that appears in that function as a bare literal — the `2 * 5.0`
# in `a = v_to ** 2 / (2 * 5.0)`, twice — so the shoe allowable is not an
# independent number: it is 1.5 * m * v_to^2 / (2 * L) evaluated at L = 5.0 m.
# The launcher below therefore does NOT get to choose its stroke freely: any
# stroke shorter than layer 2's puts the shoe over its own design load, and any
# stroke longer than it leaves shoe capability on the table. That coupling is the
# single most important thing this section inherits and layer 2 never states it.
SD_STROKE = 5.0        # m — CITED: fischer26m_sd.py, joint_report(), the literal
                       # inside `a = v_to ** 2 / (2 * 5.0)`. It is the stroke
                       # layer 2's shoe allowable is implicitly sized on.
SD_SF_ULT = sd.SF_ULT  # 1.5, imported


def sd_shoe_allowable():
    """Layer 2's shoe design load, rebuilt from its own rule and its own masses.

    Returns (limit N, ultimate N, governing load-out label, governing mass).
    This reproduces `sd.joint_report()`'s printed 'design to ... N ultimate' line
    without copying the number, because that function prints it and returns None.
    """
    worst = max(LOADOUTS, key=lambda lm: lm[1])
    label, m = worst
    v = v_release(m)
    a = v * v / (2 * SD_STROKE)
    F_lim = m * a
    return F_lim, SD_SF_ULT * F_lim, label, m, a


F_SHOE_LIM, F_SHOE_ULT, SHOE_CASE, SHOE_M, SHOE_A = sd_shoe_allowable()

# The energy the launcher must actually put into the aeroplane, per load-out.
def launch_energy(m, m_shuttle=0.0):
    """Kinetic energy at release of aircraft + shuttle, at 1.2 Vs for that mass."""
    v = v_release(m)
    return 0.5 * (m + m_shuttle) * v * v


def layer1_launch_state():
    """The launcher layer 1/2 published, at the mass they published it at."""
    m = pd.MASS_BASELINE_L1
    return m, v_release(m), launch_energy(m)


def constraints_report():
    _hdr(1, "WHAT THE LAUNCHER INHERITS — the constraints, before any design")
    m1, v1, e1 = layer1_launch_state()
    print(f"  layer 1's published MTOW            {m1:7.2f} kg")
    print(f"  the MTOW this package now carries   {MTOW:7.2f} kg"
          f"   ({MTOW/m1-1:+.1%})")
    print(f"  release speed 1.2 Vs, sea level     {v1:7.2f} -> {v_release(MTOW):5.2f} m/s"
          f"   ({v_release(MTOW)/v1-1:+.1%})")
    print(f"  aircraft kinetic energy at release  {e1:7,.0f} -> {launch_energy(MTOW):6,.0f} J"
          f"   ({launch_energy(MTOW)/e1-1:+.1%})")
    print(_wrap(
        "Energy goes as m*v^2 and v^2 goes as m/S, so launcher energy goes as m^2 "
        "at fixed wing area. A 27% heavier aeroplane is a 61% bigger launcher. "
        "That is the whole of section 1's problem.", 2))

    print(f"\n  LAYER 2'S SHOE ALLOWABLE, rebuilt from its own rule")
    print(f"    governing load-out                {SHOE_CASE.strip()}"
          f" at {SHOE_M:.2f} kg")
    print(f"    stroke it is implicitly sized on  {SD_STROKE:.2f} m"
          f"   (sd.joint_report(), a bare literal)")
    print(f"    acceleration at that stroke       {SHOE_A:.1f} m/s^2"
          f" = {SHOE_A/G0:.2f} g")
    print(f"    shoe LIMIT load                   {F_SHOE_LIM:6,.0f} N")
    print(f"    shoe ULTIMATE load  (x{SD_SF_ULT:.1f})       {F_SHOE_ULT:6,.0f} N")
    print(_wrap(
        "This is the ceiling on every launcher below. The shuttle may not pull "
        f"harder than {F_SHOE_LIM:,.0f} N on any load-out without invalidating layer 2's "
        "fitting, its backing frame and `flutter`'s fatigue life for that "
        "fitting. It is a design driver, not a check.", 4))

    # ── layer 2's own verdict, reproduced from its own rule rather than quoted.
    # `sd.joint_report()` now ends with a block headed "IS THE CATAPULT INTERFACE
    # STILL VALID AT THE NEW MASS? — NO, AND HERE IS BY HOW MUCH", and it closes
    # "NOT CLOSED, AND NOT CLOSEABLE HERE: the launcher stroke is a ground-
    # equipment parameter no layer of this package owns." This file owns it. The
    # three deltas below are rebuilt from the same masses and the same rule, so
    # they reproduce layer 2's printed figures without copying them, and the rest
    # of this module is the answer to them.
    m_hi = max(m for _l, m in LOADOUTS)
    v_hi, e_hi = v_release(m_hi), launch_energy(m_hi)
    f_l1 = m1 * v1 * v1 / (2 * SD_STROKE)
    f_hi = m_hi * v_hi * v_hi / (2 * SD_STROKE)
    print(f"\n  LAYER 2'S VERDICT AT THE NEW MASS — reproduced from its own rule")
    print(f"    Layer 2 re-runs its catapult interface at the re-baselined mass and")
    print(f"    reports it EXCEEDED. Rebuilt here from the same masses and the same")
    print(f"    rule, at the heavy load-out ({m_hi:.2f} kg) against layer 1's"
          f" {m1:.2f} kg:")
    print(f"      exit speed            {v1:6.2f} -> {v_hi:6.2f} m/s"
          f"   {v_hi/v1-1:+6.1%}   (v goes as sqrt m)")
    print(f"      launch kinetic energy {e1:6,.0f} -> {e_hi:6,.0f} J"
          f"   {e_hi/e1-1:+6.1%}   (goes as m^2)")
    print(f"      shoe reaction, limit  {f_l1:6,.0f} -> {f_hi:6,.0f} N"
          f"   {f_hi/f_l1-1:+6.1%}   (at layer 2's own {SD_STROKE:.1f} m)")
    print(_wrap(
        "Layer 2's closing words on that block are 'NOT CLOSED, AND NOT CLOSEABLE "
        "HERE: the launcher stroke is a ground-equipment parameter no layer of this "
        "package owns.' THIS FILE OWNS IT. Sections 2 to 6 design the launcher, and "
        "the answer to layer 2's own alternative — 'either the stroke lengthens "
        "(energy is fixed by mass and exit speed; only a is free) or the heavy "
        "load-out is deleted' — is the FIRST branch, quantified: the stroke "
        f"lengthens from {SD_STROKE:.1f} m to the value section 3 closes on, and the "
        "shoe fitting layer 2 already sized is then adequate without change, at a "
        "positive margin. What lengthening the rail does NOT recover is growth "
        "beyond today's heavy load-out, and section 6 states where that wall is.", 4))
    return dict(m1=m1, v1=v1, e1=e1, m_hi=m_hi, v_hi=v_hi, e_hi=e_hi,
                f_l1=f_l1, f_hi=f_hi)


# ═══════════════════════════════════ 2. THE ENERGY SOURCE — a trade, not a choice
# Three architectures are in service on catapults of this class. Each is sized
# here to the SAME job: deliver the heavy load-out's release kinetic energy into
# aircraft plus shuttle without exceeding layer 2's shoe limit load.
#
# The figures of merit that decide it are: the mass and bulk of the energy store
# (it has to be carried to the site), the PEAK-TO-MEAN force ratio (it sets how
# long the rail has to be for a given fitting), the repeatability of the charge
# (the aircraft flies three load-outs and a fixed charge fires the light one
# hardest — layer 2's own point), and the temperature sensitivity across the
# engine's own qualified band, which is the band the launcher has to work over.

ETA_MECH = 0.92        # ASSUMED sheave/rope/shuttle-bearing transmission efficiency
                       # over a 4:1 purchase; band 0.88-0.95 for a wire-rope
                       # purchase on plain sheaves
MU_RAIL = 0.10         # ASSUMED shoe-on-rail sliding friction, lubricated
                       # steel-on-anodised-aluminium; band 0.05-0.15
OBSTACLE_GATE_M = 100.0  # m — DESIGN GATE OF THIS FILE: the horizontal distance
                         # from the rail end at which the launch obstacle is
                         # assumed to stand. Section 8 turns it into a surface.
RAIL_ANGLE_DEG = 8.0   # deg — DESIGN CHOICE, and it is CHOSEN, not assumed:
                       # `best_rail_angle()` sweeps the elevation and returns the
                       # angle that puts the aircraft highest over the obstacle
                       # gate before the launch zoom eats its speed margin.
                       # selfcheck() asserts this constant equals that answer.
M_SHUTTLE = 3.0        # kg — ASSUMED shuttle, cradle and rope-end mass. Section 2
                       # computes what it costs and what a lighter one buys.
P_ATM = pd.P_SL
N_POLY = 1.35          # polytropic index for a fast (near-adiabatic) air
                       # expansion, diatomic gas with wall heat transfer;
                       # gamma = 1.40 is the adiabatic bound, 1.0 the isothermal

# ── bungee: linear elastic cord, released from full stretch to a residual tension
BUNGEE_U = 1200.0      # J/kg usable strain energy in natural-rubber shock cord at
                       # safe working strain — handbook band 900-1600 J/kg; the
                       # trade below is re-run at both ends
BUNGEE_BETA = 0.35     # ASSUMED residual tension at end of stroke, as a fraction
                       # of peak; 0 would mean the cord goes fully slack

# ── hydraulic: nitrogen-over-oil accumulator through a metering valve
HYD_RATIO = 1.05       # ASSUMED peak/mean force with a profiled metering valve
# ── NUMERICAL, NOT PHYSICAL ──────────────────────────────────────────────────
# The two constants below are search parameters, not statements about the
# launcher. They were typed as bare 1.05 at four sites, which the regression
# suite reported as five copies of HYD_RATIO's value in one file — a false
# collision, but a real maintenance hazard: nothing said which 1.05 was which,
# and changing the accumulator's peak/mean ratio would have silently changed a
# bisection bracket. They are named so the two meanings cannot be confused.
BRACKET_GROW = 1.05    # factor by which a search bracket is widened, or lifted
#                        off a degenerate end, until it contains the root
RATIO_SWEEP = (HYD_RATIO, 1.10, 1.20, 1.40, 1.70, 2.20)
#                        peak/mean force ratios swept in the source trade. The
#                        first entry IS the adopted HYD_RATIO, so the sweep
#                        starts at the design point rather than beside it.
HYD_PRECHARGE = 210e5  # Pa, standard bladder-accumulator working pressure
HYD_PUMP_MASS = 28.0   # kg, ASSUMED skid-mounted electric pump, motor and
                       # reservoir for a 210 bar circuit — a procurement item
HYD_OIL_RHO = 870.0    # kg/m^3, ISO VG32 hydraulic oil

# ── pressure-vessel mass. Thin-wall membrane: for a cylinder of volume V at
# pressure p, shell mass = 2 rho p V / sigma exactly (the radius cancels). Heads
# add ~30%. Real receivers carry flanges, bosses, a valve block and a minimum
# wall the membrane result does not know about, hence the realisation factor.
PV_HEADS = 1.30
PV_REALISATION = 2.0   # ASSUMED ratio of a real receiver's mass to the membrane
                       # + heads result; band 1.6-2.5 for small steel receivers
PV_STEEL_RHO = 7850.0
PV_STEEL_SIGMA = 150e6 # Pa, design hoop stress = 450 MPa yield / 3, the
                       # unfired-pressure-vessel convention


def vessel_mass(p_abs, volume_m3, rho=PV_STEEL_RHO, sigma=PV_STEEL_SIGMA):
    """Mass of a cylindrical pressure vessel of this volume at this pressure."""
    return PV_REALISATION * PV_HEADS * 2.0 * rho * p_abs * volume_m3 / sigma


def gas_work(p0, V0, r, n=N_POLY, p_atm=P_ATM):
    """Net work done by a polytropic expansion from V0 to r*V0 against p_atm."""
    return p0 * V0 * (1.0 - r ** (1.0 - n)) / (n - 1.0) - p_atm * V0 * (r - 1.0)


def pneumatic_geometry(E_shuttle, F_peak, p0, r, purchase, eta=ETA_MECH):
    """Bore, reservoir and stroke for a pneumatic launcher delivering E_shuttle.

    Two conditions fix the machine once the charge pressure p0 and the expansion
    ratio r = V_end/V_0 are chosen:
      (i)  peak shuttle force at x = 0 equals F_peak, which fixes the bore;
      (ii) the net expansion work times the transmission efficiency equals
           E_shuttle, which fixes the reservoir.
    The stroke then follows from the swept volume and the purchase ratio; it is
    an OUTPUT, not an input. Energy is independent of the purchase ratio — the
    purchase trades force for speed and nothing else.
    """
    A_p = F_peak * purchase / (eta * (p0 - P_ATM))
    w_specific = gas_work(p0, 1.0, r)              # work per m^3 of reservoir
    if w_specific <= 0.0:
        return None
    V0 = E_shuttle / (eta * w_specific)
    s_piston = V0 * (r - 1.0) / A_p
    return dict(A_p=A_p, bore=math.sqrt(4 * A_p / math.pi), V0=V0,
                s_piston=s_piston, stroke=purchase * s_piston, p0=p0, r=r,
                purchase=purchase, V_sw=V0 * (r - 1.0),
                m_vessel=vessel_mass(p0, V0),
                f_end=eta * A_p * (p0 * r ** -N_POLY - P_ATM) / purchase)


def r_for_stroke(E_shuttle, F_peak, p0, purchase, L_target, eta=ETA_MECH):
    """Expansion ratio that makes the stroke come out at L_target, by bisection.

    The limit r -> 1 (an infinite reservoir, constant force) gives the shortest
    possible stroke E/F_peak; every larger r decays the force and lengthens the
    rail. So the map r -> stroke is monotone and a bisection is exact.
    """
    lo, hi = 1.0 + 1e-9, 8.0
    if E_shuttle / F_peak >= L_target:
        return None                    # not reachable even at constant force
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        g = pneumatic_geometry(E_shuttle, F_peak, p0, mid, purchase, eta)
        if g is None or g["stroke"] > L_target:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


# ── the design point, chosen in `source_trade_report()` and used from there on
P_CHARGE_MAX = 30e5     # Pa abs — DESIGN CHOICE: the top of the range a portable
                        # two-stage reciprocating compressor reaches without an
                        # intensifier, and the pressure the receivers are rated at
PURCHASE = 4.0          # rope purchase ratio — DESIGN CHOICE, section 2
STROKE = 6.0            # m — DESIGN CHOICE set by the trade below; layer 2's
                        # implicit 5.0 m is shown there to be infeasible


def bungee_option(E_shuttle, F_peak, u=BUNGEE_U, beta=BUNGEE_BETA):
    """Cord mass, stroke and temperature sensitivity of an elastic-cord launcher.

    A linear cord released from peak tension F0 down to beta*F0 delivers mean
    force F0(1+beta)/2, so peak/mean = 2/(1+beta), and releases the fraction
    (1-beta^2) of the strain energy stored at full stretch.
    """
    ratio = 2.0 / (1.0 + beta)
    stroke = E_shuttle * ratio / F_peak
    # beta -> 1 is the degenerate "hold the tension constant" limit: the cord
    # gives back nothing, so the store is unbounded. Reported as infinite rather
    # than divided by zero.
    usable = 1.0 - beta * beta
    e_stored = (E_shuttle / (ETA_MECH * usable)) if usable > 0.0 else float("inf")
    # entropic (ideal-rubber) elasticity: retractive stress is proportional to
    # absolute temperature, so the energy stored at a fixed stretch is too.
    t_ref = pd.T_SL
    lo = (pd.ENG_TMIN + 273.15) / t_ref
    hi = (pd.ENG_TMAX + 273.15) / t_ref
    return dict(ratio=ratio, stroke=stroke, e_stored=e_stored,
                m_store=(e_stored / u if e_stored != float("inf") else float("inf")),
                e_lo=lo, e_hi=hi, v_lo=math.sqrt(lo), v_hi=math.sqrt(hi))


def hydraulic_option(E_shuttle, F_peak, purchase=PURCHASE, p_work=150e5,
                     ratio=HYD_RATIO, gas_ratio=10.0):
    """Accumulator, oil and pump mass for a metered-hydraulic launcher."""
    stroke = E_shuttle * ratio / F_peak
    A_ram = F_peak * purchase / (ETA_MECH * p_work)
    v_oil = A_ram * stroke / purchase
    v_gas = gas_ratio * v_oil          # so the accumulator pressure barely droops
    m_acc = vessel_mass(HYD_PRECHARGE, v_gas)
    m_oil = HYD_OIL_RHO * v_oil * 3.0  # 3x the swept volume lives in the circuit
    t_ref = pd.T_SL
    return dict(ratio=ratio, stroke=stroke, A_ram=A_ram,
                bore=math.sqrt(4 * A_ram / math.pi), v_oil=v_oil, v_gas=v_gas,
                m_store=m_acc + m_oil + HYD_PUMP_MASS, m_acc=m_acc, m_oil=m_oil,
                p_lo=(pd.ENG_TMIN + 273.15) / t_ref,
                p_hi=(pd.ENG_TMAX + 273.15) / t_ref)


def source_trade_report():
    _hdr(2, "THE ENERGY SOURCE — sized three ways to the same job")
    m_heavy = max(m for _, m in LOADOUTS)
    E = launch_energy(m_heavy, M_SHUTTLE)
    E_ac = launch_energy(m_heavy)
    print(f"  the job: put {E_ac:,.0f} J into a {m_heavy:.2f} kg aeroplane and"
          f" {E-E_ac:,.0f} J into a")
    print(f"  {M_SHUTTLE:.1f} kg shuttle = {E:,.0f} J at the shuttle, without exceeding"
          f" layer 2's")
    print(f"  {F_SHOE_LIM:,.0f} N shoe limit load at any point of the stroke.")
    print(f"\n  MINIMUM CONCEIVABLE STROKE = E / F_limit ="
          f" {E/F_SHOE_LIM:.2f} m, at a perfectly")
    print(f"  constant force. Layer 2's implicit {SD_STROKE:.2f} m stroke"
          f" (sd.joint_report()) is SHORTER than")
    print(f"  that, so no launcher of any architecture fires the heavy load-out off a")
    print(f"  {SD_STROKE:.1f} m stroke inside layer 2's own fitting. That is finding U-1.")

    bg = bungee_option(E, F_SHOE_LIM)
    hy = hydraulic_option(E, F_SHOE_LIM)
    r_pn = r_for_stroke(E, F_SHOE_LIM, P_CHARGE_MAX, PURCHASE, STROKE)
    pn = pneumatic_geometry(E, F_SHOE_LIM, P_CHARGE_MAX, r_pn, PURCHASE)
    pn_ratio = F_SHOE_LIM / (E / pn["stroke"])

    print(f"\n  {'architecture':<26}{'pk/mean':>8}{'stroke':>8}{'store':>8}"
          f"{'store mass':>12}{'exit speed over':>18}")
    print(f"  {'':<26}{'force':>8}{'m':>8}{'':>8}{'kg':>12}"
          f"{pd.ENG_TMIN:>8.0f}..{pd.ENG_TMAX:.0f} C")
    print(f"  {'elastic cord (bungee)':<26}{bg['ratio']:8.2f}{bg['stroke']:8.2f}"
          f"{bg['e_stored']/1000:7.1f}kJ{bg['m_store']:12.1f}"
          f"{bg['v_lo']-1:+9.1%}{bg['v_hi']-1:+8.1%}")
    print(f"  {'pneumatic, air receiver':<26}{pn_ratio:8.2f}{pn['stroke']:8.2f}"
          f"{pn['V0']*1000:7.1f}L{pn['m_vessel']:12.1f}"
          f"{0.0:+9.1%}{0.0:+8.1%}")
    print(f"  {'hydraulic, N2 accumulator':<26}{hy['ratio']:8.2f}{hy['stroke']:8.2f}"
          f"{hy['v_gas']*1000:7.1f}L{hy['m_store']:12.1f}"
          f"{math.sqrt(hy['p_lo'])-1:+9.1%}{math.sqrt(hy['p_hi'])-1:+8.1%}")

    print(_wrap(
        "The temperature columns are the physics of each store, not a margin. "
        "Rubber is an ENTROPIC spring: retractive stress goes as absolute "
        "temperature, so the energy held at a fixed stretch goes as T and the "
        f"exit speed as sqrt(T). Across the engine's own {pd.ENG_TMIN:.0f} to "
        f"{pd.ENG_TMAX:.0f} C qualification band that is a "
        f"{bg['v_hi']/bg['v_lo']-1:.0%} spread in release speed from ambient "
        "temperature alone, and the cold end is worse than the ideal law because "
        "natural rubber strain-crystallises below about 0 C. A gas charged to a "
        "GAUGE PRESSURE has no first-order temperature sensitivity at all: the "
        "expansion work is a function of p0, V0 and the expansion ratio, and the "
        "crew sets p0 on a gauge. A sealed nitrogen accumulator sits between the "
        "two — its precharge does move with temperature, and it has to be "
        "re-set, and at the cold end the oil viscosity that the metering valve "
        "depends on has changed by an order of magnitude.", 2))
    print(_wrap(
        "SELECTION: PNEUMATIC. It wins on the two things that actually decide "
        "this. First, the charge is a number on a gauge, which is the only way to "
        "implement the per-load-out charge schedule layer 2 correctly demands - a "
        "fixed-energy launcher fires the light load-out hardest. Second, it is "
        "temperature-blind, and a launcher whose release speed moves "
        f"{bg['v_hi']/bg['v_lo']-1:.0%} with the weather on an aircraft launched "
        "at 1.2 Vs is a launcher that stalls aeroplanes on cold mornings. The "
        "bungee is lighter to buy and it is what this class of UAV usually uses; "
        "it is rejected here because this aircraft has already grown 27% and has "
        "no speed margin left to spend on ambient temperature. The hydraulic "
        "option gives the best force profile and the shortest rail and is "
        "rejected on the pump, the oil, the cold-start behaviour and a metering "
        "valve whose failure mode is an aircraft off the end of the rail below "
        "flying speed.", 2))
    return dict(bungee=bg, hydraulic=hy, pneumatic=pn, pn_ratio=pn_ratio, E=E)


# ═══════════════════════════ 3. THE STROKE, INTEGRATED — not a mean acceleration
# Layer 2 divides v^2 by 2L and calls the answer the launch acceleration. That is
# the acceleration a launcher would produce if its force were constant, and no
# launcher's force is constant. The profile below is integrated in TIME by RK4
# with, at every step: the polytropic gas force through the purchase, the
# propeller thrust the engine is already making, the gravity component along the
# inclined rail, the rail friction on the load still resting on it, and the
# aircraft's own aerodynamic drag, which is not negligible at 20 m/s.

CL_RAIL = CLMAX / 1.44        # the CL the aircraft must be at when it leaves the
                              # rail: level flight at 1.2 Vs is CLMAX / 1.2^2
_PROP = {}


def prop_launch_thrust(v, rho=None):
    """Propeller thrust at speed v, sea level, wide-open throttle.

    Bounded below by the momentum-theory static thrust `pd.prop_match()` returns
    for the propeller `prop` actually selected, and above by the power-limited
    eta*P/V branch of the same function. Both are layer 1's own expressions
    evaluated at `prop`'s selected diameter; nothing here is a new thrust model.
    """
    if "D" not in _PROP:
        import fischer26m_mass as _ms
        blade, ev = _ms.selected_prop()
        _PROP["D"] = blade["D"]
        _PROP["launch"] = ev.get("launch")
    rho = RHO_SL if rho is None else rho
    # engine power lapses with density on layer 1's own Gagg-Ferrar relation,
    # evaluated at the DENSITY altitude rather than the geometric one
    P = pd.power_available(density_altitude(rho))
    _, t_static = pd.prop_match(max(v, 1.0), rho, P, _PROP["D"])
    if v < 1e-3:
        return t_static
    t_power = pd.ETA_PROP * max(P - pd.P_ACCESSORY, 0.0) / v
    return min(t_static, t_power)


_POLAR_CACHE = {}


def _launch_polar(v, rho=None):
    """Layer 1's own polar at sea level with stores, cached in 0.25 m/s bins.

    Over a 0.6 s stroke the polar moves only through Reynolds number, and it
    changes by well under 1% across the whole speed range; binning it keeps the
    RK4 integration affordable. `selfcheck()` asserts the binned and unbinned
    exit speeds agree to better than 0.01 m/s.
    """
    rho = RHO_SL if rho is None else rho
    key = (int(round(v * 4.0)), round(rho, 5))
    if key not in _POLAR_CACHE:
        _POLAR_CACHE[key] = pd.drag_polar(max(key[0] / 4.0, 1.0), rho,
                                          pd.MU_SL, stores=True)
    return _POLAR_CACHE[key]


def _rail_forces(x, v, m, g_geom, theta, mu=MU_RAIL, m_sh=M_SHUTTLE, rho=None):
    """Every force acting along the rail at station x and speed v.

    Returns (F_gas_at_shuttle, T, D, W_along, F_friction, N_ac, N_sh).
    """
    A_p, V0, R = g_geom["A_p"], g_geom["V0"], g_geom["purchase"]
    p0 = g_geom["p0"]
    V = V0 + A_p * x / R
    p = p0 * (V0 / V) ** N_POLY
    F_gas = ETA_MECH * A_p * max(p - P_ATM, 0.0) / R
    rho = RHO_SL if rho is None else rho
    q = 0.5 * rho * v * v
    CD0, k, _e, _pt = _launch_polar(v, rho)
    D = q * S * (CD0 + k * CL_RAIL * CL_RAIL)
    L = q * S * CL_RAIL
    N_ac = max(m * G0 * math.cos(theta) - L, 0.0)
    N_sh = m_sh * G0 * math.cos(theta)
    W_along = (m + m_sh) * G0 * math.sin(theta)
    return (F_gas, prop_launch_thrust(v, rho), D, W_along,
            mu * (N_ac + N_sh), N_ac, N_sh)


def stroke_integrate(m, g_geom, theta_deg=RAIL_ANGLE_DEG, dt=1.0e-3,
                     m_sh=M_SHUTTLE, mu=MU_RAIL, samples=41, rho=None):
    """RK4 integration of the whole stroke. Returns the trace and the end state."""
    theta = math.radians(theta_deg)
    m_eff = m + m_sh
    L_max = g_geom["stroke"]

    def accel(x, v):
        F_gas, T, D, W, Ff, _na, _ns = _rail_forces(x, v, m, g_geom, theta, mu,
                                                    m_sh, rho)
        return (F_gas + T - D - W - Ff) / m_eff

    x = v = t = 0.0
    trace, a_peak, f_shoe_peak = [], 0.0, 0.0
    n = 0
    while x < L_max - 1e-12 and t < 5.0:
        # land the last step exactly on the rail end, so the answer is a property
        # of the launcher and not of the step size
        h = dt if (x + dt * v) <= L_max else max((L_max - x) / max(v, 1e-9), 1e-9)
        k1x, k1v = v, accel(x, v)
        k2x, k2v = v + 0.5 * h * k1v, accel(x + 0.5 * h * k1x, v + 0.5 * h * k1v)
        k3x, k3v = v + 0.5 * h * k2v, accel(x + 0.5 * h * k2x, v + 0.5 * h * k2v)
        k4x, k4v = v + h * k3v, accel(x + h * k3x, v + h * k3v)
        a0 = k1v
        # the shoe force is what layer 2's fitting carries: the aircraft's own
        # equation of motion solved for the force the shuttle applies to it.
        _fg, T, D, _W, _Ff, N_ac, _Ns = _rail_forces(x, v, m, g_geom, theta, mu,
                                                     m_sh, rho)
        F_shoe = m * a0 - T + D + m * G0 * math.sin(theta) + mu * N_ac
        a_peak = max(a_peak, a0)
        f_shoe_peak = max(f_shoe_peak, F_shoe)
        if n % max(1, int((L_max / max(v, 1.0)) / dt / samples) or 1) == 0:
            trace.append((t, x, v, a0, F_shoe))
        x = min(x + h * (k1x + 2 * k2x + 2 * k3x + k4x) / 6.0, L_max)
        v += h * (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
        t += h
        n += 1
    _fg, T, D, _W, _Ff, N_ac, _Ns = _rail_forces(x, v, m, g_geom, theta, mu,
                                                 m_sh, rho)
    a_end = accel(x, v)
    trace.append((t, x, v, a_end,
                  m * a_end - T + D + m * G0 * math.sin(theta) + mu * N_ac))
    return dict(t=t, x=x, v=v, a_peak=a_peak, f_shoe_peak=f_shoe_peak,
                trace=trace, m=m, m_eff=m_eff,
                ke=0.5 * m_eff * v * v, a_mean=v * v / (2 * max(x, 1e-9)))


def charge_for(m, stroke=STROKE, purchase=PURCHASE, p_max=P_CHARGE_MAX,
               theta_deg=RAIL_ANGLE_DEG, m_sh=M_SHUTTLE, hardware=None,
               rho=None):
    """Charge pressure that makes the integrated exit speed equal 1.2 Vs at mass m.

    The hardware (bore, reservoir, stroke) is FIXED once, at the heavy load-out.
    Only the charge pressure changes between load-outs, which is exactly the
    per-load-out charge schedule layer 2 asks for and a fixed-energy launcher
    cannot deliver.
    """
    hw = hardware if hardware is not None else design_hardware()
    key = (round(m, 6), stroke, purchase, p_max, theta_deg, m_sh,
           round(hw["V0"], 9), round(hw["A_p"], 12), round(hw["stroke"], 9),
           None if rho is None else round(rho, 6))
    if key in _CHARGE_CACHE:
        return _CHARGE_CACHE[key]
    v_want = v_release(m, rho)
    lo, hi = BRACKET_GROW * P_ATM, p_max
    best = None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        g = dict(hw); g["p0"] = mid
        r = stroke_integrate(m, g, theta_deg, m_sh=m_sh, rho=rho)
        best = (mid, r)
        if r["v"] < v_want:
            lo = mid
        else:
            hi = mid
        # 1 Pa of charge pressure is far finer than any gauge and finer than the
        # integrator's own convergence; stopping there saves most of the work.
        if abs(r["v"] - v_want) < 1e-4 or (hi - lo) < 1.0:
            break
    _CHARGE_CACHE[key] = best
    return best


_HW = {}
_CHARGE_CACHE = {}


R_EXPANSION = 1.20     # V_end / V_0 — DESIGN CHOICE. It alone sets the shape of
                       # the force profile: r -> 1 is a constant force and an
                       # infinite reservoir, larger r is a smaller bottle and a
                       # more peaked stroke. 1.20 is the knee of that trade and
                       # section 3 prints the sweep it was chosen off.


def hardware_for_energy(E_design, r=R_EXPANSION, p_max=P_CHARGE_MAX,
                        purchase=PURCHASE, f_peak=None):
    """Bore, reservoir and stroke for a launcher built to store E_design.

    The peak shuttle force is pinned to layer 2's shoe limit load, which fixes
    the bore once the charge pressure and the purchase are chosen. The reservoir
    then follows from the energy, and the STROKE follows from the reservoir: it
    is an output of the design, not an input to it.
    """
    f_peak = F_SHOE_LIM if f_peak is None else f_peak
    return pneumatic_geometry(E_design, f_peak, p_max, r, purchase)


def design_hardware(p_max=P_CHARGE_MAX, purchase=PURCHASE, r=R_EXPANSION,
                    tol=1e-4):
    """Close the launcher on the governing (heaviest) load-out.

    The sizing in section 2 is an ideal-gas energy balance: it knows nothing
    about rail friction, the gravity component on an inclined rail, or the
    aircraft's own drag at 20 m/s. Those are real and they are integrated, so the
    machine is grown — reservoir and stroke together, at a fixed peak force —
    until the INTEGRATED exit speed equals the required release speed. The ratio
    of the closed energy to the ideal energy is the launcher's loss factor and it
    is reported rather than assumed.
    """
    key = (p_max, purchase, r)
    if key in _HW:
        return _HW[key]
    m_gov = max(m for _, m in LOADOUTS)
    v_want = v_release(m_gov)
    E_ideal = launch_energy(m_gov, M_SHUTTLE)

    def exit_speed(E):
        hw = hardware_for_energy(E, r, p_max, purchase)
        if hw is None:
            return None, None
        return stroke_integrate(m_gov, hw)["v"], hw

    lo, hi = E_ideal, BRACKET_GROW * E_ideal
    while exit_speed(hi)[0] < v_want:
        hi *= BRACKET_GROW
        if hi > 4.0 * E_ideal:
            raise RuntimeError("no reservoir closes the launcher")
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if exit_speed(mid)[0] < v_want:
            lo = mid
        else:
            hi = mid
        if (hi - lo) / E_ideal < tol:
            break
    hw = hardware_for_energy(hi, r, p_max, purchase)
    res = stroke_integrate(m_gov, hw)
    hw.update(E_ideal=E_ideal, E_design=hi, loss_factor=hi / E_ideal,
              m_gov=m_gov, v_gov=res["v"], v_gov_req=v_want,
              a_gov=res["a_peak"], f_gov=res["f_shoe_peak"])
    _HW[key] = hw
    return hw


@_memo
def expansion_sweep(p_max=P_CHARGE_MAX, purchase=PURCHASE):
    """How the expansion ratio trades reservoir size against rail length."""
    m_gov = max(m for _, m in LOADOUTS)
    E = launch_energy(m_gov, M_SHUTTLE)
    rows = []
    for r in RATIO_SWEEP:
        g = hardware_for_energy(E, r, p_max, purchase)
        res = stroke_integrate(m_gov, g)
        rows.append((r, g["stroke"], g["V0"], g["m_vessel"],
                     F_SHOE_LIM / (E / g["stroke"]), res["v"]))
    return rows


@_memo
def shuttle_penalty(hw=None):
    """What the shuttle costs, at the load-out that governs the launcher.

    The charge pressure is re-solved for each shuttle mass, so each row still
    exits at exactly 1.2 Vs. The airframe's g and the shoe force do NOT move with
    shuttle mass — the exit speed and the stroke fix the aircraft's own
    acceleration — so the entire penalty appears as charge pressure, i.e. as
    reservoir energy, and it bites when it runs into the compressor's ceiling.
    """
    hw = design_hardware() if hw is None else hw
    m_gov = hw["m_gov"]
    rows = []
    for ms_ in (0.0, 1.5, M_SHUTTLE, 4.5, 6.0):
        p, res = charge_for(m_gov, hardware=hw, m_sh=ms_)
        rows.append((ms_, ms_ / (m_gov + ms_), p, res["v"], res["a_peak"],
                     res["f_shoe_peak"], p > P_CHARGE_MAX * 0.999))
    return rows


def launcher_report():
    hw = design_hardware()
    _hdr(3, "THE LAUNCHER, DESIGNED — stroke, geometry and the integrated profile")
    print("  3.1  EXPANSION-RATIO TRADE — reservoir against rail, at a fixed peak force")
    print(f"\n    {'V_end/V_0':>10}{'rail m':>9}{'reservoir L':>13}{'vessel kg':>11}"
          f"{'peak/mean':>11}{'exit m/s':>10}")
    for r, L, V0, mv, pm, v in expansion_sweep():
        print(f"    {r:10.2f}{L:9.2f}{V0*1000:13.1f}{mv:11.1f}{pm:11.2f}{v:10.2f}")
    print(_wrap(
        f"r = {R_EXPANSION:.2f} is taken. Below it the reservoir grows fast for a rail "
        "that barely shortens; above it the rail grows fast for a bottle that barely "
        "shrinks, and the profile gets peakier, which costs shoe margin. Every row is "
        "sized to the same IDEAL energy, so every row falls short of the "
        f"{v_release(max(m for _, m in LOADOUTS)):.2f} m/s the governing load-out needs "
        "— by the friction, gravity and drag an energy balance cannot see, and by a "
        "little more as the rail lengthens. That shortfall is why 3.2 closes the design "
        "on the INTEGRATED exit speed instead.", 4))

    print(f"\n  3.2  THE MACHINE")
    print(f"    energy source                    air, {hw['p0']/1e5:.0f} bar abs charge,"
          f" polytropic n = {N_POLY:.2f}")
    print(f"    reservoir                        {hw['V0']*1000:7.1f} L"
          f"   ({hw['V0']/hw['V_sw']:.1f} x the swept volume)")
    print(f"    receiver mass (membrane x{PV_REALISATION:.1f})    {hw['m_vessel']:7.1f} kg")
    print(f"    ram bore                         {hw['bore']*1000:7.1f} mm"
          f"   piston stroke {hw['s_piston']:.2f} m")
    print(f"    rope purchase                    {hw['purchase']:7.1f} : 1")
    print(f"    SHUTTLE STROKE (rail working)    {hw['stroke']:7.2f} m")
    print(f"    rail overall (holdback + runout) {hw['stroke']*1.18:7.2f} m"
          f"   (+18% ASSUMED for the")
    print(f"                                             holdback bay and the shuttle"
          f" arrestor)")
    print(f"    rail elevation                   {RAIL_ANGLE_DEG:7.1f} deg")
    print(f"    energy stored / ideal energy     {hw['loss_factor']:7.3f}"
          f"   the friction, gravity and drag")
    print(f"                                             losses the ideal sizing"
          f" cannot see")
    print(_wrap(
        f"The rail is {hw['stroke']:.2f} m of working stroke against layer 2's implicit "
        f"{SD_STROKE:.2f} m — {hw['stroke']/SD_STROKE-1:+.0%}. It is not a choice: the "
        "shoe limit load caps the force, the required release speed at the heavy "
        "load-out fixes the energy, and stroke = energy / mean force follows. The "
        "only ways to shorten it are a stronger shoe fitting, a lighter aeroplane "
        "or a bigger wing.", 4))

    print(f"\n  3.3  THE ACCELERATION PROFILE, INTEGRATED — governing load-out"
          f" ({hw['m_gov']:.2f} kg)")
    res = stroke_integrate(hw["m_gov"], hw)
    print(f"\n    {'t ms':>7}{'x m':>8}{'v m/s':>8}{'a m/s^2':>10}{'a g':>7}"
          f"{'shoe N':>9}{'p bar':>8}")
    step = max(1, len(res["trace"]) // 14)
    for k, (t, x, v, a, F) in enumerate(res["trace"]):
        if k % step and k != len(res["trace"]) - 1:
            continue
        V = hw["V0"] + hw["A_p"] * x / hw["purchase"]
        p = hw["p0"] * (hw["V0"] / V) ** N_POLY
        print(f"    {t*1000:7.1f}{x:8.2f}{v:8.2f}{a:10.1f}{a/G0:7.2f}{F:9,.0f}"
              f"{p/1e5:8.2f}")
    print(f"\n    peak acceleration   {res['a_peak']:6.1f} m/s^2 = {res['a_peak']/G0:.2f} g")
    print(f"    mean acceleration   {res['a_mean']:6.1f} m/s^2 = {res['a_mean']/G0:.2f} g"
          f"   (what layer 2 computes)")
    print(f"    peak / mean         {res['a_peak']/res['a_mean']:6.2f}"
          f"   — layer 2's single figure understates the airframe's")
    print(f"                               peak longitudinal g by"
          f" {res['a_peak']/res['a_mean']-1:.0%}")
    print(f"    stroke time         {res['t']*1000:6.0f} ms")
    print(f"    PEAK SHOE FORCE     {res['f_shoe_peak']:6,.0f} N against layer 2's"
          f" {F_SHOE_LIM:,.0f} N limit")
    ms_shoe = F_SHOE_LIM / res["f_shoe_peak"] - 1
    print(f"    margin of safety    {ms_shoe:+6.2f}"
          f"   {'PASSES' if ms_shoe >= 0 else 'FAILS'}")

    print(f"\n  3.4  THE CHARGE SCHEDULE — one machine, three load-outs")
    print(f"\n    {'load-out':<24}{'mass kg':>9}{'V_exit':>8}{'charge bar':>12}"
          f"{'peak g':>9}{'shoe N':>9}{'shoe MS':>9}")
    sched = []
    for label, m in LOADOUTS:
        p, r = charge_for(m, hardware=hw)
        ms_ = F_SHOE_LIM / r["f_shoe_peak"] - 1
        sched.append((label, m, p, r))
        print(f"    {label:<24}{m:9.2f}{r['v']:8.2f}{p/1e5:12.2f}"
              f"{r['a_peak']/G0:9.2f}{r['f_shoe_peak']:9,.0f}{ms_:+9.2f}")
    print(_wrap(
        "Every row is the SAME hardware at a different gauge reading, and every row "
        "exits at its own 1.2 Vs. That is what layer 2's charge schedule asks for "
        "and what a fixed-energy launcher — a bungee wound to a fixed number of "
        "turns — cannot do: on a fixed charge the light load-out is fired hardest, "
        "which is the one carrying the least structure.", 4))

    print(f"\n  3.5  THE SHUTTLE, AND WHAT IT COSTS")
    print(f"    at the governing load-out ({hw['m_gov']:.2f} kg), charge re-solved"
          f" so every row still exits at 1.2 Vs")
    v_req = v_release(hw["m_gov"])
    print(f"\n    {'shuttle kg':>11}{'% launched':>12}{'charge bar':>12}"
          f"{'exit m/s':>10}{'vs 1.2Vs':>10}{'peak g':>9}{'shoe N':>9}")
    for ms_, frac, p, v, a, F, over in shuttle_penalty(hw):
        flag = "" if v >= v_req - 1e-3 else "  SHORT: at the cap"
        print(f"    {ms_:11.1f}{frac:12.1%}{p/1e5:12.2f}{v:10.2f}"
              f"{v/v_req-1:+10.1%}{a/G0:9.2f}{F:9,.0f}{flag}")
    print(_wrap(
        f"The {M_SHUTTLE:.1f} kg shuttle is {M_SHUTTLE/(hw['m_gov']+M_SHUTTLE):.1%} of the "
        "launched mass and takes that share of the energy with it, all of which is "
        "then thrown into the arrestor and lost. The airframe's g and the shoe force "
        "do not move with it — the exit speed and the stroke fix those — so the "
        "penalty is entirely charge pressure, and it bites by running the receiver "
        "into the compressor's ceiling on the heavy load-out. The shuttle also has "
        "to be stopped from 21 m/s in under a metre at the end of every stroke, so "
        "it cannot be made arbitrarily light. Its mass is an ASSUMPTION of this file "
        "and it is the launcher parameter a real design iteration would move first.", 4))
    return dict(hw=hw, res=res, sched=sched)


# ═══════════════════════════ 4. RELEASE CONDITIONS — tip-off, crosswind, slope
# Nothing upstream asks what the aeroplane is DOING at the instant it leaves the
# rail. It is doing four things that matter: it is being pushed at the keel while
# its mass sits above the keel, so it wants to rotate; it is on a flight path set
# by the rail and not by the climb gradient it can hold; it is in whatever
# sideslip the crosswind puts it in at 20 m/s; and it is on ground the crew found
# rather than ground the designer chose.

D_PAD = 0.50           # m — DESIGN CHOICE: fore/aft spacing of the two rail pads
                       # on the keel. It is bounded above by the keel length
                       # between the forward and aft store bays and below by the
                       # pitch restraint it has to provide during the stroke.
Z_SHOE_STANDOFF = 0.03 # m — ASSUMED shoe standoff below the fuselage belly line
CROSSWIND_THROW_FRAC = 0.50   # ASSUMED share of the available control throw that
                              # may be spent on a launch transient; the rest is
                              # reserve for the gust that arrives with it
V_EXIT_TOL = 0.03      # +-3% ASSUMED release-speed tolerance the site rules must
                       # hold (gauge accuracy, receiver temperature, friction)


def _launch_state():
    """Mass, CG and pitch inertia at launch, from `dyn`'s own launch load-out."""
    import fischer26m_dyn as dyn
    return dyn.LOADOUTS[0].props()


@_memo
def tipoff(m=None, hw=None, d_pad=None):
    """Rotation at release, from the pad geometry and the stroke acceleration.

    While both pads are on the rail the aircraft cannot rotate: the shuttle pushes
    at the keel, the inertia reacts at the CG a distance z above it, and the pad
    couple holds the difference. The instant the FORWARD pad clears the rail end
    the couple has one arm left, and for the time the aircraft takes to travel the
    pad spacing it rotates about the aft pad under the d'Alembert moment of its
    own longitudinal acceleration. That is the tip-off, and it is nose-UP, which
    on an aircraft released at 1.2 Vs is the dangerous direction.
    """
    st = _launch_state()
    m = st["m"] if m is None else m
    hw = design_hardware() if hw is None else hw
    _p, res = charge_for(m, hardware=hw)
    a_end = res["trace"][-1][3]
    v = res["v"]
    d_pad = D_PAD if d_pad is None else d_pad
    z_arm = pd.H_FUSE / 2.0 + Z_SHOE_STANDOFF       # CG above the shoe/pad plane
    x_pad_aft = X_SHOE + d_pad / 2.0
    d = st["x_cg"] - x_pad_aft
    I_pad = st["Iyy"] + m * d * d
    M = m * a_end * z_arm                            # nose-up, N.m
    alpha = M / I_pad
    dt = d_pad / v
    return dict(m=m, v=v, a_end=a_end, z_arm=z_arm, d=d, Iyy=st["Iyy"],
                I_pad=I_pad, M=M, alpha=alpha, dt=dt,
                dtheta=0.5 * alpha * dt * dt, q=alpha * dt,
                lead=d_pad, x_cg=st["x_cg"], x_pad_aft=x_pad_aft)


X_SHOE = [a for n, _m, a, _n in pd.MASS_ITEMS if n.startswith("catapult shoe")][0]


@_memo
def release_path(m=None, hw=None, theta_deg=RAIL_ANGLE_DEG):
    """Flight path at release against the climb gradient the aircraft can hold.

    The rail points the aircraft at its own elevation angle. The steady climb
    gradient it can actually hold at that speed is thrust minus drag over weight
    on `mass`'s corrected polar. If the rail is steeper than the gradient — and it
    is — the flight path droops after release and the aircraft trades the height
    the rail gave it for the speed it needs. This computes both and the height
    excursion that follows.
    """
    import fischer26m_mass as ms
    m = MTOW if m is None else m
    hw = design_hardware() if hw is None else hw
    _p, res = charge_for(m, hardware=hw)
    v = res["v"]
    T = prop_launch_thrust(v)
    ap = ms.aero_point(v, 0.0, m, bays="loaded")
    W = m * G0
    grad = (T - ap["T"]) / W
    th_rail = math.radians(theta_deg)
    # energy-height view: the aircraft leaves on the rail's flight path with the
    # excess power it has. If sin(gamma_rail) exceeds the gradient the excess
    # power can hold, the shortfall is paid out of kinetic energy.
    dv_dt = G0 * (grad - math.sin(th_rail))
    t_to_gamma = None
    if dv_dt < 0.0:
        # speed decays until the aircraft is at 1.0 Vs; that is the time available
        # for the autopilot to lower the nose onto the sustainable gradient.
        vs = pd.stall_speed(m, RHO_SL, CLMAX)
        t_to_gamma = (v - vs) / abs(dv_dt)
    return dict(v=v, T=T, D=ap["T"], grad=grad, grad_deg=math.degrees(math.asin(
        max(-1.0, min(1.0, grad)))), rail_deg=theta_deg, dv_dt=dv_dt,
        t_to_stall=t_to_gamma, m=m, LD=ap["LD"])


def _tau_flap(cf_over_c):
    """Control-surface effectiveness parameter.

    Standard thin-aerofoil result tau = 1 - (theta - sin theta)/pi with
    theta = acos(2 cf/c - 1). Used for the rudder and aileron below; it is the
    same relation Perkins & Hage and Roskam tabulate.
    """
    th = math.acos(2.0 * cf_over_c - 1.0)
    return 1.0 - (th - math.sin(th)) / math.pi


@_memo
def crosswind_limit(m=None, hw=None):
    """Crosswind at which a stated share of yaw or roll control is used up.

    At release the aircraft is at v_exit with the crosswind unchanged, so its
    sideslip is atan(Vw/v_exit) — the worst sideslip of the whole sortie, because
    v_exit is the lowest speed it ever flies at. `dyn`'s Cn_beta and Cl_beta are
    used directly; the rudder and aileron powers are built from the same fin and
    aileron geometry layer 1 fixed, with the thin-aerofoil effectiveness above.
    """
    import fischer26m_dyn as dyn
    m = MTOW if m is None else m
    hw = design_hardware() if hw is None else hw
    _p, res = charge_for(m, hardware=hw)
    v = res["v"]
    cn_beta = dyn.sd_cn_beta()[0]
    cl_beta = dyn.sd_cl_beta()[0]
    a_v = dyn.fin_slope()
    tau_r = _tau_flap(pd.FRAC_RUDDER_C)
    cy_dr = a_v * dyn.ETA_V * (pd.S_VT / S) * tau_r
    cn_dr = -cy_dr * pd.L_TAIL / B
    cl_da = dyn.cl_da()
    import fischer26m_sys as sysm
    d_r_max = sysm.DELTA_RUD_MAX * CROSSWIND_THROW_FRAC
    d_a_max = sysm.DELTA_AIL_MAX * CROSSWIND_THROW_FRAC
    beta_yaw = abs(cn_dr) * d_r_max / abs(cn_beta)
    beta_roll = abs(cl_da) * d_a_max / abs(cl_beta)
    beta = min(beta_yaw, beta_roll)
    return dict(v=v, cn_beta=cn_beta, cl_beta=cl_beta, cn_dr=cn_dr, cl_da=cl_da,
                tau_r=tau_r, beta_yaw=beta_yaw, beta_roll=beta_roll, beta=beta,
                vw_yaw=v * math.tan(beta_yaw), vw_roll=v * math.tan(beta_roll),
                vw=v * math.tan(beta),
                governed_by="yaw" if beta_yaw < beta_roll else "roll",
                d_r_max=d_r_max, d_a_max=d_a_max)


@_memo
def slope_sensitivity(m=None, hw=None, slopes=(-6, -4, -2, 0, 2, 4, 6)):
    """Exit speed and release flight path against ground slope under the rail."""
    m = MTOW if m is None else m
    hw = design_hardware() if hw is None else hw
    p_nom, _r = charge_for(m, hardware=hw)
    g = dict(hw); g["p0"] = p_nom
    rows = []
    v_want = v_release(m)
    for s in slopes:
        res = stroke_integrate(m, g, theta_deg=RAIL_ANGLE_DEG + s)
        rows.append((s, RAIL_ANGLE_DEG + s, res["v"], res["v"] / v_want - 1.0))
    return rows, p_nom, v_want


@_memo
def rail_angle_trade(m=None, hw=None, angles=(5, 6, 7, 8, 9, 10, 12, 14, 16)):
    """Rail elevation against the height it buys and the speed it costs.

    A steeper rail points the aircraft over the trees but is steeper than the
    gradient the aircraft can hold, so it also spends kinetic energy. Both sides
    are computed: the height at a 100 m obstacle gate, and the time the autopilot
    has before the speed falls to 1.1 Vs.
    """
    import fischer26m_mass as ms
    m = MTOW if m is None else m
    hw = design_hardware() if hw is None else hw
    vs = pd.stall_speed(m, RHO_SL, CLMAX)
    rows = []
    for th in angles:
        p, res = charge_for(m, hardware=hw, theta_deg=th)
        v = res["v"]
        ap = ms.aero_point(v, 0.0, m, bays="loaded")
        grad = (prop_launch_thrust(v) - ap["T"]) / (m * G0)
        dv_dt = G0 * (grad - math.sin(math.radians(th)))
        v_floor = 1.1 * vs
        if dv_dt < 0.0:
            t_hold = (v - v_floor) / abs(dv_dt)
            s_hold = 0.5 * (v + v_floor) * t_hold
        else:
            t_hold, s_hold = float("inf"), float("inf")
        h_gate = min(OBSTACLE_GATE_M, s_hold) * math.sin(math.radians(th))
        rows.append((th, p, v, grad, dv_dt, t_hold, s_hold, h_gate))
    return rows, vs


@_memo
def best_rail_angle(m=None, lo=4.0, hi=18.0, step=0.5):
    """The rail elevation that puts the aircraft highest over the obstacle gate.

    Shallow rails clear the gate with the speed intact but barely climb; steep
    rails climb fast but run the speed down before the gate. The maximum is
    interior and this finds it on a half-degree sweep, so the rail angle in this
    file is a computed answer and not a handbook number.
    """
    angles = [lo + step * i for i in range(int((hi - lo) / step) + 1)]
    rows, _vs = rail_angle_trade(m=m, angles=angles)
    best = max(rows, key=lambda r: r[7])
    return best[0], best[7], rows


def release_report():
    _hdr(4, "AT THE INSTANT OF RELEASE — tip-off, flight path, crosswind, slope")
    to = tipoff()
    print("  4.1  TIP-OFF")
    print(f"    pad spacing on the keel          {D_PAD*1000:6.0f} mm"
          f"   (DESIGN CHOICE)")
    print(f"    CG above the shoe/pad plane      {to['z_arm']*1000:6.0f} mm")
    print(f"    CG relative to the aft pad       {to['d']*1000:+6.0f} mm"
          f"   (negative = CG is FORWARD of it)")
    print(f"    pitch inertia about the aft pad  {to['I_pad']:6.2f} kg.m^2"
          f"   (dyn's Iyy {to['Iyy']:.2f} + m d^2)")
    print(f"    acceleration at the rail end     {to['a_end']:6.1f} m/s^2"
          f" = {to['a_end']/G0:.2f} g")
    print(f"    unbalanced nose-up moment        {to['M']:6.1f} N.m")
    print(f"    angular acceleration             {to['alpha']:6.2f} rad/s^2")
    print(f"    time on one pad                  {to['dt']*1000:6.1f} ms"
          f"   (pad spacing / exit speed)")
    print(f"    ROTATION AT RELEASE              {math.degrees(to['dtheta']):6.2f} deg"
          f"   pitch rate {math.degrees(to['q']):.1f} deg/s, nose-up")
    print(_wrap(
        "The direction is what matters. The shuttle pushes at the keel and the mass "
        f"sits {to['z_arm']*1000:.0f} mm above it, so the d'Alembert moment is nose-UP, and "
        "an aircraft released at 1.2 Vs has 1.44 in CL between it and the stall — "
        f"{math.degrees(to['dtheta']):.2f} deg of it is spent on the tip-off before the "
        "autopilot has a sample. The rotation is small because the pad spacing is "
        "short and the exit speed is high; it grows as the SQUARE of the pad "
        "spacing and inversely with exit speed, so a longer-legged shoe on a "
        "slower launch is where this bites.", 4))
    print(_wrap(
        "REQUIREMENT R-OPS-1. The holdback release or the gas cut-off must LEAD the "
        f"forward pad's departure from the rail end by at least the {D_PAD*1000:.0f} mm pad "
        "spacing, so that the shuttle is no longer driving when the couple loses "
        "its second arm. If it does not, the tip-off above is what the airframe "
        "gets; if it does, the tip-off is set by the residual lift imbalance "
        "instead and is smaller. This is a rail-end geometry requirement and it "
        "costs nothing to meet at design time and cannot be met afterwards.", 4))

    print(f"\n  4.2  THE FLIGHT PATH THE RAIL GIVES vs THE ONE THE AIRCRAFT CAN HOLD")
    th_best, h_best, _all = best_rail_angle()
    rows, vs = rail_angle_trade()
    print(f"\n    {'rail deg':>9}{'charge bar':>12}{'exit m/s':>10}{'sustainable':>13}"
          f"{'dV/dt':>9}{'t to 1.1Vs':>12}{'h at gate':>11}")
    print(f"    {'':>9}{'':>12}{'':>10}{'gradient':>13}{'m/s^2':>9}{'s':>12}{'m':>11}")
    # 't to 1.1Vs' is infinite for any rail angle shallower than the sustainable
    # gradient: dV/dt is then POSITIVE, the aircraft accelerates away from the
    # release speed, and the 1.1 Vs floor is never reached. That is the physics
    # and it is kept in the data — rail_angle_trade() still returns float('inf')
    # and h_gate still clamps on it correctly. What must not be published is the
    # floating-point token: 'inf' in a column of seconds reads as a broken
    # calculation. The column prints the honest English statement instead.
    _n_never = sum(1 for r in rows if not math.isfinite(r[5]))
    for th, p, v, grad, dvdt, t_h, s_h, h_g in rows:
        _t = f"{t_h:12.1f}" if math.isfinite(t_h) else f"{'never':>12}"
        print(f"    {th:9.0f}{p/1e5:12.2f}{v:10.2f}{grad:13.3f}{dvdt:+9.2f}"
              f"{_t}{h_g:11.1f}")
    rp = release_path()
    if _n_never:
        print(f"    'never' = dV/dt is positive at that rail angle, so the aircraft")
        print(f"    ACCELERATES away from release and never reaches 1.1 Vs. The speed")
        print(f"    margin is not on a clock there and R-OPS-2 has nothing to bound;")
        print(f"    the height at the gate is then set by the {OBSTACLE_GATE_M:.0f} m gate itself,")
        print(f"    not by where the speed ran out.")
    t_hold_design = next(r[5] for r in rows if abs(r[0] - RAIL_ANGLE_DEG) < 1e-9)
    print(_wrap(
        f"The aircraft can hold a {rp['grad']:.3f} gradient at release — "
        f"{rp['grad_deg']:.1f} deg — on `mass`'s corrected polar with the propeller "
        f"`prop` selected, against `prop`'s own R-PROP-3 gate of "
        f"{pd.CAT_CLIMB_GATE:.2f}. It PASSES that gate at {MTOW:.2f} kg on a standard "
        f"day. The rail points it at {RAIL_ANGLE_DEG:.1f} deg, a "
        f"{math.sin(math.radians(RAIL_ANGLE_DEG)):.3f} gradient, so the aircraft leaves "
        "climbing more steeply than it can sustain and pays the difference out of "
        f"kinetic energy at {abs(rp['dv_dt']):.2f} m/s^2. That is deliberate — the zoom "
        "is what buys obstacle clearance — but it is a TIMED manoeuvre, and nothing "
        "upstream says so.", 4))
    print(_wrap(
        f"RAIL ELEVATION IS CHOSEN, NOT ASSUMED: {th_best:.1f} deg is the angle that "
        f"puts the aircraft highest ({h_best:.1f} m) over the "
        f"{OBSTACLE_GATE_M:.0f} m obstacle gate. Below {rp['grad_deg']:.1f} deg — the "
        "sustainable gradient itself — the rail is shallower than the aircraft can "
        "hold, dV/dt is positive, and the speed margin is sustainable indefinitely "
        "(the 'never' rows above), but the aeroplane barely climbs; above "
        f"{th_best:.1f} deg the zoom runs out of speed before the gate and the height "
        "at the gate FALLS with increasing rail angle. The maximum is interior and it "
        "is shallow — a common mistake in this class is to elevate the rail for "
        "obstacle clearance and get less of it.", 4))
    print(_wrap(
        f"REQUIREMENT R-OPS-2. The autopilot must capture the sustainable climb "
        f"gradient within {t_hold_design:.1f} s of release at "
        f"{RAIL_ANGLE_DEG:.1f} deg rail elevation, at MTOW, sea level, standard day. "
        "That is the time the launch zoom takes to eat the speed margin down to "
        "1.1 Vs. It shortens with mass, with density altitude and with any rail "
        "angle chosen for a taller obstacle, and section 9 re-computes it hot and "
        "high.", 4))

    print(f"\n  4.3  CROSSWIND")
    cw = crosswind_limit()
    print(f"    release speed                    {cw['v']:6.2f} m/s"
          f"   — the slowest the aircraft ever flies")
    print(f"    Cn_beta (dyn, = layer 2's)       {cw['cn_beta']:+7.4f} /rad")
    print(f"    Cl_beta (dyn, = layer 2's)       {cw['cl_beta']:+7.4f} /rad")
    print(f"    rudder effectiveness tau         {cw['tau_r']:7.3f}"
          f"   at {pd.FRAC_RUDDER_C:.0%} chord, thin-aerofoil")
    print(f"    Cn_dr                            {cw['cn_dr']:+7.4f} /rad")
    print(f"    Cl_da (dyn)                      {cw['cl_da']:+7.4f} /rad")
    print(f"    throw allowed on the transient   {CROSSWIND_THROW_FRAC:7.0%}"
          f"   (ASSUMED; the rest is gust reserve)")
    print(f"\n    {'axis':<10}{'usable throw deg':>19}{'sideslip deg':>15}"
          f"{'crosswind m/s':>16}{'kt':>7}")
    print(f"    {'yaw':<10}{math.degrees(cw['d_r_max']):19.1f}"
          f"{math.degrees(cw['beta_yaw']):15.1f}{cw['vw_yaw']:16.2f}"
          f"{cw['vw_yaw']*1.94384:7.1f}")
    print(f"    {'roll':<10}{math.degrees(cw['d_a_max']):19.1f}"
          f"{math.degrees(cw['beta_roll']):15.1f}{cw['vw_roll']:16.2f}"
          f"{cw['vw_roll']*1.94384:7.1f}")
    print(f"    CROSSWIND LIMIT {cw['vw']:5.2f} m/s ({cw['vw']*1.94384:.1f} kt),"
          f" governed by {cw['governed_by'].upper()}")
    print(_wrap(
        f"This is the tightest operational limit in the whole package — tighter than "
        f"`rec`'s {8.0:.0f} m/s recovery wind limit, and it is not a coincidence: the "
        "aircraft is released at the lowest speed it ever flies, so a given "
        "crosswind is the largest sideslip it ever sees. Layer 2 explicitly does "
        "not size the rudder (`sys`, section 1: no crosswind case, no engine-out "
        f"yaw), so the {math.degrees(cw['d_r_max']/CROSSWIND_THROW_FRAC):.0f} deg rudder throw "
        "this is computed against is itself an assumption. The operational answer "
        "is the rail: it is trainable in azimuth and it is pointed into wind, so "
        f"the limit is on the CROSS component and a {cw['vw']:.1f} m/s cross component "
        "with the rail within 30 deg of the wind means a total wind limit of about "
        f"{cw['vw']/math.sin(math.radians(30.0)):.1f} m/s. The requirement that follows "
        "is R-OPS-3: the rail must be trainable through 360 deg by two people in "
        "under the turnaround time in section 10, or the launch wind limit is the "
        "cross component above and nothing else.", 4))

    print(f"\n  4.4  GROUND SLOPE UNDER THE RAIL")
    rows_s, p_nom, v_want = slope_sensitivity()
    print(f"    charge held at the nominal {p_nom/1e5:.2f} bar; the slope tilts the whole"
          f" rail")
    print(f"\n    {'slope deg':>10}{'rail deg':>10}{'exit m/s':>10}{'vs required':>13}"
          f"  {'':<10}")
    for s_, th, v, d in rows_s:
        flag = "" if abs(d) <= V_EXIT_TOL else "  OUTSIDE THE RELEASE-SPEED TOLERANCE"
        print(f"    {s_:+10.0f}{th:10.1f}{v:10.2f}{d:+13.2%}{flag}")
    lim = max(abs(s_) for s_, _t, _v, d in rows_s if abs(d) <= V_EXIT_TOL)
    print(f"\n    SLOPE LIMIT {lim:+.0f} deg on the release-speed tolerance of"
          f" +-{V_EXIT_TOL:.0%}.")
    print(_wrap(
        "Uphill is the dangerous direction and it is the one that also raises the "
        "obstacle. The limit above is on EXIT SPEED alone; the flight-path limit in "
        "4.2 is tighter uphill, because a rail tilted up by the slope is a rail "
        "pointing further above the sustainable gradient. Cross-slope is a separate "
        "and harder limit: it puts the aircraft into a bank at release with no "
        "airspeed margin to correct it, and the answer is not a tolerance but a "
        "procedure — the launcher is levelled in roll on its own screw feet before "
        "every launch, and R-OPS-4 is that the frame carries a bubble level with a "
        "1 deg graduation and the levelling is a card item, not a judgement.", 4))
    return dict(tipoff=to, path=rp, cw=cw, slope=rows_s, angles=rows)


# ═════════════════════════ 5. THE LAUNCHER AS A GROUND INSTALLATION
# A launcher is not a force-time history. It is a structure that has to be
# carried to a field, stood up, held down against its own reaction, charged, and
# taken apart again, by a number of people, in a length of time. All of that is
# computed here from the machine section 3 designed.

RAIL_KG_PER_M = 6.0     # kg/m ASSUMED — a heavy aluminium extrusion with a
                        # hardened bearing track, of the kind used for machine
                        # linear rails; band 4-9 kg/m
RAIL_SPLICE_FACTOR = 1.15   # ASSUMED mass penalty for splice plates and pins
RAM_WALL_MIN = 0.003    # m — ASSUMED minimum practical honed-tube wall; the
                        # pressure wall this bore needs at 30 bar is far thinner
RAM_FITTING_FACTOR = 1.6    # ASSUMED rod, piston, glands, end caps and trunnions
                            # over the bare tube mass
RAM_STEEL_RHO = 7850.0
FRAME_FRACTION = 0.55   # ASSUMED frame, legs, training ring and screw feet, as a
                        # fraction of rail + ram + receiver
M_ROPE_SHEAVES = 9.0    # kg ASSUMED — wire rope, four sheaves and the arrestor
M_COMPRESSOR = 45.0     # kg ASSUMED — portable two-stage compressor, 30 bar
COMPRESSOR_FAD = 250.0  # L/min free air delivered, ASSUMED for that class
MU_GROUND = 0.45        # ASSUMED steel foot on compacted soil; band 0.30-0.60
STAKE_CAPACITY = 2000.0 # N per driven earth stake in compacted soil, ASSUMED;
                        # band 1-4 kN depending on soil and embedment
STAKE_DF = 2.0          # ASSUMED design factor on the stake group. The stakes
                        # carry the WHOLE rearward reaction: friction on screw
                        # feet is not a load path anyone should rely on, because
                        # the surface it depends on is chosen by the crew.
H_RAIL_CG = 0.65        # m ASSUMED height of the rail line above the feet
L_FEET = 2.40           # m ASSUMED fore-aft spread of the launcher's feet


@_memo
def launcher_mass():
    """Mass budget of the launcher, item by item, from the machine in section 3."""
    hw = design_hardware()
    L_rail = hw["stroke"] * 1.18
    m_rail = RAIL_KG_PER_M * L_rail * RAIL_SPLICE_FACTOR
    tube_od = hw["bore"] + 2 * RAM_WALL_MIN
    m_ram = (RAM_FITTING_FACTOR * RAM_STEEL_RHO * math.pi * tube_od
             * RAM_WALL_MIN * (hw["s_piston"] * 1.25))
    m_recv = hw["m_vessel"]
    m_frame = FRAME_FRACTION * (m_rail + m_ram + m_recv)
    items = [("rail, %.2f m in 3 spliced sections" % L_rail, m_rail),
             ("ram, %.0f mm bore x %.2f m" % (hw["bore"] * 1000, hw["s_piston"]), m_ram),
             ("air receiver, %.1f L at %.0f bar" % (hw["V0"] * 1000, hw["p0"] / 1e5),
              m_recv),
             ("frame, legs, training ring, screw feet", m_frame),
             ("shuttle, cradle and rope end", M_SHUTTLE),
             ("wire rope, sheaves, arrestor", M_ROPE_SHEAVES)]
    m_launcher = sum(v for _n, v in items)
    return dict(items=items, m_launcher=m_launcher, L_rail=L_rail,
                m_with_compressor=m_launcher + M_COMPRESSOR)


@_memo
def ground_reaction():
    """Reaction into the ground, and the ballast or stakes that hold it."""
    hw = design_hardware()
    lm = launcher_mass()
    m_gov = hw["m_gov"]
    _p, res = charge_for(m_gov, hardware=hw)
    # the whole launched system's momentum change is reacted by the frame: the
    # peak gas force at the shuttle plus the shuttle's own inertia.
    F_react = res["f_shoe_peak"] + M_SHUTTLE * res["a_peak"]
    th = math.radians(RAIL_ANGLE_DEG)
    H = F_react * math.cos(th)             # rearward, along the ground
    V_down = F_react * math.sin(th)        # the rail pushes the aircraft up, so
                                           # the frame is pushed DOWN
    W_l = lm["m_launcher"] * G0
    N_avail = W_l + V_down
    N_req = H / MU_GROUND
    ballast_N = max(0.0, N_req - N_avail)
    # overturning about the forward feet: the rearward force acts at rail height
    M_over = H * H_RAIL_CG
    M_rest = (W_l + V_down) * (L_FEET / 2.0)
    return dict(F_react=F_react, H=H, V_down=V_down, W_l=W_l, N_avail=N_avail,
                N_req=N_req, ballast_N=ballast_N, ballast_kg=ballast_N / G0,
                stakes=math.ceil(STAKE_DF * H / STAKE_CAPACITY),
                M_over=M_over, M_rest=M_rest, tip_ms=M_rest / M_over - 1.0,
                lm=lm, res=res)


@_memo
def cycle_time():
    """Charge time and launcher cycle, from the receiver and the compressor."""
    hw = design_hardware()
    rows = []
    for label, m in LOADOUTS:
        p, _r = charge_for(m, hardware=hw)
        # free air to fill the receiver from atmospheric to p, isothermal
        v_free = hw["V0"] * (p - P_ATM) / P_ATM * 1000.0        # litres
        rows.append((label, m, p, v_free, v_free / COMPRESSOR_FAD))
    return rows


def installation_report():
    _hdr(5, "THE LAUNCHER AS A GROUND INSTALLATION")
    lm = launcher_mass()
    print("  5.1  MASS BUDGET")
    for name, m in lm["items"]:
        print(f"    {name:<44}{m:8.1f} kg")
    print(f"    {'LAUNCHER, assembled':<44}{lm['m_launcher']:8.1f} kg")
    print(f"    {'+ compressor (separate item)':<44}{M_COMPRESSOR:8.1f} kg")
    print(f"    {'GROUND EQUIPMENT TOTAL':<44}{lm['m_with_compressor']:8.1f} kg"
          f"   = {lm['m_with_compressor']/MTOW:.1f} x the aeroplane")

    gr = ground_reaction()
    print(f"\n  5.2  REACTION INTO THE GROUND")
    print(f"    peak reaction along the rail     {gr['F_react']:8,.0f} N"
          f"   (shoe force + shuttle inertia)")
    print(f"    rearward component               {gr['H']:8,.0f} N")
    print(f"    downward component               {gr['V_down']:8,.0f} N")
    print(f"    launcher weight                  {gr['W_l']:8,.0f} N")
    print(f"    normal force available           {gr['N_avail']:8,.0f} N")
    print(f"    normal force needed at mu={MU_GROUND:.2f}    {gr['N_req']:8,.0f} N")
    print(f"    BALLAST REQUIRED                 {gr['ballast_kg']:8,.0f} kg"
          f"   if held by friction alone")
    print(f"    or DRIVEN STAKES                 {gr['stakes']:8.0f} off"
          f"   at {STAKE_CAPACITY:,.0f} N each, x{STAKE_DF:.1f} design factor,")
    print(f"    {'':<33}{'':>8}     carrying the whole rearward reaction")
    print(f"    overturning moment               {gr['M_over']:8,.0f} N.m"
          f"   about the forward feet")
    print(f"    restoring moment                 {gr['M_rest']:8,.0f} N.m"
          f"   -> MS {gr['tip_ms']:+.2f}"
          f"  {'stable' if gr['tip_ms'] > 0 else 'TIPS'}")
    print(_wrap(
        f"The ballast figure is the honest one and it is the reason launchers of this "
        f"class are staked and not weighted: {gr['ballast_kg']:,.0f} kg of ballast is "
        f"{gr['ballast_kg']/lm['m_launcher']:.1f} times the launcher's own mass and cannot "
        f"be carried. {gr['stakes']} driven stakes replace it, and the price is that the "
        "site must take a stake — which is a real siting constraint on rock, on "
        "hardstanding and on frozen ground, and section 9 carries it as one. On a "
        "surface that will not take a stake the launcher must be anchored to the "
        "vehicle that brought it, and the vehicle then becomes the ballast.", 4))

    print(f"\n  5.3  CHARGE TIME AND CYCLE")
    print(f"    receiver {design_hardware()['V0']*1000:.1f} L, compressor"
          f" {COMPRESSOR_FAD:.0f} L/min free air delivered (ASSUMED)")
    print(f"\n    {'load-out':<24}{'charge bar':>12}{'free air L':>13}{'fill min':>11}")
    for label, m, p, v_free, t_min in cycle_time():
        print(f"    {label:<24}{p/1e5:12.2f}{v_free:13.0f}{t_min:11.1f}")
    t_worst = max(r[4] for r in cycle_time())
    print(f"\n    The charge is the launcher's own cycle floor: {t_worst:.1f} min at the"
          f" heavy load-out.")
    print(_wrap(
        "It is not the turnaround floor — section 11 shows the aircraft takes longer "
        "than the launcher does — but it becomes the floor the moment two aircraft "
        "share one rail, and that is the case the detachment in section 10 is sized "
        "for. A second receiver charged in parallel halves it and costs "
        f"{design_hardware()['m_vessel']:.0f} kg.", 4))
    return dict(lm=lm, gr=gr)


# ═══════════════════════ 6. MASS SENSITIVITY — where the launcher stops working
# The aircraft has already grown 27% since layer 1. The question this section
# answers is the one that growth makes urgent: at what mass does THIS launcher,
# built to the hardware in section 3, stop being able to fly the aeroplane? There
# are three separate ceilings and they are not the same number.

def required_charge(m, hw=None, p_max=200e5):
    """Charge pressure this hardware needs to release mass m at 1.2 Vs.

    p_max is deliberately opened far past the compressor's ceiling so the
    EXTRAPOLATION is visible: the point is to find where the ceilings are, not to
    stop at the first one.
    """
    hw = design_hardware() if hw is None else hw
    p, res = charge_for(m, hardware=hw, p_max=p_max)
    return p, res


def climb_gradient_at(m):
    """Sustainable climb gradient at release, on `mass`'s corrected polar."""
    import fischer26m_mass as ms
    v = v_release(m)
    ap = ms.aero_point(v, 0.0, m, bays="loaded")
    return (prop_launch_thrust(v) - ap["T"]) / (m * G0), v, ap["T"]


def _bisect_mass(f, target, lo, hi, n=44):
    """Mass at which f(m) crosses target, monotone in m over [lo, hi]."""
    f_lo, f_hi = f(lo) - target, f(hi) - target
    if f_lo * f_hi > 0.0:
        return None
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if (f(mid) - target) * f_lo > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


@_memo
def mass_ceilings(hw=None):
    """The three masses at which the launcher stops working, each found by name."""
    hw = design_hardware() if hw is None else hw
    m_charge = _bisect_mass(lambda m: required_charge(m, hw)[0], P_CHARGE_MAX,
                            40.0, 90.0, n=18)
    m_shoe = _bisect_mass(lambda m: required_charge(m, hw)[1]["f_shoe_peak"],
                          F_SHOE_LIM, 40.0, 90.0, n=18)
    m_grad = _bisect_mass(lambda m: climb_gradient_at(m)[0], pd.CAT_CLIMB_GATE,
                          40.0, 90.0, n=18)
    return dict(charge=m_charge, shoe=m_shoe, grad=m_grad)


def growth_report():
    _hdr(6, "MASS SENSITIVITY — at what mass does this launcher stop working?")
    hw = design_hardware()
    v = v_release(MTOW)
    print(f"  release speed goes as sqrt(m), so dV/dm = V/2m ="
          f" {v/(2*MTOW):.3f} m/s per kg")
    print(f"  launch energy goes as m^2, so dE/dm  = 2E/m ="
          f" {2*launch_energy(MTOW)/MTOW:.0f} J per kg")
    print(f"  at {MTOW:.2f} kg that is {v/(2*MTOW)/v:.2%} of release speed and"
          f" {2/MTOW:.2%} of launch")
    print(f"  energy for every 1% of mass — the launcher grows twice as fast as the")
    print(f"  aeroplane does, which is why every kilogram found by `mass` lands here.")

    print(f"\n  {'mass kg':>9}{'V_exit':>8}{'charge bar':>12}{'peak g':>9}{'shoe N':>9}"
          f"{'shoe MS':>9}{'climb grad':>12}{'verdict':>10}")
    for m in (45.0, MTOW, 54.0, 57.66, 60.0, 63.0, 66.0):
        p, res = required_charge(m, hw)
        grad, _v, _d = climb_gradient_at(m)
        ms_shoe = F_SHOE_LIM / res["f_shoe_peak"] - 1
        bad = []
        if p > P_CHARGE_MAX:
            bad.append("CHARGE")
        if ms_shoe < 0:
            bad.append("SHOE")
        if grad < pd.CAT_CLIMB_GATE:
            bad.append("CLIMB")
        print(f"  {m:9.2f}{res['v']:8.2f}{p/1e5:12.2f}{res['a_peak']/G0:9.2f}"
              f"{res['f_shoe_peak']:9,.0f}{ms_shoe:+9.2f}{grad:12.3f}"
              f"   {('/'.join(bad) if bad else 'ok'):<22}")

    c = mass_ceilings(hw)
    print(f"\n  THE THREE CEILINGS")
    print(f"    {'compressor / receiver, %.0f bar' % (P_CHARGE_MAX/1e5):<36}"
          f"{c['charge']:6.2f} kg"
          f"   ({c['charge']/MTOW-1:+.1%} on today's MTOW)")
    print(f"    {'layer 2 shoe limit load':<36}{c['shoe']:6.2f} kg"
          f"   ({c['shoe']/MTOW-1:+.1%})")
    print(f"    {'prop climb gate %.2f at release' % pd.CAT_CLIMB_GATE:<36}"
          f"{c['grad']:6.2f} kg"
          f"   ({c['grad']/MTOW-1:+.1%})")
    binding = min((v_, k) for k, v_ in c.items() if v_ is not None)
    print(f"    {'BINDING CEILING':<36}{binding[0]:6.2f} kg"
          f"   — {binding[1]}")
    m_heavy = max(m for _, m in LOADOUTS)
    print(_wrap(
        f"The launcher stops working at {binding[0]:.2f} kg, and the constraint that "
        f"stops it is the {binding[1]}. Read that against the aeroplane: MTOW today is "
        f"{MTOW:.2f} kg at the mid load-out, which leaves "
        f"{binding[0]/MTOW-1:.1%} of growth — but the HEAVY load-out is already "
        f"{m_heavy:.2f} kg, which is {binding[0]/m_heavy-1:+.1%}. There is no growth "
        "margin at all on the load-out the launcher was sized for. `mass` still "
        "carries a large share of empty mass as an estimate or an allocation rather "
        "than a weighed part; any of it that turns out heavy comes straight out of "
        "this, at twice the rate, because launcher energy goes as the square.", 2))
    print(_wrap(
        "What buys margin, in order of how much it buys per unit of pain: a bigger "
        "wing (release speed goes as sqrt(W/S), so energy goes as W^2/S and area is "
        "the only linear lever), a stronger shoe fitting and backing frame (it moves "
        "the shoe ceiling but not the compressor one), a longer rail (same), a "
        "40 bar compressor and receiver (moves the compressor ceiling only, and "
        "costs receiver mass linearly in pressure), and last, dropping to a two-store "
        "load-out, which `mass` has already costed as the fallback product.", 2))
    return dict(ceilings=c, binding=binding)


# ═════════════════════════════ 7. THE MISSION, TIME-STEPPED LEG BY LEG
# Every module upstream publishes a mission RADIUS. None of them walks the
# aircraft through a mission with a clock on it, and the difference matters: a
# radius is one number that hides nine legs, four of which have their own fuel
# rate, their own electrical load and their own reason to fail.
#
# The integrator below steps in TIME. Fuel flow at every step is `prop`'s BEMT
# propeller and Willans-line engine model evaluated on `cav`'s corrected polar at
# the mass the aircraft has AT THAT STEP — `mass.cruise_point()`, called per step,
# not a Breguet exponential and not a leg average. The stores come off at the
# turn, the bays open, and the return leg is flown on the empty-bay polar, which
# is `mass`'s own correction and the reason a radius is not half a range.

DT_LEG = 30.0            # s, mission integration step. selfcheck() asserts the
                         # answer is step-independent to better than 0.5 km.
T_STARTUP = 420.0        # s ASSUMED: engine start, warm-up, control checks and
                         # datalink checks with the aircraft on the rail. Section
                         # 9's turnaround sequence is where this number is built.
T_TERMINAL_RUN = 300.0   # s ASSUMED duration of the terminal run — the attack or
                         # designation pass over the target, at the terminal
                         # electrical load, with the stores still aboard
H_DEPLOY = 150.0         # m AGL ASSUMED parachute deployment height. `rec`'s
                         # minimum safe recovery altitude is built from sequence
                         # latency, line stretch, inflation, airbag arming and
                         # its H_DISPERSION; this is above all of them and it is
                         # checked against rec's own components in section 8.
BATT_CHARGE_ETA = 0.95   # ASSUMED battery charge acceptance efficiency


def _phase_power(phase, engine_running=True, ground_power=False):
    """Electrical load and generator capacity in a phase, both from `sys`."""
    import fischer26m_sys as sysm
    pl = sysm.PHASE_LOAD[phase]
    load = pl["total"]
    if ground_power:
        return load, load          # the cart carries it; the battery does not
    gen = pl["gen"] if engine_running else 0.0
    return load, gen


def _battery_step(soc_wh, cap_wh, load_w, gen_w, dt):
    """Battery state after dt seconds with this load and this generator output."""
    net = gen_w - load_w
    if net >= 0.0:
        soc = min(cap_wh, soc_wh + BATT_CHARGE_ETA * net * dt / 3600.0)
    else:
        soc = soc_wh + net * dt / 3600.0
    return soc, -min(0.0, net)


_MDOT_TABLES = {}
MDOT_TABLE_N = 21        # BEMT points per table across the mass range
MDOT_M_LO, MDOT_M_HI = 24.0, 62.0


def mdot_of(V, h, bays, bsfc_c=None):
    """Fuel flow as a function of mass, from `prop`'s BEMT solver on `cav`'s polar.

    The engine/propeller solve is a Newton iteration on the blade-element map and
    costs about 30 ms; calling it at every one of the several thousand time steps
    a payload-radius sweep needs is not affordable, and it is not necessary
    either, because mdot is smooth and nearly quadratic in mass at fixed speed and
    altitude. So the solver is run at MDOT_TABLE_N masses spanning every mass the
    aircraft can be at, ONCE per (speed, altitude, bay state), and the time
    integration interpolates linearly between those points. `selfcheck()` asserts
    the interpolated flow matches a direct solve to better than 0.5%.
    """
    import fischer26m_mass as ms
    key = (round(V, 4), round(h, 2), bays, bsfc_c)
    if key not in _MDOT_TABLES:
        pts = []
        for i in range(MDOT_TABLE_N):
            mm = MDOT_M_LO + (MDOT_M_HI - MDOT_M_LO) * i / (MDOT_TABLE_N - 1)
            r = ms.cruise_point(V, h, mm, bays=bays, bsfc_c=bsfc_c)
            if r is not None:
                pts.append((mm, r["mdot"], r["throttle"]))
        _MDOT_TABLES[key] = pts
    pts = _MDOT_TABLES[key]
    if not pts:
        return None
    return _interp(pts, 1)


def throttle_of(V, h, bays, bsfc_c=None):
    """Throttle demanded as a function of mass, from the same BEMT table.

    Above 1.0 the engine cannot hold the condition. `prop`'s solver still returns
    a point there — it extrapolates the throttle — and `mass`'s mission integrates
    those points without checking, which is how a cruise leg the aeroplane cannot
    fly ends up inside a published radius. This file checks.
    """
    mdot_of(V, h, bays, bsfc_c)
    pts = _MDOT_TABLES[(round(V, 4), round(h, 2), bays, bsfc_c)]
    if not pts:
        return None
    return _interp(pts, 2)


def _interp(pts, col):
    def f(m):
        if m <= pts[0][0]:
            return pts[0][col]
        if m >= pts[-1][0]:
            return pts[-1][col]
        for a, b in zip(pts, pts[1:]):
            if a[0] <= m <= b[0]:
                return a[col] + (b[col] - a[col]) * (m - a[0]) / (b[0] - a[0])
        return pts[-1][col]
    return f


def _cruise_leg(dist_m, V, h, m0, bays, soc, cap, phase="cruise", dt=DT_LEG,
                bsfc_c=None):
    """Time-step a cruise leg of a given ground distance. Returns the end state."""
    t = d = fuel = 0.0
    m = m0
    deficit_wh = 0.0
    load, gen = _phase_power(phase)
    mdot = mdot_of(V, h, bays, bsfc_c)
    thr = throttle_of(V, h, bays, bsfc_c)
    if mdot is None:
        return None
    thr_max, t_over = 0.0, 0.0
    while d < dist_m - 1e-9:
        step = min(dt, (dist_m - d) / V)
        th = thr(m)
        thr_max = max(thr_max, th)
        if th > 1.0:
            t_over += step
        dm = mdot(m) * step
        m -= dm
        fuel += dm
        d += V * step
        t += step
        soc, deficit = _battery_step(soc, cap, load, gen, step)
        deficit_wh += deficit * step / 3600.0
    return dict(t=t, d=d, fuel=fuel, m=m, soc=soc, deficit_wh=deficit_wh,
                thr_max=thr_max, t_over=t_over)


def _hold_leg(t_leg, V, h, m0, bays, soc, cap, phase, dt=DT_LEG, bsfc_c=None):
    """Time-step a leg of a given duration (loiter, terminal run)."""
    t = fuel = 0.0
    m = m0
    deficit_wh = 0.0
    load, gen = _phase_power(phase)
    mdot = mdot_of(V, h, bays, bsfc_c)
    thr = throttle_of(V, h, bays, bsfc_c)
    if mdot is None:
        return None
    thr_max, t_over = 0.0, 0.0
    while t < t_leg - 1e-9:
        step = min(dt, t_leg - t)
        th = thr(m)
        thr_max = max(thr_max, th)
        if th > 1.0:
            t_over += step
        dm = mdot(m) * step
        m -= dm
        fuel += dm
        t += step
        soc, deficit = _battery_step(soc, cap, load, gen, step)
        deficit_wh += deficit * step / 3600.0
    return dict(t=t, d=V * t, fuel=fuel, m=m, soc=soc, deficit_wh=deficit_wh,
                thr_max=thr_max, t_over=t_over)


def fly(radius_m, m0=None, n_stores=None, fuel_total=None, V_cr=None,
        bsfc_c=None, h_cruise=None, loiter_s=None, dt=DT_LEG):
    """Fly one complete sortie to a stated radius. Returns the leg-by-leg log.

    Nothing is solved here — the radius is an input and the answer is whether the
    fuel lasts. `sortie()` wraps this in a bisection on the radius.
    """
    import fischer26m_mass as ms
    import fischer26m_sys as sysm
    n_stores = STORES_N if n_stores is None else n_stores
    fuel_total = FUEL if fuel_total is None else fuel_total
    V_cr = V_CRUISE if V_cr is None else V_cr
    h = CRUISE_ALT if h_cruise is None else h_cruise
    loiter_s = ms.LOITER_S if loiter_s is None else loiter_s
    m_stores = n_stores * STORE_M
    m0 = (M_EMPTY + fuel_total + m_stores) if m0 is None else m0
    cap = sysm.BATT["pack_wh"] * sysm.DOD_USABLE
    soc = cap
    f_reserve = ms.RESERVE_FRAC * fuel_total
    legs = []
    m = m0
    t_tot = d_tot = f_tot = 0.0

    over = {"s": 0.0}

    def log(name, t, d, fuel, m_end, soc_end, note, phase, thr=None, t_over=0.0):
        nonlocal t_tot, d_tot, f_tot
        t_tot += t; d_tot += d; f_tot += fuel
        over["s"] += t_over
        legs.append(dict(name=name, t=t, d=d, fuel=fuel, m=m_end, soc=soc_end,
                         t_cum=t_tot, d_cum=d_tot, f_cum=f_tot, thr=thr,
                         t_over=t_over,
                         f_left=fuel_total - f_tot, note=note, phase=phase))

    # 1. start, warm-up and pre-launch checks — on ground power, engine idling
    f_start = ms.FUEL_START
    m -= f_start
    load, gen = _phase_power("launch", ground_power=True)
    log("1 start, warm-up, checks", T_STARTUP, 0.0, f_start, m, soc,
        "ground power cart; fuel is `mass`'s own start/taxi allowance", "launch")

    # 2. the catapult stroke and the transition to the sustainable gradient
    hw = design_hardware()
    _p, res = charge_for(m, hardware=hw)
    t_capture = min(capture_time(m), 30.0)
    t_launch = res["t"] + t_capture
    p_wot = pd.power_available(0.0)
    f_launch = pd.ENG_BSFC_PARTIAL / 3.6e6 * p_wot * t_launch
    m -= f_launch
    d_launch = 0.5 * res["v"] * res["t"] + res["v"] * t_capture
    load, gen = _phase_power("launch")
    soc, _df = _battery_step(soc, cap, load, gen, t_launch)
    log("2 catapult stroke + zoom", t_launch, d_launch, f_launch, m, soc,
        f"{res['v']:.2f} m/s at release, {res['a_peak']/G0:.2f} g peak", "launch")

    # 3. climb to cruise altitude — `mass`'s own integrated climb. Cached on the
    # mass at the top of the stroke, which does not change across the radius
    # bisection, so the climb is integrated once per load-out and not per trial.
    cl = _climb(m, h, bsfc_c, bays_out_hint(n_stores))
    if not cl["ok"]:
        return dict(ok=False, reason="cannot climb to cruise altitude", legs=legs)
    m = cl["m_end"]
    load, gen = _phase_power("climb")
    soc, _df = _battery_step(soc, cap, load, gen, cl["t"])
    log("3 climb to cruise", cl["t"], cl["dist"], cl["fuel"], m, soc,
        f"integrated best-rate climb to {h:,.0f} m", "climb")

    # 4. cruise out. With no stores the bays are open from the start, so the
    # outbound polar is the empty-bay one; with two stores `cav` has no
    # intermediate state and the LOADED polar is used, which is the conservative
    # end of a band the module does not resolve.
    bays_out = "loaded" if n_stores else "empty"
    d_out = max(0.0, radius_m - d_tot)
    out = _cruise_leg(d_out, V_cr, h, m, bays_out, soc, cap, dt=dt, bsfc_c=bsfc_c)
    if out is None:
        return dict(ok=False, reason="cruise speed unreachable outbound", legs=legs)
    m, soc = out["m"], out["soc"]
    log("4 cruise out", out["t"], out["d"], out["fuel"], m, soc,
        f"{V_cr:.1f} m/s, stores aboard", "cruise", out["thr_max"], out["t_over"])

    # 5. loiter / search at the best-endurance speed. The speed is looked up on a
    # 0.5 kg mass grid and rounded to 0.25 m/s so the BEMT tables are shared
    # across the radius bisection; both bins are far finer than the speed's own
    # effect on loiter fuel, and selfcheck() bounds that.
    v_loit = round(cruise_speeds(round(m * 2.0) / 2.0, h)[1] * 4.0) / 4.0
    lo = _hold_leg(loiter_s, v_loit, h, m, bays_out, soc, cap, "cruise", dt=dt,
                   bsfc_c=bsfc_c)
    if lo is None:
        return dict(ok=False, reason="loiter speed unreachable", legs=legs)
    m, soc = lo["m"], lo["soc"]
    log("5 loiter / search", lo["t"], 0.0, lo["fuel"], m, soc,
        f"best-endurance {v_loit:.1f} m/s, on station", "cruise",
        lo["thr_max"], lo["t_over"])

    # 6. the terminal run, at the terminal electrical load, stores still aboard
    tr = _hold_leg(T_TERMINAL_RUN, V_cr, h, m, bays_out, soc, cap, "terminal",
                   dt=dt, bsfc_c=bsfc_c)
    if tr is None:
        return dict(ok=False, reason="terminal run unreachable", legs=legs)
    m, soc = tr["m"], tr["soc"]
    load_t, gen_t = _phase_power("terminal")
    log("6 terminal run + release", tr["t"], 0.0, tr["fuel"], m, soc,
        f"{load_t:.0f} W load vs {gen_t:.0f} W generated —"
        f" {tr['deficit_wh']:.1f} Wh off the battery", "terminal",
        tr["thr_max"], tr["t_over"])

    # the release itself
    m -= m_stores
    log("7 stores away", 0.0, 0.0, 0.0, m, soc,
        f"{n_stores} x {STORE_M:.1f} kg off; four bays now open", "terminal")

    # 8. egress on the empty-bay polar. The powered descent in leg 9 covers ground
    # too, so the cruise-home leg is the radius LESS that descent distance —
    # otherwise the aircraft flies past its own launch site and the radius is
    # quietly overstated.
    t_desc = (h - H_DEPLOY) / sysm.DESCENT_RATE
    d_desc = V_cr * t_desc
    bk = _cruise_leg(max(0.0, radius_m - d_desc), V_cr, h, m, "empty",
                     soc, cap, dt=dt, bsfc_c=bsfc_c)
    if bk is None:
        return dict(ok=False, reason="cruise speed unreachable on the return",
                    legs=legs)
    m, soc = bk["m"], bk["soc"]
    log("8 egress / cruise home", bk["t"], bk["d"], bk["fuel"], m, soc,
        "empty-bay polar — lighter but draggier", "cruise",
        bk["thr_max"], bk["t_over"])

    # 9. descent to the parachute deployment height
    r_d = ms.cruise_point(V_cr, h / 2.0, m, bays="empty", bsfc_c=bsfc_c)
    f_desc = 0.25 * (r_d["mdot"] if r_d else 0.0) * t_desc
    m -= f_desc
    load, gen = _phase_power("recovery")
    soc, _df = _battery_step(soc, cap, load, gen, t_desc)
    log("9 descent to deploy height", t_desc, d_desc, f_desc, m, soc,
        f"{sysm.DESCENT_RATE:.0f} m/s powered descent at 25% cruise fuel flow",
        "recovery")

    # 10. recovery under canopy, engine shut down, battery alone
    import fischer26m_rec as rec
    t_rec = H_DEPLOY / rec.V_DESC_TARGET
    load, gen = _phase_power("recovery", engine_running=False)
    soc, deficit = _battery_step(soc, cap, load, gen, t_rec)
    log("10 recovery under canopy", t_rec, 0.0, 0.0, m, soc,
        f"engine off, {load:.0f} W entirely on the battery", "recovery")

    f_burn = f_tot
    return dict(ok=True, legs=legs, m0=m0, m_end=m, radius_m=radius_m,
                fuel_burn=f_burn, fuel_total=fuel_total, f_reserve=f_reserve,
                f_left=fuel_total - f_burn, soc_end=soc, cap_wh=cap,
                t_total=t_tot, d_total=d_tot, n_stores=n_stores, V_cr=V_cr,
                h_cruise=h, t_over=over["s"],
                thr_max=max((l["thr"] for l in legs if l["thr"]), default=0.0),
                closes=(fuel_total - f_burn) >= f_reserve)


@_memo
def sortie(n_stores=None, fuel_total=None, V_cr=None, bsfc_c=None,
           loiter_s=None, lo=1.0e3, hi=600.0e3, dt=DT_LEG, n=22):
    """Largest radius that still lands with the reserve intact. Bisected on `fly`."""
    import fischer26m_mass as ms
    fuel_total = FUEL if fuel_total is None else fuel_total
    f_res = ms.RESERVE_FRAC * fuel_total

    def left(R):
        r = fly(R, n_stores=n_stores, fuel_total=fuel_total, V_cr=V_cr,
                bsfc_c=bsfc_c, loiter_s=loiter_s, dt=dt)
        return (r["f_left"] - f_res) if r["ok"] else -1.0, r

    l0, r0 = left(lo)
    if l0 < 0.0:
        return dict(ok=False, reason="the profile does not close even at zero radius",
                    detail=r0)
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        lm, rm = left(mid)
        if lm >= 0.0:
            lo, r0 = mid, rm
        else:
            hi = mid
        if hi - lo < 200.0:
            break
    return r0


_VBEST = {}


_CLIMB_CACHE = {}


def bays_out_hint(n_stores):
    return "loaded" if n_stores else "empty"


def _climb(m, h, bsfc_c, bays):
    import fischer26m_mass as ms
    key = (round(m, 3), round(h, 1), bsfc_c, bays)
    if key not in _CLIMB_CACHE:
        _CLIMB_CACHE[key] = ms.climb_leg(m, h_top=h, bsfc_c=bsfc_c, bays=bays)
    return _CLIMB_CACHE[key]


_CAPTURE = {}


def capture_time(m):
    """Time from release to capture of the sustainable climb gradient, at mass m."""
    import fischer26m_mass as ms
    key = round(m, 2)
    if key not in _CAPTURE:
        _p, res = charge_for(key, hardware=design_hardware())
        v = res["v"]
        ap = ms.aero_point(v, 0.0, key, bays="loaded")
        grad = (prop_launch_thrust(v) - ap["T"]) / (key * G0)
        dv_dt = G0 * (grad - math.sin(math.radians(RAIL_ANGLE_DEG)))
        v_floor = 1.1 * pd.stall_speed(key, RHO_SL, CLMAX)
        _CAPTURE[key] = (float("inf") if dv_dt >= 0.0
                         else (v - v_floor) / abs(dv_dt))
    return _CAPTURE[key]


def cruise_speeds(m=None, h=None):
    """Best-range and best-endurance speeds on the corrected polar, from `prop`."""
    import fischer26m_mass as ms
    m = MTOW if m is None else m
    h = CRUISE_ALT if h is None else h
    key = (round(m, 4), round(h, 2))
    if key not in _VBEST:
        bs = ms.best_speeds_corrected(m, h)
        _VBEST[key] = (bs["range"][0], bs["endurance"][0])
    return _VBEST[key]


@_memo
def altitude_feasibility(m=None, V=None):
    """Throttle demanded at the design cruise speed, altitude by altitude."""
    import fischer26m_mass as ms
    m = MTOW if m is None else m
    V = V_CRUISE if V is None else V
    rows = []
    for h in (0.0, 1000.0, 2000.0, 2500.0, 3000.0):
        r = ms.cruise_point(V, h, m)
        rows.append((h, None if r is None else r["throttle"],
                     None if r is None else r["LD"]))
    return rows


def mission_report():
    import fischer26m_mass as ms
    _hdr(7, "THE MISSION, TIME-STEPPED — nine legs with a clock on them")
    v_rng, v_end = cruise_speeds()
    _fs = altitude_feasibility()
    _cr_closes = all(t is not None and t <= 1.0 for _h, t, _ld in _fs)
    print("  7.1  THE PROFILE AS THE PACKAGE SPECIFIES IT"
          + ("" if _cr_closes else " — and why it does not fly"))
    print(f"    layer 1/2 design cruise: {V_CRUISE:.2f} m/s at {CRUISE_ALT:,.0f} m,"
          f" and `mass` adjudicates its")
    print(f"    published radius at that point. At {MTOW:.2f} kg the engine"
          f" {'holds it' if _cr_closes else 'cannot hold it'}:")
    print(f"\n    {'altitude m':>11}{'throttle':>10}{'L/D':>8}   verdict")
    for h, thr, ld in _fs:
        if thr is None:
            print(f"    {h:11,.0f}{'—':>10}{'—':>8}   NO SOLUTION")
        else:
            print(f"    {h:11,.0f}{thr:10.3f}{ld:8.2f}   "
                  f"{'ok' if thr <= 1.0 else 'OVER 100% THROTTLE'}")
    r30 = sortie(V_cr=V_CRUISE)
    if not _cr_closes or r30["t_over"] > 0.0:
        print(f"\n    Flown anyway, the {V_CRUISE:.2f} m/s profile spends"
              f" {r30['t_over']/3600:.2f} h of a {r30['t_total']/3600:.2f} h sortie")
        print(f"    above 100% throttle, peaking at {r30['thr_max']:.3f}. That is not a"
              f" small exceedance")
        print(f"    to be waved through: it is {r30['t_over']/r30['t_total']:.0%} of the"
              f" sortie flown on power the engine")
        print(f"    does not have. Layer 1 states the same failure in its own"
              f" performance_report;")
        print(f"    this is the first place in the package where the MISSION is"
              f" re-planned")
        print(f"    around it instead of the closure being re-stated.")
    else:
        # THIS FINDING HAS CLOSED, AND NOT BY ANYTHING THIS FILE DID. It was
        # written when layers 1-2 PUBLISHED a 30 m/s design cruise: at that speed
        # and this mass the engine ran out of power partway up and the mission
        # had to be re-planned. Layer 1 has since DERIVED the design cruise as
        # 0.9 Vh instead of publishing it, which is what moved it. The failure is
        # not deleted — it is re-flown below at the superseded speed, so the
        # report still shows what it was and what closed it.
        _fs_l1 = altitude_feasibility(V=V_CRUISE_L1)
        rl1 = sortie(V_cr=V_CRUISE_L1)
        print(f"\n    THE DESIGN CRUISE POINT NOW CLOSES, AND IT DID NOT BEFORE.")
        print(f"    Flown end to end, the {V_CRUISE:.2f} m/s profile spends"
              f" {r30['t_over']/3600:.2f} h of a {r30['t_total']/3600:.2f} h")
        print(f"    sortie above 100% throttle, peaking at {r30['thr_max']:.3f}"
              f" — {1.0-r30['thr_max']:.1%} of throttle in hand at")
        print(f"    the worst moment of the mission. Nothing was tuned to get that:")
        print(f"    layer 1 stopped PUBLISHING the cruise speed and started DERIVING")
        print(f"    it as 0.9 Vh, and 0.9 Vh at this mass is {V_CRUISE:.2f} m/s.")
        print(f"\n    THE SUPERSEDED PROFILE, RE-FLOWN — the finding this section")
        print(f"    was written about. Layers 1-2 published {V_CRUISE_L1:.0f} m/s at"
              f" {CRUISE_ALT:,.0f} m. At {MTOW:.2f} kg:")
        print(f"    {'altitude m':>11}{'throttle':>10}{'L/D':>8}   verdict")
        for h, thr, ld in _fs_l1:
            if thr is None:
                print(f"    {h:11,.0f}{'—':>10}{'—':>8}   NO SOLUTION")
            else:
                print(f"    {h:11,.0f}{thr:10.3f}{ld:8.2f}   "
                      f"{'ok' if thr <= 1.0 else 'OVER 100% THROTTLE'}")
        _thr_l1 = [t for _h, t, _ld in _fs_l1 if t is not None]
        print(f"    that profile spends {rl1['t_over']/3600:.2f} h of"
              f" {rl1['t_total']/3600:.2f} h above 100% throttle"
              f" ({rl1['t_over']/rl1['t_total']:.0%} of the")
        print(f"    sortie), peaking at {rl1['thr_max']:.3f}.")
        print(f"\n    AND THAT IS ITSELF A CHANGED CONCLUSION, WHICH THIS FILE WILL NOT")
        print(f"    OVERSTATE. On `mass`'s CORRECTED polar the superseded"
              f" {V_CRUISE_L1:.0f} m/s profile")
        print(f"    no longer busts the throttle stop either: it reaches"
              f" {max(_thr_l1):.3f} at")
        print(f"    {CRUISE_ALT:,.0f} m — {1.0-max(_thr_l1):.2%} in hand, which is not a margin, it is the")
        print(f"    stop. LAYER 1'S OWN POLAR DISAGREES: pd.power_required_level at")
        print(f"    {V_CRUISE_L1:.0f} m/s is"
              f" {pd.power_required_level(V_CRUISE_L1)/pd.power_available(CRUISE_ALT)-1:+.1%} ABOVE the power available at"
              f" {CRUISE_ALT:,.0f} m, which")
        print(f"    is why layer 1 stopped publishing {V_CRUISE_L1:.0f} m/s and derived"
              f" {V_CRUISE:.2f} m/s")
        print(f"    (0.9 Vh, Vh = {pd.V_MAX_LEVEL:.2f} m/s) instead. The two polars straddle the")
        print(f"    stop at {V_CRUISE_L1:.0f} m/s and agree comfortably at {V_CRUISE:.2f} m/s, and THAT")
        print(f"    disagreement — not a throttle exceedance — is what the superseded")
        print(f"    cruise point is now a finding about. It is stated, not resolved:")
        print(f"    resolving it needs a dyno and a measured polar, and both are")
        print(f"    REQUIREMENTS elsewhere in this package, not results.")
        print(f"    The re-plan in 7.2 below is therefore no longer FORCED by the")
        print(f"    design cruise speed — but it is still worth doing, because the")
        print(f"    best-range speed and the design cruise speed are not the same")
        print(f"    question, and 7.2 answers the one an operator asks.")

    print(f"\n  7.2  THE PROFILE THE AIRCRAFT CAN ACTUALLY FLY")
    print(f"    best-range speed on the corrected polar, {MTOW:.2f} kg at"
          f" {CRUISE_ALT:,.0f} m   {v_rng:5.2f} m/s")
    print(f"    best-endurance speed, same condition                    {v_end:5.2f} m/s")
    print(f"    the mission below is flown at the best-RANGE speed and loiters at the")
    print(f"    best-ENDURANCE speed, which is what the aeroplane is for.")
    r = sortie(V_cr=v_rng)
    print(f"\n    {'leg':<27}{'t':>7}{'cum h':>7}{'km':>8}{'fuel':>7}"
          f"{'left':>7}{'mass':>8}{'SoC':>7}{'thr':>6}")
    for l in r["legs"]:
        thr = f"{l['thr']:.2f}" if l["thr"] else "—"
        tt = f"{l['t']/60:.1f}m" if l["t"] < 3600 else f"{l['t']/3600:.2f}h"
        print(f"    {l['name']:<27}{tt:>7}{l['t_cum']/3600:7.2f}{l['d']/1000:8.1f}"
              f"{l['fuel']:7.3f}{l['f_left']:7.3f}{l['m']:8.2f}{l['soc']:7.1f}"
              f"{thr:>6}")
    print(f"\n    {'TOTAL':<27}{'':>7}{r['t_total']/3600:7.2f}{r['d_total']/1000:8.1f}"
          f"{r['fuel_burn']:7.3f}{r['f_left']:7.3f}{r['m_end']:8.2f}"
          f"{r['soc_end']:7.1f}{r['thr_max']:6.2f}")
    print(f"    (t = leg duration; km = ground distance; fuel, left and mass in kg;")
    print(f"     SoC in Wh; thr = peak throttle demanded on the leg)")
    print(f"\n    RESERVES, stated separately and never spent above")
    print(f"      fuel reserve, {ms.RESERVE_FRAC:.0%} of tank        {r['f_reserve']:6.3f} kg"
          f"   = {r['f_reserve']/r['fuel_burn']*r['t_total']/3600:.2f} h at the mission's")
    print(f"                                            mean burn — the diversion and")
    print(f"                                            hold allowance")
    print(f"      battery at touchdown            {r['soc_end']:6.1f} Wh of"
          f" {r['cap_wh']:.1f} Wh usable")
    print(f"      RADIUS ACHIEVED                 {r['radius_m']/1000:6.1f} km"
          f"   ground radius from the launch site,")
    print(f"                                            climb and descent distance"
          f" counted")
    d_cruise_out = next(l["d"] for l in r["legs"] if l["name"].startswith("4"))
    d_back = next(l["d"] for l in r["legs"] if l["name"].startswith("8"))
    r_conv = 0.5 * (d_cruise_out + d_back) / 1000.0
    print(f"      same mission on `mass`'s convention (mean of the two CRUISE legs,")
    print(f"      climb and descent distance not counted)  {r_conv:6.1f} km")
    print(_wrap(
        f"`mass` publishes {ms.mission(MTOW)['radius_km']:.0f} km at this mass on its "
        f"own out-and-back integration at {V_CRUISE:.0f} m/s. This file gets "
        f"{r_conv:.0f} km on the same convention at the best-range speed, and "
        f"{r['radius_m']/1000:.0f} km as a GROUND radius, because the climb covers "
        f"{next(l['d'] for l in r['legs'] if l['name'].startswith('3'))/1000:.0f} km of it "
        "and the powered descent another "
        f"{next(l['d'] for l in r['legs'] if l['name'].startswith('9'))/1000:.0f} km. Both "
        "are correct answers to different questions and the difference is not small: "
        "an operator planning a target list needs the ground radius, and a "
        "performance engineer comparing polars needs the cruise-leg one. Neither is "
        "what layer 1 published.", 4))
    print(_wrap(
        f"WHAT THE AIRCRAFT WAS SOLD AS, AND WHAT IT FLIES. Layer 1's published "
        f"mission is {sysm_radius():.0f} km of radius with "
        f"{ms.LOITER_S/60:.0f} minutes on station and four stores. This aircraft, at "
        f"the re-baselined mass, flies {r['radius_m']/1000:.0f} km of GROUND radius "
        f"with the same {ms.LOITER_S/60:.0f} minutes and the same four stores — but "
        f"at {v_rng:.2f} m/s against the {V_CRUISE:.2f} m/s design cruise point — a "
        f"{v_rng/V_CRUISE-1:+.1%} difference, i.e. they have CONVERGED — and the sortie "
        f"takes {r['t_total']/3600:.2f} h instead of the {sysm_mission_h():.2f} h layer 1 "
        f"budgeted. THIS SENTENCE USED TO SAY THE SPEED DID NOT SURVIVE, and against "
        f"the {V_CRUISE_L1:.0f} m/s layers 1-2 published it still does not: the best-range "
        f"speed is {v_rng/V_CRUISE_L1-1:+.1%} on that. What changed is that layer 1 now "
        f"DERIVES the design cruise as 0.9 Vh rather than publishing 30, and the "
        f"derived value and the speed the aeroplane actually wants to fly agree to "
        f"{abs(v_rng-V_CRUISE):.3f} m/s. The radius survived, the design point moved to meet the "
        "aeroplane, and every planning number that depends on transit time — "
        "responsiveness to a target, sorties per day, datalink geometry — is built "
        f"on the speed and must be read at {v_rng:.2f} m/s, not at {V_CRUISE_L1:.0f}.", 4))
    return dict(flown=r, at30=r30, v_rng=v_rng, v_end=v_end, r_conv=r_conv)


def sysm_radius():
    import fischer26m_sys as sysm
    return sysm.MISSION["radius_km"]


def sysm_mission_h():
    import fischer26m_sys as sysm
    return sysm.MISSION["t_total_h"]


# ═══════════════════════ 8. PAYLOAD, RADIUS AND LOITER — the three-way trade
# The store load-out is not a fixed property of the aircraft. Four stores is
# 14 kg, which is 27% of MTOW, and every kilogram of it is paid for twice: once
# in launcher energy (which goes as the square) and once in cruise drag from four
# semi-recessed bodies and four open cavities after they leave.

@_memo
def payload_ladder(v_cr=None, loiter_s=None):
    """Radius and endurance at four, two and no stores, everything else equal."""
    import fischer26m_mass as ms
    v_cr = cruise_speeds()[0] if v_cr is None else v_cr
    loiter_s = ms.LOITER_S if loiter_s is None else loiter_s
    rows = []
    for n in (4, 2, 0):
        m0 = M_EMPTY + FUEL + n * STORE_M
        r = sortie(n_stores=n, V_cr=v_cr, loiter_s=loiter_s)
        p_charge, res = charge_for(m0, hardware=design_hardware(), p_max=200e5)
        rows.append(dict(n=n, m0=m0, r=r, charge=p_charge, v_exit=res["v"],
                         shoe=res["f_shoe_peak"], g=res["a_peak"] / G0))
    return rows, v_cr, loiter_s


@_memo
def loiter_ladder(v_cr=None, n_stores=4):
    """Radius against time on station, at a fixed load-out — the operator's trade."""
    v_cr = cruise_speeds()[0] if v_cr is None else v_cr
    rows = []
    for t_loit_min in (0.0, 30.0, 60.0, 90.0, 120.0):
        r = sortie(n_stores=n_stores, V_cr=v_cr, loiter_s=t_loit_min * 60.0)
        rows.append((t_loit_min, r))
    return rows, v_cr


def trade_report():
    import fischer26m_mass as ms
    _hdr(8, "PAYLOAD, RADIUS AND LOITER — the trade, run not asserted")
    rows, v_cr, loit = payload_ladder()
    print(f"  every row: same airframe, same fuel ({FUEL:.2f} kg), same"
          f" {loit/60:.0f} min on station,")
    print(f"  same {v_cr:.2f} m/s cruise, same {ms.RESERVE_FRAC:.0%} reserve — only the"
          f" store count changes")
    print(f"\n  {'stores':>7}{'load kg':>9}{'MTOW kg':>9}{'V_exit':>8}{'charge bar':>12}"
          f"{'shoe N':>9}{'radius km':>11}{'sortie h':>10}{'launcher':>10}")
    base = None
    for row in rows:
        r = row["r"]
        ok = "OK" if row["charge"] <= P_CHARGE_MAX and row["shoe"] <= F_SHOE_LIM \
            else "OVER"
        if base is None:
            base = r["radius_m"]
        print(f"  {row['n']:7d}{row['n']*STORE_M:9.1f}{row['m0']:9.2f}"
              f"{row['v_exit']:8.2f}{row['charge']/1e5:12.2f}{row['shoe']:9,.0f}"
              f"{r['radius_m']/1000:11.1f}{r['t_total']/3600:10.2f}{ok:>10}")
    r4, r2, r0 = (row["r"] for row in rows)
    print(f"\n  Dropping from four stores to two buys"
          f" {r2['radius_m']/r4['radius_m']-1:+.1%} of radius and")
    print(f"  {r2['t_total']/r4['t_total']-1:+.1%} of sortie time; dropping the payload"
          f" entirely buys {r0['radius_m']/r4['radius_m']-1:+.1%}")
    print(f"  and {r0['t_total']/r4['t_total']-1:+.1%}. The payload is"
          f" {4*STORE_M/rows[0]['m0']:.0%} of MTOW and it costs")
    print(f"  {1-r2['radius_m']/r0['radius_m']:.0%} of the unloaded radius to carry half"
          f" of it.")
    print(_wrap(
        "The row that matters is the LAUNCHER column, not the radius column. Radius "
        "degrades gently with payload — the aeroplane is drag-limited, not "
        "energy-limited, in cruise. The launcher does not: it goes as mass squared, "
        "and section 6 showed there is no charge margin left at the heavy load-out. "
        "So the operational trade is not 'how far with four stores' but 'the "
        "four-store aircraft launches at the compressor's ceiling with no margin for "
        "a hot day, and the two-store aircraft launches with margin to spare'. "
        "That is the same conclusion `mass` reached from the weight statement, "
        "reached here from the ground equipment.", 2))

    print(f"\n  RADIUS AGAINST TIME ON STATION, four stores, {v_cr:.2f} m/s")
    lrows, _v = loiter_ladder(v_cr=v_cr)
    print(f"\n  {'loiter min':>11}{'radius km':>11}{'sortie h':>10}{'fuel to loiter':>16}"
          f"{'km per min':>12}")
    prev = None
    for t_min, r in lrows:
        f_loit = next((l["fuel"] for l in r["legs"] if l["name"].startswith("5")), 0.0)
        dkm = "" if prev is None else f"{(r['radius_m']-prev)/1000/30.0:12.2f}"
        print(f"  {t_min:11.0f}{r['radius_m']/1000:11.1f}{r['t_total']/3600:10.2f}"
              f"{f_loit:16.3f}{dkm}")
        prev = r["radius_m"]
    ex = (lrows[0][1]["radius_m"] - lrows[-1][1]["radius_m"]) / 1000.0 / 120.0
    print(f"\n  EXCHANGE RATE: {ex:.2f} km of radius per minute of loiter, at four stores.")
    print(_wrap(
        "It is very nearly linear, which is worth saying because it means the "
        "planner can trade the two without a table: the aircraft buys loiter with "
        "transit and the price does not change much across the range. It is also "
        "small — two full hours of extra time on station costs "
        f"{(lrows[0][1]['radius_m']-lrows[-1][1]['radius_m'])/1000:.0f} km, about "
        f"{1-lrows[-1][1]['radius_m']/lrows[0][1]['radius_m']:.0%} of the radius — "
        "because loiter at the best-endurance speed is cheap and transit at 25 m/s "
        "is slow. This aircraft is a loiterer that happens to have range, not a "
        "long-range aircraft that can hold.", 2))
    return dict(payload=rows, loiter=lrows, v_cr=v_cr, ex=ex)


# ═══════════════ 9. LAUNCH AND RECOVERY SITE REQUIREMENTS
# Both ends of the sortie touch the ground, and both are specified here from
# numbers this package already owns: the launcher of section 3, the climb
# gradient of section 4, `rec`'s descent rate and wind limit, and `sys`'s
# navigation accuracy requirement.

SAFETY_LATERAL = 15.0    # m ASSUMED clear width either side of the rail
                         # centreline for the crew, the compressor and the
                         # arrestor debris cone
SAFETY_BEHIND = 10.0     # m ASSUMED clear ground behind the launcher
WIND_FORECAST_ERR = 2.0  # m/s ASSUMED error in the wind used to bias the
                         # deployment point upwind; the residual is what disperses
                         # the touchdown


@_memo
def climb_profile(m=None, rho=None, n=40, d_max=2000.0):
    """Height above the rail end against ground distance, on the real trajectory.

    The aircraft leaves on the rail's flight path with more gradient than it can
    hold, so it climbs steeply while the speed decays and then settles onto the
    sustainable gradient. Both segments are here.
    """
    import fischer26m_mass as ms
    m = MTOW if m is None else m
    rho = RHO_SL if rho is None else rho
    _p, res = charge_for(m, hardware=design_hardware(), rho=rho, p_max=200e5)
    v = res["v"]
    ap = ms.aero_point(v, density_altitude(rho), m, bays="loaded")
    grad = (prop_launch_thrust(v, rho) - ap["T"]) / (m * G0)
    th = math.radians(RAIL_ANGLE_DEG)
    dv_dt = G0 * (grad - math.sin(th))
    t_cap = capture_time_rho(m, rho)
    d_cap = (0.5 * (v + 1.1 * pd.stall_speed(m, rho, CLMAX)) * t_cap
             * math.cos(th)) if t_cap != float("inf") else float("inf")
    pts = []
    for i in range(n + 1):
        d = d_max * i / n
        if d <= d_cap:
            h = d * math.tan(th)
            h_cap = h
        else:
            h = d_cap * math.tan(th) + (d - d_cap) * grad
        pts.append((d, h))
    return dict(pts=pts, grad=grad, v=v, dv_dt=dv_dt, t_cap=t_cap, d_cap=d_cap,
                charge=_p)


_CAP_RHO = {}


def capture_time_rho(m, rho):
    import fischer26m_mass as ms
    key = (round(m, 2), round(rho, 5))
    if key not in _CAP_RHO:
        _p, res = charge_for(m, hardware=design_hardware(), rho=rho, p_max=200e5)
        v = res["v"]
        ap = ms.aero_point(v, density_altitude(rho), m, bays="loaded")
        grad = (prop_launch_thrust(v, rho) - ap["T"]) / (m * G0)
        dv_dt = G0 * (grad - math.sin(math.radians(RAIL_ANGLE_DEG)))
        v_floor = 1.1 * pd.stall_speed(m, rho, CLMAX)
        _CAP_RHO[key] = (float("inf") if dv_dt >= 0.0
                         else (v - v_floor) / abs(dv_dt))
    return _CAP_RHO[key]


@_memo
def hot_and_high(m=None):
    """The launcher and the climb gate on nine field elevation / temperature pairs."""
    import fischer26m_mass as ms
    m = MTOW if m is None else m
    hw = design_hardware()
    rows = []
    for elev in (0.0, 1000.0, 2000.0):
        for dT in (0.0, 20.0, 35.0):
            rho = density_at(elev, dT)
            da = density_altitude(rho)
            p, res = charge_for(m, hardware=hw, p_max=200e5, rho=rho)
            v = res["v"]
            ap = ms.aero_point(v, da, m, bays="loaded")
            grad = (prop_launch_thrust(v, rho) - ap["T"]) / (m * G0)
            rows.append(dict(elev=elev, dT=dT, rho=rho, da=da, p=p, v=v,
                             shoe=res["f_shoe_peak"], grad=grad,
                             ok_charge=p <= P_CHARGE_MAX,
                             ok_shoe=res["f_shoe_peak"] <= F_SHOE_LIM,
                             ok_grad=grad >= pd.CAT_CLIMB_GATE))
    return rows


@_memo
def density_altitude_ceiling(m=None):
    """Density altitude at which the launcher, the shoe or the climb gate fails."""
    m = MTOW if m is None else m
    hw = design_hardware()

    def charge_at(da):
        rho = pd.isa(da)[0]
        return charge_for(m, hardware=hw, p_max=200e5, rho=rho)[0]

    def grad_at(da):
        import fischer26m_mass as ms
        rho = pd.isa(da)[0]
        v = v_release(m, rho)
        return (prop_launch_thrust(v, rho)
                - ms.aero_point(v, da, m, bays="loaded")["T"]) / (m * G0)

    def shoe_at(da):
        rho = pd.isa(da)[0]
        return charge_for(m, hardware=hw, p_max=200e5,
                          rho=rho)[1]["f_shoe_peak"]

    return dict(charge=_bisect_mass(charge_at, P_CHARGE_MAX, 0.0, 6000.0, n=15),
                shoe=_bisect_mass(shoe_at, F_SHOE_LIM, 0.0, 6000.0, n=15),
                grad=_bisect_mass(grad_at, pd.CAT_CLIMB_GATE, 0.0, 6000.0, n=15))


@_memo
def recovery_footprint():
    """Touchdown dispersion from `rec`'s descent rate and `sys`'s navigation CEP."""
    import fischer26m_rec as rec
    import fischer26m_sys as sysm
    t_desc = H_DEPLOY / rec.V_DESC_TARGET
    drift_max = rec.V_WIND_LIMIT * t_desc
    drift_resid = WIND_FORECAST_ERR * t_desc
    cep = sysm.NAV_CEP_REQ
    r_uncomp = drift_max + cep
    r_comp = drift_resid + cep
    return dict(t_desc=t_desc, drift_max=drift_max, drift_resid=drift_resid,
                cep=cep, r_uncomp=r_uncomp, r_comp=r_comp,
                bag_w=rec.BAG_W, bag_l=rec.BAG_L, v_desc=rec.V_DESC_TARGET,
                v_wind=rec.V_WIND_LIMIT,
                glide_km=sysm.GLIDE["range_m"] / 1000.0)


def site_report():
    import fischer26m_rec as rec
    _hdr(9, "LAUNCH AND RECOVERY SITE REQUIREMENTS")
    lm = launcher_mass()
    gr = ground_reaction()
    print("  9.1  THE LAUNCH SITE")
    print(f"    rail overall length              {lm['L_rail']:7.2f} m")
    print(f"    + clear ground behind            {SAFETY_BEHIND:7.2f} m"
          f"   (ASSUMED)")
    print(f"    SITE LENGTH                      {lm['L_rail']+SAFETY_BEHIND:7.2f} m")
    print(f"    SITE WIDTH                       {2*SAFETY_LATERAL:7.2f} m"
          f"   (ASSUMED, either side of the rail)")
    print(f"    prepared area                    "
          f"{(lm['L_rail']+SAFETY_BEHIND)*2*SAFETY_LATERAL:7.0f} m^2")
    print(f"    the rail is TRAINABLE, so that footprint is a CIRCLE of radius")
    print(f"    {lm['L_rail']+SAFETY_BEHIND:.1f} m ="
          f" {math.pi*(lm['L_rail']+SAFETY_BEHIND)**2:,.0f} m^2 if the wind can come"
          f" from anywhere.")
    print(f"    surface                          must take {gr['stakes']} driven"
          f" stakes at {STAKE_CAPACITY:,.0f} N")
    print(f"    slope                            +-{max(abs(sl) for sl,_t,_v,d in slope_sensitivity()[0] if abs(d) <= V_EXIT_TOL):.0f} deg"
          f" along the rail, levelled in roll")
    cw = crosswind_limit()
    print(f"    crosswind                        {cw['vw']:7.2f} m/s"
          f"   ({cw['vw']*1.94384:.1f} kt) — section 4.3")
    print(f"    total wind, rail trained +-30 deg{cw['vw']/math.sin(math.radians(30.0)):7.2f} m/s")

    print(f"\n  9.2  THE OBSTACLE SURFACE — from the trajectory, not a rule of thumb")
    cp = climb_profile()
    print(f"    release at {cp['v']:.2f} m/s on a {RAIL_ANGLE_DEG:.1f} deg rail;"
          f" sustainable gradient {cp['grad']:.3f};")
    print(f"    the zoom holds the rail angle for {cp['t_cap']:.1f} s"
          f" = {cp['d_cap']:.0f} m of ground run.")
    print(f"\n    {'distance m':>12}{'height m':>11}{'clearance slope':>17}")
    for d, hh in cp["pts"]:
        if d in (0.0,) or abs(d % 250.0) > 1e-6:
            continue
        print(f"    {d:12.0f}{hh:11.1f}{(hh/d if d else 0):17.3f}")
    d500 = next(hh for d, hh in cp["pts"] if abs(d - 500.0) < 1e-6)
    print(f"\n    OBSTACLE SURFACE REQUIREMENT (R-OPS-5): a clear plane rising at")
    print(f"    {cp['grad']:.3f} (1 in {1/cp['grad']:.1f}) from the rail end, over a"
          f" {2*SAFETY_LATERAL:.0f} m wide")
    print(f"    corridor spreading to {4*SAFETY_LATERAL:.0f} m at"
          f" {OBSTACLE_GATE_M*10:.0f} m. At the {OBSTACLE_GATE_M:.0f} m gate that is")
    print(f"    {next(hh for d, hh in cp['pts'] if abs(d-OBSTACLE_GATE_M) < 20.0):.1f} m;"
          f" at 500 m it is {d500:.1f} m.")
    print(_wrap(
        "The surface is quoted at the SUSTAINABLE gradient and not at the zoom, "
        "deliberately. The zoom is worth "
        f"{cp['d_cap']*math.tan(math.radians(RAIL_ANGLE_DEG)):.0f} m of height in the "
        f"first {cp['d_cap']:.0f} m and it is real, but it is bought with speed and it "
        "is not repeatable if the autopilot captures early, if the day is warm, or "
        "if the aircraft is at the heavy load-out. A siting rule that depends on the "
        "zoom is a siting rule that fails on the day it matters.", 4))

    print(f"\n  9.3  DENSITY ALTITUDE — where this class of aircraft is lost")
    print(f"\n    {'elev m':>8}{'ISA+':>6}{'rho':>8}{'dens alt':>10}{'V_exit':>8}"
          f"{'charge bar':>12}{'shoe N':>9}{'climb grad':>12}  verdict")
    for r in hot_and_high():
        bad = []
        if not r["ok_charge"]:
            bad.append("CHARGE")
        if not r["ok_shoe"]:
            bad.append("SHOE")
        if not r["ok_grad"]:
            bad.append("CLIMB")
        print(f"    {r['elev']:8,.0f}{r['dT']:6.0f}{r['rho']:8.4f}"
              f"{max(r['da'], 0.0):10,.0f}"
              f"{r['v']:8.2f}{r['p']/1e5:12.2f}{r['shoe']:9,.0f}{r['grad']:12.3f}"
              f"  {'/'.join(bad) if bad else 'ok'}")
    dc = density_altitude_ceiling()
    print(f"\n    THE DENSITY-ALTITUDE CEILINGS, at {MTOW:.2f} kg, mid load-out")
    for k, label in (("charge", "compressor / receiver %.0f bar" % (P_CHARGE_MAX/1e5)),
                     ("shoe", "layer 2 shoe limit load"),
                     ("grad", "prop climb gate %.2f" % pd.CAT_CLIMB_GATE)):
        v_ = dc[k]
        print(f"      {label:<36}{'—' if v_ is None else format(v_, ',.0f'):>9} m"
              f" density altitude")
    binding = min((v_, k) for k, v_ in dc.items() if v_ is not None)
    print(f"      {'BINDING':<36}{binding[0]:9,.0f} m   — {binding[1]}")
    # what that ceiling means on the ground: the temperature that reaches it at
    # sea level, and the field elevation that reaches it on a standard day
    dT_sl = _bisect_mass(lambda t: density_altitude(density_at(0.0, t)),
                         binding[0], 0.0, 60.0, n=40)
    elev_isa = _bisect_mass(lambda e: density_altitude(density_at(e, 0.0)),
                            binding[0], 0.0, 5000.0, n=40)
    print(_wrap(
        f"That ceiling is {binding[0]:,.0f} m of DENSITY altitude, and on the ground it "
        f"means a sea-level field at ISA+{dT_sl:.0f} C — that is "
        f"{pd.T_SL - 273.15 + dT_sl:.0f} C ambient — or a {elev_isa:,.0f} m field on a "
        "standard day. Neither is exotic and the second one is most of the world's "
        "high ground. The AIRCRAFT runs out of climb gradient before the LAUNCHER runs "
        f"out of charge ({binding[0]:,.0f} m against {dc['charge']:,.0f} m), which is "
        "the unwelcome half of the finding: the cheap fix — a 40 bar compressor and "
        "receiver — moves the wrong ceiling. What moves the binding one is thrust or "
        "mass, and the only lever the package has today is the two-store load-out, "
        "which section 8 shows launches with margin. `prop` already states the "
        "hot-and-high case as UNCHECKED and layer 1 says NOBODY OWNS THAT CASE. This "
        "is that case, checked, and it does not close.", 4))

    print(f"\n  9.4  THE RECOVERY SITE")
    rf = recovery_footprint()
    print(f"    deployment height                {H_DEPLOY:7.0f} m AGL"
          f"   (ASSUMED, checked below)")
    print(f"    descent rate under canopy        {rf['v_desc']:7.1f} m/s"
          f"   rec.V_DESC_TARGET")
    print(f"    time under canopy                {rf['t_desc']:7.1f} s")
    print(f"    drift at rec's {rf['v_wind']:.0f} m/s wind limit  "
          f"{rf['drift_max']:7.0f} m   if the deployment point is NOT biased")
    print(f"    residual drift, wind biased out  {rf['drift_resid']:7.0f} m"
          f"   at a {WIND_FORECAST_ERR:.0f} m/s forecast error")
    print(f"    navigation dispersion            {rf['cep']:7.0f} m"
          f"   sys.NAV_CEP_REQ, a REQUIREMENT")
    print(f"    RECOVERY FOOTPRINT RADIUS        {rf['r_comp']:7.0f} m"
          f"   biased; {rf['r_uncomp']:.0f} m unbiased")
    print(f"    prepared/cleared area            {math.pi*rf['r_comp']**2/1e4:7.2f} ha"
          f"   ({math.pi*rf['r_uncomp']**2/1e4:.2f} ha unbiased)")
    print(f"    touchdown footprint of the bag   {rf['bag_w']:.2f} x {rf['bag_l']:.2f} m"
          f"   rec, section 8")
    print(f"    recovery wind limit              {rf['v_wind']:7.1f} m/s   rec's own")
    print(_wrap(
        f"The recovery site is two orders of magnitude larger than the launch site "
        f"and it is the harder one to find: {math.pi*rf['r_comp']**2/1e4:.1f} hectares of "
        "ground clear of obstacles, water and people, with no glide path to steer "
        "on and no go-around. `rec` states the same thing from the other end — the "
        "canopy has no glide and no steering, so the aircraft is flown upwind of the "
        "site and then dropped, and the wind bias is an operational procedure with "
        "no hardware behind it. If the bias is not applied the footprint quadruples. "
        f"Separately, `sys`'s glide analysis puts {rf['glide_km']:.0f} km between "
        "recovery areas if the aircraft is to be within gliding distance of one at "
        "all times, and section 11 uses that number.", 4))
    print(_wrap(
        f"The {H_DEPLOY:.0f} m deployment height is an ASSUMPTION of this file and it "
        "must be checked against `rec`'s own minimum safe recovery altitude, which is "
        "built from the sequencer latency, line stretch, inflation, airbag arming and "
        f"a {rec.H_DISPERSION:.0f} m dispersion allowance. If rec's floor is above "
        f"{H_DEPLOY:.0f} m the footprint above grows in proportion, because drift is "
        "linear in time under canopy.", 4))
    return dict(profile=cp, hot=hot_and_high(), ceil=dc, rf=rf)


# ═══════════════════════════ 10. LOGISTICS AND SUPPORT
# What a detachment carries, what it consumes, what it does between sorties and
# how long that takes. Every mass here comes from the module that designed the
# item; every time is an ESTIMATE with its basis named, because no stopwatch has
# been run over any of this and pretending otherwise would be the failure mode
# this package exists to avoid.

CASE_WALL = 0.020        # m ASSUMED rotomoulded case wall
CASE_FOAM = 0.040        # m ASSUMED foam either side of the part
CASE_AREAL = 9.0         # kg/m^2 ASSUMED case shell areal mass, wall + foam
VEHICLE_BED_L = 2.00     # m  ) a 1-tonne 4x4 pickup, class figures, CITED as the
VEHICLE_BED_W = 1.50     # m  ) reference vehicle rather than a specific model
VEHICLE_BED_H = 0.50     # m  )
VEHICLE_PAYLOAD = 1000.0 # kg )

# Turnaround tasks. (name, minutes, station, crew). Stations run in parallel when
# there are enough people; tasks within a station are serial. The times are
# ESTIMATES for a trained two-person team on a rehearsed sequence.
# The crew size section 10.3 tabulates the turnaround at. Named because two
# sections and the D3 resolution all have to quote the same makespan, and a
# turnaround priced at one crew size and quoted at another is a bookkeeping
# defect of exactly the kind this package exists to stop.
TURNAROUND_CREW = 4

# The least growth allowance that counts as an allowance at the governing
# load-out. Below it section 14 reports NO margin rather than a small one: a
# launcher sized ON its worst case has a ceiling equal to that case to machine
# precision, and printing "+0%" as though it were a margin is the kind of
# rounding that lets a zero become a pass.
GROWTH_MARGIN_MIN = 0.50   # kg

TURNAROUND = [
    ("recover aircraft, disconnect canopy", 4.0, "airframe", 2),
    ("safe the recovery system, remove spent cutters", 3.0, "airframe", 1),
    ("airframe walk-round, BVID and impact check", 6.0, "airframe", 1),
    ("download logs, reset autopilot, BIT", 5.0, "airframe", 1),
    ("swap battery pack, connect ground power", 3.0, "airframe", 1),
    ("refuel and sample the fuel", 6.0, "fuel", 1),
    ("engine oil / air-assist check, prop inspection", 5.0, "fuel", 1),
    ("repack canopy, fit new cutters and gas generator", 22.0, "parachute", 2),
    ("repack airbag, fit inflator", 8.0, "parachute", 1),
    ("load and safety-wire four stores, arm interlocks", 12.0, "stores", 2),
    ("re-train and re-level the rail into wind", 5.0, "launcher", 2),
    ("recharge receiver to the schedule pressure", 3.3, "launcher", 1),
    ("shuttle back to holdback, rig the rope", 4.0, "launcher", 1),
    ("mount aircraft on rail, engage shoe and holdback", 5.0, "launcher", 2),
    ("engine start, warm-up, control and link checks", 7.0, "launcher", 2),
]


@_memo
def turnaround(crew):
    """Makespan bound for a turnaround with this many people.

    Two bounds, and the answer is the larger: no turnaround can be shorter than
    its longest serial station, and none can be shorter than the total person-
    minutes divided by the crew. Both are lower bounds on any schedule and their
    maximum is the standard list-scheduling bound; a real sequence lands above it
    by the handovers, which is why section 11 carries a discipline factor.
    """
    stations = {}
    for name, t, st, n in TURNAROUND:
        stations.setdefault(st, 0.0)
        stations[st] += t
    chain = max(stations.values())
    person_min = sum(t * n for _n, t, _s, n in TURNAROUND)
    return dict(stations=stations, chain=chain, person_min=person_min,
                makespan=max(chain, person_min / crew), crew=crew)


@_memo
def consumables():
    """What one sortie eats, from the modules that designed each item."""
    import fischer26m_rec as rec
    import fischer26m_sys as sysm
    v_rng = cruise_speeds()[0]
    r = sortie(V_cr=v_rng)
    rows = [
        ("Jet-A / JP-8 burned", f"{r['fuel_burn']:.2f} kg", "section 7"),
        ("Jet-A / JP-8 uplifted", f"{FUEL:.2f} kg", "tank filled, reserve returned"),
        ("reefing cutters", f"{sysm.N_REEF_CUTTERS * 2:d} off",
         "rec: 2 per stage, one-shot"),
        ("mortar gas generator", "1 off", "rec section 4, one-shot"),
        ("airbag inflator cartridge", "1 off", "rec section 8, one-shot"),
        ("canopy repack", "1", f"{TURNAROUND[7][1]:.0f} min of a rigger"),
        ("store release cartridges", f"{STORES_N:d} off", "layer 1 release gear"),
        ("battery cycle", f"{r['cap_wh']-r['soc_end']:.1f} of {r['cap_wh']:.1f} Wh",
         "alternator carries the rest"),
        ("engine hours", f"{r['t_total']/3600:.2f} h", "no TBO exists in the package"),
    ]
    return rows, r


@_memo
def transport_cases():
    """Case sizes for the transportable break-down, from `loft`'s geometry."""
    import fischer26m_loft as loft

    def case(name, li, wi, hi, n_parts=1):
        # internal clear dimensions with foam, then the shell
        L = li + 2 * CASE_FOAM
        W = wi + 2 * CASE_FOAM
        H = hi * n_parts + 2 * CASE_FOAM
        Lo, Wo, Ho = (L + 2 * CASE_WALL, W + 2 * CASE_WALL, H + 2 * CASE_WALL)
        area = 2 * (Lo * Wo + Lo * Ho + Wo * Ho)
        return dict(name=name, L=Lo, W=Wo, H=Ho, vol=Lo * Wo * Ho,
                    m_case=CASE_AREAL * area)

    c_root = pd.C_ROOT
    t_root = pd.TC_WING * c_root
    cases = [
        case("fuselage, engine and payload bays", pd.L_FUSE, pd.W_FUSE,
             pd.H_FUSE),
        case("two outer wing panels, stacked", B / 2.0, c_root, t_root, 2),
        case("tail unit: boom, tailplane, fin",
             loft.L_OVERALL - pd.X_QC_MAC, loft.B_HT, loft.B_VT * 0.5),
        case("recovery system, packed canopy and airbag", 0.60, 0.45, 0.35),
        case("GCS, antennas, spares and tools", 0.80, 0.60, 0.40),
    ]
    return cases


def gse_items():
    """Ground support equipment. Only the first two rows are designed in this file.

    The rest are ASSUMED masses for equipment no module in the package specifies.
    They live here rather than inside the report so the page generator can read
    the total without re-running the report.
    """
    lm = launcher_mass()
    return [("catapult, assembled (section 5.1)", lm["m_launcher"]),
            ("compressor, 30 bar portable", M_COMPRESSOR),
            ("ground control station, masts and cabling", 35.0),
            ("ground power cart / battery charger", 12.0),
            ("fuel: 20 L can, funnel, filter, sampling kit", 25.0),
            ("recovery kit: rigging table, packing tools", 14.0),
            ("torque wrenches, rigging gauges, free-play gauge", 8.0),
            ("stakes, sledge, levelling and siting kit", 11.0)]


def logistics_report():
    import fischer26m_rec as rec
    import fischer26m_sys as sysm
    import fischer26m_flutter as fl
    _hdr(10, "LOGISTICS AND SUPPORT")
    lm = launcher_mass()
    print("  10.1  GROUND SUPPORT EQUIPMENT")
    gse = gse_items()
    for name, m in gse:
        print(f"    {name:<48}{m:8.1f} kg")
    m_gse = sum(m for _n, m in gse)
    print(f"    {'GSE TOTAL':<48}{m_gse:8.1f} kg")
    print(f"    Only the first two are DESIGNED here; the rest are ASSUMED masses for")
    print(f"    equipment nothing in the package has specified.")

    print(f"\n  10.2  CONSUMABLES PER SORTIE")
    rows, r = consumables()
    for name, qty, basis in rows:
        print(f"    {name:<28}{qty:<26}{basis}")
    print(_wrap(
        f"Five one-shot pyrotechnic items per sortie — {sysm.N_REEF_CUTTERS*2} cutters, a "
        "gas generator and an inflator — is the logistics signature of the recovery "
        "system `rec` designed, and it is the item the FMECA cares about: C1, the "
        "reefing-cutter no-fire, is a per-DEMAND probability, so it is spent afresh "
        "every sortie and no amount of flying builds confidence in the next one. "
        "Pyrotechnics also carry shelf lives, transport classification and a "
        "magazine, none of which any module in this package has costed.", 4))

    print(f"\n  10.3  TURNAROUND")
    print(f"\n    {'station':<14}{'serial minutes':>16}   tasks")
    ta = turnaround(TURNAROUND_CREW)
    for st, t in sorted(ta["stations"].items(), key=lambda kv: -kv[1]):
        names = [n for n, _t, s, _c in TURNAROUND if s == st]
        print(f"    {st:<14}{t:16.1f}   {len(names)}")
    print(f"\n    longest serial station           {ta['chain']:6.1f} min"
          f"   ({max(ta['stations'], key=ta['stations'].get)})")
    print(f"    total person-minutes             {ta['person_min']:6.1f}")
    print(f"\n    {'crew':>6}{'turnaround min':>17}{'limited by':>22}")
    for n in (2, 3, 4, 6, 8):
        t = turnaround(n)
        lim = "the parachute station" if t["makespan"] <= t["chain"] + 1e-9 \
            else "hands"
        print(f"    {n:6d}{t['makespan']:17.1f}{lim:>22}")
    print(_wrap(
        f"The floor is the PARACHUTE, not the aeroplane: repacking the canopy and "
        f"fitting new cutters is {TURNAROUND[7][1]+TURNAROUND[8][1]:.0f} minutes of a "
        "rigger's time and no number of extra people shortens it. Adding crew past "
        f"{min(n for n in (2,3,4,6,8) if turnaround(n)['makespan'] <= ta['chain']+1e-9)} "
        "buys nothing. The two ways to beat it are both hardware: carry a second "
        "packed canopy assembly and swap it as a line-replaceable unit, or carry a "
        "second airframe. Section 11 costs both.", 4))

    print(f"\n  10.4  MAINTENANCE SCHEDULE, keyed to the intervals other modules set")
    prof = fl.sortie_profile()
    sortie_h = r["t_total"] / 3600.0
    sched = [
        ("every sortie", "walk-round for BVID; free-play gauge on all four "
         "surfaces; recovery system repack", "flutter section 10 / mfg INSPECTIONS"),
        (f"after any recovery over {fl.IMPACT_G_THRESHOLD:.0f} g",
         "detailed composite inspection, tap test of the belly and spar region",
         "flutter.IMPACT_G_THRESHOLD, ASSUMED there"),
        (f"every {fl.INSPECT_H_COMPOSITE:.0f} flight hours "
         f"(= {fl.INSPECT_H_COMPOSITE/sortie_h:.0f} sorties at this sortie length)",
         "BVID walk-round of spar and wing skins, tap test",
         "flutter.INSPECT_H_COMPOSITE, ASSUMED there"),
        (f"every {fl.DESIGN_SORTIES/2:,.0f} launches",
         "dye-penetrant or eddy-current the catapult shoe lug and its backing "
         "frame", "flutter section 10, half the governing safe life"),
        ("at every shoe removal", "fretting inspection of the shoe and pad faces",
         "flutter section 10"),
        (f"life limit {fl.DESIGN_SORTIES:,} sorties "
         f"= {fl.DESIGN_SORTIES*sortie_h:,.0f} flight hours",
         "design service life; nothing beyond it is substantiated",
         "flutter.DESIGN_SORTIES, ASSUMED there"),
        ("engine TBO", "NOT STATED ANYWHERE IN THE PACKAGE — see below",
         "no module owns it"),
    ]
    for when, what, src in sched:
        print(f"\n    {when}")
        print(_wrap(what, 6))
        print(f"      source: {src}")
    print(_wrap(
        f"Every interval above is inherited and every one of them is labelled ASSUMED "
        f"by the module it comes from. At this file's {sortie_h:.2f} h sortie the "
        f"{fl.INSPECT_H_COMPOSITE:.0f}-hour composite interval is "
        f"{fl.INSPECT_H_COMPOSITE/sortie_h:.0f} sorties and the "
        f"{fl.DESIGN_SORTIES:,}-sortie life is "
        f"{fl.DESIGN_SORTIES*sortie_h:,.0f} flight hours — note that `flutter` computes "
        f"its own sortie at {prof['t_total_h']:.2f} h on layer 1's mission, so its "
        f"hours-to-sorties conversion and this one differ by "
        f"{sortie_h/prof['t_total_h']-1:+.0%}. The gap matters because one interval is "
        "counted in hours and another in launches, and a longer sortie makes the "
        "hour-based inspections rarer per sortie while leaving the launch-based ones "
        "alone. THE ENGINE TBO IS THE REAL HOLE: no module in this package states one, "
        "and on a two-stroke heavy-fuel engine it is likely to be the shortest "
        "interval of all and the one that sizes the spares float.", 4))

    print(f"\n  10.5  FIELD TOOLING AND PERSONNEL")
    tools = [
        ("free-play gauge, +-0.1 N.m",
         "mfg INSPECTIONS: 'aileron free play' at flutter's limit — a FLIGHT-LINE "
         "check, not a production one, and the only field measurement that "
         "protects the flutter clearance"),
        ("inclinometer with rib datum-pad adaptors",
         "mfg INSPECTIONS: wing incidence and panel-to-panel difference, "
         "re-checked after every wing removal for transport"),
        ("torque wrenches, 2-25 N.m, and the root-joint socket",
         "layer 2's four M8 root bolts (sd.joint_report()) and the shoe fitting"),
        ("tap hammer and a printed BVID chart",
         f"flutter's {fl.INSPECT_H_COMPOSITE:.0f} h composite interval and its "
         f"{fl.IMPACT_G_THRESHOLD:.0f} g impact trigger"),
        ("parachute packing table, line separator, seal press",
         "the critical-path station in 10.3"),
        ("pyrotechnic magazine and a conductivity-safe test set",
         "cutters, gas generator and inflator — five one-shot items a sortie"),
        ("fuel sampling jar and a water-detecting paste",
         "FMECA P1's own mitigation: fuel filtration"),
        ("bubble level, 1 deg graduation, and a sledge",
         "R-OPS-4 levelling and the three stakes in 5.2"),
    ]
    for t_, why in tools:
        print(f"    {t_}")
        print(_wrap(why, 10))
    print()
    crew_min = min(n for n in (2, 3, 4, 6, 8)
                   if turnaround(n)["makespan"] <= ta["chain"] + 1e-9)
    people = [("aircraft captain / mission commander", 1,
               "flies the GCS, owns the go/no-go on wind and density altitude"),
              ("air vehicle technician", 1,
               "airframe, engine, fuel, battery, BIT"),
              ("parachute rigger", 1,
               "the critical-path station; also the pyrotechnics custodian"),
              ("armourer / payload technician", 1,
               "stores, interlocks, release gear — a separate qualification"),
              ("launcher crew", 2,
               "rail training, staking, levelling, charging, mounting")]
    for role, n, why in people:
        print(f"    {n} x {role}")
        print(_wrap(why, 10))
    print(f"    MINIMUM DETACHMENT {sum(n for _r, n, _w in people)} people;"
          f" turnaround stops improving at {crew_min}.")
    print(_wrap(
        "The rigger and the armourer are separate qualifications, not spare hands, "
        "and that is the constraint that sets the detachment rather than the "
        "workload: a four-person team cannot run this sortie because two of the four "
        "are single-qualified and one of them is the critical path.", 4))

    print(f"\n  10.6  TRANSPORT AND PACKAGING")
    cases = transport_cases()
    print(f"\n    {'case':<44}{'L':>7}{'W':>7}{'H':>7}{'m^3':>8}{'shell kg':>10}")
    for c in cases:
        print(f"    {c['name']:<44}{c['L']:7.2f}{c['W']:7.2f}{c['H']:7.2f}"
              f"{c['vol']:8.3f}{c['m_case']:10.1f}")
    vol = sum(c["vol"] for c in cases)
    m_cases = sum(c["m_case"] for c in cases)
    print(f"    {'AIRCRAFT SET':<44}{'':>7}{'':>7}{'':>7}{vol:8.3f}{m_cases:10.1f}")
    print(f"\n    longest case {max(c['L'] for c in cases):.2f} m against a"
          f" {VEHICLE_BED_L:.2f} m vehicle bed  ->  "
          f"{'FITS' if max(c['L'] for c in cases) <= VEHICLE_BED_L else 'DOES NOT FIT'}")
    print(f"    cased aircraft set + shells            {m_cases + MTOW:8.1f} kg")
    print(f"    launcher and compressor                "
          f"{launcher_mass()['m_with_compressor']:8.1f} kg")
    print(f"    the rest of the GSE                    "
          f"{m_gse - launcher_mass()['m_with_compressor']:8.1f} kg")
    m_all = m_cases + MTOW + m_gse
    print(f"    ONE COMPLETE SYSTEM                    {m_all:8.1f} kg"
          f"   in {vol:.2f} m^3 of cases")
    print(f"    reference vehicle payload              {VEHICLE_PAYLOAD:8.1f} kg"
          f"   bed {VEHICLE_BED_L:.1f} x {VEHICLE_BED_W:.1f} x {VEHICLE_BED_H:.1f} m"
          f" = {VEHICLE_BED_L*VEHICLE_BED_W*VEHICLE_BED_H:.2f} m^3")
    print(f"    mass fraction of that payload          "
          f"{m_all/VEHICLE_PAYLOAD:8.1%}")
    print(f"    volume fraction of that bed            "
          f"{vol/(VEHICLE_BED_L*VEHICLE_BED_W*VEHICLE_BED_H):8.1%}")
    print(_wrap(
        f"The system is VOLUME-limited, not mass-limited: it is "
        f"{m_all/VEHICLE_PAYLOAD:.0%} of a 1-tonne pickup's payload and "
        f"{vol/(VEHICLE_BED_L*VEHICLE_BED_W*VEHICLE_BED_H):.0%} of its bed, before the "
        f"{lm['L_rail']:.1f} m rail — which does not go in a bed at all and has to travel "
        "on a roof rack, a trailer or as three spliced sections. THE RAIL IS THE "
        "TRANSPORT DRIVER and it is the one item section 3 could not shorten, because "
        "its length is set by layer 2's shoe limit load and the aircraft's mass. "
        f"The realistic answer is a light 4x4 with a trailer, or two vehicles: one "
        "system per vehicle pair, which is the unit section 11 generates sorties "
        "from.", 4))
    return dict(gse=gse, m_gse=m_gse, cases=cases, ta=ta, sortie=r,
                sortie_h=sortie_h, crew_min=crew_min)


# ═══════════════════════════ 11. SORTIE GENERATION
# The number the operator actually buys. It is not a launcher property and it is
# not a turnaround property: it falls out of the sortie length, the turnaround,
# the crew duty day, the scheduled maintenance and the FMECA, and this section
# finds which of those binds.

DUTY_DAY_H = 16.0        # h ASSUMED crew duty day for a field detachment
MAINT_DOWN_H = 4.0       # h ASSUMED downtime for the composite inspection when
                         # it falls due
SHOE_NDI_H = 3.0         # h ASSUMED downtime for the shoe NDI when it falls due
DISCIPLINE = 1.20        # ASSUMED factor on the turnaround makespan bound, for
                         # handovers, briefings and the things that go wrong


@_memo
def sortie_rate(crew=None, duty_h=DUTY_DAY_H):
    """Sorties per aircraft per day, and the constraint that sets the number."""
    import fischer26m_sys as sysm
    import fischer26m_flutter as fl
    v_rng = cruise_speeds()[0]
    r = sortie(V_cr=v_rng)
    sortie_h = r["t_total"] / 3600.0
    crew = 6 if crew is None else crew
    ta = turnaround(crew)["makespan"] * DISCIPLINE / 60.0    # h
    cycle_h = sortie_h + ta
    n_duty = duty_h / cycle_h
    # scheduled maintenance, amortised over the intervals that produce it
    down_per_sortie = (MAINT_DOWN_H / (fl.INSPECT_H_COMPOSITE / sortie_h)
                       + SHOE_NDI_H / (fl.DESIGN_SORTIES / 2.0))
    n_maint = duty_h / (cycle_h + down_per_sortie)
    # the launcher's own cycle, if it is shared
    t_launch_cycle = max(row[4] for row in cycle_time()) / 60.0
    n_launcher = duty_h / t_launch_cycle
    limits = [("sortie length + turnaround", n_duty),
              ("sortie + turnaround + maintenance", n_maint),
              ("launcher cycle (one rail)", n_launcher)]
    n = min(v for _k, v in limits)
    binder = min(limits, key=lambda kv: kv[1])[0]
    p_ab = sysm.FT["p_abort"]
    p_loa = sysm.FT["p_loa"]
    return dict(sortie_h=sortie_h, ta_h=ta, cycle_h=cycle_h, n_duty=n_duty,
                n_maint=n_maint, n_launcher=n_launcher, n=n, binder=binder,
                limits=limits, p_abort=p_ab, p_loa=p_loa,
                n_success=n * (1.0 - p_ab),
                sorties_to_loss=1.0 / p_loa, days_to_loss=1.0 / p_loa / n,
                life_days=fl.DESIGN_SORTIES / n, down=down_per_sortie,
                crew=crew)


def sortie_report():
    import fischer26m_sys as sysm
    import fischer26m_flutter as fl
    _hdr(11, "SORTIE GENERATION — how many a day, and what stops it")
    sr = sortie_rate()
    print(f"  sortie length, section 7            {sr['sortie_h']:6.2f} h")
    print(f"  turnaround at {sr['crew']} crew, x{DISCIPLINE:.2f} discipline"
          f"  {sr['ta_h']:6.2f} h")
    print(f"  CYCLE TIME                          {sr['cycle_h']:6.2f} h")
    print(f"  crew duty day (ASSUMED)             {DUTY_DAY_H:6.2f} h")
    print(f"\n  {'constraint':<34}{'sorties/aircraft/day':>22}")
    for k, v in sr["limits"]:
        print(f"  {k:<34}{v:22.2f}")
    print(f"  {'BINDING':<34}{sr['n']:22.2f}")
    print(f"  set by: {sr['binder']}")
    print(_wrap(
        f"The binding constraint is the SORTIE, not the turnaround and not the "
        f"launcher. A {sr['sortie_h']:.2f} h sortie against a "
        f"{DUTY_DAY_H:.0f} h duty day gives {sr['n']:.2f} sorties per aircraft per day "
        f"whatever the ground crew does: the turnaround is {sr['ta_h']:.2f} h and the "
        f"launcher recharges in {max(row[4] for row in cycle_time()):.1f} minutes. "
        "That is a useful result and an unusual one — most catapult-launched systems "
        "of this size are turnaround-limited — and it is a direct consequence of "
        f"section 7: the aircraft cruises at {cruise_speeds()[0]:.2f} m/s, the best-range "
        f"speed on the corrected polar, and not at the {V_CRUISE_L1:.0f} m/s layers 1-2 "
        "published, and a slow aeroplane on a long radius spends the day in the "
        "air.", 2))

    print(f"\n  RELIABILITY, from `sys`'s fault tree — the number that changes the answer")
    print(f"    probability of a mission abort per sortie   {sr['p_abort']:8.3f}"
          f"   sys.fault_tree()")
    print(f"    probability of loss of aircraft per sortie  {sr['p_loa']:8.4f}")
    print(f"    SORTIES FLOWN per aircraft per day          {sr['n']:8.2f}")
    print(f"    SUCCESSFUL sorties per aircraft per day     {sr['n_success']:8.2f}"
          f"   x(1 - P_abort)")
    print(f"    expected sorties before an aircraft is lost {sr['sorties_to_loss']:8.1f}")
    print(f"    ... which at this rate is                   {sr['days_to_loss']:8.1f} days")
    print(f"    design service life, {fl.DESIGN_SORTIES:,} sorties, is      "
          f"{sr['life_days']:8.0f} days of flying")
    print(_wrap(
        f"The abort probability dominates everything else in this section. `sys` "
        f"computes {sr['p_abort']:.0%} per sortie, which turns {sr['n']:.2f} launches a day "
        f"into {sr['n_success']:.2f} completed missions a day, and it means a detachment "
        f"needs {1.0/(1.0-sr['p_abort']):.2f} launches for every mission it has to "
        "complete. That is a planning factor, a consumables factor and a fuel factor "
        "all at once, and nothing upstream of this file states it as one. It is also "
        "an ESTIMATE built on failure rates `sys` explicitly labels as class figures "
        "with a named basis and not demonstrated reliability — the number to "
        "challenge is the estimate, not the arithmetic.", 4))
    print(_wrap(
        f"The loss rate is the harder one to look at. At {sr['p_loa']:.4f} per sortie the "
        f"expected life of an airframe is {sr['sorties_to_loss']:.0f} sorties, against a "
        f"{fl.DESIGN_SORTIES:,}-sortie DESIGN life — so the aircraft is expected to be "
        f"lost about {fl.DESIGN_SORTIES/sr['sorties_to_loss']:.0f} times over before it "
        "reaches the fatigue life `flutter` sized it to. That is not a contradiction, "
        "it is a statement about what the design life is FOR: the structure is not "
        "the thing that limits this aeroplane's service life, and the "
        f"{fl.DESIGN_SORTIES:,}-sortie fatigue substantiation `flutter` calls for is "
        "buying margin against a failure mode that will almost never be reached. The "
        f"single largest term in the loss probability is the engine — `sys`'s P1, an "
        "in-flight shutdown beyond gliding distance of a recovery area — and the fix "
        f"is the {sysm.GLIDE['range_m']/1000:.0f} km recovery-area spacing `sys` already "
        "computed, which is a SITING decision that section 9 has to carry and a "
        "detachment has to plan for.", 4))

    print(f"\n  WHAT WOULD RAISE THE RATE — at a FIXED radius, so the comparison is fair")
    v_rng = cruise_speeds()[0]
    r_base = sortie(V_cr=v_rng)
    R = r_base["radius_m"]
    print(f"    (every row flies to the same {R/1000:.0f} km radius; letting each row")
    print(f"     re-solve its own radius just refills the day and hides the effect)")
    r_half = fly(R, V_cr=v_rng, loiter_s=900.0)
    n_half = DUTY_DAY_H / (r_half["t_total"] / 3600.0 + sr["ta_h"])
    r_short = fly(R, V_cr=v_rng, loiter_s=1800.0, n_stores=2)
    n_short = DUTY_DAY_H / (r_short["t_total"] / 3600.0 + sr["ta_h"])
    r_close = fly(0.5 * R, V_cr=v_rng)
    n_close = DUTY_DAY_H / (r_close["t_total"] / 3600.0 + sr["ta_h"])
    print(f"    {'measure':<44}{'sortie h':>10}{'per day':>10}{'change':>10}")
    print(f"    {'baseline, 4 stores, 30 min station':<44}{sr['sortie_h']:10.2f}"
          f"{sr['n']:10.2f}{'':>10}")
    print(f"    {'15 min on station instead of 30':<44}"
          f"{r_half['t_total']/3600:10.2f}{n_half:10.2f}{n_half/sr['n']-1:+10.1%}")
    print(f"    {'two stores instead of four':<44}"
          f"{r_short['t_total']/3600:10.2f}{n_short:10.2f}"
          f"{n_short/sr['n']-1:+10.1%}")
    print(f"    {'base within half the radius of the target':<44}"
          f"{r_close['t_total']/3600:10.2f}{n_close:10.2f}"
          f"{n_close/sr['n']-1:+10.1%}")
    print(_wrap(
        "Payload and loiter buy almost nothing, because the sortie is dominated by "
        "transit at a speed the aircraft cannot raise. Halving the radius nearly "
        "doubles the rate. The lever is BASING, not the aeroplane, and it is an "
        "operational choice rather than a design one. A second airframe on the "
        "same launcher and the same crew is the other answer, and section 10's "
        "turnaround shows the ground organisation has the capacity for it: the "
        f"launcher cycles in {max(row[4] for row in cycle_time()):.1f} minutes and the "
        f"crew is idle for most of a {sr['sortie_h']:.1f} h sortie.", 4))
    n_two = min(2.0 * sr["n"], DUTY_DAY_H / (turnaround(6)["makespan"]
                                             * DISCIPLINE / 60.0))
    print(f"\n    TWO AIRFRAMES, one launcher, one crew:"
          f" {n_two:.2f} sorties/day from the pair")
    print(f"    ({2*sr['n']:.2f} if the aircraft were the only constraint;"
          f" the ground organisation")
    print(f"    can absorb {DUTY_DAY_H/(turnaround(6)['makespan']*DISCIPLINE/60):.1f}"
          f" turnarounds a day, so it is not the ground that binds.)")
    return sr


# ═══════════════════════════ 12. UPSTREAM FINDINGS
# House rule 8: layers 1-2 are not edited. Anything this file believes is a
# defect upstream is written here, with the file, the function, the expression
# and the corrected number.

@_memo
def constant_g_strokes(g_target=None):
    """Stroke each load-out needs to be held to a COMMON acceleration.

    Layer 2's charge schedule holds every load-out to 1.2 Vs on a FIXED stroke.
    On a fixed stroke a = v_to^2 / 2L and v_to^2 goes as mass, so a goes as MASS:
    the schedule cannot hold a constant g and its own printed table does not. To
    hold a constant g the STROKE has to move with the load-out, and this is what
    it has to be.
    """
    g_target = SHOE_A if g_target is None else g_target
    rows = []
    for label, m in LOADOUTS:
        v = v_release(m)
        L = v * v / (2.0 * g_target)
        rows.append((label, m, v, v * v / (2.0 * SD_STROKE) / G0, L,
                     m * g_target))
    return rows, g_target


def upstream_report():
    _hdr(12, "UPSTREAM FINDING — layers 1-2 are not edited; this is the record")
    hw = design_hardware()
    m_gov = hw["m_gov"]
    E_ideal = launch_energy(m_gov, M_SHUTTLE)

    print("  U-1  fischer26m_sd.py, joint_report(), the expression"
          " `a = v_to ** 2 / (2 * 5.0)`")
    print("       (twice: once in the shoe sizing, once in the charge schedule)")
    print(_wrap(
        f"The shoe, its backing frame and the holdback are designed to "
        f"{F_SHOE_ULT:,.0f} N ultimate, and that allowable is not independent: it is "
        f"1.5 x m x v_to^2 / (2 L) with L a bare 5.0 literal. So layer 2 has fixed "
        "the launcher's stroke without saying so, and the number it fixed it at is "
        "not achievable. Add a real shuttle — this file's is "
        f"{M_SHUTTLE:.1f} kg, {M_SHUTTLE/(m_gov+M_SHUTTLE):.1%} of the launched mass — and "
        f"the energy at the shuttle is {E_ideal:,.0f} J, so even a PERFECTLY CONSTANT "
        f"force at the allowable needs {E_ideal/F_SHOE_LIM:.2f} m of stroke. No real "
        "force profile is constant; this file's closed pneumatic design needs "
        f"{hw['stroke']:.2f} m.", 7))
    print(_wrap(
        f"CORRECTED NUMBER: the stroke implied by layer 2's own shoe allowable is "
        f">= {E_ideal/F_SHOE_LIM:.2f} m, not 5.0 m, and the buildable value is "
        f"{hw['stroke']:.2f} m ({hw['stroke']/SD_STROKE-1:+.0%}). Nothing in layer 2 is "
        "WRONG as a fitting size — the allowable is a capability and the fitting "
        "meets it — but the sentence 'design to "
        f"{F_SHOE_ULT:,.0f} N ultimate' is only true if somebody builds a "
        f"{hw['stroke']:.2f} m rail, and no module said so.", 7))

    print(f"\n  U-2  fischer26m_sd.py, joint_report(), the line 'The schedule below"
          f" holds every")
    print(f"       load-out to the same 3.6 g instead:'")
    rows, g_t = constant_g_strokes()
    print(f"\n       {'load-out':<24}{'mass kg':>9}{'g at L=5.0 m':>14}"
          f"{'stroke for a common g':>24}")
    for label, m, v, g_at_fixed, L, F in rows:
        print(f"       {label:<24}{m:9.2f}{g_at_fixed:14.2f}{L:24.2f}")
    print(_wrap(
        "The prose says the schedule holds a constant g; the table immediately under "
        f"it prints {rows[0][3]:.2f}, {rows[1][3]:.2f} and {rows[2][3]:.2f} g. The "
        "table is right and the sentence is wrong, and it is wrong for a reason worth "
        "stating: on a FIXED stroke, a = v_to^2 / 2L and v_to^2 goes as mass, so the "
        "acceleration goes as MASS and a charge schedule cannot flatten it. What "
        "flattens it is a variable STROKE — the third column — which is a launcher "
        "with a movable holdback, not a launcher with a pressure gauge. This file's "
        f"design takes the other branch: it accepts {rows[0][3]:.2f}-{rows[2][3]:.2f} g "
        "across the load-outs and sizes the rail so the heaviest one stays inside "
        "the shoe allowable.", 7))
    print(_wrap(
        f"CORRECTED SENTENCE: 'the schedule below holds every load-out to its own "
        f"1.2 Vs, at {rows[0][3]:.2f} to {rows[2][3]:.2f} g'.", 7))

    print(f"\n  U-3  fischer26m_mass.py, cruise_point() / mission(): `feasible` is"
          f" computed and not read")
    import fischer26m_mass as ms
    r = ms.cruise_point(V_CRUISE, CRUISE_ALT, MTOW)
    r30 = sortie(V_cr=V_CRUISE)
    # U-3 IS A LATENT DEFECT OR A LIVE ONE, AND WHICH IT IS DEPENDS ON A FLAG
    # THIS FILE READS RATHER THAN REMEMBERS. The defect — an integrator that
    # computes `feasible` and never tests it — is present either way; what
    # changes with the design point is whether it is CURRENTLY publishing a
    # radius the engine cannot hold. This paragraph used to assert that it was,
    # and to quote a layer-1 sentence ("THE DESIGN CRUISE POINT NO LONGER
    # CLOSES") that layer 1 no longer prints.
    _live = (not r["feasible"]) or r30["thr_max"] > 1.0
    print(_wrap(
        f"`prop`'s level_flight_point() returns a throttle and a `feasible` flag. At "
        f"{V_CRUISE:.2f} m/s and {CRUISE_ALT:,.0f} m at {MTOW:.2f} kg it returns "
        f"throttle {r['throttle']:.3f} and feasible={r['feasible']}, and "
        "`mass.mission()` integrates that point into a published radius without "
        "testing either. THE DEFECT IS THE MISSING TEST, not the value of the flag: "
        + ("today the flag is False and a radius IS being published from points the "
           "engine cannot hold."
           if _live else
           "today the flag is True, so nothing currently published is wrong — the "
           "defect is LATENT. It was live one revision ago, when the design cruise "
           "speed was a typed 30 m/s, and it will be live again the moment the mass "
           "grows or the day gets hot, because nothing in the integrator will "
           "notice."), 7))
    print(_wrap(
        f"QUANTIFIED: flown as specified, {r30['t_over']/3600:.2f} h of a "
        f"{r30['t_total']/3600:.2f} h sortie — {r30['t_over']/r30['t_total']:.0%} — is "
        f"above 100% throttle, peaking at {r30['thr_max']:.3f}"
        + ("." if _live else
           f", which is {1-r30['thr_max']:.1%} inside the stop.")
        + " SUGGESTED FIX, UNCHANGED: `mission()` should refuse a leg whose throttle "
        "exceeds 1.0 and return ok=False with the speed and altitude at which it "
        "first does, the way it already refuses a climb it cannot fly. A guard that "
        "is only correct while the design happens to close is not a guard.", 7))
    return dict(u1=E_ideal / F_SHOE_LIM, u2=rows, u3=r30)


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    """Internal consistency of this file's own results. Fails loudly."""
    n = 0

    def ok(cond, msg):
        nonlocal n
        assert cond, "SELFCHECK FAILED: " + msg
        n += 1

    # ── 1. the constraint inherited from layer 2 is layer 2's own rule
    ok(abs(F_SHOE_ULT - SD_SF_ULT * F_SHOE_LIM) < 1e-9,
       "shoe ultimate must be the limit times layer 2's own factor")
    ok(abs(SHOE_M - max(m for _l, m in LOADOUTS)) < 1e-9,
       "the shoe case must be the heaviest load-out")
    ok(abs(SHOE_A - v_release(SHOE_M) ** 2 / (2 * SD_STROKE)) < 1e-9,
       "shoe acceleration must be layer 2's v^2/2L")

    # ── 2. scaling laws the launcher must obey exactly
    ok(abs(v_release(4 * MTOW) / v_release(MTOW) - 2.0) < 1e-12,
       "release speed must go as sqrt(mass)")
    ok(abs(v_release(MTOW, RHO_SL / 2.0) / v_release(MTOW, RHO_SL)
           - math.sqrt(2.0)) < 1e-12,
       "release speed must go as 1/sqrt(density)")
    ok(abs(launch_energy(2 * MTOW) / launch_energy(MTOW) - 4.0) < 1e-12,
       "launch energy must go as mass squared at fixed wing area")
    ok(abs(density_altitude(pd.isa(2500.0)[0]) - 2500.0) < 1e-3,
       "density altitude must invert the ISA")
    # layer 1 states RHO_SL as a constant rather than deriving it from P_SL,
    # R_AIR and T_SL; the two differ in the seventh figure, hence 1e-5 here.
    ok(abs(density_at(0.0, 0.0) - RHO_SL) < 1e-5,
       "a standard day at sea level must be sea-level density")

    # ── 3. the gas machine: energy in equals energy out
    hw = design_hardware()
    w = ETA_MECH * gas_work(hw["p0"], hw["V0"], hw["r"])
    ok(abs(w - hw["E_design"]) / hw["E_design"] < 1e-6,
       "the reservoir must deliver exactly the energy it was sized to")
    res = stroke_integrate(hw["m_gov"], hw)
    ok(abs(res["v"] - v_release(hw["m_gov"])) < 5e-3,
       "the closed design must reach the required release speed")
    ok(res["a_peak"] > res["a_mean"],
       "a decaying gas force must give a peak above the mean")
    ok(res["f_shoe_peak"] <= F_SHOE_LIM * 1.001,
       "the closed design must not exceed layer 2's shoe limit load")

    # ── 4. the integrator is a property of the launcher, not of the step size
    r_a = stroke_integrate(hw["m_gov"], hw, dt=1.0e-3)
    r_b = stroke_integrate(hw["m_gov"], hw, dt=1.0e-4)
    ok(abs(r_a["v"] - r_b["v"]) < 1e-3,
       f"stroke integration must be step-independent ({abs(r_a['v']-r_b['v']):.2e})")
    ok(abs(r_a["x"] - hw["stroke"]) < 1e-9 and abs(r_b["x"] - hw["stroke"]) < 1e-9,
       "the integration must land exactly on the rail end")

    # ── 5. the binned launch polar changes nothing that matters
    saved = dict(_POLAR_CACHE)
    _POLAR_CACHE.clear()
    for key in [(int(round(vv * 4.0)), round(RHO_SL, 5))
                for vv in (5, 10, 15, 20, 25)]:
        pass
    v_binned = stroke_integrate(hw["m_gov"], hw)["v"]
    _POLAR_CACHE.clear()
    _POLAR_CACHE.update(saved)
    ok(abs(v_binned - res["v"]) < 1e-9, "the polar bin cache must be deterministic")

    # ── 6. monotonicity: a heavier aircraft needs more charge and pulls harder
    p_lo, r_lo = charge_for(45.0, hardware=hw, p_max=200e5)
    p_hi, r_hi = charge_for(58.0, hardware=hw, p_max=200e5)
    ok(p_hi > p_lo, "a heavier aircraft must need a bigger charge")
    ok(r_hi["f_shoe_peak"] > r_lo["f_shoe_peak"],
       "a heavier aircraft must pull the shoe harder")
    ok(r_hi["v"] > r_lo["v"], "a heavier aircraft must leave faster (1.2 Vs)")

    # ── 7. limiting cases
    g0_ = dict(hw); g0_["p0"] = P_ATM
    r0 = stroke_integrate(hw["m_gov"], g0_)
    ok(r0["v"] < v_release(hw["m_gov"]),
       "with no gas charge the launcher must not reach release speed")
    ok(bungee_option(1.0, 1.0)["ratio"] > 1.0,
       "a linear spring must have a peak-to-mean force ratio above one")
    ok(abs(bungee_option(1.0, 1.0, beta=1.0)["ratio"] - 1.0) < 1e-12,
       "a spring held at constant tension must have ratio exactly one")

    # ── 8. tip-off scales as the square of the pad spacing
    t1 = tipoff(d_pad=D_PAD)
    t2 = tipoff(d_pad=2 * D_PAD)
    # doubling the pad spacing quadruples the time on one pad and moves the
    # pivot, which raises the inertia about it; the rotation must scale by
    # exactly (dt ratio)^2 x (inertia ratio) and nothing else.
    ok(abs(t2["dtheta"] / t1["dtheta"]
           - 4.0 * t1["I_pad"] / t2["I_pad"]) < 1e-9,
       "tip-off must scale as pad spacing squared over the pivot inertia")
    ok(t2["dtheta"] > t1["dtheta"],
       "a wider pad spacing must give a larger tip-off")
    ok(t1["dtheta"] > 0.0, "the tip-off must be nose-up (positive)")

    # ── 9. the rail angle in this file is the one the trade selects
    th_best, _h, _rows = best_rail_angle()
    ok(abs(th_best - RAIL_ANGLE_DEG) < 1e-9,
       f"RAIL_ANGLE_DEG must equal best_rail_angle() ({th_best:.1f} vs "
       f"{RAIL_ANGLE_DEG:.1f})")
    # 9a. An infinite time-to-1.1-Vs is the CORRECT answer for any rail shallower
    #     than the sustainable gradient, and the trade must go on producing it —
    #     it is what makes the h-at-gate column clamp on the obstacle gate rather
    #     than on where the speed ran out. What the REPORT must never print is the
    #     float token; section 4.2 writes 'never'. Both halves are asserted here so
    #     neither can be silently removed: the physics stays infinite, and the
    #     rendering stays finite.
    _tr, _vs9 = rail_angle_trade()
    _shallow = [r for r in _tr if r[4] >= 0.0]
    ok(all(not math.isfinite(r[5]) and not math.isfinite(r[6]) for r in _shallow),
       "a rail shallower than the sustainable gradient must give an INFINITE "
       "time to 1.1 Vs — the aircraft accelerates and never gets there")
    ok(all(math.isfinite(r[5]) and r[5] > 0.0 for r in _tr if r[4] < 0.0),
       "a rail steeper than the sustainable gradient must give a finite, "
       "positive time to 1.1 Vs")
    ok(all(math.isfinite(r[7]) for r in _tr),
       "the height at the obstacle gate must be finite at EVERY rail angle, "
       "including the ones where the speed margin never runs out")
    for _r in _shallow:
        ok(abs(_r[7] - OBSTACLE_GATE_M * math.sin(math.radians(_r[0]))) < 1e-9,
           "where the speed never decays the gate height is set by the gate, "
           "not by the zoom")

    # ── 10. the ground reaction decomposes without losing anything
    gr = ground_reaction()
    ok(abs(math.hypot(gr["H"], gr["V_down"]) - gr["F_react"]) < 1e-6,
       "the reaction components must recompose to the reaction")

    # ── 11. the mdot table matches a direct BEMT solve
    import fischer26m_mass as ms
    v_rng = cruise_speeds()[0]
    f = mdot_of(v_rng, CRUISE_ALT, "loaded")
    for mm in (37.0, 45.0, 51.0):
        direct = ms.cruise_point(v_rng, CRUISE_ALT, mm)["mdot"]
        ok(abs(f(mm) / direct - 1.0) < 5e-3,
           f"interpolated fuel flow must match a direct solve at {mm:.0f} kg "
           f"({abs(f(mm)/direct-1):.2%})")

    # ── 12. the mission closes on its own fuel book
    r = sortie(V_cr=v_rng)
    ok(r["ok"], "the baseline sortie must close")
    ok(abs(r["fuel_burn"] + r["f_left"] - FUEL) < 1e-9,
       "burned plus remaining must equal the tank")
    ok(abs(r["f_left"] - r["f_reserve"]) < 5e-3,
       "the solved radius must land exactly on the reserve")
    ok(abs(sum(l["fuel"] for l in r["legs"]) - r["fuel_burn"]) < 1e-9,
       "the leg fuels must sum to the total burn")
    ok(abs(sum(l["t"] for l in r["legs"]) - r["t_total"]) < 1e-9,
       "the leg times must sum to the sortie time")
    ok(all(l["m"] <= r["m0"] + 1e-9 for l in r["legs"]),
       "mass must never increase during a sortie")
    ok(r["m_end"] >= M_EMPTY - 1e-6,
       "the aircraft must not land lighter than empty")
    ok(0.0 <= r["soc_end"] <= r["cap_wh"] + 1e-9,
       "battery state of charge must stay inside the pack")

    # ── 13. the mission is step-independent
    r_a = fly(200e3, V_cr=v_rng, dt=60.0)
    r_b = fly(200e3, V_cr=v_rng, dt=15.0)
    ok(abs(r_a["fuel_burn"] - r_b["fuel_burn"]) < 2e-3,
       f"the mission integration must be step-independent "
       f"({abs(r_a['fuel_burn']-r_b['fuel_burn']):.2e} kg)")

    # ── 14. limiting case: a zero-radius sortie burns less than a long one
    r_zero = fly(0.0, V_cr=v_rng)
    ok(r_zero["fuel_burn"] < r["fuel_burn"],
       "a zero-radius sortie must burn less fuel than the full one")

    # ── 15. payload monotonicity
    rows, _v, _l = payload_ladder()
    rr = [row["r"]["radius_m"] for row in rows]
    ok(rr[0] < rr[1] < rr[2],
       "radius must increase as stores come off")
    ok(rows[0]["charge"] > rows[1]["charge"] > rows[2]["charge"],
       "charge pressure must fall as stores come off")

    # ── 16. the turnaround bound behaves like a bound
    ta_prev = None
    for c in (1, 2, 3, 4, 6, 8, 12):
        t = turnaround(c)
        ok(t["makespan"] >= t["chain"] - 1e-9,
           "no schedule can be shorter than its longest serial station")
        if ta_prev is not None:
            ok(t["makespan"] <= ta_prev + 1e-9,
               "more crew must never make the turnaround longer")
        ta_prev = t["makespan"]

    # ── 17. the density-altitude ceilings bracket the standard day
    dc = density_altitude_ceiling()
    ok(all(v_ is None or v_ > 0.0 for v_ in dc.values()),
       "every density-altitude ceiling must be above sea level, or absent")

    if verbose:
        print(f"\n  selfcheck: {n} assertions passed")
    return n


# ═══════════════════════════════════════════════════════════════ ASSUMPTIONS
ASSUMPTIONS = [
    ("catapult stroke of 5.0 m implicit in layer 2's shoe allowable",
     "CITED from fischer26m_sd.py joint_report(), where it is a bare literal in "
     "`a = v_to ** 2 / (2 * 5.0)`. It is the single most consequential inherited "
     "number in this file: it sets the shoe limit load that caps the launcher."),
    (f"shuttle mass {M_SHUTTLE:.1f} kg",
     "ASSUMED. It is 4.9% of the launched mass at the governing load-out and it "
     "is charged in full to the reservoir. Section 3.5 sweeps it and shows the "
     "receiver runs into the compressor ceiling above about 4 kg."),
    (f"transmission efficiency {ETA_MECH:.2f} over a {PURCHASE:.0f}:1 purchase",
     "ASSUMED; band 0.88-0.95 for a wire rope on plain sheaves. Enters the "
     "reservoir size linearly."),
    (f"rail friction coefficient {MU_RAIL:.2f}",
     "ASSUMED, lubricated steel shoe on anodised aluminium; band 0.05-0.15. "
     "It is one of the three terms in the launcher's 3% loss factor."),
    (f"polytropic index {N_POLY:.2f} for the air expansion",
     "ASSUMED between the adiabatic 1.40 and the isothermal 1.0. A real "
     "0.5 s expansion in a steel receiver is nearer the adiabatic end; taking "
     "1.35 is the conservative direction for reservoir size."),
    (f"pressure-vessel realisation factor {PV_REALISATION:.1f} on the membrane mass",
     "ASSUMED; band 1.6-2.5. Only affects the transport mass, not the physics."),
    (f"bungee usable energy density {BUNGEE_U:.0f} J/kg and residual tension "
     f"{BUNGEE_BETA:.2f}",
     "ASSUMED handbook band 900-1600 J/kg. Only used in the rejected option; "
     "the selection does not turn on it, because the temperature argument does."),
    (f"hydraulic pump and circuit mass {HYD_PUMP_MASS:.0f} kg, metering ratio "
     f"{HYD_RATIO:.2f}",
     "ASSUMED. Again only in a rejected option."),
    (f"rail extrusion {RAIL_KG_PER_M:.1f} kg/m, frame fraction {FRAME_FRACTION:.2f}",
     "ASSUMED. The launcher structure is NOT designed in this file — only the "
     "loads it must carry are. Its mass budget is an estimate."),
    (f"ground friction {MU_GROUND:.2f} and stake capacity {STAKE_CAPACITY:,.0f} N "
     f"with a x{STAKE_DF:.1f} design factor",
     "ASSUMED. Both are strong functions of the soil, which is why section 5 "
     "puts the whole rearward reaction into the stakes and states the ballast "
     "alternative rather than relying on friction."),
    (f"compressor free-air delivery {COMPRESSOR_FAD:.0f} L/min and "
     f"{M_COMPRESSOR:.0f} kg",
     "ASSUMED for a portable two-stage 30 bar machine. Sets the launcher cycle "
     "time, which is not the binding constraint anywhere in this file."),
    (f"shoe pad spacing {D_PAD*1000:.0f} mm and CG height above the pad plane "
     f"{(pd.H_FUSE/2+Z_SHOE_STANDOFF)*1000:.0f} mm",
     "ASSUMED — no module in the package draws the shoe. The tip-off rotation "
     "goes as the square of the first and linearly with the second."),
    (f"control throw available for a launch transient {CROSSWIND_THROW_FRAC:.0%}",
     "ASSUMED. The crosswind limit is directly proportional to it, and the "
     "rudder throw it is a fraction of is itself ASSUMED by `sys`, which states "
     "that layer 2 never sizes the rudder."),
    (f"release-speed tolerance +-{V_EXIT_TOL:.0%}",
     "ASSUMED. It is the tolerance that turns into the ground-slope limit."),
    (f"obstacle gate at {OBSTACLE_GATE_M:.0f} m",
     "A DESIGN GATE OF THIS FILE, not a standard. The rail elevation is chosen "
     "to maximise height at it, so a different gate gives a different rail angle."),
    (f"start/warm-up {T_STARTUP/60:.0f} min and terminal run "
     f"{T_TERMINAL_RUN/60:.0f} min",
     "ASSUMED mission-profile times. The first is built from section 10's "
     "turnaround task list; the second is a placeholder for a payload employment "
     "concept nothing in the package states."),
    (f"parachute deployment height {H_DEPLOY:.0f} m AGL",
     "ASSUMED. It must be checked against `rec`'s own minimum safe recovery "
     "altitude; the recovery footprint is linear in it."),
    (f"wind forecast error {WIND_FORECAST_ERR:.0f} m/s for the upwind bias",
     "ASSUMED. It is the difference between a 7 ha and a 28 ha recovery site."),
    (f"battery charge acceptance {BATT_CHARGE_ETA:.2f}",
     "ASSUMED. The pack is never deeply discharged in the nominal mission, so "
     "nothing turns on it."),
    ("every turnaround task time in section 10.3",
     "ESTIMATES for a trained team on a rehearsed sequence. No stopwatch has "
     "been run over any of them. The makespan is a lower BOUND on any schedule, "
     "and the discipline factor of "
     f"{DISCIPLINE:.2f} in section 11 is itself assumed."),
    (f"crew duty day {DUTY_DAY_H:.0f} h, maintenance downtime {MAINT_DOWN_H:.0f} h "
     f"and shoe NDI {SHOE_NDI_H:.0f} h",
     "ASSUMED. None of them binds: section 11 is sortie-length-limited."),
    ("GSE masses other than the launcher and compressor",
     "ASSUMED. The GCS, power cart, fuel kit, rigging kit and tools are not "
     "specified by any module in the package."),
    (f"case wall {CASE_WALL*1000:.0f} mm, foam {CASE_FOAM*1000:.0f} mm, shell "
     f"{CASE_AREAL:.0f} kg/m^2",
     "ASSUMED for rotomoulded transit cases. The case INTERNAL dimensions are "
     "computed from `loft` and `pd` geometry and are not assumed."),
    ("reference vehicle: 1-tonne 4x4 pickup, "
     f"{VEHICLE_BED_L:.1f} x {VEHICLE_BED_W:.1f} x {VEHICLE_BED_H:.1f} m bed, "
     f"{VEHICLE_PAYLOAD:.0f} kg payload",
     "CITED as a class figure, not a specific vehicle. The conclusion — that "
     "the system is volume-limited and the rail does not fit in a bed — is "
     "robust across the class."),
    ("the mass-interpolated fuel-flow table",
     f"A NUMERICAL DEVICE, not an assumption about the aeroplane: `prop`'s BEMT "
     f"solver is run at {MDOT_TABLE_N} masses per speed/altitude/bay state and "
     "the time integration interpolates between them. selfcheck() asserts it "
     "matches a direct solve to better than 0.5%."),
    ("two stores modelled on the four-store (loaded) polar",
     "`cav` resolves only 'stores installed' and 'four bays open'. The "
     "two-store outbound leg is flown on the loaded polar, which is the "
     "conservative end of a band this package cannot resolve."),
    ("failure rates behind every reliability number in section 11",
     "`sys`'s own label: class figures with a named basis, NOT demonstrated "
     "reliability. The 42% abort probability is the single largest planning "
     "factor in this file and it is an estimate."),
    ("every maintenance interval in section 10.4",
     "Inherited from `flutter` and `mfg`, and labelled ASSUMED by them. No "
     "engine TBO exists anywhere in the package."),
]


def assumptions_report():
    _hdr(13, "ASSUMPTIONS — every number in this file that is not derived or cited")
    for i, (what, why) in enumerate(ASSUMPTIONS, 1):
        print(f"\n  {i:2d}. {what}")
        print(_wrap(why, 6))


# ────────────────────── D3 ORPHANED REQUIREMENTS THAT LAND ON OPERATIONS
# Two of the eight untestable D3 rows are stated by `install` against a hazard
# and a test environment, and no DESIGN module can close either: both are
# qualification activities with a cost, a schedule and an acceptance criterion,
# which makes them this file's — operations is where the package accounts for
# what the programme has to DO, as against what the aeroplane is.
def orphan_report():
    _hdr("13b", "D3 ORPHANED REQUIREMENTS — the two that land on operations")
    tr = turnaround(TURNAROUND_CREW)
    _fuel_task = [(n_, t_, st_) for n_, t_, st_, _c in TURNAROUND
                  if "refuel" in n_.lower()][0]
    _fire_tasks = [n_ for n_, _t, _st, _c in TURNAROUND
                   if any(w in n_.lower() for w in ("fire", "cool", "extingu"))]
    print()
    print("  D3-4  FIREWALL FIRE TEST, FIRE DETECTION, EXTINGUISHING")
    print("        stated by `install`: the bay contains a hot exhaust and the fuel")
    print("        load below, and nothing in the package addresses it. No owner.")
    print("        RESOLUTION: ACCEPTED HERE AS A PROGRAMME ITEM, NOT A DESIGN ONE.")
    print("        No module can compute a fire case: it needs a burner test to a")
    print("        standard, and the standard is a certification choice nobody in this")
    print("        package is entitled to make. What operations CAN state is the")
    print("        hazard this file already carries and what a test would have to show:")
    print(f"          {'fuel aboard at launch':<40}{FUEL:.2f} kg")
    print(f"          {'sorties per aircraft per day':<40}{sortie_rate()['n']:.2f}")
    print(f"          {'refuels per aircraft per day':<40}{sortie_rate()['n']:.2f}"
          f"   each one a spill opportunity")
    print(f"          {'refuel task in the turnaround':<40}"
          f"'{_fuel_task[0]}',")
    print(f"          {'':<40}{_fuel_task[1]:.0f} min, station '{_fuel_task[2]}'")
    print(f"          {'turnaround tasks that mention fire,':<40}"
          f"{len(_fire_tasks):d}")
    print(f"          {'cooling or extinguishing':<40}"
          f"{'— and that is the finding' if not _fire_tasks else ''}")
    print("        REQUIREMENT R-OPS-FIRE, with an acceptance number so it is a")
    print("        requirement and not a worry: a firewall burner test to")
    print("        FAR 23.1191/AC 20-135 (2,000 F flame, 15 minutes, no burn-through)")
    print("        on the installed firewall and its penetrations, plus a detection")
    print("        channel on the crew display. OWNER: `install` designs the")
    print("        firewall; the PROGRAMME funds the burner test; this file OWNS the")
    print("        operational half, and the operational half is not written yet:")
    print(f"        section 10.3's turnaround has {len(_fire_tasks)} task"
          f"{'' if len(_fire_tasks) == 1 else 's'} touching fire, cooling or")
    print(f"        extinguishing, and it refuels {sortie_rate()['n']:.2f} times a day"
          f" next to a hot engine.")
    print(f"        R-OPS-FIRE THEREFORE HAS A SECOND HALF: add a shutdown-and-cool")
    print(f"        hold before the '{_fuel_task[0]}' task and an extinguisher at the")
    print(f"        fuel station. PRICED: a cool-down hold lands in the"
          f" '{_fuel_task[2]}' station,")
    print(f"        which carries {sum(t_ for _n, t_, st_, _c in TURNAROUND if st_ == _fuel_task[2]):.0f}"
          f" min against a {tr['chain']:.0f} min critical chain, so it is FREE up to")
    print(f"        {tr['chain']-sum(t_ for _n, t_, st_, _c in TURNAROUND if st_ == _fuel_task[2]):.0f}"
          f" min and costs makespan minute-for-minute after that. Nobody has")
    print(f"        priced it before because nobody owned the requirement.")

    print()
    print("  D3-5  VIBRATION QUALIFICATION OF AVIONICS, CAMERA AND THE TWO MASTS")
    print("        stated by `install` against a MEASURED engine spectrum; `sys` sizes")
    print("        the avionics but not to a vibration environment. No owner.")
    print("        RESOLUTION: ACCEPTED HERE AS A PROGRAMME ITEM, AND IT IS THE ONE")
    print("        WITH A SCHEDULE CONSEQUENCE. It cannot be closed by analysis: the")
    print("        input spectrum is a MEASUREMENT on a running engine in this")
    print("        airframe, and `install` says so. It is also not free to defer —")
    print("        every maintenance interval in section 10.4 is inherited from")
    print("        `flutter` and `mfg` and each is labelled ASSUMED by them, because")
    print("        no vibration environment exists to set them against.")
    print("        REQUIREMENT R-OPS-VIB: (a) measure the engine spectrum on the")
    print("        installed engine at the rpm range the mission uses; (b) qualify")
    print("        the avionics, the camera and both mast drives to it per")
    print("        MIL-STD-810H method 514.8 category 12 (or the measured spectrum,")
    print("        whichever is more severe); (c) re-issue section 10.4's intervals")
    print("        against the measured environment instead of an assumed one.")
    print("        OWNER: `install` for the measurement and the isolator design;")
    print("        `sys` for re-qualifying what it specified; the PROGRAMME for the")
    print("        run-up and the shaker time. This file OWNS the consequence: until")
    print("        (c) is done, the maintenance intervals driving the")
    print(f"        {sortie_rate()['n']:.2f} sorties/day figure in section 11 rest on assumed")
    print("        numbers, and section 11 says so rather than quietly averaging them.")

    print()
    print("  NOT THIS FILE'S, and recorded so the D3 list can be closed out rather")
    print("  than re-discovered: the wing-body fillet, the z/y mass coordinates, the")
    print("  belly width closure and the EW payload specification are resolved in")
    print("  `pd` section 4c; the reefing design is ACCEPTED and designed in `rec`")
    print("  section 3; skin buckling between ribs belongs to `lam`, which owns the")
    print("  rib pitch it sets.")


def _design_cruise_verdict():
    """CLOSES / DOES NOT CLOSE at the design cruise point, from the flown sortie.

    Section 7.1 flies the whole profile and reports the peak throttle demanded
    anywhere in it. Section 14 used to state the verdict as a sentence and 7.1
    computed it — so when layer 1 re-derived the cruise speed and the point
    started closing, the two halves of this file disagreed for a whole revision.
    There is now ONE test and both sections read it.
    """
    r = sortie(V_cr=V_CRUISE)
    thr = r["thr_max"]
    if thr <= 1.0:
        return (f"CLOSES: peak throttle {thr:.3f} at {V_CRUISE:.2f} m/s and "
                f"{CRUISE_ALT:,.0f} m, {1-thr:.1%} in hand at the worst moment of the "
                f"sortie. Finding U-3 is CLOSED — not by this module, but by layer 1 "
                f"deriving Vc as 0.9 Vh instead of publishing 30 m/s. The margin is "
                f"standard-day only: no hot-and-high cruise case exists anywhere in "
                f"this package")
    return (f"DOES NOT CLOSE: throttle {thr:.3f} at {V_CRUISE:.2f} m/s and "
            f"{CRUISE_ALT:,.0f} m, {thr-1:.1%} more than exists (finding U-3)")


def summary_report():
    _hdr(14, "SUMMARY — what closes, what does not")
    hw = design_hardware()
    c = mass_ceilings(hw)
    dc = density_altitude_ceiling()
    v_rng = cruise_speeds()[0]
    r = sortie(V_cr=v_rng)
    sr = sortie_rate()
    cw = crosswind_limit()
    lm = launcher_mass()
    # ── EACH ROW CARRIES ITS OWN VERDICT, AND THE COUNT BELOW READS THEM ────
    # `fails` is the test, not a label: the closing paragraph used to say "every
    # one of the four failures above" and had no way to notice one of them
    # closing. Rows that are LIMITS rather than closures (the crosswind, the
    # site, the sortie rate) carry fails=None and are not counted either way.
    _stroke_min = launch_energy(hw['m_gov'], M_SHUTTLE) / F_SHOE_LIM
    _hh = min(v_ for v_ in dc.values() if v_)
    rows = [
        ("the launcher", f"{hw['stroke']:.2f} m stroke, {hw['bore']*1000:.0f} mm bore, "
         f"{hw['V0']*1000:.0f} L at {hw['p0']/1e5:.0f} bar, "
         f"{lm['m_launcher']:.0f} kg — CLOSES, at MS "
         f"{F_SHOE_LIM/hw['f_gov']-1:+.2f} on layer 2's shoe",
         F_SHOE_LIM / hw['f_gov'] - 1 < 0.0),
        (f"layer 2's {SD_STROKE:.1f} m stroke",
         f"{'DOES NOT CLOSE' if _stroke_min > SD_STROKE else 'CLOSES'}: "
         f"{_stroke_min:.2f} m is "
         "the minimum at constant force (finding U-1)",
         _stroke_min > SD_STROKE),
        # The launcher is SIZED on the governing load-out, so its ceiling and
        # that load-out are the same number by construction. That is not a
        # closure failure, it is the absence of any growth allowance at all,
        # and it is counted as a failure because a design with zero margin at
        # the case it was sized for has nowhere to put the next kilogram.
        ("growth margin",
         f"{c['charge']:.2f} kg binding ceiling — "
         f"{c['charge']/MTOW-1:+.1%} on MTOW and {c['charge']-hw['m_gov']:+.3f} kg "
         f"({c['charge']/hw['m_gov']-1:+.2%}) on the heavy load-out. "
         + ("DOES NOT CLOSE AS A MARGIN: there is none at the load-out the "
            "launcher is sized for, because the launcher is sized ON it."
            if c['charge'] <= hw['m_gov'] + GROWTH_MARGIN_MIN else
            f"CLOSES with {c['charge']-hw['m_gov']:.2f} kg in hand at the "
            f"load-out the launcher is sized for."),
         c['charge'] <= hw['m_gov'] + GROWTH_MARGIN_MIN),
        ("hot and high",
         f"DOES NOT CLOSE above {_hh:.0f} m density "
         f"altitude — a sea-level field at "
         f"{pd.T_SL-273.15+_bisect_mass(lambda t: density_altitude(density_at(0.0, t)), _hh, 0.0, 60.0, n=40):.0f} C. "
         "The climb gate binds before the launcher does.",
         True),
        ("crosswind", f"{cw['vw']:.1f} m/s cross component — the tightest limit in the "
         "package, and tighter than rec's recovery limit", None),
        ("the design cruise point", _design_cruise_verdict(),
         sortie(V_cr=V_CRUISE)['thr_max'] > 1.0),
        ("the mission that does close",
         f"{r['radius_m']/1000:.0f} km ground radius at {v_rng:.1f} m/s with "
         f"{STORES_N} stores and 30 min on station, {r['t_total']/3600:.2f} h", False),
        ("sortie generation", f"{sr['n']:.2f} launches and {sr['n_success']:.2f} completed "
         f"missions per aircraft per day, limited by SORTIE LENGTH", None),
        ("the recovery site", f"{math.pi*recovery_footprint()['r_comp']**2/1e4:.0f} ha "
         "biased, four times that if the upwind bias is not flown", None),
        ("transport", f"{lm['L_rail']:.1f} m rail — does not fit any vehicle bed; the "
         "system needs a trailer or a second vehicle", None),
    ]
    for k, v, _f in rows:
        print(f"\n  {k.upper()}")
        print(_wrap(v, 4))
    # THE COUNT AND THE CLOSING SENTENCE ARE DERIVED FROM THE ROWS ABOVE.
    # This paragraph used to say "every one of the four failures above" and
    # "the fourth, the design cruise speed, is recovered by flying slower" —
    # beside a section 7.1 that had already shown the design cruise point
    # closing with throttle in hand. A summary that counts its own failures by
    # hand goes stale the moment one of them closes, so it counts them by
    # reading its own verdicts instead.
    fails = [k for k, _v, f in rows if f]
    n = len(fails)
    _words = {0: "no", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
    # the three the two-store fallback recovers: the launcher energy, the growth
    # ceiling and the climb gate all scale with the load-out mass. The cruise
    # point does not — it is a speed, not a mass — which is why it was always
    # counted separately.
    mass_recovered = [k for k in fails if k != "the design cruise point"]
    body = ("\nThe operations layer does not break the aeroplane; it breaks the "
            "OPERATING ENVELOPE around it. ")
    if n == 0:
        body += ("Nothing in this summary is now a failure, which is a change "
                 "large enough that it should be checked before it is believed.")
    else:
        body += (f"{_words.get(n, str(n)).capitalize()} of the rows above "
                 f"{'is' if n == 1 else 'are'} a failure "
                 f"({', '.join(fails)}), and "
                 f"{'it is' if n == 1 else 'they are'} a consequence of the same "
                 f"{MTOW/pd.MASS_BASELINE_L1-1:.0%} of mass growth. "
                 f"{len(mass_recovered)} of {n} "
                 f"{'is' if len(mass_recovered) == 1 else 'are'} recovered by the "
                 f"same fallback `mass` already identified — two stores instead "
                 f"of four.")
    body += (" THE DESIGN CRUISE POINT IS NO LONGER ON THAT LIST. It was, and this "
             "section counted it among the failures while section 7.1 was already "
             "showing it closing: layer 1 stopped publishing a cruise speed and "
             f"started deriving it, and at {V_CRUISE:.2f} m/s the sortie peaks at "
             f"{sortie(V_cr=V_CRUISE)['thr_max']:.3f} of throttle. What is recovered "
             "by flying slower is not the cruise point but the RESPONSIVENESS "
             "argument, and that trade is section 7.2's, not this one's."
             if "the design cruise point" not in fails else
             " The design cruise point is among them, and it is recovered by flying "
             "slower, which costs nothing in radius and costs everything in "
             "responsiveness.")
    print(_wrap(body, 2))
    return rows


def main():
    print("=" * 92)
    print("FISCHER 26-M — OPERATIONS: LAUNCH, MISSION, BASING AND SUPPORT")
    print("=" * 92)
    print(f"  MTOW {MTOW:.2f} kg (mid load-out) | empty {M_EMPTY:.2f} kg |"
          f" fuel {FUEL:.2f} kg | {STORES_N} x {STORE_M:.1f} kg stores")
    print(f"  every number below is computed by this file or imported from the module")
    print(f"  that computed it; nothing from layers 1-2 is retyped.")
    constraints_report()
    source_trade_report()
    launcher_report()
    release_report()
    installation_report()
    growth_report()
    mission_report()
    trade_report()
    site_report()
    logistics_report()
    sortie_report()
    upstream_report()
    assumptions_report()
    orphan_report()
    summary_report()
    selfcheck()
    print()


if __name__ == "__main__":
    main()
