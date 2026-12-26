#!/usr/bin/env python3
"""
Fischer 26-M — CONSOLIDATED WEIGHT, BALANCE AND DESIGN CLOSURE
==============================================================

The module that answers the one question the eight parallel layer-3 analyses
raise and none of them can settle on its own: **does the aircraft still close?**

WHAT THIS IS
------------
A consolidated group weight statement built by IMPORTING every mass each of the
eight parallel layer-3 analyses computed, at the arm each of them specified; the
CG envelope recomputed through layer 2's own release sequence with those masses;
the whole performance chain re-run with every layer-3 correction applied at once;
and a closure loop that asks whether layer 2's spar, its V-n envelope and its
catapult interface are still valid at the mass that results. Where it does not
close, the relocation and the resize that would close it are computed here, by
iteration, rather than asserted.

THE STATEMENT IS A REVISION, NOT A STACK — and that is the whole of section 1a.
Layer 1 has ADOPTED this package. `pd.MASS_ITEMS` no longer carries a three-row
structural budget and no actuation line at all: it carries `lam`'s ply-built
structure, `dyn`'s servos at the wing station, `flutter`'s balance lead on a
100 mm horn, `sys`'s harness and battery, `rec`'s converged recovery system,
`install`'s designed mount and fuel system, and the alternator upgrade this file
invented — all folded into the fourteen row NAMES every downstream module reads,
with the contents stated in each row's note. This file read those rows as though
they were still layer 1's original allowances and carried the same items again
beside them: a kilogramme counted twice, and the second copy of the elevator and
rudder servos carried at the empennage station layer 1's own adoption had already
moved them off. That is the cross-audit's finding B3 arriving from the other
side, and subtracting the kilogramme would have fixed the instance and left the
class alive. Section 1a fixes the class: this file DECOMPOSES layer 1's rows into
the parts layer 3 owns and the residual layer 1 still owns — every one built from
a `pd` symbol, so the decomposition moves when layer 1 moves — carries each part
exactly once, and `selfcheck()` asserts that the composed statement with every
layer-3 revision set to zero reproduces `pd.MTOW`, `sd.CG_FWD` and `sd.CG_AFT`
exactly. The next upstream adoption that changes what a row contains stops this
file rather than being published as growth.

It also settles the one direct numerical conflict left in the package, the LOADED
DRAG POLAR: layer 1 computes a markedly lower CD0 than this file used to publish,
and layer 1 is right. `cav.drag_polar_corrected()` builds its loaded state on
layer 1's `stores=False` branch, which layer 1 has since given an open-bay
penalty and the recess wetted area, so `cav` charges four open cavities on four
bays it then fills with stores — and charges the bay penalty twice again on the
return leg. Section 6, U-4. The mission radius disagreement that section 3 was
written to adjudicate is no longer a conflict at all: `prop`'s mission now closes
at layer 1's DERIVED cruise speed and layer 1 has adopted `prop`'s propeller and
BSFC, so `prop` and `sys` now agree to a few per cent by two unrelated methods.
That is reported as a corroboration, which is what it is.

WHAT THIS IS NOT
----------------
Not a weighed weight statement. Every mass here is either a layer-3 module's
bottom-up calculation from an assumed material and layout, a layer-1 allocation
that no module has yet replaced, or an allocation made in this file and labelled
as one. The `basis` column on every line says which. Nothing has been on a scale,
and the growth-control plan in section 5 exists precisely because the difference
between a computed mass and a weighed one is where light aircraft die.

Not a redesign either. This file changes no geometry, no material and no arm in
layers 1-2. Where the closure fails it states the fix, sizes it, and leaves the
change to the layer that owns it — which is why the residual wing-station shift
section 2b sizes is written up as a requirement on layer 1 and not taken here.

METHOD AND SOURCES
------------------
* Every mass and every corrected coefficient is taken from the function in the
  module that computes it, and every line of the statement names the layer-1 PART
  it supersedes, so the revision is visible item by item.
* CG bookkeeping is layer 2's `_cg_envelope()` state list — the same five states,
  the same aft-pair-first release order — so the answers are directly comparable.
  `selfcheck()` asserts that with layer-1 masses this file reproduces
  `sd.CG_FWD` and `sd.CG_AFT` to machine precision before any revision is applied.
* The neutral point is evaluated at BOTH ends of the band the package publishes —
  layer 2's handbook downwash gradient and `cav`'s vortex-lattice one — because
  layer 1 sizes its adopted wing shift against the pessimistic end and a verdict
  quoted on the optimistic one would not be comparable with it.
* Gust load factors, spanwise loads and spar criteria are layer 2's own functions
  called at the new mass, not re-derived.
* The mission is integrated out-and-back with the store release at the turn, so
  the return leg is flown on the empty-bay polar rather than on the outbound one.
  Radius is not range/2 when the two legs have different drag, and every radius in
  layers 1-2 and in `prop` and `sys` assumes it is.
* The cruise speed is `pd.V_CRUISE_DESIGN`, which layer 1 DERIVES from its own
  maximum level speed. It is not the 30 m/s layer 1 used to require; the aeroplane
  cannot hold that at the re-baselined mass.
* The resize iterates layer 1's own sizing relations (wing loading, catapult
  energy, tail volume coefficients) to convergence with the structural mass
  growth loop closed.

`io` and `contextlib` are used for one thing only: to call the report functions
of `dyn` and `rec` — which compute the servo specification and the recovery
system on the way to printing them — without their listings landing inside this
one. No other I/O happens here; the page generator does the file writing.
"""
import math
import io
import contextlib

import fischer26m_pd as pd
import fischer26m_sd as sd
import fischer26m_prop as prop
import fischer26m_install as install
import fischer26m_dyn as dyn
import fischer26m_flutter as flut
import fischer26m_cav as cav
import fischer26m_rec as rec
import fischer26m_loft as loft
import fischer26m_sys as sysm

# `lam` (ply-built structural mass) is being written in parallel. If it is on the
# path its wing and empennage masses are PREFERRED over `flutter`'s box build-up,
# because a ply-by-ply schedule is a higher-fidelity statement of the same thing.
# If it is not, `flutter`'s numbers stand and the report says so.
try:                                    # pragma: no cover - depends on sibling module
    import fischer26m_lam as lam
    HAVE_LAM = True
except ImportError:
    lam = None
    HAVE_LAM = False

G0 = pd.G0

# ───────────────────────────────────────────────────── imported design state
S = sd.S
B = sd.B
MAC = pd.MAC
X_MAC_LE = pd.X_MAC_LE
X_QC_MAC = pd.X_QC_MAC
L_TAIL = pd.L_TAIL
CLMAX = sd.CLMAX
MTOW_L1 = sd.MTOW                      # layer 2's recomputed layer-1 MTOW
M_EMPTY_L1 = sd.M_EMPTY
X_NP_L1 = sd.neutral_point()[0]
SM_GATE_LO, SM_GATE_HI = 0.05, 0.35    # layer 2's own verdict band, stability_report()

# The reference area every aerodynamic coefficient in this file is taken on. It
# is layer 1's, and it is a one-element list rather than a constant only so that
# the resize in section 4b can substitute a larger wing for the duration of one
# `with` block. `selfcheck()` asserts _SREF[0] is pd.S_REF outside such a block.
_SREF = [sd.S]


def _quiet(fn, *a, **kw):
    """Run a module's report function for its RETURN VALUE, not its listing."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        return fn(*a, **kw)


def _hdr(n, title, w=92):
    print()
    print("=" * w)
    print(f"{n}. {title}")
    print("=" * w)


def _wrap(text, indent=4, width=92):
    out, line, pad = [], "", " " * indent
    for word in text.split():
        if len(line) + len(word) + 1 > width - indent:
            out.append(pad + line)
            line = word
        else:
            line = word if not line else line + " " + word
    if line:
        out.append(pad + line)
    return out


# ═══════════════════════════════════ 1. WHERE EVERY MASS COMES FROM
# Each block below calls the function in the owning module that COMPUTES the
# mass, caches it, and returns it. Nothing is transcribed.

_CACHE = {}


def servo_spec():
    """`dyn`'s sized servo specification, and the stations it places them at.

    `dyn.servo_report()` computes the specification on the way to printing it and
    returns it; `dyn.electrical_and_mass()` then places the servos and returns the
    aft CG that results. Both are called here for their return values. The two
    stations are `dyn`'s own placement decision, reproduced from its module-level
    geometry so that `selfcheck()` can assert this file lands on `dyn`'s published
    aft CG limit — if the reproduction were wrong, that assert fires.
    """
    if "servo" not in _CACHE:
        cases = _quiet(dyn.modes_report)
        worst = _quiet(dyn.hinge_report)
        spec, _tot, _w = _quiet(dyn.servo_report, worst, cases)
        m_tot, p_avg, p_pk, cg_aft_dyn = _quiet(dyn.electrical_and_mass, spec)
        x_tail = X_QC_MAC + L_TAIL - 0.10      # dyn: elevator/rudder at the empennage
        x_wing = X_MAC_LE + 0.60 * MAC         # dyn: aileron servos in the wing
        _CACHE["servo"] = dict(spec=spec, m_tot=m_tot, p_avg=p_avg, p_peak=p_pk,
                               cg_aft_dyn=cg_aft_dyn, x_tail=x_tail, x_wing=x_wing,
                               k=dyn.INSTALL_FACTOR)
    return _CACHE["servo"]


def recovery_system():
    """`rec`'s itemised recovery system: 13 items, each with the arm rec chose."""
    if "rec" not in _CACHE:
        can = _quiet(rec.canopy_report)
        dep, _geo = _quiet(rec.deployment_report, can)
        bridle = _quiet(rec.bridle_report, can)
        bag = rec.airbag_design(rec.terminal_speed(can["cd_s"]))
        items, m_tot, arm, lam_t = rec.recovery_mass(can, dep, bridle, bag["mass"])
        _CACHE["rec"] = dict(items=items, m=m_tot, arm=arm, can=can, bag=bag)
    return _CACHE["rec"]


def loft_moves():
    """The items `loft`'s packer could not place at layer 1's arm, and where they went.

    `loft.pack()` is a deterministic least-shift placement of every equipment box
    inside the actual loft. Four items do not fit at layer 1's station; the packer
    moves each the least it can, and those are the arms this file uses.
    """
    if "loft" not in _CACHE:
        items, _log = loft.pack(loft.arrangement())
        moved = {it["name"]: (it["x0"], it["x"]) for it in items
                 if it["kind"] == "equipment" and abs(it["x"] - it["x0"]) > 1e-9}
        geo = loft.loft_geometry()
        _CACHE["loft"] = dict(moved=moved, geo=geo,
                              swet_loaded=geo["swet_mesh"],
                              swet_empty=geo["swet_mesh"] + loft.RECESS_NET_SWET,
                              d_eq=geo["d_eq"], l_ref=loft.L_OVERALL)
    return _CACHE["loft"]


def _arm(name, default):
    """layer 1's arm for an item, or loft's if the packer had to move it."""
    mv = loft_moves()["moved"].get(name)
    return default if mv is None else mv[1]


# ── control-surface mass balance, sized on a REALISABLE arm
# `flutter` computes the static unbalance S_beta of each surface from the same
# ply build-up that gives the wing its stiffness, and publishes the balance mass
# needed to null it with the lead in the surface NOSE — an arm of 0.15 of the
# surface chord, which is 14-26 mm here. That arm is what makes the published
# figure enormous: m = S_beta / r, so a 15 mm arm costs four times what a 60 mm
# one does for exactly the same balance. `dyn` publishes a much smaller number
# for the same requirement because it assumes an arm of 0.60 c_f, which is
# further forward than the surface's own nose.
#
# Neither arm is a design. A balance HORN — a lead slug on a short arm ahead of
# the hinge line, inside the fixed-surface cove where there is room and on an
# external streamlined horn where there is not — is standard practice on exactly
# this class of surface, and the arm is then a layout choice.
#
# It WAS a choice made in this file, at 50 mm, and published as fix F2 —
# "lengthen the horns to 100 mm, it is free and it saves 0.59 kg". Layer 1 has
# since ADOPTED F2: `pd.BALANCE_HORN_ARM` is 100 mm and `pd.M_BAL_AIL/ELEV/RUDD`
# are sized on it inside `pd.MASS_ITEMS`. So the arm is no longer this file's
# assumption to make — it is layer 1's adopted layout, and it is IMPORTED. Sizing
# the lead here on a 50 mm arm while layer 1 carries it on a 100 mm one would put
# 0.59 kg of lead into the composed statement that the aeroplane does not have.
BALANCE_ARM = pd.BALANCE_HORN_ARM       # m, layer 1's ADOPTED horn arm (was 0.050
#                                         here, published as fix F2, now upstream)
BALANCE_ARM_F0 = 0.050     # m, the arm this file used to size on — kept so the
#                            value of F2 can be computed rather than remembered


def balance_surfaces():
    """S_beta, the balance mass at BALANCE_ARM, and the cove available, per surface."""
    if "bal" not in _CACHE:
        ht = flut.uniform_box(flut.C_HT, pd.TC_TAIL, flut.B_HT / 2)
        vt = flut.uniform_box(flut.C_VT, pd.TC_TAIL, flut.B_VT)
        y_ail = flut.SEMI * (1.0 - pd.FRAC_AILERON_B / 2)
        rows = []
        for name, n, frac_c, span, chord, x_hinge_abs in (
                ("aileron", 2, pd.FRAC_AILERON_C, pd.FRAC_AILERON_B * flut.SEMI,
                 flut.chord(y_ail), X_MAC_LE + (1.0 - pd.FRAC_AILERON_C) * MAC),
                ("elevator", 1, pd.FRAC_ELEVATOR_C, flut.B_HT, ht["c"],
                 X_QC_MAC + L_TAIL + (0.75 - pd.FRAC_ELEVATOR_C) * ht["c"]),
                ("rudder", 1, pd.FRAC_RUDDER_C, flut.B_VT, vt["c"],
                 X_QC_MAC + L_TAIL + (0.75 - pd.FRAC_RUDDER_C) * vt["c"])):
            s = flut.surface_props(0.0, frac_c, span, chord)
            r_nose = 0.15 * s["c_s"]                    # flutter's in-nose arm
            cove = ((1.0 - frac_c) - flut.X_RS) * chord  # rear spar to hinge line
            rows.append(dict(name=name, n=n, chord=chord, c_s=s["c_s"],
                             m_surf=s["m"], S=s["S"], r_nose=r_nose, cove=cove,
                             m_nose=s["S"] / r_nose,
                             m_horn=s["S"] / BALANCE_ARM,
                             internal=cove >= BALANCE_ARM,
                             x=x_hinge_abs - BALANCE_ARM))
        _CACHE["bal"] = rows
    return _CACHE["bal"]


# ── the alternator upgrade, which this file invented and layer 1 has adopted
# `sys` derives its alternator requirement against layer 1's 250 W and never
# charges the mass of it. Small permanent-magnet aircraft alternators of this
# class run at roughly 300 W/kg of installed rating including the rectifier and
# regulator; the delta mass is that specific power applied to the delta rating.
# ASSUMED specific power — see ASSUMPTIONS.
#
# Layer 1 now carries this line INSIDE its "engine + ignition" row as
# `pd.M_ALTERNATOR_UP`, annotated "the 250->389 W alternator nobody charged".
# The expression below is still the definition — `sys`'s requirement moves and
# this recomputes with it — but it is now a REVISION of a layer-1 line, not an
# addition to the statement. Section 1a is what makes that distinction, and it
# is the reason this file no longer carries the mass twice.
ALT_SPECIFIC_W_PER_KG = 300.0
ALT_MASS_DELTA = (sysm.ALT_REQ_MARGIN - pd.ENG_ELEC_W) / ALT_SPECIFIC_W_PER_KG


# ═══════════════ 1a. WHAT LAYER 1 ALREADY HOLDS — the adoption ledger
#
# THE DEFECT THIS SECTION EXISTS TO KILL.
# ---------------------------------------
# The cross-audit's finding B3 is that five modules each revised layer 1's
# fourteen-row weight statement, each recomputed the CG sweep with its own delta
# alone, and none of them removed the layer-1 allowance it was replacing. That is
# a double-count, and this file was written to compose the deltas ONCE so it
# could not happen.
#
# It happened here anyway, by a new route. Layer 1 has since ADOPTED this
# package: `pd.MASS_ITEMS` no longer carries a three-row structural budget and no
# actuation line at all. It carries `lam`'s ply-built structure, `dyn`'s servos
# at the wing station (fix F1), `flutter`'s balance lead on a 100 mm horn
# (fix F2), `sys`'s harness and battery, `rec`'s converged recovery system,
# `install`'s designed mount and fuel system, and the alternator upgrade this
# file invented — all folded into the fourteen row NAMES that every downstream
# module reads, with the contents stated in each row's note. This file went on
# reading those rows as though they were still layer 1's original allowances and
# then added the same items again beside them. A kilogramme of servo and
# alternator was carried twice, and the second copy of the elevator and rudder
# servos was carried at the empennage — the station layer 1's own adoption of F1
# had already moved them off. `adoption_double_count()` prices it exactly, by
# re-adding the duplicates to the corrected statement and taking the difference;
# there is no remembered number here. Every conclusion downstream of the statement was computed on
# it: the aft-CG verdict, the mission radius, the launch energy, the NTE table.
#
# THE FIX, AND WHY IT IS A CLASS FIX RATHER THAN A PATCH.
# ------------------------------------------------------
# Subtracting that kilogramme would fix this instance and leave the next one
# live. The
# rule that closes the class is: THIS FILE MUST NOT ASSUME WHAT LAYER 1 CONTAINS.
# It must DECOMPOSE layer 1's statement into the parts layer 3 owns and the
# residual layer 1 still owns, using layer 1's OWN published symbols — not a
# guess at what a row name used to mean — and then carry each part exactly once.
#
# `l1_parts()` below does that decomposition. Every part it names is built from a
# `pd` module-level constant, so if layer 1 changes what a row contains the
# decomposition changes with it. Where a row is a rollup of several parts, the
# ones layer 3 owns are subtracted by mass AND by moment and the remainder is
# layer 1's own content, derived rather than retyped. `selfcheck()` then asserts
# four things, any one of which fires loudly if this drifts again:
#
#   (1) every part of every decomposed row sums back to that row's mass and its
#       moment-weighted arm, so the decomposition cannot be wrong about layer 1;
#   (2) every derived residual equals the `pd` constant that names it;
#   (3) every row of `pd.MASS_ITEMS` is claimed by exactly one part list and
#       every part is claimed by at least one line of the composed statement —
#       so a row layer 1 ADDS, or a part this file stops carrying, fails here
#       rather than quietly changing the MTOW;
#   (4) the composed statement with every layer-3 revision set to zero
#       reproduces `pd.MTOW`, `sd.CG_FWD` and `sd.CG_AFT` exactly. That is the
#       guard the package asked for: the composed statement is now a REVISION of
#       layer 1's, and the moment it stops agreeing with layer 1's own total on
#       the null revision, this file stops.
#
# The consequence for the report is that "growth against layer 1" is no longer a
# stack of eight module deltas. Layer 1 has taken those. What is left is the
# residual disagreement between each module's LIVE figure and the value layer 1
# restated from it, which is a much smaller and much more interesting number.

def _l1_row(prefix):
    """(name, mass, arm, note) of the layer-1 statement row starting `prefix`."""
    for n, m, a, note in pd.MASS_ITEMS:
        if n.startswith(prefix):
            return n, m, a, note
    raise KeyError(prefix)


# Rows of `pd.MASS_ITEMS` that are ROLLUPS of more than one item. For each, the
# parts layer 3 owns are named with the `pd` symbol that carries their mass and
# the `pd` symbol that carries their station; the row's remainder is layer 1's
# own content and is derived by subtraction, with the `pd` constant it must equal
# named in `residual_is` so `selfcheck()` can prove the derivation.
#
# Everything here is a reference to a `pd` symbol resolved at call time. There is
# no mass and no arm in this table.
def _l1_rollups():
    bha = pd.BALANCE_HORN_ARM
    x_srv = pd.X_SERVO_WING
    _, _, x_eng, _ = _l1_row("engine + ignition")
    return {
        "wing structure": dict(
            parts=[("aileron servos", pd.M_SERVO_AIL, x_srv),
                   ("aileron balance", pd.M_BAL_AIL, pd.X_HINGE_AIL - bha)],
            residual="wing box", residual_is=pd.WING_BOX_MASS),
        "fuselage structure": dict(
            parts=[("elevator servo", pd.M_SERVO_ELEV, x_srv),
                   ("rudder servo", pd.M_SERVO_RUDD, x_srv)],
            residual="fuselage shell", residual_is=pd.FUSE_STRUCT_MASS),
        "tail surfaces": dict(
            parts=[("elevator balance", pd.M_BAL_ELEV, pd.X_HINGE_ELEV - bha),
                   ("rudder balance", pd.M_BAL_RUDD, pd.X_HINGE_RUDD - bha)],
            residual="empennage + boom", residual_is=pd.TAIL_STRUCT_MASS),
        "engine + ignition": dict(
            parts=[("alternator upgrade", pd.M_ALTERNATOR_UP, x_eng)],
            residual="engine dry", residual_is=pd.ENG_MASS),
        "power system": dict(
            parts=[("harness", pd.M_HARNESS, pd.X_HARNESS)],
            residual="battery + PMU", residual_is=pd.M_BATT_PMU),
    }


# Rows that are a single item: the part key is the row itself.
_L1_SIMPLE = ("engine installation", "propeller + spinner", "fuel system (dry)",
              "fuel (mission)", "avionics + autopilot", "comms + RF mast cluster",
              "recovery (chute+airbag)", "release gear", "catapult shoe")


def l1_parts():
    """Layer 1's statement decomposed into parts, each carried once downstream.

    Returns an ordered dict  key -> dict(m, x, row, adopted, note).  `adopted`
    is True where the part is a layer-3 item layer 1 has folded into one of its
    rows, False where it is layer 1's own remaining content. Nothing here is
    typed: every mass and every arm is a `pd` symbol or is derived from one by
    subtracting the parts around it.
    """
    if "l1p" in _CACHE:
        return _CACHE["l1p"]
    roll = _l1_rollups()
    out, claimed = {}, []
    for prefix, spec in roll.items():
        name, m_row, a_row, note = _l1_row(prefix)
        claimed.append(name)
        m_k = sum(p[1] for p in spec["parts"])
        mom_k = sum(p[1] * p[2] for p in spec["parts"])
        m_res = m_row - m_k
        x_res = (m_row * a_row - mom_k) / m_res
        out[spec["residual"]] = dict(m=m_res, x=x_res, row=name, adopted=False,
                                     note=note, must_equal=spec["residual_is"])
        for k, m_, x_ in spec["parts"]:
            out[k] = dict(m=m_, x=x_, row=name, adopted=True, note=note,
                          must_equal=None)
    for prefix in _L1_SIMPLE:
        name, m_row, a_row, note = _l1_row(prefix)
        claimed.append(name)
        out[name] = dict(m=m_row, x=a_row, row=name, adopted=False, note=note,
                         must_equal=None)
    _CACHE["l1p"] = (out, tuple(claimed))
    return _CACHE["l1p"]


def l1_part(key):
    """(mass, arm) of one layer-1 part. KeyError if layer 1 has stopped carrying it."""
    p = l1_parts()[0][key]
    return p["m"], p["x"]


# name of a composed statement line -> the layer-1 part key it supersedes.
# Several lines may share a key (install's fourteen items against layer 1's two
# rows, rec's thirteen against layer 1's one); the reconciliation sums them.
_L1_OF_LINE = {}
# Lines that have NO layer-1 counterpart at all: content layer 3 adds to the
# aeroplane (today only the identification beacon, handover 2026-10-06 item 4.1).
# Their layer-1 baseline is ZERO, so the adoption guard in `selfcheck()` still
# reproduces `pd.MTOW` exactly with every layer-3 revision set to zero.
_ADDED = set()


def l1_key_of(name):
    statement()
    return _L1_OF_LINE.get(name)


def reconciliation(items=None):
    """Every layer-1 part against what this file carries in its place.

    One row per part: what layer 1 holds, what layer 3 computes now, and the
    revision between them in mass and in moment. The revisions are the ONLY
    growth this file adds to layer 1 — everything else layer 1 has already
    adopted — and they sum by construction to `mtow() - pd.MTOW`.
    """
    items = statement() if items is None else items
    parts, _claimed = l1_parts()
    rows = []
    for key, p in parts.items():
        lines = [r for r in items if _L1_OF_LINE.get(r[1]) == key]
        m3 = sum(r[2] for r in lines)
        mom3 = sum(r[2] * r[3] for r in lines)
        x3 = mom3 / m3 if m3 > 0 else p["x"]
        rows.append(dict(key=key, row=p["row"], adopted=p["adopted"],
                         n=len(lines), m1=p["m"], x1=p["x"], m3=m3, x3=x3,
                         dm=m3 - p["m"], dmom=mom3 - p["m"] * p["x"]))
    for g, n, m, a, src, basis in items:
        if n in _ADDED:
            rows.append(dict(key=n, row="(added in layer 3)", adopted=False, n=1,
                             m1=0.0, x1=a, m3=m, x3=a, dm=m, dmom=m * a))
    return rows


def l1_baseline_items(items=None):
    """The composed statement with every layer-3 revision set to zero.

    Each line is replaced by the layer-1 part it supersedes, at layer 1's mass
    and layer 1's arm, with a shared part split between its lines in proportion
    to the masses they carry so the line structure survives. Summing this must
    give `pd.MTOW`, and running it through this file's CG machinery must give
    `sd.CG_FWD` / `sd.CG_AFT`. `selfcheck()` asserts both: it is the guard that
    fires if the composed statement ever stops agreeing with layer 1's own total.
    """
    items = statement() if items is None else items
    parts, _claimed = l1_parts()
    share = {}
    for key in parts:
        lines = [r for r in items if _L1_OF_LINE.get(r[1]) == key]
        tot = sum(r[2] for r in lines)
        for r in lines:
            share[r[1]] = (key, (r[2] / tot) if tot > 0 else 1.0 / len(lines))
    out = []
    for g, n, m, a, src, basis in items:
        if n in _ADDED:                         # no layer-1 counterpart: zero
            continue
        if n in share:
            key, f = share[n]
            p = parts[key]
            out.append((g, n, p["m"] * f, p["x"], "pd", basis))
        else:                                   # the stores: layer 1's own rows
            out.append((g, n, m, a, src, basis))
    return out


# ═══════════════════════════════ 2. THE GROUP WEIGHT STATEMENT
# Basis codes, used on every line:
#   CALCULATED  a layer-3 module built it bottom-up from geometry and material
#   ESTIMATED   a layer-1 layout estimate that no module has yet replaced
#   ALLOCATED   a budget line made here or in layer 1 with no design behind it
#   CITED       a manufacturer-published figure

GROUPS = ("STRUCTURE", "PROPULSION", "SYSTEMS", "RECOVERY",
          "LAUNCH INTERFACE", "PAYLOAD PROVISIONS", "USEFUL LOAD")


def _l1(name):
    """A layer-1 mass item's (mass, arm), by name prefix."""
    for n, m, a, _ in pd.MASS_ITEMS:
        if n.startswith(name):
            return m, a
    raise KeyError(name)


def structural_masses():
    """Wing and empennage structural mass: `lam` if it exists, else `flutter`.

    `flutter`'s wing build-up already contains one aileron servo per semi-span,
    and `dyn` sizes those servos properly and charges them under flight controls.
    The servo mass is removed here so it is carried exactly once — the single
    double-count in the package, and it only shows up when the two statements are
    put in one table.
    """
    ht = flut.uniform_box(flut.C_HT, pd.TC_TAIL, flut.B_HT / 2)
    vt = flut.uniform_box(flut.C_VT, pd.TC_TAIL, flut.B_VT)
    surf = 2 * ht["mass"] + vt["mass"]
    if HAVE_LAM and hasattr(lam, "wing_mass") and hasattr(lam, "boom_laminate"):
        # `lam` integrates the wing running mass from the ply schedule that
        # carries layer 2's own ultimate root moment, and lays up the boom as a
        # real stack instead of `flutter`'s smearing rule. Both are higher
        # fidelity than `flutter`'s uniform-box build-up, so both are preferred.
        # `lam` does not close a mass on the HT and VT boxes — it sizes their
        # caps and skins but never integrates them — so those two stay on
        # `flutter`. The `source` string names the split.
        fu = lam.fuselage_mass() if hasattr(lam, "fuselage_mass") else None
        return dict(source="lam+flutter", wing=lam.wing_mass()["both"],
                    tail=surf + lam.boom_laminate()["mass"],
                    boom=lam.boom_laminate()["mass"], surf=surf,
                    servo_in_wing=0.0,
                    fuse=(None if fu is None else fu[1]),
                    fuse_items=(None if fu is None else fu[0]),
                    wing_alt=flut.WING_MASS_BU - 2 * flut.SERVO_MASS,
                    boom_alt=flut.boom_props()["mass"])
    return dict(source="flutter", wing=flut.WING_MASS_BU - 2 * flut.SERVO_MASS,
                tail=surf + flut.boom_props()["mass"],
                boom=flut.boom_props()["mass"], surf=surf,
                servo_in_wing=2 * flut.SERVO_MASS, fuse=None, fuse_items=None,
                wing_alt=None, boom_alt=None)


def wing_group_mass(items=None):
    """The WHOLE wing, as layer 2's inertia relief defines it.

    `sd.W_MASS_FRAC` is `pd.WING_STRUCT_MASS / MTOW`, and layer 1 defines
    WING_STRUCT_MASS as the box PLUS the aileron servos PLUS the aileron balance
    lead — everything that hangs on the wing and relieves its own bending. The
    equivalent from this statement is therefore the wing box line plus the two
    lines that follow the wing, not the box alone. Passing the box alone
    understates the relief; this file used to do exactly that.
    """
    items = statement() if items is None else items
    return sum(m for _g, n, m, _a, _s, _b in items if _follows_wing(n))


def statement():
    """The consolidated statement: (group, name, mass kg, arm m, source, basis).

    Every line names the layer-1 PART it supersedes (`l1`), and carries the
    layer-3 figure for that part exactly once. Where layer 1 has adopted a
    layer-3 item — the servos, the balance lead, the alternator, the harness —
    the line below is a REVISION of layer 1's own row and not an addition to it,
    and the arm is layer 1's adopted station rather than the one the layer-3
    module proposed before the adoption. `reconciliation()` prints both sides.
    """
    if "stmt" in _CACHE:
        return _CACHE["stmt"]
    it = []

    def add(g, n, m, a, src, basis, l1):
        it.append((g, n, m, a, src, basis))
        _L1_OF_LINE[n] = l1

    st = structural_masses()
    sv = servo_spec()
    rc = recovery_system()
    bal = balance_surfaces()
    eng_items, fuel_items = install.installation_items()

    # ── STRUCTURE
    add("STRUCTURE", "wing (box, skins, ribs, ailerons)", st["wing"],
        X_MAC_LE + 0.42 * MAC, st["source"], "CALCULATED", "wing box")
    # layer 1's fuselage ROW now also contains the elevator and rudder servos
    # (its fix-F1 adoption). The shell is the row less those two, derived in
    # l1_parts() rather than assumed to be the whole row — that assumption is
    # the defect this section exists to prevent.
    # `lam` now closes a thirteen-item fuselage — shell, frames, keel, cutout
    # longerons and doublers, bay walls, pads, firewall, paint, bondlines — and
    # layer 1 restates its total. Where it is available it is CALCULATED and it
    # is used; where it is not, the row falls back to layer 1's estimate and the
    # basis column says ESTIMATED. `lam` puts no arm on the fuselage, so the
    # station is layer 1's derived shell centroid either way.
    m_fu, a_fu = l1_part("fuselage shell")
    if st["fuse"] is not None:
        add("STRUCTURE", "fuselage shell, frames, keel, firewall",
            st["fuse"], a_fu, "lam", "CALCULATED", "fuselage shell")
    else:
        add("STRUCTURE", "fuselage shell, frames, bay walls", m_fu, a_fu,
            "pd", "ESTIMATED", "fuselage shell")
    add("STRUCTURE", "empennage + tail boom", st["tail"],
        X_QC_MAC + L_TAIL - 0.05, st["source"], "CALCULATED", "empennage + boom")

    # ── PROPULSION
    # and layer 1's engine ROW now also contains the alternator upgrade.
    m_e, a_e = l1_part("engine dry")
    add("PROPULSION", "engine, dry, with ignition", m_e, a_e, "pd", "CITED",
        "engine dry")
    m_p, a_p = _l1("propeller + spinner")
    add("PROPULSION", "propeller + spinner", m_p, a_p, "pd/prop", "ESTIMATED",
        "propeller + spinner")
    for n, m, a in eng_items:
        add("PROPULSION", n, m, a, "install", "CALCULATED", "engine installation")
    for n, m, a in fuel_items:
        add("PROPULSION", n, m, a, "install", "CALCULATED", "fuel system (dry)")

    # ── SYSTEMS
    # F1 IS ADOPTED UPSTREAM. `dyn` sized the elevator and rudder servos and put
    # them at the empennage, and recommended in its own report that they be
    # driven through pushrods from the wing carry-through frame instead. This
    # file priced that as fix F1; layer 1 has taken it and carries both servos at
    # pd.X_SERVO_WING inside its fuselage row. They are carried here at layer 1's
    # station, at `dyn`'s live mass, ONCE. What F1 was worth is now computed by
    # reverting it (see `cg_fix_report`), not by taking it.
    sp = sv["spec"]
    x_srv = pd.X_SERVO_WING
    add("SYSTEMS", "elevator servo, installed",
        sp["elevator"]["mass"] * sv["k"] * sp["elevator"]["n"], x_srv,
        "dyn", "CALCULATED", "elevator servo")
    add("SYSTEMS", "rudder servo, installed",
        sp["rudder"]["mass"] * sv["k"] * sp["rudder"]["n"], x_srv,
        "dyn", "CALCULATED", "rudder servo")
    add("SYSTEMS", "aileron servos, installed",
        sp["aileron"]["mass"] * sv["k"] * sp["aileron"]["n"], sv["x_wing"],
        "dyn", "CALCULATED", "aileron servos")
    for r in bal:
        add("SYSTEMS", f"{r['name']} mass balance ({r['n']})",
            r["n"] * r["m_horn"], r["x"], "flutter", "CALCULATED",
            f"{r['name']} balance")
    # layer 1's avionics line is ALREADY net of the wiring allowance that `sys`'s
    # computed harness replaces — pd.M_AVIONICS is written as 0.950 - 0.150. This
    # file used to subtract the allowance a second time and lose 0.15 kg. The
    # same class of defect as the servos, in the opposite direction.
    m_av, a_av = l1_part("avionics + autopilot")
    add("SYSTEMS", "avionics, autopilot, air data (less wiring)", m_av,
        _arm("avionics + autopilot", a_av), "pd/sys", "ESTIMATED",
        "avionics + autopilot")
    add("SYSTEMS", "electrical harness", sysm.HARNESS_MASS, sysm.HARNESS_X,
        "sys", "CALCULATED", "harness")
    # layer 1's "power system" ROW is the battery pack AND the harness rolled
    # together, so its arm is their joint centroid and is the wrong station for
    # either alone. The battery's own station is pd.X_BATT_PMU, which is where
    # `loft`'s packer put it.
    _, a_pw = l1_part("battery + PMU")
    add("SYSTEMS", "battery pack + PMU, regulators",
        sysm.BATT["pack_mass"] + sysm.PMU_MASS, a_pw,
        "sys", "CALCULATED", "battery + PMU")
    add("SYSTEMS",
        f"alternator upgrade over layer 1's {pd.ENG_ELEC_W:.0f} W",
        ALT_MASS_DELTA, l1_part("alternator upgrade")[1], "mass", "ALLOCATED",
        "alternator upgrade")
    m_rf, a_rf = l1_part("comms + RF mast cluster")
    add("SYSTEMS", "comms + RF mast cluster", m_rf,
        _arm("comms + RF mast cluster", a_rf), "pd/loft", "ESTIMATED",
        "comms + RF mast cluster")
    # IDENTIFICATION BEACON. Layer 1 carries none (handover 2026-10-06, 4.1:
    # fleet-wide fitting), so these lines are ADDITIONS and not revisions: their
    # layer-1 baseline is zero. Masses are ASSUMED in `sys` and say so there.
    for n, m, a in sysm.beacon_items():
        add("SYSTEMS", n, m, a, "sys", "ESTIMATED", None)
        _ADDED.add(n)

    # ── RECOVERY, at LAYER 1's ADOPTED STATION.
    # `rec` places its own items at its own arms and gets a system centroid of
    # about 1.11 m. Layer 1 carries the same converged masses at `loft`'s PACKED
    # stations and gets 1.183 m — 74 mm further aft — and its own note says
    # plainly that the conservative one is used. The aft CG is the binding
    # constraint of this whole file, so taking rec's more forward centroid here
    # would be helping the answer by 74 mm of arm on 3.97 kg. It is not taken.
    # The thirteen items keep their relative spacing and the group is translated
    # so its centroid sits on layer 1's adopted station.
    m_rec_l1, x_rec_l1 = l1_part("recovery (chute+airbag)")
    x_rec_own = sum(m * a for _, m, a in rc["items"]) / rc["m"]
    rec_shift = x_rec_l1 - x_rec_own
    for n, m, a in rc["items"]:
        add("RECOVERY", n, m, a + rec_shift, "rec", "CALCULATED",
            "recovery (chute+airbag)")

    # ── LAUNCH INTERFACE and PAYLOAD PROVISIONS
    m_sh, a_sh = _l1("catapult shoe")
    add("LAUNCH INTERFACE", "shoe, hardpoint, holdback fitting", m_sh, a_sh,
        "pd", "ESTIMATED", "catapult shoe + fittings")
    m_rg, a_rg = _l1("release gear")
    add("PAYLOAD PROVISIONS", "release gear, 4 bays (latches, ejectors)",
        m_rg, a_rg, "pd/cav", "ESTIMATED", "release gear (4 bays)")

    # ── USEFUL LOAD
    add("USEFUL LOAD", "fuel, mission", pd.FUEL_MASS, install.X_FUEL,
        "pd/install", "ALLOCATED", "fuel (mission)")
    for i, a in enumerate(pd.STORE_ARMS, 1):
        add("USEFUL LOAD", f"store {i} ({pd.STORE_MASS:.1f} kg)", pd.STORE_MASS, a,
            "pd/cav", "CITED", None)
    _CACHE["stmt"] = it
    return it


def group_mass(g, items=None):
    return sum(m for gg, _, m, _, _, _ in (items or statement()) if gg == g)


def empty_mass(items=None):
    items = items or statement()
    return sum(m for g, _, m, _, _, _ in items if g != "USEFUL LOAD")


def empty_moment(items=None):
    items = items or statement()
    return sum(m * a for g, _, m, a, _, _ in items if g != "USEFUL LOAD")


def mtow(items=None):
    items = items or statement()
    return sum(m for _, _, m, _, _, _ in items)


def statement_report():
    _hdr(1, "GROUP WEIGHT STATEMENT — every mass from the module that computed it")
    items = statement()
    st = structural_masses()
    print(f"  datum = nose tip, x positive aft.  MAC leading edge at x ="
          f" {X_MAC_LE:.3f} m, MAC {MAC:.3f} m.")
    print(f"  structural mass source: {st['source'].upper()}"
          f"{'  (fischer26m_lam.py present)' if HAVE_LAM else '  (fischer26m_lam.py not present)'}")
    print(f"\n  {'item':<46}{'kg':>7}{'arm m':>8}{'kg.m':>9}  {'src':<13}{'basis':<11}")
    for g in GROUPS:
        rows = [r for r in items if r[0] == g]
        if not rows:
            continue
        print(f"  {g}")
        for _, n, m, a, src, basis in rows:
            print(f"    {n:<44}{m:7.3f}{a:8.3f}{m*a:9.3f}  {src:<13}{basis:<11}")
        gm = sum(r[2] for r in rows)
        gx = sum(r[2] * r[3] for r in rows) / gm
        print(f"    {'— group total':<44}{gm:7.3f}{gx:8.3f}{gm*gx:9.3f}")

    me, xe = empty_mass(), empty_moment() / empty_mass()
    mt = mtow()
    print(f"\n  {'EMPTY MASS (no fuel, no stores)':<44}{me:7.3f}{xe:8.3f}"
          f"   CG {(xe-X_MAC_LE)/MAC:6.1%} MAC")
    print(f"  {'OPERATING EMPTY (empty + reserve fuel)':<44}"
          f"{me + rec.FUEL_RESERVE:7.3f}")
    print(f"  {'MTOW (mid load-out, 4 x 3.5 kg)':<44}{mt:7.3f}")
    print(f"  {'wing loading':<44}{mt/S:7.3f} kg/m^2")

    print(f"\n  GROWTH AGAINST LAYER 1")
    print(f"    {'':<40}{'layer 1':>10}{'this file':>12}{'delta kg':>11}{'delta %':>10}")
    for tag, a_, b_ in (("empty mass, kg", M_EMPTY_L1, me),
                        ("MTOW, kg", MTOW_L1, mt),
                        ("wing loading, kg/m^2", MTOW_L1 / S, mt / S)):
        print(f"    {tag:<40}{a_:10.3f}{b_:12.3f}{b_-a_:+11.3f}{b_/a_-1:+10.1%}")
    print(f"    Useful load is unchanged at {group_mass('USEFUL LOAD'):.2f} kg, so all of"
          f" the growth is empty mass:")
    print(f"    the empty-mass fraction goes from {M_EMPTY_L1/MTOW_L1:.1%} to"
          f" {me/mt:.1%} of MTOW.")

    reconciliation_report()

    print(f"\n  WHERE THE REVISION IS — by owning module")
    deltas = growth_by_module()
    tot = sum(d for _, d, _ in deltas)
    print(f"    {'module':<12}{'delta kg':>10}{'% of L1 MTOW':>15}   what it is")
    for name, d, why in sorted(deltas, key=lambda r: -r[1]):
        print(f"    {name:<12}{d:+10.3f}{d/MTOW_L1:+15.2%}   {why}")
    print(f"    {'TOTAL':<12}{tot:+10.3f}{tot/MTOW_L1:+15.2%}")
    assert abs(tot - (me - M_EMPTY_L1)) < 1e-9

    print(f"\n  THE TWO DOUBLE-COUNTS, AND THE GUARD THAT NOW CATCHES THEM")
    for ln in _wrap(
        f"FIRST, WITHIN LAYER 3, and avoided. `flutter`'s bottom-up wing carries "
        f"{2*flut.SERVO_MASS*1000:.0f} g of aileron servo inside the wing box "
        f"({flut.SERVO_MASS*1000:.0f} g per semi-span, its SERVO_MASS) and `dyn` "
        f"sizes the same servos properly at "
        f"{servo_spec()['spec']['aileron']['mass']*1000:.0f} g bare / "
        f"{servo_spec()['spec']['aileron']['mass']*servo_spec()['k']*1000:.0f} g "
        f"installed each. Adding the two statements as published would count them "
        f"twice. It does not arise here because `lam` is present and its ply-built "
        f"wing — {st['wing']:.2f} kg against `flutter`'s {st['wing_alt']:.2f} kg "
        f"for the same box — contains no servo at all; the servos are carried "
        f"once, under flight controls, at `dyn`'s sized mass. `lam` also lays the "
        f"tail boom up as a real stack rather than by `flutter`'s smearing rule "
        f"and gets {st['boom']*1000:.0f} g against {st['boom_alt']*1000:.0f} g, so "
        f"the boom in the table above is `lam`'s and the horizontal and vertical "
        f"boxes — which `lam` sizes but never integrates a mass from — are still "
        f"`flutter`'s. That split is what the source column '{st['source']}' means."
            if st["servo_in_wing"] <= 0 else
        f"FIRST, WITHIN LAYER 3. `flutter`'s wing carries "
        f"{st['servo_in_wing']*1000:.0f} g of aileron servo inside the box and "
        f"`dyn` sizes the same servos at "
        f"{servo_spec()['spec']['aileron']['mass']*servo_spec()['k']*1000:.0f} g "
        f"installed each. `dyn`'s is the sized one, so it is carried and "
        f"`flutter`'s is removed above.", indent=4):
        print(ln)
    print()
    dc = adoption_double_count()
    for ln in _wrap(
        f"SECOND, BETWEEN LAYERS — and this is the one this file actually "
        f"committed. Layer 1 has ADOPTED this package. Its `fuselage structure` "
        f"row now contains the elevator and rudder servos at the wing station "
        f"(its adoption of fix F1) and its `engine + ignition` row contains the "
        f"alternator upgrade this file invented; both are stated in the rows' own "
        f"notes. This file read those rows as though they were still layer 1's "
        f"original allowances and carried the same items AGAIN beside them: "
        f"{dc['m']:.3f} kg counted twice, {dc['servo']:.3f} kg of it at "
        f"x = {dc['x_servo']:.2f} m rather than at the "
        f"{pd.X_SERVO_WING:.2f} m layer 1's own adoption had already moved it to. "
        f"A third line went the other way — layer 1's avionics row is already net "
        f"of the wiring allowance the computed harness replaces, and this file "
        f"subtracted it a second time, losing {dc['avionics']:.3f} kg. The net was "
        f"{dc['m']-dc['avionics']:+.3f} kg of MTOW and {dc['dcg']:+.2%} of MAC on "
        f"the aft CG limit, and the balance verdict, the mission radius, the "
        f"launch energy and the not-to-exceed table were all computed on it.",
            indent=4):
        print(ln)
    print()
    for ln in _wrap(
        f"THE GUARD. Subtracting {dc['m']:.2f} kg would fix that instance and "
        f"leave the next one live, so section 1a fixes the class instead: this "
        f"file no longer ASSUMES what layer 1 holds. It DECOMPOSES layer 1's "
        f"fourteen rows into the parts layer 3 owns and the residual layer 1 still "
        f"owns — every one of them built from a `pd` symbol, so the decomposition "
        f"moves when layer 1 moves — and carries each part exactly once. "
        f"`selfcheck()` then asserts that all {len(pd.MASS_ITEMS)} layer-1 rows "
        f"are claimed, that every part is carried by a line of this statement, and "
        f"that the composed statement with every layer-3 revision set to zero "
        f"reproduces pd.MTOW ({MTOW_L1:.3f} kg) and sd.CG_FWD/CG_AFT to machine "
        f"precision. The next upstream adoption that changes what a row contains "
        f"stops this file rather than being published as growth.", indent=4):
        print(ln)

    print(f"\n  BASIS MIX — how much of the empty mass has a design behind it")
    for basis in ("CALCULATED", "ESTIMATED", "ALLOCATED", "CITED"):
        m_ = sum(m for g, _, m, _, _, b in items if b == basis and g != "USEFUL LOAD")
        print(f"    {basis:<12}{m_:7.3f} kg{m_/me:9.1%} of empty mass")
    est = sum(m for g, _, m, _, _, b in items
              if b in ("ESTIMATED", "ALLOCATED") and g != "USEFUL LOAD")
    soft = [(n, m_) for g, n, m_, _a, _s, b in items
            if b in ("ESTIMATED", "ALLOCATED") and g != "USEFUL LOAD"]
    big = max(soft, key=lambda r: r[1])
    l1_struct = sum(m_ for n, m_, _a, _t in pd.MASS_ITEMS
                    if n in ("wing structure", "fuselage structure",
                             "tail surfaces + booms"))
    for ln in _wrap(
        f"{est:.2f} kg of the empty mass — {est/me:.0%} — is still a layout "
        f"estimate or a bare allocation, and NONE OF IT IS STRUCTURE any more. "
        f"That is the change: `lam` now closes the fuselage as well as the wing "
        f"and the empennage, so layer 1's three structural rows are "
        f"{l1_struct:.2f} kg of built-up laminate against the "
        f"{pd.STRUCT_BUDGET_L1:.2f} kg it originally budgeted for them "
        f"({l1_struct/pd.STRUCT_BUDGET_L1:.2f}x), and each of the three now comes "
        f"back within a few per cent of the figure layer 1 restated from it "
        f"(wing {st['wing']/pd.WING_BOX_MASS:.2f}x, fuselage "
        f"{(st['fuse'] or l1_part('fuselage shell')[0])/l1_part('fuselage shell')[0]:.2f}x, "
        f"empennage {st['tail']/pd.TAIL_STRUCT_MASS:.2f}x). The largest "
        f"un-designed line left is '{big[0]}' at {big[1]:.2f} kg, and the rest is "
        f"the RF mast cluster, the avionics box, the propeller, the catapult shoe "
        f"and the alternator this file allocated. None of it is where a light "
        f"aeroplane usually dies, which is a better place to be than this file "
        f"was; section 5 budgets them anyway.", indent=4):
        print(ln)
    return items


# which module owns each layer-1 part, and what the revision on it means. The
# WHY strings describe the residual disagreement between the module's live figure
# and the value layer 1 restated from it — not the original adoption, which layer
# 1 has already taken.
PART_OWNER = {
    "wing box": ("lam", "ply-built wing box, live vs layer 1's restated figure"),
    "empennage + boom": ("lam/flutter",
                         "flutter's HT+VT boxes + lam's boom, live vs restated"),
    "fuselage shell": ("lam/pd", "lam's 13-item fuselage vs layer 1's restatement"),
    "engine dry": ("pd", "manufacturer figure, unchanged"),
    "propeller + spinner": ("pd/prop", "unchanged"),
    "engine installation": ("install", "designed mount, cowl, exhaust, shield"),
    "fuel system (dry)": ("install", "bladders, header tank, pump, lines"),
    "elevator servo": ("dyn", "sized servo + linkage, live vs restated"),
    "rudder servo": ("dyn", "sized servo + linkage, live vs restated"),
    "aileron servos": ("dyn", "sized servos + linkage, live vs restated"),
    "aileron balance": ("flutter/cs",
                        "balance lead on layer 1's adopted horn arm"),
    "elevator balance": ("flutter/cs",
                         "balance lead on layer 1's adopted horn arm"),
    "rudder balance": ("flutter/cs",
                       "balance lead on layer 1's adopted horn arm"),
    "avionics + autopilot": ("pd/sys", "layer 1's line, net of the wiring it lost"),
    "harness": ("sys", "computed loom, by gauge and run length"),
    "battery + PMU": ("sys", "battery pack, PMU, regulators"),
    "alternator upgrade": ("mass", "this file's line; sys's requirement has moved"),
    "comms + RF mast cluster": ("pd/loft", "unchanged"),
    "recovery (chute+airbag)": ("rec", "converged canopy, mortar, bridle, airbag"),
    "release gear (4 bays)": ("pd/cav", "unchanged"),
    "catapult shoe + fittings": ("pd", "unchanged"),
    "fuel (mission)": ("pd/install", "unchanged"),
}


def _owner(key):
    """(module, why) for a part key; added lines belong to `sys` (the beacon)."""
    if key in PART_OWNER:
        return PART_OWNER[key]
    assert key in _ADDED, key
    return ("sys", "identification beacon: ADDED content, no layer-1 row; masses ASSUMED")


def reconciliation_report():
    """Layer 1's statement decomposed, and this file's figure for every part."""
    rows = reconciliation()
    parts, claimed = l1_parts()
    n_ad = sum(1 for r in rows if r["adopted"])
    print(f"\n  THE ADOPTION LEDGER — what layer 1 already holds, part by part")
    for ln in _wrap(
        f"Layer 1's {len(pd.MASS_ITEMS)} rows decomposed into "
        f"{len(rows)} parts, {n_ad} of them layer-3 items layer 1 has folded into "
        f"a row of its own and {len(rows)-n_ad} of them layer 1's own remaining "
        f"content. 'A' marks an adopted part: layer 1 carries it, so the line in "
        f"the statement above is a REVISION of that row and not an addition to "
        f"it. The revision column is the only mass this file adds to layer 1.",
            indent=4):
        print(ln)
    print(f"\n    {'part':<26}{'layer 1 kg':>11}{'arm m':>8}{'this file':>10}"
          f"{'arm m':>8}{'revision':>10}{'lines':>7}  A  layer-1 row")
    for r in sorted(rows, key=lambda r: -abs(r["dm"])):
        print(f"    {r['key']:<26}{r['m1']:11.3f}{r['x1']:8.3f}{r['m3']:10.3f}"
              f"{r['x3']:8.3f}{r['dm']:+10.3f}{r['n']:7d}"
              f"  {'A' if r['adopted'] else ' '}  {r['row']}")
    tot = sum(r["dm"] for r in rows)
    print(f"    {'— total':<26}{sum(r['m1'] for r in rows):11.3f}{'':>8}"
          f"{sum(r['m3'] for r in rows):10.3f}{'':>8}{tot:+10.3f}")
    print(f"    layer 1's own MTOW is {MTOW_L1:.3f} kg (the parts above plus"
          f" {pd.STORES_N} x {pd.STORE_MASS:.1f} kg of store);")
    print(f"    this file's is {mtow():.3f} kg, i.e. the same statement revised by"
          f" {tot:+.3f} kg.")


def adoption_double_count():
    """What the pre-fix version of this file carried twice, priced exactly.

    Not a memory: the double-counted items are re-added to the corrected
    statement at the stations the old code used, and the difference is taken.
    """
    if "dc" in _CACHE:
        return _CACHE["dc"]
    sv = servo_spec()
    sp = sv["spec"]
    m_srv = (sp["elevator"]["mass"] * sp["elevator"]["n"]
             + sp["rudder"]["mass"] * sp["rudder"]["n"]) * sv["k"]
    items = statement()
    old = list(items) + [
        ("SYSTEMS", "elevator+rudder servos, second copy", m_srv, sv["x_tail"],
         "mass", "CALCULATED"),
        ("SYSTEMS", "alternator upgrade, second copy", ALT_MASS_DELTA,
         l1_part("alternator upgrade")[1], "mass", "ALLOCATED"),
        ("SYSTEMS", "avionics wiring, subtracted twice",
         -sysm.L1_WIRING_ALLOWANCE, l1_part("avionics + autopilot")[1],
         "mass", "ESTIMATED")]
    e_old, e_new = envelope_stats(old), envelope_stats(items)
    _CACHE["dc"] = dict(servo=m_srv, alt=ALT_MASS_DELTA,
                        avionics=sysm.L1_WIRING_ALLOWANCE,
                        m=m_srv + ALT_MASS_DELTA, x_servo=sv["x_tail"],
                        dcg=e_old["aft"] - e_new["aft"],
                        dmtow=e_old["mtow"] - e_new["mtow"],
                        sm_old=e_old["sm_aft"], sm_new=e_new["sm_aft"])
    return _CACHE["dc"]


def growth_by_module():
    """Empty-mass revision attributable to each module, summing to the total.

    This is NOT the eight-module growth stack this file used to print. Layer 1
    has adopted that growth: it is inside `pd.MASS_ITEMS` and inside
    `M_EMPTY_L1`. What is left is the residual between each module's LIVE
    calculation and the figure layer 1 restated from it, which is the honest
    remaining disagreement and is two orders of magnitude smaller.
    """
    agg = {}
    for r in reconciliation():
        if r["key"] == "fuel (mission)":
            continue                       # useful load, not empty mass
        mod, why = _owner(r["key"])
        m, w = agg.get(mod, (0.0, why))
        agg[mod] = (m + r["dm"], w)
    return [(mod, d, why) for mod, (d, why) in agg.items() if abs(d) > 1e-12]


# ═════════════════════════════════════ 3. CG ENVELOPE AND STATIC MARGIN
# The five states are layer 2's `_cg_envelope()` list, in layer 1's ADOPTED
# aft-pair-first release order, so the answers are directly comparable to
# sd.CG_FWD / sd.CG_AFT. `selfcheck()` asserts that feeding this machinery layer
# 1's own mass items reproduces layer 2's published envelope exactly.
FUEL_STATES = (("launch, full fuel, 4 stores", pd.FUEL_MASS, "all"),
               ("cruise, half fuel, 4 stores", pd.FUEL_MASS / 2, "all"),
               ("aft pair released", 2.10, "fwd"),
               ("all four released", 2.00, "none"),
               ("recovery, reserve fuel only", rec.FUEL_RESERVE, "none"))


def _store_arms(tag):
    if tag == "all":
        return pd.STORE_ARMS
    if tag == "fwd":
        return pd.STORE_ARMS[:2]
    return []


def cg_envelope(base_m, base_mom, fuel_arm=None, x_mac_le=None, mac=None,
                store_arms=None):
    """CG through the five release states, from a dry mass and dry moment.

    base_m / base_mom exclude fuel and stores. Geometry arguments default to
    layer 1's; the resize in section 4b passes shifted ones.
    """
    fuel_arm = install.X_FUEL if fuel_arm is None else fuel_arm
    x_mac_le = X_MAC_LE if x_mac_le is None else x_mac_le
    mac = MAC if mac is None else mac
    rows = []
    for label, fuel, tag in FUEL_STATES:
        m = base_m + fuel
        mom = base_mom + fuel * fuel_arm
        arms = _store_arms(tag) if store_arms is None else store_arms(tag)
        for a in arms:
            m += pd.STORE_MASS
            mom += pd.STORE_MASS * a
        rows.append((label, m, (mom / m - x_mac_le) / mac, mom / m))
    return rows


def envelope_of(items):
    """CG envelope of a statement (list of statement() rows)."""
    dry = [(m, a) for g, _, m, a, _, _ in items if g != "USEFUL LOAD"]
    bm = sum(m for m, _ in dry)
    bmom = sum(m * a for m, a in dry)
    return cg_envelope(bm, bmom)


def l1_envelope():
    """Layer 1's own mass items through the same machinery — the calibration."""
    bm = sum(m for n, m, a, _ in pd.MASS_ITEMS if not n.startswith("fuel ("))
    bmom = sum(m * a for n, m, a, _ in pd.MASS_ITEMS if not n.startswith("fuel ("))
    return cg_envelope(bm, bmom, fuel_arm=0.80)


def module_deltas():
    """Per-module (mass, arm) REVISIONS against layer 1's adopted statement.

    One entry per module, each a list of (dm, arm) pairs, where dm is the
    difference between the module's live figure and the figure layer 1 restated
    from it and arm is the station the difference lands at. These are revisions
    of an adopted statement, not deltas piled on an un-revised one — which is
    exactly the distinction the cross-audit's B3 is about, arriving here from the
    other side.
    """
    if "deltas" in _CACHE:
        return _CACHE["deltas"]
    d = {}
    for r in reconciliation():
        if r["key"] == "fuel (mission)":
            continue
        mod = _owner(r["key"])[0]
        if abs(r["dm"]) < 1e-12 and abs(r["dmom"]) < 1e-12:
            continue
        # the revision as a mass at an arm, plus, where the STATION moved too,
        # the couple that move makes: -m1 at x1 and +m3 at x3 compose exactly.
        d.setdefault(mod, []).append((-r["m1"], r["x1"]))
        d[mod].append((r["m3"], r["x3"]))
    _CACHE["deltas"] = d
    return d


def single_module_envelope(module):
    """Layer 1's envelope with ONE module's revision applied — the additivity
    check in the report."""
    bm = sum(m for n, m, a, _ in pd.MASS_ITEMS if not n.startswith("fuel ("))
    bmom = sum(m * a for n, m, a, _ in pd.MASS_ITEMS if not n.startswith("fuel ("))
    for dm, da in module_deltas().get(module, ()):
        bm += dm
        bmom += dm * da
    return cg_envelope(bm, bmom, fuel_arm=0.80)


# ── the neutral point as a function of a wing-station shift
# Layer 2's `neutral_point()` expression, with the tail arm shortened by the
# shift: moving the wing aft with the empennage fixed in space shortens L_TAIL,
# which moves the neutral point FORWARD and gives back part of what the shift
# buys. Everything else in the expression is layer 2's, imported.
def np_of_shift(dx, deps_da=None):
    """Neutral point at an ADDITIONAL wing shift `dx` beyond layer 1's adopted one.

    `deps_da` is the downwash gradient. Layer 2 publishes the handbook form;
    `cav` solves the same gradient on a vortex lattice and gets a markedly larger
    number, which puts the neutral point 2.1 points of MAC further forward. Layer
    1 sizes its adopted wing shift against the PESSIMISTIC end of that band
    (pd.DEPS_DA_VLM) and says so, so this file must be able to evaluate both
    ends. Passing None gives layer 2's handbook value.
    """
    a_w = sd.wing_lift_slope()
    a_t = pd.A0_2D / (1 + pd.A0_2D / (math.pi * 0.9 * pd.AR_HT))
    if deps_da is None:
        deps_da = 2 * a_w / (math.pi * sd.AR)
    eta_t = 0.90
    Vh_eff = (pd.S_HT * (L_TAIL - dx)) / (S * MAC)
    return 0.25 + (a_t / a_w) * eta_t * Vh_eff * (1 - deps_da)


# Items whose arm follows the wing when the wing station moves. Everything else
# — fuselage, engine, stores, bays, recovery, empennage on its boom — is fixed
# to the fuselage and does not move.
WING_FOLLOWERS = ("wing (box", "aileron servos", "aileron mass balance")


def _follows_wing(name):
    return any(name.startswith(p) for p in WING_FOLLOWERS)


def variant(items, servos_aft=False, chute_x=None, wing_shift=0.0,
            ballast=0.0, ballast_x=0.10, balance_arm=None):
    """A statement with one of the closure fixes REVERTED or an option applied.

    `servos_aft` and `balance_arm` used to APPLY fixes F1 and F2, because this
    file proposed them. Layer 1 has adopted both, so the composed statement now
    contains them and the only way to price them is to take them out again:
    `servos_aft=True` puts the elevator and rudder servos back at `dyn`'s
    empennage station, and `balance_arm=BALANCE_ARM_F0` re-sizes the balance lead
    on the 50 mm horn this file used to assume. What each fix is WORTH is then a
    computed difference rather than a remembered claim.
    """
    sv = servo_spec()
    out = []
    for g, n, m, a, src, basis in items:
        if servos_aft and (n.startswith("elevator servo")
                           or n.startswith("rudder servo")):
            a = sv["x_tail"]
        if chute_x is not None and g == "RECOVERY" and a > 1.0:
            a = chute_x
        if balance_arm is not None and "mass balance" in n:
            r = [x for x in balance_surfaces() if x["name"] == n.split()[0]][0]
            m = r["n"] * r["S"] / balance_arm
            a = a + BALANCE_ARM - balance_arm
        if _follows_wing(n):
            a = a + wing_shift
        out.append((g, n, m, a, src, basis))
    if ballast > 0.0:
        out.append(("STRUCTURE", "nose ballast", ballast, ballast_x, "mass",
                    "ALLOCATED"))
    return out


def envelope_stats(items, wing_shift=0.0, mac=None, x_np=None, n_stores=None,
                   deps_da=None):
    """min/max CG and the static margin at each, for a variant.

    A non-zero wing_shift moves BOTH the MAC datum and every item bolted to the
    wing; `variant()` does the second half, so it is applied here rather than
    left to the caller to remember. `mac` and `x_np` are the resize's hooks: a
    larger wing at the same aspect ratio has a longer MAC, and if the tail volume
    coefficient is held the neutral point stays at the same MAC fraction, so the
    whole envelope narrows as a fraction of chord without anything moving.
    """
    if wing_shift:
        items = variant(items, wing_shift=wing_shift)
    dry = [(m, a) for g, _, m, a, _, _ in items if g != "USEFUL LOAD"]
    bm = sum(m for m, _ in dry)
    bmom = sum(m * a for m, a in dry)
    mac_ = MAC if mac is None else mac
    # the wing pivots about the quarter chord of its own MAC, so a longer MAC
    # puts its leading edge further forward of a fixed quarter-chord station
    le = (X_MAC_LE + wing_shift if mac is None
          else X_QC_MAC + wing_shift - 0.25 * mac_)
    sa = (None if n_stores is None
          else (lambda tag: [a for a in _store_arms(tag)][:n_stores]))
    rows = cg_envelope(bm, bmom, x_mac_le=le, mac=mac_, store_arms=sa)
    x_np = np_of_shift(wing_shift, deps_da) if x_np is None else x_np
    cgs = [r[2] for r in rows]
    return dict(rows=rows, fwd=min(cgs), aft=max(cgs), x_np=x_np,
                sm_fwd=x_np - min(cgs), sm_aft=x_np - max(cgs),
                mtow=sum(m for _, _, m, _, _, _ in items),
                closes=(SM_GATE_LO <= x_np - max(cgs)
                        and x_np - min(cgs) <= SM_GATE_HI))


def wing_shift_to_close(items, gate=SM_GATE_LO, lo=0.0, hi=0.40, n=80,
                        deps_da=None, n_stores=None):
    """Least FURTHER wing-station shift aft that puts the aft static margin on
    the gate — further, that is, than the shift layer 1 has already adopted.

    Bisection on a monotone function: shifting the wing aft moves every fixed
    item forward in MAC fractions faster than it moves the neutral point
    forward, so the aft static margin increases with the shift. Returns None if
    the gate is unreachable inside `hi`. This is the same relation layer 1's own
    `pd.wing_shift_to_close()` bisects, on this file's composed masses instead of
    layer 1's; `selfcheck()` asserts the two agree when fed the same statement.
    """
    kw = dict(deps_da=deps_da, n_stores=n_stores)
    if envelope_stats(items, 0.0, **kw)["sm_aft"] >= gate:
        return 0.0
    if envelope_stats(items, hi, **kw)["sm_aft"] < gate:
        return None
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if envelope_stats(items, mid, **kw)["sm_aft"] < gate:
            lo = mid
        else:
            hi = mid
    return hi


def ballast_to_close(items, gate=SM_GATE_LO, x_b=0.10, hi=12.0, n=80,
                     deps_da=None):
    """Nose ballast that puts the aft static margin on the gate."""
    lo = 0.0
    if envelope_stats(variant(items, ballast=hi, ballast_x=x_b),
                      deps_da=deps_da)["sm_aft"] < gate:
        return None
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if envelope_stats(variant(items, ballast=mid, ballast_x=x_b),
                          deps_da=deps_da)["sm_aft"] < gate:
            lo = mid
        else:
            hi = mid
    return hi


def aft_mass_slack(items, x, gate=SM_GATE_LO, hi=20.0, n=80, deps_da=None,
                   wing_shift=0.0):
    """How much MORE mass the composed statement can absorb at station `x`
    before the aft static margin falls to the gate — the CG budget's remaining
    slack, in kilogrammes. Layer 1 exposes the same question against its own
    statement as `pd.aft_mass_slack()`; this answers it against the composed one,
    which is the number the weight-control plan in section 5 has to live inside.
    """
    if envelope_stats(items, wing_shift, deps_da=deps_da)["sm_aft"] < gate:
        return 0.0
    lo = 0.0
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        e = envelope_stats(variant(items, ballast=mid, ballast_x=x),
                           wing_shift, deps_da=deps_da)
        if e["sm_aft"] >= gate:
            lo = mid
        else:
            hi = mid
    return lo


def cg_report():
    _hdr(2, "CG ENVELOPE AND STATIC MARGIN — layer 2's states, this file's masses")
    items = statement()
    x_np = X_NP_L1
    l1 = l1_envelope()
    print(f"  Release order: AFT PAIR FIRST, layer 1's adopted sequence. Neutral point")
    print(f"  {x_np:.1%} MAC, imported from sd.neutral_point() — no lifting surface has")
    print(f"  moved, so it is unchanged. Layer 2's own verdict band on the static margin")
    print(f"  is {SM_GATE_LO:.0%} to {SM_GATE_HI:.0%} of MAC.")

    print(f"\n  CALIBRATION — layer 1's masses through this file's machinery")
    print(f"    {'state':<32}{'kg':>8}{'CG %MAC':>10}")
    for label, m, cm, _ in l1:
        print(f"    {label:<32}{m:8.2f}{cm:10.2%}")
    f0, a0 = min(r[2] for r in l1), max(r[2] for r in l1)
    print(f"    {'envelope':<32}{'':>8}{f0:10.2%} to {a0:.2%}")
    print(f"    layer 2 publishes CG_FWD {sd.CG_FWD:.2%} / CG_AFT {sd.CG_AFT:.2%}"
          f"   -> match {abs(f0-sd.CG_FWD)+abs(a0-sd.CG_AFT):.1e}")

    print(f"\n  THE NEW ENVELOPE — every layer-3 mass at the station layer 1 adopted")
    print(f"    {'state':<32}{'kg':>8}{'x_cg m':>9}{'CG %MAC':>10}{'SM':>9}  verdict")
    st = envelope_stats(items)
    for label, m, cm, x in st["rows"]:
        sm = x_np - cm
        v = "OK" if SM_GATE_LO <= sm <= SM_GATE_HI else (
            "UNSTABLE" if sm < 0 else "BELOW GATE")
        print(f"    {label:<32}{m:8.2f}{x:9.3f}{cm:10.2%}{sm:9.2%}  {v}")
    print(f"    {'envelope':<32}{'':>8}{'':>9}{st['fwd']:10.2%} to {st['aft']:.2%}")
    print(f"    forward limit moves {st['fwd']-f0:+.2%} MAC, aft limit"
          f" {st['aft']-a0:+.2%} MAC.")

    st_vlm = envelope_stats(items, deps_da=pd.DEPS_DA_VLM)
    print(f"\n  THE NEUTRAL POINT IS A BAND, AND THE SHIFT WAS SIZED ON ITS BAD END")
    print(f"    {'downwash gradient':<34}{'de/da':>8}{'NP':>9}{'SM fwd':>9}{'SM aft':>9}  verdict")
    for tag, dd, e in (("layer 2, handbook form", None, st),
                       ("cav, vortex lattice", pd.DEPS_DA_VLM, st_vlm)):
        gate = SM_GATE_LO <= e["sm_aft"] <= SM_GATE_HI
        dd_v = dd if dd is not None else 2 * sd.wing_lift_slope() / (math.pi * sd.AR)
        print(f"    {tag:<34}{dd_v:8.4f}{e['x_np']:9.2%}{e['sm_fwd']:9.2%}"
              f"{e['sm_aft']:9.2%}  {'OK' if gate else 'BELOW GATE'}")
    if st["closes"] and st_vlm["closes"]:
        print(f"\n  THE CG ENVELOPE CLOSES ON BOTH ENDS OF THE BAND.")
    elif st["closes"]:
        sh_v = wing_shift_to_close(items, deps_da=pd.DEPS_DA_VLM)
        bal_v = ballast_to_close(items, deps_da=pd.DEPS_DA_VLM)
        for ln in _wrap(
            f"THE CG ENVELOPE CLOSES ON LAYER 2'S NEUTRAL POINT AND MISSES ON "
            f"`cav`'s. The aft static margin is {st['sm_aft']:.2%} of MAC on the "
            f"handbook downwash gradient — comfortably inside layer 2's "
            f"{SM_GATE_LO:.0%} gate — and {st_vlm['sm_aft']:.2%} on `cav`'s "
            f"vortex-lattice gradient, which is "
            f"{(SM_GATE_LO-st_vlm['sm_aft'])*100:.2f} points of MAC SHORT of it. "
            f"That is not a rounding difference and it is not this file's choice "
            f"of neutral point: layer 1 sized its adopted "
            f"{pd.WING_X_SHIFT*1000:.0f} mm wing shift against `cav`'s end of the "
            f"band ON PURPOSE, calling the band 'a live disagreement, not a "
            f"margin', and rounded {pd.wing_shift_to_close(deps_da=pd.DEPS_DA_VLM)*1000:.1f} mm "
            f"up to {pd.WING_X_SHIFT*1000:.0f} mm of layout to buy margin. That "
            f"rounding bought {(pd.WING_X_SHIFT-pd.wing_shift_to_close(deps_da=pd.DEPS_DA_VLM))*1000:.1f} mm, "
            f"and this statement spends it: the revision in section 1a is only "
            f"{sum(r['dm'] for r in reconciliation()):+.3f} kg of MASS but it moves "
            f"the aft CG limit {st['aft']-a0:+.2%} of MAC, because what it revises "
            f"— the empennage boxes and the converged recovery system — sits "
            f"behind the CG. Closing `cav`'s end again costs a FURTHER "
            f"{sh_v*1000:.1f} mm of wing station ({(pd.WING_X_SHIFT+sh_v)*1000:.1f} mm "
            f"in total, still {(pd.WING_X_SHIFT+sh_v)/pd.C_ROOT:.1%} of the root "
            f"chord) or {bal_v*1000:.0f} g of nose ballast at x = 0.10 m. It is "
            f"written here as a requirement on layer 1 (R-MASS-CG below); it is "
            f"not taken by changing anything in this file.", indent=4):
            print(ln)
    else:
        print(f"\n  THE CG ENVELOPE DOES NOT CLOSE.")
        for ln in _wrap(
            f"The aft static margin is {st['sm_aft']:+.2%} of MAC against layer 2's "
            f"{SM_GATE_LO:.0%} gate on the handbook downwash and "
            f"{st_vlm['sm_aft']:+.2%} on cav's. Nothing here is tuned to make that "
            f"go away; the fixes are sized below and one of them has to be adopted "
            f"before the mass statement above can be flown.", indent=4):
            print(ln)

    print(f"\n  WHY THE REVISIONS DO NOT ADD — each module alone, and combined")
    print(f"    {'module':<12}{'CG fwd':>10}{'CG aft':>10}{'d(aft)':>10}   what moves")
    dsum = 0.0
    for name, d in sorted(module_deltas().items()):
        e = single_module_envelope(name)
        f_, a_ = min(r[2] for r in e), max(r[2] for r in e)
        dsum += a_ - a0
        why = PART_OWNER[[k for k, v in PART_OWNER.items() if v[0] == name][0]][1]
        print(f"    {name:<12}{f_:10.2%}{a_:10.2%}{a_-a0:+10.2%}   {why}")
    print(f"    {'sum of the revisions':<32}{dsum:+10.2%}")
    print(f"    {'ACTUAL combined shift':<32}{st['aft']-a0:+10.2%}")
    for ln in _wrap(
        f"They differ by {abs(dsum-(st['aft']-a0)):.2%} of MAC because CG is a "
        f"mass-weighted mean, not a sum: each module's revision is divided by a "
        f"denominator the others have already moved. The differences are small "
        f"NOW only because layer 1 has adopted the package; before it did, the "
        f"same table showed each of five modules concluding on its own that the "
        f"envelope still closed while the composed statement was statically "
        f"unstable. The only way to get it right is to build one statement and "
        f"take the moment once, which is what the table above does — and to "
        f"decompose what the upstream statement already holds before adding to "
        f"it, which is what section 1a does.", indent=4):
        print(ln)
    return st


def cg_fix_report(st):
    print()
    print("─" * 92)
    print("  2b. THE CLOSURE PACKAGE — adopted upstream, priced here by reverting it")
    print("─" * 92)
    items = statement()
    bal = balance_surfaces()
    sv = servo_spec()
    rc = recovery_system()
    x_chute = rec.X_HP_FWD          # the wing carry-through frame rec already uses
    for ln in _wrap(
        f"This file sized four fixes for a CG envelope that did not close, and "
        f"published F1 + F2 + a wing-station shift as the least-disturbance "
        f"package. LAYER 1 HAS ADOPTED ALL THREE. `pd.X_SERVO_WING` carries the "
        f"elevator and rudder servos at the wing carry-through frame, "
        f"`pd.BALANCE_HORN_ARM` is {pd.BALANCE_HORN_ARM*1000:.0f} mm, and "
        f"`pd.WING_X_SHIFT` is {pd.WING_X_SHIFT*1000:.0f} mm aft. They are "
        f"therefore IN the statement above, and the only honest way to say what "
        f"each is worth is to take it out again and look. Every row below is a "
        f"reversion, not a proposal; the 'residual shift' column is the FURTHER "
        f"aft wing station that reversion would need on top of the "
        f"{pd.WING_X_SHIFT*1000:.0f} mm already taken.", indent=4):
        print(ln)
    reverts = [
        ("F1  REVERTED: servos back at dyn's empennage station",
         dict(servos_aft=True),
         f"{(sv['spec']['elevator']['mass']*sv['spec']['elevator']['n'] + sv['spec']['rudder']['mass']*sv['spec']['rudder']['n'])*sv['k']*1000:.0f} g"
         f" from x {sv['x_wing']:.2f} back to {sv['x_tail']:.2f} m"),
        (f"F2  REVERTED: balance horns back to {BALANCE_ARM_F0*1000:.0f} mm",
         dict(balance_arm=BALANCE_ARM_F0),
         f"m = S_beta/r, so halving the arm doubles the lead:"
         f" {sum(r['n']*r['m_horn'] for r in bal):.2f} ->"
         f" {sum(r['n']*r['S']/BALANCE_ARM_F0 for r in bal):.2f} kg"),
        ("F1 and F2 both reverted",
         dict(servos_aft=True, balance_arm=BALANCE_ARM_F0), ""),
        ("F3  NOT ADOPTED: recovery pack forward to the spar frame",
         dict(chute_x=x_chute),
         f"{sum(m for _, m, a in rc['items'] if a > 1.0):.2f} kg of canopy, bag and"
         f" mortar from x {rec.X_HP_AFT:.2f} to {x_chute:.2f} m; dorsal mortar"),
    ]
    print(f"\n    {'configuration':<56}{'MTOW':>8}{'CG aft':>9}{'SM aft':>9}"
          f"{'residual shift':>16}")

    def _row(label, it, note=""):
        e = envelope_stats(it)
        sh = wing_shift_to_close(it, deps_da=pd.DEPS_DA_VLM)
        shs = f"{sh*1000:9.1f} mm" if sh is not None else "  unreachable"
        print(f"    {label:<56}{e['mtow']:8.2f}{e['aft']:9.2%}{e['sm_aft']:9.2%}"
              f"{shs:>16}")
        return e, sh

    e0, sh0 = _row("F0  the statement as it stands (all three adopted)", items)
    notes = []
    for label, kw, why in reverts:
        _row(label, variant(items, **kw))
        if why:
            notes.append((label.split(":")[0], why))
    b_need = ballast_to_close(items, deps_da=pd.DEPS_DA_VLM)
    e_b = envelope_stats(variant(items, ballast=b_need), deps_da=pd.DEPS_DA_VLM)
    print(f"    {'F4  nose ballast at x 0.10 m instead of more wing shift':<56}"
          f"{e_b['mtow']:8.2f}{e_b['aft']:9.2%}{e_b['sm_aft']:9.2%}"
          f"{0.0:12.1f} mm   ({b_need*1000:.0f} g of lead)")
    print(f"    residual shift and F4 are both sized on cav's downwash gradient,"
          f" the pessimistic end.")
    print()
    for tag, why in notes:
        for ln in _wrap(f"{tag}: {why}", indent=6):
            print(ln)

    print()
    for ln in _wrap(
        f"The wing shift is not free: at a further {sh0*1000:.1f} mm the tail arm "
        f"falls {L_TAIL:.4f} -> {L_TAIL-sh0:.4f} m, the effective tail volume "
        f"coefficient {pd.VH_EFF:.4f} -> {pd.S_HT*(L_TAIL-sh0)/(S*MAC):.4f}, and "
        f"the neutral point forward with it "
        f"({np_of_shift(0.0, pd.DEPS_DA_VLM):.3%} -> "
        f"{np_of_shift(sh0, pd.DEPS_DA_VLM):.3%} MAC on cav's gradient), which "
        f"gives back {(np_of_shift(0.0, pd.DEPS_DA_VLM)-np_of_shift(sh0, pd.DEPS_DA_VLM))/(sh0/MAC) if sh0 > 1e-9 else 0.0:.0%} "
        f"of what the shift buys. That is why the residual is a bisection and not "
        f"a subtraction.", indent=4):
        print(ln)

    # ── the adopted point, and what slack is left in it
    sh = sh0 if sh0 is not None else 0.0
    e = envelope_stats(items, sh)
    e_vlm = envelope_stats(items, sh, deps_da=pd.DEPS_DA_VLM)
    print(f"\n  ADOPTED: layer 1's package as it stands"
          + (f", plus a further {sh*1000:.1f} mm of wing station"
             if sh > 1e-6 else " — nothing further is needed"))
    print(f"    {'':<32}{'CG fwd':>10}{'CG aft':>10}{'SM fwd':>9}{'SM aft':>9}")
    print(f"    {'layer 1 as published':<32}{sd.CG_FWD:10.2%}{sd.CG_AFT:10.2%}"
          f"{X_NP_L1-sd.CG_FWD:9.2%}{X_NP_L1-sd.CG_AFT:9.2%}")
    print(f"    {'this statement, as it stands':<32}{st['fwd']:10.2%}{st['aft']:10.2%}"
          f"{st['sm_fwd']:9.2%}{st['sm_aft']:9.2%}")
    print(f"    {'  on cav downwash':<32}{'':>10}{'':>10}"
          f"{envelope_stats(items, deps_da=pd.DEPS_DA_VLM)['sm_fwd']:9.2%}"
          f"{envelope_stats(items, deps_da=pd.DEPS_DA_VLM)['sm_aft']:9.2%}")
    print(f"    {'with the residual shift':<32}{e['fwd']:10.2%}{e['aft']:10.2%}"
          f"{e['sm_fwd']:9.2%}{e['sm_aft']:9.2%}")
    print(f"    {'  on cav downwash':<32}{'':>10}{'':>10}"
          f"{e_vlm['sm_fwd']:9.2%}{e_vlm['sm_aft']:9.2%}")
    print(f"    MTOW {e['mtow']:.2f} kg ({e['mtow']/MTOW_L1-1:+.2%} on layer 1)."
          f"  {'ENVELOPE CLOSES on both ends of the NP band' if (e['closes'] and e_vlm['closes']) else 'STILL DOES NOT CLOSE'}")

    # how much more aft mass the statement can take before the gate is lost again
    x_aft = sv["x_tail"]
    print(f"\n  THE SLACK THAT IS LEFT — the number the weight-control plan lives in")
    print(f"    at layer 1's adopted wing station, i.e. before the residual shift"
          f" above is taken.")
    print(f"    {'station':<34}{'handbook NP':>14}{'cav NP':>12}")
    for tag, x_ in (("at the empennage, x = %.2f m" % x_aft, x_aft),
                    ("at the recovery frame, x = %.2f m" % rec.X_HP_AFT,
                     rec.X_HP_AFT),
                    ("at the wing frame, x = %.2f m" % pd.X_SERVO_WING,
                     pd.X_SERVO_WING)):
        a_hb = aft_mass_slack(items, x_)
        a_vl = aft_mass_slack(items, x_, deps_da=pd.DEPS_DA_VLM)
        print(f"    {tag:<34}{a_hb:11.3f} kg{a_vl:9.3f} kg")
    for ln in _wrap(
        f"Layer 1 asks the same question of its own statement with "
        f"`pd.aft_mass_slack()` and gets {pd.aft_mass_slack(x_aft):.3f} kg at the "
        f"empennage on the handbook neutral point and "
        f"{pd.aft_mass_slack(x_aft, deps_da=pd.DEPS_DA_VLM):.3f} kg on cav's. The "
        f"composed statement has less, because the revision in section 1a lands "
        f"aft. Either way this is a CG budget of a few hundred grammes at the "
        f"back of the aeroplane, and the not-to-exceed table in section 5 allows "
        f"far more growth than that — which is the finding, not the arithmetic: "
        f"the balance, not the mass, is what runs out first, and no weight-control "
        f"plan that tracks kilogrammes alone will see it coming.", indent=4):
        print(ln)

    _CACHE["closure"] = dict(items=items, shift=sh,
                             stats=envelope_stats(items, sh))
    return _CACHE["closure"]


# ═══════════════════════ 4. THE CORRECTED AERODYNAMICS AND THE MISSION
#
# THE LOADED DRAG POLAR — the one number in the package that was still disputed.
# ----------------------------------------------------------------------------
# This file used to publish a loaded CD0 about 10% higher than layer 1's and an
# L/D about 5% lower, and the disagreement was reported as unresolved. It is
# resolved here, and the resolution is the same class of defect as the mass
# double-count: an upstream module has ADOPTED a correction and a downstream one
# is still adding it.
#
#   (a) `cav.drag_polar_corrected(state='loaded')` is built as
#       pd.drag_polar(..., stores=False) + a built-up installed-store term. When
#       `cav` was written, layer 1's stores=False branch was a CLEAN airframe:
#       the recess wetted area was not counted and open bays cost nothing. Layer
#       1 has since taken `cav`'s own finding F-04 and its stores=False branch
#       now carries BOTH pd.CD_BAY_OPEN (which is cav's own four-bay figure) and
#       loft's SWET_RECESS_OPEN. So `cav`'s loaded polar charges four OPEN
#       CAVITIES on four bays it then fills with stores, plus the wetted area of
#       the recesses those stores are plugging. Double-charged, twice.
#   (b) `cav.drag_polar_corrected(state='empty_bays')` adds STORES_N * dCD0 on
#       top of a clean polar that already contains pd.CD_BAY_OPEN — and
#       pd.CD_BAY_OPEN IS 4 * dCD0, to three figures. The open-bay penalty is
#       counted exactly twice on the return leg.
#   (c) `loft._layer1_geometry()` substitutes pd.SWET_FUSE / D_FUSE_EQ / L_FUSE,
#       which `pd.drag_polar()` no longer reads — layer 1 now carries loft's
#       mesh-integrated SWET_BODY, D_BODY_EQ and L_BODY as constants of its own.
#       So this file's `geom='l1'` branch was a no-op and its "layer 1" column
#       was not layer 1's old box estimate at all. `_l1_box_geometry` below
#       restores that comparison by patching the constants layer 1 actually uses.
#
# The corrected polar is therefore LAYER 1's own build-up with `cav`'s LIVE
# installed-store coefficient in place of the value layer 1 restated from it, and
# nothing else added. `corrections()` prints cav's published polar beside it so
# the size of the double charge is a computed number, not a claim, and
# `upstream_findings()` writes it up as U-4.
class _l1_box_geometry:
    """Put layer 1's PRE-ADOPTION box body back, for the historical comparison.

    Layer 1's drag build-up now reads SWET_BODY / D_BODY_EQ / L_BODY, which are
    `loft`'s mesh-integrated figures. Before it adopted them it read SWET_FUSE /
    D_FUSE_EQ / L_FUSE — a 2(LW+LH) x 0.82 box on the BAY length. Substituting
    the box back is the only way to show what loft's geometry was worth, and it
    is what `loft._layer1_geometry` was written to do before layer 1 moved the
    names out from under it.
    """
    KEYS = ("SWET_BODY", "D_BODY_EQ", "L_BODY")

    def __init__(self, swet=None, d_eq=None, l_ref=None):
        self.new = (pd.SWET_FUSE if swet is None else swet,
                    pd.D_FUSE_EQ if d_eq is None else d_eq,
                    pd.L_FUSE if l_ref is None else l_ref)

    def __enter__(self):
        self.old = tuple(getattr(pd, k) for k in self.KEYS)
        for k, v in zip(self.KEYS, self.new):
            setattr(pd, k, v)
        return self

    def __exit__(self, *exc):
        for k, v in zip(self.KEYS, self.old):
            setattr(pd, k, v)
        return False


def polar(V, h, store_model="cav", geom="loft", bays="loaded"):
    """(CD0, k, e, parts) on any combination of store model and body geometry.

    store_model 'l1'      layer 1's build-up exactly as it now stands, with the
                          store coefficient it restated from `cav`
                'cav'     the same build-up with `cav`'s LIVE installed-store
                          coefficient — the polar this file publishes
                'cav_pub' `cav.drag_polar_corrected()` as `cav` publishes it,
                          kept only so the double charge above can be measured
    geom        'loft'    layer 1's body, which IS loft's mesh-integrated one
                'l1box'   layer 1's pre-adoption 2(LW+LH) x 0.82 box (historical)
    bays        'loaded'  four stores carried, recesses plugged
                'empty'   stores released, four open cavities — the return leg

    Every branch ends in `pd.drag_polar()`; nothing here is a third polar.
    """
    rho, _, mu = pd.isa(h)
    loaded = (bays == "loaded")
    ctx = _l1_box_geometry() if geom == "l1box" else contextlib.nullcontext()
    with ctx:
        if store_model == "cav_pub":
            return cav.drag_polar_corrected(
                V, rho, mu, state="loaded" if loaded else "empty_bays")
        CD0, k, e, parts = pd.drag_polar(V, rho, mu, stores=loaded)
        if loaded and store_model == "cav":
            # layer 1's store term, recomputed from cav's live build-up on the
            # same exposed frontal area layer 1 references it to. No open-bay
            # term: the bays have stores in them.
            parts = dict(parts)
            st = cav.store_installed_drag(V, rho, mu)
            parts["stores"] = pd.STORES_N * st["cd_eff"] * st["A_exp"] / pd.S_REF
            CD0 = sum(parts.values())
        return CD0, k, e, parts


def aero_point(V, h, m, **kw):
    """Level-flight CL, CD, L/D, thrust and thrust power on a chosen polar."""
    rho, _, _ = pd.isa(h)
    CD0, k, e, _ = polar(V, h, **kw)
    q = 0.5 * rho * V * V
    Sr = _SREF[0]
    CL = m * G0 / (q * Sr)
    CD = CD0 + k * CL * CL
    return dict(CL=CL, CD=CD, LD=CL / CD, T=q * Sr * CD, P=q * Sr * CD * V,
                CD0=CD0, k=k, q=q)


_STATE = [dict(store_model="cav", geom="loft", bays="loaded")]


def _thrust_required_corrected(V, h, m=None, stores=True):
    """Signature-compatible replacement for prop.thrust_required."""
    m = MTOW_L1 if m is None else m
    kw = dict(_STATE[0])
    if not stores:
        kw["bays"] = "empty"
    p = aero_point(V, h, m, **kw)
    return p["T"], p["P"], p["CL"], p["LD"]


class corrected_propulsion:
    """Run `prop`'s own engine/propeller solver against the corrected polar.

    `prop.level_flight_point()`, `equilibrium_rpm()` and `rate_of_climb()` all
    resolve `thrust_required` and `P_ACCESSORY` as module globals at call time,
    so substituting both here makes prop's BEMT map and Willans fuel model run on
    this file's drag and this file's accessory load without editing prop. The
    originals are restored on exit and prop's two speed caches are cleared on the
    way in and out, because they are keyed on (altitude, mass) and would
    otherwise hand back answers computed on the other polar.
    """

    def __init__(self, p_accessory=None, **state):
        self.state = dict(store_model="cav", geom="loft", bays="loaded")
        self.state.update(state)
        self.p_acc = p_accessory

    def __enter__(self):
        self._old = (prop.thrust_required, prop.P_ACCESSORY, _STATE[0])
        prop.thrust_required = _thrust_required_corrected
        if self.p_acc is not None:
            prop.P_ACCESSORY = self.p_acc
        _STATE[0] = self.state
        prop._CLIMB_CACHE.clear()
        prop._SPEED_CACHE.clear()
        return self

    def __exit__(self, *exc):
        prop.thrust_required, prop.P_ACCESSORY, _STATE[0] = self._old
        prop._CLIMB_CACHE.clear()
        prop._SPEED_CACHE.clear()
        return False


# The accessory shaft load. `prop` charges layer 1's printed steady electrical
# list (avionics 75 + RF 74 + payload 12 = 161 W) through its assumed alternator
# chain. `sys` builds the load table from the equipment up, phase by phase, and
# its cruise total is larger because it contains the actuation load `dyn` found,
# the DC/DC conversion losses and the equipment layer 1 never listed. sys's is
# the better number and it is the one used here.
P_ELEC_CRUISE = sysm.PHASE_LOAD["cruise"]["total"]
P_ACC_SHAFT = P_ELEC_CRUISE / sysm.ALT_ETA


def selected_prop():
    if "prop" not in _CACHE:
        blade, ev = prop.selected()
        _CACHE["prop"] = (blade, ev)
    return _CACHE["prop"]


def cruise_point(V, h, m, p_acc=None, bsfc_c=None, **state):
    """One level-flight point on prop's BEMT map and Willans fuel model.

    bsfc_c forces a constant brake specific fuel consumption in place of the
    Willans line, on the SAME shaft power the BEMT propeller and the accessory
    load together demand. That is the one knob the adjudication in section 3 has
    to turn, because `prop`'s 0.369 kg/kWh and layer 1's 0.46 are the single
    largest term in the disputed radius and neither has a dyno behind it.
    """
    blade, _ = selected_prop()
    with corrected_propulsion(P_ACC_SHAFT if p_acc is None else p_acc, **state):
        r = prop.level_flight_point(blade, V, h, blade["ratio"], blade["dbeta"],
                                    m=m)
        if r is None or bsfc_c is None:
            return r
        r = dict(r)
        r["bsfc"] = bsfc_c
        r["mdot"] = bsfc_c / 3.6e6 * r["P_shaft"]
        return r


def climb_leg(m0, h_top=None, bands=5, dv=1.5, p_acc=None, bsfc_c=None, **state):
    """Time, fuel and ground distance to climb to cruise altitude, integrated."""
    blade, _ = selected_prop()
    h_top = pd.CRUISE_ALT if h_top is None else h_top
    dh = h_top / bands
    t = fuel = dist = 0.0
    m = m0
    ok = True
    v_prev = None
    with corrected_propulsion(P_ACC_SHAFT if p_acc is None else p_acc, **state):
        for i in range(bands):
            h = (i + 0.5) * dh
            rho, _, _ = pd.isa(h)
            vs = pd.stall_speed(m, rho, CLMAX)
            # The best-rate speed moves by ~1 m/s per kilometre of altitude, so
            # the full band is searched once and each later band only tracks the
            # previous optimum. Widening the tracking window changes the climb
            # time by less than the band discretisation; selfcheck asserts it.
            if v_prev is None:
                v_lo, v_hi = 1.15 * vs, 2.10 * vs
            else:
                v_lo, v_hi = v_prev - 2 * dv, v_prev + 2 * dv
            best = None
            V = max(v_lo, 1.10 * vs)
            while V <= v_hi:
                roc, r = prop.rate_of_climb(blade, V, h, m=m)
                if roc is not None and (best is None or roc > best[0]):
                    best = (roc, V, r)
                V += dv
            if best is None or best[0] <= 0.0:
                ok = False
                break
            v_prev = best[1]
            roc, V, r = best
            dt = dh / roc
            t += dt
            mdot = (r["mdot"] if bsfc_c is None
                    else bsfc_c / 3.6e6 * r.get("P_shaft",
                                                r["P_crank"] + prop.P_ACCESSORY))
            fuel += mdot * dt
            dist += V * dt * math.sqrt(max(0.0, 1.0 - (roc / V) ** 2))
            m -= mdot * dt
    return dict(t=t, fuel=fuel, dist=dist, ok=ok, m_end=m)


# ── the mission, integrated OUT AND BACK
# Layers 1-2, `prop` and `sys` all publish radius = range/2. That is only true if
# the outbound and return legs have the same drag and the same mass history. This
# aircraft releases 14 kg of stores at the turn and opens four cavities doing it,
# so neither holds: the return leg is lighter (better) and draggier (worse), and
# the two do not cancel. The mission below is integrated as two legs with the
# release between them, and the radius is the leg length that makes them equal.
FUEL_START = 0.10          # kg, layer 1's start/taxi/launch allowance (ALLOCATED)
LOITER_S = 1800.0          # s, layer 1's 30 min over the target
RESERVE_FRAC = 0.15        # layer 1's reserve fraction
NSTEP_LEG = 8              # mass steps per leg


def _mdot_table(V, h, m_hi, m_lo, n=5, p_acc=None, bsfc_c=None, **state):
    """Fuel flow sampled against mass, for the leg integration.

    Fuel flow varies smoothly and almost linearly with mass at fixed speed and
    altitude, so six samples and linear interpolation reproduce a point-by-point
    integration to well inside the fidelity of the BSFC model. `selfcheck()`
    asserts the interpolation error against a directly computed mid-point.
    """
    m_lo = min(m_lo, m_hi - 1e-6)
    tab = []
    for i in range(n):
        m = m_hi + (m_lo - m_hi) * i / (n - 1)
        r = cruise_point(V, h, m, p_acc=p_acc, bsfc_c=bsfc_c, **state)
        if r is None:
            return None
        tab.append((m, r["mdot"], r))
    return tab


def _mdot_at(tab, m):
    if m >= tab[0][0]:
        return tab[0][1]
    if m <= tab[-1][0]:
        return tab[-1][1]
    for i in range(len(tab) - 1):
        a, b = tab[i], tab[i + 1]
        if b[0] <= m <= a[0]:
            f = (a[0] - m) / (a[0] - b[0])
            return a[1] + f * (b[1] - a[1])
    return tab[-1][1]


def _leg(tab, V, m_start, fuel):
    """Distance flown burning `fuel` from `m_start`, integrated in mass steps."""
    dm = fuel / NSTEP_LEG
    m, dist = m_start, 0.0
    for _ in range(NSTEP_LEG):
        mdot = _mdot_at(tab, m - dm / 2.0)
        dist += V / mdot * dm
        m -= dm
    return dist


def mission(m0, V_cr=None, fuel_total=None, out_and_back=True, p_acc=None,
            store_release=True, bsfc_c=None, **state):
    """
    Radius, endurance and the fuel budget at a given take-off mass.

    out_and_back=False reproduces the range/2 convention every other module uses:
    one leg on the outbound polar, radius = range/2, stores never released.
    """
    # THE CRUISE SPEED IS DERIVED, NOT PUBLISHED. Layer 1 used to REQUIRE
    # 30 m/s at 3,000 m; at the re-baselined mass the aeroplane cannot hold it,
    # and layer 1 now derives V_CRUISE_DESIGN from its own maximum level speed
    # (V_CRUISE_DESIGN = VC_OVER_VH * V_MAX_LEVEL). Layer 2 imports the same
    # symbol. It is imported here for the same reason: typing 30 would be
    # flying a mission this aeroplane cannot fly.
    V_cr = pd.V_CRUISE_DESIGN if V_cr is None else V_cr
    fuel_total = pd.FUEL_MASS if fuel_total is None else fuel_total
    h = pd.CRUISE_ALT
    cl = climb_leg(m0 - FUEL_START, p_acc=p_acc, bsfc_c=bsfc_c, **state)
    if not cl["ok"]:
        return dict(ok=False, reason="cannot climb to cruise altitude")
    m_top = m0 - FUEL_START - cl["fuel"]
    f_reserve = RESERVE_FRAC * fuel_total
    f_avail = fuel_total - FUEL_START - cl["fuel"] - f_reserve
    if f_avail <= 0.0:
        return dict(ok=False, reason="climb and reserve consume the whole tank",
                    climb=cl, f_avail=f_avail)

    out_state = dict(state)
    out_state["bays"] = "loaded"
    back_state = dict(state)
    back_state["bays"] = "empty" if store_release else "loaded"
    m_drop = pd.STORE_MASS_TOTAL if store_release else 0.0

    tab_out = _mdot_table(V_cr, h, m_top, m_top - f_avail, p_acc=p_acc,
                          bsfc_c=bsfc_c, **out_state)
    if tab_out is None:
        return dict(ok=False, reason="cruise speed unreachable outbound", climb=cl)

    def solve(f_out):
        m_turn = m_top - f_out
        lp = cruise_point(V_cr, h, m_turn, p_acc=p_acc, bsfc_c=bsfc_c, **out_state)
        if lp is None:
            return None
        f_loit = lp["mdot"] * LOITER_S
        m_back0 = m_turn - f_loit - m_drop
        f_back = f_avail - f_out - f_loit
        if f_back <= 0.0:
            return None
        tab_b = _mdot_table(V_cr, h, m_back0, m_back0 - f_back, p_acc=p_acc,
                            bsfc_c=bsfc_c, **back_state)
        if tab_b is None:
            return None
        d_out = _leg(tab_out, V_cr, m_top, f_out)
        d_back = _leg(tab_b, V_cr, m_back0, f_back)
        return d_out, d_back, f_loit, lp

    if not out_and_back:
        r = solve(f_avail * 0.5)
        if r is None:
            return dict(ok=False, reason="cruise unreachable", climb=cl)
        _, _, f_loit, lp = r
        f_cruise = f_avail - f_loit
        rng = _leg(tab_out, V_cr, m_top, f_cruise)
        return dict(ok=True, climb=cl, f_loiter=f_loit, f_reserve=f_reserve,
                    f_cruise=f_cruise, range_km=rng / 1000.0,
                    radius_km=rng / 2000.0, V_cr=V_cr, m_top=m_top,
                    endurance_h=(f_cruise / lp["mdot"]) / 3600.0, point=lp,
                    out_and_back=False)

    lo, hi = 0.02 * f_avail, 0.95 * f_avail
    r_lo = solve(lo)
    r_hi = solve(hi)
    while r_hi is None and hi > lo * 1.05:      # shrink until the loiter fits
        hi *= 0.92
        r_hi = solve(hi)
    if r_lo is None or r_hi is None:
        return dict(ok=False, reason="no feasible out-and-back split", climb=cl)
    if r_hi[0] - r_hi[1] < 0.0:
        # even the largest feasible outbound leg is shorter than the return one:
        # the aircraft cannot fly a symmetric radius on this fuel.
        return dict(ok=False, reason="return leg outlasts every feasible outbound leg",
                    climb=cl)
    res = None
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        rm = solve(mid)
        if rm is None:
            hi = mid
            continue
        res = rm
        if abs(rm[0] - rm[1]) < 50.0:          # legs equal to within 50 m
            break
        if rm[0] - rm[1] < 0.0:
            lo = mid
        else:
            hi = mid
    if res is None:
        return dict(ok=False, reason="no feasible out-and-back split", climb=cl)
    d_out, d_back, f_loit, lp = res
    f_out = mid
    f_cruise = f_avail - f_loit
    return dict(ok=True, climb=cl, f_loiter=f_loit, f_reserve=f_reserve,
                f_cruise=f_cruise, f_out=f_out, f_back=f_cruise - f_out,
                radius_km=0.5 * (d_out + d_back) / 1000.0,
                range_km=(d_out + d_back) / 1000.0,
                d_out_km=d_out / 1000.0, d_back_km=d_back / 1000.0,
                V_cr=V_cr, m_top=m_top, point=lp, out_and_back=True,
                endurance_h=(f_cruise / lp["mdot"]) / 3600.0)


# ── the corrected coefficients, each read back from the module that computed it
def corrections():
    """Every layer-3 correction to a layer-1 coefficient, imported not typed.

    The 'layer 1' column is layer 1 AS IT NOW STANDS, not as it stood before it
    adopted this package. Most of these corrections are therefore already taken
    upstream and the change column is zero — which is the honest report, and is
    the same discovery section 1a makes about the masses. The two rows that are
    NOT zero are the live disagreements, and both are settled in the notes.
    """
    if "corr" in _CACHE:
        return _CACHE["corr"]
    _blade, ev = selected_prop()
    cr = ev["cruise"]
    lf = loft_moves()
    V, h = pd.V_CRUISE_DESIGN, pd.CRUISE_ALT
    st = cav.store_installed_drag(V, pd.RHO_CR, pd.MU_CR)
    ce = cav.cavity_drag_empty(V, pd.RHO_CR, pd.MU_CR)
    cd0_l1, k_l1, _, _ = polar(V, h, store_model="l1")
    cd0_new, k_new, _, _ = polar(V, h)
    cd0_cav, k_cav, _, _ = polar(V, h, store_model="cav_pub")
    cd0_box, k_box, _, _ = polar(V, h, store_model="l1", geom="l1box")
    cd0_e_l1, _, _, _ = polar(V, h, store_model="l1", bays="empty")
    cd0_e_new, _, _, _ = polar(V, h, bays="empty")
    cd0_e_cav, _, _, _ = polar(V, h, store_model="cav_pub", bays="empty")
    clo = _CACHE.get("closure")
    m_new = clo["stats"]["mtow"] if clo else mtow()
    ld = lambda c, k: 0.5 * math.sqrt(1 / (k * c))
    _CACHE["corr"] = [
        ("propeller efficiency at cruise", "-", sysm.PROP_ETA, cr["eta"],
         "prop", "BEMT blade design, converged"),
        ("BSFC at the cruise load", "kg/kWh", pd.ENG_BSFC_PARTIAL, cr["bsfc"],
         "prop", f"Willans line at {cr['load_frac']:.0%} load"),
        ("accessory shaft power", "W", 0.0, P_ACC_SHAFT,
         "sys", f"{P_ELEC_CRUISE:.0f} W electrical / {sysm.ALT_ETA:.2f} chain"),
        ("store carriage drag coefficient", "-", pd.CD_CAVITY, st["cd_eff"],
         "cav", "layer 1 restates cav; this is cav live"),
        ("empty-bay drag, four bays", "CD0", pd.CD_BAY_OPEN,
         pd.STORES_N * ce["dCD0"], "cav", "already adopted by layer 1 — see U-4"),
        ("fuselage wetted area", "m^2", pd.SWET_BODY, lf["swet_loaded"],
         "loft", "already adopted by layer 1"),
        ("  the box it replaced", "m^2", pd.SWET_FUSE, lf["swet_loaded"],
         "loft", "the historical correction, for scale"),
        ("CD0, loaded", "-", cd0_l1, cd0_new, "cav+loft", "composed"),
        ("  cav's own loaded polar", "-", cd0_new, cd0_cav, "cav",
         "U-4: open bays charged under installed stores"),
        ("CD0, stores gone", "-", cd0_e_l1, cd0_e_new, "cav+loft", "composed"),
        ("  cav's own empty-bay polar", "-", cd0_e_new, cd0_e_cav, "cav",
         "U-4: the bay penalty charged twice"),
        ("L/D max, loaded", "-", ld(cd0_l1, k_l1), ld(cd0_new, k_new),
         "cav+loft", "0.5*sqrt(1/(k*CD0))"),
        ("  on layer 1's old box body", "-", ld(cd0_box, k_box),
         ld(cd0_new, k_new), "loft", "what the real body was worth"),
        ("design cruise speed", "m/s", pd.V_CRUISE_DESIGN_L1, pd.V_CRUISE_DESIGN,
         "pd", "DERIVED from V_max, not published"),
        ("MTOW", "kg", MTOW_L1, m_new, "mass", "section 1 + the section 2 package"),
    ]
    return _CACHE["corr"]


# ── the adjudication
def adjudication():
    """Build the radius ladder. Each rung is one change, and every rung is run.

    When this file was written `prop` published 309 km and `sys` published 222 km
    for the same aeroplane and both said they had charged the alternator, and
    this section existed to say which was right. The two have since moved a long
    way towards each other — `prop`'s mission now closes at layer 1's DERIVED
    cruise speed rather than at the 30 m/s layer 1 used to require, and layer 1
    has adopted `prop`'s propeller efficiency and its part-load BSFC — so the
    section's job has changed from adjudicating a conflict to reporting a
    corroboration and saying what is left of the gap. The ladder is unchanged in
    shape, because the way to prove a corroboration is the same as the way to
    prove a conflict: run every rung.
    """
    if "adj" in _CACHE:
        return _CACHE["adj"]
    blade, _ = selected_prop()
    clo = _CACHE.get("closure")
    m_new = clo["stats"]["mtow"] if clo else mtow()

    def prop_rung(**kw):
        return _quiet(prop.mission, blade, **kw)["radius_m"] / 1000.0

    # layer 1's ORIGINAL coefficients — the ones it carried before it adopted
    # prop's — kept as pd symbols so the ladder shows what each adoption bought.
    l1_basis = dict(store_model="l1", out_and_back=False, store_release=False)
    rows = []
    rows.append(("A", f"layer 1 as published: Breguet, eta {sysm.PROP_ETA:.2f},"
                      f" BSFC {pd.ENG_BSFC_PARTIAL:.3f}",
                 sysm.MISSION["radius_km"], "pd (re-run by sys)", "published"))
    rows.append(("B", "sys: + the alternator charged to the crankshaft",
                 sysm.RADIUS_KM, "sys", "sys PUBLISHES this"))
    rows.append(("C", "prop: layer 1's coefficients, integrated not Breguet",
                 prop_rung(eta=sysm.PROP_ETA, bsfc_c=pd.ENG_BSFC_PARTIAL,
                           accessories=False), "prop", "method only"))
    rows.append(("D", "prop: + the alternator charged (its own list)",
                 prop_rung(eta=sysm.PROP_ETA, bsfc_c=pd.ENG_BSFC_PARTIAL,
                           accessories=True), "prop", "compare with B"))
    rows.append(("E", f"prop: + BEMT propeller efficiency, not"
                      f" {sysm.PROP_ETA:.2f}",
                 prop_rung(eta=None, bsfc_c=pd.ENG_BSFC_PARTIAL,
                           accessories=True), "prop", ""))
    rows.append(("F", "prop: + Willans-line BSFC at the actual cruise load",
                 prop_rung(eta=None, bsfc_c=None, accessories=True),
                 "prop", "prop PUBLISHES this"))
    # ── this file's ladder, starting from F's basis in this file's integrator
    r = mission(MTOW_L1, p_acc=prop.P_ACCESSORY, **l1_basis)
    rows.append(("G", "the same basis as F, in this file's own integrator",
                 r["radius_km"], "mass", "method check on F"))
    r = mission(MTOW_L1, **l1_basis)
    rows.append(("H", "+ sys's electrical load, not layer 1's printed list",
                 r["radius_km"], "mass+sys",
                 f"{P_ACC_SHAFT:.0f} W shaft, not {prop.P_ACCESSORY:.0f}"))
    r = mission(MTOW_L1, out_and_back=False, store_release=False)
    rows.append(("I", "+ cav's LIVE store drag (layer 1 restates it)",
                 r["radius_km"], "mass+cav+loft", "worth little: already adopted"))
    r = mission(m_new, out_and_back=False, store_release=False)
    rows.append(("J", "+ the MTOW this file's weight statement produces",
                 r["radius_km"], "mass", f"{m_new:.2f} kg, not {MTOW_L1:.2f}"))
    r_ob = mission(m_new)
    rows.append(("K", "+ out and back, stores released at the turn",
                 r_ob["radius_km"], "mass", "THE PUBLISHED NUMBER"))
    r_cons = mission(m_new, bsfc_c=pd.ENG_BSFC_CONS)
    rows.append(("L", f"K on layer 1's CONSERVATIVE BSFC"
                      f" {pd.ENG_BSFC_CONS:.2f}, not {pd.ENG_BSFC_PARTIAL:.3f}",
                 r_cons["radius_km"], "mass", "the band's lower edge"))
    r_dc = mission(m_new, store_model="cav_pub")
    rows.append(("M", "K on cav's own polar, with its bays charged twice",
                 r_dc["radius_km"], "cav", "U-4, for scale — NOT published"))
    _CACHE["adj"] = dict(rows=rows, best=r_ob, cons=r_cons, dc=r_dc, m=m_new)
    return _CACHE["adj"]


def launch_gate(m):
    """Catapult exit speed, launch kinetic energy, static T/W and climb gradient.

    The propeller is `prop`'s selected blade at its trimmed pitch, run to its
    wide-open-throttle equilibrium at the exit speed by `prop`'s own solver, and
    the drag it works against is this file's corrected polar. Layer 1's gate is
    T/W >= 0.30 at launch mass (pd.propulsion_report).
    """
    blade, _ = selected_prop()
    vs = pd.stall_speed(m, pd.RHO_SL, CLMAX)
    v_exit = 1.2 * vs
    with corrected_propulsion():
        la = prop.equilibrium_rpm(blade, v_exit, 0.0, blade["ratio"],
                                  blade["dbeta"], throttle=1.0, m=m)
        D, _, _, _ = _thrust_required_corrected(v_exit, 0.0, m=m)
    W = m * G0
    return dict(vs=vs, v_exit=v_exit, ke=0.5 * m * v_exit ** 2,
                T=la["T"] if la else float("nan"),
                tw=(la["T"] / W) if la else float("nan"),
                grad=((la["T"] - D) / W) if la else float("nan"), D=D, m=m)


CAT_TW_GATE = 0.30         # layer 1's own catapult gate, pd.propulsion_report()
ROC_CEILING = 0.5          # m/s, service-ceiling definition (ASSUMED, see below)


def ceiling(m, hi=8000.0, p_acc=None):
    """Altitude at which the best rate of climb falls to ROC_CEILING, by bisection."""
    blade, _ = selected_prop()

    def roc_at(h):
        rho, _, _ = pd.isa(h)
        vs = pd.stall_speed(m, rho, CLMAX)
        best = None
        V = 1.10 * vs
        with corrected_propulsion(P_ACC_SHAFT if p_acc is None else p_acc):
            while V <= 2.10 * vs:
                r, _ = prop.rate_of_climb(blade, V, h, m=m)
                if r is not None and (best is None or r > best):
                    best = r
                V += 1.0
        return -1.0 if best is None else best

    lo = 0.0
    if roc_at(lo) < ROC_CEILING:
        return 0.0, roc_at(lo)
    if roc_at(hi) >= ROC_CEILING:
        return hi, roc_at(hi)
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        if roc_at(mid) >= ROC_CEILING:
            lo = mid
        else:
            hi = mid
    return lo, roc_at(lo)


def best_roc(m, h, p_acc=None):
    blade, _ = selected_prop()
    rho, _, _ = pd.isa(h)
    vs = pd.stall_speed(m, rho, CLMAX)
    best = (None, None)
    V = 1.10 * vs
    with corrected_propulsion(P_ACC_SHAFT if p_acc is None else p_acc):
        while V <= 2.10 * vs:
            r, _ = prop.rate_of_climb(blade, V, h, m=m)
            if r is not None and (best[0] is None or r > best[0]):
                best = (r, V)
            V += 1.0
    return best


def best_speeds_corrected(m, h=None):
    """prop's own best-range / best-endurance search, on the corrected polar."""
    blade, _ = selected_prop()
    h = pd.CRUISE_ALT if h is None else h
    with corrected_propulsion():
        return prop.best_speeds(blade, h, m=m)


def performance_report():
    _hdr(3, "PERFORMANCE RE-BASELINED — every layer-3 correction at once")
    print("  3.1  THE CORRECTED COEFFICIENTS, each read back from its own module")
    print(f"\n    {'quantity':<34}{'unit':>8}{'layer 1':>11}{'corrected':>12}"
          f"{'change':>10}  {'src':<9}how")
    for name, unit, a_, b_, src, how in corrections():
        ch = "" if a_ == 0 else f"{b_/a_-1:+.1%}"
        print(f"    {name:<34}{unit:>8}{a_:11.4f}{b_:12.4f}{ch:>10}  {src:<9}{how}")

    print()
    print("─" * 92)
    print("  3.2  THE ADJUDICATION — prop's radius against sys's, re-run")
    print("─" * 92)
    adj = adjudication()
    rows = dict((r[0], r) for r in adj["rows"])
    print(f"    {'':<4}{'step':<58}{'radius':>9}   {'source':<20}note")
    for tag, label, km, src, note in adj["rows"]:
        print(f"    {tag:<4}{label:<58}{km:7.0f} km  {src:<20}{note}")
    gap = rows["F"][2] - rows["B"][2]
    alt_gap = rows["D"][2] - rows["B"][2]
    eta_gap = rows["E"][2] - rows["D"][2]
    bsfc_gap = rows["F"][2] - rows["E"][2]
    print()
    for ln in _wrap(
        f"VERDICT: THIS IS NOW A CORROBORATION, NOT A CONFLICT. `prop` publishes "
        f"{rows['F'][2]:.0f} km and `sys` publishes {rows['B'][2]:.0f} km — "
        f"{abs(gap):.0f} km apart, {abs(gap)/rows['B'][2]:.1%}. They were far "
        f"further apart when this section was written, and what closed the gap "
        f"was not an argument: `prop`'s mission now closes at layer 1's DERIVED "
        f"cruise speed "
        f"of {pd.V_CRUISE_DESIGN:.2f} m/s instead of the {pd.V_CRUISE_DESIGN_L1:.0f}"
        f" m/s layer 1 used to REQUIRE and could not hold at the re-baselined "
        f"mass, and layer 1 has adopted `prop`'s propeller efficiency and its "
        f"part-load BSFC. Two modules that never spoke, on two different methods "
        f"— `sys` closes Breguet and scales it by the shaft-power split, `prop` "
        f"integrates the burn against a BEMT propeller map — now agree to inside "
        f"four per cent. That is worth more as evidence than either number is on "
        f"its own, and it is reported as such.", indent=4):
        print(ln)
    print()
    for ln in _wrap(
        f"WHAT IS LEFT OF THE GAP, rung by rung. The alternator is confirmed: "
        f"rungs B and D are the two modules' own answers to the same question and "
        f"differ by {abs(alt_gap):.0f} km ({abs(alt_gap)/rows['B'][2]:.1%}), so "
        f"layer 1's un-charged {rows['A'][2]:.0f} km is high by "
        f"{1-rows['B'][2]/rows['A'][2]:.0%}. The BEMT propeller is worth "
        f"{eta_gap:+.0f} km at this cruise speed — essentially nothing, because "
        f"the derived speed sits close to where the blade was trimmed — and the "
        f"Willans-line BSFC {bsfc_gap:+.0f} km. Neither module is wrong about "
        f"what it computed; `sys` answers 'what does the alternator cost' and "
        f"`prop` answers 'what do this engine and this propeller actually do'.",
            indent=4):
        print(ln)
    print()
    for ln in _wrap(
        f"WHAT NEITHER OF THEM DOES, and it is the whole of this file's "
        f"correction. Both compute radius as range/2 on the loaded polar, which "
        f"this aircraft does not fly: it drops {pd.STORE_MASS_TOTAL:.0f} kg — "
        f"{pd.STORE_MASS_TOTAL/adj['m']:.0%} of its mass — at the turn and opens "
        f"four cavities doing it. Integrated as two legs with the release between "
        f"them the answer is {rows['K'][2]-rows['J'][2]:+.0f} km BETTER than the "
        f"range/2 convention ({rows['K'][2]/rows['J'][2]-1:+.0%}), because the "
        f"induced-drag saving on a leg flown that much lighter beats the open-bay "
        f"parasite drag. The mass correction is now nearly nil — rung J is "
        f"{rows['J'][2]-rows['I'][2]:+.0f} km for the {adj['m']-MTOW_L1:+.2f} kg "
        f"this file's statement revises layer 1 by — and so is the store-drag "
        f"correction ({rows['I'][2]-rows['H'][2]:+.0f} km), because layer 1 has "
        f"taken both. Rung M is the same mission on `cav`'s own published polar, "
        f"which charges four open bays under four installed stores and the "
        f"open-bay penalty twice again on the return leg: "
        f"{rows['M'][2]-rows['K'][2]:+.0f} km, {1-rows['M'][2]/rows['K'][2]:.0%}. "
        f"It is printed for scale and it is NOT the published number — see U-4.",
            indent=4):
        print(ln)
    b = adj["best"]
    print()
    print(f"    PUBLISHED FIGURE: mission radius {rows['K'][2]:.0f} km")
    print(f"      at {adj['m']:.2f} kg with {pd.FUEL_MASS:.2f} kg of fuel,"
          f" {pd.STORES_N} x {pd.STORE_MASS:.1f} kg released at the turn,")
    print(f"      {LOITER_S/60:.0f} min on task, {RESERVE_FRAC:.0%} reserve,"
          f" cruise {b['V_cr']:.2f} m/s (DERIVED) at {pd.CRUISE_ALT:,.0f} m.")
    print(f"      outbound {b['d_out_km']:.0f} km on {b['f_out']:.2f} kg,"
          f" return {b['d_back_km']:.0f} km on {b['f_back']:.2f} kg"
          f"  ({b['f_out']/b['f_back']-1:+.0%} more fuel for the same distance)")
    print(f"      total time aloft"
          f" {(b['endurance_h']*3600+b['climb']['t']+LOITER_S)/3600:.2f} h,"
          f" cruise endurance {b['endurance_h']:.2f} h.")
    print(f"      against layer 1's published {rows['A'][2]:.0f} km:"
          f" {rows['K'][2]/rows['A'][2]-1:+.0%}")
    print()
    for ln in _wrap(
        f"BAND, NOT A POINT. Rung L is the same mission on layer 1's own "
        f"conservative BSFC of {pd.ENG_BSFC_CONS:.2f} kg/kWh instead of the "
        f"{corrections()[1][3]:.3f} its Willans line gives: {rows['L'][2]:.0f} km. That single "
        f"assumption is worth {rows['K'][2]-rows['L'][2]:.0f} km — "
        f"{rows['K'][2]/rows['L'][2]-1:.0%} — which is larger than every other "
        f"correction in this table put together, and prop says plainly that its "
        f"Willans line rests on an assumed fmep and an assumed placement of the "
        f"manufacturer's published figure. Until there is a dyno the honest "
        f"statement is {rows['L'][2]:.0f}-{rows['K'][2]:.0f} km, and the "
        f"{rows['K'][2]:.0f} km above is the top of it. A dyno map is the "
        f"single highest-value test in the package: it is worth "
        f"{rows['K'][2]-rows['L'][2]:.0f} km of published radius.", indent=4):
        print(ln)
    return adj


def flight_envelope_report():
    print()
    print("─" * 92)
    print("  3.3  THE FLIGHT ENVELOPE AT THE NEW MASS")
    print("─" * 92)
    adj = adjudication()
    m_new, m_old = adj["m"], MTOW_L1
    print(f"    Everything below is the same function evaluated at {m_old:.2f} kg"
          f" and at {m_new:.2f} kg,")
    print(f"    on the corrected polar in both columns, so the column difference is"
          f" mass alone.")
    print(f"\n    {'quantity':<38}{'unit':>9}{'at '+format(m_old,'.2f'):>12}"
          f"{'at '+format(m_new,'.2f'):>12}{'change':>10}")

    def row(name, unit, a_, b_, fmt="{:12.2f}"):
        ch = "" if a_ in (0, None) else f"{b_/a_-1:+.1%}"
        print(f"    {name:<38}{unit:>9}" + fmt.format(a_) + fmt.format(b_)
              + f"{ch:>10}")

    vs_sl = [pd.stall_speed(m, pd.RHO_SL, CLMAX) for m in (m_old, m_new)]
    vs_cr = [pd.stall_speed(m, pd.RHO_CR, CLMAX) for m in (m_old, m_new)]
    row("wing loading", "kg/m^2", m_old / S, m_new / S)
    row("stall speed, sea level", "m/s", *vs_sl)
    row("stall speed, 3,000 m", "m/s", *vs_cr)
    row("manoeuvre speed V_A (sea level)", "m/s",
        vs_sl[0] * math.sqrt(sd.N_LIMIT_POS),
        vs_sl[1] * math.sqrt(vn_limits(m_new)["n_pos"]))
    g_old, g_new = launch_gate(m_old), launch_gate(m_new)
    row("catapult exit speed, 1.2 V_s", "m/s", g_old["v_exit"], g_new["v_exit"])
    row("catapult kinetic energy", "J", g_old["ke"], g_new["ke"], "{:12.0f}")
    row("launch thrust at exit speed", "N", g_old["T"], g_new["T"])
    row("static-ish launch T/W", "-", g_old["tw"], g_new["tw"])
    row("climb gradient at release", "-", g_old["grad"], g_new["grad"])
    roc0_o, v0_o = best_roc(m_old, 0.0)
    roc0_n, v0_n = best_roc(m_new, 0.0)
    row("best rate of climb, sea level", "m/s", roc0_o, roc0_n)
    row("  at speed", "m/s", v0_o, v0_n)
    roc3_o, _ = best_roc(m_old, pd.CRUISE_ALT)
    roc3_n, _ = best_roc(m_new, pd.CRUISE_ALT)
    row("best rate of climb, 3,000 m", "m/s", roc3_o, roc3_n)
    h_o, _ = ceiling(m_old)
    h_n, _ = ceiling(m_new)
    row(f"ceiling (RoC = {ROC_CEILING:.1f} m/s)", "m", h_o, h_n, "{:12.0f}")
    bs_o, bs_n = best_speeds_corrected(m_old), best_speeds_corrected(m_new)
    row("best-range speed", "m/s", bs_o["range"][0], bs_n["range"][0])
    row("best-endurance speed", "m/s", bs_o["endurance"][0], bs_n["endurance"][0])
    row("specific range at best-range V", "km/kg",
        bs_o["range"][0] / bs_o["range"][1]["mdot"] / 1000,
        bs_n["range"][0] / bs_n["range"][1]["mdot"] / 1000)
    cl_o = climb_leg(m_old)
    cl_n = climb_leg(m_new)
    row("time to climb to 3,000 m", "min", cl_o["t"] / 60, cl_n["t"] / 60)
    row("fuel to climb to 3,000 m", "kg", cl_o["fuel"], cl_n["fuel"])
    r_o = mission(m_old)
    row("mission radius, out and back", "km", r_o["radius_km"],
        adj["best"]["radius_km"], "{:12.0f}")
    row("cruise endurance", "h", r_o["endurance_h"], adj["best"]["endurance_h"])

    print()
    fails = []
    if g_new["tw"] < CAT_TW_GATE:
        fails.append(
            f"CATAPULT GATE FAILS. Layer 1 states T/W >= {CAT_TW_GATE:.2f} at launch "
            f"mass and publishes it as a pass. On prop's actual propeller at the "
            f"{g_new['v_exit']:.1f} m/s exit speed the thrust is {g_new['T']:.1f} N, "
            f"T/W {g_new['tw']:.3f} — a {1-g_new['tw']/CAT_TW_GATE:.0%} shortfall. "
            f"It already failed at {m_old:.2f} kg (T/W {g_old['tw']:.3f}); the mass "
            f"growth makes it {g_old['tw']/g_new['tw']-1:.0%} worse. prop's reading "
            f"— that a static T/W gate is the wrong criterion for an aircraft that "
            f"leaves the rail already flying at 1.2 V_s, and that the right one is "
            f"a climb gradient at release — is sound, and on that criterion the "
            f"gradient is {g_new['grad']:+.3f} against prop's proposed 0.08. But "
            f"layer 1's own published gate is not met and the ledger must say so.")
    if g_new["grad"] < 0.08:
        fails.append(
            f"CLIMB GRADIENT AT RELEASE is {g_new['grad']:.3f}, below prop's "
            f"proposed {0.08:.2f} replacement gate, on a standard day. prop's "
            f"{g_old['grad']:.3f} was computed at {m_old:.2f} kg.")
    if fails:
        for f in fails:
            print("    " + "─" * 86)
            for ln in _wrap(f, indent=4):
                print(ln)
    else:
        print(f"    Launch: T/W {g_new['tw']:.3f} against layer 1's"
              f" {CAT_TW_GATE:.2f} gate — PASSES.")
    print()
    m_gate = m_new * math.sqrt(g_old["ke"] / g_new["ke"])
    for ln in _wrap(
        f"THE CATAPULT ENERGY, and what it is now sensitive to. Launch kinetic "
        f"energy goes as m x V_exit^2 and V_exit as sqrt(m/(S CL_max)), so it "
        f"goes as m^2/S. This file used to publish it as the binding constraint — "
        f"over layer 1's rail on a mass that was a kilogramme too heavy, "
        f"and the kilogramme was the cross-layer double-count section 1a now "
        f"prevents. At the corrected mass the "
        f"requirement is {g_new['ke']:,.0f} J against layer 1's own "
        f"{g_old['ke']:,.0f} J, {g_new['ke']/g_old['ke']-1:+.2%}, and nothing has "
        f"to be bought. The exponent has not gone away though: on this wing the "
        f"rail is reached again at {m_gate:.2f} kg, only "
        f"{m_gate-m_new:+.2f} kg away, and section 5 shows the not-to-exceed "
        f"table allows several times that. The launcher is the first constraint "
        f"the growth allowance breaks, which is why the requirement in section 4b "
        f"is written at the NTE mass and not at today's.", indent=4):
        print(ln)
    return dict(g_old=g_old, g_new=g_new, vs_sl=vs_sl, vs_cr=vs_cr,
                roc0=(roc0_o, roc0_n), roc3=(roc3_o, roc3_n),
                ceiling=(h_o, h_n), bs=(bs_o, bs_n), m=(m_old, m_new))


# ═══════════════════════════════ 5. THE CLOSURE LOOP — does layer 2 still hold?
# Layer 2 froze its V-n envelope, its spanwise loads and its spar at 40.67 kg,
# and every one of those is a function of mass. The three context managers and
# the two functions below re-run LAYER 2's OWN code at the new mass rather than
# re-deriving any of it. sd is restored on exit and never edited.
class _sd_at:
    """Run layer 2's mass-dependent machinery at a different mass.

    `sd.spanwise_loads()`, `sd.tip_deflection()` and therefore the stiffness
    branch of `sd.spar_size()` all resolve `sd.MTOW` and `sd.W_MASS_FRAC` as
    module globals at call time. Substituting both is what makes layer 2's spar
    sizing answer the question 'what would you have sized at this mass'. The
    wing-mass fraction moves too, because the inertia relief is the wing's own
    weight and this file has a different wing.
    """

    def __init__(self, m, w_mass=None):
        self.m = m
        self.w = (wing_group_mass() if w_mass is None else w_mass) / m

    def __enter__(self):
        self._old = (sd.MTOW, sd.W_MASS_FRAC)
        sd.MTOW, sd.W_MASS_FRAC = self.m, self.w
        return self

    def __exit__(self, *exc):
        sd.MTOW, sd.W_MASS_FRAC = self._old
        return False


def vn_limits(m, rho=None):
    """Layer 2's V-n limits evaluated at mass m.

    The gust factors come from `sd.vn_diagram(m)`, which computes them at the
    mass it is given. The COMBINATION rule — positive limit is the larger of the
    UL5.2 manoeuvre minimum and the two gusts, negative is the more severe of the
    UL5.2 minimum, the down-gust and what the wing can reach inverted — is layer
    2's, applied here at the new mass because layer 2 evaluates it once, at
    import, and freezes the result in `sd.N_LIMIT_POS`. See UPSTREAM FINDING.
    """
    rho = pd.RHO_SL if rho is None else rho
    vn = sd.vn_diagram(m, rho)
    n_vc = vn["gusts"]["Vc"][0]
    n_vcmax = vn["gusts"]["VCmax"][0]
    n_pos = max(sd.N_LIMIT_MANOEUVRE, n_vc, n_vcmax)
    vs_neg = math.sqrt(2 * m * G0 / (rho * S * 0.8 * CLMAX))
    n_att = -(sd.V_CMAX / vs_neg) ** 2
    n_neg = min(sd.N_LIMIT_NEG_MIN, 2 - n_vc, n_att)
    return dict(n_pos=n_pos, n_neg=n_neg, n_vc=n_vc, n_vcmax=n_vcmax,
                n_att=n_att, vs=vn["vs1"], va=vn["vs1"] * math.sqrt(n_pos),
                driver=("gust at Vc" if n_pos == n_vc else
                        "gust at VCmax" if n_pos == n_vcmax else "UL5.2 minimum"))


def spar_at(m, w_mass=None, a_cap=None):
    """Layer 2's root loads and its own spar sizing, evaluated at mass m.

    `defl` is the tip deflection of the spar this call SIZES. `defl_as_sized` is
    the tip deflection of the cap area passed in `a_cap` — layer 2's as-built
    spar — carrying the loads at mass m, which is the number that says whether
    the existing structure is exceeded rather than what a new one would be.
    """
    lim = vn_limits(m)
    n_ult = lim["n_pos"] * sd.SF_ULT
    with _sd_at(m, w_mass):
        _ys, _w, shear, moment = sd.spanwise_loads(n_ult, m=m)
        M_ult, V_ult = moment[0], shear[0]
        sz = sd.spar_size(M_ult, V_ult)
        defl = sd.tip_deflection(sz["A_cap"], lim["n_pos"])
        defl_as = (None if a_cap is None
                   else sd.tip_deflection(a_cap, lim["n_pos"]))
    return dict(n_pos=lim["n_pos"], n_ult=n_ult, M_ult=M_ult, V_ult=V_ult,
                spar=sz, defl=defl, defl_as_sized=defl_as, lim=lim, m=m,
                defl_limit=sd.DEFL_LIMIT * B / 2)


def structural_closure_report():
    _hdr(4, "THE CLOSURE LOOP — is layer 2's structure still valid at this mass?")
    adj = adjudication()
    m_old, m_new = MTOW_L1, adj["m"]
    a = spar_at(m_old, w_mass=pd.WING_STRUCT_MASS)
    b = spar_at(m_new, a_cap=a["spar"]["A_cap"])
    print(f"  Layer 2 sized the wing at {m_old:.2f} kg. This file's statement, on")
    print(f"  layer 1's adopted closure package, is {m_new:.2f} kg"
          f" ({m_new/m_old-1:+.1%}). Everything")
    print(f"  below is layer 2's own function re-run at the second mass, with layer 2")
    print(f"  itself unmodified — sd.MTOW and sd.W_MASS_FRAC are substituted for the")
    print(f"  call and put back.")
    print(f"\n    {'quantity':<40}{'unit':>9}{'at '+format(m_old,'.2f'):>12}"
          f"{'at '+format(m_new,'.2f'):>12}{'change':>10}")

    def row(name, unit, x, y, fmt="{:12.3f}"):
        ch = "" if x == 0 else f"{y/x-1:+.1%}"
        print(f"    {name:<40}{unit:>9}" + fmt.format(x) + fmt.format(y) + f"{ch:>10}")

    row("gust load factor at V_c (15.2 m/s)", "g", a["lim"]["n_vc"], b["lim"]["n_vc"])
    row("gust load factor at V_Cmax", "g", a["lim"]["n_vcmax"], b["lim"]["n_vcmax"])
    row("positive limit load factor", "g", a["n_pos"], b["n_pos"])
    row("negative limit load factor", "g", a["lim"]["n_neg"], b["lim"]["n_neg"])
    row("ultimate root bending moment", "N.m", a["M_ult"], b["M_ult"], "{:12.1f}")
    row("ultimate root shear", "N", a["V_ult"], b["V_ult"], "{:12.1f}")
    row("cap area required", "mm^2", a["spar"]["A_cap"] * 1e6,
        b["spar"]["A_cap"] * 1e6, "{:12.1f}")
    row("  strength branch", "mm^2", a["spar"]["A_str"] * 1e6,
        b["spar"]["A_str"] * 1e6, "{:12.1f}")
    row("  stiffness branch", "mm^2", a["spar"]["A_stiff"] * 1e6,
        b["spar"]["A_stiff"] * 1e6, "{:12.1f}")
    row("web thickness required", "mm", a["spar"]["t_web"] * 1e3,
        b["spar"]["t_web"] * 1e3)
    row("tip deflection, spar re-sized", "mm", a["defl"] * 1e3, b["defl"] * 1e3,
        "{:12.1f}")
    row("tip deflection, layer 2's as-sized cap", "mm", a["defl"] * 1e3,
        b["defl_as_sized"] * 1e3, "{:12.1f}")
    print(f"    {'  against layer 2 allowable':<40}{'mm':>9}"
          f"{a['defl_limit']*1e3:12.1f}{b['defl_limit']*1e3:12.1f}")
    print(f"    {'spar driver':<40}{'-':>9}{a['spar']['driver']:>12}"
          f"{b['spar']['driver']:>12}")
    print(f"    {'web driver':<40}{'-':>9}{a['spar']['web_driver']:>12}"
          f"{b['spar']['web_driver']:>12}")

    print()
    d_m = m_new / m_old - 1
    for ln in _wrap(
        f"THE GUST RELIEF, AND WHY THE ANSWER IS SMALL. Layer 2's positive limit "
        f"is gust-critical at {sd.N_LIMIT_POS:.3f} g — it fell there from the "
        f"manoeuvre minimum when the wing loading rose with the re-baselined mass "
        f"— and it stays gust-critical at {b['n_pos']:.3f} g "
        f"({b['lim']['driver']}). n at V_c goes {a['lim']['n_vc']:.3f} -> "
        f"{b['lim']['n_vc']:.3f}, in the opposite direction to the mass, because "
        f"the discrete-gust mass parameter mu_g goes as wing loading and the "
        f"alleviation factor k_g rises with it: a heavier aeroplane on the same "
        f"wing responds LESS to the same gust. That is why the ultimate root "
        f"moment moves {b['M_ult']/a['M_ult']-1:+.2%} for a {d_m:+.2%} change of "
        f"mass rather than tracking it. "
        + (f"The mass change here is small — the composed statement is a REVISION "
           f"of layer 1's, not a stack of deltas on top of it, and section 1a is "
           f"why — so the loads barely move at all. The mechanism is stated "
           f"anyway because it is what makes the answer robust to the growth "
           f"section 5 budgets: at the not-to-exceed mass the same relief applies."
           if abs(d_m) < 0.02 else
           f"The gust relief gives back rather more than half of the mass growth. "
           f"This is the one place in the package where mass growth is partly "
           f"self-limiting."), indent=4):
        print(ln)

    ratio = b["spar"]["A_cap"] / a["spar"]["A_cap"]
    print()
    if b["spar"]["A_cap"] <= a["spar"]["A_cap"] * (1 + 1e-9):
        for ln in _wrap(
            f"THE SPAR HOLDS. The cap area layer 2 sized, "
            f"{a['spar']['A_cap']*1e6:.0f} mm^2, is {'still ' if ratio<1 else ''}"
            f"what the new mass asks for ({b['spar']['A_cap']*1e6:.0f} mm^2, "
            f"{ratio-1:+.1%}), because the sizing is "
            f"{b['spar']['driver']}-driven and the "
            f"{b['spar']['driver']} criterion is a deflection limit that the "
            f"reduced gust factor holds down. The spar is NOT the thing the mass "
            f"growth breaks.", indent=4):
            print(ln)
    else:
        for ln in _wrap(
            f"THE SPAR IS EXCEEDED. Layer 2 sized {a['spar']['A_cap']*1e6:.0f} mm^2 "
            f"of cap; at {m_new:.2f} kg the same criteria ask for "
            f"{b['spar']['A_cap']*1e6:.0f} mm^2 — {ratio-1:+.0%}. The tip "
            f"deflection of layer 2's as-sized cap at the new limit load is "
            f"{b['defl_as_sized']*1e3:.0f} mm against its own "
            f"{b['defl_limit']*1e3:.0f} mm allowable "
            f"({sd.DEFL_LIMIT:.0%} of semi-span) — "
            f"{b['defl_as_sized']/b['defl_limit']-1:+.1%}. Re-sizing costs "
            f"{(ratio-1)*structural_masses()['wing']*0.5:.2f} kg of cap on a "
            f"first-order scaling of the spar fraction of the wing, which feeds "
            f"straight back into the statement in section 1.", indent=4):
            print(ln)
    return dict(a=a, b=b)


# ═══════════════════════════════════════════════ 5. THE RESIZE
# Layer 1 states its own sizing driver in one line: "wing loading is set by the
# catapult, not by cruise: launch kinetic energy goes as m*v_to^2 and v_to goes
# as sqrt(W/S)". Composing those gives KE = 1.44 * m^2 * g / (rho * S * CL_max),
# so the launch energy goes as m^2/S and the wing area that holds it fixed goes
# as m^2. That is layer 1's relation, not a new one, and it is what the resize
# iterates. The catapult is a fixed ground installation — layer 1 calls it the
# largest in the family — so its energy is treated as a hard constraint and the
# aeroplane is resized to it, rather than the other way round.
def launch_ke(m, S_=None, rho=None):
    """Layer 1's launch kinetic energy at 1.2 V_s, as a closed expression."""
    S_ = S if S_ is None else S_
    rho = pd.RHO_SL if rho is None else rho
    return 0.5 * m * (1.2 * math.sqrt(2 * m * G0 / (rho * S_ * CLMAX))) ** 2


def wing_area_for_ke(m, ke):
    """The wing area that holds the launch energy at `ke` for a mass m."""
    return 1.44 * m * m * G0 / (pd.RHO_SL * CLMAX * ke)


def spar_fraction():
    """Fraction of the wing structural mass that scales with LOAD, not with AREA.

    Taken from `lam` by integrating its own running-mass function twice: once as
    built, and once with the 0-degree cap plies and the shear web removed. What
    is left — skins, ribs, aileron, bondlines, paint — is minimum-gauge and
    scales with area. If `lam` is absent the split is an ASSUMPTION and is
    labelled as one in the report.
    """
    if "fspar" in _CACHE:
        return _CACHE["fspar"]
    if HAVE_LAM and hasattr(lam, "wing_running_mass"):
        wm = lam.wing_mass()
        sk = wm["sk"]
        skm = {"solid": sk["solid"]["mass"], "sandwich": sk["sandwich"]["mass"]}
        n = 200
        dy = lam.SEMI / n
        tot = sum(lam.wing_running_mass((i + .5) * dy, sk, wm["n_cap_fn"],
                                        wm["web"][2]["t"], wm["rib_am"], skm) * dy
                  for i in range(n)) * 2
        non = sum(lam.wing_running_mass((i + .5) * dy, sk, lambda y: 0.0, 0.0,
                                        wm["rib_am"], skm) * dy
                  for i in range(n)) * 2
        _CACHE["fspar"] = ((tot - non) / tot, "lam, by re-integration")
    else:
        _CACHE["fspar"] = (0.30, "ASSUMED — lam absent")
    return _CACHE["fspar"]


class _wing_geometry:
    """Substitute a resized wing (and the tail that its volume coefficients ask
    for) into layer 1, run layer 1's and cav's own drag build-up on it, and put
    layer 1 back. Aspect ratio, taper, thickness and tail arm are all held; only
    the areas and the lengths that follow from them change.
    """
    KEYS = ("S_REF", "B_SPAN", "C_ROOT", "C_TIP", "MAC", "Y_MAC",
            "SWET_WING", "S_HT", "S_VT", "SWET_HT", "SWET_VT")

    def __init__(self, S_new):
        f = S_new / pd.S_REF
        self.mac = pd.MAC * math.sqrt(f)
        self.new = dict(
            S_REF=S_new, B_SPAN=pd.B_SPAN * math.sqrt(f),
            C_ROOT=pd.C_ROOT * math.sqrt(f), C_TIP=pd.C_TIP * math.sqrt(f),
            MAC=self.mac, Y_MAC=pd.Y_MAC * math.sqrt(f),
            SWET_WING=2 * S_new * (1 + 0.2 * pd.TC_WING),
            # tail volume coefficients held on a fixed tail arm:
            # S_HT = Vh * S * MAC / l  ->  S_HT scales as S^1.5
            S_HT=pd.S_HT * f ** 1.5, S_VT=pd.S_VT * f ** 1.5,
            SWET_HT=2 * pd.S_HT * f ** 1.5 * (1 + 0.2 * pd.TC_TAIL),
            SWET_VT=2 * pd.S_VT * f ** 1.5 * (1 + 0.2 * pd.TC_TAIL))

    def __enter__(self):
        self.old = {k: getattr(pd, k) for k in self.KEYS}
        for k, v in self.new.items():
            setattr(pd, k, v)
        self._s = _SREF[0]
        _SREF[0] = self.new["S_REF"]
        prop._CLIMB_CACHE.clear()
        prop._SPEED_CACHE.clear()
        return self

    def __exit__(self, *exc):
        for k, v in self.old.items():
            setattr(pd, k, v)
        _SREF[0] = self._s
        prop._CLIMB_CACHE.clear()
        prop._SPEED_CACHE.clear()
        return False


def resize(ke_target=None, n_stores=None, fuel=None, S_fixed=None, n_iter=400):
    """Iterate layer 1's sizing relations to convergence at a fixed launch energy.

    The loop is: a mass gives a wing area through the catapult relation, the wing
    area and the mass give a wing and an empennage mass through the load/area
    split above, and those give a mass. Everything else in the statement is
    carried across unchanged, because nothing else in it is a function of wing
    area. Returns the converged point, or the fixed-geometry point if S_fixed is
    given (which is the load-shedding variant of the same question).
    """
    ke_target = launch_ke(MTOW_L1) if ke_target is None else ke_target
    n_stores = pd.STORES_N if n_stores is None else n_stores
    fuel = pd.FUEL_MASS if fuel is None else fuel
    clo = _CACHE.get("closure")
    base = clo["items"] if clo else statement()
    st = structural_masses()
    f_sp, f_src = spar_fraction()
    m_w0, m_t0 = st["wing"], st["surf"]
    m_boom = st["boom"]
    # everything that is NOT a function of wing area, from the adopted statement
    m_other = (sum(m for g, n, m, a, _, _ in base if g != "USEFUL LOAD")
               - m_w0 - m_t0 - m_boom)
    n_ult0 = vn_limits(MTOW_L1)["n_pos"] * sd.SF_ULT

    m = m_other + m_w0 + m_t0 + m_boom + fuel + n_stores * pd.STORE_MASS
    S_ = S if S_fixed is None else S_fixed
    hist = []
    for _ in range(n_iter):
        S_ = wing_area_for_ke(m, ke_target) if S_fixed is None else S_fixed
        f = S_ / S
        n_ult = vn_limits(m, )["n_pos"] * sd.SF_ULT
        m_w = m_w0 * (f_sp * (n_ult * m) / (n_ult0 * MTOW_L1) * math.sqrt(f)
                      + (1 - f_sp) * f)
        m_t = m_t0 * f ** 1.5
        m_new = m_other + m_w + m_t + m_boom + fuel + n_stores * pd.STORE_MASS
        hist.append((S_, m_new))
        done = abs(m_new - m) < 1e-12
        m = m_new
        if done:
            break
    # one last pass so that the reported area is the area the reported mass asks
    # for, rather than the one the previous iterate asked for
    if S_fixed is None:
        S_ = wing_area_for_ke(m, ke_target)
    return dict(S=S_, m=m, m_wing=m_w, m_tail=m_t + m_boom, m_other=m_other,
                fuel=fuel, n_stores=n_stores, f_spar=f_sp, f_spar_src=f_src,
                ke=launch_ke(m, S_), ke_target=ke_target, hist=hist,
                mac=MAC * math.sqrt(S_ / S), n_ult=n_ult,
                wl=m / S_, vs=pd.stall_speed(m, pd.RHO_SL, CLMAX),
                converged=(len(hist) > 1
                           and abs(hist[-1][1] - hist[-2][1]) < 1e-9))


def resized_statement(rz):
    """The adopted statement with the resized wing, empennage and load-out."""
    clo = _CACHE.get("closure")
    base = clo["items"] if clo else statement()
    st = structural_masses()
    out = []
    n = 0
    for g, name, m_, a, src, basis in base:
        if name.startswith("wing (box"):
            m_ = rz["m_wing"]
            if rz.get("mac") is not None:
                # the wing box sits at 42% of ITS OWN mean chord, so a longer
                # MAC moves the wing's own centre of mass as well as the datum
                a = X_QC_MAC + (0.42 - 0.25) * rz["mac"]
        elif name.startswith("empennage"):
            m_ = rz["m_tail"]
        elif name.startswith("fuel,"):
            m_ = rz["fuel"]
        elif name.startswith("store "):
            n += 1
            if n > rz["n_stores"]:
                continue
        out.append((g, name, m_, a, src, basis))
    return out


def stores_for_ke(ke_target=None, fuel=None):
    """The largest whole number of stores the catapult can launch, frozen wing."""
    ke_target = launch_ke(MTOW_L1) if ke_target is None else ke_target
    for n in range(pd.STORES_N, -1, -1):
        rz = resize(ke_target, n_stores=n, fuel=fuel, S_fixed=S)
        if rz["ke"] <= ke_target:
            return n, rz
    return 0, resize(ke_target, n_stores=0, fuel=fuel, S_fixed=S)


def resize_report():
    print()
    print("─" * 92)
    print("  4b. THE RESIZE — what it takes to put the launch energy back")
    print("─" * 92)
    adj = adjudication()
    m_frozen = adj["m"]
    ke0 = launch_ke(MTOW_L1)
    f_sp, f_src = spar_fraction()
    for ln in _wrap(
        f"Layer 1 sizes the wing from the catapult and says so: 'launch kinetic "
        f"energy goes as m*v_to^2 and v_to goes as sqrt(W/S)'. Composing those two "
        f"gives KE = 1.44 m^2 g / (rho S CL_max) — the launch energy goes as "
        f"m^2/S — and the wing area that holds it fixed therefore goes as m^2. "
        f"That is layer 1's own relation and it is what is iterated below. The "
        f"catapult is a fixed ground installation, so its energy is the "
        f"constraint and the aeroplane is resized to it.", indent=4):
        print(ln)
    print()
    for ln in _wrap(
        f"The wing mass in the loop is split into the part that scales with LOAD "
        f"(the 0-degree cap plies and the shear web, which go as n_ult*m*sqrt(S)) "
        f"and the part that scales with AREA (skins, ribs, aileron, bondlines, "
        f"paint, all at minimum gauge, which go as S). The split is "
        f"{f_sp:.1%}/{1-f_sp:.1%} and it comes from {f_src}: `lam`'s own running-"
        f"mass function integrated twice, once as built and once with the caps and "
        f"the web deleted. That {1-f_sp:.0%} area-proportional share is what makes "
        f"the loop expensive — a bigger wing is nearly all minimum-gauge skin, and "
        f"it does not shrink when the load falls. The empennage follows the tail "
        f"volume coefficients on a fixed tail arm, so it goes as S^1.5.",
            indent=4):
        print(ln)

    rz_wing = resize()
    n_ok, rz_n = stores_for_ke()
    opts = []
    ke_frozen = launch_ke(m_frozen, S)
    opts.append((f"O1  frozen wing, {pd.STORES_N} stores, catapult "
                 + ("as built" if ke_frozen <= ke0 * (1 + 1e-9) else "uprated"),
                 S, m_frozen, pd.STORES_N, pd.FUEL_MASS, None))
    for n_ in (3, 2, 1):
        r_ = resize(ke0, n_stores=n_, S_fixed=S)
        opts.append((f"O{5-n_}  frozen wing, {n_} store{'s' if n_ != 1 else ''},"
                     f" catapult as built", S, r_["m"], n_, pd.FUEL_MASS, r_))
    opts.append(("O5  wing resized to the catapult, 4 stores",
                 rz_wing["S"], rz_wing["m"], pd.STORES_N, pd.FUEL_MASS, rz_wing))

    print(f"\n    {'option':<48}{'S m^2':>7}{'MTOW':>8}{'W/S':>7}{'V_s':>7}"
          f"{'launch KE':>11}{'vs gate':>9}")
    for label, S_, m_, n_, fu_, _r in opts:
        ke = launch_ke(m_, S_)
        print(f"    {label:<48}{S_:7.3f}{m_:8.2f}{m_/S_:7.2f}"
              f"{pd.stall_speed(m_, pd.RHO_SL, CLMAX):7.2f}{ke:11,.0f}"
              f"{ke/ke0-1:+9.0%}")
    print(f"    {'layer 1 as published, for reference':<48}{S:7.3f}{MTOW_L1:8.2f}"
          f"{MTOW_L1/S:7.2f}{pd.stall_speed(MTOW_L1, pd.RHO_SL, CLMAX):7.2f}"
          f"{ke0:11,.0f}{0.0:+9.0%}")

    print(f"\n    MISSION AND BALANCE AT EACH POINT")
    print(f"    Each option is balanced on its OWN least wing shift, because the "
          f"shift the\n    closure package needed was sized at the four-store mass.")
    print(f"    {'option':<48}{'radius':>9}{'endur h':>9}{'shift':>8}{'CG aft':>9}"
          f"{'SM aft':>8}  verdict")
    results = []
    for label, S_, m_, n_, fu_, r_ in opts:
        if abs(S_ - S) < 1e-9:
            mi = mission(m_, fuel_total=fu_)
            items = resized_statement(r_) if r_ else (
                _CACHE["closure"]["items"] if "closure" in _CACHE else statement())
            # sized on cav's downwash gradient, the same pessimistic end of the
            # neutral-point band layer 1 sized its own adopted shift against
            sh_ = wing_shift_to_close(items, deps_da=pd.DEPS_DA_VLM,
                                      n_stores=n_)
            sh_ = _CACHE["closure"]["shift"] if sh_ is None else sh_
            es = envelope_stats(items, wing_shift=sh_, n_stores=n_,
                                deps_da=pd.DEPS_DA_VLM)
        else:
            with _wing_geometry(S_):
                mi = mission(m_, fuel_total=fu_)
            items = resized_statement(r_)
            sh_ = _CACHE["closure"]["shift"]
            es = envelope_stats(items, wing_shift=sh_,
                                mac=r_["mac"],
                                x_np=np_of_shift(sh_, pd.DEPS_DA_VLM),
                                n_stores=n_)
        ke_r = launch_ke(m_, S_) / ke0
        ok_ke = ke_r <= 1.001
        ok_cg = SM_GATE_LO - 1e-6 <= es["sm_aft"] <= SM_GATE_HI + 1e-6
        bad = [x for x in ("balance" if not ok_cg else "",
                           "mission" if not mi["ok"] else "") if x]
        verdict = (("closes" if ok_ke else
                    f"needs a {ke_r-1:+.0%} catapult") if not bad
                   else " and ".join(bad) + " fails")
        results.append((label, S_, m_, n_, mi, es, ok_ke, ok_cg, sh_))
        print(f"    {label:<48}{mi['radius_km']:7.0f} km{mi['endurance_h']:9.2f}"
              f"{sh_*1000:6.0f}mm{es['aft']:9.2%}{es['sm_aft']:8.2%}  {verdict}")

    o1, o5 = results[0], results[-1]
    o2 = [r for r in results if r[3] == 2][0]
    # the mass at which the frozen wing exactly reaches layer 1's launch energy.
    # KE goes as m^2 at fixed S, so it inverts in closed form.
    m_ke = m_frozen * math.sqrt(ke0 / launch_ke(m_frozen, S))
    print()
    if launch_ke(m_frozen, S) <= ke0 * (1 + 1e-9):
        for ln in _wrap(
            f"THE CATAPULT IS MET, AND THAT IS A CHANGE. This section used to "
            f"report the launcher as the binding constraint, because the composed "
            f"statement was {adoption_double_count()['dmtow']:+.2f} kg heavy — the "
            f"cross-layer double-count section 1a now prevents — and launch energy "
            f"goes as m^2. At the corrected {m_frozen:.2f} kg the four-store point "
            f"needs {launch_ke(m_frozen, S):,.0f} J against the {ke0:,.0f} J layer "
            f"1's own mass implies: {launch_ke(m_frozen, S)/ke0-1:+.2%}. Nothing "
            f"has to be bought. What the relation says instead is how much room "
            f"there is: the frozen wing reaches layer 1's energy at "
            f"{m_ke:.2f} kg, which is {m_ke-m_frozen:+.2f} kg of growth — "
            f"{(m_ke-m_frozen)/m_frozen:.1%} of MTOW — and the not-to-exceed table "
            f"in section 5 allows a great deal more than that. The catapult is not "
            f"the constraint today and it is the first thing that becomes one.",
                indent=4):
            print(ln)
    else:
        for ln in _wrap(
            f"THE CATAPULT IS THE BINDING CONSTRAINT. The four-store point needs "
            f"{launch_ke(m_frozen, S):,.0f} J against layer 1's {ke0:,.0f} J, "
            f"{launch_ke(m_frozen, S)/ke0-1:+.0%}, and the rail is a fixed ground "
            f"installation. The two ways out are below and neither is free.",
                indent=4):
            print(ln)
    print()
    for ln in _wrap(
        f"GROWING THE WING IS STILL THE WRONG DIRECTION, and it is worth saying "
        f"why while the option is cheap rather than after it is needed. Holding "
        f"the launch energy with four stores asks for {rz_wing['S']:.3f} m^2 "
        f"({rz_wing['S']/S-1:+.1%}, a {math.sqrt(sd.AR*rz_wing['S']):.2f} m span) "
        f"at {rz_wing['m']:.2f} kg. The loop converges — gain "
        f"{abs((rz_wing['m']-m_frozen)/(rz_wing['S']-S)) * (2*rz_wing['S']/rz_wing['m']) if abs(rz_wing['S']-S) > 1e-9 else 0.0:.2f}, "
        f"below one — but it converges slowly and expensively, because "
        f"{1-f_sp:.0%} of any added wing is minimum-gauge skin that buys no load "
        f"capability and every square metre of it is wetted area. On this "
        f"airframe a kilogramme of growth asks for "
        f"{(wing_area_for_ke(m_frozen+1.0, ke0)-S)*1e4:.0f} cm^2 of extra wing to "
        f"hold the launch energy, and that wing brings its own mass back into the "
        f"loop. The resize is a contingency, not a design.", indent=4):
        print(ln)
    print()
    for ln in _wrap(
        f"SHEDDING LOAD IS THE OTHER LEVER, and it is the one that is free. At the "
        f"frozen geometry the catapult launches all {n_ok} store"
        f"{'s' if n_ok != 1 else ''} inside its published energy. Two stores sit "
        f"{1-launch_ke(o2[2], S)/ke0:.0%} BELOW it at {o2[2]:.2f} kg, and the "
        f"radius goes UP to {o2[4]['radius_km']:.0f} km "
        f"({o2[4]['radius_km']/o1[4]['radius_km']-1:+.0%}) because "
        f"{pd.STORE_MASS*2:.0f} kg have left the aeroplane. A four-store 26-M and "
        f"a two-store 26-M are different products and that is a programme "
        f"decision, not an engineering one — but it is now a CHOICE rather than a "
        f"fallback, which is the difference this correction makes.", indent=4):
        print(ln)
    print()
    for ln in _wrap(
        f"WHAT THE PACKAGE SHOULD CARRY: the frozen geometry at {m_frozen:.2f} kg "
        f"with layer 1's adopted closure package"
        + (f" and the further {o1[8]*1000:.1f} mm of wing station section 2b sizes"
           if o1[8] > 1e-6 else "")
        + f", four stores, and a CATAPULT REQUIREMENT of "
        f"{launch_ke(m_frozen, S):,.0f} J at "
        f"{1.2*pd.stall_speed(m_frozen, pd.RHO_SL, CLMAX):.1f} m/s exit speed. "
        f"That is {launch_ke(m_frozen, S)/ke0-1:+.2%} on what layer 1 assumed, so "
        f"it is the rail the programme already believes it has — but section 5 "
        f"shows the requirement must be WRITTEN at the not-to-exceed mass and not "
        f"at today's, because energy goes as m^2 and the growth allowance does "
        f"not. The two-store variant stays frozen as the fallback product; it is "
        f"{o2[2]:.2f} kg, {o2[4]['radius_km']:.0f} km, and it needs nothing "
        f"bought under any growth scenario in this file.", indent=4):
        print(ln)
    print(f"\n    {'':<30}{'FROZEN (O1)':>16}{'2-STORE (O3)':>16}")
    for tag, a_, b_, f_ in (("wing area, m^2", S, S, "{:16.3f}"),
                            ("MTOW, kg", o1[2], o2[2], "{:16.2f}"),
                            ("stores carried", pd.STORES_N, 2, "{:16.0f}"),
                            ("launch energy, J", launch_ke(o1[2], S),
                             launch_ke(o2[2], S), "{:16,.0f}"),
                            ("energy vs layer 1", launch_ke(o1[2], S) / ke0 - 1,
                             launch_ke(o2[2], S) / ke0 - 1, "{:+16.1%}"),
                            ("growth to the energy gate, kg",
                             m_ke - o1[2],
                             o2[2] * math.sqrt(ke0 / launch_ke(o2[2], S)) - o2[2],
                             "{:+16.2f}"),
                            ("stall speed SL, m/s",
                             pd.stall_speed(o1[2], pd.RHO_SL, CLMAX),
                             pd.stall_speed(o2[2], pd.RHO_SL, CLMAX), "{:16.2f}"),
                            ("radius, km", o1[4]["radius_km"],
                             o2[4]["radius_km"], "{:16.0f}"),
                            ("aft static margin", o1[5]["sm_aft"],
                             o2[5]["sm_aft"], "{:16.2%}"),
                            ("wing station shift, mm", o1[8] * 1000,
                             o2[8] * 1000, "{:16.1f}")):
        print(f"    {tag:<30}" + f_.format(a_) + f_.format(b_))
    _CACHE["resize"] = dict(opts=results, wing=rz_wing, n_ok=n_ok, ke0=ke0,
                            frozen=o1, adopted=o2, big=o5)
    return _CACHE["resize"]


# ═══════════════════════════════════════════════ 6. WEIGHT CONTROL
# Growth allowances by basis. These are a CONVENTION, not a calculation: the
# numbers below are the ones this file adopts and they are ASSUMED. They are
# applied to what has NOT been weighed, which here is everything.
GROWTH_ALLOWANCE = {"CALCULATED": 0.05, "CITED": 0.02,
                    "ESTIMATED": 0.15, "ALLOCATED": 0.25}
OWNER = {"STRUCTURE": "lam / flutter", "PROPULSION": "install / prop",
         "SYSTEMS": "dyn / sys", "RECOVERY": "rec",
         "LAUNCH INTERFACE": "sd", "PAYLOAD PROVISIONS": "cav",
         "USEFUL LOAD": "operator"}


def fuselage_check():
    """The fuselage, which used to be the largest un-sized line and is not now.

    This function used to multiply `lam`'s shell laminate by `loft`'s wetted area
    to put a SKIN-ONLY LOWER BOUND on layer 1's fuselage allocation, because
    nothing in the package had sized the fuselage and the bound was the cheapest
    check available. `lam` has since closed a thirteen-item fuselage and layer 1
    restates its total, so the bound is superseded by the thing it was bounding.
    Both are returned: `m_shell` is the old skin-only bound, `m_lam` is the
    designed build-up, and the gap between them is the frames, keel, cutout
    reinforcement, firewall, pads, paint and bondlines the bound could not see.
    """
    if not (HAVE_LAM and hasattr(lam, "fuse_shell")):
        return None
    stack, _d, _ec, t_face, t_core = lam.fuse_shell()
    am = lam.laminate_mass_per_area(lam.plain(stack))
    swet = loft_moves()["swet_loaded"]
    st = structural_masses()
    return dict(am=am, swet=swet, m_shell=am * swet, t_face=t_face,
                t_core=t_core, m_l1=l1_part("fuselage shell")[0],
                m_lam=st["fuse"], items=st["fuse_items"])


def soft_mass(items=None):
    """Empty mass still carried as a layout estimate or a bare allocation."""
    items = statement() if items is None else items
    return sum(m for g, _n, m, _a, _s, b in items
               if b in ("ESTIMATED", "ALLOCATED") and g != "USEFUL LOAD")


def nte_budget():
    """Not-to-exceed mass per group, from the basis mix and the allowances."""
    items = (_CACHE["closure"]["items"] if "closure" in _CACHE else statement())
    out = []
    for g in GROUPS:
        rows = [r for r in items if r[0] == g]
        if not rows:
            continue
        m_ = sum(r[2] for r in rows)
        # the useful load does not GROW: the fuel is a tank size and the stores
        # are a specification. It is carried at its stated mass and any change to
        # it is a mission decision, not a weight-control event.
        nte = (m_ if g == "USEFUL LOAD"
               else sum(r[2] * (1 + GROWTH_ALLOWANCE[r[5]]) for r in rows))
        out.append((g, m_, nte, nte - m_, OWNER[g]))
    return out


def weight_control_report():
    _hdr(5, "WEIGHT CONTROL — the budget that has to be defended during the build")
    rz = _CACHE["resize"]
    ke0 = rz["ke0"]
    m_now = rz["frozen"][2]
    fc = fuselage_check()
    print(f"  Nothing in this statement has been on a scale. The difference between a")
    print(f"  computed mass and a weighed one is where light aircraft die, so the")
    print(f"  budget below is stated as NOT-TO-EXCEED per group, with a growth")
    print(f"  allowance that depends on how much design is behind each line.")
    print(f"\n    {'basis':<14}{'allowance':>11}   what it means")
    for b, a_ in GROWTH_ALLOWANCE.items():
        why = {"CALCULATED": "a module built it from geometry and material",
               "CITED": "a manufacturer's published figure",
               "ESTIMATED": "a layout estimate no module has replaced",
               "ALLOCATED": "a budget line with no design behind it"}[b]
        print(f"    {b:<14}{a_:11.0%}   {why}")
    print(f"    ASSUMED. The shape is conventional — allowance falls as fidelity")
    print(f"    rises — but the four numbers are this file's choice, not a citation.")

    print(f"\n  NOT-TO-EXCEED BY GROUP")
    print(f"    (the useful load carries no allowance: fuel is a tank size and"
          f" the stores are a specification)")
    print(f"    {'group':<22}{'now kg':>9}{'NTE kg':>9}{'margin':>9}   owner")
    tot_now = tot_nte = 0.0
    for g, m_, nte, marg, own in nte_budget():
        print(f"    {g:<22}{m_:9.3f}{nte:9.3f}{marg:9.3f}   {own}")
        tot_now += m_
        tot_nte += nte
    print(f"    {'TOTAL (MTOW)':<22}{tot_now:9.3f}{tot_nte:9.3f}"
          f"{tot_nte-tot_now:9.3f}")

    ke_nte = launch_ke(tot_nte, S)
    print(f"\n  WHAT THE NTE MTOW COSTS AT THE CATAPULT")
    print(f"    launch energy at {tot_now:.2f} kg (today)     {launch_ke(tot_now, S):9,.0f} J"
          f"  {launch_ke(tot_now,S)/ke0-1:+7.0%} on layer 1")
    print(f"    launch energy at {tot_nte:.2f} kg (NTE)       {ke_nte:9,.0f} J"
          f"  {ke_nte/ke0-1:+7.0%} on layer 1")
    for ln in _wrap(
        f"The catapult requirement written in section 4b must therefore be "
        f"specified at {ke_nte:,.0f} J, not {launch_ke(tot_now, S):,.0f} J. "
        f"Specifying the rail at today's mass buys a launcher with zero growth "
        f"margin on an airframe whose statement is "
        f"{sum(m for g,_,m,_,_,b in (_CACHE['closure']['items'] if 'closure' in _CACHE else statement()) if b in ('ESTIMATED','ALLOCATED') and g!='USEFUL LOAD')/empty_mass(_CACHE['closure']['items'] if 'closure' in _CACHE else statement()):.0%} "
        f"un-designed by mass. Energy goes as m^2, so the "
        f"{tot_nte/tot_now-1:.0%} of allowed growth is "
        f"{ke_nte/launch_ke(tot_now,S)-1:.0%} of launcher.", indent=4):
        print(ln)

    if fc:
        print(f"\n  THE LARGEST LINE IN THE STATEMENT, AND WHAT IS NOW BEHIND IT")
        print(f"    the old SKIN-ONLY bound this file used to publish:")
        print(f"      lam's shell laminate, areal mass           {fc['am']:7.3f} kg/m^2"
              f"   ({fc['t_face']*2e3:.2f} mm of face, {fc['t_core']*1e3:.2f} mm core)")
        print(f"      x loft's triangulated wetted area          {fc['swet']:7.3f} m^2")
        print(f"      = fuselage SHELL alone                     {fc['m_shell']:7.3f} kg")
        if fc.get("m_lam"):
            print(f"    lam's DESIGNED fuselage, {len(fc['items'])} items          "
                  f"{fc['m_lam']:7.3f} kg"
                  f"   {fc['m_lam']/fc['m_shell']-1:+.0%} on the bound")
            print(f"    layer 1 restates it as                       {fc['m_l1']:7.3f} kg"
                  f"   {fc['m_l1']/fc['m_lam']-1:+.1%}")
            print(f"    the four heaviest items lam builds:")
            for nm, m_, why in sorted(fc["items"], key=lambda r: -r[1])[:4]:
                print(f"      {nm:<44}{m_:7.3f} kg   {why[:34]}")
            for ln in _wrap(
                f"THE FINDING THIS FILE USED TO CARRY HERE IS CLOSED. It said the "
                f"fuselage was the largest un-sized line in the statement and that "
                f"a skin-only bound already exceeded its allocation. `lam` has "
                f"since built the fuselage properly — {len(fc['items'])} items, "
                f"{fc['m_lam']:.3f} kg — and layer 1 carries it. The bound was "
                f"{fc['m_shell']/fc['m_lam']-1:+.0%} out, low, which is the "
                f"direction a skin-only bound must be out in and is the reason it "
                f"was published as a bound rather than an estimate. What is left "
                f"un-designed is now {soft_mass():.2f} kg "
                f"— the RF mast cluster, the avionics box, the release gear, the "
                f"catapult shoe, the propeller and the alternator — and not one of "
                f"them is a structural item. R-MASS-1 is rewritten accordingly.",
                    indent=4):
                print(ln)
        else:
            for ln in _wrap(
                f"That is skin only, and it already exceeds layer 1's whole "
                f"fuselage line by {fc['m_shell']/fc['m_l1']-1:.0%}. `lam` is not "
                f"on the path in this run, so the bound is all there is.", indent=4):
                print(ln)

    it_ = statement()
    slack_aft = aft_mass_slack(it_, servo_spec()["x_tail"])
    slack_aft_v = aft_mass_slack(it_, servo_spec()["x_tail"],
                                 deps_da=pd.DEPS_DA_VLM)
    big = max(((n, m_) for g, n, m_, _a, _s, b in it_
               if b in ("ESTIMATED", "ALLOCATED") and g != "USEFUL LOAD"),
              key=lambda r: r[1])
    print(f"\n  THE PLAN")
    for i, (tag, text) in enumerate((
        ("R-MASS-1", f"TRACK STATIONS, NOT ONLY KILOGRAMMES. The not-to-exceed "
                     f"table above allows {tot_nte-tot_now:.2f} kg of growth. The "
                     f"CG envelope allows {slack_aft:.3f} kg of it at the "
                     f"empennage on layer 2's neutral point and "
                     f"{slack_aft_v:.3f} kg on cav's — between one and two orders "
                     f"of magnitude less. Mass is not the binding budget on this "
                     f"aeroplane and has not been since the wing station was "
                     f"reopened; BALANCE is. Acceptance: every weight-report line "
                     f"carries a station as well as a mass, and the monthly report "
                     f"prints the aft static margin, not only the total."),
        ("R-MASS-2", f"Weigh every part at first article and re-run this file with "
                     f"the weighed masses substituted for the computed ones. The "
                     f"basis column exists so that this is a substitution, not a "
                     f"rewrite. {soft_mass():.2f} kg — "
                     f"{soft_mass()/empty_mass():.0%} of the empty mass — has no "
                     f"design behind it at all, and the largest single such line "
                     f"is '{big[0]}' at {big[1]:.2f} kg."),
        ("R-MASS-3", f"Monthly weight report against the NTE table above, one "
                     f"owner per group as listed. A group over its NTE is a "
                     f"programme issue at the next review, not a note in a file."),
        ("R-MASS-4", f"No mass may be added without naming the group it comes out "
                     f"of, the station it sits at, and the catapult energy it "
                     f"adds. Every kilogramme is "
                     f"{launch_ke(m_now+0.5, S)-launch_ke(m_now-0.5, S):,.0f} J of "
                     f"launcher at this mass, and the rail is reached at "
                     f"{m_now*math.sqrt(ke0/launch_ke(m_now, S)):.2f} kg — "
                     f"{m_now*math.sqrt(ke0/launch_ke(m_now, S))-m_now:+.2f} kg "
                     f"away, well inside the NTE. The launcher is not the "
                     f"constraint today and it is the second one to break."),
        ("R-MASS-5", f"Freeze the two-store variant as the fallback product. It "
                     f"is {rz['adopted'][2]:.2f} kg, it launches "
                     f"{1-launch_ke(rz['adopted'][2], S)/ke0:.0%} inside the "
                     f"published energy, and it is the configuration that needs "
                     f"nothing bought under any growth scenario in this file."),
        ("R-MASS-6", f"RE-RUN THIS FILE WHENEVER LAYER 1 ADOPTS ANYTHING. The "
                     f"defect this revision fixes was not a wrong number, it was a "
                     f"stale assumption about what the upstream statement "
                     f"contained, and it survived a cross-audit because both files "
                     f"were individually right. `selfcheck()` now fails loudly on "
                     f"it. Acceptance: `python3 fischer26m_mass.py` is in the "
                     f"build gate, and a failure of the adoption guard is a "
                     f"blocking finding, not a warning."),
    ), 1):
        for ln in _wrap(f"{tag}: {text}", indent=4):
            print(ln)
    return dict(nte=tot_nte, ke_nte=ke_nte, fuse=fc)


def upstream_findings():
    _hdr(6, "UPSTREAM FINDINGS — defects found while running the other modules")
    print("  Nothing outside this file is edited. Each item names the file, what it")
    print("  does, and the number this file computes in its place. One of them is")
    print("  CLOSED: it was real, it was reported, and the owning module has since")
    print("  fixed it. It is kept so the closure is visible. The last entry is not")
    print("  a defect at all but a requirement this file's own numbers raise.")
    a = spar_at(MTOW_L1, w_mass=pd.WING_STRUCT_MASS)
    b = spar_at(adjudication()["m"], a_cap=a["spar"]["A_cap"])
    print(f"\n  U-1  fischer26m_sd.py, sd.vn_diagram(m, rho)")
    for ln in _wrap(
        f"vn_diagram() computes the gust load factors at the mass it is GIVEN but "
        f"returns n_pos = sd.N_LIMIT_POS and n_neg = sd.N_LIMIT_NEG, which are "
        f"module constants evaluated once at import at {MTOW_L1:.2f} kg. Called "
        f"off-design — which is the only reason to pass it a mass — it returns a "
        f"stale limit load factor alongside fresh gust factors, and the two "
        f"disagree. At {b['m']:.2f} kg the returned n_pos is "
        f"{sd.N_LIMIT_POS:.3f} g and the correct value is {b['n_pos']:.3f} g, a "
        f"{sd.N_LIMIT_POS/b['n_pos']-1:+.1%} error in the conservative direction. "
        f"Layer 2 itself never calls it off-design so nothing published is wrong; "
        f"this file does, and `vn_limits()` applies layer 2's own combination "
        f"rule at the new mass instead. Fix: return the max/min computed inside "
        f"the function rather than the module constants.", indent=7):
        print(ln)
    print(f"\n  U-2  fischer26m_sd.py, sd.W_MASS_FRAC  —  CLOSED, was a finding")
    for ln in _wrap(
        f"The spanwise inertia relief is W_MASS_FRAC = pd.WING_STRUCT_MASS/MTOW = "
        f"{pd.WING_STRUCT_MASS/MTOW_L1:.4f}. This file used to report that as "
        f"understated, because layer 1's wing was a {pd.STRUCT_BUDGET_L1:.2f} kg "
        f"three-row budget with nothing built up behind it. Layer 1 has since "
        f"re-baselined: WING_STRUCT_MASS is now `lam`'s ply-built box plus `dyn`'s "
        f"aileron servos plus the aileron balance lead, {pd.WING_STRUCT_MASS:.3f} "
        f"kg, and the same three lines of THIS statement come to "
        f"{wing_group_mass():.3f} kg — a difference of "
        f"{abs(wing_group_mass()-pd.WING_STRUCT_MASS)*1000:.0f} g, "
        f"{abs(wing_group_mass()/pd.WING_STRUCT_MASS-1):.2%}. The finding is "
        f"closed. What remains is a definition trap this file had to fall into "
        f"first: W_MASS_FRAC counts the WHOLE wing, so substituting the ply-built "
        f"BOX alone ({structural_masses()['wing']:.3f} kg) understates the relief "
        f"by the servos and the lead. `wing_group_mass()` is what is substituted "
        f"now, and it is read off the statement rather than assembled by hand. "
        f"The ultimate root moment at {b['m']:.2f} kg is {b['M_ult']:.0f} N.m "
        f"against {a['M_ult']:.0f} N.m at layer 1's mass, "
        f"{b['M_ult']/a['M_ult']-1:+.1%}, and NOT the {b['m']/MTOW_L1-1:+.1%} that "
        f"scaling the mass alone would give.", indent=7):
        print(ln)
    print(f"\n  U-3  fischer26m_pd.py, the catapult gate")
    g = launch_gate(MTOW_L1)
    for ln in _wrap(
        f"pd.propulsion_report() states 'Catapult gate is T/W >= "
        f"{CAT_TW_GATE:.2f} at launch mass' and prints a table of static thrusts "
        f"from an actuator-disc match that passes it. On `prop`'s actual blade at "
        f"the {g['v_exit']:.1f} m/s exit speed the thrust is {g['T']:.1f} N and "
        f"T/W is {g['tw']:.3f} — the gate fails at layer 1's OWN mass, before any "
        f"of this package's growth. `prop` reports this and argues the gate is the "
        f"wrong criterion; that argument is sound and is not the point. The point "
        f"is that layer 1 publishes a pass against a gate it does not meet.",
            indent=7):
        print(ln)
    print(f"\n  U-4  fischer26m_cav.py, cav.drag_polar_corrected()  —  OPEN, and it")
    print(f"       is the loaded drag polar this package could not settle")
    V, h = pd.V_CRUISE_DESIGN, pd.CRUISE_ALT
    ld_ = lambda c, k: 0.5 * math.sqrt(1 / (k * c))
    c_l1, k_l1, _, p_l1 = polar(V, h, store_model="l1")
    c_ms, k_ms, _, _ = polar(V, h)
    c_cv, k_cv, _, p_cv = polar(V, h, store_model="cav_pub")
    ce_ = cav.cavity_drag_empty(V, pd.RHO_CR, pd.MU_CR)
    ce_l1, _, _, _ = polar(V, h, store_model="l1", bays="empty")
    ce_cv, _, _, _ = polar(V, h, store_model="cav_pub", bays="empty")
    for ln in _wrap(
        f"`cav.drag_polar_corrected(state='loaded')` builds the loaded polar as "
        f"pd.drag_polar(..., stores=False) plus a built-up installed-store term. "
        f"When `cav` was written, layer 1's stores=False branch was a CLEAN "
        f"airframe. Layer 1 has since ADOPTED cav's own finding F-04 and that "
        f"branch now carries pd.CD_BAY_OPEN = {pd.CD_BAY_OPEN:.5f} and loft's "
        f"SWET_RECESS_OPEN = {pd.SWET_RECESS_OPEN:.4f} m^2. So cav's loaded polar "
        f"charges four OPEN CAVITIES on four bays it then fills with stores, and "
        f"the wetted area of the recesses those stores are plugging. Loaded CD0 "
        f"{c_cv:.5f} against {c_ms:.5f} — {c_cv/c_ms-1:+.1%} — and L/D max "
        f"{ld_(c_cv, k_cv):.2f} against {ld_(c_ms, k_ms):.2f}. In the empty-bay "
        f"state the same adoption bites harder: cav adds "
        f"{pd.STORES_N}*dCD0 = {pd.STORES_N*ce_['dCD0']:.5f} on top of a clean "
        f"polar that already contains pd.CD_BAY_OPEN = {pd.CD_BAY_OPEN:.5f}, and "
        f"those two ARE the same number to three figures. The open-bay penalty is "
        f"counted exactly twice on the return leg: {ce_cv:.5f} against "
        f"{ce_l1:.5f}, {ce_cv/ce_l1-1:+.1%}. Fix: build state='loaded' on "
        f"stores=True and subtract nothing, and build state='empty_bays' on "
        f"stores=False and ADD nothing, since layer 1 now carries cav's own "
        f"figure. Worth {dict((r[0], r[2]) for r in adjudication()['rows'])['M'] - dict((r[0], r[2]) for r in adjudication()['rows'])['K']:+.0f} km "
        f"of published radius.", indent=7):
        print(ln)
    print()
    for ln in _wrap(
        f"THIS SETTLES THE LOADED DRAG POLAR, which the design report lists as "
        f"the one genuinely unresolved disagreement in the package and assigns to "
        f"this file. Layer 1 computes CD0 {c_l1:.5f} and L/D "
        f"{ld_(c_l1, k_l1):.2f}; this file used to publish {c_cv:.4f} and "
        f"{ld_(c_cv, k_cv):.2f}. LAYER 1 IS RIGHT and the difference was never a "
        f"modelling disagreement: {p_cv.get('open bays', 0.0):.5f} of it is the "
        f"double-charged bays, {p_cv['fuselage']-p_l1['fuselage']:.5f} is the "
        f"double-charged recess wetted area, and the cooling and protuberance "
        f"terms that scale off the clean total carry the rest. What remains once "
        f"those are removed is {c_ms-c_l1:+.5f} in CD0 — "
        f"{c_ms/c_l1-1:+.2%} — which is `cav`'s LIVE installed-store coefficient "
        f"({cav.store_installed_drag(V, pd.RHO_CR, pd.MU_CR)['cd_eff']:.4f}) "
        f"against the {pd.CD_CAVITY:.4f} layer 1 restated from it, and that is a "
        f"rounding, not a disagreement. The polar this file publishes from here "
        f"on is layer 1's build-up with cav's live store term: CD0 {c_ms:.5f}, "
        f"L/D {ld_(c_ms, k_ms):.2f} loaded. NOTHING in it is a third polar and "
        f"nothing in it is tuned.", indent=7):
        print(ln)
    print(f"\n  U-5  fischer26m_loft.py, loft._layer1_geometry()  —  DEAD HOOK")
    for ln in _wrap(
        f"`loft._layer1_geometry()` substitutes pd.SWET_FUSE, pd.D_FUSE_EQ and "
        f"pd.L_FUSE so that layer 1's drag build-up can be run on the real body. "
        f"Layer 1 no longer reads any of those three in `drag_polar()`: it has "
        f"adopted loft's own figures as SWET_BODY {pd.SWET_BODY:.4f} m^2, "
        f"D_BODY_EQ {pd.D_BODY_EQ:.4f} m and L_BODY {pd.L_BODY:.4f} m and reads "
        f"those instead. The context manager is therefore a NO-OP, and every "
        f"caller that used it to produce a 'layer 1 box' comparison — this file "
        f"included — was silently comparing layer 1 with itself. The comparison "
        f"is restored here by `_l1_box_geometry`, which patches the names layer 1 "
        f"actually uses: on the old box body the loaded L/D max is "
        f"{ld_(*[polar(V, h, store_model='l1', geom='l1box')[i] for i in (0, 1)]):.2f} "
        f"against {ld_(c_ms, k_ms):.2f} on the lofted one, so loft's geometry was "
        f"worth {ld_(c_ms, k_ms)/ld_(*[polar(V, h, store_model='l1', geom='l1box')[i] for i in (0, 1)])-1:+.1%} "
        f"of cruise L/D. Fix: have `_layer1_geometry` set SWET_BODY / D_BODY_EQ / "
        f"L_BODY, or delete it now that layer 1 carries the numbers.", indent=7):
        print(ln)
    print(f"\n  R-MASS-CG  fischer26m_pd.py, WING_X_SHIFT — a REQUIREMENT, not a defect")
    it_ = statement()
    sh_v = wing_shift_to_close(it_, deps_da=pd.DEPS_DA_VLM)
    bl_v = ballast_to_close(it_, deps_da=pd.DEPS_DA_VLM)
    for ln in _wrap(
        f"Layer 1 sizes its {pd.WING_X_SHIFT*1000:.0f} mm wing shift on `cav`'s "
        f"vortex-lattice downwash gradient — the pessimistic end of the "
        f"neutral-point band — and rounds "
        f"{pd.wing_shift_to_close(deps_da=pd.DEPS_DA_VLM)*1000:.1f} mm up to "
        f"{pd.WING_X_SHIFT*1000:.0f} mm of layout. On the composed statement the "
        f"aft static margin at that station is "
        f"{envelope_stats(it_, deps_da=pd.DEPS_DA_VLM)['sm_aft']:.2%} on cav's "
        f"gradient against the {SM_GATE_LO:.0%} gate, and "
        f"{envelope_stats(it_)['sm_aft']:.2%} on layer 2's. ACCEPTANCE: either a "
        f"further {sh_v*1000:.1f} mm of aft wing station "
        f"({(pd.WING_X_SHIFT+sh_v)*1000:.0f} mm total, "
        f"{(pd.WING_X_SHIFT+sh_v)/pd.C_ROOT:.1%} of root chord), or {bl_v*1000:.0f} g "
        f"of ballast at x = {0.10:.2f} m, or a tunnel or panel-method "
        f"determination of the downwash gradient that retires the band. The third "
        f"is the one worth buying: the band is {abs(pd.DEPS_DA_VLM - 2*sd.wing_lift_slope()/(math.pi*sd.AR))/(2*sd.wing_lift_slope()/(math.pi*sd.AR)):.0%} "
        f"wide in de/da and {X_NP_L1 - np_of_shift(0.0, pd.DEPS_DA_VLM):.2%} of "
        f"MAC wide in neutral point, which is more than the entire margin under "
        f"discussion.", indent=7):
        print(ln)

# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck():
    """Internal consistency. Any failure here must stop the file."""
    tol = 1e-9

    # 1. the statement sums, group by group and in total
    items = statement()
    assert abs(sum(group_mass(g) for g in GROUPS) - mtow()) < tol
    assert abs(empty_mass() + group_mass("USEFUL LOAD") - mtow()) < tol
    assert abs(empty_moment() - sum(m * a for g, _, m, a, _, _ in items
                                    if g != "USEFUL LOAD")) < tol
    assert all(m > 0.0 for _, _, m, _, _, _ in items), "a mass line is non-positive"
    # every growth attribution sums to the actual empty-mass growth
    assert abs(sum(d for _, d, _ in growth_by_module())
               - (empty_mass() - M_EMPTY_L1)) < 1e-9

    # 1a. THE ADOPTION GUARD — the reason this section exists.
    # Layer 1 has adopted this package into pd.MASS_ITEMS. If it adopts more, or
    # changes what a row contains, or stops carrying something this file also
    # carries, the composed statement silently double-counts or drops mass. These
    # five assertions make that impossible to publish.
    parts, claimed = l1_parts()
    #   (i) every layer-1 row is claimed by exactly one part list
    names = [n for n, _m, _a, _t in pd.MASS_ITEMS]
    assert sorted(claimed) == sorted(names), (
        "pd.MASS_ITEMS has a row this file does not decompose: "
        + str(sorted(set(names) ^ set(claimed))))
    assert len(claimed) == len(set(claimed)), "a layer-1 row is claimed twice"
    #   (ii) each decomposed row's parts sum back to its mass AND its moment
    for prefix, spec in _l1_rollups().items():
        nm, m_row, a_row, _note = _l1_row(prefix)
        kk = [spec["residual"]] + [q[0] for q in spec["parts"]]
        assert abs(sum(parts[k]["m"] for k in kk) - m_row) < 1e-9, nm
        assert abs(sum(parts[k]["m"] * parts[k]["x"] for k in kk)
                   - m_row * a_row) < 1e-9, nm
        #   (iii) each derived residual equals the pd constant that names it
        assert abs(parts[spec["residual"]]["m"] - spec["residual_is"]) < 1e-9, \
            (spec["residual"], parts[spec["residual"]]["m"], spec["residual_is"])
    #   (iv) the parts sum to layer 1's own total, and every one of them is
    #        carried by at least one line of the composed statement
    assert abs(sum(p["m"] for p in parts.values()) + pd.STORE_MASS_TOTAL
               - pd.MTOW) < 1e-9, (
        "the decomposition does not sum to layer 1's own MTOW: "
        f"{sum(p['m'] for p in parts.values()) + pd.STORE_MASS_TOTAL} "
        f"vs {pd.MTOW}")
    carried = set(v for v in _L1_OF_LINE.values() if v is not None)
    assert carried == set(parts), (
        "a layer-1 part is carried by no line, or a line claims a part layer 1 "
        "does not have: " + str(sorted(carried ^ set(parts))))
    #   (v) THE GUARD ITSELF. With every layer-3 revision set to zero the
    #       composed statement must reproduce layer 1 exactly — mass and moment.
    base = l1_baseline_items()
    assert abs(mtow(base) - pd.MTOW) < 1e-9, (mtow(base), pd.MTOW)
    assert abs(empty_mass(base) - M_EMPTY_L1) < 1e-9
    eb = envelope_stats(base)
    assert abs(eb["fwd"] - sd.CG_FWD) < 1e-12, (eb["fwd"], sd.CG_FWD)
    assert abs(eb["aft"] - sd.CG_AFT) < 1e-12, (eb["aft"], sd.CG_AFT)
    #   and the revisions must account for the whole difference, item by item
    assert abs(sum(r["dm"] for r in reconciliation()) - (mtow() - pd.MTOW)) < 1e-9
    assert abs(sum(r["dmom"] for r in reconciliation())
               - (sum(m * a for _g, _n, m, a, _s, _b in items)
                  - sum(m * a for _n, m, a, _t in pd.MASS_ITEMS)
                  - sum(pd.STORE_MASS * a for a in pd.STORE_ARMS))) < 1e-9
    #   no item may be carried at a station layer 1 has moved it off: the two
    #   fixes layer 1 adopted from this file must be IN the statement
    x_srv = [a for _g, n, _m, a, _s, _b in items if n.startswith("elevator servo")]
    assert abs(x_srv[0] - pd.X_SERVO_WING) < 1e-12, \
        "fix F1 is adopted upstream; the servo must not be carried aft of it"
    assert abs(BALANCE_ARM - pd.BALANCE_HORN_ARM) < 1e-15, \
        "the balance-horn arm must be layer 1's adopted one, not a local literal"

    # 2. layer-1 masses through this file's CG machinery reproduce layer 2 EXACTLY
    l1 = l1_envelope()
    f0, a0 = min(r[2] for r in l1), max(r[2] for r in l1)
    assert abs(f0 - sd.CG_FWD) < 1e-12, (f0, sd.CG_FWD)
    assert abs(a0 - sd.CG_AFT) < 1e-12, (a0, sd.CG_AFT)
    # and the mass in every state matches what layer 1 loaded
    assert abs(l1[0][1] - MTOW_L1) < 1e-9

    # 3. geometry substitution is transparent at the frozen point
    assert _SREF[0] == pd.S_REF, "a resize context manager leaked"
    assert abs(envelope_stats(items)["aft"]
               - envelope_stats(items, mac=MAC)["aft"]) < 1e-12
    assert abs(np_of_shift(0.0) - X_NP_L1) < 1e-12
    with _wing_geometry(S):
        assert abs(pd.S_REF - S) < tol and abs(pd.MAC - MAC) < 1e-12
    assert pd.S_REF == S and _SREF[0] == S
    with _sd_at(MTOW_L1, pd.WING_STRUCT_MASS):
        assert abs(sd.MTOW - MTOW_L1) < tol
    assert sd.MTOW == MTOW_L1 and abs(sd.W_MASS_FRAC
                                      - pd.WING_STRUCT_MASS / MTOW_L1) < 1e-15

    # 4. layer 2's own numbers come back out of the closure loop at layer 1's mass
    a = spar_at(MTOW_L1, w_mass=pd.WING_STRUCT_MASS)
    assert abs(a["n_pos"] - sd.N_LIMIT_POS) < 1e-12, (a["n_pos"], sd.N_LIMIT_POS)
    ref = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)[3][0]
    assert abs(a["M_ult"] - ref) < 1e-9, (a["M_ult"], ref)

    # 5. scaling laws move in the physically correct direction with mass
    m_hi = 1.5 * MTOW_L1
    assert vn_limits(m_hi)["n_vc"] < vn_limits(MTOW_L1)["n_vc"], \
        "gust load factor must FALL as mass rises at fixed wing area"
    assert (pd.stall_speed(m_hi, pd.RHO_SL, CLMAX)
            > pd.stall_speed(MTOW_L1, pd.RHO_SL, CLMAX)), \
        "stall speed must RISE with mass"
    assert abs(pd.stall_speed(4 * MTOW_L1, pd.RHO_SL, CLMAX)
               / pd.stall_speed(MTOW_L1, pd.RHO_SL, CLMAX) - 2.0) < 1e-12, \
        "stall speed must go as sqrt(mass)"
    assert abs(launch_ke(2 * MTOW_L1) / launch_ke(MTOW_L1) - 4.0) < 1e-9, \
        "launch energy must go as m * V_exit^2 ~ m^2 at fixed wing area"
    assert abs(launch_ke(MTOW_L1, 2 * S) / launch_ke(MTOW_L1) - 0.5) < 1e-12, \
        "launch energy must go as 1/S at fixed mass"
    assert abs(wing_area_for_ke(MTOW_L1, launch_ke(MTOW_L1)) - S) < 1e-12, \
        "the catapult relation must invert to layer 1's own wing area"
    # limiting cases
    assert launch_ke(0.0) == 0.0
    assert abs(cg_envelope(1.0, 0.5)[0][3] - (0.5 + pd.FUEL_MASS * install.X_FUEL
               + sum(pd.STORE_ARMS) * pd.STORE_MASS)
               / (1.0 + pd.FUEL_MASS + pd.STORE_MASS_TOTAL)) < 1e-12

    # 6. the resize converges and its converged point satisfies its constraint
    ke0 = launch_ke(MTOW_L1)
    rz = resize()
    assert rz["converged"], "the resize iteration did not converge"
    assert abs(rz["ke"] / ke0 - 1.0) < 1e-6, (rz["ke"], ke0)
    assert abs(wing_area_for_ke(rz["m"], ke0) - rz["S"]) < 1e-9
    # the fixed point is a fixed point: re-entering the loop from it does not move
    rz2 = resize(ke0, n_stores=rz["n_stores"], fuel=rz["fuel"])
    assert abs(rz2["m"] - rz["m"]) < 1e-6 and abs(rz2["S"] - rz["S"]) < 1e-9
    # a smaller load-out is a smaller aeroplane, monotonically
    ms = [resize(ke0, n_stores=n_, S_fixed=S)["m"] for n_ in range(5)]
    assert all(ms[i] < ms[i + 1] for i in range(4))
    f_sp, _ = spar_fraction()
    assert 0.0 < f_sp < 1.0

    # 7. the mission integrator: legs balance, and the mass interpolation is fine
    #    enough that it is not the thing setting the answer
    adj = _CACHE.get("adj")
    if adj is not None:
        b = adj["best"]
        assert abs(b["d_out_km"] - b["d_back_km"]) < 0.05, "legs not balanced"
        assert abs(b["radius_km"] - 0.5 * b["range_km"]) < 1e-9
        assert b["f_out"] > 0 and b["f_back"] > 0
        tab = _mdot_table(b["V_cr"], pd.CRUISE_ALT, b["m_top"], b["m_top"] - 2.0)
        m_mid = b["m_top"] - 1.0
        exact = cruise_point(b["V_cr"], pd.CRUISE_ALT, m_mid)["mdot"]
        assert abs(_mdot_at(tab, m_mid) / exact - 1.0) < 2e-3, \
            "fuel-flow interpolation error is not negligible"
        # radius must fall with mass, all else equal
        assert (mission(adj["m"] + 3.0, out_and_back=False,
                        store_release=False)["radius_km"]
                < mission(adj["m"], out_and_back=False,
                          store_release=False)["radius_km"])
    return True


# ═══════════════════════════════════════════════════════════════ ASSUMPTIONS
ASSUMPTIONS = [
    ("balance-horn arm, BALANCE_ARM — NO LONGER AN ASSUMPTION OF THIS FILE",
     f"{BALANCE_ARM*1000:.0f} mm ahead of the hinge line, IMPORTED as "
     f"pd.BALANCE_HORN_ARM. `flutter` sizes the balance lead in the surface NOSE "
     f"at 0.15 c_s and `dyn` at 0.60 c_f; neither is a layout, and this file "
     f"chose {BALANCE_ARM_F0*1000:.0f} mm and then published "
     f"{BALANCE_ARM*1000:.0f} mm as fix F2. Layer 1 has ADOPTED F2, so the arm is "
     f"now layer 1's and is imported rather than re-chosen — sizing the lead here "
     f"on the old arm while layer 1 carries it on the new one would put "
     f"{sum(r['n']*r['S']/BALANCE_ARM_F0 for r in balance_surfaces()) - sum(r['n']*r['m_horn'] for r in balance_surfaces()):.2f} kg "
     f"of lead into the statement that the aeroplane does not have. What IS still "
     f"assumed is that a {BALANCE_ARM*1000:.0f} mm horn is buildable at each "
     f"surface: the fixed-surface cove is "
     f"{min(r['cove'] for r in balance_surfaces())*1000:.0f}-"
     f"{max(r['cove'] for r in balance_surfaces())*1000:.0f} mm, so all three "
     f"horns are EXTERNAL and streamlined, not internal, and their own drag and "
     f"mass are not in this statement."),
    ("alternator specific power, ALT_SPECIFIC_W_PER_KG",
     f"{ALT_SPECIFIC_W_PER_KG:.0f} W/kg installed, including rectifier and "
     f"regulator, applied to the {sysm.ALT_REQ_MARGIN - pd.ENG_ELEC_W:.0f} W of "
     f"rating `sys` adds over layer 1's {pd.ENG_ELEC_W:.0f} W. No alternator has "
     f"been selected. The mass is {ALT_MASS_DELTA:.2f} kg and it is the only "
     f"line in the statement this file invents."),
    ("recovery-system station",
     f"`rec` places its thirteen items at its own arms, for a system centroid of "
     f"{sum(m*a for _n, m, a in recovery_system()['items'])/recovery_system()['m']:.3f} m. "
     f"Layer 1 carries the same converged masses at `loft`'s PACKED stations for "
     f"a centroid of {l1_part('recovery (chute+airbag)')[1]:.3f} m and says in its "
     f"own note that the conservative one is used. The composed statement here "
     f"keeps rec's itemisation and TRANSLATES the group onto layer 1's station, "
     f"which is {l1_part('recovery (chute+airbag)')[1] - sum(m*a for _n, m, a in recovery_system()['items'])/recovery_system()['m']:+.3f} m aft — "
     f"the unfavourable direction for the aft CG limit this whole file is "
     f"fighting, and taken deliberately for that reason. What is still assumed is "
     f"that either station is right: `loft` has not been re-run against `rec`'s "
     f"actual pack volume, and until it is, the true centroid is somewhere in "
     f"that {abs(l1_part('recovery (chute+airbag)')[1] - sum(m*a for _n, m, a in recovery_system()['items'])/recovery_system()['m'])*1000:.0f} mm band."),
    ("the loaded drag polar adopted here",
     f"Layer 1's own component build-up with `cav`'s LIVE installed-store "
     f"coefficient substituted for the value layer 1 restated from it, and "
     f"NOTHING added for open bays under installed stores. That is a JUDGEMENT "
     f"about which of two sibling modules is right, not a computation: see U-4, "
     f"where the double charge in `cav.drag_polar_corrected()` is quantified "
     f"term by term. It is adopted because the arithmetic is unambiguous — "
     f"pd.CD_BAY_OPEN and cav's four-bay figure are the same number — but `cav` "
     f"has not been re-run and does not agree with this file until it is. The "
     f"underlying cavity coefficient is still an estimate and the completion "
     f"ledger's 'cavity C_d from CFD or a tunnel run' remains the required test."),
    ("mission structure",
     f"start/taxi/launch {FUEL_START:.2f} kg, {LOITER_S/60:.0f} min on task, "
     f"{RESERVE_FRAC:.0%} reserve — all three are layer 1's, carried unchanged so "
     f"that the radius ladder in section 3 compares like with like. The ground "
     f"allowance in particular is a flat allocation in layer 1 and `prop` "
     f"computes it from a stated ground run; the difference is inside the method "
     f"noise and is visible as rung F -> G."),
    ("service-ceiling definition, ROC_CEILING",
     f"{ROC_CEILING:.1f} m/s. Neither layer 1 nor layer 2 defines a ceiling, so "
     f"one is defined here. It is the usual light-aircraft value; a different "
     f"choice moves the altitude, not the comparison between the two masses."),
    ("growth allowances, GROWTH_ALLOWANCE",
     "5 / 2 / 15 / 25 per cent on CALCULATED / CITED / ESTIMATED / ALLOCATED. "
     "The shape is conventional — allowance falls as fidelity rises — but the "
     "four numbers are this file's convention, not a citation, and the "
     "not-to-exceed table and the catapult specification both scale with them."),
    ("resize mass model",
     "In the resize only, the wing mass is split into a load-scaling part "
     "(n_ult*m*sqrt(S)) and an area-scaling part (S), and the empennage follows "
     "the tail volume coefficients as S^1.5 on a fixed tail arm. The split is "
     f"{spar_fraction()[0]:.1%} load / {1-spar_fraction()[0]:.1%} area and it is "
     f"MEASURED from `lam` by re-integrating its own running-mass function with "
     f"the caps and the web deleted — but the SCALING EXPONENTS are classical, "
     f"not computed, and a resized wing has not been laid up. The resized point "
     f"is therefore a sizing result, not a design."),
    ("resized-geometry balance",
     "The static margin quoted for the resized-wing option is first-order: the "
     "MAC and the wing's own arm follow the new planform and the tail volume "
     "coefficients are held so the neutral point stays at the same MAC fraction, "
     "but no equipment has been re-packed into a longer fuselage and `loft` has "
     "not been re-run. It is used only to reject that option, which it does by a "
     "wide margin."),
    ("the two stores retained in the reduced load-out",
     "The forward pair, at layer 1's own forward store arms, because they are "
     "abreast and the lateral balance closes. The aft pair would move the "
     "loaded CG aft and worsen the very limit section 2 is fighting."),
]


def assumptions_report():
    _hdr(7, "ASSUMPTIONS — every number in this file that is neither derived nor cited")
    for name, text in ASSUMPTIONS:
        print(f"\n  * {name}")
        for ln in _wrap(text, indent=6):
            print(ln)
    print()
    for ln in _wrap(
        "Everything else in this file is imported from the module that computed "
        "it, or is arithmetic on such imports. There is no mass literal here that "
        "is not in the list above.", indent=4):
        print(ln)


def summary_report():
    _hdr(8, "SUMMARY — what this module changes about the aeroplane")
    adj = adjudication()
    rows = dict((r[0], r) for r in adj["rows"])
    rz = _CACHE["resize"]
    items = statement()
    st = envelope_stats(items)
    st_v = envelope_stats(items, deps_da=pd.DEPS_DA_VLM)
    clo = _CACHE["closure"]
    dc = adoption_double_count()
    rec_rows = reconciliation()
    cx = dict((c[0], c) for c in corrections())
    cav_pub_cd0 = cx["  cav's own loaded polar"][3]
    ke_now = launch_ke(adj["m"], S)
    lines = [
        ("the correction that matters",
         f"this file was carrying {dc['m']:.3f} kg twice — the elevator and "
         f"rudder servos and the alternator upgrade, both of which layer 1 has "
         f"since ADOPTED into rows this file was still reading as un-revised — "
         f"and subtracting a {dc['avionics']:.3f} kg wiring allowance layer 1 had "
         f"already taken out. Net {dc['dmtow']:+.3f} kg of MTOW and "
         f"{dc['dcg']:+.2%} of MAC on the aft CG limit. Section 1a replaces the "
         f"assumption with a decomposition of layer 1's own rows and selfcheck() "
         f"asserts the null revision reproduces pd.MTOW and sd.CG_FWD/CG_AFT "
         f"exactly, so the next upstream adoption stops this file instead of "
         f"being published as growth"),
        ("MTOW", f"{MTOW_L1:.3f} kg -> {mtow():.3f} kg "
                 f"({mtow()/MTOW_L1-1:+.2%}). The composed statement is a "
                 f"REVISION of layer 1's, item by item: "
                 f"{sum(1 for r in rec_rows if r['adopted'])} of "
                 f"{len(rec_rows)} parts are layer-3 items layer 1 already "
                 f"holds, and the whole revision is "
                 f"{sum(r['dm'] for r in rec_rows):+.3f} kg"),
        ("empty mass", f"{M_EMPTY_L1:.3f} -> {empty_mass():.3f} kg; the empty "
                       f"fraction is {empty_mass()/mtow():.1%} of MTOW. "
                       f"{soft_mass():.2f} kg of it "
                       f"({soft_mass()/empty_mass():.0%}) is still an estimate or "
                       f"an allocation, and none of that is structure any more — "
                       f"`lam` now closes the fuselage too"),
        ("CG envelope",
         f"{st['fwd']:.2%} to {st['aft']:.2%} MAC. CLOSES on layer 2's neutral "
         f"point ({X_NP_L1:.2%} MAC): static margin {st['sm_fwd']:.2%} forward, "
         f"{st['sm_aft']:.2%} aft against a {SM_GATE_LO:.0%}-{SM_GATE_HI:.0%} "
         f"band. MISSES on cav's ({np_of_shift(0.0, pd.DEPS_DA_VLM):.2%} MAC): "
         f"{st_v['sm_aft']:.2%} aft, "
         f"{(SM_GATE_LO-st_v['sm_aft'])*100:.2f} points short. A further "
         f"{clo['shift']*1000:.1f} mm of wing station closes both ends and is "
         f"written up as R-MASS-CG; it is a layer-1 layout change and is not "
         f"taken here"),
        ("layer 2's spar",
         f"valid. The limit load factor is gust-critical at "
         f"{vn_limits(adj['m'])['n_pos']:.3f} g and layer 2's "
         f"{spar_at(MTOW_L1, w_mass=pd.WING_STRUCT_MASS)['spar']['A_cap']*1e6:.0f} "
         f"mm^2 cap is still what the mass asks for "
         f"({spar_at(adj['m'])['spar']['A_cap']*1e6:.0f} mm^2). U-2 — that layer "
         f"2's inertia relief came off a wing budget nothing had built — is now "
         f"CLOSED: pd.WING_STRUCT_MASS and this statement's wing group agree to "
         f"{abs(wing_group_mass()-pd.WING_STRUCT_MASS)*1000:.0f} g"),
        ("mission radius",
         f"{rows['K'][2]:.0f} km, in a {rows['L'][2]:.0f}-{rows['K'][2]:.0f} km "
         f"band set entirely by an un-measured BSFC. `prop` publishes "
         f"{rows['F'][2]:.0f} km and `sys` {rows['B'][2]:.0f} km — "
         f"{abs(rows['F'][2]-rows['B'][2])/rows['B'][2]:.1%} apart on two "
         f"unrelated methods, which is a CORROBORATION and is reported as one. "
         f"The {rows['K'][2]-rows['J'][2]:+.0f} km this file adds is the "
         f"out-and-back integration with the store release at the turn, which "
         f"neither of them does"),
        ("the loaded drag polar",
         f"SETTLED, in layer 1's favour. CD0 {cx['CD0, loaded'][3]:.5f} and L/D "
         f"{cx['L/D max, loaded'][3]:.2f} loaded, against layer 1's "
         f"{cx['CD0, loaded'][2]:.5f} / {cx['L/D max, loaded'][2]:.2f} — "
         f"{cx['CD0, loaded'][3]/cx['CD0, loaded'][2]-1:+.2%}. The figure this file "
         f"used to publish ({cav_pub_cd0:.4f}) came from "
         f"`cav.drag_polar_corrected()`, which charges four OPEN CAVITIES on the "
         f"four bays it then fills with stores, and charges the open-bay penalty "
         f"twice again on the return leg, because layer 1 has since adopted "
         f"cav's own F-04 into the clean polar cav builds on. U-4"),
        ("the catapult",
         f"MET, and that is a change. {ke_now:,.0f} J at {adj['m']:.2f} kg "
         f"against the {rz['ke0']:,.0f} J layer 1's own mass implies — "
         f"{ke_now/rz['ke0']-1:+.2%}. It was published as the binding constraint "
         f"and it was the double-count talking. What is left is the headroom: the "
         f"frozen wing reaches layer 1's energy at "
         f"{adj['m']*math.sqrt(rz['ke0']/ke_now):.2f} kg, "
         f"{adj['m']*math.sqrt(rz['ke0']/ke_now)-adj['m']:+.2f} kg away. Layer "
         f"1's own T/W >= {CAT_TW_GATE:.2f} launch gate still fails, at layer 1's "
         f"own mass, on prop's actual blade — U-3"),
        ("what runs out first",
         f"the BALANCE, not the mass. The composed statement can absorb "
         f"{aft_mass_slack(items, servo_spec()['x_tail']):.3f} kg more at the "
         f"empennage before layer 2's aft gate is lost on the handbook neutral "
         f"point and {aft_mass_slack(items, servo_spec()['x_tail'], deps_da=pd.DEPS_DA_VLM):.3f} kg "
         f"on cav's, while the not-to-exceed table allows "
         f"{sum(r[2] for r in nte_budget()) - sum(r[1] for r in nte_budget()):.2f} kg "
         f"of growth. No weight-control plan that tracks kilogrammes alone sees "
         f"that coming, which is why section 5 tracks stations too"),
        ("the resize",
         f"not needed at this mass, and kept as the contingency it now is. "
         f"Holding the launch energy with four stores asks for "
         f"{rz['wing']['S']:.3f} m^2 ({rz['wing']['S']/S-1:+.1%}) at "
         f"{rz['wing']['m']:.2f} kg. The two-store variant stays frozen as the "
         f"fallback product: {rz['adopted'][2]:.2f} kg, "
         f"{rz['adopted'][4]['radius_km']:.0f} km, "
         f"{1-launch_ke(rz['adopted'][2], S)/rz['ke0']:.0%} inside the rail"),
    ]
    for k, v in lines:
        print(f"\n  {k.upper()}")
        for ln in _wrap(v, indent=6):
            print(ln)


def main():
    print("=" * 92)
    print("FISCHER 26-M — CONSOLIDATED WEIGHT, BALANCE AND DESIGN CLOSURE")
    print("=" * 92)
    print("  fischer26m_mass.py — layer 3. Every mass and every corrected")
    print("  coefficient below is imported from the module that computed it.")
    statement_report()
    st = cg_report()
    cg_fix_report(st)
    performance_report()
    flight_envelope_report()
    structural_closure_report()
    resize_report()
    weight_control_report()
    upstream_findings()
    assumptions_report()
    summary_report()
    print()
    print("=" * 92)
    assert selfcheck()
    print("selfcheck: PASS")
    print("=" * 92)


if __name__ == "__main__":
    main()
