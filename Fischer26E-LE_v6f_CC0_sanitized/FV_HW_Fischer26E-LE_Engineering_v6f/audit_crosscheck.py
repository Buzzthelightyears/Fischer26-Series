#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — CROSS-MODULE AUDIT CROSS-CHECK (revision 1)
============================================================

WHAT THIS IS
------------
A mechanical re-test of the cross-module disagreements the 26E-LE layers 1-3 carry
(the 26ELE-CROSS-AUDIT.md adjudications). It imports the derivative modules, reads
BOTH sides of each disagreement from live module symbols (or calls the module's own
function), and prints PASS / FAIL with both values and both symbols. If a later
pass fixes a defect the check flips; if a fix breaks another module, the check that
covers it fails.

Convention (the 26E's audit, and the opposite of the usual one):
  PASS  = the modules AGREE within the stated tolerance (no contradiction)
  FAIL  = the contradiction is PRESENT in the code as it stands today
The count at the bottom is the number of live contradictions. It is information,
not a failure: the interpreter exits 0 whatever the count.

Three structural checks follow the cross-module ones:
  S-1  manifest   SHA-256 of every FROZEN-26E-MANIFEST.txt entry against the file
  S-2  shadow     no derivative module re-binds, at module scope, an UPPERCASE name
                  that exists in fischer26ele_pd / fischer26ele_sd / the fischer26e_*
                  parents it imports, with a different value (the X_HARNESS_DELTA case)
  S-3  scope      D7: AST scan of fischer26ele_*.py for forbidden payload-performance
                  names, by the SAME scanner test_26ele.TestScopeRule runs

WHAT THIS IS NOT
----------------
Not a fix and not a design module. It modifies nothing: bytecode writing is off
before the first import, no module's main() is called, no file is written. It has no
opinion on which side is right (that is the adjudication's job); it proves the two
sides differ, and by how much. A symbol that is not found is printed as a note
('symbol not found') and the check is skipped: it is neither PASS nor FAIL and is
not in the count.

METHOD
------
Every value is read from an imported `fischer26ele_*` (or `fischer26e_*` parent)
symbol, by name, at run time. No design number is typed here. The only typed numbers
are the audit's own agreement tolerances (REL_TOL, KG_TOL, M_TOL, DEG_TOL, DB_TOL,
K_TOL), which say how close two values must be to count as one value.

Modules are DISCOVERED by glob (fischer26ele_*.py), each imported exactly once with
its report output suppressed. Import dominates the run time (the parent imports cost
30-90 s each in one interpreter).

EXIT CODE
---------
0 whatever the FAIL count. A crash is the only other way out.
"""
import sys
sys.dont_write_bytecode = True          # modify nothing, not even __pycache__

import ast
import contextlib
import glob
import hashlib
import io
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

PREFIX = "fischer26ele_"
PARENT_PREFIX = "fischer26e_"
LAYER12 = ("pd", "sd")

# The audit's own agreement tolerances. NOT design numbers: how close two modules'
# values must be for the audit to call them one value.
REL_TOL = 0.02        # 2 % relative, for derived quantities
KG_TOL = 0.005        # kg, masses (5 g: below any weighing band in the package)
M_TOL = 0.005         # m, stations and dimensions
MM_TOL = 1.0          # mm, flange / land widths
DEG_TOL = 0.5         # deg, angles
DB_TOL = 0.5          # dB, link margins
K_TOL = 2.0           # K, temperatures
INT_TOL = 0.0         # counts must be equal


# ───────────────────────────────────────────────────────── discovery and import
def module_tags():
    found = sorted(os.path.basename(p)[len(PREFIX):-len(".py")]
                   for p in glob.glob(os.path.join(HERE, PREFIX + "*.py")))
    return [t for t in LAYER12 if t in found] + [t for t in found if t not in LAYER12]


MODS = {}              # tag -> derivative module
IMPORT_ERRORS = {}     # tag -> message


def load_all():
    for t in module_tags():
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                MODS[t] = __import__(PREFIX + t)
        except Exception as e:                                  # a finding, not a crash
            IMPORT_ERRORS[t] = "%s: %s" % (type(e).__name__, str(e)[:120])


def parent(tag):
    """The already-imported frozen parent module fischer26e_<tag>, or None."""
    return sys.modules.get(PARENT_PREFIX + tag)


class Missing(Exception):
    pass


def val(ref):
    """Resolve a reference to a float. ref = (kind, tag, expr): kind 'L' reads
    fischer26ele_<tag>, 'P' the frozen parent fischer26e_<tag>. `expr` is evaluated in
    the module's namespace, so it may subscript or scale ('PANEL["overlap"][0] * 1000')."""
    kind, tag, expr = ref[:3]
    mod = MODS.get(tag) if kind == "L" else parent(tag)
    if mod is None:
        raise Missing("%s module %s not loaded" % ("fischer26ele" if kind == "L" else "fischer26e", tag))
    try:
        v = eval(expr, vars(mod))
    except Exception as e:
        raise Missing("%s.%s (%s)" % (tag, expr, type(e).__name__))
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise Missing("%s.%s is not a finite number (%r)" % (tag, expr, v))
    return float(v)


def label(ref):
    kind, tag, expr = ref[:3]
    if len(ref) > 3 and ref[3]:
        return ref[3]
    return ("%s.%s" % (tag, expr)) if kind == "L" else ("26E:%s.%s" % (tag, expr))


def L(tag, expr, name=None):
    """A reference to fischer26ele_<tag>; `name` overrides the printed symbol."""
    return ("L", tag, expr, name)


def P(tag, expr, name=None):
    """A reference to the frozen parent fischer26e_<tag>."""
    return ("P", tag, expr, name)


# ─────────────────────────────────────────────────────────────── check harness
RESULTS = []          # (cid, title, state)  state in PASS / FAIL / SKIP
TABLE = []            # (cid, title, state, [(label, value)], worst, tol_text)


def hdr(t):
    print()
    print("=" * 96)
    print(t)
    print("=" * 96)


def _fmt(x):
    return "%.6g" % x


def _tol_text(abs_tol, rel_tol, unit):
    parts = []
    if abs_tol is not None:
        parts.append("%s %s" % (_fmt(abs_tol), unit))
    if rel_tol is not None:
        parts.append("%s %%" % _fmt(100 * rel_tol))
    return " or ".join(parts) if parts else "equal"


def _info(info, default_unit):
    """[(label, value, unit)] for information refs; an entry is a ref or (ref, unit)."""
    out = []
    for r in info:
        ref, u = (r if isinstance(r[0], tuple) else (r, default_unit))
        try:
            out.append((label(ref), val(ref), u))
        except Missing:
            out.append((label(ref), None, u))
    return out


def agree(cid, title, refs, unit, abs_tol=None, rel_tol=None, info=(), note=""):
    """All of `refs` must agree pairwise within abs_tol (unit) OR rel_tol (fraction of the
    larger magnitude). `info` refs are printed, not tested."""
    print()
    print("  %s  %s" % (cid, title))
    try:
        vals = [(label(r), val(r)) for r in refs]
    except Missing as e:
        print("      SKIP — symbol not found: %s" % e)
        RESULTS.append((cid, title, "SKIP"))
        TABLE.append((cid, title, "SKIP", [], None, "symbol not found: %s" % e))
        return
    extra = _info(info, unit)
    hi = max(vals, key=lambda x: x[1])
    lo = min(vals, key=lambda x: x[1])
    spread = hi[1] - lo[1]
    scale = max(abs(hi[1]), abs(lo[1]), 1e-30)
    ok_abs = abs_tol is not None and spread <= abs_tol + 1e-12
    ok_rel = rel_tol is not None and spread <= rel_tol * scale + 1e-12
    if abs_tol is None and rel_tol is None:
        ok_abs = spread == 0.0
    ok = ok_abs or ok_rel
    print("      %s" % ("PASS — values agree" if ok else "FAIL — CONTRADICTION LIVE"))
    for lb, v in vals:
        print("      %-58s %s %s" % (lb, _fmt(v), unit))
    for lb, v, u in extra:
        print("      %-58s %s %s   (information)" % (lb, "n/a" if v is None else _fmt(v), u))
    if spread == 0.0:
        print("      %-58s %s %s  (identical)" % ("worst spread", _fmt(spread), unit))
    else:
        print("      %-58s %s %s  (%s vs %s), %.2f %% of the larger" % (
            "worst spread", _fmt(spread), unit, hi[0], lo[0], 100 * spread / scale))
    print("      tolerance: %s" % _tol_text(abs_tol, rel_tol, unit))
    for ln in note.strip().splitlines():
        print("      %s" % ln.strip())
    RESULTS.append((cid, title, "PASS" if ok else "FAIL"))
    TABLE.append((cid, title, "PASS" if ok else "FAIL", vals, (hi[0], lo[0], spread), _tol_text(abs_tol, rel_tol, unit)))


def at_most(cid, title, a_ref, b_ref, unit, rel_tol=0.0, abs_tol=0.0, info=(), note=""):
    """a must not exceed b (a <= b + abs_tol + rel_tol*|b|): a requirement against its limit."""
    print()
    print("  %s  %s" % (cid, title))
    try:
        a, b = val(a_ref), val(b_ref)
    except Missing as e:
        print("      SKIP — symbol not found: %s" % e)
        RESULTS.append((cid, title, "SKIP"))
        TABLE.append((cid, title, "SKIP", [], None, "symbol not found: %s" % e))
        return
    extra = _info(info, unit)
    ok = a <= b + abs_tol + rel_tol * abs(b) + 1e-12
    print("      %s" % ("PASS — values agree (a <= b)" if ok else "FAIL — CONTRADICTION LIVE (a > b)"))
    print("      %-58s %s %s   (must not exceed)" % (label(a_ref), _fmt(a), unit))
    print("      %-58s %s %s   (limit)" % (label(b_ref), _fmt(b), unit))
    for lb, v, u in extra:
        print("      %-58s %s %s   (information)" % (lb, "n/a" if v is None else _fmt(v), u))
    print("      %-58s %s %s   (%s)" % ("a - b", _fmt(a - b), unit,
                                       "%s %% of the limit" % _fmt(100 * (a - b) / abs(b)) if b else "limit is zero"))
    print("      tolerance: %s" % _tol_text(abs_tol if abs_tol else None, rel_tol if rel_tol else None, unit)
          if (abs_tol or rel_tol) else "      tolerance: none (a hard limit)")
    for ln in note.strip().splitlines():
        print("      %s" % ln.strip())
    RESULTS.append((cid, title, "PASS" if ok else "FAIL"))
    TABLE.append((cid, title, "PASS" if ok else "FAIL", [(label(a_ref), a), (label(b_ref), b)],
                  (label(a_ref), label(b_ref), a - b), "a <= b"))


# ═════════════════════════════════════════════════ cross-module contradictions
def cross_checks():
    hdr("X. CROSS-MODULE CONTRADICTIONS — each re-tested from live symbols")

    # X-1 harness mass: pd (assumed row), sys (run-by-run), pay (run-by-run)
    agree("X-1", "harness delta mass: layer 1's row vs sys's runs vs pay's runs",
          [L("pd", "M_HARNESS_DELTA"), L("sys", "HARNESS_ADDED_KG"), L("pay", "M_HARNESS_DELTA")],
          "kg", abs_tol=KG_TOL,
          info=[L("sys", "HARNESS_REMOVED_KG"), L("install", "M_NOSE_BUS + M_TIE")],
          note="pd.M_HARNESS_DELTA is ASSUMED; sys credits the removed runs separately (information).")

    # X-2 SDR core mass
    agree("X-2", "SDR core mass: layer 1's row vs pay's build-up",
          [L("pd", "M_SDR_CORE"), L("pay", "M_SDR_CORE")], "kg", abs_tol=KG_TOL,
          info=[L("mass", "row_kg(COMPOSED, R_CORE)")],
          note="mass adopts the composed figure (information): pay's converters/enclosure/C2 chain less the class sink and plate.")

    # X-3 SDR sink (+ duct)
    agree("X-3", "SDR heat sink (+ ram duct): layer 1's allowance vs pay's class figure vs install's sized sink",
          [L("install", "SDR_ALLOC_KG"), L("pay", "M_HEATSINK_DUCT"), L("install", "M_SDR_SINK + M_SDR_DUCT")],
          "kg", abs_tol=KG_TOL,
          note="pd's heatsink row is the 0.15 kg allowance; pay sizes at a W/kg class figure; install sizes the plate-fin on the case limit.")

    # X-4 closure panel mass
    agree("X-4", "turret-well closure panel mass: layer 1 vs lam (ply by ply) vs loft vs pay",
          [L("pd", "M_WELL_CLOSURE"), L("lam", "M_PANEL"), L("loft", "M_PANEL_LOFT"), L("pay", "M_WELL_CLOSURE")],
          "kg", abs_tol=KG_TOL)

    # X-5 tray hangers
    agree("X-5", "tray hangers mass: lam's laminate hanger vs install's 6061-T6 tube",
          [L("lam", "M_HANGERS"), L("install", "M_HANGERS")], "kg", abs_tol=KG_TOL,
          info=[(L("lam", "ARM_REAL"), "m"), (L("install", "ARM"), "m")],
          note="the two modules size the hanger on different arms and in different materials.")

    # X-6 forward module
    agree("X-6", "forward pack module mass: layer 1's cell-fraction rule vs install's built part vs sd's tray load",
          [L("pd", "NOSE_MODULE['m']"), L("install", "NOSE_MODULE_MASS"), L("sd", "M_FWD_MODULE")],
          "kg", abs_tol=KG_TOL,
          info=[(L("install", "P_NOSE"), "strings"), (L("pd", "DP_NOSE"), "strings")],
          note="install builds the module at its own P_NOSE strings (information); pd at DP_NOSE.")

    # X-7 strings vs launcher ceiling
    at_most("X-7", "composed mass at layer 1's forward-string count vs the launcher's corner ceiling",
            L("mass", "CANDS[pd.DP_NOSE]['m']"), L("pd", "M_LAUNCH_CEILING"), "kg", abs_tol=KG_TOL,
            info=[(L("mass", "STRINGS_COMPOSED"), "strings"), (L("pd", "DP_NOSE"), "strings"),
                  L("mass", "MTOW_COMPOSED")],
            note="layer 1 fits pd.DP_NOSE strings; mass's closure steps down to STRINGS_COMPOSED; the ceiling is pd's.")
    agree("X-7b", "launcher ceiling: layer 1's figure vs mass's bound copy vs ops's launch margin at the corner",
          [L("pd", "M_LAUNCH_CEILING"), L("mass", "M_CEILING"),
           L("ops", "MTOW_COMPOSED * pd26e.CAT_A_MEAN_MAX_G / LAUNCH_ROWS[2]['lc']['a_g']",
             "ops.LAUNCH_ROWS[2] corner case at the catapult gate")],
          "kg", abs_tol=KG_TOL,
          note="ops's ceiling is its own corner-launch case (LAUNCH_ROWS[2]) scaled to the catapult's mean-g gate (a_g is linear in m).")

    # X-8 MTOW
    agree("X-8", "MTOW: layer 1's frozen figure vs the composed statement vs mfg's BOM",
          [L("pd", "MTOW"), L("mass", "MTOW_COMPOSED"), L("mfg", "BOM_MASS")], "kg", abs_tol=KG_TOL,
          info=[(L("mass", "STRINGS_COMPOSED"), "strings"), (L("pd", "DP_NOSE"), "strings")])

    # X-9 time on station
    agree("X-9", "time on station: layer 1 vs prop's BEMT chain vs sys's hotel vs ops's sortie vs mass's composed chain",
          [L("pd", "T_ONSTATION"), L("prop", "T_ONSTATION_TRIM"), L("sys", "T_ONSTATION_SYS_H"),
           L("ops", "T_STATION_H"), L("mass", "T_ONSTATION_COMPOSED")],
          "h", rel_tol=REL_TOL,
          info=[L("prop", "T_ONSTATION_FULL"), (L("sys", "T_ONSTATION_DELTA_MIN"), "min (sys - pd)"), L("mass", "T_FLOOR_H")],
          note="the chains differ by design (trim, transit, hotel, strings); the audit asks whether they are one number to 2 %.")

    # X-10 hotel power
    agree("X-10", "station hotel power at EMCON-2: layer 1's row vs sys's build-up",
          [L("pd", "HOTEL_W"), L("sys", "HOTEL_SYS_W")], "W", rel_tol=REL_TOL,
          info=[L("sys", "HOTEL_SYS_RF26E_W")],
          note="2 % is sys's own convergence rule (sys.HOTEL_TOL_FRAC, the 26E's).")

    # X-11 fleet
    agree("X-11", "fleet size to hold three on station: layer 1 vs sys vs ops vs mass",
          [L("pd", "FLEET['n']"), L("sys", "FLEET_SYS_SWAP['n']"), L("ops", "N_AC_FLEET"),
           L("mass", "FLEET_COMPOSED['n']")], "airframes", abs_tol=INT_TOL,
          info=[(L("pd", "FLEET['cycle']"), "h"), (L("ops", "T_AC_CYCLE_S / 3600.0"), "h")])

    # X-12 recharge time
    agree("X-12", "pack turn-round: layer 1's CITED swap/recharge time vs sys's charge in place vs ops's main-module charge",
          [L("pd", "T_RECHARGE_H"), L("sys", "T_CHARGE_CELL_H"), L("ops", "CHARGE_MAIN_H")], "h", rel_tol=REL_TOL,
          info=[L("sys", "T_CHARGE_FIELD_H")],
          note="layer 1's 1 h is a swap time (CITED); sys/ops charge times are physics at the cell limit / the field charger.")

    # X-13 keel bulkhead station
    agree("X-13", "keel forward bulkhead station: sd vs loft (as packed) vs lam (frame actually laid)",
          [L("sd", "X_KEEL_BULKHEAD"), L("loft", "X_KEEL_BULKHEAD_LOFT"), L("lam", "X_CARRY")],
          "m", abs_tol=M_TOL)

    # X-14 tray arm
    agree("X-14", "tray cantilever arm: sd vs loft (as packed) vs lam (real frame) vs install's hanger",
          [L("sd", "TRAY_ARM"), L("loft", "TRAY_ARM_LOFT"), L("lam", "ARM_REAL"), L("install", "ARM")],
          "m", abs_tol=M_TOL)

    # X-15 panel flange / bond
    agree("X-15", "closure-panel bond flange: sd's CITED land vs the narrowest land loft leaves vs the overlap lam needs",
          [L("sd", "PANEL_FLANGE_MM"), L("loft", "FLANGE_MIN * 1000.0")], "mm", abs_tol=MM_TOL,
          info=[L("lam", "PANEL['overlap'][0] * 1000.0")],
          note="lam's overlap is the flange the bond NEEDS at its soak allowable (information, tested in X-15b).")
    at_most("X-15b", "closure-panel bond: the flange lam says it needs vs the land loft actually leaves",
            L("lam", "PANEL['overlap'][0] * 1000.0"), L("loft", "FLANGE_MIN * 1000.0"), "mm",
            info=[L("sd", "PANEL_FLANGE_MM"), (L("sd", "MS_PANEL_BOND"), "(margin)"), (L("loft", "MS_PANEL_BOND_LOFT"), "(margin)"),
                  (L("sd", "TAU_BOND_DESIGN_MPA"), "MPa"), (L("lam", "L.ADH_SOAK / 1e6"), "MPa")],
            note="sd's margin is on a 10 MPa ASSUMED allowable, lam's on the soak allowable.")

    # X-16 fuse band vs iced ultimate
    at_most("X-16", "pylon fuse: the iced flight ultimate must not reach the release band's lower edge",
            L("env", "P_PYLON_V_ULT_ICED"), L("sd", "FUSE_LO"), "N",
            info=[L("sd", "FUSE_HI"), L("lam", "F_BAND_LO"), L("lam", "F_BAND_HI"), L("lam", "F_PIN"),
                  L("sd", "P_PYLON_V_ULT"), (L("env", "ICE_VS_FUSE_LO"), "(ratio)")],
            note="sd sets FUSE_LO = the clean flight ultimate; env adds the ice mass on the pylon at the same load factor.")

    # X-16b the derivative's own fuse band against the same iced ultimate
    at_most("X-16b", "pylon fuse (derivative): the iced flight ultimate must not reach rec's release band lower edge",
            L("env", "P_PYLON_V_ULT_ICED"), L("rec", "FUSE_LO_REC"), "N",
            info=[L("rec", "FUSE_HI_REC"), L("sd", "FUSE_LO")],
            note="rec holds to the larger of the dry and iced ultimates, so X-16's parent figure is superseded in the LE.")

    # X-17 cluster heaters
    agree("X-17", "cold-corner heater load: layer 1's CITED 12 W cluster-heater row vs env's heater build-up",
          [L("pd", "P_CLUSTER_HEATERS_W"), L("env", "EX['total']")], "W", rel_tol=REL_TOL,
          info=[L("env", "CLUSTER_NEEDED_W"), L("pay", "2 * P_GIMBAL_HEATER_W + P_DOM_HEATER_W")],
          note="pd's cold mission adds only the cluster heaters (pd.MISSION_COLD); env builds the whole corner (pack films, pitot, bearings, DOM).\n"
               "CLUSTER_NEEDED_W (pods + DOM at the design mode) and pay's 2 x 5 W + 2 W are the cluster alone (information).")

    # X-18 C2 link margin
    agree("X-18", "aircraft C2 link margin at 50 km: layer 1's ledger figure vs sys's Friis budget",
          [L("pd", "LINK_MARGIN_DB_LEDGER"), L("sys", "C2_MARGIN_50_DB")], "dB", abs_tol=DB_TOL,
          info=[L("sys", "C2_MARGIN_TRANSIT_DB"), (L("pd", "LINK_RANGE_KM"), "km")])

    # X-19 roll crossover
    at_most("X-19", "roll crossover: fcs's roll-rate loop crossover must not exceed sys's admissible crossover",
            L("fcs", "W_ROLL_XOVER"), L("sys", "WC_MAX_OK_LE"), "rad/s", rel_tol=REL_TOL,
            info=[L("sys", "WC_CEILING_LE"), L("sys", "WC_WANT_LE"), L("sys", "WC_DESIGN_LE"),
                  L("fcs", "W_ROLL_XOVER_26E")],
            note="fcs.UPSTREAM_ROWS makes the same comparison; the structural-rule ceiling and the roll-mode demand are information.")

    # X-19b/c roll loop, on one footing (stab/roll reconciliation)
    agree("X-19b", "roll crossover ceiling: sys's continuous-notch figure vs fcs's crossover at its structural gain ceiling",
          [L("sys", "WC_MAX_OK_LE"), L("fcs", "W_ROLL_XOVER_CEIL")], "rad/s", rel_tol=0.05,
          info=[L("sys", "WC_GRID_PICK_LE"), L("sys", "WC_PREGVT_LE")],
          note="the parent's three-point notch grid returned 3.14 rad/s (information); the tolerance is 5 %, not the audit's 2 %.")
    agree("X-19c", "parent's roll tracking rule (crossover >= 2 x break): sys's verdict vs the flown law's (0 = not met)",
          [L("sys", "float(ROLL_RULE_MET_LE)"), L("fcs", "float(ROLL_TRACK_MET)")], "(0/1)", abs_tol=0.0,
          info=[L("sys", "WC_WANT_LE"), L("sys", "WC_NEED_LE")])

    # X-35 stab's stiffening plies in the statement and the BOM
    agree("X-35", "pylon base stiffening plies: stab's mass vs mass's composed part vs mfg's BOM increment",
          [L("stab", "DM_ADOPTED"), L("mass", "module_delta(COMPOSED, 'stab')"),
           L("mfg", "[r for r in BOM if r['id'] == '26ELE-761'][0]['kg0'] - lam.M_FUSE_PAIR")], "kg", abs_tol=KG_TOL)

    # X-36/37 the fleet identification set: mass in the statement and the BOM, power in the hotel
    agree("X-36", "identification set mass: idn's build-up vs mass's composed parts vs mfg's BOM rows 26ELE-781 to 786",
          [L("idn", "M_SET_KG"), L("mass", "module_delta(COMPOSED, 'idn')"),
           L("mfg", "sum(r['kg0'] for r in BOM if r['id'] in ('26ELE-781','26ELE-782','26ELE-783','26ELE-784','26ELE-785','26ELE-786'))")],
          "kg", abs_tol=KG_TOL)
    agree("X-37", "identification set mean load at the 12 V rail: idn's figure vs sys's load row vs sys's phase load",
          [L("idn", "ID_RAIL_W"), L("sys", "LOAD_LE['id'][2]['on']"), L("sys", "LOAD_STATION['items']['id']")],
          "W", rel_tol=REL_TOL)

    # X-38/39 the Silvus mesh node: mass in the statement and the BOM, power in the hotel
    agree("X-38", "mesh node mass: msh's build-up vs mass's composed parts vs mfg's BOM rows 26ELE-787 to 789",
          [L("msh", "M_SET_KG"), L("mass", "module_delta(COMPOSED, 'msh')"),
           L("mfg", "sum(r['kg0'] for r in BOM if r['id'] in ('26ELE-787','26ELE-788','26ELE-789'))")],
          "kg", abs_tol=KG_TOL)
    agree("X-39", "mesh node mean load at the 12 V rail: msh's figure vs sys's load row vs sys's phase load",
          [L("msh", "MSH_RAIL_W"), L("sys", "LOAD_LE['msh'][2]['on']"), L("sys", "LOAD_STATION['items']['msh']")],
          "W", rel_tol=REL_TOL)

    # X-20 PA thermal path
    agree("X-20", "SDR tray heat at EMCON-2 with the PA in the pods (F.7A): install vs env vs pay",
          [L("install", "HEAT_TRAY_EMCON2_PODS_W"), L("env", "Q_BAY_DESIGN_W"),
           L("pay", "HEAT_BY_MODE[MODE_DESIGN]['tray']")], "W", rel_tol=REL_TOL)
    agree("X-20b", "SDR tray heat at EMCON-2 with the PA in the tray (bounding placement): install vs env",
          [L("install", "HEAT_TRAY_EMCON2_W"), L("env", "Q_BAY_HOT_FLIGHT_W")], "W", rel_tol=REL_TOL,
          info=[(L("install", "ETA_DCDC"), "(eff)"), (L("env", "ETA_CONV"), "(eff)"), (L("install", "ETA_PA"), "(eff)"), (L("env", "ETA_PA"), "(eff)")])
    agree("X-20c", "SDR tray heat in the EMCON-3 surge, PA in the tray: install vs env",
          [L("install", "HEAT_TRAY_SURGE_W"), L("env", "Q_BAY_SURGE_W")], "W", rel_tol=REL_TOL)

    # X-21 prop climb winding
    agree("X-21", "motor winding, hot-day climb start (WOT, ISA+35): install's network vs prop's BEMT/motor map",
          [L("install", "T_WIND_HOT_FIELD_LE"), L("prop", "WINDING[2][2]")], "C", abs_tol=K_TOL,
          info=[(L("install", "THERMAL_CASES_LE[1][1]"), "m (install's hot field)"),
                (L("prop", "WINDING[2][1]['h']"), "m (prop's hot-and-high field)"),
                (L("install", "T_WIND_LIMIT_C"), "C (limit)"), (L("prop", "T_WIND_LIMIT_C"), "C (limit)")],
          note="like for like on the hot-day WOT climb start; the two modules put it at different field elevations.")
    agree("X-21b", "motor winding, top of the design climb (WOT, 1,500 m ISA): install vs prop",
          [L("install", "T_WIND_CLIMB_TOP_LE"), L("prop", "WINDING[1][2]")], "C", abs_tol=K_TOL)

    # X-22 recovery stow window
    at_most("X-22", "gimbal stow: stow travel time vs the sequence from the deployment command to pilot-chute launch",
            L("rec", "T_STOW_S"), P("rec", "T_SEQ"), "s",
            info=[L("rec", "T_DEPLOY_WINDOW_S"), L("ops", "T_STOW_GIMBAL_S"), L("fcs", "STOW['t_stow']"),
                  L("rec", "STOW_RULE['margin_s']")],
            note="sd R-SD-LE-11 reads 'masts stowed before deployment'; rec's window is detection + sequence, so the stow fits only if started at detection.")
    at_most("X-22b", "gimbal stow: pay's stow-switch window must lie inside the elevation that clears the belly",
            L("pay", "STOW_TOL_DEG"), L("rec", "-EL_CLEAR_BELLY_DEG"), "deg",
            info=[(L("rec", "STOW_RULE['el_deg']"), "deg (stow elevation)")],
            note="rec.EL_CLEAR_BELLY_DEG is the (negative) elevation at which a mast tip reaches the belly plane; compared as a magnitude.")

    # X-23 roll-strike angle
    agree("X-23", "roll-strike angle, mast pod: sd vs loft's drawn belly vs rec's dynamic landing",
          [L("sd", "ROLL_STRIKE_POD_LE"), L("loft", "ROLL_STRIKE_POD_LOFT"), L("rec", "ROLL_STRIKE_POD_STROKE")],
          "deg", abs_tol=DEG_TOL, info=[L("loft", "ROLL_STRIKE_POD_CHINE")])
    agree("X-23b", "roll-strike angle, wing tip: sd vs loft's tip section vs rec's dynamic landing",
          [L("sd", "ROLL_STRIKE_TIP_LE"), L("loft", "ROLL_STRIKE_TIP_LOFT"), L("rec", "ROLL_STRIKE_TIP_STROKE")],
          "deg", abs_tol=DEG_TOL, info=[L("loft", "ROLL_STRIKE_TIP_CHINE")])

    # X-24 as-packed CG
    agree("X-24", "full-set CG station: layer 1's statement vs loft's as-packed vs mass's composed",
          [L("pd", "X_CG"), L("loft", "X_CG_PACKED"), L("mass", "COMPOSED['x']")], "m", abs_tol=M_TOL)
    agree("X-24b", "aft static margin: layer 1 vs loft's as-packed vs mass's composed (fraction of MAC)",
          [L("pd", "SM_AFT"), L("loft", "SM_AFT_PACKED"), L("mass", "SM_AFT_COMPOSED")], "MAC", abs_tol=0.005,
          info=[(L("pd", "SM_GATE"), "MAC")])

    # X-25 nose vent
    at_most("X-25", "nose-compartment vent: area ops requires vs the relief flap area lam proposes",
            L("ops", "A_VENT_NOSE_CM2"),
            L("lam", "RELIEF_FLAP_AREA_CM2"), "cm^2",
            info=[(L("lam", "M_RELIEF_FLAP_EST_KG"), "kg (flap, estimated, not booked)"), (L("lam", "M_PANEL"), "kg (panel, no cut-out)")],
            note="ops requires the vent area; lam proposes a latched relief flap (R-LAM-LE-9), not a cut-out in the closure panel, which stays sealed and flush (R-LE-PANEL, R-loft-LE-1). The area passes on paper; X-25b is the open part.")
    at_most("X-25b", "nose relief flap site: layer 2's belly-panel suction vs the largest suction a flap site may see (lam)",
            L("lam", "CP_MAX"),
            L("lam", "CP_RELIEF_SITE_MAX"), "Cp at V_D",
            info=[(L("lam", "P_RELIEF_NOM_MAX"), "Pa (highest nominal opening pressure)"), (L("sd", "P_PANEL_LIM"), "Pa (panel limit)")],
            note="the panel limit equals the belly suction at V_D, so a flap on the belly has no opening window; the flap needs a site with lower suction, chosen from a measured Cp (structural lead).")


# ══════════════════════════════════════════════════════════ structural checks
def s_manifest():
    hdr("S-1. MANIFEST — SHA-256 of every FROZEN-26E-MANIFEST.txt entry")
    path = os.path.join(HERE, "FROZEN-26E-MANIFEST.txt")
    n_bad = 0
    if not os.path.exists(path):
        print("  SKIP — FROZEN-26E-MANIFEST.txt not found")
        return 0
    entries = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            m = re.match(r"^([0-9a-fA-F]{64}) [ *](.+)$", line)
            if not m:
                print("  FAIL — unparseable manifest line: %r" % line)
                n_bad += 1
                continue
            entries.append((m.group(1).lower(), m.group(2)))
    for want, name in entries:
        fp = os.path.join(HERE, name)
        if not os.path.exists(fp):
            print("  FAIL  %-26s MISSING (manifest %s...)" % (name, want[:16]))
            n_bad += 1
            continue
        with open(fp, "rb") as fh:
            got = hashlib.sha256(fh.read()).hexdigest()
        ok = got == want
        n_bad += 0 if ok else 1
        print("  %s  %-26s %s" % ("PASS" if ok else "FAIL", name, got[:16] + ("" if ok else "  (manifest " + want[:16] + ")")))
    listed = {n for _, n in entries}
    extra = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, PARENT_PREFIX + "*.py"))
                   if os.path.basename(p) not in listed)
    print("  parent modules on disk but not in the manifest: %s" % (", ".join(extra) if extra else "none"))
    print("  manifest entries: %d, mismatches: %d" % (len(entries), n_bad))
    return n_bad


def _const_assigns(path):
    """{NAME: (lineno, is_typed_literal)} for module-scope UPPERCASE assignments (last binding wins)."""
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)
    out = {}
    imported_parents = set()
    def literal(v):
        return v is not None and not any(isinstance(n, (ast.Name, ast.Attribute, ast.Call, ast.Subscript))
                                         for n in ast.walk(v))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.startswith(PARENT_PREFIX):
                    imported_parents.add(a.name[len(PARENT_PREFIX):])
        elif isinstance(node, ast.ImportFrom) and node.module and node.module.startswith(PARENT_PREFIX):
            imported_parents.add(node.module[len(PARENT_PREFIX):])
    for node in tree.body:
        tg = (node.targets if isinstance(node, ast.Assign)
              else [node.target] if isinstance(node, ast.AnnAssign) else [])
        for t in tg:
            if isinstance(t, ast.Name) and re.match(r"^[A-Z][A-Z0-9_]{2,}$", t.id):
                out[t.id] = (node.lineno, literal(getattr(node, "value", None)))
    return out, imported_parents


def _num(mod, name):
    v = getattr(mod, name, None)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def s_shadow():
    hdr("S-2. LITERAL SHADOW — an UPPERCASE name re-bound with a different value than its owner")
    print("  Owner order: layer 1 (pd) and layer 2 (sd) first; a name neither defines is compared with the frozen")
    print("  parents the module imports. pd and sd are not compared with the parents (they override them by design);")
    print("  sd is compared with pd.")
    print("  COUNTED: any differing re-binding of a pd/sd name (the X_HARNESS_DELTA case), and any TYPED LITERAL that")
    print("  differs from a parent's constant of the same name. NOT counted: a same-named result the module RE-DERIVES")
    print("  from imported symbols at the 26E-LE state (the DELTA design); listed as information.")
    counted = []
    derived = []
    n_names = 0
    for tag in module_tags():
        mod = MODS.get(tag)
        if mod is None:
            continue
        fp = os.path.join(HERE, PREFIX + tag + ".py")
        try:
            names, imp = _const_assigns(fp)
        except SyntaxError:
            continue
        auth = []
        if tag != "pd":
            auth.append(("pd", MODS.get("pd")))
        if tag not in ("pd", "sd"):
            auth.append(("sd", MODS.get("sd")))
        parents = []
        if tag not in ("pd", "sd"):
            for pt in sorted(imp | {tag}):
                pm = parent(pt)
                if pm is not None:
                    parents.append((PARENT_PREFIX + pt, pm))
        for name, (ln, is_lit) in sorted(names.items(), key=lambda kv: kv[1][0]):
            mine = _num(mod, name)
            if mine is None:
                continue
            n_names += 1
            owners = [(PREFIX + t, m, True) for t, m in auth if m is not None and _num(m, name) is not None]
            if not owners:
                owners = [(n, m, False) for n, m in parents if _num(m, name) is not None]
            for oname, om, in_layer in owners:
                theirs = _num(om, name)
                if abs(mine - theirs) > 1e-9 * max(1.0, abs(theirs)):
                    rec = (PREFIX + tag, ln, name, mine, oname, theirs, is_lit)
                    (counted if (in_layer or is_lit) else derived).append(rec)
                    break
    print("  numeric UPPERCASE module-scope names examined: %d" % n_names)
    cap = 60
    for f, ln, name, mine, oname, theirs, is_lit in counted[:cap]:
        print("  FAIL  %s.py:%d  %s = %s  vs  %s.%s = %s  (%s)" % (
            f, ln, name, _fmt(mine), oname, name, _fmt(theirs), "typed literal" if is_lit else "re-derived, same layer"))
    if len(counted) > cap:
        print("  ... %d more not listed" % (len(counted) - cap))
    print("  shadows counted: %d" % len(counted))
    print("  information: %d same-named results re-derived at the 26E-LE state against a parent module's value (not counted)" % len(derived))
    return len(counted)


def s_scope():
    hdr("S-3. D7 SCOPE — forbidden payload-performance names (test_26ele.TestScopeRule's own scanner)")
    scan = None
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            import test_26ele
        scan = test_26ele.TestScopeRule.scan
        print("  scanner: test_26ele.TestScopeRule.scan (FORBIDDEN = %s)" % test_26ele.TestScopeRule.FORBIDDEN)
    except Exception as e:
        print("  SKIP — test_26ele.TestScopeRule not importable (%s: %s)" % (type(e).__name__, str(e)[:100]))
        return 0
    findings = []
    paths = sorted(glob.glob(os.path.join(HERE, PREFIX + "*.py")))
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            findings += scan(fh.read(), os.path.basename(p))
    print("  derivative modules scanned: %d" % len(paths))
    for f in findings[:40]:
        print("  FAIL  %s" % f)
    if len(findings) > 40:
        print("  ... %d more not listed" % (len(findings) - 40))
    print("  forbidden-name findings: %d" % len(findings))
    return len(findings)


# ═══════════════════════════════════════════════════════════════════ main
def main():
    hdr("MODULES — discovered by glob, imported once, no main() called")
    load_all()
    print("  layers 1-2: %s" % ", ".join(t for t in module_tags() if t in LAYER12 and t in MODS))
    l3 = [t for t in module_tags() if t not in LAYER12 and t in MODS]
    print("  layer 3 (%d): %s" % (len(l3), ", ".join(l3)))
    for t in sorted(IMPORT_ERRORS):
        print("  IMPORT FAILED  %s%s: %s" % (PREFIX, t, IMPORT_ERRORS[t]))
    print("  symbols are read live; '26E:' marks a frozen-parent symbol, other prefixes are fischer26ele_<tag>")
    pd = MODS.get("pd")
    if pd is not None:
        print("  baseline: MTOW %.3f kg, %dS%dP, station %.0f m AGL" % (
            pd.MTOW, pd.PACK["S"], pd.PACK["P"], pd.H_AGL_STATION))

    cross_checks()
    n_pass = sum(1 for r in RESULTS if r[2] == "PASS")
    n_fail = sum(1 for r in RESULTS if r[2] == "FAIL")
    n_skip = sum(1 for r in RESULTS if r[2] == "SKIP")

    s1 = s_manifest()
    s2 = s_shadow()
    s3 = s_scope()

    hdr("SUMMARY")
    print("  %-7s %-6s %s" % ("check", "result", "title"))
    for cid, title, state in RESULTS:
        print("  %-7s %-6s %s" % (cid, state, title[:78]))
    print()
    print("  cross-module checks: %d   PASS %d   FAIL %d   SKIP (symbol not found) %d" % (len(RESULTS), n_pass, n_fail, n_skip))
    print("  structural: manifest mismatches %d, literal shadows %d, D7 scope findings %d" % (s1, s2, s3))
    print()
    print("  LIVE CROSS-MODULE CONTRADICTIONS: %d" % n_fail)
    print("  LIVE STRUCTURAL FINDINGS:         %d" % (s1 + s2 + s3))
    print("  LIVE CONTRADICTIONS, TOTAL:       %d" % (n_fail + s1 + s2 + s3))
    print("  (information, not a failure: exit 0)")


if __name__ == "__main__":
    main()
    sys.exit(0)
