#!/usr/bin/env python3
"""
Fischer 26E — MANUFACTURING PLAN, TOOLING, BOM, COST AND ACCEPTANCE TEST, LAYER 3 (`mfg`)
======================================================================================

The drawing tree, the process sheet for every laminated part with its cure
cycle, the tooling list with masses and costs, the shop-hour build-up, the
12S pack assembly line with its ESD and thermal-runaway precautions, the GD&T
callouts on the interfaces that set how the aircraft flies, the pack-bay
stack-up against the pod's inside width, a costed bill of materials, the unit
cost against the F.7E's "EUR 25,000-45,000", the recurring / non-recurring
split and a 10-unit lot on a stated learning curve, and an acceptance test
procedure in which every line can be failed against a number. Imports layers
1 and 2 (`fischer26e_pd.py`, `fischer26e_sd.py`) and never redefines a number
that exists there. Wave 2: the laminate, loft, recovery, installation, sensor,
propulsion, flutter, environment, systems and operations modules are imported
under guards and the report says which were found.

WHAT THIS IS
------------
The layer that turns the design into a thing a shop can build and a customer
can reject. Every laminated part is taken from `lam`'s ply schedule (plies per
face, core, mass) and given a mould, a layup, a bag and a cure; the shop hours
are built up per operation from those areas and stated rates; the moulds are
sized from the parts they make; the pack is built cell by cell on a line whose
hazards are quantified (the prospective short-circuit current of one parallel
group, the energy on the bench); the interfaces that matter are toleranced
from what they do to the aircraft (a tenth of a degree of tail incidence in
elevator trim); the pack-bay stack-up is closed worst-case and RSS against
`loft`'s inner mould line; the BOM is composed from the wave-1 build-ups
(`lam`, `install`, `rec`, `isr`, `sys`, `env`) with a price band on every row;
and the ATP judges the first article against the numbers the other modules
predict (the proof-load tip deflection against `flutter`'s band, the CG
against `pd.cg_envelope()`, the pack energy against the mission).

RE-BASELINE 2 (2026-09-28)
--------------------------
Layer 1 now sizes the aircraft (`pd.T_ONSTATION_REQ`; rev 3: 1.5 h, pack sized for x 1.05) with the N6 turret
and carries every v1 layer-3 build-up as a cited snapshot. This file is
re-run on it: layer-1 rows are looked up by PREFIX (the wing row lost its
"+ servos"); the turret built and priced is isr's N6 (operator decision,
R-ISR-6 closed; A-14's turret split is gone); the v1 double count of the
motor bulkhead is removed (install owns it; lam's pod row carries one too)
and loft's wing-body fillet is carried (A-14); the servos are dyn's, the
harness is sys's loom plus ops's umbilical, the motor is prop's R-PD-MOTOR
part priced as quote-only. ATP-22 is re-set on the aircraft this BOM
weighs (A-42), the proof-load band is flutter's on this wing, and the root
lug lam now lays is an ATP line. Section `RE-BASELINE 2 CONVERGENCE`
publishes the BOM against `pd.MTOW` row by row and the pack-wall allowance
against the snapshot pd carries from this file.

WHAT THIS IS NOT
----------------
Not a quotation and not the weight statement. Every price is either CITED
with its source and date or an ASSUMED band, and the unit cost is a band, not
a number. The composed MTOW belongs to `mass` (written concurrently and NOT
imported here): the BOM mass below is composed directly from the wave-1
build-ups for the purpose of pricing and weighing the first article, and the
report states its difference from layer 1 row by row; `mass` owns the
reconciliation and the fixed point that follows from it. Nothing here has been
built, weighed or tested; the ATP is written, not run.

METHOD AND SOURCES
------------------
Process: wet layup in female moulds, vacuum bag, room-temperature gel and a
stepped free-of-distortion post-cure in the mould to `lam`'s stress-free
temperature (the step rule — each step at most a fixed rise above the Tg the
previous step produced — is the laminating-resin makers' practice, e.g. the
EPIKOTE MGS L285 TDS, and is ASSUMED in its numbers). Shop hours: an operation
build-up (cut, lay, core, bag, demould, trim, bond, paint, inspect) on ply
area, stated per-unit rates ASSUMED as class figures for a small composite
shop. Learning: the Wright unit-cost curve T_n = T_1 n^b, b = log2(LC).
GD&T: ASME Y14.5-2018 position at MMC with the floating-fastener formula
T = H - F and the fixed-fastener formula T = (H - F)/2. Stack-up: worst case
and root-sum-square (Fortini, *Dimensioning for Interchangeable Manufacture*,
1967). Pack line: ESD control to IEC 61340-5-1; transport of cells at <= 30 %
state of charge per IATA DGR PI 965 (UN3480); insulation resistance to
ISO 6469-1's 100 ohm/V floor for DC circuits. Exchange rate: the ECB euro
reference rate. Prices: cited where a public price exists (named inline),
otherwise an ASSUMED band, marked. Anything assumed rather than derived or
cited is marked ASSUMED in the output and listed at the end.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd

# ───────────────────────────────────────────── wave-1 siblings, guarded
# `mass` is written concurrently and is deliberately NOT imported.
try:
    import fischer26e_lam as lam
    HAVE_LAM = True
except Exception:                                   # pragma: no cover
    lam, HAVE_LAM = None, False
try:
    import fischer26e_loft as loft
    HAVE_LOFT = True
except Exception:                                   # pragma: no cover
    loft, HAVE_LOFT = None, False
try:
    import fischer26e_rec as rec
    HAVE_REC = True
except Exception:                                   # pragma: no cover
    rec, HAVE_REC = None, False
try:
    import fischer26e_install as install
    HAVE_INSTALL = True
except Exception:                                   # pragma: no cover
    install, HAVE_INSTALL = None, False
try:
    import fischer26e_isr as isr
    HAVE_ISR = True
except Exception:                                   # pragma: no cover
    isr, HAVE_ISR = None, False
try:
    import fischer26e_prop as prop
    HAVE_PROP = True
except Exception:                                   # pragma: no cover
    prop, HAVE_PROP = None, False
try:
    import fischer26e_flutter as fl
    HAVE_FLUTTER = True
except Exception:                                   # pragma: no cover
    fl, HAVE_FLUTTER = None, False
try:
    import fischer26e_env as env
    HAVE_ENV = True
except Exception:                                   # pragma: no cover
    env, HAVE_ENV = None, False
try:
    import fischer26e_sys as sysm       # `sys` is the stdlib module's name
    HAVE_SYS = True
except Exception:                                   # pragma: no cover
    sysm, HAVE_SYS = None, False
try:
    import fischer26e_ops as ops
    HAVE_OPS = True
except Exception:                                   # pragma: no cover
    ops, HAVE_OPS = None, False
try:
    import fischer26e_dyn as dyn
    HAVE_DYN = True
except Exception:                                   # pragma: no cover
    dyn, HAVE_DYN = None, False

SIBLINGS = [("lam", HAVE_LAM), ("loft", HAVE_LOFT), ("rec", HAVE_REC),
            ("install", HAVE_INSTALL), ("isr", HAVE_ISR), ("prop", HAVE_PROP),
            ("flutter", HAVE_FLUTTER), ("env", HAVE_ENV), ("sys", HAVE_SYS),
            ("ops", HAVE_OPS), ("dyn", HAVE_DYN)]

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
S = pd.S_REF
B = pd.B_SPAN
SF_ULT = sd.SF_ULT
N_LIMIT_POS = sd.N_LIMIT_POS
N_LIMIT_NEG = sd.N_LIMIT_NEG
PACK = pd.PACK
CELL = PACK["cell"]
N_CELLS = PACK["n"]
LISTING_WIDTH = 96        # columns of the printed listing (house style: 80-96)
PCT = 100.0               # per cent per unit fraction — definition
MM = 1000.0               # mm per m — definition
H_PER_DAY = 24.0          # h per day — definition
MIN_PER_H = 60.0          # min per h — definition


def say(text="", end="\n"):
    """print(), wrapped at LISTING_WIDTH on a space; continuation lines keep
    the indent plus four. Tables are laid out to fit."""
    out = []
    for line in str(text).split("\n"):
        ind = len(line) - len(line.lstrip(" "))
        while len(line) > LISTING_WIDTH:
            cut = line.rfind(" ", ind + 8, LISTING_WIDTH + 1)
            if cut <= ind + 8:
                break
            out.append(line[:cut].rstrip())
            line = " " * (ind + 4) + line[cut:].lstrip()
        out.append(line)
    print("\n".join(out), end=end)


def para(text):
    """A prose paragraph: whitespace collapsed, wrapped at LISTING_WIDTH with
    the paragraph's own indent."""
    ind = len(text) - len(text.lstrip(" "))
    words = text.split()
    line, out = " " * ind, []
    for w in words:
        if len(line) + len(w) + (0 if line.strip() == "" else 1) > LISTING_WIDTH and line.strip():
            out.append(line)
            line = " " * ind + w
        else:
            line = line + ("" if line.strip() == "" else " ") + w
    out.append(line)
    print("\n".join(out))


def head(title):
    say()
    say("=" * 88)
    say(title)
    say("=" * 88)


# ─────────────────────────────────────────────────────────── 0. currency
# The F.7E pages price in EUR; USD is given in parentheses at the ECB euro
# reference rate. CITED: ECB reference rate 1 EUR = 1.1367 USD on 2026-09-25
# (ECB euro foreign-exchange reference rates, as republished by eurocambi.com,
# read 2026-09-27).
EUR_USD = 1.1367
EUR_USD_DATE = "2026-09-25"
EUR_USD_SRC = "ECB euro reference rate, 2026-09-25"


def usd(eur):
    """USD for a EUR amount at the cited ECB rate."""
    return eur * EUR_USD


def money(eur, usd_too=True):
    """'EUR 12,345 (USD 14,032)' — the house currency format."""
    s = f"EUR {eur:,.0f}"
    return s + f" (USD {usd(eur):,.0f})" if usd_too else s


def band(lo, hi, usd_too=True):
    s = f"EUR {lo:,.0f}-{hi:,.0f}"
    return s + f" (USD {usd(lo):,.0f}-{usd(hi):,.0f})" if usd_too else s


# The claim this module is asked to test. CITED: F.7E pages (fischer26e.html,
# the build page), 2026-09-07: "EUR 25,000-45,000" per aircraft.
F7E_UNIT_COST_LO, F7E_UNIT_COST_HI = 25000.0, 45000.0
# CITED: F.7E pages, the cooled-MWIR gimbal band, "EUR 22-40k".
GIMBAL_COST_LO, GIMBAL_COST_HI = 22000.0, 40000.0


# ═══════════════════════════════════════════ 1. the mass rows this file prices
# Each row takes the wave-1 build-up that replaces the layer-1 row, or the
# layer-1 row itself when no module has replaced it. SOURCE is printed.
def _l1_row(prefix):
    """Layer 1's pd.MASS_ITEMS row whose name starts with `prefix`. Rows are
    looked up by prefix, not full name: re-baseline 2 renamed "wing structure
    incl. ailerons + servos" to "... incl. ailerons" (v1 cross-audit A-6), and
    a name can change again. Exactly one row must match."""
    hits = [r for r in pd.MASS_ITEMS if r[0].startswith(prefix)]
    if len(hits) != 1:
        raise KeyError(f"layer-1 row prefix {prefix!r} matches {len(hits)} rows")
    return hits[0]


def _l1(prefix):
    return _l1_row(prefix)[1]


M_RADIO = sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["mass_kg"] if HAVE_SYS else 0.0   # kg: the baseline MANET radio (pd.RADIO_KG, inside layer 1's avionics row)
M_WING = lam.M_WING_ROW if HAVE_LAM else _l1("wing structure")
M_POD_LAM_ROW = lam.M_POD_LAM if HAVE_LAM else _l1("fuselage pod")
# A-14: one motor bulkhead exists. install sizes it (frequency, blade-out) and
# carries it in the motor group; lam's pod row lays one too. The BOM keeps
# install's and removes lam's from the pod (v1 carried both).
M_MOTOR_BULK_LAM = (sum(v for k, v in lam.POD["rows"] if k.startswith("pusher/motor bulkhead"))
                    if HAVE_LAM else 0.0)
M_MOTOR_BULK_INSTALL = (sum(m_ for n_, m_, _x, _b in install.ITEMS["motor_group"]
                            if n_.startswith("motor bulkhead")) if HAVE_INSTALL else 0.0)
M_POD = M_POD_LAM_ROW - (M_MOTOR_BULK_LAM if HAVE_INSTALL and M_MOTOR_BULK_INSTALL > 0.0 else 0.0)
M_FILLET = loft.FILLET_MASS if HAVE_LOFT else 0.0   # loft's wing-body fillet (R-PD-FILLET), A-14
M_TAIL = lam.M_TAIL_ROW if HAVE_LAM else _l1("tail booms")
M_KEEL = lam.M_KEEL_LAM if HAVE_LAM else 0.0
KEEL_L_BOM = lam.KEEL_L if HAVE_LAM else 0.0       # m, lam's keel beam length (spans loft's retention frames)
# A-8/A-9 (closed by lam + install, rev 3): the 'pack mounting' row IS
# install.PACK_STRUCT_MASS = lam.M_KEEL_LAM (imported by install) + install's rails,
# straps and latches (install.M_PACK_HARDWARE). The two retention FRAMES are lam's and
# sit inside lam.M_POD_LAM (the pod row, parts 26E-212/213): install keeps a 0 kg
# 'ring frames' row for readers and the BOM does not carry it, so no frame is weighed twice.
if HAVE_INSTALL:
    PACK_STRUCT_BOM_ROWS = [(("keel beams + floor under the pack (lam, in install's row)"
                              if n_.startswith("crash keel") else n_), m_)
                            for n_, m_, _b in install.PACK_STRUCT_ROWS if not n_.startswith("ring frames")]
    PACK_FRAMES_IN_INSTALL = sum(m_ for n_, m_, _b in install.PACK_STRUCT_ROWS if n_.startswith("ring frames"))
else:
    PACK_STRUCT_BOM_ROWS = [("pack mounting + crash retention (layer 1)",
                             _l1("pack mounting + crash retention"))]
    PACK_FRAMES_IN_INSTALL = 0.0
M_PACK_STRUCT = sum(m_ for _, m_ in PACK_STRUCT_BOM_ROWS)
M_PACK_MODULE = ((install.PACK_MODULE_MASS + (env.FOAM_MASS_DELTA if HAVE_ENV else 0.0))
                 if HAVE_INSTALL else pd.PACK_MASS)
# install's motor group as itemised (its ITEMS include the ESC heatsink and duct,
# which its MOTOR_GROUP_MASS scalar leaves out; the BOM carries the items)
M_MOTOR_GROUP = (sum(m_ for _n, m_, _x, _b in install.ITEMS["motor_group"]) if HAVE_INSTALL
                 else _l1("motor + ESC"))
# The turret is the N6 (operator decision 2026-09-28, R-ISR-6 closed): isr's
# build-up of the cooled MWIR behind the N6 lens, in its 262 mm-class ball.
M_GIMBAL = isr.GIMBAL_MASS_N6 if HAVE_ISR else pd.GIMBAL_MASS
GIMBAL_SRC = "isr N6 build-up" if HAVE_ISR else "layer 1 (N6 snapshot)"
M_REC_SYS = rec.M_REC if HAVE_REC else _l1("recovery system")
# harness (A-45 closed by sys): the whole row is sys.HARNESS_COMPOSED_KG = sys's loom
# by gauge, install's propulsion bus inside it as install builds it, + ops's ground-power
# umbilical. Nothing is subtracted; the BOM splits it into the loom and the umbilical.
M_HARNESS = sysm.HARNESS_COMPOSED_KG if HAVE_SYS else _l1("harness")
M_UMBILICAL = sysm.UMBILICAL_MASS_KG if HAVE_SYS else 0.0
M_LOOM = M_HARNESS - M_UMBILICAL
M_LOOM_REMOTE = sysm.HARNESS_MASS_REMOTE_KG if HAVE_SYS else M_LOOM   # R-SYS-16: 24 V + local regulators
M_SERVOS = dyn.ACTUATION_MASS if HAVE_DYN else _l1("servos")
N_SERVOS = dyn.N_SERVOS if HAVE_DYN else (sysm.SERVO_N if HAVE_SYS else 5)
SERVO_CLASS = (", ".join(sorted({p_["servo"][0] for p_ in dyn.ACT_PICKS if p_["servo"]})) if HAVE_DYN
               else "layer-1 class")
# env's rows: the first two are corrections to install's pack module (film
# already inside it, foam delta applied above); the rest are the heater kit.
# A-14 (rev 3): env owns the heaters row — env.HEATER_ROW_KG, the ALWAYS-FITTED
# items. The Starlink cold radome box is env's cold-THEATRE kit, not in the
# baseline aircraft (the row `mass` composes); the BOM prices it as an option.
KIT_ROW_PREFIXES = ("Starlink cold",)
M_HEATER_KIT = (sum(m_ for n_, m_, _b in env.ENV_MASS_ROWS
                    if not n_.startswith(("pack heater film", "pack foam") + KIT_ROW_PREFIXES))
                if HAVE_ENV else _l1("heaters"))
M_STARLINK_KIT = (sum(m_ for n_, m_, _b in env.ENV_MASS_ROWS if n_.startswith(KIT_ROW_PREFIXES))
                  if HAVE_ENV else 0.0)
STARLINK_KIT_EUR = (40, 120)       # EUR, the cold radome box — ASSUMED (as the heater-kit class)

# ═══════════════════════════════════════════ 2. the laminated parts and their process
# Areal masses and ply thickness from `lam`; the part list follows its ply
# schedule. Where `lam` is absent the layer-2 ply (sd.MIN_PLY_WET) is used.
AREAL_TW = lam.TW["areal"] if HAVE_LAM else sd.MIN_PLY_WET * sd.RHO_CFRP
AREAL_UD = lam.UD["areal"] if HAVE_LAM else AREAL_TW
T_PLY = lam.TW["t"] if HAVE_LAM else sd.MIN_PLY_WET
FAW = lam.FAW_TW if HAVE_LAM else 0.200          # kg/m^2 dry fabric
CORE_RHO = lam.CORE["rho"] if HAVE_LAM else 52.0
ARC_WING = lam.arc_upper(0.0, 1.0) if HAVE_LAM else 1.0 + 0.5 * pd.TC_WING
WING_SURF = 2 * S * ARC_WING                      # both surfaces, both wings, m^2
POD_SURF = loft.SWET["pod"] if HAVE_LOFT else (lam.A_POD_WET if HAVE_LAM else math.pi * pd.D_POD_EQ * pd.L_POD)
POD_SURF_LAM = lam.A_POD_WET if HAVE_LAM else POD_SURF
HT_SURF = loft.SWET["h-tail"] if HAVE_LOFT else 2 * pd.S_HT
FIN_SURF = loft.SWET["fins (2)"] if HAVE_LOFT else 4 * pd.S_VT


class Part:
    """A laminated part: its mould, ply area (m^2 of single plies laid), core
    area (m^2 x mm of core), bag area and mass. `per_ac` = parts per aircraft."""

    def __init__(self, dwg, name, mould, ply_m2, core_m2mm, bag_m2, mass, per_ac=1,
                 note="", core_m2=None):
        self.dwg, self.name, self.mould = dwg, name, mould
        self.ply_m2, self.core_m2mm, self.bag_m2 = ply_m2, core_m2mm, bag_m2
        self.core_m2 = (bag_m2 if core_m2mm > 0 else 0.0) if core_m2 is None else core_m2
        self.mass, self.per_ac, self.note = mass, per_ac, note


def _skin_plies_from_regions():
    """Ply area and core area (m^2.mm) of both wings' shells from lam's
    region table: plies per surface = 2 x faces on a core, n if monolithic."""
    ply, core, core_a = 0.0, 0.0, 0.0
    for _z, _r, _x0, _x1, area, cand, _m in lam.WING_REGIONS:
        n, tc = cand
        surf = 2 * area * ARC_WING                 # upper + lower of one wing
        ply += surf * (2 * n if tc > 0 else n)
        core += surf * tc * MM
        core_a += surf if tc > 0 else 0.0
    return 2 * ply, 2 * core, 2 * core_a            # two wings


def laminated_parts():
    """The part list, from lam's schedule. Masses are lam's rows."""
    P = []
    if HAVE_LAM:
        wr = dict(lam.WING_ROWS)
        sk_ply, sk_core, sk_core_a = _skin_plies_from_regions()
        caps = wr["spar caps (UD, ply-dropped)"]
        P.append(Part("26E-111", "wing shells, upper + lower, L + R (caps laid in)", "wing shell moulds (4)",
                      sk_ply + caps / AREAL_UD, sk_core, WING_SURF,
                      wr["skins: nose, box, aft (sandwich, by region)"] + caps, 1,
                      "sandwich per lam regions; UD caps wet-laid into the shell", core_m2=sk_core_a))
        webs = wr["webs, front + rear (+/-45 twill, flanged)"]
        P.append(Part("26E-113", "spar webs, front + rear, L + R", "web mandrels (2)",
                      webs / AREAL_TW, 0.0, webs / AREAL_TW / 2, webs, 1, "C-section, +/-45 twill"))
        ribs = [v for k, v in lam.WING_ROWS if k.startswith("ribs")][0]
        rib_areal = 2 * lam.RIB_FACE_PLIES * AREAL_TW + lam.RIB_CORE_T * CORE_RHO + 2 * lam.CORE_RESIN
        rib_a = ribs / rib_areal
        P.append(Part("26E-114", f"ribs ({2 * lam.N_RIBS_WING}), cut from flat sandwich", "glass table",
                      rib_a * 2 * lam.RIB_FACE_PLIES, rib_a * lam.RIB_CORE_T * MM, rib_a, ribs, 1,
                      "flat panel, CNC or template cut"))
        pads = wr["root fitting pads, wing side (4)"] + 4 * lam.ROOT_FIT["m_pad"]
        P.append(Part("26E-116", "root fitting pads, wing + pod side (8)", "glass table",
                      pads / AREAL_TW, 0.0, pads / AREAL_TW / lam.ROOT_FIT["n_pl"], pads, 1,
                      f"{lam.ROOT_FIT['n_pl']}-ply QI, drilled in the root jig"))
        mh = wr["mast-gimbal pylon hardpoints (pad + rib pair) x2"]
        P.append(Part("26E-117", "mast-gimbal hardpoints (2)", "glass table", mh / AREAL_TW, 0.0,
                      mh / AREAL_TW / 4, mh, 1, "pad + rib pair"))
        pc = lam.POD_CAND
        shell = [v for k, v in lam.POD["rows"] if k.startswith("shell")][0]
        P.append(Part("26E-211", "pod shell halves, L + R", "pod half moulds (2)",
                      POD_SURF * 2 * pc[0], POD_SURF * pc[1] * MM, POD_SURF, shell * POD_SURF / POD_SURF_LAM,
                      1, f"{pc[0]}+{pc[0]} twill / {pc[1]*MM:.0f} mm PMI; loft's area, lam's areal mass"))
        frames = [v for k, v in lam.POD["rows"] if k.startswith("ring frames")][0]
        P.append(Part("26E-212", f"pod ring frames ({lam.POD['n_fr']})", "frame mandrel",
                      frames / AREAL_TW, 0.0, frames / AREAL_TW / lam.FRAME_PLIES, frames, 1, "C-section"))
        for key, dwg, lbl, bk in (("gimbal/pack bulkhead", "26E-213", "gimbal/pack bulkhead", lam.GIMBAL_BULK),
                                  ("pusher/motor bulkhead", "26E-214", "pusher/motor bulkhead", lam.MOTOR_BULK)):
            m_ = [v for k, v in lam.POD["rows"] if k.startswith(key)][0]
            a_ = math.pi * lam.R_POD ** 2 * lam.BULK_FILL
            note = lam.cand_bulk(bk)
            if key.startswith("pusher") and HAVE_INSTALL and M_MOTOR_BULK_INSTALL > 0.0:
                # A-14: one bulkhead, install's mass; laid on lam's schedule, drawn under propulsion
                dwg, m_ = "26E-414", M_MOTOR_BULK_INSTALL
                note += "; install's part and mass (A-14), lam's layup for the ply area"
            P.append(Part(dwg, lbl, "glass table", a_ * 2 * bk[0], a_ * bk[1] * MM, a_, m_, 1, note))
        ct = [v for k, v in lam.POD["rows"] if k.startswith("wing carry-through")][0]
        P.append(Part("26E-215", "wing carry-through (caps, web, 2 frames)", "carry-through jig",
                      ct / AREAL_TW, 0.0, ct / AREAL_TW / 4, ct, 1, "built in the pod jig"))
        misc = sum(v for k, v in lam.POD["rows"] if k.startswith(("catapult-shoe", "cutout doublers")))
        P.append(Part("26E-216", "shoe hardpoint + cut-out doublers", "glass table", misc / AREAL_TW, 0.0,
                      misc / AREAL_TW / 2, misc, 1, "QI pads, bonded"))
        k = lam.KEEL
        fl_n, fl_tc, _fl_ar = k["floor"]
        fl_a = lam.PACK_L * lam.PACK_W
        P.append(Part("26E-217", "pack keel beams (2) + floor", "keel mandrel + glass table",
                      k["m_caps"] / AREAL_UD + k["m_webs"] / AREAL_TW + fl_a * 2 * fl_n,
                      fl_a * fl_tc * MM, fl_a + 2 * KEEL_L_BOM * lam.KEEL_H, M_KEEL, 1,
                      f"{KEEL_L_BOM*MM:.0f} mm beams (lam.KEEL_L), UD caps {k['n_cap']} plies, web "
                      f"{k['n_web']} plies, floor {fl_n}+{fl_n} / {fl_tc*MM:.0f} mm", core_m2=fl_a))
        hn, htc = lam.HT["cand"]
        P.append(Part("26E-311", "h-tail + elevator shells", "h-tail moulds (2)", HT_SURF * 2 * hn,
                      HT_SURF * htc * MM, HT_SURF, lam.HT["m"], 1, f"{hn}+{hn} / {htc*MM:.0f} mm"))
        vn, vtc = lam.VT["cand"]
        P.append(Part("26E-312", "fins + rudders (2)", "fin moulds (2), used twice", FIN_SURF * 2 * vn,
                      FIN_SURF * vtc * MM, FIN_SURF, 2 * lam.VT["m"], 1, f"{vn}+{vn} / {vtc*MM:.0f} mm"))
        sock = 2 * lam.BOOM_SOCKET["m"] * (1 + lam.TAIL_POST_FRAC)
        P.append(Part("26E-313", "boom sockets + tail posts (2 + 2)", "socket mandrel", sock / AREAL_TW, 0.0,
                      sock / AREAL_TW / 4, sock, 1, "QI sleeves"))
    else:                                                            # pragma: no cover
        P.append(Part("26E-111", "wing shells (layer-1 area, 2 plies)", "wing shell moulds (4)",
                      2 * WING_SURF, 0.0, WING_SURF, M_WING, 1, "no lam"))
        P.append(Part("26E-211", "pod shell halves", "pod half moulds (2)", 2 * POD_SURF, 0.0,
                      POD_SURF, M_POD, 1, "no lam"))
        P.append(Part("26E-311", "tail shells", "h-tail moulds (2)", 2 * (HT_SURF + FIN_SURF), 0.0,
                      HT_SURF + FIN_SURF, M_TAIL, 1, "no lam"))
    if HAVE_INSTALL:
        a_enc = install.A_PACK_SURF
        P.append(Part("26E-511", "pack enclosure (2-ply carbon + liner)", "pack box mould (male)",
                      a_enc * install.ENCLOSURE_PLIES, 0.0, a_enc, install.M_ENCLOSURE, 1,
                      "insulating liner inside, R-MFG-6"))
    return P


PARTS = laminated_parts()
PLY_M2_TOTAL = sum(p.ply_m2 for p in PARTS)
CORE_M2MM_TOTAL = sum(p.core_m2mm for p in PARTS)
BAG_M2_TOTAL = sum(p.bag_m2 for p in PARTS)
M_LAMINATED = sum(p.mass for p in PARTS)

# ─────────────────────────────────────── 2a. cure cycles (derived from `lam`)
# The laminating resin is the one R-LAM-5 specifies (dry Tg >= lam.TG_DRY_DESIGN).
# Room-temperature gel under vacuum, then a STEPPED post-cure in the mould:
# each hold is at most STEP_BELOW_TG_K under the Tg the previous hold produced,
# and a hold produces a Tg lam.POSTCURE_BELOW_TG_K above itself (lam's rule),
# so the step rise is the difference. The last hold is lam's stress-free
# temperature — the temperature the residual stresses are computed from.
T_LAYUP_C = (20.0, 25.0)   # C, shop band at layup — ASSUMED (the TDS processing band)
RH_LAYUP_MAX = 0.60        # relative humidity at layup — ASSUMED (amine blush limit)
POT_LIFE_MIN = 120.0       # min, the slow hardener at 23 C, 100 g mass — ASSUMED class (TDS)
CREW = 2                   # laminators on a mould — ASSUMED
VAC_KPA = 80.0             # kPa, minimum bag differential — ASSUMED (vacuum-bag practice)
LEAK_KPA_5MIN = 5.0        # kPa, bag leak-down allowed in 5 min, pump isolated — ASSUMED
RT_CURE_H = 24.0           # h under vacuum at >= the layup band before any heat — ASSUMED (TDS class)
STEP_BELOW_TG_K = 5.0      # K, a hold sits this far below the current Tg — ASSUMED (distortion rule)
RAMP_K_PER_H = 10.0        # K/h heat-up between holds — ASSUMED
COOL_K_PER_H = 20.0        # K/h controlled cool-down — ASSUMED
HOLD_STEP_H = 2.0          # h at each intermediate hold — ASSUMED
HOLD_FINAL_H = 8.0         # h at the final hold — ASSUMED (TDS class for a 120 C Tg system)
T_DEMOULD_C = 40.0         # C, parts leave the oven below this — ASSUMED
TOOL_MARGIN_K = 20.0       # K, mould resin HDT above the post-cure temperature — ASSUMED
DEMOULD_H = 1.0            # h to demould a part — ASSUMED
TG_RT = lam.CURE_STATES[0][1] if HAVE_LAM else 55.0     # dry Tg after the RT cure (lam, TDS class)
T_POST_C = lam.T_STRESS_FREE if HAVE_LAM else 100.0     # the last hold = lam's stress-free T
STEP_RISE_K = (lam.POSTCURE_BELOW_TG_K if HAVE_LAM else 20.0) - STEP_BELOW_TG_K
T_ROOM_C = sum(T_LAYUP_C) / 2
TOOL_HDT_REQ_C = T_POST_C + TOOL_MARGIN_K
ADH_TG = lam.ADH_TG_DRY if HAVE_LAM else 100.0
T_POST_BOND_C = min(T_POST_C, ADH_TG - STEP_BELOW_TG_K)  # bonded assemblies stay under the paste's Tg


def postcure_steps(T_final=None, T_first_tg=None):
    """Hold temperatures of the stepped post-cure: the first hold is
    STEP_BELOW_TG_K under the RT-cured Tg; each next hold rises by
    STEP_RISE_K; the last is T_final. Returns [(T hold, hours)]."""
    T_final = T_POST_C if T_final is None else T_final
    T = (TG_RT if T_first_tg is None else T_first_tg) - STEP_BELOW_TG_K
    out = []
    while T < T_final - 1e-9:
        out.append((T, HOLD_STEP_H))
        T += STEP_RISE_K
    out.append((T_final, HOLD_FINAL_H))
    return out


def cycle_hours(steps, T_start=None):
    """Oven elapsed hours: ramps, holds and the controlled cool-down."""
    T = T_ROOM_C if T_start is None else T_start
    h = 0.0
    for Th, dt in steps:
        h += max(0.0, Th - T) / RAMP_K_PER_H + dt
        T = Th
    h += max(0.0, T - T_DEMOULD_C) / COOL_K_PER_H
    return h


POSTCURE = postcure_steps()
POSTCURE_H = cycle_hours(POSTCURE)
POSTCURE_BOND = postcure_steps(T_POST_BOND_C)
POSTCURE_BOND_H = cycle_hours(POSTCURE_BOND)
MOULD_CYCLE_H_FIXED = RT_CURE_H + POSTCURE_H + DEMOULD_H     # per pull, after the layup

# ─────────────────────────────────────── 2b. shop rates and the part hours
# Every rate is ASSUMED: class figures for hand wet layup and vacuum bagging in
# a small composite shop. They are the input a time study replaces (R-MFG-10).
MOULD_PREP_H = 0.75        # h per mould per pull: clean, release, tack — ASSUMED
CUT_H_M2 = 0.04            # h per m^2 of ply cut (templates, kitting) — ASSUMED
LAY_H_M2 = 0.25            # h per m^2 of ply wet-laid and consolidated — ASSUMED
CORE_H_M2 = 0.30           # h per m^2 of core cut, fitted, primed — ASSUMED
BAG_H_PART = 1.0           # h fixed per bag — ASSUMED
BAG_H_M2 = 0.15            # h per m^2 bagged — ASSUMED
TRIM_H_M2 = 0.20           # h per m^2: demould, trim, deflash, edge seal — ASSUMED
INSPECT_FRAC = 0.10        # inspection as a fraction of the part hours — ASSUMED


def part_hours(p):
    """Labour hours for one pull of a part, and the layup elapsed minutes for
    the pot-life check (layup and core on the wet resin, shared by the crew)."""
    cut = CUT_H_M2 * p.ply_m2
    lay = LAY_H_M2 * p.ply_m2
    core = CORE_H_M2 * p.core_m2
    bag = BAG_H_PART + BAG_H_M2 * p.bag_m2
    trim = TRIM_H_M2 * p.bag_m2
    prep = MOULD_PREP_H
    sub = cut + lay + core + bag + trim + prep
    wet_min = (lay + core) / CREW * MIN_PER_H
    return dict(cut=cut, lay=lay, core=core, bag=bag, trim=trim, prep=prep,
                insp=INSPECT_FRAC * sub, total=sub * (1 + INSPECT_FRAC), wet_min=wet_min)


PART_HOURS = {p.dwg: part_hours(p) for p in PARTS}
H_LAMINATE = sum(h["total"] for h in PART_HOURS.values())
WORST_WET = max(PARTS, key=lambda p: PART_HOURS[p.dwg]["wet_min"])
WORST_WET_MIN = PART_HOURS[WORST_WET.dwg]["wet_min"]
# The shells are laid per mould: the wing row is four moulds, the pod two.
MOULDS_PER_PART = {"26E-111": 4, "26E-211": 2, "26E-311": 2, "26E-312": 2}
WET_MIN_PER_MOULD = {d: PART_HOURS[d]["wet_min"] / MOULDS_PER_PART.get(d, 1) for d in PART_HOURS}
WORST_MOULD_WET_MIN = max(WET_MIN_PER_MOULD.values())
POT_LIFE_OK = WORST_MOULD_WET_MIN <= POT_LIFE_MIN

# Assembly and installation — per aircraft, ASSUMED unless computed.
BOND_H_M = 0.35            # h per metre of bond line (prep, paste, clamp, clean) — ASSUMED
AIL_H = 3.0                # h per aileron: cut free, hinge, horn, balance mass — ASSUMED
TAIL_ASSY_H = 10.0         # h: booms, sockets, tail posts, h-tail, fins in the incidence jig — ASSUMED
ROOT_DRILL_H = 3.0         # h: drill and ream the root fittings in the jig — ASSUMED
HATCH_H = 3.0              # h per hatch (pack, recovery): cut, edge band, latch — ASSUMED
N_HATCH = 2
PAINT_H_M2 = 0.40          # h per m^2 external: fill, prime, paint — ASSUMED
HARNESS_H_M = 0.20         # h per metre of loom incl. terminations and test — ASSUMED
AVIONICS_H = 10.0          # h install and bench-integrate the avionics tray — ASSUMED
PAYLOAD_H = 8.0            # h gimbal, Starlink + cold box, masts, dome — ASSUMED
PROPULSION_H = 5.0         # h motor, mount, ESC, duct, prop — ASSUMED
RECOVERY_H = 6.0           # h canopy pack, reefing, cutters, airbag, nose crush block — ASSUMED
HEATER_KIT_H = 4.0         # h pitot, window, turret heaters and controller — ASSUMED
FINAL_H = 8.0              # h final assembly, rigging, control throws — ASSUMED
FILLET_H_M = 1.0           # h per metre of wing-body fillet: fill, shape, fair — ASSUMED
L_FILLET = loft.L_JUNCTION if HAVE_LOFT else 0.0     # m, both sides, loft's junction line


def bond_length_wing():
    return (lam.BOND_AREA_WING / lam.BOND_FLANGE_W) if HAVE_LAM else 2 * B


def bond_length_pod():
    if not HAVE_LAM:
        return 2 * pd.L_POD
    m_adh = [v for k, v in lam.POD["rows"] if k.startswith("adhesive")][0]
    return m_adh / lam.ADH_AREAL / lam.BOND_FLANGE_W


SWET_EXT = sum(loft.SWET.values()) if HAVE_LOFT else WING_SURF + POD_SURF + HT_SURF + FIN_SURF
L_HARNESS = sysm.HARNESS_L_TOTAL if HAVE_SYS else 2 * B
ASSY_ROWS = [
    ("wing close-out: webs, ribs, pads, shells (bond line)", BOND_H_M * bond_length_wing()),
    ("ailerons (2)", 2 * AIL_H),
    ("pod: halves, frames, bulkheads, keel, carry-through (bond line)", BOND_H_M * bond_length_pod()),
    ("root fittings drilled and reamed in the jig", ROOT_DRILL_H),
    (f"wing-body fillet, {L_FILLET:.2f} m (loft)", FILLET_H_M * L_FILLET),
    ("tail group in the incidence jig", TAIL_ASSY_H),
    (f"hatches ({N_HATCH})", N_HATCH * HATCH_H),
    (f"paint, {SWET_EXT:.2f} m^2 external", PAINT_H_M2 * SWET_EXT),
    (f"harness, {L_HARNESS:.1f} m of loom", HARNESS_H_M * L_HARNESS),
    ("avionics tray", AVIONICS_H),
    ("payload set", PAYLOAD_H),
    ("propulsion", PROPULSION_H),
    ("recovery system: pack and install", RECOVERY_H),
    ("heater kit", HEATER_KIT_H),
    ("final assembly and rigging", FINAL_H),
]
H_ASSY = sum(h for _, h in ASSY_ROWS)

# ═══════════════════════════════════════════ 3. the pack assembly line
# The 12S pack of layer 1, built on install's geometry. Hazard figures are
# computed from the cell; line times are ASSUMED and marked.
P_GROUP = PACK["P"]
S_SERIES = PACK["S"]
E_GROUP_WH = P_GROUP * CELL["Wh"]                   # one parallel group, nominal
E_PACK_WH = PACK["E_nom"]
I_SC_GROUP_A = CELL["V_nom"] / (CELL["R_dc"] / P_GROUP)    # bolted short across one group
I_SC_PACK_A = pd.V_BUS_NOM / PACK["R_pack"]
V_CLASS_A_MAX = 60.0       # V DC, ISO 6469-3 voltage class A upper limit — CITED
SOC_TRANSPORT_MAX = 0.30   # state of charge for cells shipped by air, IATA DGR PI 965 — CITED
SOC_BENCH_MAX = SOC_TRANSPORT_MAX   # the line works cells at the transport SoC — a decision
R_WRIST_MAX = 35e6         # ohm, wrist-strap system to ground, IEC 61340-5-1 — CITED
R_SURFACE_MAX = 1e9        # ohm, worksurface point-to-ground, IEC 61340-5-1 — CITED
INS_R_OHM_PER_V = 100.0    # ohm/V, ISO 6469-1 minimum for DC circuits — CITED
INS_R_PRODUCTION = 1e6     # ohm, the production acceptance written here (> 10x the floor) — ASSUMED
MEGGER_V = 500.0           # V DC test voltage — ASSUMED (>= 2 x V_BUS_MAX + margin)
SPARES_FRAC = 0.05         # cells bought beyond the pack for grading rejects — ASSUMED
GRADE_CAP_TOL = 0.02       # capacity within +/-2 % of the lot median — ASSUMED
GRADE_IR_TOL = 0.10        # AC IR within +10 % of the lot median — ASSUMED
GRADE_OCV_MV = 10.0        # mV, OCV match before welding — ASSUMED
K_VALUE_MV_7D = 10.0       # mV, maximum OCV drop over a 7-day rest (self-discharge screen) — ASSUMED
GROUP_CAP_TOL = 0.005      # sum-capacity match between parallel groups — ASSUMED
GRADE_CYCLE_H = 5.0        # h per cell on a channel: charge, rest, discharge at 0.5 C — ASSUMED
N_GRADER_CH = 48           # grader channels — ASSUMED
T_HANDLE_MIN = 0.5         # min per cell load/unload, OCV/IR — ASSUMED
T_HOLDER_MIN = 0.3         # min per cell into the holder + polarity check — ASSUMED
SPOTS_PER_END = 4          # weld spots per cell end on the nickel — ASSUMED (2 pulses x 2 tabs)
T_SPOT_S = 6.0             # s per spot incl. positioning — ASSUMED
WELD_DT_MAX_K = 10.0       # K cell-can rise at the weld, on a thermocoupled sample — ASSUMED
N_NTC = 8                  # NTCs on the block: 2 per layer end + 2 per layer mid — ASSUMED
CAP_TEST_C = 0.2           # C-rate of the capacity test (the rate the cells are rated at) — ASSUMED
REST_H = 1.0               # h rest between charge and discharge — ASSUMED
PACK_LINE = [
    # (step, labour h, elapsed h, precaution)
    ("incoming: OCV, AC IR, visual, lot record", N_CELLS * (1 + SPARES_FRAC) * T_HANDLE_MIN / MIN_PER_H, None,
     f"cells arrive and stay at <= {SOC_BENCH_MAX:.0%} SoC; damaged can -> quarantine"),
    ("capacity grading on the channel bank", N_CELLS * (1 + SPARES_FRAC) * T_HANDLE_MIN / MIN_PER_H,
     math.ceil(N_CELLS * (1 + SPARES_FRAC) / N_GRADER_CH) * GRADE_CYCLE_H,
     "grader in a steel cabinet, smoke detector, unattended runs thermally monitored"),
    ("7-day rest, OCV re-read (self-discharge screen)", N_CELLS * (1 + SPARES_FRAC) * T_HANDLE_MIN / MIN_PER_H / 2,
     7 * H_PER_DAY, f"reject if OCV drop > {K_VALUE_MV_7D:.0f} mV"),
    (f"sort into {S_SERIES} groups of {P_GROUP}, capacity-matched", 1.0, None,
     f"group sums within +/-{GROUP_CAP_TOL:.1%}"),
    ("cells into printed holders, polarity check", N_CELLS * T_HOLDER_MIN / MIN_PER_H, None,
     "ESD-safe (IEC 61340-5-1) bench; insulated tools; covers on every open group"),
    (f"spot-weld nickel ({N_CELLS * 2 * SPOTS_PER_END} spots)", N_CELLS * 2 * SPOTS_PER_END * T_SPOT_S / 3600.0,
     None, f"weld schedule qualified on pull coupons; can rise <= {WELD_DT_MAX_K:.0f} K"),
    ("copper bridges + terminal leads", 2.0, None, "one group boundary open at a time; torque-marked"),
    ("BMS, balance leads, NTCs", 3.0, None, "BMS handled ESD-protected; balance taps fused before connection"),
    ("heater film + NTC bonded on the block", 1.5, None, "film hi-pot before bonding"),
    ("liner, insulation, enclosure, potting", 3.0, None, "potting cures at room temperature only"),
    ("end-of-line: IR, balance, protection trips, capacity", 2.0, 2 / CAP_TEST_C + REST_H,
     "EOL on the cycler behind a blast screen"),
]
H_PACK_LINE = sum(r[1] for r in PACK_LINE)
H_PACK_ELAPSED = sum((r[2] if r[2] is not None else r[1]) for r in PACK_LINE)

# ═══════════════════════════════════════════ 4. tooling, jigs, rigs (non-recurring)
MOULD_FACE_FACTOR = 1.35   # mould face / part surface: flanges, bag room, trim line — ASSUMED
TOOL_LAM_T = 0.010         # m, high-Tg tooling laminate (glass/epoxy tooling prepreg) — ASSUMED
TOOL_RHO = 1900.0          # kg/m^3, glass/epoxy tooling laminate — class figure
BACKING_FRAC = 0.40        # egg-crate backing + frame as a fraction of the face laminate — ASSUMED
MOULD_KG_M2 = TOOL_LAM_T * TOOL_RHO * (1 + BACKING_FRAC)
PLUG_EUR_M2 = (600.0, 1400.0)   # CNC-machined tooling board plug, surfaced — ASSUMED band
MOULD_EUR_M2 = (300.0, 700.0)   # tooling laminate, labour and materials — ASSUMED band
MOULD_LIFE_PULLS = 50      # pulls before refurbishment, a high-Tg epoxy tool — ASSUMED
OVEN_CLEAR = 0.30          # m, oven interior length beyond the longest part — ASSUMED
LOT_N = 10                 # the lot the brief asks for
PACK_BOX_SURF = install.A_PACK_SURF if HAVE_INSTALL else 2 * PACK["vol"] ** (2 / 3) * 3


def mould_rows():
    """(name, n, face m^2 each, pulls per aircraft) for the female moulds."""
    return [("wing shell moulds (L/R x upper/lower)", 4, WING_SURF / 4 * MOULD_FACE_FACTOR, 1),
            ("pod half moulds (L/R)", 2, POD_SURF / 2 * MOULD_FACE_FACTOR, 1),
            ("h-tail moulds (upper/lower)", 2, HT_SURF / 2 * MOULD_FACE_FACTOR, 1),
            ("fin moulds (L/R halves, one fin)", 2, FIN_SURF / 4 * MOULD_FACE_FACTOR, 2),
            ("pack enclosure box mould (male)", 1, PACK_BOX_SURF * MOULD_FACE_FACTOR, 1)]


MOULDS = mould_rows()
MOULD_FACE_TOTAL = sum(n * a for _, n, a, _ in MOULDS)
MOULD_MASS_TOTAL = MOULD_FACE_TOTAL * MOULD_KG_M2
L_OVEN_MIN = B / 2 + OVEN_CLEAR
MOULD_PULLS_LOT = max(p for _, _, _, p in MOULDS) * LOT_N

# fixed-cost tools: (name, qty, mass kg each, EUR lo, EUR hi) — every figure ASSUMED
FIXED_TOOLS = [
    ("glass layup table 2.4 x 1.2 m (ribs, pads, bulkheads, floor)", 1, 120, 800, 1500),
    ("web mandrels, aluminium C, tapered (front, rear)", 2, 12, 600, 1500),
    ("frame mandrel set (pod ring frames)", 1, 8.0, 500, 1200),
    ("keel mandrel", 1, 6.0, 400, 900),
    ("boom-socket / tail-post mandrel", 1, 2.0, 200, 500),
    ("wing assembly jig (handed saddles, root and tip gauges)", 1, 90, 2500, 6000),
    ("root-fitting drill jig (wing and pod halves drilled together)", 1, 15, 1500, 3500),
    ("tail incidence + boom alignment jig (the 0.1 deg tool)", 1, 70, 3000, 7000),
    ("pod / carry-through assembly jig", 1, 60, 2000, 5000),
    ("drill jigs: catapult shoe, turret ring, motor bulkhead", 3, 4.0, 600, 1500),
    (f"post-cure oven, interior >= {L_OVEN_MIN:.2f} m, {T_POST_C:.0f} C +/-3 K", 1, 400, 12000, 30000),
    ("vacuum pump + manifold + gauges", 1, 30, 1500, 4000),
]
PACK_TOOLS = [
    (f"cell grader, {N_GRADER_CH} channels", 1, 25, 2000, 8000),
    ("DC-inverter spot welder + weld heads + pull tester", 1, 30, 2500, 8000),
    ("ESD workstation: mats, wrist straps, monitor, ionizer", 1, 20, 800, 2000),
    ("battery fire cabinet, AVD extinguisher, sand trays", 1, 150, 1500, 4000),
    ("insulation tester (500 V) + hi-pot", 1, 3.0, 800, 2500),
    ("12S pack cycler 30 A + blast screen", 1, 15, 1500, 4000),
    ("thermal camera (weld and cycler watch)", 1, 1.0, 600, 2000),
]
TEST_RIGS = [
    ("whiffletree proof-load rig + load cells + tip transducers", 1, 250, 3000, 8000),
    ("catapult-shoe pull rig", 1, 60, 800, 2000),
    ("three-point weighing scales (CG)", 3, 8.0, 200, 500),
    ("digital inclinometer, 0.01 deg resolution", 1, 0.5, 300, 800),
]


def tooling_rows():
    """Every non-recurring tool as (group, name, qty, mass kg total, lo, hi)."""
    rows = []
    for nm, n, a, _p in MOULDS:
        lo = n * a * (PLUG_EUR_M2[0] + MOULD_EUR_M2[0])
        hi = n * a * (PLUG_EUR_M2[1] + MOULD_EUR_M2[1])
        rows.append(("mould", f"{nm.split(' (')[0]}, {a:.2f} m^2 each", n, n * a * MOULD_KG_M2, lo, hi))
    for grp, lst in (("tool/jig", FIXED_TOOLS), ("pack line", PACK_TOOLS), ("test rig", TEST_RIGS)):
        for nm, q, m, lo, hi in lst:
            rows.append((grp, nm, q, q * m, q * lo, q * hi))
    return rows


TOOLING = tooling_rows()
TOOLING_LO = sum(r[4] for r in TOOLING)
TOOLING_HI = sum(r[5] for r in TOOLING)
TOOLING_MASS = sum(r[3] for r in TOOLING)

# Mould occupancy per aircraft: the moulds of one part work in parallel, a
# mould used twice per aircraft (the fin halves) is occupied twice.
MOULD_OF_PART = {"26E-111": 0, "26E-211": 1, "26E-311": 2, "26E-312": 3, "26E-511": 4}


def mould_occupancy_h():
    """Hours each mould set is occupied per aircraft: (layup + bag on the wet
    resin, per mould, by the crew) + RT cure + post-cure + demould, times the
    pulls per aircraft."""
    occ = {}
    for d, i in MOULD_OF_PART.items():
        if d not in PART_HOURS:
            continue
        h = PART_HOURS[d]
        _nm, n_m, _a, pulls = MOULDS[i]
        work = h["lay"] + h["core"] + h["bag"] + h["prep"]
        per_pull = work / (CREW * n_m * pulls) + MOULD_CYCLE_H_FIXED
        occ[MOULDS[i][0]] = per_pull * MOULDS[i][3]
    return occ


MOULD_OCC = mould_occupancy_h()
BUSY_MOULD = max(MOULD_OCC, key=MOULD_OCC.get)
BUSY_MOULD_H = MOULD_OCC[BUSY_MOULD]
LOT_CALENDAR_DAYS = LOT_N * BUSY_MOULD_H / H_PER_DAY

# ═══════════════════════════════════════════ 5. prices
# CITED prices carry their source and date; every other band is ASSUMED.
P45B_USD = 6.99            # USD per cell, Molicel P45B, 18650batterystore.com, read 2026-09-27 — CITED
P45B_EUR = P45B_USD / EUR_USD
SI_PREMIUM = (3.0, 7.0)    # Si-anode 21700 over the commodity P45B, low volume — ASSUMED band
#                            (the Si-anode cell is quote-only: no public price exists)
CELL_EUR = (SI_PREMIUM[0] * P45B_EUR, SI_PREMIUM[1] * P45B_EUR)
MOTOR_USD = 349.90         # USD, T-Motor U11 II KV120, irlock.com store, read 2026-09-27 — CITED
EU_UPLIFT = 1.25           # EU distributor + duty on a US store price — ASSUMED
U11_EUR = (MOTOR_USD / EUR_USD, MOTOR_USD / EUR_USD * EU_UPLIFT)   # the cited catalogue reference
# R-PD-MOTOR: the motor built is prop's torque-scaled outrunner, not a catalogue
# part. It is QUOTE-ONLY; the band is the U11's cited price times a non-catalogue
# (short-run, custom-wound) factor.
MOTOR_QUOTE_FACTOR = (1.5, 3.0)   # quote-only motor / cited U11 price — ASSUMED band
MOTOR_EUR = (U11_EUR[0] * MOTOR_QUOTE_FACTOR[0], U11_EUR[1] * MOTOR_QUOTE_FACTOR[1])
PROP_EUR = (150, 400)      # folding CF blades + hub at prop's diameter — ASSUMED band
# The N6 turret: the F.7E's cited band is for its 85 mm cooled-MWIR gimbal; the
# N6 carries isr's longer zoom lens in a bigger ball. Quote-only; the uplift is
# ASSUMED until a vendor quotes it (R-MFG-15).
N6_UPLIFT = (1.2, 1.8)     # N6 turret / the F.7E band — ASSUMED
GIMBAL_EUR = (GIMBAL_COST_LO * N6_UPLIFT[0], GIMBAL_COST_HI * N6_UPLIFT[1])
SERVO_EUR_EACH = (150, 450)   # EUR per servo, the dyn-selected industrial class, -40 C rated — ASSUMED
SERVO_REG_EUR = (25, 70)      # EUR per potted local regulator, R-SYS-16 option — ASSUMED
UMBILICAL_EUR = (40, 120)     # aircraft-side ground-power lead + connector — ASSUMED
FILLER_EUR = (20, 60)         # microballoon/epoxy filler + fairing materials for the fillet — ASSUMED
STARLINK_EUR = (200, 599 / EUR_USD)   # CITED: EUR 200-230 after the March 2026 activation
#                            offer (spacelink-systems.com, 2026-03-16); USD 599 launch price
#                            (TechCrunch, 2024-06-20) as the no-offer ceiling
LABOUR_EUR_H = (55, 85)       # fully burdened shop rate — ASSUMED (EU small composite shop)
# rev 5 (handover 2026-10-07 section 2.4 and 5): the mast RF suite was one ASSUMED EUR 4,000-12,000
# line for two pods. It is split into what a pod is (pan/tilt mechanism, slip ring, steering motors,
# SDR receiver + LNA + filters: ASSUMED EUR 1,300-3,500 each) and the MANET radio, priced per tier from
# sys.RADIO_TIERS (whitepaper figures; the SL5200 is quote-only and takes the SC4400's band).
POD_EUR_EACH = (1300, 3500)   # EUR per mast pod without the MANET radio — ASSUMED
LABOUR_UA_EUR_H = (10, 20)    # EUR/h, Ukrainian shop labour — ASSUMED from 32,783 UAH/month at NBU 51.19 UAH/EUR (handover 5)
COTS_GIMBAL_EUR = (6999.90 / EUR_USD, 8000.0)   # EUR, COTS 640x512 gimbal, ZT30 class: USD 6,999.90 (handover 5) / ASSUMED ceiling
JETSON_EUR = (400, 600)       # EUR, Orin Nano Super (fischer26-whitepaper)
AVIONICS_REST_EUR = (900, 1700)   # EUR, Cube Orange+ class FC, GNSS, air data, RC, carrier + NVMe — ASSUMED
SORTIES_PER_STATION_DAY = 18  # handover 6 (ops): sorties to hold one station 24 h
LOSS_RATES = (0.02, 0.05, 0.10)   # per sortie — ASSUMED sweep; the operator's real figure is owed (handover 8)
FABRIC_EUR_M2 = (18, 32)      # 200 g/m^2 T700-class twill/UD — ASSUMED distributor band
RESIN_EUR_KG = (35, 60)       # laminating system meeting R-LAM-5 — ASSUMED
RESIN_WASTE = 1.30                # mixed / retained in the laminate — ASSUMED
SCRAP_FABRIC = 1.35               # fabric bought / fabric laid (nesting, offcuts) — ASSUMED
CORE_EUR_M2MM = (7.0, 14)       # PMI 51 class, per m^2 per mm — ASSUMED
CONSUMABLE_EUR_M2 = (10, 20)  # peel ply, release film, breather, bag, tape per m^2 bagged — ASSUMED
ADHESIVE_EUR_KG = (60, 120)   # toughened paste — ASSUMED
PAINT_EUR_M2 = (8.0, 18)        # primer + 2K topcoat — ASSUMED
PRINT_EUR_KG = (150, 300)     # PA-CF printed holders, service bureau — ASSUMED
METAL_STRIP_EUR_KG = (40, 90)  # nickel and copper strip, blended — ASSUMED
LC_LABOUR = 0.85                  # learning curve on labour — ASSUMED (hand-layup class)
LC_BOUGHT = 0.95                  # quantity curve on bought items — ASSUMED (price breaks)


def part_material_eur(p):
    """(lo, hi) EUR of fabric, resin, core and consumables for one part."""
    resin_kg = p.ply_m2 * max(0.0, AREAL_TW - FAW) * RESIN_WASTE
    lo = (p.ply_m2 * SCRAP_FABRIC * FABRIC_EUR_M2[0] + resin_kg * RESIN_EUR_KG[0]
          + p.core_m2mm * CORE_EUR_M2MM[0] + p.bag_m2 * CONSUMABLE_EUR_M2[0])
    hi = (p.ply_m2 * SCRAP_FABRIC * FABRIC_EUR_M2[1] + resin_kg * RESIN_EUR_KG[1]
          + p.core_m2mm * CORE_EUR_M2MM[1] + p.bag_m2 * CONSUMABLE_EUR_M2[1])
    return lo, hi


def _parts_eur(prefixes):
    lo = sum(part_material_eur(p)[0] for p in PARTS if p.dwg.startswith(prefixes))
    hi = sum(part_material_eur(p)[1] for p in PARTS if p.dwg.startswith(prefixes))
    return lo, hi


def _adhesive_kg():
    if not HAVE_LAM:
        return 0.0
    w = [v for k, v in lam.WING_ROWS if k.startswith("adhesive")][0]
    p_ = [v for k, v in lam.POD["rows"] if k.startswith("adhesive")][0]
    return w + p_


M_ADHESIVE = _adhesive_kg()

# ═══════════════════════════════════════════ 6. the bill of materials
# (dwg, name, qty, kg, material, source, EUR lo, EUR hi, cost basis, group)
# Structural rows carry their MATERIAL cost here; the labour is in section 7.


# A-10: loft owns the pod's drawn area, lam its laminate. lam lays the shell on a CITED
# snapshot of loft's area; the BOM carries lam's areal mass on loft's LIVE area, the
# difference folded into the pod row (it can be negative: the proud-ball nose, A-50,
# drew a smaller pod than lam's snapshot).
POD_AREA_DELTA_KG = ((([v for k, v in lam.POD["rows"] if k.startswith("shell")] or [0.0])[0]
                      * (POD_SURF / POD_SURF_LAM - 1.0)) if (HAVE_LAM and HAVE_LOFT) else 0.0)


def bom_rows(rec_items=None):
    rec_items = (rec.REC["items"] if HAVE_REC else []) if rec_items is None else rec_items
    R = []

    def add(dwg, name, qty, kg, mat, src, lo, hi, basis, grp):
        R.append(dict(dwg=dwg, name=name, qty=qty, kg=kg, mat=mat, src=src, lo=lo, hi=hi,
                      basis=basis, grp=grp))

    # airframe
    w = _parts_eur(("26E-11",))
    add("26E-100", "wing pair, as laid (incl. flutter balance masses)", 1, M_WING,
        "T700 twill/UD, PMI core, epoxy", "MAKE — lam" if HAVE_LAM else "MAKE — layer 1",
        w[0], w[1], "ply area x ASSUMED rates", "airframe")
    pz = _parts_eur(("26E-21",))
    bulk_note = " (motor bulkhead: install's, 26E-414)" if M_POD < M_POD_LAM_ROW else ""
    area_note = (f"; shell on loft's {POD_SURF:.3f} m^2, {POD_AREA_DELTA_KG:+.3f} kg on lam's cited "
                 f"{POD_SURF_LAM:.3f} m^2" if abs(POD_AREA_DELTA_KG) > 0.0 else "")
    add("26E-200", "pod: shell, frames, gimbal bulkhead, carry-through, pads" + bulk_note + area_note, 1,
        M_POD + POD_AREA_DELTA_KG, "T700 twill, PMI core, epoxy",
        "MAKE — lam" + (" (laminate) on loft's area" if area_note else ""), pz[0], pz[1],
        "ply area x ASSUMED rates", "airframe")
    if HAVE_LOFT:
        add("26E-218", f"wing-body fillet, r {loft.FILLET_R*MM:.0f} mm, both sides", 1, M_FILLET,
            "microballoon/epoxy + carbon strip", "MAKE — loft", FILLER_EUR[0], FILLER_EUR[1],
            "ASSUMED", "airframe")
    kz = _parts_eur(("26E-217",))
    for i, (n_, m_) in enumerate(PACK_STRUCT_BOM_ROWS):
        is_keel = n_.startswith("keel")
        add(f"26E-22{i}", n_, 1, m_, "CFRP" if is_keel or "frame" in n_ else "Al / aramid / steel",
            "MAKE — lam" if is_keel else ("MAKE/BUY — install" if HAVE_INSTALL else "layer 1"),
            kz[0] if is_keel else (40 if "rails" in n_ else 25),
            kz[1] if is_keel else (100 if "rails" in n_ else 70),
            "ply area x ASSUMED rates" if is_keel else "ASSUMED", "airframe")
    t = _parts_eur(("26E-31",))
    boom_lo, boom_hi = 150, 350      # EUR per roll-wrapped prepreg tube to R-LAM-10 — ASSUMED
    add("26E-300", "tail group: h-tail, fins, sockets, tail posts, booms (2 bought)", 1, M_TAIL,
        "T700 twill, PMI, prepreg tubes", "MAKE + BUY (booms) — lam", t[0] + 2 * boom_lo,
        t[1] + 2 * boom_hi, "ply area x rates + 2 tubes ASSUMED", "airframe")
    add("26E-950", "catapult shoe (machined 7075)", 1, _l1("catapult"), "Al 7075-T6",
        "MAKE (CNC) — layer 1 mass", 150, 400, "ASSUMED", "airframe")
    add("26E-190", "adhesive + paint (materials only; masses inside the rows above)", 1, 0.0,
        "epoxy paste, 2K PU", "BUY", M_ADHESIVE * ADHESIVE_EUR_KG[0] + SWET_EXT * PAINT_EUR_M2[0],
        M_ADHESIVE * ADHESIVE_EUR_KG[1] + SWET_EXT * PAINT_EUR_M2[1], "kg / m^2 x ASSUMED", "airframe")
    add("26E-191", "fasteners, inserts, hinges, bushings", 1, 0.0, "A4-70, Ti, Al", "BUY",
        150, 400, "ASSUMED (masses inside the rows)", "airframe")
    # pack
    if HAVE_INSTALL:
        for n_, m_, b_ in install.PACK_MODULE_ROWS:
            if n_ == "cells":
                lo = N_CELLS * (1 + SPARES_FRAC) * CELL_EUR[0]
                hi = N_CELLS * (1 + SPARES_FRAC) * CELL_EUR[1]
                add("26E-501", f"cells, {N_CELLS} + {SPARES_FRAC:.0%} spares, {CELL['name'][:34]}",
                    N_CELLS, m_, "Si-anode 21700", "BUY — quote-only", lo, hi,
                    f"{SI_PREMIUM[0]:.0f}-{SI_PREMIUM[1]:.0f}x the cited P45B price", "pack")
            elif n_.startswith("cell holders"):
                add("26E-502", n_, 4, m_, "PA-CF", "BUY (printed)", m_ * PRINT_EUR_KG[0],
                    m_ * PRINT_EUR_KG[1], "kg x ASSUMED", "pack")
            elif n_.startswith("nickel"):
                add("26E-503", n_, 1, m_, "Ni 200, Cu", "BUY + MAKE", m_ * METAL_STRIP_EUR_KG[0],
                    m_ * METAL_STRIP_EUR_KG[1], "kg x ASSUMED", "pack")
            elif n_.startswith("BMS"):
                add("26E-504", n_, 1, m_, "PCBA", "BUY", 250, 600, "ASSUMED", "pack")
            elif n_.startswith("enclosure"):
                e = _parts_eur(("26E-511",))
                add("26E-511", n_ + " + insulating liner", 1, m_, "CFRP + polyimide", "MAKE",
                    e[0] + 20, e[1] + 60, "ply area x rates + liner ASSUMED", "pack")
            elif n_.startswith("foam"):
                dm = env.FOAM_MASS_DELTA if HAVE_ENV else 0.0
                add("26E-512", f"insulation at env's {env.INS_T_ADOPTED*MM:.0f} mm" if HAVE_ENV else n_, 1,
                    m_ + dm, "closed-cell foam", "BUY", 20, 60, "ASSUMED", "pack")
            elif n_.startswith("heater"):
                add("26E-513", n_, 1, m_, "polyimide film heater", "BUY", 80, 250, "ASSUMED", "pack")
            elif n_.startswith("potting"):
                add("26E-514", n_, 1, m_, "epoxy / PU", "BUY", 30, 80, "ASSUMED", "pack")
            else:
                add("26E-515", n_, 1, m_, "XT90-S class", "BUY", 5.0, 12, "ASSUMED", "pack")
    else:                                                            # pragma: no cover
        add("26E-500", "battery pack (layer 1)", 1, pd.PACK_MASS, "Si-anode", "BUY",
            N_CELLS * CELL_EUR[0], N_CELLS * CELL_EUR[1], "cells only", "pack")
    # propulsion
    if HAVE_INSTALL:
        prop_d_in = (prop.PROP_D if HAVE_PROP else pd.PROP_D) / 0.0254    # m -> in (definition)
        bk = _parts_eur(("26E-414",))
        for n_, m_, _x, b_ in install.ITEMS["motor_group"]:
            if n_ == "motor":
                dwg, lo, hi = "26E-410", MOTOR_EUR[0], MOTOR_EUR[1]
                n_ = "motor, R-PD-MOTOR outrunner (quote-only)"
                basis = (f"QUOTE-ONLY: {MOTOR_QUOTE_FACTOR[0]:.1f}-{MOTOR_QUOTE_FACTOR[1]:.1f}x the cited U11 II "
                         f"(irlock.com) + ASSUMED EU uplift")
            elif n_.startswith("propeller"):
                dwg, lo, hi, basis = "26E-411", PROP_EUR[0], PROP_EUR[1], "ASSUMED, folding CF + hub"
                n_ = f"{n_}, {prop_d_in:.0f} in"
            elif n_.startswith("mount plate"):
                dwg, lo, hi, basis = "26E-412", 80, 200, "ASSUMED, machined 6061 + A4 hardware"
            elif n_.startswith("motor bulkhead"):
                dwg, lo, hi = "26E-414", bk[0], bk[1]
                basis = "ply area x ASSUMED rates (part 26E-414)" if bk[1] > 0 else "ASSUMED"
                if bk[1] <= 0:
                    lo, hi = 30, 80
            elif n_ == "ESC":
                dwg, lo, hi, basis = "26E-415", 150, 400, "ASSUMED, 12S 80 A FOC class"
            elif n_.startswith("ESC heatsink"):
                dwg, lo, hi, basis = "26E-416", 60, 150, "ASSUMED, machined + laminated duct"
            else:
                dwg, lo, hi, basis = "26E-419", 30, 80, "ASSUMED"
            add(dwg, n_, 1, m_, "", f"BUY/MAKE — install ({b_})", lo, hi, basis, "propulsion")
    else:                                                            # pragma: no cover
        add("26E-400", "motor + ESC + prop + mount (layer 1)", 1, M_MOTOR_GROUP, "", "BUY",
            MOTOR_EUR[0] + 350, MOTOR_EUR[1] + 900, "ASSUMED", "propulsion")
    # payload
    n6 = (f"N6: {isr.MWIR_F_N6*MM:.0f} mm MWIR, {isr.TURRET_N6['D']*MM:.0f} mm ball" if HAVE_ISR
          else "N6 (layer 1)")
    add("26E-701", f"cooled-MWIR / EO turret, {n6}", 1, M_GIMBAL, "COTS turret",
        f"BUY — quote ({GIMBAL_SRC})", GIMBAL_EUR[0], GIMBAL_EUR[1],
        f"CITED F.7E band x ASSUMED N6 uplift {N6_UPLIFT[0]:.1f}-{N6_UPLIFT[1]:.1f}", "payload")
    add("26E-702", "Starlink Mini + mount + DC/DC", 1, _l1("Starlink"), "COTS",
        "BUY", STARLINK_EUR[0] + 20, STARLINK_EUR[1] + 60, "CITED + ASSUMED mount", "payload")
    _rt = sysm.RADIO_TIERS[sysm.RADIO_BASELINE] if HAVE_SYS else None
    add("26E-703", f"mast gimbals ({pd.MAST_GIMBAL_N}), three masts each, F.7A class", pd.MAST_GIMBAL_N,
        _l1("mast gimbals"), "rotating pods + receive suite", "BUY/MAKE — F.7A",
        pd.MAST_GIMBAL_N * POD_EUR_EACH[0], pd.MAST_GIMBAL_N * POD_EUR_EACH[1],
        "ASSUMED pods", "payload")
    if _rt is not None:
        # rev 6: the baseline radio is its own BOM line at its own datasheet mass (pd.RADIO_KG), carried once: the
        # avionics line below is layer 1's avionics row LESS this radio. The pods' 0.6 kg each is the pods.
        add("26E-705", f"MANET radio, tier {sysm.RADIO_BASELINE}: {_rt['name']}", 1, M_RADIO, "COTS radio module",
            "BUY — quote (whitepaper band)", _rt["eur"][0], _rt["eur"][1], "CITED radio price band (whitepaper)", "payload")
    add("26E-704", "dorsal dome mast", 1, _l1("dorsal dome"), "radome + emitter", "BUY/MAKE",
        1500, 5000, "ASSUMED", "payload")
    # avionics, harness, servos
    add("26E-801", "avionics: Jetson Orin Nano Super + carrier, Cube Orange+ FC, GNSS, air data, RC, ID set", 1,
        _l1("avionics") - M_RADIO, "COTS", "BUY", JETSON_EUR[0] + AVIONICS_REST_EUR[0], JETSON_EUR[1] + AVIONICS_REST_EUR[1],
        "CITED Jetson (whitepaper EUR 400-600) + ASSUMED rest", "avionics")
    bus_awg = ([r["awg"] for r in sysm.HARNESS if r["kind"] == "bus"] or [None])[0] if HAVE_SYS else None
    add("26E-802", f"harness loom, {L_HARNESS:.1f} m" + (f" (sys, incl. AWG {bus_awg} propulsion bus)"
                                                          if bus_awg else ""), 1,
        M_LOOM, "PTFE/ETFE wire, connectors", "MAKE — sys" if HAVE_SYS else "MAKE — layer 1",
        L_HARNESS * 2.0 + 150, L_HARNESS * 5.0 + 400, "m x ASSUMED + connectors", "avionics")
    if M_UMBILICAL > 0.0:
        add("26E-804", "ground-power umbilical, aircraft side", 1, M_UMBILICAL, "wire + connector",
            "MAKE — ops", UMBILICAL_EUR[0], UMBILICAL_EUR[1], "ASSUMED", "avionics")
    add("26E-803", f"servos ({N_SERVOS}, {SERVO_CLASS}) + linkages, -40 C rated", 1, M_SERVOS, "COTS",
        "BUY — dyn" if HAVE_DYN else "BUY — layer 1", N_SERVOS * SERVO_EUR_EACH[0], N_SERVOS * SERVO_EUR_EACH[1],
        "ASSUMED (R-ENV-5 class)", "avionics")
    # recovery (rec's ADOPTED option, re-converged on the mass it lowers: see REC_BOM below)
    if HAVE_REC:
        rc = {"canopy": (1200, 3000), "suspension": (0.0, 0.0), "riser": (0.0, 0.0),
              "bridle": (0.0, 0.0), "swivel": (40, 120), "bridle attachment": (40, 120),
              "reefing": (rec.N_CUTTERS * 80 + 50, rec.N_CUTTERS * 200 + 120),
              "pilot": (150, 400), "deployment": (80, 250), "bay hatch": (80, 250),
              "canopy release": (100, 300), "sequencer": (150, 400),
              "airbag": (500, 1500), "nose crush block": (30, 90)}
        # A-50 closed: NO turret retract (isr.TURRET_RETRACTS False) — rec's adopted row carries the
        # taller bag for the proud ball (rec.AIRBAG_H0_ADOPTED) and a crush block, not a mechanism
        for i, (n_, m_) in enumerate(rec_items):
            key = next((k for k in sorted(rc, key=len, reverse=True) if n_.startswith(k)), None)
            lo, hi = rc[key] if key else (50, 150)
            basis = ("in the canopy assembly price" if (lo, hi) == (0.0, 0.0) else "ASSUMED")
            add(f"26E-6{i:02d}", n_, 1, m_, "nylon / Al / pyro", "MAKE/BUY — rec", lo, hi, basis, "recovery")
    else:                                                            # pragma: no cover
        add("26E-600", "recovery system (layer 1)", 1, M_REC_SYS, "", "BUY", 2500, 7000, "ASSUMED",
            "recovery")
    # heater kit
    if HAVE_ENV:
        ek = {"heated pitot": (150, 400), "turret window": (50, 150),
              "turret base": (50, 150), "heater controller": (100, 250)}
        for i, (n_, m_, b_) in enumerate(env.ENV_MASS_ROWS):
            if n_.startswith(("pack heater film", "pack foam") + KIT_ROW_PREFIXES):
                continue
            key = next((k for k in ek if n_.startswith(k)), None)
            lo, hi = ek[key] if key else (50, 150)
            add(f"26E-9{i:02d}", n_, 1, m_, "", f"BUY — env ({b_})", lo, hi, "ASSUMED", "env kit")
    else:                                                            # pragma: no cover
        add("26E-900", "heaters (layer 1)", 1, M_HEATER_KIT, "", "BUY", 300, 800, "ASSUMED", "env kit")
    return R


# A-14 (rev 3): the recovery system is sized by the mass it lowers (rec's own rule,
# rec.converge_mass). rec converges on layer 1's airframe; the BOM re-converges rec's
# ADOPTED build-up on the aircraft this BOM weighs — the same fixed point `mass` solves
# on its composed statement, so the two agree row for row when the other rows do.
def _bom_rec_fixed_point(n_iter=200, tol=1e-10):
    if not HAVE_REC:
        return bom_rows(), None
    m = MTOW
    for _ in range(n_iter):
        r = rec.recovery_mass(m)
        R = bom_rows(r["items"])
        m_new = sum(x["kg"] for x in R)
        if abs(m_new - m) < tol:
            return R, rec.recovery_mass(m_new)
        m = m_new
    return R, rec.recovery_mass(m)


BOM, REC_BOM = _bom_rec_fixed_point()
if REC_BOM is not None:
    M_REC_SYS = REC_BOM["m"]                   # kg, rec's adopted system at the BOM's own mass
BOM_MASS = sum(r["kg"] for r in BOM)
BOM_LO = sum(r["lo"] for r in BOM)
BOM_HI = sum(r["hi"] for r in BOM)
GROUPS = ["airframe", "pack", "propulsion", "payload", "avionics", "recovery", "env kit"]


def group_sum(grp, key):
    return sum(r[key] for r in BOM if r["grp"] == grp)


# The mission judged at the BOM mass (A-42): what layer 1's pack buys once the
# aircraft weighs what this BOM says, at the REQUIREMENT pd.T_ONSTATION_REQ (1.5 h,
# clear air, ISA; the 5 % design margin is pd's sizing, not the acceptance line).
MISSION_AT_BOM = pd.mission_energy(BOM_MASS, S, t_station=pd.T_ONSTATION_REQ)
E_REQ_AT_BOM = MISSION_AT_BOM["E_req"]
T_ONSTATION_AT_BOM = ((pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC) - MISSION_AT_BOM["E_climb"]
                       - MISSION_AT_BOM["E_desc"]) / MISSION_AT_BOM["P"])
ATP22_PASSES_AT_BOM = pd.E_USABLE_WH >= E_REQ_AT_BOM
ATP22_MARGIN_WH = pd.E_USABLE_WH - E_REQ_AT_BOM                 # Wh the nominal pack holds over the line
T_MARGIN_AT_BOM_H = T_ONSTATION_AT_BOM - pd.T_ONSTATION_REQ     # h on station over the requirement
PACK_P_MAX_SEARCH = 60     # parallel strings searched in the pack-only resize — a search bound
BUILT_PER_PD_PACK = M_PACK_MODULE / pd.PACK["m_pack"]          # install's module / pd's cell-fraction pack


def pack_resize_at_bom():
    """The smallest 12S pack (whole parallel strings of the baseline cell)
    that flies the requirement at the BOM airframe, holding everything that
    is not the pack or its mounting and the wing area FIXED. The pack module
    scales with install's built/pd ratio and its mounting with the BOM's
    mounting fraction (both ASSUMED linear). A LOWER BOUND on the re-size:
    the wing, recovery system and pod that grow with it belong to pd/`mass`.
    Returns a dict, or None if no P up to PACK_P_MAX_SEARCH closes."""
    m_fixed = BOM_MASS - M_PACK_MODULE - M_PACK_STRUCT
    f_struct = M_PACK_STRUCT / M_PACK_MODULE
    for P in range(PACK["P"], PACK_P_MAX_SEARCH + 1):
        n = pd.PACK_S * P
        e_use = n * CELL["Wh"] * pd.DOD_USABLE
        m_mod = n * CELL["mass"] / pd.PACK_CELL_FRAC * BUILT_PER_PD_PACK
        m = m_fixed + m_mod * (1 + f_struct)
        me = pd.mission_energy(m, S)
        if e_use >= me["E_req"]:
            return dict(P=P, n=n, E_usable=e_use, m_module=m_mod, m=m, E_req=me["E_req"],
                        dm=m - BOM_MASS, ws=m / S)
    return None


PACK_RESIZE = pack_resize_at_bom()

# ═══════════════════════════════════════════ 7. labour, unit cost, the lot
ATP_H_PER_LINE = 0.5       # h per ATP line on average, set-up included — ASSUMED
ASSY_GROUP = {"wing close-out": "airframe", "ailerons": "airframe", "pod:": "airframe",
              "root fittings": "airframe", "tail group": "airframe", "hatches": "airframe",
              "wing-body fillet": "airframe",
              "paint": "airframe", "harness": "avionics", "avionics": "avionics",
              "payload": "payload", "propulsion": "propulsion", "recovery": "recovery",
              "heater kit": "env kit", "final": "airframe"}


def labour_by_group():
    """T1 labour hours by BOM group."""
    h = {g: 0.0 for g in GROUPS}
    for p in PARTS:
        grp = ("pack" if p.dwg.startswith("26E-5") else
               "propulsion" if p.dwg.startswith("26E-4") else "airframe")
        h[grp] += PART_HOURS[p.dwg]["total"]
    for nm, hh in ASSY_ROWS:
        g = next(v for k, v in ASSY_GROUP.items() if nm.startswith(k))
        h[g] += hh
    h["pack"] += H_PACK_LINE
    return h


def wright_avg(lc, n):
    """Average of units 1..n on a Wright unit curve T_k = T_1 k^b, b = log2(lc)."""
    b = math.log(lc, 2)
    return sum(k ** b for k in range(1, n + 1)) / n


def unit_k(lc, k):
    return k ** math.log(lc, 2)


H_GROUP = labour_by_group()
# the ATP is labour too; its line count is set in section 10, so it is costed there


def cost_split(h_atp):
    """T1 unit cost by group (lo, hi): bought/material + labour at the rate."""
    out = {}
    for g in GROUPS:
        bl, bh = group_sum(g, "lo"), group_sum(g, "hi")
        hl = H_GROUP[g]
        out[g] = dict(bought=(bl, bh), hours=hl, labour=(hl * LABOUR_EUR_H[0], hl * LABOUR_EUR_H[1]),
                      total=(bl + hl * LABOUR_EUR_H[0], bh + hl * LABOUR_EUR_H[1]))
    out["ATP + first-flight"] = dict(bought=(0.0, 0.0), hours=h_atp,
                                     labour=(h_atp * LABOUR_EUR_H[0], h_atp * LABOUR_EUR_H[1]),
                                     total=(h_atp * LABOUR_EUR_H[0], h_atp * LABOUR_EUR_H[1]))
    return out


# ═══════════════════════════════════════════ 8. GD&T on the interfaces that fly
# ASME Y14.5-2018. Datum A: the pod's pack-rail plane (the keel caps, as
# drilled in the pod jig); datum B: the aircraft plane of symmetry; datum C: the
# front face of the wing carry-through frame (the spar station).
CLOSE_FIT = 0.05e-3        # m, hole over bolt at the bearing-critical joints (net fit) — ASSUMED practice
INC_TOL_DEG = 0.10         # deg, tail and wing incidence — the brief's "a tenth of a degree"
N_INC_CONTRIB = 3          # tail incidence contributors: jig template, socket bond, tail-post bond
TURRET_TILT_TOL_DEG = 0.50  # deg, mechanical tilt of the turret ring (calibrated out in flight) — ASSUMED
RING_FRAC = 0.80           # turret mounting-ring diameter / ball diameter — ASSUMED
RING_FLAT = 0.05e-3        # m, turret ring flatness — ASSUMED (COTS turret interface class)
SHOE_YAW_TOL_DEG = 0.20    # deg, shoe guide axis to datum B — ASSUMED
SHOE_X_TOL = 2.0e-3        # m, shoe station along x — ASSUMED
THRUST_TOL_DEG = 0.25      # deg, motor face perpendicular to the thrust axis — ASSUMED
D_TURRET_BOLT = 0.004      # m, M4 turret ring bolts — ASSUMED (COTS interface class)
D_MOTOR_BOLT = install.D_BOLT_MOUNT if HAVE_INSTALL else 0.005


def floating_fastener(d_bolt, fit=CLOSE_FIT):
    """Position tolerance (diameter, at MMC) for a floating-fastener pattern:
    T = H - F. Returns (H, T)."""
    H = d_bolt + fit
    return H, H - d_bolt


def fixed_fastener(d_bolt, fit=CLOSE_FIT):
    """T = (H - F)/2 for a fixed-fastener pattern (bolt threaded into one part)."""
    H = d_bolt + fit
    return H, (H - d_bolt) / 2


def tail_incidence_sensitivity():
    """Elevator trim per degree of tail incidence at mid CG, cruise (sd.trim),
    and the trim reserve the envelope leaves."""
    cg_f, cg_a = sd.CG_FWD, sd.CG_AFT
    cg_m = 0.5 * (cg_f + cg_a)
    d = INC_TOL_DEG
    de0 = sd.trim(cg_m)[2]
    de1 = sd.trim(cg_m, i_t_deg=sd.I_TAIL_DEG + d)[2]
    dde_dit = (de1 - de0) / d
    worst = max(abs(sd.trim(c)[2]) for c in (cg_f, cg_a))
    reserve = sd.DE_MAX * sd.DE_RESERVE - worst
    return dict(dde_dit=dde_dit, de_tol=abs(dde_dit) * INC_TOL_DEG, worst=worst, reserve=reserve)


TAIL_SENS = tail_incidence_sensitivity()
INC_TOL_EACH_DEG = INC_TOL_DEG / math.sqrt(N_INC_CONTRIB)
L_SOCKET = lam.BOOM_SOCKET["l"] if HAVE_LAM else 0.04
GDT_ROOT = floating_fastener(sd.D_ROOT_BOLT)
GDT_SHOE = floating_fastener(sd.D_SHOE_BOLT)
GDT_TURRET = fixed_fastener(D_TURRET_BOLT)
GDT_MOTOR = fixed_fastener(D_MOTOR_BOLT)
D_RING = RING_FRAC * pd.GIMBAL_D
PCD_MOTOR = install.PCD_MOTOR if HAVE_INSTALL else 0.06
# The shoe is proofed at the heavier of layer 1's MTOW and what this BOM weighs:
# the article on the rail is the built one.
M_LAUNCH = max(MTOW, BOM_MASS)
A_G_LAUNCH = pd.launch_case(m=M_LAUNCH)["a_g"]
P_SHOE_LIMIT = A_G_LAUNCH * M_LAUNCH * G0
T_STATIC = prop.T_STATIC_SL_N if HAVE_PROP else pd.launch_case()["T_static"]
X_CG_FULL = pd.statement()[1]


def gdt_callouts():
    """(interface, feature, control, tolerance text, why — computed)."""
    ts = TAIL_SENS
    rows = [
        ("wing root fittings", f"{sd.N_ROOT_BOLT} x M{sd.D_ROOT_BOLT*MM:.0f} holes, H {GDT_ROOT[0]*MM:.2f} mm",
         "position at MMC to A-B-C", f"dia {GDT_ROOT[1]*MM:.3f} mm",
         f"floating fastener T = H - F on a {CLOSE_FIT*MM:.2f} mm net fit: the bearing joint of sd 4a"),
        ("wing root rib", "chord line", "angularity to A", f"+/-{INC_TOL_DEG:.2f} deg "
         f"({pd.C_ROOT*MM*math.tan(math.radians(INC_TOL_DEG)):.2f} mm over the root chord)",
         f"incidence {pd.INCIDENCE:.1f} deg sets the pod attitude and the turret's nadir"),
        ("boom sockets", f"bore axis over {L_SOCKET*MM:.0f} mm", "angularity to A (pitch), jig-bonded",
         f"{L_SOCKET*MM*math.tan(math.radians(INC_TOL_EACH_DEG)):.3f} mm zone",
         f"one of {N_INC_CONTRIB} RSS contributors of +/-{INC_TOL_DEG:.2f} deg tail incidence"),
        ("tail posts / h-tail", f"chord line, c {pd.C_HT*MM:.0f} mm", "profile to the incidence jig",
         f"{pd.C_HT*MM*math.tan(math.radians(INC_TOL_EACH_DEG)):.2f} mm over the chord",
         f"i_t {sd.I_TAIL_DEG:+.1f} deg; 0.1 deg = {ts['de_tol']:.2f} deg elevator trim"),
        ("turret ring", f"face on dia {D_RING*MM:.0f} mm", "flatness / parallelism to A",
         f"{RING_FLAT*MM:.2f} mm / {D_RING*MM*math.tan(math.radians(TURRET_TILT_TOL_DEG)):.2f} mm",
         f"{TURRET_TILT_TOL_DEG:.1f} deg tilt, calibrated to "
         f"{isr.GEO_BORESIGHT if HAVE_ISR else TURRET_TILT_TOL_DEG:.2f} deg residual (isr)"),
        ("turret ring", f"M{D_TURRET_BOLT*MM:.0f} bolt circle, H {GDT_TURRET[0]*MM:.2f} mm",
         "position at MMC to A-B", f"dia {GDT_TURRET[1]*MM:.3f} mm", "fixed fastener (threaded inserts)"),
        ("catapult shoe", f"{sd.N_SHOE_BOLT} x M{sd.D_SHOE_BOLT*MM:.0f}, H {GDT_SHOE[0]*MM:.2f} mm",
         "position at MMC to A-B-C", f"dia {GDT_SHOE[1]*MM:.3f} mm", "floating fastener, into lam's keel pad"),
        ("catapult shoe", "guide axis", "parallelism to B (yaw)", f"+/-{SHOE_YAW_TOL_DEG:.1f} deg",
         f"{P_SHOE_LIMIT*math.sin(math.radians(SHOE_YAW_TOL_DEG)):.0f} N side load on the rail at the limit "
         f"{P_SHOE_LIMIT:.0f} N"),
        ("catapult shoe", "station x", "position to C", f"+/-{SHOE_X_TOL*MM:.0f} mm",
         f"{P_SHOE_LIMIT*SHOE_X_TOL:.1f} Nm of pitch on the rail per tolerance"),
        ("prop bulkhead", f"motor face, PCD {PCD_MOTOR*MM:.0f} mm", "perpendicularity to the thrust axis",
         f"{PCD_MOTOR*MM*math.tan(math.radians(THRUST_TOL_DEG)):.2f} mm zone ({THRUST_TOL_DEG:.2f} deg)",
         f"{T_STATIC*math.sin(math.radians(THRUST_TOL_DEG)):.2f} N side thrust x "
         f"{pd.X_MOTOR - X_CG_FULL:.2f} m = "
         f"{T_STATIC*math.sin(math.radians(THRUST_TOL_DEG))*(pd.X_MOTOR - X_CG_FULL):.2f} Nm yaw at static"),
        ("prop bulkhead", f"4 x M{D_MOTOR_BOLT*MM:.0f} on PCD, H {GDT_MOTOR[0]*MM:.2f} mm",
         "position at MMC to the thrust axis", f"dia {GDT_MOTOR[1]*MM:.3f} mm", "fixed fastener (standoffs)"),
    ]
    return rows


GDT = gdt_callouts()

# ═══════════════════════════════════════════ 9. the pack-bay stack-up
# Across the pod at the height of the pack module's corner, where loft's
# superellipse inner mould line is tightest (it touches the module plus
# ITEM_CLEAR there by construction). Each contributor: (name, nominal m,
# +/- tolerance m, source).
HOLDER_TOL = 0.20e-3       # m, printed holder overall width — ASSUMED (PA-CF, +/-0.1 mm per 100 mm)
FOAM_TOL = 0.50e-3         # m, per face, cut closed-cell foam — ASSUMED
FILM_T = 0.30e-3           # m, polyimide heater film with its adhesive — ASSUMED class
MOULD_OML_TOL = 0.30e-3    # m, per side, pod OML from the female mould — ASSUMED
T_INS_BAY = loft.T_INS_LOFT if HAVE_LOFT else (env.INS_T_ADOPTED if HAVE_ENV else 0.010)
ENCL_T = loft.PACK_ENCL_T if HAVE_LOFT else 0.003
CLEAR_BAY = loft.ITEM_CLEAR if HAVE_LOFT else 0.005
WALL_T = loft.POD_WALL_T if HAVE_LOFT else 0.004
PLY_TOL_FRAC = lam.SBS_TOL if HAVE_LAM else 0.10          # lam's cured-ply band (R-LAM-1)
N_COLS = pd.volume_closure()["cols"]
PITCH = pd.volume_closure()["pitch"]
H_BLOCK = pd.volume_closure()["H2"]


def pod_inner_halfwidth_at(z_half):
    """Inner half-width of the pack-bay section at height z (from the
    section centre), on loft's superellipse; layer 1's rectangle if absent."""
    if HAVE_LOFT:
        a, b, _zc, n = loft.POD.inner(loft.X_PACK_LOFT)
        r = 1.0 - (abs(z_half) / b) ** n
        return a * max(r, 0.0) ** (1.0 / n)
    return pd.volume_closure()["W_in"] / 2


def stack_up():
    """Width stack at the corner height. Returns rows, gap nominal, worst-case
    and RSS minimum gap, and the available inner width."""
    film_share = FILM_T
    enc_only = ENCL_T - film_share
    rows = [
        (f"cells, {N_COLS} x dia {pd.CELL_D*MM:.1f} mm", N_COLS * pd.CELL_D, 0.0,
         "pd.CELL_D; the holder pitch, not the can, sets the width"),
        (f"holder webs, {N_COLS} x {(PITCH - pd.CELL_D)*MM:.1f} mm", N_COLS * (PITCH - pd.CELL_D), HOLDER_TOL,
         "pd.volume_closure() pitch"),
        (f"insulation, 2 x {T_INS_BAY*MM:.1f} mm", 2 * T_INS_BAY, 2 * FOAM_TOL,
         "env adopted, via loft" if HAVE_LOFT else "env / install"),
        (f"heater film, 2 x {film_share*MM:.1f} mm", 2 * film_share, 2 * PLY_TOL_FRAC * film_share,
         "ASSUMED, inside loft's enclosure allowance"),
        (f"enclosure + liner, 2 x {enc_only*MM:.1f} mm", 2 * enc_only, 2 * PLY_TOL_FRAC * enc_only,
         "loft PACK_ENCL_T less the film; lam's ply band"),
    ]
    module_w = sum(r[1] for r in rows)
    z_corner = H_BLOCK / 2 + T_INS_BAY + ENCL_T + CLEAR_BAY
    w_in = 2 * pod_inner_halfwidth_at(z_corner)
    wall_tol = PLY_TOL_FRAC * WALL_T
    avail_tol = 2 * (wall_tol + MOULD_OML_TOL)
    gap = w_in - module_w
    tols = [r[2] for r in rows] + [avail_tol]
    worst = gap - sum(tols)
    rss = gap - math.sqrt(sum(t * t for t in tols))
    return dict(rows=rows, module_w=module_w, z=z_corner, w_in=w_in, gap=gap, worst=worst, rss=rss,
                avail_tol=avail_tol, wall_tol=wall_tol, w_mid=2 * pod_inner_halfwidth_at(0.0))


STACK = stack_up()
LOFT_SECTION_TIGHT = HAVE_LOFT and abs(STACK["gap"] - 2 * CLEAR_BAY) < 1e-6   # loft drew the section on the module
# The per-side allowance layer 1 subtracts from its inside width before it
# counts cell columns (pd.PACK_WALL_ALLOW, a snapshot of this file's v1
# stack). Re-derived here: everything across the module that is not the cell
# block's columns — insulation, film, enclosure — plus the clearance, per side.
BLOCK_W_CELLS = N_COLS * PITCH
WALL_ALLOW_MFG = (STACK["module_w"] + 2 * CLEAR_BAY - BLOCK_W_CELLS) / 2
WALL_ALLOW_TOL = FOAM_TOL  # m: agreement inside one cut-foam tolerance per side is "converged" — ASSUMED
WALL_ALLOW_DELTA = WALL_ALLOW_MFG - pd.PACK_WALL_ALLOW
WALL_ALLOW_CONVERGED = abs(WALL_ALLOW_DELTA) <= WALL_ALLOW_TOL
_VC = pd.volume_closure()
W_IN_CELLS_MFG = _VC["W_in"] + 2 * pd.PACK_WALL_ALLOW - 2 * WALL_ALLOW_MFG   # pd's width, mfg's allowance
COLS_MFG = int(W_IN_CELLS_MFG // PITCH)
COLS_HOLD = COLS_MFG >= N_COLS           # the correction does not cost a column on this aircraft

# ═══════════════════════════════════════════ 10. acceptance test procedure
# Every line: (id, item, method, lower, upper, unit, source). A bound that does
# not apply is None; at least one is a finite number (asserted in selfcheck).
WEIGH_TOL = lam.WEIGH_TOL if HAVE_LAM else 0.05
LOAD_TOL = 0.02            # applied root moment within +/-2 % of the target — ASSUMED rig practice
PERM_SET_FRAC = 0.02       # permanent tip set / peak deflection after unload — ASSUMED
HOLD_S = 3.0               # s held at proof load — CS-23.305 practice (ASSUMED here)
THROW_TOL_DEG = 1.0        # deg on each control throw — ASSUMED
FREEPLAY_DEG = 0.25        # deg, control-surface free play at the hinge — ASSUMED (small-UAS class)
BAL_TOL = 0.05             # balance mass within +/-5 % of flutter's figure — ASSUMED
GROUP_V_SPREAD_MV = 20.0   # mV between series groups after balancing — ASSUMED
COLD_CAP_FRAC = 0.70       # usable energy at -20 C / at +25 C, the no-heater fallback — ASSUMED
HEATER_R_TOL = 0.10        # heater film resistance band — ASSUMED
THERMOSTAT_TOL_K = 2.0     # K on the heater set-point — ASSUMED
LEAK_FRAC_MIN = 0.01       # pitot-static leak per minute at the test pressure — ASSUMED
PITOT_TEST_Q_FACTOR = 1.5  # test pressure / q at V_D — ASSUMED
IAS_TOL = 0.5              # m/s indicated against the reference manometer — ASSUMED
PACK_MASS_TOL = WEIGH_TOL
REC_MASS_TOL = 0.05        # packed recovery mass band — ASSUMED
CUTTER_DELAY_TOL = 0.05    # s on each cutter delay — ASSUMED
BAG_FILL_S = 10.0          # s, blower pre-fill to rec's pressure — ASSUMED
GNSS_CN0_DROP_DB = 3.0     # dB, C/N0 loss with every transmitter keyed — ASSUMED
C2_LOSS_FRAC = 0.01        # packet loss at the range check — ASSUMED
C2_RANGE_M = 100.0         # m, ground range check distance — ASSUMED
MAG_DEV_DEG = 5.0          # deg, compass deviation with the motor at cruise current — ASSUMED
SOC_LAUNCH_MIN = 0.95      # state of charge at launch — ASSUMED
FF_DE_TOL = 2.0            # deg, measured cruise elevator vs sd.trim — ASSUMED
FF_P_TOL = 0.15            # station power vs layer 1 — ASSUMED
FF_SINK_TOL = 0.10         # sink under canopy vs rec — ASSUMED
H_DEPLOY_TOL = 20.0        # m on the deployment height — ASSUMED
SHOE_SET_MM = 0.1          # mm permanent set after the shoe pull — ASSUMED
X_NP = sd.neutral_point()[0]


def _cg_frac_of(**kw):
    return pd.cg_frac(pd.statement(pd.mass_items(**kw))[1])


def atp_lines():
    L = []

    def add(i, item, method, lo, hi, unit, src):
        L.append(dict(id=i, item=item, method=method, lo=lo, hi=hi, unit=unit, src=src))

    # ── weighing and CG
    add("ATP-1", "aircraft mass, full set, pack fitted", "3-point scales", BOM_MASS * (1 - WEIGH_TOL),
        BOM_MASS * (1 + WEIGH_TOL), "kg", f"this BOM +/-{WEIGH_TOL:.0%} (R-LAM-14 band)")
    m_np = BOM_MASS - M_PACK_MODULE
    add("ATP-2", "aircraft mass, pack removed", "3-point scales", m_np * (1 - WEIGH_TOL),
        m_np * (1 + WEIGH_TOL), "kg", "this BOM less the pack module")
    lo_cg, hi_cg = X_NP - pd.SM_GATE_HI, X_NP - pd.SM_GATE
    add("ATP-3", "CG, full set (x/MAC)", "3-point scales, datum C", lo_cg, hi_cg, "MAC",
        f"static margin {pd.SM_GATE:.2f}-{pd.SM_GATE_HI:.2f} on x_np {X_NP:.3f} (pd.cg_envelope, sd)")
    add("ATP-4", "CG, salvage gimbal, no Starlink, masts off (x/MAC)", "3-point scales", lo_cg, hi_cg,
        "MAC", "the lightest fit in pd.cg_cases()")
    # ── structure
    ys, _w, _sh, mo = sd.spanwise_loads(N_LIMIT_POS)
    add("ATP-5", f"wing proof +{N_LIMIT_POS:.2f} g: applied root moment, one wing", "whiffletree, Schrenk",
        mo[0] * (1 - LOAD_TOL), mo[0] * (1 + LOAD_TOL), "N m", f"sd.spanwise_loads, held {HOLD_S:.0f} s")
    if HAVE_FLUTTER:
        tip_lo, tip_hi = fl.TIP_DEFL_MIN, fl.TIP_DEFL_MAX
        tsrc = f"flutter's band about {fl.TIP_DEFL*MM:.0f} mm on this wing (R-FLUT-PROOF)"
        tn = sorted((fl.tip_deflection_box(skin_E=fl.E_SKIN_HI, E_scale=1 + fl.E_SCATTER, n_factor=N_LIMIT_NEG),
                     fl.tip_deflection_box(skin_E=fl.E_SKIN_LO, E_scale=1 - fl.E_SCATTER, n_factor=N_LIMIT_NEG)))
    else:                                                            # pragma: no cover
        d0 = sd.deflection()[0]
        tip_lo, tip_hi, tsrc = 0.5 * d0, d0, "sd caps-only figure (upper bound; caveat: skins ignored)"
        tn = sorted((d0 * N_LIMIT_NEG / N_LIMIT_POS, 0.5 * d0 * N_LIMIT_NEG / N_LIMIT_POS))
    add("ATP-6", f"tip deflection at +{N_LIMIT_POS:.2f} g", "tip transducer", tip_lo * MM, tip_hi * MM, "mm", tsrc)
    add("ATP-7", "permanent tip set after unloading", "tip transducer", None, PERM_SET_FRAC * tip_hi * MM, "mm",
        f"{PERM_SET_FRAC:.0%} of the band top")
    add("ATP-8", f"tip deflection at {N_LIMIT_NEG:.2f} g", "inverted whiffletree", tn[0] * MM, tn[1] * MM, "mm",
        "flutter's box at the negative limit" if HAVE_FLUTTER else "sd, scaled")
    if HAVE_FLUTTER:
        add("ATP-9", "GVT: wing first bending", "shaker, soft supports", fl.F1_BEND * (1 - fl.GVT_TOL),
            fl.F1_BEND * (1 + fl.GVT_TOL), "Hz", "flutter F1_BEND, GVT_TOL (R-FLUT-GVT-1)")
        add("ATP-10", "GVT: tail heave on the booms", "shaker", fl.F_TAIL_HEAVE * (1 - fl.GVT_TOL),
            fl.F_TAIL_HEAVE * (1 + fl.GVT_TOL), "Hz", "flutter F_TAIL_HEAVE")
    p_pull = max(P_SHOE_LIMIT, (ops.N_X_PEAK_CORNER * M_LAUNCH * G0) if HAVE_OPS else 0.0)
    add("ATP-11", "catapult shoe pull, proof at limit", "pull rig, held 3 s", p_pull, p_pull * (1 + LOAD_TOL), "N",
        f"max(pd launch g, ops peak at the corner) x {M_LAUNCH:.2f} kg (the heavier of MTOW and the BOM)")
    add("ATP-12", "catapult shoe permanent set", "dial gauge", None, SHOE_SET_MM, "mm", "ASSUMED")
    # ── rigging
    if HAVE_LAM:
        rf = lam.ROOT_FIT
        add("ATP-50", f"root lug (fitting pad) cured thickness, each pad ({rf['n_pl']} plies)", "micrometer at "
            "4 points", rf["t_req"] * MM, lam.ROOT_FIT_T * (1 + PLY_TOL_FRAC) * MM, "mm",
            f"lam t_req {rf['t_req']*MM:.2f} mm ({rf['env']}, fitting factor) to lam ROOT_FIT_T "
            f"{lam.ROOT_FIT_T*MM:.2f} mm + the ply band")
    add("ATP-13", "tail incidence, each boom", "inclinometer on the jig datum", sd.I_TAIL_DEG - INC_TOL_DEG,
        sd.I_TAIL_DEG + INC_TOL_DEG, "deg", "sd.I_TAIL_DEG +/- the GD&T tolerance")
    add("ATP-14", "wing incidence, L and R root", "inclinometer to datum A", pd.INCIDENCE - INC_TOL_DEG,
        pd.INCIDENCE + INC_TOL_DEG, "deg", "pd.INCIDENCE")
    add("ATP-15", "wing incidence, L-R difference", "inclinometer", None, INC_TOL_DEG / 2, "deg", "ASSUMED half band")
    for i, (nm, mx) in enumerate((("aileron", sd.DA_MAX), ("elevator", sd.DE_MAX), ("rudder", sd.DR_MAX))):
        add(f"ATP-{16 + i}", f"{nm} throw, each direction", "protractor at the hinge", mx - THROW_TOL_DEG,
            mx + THROW_TOL_DEG, "deg", f"sd.{('DA_MAX', 'DE_MAX', 'DR_MAX')[i]}")
    add("ATP-19", "free play, every surface", "dial gauge at the trailing edge", None, FREEPLAY_DEG, "deg", "ASSUMED")
    if HAVE_FLUTTER:
        add("ATP-20", "aileron balance mass, each", "scale", fl.M_BAL_AIL_EACH * (1 - BAL_TOL) * MM,
            fl.M_BAL_AIL_EACH * (1 + BAL_TOL) * MM, "g", "flutter M_BAL_AIL_EACH (R-FLUT-AIL-BAL)")
    # ── pack
    add("ATP-21", "cell grading: capacity about the lot median", "grader, 0.5 C", -GRADE_CAP_TOL * PCT,
        GRADE_CAP_TOL * PCT, "%", "ASSUMED")
    add("ATP-22", "pack usable energy, +25 C, 0.2 C to cut-off", "pack cycler", E_REQ_AT_BOM, None, "Wh",
        f"the {pd.T_ONSTATION_REQ:.1f} h mission at this BOM's {BOM_MASS:.2f} kg (A-42); nominal "
        f"{pd.E_USABLE_WH:,.0f} Wh {'leaves' if ATP22_PASSES_AT_BOM else 'is SHORT by'} "
        f"{abs(ATP22_MARGIN_WH):,.0f} Wh ({ATP22_MARGIN_WH / E_REQ_AT_BOM:+.1%}; {T_MARGIN_AT_BOM_H*60:+.1f} min "
        f"on station)")
    add("ATP-23", "pack usable energy, -20 C soak, 0.2 C", "chamber + cycler", COLD_CAP_FRAC * pd.E_USABLE_WH,
        None, "Wh", f"ASSUMED {COLD_CAP_FRAC:.0%} of nominal; the heater-failure case (R-PD-CELL)")
    ins = max(INS_R_OHM_PER_V * pd.V_BUS_MAX, INS_R_PRODUCTION)
    add("ATP-24", f"insulation, pack +/- to airframe at {MEGGER_V:.0f} V DC", "megger", ins / 1e6, None, "MOhm",
        f"max(ISO 6469-1 {INS_R_OHM_PER_V:.0f} ohm/V, production {INS_R_PRODUCTION/1e6:.0f} MOhm)")
    add("ATP-25", "series-group voltage spread after balance", "BMS readout", None, GROUP_V_SPREAD_MV, "mV", "ASSUMED")
    i_max = install.I_MAX_A if HAVE_INSTALL else pd.MOTOR_I_MAX * pd.MOTOR_POWER_FACTOR
    fuse = install.FUSE_RATING_A if HAVE_INSTALL else i_max * 4 / 3
    add("ATP-26", "BMS over-current trip", "load bank", i_max, fuse, "A",
        "above the R-PD-MOTOR climb current (install I_MAX_A), below install's fuse")
    add("ATP-27", "pack module mass", "scale", M_PACK_MODULE * (1 - PACK_MASS_TOL),
        M_PACK_MODULE * (1 + PACK_MASS_TOL), "kg", "install + env")
    if HAVE_ENV:
        r_h = pd.V_BUS_NOM ** 2 / env.P_FILM_W
        add("ATP-28", "pack heater film resistance", "4-wire ohmmeter", r_h * (1 - HEATER_R_TOL),
            r_h * (1 + HEATER_R_TOL), "ohm", f"V_BUS_NOM^2 / env P_FILM_W {env.P_FILM_W:.0f} W")
        add("ATP-29", "pack heater set-point", "NTC + chamber", env.T_SET_PACK_C - THERMOSTAT_TOL_K,
            env.T_SET_PACK_C + THERMOSTAT_TOL_K, "C", "env T_SET_PACK_C (R-PD-PACK-T)")
        add("ATP-30", "pitot heater power at bus voltage", "wattmeter", env.P_PITOT_ICING_W, None, "W",
            "env P_PITOT_ICING_W (R-ENV-10)")
    # ── air data
    q_vd = 0.5 * pd.RHO_SL * sd.V_D ** 2 * PITOT_TEST_Q_FACTOR
    add("ATP-31", f"pitot-static leak at {q_vd:.0f} Pa", "pressure hold, 1 min", None, LEAK_FRAC_MIN * q_vd, "Pa",
        f"{PITOT_TEST_Q_FACTOR:.1f} x q at V_D")
    add("ATP-32", "indicated airspeed error, 3 points to V_D", "reference manometer", -IAS_TOL, IAS_TOL, "m/s",
        "ASSUMED")
    # ── payload
    if HAVE_ISR:
        ifov = isr.MWIR_PITCH / isr.MWIR_F_N6 * 1e6
        add("ATP-33", "EO-to-MWIR boresight registration", "collimator target", None, ifov, "urad",
            f"one MWIR IFOV at the N6's {isr.MWIR_F_N6*MM:.0f} mm")
        add("ATP-34", "turret-to-INS boresight residual after calibration", "surveyed targets", None,
            isr.GEO_BORESIGHT, "deg", "isr GEO_BORESIGHT")
    add("ATP-35", "turret ring tilt as installed", "inclinometer to datum A", None, TURRET_TILT_TOL_DEG, "deg",
        "GD&T, the calibratable range")
    if HAVE_LOFT:
        add("ATP-36", "Starlink sky view: highest obstruction elevation", "inclinometer from the dish centre",
            None, loft.STARLINK_SKY_ELEV, "deg", "loft STARLINK_SKY_ELEV")
    if HAVE_SYS:
        add("ATP-37", "Starlink uplink throughput on the ground", "iperf to the GCS", sysm.UPLINK_NEED_MBPS, None,
            "Mbit/s", "sys UPLINK_NEED_MBPS")
    # ── recovery
    if HAVE_REC:
        mp = rec.REC["m_para"]
        add("ATP-38", "recovery pack mass", "scale", mp * (1 - REC_MASS_TOL), mp * (1 + REC_MASS_TOL), "kg",
            "rec m_para")
        add("ATP-39", "packed canopy volume", "displacement", None, rec.bay_volume()[0] * MM, "L",
            "rec bay_volume() (R-REC-5)")
        for j, dly in enumerate(rec.DELAYS):
            add(f"ATP-40{'abcdefgh'[j]}", f"reefing cutter delay, stage {j + 1} ({rec.CUTTERS_PER_EVENT} cutters)",
                "firing on the bench", dly - CUTTER_DELAY_TOL, dly + CUTTER_DELAY_TOL, "s", "rec DELAYS")
        add("ATP-41", "pilot-chute spring launch velocity", "high-speed video", rec.PILOT_SPRING_V, None, "m/s",
            "rec PILOT_SPRING_V")
        add("ATP-42", "airbag pre-fill time to rec's pressure", "stopwatch + gauge", None, BAG_FILL_S, "s",
            f"rec P_PREFILL {rec.P_PREFILL:.0f} Pa")
    if HAVE_INSTALL:
        add("ATP-43", "motor braked, prop folded after the recovery command", "tachometer", None,
            install.RPM_FOLD_CONFIRM, "rpm", f"within {install.T_FOLD_S:.1f} s (R-INSTALL-1)")
        rpm = install.RPM_BAND[1]
        u = install.PROP_MASS_INST * install.G_BALANCE / (2 * math.pi * rpm / MIN_PER_H) * 1e6
        add("ATP-44", "propeller residual unbalance", "balancing stand", None, u, "g mm",
            f"G{install.G_BALANCE*MM:.1f} at {rpm:,.0f} rpm (R-INSTALL-3)")
        add("ATP-45", "pack swap, no tools", "stopwatch", None, install.T_SWAP_REQ_S, "s", "R-INSTALL-8")
    if HAVE_PROP:
        add("ATP-46", "static thrust, full power, SL-corrected", "thrust stand",
            prop.T_STATIC_SL_N * (1 - prop.BEMT_STATIC_OPTIMISM), None, "N", "prop, less its BEMT optimism")
    # ── RF
    add("ATP-47", "GNSS C/N0 loss, every transmitter keyed", "receiver log", None, GNSS_CN0_DROP_DB, "dB", "ASSUMED")
    fade = sysm.FADE_MARGIN_DB if HAVE_SYS else 10.0
    add("ATP-48", f"C2 packet loss at {C2_RANGE_M:.0f} m with {fade:.0f} dB inserted", "range check", None,
        C2_LOSS_FRAC * PCT, "%", "sys FADE_MARGIN_DB")
    add("ATP-49", "magnetometer deviation, motor at cruise current", "compass swing", None, MAG_DEV_DEG, "deg",
        "ASSUMED")
    # ── first-flight card
    if HAVE_OPS:
        add("FF-1", "mean surface wind at launch", "anemometer", None, ops.W_LAUNCH_MAX, "m/s", "ops W_LAUNCH_MAX")
        add("FF-2", "mean crosswind at launch", "anemometer", None, ops.XWIND_MEAN_LIMIT, "m/s", "ops (R-SD-XWIND)")
    if HAVE_ENV:
        add("FF-3", "pack temperature at launch", "BMS", env.T_SET_PACK_C, env.T_PACK_LAUNCH_GATE_C, "C",
            "env (R-ENV-8)")
    add("FF-4", "state of charge at launch", "BMS", SOC_LAUNCH_MIN * PCT, None, "%", "ASSUMED")
    add("FF-5", "climb gradient after release", "air data log", pd.CAT_CLIMB_GATE * PCT, None, "%",
        "pd CAT_CLIMB_GATE")
    de_pred = sd.trim(pd.cg_frac(X_CG_FULL))[2]
    add("FF-6", "cruise elevator trim", "servo log", de_pred - FF_DE_TOL, de_pred + FF_DE_TOL, "deg",
        "sd.trim at the full-set CG")
    p_st = MISSION_AT_BOM["P"]
    add("FF-7", "station power at V_C", "BMS power log", p_st * (1 - FF_P_TOL),
        p_st * (1 + FF_P_TOL), "W", f"pd.mission_energy at this BOM's mass (pd's {pd.P_CRUISE_W:.0f} W at MTOW)")
    if HAVE_REC:
        add("FF-8", "recovery deployment height AGL", "log", rec.H_DEPLOY_NOM - H_DEPLOY_TOL,
            rec.H_DEPLOY_NOM + H_DEPLOY_TOL, "m", "rec H_DEPLOY_NOM")
        add("FF-9", "sink under canopy, design field", "log", rec.V_SINK_DESIGN_FIELD * (1 - FF_SINK_TOL),
            rec.V_SINK_DESIGN_FIELD * (1 + FF_SINK_TOL), "m/s", "rec V_SINK_DESIGN_FIELD")
    return L


ATP = atp_lines()
N_ATP = len(ATP)
H_ATP = N_ATP * ATP_H_PER_LINE
COST = cost_split(H_ATP)

# ═══════════════════════════════════════════ 11. roll-up: unit, recurring, NRE, lot
UNIT_T1_LO = sum(c["total"][0] for c in COST.values())
UNIT_T1_HI = sum(c["total"][1] for c in COST.values())
H_T1 = sum(c["hours"] for c in COST.values())
BOUGHT_T1 = (sum(c["bought"][0] for c in COST.values()), sum(c["bought"][1] for c in COST.values()))
LABOUR_T1 = (sum(c["labour"][0] for c in COST.values()), sum(c["labour"][1] for c in COST.values()))
AIRFRAME_T1 = COST["airframe"]["total"]
PACK_T1 = COST["pack"]["total"]
PAYLOAD_T1 = COST["payload"]["total"]
REST_T1 = (UNIT_T1_LO - AIRFRAME_T1[0] - PACK_T1[0] - PAYLOAD_T1[0],
           UNIT_T1_HI - AIRFRAME_T1[1] - PACK_T1[1] - PAYLOAD_T1[1])
F_LABOUR_LOT = wright_avg(LC_LABOUR, LOT_N)
F_BOUGHT_LOT = wright_avg(LC_BOUGHT, LOT_N)
UNIT_LOT_AVG = (BOUGHT_T1[0] * F_BOUGHT_LOT + LABOUR_T1[0] * F_LABOUR_LOT,
                BOUGHT_T1[1] * F_BOUGHT_LOT + LABOUR_T1[1] * F_LABOUR_LOT)
UNIT_10TH = (BOUGHT_T1[0] * unit_k(LC_BOUGHT, LOT_N) + LABOUR_T1[0] * unit_k(LC_LABOUR, LOT_N),
             BOUGHT_T1[1] * unit_k(LC_BOUGHT, LOT_N) + LABOUR_T1[1] * unit_k(LC_LABOUR, LOT_N))
H_10TH = H_T1 * unit_k(LC_LABOUR, LOT_N)


# ═════════════════════════════════════ 11a. options by radio tier (rev 5; handover sections 2.4 and 5)
# First-unit cost of the aircraft the operator might fly on the line, each tier of MANET radio, from this BOM.
# Aircraft are NOT re-sized: a relay-only airframe is lighter (no turret, no cryocooler) and cheaper in
# structure than priced here, so D is an upper bound. Deltas are on BOUGHT parts only.
def _radio_cost(t):
    return sysm.RADIO_TIERS[t]["eur"]


def _starlink_cost():
    return (STARLINK_EUR[0] + 20, STARLINK_EUR[1] + 60)


def option_table():
    """{tier: {option: (lo, hi)}} first-unit EUR. A: as designed (N6 turret, EU labour). B: A at Ukrainian
    labour. C: B with the COTS gimbal in place of the N6 turret. D: C with no turret at all (relay-only)."""
    out = {}
    base = sysm.RADIO_BASELINE
    for t in sysm.RADIO_TIERS:
        d_lo = _radio_cost(t)[0] - _radio_cost(base)[0]
        d_hi = _radio_cost(t)[1] - _radio_cost(base)[1]
        if not sysm.RADIO_TIERS[t]["starlink"]:
            d_lo -= _starlink_cost()[0]
            d_hi -= _starlink_cost()[1]
        A = (UNIT_T1_LO + d_lo, UNIT_T1_HI + d_hi)
        B = (A[0] - H_T1 * (LABOUR_EUR_H[0] - LABOUR_UA_EUR_H[0]), A[1] - H_T1 * (LABOUR_EUR_H[1] - LABOUR_UA_EUR_H[1]))
        C = (B[0] - GIMBAL_EUR[0] + COTS_GIMBAL_EUR[0], B[1] - GIMBAL_EUR[1] + COTS_GIMBAL_EUR[1])
        D = (C[0] - COTS_GIMBAL_EUR[0], C[1] - COTS_GIMBAL_EUR[1])
        out[t] = dict(A=A, B=B, C=C, D=D)
    return out


OPTIONS = option_table() if HAVE_SYS else {}


def attrition_per_station_day(unit_eur, loss_rate):
    """EUR lost per station-day: sorties x loss rate x unit cost (the whole airframe is written off)."""
    return SORTIES_PER_STATION_DAY * loss_rate * unit_eur

# Non-recurring beyond the tools: qualification and the drawing set — ASSUMED bands.
DWG_H = (12.0, 20.0)       # h per drawing, detail + check — ASSUMED
COUPON_EUR = (60.0, 150.0)  # EUR per specimen at a test house — ASSUMED
N_COUPONS = lam.N_COUPONS if HAVE_LAM else 0
QUAL_ROWS = [
    (f"lam coupon programme, {N_COUPONS} specimens (R-LAM-15)", N_COUPONS * COUPON_EUR[0], N_COUPONS * COUPON_EUR[1]),
    ("recovery drop tests: reefed canopy + airbag (R-REC-1, R-REC-3)", 8000, 25000),
    ("cold chamber, 5 days, soak and warm-up (R-ENV-2, ATP-23)", 5 * 600, 5 * 1500),
    ("GVT, first article (R-FLUT-GVT-1)", 3000, 10000),
    ("Si-anode cell bench qualification, 20 cells at -20/+5/+25 C (R-PD-CELL)", 5000, 15000),
]
QUAL_LO = sum(r[1] for r in QUAL_ROWS)
QUAL_HI = sum(r[2] for r in QUAL_ROWS)


def drawing_tree():
    """(number, title, level, parent). Level 0 is the aircraft; level 1 the
    installations; level 2 the details, taken from the part list and the BOM."""
    top = [("26E-000", "Fischer 26E, general arrangement (loft's GA sheet)", 0, None),
           ("26E-100", "wing installation", 1, "26E-000"), ("26E-200", "pod installation", 1, "26E-000"),
           ("26E-300", "tail group", 1, "26E-000"), ("26E-400", "propulsion installation", 1, "26E-000"),
           ("26E-500", "battery pack, 12S", 1, "26E-000"), ("26E-600", "recovery system", 1, "26E-000"),
           ("26E-700", "payload installation", 1, "26E-000"), ("26E-800", "avionics and harness", 1, "26E-000"),
           ("26E-900", "environmental kit", 1, "26E-000"), ("26E-950", "launch and ground interfaces", 1, "26E-000")]
    seen = {t[0] for t in top}
    det = []
    for p in PARTS:
        if p.dwg not in seen:
            det.append((p.dwg, p.name, 2, p.dwg[:5] + "00"))
            seen.add(p.dwg)
    for r in BOM:
        if r["dwg"] not in seen:
            det.append((r["dwg"], r["name"], 2, r["dwg"][:5] + "00"))
            seen.add(r["dwg"])
    det.append(("26E-010", "GD&T datum and interface control drawing (report section 6)", 1, "26E-000"))
    det.append(("26E-020", "acceptance test procedure (report section 10)", 1, "26E-000"))
    return top + sorted(det)


DWG_TREE = drawing_tree()
N_DRAWINGS = len(DWG_TREE)
ENG_LO = N_DRAWINGS * DWG_H[0] * LABOUR_EUR_H[0]
ENG_HI = N_DRAWINGS * DWG_H[1] * LABOUR_EUR_H[1]
NRE_LO = TOOLING_LO + QUAL_LO + ENG_LO
NRE_HI = TOOLING_HI + QUAL_HI + ENG_HI
LOT_REC = (LOT_N * UNIT_LOT_AVG[0], LOT_N * UNIT_LOT_AVG[1])
LOT_TOTAL = (LOT_REC[0] + NRE_LO, LOT_REC[1] + NRE_HI)
LOT_PER_UNIT = (LOT_TOTAL[0] / LOT_N, LOT_TOTAL[1] / LOT_N)
# the F.7E claim, and how much of it the payload alone takes
F7E_VS_T1 = (UNIT_T1_LO / F7E_UNIT_COST_HI, UNIT_T1_HI / F7E_UNIT_COST_LO)
PAYLOAD_SHARE_OF_F7E = (PAYLOAD_T1[0] / F7E_UNIT_COST_LO, PAYLOAD_T1[1] / F7E_UNIT_COST_HI)
F7E_CLAIM_HOLDS = UNIT_LOT_AVG[0] <= F7E_UNIT_COST_HI

# ═══════════════════════════════════════════ 12. mass reconciliation against layer 1
# Every pd.MASS_ITEMS row, and the build-up this BOM carries for it. The
# identity sum(BOM rows) == sum(composed rows) is asserted: every BOM row is
# claimed by exactly one layer-1 row.
# (layer-1 row PREFIX, BOM mass carried for it, source) — the row a BOM line
# replaces is found by prefix, never by the full name (re-baseline 2 renamed one).
def _recon_map():
    pod_stretch = POD_AREA_DELTA_KG
    pod_src = "lam" + (" less its motor bulkhead" if M_POD < M_POD_LAM_ROW else "") + \
              (" + loft's area + loft's fillet" if HAVE_LOFT else "")
    return [
        ("wing structure", M_WING, "lam" if HAVE_LAM else "layer 1"),
        ("fuselage pod", M_POD + pod_stretch + M_FILLET, pod_src),
        ("tail booms", M_TAIL, "lam" if HAVE_LAM else "layer 1"),
        ("motor + ESC", M_MOTOR_GROUP, "install items (prop's motor + prop, bulkhead)"),
        ("battery pack", M_PACK_MODULE, "install + env foam"),
        ("pack mounting", M_PACK_STRUCT, "install.PACK_STRUCT_MASS: lam keel + install rails/straps/latches"),
        ("gimbal", M_GIMBAL, GIMBAL_SRC),
        ("harness", M_HARNESS, "sys loom + ops umbilical" if HAVE_SYS else "layer 1"),
        ("servos", M_SERVOS, "dyn" if HAVE_DYN else "layer 1"),
        ("recovery system", M_REC_SYS, "rec" if HAVE_REC else "layer 1"),
        ("heaters", M_HEATER_KIT, "env kit" if HAVE_ENV else "layer 1"),
    ]


RECON_MAP = _recon_map()
POD_STRETCH_KG = POD_AREA_DELTA_KG     # kg, loft's live area against lam's cited area (in the pod row)
POD_SHELL_LAM = ([v for k, v in lam.POD["rows"] if k.startswith("shell")] or [0.0])[0] if HAVE_LAM else 0.0


def reconciliation():
    rows = []
    for name, m, _x, _z, _b in pd.MASS_ITEMS:
        hit = [(v, s_) for pre, v, s_ in RECON_MAP if name.startswith(pre)]
        new, src = hit[0] if hit else (m, "layer 1 (not replaced)")
        rows.append((name, m, new, src))
    return rows


RECON = reconciliation()
M_COMPOSED = sum(r[2] for r in RECON)
BOM_VS_L1_DELTA = M_COMPOSED - MTOW
PLY_BUILT_STATEMENT = MTOW + (lam.MASS_DELTA_TOTAL if HAVE_LAM else 0.0)   # layer 1 with lam's rows
BOM_VS_PLY_BUILT = BOM_MASS - PLY_BUILT_STATEMENT
RECON_TOL_KG = 1e-6        # the BOM must equal its composed statement to this (arithmetic, not physics)

# ── RE-BASELINE 2 CONVERGENCE. Layer 1 now carries every v1 build-up as a
# snapshot, so BOM - pd.MTOW measures how far this aircraft's build-ups have
# moved from those snapshots. Tolerance: the first-article weighing band
# (ATP-1, lam's WEIGH_TOL) — a layer-1 MTOW outside it is an aircraft ATP-1
# would reject. Row flag: a row that moved by more than the same fraction of
# itself.
CONV_TOL_FRAC = WEIGH_TOL
CONV_TOL_KG = CONV_TOL_FRAC * MTOW
MTOW_CONVERGED = abs(BOM_VS_L1_DELTA) <= CONV_TOL_KG
RECON_MOVED = sorted(((nm, new - old, src) for nm, old, new, src in RECON
                      if abs(new - old) > CONV_TOL_FRAC * old),
                     key=lambda r: -abs(r[1]))
M_REMOTE_DELTA = M_LOOM_REMOTE - M_LOOM        # R-SYS-16 option on the harness row
BOM_MASS_REMOTE = BOM_MASS + M_REMOTE_DELTA
REMOTE_EUR = (N_SERVOS * SERVO_REG_EUR[0], N_SERVOS * SERVO_REG_EUR[1])
MISSION_AT_REMOTE = pd.mission_energy(BOM_MASS_REMOTE, S)


# ═══════════════════════════════════════════ 13. requirements this module issues
def requirements():
    s = STACK
    out = [
        ("R-MFG-1", f"TOOLING: every female mould in a tooling resin with HDT >= {TOOL_HDT_REQ_C:.0f} C; parts "
                    f"post-cured IN the mould on the stepped cycle ({len(POSTCURE)} holds to {T_POST_C:.0f} C, "
                    f"{POSTCURE_H:.1f} h in the oven); oven interior >= {L_OVEN_MIN:.2f} m, +/-3 K."),
        ("R-MFG-2", f"PROCESS: layup {T_LAYUP_C[0]:.0f}-{T_LAYUP_C[1]:.0f} C, RH <= {RH_LAYUP_MAX:.0%}; bag >= "
                    f"{VAC_KPA:.0f} kPa, leak <= {LEAK_KPA_5MIN:.0f} kPa in 5 min; wet time per mould <= pot life "
                    f"(worst {WORST_MOULD_WET_MIN:.0f} min vs {POT_LIFE_MIN:.0f} min, crew of {CREW})."),
        ("R-MFG-3", f"CELLS: {math.ceil(N_CELLS*(1+SPARES_FRAC))} cells from one production lot; the supplier "
                    f"states capacity at -20 C and +5 C at {CAP_TEST_C:.1f} C; grading to ATP-21, "
                    f"self-discharge <= {K_VALUE_MV_7D:.0f} mV / 7 d."),
        ("R-MFG-4", f"PACK LINE: EPA to IEC 61340-5-1 (wrist <= {R_WRIST_MAX/1e6:.0f} MOhm, surfaces <= "
                    f"{R_SURFACE_MAX/1e9:.0f} GOhm to ground); cells worked at <= {SOC_BENCH_MAX:.0%} SoC; one "
                    f"group boundary open at a time — a bolted short across one group is {I_SC_GROUP_A:,.0f} A."),
        ("R-MFG-5", f"TAIL INCIDENCE: jig-bonded to +/-{INC_TOL_DEG:.2f} deg as {N_INC_CONTRIB} RSS contributors of "
                    f"+/-{INC_TOL_EACH_DEG:.3f} deg; verified on each boom (ATP-13)."),
        ("R-MFG-6", f"PACK ISOLATION: the carbon enclosure is conductive; an insulating liner is fitted and the "
                    f"pack isolation is >= {max(INS_R_OHM_PER_V*pd.V_BUS_MAX, INS_R_PRODUCTION)/1e6:.0f} MOhm at "
                    f"{MEGGER_V:.0f} V (ATP-24)."),
        ("R-MFG-7", f"PRICE: the F.7E's EUR {F7E_UNIT_COST_LO:,.0f}-{F7E_UNIT_COST_HI:,.0f} is "
                    f"{'NOT MET' if not F7E_CLAIM_HOLDS else 'met'}: the canonical payload alone is "
                    f"{band(*PAYLOAD_T1, usd_too=False)}; the F.7E pages shall carry the band of report section 9."),
        ("R-MFG-8", f"FIRST ARTICLE WEIGHED against this BOM ({BOM_MASS:.2f} kg +/-{WEIGH_TOL:.0%}, ATP-1). "
                    f"Layer 1's {MTOW:.2f} kg is {BOM_VS_L1_DELTA:+.2f} kg off it — "
                    f"{'inside' if MTOW_CONVERGED else 'OUTSIDE'} that band; `mass` composes the statement and "
                    f"pd re-runs the fixed point on it."),
        ("R-MFG-9", f"PACK ENERGY (ATP-22, re-set per A-42): >= {E_REQ_AT_BOM:,.0f} Wh usable at +25 C, the "
                    f"{pd.T_ONSTATION_REQ:.1f} h mission at the BOM's {BOM_MASS:.2f} kg. The {PACK['S']}S{PACK['P']}P "
                    f"pack's nominal {pd.E_USABLE_WH:,.0f} Wh {'passes' if ATP22_PASSES_AT_BOM else 'FAILS'} it "
                    f"({T_ONSTATION_AT_BOM:.2f} h on station)"
                    + ("." if ATP22_PASSES_AT_BOM or PACK_RESIZE is None else
                       f"; the pack alone closes it at {PACK['S']}S{PACK_RESIZE['P']}P ({PACK_RESIZE['m']:.2f} kg, "
                       f"wing held) — a lower bound on the re-size pd/`mass` own.")),
        ("R-MFG-10", f"TIME STUDY on the first article: every shop rate of section 4 is ASSUMED; T1 "
                     f"{H_T1:.0f} h is the figure it replaces."),
        ("R-MFG-11", f"ROOT FITTINGS drilled and reamed through wing and pod pads together in the jig: position "
                     f"dia {GDT_ROOT[1]*MM:.3f} mm at MMC to A-B-C."),
        ("R-MFG-12", f"BONDED ASSEMBLIES post-cured at <= {T_POST_BOND_C:.0f} C ({STEP_BELOW_TG_K:.0f} K under the "
                     f"paste's {ADH_TG:.0f} C dry Tg), not on the laminate's {T_POST_C:.0f} C cycle."),
        ("R-MFG-13", f"STACK-UP: pack module <= {(s['w_in'] - s['avail_tol'])*MM:.1f} mm wide (the worst-case "
                     f"pod, zero clearance) at the corner height; measured on every pack (worst-case gap "
                     f"{s['worst']*MM:.1f} mm)."),
    ]
    if HAVE_LAM:
        rf = lam.ROOT_FIT
        out.append(("R-MFG-14", f"ROOT LUG: each fitting pad laid {rf['n_pl']} plies QI to lam's "
                                f"{lam.ROOT_FIT_T*MM:.2f} mm (sd's {sd.T_FITTING*MM:.1f} mm fitting fails bearing with "
                                f"the fitting factor); cured thickness >= {rf['t_req']*MM:.2f} mm on every pad (ATP-50)."))
    out.append(("R-MFG-15", f"QUOTES before the lot is priced: the R-PD-MOTOR motor (priced "
                            f"{band(*MOTOR_EUR, usd_too=False)}, {MOTOR_QUOTE_FACTOR[0]:.1f}-{MOTOR_QUOTE_FACTOR[1]:.1f}x "
                            f"the U11), the N6 turret ({band(*GIMBAL_EUR, usd_too=False)}) and the Si-anode cell; "
                            f"all three are quote-only and together set most of the unit cost's spread."))
    return out


REQUIREMENTS = requirements()


def findings():
    """Findings against sibling modules and layer 1 (UPSTREAM FINDING). Each
    is a computed branch: it is reported only while the disagreement exists."""
    out = []
    if HAVE_INSTALL and abs(install.MOTOR_GROUP_MASS - M_MOTOR_GROUP) > 1e-9:
        out.append(("sibling", "fischer26e_install.py", "MOTOR_GROUP_MASS",
                    f"{install.MOTOR_GROUP_MASS:.3f} kg", f"{M_MOTOR_GROUP:.3f} kg",
                    "the scalar is not the sum of its own ITEMS (A-7)"))
    if HAVE_INSTALL and HAVE_LAM:
        kk = sum(m_ for n_, m_, _b in install.PACK_STRUCT_ROWS if n_.startswith("crash keel"))
        if abs(kk - M_KEEL) > 1e-9:
            out.append(("sibling", "fischer26e_install.py / fischer26e_lam.py", "the pack keel (A-8)",
                        f"install {kk:.3f} kg", f"lam {M_KEEL:.3f} kg",
                        f"both size the keel under the pack for one row ({M_KEEL/kk:.1f}x); the BOM carries lam's "
                        f"until one load case is agreed"))
        fr = sum(m_ for n_, m_, _b in install.PACK_STRUCT_ROWS if n_.startswith("ring frames"))
        lf = [v for k, v in lam.POD["rows"] if k.startswith("ring frames")]
        if fr > 0.0 and lf:
            out.append(("sibling", "fischer26e_install.py / fischer26e_lam.py", "pack-bay ring frames (A-9)",
                        f"install {fr:.3f} kg (2 frames)", f"lam {lf[0]:.3f} kg ({lam.POD['n_fr']} frames)",
                        "both are in the BOM; neither file places its frames by station, so a double count "
                        f"of up to {fr:.3f} kg is not excluded"))
    if HAVE_LAM and HAVE_INSTALL and M_MOTOR_BULK_LAM > 0.0 and M_MOTOR_BULK_INSTALL > 0.0:
        out.append(("sibling", "fischer26e_lam.py", "POD['rows'] pusher/motor bulkhead (A-14)",
                    f"lam {M_MOTOR_BULK_LAM:.3f} kg in the pod row", f"install {M_MOTOR_BULK_INSTALL:.3f} kg",
                    "one bulkhead exists; the BOM removes lam's from the pod and carries install's "
                    "(v1 carried both)"))
    if HAVE_LAM and HAVE_LOFT and abs(POD_SURF - POD_SURF_LAM) > 1e-6:
        out.append(("sibling", "fischer26e_lam.py", "A_POD_WET (A-10)",
                    f"{POD_SURF_LAM:.3f} m^2", f"{POD_SURF:.3f} m^2 (loft's)",
                    f"lam lays the shell on a cited snapshot of loft's area; loft draws {POD_SURF:.3f} m^2 "
                    f"(LOFT_POD_WET_FRAC {POD_SURF / (math.pi * pd.D_POD_EQ * pd.L_POD):.4f}, pod "
                    f"{loft.DL_POD*MM:+.0f} mm on pd's). The BOM carries lam's areal mass on loft's area "
                    f"({POD_SURF/POD_SURF_LAM - 1:+.1%}, {POD_AREA_DELTA_KG:+.3f} kg in the pod row); lam re-cites"))
    if HAVE_SYS and HAVE_INSTALL:
        sb = [r for r in sysm.HARNESS if r["kind"] == "bus"]
        ib = sum(m_ for n_, m_, _x, _b in install.ITEMS["bus_group"] if n_.startswith("HV bus"))
        if sb and (sb[0]["awg"] != install.BUS_AWG or abs(sb[0]["m"] - ib) > 1e-3):
            out.append(("sibling", "fischer26e_sys.py / fischer26e_install.py", "the propulsion bus",
                        f"sys AWG {sb[0]['awg']}, {sb[0]['m']:.3f} kg (in the loom)",
                        f"install AWG {install.BUS_AWG}, {ib:.3f} kg",
                        "two gauges for one cable; the BOM carries sys's (inside the harness row) and "
                        f"install's gauge is {ib - sb[0]['m']:+.3f} kg on it — install owns the rule"))
    if abs(WALL_ALLOW_DELTA) > 1e-9:
        out.append(("UPSTREAM", "fischer26e_pd.py", "PACK_WALL_ALLOW",
                    f"{pd.PACK_WALL_ALLOW*MM:.1f} mm per side",
                    f"{WALL_ALLOW_MFG*MM:.1f} mm per side",
                    f"v1's snapshot is half the GAP between the built module and pd's v1 width (A-12), "
                    f"not the per-side build (insulation {T_INS_BAY*MM:.1f} + enclosure/film {ENCL_T*MM:.1f} + "
                    f"clearance {CLEAR_BAY*MM:.1f}); with it pd's width counts {COLS_MFG} columns against "
                    f"{N_COLS} — {'no consequence on this aircraft' if COLS_HOLD else 'a column is LOST'}"))
    if not MTOW_CONVERGED:
        top = ", ".join(f"{nm.split(' (')[0]} {d:+.2f}" for nm, d, _s in RECON_MOVED[:4])
        out.append(("UPSTREAM", "fischer26e_pd.py", "MTOW",
                    f"{MTOW:.2f} kg", f"{BOM_MASS:.2f} kg (this BOM)",
                    f"outside the ATP-1 band (+/-{CONV_TOL_KG:.2f} kg); the rows that moved: {top}"))
    return out


FINDINGS = findings()


# ═══════════════════════════════════════════════════════════════ reports
def header_report():
    say("=" * 88)
    say("FISCHER 26E — LAYER 3: MANUFACTURING PLAN, TOOLING, BOM, COST, ACCEPTANCE (`mfg`)")
    say("=" * 88)
    say(f"  aircraft (layer 1): MTOW {MTOW:.2f} kg, S {S:.2f} m^2, b {B:.2f} m, {PACK['S']}S{PACK['P']}P = "
        f"{N_CELLS} cells, n {N_LIMIT_POS:.2f} / {N_LIMIT_NEG:.2f} g, pod {pd.L_POD:.2f} m, wing root LE "
        f"x {pd.X_LE_ROOT:.2f} m; requirement {pd.T_ONSTATION_REQ:.1f} h on station, turret N6")
    say("  wave-1 modules imported under guards:")
    say("    " + "   ".join(f"{t} {'FOUND' if h else 'absent'}" for t, h in SIBLINGS))
    say("  NOT imported: fischer26e_mass.py, fischer26e_fcs.py (re-baselined concurrently; `mass` owns the "
        "composed MTOW)")
    say(f"  currency: EUR, USD in parentheses at {EUR_USD:.4f} USD/EUR ({EUR_USD_SRC})")


def tree_report():
    head("1. DRAWING TREE")
    kids = {}
    for num, title, lvl, parent in DWG_TREE:
        kids.setdefault(parent, []).append((num, title, lvl))
    for num, title, lvl in kids[None]:
        say(f"  {num}  {title}")
        for n1, t1, _l1 in sorted(kids.get(num, [])):
            say(f"    {n1}  {t1}")
            for n2, t2, _l2 in sorted(kids.get(n1, [])):
                say(f"      {n2}  {t2[:74]}")
    say(f"  {N_DRAWINGS} drawings (level 0: 1, level 1: "
        f"{sum(1 for d in DWG_TREE if d[2] == 1)}, details: {sum(1 for d in DWG_TREE if d[2] == 2)})")


def process_report():
    head("2. PROCESS PER PART — wet layup in female moulds, vacuum bag, stepped post-cure")
    say(f"  laminae from lam: twill {AREAL_TW:.3f} kg/m^2 per cured ply ({FAW*MM:.0f} g/m^2 dry, "
        f"t {T_PLY*MM:.3f} mm), UD {AREAL_UD:.3f} kg/m^2; core {CORE_RHO:.0f} kg/m^3 PMI")
    say(f"  {'dwg':9s}{'part':38s}{'ply m2':>7s}{'core m2':>8s}{'bag m2':>7s}{'kg':>7s}{'h':>6s}{'wet min':>8s}")
    for p in PARTS:
        h = PART_HOURS[p.dwg]
        say(f"  {p.dwg:9s}{p.name[:38]:38s}{p.ply_m2:7.2f}{p.core_m2:8.2f}{p.bag_m2:7.2f}{p.mass:7.3f}"
            f"{h['total']:6.1f}{WET_MIN_PER_MOULD[p.dwg]:8.0f}")
    say(f"  {'TOTAL':47s}{PLY_M2_TOTAL:7.2f}{sum(p.core_m2 for p in PARTS):8.2f}{BAG_M2_TOTAL:7.2f}"
        f"{M_LAMINATED:7.3f}{H_LAMINATE:6.1f}")
    say("  (wet min: minutes of layup on the wet resin per mould, the pot-life figure)")
    say("  moulds and notes:")
    for p in PARTS:
        say(f"    {p.dwg}: {p.mould}; {p.note}")
    say()
    say("  CURE CYCLE A — laminate (the resin R-LAM-5 specifies):")
    say(f"    layup at {T_LAYUP_C[0]:.0f}-{T_LAYUP_C[1]:.0f} C, RH <= {RH_LAYUP_MAX:.0%}; bag >= {VAC_KPA:.0f} kPa, "
        f"leak-down <= {LEAK_KPA_5MIN:.0f} kPa / 5 min; {RT_CURE_H:.0f} h under vacuum at room temperature")
    say(f"    stepped post-cure IN THE MOULD, ramp {RAMP_K_PER_H:.0f} K/h, each hold {STEP_BELOW_TG_K:.0f} K under "
        f"the Tg the last produced")
    say(f"    (lam: a hold raises Tg to {lam.POSTCURE_BELOW_TG_K if HAVE_LAM else STEP_RISE_K:.0f} K above itself "
        f"-> {STEP_RISE_K:.0f} K steps from the RT-cured Tg of {TG_RT:.0f} C):")
    say("      " + "  ->  ".join(f"{T:.0f} C x {h:.0f} h" for T, h in POSTCURE))
    say(f"    cool {COOL_K_PER_H:.0f} K/h to {T_DEMOULD_C:.0f} C; oven time {POSTCURE_H:.1f} h; the last hold is lam's "
        f"stress-free {T_POST_C:.0f} C")
    say(f"    mould: resin HDT >= {TOOL_HDT_REQ_C:.0f} C ({TOOL_MARGIN_K:.0f} K over the hold) — R-MFG-1")
    say("  CURE CYCLE B — bonded assemblies (paste, lam's ADH):")
    say(f"    {RT_CURE_H:.0f} h RT in the jig, then " + "  ->  ".join(f"{T:.0f} C x {h:.0f} h" for T, h in POSTCURE_BOND)
        + f" ({POSTCURE_BOND_H:.1f} h), capped {STEP_BELOW_TG_K:.0f} K under the paste's {ADH_TG:.0f} C Tg")
    say("  CURE CYCLE C — pack potting and heater bond: room temperature only; the cells never see more than "
        f"{install.T_CELL_MAX_C if HAVE_INSTALL else 60.0:.0f} C")
    say("  CURE CYCLE D — booms: roll-wrapped prepreg tubes bought to R-LAM-10 (supplier's cure)")
    say()
    say(f"  pot life: the worst mould is laid wet in {WORST_MOULD_WET_MIN:.0f} min by {CREW} laminators against a "
        f"{POT_LIFE_MIN:.0f} min pot life -> {'MET' if POT_LIFE_OK else 'FAILED: stage the layup (R-MFG-2)'}")
    say(f"  mould occupancy per aircraft (layup + {RT_CURE_H:.0f} h RT + {POSTCURE_H:.1f} h oven + demould):")
    for nm, h in MOULD_OCC.items():
        say(f"    {nm:48s}{h:7.1f} h{'   <- the bottleneck' if nm == BUSY_MOULD else ''}")
    say(f"  a {LOT_N}-unit lot on one mould set: {LOT_CALENDAR_DAYS:.0f} days on {BUSY_MOULD.split(' (')[0]}; "
        f"a second set of those halves it")


def tooling_report():
    head("3. TOOLING, JIGS, RIGS — non-recurring")
    say(f"  mould construction: {TOOL_LAM_T*MM:.0f} mm tooling laminate at {TOOL_RHO:.0f} kg/m^3 + "
        f"{BACKING_FRAC:.0%} backing = {MOULD_KG_M2:.1f} kg/m^2; face = {MOULD_FACE_FACTOR:.2f} x part surface")
    say(f"  plug {band(*PLUG_EUR_M2, usd_too=False)}/m^2 + mould {band(*MOULD_EUR_M2, usd_too=False)}/m^2 (ASSUMED); "
        f"life {MOULD_LIFE_PULLS} pulls vs {MOULD_PULLS_LOT} for the lot")
    say(f"  {'group':10s}{'item':54s}{'qty':>4s}{'kg':>7s}{'EUR lo':>9s}{'EUR hi':>9s}")
    for g, nm, q, m, lo, hi in TOOLING:
        say(f"  {g:10s}{nm[:54]:54s}{q:4d}{m:7.0f}{lo:9,.0f}{hi:9,.0f}")
    say(f"  {'TOTAL':10s}{'':54s}{'':4s}{TOOLING_MASS:7.0f}{TOOLING_LO:9,.0f}{TOOLING_HI:9,.0f}")
    say(f"  = {band(TOOLING_LO, TOOLING_HI)}; mould faces {MOULD_FACE_TOTAL:.2f} m^2, "
        f"{MOULD_MASS_TOTAL:.0f} kg of moulds")


def hours_report():
    head("4. SHOP OPERATIONS AND HOURS — first unit (T1)")
    say(f"  rates (ASSUMED): cut {CUT_H_M2:.2f} h/m^2 ply, lay {LAY_H_M2:.2f} h/m^2 ply, core {CORE_H_M2:.2f} h/m^2, "
        f"bag {BAG_H_PART:.1f} h + {BAG_H_M2:.2f} h/m^2,")
    say(f"  trim {TRIM_H_M2:.2f} h/m^2, mould prep {MOULD_PREP_H:.2f} h/pull, inspection {INSPECT_FRAC:.0%}")
    say(f"  {'operation':62s}{'h':>8s}")
    tot = {k: sum(PART_HOURS[p.dwg][k] for p in PARTS) for k in ("cut", "lay", "core", "bag", "trim", "prep", "insp")}
    for k, lbl in (("cut", "cut and kit plies"), ("lay", "wet layup"), ("core", "core cut and fit"),
                   ("bag", "bagging"), ("trim", "demould, trim, edge seal"), ("prep", "mould preparation"),
                   ("insp", "inspection")):
        say(f"  {'laminating: ' + lbl:62s}{tot[k]:8.1f}")
    for nm, h in ASSY_ROWS:
        say(f"  {nm[:62]:62s}{h:8.1f}")
    say(f"  {'pack assembly line (section 5)':62s}{H_PACK_LINE:8.1f}")
    say(f"  {'acceptance test, ' + str(N_ATP) + ' lines x ' + f'{ATP_H_PER_LINE:.1f} h':62s}{H_ATP:8.1f}")
    say(f"  {'TOTAL, first unit':62s}{H_T1:8.1f}")
    say(f"  unit {LOT_N} on a {LC_LABOUR:.0%} curve: {H_10TH:.0f} h; lot average {H_T1*F_LABOUR_LOT:.0f} h")


def pack_line_report():
    head(f"5. PACK ASSEMBLY LINE — {PACK['S']}S{PACK['P']}P, {N_CELLS} cells, {E_PACK_WH:,.0f} Wh nominal")
    say(f"  cell: {CELL['name']}")
    say(f"  hazard on the bench: one parallel group holds {E_GROUP_WH:,.0f} Wh and shorts at "
        f"{I_SC_GROUP_A:,.0f} A (V_nom / (R_dc/{P_GROUP}));")
    say(f"  the pack holds {E_PACK_WH:,.0f} Wh and shorts at {I_SC_PACK_A:,.0f} A (S cancels); bus max {pd.V_BUS_MAX:.1f} V is "
        f"{'inside' if pd.V_BUS_MAX <= V_CLASS_A_MAX else 'ABOVE'} ISO 6469-3 class A ({V_CLASS_A_MAX:.0f} V DC)")
    say(f"  {'step':56s}{'labour h':>10s}{'elapsed h':>11s}")
    for st, lab, el, pre in PACK_LINE:
        say(f"  {st[:56]:56s}{lab:10.2f}{(el if el is not None else lab):11.1f}")
        say(f"      precaution: {pre}")
    say(f"  {'TOTAL (elapsed is dominated by the 7-day screen)':56s}{H_PACK_LINE:10.2f}{H_PACK_ELAPSED:11.1f}")
    say("  ESD: EPA per IEC 61340-5-1 — wrist-strap system <= "
        f"{R_WRIST_MAX/1e6:.0f} MOhm, worksurface <= {R_SURFACE_MAX/1e9:.0f} GOhm to ground; BMS in shielding bags")
    say(f"  THERMAL RUNAWAY: cells at <= {SOC_BENCH_MAX:.0%} SoC until end-of-line (IATA PI 965 transport SoC);")
    say("    insulated tools (IEC 60900); one group boundary open at a time, the rest under covers; weld")
    say(f"    energy qualified on coupons, can rise <= {WELD_DT_MAX_K:.0f} K; thermal camera on welding and cycling;")
    say("    damaged or out-of-screen cells to a steel quarantine drum with vermiculite; AVD extinguisher")
    say("    and sand at the bench; EOL cycling behind a blast screen; no unattended charge outside the cabinet.")
    say(f"  grading: capacity +/-{GRADE_CAP_TOL:.0%}, AC IR +{GRADE_IR_TOL:.0%}, OCV +/-{GRADE_OCV_MV:.0f} mV; groups "
        f"matched to +/-{GROUP_CAP_TOL:.1%}; {N_NTC} NTCs on the block")


def gdt_report():
    head("6. GD&T — datums A (pack-rail plane), B (symmetry), C (carry-through front face)")
    for itf, feat, ctrl, tol, why in GDT:
        say(f"  {itf:20s}{feat[:40]:40s}")
        say(f"  {'':20s}{ctrl:40s}{tol}")
        say(f"  {'':20s}-> {why}")
    ts = TAIL_SENS
    say(f"  tail incidence: d(delta_e)/d(i_t) = {ts['dde_dit']:.2f} deg/deg (sd.trim, mid CG, V_C): the brief's "
        f"{INC_TOL_DEG:.1f} deg")
    say(f"  costs {ts['de_tol']:.2f} deg of elevator trim against a {ts['reserve']:.1f} deg reserve "
        f"(DE_MAX x DE_RESERVE - worst trim {ts['worst']:.2f} deg). It is not an authority")
    say(f"  item; it is the trim drag and the first-flight trim prediction (FF-6, +/-{FF_DE_TOL:.0f} deg) that it moves.")


def stack_report():
    head("7. STACK-UP — pack module across the pod at the corner height")
    s = STACK
    say(f"  section at x = {loft.X_PACK_LOFT if HAVE_LOFT else pd.X_PACK_C:.3f} m (loft's pack station), "
        f"z = +/-{s['z']*MM:.1f} mm from the section centre;")
    say(f"  loft's inner mould line there is {s['w_in']*MM:.1f} mm wide ({s['w_mid']*MM:.1f} mm at mid-height)")
    say(f"  {'contributor':44s}{'nominal mm':>11s}{'+/- mm':>8s}  source")
    for nm, v, t, src in s["rows"]:
        say(f"  {nm:44s}{v*MM:11.2f}{t*MM:8.2f}  {src}")
    say(f"  {'module width':44s}{s['module_w']*MM:11.2f}")
    lbl = f"pod inner width (wall +/-{s['wall_tol']*MM:.2f}, OML +/-{MOULD_OML_TOL*MM:.2f} a side)"
    say(f"  {lbl:44s}{s['w_in']*MM:11.2f}{s['avail_tol']*MM:8.2f}  loft + lam's ply band")
    say(f"  gap: nominal {s['gap']*MM:.2f} mm ("
        + ("= 2 x loft's ITEM_CLEAR: loft drew the section on this module" if LOFT_SECTION_TIGHT else
           f"{s['gap']*MM - 2*CLEAR_BAY*MM:+.2f} mm on 2 x loft's ITEM_CLEAR") +
        f"), worst case {s['worst']*MM:.2f} mm, RSS {s['rss']*MM:.2f} mm -> "
        f"{'CLOSES' if s['worst'] > 0 else 'DOES NOT CLOSE'}")
    say(f"  against layer 1: pd.volume_closure() counts {N_COLS} columns ({BLOCK_W_CELLS*MM:.1f} mm of cells) in "
        f"{_VC['W_in']*MM:.1f} mm after {pd.PACK_WALL_ALLOW*MM:.1f} mm a side;")
    say(f"  the module as built needs {WALL_ALLOW_MFG*MM:.1f} mm a side outside the columns "
        f"({s['module_w']*MM:.1f} mm module + 2 x {CLEAR_BAY*MM:.1f} mm clearance) -> {COLS_MFG} columns fit "
        f"({'no column lost' if COLS_HOLD else 'a column LOST'})")


def bom_report():
    head("8. BILL OF MATERIALS — mass, material, source, price band")
    say(f"  {'dwg':9s}{'item':42s}{'kg':>7s}{'EUR lo':>9s}{'EUR hi':>9s}  source")
    for g in GROUPS:
        say(f"  -- {g}")
        for r in BOM:
            if r["grp"] != g:
                continue
            say(f"  {r['dwg']:9s}{r['name'][:42]:42s}{r['kg']:7.3f}{r['lo']:9,.0f}{r['hi']:9,.0f}  "
                f"{r['src'].split(' (')[0][:16]}")
        say(f"  {'':9s}{'subtotal ' + g:42s}{group_sum(g, 'kg'):7.3f}{group_sum(g, 'lo'):9,.0f}"
            f"{group_sum(g, 'hi'):9,.0f}")
    say(f"  {'':9s}{'TOTAL (materials and bought parts)':42s}{BOM_MASS:7.3f}{BOM_LO:9,.0f}{BOM_HI:9,.0f}")
    say("  price basis by row:")
    for r in BOM:
        say(f"    {r['dwg']:9s}{r['mat'][:30]:30s} {r['basis']}")
    say(f"  cited prices: P45B USD {P45B_USD:.2f}/cell (18650batterystore.com), U11 II USD {MOTOR_USD:.2f} "
        f"(irlock.com), Starlink Mini EUR {STARLINK_EUR[0]:.0f}-230 (spacelink-systems.com, 2026-03-16) /")
    say(f"  USD 599 (TechCrunch, 2024-06-20), F.7E gimbal {band(GIMBAL_COST_LO, GIMBAL_COST_HI, usd_too=False)}; "
        f"the Si-anode cell at {band(*CELL_EUR, usd_too=False)} each is ASSUMED ({SI_PREMIUM[0]:.0f}-"
        f"{SI_PREMIUM[1]:.0f}x the P45B): quote-only")
    say(f"  QUOTE-ONLY, priced as ASSUMED multiples of a cited part: the N6 turret {band(*GIMBAL_EUR, usd_too=False)} "
        f"({N6_UPLIFT[0]:.1f}-{N6_UPLIFT[1]:.1f}x the F.7E band), the R-PD-MOTOR motor "
        f"{band(*MOTOR_EUR, usd_too=False)} ({MOTOR_QUOTE_FACTOR[0]:.1f}-{MOTOR_QUOTE_FACTOR[1]:.1f}x the U11 II)")
    if M_STARLINK_KIT > 0.0:
        say(f"  KIT (env, cold theatre): Starlink cold radome box {M_STARLINK_KIT:.3f} kg, "
            f"{band(*STARLINK_KIT_EUR, usd_too=False)} — NOT in the baseline BOM (env.HEATER_ROW_KG excludes it; A-14)")
    if HAVE_SYS:
        say(f"  OPTION R-SYS-16 (sys): servo power at {sysm.SERVO_REMOTE_V:.0f} V to a local regulator at each of "
            f"the {N_SERVOS} servos: loom {M_LOOM_REMOTE:.3f} kg ({M_REMOTE_DELTA:+.3f} kg) for "
            f"{band(*REMOTE_EUR, usd_too=False)} of regulators; BOM {BOM_MASS_REMOTE:.2f} kg. NOT in the BOM")
        say(f"  until sys adopts it; at that mass the mission needs {MISSION_AT_REMOTE['E_req']:,.0f} Wh "
            f"({MISSION_AT_REMOTE['E_req'] - E_REQ_AT_BOM:+,.0f} Wh).")
    say()
    say("  MASS AGAINST LAYER 1 — every pd.MASS_ITEMS row and what the BOM carries for it")
    say(f"  {'pd.MASS_ITEMS row':46s}{'layer 1':>9s}{'BOM':>9s}{'delta':>9s}  source")
    for nm, old, new, src in RECON:
        say(f"  {nm[:46]:46s}{old:9.3f}{new:9.3f}{new-old:+9.3f}  {src}")
    say(f"  {'TOTAL':46s}{MTOW:9.3f}{M_COMPOSED:9.3f}{BOM_VS_L1_DELTA:+9.3f}  kg")
    say(f"  the BOM rows sum to {BOM_MASS:.4f} kg = the composed statement to "
        f"{abs(BOM_MASS - M_COMPOSED)*1e3:.4f} g (tolerance {RECON_TOL_KG*1e3:.4f} g, asserted)")
    moved = "; ".join(f"{nm.split(' (')[0]} {d:+.2f} ({src})" for nm, d, src in RECON_MOVED) or "none"
    para(f"  EXPLANATION: layer 1 now carries the v1 build-ups as snapshots, so the BOM's "
         f"{BOM_VS_L1_DELTA:+.2f} kg ({BOM_VS_L1_DELTA/MTOW:+.1%}) on it is how far the re-run build-ups have "
         f"moved on THIS aircraft. Rows that moved by more than {CONV_TOL_FRAC:.0%} of themselves: {moved}. "
         f"Against the ply-built statement (layer 1 with lam's rows, {PLY_BUILT_STATEMENT:.2f} kg) the BOM is "
         f"{BOM_VS_PLY_BUILT:+.2f} kg. It is a statement of what the parts weigh, not a converged aircraft: a "
         f"heavier aircraft needs more pack, which pd and `mass` compute (R-MFG-8, section 12).")


def cost_report():
    head(f"9. UNIT COST AGAINST THE F.7E'S {band(F7E_UNIT_COST_LO, F7E_UNIT_COST_HI, usd_too=False)}")
    say(f"  labour {band(*LABOUR_EUR_H, usd_too=False)}/h (ASSUMED); bought/material from section 8")
    say(f"  {'group':22s}{'bought lo':>10s}{'bought hi':>10s}{'hours':>7s}{'T1 lo':>10s}{'T1 hi':>10s}")
    for g, c in COST.items():
        say(f"  {g:22s}{c['bought'][0]:10,.0f}{c['bought'][1]:10,.0f}{c['hours']:7.1f}{c['total'][0]:10,.0f}"
            f"{c['total'][1]:10,.0f}")
    say(f"  {'FIRST UNIT (T1)':22s}{BOUGHT_T1[0]:10,.0f}{BOUGHT_T1[1]:10,.0f}{H_T1:7.1f}{UNIT_T1_LO:10,.0f}"
        f"{UNIT_T1_HI:10,.0f}")
    say(f"  AIRFRAME (structure, materials + labour): {band(*AIRFRAME_T1)}")
    say(f"  PACK ({N_CELLS} Si-anode cells + module + line): {band(*PACK_T1)}")
    say(f"  PAYLOAD (gimbal, Starlink, masts, dome):     {band(*PAYLOAD_T1)}")
    say(f"  everything else (propulsion, avionics, recovery, heaters, ATP): {band(*REST_T1)}")
    say(f"  T1 = {band(UNIT_T1_LO, UNIT_T1_HI)}: {F7E_VS_T1[0]:.1f}-{F7E_VS_T1[1]:.1f}x the F.7E band; the "
        f"payload alone is {PAYLOAD_SHARE_OF_F7E[0]:.0%}-{PAYLOAD_SHARE_OF_F7E[1]:.0%} of it")
    say()
    if OPTIONS:
        say("  11a. FIRST-UNIT COST BY MANET RADIO TIER AND OPTION (rev 5; aircraft NOT re-sized; EUR)")
        say(f"    A as designed (N6 turret, EU labour {LABOUR_EUR_H[0]}-{LABOUR_EUR_H[1]} EUR/h); B at Ukrainian labour "
            f"{LABOUR_UA_EUR_H[0]}-{LABOUR_UA_EUR_H[1]} EUR/h (ASSUMED); C = B with a COTS 640x512 gimbal "
            f"({COTS_GIMBAL_EUR[0]:,.0f}-{COTS_GIMBAL_EUR[1]:,.0f}); D = relay-only, no turret (an upper bound: it is lighter).")
        say(f"    EUR thousands {'':>0s}" + "".join(f"{o:>17s}" for o in "ABCD"))
        for t, o in OPTIONS.items():
            say(f"    {t:13s}" + "".join(f"{o[k][0]/1e3:>9.1f} -{o[k][1]/1e3:>6.1f}" for k in "ABCD"))
        say(f"    Parts set the price: labour at Ukrainian rates saves {H_T1*(LABOUR_EUR_H[0]-LABOUR_UA_EUR_H[0]):,.0f}-"
            f"{H_T1*(LABOUR_EUR_H[1]-LABOUR_UA_EUR_H[1]):,.0f} EUR on {H_T1:.0f} h; the N6 turret is {GIMBAL_EUR[0]:,.0f}-{GIMBAL_EUR[1]:,.0f}. "
            f"The radio tier moves a unit by at most "
            f"{max(o['A'][1] for o in OPTIONS.values()) - min(o['A'][1] for o in OPTIONS.values()):,.0f} EUR at the top of the band.")
        say(f"    ATTRITION, EUR per station-day = {SORTIES_PER_STATION_DAY} sorties x loss rate per sortie x unit cost "
            f"(loss rate ASSUMED sweep; the operator's figure is owed):")
        say(f"    EUR thousands {'':>0s}" + "".join(f"{lr:>20.0%}" for lr in LOSS_RATES))
        for t in OPTIONS:
            for k in "AD":
                lo, hi = OPTIONS[t][k]
                say(f"    {t + '/' + k:13s}" + "".join(
                    f"{attrition_per_station_day(lo, lr)/1e3:>13.1f} -{attrition_per_station_day(hi, lr)/1e3:>6.1f}" for lr in LOSS_RATES))
        say()
    say(f"  RECURRING, {LOT_N}-unit lot: labour on a {LC_LABOUR:.0%} Wright curve (lot-average factor "
        f"{F_LABOUR_LOT:.3f}), bought parts on {LC_BOUGHT:.0%} ({F_BOUGHT_LOT:.3f})")
    say(f"    unit {LOT_N}: {band(*UNIT_10TH)};  lot average {band(*UNIT_LOT_AVG)}")
    say("  NON-RECURRING:")
    say(f"    tooling, jigs, pack line, rigs (section 3)  {band(TOOLING_LO, TOOLING_HI)}")
    for nm, lo, hi in QUAL_ROWS:
        say(f"    {nm[:60]:60s}{lo:9,.0f}-{hi:,.0f}")
    say(f"    drawings, {N_DRAWINGS} x {DWG_H[0]:.0f}-{DWG_H[1]:.0f} h        {band(ENG_LO, ENG_HI)}")
    say(f"    NRE total {band(NRE_LO, NRE_HI)}")
    say(f"  LOT OF {LOT_N}: recurring {band(*LOT_REC)} + NRE = {band(*LOT_TOTAL)}")
    say(f"    per aircraft with NRE amortised over the lot: {band(*LOT_PER_UNIT)}")
    say(f"  the F.7E claim {'HOLDS' if F7E_CLAIM_HOLDS else 'DOES NOT HOLD'}: even the lot-average LOW end "
        f"({money(UNIT_LOT_AVG[0], False)}) is above its top ({money(F7E_UNIT_COST_HI, False)})"
        if not F7E_CLAIM_HOLDS else "  the F.7E band holds at the lot-average low end")


def atp_report():
    head(f"10. ACCEPTANCE TEST PROCEDURE — {N_ATP} lines, every one with a number it fails against")
    say(f"  {'id':8s}{'item':46s}{'lower':>10s}{'upper':>10s} {'unit':7s}")
    for a in ATP:
        lo = "-" if a["lo"] is None else f"{a['lo']:,.4g}" if abs(a["lo"]) < 1e5 else f"{a['lo']:,.0f}"
        hi = "-" if a["hi"] is None else f"{a['hi']:,.4g}" if abs(a["hi"]) < 1e5 else f"{a['hi']:,.0f}"
        say(f"  {a['id']:8s}{a['item'][:46]:46s}{lo:>10s}{hi:>10s} {a['unit']}")
        say(f"  {'':8s}  method: {a['method']}; basis: {a['src']}")
    say(f"  ATP-22 at this BOM's mass ({BOM_MASS:.2f} kg): the mission needs {E_REQ_AT_BOM:,.0f} Wh against a "
        f"nominal {pd.E_USABLE_WH:,.0f} Wh -> {'PASSES' if ATP22_PASSES_AT_BOM else 'FAILS on a nominal pack'};")
    say(f"  margin {ATP22_MARGIN_WH:+,.0f} Wh ({ATP22_MARGIN_WH / E_REQ_AT_BOM:+.1%}); on station "
        f"{T_ONSTATION_AT_BOM:.3f} h against the {pd.T_ONSTATION_REQ:.1f} h requirement ({T_MARGIN_AT_BOM_H*60:+.1f} min; "
        f"layer 1's chain; R-MFG-9).")
    if HAVE_FLUTTER:
        say(f"  ATP-6 band {fl.TIP_DEFL_MIN*MM:.0f}-{fl.TIP_DEFL_MAX*MM:.0f} mm about {fl.TIP_DEFL*MM:.0f} mm is "
            f"flutter's on this wing; outside it the stiffness flutter's margin rests on is not the one built.")


def req_report():
    head("11. REQUIREMENTS ISSUED, FINDINGS, UPSTREAM FINDING")
    for rid, txt in REQUIREMENTS:
        say(f"  {rid:9s}{txt}")
    say()
    for kind, f, sym, old, new, why in FINDINGS:
        tag = "UPSTREAM FINDING" if kind == "UPSTREAM" else "finding (sibling)"
        say(f"  {tag}: {f} `{sym}`: {old} -> {new}")
        say(f"      {why}")


def convergence_report():
    head("12. RE-BASELINE 2 CONVERGENCE — this file's figures against the snapshots layer 1 now carries")
    say(f"  {'figure':32s}{'this file':>10s}{'pd':>10s}{'delta':>9s}{'tol':>8s}  verdict")
    rows = [("BOM mass vs pd.MTOW, kg", BOM_MASS, MTOW, CONV_TOL_KG, MTOW_CONVERGED),
            ("pack-wall allowance a side, mm", WALL_ALLOW_MFG * MM, pd.PACK_WALL_ALLOW * MM,
             WALL_ALLOW_TOL * MM, WALL_ALLOW_CONVERGED)]
    for nm, mine, snap, tol, okk in rows:
        say(f"  {nm:32s}{mine:10.3f}{snap:10.3f}{mine - snap:+9.3f}{tol:8.3f}  "
            f"{'CONVERGED' if okk else 'NOT CONVERGED'}")
    say(f"  {'mission energy at the mass, Wh':32s}{E_REQ_AT_BOM:10,.0f}{pd.MISSION['E_req']:10,.0f}"
        f"{E_REQ_AT_BOM - pd.MISSION['E_req']:+9,.0f}{'-':>8s}  pack {pd.E_USABLE_WH:,.0f} Wh "
        f"{'holds it' if ATP22_PASSES_AT_BOM else 'does NOT'}")
    say(f"  {'on station on pd pack, h':32s}{T_ONSTATION_AT_BOM:10.2f}{pd.T_ONSTATION_REQ:10.2f}"
        f"{T_ONSTATION_AT_BOM - pd.T_ONSTATION_REQ:+9.2f}{'-':>8s}  "
        f"{'meets' if T_ONSTATION_AT_BOM >= pd.T_ONSTATION_REQ else 'SHORT of'} the requirement")
    if HAVE_LAM:
        pr = _l1("fuselage pod")
        para(f"  the pod row, the largest mover: lam's pod {M_POD_LAM_ROW:.3f} kg (shell "
             f"{POD_SHELL_LAM:.3f} kg at {lam.POD_CAND[0]}+{lam.POD_CAND[0]} ply / {lam.POD_CAND[1]*MM:.0f} mm PMI on "
             f"{POD_SURF_LAM:.3f} m^2) {-(M_POD_LAM_ROW - M_POD):+.3f} motor bulkhead (install's) "
             f"{POD_STRETCH_KG:+.3f} loft's area {M_FILLET:+.3f} loft's fillet = {M_POD + POD_STRETCH_KG + M_FILLET:.3f} "
             f"kg against pd's {pr:.3f} kg cited snapshot ({M_POD + POD_STRETCH_KG + M_FILLET - pr:+.3f}).")
    say(f"  tolerances: mass = ATP-1's first-article band ({CONV_TOL_FRAC:.0%} of MTOW, lam WEIGH_TOL); "
        f"allowance = one cut-foam tolerance a side (ASSUMED)")
    say("  rows that moved by more than that fraction of themselves (BOM - pd):")
    for nm, d, src in RECON_MOVED:
        say(f"    {nm[:46]:46s}{d:+8.3f} kg  {src}")
    if not RECON_MOVED:
        say("    none")
    if not ATP22_PASSES_AT_BOM:
        if PACK_RESIZE:
            r = PACK_RESIZE
            para(f"  PACK-ONLY RESIZE (a lower bound; the wing held at {S:.2f} m^2): {PACK['S']}S{r['P']}P, "
                 f"{r['n']} cells, {r['E_usable']:,.0f} Wh usable against {r['E_req']:,.0f} Wh at {r['m']:.2f} kg "
                 f"({r['dm']:+.2f} kg on the BOM), wing loading {r['ws']:.2f} kg/m^2 against layer 1's "
                 f"{pd.WS_RULE:.2f} kg/m^2 catapult rule — a heavier wing loading than the rail's rule, so the "
                 f"real re-size is pd's fixed point on this BOM, and larger.")
        else:
            para(f"  PACK-ONLY RESIZE: no {PACK['S']}S pack up to {PACK_P_MAX_SEARCH}P closes the mission at "
                 f"this airframe — the fixed point diverges at the BOM's non-pack mass.")
    para(f"  VERDICT: the BOM is {'inside' if MTOW_CONVERGED else 'OUTSIDE'} the weigh-in band of layer 1's "
         f"MTOW. {'The loop has closed.' if MTOW_CONVERGED else 'The snapshots layer 1 carries do not describe the aircraft the re-run build-ups describe; the rows above are what pd must re-cite and re-solve on.'}")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    if OPTIONS:
        ok(all(o["D"][1] < o["C"][1] < o["B"][1] < o["A"][1] and o["D"][0] < o["C"][0] < o["B"][0] < o["A"][0]
               for o in OPTIONS.values()), "each option step lowers the unit cost")
        ok(abs(OPTIONS[sysm.RADIO_BASELINE]["A"][0] - UNIT_T1_LO) < 1e-6 and abs(OPTIONS[sysm.RADIO_BASELINE]["A"][1] - UNIT_T1_HI) < 1e-6,
           "the baseline tier's option A is the BOM's own T1")
        ok(OPTIONS["A"]["A"][1] < OPTIONS["B1"]["A"][1], "Tier A (no Starlink, a EUR 80-200 radio) is cheaper than the Silvus tier")
        ok(abs(attrition_per_station_day(1000.0, 0.05) - 900.0) < 1e-9, "attrition = 18 sorties x 5% x unit cost")
    # mass: the BOM equals its composed statement; every layer-1 row claimed once
    ok(abs(BOM_MASS - M_COMPOSED) < RECON_TOL_KG, f"BOM {BOM_MASS:.6f} != composed {M_COMPOSED:.6f}")
    ok(len(RECON) == len(pd.MASS_ITEMS) and len({r[0] for r in RECON}) == len(pd.MASS_ITEMS),
       "every layer-1 row appears exactly once in the reconciliation")
    ok(abs(sum(r[1] for r in RECON) - MTOW) < 1e-9, "zero substitution reproduces layer 1's MTOW")
    ok(abs(BOM_VS_L1_DELTA - sum(r[2] - r[1] for r in RECON)) < 1e-9, "the delta is the sum of the row deltas")
    ok(all(r["kg"] >= 0.0 for r in BOM), "no negative BOM mass")
    for pre, _v, _s in RECON_MAP:
        ok(len([r for r in pd.MASS_ITEMS if r[0].startswith(pre)]) == 1, f"prefix {pre!r} names one layer-1 row")
    ok(len({pre for pre, _v, _s in RECON_MAP}) == len(RECON_MAP), "each prefix claimed once")
    # A-14: exactly one motor bulkhead is weighed; the fillet is in the BOM when loft exists
    n_mb = (sum(1 for r in BOM if r["name"].startswith("motor bulkhead"))
            + (1 if M_POD >= M_POD_LAM_ROW and M_MOTOR_BULK_LAM > 0.0 else 0))
    ok(n_mb == (1 if (HAVE_INSTALL or HAVE_LAM) else 0), f"one motor bulkhead in the BOM ({n_mb})")
    if HAVE_INSTALL and M_MOTOR_BULK_INSTALL > 0.0:
        ok(abs(M_POD - (M_POD_LAM_ROW - M_MOTOR_BULK_LAM)) < 1e-12, "the pod row is lam's less its motor bulkhead")
    if HAVE_LOFT:
        ok(abs(sum(r["kg"] for r in BOM if r["dwg"] == "26E-218") - loft.FILLET_MASS) < 1e-12, "loft's fillet carried")
    if HAVE_ISR:
        ok(abs(M_GIMBAL - isr.GIMBAL_MASS_N6) < 1e-12, "the N6 turret is the one built (R-ISR-6)")
    if HAVE_INSTALL and HAVE_PROP:
        mg = {n_: m_ for n_, m_, _x, _b in install.ITEMS["motor_group"]}
        ok(abs(mg.get("motor", -1.0) - prop.MOTOR_MASS) < 1e-9, "install's motor is prop's R-PD-MOTOR motor")
        ok(any(n_.startswith("propeller") and abs(m_ - prop.PROP_MASS_BUILT) < 1e-9 for n_, m_ in mg.items()),
           "install's propeller is prop's as built")
    if HAVE_DYN:
        ok(abs(M_SERVOS - dyn.ACTUATION_MASS) < 1e-12, "servos are dyn's")
    ok(abs(M_HARNESS - (M_LOOM + M_UMBILICAL)) < 1e-12, "harness = loom + umbilical")
    if HAVE_SYS:
        ok(abs(M_HARNESS - sysm.HARNESS_COMPOSED_KG) < 1e-12, "harness row = sys.HARNESS_COMPOSED_KG (A-45)")
    if HAVE_INSTALL:
        ok(abs(M_PACK_STRUCT - install.PACK_STRUCT_MASS) < 1e-12, "mounting row = install.PACK_STRUCT_MASS (A-8/A-9)")
        ok(not any("frame" in n_ for n_, _m in PACK_STRUCT_BOM_ROWS), "no retention frame in the mounting rows")
        ok(PACK_FRAMES_IN_INSTALL == 0.0, "install carries no frame mass (lam's, in the pod row)")
    if HAVE_LAM and HAVE_INSTALL:
        ok(abs(sum(m_ for n_, m_ in PACK_STRUCT_BOM_ROWS if n_.startswith("keel")) - lam.M_KEEL_LAM) < 1e-12,
           "the keel is lam's")
    if HAVE_REC:
        ok(not any(r["name"].startswith("turret retract") for r in BOM) == (not rec.TURRET_RETRACTS),
           "no retract mechanism in the BOM unless rec adopts it (A-50)")
    ok(abs(T_MARGIN_AT_BOM_H - (T_ONSTATION_AT_BOM - pd.T_ONSTATION_REQ)) < 1e-15, "ATP-22 margin arithmetic")
    if HAVE_ENV:
        ok(abs(M_HEATER_KIT - env.HEATER_ROW_KG) < 1e-12, "heater row = env.HEATER_ROW_KG (the kit is not in it)")
        ok(abs(sum(r["kg"] for r in BOM if r["grp"] == "env kit") - M_HEATER_KIT) < 1e-12, "env-kit BOM rows = the row")
    if HAVE_REC:
        ok(abs(rec.recovery_mass(BOM_MASS)["m"] - M_REC_SYS) < 1e-8, "recovery re-converged on the BOM's own mass")
        ok(abs(sum(r["kg"] for r in BOM if r["grp"] == "recovery") - M_REC_SYS) < 1e-9, "recovery BOM rows = the row")
    # convergence arithmetic
    ok(MTOW_CONVERGED == (abs(BOM_MASS - MTOW) <= CONV_TOL_FRAC * MTOW + 1e-12), "the mass verdict is the arithmetic")
    ok(abs(2 * WALL_ALLOW_MFG + BLOCK_W_CELLS - STACK["module_w"] - 2 * CLEAR_BAY) < 1e-12,
       "the wall allowance closes the module width")
    ok(ATP22_PASSES_AT_BOM == (pd.E_USABLE_WH >= E_REQ_AT_BOM), "the ATP-22 verdict is the arithmetic")
    if PACK_RESIZE:
        ok(PACK_RESIZE["E_usable"] >= PACK_RESIZE["E_req"] and PACK_RESIZE["P"] >= PACK["P"], "the resize closes")
        if PACK_RESIZE["P"] > PACK["P"]:
            ok(not ATP22_PASSES_AT_BOM, "a bigger pack is found only when the nominal one fails")
    me_hi = pd.mission_energy(BOM_MASS + 1.0, S)["E_req"]
    ok(me_hi > E_REQ_AT_BOM, "a heavier aircraft needs more energy")
    # costs
    ok(all(0.0 <= r["lo"] <= r["hi"] for r in BOM), "every price band ordered and non-negative")
    ok(all(r["hi"] > 0.0 or r["basis"].startswith("in the") for r in BOM),
       "a zero-priced row is priced inside another row, and says so")
    ok(all(group_sum(g, "lo") > 0.0 for g in GROUPS), "every group costs something")
    ok(0.0 < UNIT_T1_LO < UNIT_T1_HI and 0.0 < NRE_LO < NRE_HI, "unit and NRE positive and ordered")
    ok(abs(UNIT_T1_LO - (AIRFRAME_T1[0] + PACK_T1[0] + PAYLOAD_T1[0] + REST_T1[0])) < 1e-6,
       "the four-way split sums to the unit cost")
    ok(abs(H_T1 - (sum(H_GROUP.values()) + H_ATP)) < 1e-9, "hours by group sum to T1")
    ok(abs(usd(1.0) - EUR_USD) < 1e-15, "currency conversion")
    # learning curve: limiting cases
    ok(abs(wright_avg(1.0, LOT_N) - 1.0) < 1e-12 and abs(wright_avg(LC_LABOUR, 1) - 1.0) < 1e-12,
       "Wright average reduces to 1 at LC 100 % and at n = 1")
    ok(abs(unit_k(LC_LABOUR, 2) - LC_LABOUR) < 1e-12, "unit 2 costs LC x unit 1")
    ok(UNIT_10TH[0] < UNIT_LOT_AVG[0] < UNIT_T1_LO, "unit 10 < lot average < unit 1")
    ok(LOT_TOTAL[0] > LOT_REC[0], "the lot carries its NRE")
    # process
    ok(abs(POSTCURE[-1][0] - T_POST_C) < 1e-12, "the post-cure ends at lam's stress-free temperature")
    ok(all(POSTCURE[i + 1][0] - POSTCURE[i][0] <= STEP_RISE_K + 1e-9 for i in range(len(POSTCURE) - 1)),
       "no post-cure step rises faster than the Tg it has produced")
    ok(POSTCURE[0][0] <= TG_RT - STEP_BELOW_TG_K + 1e-9, "the first hold sits under the RT-cured Tg")
    ok(abs(cycle_hours([(T_ROOM_C, 0.0)])) < 1e-12, "a zero-hold cycle at room temperature takes no time")
    z = Part("X", "zero", "none", 0.0, 0.0, 0.0, 0.0)
    ok(abs(part_hours(z)["total"] - (BAG_H_PART + MOULD_PREP_H) * (1 + INSPECT_FRAC)) < 1e-12,
       "a zero-area part costs only its fixed hours")
    ok(part_material_eur(z) == (0.0, 0.0), "a zero-area part costs no material")
    ok(T_POST_BOND_C <= ADH_TG - STEP_BELOW_TG_K + 1e-9, "bonded assemblies stay under the paste's Tg")
    ok(TOOL_HDT_REQ_C > T_POST_C, "the mould survives the post-cure")
    # GD&T
    H, T = floating_fastener(sd.D_ROOT_BOLT)
    ok(abs(T - (H - sd.D_ROOT_BOLT)) < 1e-15 and abs(fixed_fastener(sd.D_ROOT_BOLT)[1] - T / 2) < 1e-15,
       "floating T = H - F, fixed T = (H - F)/2")
    d = INC_TOL_DEG
    dp = sd.trim(sd.CG_FWD, i_t_deg=sd.I_TAIL_DEG + d)[2] - sd.trim(sd.CG_FWD)[2]
    dm = sd.trim(sd.CG_FWD, i_t_deg=sd.I_TAIL_DEG - d)[2] - sd.trim(sd.CG_FWD)[2]
    ok(abs(dp + dm) < 1e-9, "elevator trim is linear in tail incidence (symmetric about the setting)")
    ok(abs(INC_TOL_EACH_DEG * math.sqrt(N_INC_CONTRIB) - INC_TOL_DEG) < 1e-12, "the RSS allocation closes")
    # stack-up
    s = STACK
    ok(abs(s["module_w"] + s["gap"] - s["w_in"]) < 1e-12, "stack-up arithmetic closes")
    if HAVE_LOFT:
        ok(s["gap"] >= 2 * CLEAR_BAY - 1e-9, "loft's section holds at least the module + ITEM_CLEAR")
        ok(LOFT_SECTION_TIGHT == (abs(s["gap"] - 2 * CLEAR_BAY) < 1e-6), "the tight-section flag is the arithmetic")
        _l, w_mod, _h = loft.pack_module_dims(T_INS_BAY)
        ok(abs(w_mod - s["module_w"]) < 1e-12, "the stack's contributors sum to loft's module width")
    ok(s["worst"] <= s["rss"] <= s["gap"], "worst case <= RSS <= nominal")
    ok(s["worst"] > 0.0, f"the pack bay closes worst case ({s['worst']*MM:.2f} mm)")
    # pack line
    ok(abs(I_SC_GROUP_A - CELL["V_nom"] * P_GROUP / CELL["R_dc"]) < 1e-9, "group short-circuit current")
    ok(abs(E_GROUP_WH * S_SERIES - E_PACK_WH) < 1e-9, "groups x series = pack energy")
    ok(H_PACK_LINE > 0.0 and H_PACK_ELAPSED >= H_PACK_LINE, "pack line hours")
    # ATP: every line numeric
    ids = [a["id"] for a in ATP]
    ok(len(ids) == len(set(ids)), "ATP ids unique")
    for a in ATP:
        vals = [v for v in (a["lo"], a["hi"]) if v is not None]
        ok(len(vals) >= 1 and all(isinstance(v, (int, float)) and math.isfinite(v) for v in vals),
           f"{a['id']} has a finite numeric acceptance")
        if a["lo"] is not None and a["hi"] is not None:
            ok(a["lo"] < a["hi"], f"{a['id']} band ordered")
    ok(N_ATP == len(ATP) and abs(H_ATP - N_ATP * ATP_H_PER_LINE) < 1e-12, "ATP hours")
    if verbose:
        say(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("Every shop rate of section 4 (cut, lay, core, bag, trim, prep, inspection, assembly hours)",
     "class figures for hand wet layup; a time study on the first article replaces them (R-MFG-10)."),
    ("Cure: pot life 120 min, crew 2, 80 kPa bag, 24 h RT, 5 K under Tg per hold, 10 K/h ramp, 2 h / 8 h holds",
     "laminating-resin TDS class; the Tg rule's 20 K step is lam's POSTCURE_BELOW_TG_K."),
    ("Tooling: 10 mm tooling laminate, 1,900 kg/m^3, 40 % backing, face 1.35 x part, plug and mould EUR/m^2",
     "mould-shop class figures; the resin HDT requirement is derived (R-MFG-1)."),
    ("Every fixed tool, jig, pack-line and rig price", "catalogue class, not quoted."),
    ("Si-anode cell at 3-7x the P45B price", "the cell is quote-only; no public price exists (R-PD-CELL)."),
    ("Gimbal EUR 22-40k, Starlink EUR 200-527", "CITED (F.7E; spacelink-systems.com / TechCrunch)."),
    ("rev 5: pods EUR 1,300-3,500 each without the radio", "ASSUMED; the old EUR 4,000-12,000 mast RF line is split into pods and the MANET radio"),
    ("rev 5: MANET radio A EUR 80-200, B/B8/B+ EUR 2,500-3,500", "CITED fischer26-whitepaper class figures; B+ (SL5200) is quote-only"),
    ("rev 5: Ukrainian labour EUR 10-20/h; COTS gimbal EUR 6,160-8,000; Orin Nano Super EUR 400-600 + EUR 900-1,700 rest of the avionics", "labour/gimbal from handover 5, Jetson CITED whitepaper, rest ASSUMED"),
    ("N6 turret at 1.2-1.8x the F.7E gimbal band; R-PD-MOTOR motor at 1.5-3.0x the cited U11 II (+25 % EU)",
     "both parts are quote-only (R-MFG-15); the multiples are placeholders a vendor quote replaces."),
    ("Servos EUR 150-450 each (dyn's class), R-SYS-16 regulators EUR 25-70, umbilical, fillet filler, prop",
     "class figures."),
    ("Fillet 1.0 h per metre; pack-only resize scales the module and its mounting linearly with cells",
     "shop class figure; the resize is a stated lower bound, the real one is pd's fixed point."),
    ("Convergence tolerances: ATP-1's weigh band on MTOW, one cut-foam tolerance on the wall allowance",
     "acceptance numbers written here."),
    ("Mast gimbals, dome, avionics, servos, recovery, heater-kit, ESC, prop price bands",
     "class figures; F.7A gives no prices for the masts and dome."),
    ("Labour EUR 55-85/h burdened; learning 85 % labour, 95 % bought",
     "an EU small-shop rate and a hand-layup-class curve; both are decisions to be replaced by a quote."),
    ("Qualification bands: coupons EUR 60-150 each, drop tests, chamber, GVT, cell bench; 12-20 h per drawing",
     "test-house and engineering class figures."),
    ("GD&T: 0.05 mm net fit, 0.5 deg turret tilt, 0.2 deg shoe yaw, 2 mm shoe station, 0.25 deg thrust line",
     "interface practice; the 0.1 deg incidence is the brief's, and its trim cost is computed."),
    ("Stack-up: holder +/-0.2 mm, foam +/-0.5 mm/face, film 0.3 mm, OML +/-0.3 mm/side",
     "process class figures; the wall band is lam's cured-ply band."),
    ("ATP acceptance bands marked ASSUMED (load +/-2 %, 2 % set, throws +/-1 deg, 0.25 deg free play, "
     "-20 C at 70 %, IR 1 MOhm, heater +/-10 %, IAS +/-0.5 m/s, RF, first-flight tolerances)",
     "written here as acceptance numbers; every other ATP number is imported from the module named."),
    ("Pack line: grading +/-2 % / +10 % IR / 10 mV, 5 h per channel cycle, 48 channels, 4 spots per end",
     "production practice for 21700 packs; the hazard figures are computed from the cell."),
]


def main():
    header_report()
    tree_report()
    process_report()
    tooling_report()
    hours_report()
    pack_line_report()
    gdt_report()
    stack_report()
    bom_report()
    cost_report()
    atp_report()
    req_report()
    convergence_report()
    selfcheck()
    head("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        say(f"  * {a}")
        say(f"      {why}")


if __name__ == "__main__":
    main()
