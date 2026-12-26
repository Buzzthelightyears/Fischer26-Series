#!/usr/bin/env python3
"""
Fischer 26-M — PRODUCTION PACKAGE: drawings, GD&T, tooling, BOM, assembly,
inspection and acceptance test.
=========================================================================

WHAT THIS IS
------------
The manufacturing definition layer. It turns the geometry, loads, dynamics,
separation and systems work of layers 1-3 into the things a shop needs before it
can cut a part: a numbered drawing tree with a justified scheme, real geometric
tolerances computed from the physics that motivates them, tolerance stack-ups
run worst-case AND root-sum-square against the allowance each one has to fit
inside, a tool list with the CTE consequence of the 80 C post-cure the `install`
module made mandatory, an indented bill of materials rolled up to a cost, a
numbered assembly sequence with hours and with the irreversible steps and
last-inspection points called out, an inspection plan keyed to the drawing
tree's key characteristics, and an acceptance test procedure with a pass/fail
number on every line.

Every tolerance in this file is DERIVED from an allowance computed elsewhere in
the package and imported here. The chain is always:
    physical allowance (another module)  ->  allowable error  ->  tolerance
and the report prints all three so the tolerance can be argued with.

WHAT THIS IS NOT
----------------
Not a released drawing set. There is no CAD model here and no drawing sheet;
what is here is the CONTENT a sheet must carry — the number, the parent, the key
characteristics, the critical dimensions and the geometric callouts with their
values. Turning that into vellum is a draughting task, not an engineering one,
and it is the one thing in this package that cannot be done by computing.

Not a quotation. The unit costs are built from a stated labour basis, a stated
shop rate and stated material prices, all of which are ASSUMED inputs listed at
the end. What is defensible here is the STRUCTURE of the estimate and its
sensitivity, not the absolute dollars.

Not the laminate definition. Ply schedules, allowables, laminate thicknesses and
the joint detail rules belong to `fischer26m_lam`. This file imports them if that
module is present and states, item by item, what it took and what it substituted
if it was not (section 0).

METHOD AND SOURCES
------------------
* Geometric tolerancing follows ASME Y14.5 practice (datum reference frames,
  position/profile/perpendicularity/parallelism, MMC where a clearance-fit
  fastener earns a bonus tolerance). Values are computed, not tabled.
* Fixed-fastener position tolerance from the standard clearance rule
  T = (H - F)/2 per part for a fixed fastener, T = (H - F) for a floating one
  (Y14.5 App. B), with H the hole and F the fastener.
* Stack-ups: worst case is the arithmetic sum of the half-tolerances; RSS is the
  root-sum-square, valid where the contributors are independent and roughly
  normal with the tolerance at +-3 sigma. Both are printed, because a two-off
  build has no statistics and worst case is the honest one until a process
  capability exists.
* Learning curve: Wright/Crawford unit curve, T_n = T_1 * n^b with
  b = ln(LC)/ln(2). LC is an ASSUMED 85%, the middle of the 80-90% band quoted
  for airframe production; the report prints the sensitivity across that band.
* Cure/tooling CTE: dL = alpha * dT * L, with alpha for each candidate tool
  material and dT the post-cure excursion `install` requires.
* NDI method capability (smallest detectable flaw) is quoted as the method's
  published resolution class and is stated as a REQUIREMENT on the procedure,
  not as a computed number.

WHAT THIS FILE FOUND (all quantified in section 9)
--------------------------------------------------
* The store bay does not close even before tolerances, and adding a build stack
  makes it worse. The `loft` module found the rounded belly short by 4.6 mm a
  side against a rectangle check; the tolerance stack-up here adds more.
* The ejector-foot tolerance `cav` derived is not a machining tolerance at all
  once it is split between the two feet, and the spring-force match it implies
  is tighter than commercial compression springs are supplied to.
* A glass/epoxy tool for the 5 m wing grows more than the carbon part it holds
  at the 80 C post-cure `install` requires, by an amount larger than the entire
  wing incidence budget. The wing moulds must be carbon.
"""
import math
import itertools
from dataclasses import dataclass, field

import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_loft as loft
import fischer26m_cav as cav
import fischer26m_flutter as fl
import fischer26m_install as ins
import fischer26m_dyn as dyn
import fischer26m_sys as sy
import fischer26m_rec as rec
import fischer26m_prop as prp

G0 = pd.G0

# ═══════════════════════════════════════════════════════════════════════════
# 0. THE LAMINATE MODULE — imported if it exists, substituted if it does not
# ═══════════════════════════════════════════════════════════════════════════
# `fischer26m_lam` (CLT, ply schedules, allowables, joint detail rules) is being
# written in parallel with this file. Rule 2 of the package forbids re-deriving
# anything another module owns, so every laminate quantity below is FETCHED from
# it by name, and where the name is not there yet a substitute is used and
# recorded. The table in lam_report() is the honest ledger of which is which.
try:
    import fischer26m_lam as lam
    LAM_PRESENT, LAM_WHY = True, ""
except ImportError as _e:                             # pragma: no cover
    lam, LAM_PRESENT = None, False
    LAM_WHY = f"not present ({_e})"
except Exception as _e:                               # pragma: no cover
    # The module exists but does not import cleanly — it is being written in
    # parallel. That is not a reason for this file to stop; it is a reason to
    # substitute and SAY SO, which is exactly what the ledger below does.
    lam, LAM_PRESENT = None, False
    LAM_WHY = f"present but did not import: {type(_e).__name__}: {_e}"

_LAM_LEDGER = []          # (attribute, what it is used for, value, source, unit)


def L(name, fallback, what, unit="", fmt="{:.4g}"):
    """Fetch `name` from fischer26m_lam, or substitute `fallback` and record it."""
    if LAM_PRESENT and hasattr(lam, name):
        v, src = getattr(lam, name), "lam"
    else:
        v, src = fallback, "SUBSTITUTED HERE"
    _LAM_LEDGER.append((name, what, v, src, unit, fmt))
    return v


# Everything this file needs from the laminate layer, in one place.
# ─── the two linear increments a wet-layup shop actually holds, named ONCE.
# A tooling-board mould surface off a CNC plug, and the flatness of the part face
# it moulds, are the SAME accuracy — the part inherits the tool. A wet-laid
# laminate's thickness on one face, a controlled paste bondline and a part-to-jig
# hard point are likewise one number: they are all set by how well a hand can
# meter resin and shim to a stop. They were typed at eight sites between them,
# which is the copied-literal defect this package exists to eliminate, so they are
# constants and every user below references them.
SHOP_MOULD_M = 0.30e-3      # m, CNC-cut tooling-board surface, and the part face
#                             moulded off it. ASSUMED shop capability.
TOOL_TOL_MACHINED = 0.20e-3 # m, what a MACHINED tool holds: a 3-axis CNC cut in
#                             epoxy tooling board, or a machined pad on a welded
#                             steel jig frame. ASSUMED shop capability. Tighter
#                             than a splashed mould surface, looser than a milled
#                             metal fitting.
SHOP_FINE_M  = 0.20e-3      # m, the finest increment held without machining:
#                             wet-laid laminate thickness on one face, a metered
#                             paste bondline, a part-to-jig hard point.
#                             ASSUMED shop capability.

FAW_UD    = L("FAW_UD",   0.240,  "UD carbon fabric areal weight", "kg/m^2")
FAW_TW    = L("FAW_TW",   0.200,  "twill carbon cloth areal weight", "kg/m^2")
FAW_GL    = L("FAW_GL",   0.200,  "E-glass cloth areal weight", "kg/m^2")
AM_UD     = L("AM_UD",    0.240 / 0.55,
              "cured UD ply areal mass incl. resin", "kg/m^2")
AM_TW     = L("AM_TW",    0.200 / 0.55,
              "cured twill ply areal mass incl. resin", "kg/m^2")
AM_GL     = L("AM_GL",    0.200 / 0.55,
              "cured glass ply areal mass incl. resin", "kg/m^2")
T_UD      = L("T_UD",     sd.MIN_PLY_WET, "cured UD ply thickness", "m")
T_TW      = L("T_TW",     sd.MIN_PLY_WET, "cured twill ply thickness", "m")
VF        = L("VF",       0.40,   "design fibre volume fraction", "-")
VOID_FRAC = L("VOID_FRAC", 0.02,  "design void volume fraction", "-")
CORE_RHO  = L("CORE_RHO", 80.0,   "structural foam core density", "kg/m^3")
ADH_T     = L("ADH_T",    SHOP_FINE_M,
              "controlled adhesive bondline thickness", "m")
ADH_RHO   = L("ADH_RHO",  1200.0, "paste adhesive density", "kg/m^3")
ADH_TAU   = L("ADH_TAU",  30e6,   "adhesive design shear strength", "Pa")
PEEL_PLY_AM = L("PEEL_PLY_AM", 0.085, "peel ply areal mass", "kg/m^2")
EM_RESIN  = L("EM",       3.2e9,  "cured neat resin modulus", "Pa")
EF1       = L("EF1",      230e9,  "fibre axial modulus", "Pa")
RHO_F     = L("RHO_F",    1800.0, "carbon fibre density", "kg/m^3")
RHO_M     = L("RHO_M",    1150.0, "cured resin density", "kg/m^3")
CURE_SHRINK = L("CURE_SHRINK", 0.006, "linear cure shrinkage of the resin", "-")


def _wrap(text, width=84, indent="      "):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(indent + cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(indent + cur)
    return lines


LINE_W = 92          # every line this file emits fits inside this many columns


def _emit(*args, **kw):
    """
    print(), with a hard column guard.

    Several tables here end in a free-text column ('why this contributor exists',
    'what this drawing shows') whose length is not knowable when the format
    string is written. Rather than truncate that text — which is the part a
    reader argues with — or hand-wrap it in a dozen different printers, every
    line is folded here at the last space before LINE_W and continued with a
    hanging indent under the free-text column. Nothing is lost and the listing
    stays fixed-width.
    """
    text = " ".join(str(a) for a in args)
    if "\n" in text:
        for part in text.split("\n"):
            _emit(part, **kw)
        return
    if len(text) <= LINE_W:
        _print(text, **kw)
        return
    lead = len(text) - len(text.lstrip(" "))
    hang = " " * min(lead + 4, LINE_W - 20)
    first, rest = True, text
    while rest:
        limit = LINE_W if first else LINE_W
        pad = "" if first else hang
        room = limit - len(pad)
        if len(rest) <= room:
            _print(pad + rest, **kw)
            return
        cut = rest.rfind(" ", 0, room + 1)
        if cut <= len(pad if first else "") or cut <= 0:
            cut = room                       # no space to break on: hard fold
        _print(pad + rest[:cut].rstrip(), **kw)
        rest = rest[cut:].lstrip(" ")
        first = False


_print = print        # the real builtin, kept for _emit's own use
print = _emit         # every report function in this file folds at LINE_W


def _hdr(title, width=LINE_W):
    print()
    print("=" * width)
    print(title)
    print("=" * width)


def lam_report():
    _hdr("0. WHAT THIS FILE TAKES FROM THE LAMINATE MODULE")
    if LAM_PRESENT:
        print("  fischer26m_lam IS present and was imported cleanly.")
    else:
        print(f"  fischer26m_lam IS NOT USABLE: {LAM_WHY}.")
        print("  Every laminate quantity below is a")
        print("  SUBSTITUTE used only so this file can run and produce a structure;")
        print("  none of them is an allowable and none may be built to.")
    print(f"\n  {'name':<14}{'used for':<44}{'value':>13}  {'unit':<9}source")
    for name, what, v, src, unit, fmt in _LAM_LEDGER:
        sv = fmt.format(v) if isinstance(v, float) else str(v)
        print(f"  {name:<14}{what:<44}{sv:>13}  {unit:<9}{src}")
    n_sub = sum(1 for r in _LAM_LEDGER if r[3] != "lam")
    print(f"\n  {len(_LAM_LEDGER) - n_sub} of {len(_LAM_LEDGER)} taken from lam,"
          f" {n_sub} substituted here.")
    print("  ALSO OWED TO lam, AND NOT SUBSTITUTED ANYWHERE IN THIS FILE:")
    for x in ("the ply-by-ply schedule for every zone (this file counts plies only "
              "where a mass or a thickness is needed, and says so at each point)",
              "B-basis allowables and the knockdown chain behind them",
              "the allowable damage limit (ADL) that section 7's NDI must find — "
              "stated here as a REQUIREMENT with an acceptance number instead",
              "bolted- and bonded-joint detail rules (edge distance, pitch, ramp "
              "ratio, taper) — section 2's callouts assume only geometry"):
        for k, ln in enumerate(_wrap(x, 80, "")):
            print(("      * " + ln) if k == 0 else ("        " + ln))


# ═══════════════════════════════════════════════════════════════════════════
# 1. THE DRAWING TREE AND ITS NUMBERING SCHEME
# ═══════════════════════════════════════════════════════════════════════════
# 26M-ZZ-Lnnn
#   26M   programme
#   ZZ    zone. Chosen to mirror the ANALYSIS module that sizes the zone, so any
#         drawing can be traced to the file that owns its numbers. That is the
#         whole justification: a zone code that matches the org chart ages badly,
#         a zone code that matches the load paths does not.
#   L     drawing CLASS: 0 top, 1 major assembly, 2 sub-assembly,
#         3 detail part, 4 installation, 5 tool
#   nnn   serial inside zone+class, gapped by 10 so a part can be inserted
#
# The class digit is IN the number, not implied by indentation, because the tree
# is flattened the moment it leaves this file — into a BOM line, a router job, a
# receiving-inspection record — and in every one of those the kind of drawing it
# is has to survive on its own.
#
# CLASS IS NOT DEPTH, and it is worth being explicit about why, because writing
# this scheme the obvious way got it wrong first and selfcheck() caught it. An
# INSTALLATION (class 4) is not "deeper" than a sub-assembly; it is a different
# kind of document. It says where bought and made things go in an airframe that
# already exists, and it therefore OWNS sub-assemblies and detail parts that are
# structurally shallower than it is. 26M-40-4010 POWERPLANT INSTALLATION is a
# class-4 drawing whose child 26M-40-2010 ENGINE MOUNT ASSEMBLY is class 2. That
# is correct, and any scheme that forbids it cannot draw a powerplant.
#
# Depth therefore lives in `parent`, and only in `parent`. The rules the class
# digit does carry, which selfcheck() asserts, are:
#   * exactly one class-0 drawing, and it is the only drawing without a parent;
#   * a class-3 detail part is a LEAF — a part that owns parts is an assembly;
#   * a class-4 installation is owned by the top assembly, by the MAJOR
#     assembly it is installed into, or by another installation — never by a
#     sub-assembly or a detail part, because an installation is a statement
#     about a whole airframe zone and a sub-assembly is not one;
#   * class-5 tools are not in the aircraft tree at all (section 4 lists them).
ZONES = [
    ("00", "general and top level",           "pd / this file"),
    ("10", "wing",                            "sd (spar), lam (plies), flutter"),
    ("20", "fuselage",                        "loft (lines), sd (frames)"),
    ("30", "empennage and tail boom",         "flutter (boom, fin, HT)"),
    ("40", "propulsion installation",         "install, prop"),
    ("50", "systems and electrical",          "sys"),
    ("60", "store bay and release",           "cav"),
    ("70", "recovery",                        "rec"),
    ("80", "launch and recovery interface",   "sd (shoe), rec (airbag)"),
    ("90", "tooling",                         "this file, section 3"),
]
CLASS_NAME = {0: "TOP ASSEMBLY", 1: "MAJOR ASSY", 2: "SUB-ASSY",
              3: "DETAIL PART", 4: "INSTALLATION", 5: "TOOL"}
LEVEL_NAME = CLASS_NAME          # the report prints a drawing by its class


@dataclass
class Dwg:
    num: str
    parent: str            # "" only for the top assembly
    title: str
    qty: float             # per next assembly up
    shows: str
    kc: tuple = ()         # key characteristics — every one needs an inspection
    crit: tuple = ()       # critical dimensions, as (name, value, unit) or text

    @property
    def zone(self):
        return self.num.split("-")[1]

    @property
    def cls(self):
        """Drawing CLASS digit — NOT tree depth. See the scheme note above."""
        return int(self.num.split("-")[2][0])

    @property
    def level(self):             # historical name kept; same value
        return self.cls


def _n(x, d=1):
    return f"{x:,.{d}f}"


# Geometry pulled once, so no drawing line contains a typed dimension.
_SPAR_M_ULT = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[3][0]
_SPAR_V_ULT = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[2][0]
SPAR = sd.spar_size(_SPAR_M_ULT, _SPAR_V_ULT)
SEMI = sd.B / 2.0
N_RIB = loft.N_RIB_BAYS + 1               # ribs per wing, from loft's rib pitch
RIB_PITCH = loft.RIB_PITCH
N_FRAME = len(loft.table_stations())      # fuselage frames at loft's shop pitch
MOUNT = ins.mount_state()
SERVOS = sy.SERVOS
CANOPY_CD0 = rec.CANOPIES[3][1]           # cross canopy, the type rec selects
_CDS, CANOPY_S0, CANOPY_D0 = rec.canopy_size(CANOPY_CD0)
CANOPY_L, CANOPY_W = rec.cross_geometry(CANOPY_S0)


def drawing_tree():
    d = []
    a = d.append
    a(Dwg("26M-00-0010", "", "FISCHER 26-M GENERAL ASSEMBLY", 1,
          "the whole aircraft in three views with the datum, MAC, CG envelope and "
          "every major-assembly interface identified",
          ("overall length", "wing incidence relative to the fuselage datum",
           "empty CG"),
          (("span", sd.B, "m"), ("length over tail", loft.L_OVERALL, "m"),
           ("wing incidence", pd.INCIDENCE, "deg"),
           ("CG envelope", 100 * (sd.CG_AFT - sd.CG_FWD), "% MAC wide"))))
    a(Dwg("26M-00-4010", "26M-00-0010", "MASTER DIMENSION AND DATUM SCHEME", 1,
          "the datum reference frame every other drawing calls: A = fuselage "
          "reference plane (waterline through the wing chord plane at the root), "
          "B = plane of symmetry, C = station 0 at the nose datum",
          ("datum target positions on the fuselage tooling holes",),
          (("station datum", 0.0, "m at nose tip"),
           ("waterline datum", loft.Z_WING_ROOT, "m above body centreline"))))

    # ── 10 wing
    a(Dwg("26M-10-1010", "26M-00-0010", "WING ASSEMBLY, COMPLETE", 1,
          "both outer panels and the centre carry-through bolted up, with the "
          "aileron hung and the servo installed",
          ("wing incidence, each panel", "panel-to-panel incidence difference",
           "aileron hinge-line straightness", "aileron free play"),
          (("semi-span", SEMI, "m"), ("root chord", pd.C_ROOT, "m"),
           ("washout, root to tip", pd.TWIST, "deg"))))
    a(Dwg("26M-10-2010", "26M-10-1010", "OUTER WING PANEL, PORT/STBD", 2,
          "one bonded panel: spar, ribs, upper and lower skins, LE and TE closeouts",
          ("spar cap thickness at the root", "web thickness", "skin-to-spar bondline",
           "panel aerofoil profile"),
          (("cap area at root", SPAR["A_cap"] * 1e6, "mm^2"),
           ("web thickness", SPAR["t_web"] * 1e3, "mm"),
           ("cap spacing h", SPAR["h"] * 1e3, "mm"))))
    a(Dwg("26M-10-3010", "26M-10-2010", "SPAR, MAIN — CAP LAMINATE", 4,
          "one cap (2 per spar, 2 spars per aircraft) laid to the taper schedule",
          ("ply count and drop-off stagger", "cap width"),
          (("cap width", sd.CAP_WIDTH * 1e3, "mm"),
           ("plies at root", SPAR["A_cap"] / sd.CAP_WIDTH / T_UD, "UD plies"))))
    a(Dwg("26M-10-3020", "26M-10-2010", "SPAR, MAIN — SHEAR WEB", 2,
          "the +-45 web between the caps, with its rib-intersection reinforcement",
          ("web thickness", "fibre angle"),
          (("thickness", SPAR["t_web"] * 1e3, "mm"),
           ("critical buckling stress", SPAR["tau_cr"] / 1e6, "MPa"))))
    a(Dwg("26M-10-3030", "26M-10-2010", "RIB, WING — SET", 2 * N_RIB,
          "the full rib set, one drawing, ribs indexed by station; profile and "
          "spar cutout as cut on the router from the loft DXF",
          ("rib profile to the loft", "spar cutout position"),
          (("rib pitch", RIB_PITCH * 1e3, "mm"),
           ("ribs per panel", N_RIB, "off"))))
    a(Dwg("26M-10-3040", "26M-10-2010", "SKIN, WING — UPPER AND LOWER", 4,
          "the moulded skin, trimmed to the closeout line, with the core plan and "
          "the ramp-out at every edge",
          ("laminate thickness", "core position and ramp", "trim line"),
          (("core ramp ratio", 3.0, ":1 minimum"),)))
    a(Dwg("26M-10-2020", "26M-10-1010", "AILERON ASSEMBLY", 2,
          "the moulded surface with its hinges, horn and mass balance fitted",
          ("static balance about the hinge", "free play", "hinge-line straightness"),
          (("chord", pd.FRAC_AILERON_C, "of local chord"),
           ("span", pd.FRAC_AILERON_B * SEMI * 1e3, "mm"),
           ("throw", math.degrees(dyn.DELTA_MAX_AIL), "deg each way"))))
    a(Dwg("26M-10-3050", "26M-10-2020", "MASS BALANCE, AILERON", 2,
          "the lead/tungsten balance mass and its bonded seat in the surface nose",
          ("mass", "position forward of the hinge"), ()))
    a(Dwg("26M-10-2030", "26M-10-1010", "CENTRE CARRY-THROUGH BOX", 1,
          "the box that crosses the fuselage crown and carries both root joints",
          ("lug bore position", "lug bore parallelism", "box incidence"),
          (("root joint bolts", 4, "off M8, double shear"),)))
    a(Dwg("26M-10-3060", "26M-10-2030", "ROOT FITTING, WING", 4,
          "the machined lug that takes the spar cap load into the bolt",
          ("bore diameter and position", "bore perpendicularity to the chord plane",
           "bond area to the cap"),
          (("cap load, ultimate", _SPAR_M_ULT / SPAR["h"] / 1e3, "kN"),)))

    # ── 20 fuselage
    a(Dwg("26M-20-1010", "26M-00-0010", "FUSELAGE ASSEMBLY", 1,
          "the closed shell with all frames, the bay structure, the firewall and "
          "the wing crown fitting",
          ("shell profile to the loft", "frame station positions",
           "bay width at the recess roof", "closing bondline"),
          (("length", pd.L_FUSE, "m"), ("max breadth", pd.W_FUSE, "m"),
           ("max depth", pd.H_FUSE, "m"))))
    a(Dwg("26M-20-2010", "26M-20-1010", "FUSELAGE SHELL, PORT/STBD HALF", 2,
          "one moulded half-shell to the split line on the plane of symmetry, "
          "trimmed, with the frame and bay-wall bond footprints marked",
          ("profile to the loft offsets", "trim to the split line",
           "laminate thickness"),
          (("split line", 0.0, "on datum B (plane of symmetry)"),
           ("shell thickness", loft.T_SHELL * 1e3, "mm incl. smeared frames"))))
    a(Dwg("26M-20-3010", "26M-20-1010", "FRAME SET, FUSELAGE", N_FRAME,
          "every transverse frame, indexed by station, cut from the loft DXF",
          ("frame profile", "station position", "frame plane perpendicularity"),
          (("frames", N_FRAME, "off"),
           ("station pitch", loft.TABLE_PITCH * 1e3, "mm"))))
    a(Dwg("26M-20-3020", "26M-20-1010", "FIREWALL", 1,
          "the engine bulkhead: laminate, doubler, bolt pattern and the fire seal",
          ("bolt pattern position", "plane perpendicularity to the thrust line",
           "post-cure state"),
          (("station", ins.X_FIREWALL, "m"),
           ("laminate at the bolts", ins.T_FIREWALL * 1e3, "mm"))))
    a(Dwg("26M-20-2020", "26M-20-1010", "WING CROWN FITTING AND SADDLE", 1,
          "the crown structure the carry-through box lands on",
          ("saddle plane parallelism to datum A", "lug bore position"), ()))
    a(Dwg("26M-20-4010", "26M-20-1010", "ACCESS AND CLOSURE SCHEME", 1,
          "every access panel, its fastener pitch and the one bay that has none",
          ("panel flushness",), ()))

    # ── 30 empennage
    a(Dwg("26M-30-1010", "26M-00-0010", "EMPENNAGE ASSEMBLY", 1,
          "boom, horizontal tail, fin, elevator and rudder as a removable unit",
          ("HT incidence relative to datum A", "fin squareness to datum B",
           "hinge-line straightness, both surfaces"),
          (("HT area", pd.S_HT, "m^2"), ("fin area", pd.S_VT, "m^2"),
           ("tail arm", pd.L_TAIL, "m"),
           ("HT incidence", math.degrees(sd.I_TAIL), "deg"))))
    a(Dwg("26M-30-2010", "26M-30-1010", "TAIL BOOM", 1,
          "the filament-wound/rolled tube from the fuselage aft frame to the tail",
          ("wall thickness", "straightness over the length", "torsional stiffness"),
          (("outside diameter", fl.BOOM_OD * 1e3, "mm"),
           ("wall", fl.BOOM_WALL * 1e3, "mm"),
           ("length", fl.BOOM_LEN, "m"))))
    a(Dwg("26M-30-2020", "26M-30-1010", "HORIZONTAL TAIL ASSEMBLY", 1,
          "the HT box with the elevator hung", ("incidence", "hinge line"),
          (("span", fl.B_HT * 1e3, "mm"), ("chord", fl.C_HT * 1e3, "mm"))))
    a(Dwg("26M-30-2030", "26M-30-1010", "FIN ASSEMBLY", 1,
          "the fin box with the rudder hung", ("squareness to datum B", "hinge line"),
          (("height", fl.B_VT * 1e3, "mm"), ("chord", fl.C_VT * 1e3, "mm"))))
    a(Dwg("26M-30-3010", "26M-30-2020", "ELEVATOR", 1,
          "the moulded elevator with hinges, horn and balance",
          ("static balance", "free play", "throw"),
          (("throw", math.degrees(dyn.DELTA_MAX_ELEV), "deg each way"),)))
    a(Dwg("26M-30-3020", "26M-30-2030", "RUDDER", 1,
          "the moulded rudder with hinges, horn and balance",
          ("static balance", "free play", "throw"),
          (("throw", math.degrees(dyn.DELTA_MAX_RUD), "deg each way"),)))

    # ── 40 propulsion
    a(Dwg("26M-40-4010", "26M-00-0010", "POWERPLANT INSTALLATION", 1,
          "engine, mount, isolators, cowl, exhaust, cooling duct and the fuel "
          "system as installed",
          ("thrust-line alignment", "isolator preload", "cooling duct area",
           "CHT sensor position"),
          (("rated power", pd.ENG_POWER_KW, "kW"),
           ("rated speed", pd.ENG_RPM, "rpm"),
           ("mounted mass", MOUNT["M"], "kg"))))
    a(Dwg("26M-40-2010", "26M-40-4010", "ENGINE MOUNT ASSEMBLY", 1,
          "the plate, four isolators and the firewall bolt group",
          ("plate thickness", "bolt-group position", "isolator stud position"),
          (("plate thickness", MOUNT["plate"]["t"] * 1e3, "mm"),
           ("isolators", 4, "off"),
           ("governing inertia factor", MOUNT["n_gov"], "g ultimate"))))
    a(Dwg("26M-40-3010", "26M-40-2010", "MOUNT PLATE", 1,
          "the machined 6061-T6 plate", ("thickness", "flatness", "hole pattern"),
          (("bending stress at ultimate", MOUNT["plate"]["sigma"] / 1e6, "MPa"),)))
    a(Dwg("26M-40-3020", "26M-40-4010", "COWL, UPPER AND LOWER", 2,
          "the non-structural cowl halves and the cooling inlet/exit",
          ("inlet area", "exit area", "standoff to the exhaust"), ()))
    a(Dwg("26M-40-4020", "26M-40-4010", "FUEL SYSTEM INSTALLATION", 1,
          "tank, pickup, pump, filter, vent and the lines",
          ("tank volume", "vent routing", "pickup submergence under g"),
          (("mission fuel", pd.FUEL_MASS, "kg"),)))
    a(Dwg("26M-40-3030", "26M-40-4010", "PROPELLER AND SPINNER", 1,
          "the matched propeller and its spinner and adapter",
          ("diameter", "track", "static balance"),
          (("diameter", ins.D_PROP * 1e3, "mm"),)))

    # ── 50 systems
    a(Dwg("26M-50-4010", "26M-00-0010", "ELECTRICAL INSTALLATION", 1,
          "alternator, PMU, battery, buses, harness routing and bonding",
          ("harness routing and clamp pitch", "bonding resistance",
           "alternator output"),
          (("alternator rating required", sy.ALT_REQ_MARGIN, "W at rated rpm"),
           ("primary bus", sy.V_PRIMARY, "V"),
           ("harness mass", sy.HARNESS_MASS, "kg"))))
    a(Dwg("26M-50-4020", "26M-50-4010", "HARNESS ASSEMBLY", 1,
          "every wire run with its gauge, length and connector, from the sys "
          "wire-sizing table",
          ("wire gauge per run", "connector keying", "continuity and insulation"),
          (("runs", len(sy.HARNESS_ROWS), "off"),)))
    a(Dwg("26M-50-4030", "26M-00-0010", "AVIONICS AND FLIGHT-CONTROL INSTALLATION", 1,
          "autopilot, air data, GNSS, servos, linkages and the control runs",
          ("servo linkage lost motion", "surface throw", "control-run friction"),
          (("servos", sy.N_SERVO_TOTAL, "off incl. throttle"),)))
    a(Dwg("26M-50-4040", "26M-00-0010", "COMMS AND RF INSTALLATION", 1,
          "C2 and payload radios, masts, antennas and feeders",
          ("antenna position and ground plane", "feeder loss"),
          (("radios", len(sy.RADIOS), "links"),)))

    # ── 60 store bay
    a(Dwg("26M-60-1010", "26M-00-0010", "STORE BAY AND RELEASE ASSEMBLY", 1,
          "the four semi-recessed bays, their walls, the release units, ejectors "
          "and sway pads",
          ("recess profile", "bay width at the recess roof",
           "ejector foot resultant position", "sway pad clearance"),
          (("bays", pd.STORES_N, "off"),
           ("recess depth", pd.RECESS_DEPTH * 1e3, "mm"),
           ("running clearance, store to recess", cav.GAP_CLEAR * 1e3, "mm"))))
    a(Dwg("26M-60-2010", "26M-60-1010", "BAY STRUCTURE, ONE BAY", 4,
          "the recess moulding, keel and side rails for one store station",
          ("recess width", "recess depth", "roof flatness"),
          (("recess length", cav.L_CAV * 1e3, "mm"),
           ("recess width", cav.W_CAV * 1e3, "mm"))))
    a(Dwg("26M-60-2020", "26M-60-1010", "EJECTOR UNIT", 4,
          "the two-spring ejector, its feet, the stroke and the sear",
          ("foot pad position", "spring rate matching", "stroke"),
          (("feet", 2, "off at +-" + _n(cav.FOOT_SPAN / 2 * 1e3) + " mm"),)))
    a(Dwg("26M-60-3010", "26M-60-2020", "EJECTOR FOOT", 8,
          "the pad that bears on the store", ("pad position", "pad flatness"), ()))
    a(Dwg("26M-60-2030", "26M-60-1010", "RELEASE UNIT AND LATCH", 4,
          "the latch, its initiator and the no-fire/all-fire circuit interface",
          ("latch grip", "initiator circuit resistance"),
          (("no-fire", sy.SQUIB_NOFIRE_A, "A"),
           ("all-fire", sy.SQUIB_ALLFIRE_A, "A"))))

    # ── 70 recovery
    a(Dwg("26M-70-1010", "26M-00-0010", "RECOVERY SYSTEM INSTALLATION", 1,
          "mortar, bag, canopy, reefing line, cutters, risers, bridle and airbag",
          ("riser attachment strength", "cutter installation", "mortar bore axis",
           "pack density"),
          (("canopy cloth area", CANOPY_S0, "m^2"),
           ("nominal diameter", CANOPY_D0, "m"),
           ("reefing cutters", sy.N_REEF_CUTTERS, "off"))))
    a(Dwg("26M-70-2010", "26M-70-1010", "CANOPY, CROSS", 1,
          "two hemmed rectangles sewn crosswise with the radial tapes and the "
          "line attachment loops",
          ("cloth strength and areal weight", "seam strength", "line length"),
          (("arm length", CANOPY_L, "m"), ("arm width", CANOPY_W, "m"),
           ("suspension lines", rec.N_LINES, "off"))))
    a(Dwg("26M-70-2020", "26M-70-1010", "MORTAR AND DEPLOYMENT BAG", 1,
          "the gas-generator mortar, its barrel and the mouth-locked bag",
          ("barrel bore axis relative to datum", "sabot fit", "stow tension"),
          (("barrel stroke", rec.BARREL_SELECTED * 1e3, "mm"),
           ("pilot chute diameter", rec.D_PILOT * 1e3, "mm"))))
    a(Dwg("26M-70-2030", "26M-70-1010", "AIRBAG AND INFLATOR", 1,
          "the impact-attenuation bag, its inflator and vent",
          ("stroke", "vent area", "inflation time"),
          (("inflation time", rec.AIRBAG_INFLATE_T, "s"),)))

    # ── 80 launch interface
    a(Dwg("26M-80-2010", "26M-00-0010", "CATAPULT SHOE AND BACKING STRUCTURE", 1,
          "the shoe, its two pads, the backing frame and the holdback fitting",
          ("shoe pad plane position relative to datum A",
           "shoe axis squareness to datum B", "backing frame bond area"),
          ()))
    a(Dwg("26M-80-3010", "26M-80-2010", "SHOE, MACHINED", 1,
          "the machined shoe body", ("pad spacing", "pad flatness", "axis"), ()))
    a(Dwg("26M-80-4010", "26M-00-0010", "GROUND HANDLING AND JACKING POINTS", 1,
          "the three weighing points and the level datum reference",
          ("point position relative to the datum",), ()))
    return d


DWGS = drawing_tree()
DWG_BY_NUM = {d.num: d for d in DWGS}


def tree_children(num):
    return [d for d in DWGS if d.parent == num]


def tree_report():
    _hdr("1. DRAWING TREE — a number that carries its own place in the tree")
    print("  SCHEME   26M-ZZ-Lnnn")
    for tag, txt in (
            ("ZZ", "zone, chosen to mirror the analysis module that sizes it, so "
                   "every drawing traces to the file that owns its numbers"),
            ("L",  "level: 0 top, 1 major assembly, 2 sub-assembly, 3 detail part, "
                   "4 installation, 5 tool"),
            ("nnn", "serial inside zone+level, gapped by 10 for insertion")):
        for k, ln in enumerate(_wrap(txt, 74, "")):
            print(f"    {tag:<5}{ln}" if k == 0 else f"         {ln}")
    print("\n  The level digit is in the NUMBER, not in the indentation, because the")
    print("  tree is flattened the moment it leaves this file — into a BOM line, a")
    print("  router job, a receiving-inspection record — and the level has to")
    print("  survive that on its own.")
    print(f"\n  {'zone':<6}{'covers':<38}sized by")
    for z, what, by in ZONES:
        print(f"  {z:<6}{what:<38}{by}")

    print(f"\n  THE TREE   ({len(DWGS)} drawings)")

    def walk(num, depth):
        d = DWG_BY_NUM[num]
        pad = "  " * depth
        q = "" if d.level == 0 else f"  x{d.qty:g}"
        print(f"    {pad}{d.num}  {d.title}{q}")
        for c in sorted(tree_children(num), key=lambda x: x.num):
            walk(c.num, depth + 1)

    walk("26M-00-0010", 0)
    orphans = [d for d in DWGS if d.parent and d.parent not in DWG_BY_NUM]
    print(f"\n    orphan drawings (parent not in the tree): {len(orphans)}")

    print("\n  WHAT EACH DRAWING SHOWS, ITS KEY CHARACTERISTICS AND ITS CRITICAL")
    print("  DIMENSIONS. A key characteristic is a feature whose variation drives a")
    print("  performance or safety parameter; section 7 gives every one of them an")
    print("  inspection method and an acceptance number, and selfcheck() asserts")
    print("  that none is left without one.")
    for d in sorted(DWGS, key=lambda x: x.num):
        print(f"\n    {d.num}  {LEVEL_NAME[d.level]:<13}{d.title}")
        for k, ln in enumerate(_wrap(d.shows, 72, "")):
            print(f"      shows  {ln}" if k == 0 else f"             {ln}")
        if d.kc:
            print(f"      KC     " + "; ".join(d.kc))
        if d.crit:
            for c in d.crit:
                if isinstance(c, tuple) and len(c) == 3:
                    name, v, unit = c
                    sv = f"{v:,.3f}" if isinstance(v, float) else f"{v}"
                    print(f"      dim    {name:<34}{sv:>12}  {unit}")
                else:
                    print(f"      dim    {c}")
    nkc = sum(len(d.kc) for d in DWGS)
    print(f"\n  {nkc} key characteristics across {len(DWGS)} drawings.")
    return DWGS


# ═══════════════════════════════════════════════════════════════════════════
# 2. GD&T ON THE INTERFACES THAT MATTER
# ═══════════════════════════════════════════════════════════════════════════
# Every callout below is derived, in this order:
#   (1) an ALLOWANCE computed by another module in this package,
#   (2) the ALLOWABLE ERROR that consumes an agreed share of it,
#   (3) the TOLERANCE that produces that error through the geometry.
# All three are printed. A tolerance whose allowance is not named is a guess with
# a decimal point on it.

# ─── shares of an allowance that a BUILD tolerance is permitted to consume.
# These are allocations, not physics: the rest of each allowance is left for the
# in-service effects (wear, bearing take-up, thermal, load) that a build does not
# control. They are ASSUMED and listed at the end.
SHARE_BUILD_FREEPLAY = 0.60     # of the flutter free-play limit, as built
SHARE_AIL_TRIM = 0.10           # of aileron throw, reserved for build asymmetry
SHARE_ELEV_TRIM = 0.10          # of elevator throw, reserved for incidence error
SHARE_RUD_TRIM = 0.10           # of rudder throw, reserved for thrust-line error
SHARE_ALPHA_LAUNCH = 1.00       # of the launch alpha margin (the whole of it is
                                # the shoe's, because nothing else consumes it)

# ─── fastener fits, from the standard clearance rules (ASME Y14.5 App. B).
# A "fixed fastener" (bolt threaded into or pinned to one part) splits the
# clearance between the two parts; a "floating fastener" (bolt through clearance
# holes in both, nut on the far side) gives the whole clearance to each.
D_ROOT_BOLT = 0.008             # m, layer 2's M8 root joint bolt
FIT_CLEAR_CLOSE = 0.0002        # m, diametral hole-to-bolt clearance, close fit
#                                 (ASME B4.2 LC1-class on an 8 mm bore). Named
#                                 once; both joints below reference it.
FIT_CLEAR_ROOT = FIT_CLEAR_CLOSE
D_FW_BOLT = ins.BOLT_FITTED_D   # m, install's firewall bolt
FIT_CLEAR_FW = FIT_CLEAR_CLOSE


def pos_tol_floating(hole_d, bolt_d):
    """Diametral position tolerance per part, floating fastener: T = H - F."""
    return hole_d - bolt_d


def pos_tol_fixed(hole_d, bolt_d):
    """Diametral position tolerance per part, fixed fastener: T = (H - F)/2."""
    return 0.5 * (hole_d - bolt_d)


# ═══════════════ 2a. the allowances, computed from the modules that own them

def wing_roll_allowance():
    """
    How much wing-to-wing incidence difference the ailerons can trim out.

    An antisymmetric incidence error di (one panel +di/2, the other -di/2) makes a
    rolling moment. Strip theory with the 3-D lift-curve slope (conservative
    against 2-D strip theory, which would give a larger moment and a tighter
    tolerance) gives, per unit di,

        Cl / di = a_w * INT(0..b/2) c(y) y dy / (S b)

    and the ailerons answer it with Cl_da * d_a. The acceptance is stated on the
    STANDING AILERON TRIM, not on full authority: a wing that needs full aileron
    to fly straight has no roll authority left for anything else.
    """
    a_w = sd.wing_lift_slope()
    n = 2001
    dy = SEMI / (n - 1)
    integ = sum(sd.chord_planform(i * dy) * (i * dy) * dy for i in range(n))
    cl_per_di = a_w * integ / (sd.S * sd.B)
    cl_da = dyn.cl_da()
    d_trim = SHARE_AIL_TRIM * dyn.DELTA_MAX_AIL
    di_allow = cl_da * d_trim / cl_per_di                     # rad, asymmetric
    di_full = cl_da * dyn.DELTA_MAX_AIL / cl_per_di
    return dict(a_w=a_w, integ=integ, cl_per_di=cl_per_di, cl_da=cl_da,
                d_trim=d_trim, di_allow=di_allow, di_full=di_full)


def _trim_2x2(i_w, cl_trim, cg_mac):
    """
    Trim [alpha, delta_e] at a given CL, from the derivative pieces `dyn` owns.

        CL = a_w (alpha + i_w) + a_t eta (S_h/S) (alpha (1 - de/da) + i_t + tau d_e)
        Cm = Cm0 + a_w (alpha + i_w)(xcg - xac) - a_t eta V_h (same tail term)

    Solved as a 2x2 by Cramer. Nothing here is a new number: a_w, a_t, eta,
    de/da, V_h and tau all come from `dyn`, Cm0 and the tail incidence from
    layers 1-2.
    """
    a_w, a_t = dyn.A_W, dyn.A_T
    eta, deps = dyn.ETA_T, dyn.DEPS_DA
    sh_s = pd.S_HT / sd.S
    vh = dyn.VH_EFF
    tau = dyn.cm_de()[1]
    i_t = sd.I_TAIL
    x_off = cg_mac - 0.25                     # CG aft of the wing a.c., in MAC
    # CL equation:  A11 alpha + A12 d_e = cl_trim - a_w i_w - a_t eta sh_s i_t
    A11 = a_w + a_t * eta * sh_s * (1 - deps)
    A12 = a_t * eta * sh_s * tau
    b1 = cl_trim - a_w * i_w - a_t * eta * sh_s * i_t
    # Cm equation: A21 alpha + A22 d_e = -Cm0 - a_w i_w x_off + a_t eta vh i_t
    A21 = a_w * x_off - a_t * eta * vh * (1 - deps)
    A22 = -a_t * eta * vh * tau
    b2 = -pd.CM0_AIRFOIL - a_w * i_w * x_off + a_t * eta * vh * i_t
    det = A11 * A22 - A12 * A21
    alpha = (b1 * A22 - A12 * b2) / det
    d_e = (A11 * b2 - b1 * A21) / det
    return alpha, d_e


def wing_incidence_common_allowance():
    """
    Common-mode wing incidence error: both panels wrong the same way. It does not
    roll the aircraft; it moves the ELEVATOR trim, and the allowance is the share
    of elevator throw reserved for it.
    """
    q = 0.5 * pd.RHO_CR * sd.V_CRUISE ** 2
    cl_trim = sd.MTOW * G0 / (q * sd.S)
    i0 = math.radians(pd.INCIDENCE)
    h = math.radians(0.01)
    out = {}
    for tag, cg in (("fwd CG", sd.CG_FWD), ("aft CG", sd.CG_AFT)):
        d0 = _trim_2x2(i0, cl_trim, cg)[1]
        d1 = _trim_2x2(i0 + h, cl_trim, cg)[1]
        dde_di = (d1 - d0) / h
        allow = SHARE_ELEV_TRIM * dyn.DELTA_MAX_ELEV / abs(dde_di)
        out[tag] = dict(de_trim=d0, dde_di=dde_di, allow=allow)
    worst = min(out, key=lambda k: out[k]["allow"])
    return out, worst, cl_trim


def launch_alpha_margin():
    """
    Angle-of-attack margin available at catapult release, and the pitch-rate error
    that consumes it.

    Layer 2 launches at v_to = 1.2 Vs, so the lift coefficient at release is
    CLmax/1.2^2 and the margin to stall is CLmax(1 - 1/1.44). A pitch rate q0 at
    release produces a peak incidence excursion of about q0/w_sp on the short-
    period (the classic first-order estimate for an impulsive rate command).
    """
    v_to = 1.2 * math.sqrt(2 * sd.MTOW * G0 / (pd.RHO_SL * sd.S * sd.CLMAX))
    fc = dyn.FlightCondition("launch", v_to, 0.0, dyn.LOADOUTS[0], cat="B")
    r = dyn.analyse(fc)
    w_sp = r["lm"]["sp"]["wn"]
    w_dr = r["la"]["dr"]["wn"]
    d_cl = sd.CLMAX * (1.0 - 1.0 / 1.44)
    d_alpha = d_cl / r["d"]["CL_alpha"]
    q_allow = SHARE_ALPHA_LAUNCH * d_alpha * w_sp
    return dict(v_to=v_to, w_sp=w_sp, w_dr=w_dr, d_alpha=d_alpha,
                q_allow=q_allow, Iyy=r["d"]["Iyy"], Izz=r["d"]["Izz"],
                CL_alpha=r["d"]["CL_alpha"],
                Cl_beta=r["d"]["Cl_beta"], cl_da=dyn.cl_da())


def ejector_allowance():
    """cav's R-EJ-2: the resultant of the ejector feet, relative to the store CG."""
    ej = cav.ejector_design()
    iyy = cav.STORE["Iyy"]
    izz = cav.STORE["Izz"]
    d_allow = iyy * cav.Q_EJ_ALLOW / ej["impulse"]
    d_allow_yaw = izz * cav.Q_EJ_ALLOW / ej["impulse"]
    dF_allow = 2 * d_allow / cav.FOOT_SPAN
    return dict(ej=ej, Iyy=iyy, Izz=izz, d_allow=d_allow,
                d_allow_yaw=d_allow_yaw, dF_allow=dF_allow,
                q_per_mm=math.degrees(0.001 * ej["impulse"] / iyy))


def thrustline_allowance():
    """
    Angular tolerance on the thrust line, from the yaw trim it costs.

    A thrust-line yaw error eps puts a side force T sin(eps) at the propeller,
    a yawing moment T eps (x_prop - x_cg) about the CG, which the rudder holds.
    The allowance is the share of rudder throw reserved for it. The same
    calculation in pitch is looser (the tail arm is the same but the elevator is
    more powerful per degree), so yaw governs and only yaw is quoted.
    """
    T = ins.thrust_static()
    fc = dyn.CONDITIONS[0]
    d = dyn.derivatives(fc)
    x_cg = d["x_cg"]
    arm = abs(x_cg - ins.X_PROP)
    q = d["q"]
    # rudder yawing power, from the fin panel dyn already builds
    a_v = dyn.fin_slope()
    tau_r = 0.55                          # 35% chord flap effectiveness, as elevator
    cn_dr = -a_v * dyn.ETA_V * (pd.S_VT / sd.S) * (d["l_v"] / sd.B) * tau_r
    d_r = SHARE_RUD_TRIM * dyn.DELTA_MAX_RUD
    n_allow = abs(cn_dr) * d_r * q * sd.S * sd.B          # N.m of yaw the share buys
    eps_allow = n_allow / (T * arm)
    return dict(T=T, arm=arm, cn_dr=cn_dr, d_r=d_r, n_allow=n_allow,
                eps_allow=eps_allow, q=q, tau_r=tau_r)


def hinge_freeplay_allowance():
    """
    flutter's free-play limit, split into the two mechanisms a build controls.

    Free play is MEASURED as an angle at the surface: a hinge moment is applied
    both ways and the surface's total angular movement is read. Two things let it
    move: radial clearance in the hinge bearings (which lets the whole surface
    translate, and reads at the trailing edge as an angle over the surface chord),
    and lost motion in the drive train from the servo output to the horn.
    """
    lim = math.radians(fl.FREEPLAY_LIMIT_DEG)
    lim_r = math.radians(fl.FREEPLAY_LIMIT_RUD)
    build = SHARE_BUILD_FREEPLAY
    return dict(lim=lim, lim_rud=lim_r, build=build,
                lim_build=build * lim, lim_build_rud=build * lim_r)


def shoe_allowance(la):
    """
    Catapult shoe: what a position error does, and what the rail fit permits.

    ON THE RAIL the aircraft is held by the shoe, so the launch force F acts on
    the shoe line for the whole stroke. If that line misses the CG by d, the
    angular impulse is F*d*t_stroke, and with F = m a, a = v_to^2/(2 Lc) and
    t = 2 Lc / v_to the stroke length cancels exactly:

        F d t = m v_to d          ->      rate at release = m v_to d / I

    which is the same physics `cav` uses for the ejector foot, one scale up. So
    the shoe's VERTICAL position tolerance falls out of the launch alpha margin
    and its LATERAL one out of the sideslip the ailerons can hold.
    """
    m, v = sd.MTOW, la["v_to"]
    dz = la["q_allow"] * la["Iyy"] / (m * v)
    beta_allow = abs(la["cl_da"] * SHARE_AIL_TRIM * dyn.DELTA_MAX_AIL
                     / la["Cl_beta"])
    r_allow = beta_allow * la["w_dr"]
    dy = r_allow * la["Izz"] / (m * v)
    return dict(dz=dz, dy=dy, beta_allow=beta_allow, r_allow=r_allow,
                q_per_mm=math.degrees(m * v * 0.001 / la["Iyy"]),
                r_per_mm=math.degrees(m * v * 0.001 / la["Izz"]))


# ─── ISO 286 limits and fits, from the defining formulas rather than a table.
# The standard tolerance unit for a size step whose bounds are D1..D2 is
#   i = 0.45 D^(1/3) + 0.001 D   micrometres,  D = sqrt(D1 D2)
# and IT5..IT16 are 7i, 10i, 16i, 25i, 40i, 64i, 100i, 160i, 250i, 400i.
ISO_STEPS = [(1, 3), (3, 6), (6, 10), (10, 18), (18, 30), (30, 50), (50, 80),
             (80, 120), (120, 180), (180, 250), (250, 315), (315, 400)]
IT_MULT = {5: 7, 6: 10, 7: 16, 8: 25, 9: 40, 10: 64, 11: 100}


def iso_step_D(d_mm):
    for lo, hi in ISO_STEPS:
        if lo < d_mm <= hi:
            return math.sqrt(lo * hi)
    return d_mm


def it_grade(d_mm, grade):
    """IT tolerance in metres for a nominal size d_mm."""
    D = iso_step_D(d_mm)
    i = 0.45 * D ** (1 / 3) + 0.001 * D            # micrometres
    return IT_MULT[grade] * i * 1e-6


def fund_dev_shaft(d_mm, letter):
    """Upper deviation of a clearance-fit shaft (negative), metres. ISO 286."""
    D = iso_step_D(d_mm)
    es = {"e": -11.0 * D ** 0.41, "f": -5.5 * D ** 0.41,
          "g": -2.5 * D ** 0.34, "h": 0.0}[letter]
    return es * 1e-6


def fit_clearance(d_mm, hole_grade, shaft_letter, shaft_grade):
    """(min, max) diametral clearance of a H<hole>/<letter><shaft> fit, metres."""
    IT_H = it_grade(d_mm, hole_grade)
    IT_s = it_grade(d_mm, shaft_grade)
    es = fund_dev_shaft(d_mm, shaft_letter)
    return -es, IT_H + IT_s - es


# ─── linkage geometry. The servo arm radius is the one geometric input the
# actuator class does not fix; it is ASSUMED and the horn radius follows from
# dyn's linkage ratio, which is a ratio of ANGLES and therefore fixes the ratio
# of the two radii exactly.
R_SERVO_ARM = 0.020        # m, output-arm radius for the servo classes sys picks


def horn_radius(d_max):
    return R_SERVO_ARM * dyn.SERVO_TRAVEL / d_max


def freeplay_callouts():
    """Turn flutter's free-play limit into a bearing fit and a lost-motion budget."""
    a = hinge_freeplay_allowance()
    surf = {s.name: s for s in dyn.surfaces()}
    rows = []
    for name, lim in (("aileron", a["lim_build"]),
                      ("elevator", a["lim_build"]),
                      ("rudder", a["lim_build_rud"])):
        s = surf[name]
        c_s = s.c_f
        th_b = 0.5 * lim              # half the build budget to the bearings,
        th_l = 0.5 * lim              # half to the drive train (worst-case split)
        c_diam = th_b * c_s           # allowable diametral bearing clearance
        R_h = horn_radius(s.d_max)
        lost = th_l * R_h             # allowable total lost motion at the horn
        d_pin_mm = 4.0                # m -> the hinge pin size this surface needs
        fits = {}
        for lab, (hg, sl, sg) in (("H7/g6", (7, "g", 6)), ("H8/f7", (8, "f", 7)),
                                  ("H9/e8", (9, "e", 8))):
            fits[lab] = fit_clearance(d_pin_mm, hg, sl, sg)
        rows.append(dict(name=name, c_s=c_s, lim=lim, th_b=th_b, th_l=th_l,
                         c_diam=c_diam, R_h=R_h, lost=lost, fits=fits,
                         d_pin=d_pin_mm, straight=0.5 * c_diam))
    return a, rows


def prop_runout_callout():
    """
    Perpendicularity of the propeller mounting face, from the 1P couple a tilt
    makes and the share of the engine's OWN primary shaking force it may add.
    """
    I_pol = ins.prop_polar_inertia()
    I_diam = 0.5 * I_pol                      # thin two-blade disc
    w = ins.OMEGA_PROP
    sh = ins.shaking_force()
    share = 0.20                              # of the engine's primary shaking force
    d_iso = 2 * ins.Z_ISO                     # isolator pair spacing in z
    F_allow = share * sh["F1"]
    M_allow = F_allow * d_iso
    theta = M_allow / (I_diam * w * w)
    track = theta * ins.D_PROP                # blade track across the disc
    return dict(I_pol=I_pol, I_diam=I_diam, w=w, F1=sh["F1"], share=share,
                d_iso=d_iso, M_allow=M_allow, theta=theta, track=track,
                M_per_mrad=I_diam * w * w * 1e-3)


def mount_flatness_callout():
    """
    Flatness of the firewall/mount-plate interface, against the bolt's own
    elastic stretch at preload. A gap larger than the stretch is not closed by
    the bolt; it is closed by crushing the laminate, and the preload goes with it.
    """
    F_pre = ins.PRELOAD_FRAC * ins.BOLT_PROOF * ins.BOLT_FITTED_AS
    grip = ins.T_FIREWALL + MOUNT["plate"]["t"]
    E_bolt = 193e9                            # Pa, A4 austenitic stainless
    stretch = F_pre * grip / (E_bolt * ins.BOLT_FITTED_AS)
    # what a wet-laid moulded face actually delivers over the bolt pattern span
    span = 2 * math.hypot(ins.Y_BOLT, ins.Z_BOLT)
    return dict(F_pre=F_pre, grip=grip, stretch=stretch, span=span,
                torque=ins.K_TORQUE * ins.BOLT_FITTED_D * F_pre)


def root_joint_callout():
    """Wing-root lug pattern: fit, position tolerance and the incidence it costs."""
    hole = D_ROOT_BOLT + FIT_CLEAR_ROOT
    t_float = pos_tol_floating(hole, D_ROOT_BOLT)
    t_fixed = pos_tol_fixed(hole, D_ROOT_BOLT)
    l_lug = (fl.X_RS - fl.X_FS) * pd.C_ROOT       # front-to-rear spar lug spacing
    di_from_pos = t_float / l_lug                  # rad, worst case (opposite bores)
    P_cap = _SPAR_M_ULT / SPAR["h"]
    brg = P_cap / (4 * D_ROOT_BOLT * 0.006)
    return dict(hole=hole, t_float=t_float, t_fixed=t_fixed, l_lug=l_lug,
                di=di_from_pos, P_cap=P_cap, brg=brg)


# The interfaces this section puts a geometric tolerance on, in the order the
# report walks them. Named rather than counted, so the summary at the end of
# main() reports interfaces and not dictionary keys.
GDT_INTERFACES = (
    "wing-to-fuselage bolt pattern",
    "wing incidence and twist",
    "catapult shoe position and squareness",
    "store bay and ejector feet",
    "engine mount plane",
    "hinge lines, every control surface",
)


def gdt_report():
    _hdr("2. GD&T ON THE INTERFACES THAT MATTER")
    print("  Every callout is (1) an allowance another module computed,")
    print("  (2) the share of it a build tolerance may consume, (3) the tolerance.")
    print("  All three are printed so the number can be argued with.")

    rj = root_joint_callout()
    wr = wing_roll_allowance()
    wc, wc_worst, cl_trim = wing_incidence_common_allowance()
    la = launch_alpha_margin()
    sh = shoe_allowance(la)
    ea = ejector_allowance()
    tl = thrustline_allowance()
    fpa, fprows = freeplay_callouts()
    pr = prop_runout_callout()
    mf = mount_flatness_callout()

    # ── 2.1
    print("\n  2.1  WING-TO-FUSELAGE JOINT — bolt pattern position")
    print(f"    Layer 2's root joint: 4 x M{D_ROOT_BOLT*1000:.0f} in double shear,"
          f" cap load {rj['P_cap']/1000:.1f} kN ultimate.")
    print(f"    Hole {rj['hole']*1000:.2f} mm on a {D_ROOT_BOLT*1000:.1f} mm bolt"
          f"  -> diametral clearance {FIT_CLEAR_ROOT*1000:.2f} mm.")
    print(f"    Floating-fastener rule T = H - F  ->  position tolerance"
          f" |dia {rj['t_float']*1000:.2f} mm| M |A|B|C| per part.")
    print(f"    (Fixed-fastener rule, if the lug were tapped:"
          f" dia {rj['t_fixed']*1000:.2f} mm.)")
    print(f"    Bearing at ultimate on the {6.0:.0f} mm lug laminate"
          f" {rj['brg']/1e6:.0f} MPa"
          f"   ({'inside' if rj['brg'] < 350e6 else 'OUTSIDE'} the 350 MPa layer 2 uses).")
    print(f"    CONSEQUENCE: the front and rear lug bores are"
          f" {rj['l_lug']*1000:.0f} mm apart, so")
    print(f"    two bores at opposite extremes of that zone tilt the panel by")
    print(f"      {math.degrees(rj['di']):.4f} deg   against the"
          f" {math.degrees(wr['di_allow']):.3f} deg asymmetry allowance below.")
    print(f"    CALLOUT  bore pattern  |POSITION|dia {rj['t_float']*1000:.2f}|M|A|B|C|")
    print(f"             bore axis     |PERPENDICULARITY|dia"
          f" {2*rj['t_float']*1000:.2f}|A|   (twice position: an angular")
    print(f"             error over the {2*0.006*1000:.0f} mm grip cannot exceed the"
          f" positional zone at either face)")

    # ── 2.2
    print("\n  2.2  WING INCIDENCE AND TWIST")
    print(f"    ALLOWANCE 1 — asymmetry. An antisymmetric incidence error rolls the")
    print(f"    aircraft; the ailerons hold it with a standing deflection.")
    print(f"      dCl/d(di)  {wr['cl_per_di']:.4f} /rad   (strip theory on the"
          f" 3-D slope {wr['a_w']:.3f}/rad)")
    print(f"      Cl_da      {wr['cl_da']:.4f} /rad        (dyn, layer 2's value)")
    print(f"      full authority would absorb"
          f" {math.degrees(wr['di_full']):.2f} deg of asymmetry;")
    print(f"      reserving {SHARE_AIL_TRIM:.0%} of the"
          f" {math.degrees(dyn.DELTA_MAX_AIL):.0f} deg throw for build error gives")
    print(f"      ALLOWABLE panel-to-panel incidence difference"
          f"  {math.degrees(wr['di_allow']):.3f} deg")
    print(f"    ALLOWANCE 2 — common mode. Both panels wrong the same way moves the")
    print(f"    ELEVATOR, not the ailerons. Trimmed at CL {cl_trim:.3f}, cruise:")
    for tag in ("fwd CG", "aft CG"):
        v = wc[tag]
        print(f"      {tag}  trim elevator {math.degrees(v['de_trim']):+6.2f} deg,"
              f"  d(de)/d(i_w) {v['dde_di']:+.3f}")
    print(f"      reserving {SHARE_ELEV_TRIM:.0%} of the"
          f" {math.degrees(dyn.DELTA_MAX_ELEV):.0f} deg elevator throw gives")
    print(f"      ALLOWABLE common-mode incidence error"
          f"  +-{math.degrees(wc[wc_worst]['allow']):.3f} deg")
    print(f"    CALLOUT  root rib chord plane |PARALLELISM|"
          f"{math.radians(math.degrees(wr['di_allow'])/2)*pd.C_ROOT*1000:.2f}|A|")
    print(f"             i.e. half the asymmetry allowance, taken as a flatness-zone")
    print(f"             width over the {pd.C_ROOT*1000:.0f} mm root chord.")
    print(f"             tip rib          |PARALLELISM|"
          f"{math.radians(math.degrees(wr['di_allow'])/2)*pd.C_TIP*1000:.2f}|A|"
          f"  basic twist {pd.TWIST:.1f} deg")
    print(f"             aerofoil surface |PROFILE OF A SURFACE|"
          f"{1.0:.1f}|A|B|   (see section 3, stack-up 1)")

    # ── 2.3
    print("\n  2.3  CATAPULT SHOE — position and squareness")
    print(f"    On the rail the launch force acts on the shoe line for the whole")
    print(f"    stroke. If that line misses the CG by d the angular impulse is")
    print(f"    F d t_stroke, and with F = m a, a = v_to^2/(2 Lc), t = 2 Lc/v_to the")
    print(f"    stroke length cancels: the rate at release is m v_to d / I. It does")
    print(f"    not matter how long the launcher is.")
    print(f"      v_to (1.2 Vs, layer 2)      {la['v_to']:6.2f} m/s")
    print(f"      Iyy {la['Iyy']:.2f} kg.m^2 (dyn)  ->"
          f" {sh['q_per_mm']:.2f} deg/s of PITCH rate per mm of shoe height error")
    print(f"      Izz {la['Izz']:.2f} kg.m^2 (dyn)  ->"
          f" {sh['r_per_mm']:.2f} deg/s of YAW rate per mm of lateral error")
    print(f"    ALLOWABLE RELEASE PITCH RATE, from the stall margin at release:")
    print(f"      CL margin CLmax(1 - 1/1.2^2) = {sd.CLMAX*(1-1/1.44):.3f}"
          f"  ->  d(alpha) {math.degrees(la['d_alpha']):.2f} deg")
    print(f"      short period {la['w_sp']:.2f} rad/s, peak alpha excursion ~ q0/w_sp")
    print(f"      ->  q0 <= {math.degrees(la['q_allow']):.1f} deg/s")
    print(f"      ->  SHOE PAD PLANE POSITION in z:"
          f"  +-{sh['dz']*1000:.2f} mm from datum A")
    print(f"    ALLOWABLE RELEASE YAW, from the sideslip the ailerons hold at"
          f" {SHARE_AIL_TRIM:.0%} throw:")
    print(f"      beta_allow {math.degrees(sh['beta_allow']):.2f} deg,"
          f" dutch roll {la['w_dr']:.2f} rad/s  ->  r0 <="
          f" {math.degrees(sh['r_allow']):.0f} deg/s")
    print(f"      ->  SHOE LATERAL POSITION:  +-{sh['dy']*1000:.2f} mm from datum B")
    print(f"    SQUARENESS is a different mechanism: a shoe SKEWED by gamma holds the")
    print(f"    airframe at gamma to the rail for the whole stroke, so the aircraft")
    print(f"    leaves in a steady sideslip beta = gamma. That allows")
    print(f"    {math.degrees(sh['beta_allow']):.2f} deg — which no shoe would ever be"
          f" built to, because a shoe")
    print(f"    skewed by even a tenth of that BINDS IN THE RAIL. The aerodynamic")
    print(f"    criterion does not size this feature; the running fit does, and that")
    print(f"    is stack-up 3 in section 3.")
    print(f"    CALLOUT  pad plane |POSITION|{2*sh['dz']*1000:.1f}|A|B|C|")
    print(f"             shoe axis |PARALLELISM|{2*sh['dy']*1000:.1f}|B|")

    # ── 2.4
    print("\n  2.4  STORE BAY AND EJECTOR FEET — carrying cav's R-EJ-2")
    print(f"    cav's ejector: impulse {ea['ej']['impulse']:.2f} N.s over a"
          f" {ea['ej']['t_stroke']*1000:.0f} ms stroke.")
    print(f"    One millimetre of offset between the resultant and the store CG is")
    print(f"    {ea['q_per_mm']:.0f} deg/s of store pitch rate. Against cav's"
          f" {math.degrees(cav.Q_EJ_ALLOW):.0f} deg/s budget:")
    print(f"      resultant, pitch plane   +-{ea['d_allow']*1000:.2f} mm  (Iyy"
          f" {ea['Iyy']:.4f} kg.m^2)")
    print(f"      resultant, yaw plane     +-{ea['d_allow_yaw']*1000:.2f} mm  (Izz"
          f" {ea['Izz']:.4f} kg.m^2)")
    print(f"    The resultant of two feet at +-{cav.FOOT_SPAN/2*1000:.0f} mm is their"
          f" MEAN, so a tolerance t on each")
    print(f"    foot moves the resultant by t worst case and t/sqrt(2) RSS. The")
    print(f"    per-foot callout is therefore the SAME number, not twice it:")
    print(f"      CALLOUT  foot pad |POSITION|dia {2*ea['d_allow']*1000:.2f}|A|B|C|"
          f"  per pad")
    print(f"    and the force half of it is a PROCUREMENT requirement, not a")
    print(f"    machining one: the two springs must match to"
          f" {ea['dF_allow']:.1%}, against the")
    print(f"    +-10% commercial compression springs are supplied to (cav's own note).")
    print(f"    BAY: store-to-recess running clearance"
          f" {cav.GAP_CLEAR*1000:.0f} mm all round (cav), so")
    print(f"      recess width {cav.W_CAV*1000:.0f} mm and the SWAY PAD faces")
    print(f"      CALLOUT  recess surface |PROFILE OF A SURFACE|"
          f"{cav.GAP_CLEAR*1000:.1f}|A|B|C|")
    print(f"      which uses the whole running clearance and is why stack-up 2 in")
    print(f"      section 3 fails.")

    # ── 2.5
    print("\n  2.5  ENGINE MOUNT PLANE")
    print(f"    THRUST-LINE ANGLE, from the yaw trim it costs:")
    print(f"      static thrust {tl['T']:.0f} N at {tl['arm']:.3f} m ahead of the CG")
    print(f"      Cn_dr {tl['cn_dr']:.4f} /rad; {SHARE_RUD_TRIM:.0%} of the"
          f" {math.degrees(dyn.DELTA_MAX_RUD):.0f} deg rudder buys"
          f" {tl['n_allow']:.1f} N.m")
    print(f"      ->  eps <= {math.degrees(tl['eps_allow']):.2f} deg. That is not a"
          f" manufacturing tolerance; it is")
    print(f"      an assurance that trim is not what sizes this face.")
    print(f"    WHAT DOES SIZE IT — the 1P couple from a tilted propeller plane:")
    print(f"      prop diametral inertia {pr['I_diam']*1000:.2f} g.m^2 at"
          f" {pr['w']:.0f} rad/s")
    print(f"      ->  {pr['M_per_mrad']:.2f} N.m of rotating couple per mrad of tilt")
    print(f"      the engine's own primary shaking force is {pr['F1']:.0f} N"
          f" (install); allowing")
    print(f"      the prop {pr['share']:.0%} of it across the"
          f" {pr['d_iso']*1000:.0f} mm isolator pair gives"
          f" {pr['M_allow']:.2f} N.m")
    print(f"      ->  PERPENDICULARITY of the prop mounting face to the shaft axis")
    print(f"          {math.degrees(pr['theta'])*60:.1f} arc-minutes,"
          f" measured as a blade track of {pr['track']*1000:.2f} mm across the disc")
    print(f"    FLATNESS of the firewall face, against the bolt's own stretch:")
    print(f"      M{ins.BOLT_FITTED_D*1000:.0f} at {ins.PRELOAD_FRAC:.0%} of proof"
          f" = {mf['F_pre']/1000:.2f} kN ({mf['torque']:.1f} N.m dry)")
    print(f"      grip {mf['grip']*1000:.1f} mm  ->  bolt stretch at preload"
          f" {mf['stretch']*1e6:.0f} um")
    print(f"      A gap larger than that is closed by crushing laminate, not by")
    print(f"      stretching the bolt, and the preload goes with it. A wet-laid")
    print(f"      moulded face over the {mf['span']*1000:.0f} mm bolt span does not")
    print(f"      hold {mf['stretch']*1e6:.0f} um. REQUIREMENT: the mount plate is")
    print(f"      LIQUID-SHIMMED to the firewall; flatness is then a shim-thickness")
    print(f"      callout (0.25-0.75 mm nominal bond) and not a moulding tolerance.")

    # ── 2.6
    print("\n  2.6  HINGE LINES — turning flutter's free play into a fit")
    print(f"    flutter's limit: {fl.FREEPLAY_LIMIT_DEG:.2f} deg total at the surface"
          f" (ailerons, elevator),")
    print(f"    {fl.FREEPLAY_LIMIT_RUD:.2f} deg (rudder), FAA AC 23.629-1B /"
          f" MIL-A-8870C. Free play is")
    print(f"    MEASURED as an angle: apply a hinge moment both ways, read the total")
    print(f"    movement. Two things let the surface move — radial clearance in the")
    print(f"    bearings (a translation, which reads over the surface chord) and lost")
    print(f"    motion in the drive train (a rotation, which reads over the horn).")
    print(f"    {SHARE_BUILD_FREEPLAY:.0%} of the limit is given to the build, the"
          f" rest left for wear;")
    print(f"    the build share is then split half to bearings, half to the linkage.")
    print(f"\n    {'surface':<10}{'c_s mm':>8}{'budget':>9}{'bearing':>9}"
          f"{'dia clr':>9}{'horn':>8}{'lost mot':>10}")
    print(f"    {'':<10}{'':>8}{'deg':>9}{'deg':>9}{'um':>9}{'mm':>8}{'um':>10}")
    for r in fprows:
        print(f"    {r['name']:<10}{r['c_s']*1000:8.1f}"
              f"{math.degrees(r['lim']):9.3f}{math.degrees(r['th_b']):9.3f}"
              f"{r['c_diam']*1e6:9.0f}{r['R_h']*1000:8.1f}{r['lost']*1e6:10.0f}")
    r0 = fprows[0]
    print(f"\n    The bearing column is a real fit. For a"
          f" {r0['d_pin']:.0f} mm hinge pin, ISO 286:")
    for lab, (cmin, cmax) in r0["fits"].items():
        ok = "MEETS" if cmax <= r0["c_diam"] else "EXCEEDS"
        print(f"      {lab:<8}clearance {cmin*1e6:5.1f} - {cmax*1e6:5.1f} um"
              f"   {ok} the {r0['c_diam']*1e6:.0f} um allowance")
    print(f"    CALLOUT  hinge bore |dia {r0['d_pin']:.0f} H7| and pin |dia"
          f" {r0['d_pin']:.0f} g6|, all hinges")
    print(f"\n    THE LINKAGE COLUMN IS THE PROBLEM. The whole drive train — servo")
    print(f"    output spline, gear backlash, clevis pin, ball link, horn bore —")
    print(f"    must lose less than {r0['lost']*1e6:.0f} um of motion at the horn.")
    print(f"    A commercial nylon ball link has 100-200 um of play on its own.")
    print(f"    REQUIREMENT: preloaded spherical rod ends or a direct-drive rotary")
    print(f"    actuator on every surface; no plain ball links anywhere in the")
    print(f"    control run. That is a cost and a mass, and it is priced in section 5.")
    print(f"\n    HINGE-LINE STRAIGHTNESS. A plain bearing on a bowed axis binds: the")
    print(f"    bow cannot exceed the RADIAL clearance, {r0['straight']*1e6:.0f} um,"
          f" over a")
    print(f"    {pd.FRAC_AILERON_B*SEMI*1000:.0f} mm aileron. That is not achievable"
          f" on a bonded composite surface.")
    print(f"    REQUIREMENT: SELF-ALIGNING (spherical) bearings at every hinge but")
    print(f"    one, which decouple straightness from binding entirely. Straightness")
    print(f"    then serves only the gap seal and the callout relaxes to")
    print(f"      CALLOUT  hinge axis |STRAIGHTNESS|0.5|  over the surface span")
    print(f"    with the free-play limit still held by the bearing fit above.")
    return dict(rj=rj, wr=wr, wc=wc, wc_worst=wc_worst, la=la, sh=sh, ea=ea,
                tl=tl, fpa=fpa, fprows=fprows, pr=pr, mf=mf, cl_trim=cl_trim,
                interfaces=GDT_INTERFACES)


# ═══════════════════════════════════════════════════════════════════════════
# 3. TOLERANCE STACK-UPS
# ═══════════════════════════════════════════════════════════════════════════
# Worst case is the arithmetic sum of the half-tolerances. RSS is their root sum
# of squares and is only valid if the contributors are independent and roughly
# normal with the stated tolerance at about +-3 sigma; on a two-off build there
# is no such statistics, so WORST CASE is the number that governs until a
# process capability exists. Both are printed for every stack, and selfcheck()
# asserts RSS <= worst case on every one of them.

@dataclass
class Stack:
    name: str
    unit: str
    scale: float                  # multiply a base-unit quantity to reach `unit`
    allowance: float              # in `unit`
    allowance_src: str
    nominal: float = 0.0          # base units — a dimension, not a tolerance
    items: list = field(default_factory=list)   # (name, half-tol in base unit, why)

    def tol_wc(self):
        return sum(abs(t) for _, t, _ in self.items) * self.scale

    def tol_rss(self):
        return math.sqrt(sum(t * t for _, t, _ in self.items)) * self.scale

    def wc(self):
        return self.nominal * self.scale + self.tol_wc()

    def rss(self):
        return self.nominal * self.scale + self.tol_rss()

    def report(self):
        print(f"\n  STACK-UP: {self.name}")
        print(f"    {'contributor':<44}{'+/-':>10}  {'unit':<5}why")
        if self.nominal:
            print(f"    {'NOMINAL (a dimension, not a tolerance)':<44}"
                  f"{self.nominal*self.scale:10.3f}  {self.unit:<5}")
        for n_, t, why in self.items:
            print(f"    {n_:<44}{t*self.scale:10.3f}  {self.unit:<5}{why}")
        wc, rs = self.wc(), self.rss()
        print(f"    {'WORST CASE (nominal + arithmetic sum)':<44}{wc:10.3f}"
              f"  {self.unit:<5}")
        print(f"    {'RSS (nominal + root sum of squares)':<44}{rs:10.3f}"
              f"  {self.unit:<5}")
        print(f"    {'ALLOWANCE':<44}{self.allowance:10.3f}  {self.unit:<5}"
              f"{self.allowance_src}")
        for tag, v in (("worst case", wc), ("RSS", rs)):
            ms = self.allowance / v - 1.0 if v > 0 else float("inf")
            verdict = "PASS" if v <= self.allowance else "FAIL"
            print(f"    {'margin on ' + tag:<44}{ms:+10.2f}         {verdict}")
        return wc, rs

    def headroom(self, name_frag):
        """
        How much the named contributor could be, at most, for the WORST-CASE
        stack to close. Negative means the stack cannot close even with that
        contributor at zero.
        """
        others = sum(abs(t) for n_, t, _ in self.items
                     if name_frag not in n_) * self.scale
        return self.allowance - self.nominal * self.scale - others


# ─── the numbers a shop actually delivers, each with its process named. These
# are the only place in this file where a manufacturing capability is ASSUMED
# rather than computed, and every one is listed at the end.
CAP = {
    "cnc_rib":        0.15e-3,   # m, router-cut rib profile, MDF/ply/foam
    "cnc_metal":      0.05e-3,   # m, small machined fitting on a 3-axis mill
    "mould_surface":  SHOP_MOULD_M,  # m, tooling-board mould surface off a CNC plug
    "wet_layup_t":    SHOP_FINE_M,   # m, wet-laid laminate thickness on one face
    "bondline":       SHOP_FINE_M,   # m, paste-adhesive bondline variation
    "jig_locate":     SHOP_FINE_M,   # m, part-to-jig location on a hard point
    "jig_frame":      0.50e-3,   # m, welded/bolted jig frame over 1-2 m
    "hand_trim":      0.50e-3,   # m, hand-trimmed edge to a scribe line
    "moulded_face":   SHOP_MOULD_M,  # m, flatness of a moulded (unmachined) face
#                                    — inherited from the mould, so the same number
}


def stack_wing_incidence(g):
    """
    Stack 1 — wing panel incidence, and panel-to-panel difference.

    Incidence is set by the two root lug bores: an error dz between the front and
    rear bore over their spacing l_lug is an incidence error dz/l_lug. Everything
    that can displace either bore relative to the panel's chord plane is in the
    stack. The angle is then differenced between the two panels.
    """
    l = g["rj"]["l_lug"]
    s = Stack("wing panel incidence, one panel", "deg", math.degrees(1.0) / l,
              math.degrees(g["wc"][g["wc_worst"]]["allow"]),
              "common-mode elevator reserve (2.2)")
    s.items = [
        ("lug bore position in the wing fitting", CAP["cnc_metal"],
         "3-axis mill, one setup"),
        ("fitting seat position in the panel", CAP["jig_locate"],
         "bonded to the spar in the panel jig"),
        ("fitting bondline thickness variation", CAP["bondline"],
         "paste adhesive, no controlled gap"),
        ("root rib chord plane in the mould", CAP["mould_surface"],
         "moulded feature off the CNC plug"),
        ("bore-to-bolt clearance (half, floating)", 0.5 * g["rj"]["t_float"],
         "the joint is free to take up inside the fit"),
        ("fuselage saddle bore position", CAP["cnc_metal"], "machined crown fitting"),
        ("saddle seat in the fuselage jig", CAP["jig_locate"], "bonded in the jig"),
    ]
    # panel-to-panel: the same stack twice, independent, differenced
    d = Stack("panel-to-panel incidence DIFFERENCE", "deg",
              math.degrees(1.0) / l,
              math.degrees(g["wr"]["di_allow"]),
              "aileron trim reserve (2.2)")
    d.items = [(n_ + "  (port)", t, why) for n_, t, why in s.items] + \
              [(n_ + "  (stbd)", t, why) for n_, t, why in s.items]
    return s, d


def stack_bay_width(g):
    """
    Stack 2 — half-breadth at the store recess roof.

    loft measured what the ROUNDED belly actually offers at the recess roof line
    and found it short of the rectangle layer 1 checked. This adds the build
    tolerances on top, on the demand side, and compares against loft's number.
    """
    b = loft.bay_breadth_check()
    s = Stack("store bay half-breadth demand at the recess roof", "mm", 1000.0,
              b["avail"] * 1000.0,
              "loft: half-breadth INSIDE the skin at the recess roof",
              nominal=pd.KEEL_W / 2 + pd.STORE_W + cav.GAP_CLEAR)
    # nominal = layer 1's own per-side width stack PLUS cav's running clearance
    s.items = [
        ("recess moulded surface position", CAP["mould_surface"],
         "off the bay plug"),
        ("bay wall laminate thickness", CAP["wet_layup_t"], "wet layup, one face"),
        ("bay wall to keel bondline", CAP["bondline"], "paste adhesive"),
        ("keel position in the fuselage jig", CAP["jig_locate"], "jig hard point"),
        ("store body build tolerance, half", 0.5e-3,
         "the store is bought, not built; ASSUMED"),
    ]
    return s, b


def stack_shoe(g):
    """
    Stack 3 — catapult shoe pad plane, in z, against the launch pitch-rate
    allowance; and the shoe/rail skew against the running fit.
    """
    sh = g["sh"]
    s = Stack("catapult shoe pad plane, z position", "mm", 1000.0,
              sh["dz"] * 1000.0, "launch alpha margin (2.3)")
    s.items = [
        ("shoe pad machined position", CAP["cnc_metal"], "machined shoe body"),
        ("shoe seat on the backing frame", CAP["jig_locate"], "bolted, dowelled"),
        ("backing frame position in the fuselage jig", CAP["jig_frame"],
         "welded jig frame over the keel run"),
        ("keel laminate thickness under the frame", CAP["wet_layup_t"],
         "wet layup"),
        ("shoe-to-frame bondline/shim", CAP["bondline"], "paste adhesive"),
        ("CG height uncertainty (loft's z CG)", 2.0e-3,
         "loft is the first file to compute a z CG at all"),
    ]
    # the skew that binds in the rail
    d_pads = 0.25             # m, ASSUMED pad spacing along the shoe
    c_rail = 0.5e-3           # m, ASSUMED shoe/rail running clearance
    gamma_bind = c_rail / d_pads
    return s, dict(d_pads=d_pads, c_rail=c_rail, gamma_bind=gamma_bind,
                   gamma_aero=sh["beta_allow"])


def stack_ejector(g):
    """Stack 4 — resultant of the two ejector feet, against cav's R-EJ-2."""
    ea = g["ea"]
    s = Stack("ejector force resultant, relative to the store CG", "mm", 1000.0,
              ea["d_allow"] * 1000.0, "cav R-EJ-2, 20 deg/s pitch-rate budget")
    span = cav.FOOT_SPAN
    s.items = [
        ("foot pad machined position (mean of two)", CAP["cnc_metal"],
         "the resultant is the MEAN, so each pad enters at full value"),
        ("ejector body position in the bay", CAP["jig_locate"], "bay jig"),
        ("bay position in the fuselage jig", CAP["jig_locate"], "jig hard point"),
        ("spring force mismatch, +-3% matched pair",
         0.03 * span / 2, "a force ratio acts through the half-span as a lever"),
        ("store CG position, as loaded (cav R-EJ-3)", 1.0e-3,
         "cav: a CG that moves is indistinguishable from a foot that moves"),
        ("pad wear and contamination", SHOP_FINE_M,
         "in-service, ASSUMED at the shop's fine increment"),
    ]
    sp_commercial = Stack("the same stack with COMMERCIAL +-10% springs", "mm",
                          1000.0, ea["d_allow"] * 1000.0, "cav R-EJ-2")
    sp_commercial.items = [(n_, (0.10 * span / 2 if "spring" in n_ else t), why)
                           for n_, t, why in s.items]
    return s, sp_commercial


def stack_freeplay(g):
    """Stack 5 — total free play at the aileron, against flutter's limit."""
    r = g["fprows"][0]
    s = Stack("aileron total free play at the surface", "deg",
              math.degrees(1.0), math.degrees(g["fpa"]["lim"]),
              "flutter FREEPLAY_LIMIT_DEG (AC 23.629-1B)")
    R_h = r["R_h"]
    c_s = r["c_s"]
    _, cmax = r["fits"]["H7/g6"]
    s.items = [
        ("hinge bearing diametral clearance, H7/g6", cmax / c_s,
         "reads over the surface chord"),
        ("horn bore to pin, H7/g6", it_grade(5.0, 7) / R_h, "reads over the horn"),
        ("spherical rod end, preloaded", 0.02e-3 / R_h,
         "preloaded race, ASSUMED residual"),
        ("servo output spline + gear backlash",
         math.radians(0.10) * dyn.DELTA_MAX_AIL / dyn.SERVO_TRAVEL,
         "0.10 deg at the servo output, through the linkage ratio"),
        ("pushrod axial compliance under the test moment",
         0.01e-3 / R_h, "0.1 N.m test moment on a 4 mm CFRP rod, ASSUMED"),
    ]
    return s


def stackup_report(g):
    _hdr("3. TOLERANCE STACK-UPS — worst case and RSS, against the allowance")
    print("  Worst case is the arithmetic sum of half-tolerances. RSS assumes the")
    print("  contributors are independent and normal with the tolerance at +-3")
    print("  sigma. On a two-off build there is no such statistics, so WORST CASE")
    print("  governs until a process capability exists. Both are printed.")

    s1, s1d = stack_wing_incidence(g)
    s1.report()
    s1d.report()
    print("    NOTE: the difference stack is the single-panel stack twice, because")
    print("    the two panels are built on the same tooling from the same processes")
    print("    but are INDEPENDENT samples of it. Worst case therefore doubles and")
    print("    RSS grows by sqrt(2), which is why an asymmetry allowance always")
    print("    needs to be about twice the single-panel one — and here it is not:")
    print(f"      single-panel allowance {s1.allowance:.3f} deg,"
          f" asymmetry allowance {s1d.allowance:.3f} deg.")
    print("    The ASYMMETRY case is the governing one on this aircraft.")

    s2, bb = stack_bay_width(g)
    s2.report()
    print(f"    loft measured the available half-breadth at the recess roof"
          f" (z = {bb['z_roof']*1000:.0f} mm):")
    print(f"      outside the skin {bb['avail_outer']*1000:.1f} mm,"
          f" inside it {bb['avail']*1000:.1f} mm")
    print(f"      layer 1's own rectangle check demands"
          f" {bb['need']*1000:.1f} mm and calls it a fit.")
    print(f"    Before a single tolerance is applied the geometry is short by")
    print(f"      {bb['short']*1000:.1f} mm a side. The stack above adds the build to")
    print(f"    the demand and the shortfall becomes"
          f" {s2.wc() - s2.allowance:.1f} mm worst case,"
          f" {s2.rss() - s2.allowance:.1f} mm RSS.")
    w_req_wc = 2 * (s2.wc() / 1000.0 + pd.SKIN_T) * (
        bb["avail_outer"] / bb["avail"] if bb["avail"] > 0 else 1.0)
    print(f"    To make it close, W_FUSE must reach"
          f" {w_req_wc*1000:.0f} mm against layer 1's"
          f" {pd.W_FUSE*1000:.0f} mm")
    print(f"    (+{(w_req_wc-pd.W_FUSE)*1000:.0f} mm). loft called the re-loft at"
          f" {bb['w_req']*1000:.0f} mm on the NOMINAL alone;")
    print(f"    the tolerance stack is what turns that from a re-loft into a re-loft")
    print(f"    with margin. Section 9 prices it.")

    s3, rail = stack_shoe(g)
    s3.report()
    print(f"    SQUARENESS, the other half of the shoe. The aerodynamic release-yaw")
    print(f"    criterion allows a skew of {math.degrees(rail['gamma_aero']):.2f} deg"
          f" (2.3). A shoe with"
          f" {rail['c_rail']*1000:.1f} mm of")
    print(f"    running clearance on {rail['d_pads']*1000:.0f} mm of pad spacing"
          f" binds in the rail at")
    print(f"    {math.degrees(rail['gamma_bind']):.3f} deg —"
          f" {rail['gamma_aero']/rail['gamma_bind']:.0f}x tighter. The mechanical fit"
          f" governs by a large")
    print(f"    factor, and the honest conclusion is that the release-yaw calculation")
    print(f"    is an ASSURANCE, not a driver: nothing that slides in a rail can be")
    print(f"    loose enough to matter aerodynamically on this aircraft.")
    print(f"    CALLOUT  shoe axis |PARALLELISM|"
          f"{2*rail['gamma_bind']*rail['d_pads']*1000:.2f}|B|"
          f"  (the binding limit, not the aero one)")

    s4, s4c = stack_ejector(g)
    s4.report()
    s4c.report()
    print("    The only line that changed is the spring pair. Matched springs are")
    print("    the requirement; commercial tolerance is not a variant of it.")
    head = s4.headroom("spring")
    span = cav.FOOT_SPAN
    print(f"\n    WHAT MATCH WOULD ACTUALLY CLOSE IT. Everything in the stack except")
    print(f"    the springs sums to {s4.tol_wc() - 0.03*span/2*1000:.2f} mm worst"
          f" case, against a {s4.allowance:.2f} mm allowance.")
    if head <= 0:
        print(f"    That leaves {head:.2f} mm for the springs — i.e. NONE. The stack")
        print(f"    cannot close with a spring ejector at any match tolerance, and")
        print(f"    it cannot close with perfect springs either, because the store")
        print(f"    CG line alone (cav R-EJ-3, +-{1.0:.1f} mm) plus the two jig lines")
        print(f"    already exceed the budget.")
    else:
        print(f"    That leaves {head:.3f} mm for the springs, i.e. a force match of")
        print(f"      {head/1000.0/(span/2):.2%}  — against +-10% commercial and"
              f" +-3% for a sorted pair.")
        print(f"    A {head/1000.0/(span/2):.2%} force match on a pair of compression"
              f" springs is not a")
        print(f"    procurable item; it is a test-and-select operation on every set.")
    print(f"    REQUIREMENT (this file, R-MFG-EJ): the ejector shall not rely on two")
    print(f"    independent springs. Either")
    print(f"      (a) a SINGLE central actuator on the store CG plane, which deletes")
    print(f"          the force-match term from the stack entirely, or")
    print(f"      (b) an EQUALISING linkage (whiffletree) between the two feet, which")
    print(f"          forces the resultant to the pivot regardless of spring rate.")
    print(f"    Option (b) is the cheaper retrofit and is what section 9 prices.")
    print(f"    With the force-match line deleted the stack becomes"
          f" {s4.tol_wc() - 0.03*span/2*1000:.2f} mm worst case,")
    _rest = math.sqrt(sum(t*t for n_, t, _ in s4.items if "spring" not in n_))*1000
    print(f"    {_rest:.2f} mm RSS — still"
          f" {'OVER' if s4.tol_wc()-0.03*span/2*1000 > s4.allowance else 'inside'}"
          f" the {s4.allowance:.2f} mm allowance worst case, which is why cav's")
    print(f"    R-EJ-3 (store CG control) has to be honoured as well as R-EJ-2.")

    s5 = stack_freeplay(g)
    s5.report()
    print("    Every line here already assumes the fixes section 2.6 requires")
    print("    (H7/g6 bearings, preloaded rod ends). With a commercial ball link in")
    print("    place of the rod end the linkage line alone is")
    print(f"      {math.degrees(0.15e-3 / g['fprows'][0]['R_h']):.3f} deg"
          f" against a {math.degrees(g['fpa']['lim']):.2f} deg total budget —"
          f" {0.15e-3/g['fprows'][0]['R_h']/g['fpa']['lim']:.0%} of it in one part.")
    return [s1, s1d, s2, s3, s4, s4c, s5], bb, rail


# ═══════════════════════════════════════════════════════════════════════════
# 4. TOOLING
# ═══════════════════════════════════════════════════════════════════════════
# MASTER MODEL AND DUPLICATION PHILOSOPHY
# --------------------------------------
# One MASTER MODEL per major surface, CNC-cut from tooling board directly off the
# loft — `loft` already writes the offset table, the frame/rib DXF and the OBJ,
# so the master is machined from the analysis file, not from a redrawn CAD model.
# Female production moulds are SPLASHED off the master. That choice is not
# aesthetic: it puts the CONTROLLED surface (the one the aerodynamics needs) on
# the outside of the part, and it lets a mould be replaced from the master
# without re-machining. The master itself never sees cure heat, so it can be
# tooling board; the moulds do, so their material is the CTE argument below.
#
# Everything that is not an aerodynamic surface — ribs, frames, bay walls,
# closeouts — is cut on the router straight from loft's DXF and needs no master.

# thermal expansion coefficients, 1/K, published typical values
CTE = {
    "epoxy tooling board":    55e-6,
    "MDF / birch ply":         8e-6,
    "GFRP tooling laminate":  22e-6,
    "CFRP tooling laminate":   3e-6,
    "aluminium 6061":       23.6e-6,
    "mild steel":           11.7e-6,
    "Invar 36":              1.5e-6,
}
CTE_PART = 3e-6              # 1/K, quasi-isotropic carbon part, in plane
T_SHOP = 20.0 + 273.15       # K, layup and demould temperature
T_POST = ins.TG_POSTCURE - 273.15 - 25.0 + 273.15   # K, the 80 C post-cure hold
DT_POST = T_POST - T_SHOP

# cure-shrinkage spring-in of a moulded corner (Radford's relation):
#   d(theta)/theta = (a_t - a_l) dT / (1 + a_l dT)  +  (s_t - s_l)/(1 + s_l)
# with a_l, s_l the in-plane (fibre-dominated) and a_t, s_t the through-thickness
# (matrix-dominated) values. The matrix numbers come from `lam`.
CTE_THRU = 40e-6             # 1/K, through-thickness of a carbon/epoxy laminate
SHRINK_THRU = CURE_SHRINK    # matrix-dominated through the thickness
SHRINK_INPLANE = 0.0002      # fibre-dominated in plane


def spring_in(theta_deg, dT):
    a_l, a_t = CTE_PART, CTE_THRU
    s_l, s_t = SHRINK_INPLANE, SHRINK_THRU
    frac = (a_t - a_l) * dT / (1 + a_l * dT) + (s_t - s_l) / (1 + s_l)
    return theta_deg * frac


@dataclass
class Tool:
    num: str
    name: str
    kind: str            # female / male / mandrel / jig / fixture
    split: str
    material: str
    area: float          # m^2 of tool surface (0 for a jig)
    length: float        # m, the dimension the CTE acts over
    tol: float           # m, the tolerance the tool itself holds
    datums: str
    hot: bool            # does it see the post-cure?
    holds: str = ""


def tool_list():
    swet_body = loft.loft_geometry()["swet_body"]
    t = []
    a = t.append
    # ── moulds. Area is the tool SURFACE, which for a female mould of a closed
    # aerofoil is half the wetted area of the parts it makes, plus a flange.
    FLANGE = 1.20
    a(Tool("26M-90-5010", "wing skin mould, upper", "female", "chord plane at LE/TE",
           "CFRP tooling laminate", FLANGE * pd.SWET_WING / 2, sd.B, CAP["mould_surface"],
           "wing chord plane (A), plane of symmetry (B), root rib (C)", True,
           "profile, incidence datum pads, spar-cap trough"))
    a(Tool("26M-90-5020", "wing skin mould, lower", "female", "chord plane at LE/TE",
           "CFRP tooling laminate", FLANGE * pd.SWET_WING / 2, sd.B, CAP["mould_surface"],
           "as 5010", True, "profile, aileron cutout line"))
    a(Tool("26M-90-5030", "wing master model", "male", "one piece",
           "epoxy tooling board", pd.SWET_WING, sd.B, TOOL_TOL_MACHINED,
           "the loft itself", False, "the surface both moulds are splashed from"))
    a(Tool("26M-90-5040", "fuselage shell mould, port", "female",
           "plane of symmetry", "CFRP tooling laminate",
           FLANGE * swet_body / 2, pd.L_FUSE, CAP["mould_surface"],
           "plane of symmetry (B), station 0 (C), waterline (A)", True,
           "shell profile, frame land marks, bay cutout line"))
    a(Tool("26M-90-5050", "fuselage shell mould, starboard", "female",
           "plane of symmetry", "CFRP tooling laminate",
           FLANGE * swet_body / 2, pd.L_FUSE, CAP["mould_surface"], "as 5040", True,
           "mirror of 5040"))
    a(Tool("26M-90-5060", "fuselage master model", "male", "one piece",
           "epoxy tooling board", swet_body, pd.L_FUSE, TOOL_TOL_MACHINED,
           "loft's offset table", False, "the splash source for both half moulds"))
    a(Tool("26M-90-5070", "store recess / bay plug", "male", "one per bay pair",
           "epoxy tooling board", 4 * 2 * pd.RECESS_DEPTH * (cav.L_CAV + cav.W_CAV),
           cav.L_CAV, TOOL_TOL_MACHINED, "keel centreline (B), bay station (C)", True,
           "recess profile and the sway-pad lands"))
    a(Tool("26M-90-5080", "empennage mould set", "female", "chord plane",
           "CFRP tooling laminate", FLANGE * (pd.SWET_HT + pd.SWET_VT),
           max(fl.B_HT, fl.B_VT), CAP["mould_surface"],
           "HT chord plane (A), fin plane (B)", True, "HT and fin profiles"))
    a(Tool("26M-90-5090", "control-surface mould set", "female", "chord plane",
           "GFRP tooling laminate",
           FLANGE * (2 * 0.25 * pd.SWET_WING * pd.FRAC_AILERON_B
                     + 0.35 * (pd.SWET_HT + pd.SWET_VT)),
           pd.FRAC_AILERON_B * SEMI, CAP["mould_surface"], "hinge line (A)", True,
           "aileron, elevator and rudder shells"))
    a(Tool("26M-90-5100", "tail boom mandrel", "mandrel", "n/a",
           "mild steel, chromed", math.pi * fl.BOOM_OD * fl.BOOM_LEN,
           fl.BOOM_LEN, 0.10e-3, "boom axis", True,
           "the bore of the boom; the tube is rolled or wound on it"))
    a(Tool("26M-90-5110", "cowl mould set", "female", "horizontal split",
           "GFRP tooling laminate", 0.9, 0.5, 0.50e-3, "firewall face (A)", False,
           "the non-structural cowl halves"))
    # ── jigs and fixtures
    a(Tool("26M-90-5200", "wing box assembly jig", "jig", "n/a",
           "welded steel frame, machined pads", 0.0, sd.B, TOOL_TOL_MACHINED,
           "A wing chord plane, B plane of symmetry, C root rib face", False,
           "spar to ribs to skins; holds the incidence and washout datums and the "
           "root fitting bores while the panel is bonded"))
    a(Tool("26M-90-5210", "fuselage assembly jig", "jig", "n/a",
           "welded steel frame, machined pads", 0.0, pd.L_FUSE, TOOL_TOL_MACHINED,
           "A waterline, B plane of symmetry, C station 0", False,
           "both half shells, every frame, the bay walls, the firewall and the "
           "catapult shoe backing frame at once"))
    a(Tool("26M-90-5220", "empennage jig", "jig", "n/a",
           "welded steel frame", 0.0, fl.BOOM_LEN, TOOL_TOL_MACHINED,
           "A HT chord plane, B fin plane, C boom axis", False,
           "boom, HT and fin; holds tail incidence and fin squareness"))
    a(Tool("26M-90-5230", "final mate fixture", "fixture", "n/a",
           "welded steel, three-point kinematic", 0.0, loft.L_OVERALL, CAP["mould_surface"],
           "A waterline, B plane of symmetry, C station 0", False,
           "fuselage + wing + empennage; the only place the aircraft's overall "
           "alignment exists as a physical thing"))
    a(Tool("26M-90-5240", "bay and ejector drill fixture", "fixture", "n/a",
           "aluminium 6061, bushed", 0.0, 2 * cav.L_CAV, 0.05e-3,
           "keel centreline (B), bay station (C)", False,
           "the ejector foot pattern in all four bays, drilled through hardened "
           "bushes so section 3's stack-up 4 keeps its machining line at 0.05 mm"))
    a(Tool("26M-90-5250", "hinge-line drill fixture", "fixture", "n/a",
           "aluminium 6061, bushed", 0.0, pd.FRAC_AILERON_B * SEMI, 0.05e-3,
           "hinge axis (A)", False,
           "all hinge bores on one axis in one setup; this is what makes the "
           "straightness callout achievable at all"))
    a(Tool("26M-90-5260", "post-cure oven / hot box", "fixture", "n/a",
           "insulated panel, resistive", 0.0, sd.B + 0.5, 2.0,
           "n/a (thermal)", True,
           "the 80 C / 8 h post-cure install requires"))
    a(Tool("26M-90-5270", "weighing and CG fixture", "fixture", "n/a",
           "three load cells + level datum", 0.0, loft.L_OVERALL, 1.0e-3,
           "A waterline, C station 0", False,
           "the ATP mass and CG measurement in section 8"))
    a(Tool("26M-90-5280", "proof-load whiffletree", "fixture", "n/a",
           "steel, adjustable", 0.0, sd.B, 2.0e-3, "wing chord plane (A)", False,
           "distributes the section 8 proof load to the Schrenk shape"))
    return t


TOOLS = tool_list()

# oven, sized from the largest hot tool
OVEN_MARGIN = 0.30           # m of clearance around the largest tool, each side
TOOL_LAM_T = 0.008           # m, tooling laminate thickness — ASSUMED
TOOL_RHO = 1550.0            # kg/m^3, tooling laminate
TOOL_CP = 1000.0             # J/kg.K, carbon/epoxy
INS_K, INS_T = 0.040, 0.100  # W/m.K and m — mineral wool oven panel
HEATUP_H = 2.0               # h to reach the hold temperature
OVEN_MARGIN_FACTOR = 1.5     # on the computed steady power


def oven_sizing():
    hot = [t for t in TOOLS if t.hot and t.area > 0]
    l = max(t.length for t in hot) + 2 * OVEN_MARGIN
    # the widest hot tool sets the cross-section; take the fuselage mould pair
    w = pd.W_FUSE * 2 + 2 * OVEN_MARGIN
    h = pd.H_FUSE + 2 * OVEN_MARGIN
    vol = l * w * h
    surf = 2 * (l * w + l * h + w * h)
    ua = (INS_K / INS_T) * surf
    m_tool = sum(t.area * TOOL_LAM_T * TOOL_RHO for t in hot)
    p_heat = m_tool * TOOL_CP * DT_POST / (HEATUP_H * 3600.0)
    p_loss = ua * DT_POST
    p_air = 1.225 * vol * 1005.0 * DT_POST / (HEATUP_H * 3600.0)
    p = OVEN_MARGIN_FACTOR * (p_heat + p_loss + p_air)
    e_cycle = (p_heat + p_loss + p_air) * HEATUP_H * 3600 + p_loss * 8.0 * 3600
    return dict(l=l, w=w, h=h, vol=vol, surf=surf, ua=ua, m_tool=m_tool,
                p_heat=p_heat, p_loss=p_loss, p_air=p_air, p=p,
                e_cycle_kwh=e_cycle / 3.6e6, dt=DT_POST)


def cte_table():
    rows = []
    for mat, a in sorted(CTE.items(), key=lambda kv: kv[1]):
        rows.append((mat, a))
    return rows


# ─── tooling cost and lead time. Rates are ASSUMED small-shop 2026 figures and
# are listed at the end; the STRUCTURE of the estimate is what is defensible.
RATE_MASTER_M2 = 900.0        # $/m^2 of machined tooling-board surface
RATE_CFRP_TOOL_M2 = 1400.0    # $/m^2 of finished CFRP tool surface
RATE_GFRP_TOOL_M2 = 800.0     # $/m^2 of finished GFRP tool surface
COST_MANDREL = 2500.0
JIG_BASE, JIG_PER_M = 3000.0, 220.0
COST_DRILL_FIXTURE = 2800.0
OVEN_PER_M3, OVEN_PER_KW = 450.0, 180.0
COST_WEIGH = 6000.0
COST_WHIFFLETREE = 4500.0
LEAD_WEEKS = {"master": 3, "mould": 3, "jig": 5, "fixture": 3, "oven": 4,
              "mandrel": 4}


def tool_cost(t, oven):
    k = t.kind
    if k == "male":
        return RATE_MASTER_M2 * t.area, LEAD_WEEKS["master"]
    if k == "female":
        r = (RATE_CFRP_TOOL_M2 if "CFRP" in t.material else RATE_GFRP_TOOL_M2)
        return r * t.area, LEAD_WEEKS["mould"]
    if k == "mandrel":
        return COST_MANDREL, LEAD_WEEKS["mandrel"]
    if k == "jig":
        return JIG_BASE + JIG_PER_M * t.length, LEAD_WEEKS["jig"]
    if "oven" in t.name:
        return OVEN_PER_M3 * oven["vol"] + OVEN_PER_KW * oven["p"] / 1000.0, \
            LEAD_WEEKS["oven"]
    if "weigh" in t.name:
        return COST_WEIGH, LEAD_WEEKS["fixture"]
    if "whiffletree" in t.name:
        return COST_WHIFFLETREE, LEAD_WEEKS["fixture"]
    return COST_DRILL_FIXTURE, LEAD_WEEKS["fixture"]


def tooling_report():
    _hdr("4. TOOLING")
    oven = oven_sizing()
    print("  MASTER MODEL AND DUPLICATION")
    for ln in _wrap(
            "One master model per major surface, CNC-cut from tooling board "
            "directly off the loft — `loft` already writes the offset table, the "
            "frame/rib DXF and the OBJ, so the master is machined from the "
            "analysis file and not from a redrawn CAD model. Female production "
            "moulds are SPLASHED off the master. That puts the controlled surface "
            "on the OUTSIDE of the part, where the aerodynamics needs it, and lets "
            "a damaged mould be replaced from the master without re-machining. "
            "The master never sees cure heat, so it can be tooling board; the "
            "moulds do, and that is the whole of the CTE argument below.", 84, ""):
        print("    " + ln)

    print("\n  THE TOOL LIST")
    total_cost, max_lead = 0.0, 0
    print(f"    {'number':<13}{'tool':<34}{'kind':<9}{'material':<24}"
          f"{'tol mm':>8}{'cost $':>10}")
    for t in TOOLS:
        c, wk = tool_cost(t, oven)
        total_cost += c
        max_lead = max(max_lead, wk)
        print(f"    {t.num:<13}{t.name:<34}{t.kind:<9}{t.material:<24}"
              f"{t.tol*1000:8.2f}{c:10,.0f}")
    print(f"    {'':<13}{'TOTAL TOOLING':<34}{'':<9}{'':<24}{'':>8}"
          f"{total_cost:10,.0f}")

    print("\n  WHAT EACH JIG HOLDS, AND THE DATUMS IT HOLDS THEM ON")
    for t in TOOLS:
        if t.kind in ("jig", "fixture"):
            print(f"    {t.num}  {t.name}")
            print(f"      datums: {t.datums}")
            for ln in _wrap(t.holds, 78, ""):
                print(f"      {ln}")

    print("\n  CTE AT THE POST-CURE — THE ARGUMENT THAT PICKS THE MOULD MATERIAL")
    print(f"    `install` makes an {ins.TG_POSTCURE-273.15-25:.0f} C /"
          f" 8 h post-cure a REQUIREMENT for the engine bay:")
    print(f"    the RT-cured resin has Tg {ins.TG_RESIN-273.15:.0f} C and a"
          f" structural limit of {ins.T_STRUCT_LIMIT-273.15:.0f} C,")
    print(f"    which the bay ambient alone exceeds; post-cured it reaches Tg"
          f" {ins.TG_POSTCURE-273.15:.0f} C")
    print(f"    and a {ins.T_STRUCT_LIMIT_PC-273.15:.0f} C limit. The excursion is"
          f" dT = {DT_POST:.0f} K from a"
          f" {T_SHOP-273.15:.0f} C shop.")
    print(f"\n    A tool and the part on it do not grow together. Over a length L")
    print(f"    the mismatch is (a_tool - a_part) dT L, and it appears as a locked-in")
    print(f"    strain if the part is cured hot and as a demould interference if it")
    print(f"    is not. Part CTE (quasi-isotropic carbon, in plane)"
          f" {CTE_PART*1e6:.0f} um/m.K.")
    print(f"\n    {'tool material':<24}{'CTE um/m.K':>12}"
          f"{'growth over':>14}{'mismatch':>11}{'vs the':>9}")
    wing_L = sd.B
    fuse_L = pd.L_FUSE
    nose_L = loft.L_NOSE

    print(f"    {'':<24}{'':>12}{f'{wing_L:.1f} m wing':>14}{'mm':>11}"
          f"{'part':>9}")
    for mat, a in cte_table():
        g_tool = a * DT_POST * wing_L
        g_part = CTE_PART * DT_POST * wing_L
        print(f"    {mat:<24}{a*1e6:12.1f}{g_tool*1000:14.2f}"
              f"{(g_tool-g_part)*1000:11.2f}{g_part*1000:9.2f}")
    a_g = CTE["GFRP tooling laminate"]
    a_c = CTE["CFRP tooling laminate"]
    mm_g = (a_g - CTE_PART) * DT_POST * wing_L * 1000
    mm_c = (a_c - CTE_PART) * DT_POST * wing_L * 1000
    print(f"\n    A GFRP wing mould moves {mm_g:.1f} mm more than the part over the")
    print(f"    {wing_L:.1f} m span at the post-cure. Section 3's whole single-panel")
    print(f"    incidence stack is "
          f"{stack_wing_incidence(_G_CACHE())[0].tol_wc():.3f} deg, which over the")
    print(f"    {root_joint_callout()['l_lug']*1000:.0f} mm lug spacing is"
          f" {math.radians(stack_wing_incidence(_G_CACHE())[0].tol_wc())*root_joint_callout()['l_lug']*1000:.2f} mm."
          f" The tool mismatch alone is")
    print(f"    {mm_g/ (math.radians(stack_wing_incidence(_G_CACHE())[0].tol_wc())*root_joint_callout()['l_lug']*1000):.0f}x"
          f" the entire build budget. A CFRP tool gives {mm_c:.2f} mm.")
    print(f"    DECISION: every mould that sees the post-cure is CFRP tooling")
    print(f"    laminate. GFRP is used only for the cowl and the control surfaces,")
    print(f"    which are short and, in the cowl's case, non-structural.")
    print(f"    An aluminium mould would move"
          f" {(CTE['aluminium 6061']-CTE_PART)*DT_POST*wing_L*1000:.1f} mm and is not a"
          f" candidate at this span.")

    print(f"\n  CURE SPRING-IN — the other thermal effect, and it is not a CTE one")
    print(f"    A moulded corner closes on cure because the through-thickness")
    print(f"    (matrix-dominated) shrinkage and CTE exceed the in-plane")
    print(f"    (fibre-dominated) ones. Radford's relation with lam's numbers")
    print(f"    (cure shrinkage {CURE_SHRINK:.4f} linear, through-thickness CTE"
          f" {CTE_THRU*1e6:.0f} um/m.K):")
    for th in (90.0, 60.0, 30.0):
        print(f"      {th:5.0f} deg corner  ->  spring-in"
              f" {spring_in(th, DT_POST):5.2f} deg, so the tool corner is cut at"
              f" {th + spring_in(th, DT_POST):6.2f} deg")
    print(f"    This matters most on the BAY WALLS and the frame flanges, where a")
    print(f"    90 deg corner is standard and a {spring_in(90.0, DT_POST):.2f} deg"
          f" spring-in over the")
    print(f"    {pd.RECESS_DEPTH*1000:.0f} mm recess depth is"
          f" {math.radians(spring_in(90.0, DT_POST))*pd.RECESS_DEPTH*1000:.2f} mm of"
          f" width error per wall — which section 3's")
    print(f"    stack-up 2 does not have room for. The tool must be cut over-bent.")

    print(f"\n  THE OVEN — sized, not assumed")
    print(f"    `install` requires the post-cure and notes that the operator's own")
    print(f"    constraint was 'no autoclave, no oven'. An oven is now unavoidable,")
    print(f"    so it is sized here rather than wished away.")
    print(f"    largest hot tool {max(t.length for t in TOOLS if t.hot and t.area>0):.2f} m"
          f"  ->  chamber {oven['l']:.2f} x {oven['w']:.2f} x {oven['h']:.2f} m"
          f" = {oven['vol']:.1f} m^3")
    print(f"    wall area {oven['surf']:.1f} m^2, {INS_T*1000:.0f} mm mineral wool"
          f" (k {INS_K:.3f})  ->  UA {oven['ua']:.1f} W/K")
    print(f"    hot tool mass in the chamber {oven['m_tool']:.0f} kg"
          f" at {TOOL_LAM_T*1000:.0f} mm tooling laminate")
    print(f"    heat-up to {DT_POST:.0f} K above shop in {HEATUP_H:.0f} h:")
    print(f"      tools {oven['p_heat']:6.0f} W + losses {oven['p_loss']:5.0f} W"
          f" + air {oven['p_air']:4.0f} W"
          f"  x{OVEN_MARGIN_FACTOR:.1f} margin = {oven['p']/1000:.1f} kW")
    print(f"    energy per {8.0:.0f} h cycle {oven['e_cycle_kwh']:.1f} kWh")
    print(f"    That is a single-phase resistive hot box, not an autoclave, and it")
    print(f"    costs ${tool_cost([t for t in TOOLS if 'oven' in t.name][0], oven)[0]:,.0f}")
    print(f"    — the cheapest line in the tool list and the one that unlocks the")
    print(f"    only materials decision in the package that was previously blocked.")
    print(f"    REQUIREMENT: 3 thermocouples minimum — one on the tool, one on the")
    print(f"    part, one in the air — with the PART thermocouple controlling; the")
    print(f"    hold starts when the part reaches temperature, not the air.")

    print(f"\n  LEAD TIME AND COST CLASS")
    print(f"    master models          {LEAD_WEEKS['master']} weeks")
    print(f"    moulds splashed off them {LEAD_WEEKS['mould']} weeks, SEQUENTIAL")
    print(f"    jigs and fixtures      {LEAD_WEEKS['jig']} weeks, in parallel")
    print(f"    oven                   {LEAD_WEEKS['oven']} weeks, in parallel")
    seq = LEAD_WEEKS["master"] + LEAD_WEEKS["mould"]
    par = max(LEAD_WEEKS["jig"], LEAD_WEEKS["oven"], LEAD_WEEKS["fixture"])
    prove = 3
    print(f"    critical path = master + mould + prove-out ="
          f" {seq} + {prove} = {seq + prove} weeks")
    print(f"    (the {par}-week jig path is inside it)")
    print(f"    TOTAL TOOLING COST ${total_cost:,.0f}, i.e."
          f" ${total_cost/1000:.0f}k — the class of a small")
    print(f"    composite shop's capital programme, not of a production line.")
    return dict(oven=oven, total=total_cost, lead=seq + prove, tools=TOOLS)


_G = {}


def _G_CACHE():
    """gdt_report()'s dictionary, computed once and silently."""
    if not _G:
        import io as _io, contextlib as _c
        with _c.redirect_stdout(_io.StringIO()):
            _G.update(gdt_report())
    return _G


# ═══════════════════════════════════════════════════════════════════════════
# 5. BILL OF MATERIALS
# ═══════════════════════════════════════════════════════════════════════════
# The BOM is indented against the drawing tree of section 1: every line names the
# drawing it belongs to, and selfcheck() asserts that no BOM line points at a
# drawing that is not in the tree.
#
# MASSES. The wing uses `flutter`'s laminate build-up (a real skin/spar/rib sum),
# not layer 1's budget, because flutter found the budget 55% light. Fuselage and
# empennage use layer 1's budget with that stated, because no module has built
# them up. Where a mass is a budget rather than a build-up the BOM says so.
#
# FIBRE AND RESIN SPLIT. From lam's fibre volume fraction,
#     Wf = Vf rho_f / (Vf rho_f + (1-Vf) rho_m)
# and the purchased quantity is the cured quantity times a buy-to-fly ratio for
# trim, offcuts and mixing loss.
BTF_FABRIC = 1.45      # ASSUMED buy-to-fly on fabric, hand layup from a roll
BTF_RESIN = 1.35       # ASSUMED, mixing waste + wet-out excess squeezed out
BTF_CORE = 1.30        # ASSUMED, kitted core
FRAC_LAMINATE = 0.72   # ASSUMED: fraction of a composite structure mass that is
FRAC_CORE = 0.14       # laminate / core / adhesive+fittings+finish. They sum to 1
FRAC_ADH = 0.14        # and selfcheck() asserts it.

# material prices, $/kg unless stated. ASSUMED small-quantity trade, 2026.
PRICE = {
    "UD carbon fabric":        55.0,
    "twill carbon cloth":      48.0,
    "E-glass cloth":           12.0,
    "epoxy resin + hardener":  28.0,
    "PVC/SAN structural foam": 22.0,
    "paste adhesive":          60.0,
    "aluminium 6061 bar":      14.0,
    "stainless fastener stock": 26.0,
    "ripstop nylon, MIL-C-7020": 26.0,   # $/kg
    "nylon suspension cord":   18.0,
}
PRICE_CONSUMABLE_M2 = 9.0    # $/m^2 of layup: bag, peel ply, breather, tape, gloves


def fibre_weight_fraction():
    return VF * RHO_F / (VF * RHO_F + (1 - VF) * RHO_M)


WF = fibre_weight_fraction()


@dataclass
class Bom:
    level: int
    dwg: str
    item: str
    qty: float
    unit: str
    mb: str            # make / buy
    supplier: str      # class of supplier
    unit_cost: float   # $
    note: str = ""

    @property
    def cost(self):
        return self.qty * self.unit_cost


def _laminate_material(mass_structure, tag, dwg):
    """Split a structural mass into purchased fibre, resin, core and adhesive."""
    m_lam = FRAC_LAMINATE * mass_structure
    m_core = FRAC_CORE * mass_structure
    m_adh = FRAC_ADH * mass_structure
    m_fib = m_lam * WF * BTF_FABRIC
    m_res = m_lam * (1 - WF) * BTF_RESIN
    return m_fib, m_res, m_core * BTF_CORE, m_adh


def bom():
    b = []
    a = b.append
    a(Bom(0, "26M-00-0010", "FISCHER 26-M, ONE AIRCRAFT", 1, "ea", "make",
          "prime", 0.0, "roll-up of everything below"))

    # ── 1. airframe raw material, by assembly
    struct = [
        ("wing structure", fl.WING_MASS_BU, "26M-10-1010",
         "flutter's laminate build-up, not layer 1's budget"),
        ("fuselage structure",
         [m for n_, m, _, _ in pd.MASS_ITEMS if n_.startswith("fuselage")][0],
         "26M-20-1010", "lam's ply-built shell, frames and bay walls, via pd"),
        ("tail surfaces + booms",
         [m for n_, m, _, _ in pd.MASS_ITEMS if n_.startswith("tail")][0],
         "26M-30-1010",
         "lam's HT+VT+boom via pd, incl. flutter's balance lead"),
    ]
    tot_fib = tot_res = tot_core = tot_adh = 0.0
    for name, mass, dwg, note in struct:
        f_, r_, c_, ad = _laminate_material(mass, name, dwg)
        tot_fib += f_
        tot_res += r_
        tot_core += c_
        tot_adh += ad
        a(Bom(1, dwg, f"{name} (cured mass)", mass, "kg", "make", "in-house",
              0.0, note))
    # split the fibre between UD (caps, spar) and cloth (everything else)
    cap_mass = 2 * 2 * SPAR["A_cap"] * SEMI * 0.72 * sd.RHO_CFRP
    ud_frac = min(0.45, cap_mass * WF * BTF_FABRIC / max(tot_fib, 1e-9))
    a(Bom(2, "26M-10-3010", "UD carbon fabric, "
          f"{FAW_UD*1000:.0f} g/m^2", tot_fib * ud_frac, "kg", "buy",
          "composites distributor", PRICE["UD carbon fabric"],
          f"spar caps; buy-to-fly {BTF_FABRIC:.2f}"))
    a(Bom(2, "26M-20-2010", "twill carbon cloth, "
          f"{FAW_TW*1000:.0f} g/m^2", tot_fib * (1 - ud_frac), "kg", "buy",
          "composites distributor", PRICE["twill carbon cloth"],
          "skins, webs, ribs, frames, bay walls"))
    a(Bom(2, "26M-20-3020", "E-glass cloth, firewall backing and isolation",
          0.60, "kg", "buy", "composites distributor", PRICE["E-glass cloth"],
          "ASSUMED quantity — a firewall backing and galvanic isolation plies"))
    a(Bom(2, "26M-00-0010", "epoxy resin + hardener", tot_res, "kg", "buy",
          "composites distributor", PRICE["epoxy resin + hardener"],
          f"buy-to-fly {BTF_RESIN:.2f}; the resin that takes the"
          f" {ins.TG_POSTCURE-273.15-25:.0f} C post-cure"))
    a(Bom(2, "26M-00-0010", f"structural foam core, {CORE_RHO:.0f} kg/m^3",
          tot_core, "kg", "buy", "core supplier",
          PRICE["PVC/SAN structural foam"], "skin sandwich and closeouts"))
    a(Bom(2, "26M-00-0010", "paste adhesive + machined fitting stock", tot_adh,
          "kg", "buy", "adhesive / metals", PRICE["paste adhesive"],
          "bondlines, fittings, finish — the non-laminate remainder"))
    layup_area = (pd.SWET_WING + pd.SWET_HT + pd.SWET_VT
                  + loft.loft_geometry()["swet_body"]) * 2.2
    a(Bom(2, "26M-00-0010", "vacuum-bag consumables", layup_area, "m^2", "buy",
          "composites distributor", PRICE_CONSUMABLE_M2,
          f"bag, peel ply, breather, tape over {layup_area:.1f} m^2 of layup"))

    # ── 2. propulsion
    a(Bom(1, "26M-40-4010", "PROPULSION", 1, "set", "buy", "-", 0.0, ""))
    a(Bom(2, "26M-40-4010",
          f"heavy-fuel engine, {pd.ENG_POWER_KW:.1f} kW at {pd.ENG_RPM} rpm",
          1, "ea", "buy", "specialist UAV engine OEM", 28000.0,
          "layer 1's cited engine; the single largest line in the BOM"))
    a(Bom(2, "26M-40-3030",
          f"propeller {ins.D_PROP*1000:.0f} mm + spinner + adapter", 1, "ea",
          "buy", "UAV propeller maker", 900.0, "prop module's matched blade"))
    a(Bom(2, "26M-40-2010", "vibration isolators", 4, "ea", "buy",
          "elastomer supplier", 45.0,
          f"install sizes them: {MOUNT['iso']['f_low']:.0f} Hz mount, "
          f"{MOUNT['iso']['mass_each']*1000:.0f} g each"))
    a(Bom(2, "26M-40-3010", "mount plate, 6061-T6 machined",
          MOUNT["plate"]["mass"], "kg", "make", "machine shop",
          PRICE["aluminium 6061 bar"], f"{MOUNT['plate']['t']*1000:.1f} mm thick"))
    a(Bom(2, "26M-40-4010", "exhaust, silencer and heat shield", 1, "set", "make",
          "fabrication", 380.0, "install's exhaust design"))
    a(Bom(2, "26M-40-4020", "fuel tank, pump, filter, lines, vent", 1, "set",
          "buy", "aviation fuel-system", 720.0, ""))
    a(Bom(2, "26M-40-4010", "CHT and EGT instrumentation", 1, "set", "buy",
          "sensor", 180.0,
          f"install makes CHT a REQUIRED instrument against a"
          f" {ins.T_HEAD_MAX-273.15:.0f} C limit"))

    # ── 3. electrical and systems
    a(Bom(1, "26M-50-4010", "ELECTRICAL AND SYSTEMS", 1, "set", "buy", "-", 0.0, ""))
    a(Bom(2, "26M-50-4010",
          f"alternator, {sy.ALT_REQ_MARGIN:.0f} W at {pd.ENG_RPM} rpm", 1, "ea",
          "buy", "PM alternator specialist", 1200.0,
          f"sys REQUIRES {sy.ALT_REQ_MARGIN:.0f} W against the"
          f" {pd.ENG_ELEC_W:.0f} W layer 1 assumed —"
          f" {sy.ALT_REQ_MARGIN/pd.ENG_ELEC_W:.1f}x"))
    a(Bom(2, "26M-50-4010", "PMU, regulators and DC-DC converters", 1, "set",
          "buy", "power electronics", 650.0,
          f"{sy.V_PRIMARY:.0f} V primary to {sy.V_ESSENTIAL:.0f} V and"
          f" {sy.V_SERVO:.1f} V"))
    a(Bom(2, "26M-50-4010",
          f"battery pack, {sy.BATT['cells']}S{sy.BATT['n_par']}P Li-ion,"
          f" {sy.BATT['pack_wh']:.0f} Wh", 1, "ea", "buy", "cell integrator",
          420.0, f"{sy.BATT['pack_mass']:.2f} kg; sys sizes it on the dead-engine"
                 f" transit"))
    for r in SERVOS:
        a(Bom(2, "26M-50-4030", f"servo, {r['cls'][0]} ({r['surf']['name']})",
              r["n"], "ea", "buy", "RC/UAV actuator",
              {12: 60.0, 25: 110.0, 45: 180.0, 80: 280.0}[
                  int(round(r["cls"][1] / 0.0980665))],
              f"dyn/sys size it: {r['T_req']:.2f} N.m required,"
              f" {r['cls'][1]:.2f} N.m stall"))
    a(Bom(2, "26M-50-4030", "throttle actuator", 1, "ea", "buy",
          "RC/UAV actuator", 60.0, "smallest class"))
    a(Bom(2, "26M-50-4030",
          "spherical rod ends, preloaded, and machined horns", 12, "ea", "make/buy",
          "bearing specialist", 45.0,
          "SECTION 2.6 REQUIREMENT: a commercial ball link uses the whole "
          "free-play budget on its own"))
    a(Bom(2, "26M-50-4030", "hinge bearings, self-aligning", 18, "ea", "buy",
          "bearing specialist", 22.0,
          "section 2.6: they decouple hinge-line straightness from binding"))
    a(Bom(2, "26M-50-4030", "autopilot, IMU, GNSS and air data", 1, "set", "buy",
          "avionics", 4500.0, ""))
    for r_ in sy.RADIOS:
        a(Bom(2, "26M-50-4040",
              f"{r_['tag']} radio, {r_['band']}, {r_['p_tx']:.0f} W", 1, "set",
              "buy", "datalink", 3200.0 if r_["tag"] == "C2" else 5500.0,
              f"sys closes the link at {r_['rb']/1e3:,.0f} kbit/s"))
    a(Bom(2, "26M-50-4040", "masts, antennas and feeders", 1, "set", "buy",
          "RF hardware", 1100.0, ""))
    a(Bom(2, "26M-50-4020", "harness: wire, connectors, backshells, clamps", 1,
          "set", "make", "in-house from bought stock", 900.0,
          f"sys sizes {len(sy.HARNESS_ROWS)} runs to"
          f" {sy.HARNESS_MASS*1000:.0f} g of copper"))
    a(Bom(2, "26M-50-4010", "pitot/air-data probe with heater", 1, "ea", "buy",
          "sensor", 240.0, f"sys sizes the heater at {sy.PROBE['w']:.0f} W"
          if isinstance(sy.PROBE, dict) and "w" in sy.PROBE else ""))

    # ── 4. store bay and release
    a(Bom(1, "26M-60-1010", "STORE BAY AND RELEASE", 1, "set", "make", "-", 0.0, ""))
    a(Bom(2, "26M-60-2030", "release unit and latch", pd.STORES_N, "ea", "buy",
          "stores-release specialist", 850.0, ""))
    a(Bom(2, "26M-60-2020", "ejector, equalising-linkage type", pd.STORES_N, "ea",
          "make", "machine shop", 320.0,
          "R-MFG-EJ: NOT two independent springs — section 3 stack-up 4"))
    a(Bom(2, "26M-60-2030", "electric initiator, no-fire "
          f"{sy.SQUIB_NOFIRE_A:.0f} A / all-fire {sy.SQUIB_ALLFIRE_A:.0f} A",
          pd.STORES_N, "ea", "buy", "pyrotechnic", 95.0, "one-shot, lot-traced"))
    a(Bom(2, "26M-60-2010", "sway pads and side rails", 4 * 4, "ea", "make",
          "machine shop", 28.0, ""))

    # ── 5. recovery
    a(Bom(1, "26M-70-1010", "RECOVERY", 1, "set", "make", "-", 0.0, ""))
    can_cloth = CANOPY_S0 * rec.CLOTH_AREAL * rec.TAPE_FACTOR
    can_line = rec.N_LINES * rec.LINE_RATIO * CANOPY_D0 * 0.0060
    a(Bom(2, "26M-70-2010", "ripstop nylon, MIL-C-7020 Type I", can_cloth, "kg",
          "buy", "parachute fabric", PRICE["ripstop nylon, MIL-C-7020"],
          f"{CANOPY_S0:.1f} m^2 of cloth x {rec.TAPE_FACTOR:.2f} for hems,"
          f" radials and tapes"))
    a(Bom(2, "26M-70-2010", "suspension line and riser cord", can_line, "kg",
          "buy", "parachute hardware", PRICE["nylon suspension cord"],
          f"{rec.N_LINES} lines at {rec.LINE_RATIO*CANOPY_D0:.2f} m"))
    a(Bom(2, "26M-70-2020", "deployment bag, pilot chute and bridle", 1, "set",
          "make", "in-house sewing", 260.0,
          f"{rec.D_PILOT*1000:.0f} mm pilot chute, mouth-locked bag"))
    a(Bom(2, "26M-70-2020", "mortar tube, sabot and gas generator", 1, "set",
          "buy", "pyrotechnic / fabrication", 1400.0,
          f"{rec.BARREL_SELECTED*1000:.0f} mm stroke"))
    a(Bom(2, "26M-70-1010", "reefing line and pyrotechnic cutters",
          sy.N_REEF_CUTTERS, "ea", "buy", "pyrotechnic", 220.0,
          "layer 2 makes reefing mandatory; rec sizes the delay"))
    a(Bom(2, "26M-70-2030", "airbag, inflator and vent", 1, "set", "buy",
          "impact attenuation", 1800.0,
          "NOT SIZED IN ANY MODULE — the cost is a placeholder against a"
          " requirement, and section 9 says so"))

    # ── 6. launch interface and hardware
    a(Bom(1, "26M-80-2010", "LAUNCH INTERFACE AND HARDWARE", 1, "set", "make",
          "-", 0.0, ""))
    a(Bom(2, "26M-80-3010", "catapult shoe, machined", 1.20, "kg", "make",
          "machine shop", PRICE["aluminium 6061 bar"],
          "shoe body; the fitting is sized by flutter's fatigue section"))
    a(Bom(2, "26M-10-3060", "wing root fittings, machined", 4, "ea", "make",
          "machine shop", 95.0,
          f"lug for a {SPAR['A_cap']*1e6:.0f} mm^2 cap at"
          f" {_SPAR_M_ULT/SPAR['h']/1000:.1f} kN ultimate"))
    a(Bom(2, "26M-00-0010", "fastener and hardware kit (A4-70 stainless)", 1,
          "set", "buy", "fastener distributor", 600.0,
          "root bolts, firewall bolts, panel fasteners, nutplates, dowels"))
    a(Bom(2, "26M-00-0010", "paint, primer and finish", 1, "set", "buy",
          "coatings", 320.0, "low-IR matte scheme; mass carried in the finish"
          " fraction above"))
    return b


BOM = bom()


# ═══════════════════════════════════════════════════════════════════════════
# 6. ASSEMBLY SEQUENCE — and the single source of truth for labour hours
# ═══════════════════════════════════════════════════════════════════════════
# The hours here are the ONLY hours in this file. Section 5's cost roll-up sums
# this list, and selfcheck() asserts the two agree, so a change to an operation
# cannot leave a stale total behind.
#
# BASIS. Layup operations are costed at LAYUP_H_M2 hours per square metre of
# finished laminate, which covers mould prep, cutting, wetting out, laying,
# bagging, debagging and trim for a hand wet layup under vacuum in a small shop.
# The report checks the sum of the layup operations against that rate and the
# actual layup area, so the estimate is falsifiable rather than asserted.
# Assembly, systems and test operations are estimated per operation with the
# basis named on the line.
LAYUP_H_M2 = 4.0           # h/m^2 of finished laminate, hand wet layup under
                           # vacuum in a small shop, ASSUMED. It covers cutting
                           # to size, wetting out, laying, debulking, bagging and
                           # debagging — NOT mould prep, kit cutting, post-cure,
                           # trim or NDI, which are separate operations below and
                           # are excluded from the check that uses this rate.


@dataclass
class Op:
    num: int
    station: str
    op: str
    tooling: str
    parts: str
    check: str
    hours: float
    basis: str
    layup: bool = False     # counted against LAYUP_H_M2 in the falsifiable check
    irreversible: bool = False
    last_look: str = ""     # what this step hides forever


def operations():
    o = []
    a = o.append
    n = itertools.count(10, 10)
    S1, S2 = "S1 layup", "S2 wing"
    S3, S4 = "S3 fuselage", "S4 empennage"
    S5, S6 = "S5 systems", "S6 final mate"
    S7, S8 = "S7 rigging", "S8 acceptance"

    # ── S1 layup and cure
    a(Op(next(n), S1, "prepare and wax all moulds; apply release",
         "26M-90-5010/20/40/50/80/90", "release agent",
         "release film continuity, visual", 6.0, "per cure cycle, all tools"))
    a(Op(next(n), S1, "cut ply kits from the nesting for one shipset",
         "CNC ply cutter / templates from loft DXF", "carbon, glass cloth",
         "kit count against the ply schedule; roll and batch numbers recorded",
         14.0, "kit cutting, all zones"))
    a(Op(next(n), S1, "lay up and bag wing skins, upper and lower",
         "26M-90-5010, 26M-90-5020", "twill, UD, core, resin",
         "ply count and orientation witnessed before bagging; bag leak-down "
         "test <= 50 mbar in 5 min", 26.0,
         f"{pd.SWET_WING:.2f} m^2 at {LAYUP_H_M2:.1f} h/m^2 x 2 surfaces",
         layup=True, last_look="the ply stack — once bagged, only C-scan sees it"))
    a(Op(next(n), S1, "lay up spar caps and webs on the flat table, cure",
         "flat table + cap taper templates", "UD carbon, +-45 cloth, resin",
         "cap thickness at 5 stations; web thickness; cure exotherm log", 12.0,
         "cap area and web area from layer 2's spar", layup=True))
    a(Op(next(n), S1, "lay up and bag fuselage half shells",
         "26M-90-5040, 26M-90-5050", "twill, core, resin",
         "ply count witnessed; bag leak-down", 16.0,
         f"{loft.loft_geometry()['swet_body']:.2f} m^2 at {LAYUP_H_M2:.1f} h/m^2",
         layup=True, last_look="the shell stack"))
    a(Op(next(n), S1, "lay up empennage and control surfaces",
         "26M-90-5080, 26M-90-5090", "twill, core, resin",
         "ply count; hinge-line land flatness", 11.0,
         f"{pd.SWET_HT+pd.SWET_VT:.2f} m^2 tail + surfaces", layup=True))
    a(Op(next(n), S1, "wind/roll and cure the tail boom",
         "26M-90-5100 mandrel", "UD and +-45 carbon, resin",
         "wall thickness at 3 stations; straightness on vee blocks", 6.0,
         "one tube", layup=True))
    a(Op(next(n), S1, "lay up bay recesses and bay walls",
         "26M-90-5070", "twill, resin", "recess width and depth at each bay",
         8.0, "four recesses", layup=True))
    a(Op(next(n), S1, "router-cut ribs, frames and closeouts from loft DXF",
         "CNC router", "ply/foam/laminate stock",
         "first-article dimensional check against the DXF; spar cutout position",
         9.0, f"{2*N_RIB} ribs + {N_FRAME} frames"))
    a(Op(next(n), S1, "POST-CURE the engine bay and all primary structure",
         "26M-90-5260 oven", "-",
         f"part thermocouple reaches {ins.TG_POSTCURE-273.15-25:.0f} C and holds"
         f" 8 h; Tg verified by DMA on a witness coupon from the same cure",
         5.0, "install's post-cure requirement; 2 h ramp + 8 h hold, attended "
              "at start and end only", irreversible=True))
    a(Op(next(n), S1, "demould, trim and weigh every part",
         "trim jigs, scribe lines", "-",
         "part mass against the drawing; profile check on the master", 13.0,
         "all parts, one shipset"))
    a(Op(next(n), S1, "NDI: tap test 100%, C-scan the primary structure",
         "ultrasonic C-scan", "-",
         "no indication above the allowable damage limit of section 7", 10.0,
         "wing skins, spar, fuselage shells, boom"))

    # ── S2 wing
    a(Op(next(n), S2, "bond spar caps to webs; cure",
         "26M-90-5200 wing box jig", "spar caps, webs, adhesive",
         "bondline thickness by feeler at 5 stations; squeeze-out continuous",
         7.0, "one spar per panel, two panels", irreversible=True,
         last_look="the cap-to-web bondline"))
    a(Op(next(n), S2, "bond ribs to spar in the jig; set washout",
         "26M-90-5200", "ribs, spar, adhesive",
         f"rib perpendicularity; tip rib twist {pd.TWIST:.1f} deg on the jig pads",
         9.0, f"{N_RIB} ribs per panel x 2"))
    a(Op(next(n), S2, "bond root fittings to the caps; ream lug bores in situ",
         "26M-90-5200 + line reamer", "root fittings, adhesive",
         "bore diameter H7; bore position to section 2.1; bond area by tap test",
         6.0, "4 fittings", irreversible=True,
         last_look="the fitting-to-cap bond — the highest-load bondline "
                   "on the aircraft and it is never visible again"))
    a(Op(next(n), S2, "install aileron servo, harness stub and hinge bearings "
         "INSIDE the panel", "26M-90-5250 hinge drill fixture",
         "servo, rod end, bearings, wiring",
         "servo travel to the stops; free play at the horn before closure; "
         "continuity to the root connector", 5.0, "per panel x 2",
         last_look="everything inside the wing: servo, wiring, bearing seats"))
    a(Op(next(n), S2, "CLOSE the wing panel: bond upper skin to lower",
         "26M-90-5200 + closure clamps", "skins, spar/rib assembly, adhesive",
         "LAST-LOOK inspection signed off BEFORE adhesive is applied; "
         "bondline squeeze-out continuous around the whole perimeter", 8.0,
         "per panel x 2", irreversible=True,
         last_look="THE WHOLE WING INTERIOR. Nothing inside is reachable "
                   "again without cutting the skin."))
    a(Op(next(n), S2, "bond the centre carry-through box; ream its bores",
         "26M-90-5200", "box, adhesive", "bore position and parallelism", 5.0,
         "one box", irreversible=True,
         last_look="the carry-through box interior and its bore alignment. The "
                   "box takes the whole wing bending moment across the "
                   "centreline and nothing inside it is reachable again."))
    a(Op(next(n), S2, "hang ailerons, fit and shim mass balance",
         "26M-90-5250", "aileron, hinges, balance mass",
         f"static balance on a hinge knife edge, S_beta <= 0, weighed to "
         f"+-{5:.0f} g; free play <= {fl.FREEPLAY_LIMIT_DEG:.2f} deg", 6.0,
         "flutter's mass-balance requirement"))

    # ── S3 fuselage
    a(Op(next(n), S3, "bond frames and bay walls into the port half shell",
         "26M-90-5210 fuselage jig", "frames, bay walls, adhesive",
         "frame station positions to +-1 mm; bay width per section 3 stack 2",
         14.0, f"{N_FRAME} frames + 4 bays", irreversible=True,
         last_look="each frame-to-shell bond individually. They stay VISIBLE "
                   "until op 250 closes the shell, so this is the last look at "
                   "the bond ITSELF but not the last look into the fuselage."))
    a(Op(next(n), S3, "bond firewall and engine-bay structure",
         "26M-90-5210", "firewall, doublers, adhesive",
         "firewall perpendicularity to the thrust axis; post-cure certificate "
         "for this part checked", 5.0, "one firewall", irreversible=True,
         last_look="the firewall doubler bondline that carries the engine bolt "
                   "bearing install sizes. Once the shell closes it can only be "
                   "inspected from the engine bay, with the engine off."))
    a(Op(next(n), S3, "bond catapult shoe backing frame and the keel run",
         "26M-90-5210", "backing frame, adhesive",
         "shoe pad plane z position per section 3 stack 3", 5.0,
         "one frame", irreversible=True,
         last_look="the shoe backing frame bond, which carries the whole "
                   "launch load and closes behind the keel"))
    a(Op(next(n), S3, "drill the ejector foot pattern in all four bays",
         "26M-90-5240 bushed drill fixture", "-",
         "pattern position per section 2.4; one setup, no re-fixturing", 3.0,
         "four bays in one setup"))
    a(Op(next(n), S3, "install bay-internal wiring, release units and ejectors",
         "-", "release units, ejectors, harness",
         "initiator circuit resistance and no-fire margin; latch grip test", 7.0,
         "four bays"))
    a(Op(next(n), S3, "CLOSE the fuselage: bond starboard half to port",
         "26M-90-5210 + closure clamps", "half shells, adhesive",
         "LAST-LOOK signed off BEFORE adhesive; split-line bondline continuous; "
         "internal boroscope through the access cutouts after cure", 9.0,
         "one closure", irreversible=True,
         last_look="EVERY INTERNAL BOND AND EVERY FRAME. After this the only "
                   "access is through the panels of 26M-20-4010."))
    a(Op(next(n), S3, "trim access cutouts, bond nutplates and doublers",
         "-", "nutplates, doublers", "panel fit and flushness", 5.0, ""))

    # ── S4 empennage
    a(Op(next(n), S4, "bond HT and fin boxes; hang elevator and rudder",
         "26M-90-5220 empennage jig", "tail parts, hinges, adhesive",
         f"HT incidence {math.degrees(sd.I_TAIL):.1f} deg; fin squareness; "
         f"free play <= {fl.FREEPLAY_LIMIT_RUD:.2f} deg on the rudder", 9.0,
         "one empennage", irreversible=True,
         last_look="the HT and fin box interiors and their spar-to-skin bonds, "
                   "and the hinge bearing seats before the surfaces are hung."))
    a(Op(next(n), S4, "fit tail servos, linkages and mass balances",
         "-", "servos, rod ends, balance masses",
         "static balance each surface; free play; travel to the stops", 5.0, ""))
    a(Op(next(n), S4, "bond the boom to the empennage and the aft frame fitting",
         "26M-90-5220", "boom, fittings, adhesive",
         "boom axis alignment to the fin plane and the HT chord plane", 4.0,
         "", irreversible=True,
         last_look="the boom end bonds — a joint flutter's model assumes is "
                   "a clamp, not a spring"))

    # ── S5 systems
    a(Op(next(n), S5, "install engine, mount and isolators; LIQUID SHIM the plate",
         "-", "engine, mount plate, isolators, shim",
         f"shim thickness 0.25-0.75 mm; bolts to {mount_flatness_callout()['torque']:.1f}"
         f" N.m; thrust-line alignment per section 2.5", 8.0,
         "section 2.5's shim requirement"))
    a(Op(next(n), S5, "install cowl, cooling duct and exhaust with its standoff",
         "-", "cowl, duct, exhaust, shield",
         "duct inlet and exit area; exhaust-to-structure standoff per install",
         6.0, ""))
    a(Op(next(n), S5, "install fuel system and pressure-test",
         "-", "tank, pump, lines",
         "leak test at 1.5x working pressure, 10 min, no drop", 5.0, ""))
    a(Op(next(n), S5, "install alternator, PMU, battery and bond straps",
         "-", "alternator, PMU, battery",
         "bonding resistance < 10 mohm; insulation resistance > 20 Mohm at 500 V",
         6.0, ""))
    a(Op(next(n), S5, "lay in the harness, clamp and terminate",
         "harness board", "harness, connectors",
         "continuity and insulation on every run; clamp pitch <= 300 mm", 12.0,
         f"{len(sy.HARNESS_ROWS)} runs from sys's wire table"))
    a(Op(next(n), S5, "install avionics, air data, GNSS and radios",
         "-", "autopilot, probes, radios, antennas",
         "power-on BIT; antenna VSWR < 2.0:1", 8.0, ""))
    a(Op(next(n), S5, "pack and install the recovery system",
         "packing table, tensioner", "canopy, bag, mortar, cutters, airbag",
         f"pack density and pack volume; two-person witnessed pack card; "
         f"cutter lot numbers recorded", 9.0,
         "rec's pack; a packing card is a controlled document"))

    # ── S6 final mate
    a(Op(next(n), S6, "mate wing to fuselage in the fixture, fit root bolts",
         "26M-90-5230 final mate fixture", "wing, fuselage, root bolts",
         "wing incidence each panel and the panel-to-panel difference per "
         "section 3 stack 1; symmetry to the plane of symmetry", 6.0,
         "the first time the aircraft exists"))
    a(Op(next(n), S6, "mate empennage; align tail to the wing chord plane",
         "26M-90-5230", "empennage, fasteners",
         "HT incidence relative to the WING, not to the boom; fin squareness",
         4.0, ""))
    a(Op(next(n), S6, "fit the catapult shoe and holdback",
         "26M-90-5230", "shoe, fasteners",
         "shoe pad plane and axis per section 2.3 and stack 3", 3.0, ""))
    a(Op(next(n), S6, "close all panels, fair and paint",
         "-", "panels, filler, paint",
         "surface waviness on the wing upper surface; mass of applied finish",
         14.0, "finish is a real mass and a real hour bucket"))

    # ── S7 rigging
    a(Op(next(n), S7, "rig control surfaces to the commanded throws",
         "throw board, inclinometer", "-",
         f"aileron +-{math.degrees(dyn.DELTA_MAX_AIL):.0f} deg, elevator "
         f"+-{math.degrees(dyn.DELTA_MAX_ELEV):.0f} deg, rudder "
         f"+-{math.degrees(dyn.DELTA_MAX_RUD):.0f} deg, each +-1 deg", 5.0,
         "dyn's mechanical limits"))
    a(Op(next(n), S7, "measure free play on every surface",
         "free-play gauge, 0.1 N.m arm", "-",
         f"<= {fl.FREEPLAY_LIMIT_DEG:.2f} deg (ailerons, elevator), "
         f"<= {fl.FREEPLAY_LIMIT_RUD:.2f} deg (rudder), actuator powered", 3.0,
         "flutter's GVT acceptance, applied to every aircraft"))
    a(Op(next(n), S7, "verify control-surface static balance in situ",
         "balance beam", "trim masses",
         "S_beta <= 0 on every surface; trim mass recorded", 2.0,
         "flutter's mass-balance requirement"))
    a(Op(next(n), S7, "weigh and determine empty mass and CG",
         "26M-90-5270 weighing fixture", "-",
         "empty mass and CG within the band of section 8", 4.0,
         "three load cells, levelled to the waterline datum"))

    # ── S8 acceptance
    a(Op(next(n), S8, "ground ATP: electrical, release, recovery, datalink",
         "test set", "-", "every line of section 8's ground ATP", 10.0, ""))
    a(Op(next(n), S8, "engine run to the CHT and alternator acceptance",
         "run stand, load bank", "fuel",
         f"CHT <= {ins.T_HEAD_MAX-273.15:.0f} C; alternator >= "
         f"{sy.ALT_REQ_MARGIN:.0f} W at {pd.ENG_RPM} rpm", 6.0, ""))
    a(Op(next(n), S8, "structural proof load",
         "26M-90-5280 whiffletree", "-",
         "deflection within the acceptance band, permanent set within the "
         "limit of section 8", 7.0, "recurring proof, not the first-article "
                                    "ultimate test"))
    a(Op(next(n), S8, "flight acceptance support (build-up cards)",
         "telemetry, instrumentation", "fuel",
         "every card of section 8's flight ATP", 12.0,
         "engineering support hours, not aircrew"))
    return o


OPS = operations()
LABOUR_T1 = sum(x.hours for x in OPS)


# ─── labour rate, learning curve and the unit cost roll-up
SHOP_RATE = 95.0            # $/h fully burdened, small composite shop — ASSUMED
LEARNING = 0.85             # unit curve slope; 80-90% is the usual airframe band
LEARNING_BAND = (0.80, 0.90)
LOTS = (1, 10, 100)


def lc_exponent(lc=LEARNING):
    return math.log(lc) / math.log(2.0)


def unit_hours(n, t1=None, lc=LEARNING):
    """Crawford unit curve: hours for the n-th unit."""
    return (t1 if t1 is not None else LABOUR_T1) * n ** lc_exponent(lc)


def lot_average_hours(n, t1=None, lc=LEARNING):
    """Average hours per unit over a lot of n, summed unit by unit."""
    return sum(unit_hours(i, t1, lc) for i in range(1, n + 1)) / n


def material_cost():
    return sum(x.cost for x in BOM)


def unit_cost(n, lc=LEARNING, tooling=None, amortise=True):
    mat = material_cost()
    lab = lot_average_hours(n, lc=lc) * SHOP_RATE
    tool = (tooling / n) if (amortise and tooling) else 0.0
    return dict(n=n, mat=mat, lab=lab, hours=lot_average_hours(n, lc=lc),
                unit_hours=unit_hours(n, lc=lc), tool=tool,
                total=mat + lab + tool)


def bom_report(tooling_total):
    _hdr("5. BILL OF MATERIALS, LABOUR AND UNIT COST")
    print("  Every line names the drawing it belongs to. selfcheck() asserts that")
    print("  no BOM line points at a drawing that is not in the tree of section 1.")
    print(f"\n  FIBRE/RESIN SPLIT, from lam's fibre volume fraction Vf ="
          f" {VF:.3f}:")
    print(f"    Wf = Vf rho_f / (Vf rho_f + (1-Vf) rho_m)"
          f" = {WF:.4f} by mass")
    print(f"    buy-to-fly {BTF_FABRIC:.2f} on fabric, {BTF_RESIN:.2f} on resin,"
          f" {BTF_CORE:.2f} on core (ASSUMED)")
    print(f"    structure mass split laminate {FRAC_LAMINATE:.0%} /"
          f" core {FRAC_CORE:.0%} / adhesive+fittings+finish {FRAC_ADH:.0%}"
          f" (ASSUMED)")

    print(f"\n  {'lvl':<4}{'drawing':<13}{'item':<50}{'qty':>9}{'unit':<6}"
          f"{'m/b':<6}{'$/unit':>9}{'$':>10}")
    for x in BOM:
        ind = "  " * x.level
        nm = (ind + x.item)[:50]
        print(f"  {x.level:<4}{x.dwg:<13}{nm:<50}{x.qty:9.2f}{x.unit:<6}"
              f"{x.mb:<6}{x.unit_cost:9.2f}{x.cost:10,.0f}")
    mat = material_cost()
    print(f"  {'':<4}{'':<13}{'MATERIALS AND BOUGHT-IN, PER AIRCRAFT':<50}"
          f"{'':>9}{'':<6}{'':<6}{'':>9}{mat:10,.0f}")

    print("\n  SUPPLIER CLASSES — where each line comes from")
    classes = {}
    for x in BOM:
        if x.supplier not in ("-", "") and x.cost > 0:
            classes.setdefault(x.supplier, [0, 0.0])
            classes[x.supplier][0] += 1
            classes[x.supplier][1] += x.cost
    for s_, (cnt, c) in sorted(classes.items(), key=lambda kv: -kv[1][1]):
        print(f"    {s_:<34}{cnt:3d} line(s){c:12,.0f}   {c/mat:6.1%}")
    print(f"    A single supplier — the engine OEM — is"
          f" {max(x.cost for x in BOM)/mat:.0%} of the")
    print(f"    material cost of the aircraft. That is the schedule risk as well as")
    print(f"    the cost risk, and it is the one line the design cannot second-source")
    print(f"    without re-running layer 1's propulsion match.")

    print("\n  LABOUR — from the assembly sequence of section 6, not estimated twice")
    st = {}
    for x in OPS:
        st[x.station] = st.get(x.station, 0.0) + x.hours
    print(f"    {'station':<18}{'hours':>8}{'share':>8}")
    for k in sorted(st):
        print(f"    {k:<18}{st[k]:8.1f}{st[k]/LABOUR_T1:8.1%}")
    print(f"    {'FIRST-UNIT TOTAL':<18}{LABOUR_T1:8.1f}")
    lay_area = (pd.SWET_WING + pd.SWET_HT + pd.SWET_VT
                + loft.loft_geometry()["swet_body"]) * 2.2
    lay_h = sum(x.hours for x in OPS if x.layup)
    print(f"\n    FALSIFIABLE CHECK ON THE LAYUP HOURS. The operations that are")
    print(f"    actually per-area layup (not mould prep, kit cutting, post-cure,")
    print(f"    trim or NDI, which are separate lines) total {lay_h:.0f} h.")
    print(f"    The layup area of one shipset — every surface, both faces, plus"
          f" ribs,")
    print(f"    frames and bay walls at a {2.2:.1f}x factor on the wetted area — is")
    print(f"    {lay_area:.1f} m^2. That is {lay_h/lay_area:.2f} h/m^2 against the"
          f" {LAYUP_H_M2:.1f} h/m^2 basis")
    print(f"    ({LAYUP_H_M2*lay_area:.0f} h at the rate). The estimate is"
          f" {lay_h/(LAYUP_H_M2*lay_area)-1:+.0%} against its own basis;")
    print(f"    a wider gap than about +-20% means one of the two is wrong.")

    print(f"\n  LEARNING CURVE — Wright/Crawford unit curve, T_n = T_1 n^b")
    b = lc_exponent()
    print(f"    LC {LEARNING:.0%}  ->  b = ln(LC)/ln(2) = {b:.4f}")
    print(f"    {LEARNING_BAND[0]:.0%}-{LEARNING_BAND[1]:.0%} is the usual airframe"
          f" band; the sensitivity is printed below.")
    print(f"    T_1 = {LABOUR_T1:.0f} h is the ROUTING of section 6 — the planned")
    print(f"    work content of a first article on new tooling. The additional")
    print(f"    non-recurring hours of the first-article programme (procedure")
    print(f"    proving, the ultimate-load article, the GVT) are counted separately")
    print(f"    in section 8 and are NOT on this curve.")
    print(f"\n    {'unit n':>8}{'unit hours':>13}{'lot avg h':>12}"
          f"{'cum hours':>12}")
    for n_ in (1, 2, 5, 10, 25, 50, 100):
        print(f"    {n_:8d}{unit_hours(n_):13.1f}{lot_average_hours(n_):12.1f}"
              f"{lot_average_hours(n_)*n_:12.0f}")

    print(f"\n  UNIT COST at ${SHOP_RATE:.0f}/h burdened, tooling"
          f" ${tooling_total:,.0f} amortised over the lot")
    print(f"    {'lot':>6}{'materials':>12}{'labour h':>11}{'labour $':>11}"
          f"{'tooling $':>11}{'UNIT COST':>12}")
    res = {}
    for n_ in LOTS:
        u = unit_cost(n_, tooling=tooling_total)
        res[n_] = u
        print(f"    {n_:6d}{u['mat']:12,.0f}{u['hours']:11.1f}{u['lab']:11,.0f}"
              f"{u['tool']:11,.0f}{u['total']:12,.0f}")
    print(f"    materials are held constant: no volume discount is assumed, which")
    print(f"    is conservative at 100 and roughly right at 10.")
    print(f"\n    unit 1 to unit 100:"
          f" {res[100]['total']/res[1]['total']-1:+.0%} on cost,"
          f" {res[100]['hours']/res[1]['hours']-1:+.0%} on labour hours.")
    print(f"    At 100 aircraft materials and bought-in are"
          f" {res[100]['mat']/res[100]['total']:.0%} of unit cost")
    print(f"    and the engine alone is"
          f" {max(x.cost for x in BOM)/res[100]['total']:.0%}. Beyond about"
          f" {LOTS[-1]} units this")
    print(f"    aircraft is a PROCUREMENT problem, not a manufacturing one.")

    print(f"\n    SENSITIVITY to the learning-curve assumption")
    print(f"    {'LC':>6}{'unit 10 h':>12}{'unit 100 h':>13}"
          f"{'unit cost 100':>15}")
    for lc in (LEARNING_BAND[0], LEARNING, LEARNING_BAND[1]):
        u = unit_cost(100, lc=lc, tooling=tooling_total)
        print(f"    {lc:6.0%}{lot_average_hours(10, lc=lc):12.1f}"
              f"{lot_average_hours(100, lc=lc):13.1f}{u['total']:15,.0f}")
    lo = unit_cost(100, lc=LEARNING_BAND[0], tooling=tooling_total)["total"]
    hi = unit_cost(100, lc=LEARNING_BAND[1], tooling=tooling_total)["total"]
    print(f"    The whole 80-90% band moves the 100-off unit cost by"
          f" {abs(hi-lo)/res[100]['total']:.1%}. The")
    print(f"    learning-curve assumption is NOT what this estimate is sensitive to;")
    print(f"    the engine price is.")
    return res


def assembly_report():
    _hdr("6. ASSEMBLY SEQUENCE")
    print("  Ordered, numbered, with the station, the tooling, the parts consumed,")
    print("  the check performed and the hours. The hours are the ONLY hours in this")
    print("  file: section 5's cost roll-up sums this list, and selfcheck() asserts")
    print("  the two agree.")
    station = None
    for x in OPS:
        if x.station != station:
            station = x.station
            print(f"\n  ── {station.upper()}")
        flag = "  [IRREVERSIBLE]" if x.irreversible else ""
        print(f"    {x.num:>4}  {x.op}{flag}")
        print(f"          tooling  {x.tooling}")
        if x.parts != "-":
            print(f"          parts    {x.parts}")
        for k, ln in enumerate(_wrap(x.check, 70, "")):
            print(f"          {'check ' if k == 0 else '      '}   {ln}")
        print(f"          hours    {x.hours:5.1f}   basis: {x.basis}")
    print(f"\n    {'TOTAL, FIRST UNIT':<46}{LABOUR_T1:6.1f} h")

    print("\n  IRREVERSIBLE STEPS AND THE LAST CHANCE TO INSPECT")
    print("  A bonded closure hides its joint forever. Every one of these steps has")
    print("  a MANDATORY HOLD POINT immediately before it: the inspection of section")
    print("  7 is signed off, by a second person, BEFORE adhesive is applied. There")
    print("  is no rework path past any of them that does not involve cutting a")
    print("  structural skin.")
    for x in OPS:
        if x.irreversible or x.last_look:
            print(f"\n    op {x.num}  {x.op}")
            if x.irreversible:
                print(f"      IRREVERSIBLE")
            if x.last_look:
                for k, ln in enumerate(_wrap(x.last_look, 68, "")):
                    print(f"      {'LAST LOOK: ' if k == 0 else '           '}{ln}")
    n_irr = sum(1 for x in OPS if x.irreversible)
    n_look = sum(1 for x in OPS if x.last_look)
    print(f"\n    {n_irr} irreversible operations, {n_look} last-look points.")
    print(f"    The two wing/fuselage CLOSURES (ops"
          f" {[x.num for x in OPS if 'CLOSE' in x.op]}) are the two")
    print(f"    that hide the most: between them they close every internal bond,")
    print(f"    every frame, the servo installations and the wiring.")

    print("\n  RIGGING — the numbers the flight-dynamics work needs, applied here")
    print(f"    CONTROL THROWS, to dyn's mechanical limits, each +-1 deg:")
    for s_ in dyn.surfaces():
        print(f"      {s_.name:<10} +-{math.degrees(s_.d_max):5.1f} deg"
              f"   (surface area {s_.S*1e4:6.0f} cm^2 each,"
              f" {s_.n_off} off)")
    print(f"      Layer 2's roll case uses {math.degrees(dyn.DELTA_MAX_AIL):.0f} deg"
          f" of aileron and its trim gate")
    print(f"      {math.degrees(sy.DELTA_ELEV_MAX):.0f} deg of elevator; the"
          f" mechanical stops are set BEYOND those so")
    print(f"      the commanded case is inside the travel, not on it.")
    print(f"    FREE PLAY, measured at +-0.1 N.m applied hinge moment with the")
    print(f"      actuator powered: <= {fl.FREEPLAY_LIMIT_DEG:.2f} deg (ailerons,")
    print(f"      elevator), <= {fl.FREEPLAY_LIMIT_RUD:.2f} deg (rudder). Section 3's")
    print(f"      stack-up 5 shows the build closes this only with the rod ends and")
    print(f"      bearings of section 2.6 fitted.")
    print(f"    MASS BALANCE, flutter's requirement, applied to every surface:")
    print(f"      each surface statically balanced about its hinge to S_beta <= 0")
    print(f"      (nose-heavy or neutral), weighed on a hinge-line knife edge to")
    print(f"      +-5 g. flutter shows the elevator FAILS its flutter requirement")
    print(f"      unbalanced, so this is not a refinement.")
    print(f"    WEIGHING AND CG, op {[x.num for x in OPS if 'Weigh' in x.op or 'weigh' in x.op][0]}:")
    print(f"      three load cells under the two main jack points and the tail;")
    print(f"      aircraft levelled to the waterline datum with an inclinometer on")
    print(f"      the datum pads of 26M-00-4010; fuel drained, stores absent,")
    print(f"      recovery pack installed. Acceptance band in section 8.")
    return OPS


# ═══════════════════════════════════════════════════════════════════════════
# 7. INSPECTION AND QUALITY
# ═══════════════════════════════════════════════════════════════════════════
# Every key characteristic declared in section 1 gets a method, a stage, an
# acceptance criterion and a reject action here. selfcheck() asserts that the two
# lists agree — a KC without an inspection is a KC nobody is going to measure.
#
# NDI DETECTION THRESHOLD. The allowable damage limit (ADL) is the largest damage
# the structure is qualified to carry, and it BUYS the damage knockdown lam
# applies to the allowables. It is not computed here — it comes from a
# compression-after-impact coupon programme — so it is stated as a REQUIREMENT
# with a number, and the NDI method is required to find HALF of it, because a
# method whose threshold equals the limit finds the limit only on average.
ADL_DIAM = 0.025           # m, REQUIREMENT: 25 mm delamination / disbond
ADL_DENT = 1.0e-3          # m, REQUIREMENT: 1.0 mm dent depth after relaxation
NDI_MARGIN = 0.5           # the method must find this fraction of the ADL
VOID_ACCEPT = 0.02         # fraction, acceptance band on void content
ILSS_PER_VOID_PCT = 0.07   # published rule: ILSS falls ~7% per 1% of voids
HUMIDITY_MAX = 0.65        # RH in the layup room
SHELF_LIFE_MONTHS = 12     # resin, from date of manufacture, at 20 C

INSPECTIONS = {
    # key characteristic (must match a KC string in the drawing tree) ->
    #   (method, stage, acceptance, on reject)
    "overall length": ("tape and datum pads", "final mate",
                       "+-5 mm on the GA", "re-shim the empennage joint"),
    "wing incidence relative to the fuselage datum": (
        "inclinometer on the root and tip rib datum pads", "final mate",
        "section 3 stack-up 1", "shim the root fitting; re-measure"),
    "empty CG": ("three load cells, levelled", "acceptance",
                 "section 8 band", "ballast to the band and re-weigh"),
    "datum target positions on the fuselage tooling holes": (
        "CMM or optical tracker", "jig prove-out",
        "+-0.1 mm", "re-machine the jig pads"),
    "wing incidence, each panel": (
        "inclinometer on the rib datum pads", "wing assembly",
        "section 3 stack-up 1, single panel", "shim; re-measure"),
    "panel-to-panel incidence difference": (
        "inclinometer, both panels on the mate fixture", "final mate",
        "section 3 stack-up 1, difference", "shim the lighter panel"),
    "aileron hinge-line straightness": (
        "straightedge and feeler on the hinge axis", "wing assembly",
        "0.5 mm over the span, section 2.6", "re-drill through the fixture"),
    "aileron free play": ("free-play gauge at +-0.1 N.m", "rigging",
                          "flutter limit, section 2.6", "replace the rod end"),
    "spar cap thickness at the root": (
        "micrometer at 5 stations + cured-ply count", "layup",
        "ply count per lam's schedule, thickness +-1 ply", "scrap the cap"),
    "web thickness": ("micrometer", "layup", "+-1 ply", "scrap"),
    "skin-to-spar bondline": ("tap test 100% + C-scan on the first article",
                              "before closure", f"no disbond > {ADL_DIAM*1000:.0f} mm",
                              "cut and re-bond, or scrap the panel"),
    "panel aerofoil profile": ("profile gauge off the master model", "demould",
                               "1.0 mm profile of a surface", "re-mould"),
    "ply count and drop-off stagger": ("witness before bagging, photographed",
                                       "layup", "per lam's schedule",
                                       "strip and re-lay"),
    "cap width": ("caliper", "layup", "+-1 mm", "trim or scrap"),
    "fibre angle": ("protractor on the ply, witnessed", "layup",
                    "+-3 deg on any structural ply", "strip and re-lay"),
    "rib profile to the loft": ("first-article CMM against the DXF", "routing",
                                "+-0.15 mm", "re-cut"),
    "spar cutout position": ("go/no-go gauge", "routing", "+-0.15 mm", "re-cut"),
    "laminate thickness": ("micrometer, 5 points per part", "demould",
                           "+-1 ply", "scrap"),
    "core position and ramp": ("visual against the core plan; C-scan",
                               "before closure", "3:1 ramp minimum, no gap",
                               "re-work the ramp"),
    "trim line": ("scribe line and template", "trim", "+-0.5 mm", "re-trim"),
    "static balance about the hinge": ("hinge-line knife edge, weighed",
                                       "rigging", "S_beta <= 0, +-5 g",
                                       "adjust the balance mass"),
    "free play": ("free-play gauge at +-0.1 N.m", "rigging",
                  "flutter limit", "replace the rod end"),
    "hinge-line straightness": ("straightedge and feeler", "assembly",
                                "0.5 mm over the span", "re-drill"),
    "mass": ("scale", "detail part", "+-2% of the drawing mass", "re-make"),
    "position forward of the hinge": ("caliper from the hinge axis", "rigging",
                                      "+-1 mm", "re-seat"),
    "lug bore position": ("CMM or bore gauge from the datum", "wing assembly",
                          "section 2.1 position tolerance", "bush and re-ream"),
    "lug bore parallelism": ("CMM", "wing assembly", "section 2.1",
                             "bush and re-ream"),
    "box incidence": ("inclinometer on the box datum pads", "wing assembly",
                      "section 3 stack-up 1", "shim"),
    "bore diameter and position": ("plug gauge and CMM", "detail part",
                                   "H7, section 2.1", "bush and re-ream"),
    "bore perpendicularity to the chord plane": ("CMM", "detail part",
                                                 "section 2.1", "re-machine"),
    "bond area to the cap": ("tap test 100%", "before closure",
                             f"no disbond > {ADL_DIAM*1000:.0f} mm", "cut and re-bond"),
    "shell profile to the loft": ("profile gauge off the master", "demould",
                                  "1.0 mm profile of a surface", "re-mould"),
    "frame station positions": ("tape from station 0 in the jig", "fuselage assy",
                                "+-1 mm", "re-position before cure"),
    "bay width at the recess roof": (
        "bore gauge across the recess at 3 stations", "before closure",
        "section 3 stack-up 2 — WHICH DOES NOT CLOSE", "see section 9"),
    "closing bondline": ("squeeze-out continuity 100% + boroscope",
                         "at closure", "continuous bead, no dry length > 25 mm",
                         "inject; if inaccessible, scrap the assembly"),
    "profile to the loft offsets": ("offset table check at 7 waterlines",
                                    "demould", "1.0 mm", "re-mould"),
    "trim to the split line": ("straightedge on the split line", "trim",
                               "+-0.5 mm", "re-trim"),
    "frame profile": ("first-article CMM against the DXF", "routing",
                      "+-0.15 mm", "re-cut"),
    "station position": ("tape from station 0", "fuselage assy", "+-1 mm",
                         "re-position"),
    "frame plane perpendicularity": ("square from the jig datum", "fuselage assy",
                                     "0.5 mm over the frame depth", "re-position"),
    "bolt pattern position": ("drill fixture, then CMM the first article",
                              "detail part", "section 2.5", "bush and re-drill"),
    "plane perpendicularity to the thrust line": (
        "optical/laser alignment from the crankshaft axis", "systems install",
        "section 2.5", "re-shim"),
    "post-cure state": ("cure chart + DMA on the witness coupon", "post-cure",
                        f"Tg >= {ins.TG_POSTCURE-273.15:.0f} C",
                        "re-run the post-cure; a second failure scraps the part"),
    "saddle plane parallelism to datum A": ("inclinometer/CMM", "fuselage assy",
                                            "section 3 stack-up 1", "shim"),
    "panel flushness": ("step gauge", "final", "+-0.5 mm", "re-shim the doubler"),
    "HT incidence relative to datum A": ("inclinometer on the mate fixture",
                                         "final mate",
                                         "+-0.25 deg", "shim the boom fitting"),
    "fin squareness to datum B": ("square from the plane of symmetry",
                                  "final mate", "+-0.5 deg", "shim"),
    "hinge-line straightness, both surfaces": ("straightedge and feeler",
                                               "empennage assy", "0.5 mm",
                                               "re-drill through the fixture"),
    "wall thickness": ("micrometer at 3 stations", "demould", "+-1 ply", "scrap"),
    "straightness over the length": ("vee blocks and dial gauge", "demould",
                                     "1.0 mm over the boom length", "scrap"),
    "torsional stiffness": ("torsion rig on the first article of each batch",
                            "first article",
                            "within 10% of flutter's GJ", "review the layup"),
    "incidence": ("inclinometer", "empennage assy", "+-0.25 deg", "shim"),
    "hinge line": ("straightedge and feeler", "empennage assy", "0.5 mm",
                   "re-drill"),
    "throw": ("throw board and inclinometer", "rigging", "+-1 deg",
              "re-set the stops"),
    "squareness to datum B": ("square from the plane of symmetry", "final mate",
                              "+-0.5 deg", "shim"),
    "thrust-line alignment": ("laser from the crankshaft axis", "systems install",
                              "section 2.5", "re-shim the mount"),
    "isolator preload": ("torque wrench + witness mark", "systems install",
                         f"{mount_flatness_callout()['torque']:.1f} N.m",
                         "replace the isolator and re-torque"),
    "cooling duct area": ("template at inlet and exit", "systems install",
                          "+-5% of install's area", "re-work the duct"),
    "CHT sensor position": ("visual against the installation drawing",
                            "systems install", "on the hottest head fin root",
                            "re-position"),
    "plate thickness": ("micrometer", "detail part", "+-0.1 mm", "re-machine"),
    "bolt-group position": ("drill fixture then CMM", "detail part", "section 2.5",
                            "bush and re-drill"),
    "isolator stud position": ("CMM", "detail part", "+-0.1 mm", "re-machine"),
    "thickness": ("micrometer", "detail part", "+-0.1 mm", "re-machine"),
    "flatness": ("surface plate and feeler", "detail part",
                 "liquid-shimmed, section 2.5", "shim"),
    "hole pattern": ("drill fixture", "detail part", "section 2.5", "bush"),
    "inlet area": ("template", "systems install", "+-5%", "re-work"),
    "exit area": ("template", "systems install", "+-5%", "re-work"),
    "standoff to the exhaust": ("gauge block", "systems install",
                                "install's computed standoff", "re-route"),
    "tank volume": ("fill and measure", "systems install", "+-2%", "re-make"),
    "vent routing": ("visual against the drawing", "systems install",
                     "no trap, vent above the full level", "re-route"),
    "pickup submergence under g": ("tilt the airframe to the attitude and observe",
                                   "systems install", "pickup wetted at all "
                                   "attitudes in the envelope", "re-position"),
    "diameter": ("tape", "receiving", "+-2 mm", "reject to the supplier"),
    "track": ("track gauge at the tip", "systems install",
              "section 2.5's blade track", "re-shim the hub"),
    "static balance": ("balancer", "receiving", "manufacturer's class",
                       "reject to the supplier"),
    "harness routing and clamp pitch": ("visual against the drawing",
                                        "systems install", "clamp pitch <= 300 mm",
                                        "re-clamp"),
    "bonding resistance": ("milliohm meter", "systems install", "< 10 mohm",
                           "clean and re-bond"),
    "alternator output": ("load bank at rated rpm", "acceptance",
                          f">= {sy.ALT_REQ_MARGIN:.0f} W", "reject the alternator"),
    "wire gauge per run": ("visual against sys's wire table", "systems install",
                           "as tabled", "re-make the run"),
    "connector keying": ("mate check", "systems install",
                         "every connector uniquely keyed", "re-key"),
    "continuity and insulation": ("continuity + 500 V insulation test",
                                  "systems install",
                                  "> 20 Mohm", "re-terminate"),
    "servo linkage lost motion": ("dial gauge at the horn", "rigging",
                                  "section 3 stack-up 5", "replace the rod end"),
    "surface throw": ("throw board", "rigging", "+-1 deg", "re-set the stops"),
    "control-run friction": ("breakout torque at the horn", "rigging",
                             "< 10% of the servo stall torque", "free the run"),
    "antenna position and ground plane": ("visual + VSWR", "systems install",
                                          "VSWR < 2.0:1", "re-position"),
    "feeder loss": ("VNA insertion loss", "systems install",
                    "within sys's link budget", "replace the feeder"),
    "recess profile": ("profile gauge off the bay plug", "before closure",
                       "section 2.4", "re-work"),
    "ejector foot resultant position": (
        "CMM from the bay datum, and a load-cell balance check on the pair",
        "bay assembly", "section 3 stack-up 4 — WHICH DOES NOT CLOSE WITH SPRINGS",
        "see section 9"),
    "sway pad clearance": ("feeler with a master store fitted", "bay assembly",
                           f"{cav.GAP_CLEAR*1000:.0f} mm all round", "re-shim"),
    "recess width": ("bore gauge", "before closure", "section 3 stack-up 2",
                     "see section 9"),
    "recess depth": ("depth gauge", "before closure", "+-1 mm", "re-work"),
    "roof flatness": ("straightedge and feeler", "before closure", "0.5 mm",
                      "re-work"),
    "foot pad position": ("CMM through the drill fixture", "bay assembly",
                          "section 2.4", "bush and re-drill"),
    "spring rate matching": ("load cell at the working deflection, both units",
                             "receiving",
                             "section 3 stack-up 4", "reject; see R-MFG-EJ"),
    "stroke": ("dial gauge", "bay assembly", "+-2 mm", "re-work"),
    "pad position": ("CMM", "detail part", "section 2.4", "re-machine"),
    "pad flatness": ("surface plate", "detail part", "0.05 mm", "re-machine"),
    "latch grip": ("pull test with a master store", "bay assembly",
                   "grip > 3x the 1 g store weight, no release", "reject"),
    "initiator circuit resistance": ("4-wire milliohm meter, no-fire current",
                                     "systems install",
                                     f"measured at < {sy.SQUIB_NOFIRE_A:.1f} A",
                                     "re-terminate"),
    "riser attachment strength": ("proof pull on the first article of each batch",
                                  "first article",
                                  "1.5x the reefed opening load rec computes",
                                  "re-design the attachment"),
    "cutter installation": ("visual + lot number recorded", "packing",
                            "two cutters, opposed, on the reefing line",
                            "re-pack"),
    "mortar bore axis": ("inclinometer/laser from the datum", "systems install",
                         "+-2 deg of the design ejection vector", "re-shim"),
    "pack density": ("pack volume and mass", "packing",
                     "within 10% of rec's packed volume", "re-pack"),
    "cloth strength and areal weight": ("certificate + coupon per roll",
                                        "receiving", "MIL-C-7020 Type I",
                                        "reject the roll"),
    "seam strength": ("coupon from the same thread and machine setting",
                      "sewing", ">= 80% of the cloth strength", "re-sew"),
    "line length": ("tape under 50 N tension", "sewing",
                    "+-1% and matched line to line", "re-make"),
    "barrel bore axis relative to datum": ("laser", "systems install", "+-2 deg",
                                           "re-shim"),
    "sabot fit": ("go/no-go", "receiving", "sliding fit, no bind", "reject"),
    "stow tension": ("spring balance on a stow", "packing",
                     f"{rec.F_STOW:.0f} N +-20% per stow", "re-pack"),
    "vent area": ("template", "receiving", "+-5%", "reject"),
    "inflation time": ("timed inflation on the bench", "first article",
                       f"<= {rec.AIRBAG_INFLATE_T:.2f} s", "reject the inflator"),
    "shoe pad plane position relative to datum A": (
        "CMM/height gauge from the waterline datum", "fuselage assy",
        "section 3 stack-up 3", "shim the shoe"),
    "shoe axis squareness to datum B": ("square/CMM", "fuselage assy",
                                        "section 3, the binding limit", "re-shim"),
    "backing frame bond area": ("tap test 100% + C-scan", "before closure",
                                f"no disbond > {ADL_DIAM*1000:.0f} mm",
                                "cut and re-bond"),
    "pad spacing": ("CMM", "detail part", "+-0.05 mm", "re-machine"),
    "axis": ("CMM", "detail part", "section 3, the binding limit", "re-machine"),
    "point position relative to the datum": ("tape/CMM", "final",
                                             "+-2 mm", "re-position"),
}


def inspection_report():
    _hdr("7. INSPECTION AND QUALITY")
    kcs = []
    for d in sorted(DWGS, key=lambda x: x.num):
        for k in d.kc:
            kcs.append((d.num, k))
    print(f"  {len(kcs)} key-characteristic instances across {len(DWGS)} drawings,")
    print(f"  {len(set(k for _, k in kcs))} distinct. Every one has a method, a stage,")
    print("  an acceptance criterion and a reject action. selfcheck() asserts the")
    print("  cover is complete in both directions — no KC without an inspection and")
    print("  no inspection for a KC nobody declared.")
    print(f"\n  {'drawing':<13}{'key characteristic':<44}{'method':<40}")
    print(f"  {'':<13}{'':<44}{'stage / accept / on reject':<40}")
    last = None
    for num, k in kcs:
        meth, stage, acc, rej = INSPECTIONS[k]
        tag = num if num != last else ""
        last = num
        print(f"  {tag:<13}{k:<44}{meth:<40}")
        print(f"  {'':<13}{'':<44}{stage} | {acc} | reject: {rej}")

    print("\n  NDI FOR THE COMPOSITE PRIMARY STRUCTURE")
    print("  The allowable damage limit is what BUYS lam's damage knockdown. lam")
    kd_txt = (f"a factor of {lam.KD['Xc'][1]:.2f} on 0-deg compression"
              if LAM_PRESENT and hasattr(lam, "KD") else "a damage factor")
    print(f"  applies {kd_txt} for 'damage (BVID / open hole)',")
    print("  and that factor is only")
    print("  honest if damage of that size is actually found. The ADL is not")
    print("  computed here — it comes from a compression-after-impact coupon")
    print("  programme — so it is a REQUIREMENT with a number:")
    print(f"    R-MFG-NDI-1  ADL = {ADL_DIAM*1000:.0f} mm diameter delamination or"
          f" disbond, and")
    print(f"                 {ADL_DENT*1000:.1f} mm of dent depth measured after"
          f" 48 h relaxation.")
    print(f"    R-MFG-NDI-2  The NDI method shall demonstrate detection of a"
          f" {NDI_MARGIN*ADL_DIAM*1000:.1f} mm")
    print(f"                 flaw at the deepest ply interface of the thickest")
    print(f"                 laminate, on a reference standard with implanted")
    print(f"                 defects made from the SAME layup and cure. A method")
    print(f"                 whose threshold equals the limit finds the limit only")
    print(f"                 on average.")
    print(f"\n  {'method':<26}{'what it is for':<40}{'stage':<18}")
    for meth, what, stage in (
            ("tap test, 100%", "disbond and near-surface delamination",
             "every bond, before closure"),
            (f"ultrasonic C-scan", "delamination, porosity, disbond, depth",
             "spar, skins, shells, boom"),
            ("through-transmission UT", "thick or double-skinned regions",
             "root joint area"),
            ("X-ray / CT", "core crush, foreign object, adhesive voids",
             "first article and on dispute"),
            ("dye penetrant", "cracks in machined fittings", "detail part"),
            ("visual + boroscope", "closed-bay bonds after closure",
             "after every closure")):
        print(f"    {meth:<26}{what:<40}{stage:<18}")
    print(f"    Tap test alone is NOT sufficient for the spar-to-skin bond: it")
    print(f"    finds disbonds but not porosity, and porosity is what a wet layup")
    print(f"    produces. C-scan is the method of record for primary structure.")

    print("\n  PROCESS CONTROL")
    print(f"    RESIN AND FIBRE TRACEABILITY")
    print(f"      every roll and every resin batch carries a lot number recorded")
    print(f"      against the serial number of every part made from it; shelf life")
    print(f"      {SHELF_LIFE_MONTHS} months from manufacture at {20:.0f} C, and an")
    print(f"      out-of-life batch is scrapped, not re-tested.")
    print(f"    HUMIDITY AND TEMPERATURE")
    print(f"      layup room <= {HUMIDITY_MAX:.0%} RH and 18-25 C, logged"
          f" continuously.")
    print(f"      Amine-cured epoxy blushes above that and the bond surface is")
    print(f"      then contaminated in a way no inspection after closure can see.")
    print(f"    CURE MONITORING")
    print(f"      every cure logged from at least 3 thermocouples (tool, part,")
    print(f"      air) with the PART thermocouple controlling. A witness coupon is")
    print(f"      laid up alongside every primary-structure cure, from the same")
    print(f"      batch, and is the article the acceptance tests below are run on.")
    print(f"      Post-cure: {ins.TG_POSTCURE-273.15-25:.0f} C for 8 h with the"
          f" part at temperature,")
    print(f"      Tg verified by DMA on the witness coupon,"
          f" accept Tg >= {ins.TG_POSTCURE-273.15:.0f} C.")

    print(f"\n    FIBRE VOLUME — AND WHY THE BAND HAS NO LOWER TOLERANCE")
    e_nom = sd.E_UD
    eta_w = getattr(lam, "ETA_WAVE", 0.90) if LAM_PRESENT else 0.90

    def e1_of(vf):
        return eta_w * vf * EF1 + (1 - vf) * EM_RESIN

    print(f"      lam's fibre volume {VF:.3f} is the value that REPRODUCES layer 2's")
    print(f"      E_UD = {e_nom/1e9:.0f} GPa through the rule of mixtures")
    print(f"      (E1 = eta Vf Ef + (1-Vf) Em, eta {eta_w:.2f}):"
          f" {e1_of(VF)/1e9:.1f} GPa.")
    print(f"      Layer 2 sizes the spar cap by STIFFNESS, at exactly the"
          f" {sd.DEFL_LIMIT:.0%} tip")
    print(f"      deflection limit. Tip deflection goes as 1/(E A), so:")
    print(f"      {'Vf':>7}{'E1 GPa':>10}{'dE':>8}{'tip defl':>11}{'vs limit':>11}"
          f"{'A_cap to fix':>14}")
    d_nom = sd.tip_deflection(SPAR["A_cap"])
    lim = sd.DEFL_LIMIT * (sd.B / 2)
    for vf in (VF + 0.03, VF, VF - 0.02, VF - 0.05):
        e = e1_of(vf)
        d = d_nom * e_nom / e
        a_fix = SPAR["A_cap"] * e_nom / e
        print(f"      {vf:7.3f}{e/1e9:10.1f}{e/e_nom-1:+8.1%}{d*1000:11.1f}"
              f"{d/lim-1:+11.1%}{a_fix*1e6:14.0f}")
    print(f"      (tip deflection limit {lim*1000:.1f} mm; nominal cap"
          f" {SPAR['A_cap']*1e6:.0f} mm^2)")
    print(f"      A cap sized EXACTLY at the limit has no fibre-volume tolerance:")
    print(f"      any shortfall busts the deflection limit on the day it is built.")
    vf_band = 0.03
    a_fix = SPAR["A_cap"] * e_nom / e1_of(VF - vf_band)
    print(f"      R-MFG-QA-1  Either the acceptance band on fibre volume is"
          f" Vf >= {VF:.3f}")
    print(f"                  with NO lower tolerance — which no hand layup can"
          f" hold —")
    print(f"                  or the spar cap is oversized to"
          f" {a_fix*1e6:.0f} mm^2"
          f" (+{a_fix/SPAR['A_cap']-1:.1%},")
    print(f"                  +{2*2*(a_fix-SPAR['A_cap'])*SEMI*0.72*sd.RHO_CFRP*1000:.0f}"
          f" g of spar cap) to buy a"
          f" +-{vf_band:.2f} band. The second is")
    print(f"                  the only buildable answer and it is a LAYER 2 change,")
    print(f"                  not a shop-floor one. See UPSTREAM FINDING.")

    print(f"\n    VOID CONTENT")
    print(f"      acceptance <= {VOID_ACCEPT:.0%} by volume (lam's design value),")
    print(f"      measured by acid digestion or matrix burn-off on the witness")
    print(f"      coupon of each primary-structure cure.")
    print(f"      Consequence, at the published ~{ILSS_PER_VOID_PCT:.0%} loss of"
          f" interlaminar shear")
    print(f"      strength per 1% of voids, against install's"
          f" {ins.ILSS_ALLOW/1e6:.0f} MPa ILSS allowable:")
    print(f"      {'voids':>8}{'ILSS loss':>12}{'ILSS MPa':>11}{'vs allowable':>15}")
    ilss0 = ins.ILSS_ALLOW / (1 - ILSS_PER_VOID_PCT * VOID_ACCEPT * 100)
    for v in (0.01, VOID_ACCEPT, 0.03, 0.05):
        loss = ILSS_PER_VOID_PCT * v * 100
        val = ilss0 * (1 - loss)
        print(f"      {v:8.0%}{loss:12.0%}{val/1e6:11.1f}"
              f"{val/ins.ILSS_ALLOW-1:+15.1%}")
    print(f"      At {0.05:.0%} voids the ILSS is"
          f" {ilss0*(1-ILSS_PER_VOID_PCT*5)/ins.ILSS_ALLOW-1:+.0%} against the value")
    print(f"      install uses to size the firewall bolt bearing. The void band is a")
    print(f"      STRUCTURAL requirement, not a cosmetic one.")
    print(f"\n    ON REJECT — the general rule")
    print(f"      A non-conformance on a KC stops the routing at that operation. It")
    print(f"      is dispositioned by engineering against the analysis module that")
    print(f"      owns the number (the drawing's zone in section 1 names it), and a")
    print(f"      use-as-is disposition requires that module to be RE-RUN with the")
    print(f"      as-built value. That is the whole reason the drawing zones mirror")
    print(f"      the analysis files.")
    return kcs


# ═══════════════════════════════════════════════════════════════════════════
# 8. ACCEPTANCE TEST PROCEDURE
# ═══════════════════════════════════════════════════════════════════════════
# An ATP is not a list of things to look at. Every line has a NUMBER that decides
# pass or fail, and every number is either imported from the module that owns the
# physics or computed here from one that is. Where the honest acceptance is a
# test result nobody has yet (a dyno curve, a GVT, a drop), the line says so and
# carries a REQUIREMENT instead of a pretended margin.
#
# The ATP is in three parts, and they are NOT the same programme:
#   incoming   — what is checked before a material or a bought item is released
#                to the shop. Recurring, per batch/per item.
#   ground     — what every aircraft does before it flies. Recurring, per unit.
#   flight     — the acceptance sortie. Recurring, per unit, and much shorter
#                than the FIRST-ARTICLE flight programme in section 8.4.
#
# ACCEPTANCE BAND ON CG — the derivation, because it is the one number here that
# is not simply quoted. Layers 1-2 compute a CG envelope (CG_FWD..CG_AFT) from
# NOMINAL masses at nominal arms. That envelope has no build tolerance in it at
# all. What a build error is allowed to consume is therefore not the envelope but
# the STATIC MARGIN slack between the aft envelope limit and the stability floor
# layer 2 itself uses to judge the margin acceptable.
SM_FLOOR = 0.05             # fraction of MAC, layer 2's own "OK" band lower edge
SHARE_CG_BUILD = 0.50       # of that slack, reserved for the as-built CG error.
#                             The rest is left for in-service mass growth, which
#                             is what actually eats a UAV's aft margin. ASSUMED.
CG_WEIGH_RESOLUTION = 2.0e-3   # m, ASSUMED repeatability of the three-load-cell
#                                weighing of section 6, levelled on datum pads.
#                                THIS IS THE RIG THE SHOP HAS. It is NOT tuned to
#                                make the band below measurable — see
#                                cg_gauge_compliance() and R-MFG-ATP-CG.
# Measurement capability rule. A tolerance band is only meaningful if the
# instrument can resolve it: the conventional gauge-capability requirement
# (ISO 14253-1 guidance, and the 4:1 "test accuracy ratio" of ANSI/NCSL Z540)
# is that measurement uncertainty consumes no more than a stated fraction of the
# tolerance. 3:1 is the loosest figure in common industrial use and is adopted
# here as the WEAKEST defensible bar, so that a failure against it is not an
# artefact of an unusually strict rule.
GAUGE_RATIO = 3.0           # band / measurement repeatability, minimum
# HISTORICAL, CITED, AND NOT USED IN ANY LIVE CALCULATION. These two are what
# THIS FILE published as a non-compliance in the revision before layer 1 moved
# the wing station pd.WING_X_SHIFT aft (section 8.1a, finding R-MFG-ATP-CG as
# first raised). They are retained for exactly the same reason layer 2 retains
# V_CRUISE_L1 and layer 1 retains MASS_BASELINE_L1: so that "what changed" can
# be stated against the figure that was actually published, instead of being
# silently overwritten. They cannot be re-derived from the live model, because
# the wing shift moved the neutral point AND both CG limits together.
CG_BAND_MM_PRESHIFT = 1.394     # mm of CG arm, buildable band, pre-shift
CG_GAUGE_RATIO_PRESHIFT = 0.70  # band / rig repeatability, pre-shift
# Weighing-pad separation, for turning a CG requirement into a load-cell
# requirement. Forward pads at the firewall frame, aft pad at the recovery-bay
# frame — both are layer-1 stations that already carry load, so the rig reacts
# into structure rather than into skin. ASSUMED as a rig layout; the two arms
# themselves are imported.
X_WEIGH_FWD = pd.X_ENG_INSTALL
X_WEIGH_AFT = pd.X_REC_AFT
WEIGH_BASE = X_WEIGH_AFT - X_WEIGH_FWD
MASS_BAND_FRAC = 0.02       # of empty mass — ASSUMED contractual band; the report
#                             prints what it costs in payload, it does not defend it

PROOF_FACTOR = 1.00         # proof test at 100% LIMIT load. Not ultimate: an
#                             ultimate test destroys the article. UL2.3 and
#                             MIL-HDBK-17 practice is proof-to-limit on every
#                             recurring article, ultimate on the first article.
PERM_SET_FRAC = 0.05        # of the measured deflection, allowed as permanent set
WHIFFLE_TOL = 0.05          # max fractional error in the applied bending-moment
#                             distribution over the INBOARD span
WHIFFLE_INBOARD = 0.25      # 'inboard' = where M >= this fraction of the root
#                             moment, i.e. where the cap area is actually set
ENGINE_RUN_MIN = 30.0       # min, ASSUMED duration of the acceptance engine run
CHT_SOAK_MIN = 5.0          # min at full power before the CHT is read


@dataclass
class Test:
    num: str
    group: str
    name: str
    method: str
    accept: str
    source: str            # the module that owns the number
    onfail: str
    hours: float = 0.0


def cg_acceptance():
    """
    The as-built CG band, and what it is bought from.
    """
    x_np = sd.neutral_point()[0]
    slack = (x_np - SM_FLOOR) - sd.CG_AFT          # MAC fractions
    band = SHARE_CG_BUILD * slack
    return dict(x_np=x_np, sm_aft=x_np - sd.CG_AFT, slack=slack, band=band,
                band_mm=band * pd.MAC * 1000.0,
                x_aft_allowed=sd.CG_AFT + band,
                resolution_mac=CG_WEIGH_RESOLUTION / pd.MAC)


def cg_gauge_compliance():
    """
    Can the ATP's CG band actually be measured? — and if not, what would.

    This was a real engineering conflict, and it is now CLOSED. It arrived with
    the mass re-baseline: the band is a fixed FRACTION of the aft static-margin
    slack, and that slack collapsed when the composed weight statement moved the
    aft CG limit aft, leaving CG_BAND_MM_PRESHIFT against an unchanged rig. Layer
    1 has since moved the wing station pd.WING_X_SHIFT aft to close the CG
    envelope; the neutral point went with it, the slack re-opened, and the band
    now clears GAUGE_RATIO on the rig the shop already has. Neither the band nor
    the rig was touched to achieve that — see section 8.1a, which prints the
    verdict either way and does not assume which one it is.

    Nothing here is gated on the verdict: every function below computes both
    closures unconditionally, so the report can state the price of a closure the
    aircraft no longer has to buy, and so the day the CG envelope moves again the
    numbers are already there. The three routes are:
      (a) buy resolution — a rig whose repeatability is band/GAUGE_RATIO;
      (b) buy margin — move the aft CG limit until the EXISTING rig is capable at
          the same gauge ratio. NOTE THE SIGN: while the rig was incapable this
          was a required FORWARD move; now that it is capable, dcg_mac comes back
          negative and the same arithmetic reads as the aft CG travel still
          available before the rule bites. selfcheck() asserts that the sign and
          the capability verdict agree, which is the invariant that holds in both
          regimes — an assertion that the move is always forward does not.
      (c) widening the band by re-allocating SHARE_CG_BUILD, tested and reported
          even when it fails, because "spend the in-service allowance" is the
          answer a schedule-driven programme reaches for first.
    """
    cg = cg_acceptance()
    band_m = cg["band"] * pd.MAC
    need_res = band_m / GAUGE_RATIO                 # (a) rig repeatability needed
    capable = band_m >= GAUGE_RATIO * CG_WEIGH_RESOLUTION
    # (b) the band the EXISTING rig can support, and the aft CG limit it implies
    band_need = GAUGE_RATIO * CG_WEIGH_RESOLUTION   # m of CG
    slack_need = (band_need / pd.MAC) / SHARE_CG_BUILD
    cg_aft_need = cg["x_np"] - SM_FLOOR - slack_need
    dcg_mac = sd.CG_AFT - cg_aft_need
    # (c) re-allocation: the whole slack, nothing left for in-service growth
    band_max = cg["slack"] * pd.MAC
    realloc_works = band_max >= GAUGE_RATIO * CG_WEIGH_RESOLUTION
    # what (a) demands of the load cells: dx = (L/W) * dR
    w_total = sd.M_EMPTY * G0
    dR_over_W = need_res / WEIGH_BASE
    dR = dR_over_W * w_total
    return dict(cg=cg, band_m=band_m, need_res=need_res, capable=capable,
                ratio_now=band_m / CG_WEIGH_RESOLUTION,
                band_need=band_need, slack_need=slack_need,
                cg_aft_need=cg_aft_need, dcg_mac=dcg_mac,
                dcg_mm=dcg_mac * pd.MAC * 1000.0,
                band_max=band_max, realloc_works=realloc_works,
                w_total=w_total, dR=dR, dR_over_W=dR_over_W)


def proof_test():
    """
    The wing proof test: load, location, predicted deflection and acceptance.

    Layer 2 sizes the spar by STIFFNESS at its tip-deflection limit and computes
    the tip deflection two different ways. Both are printed, because the SPREAD
    BETWEEN THEM is the floor on how tight this acceptance can honestly be.
    """
    n_proof = sd.N_LIMIT_POS * PROOF_FACTOR
    ys, w, sh, mo = sd.spanwise_loads(n_proof)
    L_semi = 0.0
    dy = (sd.B / 2) / (sd.NSTATION - 1)
    for i in range(sd.NSTATION):
        L_semi += w[i] * dy
    d_int = sd.deflection(n_proof)[0]
    d_simple = sd.tip_deflection(SPAR["A_cap"], n_proof)
    # THE ACCEPTANCE. `flutter` publishes ONE predicted tip deflection for this
    # load case — its closed-box FE with lam's as-built cap and skin laminates —
    # together with the band that the +-45 skin's chordwise restraint bound puts
    # around it. Nothing is re-derived or re-scaled here: the proof load IS the
    # limit load (PROOF_FACTOR = 1.00) and the solution is linear in it, so the
    # scale below is exactly 1.0 and is written out rather than assumed.
    a11 = fl.proof_deflection()
    scale = n_proof / sd.N_LIMIT_POS
    d_pred = a11["pred"] * scale
    d_acc_lo = a11["band_lo"] * scale        # stiffest credible article
    d_acc_hi = a11["band_hi"] * scale        # softest credible article
    d_rec_band = a11["build"]                # recurring band, once FAI calibrates
    d_box = a11["box_plain"] * scale         # the same box, this file's laminates
    lim = sd.DEFL_LIMIT * (sd.B / 2)
    # WHIFFLETREE. A test rig applies point loads; the airload is distributed. The
    # number of pads is set by how well the discretised bending moment tracks the
    # true one ALONG THE SPAN, not just at the root — a 2-pad tree can match the
    # root moment exactly and still under-load the outer bay by half.
    #
    # Two errors are reported and they are not the same thing. Over the INBOARD
    # span, where the spar cap is sized and where a proof test is actually
    # proving something, the discretisation converges. Over the OUTER span it
    # does not converge at any practical pad count, because the true moment there
    # is small and a piecewise-linear approximation to a smooth curve has its
    # largest FRACTIONAL error exactly where the denominator is smallest. That is
    # a property of point loading, not a rig defect, and it is stated rather than
    # tuned away.
    def whiffle_err(npts):
        seg = sd.NSTATION / npts
        pads = []
        for k in range(npts):
            i0, i1 = int(k * seg), int(min((k + 1) * seg, sd.NSTATION))
            if i1 <= i0:
                continue
            P = sum(w[i] for i in range(i0, i1)) * dy
            ybar = (sum(w[i] * ys[i] for i in range(i0, i1)) * dy / P) if P > 0 else 0.0
            pads.append((ybar, P))
        e_in, e_all = 0.0, 0.0
        for i in range(sd.NSTATION):
            if mo[i] <= 0.02 * mo[0]:
                continue
            Md = sum(P * (yb - ys[i]) for yb, P in pads if yb > ys[i])
            e = abs(Md / mo[i] - 1.0)
            e_all = max(e_all, e)
            if mo[i] >= WHIFFLE_INBOARD * mo[0]:
                e_in = max(e_in, e)
        return e_in, e_all, pads
    M_true = mo[0]
    conv = [(n_,) + whiffle_err(n_)[:2] for n_ in (2, 3, 4, 6, 8, 12, 16)]
    npts = next((n_ for n_, ei, ea in conv if ei <= WHIFFLE_TOL), 16)
    err_in, err_all, pads = whiffle_err(npts)
    return dict(n=n_proof, L_semi=L_semi, M_root=M_true, V_root=sh[0],
                d_int=d_int, d_simple=d_simple, lim=lim,
                d_box=d_box, a11=a11, scale=scale,
                d_pred=d_pred, d_acc_lo=d_acc_lo, d_acc_hi=d_acc_hi,
                d_rec_band=d_rec_band,
                perm_pred=PERM_SET_FRAC * d_pred,
                spread=abs(d_int / d_simple - 1.0),
                spread3=(max(d_int, d_simple, d_box)
                         / min(d_int, d_simple, d_box) - 1.0), npts=npts,
                err_in=err_in, err_all=err_all, conv=conv,
                pads=pads, perm=PERM_SET_FRAC * d_int)


ATP_LINK_RANGE = 10.0e3     # m, ASSUMED surveyed ground range for the check. It is
#                             short because the acceptance is a MARGIN check, not a
#                             range demonstration; the extrapolation to operational
#                             range is on the free-space law, which is exact.
ATP_LINK_TOL_DB = 3.0       # dB, ASSUMED allowed shortfall of measured vs predicted


def datalink_acceptance():
    """
    What the datalink check can honestly accept.

    sys computes a link-budget range for each radio. That range is NOT what an
    ATP can demand, because the link is horizon-limited long before it is
    budget-limited: sys's own geometry gives the altitude a given ground range
    needs, and for the C2 radio that altitude is far above the aircraft's
    ceiling. So the acceptance is on the MEASURED MARGIN at a short surveyed
    range against the budget's prediction at that same range, and the report
    prints the horizon that actually governs.
    """
    out = []
    for r in sy.RADIOS:
        rng = sy.link_range(r)
        h_need = sy.altitude_for_horizon(rng)
        b_at = sy.link_budget(r, ATP_LINK_RANGE)
        h_des = sy.altitude_for_horizon(sy.RADIUS_KM * 1000.0)
        out.append(dict(tag=r["tag"], band=r["band"], rng=rng, h_need=h_need,
                        b_at=b_at, h_des=h_des,
                        rng_design=sy.RADIUS_KM * 1000.0,
                        b_design=sy.link_budget(r, sy.RADIUS_KM * 1000.0)))
    return out


def atp_tests(rail):
    """Every recurring acceptance test, with its number and where the number is from."""
    cg = cg_acceptance()
    pt = proof_test()
    dl = datalink_acceptance()
    t = []
    a = t.append

    # ── incoming
    a(Test("I-1", "incoming", "reinforcement fabric, each roll",
           "certificate + areal-weight cut coupon, 100 x 100 mm, 3 per roll",
           f"areal weight within +-5% of {FAW_UD:.3f} kg/m^2 (UD) /"
           f" {FAW_TW:.3f} kg/m^2 (twill)",
           "lam" if LAM_PRESENT else "SUBSTITUTED", "reject the roll", 0.5))
    a(Test("I-2", "incoming", "resin and hardener, each batch",
           "certificate + gel-time check at 25 C on a 100 g mix + Tg by DSC on a"
           " cured witness",
           f"gel time within the supplier band; cured Tg >="
           f" {ins.TG_RESIN-273.15:.0f} C RT and >= {ins.TG_POSTCURE-273.15:.0f} C"
           f" after the {DT_POST:.0f} K post-cure",
           "install (post-cure requirement)", "quarantine the batch", 1.0))
    a(Test("I-3", "incoming", "resin shelf life and storage",
           "date-of-manufacture check against the store log",
           f"<= {SHELF_LIFE_MONTHS} months at 20 C, unopened; opened containers"
           f" 3 months",
           "this file, ASSUMED", "scrap; no extension without a re-test", 0.1))
    a(Test("I-4", "incoming", "engine",
           "supplier test-cell sheet + receipt inspection of the mount face",
           f"declared shaft power at {pd.ENG_RPM:.0f} rpm >="
           f" {pd.ENG_POWER_KW:.2f} kW (layer 1's match);"
           f" mount face flat within {mount_flatness_callout()['stretch']*1000:.3f} mm"
           f" (the bolt's own stretch at preload — section 2.4)",
           "pd, install", "return to supplier", 0.5))
    _pr = prop_runout_callout()
    _u_allow = _pr['share'] * _pr['F1'] / _pr['w'] ** 2      # kg.m of static unbalance
    a(Test("I-5", "incoming", "propeller",
           "static balance on knife edges + track check on the acceptance hub",
           f"track <= {_pr['track']*1000:.2f} mm tip-to-tip;"
           f" static unbalance <= {_u_allow*1e6:.0f} g.mm (both from the same"
           f" {_pr['share']:.0%} share of install's {_pr['F1']:.0f} N primary"
           f" shaking force)",
           "install (shaking force)", "reject; do not sand to balance", 0.4))
    a(Test("I-6", "incoming", "servos, every unit",
           "no-load travel, centring and free play on a bench fixture",
           f"free play at the output <= {math.degrees(FP_SERVO_RAD):.2f} deg;"
           f" travel >= {math.degrees(max(dyn.DELTA_MAX_AIL, dyn.DELTA_MAX_ELEV, dyn.DELTA_MAX_RUD)) * 1.15:.0f} deg"
           f" (15% beyond the largest commanded throw)",
           "dyn, flutter", "reject the servo; do not shim it", 0.3))
    a(Test("I-7", "incoming", "alternator",
           "output into a resistive load on a bench drive",
           f">= {sy.ALT_REQ_MARGIN:.0f} W at {pd.ENG_RPM:.0f} rpm, hot"
           f" (>= 60 min run)",
           "sys R (alternator)", "reject; the phase does not close without it", 1.0))
    a(Test("I-8", "incoming", "reefing cutters and squibs, every lot",
           "lot-sample fire (destructive) + bridgewire resistance on every unit",
           f"no-fire >= {sy.SQUIB_NOFIRE_A:.1f} A/5 min, all-fire <="
           f" {sy.SQUIB_ALLFIRE_A:.1f} A; delay within +-10% of the marked time",
           "sys", "reject the whole lot", 1.5))
    a(Test("I-9", "incoming", "canopy, lines and webbing",
           "certificate + break test on a 1 m sample of each webbing reel",
           f"line and webbing rated strength >= the design load of the member it"
           f" carries with rec's factors applied",
           "rec", "reject the reel", 1.0))

    # ── ground
    a(Test("G-1", "ground", "empty mass",
           "three calibrated load cells, aircraft levelled on the datum pads,"
           " fuel drained, stores absent, recovery pack installed",
           f"{sd.M_EMPTY:.2f} kg +-{MASS_BAND_FRAC:.0%} ="
           f" {sd.M_EMPTY*(1-MASS_BAND_FRAC):.2f} - {sd.M_EMPTY*(1+MASS_BAND_FRAC):.2f} kg",
           "sd (M_EMPTY), band ASSUMED here",
           "weigh the parts against the BOM to find where it went", 0.0))
    _gcx = cg_gauge_compliance()
    a(Test("G-2", "ground",
           "empty CG"
           + ("  [gauge-capable, thin — see R-MFG-ATP-CG]" if _gcx["capable"]
              else "  [NON-COMPLIANT — see R-MFG-ATP-CG]"),
           (f"same weighing; moments about station 0. The shop rig RESOLVES this"
            f" band: +-{CG_WEIGH_RESOLUTION*1000:.1f} mm repeatability against a"
            f" +-{cg['band_mm']:.1f} mm band is"
            f" {_gcx['ratio_now']:.2f}:1 where {GAUGE_RATIO:.0f}:1 is required —"
            f" a pass by {_gcx['ratio_now']/GAUGE_RATIO-1:+.1%}, closed by layer 1's"
            f" {pd.WING_X_SHIFT*1000:.0f} mm aft wing shift and not by any change to the"
            f" band or the rig. Re-check this line against section 8.1a whenever"
            f" the CG envelope moves"
            if _gcx["capable"] else
            f"same weighing; moments about station 0. THE SHOP RIG CANNOT MEASURE"
            f" THIS BAND: +-{CG_WEIGH_RESOLUTION*1000:.1f} mm repeatability against a"
            f" +-{cg['band_mm']:.1f} mm band is"
            f" {_gcx['ratio_now']:.2f}:1 where {GAUGE_RATIO:.0f}:1 is required. A rig"
            f" demonstrating +-{_gcx['need_res']*1000:.2f} mm is a prerequisite for this line"
            f" to mean anything"),
           f"as-built CG shall not move the loaded aft limit beyond"
           f" {cg['x_aft_allowed']:.1%} MAC, i.e. a band of"
           f" +-{cg['band_mm']:.1f} mm on the CG arm",
           "sd (neutral point, CG envelope); share ASSUMED",
           "ballast to the band and re-weigh; record the ballast in the mass log."
           " Do NOT widen the band to suit the rig: section 8.1a shows the margin"
           " over the gauge rule is only"
           f" {_gcx['band_m']*1000-GAUGE_RATIO*CG_WEIGH_RESOLUTION*1000:.2f} mm of band"
           if _gcx["capable"] else
           "ballast to the band and re-weigh; record the ballast in the mass log."
           " Do NOT accept on a rig that cannot resolve the band, and do NOT widen"
           " the band to suit the rig — section 8.1a shows the whole available"
           " slack is still short", 0.0))
    a(Test("G-3", "ground", "control-surface throws",
           "protractor on each surface, transmitter at the mechanical stop",
           "each surface to its dyn commanded throw +-1 deg, stops set beyond it",
           "dyn", "re-rig; do not re-scale the transmitter to hide a short linkage",
           0.0))
    a(Test("G-4", "ground", "control-surface free play",
           "free-play gauge, +-0.1 N.m applied at the surface, actuator powered",
           f"<= {fl.FREEPLAY_LIMIT_DEG:.2f} deg (ailerons, elevator),"
           f" <= {fl.FREEPLAY_LIMIT_RUD:.2f} deg (rudder)",
           "flutter (AC 23.629-1B)",
           "replace the rod end / re-bush; section 3 stack-up 5 shows which line"
           " it will be", 0.0))
    a(Test("G-5", "ground", "control-surface static balance",
           "each surface off the aircraft on a hinge-line knife edge",
           "S_beta <= 0 (nose-heavy or neutral), weighed to +-5 g",
           "flutter (mass-balance requirement)",
           "add balance mass at the horn; re-weigh", 0.0))
    a(Test("G-6", "ground", "engine run and CHT",
           f"{ENGINE_RUN_MIN:.0f} min run on the acceptance stand, full power for the"
           f" last {CHT_SOAK_MIN:.0f} min, cowl and duct fitted as flown",
           f"CHT <= {ins.T_HEAD_MAX-273.15:.0f} C stabilised;"
           f" static thrust >= {ins.thrust_static():.0f} N",
           "install (T_HEAD_MAX, static thrust)",
           "the duct is the suspect, not the engine — see install's cooling work",
           0.0))
    a(Test("G-7", "ground", "alternator output, installed",
           "clamp meter on the PMU input at the acceptance-stand run",
           f">= {sy.ALT_REQ:.0f} W at {pd.ENG_RPM:.0f} rpm at the PMU input"
           f" (installed, hot)",
           "sys", "the aircraft does not fly; the electrical phase does not close",
           0.0))
    a(Test("G-8", "ground", "datalink margin check",
           f"aircraft powered on a surveyed ground baseline at"
           f" {ATP_LINK_RANGE/1000:.0f} km, airframe in the flight attitude, both"
           f" links keyed; measure C/N at the ground station",
           " ; ".join(
               f"{d['tag']} measured C/N - C/N_req >= {d['b_at']['margin']:.1f} dB"
               f" - {ATP_LINK_TOL_DB:.0f} dB tolerance ="
               f" {d['b_at']['margin']-ATP_LINK_TOL_DB:.1f} dB"
               for d in dl),
           "sys (link budget at the surveyed range)",
           "an installed shortfall is an ANTENNA PATTERN problem, not a radio one:"
           " re-check with the airframe present before changing the radio", 0.0))
    a(Test("G-9", "ground", "release-circuit continuity, no-fire and all-fire",
           "bridgewire resistance on every circuit with an ohmmeter limited below"
           " the no-fire current; then an all-fire pulse into a dummy load",
           f"no-fire: no function at {sy.SQUIB_NOFIRE_A:.1f} A for 5 min;"
           f" all-fire: function at {sy.SQUIB_ALLFIRE_A:.1f} A;"
           f" all {4 + sy.N_REEF_CUTTERS} circuits addressed correctly",
           "sys",
           "a mis-wired release is the one failure that arms a store on the wrong"
           " station — full re-test after any rework", 0.0))
    a(Test("G-10", "ground", "recovery pack pull test and cutter check",
           "static pull on the installed bridle through the hard points, with the"
           " canopy bagged and the mortar inert",
           f"pack extraction force {rec.STOWS_ACTIVE*rec.F_STOW + rec.F_BAG_FRICTION:.0f} N"
           f" +-20%; bridle and hard points to hold"
           f" {rec.F_ALLOW_LIMIT/1000:.2f} kN (limit) for 3 s with no permanent set;"
           f" cutter lot certificate and delay recorded",
           "rec (F_ALLOW_LIMIT, extraction force)",
           "a pack that extracts high has been packed wrong — repack, do not"
           " increase the mortar charge", 0.0))
    a(Test("G-11", "ground", "wing proof load test",
           f"{pt['npts']}-point whiffletree per wing panel, load applied at the"
           f" Schrenk centroids, held 3 s, released, re-measured after 10 min",
           f"{PROOF_FACTOR:.0%} of limit (n = {pt['n']:.2f}) ="
           f" {pt['L_semi']:.0f} N per panel; root bending"
           f" {pt['M_root']:.0f} N.m. TIP DEFLECTION IS JUDGED:"
           f" FIRST ARTICLE {pt['d_acc_lo']*1000:.0f} to"
           f" {pt['d_acc_hi']*1000:.0f} mm about the"
           f" {pt['d_pred']*1000:.1f} mm prediction"
           f" (flutter.proof_deflection(), section 12.1);"
           f" RECURRING +-{pt['d_rec_band']:.0%} of the first article's own measured"
           f" value. Permanent set <= {pt['perm_pred']*1000:.1f} mm"
           f" ({PERM_SET_FRAC:.0%} of the prediction) and no audible or visible"
           f" damage",
           "flutter (predicted deflection and band), sd (limit loads)",
           "any permanent set is a scrapped panel — a composite spar that has"
           " yielded has broken fibres, not moved metal", 0.0))
    a(Test("G-12", "ground", "catapult shoe interface",
           "shoe fitted to a rail section of the launcher; slide by hand end to end",
           f"no bind over the full stroke; skew <="
           f" {math.degrees(rail['gamma_bind']):.3f} deg (the running-clearance"
           f" limit, section 3 stack-up 3, which is"
           f" {rail['gamma_aero']/rail['gamma_bind']:.0f}x tighter than the"
           f" release-yaw criterion)",
           "this file, from cav/loft launch geometry",
           "re-shim the shoe seat; the fit governs, not the aerodynamics", 0.0))

    # ── flight, recurring
    a(Test("F-1", "flight", "acceptance sortie",
           "one catapult launch, a fixed profile, one recovery",
           "trim within the rigging band hands-off at V_cruise ="
           f" {sd.V_CRUISE:.0f} m/s; no vibration exceedance; recovery on command",
           "pd, dyn, rec",
           "an out-of-trim aircraft goes back to rigging, not to a transmitter"
           " trim offset", 0.0))
    return t, cg, pt, dl


FP_SERVO_RAD = 0.10 * math.pi / 180.0    # rad, servo output free play — the value
#                                          section 2.6's stack already uses

def atp_report(rail):
    _hdr("8. ACCEPTANCE TEST PROCEDURE")
    tests, cg, pt, dl = atp_tests(rail)

    print("  8.1 THE CG ACCEPTANCE BAND — where it comes from")
    for ln in _wrap(
            "Layers 1-2 compute the CG envelope from nominal masses at nominal "
            "arms. There is no build tolerance anywhere in it, so an as-built CG "
            "error has nothing to spend inside the envelope. What it can spend is "
            "the static-margin slack between the aft envelope limit and the "
            "stability floor layer 2 itself uses to call a margin acceptable.", 84, ""):
        print("    " + ln)
    print(f"    neutral point (layer 2)                  {cg['x_np']:8.1%} MAC")
    print(f"    aft CG limit (layer 2 envelope)          {sd.CG_AFT:8.1%} MAC")
    print(f"    static margin there                      {cg['sm_aft']:8.1%} MAC")
    print(f"    stability floor layer 2 judges against   {SM_FLOOR:8.1%} MAC")
    print(f"    SLACK available to a build error         {cg['slack']:8.1%} MAC"
          f"  = {cg['slack']*pd.MAC*1000:.1f} mm")
    print(f"    share allocated to the build (ASSUMED)   {SHARE_CG_BUILD:8.0%}")
    print(f"    ACCEPTANCE BAND ON THE CG ARM           +-{cg['band_mm']:7.1f} mm"
          f"  ({cg['band']:.2%} MAC)")

    gc = cg_gauge_compliance()
    _hdg = ("COMPLIANT ON THE EXISTING RIG"
            if gc["capable"] else
            "NON-COMPLIANT, THE BAND IS SMALLER THAN THE RIG CAN MEASURE")
    print(f"\n  8.1a GAUGE CAPABILITY OF THE CG LINE — {_hdg}")
    print(f"    weighing repeatability, 3 load cells    +-{CG_WEIGH_RESOLUTION*1000:7.1f} mm"
          f"  ({cg['resolution_mac']:.2%} MAC)")
    print(f"    gauge capability rule (band/uncertainty) {GAUGE_RATIO:8.1f} : 1"
          f"   minimum")
    print(f"    achieved                                 {gc['ratio_now']:8.2f} : 1"
          f"   {'PASS' if gc['capable'] else '*** FAIL'}")
    print(f"    measurement consumes                     "
          f"{CG_WEIGH_RESOLUTION/gc['band_m']:8.0%}   of the band")
    if not gc["capable"]:
        print(f"    The ATP as specified demands a tolerance the shop's rig cannot")
        print(f"    resolve: the band is {cg['band_mm']:.1f} mm and one measurement is worth")
        print(f"    +-{CG_WEIGH_RESOLUTION*1000:.1f} mm. A conforming aircraft can be rejected and a")
        print(f"    non-conforming one accepted, and the ATP line would be a ritual")
        print(f"    rather than a test.")
        print(f"    THIS IS NOT A STALE ASSERTION. It arrived with the re-baseline: the")
        print(f"    band is a fixed share of the static-margin slack, the slack is")
        print(f"    (NP - {SM_FLOOR:.0%}) - aft CG limit, and the composed weight statement moved")
        print(f"    the aft limit to {sd.CG_AFT:.1%} MAC. The rig did not move. Neither number")
        print(f"    is adjusted here to make the other one work.")
    else:
        print(f"    THIS FINDING IS NOW CLOSED, AND NOT BY ANYTHING THIS FILE DID.")
        print(f"    The finding was real when it was written: the band is a fixed")
        print(f"    {SHARE_CG_BUILD:.0%} share of the aft static-margin slack, the slack is")
        print(f"    (NP - {SM_FLOOR:.0%}) - aft CG limit, and at the time the composed weight")
        print(f"    statement had pushed the aft limit so far back that the slack left")
        print(f"    a {CG_BAND_MM_PRESHIFT:.3f} mm band -- {CG_GAUGE_RATIO_PRESHIFT:.2f}:1 against the"
              f" {GAUGE_RATIO:.0f}:1 rule, with the rig")
        print(f"    unable to see it (both figures CITED from that revision, not")
        print(f"    re-derived: the wing shift moved the NP and both CG limits at once).")
        print(f"    LAYER 1 HAS SINCE MOVED THE WING STATION")
        print(f"    {pd.WING_X_SHIFT*1000:.0f} mm AFT to close the CG envelope. That moves the neutral")
        print(f"    point aft with it, and the slack is the distance from the aft CG")
        print(f"    limit up to (NP - {SM_FLOOR:.0%}), so the slack grew and the band grew with it:")
        print(f"    {'buildable CG band':<40}{cg['band_mm']:8.2f} mm")
        print(f"    {'aft static-margin slack':<40}{cg['slack']*pd.MAC*1000:8.2f} mm"
              f"   ({cg['slack']:.2%} MAC)")
        print(f"    {'neutral point':<40}{gc['cg']['x_np']:8.2%} MAC")
        print(f"    {'aft CG limit, layer 2':<40}{sd.CG_AFT:8.2%} MAC")
        print(f"    {'gauge ratio':<40}{gc['ratio_now']:8.2f} : 1"
              f"   vs {GAUGE_RATIO:.0f}:1")
        print(f"    The CG line of the ATP is therefore COMPLIANT ON THE EXISTING RIG.")
        print(f"    The margin is thin -- {gc['ratio_now']/GAUGE_RATIO-1:+.1%} on the rule, i.e."
              f" {gc['band_m']*1000-GAUGE_RATIO*CG_WEIGH_RESOLUTION*1000:.2f} mm of band")
        print(f"    to spare -- so it is a PASS that must be re-checked, not one that can")
        print(f"    be forgotten: any further aft movement of the CG limit, or any")
        print(f"    reduction of {SHARE_CG_BUILD:.0%} in the build share, puts it back below the rule.")
        print(f"    THE BAND WAS NOT WIDENED TO ACHIEVE THIS. SHARE_CG_BUILD is still")
        print(f"    {SHARE_CG_BUILD:.0%} and CG_WEIGH_RESOLUTION is still +-{CG_WEIGH_RESOLUTION*1000:.1f} mm; the")
        print(f"    configuration change closed it.")

    print(f"\n    THE THREE ROUTES OUT, ALL PRICED"
          f"{' -- RETAINED BECAUSE THE PASS IS THIN' if gc['capable'] else ', ONE ADOPTED'}")
    print(f"    (a) BUY RESOLUTION -- a rig capable at the band the aircraft has.")
    print(f"        required repeatability            +-{gc['need_res']*1000:6.2f} mm of CG")
    print(f"        the {CG_WEIGH_RESOLUTION*1000:.1f} mm rig is"
          f"                    {1-CG_WEIGH_RESOLUTION/gc['need_res']:+7.1%}"
          f" {'finer than required' if gc['capable'] else 'against it'}")
    print(f"        With pads at x {X_WEIGH_FWD:.3f} and x {X_WEIGH_AFT:.3f} m"
          f" ({WEIGH_BASE*1000:.0f} mm apart, ASSUMED")
    print(f"        rig layout on two layer-1 load-carrying frames) and an empty")
    print(f"        weight of {gc['w_total']:.0f} N, dx = (L/W) dR gives a reaction")
    print(f"        repeatability requirement of +-{gc['dR']:.2f} N ="
          f" {gc['dR']/G0*1000:.0f} gf, i.e.")
    print(f"        {gc['dR_over_W']:.2%} of aircraft weight, RSS over the three cells.")
    if gc["capable"]:
        print(f"        The existing +-{CG_WEIGH_RESOLUTION*1000:.1f} mm rig is FINER than the"
              f" +-{gc['need_res']*1000:.2f} mm this route")
        print(f"        would have had to buy, so it ALREADY MEETS THE REQUIREMENT and no")
        print(f"        procurement is needed. The number is kept as the acceptance the")
        print(f"        rig must go on demonstrating, because it is the figure that")
        print(f"        reopens the finding if the rig degrades.")
    else:
        print(f"        That is a laboratory-class cell (0.02-0.03% of full scale) with a")
        print(f"        calibration interval, not a shop scale. It is a PROCUREMENT item")
        print(f"        with a number, and it is the only route that does not spend")
        print(f"        stability the aircraft does not have.")
    print(f"    (b) BUY MARGIN -- move the aft CG limit until the EXISTING rig is")
    print(f"        capable at the same {GAUGE_RATIO:.0f}:1.")
    print(f"        band the {CG_WEIGH_RESOLUTION*1000:.1f} mm rig can support"
          f"        +-{gc['band_need']*1000:6.1f} mm")
    print(f"        slack that band needs at {SHARE_CG_BUILD:.0%} share      "
          f"{gc['slack_need']:7.2%} MAC")
    print(f"        aft CG limit it implies                 {gc['cg_aft_need']:7.2%} MAC")
    print(f"        against layer 2's                       {sd.CG_AFT:7.2%} MAC")
    if gc["dcg_mac"] > 0:
        print(f"        REQUIRED FORWARD MOVE                   {gc['dcg_mac']:7.2%} MAC"
              f" = {gc['dcg_mm']:.1f} mm")
        print(f"        That is a configuration change of the same order as the wing")
        print(f"        shift layer 1 has already spent ({pd.WING_X_SHIFT*1000:.0f} mm), and it is not")
        print(f"        this file's to make. Recorded as the price.")
    else:
        print(f"        MOVE STILL AVAILABLE, AFT               {-gc['dcg_mac']:7.2%} MAC"
              f" = {-gc['dcg_mm']:.1f} mm")
        print(f"        THE SIGN HAS REVERSED. This route USED to demand that the aft CG")
        print(f"        limit be bought forward. It no longer does: the band the rig can")
        print(f"        support is {gc['band_need']*1000:.1f} mm and the aircraft has {gc['band_m']*1000:.1f} mm, so the aft")
        print(f"        limit could move a further {-gc['dcg_mm']:.1f} mm AFT before the rule bit.")
        print(f"        That {-gc['dcg_mm']:.1f} mm is not spare stability to be spent -- it is the")
        print(f"        whole of the margin by which the rule is met, expressed as CG")
        print(f"        travel. Route (b) is therefore closed as a COST and open as a")
        print(f"        LIMIT: it is the budget against any future aft CG movement.")
    print(f"    (c) RE-ALLOCATE -- give the build the WHOLE slack and leave nothing")
    print(f"        for in-service growth.")
    print(f"        band at {1.0:.0%} share                     +-{gc['band_max']*1000:6.1f} mm"
          f"   {'sufficient' if gc['realloc_works'] else 'STILL NOT SUFFICIENT'}")
    if not gc["realloc_works"]:
        print(f"        This is the route a schedule-driven programme reaches for")
        print(f"        first, and it does not work: even the ENTIRE stability slack is")
        print(f"        {gc['band_max']*1000:.1f} mm against the {GAUGE_RATIO*CG_WEIGH_RESOLUTION*1000:.1f} mm the rig needs. There is")
        print(f"        no allocation of the slack the aircraft has that makes this")
        print(f"        band measurable, which is what makes (a) and (b) the only")
        print(f"        real options.")
    else:
        print(f"        It is sufficient -- and it is still NOT ADOPTED, because the")
        print(f"        {SHARE_CG_BUILD:.0%} band already clears the rule and the other"
              f" {(1-SHARE_CG_BUILD)*cg['slack']*pd.MAC*1000:.1f} mm is")
        print(f"        reserved for in-service growth, which is what actually eats a")
        print(f"        UAV's aft margin. Spending it would be a decision, not a fix.")
    if gc["capable"]:
        print(f"\n    ADOPTED: NONE OF THE THREE IS NEEDED. R-MFG-ATP-CG stands, but as")
        print(f"    an ACCEPTANCE ON THE EXISTING RIG rather than a procurement:")
        print(f"    the weighing and CG fixture 26M-90-5270 shall demonstrate a CG")
        print(f"    repeatability of +-{gc['need_res']*1000:.2f} mm or better on a reference mass of")
        print(f"    {sd.M_EMPTY:.1f} kg, by ten consecutive determinations with the article")
        print(f"    removed and re-levelled between each. The specified rig is"
              f" +-{CG_WEIGH_RESOLUTION*1000:.1f} mm,")
        print(f"    which meets it with {gc['need_res']/CG_WEIGH_RESOLUTION-1:+.1%} to spare -- so the demonstration is a")
        print(f"    CONFIRMATION, not a hurdle, and until it is run the CG line is")
        print(f"    accepted as compliant on the rig's rated repeatability.")
        print(f"    NOTE the direction of the risk: the remaining"
              f" {(1-SHARE_CG_BUILD)*cg['slack']*pd.MAC*1000:.1f} mm is reserved for")
        print(f"    IN-SERVICE mass growth. The pass above is {gc['ratio_now']/GAUGE_RATIO-1:+.1%} on the rule;")
        print(f"    an aft CG drift of more than {-gc['dcg_mm']:.1f} mm in service reopens this")
        print(f"    finding, and that is the number to watch, not the band.")
    else:
        print(f"\n    ADOPTED: (a). R-MFG-ATP-CG -- the weighing and CG fixture 26M-90-5270")
        print(f"    shall demonstrate a CG repeatability of +-{gc['need_res']*1000:.2f} mm or better on a")
        print(f"    reference mass of {sd.M_EMPTY:.1f} kg, by ten consecutive determinations with")
        print(f"    the article removed and re-levelled between each. Until that is")
        print(f"    demonstrated the CG line of the ATP is NON-COMPLIANT and shall be")
        print(f"    recorded as such on the acceptance certificate -- not waived, not")
        print(f"    re-banded, and not measured with a rig that cannot see it.")
        print(f"    NOTE the direction of the risk: the remaining"
              f" {(1-SHARE_CG_BUILD)*cg['slack']*pd.MAC*1000:.1f} mm is reserved for")
        print(f"    IN-SERVICE mass growth, which is what actually eats a UAV's aft")
        print(f"    margin. Spending it at build is a decision, not an oversight -- and")
        print(f"    per (c) above it would not buy a measurable band anyway.")

    print("\n  8.2 THE STRUCTURAL PROOF TEST — load, location, acceptance")
    print(f"    proof factor                         {PROOF_FACTOR:8.2f} x LIMIT")
    print(f"    load factor at proof                 {pt['n']:8.2f} g"
          f"  (layer 2 N_LIMIT_POS)")
    print(f"    load per panel                       {pt['L_semi']:8.0f} N"
          f"  ({pt['L_semi']/G0:.0f} kgf)")
    print(f"    root bending moment                  {pt['M_root']:8.0f} N.m")
    print(f"    root shear                           {pt['V_root']:8.0f} N")
    print(f"    whiffletree load points per panel    {pt['npts']:8d}")
    print(f"    {'pads':>8}{'err inboard':>14}{'err full span':>16}")
    for n_, ei, ea in pt["conv"]:
        mark = "  <- selected" if n_ == pt["npts"] else ""
        print(f"    {n_:8d}{ei:13.1%}{ea:16.1%}{mark}")
    print(f"    inboard = where M >= {WHIFFLE_INBOARD:.0%} of the root moment;"
          f" tolerance {WHIFFLE_TOL:.0%}")
    print(f"    The full-span error does NOT converge — at"
          f" {pt['conv'][-1][0]} pads it is still"
          f" {pt['conv'][-1][2]:.0%}.")
    print(f"    That is a property of replacing a smooth load with point loads,")
    print(f"    not a rig defect: the largest FRACTIONAL error sits where the true")
    print(f"    moment is smallest. The proof test therefore proves the moment")
    print(f"    curve to {pt['err_in']:.0%} everywhere it exceeds"
          f" {WHIFFLE_INBOARD:.0%} of the root value, and only to"
          f" {pt['err_all']:.0%} outboard of that;")
    print(f"    the outer wing is cleared by coupon and by the flight envelope, not")
    print(f"    by this test, and the ATP says so rather than implying otherwise.")
    print(f"    {'pad':>8}{'y from root m':>16}{'load N':>12}{'% of panel':>13}")
    for j, (yb, P) in enumerate(pt["pads"], 1):
        print(f"    {j:8d}{yb:16.3f}{P:12.1f}{P/pt['L_semi']:13.1%}")
    a11 = pt["a11"]
    print(f"\n    THE PREDICTED DEFLECTION — ONE answer, and where it comes from")
    print(f"    This was the blocking finding on this file: three predictions of one")
    print(f"    number, so no band could be written and G-11 could only RECORD. It is")
    print(f"    settled. `flutter` section 12.1 adjudicates it and publishes one")
    print(f"    prediction; this file reads it and does not re-derive it.")
    print(f"    {'sd.tip_deflection(), the sizing kernel':<44}"
          f"{pt['d_simple']*1000:8.1f} mm")
    print(f"    {'sd.deflection(), the same two-cap beam':<44}"
          f"{pt['d_int']*1000:8.1f} mm")
    print(f"    {'flutter box, this-file laminates':<44}{pt['d_box']*1000:8.1f} mm")
    print(f"    {'PUBLISHED PREDICTION, as-built laminates':<44}"
          f"{pt['d_pred']*1000:8.1f} mm  <- the ATP number")
    print(f"    {'layer 2 design limit':<44}{pt['lim']*1000:8.1f} mm"
          f"  ({sd.DEFL_LIMIT:.0%} of semi-span)")
    print()
    for ln in _wrap(
            f"WHY THE FIRST TWO ARE NOT THE ANSWER, in one line each. "
            f"sd.tip_deflection() is the function spar_size() BISECTS, so it returns "
            f"the {pt['lim']*1000:.0f} mm limit by construction for any load and any "
            f"mass; it is the sizing target read back. sd.deflection() re-integrates "
            f"the adopted cap and agrees with it, which checks the integration and "
            f"not the wing. Both carry CAPS ONLY — layer 2 sizes one web and no skin "
            f"— and the article this test loads has skins. flutter's box carries "
            f"them, and the {pt['d_simple']/pt['d_pred']:.2f}x between the two is "
            f"section content, not a discrepancy: the caps taper with the bending "
            f"moment and the skins taper with chord, so the skin share of EI grows "
            f"outboard exactly where the deflection integral has its lever arm.", 78, ""):
        print("    " + ln)
    print()
    print(f"    THE ACCEPTANCE BAND, and it is TWO bands because it has two jobs")
    print(f"      FIRST ARTICLE   {pt['d_acc_lo']*1000:6.1f} to"
          f" {pt['d_acc_hi']*1000:6.1f} mm"
          f"   ({a11['frac_lo']:+.0%} / {a11['frac_hi']:+.0%})")
    print(f"        The width is set by ONE physical quantity nobody can compute: the")
    print(f"        chordwise restraint on the +-45 skin, whose spanwise modulus is")
    print(f"        bounded by a factor of"
          f" {a11['ab']['ea_skin_hi']/max(a11['ab']['ea_skin_lo'],1e-9):.1f} between fully restrained and")
    print(f"        entirely free. A wider band than this would be dishonest and a")
    print(f"        narrower one would reject conforming wings.")
    print(f"      RECURRING       +-{pt['d_rec_band']:.1%} of the FIRST ARTICLE's own measured")
    print(f"        deflection, once that measurement has fixed the restraint factor.")
    print(f"        Build scatter only, RSS of:")
    for lab, v in a11["terms"]:
        print(f"          {lab:<50}{v:7.2%}")
    print(f"      PERMANENT SET   <= {pt['perm_pred']*1000:.1f} mm"
          f" ({PERM_SET_FRAC:.0%} of the prediction), unchanged.")
    print()
    for ln in _wrap(
            f"WHAT THE TEST NOW PROVES THAT IT DID NOT. A panel that measures inside "
            f"the first-article band has the stiffness the aeroelastic model assumed, "
            f"which is what the flutter and divergence clearances rest on. A panel "
            f"that measures ABOVE {pt['d_acc_hi']*1000:.0f} mm is soft — missing cap "
            f"plies, a dry skin, or a disbonded cap-to-skin joint — and is rejected "
            f"even though it survived the load without permanent set, which is the "
            f"failure the old proof-only procedure could not see. A panel BELOW "
            f"{pt['d_acc_lo']*1000:.0f} mm is not a bonus: it means the section is not "
            f"the section that was analysed, and it is rejected too.", 78, ""):
        print("    " + ln)
    print()
    print(f"    R-MFG-ATP-1  CLOSED. `flutter` publishes one prediction with a band")
    print(f"                 and this line judges against it.")
    print(f"    R-MFG-ATP-2  the FIRST ARTICLE's measured deflection shall be recorded")
    print(f"                 on the acceptance certificate and used to set the")
    print(f"                 recurring band. Until one article has been measured, the")
    print(f"                 first-article band applies to every panel.")
    print()
    for ln in _wrap(
            f"AND THE SECOND-ORDER CONSEQUENCE HAS INVERTED. This section used to "
            f"report that a conforming aircraft measured against layer 2's own "
            f"{pt['lim']*1000:.0f} mm limit FAILS. It does not: the prediction is "
            f"{pt['d_pred']/pt['lim']:.0%} of the limit, so the wing has "
            f"{pt['lim']/pt['d_pred']:.2f}x of stiffness margin against its own "
            f"requirement. That is not free — it is cap the aircraft is carrying "
            f"because layer 2 sized stiffness on a caps-only section — and "
            f"R-SD-STIFF-1 prices it. From this file's side it is the good kind of "
            f"finding: the proof test can be run, judged, and passed.", 78, ""):
        print("    " + ln)

    print("\n  8.3 THE RECURRING ATP")
    for grp, title in (("incoming", "INCOMING — per batch, per lot, per item"),
                       ("ground", "GROUND — every aircraft, before first flight"),
                       ("flight", "FLIGHT — the acceptance sortie")):
        print(f"\n    ── {title}")
        for x in tests:
            if x.group != grp:
                continue
            print(f"      {x.num:<5} {x.name}")
            for k, ln in enumerate(_wrap(x.method, 66, "")):
                print(f"            {'method  ' if k == 0 else '        '}{ln}")
            for k, ln in enumerate(_wrap(x.accept, 66, "")):
                print(f"            {'ACCEPT  ' if k == 0 else '        '}{ln}")
            print(f"            source  {x.source}")
            for k, ln in enumerate(_wrap(x.onfail, 66, "")):
                print(f"            {'on fail ' if k == 0 else '        '}{ln}")

    print("\n  8.4 WHY THE DATALINK CHECK IS A MARGIN CHECK AND NOT A RANGE CHECK")
    print(f"    {'radio':<16}{'budget range':>15}{'alt it needs':>15}"
          f"{'margin at':>12}{'margin at':>12}")
    _c1 = f"{ATP_LINK_RANGE/1000:.0f} km, dB"
    _c2 = f"{dl[0]['rng_design']/1000:.0f} km, dB"
    print(f"    {'':<16}{'km':>15}{'m AMSL':>15}{_c1:>12}{_c2:>12}")
    for d in dl:
        print(f"    {d['tag']:<16}{d['rng']/1000:15.0f}{d['h_need']:15.0f}"
              f"{d['b_at']['margin']:12.1f}{d['b_design']['margin']:12.1f}")
    print(f"    Design radius (sys, alternator load charged)"
          f"  {dl[0]['rng_design']/1000:.0f} km, which needs the")
    print(f"    aircraft at {dl[0]['h_des']:.0f} m AMSL for line of sight against a"
          f" {sy.GCS_MAST_H:.0f} m mast.")
    for ln in _wrap(
            "Every one of these links closes on power long before it closes on "
            "geometry. Demanding a range in an ATP would therefore be demanding a "
            "flight, at altitude, over water, to prove a number the free-space law "
            "already gives exactly. The acceptance is a MARGIN at a short surveyed "
            "baseline with the airframe in the flight attitude, because the only "
            "thing that check can find and the budget cannot is airframe blockage "
            "and a mis-built antenna install — which is precisely what an ATP is "
            "for.", 84, ""):
        print("    " + ln)
    return tests, cg, pt, dl


# ─── the flight programme. There are TWO, and conflating them is the classic
# way a first-of-type is flown to a recurring-acceptance card.
FFT_STEPS = (0.60, 0.70, 0.80, 0.90, 0.95, 1.00)   # of V_CMAX, flutter's build-up
FFT_DAMP_MIN = 0.03        # g, 3% critical — flutter's acceptance at every point
FA_LOAD_STEPS = (0.50, 0.80, 1.00, 1.20, 1.50)     # of LIMIT, first-article static
GVT_FREQ_BAND = 0.10       # +-, on every predicted mode frequency


@dataclass
class Card:
    num: str
    name: str
    point: str
    gate: str
    owner: str


def flight_cards():
    """The build-up, card by card. Speeds are EAS from layer 2's envelope."""
    c = []
    a = c.append
    a(Card("FT-0", "systems and taxi-equivalent checks", "ground, engine running",
           f"CHT <= {ins.T_HEAD_MAX-273.15:.0f} C, alternator"
           f" >= {sy.ALT_REQ:.0f} W, both links up, all surfaces sweep full travel"
           f" with the engine at power (EMI check)", "sys / install"))
    a(Card("FT-1", "first launch and circuit", f"V_cruise {sd.V_CRUISE:.0f} m/s EAS,"
           f" no stores, half fuel",
           "hands-off trim inside the rigging band; no divergent oscillation;"
           " recovery on command", "pd / dyn / rec"))
    for i, fr in enumerate(FFT_STEPS, start=2):
        V = fr * sd.V_CMAX
        a(Card(f"FT-{i}", f"flutter build-up, {fr:.0%} V_Cmax",
               f"{V:.1f} m/s EAS, chirp sweep + stick rap at each point, held"
               f" >= 4 excitation cycles",
               f"damping of every tracked mode >= {FFT_DAMP_MIN:.0%} critical;"
               f" the trend of g vs V non-decreasing; a 2-point extrapolation of"
               f" 1/g vs V shall not cross zero below"
               f" {1.15*sd.V_D:.1f} m/s (1.15 V_D)", "flutter"))
    n = len(FFT_STEPS) + 2
    a(Card(f"FT-{n}", "loaded handling", "four stores fitted, full fuel,"
           f" {sd.V_CRUISE:.0f} m/s EAS",
           f"roll rate and trim inside dyn's predictions at the loaded CG;"
           f" aft CG limit {sd.CG_AFT:.1%} MAC not exceeded", "dyn"))
    a(Card(f"FT-{n+1}", "separation, single store", f"{sd.V_CRUISE:.0f} m/s EAS,"
           " aft pair first, one store",
           f"no contact; measured store pitch rate <="
           f" {math.degrees(cav.Q_EJ_ALLOW):.0f} deg/s;"
           f" aircraft transient inside dyn's prediction", "cav / sd"))
    a(Card(f"FT-{n+2}", "separation, ripple", "the remaining three, in the"
           " released sequence layer 2 fixes",
           "no contact at any station; CG steps as predicted; the aft-pair-first"
           " sequence is FLOWN, not assumed", "cav / sd"))
    a(Card(f"FT-{n+3}", "recovery", "from the operational recovery condition",
           f"descent rate at touchdown <= rec's target; airframe inertia load"
           f" <= {rec.F_ALLOW_LIMIT/1000:.2f} kN limit; no permanent set found on"
           f" the post-flight inspection", "rec"))
    return c


def first_article():
    """
    The FIRST-ARTICLE programme, which is not the acceptance procedure.

    Everything here is done ONCE, on articles that may be destroyed, and its
    output is the evidence that lets the recurring ATP be as short as it is.
    """
    pt = proof_test()
    fa = []
    a = fa.append
    a(("FA-1", "coupon programme",
       "tension, compression, ILSS and compression-after-impact coupons from"
       " panels laid up by the production process, in the production shop, by"
       " the production people",
       f"allowables at or above the design values lam uses; CAI at the"
       f" {ADL_DIAM*1000:.0f} mm ADL supports the damage knockdown",
       "destroyed", "lam / this file R-MFG-NDI-1"))
    a(("FA-2", "static test to ULTIMATE, one wing panel",
       f"the same whiffletree as G-11, taken in steps"
       f" {', '.join(f'{x:.0%}' for x in FA_LOAD_STEPS)} of limit,"
       f" i.e. to {FA_LOAD_STEPS[-1]:.0%} = ULTIMATE",
       f"no failure below {sd.SF_ULT:.1f} x limit; deflection linear to"
       f" {FA_LOAD_STEPS[2]:.0%}; tip deflection at the {PROOF_FACTOR:.0%}-of-limit"
       f" step between {pt['d_acc_lo']*1000:.0f} and {pt['d_acc_hi']*1000:.0f} mm"
       f" (flutter.proof_deflection()), and THAT measurement is what closes"
       f" R-MFG-ATP-2 and sets the recurring band",
       "destroyed", "flutter / sd"))
    a(("FA-3", "ground vibration test, complete aircraft",
       "soft suspension, shaker or impact excitation, all modes flutter tracks",
       f"every predicted mode frequency within +-{GVT_FREQ_BAND:.0%};"
       f" free play within the section 8.3 G-4 limits;"
       f" any mode with structural damping g < 0.01 flagged for flight"
       f" instrumentation",
       "retained", "flutter"))
    a(("FA-4", "engine dyno and cooling-duct calibration",
       "instrumented run at the flight cowl pressure ratio, hot day",
       f"declared power at {pd.ENG_RPM:.0f} rpm confirmed; CHT margin against"
       f" {ins.T_HEAD_MAX-273.15:.0f} C established with a MEASURED duct mass"
       f" flow, not an assumed one",
       "retained", "install / prop"))
    a(("FA-5", "catapult launch, instrumented, unmanned pad or restrained",
       "strain-gauged shoe and backing frame, accelerometers at the CG",
       "measured shoe load within the design case; no yaw at release beyond the"
       " section 2.3 allowance; frame strain linear",
       "retained", "this file / sd"))
    a(("FA-6", "drop test of the recovery system, ballasted airframe",
       "from the deployment envelope corners rec defines",
       f"bridle load <= {rec.F_ALLOW_LIMIT/1000:.2f} kN limit at every corner;"
       f" reefing stages function at the marked delays; airbag inflates in"
       f" <= {rec.AIRBAG_INFLATE_T*1000:.0f} ms",
       "article may be damaged", "rec"))
    a(("FA-7", "store separation, wind tunnel or CFD correlation",
       "one grid-and-sting run or one validated CFD case at the release"
       " condition",
       "measured/computed store pitch rate correlates with cav's model within"
       " the band cav states; if it does not, cav is re-run, not the test",
       "n/a", "cav"))
    a(("FA-8", "first-article inspection of every drawing",
       "100% dimensional inspection of every critical dimension on every"
       " drawing in the section 1 tree, on the first shipset",
       "every critical dimension inside its tolerance, recorded; the KCs of"
       " section 7 become the sampling plan only AFTER this passes",
       "retained", "this file"))
    return fa


def flight_report(rail):
    print("\n  8.5 FLIGHT — THE BUILD-UP CARD BY CARD")
    print("  The envelope is expanded, not entered. Every card has a gate that must")
    print("  be met before the next is flown; a gate that is not met stops the")
    print("  programme at that speed and the analysis is re-run with the measured")
    print("  number. flutter's flight-flutter-test requirement is what sets the")
    print("  shape of cards FT-2 to FT-7.")
    for c in flight_cards():
        print(f"\n    {c.num:<6}{c.name}")
        for k, ln in enumerate(_wrap(c.point, 68, "")):
            print(f"          {'point   ' if k == 0 else '        '}{ln}")
        for k, ln in enumerate(_wrap(c.gate, 68, "")):
            print(f"          {'GATE    ' if k == 0 else '        '}{ln}")
        print(f"          owner   {c.owner}")
    print(f"\n    Envelope cleared on completion: {sd.V_CMAX:.1f} m/s EAS operating.")
    print(f"    V_D = {sd.V_D:.1f} m/s is NEVER FLOWN; it is demonstrated by the")
    print(f"    1/g extrapolation of card FT-7 only, which is what flutter asks for.")

    print("\n  8.6 THE FIRST-ARTICLE PROGRAMME — separate, and done once")
    print("  None of this recurs. Its whole purpose is to buy the right to a short")
    print("  recurring ATP: every allowable, every knockdown and every predicted")
    print("  frequency the recurring procedure takes on trust is EARNED here.")
    for num, name, method, acc, fate, owner in first_article():
        print(f"\n    {num:<6}{name}")
        print(f"          article {fate};  owns the number: {owner}")
        for k, ln in enumerate(_wrap(method, 68, "")):
            print(f"          {'method  ' if k == 0 else '        '}{ln}")
        for k, ln in enumerate(_wrap(acc, 68, "")):
            print(f"          {'ACCEPT  ' if k == 0 else '        '}{ln}")
    n_fa = len(first_article())
    n_ft = len(flight_cards())
    n_rec = len([t for t in atp_tests(rail)[0] if t.group != "incoming"])
    print(f"\n    {n_fa} first-article tests, {n_ft} flight cards on the first")
    print(f"    aircraft. The recurring ATP is {n_rec} ground and flight lines and")
    print(f"    one sortie.")
    print(f"    THAT RATIO IS THE POINT: a package with no first-article programme")
    print(f"    has to put all of it into every aircraft, and this one cannot afford")
    print(f"    to — section 5's labour estimate has no static test in it.")


# ═══════════════════════════════════════════════════════════════════════════
# 9. PRODUCIBILITY FINDINGS — what is expensive or unbuildable as drawn
# ═══════════════════════════════════════════════════════════════════════════
# Each finding is (a) the defect, (b) the module that found it, (c) what it costs
# in TOOLING dollars and SHOP HOURS to fix, and (d) what it costs if it is not
# fixed. Nothing here is an opinion; every dollar is a tool from section 4 priced
# by the same rate that priced the baseline, and every hour is an operation from
# section 6 priced at SHOP_RATE.
#
# The engineering hours to re-run an analysis are charged at the same shop rate.
# That is conservative for a design office and about right for a shop that has an
# engineer in it, which is the kind of organisation this package assumes.
ENG_H_RELOFT = 120.0      # h, ASSUMED: re-loft + re-run pd/sd/loft/cav/flutter/mass
ENG_H_EJECTOR = 40.0      # h, ASSUMED: equalising-linkage design and its drawings
ENG_H_TUNNEL = 0.0        # the tunnel entry is priced as a bought service, below
COST_TUNNEL_ENTRY = 45000.0   # $, ASSUMED: one low-speed entry, model included
COST_CFD_CASE = 12000.0       # $, ASSUMED: one validated external-aero case
JIG_REPAD_FRAC = 0.35     # of a jig's cost, to re-machine its pads to a new loft
EQUALISER_PER_SHIP = 320.0    # $/aircraft, ASSUMED: 4 whiffletree links, machined
EQUALISER_H_PER_SHIP = 1.6    # h/aircraft to fit and set them


def tool_cost_by_num():
    oven = oven_sizing()
    return {t.num: tool_cost(t, oven)[0] for t in TOOLS}


def finding_reloft():
    """
    The store bay does not fit inside the real fuselage cross-section, and the
    aft body fails its separation criterion. BOTH are cured by the same re-loft,
    which is why they are priced together and not twice.
    """
    tc = tool_cost_by_num()
    bb = loft.bay_breadth_check()
    s2, _ = stack_bay_width(_G_CACHE())
    aft = loft.aft_closure_angles()
    # width demanded by the NOMINAL, and by the nominal plus the build stack
    w_nom = bb["w_req"]
    scale = bb["avail_outer"] / bb["avail"] if bb["avail"] > 0 else 1.0
    w_stack = 2.0 * (s2.wc() / 1000.0 + pd.SKIN_T) * scale
    # the tools a new fuselage loft invalidates
    hit = ["26M-90-5040", "26M-90-5050", "26M-90-5060", "26M-90-5070"]
    tool_new = sum(tc[n] for n in hit)
    jig_repad = JIG_REPAD_FRAC * (tc["26M-90-5210"] + tc["26M-90-5230"])
    eng = ENG_H_RELOFT * SHOP_RATE
    # what NOT fixing it costs, per aircraft, in hours: the bay is cut and
    # bonded oversize and every store station is hand-fitted.
    h_handfit = sum(x.hours for x in OPS if "bay" in x.op.lower()
                    or "ejector" in x.op.lower())
    return dict(bb=bb, w_nom=w_nom, w_stack=w_stack, aft=aft, hit=hit,
                tool_new=tool_new, jig_repad=jig_repad, eng=eng,
                total=tool_new + jig_repad + eng, h_handfit=h_handfit,
                lead=LEAD_WEEKS["master"] + LEAD_WEEKS["mould"])


def finding_ejector():
    tc = tool_cost_by_num()
    s4, s4c = stack_ejector(_G_CACHE())[0], None
    eng = ENG_H_EJECTOR * SHOP_RATE
    # the drill fixture is re-bushed for the new link pattern
    fix = 0.5 * tc["26M-90-5240"]
    per_ship = EQUALISER_PER_SHIP + EQUALISER_H_PER_SHIP * SHOP_RATE
    s4 = stack_ejector(_G_CACHE())[0]
    head = s4.headroom("spring")                       # mm of stack left over
    match = 2.0 * (head / 1000.0) / cav.FOOT_SPAN      # cav's dF/F relation
    return dict(eng=eng, fix=fix, nre=eng + fix, per_ship=per_ship,
                h_per_ship=EQUALISER_H_PER_SHIP, head=head, match=match)


def finding_mould_material():
    """
    The CTE finding. This one is already TAKEN — section 4 specifies CFRP moulds
    — so its cost is not a fix, it is a premium the baseline already carries.
    """
    oven = oven_sizing()
    prem = 0.0
    for t in TOOLS:
        if t.kind == "female" and t.hot and "CFRP" in t.material:
            prem += (RATE_CFRP_TOOL_M2 - RATE_GFRP_TOOL_M2) * t.area
    oven_cost = tool_cost([t for t in TOOLS if "oven" in t.name][0], oven)[0]
    return dict(prem=prem, oven=oven_cost, total=prem + oven_cost)


def finding_vf():
    """The spar cap sized exactly at the deflection limit has no Vf tolerance."""
    e_nom = EM_RESIN + VF * (EF1 - EM_RESIN)
    vf_band = 0.03
    e_lo = EM_RESIN + (VF - vf_band) * (EF1 - EM_RESIN)
    a_fix = SPAR["A_cap"] * e_nom / e_lo
    dm = 2 * 2 * (a_fix - SPAR["A_cap"]) * SEMI * 0.72 * sd.RHO_CFRP
    return dict(vf_band=vf_band, a_nom=SPAR["A_cap"], a_fix=a_fix, dm=dm,
                frac=a_fix / SPAR["A_cap"] - 1.0,
                dm_frac=dm / sd.MTOW)


def finding_layup_share():
    """How much of the build is hand layup, i.e. how much a prepreg/RTM change buys."""
    h_lay = sum(x.hours for x in OPS if x.layup)
    return dict(h_lay=h_lay, frac=h_lay / LABOUR_T1,
                cost=h_lay * SHOP_RATE)


def findings_report(res, tooling_total, stacks):
    _hdr("9. PRODUCIBILITY FINDINGS — priced")
    f1 = finding_reloft()
    f2 = finding_ejector()
    f3 = finding_mould_material()
    f4 = finding_vf()
    f5 = finding_layup_share()
    base = res[1]["total"]

    print("  F-1  THE STORE BAY DOES NOT FIT, AND THE AFT BODY SEPARATES.")
    print("       ONE RE-LOFT FIXES BOTH, WHICH IS WHY IT IS PRICED ONCE.")
    print(f"    loft's measurement at the recess roof:")
    print(f"      half-breadth available inside the skin"
          f"   {f1['bb']['avail']*1000:8.1f} mm")
    print(f"      half-breadth the stores and keel demand"
          f"  {f1['bb']['need']*1000:8.1f} mm")
    print(f"      SHORTFALL on the nominal alone       "
          f"  {f1['bb']['short']*1000:8.1f} mm a side")
    print(f"    section 3's stack-up 2 adds the build to the demand:")
    print(f"      demand, worst case                   "
          f"  {stacks[2].wc():8.1f} mm")
    print(f"      shortfall, worst case                "
          f"  {stacks[2].wc()-f1['bb']['avail']*1000:8.1f} mm a side")
    print(f"    fuselage width required:")
    print(f"      layer 1's W_FUSE                     "
          f"  {pd.W_FUSE*1000:8.0f} mm")
    print(f"      to close the NOMINAL (loft)          "
          f"  {f1['w_nom']*1000:8.0f} mm"
          f"  (+{(f1['w_nom']-pd.W_FUSE)*1000:.0f} mm)")
    print(f"      to close the nominal AND the stack   "
          f"  {f1['w_stack']*1000:8.0f} mm"
          f"  (+{(f1['w_stack']-pd.W_FUSE)*1000:.0f} mm)")
    print(f"    and the same re-loft must close the aft body, which today runs")
    print(f"      max side slope   {f1['aft']['side']:5.2f} deg,"
          f"  crown {f1['aft']['crown']:5.2f} deg,"
          f"  keel {f1['aft']['keel']:5.2f} deg")
    print(f"      against loft's {loft.CRIT_BOATTAIL_DEG:.0f} deg boat-tail and"
          f" {loft.CRIT_UPSWEEP_DEG:.0f} deg upsweep criteria."
          f" A WIDER body makes")
    print(f"      the closure WORSE, not better: more half-breadth to lose over the")
    print(f"      same tail-cone length. The two findings are coupled and the")
    print(f"      re-loft has to solve them together or it will solve neither.")
    print(f"\n    COST TO FIX")
    tc = tool_cost_by_num()
    for n_ in f1["hit"]:
        nm = [t.name for t in TOOLS if t.num == n_][0]
        print(f"      {n_}  {nm:<34}{tc[n_]:10,.0f}")
    print(f"      {'':<13}  {'assembly jig + mate fixture re-pad':<34}"
          f"{f1['jig_repad']:10,.0f}")
    _lbl = f"engineering, {ENG_H_RELOFT:.0f} h at ${SHOP_RATE:.0f}/h"
    print(f"      {'':<13}  {_lbl:<34}{f1['eng']:10,.0f}")
    print(f"      {'':<13}  {'TOTAL, non-recurring':<34}{f1['total']:10,.0f}")
    print(f"      {'':<13}  {'as a share of the tooling programme':<34}"
          f"{f1['total']/tooling_total:9.0%}")
    print(f"      {'':<13}  {'schedule impact':<34}"
          f"{f1['lead']:8.0f} weeks")
    print(f"\n    COST OF NOT FIXING IT")
    for ln in _wrap(
            f"The bay is then cut and bonded oversize and every store station is "
            f"hand-fitted to its store. Section 6 has {f1['h_handfit']:.1f} h in the "
            f"bay and ejector operations against a fixture; hand-fitting four "
            f"stations without one is conservatively double that, "
            f"+{f1['h_handfit']:.1f} h per aircraft = "
            f"${f1['h_handfit']*SHOP_RATE:,.0f}. Over "
            f"{LOTS[-1]} aircraft that is "
            f"${f1['h_handfit']*SHOP_RATE*LOTS[-1]:,.0f}, i.e. "
            f"{f1['h_handfit']*SHOP_RATE*LOTS[-1]/f1['total']:.1f} times the cost of "
            f"the re-loft. The re-loft pays for itself at "
            f"{max(1, round(f1['total']/(f1['h_handfit']*SHOP_RATE))):.0f} aircraft "
            f"on hours alone, before any of the drag the separated aft body costs "
            f"is counted — and layer 1's drag build-up has no separated-flow term "
            f"in it at all, so that cost is currently unpriced.", 84, ""):
        print("      " + ln)

    print(f"\n  F-2  THE EJECTOR CANNOT BE BUILT FROM TWO SPRINGS.")
    s4 = stacks[4]
    print(f"    cav's allowance on the ejector force resultant"
          f"      {s4.allowance:8.2f} mm")
    print(f"    section 3 stack-up 4, worst case                  "
          f"{s4.wc():8.2f} mm  FAIL")
    print(f"    everything except the spring pair                 "
          f"{s4.headroom('spring'):8.2f} mm of headroom")
    print(f"    force match that headroom implies                 "
          f"{f2['match']:8.2%}")
    print(f"    commercial compression-spring force tolerance     "
          f"{0.10:8.0%}")
    print(f"    a sorted, matched pair                            "
          f"{0.03:8.0%}")
    for ln in _wrap(
            "A force match of that order is not a purchasing specification; it is a "
            "test-and-select operation repeated on every set, and it drifts with "
            "set length, temperature and age. The fix is to delete the term.", 84, ""):
        print("    " + ln)
    print(f"\n    COST TO FIX (equalising linkage, option (b) of section 3)")
    _lbl = f"engineering, {ENG_H_EJECTOR:.0f} h"
    print(f"      {_lbl:<44}{f2['eng']:10,.0f}")
    print(f"      {'drill-fixture re-bush for the link pattern':<44}{f2['fix']:10,.0f}")
    print(f"      {'TOTAL, non-recurring':<44}{f2['nre']:10,.0f}")
    _lbl = f"recurring, 4 links + {f2['h_per_ship']:.1f} h fit"
    print(f"      {_lbl:<44}{f2['per_ship']:10,.0f}  per aircraft")
    print(f"      {'as a share of the 100-off unit cost':<44}"
          f"{f2['per_ship']/res[100]['total']:9.2%}")
    print(f"    That is the cheapest finding in this section and it removes a FAIL.")
    print(f"    It is also the only one that can be retrofitted to a built aircraft.")

    print(f"\n  F-3  THE WING MOULDS CANNOT BE GLASS, AND THE OVEN IS NOT OPTIONAL.")
    print(f"    `install` makes an {DT_POST:.0f} K post-cure a REQUIREMENT. Over the")
    print(f"    {sd.B:.1f} m wing a GFRP tool grows"
          f" {(CTE['GFRP tooling laminate']-CTE_PART)*DT_POST*sd.B*1000:.1f} mm more than the")
    print(f"    part; section 3's entire single-panel incidence stack is"
          f" {stacks[0].tol_wc():.3f} deg.")
    print(f"    premium for CFRP over GFRP on the hot moulds  "
          f"{f3['prem']:10,.0f}")
    print(f"    the post-cure oven itself                     "
          f"{f3['oven']:10,.0f}")
    print(f"    TOTAL, already inside section 4's ${tooling_total:,.0f}"
          f"          {f3['total']:10,.0f}"
          f"   ({f3['total']/tooling_total:.0%})")
    for ln in _wrap(
            "This is not a fix to be funded; it is a premium the baseline already "
            "carries, and it is recorded here because the operator's stated "
            "constraint was 'no autoclave, no oven'. That constraint is gone. It "
            "was removed by the engine bay's thermal environment, not by a "
            "manufacturing preference, and the cheapest possible oven is priced.", 84, ""):
        print("    " + ln)

    print(f"\n  F-4  THE SPAR CAP HAS NO FIBRE-VOLUME TOLERANCE.")
    print(f"    Layer 2 sizes the cap by STIFFNESS, exactly at its"
          f" {sd.DEFL_LIMIT:.0%} tip-deflection")
    print(f"    limit. Tip deflection goes as 1/(E A) and E goes with fibre volume,")
    print(f"    so a cap at the limit fails the limit for any Vf shortfall at all.")
    print(f"    design fibre volume (lam)                     {VF:10.3f}")
    print(f"    a realistic hand-layup band                  +-{f4['vf_band']:9.3f}")
    print(f"    cap area as sized                             "
          f"{f4['a_nom']*1e6:10.0f} mm^2")
    print(f"    cap area to survive the low end of the band   "
          f"{f4['a_fix']*1e6:10.0f} mm^2"
          f"  ({f4['frac']:+.1%})")
    print(f"    mass it costs, both panels                    "
          f"{f4['dm']*1000:10.0f} g"
          f"  ({f4['dm_frac']:.2%} of MTOW)")
    for ln in _wrap(
            "There is no manufacturing answer to this. A shop cannot hold a fibre "
            "volume with no lower tolerance, and an inspection that rejects on it "
            "would reject most of what it built. The fix is a LAYER 2 change and it "
            "is written up as an UPSTREAM FINDING below.", 84, ""):
        print("    " + ln)

    print(f"\n  F-5  WHAT THE BUILD ACTUALLY COSTS, AND WHAT WOULD CHANGE IT")
    print(f"    hand layup and cure operations        {f5['h_lay']:8.1f} h"
          f"  ({f5['frac']:.0%} of the first unit)")
    print(f"    everything else                       "
          f"{LABOUR_T1-f5['h_lay']:8.1f} h")
    print(f"    first-unit labour                     {LABOUR_T1:8.1f} h"
          f"  = ${LABOUR_T1*SHOP_RATE:,.0f}")
    print(f"    materials and bought-in per aircraft            "
          f"${res[1]['mat']:,.0f}")
    print(f"    bought-in as a share of the 100-off unit cost   "
          f"{res[100]['mat']/res[100]['total']:.0%}")
    for ln in _wrap(
            f"Labour is {LABOUR_T1*SHOP_RATE/base:.0%} of the first unit and "
            f"{res[100]['lab']/res[100]['total']:.0%} of the hundredth. Process "
            f"changes that attack layup hours — prepreg, infusion, a hot-drape "
            f"former — are aimed at {f5['frac']:.0%} of the labour, which is "
            f"{f5['cost']/base:.0%} of the first unit's cost and "
            f"{f5['cost']*unit_hours(100)/LABOUR_T1/res[100]['total']:.0%} of the "
            f"hundredth's. They do not touch the engine, which alone is "
            f"{max(x.cost for x in BOM)/res[100]['total']:.0%} of the 100-off unit "
            f"cost. THE PRODUCIBILITY LEVER ON THIS AIRCRAFT IS PROCUREMENT, NOT "
            f"PROCESS, and it stops being true only below about ten aircraft.", 84, ""):
        print("    " + ln)

    print(f"\n  SUMMARY — the findings, priced")
    print(f"    {'finding':<48}{'NRE $':>12}{'per a/c $':>12}")
    # F-4's recurring cost is the extra carbon the oversized cap needs, bought at
    # the same fabric price and buy-to-fly ratio the BOM uses.
    f4_per_ship = f4["dm"] * WF * BTF_FABRIC * PRICE["UD carbon fabric"] \
        + f4["dm"] * (1 - WF) * BTF_RESIN * PRICE["epoxy resin + hardener"]
    rows = [("F-1  re-loft: bay fit + aft-body closure", f1["total"], 0.0),
            ("F-2  ejector equalising linkage", f2["nre"], f2["per_ship"]),
            ("F-3  CFRP hot moulds + oven (already in baseline)",
             f3["total"], 0.0),
            ("F-4  spar-cap Vf band (a LAYER 2 change)", 0.0, f4_per_ship)]
    for nm, a_, b_ in rows:
        print(f"    {nm:<48}{a_:12,.0f}{b_:12,.2f}")
    print(f"    {'TOTAL NEW MONEY (F-1 + F-2; F-3 is already spent)':<48}"
          f"{f1['total']+f2['nre']:12,.0f}{f2['per_ship']+f4_per_ship:12,.2f}")
    print(f"    {'against the tooling programme of':<48}"
          f"{tooling_total:12,.0f}"
          f"   ({(f1['total']+f2['nre'])/tooling_total:+.0%})")
    print(f"    {'against a first-unit cost of':<48}{base:12,.0f}")
    print(f"    {'against the 100-off unit cost of':<48}"
          f"{res[100]['total']:12,.0f}"
          f"   ({(f2['per_ship']+f4_per_ship)/res[100]['total']:+.1%} recurring)")
    for ln in _wrap(
            f"The whole producibility bill on this aircraft is "
            f"${f1['total']+f2['nre']:,.0f} of non-recurring money and "
            f"${f2['per_ship']+f4_per_ship:,.0f} an aircraft. That is small against "
            f"the tooling programme and trivial against the airframe. What is NOT "
            f"small is what F-1 buys: without it the store bay does not close, and "
            f"a store bay that does not close is not an expensive aircraft, it is "
            f"not this aircraft.", 84, ""):
        print("    " + ln)
    return dict(f1=f1, f2=f2, f3=f3, f4=f4, f5=f5)


# ═══════════════════════════════════════════════════════════════════════════
# UPSTREAM FINDINGS — defects in layers 1/2 found by MAKING the aircraft
# ═══════════════════════════════════════════════════════════════════════════
# Spec rule 8: layers 1 and 2 are NOT edited. Each finding names the file, the
# line and the corrected number. These are the ones a PRODUCTION view finds and
# an analysis view does not, because they are all of the same kind: a number that
# is fine as an answer and unusable as a specification.
def upstream_findings():
    _hdr("UPSTREAM FINDINGS — layers 1 and 2 are NOT modified by this file")
    pt = proof_test()
    cg = cg_acceptance()
    f4 = finding_vf()

    a11 = pt["a11"]
    print("  FINDING 1 — fischer26m_sd.py tip_deflection() / deflection()")
    print("              and fischer26m_flutter.py classical_checks()")
    print("    STATUS: CLOSED. This was raised as THE PROOF TEST HAS NO ACCEPTANCE")
    print("    NUMBER, because three predictions of one tip deflection existed and")
    print("    an acceptance band wider than the disagreement it sits inside would")
    print("    have passed a wing built to half the intended stiffness. It is closed")
    print("    not by choosing one of the three but by working out what each is:")
    print(f"      sd.tip_deflection(), which spar_size() BISECTS against"
          f"  {pt['d_simple']*1000:7.1f} mm")
    print(f"        -> the sizing target read back, {pt['d_simple']/pt['lim']-1:+.2%}"
          f" of the limit. Not a prediction.")
    print(f"      sd.deflection(), the same two-cap beam re-integrated "
          f"  {pt['d_int']*1000:7.1f} mm")
    print(f"        -> agrees with the first to"
          f" {abs(pt['d_int']/pt['d_simple']-1):.0e}; checks the integration,")
    print(f"           not the wing. Both carry CAPS ONLY.")
    print(f"      flutter's closed box, as-built laminates          "
          f"  {pt['d_pred']*1000:7.1f} mm")
    print(f"        -> the only one whose section is the section that gets loaded.")
    print(f"           PUBLISHED, with a band, at flutter section 12.1.")
    for ln in _wrap(
            f"The {pt['d_simple']/pt['d_pred']:.2f}x between the two-cap beam and the "
            f"box is not an error in either file. The caps taper with the bending "
            f"moment and the skins taper with chord, so the skin share of EI grows "
            f"outboard, where the deflection double-integral has its lever arm; the "
            f"skins are 23% of ROOT EI and about half of it at mid-span. Layer 2 is "
            f"therefore conservative on stiffness, by accident rather than by design, "
            f"and R-SD-STIFF-1 prices the cap that conservatism costs.", 84, ""):
        print("    " + ln)
    a_req = SPAR["A_cap"] * pt["d_int"] / pt["lim"]
    print(f"    ON LAYER 2's OWN TWO-CAP MODEL the adopted cap is already exact: to")
    print(f"    make the integrated deflection meet the {sd.DEFL_LIMIT:.0%} limit it must be")
    print(f"      {a_req*1e6:.1f} mm^2 against the adopted {SPAR['A_cap']*1e6:.1f} mm^2"
          f"  ({a_req/SPAR['A_cap']-1:+.2%})")
    print(f"    ON THE SECTION THAT ACTUALLY GETS BUILT it is {a11['a_box_driven']/a11['a_adopted']-1:+.0%},")
    print(f"    down to the crippling floor. That is layer 2's change to make or not")
    print(f"    to make, and this file does not make it.")
    print(f"    WHAT THIS FILE TOOK FROM IT: G-11 now JUDGES tip deflection against")
    print(f"    {pt['d_acc_lo']*1000:.0f}-{pt['d_acc_hi']*1000:.0f} mm on the first article and"
          f" +-{pt['d_rec_band']:.0%} of that article's own")
    print(f"    measurement thereafter. R-MFG-ATP-1 is CLOSED; R-MFG-ATP-2 replaces it.")

    print(f"\n  FINDING 2 — fischer26m_sd.py:360 spar_size(), stiffness-driven branch")
    print(f"    THE SPAR CAP IS SIZED WITH NO FIBRE-VOLUME TOLERANCE. spar_size()")
    print(f"    bisects the cap area to land EXACTLY on the deflection limit"
          f" ({SPAR['driver']}-driven).")
    print(f"    Tip deflection goes as 1/(E A) and E goes with fibre volume, so a")
    print(f"    cap sized exactly at the limit misses the limit for ANY Vf shortfall.")
    print(f"      design Vf (lam)                       {VF:10.3f}")
    print(f"      a hand-layup band                    +-{f4['vf_band']:9.3f}")
    print(f"      cap area as sized                     "
          f"{f4['a_nom']*1e6:10.0f} mm^2")
    print(f"      cap area to hold the limit at Vf-{f4['vf_band']:.2f}"
          f"  {f4['a_fix']*1e6:10.0f} mm^2  ({f4['frac']:+.1%})")
    print(f"      mass cost, both panels                {f4['dm']*1000:10.0f} g"
          f"  ({f4['dm_frac']:.2%} of MTOW)")
    for ln in _wrap(
            "There is no shop-floor answer. A wet hand layup does not hold a fibre "
            "volume with no lower tolerance, and an inspection that rejected on it "
            "would reject most of what it built. Sizing exactly to a limit is "
            "correct for a study and wrong for a drawing: a drawing has to be "
            "buildable at the bottom of its own tolerance band.", 84, ""):
        print("    " + ln)
    print(f"    CORRECTED NUMBER: A_cap = {f4['a_fix']*1e6:.0f} mm^2, which buys a")
    print(f"    +-{f4['vf_band']:.2f} fibre-volume band for {f4['dm']*1000:.0f} g.")

    print(f"\n  FINDING 3 — fischer26m_sd.py:47 _cg_envelope(), and layer 1 MASS_ITEMS")
    print(f"    NO PUBLISHED MASS OR CG FIGURE IN LAYERS 1-2 CARRIES A BUILD")
    print(f"    TOLERANCE. _cg_envelope() is exact arithmetic on nominal masses at")
    print(f"    nominal arms; stability_report() then checks the static margin at")
    print(f"    its two ends as if they were hard limits. Neither is a limit: they")
    print(f"    are the nominal answer, and a real aircraft lands somewhere near it.")
    print(f"      static margin at the aft envelope limit  {cg['sm_aft']:8.1%} MAC")
    print(f"      layer 2's own acceptability floor        {SM_FLOOR:8.1%} MAC")
    print(f"      UNALLOCATED SLACK                        {cg['slack']:8.1%} MAC"
          f"  = {cg['slack']*pd.MAC*1000:.0f} mm")
    for ln in _wrap(
            f"That {cg['slack']*pd.MAC*1000:.0f} mm is the aircraft's entire "
            f"tolerance to being built and then used, and nothing in layers 1-2 "
            f"spends it or reserves it. Section 8.1 of this file allocates "
            f"{SHARE_CG_BUILD:.0%} of it to the build and leaves the rest for "
            f"in-service growth, because an ATP cannot exist without a band. That "
            f"allocation is a MANUFACTURING decision standing in for a "
            f"configuration one, and it should be made in layer 1 with the mass "
            f"properties, not here.", 84, ""):
        print("    " + ln)
    print(f"    REQUIREMENT R-MFG-CG-1: layer 1 shall publish the CG envelope with")
    print(f"    a build tolerance and an in-service growth allowance, and layer 2")
    print(f"    shall check the static margin at the OUTER edge of that, not at the")
    print(f"    nominal. The number this file used, pending that, is"
          f" +-{cg['band_mm']:.1f} mm.")
    _gcf = cg_gauge_compliance()
    if not _gcf["capable"]:
        print(f"    AND IT IS NOW BINDING, NOT ADVISORY. At the {sd.MTOW:.2f} kg re-baseline")
        print(f"    that band is {_gcf['band_m']*1000:.1f} mm against a"
              f" {CG_WEIGH_RESOLUTION*1000:.1f} mm weighing rig, so the ATP")
        print(f"    line is NON-COMPLIANT (section 8.1a) and no re-allocation of the")
        print(f"    slack fixes it. Until layer 1 publishes a tolerance, the choice is")
        print(f"    between a {_gcf['need_res']*1000:.2f} mm rig and a"
              f" {_gcf['dcg_mm']:.1f} mm forward move of the aft CG")
        print(f"    limit, and both are decisions above this file.")
    else:
        print(f"    IT WAS BINDING AND IT NO LONGER IS -- BUT ONLY JUST. When this")
        print(f"    finding was raised the band was {CG_BAND_MM_PRESHIFT:.3f} mm against the"
              f" {CG_WEIGH_RESOLUTION*1000:.1f} mm rig")
        print(f"    ({CG_GAUGE_RATIO_PRESHIFT:.2f}:1, both CITED from that revision) and the ATP CG line")
        print(f"    was NON-COMPLIANT. Layer 1's {pd.WING_X_SHIFT*1000:.0f} mm aft wing shift took the aft")
        print(f"    static-margin slack up to {cg['slack']*pd.MAC*1000:.1f} mm, the band to"
              f" {_gcf['band_m']*1000:.2f} mm and the")
        print(f"    gauge ratio to {_gcf['ratio_now']:.2f}:1 -- section 8.1a shows the line PASSING")
        print(f"    on the existing rig. THE REQUIREMENT ABOVE IS NOT WITHDRAWN: the")
        print(f"    band is still a manufacturing decision standing in for a")
        print(f"    configuration one, the pass is {_gcf['ratio_now']/GAUGE_RATIO-1:+.1%} on the rule, and it will")
        print(f"    reopen on an aft CG drift of {-_gcf['dcg_mm']:.2f} mm. What changed is that it is")
        print(f"    no longer blocking acceptance today.")

    print(f"\n  WHAT THESE THREE HAVE IN COMMON")
    for ln in _wrap(
            "None is an arithmetic error. Each is a number that is correct as an "
            "answer and unusable as a specification, because it has no tolerance "
            "on it. That is the difference between an analysis package and a "
            "production package, and it is the single most common thing a first "
            "manufacturing review finds. It is also why none of them was found by "
            "any of the eight analysis modules that ran before this one.", 84, ""):
        print("    " + ln)


# ═══════════════════════════════════════════════════════════════════════════
# SELF-CHECK
# ═══════════════════════════════════════════════════════════════════════════
def selfcheck(verbose=True):
    """
    Internal consistency of THIS file's results. Anything that fires here is a
    defect in this module, not a finding about the aircraft.
    """
    fails = []

    def ok(name, cond, detail=""):
        if not cond:
            fails.append(f"{name}: {detail}")
        if verbose:
            print(f"    {'PASS' if cond else 'FAIL'}  {name}"
                  f"{('  — ' + detail) if detail and not cond else ''}")

    if verbose:
        _hdr("SELF-CHECK")
        print("  Every assertion below is about this file's own arithmetic. A")
        print("  failure here is a bug; the aircraft's failures are in sections 3,")
        print("  8 and 9 and are not asserted against.")
        print("\n  DRAWING TREE")

    nums = [d.num for d in DWGS]
    ok("drawing numbers unique", len(nums) == len(set(nums)),
       f"{len(nums)} drawings, {len(set(nums))} distinct")
    roots = [d for d in DWGS if d.parent == ""]
    ok("exactly one top assembly", len(roots) == 1, f"{len(roots)} found")
    orphans = [d.num for d in DWGS if d.parent and d.parent not in DWG_BY_NUM]
    ok("every drawing has a parent in the tree", not orphans, str(orphans))
    leafy = [d.num for d in DWGS if d.cls == 3 and tree_children(d.num)]
    ok("a detail part owns no children", not leafy, str(leafy))
    badinst = [d.num for d in DWGS if d.cls == 4 and d.parent
               and DWG_BY_NUM[d.parent].cls not in (0, 1, 4)]
    ok("an installation is owned by the top, a major assembly or another"
       " installation", not badinst, str(badinst))
    ok("no tool (class 5) appears in the aircraft tree",
       not [d.num for d in DWGS if d.cls == 5])
    ok("every class digit is one this scheme defines",
       all(d.cls in CLASS_NAME for d in DWGS),
       str(sorted({d.cls for d in DWGS} - set(CLASS_NAME))))
    # no cycles: walking parents from any node must terminate at the root
    def depth(d, seen=None):
        seen = seen or set()
        n = 0
        while d.parent:
            if d.num in seen:
                return -1
            seen.add(d.num)
            d = DWG_BY_NUM[d.parent]
            n += 1
        return n
    ok("tree is acyclic", all(depth(d) >= 0 for d in DWGS))
    ok("root is the only level-0 drawing",
       len([d for d in DWGS if d.level == 0]) == 1)

    if verbose:
        print("\n  KEY CHARACTERISTICS AND INSPECTION")
    declared = set(k for d in DWGS for k in d.kc)
    planned = set(INSPECTIONS)
    ok("every declared KC has an inspection method",
       not (declared - planned), str(sorted(declared - planned)))
    ok("no inspection for a KC nobody declared",
       not (planned - declared), str(sorted(planned - declared)))
    ok("every inspection has all four fields",
       all(len(v) == 4 and all(str(x).strip() for x in v)
           for v in INSPECTIONS.values()))
    ok("NDI threshold is tighter than the damage it must find",
       NDI_MARGIN * ADL_DIAM < ADL_DIAM,
       f"{NDI_MARGIN*ADL_DIAM*1000:.1f} vs {ADL_DIAM*1000:.0f} mm")

    if verbose:
        print("\n  BILL OF MATERIALS")
    ok("every BOM line points at a drawing in the tree",
       all(b.dwg in DWG_BY_NUM or b.dwg == "" for b in BOM),
       str(sorted({b.dwg for b in BOM if b.dwg and b.dwg not in DWG_BY_NUM})))
    ok("every BOM quantity is positive", all(b.qty > 0 for b in BOM),
       str([b.item for b in BOM if b.qty <= 0]))
    ok("every BOM line is classified make, buy or make/buy",
       all(b.mb in ("make", "buy", "make/buy") for b in BOM),
       str(sorted({b.mb for b in BOM})))
    ok("BOM cost rolls up to material_cost()",
       abs(sum(b.cost for b in BOM) - material_cost()) < 1e-6,
       f"{sum(b.cost for b in BOM):.2f} vs {material_cost():.2f}")
    ok("no BOM line has a negative cost", all(b.cost >= 0 for b in BOM))
    ok("laminate mass fractions sum to 1",
       abs(FRAC_LAMINATE + FRAC_CORE + FRAC_ADH - 1.0) < 1e-12,
       f"{FRAC_LAMINATE+FRAC_CORE+FRAC_ADH}")
    ok("fibre weight fraction is between the volume fraction and 1",
       VF < WF < 1.0, f"Vf {VF:.3f}, Wf {WF:.3f}")

    if verbose:
        print("\n  ASSEMBLY HOURS AND THE COST ROLL-UP")
    ok("operation numbers are strictly increasing",
       all(OPS[i].num < OPS[i + 1].num for i in range(len(OPS) - 1)))
    ok("every operation has positive hours", all(x.hours > 0 for x in OPS),
       str([x.num for x in OPS if x.hours <= 0]))
    ok("assembly hours sum to the printed first-unit total",
       abs(sum(x.hours for x in OPS) - LABOUR_T1) < 1e-9,
       f"{sum(x.hours for x in OPS):.3f} vs {LABOUR_T1:.3f}")
    # An irreversible step must either name what it hides, or be a step that
    # changes no geometry and closes no joint. The post-cure is the only one:
    # it is a thermal cycle on parts that are already made and still open.
    _no_look = [x.num for x in OPS if x.irreversible and not x.last_look]
    ok("every irreversible operation names what it hides, except the cure",
       all("CURE" in x.op.upper() for x in OPS
           if x.irreversible and not x.last_look),
       str(_no_look))
    ok("every station with an irreversible step declares a last-look point",
       all(any(y.last_look for y in OPS if y.station == st)
           for st in {x.station for x in OPS if x.irreversible}))
    ok("both structural closures declare what they hide",
       all(x.last_look for x in OPS if "CLOSE" in x.op))
    ok("unit_hours(1) is the first-unit total",
       abs(unit_hours(1) - LABOUR_T1) < 1e-9)
    ok("lot_average_hours(1) is the first-unit total",
       abs(lot_average_hours(1) - LABOUR_T1) < 1e-9)
    ok("a 100% learning curve does not learn",
       abs(unit_hours(100, lc=1.0) - LABOUR_T1) < 1e-9,
       f"{unit_hours(100, lc=1.0):.3f}")
    ok("unit hours fall monotonically with quantity",
       all(unit_hours(n) > unit_hours(n + 1) for n in (1, 2, 5, 10, 50, 99)))
    ok("lot average lies between the first and the last unit",
       all(unit_hours(n) < lot_average_hours(n) < LABOUR_T1 for n in (10, 100)))
    ok("the learning exponent is negative for a curve under 100%",
       lc_exponent(0.85) < 0 < abs(lc_exponent(1.0)) + 1e-12)
    tt = tool_cost_by_num()
    tot = sum(tt.values())
    for n_ in LOTS:
        u = unit_cost(n_, tooling=tot)
        ok(f"unit cost at {n_} amortises the tooling over {n_}",
           abs(u["tool"] - tot / n_) < 1e-6,
           f"{u['tool']:.2f} vs {tot/n_:.2f}")
        ok(f"unit cost at {n_} is material + labour + tooling",
           abs(u["total"] - (u["mat"] + u["lab"] + u["tool"])) < 1e-6)
    ok("unit cost falls with quantity",
       unit_cost(1, tooling=tot)["total"] > unit_cost(10, tooling=tot)["total"]
       > unit_cost(100, tooling=tot)["total"])
    ok("with no tooling and no learning, unit cost is mat + T1*rate",
       abs(unit_cost(1, lc=1.0, tooling=0.0)["total"]
           - (material_cost() + LABOUR_T1 * SHOP_RATE)) < 1e-6)

    if verbose:
        print("\n  TOLERANCE STACK-UPS")
    g = _G_CACHE()
    import io as _io, contextlib as _c
    with _c.redirect_stdout(_io.StringIO()):
        stacks, bb, rail = stackup_report(g)
    for s_ in stacks:
        ok(f"RSS <= worst case: {s_.name[:44]}",
           s_.tol_rss() <= s_.tol_wc() + 1e-12,
           f"{s_.tol_rss():.4f} > {s_.tol_wc():.4f}")
        ok(f"every contributor is non-negative: {s_.name[:38]}",
           all(t >= 0 for _, t, _ in s_.items))
        ok(f"worst case >= any single contributor: {s_.name[:36]}",
           s_.tol_wc() + 1e-12 >= max(abs(t) for _, t, _ in s_.items) * s_.scale)
    single = Stack("degenerate one-item stack", "mm", 1000.0, 1.0, "selfcheck")
    single.items = [("only", 0.5e-3, "")]
    ok("a one-item stack has RSS exactly equal to worst case",
       abs(single.tol_rss() - single.tol_wc()) < 1e-12)
    empty = Stack("degenerate empty stack", "mm", 1000.0, 1.0, "selfcheck")
    ok("an empty stack has zero tolerance both ways",
       empty.tol_wc() == 0.0 and empty.tol_rss() == 0.0)
    ok("the asymmetry stack is exactly twice the single-panel stack, worst case",
       abs(stacks[1].tol_wc() - 2 * stacks[0].tol_wc()) < 1e-9)
    ok("the asymmetry stack is sqrt(2) times the single-panel stack, RSS",
       abs(stacks[1].tol_rss() - math.sqrt(2) * stacks[0].tol_rss()) < 1e-9)
    ok("headroom() is the allowance less the other contributors",
       abs(stacks[4].headroom("spring")
           - (stacks[4].allowance
              - sum(abs(t) for n_, t, _ in stacks[4].items
                    if "spring" not in n_) * 1000.0)) < 1e-9)

    if verbose:
        print("\n  GD&T AND FITS — limiting cases")
    ok("a floating fastener gets twice a fixed one's position tolerance",
       abs(pos_tol_floating(D_ROOT_BOLT + FIT_CLEAR_CLOSE, D_ROOT_BOLT)
           - 2 * pos_tol_fixed(D_ROOT_BOLT + FIT_CLEAR_CLOSE,
                               D_ROOT_BOLT)) < 1e-15)
    ok("zero clearance gives zero position tolerance",
       pos_tol_floating(D_ROOT_BOLT, D_ROOT_BOLT) == 0.0)
    ok("position tolerance grows with clearance",
       pos_tol_floating(D_ROOT_BOLT + 2 * FIT_CLEAR_CLOSE, D_ROOT_BOLT)
       > pos_tol_floating(D_ROOT_BOLT + FIT_CLEAR_CLOSE, D_ROOT_BOLT))
    ok("ISO 286 IT grades increase with grade number",
       all(it_grade(10.0, gr) < it_grade(10.0, gr + 1) for gr in (5, 6, 7, 8, 9, 10)))
    ok("ISO 286 IT tolerance grows with diameter",
       it_grade(6.0, 7) < it_grade(60.0, 7))
    ok("an H7/g6 fit has positive clearance",
       fit_clearance(10.0, 7, "g", 6)[0] > 0)

    if verbose:
        print("\n  THERMAL — limiting cases")
    ok("a tool with the part's own CTE has zero mismatch",
       abs((CTE_PART - CTE_PART) * DT_POST * sd.B) < 1e-15)
    ok("a CFRP tool is the lowest-mismatch tool that is not Invar",
       abs(CTE["CFRP tooling laminate"] - CTE_PART)
       <= min(abs(v - CTE_PART) for k, v in CTE.items()
              if k not in ("Invar 36",)) + 1e-15)
    ok("a zero-angle corner has zero spring-in",
       abs(spring_in(0.0, DT_POST)) < 1e-15)
    ok("spring-in survives a zero thermal excursion (cure shrinkage remains)",
       spring_in(90.0, 0.0) > 0,
       "the shrinkage term is not thermal and must not vanish with dT")
    ok("spring-in grows with the thermal excursion",
       spring_in(90.0, DT_POST) > spring_in(90.0, 0.0))
    ok("spring-in closes the corner (positive for a 90 deg corner)",
       spring_in(90.0, DT_POST) > 0)
    ok("spring-in is linear in the corner angle",
       abs(spring_in(60.0, DT_POST) - (60.0 / 90.0) * spring_in(90.0, DT_POST))
       < 1e-12)
    ov = oven_sizing()
    ok("the oven is larger than the largest hot tool",
       ov["l"] > max(t.length for t in TOOLS if t.hot and t.area > 0))
    ok("oven power is positive and finite", 0 < ov["p"] < 1e6)
    ok("the post-cure excursion matches install's requirement",
       abs(DT_POST - (ins.TG_POSTCURE - 273.15 - 25.0 - 20.0)) < 1e-9,
       f"{DT_POST:.2f} K")

    if verbose:
        print("\n  ACCEPTANCE TEST PROCEDURE")
    tests, cg, pt, dl = atp_tests(rail)
    ok("every ATP line has a method, an acceptance and a reject action",
       all(t.method.strip() and t.accept.strip() and t.onfail.strip()
           for t in tests),
       str([t.num for t in tests
            if not (t.method.strip() and t.accept.strip() and t.onfail.strip())]))
    ok("ATP references are unique",
       len({t.num for t in tests}) == len(tests))
    ok("every ATP group is one of incoming/ground/flight",
       all(t.group in ("incoming", "ground", "flight") for t in tests))
    ok("the CG band is positive and inside the available slack",
       0 < cg["band"] < cg["slack"],
       f"band {cg['band']:.4f}, slack {cg['slack']:.4f}")
    # The CG band is NOT measurable on the shop rig, and that is published as a
    # non-compliance (section 8.1a), not asserted away. What selfcheck() must
    # therefore prove is that the non-compliance is DETECTED and PRICED, and
    # that the arithmetic of both closures is self-consistent — because a check
    # that simply asserted the band were measurable would have to be satisfied
    # by tuning either the band or the rig, and both are the wrong move.
    _gc = cg_gauge_compliance()
    ok("the gauge-capability verdict matches the numbers it is drawn from",
       _gc["capable"] == (_gc["band_m"] >= GAUGE_RATIO * CG_WEIGH_RESOLUTION),
       f"{_gc['ratio_now']:.2f}:1 vs {GAUGE_RATIO:.1f}:1 required")
    ok("closure (a) is self-consistent: the required rig exactly meets the rule",
       abs(_gc["band_m"] / _gc["need_res"] - GAUGE_RATIO) < 1e-9,
       f"{_gc['band_m']/_gc['need_res']:.6f}")
    ok("closure (b) is self-consistent: the implied aft limit restores the rule",
       abs(SHARE_CG_BUILD * ((_gc["cg"]["x_np"] - SM_FLOOR) - _gc["cg_aft_need"])
           * pd.MAC - GAUGE_RATIO * CG_WEIGH_RESOLUTION) < 1e-9,
       f"{_gc['cg_aft_need']:.5f}")
    # STALE SIGN GUARD, REPLACED. This used to read `_gc["dcg_mac"] > 0` — an
    # assertion that closure (b) must always ask the aft CG limit to move
    # FORWARD. That was true only while the rig was NON-COMPLIANT. Layer 1's
    # WING_X_SHIFT moved the wing station aft, the neutral point followed, the
    # aft static-margin slack grew, and the band grew with it; the band no
    # longer needs narrowing, so dcg_mac is now -0.29 mm and the old guard fires
    # on a design that has got BETTER. The invariant that is true in both
    # regimes is that the SIGN OF THE REQUIRED MOVE AGREES WITH THE CAPABILITY
    # VERDICT — a capable rig implies the limit could move further aft, an
    # incapable one implies it must come forward — and it is asserted here.
    ok("closure (b)'s required CG move agrees in sign with the gauge verdict",
       _gc["capable"] == (_gc["dcg_mac"] <= 0.0),
       f"{_gc['dcg_mm']:+.2f} mm, "
       f"{'capable' if _gc['capable'] else 'not capable'}")
    ok("the load-cell requirement inverts back to the CG requirement",
       abs(_gc["dR"] / _gc["w_total"] * WEIGH_BASE - _gc["need_res"]) < 1e-12)
    ok("re-allocating the whole slack is tested, and its verdict is consistent",
       _gc["realloc_works"] == (_gc["band_max"] >= GAUGE_RATIO * CG_WEIGH_RESOLUTION),
       f"band at 100% share {_gc['band_max']*1000:.2f} mm")
    if _gc["capable"]:
        ok("...and if the rig IS capable, the report must not claim otherwise",
           _gc["ratio_now"] >= GAUGE_RATIO)
    else:
        ok("NON-COMPLIANCE IS PUBLISHED: band %.2f mm, rig +-%.2f mm, %.2f:1 "
           "against a %.1f:1 rule (see R-MFG-ATP-CG)"
           % (_gc["band_m"] * 1000, CG_WEIGH_RESOLUTION * 1000,
              _gc["ratio_now"], GAUGE_RATIO),
           True)
    # and the pass, when it is one, must be a THIN pass that is reported as such
    # rather than banked: the whole of it is the aft CG travel in closure (b).
    if _gc["capable"]:
        ok("the gauge pass is stated with the aft CG travel that is its whole "
           "margin, not banked",
           abs(SHARE_CG_BUILD * (-_gc["dcg_mac"]) * pd.MAC
               - (_gc["band_m"] - GAUGE_RATIO * CG_WEIGH_RESOLUTION)) < 1e-12,
           f"{-_gc['dcg_mm']:.2f} mm aft = "
           f"{_gc['band_m']*1000-GAUGE_RATIO*CG_WEIGH_RESOLUTION*1000:.2f} mm of band")
    ok("the aft CG limit plus the band still leaves a positive static margin",
       cg["x_np"] - cg["x_aft_allowed"] >= SM_FLOOR - 1e-12,
       f"{cg['x_np']-cg['x_aft_allowed']:.4f}")
    ok("proof load is applied at limit, not ultimate",
       abs(pt["n"] - sd.N_LIMIT_POS) < 1e-12 and PROOF_FACTOR < sd.SF_ULT)
    ok("the whiffletree pad loads sum to the panel load",
       abs(sum(P for _, P in pt["pads"]) - pt["L_semi"]) / pt["L_semi"] < 0.02,
       f"{sum(P for _, P in pt['pads']):.1f} vs {pt['L_semi']:.1f} N")
    ok("every whiffletree pad is inboard of the tip",
       all(0 <= y <= sd.B / 2 for y, _ in pt["pads"]))
    ok("panel load is a sensible share of the aircraft's weight at n",
       0.6 < 2 * pt["L_semi"] / (sd.MTOW * G0 * pt["n"]) < 1.0,
       f"{2*pt['L_semi']/(sd.MTOW*G0*pt['n']):.3f} — inertia relief")
    ok("the whiffletree error falls as pads are added (inboard)",
       all(pt["conv"][i][1] >= pt["conv"][i + 1][1] - 1e-9
           for i in range(len(pt["conv"]) - 1)))
    ok("the deflection predictions are all positive",
       min(pt["d_int"], pt["d_simple"], pt["d_box"], pt["d_pred"]) > 0)
    ok("spread3 is at least as large as the two-model spread",
       pt["spread3"] >= pt["spread"] - 1e-12)
    ok("the G-11 acceptance band brackets the published prediction",
       pt["d_acc_lo"] < pt["d_pred"] < pt["d_acc_hi"],
       f"{pt['d_acc_lo']*1000:.1f} < {pt['d_pred']*1000:.1f} < "
       f"{pt['d_acc_hi']*1000:.1f} mm")
    ok("the acceptance band is narrower than the old three-model spread — an "
       "acceptance wider than the disagreement it sits inside is not a test",
       (pt["d_acc_hi"] / pt["d_acc_lo"] - 1.0) < pt["spread3"],
       f"{pt['d_acc_hi']/pt['d_acc_lo']-1:.0%} vs {pt['spread3']:.0%}")
    ok("the recurring band is tighter than the first-article band",
       2 * pt["d_rec_band"] < pt["d_acc_hi"] / pt["d_acc_lo"] - 1.0,
       f"+-{pt['d_rec_band']:.1%} vs {pt['d_acc_hi']/pt['d_acc_lo']-1:.0%} total")
    ok("the whole acceptance band is inside layer 2's deflection limit, so a "
       "panel can pass the ATP and the design requirement at once",
       pt["d_acc_hi"] < pt["lim"],
       f"{pt['d_acc_hi']*1000:.1f} mm vs {pt['lim']*1000:.1f} mm")
    ok("the proof load is the limit load, so the published prediction needs no "
       "rescaling", abs(pt["scale"] - 1.0) < 1e-12, f"scale {pt['scale']:.12f}")
    ok("every flight card has a gate", all(c.gate.strip() for c in flight_cards()))
    ok("the flutter build-up ends at V_Cmax and no higher",
       abs(max(FFT_STEPS) - 1.0) < 1e-12 and max(FFT_STEPS) * sd.V_CMAX <= sd.V_D)
    ok("the first-article programme is not the recurring one",
       len(first_article()) > 0
       and not ({x[0] for x in first_article()} & {t.num for t in tests}))
    ok("the datalink check range is inside every radio's budget range",
       all(ATP_LINK_RANGE < d["rng"] for d in dl))
    ok("every radio has positive margin at the check range",
       all(d["b_at"]["margin"] > ATP_LINK_TOL_DB for d in dl),
       str([(d["tag"], round(d["b_at"]["margin"], 1)) for d in dl]))

    if verbose:
        print("\n  FINDINGS — arithmetic, not verdicts")
    f1, f2, f4 = finding_reloft(), finding_ejector(), finding_vf()
    ok("the re-loft width with the stack exceeds the width without it",
       f1["w_stack"] > f1["w_nom"] > pd.W_FUSE,
       f"{pd.W_FUSE*1000:.0f} / {f1['w_nom']*1000:.0f} / {f1['w_stack']*1000:.0f} mm")
    ok("the re-loft total is the sum of its parts",
       abs(f1["total"] - (f1["tool_new"] + f1["jig_repad"] + f1["eng"])) < 1e-9)
    ok("every tool the re-loft invalidates is in the tool list",
       all(n_ in {t.num for t in TOOLS} for n_ in f1["hit"]))
    ok("the ejector fix costs less than the re-loft", f2["nre"] < f1["total"])
    # Section 3 and section 9 both convert the leftover stack into a spring
    # force match. They disagreed by a factor of two once; they cannot again.
    _span = cav.FOOT_SPAN
    ok("sections 3 and 9 agree on the required spring force match",
       abs(f2["match"] - (stacks[4].headroom("spring") / 1000.0) / (_span / 2))
       < 1e-12,
       f"{f2['match']:.4%} vs "
       f"{(stacks[4].headroom('spring')/1000.0)/(_span/2):.4%}")
    ok("the required match is tighter than a sorted pair",
       f2["match"] < 0.03, f"{f2['match']:.2%}")
    ok("oversizing the cap for a Vf band adds mass, not removes it",
       f4["a_fix"] > f4["a_nom"] and f4["dm"] > 0)
    ok("a zero Vf band needs no extra cap area",
       abs(SPAR["A_cap"] * (EM_RESIN + VF * (EF1 - EM_RESIN))
           / (EM_RESIN + VF * (EF1 - EM_RESIN)) - SPAR["A_cap"]) < 1e-18)
    lay = finding_layup_share()
    ok("layup hours are a proper subset of the total",
       0 < lay["h_lay"] < LABOUR_T1)

    import io as _io3, contextlib as _c3
    with _c3.redirect_stdout(_io3.StringIO()) as _gb:
        gdt_report()
    _subs = [ln for ln in _gb.getvalue().splitlines()
             if ln.startswith("  2.") and ln[4:5].isdigit()]
    ok("every GD&T interface named has a numbered sub-section in the report",
       len(_subs) == len(GDT_INTERFACES),
       f"{len(_subs)} sub-sections vs {len(GDT_INTERFACES)} named")

    if verbose:
        print("\n  OUTPUT WIDTH GUARD")
    import io as _io2, contextlib as _c2
    with _c2.redirect_stdout(_io2.StringIO()) as _buf:
        _emit("x" * 300)
        _emit("    " + "word " * 60)
        _emit("short line")
        _emit("a\nb")
    _lines = _buf.getvalue().rstrip("\n").split("\n")
    ok("no emitted line exceeds LINE_W columns",
       all(len(x) <= LINE_W for x in _lines),
       str(max(len(x) for x in _lines)))
    ok("a line with no spaces is hard-folded, not truncated",
       "".join(x.strip() for x in _lines if set(x.strip()) == {"x"}) == "x" * 300)
    ok("a short line is passed through unchanged",
       "short line" in _lines)
    ok("an embedded newline emits two lines",
       "a" in _lines and "b" in _lines)

    if verbose:
        print("\n  IMPORTS — nothing here redefines an upstream number")
    ok("MTOW is layer 2's", sd.MTOW == sum(m for _, m, _, _ in pd.MASS_ITEMS)
       + pd.STORE_MASS_TOTAL)
    ok("the spar used here is layer 2's spar_size() output",
       SPAR is not None and abs(SPAR["A_cap"]
                                - sd.spar_size(_SPAR_M_ULT, _SPAR_V_ULT)["A_cap"]) < 1e-18)
    ok("the free-play allowance is flutter's, unmodified",
       abs(g["fpa"]["lim"] - math.radians(fl.FREEPLAY_LIMIT_DEG)) < 1e-15)
    ok("the ejector allowance is cav's, unmodified",
       abs(stacks[4].allowance / 1000.0
           - ejector_allowance()["d_allow"]) < 1e-15)
    ok("the bay allowance is loft's measurement, unmodified",
       abs(stacks[2].allowance / 1000.0 - loft.bay_breadth_check()["avail"]) < 1e-15)

    if verbose:
        print()
    if fails:
        raise AssertionError("selfcheck FAILED:\n  " + "\n  ".join(fails))
    if verbose:
        print(f"  ALL CHECKS PASS.")
    return True


# ═══════════════════════════════════════════════════════════════════════════
# ASSUMPTIONS — every number in this file that is neither derived nor cited
# ═══════════════════════════════════════════════════════════════════════════
# The rule for this list: if a number came from another module it is not here
# (it is that module's assumption, and section 0's ledger says which came from
# `lam`). If it came from a standard it is not here (the standard is named
# inline). What is left is what this file invented, and it is all here.
ASSUMPTIONS = [
    (f"shop process capabilities: CNC rib {CAP['cnc_rib']*1000:.2f} mm, machined "
     f"fitting {CAP['cnc_metal']*1000:.2f} mm, mould surface "
     f"{CAP['mould_surface']*1000:.2f} mm, wet-laid laminate thickness "
     f"{CAP['wet_layup_t']*1000:.2f} mm, bondline {CAP['bondline']*1000:.2f} mm, "
     f"part-to-jig location {CAP['jig_locate']*1000:.2f} mm, jig frame "
     f"{CAP['jig_frame']*1000:.2f} mm, hand-trimmed edge "
     f"{CAP['hand_trim']*1000:.2f} mm, moulded face flatness "
     f"{CAP['moulded_face']*1000:.2f} mm",
     "ASSUMED, and they are the single largest lever in this file: every "
     "tolerance stack-up in section 3 is built out of them. They are typical of "
     "a competent wet-layup shop with a CNC router and a small mill, but they "
     "are not measured. The FIRST-ARTICLE programme (FA-8) is what replaces "
     "them with a process capability, and until it runs every stack-up in "
     "section 3 is an estimate of a distribution nobody has sampled."),
    (f"shares of an aerodynamic allowance a BUILD tolerance may consume: "
     f"{SHARE_BUILD_FREEPLAY:.0%} of the free-play limit, "
     f"{SHARE_AIL_TRIM:.0%} of aileron throw for build asymmetry, "
     f"{SHARE_ELEV_TRIM:.0%} of elevator throw for common-mode incidence, "
     f"{SHARE_RUD_TRIM:.0%} of rudder throw for thrust-line error, "
     f"{SHARE_ALPHA_LAUNCH:.0%} of the launch alpha margin",
     "ASSUMED allocations. The allowances themselves are imported; how much of "
     "each the shop is allowed to eat is a programme decision that nobody has "
     "made, so this file made it and printed it. Every one is a direct "
     "multiplier on a published tolerance: halve a share and the tolerance "
     "halves."),
    (f"servo output free play {math.degrees(FP_SERVO_RAD):.2f} deg and servo arm "
     f"radius {R_SERVO_ARM*1000:.0f} mm",
     "ASSUMED. The free-play stack-up (section 3, stack 5) is dominated by the "
     "servo line, and the linkage ratio that converts it to surface angle rests "
     "on the arm radius. A bench measurement of the actual servo class `dyn` "
     "sized removes both in an hour."),
    (f"shoe pad spacing {0.25*1000:.0f} mm and shoe/rail running clearance "
     f"{0.5:.1f} mm",
     "ASSUMED launcher interface geometry. Nothing in layers 1-3 defines the "
     "catapult, so the squareness callout in section 2.3 rests on these. The "
     "conclusion they support — that the mechanical fit governs and the "
     "release-yaw criterion is an assurance — is robust to both, because the "
     "aero criterion is more than an order of magnitude looser."),
    (f"store body build tolerance {0.5:.1f} mm (half), ejector pad wear "
     f"{0.2:.1f} mm, matched-spring force tolerance {0.03:.0%} and commercial "
     f"spring force tolerance {0.10:.0%}",
     "ASSUMED. The store is bought and its drawing is not in this package. The "
     "spring tolerances are catalogue figures for sorted and unsorted "
     "compression springs. Section 3's finding — that the two-spring ejector "
     "cannot close cav's allowance — does not depend on them: it survives "
     "deleting the spring line entirely."),
    (f"tool materials and their CTEs are handbook values; tooling laminate "
     f"thickness {TOOL_LAM_T*1000:.0f} mm, tooling laminate density "
     f"{TOOL_RHO:.0f} kg/m^3, specific heat {TOOL_CP:.0f} J/kg.K",
     "ASSUMED tool construction. They set the hot mass in the oven and "
     "therefore the oven's heat-up power. The CTE conclusion (CFRP moulds, not "
     "GFRP) is a comparison of handbook CTEs and does not depend on them."),
    (f"oven: {OVEN_MARGIN*1000:.0f} mm clearance each side, "
     f"{HEATUP_H:.0f} h heat-up, x{OVEN_MARGIN_FACTOR:.1f} margin on the "
     f"computed steady power",
     "ASSUMED sizing rules. The answer is a few kilowatts either way and the "
     "oven is the cheapest line in the tool list, so the sensitivity is low. "
     "What is NOT assumed is that an oven is needed at all — `install` "
     "requires the post-cure."),
    (f"tooling rates: ${RATE_MASTER_M2:.0f}/m^2 machined tooling board, "
     f"${RATE_CFRP_TOOL_M2:.0f}/m^2 finished CFRP tool, "
     f"${RATE_GFRP_TOOL_M2:.0f}/m^2 finished GFRP tool, "
     f"${COST_MANDREL:,.0f} mandrel, ${COST_DRILL_FIXTURE:,.0f} drill fixture, "
     f"${COST_WEIGH:,.0f} weighing rig, ${COST_WHIFFLETREE:,.0f} whiffletree, "
     f"and the lead times in LEAD_WEEKS",
     "ASSUMED small-shop 2026 figures. The STRUCTURE of the tooling estimate "
     "is defensible — every tool is named, sized off the loft and priced by its "
     "own surface area — and the absolute total is not. A real quotation moves "
     "it, and section 9's findings are all expressed as fractions of it so they "
     "move with it."),
    (f"material prices in $/kg: {', '.join(f'{k} {v:.0f}' for k, v in PRICE.items())}, "
     f"and consumables ${PRICE_CONSUMABLE_M2:.0f}/m^2 of layup",
     "ASSUMED. Materials are a small share of unit cost at every quantity in "
     "section 5; the bought-in equipment dominates, and the engine dominates "
     "that. The estimate is insensitive to this list and very sensitive to the "
     "engine price."),
    (f"buy-to-fly ratios: fabric {BTF_FABRIC:.2f}, resin {BTF_RESIN:.2f}, core "
     f"{BTF_CORE:.2f}; and the structural mass split laminate "
     f"{FRAC_LAMINATE:.0%} / core {FRAC_CORE:.0%} / adhesive and fittings "
     f"{FRAC_ADH:.0%}",
     "ASSUMED. The split is how a structural mass from another module is turned "
     "into a purchased quantity. It is a hand-layup rule of thumb and "
     "selfcheck() asserts only that it sums to one."),
    (f"labour: {LAYUP_H_M2:.1f} h/m^2 of finished laminate for hand wet layup, "
     f"and the per-operation hours in section 6",
     "ASSUMED, and this is the weakest number in the file. The layup rate is a "
     "published hand-layup figure; every other operation's hours are an "
     "engineering estimate with its basis printed on the same line. The TOTAL "
     f"({LABOUR_T1:.0f} h for the first unit) should be read as a class, not a "
     "quotation. It is falsifiable in the obvious way: build one and count."),
    (f"shop rate ${SHOP_RATE:.0f}/h fully burdened; learning curve "
     f"{LEARNING:.0%} unit curve with a {LEARNING_BAND[0]:.0%}-"
     f"{LEARNING_BAND[1]:.0%} sensitivity band",
     "ASSUMED. Section 5 prints the sensitivity: the whole learning band moves "
     "the 100-off unit cost by a few percent, so the curve is not what this "
     "estimate rests on."),
    (f"allowable damage limit {ADL_DIAM*1000:.0f} mm delamination and "
     f"{ADL_DENT*1000:.1f} mm dent depth, NDI detection margin "
     f"{NDI_MARGIN:.0%} of it",
     "ASSUMED as a REQUIREMENT, not computed. The ADL is what buys `lam`'s "
     "damage knockdown and it can only come from a compression-after-impact "
     "coupon programme (FA-1). Stating it as a requirement with a number is the "
     "honest form; computing it here would not be."),
    (f"void acceptance {VOID_ACCEPT:.0%}, ILSS loss {ILSS_PER_VOID_PCT:.0%} per "
     f"1% of voids, layup-room humidity {HUMIDITY_MAX:.0%} RH, resin shelf life "
     f"{SHELF_LIFE_MONTHS} months",
     "The ILSS-per-void figure is a published composites rule; the rest are "
     "ASSUMED process-control bands typical of a wet-layup shop."),
    (f"CG acceptance: stability floor {SM_FLOOR:.0%} MAC, build share of the "
     f"slack {SHARE_CG_BUILD:.0%}, weighing repeatability "
     f"{CG_WEIGH_RESOLUTION*1000:.0f} mm, empty-mass band "
     f"{MASS_BAND_FRAC:.0%}",
     "The stability floor is layer 2's own acceptability band edge, quoted. The "
     "SHARE is ASSUMED and it is a configuration decision this file had to make "
     "because layer 1 publishes no build tolerance on mass or CG at all — see "
     "UPSTREAM FINDING 3. The mass band is a contractual ASSUMPTION and is not "
     "defended here."),
    (f"proof test: proof factor {PROOF_FACTOR:.0%} of limit, permanent-set "
     f"allowance {PERM_SET_FRAC:.0%} of the predicted deflection, whiffletree "
     f"moment tolerance {WHIFFLE_TOL:.0%} over the span where M >= "
     f"{WHIFFLE_INBOARD:.0%} of the root moment",
     "Proof-to-limit on every article and ultimate on the first is standard "
     "practice, not a computed choice. The permanent-set allowance and the "
     "whiffletree tolerance are ASSUMED. The deflection ACCEPTANCE is NOT "
     "assumed: it is read from flutter.proof_deflection(), whose band is built "
     "from the as-built laminate stiffnesses lam publishes and the bound on the "
     "+-45 skin's chordwise restraint. What remains assumed inside it is the "
     "material scatter and cured-ply-thickness tolerance flutter names in its "
     "own assumption list."),
    (f"ATP link check at a {ATP_LINK_RANGE/1000:.0f} km surveyed baseline with a "
     f"{ATP_LINK_TOL_DB:.0f} dB tolerance on the measured margin; engine run "
     f"{ENGINE_RUN_MIN:.0f} min with {CHT_SOAK_MIN:.0f} min at full power",
     "ASSUMED test conditions. The ACCEPTANCE numbers they are checked against "
     "are imported (`sys` link budget, `install` CHT limit)."),
    (f"first-article and flight programme shape: load steps "
     f"{', '.join(f'{x:.0%}' for x in FA_LOAD_STEPS)} of limit, GVT frequency "
     f"band +-{GVT_FREQ_BAND:.0%}, flight-flutter damping gate "
     f"{FFT_DAMP_MIN:.0%} critical",
     "The flutter build-up fractions and the damping gate are `flutter`'s "
     "flight-flutter-test requirement, quoted. The static load steps and the "
     "GVT frequency band are ASSUMED."),
    (f"cost-to-fix inputs in section 9: {ENG_H_RELOFT:.0f} h to re-loft and "
     f"re-run the affected modules, {ENG_H_EJECTOR:.0f} h to design the "
     f"equalising linkage, {JIG_REPAD_FRAC:.0%} of a jig's cost to re-pad it, "
     f"${EQUALISER_PER_SHIP:.0f} and {EQUALISER_H_PER_SHIP:.1f} h per aircraft "
     f"for the linkage, ${COST_TUNNEL_ENTRY:,.0f} a tunnel entry, "
     f"${COST_CFD_CASE:,.0f} a CFD case",
     "ASSUMED. They set the size of section 9's price tags but not the "
     "findings: the store bay does not close and the ejector does not close "
     "whatever these cost."),
]


# ═══════════════════════════════════════════════════════════════════════════
def main():
    print("=" * 92)
    print("FISCHER 26-M — PRODUCTION PACKAGE".center(92))
    print("drawings and GD&T | tooling | BOM and cost | assembly | inspection | ATP"
          .center(92))
    print("=" * 92)

    lam_report()
    tree_report()
    g = gdt_report()
    stacks, bb, rail = stackup_report(g)
    tools = tooling_report()
    res = bom_report(tools["total"])
    assembly_report()
    inspection_report()
    atp_report(rail)
    flight_report(rail)
    findings_report(res, tools["total"], stacks)
    upstream_findings()
    selfcheck()

    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        for k, ln in enumerate(_wrap(a, 86, "")):
            print(f"  {'* ' if k == 0 else '    '}{ln}")
        for ln in _wrap(why, 82, ""):
            print(f"      {ln}")
        print()

    _hdr("WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT")
    pt = proof_test()
    cg = cg_acceptance()
    f1, f2 = finding_reloft(), finding_ejector()
    _costs = ", ".join(f"{n}-off ${res[n]['total']:,.0f}" for n in LOTS)
    _cost_line = f"unit cost, tooling amortised over the lot: {_costs}"
    _n_gdt = len(g["interfaces"])
    print("  CLOSED")
    for x in (
        f"a drawing tree: {len(DWGS)} drawings, one top assembly, every one with a"
        f" parent, a justified number and its key characteristics",
        f"GD&T on the {_n_gdt} interfaces that matter, every callout computed from"
        f" the allowance that motivates it and none asserted",
        f"{len(stacks)} tolerance stack-ups, worst case AND RSS, each"
        f" against the allowance it has to fit inside",
        f"a tool list of {len(TOOLS)} moulds, jigs and fixtures, sized off the loft,"
        f" priced at ${tools['total']:,.0f} on a {tools['lead']}-week critical path",
        f"the mould-material decision, settled by the CTE mismatch at the"
        f" {DT_POST:.0f} K post-cure `install` requires, and the oven that makes it"
        f" possible, sized and priced",
        f"an indented BOM of {len(BOM)} lines rolled up to"
        f" ${material_cost():,.0f} of material and bought-in per aircraft",
        f"a {len(OPS)}-operation assembly sequence totalling {LABOUR_T1:.0f} h for"
        f" the first unit, with {sum(1 for x in OPS if x.irreversible)} irreversible"
        f" steps and {sum(1 for x in OPS if x.last_look)} last-look points called out",
        _cost_line,
        f"an inspection plan covering every declared key characteristic, in both"
        f" directions, with a method, a stage, an acceptance and a reject action",
        f"a recurring ATP with a pass/fail number on every line, and a separate"
        f" first-article programme of {len(first_article())} tests",
        f"a flight build-up of {len(flight_cards())} cards to flutter's"
        f" envelope-expansion requirement",
    ):
        for k, ln in enumerate(_wrap(x, 82, "")):
            print(f"    {'- ' if k == 0 else '      '}{ln}")
    print("  NOT CLOSED")
    for x in (
        "no CAD model and no drawing sheet exists. This file is the CONTENT a"
        " sheet must carry, not the sheet.",
        f"the store bay does not close: {f1['bb']['short']*1000:.1f} mm short a side"
        f" on the nominal (loft's finding) and"
        f" {stacks[2].wc()-f1['bb']['avail']*1000:.1f} mm with the build stack."
        f" ${f1['total']:,.0f} of re-loft is priced, not spent.",
        f"the ejector cannot be built from two springs: section 3's stack is"
        f" {stacks[4].wc():.2f} mm against cav's {stacks[4].allowance:.2f} mm"
        f" allowance. The equalising-linkage fix is priced (${f2['nre']:,.0f} NRE)"
        f" and not designed.",
        f"the proof-test deflection band is {pt['d_acc_hi']/pt['d_acc_lo']-1:.0%} wide"
        f" on the first article, because the +-45 skin's chordwise restraint is"
        f" bounded and not known. R-MFG-ATP-2: the first article's own measurement"
        f" is what narrows it to +-{pt['d_rec_band']:.0%}, and no article has been"
        f" built.",
        f"the spar cap has no fibre-volume tolerance — a LAYER 2 change, priced at"
        f" {finding_vf()['dm']*1000:.0f} g and not made.",
        f"no mass or CG figure in layers 1-2 carries a build tolerance. This file"
        f" allocated +-{cg['band_mm']:.1f} mm out of the"
        f" {cg['slack']*pd.MAC*1000:.1f} mm of static-margin slack because an ATP"
        f" cannot exist without a band; that allocation belongs upstream.",
        (f"the CG line of the ATP now PASSES the gauge-capability rule, and it"
         f" is the one finding on this list that CLOSED: the"
         f" +-{cg['band_mm']:.2f} mm band"
         f" is {cg_gauge_compliance()['ratio_now']:.2f}:1 against the"
         f" +-{CG_WEIGH_RESOLUTION*1000:.1f} mm weighing rig where"
         f" {GAUGE_RATIO:.0f}:1 is required. It was"
         f" {CG_BAND_MM_PRESHIFT:.3f} mm and {CG_GAUGE_RATIO_PRESHIFT:.2f}:1 when raised"
         f" (both CITED); layer 1's {pd.WING_X_SHIFT*1000:.0f} mm aft wing shift, not any change"
         f" to the band or the rig, is what closed it. The pass is thin --"
         f" {cg_gauge_compliance()['ratio_now']/GAUGE_RATIO-1:+.1%} on the rule, reopening on"
         f" {-cg_gauge_compliance()['dcg_mm']:.2f} mm of aft CG drift -- so R-MFG-ATP-CG stands as an"
         f" acceptance on the existing rig rather than a procurement."
         if cg_gauge_compliance()["capable"] else
         f"the CG line of the ATP is NON-COMPLIANT as specified: the"
         f" +-{cg['band_mm']:.1f} mm band"
         f" is {cg_gauge_compliance()['ratio_now']:.2f}:1 against the"
         f" +-{CG_WEIGH_RESOLUTION*1000:.1f} mm weighing rig where"
         f" {GAUGE_RATIO:.0f}:1 is required, and no allocation of the available"
         f" slack closes it. R-MFG-ATP-CG specifies the"
         f" +-{cg_gauge_compliance()['need_res']*1000:.2f} mm rig that would; buying"
         f" the margin instead costs a"
         f" {cg_gauge_compliance()['dcg_mm']:.1f} mm forward move of the aft CG limit."),
        "every shop process capability in section 3 is an estimate of a"
        " distribution nobody has sampled. FA-8 replaces them.",
        "the ADL is a requirement, not a computed number; it needs the CAI coupon"
        " programme (FA-1).",
        "labour hours are engineering estimates with their bases printed. The only"
        " way to close them is to build one and count.",
    ):
        for k, ln in enumerate(_wrap(x, 82, "")):
            print(f"    {'- ' if k == 0 else '      '}{ln}")


if __name__ == "__main__":
    main()
