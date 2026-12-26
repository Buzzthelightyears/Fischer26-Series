#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — MANUFACTURING PACKAGE, LAYER 3 (the production package for a third-party shop)
================================================================================================

Layer 3 of the Fischer 26E-LE package, wave 2. The 26E-LE is the family member a third party
will build. The 26E's production package (`fischer26e_mfg.py`, frozen 2026-09-29) already
holds the drawing tree, the process plan, the tooling, the BOM, the cost split, the GD&T, the
stack-ups and the acceptance test for the airframe the LE inherits; this file imports all of it
and says, drawing by drawing, what is the SAME, what is a new dash number, what is gone and what
is new — then prices, tools, schedules, tolerances and tests the difference.

WHAT THIS IS
------------
The derivative's production package, at PDR level, for a shop that has never seen the 26E:
  * COMMON_PARTS / DELTA_TREE — every one of the parent's drawings classified exactly once as
    COMMON (same number, same part), MODIFIED (same part, a new dash number), DELETED or, for
    parts that have no parent, NEW (26ELE-nnn), with the counts and the commonality fraction by
    mass and by part count;
  * BOM — every row with mass wired to the composed weight statement (`mass` when present,
    else layer 1's rows with the wave-1 deltas substituted, said loudly), MAKE / BUY /
    INTEGRATOR-FURNISHED, a supplier part-number identity per tier (lo / mid / hi) for the BUY
    rows, a price band per tier with its basis and date, group sums, unit cost per tier, a
    10-unit lot on the parent's Wright curves and the delta against the 26E's unit cost;
  * TOOLING_REUSE — every 26E tool REUSED, MODIFIED or DELETED, and the NEW tools;
  * operations with hours (`mfg26e.part_hours` on every laminated part, new and old), the ATP
    hours, a Gantt-style sequence with the critical path and elapsed days per aircraft;
  * GD&T and stack-ups: the parent's callouts that still matter, and the new ones — closure
    panel flushness, pylon pad angle, tray position against the keel bulkhead, the DOM pad —
    with the forward module stacked in the well against loft's dimensions;
  * ATP_LINES — a number on every line: the parent's lines re-set at the 26E-LE's numbers, the
    turret and Starlink lines deleted, and the PAY-, FM- and LE- lines the swap adds;
  * HANDOVER_TEXT — plain language for the shop: what to order first, what to make first, what
    to measure before the first layup, which three numbers to call the designer about, where
    the frozen drawings live, and the acceptance sequence.

WHAT THIS IS NOT
----------------
Not a re-design: no part is re-sized here; a number that does not close is reported with its
symbol. Not a payload document: antenna gain, pattern, EIRP, J/S, jamming or DF range, DF
accuracy, pointing, tracking and employment are outside the scope rule (D7) and appear only as
ledger keys (CITED F.7A, F.7LE). The PAY- acceptance lines test the AIRFRAME's side of each
interface — mass, CG, bus voltage and ripple, inrush, interlock action, pylon fuse, slew
reaction, thermal soak, port isolation of a stated test source — never the payload's function.
Not a quotation: every price is a band, labelled with its basis and date; where a band is
ASSUMED it says so. Payload LRUs (mast gimbal, DOM, SDR core internals) are
INTEGRATOR-FURNISHED: interface and mass only, no price.

METHOD AND SOURCES
------------------
Parent: `fischer26e_mfg` (called, not copied): drawing_tree(), bom_rows(), tooling_rows(),
part_hours(), atp_lines(), labour_by_group(), wright_avg(), unit_k(), GDT, stack_up(), the cost
split and every tolerance constant. Frozen layers: `fischer26ele_pd`, `fischer26ele_sd`. Siblings
(guarded; the header says which were found): pay, prop, install, dyn, flutter, lam, loft, sys, env,
rec, ops, sig, fcs and mass. A part is COMMON when the LE module that owns it leaves its mass and
geometry as the parent's (to 1e-6 kg), MODIFIED when it re-derives it, DELETED when the LE has
no counterpart. Where two siblings claim the same part the owner named in section 1 wins and the
conflict is printed (UPSTREAM FINDING). Prices: the parent's cited bands (Molicel P45B USD 6.99,
18650batterystore.com, 2026-09-27; T-Motor U11 II USD 349.90, irlock.com, 2026-09-27) and this
file's own class bands, each marked CITED or ASSUMED. USD figures this file prints use its own
EURUSD_ECB (ECB reference rate 2026-10-02, ASSUMED until refreshed), not the parent's EUR_USD;
the parent's EUR prices converted from USD (cells, motor) are re-based to USD / EURUSD_ECB, with
the parent's EUR band kept beside them (lo_par / hi_par, FX_ROWS).
Supplier part numbers carry a STATUS: CITED (read from the supplier's page on the date
given), SERIES (a catalogue family named from its public catalogue; the shop confirms the
ordering suffix), QUOTE (no catalogue part exists) or FURNISHED.
"""
import contextlib
import importlib
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import fischer26e_pd as pd26e                      # noqa: E402
import fischer26e_sd as sd26e                      # noqa: E402
import fischer26e_mfg as mfg26e                    # noqa: E402  the parent
import fischer26ele_pd as pd                       # noqa: E402  layer 1
import fischer26ele_sd as sd                       # noqa: E402  layer 2

W = pd.W                                           # columns of the printed listing (house style 80-96)
MM = mfg26e.MM
PCT = mfg26e.PCT
MIN_PER_H = mfg26e.MIN_PER_H
H_PER_DAY = mfg26e.H_PER_DAY
G0 = pd.G0
MTOW = pd.MTOW
LABOUR_EUR_H = mfg26e.LABOUR_EUR_H
# ───────────────────────────────────────────────────────────────── currency (derivative level)
# The parent's mfg26e.EUR_USD (1.1367, cited as the ECB rate of 2026-09-25) is left as frozen. QA: the ECB
# sheet for 2026-09-25 reads 1.1403; 1.1367 is the 2026-09-24 rate. Every USD figure this file and its page
# print uses the rate below. The parent's EUR prices that were converted from cited USD prices (cells:
# P45B_EUR = P45B_USD / EUR_USD; motor: U11_EUR = MOTOR_USD / EUR_USD) embed the parent's 1.1367; this file
# RE-BASES those two lines (cells 26E-501 and 26ELE-551, motor 26E-410) to USD source / EURUSD_ECB and keeps
# the parent's EUR band on each line as lo_par / hi_par. Every other parent price is a native-EUR band
# (ASSUMED or EUR-quoted) and is not touched.
EURUSD_ECB = 1.1225
EURUSD_ECB_DATE = "2026-10-02"
EURUSD_ECB_SRC = ("ECB euro foreign exchange reference rate for 2026-10-02, read from the ECB USD graph page; "
                  "the daily sheet could not be fetched; ASSUMED until refreshed")
EUR_USD = EURUSD_ECB                                # the name the parent uses, re-based for this file
EUR_USD_PARENT = mfg26e.EUR_USD                     # the parent's, for the record only
# re-base of the parent's USD-sourced EUR prices: same USD source, same parent factors, this file's rate
FX_REBASE = EUR_USD_PARENT / EURUSD_ECB              # parent EUR x this = USD source / EURUSD_ECB
P45B_EUR_ECB = mfg26e.P45B_USD / EURUSD_ECB          # EUR per P45B cell (the parent's CITED USD price)
# P45B: the cited USD price is a vendor sale; the regular price was read at QA 2026-10-05. OWNER RULING
# 2026-10-06: a low-cost commodity part; the builder sources it at the best available price, no design
# action, not an open item. The band sensitivity is kept as information only (P45B_REG_DT1 below).
P45B_USD_REGULAR = 9.99                              # USD per cell, regular price, 18650batterystore.com, QA 2026-10-05
P45B_REG_FRAC = P45B_USD_REGULAR / mfg26e.P45B_USD - 1.0
CELL_EUR_ECB = (mfg26e.SI_PREMIUM[0] * P45B_EUR_ECB, mfg26e.SI_PREMIUM[1] * P45B_EUR_ECB)
U11_EUR_ECB = (mfg26e.MOTOR_USD / EURUSD_ECB, mfg26e.MOTOR_USD / EURUSD_ECB * mfg26e.EU_UPLIFT)
MOTOR_EUR_ECB = (U11_EUR_ECB[0] * mfg26e.MOTOR_QUOTE_FACTOR[0], U11_EUR_ECB[1] * mfg26e.MOTOR_QUOTE_FACTOR[1])
FX_REBASED_PN = ("cell", "motor")                    # the only parent prices derived from a USD source


def usd(eur):
    """USD for a EUR amount at this file's EURUSD_ECB (not the parent's rate)."""
    return eur * EURUSD_ECB


def usd_to_eur(u):
    """EUR for a USD amount at this file's EURUSD_ECB."""
    return u / EURUSD_ECB


def money(eur, usd_too=True):
    s = f"EUR {eur:,.0f}"
    return s + f" (USD {usd(eur):,.0f})" if usd_too else s


def band(lo, hi, usd_too=True):
    s = f"EUR {lo:,.0f}-{hi:,.0f}"
    return s + f" (USD {usd(lo):,.0f}-{usd(hi):,.0f})" if usd_too else s


say, para, head = mfg26e.say, mfg26e.para, mfg26e.head


# ───────────────────────────────────────────────────────────────── 0. guarded imports
# Every sibling is imported inside try/except; the header prints which were found. A missing
# sibling never changes a number silently: the row it owns falls back to layer 1's (named).
SIBLING_TAGS = ("pay", "prop", "install", "dyn", "flutter", "lam", "loft", "sys", "env", "rec",
                "ops", "sig", "fcs", "mass", "stab", "idn", "msh")
SIB, SIB_ERR = {}, {}
for _tag in SIBLING_TAGS:
    try:
        SIB[_tag] = importlib.import_module(f"fischer26ele_{_tag}")
    except Exception as _e:                                    # noqa: BLE001 - guard is the point
        SIB[_tag], SIB_ERR[_tag] = None, f"{type(_e).__name__}: {_e}"
FOUND = tuple(t for t in SIBLING_TAGS if SIB[t] is not None)
MISSING = tuple(t for t in SIBLING_TAGS if SIB[t] is None)
pay, prop, install, dyn, flutter, lam, loft = (SIB[t] for t in ("pay", "prop", "install", "dyn", "flutter", "lam", "loft"))
sysm, env, rec, ops, sig, fcs, mass, stab, idn, msh = (SIB[t] for t in ("sys", "env", "rec", "ops", "sig", "fcs", "mass", "stab", "idn", "msh"))
# stab's stiffened pylon base: the plate laid at stab.N_PLATE plies instead of lam's N_ADAPTER, the pad at stab.N_PAD
N_PLATE_FLOWN = stab.N_PLATE if stab is not None else None
N_PAD_FLOWN = stab.N_PAD if stab is not None else None
DM_STAB = stab.DM_ADOPTED if stab is not None else 0.0                       # kg, both pylons, over lam's plates and the wing pad
STAB_COST = (stab.variant_cost(stab.N_PLATE, stab.N_PAD, mfg26e, mfg26e.LABOUR_EUR_H) if stab is not None else None)
# stab.variant_cost returns material AND labour for the adopted plies. Only the material sits in BOM line 26ELE-761's
# price band; the layup hours (and so the labour) sit inside the payload group's hours. Both are stated, never the
# material increment alone as the per-aircraft figure.
STAB_COST_TXT = (None if STAB_COST is None else
                 f"stab's stiffened pylon base (plate {stab.N_PLATE} plies, pad {stab.N_PAD} plies, {stab.DM_ADOPTED:.3f} kg) adds "
                 f"EUR {STAB_COST['total'][0]:,.0f}-{STAB_COST['total'][1]:,.0f} per aircraft (stab.variant_cost): material "
                 f"EUR {STAB_COST['material'][0]:,.1f}-{STAB_COST['material'][1]:,.1f}, inside BOM line 26ELE-761's price band, plus "
                 f"{STAB_COST['hours']:.2f} h of layup = labour EUR {STAB_COST['labour'][0]:,.0f}-{STAB_COST['labour'][1]:,.0f}, "
                 f"inside the payload group's hours (not in the line's band)")
WAVE1 = ("pay", "prop", "install", "dyn", "flutter", "lam", "loft", "sys", "env", "rec", "ops", "sig")
WAVE1_ALL = all(SIB[t] is not None for t in WAVE1)
MASS_FOUND = mass is not None
FALLBACK = not MASS_FOUND


# ───────────────────────────────────────────────────────────────── 1. the 26E-LE weight statement
# The aircraft this file builds is the composed one. Row names are layer 1's (pd.MASS_ITEMS).
def _rn(prefix):
    hit = [r[0] for r in pd.MASS_ITEMS if r[0].startswith(prefix)]
    assert len(hit) == 1, prefix
    return hit[0]


R_WING, R_POD, R_TAIL = _rn("wing structure"), _rn("fuselage pod"), _rn("tail booms")
R_MOTOR, R_PACK, R_GIMBAL = _rn("motor + ESC"), _rn("battery pack"), _rn("mast gimbals")
R_DOME, R_AVION, R_HARN = _rn("dorsal dome"), _rn("avionics"), _rn("harness")
R_SERVO, R_SHOE, R_HEAT = _rn("servos"), _rn("catapult shoe"), _rn("heaters")
R_MOUNT, R_FWD, R_SDR = _rn("pack mounting"), _rn("forward pack module"), _rn("EW SDR core")
R_PANEL, R_COAX, R_REC = _rn("turret-well closure"), _rn("cluster coax"), _rn("recovery system")
ROWS_L1 = {r[0]: r[1] for r in pd.MASS_ITEMS}
BASIS_L1 = dict(pd.MASS_BASIS)
PAR_COMPOSED = {r[0]: r[2] for r in mfg26e.RECON}          # the 26E's composed rows (= its BOM sums)
PAR_ROW_BY_26E = {"mast gimbals (2)": R_GIMBAL, "dorsal dome mast": R_DOME}


def _have(*tags):
    return all(SIB[t] is not None for t in tags)


def mass_statement_from_mass():
    """The composed rows of `fischer26ele_mass`, by layer-1 row name, or None. The accessor is
    chosen when the sibling exists (section 'UPSTREAM FINDING: mass API')."""
    if mass is None:
        return None
    comp = getattr(mass, "COMPOSED", None)
    rows = comp["rows"] if isinstance(comp, dict) and "rows" in comp else None
    if rows is None:
        return None
    return {r[0]: float(r[1]) for r in rows}


MASS_ROWS_MASS = mass_statement_from_mass()
if MASS_FOUND and MASS_ROWS_MASS is None:           # a sibling that exists but whose API is not understood
    FALLBACK = True


# ───────────────────────────────────────────────────────────────── 2b. the configuration the statement describes
# `mass` re-ran layer 1's closure on the composed statement and may fit a different number of forward
# strings (and so a different keel-bulkhead shift) from layer 1's. The BOM follows the statement: its
# string count and loft's layout for it. Without mass it is layer 1's (pd.DP_NOSE) on loft's ADOPTED layout.
if FALLBACK:
    DP_FWD = loft.ADOPTED["dP"]
    SHIFT_M = loft.ADOPTED["delta"]
else:
    DP_FWD = int(mass.STRINGS_COMPOSED)
    SHIFT_M = mass.layout_for(DP_FWD, mass.ACTIVE_ALL)[0]
_EV = loft.ADOPTED if (DP_FWD, SHIFT_M) == (loft.ADOPTED["dP"], loft.ADOPTED["delta"]) else loft.evaluate("", DP_FWD, SHIFT_M)
PAIR = _EV["pair"]                         # loft's arrangement: x0, x1, z0, z1, L, W, H of the module and of the tray
X_KEEL_FWD = _EV["x_max"]                  # keel-bulkhead station for this layout, m
BOX_FWD = tuple(PAIR["mod"][4:7])          # the forward module's box, m
CELLS_FWD = loft.N_CELL_STRING * DP_FWD
N_CELLS_LE = mfg26e.N_CELLS + CELLS_FWD
P_PACK_LE = mfg26e.P_GROUP + DP_FWD                  # parallel groups of the joined pack (main + forward)
PACK_LE_TXT = f"12S{P_PACK_LE}P"
E_PACK_LE_WH = pd.E_USABLE_WH if FALLBACK else mass.E_USABLE_COMPOSED   # usable Wh of the pack this BOM builds
RESTATIONED = SHIFT_M > 0.0                # frames, bulkhead and main pack move only with a shift
SHIFT_TXT = f"{SHIFT_M * MM:.0f} mm"
DP_LAYER1 = pd.DP_NOSE
if FALLBACK:
    FWD_ROWS = list(install.NOSE_MODULE_ROWS)
else:
    FWD_ROWS = list(mass.install_module(DP_FWD)["rows"])


def tray_elements():
    """The tray structure by element, kg: mass's adjudicated build-up when it exists; else the single build
    at install's string count, from lam's and install's own symbols."""
    if not FALLBACK:
        return [(lab, kg) for lab, _own, kg, _x in mass.tray_structure(DP_FWD)]
    ts = install.TRAY_STRUCT_ROWS
    return [("hangers (lam, laminate)", lam.M_HANGERS), ("doubler pads under the hangers (lam)", lam.M_DBL_PADS),
            ("adhesive under the pads (lam)", lam.M_TRAY_ADH), ("keel-bulkhead disc doubler (lam)", lam.M_BULK_DBL),
            ("bond-flange widening (lam)", lam.M_BOND_WIDEN), ("floor, 2+2 twill on PMI (install)", ts[1][1]),
            ("bolts, 4 x M5 (install)", ts[3][1]), ("straps + buckles (install)", ts[4][1])]


TRAY_EL = dict(tray_elements())


# ───────────────────────────────────────────────────────────────── 2. supplier identities
# STATUS: CITED (read on a dated page), SERIES (a public catalogue family; the shop confirms the
# ordering suffix), QUOTE (no catalogue part exists), RAW (stock, specified by material),
# PRINT (made to print), FURNISHED (the integrator's). Prices are bands per tier, EUR, in the
# BOM rows; a price is CITED only where the parent cites it, every other price is ASSUMED.
PN_DATE = "2026-10-04"
PN = {
    # key: (status, lo tier, mid tier, hi tier, what the price band rests on)
    "cell": ("QUOTE", "Si-anode 21700, 370 Wh/kg class: no catalogue part; price at 3x Molicel INR21700-P45B",
             "same cell, 5x P45B", "same cell, 7x P45B",
             f"P45B USD {mfg26e.P45B_USD:.2f} CITED (18650batterystore.com, 2026-09-27, a sale price; regular USD {P45B_USD_REGULAR:.2f}, "
             f"+{P45B_REG_FRAC:.0%}); a low-cost commodity part: the builder sources it at the best available price, no design action. "
             "The 3-7x Si-anode premium is ASSUMED"),
    "holder": ("PRINT", "PA12-CF plate printed to drawing (MJF/SLS service bureau)", "PA12-CF, FDM (Markforged class)",
               "PA12-CF, SLS with vapour smoothing", "ASSUMED, service-bureau class"),
    "collector": ("RAW", "Ni201 strip 0.15 mm, 99.6 % + Cu-ETP 0.2 mm bridge, cut to drawing", "same, laser-cut",
                  "same, laser-cut and tinned leads", "ASSUMED, stock class"),
    "bms": ("QUOTE", "custom board around the TI BQ76952 (3S-16S monitor IC) + contactor driver",
            "same, assembled and tested lot of 10", "same, with redundant monitor and conformal coat",
            "ASSUMED, PCBA quote class"),
    "connector": ("SERIES", "Amass XT90-S (anti-spark) pair", "Amass XT90-S + AS150U class pre-charge",
                  "TE Connectivity DEUTSCH DT04-2P / DT06-2S (IP68)", "ASSUMED, distributor list class"),
    "fuse": ("SERIES", "Littelfuse MIDI 0498 series, 58 V DC (rated for the 12S bus; confirm the amp suffix)",
             "same, with the potted holder", "same, bolt-down holder, lot-certified",
             "ASSUMED; NOT the 0287 ATO blade: that family is 32 V DC (littelfuse.com, 2026-10-04) and cannot sit on a 50 V bus"),
    "heater_film": ("SERIES", "Kapton polyimide film heater, Omega KHLV series, custom shape",
                    "same with NTC bonded", "Minco HK5xxx series, thermofoil with sensor", "ASSUMED"),
    "potting": ("SERIES", "3M Scotch-Weld DP420 (structural epoxy)", "3M Scotch-Cast 2131 (flame-retardant potting epoxy)",
                "Henkel Loctite EA 9466", "ASSUMED"),
    "foam": ("SERIES", "closed-cell PE foam 5 mm (Zotefoams Plastazote LD33 class)", "Rogers PORON 4701 class",
             "Aerogel blanket 5 mm (Aspen Pyrogel XT class)", "ASSUMED"),
    "motor": ("QUOTE", "scaled T-Motor U11 II class (U11 II cited USD 349.90, irlock.com, 2026-09-27); quote",
              "same, mid quote", "same, with torque/KV re-wind quote",
              "parent MOTOR_QUOTE_FACTOR on the cited U11 II price"),
    "prop": ("QUOTE", "folding 32 in x 3-blade, 0.9 pitch ratio: bespoke, quote", "same, lot of 10", "same, balanced G2.5 set",
             "ASSUMED, parent class band"),
    "esc": ("QUOTE", "200 g class HV ESC, 14S, 150 A continuous: quote", "same, lot of 10", "same, with CAN telemetry",
            "ASSUMED, parent class band"),
    "servo": ("SERIES", "UAV industrial servo, 150 g class, -40 C rated (dyn's SERVO_CLASS)", "same, metal-gear, conformal",
              "same, with redundant potentiometer", "ASSUMED, parent class band (dyn)"),
    "avionics": ("SERIES", "NVIDIA Jetson Orin NX module on a carrier + FC + GNSS + air data + RC",
                 "same, rugged carrier", "same, with redundant FC", "ASSUMED, parent class band"),
    "boom": ("SERIES", "roll-wrapped carbon tube, supplier cure, to R-LAM-10", "same, 100 % ultrasonic", "same, lot-certified",
             "ASSUMED, parent class band"),
    "rec_cloth": ("SERIES", "MIL-C-7020 Type I, 1.1 oz ripstop nylon", "same, lot-certified", "same, silicone-coated",
                  "ASSUMED, parent class band scaled on mass"),
    "rec_cord": ("SERIES", "MIL-C-5040 Type II nylon cord", "same, lot-certified", "same, with test certificate",
                 "ASSUMED, parent class band"),
    "rec_web": ("SERIES", "MIL-W-4088 Type IV nylon webbing, 1 in", "same", "same, lot-certified", "ASSUMED"),
    "cutter": ("SERIES", "pyrotechnic reefing cutter, 1 s-class delay (Pioneer Aerospace/Vector Aerospace class)",
               "same, with delay certificate", "same, with delay test lot", "ASSUMED, parent class band"),
    "wire": ("SERIES", "M22759/32 (PTFE, silver-plated copper) hook-up wire, gauge per run",
             "same, shielded twisted pairs M27500", "same, with braid, lot-certified", "ASSUMED"),
    "coax": ("SERIES", "Times Microwave LMR-200-UF (pay COAX_CLASS)", "Times Microwave LMR-240-UF",
             "Huber+Suhner SUCOFLEX 104", "ASSUMED"),
    "circ": ("SERIES", "Amphenol / LEMO size-9 circular, 7-pin, IP67 (LEMO 0B series class)", "LEMO FGG.0B series, 7-pin",
             "LEMO FGG.0B.307.CLAD52Z class, IP68", "ASSUMED"),
    "sma": ("SERIES", "SMA bulkhead jack, 50 ohm, IP67 (Amphenol RF class)", "Huber+Suhner 23_SMA-50-0-1/111_NE class",
            "same, gold-plated, torque-marked", "ASSUMED"),
    "fastener": ("SERIES", "ISO 7380 / DIN 912 A2-70 / A4-70 stainless, per drawing", "same, A4-80, torque-marked",
                 "A286 aerospace (MS/NAS class)", "ASSUMED"),
    "captive": ("SERIES", "PEM CLS-M4 self-clinching nut class + quarter-turn receptacle", "same, captive screw",
                "Southco 82 series quarter-turn class", "ASSUMED"),
    "pin": ("RAW", "6061-T6 wire dia per lam.PIN_D, cut and gauged", "same, lot-qualified in tension", "same, 100 % pull-gauged",
            "ASSUMED"),
    "Al_machined": ("RAW", "6061-T6 machined to print (CNC shop)", "same, anodised", "same, anodised and inspected",
                    "ASSUMED, class band"),
    "Al_sheet": ("RAW", "6061-T6 sheet 2 mm, folded/welded box to print", "same, EMI gasket fitted", "same, alodined",
                 "ASSUMED, class band"),
    "pitot": ("SERIES", "heated pitot-static probe, 12 V, class figure (env)", "same", "same, lot-certified",
              "ASSUMED, parent class band"),
    "umbilical": ("SERIES", "ground-power connector + lead, ops's rating", "same, IP67", "same, lanyard-keyed",
                  "ASSUMED, parent class band"),
    "FURN": ("FURNISHED", "integrator-furnished LRU: interface and mass only", "", "", "no price: not the manufacturer's"),
}

# identities whose existence and headline rating were read on a dated page; no price was taken from them
PN_CHECKED = {
    "fuse": "littelfuse.com ATO 287 page: 32 V DC, so the 58 V family is chosen instead (2026-10-04)",
    "bms": "ti.com/product/BQ76952: the 3-16 series monitor (2026-10-04)",
    "potting": "farnell.com 3M Scotch-Weld DP420 cartridge listing (2026-10-04)",
    "connector": "gator-rc.com Amass XT90-S anti-spark pair listing (2026-10-04)",
}


# ───────────────────────────────────────────────────────────────── 3. the BOM, row for row
# Each row belongs to ONE layer-1 mass row (ROW); the rows of a mass row sum to its composed kg.
# `bal` marks the row that takes any residual when `mass` composes a row differently (section 4).
PAR_BOM = mfg26e.BOM
_PAR = {r["dwg"]: r for r in PAR_BOM}
GROUPS = tuple(mfg26e.GROUPS)
GATES_NOTE = "kg0 = the owner's figure; kg = after wiring to the composed statement"

FASTENER_QT_EUR = (2.0, 6.0)         # EUR each, captive M4 quarter-turn fastener — ASSUMED (distributor class)
ENCL_EUR = (120.0, 320.0)            # EUR, 2 mm Al folded/welded box + lid, EMI gasket — ASSUMED
SINK_EUR = (30.0, 90.0)              # EUR, milled finned sink — ASSUMED
DUCT_EUR = (8.0, 25.0)               # EUR, printed duct — ASSUMED
ADAPTER_EUR = (80.0, 220.0)          # EUR per pair: 2 machined spigots, 2 plates, wire pins — ASSUMED
BOLT_TRAY_EUR = (12.0, 30.0)         # EUR, 4 x M5 A4-70 + washers + locking — ASSUMED
FUSE_NOSE_EUR = (3.0, 8.0)           # EUR, string fuse + holder — ASSUMED
FILM_TRAY_EUR = (25.0, 70.0)         # EUR, tray heater film + NTC — ASSUMED
CIRC_EUR = (60.0, 150.0)             # EUR each, size-9 circular IP67 — ASSUMED
SMA_EUR = (8.0, 25.0)                # EUR each, SMA bulkhead — ASSUMED
XT_EUR = (2.0, 6.0)                  # EUR, XT60-class pair — ASSUMED
KEYED_EUR = (25.0, 60.0)             # EUR, 2-pin keyed lanyard connector — ASSUMED


def _per_kg(dwg):
    r = _PAR[dwg]
    return r["lo"] / r["kg"], r["hi"] / r["kg"]


def _scaled(dwg, kg):
    a, b = _per_kg(dwg)
    return a * kg, b * kg


def _mk(**k):
    d = dict(par=None, pn=None, basis="", bal=False, furn=False, qty=1, cls="NEW", lo=0.0, hi=0.0)
    d.update(k)
    d["kg0"] = d["kg"]
    return d


ROW_OF_PAR = {"26E-100": R_WING, "26E-200": R_POD, "26E-218": R_POD, "26E-300": R_TAIL, "26E-950": R_SHOE,
              "26E-220": R_MOUNT, "26E-221": R_MOUNT, "26E-222": R_MOUNT, "26E-223": R_MOUNT,
              "26E-801": R_AVION, "26E-803": R_SERVO, "26E-804": R_HARN, "26E-902": R_HEAT, "26E-905": R_HEAT}
for _d in ("501", "502", "503", "504", "511", "512", "513", "514", "515"):
    ROW_OF_PAR["26E-" + _d] = R_PACK
for _d in ("410", "411", "412", "414", "415", "416"):
    ROW_OF_PAR["26E-" + _d] = R_MOTOR
PN_OF_PAR = {"26E-501": "cell", "26E-502": "holder", "26E-503": "collector", "26E-504": "bms", "26E-512": "foam",
             "26E-513": "heater_film", "26E-514": "potting", "26E-515": "connector", "26E-410": "motor",
             "26E-411": "prop", "26E-415": "esc", "26E-803": "servo", "26E-801": "avionics", "26E-300": "boom",
             "26E-902": "pitot", "26E-804": "umbilical", "26E-191": "fastener", "26E-221": "Al_machined",
             "26E-222": "fastener", "26E-223": "captive", "26E-600": "rec_cloth", "26E-601": "rec_cord",
             "26E-602": "rec_web", "26E-603": "rec_web", "26E-606": "cutter"}
DELETED_BOM = {"26E-701": "cooled-MWIR / EO turret leaves with D1 (the EW fit replaces the payload)",
               "26E-702": "Starlink Mini, mount and DC/DC leave (no uplink on the LE)",
               "26E-903": "turret window heater leaves with the turret",
               "26E-904": "turret base heater film leaves with the turret"}


def build_bom():
    rows = []
    # ── the parent's rows that carry over (COMMON, or MODIFIED where an LE module re-derives them)
    rec_items = list(rec.REC["items"]) if rec is not None else []
    rec_rows = [r for r in PAR_BOM if r["grp"] == "recovery"]
    rec_le = {}
    if rec_items and len(rec_items) == len(rec_rows):
        for pr, (nm, kg) in zip(rec_rows, rec_items):
            rec_le[pr["dwg"]] = (nm, kg)
    ground_up = (env is not None and env.GROUND_POWER_W > env.GROUND_POWER_26E_W)
    for r in PAR_BOM:
        d = r["dwg"]
        if d in DELETED_BOM or d in ("26E-703", "26E-704", "26E-802"):
            continue
        cls, name, kg, lo, hi, why = "COMMON", r["name"], r["kg"], r["lo"], r["hi"], "unchanged"
        if d in rec_le:
            nm, kg_le = rec_le[d]
            if abs(kg_le - r["kg"]) > 1e-6:
                cls, name, kg = "MODIFIED", nm, kg_le
                lo, hi = r["lo"] * kg_le / r["kg"], r["hi"] * kg_le / r["kg"]
                why = f"rec re-sizes it at the LE mass: {r['kg']:.4f} -> {kg_le:.4f} kg; band scaled on mass (ASSUMED)"
        elif d == "26E-200":
            cls, why = "MODIFIED", ("turret aperture closed, panel land" + (f", keel bulkhead and frames {SHIFT_TXT} aft (loft)" if RESTATIONED else ""))
        elif d == "26E-804" and ground_up:
            cls, why = "MODIFIED", (f"umbilical rated for env's ground power {env.GROUND_POWER_W:.0f} W "
                                    f"(26E {env.GROUND_POWER_26E_W:.0f} W)")
        pnk = PN_OF_PAR.get(d)
        rows.append(_mk(id=d + ("-1" if cls == "MODIFIED" else ""), par=d, name=name, qty=r["qty"], kg=kg,
                        mat=r["mat"], src=r["src"], cls=cls, row=ROW_OF_PAR.get(d, R_REC if r["grp"] == "recovery" else None),
                        grp=r["grp"], lo=lo, hi=hi, pn=pnk, basis=why, bal=(d == "26E-200")))
    # ── the loom: the parent's less what leaves, plus what the swap adds (sys owns the whole)
    kg_loom = mfg26e.M_LOOM - sysm.HARNESS_REMOVED_KG
    lo, hi = _scaled("26E-802", kg_loom)
    rows.append(_mk(id="26E-802-1", par="26E-802", name="harness loom, 26E runs that stay (sys: less the turret, Starlink, "
                    "gimbal and mast runs it removes)", qty=1, kg=kg_loom, mat="M22759 wire, shielded pairs",
                    src="MAKE — sys", cls="MODIFIED", row=R_HARN, grp="avionics", lo=lo, hi=hi, pn="wire",
                    basis=f"26E loom {mfg26e.M_LOOM:.4f} kg less {sysm.HARNESS_REMOVED_KG:.4f} kg removed", bal=True))
    groups = (("26ELE-811", "nose bus: pack -> SDR tray raw feed, forward-module power link and BMS sense",
               ("pack ->", "forward module")),
              ("26ELE-812", "pylon cable sets L + R: 24 V feed + CAN + interlocks, 12 V receive feed, 3 coax per pylon",
               ("tray -> pylon",)),
              ("26ELE-813", "dorsal antenna cable set: 24 V + CAN + interlocks, coax", ("tray -> dorsal",)),
              ("26ELE-814", "core data links and inhibit: Jetson and flight controller to the SDR core, weight-on-shoe",
               ("Jetson", "flight controller", "catapult shoe")),
              ("26ELE-815", "C2 coax, SDR core -> belly element", ("C2 coax",)))
    used = set()
    for did, nm, keys in groups:
        sel = [a for a in sysm.HARNESS_ADDED if a["name"].startswith(keys)]
        used.update(a["name"] for a in sel)
        kg = sum(a["m"] for a in sel)
        lo, hi = _scaled("26E-802", kg)
        coax = all(a["kind"] != "power" for a in sel) and any("coax" in a["name"] for a in sel)
        rows.append(_mk(id=did, name=nm, qty=1, kg=kg, mat="M22759 wire / LMR-200 coax, sleeved", src="MAKE — sys",
                        row=R_COAX, grp="avionics", lo=lo, hi=hi, pn="coax" if coax else "wire", bal=(did == "26ELE-811"),
                        basis=f"{len(sel)} runs, {sum(a['L'] for a in sel):.1f} m (sys.HARNESS_ADDED)"))
    assert used == {a["name"] for a in sysm.HARNESS_ADDED}, "every added run is in exactly one cable set"
    n_circ = sum(1 for c in pay.CONNECTORS if c[1].startswith("circular"))
    n_sma = sum(c[3] for c in pay.CONNECTORS if c[1].startswith("SMA"))
    n_xt = sum(1 for c in pay.CONNECTORS if c[1].startswith("XT60"))
    n_key = sum(1 for c in pay.CONNECTORS if c[1].startswith("2-pin"))
    rows.append(_mk(id="26ELE-816", name=f"payload connectors, circular size 9 x{n_circ}, XT60-class x{n_xt}, keyed 2-pin x{n_key} "
                    "(mass is inside the runs above)", qty=n_circ + n_xt + n_key, kg=0.0, mat="IP67 circular", src="BUY",
                    row=R_COAX, grp="avionics",
                    lo=n_circ * CIRC_EUR[0] + n_xt * XT_EUR[0] + n_key * KEYED_EUR[0],
                    hi=n_circ * CIRC_EUR[1] + n_xt * XT_EUR[1] + n_key * KEYED_EUR[1], pn="circ",
                    basis="pay.CONNECTORS; prices ASSUMED"))
    rows.append(_mk(id="26ELE-817", name=f"SMA bulkhead jacks x{n_sma} (pylons 2 x 3, DOM 1; mass inside the coax runs)",
                    qty=n_sma, kg=0.0, mat="SMA 50 ohm IP67", src="BUY", row=R_COAX, grp="avionics",
                    lo=n_sma * SMA_EUR[0], hi=n_sma * SMA_EUR[1], pn="sma", basis="pay.CONNECTORS; prices ASSUMED"))
    # ── the closure panel (lam owns the panel; pay's and loft's claims are findings)
    k_pan = sum(v for k, v in lam.PANEL_ROWS if not k.startswith("8 captive"))
    lo, hi = _scaled("26E-200", k_pan)
    rows.append(_mk(id="26ELE-211", name="turret-well closure panel: sandwich disc, bonded ring frame, adhesive, paint",
                    qty=1, kg=k_pan, mat="T700 twill, PMI core, epoxy", src="MAKE — lam", row=R_PANEL, grp="airframe",
                    lo=lo, hi=hi, basis="lam.PANEL_ROWS; band at the parent's pod laminate EUR/kg", bal=True))
    k_fast = [v for k, v in lam.PANEL_ROWS if k.startswith("8 captive")][0]
    rows.append(_mk(id="26ELE-212", name="panel fasteners, 8 captive M4 quarter-turn", qty=8, kg=k_fast, mat="stainless",
                    src="BUY", row=R_PANEL, grp="airframe", lo=8 * FASTENER_QT_EUR[0], hi=8 * FASTENER_QT_EUR[1],
                    pn="captive", basis="lam.PANEL_ROWS; price ASSUMED"))
    # ── the tray structure (lam: hangers, pads, bulkhead doubler; install: floor, bolts, straps)
    el = lambda key: sum(v for k, v in TRAY_EL.items() if k.startswith(key))      # noqa: E731
    floor, bolts, straps = el("floor"), el("bolts"), el("straps")
    tray = (("26ELE-231", "tray hangers (2), 16 plies QI, bolted to the keel bulkhead", el("hangers"), "airframe", "lam"),
            ("26ELE-232", "bulkhead pad doublers (2) + adhesive + bond-flange widening",
             el("doubler pads") + el("adhesive") + el("bond-flange"), "airframe", "lam"),
            ("26ELE-233", "keel-bulkhead doubler, whole disc, PMI", el("keel-bulkhead"), "airframe", "lam"),
            ("26ELE-234", "tray floor, 2+2 twill on 5 mm PMI", floor, "airframe", "install"))
    for did, nm, kg, g, own in tray:
        lo, hi = _scaled("26E-200", kg)
        rows.append(_mk(id=did, name=nm, qty=1, kg=kg, mat="T700 twill, PMI core, epoxy", src=f"MAKE — {own}",
                        row=R_MOUNT, grp=g, lo=lo, hi=hi, basis=f"{own}; band at the parent's pod laminate EUR/kg",
                        bal=(did == "26ELE-234")))
    rows.append(_mk(id="26ELE-235", name="tray bolts, 4 x M5 A4-70", qty=4, kg=bolts, mat="A4-70", src="BUY — install",
                    row=R_MOUNT, grp="airframe", lo=BOLT_TRAY_EUR[0], hi=BOLT_TRAY_EUR[1], pn="fastener",
                    basis="install; price ASSUMED"))
    lo, hi = _scaled("26E-222", straps)
    rows.append(_mk(id="26ELE-236", name="tray straps + buckles (2)", qty=2, kg=straps, mat="nylon webbing + acetal",
                    src="BUY — install", row=R_MOUNT, grp="airframe", lo=lo, hi=hi, pn="fastener",
                    basis="install; the parent's strap part, band scaled on mass"))
    # ── the forward pack module (install owns it; mass scales it to the strings the statement fits)
    fwd_pn = ("cell", "holder", "collector", "bms", "Al_sheet", "foam", "heater_film", "potting", "fuse", "connector")
    fwd_par = ("26E-501", "26E-502", "26E-503", "26E-504", "26E-511", "26E-512", "26E-513", "26E-514", None, "26E-515")
    assert len(FWD_ROWS) == len(fwd_par)
    for i, ((nm, kg, basis), pk, pdwg) in enumerate(zip(FWD_ROWS, fwd_pn, fwd_par)):
        if pdwg == "26E-501":
            qn = CELLS_FWD
            lo, hi = (_PAR[pdwg]["lo"] / _PAR[pdwg]["qty"] * qn, _PAR[pdwg]["hi"] / _PAR[pdwg]["qty"] * qn)
            src = "BUY — quote-only"
            # install's label carries its own count (P_NOSE strings); the BOM names the cells it buys
            nm = f"cells, {qn} x 21700 ({DP_FWD} strings x {loft.N_CELL_STRING}S)"
        elif pdwg == "26E-504":
            qn = 1
            lo, hi = _scaled(pdwg, kg)
            src = "BUY"
        elif pdwg is None:
            qn = 1
            lo, hi = FUSE_NOSE_EUR
            src = "BUY"
        else:
            qn = 1
            lo, hi = _scaled(pdwg, kg)
            src = "MAKE" if pdwg == "26E-511" else "BUY"
        rows.append(_mk(id=f"26ELE-{551 + i}", name=f"forward module: {nm}", qty=qn, kg=kg, mat="", src=src, row=R_FWD,
                        grp="pack", lo=lo, hi=hi, pn=pk, basis=f"install: {basis}; band scaled from {pdwg or 'ASSUMED'}",
                        bal=(i == 0)))
    # ── the SDR tray: the core's internals are furnished, the box around them is the shop's
    for did, nm, kg in (("26ELE-751", "SDR core: SoM + carrier (interface: 24/12/5 V, CAN, Ethernet, 4 x M3 on the tray floor)",
                         pay.M_SOM_CARRIER),
                        ("26ELE-752", "SDR core: C2 chain (SMA in, SMA out)", pay.M_C2_CHAIN),
                        ("26ELE-753", "SDR core: power conditioning 43 V -> 24/12/5 V (36-50 V in, 3 fused feeds)", pay.M_CONVERTERS)):
        rows.append(_mk(id=did, name=nm, qty=1, kg=kg, mat="electronics", src="INTEGRATOR-FURNISHED", row=R_SDR,
                        grp="payload", pn="FURN", furn=True, basis="pay: mass and interface only; no price"))
    for did, nm, kg, eur, pk, src in (("26ELE-754", "SDR tray enclosure, 2 mm Al box + lid, EMI gasket, box fasteners (pay's plate is rejected: the tray floor carries the core)", pay.M_ENCLOSURE + pay.FASTENERS_BOX_KG, ENCL_EUR, "Al_sheet", "MAKE — pay"),
                                      ("26ELE-756", "SDR heat sink, milled fins (install's, replaces pay's class sink)", install.M_SDR_SINK, SINK_EUR, "Al_machined", "MAKE — install"),
                                      ("26ELE-757", "SDR ram-air duct, printed", install.M_SDR_DUCT, DUCT_EUR, "holder", "MAKE — install")):
        rows.append(_mk(id=did, name=nm, qty=1, kg=kg, mat="6061 / PA12", src=src, row=R_SDR, grp="payload",
                        lo=eur[0], hi=eur[1], pn=pk, basis="prices ASSUMED", bal=(did == "26ELE-754")))
    rows.append(_mk(id="26ELE-758", name="SDR core: RX protection, GNSS and C2 filters + limiters (SMA in, SMA out)", qty=1,
                    kg=pay.M_RX_PROTECTION, mat="electronics", src="INTEGRATOR-FURNISHED", row=R_SDR, grp="payload",
                    pn="FURN", furn=True, basis="pay: mass and interface only; no price (in no pay row; mass composes it)"))
    # ── the gimbal and DOM LRUs (furnished) and the shop's adapters and pads
    rows.append(_mk(id="26E-703-1", par="26E-703", name="mast-gimbal LRU (2), three mast LRUs each: furnished", qty=2,
                    kg=2 * pay.M_GIMBAL_LRU, mat="integrator LRU", src="INTEGRATOR-FURNISHED", cls="MODIFIED", row=R_GIMBAL,
                    grp="payload", pn="FURN", furn=True,
                    basis="interface: 4 x M5 on a 60 mm square pad via the fuse adapter; mass pay.M_GIMBAL_LRU each"))
    _stab_lo, _stab_hi = (STAB_COST["material"] if STAB_COST else (0.0, 0.0))
    rows.append(_mk(id="26ELE-761", name="pylon fuse adapters (2): spigot, socket, plate, breakaway pin"
                    + (f"; plate laid {N_PLATE_FLOWN}-ply (stab)" if stab is not None and N_PLATE_FLOWN != lam.N_ADAPTER else ""), qty=2,
                    kg=lam.M_FUSE_PAIR + DM_STAB, mat="6061-T6 + T700 plate", src="MAKE — lam, stab", row=R_GIMBAL, grp="payload",
                    lo=ADAPTER_EUR[0] + _stab_lo, hi=ADAPTER_EUR[1] + _stab_hi, pn="pin",
                    basis="lam.PYLON_FUSE; price ASSUMED" + ("; + stab's added plies (parent's ply-material functions)" if stab is not None else ""),
                    bal=True))
    # ── the fleet identification set (idn): bought parts, priced in USD at this file's rate
    if idn is not None:
        for _id, _nm, _qty, _kg, _ulo, _uhi, _why in idn.BOM_ROWS:
            rows.append(_mk(id=_id, name=_nm, qty=_qty, kg=_kg, mat="electronics", src="BUY", row=R_AVION, grp="avionics",
                            lo=usd_to_eur(_ulo), hi=usd_to_eur(_uhi), basis=f"idn: {_why}; USD / {EURUSD_ECB:.4f}"))
    # ── the Silvus mesh node (msh): bought parts, priced in USD at this file's rate
    if msh is not None:
        for _id, _nm, _qty, _kg, _ulo, _uhi, _why in msh.BOM_ROWS:
            rows.append(_mk(id=_id, name=_nm, qty=_qty, kg=_kg, mat="electronics", src="BUY", row=R_AVION, grp="avionics",
                            lo=usd_to_eur(_ulo), hi=usd_to_eur(_uhi), basis=f"msh: {_why}; USD / {EURUSD_ECB:.4f}"))
    rows.append(_mk(id="26E-704-1", par="26E-704", name="dorsal-mast DOM LRU: furnished", qty=1, kg=pay.M_DOM_LRU,
                    mat="integrator LRU", src="INTEGRATOR-FURNISHED", cls="MODIFIED", row=R_DOME, grp="payload", pn="FURN",
                    furn=True, basis="interface: 4 x M4 through the doubler; mass pay.M_DOM_LRU"))
    lo, hi = _scaled("26E-200", lam.M_DOM_DBL)
    rows.append(_mk(id="26ELE-771", name="DOM doubler pads (4 plies, bonded under the pod crown)", qty=1, kg=lam.M_DOM_DBL,
                    mat="T700 twill, epoxy", src="MAKE — lam", row=R_DOME, grp="payload", lo=lo, hi=hi,
                    basis="lam.DOM_DOUBLER; band at the parent's pod laminate EUR/kg", bal=True))
    # ── heaters: the tray's film joins the parent's pitot and controller
    k_film = env.M_HEATER_ROW_LE - _PAR["26E-902"]["kg"] - _PAR["26E-905"]["kg"]
    rows.append(_mk(id="26ELE-911", name="SDR tray heater film + NTC (env)", qty=1, kg=k_film, mat="polyimide film",
                    src="BUY — env", row=R_HEAT, grp="env kit", lo=FILM_TRAY_EUR[0], hi=FILM_TRAY_EUR[1], pn="heater_film",
                    basis="env.M_HEATER_ROW_LE less the pitot and the controller; price ASSUMED"))
    _rebase_fx(rows)
    for r in rows:
        r["mid"] = 0.5 * (r["lo"] + r["hi"])
    return rows


def _rebase_fx(rows):
    """Cells and motor: EUR = USD source / EURUSD_ECB (times the parent's own factors); parent band kept."""
    for r in rows:
        if r["pn"] not in FX_REBASED_PN:
            continue
        r["lo_par"], r["hi_par"] = r["lo"], r["hi"]
        if r["pn"] == "cell":       # the parent prices qty x (1 + spares) cells; the forward module scales per cell
            k = r["qty"] * (1 + mfg26e.SPARES_FRAC)
            r["lo"], r["hi"] = k * CELL_EUR_ECB[0], k * CELL_EUR_ECB[1]
        else:
            r["lo"], r["hi"] = r["qty"] * MOTOR_EUR_ECB[0], r["qty"] * MOTOR_EUR_ECB[1]
        r["basis"] += (f"; FX re-based: USD source / {EURUSD_ECB:.4f} (parent EUR {r['lo_par']:,.0f}-{r['hi_par']:,.0f} "
                       f"at {EUR_USD_PARENT:.4f})")


BOM = build_bom()
FX_ROWS = [r for r in BOM if "lo_par" in r]
FX_PACK = (sum(r["lo_par"] for r in FX_ROWS if r["pn"] == "cell"), sum(r["hi_par"] for r in FX_ROWS if r["pn"] == "cell"),
           sum(r["lo"] for r in FX_ROWS if r["pn"] == "cell"), sum(r["hi"] for r in FX_ROWS if r["pn"] == "cell"))
FX_MOTOR = (sum(r["lo_par"] for r in FX_ROWS if r["pn"] == "motor"), sum(r["hi_par"] for r in FX_ROWS if r["pn"] == "motor"),
            sum(r["lo"] for r in FX_ROWS if r["pn"] == "motor"), sum(r["hi"] for r in FX_ROWS if r["pn"] == "motor"))
FX_DELTA = (sum(r["lo"] - r["lo_par"] for r in FX_ROWS), sum(r["hi"] - r["hi_par"] for r in FX_ROWS))  # bought, first unit


# ───────────────────────────────────────────────────────────────── 4. wired to the composed statement
# `mass` composes the aircraft row by row (the 26E's own pattern, fischer26e_mass.compose). When it
# exists its rows are the statement and any residual against the owners' figures is put on the
# row's balancing part and printed; when it does not, the statement is layer 1's rows with the
# wave-1 owners substituted — which is exactly the sum of the BOM's kg0 — and that is said loudly.
def statement_rows():
    by = {}
    for r in BOM:
        if r["row"] is not None:
            by[r["row"]] = by.get(r["row"], 0.0) + r["kg0"]
    return {n: by.get(n, 0.0) for n, *_ in pd.MASS_ITEMS}


ROWS_OWNERS = statement_rows()
if FALLBACK:
    ROWS_COMPOSED, STATEMENT_SOURCE = dict(ROWS_OWNERS), "FALLBACK: layer-1 rows with the wave-1 owners' figures substituted"
else:
    ROWS_COMPOSED, STATEMENT_SOURCE = {n: MASS_ROWS_MASS.get(n, ROWS_OWNERS[n]) for n in ROWS_OWNERS}, "fischer26ele_mass.COMPOSED"
WIRE_TOL_KG = 1e-6
WIRE_RESIDUAL = {}
for _n, _kg in ROWS_COMPOSED.items():
    _res = _kg - ROWS_OWNERS[_n]
    WIRE_RESIDUAL[_n] = _res
    if abs(_res) > 1e-12:
        _bal = [r for r in BOM if r["row"] == _n and r["bal"]]
        if not _bal:
            _bal = [r for r in BOM if r["row"] == _n and r["kg0"] > 0 and not r["furn"]] or [r for r in BOM if r["row"] == _n]
        if _bal:
            _bal[0]["kg"] += _res
            _bal[0]["basis"] += f"; wired to the statement: {_res:+.4f} kg"
        else:
            BOM.append(dict(_mk(id="26ELE-RES", name=f"composition residual on '{_n}'", qty=1, kg=_res, row=_n, grp="airframe",
                                src="ALLOCATION", basis=STATEMENT_SOURCE), mid=0.0))
BOM_MASS = sum(r["kg"] for r in BOM)
MTOW_COMPOSED = sum(ROWS_COMPOSED.values())
BOM_MAKE_MASS = sum(r["kg"] for r in BOM if not r["furn"])
BOM_FURNISHED_MASS = sum(r["kg"] for r in BOM if r["furn"])
MASS_DELTAS = [(n, ROWS_L1[n], ROWS_COMPOSED[n], ROWS_COMPOSED[n] - ROWS_L1[n], BASIS_L1.get(n, ""))
               for n, *_ in pd.MASS_ITEMS]
M_PACK_MAIN = sum(r["kg"] for r in BOM if r["par"] and r["par"].startswith("26E-5") and r["row"] == R_PACK)
M_FWD_MODULE = sum(r["kg"] for r in BOM if r["row"] == R_FWD)
M_AIRFRAME_LE = BOM_MASS


# ───────────────────────────────────────────────────────────────── 5. every parent drawing, once
PAR_TREE = mfg26e.drawing_tree()
MOD_TREE = {
    "26E-000": "GA re-issued: turret well closed, forward module and SDR tray in the nose (loft layout at the statement's strings)",
    "26E-200": ("pod installation: well closed by the panel" + (f"; keel bulkhead and main pack {SHIFT_TXT} aft (loft)" if RESTATIONED
                                                              else "; keel bulkhead and main pack stay at the 26E stations")),
    "26E-211": "pod shell halves: turret aperture closed, panel land cut; the belly mould's insert is replaced",
    "26E-213": (f"gimbal/pack bulkhead re-stationed {SHIFT_TXT} aft + " if RESTATIONED else "gimbal/pack bulkhead, same station, + ")
               + "whole-disc doubler for the tray hangers (lam TRAY_DOUBLER)",
    "26E-500": f"battery pack: main 12S18P module unchanged, a 12S{DP_FWD}P forward module (26ELE-550) joins it",
    "26E-700": "payload installation replaced: EW SDR tray, mast-gimbal pylons, DOM",
    "26E-703": "mast gimbals: the EW LRUs, integrator-furnished, on lam's fuse adapters",
    "26E-704": "dorsal mast: the DOM LRU, integrator-furnished, on lam's doubler",
    "26E-800": "avionics and harness: the loom loses 17.8 m and gains 35.0 m (sys)",
    "26E-802": "harness loom re-issued by sys",
    "26E-900": "environmental kit: turret heaters leave, the SDR tray film joins (env)",
    "26E-010": "GD&T drawing: turret ring callouts struck; panel, pylon, tray, DOM and module callouts added",
    "26E-020": "acceptance test procedure: turret and Starlink lines struck, PAY- / FM- / LE- lines added",
}
DEL_TREE = {"26E-701": DELETED_BOM["26E-701"], "26E-702": DELETED_BOM["26E-702"],
            "26E-903": DELETED_BOM["26E-903"], "26E-904": DELETED_BOM["26E-904"]}
_bom_cls = {r["par"]: r["cls"] for r in BOM if r["par"]}
for _r in BOM:                                            # rows that rec / env / ops made MODIFIED
    if _r["par"] and _r["cls"] == "MODIFIED":
        MOD_TREE.setdefault(_r["par"], _r["basis"])
if any(c == "MODIFIED" for d, c in _bom_cls.items() if d.startswith("26E-6")):
    MOD_TREE.setdefault("26E-600", "recovery system re-sized by rec at the LE mass, no proud ball (airbag 0.43 m high)")
# the pod ring frames, shells and bulkhead are Part objects (laminated): their kg come from the parent's list
PAR_PART_KG = {p.dwg: p.mass for p in mfg26e.PARTS}
PAR_ROW_KG = {r["dwg"]: r["kg"] for r in PAR_BOM}


def classify_tree():
    out = []
    for dwg, name, level, parent in PAR_TREE:
        if dwg in DEL_TREE:
            cls, why, le = "DELETED", DEL_TREE[dwg], None
        elif dwg in MOD_TREE:
            cls, why, le = "MODIFIED", MOD_TREE[dwg], dwg + "-1"
        else:
            cls, why, le = "COMMON", "unchanged: same part, same number", dwg
        kg = PAR_PART_KG.get(dwg, PAR_ROW_KG.get(dwg))
        out.append(dict(dwg=dwg, name=name, level=level, parent=parent, cls=cls, le=le, why=why, kg=kg))
    return out


CLASSIFIED = classify_tree()
if RESTATIONED:
    MOD_TREE["26E-212"] = f"ring frames re-stationed with the {SHIFT_TXT} shift (loft FRAMES_LE)"
for _d in list(MOD_TREE) + list(DEL_TREE):
    assert _d in {c["dwg"] for c in CLASSIFIED}, f"{_d} is not a parent drawing"
N_PARENT_DWG = len(PAR_TREE)
COUNT = {k: sum(1 for c in CLASSIFIED if c["cls"] == k) for k in ("COMMON", "MODIFIED", "DELETED")}
COUNT_PARTS = {k: sum(1 for c in CLASSIFIED if c["cls"] == k and c["level"] == 2) for k in ("COMMON", "MODIFIED", "DELETED")}
COMMON_PARTS = [c for c in CLASSIFIED if c["cls"] == "COMMON" and c["level"] == 2]

# the new drawings, numbered 26ELE-nnn, attached to the LE assembly they belong to
NEW_ASSEMBLIES = [("26ELE-550", f"forward pack module, 12S{DP_FWD}P ({CELLS_FWD} cells), in the former turret well", "26E-000-1"),
                  ("26ELE-750", "EW SDR tray assembly (enclosure, sink, duct, floor, furnished core)", "26E-700-1")]
NEW_PARENT = {"211": "26E-200-1", "212": "26E-200-1", "231": "26E-200-1", "232": "26E-200-1", "233": "26E-200-1",
              "234": "26E-200-1", "235": "26E-200-1", "236": "26E-200-1", "761": "26E-700-1", "771": "26E-700-1",
              "911": "26E-900-1"}
for _i in range(551, 561):
    NEW_PARENT[str(_i)] = "26ELE-550"
for _i in (751, 752, 753, 754, 756, 757, 758):
    NEW_PARENT[str(_i)] = "26ELE-750"
for _i in tuple(range(811, 818)) + tuple(range(781, 790)):      # 781-786: idn's identification set, 787-789: msh's mesh node, on the avionics assembly
    NEW_PARENT[str(_i)] = "26E-800-1"
NEW_DWG = [dict(dwg=d, name=n, level=1, parent=p, cls="NEW", le=d, why="no parent: new for the LE", kg=None)
           for d, n, p in NEW_ASSEMBLIES]
for _r in BOM:
    if _r["cls"] == "NEW" and _r["id"].startswith("26ELE-") and _r["id"] != "26ELE-RES":
        NEW_DWG.append(dict(dwg=_r["id"], name=_r["name"], level=2, parent=NEW_PARENT[_r["id"][6:]], cls="NEW",
                            le=_r["id"], why=_r["basis"], kg=_r["kg"]))
DELTA_TREE = [c for c in CLASSIFIED if c["cls"] != "COMMON"] + NEW_DWG
COUNT["NEW"] = len(NEW_DWG)
COUNT_PARTS["NEW"] = sum(1 for d in NEW_DWG if d["level"] == 2)
N_LE_DWG = COUNT["COMMON"] + COUNT["MODIFIED"] + COUNT["NEW"]
N_LE_PARTS = COUNT_PARTS["COMMON"] + COUNT_PARTS["MODIFIED"] + COUNT_PARTS["NEW"]
FRAC_COUNT_ALL = COUNT["COMMON"] / N_LE_DWG
FRAC_COUNT_PARTS = COUNT_PARTS["COMMON"] / N_LE_PARTS
MASS_BY_CLASS = {k: sum(r["kg"] for r in BOM if r["cls"] == k) for k in ("COMMON", "MODIFIED", "NEW")}
FRAC_MASS = MASS_BY_CLASS["COMMON"] / BOM_MASS
FRAC_MASS_COMMON_MODIFIED = (MASS_BY_CLASS["COMMON"] + MASS_BY_CLASS["MODIFIED"]) / BOM_MASS


# ───────────────────────────────────────────────────────────────── 6. tooling: reused, modified, deleted, new
TOOL_MOD_FRAC = (0.10, 0.25)        # a modified tool costs this fraction of the tool — ASSUMED
TOOL_LABOUR_SHARE = 0.60            # share of a new tool's cost that is shop labour (hours to make) — ASSUMED
TOOL_MIN_EUR = (400.0, 1000.0)      # floor for the smallest tool: a plug and a frame still cost this — ASSUMED
TOOLING_PAR = mfg26e.tooling_rows()                      # (group, name, qty, kg, lo, hi)
TOOL_MODIFIED = {"pod half moulds": "the turret-well insert is removed and the panel land cut into the mould "
                                    "(loft PANEL, lam PANEL)" + (f"; the keel-bulkhead rebate moves {SHIFT_TXT}" if RESTATIONED else ""),
                 "pod / carry-through assembly jig": ("locating blocks for the keel bulkhead, frames and main pack move "
                                                      f"{SHIFT_TXT} aft (loft)" if RESTATIONED else
                                                      "a locating block for the tray's keel-bulkhead doubler is added")}
TOOL_DELETED = {"drill jigs: catapult shoe, turret ring, motor bulkhead": (1, "the turret-ring drill jig is struck (1 of 3)")}


def _face_cost(area):
    lo = area * (mfg26e.PLUG_EUR_M2[0] + mfg26e.MOULD_EUR_M2[0])
    hi = area * (mfg26e.PLUG_EUR_M2[1] + mfg26e.MOULD_EUR_M2[1])
    return max(lo, TOOL_MIN_EUR[0]), max(hi, TOOL_MIN_EUR[1])


def _box_surface(box):
    a, b, c = box
    return 2.0 * (a * b + a * c + b * c)


def new_tools():
    """(group, name, qty, kg each, lo, hi, why): every figure ASSUMED except the face areas, which are
    geometry (lam / loft) at the parent's mould rates (mfg26e.MOULD_FACE_FACTOR, MOULD_KG_M2, EUR/m^2)."""
    out = []
    a_panel = lam.PANEL_AREA * mfg26e.MOULD_FACE_FACTOR
    lo, hi = _face_cost(a_panel)
    out.append(("mould", f"closure-panel mould, {a_panel:.3f} m^2 face (disc + ring-frame land)", 1, a_panel * mfg26e.MOULD_KG_M2,
                lo, hi, "R-LE-PANEL: the OML-referenced face sets the flushness"))
    a_box = _box_surface(BOX_FWD) * mfg26e.MOULD_FACE_FACTOR
    lo, hi = _face_cost(a_box)
    out.append(("mould", f"forward-module enclosure box mould (male), {a_box:.3f} m^2", 1, a_box * mfg26e.MOULD_KG_M2,
                lo, hi, "loft NOSE_MODULE_BOX; the main pack's box mould is the wrong size"))
    for grp, nm, kg, lo, hi, why in (
            ("tool/jig", "closure-panel bond jig: panel held flush to the OML at 4 points, dial-gauged", 4.0, 600.0, 1500.0,
             "the belly mould's turret-well insert (parent) is replaced by this jig"),
            ("tool/jig", "tray jig: hangers and pad doublers bonded and drilled to the keel bulkhead's hole pattern", 6.0,
             800.0, 2200.0, "R-LE-TRAY: position against the bulkhead sets the tray CG"),
            ("tool/jig", f"forward-module fixture: {DP_FWD} x {loft.N_CELL_STRING} cell holder stack, weld support, potting dam", 8.0, 1500.0, 4000.0,
             "install NOSE_MODULE_ROWS; the main pack's tools are 12S18P"),
            ("test rig", "pylon fuse calibration rig: pull rig, 100 N load cell, pin gauging, 10 pins per lot", 15.0, 1200.0,
             3500.0, "R-SD-LE-3: release band sd.FUSE_LO..FUSE_HI"),
            ("test rig", "GNSS-port isolation test fixture: shielded fixture, stated test source through an attenuator, "
             "port adapters", 12.0, 2500.0, 7000.0,
             "R-pay-LE-5: the airframe side of the port isolation test (levels by ledger key)"),
            ("tool/jig", "pylon pad angle gauge: ground plate, gauge blocks, inclinometer to 0.05 deg", 5.0, 300.0, 800.0,
             "R-LE-PAD: the slew axis against the wing reference"),
            ("tool/jig", "DOM pad bonding template: 4 doubler pads located to the pod crown", 1.0, 150.0, 400.0,
             "lam DOM_DOUBLER")):
        out.append((grp, nm, 1, kg, lo, hi, why))
    return out


def tooling_reuse():
    rows = []
    for g, nm, q, kg, lo, hi in TOOLING_PAR:
        key = next((k for k in TOOL_MODIFIED if nm.startswith(k)), None)
        dkey = next((k for k in TOOL_DELETED if nm.startswith(k)), None)
        if key:
            rows.append(dict(group=g, name=nm, qty=q, kg=kg, lo=lo, hi=hi, cls="MODIFIED", why=TOOL_MODIFIED[key],
                             nre_lo=lo * TOOL_MOD_FRAC[0], nre_hi=hi * TOOL_MOD_FRAC[1]))
        elif dkey:
            n_del, why = TOOL_DELETED[dkey]
            keep = (q - n_del) / q
            rows.append(dict(group=g, name=nm.replace("turret ring, ", ""), qty=q - n_del, kg=kg * keep, lo=lo * keep, hi=hi * keep,
                             cls="REUSED", why="2 of 3 reused as they are", nre_lo=0.0, nre_hi=0.0))
            rows.append(dict(group=g, name="drill jig, turret ring", qty=n_del, kg=kg * (1 - keep), lo=lo * (1 - keep),
                             hi=hi * (1 - keep), cls="DELETED", why=why, nre_lo=0.0, nre_hi=0.0))
        else:
            rows.append(dict(group=g, name=nm, qty=q, kg=kg, lo=lo, hi=hi, cls="REUSED", why="as is", nre_lo=0.0, nre_hi=0.0))
    for g, nm, q, kg, lo, hi, why in new_tools():
        rows.append(dict(group=g, name=nm, qty=q, kg=q * kg, lo=q * lo, hi=q * hi, cls="NEW", why=why, nre_lo=q * lo, nre_hi=q * hi))
    for r in rows:
        r["h_make"] = (0.5 * (r["nre_lo"] + r["nre_hi"]) * TOOL_LABOUR_SHARE / (0.5 * sum(LABOUR_EUR_H))) if r["cls"] in ("NEW", "MODIFIED") else 0.0
    return rows


TOOLING_REUSE = tooling_reuse()
TOOL_SUM = {k: (sum(r["lo"] for r in TOOLING_REUSE if r["cls"] == k), sum(r["hi"] for r in TOOLING_REUSE if r["cls"] == k))
            for k in ("REUSED", "MODIFIED", "DELETED", "NEW")}
TOOL_NRE = (sum(r["nre_lo"] for r in TOOLING_REUSE), sum(r["nre_hi"] for r in TOOLING_REUSE))   # derivative NRE: tools the shop must still make
# TOOL_NRE is the NEW tools plus the rework of the MODIFIED ones (TOOL_MOD_FRAC of each); published split so no text calls it new tools only
TOOL_NRE_NEW = (sum(r["nre_lo"] for r in TOOLING_REUSE if r["cls"] == "NEW"), sum(r["nre_hi"] for r in TOOLING_REUSE if r["cls"] == "NEW"))
TOOL_NRE_MOD = (sum(r["nre_lo"] for r in TOOLING_REUSE if r["cls"] == "MODIFIED"),
                sum(r["nre_hi"] for r in TOOLING_REUSE if r["cls"] == "MODIFIED"))
N_MOD_TOOLS = sum(r["qty"] for r in TOOLING_REUSE if r["cls"] == "MODIFIED")
assert abs(TOOL_NRE_NEW[0] + TOOL_NRE_MOD[0] - TOOL_NRE[0]) < 1e-6 and abs(TOOL_NRE_NEW[1] + TOOL_NRE_MOD[1] - TOOL_NRE[1]) < 1e-6
TOOL_NRE_TXT = (f"EUR {TOOL_NRE[0]:,.0f}-{TOOL_NRE[1]:,.0f}: the new tools EUR {TOOL_NRE_NEW[0]:,.0f}-{TOOL_NRE_NEW[1]:,.0f} plus "
                f"rework of the modified tools EUR {TOOL_NRE_MOD[0]:,.0f}-{TOOL_NRE_MOD[1]:,.0f}")
TOOL_SCRATCH = (TOOL_SUM["REUSED"][0] + TOOL_SUM["MODIFIED"][0] + TOOL_SUM["NEW"][0],
                TOOL_SUM["REUSED"][1] + TOOL_SUM["MODIFIED"][1] + TOOL_SUM["NEW"][1])        # a shop starting from nothing
H_TOOL_MAKE = sum(r["h_make"] for r in TOOLING_REUSE)
N_NEW_TOOLS = sum(r["qty"] for r in TOOLING_REUSE if r["cls"] == "NEW")


# ───────────────────────────────────────────────────────────────── 7. operations and hours
# New laminated parts as Part objects through mfg26e.part_hours — the parent's rates, the parent's rules.
_P116 = next(p for p in mfg26e.PARTS if p.dwg == "26E-116")
K_SOLID = _P116.ply_m2 / _P116.mass          # m^2 of ply per kg of solid laminate, from the parent's pads
_D_PANEL = math.sqrt(4.0 * lam.PANEL_AREA / math.pi)
_N_RING = max(1, round(pay.FRAME_RING_T_M / mfg26e.T_PLY))
_A_BOX = _box_surface(BOX_FWD)
_A_BULK = next(p for p in mfg26e.PARTS if p.dwg == "26E-213").bag_m2
_K = lambda dwg: next(r["kg"] for r in BOM if r["id"] == dwg)       # noqa: E731


def new_parts():
    Pt = mfg26e.Part
    return [
        Pt("26ELE-211", "closure panel: disc + ring frame", "closure-panel mould",
           2 * lam.PANEL["nf"] * lam.PANEL_AREA + _N_RING * pay.FRAME_RING_W_M * math.pi * _D_PANEL,
           lam.PANEL_AREA * lam.PANEL["tc"] * MM, lam.PANEL_AREA * mfg26e.MOULD_FACE_FACTOR, _K("26ELE-211"),
           note="lam PANEL: QI faces on PMI, ring frame bonded"),
        Pt("26ELE-231", "tray hangers (2)", "layup table", _K("26ELE-231") * K_SOLID, 0.0, 0.04, _K("26ELE-231"),
           note="16 plies QI each, cut to plate + leg"),
        Pt("26ELE-232", "bulkhead pad doublers (2)", "layup table", (_K("26ELE-232")) * K_SOLID, 0.0, 0.02,
           _K("26ELE-232"), note="4 plies QI each"),
        Pt("26ELE-233", "keel-bulkhead doubler (PMI disc)", "layup table", 0.0, _A_BULK * lam.DT_BULK_DBL * MM, _A_BULK,
           _K("26ELE-233"), note="bare PMI, whole disc"),
        Pt("26ELE-234", "tray floor", "layup table", 2 * 2 * 0.12 * 0.18, 0.12 * 0.18 * 5.0, 0.12 * 0.18, _K("26ELE-234"),
           note="2+2 twill on 5 mm PMI, on loft's TRAY_BOX footprint"),
        Pt("26ELE-555", "forward-module enclosure, 2-ply carbon", "forward-module box mould", 2 * _A_BOX, 0.0, _A_BOX,
           _K("26ELE-555") if any(r["id"] == "26ELE-555" for r in BOM) else 0.0, note="loft NOSE_MODULE_BOX"),
        Pt("26ELE-761", "pylon adapter plates (2)", "layup table",
           2 * (N_PLATE_FLOWN or lam.N_ADAPTER) * lam.ADAPTER_SIDE ** 2
           + (2 * (N_PAD_FLOWN - stab.N_PAD_0) * stab.SIDE_PAD ** 2 if stab is not None else 0.0), 0.0, 0.02,
           2 * lam.M_PLATE + DM_STAB,
           note=(f"{N_PLATE_FLOWN} plies QI each (stab: stiffened from lam's {lam.N_ADAPTER})" if stab is not None
                 else "4 plies QI each (lam PYLON_FUSE)")),
        Pt("26ELE-771", "DOM doubler pads (4 plies)", "layup table", _K("26ELE-771") * K_SOLID, 0.0, 0.01, _K("26ELE-771"),
           note="lam DOM_DOUBLER"),
    ]


PARTS_NEW = new_parts()
HOURS_NEW_PART = {p.dwg: mfg26e.part_hours(p) for p in PARTS_NEW}
GROUP_OF_NEW_PART = {"26ELE-211": "airframe", "26ELE-231": "airframe", "26ELE-232": "airframe", "26ELE-233": "airframe",
                     "26ELE-234": "airframe", "26ELE-555": "pack", "26ELE-761": "payload", "26ELE-771": "payload"}
H_NEW_LAMINATING = sum(h["total"] for h in HOURS_NEW_PART.values())
WET_MIN_NEW = max(h["wet_min"] for h in HOURS_NEW_PART.values())
PARENT_PART_HOURS = {p.dwg: mfg26e.PART_HOURS[p.dwg] for p in mfg26e.PARTS}      # the common parts, parent's own
H_LAMINATE_PARENT = mfg26e.H_LAMINATE
H_LAMINATE_LE = H_LAMINATE_PARENT + H_NEW_LAMINATING

# assembly: the parent's rows, the payload set replaced, the harness re-measured, the new operations added
PANEL_FIT_H = 1.0           # h fit and torque 8 quarter-turn fasteners, check flushness — ASSUMED
TRAY_FIT_H = 2.0            # h bond hangers and pads in the jig, drill, bolt on — ASSUMED
SDR_BUILD_H = 6.0           # h build the tray: floor, box, sink, duct, furnished core, harness stubs, bench test — ASSUMED
PYLON_FIT_H = 1.5           # h per pylon: adapter on the pad, pin, LRU, cables, stow check — ASSUMED
DOM_FIT_H = 1.5             # h doubler and DOM LRU, gasket, cables — ASSUMED
FWD_FIXED_FRAC = 0.5        # share of the main pack's fixed (non-per-cell) line hours the forward module takes — ASSUMED
WORK_H_DAY = 8.0            # h per shop day — definition of the shift
CREW_ASSY = 2               # people on an assembly station — ASSUMED
PAINT_CURE_D = 1.0          # d between paint and release to integration — ASSUMED
WEEK_FACTOR = 7.0 / 5.0     # calendar days per shop day, five-day week — definition
L_PANEL_BOND = math.pi * _D_PANEL
L_PADS_BOND = 2 * 2 * (0.0695 + 0.1495)             # two pad doublers, perimeter — lam TRAY_DOUBLER pad_w, pad_h
L_HARNESS_LE = mfg26e.L_HARNESS - sum(r["L"] for r in sysm.HARNESS_REMOVED) + sysm.HARNESS_ADDED_L_M
H_HARNESS_LE = mfg26e.HARNESS_H_M * L_HARNESS_LE
ASSY_NEW = [("closure panel: bond the ring land, fit 8 quarter-turn fasteners",
             mfg26e.BOND_H_M * L_PANEL_BOND + PANEL_FIT_H, "airframe"),
            ("tray structure: hangers and pad doublers bonded and drilled in the tray jig, tray bolted on",
             mfg26e.BOND_H_M * L_PADS_BOND + TRAY_FIT_H, "airframe"),
            ("SDR tray build and bench test", SDR_BUILD_H, "payload"),
            ("pylon adapters and gimbal LRUs, 2 pylons", 2 * PYLON_FIT_H, "payload"),
            ("DOM doubler, DOM LRU", DOM_FIT_H, "payload")]
ASSY_LE = []
for _nm, _h in mfg26e.ASSY_ROWS:
    if _nm.startswith("payload"):
        continue                                          # replaced by the new payload operations
    if _nm.startswith("harness"):
        _nm, _h = f"harness, {L_HARNESS_LE:.1f} m of loom (parent {mfg26e.L_HARNESS:.1f} m)", H_HARNESS_LE
    ASSY_LE.append((_nm, _h, next(v for k, v in mfg26e.ASSY_GROUP.items() if _nm.startswith(k))))
ASSY_LE += ASSY_NEW
H_ASSY_LE = sum(h for _n, h, _g in ASSY_LE)

# pack line: all cells graded on the same 48-channel bank; per-cell steps scale, the fixed steps add the module's share
_PER_CELL = ("incoming", "capacity grading", "7-day rest", "cells into printed holders", "spot-weld")
assert N_CELLS_LE == mfg26e.N_CELLS + CELLS_FWD
K_CELL = N_CELLS_LE / mfg26e.N_CELLS


def pack_line_le():
    out = []
    for nm, h, el, why in mfg26e.PACK_LINE:
        if nm.startswith(_PER_CELL):
            if nm.startswith("capacity grading"):
                el = math.ceil(N_CELLS_LE * (1 + mfg26e.SPARES_FRAC) / mfg26e.N_GRADER_CH) * mfg26e.GRADE_CYCLE_H
            out.append((nm + f" [{N_CELLS_LE} cells]", h * K_CELL, el, why))
        elif nm.startswith("sort"):
            out.append((f"sort into 12 groups of {mfg26e.P_GROUP} (main) and 12 of {DP_FWD} (forward), capacity-matched", h * 1.5, el, why))
        else:
            out.append((nm, h, el, why))
            if nm.startswith("end-of-line"):
                out.append(("forward module: bridges, BMS slave, film, liner, potting, enclosure",
                            FWD_FIXED_FRAC * sum(r[1] for r in mfg26e.PACK_LINE if not r[0].startswith(_PER_CELL)
                                                 and not r[0].startswith(("sort", "end-of-line"))), None, "install NOSE_MODULE_ROWS"))
                out.append(("forward module end-of-line on the cycler (the same behind-the-screen rule)",
                            FWD_FIXED_FRAC * h, el, "ASSUMED: half the main pack's EOL labour, the same elapsed"))
    return out


PACK_LINE_LE = pack_line_le()
H_PACK_LINE_LE = sum(r[1] for r in PACK_LINE_LE)
H_PACK_ELAPSED_LE = sum((r[2] if r[2] is not None else r[1]) for r in PACK_LINE_LE)

# the hours by BOM group, first unit: the parent's, with exactly the operations above added or replaced
H_GROUP_LE = dict(mfg26e.H_GROUP)
for _d, _h in HOURS_NEW_PART.items():
    H_GROUP_LE[GROUP_OF_NEW_PART[_d]] += _h["total"]
H_GROUP_LE["airframe"] += sum(h for _n, h, g in ASSY_NEW if g == "airframe")
H_GROUP_LE["payload"] = sum(h for _n, h, g in ASSY_NEW if g == "payload") + sum(
    _h["total"] for _d, _h in HOURS_NEW_PART.items() if GROUP_OF_NEW_PART[_d] == "payload")
H_GROUP_LE["pack"] += H_PACK_LINE_LE - mfg26e.H_PACK_LINE        # the enclosure's layup was added in the loop above
H_GROUP_LE["avionics"] += H_HARNESS_LE - mfg26e.HARNESS_H_M * mfg26e.L_HARNESS
H_ID_SET = idn.INSTALL_H if idn is not None else 0.0
H_GROUP_LE["avionics"] += H_ID_SET                  # idn: three skin penetrations, bracket bonds, runs, provisioning
H_MESH_NODE = msh.INSTALL_H if msh is not None else 0.0
H_GROUP_LE["avionics"] += H_MESH_NODE               # msh: two skin penetrations, bracket bonds, node mount, four runs, provisioning


# ───────────────────────────────────────────────────────────────── 8. the sequence, the critical path
# One aircraft in an empty shop. Mould cycles and cures run on the 24 h clock (the parent's own
# convention, LOT_CALENDAR_DAYS), labour on shop days of WORK_H_DAY h with CREW_ASSY people.
def _lab(h, crew=CREW_ASSY):
    return h / (crew * WORK_H_DAY)


def _cure(h):
    return h / H_PER_DAY


def sequence(le=True):
    """[(id, name, days, [pred ids], kind)] for the 26E-LE (le=True) or the 26E (le=False)."""
    mo = mfg26e.MOULD_OCC
    small = [p for p in mfg26e.PARTS if p.dwg not in ("26E-111", "26E-211", "26E-311", "26E-312", "26E-511")]
    h_small = sum(mfg26e.PART_HOURS[p.dwg]["total"] for p in small)
    ops = [("M1", "wing shells, 4 moulds: layup, RT cure, post-cure, demould", mo[mfg26e.MOULDS[0][0]] / H_PER_DAY, [], "mould"),
           ("M2", "pod halves, 2 moulds", mo[mfg26e.MOULDS[1][0]] / H_PER_DAY, [], "mould"),
           ("M3", "h-tail shells, 2 moulds", mo[mfg26e.MOULDS[2][0]] / H_PER_DAY, [], "mould"),
           ("M4", "fins and rudders, 2 moulds x 2 pulls", mo[mfg26e.MOULDS[3][0]] / H_PER_DAY, [], "mould"),
           ("M5", "webs, ribs, pads, frames, bulkheads, keel, sockets on the layup table",
            _lab(h_small, mfg26e.CREW) + _cure(mfg26e.MOULD_CYCLE_H_FIXED), [], "mould"),
           ("B1", "booms: bought tubes received, sockets bonded", 2.0, [], "buy")]
    pack_el = (H_PACK_ELAPSED_LE if le else mfg26e.H_PACK_ELAPSED)
    ops.append(("P1", "pack line: grade, 7-day rest, sort, weld, assemble, end-of-line" + (" (main + forward)" if le else ""),
                pack_el / H_PER_DAY, [], "pack"))
    pre_pod = ["M2", "M5"]
    if le:
        h = HOURS_NEW_PART
        ops.append(("M6", "closure panel on its mould: layup, RT cure, post-cure",
                    (h["26ELE-211"]["lay"] + h["26ELE-211"]["core"] + h["26ELE-211"]["bag"] + h["26ELE-211"]["prep"]) / mfg26e.CREW / H_PER_DAY
                    + _cure(mfg26e.MOULD_CYCLE_H_FIXED), [], "mould"))
        h7 = sum(h[d]["total"] for d in ("26ELE-231", "26ELE-232", "26ELE-233", "26ELE-234", "26ELE-761", "26ELE-771"))
        ops.append(("M7", "hangers, pads, tray floor, pylon plates, DOM doubler on the layup table",
                    _lab(h7, mfg26e.CREW) + _cure(mfg26e.MOULD_CYCLE_H_FIXED), [], "mould"))
        h8 = h["26ELE-555"]
        ops.append(("M8", "forward-module enclosure on its box mould",
                    (h8["lay"] + h8["core"] + h8["bag"] + h8["prep"]) / mfg26e.CREW / H_PER_DAY + _cure(mfg26e.MOULD_CYCLE_H_FIXED), [], "mould"))
        pre_pod = ["M2", "M5", "M7"]
    assy = dict((n, h) for n, h in mfg26e.ASSY_ROWS)

    def a(prefix):
        return next(h for n, h in mfg26e.ASSY_ROWS if n.startswith(prefix))
    ops.append(("A1", "wing close-out: webs, ribs, pads, shells bonded; RT + bond post-cure",
                _lab(a("wing close-out")) + _cure(mfg26e.RT_CURE_H + mfg26e.POSTCURE_BOND_H), ["M1", "M5"], "assembly"))
    ops.append(("A2", "pod close-out: halves, frames, bulkheads, keel, carry-through bonded; cure",
                _lab(a("pod:") + (mfg26e.BOND_H_M * L_PADS_BOND + TRAY_FIT_H if le else 0.0)) + _cure(mfg26e.RT_CURE_H + mfg26e.POSTCURE_BOND_H),
                pre_pod, "assembly"))
    a_pred = ["A2"]
    if le:
        ops.append(("A3", "closure panel bonded in the well on its jig; RT cure", _lab(mfg26e.BOND_H_M * L_PANEL_BOND + PANEL_FIT_H)
                    + _cure(mfg26e.RT_CURE_H), ["A2", "M6"], "assembly"))
        a_pred = ["A2", "A3"]
    ops += [("A4", "root fittings drilled and reamed in the jig", _lab(a("root fittings")), ["A1", "A2"], "assembly"),
            ("A5", "tail group in the incidence jig; bond cure", _lab(a("tail group")) + _cure(mfg26e.RT_CURE_H + mfg26e.POSTCURE_BOND_H),
             ["M3", "M4", "M5", "B1"], "assembly"),
            ("A6", "wing-body fillet; ailerons; hatches", _lab(a("wing-body fillet") + a("ailerons") + a("hatches")), ["A4"], "assembly"),
            ("A7", "paint and cure", _lab(a("paint")) + PAINT_CURE_D, ["A4", "A5", "A6"] + a_pred, "assembly")]
    h_int = (a("avionics") + a("propulsion") + a("recovery") + a("heater") +
             (H_HARNESS_LE + sum(h for _n, h, g in ASSY_NEW if g == "payload") if le else a("harness") + a("payload")))
    ops.append(("I1", "integration: harness, avionics, " + ("SDR tray, pylons, DOM, " if le else "payload set, ") +
                "propulsion, recovery, heaters", _lab(h_int), ["A7"], "assembly"))
    ops.append(("I2", "pack(s) fitted, final assembly, rigging and control throws", _lab(a("final")), ["I1", "P1"], "assembly"))
    n_atp = len(ATP_LINES) if (le and "ATP_LINES" in globals()) else mfg26e.N_ATP
    ops.append(("T1", f"acceptance test, {n_atp} lines", _lab(n_atp * mfg26e.ATP_H_PER_LINE), ["I2"], "test"))
    return ops


def cpm(ops):
    """Early start/finish by forward pass, the critical set by the backward pass. Returns
    (rows, total days) with rows = (id, name, dur, es, ef, ls, slack, critical, kind)."""
    by = {o[0]: o for o in ops}
    es, ef = {}, {}
    order, seen = [], set()

    def visit(i):
        if i in seen:
            return
        seen.add(i)
        for p in by[i][3]:
            visit(p)
        order.append(i)
    for o in ops:
        visit(o[0])
    for i in order:
        es[i] = max((ef[p] for p in by[i][3]), default=0.0)
        ef[i] = es[i] + by[i][2]
    total = max(ef.values())
    lf = {i: total for i in order}
    for i in reversed(order):
        for p in by[i][3]:
            lf[p] = min(lf[p], lf[i] - by[i][2])
    rows = []
    for o in ops:
        i = o[0]
        slack = lf[i] - ef[i]
        rows.append((i, o[1], o[2], es[i], ef[i], lf[i] - o[2], slack, abs(slack) < 1e-9, o[4]))
    return rows, total


SEQ_LE = None      # built after the ATP (its length sets the test duration), section 14


# ───────────────────────────────────────────────────────────────── 9. GD&T and stack-ups
# The parent's callouts that still matter are carried as they stand (live, from mfg26e.GDT); the turret ring's two
# are struck. The new callouts are each an arithmetic stack that closes (selfcheck recomputes every one).
GDT_KEPT = [g for g in mfg26e.GDT if g[0] != "turret ring"]
GDT_STRUCK = [g for g in mfg26e.GDT if g[0] == "turret ring"]

PANEL_MOULD_TOL = 0.20e-3         # m, panel OML from its own mould face — ASSUMED
BOND_LINE_TOL = 0.15e-3           # m, adhesive line thickness on the panel land — ASSUMED
JIG_FLUSH_TOL = 0.10e-3           # m, panel located flush in the bond jig, dial-gauged — ASSUMED
PRELOAD_TOL = 0.05e-3             # m, OML step from fastener preload compliance — ASSUMED
PAD_JIG_DEG = 0.50                # deg, pylon pad bonded in the wing jig — ASSUMED
ADAPTER_PERP_DEG = 0.30           # deg, adapter plate perpendicularity to the spigot axis — ASSUMED
LRU_FLANGE_DEG = 0.50             # deg, the furnished LRU's mounting flange to its slew axis — ASSUMED (integrator's, not ours)
BULKHEAD_JIG_TOL = 0.5e-3         # m, keel-bulkhead station in the pod jig — ASSUMED
PAD_LOC_TOL = 0.5e-3              # m, pad doubler located on the bulkhead by the tray jig — ASSUMED
HANGER_HOLE_TOL = 0.15e-3         # m, hanger hole pattern — ASSUMED (waterjet + ream class)
PLATE_HOLE_TOL = 0.10e-3          # m, tray floor hole pattern for the SDR core — ASSUMED (CNC)
DOM_PLATE_FLAT = 0.10e-3          # m, DOM base plate flatness — ASSUMED (the furnished LRU's)
DOM_GASKET_TAKEUP = 0.5e-3        # m, the seal's usable compression — ASSUMED
WELL_EDGE_TOL = 0.30e-3           # m, the aperture's forward edge on the pod mould — ASSUMED
TRAY_BOX_TOL = 0.30e-3            # m, folded and welded 2 mm box, per overall dimension — ASSUMED
PAY_TRAY_CG_TOL = 10.0e-3         # m, CITED pay R-pay-LE-1 ("CG within 10 mm of x 0.200 m", by its requirement text)


def stack(rows, avail, avail_tol):
    """rows: (name, nominal m, +/- tol m, source). The gap is available less the nominals; worst case subtracts every
    tolerance, RSS their root-sum-square (the availability's own tolerance is one more contributor)."""
    nominal = sum(r[1] for r in rows)
    tols = [r[2] for r in rows] + [avail_tol]
    gap = avail - nominal
    return dict(rows=rows, nominal=nominal, avail=avail, avail_tol=avail_tol, gap=gap,
                worst=gap - sum(tols), rss=gap - math.sqrt(sum(t * t for t in tols)))


def _inner_halfwidth(x, z):
    a, b, zc, n = loft.POD.inner(x)
    r = 1.0 - (abs(z - zc) / b) ** n
    return a * max(r, 0.0) ** (1.0 / n)


_PAIR = PAIR
_MOD = _PAIR["mod"]                  # x0, x1, z0, z1, L, W, H (loft: the forward module's box)
_TRY = _PAIR["tray"]
_X_MOD_MID = 0.5 * (_MOD[0] + _MOD[1])
_Z_CORNER = min((_MOD[2], _MOD[3]), key=lambda z: _inner_halfwidth(_X_MOD_MID, z))


def stack_module_width():
    """Across the pod, at the module's tighter corner height, against loft's inner mould line."""
    w = _MOD[5]
    pt, ft = mfg26e.PLY_TOL_FRAC, mfg26e.FILM_T
    rows = [("module outer width W (loft NOSE_MODULE_BOX: cells, holders, foam, film, enclosure)", w, 0.0, "loft ADOPTED['pair']"),
            ("holder width", 0.0, mfg26e.HOLDER_TOL, "parent HOLDER_TOL"),
            ("insulation foam, 2 faces", 0.0, 2 * mfg26e.FOAM_TOL, "parent FOAM_TOL"),
            ("heater film, 2 faces", 0.0, 2 * pt * ft, "parent FILM_T, lam's ply band"),
            ("enclosure ply band, 2 faces", 0.0, 2 * pt * (mfg26e.ENCL_T - ft), "parent ENCL_T, lam's ply band")]
    avail = 2 * _inner_halfwidth(_X_MOD_MID, _Z_CORNER)
    return stack(rows, avail, 2 * (pt * mfg26e.WALL_T + mfg26e.MOULD_OML_TOL))


def stack_module_length():
    """Along x, from the well's forward edge to the keel bulkhead: front space, tray, module."""
    x_fwd = install.X_WELL_FWD
    rows = [("space ahead of the tray (harness, duct)", _TRY[0] - x_fwd, WELL_EDGE_TOL, "loft tray station less install X_WELL_FWD"),
            ("SDR tray box, length", _TRY[1] - _TRY[0], TRAY_BOX_TOL, "loft TRAY_BOX"),
            ("forward module, length L", _MOD[4], mfg26e.HOLDER_TOL + 2 * mfg26e.FOAM_TOL, "loft NOSE_MODULE_BOX, parent tolerances")]
    return stack(rows, X_KEEL_FWD - x_fwd, BULKHEAD_JIG_TOL)


def stack_panel_flush():
    """The OML step at the closure panel's lip; the allowance is lam's (W_FLUSH_ALLOW)."""
    rows = [("pod OML at the aperture lip (pod mould)", 0.0, mfg26e.MOULD_OML_TOL, "parent MOULD_OML_TOL"),
            ("panel OML (panel mould face)", 0.0, PANEL_MOULD_TOL, "ASSUMED"),
            ("adhesive line on the land", 0.0, BOND_LINE_TOL, "ASSUMED"),
            ("panel located flush in the bond jig", 0.0, JIG_FLUSH_TOL, "ASSUMED"),
            ("fastener preload compliance", 0.0, PRELOAD_TOL, "ASSUMED")]
    return stack(rows, lam.W_FLUSH_ALLOW, 0.0)


def stack_pad_angle():
    """Slew axis against the wing reference, deg: the shop's contributors against pay.STOW_TOL_DEG, with the
    furnished LRU's flange taken out of the budget first."""
    spig = math.degrees(math.atan2(2 * mfg26e.CLOSE_FIT, lam.SPIGOT_LEN))
    rows = [("pylon pad bonded in the wing jig", 0.0, PAD_JIG_DEG, "ASSUMED"),
            ("wing hardpoint (frozen 26E-117) incidence, the parent's tolerance", 0.0, mfg26e.INC_TOL_DEG, "parent INC_TOL_DEG"),
            ("adapter plate perpendicularity to the spigot", 0.0, ADAPTER_PERP_DEG, "ASSUMED"),
            ("spigot-in-socket slop (net fit over the spigot length)", 0.0, spig, "parent CLOSE_FIT, lam SPIGOT_LEN")]
    budget = math.sqrt(max(pay.STOW_TOL_DEG ** 2 - LRU_FLANGE_DEG ** 2, 0.0))
    return stack(rows, budget, 0.0)


def stack_tray_position():
    """Tray station against the keel bulkhead, m; the allowance is the CG band the tray's mass leaves."""
    d_bolt = lam.D_HBOLT
    ff = mfg26e.floating_fastener(d_bolt)
    rows = [("keel-bulkhead station in the pod jig", 0.0, BULKHEAD_JIG_TOL, "ASSUMED"),
            ("pad doublers located by the tray jig", 0.0, PAD_LOC_TOL, "ASSUMED"),
            ("hanger hole pattern", 0.0, HANGER_HOLE_TOL, "ASSUMED"),
            ("tray floor hole pattern", 0.0, PLATE_HOLE_TOL, "ASSUMED"),
            ("M5 bolt float, H - F on the net fit", 0.0, ff[0] - d_bolt, "parent floating_fastener")]
    m_tray = sum(r["kg"] for r in BOM if r["row"] in (R_FWD, R_SDR) or r["id"] in ("26ELE-231", "26ELE-232", "26ELE-233", "26ELE-234", "26ELE-235"))
    allow = min((sd.CG_AFT - sd.CG_FULL), (sd.CG_FULL - sd.CG_FWD)) * sd.MAC * MTOW / m_tray
    return stack(rows, allow, 0.0), m_tray


def stack_dom_pad():
    pt = mfg26e.PLY_TOL_FRAC
    rows = [("pod crown OML at the pad (pod mould)", 0.0, mfg26e.MOULD_OML_TOL, "parent MOULD_OML_TOL"),
            ("doubler pads, 4 plies, ply band", 0.0, pt * 4 * mfg26e.T_PLY, "lam DOM_DOUBLER, ply band"),
            ("DOM base plate flatness", 0.0, DOM_PLATE_FLAT, "ASSUMED, the LRU's")]
    return stack(rows, DOM_GASKET_TAKEUP, 0.0)


STACK_W = stack_module_width()
STACK_L = stack_module_length()
STACK_FLUSH = stack_panel_flush()
STACK_PAD = stack_pad_angle()
STACK_TRAY, M_TRAY_ASSY = stack_tray_position()
STACK_DOM = stack_dom_pad()
TRAY_X_ALLOW = STACK_TRAY["avail"]
PAD_ANGLE_BUDGET = STACK_PAD["avail"]
GDT_NEW = [
    ("closure panel", "OML step at the lip, all round", "profile of a surface to the OML datum, flush",
     f"{lam.W_FLUSH_ALLOW * MM:.3f} mm allowed (lam W_FLUSH_ALLOW); stack worst {sum(r[2] for r in STACK_FLUSH['rows']) * MM:.2f} mm, "
     f"RSS {math.sqrt(sum(r[2] ** 2 for r in STACK_FLUSH['rows'])) * MM:.2f} mm",
     "R-LE-PANEL: a step larger than lam's allowance is a boundary-layer trip on the belly (lam PANEL_FLUSH)"),
    ("pylon pad, each wing", "slew axis (pad normal)", "angularity to the wing reference plane, datum A-B",
     f"{PAD_ANGLE_BUDGET:.2f} deg for the shop (RSS), of pay.STOW_TOL_DEG {pay.STOW_TOL_DEG:.1f} deg",
     f"R-LE-PAD: the furnished LRU takes {LRU_FLANGE_DEG:.1f} deg of the {pay.STOW_TOL_DEG:.1f} deg stow tolerance first"),
    ("SDR tray / hangers", "tray station x on the keel bulkhead", "position to datum C",
     f"+/-{math.sqrt(sum(r[2] ** 2 for r in STACK_TRAY['rows'])) * MM:.2f} mm RSS shop, allowance +/-{TRAY_X_ALLOW * MM:.0f} mm "
     f"(CG band), pay asks +/-{PAY_TRAY_CG_TOL * MM:.0f} mm",
     f"R-LE-TRAY: {M_TRAY_ASSY:.2f} kg hangs ahead of the bulkhead; {M_TRAY_ASSY / MTOW * MM:.1f} g of CG per metre of tray position"),
    ("DOM pad", "pad flatness, pod crown", "flatness of the bonded doubler face",
     f"{DOM_GASKET_TAKEUP * MM:.2f} mm seal take-up (ASSUMED); stack worst "
     f"{sum(r[2] for r in STACK_DOM['rows']) * MM:.3f} mm, RSS {math.sqrt(sum(r[2] ** 2 for r in STACK_DOM['rows'])) * MM:.2f} mm",
     "R-LE-DOM: the crown OML tolerance eats the whole take-up in the worst case; spot-face the pad if the seal is thinner"),
    ("forward module", "outer box in the well", "size, with clearance to the pod's inner mould line",
     f"W {BOX_FWD[1] * MM:.1f} mm; gap {STACK_W['gap'] * MM:.2f} mm nominal, {STACK_W['worst'] * MM:.2f} worst",
     "R-LE-WELL: loft's superellipse touches the module plus clearance at its tighter corner"),
]
GDT_LE = GDT_KEPT + GDT_NEW


# ───────────────────────────────────────────────────────────────── 10. the acceptance test, a number on every line
# Each line: id, item, method, lo, hi, unit, src, cls. A bound that does not apply is None; at least one is a finite
# number (selfcheck). cls: COMMON (the parent's line, its own number), RESET (the parent's line at the LE's numbers),
# NEW (a line the swap adds). The parent's lines are read live from mfg26e.ATP.
PAR_ATP = {l["id"]: l for l in mfg26e.ATP}
ATP_DELETED = {"ATP-33": "EO-to-MWIR boresight registration: the turret leaves", "ATP-34": "turret-to-INS boresight: the turret leaves",
               "ATP-35": "turret ring tilt: the ring leaves", "ATP-36": "Starlink sky view: Starlink leaves",
               "ATP-37": "Starlink uplink throughput: Starlink leaves"}
TRIP_V_TOL = 0.5          # V, pack under-voltage trip threshold tolerance — ASSUMED
PERM_ROT_DEG = mfg26e.INC_TOL_DEG   # deg, permanent pad rotation after the torque proof: the parent's incidence tolerance
COMMON_IDS = ("ATP-12", "ATP-50", "ATP-13", "ATP-14", "ATP-15", "ATP-16", "ATP-17", "ATP-18", "ATP-19", "ATP-20", "ATP-21",
              "ATP-24", "ATP-25", "ATP-30", "ATP-32", "ATP-41", "ATP-42", "ATP-43", "ATP-44", "ATP-45", "ATP-48", "ATP-49",
              "FF-1", "FF-3", "FF-4", "FF-5")


def atp_le():
    L = []
    P = PAR_ATP

    def add(i, item, method, lo, hi, unit, src, cls="NEW"):
        L.append(dict(id=i, item=item, method=method, lo=lo, hi=hi, unit=unit, src=src, cls=cls))

    def tol(x, f):
        return x * (1 - f), x * (1 + f)

    def reset(i, **kw):
        d = dict(P[i])
        d.update(kw)
        d["cls"] = "RESET"
        L.append(d)

    def common(i):
        d = dict(P[i])
        d["cls"] = "COMMON"
        d["src"] = d["src"] + " [common part: the 26E's line]"
        L.append(d)

    wt = mfg26e.WEIGH_TOL
    m_both = M_PACK_MAIN + M_FWD_MODULE
    m_pk = ROWS_COMPOSED[R_PACK]
    reset("ATP-1", lo=BOM_MASS * (1 - wt), hi=BOM_MASS * (1 + wt),
          src=f"this BOM {BOM_MASS:.2f} kg +/-{wt:.0%} (R-LAM-14 band); statement: {STATEMENT_SOURCE[:40]}")
    reset("ATP-2", item="aircraft mass, both pack modules removed", lo=(BOM_MASS - m_pk - M_FWD_MODULE) * (1 - wt),
          hi=(BOM_MASS - m_pk - M_FWD_MODULE) * (1 + wt), src="this BOM less the main module and the forward module")
    lo_cg, hi_cg = sd.X_NP - pd.SM_GATE_HI, sd.X_NP - pd.SM_GATE
    reset("ATP-3", lo=lo_cg, hi=hi_cg, src=f"static margin {pd.SM_GATE:.2f}-{pd.SM_GATE_HI:.2f} on sd.X_NP {sd.X_NP:.3f}")
    reset("ATP-4", item="CG, masts removed (workshop fit), DOM on (x/MAC)", lo=lo_cg, hi=hi_cg,
          src=f"pd.FITS[1]; band as ATP-3 (sd's governing wing case)")
    m_lim = sd.WING_GOV["M_lim"]
    reset("ATP-5", item=f"wing proof +{sd.N_LIMIT_POS:.2f} g: applied root moment, one wing", lo=m_lim * (1 - mfg26e.LOAD_TOL),
          hi=m_lim * (1 + mfg26e.LOAD_TOL), src=f"sd.WING_GOV M_lim ({sd.WING_GOV['name']}), held {mfg26e.HOLD_S:.0f} s")
    reset("ATP-6", item=f"tip deflection at +{sd.N_LIMIT_POS:.2f} g", lo=flutter.TIP_DEFL_MIN * MM, hi=flutter.TIP_DEFL_MAX * MM,
          src=f"flutter's band about {flutter.TIP_DEFL * MM:.0f} mm (R-FLUT-PROOF)")
    reset("ATP-7", hi=mfg26e.PERM_SET_FRAC * flutter.TIP_DEFL_MAX * MM, src=f"{mfg26e.PERM_SET_FRAC:.0%} of the band top")
    r_neg = sd.N_LIMIT_NEG / sd.N_LIMIT_POS
    reset("ATP-8", item=f"tip deflection at {sd.N_LIMIT_NEG:.2f} g", lo=flutter.TIP_DEFL_MAX * MM * r_neg,
          hi=flutter.TIP_DEFL_MIN * MM * r_neg, src="flutter's band scaled linearly on the g ratio (the parent's box ratio agrees to 0.3 %)")
    reset("ATP-9", lo=flutter.F1_BEND * (1 - flutter.GVT_TOL), hi=flutter.F1_BEND * (1 + flutter.GVT_TOL),
          src="flutter F1_BEND, GVT_TOL (R-FLUT-GVT-1)")
    reset("ATP-10", lo=flutter.F_TAIL_HEAVE * (1 - flutter.GVT_TOL), hi=flutter.F_TAIL_HEAVE * (1 + flutter.GVT_TOL),
          src="flutter F_TAIL_HEAVE")
    p_pull = max(mfg26e.P_SHOE_LIMIT, ops.N_X_PEAK_CORNER * BOM_MASS * G0)
    reset("ATP-11", lo=p_pull, hi=p_pull * (1 + mfg26e.LOAD_TOL),
          src=f"max(parent limit, ops peak {ops.N_X_PEAK_CORNER:.2f} g at the corner) x {BOM_MASS:.2f} kg")
    for i in ("ATP-12", "ATP-50", "ATP-13", "ATP-14", "ATP-15", "ATP-16", "ATP-17", "ATP-18", "ATP-19", "ATP-20", "ATP-21"):
        common(i)
    e_req = sysm.E_USE_LE_WH * BOM_MASS / MTOW
    reset("ATP-22", lo=e_req, hi=None, src=f"sys E_USE_LE_WH {sysm.E_USE_LE_WH:,.0f} Wh scaled on mass (cruise power ~ weight; ASSUMED) "
          f"to this BOM; the {PACK_LE_TXT} pack's nominal usable {E_PACK_LE_WH:,.0f} Wh leaves {E_PACK_LE_WH - e_req:,.0f} Wh")
    reset("ATP-23", lo=mfg26e.COLD_CAP_FRAC * E_PACK_LE_WH, hi=None,
          src=f"ASSUMED {mfg26e.COLD_CAP_FRAC:.0%} of the {P_PACK_LE}P's {E_PACK_LE_WH:,.0f} Wh; the heater-failure case")
    common("ATP-24")
    common("ATP-25")
    reset("ATP-26", lo=install.I_MAX_LE, hi=P["ATP-26"]["hi"], src=f"above install I_MAX_LE (climb current, install's own basis at 12S{mfg26e.P_GROUP + DP_LAYER1}P), "
          "below the parent's fuse (frozen)")
    reset("ATP-27", item="main pack module mass (12S18P)", lo=m_pk * (1 - wt), hi=m_pk * (1 + wt), src="install + env, the common module")
    r_main = sysm.V_BUS_NOM_LE ** 2 / env.P_FILM_MAIN_W
    reset("ATP-28", item="main pack heater film resistance", lo=r_main * (1 - mfg26e.HEATER_R_TOL),
          hi=r_main * (1 + mfg26e.HEATER_R_TOL), src=f"V_BUS_NOM_LE^2 / env P_FILM_MAIN_W {env.P_FILM_MAIN_W:.0f} W")
    reset("ATP-29", lo=env.T_SET_C - mfg26e.THERMOSTAT_TOL_K, hi=env.T_SET_C + mfg26e.THERMOSTAT_TOL_K, src="env T_SET_C")
    common("ATP-30")
    q_vd = 0.5 * pd.RHO_SL * sd.V_D ** 2 * mfg26e.PITOT_TEST_Q_FACTOR
    reset("ATP-31", item=f"pitot-static leak at {q_vd:.0f} Pa", hi=mfg26e.LEAK_FRAC_MIN * q_vd, src=f"{mfg26e.PITOT_TEST_Q_FACTOR:.1f} x q at sd.V_D")
    common("ATP-32")
    # payload: the turret and Starlink lines (ATP-33..37) are struck; the PAY-, FM-, LE- lines below replace them
    for i, ml in (("ATP-38", rec.REC["m_para"]),):
        reset(i, lo=ml * (1 - mfg26e.REC_MASS_TOL), hi=ml * (1 + mfg26e.REC_MASS_TOL), src="rec REC m_para")
    reset("ATP-39", hi=rec.BAY["vol_drawn"] * MM, src="rec BAY vol_drawn (R-REC-5)")
    n_cut = rec.N_CUTTERS // len(rec.DELAYS)
    for j, dly in enumerate(rec.DELAYS):
        reset(f"ATP-40{'abcdefgh'[j]}", item=f"reefing cutter delay, stage {j + 1} ({n_cut} cutters)", lo=dly - mfg26e.CUTTER_DELAY_TOL,
              hi=dly + mfg26e.CUTTER_DELAY_TOL, src="rec DELAYS")
    for i in ("ATP-41", "ATP-42", "ATP-43", "ATP-44", "ATP-45"):
        common(i)
    thrust = prop.STATIC_SL["T"] * (1 - mfg26e.prop.BEMT_STATIC_OPTIMISM)
    reset("ATP-46", lo=thrust, hi=None, src="prop STATIC_SL T (22P pack), less its BEMT optimism")
    reset("ATP-47", item="GNSS C/N0 loss, SDR core keyed in each EMCON state", src="the parent's limit; the port test is PAY-9")
    common("ATP-48")
    common("ATP-49")
    reset("FF-2", hi=ops.XWIND_MEAN_LIMIT, src="ops XWIND_MEAN_LIMIT (R-SD-XWIND)")
    common("FF-1")
    common("FF-3")
    common("FF-4")
    common("FF-5")
    de = sd.TRIM_CRUISE["de"]
    reset("FF-6", lo=de - mfg26e.FF_DE_TOL, hi=de + mfg26e.FF_DE_TOL, src="sd.TRIM_CRUISE at the full-set CG")
    p_st = prop.P_EL_CRUISE_TRIM_LE_W + sysm.HOTEL_SYS_W
    reset("FF-7", lo=p_st * (1 - mfg26e.FF_P_TOL), hi=p_st * (1 + mfg26e.FF_P_TOL),
          src=f"prop P_EL_CRUISE_TRIM_LE_W + sys HOTEL_SYS_W at V_C ({p_st:.0f} W)")
    reset("FF-8", lo=rec.H_DEPLOY_NOM - mfg26e.H_DEPLOY_TOL, hi=rec.H_DEPLOY_NOM + mfg26e.H_DEPLOY_TOL, src="rec H_DEPLOY_NOM")
    reset("FF-9", lo=rec.V_SINK_DESIGN_FIELD * (1 - mfg26e.FF_SINK_TOL), hi=rec.V_SINK_DESIGN_FIELD * (1 + mfg26e.FF_SINK_TOL),
          src="rec V_SINK_DESIGN_FIELD")
    # ── PAY-: the airframe's side of each payload interface (ledger keys by cite; no payload function is tested)
    m_sdr = ROWS_COMPOSED[R_SDR]
    add("PAY-1", "SDR tray delivered mass: core, enclosure, sink, duct", "scale, before install", *tol(m_sdr, wt), "kg",
        "R-pay-LE-1; the BOM's SDR rows (furnished core included)")
    add("PAY-2", "SDR tray CG, x from datum C", "balance on a knife edge", pay.X_TRAY - PAY_TRAY_CG_TOL, pay.X_TRAY + PAY_TRAY_CG_TOL, "m",
        f"R-pay-LE-1: pay.X_TRAY +/-{PAY_TRAY_CG_TOL * MM:.0f} mm")
    m_pyl = pay.M_GIMBAL_LRU + 0.5 * (lam.M_FUSE_PAIR + DM_STAB)
    add("PAY-3", "pylon mass each: furnished LRU + adapter", "scale", *tol(m_pyl, wt), "kg",
        "R-pay-LE-1; pay M_GIMBAL_LRU + half of (lam M_FUSE_PAIR + stab's stiffening plies)")
    add("PAY-4", "pylon LRU CG offset from the pad centre, x or y", "balance rig", None,
        pay.GIMBAL_CG_BOX["x_offset_max_m"], "m", "pay GIMBAL_CG_BOX (pad qualified in R-SD-LE-2)")
    m_dom = pay.M_DOM_LRU + lam.M_DOM_DBL
    add("PAY-5", "DOM mass: furnished LRU + doubler pads", "scale", *tol(m_dom, wt), "kg", "pay M_DOM_LRU + lam M_DOM_DBL")
    add("PAY-6", "bus voltage at the SDR converter input, EMCON-3 surge, pack in the soft-cut band", "bench pack + load bank",
        pay.V_BUS_CUT_SOFT, sysm.V_BUS_MAX_LE, "V",
        f"pay V_BUS_CUT_SOFT to sys V_BUS_MAX_LE; sys computes {sysm.V_BUS_LOW_LOADED_V:.2f} V loaded at the low end")
    add("PAY-7", "bus ripple at the converter input, EMCON-3 surge (peak to peak)", "scope, 20 MHz band", None, pay.RIPPLE_LIMIT_V, "V",
        "pay RIPPLE_LIMIT_V")
    add("PAY-8", "inrush current at tray power-up", "current probe", None, pay.INRUSH_LIMIT_A, "A", "pay INRUSH_LIMIT_A")
    add("PAY-9", "GNSS-port isolation, mast port to GNSS port, stated test source (ledger key CITED F.7A)", "port-to-port, fixture",
        pay.ISOLATION_REQ_GNSS_DB, None, "dB", "pay ISOLATION_REQ_GNSS_DB (R-pay-LE-5)")
    add("PAY-10", "C2-port isolation, mast port to C2 port, stated test source (ledger key CITED F.7A)", "port-to-port, fixture",
        pay.ISOLATION_REQ_C2_DB, None, "dB", "pay ISOLATION_REQ_C2_DB (R-pay-LE-5)")
    tx, em, pa, uv, st = (pay.INTERLOCKS[k] for k in range(5))
    add("PAY-11", f"interlock: {tx[0]}: PA contactor opens ({tx[2]})", tx[1], None, tx[5], "s", "pay INTERLOCKS: response time")
    add("PAY-12", f"interlock: {em[0]}: PA contactor opens by relay", em[1], None, em[5], "s", "pay INTERLOCKS: response time")
    add("PAY-13", "interlock: PA over-temperature trip threshold, each PA case", pa[1], pay.T_PA_CASE_LIMIT_C - mfg26e.THERMOSTAT_TOL_K,
        pay.T_PA_CASE_LIMIT_C + mfg26e.THERMOSTAT_TOL_K, "C", f"pay T_PA_CASE_LIMIT_C; action within {pa[5]:.2f} s, latched")
    add("PAY-14", "interlock: pack under-voltage trip threshold at the converter input", uv[1], pay.V_BUS_CUT_SOFT - TRIP_V_TOL,
        pay.V_BUS_CUT_SOFT + TRIP_V_TOL, "V", f"pay V_BUS_CUT_SOFT; PA rails drop within {uv[5]:.2f} s")
    add("PAY-15", "interlock: gimbal stow switch, azimuth aft and elevation 0, each gimbal", st[1], -pay.STOW_TOL_DEG, pay.STOW_TOL_DEG,
        "deg", f"pay STOW_TOL_DEG; recovery release waits for both stow lines within {st[5]:.2f} s (R-SD-LE-11)")
    add("PAY-16", "pylon ground-strike fuse: breakaway pull, upward, each pylon", "pull rig, load cell", sd.FUSE_LO, sd.FUSE_HI, "N",
        "sd FUSE_LO..FUSE_HI (R-SD-LE-3); 10 pins per lot gauged first")
    add("PAY-17", "pylon fuse: no release at the flight-up ultimate", "pull rig, held 3 s", lam.PYLON_FUSE["flight_up_ult"], None, "N",
        "lam PYLON_FUSE flight_up_ult")
    add("PAY-18", "pylon pad: slew-torque reaction proof about the slew axis, mass simulator", "torque wrench, held 3 s",
        sd.T_SLEW * sd.SF_ULT, sd.T_SLEW * sd.SF_ULT * (1 + mfg26e.LOAD_TOL), "Nm", f"sd T_SLEW {sd.T_SLEW:.3f} Nm x SF_ULT")
    add("PAY-19", "pylon pad: permanent rotation after the torque proof", "inclinometer", None, PERM_ROT_DEG, "deg",
        "the parent's incidence tolerance")
    t_case = install.SDR_CASES[0][3]["T_case"]
    t_fan = install.SDR_CASES[-1][3]["T_case"]
    add("PAY-20", f"SDR tray thermal soak, +50 C ambient, EMCON-0, 1 h, ground-support fan on the duct inlet at {install.V_GROUND_FAN_REQ_MS:.1f} m/s or more: case temperature",
        "chamber, thermocouple on the case, fan", None,
        install.T_CASE_LIMIT_C, "C", f"install T_CASE_LIMIT_C; install computes {t_fan:.1f} C with the fan (GROUND_FAN_OK {install.GROUND_FAN_OK}) and "
        f"{t_case - 273.15 if t_case > 200 else t_case:.1f} C in still air: the soak is run with the fan, and the aircraft is never left powered in still air at +50 C")
    n_fast = next(r["qty"] for r in BOM if r["id"] == "26ELE-212")
    f_slap = max(sd.F_PANEL_ULT, n_fast * lam.F_FASTENER_SLAP)
    add("PAY-21", "closure panel bond and fasteners: pull to the landing-slap load through the crush block, held 3 s",
        "vacuum cup + load cell", f_slap, f_slap * (1 + mfg26e.LOAD_TOL), "N",
        f"max(sd F_PANEL_ULT, {n_fast} x lam F_FASTENER_SLAP) (R-SD-LE-7); no debond, no step change")
    add("PAY-22", "closure panel flushness: OML step at the lip, all round", "feeler/dial gauge, 8 points", None, lam.W_FLUSH_ALLOW * MM,
        "mm", "lam W_FLUSH_ALLOW (R-LE-PANEL)")
    add("PAY-23", "pylon pad angle to the wing reference, each wing", "inclinometer on the gauge plate", None, PAD_ANGLE_BUDGET,
        "deg", "stack_pad_angle: the shop's RSS share of pay STOW_TOL_DEG (R-LE-PAD)")
    add("PAY-24", "tray station x against the keel bulkhead", "CMM or height gauge", None, TRAY_X_ALLOW * MM, "mm",
        "stack_tray_position: the CG band's allowance (R-LE-TRAY)")
    add("PAY-25", "DOM pad flatness, pod crown", "straightedge + feeler", None, DOM_GASKET_TAKEUP * MM, "mm", "stack_dom_pad (R-LE-DOM)")
    add("PAY-26", "DOM pull-through, per bolt, held 3 s", "load cell on the bolt", sd.T_DOM_BOLT, sd.T_DOM_BOLT * (1 + mfg26e.LOAD_TOL), "N",
        "sd T_DOM_BOLT (R-SD-LE-4)")
    # ── FM-: the forward pack module
    add("FM-1", f"forward module mass (12S{DP_FWD}P, {CELLS_FWD} cells)", "scale", *tol(M_FWD_MODULE, wt), "kg", "install NOSE_MODULE_ROWS")
    add("FM-2", "forward module usable energy, +25 C, 0.2 C to cut-off", "pack cycler", pd.nose_module(DP_FWD)["E_usable"] * (1 - mfg26e.GRADE_CAP_TOL),
        None, "Wh", f"pd NOSE_MODULE E_usable, less the cell grading band {mfg26e.GRADE_CAP_TOL:.0%}")
    add("FM-3", "module-to-module voltage difference before joining", "voltmeter", None, sysm.DV_JOIN_LIM_V, "V", "sys DV_JOIN_LIM_V")
    add("FM-4", "module-to-module state-of-charge difference before joining", "BMS readout", None, sysm.SOC_JOIN_LIM_PCT, "%",
        "sys SOC_JOIN_LIM_PCT")
    add("FM-5", "module-to-module link resistance, end to end", "4-wire ohmmeter", None, sysm.R_NOSE_LINK, "ohm", "sys R_NOSE_LINK")
    r_fwd = sysm.V_BUS_NOM_LE ** 2 / env.P_FILM_FWD_W
    add("FM-6", "forward module heater film resistance", "4-wire ohmmeter", r_fwd * (1 - mfg26e.HEATER_R_TOL),
        r_fwd * (1 + mfg26e.HEATER_R_TOL), "ohm", f"V_BUS_NOM_LE^2 / env P_FILM_FWD_W {env.P_FILM_FWD_W:.0f} W")
    add("FM-7", "forward module swap, no tools", "stopwatch", None, ops.T_FWD_SWAP_S, "s", "ops T_FWD_SWAP_S")
    # ── LE-: the nose structure
    add("LE-1", "tray hangers: proof at the forward crash case, ultimate", "load frame, held 3 s", sd.P_TRAY_FWD,
        sd.P_TRAY_FWD * (1 + mfg26e.LOAD_TOL), "N", "sd P_TRAY_FWD (R-SD-LE-5): 565 N fwd on the tray + module")
    add("LE-2", "tray bolts: launch cycle load, aft, 100 cycles then inspect", "load frame", sd.P_TRAY_LAUNCH,
        sd.P_TRAY_LAUNCH * (1 + mfg26e.LOAD_TOL), "N", "sd P_TRAY_LAUNCH (R-SD-LE-6)")
    return L


ATP_LINES = atp_le()
ATP_LINES_BY_ID = {l["id"]: l for l in ATP_LINES}
N_ATP_LE = len(ATP_LINES)
ATP_COUNT = {k: sum(1 for l in ATP_LINES if l["cls"] == k) for k in ("COMMON", "RESET", "NEW")}
PAR_ATP_IDS = [l["id"] for l in mfg26e.ATP]
H_ATP_LE = N_ATP_LE * mfg26e.ATP_H_PER_LINE


# ───────────────────────────────────────────────────────────────── 11. unit cost, lot of 10, NRE, the delta
LAB_MID = 0.5 * sum(LABOUR_EUR_H)
SEQ_LE = sequence(True)
SEQ_26E = sequence(False)
CPM_LE, DAYS_LE = cpm(SEQ_LE)
CPM_26E, DAYS_26E = cpm(SEQ_26E)


def cost_le():
    out = {}
    for g in GROUPS:
        rows = [r for r in BOM if r["grp"] == g and not r["furn"]]
        b = (sum(r["lo"] for r in rows), sum(r["mid"] for r in rows), sum(r["hi"] for r in rows))
        h = H_GROUP_LE[g]
        lab = (h * LABOUR_EUR_H[0], h * LAB_MID, h * LABOUR_EUR_H[1])
        out[g] = dict(bought=b, hours=h, labour=lab, total=tuple(x + y for x, y in zip(b, lab)))
    lab = (H_ATP_LE * LABOUR_EUR_H[0], H_ATP_LE * LAB_MID, H_ATP_LE * LABOUR_EUR_H[1])
    out["ATP + first-flight"] = dict(bought=(0.0, 0.0, 0.0), hours=H_ATP_LE, labour=lab, total=lab)
    return out


COST_LE = cost_le()
UNIT_T1 = tuple(sum(c["total"][k] for c in COST_LE.values()) for k in range(3))
BOUGHT_T1_LE = tuple(sum(c["bought"][k] for c in COST_LE.values()) for k in range(3))
LABOUR_T1_LE = tuple(sum(c["labour"][k] for c in COST_LE.values()) for k in range(3))
H_T1_LE = sum(c["hours"] for c in COST_LE.values())
CELL_MID_T1 = sum(r["mid"] for r in BOM if r["pn"] == "cell" and not r["furn"])
P45B_REG_DT1 = CELL_MID_T1 * P45B_REG_FRAC          # EUR, first-unit mid at the P45B regular price (information)
LOT_N = mfg26e.LOT_N
F_LABOUR_LOT, F_BOUGHT_LOT = mfg26e.F_LABOUR_LOT, mfg26e.F_BOUGHT_LOT
UNIT_LOT_AVG = tuple(BOUGHT_T1_LE[k] * F_BOUGHT_LOT + LABOUR_T1_LE[k] * F_LABOUR_LOT for k in range(3))
UNIT_10TH = tuple(BOUGHT_T1_LE[k] * mfg26e.unit_k(mfg26e.LC_BOUGHT, LOT_N) + LABOUR_T1_LE[k] * mfg26e.unit_k(mfg26e.LC_LABOUR, LOT_N)
                  for k in range(3))
H_10TH_LE = H_T1_LE * mfg26e.unit_k(mfg26e.LC_LABOUR, LOT_N)
# the same unit costs with the cells and motor left at the parent's 1.1367 (the 'parent' column of the FX re-base)
_FXD3 = (FX_DELTA[0], 0.5 * (FX_DELTA[0] + FX_DELTA[1]), FX_DELTA[1])
UNIT_T1_PARFX = tuple(UNIT_T1[k] - _FXD3[k] for k in range(3))
UNIT_LOT_AVG_PARFX = tuple(UNIT_LOT_AVG[k] - _FXD3[k] * F_BOUGHT_LOT for k in range(3))
FX_DELTA_T1 = _FXD3
FX_DELTA_LOT = tuple(_FXD3[k] * F_BOUGHT_LOT for k in range(3))
UNIT_T1_26E = (mfg26e.UNIT_T1_LO, 0.5 * (mfg26e.UNIT_T1_LO + mfg26e.UNIT_T1_HI), mfg26e.UNIT_T1_HI)
UNIT_LOT_26E = (mfg26e.UNIT_LOT_AVG[0], 0.5 * sum(mfg26e.UNIT_LOT_AVG), mfg26e.UNIT_LOT_AVG[1])
DELTA_T1 = tuple(UNIT_T1[k] - UNIT_T1_26E[k] for k in range(3))
DELTA_LOT = tuple(UNIT_LOT_AVG[k] - UNIT_LOT_26E[k] for k in range(3))
FURN_PARENT_EQUIV = None        # the 26E's payload group, for the comparison text
PAYLOAD_26E_T1 = mfg26e.PAYLOAD_T1

# NRE: what a shop that already holds the 26E tooling must still spend, and what one starting from nothing must
_QUAL_KEYS = ("recovery drop tests", "cold chamber", "GVT")
QUAL_PAR = [(n, lo, hi) for n, lo, hi in mfg26e.QUAL_ROWS if n.startswith(_QUAL_KEYS)]
QUAL_COUPONS = (lam.N_COUPONS_DELTA * mfg26e.COUPON_EUR[0], lam.N_COUPONS_DELTA * mfg26e.COUPON_EUR[1])
QUAL_LE = (QUAL_COUPONS[0] + sum(r[1] for r in QUAL_PAR), QUAL_COUPONS[1] + sum(r[2] for r in QUAL_PAR))
N_DWG_WORK = COUNT["MODIFIED"] + COUNT["NEW"]
ENG_LE = (N_DWG_WORK * mfg26e.DWG_H[0] * LABOUR_EUR_H[0], N_DWG_WORK * mfg26e.DWG_H[1] * LABOUR_EUR_H[1])
NRE_DELTA = (TOOL_NRE[0] + QUAL_LE[0] + ENG_LE[0], TOOL_NRE[1] + QUAL_LE[1] + ENG_LE[1])
NRE_SCRATCH = (TOOL_SCRATCH[0] + mfg26e.QUAL_LO + QUAL_COUPONS[0] + N_LE_DWG * mfg26e.DWG_H[0] * LABOUR_EUR_H[0],
               TOOL_SCRATCH[1] + mfg26e.QUAL_HI + QUAL_COUPONS[1] + N_LE_DWG * mfg26e.DWG_H[1] * LABOUR_EUR_H[1])
LOT_REC_LE = tuple(LOT_N * UNIT_LOT_AVG[k] for k in range(3))
LOT_TOTAL_DELTA = (LOT_REC_LE[0] + NRE_DELTA[0], LOT_REC_LE[2] + NRE_DELTA[1])
LOT_PER_UNIT_DELTA = (LOT_TOTAL_DELTA[0] / LOT_N, LOT_TOTAL_DELTA[1] / LOT_N)
LOT_TOTAL_SCRATCH = (LOT_REC_LE[0] + NRE_SCRATCH[0], LOT_REC_LE[2] + NRE_SCRATCH[1])
LOT_PER_UNIT_SCRATCH = (LOT_TOTAL_SCRATCH[0] / LOT_N, LOT_TOTAL_SCRATCH[1] / LOT_N)
FURNISHED_BY_ROW = [(r["id"], r["name"], r["qty"], r["kg"]) for r in BOM if r["furn"]]
GROUP_SUMS = {g: dict(lo=sum(r["lo"] for r in BOM if r["grp"] == g and not r["furn"]),
                      mid=sum(r["mid"] for r in BOM if r["grp"] == g and not r["furn"]),
                      hi=sum(r["hi"] for r in BOM if r["grp"] == g and not r["furn"]),
                      kg=sum(r["kg"] for r in BOM if r["grp"] == g)) for g in GROUPS}


# ───────────────────────────────────────────────────────────────── 12. the handover, in plain language
# Lead times in weeks, lo-hi, every one ASSUMED (a small-shop ordering class; the supplier's quote replaces it).
LEADS = [(f"Si-anode 21700 cells, {N_CELLS_LE} + 5 % spares (quote-only)", 20, 30, "cells"),
         ("drive motor, R-PD-MOTOR (quote-only, scaled U11 II class)", 12, 20, "motor"),
         ("folding propeller, 32 in (bespoke)", 10, 16, "prop"),
         ("integrator-furnished LRUs: gimbals, DOM, SDR core internals (interface review on day 1)", 8, 16, "furn"),
         ("carbon twill and UD, PMI core, laminating resin, tooling prepreg", 4, 8, "material"),
         ("roll-wrapped carbon boom tubes, to R-LAM-10", 8, 12, "boom"),
         ("recovery textiles and cutters to the MIL specifications named in the BOM", 6, 10, "rec"),
         ("ESC, Jetson module and carrier, servos, connectors, fasteners (catalogue)", 2, 8, "stock")]
_X_CG = pd.statement(pd.mass_items())[1] if FALLBACK else mass.COMPOSED["x"]
_DCG_PER_KG = (pay.X_TRAY - _X_CG) / MTOW / sd.MAC          # MAC per kg of surplus mass at the tray station
_KG_FWD_ROOM = (sd.CG_FULL - (sd.X_NP - pd.SM_GATE_HI)) / abs(_DCG_PER_KG)
_DF_PER_UM = 2.0 * lam.F_NOM / lam.PIN_D * 1e-6              # N per micrometre of pin diameter (release ~ d^2)
CALL_DESIGNER = [
    ("weighed mass and CG",
     f"The weighed aircraft is outside {ATP_LINES_BY_ID['ATP-1']['lo']:.1f}-{ATP_LINES_BY_ID['ATP-1']['hi']:.1f} kg, or its CG outside "
     f"{ATP_LINES_BY_ID['ATP-3']['lo']:.3f}-{ATP_LINES_BY_ID['ATP-3']['hi']:.3f} MAC (ATP-1, ATP-3). A surplus kilogram at the tray "
     f"station moves the CG {abs(_DCG_PER_KG):.3f} MAC forward; the band has about {_KG_FWD_ROOM:.1f} kg of room before the forward bound. "
     f"The BOM weighs {BOM_MASS:.2f} kg; layer 1 closed at {MTOW:.2f} kg."),
    ("wing tip deflection and first bending frequency",
     f"The tip deflection at +{sd.N_LIMIT_POS:.2f} g is outside {ATP_LINES_BY_ID['ATP-6']['lo']:.0f}-{ATP_LINES_BY_ID['ATP-6']['hi']:.0f} mm, or the GVT's "
     f"first bending outside {ATP_LINES_BY_ID['ATP-9']['lo']:.2f}-{ATP_LINES_BY_ID['ATP-9']['hi']:.2f} Hz (ATP-6, ATP-9). The band is "
     f"flutter's, set by the skin modulus scatter of +/-{flutter.E_SCATTER:.0%}; outside it the laminate is not the one the structure was checked on. "
     f"Stop before the next wing is laid."),
    ("pylon breakaway pull",
     f"A pylon fuse releases outside {sd.FUSE_LO:.1f}-{sd.FUSE_HI:.1f} N (PAY-16). Release goes with the square of the pin diameter: "
     f"about {_DF_PER_UM:.2f} N per micrometre. Below the band a gust can drop a gimbal; above it the pylon does not protect the wing on a "
     f"rolled touchdown (sd R-SD-LE-3). The panel step (PAY-22, {lam.W_FLUSH_ALLOW * MM:.3f} mm) is the runner-up."),
]
ACCEPT_SEQUENCE = [
    ("1  Incoming", "cells (OCV, IR), furnished LRUs (mass, CG, connector fit), printed holders, pin wire gauge, textiles' certificates."),
    ("2  Laminates", "coupons per lam, then every part on its drawing; ATP-50 pad thickness; panel flushness checked on the bond jig (PAY-22)."),
    ("3  Pack line", f"ATP-21 grading, ATP-24..29, FM-1..6 before the modules are joined; ATP-22/23 on the joined {P_PACK_LE}P."),
    ("4  Weighing", "ATP-1..4, PAY-1..5 with the tray weighed before it is installed."),
    ("5  Structure", "ATP-5..12 (proof, deflection, GVT, shoe pull); LE-1, LE-2 on a sacrificial tray; PAY-21, PAY-26."),
    ("6  Rigging", "ATP-13..20 incidence, throws, free play, balance masses; PAY-23, PAY-24, PAY-25."),
    ("7  Payload interfaces", "PAY-6..10 bus, ripple, inrush, port isolation; PAY-11..15 each interlock; PAY-16..19 pylon; PAY-20 soak."),
    ("8  Recovery and propulsion", "ATP-38..46, FM-7."),
    ("9  First-flight card", "ATP-47..49 then FF-1..FF-9 on the day."),
]


def handover_text():
    t = []
    t.append("This package lets a shop that has never seen the Fischer 26E build the 26E-LE. Read it as three layers. The FROZEN 26E "
             "drawings are the numbered drawings in the parent (`fischer26e_mfg.py`, section 2, and its page "
             "`out/pages_fischer26e_mfg.md`); `FROZEN-26E-MANIFEST.txt` pins them by checksum and nothing in this package edits "
             "them. Every part this file calls COMMON is a frozen 26E part under its own number. MODIFIED parts carry the same number "
             "with a dash (26E-211-1); NEW parts are numbered 26ELE-nnn and listed in the delta tree.")
    t.append(f"WHAT TO ORDER FIRST. Order by lead time, longest first (weeks, ASSUMED until a supplier quotes): "
             + "; ".join(f"{n.split(' (')[0].split(',')[0]} {lo}-{hi}" for n, lo, hi, _k in LEADS[:5])
             + ". The furnished LRUs (mast gimbals, DOM, the SDR core's internals) come from the integrator, not from you: send the "
               "integrator the interface rows of the BOM on day 1 and ask for the date. They carry no price in your cost. "
               "Every supplier part number marked SERIES is a catalogue family: confirm the ordering suffix against the maker's page "
               "before you raise a purchase order; those marked QUOTE have no catalogue part.")
    t.append(f"WHAT TO MAKE FIRST. The moulds, in this order: the pod half moulds (they are the bottleneck, {mfg26e.BUSY_MOULD_H:.0f} h per pull, and "
             f"they now carry the closure-panel land), the wing shell moulds, the tail moulds, then the small tools: the closure-panel mould "
             f"({lam.PANEL_AREA * MM * MM / 1e4:.0f} cm^2 of panel), the closure-panel bond jig, the tray jig, the forward-module fixture and box mould, "
             f"the pylon fuse calibration rig and the GNSS-port isolation fixture. {N_NEW_TOOLS} tools are new, {N_MOD_TOOLS} are modified, one is struck "
             f"(the turret-ring drill jig); {TOOL_SUM['REUSED'][0] / 1000:.0f}-{TOOL_SUM['REUSED'][1] / 1000:.0f} k EUR of the parent's tooling is reused as it is.")
    t.append(f"WHAT TO MEASURE BEFORE THE FIRST LAYUP. (1) The oven: soak uniformity within +/-3 K at the last hold and the interior length "
             f"({mfg26e.L_OVEN_MIN:.2f} m or more). (2) The resin: pot life against the worst mould, {mfg26e.WORST_MOULD_WET_MIN:.0f} min of wet layup "
             f"for a {mfg26e.POT_LIFE_MIN:.0f} min pot life; the room at 18-30 C, RH below {mfg26e.RH_LAYUP_MAX:.0%}. (3) A cured-ply coupon: "
             f"thickness within +/-{mfg26e.PLY_TOL_FRAC:.0%}. (4) Each mould's face against its OML gauge within {mfg26e.MOULD_OML_TOL * MM:.1f} mm; the "
             f"panel mould and the pod lip together decide the flush step ({lam.W_FLUSH_ALLOW * MM:.3f} mm allowed). (5) The vacuum bag: leak-down "
             f"under {mfg26e.LEAK_KPA_5MIN:.0f} kPa in 5 minutes. (6) The three-point scales with a known mass. (7) One printed holder and one "
             f"pylon pin wire against the drawing: the pin diameter ({lam.PIN_D * MM:.2f} mm) sets the breakaway pull.")
    t.append("THREE NUMBERS TO CALL THE DESIGNER ABOUT, if they miss: "
             + " ".join(f"({i + 1}) {a.upper()}: {b}" for i, (a, b) in enumerate(CALL_DESIGNER)))
    t.append("THE ACCEPTANCE SEQUENCE, in the order the aircraft is built: "
             + " ".join(f"{a}: {b}" for a, b in ACCEPT_SEQUENCE)
             + f" Every one of the {N_ATP_LE} lines has a number; a line with one number is a one-sided limit.")
    t.append("TWO THINGS THE SHOP CANNOT FIX. The tray's +50 C ground soak (PAY-20) exceeds its case limit in still air with "
             f"the sink and duct as drawn, so it is run with a ground-support fan of at least {install.V_GROUND_FAN_REQ_MS:.1f} m/s on the duct inlet (a ground rule, no aircraft mass); and the weighed aircraft will be {abs(BOM_MASS - MTOW):.2f} kg "
             f"{'heavier' if BOM_MASS > MTOW else 'lighter'} than layer 1's closure, at {DP_FWD} forward strings against layer 1's "
             f"{DP_LAYER1}. Both are the designer's, and both are printed again in the findings.")
    return "\n".join(t)


HANDOVER_TEXT = handover_text()

# ───────────────────────────────────────────────────────────────── 12. delta against the 26E
def _tot(rows, skip=("DELETED",)):
    lo = sum(r["lo"] for r in rows if r["cls"] not in skip)
    hi = sum(r["hi"] for r in rows if r["cls"] not in skip)
    return (lo, hi)


TOOL_LE_TOTAL = _tot(TOOLING_REUSE)
TOOL_26E_TOTAL = (mfg26e.TOOLING_LO, mfg26e.TOOLING_HI)
H_ATP_26E = mfg26e.H_ATP
N_GDT_26E = len(GDT_KEPT) + len(GDT_STRUCK)
N_GDT_LE = len(GDT_LE)
BOM_26E_N = len(mfg26e.BOM)


def _mid(t):
    return 0.5 * (t[0] + t[1])


# (quantity, value_26e, value_26ele, cause): scalars, or (lo, hi) pairs for priced quantities
DELTA_ROWS = [
    ("aircraft mass at the BOM [kg]", mfg26e.BOM_MASS, BOM_MASS,
     "turret and Starlink out; gimbal pylons, DOM, SDR tray, " + f"{N_CELLS_LE}-cell pack in (statement: " + STATEMENT_SOURCE.split(":")[0] + ")"),
    ("drawings in the tree [-]", mfg26e.N_DRAWINGS, N_LE_DWG,
     f"{COUNT['NEW']} new, {COUNT['MODIFIED']} re-issued -1, {COUNT['DELETED']} struck, {COUNT['COMMON']} unchanged"),
    ("BOM lines [-]", BOM_26E_N, len(BOM), "new tray, panel and forward-module lines; turret and Starlink lines struck"),
    ("cells in the pack [-]", mfg26e.N_CELLS, N_CELLS_LE, f"the forward module adds {N_CELLS_LE - mfg26e.N_CELLS} cells"),
    ("acceptance lines [-]", mfg26e.N_ATP, N_ATP_LE, f"{ATP_COUNT['NEW']} new, {ATP_COUNT['RESET']} re-limited, {len(ATP_DELETED)} struck with the turret"),
    ("acceptance hours [h]", H_ATP_26E, H_ATP_LE, "per-line time from the parent's rule, times the longer list"),
    ("GD&T callouts [-]", N_GDT_26E, N_GDT_LE, "turret ring struck; panel, tray, pads, DOM plate, module added"),
    ("tooling, all kept + new [EUR]", TOOL_26E_TOTAL, TOOL_LE_TOTAL, f"moulds and jigs reused; {N_NEW_TOOLS} new tools; turret drill jig struck"),
    ("tooling NRE, new + modified [EUR]", (0.0, 0.0), TOOL_NRE,
     f"{N_NEW_TOOLS} new tools EUR {TOOL_NRE_NEW[0]:,.0f}-{TOOL_NRE_NEW[1]:,.0f} plus rework of {N_MOD_TOOLS} modified tools "
     f"EUR {TOOL_NRE_MOD[0]:,.0f}-{TOOL_NRE_MOD[1]:,.0f} (the parent tooling is paid for)"),
    ("laminating hours, one set [h]", H_LAMINATE_PARENT, H_LAMINATE_LE, "panel, tray and hanger laminates added"),
    ("pack-line hours [h]", mfg26e.H_PACK_LINE, H_PACK_LINE_LE, f"{N_CELLS_LE} cells, not {mfg26e.N_CELLS}; the forward module is built on the same line"),
    ("assembly hours [h]", mfg26e.H_ASSY, H_ASSY_LE, "pylon, panel, tray, SDR and DOM fitting added; turret fitting struck"),
    ("touch hours, first unit [h]", mfg26e.H_T1, H_T1_LE, "sum of the above plus the longer test"),
    ("touch hours, 10th unit [h]", mfg26e.H_10TH, H_10TH_LE, "parent learning-curve rules"),
    ("build calendar, one unit [d]", DAYS_26E, DAYS_LE, "critical path through the longer test; the forward module is parallel"),
    ("unit cost, first, in-house scope [EUR]", (UNIT_T1_26E[0], UNIT_T1_26E[2]), (UNIT_T1[0], UNIT_T1[2]),
     "the parent's turret and Starlink purchases are out; payload LRUs are furnished and unpriced; cells and motor "
     f"re-based to {EURUSD_ECB:.4f} USD/EUR ({FX_DELTA_T1[1]:+,.0f} EUR mid; the 26E column is at the parent's {EUR_USD_PARENT:.4f})"),
    ("unit cost, lot-of-10 average [EUR]", (UNIT_LOT_26E[0], UNIT_LOT_26E[2]), (UNIT_LOT_AVG[0], UNIT_LOT_AVG[2]), "same, with the parent's learning rules"),
    ("qualification [EUR]", (mfg26e.QUAL_LO, mfg26e.QUAL_HI), QUAL_LE, "recovery, pack and structure tests carried; PAY/FM lines added"),
    ("engineering [EUR]", (mfg26e.ENG_LO, mfg26e.ENG_HI), ENG_LE, "drawing work over the re-issued and new sheets"),
]

# the aircraft's own numbers, for the summary
DELTA_MASS_KG = BOM_MASS - mfg26e.BOM_MASS
DELTA_MASS_VS_L1_KG = BOM_MASS - MTOW

# ───────────────────────────────────────────────────────────────── 13. requirements
def _req(n, text, accept, value, passed):
    return {"id": f"R-mfg-LE-{n}", "text": text, "accept": accept, "value": value, "ok": bool(passed)}


def _in_hand(key):
    return " ".join(key.lower().split()) in " ".join(HANDOVER_TEXT.lower().split())


MIN_REUSE_MASS = 0.80
MAX_DAYS_RATIO = 1.15
STACK_LIST = (("module width", STACK_W), ("module length", STACK_L), ("panel flush", STACK_FLUSH),
              ("pad angle", STACK_PAD), ("tray position", STACK_TRAY), ("DOM pad", STACK_DOM))
STACK_MARGIN_MIN = min(s["worst"] for _n, s in STACK_LIST)
N_FURN_PRICED = sum(1 for r in BOM if r["furn"] and (r["lo"] or r["hi"]))
N_UNLABELLED_PN = sum(1 for r in BOM if r["pn"] is not None and r["pn"] not in PN)
REQUIREMENTS = [
    _req(1, "BOM mass equals the composed mass statement, row by row, and so the composed MTOW",
         f"|BOM - statement| <= {WIRE_TOL_KG:g} kg",
         f"{abs(BOM_MASS - MTOW_COMPOSED):.2e} kg", abs(BOM_MASS - MTOW_COMPOSED) <= WIRE_TOL_KG),
    _req(2, "every parent drawing is classified exactly once as COMMON, MODIFIED or DELETED",
         f"{N_PARENT_DWG} drawings, sum of the three classes equals it",
         f"{COUNT['COMMON'] + COUNT['MODIFIED'] + COUNT['DELETED']} of {N_PARENT_DWG}",
         COUNT["COMMON"] + COUNT["MODIFIED"] + COUNT["DELETED"] == N_PARENT_DWG),
    _req(3, "the derivative reuses the 26E airframe: COMMON + MODIFIED share of the LE mass",
         f">= {MIN_REUSE_MASS:.2f}", f"{FRAC_MASS_COMMON_MODIFIED:.3f}", FRAC_MASS_COMMON_MODIFIED >= MIN_REUSE_MASS),
    _req(4, "every new tolerance chain closes at its worst case",
         "worst-case gap > 0 in all six stacks", f"smallest worst-case margin {STACK_MARGIN_MIN * MM * MM:.2f} um", STACK_MARGIN_MIN > 0),
    _req(5, "no priced payload LRU: furnished rows carry interface and mass only",
         "0 furnished rows with a price", f"{N_FURN_PRICED}", N_FURN_PRICED == 0),
    _req(6, "every supplier part number carries a status and a dated basis",
         "0 part numbers without a status row", f"{N_UNLABELLED_PN}", N_UNLABELLED_PN == 0),
    _req(7, "acceptance list: every line has a numeric band, no turret or Starlink line remains",
         f"{N_ATP_LE} lines, lo <= hi", f"{sum(1 for a in ATP_LINES if a['lo'] is not None or a['hi'] is not None)} banded",
         all((a["lo"] is None or a["hi"] is None or a["lo"] <= a["hi"]) for a in ATP_LINES)),
    _req(8, "build calendar for one unit stays within the 26E's by a bounded factor",
         f"<= {MAX_DAYS_RATIO:.2f} x the 26E", f"{DAYS_LE / DAYS_26E:.3f} x", DAYS_LE <= MAX_DAYS_RATIO * DAYS_26E),
    _req(9, "first-unit cost falls against the 26E on the in-house scope (mid)",
         "mid LE < mid 26E", f"{UNIT_T1[1]:,.0f} vs {UNIT_T1_26E[1]:,.0f} EUR", UNIT_T1[1] < UNIT_T1_26E[1]),
    _req(10, "the hand-over text names every call-the-designer number",
         f"{len(CALL_DESIGNER)} items present", f"{sum(1 for c in CALL_DESIGNER if _in_hand(c[0]))} present",
         all(_in_hand(c[0]) for c in CALL_DESIGNER)),
]
REQ_ALL_OK = all(r["ok"] for r in REQUIREMENTS)

# ───────────────────────────────────────────────────────────────── 14. contradictions and findings
def _g(mod, name, default=float("nan")):
    m = SIB.get(mod) if mod in SIB else {"sd": sd, "pd": pd}.get(mod)
    return getattr(m, name, default) if m is not None else default


# (symbol, value here, symbol there, value there, how it was adjudicated); read live, none typed
CONTRADICTIONS = [
    ("lam.M_PANEL", _g("lam", "M_PANEL"), "pd row " + R_PANEL, ROWS_L1[R_PANEL], "lam owns the panel: adopted"),
    ("lam.M_PANEL", _g("lam", "M_PANEL"), "loft.M_PANEL_LOFT", _g("loft", "M_PANEL_LOFT"), "loft sizes from skin area and frame rules; lam from the laminate"),
    ("lam.M_HANGERS", _g("lam", "M_HANGERS"), "install.M_HANGERS", _g("install", "M_HANGERS"), "CFRP hangers (lam) adopted over aluminium"),
    ("install.M_SDR_SINK", _g("install", "M_SDR_SINK"), "pay.M_SINK_ONLY", _g("pay", "M_SINK_ONLY"), "the designed fin stack (install) adopted over pay's class figure"),
    ("sys.HARNESS_LE_KG", _g("sys", "HARNESS_LE_KG"), "pd row " + R_HARN, ROWS_L1[R_HARN], "sys owns the loom; install's nose bus is inside it"),
    ("sd.X_KEEL_BULKHEAD", _g("sd", "X_KEEL_BULKHEAD"), "loft.X_KEEL_BULKHEAD_LOFT", _g("loft", "X_KEEL_BULKHEAD_LOFT"), "jig drawings carry sd's; loft to confirm"),
    ("pay.X_TRAY", _g("pay", "X_TRAY"), "loft.TRAY_STATION", (_g("loft", "TRAY_STATION")[0] if isinstance(_g("loft", "TRAY_STATION"), tuple) else _g("loft", "TRAY_STATION")), "the tray tolerance chain carries the difference"),
    ("sys.V_BUS_LOW_LOADED_V", _g("sys", "V_BUS_LOW_LOADED_V"), "pay.V_BUS_CUT_SOFT", _g("pay", "V_BUS_CUT_SOFT"), "ATP bus-sag line uses sys; pay's cut-out sits above it"),
    ("BOM mass (composed)", BOM_MASS, "pd.MTOW", MTOW, "layer 1's closure moves when the owners' figures are composed"),
]
if not FALLBACK:
    CONTRADICTIONS += [
        ("pd.DP_NOSE (forward strings)", DP_LAYER1, "mass.STRINGS_COMPOSED", DP_FWD, "the BOM follows the composed statement"),
        ("pd.T_ONSTATION (h)", _g("pd", "T_ONSTATION"), "mass.T_ONSTATION_COMPOSED", mass.T_ONSTATION_COMPOSED,
         "mass: the number F.7LE should carry"),
        ("sd.M_FWD_TRAY (kg)", _g("sd", "M_FWD_TRAY"), "tray hung mass at the statement's strings", M_FWD_MODULE + sum(
            r["kg"] for r in BOM if r["row"] == R_SDR),
         "sd loaded the 4-string tray; its load case is conservative here"),
        ("loft.X_KEEL_BULKHEAD_LOFT (m)", _g("loft", "X_KEEL_BULKHEAD_LOFT"), "keel station at the statement's layout",
         X_KEEL_FWD, "no re-stationing at this string count" if not RESTATIONED else "re-stationed"),
    ]
GROUND_SILENT_OK = _g("install", "GROUND_SILENT_OK", None)
GROUND_FAN_OK = _g("install", "GROUND_FAN_OK", None)
OPEN_ISSUES = [
    ("install.GROUND_FAN_OK", GROUND_FAN_OK,
     "the tray case exceeds its limit hot-soaked in silent ground standby in still air (install.GROUND_SILENT_OK is False); ATP line PAY-20 is run with a "
     "ground-support fan on the duct inlet, and the aircraft is not left powered in still air at the hot limit: a ground rule for the operator"),
]

PARENT_API_FINDINGS = [
    "mfg26e computes every table at import and atp_lines() takes no parameters, so the LE acceptance list is re-derived here from the parent's rows by id rather than by call.",
    "mfg26e.drawing_tree() returns a fixed list: it cannot be extended by call, so the LE tree is the parent's list plus the classification tables here.",
    "mfg26e.cost_split() reads module-level hours, so the LE cost is rebuilt here with the parent's rates and learning exponents imported.",
    "mfg26e mould cost rules have no floor: a small insert prices at near zero, so the new-tooling rows here carry a stated minimum (TOOL_MIN_EUR, ASSUMED).",
    "the parent prices the suspension line, riser and bridle at zero inside the canopy row, so those lines show no cost of their own.",
]
UPSTREAM_FINDINGS = [
    f"mass: pd.MASS_ITEMS is replaced row by row by the statement (MASS_DELTAS); the sum differs from layer 1's MTOW by {DELTA_MASS_VS_L1_KG:+.3f} kg.",
    (f"mass fits {DP_FWD} forward strings where layer 1 fits {DP_LAYER1}; pay, sd, lam, install and loft sized the tray and module at "
     f"{DP_LAYER1}, so their tray loads, stations and tray-structure sizes are conservative or off-station here (pay.X_TRAY against "
     f"the tray at {(PAIR['tray'][0] + PAIR['tray'][1]) / 2 * MM:.0f} mm centre); they should be re-run at {DP_FWD}.") if (not FALLBACK and DP_FWD != DP_LAYER1) else
    "no composed statement was available: the BOM is at layer 1's forward strings.",
    "loft: its pod mass delta is not adopted here (lam's laminate rules own the pod).",
    "install.GROUND_SILENT_OK is False in still air; install.GROUND_FAN_OK is the ground-support-fan remedy: see OPEN_ISSUES.",
    f"sd and loft keel-bulkhead stations differ by {abs(_g('loft', 'X_KEEL_BULKHEAD_LOFT') - _g('sd', 'X_KEEL_BULKHEAD')) * MM:.0f} mm; the jig carries sd's value.",
]

# ───────────────────────────────────────────────────────────────── 15. reports
def _t(s, n):
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "~"


def _rng(t, unit=""):
    return f"{t[0]:,.0f}-{t[1]:,.0f}{unit}" if isinstance(t, tuple) else f"{t:,.2f}{unit}"


def _num(v):
    if isinstance(v, tuple):
        return f"{v[0]:,.0f}-{v[1]:,.0f}"
    if isinstance(v, int):
        return f"{v:,d}"
    return f"{v:,.2f}"


def header_report():
    head("26E-LE MANUFACTURING PACKAGE: header")
    para("Hand-over of the 26E-LE build to a composite shop that has not seen the 26E. Frozen parent: fischer26e_mfg.py "
         "(reused by call). Layers: 1 fischer26ele_pd, 2 fischer26ele_sd, 3 the wave-1 owners, then fcs and mass.")
    say(f"  siblings found   : {', '.join(FOUND) if FOUND else 'none'}")
    say(f"  siblings missing : {', '.join(MISSING) if MISSING else 'none'}")
    say(f"  fcs              : {'FOUND' if SIB.get('fcs') is not None else 'NOT FOUND (not needed for the build)'}")
    say(f"  mass             : {'FOUND' if MASS_FOUND else 'NOT FOUND'}")
    say("  MASS STATEMENT SOURCE: " + STATEMENT_SOURCE)
    if FALLBACK:
        say("  *** FALLBACK IN USE: the BOM is wired to layer 1's rows with the owners' figures substituted, NOT to "
            "fischer26ele_mass. ***")
    say(f"  BOM mass {BOM_MASS:.4f} kg = make {BOM_MAKE_MASS:.4f} + furnished {BOM_FURNISHED_MASS:.4f}; "
        f"statement {MTOW_COMPOSED:.4f} kg; layer 1 MTOW {MTOW:.4f} kg")


def mass_report():
    head("1. MASS: the BOM against the statement it is wired to")
    say(f"  'layer 1' here is pd.MASS_ITEMS as published: {DP_LAYER1} forward strings, {MTOW:.3f} kg"
        + (f" (fischer26ele_mass's 'layer 1' column is the same rows at its {DP_FWD} strings, {mass.L1_AT_ADOPTED:.3f} kg)."
           if not FALLBACK else "."))
    say(f"  {'row (pd.MASS_ITEMS name)':<41}{'layer 1':>9}{'now':>9}{'delta':>9}  basis")
    for name, k1, k2, d, basis in MASS_DELTAS:
        say(f"  {_t(name, 40):<41}{k1:>9.4f}{k2:>9.4f}{d:>+9.4f}  {_t(basis, 28)}")
    say(f"  {'sum':<41}{sum(m[1] for m in MASS_DELTAS):>9.4f}{sum(m[2] for m in MASS_DELTAS):>9.4f}"
        f"{sum(m[3] for m in MASS_DELTAS):>+9.4f}")
    say("  wiring residual per row (kg moved onto the balancing part of the row), largest first:")
    for name, v in sorted(WIRE_RESIDUAL.items(), key=lambda kv: -abs(kv[1]))[:5]:
        say(f"    {_t(name, 50):<52}{v:>+12.3e}")
    say(f"  forward pack module {M_FWD_MODULE:.4f} kg; main pack {M_PACK_MAIN:.4f} kg; tray assembly {M_TRAY_ASSY:.4f} kg")


def tree_report():
    head("2. DRAWING TREE: the 26E drawings, classified, and the new ones")
    say(f"  parent drawings {N_PARENT_DWG}; LE drawings {N_LE_DWG}; parts {N_LE_PARTS}")
    say("  class      all drawings   parts")
    for c in ("COMMON", "MODIFIED", "DELETED", "NEW"):
        say(f"  {c:<10}{COUNT[c]:>12}{COUNT_PARTS[c]:>8}   mass {MASS_BY_CLASS.get(c, 0.0):>8.3f} kg")
    say(f"  share of LE mass that is COMMON or MODIFIED: {FRAC_MASS_COMMON_MODIFIED:.3f}; "
        f"COMMON by part count {FRAC_COUNT_PARTS:.3f}")
    say("  MODIFIED, DELETED and NEW (COMMON drawings keep their frozen numbers and are in COMMON_PARTS):")
    for r in DELTA_TREE:
        if r["cls"] in ("MODIFIED", "DELETED", "NEW"):
            say(f"    {r['cls'][:3]} {r['dwg']:<11}{_t(r.get('le') or '-', 11):<12}{_t(r['name'] if r['cls'] == 'NEW' else r['why'], 62)}")


def bom_report():
    head("3. BILL OF MATERIAL: every line, mass, class, supplier identity and price band")
    say("  status: CITED price from a dated page; SERIES catalogue family; QUOTE no catalogue part; RAW stock;")
    say("  PRINT service bureau; FURNISHED by the integrator (interface and mass only, no price).")
    say("  kg is the line total (qty included).")
    say(f"  prices ASSUMED unless the status column says CITED; price date {PN_DATE}; EUR; USD at {EURUSD_ECB:.4f} USD/EUR ({EURUSD_ECB_SRC}).")
    say(f"  {'id':<11}{'qty':>3}{'kg':>8} {'cls':<4} {'grp':<9}{'status':<10}{'price EUR lo-hi':>16}  name")
    for r in BOM:
        st = PN[r["pn"]][0] if r["pn"] in PN else "-"
        price = "furnished" if r["furn"] else f"{r['lo']:,.0f}-{r['hi']:,.0f}"
        say(f"  {r['id']:<11}{r['qty']:>3}{r['kg']:>8.3f} {r['cls'][:3]:<4} {_t(r['grp'], 8):<9}{st:<10}{price:>16}  "
            f"{_t(r['name'], 38)}")
    say(f"  total {len(BOM)} lines, {BOM_MASS:.3f} kg")
    say(f"  FX re-base (cells, motor: EUR = USD source / {EURUSD_ECB:.4f}; parent column at {EUR_USD_PARENT:.4f}, x{FX_REBASE:.5f}):")
    say(f"  {'id':<11}{'qty':>4}{'parent EUR lo-hi':>20}{'re-based EUR lo-hi':>22}{'delta EUR lo/hi':>20}")
    for r in FX_ROWS:
        say(f"  {r['id']:<11}{r['qty']:>4}{r['lo_par']:>10,.1f}-{r['hi_par']:<9,.1f}{r['lo']:>12,.1f}-{r['hi']:<9,.1f}"
            f"{r['lo'] - r['lo_par']:>+10,.1f}/{r['hi'] - r['hi_par']:<+9,.1f}")
    for lab, t in (("cell pack", FX_PACK), ("motor", FX_MOTOR)):
        say(f"  {lab:<15}{t[0]:>10,.1f}-{t[1]:<9,.1f}{t[2]:>12,.1f}-{t[3]:<9,.1f}{t[2] - t[0]:>+10,.1f}/{t[3] - t[1]:<+9,.1f}")
    say(f"  every other parent price is a native-EUR band (ASSUMED or EUR-quoted) and is not re-based.")
    if STAB_COST_TXT:
        say(f"  {STAB_COST_TXT}.")


def pn_report():
    head("4. SUPPLIER IDENTITIES: what each status means and where the price comes from")
    used = sorted(set(r["pn"] for r in BOM if r["pn"] in PN))
    for k in used:
        st, ident, lo, hi, basis = PN[k]
        say(f"  {k:<12}{st:<10}{_t(ident, 74)}")
        say(f"  {'':<22}price: {_t(basis, 66)}")
    say("  identity read on a dated page (no price taken from it):")
    for k, v in PN_CHECKED.items():
        para(f"    {k:<10}{v}")
    say(f"  CITED prices in this file: P45B USD {mfg26e.P45B_USD} (18650batterystore.com, 2026-09-27) and the "
        f"T-Motor U11 II USD {mfg26e.MOTOR_USD} (irlock.com, 2026-09-27), both read from the parent and converted "
        f"here at {EURUSD_ECB:.4f} (P45B EUR {P45B_EUR_ECB:.3f}, U11 II EUR {U11_EUR_ECB[0]:.2f}; the parent's "
        f"{mfg26e.P45B_EUR:.3f} and {mfg26e.U11_EUR[0]:.2f} at {EUR_USD_PARENT:.4f}).")


def tooling_report():
    head("5. TOOLING: reused, modified, struck and new")
    say(f"  {'class':<9}{'qty':>3} {'group':<8}{'EUR lo-hi':>17}  tool")
    for t in TOOLING_REUSE:
        say(f"  {t['cls']:<9}{t['qty']:>3} {_t(t['group'], 8):<8}{t['lo']:>8,.0f}-{t['hi']:<8,.0f}  {_t(t['name'], 52)}")
    for c, (lo, hi) in TOOL_SUM.items():
        say(f"  {c:<9} total EUR {lo:,.0f}-{hi:,.0f}")
    say(f"  tooling NRE {TOOL_NRE_TXT}; same tools from scratch EUR "
        f"{TOOL_SCRATCH[0]:,.0f}-{TOOL_SCRATCH[1]:,.0f}; {N_NEW_TOOLS} new tools, {H_TOOL_MAKE:.0f} h to make.")


def hours_report():
    head("6. HOURS AND THE BUILD SEQUENCE")
    say(f"  {'group':<22}{'hours':>9}")
    for g, h in H_GROUP_LE.items():
        say(f"  {g:<22}{h:>9.1f}")
    say(f"  touch hours: first {H_T1_LE:.1f} h, tenth {H_10TH_LE:.1f} h; pack line {H_PACK_LINE_LE:.1f} h "
        f"(elapsed {H_PACK_ELAPSED_LE:.1f} h); laminating {H_LAMINATE_LE:.1f} h; assembly {H_ASSY_LE:.1f} h")
    say(f"  critical path {DAYS_LE:.2f} working days at {WORK_H_DAY:.0f} h and {CREW_ASSY} on the bench "
        f"(the 26E: {DAYS_26E:.2f})")
    say(f"  {'op':<5}{'days':>6}{'start':>7}{'end':>7}{'slack':>7} crit  work")
    for i, nm, d, es, ef, ls, sl, cr, kind in CPM_LE:
        say(f"  {i:<5}{d:>6.2f}{es:>7.2f}{ef:>7.2f}{sl:>7.2f} {'*' if cr else ' ':<5} {_t(nm, 58)}")


def gdt_report():
    head("7. GD&T AND TOLERANCE STACKS")
    say(f"  {len(GDT_LE)} callouts ({len(GDT_KEPT)} kept from the 26E, {len(GDT_NEW)} new; the turret ring is struck).")
    for it, feat, kind, val, why in GDT_LE:
        say(f"  {_t(it, 18):<19}{_t(feat, 30):<31}{_t(kind, 36)}")
        say(f"    {_t(val, 90)}")
    say("  stacks: available less the nominals; worst case subtracts every tolerance; RSS in root-sum-square.")
    say(f"  {'chain':<16}{'avail mm':>10}{'nominal':>10}{'worst':>10}{'RSS':>10}  closes")
    for n, s in STACK_LIST:
        say(f"  {n:<16}{s['avail'] * MM:>10.3f}{s['nominal'] * MM:>10.3f}{s['worst'] * MM:>10.3f}"
            f"{s['rss'] * MM:>10.3f}  {'yes' if s['worst'] > 0 else 'NO'}")
    say(f"  tray station allowance {TRAY_X_ALLOW * MM:.1f} mm against the pay CG tolerance of {PAY_TRAY_CG_TOL * MM:.1f} mm "
        f"(pay R-pay-LE-1); pad angle budget {PAD_ANGLE_BUDGET:.2f} deg; the DOM pad stack closes by "
        f"{STACK_DOM['worst'] * MM * MM:.1f} um.")


def atp_report():
    head("8. ACCEPTANCE TEST: every line, with its limits")
    say(f"  {N_ATP_LE} lines: {ATP_COUNT['COMMON']} unchanged, {ATP_COUNT['RESET']} re-limited, {ATP_COUNT['NEW']} new; "
        f"{H_ATP_LE:.1f} h. A line with one number is a one-sided limit.")
    say(f"  {'id':<8}{'lo':>10}{'hi':>10} {'unit':<6}{'cls':<6}item")
    for a in ATP_LINES:
        lo = "-" if a["lo"] is None else f"{a['lo']:.4g}"
        hi = "-" if a["hi"] is None else f"{a['hi']:.4g}"
        say(f"  {a['id']:<8}{lo:>10}{hi:>10} {_t(a['unit'], 5):<6}{a['cls'][:5]:<6}{_t(a['item'], 56)}")


def cost_report():
    head("9. COST: ROM, in-house scope (furnished payload LRUs carry no price)")
    say(f"  {'group':<20}{'bought lo-hi':>16}{'hours':>8}{'total lo-hi EUR':>22}")
    for g, c in COST_LE.items():
        say(f"  {g:<20}{c['bought'][0]:>7,.0f}-{c['bought'][2]:<8,.0f}{c['hours']:>8.1f}"
            f"{c['total'][0]:>10,.0f}-{c['total'][2]:<11,.0f}")
    for lab, t in (("first unit", UNIT_T1), ("lot-of-10 average", UNIT_LOT_AVG), ("tenth unit", UNIT_10TH)):
        say(f"  {lab:<20}EUR {t[0]:,.0f} / {t[1]:,.0f} / {t[2]:,.0f}  (lo / mid / hi)  USD mid {usd(t[1]):,.0f}")
    say(f"  against the 26E first unit EUR {UNIT_T1_26E[0]:,.0f} / {UNIT_T1_26E[1]:,.0f} / {UNIT_T1_26E[2]:,.0f}: "
        f"change {DELTA_T1[1]:+,.0f} mid. The 26E bought its turret and Starlink; the LE's payload is furnished.")
    say(f"  FX re-base of cells + motor to {EURUSD_ECB:.4f}: first unit {FX_DELTA_T1[0]:+,.0f} / {FX_DELTA_T1[1]:+,.0f} / "
        f"{FX_DELTA_T1[2]:+,.0f} EUR (at the parent's {EUR_USD_PARENT:.4f}: {UNIT_T1_PARFX[0]:,.0f} / {UNIT_T1_PARFX[1]:,.0f} / "
        f"{UNIT_T1_PARFX[2]:,.0f}); lot-of-10 average {FX_DELTA_LOT[1]:+,.0f} mid. The 26E column stays the parent's frozen "
        f"figures at {EUR_USD_PARENT:.4f}, so {FX_DELTA_T1[1]:+,.0f} of the mid change is currency, not design.")
    say(f"  P45B at its regular USD {P45B_USD_REGULAR:.2f} (+{P45B_REG_FRAC:.0%} on the cell band): first unit mid "
        f"{P45B_REG_DT1:+,.0f} EUR ({P45B_REG_DT1 / UNIT_T1[1]:+.1%}). Information only: a low-cost part, the builder "
        "sources it at the best available price, no design action (owner ruling 2026-10-06).")
    say(f"  NRE of the derivative EUR {NRE_DELTA[0]:,.0f}-{NRE_DELTA[1]:,.0f} (from scratch {NRE_SCRATCH[0]:,.0f}-"
        f"{NRE_SCRATCH[1]:,.0f}); qualification EUR {QUAL_LE[0]:,.0f}-{QUAL_LE[1]:,.0f}.")
    say("  lot of 10, all-in per unit, derivative EUR "
        f"{LOT_PER_UNIT_DELTA[0]:,.0f}-{LOT_PER_UNIT_DELTA[1]:,.0f}; from scratch {LOT_PER_UNIT_SCRATCH[0]:,.0f}-"
        f"{LOT_PER_UNIT_SCRATCH[1]:,.0f}.")
    say("  FURNISHED rows (interface and mass only):")
    for i, nm, q, kg in FURNISHED_BY_ROW:
        say(f"    {i:<11}{q:>2} x {kg:>7.3f} kg  {_t(nm, 66)}")


def handover_report():
    head("10. HAND-OVER: what the shop reads first")
    for block in HANDOVER_TEXT.split("\n"):
        if block.strip():
            para(block)
            say()


def delta_report():
    head("11. DELTA AGAINST THE 26E")
    say(f"  {'quantity':<38}{'26E':>19}{'26E-LE':>19}")
    for q, a, b, cause in DELTA_ROWS:
        say(f"  {_t(q, 37):<38}{_num(a):>19}{_num(b):>19}")
        say(f"      cause: {cause}")


def req_report():
    head("12. REQUIREMENTS")
    for r in REQUIREMENTS:
        say(f"  {r['id']}  {'PASS' if r['ok'] else 'FAIL'}  {r['text']}")
        say(f"      acceptance: {r['accept']};  value: {r['value']}")


def findings_report():
    head("13. FINDINGS")
    say("  numbers that contradict layers 1-2 or a sibling (symbol, value; symbol, value; how settled):")
    for a, va, b, vb, how in CONTRADICTIONS:
        say(f"    {a} = {va:.4g}  vs  {b} = {vb:.4g}: {how}")
    say("  OPEN ISSUE (the aircraft, not the shop):")
    for a, v, txt in OPEN_ISSUES:
        say(f"    {a} = {v}: {txt}")
    say("  PARENT-API FINDING:")
    for f in PARENT_API_FINDINGS:
        para("    - " + f)
    say("  UPSTREAM FINDING:")
    for f in UPSTREAM_FINDINGS:
        para("    - " + f)

# ───────────────────────────────────────────────────────────────── 16. assumptions
ASSUMPTIONS = [
    "Prices not cited are ASSUMED: every supplier band in PN (price basis column), FASTENER_QT_EUR, ENCL_EUR, "
    "SINK_EUR, DUCT_EUR, ADAPTER_EUR, BOLT_TRAY_EUR, FUSE_NOSE_EUR, FILM_TRAY_EUR, CIRC_EUR, SMA_EUR, XT_EUR, KEYED_EUR. "
    f"Only the cell and motor prices are CITED (read from the parent, in USD); this file converts them at EURUSD_ECB "
    f"{EURUSD_ECB:.4f} ({EURUSD_ECB_DATE}, ASSUMED until the ECB sheet is refreshed), not the parent's {EUR_USD_PARENT:.4f}; "
    f"price date {PN_DATE}.",
    "Payload LRUs (mast gimbals, DOM, SDR core internals) are INTEGRATOR-FURNISHED: interface and mass only, no price; "
    "the unit cost here is the in-house scope.",
    f"New tooling costs follow the parent's rate rules with a floor TOOL_MIN_EUR {TOOL_MIN_EUR}; modified tooling carries "
    f"TOOL_MOD_FRAC {TOOL_MOD_FRAC} of the tool's cost; labour share of tooling {TOOL_LABOUR_SHARE}.",
    f"Fit and build hours for the new work (PANEL_FIT_H {PANEL_FIT_H}, TRAY_FIT_H {TRAY_FIT_H}, SDR_BUILD_H {SDR_BUILD_H}, "
    f"PYLON_FIT_H {PYLON_FIT_H}, DOM_FIT_H {DOM_FIT_H}) are ASSUMED; the forward module's fixed share is FWD_FIXED_FRAC "
    f"{FWD_FIXED_FRAC}.",
    f"Shift model: WORK_H_DAY {WORK_H_DAY} h, CREW_ASSY {CREW_ASSY}, PAINT_CURE_D {PAINT_CURE_D} d, WEEK_FACTOR "
    f"{WEEK_FACTOR} (calendar per working day).",
    "Shop tolerances for the new parts (panel mould, bond line, jig flush, preload, pad jig angle, adapter, hanger and plate "
    "holes, DOM plate flatness, gasket take-up, well edge, tray box, bulkhead jig, pad location) are ASSUMED class figures; "
    "the stacks in section 7 show which one closes last.",
    "Lead times (LEADS) are ASSUMED weeks until a supplier quotes.",
    "Acceptance hours per line follow the parent's per-line rule; the limits come from the owners' modules by symbol.",
    "The owners' figures are taken as the statement while fischer26ele_mass is absent; once it is present the BOM is wired "
    "to its composed rows and the residual per row is printed.",
    "No payload performance is computed here: gain, pattern, EIRP, J/S, ranges, accuracies, pointing, tracking and employment "
    "are cited by ledger key where the page needs them (CITED F.7A).",
]

# ───────────────────────────────────────────────────────────────── 17. self-check
MAX_RESIDUAL_KG = 0.05 * MTOW          # a wiring residual above 5 % of the aircraft is a wrong row, not a rounding
MASS_TOL_KG = WIRE_TOL_KG


def ok(cond, msg):
    if not cond:
        raise AssertionError(msg)


def _finite(x):
    return isinstance(x, (int, float)) and math.isfinite(x)


def selfcheck():
    """Closure of the mass wiring, classification, bands, stacks, costs and the printed width."""
    # mass wiring
    ok(abs(BOM_MASS - sum(r["kg"] for r in BOM)) < WIRE_TOL_KG, "BOM mass is its own sum")
    ok(abs(BOM_MASS - MTOW_COMPOSED) <= WIRE_TOL_KG, "BOM mass equals the composed statement")
    ok(abs(sum(ROWS_COMPOSED.values()) - MTOW_COMPOSED) <= WIRE_TOL_KG, "the statement rows sum to the composed mass")
    for name, v in WIRE_RESIDUAL.items():
        ok(abs(v) <= MAX_RESIDUAL_KG, f"residual on row {name} is bounded")
    if not FALLBACK:
        ok(abs(BOM_MASS - mass.MTOW_COMPOSED) <= MASS_TOL_KG, "BOM mass equals mass.MTOW_COMPOSED")
    else:
        ok(abs(BOM_MASS - sum(ROWS_OWNERS.values())) <= WIRE_TOL_KG, "fallback: BOM equals the owners' rows")
    ok(abs(BOM_MASS - MTOW) < 0.05 * MTOW, "BOM within 5 % of layer 1's MTOW (an order-of-magnitude guard)")
    # classification
    dwgs = [r["dwg"] for r in CLASSIFIED]
    ok(len(dwgs) == len(set(dwgs)) == N_PARENT_DWG, "every parent drawing is classified exactly once")
    ok(set(dwgs) == {d[0] for d in mfg26e.drawing_tree()}, "classified set equals the parent's tree")
    ok(sum(COUNT[c] for c in ("COMMON", "MODIFIED", "DELETED")) == N_PARENT_DWG, "classes partition the parent tree")
    ok(0.0 <= FRAC_COUNT_ALL <= 1.0 and 0.0 <= FRAC_COUNT_PARTS <= 1.0 and 0.0 <= FRAC_MASS <= 1.0, "fractions in [0,1]")
    ok(all(r["cls"] == "COMMON" for r in COMMON_PARTS), "COMMON_PARTS holds common parts only")
    ok(len({r["id"] for r in BOM}) == len(BOM), "BOM ids are unique")
    # stab: the stiffened pylon base is in the BOM (mass and price) and in the layup hours, once
    if stab is not None:
        r761 = [r for r in BOM if r["id"] == "26ELE-761"][0]
        ok(abs(r761["kg0"] - (lam.M_FUSE_PAIR + stab.DM_ADOPTED)) < 1e-12, "761 carries lam's pair plus stab's plies")
        p761 = [p_ for p_ in PARTS_NEW if p_.dwg == "26ELE-761"][0]
        base761 = mfg26e.Part("26ELE-761", "", "layup table", 2 * lam.N_ADAPTER * lam.ADAPTER_SIDE ** 2, 0.0, p761.bag_m2, 0.0)
        dh = mfg26e.part_hours(p761)["total"] - mfg26e.part_hours(base761)["total"]
        ok(abs(dh - STAB_COST["hours"]) < 1e-9, "the layup hours added to 761 equal stab.variant_cost's")
        ok(r761["lo"] >= ADAPTER_EUR[0] and r761["hi"] >= ADAPTER_EUR[1], "stiffened plate costs no less than lam's")
    ok(all(r["pn"] in PN for r in BOM if r["pn"]), "every BOM part number has a status row")
    ok(all(k in PN for k in PN_CHECKED), "checked identities are PN rows")
    ok(all(PN[r["pn"]][0] == "FURNISHED" for r in BOM if r["furn"]), "furnished rows are marked FURNISHED")
    ok(all(not (r["lo"] or r["hi"]) for r in BOM if r["furn"]), "furnished rows carry no price")
    ok(all(0 <= r["lo"] <= r["hi"] for r in BOM), "price bands ordered")
    # FX re-base: the parent's cell and motor EUR are USD / its rate; ours are the same USD / EURUSD_ECB
    ok(abs(mfg26e.P45B_EUR * EUR_USD_PARENT - mfg26e.P45B_USD) < 1e-9, "parent P45B EUR is USD / parent rate")
    ok(abs(mfg26e.U11_EUR[0] * EUR_USD_PARENT - mfg26e.MOTOR_USD) < 1e-9, "parent U11 EUR is USD / parent rate")
    ok(abs(P45B_EUR_ECB * EURUSD_ECB - mfg26e.P45B_USD) < 1e-9 and abs(U11_EUR_ECB[0] * EURUSD_ECB - mfg26e.MOTOR_USD) < 1e-9,
       "re-based EUR is USD / EURUSD_ECB")
    ok({r["pn"] for r in FX_ROWS} == set(FX_REBASED_PN) and len(FX_ROWS) == 3, "cells (main, forward) and motor re-based")
    ok(all(r["pn"] not in FX_REBASED_PN or "lo_par" in r for r in BOM), "no cell or motor line left at the parent rate")
    for r in FX_ROWS:
        ok(abs(r["lo"] - r["lo_par"] * FX_REBASE) < 1e-6 and abs(r["hi"] - r["hi_par"] * FX_REBASE) < 1e-6,
           f"{r['id']}: re-based band = parent band x {FX_REBASE:.6f}")
    ok(FX_DELTA[0] > 0 and FX_DELTA[1] > 0, "a lower USD/EUR rate (1.1225 < 1.1367) raises the EUR price")
    ok(abs(UNIT_T1[1] - UNIT_T1_PARFX[1] - FX_DELTA_T1[1]) < 1e-6, "unit-cost FX delta closes")
    # the forward module follows the statement's strings (no fixed string or cell count in this file)
    ok(DP_FWD == (loft.ADOPTED["dP"] if FALLBACK else int(mass.STRINGS_COMPOSED)), "forward strings are the statement's")
    ok(CELLS_FWD == DP_FWD * loft.N_CELL_STRING and N_CELLS_LE == mfg26e.N_CELLS + CELLS_FWD, "cell counts follow the strings")
    _fc = [r for r in BOM if r["pn"] == "cell" and r["id"].startswith("26ELE-")]
    ok(len(_fc) == 1 and _fc[0]["qty"] == CELLS_FWD, "26ELE forward cell line buys strings x cells per string")
    ok(P_PACK_LE == mfg26e.P_GROUP + DP_FWD and PACK_LE_TXT == f"12S{P_PACK_LE}P", "joined pack label follows the strings")
    ok(FALLBACK or abs(E_PACK_LE_WH - mass.e_usable(DP_FWD)) < 1e-9, "ATP-22/23 energy is the pack this BOM builds")
    # P45B regular price: information only (owner ruling 2026-10-06)
    ok(abs(P45B_REG_FRAC - (P45B_USD_REGULAR - mfg26e.P45B_USD) / mfg26e.P45B_USD) < 1e-12 and 0.40 < P45B_REG_FRAC < 0.46,
       "P45B regular-price band is the +43 % read at QA")
    ok(P45B_REG_DT1 > 0 and abs(P45B_REG_DT1 - CELL_MID_T1 * P45B_REG_FRAC) < 1e-9, "P45B sensitivity closes on the cell mid")
    # ATP
    for a in ATP_LINES:
        ok(a["lo"] is not None or a["hi"] is not None, f"{a['id']} has a number")
        for v in (a["lo"], a["hi"]):
            ok(v is None or _finite(v), f"{a['id']} is finite")
        ok(a["lo"] is None or a["hi"] is None or a["lo"] <= a["hi"], f"{a['id']} lo <= hi")
    ok(len({a["id"] for a in ATP_LINES}) == N_ATP_LE, "ATP ids unique")
    # tooling, hours, cost
    ok(all(0 <= t["lo"] <= t["hi"] for t in TOOLING_REUSE), "tool bands ordered")
    ok(_finite(H_T1_LE) and H_10TH_LE < H_T1_LE, "learning reduces hours")
    for t in (UNIT_T1, UNIT_LOT_AVG, UNIT_10TH):
        ok(0 < t[0] <= t[1] <= t[2], "unit cost bands positive and ordered")
    ok(UNIT_LOT_AVG[1] < UNIT_T1[1], "the lot average is below the first unit")
    ok(abs(sum(c["total"][1] for c in COST_LE.values()) - UNIT_T1[1]) < 1.0, "groups sum to the unit cost")
    ok(DAYS_LE > 0 and any(r[7] for r in CPM_LE), "a critical path exists")
    # stacks recomputed
    for n, s in STACK_LIST:
        ok(abs(s["gap"] - (s["avail"] - s["nominal"])) < 1e-12, f"{n}: gap is available less nominal")
        ok(s["worst"] > 0, f"{n}: closes at the worst case")
        ok(s["worst"] <= s["rss"] + 1e-12, f"{n}: worst case is not looser than RSS")
    # requirements and deltas
    ok(REQ_ALL_OK, "all requirements pass: " + ", ".join(r["id"] for r in REQUIREMENTS if not r["ok"]))
    ok(all(_finite(v) for q, a, b, c in DELTA_ROWS for v in (a if isinstance(a, tuple) else (a,)) + (b if isinstance(b, tuple) else (b,))),
       "delta rows finite")
    # exports
    ok(isinstance(HANDOVER_TEXT, str) and len(HANDOVER_TEXT) > 2000, "hand-over text present")
    ok(set(("DELTA_TREE", "BOM", "TOOLING_REUSE", "ATP_LINES", "COMMON_PARTS", "HANDOVER_TEXT")) <= set(globals()), "exports")
    return True


# ───────────────────────────────────────────────────────────────── 18. main
def main():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        header_report()
        mass_report()
        tree_report()
        bom_report()
        pn_report()
        tooling_report()
        hours_report()
        gdt_report()
        atp_report()
        cost_report()
        handover_report()
        delta_report()
        req_report()
        findings_report()
        head("14. ASSUMPTIONS")
        for i, a in enumerate(ASSUMPTIONS, 1):
            para(f"  {i:>2}. {a}")
    text = buf.getvalue()
    lines = text.split("\n")
    ok(max(len(x) for x in lines) <= W, "every printed line fits the width")
    low = text.lower()
    ok(" nan" not in low and "inf " not in low and "traceback" not in low, "no nan, inf or traceback in the listing")
    print(text, end="")
    selfcheck()
    head("SELFCHECK")
    say(f"  selfcheck passed: {len(REQUIREMENTS)} requirements, {len(BOM)} BOM lines, {N_ATP_LE} ATP lines; "
        f"statement source: {STATEMENT_SOURCE.split(':')[0]}.")


if __name__ == "__main__":
    main()
