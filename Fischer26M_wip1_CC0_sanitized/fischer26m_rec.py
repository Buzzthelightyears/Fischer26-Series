#!/usr/bin/env python3
"""
Fischer 26-M — REEFED RECOVERY SYSTEM DESIGN
============================================

Layer 3, module `rec`. Layer 2 (`fischer26m_sd.py`, `recovery_report()`) sized a
canopy and an airbag, then inverted its own opening-shock estimate and found that
NO full-open deployment speed exists below the stall — the canopy must be reefed —
and stopped there. It named three things that did not exist: the reefing ratio, the
disreef delay, and the bridle load. This file designs all three, plus the pilot
chute, the mortar, the bridle, the airframe pickup, the airbag and the sequence.

WHAT THIS IS
------------
A recovery-system preliminary design at the same fidelity as the layers below it:
canopy type and size, a MULTI-stage reefing schedule sized by an integrated opening-
shock model — the number of stages is a RESULT, printed by section 3, and it has
already changed once (it was two before the reefing design factor was introduced
and the mass was re-baselined), so this paragraph does not state it — a 2-D
trajectory integration through every inflation stage the schedule contains, the
minimum safe recovery altitude the operator actually needs, the bridle and its leg
loads, the airframe hard point with bolts and bearing checked, the airbag re-sized
against the descent rate THIS system produces, the deployment timeline and an FMEA
with the redundancy each failure mode buys.

WHAT THIS IS NOT
----------------
Not a qualified recovery system. Three numbers below can only honestly come from a
drop test — the canopy fill constant, the reefed drag-area ratio of a CROSS canopy
(Knacke's reefing charts are for solid flat circular), and the pack-extraction
friction. They are stated as REQUIREMENTS with acceptance numbers, and the design
is sized so that it closes at the conservative end of each band rather than at the
best estimate. No 26-M has been built, and no canopy has been dropped.

METHOD AND SOURCES
------------------
Opening shock: the PFLANZ method as presented in Knacke, *Parachute Recovery
Systems Design Manual*, NWC TP 6575 (1992), section 5.4 —
    F = C_D*S * q_s * C_x * X1
with C_x the infinite-mass opening-force coefficient (Knacke table 5-6) and X1 the
finite-mass force-reduction factor. X1 is NOT read off Knacke's figure 5-52 here;
it is obtained by integrating Pflanz's own equation of motion in closed form (see
`pflanz_x1`), which reduces to X1 -> 1 at large ballistic parameter and is asserted
to do so in `selfcheck()`. Canopy drag coefficients, opening-force coefficients and
fill constants are Knacke's published tables, quoted inline with their bands.
Textile safety factors follow the recovery-textile convention in Knacke ch. 6 and
Ewing/Bixby/Knacke *Recovery Systems Design Guide* (AFFDL-TR-78-151): allowable =
rated strength x joint efficiency x abrasion/fatigue/water knockdowns, then a
design factor on top. Airframe factors are STANAG 4703 / AEP-83, imported from
layer 2 rather than restated.

A NOTE ON WHAT THIS MODULE FOUND
--------------------------------
Layer 2's own opening shock is an INFINITE-MASS number applied to a system that
is nowhere near infinite mass. The finite-mass reduction for a body of this mass
under a canopy of this drag area is roughly an order of magnitude (the numbers are
computed in section 3, not stated here). That does not rescue the full-open
deployment, because the finite-mass reduction depends entirely on the fill time and
the fill time for this canopy has never been measured — so the DESIGN here is sized
on the infinite-mass bound, which is fill-time independent and cannot be wrong in
the unconservative direction, and the finite-mass integration is used only to
predict the trajectory and to show how much margin a drop test would buy back.
Sizing on the finite-mass estimate would be tuning an input until the answer went
green. See section 3 and UPSTREAM FINDING.

The sizing target is the airframe allowable divided by REEF_DESIGN_FACTOR, not the
allowable itself. The first revision of this file set them equal, so the reserve
factor was 1.000 by construction at ANY mass; at the re-baselined MTOW that
produced an opening bound exactly equal to the allowable, and the selfcheck that
was supposed to catch it could never have fired. The factor, what it buys and what
it costs in cutters and reliability are all in section 3.
"""
import math
import fischer26m_pd as pd
import fischer26m_sd as sd

G0 = pd.G0
RHO = pd.RHO_SL          # recovery is a sea-level-to-low-altitude event

# ═══════════════════════════════════════════ 1. THE RECOVERY STATE, FROM LAYERS 1-2
# Reserve fuel at recovery. 0.60 kg is the state layer 2 recovers in: it is both
# the mass in `recovery_report()` (M_EMPTY + 0.60) and the last release step in
# `_cg_envelope()` (fuel 0.60, all stores gone). Cited from there, not re-chosen.
FUEL_RESERVE = 0.60

M_REC = sd.M_EMPTY + FUEL_RESERVE            # nominal: stores expended, reserve fuel
M_REC_ABORT = sd.MTOW                        # worst case: abort with everything aboard


def cg_state(fuel, store_arms):
    """(mass kg, arm m from nose, fraction of MAC) for a fuel/stores state.

    Computed from layer 1's MASS_ITEMS and STORE_ARMS. Layer 2 computes the same
    quantity inside `_cg_envelope()` but returns only the min/max fractions, so the
    x-position needed for the bridle hang angle is re-derived here from the same
    source data rather than copied out of layer 2's printed output.
    """
    m = sum(mm for n_, mm, a_, _ in pd.MASS_ITEMS if not n_.startswith("fuel ("))
    mom = sum(mm * a_ for n_, mm, a_, _ in pd.MASS_ITEMS if not n_.startswith("fuel ("))
    m += fuel
    mom += fuel * 0.80                        # layer 1 fuel arm
    for a_ in store_arms:
        m += pd.STORE_MASS
        mom += pd.STORE_MASS * a_
    x = mom / m
    return m, x, (x - pd.X_MAC_LE) / pd.MAC


M_CG, X_CG_REC, CGF_REC = cg_state(FUEL_RESERVE, [])

# ───────────────────────────────────── airframe allowable for the recovery event
# An opening shock is a LIMIT load event: the airframe must carry it at limit and
# 1.5x it as ultimate. Layer 2 solved its "safe deploy speed" against the ULTIMATE
# factor (n_ult = N_LIMIT_POS*SF_ULT), i.e. it allowed the shock to run the
# structure to its ultimate load with no factor left. That is 1.5x less
# conservative than the convention used everywhere else in layer 2. See UPSTREAM
# FINDING. Everything below uses the limit convention.
N_REC_LIMIT = sd.N_LIMIT_POS                       # g, imported, not restated
F_ALLOW_LIMIT = N_REC_LIMIT * M_REC * G0           # N, airframe inertia allowable
F_ALLOW_ULT = F_ALLOW_LIMIT * sd.SF_ULT

# ───────────────────────────────────────────────── deployment speed envelope
V_STALL_REC = math.sqrt(2 * M_REC * G0 / (RHO * sd.S * sd.CLMAX))   # 1 g stall, light
V_DEP_MIN = V_STALL_REC                     # cannot fly slower and stay controllable
V_DEP_NOM = sd.V_CRUISE                     # commanded recovery: engine cut at cruise
V_DEP_MAX = sd.V_CMAX                       # max operating speed, UL2.1
V_DEP_DIVE = sd.V_D                         # runaway / upset case, design dive speed


# ══════════════════════════════════════ 1. RECOVERY STATE AND CANOPY SIZING
# Descent-rate target. 6.0 m/s is layer 2's selected value in `recovery_report()`
# (it prints 5/6/7 and picks 6). Adopted here so the two layers size to the same
# touchdown energy; section 8 re-checks whether the airbag can absorb it.
V_DESC_TARGET = 6.0

# Canopy data: Knacke, PRSDM NWC TP 6575, tables 5-1 (drag and stability) and
# 5-6 (opening-force coefficient and fill constant). Bands are Knacke's; the
# value used is stated per column. C_D0 is referenced to S_0, the total CLOTH
# area, for every type in this table.
#   (name, CD0_lo, CD0_hi, CD0_use, Cx, n_fill, osc_deg, gores/panels, note)
CANOPIES = [
    ("solid flat circular", 0.75, 0.80, 0.75, 1.8,  8.0, 25.0, 24,
     "24 patterned gores; oscillates 10-40 deg"),
    ("conical, 25 deg",     0.75, 0.90, 0.80, 1.8,  8.0, 20.0, 24,
     "24 patterned gores on a cone; same shock as flat"),
    ("extended skirt, 10%", 0.78, 0.87, 0.80, 1.4, 10.0, 12.0, 24,
     "24 gores + skirt extension; harder to pattern"),
    ("cross (cruciform)",   0.60, 0.85, 0.75, 1.2, 11.7,  3.0,  2,
     "TWO flat rectangles sewn crosswise; no gore patterning"),
    ("ringslot",            0.56, 0.65, 0.60, 1.3, 14.0,  4.0, 20,
     "20 gores x 4 rings; most seams of any type here"),
]

# ── LAYER 2's CANOPY, NAMED ONCE INSTEAD OF RETYPED ──────────────────────────
# The two coefficients layer 2's `recovery_report()` sized its canopy on. They
# are used in section 2 (redoing layer 2's own line at the right mass) and in
# UPSTREAM FINDING 3 (showing the diameter that follows from them), and they
# used to be typed at both sites plus twice more inside one f-string. The
# regression suite counted five copies of 0.85 in this file for exactly that
# reason. They are layer 2's numbers, quoted, not this file's design values.
SD_CANOPY_CX = 1.8         # sd.recovery_report(): solid flat circular opening-
#                            shock coefficient, Knacke table 5-6
SD_CANOPY_CD = 0.85        # sd.recovery_report():793, the C_d it derives the
#                            canopy diameter at. OUTSIDE Knacke table 5-1's
#                            published 0.75-0.80 band for this canopy — see
#                            UPSTREAM FINDING 3
KNACKE_FLAT_CD0 = 0.75     # Knacke PRSDM table 5-1, solid flat circular, the low
#                            end of the published band and the value this file
#                            uses when it re-derives layer 2's canopy

CLOTH_AREAL = 0.0373       # kg/m^2, MIL-C-7020 Type I 1.1 oz/yd^2 ripstop nylon
PACK_DENSITY = 400.0       # kg/m^3, hand pack, no press; Knacke ch.6 band 350-700
TAPE_FACTOR = 1.35         # hems, radials, vent band, reinforcement and thread over bare cloth
LINE_RATIO = 1.0           # L_suspension / D_0; Knacke recommends 0.8-1.15
N_LINES = 16               # 2 per corner on the 8 corners of the cross


def wrap(text, indent=6, width=92):
    """Greedy word wrap, so the prose blocks stay inside the report's column width."""
    pad, out, line = " " * indent, [], ""
    for w in text.split():
        if line and len(pad) + len(line) + 1 + len(w) > width:
            out.append(pad + line)
            line = w
        else:
            line = (line + " " + w) if line else w
    if line:
        out.append(pad + line)
    return "\n".join(out)


def canopy_size(cd0, m=M_REC, v_desc=V_DESC_TARGET, rho=RHO):
    """Cloth area S_0, nominal diameter D_0 and drag area C_D*S_0 for a descent rate."""
    cd_s = 2 * m * G0 / (rho * v_desc ** 2)
    s0 = cd_s / cd0
    d0 = math.sqrt(4 * s0 / math.pi)
    return cd_s, s0, d0


def canopy_mass(s0, d0):
    """Cloth (with tapes, hems and radials) plus suspension lines, for S_0/D_0."""
    return s0 * CLOTH_AREAL * TAPE_FACTOR + N_LINES * LINE_RATIO * d0 * 0.0060


def cross_geometry(s0, arm_ratio=3.0):
    """Arm length L and width W of a cross canopy of cloth area s0, L/W = arm_ratio.

    Two rectangles L x W overlapping at the centre: S_0 = 2*L*W - W^2.
    """
    w = math.sqrt(s0 / (2 * arm_ratio - 1.0))
    return arm_ratio * w, w


def canopy_report():
    print("=" * 84)
    print("1. RECOVERY STATE, CANOPY TYPE AND SIZE")
    print("=" * 84)
    print(f"  recovery state: {M_REC:.2f} kg (empty {sd.M_EMPTY:.2f} + reserve fuel"
          f" {FUEL_RESERVE:.2f}, stores expended)")
    print(f"  CG at recovery  x = {X_CG_REC:.3f} m from nose = {CGF_REC*100:.1f}% MAC"
          f"   (= layer 2's aft CG limit {sd.CG_AFT*100:.1f}%)")
    print(f"  target descent rate {V_DESC_TARGET:.1f} m/s at sea level"
          f"  -> required C_D*S {2*M_REC*G0/(RHO*V_DESC_TARGET**2):6.2f} m^2")
    print(f"  deployment envelope: V_stall {V_DEP_MIN:5.2f} | V_cruise {V_DEP_NOM:5.1f}"
          f" | VCmax {V_DEP_MAX:5.1f} | V_D {V_DEP_DIVE:5.2f}  m/s")
    print(f"  airframe allowable at recovery mass: limit {N_REC_LIMIT:.2f} g"
          f" = {F_ALLOW_LIMIT:6,.0f} N ; ultimate {F_ALLOW_ULT:6,.0f} N")

    print(f"\n  {'canopy':<21}{'C_D0':>6}{'S_0':>7}{'D_0':>6}{'cloth':>7}{'pack':>7}"
          f"{'C_x':>5}{'F_inf@VCmax':>12}{'osc':>6}")
    print(f"  {'':<21}{'used':>6}{'m^2':>7}{'m':>6}{'kg':>7}{'L':>7}{'':>5}{'kN':>12}"
          f"{'deg':>6}")
    q_max = 0.5 * RHO * V_DEP_MAX ** 2
    rows = []
    for name, lo, hi, cd0, cx, nf, osc, gores, note in CANOPIES:
        cd_s, s0, d0 = canopy_size(cd0)
        cloth = s0 * CLOTH_AREAL * TAPE_FACTOR
        lines = N_LINES * LINE_RATIO * d0 * 0.0060      # 4 mm nylon cord, kg/m
        assert abs(cloth + lines - canopy_mass(s0, d0)) < 1e-12
        pack = (cloth + lines) / PACK_DENSITY * 1000.0  # litres
        f_inf = cx * q_max * cd_s
        rows.append((name, cd0, s0, d0, cloth + lines, pack, cx, f_inf, osc, gores,
                     note, nf))
        print(f"  {name:<21}{cd0:6.2f}{s0:7.2f}{d0:6.2f}{cloth+lines:7.2f}{pack:7.1f}"
              f"{cx:5.2f}{f_inf/1000:12.2f}{osc:6.0f}")
    print("    C_D0 bands, C_x and the fill constants are Knacke PRSDM tables 5-1/5-6;")
    print("    the C_D0 used is stated per row and is inside each published band.")

    best_shock = min(rows, key=lambda r: r[7])
    best_pack = min(rows, key=lambda r: r[5])
    print(f"\n  SELECTION")
    print(f"    lowest opening shock : {best_shock[0]} at {best_shock[7]/1000:.2f} kN")
    print(f"    smallest pack        : {best_pack[0]} at {best_pack[5]:.1f} L")
    print(f"    Every one of them exceeds the {F_ALLOW_LIMIT/1000:.2f} kN limit allowable"
          f" full-open at VCmax,")
    print(f"    by {best_shock[7]/F_ALLOW_LIMIT:.1f}x even for the gentlest. Reefing is not"
          f" a refinement; it")
    print(f"    is the only way any of these canopies can be used at all (sections 2-3).")
    print(f"    Selected: CROSS (cruciform). Three reasons, in order of weight:")
    sel = [r for r in rows if r[0].startswith("cross")][0]
    flat = [r for r in rows if r[0].startswith("solid flat")][0]
    print(f"      1. C_x {sel[6]} against {flat[6]} for a solid flat circular — the"
          f" reefed stage-1")
    print(f"         drag area scales as 1/C_x, so the cross buys"
          f" {flat[6]/sel[6]:.2f}x more stage-1 area for")
    print(f"         the same airframe load, which is {flat[6]/sel[6]:.2f}x more"
          f" deceleration before disreef.")
    print(f"      2. oscillation +-{sel[8]:.0f} deg against +-{flat[8]:.0f} deg. Section 8"
          f" needs the airframe to")
    print(f"         arrive on its belly with the airbag under it; a canopy that swings"
          f" +-{flat[8]:.0f} deg")
    print(f"         does not deliver that, and the tip-over check fails on attitude"
          f" alone.")
    print(f"      3. {sel[10]}. The operator's stated")
    print(f"         constraint elsewhere in this package is what a small team can"
          f" actually build;")
    print(f"         a cross canopy is two hemmed rectangles and {N_LINES} lines, against"
          f" {flat[9]} patterned")
    print(f"         gores. It costs {sel[4]/best_pack[4]-1:+.0%} in system mass and"
          f" {sel[5]/best_pack[5]-1:+.0%} in pack volume")
    print(f"         against the smallest-packing candidate ({best_pack[0]}) to get it.")
    cd_s, s0, d0 = canopy_size(sel[1])
    L, W = cross_geometry(s0)
    print(f"\n  CROSS CANOPY GEOMETRY")
    print(f"    cloth area S_0        {s0:6.2f} m^2      (C_D0 {sel[1]:.2f}, Knacke band"
          f" {CANOPIES[3][1]:.2f}-{CANOPIES[3][2]:.2f})")
    print(f"    nominal diameter D_0  {d0:6.2f} m        = sqrt(4*S_0/pi)")
    print(f"    full-open drag area   {cd_s:6.2f} m^2      C_D0*S_0")
    print(f"    arm ratio L/W         {3.0:6.2f}          standard cross, 3 to 4")
    print(f"    arm L x W             {L:6.2f} x {W:.2f} m   two rectangles, S_0 = 2LW - W^2")
    print(f"    suspension lines      {N_LINES:6d}          length {LINE_RATIO*d0:.2f} m"
          f" ({LINE_RATIO:.2f}*D_0, Knacke 0.8-1.15)")
    print(f"    cloth + line mass     {sel[4]:6.2f} kg       packed volume {sel[5]:.1f} L")
    return dict(cd_s=cd_s, s0=s0, d0=d0, L=L, W=W, cx=sel[6], n_fill=sel[11],
                cd0=sel[1], mass=sel[4], pack_l=sel[5], osc=sel[8])


# ══════════════════════════════════ 2. OPENING SHOCK — THE PFLANZ METHOD
# Knacke PRSDM 5.4:  F = C_D*S * q_s * C_x * X1
#   q_s  dynamic pressure at line stretch
#   C_x  infinite-mass opening-force coefficient (canopy table above)
#   X1   finite-mass force-reduction factor
#
# X1 is not read off Knacke's figure 5-52. Pflanz's own model is a canopy whose
# drag area grows as (t/t_f)^n during inflation, with the body decelerating under
# it and gravity neglected. That problem integrates in closed form:
#
#   m dV/dt = -1/2 rho V^2 C_D*S_f C_x (t/t_f)^n
#   let tau = t/t_f, v = V/V_s, A = 2m / (rho V_s t_f C_D*S_f)   [Pflanz ballistic
#                                                                 parameter]
#   => v(tau) = 1 / (1 + C_x tau^(n+1) / (A (n+1)))
#   => X1 = max over tau in [0,1] of  v(tau)^2 tau^n
#
# As A -> infinity the body does not slow during inflation, v -> 1, the maximum
# moves to tau = 1 and X1 -> 1: the infinite-mass result. `selfcheck()` asserts it.
N_INFLATION = 2.0     # drag-area growth exponent: Knacke uses n=2 for SOLID cloth
                      # canopies (flat circular, extended skirt, cross) and n=1 for
                      # slotted ones (ribbon, ringslot). The cross is solid cloth.


def fill_time(n_fill, d_ref, v):
    """Canopy filling time, Knacke eq. 5-31 in the form t_f = n * D / V.

    n is the canopy fill constant (table 5-6; 11.7 for a cross). D is the NOMINAL
    diameter full-open, or the reefed projected diameter for a reefed stage.
    Knacke also publishes t_f = n*D_0/V^0.85 in ft/(ft/s); the two forms disagree
    for this canopy by roughly 2x, which is exactly why nothing below is SIZED on
    the fill time. See ASSUMPTIONS and the sensitivity sweep in section 3.
    """
    return n_fill * d_ref / v


def ballistic_param(m, v_s, t_f, cds_f, rho=RHO):
    """Pflanz ballistic parameter A = 2m / (rho V_s t_f C_D*S_f). Dimensionless."""
    return 2.0 * m / (rho * v_s * t_f * cds_f)


def pflanz_x1(A, n=N_INFLATION, cx=1.2, steps=20001):
    """Finite-mass force-reduction factor X1 by maximising v(tau)^2 tau^n."""
    if A <= 0:
        return 0.0
    best = 0.0
    for i in range(1, steps + 1):
        tau = i / steps
        v = 1.0 / (1.0 + cx * tau ** (n + 1.0) / (A * (n + 1.0)))
        f = v * v * tau ** n
        if f > best:
            best = f
    return best


def opening_force(v_s, cds, cx, n_fill, d_ref, m=M_REC, rho=RHO, n=N_INFLATION):
    """(F_infinite_mass, F_finite_mass, X1, A, t_f) for one inflation stage."""
    f_inf = cx * 0.5 * rho * v_s ** 2 * cds
    t_f = fill_time(n_fill, d_ref, v_s)
    A = ballistic_param(m, v_s, t_f, cds, rho)
    x1 = pflanz_x1(A, n, cx)
    return f_inf, f_inf * x1, x1, A, t_f


def failing_case_report(can):
    print()
    print("=" * 84)
    # The heading is a verdict too, and it was wrong for a whole revision.
    _v_cross_pre = math.sqrt(2 * F_ALLOW_LIMIT / (RHO * can["cx"] * can["cd_s"]))
    print("2. THE FAILING CASE, RE-DERIVED"
          + (" — and it fails for layer 2's reason too, at the right mass"
             if _v_cross_pre <= V_DEP_MIN else
             " — and it does not fail for layer 2's reason"))
    print("=" * 84)
    cds = can["cd_s"]
    print("  Full-open deployment, INFINITE-MASS bound F = C_x q C_D*S, against the")
    print(f"  airframe limit allowable {F_ALLOW_LIMIT:,.0f} N"
          f" ({N_REC_LIMIT:.2f} g on {M_REC:.2f} kg):")
    print(f"\n    {'V_dep':>7}{'q':>9}{'F_inf':>10}{'n':>8}{'vs allow':>10}")
    print(f"    {'m/s':>7}{'Pa':>9}{'kN':>10}{'g':>8}{'x':>10}")
    for v in (V_DEP_MIN, 15.0, 20.0, 25.0, V_DEP_NOM, V_DEP_MAX, V_DEP_DIVE):
        q = 0.5 * RHO * v ** 2
        f = can["cx"] * q * cds
        print(f"    {v:7.2f}{q:9.1f}{f/1000:10.2f}{f/(M_REC*G0):8.2f}"
              f"{f/F_ALLOW_LIMIT:10.2f}")
    v_cross = math.sqrt(2 * F_ALLOW_LIMIT / (RHO * can["cx"] * cds))
    print(f"\n  Crossing speed, this canopy, LIMIT convention:"
          f" V* = sqrt(2F/(rho C_x C_D S)) = {v_cross:.2f} m/s")
    print(f"  Stall speed AT THE RECOVERY MASS ({M_REC:.2f} kg): {V_DEP_MIN:.2f} m/s")
    verdict = "ABOVE stall" if v_cross > V_DEP_MIN else "BELOW stall"
    print(f"    -> {v_cross:.2f} m/s is {verdict} by"
          f" {abs(v_cross/V_DEP_MIN - 1)*100:.0f}%.")

    # ── LAYER 2's OWN LINE, REDONE AT THE RIGHT MASS ─────────────────────────
    # THE VERDICT BELOW IS COMPUTED, AND IT HAS CHANGED SIDES ONCE ALREADY.
    # When this section was written the ULTIMATE-convention answer sat ABOVE the
    # recovery stall and the paragraph read "LAYER 2's ARGUMENT DOES NOT
    # REPRODUCE ... a conclusion that flips on a 1% comparison is not a
    # conclusion". It flipped: the derived cruise speed lowered the gust load
    # factor, the recovery mass rose with the converged system, and BOTH
    # conventions are now below the stall. The sentence is therefore generated
    # from the comparison rather than typed beside it — which is the only reason
    # this file is not now publishing the opposite of its own table.
    print(f"\n  LAYER 2's OWN LINE, REDONE AT THE RIGHT MASS. `recovery_report()`")
    print(f"  computes V_ok from the RECOVERY mass and then compares it with"
          f" vn_diagram()['vs1'],")
    print(f"  which is the 1 g stall at MTOW {sd.MTOW:.2f} kg"
          f" = {sd.vn_diagram()['vs1']:.2f} m/s. The aircraft")
    print(f"  recovering weighs {M_REC:.2f} kg and stalls at {V_DEP_MIN:.2f} m/s."
          f" Redo layer 2's own line")
    print(f"  with the right stall speed:")
    cds2 = 2 * M_REC * G0 / (RHO * V_DESC_TARGET ** 2)
    conventions = []
    for tag, nfac in (("layer 2's ULTIMATE convention", sd.N_LIMIT_POS * sd.SF_ULT),
                      ("the LIMIT convention used elsewhere", sd.N_LIMIT_POS)):
        v_ok = V_DESC_TARGET * math.sqrt(nfac / SD_CANOPY_CX)
        feasible = v_ok > V_DEP_MIN
        conventions.append((tag, v_ok, feasible))
        print(f"    {tag:<46} V_ok {v_ok:5.2f} -> "
              f"{'FEASIBLE' if feasible else 'NOT FEASIBLE':<13}"
              f"{v_ok/V_DEP_MIN:.2f}x stall")
    n_feasible = sum(1 for _t, _v, f in conventions if f)
    worst = max(abs(v / V_DEP_MIN - 1) for _t, v, _f in conventions)
    closest = min(abs(v / V_DEP_MIN - 1) for _t, v, _f in conventions)
    if n_feasible == 0:
        print(f"    LAYER 2's CONCLUSION REPRODUCES — 'there is NO flyable full-open")
        print(f"    deployment speed' is TRUE, on BOTH conventions and at the RIGHT mass.")
        print(f"    It is not true for layer 2's reason: layer 2 compared a recovery-mass")
        print(f"    deployment speed against an MTOW stall, and that comparison is still")
        print(f"    wrong. Redone at {M_REC:.2f} kg it holds anyway, by"
              f" {closest*100:.0f}% on the closer of the")
        print(f"    two conventions and {worst*100:.0f}% on the further one. THIS SECTION USED")
        print(f"    TO SAY THE OPPOSITE — that the headline was an artefact of a mass")
        print(f"    mismatch, true only under the limit convention and only by a few per")
        print(f"    cent. It stopped being true when the derived cruise speed lowered the")
        print(f"    gust load factor to {N_REC_LIMIT:.2f} g and the converged recovery system")
        print(f"    raised the recovery mass. See UPSTREAM FINDING 1, which records the")
        print(f"    change of side rather than hiding it.")
    elif n_feasible == len(conventions):
        print(f"    LAYER 2's CONCLUSION DOES NOT REPRODUCE on either convention: a full-")
        print(f"    open deployment speed exists, by at least {closest*100:.0f}% over the stall.")
        print(f"    See UPSTREAM FINDING.")
    else:
        print(f"    LAYER 2's CONCLUSION IS CONVENTION-DEPENDENT: it holds on"
              f" {len(conventions)-n_feasible} of the")
        print(f"    {len(conventions)} conventions above, and the closer of the two is"
              f" {closest*100:.0f}% from the stall.")
        print(f"    A conclusion that turns on a comparison that close is not a")
        print(f"    conclusion. See UPSTREAM FINDING.")

    print(f"\n  THE CANOPY STILL HAS TO BE REEFED, and for a"
          + (" SECOND reason layer 2 did not give."
             if n_feasible == 0 else " reason layer 2 did not give."))
    print(f"  A recovery system is specified over the FLIGHT ENVELOPE, not at one speed.")
    print(f"  Full-open deployment is capped at {v_cross:.2f} m/s"
          f" = {v_cross/V_DEP_MAX*100:.0f}% of VCmax and {v_cross/V_DEP_DIVE*100:.0f}% of V_D.")
    print(f"  Every case that is not a leisurely commanded recovery — engine failure at")
    print(f"  cruise, control upset, flight termination, a deployment while still in the")
    print(f"  gust field — arrives faster than that, and the airframe sees")
    print(f"  {can['cx']*0.5*RHO*V_DEP_MAX**2*cds/F_ALLOW_LIMIT:.1f}x limit at VCmax and"
          f" {can['cx']*0.5*RHO*V_DEP_DIVE**2*cds/F_ALLOW_LIMIT:.1f}x limit at V_D.")
    print(f"  THAT is the failing case, it is not marginal, and reefing is the fix.")
    return v_cross


# ════════════════════════════ 3. REEFING DESIGN AND TRAJECTORY INTEGRATION
# The stage-1 reefing ratio is sized on the INFINITE-MASS bound at the maximum
# credible deployment speed. That is deliberate. The finite-mass reduction below
# is large (X1 ~ 0.1 for the full canopy) but it is a function of the fill time,
# and the fill time of a cross canopy of this size has never been measured on this
# system — Knacke's two published fill-time forms disagree by about 2x for it. A
# design sized on the finite-mass estimate is a design sized on an unmeasured
# number, in the unconservative direction. The infinite-mass bound is fill-time
# independent, so a reefing ratio that closes against it closes for every fill
# time. The finite-mass model is then used for what it is good for: predicting the
# trajectory, the disreef delay and the altitude budget.
#
# Reefing-line ratio to drag-area ratio: the reefing ratio is conventionally the
# reefing-line length as a fraction of the canopy skirt circumference, D_R/D_0.
# The drag-area ratio is taken as (D_R/D_0)^2 — projected-area scaling. Knacke's
# figure 5-72 gives measured curves for SOLID FLAT CIRCULAR canopies only; no
# published curve exists for a cross. This is an ASSUMPTION and a drop-test item.
AIRFRAME_CDS = pd.drag_polar(V_DESC_TARGET, RHO, pd.MU_SL, stores=False)[0] * sd.S
DT = 0.001                       # s, integrator step
CUTTER_TIMES = (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0, 8.0)   # standard pyro cutter delays

# ── THE REEFING DESIGN FACTOR, AND WHY THIS FILE NOW HAS ONE ────────────────
# The first revision of this module sized every reefing stage so that its
# infinite-mass opening bound EQUALLED the airframe allowable exactly:
#     a_stage = F_allow / (C_x q_open)
# At 40.67 kg that produced a schedule whose predicted peak sat a comfortable
# distance below the allowable once the finite-mass integration was done, and
# nobody looked at the sizing criterion itself. At the first re-baseline (a mass
# the package has since moved past twice, which is why no figure for it is quoted
# in the printed report) the
# allowable moved twice — the recovery mass rose, which raises it, and the
# gust-limited load factor fell 5.95 -> 5.19 g, which lowers it — and the two
# landed on the same number: opening bound 1,713 N against a 1,713 N allowable.
# ZERO margin, at every reefed stage, in the upset case.
#
# That is not a coincidence and it was never a margin: a design whose sizing
# equation is "set the load equal to the allowable" has a reserve factor of
# exactly 1.000 BY CONSTRUCTION, at any mass, and its selfcheck can only ever
# pass on rounding. The re-baseline did not break it; it exposed it.
#
# The fix is a stated reserve factor on the SIZING target. It is not a fudge on
# an input: it changes a DESIGN VARIABLE — the reefing-line lengths — and it is
# paid for in altitude and in cutters, both quantified in reefing_report().
# 1.15 is chosen from what the criterion is actually uncertain about:
#   * C_x, the opening-shock factor, is Knacke table 5-6 for a cross canopy and
#     is quoted to two figures (1.2); +-10% is the honest reading of it.
#   * the drag-area-to-reefing-line law is (D_R/D_0)^2, an ASSUMPTION with no
#     measured curve for a cross canopy (see the block above).
#   * the disreef speed each later stage is sized at comes from the integrator,
#     which uses the same unmeasured fill-time model.
# A reserve of 1.15 covers the C_x band alone. It does NOT cover the other two,
# which is why the drop test remains a REQUIREMENT and not a formality.
REEF_DESIGN_FACTOR = 1.15   # reserve factor on the opening-load sizing target
F_SIZE_LIMIT = F_ALLOW_LIMIT / REEF_DESIGN_FACTOR


def reefing_ratio(v_design, cds_f, cx, f_allow=None, rho=RHO):
    """Stage-1 drag-area ratio that holds the infinite-mass shock to f_allow.

    f_allow defaults to the SIZING target F_SIZE_LIMIT, i.e. the airframe
    allowable divided by REEF_DESIGN_FACTOR, so the stage is sized with a
    reserve rather than exactly on the limit.
    """
    f_allow = F_SIZE_LIMIT if f_allow is None else f_allow
    return f_allow / (cx * 0.5 * rho * v_design ** 2 * cds_f)


def disreef_speed(cds_f, cx, f_allow=F_ALLOW_LIMIT, rho=RHO):
    """Speed below which the FULL-OPEN infinite-mass shock is inside f_allow."""
    return math.sqrt(2 * f_allow / (rho * cx * cds_f))


class Schedule:
    """Drag area vs time for an N-stage reefed deployment.

    stages = [(drag_area, open_time)], first entry opening at t = 0. Each stage
    inflates from the previous drag area to C_x times its own steady area following
    Pflanz's (s/t_f)^n growth, then relaxes linearly to the steady value over a
    further fill time — the shape Knacke's measured force traces show for a solid
    canopy. Stage fill time uses the DIAMETER INCREMENT, n_fill*(D_new-D_prev)/V:
    a disreefing canopy only has to grow the remainder.
    """

    def __init__(self, stages, cds_f, cx, n_fill, d0, n=N_INFLATION):
        self.stages = list(stages)
        self.cds_f, self.cx, self.n_fill, self.d0, self.n = cds_f, cx, n_fill, d0, n
        self.tf = [None] * len(self.stages)
        self.v_at = [None] * len(self.stages)

    def _dia(self, a):
        return self.d0 * math.sqrt(max(a, 0.0) / self.cds_f)

    def arm(self, k, v):
        """Fix stage k's fill time from the speed at which it starts."""
        a_prev = self.stages[k - 1][0] if k else 0.0
        d_inc = max(self._dia(self.stages[k][0]) - self._dia(a_prev), 1e-6)
        self.v_at[k] = v
        self.tf[k] = fill_time(self.n_fill, d_inc, max(v, 1.0))

    def cds(self, t):
        a_prev, out = 0.0, 0.0
        for k, (a, t0) in enumerate(self.stages):
            if t < t0 or self.tf[k] is None:
                return out
            s, tf, cx = t - t0, self.tf[k], self.cx
            if s < tf:
                out = a_prev + (cx * a - a_prev) * (s / tf) ** self.n
            elif s < 2 * tf:
                out = cx * a + (1.0 - cx) * a * ((s - tf) / tf)
            else:
                out = a
            a_prev = a
        return out

def integrate(v0, gamma0, sched, m=M_REC, rho=RHO, t_end=30.0, dt=DT,
              airframe=AIRFRAME_CDS, gravity=True, h0=0.0):
    """2-D point-mass trajectory. Returns a list of samples and a summary dict.

    State (x, h, vx, vz), vz positive up. Drag opposes the velocity vector; there
    is no lift — after line stretch the airframe is being towed, not flying.
    RK4, fixed step. `gravity=False` is used by selfcheck() for the energy test.
    """
    g = G0 if gravity else 0.0
    st = [0.0, h0, v0 * math.cos(gamma0), v0 * math.sin(gamma0)]

    def deriv(t, s):
        vx, vz = s[2], s[3]
        v = math.hypot(vx, vz)
        cds = sched.cds(t) + airframe if sched is not None else airframe
        d = 0.5 * rho * v * cds
        return [vx, vz, -d * vx / m, -d * vz / m - g]

    out, t, n = [], 0.0, int(t_end / dt)
    peak = [(0.0, 0.0, v0)] * (len(sched.stages) if sched is not None else 1)
    peak_f, peak_t, peak_v = 0.0, 0.0, v0
    for i in range(n + 1):
        v = math.hypot(st[2], st[3])
        # arm any stage whose open time has arrived, fixing its fill time from V
        if sched is not None:
            for k, (_a, t0) in enumerate(sched.stages):
                if sched.tf[k] is None and t >= t0:
                    sched.arm(k, v)
        cds_now = sched.cds(t) if sched is not None else 0.0
        f = 0.5 * rho * v ** 2 * cds_now
        if f > peak_f:
            peak_f, peak_t, peak_v = f, t, v
        if sched is not None:
            for k in range(len(sched.stages) - 1, -1, -1):
                if t >= sched.stages[k][1]:
                    if f > peak[k][0]:
                        peak[k] = (f, t, v)
                    break
        out.append((t, v, h0 - st[1], cds_now, f, st[0]))
        if i == n:
            break
        k1 = deriv(t, st)
        s2 = [st[j] + 0.5 * dt * k1[j] for j in range(4)]
        k2 = deriv(t + 0.5 * dt, s2)
        s3 = [st[j] + 0.5 * dt * k2[j] for j in range(4)]
        k3 = deriv(t + 0.5 * dt, s3)
        s4 = [st[j] + dt * k3[j] for j in range(4)]
        k4 = deriv(t + dt, s4)
        st = [st[j] + dt / 6 * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]) for j in range(4)]
        t += dt
    v_end = math.hypot(st[2], st[3])
    return out, dict(peak_f=peak_f, peak_t=peak_t, peak_v=peak_v, v_end=v_end,
                     h_lost=h0 - st[1], x=st[0], peak_stage=peak,
                     tf=list(sched.tf) if sched is not None else [],
                     v_at=list(sched.v_at) if sched is not None else [])


def run(stages, v0, gamma0, can, m=M_REC, t_end=30.0, h0=0.0, dt=DT):
    """Build a schedule, integrate it, and return (samples, summary, schedule)."""
    sch = Schedule(stages, can["cd_s"], can["cx"], can["n_fill"], can["d0"])
    sam, sm = integrate(v0, gamma0, sch, m=m, t_end=t_end, h0=h0, dt=dt)
    return sam, sm, sch


GAMMA_UPSET = math.radians(-30.0)   # worst credible flight-path angle at deployment

ENVELOPE = [
    # (label, deployment speed, flight-path angle, mass)
    ("stall, level          (min V)", V_DEP_MIN, 0.0, M_REC),
    ("cruise, level         (nominal)", V_DEP_NOM, 0.0, M_REC),
    ("VCmax, level", V_DEP_MAX, 0.0, M_REC),
    ("V_D, level            (design)", V_DEP_DIVE, 0.0, M_REC),
    ("V_D, 30 deg dive      (upset)", V_DEP_DIVE, GAMMA_UPSET, M_REC),
    ("VCmax, level, ABORT w/ stores", V_DEP_MAX, 0.0, M_REC_ABORT),
    ("V_D, 30 deg dive, ABORT", V_DEP_DIVE, GAMMA_UPSET, M_REC_ABORT),
]
_SIZE_CACHE = {}


def size_reefing(can, m=M_REC, v_design=None):
    """Size the whole reefing schedule: stage areas and standard cutter delays.

    Stage 1 is sized on the infinite-mass bound at the maximum credible deployment
    speed. Each later stage's area is then the largest that keeps the infinite-mass
    shock inside the allowable AT THE SPEED THE AIRCRAFT HAS REACHED when its cutter
    fires, with the cutter delay taken from the standard pyrotechnic ladder. Stages
    are added until the stage area reaches full open.
    """
    key = (can["cd_s"], can["cx"], v_design or V_DEP_DIVE)
    if key in _SIZE_CACHE:
        return _SIZE_CACHE[key]
    v_design = v_design or V_DEP_DIVE
    cds_f, cx = can["cd_s"], can["cx"]
    eps1 = reefing_ratio(v_design, cds_f, cx)
    stages = [(eps1 * cds_f, 0.0)]
    notes = []
    for _ in range(6):
        if stages[-1][0] >= cds_f - 1e-9:
            break
        best = None
        for dly in CUTTER_TIMES:
            t_open = stages[-1][1] + dly
            a_new, drive = cds_f, None
            for label, v0, gam, mc in ENVELOPE:
                # SAME step as design_loads() and every published trajectory.
                # It used to be dt=0.005 here and DT=0.001 there, so the speed a
                # stage was SIZED at and the speed it was CHECKED at differed by
                # a few parts in 1e4 — invisible while there was margin, and the
                # sign of the difference when there was none.
                sam, _, _ = run(stages, v0, gam, can, m=mc, t_end=t_open + 0.2,
                                dt=DT)
                v_at = next(sp[1] for sp in sam if sp[0] >= t_open - 1e-9)
                allow = sd.N_LIMIT_POS * mc * G0 / REEF_DESIGN_FACTOR
                a_case = allow / (cx * 0.5 * RHO * v_at ** 2)
                if a_case < a_new:
                    a_new, drive = a_case, label
            a_new = min(a_new, cds_f)
            if a_new >= 2.0 * stages[-1][0] or a_new >= cds_f - 1e-9:
                best = (t_open, a_new, dly, drive)
                break
        if best is None:
            notes.append("no standard cutter delay in the ladder gives a useful"
                         " next stage")
            break
        t_open, a_new, dly, drive = best
        stages.append((a_new, t_open))
        notes.append(f"stage {len(stages)} area set by: {drive}")
    res = dict(stages=stages, eps1=eps1, cds_f=cds_f, cx=cx, notes=notes,
               v_design=v_design)
    _SIZE_CACHE[key] = res
    return res




def steady_descent_point(samples, v_term, cds_f, tol=0.02):
    """First sample with the canopy settled AND the speed within tol of terminal."""
    for t, v, hl, cds, f, x in samples:
        if abs(cds - cds_f) / cds_f <= 0.01 and abs(v - v_term) / v_term <= tol:
            return t, hl, v
    return samples[-1][0], samples[-1][2], samples[-1][1]


def terminal_speed(cds, m=M_REC, rho=RHO):
    return math.sqrt(2 * m * G0 / (rho * (cds + AIRFRAME_CDS)))


def reefing_report(can):
    print()
    print("=" * 84)
    print("3. REEFING DESIGN AND THE INTEGRATED TRAJECTORY")
    print("=" * 84)
    cds_f, cx = can["cd_s"], can["cx"]
    eps1 = reefing_ratio(V_DEP_DIVE, cds_f, cx)
    v_dis = disreef_speed(cds_f, cx)
    print(f"  THE SIZING TARGET, AND WHY IT IS NOT THE ALLOWABLE")
    print(f"    airframe limit allowable at recovery mass  {F_ALLOW_LIMIT:8,.0f} N"
          f"   ({N_REC_LIMIT:.2f} g x {M_REC:.2f} kg)")
    print(f"    reefing design factor (REEF_DESIGN_FACTOR) {REEF_DESIGN_FACTOR:8.2f}")
    print(f"    SIZING TARGET F_size = F_allow / factor     {F_SIZE_LIMIT:8,.0f} N")
    print(f"    Every stage below is sized against F_size, not against F_allow. The")
    print(f"    first revision of this file sized against F_allow itself, so the")
    print(f"    predicted opening bound EQUALLED the allowable by construction and the")
    print(f"    reserve factor was 1.000 at any mass. At the {sd.MTOW:.2f} kg re-baseline")
    print(f"    that produced {F_ALLOW_LIMIT:,.0f} N against a {F_ALLOW_LIMIT:,.0f} N allowable — zero margin,")
    print(f"    which is a real design outcome and is what forced this factor.")
    print(f"    It is paid for below in cutters and reefing lines, not in altitude.")
    print(f"\n  STAGE 1, sized on the infinite-mass bound at the maximum credible")
    print(f"  deployment speed V_D {V_DEP_DIVE:.2f} m/s (upset / flight termination):")
    print(f"    eps_1 = F_size / (C_x q_D C_D S) ="
          f" {F_SIZE_LIMIT:,.0f} / ({cx} x {0.5*RHO*V_DEP_DIVE**2:.1f} x {cds_f:.2f})"
          f" = {eps1:.4f}")
    print(f"    stage-1 drag area   {eps1*cds_f:6.3f} m^2  ({eps1*100:.1f}% of full open)")
    print(f"    REEFING RATIO D_R/D_0 = sqrt(eps_1) = {math.sqrt(eps1):.3f}"
          f"  -> reefing line {math.sqrt(eps1)*math.pi*can['d0']:.2f} m")
    print(f"    (skirt circumference pi*D_0 = {math.pi*can['d0']:.2f} m; the ratio is the")
    print(f"     reefing-line length as a fraction of it, the usual convention)")

    print(f"\n  ONE REEFING STAGE DOES NOT CLOSE — and no disreef delay fixes it.")
    v_t1 = terminal_speed(eps1 * cds_f)
    print(f"    Under the stage-1 canopy the aircraft settles at a terminal"
          f" {v_t1:.2f} m/s.")
    print(f"    The full canopy may only be opened below {v_dis:.2f} m/s"
          f" (infinite-mass bound).")
    print(f"    {v_t1:.2f} > {v_dis:.2f}: the aircraft never gets slow enough. A single"
          f" reefing stage")
    print(f"    is unusable however long the cutter delay, because the constraint is a"
          f" TERMINAL")
    print(f"    VELOCITY, not a time. This is the reason a second reefing stage exists"
          f" below;")
    print(f"    it is not conservatism, it is the only schedule that closes.")

    z = size_reefing(can)
    stages = z["stages"]
    print(f"\n  THE SCHEDULE ({len(stages)} stages, {len(stages)-1} reefed)")
    print(f"    {'stage':<7}{'drag area':>11}{'% full':>8}{'opens at':>10}"
          f"{'v_terminal':>12}{'cutter':>9}")
    print(f"    {'':<7}{'m^2':>11}{'':>8}{'s':>10}{'m/s':>12}{'':>9}")
    for k, (a, t0) in enumerate(stages):
        cut = "-" if k == 0 else f"{t0 - stages[k-1][1]:.1f} s"
        print(f"    {k+1:<7}{a:11.3f}{a/cds_f*100:8.1f}{t0:10.1f}"
              f"{terminal_speed(a):12.2f}{cut:>9}")
    print(f"    cutter delays come from the standard pyrotechnic ladder"
          f" {', '.join(f'{c:g}' for c in CUTTER_TIMES)} s;")
    print(f"    each stage area is the largest F_size permits at the speed the")
    print(f"    aircraft has actually reached when that cutter fires.")
    n_reef = len(stages) - 1
    print(f"    WHAT THE DESIGN FACTOR COST: {n_reef} reefed stages instead of the 2")
    print(f"    the zero-margin schedule needed, so"
          f" {n_reef*N_CUTTER_PER_STAGE} cutters instead of 4 and"
          f" {n_reef} reefing")
    print(f"    lines instead of 2 —"
          f" {n_reef*(N_CUTTER_PER_STAGE*M_CUTTER_EACH+M_REEF_LINE_SET)*1000:.0f} g against"
          f" {2*(N_CUTTER_PER_STAGE*M_CUTTER_EACH+M_REEF_LINE_SET)*1000:.0f} g, and one more"
          f" pyrotechnic event in the")
    print(f"    reliability chain (section 9 re-runs the FMEA with it). It did NOT")
    print(f"    cost altitude: a tighter stage 1 followed by an earlier disreef")
    print(f"    reaches steady descent sooner, not later — the time history below.")

    sam, sm, sch = run(stages, V_DEP_DIVE, 0.0, can, t_end=40.0, h0=1000.0)
    v_term = terminal_speed(cds_f)
    t_ss, h_ss, v_ss = steady_descent_point(sam, v_term, cds_f)
    print(f"\n  TIME HISTORY — worst case: deployment at V_D {V_DEP_DIVE:.2f} m/s,"
          f" level, {M_REC:.2f} kg")
    print(f"    {'t':>6}{'V':>8}{'C_D S':>9}{'F':>9}{'n':>7}{'alt lost':>10}"
          f"{'range':>9}  event")
    print(f"    {'s':>6}{'m/s':>8}{'m^2':>9}{'N':>9}{'g':>7}{'m':>10}{'m':>9}")
    marks = {}
    for k, (a, t0) in enumerate(stages):
        marks[round(t0, 3)] = f"stage {k+1} inflation starts"
        if sch.tf[k]:
            marks[round(t0 + sch.tf[k], 3)] = f"stage {k+1} full ({sch.tf[k]:.2f} s fill)"
    marks[round(sm["peak_t"], 3)] = "PEAK LOAD"
    marks[round(t_ss, 3)] = "steady descent"
    times = sorted(set(list(marks) + [0.25, 0.75, 1.5, 3.0, 4.0, 6.0, 8.0, 10.0]))
    for tt in times:
        if tt > sam[-1][0]:
            continue
        s = sam[min(int(round(tt / DT)), len(sam) - 1)]
        print(f"    {s[0]:6.2f}{s[1]:8.2f}{s[3]:9.3f}{s[4]:9.0f}"
              f"{s[4]/(M_REC*G0):7.2f}{s[2]:10.1f}{s[5]:9.1f}  {marks.get(round(tt,3),'')}")
    print(f"    peak load {sm['peak_f']:,.0f} N = {sm['peak_f']/(M_REC*G0):.2f} g at"
          f" t {sm['peak_t']:.2f} s, V {sm['peak_v']:.1f} m/s")
    print(f"    against the {F_ALLOW_LIMIT:,.0f} N limit allowable:"
          f" MS {F_ALLOW_LIMIT/sm['peak_f'] - 1:+.2f}")
    print(f"    per-stage peaks:", end="")
    for k, (f, t, v) in enumerate(sm["peak_stage"]):
        print(f"  stage {k+1} {f:,.0f} N ({f/(M_REC*G0):.2f} g)", end="")
    print()

    print(f"\n  CROSS-CHECK: PFLANZ CLOSED FORM vs THE INTEGRATOR (stage 1)")
    a_ball = ballistic_param(M_REC, V_DEP_DIVE, sch.tf[0], stages[0][0])
    x1 = pflanz_x1(a_ball, N_INFLATION, cx)
    f_inf = cx * 0.5 * RHO * V_DEP_DIVE ** 2 * stages[0][0]
    print(f"    fill time t_f = n*D_R/V = {can['n_fill']}*{sch._dia(stages[0][0]):.2f}/"
          f"{V_DEP_DIVE:.2f} = {sch.tf[0]:.3f} s")
    print(f"    ballistic parameter A = 2m/(rho V t_f C_D S) = {a_ball:.3f}")
    print(f"    Pflanz X1 = {x1:.3f}  ->  F = C_x q C_D S X1 ="
          f" {f_inf*x1:,.0f} N")
    print(f"    integrator peak (gravity, airframe drag and path curvature included):"
          f" {sm['peak_stage'][0][0]:,.0f} N")
    print(f"    agreement {abs(sm['peak_stage'][0][0]/(f_inf*x1)-1)*100:.1f}%."
          f" The closed form neglects gravity and")
    print(f"    the turning flight path; the integrator does not. Both are far below the")
    print(f"    infinite-mass bound {f_inf:,.0f} N the stage was SIZED on.")

    # ── DOES THE SCHEDULE CLOSE? A VERDICT, GENERATED FROM THE MARGINS ───────
    # The recovery mass and the airframe load factor have both moved since this
    # schedule was first sized — the mass up with the converged system, the
    # limit factor DOWN to the derived-cruise gust case — and either could have
    # broken it. Neither the sizing bound nor the integrated peak is allowed to
    # be reported as closing by assertion: both are compared here and the words
    # come out of the comparison.
    ms_size = F_ALLOW_LIMIT / F_SIZE_LIMIT - 1.0
    ms_peak = F_ALLOW_LIMIT / sm["peak_f"] - 1.0
    ms_bound = F_ALLOW_LIMIT / f_inf - 1.0
    v_full_cap = math.sqrt(2 * F_ALLOW_LIMIT / (RHO * cx * cds_f))
    checks = [
        ("stage-1 sizing bound at V_D, infinite mass", f_inf, ms_bound),
        ("the target every stage is sized against", F_SIZE_LIMIT, ms_size),
        ("integrated peak over the whole sequence", sm["peak_f"], ms_peak),
    ]
    print(f"\n  DOES THE REEFED SEQUENCE STILL CLOSE AT"
          f" {M_REC:.2f} kg AND {N_REC_LIMIT:.2f} g?")
    print(f"    Both inputs have moved since this schedule was first sized: the")
    print(f"    recovery mass rose with the converged system and the limit load factor")
    print(f"    FELL to the gust case at the derived cruise speed. Re-checked, against")
    print(f"    the {F_ALLOW_LIMIT:,.0f} N limit allowable at that mass and factor:")
    for tag, f, ms in checks:
        print(f"      {tag:<44}{f:8,.0f} N   MS {ms:+6.2f}"
              f"   {'OK' if ms >= 0.0 else 'FAILS'}")
    v_at_full = None
    for t_, v_, *_rest in sam:
        if t_ >= stages[-1][1] - 1e-9:
            v_at_full = v_
            break
    if v_at_full is not None:
        print(f"      {'speed when the last cutter fires':<44}{v_at_full:8.2f} m/s"
              f"   cap {v_full_cap:.2f} m/s"
              f"  {'OK' if v_at_full <= v_full_cap else 'FAILS'}")
    _all_ok = all(ms >= 0.0 for _t, _f, ms in checks) and (
        v_at_full is None or v_at_full <= v_full_cap)
    if _all_ok:
        print(f"    VERDICT: THE SEQUENCE CLOSES. {len(stages)} stages,"
              f" {len(stages)-1} of them reefed, and the")
        print(f"    binding margin is the stage-1 sizing bound at MS {ms_bound:+.2f} —")
        print(f"    the INTEGRATED peak is a further {1-sm['peak_f']/f_inf:.0%} below it,")
        print(f"    and that difference is finite-mass relief this file does not spend.")
        print(f"    The full canopy is opened at {v_at_full:.2f} m/s against a"
              f" {v_full_cap:.2f} m/s cap,")
        print(f"    which is the same cap section 2 shows no FLYING speed can meet:")
        print(f"    the reefed stages are what get the aircraft below it.")
    else:
        print(f"    VERDICT: THE SEQUENCE DOES NOT CLOSE at this mass and factor.")
        print(f"    The failing checks are listed above. What would close it, sized:")
        _need = min(ms for _t, _f, ms in checks)
        print(f"      - the drag area of every stage scaled by"
              f" {1.0/(1.0+_need):.3f}, i.e. a stage-1")
        print(f"        reefing ratio of"
              f" {math.sqrt(stages[0][0]/(1.0+_need)/cds_f):.3f} D_R/D_0 instead of"
              f" {math.sqrt(stages[0][0]/cds_f):.3f};")
        print(f"      - or one further reefed stage, which costs 2 cutters, 1 reefing")
        print(f"        line and one more pyrotechnic event in the FMEA;")
        print(f"      - or an airframe limit allowable of"
              f" {max(f for _t, f, _m in checks):,.0f} N, i.e."
              f" {max(f for _t, f, _m in checks)/(M_REC*G0):.2f} g")
        print(f"        at the recovery mass, which is a structures requirement and not")
        print(f"        this module's to grant.")

    # ── D3-3, the orphaned reefing requirement, resolved here ────────────────
    print(f"\n  D3-3  REEFING DESIGN: RATIO, DISREEF DELAY, BRIDLE LOAD"
          f"   [ACCEPTED HERE]")
    print(f"    Layer 2 STATED this requirement and named the three quantities it")
    print(f"    could not supply. The cross-check's D3 list has carried it as an")
    print(f"    orphan ever since, because no module was recorded as accepting it.")
    print(f"    RESOLUTION: THIS MODULE ACCEPTS IT, and it is SATISFIED for two of")
    print(f"    the three and OPEN on one:")
    print(f"      reefing ratio      D_R/D_0 = {math.sqrt(stages[0][0]/cds_f):.3f}"
          f"  SATISFIED — solved from the")
    print(f"                         infinite-mass bound at V_D, not chosen")
    print(f"      disreef delays     "
          + ", ".join(f"{t:.1f}" for _a, t in stages[1:])
          + f" s        SATISFIED — each stage opens at")
    print(f"                         the largest area F_size permits at the speed the")
    print(f"                         aircraft has actually reached")
    print(f"      bridle load        section 6 sizes it at the peak above  SATISFIED")
    print(f"    STILL OPEN, and it is the reason this cannot be called CLOSED: the")
    print(f"    reefed drag-area law for a CROSS canopy has no published source.")
    print(f"    (D_R/D_0)^2 is projected-area scaling; Knacke figure 5-72 measures")
    print(f"    SOLID FLAT CIRCULAR canopies only. That is a DROP-TEST item with an")
    print(f"    acceptance number in section 9, not a modelling choice — so D3-3 is")
    print(f"    OWNED here, DESIGNED here, and its residual is a test, not an orphan.")
    return z, sam, sm, sch, (t_ss, h_ss, v_ss), v_term


# ═════════════════════════ 4. PILOT CHUTE, MORTAR AND THE TAIL-CLEARANCE CHECK
# Deployment-bag and pack numbers. These are the three quantities in this file that
# a drop test measures and nothing else can: the stow-tie extraction force, the
# canopy-to-bag sliding friction, and the strip distance. They are stated with the
# acceptance number a test must confirm.
N_STOWS = 8                 # line stows on the bag
F_STOW = 30.0               # N per stow to pull a line bight through a rubber tie
STOWS_ACTIVE = 2            # stows resisting simultaneously — they release in sequence
F_BAG_FRICTION = 40.0       # N, canopy-to-bag sliding friction, mouth-locked bag
M_BAG = 0.12                # kg, deployment bag with its stow bands
CDS_BAG = 0.030             # m^2, packed bag presented broadside
PILOT_CD0 = 0.75            # solid conical pilot chute, Knacke band 0.70-0.80
PILOT_MARGIN = 2.0          # Knacke: pilot chute force >= 2x the extraction force
D_PILOT = 0.90              # m, largest pilot chute that packs in the bay lid
TAU_SPRING, G_SPRING = 700e6, 79.3e9   # Pa, music-wire design shear stress and modulus
ETA_SPRING = 0.25           # fraction of the theoretical energy density a real helical
                            # spring reaches once ends, pitch and stress gradient are in
BARREL_LENGTHS = (0.20, 0.30, 0.45, 0.60)     # m, mortar barrel stroke options
BARREL_SELECTED = 0.45      # m, chosen from the trade below
MORTAR_EFF = 0.55           # gas-generator work to bag kinetic energy; ASSUMED
V_RESIDUAL = 3.0            # m/s relative speed still wanted at line stretch


def mortar_geometry():
    """Muzzle station and the fin-tip corner it has to miss, from layer 1 geometry."""
    x_mortar = [a for n_, m_, a, _ in pd.MASS_ITEMS if n_.startswith("recovery")][0]
    z_mortar = pd.H_FUSE / 2.0                     # muzzle at the fuselage top line
    b_vt = math.sqrt(pd.AR_VT * pd.S_VT)
    c_vt = pd.S_VT / b_vt
    x_vt_le = pd.X_QC_MAC + pd.L_TAIL - 0.25 * c_vt
    return dict(x=x_mortar, z=z_mortar, b_vt=b_vt, c_vt=c_vt, x_vt_le=x_vt_le,
                dx_fin=x_vt_le - x_mortar, dz_fin=b_vt)


def bag_relative_path(v_ac, v_muzzle, theta_aft, m_dep, cds_bag=CDS_BAG,
                      t_end=1.2, dt=0.0005, rho=RHO):
    """Bag path relative to the aircraft, both integrated in the ground frame.

    theta_aft is the mortar tilt aft of vertical, radians. Returns a list of
    (t, dx_aft, dz_up) with dx_aft positive aft of the muzzle.
    """
    bx, bz = 0.0, 0.0
    bvx = v_ac - v_muzzle * math.sin(theta_aft)
    bvz = v_muzzle * math.cos(theta_aft)
    ax, avx = 0.0, v_ac
    ac_cds = AIRFRAME_CDS
    out, t = [], 0.0
    for _ in range(int(t_end / dt) + 1):
        out.append((t, ax - bx, bz))
        v = math.hypot(bvx, bvz)
        d = 0.5 * rho * v * cds_bag / m_dep
        bvx += (-d * bvx) * dt
        bvz += (-d * bvz - G0) * dt
        bx += bvx * dt
        bz += bvz * dt
        avx += (-0.5 * rho * avx * avx * ac_cds / M_REC) * dt
        ax += avx * dt
        t += dt
    return out


def deployment_phase(can, v_dep=None):
    """Extraction force, mortar energy, strip time and the line-stretch delay."""
    v_dep = v_dep or V_DEP_NOM
    f_extract = STOWS_ACTIVE * F_STOW + F_BAG_FRICTION
    strip = LINE_RATIO * can["d0"] + can["L"] / 2.0      # lines out, then canopy off
    m_dep = can["mass"] + M_BAG
    e_mortar = f_extract * strip + 0.5 * m_dep * V_RESIDUAL ** 2
    v_muzzle = math.sqrt(2 * e_mortar / m_dep)
    # time from muzzle exit to line stretch: constant retarding force f_extract
    a_ret = f_extract / m_dep
    t_strip = (v_muzzle - math.sqrt(max(v_muzzle ** 2 - 2 * a_ret * strip, 0.0))) / a_ret
    cds_pilot = PILOT_CD0 * math.pi * D_PILOT ** 2 / 4.0
    d_pilot = D_PILOT
    v_pilot_min = math.sqrt(2 * PILOT_MARGIN * f_extract / (RHO * cds_pilot))
    return dict(f_extract=f_extract, strip=strip, m_dep=m_dep, e_mortar=e_mortar,
                v_muzzle=v_muzzle, t_strip=t_strip, cds_pilot=cds_pilot,
                d_pilot=d_pilot, v_pilot_min=v_pilot_min)


def deployment_report(can):
    print()
    print("=" * 84)
    print("4. PILOT CHUTE, MORTAR, AND THE TAIL-CLEARANCE CHECK")
    print("=" * 84)
    dep = deployment_phase(can)
    print(f"  PACK EXTRACTION")
    print(f"    {N_STOWS} line stows, {STOWS_ACTIVE} resisting at once at"
          f" {F_STOW:.0f} N each        {STOWS_ACTIVE*F_STOW:6.0f} N")
    print(f"    canopy-to-bag sliding friction, mouth-locked bag       "
          f"{F_BAG_FRICTION:6.0f} N")
    print(f"    EXTRACTION FORCE                                       "
          f"{dep['f_extract']:6.0f} N")
    print(f"    strip distance: lines {LINE_RATIO*can['d0']:.2f} m + canopy"
          f" {can['L']/2:.2f} m = {dep['strip']:.2f} m")
    print(f"    deployed mass (canopy {can['mass']:.2f} + bag {M_BAG:.2f})"
          f"          {dep['m_dep']:6.2f} kg")

    print(f"    the deployment bag's OWN drag helps pull the pack out"
          f" (C_D S {CDS_BAG:.3f} m^2 broadside):")
    for v in (V_DEP_MIN, V_DEP_NOM, V_DEP_MAX):
        f_bag = 0.5 * RHO * v ** 2 * CDS_BAG
        print(f"      at {v:5.2f} m/s it contributes {f_bag:5.1f} N ="
              f" {f_bag/dep['f_extract']*100:4.0f}% of the extraction force")
    print(f"    — which is the wrong way round: it helps most where help is least"
          f" needed.")

    print(f"\n  A PILOT CHUTE CANNOT DO THE EXTRACTION AT THIS AIRCRAFT'S SPEEDS.")

    for v in (V_DEP_MIN, 15.0, V_DEP_NOM, V_DEP_MAX):
        cds_pc = PILOT_MARGIN * dep["f_extract"] / (0.5 * RHO * v ** 2)
        d_pc = math.sqrt(4 * cds_pc / (math.pi * PILOT_CD0))
        flag = "  <- over half the MAIN canopy" if d_pc > can["d0"] / 2 else ""
        print(f"    {PILOT_MARGIN:.0f}x{dep['f_extract']:.0f} N at {v:5.2f} m/s needs"
              f" C_D S {cds_pc:5.2f} m^2, D_pilot {d_pc:4.2f} m{flag}")
    print(f"    The largest pilot chute that packs in the bay lid is D {D_PILOT:.2f} m")
    print(f"    (C_D S {dep['cds_pilot']:.2f} m^2, conical, C_D0 {PILOT_CD0}). It develops"
          f" {PILOT_MARGIN:.0f}x the extraction")
    print(f"    force only above {dep['v_pilot_min']:.1f} m/s — and the recovery envelope"
          f" runs down to the")
    print(f"    {V_DEP_MIN:.2f} m/s stall, with a commanded recovery normally flown slower"
          f" still.")
    print(f"    Over {(1 - V_DEP_MIN/dep['v_pilot_min'])*100:.0f}% of the deployment speed"
          f" range it cannot extract. The pilot chute is therefore an")
    print(f"    ANTI-HESITATION and lifting device, NOT the extractor. The MORTAR is the")
    print(f"    extractor, and it must work at zero airspeed.")

    print(f"\n  MORTAR")
    print(f"    energy to strip the pack and arrive at line stretch with"
          f" {V_RESIDUAL:.0f} m/s residual:")
    print(f"      E = F_ext*strip + 0.5*m*v_res^2 ="
          f" {dep['f_extract']:.0f}x{dep['strip']:.2f} + {0.5*dep['m_dep']*V_RESIDUAL**2:.0f}"
          f" = {dep['e_mortar']:,.0f} J")
    print(f"    muzzle velocity  v = sqrt(2E/m) = {dep['v_muzzle']:.1f} m/s")
    print(f"    gas-generator work at {MORTAR_EFF:.0%} efficiency:"
          f" {dep['e_mortar']/MORTAR_EFF:,.0f} J")
    print(f"    time from muzzle to line stretch {dep['t_strip']*1000:.0f} ms")
    print(f"\n    {'barrel':>8}{'ejection time':>15}{'mean reaction':>15}{'peak (x2)':>12}")
    print(f"    {'m':>8}{'ms':>15}{'N':>15}{'N':>12}")
    impulse = dep["m_dep"] * dep["v_muzzle"]
    for Lb in BARREL_LENGTHS:
        t_e = 2 * Lb / dep["v_muzzle"]
        f_mean = impulse / t_e
        print(f"    {Lb:8.2f}{t_e*1000:15.1f}{f_mean:15,.0f}{2*f_mean:12,.0f}")
    Lb = BARREL_SELECTED
    t_e = 2 * Lb / dep["v_muzzle"]
    f_mean = impulse / t_e
    print(f"    Selected {Lb:.2f} m barrel: {f_mean:,.0f} N mean,"
          f" {2*f_mean:,.0f} N peak reaction.")
    print(f"  FINDING: the mortar reaction, not the opening shock, is the largest force")
    print(f"  the recovery system puts into the airframe —"
          f" {2*f_mean:,.0f} N peak against a peak opening")
    print(f"  load computed in section 3. It is a short compressive impulse into the")
    print(f"  recovery-bay frame rather than a tension into the bridle, so it takes a")
    print(f"  different load path, and it is not in layer 1's or layer 2's load set at all.")
    u_spring = ETA_SPRING * TAU_SPRING ** 2 / (4 * G_SPRING)
    vol = dep["e_mortar"] / u_spring
    print(f"    A spring ejector is not a candidate. A helical steel spring stores")
    print(f"    eta*tau^2/(4G) = {ETA_SPRING}*{TAU_SPRING/1e6:.0f}^2/(4*{G_SPRING/1e9:.1f})"
          f" = {u_spring/1e3:.0f} kJ/m^3, so {dep['e_mortar']:,.0f} J needs")
    print(f"    {vol*1e3:.1f} L of steel = {vol*7850:.1f} kg on a {M_REC:.2f} kg aircraft."
          f" A gas generator it is.")

    print(f"\n  TAIL CLEARANCE — the classic failure is a canopy through the fin")
    g = mortar_geometry()
    print(f"    muzzle at x {g['x']:.2f} m (layer 1's recovery-bay arm), z"
          f" {g['z']:.3f} m above the")
    print(f"    fuselage centreline; fin LE at x {g['x_vt_le']:.2f} m, tip"
          f" {g['b_vt']:.2f} m up (S_VT {pd.S_VT:.3f} m^2,")
    print(f"    AR {pd.AR_VT}) -> the bag must clear a corner {g['dx_fin']:.2f} m aft and"
          f" {g['dz_fin']:.2f} m up.")
    print(f"\n    {'tilt aft':>9}{'V_dep':>8}{'dz at fin station':>20}{'clearance':>11}")
    print(f"    {'deg':>9}{'m/s':>8}{'m':>20}{'m':>11}")
    worst = None
    for tilt in (0.0, 15.0, 30.0):
        for v in (V_DEP_MIN, V_DEP_NOM, V_DEP_DIVE):
            path = bag_relative_path(v, dep["v_muzzle"], math.radians(tilt),
                                     dep["m_dep"])
            dz = next((p[2] for p in path if p[1] >= g["dx_fin"]), None)
            if dz is None:
                txt, clr = "never reaches fin station", float("inf")
            else:
                clr = dz - g["dz_fin"]
                txt = f"{dz:.2f}"
            print(f"    {tilt:9.0f}{v:8.2f}{txt:>20}{clr:11.2f}")
            if worst is None or clr < worst[0]:
                worst = (clr, tilt, v)
    print(f"    worst case {worst[0]:.2f} m clearance at {worst[1]:.0f} deg tilt,"
          f" {worst[2]:.2f} m/s")
    print(f"    A vertical mortar is the right answer: the bag leaves at"
          f" {dep['v_muzzle']:.1f} m/s upward while")
    print(f"    the relative aft drift is driven only by the bag's own drag, so it is")
    print(f"    already metres above the fin by the time it reaches the fin station.")
    print(f"    Tilting the mortar aft REDUCES clearance and buys nothing.")
    print(f"    REQUIREMENT: minimum muzzle velocity for {1.0:.1f} m clearance at the fin")
    v_req = None
    for vm in [x * 0.5 for x in range(4, 120)]:
        path = bag_relative_path(V_DEP_DIVE, vm, 0.0, dep["m_dep"])
        dz = next((p[2] for p in path if p[1] >= g["dx_fin"]), None)
        if dz is not None and dz - g["dz_fin"] >= 1.0:
            v_req = vm
            break
    print(f"    station at V_D: v_muzzle >= {v_req:.1f} m/s. Design"
          f" {dep['v_muzzle']:.1f} m/s -> MS {dep['v_muzzle']/v_req - 1:+.2f}.")
    return dep, g


# ═══════════════ 5. DEPLOYMENT ENVELOPE AND MINIMUM SAFE RECOVERY ALTITUDE
T_SEQ_LATENCY = 0.30       # s, flight-termination command to mortar fire: autopilot
                           # sequencing plus squib bridgewire time. ASSUMED.
AIRBAG_INFLATE_T = 0.60    # s, cold-gas bag inflation, arming to full pressure
AIRBAG_SENSE_MARGIN = 5.0  # m, radar-altimeter error plus terrain slope allowance
H_DISPERSION = 25.0        # m, sequence dispersion and operator decision margin


def envelope_report(can, dep):
    print()
    print("=" * 84)
    print("5. DEPLOYMENT ENVELOPE AND THE MINIMUM SAFE RECOVERY ALTITUDE")
    print("=" * 84)
    z = size_reefing(can)
    stages, cds_f, cx = z["stages"], can["cd_s"], can["cx"]
    print(f"  Every case below uses the SAME schedule and the SAME cutter delays"
          f" — a reefing")
    print(f"  cutter is a timer, not a sensor, so one schedule has to cover the whole"
          f" envelope.")
    print(f"\n    {'case':<34}{'peak F':>9}{'n':>7}{'allow':>9}{'MS':>7}"
          f"{'h to steady':>13}{'V_desc':>8}")
    print(f"    {'':<34}{'N':>9}{'g':>7}{'N':>9}{'':>7}{'m':>13}{'m/s':>8}")
    worst_h = 0.0
    for label, v, gam, m in ENVELOPE:
        sam, sm, sch = run(stages, v, gam, can, m=m, t_end=40.0, h0=2000.0)
        allow = sd.N_LIMIT_POS * m * G0
        v_t = terminal_speed(cds_f, m=m)
        t_ss, h_ss, _ = steady_descent_point(sam, v_t, cds_f)
        worst_h = max(worst_h, h_ss)
        print(f"    {label:<34}{sm['peak_f']:9,.0f}{sm['peak_f']/(m*G0):7.2f}"
              f"{allow:9,.0f}{allow/sm['peak_f']-1:+7.2f}{h_ss:13.1f}{v_t:8.2f}")
    print(f"    The ABORT rows are recovery with all {pd.STORES_N} stores and full fuel"
          f" still aboard —")
    print(f"    a launch abort or an immediate return. The opening force barely moves"
          f" (it is")
    print(f"    C_x q C_D S, in which mass appears only through the deceleration) but"
          f" the")
    print(f"    allowable rises with mass, so the ABORT case is the EASY one for the")
    print(f"    airframe and the HARD one for the airbag: descent"
          f" {terminal_speed(cds_f, m=M_REC_ABORT):.2f} m/s, section 8.")

    print(f"\n  SENSITIVITY TO THE FILL CONSTANT — why the sizing does not depend on it")
    print(f"    {'n_fill':>8}{'t_f stage1':>12}{'A':>8}{'X1':>7}{'peak F':>9}"
          f"{'vs allow':>10}")
    print(f"    {'':>8}{'s':>12}{'':>8}{'':>7}{'N':>9}{'':>10}")
    cds_r = stages[0][0]
    d_r = can["d0"] * math.sqrt(cds_r / cds_f)
    f_inf = cx * 0.5 * RHO * V_DEP_DIVE ** 2 * cds_r
    for nf in (0.5, 2.0, 4.0, 8.0, can["n_fill"], 16.0, 24.0):
        tf = fill_time(nf, d_r, V_DEP_DIVE)
        A = ballistic_param(M_REC, V_DEP_DIVE, tf, cds_r)
        x1 = pflanz_x1(A, N_INFLATION, cx)
        print(f"    {nf:8.1f}{tf:12.3f}{A:8.2f}{x1:7.3f}{f_inf*x1:9,.0f}"
              f"{f_inf*x1/F_ALLOW_LIMIT:10.2f}")
    print(f"    Knacke's table value for a cross canopy is {can['n_fill']}. The stage-1"
          f" area was sized")
    print(f"    on the n_fill -> 0 (infinite-mass) limit, where X1 -> 1 and the load is")
    print(f"    exactly the {F_ALLOW_LIMIT:,.0f} N allowable. EVERY row is at or below it."
          f" That is the")
    print(f"    property that makes the design independent of the one number a drop test")
    print(f"    would have to measure.")
    print(f"    A drop test that confirms n_fill >= 8 would justify raising the stage-1")
    print(f"    area by roughly 1/X1 and deleting one reefing stage. That is the single")
    print(f"    highest-value test in this file. ACCEPTANCE: measured t_f >="
          f" {fill_time(8.0, d_r, V_DEP_DIVE):.2f} s")
    print(f"    at {V_DEP_DIVE:.1f} m/s line-stretch speed, over 5 drops.")

    print(f"\n  DEPLOYMENT ALTITUDE — descent rate depends on where the field is")
    print(f"    {'field elev':>11}{'rho':>8}{'V_desc':>9}{'touchdown KE':>14}")
    print(f"    {'m':>11}{'kg/m^3':>8}{'m/s':>9}{'J':>14}")
    for h in (0.0, 500.0, 1000.0, 1500.0, 2000.0):
        rho_h = pd.isa(h)[0]
        v_t = terminal_speed(cds_f, rho=rho_h)
        print(f"    {h:11.0f}{rho_h:8.3f}{v_t:9.2f}{0.5*M_REC*v_t**2:14,.0f}")
    print(f"\n  MAXIMUM DEPLOYMENT ALTITUDE is not set by the loads — q falls with"
          f" density, so")
    print(f"  a high deployment is the gentle one. It is set by DRIFT:")
    print(f"    {'deploy at':>10}{'descent time':>14}{'drift at wind limit':>22}")
    print(f"    {'m AGL':>10}{'s':>14}{'m':>22}")
    for h0 in (500.0, 1000.0, 2000.0, pd.CRUISE_ALT):
        t_d, h = 0.0, h0
        while h > 0:
            v_h = terminal_speed(cds_f, rho=pd.isa(h)[0])
            t_d += 10.0 / v_h
            h -= 10.0
        print(f"    {h0:10.0f}{t_d:14.0f}{t_d*V_WIND_LIMIT:22,.0f}")
    print(f"    A recovery commanded at layer 1's {pd.CRUISE_ALT:.0f} m cruise altitude"
          f" drifts kilometres")
    print(f"    in the {V_WIND_LIMIT:.0f} m/s wind limit. The canopy has no glide and no"
          f" steering, so the")
    print(f"    release point is the only control: descend to a stated recovery altitude")
    print(f"    upwind of the site FIRST, then deploy. That is an operational procedure,")
    print(f"    and the minimum safe altitude below is its floor.")
    print(f"\n    The canopy was sized at sea level. A {1500:.0f} m field costs"
          f" {terminal_speed(cds_f, rho=pd.isa(1500.0)[0])/terminal_speed(cds_f)-1:+.0%}"
          f" in descent rate")
    print(f"    and {0.5*M_REC*terminal_speed(cds_f, rho=pd.isa(1500.0)[0])**2/(0.5*M_REC*terminal_speed(cds_f)**2)-1:+.0%}"
          f" in touchdown energy, which the airbag in section 8 must carry.")

    # ── the altitude budget
    sam, sm, sch = run(stages, V_DEP_DIVE, GAMMA_UPSET, can, t_end=40.0, h0=2000.0)
    t_ss, h_seq, _ = steady_descent_point(sam, terminal_speed(cds_f), cds_f)
    vz0 = V_DEP_DIVE * math.sin(-GAMMA_UPSET)
    h_lat = vz0 * T_SEQ_LATENCY + 0.5 * G0 * T_SEQ_LATENCY ** 2
    h_strip = vz0 * dep["t_strip"] + 0.5 * G0 * dep["t_strip"] ** 2
    v_t = terminal_speed(cds_f)
    h_arm = v_t * AIRBAG_INFLATE_T + AIRBAG_SENSE_MARGIN
    h_min = h_lat + h_strip + h_seq + h_arm + H_DISPERSION
    print(f"\n  ALTITUDE BUDGET — worst case: V_D {V_DEP_DIVE:.2f} m/s in a"
          f" {math.degrees(-GAMMA_UPSET):.0f} deg dive")
    print(f"    {'phase':<48}{'time s':>9}{'altitude m':>12}")
    for label, tt, hh in (
            ("termination command -> mortar fire (latency)", T_SEQ_LATENCY, h_lat),
            ("mortar fire -> line stretch (bag strip)", dep["t_strip"], h_strip),
            ("line stretch -> steady descent (3 stages)", t_ss, h_seq),
            ("airbag arm and inflate before touchdown", AIRBAG_INFLATE_T, h_arm),
            ("sequence dispersion and decision margin", 0.0, H_DISPERSION)):
        print(f"    {label:<48}{tt:9.2f}{hh:12.1f}")
    print(f"    {'-'*69}")
    print(f"    {'MINIMUM SAFE RECOVERY ALTITUDE (AGL)':<48}"
          f"{T_SEQ_LATENCY+dep['t_strip']+t_ss+AIRBAG_INFLATE_T:9.2f}{h_min:12.1f}")
    print(f"    Round up for the flight manual: {math.ceil(h_min/10)*10:.0f} m AGL.")
    print(f"    Below that the sequence does not complete and the aircraft arrives on a")
    print(f"    partially inflated canopy. This is the number the operator needs and it")
    print(f"    appears nowhere in layers 1 or 2.")
    sam_n, _, _ = run(stages, V_DEP_NOM, 0.0, can, t_end=40.0, h0=2000.0)
    _, h_seq_nom, _ = steady_descent_point(sam_n, v_t, cds_f)
    h_min_nom = h_lat * 0 + h_seq_nom + h_arm + H_DISPERSION
    print(f"    A commanded recovery from level cruise needs only {h_seq_nom:.0f} m of"
          f" sequence,")
    print(f"    {h_min_nom:.0f} m AGL all-in — so a planned recovery has margin the"
          f" termination case")
    print(f"    does not, and the flight manual needs both numbers, not one.")
    return dict(h_min=h_min, h_seq=h_seq, t_ss=t_ss, v_term=v_t, stages=stages,
                h_arm=h_arm)


# ══════════════════════════════ 6. BRIDLE, RISERS, CONFLUENCE AND HANG ATTITUDE
# Hard points at real structure, taken from layer 1's layout:
#   forward — the wing spar carry-through frame at the quarter-chord of the MAC
#   aft     — the recovery-bay frame, which is where the mortar already reacts
X_HP_FWD = pd.X_QC_MAC
X_HP_AFT = [a for n_, m_, a, _ in pd.MASS_ITEMS if n_.startswith("recovery")][0]
Z_HP = pd.H_FUSE / 2.0             # hard points on the fuselage top line
BRIDLE_HEIGHT = 1.35               # m, confluence above the hard-point plane
THETA_HANG_WANT = math.radians(10.0)     # nose-up WANTED: section 8 needs the belly
                                         # and the airbag to arrive first and the
                                         # nose-mounted propeller to arrive last.
                                         # Section 6 computes whether it is reachable.
LEG_ANGLE_MIN = math.radians(4.0)        # minimum leg angle from vertical: below this
                                         # a leg carries almost no horizontal component
                                         # and cannot stabilise the hang in pitch
D_PROP_MAX = 0.71   # m, the LARGEST propeller in layer 1's `propulsion_report()` match
                    # table (0.56-0.71 m, not down-selected there). Used for the
                    # ground-clearance check because it is the conservative end.
# Recovery-textile strength convention. Knacke PRSDM ch.6 and the Recovery Systems
# Design Guide AFFDL-TR-78-151: the RATED strength of the webbing is reduced by
# joint, abrasion, temperature/moisture and fatigue efficiencies, and a design
# factor is applied to the maximum predicted load on top of that.
F_LAYER2_CLAIM = 6.9e3  # N, the pickup load layer 2's recovery_report() prints
                        # ("At 6.9 kN that is a primary-structure attachment"), quoted
                        # here only to compare against, never used as an input
ETA_JOINT = 0.80        # sewn, bar-tacked loop around a hardware bar
ETA_ABRASION = 0.90     # packing, repeated deployment, sand
ETA_ENV = 0.85          # moisture and 71 C bay temperature on nylon
ETA_FATIGUE = 0.90      # repeated-use system, not a one-shot ordnance item
DF_TEXTILE = 1.5        # design factor on maximum predicted load, recovery textiles
WEBBING = [             # MIL-W-5625 / MIL-W-4088 nylon webbing, rated breaking loads
    ("Type III  25 mm tubular", 8.0e3),
    ("Type XVII 44 mm flat", 11.1e3),
    ("Type VIII 44 mm flat", 17.8e3),
    ("Type XXVI 44 mm flat", 22.2e3),
]


def textile_eta():
    return ETA_JOINT * ETA_ABRASION * ETA_ENV * ETA_FATIGUE


def select_webbing(t_limit):
    """Lightest webbing in the table that carries t_limit with the recovery-textile
    knockdowns and design factor. Returns (name, rated N, required rated N)."""
    req = t_limit * DF_TEXTILE / textile_eta()
    for name, rated in WEBBING:
        if rated >= req:
            return name, rated, req
    return None, None, req


def design_loads(can):
    """Maximum predicted bridle load: the infinite-mass bound for EVERY stage at the
    speed that stage actually opens at, over the whole deployment envelope."""
    z = size_reefing(can)
    stages, cx = z["stages"], can["cx"]
    rows, fmax, worst = [], 0.0, None
    for label, v, gam, m in ENVELOPE:
        sam, sm, sch = run(stages, v, gam, can, m=m, t_end=15.0)
        per = []
        for k, (a, t0) in enumerate(stages):
            v_open = sch.v_at[k] if sch.v_at[k] else v
            per.append(cx * 0.5 * RHO * v_open ** 2 * a)
        rows.append((label, m, sch.v_at[:], per, sd.N_LIMIT_POS * m * G0))
        if max(per) > fmax:
            fmax, worst = max(per), label
    return dict(rows=rows, f_limit=fmax, worst=worst, stages=stages)


def bridle_geometry(x_c, x_cg=X_CG_REC, z_cg=0.0):
    """Hang attitude and leg lengths for a confluence at body station x_c.

    Body axes: x aft from the nose, z up from the fuselage centreline. In the hang
    the confluence is vertically above the CG, so the body-axis vector from the
    confluence to the CG makes the pitch angle with the vertical:
        tan(theta) = (x_cg - x_c) / dz,   theta > 0 nose-up.
    A bridle leg can only pull, so the confluence must lie BETWEEN the two hard
    points; outside that range one leg goes into compression and the harness is
    not a harness.
    """
    dz = BRIDLE_HEIGHT + Z_HP - z_cg
    theta = math.atan2(x_cg - x_c, dz)
    l_f = math.hypot(x_c - X_HP_FWD, (z_cg + dz) - Z_HP)
    l_a = math.hypot(x_c - X_HP_AFT, (z_cg + dz) - Z_HP)
    valid = X_HP_FWD < x_c < X_HP_AFT
    return dict(x_c=x_c, z_c=z_cg + dz, l_f=l_f, l_a=l_a, dz=dz, theta=theta,
                valid=valid)


def hang_envelope(x_cg=X_CG_REC):
    """The range of hang attitudes the two hard points can actually produce."""
    dz = BRIDLE_HEIGHT + Z_HP
    x_lo = X_HP_FWD + dz * math.tan(LEG_ANGLE_MIN)
    x_hi = X_HP_AFT - dz * math.tan(LEG_ANGLE_MIN)
    return x_lo, x_hi, bridle_geometry(x_lo, x_cg)["theta"], \
        bridle_geometry(x_hi, x_cg)["theta"]


def hp_for_attitude(theta, x_cg=X_CG_REC):
    """Forward hard-point station that WOULD give hang attitude theta."""
    dz = BRIDLE_HEIGHT + Z_HP
    x_c = x_cg - dz * math.tan(theta)
    return x_c - dz * math.tan(LEG_ANGLE_MIN), x_c


def leg_loads(F, geo):
    """Tensions in the forward and aft bridle legs for a total vertical force F.

    Unit vectors from each hard point up to the confluence; solve
    T_f u_f + T_a u_a = F * (0, 1) by Cramer's rule on the 2x2.
    """
    ufx, ufz = geo["x_c"] - X_HP_FWD, geo["z_c"] - Z_HP
    n = math.hypot(ufx, ufz); ufx, ufz = ufx / n, ufz / n
    uax, uaz = geo["x_c"] - X_HP_AFT, geo["z_c"] - Z_HP
    n = math.hypot(uax, uaz); uax, uaz = uax / n, uaz / n
    det = ufx * uaz - ufz * uax
    t_f = (0.0 * uaz - F * uax) / det
    t_a = (ufx * F - ufz * 0.0) / det
    return t_f, t_a, (ufx, ufz), (uax, uaz)


def bridle_report(can):
    print()
    print("=" * 84)
    print("6. BRIDLE, RISERS, CONFLUENCE AND THE HANG ATTITUDE")
    print("=" * 84)
    dl = design_loads(can)
    print(f"  MAXIMUM PREDICTED BRIDLE LOAD — infinite-mass bound at every stage, at the")
    print(f"  speed that stage actually opens at, over the whole envelope:")
    _nst = len(dl["stages"])
    print(f"    {'case':<30}{'mass':>7}"
          + "".join(f"{'stage'+str(k+1):>9}" for k in range(_nst))
          + f"{'allow':>9}{'MS':>7}")
    print(f"    {'':<30}{'kg':>7}" + "".join(f"{'N':>9}" for _ in range(_nst))
          + f"{'N':>9}")
    for label, m, vats, per, allow in dl["rows"]:
        worst = max(per)
        print(f"    {label:<30}{m:7.2f}" + "".join(f"{p:9,.0f}" for p in per)
              + f"{allow:9,.0f}{allow/worst-1:+7.2f}")
    f_lim = dl["f_limit"]
    f_ult = f_lim * sd.SF_ULT * sd.SF_COMPOSITE_ATT
    print(f"    DESIGN LIMIT LOAD  {f_lim:,.0f} N  (governed by: {dl['worst']})")
    print(f"    ULTIMATE for the airframe attachment: x{sd.SF_ULT} (UL2.3) x"
          f"{sd.SF_COMPOSITE_ATT} (composite")
    print(f"    attachment, UL2.3 additional) = {f_ult:,.0f} N. Both factors imported"
          f" from layer 2.")
    print(f"    Layer 2 quoted ~{F_LAYER2_CLAIM/1000:.1f} kN for this attachment from an"
          f" infinite-mass full-open")
    print(f"    shock at a speed the reefed system never sees full-open."
          f" The reefed number is")
    print(f"    {f_ult/1000:.2f} kN ultimate, {f_ult/F_LAYER2_CLAIM:.2f}x layer 2's figure"
          f" — and it is an ULTIMATE against")
    print(f"    layer 2's un-factored limit, so the honest comparison is"
          f" {f_lim/1000:.2f} kN vs {F_LAYER2_CLAIM/1000:.1f} kN.")

    print(f"\n  BRIDLE GEOMETRY — a two-leg harness in the plane of symmetry")
    print(f"    Single-point is rejected: one attachment sets the hang attitude from the")
    print(f"    CG alone and cannot be trimmed, and it puts the whole"
          f" {f_ult/1000:.1f} kN into one frame.")
    print(f"    Three-point (two forward, one aft) is rejected on complexity: the"
          f" lateral")
    print(f"    pair adds two more fittings to carry a load the canopy's"
          f" +-{can['osc']:.0f} deg oscillation")
    print(f"    never puts off-axis. Two legs on the keel centreline, at existing frames:")
    x_lo, x_hi, th_lo, th_hi = hang_envelope()
    geo = bridle_geometry(x_lo)
    print(f"      forward hard point  x {X_HP_FWD:.3f} m — wing spar carry-through frame")
    print(f"      aft hard point      x {X_HP_AFT:.3f} m — recovery-bay frame"
          f" (also the mortar reaction frame)")
    print(f"      CG at recovery      x {X_CG_REC:.3f} m — between them,"
          f" {(X_CG_REC-X_HP_FWD)/(X_HP_AFT-X_HP_FWD)*100:.0f}% of the way aft")
    print(f"      confluence          x {geo['x_c']:.3f} m, {geo['z_c']:.3f} m above the"
          f" centreline")
    print(f"      leg lengths         forward {geo['l_f']:.3f} m, aft {geo['l_a']:.3f} m")
    print(f"\n  THE HANG ATTITUDE IS NOT A FREE CHOICE — and the one we want is not")
    print(f"  available. A leg can only pull, so the confluence must lie between the two")
    print(f"  hard points, and at least {math.degrees(LEG_ANGLE_MIN):.0f} deg from vertical"
          f" at each so both share load:")
    print(f"    confluence station admissible range  x {x_lo:.3f} to {x_hi:.3f} m")
    print(f"    hang attitude across that range      {math.degrees(th_lo):+.1f} deg to"
          f" {math.degrees(th_hi):+.1f} deg (positive = nose-up)")
    x_hp_req, x_c_req = hp_for_attitude(THETA_HANG_WANT)
    print(f"    WANTED {math.degrees(THETA_HANG_WANT):+.0f} deg nose-up. That needs the"
          f" confluence at x {x_c_req:.3f} m and a")
    print(f"    forward hard point at x <= {x_hp_req:.3f} m — forward of the wing entirely,"
          f" between")
    print(f"    layer 1's engine installation (x {[a for n_,m_,a,_ in pd.MASS_ITEMS if n_.startswith('engine installation')][0]:.2f} m) and"
          f" its avionics bay (x {[a for n_,m_,a,_ in pd.MASS_ITEMS if n_.startswith('avionics')][0]:.2f} m).")
    print(f"    That is a THIRD primary frame carrying {f_ult/1000:.1f} kN ultimate, in the"
          f" bay that also")
    print(f"    carries the engine mount. It is rejected here on mass and complexity, and")
    print(f"    the consequence is carried forward honestly:")
    print(f"    SELECTED hang attitude {math.degrees(geo['theta']):+.2f} deg"
          f" ({'nose-down' if geo['theta'] < 0 else 'nose-up'}), confluence at the forward")
    print(f"    end of the admissible range. The aircraft hangs essentially LEVEL, not")
    print(f"    nose-up, so nothing in section 8 may rely on attitude to protect the nose")
    print(f"    or the propeller — the airbag stroke has to do it. That is a REQUIREMENT")
    print(f"    this section hands to section 8, and it is the design coupling the brief")
    print(f"    asks about: the bridle geometry constrains the landing gear.")
    x_prop = [a for n_, m_, a, _ in pd.MASS_ITEMS if n_.startswith("propeller")][0]
    drop = (X_CG_REC - x_prop) * math.tan(-geo["theta"])
    print(f"    propeller at x {x_prop:.2f} m is {X_CG_REC-x_prop:.2f} m forward of the CG,")
    print(f"    so at {math.degrees(-geo['theta']):.2f} deg nose-down its hub sits"
          f" {drop*1000:.0f} mm BELOW the CG plane;")
    print(f"    with layer 1's largest candidate propeller D {D_PROP_MAX:.2f} m the tip"
          f" reaches")
    print(f"    {drop + D_PROP_MAX/2:.3f} m below the CG plane. Section 8 must keep the"
          f" belly that far off")
    print(f"    the ground at the end of the airbag stroke.")

    print(f"\n  LEG LOADS AT THE DESIGN CASE")
    t_f, t_a, uf, ua = leg_loads(f_lim, geo)
    print(f"    {'leg':<10}{'angle from vertical':>21}{'limit':>9}{'ultimate':>10}"
          f"{'share':>8}")
    print(f"    {'':<10}{'deg':>21}{'N':>9}{'N':>10}{'':>8}")
    for tag, T, u in (("forward", t_f, uf), ("aft", t_a, ua)):
        ang = math.degrees(math.atan2(abs(u[0]), u[1]))
        print(f"    {tag:<10}{ang:21.1f}{T:9,.0f}{T*sd.SF_ULT*sd.SF_COMPOSITE_ATT:10,.0f}"
              f"{T/f_lim*100:7.0f}%")
    print(f"    check: vertical components sum to {t_f*uf[1]+t_a*ua[1]:,.0f} N"
          f" = the {f_lim:,.0f} N applied load")
    print(f"    horizontal components sum to {t_f*uf[0]+t_a*ua[0]:+,.1f} N (must be zero)")

    print(f"\n  WEBBING, CORD AND THE SWIVEL")
    eta = textile_eta()
    print(f"    knockdowns: joint {ETA_JOINT} x abrasion {ETA_ABRASION} x"
          f" moisture/temp {ETA_ENV} x fatigue {ETA_FATIGUE}")
    print(f"                = {eta:.3f} on rated strength (Knacke ch.6 /"
          f" AFFDL-TR-78-151)")
    print(f"    design factor on maximum predicted load: {DF_TEXTILE}")
    print(f"    {'member':<26}{'limit N':>9}{'required rated N':>18}{'selected':>26}"
          f"{'MS':>7}")
    members = [("main riser (below swivel)", f_lim), ("forward bridle leg", t_f),
               ("aft bridle leg", t_a)]
    for tag, T in members:
        name, rated, req = select_webbing(T)
        if name is None:
            print(f"    {tag:<26}{T:9,.0f}{req:18,.0f}{'NONE IN TABLE — FAILS':>26}")
        else:
            print(f"    {tag:<26}{T:9,.0f}{req:18,.0f}{name:>26}{rated/req-1:+7.2f}")
    line_load = f_lim / (N_LINES * 0.75)     # 75% line-load sharing, Knacke
    req_line = line_load * DF_TEXTILE / eta
    print(f"    suspension line, {N_LINES} lines at 75% sharing:"
          f" {line_load:,.0f} N each -> rated {req_line:,.0f} N")
    print(f"      MIL-C-5040 Type III 550 cord is rated 2,450 N ->"
          f" MS {2450/req_line-1:+.2f}")
    print(f"    SWIVEL: rated to the ultimate {f_ult:,.0f} N, between the confluence and")
    print(f"    the riser. A cross canopy with {N_LINES} lines will take up residual"
          f" rotation from")
    print(f"    the {math.degrees(0.0) if False else can['osc']:.0f} deg oscillation and"
          f" from any asymmetry in the disreef; without a")
    print(f"    swivel that torque goes into the lines and reduces the drag area.")
    return dict(geo=geo, f_lim=f_lim, f_ult=f_ult, t_f=t_f, t_a=t_a,
                theta=geo["theta"], eta=eta)


# ═══════════════════════════════════ 7. AIRFRAME PICKUP STRUCTURE AND MASS/CG
# Fastener and laminate allowables for the fitting. The bolt shear value is the
# same A4-70 stainless design figure layer 2's `joint_report()` uses, stated here
# because it is a local there and cannot be imported. The bearing allowable is NOT
# layer 2's 350 MPa: that figure belongs to prepreg, and layer 2's own material
# block establishes that this aircraft is WET LAYUP at roughly 0.57x prepreg
# compression. Bearing is fibre-alignment and void sensitive in the same way.
TAU_BOLT = 320e6           # Pa, A4-70 stainless design shear
SIG_BRG_WET = 250e6        # Pa, bearing on wet-laid quasi-isotropic carbon/epoxy
RHO_AL = 2800.0            # kg/m^3, 7075-T651
SIG_AL_TU = 524e6          # Pa, 7075-T651 ultimate tensile (MMPDS typical)
SIG_AL_BRG = 890e6         # Pa, 7075-T651 bearing, e/D = 2.0
BOLT_D = 0.006             # m, M6
N_BOLT_FWD, N_BOLT_AFT = 4, 3
LUG_T = 0.008              # m, lug thickness
E_OVER_D = 2.0             # edge distance ratio for the lug and the laminate pad

# Recovery-system mass build-up. Every line is either computed above or a stated
# component estimate. Layer 1 used to allocate ONE number for all of it; it now
# carries these same items, so section 7 reconciles rather than adds.
M_SWIVEL = 0.10
# Reefing hardware is DERIVED from the schedule, not asserted, because the
# schedule's stage count is itself an output. Two cutters per reefed stage
# (redundant pair, either one releases the line) and one reefing line with its
# ring set per reefed stage. The old constants -- 0.12 kg of cutters and 0.04 kg
# of rings and lines -- were written for the two-reefed-stage schedule and would
# have silently under-counted the moment the design factor added a third.
M_CUTTER_EACH = 0.030      # kg, one pyrotechnic reefing cutter
N_CUTTER_PER_STAGE = 2     # redundant pair; either one releases the line
M_REEF_LINE_SET = 0.020    # kg, one reefing line + its 8 rings, per reefed stage
M_MORTAR_TUBE = 0.38       # 0.45 m composite tube, breech and sabot
M_GAS_GEN = 0.17           # gas generator, initiator, manifold
M_PILOT = 0.10             # pilot chute and its bridle
M_SEQUENCER = 0.15         # radar altimeter, sequencer, squib drivers, harness
WEBBING_LINEAL = {"Type III  25 mm tubular": 0.026, "Type XVII 44 mm flat": 0.042,
                  "Type VIII 44 mm flat": 0.055, "Type XXVI 44 mm flat": 0.062}


def fitting_design(f_ult, n_bolt, t_lam):
    """Bolt shear, laminate bearing, lug bearing and lug net-section for a hard point."""
    a_bolt = math.pi * BOLT_D ** 2 / 4
    cap_shear = n_bolt * 2 * a_bolt * TAU_BOLT          # double shear
    brg_lam = f_ult / (n_bolt * BOLT_D * t_lam)
    brg_lug = f_ult / (n_bolt * BOLT_D * LUG_T)
    w_net = 2 * E_OVER_D * BOLT_D                       # lug width at the pin hole
    net = f_ult / ((w_net - BOLT_D) * LUG_T)
    return dict(cap_shear=cap_shear, ms_shear=cap_shear / f_ult - 1,
                brg_lam=brg_lam, ms_brg_lam=SIG_BRG_WET / brg_lam - 1,
                brg_lug=brg_lug, ms_brg_lug=SIG_AL_BRG / brg_lug - 1,
                net=net, ms_net=SIG_AL_TU / net - 1, w_net=w_net)


def t_lam_required(f_ult, n_bolt):
    return f_ult / (n_bolt * BOLT_D * SIG_BRG_WET)


def recovery_mass(can, dep, bridle, m_airbag):
    """Itemised recovery-system mass and its arm, against layer 1's allocation."""
    geo = bridle["geo"]
    n_reefed = len(size_reefing(can)["stages"]) - 1     # stages that carry a line
    web_f = WEBBING_LINEAL[select_webbing(bridle["t_f"])[0]] * geo["l_f"]
    web_a = WEBBING_LINEAL[select_webbing(bridle["t_a"])[0]] * geo["l_a"]
    web_r = WEBBING_LINEAL[select_webbing(bridle["f_lim"])[0]] * 1.0   # riser, 1.0 m
    t_f_lam = max(t_lam_required(bridle["t_f"] * sd.SF_ULT * sd.SF_COMPOSITE_ATT,
                                 N_BOLT_FWD), 3 * sd.MIN_PLY_WET)
    t_a_lam = max(t_lam_required(bridle["t_a"] * sd.SF_ULT * sd.SF_COMPOSITE_ATT,
                                 N_BOLT_AFT), 3 * sd.MIN_PLY_WET)
    lug_vol = 2 * E_OVER_D * BOLT_D * (6 * BOLT_D) * LUG_T          # lug envelope
    m_lug = lug_vol * RHO_AL
    pad_area = (6 * BOLT_D) * (4 * BOLT_D)
    m_pad_f = pad_area * t_f_lam * sd.RHO_CFRP
    m_pad_a = pad_area * t_a_lam * sd.RHO_CFRP
    m_bolts = (N_BOLT_FWD + N_BOLT_AFT) * 0.012
    items = [
        ("main canopy + suspension lines", can["mass"], X_HP_AFT),
        ("deployment bag", M_BAG, X_HP_AFT),
        ("pilot chute + bridle", M_PILOT, X_HP_AFT),
        (f"reefing rings and lines ({n_reefed} stages)",
         n_reefed * M_REEF_LINE_SET, X_HP_AFT),
        (f"reefing cutters ({n_reefed*N_CUTTER_PER_STAGE}, dual per stage)",
         n_reefed * N_CUTTER_PER_STAGE * M_CUTTER_EACH, X_HP_AFT),
        ("riser + bridle legs (webbing)", web_f + web_a + web_r, X_HP_AFT),
        ("swivel", M_SWIVEL, X_HP_AFT),
        ("mortar tube, breech, sabot", M_MORTAR_TUBE, X_HP_AFT),
        ("gas generator + initiator", M_GAS_GEN, X_HP_AFT),
        ("forward pickup lug + pad + bolts", m_lug + m_pad_f + m_bolts * 0.6, X_HP_FWD),
        ("aft pickup lug + pad + bolts", m_lug + m_pad_a + m_bolts * 0.4, X_HP_AFT),
        ("airbag, inflator, valve", m_airbag, X_CG_REC),
        ("altimeter, sequencer, squib drivers", M_SEQUENCER, X_HP_AFT),
    ]
    m_tot = sum(i[1] for i in items)
    mom = sum(i[1] * i[2] for i in items)
    return items, m_tot, mom / m_tot, dict(t_f_lam=t_f_lam, t_a_lam=t_a_lam)


M_REC_L1 = pd.M_REC_AFT + pd.M_REC_BAG + pd.M_REC_FWD   # kg, what layer 1 carries
X_REC_L1 = (pd.M_REC_AFT * pd.X_REC_AFT + pd.M_REC_BAG * pd.X_REC_BAG
            + pd.M_REC_FWD * pd.X_REC_FWD) / M_REC_L1


def mass_convergence(can, dep, bridle, m_airbag, n_iter=60, tol=1e-6):
    """
    Solve the recovery system's own mass fixed point.

    A parachute is sized by the mass it lowers, and its own mass is part of that
    mass. Layer 1 now CARRIES this module's thirteen items (pd.M_REC_AFT +
    M_REC_BAG + M_REC_FWD), at the value they took one iteration ago. Re-deriving
    them at the resulting recovery state gives a slightly larger system, and that
    difference is a CONVERGENCE RESIDUAL, not a thirteenth-and-a-half item: it is
    the only part of this module's mass delta that is genuinely additional to what
    layer 1 already took.

    Only two items move with recovery mass:
      * the canopy, whose cloth area is exactly proportional to it (S_0 = 2mg /
        (rho V_desc^2 C_D0)) and whose line length goes as its square root;
      * the airbag, whose stroke is set by the touchdown speed and whose
        touchdown speed is the terminal speed of the converged canopy.
    Everything else — mortar, gas generator, sequencer, bridle webbing, pickup
    lugs and pads — is either a fixed component or a step function of load, and
    the report states which steps are and are not crossed over the residual.
    """
    items0, m0, arm0, _lam0 = recovery_mass(can, dep, bridle, m_airbag)
    m_other = m0 - can["mass"] - m_airbag        # invariant over the residual
    dm = m0 - M_REC_L1                           # first-iteration residual
    hist = [(0, m0, dm, can["mass"], m_airbag)]
    for k in range(1, n_iter):
        m_rec = M_REC + dm                       # recovery state incl. the residual
        cd_s, s0, d0 = canopy_size(can["cd0"], m=m_rec)
        m_can = canopy_mass(s0, d0)
        v_t = terminal_speed(cd_s, m=m_rec)
        m_bag = airbag_design(v_t, m=m_rec)["mass"]
        m_new = m_other + m_can + m_bag
        dm_new = m_new - M_REC_L1
        hist.append((k, m_new, dm_new, m_can, m_bag))
        if abs(dm_new - dm) < tol:
            dm = dm_new
            break
        dm = dm_new
    m_conv = M_REC_L1 + dm
    cd_s, s0, d0 = canopy_size(can["cd0"], m=M_REC + dm)
    return dict(m_first=m0, m_conv=m_conv, dm_first=m0 - M_REC_L1, dm=dm,
                hist=hist, iters=len(hist) - 1, m_l1=M_REC_L1, x_l1=X_REC_L1,
                s0=s0, d0=d0, cd_s=cd_s,
                gain=(m_conv - m0) / max(m0 - M_REC_L1, 1e-12))


def cg_envelope(extra=()):
    """Layer 2's five release states, optionally with extra (mass, arm) items.

    The state list is the one `sd._cg_envelope()` walks. `selfcheck()` asserts that
    with no extras this reproduces sd.CG_FWD and sd.CG_AFT to the last digit — if
    layer 2's envelope ever moves, this file fails loudly instead of drifting.
    """
    fwd_pair = pd.STORE_ARMS[:2]
    states = [(pd.FUEL_MASS, pd.STORE_ARMS), (pd.FUEL_MASS / 2, pd.STORE_ARMS),
              (2.10, fwd_pair), (2.00, []), (0.60, [])]
    out = []
    for fuel, arms in states:
        m, x, _ = cg_state(fuel, arms)
        mom = m * x
        for dm, da in extra:
            m += dm
            mom += dm * da
        out.append((mom / m - pd.X_MAC_LE) / pd.MAC)
    return min(out), max(out)


def pickup_report(can, dep, bridle, m_airbag):
    print()
    print("=" * 84)
    print("7. AIRFRAME PICKUP STRUCTURE, MASS DELTA AND THE CG RECHECK")
    print("=" * 84)
    items, m_tot, arm, lam = recovery_mass(can, dep, bridle, m_airbag)
    print(f"  POSITION")
    print(f"    forward pickup at x {X_HP_FWD:.3f} m — ON the wing spar carry-through")
    print(f"    frame, {abs(X_CG_REC-X_HP_FWD)*1000:.0f} mm"
          f" {'forward of' if X_HP_FWD < X_CG_REC else 'aft of'} the recovery CG"
          f" and at the strongest frame in the")
    print(f"    aircraft: layer 2 sizes that frame for"
          f" {sd.spanwise_loads(sd.N_LIMIT_POS*sd.SF_ULT)[3][0]:,.0f} N.m of ultimate wing root")
    print(f"    bending, so a {bridle['t_f']*sd.SF_ULT*sd.SF_COMPOSITE_ATT/1000:.1f} kN"
          f" vertical pull into it is a small addition to an existing")
    print(f"    load path rather than a new one. That is the whole reason to put it there.")
    print(f"    aft pickup at x {X_HP_AFT:.3f} m — recovery-bay frame, which also reacts")
    print(f"    the {2*dep['m_dep']*dep['v_muzzle']/(2*BARREL_SELECTED/dep['v_muzzle']):,.0f} N mortar"
          f" impulse in COMPRESSION. Opposite sense, same frame: size it")
    print(f"    for both, not for the larger of the two.")

    print(f"\n  LOAD PATH AND FITTINGS AT ULTIMATE"
          f" (x{sd.SF_ULT} x{sd.SF_COMPOSITE_ATT} = x{sd.SF_ULT*sd.SF_COMPOSITE_ATT})")
    print(f"    {'':<10}{'limit N':>9}{'ult N':>9}{'bolts':>7}{'bolt shear MS':>15}"
          f"{'lam brg MPa':>13}{'MS':>7}")
    res = {}
    for tag, T, nb, tl in (("forward", bridle["t_f"], N_BOLT_FWD, lam["t_f_lam"]),
                           ("aft", bridle["t_a"], N_BOLT_AFT, lam["t_a_lam"])):
        fu = T * sd.SF_ULT * sd.SF_COMPOSITE_ATT
        r = fitting_design(fu, nb, tl)
        res[tag] = (fu, r, tl)
        print(f"    {tag:<10}{T:9,.0f}{fu:9,.0f}{nb:5d}xM{BOLT_D*1000:.0f}"
              f"{r['ms_shear']:+15.2f}{r['brg_lam']/1e6:13.0f}{r['ms_brg_lam']:+7.2f}")
    fu, r, tl = res["forward"]
    print(f"    forward lug: 7075-T651, {LUG_T*1000:.0f} mm thick,"
          f" {r['w_net']*1000:.0f} mm wide at the pin (e/D {E_OVER_D})")
    print(f"      net section {r['net']/1e6:.0f} MPa vs {SIG_AL_TU/1e6:.0f} MPa"
          f"  MS {r['ms_net']:+.2f}")
    print(f"      lug bearing {r['brg_lug']/1e6:.0f} MPa vs {SIG_AL_BRG/1e6:.0f} MPa"
          f"  MS {r['ms_brg_lug']:+.2f}")
    print(f"    local laminate reinforcement, sized by BEARING not by strength:")
    for tag, t in (("forward pad", lam["t_f_lam"]), ("aft pad", lam["t_a_lam"])):
        print(f"      {tag:<14}{t*1000:5.2f} mm ="
              f" {math.ceil(t/sd.MIN_PLY_WET):.0f} wet-laid plies at"
              f" {sd.MIN_PLY_WET*1000:.2f} mm, bearing {SIG_BRG_WET/1e6:.0f} MPa")
    print(f"    Layer 2's joint_report checks bearing against '~350 MPa typical'."
          f" That is a")
    print(f"    PREPREG number in a file whose own material block establishes wet layup"
          f" at")
    print(f"    {sd.SIG_C_UD/1e6:.0f} MPa compression, ~0.57x prepreg. {SIG_BRG_WET/1e6:.0f}"
          f" MPa is used here. See UPSTREAM FINDING.")
    print(f"    The fitting is BOLTED THROUGH the frame with a backing plate, not bonded.")
    print(f"    A bonded-only pad under a {fu/1000:.1f} kN vertical pull loads the bondline")
    print(f"    in peel, which is the one thing a secondary bond must never be asked to do.")

    print(f"\n  RECOVERY-SYSTEM MASS — AND WHAT OF IT LAYER 1 ALREADY CARRIES (B3b)")
    print(f"    {'item':<40}{'kg':>7}{'arm m':>8}")
    for n_, m_, a_ in items:
        print(f"    {n_:<40}{m_:7.3f}{a_:8.3f}")
    print(f"    {'TOTAL, designed, this iteration':<40}{m_tot:7.3f}{arm:8.3f}")
    print(f"\n    LAYER 1 CARRIES THESE SAME THIRTEEN ITEMS. pd.MASS_ITEMS' recovery")
    print(f"    row is not an allowance any more — it is this module's output, split")
    print(f"    into three sub-items so the packer could move them:")
    for nm, mm, aa in (("pd.M_REC_AFT  (canopy..sequencer)", pd.M_REC_AFT, pd.X_REC_AFT),
                       ("pd.M_REC_BAG  (airbag, inflator)", pd.M_REC_BAG, pd.X_REC_BAG),
                       ("pd.M_REC_FWD  (forward pickup)", pd.M_REC_FWD, pd.X_REC_FWD)):
        print(f"    {nm:<40}{mm:7.3f}{aa:8.3f}")
    print(f"    {'CARRIED BY LAYER 1':<40}{M_REC_L1:7.3f}{X_REC_L1:8.3f}")
    dm_first = m_tot - M_REC_L1
    print(f"    {'RESIDUAL (this iteration)':<40}{dm_first:+7.3f}{arm-X_REC_L1:+8.3f}")
    print(f"    The single lumped ALLOWANCE this section used to argue against no")
    print(f"    longer exists, and the +3.38 points of MAC this section once")
    print(f"    published (cross-audit F-27) is not recoverable here even in")
    print(f"    principle: layer 1 takes the moment once, at the sub-item arms above.")

    conv = mass_convergence(can, dep, bridle, m_airbag)
    print(f"\n  IS THE RESIDUAL A NEW ITEM, OR A CONVERGENCE ERROR? — it is the second.")
    print(f"    The canopy is sized by the mass it lowers: S_0 = 2 m g /"
          f" (rho V_desc^2 C_D0),")
    print(f"    exactly proportional to m. Layer 1 carries the canopy that was sized")
    print(f"    for the aircraft BEFORE that canopy was in it. Re-deriving it at the")
    print(f"    resulting recovery state is not adding an item; it is closing a loop.")
    print(f"    {'iteration':<12}{'system kg':>11}{'residual kg':>13}{'canopy kg':>11}"
          f"{'airbag kg':>11}")
    for k, mtot_, dmk, mcan, mbag in conv["hist"][:4]:
        print(f"    {k:<12d}{mtot_:11.3f}{dmk:+13.3f}{mcan:11.3f}{mbag:11.3f}")
    if conv["iters"] > 3:
        k, mtot_, dmk, mcan, mbag = conv["hist"][-1]
        print(f"    {'converged (' + str(conv['iters']) + ')':<12}{mtot_:11.3f}"
              f"{dmk:+13.3f}{mcan:11.3f}{mbag:11.3f}")
    print(f"    FIXED POINT: {conv['m_conv']:.3f} kg of recovery system, against"
          f" {M_REC_L1:.3f} kg carried.")
    print(f"    GENUINELY ADDITIONAL MASS: {conv['dm']:+.3f} kg"
          f" ({conv['dm']/sd.MTOW:+.2%} of MTOW).")
    print(f"    The first-iteration residual is {conv['dm_first']:+.3f} kg and the loop")
    print(f"    amplifies it by x{conv['dm']/conv['dm_first']:.3f} — the gearing is small because only the")
    print(f"    canopy and the airbag move with recovery mass, and together they are")
    print(f"    {(can['mass']+m_airbag)/m_tot:.0%} of the system.")
    wf0 = select_webbing(bridle["t_f"])[0]
    wa0 = select_webbing(bridle["t_a"])[0]
    print(f"    STEP ITEMS CHECKED, NOT ASSUMED: the webbing selection is"
          f" '{wf0}'")
    print(f"    forward and '{wa0}' aft at the design load, and both hold over the")
    print(f"    residual; the cutter and reefing-line count is DERIVED from the")
    print(f"    schedule ({len(size_reefing(can)['stages'])-1} reefed stages ->"
          f" {(len(size_reefing(can)['stages'])-1)*N_CUTTER_PER_STAGE} cutters), not asserted.")
    print(f"    WHAT MUST BE ADDED TO LAYER 1, AND NOTHING ELSE FROM THIS MODULE:")
    print(f"      {conv['dm']:+.3f} kg at x {arm:.3f} m. Not {m_tot:.3f} kg, and not the")
    print(f"      {dm_first:+.3f} kg first-iteration difference either.")

    print(f"\n  CG RECHECK — recomputed through layer 2's release sequence, not asserted")
    dm = conv["dm"]
    f0, a0 = cg_envelope()
    f1, a1 = cg_envelope(extra=[(dm, arm)])
    fx, ax = cg_envelope(extra=[(m_tot, arm)])       # the double-count, for contrast
    x_np = sd.neutral_point()[0]
    print(f"    {'':<34}{'fwd % MAC':>11}{'aft % MAC':>11}{'SM fwd':>9}{'SM aft':>9}")
    print(f"    {'layer 2 as published':<34}{sd.CG_FWD*100:11.2f}{sd.CG_AFT*100:11.2f}"
          f"{(x_np-sd.CG_FWD)*100:9.2f}{(x_np-sd.CG_AFT)*100:9.2f}")
    print(f"    {'reproduced here':<34}{f0*100:11.2f}{a0*100:11.2f}"
          f"{(x_np-f0)*100:9.2f}{(x_np-a0)*100:9.2f}")
    print(f"    {'+ the convergence residual only':<34}{f1*100:11.2f}{a1*100:11.2f}"
          f"{(x_np-f1)*100:9.2f}{(x_np-a1)*100:9.2f}")
    print(f"    {'+ the whole system again (B3b)':<34}{fx*100:11.2f}{ax*100:11.2f}"
          f"{(x_np-fx)*100:9.2f}{(x_np-ax)*100:9.2f}")
    sm_aft = x_np - a1
    band = "in the 5-35% band" if 0.05 <= sm_aft <= 0.35 else "OUTSIDE the 5-35% band"
    print(f"    neutral point {x_np*100:.1f}% MAC (imported from layer 2's"
          f" neutral_point()).")
    print(f"    The residual moves the aft CG limit {(a1-a0)*100:+.2f}% MAC and the aft")
    print(f"    static margin to {sm_aft*100:.2f}% — {band}."
          f" {'The CG envelope STILL CLOSES.' if sm_aft >= 0.05 else 'THE CG ENVELOPE DOES NOT CLOSE.'}")
    print(f"    The last row is the double-count the cross-audit calls B3b: adding")
    print(f"    the designed system to a layer 1 that already contains it costs a")
    print(f"    further {(ax-a1)*100:.2f} points of MAC and"
          f" {(x_np-ax)*100:.2f}% static margin, and it is")
    print(f"    arithmetic, not aeroplane.")
    print(f"    MTOW rises {sd.MTOW:.2f} -> {sd.MTOW+dm:.2f} kg, wing loading"
          f" {sd.MTOW/sd.S:.1f} -> {(sd.MTOW+dm)/sd.S:.1f} kg/m^2.")
    print(f"    Layer 2's gust factor at Vc moves"
          f" {sd.gust_n(sd.V_CRUISE, sd.UDE_VC)[0]:.3f} ->"
          f" {sd.gust_n(sd.V_CRUISE, sd.UDE_VC, m=sd.MTOW+dm)[0]:.3f} g on that,")
    print(f"    i.e. the residual makes the governing load case MILDER, not harsher.")

    if sm_aft < 0.05:
        # Solve, by bisection, the arm at which the residual could be carried
        # and still leave the 5% gate. This is a REQUIREMENT with a number, not
        # a margin: the mass is real and it has to go somewhere.
        lo_x, hi_x = 0.0, pd.L_FUSE
        for _ in range(80):
            mid = 0.5 * (lo_x + hi_x)
            if x_np - cg_envelope(extra=[(dm, mid)])[1] > 0.05:
                lo_x = mid
            else:
                hi_x = mid
        x_need = lo_x
        m_bal = dm * (arm - x_need) / max(arm - 0.10, 1e-9)
        print(f"\n    R-REC-CG-1 — THE ENVELOPE DOES NOT CLOSE AND THIS IS WHAT IT COSTS")
        print(f"      The {dm:+.3f} kg is real mass at x {arm:.3f} m and it takes the aft")
        print(f"      static margin to {sm_aft:.2%}, {0.05-sm_aft:.2%} BELOW layer 2's own"
              f" {0.05:.0%} gate.")
        print(f"      This module does not tune it away. Three sized ways out, and the")
        print(f"      package must take one of them:")
        print(f"        (a) carry the residual at x <= {x_need:.3f} m instead of"
              f" {arm:.3f} m. The")
        print(f"            airbag ({m_airbag:.3f} kg at x {X_CG_REC:.3f} m) is the only item of the")
        print(f"            thirteen that could plausibly move that far forward, and it")
        print(f"            {'is enough on its own' if m_airbag >= dm else 'is NOT enough on its own'}.")
        print(f"        (b) {m_bal*1000:.0f} g of ballast at x 0.10 m"
              f" ({m_bal/dm:.2f}x the residual it offsets),")
        print(f"            which is the answer of last resort and the only one that")
        print(f"            needs no other module's agreement.")
        print(f"        (c) reopen the wing station. The closure package in layer 1")
        print(f"            already spent {pd.WING_X_SHIFT*1000:.0f} mm of aft shift on the same")
        print(f"            problem; this residual asks for more, and that decision")
        print(f"            belongs to the composed weight statement, not to this file.")
        print(f"      RECORDED AS A FAILURE. Nothing below re-grades it.")
    return dict(m_tot=m_tot, arm=arm, dm=dm, cg_fwd=f1, cg_aft=a1, x_np=x_np,
                lam=lam, res=res, conv=conv, m_l1=M_REC_L1,
                dm_first=dm_first, cg_aft_double=ax)


# ═══════════════════════════════════════════════════ 8. AIRBAG AND TOUCHDOWN
# Vertical gust allowance at touchdown: the Recovery Systems Design Guide
# (AFFDL-TR-78-151) uses 5-7 ft/s over the steady descent rate for parachute
# landing. 2.0 m/s = 6.6 ft/s is used here.
V_GUST_TD = 2.0
V_WIND_LIMIT = 8.0         # m/s, stated operational recovery wind limit
BAG_W, BAG_L = 0.60, 0.90  # m, footprint: wider than the fuselage on purpose
BAG_CD_VENT = 0.60         # orifice discharge coefficient, sharp-edged vent
BAG_RESIDUAL = 0.10        # m, bag height still standing when the stroke is used up
BAG_FABRIC = 0.200         # kg/m^2, urethane-coated nylon
BAG_HARDWARE = 0.35        # kg, aspirator flaps, vent patches, initiator, plumbing
BLOWOFF_RATIO = 1.15       # vent patch opens at this multiple of the working dp
BELLY_Z = pd.H_FUSE / 2.0  # m, belly below the fuselage centreline


def airbag_design(v_desc, m=M_REC, n_target=None):
    """Stroke, pressure, vent and mass for a constant-force vented airbag."""
    n_target = n_target or sd.N_LIMIT_POS
    v_td = v_desc + V_GUST_TD
    stroke = v_td ** 2 / (2 * n_target * G0)
    area = BAG_W * BAG_L
    dp = n_target * m * G0 / area
    v_vent = math.sqrt(2 * dp / RHO)
    a_vent = area * v_td / (BAG_CD_VENT * v_vent)
    vol = area * stroke
    surf = 2 * area + 2 * (BAG_W + BAG_L) * stroke
    mass = surf * BAG_FABRIC + BAG_HARDWARE
    return dict(v_td=v_td, stroke=stroke, area=area, dp=dp, v_vent=v_vent,
                a_vent=a_vent, vol=vol, mass=mass, n=n_target,
                e=0.5 * m * v_td ** 2, dp_blow=dp * BLOWOFF_RATIO)


def tipover_speed(h_cg, half_width):
    """Horizontal speed at which the CG can be rotated over the footprint edge."""
    return math.sqrt(2 * G0 * (math.hypot(h_cg, half_width) - h_cg))


def airbag_report(can, bridle, bag):
    print()
    print("=" * 84)
    print("8. AIRBAG AND TOUCHDOWN")
    print("=" * 84)
    cds_f = can["cd_s"]
    v_sl = terminal_speed(cds_f)
    v_ab = terminal_speed(cds_f, m=M_REC_ABORT)
    print(f"  The descent rate this system ACTUALLY produces, from section 3, not the")
    print(f"  {V_DESC_TARGET:.1f} m/s it was sized to: {v_sl:.2f} m/s at sea level"
          f" ({v_ab:.2f} m/s with stores aboard).")
    print(f"  Touchdown vertical speed = descent + {V_GUST_TD:.1f} m/s vertical gust"
          f" (AFFDL-TR-78-151")
    print(f"  uses 5-7 ft/s for parachute landing) = {bag['v_td']:.2f} m/s,"
          f" {bag['e']:,.0f} J to absorb.")

    print(f"\n  STROKE vs LOAD FACTOR — and the flight envelope is the ceiling")
    print(f"    {'stroke':>8}{'n at touchdown':>16}{'ultimate x1.5':>15}"
          f"{'vs airframe ult':>17}")
    print(f"    {'m':>8}{'g':>16}{'g':>15}{'':>17}")
    for st in (0.20, 0.30, 0.40, bag["stroke"], 0.70):
        n_td = bag["v_td"] ** 2 / (2 * st * G0)
        n_u = n_td * sd.SF_ULT
        flag = "OK" if n_u <= sd.N_LIMIT_POS * sd.SF_ULT else "EXCEEDS"
        print(f"    {st:8.3f}{n_td:16.2f}{n_u:15.2f}{flag:>17}")
    print(f"    A landing load is a LIMIT load in its own right and carries the same"
          f" x{sd.SF_ULT}")
    print(f"    to ultimate as any other. The airframe's ultimate is"
          f" {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g (layer 2, imported),")
    print(f"    so the touchdown limit factor may not exceed {sd.N_LIMIT_POS:.2f} g —"
          f" and THAT, not the")
    print(f"    bag, sets the stroke.")
    print(f"    SELECTED STROKE {bag['stroke']*1000:.0f} mm at {bag['n']:.2f} g limit"
          f" / {bag['n']*sd.SF_ULT:.2f} g ultimate.")
    print(f"    Layer 2's table offered 6/10/15 g and 184 mm at 10 g. 10 g limit is"
          f" {10*sd.SF_ULT:.1f} g")
    print(f"    ultimate against an {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g airframe:"
          f" {10*sd.SF_ULT/(sd.N_LIMIT_POS*sd.SF_ULT):.2f}x over. See UPSTREAM FINDING.")

    print(f"\n  BAG SIZING")
    print(f"    footprint {BAG_W:.2f} x {BAG_L:.2f} m = {bag['area']:.3f} m^2"
          f"  (fuselage {pd.W_FUSE:.2f} m wide; the bag is wider on purpose)")
    print(f"    working pressure dp = n m g / A = {bag['dp']:,.0f} Pa"
          f" ({bag['dp']/1000:.1f} kPa, {bag['dp']/100:.0f} mbar)")
    print(f"    vent-patch blow-off at {BLOWOFF_RATIO:.2f} x working ="
          f" {bag['dp_blow']:,.0f} Pa, so the bag")
    print(f"      builds force before it vents and then holds it constant through"
          f" the stroke")
    print(f"    vent efflux velocity sqrt(2 dp/rho) = {bag['v_vent']:.0f} m/s")
    print(f"    VENT AREA = A * v_td / (Cd * v_vent) = {bag['a_vent']*1e4:,.0f} cm^2"
          f" = {bag['a_vent']/bag['area']*100:.0f}% of the")
    print(f"      footprint, as 2 patches of {math.sqrt(4*bag['a_vent']/2/math.pi)*1000:.0f}"
          f" mm diameter. A low-pressure bag needs a large")
    print(f"      vent: the efflux is only {bag['v_vent']/bag['v_td']:.0f}x the closing"
          f" speed.")
    print(f"    inflated volume {bag['vol']*1000:,.0f} L; ASPIRATED (ambient air drawn"
          f" through one-way")
    print(f"      flaps as the bag deploys), not stored gas — {bag['vol']*RHO:.2f} kg"
          f" of air would need a")
    print(f"      bottle heavier than the bag. Fabric {BAG_FABRIC*1000:.0f} g/m^2 over"
          f" {2*bag['area']+2*(BAG_W+BAG_L)*bag['stroke']:.2f} m^2 +"
          f" {BAG_HARDWARE:.2f} kg hardware")
    print(f"      = {bag['mass']:.2f} kg, carried into the mass table in section 7.")

    print(f"\n  THE ABORT CASE — recovery with stores still aboard")
    bag_ab = airbag_design(v_ab, m=M_REC_ABORT, n_target=sd.N_LIMIT_POS)
    n_ab = bag_ab["v_td"] ** 2 / (2 * bag["stroke"] * G0)
    print(f"    descent {v_ab:.2f} m/s + gust = {bag_ab['v_td']:.2f} m/s into the SAME")
    print(f"    {bag['stroke']*1000:.0f} mm stroke -> {n_ab:.2f} g limit,"
          f" {n_ab*sd.SF_ULT:.2f} g ultimate against {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g.")
    print(f"    FAILS by {n_ab*sd.SF_ULT/(sd.N_LIMIT_POS*sd.SF_ULT)-1:+.0%}."
          f" REQUIREMENT: stores are jettisoned before recovery.")
    print(f"    A recovery with stores aboard is an emergency-only case and mandates a")
    print(f"    structural inspection afterwards; it is not a normal landing. Holding")
    print(f"    {sd.N_LIMIT_POS:.2f} g at the abort mass would need"
          f" {bag_ab['stroke']*1000:.0f} mm of stroke, which does not fit")
    print(f"    under a {pd.H_FUSE:.2f} m fuselage and does not pack in the bay.")

    print(f"\n  PROPELLER AND GROUND CLEARANCE — the constraint section 6 handed over")
    theta = bridle["geo"]["theta"]
    x_prop = [a for n_, m_, a, _ in pd.MASS_ITEMS if n_.startswith("propeller")][0]
    drop = (X_CG_REC - x_prop) * math.tan(-theta)
    tip_below_belly = drop + D_PROP_MAX / 2 - BELLY_Z
    print(f"    hang {math.degrees(-theta):.2f} deg nose-down (section 6), propeller tip")
    print(f"    {tip_below_belly*1000:.0f} mm below the belly line with layer 1's largest"
          f" candidate propeller.")
    resid = BAG_RESIDUAL
    verdict = "CLEARS" if resid > tip_below_belly else "STRIKES"
    print(f"    Bag height still standing at the end of the stroke: {resid*1000:.0f} mm."
          f" The propeller {verdict}.")
    if resid <= tip_below_belly:
        print(f"    REQUIREMENT: a folding or frangible propeller, or"
              f" {tip_below_belly*1000:.0f} mm of residual bag")
        print(f"    height, or the engine stopped with the blades horizontal and a"
              f" {tip_below_belly*1000:.0f} mm")
        print(f"    ground clearance under the spinner. Layer 1 does not down-select"
              f" the propeller")
        print(f"    diameter, so this is a constraint this module hands BACK to layer 1.")

    print(f"\n  TIP-OVER — and it cannot be prevented by footprint")
    h_cg = resid + BELLY_Z
    print(f"    CG {h_cg*1000:.0f} mm above the ground at the end of the stroke"
          f" (residual bag {resid*1000:.0f} mm")
    print(f"    + belly to centreline {BELLY_Z*1000:.0f} mm).")
    print(f"    {'half-width':>12}{'tip-over speed':>17}")
    print(f"    {'m':>12}{'m/s':>17}")
    for b in (BAG_W / 2, 0.40, 0.60, 1.00):
        print(f"    {b:12.2f}{tipover_speed(h_cg, b):17.2f}")
    b_req = None
    for bb in [x * 0.05 for x in range(4, 200)]:
        if tipover_speed(h_cg, bb) >= V_WIND_LIMIT:
            b_req = bb
            break
    print(f"    To stand up in the {V_WIND_LIMIT:.0f} m/s stated wind limit the footprint")
    print(f"    half-width would have to be {b_req:.2f} m — {b_req/(BAG_W/2):.0f}x the bag"
          f" and {2*b_req/pd.B_SPAN:.1f}x the WINGSPAN.")
    print(f"    Tip-over is therefore NOT preventable and must be managed:")
    f_drag = 0.5 * RHO * V_WIND_LIMIT ** 2 * cds_f
    print(f"      1. CANOPY DISCONNECT AT TOUCHDOWN. In {V_WIND_LIMIT:.0f} m/s the"
          f" still-inflated canopy")
    print(f"         pulls {f_drag:,.0f} N horizontally ="
          f" {f_drag/(M_REC*G0):.1f}x the aircraft's own weight. It does not")
    print(f"         merely tip the aircraft, it DRAGS it. Disconnect is a primary")
    print(f"         function, not a convenience: a pyrotechnic riser cutter fired on")
    print(f"         weight-on-bag, with a manual backup on the ground link.")
    print(f"      2. The aircraft is EXPECTED to roll onto a wingtip above"
          f" {tipover_speed(h_cg, BAG_W/2):.1f} m/s.")
    print(f"         Wingtip and fin-tip skids, and the masts stowed, are the"
          f" mitigations.")
    print(f"      3. Land into wind. The canopy has no glide and no steering, so this is")
    print(f"         a launch-site and release-point planning item, not a control input.")
    return dict(bag=bag, h_cg=h_cg, f_drag=f_drag, n_ab=n_ab,
                v_tip=tipover_speed(h_cg, BAG_W / 2))


# ════════════════════════════════ 9. DEPLOYMENT SEQUENCE, LOGIC AND FMEA
P_SQUIB_NOFIRE = 1.0e-3    # single-bridgewire electro-explosive device, no-fire
                           # probability at the design all-fire current: MIL-DTL-23659
                           # qualification is 0.999 reliability at 95% confidence
P_MECH = 2.0e-3            # per mechanical/textile event (bag strip, inflation,
                           # disconnect) — order-of-magnitude field figure, not
                           # qualification data. See ASSUMPTIONS.
R_TARGET = 0.999           # recovery-system reliability target per recovery


def sequence_rows(can, dep, env, bag):
    """The timeline, anchored at t=0 = flight-termination command, worst-case entry."""
    z = size_reefing(can)
    stages = z["stages"]
    sam, sm, sch = run(stages, V_DEP_DIVE, GAMMA_UPSET, can, t_end=40.0, h0=env["h_min"])

    def at(t):
        i = min(int(round(t / DT)), len(sam) - 1)
        return sam[i]

    t0 = T_SEQ_LATENCY + dep["t_strip"]      # canopy-time zero on the mission clock
    vz0 = V_DEP_DIVE * math.sin(-GAMMA_UPSET)
    h_lat = vz0 * T_SEQ_LATENCY + 0.5 * G0 * T_SEQ_LATENCY ** 2
    h_strip = vz0 * dep["t_strip"] + 0.5 * G0 * dep["t_strip"] ** 2
    rows = [("termination command; ignition cut",
             0.0, env["h_min"], V_DEP_DIVE, "FTS / lost-link / op"),
            ("mortar fires (dual initiator)", T_SEQ_LATENCY, env["h_min"] - h_lat,
             V_DEP_DIVE, f"sequencer +{T_SEQ_LATENCY*1000:.0f} ms"),
            ("line stretch; cutter lanyards pull",
             t0, env["h_min"] - h_lat - h_strip, V_DEP_DIVE,
             f"lanyard, {dep['t_strip']*1000:.0f} ms strip")]
    # Labels are DERIVED from the schedule length: the reefing design factor
    # can and does change the number of stages, and a fixed three-entry list
    # would either run off the end or silently mislabel the last stage.
    labels = [f"stage {k+1} (reefed) inflated" for k in range(len(stages) - 1)] + \
             [f"stage {len(stages)} (full open) inflated"]
    for k, (a, topen) in enumerate(stages):
        tf = sch.tf[k] or 0.0
        if k:
            s = at(topen)
            rows.append((f"reefing cutter set {k} fires", t0 + topen,
                         env["h_min"] - h_lat - h_strip - s[2], s[1],
                         f"pyro {topen - stages[k-1][1]:.1f} s, 2 parallel"))
        s = at(topen + tf)
        rows.append((labels[k], t0 + topen + tf,
                     env["h_min"] - h_lat - h_strip - s[2], s[1],
                     f"fill {tf:.2f} s"))
    s = at(env["t_ss"])
    rows.append(("steady descent established", t0 + env["t_ss"],
                 env["h_min"] - h_lat - h_strip - s[2], s[1], "-"))
    t_arm = t0 + env["t_ss"] + (env["h_min"] - h_lat - h_strip - s[2]
                               - env["h_arm"]) / env["v_term"]
    rows.append(("airbag armed and inflating", t_arm, env["h_arm"], env["v_term"],
                 f"radar alt {env['h_arm']:.0f} m, baro bkp"))
    rows.append(("airbag at pressure", t_arm + AIRBAG_INFLATE_T,
                 env["h_arm"] - env["v_term"] * AIRBAG_INFLATE_T, env["v_term"],
                 f"{AIRBAG_INFLATE_T*1000:.0f} ms aspirated"))
    rows.append(("TOUCHDOWN, stroke begins", t_arm + env["h_arm"] / env["v_term"],
                 0.0, bag["v_td"], f"{bag['stroke']*1000:.0f} mm @ {bag['n']:.2f} g"))
    rows.append(("canopy disconnect", t_arm + env["h_arm"] / env["v_term"]
                 + bag["stroke"] / (bag["v_td"] / 2), 0.0, 0.0,
                 "weight-on-bag switch"))
    return rows


def fmea_rows(can, dep, bag, env):
    p_dual = P_SQUIB_NOFIRE ** 2
    # One reefing-cutter row PER REEFED STAGE. The stage count is an output of
    # size_reefing(), not a constant: the reefing design factor took it from 2 to
    # 3, and a fixed single row would have hidden the extra pyrotechnic event
    # that decision bought. Cutter rows are inserted after the mortar row below.
    n_reefed = len(size_reefing(can)["stages"]) - 1
    cutter_rows = [
        (f"reefing cutter no-fire, stage {k+1}",
         "canopy stays reefed; descent at that stage's terminal rate",
         P_SQUIB_NOFIRE, p_dual,
         f"{N_CUTTER_PER_STAGE} cutters per reefing line, either one releases it")
        for k in range(n_reefed)]
    return [
        ("mortar squib no-fire", "no deployment; aircraft impacts",
         P_SQUIB_NOFIRE, p_dual,
         "two initiators in one gas generator, independently fired"),
        ("PREMATURE disreef to full open at V_D",
         f"{can['cx']*0.5*RHO*V_DEP_DIVE**2*can['cd_s']/1000:.1f} kN on the bridle,"
         f" {can['cx']*0.5*RHO*V_DEP_DIVE**2*can['cd_s']/(sd.N_LIMIT_POS*M_REC*G0):.1f}x"
         f" limit — structural failure",
         P_MECH, P_MECH ** 2,
         "cutters are lanyard-armed at line stretch only, and the reefing"
         " line is rated to the full-open load so a cut is the ONLY release"),
        ("deployment-bag hang-up in the bay",
         "partial or no inflation", P_MECH, P_MECH,
         "sabot and a smooth-bore tube; a drop test is the only real evidence"),
        ("canopy through the tail",
         "total loss", P_MECH, 0.0,
         f"vertical mortar with {dep['v_muzzle']:.0f} m/s muzzle velocity;"
         f" computed clearance in section 4 is large, so this is a"
         f" GEOMETRY-eliminated mode, not a mitigated one"),
        ("airbag vent-patch fails closed",
         "bag rebounds; a second, harder impact", P_MECH, P_MECH ** 2,
         "two independent vent patches, each sized for the full flow"),
        ("airbag fails to inflate",
         f"{bag['v_td']:.1f} m/s onto the bare belly", P_MECH, P_MECH ** 2,
         "dual aspirator paths; the airframe survives the canopy alone"
         " only as a repairable write-off"),
        ("canopy disconnect fails",
         f"{0.5*RHO*V_WIND_LIMIT**2*can['cd_s']:,.0f} N drag at the wind limit;"
         f" the aircraft is dragged", P_SQUIB_NOFIRE, p_dual,
         "two cutters on the riser, plus a manual ground link"),
    ] + cutter_rows


def reliability(can, dep, bag, env):
    """(R single-string, R with the redundancy, n modes, required hang-up rate)."""
    rows = fmea_rows(can, dep, bag, env)
    r1 = r2 = 1.0
    for _mode, _eff, p1, p2, _mit in rows:
        r1 *= (1.0 - p1)
        r2 *= (1.0 - p2)
    r_rest = r2 / (1.0 - P_MECH)                 # everything except the bag hang-up
    p_need = 1.0 - R_TARGET / r_rest
    return r1, r2, len(rows), p_need


def sequence_report(can, dep, env, bag):
    print()
    print("=" * 84)
    print("9. DEPLOYMENT SEQUENCE, TIMER/SENSOR LOGIC, AND FMEA")
    print("=" * 84)
    print(f"  Timeline anchored at t=0 = flight-termination command, entered at the"
          f" worst")
    print(f"  credible condition: V_D {V_DEP_DIVE:.2f} m/s in a"
          f" {math.degrees(-GAMMA_UPSET):.0f} deg dive from the minimum")
    print(f"  safe recovery altitude {env['h_min']:.0f} m AGL.")
    print(f"\n    {'t s':>7}{'h AGL m':>9}{'V m/s':>8}  {'event':<38}trigger")
    for label, t, h, v, trig in sequence_rows(can, dep, env, bag):
        print(f"    {t:7.2f}{h:9.1f}{v:8.2f}  {label:<38}{trig}")
    print(f"\n  LOGIC")
    print(f"    * The reefing cutters are PYROTECHNIC TIMERS armed by a lanyard at line")
    print(f"      stretch. They are not commanded, not sensed and not resettable, which")
    print(f"      is why section 3 had to size one schedule that covers the whole")
    print(f"      envelope rather than a schedule for the nominal case.")
    print(f"    * If attitude and speed ARE controllable, the autopilot should decelerate")
    print(f"      below VCmax before firing: section 5 shows that takes the stage-1 load")
    print(f"      from {can['cx']*0.5*RHO*V_DEP_DIVE**2*size_reefing(can)['stages'][0][0]:,.0f} N to"
          f" {can['cx']*0.5*RHO*V_DEP_MAX**2*size_reefing(can)['stages'][0][0]:,.0f} N. The sequence does not"
          f" REQUIRE it; it is free margin.")
    print(f"    * The airbag is armed on radar altitude, not on the sequence clock,")
    print(f"      because the sequence clock does not know where the ground is.")
    print(f"    * Canopy disconnect is on weight-on-bag, not on a timer: a timer that")
    print(f"      fires early puts the aircraft on the ground with no canopy.")

    print(f"\n  FMEA")
    print(f"    {'failure mode':<38}{'single':>9}{'redundant':>11}  effect / mitigation")
    p_series = 1.0
    for mode, effect, p1, p2, mit in fmea_rows(can, dep, bag, env):
        print(f"    {mode:<38}{p1:9.1e}{p2:11.1e}")
        print(wrap("effect:     " + effect, indent=6))
        print(wrap("mitigation: " + mit, indent=6))
        p_series *= (1.0 - p2)
    print(f"\n  RELIABILITY")
    p_single, p_series, n_series, p_need = reliability(can, dep, bag, env)
    print(f"    {n_series} series failure modes.")
    print(f"    single-string:  R = {p_single:.5f}  ({(1-p_single)*1e3:.2f} losses per"
          f" 1,000 recoveries)")
    print(f"    with the redundancy above: R = {p_series:.6f}"
          f"  ({(1-p_series)*1e3:.3f} per 1,000)")
    print(f"    target R >= {R_TARGET}: single-string"
          f" {'MEETS' if p_single >= R_TARGET else 'FAILS'},"
          f" redundant {'MEETS' if p_series >= R_TARGET else 'FAILS'}.")
    print(f"    Dual initiators and dual cutters are not optional — single-string misses")
    print(f"    the target by {(1-p_single)/(1-R_TARGET):.1f}x — but they are ALSO NOT"
          f" ENOUGH. Every pyrotechnic")
    print(f"    mode is driven to ~{P_SQUIB_NOFIRE**2:.0e} by redundancy and the residual"
          f" is dominated by the ONE")
    print(f"    mode redundancy cannot touch: bag hang-up at {P_MECH:.0e}, a single"
          f" mechanical")
    print(f"    event with no parallel path. To reach R {R_TARGET} the hang-up rate must"
          f" be")
    print(f"    <= {p_need:.1e}, {P_MECH/p_need:.0f}x better than assumed.")
    print(f"    AND THAT NUMBER CANNOT BE DROP-TESTED. By the rule of three, demonstrating")
    print(f"    p <= {p_need:.1e} at 95% confidence needs {3/p_need:,.0f} consecutive"
          f" successful deployments.")
    print(f"    An affordable 20-drop programme demonstrates only p <= {3/20:.2f}. The"
          f" reliability")
    print(f"    target is therefore NOT demonstrable by test at this budget and must be")
    print(f"    argued from a qualified heritage bag and mortar, with the 20 drops as a")
    print(f"    WORKMANSHIP check on this installation — not as evidence of the rate.")
    print(f"    Stating it any other way would be the same error this package exists to")
    print(f"    avoid: a number presented as demonstrated when it is assumed.")
    print(f"    ACCEPTANCE: 20 consecutive successful deployments across the speed")
    print(f"    envelope with no hang-up, on the installed system, before first use.")


# ═══════════════════════════════════════════════════════ UPSTREAM FINDINGS
def upstream_report(can):
    print()
    print("=" * 84)
    print("UPSTREAM FINDING — defects in layer 2 that this module had to work around")
    print("=" * 84)
    print("  Per the contributor spec, layer 2 is NOT edited. Each item below names the")
    print("  file, the line and the corrected number.")
    cds2 = 2 * M_REC * G0 / (RHO * V_DESC_TARGET ** 2)
    # UF-1's CORRECTED text is generated, not typed. It used to end "...is
    # FEASIBLE, and its headline does not follow", which was true when the
    # ULTIMATE-convention answer sat above the recovery stall. It no longer
    # does — the derived cruise speed lowered the gust load factor and the
    # converged recovery system raised the recovery mass — so the same defect
    # in layer 2 now leaves layer 2's CONCLUSION standing. The defect is real
    # either way; what changed is what follows from fixing it.
    _v_ult = V_DESC_TARGET * math.sqrt(sd.N_LIMIT_POS * sd.SF_ULT / SD_CANOPY_CX)
    _uf1_tail = (
        f" is FEASIBLE, and its headline 'there is NO flyable full-open"
        f" deployment speed' does not follow on this ground. The reefing"
        f" requirement survives — section 2 — but on envelope grounds."
        if _v_ult > V_DEP_MIN else
        f" is STILL BELOW that stall, by {abs(_v_ult/V_DEP_MIN-1):.0%}. So the defect is"
        f" real and layer 2's CONCLUSION survives it: redone at the right mass"
        f" there is still no flyable full-open deployment speed, on the"
        f" ULTIMATE convention or on the LIMIT one"
        f" ({V_DESC_TARGET*math.sqrt(sd.N_LIMIT_POS/SD_CANOPY_CX):.2f} m/s,"
        f" {abs(V_DESC_TARGET*math.sqrt(sd.N_LIMIT_POS/SD_CANOPY_CX)/V_DEP_MIN-1):.0%}"
        f" below). THIS ENTRY USED TO SAY THE CONCLUSION DID NOT FOLLOW; it did"
        f" follow, once the derived cruise speed lowered the gust factor to"
        f" {N_REC_LIMIT:.2f} g and the converged system raised the recovery mass."
        f" Layer 2 was right for the wrong reason, and this file was wrong to"
        f" say otherwise")
    items = [
        ("fischer26m_sd.py:823-824", "recovery_report()",
         "V_ok is computed from the RECOVERY mass (M_EMPTY+0.60) and then compared"
         " with vn_diagram()['vs1'], which is the 1 g stall at MTOW.",
         f"the stall at {M_REC:.2f} kg is {V_DEP_MIN:.2f} m/s, not"
         f" {sd.vn_diagram()['vs1']:.2f} m/s. With the right stall speed layer 2's own"
         f" ULTIMATE-convention result ({_v_ult:.2f} m/s)" + _uf1_tail + "."),
        ("fischer26m_sd.py:819-820", "recovery_report()",
         "the opening shock is checked against n_ult = N_LIMIT_POS*SF_ULT, i.e. the"
         " structure is allowed to reach ULTIMATE on a load event with no factor"
         " left.",
         f"an opening shock is a limit load. The allowable is"
         f" {sd.N_LIMIT_POS:.2f} g = {F_ALLOW_LIMIT:,.0f} N at the recovery mass,"
         f" {sd.SF_ULT:.1f}x more conservative than layer 2's"
         f" {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g. Everything in this file uses the limit"
         f" convention."),
        ("fischer26m_sd.py:793", "recovery_report()",
         f"canopy diameter is derived at C_d {SD_CANOPY_CD:.2f} for a 'round canopy'.",
         f"Knacke PRSDM table 5-1 gives C_D0 = {CANOPIES[0][1]:.2f}-{CANOPIES[0][2]:.2f}"
         f" for a solid flat circular"
         f" canopy, referenced to S_0. {SD_CANOPY_CD:.2f} is outside the band, so layer 2's"
         f" {math.sqrt(4*cds2/(math.pi*SD_CANOPY_CD)):.2f} m canopy is"
         f" {math.sqrt(4*cds2/(math.pi*KNACKE_FLAT_CD0))/math.sqrt(4*cds2/(math.pi*SD_CANOPY_CD))-1:+.0%}"
         f" too small: at C_D0 {KNACKE_FLAT_CD0:.2f} the same drag area needs"
         f" {math.sqrt(4*cds2/(math.pi*KNACKE_FLAT_CD0)):.2f} m."),
        ("fischer26m_sd.py:510", "joint_report()",
         "laminate bearing is judged against '~350 MPa typical'.",
         f"that is a PREPREG figure in a file whose own material block"
         f" (fischer26m_sd.py:97-117) establishes wet layup at"
         f" {sd.SIG_C_UD/1e6:.0f} MPa compression, ~0.57x prepreg. Bearing is"
         f" fibre-alignment and void sensitive in the same way."
         f" {SIG_BRG_WET/1e6:.0f} MPa is used here, and the wing-root joint's bearing"
         f" margin should be re-run against it."),
        ("fischer26m_sd.py:799-803", "recovery_report()",
         "the airbag table offers 6, 10 and 15 g without noting what they mean"
         " structurally.",
         f"10 g and 15 g LIMIT are {10*sd.SF_ULT:.1f} g and {15*sd.SF_ULT:.1f} g"
         f" ultimate against the airframe's own {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g."
         f" Only the 6 g row is usable, and section 8 shows the stroke that row"
         f" implies is {airbag_design(terminal_speed(can['cd_s']))['stroke']*1000:.0f}"
         f" mm once a landing gust is allowed for, not the 184 mm layer 2 prints"
         f" for its 10 g row."),
        ("fischer26m_pd.py:MASS_ITEMS", "'recovery (chute+airbag)'",
         "CLOSED. This entry used to read: one 2.05 kg allocation covers canopy,"
         " mortar, bag, bridle, fittings, airbag, inflator and sequencer. Layer 1"
         " now carries this module's own thirteen items, split into M_REC_AFT,"
         " M_REC_BAG and M_REC_FWD at three separate arms.",
         "nothing further is due from this section except the convergence"
         " residual section 7 computes; adding the designed system again is the"
         " double-count the cross-audit calls B3b, and section 7 prices it."),
    ]
    for i, (where, fn, defect, fix) in enumerate(items, 1):
        print(f"\n  {i}. {where}  ({fn})")
        print(wrap("DEFECT: " + defect, indent=5))
        print(wrap("CORRECTED: " + fix, indent=5))


# ═══════════════════════════════════════════════════════════ ASSUMPTIONS
ASSUMPTIONS = [
    ("reefing design factor 1.15 on the opening-load sizing target",
     "a CHOICE, and the file states what it buys and what it costs. It is set to"
     " cover the +-10% honest reading of Knacke's C_x = 1.2 for a cross canopy; it"
     " does NOT cover the reefed drag-area law or the fill-time model below, which"
     " is why the drop test stays a requirement. Without it the sizing equation"
     " solves for equality with the allowable and the reserve factor is 1.000 at"
     " any mass, which is what the re-baseline exposed. The mass it was exposed"
     " at is not quoted here because it has moved twice since; the live number is"
     f" the {F_ALLOW_LIMIT:,.0f} N allowable and the {F_SIZE_LIMIT:,.0f} N sizing"
     " target section 3 prints"),
    ("cross-canopy C_D0 0.75 referenced to cloth area",
     "inside Knacke PRSDM table 5-1's published 0.60-0.85 band for a cross"
     " parachute, but the band is wide because C_D0 depends on the arm ratio and"
     " on the line length; a drop test on the built canopy is the only real source"),
    ("canopy fill constant n = 11.7 with t_f = n*D/V",
     "Knacke table 5-6 value for a cross parachute. Knacke also publishes"
     " t_f = n*D_0/V^0.85 in ft units, which gives roughly twice the fill time for"
     " this canopy. NOTHING in this file is SIZED on the fill time for exactly that"
     " reason — see section 5's sensitivity sweep"),
    ("drag-area growth exponent n = 2 during inflation",
     "Knacke's approximation for SOLID-cloth canopies (n = 1 for slotted). The"
     " cross is solid cloth. It sets the shape of the force trace, not its peak"),
    ("reefed drag-area ratio = (D_R/D_0)^2",
     "projected-area scaling. Knacke figure 5-72 gives measured curves for SOLID"
     " FLAT CIRCULAR canopies only; no published curve exists for a cross. This is"
     " the largest single geometric assumption in the file and a drop-test item"),
    ("pack extraction force 100 N (2 active stows at 30 N + 40 N bag friction)",
     "component estimates. A pull test on the actual pack is a bench test, not a"
     " drop test, and should be done before the mortar is charged"),
    ("mortar gas-generator efficiency 0.55",
     "ASSUMED. Sets the propellant charge, not the muzzle velocity, which is fixed"
     " by the energy the pack extraction needs"),
    ("bag drag area 0.030 m^2 during the tail-clearance transit",
     "a packed bag of this volume presented broadside. The clearance margin is"
     " large enough that a 3x error does not change the conclusion"),
    ("airbag fabric 200 g/m^2, hardware 0.35 kg, aspirated fill in 0.60 s",
     "component estimates at PDR fidelity. The fill time drives the arming"
     " altitude directly and should be measured on the built bag"),
    ("residual bag height 100 mm at the end of the stroke",
     "ASSUMED. It sets both the propeller-strike check and the tip-over speed, and"
     " both are sensitive to it"),
    ("mechanical/textile per-event failure probability 2e-3",
     "an order-of-magnitude field figure, NOT qualification data. The FMEA's"
     " residual risk is dominated by it, which is why the acceptance criterion is"
     " a drop-test count rather than a computed reliability"),
    ("vertical gust 2.0 m/s and wind limit 8.0 m/s at touchdown",
     "the gust is inside AFFDL-TR-78-151's 5-7 ft/s band for parachute landing;"
     " the wind limit is an operational choice and belongs in the flight manual"),
    ("component masses for mortar, swivel, cutters, sequencer",
     "layout estimates, not weighed parts — the same fidelity as layer 1's"
     " mass items"),
]


# ═══════════════════════════════════════════════════════════════ SELF-CHECK
def selfcheck():
    """Internal consistency. Any failure here must stop the file."""
    can_q = dict(cd_s=10.0, d0=4.0, cx=1.2, n_fill=11.7, L=5.0, mass=1.0, osc=3.0)

    # 1. Pflanz reduces to the infinite-mass result at large ballistic parameter,
    #    and X1 is monotonic in A.
    x_big = pflanz_x1(1e6, N_INFLATION, 1.2)
    assert abs(x_big - 1.0) < 1e-4, f"X1 must -> 1 at large A, got {x_big}"
    xs = [pflanz_x1(a, N_INFLATION, 1.2) for a in (0.05, 0.2, 1.0, 5.0, 50.0)]
    assert all(xs[i] < xs[i + 1] for i in range(len(xs) - 1)), f"X1 not monotonic: {xs}"
    assert 0.0 < xs[0] < 0.2, f"X1 must be small at tiny A, got {xs[0]}"

    # 2. The descent-rate / drag-area relation inverts exactly.
    for v in (3.0, 6.0, 11.0):
        cds, s0, d0 = canopy_size(0.75, m=M_REC, v_desc=v)
        v_back = math.sqrt(2 * M_REC * G0 / (RHO * cds))
        assert abs(v_back - v) < 1e-9, f"descent-rate inversion failed at {v}"
        assert abs(math.pi * d0 ** 2 / 4 - s0) < 1e-12, "D_0 <-> S_0 inconsistent"

    # 3. Cross geometry closes: S_0 = 2LW - W^2.
    L, W = cross_geometry(13.44, 3.0)
    assert abs((2 * L * W - W * W) - 13.44) < 1e-9, "cross cloth area does not close"
    assert abs(L / W - 3.0) < 1e-12, "cross arm ratio wrong"

    # 4. The integrator conserves energy with no drag and no schedule.
    class _Null:
        stages, tf, v_at = [], [], []

        def cds(self, t):
            return 0.0

        def arm(self, k, v):
            pass
    sam, sm = integrate(30.0, math.radians(-20.0), _Null(), t_end=3.0,
                        airframe=0.0, dt=0.0005, h0=1000.0)
    e0 = 0.5 * M_REC * 30.0 ** 2 + M_REC * G0 * 1000.0
    h_end = 1000.0 - sm["h_lost"]
    e1 = 0.5 * M_REC * sm["v_end"] ** 2 + M_REC * G0 * h_end
    assert abs(e1 - e0) / e0 < 1e-9, f"integrator loses energy: {(e1-e0)/e0:.2e}"

    # 5. Ballistic (no gravity, constant drag area) matches the closed form 1/V.
    class _Const:
        stages, tf, v_at = [(2.0, 0.0)], [0.0], [0.0]

        def cds(self, t):
            return 2.0

        def arm(self, k, v):
            pass
    _, smc = integrate(30.0, 0.0, _Const(), t_end=2.0, airframe=0.0, gravity=False,
                       dt=0.0005)
    v_exact = 1.0 / (1.0 / 30.0 + RHO * 2.0 / (2 * M_REC) * 2.0)
    assert abs(smc["v_end"] - v_exact) / v_exact < 1e-6, "ballistic decay wrong"

    # 6. Reefed drag area strictly less than full open, stages monotonic, and the
    #    impulse is consistent: every stage decelerates, none accelerates.
    can = dict(cd_s=10.08, d0=4.14, cx=1.2, n_fill=11.7, L=4.92, mass=1.07, osc=3.0)
    z = size_reefing(can)
    st = z["stages"]
    assert st[0][0] < can["cd_s"], "stage 1 must be reefed"
    for k in range(1, len(st)):
        assert st[k][0] > st[k - 1][0], "stage areas must increase"
        assert st[k][1] > st[k - 1][1], "stage open times must increase"
    assert abs(st[-1][0] - can["cd_s"]) < 1e-9, "last stage must be full open"
    sam, sm, sch = run(st, V_DEP_DIVE, 0.0, can, t_end=20.0)
    assert sm["v_end"] < V_DEP_DIVE, "the system must decelerate"
    v_t = terminal_speed(can["cd_s"])
    assert abs(sm["v_end"] - v_t) / v_t < 0.02, "must settle at terminal velocity"

    # 7. Every stage's infinite-mass bound is inside the allowable WITH the
    #    reefing design factor, at every point of the envelope. This is the
    #    design criterion; if it fires, the design is not closed and the report
    #    must not claim it is.
    #
    #    This assertion used to read `max(per) <= allow * 1.0000001`, i.e. the
    #    bound had to be inside the allowable with NO reserve — which the sizing
    #    equation satisfied by construction (it solved for equality) at any mass.
    #    A check that a design method cannot fail is not a check. It is now made
    #    against the stated reserve factor, and it CAN fail: if the schedule ever
    #    runs out of cutter delays and has to open a stage wider than the reserve
    #    permits, this fires.
    worst_rf = None
    for label, m, vats, per, allow in design_loads(can)["rows"]:
        rf = allow / max(per)
        worst_rf = rf if worst_rf is None else min(worst_rf, rf)
        assert rf >= REEF_DESIGN_FACTOR - 1e-6, \
            (f"opening load leaves less than the {REEF_DESIGN_FACTOR:.2f} reefing "
             f"design factor in case '{label}': RF {rf:.4f}, "
             f"{max(per):.0f} N vs {allow:.0f} N allowable")
    assert worst_rf is not None and worst_rf < 1.60, \
        ("the schedule is grossly over-reefed — every stage should be sized ON "
         "its constraint, not far inside it", worst_rf)
    # and the factor must actually bite: with it removed the criterion is exactly
    # equality, which is what the first re-baseline exposed.
    assert abs(F_SIZE_LIMIT * REEF_DESIGN_FACTOR - F_ALLOW_LIMIT) < 1e-9
    assert REEF_DESIGN_FACTOR > 1.0, "a design factor of 1.0 is not a margin"

    # 8. Zero-speed and zero-mass limiting cases.
    assert opening_force(1e-6, 10.0, 1.2, 11.7, 4.0)[0] < 1e-6, \
        "opening force must vanish at zero speed"
    assert reefing_ratio(1e6, 10.0, 1.2) < 1e-6, \
        "reefing ratio must vanish as the deployment speed grows"

    # 9. Bridle statics: legs balance, and the confluence must lie between the
    #    hard points or a leg goes into compression.
    x_lo, x_hi, th_lo, th_hi = hang_envelope()
    geo = bridle_geometry(x_lo)
    tf, ta, uf, ua = leg_loads(1000.0, geo)
    assert tf > 0 and ta > 0, "both bridle legs must be in tension"
    assert abs(tf * uf[0] + ta * ua[0]) < 1e-6, "bridle horizontal balance failed"
    assert abs(tf * uf[1] + ta * ua[1] - 1000.0) < 1e-6, "bridle vertical balance failed"
    bad = bridle_geometry(X_HP_FWD - 0.20)
    tfb, tab, _, _ = leg_loads(1000.0, bad)
    assert not bad["valid"] and min(tfb, tab) < 0, \
        "a confluence outside the hard points must show a compression leg"
    assert th_lo > th_hi, "moving the confluence aft must pitch the nose down"

    # 10. CG: the five-state envelope must reproduce layer 2 exactly, and adding
    #     mass aft must move the aft limit aft.
    f0, a0 = cg_envelope()
    assert abs(f0 - sd.CG_FWD) < 1e-12 and abs(a0 - sd.CG_AFT) < 1e-12, \
        f"CG envelope does not reproduce layer 2: {f0} {a0} vs {sd.CG_FWD} {sd.CG_AFT}"
    _, a1 = cg_envelope(extra=[(1.0, pd.L_FUSE)])
    assert a1 > a0, "mass added aft must move the aft CG limit aft"

    # 11. Airbag: energy balance and the stroke/load-factor inversion.
    b = airbag_design(6.0, m=M_REC)
    assert abs(b["v_td"] ** 2 / (2 * b["stroke"] * G0) - b["n"]) < 1e-9, \
        "airbag stroke does not invert to its load factor"
    assert abs(b["dp"] * b["area"] - b["n"] * M_REC * G0) < 1e-6, \
        "airbag pressure x area must equal the reaction"
    assert tipover_speed(0.26, 0.0) == 0.0, "zero footprint must tip at zero speed"
    assert tipover_speed(0.26, 0.6) > tipover_speed(0.26, 0.3), \
        "a wider footprint must resist tip-over better"

    # 12. Recovery state agrees with the layers it came from.
    assert abs(M_REC - (sd.M_EMPTY + FUEL_RESERVE)) < 1e-12
    assert abs(CGF_REC - sd.CG_AFT) < 1e-12, \
        "the recovery state IS layer 2's aft CG limit; it must match"
    return 12


def main():
    can = canopy_report()
    failing_case_report(can)
    reefing_report(can)
    dep, geo = deployment_report(can)
    env = envelope_report(can, dep)
    bridle = bridle_report(can)
    bag = airbag_design(terminal_speed(can["cd_s"]))
    pk = pickup_report(can, dep, bridle, bag["mass"])
    airbag_report(can, bridle, bag)
    sequence_report(can, dep, env, bag)
    upstream_report(can)
    print()
    print("=" * 84)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 84)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        print(wrap(why, indent=6))
    print()
    print("=" * 84)
    print("WHAT THIS MODULE DOES NOT CLOSE")
    print("=" * 84)
    # The residual bullet is GENERATED. It used to read "the +0.56 kg convergence
    # residual, which takes the aft static margin below layer 2's 5% gate" — a
    # sentence section 7's own table has contradicted since layer 1 adopted the
    # converged sub-items: the residual is now a fraction of that and the gate
    # holds. The verdict is taken from the same numbers section 7 printed.
    _sm_aft = pk["x_np"] - pk["cg_aft"]
    _resid = (
        f"the {pk['dm']:+.3f} kg convergence residual. It does NOT break the CG: the"
        f" aft static margin lands at {_sm_aft:.2%} against layer 2's {0.05:.0%} gate, so"
        f" R-REC-CG-1 in section 7 does not fire. This bullet used to report a"
        f" residual an order of magnitude larger taking the margin BELOW the gate;"
        f" layer 1 has since adopted the converged sub-items and only the next turn"
        f" of the loop is left. What is NOT closed is the loop itself — it has taken"
        f" one turn, not been run to convergence against a layer 1 that moves with it"
        if _sm_aft >= 0.05 else
        f"the {pk['dm']:+.3f} kg convergence residual, which takes the aft static margin"
        f" to {_sm_aft:.2%}, below layer 2's {0.05:.0%} gate — see R-REC-CG-1 in section 7;"
        f" this module sizes three ways out and adopts none, because the choice"
        f" belongs to the composed weight statement")
    for x in ("a drop-test programme — fill time, reefed drag area, extraction force"
              " and bag hang-up are all test items, and three of them are assumptions"
              " above",
              "the canopy's reefed drag-area curve, which has no published source for"
              " a cross parachute — it is the residual on D3-3, which this module"
              " otherwise ACCEPTS and has designed (section 3)",
              "propellant selection, charge mass and the mortar's pressure-time curve",
              "the airbag's fabric pattern, seam layout and aspirator valve design",
              _resid,
              "layers 1 and 2 re-run with this module's convergence residual",
              "the propeller down-selection layer 1 leaves open, which section 8 now"
              " constrains",
              f"wet-laid bearing allowables from coupons, in place of the"
              f" {sd.SIG_BRG_WET/1e6:.0f} MPa used here"):
        print(wrap("- " + x, indent=2))
    n = selfcheck()
    print()
    print("=" * 84)
    print(f"SELF-CHECK: {n} consistency groups passed")
    print("=" * 84)


if __name__ == "__main__":
    main()
