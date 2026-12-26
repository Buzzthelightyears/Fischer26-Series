#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — RECOVERY SYSTEM, LAYER 3 (`rec`)
==============================================

Reefed cross-canopy parachute, opening-shock schedule, landing airbag, the
gimbal under it, the descent and its drift, and the recovery-system mass fixed
point for the 26E ISR mapper. Closes R-SD-REEF, R-SD-REC-MASS and
R-SD-GIMBAL-LAND. Imports layer 1 (`fischer26e_pd.py`) and layer 2
(`fischer26e_sd.py`) and never redefines a number that exists there.

WHAT THIS IS
------------
The recovery layer. Layer 2 sized a cross canopy for the stated sink speed and
showed, on the infinite-mass bound, that a full-open deployment is flyable
only below 0.77 V_S1 — the canopy must be reefed. This file:

* sizes the canopy at the mass it actually lowers (the aircraft with THIS
  file's recovery mass in it, converged as a fixed point, not layer 1's
  fraction);
* designs the reefing schedule: stage areas from the infinite-mass bound at
  the speed the aircraft has actually reached, disreef delays from a
  finite-mass, two-dimensional integration of the deployment with a stated
  inflation law, at a V_D upset, at V_C and at 1.1 V_S1; states the number of
  stages and cutters;
* sizes the textile members (canopy cloth, lines, riser, bridle), the swivel,
  the pilot chute and its spring, the deployment bag and the attachment
  fittings at the peak force with a stated design-factor build-up, and solves
  the two-point hang geometry so the aircraft hangs nose-up with the turret
  above and ahead of the contact point;
* sizes the airbag by a one-degree-of-freedom vented-bag impact model — bag
  pressure, vent orifice and stroke solved, not looked up — against the
  turret's assumed landing limit, prices the turret retract-vs-qualify
  decision both ways, and checks the pack retention against layer 2's crash
  load;
* integrates the descent from station altitude through the real density
  profile, the drift under a stated wind profile, the recovery footprint, and
  the minimum safe deployment altitude from a V_D upset and from level cruise;
* publishes the recovery mass, its stations, the delta against layer 1's
  REC_FRAC row, and the CG consequence through pd.statement().

RE-BASELINE 2 (2026-09-28)
--------------------------
Layer 1 now carries this file's v1 recovery fraction as a CITED snapshot
(pd.REC_FRAC, re-converged by `mass`), puts the dorsal bay aft of the wing-root
trailing edge (pd.X_REC) on a pod whose length follows the wing, and sizes the
aircraft to pd.T_ONSTATION_REQ. Layer 2 deleted its deployment-height
placeholder: the integrated upset floor below (H_MIN_UPSET) is the authority.
This revision re-converges canopy, reefing and airbag on the new aircraft,
sizes the airbag at the CONVERGED suspended mass and to its own drop-test
acceptance (R-REC-3: both temperature corners and the mountain field — v1 sized
it at layer 1's mass on a standard day and it bottomed at the composed mass,
cross-audit A-29), re-checks the bay on the new pod (A-31) and publishes the
comparison against layer 1's snapshot in a RE-BASELINE 2 CONVERGENCE section.

REVISION 3 (2026-09-29) — A-50
-------------------------------
v2 adopted a turret retract and sized the bag on it; `isr` finds no retract
fits pd's pod. The turret choice is now `isr.TURRET_RETRACTS` (read by guarded
import, never re-decided here). This file sizes the landing on it, prices the
other option (a retract into isr's turret-well blister: mechanism, blister
shell, C_D.A and on-station through pd's own polar and mission) against it on
mass, station time and landing risk, and states the mass delta against pd's
recovery and gimbal rows. AIRBAG_H0_ADOPTED / AIRBAG_ADOPTED / PROUD_LAND are
the adopted bag; AIRBAG_H0_RETRACT is option (b)'s, kept for the comparison.

WHAT THIS IS NOT
----------------
Not a drop-tested system. The reefed drag-area law of a CROSS canopy has no
published source — Knacke's reefing curve (fig. 5-72) is for the solid flat
circular — so the reefing ratios here rest on an ASSUMED law and the drop
test is written as a requirement with an acceptance number, not as a margin.
The inflation law, the fill constants and the opening-force coefficient are
Knacke class figures for the canopy family, not this canopy's measurements.
The airbag model is one degree of freedom with a constant effective area; a
real bag is a pillow and the test is written. The gimbal's own shock rating is
quote-only (R-PD-GIMBAL-G) and stays so.

METHOD AND SOURCES
------------------
Knacke, T. W., *Parachute Recovery Systems Design Manual*, NWC TP 6575 (1992):
steady descent and canopy area (ch. 5, eq. 5-1 lineage), cross canopy drag
coefficient, arm ratio and inflated-diameter ratio (table 5-2), opening force
by the infinite-mass expression F = q S C_D C_x with C_x from table 5-2 and
the finite-mass method of section 5.4 (fill time t_f = n D_o / v, eq. 5-40
lineage, fill constants from table 5-6, the drag-area growth law of figs.
5-49/5-50 written here as an explicit power of t/t_f), reefing (section 5.6,
fig. 5-72 for the solid flat circular — NOT this canopy), textile design
factors (ch. 6, the safety-factor and knock-down build-up), pilot chute and
deployment bag practice (ch. 6), and airbag impact attenuation (ch. 6,
vented-bag stroke efficiency 0.65 as layer 2 carries it). Textile strengths
are MIL-spec nominal ratings (MIL-C-7020 cloth, MIL-C-5040 cord, MIL-W-4088
webbing), CITED; their masses per metre are class figures, ASSUMED. Airframe
attachment allowables are layer 2's. Wind profile: a power law in the
boundary layer with a stated free-atmosphere wind above it — a decision,
written as one. Anything assumed is marked ASSUMED in the output and listed at
the end.
"""
import io
import math
import contextlib
import fischer26e_pd as pd
import fischer26e_sd as sd


def _sibling(name):
    """Import a layer-3 sibling quietly; None if it is absent, broken or
    mid-edit. `isr` imports neither this file nor anything that does (loft
    imports this file, so this file never imports loft)."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return __import__(name)
    except Exception:
        return None


isr = _sibling("fischer26e_isr")
HAVE_ISR = isr is not None and isinstance(getattr(isr, "TURRET_RETRACTS", None), bool) \
    and isinstance(getattr(isr, "BLISTER", None), dict)

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
RHO_SL = pd.RHO_SL
S_REF = pd.S_REF
V_D = sd.V_D                      # m/s EAS — the worst deployment, a V_D upset
V_CRUISE = sd.V_CRUISE            # m/s EAS — level-cruise deployment
V_CMAX = sd.V_CMAX
V_S1 = sd.V_S1
N_LIMIT_POS = sd.N_LIMIT_POS      # the wing's limit factor; the reefing is designed to it
SF_ULT = sd.SF_ULT
CD_CANOPY = sd.CD_CANOPY          # cross canopy, Knacke table 5-2 (layer 2 carries 0.75)
CX_OPEN = sd.CX_OPEN              # opening-force coefficient, cross, infinite mass
RHO_LAND_MTN = sd.RHO_LAND_MTN    # the 1,500 m field — the canopy is sized here
RHO_LAND = sd.RHO_LAND            # the 500 m design field
V_SINK = pd.RECOVERY_SINK_V       # m/s, the stated sink speed (ASSUMED in layer 1)
GIMBAL_G_LAND = sd.GIMBAL_G_LAND  # g on the turret, ASSUMED in layer 2 (R-PD-GIMBAL-G)
AIRBAG_ETA_L2 = sd.AIRBAG_ETA     # layer 2's assumed stroke efficiency — checked here
H_AGL_DESIGN = pd.H_AGL_DESIGN
CG_FWD_L1, CG_AFT_L1 = sd.CG_FWD, sd.CG_AFT

# The layer-1 row this file replaces, found by name so a renumbering upstream
# cannot silently point this file at the wrong row.
REC_ROW_PREFIX = "recovery system"          # rows are looked up by prefix (re-baseline 2)
_REC_ROWS = [r for r in pd.MASS_ITEMS if r[0].startswith(REC_ROW_PREFIX)]
assert len(_REC_ROWS) == 1, "layer 1's recovery row not found by prefix"
REC_ROW_NAME = _REC_ROWS[0][0]
REC_ROW_L1_MASS = _REC_ROWS[0][1]         # kg, REC_FRAC x the sized mass
REC_ROW_L1_X = _REC_ROWS[0][2]            # m, pd.X_REC
REC_ROW_L1_Z = _REC_ROWS[0][3]
M_AIRFRAME_LESS_REC = MTOW - REC_ROW_L1_MASS   # what this file's system must lower

# The aircraft's own drag under canopy: the polar at cruise, no lift.
_CD0_CR = pd.drag_polar(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)[0]
CDS_AIRCRAFT = _CD0_CR * S_REF            # m^2 drag area of the hanging airframe

LBF_N = 4.4482216                         # N per lbf — unit conversion
OZYD2_GM2 = 33.9057                       # g/m^2 per oz/yd^2 — unit conversion
IN_M = 0.0254                             # m per inch — unit conversion


def q_of(V, rho=RHO_SL):
    """Dynamic pressure. Speeds in this file are EAS unless a density is
    passed, so the default density is sea level and q is the true q."""
    return 0.5 * rho * V * V


# ─────────────────────────────────────────────── 1. the cross canopy
# Knacke table 5-2, cross (cruciform) canopy: C_D0 0.60-0.85 on S_o, inflated
# diameter D_p/D_o 0.66-0.72, arm ratio W/L 0.263-0.333, C_x 1.1-1.2. Layer 2
# carries C_D 0.75 and C_x 1.1 and this file imports both.
ARM_RATIO = 0.30          # W/L of the cross — ASSUMED, mid-band of table 5-2
DP_DO = 0.70              # inflated projected diameter / nominal — ASSUMED, mid-band
LINE_RATIO = 1.0          # effective line length l_e / D_o — ASSUMED; Knacke ch. 5
#                           notes cross canopies are flown at l_e/D_o ~ 1.0
LINE_SPACING = 0.30       # m between lines along an arm's width — ASSUMED
SINK_EPS = 0.05           # "under canopy" = within 5% of terminal — a decision


def canopy_area(m, v_sink=V_SINK, rho=RHO_LAND_MTN):
    """Nominal (cloth) area for a steady descent at v_sink: Knacke's
    S_o = 2 W / (rho v^2 C_D0). The airframe's own drag is NOT credited
    here (it would make the area affine, not linear, in the mass; it is
    credited in the descent, where it lowers the sink a little). Linear in
    the mass by construction; asserted in selfcheck()."""
    return 2 * m * G0 / (rho * v_sink ** 2 * CD_CANOPY)


def cross_geometry(S_o, arm_ratio=ARM_RATIO):
    """A cross of two rectangles L x W overlapping in a W x W square:
    S_o = 2 L W - W^2 = L^2 (2 r - r^2), r = W/L. Returns the arm length L,
    the width W, the nominal diameter D_o = sqrt(4 S_o / pi) (Knacke's
    definition), the projected inflated diameter and the projected area."""
    r = arm_ratio
    L = math.sqrt(S_o / (2 * r - r * r))
    W = r * L
    D_o = math.sqrt(4 * S_o / math.pi)
    D_p = DP_DO * D_o
    return dict(L=L, W=W, D_o=D_o, D_p=D_p, S_p=math.pi * D_p ** 2 / 4,
                l_e=LINE_RATIO * D_o, skirt=2 * (2 * L + 2 * W) - 4 * W)
    # skirt: the perimeter of the cross = 4 arm ends (W each) + 8 arm sides (L-W)/2 each


def n_lines(S_o):
    """Lines run continuously along each arm (tip to tip) and down both
    sides. Lines per arm width from the spacing, rounded up to an even
    count; two arms; each line has two ends at the confluence."""
    g = cross_geometry(S_o)
    per_arm = max(2, 2 * math.ceil(g["W"] / LINE_SPACING / 2))
    return dict(per_arm=per_arm, continuous=2 * per_arm, ends=4 * per_arm,
                length_each=g["L"] + 2 * g["l_e"])


def sink_speed(m, S_o, rho, with_airframe=True):
    """Steady sink at density rho under S_o, crediting the airframe drag."""
    cds = CD_CANOPY * S_o + (CDS_AIRCRAFT if with_airframe else 0.0)
    return math.sqrt(2 * m * G0 / (rho * cds))


# ────────────────────────────────── 2. textiles: catalogue and design factor
# Design factor for a textile member, Knacke ch. 6: DF = SF / (u e o k s q)
# — a safety factor divided by the product of the strength knock-downs. The
# safety factor is the airframe's (layer 2, USAR.303). Each knock-down is a
# stated value inside the band Knacke tabulates; all ASSUMED.
SF_TEXTILE = SF_ULT       # 1.5 — the same factor the airframe carries
KD_UNSYM = 0.95           # unsymmetrical loading, lines and legs
KD_JOINT = 0.80           # seam / joint efficiency — the largest knock-down
KD_ABRASION = 0.95        # abrasion and handling
KD_FATIGUE = 0.95         # repeated use and ageing
KD_TEMP = 0.90            # nylon at +50 C (the hot corner) loses ~10%
KD_MOISTURE = 0.95        # wet / humid strength loss
DF_TEXTILE = SF_TEXTILE / (KD_UNSYM * KD_JOINT * KD_ABRASION * KD_FATIGUE
                           * KD_TEMP * KD_MOISTURE)
DF_HARDWARE = SF_ULT * sd.SF_COMPOSITE_ATT   # metal links, swivel, fittings into
#                                              composite: 1.5 x 1.5, layer 2's practice
LEG_SHARE_OPEN = 0.75     # share of the peak force one bridle leg may see at
#                           opening (asymmetric line stretch) — ASSUMED

# Catalogue: (name, rated strength N, mass per metre kg/m). Strengths are the
# MIL-spec minimums (CITED); masses per metre are class figures (ASSUMED).
CORDS = [
    ("MIL-C-5040 Type II nylon cord", 400.0 * LBF_N, 0.0025),
    ("MIL-C-5040 Type III nylon cord", 550.0 * LBF_N, 0.0036),
    ("MIL-C-5040 Type IV nylon cord", 750.0 * LBF_N, 0.0052),
    ("MIL-C-7515 Type VI nylon cord", 1000.0 * LBF_N, 0.0080),
]
WEBBINGS = [
    ("MIL-W-4088 Type I nylon webbing (9/16 in)", 500.0 * LBF_N, 0.008),
    ("MIL-W-4088 Type IV nylon webbing (1 in)", 1800.0 * LBF_N, 0.022),
    ("MIL-W-4088 Type VIII nylon webbing (1.73 in)", 3600.0 * LBF_N, 0.040),
    ("MIL-W-4088 Type VII nylon webbing (1.75 in)", 6000.0 * LBF_N, 0.062),
]
# Canopy cloth: MIL-C-7020 Type I, 1.1 oz/yd^2 ripstop nylon, 42 lbf/in
# minimum tensile (CITED). Cloth mass per m^2 is the conversion of the
# areal weight; the seam/tape/reinforcement allowance is ASSUMED.
CLOTH_OZYD2 = 1.1
CLOTH_KG_M2 = CLOTH_OZYD2 * OZYD2_GM2 / 1000.0
CLOTH_STRENGTH_N_M = 42.0 * LBF_N / IN_M       # N per metre of width
CLOTH_SEAM_FACTOR = 1.20   # tapes, seams, reinforcement bands, vent hem — ASSUMED
# Airbag fabric: urethane-coated 420 denier nylon, class figures — ASSUMED
BAG_FABRIC_KG_M2 = 0.25
BAG_FABRIC_STRENGTH_N_M = 150.0 * LBF_N / IN_M


def pick(catalogue, F_required):
    """The lightest catalogue member whose rating meets F_required, or the
    strongest if none does (and the caller publishes the failure)."""
    for name, F, kgm in catalogue:
        if F >= F_required:
            return name, F, kgm, True
    name, F, kgm = catalogue[-1]
    return name, F, kgm, False


# ──────────────────────────────────── 3. opening: bound, inflation, schedule
# Inflation law (Knacke section 5.4, the drag-area growth of figs. 5-49/5-50
# written as an explicit power): (C_D S)(t) grows from the previous stage's
# area to the new stage's area as (t/t_f)^J_INFL over the fill time
# t_f = n D / v, with D the diameter of the stage being filled.
J_INFL = 2.0              # ASSUMED — banded 1..3 in the report
N_FILL_FULL = 10.0        # fill constant, cross, full open — ASSUMED from the
#                           table 5-6 band for the family; a cross fills slowly
N_FILL_REEFED = 8.0       # fill constant for a reefed stage — ASSUMED
REEF_EXP = 1.5            # (C_D S)_r/(C_D S)_o = (D_r/D_o)^REEF_EXP — ASSUMED.
#                           A power fit to the SHAPE of Knacke fig. 5-72, which
#                           is the solid flat circular. A cross canopy has NO
#                           published reefed drag-area law: R-REC-1.
GAMMA_UPSET_DEG = 60.0    # flight-path angle below the horizon at the V_D
#                           upset command — ASSUMED; banded in the report
T_DETECT = 1.0            # s, autopilot upset detection to command — ASSUMED
T_SEQ = 0.5               # s, command -> motor braked, prop folded, hatch off,
#                           pilot chute launched — ASSUMED (R-REC-4 tests it)
LS_FACTOR = 1.5           # line-stretch time = LS_FACTOR x (bridle + riser +
#                           lines) / v — ASSUMED, a bag-strip that lags the air
CUTTER_STEP = 0.5         # s, cutter delays are ordered in half-second steps
CUTTERS_PER_EVENT = 2     # redundant pyrotechnic reefing-line cutters per disreef
STAGE_MAX = 5
DT_OPEN = 0.002           # s, integration step for the opening
DT_DESC = 0.02            # s, integration step for the long descent phases


def _cds_stage(A_prev, A_new, t, t_f, j=J_INFL):
    if t >= t_f:
        return A_new
    return A_prev + (A_new - A_prev) * (t / t_f) ** j


def _stage_fill_time(A_new, S_o, v, reefed):
    """t_f = n D / v with D the (reefed) diameter of the stage being filled."""
    A_full = CD_CANOPY * S_o
    D_o = cross_geometry(S_o)["D_o"]
    ratio = min(1.0, A_new / A_full)
    D_r = D_o * ratio ** (1.0 / REEF_EXP)
    n = N_FILL_REEFED if reefed else N_FILL_FULL
    return n * D_r / max(v, 1e-6)


def _step(state, m, cds, dt, lift=False):
    """One explicit step of a 2-D point mass: x aft-positive along the
    ground, z up; drag along -v on the total drag area cds; gravity; lift =
    weight (perpendicular to v, upward) only while the autopilot still flies
    the wing, before line stretch in the level cases."""
    x, z, vx, vz = state
    v = math.hypot(vx, vz)
    q = 0.5 * RHO_SL * v * v
    D = q * cds
    ax = -D * vx / max(v, 1e-9) / m
    az = -D * vz / max(v, 1e-9) / m - G0
    if lift and v > 0:
        # lift perpendicular to v, in the plane, pointing "up-ish"
        Lf = m * G0
        nx, nz = -vz / v, vx / v
        if nz < 0:
            nx, nz = -nx, -nz
        ax += Lf * nx / m
        az += Lf * nz / m
    vx += ax * dt
    vz += az * dt
    x += vx * dt
    z += vz * dt
    return (x, z, vx, vz)


def pre_line_stretch(m, V_cmd, gamma_deg, S_o, level=False, t_detect=T_DETECT):
    """From the upset (or the command in level flight) to line stretch: the
    detection latency, the sequence, the pilot chute and bag strip. Returns
    the state at line stretch, the time and the height lost."""
    g = math.radians(gamma_deg)
    state = (0.0, 0.0, V_cmd * math.cos(g), -V_cmd * math.sin(g))
    geo = cross_geometry(S_o)
    l_tot = BRIDLE_RISER_LEN + geo["l_e"]
    t = 0.0
    # detection + sequence: the aircraft flies on (lift only in the level case)
    t_end = (t_detect if not level else 0.0) + T_SEQ
    while t < t_end - 1e-12:
        state = _step(state, m, CDS_AIRCRAFT, DT_OPEN, lift=level)
        t += DT_OPEN
    # bag strip to line stretch: pilot chute drag on the airframe is small and
    # is ignored; the time is LS_FACTOR x length / speed at strip start
    v = math.hypot(state[2], state[3])
    t_ls = LS_FACTOR * l_tot / max(v, 1e-6)
    t2 = 0.0
    while t2 < t_ls - 1e-12:
        state = _step(state, m, CDS_AIRCRAFT, DT_OPEN, lift=level)
        t2 += DT_OPEN
    t += t2
    return dict(state=state, t=t, v=math.hypot(state[2], state[3]),
                gamma=math.degrees(math.atan2(-state[3], state[2])), h_loss=-state[1],
                x=state[0], t_ls=t_ls, l_tot=l_tot)


BRIDLE_RISER_LEN = 2.5    # m, bridle legs + riser + swivel, confluence to canopy
#                           lines — SOLVED in hang_geometry() below and asserted
#                           against it in selfcheck()


def integrate_stages(m, S_o, stages, delays, state0, dt=DT_OPEN, t_max=60.0,
                     j=J_INFL, stop_at_terminal=True):
    """Fly the staged opening from the line-stretch state. `stages` are the
    stage drag areas (the last is full open), `delays` the cutter times
    measured from the START of each stage's fill (len = len(stages)-1).
    Returns per-stage peak riser force, the speed at each stage start, the
    maximum speed during each fill, the time and height at the end, and the
    time to reach (1+SINK_EPS) x terminal under the final stage."""
    A_full = CD_CANOPY * S_o
    state = state0
    t = 0.0
    A_prev = 0.0
    out = []
    z0 = state[1]
    t_settle = None
    for k, A_k in enumerate(stages):
        v0 = math.hypot(state[2], state[3])
        reefed = A_k < A_full - 1e-9
        t_f = _stage_fill_time(A_k, S_o, v0, reefed)
        F_peak, t_peak, v_max = 0.0, 0.0, v0
        t_stage = 0.0
        last = k == len(stages) - 1
        v_term = math.sqrt(2 * m * G0 / (RHO_SL * (A_k + CDS_AIRCRAFT)))
        t_end = delays[k] if not last else t_max
        while t_stage < t_end - 1e-12:
            A = _cds_stage(A_prev, A_k, t_stage, t_f, j)
            v = math.hypot(state[2], state[3])
            F = q_of(v) * A
            if F > F_peak:
                F_peak, t_peak = F, t_stage
            if t_stage <= t_f:
                v_max = max(v_max, v)
            state = _step(state, m, A + CDS_AIRCRAFT, dt)
            t_stage += dt
            t += dt
            if last and stop_at_terminal and t_stage > t_f:
                vz = -state[3]
                gam = math.degrees(math.atan2(-state[3], state[2] if abs(state[2]) > 1e-9 else 1e-9))
                if vz <= (1 + SINK_EPS) * v_term and gam > 80.0:
                    t_settle = t_stage
                    break
        out.append(dict(k=k + 1, A=A_k, ratio=A_k / A_full, v0=v0, v_max=v_max,
                        t_f=t_f, F_peak=F_peak, n_peak=F_peak / (m * G0),
                        t_peak=t_peak, v_term=v_term, reefed=reefed,
                        bound_v0=q_of(v0) * A_k * CX_OPEN / (m * G0),
                        bound_vmax=q_of(v_max) * A_k * CX_OPEN / (m * G0),
                        v_end=math.hypot(state[2], state[3])))
        A_prev = A_k
    return dict(stages=out, t=t, h_loss=z0 - state[1], x=state[0], state=state,
                t_settle=t_settle)


def time_to_decay(m, S_o, A_prev, A_k, state, eps=SINK_EPS, t_cap=30.0, j=J_INFL):
    """Time under stage A_k (opened from A_prev) for the speed to fall to
    within eps of the stage's own terminal speed, and the state then."""
    v0 = math.hypot(state[2], state[3])
    reefed = A_k < CD_CANOPY * S_o - 1e-9
    t_f = _stage_fill_time(A_k, S_o, v0, reefed)
    v_term = math.sqrt(2 * m * G0 / (RHO_SL * (A_k + CDS_AIRCRAFT)))
    t = 0.0
    while t < t_cap:
        A = _cds_stage(A_prev, A_k, t, t_f, j)
        state = _step(state, m, A + CDS_AIRCRAFT, DT_OPEN)
        t += DT_OPEN
        v = math.hypot(state[2], state[3])
        if t >= t_f and v <= (1 + eps) * v_term:
            break
    return t, state, v_term, t_f


def design_schedule(m, S_o, V_cmd=V_D, gamma_deg=GAMMA_UPSET_DEG, n_lim=N_LIMIT_POS,
                    level=False, j=J_INFL, verbose=False):
    """The reefing schedule. Stage 1's drag area is the largest the
    infinite-mass bound permits at the speed the aircraft has reached at line
    stretch — and, because a diving aircraft can still be accelerating while
    a small stage fills, it is re-solved at the maximum speed the integration
    finds during the fill until the two agree. Each disreef is delayed until
    the speed has decayed to within SINK_EPS of the stage's terminal, and the
    next stage is again the largest area the bound permits at that speed.
    Cutter delays are rounded UP to the CUTTER_STEP. Ends when the bound
    permits the full canopy."""
    A_full = CD_CANOPY * S_o
    W = m * G0
    pls = pre_line_stretch(m, V_cmd, gamma_deg, S_o, level=level)
    state = pls["state"]
    stages, delays, notes = [], [], []
    A_prev = 0.0
    for k in range(STAGE_MAX):
        v_here = math.hypot(state[2], state[3])
        A_k = min(A_full, n_lim * W / (q_of(v_here) * CX_OPEN))
        # re-solve on the maximum speed during the fill (gravity in a dive)
        for _ in range(12):
            v0 = v_here
            reefed = A_k < A_full - 1e-9
            t_f = _stage_fill_time(A_k, S_o, v0, reefed)
            st, v_max, tt = state, v0, 0.0
            while tt < t_f:
                A = _cds_stage(A_prev, A_k, tt, t_f, j)
                st = _step(st, m, A + CDS_AIRCRAFT, DT_OPEN)
                tt += DT_OPEN
                v_max = max(v_max, math.hypot(st[2], st[3]))
            A_new = min(A_full, n_lim * W / (q_of(v_max) * CX_OPEN))
            if abs(A_new - A_k) < 1e-4 * A_full:
                A_k = A_new
                break
            A_k = A_new
        stages.append(A_k)
        if A_k >= A_full - 1e-9:
            break
        t_dec, state, v_term, t_f = time_to_decay(m, S_o, A_prev, A_k, state, j=j)
        delay = math.ceil(t_dec / CUTTER_STEP) * CUTTER_STEP
        # fly the remainder of the rounded delay
        tt = t_dec
        while tt < delay - 1e-12:
            state = _step(state, m, A_k + CDS_AIRCRAFT, DT_OPEN)
            tt += DT_OPEN
        delays.append(delay)
        A_prev = A_k
    else:
        notes.append("STAGE_MAX reached without a full-open stage")
    run = integrate_stages(m, S_o, stages, delays, pls["state"], j=j)
    return dict(stages=stages, delays=delays, pls=pls, run=run, notes=notes,
                n_stages=len(stages), n_cutters=CUTTERS_PER_EVENT * len(delays),
                A_full=A_full, h_loss_total=pls["h_loss"] + run["h_loss"],
                t_total=pls["t"] + run["t"])


def reefing_ratios(stages, S_o):
    """Reefing line lengths from the ASSUMED drag-area law."""
    g = cross_geometry(S_o)
    A_full = CD_CANOPY * S_o
    out = []
    for A in stages:
        r = min(1.0, A / A_full)
        d_ratio = r ** (1.0 / REEF_EXP)
        out.append(dict(area_ratio=r, d_ratio=d_ratio, D_r=d_ratio * g["D_o"],
                        line_len=math.pi * d_ratio * g["D_o"]))
    return out


# ──────────────────────────────────────────────── 4. hang geometry, fittings
# Datum and axes are layer 1's: pod nose, x aft, z up from the pod centreline.
# Two bridle legs from two strong frames on the pod crown to a confluence
# above the CG; the aircraft hangs nose-up so the airbag under the CG touches
# first and the turret, forward and higher, is above and ahead of the contact.
HANG_NOSE_UP_DEG = 8.0    # deg nose-up under canopy — ASSUMED (a decision)
H_CONFLUENCE = 1.2        # m from the CG to the bridle confluence — ASSUMED
Z_CROWN = pd.D_POD_EQ / 2 # the pod crown, where the fittings sit
X_FIT_FWD = pd.X_QC_MAC - 0.15    # the front frame of the wing box / pack-bay rear bulkhead
X_FIT_AFT = pd.X_REC + 0.05       # the recovery bay's rear frame
RISER_LEN = 1.0           # m, single riser, swivel to bridle confluence — ASSUMED
N_FIT_BOLT, D_FIT_BOLT = 4, 0.006   # per fitting, A4-70 in double shear into the frame


def hang_geometry(x_cg, z_cg, theta_deg=HANG_NOSE_UP_DEG, H=H_CONFLUENCE, W=None):
    """Leg lengths and leg tensions for a two-point bridle with the
    confluence on the earth-vertical through the CG at hang angle theta.
    Earth-up in body axes at nose-up theta is (-sin theta, cos theta)."""
    W = MTOW * G0 if W is None else W
    th = math.radians(theta_deg)
    ux, uz = -math.sin(th), math.cos(th)
    cx, cz = x_cg + H * ux, z_cg + H * uz
    legs = []
    for xf in (X_FIT_FWD, X_FIT_AFT):
        dx, dz = cx - xf, cz - Z_CROWN
        L = math.hypot(dx, dz)
        legs.append((L, dx / L, dz / L))
    (Lf, fx, fz), (La, ax_, az_) = legs
    det = fx * az_ - ax_ * fz
    Tf = (W * ux * az_ - ax_ * W * uz) / det
    Ta = (fx * W * uz - W * ux * fz) / det
    return dict(L_fwd=Lf, L_aft=La, T_fwd=Tf, T_aft=Ta, conf=(cx, cz),
                share_fwd=Tf / W, share_aft=Ta / W, theta=theta_deg)


def fitting_check(F_leg_ult):
    """A bolted fitting on a laminate frame: A4-70 bolts in double shear and
    bearing on layer 2's fitting laminate; margins as layer 2 writes them."""
    bolt = N_FIT_BOLT * 2 * (math.pi * D_FIT_BOLT ** 2 / 4) * sd.TAU_BOLT_A4
    brg = F_leg_ult / (N_FIT_BOLT * D_FIT_BOLT * sd.T_FITTING)
    return dict(bolt_cap=bolt, ms_bolt=bolt / F_leg_ult - 1, brg=brg,
                ms_brg=sd.SIG_BRG_WET / brg - 1)


# ─────────────────────────────────────────── 5. pilot chute, bag, the bay
CD_PILOT = 0.60           # ribbon / ringslot pilot chute C_D0 on S_o — Knacke
#                           table 5-2 band 0.45-0.60 — ASSUMED at the top
K_PILOT = 4.0             # pilot-chute drag at the slowest deployment / weight
#                           of the deployed assembly — ASSUMED; Knacke ch. 6
#                           practice for a bag-deployed main is a small multiple
V_DEPLOY_MIN = 1.1 * V_S1 # the slowest deployment the sizing must extract at
PILOT_SPRING_V = 8.0      # m/s, spring launch velocity — ASSUMED (a coil-spring
#                           pilot chute; a mortar is the alternative, priced)
PACK_DENSITY = 320.0      # kg/m^3, hand-packed canopy — Knacke ch. 6 (20 lb/ft^3)
PACK_DENSITY_PRESS = 500.0   # kg/m^3, pressure-packed (hydraulic press) canopy —
#                              the top of Knacke ch. 6's band, ASSUMED as the ceiling
BAY_L = pd.X_DOME - pd.X_REC       # m, the dorsal bay layer 1 draws
BAY_W_FRAC, BAY_D_FRAC = 1.0, 0.5  # of the pod's inside width / height — ASSUMED
X_ROOT_TE = pd.X_LE_ROOT + pd.C_ROOT   # m, the wing-root trailing edge: the bay's forward limit
POD_AFT_L = pd.L_POD - X_ROOT_TE       # m of pod behind the root TE (pd.POD_AFT_OF_TE by construction)


def pilot_chute(m_deployed, V=V_DEPLOY_MIN):
    """S_o of the pilot chute so its drag at the slowest deployment is
    K_PILOT x the deployed assembly's weight; the spring energy to launch it."""
    F = K_PILOT * m_deployed * G0
    S_pc = F / (q_of(V) * CD_PILOT)
    D_pc = math.sqrt(4 * S_pc / math.pi)
    m_pc = S_pc * CLOTH_KG_M2 * CLOTH_SEAM_FACTOR * 2.0 + 0.04   # x2: a ribbon
    #      pilot is heavier than its cloth; + spring cap, ASSUMED
    E_spring = 0.5 * m_pc * PILOT_SPRING_V ** 2
    return dict(F=F, S_pc=S_pc, D_pc=D_pc, m_pc=m_pc, E_spring=E_spring)


def prop_and_tail_clearance(V):
    """The bay is dorsal at X_REC..X_DOME and the pusher disc is at X_MOTOR.
    The pilot chute must rise past the disc top before the airstream has
    carried it there, and past the h-tail before it reaches the tail:
    required launch velocity = dz x V / dx, for both."""
    x_launch = 0.5 * (pd.X_REC + pd.X_DOME)
    dx_prop = pd.X_MOTOR - x_launch
    dz_prop = pd.PROP_D / 2 - Z_CROWN + 0.10        # 0.10 m clearance — ASSUMED
    dx_tail = pd.X_TAIL_QC - x_launch
    dz_tail = pd.Z_TAIL + pd.C_HT * pd.TC_TAIL / 2 + 0.15 - Z_CROWN   # 0.15 m clearance
    return dict(w_prop=dz_prop * V / dx_prop, w_tail=dz_tail * V / dx_tail,
                dx_prop=dx_prop, dz_prop=dz_prop, dx_tail=dx_tail, dz_tail=dz_tail,
                t_prop=dx_prop / V, t_tail=dx_tail / V)


def bay_volume():
    """Layer 1's drawn bay: X_REC..X_DOME on the pod's inside width, half its
    inside height (the dorsal half; the belly half carries the harness run)."""
    v = pd.volume_closure()
    W_in, H_in = v["W_in"], v["H_in"]
    return BAY_L * (BAY_W_FRAC * W_in) * (BAY_D_FRAC * H_in), W_in, H_in


def bay_closure(m_packed):
    """A-31 on THIS pod. Three volumes against the packed system: layer 1's
    drawn bay; the upper bound — the full inside section over ALL of the pod
    behind the root trailing edge (the pod is taken as constant-section to the
    motor bulkhead, which it is not: an optimistic bound); and the bay length
    that full section needs at the hand-packed and at the pressure-packed
    density, against the length there is. Returns the verdicts as data."""
    vol_drawn, W_in, H_in = bay_volume()
    A_full = W_in * H_in
    vol_bound = POD_AFT_L * A_full
    V_hand = m_packed / PACK_DENSITY
    V_press = m_packed / PACK_DENSITY_PRESS
    L_hand = V_hand / A_full
    L_press = V_press / A_full
    return dict(vol_drawn=vol_drawn, vol_bound=vol_bound, V_hand=V_hand, V_press=V_press,
                L_hand=L_hand, L_press=L_press, L_avail=POD_AFT_L, A_full=A_full,
                rho_drawn=m_packed / vol_drawn,
                fits_drawn=V_hand <= vol_drawn, fits_drawn_press=V_press <= vol_drawn,
                fits_bound=V_hand <= vol_bound, fits_bound_press=V_press <= vol_bound,
                L_left_press=POD_AFT_L - L_press, L_left_hand=POD_AFT_L - L_hand)


# ───────────────────────────────────────────────── 6. the airbag under the CG
# One degree of freedom: the aircraft (mass m) lands at v0 on a bag of
# constant effective footprint A_BAG and initial height h0, pre-inflated by a
# blower to a small gauge pressure. The gas compresses isentropically; a burst
# patch opens a fixed orifice A_v at p_vent; the outflow is the orifice
# equation with a discharge coefficient. The force on the aircraft is the
# gauge pressure on the footprint. Vent area is SOLVED for the least peak g.
BAG_W = 0.45              # m, bag width — wider than the pod for roll stability — ASSUMED
BAG_L = 0.60              # m, bag length under the pack bay — ASSUMED
A_BAG = BAG_W * BAG_L
BAG_RESIDUAL = 0.05       # m of bag height that must remain at rest — ASSUMED
P_PREFILL = 500.0         # Pa gauge, blower pre-inflation — ASSUMED
CD_VENT = 0.60            # orifice discharge coefficient — sharp-edged, textbook
VENT_FRAC = 0.80          # the burst patch opens at this fraction of the design
#                           pressure GIMBAL_G_LAND x W / A_BAG — ASSUMED
GAMMA_AIR = pd.GAMMA
R_AIR = pd.R_AIR
T_BAG = 288.15            # K, the bag's gas temperature at landing — a
#                           standard day; the cold corner is run in the report
DT_BAG = 1e-4
X_BAG = pd.X_PACK_C + 0.10         # bag centre: under the pack, just aft of it, near the CG
Z_BAG = -pd.D_POD_EQ / 2           # on the belly
TURRET_PROUD = pd.GIMBAL_EXPOSED * pd.GIMBAL_D     # how far the turret hangs below the belly
CRUSH_NOBAG = 0.03        # m, the pod belly's crush if the bag does not inflate — ASSUMED
ETA_CRUSH = 0.50          # crush efficiency of a composite belly — ASSUMED


VENT_MODELS = ("orifice", "flap")
# 'orifice': a burst patch opens at p_vent and leaves a fixed orifice of area
#            A_v — the classic vented bag; the force then decays as v^2 and
#            the stroke is long.
# 'flap':    a sprung relief flap whose open area rises linearly from zero at
#            p_vent to A_v at the design pressure — a pressure regulator; the
#            force holds near design through the stroke. ASSUMED hardware,
#            priced as the same patch plus a spring (R-REC-3 tests it).
VENT_MODEL = "flap"       # the adopted vent — a decision, priced both ways below
V_PAD_ZERO = 0.05         # m/s, below this the bag has stopped the aircraft
ETA_PAD = ETA_CRUSH       # the last BAG_RESIDUAL of squashed fabric absorbs the
#                           residual speed as a crush pad at this efficiency


def airbag_impact(m, v0, h0, A_v, p_vent, A=A_BAG, T=T_BAG, p_amb=pd.P_SL,
                  dt=DT_BAG, t_max=1.5, model=VENT_MODEL, p_des=None, h_floor=None):
    """Integrate the impact down to the residual pad height. Returns the
    peak load factor on the aircraft (g units, gravity included) — the
    larger of the bag phase and the pad that takes the residual speed —
    the stroke used, the speed at the pad, the peak gauge pressure and the
    achieved stroke efficiency. h_floor (default BAG_RESIDUAL) is the bag
    height at which something other than the bag takes the load — the pad,
    or (A-50) a proud ball on a bag sized for a stowed one; the gas left in
    the bag is returned for the rest height."""
    p_des = GIMBAL_G_LAND * m * G0 / A if p_des is None else p_des
    h_floor = BAG_RESIDUAL if h_floor is None else h_floor
    h = h0
    v = v0                       # downward positive
    p = p_amb + P_PREFILL
    V = A * h
    mgas = p * V / (R_AIR * T)
    T_g = T
    vented = False
    n_peak, p_peak, t = 0.0, 0.0, 0.0
    work = 0.0
    while t < t_max:
        V = A * h
        rho_g = mgas / V
        p = rho_g * R_AIR * T_g
        pg = p - p_amb
        if model == "orifice":
            if not vented and pg >= p_vent:
                vented = True
            A_open = A_v if vented else 0.0
        else:
            frac = (pg - p_vent) / max(p_des - p_vent, 1.0)
            A_open = A_v * min(1.0, max(0.0, frac))
            vented = vented or A_open > 0
        if A_open > 0 and pg > 0:
            mdot = CD_VENT * A_open * math.sqrt(2 * rho_g * pg)
            mgas = max(mgas - mdot * dt, 1e-9)
        F = max(pg, 0.0) * A
        a = F / m - G0                 # upward acceleration
        n_peak = max(n_peak, F / (m * G0))
        p_peak = max(p_peak, pg)
        dh = v * dt
        V_new = A * max(h - dh, 1e-6)
        if V_new < V:
            T_g = T_g * (V / V_new) ** (GAMMA_AIR - 1)
        h -= dh
        work += F * dh
        v -= a * dt
        t += dt
        if v <= 0.0 or h <= h_floor:
            break
    v_pad = max(v, 0.0) if h <= h_floor and v > V_PAD_ZERO else 0.0
    n_pad = v_pad ** 2 / (2 * G0 * BAG_RESIDUAL * ETA_PAD) + 1.0 if v_pad > 0 else 0.0
    stroke = h0 - h
    n_all = max(n_peak, n_pad)
    eta = (0.5 * m * v0 ** 2) / (n_all * m * G0 * (stroke + (BAG_RESIDUAL if v_pad > 0 else 0.0))) \
        if stroke > 0 and n_all > 0 else 0.0
    return dict(n_peak=n_all, n_bag=n_peak, n_pad=n_pad, stroke=stroke,
                bottomed=v_pad > 0, p_peak=p_peak, h_end=h, eta=eta, vented=vented,
                t=t, v_end=v_pad, work=work, m_gas=mgas, T_gas=T_g)


def size_vent(m, v0, h0, A=A_BAG, g_target=GIMBAL_G_LAND, T=T_BAG, p_amb=pd.P_SL,
              model=VENT_MODEL):
    """Golden-section search on the vent area for the least peak g (bag
    phase or residual pad, whichever is worse); the vent starts to open at
    VENT_FRAC of the design pressure g_target x W / A."""
    p_des = g_target * m * G0 / A
    p_vent = VENT_FRAC * p_des
    lo, hi = 1e-4, 0.08

    def f(Av):
        r = airbag_impact(m, v0, h0, Av, p_vent, A, T, p_amb, model=model, p_des=p_des)
        return r["n_peak"], r

    gr = (math.sqrt(5) - 1) / 2
    a, b = lo, hi
    c, d = b - gr * (b - a), a + gr * (b - a)
    fc, fd = f(c)[0], f(d)[0]
    for _ in range(26):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = f(c)[0]
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = f(d)[0]
    Av = 0.5 * (a + b)
    res = f(Av)[1]
    res["A_v"] = Av
    res["p_vent"] = p_vent
    res["p_des"] = p_des
    res["d_v"] = math.sqrt(4 * Av / math.pi)
    res["model"] = model
    return res


def vent_area_steady(m, v0, A=A_BAG, g_target=GIMBAL_G_LAND, T=T_BAG, p_amb=pd.P_SL):
    """Closed form for the fixed orifice: outflow at the design pressure
    equals the displacement A v0 — the textbook vented-bag sizing."""
    p_des = g_target * m * G0 / A
    rho_g = (p_amb + p_des) / (R_AIR * T)
    return A * v0 / (CD_VENT * math.sqrt(2 * p_des / rho_g))


def p_isa(h):
    """ISA static pressure from layer 1's density and temperature."""
    rho, T, _ = pd.isa(h)
    return rho * R_AIR * T


def bag_mass(h0, A=A_BAG, W=BAG_W, L=BAG_L):
    """Fabric of a rectangular pillow (two faces + four walls), seams and
    tapes, the burst patch and orifice, the blower and its check valve, the
    belly doors and the straps that hold the bag under the CG."""
    A_fabric = 2 * A + 2 * (W + L) * h0
    m_fabric = A_fabric * BAG_FABRIC_KG_M2 * CLOTH_SEAM_FACTOR
    items = [("bag fabric, coated nylon, seams and tapes", m_fabric),
             ("burst patch, orifice ring, fill valve", 0.04),
             ("blower and check valve", 0.12),
             ("belly doors, hinges, release", 0.12),
             ("bag straps and attachment to the keel", 0.06)]
    return sum(v for _, v in items), items, A_fabric


def bag_pressure_check(p_peak, W=BAG_W):
    """Hoop tension in the bag wall at the peak pressure, on the bag's
    half-width as the radius, against the coated fabric's rating."""
    T_wall = p_peak * W / 2
    return T_wall, BAG_FABRIC_STRENGTH_N_M / (T_wall * DF_TEXTILE) - 1


def no_bag_landing(m, v0):
    """If the bag does not inflate: the belly crushes CRUSH_NOBAG at ETA_CRUSH."""
    n = v0 ** 2 / (2 * G0 * CRUSH_NOBAG * ETA_CRUSH)
    return n


CO2_CARTRIDGE_GROSS_NET = 3.5   # (cartridge + gas) / gas for a 16 g threaded CO2
#                                 cartridge (57 g gross) — class figure, ASSUMED
CO2_VP_MINUS40_MPA = 1.0        # MPa, CO2 vapour pressure at -40 C (NIST tables,
#                                 transcribed — ASSUMED to +/-10%); 5.7 MPa at +20 C
CO2_VP_PLUS20_MPA = 5.7
BLOWER_MASS = 0.12              # kg, the blower + check valve in bag_mass() — ASSUMED


def inflator_options(h0, A=A_BAG, T=T_BAG, p_amb=pd.P_SL):
    """The gas the bag needs at pre-fill, and what carrying it costs: a
    blower draws it from the air; cold gas must carry it as CO2 cartridges."""
    V = A * h0
    m_air = (p_amb + P_PREFILL) * V / (R_AIR * T)
    m_co2 = m_air * 44.0 / 28.97            # same moles at the same p, V, T
    return dict(V=V, m_air=m_air, m_co2=m_co2, m_cartridges=m_co2 * CO2_CARTRIDGE_GROSS_NET,
                m_blower=BLOWER_MASS)


RETRACT_MASS = 0.35       # kg, turret retract: actuator, guide, doors, wiring — ASSUMED
RETRACT_SPEED = 0.010     # m/s, a screw actuator — ASSUMED
NOSE_SKID_MASS = 0.08     # kg, a crush block under the turret for option B — ASSUMED

# A-50 (revision 3): THE ADOPTED TURRET CHOICE is `isr`'s (isr.TURRET_RETRACTS,
# read here, never re-decided); this file sizes the landing on it and prices
# it against the other option below. Fallback if isr cannot be loaded: the same
# decision, labelled as a fallback in the output.
TURRET_RETRACTS_FALLBACK = False
TURRET_RETRACTS = isr.TURRET_RETRACTS if HAVE_ISR else TURRET_RETRACTS_FALLBACK
TURRET_RETRACTS_SRC = "isr.TURRET_RETRACTS, imported" if HAVE_ISR else "FALLBACK (isr not loadable)"
PROUD_LAND = 0.0 if TURRET_RETRACTS else TURRET_PROUD     # m the bag must hold the belly clear of the ground by
AB_KEY = "retract" if TURRET_RETRACTS else "qualify"      # the adopted bag in _AB


# ─────────────────────────────────────────── 7. descent, wind, drift, footprint
WIND_ALPHA = 0.143        # power-law exponent, open terrain (the 1/7 law) — a
#                           standard boundary-layer profile, ASSUMED to apply
WIND_H_REF = 10.0         # m, the reference height of a surface wind
WIND_H_BL = 1000.0        # m AGL, the top of the boundary-layer profile — ASSUMED
WIND_TOP_RATIO = 2.0      # free-atmosphere wind at 3,200 m AGL / surface wind
#                           when no upper wind is stated — ASSUMED
WIND_SURFACE_CASES = (0.0, 2.0, 4.0, 6.0, 8.0, 10.0)
WIND_UPPER_STATED = 15.0  # m/s, a stated free-atmosphere wind at station height
#                           (a typical 700 hPa wind over the Nordic winter) — ASSUMED
H_DEPLOY_MARGIN_FRAC = 0.25   # margin on the integrated minimum deployment height
H_DEPLOY_MARGIN_ABS = 30.0    # m, plus this — ASSUMED
V_LAND_WIND_LIMIT_RULE = 1.0  # touchdown horizontal speed <= this x the sink speed


def wind_profile(h_agl, V10, V_top=None):
    """Power law to WIND_H_BL, then linear to V_top at station height."""
    V_top = WIND_TOP_RATIO * V10 if V_top is None else V_top
    if h_agl <= 0:
        return 0.0
    V_bl = V10 * (WIND_H_BL / WIND_H_REF) ** WIND_ALPHA
    if h_agl <= WIND_H_BL:
        return V10 * (h_agl / WIND_H_REF) ** WIND_ALPHA if h_agl >= WIND_H_REF else V10 * (h_agl / WIND_H_REF)
    f = (h_agl - WIND_H_BL) / (H_AGL_DESIGN - WIND_H_BL)
    return V_bl + (V_top - V_bl) * f


def descend(m, S_o, h_deploy_agl, h_field, V10=0.0, V_top=None, dt=DT_DESC):
    """Quasi-steady descent from h_deploy_agl to the ground at the field
    elevation h_field: the sink speed at each altitude's density, the wind
    at each height integrated to a drift. Returns time, drift and the sink at
    touchdown."""
    h = h_deploy_agl
    t, drift = 0.0, 0.0
    v_td = None
    while h > 0:
        rho = pd.isa(h_field + h)[0]
        v = sink_speed(m, S_o, rho)
        w = wind_profile(h, V10, V_top)
        step = min(dt, h / v)
        drift += w * step
        h -= v * step
        t += step
        v_td = v
    return dict(t=t, drift=drift, v_td=v_td)


def footprint(m, S_o, h_deploy_agl, h_field, V10, V_top=None, x_ls=0.0):
    """Footprint radius: the drift plus the along-track distance flown before
    line stretch (the deployment point is not the release point)."""
    d = descend(m, S_o, h_deploy_agl, h_field, V10, V_top)
    return dict(R=d["drift"] + x_ls, drift=d["drift"], t=d["t"], v_td=d["v_td"])


# ────────────────────────────────────────────── 8. the mass fixed point
SWIVEL_MASS = 0.06        # kg, a ball-bearing swivel rated well above the peak — ASSUMED
CUTTER_MASS = 0.025       # kg each, pyrotechnic reefing-line cutter — ASSUMED
RING_MASS = 0.004         # kg, reefing ring — ASSUMED
FITTING_MASS = 0.04       # kg each, bridle attachment fitting — ASSUMED
HATCH_MASS = 0.12         # kg, bay hatch, spring latch, release — ASSUMED
RELEASE_MASS = 0.06       # kg, canopy release at touchdown + contact switch — ASSUMED
SEQUENCER_MASS = 0.05     # kg, cutter firing circuit, harness — ASSUMED
DBAG_FACTOR = 0.08        # deployment bag mass / canopy assembly mass — ASSUMED


def peak_force(m, n_lim=N_LIMIT_POS):
    """The riser's design peak: the reefing is designed so no stage exceeds
    n_lim on the bound, so the peak force IS n_lim x W."""
    return n_lim * m * G0


def recovery_mass(m_total, retract=None, verbose=False):
    """The recovery system's mass at the total mass it must lower. Every
    line is sized here; the airbag height follows the turret decision
    (retract=None: the ADOPTED one, TURRET_RETRACTS)."""
    retract = TURRET_RETRACTS if retract is None else retract
    S_o = canopy_area(m_total)
    g = cross_geometry(S_o)
    ln = n_lines(S_o)
    F = peak_force(m_total)
    F_ult = F * SF_ULT
    items = []
    # canopy cloth
    m_cloth = S_o * CLOTH_KG_M2 * CLOTH_SEAM_FACTOR
    items.append(("canopy cloth (MIL-C-7020 Type I, 1.1 oz) incl. seams/tapes", m_cloth))
    # suspension lines: F x DF over the ends, at the convergence angle
    phi = math.asin(min(1.0, (g["D_p"] / 2) / g["l_e"]))
    F_line = F * DF_TEXTILE / (ln["ends"] * math.cos(phi))
    cord = pick(CORDS, F_line)
    m_lines = ln["continuous"] * ln["length_each"] * cord[2]
    items.append((f"suspension lines, {ln['continuous']} x {cord[0]}", m_lines))
    # riser
    web_r = pick(WEBBINGS, F * DF_TEXTILE)
    items.append((f"riser {RISER_LEN:.1f} m, {web_r[0]}", RISER_LEN * web_r[2]))
    # bridle legs
    hg = hang_geometry(pd.statement()[1], pd.statement()[2], W=m_total * G0)
    F_leg = F * DF_TEXTILE * max(LEG_SHARE_OPEN, hg["share_fwd"], hg["share_aft"])
    web_b = pick(WEBBINGS, F_leg)
    m_bridle = (hg["L_fwd"] + hg["L_aft"]) * web_b[2]
    items.append((f"bridle legs {hg['L_fwd']:.2f} + {hg['L_aft']:.2f} m, {web_b[0]}", m_bridle))
    items.append(("swivel", SWIVEL_MASS))
    items.append(("bridle attachment fittings (2)", 2 * FITTING_MASS))
    # reefing hardware: rings on every line end at the skirt, lines per stage, cutters
    sched_stages = SCHEDULE["n_stages"] if "SCHEDULE" in globals() and SCHEDULE else 3
    n_disreef = sched_stages - 1
    reef_line = sum(r["line_len"] for r in reefing_ratios(SCHEDULE["stages"], S_o)[:-1]) \
        if "SCHEDULE" in globals() and SCHEDULE else 0.0
    items.append((f"reefing: {ln['ends']} rings, {n_disreef} reefing lines, "
                  f"{CUTTERS_PER_EVENT * n_disreef} cutters",
                  ln["ends"] * RING_MASS + reef_line * CORDS[0][2]
                  + CUTTERS_PER_EVENT * n_disreef * CUTTER_MASS))
    m_canopy_assy = sum(v for _, v in items)
    pc = pilot_chute(m_canopy_assy)
    items.append((f"pilot chute D_o {pc['D_pc']:.2f} m + spring", pc["m_pc"] + 0.06))
    items.append(("deployment bag", DBAG_FACTOR * m_canopy_assy))
    items.append(("bay hatch, latch, release", HATCH_MASS))
    items.append(("canopy release at touchdown + contact switch", RELEASE_MASS))
    items.append(("sequencer, cutter firing circuit", SEQUENCER_MASS))
    m_para = sum(v for _, v in items)
    # airbag
    h0 = _AB["retract"][0] if retract else _AB["qualify"][0]
    m_bag, bag_items, _ = bag_mass(h0)
    items.append((f"airbag {BAG_W:.2f} x {BAG_L:.2f} x {h0:.2f} m, blower, doors, straps", m_bag))
    if retract:
        items.append(("turret retract mechanism", RETRACT_MASS))
    else:
        items.append(("nose crush block under the turret", NOSE_SKID_MASS))
    m_total_rec = sum(v for _, v in items)
    return dict(items=items, m=m_total_rec, m_para=m_para, m_bag=m_bag, S_o=S_o,
                geo=g, lines=ln, cord=cord, web_riser=web_r, web_bridle=web_b,
                F=F, F_ult=F_ult, F_line=F_line, F_leg=F_leg, phi=phi, hang=hg,
                pilot=pc, m_canopy_assy=m_canopy_assy, m_cloth=m_cloth)


def converge_mass(retract=None, n_iter=200, tol=1e-9):
    """m_total = M_AIRFRAME_LESS_REC + m_rec(m_total): the canopy is sized by
    the mass it lowers and its own mass is part of it. Fixed-point iteration
    (the map is a contraction: the recovery mass grows sub-linearly)."""
    m = MTOW
    for i in range(n_iter):
        r = recovery_mass(m, retract=retract)
        m_new = M_AIRFRAME_LESS_REC + r["m"]
        if abs(m_new - m) < tol:
            return m_new, r, i + 1
        m = m_new
    return m, r, n_iter


# Airbag heights depend on the stroke the impact model needs; the stroke
# depends on the mass; the mass depends on the bag. v1 sized the bag at layer
# 1's MTOW on a standard day and converged the parachute on it; its bag
# bottomed at the composed mass (A-29). Re-baseline 2 sizes the bag at the
# CONVERGED suspended mass, inside the same outer loop as the parachute and
# the reefing schedule, and to R-REC-3's own acceptance: no bottoming and at
# most GIMBAL_G_LAND at both temperature corners and at the mountain field.
def airbag_corners(m, h0, res, hot_high=False):
    """The adopted bag and vent at R-REC-3's acceptance conditions: the cold
    and hot corners at the design sink and sea-level pressure, and the
    1,500 m field at its own sink and pressure. hot_high=True adds the field
    envelope's launch corner (1,500 m at ISA+35, its own sink, its own gas
    temperature), which R-REC-3 does not name. Returns [(label, result)]."""
    out = []
    for lbl, T in ((f"cold corner {pd.T_AMB_MIN:+.0f} C", pd.T_AMB_MIN + 273.15),
                   (f"hot corner {pd.T_AMB_MAX:+.0f} C", pd.T_AMB_MAX + 273.15)):
        out.append((lbl, airbag_impact(m, V_SINK, h0, res["A_v"], res["p_vent"], T=T,
                                       model=res["model"], p_des=res["p_des"])))
    v_mtn = sink_speed(m, canopy_area(m), RHO_LAND_MTN)
    out.append((f"{pd.FIELD_ELEV_MAX:,.0f} m field, sink {v_mtn:.2f} m/s",
                airbag_impact(m, v_mtn, h0, res["A_v"], res["p_vent"], p_amb=p_isa(pd.FIELD_ELEV_MAX),
                              model=res["model"], p_des=res["p_des"])))
    if hot_high:
        rho_hh, T_hh, _ = pd.isa(pd.FIELD_ELEV_MAX, pd.DT_HOT)
        v_hh = sink_speed(m, canopy_area(m), rho_hh)
        out.append((f"{pd.FIELD_ELEV_MAX:,.0f} m ISA{pd.DT_HOT:+.0f}, sink {v_hh:.2f} m/s",
                    airbag_impact(m, v_hh, h0, res["A_v"], res["p_vent"], T=T_hh, p_amb=p_isa(pd.FIELD_ELEV_MAX),
                                  model=res["model"], p_des=res["p_des"])))
    return out


BALL_REST_CLEAR = 0.030   # m, the proud ball's least clearance above the ground once the bag has
#                           settled and cooled (grass, stubble, stones) — ASSUMED, a decision (A-50)


def rest_height(res, m, T=T_BAG, p_amb=pd.P_SL, A=A_BAG, model=VENT_MODEL, p_vent=None):
    """Bag height once the aircraft has stopped and the gas is back at T: the
    relief flap reseals below p_vent, so the gas left after the stroke holds
    the weight at W/A gauge; a fixed orifice never reseals and the bag
    empties onto its residual."""
    p_rest = m * G0 / A
    p_vent = res["p_vent"] if p_vent is None else p_vent
    if model == "orifice" or p_rest >= p_vent:
        return BAG_RESIDUAL
    return res["m_gas"] * R_AIR * T / ((p_amb + p_rest) * A)


def _corner_conditions():
    """(T, p_amb) of airbag_corners()'s rows, in its order (hot_high=True)."""
    T_hh = pd.isa(pd.FIELD_ELEV_MAX, pd.DT_HOT)[1]
    p_m = p_isa(pd.FIELD_ELEV_MAX)
    return [(pd.T_AMB_MIN + 273.15, pd.P_SL), (pd.T_AMB_MAX + 273.15, pd.P_SL), (T_BAG, p_m), (T_hh, p_m)]


def _bag_ok(r, g_target, proud):
    return r["n_peak"] <= g_target + 1e-6 and r["h_end"] >= BAG_RESIDUAL + proud - 1e-9


def _airbag_sizing(m, v0, proud, model=VENT_MODEL, g_target=GIMBAL_G_LAND, corners=True, hot_high=False):
    """Bisection on the initial bag height for the least h0 whose best vent
    holds the peak at or below g_target and leaves BAG_RESIDUAL + the
    turret's proud height under the pod at the bottom of the stroke — and,
    with the turret proud, the ball BALL_REST_CLEAR off the ground once the
    bag has settled and cooled (A-50) — on the standard day and,
    with corners=True, at every airbag_corners() condition too. The bag
    height is what the turret decision buys or sells."""
    lo, hi = 0.10, 1.50
    best = None
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        r = size_vent(m, v0, mid, model=model, g_target=g_target)
        ok = _bag_ok(r, g_target, proud)
        if ok and proud > 0:       # the proud ball must also stay clear once the bag settles (A-50)
            ok = rest_height(r, m) >= proud + BALL_REST_CLEAR
        if ok and corners:
            cs = airbag_corners(m, mid, r, hot_high=hot_high)
            ok = all(_bag_ok(c, g_target, proud) for _, c in cs)
            if ok and proud > 0:
                ok = all(rest_height(c, m, T, p, p_vent=r["p_vent"]) >= proud + BALL_REST_CLEAR
                         for (_, c), (T, p) in zip(cs, _corner_conditions()))
        if ok:
            hi, best = mid, (mid, r)
        else:
            lo = mid
    if best is None:
        r = size_vent(m, v0, hi, model=model, g_target=g_target)
        best = (hi, r)
    return best


def _size_airbags(m):
    return dict(retract=_airbag_sizing(m, V_SINK, 0.0, hot_high=True),
                qualify=_airbag_sizing(m, V_SINK, TURRET_PROUD, hot_high=True),
                orifice=_airbag_sizing(m, V_SINK, 0.0, model="orifice", corners=False))


V_SINK_SL = None          # set below once the sizing runs
# v1's method, kept for the A-29 comparison: layer 1's MTOW, standard day only.
_AB_V1_METHOD = _airbag_sizing(MTOW, V_SINK, 0.0, corners=False)
AIRBAG_H0_V1_METHOD = _AB_V1_METHOD[0]    # m, the bag v1's sizing gives on this aircraft

# The outer loop: airbag at the current suspended mass -> parachute mass fixed
# point on it -> reefing schedule at the converged canopy; until neither the
# suspended mass nor the schedule moves.
_AB = {}
SCHEDULE = None
SCHEDULE = design_schedule(MTOW, canopy_area(MTOW))
_m_prev = MTOW
_OUTER = 0
for _OUTER in range(1, 9):
    _AB.update(_size_airbags(_m_prev))
    M_TOTAL_REC, REC, REC_ITER = converge_mass(retract=TURRET_RETRACTS)
    _S = design_schedule(M_TOTAL_REC, REC["S_o"])
    _same = (_S["n_stages"] == SCHEDULE["n_stages"]
             and all(abs(a - b) < 1e-6 for a, b in zip(_S["stages"], SCHEDULE["stages"]))
             and abs(M_TOTAL_REC - _m_prev) < 1e-6)
    SCHEDULE = _S
    _m_prev = M_TOTAL_REC
    if _same:
        break
OUTER_CONVERGED = _same
# Both turret options' bags, at the converged suspended mass (the comparison):
AIRBAG_H0_RETRACT = _AB["retract"][0]     # m, bag for a RETRACTED turret — option (b); NOT adopted unless TURRET_RETRACTS
AIRBAG_H0_QUALIFY = _AB["qualify"][0]     # m, bag for the turret riding proud — option (a)
AIRBAG_H0_ORIFICE = _AB["orifice"][0]
AIRBAG_RETRACT = _AB["retract"][1]
AIRBAG_QUALIFY = _AB["qualify"][1]
AIRBAG_ORIFICE = _AB["orifice"][1]
# THE ADOPTED BAG (A-50): the one sized on isr's turret choice. Siblings read these.
AIRBAG_H0_ADOPTED = _AB[AB_KEY][0]        # m
AIRBAG_ADOPTED = _AB[AB_KEY][1]
DH_BAG_A50 = AIRBAG_H0_QUALIFY - AIRBAG_H0_RETRACT   # m the proud ball adds to the bag
DM_BAG_A50 = bag_mass(AIRBAG_H0_QUALIFY)[0] - bag_mass(AIRBAG_H0_RETRACT)[0]   # kg it adds
AIRBAG_CORNERS = airbag_corners(M_TOTAL_REC, AIRBAG_H0_ADOPTED, AIRBAG_ADOPTED, hot_high=True)
V_SINK_HOT_HIGH = sink_speed(M_TOTAL_REC, REC["S_o"], pd.isa(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0])   # m/s
# What the hot-high corner costs: the bag sized on R-REC-3's v1 conditions only
# (both temperatures, the ISA mountain field) — the difference is its price.
_AB_NO_HH = _airbag_sizing(M_TOTAL_REC, V_SINK, PROUD_LAND, hot_high=False)
AIRBAG_H0_NO_HOT_HIGH = _AB_NO_HH[0]      # m, the bag without the hot-high corner
AIRBAG_NO_HH_AT_HH = airbag_corners(M_TOTAL_REC, AIRBAG_H0_NO_HOT_HIGH, _AB_NO_HH[1], hot_high=True)[-1][1]
DM_BAG_HOT_HIGH = bag_mass(AIRBAG_H0_ADOPTED)[0] - bag_mass(AIRBAG_H0_NO_HOT_HIGH)[0]   # kg the corner costs


def bag_holds_at(h, dT=0.0, m=None):
    """The adopted bag and vent landing at a field (h, dT): its own sink at
    that density, its gas at that temperature, that pressure."""
    m = M_TOTAL_REC if m is None else m
    rho, T, _ = pd.isa(h, dT)
    v = sink_speed(m, REC["S_o"], rho)
    r = airbag_impact(m, v, AIRBAG_H0_ADOPTED, AIRBAG_ADOPTED["A_v"], AIRBAG_ADOPTED["p_vent"], T=T,
                      p_amb=p_isa(h), p_des=AIRBAG_ADOPTED["p_des"])
    return _bag_ok(r, GIMBAL_G_LAND, PROUD_LAND), r, v


def _h_recovery_max(dT):
    """Highest field elevation on a dT day at which the adopted bag holds."""
    lo, hi = 0.0, 8000.0
    if not bag_holds_at(lo, dT)[0]:
        return lo
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        if bag_holds_at(mid, dT)[0]:
            lo = mid
        else:
            hi = mid
    return lo


H_RECOVERY_MAX_ISA = _h_recovery_max(0.0)          # m field, standard day
H_RECOVERY_MAX_HOT = _h_recovery_max(pd.DT_HOT)    # m field, ISA+35
DA_RECOVERY_MAX = pd.density_altitude(H_RECOVERY_MAX_HOT, pd.DT_HOT)   # m, the recovery envelope's DA limit
# A-29: v1's bag (sized at layer 1's mass, standard day) flown at the converged
# mass and at the corners, with its own vent.
_V1R = _AB_V1_METHOD[1]
AIRBAG_V1_AT_CONVERGED = airbag_impact(M_TOTAL_REC, V_SINK, AIRBAG_H0_V1_METHOD, _V1R["A_v"], _V1R["p_vent"],
                                       p_des=_V1R["p_des"])
AIRBAG_V1_CORNERS = airbag_corners(M_TOTAL_REC, AIRBAG_H0_V1_METHOD, _V1R)
AIRBAG_V1_BOTTOMS = (not _bag_ok(AIRBAG_V1_AT_CONVERGED, GIMBAL_G_LAND, 0.0)
                     or not all(_bag_ok(c, GIMBAL_G_LAND, 0.0) for _, c in AIRBAG_V1_CORNERS))
M_TOTAL_REC_Q, REC_Q, _ = converge_mass(retract=False)
M_TOTAL_REC_R, REC_R, _ = converge_mass(retract=True)
M_REC = REC["m"]                              # kg, the recovery system, ADOPTED option (TURRET_RETRACTS)
M_REC_QUALIFY = REC_Q["m"]                    # kg, option (a): no retract, turret qualified
M_REC_RETRACT = REC_R["m"]                    # kg, option (b): retract (mechanism in the row; blister in the pod)


# ─────────────────────────────── A-50: the turret decision, (a) against (b)
X_BAG_FWD = X_BAG - BAG_L / 2                 # m, the bag's forward edge (the pitch-over pivot)
BALL_LEVER = X_BAG_FWD - pd.X_GIMBAL          # m, ball bottom ahead of that edge


def pitch_to_ball_contact(h_rest, proud):
    """Nose-down pitch about the bag's forward bottom edge at which the ball's
    lowest point touches the ground, deg (90 if the ball is over the bag)."""
    if proud <= 0.0:
        return 90.0
    if BALL_LEVER <= 0.0:
        return 90.0 if h_rest > proud else 0.0
    return math.degrees(math.atan2(h_rest - proud, BALL_LEVER))


# (a) the adopted-if-no-retract bag at rest, every corner
REST_A = [(lbl, rest_height(c, M_TOTAL_REC_Q, T, p, p_vent=AIRBAG_QUALIFY["p_vent"]), c) for (lbl, c), (T, p)
          in zip(airbag_corners(M_TOTAL_REC_Q, AIRBAG_H0_QUALIFY, AIRBAG_QUALIFY, hot_high=True), _corner_conditions())]
H_REST_A_MIN = min(h for _, h, _ in REST_A)                 # m, lowest rest height over the corners
BALL_CLEAR_REST_A = H_REST_A_MIN - TURRET_PROUD             # m, ball bottom to ground at rest, worst corner
BALL_CLEAR_STROKE_A = min(c["h_end"] for _, _, c in REST_A) - TURRET_PROUD   # m, at the bottom of the stroke
PITCH_BALL_A_DEG = pitch_to_ball_contact(H_REST_A_MIN, TURRET_PROUD)
TURRET_G_LAND_A = max([AIRBAG_QUALIFY["n_peak"]] + [c["n_peak"] for _, _, c in REST_A])   # g on the turret, worst
# (b) retract that fails to stow: the ball, proud, on the bag sized for a stowed one
STOW_FAIL_B = airbag_impact(M_TOTAL_REC_R, V_SINK, AIRBAG_H0_RETRACT, AIRBAG_RETRACT["A_v"], AIRBAG_RETRACT["p_vent"],
                            p_des=AIRBAG_RETRACT["p_des"], h_floor=BAG_RESIDUAL + TURRET_PROUD)
V_BALL_STRIKE_B = STOW_FAIL_B["v_end"]        # m/s the ball meets the ground at if the retract does not stow
T_STOW = (TURRET_PROUD + 0.02) / RETRACT_SPEED   # s, retract travel time (20 mm past flush)
# mass: (b) carries the blister shell in the pod structure, priced by isr on pd's shell
M_BLISTER = isr.BLISTER["m_shell"] if HAVE_ISR else float("nan")
M_OPT_A = M_REC_QUALIFY                       # kg, recovery-row mass, option (a)
M_OPT_B = M_REC_RETRACT + M_BLISTER           # kg, option (b): row + blister shell
DM_A50_B_MINUS_A = M_OPT_B - M_OPT_A          # kg (b) costs over (a)
# on station on pd's mission at each option's own aircraft mass (isr's mission_with; (b) on isr's blister polar)
if HAVE_ISR:
    T_ONSTATION_BASE = isr.mission_with()["t"]                               # pd.MTOW, pd's rows
    T_ONSTATION_A = isr.mission_with(m=M_TOTAL_REC_Q)["t"]
    T_ONSTATION_B = isr.mission_with(m=M_TOTAL_REC_R + M_BLISTER, drag_polar=isr.blister_polar)["t"]
    DCDA_B = isr.BLISTER["dCDA"]
else:
    T_ONSTATION_BASE = T_ONSTATION_A = T_ONSTATION_B = DCDA_B = float("nan")
DT_A50_B_MINUS_A = T_ONSTATION_B - T_ONSTATION_A    # h
# The trade's own verdict: (b) is preferred only if it is lighter, holds more
# station time, and its stow failure does not put the ball into the ground.
A50_TRADE_PREFERS_RETRACT = bool(DM_A50_B_MINUS_A < 0 and DT_A50_B_MINUS_A > 0 and V_BALL_STRIKE_B <= 0.0)
A50_CONSISTENT = (A50_TRADE_PREFERS_RETRACT == TURRET_RETRACTS)
# the adopted option against layer 1's rows (pd.MASS_ITEMS): recovery and gimbal
GIMBAL_ROW_L1 = next(r[1] for r in pd.MASS_ITEMS if r[0].startswith("gimbal"))
DM_GIMBAL_ROW_A50 = 0.0          # kg: neither option changes the turret; the landing qualification is a test,
#                                  the retract hardware sits in THIS row and the blister in the pod structure
DM_POD_ROW_A50 = 0.0 if not TURRET_RETRACTS else M_BLISTER   # kg the adopted option adds to the pod structure
# the turret-station item IN the adopted row (at pd.X_GIMBAL): what a sibling splitting
# this row must use — RETRACT_MASS is only in the row when TURRET_RETRACTS
M_TURRET_STATION = RETRACT_MASS if TURRET_RETRACTS else NOSE_SKID_MASS
DELTA_REC = M_REC - REC_ROW_L1_MASS           # kg against layer 1's row
S_O = REC["S_o"]                              # m^2, the canopy at the converged mass
GEO = REC["geo"]
D_O = GEO["D_o"]
SCHEDULE_VC = design_schedule(M_TOTAL_REC, S_O, V_cmd=V_CRUISE, gamma_deg=0.0, level=True)
SCHEDULE_VS = design_schedule(M_TOTAL_REC, S_O, V_cmd=1.1 * V_S1, gamma_deg=0.0, level=True)
STAGES = SCHEDULE["stages"]
DELAYS = SCHEDULE["delays"]
N_STAGES = SCHEDULE["n_stages"]
N_CUTTERS = SCHEDULE["n_cutters"]
F_PEAK_LIMIT = peak_force(M_TOTAL_REC)
V_SINK_MTN = sink_speed(M_TOTAL_REC, S_O, RHO_LAND_MTN)
V_SINK_DESIGN_FIELD = sink_speed(M_TOTAL_REC, S_O, RHO_LAND)
V_SINK_SL = sink_speed(M_TOTAL_REC, S_O, RHO_SL)
V_SINK_STATION = sink_speed(M_TOTAL_REC, S_O, pd.RHO_CR)


# The same schedule (fixed cutter delays) flown at the other deployment speeds.
def fly_schedule(m, S_o, V_cmd, gamma_deg, level, j=J_INFL):
    pls = pre_line_stretch(m, V_cmd, gamma_deg, S_o, level=level)
    run = integrate_stages(m, S_o, STAGES, DELAYS, pls["state"], j=j)
    return dict(pls=pls, run=run, h_loss_total=pls["h_loss"] + run["h_loss"],
                t_total=pls["t"] + run["t"])


FLY_VD = fly_schedule(M_TOTAL_REC, S_O, V_D, GAMMA_UPSET_DEG, False)
FLY_VC = fly_schedule(M_TOTAL_REC, S_O, V_CRUISE, 0.0, True)
FLY_VS = fly_schedule(M_TOTAL_REC, S_O, 1.1 * V_S1, 0.0, True)
H_MIN_UPSET = FLY_VD["h_loss_total"] * (1 + H_DEPLOY_MARGIN_FRAC) + H_DEPLOY_MARGIN_ABS
H_MIN_CRUISE = FLY_VC["h_loss_total"] * (1 + H_DEPLOY_MARGIN_FRAC) + H_DEPLOY_MARGIN_ABS
H_DEPLOY_NOM = math.ceil(H_MIN_CRUISE / 10.0) * 10.0     # the nominal deployment height, m AGL

# A-31 on the re-baselined pod: what goes in the bay is the parachute assembly
# less the hatch, the touchdown release and the sequencer (structure-mounted).
M_PACKED = REC["m_para"] - HATCH_MASS - RELEASE_MASS - SEQUENCER_MASS   # kg packed in the bay
BAY = bay_closure(M_PACKED)
ESC_ZONE_L = 2 * (pd.L_POD - pd.X_ESC)    # m, the ESC's zone if centred where layer 1 puts it
A31_ROOM_FOR_ESC = BAY["L_left_press"] >= ESC_ZONE_L
X_BAY_AFT_PRESS = X_ROOT_TE + BAY["L_press"]          # m, aft end of the full-section, pressure-packed bay
A31_OVERLAP = max(0.0, X_BAY_AFT_PRESS - (pd.L_POD - ESC_ZONE_L))   # m the bay runs into the ESC zone
DM_POD_A31 = pd.POD_SHELL_KG_M * A31_OVERLAP           # kg of pod shell to stretch it out of the way
X_BAY_CENTROID_PRESS = X_ROOT_TE + 0.5 * BAY["L_press"]   # m, vs pd.X_REC
if BAY["fits_drawn"]:
    A31_STATUS = "CLOSED"
    A31_VERDICT = "CLOSED — the packed system fits the bay layer 1 draws."
elif BAY["fits_bound_press"]:
    A31_STATUS = "CLOSED BY LAYOUT" if A31_ROOM_FOR_ESC else "OPEN (layout)"
    A31_VERDICT = (f"the bay layer 1 DRAWS does not hold it at any packing density up to {PACK_DENSITY_PRESS:.0f} kg/m^3 "
                   f"(it needs {BAY['rho_drawn']:.0f}); the pod behind the TE does, if the bay takes the full section for "
                   f"{BAY['L_press'] * 1000:.0f} mm pressure-packed, leaving {BAY['L_left_press'] * 1000:.0f} mm against the "
                   f"{ESC_ZONE_L * 1000:.0f} mm ESC zone layer 1 implies -> "
                   + ("closes by a layout change `loft` makes (R-REC-5)." if A31_ROOM_FOR_ESC else
                      f"the bay runs {A31_OVERLAP * 1000:.0f} mm into the ESC zone: OPEN until the pod grows "
                      f"{A31_OVERLAP * 1000:.0f} mm aft ({DM_POD_A31:+.3f} kg at pd.POD_SHELL_KG_M) or the ESC moves "
                      f"below the bay (R-REC-5)."))
else:
    A31_STATUS = "OPEN"
    A31_VERDICT = (f"OPEN — the packed system exceeds even the whole pod behind the TE pressure-packed "
                   f"({BAY['V_press'] * 1000:.1f} vs {BAY['vol_bound'] * 1000:.1f} L): the pod must grow (R-REC-5).")


# ═══════════════════════════════════════════════════════════════ reports
def _hdr(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def canopy_report():
    print("=" * 78)
    print("FISCHER 26E — LAYER 3: RECOVERY (REEFED CROSS CANOPY, AIRBAG, DRIFT, MASS)")
    print("=" * 78)
    print()
    print("1. THE CANOPY — sized at the mass it lowers, converged (section 8)")
    print(f"  aircraft less layer 1's recovery row  {M_AIRFRAME_LESS_REC:.3f} kg "
          f"(MTOW {MTOW:.3f} - row {REC_ROW_L1_MASS:.3f})")
    print(f"  + this file's recovery system         {M_REC:.3f} kg  ->  suspended {M_TOTAL_REC:.3f} kg "
          f"(fixed point in {REC_ITER} mass iterations, {_OUTER} schedule passes)")
    print(f"  sink {V_SINK:.1f} m/s at the {pd.FIELD_ELEV_MAX:,.0f} m field (rho {RHO_LAND_MTN:.3f}), "
          f"C_D0 {CD_CANOPY:.2f} (cross, Knacke table 5-2):")
    print(f"  S_o {S_O:.2f} m^2   D_o {D_O:.2f} m   arms L {GEO['L']:.2f} x W {GEO['W']:.2f} m (W/L {ARM_RATIO:.2f})   "
          f"D_p {GEO['D_p']:.2f} m (D_p/D_o {DP_DO:.2f})   S_p {GEO['S_p']:.1f} m^2")
    print(f"  layer 2 sized {sd.canopy_area():.2f} m^2 at MTOW; the converged system is "
          f"{S_O/sd.canopy_area()-1:+.1%} on area")
    ln = REC["lines"]
    print(f"  lines: {ln['per_arm']} per arm width at {LINE_SPACING:.2f} m -> {ln['continuous']} continuous lines, "
          f"{ln['ends']} ends, each {ln['length_each']:.2f} m (l_e {GEO['l_e']:.2f} m = {LINE_RATIO:.1f} D_o)")
    print(f"  airframe drag under canopy {CDS_AIRCRAFT:.3f} m^2 (CD0 {_CD0_CR:.4f} x S_REF) = "
          f"{CDS_AIRCRAFT/(CD_CANOPY*S_O):.1%} of the canopy's — credited in the descent, not the sizing")
    print(f"  steady sink, with it: {V_SINK_MTN:.2f} m/s at {pd.FIELD_ELEV_MAX:,.0f} m, "
          f"{V_SINK_DESIGN_FIELD:.2f} at {pd.FIELD_ELEV_DESIGN:,.0f} m, {V_SINK_SL:.2f} at sea level, "
          f"{V_SINK_STATION:.2f} at station ({pd.CRUISE_ALT:,.0f} m)")
    # cloth stress at the peak
    dp = F_PEAK_LIMIT / GEO["S_p"]
    T_cloth = dp * GEO["D_p"] / 4
    print(f"  cloth at the {F_PEAK_LIMIT/1000:.2f} kN peak: dp {dp:.0f} Pa on S_p, membrane tension {T_cloth:.0f} N/m "
          f"x DF {DF_TEXTILE:.2f} = {T_cloth*DF_TEXTILE:.0f} vs {CLOTH_STRENGTH_N_M:.0f} N/m "
          f"(MIL-C-7020 Type I) -> MS {CLOTH_STRENGTH_N_M/(T_cloth*DF_TEXTILE)-1:+.1f}")
    print(f"  the cloth is a porosity and handling choice, not a strength one; {CLOTH_OZYD2:.1f} oz/yd^2 "
          f"= {CLOTH_KG_M2*1000:.1f} g/m^2 is the lightest MIL ripstop")


def opening_report():
    _hdr("2. OPENING SHOCK AND THE REEFING SCHEDULE (R-SD-REEF)")
    W = M_TOTAL_REC * G0
    A_full = CD_CANOPY * S_O
    print(f"  suspended weight {W:.0f} N; wing limit {N_LIMIT_POS:.2f} g -> the riser may not exceed "
          f"{F_PEAK_LIMIT/1000:.2f} kN limit ({F_PEAK_LIMIT*SF_ULT/1000:.2f} kN ultimate)")
    print(f"  infinite-mass bound, Knacke: F = q (C_D S) C_x, C_x {CX_OPEN:.1f}")
    for lbl, V in (("V_D", V_D), ("V_Cmax", V_CMAX), ("V_C", V_CRUISE), ("1.1 V_S1", 1.1 * V_S1)):
        F = q_of(V) * A_full * CX_OPEN
        A_ok = N_LIMIT_POS * W / (q_of(V) * CX_OPEN)
        print(f"    full open at {lbl:8s} {V:5.2f} m/s EAS: {F/1000:6.2f} kN = {F/W:5.1f} g  "
              f"-> the bound permits {A_ok/A_full:6.1%} of the drag area ({A_ok:.2f} m^2)")
    print()
    print(f"  THE SIZING CASE: command at V_D in a {GAMMA_UPSET_DEG:.0f} deg dive (ASSUMED upset), "
          f"{T_DETECT:.1f} s detection + {T_SEQ:.1f} s sequence")
    p = SCHEDULE["pls"]
    print(f"  + bag strip of {p['l_tot']:.2f} m of bridle/riser/lines at x{LS_FACTOR:.1f}: line stretch at "
          f"t {p['t']:.2f} s, {p['v']:.2f} m/s ({p['v']/V_D:.2f} V_D), path {p['gamma']:.0f} deg down, "
          f"{p['h_loss']:.0f} m lost")
    print(f"  the diving aircraft is FASTER than V_D at line stretch: the sequence, not V_D, sets stage 1.")
    print()
    print(f"  inflation law: (C_D S)(t) = A_prev + (A_k - A_prev)(t/t_f)^{J_INFL:.0f}, "
          f"t_f = n D_r / v, n {N_FILL_REEFED:.0f} reefed / {N_FILL_FULL:.0f} full (Knacke table 5-6 band, ASSUMED)")
    print(f"  reefed drag-area law (C_D S)_r/(C_D S)_o = (D_r/D_o)^{REEF_EXP:.1f} — ASSUMED; NO PUBLISHED SOURCE for a cross")
    print()
    print(f"  {'stage':6s}{'C_D S m^2':>11s}{'ratio':>8s}{'D_r/D_o':>9s}{'reef line m':>12s}{'v_open':>8s}{'v_max':>8s}"
          f"{'t_f s':>7s}{'bound g':>9s}{'integ. g':>10s}{'v_term':>8s}{'cutter s':>10s}")
    rr = reefing_ratios(STAGES, S_O)
    for st, r in zip(SCHEDULE["run"]["stages"], rr):
        k = st["k"]
        cut = f"{DELAYS[k-1]:.1f}" if k <= len(DELAYS) else "full"
        print(f"  {k:6d}{st['A']:11.2f}{st['ratio']:8.1%}{r['d_ratio']:9.3f}{r['line_len']:12.2f}{st['v0']:8.2f}"
              f"{st['v_max']:8.2f}{st['t_f']:7.2f}{st['bound_vmax']:9.2f}{st['n_peak']:10.2f}{st['v_term']:8.2f}{cut:>10s}")
    print(f"  {N_STAGES} stages, {N_STAGES-1} disreef events, {N_CUTTERS} cutters ({CUTTERS_PER_EVENT} redundant per event); "
          f"delays from the start of each stage's fill, rounded up to {CUTTER_STEP:.1f} s")
    worst = max(s["n_peak"] for s in SCHEDULE["run"]["stages"])
    worst_b = max(s["bound_vmax"] for s in SCHEDULE["run"]["stages"])
    print(f"  worst stage on the bound {worst_b:.2f} g (designed to {N_LIMIT_POS:.2f}); "
          f"finite-mass integration {worst:.2f} g = {worst/N_LIMIT_POS:.0%} of the limit")
    print(f"  under canopy (path > 80 deg, sink within {SINK_EPS:.0%} of terminal) "
          f"{SCHEDULE['run']['t_settle'] if SCHEDULE['run']['t_settle'] is not None else float('nan'):.1f} s "
          f"after the last cutter's stage; total height lost from the upset {SCHEDULE['h_loss_total']:.0f} m in "
          f"{SCHEDULE['t_total']:.1f} s")
    for note in SCHEDULE["notes"]:
        print(f"  NOTE: {note}")
    print()
    print("  THE SAME CUTTER DELAYS FLOWN AT THE OTHER DEPLOYMENTS (level flight, autopilot alive to line stretch)")
    print(f"  {'case':22s}{'v_ls':>7s}{'stage peaks, integrated g':>32s}{'bounds g':>28s}{'h lost m':>10s}{'t s':>7s}")
    for lbl, fl in (("V_D upset (sizing)", FLY_VD), ("V_C level", FLY_VC), ("1.1 V_S1 level", FLY_VS)):
        pk = "  ".join(f"{s['n_peak']:5.2f}" for s in fl["run"]["stages"])
        bd = "  ".join(f"{s['bound_vmax']:5.2f}" for s in fl["run"]["stages"])
        print(f"  {lbl:22s}{fl['pls']['v']:7.2f}{pk:>32s}{bd:>28s}{fl['h_loss_total']:10.0f}{fl['t_total']:7.1f}")
    print(f"  at 1.1 V_S1 the reefed stages are {max(s['n_peak'] for s in FLY_VS['run']['stages']):.2f} g at most: "
          f"a slow deployment is benign, and the fixed delays only lengthen the descent")
    print()
    print("  SENSITIVITY OF THE SIZING CASE (stage areas re-solved each time)")
    print(f"  {'variation':44s}{'stages':>7s}{'cutters':>8s}{'A1 ratio':>9s}{'worst g':>8s}{'h lost m':>9s}")
    base = SCHEDULE
    print(f"  {'baseline':44s}{base['n_stages']:7d}{base['n_cutters']:8d}{base['stages'][0]/base['A_full']:9.1%}"
          f"{max(s['n_peak'] for s in base['run']['stages']):8.2f}{base['h_loss_total']:9.0f}")
    for lbl, kw in ((f"dive {30:.0f} deg", dict(gamma_deg=30.0)), (f"dive {90:.0f} deg (vertical)", dict(gamma_deg=90.0)),
                    ("inflation exponent 1 (linear)", dict(j=1.0)), ("inflation exponent 3", dict(j=3.0)),
                    (f"command at V_Cmax {V_CMAX:.1f} m/s", dict(V_cmd=V_CMAX))):
        s = design_schedule(M_TOTAL_REC, S_O, **kw)
        print(f"  {lbl:44s}{s['n_stages']:7d}{s['n_cutters']:8d}{s['stages'][0]/s['A_full']:9.1%}"
              f"{max(x['n_peak'] for x in s['run']['stages']):8.2f}{s['h_loss_total']:9.0f}")
    print()
    print(f"  R-REC-1  REEFED DRAG-AREA LAW OF THE CROSS CANOPY: no published source (Knacke fig. 5-72 is the")
    print(f"           solid flat circular). Drop test: this canopy, {N_STAGES-1} reefed stages at the line lengths above,")
    print(f"           a {M_TOTAL_REC:.1f} kg test mass, released at {V_D:.1f} m/s EAS; ACCEPTANCE: measured stage-1")
    print(f"           riser peak <= {F_PEAK_LIMIT/1000:.2f} kN and each stage's steady drag area within +/-15% of the")
    print(f"           {', '.join(f'{a:.1f}' for a in STAGES[:-1])} m^2 designed, else the line lengths are re-cut from the")
    print(f"           measured law and the test repeats.")


def hardware_report():
    _hdr("3. RISER, BRIDLE, LINES, SWIVEL, PILOT CHUTE, BAG — sized at the peak")
    r = REC
    print(f"  design factor for textiles DF = {SF_TEXTILE:.1f} / ({KD_UNSYM:.2f} x {KD_JOINT:.2f} x {KD_ABRASION:.2f} x "
          f"{KD_FATIGUE:.2f} x {KD_TEMP:.2f} x {KD_MOISTURE:.2f}) = {DF_TEXTILE:.2f}  (Knacke ch. 6 build-up, factors ASSUMED)")
    print(f"  peak riser force {r['F']/1000:.2f} kN limit x DF -> {r['F']*DF_TEXTILE/1000:.2f} kN required rating")
    print(f"  riser    {r['web_riser'][0]}: {r['web_riser'][1]/1000:.1f} kN rated -> MS "
          f"{r['web_riser'][1]/(r['F']*DF_TEXTILE)-1:+.2f} {'' if r['web_riser'][3] else 'FAILED: nothing in the catalogue'}")
    print(f"  lines    {r['lines']['ends']} ends at convergence {math.degrees(r['phi']):.1f} deg: {r['F_line']:.0f} N each with DF -> "
          f"{r['cord'][0]}, {r['cord'][1]:.0f} N rated, MS {r['cord'][1]/r['F_line']-1:+.2f}")
    hg = r["hang"]
    print(f"  bridle   legs share {hg['share_fwd']:.2f} / {hg['share_aft']:.2f} of the weight at the {HANG_NOSE_UP_DEG:.0f} deg hang; "
          f"sized at {LEG_SHARE_OPEN:.2f} of the peak x DF = {r['F_leg']/1000:.2f} kN -> {r['web_bridle'][0]}, "
          f"MS {r['web_bridle'][1]/r['F_leg']-1:+.2f}")
    print(f"  swivel   rated >= {r['F']*DF_HARDWARE/1000:.1f} kN (peak x {DF_HARDWARE:.2f} hardware factor), {SWIVEL_MASS*1000:.0f} g")
    F_leg_ult = r["F"] * LEG_SHARE_OPEN * SF_ULT
    fc = fitting_check(F_leg_ult)
    print(f"  fittings {N_FIT_BOLT} x M{D_FIT_BOLT*1000:.0f} A4-70 double shear per leg at {F_leg_ult/1000:.2f} kN ultimate: "
          f"bolt MS {fc['ms_bolt']:+.2f}; bearing {fc['brg']/1e6:.0f} MPa on {sd.T_FITTING*1000:.0f} mm -> MS {fc['ms_brg']:+.2f} "
          f"(x{sd.SF_COMPOSITE_ATT} attachment factor {'MET' if sd.SIG_BRG_WET/fc['brg'] >= sd.SF_COMPOSITE_ATT else 'FAILED'})")
    print(f"  stations: forward fitting x {X_FIT_FWD:.3f} m (front of the wing box), aft fitting x {X_FIT_AFT:.3f} m "
          f"(recovery-bay rear frame), on the crown z {Z_CROWN:+.3f}")
    print()
    print("  HANG GEOMETRY — the aircraft hangs nose-up; the bag under the CG touches first")
    m_, x_cg, z_cg = pd.statement()
    print(f"  CG x {x_cg:.3f} z {z_cg:+.3f} (layer 1, full set); confluence {H_CONFLUENCE:.1f} m above the CG on the earth-vertical")
    for th in (0.0, HANG_NOSE_UP_DEG, 15.0):
        h = hang_geometry(x_cg, z_cg, th)
        print(f"    hang {th:4.0f} deg nose-up: legs fwd {h['L_fwd']:.3f} m / aft {h['L_aft']:.3f} m, "
              f"tensions {h['share_fwd']:.2f} W / {h['share_aft']:.2f} W")
    h = hang_geometry(x_cg, z_cg)
    total = RISER_LEN + max(h["L_fwd"], h["L_aft"])
    print(f"  adopted {HANG_NOSE_UP_DEG:.0f} deg: bridle + riser {total:.2f} m confluence-to-lines (BRIDLE_RISER_LEN {BRIDLE_RISER_LEN:.1f} "
          f"used in the line-stretch time, {'consistent' if abs(total-BRIDLE_RISER_LEN) < 0.3 else 'RE-SET'})")
    z_turret = pd.Z_GIMBAL - pd.GIMBAL_D / 2
    dz_turret = (x_cg - pd.X_GIMBAL) * math.sin(math.radians(HANG_NOSE_UP_DEG))
    print(f"  turret bottom z {z_turret:+.3f} m at x {pd.X_GIMBAL:.2f}: at {HANG_NOSE_UP_DEG:.0f} deg nose-up it is "
          f"{dz_turret*1000:.0f} mm higher than level relative to the bag, {(x_cg-pd.X_GIMBAL):.2f} m ahead of the CG — "
          f"above and ahead of the contact point")
    print()
    pc = r["pilot"]
    print(f"  PILOT CHUTE: {K_PILOT:.0f} x the {r['m_canopy_assy']:.2f} kg canopy assembly at {V_DEPLOY_MIN:.2f} m/s (1.1 V_S1) "
          f"= {pc['F']:.0f} N -> S_o {pc['S_pc']:.3f} m^2, D_o {pc['D_pc']:.2f} m at C_D {CD_PILOT:.2f}; "
          f"{pc['m_pc']*1000:.0f} g; spring {pc['E_spring']:.1f} J for {PILOT_SPRING_V:.0f} m/s")
    cl = prop_and_tail_clearance(V_D)
    cl_c = prop_and_tail_clearance(V_CRUISE)
    print(f"  THE BAY IS {cl['dx_prop']*1000:.0f} mm AHEAD OF THE PUSHER DISC (x_launch {0.5*(pd.X_REC+pd.X_DOME):.2f}, "
          f"X_MOTOR {pd.X_MOTOR:.2f}): a pilot chute must rise {cl['dz_prop']:.2f} m in {cl['t_prop']*1000:.0f} ms at V_D")
    print(f"     -> {cl['w_prop']:.0f} m/s launch velocity to clear a TURNING prop at V_D ({cl_c['w_prop']:.0f} m/s at V_C): "
          f"IMPOSSIBLE with a spring ({PILOT_SPRING_V:.0f} m/s) or a mortar.")
    print(f"     The prop must be STOPPED AND FOLDED before launch (R-REC-4). Folded, the disc is clear and the")
    print(f"     binding item is the h-tail: rise {cl['dz_tail']:.2f} m in {cl['t_tail']*1000:.0f} ms -> "
          f"{cl['w_tail']:.1f} m/s at V_D ({cl_c['w_tail']:.1f} at V_C) against the {PILOT_SPRING_V:.0f} m/s spring -> "
          f"{'MET' if PILOT_SPRING_V >= cl['w_tail'] else 'FAILED: mortar required'}")
    vol, W_in, H_in = bay_volume()
    b = BAY
    packed = b["V_hand"]
    rho_need = b["rho_drawn"]
    print(f"  BAY (A-31), on the re-baselined pod: root TE at x {X_ROOT_TE:.3f} m, {POD_AFT_L*1000:.0f} mm of pod behind it "
          f"(pd.POD_AFT_OF_TE), inside section {W_in*1000:.0f} x {H_in*1000:.0f} mm")
    print(f"    layer 1 draws {BAY_L*1000:.0f} mm (X_REC..X_DOME) x {W_in*1000:.0f} mm x {BAY_D_FRAC*H_in*1000:.0f} mm = {vol*1000:.1f} L; "
          f"the packed system ({M_PACKED:.3f} kg) at {PACK_DENSITY:.0f} kg/m^3 is {packed*1000:.1f} L -> "
          f"{'FITS' if b['fits_drawn'] else f'DOES NOT FIT: {packed/vol:.1f}x the bay'}"
          f"{'' if b['fits_drawn'] else f'; it would need {rho_need:.0f} kg/m^3'}")
    print(f"    upper bound — the full section over all {POD_AFT_L*1000:.0f} mm behind the TE, nothing else there: "
          f"{b['vol_bound']*1000:.1f} L -> hand-packed {'fits' if b['fits_bound'] else 'does NOT fit'}"
          f" ({b['V_hand']/b['vol_bound']:.0%} of it), pressure-packed at {PACK_DENSITY_PRESS:.0f} kg/m^3 "
          f"{b['V_press']*1000:.1f} L ({b['V_press']/b['vol_bound']:.0%})")
    print(f"    full-section bay length needed: {b['L_hand']*1000:.0f} mm hand-packed, {b['L_press']*1000:.0f} mm pressure-packed, "
          f"of {POD_AFT_L*1000:.0f} mm -> {max(b['L_left_press'], 0.0)*1000:.0f} mm left for the ESC, the dome mast and the harness")
    print(f"    VERDICT A-31: {A31_VERDICT}")


def airbag_report():
    _hdr("4. THE AIRBAG, AND THE GIMBAL UNDER IT (R-SD-GIMBAL-LAND)")
    M = M_TOTAL_REC                      # the bag lands the suspended mass, not layer 1's MTOW
    W = M * G0
    ad = AIRBAG_ADOPTED
    tag = "B: turret RETRACTED" if TURRET_RETRACTS else "A: turret PROUD, qualified"
    print(f"  {M:.2f} kg (the converged suspended mass) at {V_SINK:.1f} m/s = {0.5*M*V_SINK**2:.0f} J onto "
          f"{GIMBAL_G_LAND:.0f} g (the turret's ASSUMED limit)")
    print(f"  TURRET CHOICE (A-50): TURRET_RETRACTS = {TURRET_RETRACTS} ({TURRET_RETRACTS_SRC}); the bag holds the belly "
          f"{BAG_RESIDUAL*1000:.0f} + {PROUD_LAND*1000:.0f} mm off the ground at the bottom of the stroke")
    print(f"  layer 2's energy-method stroke: {sd.airbag_stroke()*1000:.0f} mm at eta {AIRBAG_ETA_L2:.2f} "
          f"(its section-6 bag height, stroke + proud ball: {(sd.airbag_stroke() + TURRET_PROUD)*1000:.0f} mm)")
    print(f"  bag {BAG_W:.2f} x {BAG_L:.2f} m = {A_BAG:.3f} m^2 under the pack at x {X_BAG:.2f}; design pressure "
          f"{GIMBAL_G_LAND*W/A_BAG/1000:.1f} kPa gauge; pre-fill {P_PREFILL:.0f} Pa by blower")
    print(f"  1-DOF vented-bag model: isentropic gas, vent opening at {VENT_FRAC:.0%} of design pressure, C_d {CD_VENT:.2f}, "
          f"vent area solved for the least peak g; the last {BAG_RESIDUAL*1000:.0f} mm is a crush pad at eta {ETA_PAD:.2f}")
    print(f"  a SEALED bag on this footprint is a {airbag_impact(M, V_SINK, AIRBAG_H0_ADOPTED, 0.0, 1e9)['n_bag']:.0f} g air spring: "
          f"the vent is the design, not a detail")
    print(f"  {'option':46s}{'h0 mm':>7s}{'vent mm':>9s}{'p_open kPa':>11s}{'bag g':>7s}{'pad g':>7s}{'stroke mm':>10s}{'v_pad':>7s}{'eta':>6s}{'p_pk kPa':>9s}")
    for lbl, h0, res in ((f"A: turret PROUD, qualified{' (ADOPTED)' if not TURRET_RETRACTS else ''}", AIRBAG_H0_QUALIFY, AIRBAG_QUALIFY),
                         (f"B: turret RETRACTED{' (ADOPTED)' if TURRET_RETRACTS else ''}", AIRBAG_H0_RETRACT, AIRBAG_RETRACT),
                         ("B with a burst patch + fixed orifice", AIRBAG_H0_ORIFICE, AIRBAG_ORIFICE)):
        print(f"  {lbl:46s}{h0*1000:7.0f}{res['d_v']*1000:9.1f}{res['p_vent']/1000:11.2f}{res['n_bag']:7.2f}{res['n_pad']:7.2f}"
              f"{res['stroke']*1000:10.0f}{res['v_end']:7.2f}{res['eta']:6.2f}{res['p_peak']/1000:9.2f}")
    d_steady = math.sqrt(4 * vent_area_steady(M, V_SINK) / math.pi)
    print(f"  closed-form orifice (outflow = A v0 at design pressure): {d_steady*1000:.0f} mm; the search's "
          f"{AIRBAG_ORIFICE['d_v']*1000:.0f} mm is {'the same to the search tolerance' if abs(d_steady/AIRBAG_ORIFICE['d_v']-1) < 0.15 else 'different because the bag phase and the pad trade'}")
    print(f"  achieved stroke efficiency: relief flap {AIRBAG_RETRACT['eta']:.2f}, fixed orifice {AIRBAG_ORIFICE['eta']:.2f} (on bag B); "
          f"layer 2 assumed {AIRBAG_ETA_L2:.2f} — "
          f"{'it sits between the two vent designs' if AIRBAG_ORIFICE['eta'] <= AIRBAG_ETA_L2 <= AIRBAG_RETRACT['eta'] else 'UPSTREAM FINDING: sd.AIRBAG_ETA is outside what either vent gives'}")
    print(f"  ADOPTED vent: the relief flap (VENT_MODEL '{VENT_MODEL}'): on bag B {AIRBAG_H0_RETRACT*1000:.0f} mm tall vs "
          f"{AIRBAG_H0_ORIFICE*1000:.0f} mm with a fixed orifice, {(AIRBAG_H0_ORIFICE-AIRBAG_H0_RETRACT)*1000:.0f} mm and "
          f"{bag_mass(AIRBAG_H0_ORIFICE)[0]-bag_mass(AIRBAG_H0_RETRACT)[0]:.3f} kg of bag bought by a sprung flap — and the "
          f"flap RESEALS, which option A needs")
    Tw, ms = bag_pressure_check(ad["p_peak"])
    print(f"  adopted bag wall at {ad['p_peak']/1000:.2f} kPa peak: hoop {Tw:.0f} N/m x DF {DF_TEXTILE:.2f} vs "
          f"{BAG_FABRIC_STRENGTH_N_M/1000:.1f} kN/m coated 420 D -> MS {ms:+.1f}")
    inf = inflator_options(AIRBAG_H0_ADOPTED)
    print(f"  INFLATOR: {inf['V']*1000:.0f} L of bag needs {inf['m_air']*1000:.0f} g of air — a {BLOWER_MASS*1000:.0f} g blower on the "
          f"main pack, or {inf['m_co2']*1000:.0f} g of CO2 = {inf['m_cartridges']*1000:.0f} g of cartridges ({CO2_CARTRIDGE_GROSS_NET:.1f}x gross/net);")
    print(f"     CO2 vapour pressure falls from {CO2_VP_PLUS20_MPA:.1f} MPa at +20 C to {CO2_VP_MINUS40_MPA:.1f} MPa at {pd.T_AMB_MIN:+.0f} C "
          f"({CO2_VP_MINUS40_MPA/CO2_VP_PLUS20_MPA:.0%}) and the charge sublimes as dry ice in the bag: cold gas is "
          f"{inf['m_cartridges']/BLOWER_MASS:.1f}x the blower's mass AND out of envelope. ADOPTED: blower, with a ram-air scoop as the backup (R-REC-7).")
    print(f"  the adopted bag's height is solved so that R-REC-3's acceptance holds at every condition below (v1 sized it on a "
          f"{T_BAG - 273.15:+.0f} C day at layer 1's mass only):")
    for lbl, res in AIRBAG_CORNERS:
        print(f"  {lbl:34s} same bag and vent: peak {res['n_peak']:.2f} g, stroke {res['stroke']*1000:.0f} mm, "
              f"end of stroke {res['h_end']*1000:.0f} mm {'(BOTTOMED)' if res['bottomed'] else ''}")
    hh = AIRBAG_NO_HH_AT_HH
    print(f"  the last row is the field envelope's hot-high corner, which v1's R-REC-3 did not name: sized without it the bag "
          f"is {AIRBAG_H0_NO_HOT_HIGH*1000:.0f} mm and lands there at {hh['n_peak']:.2f} g"
          f"{' BOTTOMED' if hh['bottomed'] else ''} ({V_SINK_HOT_HIGH:.2f} m/s sink); holding it costs "
          f"{(AIRBAG_H0_ADOPTED-AIRBAG_H0_NO_HOT_HIGH)*1000:+.0f} mm and {DM_BAG_HOT_HIGH:+.3f} kg — ADOPTED")
    print(f"  recovery envelope of the adopted bag (R-REC-11): fields up to {H_RECOVERY_MAX_ISA:,.0f} m on a standard day, "
          f"{H_RECOVERY_MAX_HOT:,.0f} m at ISA{pd.DT_HOT:+.0f} (density altitude {DA_RECOVERY_MAX:,.0f} m)")
    print(f"  A-29: v1's method (layer 1's {MTOW:.2f} kg, standard day, stowed turret) gives a {AIRBAG_H0_V1_METHOD*1000:.1f} mm bag; flown at "
          f"the converged {M:.2f} kg it peaks {AIRBAG_V1_AT_CONVERGED['n_peak']:.2f} g, rests at "
          f"{AIRBAG_V1_AT_CONVERGED['h_end']*1000:.0f} mm, and at the corners "
          + ", ".join(f"{c['n_peak']:.2f} g{' BOTTOMED' if c['bottomed'] else ''}" for _, c in AIRBAG_V1_CORNERS)
          + f" -> {'it FAILS R-REC-3' if AIRBAG_V1_BOTTOMS else 'it would pass'}; the adopted bag is "
          f"{AIRBAG_H0_ADOPTED*1000:.1f} mm ({(AIRBAG_H0_ADOPTED-AIRBAG_H0_V1_METHOD)*1000:+.1f} mm, "
          f"{bag_mass(AIRBAG_H0_ADOPTED)[0]-bag_mass(AIRBAG_H0_V1_METHOD)[0]:+.3f} kg)")
    print()
    print("  A-50 — THE TURRET DECISION, PRICED BOTH WAYS (isr's pod-depth check, this file's landings)")
    if HAVE_ISR:
        bl = isr.BLISTER
        print(f"  isr: no retract into pd's {pd.D_POD_EQ*1000:.0f} mm section (deficit {isr.RETRACT['deficit']*1000:.0f} mm); "
              f"one fits a {bl['D']*1000:.0f} mm turret-well blister (loft's section): +{bl['dswet']:.4f} m^2 wetted, "
              f"C_D.A {bl['dCDA']*1e4:+.1f} cm^2 through pd.drag_polar (whole-pod bound {bl['dCDA_whole']*1e4:+.1f}), "
              f"{M_BLISTER*1000:.0f} g of shell")
    else:
        print("  isr not loadable: the blister's drag and shell are not priced here (FALLBACK decision below)")
    mA = bag_mass(AIRBAG_H0_QUALIFY)[0]
    mB = bag_mass(AIRBAG_H0_RETRACT)[0]
    print(f"  {'':34s}{'(a) no retract':>18s}{'(b) retract+blister':>21s}{'(b)-(a)':>10s}")
    for lbl, a, b, f in (("bag height, mm", AIRBAG_H0_QUALIFY * 1000, AIRBAG_H0_RETRACT * 1000, ".0f"),
                         ("bag + blower/doors/straps, kg", mA, mB, ".3f"),
                         ("retract mech. / crush block, kg", NOSE_SKID_MASS, RETRACT_MASS, ".3f"),
                         ("blister shell (pod structure), kg", 0.0, M_BLISTER, ".3f"),
                         ("recovery row + blister, kg", M_OPT_A, M_OPT_B, ".3f"),
                         ("suspended mass, kg", M_TOTAL_REC_Q, M_TOTAL_REC_R + M_BLISTER, ".3f"),
                         ("C_D.A, cm^2 (vs pd's polar)", 0.0, DCDA_B * 1e4, ".1f"),
                         ("on station, h (pd mission)", T_ONSTATION_A, T_ONSTATION_B, ".3f"),
                         ("turret peak landing g", AIRBAG_QUALIFY["n_peak"], AIRBAG_RETRACT["n_peak"], ".2f")):
        print(f"  {lbl:34s}{format(a, f):>18s}{format(b, f):>21s}{format(b - a, '+' + f):>10s}")
    print(f"  (on station at pd.MTOW on pd's rows: {T_ONSTATION_BASE:.3f} h)")
    print(f"  LANDING RISK (a): the turret is below the belly by {TURRET_PROUD*1000:.0f} mm; at the bottom of the stroke the ball "
          f"is {BALL_CLEAR_STROKE_A*1000:.0f} mm clear at the worst corner; the relief flap reseals at "
          f"{VENT_FRAC*GIMBAL_G_LAND:.1f} W/A > the 1.0 W/A of rest,")
    print(f"     so the bag rests at {H_REST_A_MIN*1000:.0f} mm (gas cooled back to ambient, worst corner) with the ball "
          f"{BALL_CLEAR_REST_A*1000:.0f} mm off the ground (sized to >= {BALL_REST_CLEAR*1000:.0f} mm: the gas heated by the stroke "
          f"cools and the bag sags); it touches at {PITCH_BALL_A_DEG:.0f} deg nose-down about the bag's "
          f"forward edge ({BALL_LEVER*1000:.0f} mm aft of the ball). Worst-corner turret g {TURRET_G_LAND_A:.2f} vs "
          f"{GIMBAL_G_LAND:.0f} -> {'MET' if TURRET_G_LAND_A <= GIMBAL_G_LAND + 1e-6 else 'FAILED'}; the turret is QUALIFIED to "
          f"{GIMBAL_G_LAND:.0f} g x {SF_ULT} = {GIMBAL_G_LAND*SF_ULT:.0f} g on its mount, dewar live (R-ISR-5).")
    print(f"  LANDING RISK (b): {T_STOW:.0f} s of retract travel before touchdown, every landing; a retract that fails to stow "
          f"puts the ball onto a bag sized for a stowed one: it strikes the ground at "
          f"{V_BALL_STRIKE_B:.2f} m/s ({0.5*M_TOTAL_REC_R*V_BALL_STRIKE_B**2:.0f} J of the {0.5*M_TOTAL_REC_R*V_SINK**2:.0f} J left for the ball)"
          if V_BALL_STRIKE_B > 0 else
          f"  LANDING RISK (b): {T_STOW:.0f} s of retract travel; a failed stow still stops on the bag before the ball touches.")
    print(f"  bag failure, either option: {no_bag_landing(M, V_SINK):.0f} g on a {CRUSH_NOBAG*1000:.0f} mm belly crush — a write-off of "
          f"the turret in both (R-REC-7 is the only defence).")
    verdict = "(b) retract" if A50_TRADE_PREFERS_RETRACT else "(a) no retract"
    print(f"  THE TRADE favours {verdict}: (b) is {DM_A50_B_MINUS_A:+.3f} kg and {DT_A50_B_MINUS_A:+.3f} h against (a), and "
          f"{'adds' if V_BALL_STRIKE_B > 0 else 'does not add'} a stow-failure ball strike.")
    print(f"  ADOPTED: {'(b) retract' if TURRET_RETRACTS else '(a) NO RETRACT'} ({TURRET_RETRACTS_SRC}) -> "
          f"{'isr and rec AGREE' if A50_CONSISTENT else 'FINDING: the trade here does not support the adopted choice'}. "
          f"The bag grows {DH_BAG_A50*1000:+.0f} mm and {DM_BAG_A50:+.3f} kg for the proud ball; the "
          f"{RETRACT_MASS:.2f} kg retract is {'kept' if TURRET_RETRACTS else 'removed'}.")
    print()
    print("  THE PACK THROUGH THE RETENTION")
    n_land = AIRBAG_ADOPTED["n_peak"]
    F_pack_land = n_land * pd.PACK_MASS * G0
    P_crash = sd.SF_ULT * sd.N_CRASH_FWD * pd.PACK_MASS * G0
    print(f"  {pd.PACK_MASS:.2f} kg at the bag's {n_land:.2f} g: {F_pack_land/1000:.2f} kN limit down, "
          f"{F_pack_land*SF_ULT/1000:.2f} kN ultimate — vs layer 2's P_crash {P_crash/1000:.2f} kN ({sd.N_CRASH_FWD:.0f} g FORWARD)")
    print(f"  USAR.561 down case is {sd.N_CRASH_DOWN:.1f} g; the airbag landing is {n_land:.2f} g: "
          f"{'the LANDING, not the crash case, sizes the pack retention vertically' if n_land > sd.N_CRASH_DOWN else 'the crash case governs'} "
          f"(R-REC-6, lam)")
    n_nobag = no_bag_landing(M, V_SINK)
    print(f"  bag failure: {V_SINK:.1f} m/s onto a {CRUSH_NOBAG*1000:.0f} mm belly crush at eta {ETA_CRUSH:.2f} = {n_nobag:.0f} g; "
          f"the pack then loads its retention at {n_nobag*pd.PACK_MASS*G0/1000:.1f} kN — {n_nobag*pd.PACK_MASS*G0/P_crash:.1f}x P_crash.")
    print(f"  No structure closes that; the bag's reliability does (blower + ram scoop redundancy, R-REC-7).")


def descent_report():
    _hdr("5. WHERE IT LANDS — descent, drift, footprint, minimum deployment altitude")
    d_st = descend(M_TOTAL_REC, S_O, H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN)
    d_st_m = descend(M_TOTAL_REC, S_O, H_AGL_DESIGN, pd.FIELD_ELEV_MAX)
    print(f"  from station {H_AGL_DESIGN:,.0f} m AGL over the {pd.FIELD_ELEV_DESIGN:,.0f} m field: {d_st['t']/60:.1f} min "
          f"(sink {V_SINK_STATION:.2f} m/s at the top, {d_st['v_td']:.2f} at touchdown); over the "
          f"{pd.FIELD_ELEV_MAX:,.0f} m field {d_st_m['t']/60:.1f} min")
    print(f"  wind profile: V(h) = V10 (h/{WIND_H_REF:.0f})^{WIND_ALPHA:.3f} to {WIND_H_BL:,.0f} m, then linear to the "
          f"station-height wind (ASSUMED {WIND_TOP_RATIO:.1f} x V10, or a stated {WIND_UPPER_STATED:.0f} m/s)")
    print(f"  {'surface V10 m/s':16s}{'V at 3,200 m':>13s}{'drift km':>10s}{'footprint R km':>16s}{'| upper 15 m/s: drift km':>26s}{'R km':>7s}")
    x_ls = SCHEDULE["pls"]["x"]
    for V10 in WIND_SURFACE_CASES:
        f1 = footprint(M_TOTAL_REC, S_O, H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V10, x_ls=x_ls)
        f2 = footprint(M_TOTAL_REC, S_O, H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, V10, V_top=WIND_UPPER_STATED, x_ls=x_ls)
        print(f"  {V10:16.1f}{wind_profile(H_AGL_DESIGN, V10):13.1f}{f1['drift']/1000:10.2f}{f1['R']/1000:16.2f}"
              f"{f2['drift']/1000:26.2f}{f2['R']/1000:7.2f}")
    print(f"  an emergency recovery from station is a {footprint(M_TOTAL_REC, S_O, H_AGL_DESIGN, pd.FIELD_ELEV_DESIGN, WIND_SURFACE_CASES[-1], x_ls=x_ls)['R']/1000:.1f} km "
          f"footprint at {WIND_SURFACE_CASES[-1]:.0f} m/s surface wind: the nominal recovery is NOT from station.")
    print()
    print("  MINIMUM SAFE DEPLOYMENT ALTITUDE (integrated, this file's schedule)")
    for lbl, fl in ((f"V_D upset, {GAMMA_UPSET_DEG:.0f} deg dive, {T_DETECT:.1f} s detection", FLY_VD),
                    ("level cruise at V_C, commanded", FLY_VC), ("level at 1.1 V_S1, commanded", FLY_VS)):
        print(f"  {lbl:48s} line stretch {max(0.0, fl['pls']['h_loss']):5.0f} m + opening {fl['run']['h_loss']:5.0f} m = "
              f"{fl['h_loss_total']:5.0f} m in {fl['t_total']:.1f} s")
    print(f"  with {H_DEPLOY_MARGIN_FRAC:.0%} + {H_DEPLOY_MARGIN_ABS:.0f} m margin: H_MIN from a V_D upset {H_MIN_UPSET:.0f} m AGL, "
          f"from level cruise {H_MIN_CRUISE:.0f} m AGL")
    print(f"  this is the authority: layer 2 deleted its 2 s + 3 s + 40 m placeholder in re-baseline 2 (A-30); `fcs` "
          f"arms deployment on H_MIN_UPSET and `ops` draws its hazard areas from it")
    print(f"  NOMINAL RECOVERY: glide down (layer 1's 4 m/s descent), deploy level at V_C at {H_DEPLOY_NOM:.0f} m AGL over the site")
    for V10 in (0.0, 3.0, 5.0, 8.0):
        f = footprint(M_TOTAL_REC, S_O, H_DEPLOY_NOM, pd.FIELD_ELEV_DESIGN, V10, x_ls=FLY_VC["pls"]["x"])
        print(f"    surface {V10:4.1f} m/s: {f['t']:5.1f} s under canopy, drift {f['drift']:5.0f} m, footprint R {f['R']:5.0f} m, "
              f"touchdown {f['v_td']:.2f} m/s down + {wind_profile(2.0, V10):.1f} m/s across")
    v_lim = V_LAND_WIND_LIMIT_RULE * V_SINK
    print(f"  R-REC-8  landing wind limit: touchdown horizontal speed <= {V_LAND_WIND_LIMIT_RULE:.0f} x sink -> surface wind "
          f"<= {v_lim:.1f} m/s at {WIND_H_REF:.0f} m for a bag-first landing; above it the aircraft tumbles onto the wing")
    print(f"           and the canopy release at touchdown (RELEASE_MASS row) is the item that stops it being dragged.")
    print(f"  R-REC-9  the upset trigger: the autopilot shall command deployment within {T_DETECT:.1f} s of an unrecovered")
    print(f"           departure and never below {H_MIN_UPSET:.0f} m AGL; below that a V_D upset is not recoverable by parachute.")


def mass_report():
    _hdr("6. RECOVERY MASS, STATIONS, THE DELTA AGAINST LAYER 1 AND THE CG (R-SD-REC-MASS)")
    print(f"  {'item':70s}{'kg':>8s}")
    for name, m in REC["items"]:
        print(f"  {name:70s}{m:8.3f}")
    print(f"  {'RECOVERY SYSTEM, ADOPTED (' + ('retract' if TURRET_RETRACTS else 'no retract, turret qualified') + ')':70s}{M_REC:8.3f}")
    print(f"  {'   (other option: ' + ('no retract' if TURRET_RETRACTS else 'retract, + ' + format(M_BLISTER, '.3f') + ' kg blister in the pod') + ')':70s}"
          f"{(M_REC_QUALIFY if TURRET_RETRACTS else M_REC_RETRACT):8.3f}")
    print(f"  layer 1's row '{REC_ROW_NAME}' = REC_FRAC {pd.REC_FRAC:.3f} x {pd._SIZED['m']:.2f} kg = "
          f"{REC_ROW_L1_MASS:.3f} kg at x {REC_ROW_L1_X:.3f}")
    print(f"  DELTA {DELTA_REC:+.3f} kg ({DELTA_REC/REC_ROW_L1_MASS:+.1%}); layer 2's estimate was "
          f"{_sd_rec_mass():.2f} kg ({M_REC-_sd_rec_mass():+.2f} against it)")
    print(f"  the parachute alone is {REC['m_para']:.3f} kg = {REC['m_para']/M_TOTAL_REC:.1%} of the suspended mass; "
          f"canopy cloth {REC['m_cloth']:.3f} kg = {REC['m_cloth']/S_O*1000:.0f} g/m^2 of S_o "
          f"(layer 2's recovery_report assumes 60 g/m^2 all-in)")
    print()
    rows = mass_rows_with_rec()
    m2, x2, z2 = pd.statement(rows)
    m1, x1, z1 = pd.statement()
    print(f"  stations: parachute assembly at x {REC_ROW_L1_X:.3f} (the dorsal bay, z {REC_ROW_L1_Z:+.2f}), airbag at x {X_BAG:.3f} "
          f"(belly, z {Z_BAG:+.3f}), {'retract' if TURRET_RETRACTS else 'turret crush block'} at x {pd.X_GIMBAL:.2f}")
    print(f"  CG through pd.statement(): layer 1 {x1:.4f} m ({pd.cg_frac(x1):.2%} MAC) -> with this system "
          f"{x2:.4f} m ({pd.cg_frac(x2):.2%} MAC), {(x2-x1)*1000:+.1f} mm, MTOW {m1:.3f} -> {m2:.3f} kg")
    x_np = pd.neutral_point()[0]
    print(f"  CG envelope over the six fits, with this system:")
    lo, hi = 1.0, -1.0
    for name, kw in _fit_cases():
        mm, xx, zz = pd.statement(mass_rows_with_rec(**kw))
        f = pd.cg_frac(xx)
        lo, hi = min(lo, f), max(hi, f)
        print(f"    {name:52s}{mm:7.2f} kg  {f:6.2%} MAC  SM {x_np-f:6.2%}")
    print(f"  envelope {lo:.2%}..{hi:.2%} (layer 1: {CG_FWD_L1:.2%}..{CG_AFT_L1:.2%}); static margin aft {x_np-hi:.2%} "
          f"vs gate {pd.SM_GATE:.0%} -> {'MET' if x_np-hi >= pd.SM_GATE else 'FAILED: the pack station must move'}")
    print(f"  the mass module composes the layer-3 rows; this file's row is {M_REC:.3f} kg and the MTOW it implies, "
          f"all else layer 1, is {MTOW+DELTA_REC:.3f} kg")
    print(f"  A-50 MASS DELTAS against layer 1 (for `mass`): recovery row '{REC_ROW_NAME}' {REC_ROW_L1_MASS:.3f} -> {M_REC:.3f} kg "
          f"({DELTA_REC:+.3f}; of it {M_REC_QUALIFY - M_REC_RETRACT:+.3f} kg is dropping the retract for the taller bag + crush block"
          f"{'' if not TURRET_RETRACTS else ' — n/a, retract adopted'}); gimbal row {GIMBAL_ROW_L1:.4f} kg: {DM_GIMBAL_ROW_A50:+.3f} kg "
          f"(the turret is unchanged; qualification is a test); pod structure {DM_POD_ROW_A50:+.3f} kg.")


def _sd_rec_mass():
    S_c = sd.canopy_area()
    st = sd.airbag_stroke()
    return 0.06 * S_c + 0.45 + 0.35 * st * 2


def _fit_cases():
    return [("full set: cooled gimbal, Starlink, masts, dome", dict()),
            ("salvage EO gimbal, Starlink, masts, dome", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS)),
            ("full set, masts removed (workshop swap)", dict(masts=False)),
            ("salvage gimbal, masts removed", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, masts=False)),
            ("full set, no Starlink (LOS-only sortie)", dict(starlink=False)),
            ("salvage gimbal, no Starlink, masts removed",
             dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, starlink=False, masts=False))]


def mass_rows_with_rec(retract=None, **kw):
    """Layer 1's weight statement with its recovery row replaced by this
    file's items at their stations (retract=None: the adopted option)."""
    retract = TURRET_RETRACTS if retract is None else retract
    rec = REC_R if retract else REC_Q
    rows = [r for r in pd.mass_items(**kw) if r[0] != REC_ROW_NAME]
    m_bag = rec["m_bag"]
    m_mech = RETRACT_MASS if retract else NOSE_SKID_MASS
    m_para = rec["m"] - m_bag - m_mech
    rows.append(("recovery: parachute assembly, bay (rec)", m_para, REC_ROW_L1_X, REC_ROW_L1_Z, "rec, computed"))
    rows.append(("recovery: airbag, blower, doors (rec)", m_bag, X_BAG, Z_BAG, "rec, computed"))
    rows.append((("recovery: turret retract (rec)" if retract else "recovery: nose crush block (rec)"),
                 m_mech, pd.X_GIMBAL, pd.Z_GIMBAL, "rec, ASSUMED"))
    return rows


# ─────────────────────────────────────── RE-BASELINE 2 CONVERGENCE
CONV_TOL_FRAC = 0.02      # a figure within 2 % of layer 1's snapshot is converged — a
#                           decision: below the mass module's rounding of a row, and
#                           well below the recovery row's own uncertainty
PD_ROW_MTOW_BASIS = pd.REC_FRAC * MTOW    # kg, REC_FRAC on the frozen MTOW (the brief's comparison)
ROW_BASIS_GAP = REC_ROW_L1_MASS - PD_ROW_MTOW_BASIS   # kg: pd's row multiplies by _SIZED['m'], not MTOW


def convergence_rows():
    """(quantity, this file, layer 1-2 snapshot, unit, delta, relative, inside
    CONV_TOL_FRAC, note) for every number this file owns that layer 1 now
    carries as a snapshot."""
    frac = M_REC / M_TOTAL_REC
    rows = [
        ("recovery system mass vs pd's row", M_REC, REC_ROW_L1_MASS, "kg",
         f"REC_FRAC x pd._SIZED['m'] {pd._SIZED['m']:.2f} kg"),
        ("recovery system mass vs REC_FRAC x pd.MTOW", M_REC, PD_ROW_MTOW_BASIS, "kg",
         f"REC_FRAC x {MTOW:.2f} kg"),
        ("recovery fraction of the suspended mass", frac, pd.REC_FRAC, "-", "pd.REC_FRAC (v1, re-converged by mass)"),
        ("suspended mass", M_TOTAL_REC, MTOW, "kg", "pd.MTOW"),
        ("canopy S_o", S_O, sd.canopy_area(), "m^2", "sd.canopy_area() at pd.MTOW"),
    ]
    out = []
    for q, a, b, u, note in rows:
        d = a - b
        rel = d / b
        out.append((q, a, b, u, d, rel, abs(rel) <= CONV_TOL_FRAC, note))
    return out


CONVERGENCE = convergence_rows()
CONVERGED_ALL = all(r[6] for r in CONVERGENCE)


def convergence_report():
    _hdr("RE-BASELINE 2 CONVERGENCE — this file's numbers vs the snapshot layer 1 now carries")
    print(f"  tolerance: {CONV_TOL_FRAC:.0%} of the snapshot (CONV_TOL_FRAC, a decision); outer loop "
          f"{'converged' if OUTER_CONVERGED else 'NOT CONVERGED'} in {_OUTER} passes (airbag -> parachute -> schedule)")
    print(f"  {'quantity':46s}{'rec':>10s}{'snapshot':>10s}{'delta':>10s}{'rel':>8s}  verdict")
    for q, a, b, u, d, rel, inside, note in CONVERGENCE:
        fmt = ".4f" if u == "-" else ".3f"
        print(f"  {q:46s}{format(a, fmt):>10s}{format(b, fmt):>10s}{format(d, '+' + fmt):>10s}{rel:+8.2%}  "
              f"{'CONVERGED' if inside else 'OUTSIDE TOLERANCE'}  [{u}; {note}]")
    print(f"  airbag height (A-29): {AIRBAG_H0_ADOPTED*1000:.1f} mm (adopted) at the converged mass and R-REC-3's corners vs "
          f"{AIRBAG_H0_V1_METHOD*1000:.1f} mm by v1's method on this aircraft ({(AIRBAG_H0_ADOPTED-AIRBAG_H0_V1_METHOD)*1000:+.1f} mm); "
          f"v1's bag {'FAILS' if AIRBAG_V1_BOTTOMS else 'passes'} R-REC-3 at the converged mass -> A-29 "
          f"{'CLOSED by sizing at the converged mass and corners' if all(_bag_ok(c, GIMBAL_G_LAND, PROUD_LAND) for _, c in AIRBAG_CORNERS) and _bag_ok(AIRBAG_ADOPTED, GIMBAL_G_LAND, PROUD_LAND) else 'OPEN'}")
    print(f"  turret retract (A-50): TURRET_RETRACTS = {TURRET_RETRACTS} ({TURRET_RETRACTS_SRC}); the bag is sized on it "
          f"({AIRBAG_H0_ADOPTED*1000:.0f} mm, {PROUD_LAND*1000:.0f} mm proud) -> "
          f"{'CLOSED: isr and rec agree' if A50_CONSISTENT and HAVE_ISR else 'OPEN'}")
    print(f"  deployment floor (A-30): layer 2's placeholder is deleted; H_MIN_UPSET {H_MIN_UPSET:.0f} m AGL is the only "
          f"published figure -> A-30 CLOSED")
    print(f"  recovery bay (A-31): {A31_STATUS} — {BAY['V_hand']*1000:.1f} L hand-packed vs {BAY['vol_drawn']*1000:.1f} L drawn, "
          f"{BAY['vol_bound']*1000:.1f} L upper bound behind the TE")
    print(f"  recovery mass (A-15): {'CONVERGED' if CONVERGENCE[0][6] else 'NOT converged'} — layer 1's row is "
          f"{CONVERGENCE[0][4]:+.3f} kg from this file's {M_REC:.3f} kg")
    print(f"  VERDICT: {'every owned figure is inside tolerance of the snapshot' if CONVERGED_ALL else 'at least one owned figure is OUTSIDE tolerance: it is a finding for mass'}")


def upstream_report():
    _hdr("UPSTREAM FINDING — figures layers 1-2 publish that this file contradicts")
    frac = M_REC / M_TOTAL_REC
    if abs(frac / pd.REC_FRAC - 1) <= CONV_TOL_FRAC:
        print(f"  fischer26e_pd.py  REC_FRAC = {pd.REC_FRAC:.4f}: converged ({frac:.4f} here, {frac/pd.REC_FRAC-1:+.2%}); "
              f"no correction.")
    else:
        print(f"  fischer26e_pd.py  REC_FRAC = {pd.REC_FRAC:.4f}: the converged system is {M_REC:.3f} kg on {M_TOTAL_REC:.2f} kg = "
              f"{frac:.4f} ({frac/pd.REC_FRAC:.2f}x). Corrected fraction {frac:.4f}; the row is {DELTA_REC:+.3f} kg.")
    if abs(ROW_BASIS_GAP) > 1e-6:
        print(f"  fischer26e_pd.py  mass_items(): the recovery row is REC_FRAC x pd._SIZED['m'] ({pd._SIZED['m']:.3f} kg), not x "
              f"the frozen MTOW ({MTOW:.3f} kg): {REC_ROW_L1_MASS:.3f} vs {PD_ROW_MTOW_BASIS:.3f} kg ({ROW_BASIS_GAP:+.3f}). "
              f"Corrected: this file's {M_REC:.3f} kg.")
    print(f"  fischer26e_pd.py  X_REC / X_DOME: the dorsal bay they bound is {BAY['vol_drawn']*1000:.1f} L against "
          f"{BAY['V_hand']*1000:.1f} L packed (A-31 {A31_STATUS}); the bay is "
          f"{prop_and_tail_clearance(V_D)['dx_prop']*1000:.0f} mm ahead of the pusher disc and the prop must be stopped "
          f"before launch (R-REC-4).")
    print(f"  fischer26e_sd.py  recovery_report() m_rec {_sd_rec_mass():.2f} kg: {M_REC:.3f} kg here; the 60 g/m^2 all-in canopy is "
          f"{(REC['m_para'])/S_O*1000:.0f} g/m^2 of S_o once lines, reefing, pilot and bag are built.")
    print(f"  fischer26e_sd.py  AIRBAG_ETA {AIRBAG_ETA_L2:.2f} and airbag_stroke() {sd.airbag_stroke()*1000:.0f} mm: the relief-flap bag "
          f"gives eta {AIRBAG_ADOPTED['eta']:.2f} on a {AIRBAG_ADOPTED['stroke']*1000:.0f} mm stroke (adopted bag); a fixed orifice gives "
          f"{AIRBAG_ORIFICE['eta']:.2f} and does not close. The figure is right only for a regulated vent.")
    n_land = AIRBAG_ADOPTED["n_peak"]
    print(f"  fischer26e_sd.py  joint_report() 4c: the pack retention's vertical case is "
          + (f"the landing at {n_land:.2f} g, above USAR.561's {sd.N_CRASH_DOWN:.1f} g down"
             if n_land > sd.N_CRASH_DOWN else f"USAR.561's {sd.N_CRASH_DOWN:.1f} g (the landing is {n_land:.2f} g)")
          + f"; the forward {sd.N_CRASH_FWD:.0f} g case stands.")
    print(f"  the suspended mass {M_TOTAL_REC:.3f} kg differs from pd.MTOW {MTOW:.3f} by {M_TOTAL_REC-MTOW:+.3f} kg: every EAS in "
          f"this file is at pd.MTOW's wing loading and moves {math.sqrt(M_TOTAL_REC/MTOW)-1:+.2%} with it.")


def requirements_report():
    _hdr("7. REQUIREMENTS THIS FILE ISSUES, AND WHAT IT CLOSES")
    for r in (
        f"R-SD-REEF       CLOSED by design: {N_STAGES} stages, {N_CUTTERS} cutters, stage 1 at {STAGES[0]/(CD_CANOPY*S_O):.1%} of the drag area; "
        f"every stage <= {N_LIMIT_POS:.2f} g on the bound at the speed reached. OPEN on test: R-REC-1.",
        f"R-SD-REC-MASS   CLOSED: {M_REC:.3f} kg, {DELTA_REC:+.3f} kg against layer 1's {REC_ROW_L1_MASS:.3f} kg row. `mass` composes it.",
        (f"R-SD-GIMBAL-LAND CLOSED by decision (A-50, isr.TURRET_RETRACTS): retract ({RETRACT_MASS:.2f} kg mechanism, "
         f"{(TURRET_PROUD+0.02)*1000:.0f} mm travel) into isr's blister; " if TURRET_RETRACTS else
         f"R-SD-GIMBAL-LAND CLOSED by decision (A-50, isr.TURRET_RETRACTS): NO retract; the {AIRBAG_H0_ADOPTED*1000:.0f} mm bag holds "
         f"the {TURRET_PROUD*1000:.0f} mm-proud ball {BALL_CLEAR_STROKE_A*1000:.0f} mm clear at the bottom of the stroke and "
         f"{BALL_CLEAR_REST_A*1000:.0f} mm at rest (worst corner); the turret is qualified (R-ISR-5); ")
        + f"the bag holds {TURRET_G_LAND_A if not TURRET_RETRACTS else AIRBAG_ADOPTED['n_peak']:.2f} g at {V_SINK:.1f} m/s.",
        f"R-REC-1  drop test for the cross canopy's reefed drag-area law: stage-1 peak <= {F_PEAK_LIMIT/1000:.2f} kN at {V_D:.1f} m/s EAS, "
        f"stage areas within 15% of design.",
        f"R-REC-2  the gimbal's shock rating (R-PD-GIMBAL-G) is still quote-only; the bag is designed to {GIMBAL_G_LAND:.0f} g and the "
        f"mount to {GIMBAL_G_LAND*SF_ULT:.0f} g; a rating below {AIRBAG_ADOPTED['n_peak']:.1f} g re-opens the bag height.",
        f"R-REC-3  airbag drop test: {M_TOTAL_REC:.1f} kg at {V_SINK:.1f} m/s on the {BAG_W:.2f} x {BAG_L:.2f} x {AIRBAG_H0_ADOPTED*1000:.0f} mm bag"
        f"{' with the turret deployed' if not TURRET_RETRACTS else ''}; "
        f"ACCEPTANCE: peak <= {GIMBAL_G_LAND:.0f} g at the turret mount, bag height at the bottom of the stroke >= "
        f"{(BAG_RESIDUAL + PROUD_LAND)*1000:.0f} mm (the ball clear), the flap reseals and "
        f"{'the ball stays >= ' + format(BALL_REST_CLEAR*1000, '.0f') + ' mm clear at rest (cooled), ' if not TURRET_RETRACTS else ''}no bottoming, at "
        f"{pd.T_AMB_MIN:+.0f} and {pd.T_AMB_MAX:+.0f} C and at the {pd.FIELD_ELEV_MAX:,.0f} m field's sink and pressure on a standard and an "
        f"ISA{pd.DT_HOT:+.0f} day (the bag is sized to all four).",
        f"R-REC-4  deployment sequence: motor braked, prop folded and CONFIRMED (rpm = 0) before the pilot chute launches; the whole "
        f"sequence <= {T_SEQ:.1f} s; a pilot chute into a turning pusher prop is unrecoverable ({prop_and_tail_clearance(V_D)['w_prop']:.0f} m/s would be needed).",
        f"R-REC-5  the dorsal bay: {BAY['V_hand']*1000:.1f} L hand-packed / {BAY['V_press']*1000:.1f} L pressure-packed vs {BAY['vol_drawn']*1000:.1f} L drawn; "
        f"`loft` gives the bay the full pod section for >= {BAY['L_press']*1000:.0f} mm behind the root TE (centroid x "
        f"{X_BAY_CENTROID_PRESS:.3f} vs pd.X_REC {pd.X_REC:.3f}) and the canopy is pressure-packed to {PACK_DENSITY_PRESS:.0f} kg/m^3; "
        f"hand-packed it needs {BAY['L_hand']*1000:.0f} mm of the {POD_AFT_L*1000:.0f} mm there is (A-31 {A31_STATUS}).",
        f"R-REC-6  pack retention vertical case = the landing, {AIRBAG_ADOPTED['n_peak']:.2f} g x {SF_ULT} on {pd.PACK_MASS:.2f} kg = "
        f"{AIRBAG_ADOPTED['n_peak']*SF_ULT*pd.PACK_MASS*G0/1000:.2f} kN down, in addition to layer 2's {sd.N_CRASH_FWD:.0f} g forward. `lam`.",
        f"R-REC-7  bag inflation redundancy: blower + ram-air scoop; a no-bag landing is {no_bag_landing(M_TOTAL_REC, V_SINK):.0f} g and is a write-off of the pod.",
        f"R-REC-8  landing wind limit {V_LAND_WIND_LIMIT_RULE*V_SINK:.1f} m/s at {WIND_H_REF:.0f} m for a bag-first landing; canopy release at touchdown mandatory above it.",
        f"R-REC-9  upset deployment floor {H_MIN_UPSET:.0f} m AGL; nominal deployment {H_DEPLOY_NOM:.0f} m AGL, level, at V_C.",
        f"R-REC-10 the bridle path over the h-tail and between the fins is clear in the deployment test (R-REC-1's drop), at the "
        f"{HANG_NOSE_UP_DEG:.0f} deg hang and at line stretch.",
        f"R-REC-11 recovery envelope: the adopted bag holds {GIMBAL_G_LAND:.0f} g without bottoming at fields up to "
        f"{H_RECOVERY_MAX_ISA:,.0f} m (standard day) and {H_RECOVERY_MAX_HOT:,.0f} m at ISA{pd.DT_HOT:+.0f} (DA {DA_RECOVERY_MAX:,.0f} m); "
        f"`ops` holds recovery fields inside it (the hot-high corner, {V_SINK_HOT_HIGH:.2f} m/s sink, is in the sizing set).",
    ):
        print(f"  {r}")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    ok(abs(sum(r[1] for r in pd.MASS_ITEMS) - MTOW) < 1e-9, "MTOW is the sum of layer 1's rows")
    # canopy
    ok(abs(canopy_area(2 * MTOW) - 2 * canopy_area(MTOW)) < 1e-9, "canopy area linear in mass")
    ok(canopy_area(0.0) == 0.0, "zero mass -> zero canopy")
    ok(abs(canopy_area(MTOW) - sd.canopy_area()) < 1e-9, "at MTOW this file reproduces layer 2's canopy area")
    g = cross_geometry(S_O)
    ok(abs(2 * g["L"] * g["W"] - g["W"] ** 2 - S_O) < 1e-9, "cross geometry closes on S_o")
    ok(abs(math.pi * g["D_o"] ** 2 / 4 - S_O) < 1e-9, "D_o definition")
    v_no = sink_speed(M_TOTAL_REC, S_O, RHO_LAND_MTN, with_airframe=False)
    ok(abs(v_no - V_SINK) < 1e-9, "sizing sink reproduced without the airframe drag")
    ok(V_SINK_MTN < V_SINK, "airframe drag lowers the sink")
    ok(V_SINK_STATION > V_SINK_MTN > V_SINK_DESIGN_FIELD > V_SINK_SL, "sink falls with density")
    # opening
    ok(q_of(0.0) == 0.0, "zero speed -> zero q")
    st = SCHEDULE["run"]["stages"]
    ok(all(s["n_peak"] <= s["bound_vmax"] + 1e-9 for s in st),
       "finite-mass peak below the infinite-mass bound at the max fill speed, every stage")
    ok(all(s["bound_vmax"] <= N_LIMIT_POS * (1 + 1e-3) for s in st), "every stage designed to the limit factor on the bound")
    ok(st[-1]["A"] >= CD_CANOPY * S_O - 1e-9 and all(s["reefed"] for s in st[:-1]), "last stage full, others reefed")
    ok(all(st[i]["A"] < st[i + 1]["A"] for i in range(len(st) - 1)), "stage areas increase")
    ok(all(st[i]["v_term"] > st[i + 1]["v_term"] for i in range(len(st) - 1)), "stage terminals decrease")
    full_peak = q_of(SCHEDULE["pls"]["v"]) * CD_CANOPY * S_O * CX_OPEN / (M_TOTAL_REC * G0)
    ok(max(s["n_peak"] for s in st) < full_peak, "reefed peak below the full-open peak")
    ok(len(DELAYS) == N_STAGES - 1 and N_CUTTERS == CUTTERS_PER_EVENT * len(DELAYS), "cutter count")
    ok(all(d > 0 and abs(d / CUTTER_STEP - round(d / CUTTER_STEP)) < 1e-9 for d in DELAYS), "delays on the cutter step")
    ok(SCHEDULE["pls"]["v"] > V_D, "the diving aircraft is faster than V_D at line stretch (the finding)")
    ok(FLY_VS["pls"]["v"] < FLY_VC["pls"]["v"] < FLY_VD["pls"]["v"], "line-stretch speeds ordered")
    ok(max(s["n_peak"] for s in FLY_VS["run"]["stages"]) < max(s["n_peak"] for s in FLY_VD["run"]["stages"]),
       "a slow deployment is milder")
    rr = reefing_ratios(STAGES, S_O)
    ok(abs(rr[-1]["d_ratio"] - 1.0) < 1e-9 and all(0 < r["d_ratio"] < 1 for r in rr[:-1]), "reefing ratios in (0,1)")
    # hang
    m_, x_cg, z_cg = pd.statement()
    h0 = hang_geometry(x_cg, z_cg, 0.0)
    ok(abs(h0["share_fwd"] + h0["share_aft"] - 1.0) > -1 and h0["T_fwd"] > 0 and h0["T_aft"] > 0, "both legs in tension")
    ok(abs(h0["T_fwd"] * (h0["conf"][0] - X_FIT_FWD) / h0["L_fwd"]
           + h0["T_aft"] * (h0["conf"][0] - X_FIT_AFT) / h0["L_aft"]) < 1e-6, "horizontal equilibrium at level hang")
    hz = hang_geometry(x_cg, z_cg, HANG_NOSE_UP_DEG)
    ok(abs(hz["T_fwd"] * (hz["conf"][0] - X_FIT_FWD) / hz["L_fwd"] + hz["T_aft"] * (hz["conf"][0] - X_FIT_AFT) / hz["L_aft"]
           - MTOW * G0 * (-math.sin(math.radians(HANG_NOSE_UP_DEG)))) < 1e-6, "x-equilibrium at the hang angle")
    ok(abs(RISER_LEN + max(hz["L_fwd"], hz["L_aft"]) - BRIDLE_RISER_LEN) < 0.3, "BRIDLE_RISER_LEN consistent with the hang")
    # airbag
    r0 = airbag_impact(M_TOTAL_REC, 0.0, AIRBAG_H0_ADOPTED, AIRBAG_ADOPTED["A_v"], AIRBAG_ADOPTED["p_vent"])
    ok(r0["n_peak"] < 2.0 and r0["stroke"] < 0.05 * AIRBAG_ADOPTED["stroke"],
       "zero velocity -> the bag settles (an undamped overshoot below 2 g) on a few mm")
    ok(P_PREFILL * A_BAG < M_TOTAL_REC * G0, "the pre-fill cannot hold the aircraft (it settles), by design")
    ok(AIRBAG_RETRACT["n_peak"] <= GIMBAL_G_LAND + 1e-6 and not AIRBAG_RETRACT["bottomed"], "retract bag meets the g")
    ok(AIRBAG_QUALIFY["n_peak"] <= GIMBAL_G_LAND + 1e-6 and not AIRBAG_QUALIFY["bottomed"], "qualify bag meets the g")
    ok(AIRBAG_H0_QUALIFY > AIRBAG_H0_RETRACT, "the proud turret needs a taller bag")
    ok(0.3 < AIRBAG_RETRACT["eta"] <= 1.0, "stroke efficiency physical")
    r_fast = airbag_impact(M_TOTAL_REC, 1.5 * V_SINK, AIRBAG_H0_RETRACT, AIRBAG_RETRACT["A_v"], AIRBAG_RETRACT["p_vent"])
    ok(r_fast["n_peak"] > AIRBAG_RETRACT["n_peak"], "a faster landing is harder")
    ok(no_bag_landing(M_TOTAL_REC, V_SINK) > GIMBAL_G_LAND, "the no-bag landing exceeds the turret limit")
    ok(all(_bag_ok(c, GIMBAL_G_LAND, PROUD_LAND) for _, c in AIRBAG_CORNERS), "the adopted bag meets R-REC-3 at every corner")
    ok(AIRBAG_H0_ADOPTED >= AIRBAG_H0_NO_HOT_HIGH >= AIRBAG_H0_V1_METHOD - 1e-9 and DM_BAG_HOT_HIGH >= 0,
       "a larger acceptance set never needs a smaller bag")
    ok(bag_holds_at(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0] and H_RECOVERY_MAX_HOT < H_RECOVERY_MAX_ISA,
       "recovery envelope contains the hot-high corner and shrinks on a hot day")
    ok(abs(AIRBAG_ADOPTED["p_des"] / (GIMBAL_G_LAND * M_TOTAL_REC * G0 / A_BAG) - 1) < 1e-6,
       "the bag was sized at the converged suspended mass")
    # A-50: the turret decision
    ok(isinstance(TURRET_RETRACTS, bool) and (not HAVE_ISR or TURRET_RETRACTS == isr.TURRET_RETRACTS),
       "rec's turret choice IS isr's")
    ok(abs(AIRBAG_H0_ADOPTED - (AIRBAG_H0_RETRACT if TURRET_RETRACTS else AIRBAG_H0_QUALIFY)) < 1e-12
       and abs(PROUD_LAND - (0.0 if TURRET_RETRACTS else TURRET_PROUD)) < 1e-12, "the adopted bag is the one sized on that choice")
    ok(abs(M_REC - (M_REC_RETRACT if TURRET_RETRACTS else M_REC_QUALIFY)) < 1e-9, "the adopted row is that option's")
    ok(any(n.startswith("turret retract") for n, _ in REC["items"]) == TURRET_RETRACTS,
       "the retract mechanism is in the row exactly when a retract is adopted")
    ok(abs(REC["m_para"] + REC["m_bag"] + M_TURRET_STATION - M_REC) < 1e-9,
       "the adopted row splits into parachute + bag + M_TURRET_STATION")
    ok(TURRET_RETRACTS or (BALL_CLEAR_STROKE_A >= BAG_RESIDUAL - 1e-9 and BALL_CLEAR_REST_A >= BALL_REST_CLEAR - 1e-9
                           and TURRET_G_LAND_A <= GIMBAL_G_LAND + 1e-6),
       "no retract: the ball is clear at the bottom of the stroke and at rest, within the turret's g")
    ok(A50_CONSISTENT or not HAVE_ISR, "the trade supports the adopted turret choice")
    rA = REST_A[0][2]
    ok(rest_height(rA, M_TOTAL_REC_Q, model="orifice", p_vent=AIRBAG_QUALIFY["p_vent"]) == BAG_RESIDUAL and REST_A[0][1] > BAG_RESIDUAL,
       "a resealing flap holds the aircraft above the residual at rest; an orifice empties to it")
    # the bay (A-31)
    ok(abs(POD_AFT_L - pd.POD_AFT_OF_TE) < 1e-9, "pod behind the TE is layer 1's POD_AFT_OF_TE")
    ok(abs(BAY["vol_bound"] - POD_AFT_L * BAY["A_full"]) < 1e-12 and BAY["vol_drawn"] < BAY["vol_bound"],
       "bay volumes: the drawn bay is inside the upper bound")
    ok(BAY["L_press"] < BAY["L_hand"] and abs(BAY["L_hand"] * PACK_DENSITY - BAY["L_press"] * PACK_DENSITY_PRESS) < 1e-9,
       "bay length inversely proportional to packing density")
    # convergence
    ok(OUTER_CONVERGED, "outer airbag/parachute/schedule loop converged")
    ok(all(abs(r[4] - (r[1] - r[2])) < 1e-12 and abs(r[5] - r[4] / r[2]) < 1e-12 for r in CONVERGENCE),
       "convergence deltas are computed, not typed")
    # descent and drift
    d1 = descend(M_TOTAL_REC, S_O, 500.0, pd.FIELD_ELEV_DESIGN, 5.0, V_top=5.0)
    d0 = descend(M_TOTAL_REC, S_O, 500.0, pd.FIELD_ELEV_DESIGN, 0.0)
    ok(d0["drift"] == 0.0, "no wind -> no drift")
    # uniform wind: drift proportional to descent time
    d_uni = descend(M_TOTAL_REC, S_O, 500.0, pd.FIELD_ELEV_DESIGN, 5.0, V_top=5.0)
    ok(d_uni["drift"] > 0, "drift positive in wind")
    dA = descend(M_TOTAL_REC, S_O, 1000.0, pd.FIELD_ELEV_DESIGN, 5.0, V_top=5.0)
    # above WIND_H_BL the profile is uniform at V_top when V_top == V_bl only; use a scaling test on time instead:
    ok(abs(dA["t"] / d_uni["t"] - dA["drift"] / d_uni["drift"]) < 0.10 or dA["drift"] > d_uni["drift"],
       "drift grows with descent time")
    ok(descend(2 * M_TOTAL_REC, S_O, 500.0, pd.FIELD_ELEV_DESIGN)["t"] < d0["t"], "a heavier load descends faster")
    ok(wind_profile(WIND_H_REF, 5.0) == 5.0 and wind_profile(0.0, 5.0) == 0.0, "wind profile anchors")
    ok(H_MIN_UPSET > H_MIN_CRUISE, "the upset needs more height than level cruise")
    ok(H_DEPLOY_NOM >= H_MIN_CRUISE, "nominal deployment above the cruise minimum")
    # fixed point
    r = recovery_mass(M_TOTAL_REC)
    ok(abs(M_AIRFRAME_LESS_REC + r["m"] - M_TOTAL_REC) < 1e-6, "the mass fixed point reproduces itself")
    ok(abs(sum(v for _, v in REC["items"]) - M_REC) < 1e-9, "the recovery mass is the sum of its items")
    ok(all(v > 0 for _, v in REC["items"]), "every recovery item positive")
    ok(recovery_mass(2 * M_TOTAL_REC)["m"] > M_REC, "more mass -> more recovery system")
    m2, x2, z2 = pd.statement(mass_rows_with_rec())
    ok(abs(m2 - (MTOW + DELTA_REC)) < 1e-9, "the statement with this system carries the delta exactly")
    ok(REC["web_riser"][3] and REC["cord"][3] and REC["web_bridle"][3], "every textile member found in the catalogue")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("ARM_RATIO 0.30, DP_DO 0.70, LINE_RATIO 1.0, LINE_SPACING 0.30 m",
     "cross-canopy proportions inside the Knacke table 5-2 bands; no canopy has been cut."),
    ("J_INFL 2, N_FILL 8 reefed / 10 full, REEF_EXP 1.5",
     "the inflation law and the reefed drag-area law; the last has NO source for a cross canopy (R-REC-1)."),
    ("GAMMA_UPSET 60 deg, T_DETECT 1.0 s, T_SEQ 0.5 s, LS_FACTOR 1.5, CUTTER_STEP 0.5 s, 2 cutters per event",
     "the deployment sequence as a set of decisions; each is banded or tested (R-REC-4, R-REC-9)."),
    ("textile knock-downs 0.95/0.80/0.95/0.95/0.90/0.95, LEG_SHARE_OPEN 0.75, cord/webbing masses per metre",
     "Knacke ch. 6 design-factor build-up with stated factors; MIL strengths cited, masses class figures."),
    ("HANG_NOSE_UP 8 deg, H_CONFLUENCE 1.2 m, RISER_LEN 1.0 m, fitting stations, 4 x M6 per fitting",
     "the hang geometry as drawn; `loft` places the frames."),
    ("CD_PILOT 0.60, K_PILOT 4, PILOT_SPRING_V 8 m/s, PACK_DENSITY 320 / 500 (pressure) kg/m^3, bay fractions 1.0 / 0.5",
     "pilot chute and packing practice from Knacke ch. 6; the drawn bay is layer 1's sketch; the upper-bound bay takes "
     "the pod as constant-section to the motor bulkhead (optimistic: it tapers)."),
    ("CONV_TOL_FRAC 2 %", "the re-baseline 2 convergence tolerance on layer 1's snapshot — a decision."),
    ("BAG 0.45 x 0.60 m, residual 50 mm, pre-fill 500 Pa, C_d 0.60, VENT_FRAC 0.80, constant effective area, T 288 K",
     "the one-DOF vented bag; a real pillow's footprint grows as it flattens (R-REC-3 tests it)."),
    ("RETRACT_MASS 0.35 kg at 10 mm/s, NOSE_SKID 0.08 kg, CRUSH_NOBAG 30 mm at eta 0.5",
     "the turret decision's prices and the no-bag landing (A-50: isr adopts no retract; the retract is priced, not flown)."),
    (f"bag at rest: the relief flap reseals below its opening pressure and the gas cools to ambient; no fabric leak; "
     f"ball rest clearance {BALL_REST_CLEAR*1000:.0f} mm",
     "the rest-height check of the proud ball (A-50); the blower tops the bag up on the ground (R-REC-7)."),
    ("wind: 1/7 power law to 1,000 m, then linear to 2 x V10 (or a stated 15 m/s) at station height",
     "a decision, not a climatology; `ops`/`env` own the site winds."),
    ("H margin 25% + 30 m, landing wind rule 1 x sink",
     "operating rules written as such."),
    ("SWIVEL 60 g, CUTTER 25 g, RING 4 g, FITTING 40 g, HATCH 120 g, RELEASE 60 g, SEQUENCER 50 g, DBAG 8%, cloth seam factor 1.20",
     "hardware class figures; nothing weighed."),
]


def main():
    canopy_report()
    opening_report()
    hardware_report()
    airbag_report()
    descent_report()
    mass_report()
    convergence_report()
    upstream_report()
    requirements_report()
    selfcheck()
    print()
    print("=" * 78)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 78)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
