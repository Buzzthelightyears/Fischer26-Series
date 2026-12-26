#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — STRUCTURES AND DYNAMICS, LAYER 2 (the EW fit on the frozen LE frame)
======================================================================================

Layer 2 of the Fischer 26E-LE package. The airframe is the Fischer 26E's closed LE
frame — wing, spar, tail, booms, pod OML aft of the turret well, catapult shoe, root
lug, recovery canopy family — imported from `fischer26e_sd.py` / `fischer26e_pd.py`
(revision 3, frozen 2026-09-29) and never retyped here. What this file does is answer
what the EW payload swap that layer 1 (`fischer26ele_pd.py`) closed at 61.41 kg does
to that frozen structure, and what the parts the swap ADDS must carry.

WHAT THIS IS
------------
The derivative aircraft's load and stability layer (PDR level). It carries:
  * the V-n diagram at the 26E-LE's own derived cruise EAS and mass on the frozen wing,
    beside the 26E's, read live — a lighter aircraft on the same wing pulls a different
    gust g, and the file says which way and by how much, for every fit;
  * the frozen wing against the 26E-LE's loads: Schrenk with the mast-gimbal point
    masses and no wing fuel, the 26E's spar (sized once, on the 26E's loads) checked as
    cap-stress, web-shear and tip-deflection MARGINS, with the governing fit named;
  * the joints the EW fit changes or adds — the mast-gimbal pylon with its slew torque
    and V_D drag, the DOM mount on the pod crown, the forward pack module's retention in
    the nose under crash and launch, the turret-well closure panel at V_D, the catapult
    shoe and the root lug against their frozen values — each as a margin or a
    requirement R-SD-LE-n with an acceptance number;
  * static stability and trim on the EW fit's CG envelope at the FROZEN tail incidence,
    the trim drag that costs at cruise, exported as CD_TRIM_CRUISE for `prop`/`mass`;
  * control and crosswind at the 26E-LE's speeds, with the gimbals' slew reaction as a
    disturbance; recovery sizing at the EW-fit mass with no proud turret ball, and the
    landing geometry that follows from it; aeroelastic requirements at the new V_D;
  * the DELTA AGAINST THE 26E, row by row.

WHAT THIS IS NOT
----------------
Not a re-sizing: no laminate, spar, tail, boom, canopy or catapult is re-sized here. If
a frozen margin were negative this file would say so with the number, not change the
part. Not a laminate schedule (`lam`), not a flutter solution (`flutter`), not a 6-DOF
(`dyn`), not the airbag's integrated landing (`rec`), not the retention hardware
(`install`). Where a test is the only honest answer — the pylon's ground-strike fuse,
the forward tray's crash sled, the panel's proof pressure — it is written as a
requirement with an acceptance number.

METHOD AND SOURCES
------------------
Every load, stability and recovery function is the 26E's, called at the 26E-LE's mass,
speed, CG and fit: `sd26e.gust_n`, `spanwise_loads`, `spar_size`, `tip_deflection`,
`trim`, `roll_authority`, `yaw_authority`, `crosswind_limit`, `canopy_area`,
`opening_shock`, `airbag_stroke`, `tail_load_ult`, `boom_sizing`. Factors and gusts are
STANAG 4671 (USAR) as the 26E's; recovery is Knacke as the 26E's. The slew reaction
torque is a rigid-body build-up of the mast triplet from the frame's mast dimensions
and F.7A's 100 g mast LRUs (2026-10-02); the pylon's drag is the frame's own drag
build-up at V_D. Anything assumed is marked ASSUMED in the output and listed at the end.

THE FINDINGS THIS FILE MAKES
----------------------------
* The frozen wing, spar, shoe, root lug and booms all hold at the EW fit with margins
  that are within a fraction of a percent of the 26E's — the mass-matched closure
  (D2/D4) bought exactly that. The governing wing case is named per fit.
* The new load paths are small in force and large in consequence: the gimbal slew
  torque is a fraction of a newton-metre, the panel pressure at V_D is tens of newtons,
  but the forward pack module sits AHEAD of the crash keel's bulkhead and its 13.5 g
  forward case has no structure under it until `install`/`lam` build the tray this file
  specifies (R-SD-LE-5).
* The tail was set for the 26E's envelope mid-point; the EW fit flies forward of it
  and pays a trim-drag penalty at cruise, exported as CD_TRIM_CRUISE and priced in
  station time; a tail shim that zeroes it is priced beside it.
* With no proud turret ball the belly sits lower against the mast-gimbal pods: on a
  rolled touchdown the pod under the wing is now the FIRST ground contact, before the
  wing tip. The pylon must be a designed fuse (R-SD-LE-3) and the gimbals must stow.
"""
import math

import fischer26e_pd as pd26e     # layer 0: the frozen LE frame, its layer 1
import fischer26e_sd as sd26e     # layer 0: the frozen frame's structures and dynamics
import fischer26ele_pd as pd      # layer 1 of THIS package: the EW fit, closed

# ──────────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
MTOW = pd.MTOW                      # the EW fit as adopted — asserted == pd.MTOW
MTOW_26E = pd26e.MTOW
S = pd26e.S_REF
B = pd26e.B_SPAN
MAC = pd26e.MAC
AR = pd26e.AR
CLMAX = pd26e.CLMAX_3D
SF_ULT = sd26e.SF_ULT
SF_ATT = sd26e.SF_COMPOSITE_ATT
CG_FWD, CG_AFT, CG_CASES = pd.CG_FWD, pd.CG_AFT, pd.CG_CASES
X_NP = pd.X_NP
I_TAIL_DEG = sd26e.I_TAIL_DEG       # the tailplane is a common part: NOT re-set
WS = MTOW * G0 / S
M_WING = pd26e.WING_KG_M2 * S       # the frozen wing's mass — a common part, it does
#                                     not scale with the derivative's MTOW
Y_PYLON = pd26e.Y_MAST_GIMBAL
M_PYLON = pd.M_MAST_GIMBAL          # kg per side, the frame's figure (F.7A: 0.55)
MAST_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("mast gimbals")][0]
KEEL_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("pack mounting")][0]
PANEL_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("turret-well closure")][0]
REC_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("recovery system")][0]

# ───────────────────────────────────────────────────────────── 1. design speeds
# All EAS; the envelope is built at sea level on the equivalent airspeed, as the 26E's.
V_CRUISE = pd.V_CRUISE_EAS          # the 26E-LE's DERIVED cruise, 1,500 m MSL -> EAS
V_CRUISE_TAS = pd.V_CRUISE_DESIGN
V_CMAX_FACTOR = sd26e.V_CMAX_FACTOR # the 26E's decision (1.30 V_C), inherited
V_D_OVER_VCMAX = sd26e.V_D / sd26e.V_CMAX   # USAR.335(b): V_D = V_Cmax / 0.9, read
#                                             back from the frozen layer, not retyped
V_CMAX = V_CMAX_FACTOR * V_CRUISE
V_D = V_D_OVER_VCMAX * V_CMAX
V_S1 = pd26e.stall_speed(MTOW, RHO_SL)
V_A = V_S1 * math.sqrt(sd26e.N_LIMIT_MANOEUVRE)
V_EXIT_FACTOR = pd26e.CAT_EXIT_V_FACTOR      # 1.2 Vs: the rail-exit speed the 26E's
#                                              yaw/crosswind checks are made at
CLMAX_NEG_FACTOR = (sd26e.V_S1 / sd26e._vs_neg) ** 2   # the 26E's ASSUMED negative
#                                              CLmax ratio, read back (0.8), not retyped


def limit_factors(m, V_C, rho=RHO_SL):
    """The 26E's V-n construction at an arbitrary (mass, cruise EAS): gusts by
    `sd26e.gust_n` at V_C, V_Cmax and V_D, the manoeuvre floor, the negative
    floor bounded by what the wing can pull. At (sd26e.MTOW, sd26e.V_CRUISE) it
    reproduces sd26e's published numbers — asserted in selfcheck()."""
    V_Cmax = V_CMAX_FACTOR * V_C
    V_Dd = V_D_OVER_VCMAX * V_Cmax
    g = {"VC": sd26e.gust_n(V_C, sd26e.UDE_VC, m, rho),
         "VCmax": sd26e.gust_n(V_Cmax, sd26e.UDE_VC, m, rho),
         "VD": sd26e.gust_n(V_Dd, sd26e.UDE_VD, m, rho)}
    n_pos = max(sd26e.N_LIMIT_MANOEUVRE, g["VC"][0], g["VCmax"][0], g["VD"][0])
    vs = pd26e.stall_speed(m, rho)
    vs_neg = pd26e.stall_speed(m, rho, cl=CLMAX_NEG_FACTOR * CLMAX)
    n_att_neg = -(V_Cmax / vs_neg) ** 2
    n_neg = min(sd26e.N_LIMIT_NEG_MIN, g["VC"][1], g["VCmax"][1])
    n_neg = max(n_neg, n_att_neg)
    gov = ("gust at V_Cmax" if n_pos == g["VCmax"][0] else
           "gust at V_C" if n_pos == g["VC"][0] else
           "gust at V_D" if n_pos == g["VD"][0] else "manoeuvre floor")
    return dict(m=m, VC=V_C, VCmax=V_Cmax, VD=V_Dd, Vs=vs,
                VA=vs * math.sqrt(sd26e.N_LIMIT_MANOEUVRE), gusts=g, n_pos=n_pos,
                n_neg=n_neg, n_att_neg=n_att_neg, n_stall=(V_Cmax / vs) ** 2, gov=gov)


ENV = limit_factors(MTOW, V_CRUISE)                   # the EW fit
ENV_26E = limit_factors(MTOW_26E, sd26e.V_CRUISE)     # the frozen layer, re-derived
N_LIMIT_POS = ENV["n_pos"]
N_LIMIT_NEG = ENV["n_neg"]
N_ULT_POS = N_LIMIT_POS * SF_ULT
N_ULT_NEG = N_LIMIT_NEG * SF_ULT
N_GUST_VC, N_GUST_VCMAX, N_GUST_VD = (ENV["gusts"]["VC"][0], ENV["gusts"]["VCmax"][0],
                                      ENV["gusts"]["VD"][0])
# the V-n of every fit: the lighter the fit, the more gust g it pulls on this wing
FIT_ENV = [(name, m, kw.get("masts", True), limit_factors(m, V_CRUISE))
           for (name, kw), (_n, m, _x, _f, _z) in zip(pd.FITS, CG_CASES)]
N_LIMIT_POS_LIGHTEST = max(e["n_pos"] for _n, _m, _k, e in FIT_ENV)
M_LIGHTEST = min(m for _n, m, _k, _e in FIT_ENV)


# ═══════════════════════════════════════════════════════════════════ reports
W = pd.W                            # the package's report width, layer 1's


def _hr(ch="="):
    print(ch * W)


def say(text, indent=2):
    """Print prose wrapped to W columns with a fixed left indent (tables are laid
    out by hand; prose goes through here so no line exceeds the page)."""
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def envelope_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 2: STRUCTURES AND DYNAMICS OF THE EW FIT ON THE FROZEN FRAME")
    _hr()
    print()
    print("1. FLIGHT ENVELOPE (EAS, sea level) — the EW fit beside the 26E, both read live")
    print(f"  {'':<22}{'26E (frozen)':>13}{'26E-LE':>9}{'delta':>8}   basis")
    rows = [("mass, kg", MTOW_26E, MTOW, "pd.MTOW, mass-matched to the 26E"),
            ("wing loading, N/m^2", MTOW_26E * G0 / S, WS, "same S_REF"),
            ("V_S1, m/s", sd26e.V_S1, V_S1, "CLmax 3-D, the frame's"),
            ("V_A, m/s", sd26e.V_A, V_A, "V_S1 sqrt(3.8)"),
            ("V_C, m/s (derived)", sd26e.V_CRUISE, V_CRUISE,
             f"min power at {pd.STATION_ALT:,.0f} m = {V_CRUISE_TAS:.2f} TAS"),
            ("V_Cmax, m/s", sd26e.V_CMAX, V_CMAX, f"{V_CMAX_FACTOR:.2f} V_C (the 26E's decision)"),
            ("V_D, m/s", sd26e.V_D, V_D, f"V_Cmax x {V_D_OVER_VCMAX:.4f} (USAR.335)")]
    for name, a, b, why in rows:
        print(f"  {name:<22}{a:13.2f}{b:9.2f}{b - a:+8.3f}   {why}")
    print(f"  gusts on the frozen wing (CS-VLA 341 via sd26e.gust_n), Ude {sd26e.UDE_VC:.2f} / "
          f"{sd26e.UDE_VD:.2f} m/s EAS:")
    print(f"  {'at':<8}{'26E mu':>8}{'Kg':>7}{'n +/-':>16}{'LE mu':>8}{'Kg':>7}{'n +/-':>16}{'dn g':>9}")
    for k in ("VC", "VCmax", "VD"):
        a, b = ENV_26E["gusts"][k], ENV["gusts"][k]
        print(f"  {k:<8}{a[3]:8.2f}{a[2]:7.3f}{a[0]:+8.3f}/{a[1]:+7.3f}{b[3]:8.2f}{b[2]:7.3f}"
              f"{b[0]:+8.3f}/{b[1]:+7.3f}{b[0] - a[0]:+9.4f}")
    say(f"manoeuvre floor {sd26e.N_LIMIT_MANOEUVRE:+.1f} g; stall-limited at V_Cmax {ENV['n_stall']:.2f} g "
        f"(26E {ENV_26E['n_stall']:.2f}); attainable negative {ENV['n_att_neg']:+.2f} g.")
    say(f"LIMIT {N_LIMIT_POS:+.3f} / {N_LIMIT_NEG:+.3f} g, ULTIMATE {N_ULT_POS:+.3f} / {N_ULT_NEG:+.3f} g, "
        f"governing: {ENV['gov']} (26E {ENV_26E['n_pos']:+.3f} / {ENV_26E['n_neg']:+.3f}, {ENV_26E['gov']}).")
    sign = "MORE" if N_LIMIT_POS > ENV_26E["n_pos"] else "LESS"
    say(f"The EW fit is {MTOW_26E - MTOW:.3f} kg lighter at a {sd26e.V_CRUISE - V_CRUISE:.3f} m/s lower V_C: it "
        f"pulls {sign} gust g by {abs(N_LIMIT_POS - ENV_26E['n_pos']):.4f} g "
        f"({N_LIMIT_POS / ENV_26E['n_pos'] - 1:+.3%}). The gust INCREMENT in load, dn x m g = rho V a Kg Ude S / 2, "
        f"grows with mass only through Kg, so a lighter fit pulls more g but less root load — section 2 checks "
        f"the wing at every fit.")
    print(f"  {'fit':<48}{'kg':>8}{'n_lim':>8}{'n_ult':>8}   governing")
    for name, m, masts, e in FIT_ENV:
        print(f"  {name:<48}{m:8.2f}{e['n_pos']:+8.3f}{e['n_pos'] * SF_ULT:+8.3f}   {e['gov']}")
    say(f"lightest fit {M_LIGHTEST:.2f} kg pulls {N_LIMIT_POS_LIGHTEST:+.3f} g limit "
        f"({N_LIMIT_POS_LIGHTEST - N_LIMIT_POS:+.3f} g over the full set); V_A ({V_A:.2f}) exceeds V_C: the design "
        f"factor is reached only by a gust, as on the 26E. Every figure is a standard-day EAS figure.")


# ─────────────────────────────────────────────── 2. the frozen wing against the EW loads
def wing_loads(n, m=MTOW, masts=True):
    """The 26E's Schrenk + inertia relief at the EW fit: the wing's own mass is the
    frozen part's (M_WING, not a fraction of the derivative's MTOW), the hung mass is
    the mast gimbal at the frame's hardpoint when fitted, and there is no wing fuel."""
    pm = [(Y_PYLON, M_PYLON)] if masts else []
    return sd26e.spanwise_loads(n, m=m, m_wing=M_WING, point_masses=pm)


LOADS_LIM = wing_loads(N_LIMIT_POS)
LOADS_ULT = wing_loads(N_ULT_POS)
M_ROOT_LIM, V_ROOT_LIM = LOADS_LIM[3][0], LOADS_LIM[2][0]
M_ROOT_ULT, V_ROOT_ULT = LOADS_ULT[3][0], LOADS_ULT[2][0]
# the 26E's own, live from the frozen layer (its defaults ARE its published case)
LOADS_26E_LIM = sd26e.spanwise_loads(sd26e.N_LIMIT_POS)
LOADS_26E_ULT = sd26e.spanwise_loads(sd26e.N_LIMIT_POS * SF_ULT)
M_ROOT_LIM_26E, V_ROOT_LIM_26E = LOADS_26E_LIM[3][0], LOADS_26E_LIM[2][0]
M_ROOT_ULT_26E, V_ROOT_ULT_26E = LOADS_26E_ULT[3][0], LOADS_26E_ULT[2][0]
M_ROOT_ULT_NOMAST = wing_loads(N_ULT_POS, MTOW, masts=False)[3][0]   # same mass, relief off
# every fit at its own gust g, with its own point masses: the governing wing case
WING_CASES = []
for _name, _m, _masts, _e in FIT_ENV:
    _ys, _w, _sh, _mo = wing_loads(_e["n_pos"] * SF_ULT, _m, _masts)
    _yl, _wl, _shl, _mol = wing_loads(_e["n_pos"], _m, _masts)
    WING_CASES.append(dict(name=_name, m=_m, masts=_masts, n=_e["n_pos"], M_ult=_mo[0],
                           V_ult=_sh[0], M_lim=_mol[0], V_lim=_shl[0]))
WING_GOV = max(WING_CASES, key=lambda c: c["M_ult"])
M_ROOT_ULT_GOV, V_ROOT_ULT_GOV = WING_GOV["M_ult"], WING_GOV["V_ult"]
M_ROOT_LIM_GOV = WING_GOV["M_lim"]
# THE FROZEN SPAR: sized once, on the 26E's own ultimate root loads (exactly the call
# sd26e.main() makes). It is a common part and is not re-sized here.
SPAR = sd26e.spar_size(M_ROOT_ULT_26E, V_ROOT_ULT_26E)
SIG_C_UD, TAU_WEB = sd26e.SIG_C_UD, sd26e.TAU_WEB
DEFL_ALLOW = sd26e.DEFL_LIMIT * B / 2


def cap_stress(M_ult):
    return M_ult * (SPAR["h"] / 2) / SPAR["I"]


def web_shear(V_ult):
    return V_ult / (SPAR["h"] * SPAR["t_web"])


H_OVER_TMAX = SPAR["h"] / SPAR["t_max"]       # the 26E's box depth / max thickness (0.86), read back
_YS_26E, _, _, _MO_26E_SHAPE = LOADS_26E_LIM   # the moment shape the frozen cap was tapered on
CAP_TAPER_FROZEN = [max(sd26e.CAP_TAPER_FLOOR, M / _MO_26E_SHAPE[0]) for M in _MO_26E_SHAPE]


def tip_deflection_frozen_cap(mo, A_cap_root=None):
    """Tip deflection of the FROZEN cap under an arbitrary limit-moment distribution
    `mo` on sd26e's stations: the 26E's own M/EI double integration (two caps of area
    A(y) = A_root x the 26E's taper, depth 0.86 t_max(y)), with the cap taper held at
    the 26E's — the part is frozen, the load is new. On the 26E's own loads this
    reproduces sd26e.tip_deflection to machine precision (asserted)."""
    A_root = SPAR["A_cap"] if A_cap_root is None else A_cap_root
    dy = _YS_26E[1] - _YS_26E[0]
    slope, defl = 0.0, 0.0
    for y, M, taper in zip(_YS_26E, mo, CAP_TAPER_FROZEN):
        h = H_OVER_TMAX * pd26e.TC_WING * sd26e.chord_planform(y)
        I = 2 * (A_root * taper) * (h / 2) ** 2
        slope += M / (sd26e.E_UD * I) * dy
        defl += slope * dy
    return defl


SIG_CAP_LE = cap_stress(M_ROOT_ULT_GOV)
SIG_CAP_26E = cap_stress(M_ROOT_ULT_26E)
TAU_WEB_LE = web_shear(V_ROOT_ULT_GOV)
TAU_WEB_26E = web_shear(V_ROOT_ULT_26E)
DEFL_LE = tip_deflection_frozen_cap(wing_loads(WING_GOV["n"], WING_GOV["m"], WING_GOV["masts"])[3])
DEFL_LE_FULL = tip_deflection_frozen_cap(LOADS_LIM[3])
DEFL_26E = sd26e.tip_deflection(SPAR["A_cap"])
# UPSTREAM FINDING: the frozen layer checks its wing at MTOW with the masts hung. Its own
# masts-removed fit (lighter, no relief, more gust g) is the harder case, and is unchecked.
UPSTREAM = []
for _name, _m, _x, _f, _z in sd26e.CG_CASES:
    _masts = "masts removed" not in _name
    _e = limit_factors(_m, sd26e.V_CRUISE)
    _lim = wing_loads(_e["n_pos"], _m, _masts)
    _ult = wing_loads(_e["n_pos"] * SF_ULT, _m, _masts)
    UPSTREAM.append(dict(name=_name, m=_m, masts=_masts, n=_e["n_pos"], M_ult=_ult[3][0],
                         V_ult=_ult[2][0], defl=tip_deflection_frozen_cap(_lim[3])))
UPSTREAM_GOV = max(UPSTREAM, key=lambda c: c["M_ult"])
UPSTREAM_DEFL_GOV = max(UPSTREAM, key=lambda c: c["defl"])
WING_MARGINS = dict(
    cap=SIG_C_UD / SIG_CAP_LE - 1,
    web_shear=TAU_WEB / TAU_WEB_LE - 1,
    web_buckle=SPAR["tau_cr"] / TAU_WEB_LE - 1,
    defl=DEFL_ALLOW / DEFL_LE - 1,
)
WING_MARGINS_26E = dict(
    cap=SIG_C_UD / SIG_CAP_26E - 1,
    web_shear=TAU_WEB / TAU_WEB_26E - 1,
    web_buckle=SPAR["tau_cr"] / TAU_WEB_26E - 1,
    defl=DEFL_ALLOW / DEFL_26E - 1,
)
MS_CAP, MS_WEB, MS_DEFL = (WING_MARGINS["cap"], min(WING_MARGINS["web_shear"],
                           WING_MARGINS["web_buckle"]), WING_MARGINS["defl"])
STRENGTH_MARGINS = {k: v for k, v in WING_MARGINS.items() if k != "defl"}
WING_HOLDS = min(STRENGTH_MARGINS.values()) >= 0.0        # strength: cap, web shear, web buckling
DEFL_TARGET_MET = MS_DEFL >= 0.0                           # the 5 % stiffness TARGET, not an allowable
DEFL_OVERSHOOT = DEFL_LE / DEFL_ALLOW - 1


def loads_report():
    print()
    _hr()
    print(f"2. THE FROZEN WING AGAINST THE EW LOADS — Schrenk, {M_WING:.2f} kg wing relieved, "
          f"{M_PYLON:.2f} kg at y {Y_PYLON:.2f} m")
    _hr()
    print(f"  {'case':<40}{'n':>7}{'root V N':>10}{'root M Nm':>11}{'tip N/m':>9}")
    for tag, (ys, w, sh, mo), n in (("26E limit", LOADS_26E_LIM, sd26e.N_LIMIT_POS),
                                    ("26E ULTIMATE", LOADS_26E_ULT, sd26e.N_LIMIT_POS * SF_ULT),
                                    ("26E-LE full set, limit", LOADS_LIM, N_LIMIT_POS),
                                    ("26E-LE full set, ULTIMATE", LOADS_ULT, N_ULT_POS)):
        print(f"  {tag:<40}{n:+7.3f}{sh[0]:10.1f}{mo[0]:11.1f}{w[-1]:9.1f}")
    say(f"full-set ultimate root moment {M_ROOT_ULT:.1f} Nm = {M_ROOT_ULT / M_ROOT_ULT_26E - 1:+.3%} of the 26E's; "
        f"mast relief off at the same mass {M_ROOT_ULT_NOMAST:.1f} Nm ({M_ROOT_ULT_NOMAST / M_ROOT_ULT - 1:+.2%}).")
    print(f"  EVERY FIT at its own gust g (masts on = hung mass relieves; masts off = no relief):")
    print(f"  {'fit':<40}{'kg':>7}{'n_ult':>8}{'M_ult Nm':>10}{'V_ult N':>9}  masts")
    for c in WING_CASES:
        flag = " <- GOVERNING" if c is WING_GOV else ""
        print(f"  {c['name'][:38]:<40}{c['m']:7.2f}{c['n'] * SF_ULT:+8.3f}{c['M_ult']:10.1f}{c['V_ult']:9.1f}  "
              f"{'on ' if c['masts'] else 'off'}{flag}")
    say(f"Governing wing case: '{WING_GOV['name']}' — {M_ROOT_ULT_GOV:.1f} Nm, "
        f"{M_ROOT_ULT_GOV / M_ROOT_ULT_26E - 1:+.3%} against the 26E's {M_ROOT_ULT_26E:.1f} Nm. The masts-off "
        f"fit loses the hung mass's relief at {Y_PYLON:.2f} m and nearly all of its own lift reduction: a "
        f"workshop swap is NOT a lighter wing case, it is the heaviest by a hair.")
    print()
    say(f"THE FROZEN SPAR (sd26e.spar_size on the 26E's {M_ROOT_ULT_26E:.0f} Nm / {V_ROOT_ULT_26E:.0f} N): "
        f"root depth {SPAR['h'] * 1000:.1f} mm, cap {SPAR['A_cap'] * 1e6:.1f} mm^2 ({SPAR['driver']}-driven), "
        f"web {SPAR['t_web'] * 1000:.2f} mm ({SPAR['web_driver']}-driven). Checked, NOT re-sized, at the "
        f"governing EW case; the deflection is the frozen cap's M/EI integral on the case's own moment shape:")
    print(f"  {'criterion':<34}{'allowable':>12}{'26E':>12}{'26E-LE':>12}{'MS 26E':>9}{'MS LE':>9}")
    print(f"  {'cap stress at ultimate, MPa':<34}{SIG_C_UD / 1e6:12.1f}{SIG_CAP_26E / 1e6:12.1f}{SIG_CAP_LE / 1e6:12.1f}"
          f"{WING_MARGINS_26E['cap']:+9.3f}{WING_MARGINS['cap']:+9.3f}")
    print(f"  {'web shear at ultimate, MPa':<34}{TAU_WEB / 1e6:12.1f}{TAU_WEB_26E / 1e6:12.1f}{TAU_WEB_LE / 1e6:12.1f}"
          f"{WING_MARGINS_26E['web_shear']:+9.3f}{WING_MARGINS['web_shear']:+9.3f}")
    print(f"  {'web shear vs buckling, MPa':<34}{SPAR['tau_cr'] / 1e6:12.1f}{TAU_WEB_26E / 1e6:12.1f}{TAU_WEB_LE / 1e6:12.1f}"
          f"{WING_MARGINS_26E['web_buckle']:+9.3f}{WING_MARGINS['web_buckle']:+9.3f}")
    print(f"  {'tip deflection at limit, mm (target)':<34}{DEFL_ALLOW * 1000:12.1f}{DEFL_26E * 1000:12.1f}{DEFL_LE * 1000:12.1f}"
          f"{WING_MARGINS_26E['defl']:+9.3f}{WING_MARGINS['defl']:+9.3f}")
    say(f"-> STRENGTH: the frozen wing {'HOLDS' if WING_HOLDS else 'DOES NOT HOLD'} at the EW fit, least margin "
        f"{min(STRENGTH_MARGINS.values()):+.3f} ({min(STRENGTH_MARGINS, key=STRENGTH_MARGINS.get)}); the cap margin "
        f"is the strength margin a stiffness-driven cap carries. STIFFNESS: the {sd26e.DEFL_LIMIT:.0%} tip-deflection "
        f"sizing TARGET is {'met' if DEFL_TARGET_MET else 'EXCEEDED'} on the governing fit by "
        f"{abs(DEFL_OVERSHOOT):.2%} ({abs(DEFL_LE - DEFL_ALLOW) * 1000:.1f} mm); on the full EW set the tip sits at "
        f"{DEFL_LE_FULL * 1000:.1f} mm ({DEFL_LE_FULL / DEFL_ALLOW - 1:+.2%}). It is a target read back, not an "
        f"allowable, and the skins are not in it (as on the 26E). No laminate changes. R-SD-LE-1 records it.")


def upstream_report():
    print()
    _hr()
    print("UPSTREAM FINDING — fischer26e_sd checks its wing at one fit; its masts-off fit is the harder one")
    _hr()
    say(f"fischer26e_sd.loads_report / spar_report evaluate the root loads at MTOW with the mast gimbal hung "
        f"(sd26e.spanwise_loads defaults). The 26E's CG_CASES include two masts-removed fits; lighter, with no "
        f"point-mass relief and a higher gust g, they load the root MORE. Re-read with the 26E's own functions:")
    print(f"  {'26E fit':<42}{'kg':>7}{'n_ult':>8}{'M_ult Nm':>10}{'tip mm':>8}  masts")
    for c in UPSTREAM:
        flag = " <- governing" if c is UPSTREAM_GOV else ""
        print(f"  {c['name'][:40]:<42}{c['m']:7.2f}{c['n'] * SF_ULT:+8.3f}{c['M_ult']:10.1f}{c['defl'] * 1000:8.1f}  "
              f"{'on ' if c['masts'] else 'off'}{flag}")
    say(f"Corrected numbers for the frozen layer: governing ultimate root moment {UPSTREAM_GOV['M_ult']:.1f} Nm "
        f"(published {M_ROOT_ULT_26E:.1f}, {UPSTREAM_GOV['M_ult'] / M_ROOT_ULT_26E - 1:+.3%}) and root shear "
        f"{UPSTREAM_GOV['V_ult']:.1f} N on '{UPSTREAM_GOV['name']}'; cap stress "
        f"{cap_stress(UPSTREAM_GOV['M_ult']) / 1e6:.1f} MPa, MS {SIG_C_UD / cap_stress(UPSTREAM_GOV['M_ult']) - 1:+.3f} "
        f"(published {WING_MARGINS_26E['cap']:+.3f}); web {web_shear(UPSTREAM_GOV['V_ult']) / 1e6:.1f} MPa. The "
        f"strength margins hold. The tip deflection is NOT exceeded by it: the lighter fit's lift leaves the "
        f"outboard wing, which the tip integral weights most, so its tip sits at {UPSTREAM_GOV['defl'] * 1000:.1f} mm "
        f"and the full set's {UPSTREAM_DEFL_GOV['defl'] * 1000:.1f} mm stays the maximum (the "
        f"{DEFL_ALLOW * 1000:.1f} mm target). Symbols: sd26e.loads_report / spar_report / joint_report (root cap "
        f"load {UPSTREAM_GOV['M_ult'] / SPAR['h'] / 1000:.2f} kN against the published {P_CAP_26E / 1000:.2f}). Not "
        f"edited (frozen); a {UPSTREAM_GOV['M_ult'] / M_ROOT_ULT_26E - 1:.1%} finding, recorded.")


# ──────────────────────────────────────────────────────── 3. the joints the EW fit changes
# 3a. THE MAST-GIMBAL PYLON. The 26E's `lam` sized a hardpoint on the vertical n_ult,
# the 9 g forward crash and the pylon's drop moment (4 x M5 inserts on a 60 mm square
# — CITED fischer26e_lam HP_BOLTS / HP_D / HP_SPACING). It did not carry the slew
# reaction torque or the pod drag at V_D; both are built here and added.
PYLON_DROP = pd26e.Z_WING - MAST_ROW[3]       # m, pylon centroid below the wing (lam's arm)
PYLON_BOLTS = 4                               # CITED fischer26e_lam HP_BOLTS
PYLON_BOLT_D_MM = 5                           # CITED fischer26e_lam HP_D (M5 inserts)
PYLON_SPACING_MM = 60                         # CITED fischer26e_lam HP_SPACING, square
A_S_M5_MM2 = 14.2                             # CITED ISO 898-1 tensile stress area, M5
A_S_M4_MM2 = 8.78                             # CITED ISO 898-1, M4
SIG_T_A4_MPA = 700                            # CITED ISO 3506-1: A4-70 minimum tensile
N_MASTS_PER_GIMBAL = 3                        # CITED F.7A (three co-pointed masts)
M_MAST_LRU_G = 100                            # CITED F.7A: 100 g per mast LRU
OMEGA_SLEW = 3                                # rad/s peak slew — CITED F.7A
T_SLEW_RAMP_MS = 250                          # ms to reach peak rate on the S-curve — ASSUMED
ROT_FRAC_POD = 1 / 2                          # share of the pod mass that rotates in azimuth — ASSUMED
M_MASTS = N_MASTS_PER_GIMBAL * M_MAST_LRU_G / 1000              # kg, the triplet
R_OFF = pd26e.MAST_GIMBAL_D / 2                                 # m, mast root off the az axis
I_MASTS = N_MASTS_PER_GIMBAL * (M_MAST_LRU_G / 1000) * (pd26e.MAST_L ** 2 / 3 + R_OFF ** 2)
#   each mast a slender rod pivoted at the pod axis, offset by the pod radius — ASSUMED
M_POD_ROT = (M_PYLON - M_MASTS) * ROT_FRAC_POD
I_POD_ROT = M_POD_ROT * R_OFF ** 2 / 2                          # a solid cylinder
I_SLEW = I_MASTS + I_POD_ROT                                    # kg m^2 about the az axis
ALPHA_SLEW = 2 * OMEGA_SLEW / (T_SLEW_RAMP_MS / 1000)           # S-curve peak = 2 x ramp mean
T_SLEW = I_SLEW * ALPHA_SLEW                                    # Nm, reaction into the pylon
H_SLEW = I_SLEW * OMEGA_SLEW                                    # kg m^2/s at peak rate
T_SLEW_PAIR = pd26e.MAST_GIMBAL_N * T_SLEW                      # both gimbals slewing together
Q_VD = RHO_SL * V_D ** 2 / 2                                    # Pa, dynamic pressure at V_D
Q_VC = RHO_SL * V_CRUISE ** 2 / 2
# the pylon's drag area is the frame's own build-up (pd26e.drag_polar, per gimbal)
CDA_PYLON = (pd26e.CD_MAST_POD * math.pi * R_OFF ** 2
             + pd26e.CD_MAST * N_MASTS_PER_GIMBAL * pd26e.MAST_L * pd26e.MAST_D)
D_PYLON_VD = Q_VD * CDA_PYLON                 # N, one gimbal at V_D (masts broadside: same CdA)
D_PYLON_VD_ULT = SF_ULT * D_PYLON_VD
P_PYLON_V_ULT = N_ULT_POS * M_PYLON * G0     # N, vertical at ultimate (flight)
P_PYLON_X_CRASH = SF_ULT * sd26e.N_CRASH_FWD * M_PYLON * G0
P_PYLON_Z_CRASH = SF_ULT * sd26e.N_CRASH_DOWN * M_PYLON * G0
P_PYLON_Y_CRASH = SF_ULT * sd26e.N_CRASH_SIDE * M_PYLON * G0
M_PYLON_DROP_CRASH = P_PYLON_X_CRASH * PYLON_DROP
M_PYLON_DROP_AIR = D_PYLON_VD_ULT * PYLON_DROP


def pylon_bolts(P_shear_plane, M_bend, T_torque, P_pull):
    """Bolt loads on lam's 4-insert square pattern: in-plane shear shared, bending
    moment as a couple across the pattern, torque as tangential shear at the pattern
    radius, pull shared. Allowables: A4-70 shear (sd26e), A4-70 tensile (ISO 3506),
    bearing in sd26e.T_FITTING at sd26e.SIG_BRG_WET with the composite attachment
    factor."""
    s = PYLON_SPACING_MM / 1000
    d = PYLON_BOLT_D_MM / 1000
    r_pat = s / math.sqrt(2)
    v_bolt = P_shear_plane / PYLON_BOLTS + T_torque / (PYLON_BOLTS * r_pat)
    t_bolt = M_bend / (2 * s) + P_pull / PYLON_BOLTS
    a_shank = math.pi * d * d / 4
    v_allow = a_shank * sd26e.TAU_BOLT_A4
    t_allow = A_S_M5_MM2 * 1e-6 * SIG_T_A4_MPA * 1e6
    brg = v_bolt / (d * sd26e.T_FITTING)
    return dict(v_bolt=v_bolt, t_bolt=t_bolt, ms_shear=v_allow / v_bolt - 1,
                ms_tension=t_allow / t_bolt - 1,
                brg=brg, ms_brg=sd26e.SIG_BRG_WET / (SF_ATT * brg) - 1,
                interaction=(v_bolt / v_allow) ** 2 + (t_bolt / t_allow) ** 2)


# flight case: n_ult pulls the hung pod off the wing (bolt tension), drag at V_D with the
# masts broadside is in-plane shear with its drop moment, the slew torque is tangential shear
PYLON_FLIGHT = pylon_bolts(D_PYLON_VD_ULT, M_PYLON_DROP_AIR, T_SLEW * SF_ULT, P_PYLON_V_ULT)
# crash case: 9 g forward with the drop moment, 4.5 g down, lam's construction
PYLON_CRASH = pylon_bolts(math.hypot(P_PYLON_X_CRASH, P_PYLON_Y_CRASH), M_PYLON_DROP_CRASH,
                          0.0, P_PYLON_Z_CRASH)
PYLON_GOV = PYLON_CRASH if PYLON_CRASH["interaction"] >= PYLON_FLIGHT["interaction"] else PYLON_FLIGHT
PYLON_GOV_NAME = "crash" if PYLON_GOV is PYLON_CRASH else "flight"
MS_PYLON = min(PYLON_GOV["ms_shear"], PYLON_GOV["ms_tension"], PYLON_GOV["ms_brg"])
SLEW_SHARE_OF_BOLT_SHEAR = (T_SLEW * SF_ULT / (PYLON_BOLTS * (PYLON_SPACING_MM / 1000) / math.sqrt(2))
                            / PYLON_CRASH["v_bolt"])
# the pylon as a ground-strike FUSE (section 6 shows the pod is the first contact on a
# rolled touchdown): the joint shall release above the flight ultimate and below the
# wing pad's damage load. Band: [1.0, 2.0] x the flight vertical ultimate — ASSUMED.
FUSE_LO = P_PYLON_V_ULT
FUSE_HI = 2 * P_PYLON_V_ULT

# 3b. THE DOM MOUNT on the pod crown at X_DOME: 0.30 kg, DOME_D x DOME_H, through the
# pod's 2 mm sandwich face (CITED fischer26e_lam via pd26e POD_MASS_REF: 2+2/5 mm).
DOM_ROW = [r for r in pd.MASS_ITEMS if r[0].startswith("dorsal dome")][0]
M_DOM = pd.M_DOME
DOM_BOLTS = 4                                 # ASSUMED pattern on the dome's base diameter
DOM_BOLT_D_MM = 4                             # ASSUMED M4
POD_FACE_MM = 2                               # CITED fischer26e_lam pod shell face (2+2/5 mm)
DOM_ARM = pd26e.DOME_H / 2                    # m, dome centroid above the crown
P_DOM_V_ULT = N_ULT_POS * M_DOM * G0
P_DOM_X_CRASH = SF_ULT * sd26e.N_CRASH_FWD * M_DOM * G0
P_DOM_Z_CRASH = SF_ULT * sd26e.N_CRASH_DOWN * M_DOM * G0
D_DOM_VD = Q_VD * pd26e.CD_DOME * pd26e.DOME_D * pd26e.DOME_H
D_DOM_VD_ULT = SF_ULT * D_DOM_VD
M_DOM_CRASH = P_DOM_X_CRASH * DOM_ARM
T_DOM_BOLT = M_DOM_CRASH / pd26e.DOME_D + P_DOM_V_ULT / DOM_BOLTS   # couple across the base + share
V_DOM_BOLT = P_DOM_X_CRASH / DOM_BOLTS
BRG_DOM_FACE = V_DOM_BOLT / ((DOM_BOLT_D_MM / 1000) * (POD_FACE_MM / 1000))
MS_DOM_BRG = sd26e.SIG_BRG_WET / (SF_ATT * BRG_DOM_FACE) - 1
MS_DOM_BOLT_T = A_S_M4_MM2 * 1e-6 * SIG_T_A4_MPA * 1e6 / T_DOM_BOLT - 1

# 3c. THE FORWARD PACK MODULE (and the SDR core on the same tray) in the nose, AHEAD of
# the crash keel: the keel's forward bulkhead is the former turret well's aft face
# (pd26e.X_NOSE_KIT_AFT). What sits forward of it has only the nose shell in front.
M_FWD_MODULE = pd.NOSE_MODULE["m"]
M_FWD_TRAY = M_FWD_MODULE + pd.M_SDR_CORE     # kg, module + core, one tray
X_FWD_TRAY = (M_FWD_MODULE * pd.X_NOSE_MODULE + pd.M_SDR_CORE * pd.X_SDR_CORE) / M_FWD_TRAY
Z_FWD_TRAY = (M_FWD_MODULE * pd.Z_NOSE_MODULE + pd.M_SDR_CORE * pd.Z_SDR_CORE) / M_FWD_TRAY
X_KEEL_BULKHEAD = pd26e.X_NOSE_KIT_AFT        # m, the gimbal bulkhead / keel's forward end
TRAY_ARM = X_KEEL_BULKHEAD - X_FWD_TRAY       # m, cantilever from the bulkhead
TRAY_Z_OFFSET = KEEL_ROW[3] - Z_FWD_TRAY      # m, tray centroid below the keel attachment line
N_CRASH_FWD_ULT = SF_ULT * sd26e.N_CRASH_FWD
N_CRASH_DOWN_ULT = SF_ULT * sd26e.N_CRASH_DOWN
N_CRASH_SIDE_ULT = SF_ULT * sd26e.N_CRASH_SIDE
P_TRAY_FWD = N_CRASH_FWD_ULT * M_FWD_TRAY * G0
P_TRAY_DOWN = N_CRASH_DOWN_ULT * M_FWD_TRAY * G0
P_TRAY_SIDE = N_CRASH_SIDE_ULT * M_FWD_TRAY * G0
M_TRAY_ROOT_FWD = P_TRAY_FWD * TRAY_Z_OFFSET  # Nm at the bulkhead, forward crash (offset couple)
M_TRAY_ROOT_DOWN = P_TRAY_DOWN * TRAY_ARM     # Nm at the bulkhead, down crash (cantilever)
N_RAIL_PEAK = pd.peak_rail_g(pd.LAUNCH_CORNER)     # g along the rail, corner peak, incl. sin(theta)
N_RAIL_ACCEL = pd.LAUNCH_CORNER["a_g"] * pd26e.CAT_PEAK_TO_MEAN   # the acceleration alone
P_TRAY_LAUNCH = N_RAIL_PEAK * M_FWD_TRAY * G0  # N aft, every launch (limit; a fatigue load)
P_MODULE_LAUNCH = N_RAIL_PEAK * M_FWD_MODULE * G0
P_MAIN_PACK_LAUNCH = N_RAIL_PEAK * pd26e.PACK_MASS * G0   # the 26E's R-SD-SHOE-1 path, at the EW corner
P_MAIN_PACK_LAUNCH_26E = sd26e.A_RAIL_SHOE * pd26e.PACK_MASS * G0
P_CRASH_MAIN_PACK = SF_ULT * sd26e.N_CRASH_FWD * pd26e.PACK_MASS * G0   # the 26E's largest load

# 3d. THE TURRET-WELL CLOSURE PANEL: a faired belly panel over the former aperture.
CP_PANEL_BAND_PCT = (-60, 40)                 # Cp x 100 on a belly panel under the nose at
#                                               alpha: suction on the curved belly, pressure at
#                                               high alpha — ASSUMED band; `loft`/`env` refine
A_PANEL_APERTURE = math.pi * (pd26e.GIMBAL_D / 2) ** 2          # m^2, the 26E's aperture
PANEL_FASTENERS = 8                           # ASSUMED, M4 quarter-turn or screws
PANEL_FLANGE_MM = 15                          # CITED fischer26e_lam BOND_FLANGE_W (15 mm)
TAU_BOND_DESIGN_MPA = 10                      # ASSUMED design lap shear, film adhesive, knocked down
P_PANEL_LIM = max(abs(c) for c in CP_PANEL_BAND_PCT) / 100 * Q_VD      # Pa, limit
P_PANEL_ULT = SF_ULT * P_PANEL_LIM
F_PANEL_ULT = P_PANEL_ULT * A_PANEL_APERTURE  # N, total normal load at ultimate
F_PANEL_FASTENER = F_PANEL_ULT / PANEL_FASTENERS
A_PANEL_BOND = math.pi * pd26e.GIMBAL_D * (PANEL_FLANGE_MM / 1000)
TAU_PANEL_BOND = F_PANEL_ULT / A_PANEL_BOND
MS_PANEL_BOND = TAU_BOND_DESIGN_MPA * 1e6 / TAU_PANEL_BOND - 1
M_CRUSH_BLOCK = pd26e.REC_SPLIT[2] * REC_ROW[1]   # kg, the nose crush block the 26E put under the turret
P_PANEL_CRASH_DOWN = N_CRASH_DOWN_ULT * M_FWD_TRAY * G0   # what the panel would see IF the tray bore on it

# 3e. THE CATAPULT SHOE AND THE ROOT LUG against their frozen values.
P_SHOE_ULT_LE = SF_ULT * N_RAIL_PEAK * MTOW * G0
P_SHOE_ULT_26E = sd26e.P_SHOE_ULT
MS_SHOE_VS_FROZEN = P_SHOE_ULT_26E / P_SHOE_ULT_LE - 1
SHOE_BOLT_CAP = sd26e.N_SHOE_BOLT * (math.pi * sd26e.D_SHOE_BOLT ** 2 / 4) * sd26e.TAU_BOLT_A4
BRG_SHOE_LE = P_SHOE_ULT_LE / (sd26e.N_SHOE_BOLT * sd26e.D_SHOE_BOLT * sd26e.T_FITTING)
MS_SHOE_BOLT = SHOE_BOLT_CAP / P_SHOE_ULT_LE - 1
MS_SHOE_BRG = sd26e.SIG_BRG_WET / BRG_SHOE_LE - 1
P_CAP_LE = M_ROOT_ULT_GOV / SPAR["h"]
P_CAP_26E = M_ROOT_ULT_26E / SPAR["h"]
ROOT_BOLT_CAP = sd26e.N_ROOT_BOLT * 2 * (math.pi * sd26e.D_ROOT_BOLT ** 2 / 4) * sd26e.TAU_BOLT_A4
BRG_ROOT_LE = P_CAP_LE / (sd26e.N_ROOT_BOLT * sd26e.D_ROOT_BOLT * sd26e.T_ROOT_LUG)
BRG_ROOT_26E = P_CAP_26E / (sd26e.N_ROOT_BOLT * sd26e.D_ROOT_BOLT * sd26e.T_ROOT_LUG)
MS_ROOT_BOLT = ROOT_BOLT_CAP / P_CAP_LE - 1
MS_ROOT_BRG = sd26e.SIG_BRG_WET / BRG_ROOT_LE - 1
ROOT_ATT_FACTOR_MET = sd26e.SIG_BRG_WET / BRG_ROOT_LE >= SF_ATT
# the tail booms: sd26e.tail_load_ult() is bound to the 26E's V_Cmax, n and mass; its
# two terms scale as q(V_Cmax) Ude/V ~ V_Cmax (gust) and (n-1) m (trim). Scaled here,
# then the FROZEN tube's stress scales with the load.
P_TAIL_ULT_26E, L_TAIL_GUST_26E, L_TAIL_TRIM_26E = sd26e.tail_load_ult()
L_TAIL_GUST_LE = L_TAIL_GUST_26E * (V_CMAX / sd26e.V_CMAX)
L_TAIL_TRIM_LE = L_TAIL_TRIM_26E * ((N_LIMIT_POS - 1) * MTOW) / ((sd26e.N_LIMIT_POS - 1) * MTOW_26E)
P_TAIL_ULT_LE = SF_ULT * (L_TAIL_GUST_LE + L_TAIL_TRIM_LE)
BOOM_26E = sd26e.boom_sizing(P_TAIL_ULT_26E / 2)
SIG_BOOM_LE = BOOM_26E["sig"] * P_TAIL_ULT_LE / P_TAIL_ULT_26E
MS_BOOM_LE = sd26e.SIG_TUBE / SIG_BOOM_LE - 1
MS_BOOM_26E = sd26e.SIG_TUBE / BOOM_26E["sig"] - 1


def joints_report():
    print()
    _hr()
    print("3. THE JOINTS THE EW FIT CHANGES OR ADDS")
    _hr()
    say(f"3a MAST-GIMBAL PYLON at y {Y_PYLON:.3f} m: {M_PYLON:.2f} kg hung {PYLON_DROP * 1000:.0f} mm below the "
        f"wing on lam's 26E hardpoint ({PYLON_BOLTS} x M{PYLON_BOLT_D_MM} inserts on a {PYLON_SPACING_MM} mm square, "
        f"CITED fischer26e_lam).")
    say(f"slew reaction: triplet {N_MASTS_PER_GIMBAL} x {M_MAST_LRU_G} g rods of {pd26e.MAST_L * 1000:.0f} mm at "
        f"{R_OFF * 1000:.0f} mm offset -> I {I_MASTS * 1000:.2f} g m^2; rotating pod {M_POD_ROT * 1000:.0f} g -> "
        f"{I_POD_ROT * 1000:.3f} g m^2; I_slew {I_SLEW * 1000:.2f} g m^2 (ASSUMED build-up). S-curve to "
        f"{OMEGA_SLEW} rad/s in {T_SLEW_RAMP_MS} ms (ASSUMED): peak {ALPHA_SLEW:.0f} rad/s^2 -> T_slew "
        f"{T_SLEW:.3f} Nm per gimbal, {T_SLEW_PAIR:.3f} Nm for the pair; H {H_SLEW * 1000:.1f} g m^2/s at peak rate.",
        indent=5)
    say(f"drag at V_D {V_D:.2f} m/s EAS (q {Q_VD:.0f} Pa): CdA {CDA_PYLON * 1e4:.1f} cm^2 per gimbal (the frame's "
        f"own build-up) -> {D_PYLON_VD:.1f} N limit, {D_PYLON_VD_ULT:.1f} N ult, drop moment {M_PYLON_DROP_AIR:.2f} Nm. "
        f"Inertial: flight n_ult {N_ULT_POS:.2f} g -> {P_PYLON_V_ULT:.1f} N down; crash fwd {N_CRASH_FWD_ULT:.1f} g -> "
        f"{P_PYLON_X_CRASH:.1f} N with a {M_PYLON_DROP_CRASH:.2f} Nm drop moment; down {P_PYLON_Z_CRASH:.1f} N; "
        f"side {P_PYLON_Y_CRASH:.1f} N.", indent=5)
    print(f"     {'case':<10}{'V/bolt N':>10}{'T/bolt N':>10}{'brg MPa':>9}{'MS shear':>10}{'MS tens':>9}"
          f"{'MS brg x' + format(SF_ATT, '.1f'):>12}")
    for tag, c in (("flight", PYLON_FLIGHT), ("crash", PYLON_CRASH)):
        print(f"     {tag:<10}{c['v_bolt']:10.1f}{c['t_bolt']:10.1f}{c['brg'] / 1e6:9.2f}{c['ms_shear']:+10.1f}"
              f"{c['ms_tension']:+9.1f}{c['ms_brg']:+12.1f}")
    say(f"governing: {PYLON_GOV_NAME}, least MS {MS_PYLON:+.1f}. The slew torque is "
        f"{SLEW_SHARE_OF_BOLT_SHEAR:.2%} of the crash bolt shear: an FCS disturbance (section 5), not a structural "
        f"case. R-SD-LE-2 hands `lam` the load set; R-SD-LE-3 makes the pylon a FUSE releasing upward between "
        f"{FUSE_LO:.0f} and {FUSE_HI:.0f} N (1.0-2.0 x the positive flight ultimate, ASSUMED band; the negative-g "
        f"upward ultimate is {abs(N_ULT_NEG) * M_PYLON * G0:.0f} N), because section 6 shows the pod is the first "
        f"ground contact on a rolled touchdown.", indent=5)
    print()
    say(f"3b DOM MOUNT on the pod crown at x {pd26e.X_DOME:.3f} m: {M_DOM:.2f} kg, {pd26e.DOME_D * 1000:.0f} x "
        f"{pd26e.DOME_H * 1000:.0f} mm, centroid {DOM_ARM * 1000:.0f} mm up; ASSUMED {DOM_BOLTS} x M{DOM_BOLT_D_MM} "
        f"on the base diameter.")
    say(f"n_ult {P_DOM_V_ULT:.1f} N; crash fwd {P_DOM_X_CRASH:.1f} N -> {M_DOM_CRASH:.2f} Nm overturning; down "
        f"{P_DOM_Z_CRASH:.1f} N; drag at V_D {D_DOM_VD:.2f} N ({D_DOM_VD_ULT:.2f} ult). Per bolt: tension "
        f"{T_DOM_BOLT:.1f} N (MS {MS_DOM_BOLT_T:+.0f}), shear {V_DOM_BOLT:.1f} N, bearing in the {POD_FACE_MM} mm "
        f"face {BRG_DOM_FACE / 1e6:.2f} MPa (MS {MS_DOM_BRG:+.1f} with x{SF_ATT:.1f}).", indent=5)
    say(f"The loads are trivial; the two real items are the FACE PULL-THROUGH of a thin sandwich skin under "
        f"{T_DOM_BOLT:.0f} N per bolt (a bonded doubler, `lam` — R-SD-LE-4a) and the canopy bridle that leaves "
        f"the hatch {pd26e.X_DOME - pd26e.X_REC:.3f} m ahead of the DOM and passes over it (`rec` — R-SD-LE-4b).",
        indent=5)
    print()
    say(f"3c FORWARD PACK MODULE + SDR CORE in the nose: {M_FWD_MODULE:.3f} + {pd.M_SDR_CORE:.3f} = "
        f"{M_FWD_TRAY:.3f} kg at x {X_FWD_TRAY:.3f} m, z {Z_FWD_TRAY:+.3f} m.")
    say(f"LOAD PATH: the 26E's crash keel starts at the gimbal bulkhead, x {X_KEEL_BULKHEAD:.3f} m. The tray is "
        f"{TRAY_ARM * 1000:.0f} mm AHEAD of it and {TRAY_Z_OFFSET * 1000:.0f} mm below the keel line, with only the "
        f"round nose shell in front. It must hang from the bulkhead, not rest on the shell or the closure panel. "
        f"Design set (ultimate, not simultaneous):", indent=5)
    print(f"     {'case':<40}{'g':>7}{'N':>9}   at the bulkhead")
    print(f"     {'USAR.561 forward crash':<40}{N_CRASH_FWD_ULT:7.2f}{P_TRAY_FWD:9.1f}   axial + {M_TRAY_ROOT_FWD:.1f} Nm "
          f"offset couple")
    print(f"     {'USAR.561 down':<40}{N_CRASH_DOWN_ULT:7.2f}{P_TRAY_DOWN:9.1f}   {M_TRAY_ROOT_DOWN:.1f} Nm cantilever")
    print(f"     {'USAR.561 side':<40}{N_CRASH_SIDE_ULT:7.2f}{P_TRAY_SIDE:9.1f}   {P_TRAY_SIDE * TRAY_ARM:.1f} Nm")
    _pl = pd26e.CAT_G_MAX * SF_ULT * M_FWD_TRAY * G0
    print(f"     {'airbag landing, ' + format(pd26e.CAT_G_MAX, '.0f') + ' g limit x SF':<40}"
          f"{pd26e.CAT_G_MAX * SF_ULT:7.2f}{_pl:9.1f}   {_pl * TRAY_ARM:.1f} Nm cantilever")
    print(f"     {'launch, corner peak (limit, each launch)':<40}{N_RAIL_PEAK:7.2f}{P_TRAY_LAUNCH:9.1f}   AFT "
          f"({N_RAIL_ACCEL:.2f} g + sin theta)")
    say(f"The main pack's shoe path (26E R-SD-SHOE-1) is {P_MAIN_PACK_LAUNCH:.0f} N per launch here "
        f"({P_MAIN_PACK_LAUNCH_26E:.0f} on the 26E); the forward module ADDS {P_MODULE_LAUNCH:.0f} N per launch on a "
        f"NEW path. The 26E's largest load, {P_CRASH_MAIN_PACK / 1000:.2f} kN of main-pack crash retention, is "
        f"unchanged (same module). R-SD-LE-5 (tray) and R-SD-LE-6 (launch fatigue) carry these to "
        f"`install`/`lam`.", indent=5)
    print()
    say(f"3d TURRET-WELL CLOSURE PANEL over the {pd26e.GIMBAL_D * 1000:.0f} mm aperture ({A_PANEL_APERTURE:.4f} m^2), "
        f"{PANEL_ROW[1]:.2f} kg (layer 1).")
    say(f"pressure at V_D: Cp band {CP_PANEL_BAND_PCT[0] / 100:+.2f}..{CP_PANEL_BAND_PCT[1] / 100:+.2f} (ASSUMED) x q "
        f"{Q_VD:.0f} Pa -> {P_PANEL_LIM:.0f} Pa limit, {P_PANEL_ULT:.0f} Pa ult = {F_PANEL_ULT:.1f} N on the panel; "
        f"{PANEL_FASTENERS} fasteners at {F_PANEL_FASTENER:.2f} N each; bonded frame {PANEL_FLANGE_MM} mm x "
        f"{math.pi * pd26e.GIMBAL_D * 1000:.0f} mm at {TAU_PANEL_BOND / 1000:.2f} kPa (MS {MS_PANEL_BOND:+.0f}).",
        indent=5)
    say(f"Air load does not size this panel. What does: (i) the nose crush block ({M_CRUSH_BLOCK * 1000:.0f} g, "
        f"the 26E's, under the turret at x {pd26e.X_GIMBAL:.2f} m) now sits under the PANEL and delivers the "
        f"landing slap through it; (ii) if the tray bore on the panel it would see {P_PANEL_CRASH_DOWN:.0f} N in "
        f"the down crash — it must not (R-SD-LE-5). R-SD-LE-7: proof the panel to {P_PANEL_ULT:.0f} Pa both ways "
        f"and to the crush-block reaction `rec` computes; frame it to the bulkhead; flush to the OML (layer 1's "
        f"R-LE-PANEL, no excrescence).", indent=5)
    print()
    print(f"  3e CATAPULT SHOE AND ROOT LUG — frozen parts, EW loads")
    say(f"shoe: corner peak {N_RAIL_PEAK:.3f} g x {MTOW:.2f} kg x {SF_ULT} = {P_SHOE_ULT_LE / 1000:.3f} kN ult vs "
        f"the frozen {P_SHOE_ULT_26E / 1000:.3f} kN -> {MS_SHOE_VS_FROZEN:+.3%} under it; {sd26e.N_SHOE_BOLT} x "
        f"M{sd26e.D_SHOE_BOLT * 1000:.0f} single shear MS {MS_SHOE_BOLT:+.2f}; bearing {BRG_SHOE_LE / 1e6:.1f} MPa, "
        f"MS {MS_SHOE_BRG:+.2f}.", indent=5)
    say(f"root lug: cap load {P_CAP_LE / 1000:.2f} kN (26E {P_CAP_26E / 1000:.2f}); bolts MS {MS_ROOT_BOLT:+.2f}; "
        f"bearing {BRG_ROOT_LE / 1e6:.1f} MPa on {sd26e.T_ROOT_LUG * 1000:.2f} mm vs {sd26e.SIG_BRG_WET / 1e6:.0f} -> "
        f"MS {MS_ROOT_BRG:+.3f}, x{SF_ATT:.1f} attachment factor {'MET' if ROOT_ATT_FACTOR_MET else 'FAILED'} "
        f"(26E {sd26e.SIG_BRG_WET / BRG_ROOT_26E - 1:+.3f}).", indent=5)
    say(f"booms: tail ultimate {P_TAIL_ULT_LE:.1f} N (gust {L_TAIL_GUST_LE:.1f} + trim {L_TAIL_TRIM_LE:.1f}, "
        f"x{SF_ULT}) vs the 26E's {P_TAIL_ULT_26E:.1f}; the frozen {sd26e.BOOM_OD * 1000:.0f} mm / "
        f"{BOOM_26E['t'] * 1000:.2f} mm tube at {SIG_BOOM_LE / 1e6:.1f} MPa -> MS {MS_BOOM_LE:+.3f} (26E "
        f"{MS_BOOM_26E:+.3f}); f1 {BOOM_26E['f1']:.1f} Hz unchanged.", indent=5)


# ──────────────────────────────────────────────── 4. static stability and trim
V_TRIM_SLOW = pd26e.CRUISE_VS_MARGIN * V_S1          # 1.3 V_S1, the brief's slow case — which
#                                                      IS V_C here: the derived cruise sits on the
#                                                      1.3 Vs floor (pd.cruise_point), so a slower
#                                                      case is added:
V_TRIM_SLOWEST_FACTOR = 1.1                          # the 26E's own slow trim case, 1.1 V_S1 —
#                                                      CITED fischer26e_sd stability_report
V_TRIM_SLOWEST = V_TRIM_SLOWEST_FACTOR * V_S1
DE_TRIM_AVAIL = sd26e.DE_MAX * sd26e.DE_RESERVE
RHO_ST, MU_ST = pd.RHO_ST, pd.MU_ST
CG_FULL = CG_CASES[0][3]                              # the design fit's CG, % MAC
CG_MID = (CG_FWD + CG_AFT) / 2
CG_MID_26E = (sd26e.CG_FWD + sd26e.CG_AFT) / 2
CG_FULL_26E = sd26e.CG_CASES[0][3]
CD_DE_PER_DEG2 = 1.1e-4   # elevator profile-drag increment on the tail area per deg^2
#                           of deflection — CITED Hoerner (plain flap, cf/c ~0.3, ~0.011 at
#                           10 deg); the one new coefficient in the trim drag
OSWALD_HT = pd26e.OSWALD_HT


def trim_at(cg, m, V):
    """sd26e.trim at the FROZEN tail incidence: (CL_w, CL_t, de deg, alpha deg)."""
    return sd26e.trim(cg, V=V, m=m)


TRIM_SPEEDS = ((V_CRUISE, "V_C"), (V_TRIM_SLOW, f"{pd26e.CRUISE_VS_MARGIN:.1f} Vs"),
               (V_TRIM_SLOWEST, f"{V_TRIM_SLOWEST_FACTOR:.1f} Vs"))
TRIM_TABLE = []
for (_name, _m, _x, _f, _z) in CG_CASES:
    for _V, _tag in TRIM_SPEEDS:
        if _tag != "V_C" and abs(_V - V_CRUISE) < 1e-9:
            continue                      # 1.3 Vs coincides with V_C: one row, not two
        _clw, _clt, _de, _al = trim_at(_f, _m, _V)
        TRIM_TABLE.append((_name, _m, _f, _V, _al, _clw, _clt, _de, _tag))
DE_TRIM_WORST = max(abs(r[7]) for r in TRIM_TABLE)
DE_TRIM_WORST_CASE = max(TRIM_TABLE, key=lambda r: abs(r[7]))
TRIM_MET = DE_TRIM_WORST <= DE_TRIM_AVAIL
DE_TRIM_WORST_VC = max(abs(r[7]) for r in TRIM_TABLE if r[8] == "V_C")
# the 26E's own worst, by its own rule (its V_C, 1.1 V_S1), live
DE_TRIM_WORST_26E = max(abs(sd26e.trim(f, V=V, m=mm)[2]) for _n, mm, _x, f, _z in sd26e.CG_CASES
                        for V in (sd26e.V_CRUISE, V_TRIM_SLOWEST_FACTOR * sd26e.V_S1))
DE_FULL_VC = trim_at(CG_FULL, MTOW, V_CRUISE)[2]
DE_FULL_VC_26E = sd26e.trim(CG_FULL_26E, V=sd26e.V_CRUISE, m=MTOW_26E)[2]


def tail_incidence_zero_elevator(cg, m, V):
    """The tail incidence that zeroes the elevator at (cg, m, V) — bisection on
    sd26e.trim with the mass passed through (the frozen helper has no mass argument;
    at the 26E's numbers this reproduces it, asserted)."""
    lo, hi = -15, 10
    for _ in range(60):
        mid = (lo + hi) / 2
        if sd26e.trim(cg, V=V, i_t_deg=mid, m=m)[2] > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


I_TAIL_ZERO_LE = tail_incidence_zero_elevator(CG_FULL, MTOW, V_CRUISE)     # deg, the shim target
I_TAIL_ZERO_LE_MID = tail_incidence_zero_elevator(CG_MID, MTOW, V_CRUISE)
I_TAIL_SHIM_DEG = I_TAIL_ZERO_LE - I_TAIL_DEG                             # deg, what a shim would add


def trim_drag(cg, m, V_eas, polar, V_tas, rho, mu, i_t_deg=I_TAIL_DEG):
    """The drag the trim costs against the untrimmed polar layer 1 flies: the wing
    carrying more than the aircraft's lift when the tail downloads (k(CL_w^2 -
    CL^2)), the tail's own induced drag (CL_t^2 / pi AR_ht e_ht on S_ht/S eta), and
    the elevator's profile increment. Returns the parts, referenced to S."""
    CL_w, CL_t, de, al = sd26e.trim(cg, V=V_eas, i_t_deg=i_t_deg, m=m)
    CD0, k, e, _parts = polar(V_tas, rho, mu)
    q = RHO_SL * V_eas * V_eas / 2
    CL = m * G0 / (q * S)
    st = pd26e.S_HT / S * pd26e.ETA_TAIL
    cdi_w = k * (CL_w ** 2 - CL ** 2)
    cdi_t = st * CL_t ** 2 / (math.pi * pd26e.AR_HT * OSWALD_HT)
    cd_de = st * CD_DE_PER_DEG2 * de ** 2
    dCD = cdi_w + cdi_t + cd_de
    CD_ref = CD0 + k * CL * CL
    return dict(CL=CL, CL_w=CL_w, CL_t=CL_t, de=de, alpha=al, CD0=CD0, k=k, cdi_w=cdi_w,
                cdi_t=cdi_t, cd_de=cd_de, dCD=dCD, CD_ref=CD_ref, CD_trim=CD_ref + dCD,
                LD_ref=CL / CD_ref, LD_trim=CL / (CD_ref + dCD))


TRIM_CRUISE = trim_drag(CG_FULL, MTOW, V_CRUISE, pd.drag_polar, V_CRUISE_TAS, RHO_ST, MU_ST)
TRIM_CRUISE_FWD = trim_drag(CG_FWD, MTOW, V_CRUISE, pd.drag_polar, V_CRUISE_TAS, RHO_ST, MU_ST)
TRIM_CRUISE_AFT = trim_drag(CG_AFT, MTOW, V_CRUISE, pd.drag_polar, V_CRUISE_TAS, RHO_ST, MU_ST)
TRIM_CRUISE_SHIM = trim_drag(CG_FULL, MTOW, V_CRUISE, pd.drag_polar, V_CRUISE_TAS, RHO_ST, MU_ST,
                             i_t_deg=I_TAIL_ZERO_LE)
TRIM_CRUISE_26E = trim_drag(CG_FULL_26E, MTOW_26E, sd26e.V_CRUISE, pd26e.drag_polar,
                            sd26e.V_CRUISE_TAS, pd26e.RHO_CR, pd26e.MU_CR)
TRIM_CRUISE_26E_MID = trim_drag(CG_MID_26E, MTOW_26E, sd26e.V_CRUISE, pd26e.drag_polar,
                                sd26e.V_CRUISE_TAS, pd26e.RHO_CR, pd26e.MU_CR)
CD_TRIM_CRUISE = TRIM_CRUISE["dCD"]                   # EXPORT for prop / mass
CD_TRIM_CRUISE_26E = TRIM_CRUISE_26E["dCD"]
LD_CRUISE_TRIMMED = TRIM_CRUISE["LD_trim"]
# priced in power and station time: the propulsive share of the pack power scales with CD
P_PROP_CRUISE_W = pd.P_CRUISE_W - pd.HOTEL_W
DP_TRIM_W = P_PROP_CRUISE_W * CD_TRIM_CRUISE / TRIM_CRUISE["CD_ref"]
DT_TRIM_H = -pd.T_ONSTATION * DP_TRIM_W / (pd.P_CRUISE_W + DP_TRIM_W)
DP_TRIM_SHIM_W = P_PROP_CRUISE_W * TRIM_CRUISE_SHIM["dCD"] / TRIM_CRUISE_SHIM["CD_ref"]
DT_TRIM_SHIM_H = -pd.T_ONSTATION * DP_TRIM_SHIM_W / (pd.P_CRUISE_W + DP_TRIM_SHIM_W)
SM_FULL = X_NP - CG_FULL
SM_AFT_LE, SM_FWD_LE = X_NP - CG_AFT, X_NP - CG_FWD
SM_GATES_MET = pd26e.SM_GATE <= SM_AFT_LE and SM_FWD_LE <= pd26e.SM_GATE_HI


def stability_report():
    print()
    _hr()
    print("4. STATIC STABILITY AND TRIM ON THE EW ENVELOPE — frozen tailplane, frozen incidence")
    _hr()
    say(f"neutral point {X_NP:.2%} MAC (the frame's: same pod, same tail; handbook downwash "
        f"{sd26e.DEPS_DA_HANDBOOK:.3f}, R-SD-NP stands). CG envelope {CG_FWD:.2%} .. {CG_AFT:.2%} MAC (26E "
        f"{sd26e.CG_FWD:.2%} .. {sd26e.CG_AFT:.2%}); static margin fwd {SM_FWD_LE:.2%} / aft {SM_AFT_LE:.2%} against "
        f"gates {pd26e.SM_GATE_HI:.0%} / {pd26e.SM_GATE:.0%} -> {'MET' if SM_GATES_MET else 'FAILED'}; the full EW "
        f"set sits at {CG_FULL:.2%} with {SM_FULL:.2%} of margin.")
    say(f"THE TAIL IS A COMMON PART: I_TAIL_DEG {I_TAIL_DEG:.1f} deg was set for the 26E's envelope mid-point "
        f"{CG_MID_26E:.2%} MAC. The EW fit's design CG {CG_FULL:.2%} is {CG_MID_26E - CG_FULL:.2%} MAC FORWARD of "
        f"that and {CG_FULL - CG_FULL_26E:+.2%} against the 26E's own full-set CG ({CG_FULL_26E:.2%}): the EW fit "
        f"flies where the 26E's full set flew, with the tail downloading, and never visits the aft half of the "
        f"26E's envelope.")
    say(f"trim across the envelope (sd26e.trim at i_t {I_TAIL_DEG:.1f}) at V_C {V_CRUISE:.2f} EAS, at "
        f"{pd26e.CRUISE_VS_MARGIN:.1f} V_S1 = {V_TRIM_SLOW:.2f} (which IS V_C: the derived cruise sits on the 1.3 Vs "
        f"floor, so one row) and at the 26E's own slow case {V_TRIM_SLOWEST_FACTOR:.1f} V_S1 = {V_TRIM_SLOWEST:.2f}:")
    print(f"  {'fit':<46}{'case':>8}{'V':>6}{'alpha':>7}{'CL_w':>7}{'CL_t':>7}{'d_e':>7}")
    for name, m, f, V, al, clw, clt, de, tag in TRIM_TABLE:
        print(f"  {name[:44]:<46}{tag:>8}{V:6.2f}{al:7.2f}{clw:7.3f}{clt:7.3f}{de:7.2f}")
    say(f"largest trim deflection {DE_TRIM_WORST:.2f} deg ('{DE_TRIM_WORST_CASE[0][:30]}' at "
        f"{DE_TRIM_WORST_CASE[3]:.2f} m/s) of {DE_TRIM_AVAIL:.1f} available ({sd26e.DE_RESERVE:.0%} of "
        f"{sd26e.DE_MAX:.0f}) -> {'MET' if TRIM_MET else 'FAILED: R-SD-TRIM'}; at V_C the worst is "
        f"{DE_TRIM_WORST_VC:.2f} deg. The 26E's worst by the same rule was {DE_TRIM_WORST_26E:.2f} deg. Full set at "
        f"V_C: {DE_FULL_VC:+.2f} deg (26E {DE_FULL_VC_26E:+.2f}).")
    print()
    print(f"  TRIM DRAG AT CRUISE (the penalty layer 1's untrimmed polar does not carry; EXPORT):")
    print(f"  {'case':<36}{'CG':>7}{'d_e':>6}{'CL_t':>7}{'dCDi_w':>8}{'dCDi_t':>8}{'dCD_de':>8}{'dCD':>8}{'L/D':>6}")
    for tag, t, cg in (("26E-LE full EW set (design fit)", TRIM_CRUISE, CG_FULL),
                       ("26E-LE forward limit", TRIM_CRUISE_FWD, CG_FWD),
                       ("26E-LE aft limit", TRIM_CRUISE_AFT, CG_AFT),
                       (f"26E-LE full set, shim {I_TAIL_SHIM_DEG:+.2f} deg", TRIM_CRUISE_SHIM, CG_FULL),
                       ("26E full set at its cruise (live)", TRIM_CRUISE_26E, CG_FULL_26E),
                       ("26E envelope mid (the tail's design)", TRIM_CRUISE_26E_MID, CG_MID_26E)):
        print(f"  {tag[:35]:<36}{cg:7.2%}{t['de']:6.2f}{t['CL_t']:7.3f}{t['cdi_w']:8.5f}{t['cdi_t']:8.5f}"
              f"{t['cd_de']:8.5f}{t['dCD']:8.5f}{t['LD_trim']:6.2f}")
    say(f"CD_TRIM_CRUISE {CD_TRIM_CRUISE:.5f} = {CD_TRIM_CRUISE / TRIM_CRUISE['CD_ref']:+.2%} of the cruise CD "
        f"{TRIM_CRUISE['CD_ref']:.5f}: L/D {TRIM_CRUISE['LD_ref']:.2f} -> {LD_CRUISE_TRIMMED:.2f} trimmed (layer 1 "
        f"publishes {pd.LD_CRUISE:.2f}). Priced: {DP_TRIM_W:+.1f} W of the {P_PROP_CRUISE_W:.0f} W propulsive share, "
        f"{DT_TRIM_H * 60:+.1f} min of the {pd.T_ONSTATION:.2f} h station. The 26E's own full set paid "
        f"{CD_TRIM_CRUISE_26E:.5f} at its cruise; the EW fit pays {CD_TRIM_CRUISE - CD_TRIM_CRUISE_26E:+.5f} against it "
        f"— slightly LESS, because its design CG is {CG_FULL - CG_FULL_26E:+.2%} MAC aft of the 26E's full set.")
    say(f"The elevator term ({TRIM_CRUISE['cd_de']:.5f}) uses one new coefficient ({CD_DE_PER_DEG2:.1e}/deg^2, "
        f"Hoerner); the induced terms are the frame's own k and tail geometry. A {I_TAIL_SHIM_DEG:+.2f} deg shim "
        f"under the common tailplane (i_t {I_TAIL_ZERO_LE:.2f} deg zeroes the elevator on the design fit; "
        f"{I_TAIL_ZERO_LE_MID:.2f} at the EW mid-CG) would cut the penalty to {TRIM_CRUISE_SHIM['dCD']:.5f} "
        f"({DT_TRIM_SHIM_H * 60:+.1f} min) at no part change — the download itself stays; a priced option, "
        f"R-SD-LE-8, not adopted here. `prop` and `mass` shall carry CD_TRIM_CRUISE on the station power; "
        f"`fcs` the {DE_FULL_VC:+.2f} deg steady elevator.")


# ──────────────────────────────────────────────────── 5. control and crosswind
V_EXIT = V_EXIT_FACTOR * V_S1
V_EXIT_26E = V_EXIT_FACTOR * sd26e.V_S1
ROLL_VC = sd26e.roll_authority(V_CRUISE)
ROLL_EXIT = sd26e.roll_authority(V_EXIT)
ROLL_VC_26E = sd26e.roll_authority()
ROLL_EXIT_26E = sd26e.roll_authority(V_EXIT_26E)
YAW_EXIT = sd26e.yaw_authority(V_EXIT)
YAW_EXIT_26E = sd26e.yaw_authority()
XWIND_LIMIT = sd26e.crosswind_limit(V_EXIT)
XWIND_LIMIT_26E = sd26e.crosswind_limit()
XWIND_MET = YAW_EXIT[3] <= sd26e.DR_MAX
# the gimbals as disturbances: slew reaction yaw against the rudder, mast-pod asymmetry
N_RUDDER_PER_DEG_VC = YAW_EXIT[0] * Q_VC * S * B * math.radians(1)   # Nm per deg of rudder at V_C
DR_SLEW_PAIR_DEG = T_SLEW_PAIR / N_RUDDER_PER_DEG_VC
# one gimbal broadside at V_C while the other is aligned: a yaw couple at the pylon arm
N_MAST_ASYM_VC = (Q_VC * CDA_PYLON - Q_VC * pd26e.CD_MAST_POD * math.pi * R_OFF ** 2) * Y_PYLON
DR_MAST_ASYM_DEG = N_MAST_ASYM_VC / N_RUDDER_PER_DEG_VC
P_ROLL_VC_RAD = math.radians(ROLL_VC[3])
M_GYRO_SLEW = H_SLEW * P_ROLL_VC_RAD           # Nm, gyroscopic couple at the full-aileron roll rate


def control_report():
    print()
    _hr()
    print("5. CONTROL AND CROSSWIND AT THE 26E-LE'S SPEEDS — sd26e's authority functions, with the delta")
    _hr()
    print(f"  {'quantity':<40}{'26E':>9}{'26E-LE':>9}{'delta':>8}   note")
    rows = [
        ("pb/2V at V_C, rad", ROLL_VC_26E[2], ROLL_VC[2], f"floor {sd26e.PB2V_REQ}; speed-free"),
        ("roll rate at V_C, deg/s", ROLL_VC_26E[3], ROLL_VC[3], f"V_C {sd26e.V_CRUISE:.2f} -> {V_CRUISE:.2f}"),
        (f"roll rate at {V_EXIT_FACTOR:.1f} V_S1, deg/s", ROLL_EXIT_26E[3], ROLL_EXIT[3], f"V_S1 {sd26e.V_S1:.2f} -> {V_S1:.2f}"),
        (f"sideslip, {sd26e.V_XWIND_LAUNCH:.0f} m/s xwind at exit, deg", YAW_EXIT_26E[2], YAW_EXIT[2], ""),
        ("rudder to hold it, deg", YAW_EXIT_26E[3], YAW_EXIT[3], f"of {sd26e.DR_MAX:.0f}: {'MET' if XWIND_MET else 'FAILED, as the 26E'}"),
        ("crosswind LIMIT at rail exit, m/s", XWIND_LIMIT_26E, XWIND_LIMIT, "R-SD-XWIND stands (`ops`)"),
    ]
    for name, a, b, note in rows:
        print(f"  {name:<40}{a:9.3f}{b:9.3f}{b - a:+8.3f}   {note}")
    say(f"The authority is the frozen tail's; the deltas are the {MTOW_26E - MTOW:.2f} kg and the speeds, "
        f"nothing else.")
    print(f"  THE GIMBALS AS DISTURBANCES (hand to `dyn`/`fcs`, R-SD-LE-9):")
    print(f"    both gimbals slewing together: {T_SLEW_PAIR:.3f} Nm yaw = {DR_SLEW_PAIR_DEG:.3f} deg of rudder at V_C "
          f"({N_RUDDER_PER_DEG_VC:.1f} Nm/deg)")
    print(f"    one pod broadside, one aligned, at V_C: {N_MAST_ASYM_VC:.2f} Nm yaw = {DR_MAST_ASYM_DEG:.2f} deg of rudder")
    print(f"    gyroscopic couple of a slewing triplet at the full-aileron roll rate: {M_GYRO_SLEW * 1000:.1f} mNm")
    say(f"None of these is a structural case; the broadside asymmetry is the one the autopilot will notice.")


# ─────────────────────────────────────────────── 6. recovery at the EW-fit mass, no ball
PACK_G_LAND = pd26e.CAT_G_MAX     # g the pack may see: the frame's own allowable on the
#                                   pack (the catapult rule's basis, CAT_G_MAX) — CITED;
#                                   install's crash-retention basis is the 9 g crash,
#                                   not a landing figure
S_CANOPY = sd26e.canopy_area(m=MTOW)                    # the mountain field, as the 26E's
S_CANOPY_26E = sd26e.canopy_area()
D_CANOPY = math.sqrt(4 * S_CANOPY / math.pi)
F_OPEN_MAX = sd26e.opening_shock(S_CANOPY, V=V_D)       # infinite-mass bound at the new V_D
F_OPEN_MAX_26E = sd26e.opening_shock(S_CANOPY_26E)
N_OPEN = F_OPEN_MAX / (MTOW * G0)
N_OPEN_26E = F_OPEN_MAX_26E / (MTOW_26E * G0)


def full_open_speed(S_c, m, n_allow):
    """The EAS at which a full-open deployment just reaches n_allow — bisection on
    sd26e.opening_shock (the 26E prints the closed form; this inverts the function)."""
    target = n_allow * m * G0
    lo, hi = 0.0, V_D * 4
    for _ in range(80):
        mid = (lo + hi) / 2
        if sd26e.opening_shock(S_c, V=mid) > target:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


V_OPEN_OK = full_open_speed(S_CANOPY, MTOW, N_LIMIT_POS)
V_OPEN_OK_26E = full_open_speed(S_CANOPY_26E, MTOW_26E, sd26e.N_LIMIT_POS)
REEF_REQUIRED = V_OPEN_OK < V_TRIM_SLOWEST_FACTOR * V_S1   # the 26E's own flyability rule (1.1 Vs)
AIRBAG_STROKE = sd26e.airbag_stroke(g_allow=PACK_G_LAND)
AIRBAG_STROKE_26E = sd26e.airbag_stroke()               # at the turret's GIMBAL_G_LAND
TURRET_PROUD = pd26e.GIMBAL_EXPOSED * pd26e.GIMBAL_D    # m, what the 26E held off the ground
H_CONTACT_LE = AIRBAG_STROKE                            # the pod held this high at contact
H_CONTACT_26E = AIRBAG_STROKE_26E + TURRET_PROUD
E_LAND = MTOW * pd26e.RECOVERY_SINK_V ** 2 / 2
P_FWD_TRAY_LAND_ULT = PACK_G_LAND * SF_ULT * M_FWD_TRAY * G0
P_MAIN_PACK_LAND_ULT = PACK_G_LAND * SF_ULT * pd26e.PACK_MASS * G0
# ROLLED TOUCHDOWN GEOMETRY: with the bag stroked the aircraft settles on its lowest
# point. The 26E's lowest point was the turret ball; the 26E-LE's is the belly. The roll
# angle at which a wing-hung item touches is atan((z_item - z_lowest) / y_item).
Z_BELLY = -pd26e.D_POD_EQ / 2                            # m, pod belly at the max section
Z_LOWEST_26E = Z_BELLY - TURRET_PROUD                    # the ball's bottom
Z_LOWEST_LE = Z_BELLY                                    # flush panel: the belly itself
Z_MAST_POD_BOTTOM = MAST_ROW[3] - pd26e.MAST_GIMBAL_D / 2   # pod centroid at the row's z — ASSUMED
Z_WING_LOWER_ROOT = pd26e.D_POD_EQ / 2                   # the wing sits on the pod crown — ASSUMED (loft)
Z_WING_LOWER_TIP = Z_WING_LOWER_ROOT + (B / 2) * math.tan(math.radians(pd26e.DIHEDRAL))
Z_MAST_TIP_DOWN = MAST_ROW[3] - pd26e.MAST_L * math.sin(math.radians(45))   # a mast at el -45 deg (F.7A)


def roll_to_strike(z_item, y_item, z_lowest):
    return math.degrees(math.atan2(z_item - z_lowest, y_item))


ROLL_STRIKE_POD_LE = roll_to_strike(Z_MAST_POD_BOTTOM, Y_PYLON, Z_LOWEST_LE)
ROLL_STRIKE_TIP_LE = roll_to_strike(Z_WING_LOWER_TIP, B / 2, Z_LOWEST_LE)
ROLL_STRIKE_POD_26E = roll_to_strike(Z_MAST_POD_BOTTOM, Y_PYLON, Z_LOWEST_26E)
ROLL_STRIKE_TIP_26E = roll_to_strike(Z_WING_LOWER_TIP, B / 2, Z_LOWEST_26E)
POD_STRIKES_FIRST_LE = ROLL_STRIKE_POD_LE < ROLL_STRIKE_TIP_LE
MAST_BELOW_BELLY_AT_EL45 = Z_MAST_TIP_DOWN < Z_LOWEST_LE


def recovery_report():
    print()
    _hr()
    print("6. RECOVERY AT THE EW-FIT MASS — the 26E's canopy family, no proud turret ball")
    _hr()
    print(f"  {'quantity':<40}{'26E':>9}{'26E-LE':>9}   basis")
    rows = [
        (f"canopy S_o, {pd26e.RECOVERY_SINK_V:.1f} m/s, mountain field, m^2", S_CANOPY_26E, S_CANOPY,
         f"canopy_area(m), linear: {MTOW / MTOW_26E - 1:+.2%}"),
        ("canopy D_o, m", math.sqrt(4 * S_CANOPY_26E / math.pi), D_CANOPY, "cross, C_D " + f"{sd26e.CD_CANOPY}"),
        ("full-open shock at V_D, kN (inf. mass)", F_OPEN_MAX_26E / 1000, F_OPEN_MAX / 1000,
         f"V_D {sd26e.V_D:.2f} -> {V_D:.2f}"),
        ("  as a load factor, g", N_OPEN_26E, N_OPEN,
         f"wing limit {N_LIMIT_POS:.2f} g: {'FAILED' if N_OPEN > N_LIMIT_POS else 'met'}"),
        ("full-open speed at n_limit, m/s EAS", V_OPEN_OK_26E, V_OPEN_OK,
         f"{V_OPEN_OK / V_S1:.2f} V_S1: {'REEF (R-SD-REEF)' if REEF_REQUIRED else 'flyable'}"),
        ("airbag stroke, mm", AIRBAG_STROKE_26E * 1000, AIRBAG_STROKE * 1000,
         f"{PACK_G_LAND:.0f} g on the PACK, not the turret"),
        ("pod height at bag contact, mm", H_CONTACT_26E * 1000, H_CONTACT_LE * 1000,
         f"no ball: {-(H_CONTACT_LE - H_CONTACT_26E) * 1000:.0f} mm less bag height"),
        ("landing energy, J", MTOW_26E * pd26e.RECOVERY_SINK_V ** 2 / 2, E_LAND, "a LIMIT load, x" + f"{SF_ULT}"),
    ]
    for name, a, b, why in rows:
        print(f"  {name:<40}{a:9.2f}{b:9.2f}   {why}")
    say(f"THE GOVERNING LANDING LIMIT is no longer a dewar: it is the cells. The pack's allowable is the frame's "
        f"own {PACK_G_LAND:.0f} g (CAT_G_MAX, the catapult rule's basis; ASSUMED there, CITED here). At "
        f"{PACK_G_LAND:.0f} g x {SF_ULT}: main pack {P_MAIN_PACK_LAND_ULT:.0f} N on its retention, forward tray "
        f"{P_FWD_TRAY_LAND_ULT:.0f} N on the bulkhead ({P_FWD_TRAY_LAND_ULT * TRAY_ARM:.1f} Nm). R-SD-LE-10 gives "
        f"`rec` the stroke ({AIRBAG_STROKE * 1000:.0f} mm at {sd26e.AIRBAG_ETA} efficiency), the contact plane "
        f"(the belly) and the g.")
    print()
    say(f"ROLLED TOUCHDOWN — what touches first once the bag has stroked (geometry from the frame's stations). "
        f"Lowest point: 26E the ball at z {Z_LOWEST_26E * 1000:+.0f} mm; 26E-LE the belly at z "
        f"{Z_LOWEST_LE * 1000:+.0f} mm. Mast pod bottom z {Z_MAST_POD_BOTTOM * 1000:+.0f} mm at y {Y_PYLON:.2f} m; "
        f"wing lower surface at the tip z {Z_WING_LOWER_TIP * 1000:+.0f} mm at y {B / 2:.2f} m "
        f"({pd26e.DIHEDRAL:.0f} deg dihedral from the pod crown, ASSUMED placement).")
    print(f"  {'roll to first contact, deg':<40}{'26E':>9}{'26E-LE':>9}")
    print(f"  {'mast-gimbal pod':<40}{ROLL_STRIKE_POD_26E:9.1f}{ROLL_STRIKE_POD_LE:9.1f}")
    print(f"  {'wing tip':<40}{ROLL_STRIKE_TIP_26E:9.1f}{ROLL_STRIKE_TIP_LE:9.1f}")
    say(f"-> on the 26E-LE the MAST POD touches first, at {ROLL_STRIKE_POD_LE:.1f} deg of roll "
        f"({'before' if POD_STRIKES_FIRST_LE else 'after'} the tip at {ROLL_STRIKE_TIP_LE:.1f}); the 26E's ball "
        f"bought {ROLL_STRIKE_POD_26E - ROLL_STRIKE_POD_LE:.1f} deg of roll margin the EW fit no longer has. Under a "
        f"swinging canopy this is a routine landing, not an upset. Hence R-SD-LE-3 (the pylon is a fuse) and "
        f"R-SD-LE-11: masts stowed at el 0 before deployment — a mast at el -45 deg reaches z "
        f"{Z_MAST_TIP_DOWN * 1000:+.0f} mm, {'BELOW' if MAST_BELOW_BELLY_AT_EL45 else 'above'} the belly, and would "
        f"be the first thing to touch on a level landing. R-SD-REEF, R-SD-REC-MASS and the minimum deployment "
        f"height stay `rec`'s, as on the 26E.")


# ───────────────────────────────────────────────── 7. aeroelastic and inertia hand-offs
FLUTTER_SPEED_FACTOR = 1.2        # V_flutter >= 1.2 V_D — CITED USAR.629 / CS-VLA 629
V_FLUT_REQ = FLUTTER_SPEED_FACTOR * V_D
V_FLUT_REQ_26E = FLUTTER_SPEED_FACTOR * sd26e.V_D
# the frozen box: Bredt GJ and strip-theory divergence as sd26e prints them, same web


def _box_gj_root():
    """The 26E's root GJ exactly as sd26e.aeroelastic_report builds it (web-thickness
    skins, Bredt, 40 % chord box) — re-read from the frozen spar, not re-sized."""
    c = sd26e.chord_planform(0.0)
    h = SPAR["h"]
    w = (2 / 5) * c                         # the 26E's 40 % chord box (its own ASSUMED)
    A = h * w
    return 4 * A * A * sd26e.G_WEB * SPAR["t_web"] / (2 * (h + w))


GJ_ROOT = _box_gj_root()
E_AC_EA = MAC / 10                          # the 26E's e = 0.10 MAC (its own ASSUMED)
Q_DIV = math.pi ** 2 * GJ_ROOT / (4 * (B / 2) ** 2 * MAC * E_AC_EA * pd26e.wing_lift_slope())
V_DIV = math.sqrt(2 * Q_DIV / RHO_SL)
# nose pitch inertia about the CG: what the swap takes out and puts in (hand to `dyn`)
X_CG_26E = pd26e.statement()[1]
X_CG_LE = pd.X_CG
I_NOSE_OUT = (pd.M_TURRET_OUT * (X_CG_26E - pd.X_TURRET_OUT) ** 2
              + pd.M_STARLINK_OUT * (X_CG_26E - pd.X_STARLINK_OUT) ** 2)
I_NOSE_IN = sum(m * (X_CG_LE - x) ** 2 for n, m, x, z, b in pd.MASS_ITEMS
                if n.startswith(("forward pack", "EW SDR", "turret-well", "cluster coax")))


def aeroelastic_report():
    print()
    _hr()
    print("7. AEROELASTIC REQUIREMENTS AT THE NEW V_D — hand to `flutter` and `dyn`")
    _hr()
    say(f"frozen box GJ at root {GJ_ROOT:,.0f} Nm^2; strip-theory divergence {V_DIV:.1f} m/s EAS vs "
        f"{FLUTTER_SPEED_FACTOR:.1f} V_D {V_FLUT_REQ:.1f} -> {'MET' if V_DIV >= V_FLUT_REQ else 'FAILED'} (crude; "
        f"`flutter` computes it).")
    say(f"R-SD-LE-12: V_flutter >= {FLUTTER_SPEED_FACTOR:.1f} V_D = {V_FLUT_REQ:.2f} m/s EAS (26E "
        f"{V_FLUT_REQ_26E:.2f}, {V_FLUT_REQ - V_FLUT_REQ_26E:+.2f}), all surfaces mass-balanced, with the mast pods "
        f"as {M_PYLON:.2f} kg point masses at {Y_PYLON / (B / 2):.0%} semi-span and I_slew {I_SLEW * 1000:.2f} g m^2 "
        f"about a vertical axis — the same pods the 26E carried: the wing's flutter case is the 26E's. R-SD-GVT-1 "
        f"stands (four modes before flight).")
    say(f"nose pitch inertia about the CG: out {I_NOSE_OUT:.2f} kg m^2 (turret + Starlink), in {I_NOSE_IN:.2f} "
        f"kg m^2 (module, core, panel, coax): {I_NOSE_IN - I_NOSE_OUT:+.2f} kg m^2 on the pod's pitch mode — `dyn` "
        f"composes the full tensor; the booms' f1 {BOOM_26E['f1']:.1f} Hz is unchanged.")


# ───────────────────────────────────────────────────── 8. the delta against the 26E
DELTA_ROWS = [
    ("MTOW, kg", MTOW_26E, MTOW, "swap, mass-matched (pd)"),
    ("V_C EAS, m/s", sd26e.V_CRUISE, V_CRUISE, "derived cruise, 1,500 m"),
    ("V_Cmax, m/s EAS", sd26e.V_CMAX, V_CMAX, f"{V_CMAX_FACTOR:.2f} V_C"),
    ("V_D, m/s EAS", sd26e.V_D, V_D, "V_Cmax / 0.9"),
    ("V_S1, m/s EAS", sd26e.V_S1, V_S1, "mass"),
    ("V_A, m/s EAS", sd26e.V_A, V_A, "mass"),
    ("n limit positive, g", sd26e.N_LIMIT_POS, N_LIMIT_POS, "gust V_Cmax; lighter: +g"),
    ("n limit negative, g", sd26e.N_LIMIT_NEG, N_LIMIT_NEG, "gust floor"),
    ("root moment ult, Nm (governing)", M_ROOT_ULT_26E, M_ROOT_ULT_GOV, "masts-off fit governs"),
    ("root shear, ultimate, N", V_ROOT_ULT_26E, V_ROOT_ULT_GOV, ""),
    ("cap stress MS", WING_MARGINS_26E["cap"], WING_MARGINS["cap"], "frozen spar"),
    ("web shear MS (vs buckling)", WING_MARGINS_26E["web_buckle"], WING_MARGINS["web_buckle"], "frozen web"),
    ("tip deflection MS at limit", WING_MARGINS_26E["defl"], WING_MARGINS["defl"], "frozen cap"),
    ("root lug bearing MS", sd26e.SIG_BRG_WET / BRG_ROOT_26E - 1, MS_ROOT_BRG, "frozen lug"),
    ("catapult shoe ultimate, kN", P_SHOE_ULT_26E / 1000, P_SHOE_ULT_LE / 1000, "corner peak g x mass"),
    ("tail ultimate load, N", P_TAIL_ULT_26E, P_TAIL_ULT_LE, "V_Cmax, n, mass"),
    ("boom stress MS", MS_BOOM_26E, MS_BOOM_LE, "frozen tube"),
    ("pylon vertical ult, N", sd26e.N_LIMIT_POS * SF_ULT * M_PYLON * G0, P_PYLON_V_ULT, "same pod, new n"),
    ("pylon slew torque, Nm", 0.0, T_SLEW, "NEW: F.7A 3 rad/s slew"),
    ("nose item under crash, kg", pd.M_TURRET_OUT, M_FWD_TRAY, "turret -> tray, new path"),
    ("CG forward limit, % MAC", sd26e.CG_FWD, CG_FWD, "what is fitted"),
    ("CG aft limit, % MAC", sd26e.CG_AFT, CG_AFT, "no turret; strings fwd"),
    ("neutral point, % MAC", sd26e.neutral_point()[0], X_NP, "same pod, same tail"),
    ("full-set elevator at V_C, deg", DE_FULL_VC_26E, DE_FULL_VC, "frozen i_t"),
    ("worst trim elevator, deg", DE_TRIM_WORST_26E, DE_TRIM_WORST, "both at 1.1 Vs, all fits"),
    ("trim drag at cruise, dCD", CD_TRIM_CRUISE_26E, CD_TRIM_CRUISE, "EXPORT CD_TRIM_CRUISE"),
    ("roll rate at V_C, deg/s", ROLL_VC_26E[3], ROLL_VC[3], ""),
    ("crosswind limit at exit, m/s", XWIND_LIMIT_26E, XWIND_LIMIT, "R-SD-XWIND stands"),
    ("canopy S_o, m^2", S_CANOPY_26E, S_CANOPY, "mass"),
    ("full-open shock at V_D, kN", F_OPEN_MAX_26E / 1000, F_OPEN_MAX / 1000, "V_D, S_o"),
    ("airbag stroke, mm", AIRBAG_STROKE_26E * 1000, AIRBAG_STROKE * 1000, "6 g on the pack, no ball"),
    ("pod height at bag contact, mm", H_CONTACT_26E * 1000, H_CONTACT_LE * 1000, "no proud ball"),
    ("roll to mast-pod strike, deg", ROLL_STRIKE_POD_26E, ROLL_STRIKE_POD_LE, "belly is the low point"),
    ("1.2 V_D for flutter, m/s EAS", V_FLUT_REQ_26E, V_FLUT_REQ, ""),
]


def delta_report():
    print()
    _hr()
    print("8. DELTA AGAINST THE 26E — every figure above, 26E live from fischer26e_sd, 26E-LE, cause")
    _hr()
    print(f"  {'quantity':<36}{'26E (frozen)':>12}{'26E-LE':>10}{'delta':>9}   cause")
    for name, a, b, cause in DELTA_ROWS:
        if "% MAC" in name:
            fa, fb, fd = f"{a:12.2%}", f"{b:10.2%}", f"{b - a:+9.2%}"
        elif " MS" in name:
            fa, fb, fd = f"{a:12.3f}", f"{b:10.3f}", f"{b - a:+9.3f}"
        elif "dCD" in name:
            fa, fb, fd = f"{a:12.5f}", f"{b:10.5f}", f"{b - a:+9.5f}"
        else:
            fa, fb, fd = f"{a:12.2f}", f"{b:10.2f}", f"{b - a:+9.2f}"
        print(f"  {name[:35]:<36}{fa}{fb}{fd}   {cause[:24]}")
    print()
    say(f"COMMON PARTS confirmed by this layer: wing, spar, root lug, catapult shoe, tail, booms, tailplane "
        f"incidence, canopy family (re-sized by mass only). CHANGED or NEW: pylon qualification (slew, fuse), DOM "
        f"doubler, forward tray, closure panel, airbag height, gimbal stow interlock, CD_TRIM_CRUISE.")


# ───────────────────────────────────────────────────────── 9. requirements issued
REQUIREMENTS = [
    ("R-SD-LE-1", f"The frozen wing holds at the EW fit: least strength margin "
                  f"{min(STRENGTH_MARGINS.values()):+.3f} ({min(STRENGTH_MARGINS, key=STRENGTH_MARGINS.get)}) on "
                  f"the governing fit '{WING_GOV['name'][:28]}' at {M_ROOT_ULT_GOV:.0f} Nm; tip at "
                  f"{DEFL_LE_FULL * 1000:.1f} mm against the {DEFL_ALLOW * 1000:.1f} mm target; no laminate change. "
                  f"`lam` re-reads its 26E wing unchanged."),
    ("R-SD-LE-2", f"`lam` qualifies the mast-gimbal hardpoint to: {P_PYLON_V_ULT:.0f} N down (flight ult), "
                  f"{P_PYLON_X_CRASH:.0f} N fwd + {M_PYLON_DROP_CRASH:.1f} Nm (crash), {D_PYLON_VD_ULT:.1f} N drag at V_D, "
                  f"{T_SLEW * SF_ULT:.2f} Nm slew torque (ult)."),
    ("R-SD-LE-3", f"The pylon-to-wing joint is a designed FUSE: releases upward between {FUSE_LO:.0f} and {FUSE_HI:.0f} N "
                  f"(1.0-2.0 x flight ult), so a mast-pod ground strike at {ROLL_STRIKE_POD_LE:.1f} deg roll does not "
                  f"damage the wing pad. Drop-tested."),
    ("R-SD-LE-4", f"DOM: (a) a bonded doubler under the {DOM_BOLTS} x M{DOM_BOLT_D_MM} base, face pull-through >= "
                  f"{T_DOM_BOLT * SF_ATT:.0f} N per bolt; (b) `rec` proves the canopy bridle clears the DOM "
                  f"{pd26e.X_DOME - pd26e.X_REC:.2f} m behind the hatch at deployment."),
    ("R-SD-LE-5", f"Forward tray ({M_FWD_TRAY:.2f} kg: module + core) hangs from the gimbal bulkhead at x "
                  f"{X_KEEL_BULKHEAD:.3f} m, {TRAY_ARM * 1000:.0f} mm cantilever: {P_TRAY_FWD:.0f} N fwd + {M_TRAY_ROOT_FWD:.0f} Nm, "
                  f"{P_TRAY_DOWN:.0f} N down + {M_TRAY_ROOT_DOWN:.0f} Nm, {P_TRAY_SIDE:.0f} N side (ult); bears on "
                  f"neither shell nor panel. `install`/`lam`; sled or analysis."),
    ("R-SD-LE-6", f"Launch fatigue, new path: {P_TRAY_LAUNCH:.0f} N aft per launch on the tray ({N_RAIL_PEAK:.2f} g "
                  f"corner peak); the main pack's {P_MAIN_PACK_LAUNCH:.0f} N (26E R-SD-SHOE-1) stands. `ops` states "
                  f"the launch count; `install` the spectrum."),
    ("R-SD-LE-7", f"Closure panel: proof to {P_PANEL_ULT:.0f} Pa both ways ({F_PANEL_ULT:.0f} N, {PANEL_FASTENERS} "
                  f"fasteners), framed to the bulkhead, carrying the nose crush block's landing reaction `rec` "
                  f"computes; flush to the OML."),
    ("R-SD-LE-8", f"`prop`/`mass` carry CD_TRIM_CRUISE {CD_TRIM_CRUISE:.5f} ({DP_TRIM_W:+.0f} W, {DT_TRIM_H * 60:+.1f} min); "
                  f"a {I_TAIL_SHIM_DEG:+.2f} deg tail shim (i_t {I_TAIL_ZERO_LE:.2f}) is the priced option "
                  f"({TRIM_CRUISE_SHIM['dCD']:.5f}); `fcs` carries {DE_FULL_VC:+.2f} deg steady elevator."),
    ("R-SD-LE-9", f"`dyn`/`fcs`: gimbal disturbances — {T_SLEW_PAIR:.3f} Nm yaw (pair slewing), {N_MAST_ASYM_VC:.2f} Nm "
                  f"yaw (one pod broadside at V_C) = {DR_MAST_ASYM_DEG:.2f} deg rudder; gyro {M_GYRO_SLEW * 1000:.1f} mNm."),
    ("R-SD-LE-10", f"`rec`: airbag stroke >= {AIRBAG_STROKE * 1000:.0f} mm at {sd26e.AIRBAG_ETA} efficiency onto "
                   f"{PACK_G_LAND:.0f} g (pack), contact plane = belly (held {H_CONTACT_LE * 1000:.0f} mm up, 26E "
                   f"{H_CONTACT_26E * 1000:.0f}); canopy S_o {S_CANOPY:.2f} m^2; reefing as R-SD-REEF."),
    ("R-SD-LE-11", f"Gimbal stow interlock before deployment: az aft, el 0 (a mast at el -45 reaches z "
                   f"{Z_MAST_TIP_DOWN * 1000:+.0f} mm, below the belly at {Z_LOWEST_LE * 1000:+.0f}); `fcs`/`ops`."),
    ("R-SD-LE-12", f"`flutter`: V_flutter >= {V_FLUT_REQ:.2f} m/s EAS (1.2 V_D), mast pods as {M_PYLON:.2f} kg at "
                   f"{Y_PYLON:.2f} m; R-SD-GVT-1 stands."),
]


def requirements_report():
    print()
    _hr()
    print("9. REQUIREMENTS ISSUED BY THIS LAYER (R-SD-LE-n) — each with its acceptance number")
    _hr()
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<12}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 14 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)
    say("The 26E's R-SD-NP, R-SD-SHOE-1, R-SD-PACK-1, R-SD-BOOM, R-SD-FLUT-1, R-SD-GVT-1, R-SD-REEF, R-SD-XWIND "
        "and R-SD-REC-MASS all stand on the common parts; R-SD-GIMBAL-LAND is RETIRED (no turret) and replaced "
        "by R-SD-LE-3 / R-SD-LE-10 / R-SD-LE-11.")


# ═══════════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_sd selfcheck {n}: {msg}")

    tol = 1e-9
    # 1. the frame is upstream: nothing retyped, MTOW bound to layer 1
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    ok(MTOW <= MTOW_26E + tol, "the EW fit is heavier than the 26E: its load cases no longer bound this one")
    ok(SF_ULT == sd26e.SF_ULT and I_TAIL_DEG == sd26e.I_TAIL_DEG, "SF_ULT / I_TAIL_DEG not the frozen ones")
    ok(abs(V_D_OVER_VCMAX * sd26e.V_CMAX - sd26e.V_D) < tol, "V_D ratio does not read back")
    # 2. REGRESSION: the 26E's functions at the 26E's mass and V_C reproduce sd26e's numbers
    ok(abs(ENV_26E["n_pos"] - sd26e.N_LIMIT_POS) < tol, "V-n regression: n_pos")
    ok(abs(ENV_26E["n_neg"] - sd26e.N_LIMIT_NEG) < tol, "V-n regression: n_neg")
    ok(abs(ENV_26E["VD"] - sd26e.V_D) < tol and abs(ENV_26E["VCmax"] - sd26e.V_CMAX) < tol, "V-n regression: speeds")
    ok(abs(ENV_26E["Vs"] - sd26e.V_S1) < tol and abs(ENV_26E["VA"] - sd26e.V_A) < tol, "V-n regression: Vs, VA")
    ok(abs(ENV_26E["n_att_neg"] - sd26e.N_ATTAINABLE_NEG) < tol, "V-n regression: attainable negative")
    ok(abs(wing_loads(sd26e.N_LIMIT_POS * SF_ULT, MTOW_26E)[3][0] - M_ROOT_ULT_26E) < tol,
       "loads regression: root moment at the 26E's inputs")
    ok(abs(sd26e.canopy_area(m=MTOW_26E) - S_CANOPY_26E) < tol, "canopy regression")
    ok(abs(tail_incidence_zero_elevator(CG_MID_26E, MTOW_26E, sd26e.V_CRUISE)
           - sd26e.tail_incidence_for_zero_elevator()) < 1e-6, "tail-incidence wrapper regression")
    ok(abs(TRIM_CRUISE_26E_MID["de"] - sd26e.trim(CG_MID_26E)[2]) < tol, "trim regression at the 26E mid CG")
    ok(abs(SPAR["A_cap"] - sd26e.spar_size(*[sd26e.spanwise_loads(sd26e.N_LIMIT_POS * SF_ULT)[i][0]
                                            for i in (3, 2)])["A_cap"]) < 1e-15, "the spar is the frozen spar")
    ok(abs(DEFL_26E - sd26e.DEFL_LIMIT * B / 2) / (sd26e.DEFL_LIMIT * B / 2) < 1e-3,
       "the frozen cap reproduces the 26E's deflection target")
    ok(abs(P_SHOE_ULT_26E - SF_ULT * sd26e.A_RAIL_SHOE * MTOW_26E * G0) < tol, "shoe regression")
    # 3. envelope: ordering, limit < ultimate, signs, limiting cases
    ok(V_S1 < V_CRUISE < V_CMAX < V_D and V_A > V_S1, "speed ordering")
    ok(N_LIMIT_POS >= sd26e.N_LIMIT_MANOEUVRE and N_ULT_POS > N_LIMIT_POS, "limit below ultimate, above the floor")
    ok(N_LIMIT_NEG <= sd26e.N_LIMIT_NEG_MIN and N_LIMIT_NEG >= ENV["n_att_neg"] - tol, "negative factor bounds")
    g = ENV["gusts"]["VC"]
    ok(0 < g[2] < 1 and abs((g[0] - 1) + (g[1] - 1)) < 1e-12, "gust symmetric about 1 g")
    ok(sd26e.gust_n(0.0, sd26e.UDE_VC, MTOW)[0] == 1.0, "zero speed -> 1 g")
    ok(limit_factors(M_LIGHTEST, V_CRUISE)["n_pos"] >= N_LIMIT_POS - tol, "a lighter fit pulls at least as much g")
    ok(limit_factors(MTOW / 2, V_CRUISE)["n_pos"] > N_LIMIT_POS, "half the mass pulls more g")
    ok(wing_loads(limit_factors(MTOW / 2, V_CRUISE)["n_pos"], MTOW / 2)[3][0] < M_ROOT_LIM,
       "half the mass at its own gust g loads the root less")
    ok((N_LIMIT_POS > ENV_26E["n_pos"]) == (MTOW < MTOW_26E) or abs(V_CRUISE - sd26e.V_CRUISE) > 0.05,
       "the gust-g sign follows the mass unless V_C moved")
    # 4. wing loads and margins: printed = asserted
    ok(M_ROOT_ULT_NOMAST > M_ROOT_ULT, "the mast relief does not reduce the root moment")
    ys, w, sh, mo = wing_loads(1.0)
    ok(abs(sh[0] - (MTOW * G0 / 2 - M_WING * G0 / 2 - M_PYLON * G0)) < 1.0,
       "root shear at 1 g = half the relieved weight less the hung mass")
    ok(all(mo[i] >= mo[i + 1] - tol for i in range(len(mo) - 1)), "moment monotone inboard")
    ok(wing_loads(2)[3][0] > wing_loads(1)[3][0], "moment grows with n")
    ok(WING_GOV["M_ult"] >= max(c["M_ult"] for c in WING_CASES) - tol, "the governing case is the max")
    ok(abs(MS_CAP - (SIG_C_UD / cap_stress(M_ROOT_ULT_GOV) - 1)) < tol, "cap margin printed = asserted")
    ok(abs(MS_DEFL - (DEFL_ALLOW / tip_deflection_frozen_cap(
        wing_loads(WING_GOV["n"], WING_GOV["m"], WING_GOV["masts"])[3]) - 1)) < tol,
       "deflection margin printed = asserted")
    ok(abs(tip_deflection_frozen_cap(LOADS_26E_LIM[3]) - DEFL_26E) < 1e-12,
       "the frozen-cap integral reproduces sd26e.tip_deflection on the 26E's own loads")
    ok(abs(tip_deflection_frozen_cap(LOADS_26E_LIM[3], 2 * SPAR["A_cap"]) - sd26e.tip_deflection(2 * SPAR["A_cap"]))
       < 1e-12, "and at twice the cap")
    ok(UPSTREAM_GOV["M_ult"] > M_ROOT_ULT_26E, "the 26E's own masts-off fit is its harder wing case (upstream finding)")
    ok(WING_HOLDS == (min(WING_MARGINS.values()) >= 0.0), "the wing verdict matches its margins")
    ok(abs(tip_deflection_frozen_cap([2 * M for M in LOADS_LIM[3]]) - 2 * DEFL_LE_FULL) < 1e-12,
       "deflection is linear in the moment")
    ok(cap_stress(2 * M_ROOT_ULT_GOV) == 2 * SIG_CAP_LE, "cap stress linear in moment")
    # 5. joints
    ok(T_SLEW > 0 and abs(ALPHA_SLEW - 2 * OMEGA_SLEW * 1000 / T_SLEW_RAMP_MS) < tol, "slew torque build-up")
    ok(I_MASTS > I_POD_ROT, "the masts, not the pod, carry the slew inertia")
    ok(PYLON_GOV["interaction"] >= PYLON_FLIGHT["interaction"] - tol, "the governing pylon case is the worse one")
    ok(MS_PYLON == min(PYLON_GOV["ms_shear"], PYLON_GOV["ms_tension"], PYLON_GOV["ms_brg"]), "pylon MS printed = asserted")
    ok(0 < SLEW_SHARE_OF_BOLT_SHEAR < 1, "slew is a minor share of the bolt shear")
    ok(FUSE_LO < FUSE_HI and FUSE_LO >= P_PYLON_V_ULT - tol, "fuse band above the flight ultimate")
    ok(P_TRAY_FWD > P_TRAY_LAUNCH > 0 and P_TRAY_FWD > P_TRAY_DOWN > P_TRAY_SIDE, "tray case ordering")
    ok(TRAY_ARM > 0, "the tray IS ahead of the keel bulkhead (else the load path finding is void)")
    ok(abs(P_MAIN_PACK_LAUNCH / P_MAIN_PACK_LAUNCH_26E - (N_RAIL_PEAK / sd26e.A_RAIL_SHOE)) < tol, "shoe-path scaling")
    ok(abs(F_PANEL_FASTENER * PANEL_FASTENERS - F_PANEL_ULT) < tol, "panel fastener share")
    ok(P_PANEL_ULT == SF_ULT * P_PANEL_LIM and F_PANEL_ULT < P_PANEL_CRASH_DOWN, "panel: air load below the crash load")
    ok((MS_SHOE_VS_FROZEN >= 0) == (P_SHOE_ULT_LE <= P_SHOE_ULT_26E), "shoe margin sign")
    ok(ROOT_ATT_FACTOR_MET == (sd26e.SIG_BRG_WET / BRG_ROOT_LE >= SF_ATT), "root lug verdict matches")
    ok(abs(SIG_BOOM_LE / BOOM_26E["sig"] - P_TAIL_ULT_LE / P_TAIL_ULT_26E) < tol, "boom stress scales with load")
    # 6. stability and trim
    ok(SM_GATES_MET, "static margin gates")
    sweep = [trim_at(cg, MTOW, V_CRUISE)[2] for cg in sorted((CG_FWD, CG_FULL, CG_MID, CG_AFT))]
    ok(all(sweep[i] < sweep[i + 1] for i in range(len(sweep) - 1)), "trim is monotone in CG (fwd needs more nose-up)")
    ok(abs(trim_at(CG_FULL, MTOW, V_CRUISE)[1] - TRIM_CRUISE["CL_t"]) < tol, "trim drag uses the same trim")
    ok(abs(sd26e.trim(CG_FULL, V=V_CRUISE, i_t_deg=I_TAIL_ZERO_LE, m=MTOW)[2]) < 1e-6, "shim zeroes the elevator")
    ok(abs(TRIM_CRUISE_SHIM["cd_de"]) < 1e-12, "no elevator drag at zero elevator")
    ok(abs(TRIM_CRUISE["dCD"] - (TRIM_CRUISE["cdi_w"] + TRIM_CRUISE["cdi_t"] + TRIM_CRUISE["cd_de"])) < tol,
       "trim drag sums")
    ok((TRIM_CRUISE["CL_t"] < 0) == (TRIM_CRUISE["cdi_w"] > 0), "a download makes the wing work harder")
    ok(TRIM_CRUISE["LD_trim"] < TRIM_CRUISE["LD_ref"] if CD_TRIM_CRUISE > 0 else True, "trimmed L/D below untrimmed")
    ok(abs(TRIM_CRUISE["LD_ref"] - pd.LD_CRUISE) / pd.LD_CRUISE < 0.01, "the untrimmed polar is layer 1's cruise")
    ok(abs(DP_TRIM_W / P_PROP_CRUISE_W - CD_TRIM_CRUISE / TRIM_CRUISE["CD_ref"]) < tol, "power penalty scales with CD")
    ok(TRIM_MET == (DE_TRIM_WORST <= DE_TRIM_AVAIL), "trim verdict matches")
    # 7. control
    ok(ROLL_VC[2] > 0 and abs(ROLL_VC[2] - ROLL_VC_26E[2]) < tol, "helix angle is speed-independent")
    ok(0 < XWIND_LIMIT < sd26e.V_XWIND_LAUNCH, "crosswind limit computed and below the requirement (a published failure)")
    ok(DR_SLEW_PAIR_DEG < 1.0 and DR_MAST_ASYM_DEG < sd26e.DR_MAX, "gimbal disturbances inside the rudder")
    # 8. recovery
    ok(abs(sd26e.canopy_area(m=2 * MTOW) - 2 * S_CANOPY) < tol, "canopy area scales as m")
    ok(abs(S_CANOPY / S_CANOPY_26E - MTOW / MTOW_26E) < tol, "canopy ratio = mass ratio")
    ok(sd26e.opening_shock(S_CANOPY, V=0.0) == 0.0, "no shock at zero speed")
    ok(abs(sd26e.opening_shock(S_CANOPY, V=V_OPEN_OK) - N_LIMIT_POS * MTOW * G0) < 1e-3, "full-open speed inverts the shock")
    ok(REEF_REQUIRED == (V_OPEN_OK < V_TRIM_SLOWEST_FACTOR * V_S1), "reefing verdict matches")
    ok(abs(AIRBAG_STROKE - AIRBAG_STROKE_26E) < tol or PACK_G_LAND != sd26e.GIMBAL_G_LAND, "stroke follows the g")
    ok(sd26e.airbag_stroke(g_allow=2 * PACK_G_LAND) < AIRBAG_STROKE, "more g allowed -> less stroke")
    ok(abs(H_CONTACT_26E - H_CONTACT_LE - TURRET_PROUD) < tol, "the ball was the only height difference")
    ok(ROLL_STRIKE_POD_LE < ROLL_STRIKE_POD_26E and ROLL_STRIKE_TIP_LE < ROLL_STRIKE_TIP_26E,
       "a lower lowest point reduces both roll margins")
    ok(POD_STRIKES_FIRST_LE == (ROLL_STRIKE_POD_LE < ROLL_STRIKE_TIP_LE), "strike verdict matches")
    ok(roll_to_strike(Z_LOWEST_LE, 1.0, Z_LOWEST_LE) == 0.0, "an item at the lowest point strikes at zero roll")
    # 9. aeroelastic, delta, bookkeeping
    ok(V_FLUT_REQ > V_D and V_DIV > V_FLUT_REQ, "flutter requirement above V_D; crude divergence above it")
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "every requirement carries a number")
    ok(len(ASSUMPTIONS) >= 8, "assumptions listed")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("slew inertia build-up: 3 x 100 g masts as rods pivoted at the pod axis + half the pod mass rotating",
     "F.7A gives the masses, not the layout; `ew` replaces it with the gimbal's drawing"),
    (f"S-curve ramp {T_SLEW_RAMP_MS} ms to the 3 rad/s peak (peak acceleration 2x the ramp mean)",
     "no page states the acceleration; `ew`/`dyn` take it from the gimbal's controller"),
    ("pylon fuse band 1.0-2.0 x the flight vertical ultimate", "a design decision written as a requirement; `lam` sets the pin"),
    ("DOM mount 4 x M4 on the dome base diameter; panel 8 fasteners, 15 mm bonded flange, 10 MPa design lap shear",
     "layout choices; `lam`/`mfg` replace them"),
    ("closure-panel Cp band -0.60 .. +0.40 at V_D", "a belly panel under a round nose at alpha; `loft`/`env` refine"),
    ("pod face 2 mm, A4-70 tensile 700 MPa, ISO 898 stress areas", "class/standard figures, cited inline"),
    ("elevator profile-drag increment 1.1e-4 per deg^2 on the tail area", "Hoerner plain-flap class figure; the one new trim-drag coefficient"),
    ("the pack's landing allowable = the frame's CAT_G_MAX (6 g)", "the catapult rule already assumes it; install's 9 g is the crash, not a landing figure"),
    ("mast pod centred at the mass row's z; wing lower surface on the pod crown with the stated dihedral",
     "loft's stations; the roll-to-strike angles move with them"),
    ("tail-load scaling: gust term ~ V_Cmax, trim term ~ (n-1) m", "sd26e.tail_load_ult has no arguments; its own proportionalities are applied"),
]


def main():
    envelope_report()
    loads_report()
    upstream_report()
    joints_report()
    stability_report()
    control_report()
    recovery_report()
    aeroelastic_report()
    delta_report()
    requirements_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    print()
    _hr()
    print("NOT IN THIS LAYER — the next ones")
    _hr()
    for x in ("the pylon pad and fuse pin, the forward tray, the DOM doubler and the panel laminate (lam, install)",
              "the airbag's integrated landing with the belly as the contact plane and the crush block (rec)",
              "flutter of the frozen wing and tail at the new V_D with the pods as point masses (flutter)",
              "the full inertia tensor, the modes and the gimbal slew as a disturbance (dyn, fcs)",
              "the station power with CD_TRIM_CRUISE on it (prop, mass)",
              "the launch count and spectrum for the tray's fatigue case (ops, install)"):
        say("- " + x)


if __name__ == "__main__":
    main()
