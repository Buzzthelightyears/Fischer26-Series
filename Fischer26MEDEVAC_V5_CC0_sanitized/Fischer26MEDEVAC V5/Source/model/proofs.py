# Fischer26MEDEVAC V5 casevac UGV
# RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
# INVENTOR AND DESIGNER: Jan Fischer.
# All rights in this document, in the vehicle design it describes and in the software of this package belong to
# Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.
"""
proofs.py - executable proofs (provable_claims) for every function of the vehicle.

Each claim states a published figure, names the inputs it rests on, and re-derives
the figure INDEPENDENTLY from first principles inside this file. Nothing from
calc.py, structural.py, electrical.py, mast.py or blast_sdof.py is imported or called; only their
published outputs (spec.json, structural.json, electrical.json, mast.json, blast_sdof.json, plate_fe.json, bom.csv)
are read, and only as (a) the inputs/axioms they declare and (b) the published
values under test.

Kinds
  EXACT    follows by algebra or geometry from stated inputs
  MODEL    follows from a named engineering model (only as good as that model)
  ASSUMED  an input (axiom); not provable; listed so every axiom is visible.
           Reported as AXIOM, or FAIL if two package files declare it differently.

Tolerance: max(0.5 % of the published value, half a unit in the published figure's
last digit), unless a claim states and justifies another tolerance.

A PASS means: the published figure follows from the stated inputs under the stated
model. It does not mean the vehicle performs so in the field; only the doc 10
tests can establish that.

Usage:  python3 proofs.py          one line per claim, summary, writes proofs_report.json
        python3 proofs.py --md     same checks, prints the Markdown results table instead
Exit status is 1 if any claim FAILS. Pure stdlib, deterministic.
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    with open(os.path.join(HERE, name)) as f:
        return json.load(f)


S = _load("spec.json")
ST = _load("structural.json")
EL = _load("electrical.json")
MA = _load("mast.json")
with open(os.path.join(HERE, "bom.csv"), newline="") as f:
    BOM_ROWS = list(csv.reader(f))

P = S["params"]            # calc.py parameters as published
SA_FM_CAT = [tuple(x) for x in ST["front_module"]["shs_catalogue"]]   # V5 guard sizing catalogue (structural.py)
SA = ST["assumptions"]     # structural.py A dict as published
EA = EL["assumptions"]     # electrical.py A dict as published
MAA = MA["assumptions"]    # mast.py A dict as published

g = 9.81                   # standard gravity, m/s2 (ASSUMED, registered below)

# --------------------------------------------------------------------------
# Claim registry
# --------------------------------------------------------------------------
CLAIMS = []


def half_unit(v):
    """Half a unit in the last published digit of v (JSON value)."""
    if isinstance(v, bool) or v is None:
        return 0.0
    if isinstance(v, int):
        return 0.5
    s = repr(float(v))
    if "e" in s or "E" in s:
        return 0.0
    frac = s.split(".")[1]
    if frac == "0":
        return 0.5
    if len(frac) > 6:          # binary noise, e.g. 0.5850000000000001: not a rounded figure
        return 0.0
    return 0.5 * 10 ** (-len(frac))


def add(function, statement, kind, inputs, published, recomputed, unit="",
        tol=None, source="", note="", rel=0.005):
    """Register one claim. published/recomputed: numbers or booleans.
    tol: absolute tolerance override (justified in note); otherwise
    max(rel*|published|, half unit of published)."""
    cid = "C-%03d" % (len(CLAIMS) + 1)
    if kind == "ASSUMED":
        if recomputed is None or recomputed == published:
            result = "AXIOM"
        else:
            result = "FAIL"
        t = 0.0
    elif isinstance(published, bool) or isinstance(recomputed, bool):
        result = "PASS" if bool(published) == bool(recomputed) else "FAIL"
        t = 0.0
    else:
        t = tol if tol is not None else max(rel * abs(published), half_unit(published))
        result = "PASS" if abs(published - recomputed) <= t + 1e-12 else "FAIL"
    CLAIMS.append(dict(id=cid, function=function, statement=statement, kind=kind,
                       inputs=inputs, published=published, recomputed=recomputed,
                       unit=unit, tolerance=t, result=result, source=source, note=note))
    return cid


CHECKS = []


def check(function, statement, ok, note=""):
    """Design-rule check that no package document claims: reported as OK or FLAG, never FAIL,
    and does not change the exit status. Kept separate so FAIL means 'published figure wrong'."""
    did = "D-%02d" % (len(CHECKS) + 1)
    CHECKS.append(dict(id=did, function=function, statement=statement, result="OK" if ok else "FLAG", note=note))
    return did


def axiom(function, name, value, unit, source, crosscheck=None, note=""):
    return add(function, ("%s = %s %s" % (name, fmt(value), unit if unit != "-" else "")).rstrip(), "ASSUMED", [name], value,
               crosscheck, unit, source=source, note=note)


def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "-"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v == int(v) and abs(v) < 1e9:
            return "%d" % int(v) if abs(v) >= 1000 else ("%g" % v)
        return "%.6g" % v
    return str(v)


# ==========================================================================
# 1. CASUALTY CARRIAGE: litter fit in the cell (doc 01 FM-SYS-040, doc 08 sec. 2)
#    V3: geometry read from spec.json "litters" (calc.py parameters), no hand-entered constants.
# ==========================================================================
F = "Casualty carriage"
LT = S["litters"]
LIT_L, LIT_W = P["litter_len_mm"], P["litter_wid_mm"]
Z_LOW = P["litter_lower_bed_m"] * 1000
PITCH = P["litter_pitch_m"] * 1000
T_BED = P["litter_depth_m"] * 1000
CLR_MIN = P["litter_clear_min_m"] * 1000
Z_UP = Z_LOW + PITCH
CELL_L, CELL_W, CELL_H = P["cap_len"] * 1000, P["cap_wid"] * 1000, P["cap_hgt"] * 1000
axiom(F, "litter envelope L x W", LIT_L, "mm (x %g mm)" % LIT_W, "STANAG 2040 via params.litter_len_mm/wid_mm")
axiom(F, "lower litter bed height above floor", Z_LOW, "mm", "params.litter_lower_bed_m (V3 owner decision)")
axiom(F, "litter tier pitch", PITCH, "mm", "params.litter_pitch_m (V3 owner decision)")
axiom(F, "litter bed+frame depth t_bed", T_BED, "mm", "params.litter_depth_m")
axiom(F, "required clear height above each bed", CLR_MIN, "mm", "params.litter_clear_min_m",
      note="supine adult ~250-300 mm plus access")
axiom(F, "cell internal height", CELL_H, "mm", "params.cap_hgt (V3 0.75 -> 1.00 m)")
add(F, "Litter length fits the cell: L_litter <= L_cell", "EXACT", ["cap_len"], True, LIT_L <= CELL_L,
    source="doc 01 FM-SYS-040", note="margin %.0f mm" % (CELL_L - LIT_L))
add(F, "Litter width fits the cell", "EXACT", ["cap_wid"], True, LIT_W <= CELL_W,
    source="doc 01 FM-SYS-040", note="margin %.0f mm" % (CELL_W - LIT_W))
add(F, "Upper bed = lower bed + pitch", "EXACT", ["z_lower", "pitch"], LT["upper_bed_mm"], Z_UP, "mm", tol=0.0,
    source="spec.litters.upper_bed_mm")
add(F, "Lower litter underside above the floor: z_low - t_bed >= 0", "EXACT", ["t_bed"], True, Z_LOW - T_BED >= 0,
    note="underside %.0f mm above floor (isolator space)" % (Z_LOW - T_BED))
add(F, "Clear height above LOWER bed = pitch - t_bed (to underside of upper litter)", "EXACT", ["pitch", "t_bed"],
    LT["clear_above_lower_mm"], PITCH - T_BED, "mm", tol=0.0, source="spec.litters.clear_above_lower_mm")
add(F, "Clear height above UPPER bed = H_cell - z_up (to ceiling)", "EXACT", ["cap_hgt", "z_upper"],
    LT["clear_above_upper_mm"], CELL_H - Z_UP, "mm", tol=0.0, source="spec.litters.clear_above_upper_mm")
add(F, "Clearance above lower bed >= 350 mm", "EXACT", ["litter_clear_min_m"], LT["clear_lower_ok"],
    PITCH - T_BED >= CLR_MIN, note="%.0f vs %.0f mm" % (PITCH - T_BED, CLR_MIN))
add(F, "Clearance above upper bed >= 350 mm", "EXACT", ["litter_clear_min_m"], LT["clear_upper_ok"],
    CELL_H - Z_UP >= CLR_MIN, note="%.0f vs %.0f mm" % (CELL_H - Z_UP, CLR_MIN))
add(F, "Loading rail height = clearance + pan depth", "EXACT",
    ["ground_clearance_m", "floor_pan_m"], 700.0, (P["ground_clearance_m"] + P["floor_pan_m"]) * 1000, "mm",
    tol=0.0, source="doc 06 sec. 8")
CAS_H = 300.0   # supine adult upper bound used for the clearance rule (params comment 250-300 mm)
check(F, "Loaded litter at the lower (loading) rail height passes the rear door: lower bed + 300 mm casualty <= sill + door height",
      Z_LOW + CAS_H <= (P["rear_door_sill_m"] + P["rear_door_h_m"]) * 1000,
      note="casualty top %.0f mm vs aperture top %.0f mm above floor; the upper rail set drops to the lower height for "
           "loading (doc 08 sec. 2)" % (Z_LOW + CAS_H, (P["rear_door_sill_m"] + P["rear_door_h_m"]) * 1000))

# ==========================================================================
# 2. MASS BUDGET: armour, cage, battery pack selection fixed point, gross, closure
# ==========================================================================
F = "Mass budget"
L, W, H = P["cap_len"], P["cap_wid"], P["cap_hgt"]
rho = P["steel_density"]
STIFF = P["wall_stiffener_m"]
OVERHANG = P["overhang_m"]
PAN = P["floor_pan_m"]
axiom(F, "stiffener depth in wall build-up", STIFF * 1000, "mm", "params.wall_stiffener_m")
axiom(F, "front module length ahead of the cage (V5 CAD)", P["front_module_len_m"], "m", "params.front_module_len_m (cad/README 4.8)")
_cage_half_ = (L + 2 * ((P["wall_steel_mm"] + P["liner_mm"]) / 1000 + STIFF)) / 2 + P["cage_standoff_end_m"]
_rear_oh = max(0.0, max(P["track_contact_len_m"] / 2 + P["drive_sprocket_offset_m"] + P["road_wheel_dia_m"] / 2,
                        -S["chassis"]["rear_tow_frame"]["lug_tip_x_m"], -S["vehicle"]["rear_bay_x_m"][1],
                        -S["bay_hood"]["x_m"][0] if S.get("bay_hood") else 0.0) - _cage_half_)    # FINAL PASS: + the bay hood
add(F, "Overhang = front module %.2f m + rear extremity behind the cage (max of the track end L/2 + %.3f + %.2f, rear bay, rear lug tip, "
       "bay hood rear panel; - cage/2) = %.3f m"
    % (P["front_module_len_m"], P["drive_sprocket_offset_m"], P["road_wheel_dia_m"] / 2, _rear_oh), "EXACT",
    ["front_module_len_m", "drive_sprocket_offset_m"], OVERHANG, P["front_module_len_m"] + _rear_oh, "m", tol=1e-6)
axiom(F, "V floor pan depth", PAN, "m", "params.floor_pan_m")
axiom(F, "structure factor (V4: welds + rear-door hardware only)", P["structure_factor"], "-", "params.structure_factor")
axiom(F, "margin fraction", P["m_margin_frac"], "-", "params.m_margin_frac")

# capsule surface: closed box, 2(LW + LH + WH)
A_roof = L * W
A_rest = L * W + 2 * L * H + 2 * W * H
A_box = A_roof + A_rest
add(F, "Capsule surface area 2(LW+LH+WH)", "EXACT", ["cap_len", "cap_wid", "cap_hgt"],
    S["capsule"]["area_m2"], A_box, "m2", source="spec.capsule.area_m2")
m_steel = rho * (A_roof * P["roof_steel_mm"] + A_rest * P["wall_steel_mm"]) / 1000
m_liner = A_box * P["liner_areal_kg_m2"]
m_armour = P["structure_factor"] * (m_steel + m_liner)
add(F, "Capsule steel mass rho*(A_roof t_roof + A_rest t_wall)", "EXACT",
    ["steel_density", "wall_steel_mm", "roof_steel_mm"], S["capsule"]["m_steel"], m_steel, "kg",
    source="spec.capsule.m_steel")
add(F, "Capsule liner mass A*10 kg/m2", "EXACT", ["liner_areal_kg_m2"], S["capsule"]["m_liner"],
    m_liner, "kg", source="spec.capsule.m_liner")
add(F, "Capsule armour mass %g*(steel+liner)" % P["structure_factor"], "EXACT", ["structure_factor"],
    S["capsule"]["m_armour_total"], m_armour, "kg", source="spec.capsule.m_armour_total")

# ---- V4 explicit masses, recomputed from the section / plate parameters (independent of calc.py) ----
def _t_kg_per_m(web, fl):
    return (web[0] * web[1] + fl[0] * fl[1]) * 1e-6 * rho
# V4b: tripping brackets on the hatch-frame L stiffeners, triangle web height x (flange width - web thickness) x t
_br_each = 0.5 * P["side_stiff_web"][0] * (P["side_stiff_flange"][0] - P["side_stiff_web"][1]) * 1e-6 \
    * P["tripping_bracket_t_mm"] / 1000 * rho
_n_br = P["hatch_L_stiff_n"] * P["tripping_brackets_per_stiff"]
m_stf_side = (3 * L + 2 * P["side_hatch_h_m"]) * _t_kg_per_m(P["side_stiff_web"], P["side_stiff_flange"]) + _n_br * _br_each
m_stf_roof = P["roof_stiff_n"] * W * _t_kg_per_m(P["roof_stiff_web"], P["roof_stiff_flange"])
m_stf_front = P["front_stiff_n"] * W * _t_kg_per_m(P["front_stiff_web"], P["front_stiff_flange"])
m_stf = m_stf_side + m_stf_roof + m_stf_front
BOMD = {r[0].split(":")[0]: r[1] for r in S["bom"]}
add(F, "Capsule stiffeners, explicit: side (3L + 2 x 0.65) + roof n x W + front n x W, x (web + flange) x rho, + %d tripping brackets" % _n_br, "EXACT",
    ["side/roof/front sections", "steel_density"], S["stiffeners"]["total_kg"], m_stf, "kg", source="spec.stiffeners.total_kg",
    note="side %.1f + roof %.2f + front %.2f kg" % (m_stf_side, m_stf_roof, m_stf_front))
add(F, "BOM line 'Capsule stiffeners' = explicit stiffener mass", "EXACT", ["bom"], BOMD["Capsule stiffeners"], m_stf, "kg")
add(F, "Tripping brackets: 2 hatch L stiffeners x 4 = 8 brackets", "EXACT", ["hatch_L_stiff_n", "tripping_brackets_per_stiff"],
    S["stiffeners"]["tripping_brackets_n"], _n_br, "-", tol=0.0)
add(F, "Tripping bracket mass each 0.5 h_w (b_f - t_w) t rho", "EXACT", ["tripping_bracket_t_mm"],
    S["stiffeners"]["tripping_bracket_each_kg"], _br_each, "kg")
add(F, "Tripping brackets total (included in the stiffener line)", "EXACT", [], S["stiffeners"]["tripping_brackets_kg"],
    _n_br * _br_each, "kg")
axiom(F, "tripping bracket plate thickness", P["tripping_bracket_t_mm"], "mm", "params.tripping_bracket_t_mm (ASSUMED)")
_bl, _bw, _bh = P["bay_rear_l_m"], P["bay_rear_w_m"], P["bay_rear_h_m"]
m_bay_a = (_bw * _bh + _bl * _bw) * P["bay_rear_armour_mm"] / 1000 * rho          # rear (outboard) + top, Armox
m_bay_m = (_bl * _bw + _bw * _bh + 2 * _bl * _bh) * P["bay_rear_mild_mm"] / 1000 * rho   # bottom + capsule-side + sides, S355
m_bay_f = _bw * _bh * P["bay_fire_barrier_mm"] / 1000 * P["fire_barrier_density"]   # capsule-facing (front) face
m_bay = m_bay_a + m_bay_m + m_bay_f
axiom(F, "ceramic-fibre fire barrier density", P["fire_barrier_density"], "kg/m3", "params.fire_barrier_density (ASSUMED)")
add(F, "Rear battery bay box: (rear outboard + top) %g mm Armox + (bottom + capsule-side front + sides) %g mm S355 + %g mm "
       "fire barrier on the capsule-facing (front) face" % (P["bay_rear_armour_mm"], P["bay_rear_mild_mm"], P["bay_fire_barrier_mm"]), "EXACT",
    ["bay_rear_*", "steel_density"], S["battery_packaging"]["rear_bay_box"]["mass_kg"], m_bay, "kg",
    source="spec.battery_packaging.rear_bay_box.mass_kg", note="%.2f + %.2f + %.2f kg" % (m_bay_a, m_bay_m, m_bay_f))
add(F, "BOM line 'Rear battery bay box' = bay box mass", "EXACT", ["bom"], BOMD["Rear battery bay box"], m_bay, "kg")
axiom(F, "cooling kit mass / electrical / cooling", P["m_cooling_kit"], "kg (%g W el., %g kW cooling)" % (P["cooling_kit_w"], P["cooling_kit_cooling_kw"]),
      "params (V4 owner decision)")
add(F, "BOM line 'Cooling kit' = m_cooling_kit x fitted", "EXACT", [], BOMD["Cooling kit"], P["m_cooling_kit"] * P["cooling_kit_fitted"], "kg", tol=0.0)
axiom(F, "genset mass (%g kW)" % P["gen_kw"], P["m_gen"], "kg", "params.m_gen = 9.5 kg/kW x gen_kw (RE-BASELINE, ASSUMED linear on the ASSUMED 20 kW / 190 kg open-frame DC set)")
axiom(F, "cage rear loading gate (hinges, frame, latch)", P["m_cage_gate"], "kg", "params.m_cage_gate (V4b owner decision)")
axiom(F, "front-module FPV net cover on light frame", P["m_front_net_cover"], "kg", "params.m_front_net_cover (V4b owner decision)")
add(F, "BOM line 'Front-module FPV net cover' = m_front_net_cover", "EXACT", [],
    BOMD["Front-module FPV net cover on light frame (genset, winch, cooling kit)"], P["m_front_net_cover"], "kg", tol=0.0)
t_build = (P["wall_steel_mm"] + P["liner_mm"]) / 1000 + STIFF
Lx, Wx, Hx = L + 2 * t_build, W + 2 * t_build, H + 2 * t_build
add(F, "Capsule external length L + 2(6+10+15) mm", "EXACT", ["cap_len"], S["capsule"]["external_m"][0],
    Lx, "m", source="spec.capsule.external_m")
add(F, "Capsule external height H + 2(6+10+15) mm", "EXACT", ["cap_hgt"], S["capsule"]["external_m"][2],
    Hx, "m", source="spec.capsule.external_m")
# V5 FOLLOW-UP: standoff per face (side / roof / end)
s_side, s_off, s_end = P["cage_standoff_side_m"], P["cage_standoff_roof_m"], P["cage_standoff_end_m"]
axiom(F, "cage standoff side / roof / end (V5 FOLLOW-UP blast decision)", s_side, "m (roof %g m, end %g m)" % (s_off, s_end),
      "params.cage_standoff_*_m (owner bounds: side <= 0.60, roof <= 0.50)")
Lc, Wc, Hc = Lx + 2 * s_end, Wx + 2 * s_side, Hx + s_off
A_cage = Lc * Wc + 2 * Lc * Hc + 2 * Wc * Hc     # roof + sides + ends, no floor
m_cage = A_cage * (P["cage_areal_kg_m2"] + P["net_areal_kg_m2"])
add(F, "Capsule external width W + 2(6+10+15) mm", "EXACT", ["cap_wid"], S["capsule"]["external_m"][1], Wx, "m")
add(F, "Cage envelope length L_ext + 2 end standoff", "EXACT", ["cage_standoff_end_m"], S["cage"]["envelope_m"][0],
    Lc, "m", source="spec.cage.envelope_m")
add(F, "Cage envelope width W_ext + 2 side standoff", "EXACT", ["cage_standoff_side_m"], S["cage"]["envelope_m"][1],
    Wc, "m", source="spec.cage.envelope_m")
add(F, "Cage envelope height H_ext + roof standoff", "EXACT", ["cage_standoff_roof_m"], S["cage"]["envelope_m"][2],
    Hc, "m", source="spec.cage.envelope_m")
add(F, "Cage area (5 faces, no floor)", "EXACT", ["cage_standoff_*"], S["cage"]["area_m2"], A_cage, "m2",
    source="spec.cage.area_m2")
add(F, "Cage + net mass A*(12.0+0.8)", "EXACT", ["cage_areal_kg_m2", "net_areal_kg_m2"], S["cage"]["mass_kg"],
    m_cage, "kg", source="spec.cage.mass_kg")
m_payload = P["casualties"] * P["casualty_mass_kg"] + P["kit_mass_kg"]
add(F, "Payload 2 x 95 + 60", "EXACT", ["casualties", "casualty_mass_kg", "kit_mass_kg"],
    BOMD["Payload"], m_payload, "kg", source="spec.bom payload line")

# ---- RE-BASELINE: parametric chassis, every line recomputed from the geometry (independent of calc.py) ----
F = "Mass budget"
CH = S["chassis"]
CHL = {l_["item"]: l_ for l_ in CH["lines"]}
_Lc, _off, _rise = P["track_contact_len_m"], P["drive_sprocket_offset_m"], P["sprocket_raise_m"]
_Lr = P["track_contact_len_v4_m"]
_w = P["track_width_m"]
axiom(F, "band inner gap (CAD PAN_SPAN, held) / band width", P["track_inner_gap_m"], "m (band width %g m; track centres = gap + width)" % _w,
      "params.track_inner_gap_m / track_width_m (RE-BASELINE design rule)")
add(F, "Track centres = inner gap + band width", "EXACT", [], P["track_centres_m"], P["track_inner_gap_m"] + _w, "m", tol=1e-9)
# band: wheel-centre polygon perimeter + wrap pi (D - t) at the mid-plane
_dxi = P["idler_dx_m"]                     # CAD FINDINGS CLOSED: idler ahead of the sprocket mirror
_pts = [(-_Lc / 2, 0.0), (_Lc / 2, 0.0), (_Lc / 2 + _off + _dxi, _rise), (-_Lc / 2 - _off, _rise)]
_perim = sum(math.dist(_pts[i], _pts[(i + 1) % 4]) for i in range(4))
_band_len = _perim + math.pi * (P["road_wheel_dia_m"] - P["track_band_t_m"])
axiom(F, "track band areal mass", P["track_band_areal_kg_m2"], "kg/m2", "params.track_band_areal_kg_m2 (ASSUMED; supplier value OPEN)")
add(F, "Track band length per side = polygon perimeter + pi (D - t_band)", "EXACT", ["track geometry"], CH["band_len_per_side_m"],
    _band_len, "m", note="polygon %.4f m" % _perim)
_c_band = 2 * _band_len * _w * P["track_band_areal_kg_m2"]
add(F, "Chassis line track_bands = 2 x band length x width x areal mass", "EXACT", [], CHL["track_bands"]["mass_kg"], _c_band, "kg")
# hull tub (V floor pan) from the CAD relations: half-width = gap / 2 - 10 mm, keel at the ground clearance, knee 80 mm under the pan top
_t6 = P["pan_t_mm"]
_tw_ = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
_inner = (P["cap_len"] + 2 * _tw_) * 1000 - 2 * _t6
_hw = (P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]) * 1000          # CAD FINDINGS CLOSED: CAD half-width (gap / 2 - 10 mm)
_dz = P["floor_pan_m"] * 1000 - P["pan_side_drop_m"] * 1000
_yk = _hw - _t6
_lv = _yk * math.sqrt(1 + (_dz / _hw) ** 2)
_endA = 2 * (_hw * P["pan_side_drop_m"] * 1000) + _hw * _dz          # two side rectangles + the V triangle, mm2
_c_pan = (2 * _inner * _lv + 2 * _inner * P["pan_side_drop_m"] * 1000 + 2 * _endA) * _t6 * 1e-9 * rho
axiom(F, "pan plate / side drop (cad/build_cad.py PAN_T, PAN_SIDE_DROP)", P["pan_t_mm"], "mm (drop %g mm)" % (P["pan_side_drop_m"] * 1000), "CAD")
add(F, "Chassis line hull_tub_plates = 2 V plates + 2 side strips + 2 pentagon ends, 6 mm S355 (CAD relations)", "EXACT", [],
    CHL["hull_tub_plates"]["mass_kg"], _c_pan, "kg", note="slope %.1f mm, end area %.0f mm2" % (_lv, _endA))
# frame beams: main RHS between the end wheels' bump-stop x, extensions = convex hull to the axle boss
_La_, _zp_, _zs_ = P["susp_arm_L_m"], P["susp_pivot_z_m"], P["susp_z_stop_m"]
_re_ = P["road_wheel_dia_m"] / 2
_xf = _Lc / 2 + _La_ * (math.cos(math.asin((_zp_ - _re_) / _La_)) - math.cos(math.asin((_zp_ - _zs_) / _La_)))
_zi = _re_ + _rise
_R8 = P["ext_boss_R_m"]
_zb, _zt = P["susp_beam_bot_z_m"], P["susp_beam_bot_z_m"] + P["susp_beam_h_mm"] / 1000
_pitch_ = _Lc / (P["road_wheels_per_side"] - 1)
_xpiv = [_Lc / 2 - i_ * _pitch_ + _La_ * math.cos(math.asin((_zp_ - _re_) / _La_)) for i_ in range(P["road_wheels_per_side"])]


def _ext_outline(sx):
    """CAD FINDINGS CLOSED: drawn extension outline, re-derived here: underside from the main-beam end to the boss bottom with a level
    step at pivot z - pivot edge for +-ext_step_dx around a pivot inside the extension, boss outer half-arc, boss top to beam-top height
    one radius short of the axle, beam top."""
    xa = P["idler_x_abs_m"] if sx > 0 else -P["drive_sprocket_x_abs_m"]
    xe = sx * _xf
    pts = [(xe, _zb)]
    for xp in sorted((x for x in _xpiv if (x - xe) * sx > 0), key=lambda x: sx * x):
        if _zb + (_zi - _R8 - _zb) * (xp - xe) / (xa - xe) > _zp_ - P["susp_pivot_edge_m"] - 1e-9:
            pts += [(xp - sx * P["ext_step_dx_m"], _zp_ - P["susp_pivot_edge_m"]), (xp + sx * P["ext_step_dx_m"], _zp_ - P["susp_pivot_edge_m"])]
    n_ = int(P["ext_arc_n"])
    pts += [(xa + sx * _R8 * math.cos(-math.pi / 2 + math.pi * i / n_), _zi + _R8 * math.sin(-math.pi / 2 + math.pi * i / n_)) for i in range(n_ + 1)]
    return pts + [(xa - sx * _R8, _zt), (xe, _zt)], xa


def _pip(pt, poly):
    c_ = False
    for i in range(len(poly)):
        a_, b_ = poly[i], poly[(i + 1) % len(poly)]
        if (a_[1] > pt[1]) != (b_[1] > pt[1]) and pt[0] < a_[0] + (pt[1] - a_[1]) * (b_[0] - a_[0]) / (b_[1] - a_[1]):
            c_ = not c_
    return c_


_extA = {}
for _sx, _tg in ((1, "front"), (-1, "rear")):
    _ol, _xa_ = _ext_outline(_sx)
    _shoe = abs(sum(_ol[i][0] * _ol[(i + 1) % len(_ol)][1] - _ol[(i + 1) % len(_ol)][0] * _ol[i][1] for i in range(len(_ol)))) / 2
    _h_ = 0.0005                                                          # 0.5 mm grid over the boss disc
    _nin = 0
    for ix in range(int(2 * _R8 / _h_)):
        for iz in range(int(2 * _R8 / _h_)):
            px_, pz_ = _xa_ - _R8 + (ix + 0.5) * _h_, _zi - _R8 + (iz + 0.5) * _h_
            if (px_ - _xa_) ** 2 + (pz_ - _zi) ** 2 <= _R8 ** 2 and _pip((px_, pz_), _ol):
                _nin += 1
    _extA[_tg] = _shoe - _nin * _h_ * _h_
    _pub = CH["beam"]["ext_outline_%s_m" % _tg]
    add(F, "Extension outline (%s) = the drawn outline rule (point by point)" % _tg, "EXACT", [], True,
        len(_pub) == len(_ol) and max(math.dist(a_, b_) for a_, b_ in zip(_pub, _ol)) < 5e-5)
    add(F, "Extension side-plate area (%s) = drawn outline minus the boss disc (0.5 mm grid)" % _tg, "EXACT", [], CH["beam"]["ext_area_%s_m2" % _tg],
        _extA[_tg], "m2", rel=0.003)
_bb, _bh, _bt = P["beam_b_mm"], P["susp_beam_h_mm"], P["beam_t_mm"]
_Arhs = _bb * _bh - (_bb - 2 * _bt) * (_bh - 2 * _bt)
_Ri8 = 1000 * _R8 - P["ext_boss_wall_mm"]
_discs = 4 * (math.pi * _Ri8 ** 2 + math.pi * (_Ri8 ** 2 - (P["stub_axle_od_mm"] / 2) ** 2)) * P["ext_plate_t_mm"] * 1e-9 * rho
_c_beam = 2 * 2 * _xf * _Arhs * 1e-6 * rho + 4 * (_extA["front"] + _extA["rear"]) * P["ext_plate_t_mm"] / 1000 * rho \
    + 4 * math.pi / 4 * ((2000 * _R8) ** 2 - (2000 * _R8 - 2 * P["ext_boss_wall_mm"]) ** 2) * _bb * 1e-9 * rho + _discs
add(F, "Beam length per side = 2 x (L/2 + L_arm (cos theta_ride - cos theta_stop))", "EXACT", [], CH["beam"]["beam_len_m"], 2 * _xf, "m")
add(F, "Chassis line frame_beams = main RHS + 8 drawn extension plates + 4 boss rings + 8 boss end discs", "EXACT", [], CHL["frame_beams"]["mass_kg"],
    _c_beam, "kg", rel=0.003, note="area by grid integration (0.5 mm), tolerance 0.3 %")
# road wheel: A356 hub + press-on tyre (steel band + rubber), annuli
_D = (P["road_wheel_dia_m"] - 2 * P["track_band_t_m"]) * 1000
_bw = P["wheel_w_mm"]
add(F, "Wheel width = 150 mm x w / 0.43, rounded up to 1 mm (V5 band coverage kept)", "EXACT", [], _bw,
    float(math.ceil(round(P["wheel_w_ref_mm"] * _w / P["wheel_w_ref_band_m"], 6))), "mm", tol=0.0)
_Db = _D - 2 * P["tyre_section_h_mm"]
_ann = lambda do, di: math.pi * (do * do - di * di) / 4
_rub = _ann(_D, _Db + 2 * P["tyre_base_band_t_mm"]) * _bw * 1e-9 * P["tyre_rubber_density"]
_sband = _ann(_Db + 2 * P["tyre_base_band_t_mm"], _Db) * _bw * 1e-9 * rho
_dri = _Db - 2 * P["hub_rim_t_mm"]
_Dbo = P["brg_D_mm"] + 2 * P["hub_boss_wall_mm"]
_hub = (_ann(_Db, _dri) * _bw + _ann(_dri, _Dbo) * P["hub_web_t_mm"] + _ann(_Dbo, P["brg_D_mm"]) * _bw) * 1e-9 * P["hub_al_density"]
_mw = _rub + _sband + _hub
axiom(F, "road wheel: tyre section / base band / rubber density / hub rim, web, boss wall / A356 density", P["tyre_section_h_mm"],
      "mm (band %g mm, rubber %g kg/m3, hub %g / %g / %g mm, %g kg/m3)" % (P["tyre_base_band_t_mm"], P["tyre_rubber_density"], P["hub_rim_t_mm"],
                                                                          P["hub_web_t_mm"], P["hub_boss_wall_mm"], P["hub_al_density"]),
      "params (section from the Camso 14x5x10 size; others ASSUMED)")
add(F, "Road wheel mass = rubber + steel base band + A356 hub (rim, web, boss)", "EXACT", [], CH["road_wheel"]["mass_kg"], _mw, "kg",
    note="rubber %.3f, band %.3f, hub %.3f kg" % (_rub, _sband, _hub))
_nrw = 2 * P["road_wheels_per_side"]
add(F, "Chassis line road_wheels = 10 x wheel", "EXACT", [], CHL["road_wheels"]["mass_kg"], _nrw * _mw, "kg")
add(F, "Chassis line idlers = 2 x the same wheel (ASSUMED)", "EXACT", [], CHL["idlers"]["mass_kg"], 2 * _mw, "kg")
_spr_ = 2 * (2 * math.pi * (_D / 2) ** 2 * P["sprocket_disc_t_mm"] * 1e-9 * rho + P["sprocket_rim_kg"] + P["sprocket_hub_kg"])
add(F, "Chassis line sprockets = 2 x (2 discs at the bare wheel diameter + bars + flange) (ASSUMED)", "EXACT", [], CHL["sprockets"]["mass_kg"], _spr_, "kg")
axiom(F, "wheel bearings %s (catalogue)" % P["brg_name"], P["brg_kg"], "kg each (C %g kN, C0 %g kN, d %g x D %g x T %g mm)"
      % (P["brg_C_kn"], P["brg_C0_kn"], P["brg_d_mm"], P["brg_D_mm"], P["brg_T_mm"]), P["brg_url"])
_spl = P["susp_wheel_y0_mm"] + _bw - P["susp_arm_y_mm"] + P["spindle_extra_mm"]
_set = 2 * P["brg_kg"] + P["hub_sundries_kg"] + P["spindle_collar_kg"]
_c_hub = _nrw * (math.pi / 4 * P["spindle_d_mm"] ** 2 * _spl * 1e-9 * rho + _set) \
    + 2 * (math.pi / 4 * P["stub_axle_od_mm"] ** 2 * P["stub_axle_len_mm"] * 1e-9 * rho + _set)
add(F, "Chassis line hubs_bearings = 10 x (45 mm spindle arm plane -> wheel outer face + 20 mm + 2 bearings + sundries + collar) + 2 idler "
       "stub axles with the same set", "EXACT", [], CHL["hubs_bearings"]["mass_kg"], _c_hub, "kg", note="spindle %.0f mm" % _spl)
add(F, "Chassis line tensioners = 2 x %g kg (ASSUMED)" % P["tensioner_kg"], "EXACT", [], CHL["tensioners"]["mass_kg"], 2 * P["tensioner_kg"], "kg")
SUM0 = ST["chassis"]["suspension"]["mass"]
add(F, "Station mass parameter = the sized station (structural suspension.mass)", "EXACT", [], P["susp_station_kg"], SUM0["station_kg"], "kg", tol=6e-4)
add(F, "Chassis line suspension_stations = 10 x sized station", "EXACT", [], CHL["suspension_stations"]["mass_kg"], _nrw * P["susp_station_kg"], "kg")
add(F, "Bump-stop parameter = the sized internal bumper (structural suspension.mass)", "EXACT", [], P["susp_bump_stop_kg"],
    SUM0["bump_stop_each_kg"], "kg", tol=6e-4)
add(F, "Chassis line bump_stops = 10 x sized bumper", "EXACT", [], CHL["bump_stops"]["mass_kg"], _nrw * P["susp_bump_stop_kg"], "kg")
MMJ = ST["chassis"]["module_mounts"]
_mg = MMJ["design"]
_pr = _mg["profile_yz_m"]
_Apr = abs(sum(_pr[i][0] * _pr[(i + 1) % len(_pr)][1] - _pr[(i + 1) % len(_pr)][0] * _pr[i][1] for i in range(len(_pr)))) / 2
_bx, _tb, _ts = _mg["box_bx_mm"] / 1000, _mg["box_t_mm"] / 1000, _mg["seat_t_mm"] / 1000
(_ys0, _z0), (_yb1, _), (_, _z1), (_ys1, _), (_, _zs1), (_, _zs0) = _pr
_m_box = (2 * _Apr * _tb + ((_yb1 - _ys0) + (_yb1 - _ys1) + (_zs1 - _z1) + (_zs0 - _z0) + (_z1 - _z0)) * _bx * _tb) * rho
_zV_ = lambda y: P["ground_clearance_m"] + (P["floor_pan_m"] - P["pan_side_drop_m"]) * y / (P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"])
_m_seat = math.hypot(_ys1 - _ys0, _zV_(_ys1) - _zV_(_ys0)) * _bx * _ts * rho
_rb_, _rby_, _rt_ = _mg["riser_mm"]
_m_ris = (_rb_ * _rby_ - (_rb_ - 2 * _rt_) * (_rby_ - 2 * _rt_)) * 1e-6 * (_mg["riser_z_m"][1] - _mg["riser_z_m"][0]) * rho
add(F, "Module mount mass = riser + plate box (2 profile side plates, bottom, top, step, 2 ends) + seat (re-derived from the geometry)", "EXACT", [],
    MMJ["mass_each_kg"], _m_ris + _m_box + _m_seat, "kg", note="riser %.3f, box %.3f, seat %.3f kg" % (_m_ris, _m_box, _m_seat))
add(F, "Chassis line module_mount_brackets = 8 x the sized mount (structural chassis.module_mounts)", "EXACT", [], CHL["module_mount_brackets"]["mass_kg"],
    8 * MMJ["mass_each_kg"], "kg", tol=6e-3)
add(F, "Mount mass parameter = the sized mount", "EXACT", [], P["module_mount_bracket_kg"], MMJ["mass_each_kg"], "kg", tol=6e-4)
# bolts re-derived per case (elastic bolt group about its centroid, EN 1993-1-8 Table 3.4)
_lp = MMJ["load_point_yz_m"]
_yb_, _zb_ = _mg["bolt_centroid_yz_m"]
_sx_, _sy_ = _mg["bolt_sx_mm"], _mg["bolt_sy_mm"]
_FtR = 0.9 * 1000 * 157 / 1.25
_FvR = 0.6 * 1000 * 157 / 1.25
_ub = 0.0
for _cn, (_Fx, _Fy, _Fz) in MMJ["loads_per_mount_n"].items():
    for _sg in (1, -1):
        _ry, _rz = (_lp[0] - _yb_) * 1000, (_lp[1] - _zb_) * 1000
        _Mx = _ry * _Fz - _rz * _sg * _Fy
        _Ft = abs(_Mx) / (2 * _sy_) + abs(_rz * _Fx) / (2 * _sx_)
        _Fv = math.hypot(_Fx, _Fy) / 4 + abs(_ry * _Fx) / (4 * math.hypot(_sx_ / 2, _sy_ / 2))
        _ub = max(_ub, _Ft / _FtR, _Fv / _FvR, _Fv / _FvR + _Ft / (1.4 * _FtR))
add(F, "Module mount bolts M16 10.9: worst Table 3.4 interaction over V / LAT / LONG (re-derived)", "MODEL", ["bolt group"], _mg["utils"]["bolt"], _ub, "-")
check(F, "Module mounts: every utilisation <= 0.8 (bolts, V-plate bearing and punching, seat plate, box, riser, riser joint and welds); "
         "hull V-plate local bending: separate check (plate_fe.json module_mount_seats)", _mg["util_max"] <= 0.8 + 1e-9,
      note="max %.3f (%s)" % (_mg["util_max"], max(_mg["utils"], key=lambda k_: _mg["utils"][k_])))
FRR = ST["front_module"]["rails"]
add(F, "Chassis line front_module_rails = both sized rails (structural front_module.rails)", "EXACT", [], CHL["front_module_rails"]["mass_kg"],
    FRR["mass_both_kg"], "kg", tol=6e-4)
RTF_ = S["chassis"]["rear_tow_frame"]
_tie, _bmr, _tcp = P["tow_rear_tie_mm"], P["tow_rear_beam_mm"], P["tow_rear_cap_t_mm"]
_tl, _Rl, _wl, _d0l = P["tow_rear_lug"]
_A_tie = (_tie[0] * _tie[1] - (_tie[0] - 2 * _tie[2]) * (_tie[1] - 2 * _tie[2])) * 1e-6
_A_bm = (_bmr[0] * _bmr[1] - (_bmr[0] - 2 * _bmr[2]) * (_bmr[1] - 2 * _bmr[2])) * 1e-6
_seg_ = lambda R_, h_: h_ * math.sqrt(R_ * R_ - h_ * h_) + R_ * R_ * math.asin(h_ / R_)
_m_rtf = (2 * _A_tie * (RTF_["tie_x_m"][1] - RTF_["tie_x_m"][0]) + _A_bm * 2 * RTF_["tie_y_m"][0]
          + 2 * _tcp / 1000 * (RTF_["cap_y_m"][1] - RTF_["cap_y_m"][0]) * _tie[1] / 1000
          + 2 * _tl / 1000 * (_Rl * _wl + _seg_(_Rl, _wl / 2) - math.pi * (_d0l / 2) ** 2) * 1e-6) * rho
add(F, "Rear tow frame mass = 2 ties + cross beam + 2 caps + 2 lugs (re-derived from the published geometry)", "EXACT", [], RTF_["mass_kg"], _m_rtf, "kg")
TLF = ST["chassis"]["mobility"]["tow_eyes"]["lug"]
_m_fl = 2 * TLF["plate_t_mm"] * (TLF["outer_radius_mm"] * TLF["lug_width_mm"] + _seg_(TLF["outer_radius_mm"], TLF["lug_width_mm"] / 2)
                                  - math.pi * (TLF["hole_d0_mm"] / 2) ** 2) * 1e-9 * rho
_m_fc = 2 * ST["front_module"]["tow_eye_rails"]["end_cap_t_mm"] * max(TLF["lug_width_mm"], ST["front_module"]["rails"]["section_mm"][0]) \
    * ST["front_module"]["rails"]["section_mm"][1] * 1e-9 * rho
add(F, "Front tow lugs (2, drawn Type A outline) and end caps (2) masses = the calc.py inputs", "EXACT", [], P["tow_front_lugs_kg"] + P["tow_front_caps_kg"],
    _m_fl + _m_fc, "kg", tol=1.2e-3, note="lugs %.3f, caps %.3f kg" % (_m_fl, _m_fc))
add(F, "Chassis line tow_eyes = rear tow frame + front lugs + front caps", "EXACT", [], CHL["tow_eyes"]["mass_kg"],
    RTF_["mass_kg"] + P["tow_front_lugs_kg"] + P["tow_front_caps_kg"], "kg", tol=1e-3)
_yb_in = P["track_inner_gap_m"] / 2
add(F, "Rear lug and shackle eyes (OD 48) >= 35 mm from the band inner edge: lug |Y| + max(w/2, 24 mm) <= band edge - 35 mm", "EXACT", [],
    True, RTF_["lug_y_m"] + max(_wl / 2000, P["tow_rear_shackle_eye_r_m"]) <= _yb_in - 0.035 + 1e-9)
add(F, "Rear tow-frame ties in the slot: >= 35 mm from the band inner edge", "EXACT", [], True, RTF_["tie_y_m"][1] <= _yb_in - 0.035 + 1e-9)
add(F, "Rear lug tip inside the rear track end (OAL unchanged)", "EXACT", [], True,
    -RTF_["lug_tip_x_m"] <= P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2 + 1e-9)
RTS = ST["chassis"]["mobility"]["tow_eyes"]["rear_tow_frame"]
check(F, "Rear tow frame: every utilisation <= 0.8 (plan portal, tie bases FIXED (ASSUMED), one eye at 2 W / both at W, 0 / +-10 deg; lug "
         "Tables 3.9 / 3.10 and base; lug-to-cap weld; cap bending / wall bearing; cap-to-tie, tie-to-backing and beam-to-tie welds), "
         "FIXED and SPRING bases (FINAL PASS); hull rear end plate: plate_fe.json tow_base", RTS["util_max"] <= 0.8 + 1e-9,
      note="max %.3f (%s)" % (RTS["util_max"], max((k_ for k_ in RTS["utils"] if not k_.endswith("_throat")), key=lambda k_: RTS["utils"][k_])))
# FINAL ENGINEERING PASS (owner decision 1): tie-base backing plates, top chord and the tie cut-outs, re-derived
TBB_ = S["chassis"]["tow_base_backing"]
_hw0 = P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]
_t0 = P["pan_t_mm"] / 1000
_gc0, _ztp = P["ground_clearance_m"], P["ground_clearance_m"] + P["floor_pan_m"]
_zk0 = _ztp - P["pan_side_drop_m"]
_ln0 = math.hypot(_hw0, _zk0 - _gc0)
_bf0, _tf0 = [v / 1000 for v in P["tow_base_chord_mm"]]
_y0b, _y1b = P["tow_base_backing_y_in_m"], _hw0 - _t0
_nint = 2000
_Ab = sum(((_ztp - _tf0) - (_gc0 + (_y0b + (i + 0.5) * (_y1b - _y0b) / _nint) * (_zk0 - _gc0) / _hw0 + _t0 * _ln0 / _hw0)) * (_y1b - _y0b) / _nint
          for i in range(_nint))
add(F, "Tie-base backing area (pocket: |Y| y_in .. side-strip face, V-plate inner face .. chord underside), midpoint rule", "EXACT", [],
    TBB_["backing_area_m2"], _Ab, "m2", tol=5e-5)
_m_tbb = (2 * _Ab * P["tow_base_backing_t_mm"] / 1000 + 2 * _y1b * _bf0 * _tf0 - 2 * P["tow_rear_tie_mm"][0] * P["tow_rear_tie_mm"][1] * 1e-6 * _t0) * rho
add(F, "Chassis line tow_base_backing = 2 backings + top chord - 2 tie cut-outs in the 6 mm end plate", "EXACT", [], CHL["tow_base_backing"]["mass_kg"],
    _m_tbb, "kg", tol=1e-3)
add(F, "Rear tow-frame ties end on the backing face (end-plate inner face)", "EXACT", [], S["chassis"]["rear_tow_frame"]["tie_x_m"][1],
    -(P["cap_len"] + 2 * (P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"])) / 2 + _t0, "m", tol=5e-5)
_BS = RTS["base_stiffness"]
_Itie = (P["tow_rear_tie_mm"][1] * P["tow_rear_tie_mm"][0] ** 3 - (P["tow_rear_tie_mm"][1] - 2 * P["tow_rear_tie_mm"][2]) * (P["tow_rear_tie_mm"][0] - 2 * P["tow_rear_tie_mm"][2]) ** 3) / 12
_EIL0 = 210000.0 * _Itie / (S["chassis"]["rear_tow_frame"]["tie_len_m"] * 1000)
add(F, "Tie E I / L in plan (RHS, sharp corners)", "EXACT", [], _BS["tie_EI_over_L_knm_rad"], _EIL0 / 1e6, "kNm/rad")
add(F, "Tie-base classification EN 1993-1-8 5.2.2.5: S_j / (E I / L) vs 30", "EXACT", [], _BS["ratio_k_over_EI_L"], P["tow_rear_base_k_knm_rad"] * 1e6 / _EIL0, "-")
check(F, "Rear tow frame analysed for both the FIXED and the SPRING (FE stiffness) base", set(c_["support"] for c_ in RTS["base_actions"]) == {"fixed", "spring"})
# HULL HARD POINTS (owner decision on D-49): knee boxes, bulkheads, bolting blocks - geometry and mass re-derived independently
if P.get("hp_fitted"):
    HP_ = S["chassis"]["hull_hard_points"]
    _bw_, _bh_ = P["bay_under_w_m"] * 1000, P["bay_under_h_m"] * 1000
    _hwm, _tm = _hw0 * 1000, P["pan_t_mm"]
    _zbm, _ztm, _zkm = _gc0 * 1000, _ztp * 1000, _zk0 * 1000
    _nzm = _hwm / math.hypot(_hwm, _zkm - _zbm)
    _ybay = (math.floor(min((_ztm - _bh_ - _zbm - _tm / _nzm) / ((_zkm - _zbm) / _hwm) - _bw_ / 2, _hwm - _tm - _bw_ / 2)) + _bw_ / 2) / 1000
    add(F, "Under-floor bay outboard edge |Y| (CAD relation: bay as deep as the pan allows outboard of the V, centre floored to 1 mm)", "EXACT", [],
        HP_["bay_outboard_y_m"], _ybay, "m", tol=5e-5)
    _yw = _ybay + P["hp_web_clear_m"]
    _tt, _tw, _tbh, _tbk = P["hp_top_t_mm"] / 1000, P["hp_web_t_mm"] / 1000, P["hp_bulkhead_t_mm"] / 1000, P["hp_block_t_mm"] / 1000
    _ys = _hw0 - _t0
    _zvi = lambda y_: _gc0 + y_ * (_zk0 - _gc0) / _hw0 + _t0 * _ln0 / _hw0
    _ztu = P["hp_top_z_m"] - _tt
    _xf = (P["cap_len"] + 2 * (P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"])) / 2 - _t0
    _xr = -_xf + P["tow_base_backing_t_mm"] / 1000
    _Lh = _xf - _xr
    _y0c = _yw + _tw
    _tl = P["hp_liner_t_mm"] / 1000
    _Ac = sum((_ztu - _zvi(_y0c + (i + 0.5) * (_ys - _y0c) / _nint)) * (_ys - _y0c) / _nint for i in range(_nint))
    _Acl_ = sum((_ztu - _tl * _ln0 / _hw0 - _zvi(_y0c + (i + 0.5) * (_ys - _tl - _y0c) / _nint)) * (_ys - _tl - _y0c) / _nint for i in range(_nint))
    _Aw = sum((_ztu - _zvi(_yw + (i + 0.5) * _tw / _nint)) * _tw / _nint for i in range(_nint))
    _wb = math.hypot(_ys - _y0c, (_ys - _y0c) * (_zk0 - _gc0) / _hw0)
    _wbl = math.hypot(_ys - _tl - _y0c, (_ys - _tl - _y0c) * (_zk0 - _gc0) / _hw0)
    _nst = P["hp_stations_per_side"]
    add(F, "Knee-box web bay-side face = bay outboard edge + 11 mm (10 mm fixed-to-fixed rule + 1 mm)", "EXACT", [], HP_["web_y_m"][0], _yw, "m", tol=5e-5)
    add(F, "Knee-box length = front end-plate inner face - (rear end-plate inner face + tow-base backing t)", "EXACT", [], HP_["length_m"], _Lh, "m", tol=5e-5)
    add(F, "Hard-point bulkhead cell area (web box face .. side-strip face, V-plate inner face .. top-plate underside), midpoint rule", "EXACT", [],
        HP_["areas_m2"]["bulkhead"], _Ac, "m2", tol=5e-5, note="published to 4 decimals (m2): half a unit")
    add(F, "Hard-point bulkhead cell area in the end-liner zones (inside the liners), midpoint rule", "EXACT", [], HP_["areas_m2"]["bulkhead_lined"], _Acl_, "m2", tol=5e-5, note="published to 4 decimals (m2): half a unit")
    add(F, "Inner-web section area (sloped foot), midpoint rule", "EXACT", [], HP_["areas_m2"]["web"], _Aw, "m2", tol=5e-5, note="published to 4 decimals (m2): half a unit")
    add(F, "Bolting-block width along the slope (web box face .. side-strip face)", "EXACT", [], HP_["block_width_slope_m"], _wb, "m", tol=5e-5)
    add(F, "Bulkheads (both sides) = 2 x the synced count per side", "EXACT", [], HP_["n_bulkheads"], 2 * P["hp_bulkheads_per_side"], "-", tol=0.0)
    _ybk = P["tow_base_backing_y_in_m"]
    _Acl = sum((P["hp_top_z_m"] - _zvi(_yw + (i + 0.5) * (_ybk - _yw) / _nint)) * (_ybk - _yw) / _nint for i in range(_nint))
    add(F, "Rear closure block section (|Y| web face .. backing inner edge, V-plate inner face .. top-plate top face), midpoint rule", "EXACT", [],
        HP_["areas_m2"]["rear_closure"], _Acl, "m2", tol=5e-5, note="published to 4 decimals (m2): half a unit")
    _Lln = sum(P["hp_liner_len_m"]) if _tl > 0 else 0.0
    _Alb = _wb * _tl
    _Als = _tl * (_ztu - (_zvi(_ys) + _tl * _ln0 / _hw0))
    _nbl = 2 * P["hp_bulkheads_lined_per_side"] if _tl > 0 else 0
    _nkl = 2 * P["hp_blocks_lined_per_side"] if _tl > 0 else 0
    _m_hp = (2 * (_ys - _yw) * _tt * _Lh + 2 * _Aw * _Lh + ((2 * P["hp_bulkheads_per_side"] - _nbl) * _Ac + _nbl * _Acl_) * _tbh
             + ((2 * _nst - _nkl) * _wb + _nkl * _wbl) * _tbk * P["hp_block_len_m"]
             + 2 * _Acl * P["tow_base_backing_t_mm"] / 1000 + 2 * (_Alb + _Als) * _Lln) * rho
    add(F, "Chassis line hull_hard_points = 2 top plates + 2 inner webs + bulkheads + blocks + 2 rear closure blocks + end liners (re-derived)", "EXACT", [], CHL["hull_hard_points"]["mass_kg"],
        _m_hp, "kg", tol=0.05)
    add(F, "Knee-box top plate >= 10 mm under the tow-base top chord", "EXACT", [], True,
        P["hp_top_z_m"] <= _ztp - P["tow_base_chord_mm"][1] / 1000 - 0.010 + 1e-9)
    _MMr = ST["chassis"]["module_mounts"]
    add(F, "Rear module mount: seat aft edge at or forward of the tow-base backing face (hard-point rear support)", "EXACT", [], True,
        _MMr["x_m"][-1] - _MMr["design"]["box_bx_mm"] / 2000 >= _xr - 1e-9)
_c_other = sum(CHL[k_]["mass_kg"] for k_ in CHL if k_ not in ("track_bands", "fasteners_allowance"))
add(F, "Chassis line fasteners_allowance = 5 %% of the itemised lines other than the bands (ASSUMED)", "EXACT", [],
    CHL["fasteners_allowance"]["mass_kg"], 0.05 * _c_other, "kg")
_ch_line = sum(l_["mass_kg"] for l_ in CH["lines"])
add(F, "Chassis total = sum of the %d lines" % len(CH["lines"]), "EXACT", [], CH["total_kg"], _ch_line, "kg", tol=0.0005 * len(CH["lines"]),
    note="tolerance: each published line is rounded to 0.001 kg (0.0005 x the line count; was a fixed 0.002 for 15 lines)")
add(F, "BOM line 'Chassis' = the parametric chassis total", "EXACT", ["bom"], BOMD["Chassis"], _ch_line, "kg")
add(F, "Every chassis line carries a basis and a status (CALCULATED / CATALOG / ASSUMED / SIZED / CAD)", "EXACT", [], True,
    all(l_["basis"] and l_["status"] for l_ in CH["lines"]))
_WCR0 = ST["front_module"]["winch_cradle"]
add(F, "BOM line 'Winch cradle' = the sized cradle (structural front_module.winch_cradle)", "EXACT", ["bom"], BOMD["Winch cradle"],
    _WCR0["mass_kg"], "kg")
add(F, "Winch-cradle mass parameter = the sized cradle", "EXACT", [], P["m_winch_cradle"], _WCR0["mass_kg"], "kg", tol=0.06)
_guards_kg = 2 * ((_Lc + 2 * _off + _dxi) * P["track_width_m"] - (_Lr + 2 * _off) * P["track_width_v4_m"]) * P["track_guard_t_m"] * rho
_mud_line = P["m_mud_kit"] + _guards_kg
add(F, "BOM line 'Mud kit' = 20 + track guards 2 x (top run x w - ref top run x 0.40) x t x rho", "EXACT", ["bom"],
    BOMD["Mud kit"], _mud_line, "kg")
_gate_line = P["m_cage_gate"] + P["m_fibre_fairlead_kg"]
axiom(F, "fibre roller fairlead in the gate top rail", P["m_fibre_fairlead_kg"], "kg", "params (V5, ASSUMED)")
add(F, "BOM line 'Cage rear loading gate' = gate + fibre fairlead", "EXACT", ["bom"], BOMD["Cage rear loading gate"], _gate_line, "kg")
# FINAL ENGINEERING PASS (owner decision 3): rear bay standoff hood on the gate, re-derived from the geometry rules
HDS = S.get("bay_hood")
_tw_ = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
_rbx = S["vehicle"]["rear_bay_x_m"]
if HDS:
    _xg_ = -((P["cap_len"] + 2 * _tw_) / 2 + P["cage_standoff_end_m"])
    _xr_ = _rbx[1] - P["cage_standoff_end_m"]
    _zl_ = P["ground_clearance_m"] + P["bay_rear_h_m"]
    _zt_ = _zl_ + P["cage_standoff_roof_m"]
    _hw_ = P["track_inner_gap_m"] / 2 - P["bay_hood_band_clear_m"]
    _zs_ = _zl_ + P["bay_hood_side_gap_m"]
    _zb_ = P["ground_clearance_m"]
    _RTF0 = S["chassis"]["rear_tow_frame"]
    _ar_ = math.radians(P["bay_hood_rope_angle_deg"])
    _zc_ = sum(_RTF0["lug_z_m"]) / 2
    _yax = _RTF0["lug_y_m"] - (_RTF0["lug_hole_x_m"] - _xr_) * math.tan(_ar_)
    _ytg = math.floor((_yax - (P["bay_hood_rope_d_m"] / 2 + P["bay_hood_rope_clear_m"]) / math.cos(_ar_)) * 1e4 + 1e-9) / 1e4   # rounded down to 0.1 mm
    _zn_ = _zc_ + P["bay_hood_rope_d_m"] / 2 + P["bay_hood_rope_clear_m"]
    _A_h = ((_xg_ - _xr_) * 2 * _hw_ + 2 * _hw_ * (_zt_ - _zn_) + 2 * _ytg * (_zn_ - _zb_) + 2 * (_xg_ - _xr_) * (_zt_ - _zs_))
    _Wc_ = P["cap_wid"] + 2 * _tw_ + 2 * P["cage_standoff_side_m"]
    _rail_ = (_Wc_ - 2 * P["cage_frame_tube_m"]) * (40.0 ** 2 - 34.0 ** 2) * 1e-6 * P["al_density"]
    _hood_kg = _A_h * (P["cage_areal_kg_m2"] + P["net_areal_kg_m2"]) + _rail_
    add(F, "Bay hood rear panel at the END standoff behind the bay rear face (x = bay rear - %.2f m)" % P["cage_standoff_end_m"], "EXACT", [],
        HDS["x_m"][0], _xr_, "m", tol=5e-5)
    add(F, "Bay hood top panel at the ROOF standoff above the bay lid (z = %.3f + %.2f m)" % (_zl_, P["cage_standoff_roof_m"]), "EXACT", [],
        HDS["z_top_m"], _zt_, "m", tol=5e-5)
    add(F, "Bay hood front = cage rear plane (gate outer face)", "EXACT", [], HDS["x_m"][1], _xg_, "m", tol=5e-5)
    add(F, "Bay hood half-width = band inner edge - 35 mm (band rule)", "EXACT", [], HDS["y_half_m"], _hw_, "m", tol=5e-5)
    add(F, "Bay hood tongue half-width: tongue edge 35 mm perpendicular to the ASSUMED 24 mm rope at -10 deg (axis through the lug pin), at the panel outer plane", "EXACT", [],
        HDS["tongue_half_width_m"], _ytg, "m", tol=5e-5)
    add(F, "Bay hood rear panel full width from the rope line + rope radius + 35 mm", "EXACT", [], HDS["z_full_width_from_m"], _zn_, "m", tol=5e-5)
    add(F, "Bay hood area = top + rear upper + tongue + 2 sides", "EXACT", [], HDS["area_m2"], _A_h, "m2", tol=5e-5)
    add(F, "Bay hood mass = area x (cage areal + net areal) + gate cross rail SHS 40x40x3 6082", "EXACT", [], HDS["mass_kg"], _hood_kg, "kg", tol=5e-4)
    add(F, "BOM line 'Rear bay standoff hood' = hood mass", "EXACT", ["bom"], BOMD["Rear bay standoff hood on the loading gate"], _hood_kg, "kg")
    add(F, "Bay hood: rope clearances (tongue: 35 mm, its half-width rounded down to 0.1 mm, so 35.0..35.1; panel above = 35 mm), sides above the rope",
        "EXACT", [], True,
        0.035 - 1e-9 <= HDS["rope_clearance_m"]["tongue"] < 0.035 + 1e-4 and abs(HDS["rope_clearance_m"]["rear_panel_above"] - 0.035) < 1e-6
        and HDS["rope_clearance_m"]["sides"] >= 0.035 - 1e-9)
    _nw = max(0.0, P["bay_rear_w_m"] / 2 - _ytg) * (_zn_ - _zb_)
    add(F, "Bay rear face strip not behind slats (each side, rope passage beside the tongue) = (bay half-width - tongue) x (rope rail - bay bottom)",
        "EXACT", [], HDS["bay_rear_unprotected_notches_m"]["each_m2"], _nw, "m2", tol=5e-5,
        note="reported limitation: the notch is wider than the 85 mm PG-7 caliber")
else:
    _hood_kg = 0.0
# front module guard and deck from the member list (square-corner SHS)
_shs = lambda a, t: (a * a - (a - 2 * t) ** 2) * 1e-6
_deck_kg = P["fm_deck_l_m"] * P["fm_deck_w_m"] * P["fm_deck_t_mm"] / 1000 * P["al_density"]
_guard_kg = sum(n * l * _shs(a, t) * rho for n, l, a, t in P["fm_guard"].values())
add(F, "Front-module deck %g mm x %.2f x %.2f m x %g" % (P["fm_deck_t_mm"], P["fm_deck_l_m"], P["fm_deck_w_m"], P["al_density"]), "EXACT", ["fm_deck_t_mm"], S["front_module_mass"]["deck_kg"], _deck_kg, "kg")
add(F, "Front-module guard: sum n l (a^2 - (a-2t)^2) rho over the members", "EXACT", ["fm_guard"], S["front_module_mass"]["guard_kg"], _guard_kg, "kg")
add(F, "BOM line 'Front-module genset guard and deck' = deck + guard (V5 derived, V4 30 kg ASSUMED)", "EXACT", ["bom"],
    BOMD["Front-module genset guard and deck"], _deck_kg + _guard_kg, "kg")

axiom(F, "genset adapter bars (2 x S355 flat, V5 FOLLOW-UP owner)", P["m_genset_adapter_bars"], "kg", "params.m_genset_adapter_bars")
add(F, "BOM line 'Genset adapter bars (2 x S355 flat)' = 8 kg", "EXACT", ["bom"], BOMD["Genset adapter bars (2 x S355 flat)"],
    P["m_genset_adapter_bars"], "kg", tol=0.0)
_fl = P["genset_adapter_bar_mm"]
add(F, "Adapter flats as specified (2 x %g x %g x %g mm S355) are within the 8 kg line" % tuple(_fl), "EXACT", [], True,
    2 * _fl[0] * _fl[1] * _fl[2] * 1e-9 * rho <= P["m_genset_adapter_bars"], note="%.2f kg of steel" % (2 * _fl[0] * _fl[1] * _fl[2] * 1e-9 * rho))

# ---- battery pack selection / gross-mass fixed point (independent of calc.py's loop) ----
m_mast_each = P["m_mast_kit"] + P["m_mast_stub_kg"]
m_fixed = (_ch_line + P["m_motors"] + P["m_gen"] + P["m_genset_adapter_bars"] + P["m_fuel_system"]
           + P["fuel_l"] * P["fuel_density"] + P["m_winch"] + P["m_winch_cradle"] + _mud_line + m_armour + m_stf
           + P["m_capsule_fitout"] + P["m_cooling_kit"] * P["cooling_kit_fitted"] + m_bay
           + m_cage + _gate_line + _hood_kg + P["m_front_net_cover"] + _deck_kg + _guard_kg + P["m_electronics"] + P["m_threat_warning"]
           + m_mast_each * P["n_masts"] + m_payload)
F = "Mass budget"
km = 1 + P["m_margin_frac"]
eta = P["drivetrain_eff"]
u = P["battery_usable"]
e_spec = P["battery_wh_per_kg"]
r_res = P["mission_reserve"]
FULL_FACTOR = P["full_mission_factor"]
CREEP_KM = P["creep_km_each_end"]
axiom("Energy and battery", "full-mission-on-battery factor", FULL_FACTOR, "-", "params.full_mission_factor")
axiom("Energy and battery", "creep distance at each end of silent leg", CREEP_KM, "km", "params.creep_km_each_end")
axiom("Energy and battery", "pack margin over sized energy", P["pack_margin_min"], "-", "params.pack_margin_min")
axiom("Energy and battery", "standard cell capacities (108s)", P["cell_ah_options"][0], "Ah (to %g Ah)" % P["cell_ah_options"][-1],
      "params.cell_ah_options")
d_s = 2 * P["silent_zone_km"] * 1000                     # m
t_s = 2 * (P["silent_zone_km"] - CREEP_KM) / P["cruise_speed_kmh"] + 2 * CREEP_KM / P["creep_speed_kmh"]  # h
d_f = 2 * P["evac_distance_km"] * 1000
t_f = d_f / 1000 / P["cruise_speed_kmh"]
# Hotel: recomputed from its parts (not read as one number)
Ph = P["hotel_base_w"] + P["threat_warning_w"] + P["gimbal_w_each"] * P["n_masts"] + P["hotel_reserve_w"]
VNOM = P["batt_cells_series"] * P["cell_v_nom"]


def requirements(mb):
    """Sized energy (Wh, nominal) of each branch for a vehicle carrying mb kg of battery."""
    mg = km * (m_fixed + mb) * g
    Es = P["rolling_coeff_soft"] * mg * d_s / eta / 3600 + Ph * t_s
    Ef = P["rolling_coeff_hard"] * mg * d_f / eta / 3600 + Ph * t_f
    return Es * (1 + r_res) / u, Ef * FULL_FACTOR / u, Es, Ef


def select(ah):
    """Ah -> cell the vehicle carrying an ah pack needs (smallest standard size with 3 % margin)."""
    req = max(requirements(VNOM * ah / e_spec)[:2])
    for a in P["cell_ah_options"]:
        if VNOM * a >= (1 + P["pack_margin_min"]) * req:
            return a
    return None


OPTS = P["cell_ah_options"]
sel = [select(a) for a in OPTS]
monotone = all(sel[i] is not None and sel[i + 1] is not None and sel[i] <= sel[i + 1] for i in range(len(OPTS) - 1))
fixed = [a for a, b in zip(OPTS, sel) if a == b]
ah_star = min(fixed) if fixed else None
mb_star = VNOM * ah_star / e_spec
R_sil, R_full, E_silent, E_full = requirements(mb_star)
E_sized = max(R_sil, R_full)
E_pack = VNOM * ah_star
m_gross = km * (m_fixed + mb_star)
mg_N = m_gross * g
B = S["battery"]
add(F, "Selection map Ah -> Ah is monotone non-decreasing (no two-cycle possible)", "EXACT", ["cell_ah_options"],
    True, monotone, note="map %s -> %s" % (OPTS, sel))
add(F, "Least fixed point: smallest self-consistent standard cell", "EXACT", ["fixed point"], B["cell_ah"], ah_star, "Ah",
    tol=0.0, source="spec.battery.cell_ah", note="self-consistent options %s" % fixed)
i_star = OPTS.index(ah_star)
add(F, "Next smaller cell does not cover its own (lighter) vehicle", "EXACT", [], True,
    i_star == 0 or select(OPTS[i_star - 1]) != OPTS[i_star - 1],
    note="%s Ah would need %s Ah" % (OPTS[i_star - 1], select(OPTS[i_star - 1])) if i_star else "smallest option")
add(F, "Battery mass follows the fitted pack: 108 x 3.2 V x Ah / 150 Wh/kg", "EXACT", ["battery_wh_per_kg"],
    B["mass_kg"], mb_star, "kg", source="spec.battery.mass_kg")
add(F, "Gross mass (fixed + battery) x 1.05", "EXACT", ["all masses", "m_margin_frac"],
    S["performance"]["gross_mass_kg"], m_gross, "kg", source="spec.performance.gross_mass_kg")
add(F, "Gross weight m g", "EXACT", ["g"], S["performance"]["gross_weight_kn"], mg_N / 1000, "kN",
    source="spec.performance.gross_weight_kn")
bom_lines = [r for r in BOM_ROWS[1:] if r[0] != "GROSS"]
bom_sum = sum(float(r[1]) for r in bom_lines)
bom_gross = float([r for r in BOM_ROWS if r[0] == "GROSS"][0][1])
add(F, "Mass closure: BOM lines sum to gross (bom.csv)", "EXACT", ["bom.csv"], bom_gross, bom_sum, "kg",
    tol=1e-6, source="bom.csv GROSS row", note="%d lines" % len(bom_lines))
add(F, "Mass closure: BOM gross equals spec gross", "EXACT", ["bom.csv", "spec.json"],
    float(S["performance"]["gross_mass_kg"]), bom_gross, "kg", tol=0.0)
add(F, "Margin = 5 % of (fixed + battery), exact", "EXACT", ["m_margin_frac"], S["mass"]["m_margin_exact_kg"],
    P["m_margin_frac"] * (m_fixed + mb_star), "kg", source="spec.mass.m_margin_exact_kg",
    note="BOM margin line %.1f kg absorbs rounding of the gross to the kg" % BOMD["Margin"])
add(F, "Load per track = gross / 2", "EXACT", [], S["performance"]["load_per_track_kg"], m_gross / 2, "kg",
    source="spec.performance.load_per_track_kg")
# V4: mast tube-stack mass recomputed from the 5-section geometry (independent of mast.py)
_n = MAA["sections"]
_secs = [(MAA["base_od_m"] + (MAA["tip_od_m"] - MAA["base_od_m"]) * i / (_n - 1),
          MAA["base_wall_m"] + (MAA["tip_wall_m"] - MAA["base_wall_m"]) * i / (_n - 1)) for i in range(_n)]
_ann = lambda od, w: math.pi / 4 * (od ** 2 - (od - 2 * w) ** 2)
m_mast_geo = MAA["collar_factor"] * MAA["rho_al"] * MAA["section_len_m"] * sum(_ann(od, w) for od, w in _secs)
axiom(F, "mast collars/locks/pads factor on bare tube", MAA["collar_factor"], "-", "mast A (owner +25 %)")
add(F, "Mast mass = 1.25 x rho x l_section x sum(pi/4 (OD^2 - ID^2)), 5 sections linear taper", "EXACT",
    ["base/tip OD and wall", "section_len_m"], MA["tube_stack"]["mast_mass_kg"], m_mast_geo, "kg", source="mast.json tube_stack")
add(F, "Mast kit allowance >= mast + gimbal 1.5 + tilt base 5.0 + cabling 1.5 kg", "EXACT", ["m_mast_kit"],
    True, m_mast_geo + MAA["gimbal_mass_kg"] + 5.0 + 1.5 <= P["m_mast_kit"], source="mast.json / params",
    note="%.2f kg build-up vs %.1f kg allowance" % (m_mast_geo + MAA["gimbal_mass_kg"] + 6.5, P["m_mast_kit"]))
_stub_kg = MAA["rho_al"] * _ann(MAA["stub_od_m"], MAA["stub_wall_m"]) * MAA["stub_m"]
add(F, "Stub allowance >= stub tube (%gx%g, %.2f m) + 0.7 kg flange/bolts" % (MAA["stub_od_m"] * 1000, MAA["stub_wall_m"] * 1000, MAA["stub_m"]),
    "EXACT", ["m_mast_stub_kg"], True, _stub_kg + 0.7 <= P["m_mast_stub_kg"], note="tube %.3f kg, allowance %g kg" % (_stub_kg, P["m_mast_stub_kg"]))
add(F, "Stub allowance reconciles with the V5 CAD stub (tube 1.23 kg + 10/6 mm plates 1.09 kg, cad/README 7) within the 5 % gate",
    "EXACT", ["m_mast_stub_kg"], True, abs(1.23 + 1.09 - P["m_mast_stub_kg"]) / P["m_mast_stub_kg"] <= 0.05,
    note="2.32 kg CAD vs %g kg allowance (%+.1f %%)" % (P["m_mast_stub_kg"], 100 * (2.32 - P["m_mast_stub_kg"]) / P["m_mast_stub_kg"]))

# ==========================================================================
# 3. ARMOUR: areal densities and THOR floor
# ==========================================================================
F = "Armour"
axiom(F, "steel density", rho, "kg/m3", "params.steel_density")
axiom(F, "wall/floor/end plate", P["wall_steel_mm"], "mm Armox 600T", "params.wall_steel_mm")
axiom(F, "roof plate", P["roof_steel_mm"], "mm Armox 600T", "params.roof_steel_mm")
axiom(F, "liner areal mass", P["liner_areal_kg_m2"], "kg/m2", "params.liner_areal_kg_m2")
add(F, "Wall areal density t*rho + liner", "EXACT", ["wall_steel_mm", "steel_density"],
    S["capsule"]["wall_areal_kg_m2"], P["wall_steel_mm"] / 1000 * rho + P["liner_areal_kg_m2"], "kg/m2")
add(F, "Roof areal density t*rho + liner", "EXACT", ["roof_steel_mm", "steel_density"],
    S["capsule"]["roof_areal_kg_m2"], P["roof_steel_mm"] / 1000 * rho + P["liner_areal_kg_m2"], "kg/m2")
fsp_m, fsp_d = ST["capsule"]["fsp"]["mass_g"], ST["capsule"]["fsp"]["dia_mm"]


def thor_ms(t_mm):
    # Project THOR, mild steel, normal incidence: V50 = 10^6.523 (h A)^0.906 m^-0.963 [ft/s; in, in2, grain]
    h_in = t_mm / 25.4
    a_in2 = math.pi * (fsp_d / 25.4) ** 2 / 4
    m_gr = fsp_m / 0.06479891           # 1 grain = 64.79891 mg
    return 10 ** 6.523 * (h_in * a_in2) ** 0.906 * m_gr ** -0.963 * 0.3048


add(F, "THOR mild-steel V50 floor, 6 mm, 20 mm FSP", "MODEL", ["wall_steel_mm", "fsp"],
    ST["capsule"]["thor_mild_steel_v50_ms"]["side_wall"], thor_ms(P["wall_steel_mm"]), "m/s",
    source="structural.capsule.thor_mild_steel_v50_ms", note="mild-steel equation: a FLOOR for Armox, not a prediction")
add(F, "THOR mild-steel V50 floor, 8 mm roof", "MODEL", ["roof_steel_mm", "fsp"],
    ST["capsule"]["thor_mild_steel_v50_ms"]["roof"], thor_ms(P["roof_steel_mm"]), "m/s")

# ==========================================================================
# 4. CAPSULE PLATES: Roark Table 11.4 case 8a (all edges fixed, uniform pressure)
# ==========================================================================
F = "Capsule plates"
# (a/b, beta1 at centre of long edge, alpha deflection); a/b = inf is b/a = 0.
ROARK_FIXED = [(1.0, 0.3078, 0.0138), (1.2, 0.3834, 0.0188), (1.4, 0.4356, 0.0226), (1.6, 0.4680, 0.0251),
               (1.8, 0.4872, 0.0267), (2.0, 0.4974, 0.0277), (float("inf"), 0.5000, 0.0284)]


def roark_coeffs(a, b):
    """Interpolate linearly in b/a (0 for an infinitely long plate). Independent of structural.py,
    which interpolates in a/b and inserts a/b = 3 -> 0.5."""
    x = b / a
    pts = [(1.0 / r if r != float("inf") else 0.0, be, al) for r, be, al in ROARK_FIXED]   # x descending
    for (x0, b0, a0), (x1, b1, a1) in zip(pts, pts[1:]):
        if x1 <= x <= x0:
            f = (x0 - x) / (x0 - x1)
            return b0 + f * (b1 - b0), a0 + f * (a1 - a0)
    raise ValueError("a/b out of table")


axiom(F, "Armox 600T yield (design intent)", SA["armox600_yield_mpa"], "MPa", "structural A")
axiom(F, "side overpressure (quasi-static)", SA["side_overpressure_kpa"], "kPa", "structural A",
      note="safety-relevant: not a blast calculation")
axiom(F, "roof overpressure (quasi-static)", SA["roof_overpressure_kpa"], "kPa", "structural A",
      note="safety-relevant")
axiom(F, "dynamic load factor", SA["dynamic_load_factor"], "-", "structural A", note="safety-relevant")
E_st = SA["steel_E_gpa"] * 1e9
ROARK_TOL_NOTE = ("tolerance 2 %: Roark tabulates a/b = 2 and infinity only; the two scripts use different "
                  "interpolation schemes between them (structural.py: linear in a/b with a/b=3 -> 0.5; "
                  "here: linear in b/a), which differ by up to 1.3 % in alpha")
for pc in ST["capsule"]["panel_checks"]:
    a, b, t, q = pc["a_m"], pc["b_m"], pc["t_mm"] / 1000, pc["q_kpa"] * 1e3
    be, al = roark_coeffs(a, b)
    sig = be * q * b * b / t / t / 1e6
    w = al * q * b ** 4 / (E_st * t ** 3) * 1000
    name = pc["panel"].split(",")[0]
    add(F, "%s: sigma_max = beta q b^2/t^2" % name, "MODEL", ["Roark 8a", "q", "t"], pc["sigma_static_mpa"], sig,
        "MPa", tol=max(0.02 * pc["sigma_static_mpa"], 0.5), note=ROARK_TOL_NOTE)
    add(F, "%s: utilisation with DLF 2 = 2 sigma / 1500" % name, "MODEL", ["DLF", "yield"], pc["util_dlf"],
        sig * SA["dynamic_load_factor"] / SA["armox600_yield_mpa"], "-", tol=max(0.02 * pc["util_dlf"], 0.005),
        note=ROARK_TOL_NOTE)
    add(F, "%s: w_max = alpha q b^4/(E t^3)" % name, "MODEL", ["Roark 8a", "E"], pc["w_static_mm"], w, "mm",
        tol=max(0.02 * pc["w_static_mm"], 0.05), note=ROARK_TOL_NOTE)
    add(F, "%s: w/t (small-deflection validity measure)" % name, "MODEL", ["Roark 8a"], pc["w_over_t"], w / pc["t_mm"],
        "-", tol=max(0.02 * pc["w_over_t"], 0.005), note=ROARK_TOL_NOTE)
    if pc["design_field"]:
        add(F, "%s: w/t <= validity limit %.1f" % (name, SA["plate_w_over_t_validity"]), "MODEL", ["validity limit"],
            pc["small_deflection_valid"], w / pc["t_mm"] <= SA["plate_w_over_t_validity"],
            note="w/t %.2f; ideal <= %.1f: %s" % (w / pc["t_mm"], SA["plate_w_over_t_ideal"],
                                                 "met" if w / pc["t_mm"] <= SA["plate_w_over_t_ideal"] else "NOT met"))
axiom(F, "small-deflection limits: ideal / validity", SA["plate_w_over_t_ideal"], "w/t (validity %.1f)" % SA["plate_w_over_t_validity"],
      "structural A (ideal: owner; validity: ASSUMED)", note="linear Roark over-predicts for clamped edges beyond ~0.5 t")
_dfs = [pc for pc in ST["capsule"]["panel_checks"] if pc["design_field"]]
check(F, "Every design plate field within small-deflection validity (w/t <= %.1f)" % SA["plate_w_over_t_validity"],
      all(pc["w_static_mm"] / pc["t_mm"] <= SA["plate_w_over_t_validity"] for pc in _dfs),
      note="above the 0.5 ideal: " + ("; ".join("%s %.2f" % (pc["panel"].split(",")[0] + "," + pc["panel"].split(",")[1], pc["w_over_t"])
                                       for pc in _dfs if pc["w_over_t"] > SA["plate_w_over_t_ideal"]) or "none"))

# ==========================================================================
# 5. DOOR AND LATCHES
# ==========================================================================
F = "Door and latches"
dA = SA["ramp_w_m"] * SA["ramp_h_m"]
axiom(F, "rear door aperture W", SA["ramp_w_m"], "m", "structural A", crosscheck=EA["door_w_m"],
      note="cross-checked against electrical A door_w_m")
axiom(F, "rear door aperture H", SA["ramp_h_m"], "m", "structural A", crosscheck=EA["door_h_m"])
axiom(F, "latch design factor", SA["latch_factor"], "-", "structural A", note="safety-relevant")
axiom(F, "latch pin shear allowable", SA["latch_pin_shear_allow_mpa"], "MPa", "structural A")
blast = SA["side_overpressure_kpa"] * dA
per_latch = blast * SA["latch_factor"] / SA["n_latches"]
d_pin = math.sqrt(4 * per_latch * 1e3 / (math.pi * SA["latch_pin_shear_allow_mpa"]))
D = ST["capsule"]["door"]
add(F, "Door blast load p A", "EXACT", ["side_overpressure_kpa", "door"], D["blast_total_kn"], blast, "kN")
add(F, "Per-latch design load 3 p A / 4", "EXACT", ["latch_factor", "n_latches"], D["per_latch_kn"], per_latch, "kN")
add(F, "Pin diameter, single shear d = sqrt(4F/(pi tau))", "MODEL", ["pin tau"], D["pin_d_single_shear_mm"], d_pin, "mm")
add(F, "Pin diameter, double shear d/sqrt(2)", "MODEL", ["pin tau"], D["pin_d_double_shear_mm"], d_pin / math.sqrt(2), "mm")
add(F, "Selected 20 mm pin >= required single-shear diameter", "EXACT", [], True, D["pin_d_selected_mm"] >= d_pin)
add(F, "Door mass A (t rho + liner)", "EXACT", ["ramp_eff_mm"], D["mass_kg"],
    dA * (SA["ramp_eff_mm"] / 1000 * rho + P["liner_areal_kg_m2"]), "kg")
add(F, "Overpressure force on door at 50 mbar", "EXACT", ["overpressure_mbar_spec"],
    EL["ventilation"]["overpressure_spec_force_on_door_kn"], EA["overpressure_mbar_spec"] * 100 * dA / 1000, "kN")

# ==========================================================================
# 6. SHEAR MOUNTS (V3: M24 10.9, ISO 898-1)
# ==========================================================================
F = "Shear mounts"
Mn = ST["capsule"]["mounts"]
axiom(F, "mount design accelerations", SA["mount_g_vert"], "g vert (10 g lat/long)", "structural A",
      note="safety-relevant; inertial design case, not blast")
axiom(F, "%s proof load / stress area" % SA["mount_bolt"], SA["mount_proof_kn"], "kN (%g mm2)" % SA["mount_stress_area_mm2"],
      "ISO 898-1 via structural A", crosscheck=round(830.0 * SA["mount_stress_area_mm2"] / 1000),
      note="cross-check: 10.9 proof stress 830 MPa x A_s")
axiom(F, "friction coefficient at the mount faying surface", SA["slip_mu"], "-", "structural A")
m_cp = S["capsule"]["m_armour_total"] + m_stf + P["m_capsule_fitout"] + m_payload   # V4: + explicit stiffeners
Fv = m_cp * g * SA["mount_g_vert"] / SA["n_mounts"] / 1000
Fl = m_cp * g * SA["mount_g_lat"] / SA["n_mounts"] / 1000
Vcap = 0.6 * SA["mount_uts_mpa"] * SA["mount_stress_area_mm2"] / 1000
pre = SA["preload_frac"] * SA["mount_proof_kn"]
add(F, "Per-mount vertical load m a / 4 at 20 g", "EXACT", ["mount_g_vert"], Mn["per_mount_vert_kn"], Fv, "kN")
add(F, "Per-mount lateral load at 10 g", "EXACT", ["mount_g_lat"], Mn["per_mount_lat_kn"], Fl, "kN")
add(F, "Bolt shear capacity 0.6 f_u A_s", "MODEL", ["bolt"], Mn["bolt_shear_cap_kn"], Vcap, "kN")
add(F, "Interaction (Fv/Fp)^2 + (Fl/Vcap)^2 < 1", "MODEL", ["bolt"], Mn["interaction"],
    (Fv / SA["mount_proof_kn"]) ** 2 + (Fl / Vcap) ** 2, "-", tol=0.0005)
add(F, "Tightening torque K d F_preload", "MODEL", ["bolt_K", "preload_frac"], Mn["torque_nm"],
    SA["bolt_K"] * SA["mount_bolt_d_mm"] / 1000 * pre * 1e3, "N m", tol=5.0, note="published rounded to 10 N m")
add(F, "Friction slip capacity per bolt 0.7 F_p mu", "MODEL", ["slip_mu"], Mn["slip_cap_kn"], pre * SA["slip_mu"], "kN")
add(F, "Slip ratio = slip capacity / 10 g lateral load", "EXACT", [], Mn["slip_ratio"], pre * SA["slip_mu"] / Fl, "-")
add(F, "Slip ratio >= 1.25 (owner rule, V3)", "EXACT", ["mount_slip_min_ratio"], Mn["slip_ok"],
    pre * SA["slip_mu"] >= SA["mount_slip_min_ratio"] * Fl)
check(F, "Slip capacity per mount >= 1.25 x 10 g lateral load per mount", pre * SA["slip_mu"] >= 1.25 * Fl,
      note="slip %.1f kN vs %.1f kN: ratio %.2f; beyond slip the bolt goes into bearing/shear (capacity %.0f kN)"
           % (pre * SA["slip_mu"], Fl, pre * SA["slip_mu"] / Fl, Vcap))

# ==========================================================================
# 7. LIFTING EYES
# ==========================================================================
F = "Lifting"
Lf = ST["capsule"]["lifting"]
theta = math.acos(1 / SA["sling_ratio"])
leg = SA["lift_factor"] * (S["capsule"]["m_armour_total"] + m_stf + P["m_capsule_fitout"]) * g / 1000 / (
    SA["legs_effective"] * math.sin(theta))
axiom(F, "lift dynamic factor / effective legs", SA["lift_factor"], "- (2 legs effective)", "structural A")
add(F, "Sling angle acos(1/2) = 60 deg", "EXACT", ["sling_ratio"], Lf["sling_angle_deg"], math.degrees(theta), "deg")
add(F, "Per-eye load 1.5 W / (2 sin 60)", "MODEL", ["lift_factor", "legs_effective"], Lf["per_eye_kn"], leg, "kN")
add(F, "Per-eye load <= 1.0 t WLL eye", "EXACT", [], True, leg * 1000 / g <= Lf["eye_wll_selected_t"] * 1000,
    note="%.0f kg vs 1000 kg" % (leg * 1000 / g))
add(F, "Vehicle 4-point lift per point at 1.5, 60 deg", "MODEL", ["lift_points"],
    EL["transport"]["lift_load_per_point_kn"],
    m_gross * g * EA["lift_dyn_factor"] / EA["lift_points"] / math.sin(math.radians(EA["lift_sling_angle_deg"])) / 1000, "kN")

# ==========================================================================
# 8. STANDOFF CAGE
# ==========================================================================
F = "Standoff cage"
Cg = ST["cage"]
axiom(F, "PG-7 / PG-7VL caliber", SA["pg7_caliber_mm"], "mm (93 mm VL)", "structural A")
axiom(F, "cage bar pitch", P["cage_bar_pitch_mm"], "mm", "params")
gap = P["cage_bar_pitch_mm"] - SA["slat_t_mm"]
add(F, "Clear gap = pitch - slat thickness", "EXACT", ["pitch", "slat_t"], Cg["clear_gap_mm"], gap, "mm")
add(F, "Gap / PG-7 caliber < 1", "EXACT", [], Cg["gap_over_pg7"], gap / SA["pg7_caliber_mm"], "-")
add(F, "Gap < PG-7 caliber (85 mm) and < PG-7VL (93 mm)", "EXACT", [], True,
    gap < SA["pg7_caliber_mm"] and gap < SA["pg7vl_caliber_mm"],
    note="geometry only: says nothing about defeat probability")
sq, tt = SA["frame_sq_mm"], SA["frame_t_mm"]
I_shs = (sq ** 4 - (sq - 2 * tt) ** 4) / 12
Z_shs = I_shs / (sq / 2)
add(F, "SHS 40x40x3 second moment (sharp corners)", "EXACT", ["frame"], Cg["frame"]["I_mm4"], I_shs, "mm4")
roof_m = S["cage"]["envelope_m"][0] * S["cage"]["envelope_m"][1] * (P["cage_areal_kg_m2"] + P["net_areal_kg_m2"])
frame_kgm = (sq ** 2 - (sq - 2 * tt) ** 2) * 1e-6 * SA["al_density"]
w_lin = (roof_m / 2 / S["cage"]["envelope_m"][0] + frame_kgm) * g * (1 + SA["cage_g"])
add(F, "Line load on each top longitudinal at 1+2 g", "EXACT", ["cage_g"], Cg["load_per_longitudinal_n_per_m"], w_lin, "N/m")
for key, span in (("beam_with_posts", SA["post_pitch_m"]), ("beam_no_posts", S["cage"]["envelope_m"][0] / 2)):
    M = w_lin * span ** 2 / 8
    sig = M * 1e3 / Z_shs
    defl = 5 * w_lin * span ** 4 / (384 * SA["al_E_gpa"] * 1e9 * I_shs * 1e-12) * 1000
    add(F, "Frame %s: M = wL^2/8, sigma = M/Z" % key, "MODEL", ["Euler-Bernoulli SS beam"], Cg[key]["sigma_mpa"], sig, "MPa")
    add(F, "Frame %s: deflection 5wL^4/384EI" % key, "MODEL", ["Euler-Bernoulli"], Cg[key]["defl_mm"], defl, "mm")
    add(F, "Frame %s: HAZ utilisation < 1" % key, "MODEL", ["al6082_haz_yield_mpa"], Cg[key]["util_haz"],
        sig / SA["al6082_haz_yield_mpa"], "-")
pin_load = S["cage"]["mass_kg"] * g * (1 + SA["cage_g"]) / SA["n_qr_pins"]
pin_cap = 2 * SA["qr_pin_shear_allow_mpa"] * math.pi * SA["qr_pin_d_mm"] ** 2 / 4 / 1000
add(F, "QR pin load = cage weight x 3 / 12", "EXACT", ["n_qr_pins", "cage_g"], Cg["qr_pins"]["load_each_n"], pin_load, "N")
add(F, "QR pin double-shear capacity 2 tau pi d^2/4", "MODEL", ["qr_pin"], Cg["qr_pins"]["double_shear_cap_kn"], pin_cap, "kN")
add(F, "QR pin utilisation", "MODEL", [], Cg["qr_pins"]["util"], pin_load / 1000 / pin_cap, "-", tol=0.0005)

# ==========================================================================
# 9. MOBILITY
# ==========================================================================
F = "Mobility"
for k_, v_ in (("rolling coeff hard", P["rolling_coeff_hard"]), ("rolling coeff firm field", P["rolling_coeff_firm_field"]),
               ("rolling coeff mud (sizing case)", P["rolling_coeff_soft"])):
    axiom(F, k_, v_, "-", "params", note="safety-relevant: unmeasured until T-MOB-10")
axiom(F, "drivetrain efficiency battery->sprocket", eta, "-", "params.drivetrain_eff")
axiom(F, "track pitch", P["track_pitch_m"], "m", "params.track_pitch_m", crosscheck=SA["track_pitch_m"],
      note="cross-checked against structural A")
axiom(F, "track-soil friction mu", SA["track_mu"], "-", "structural A")
axiom(F, "Rowland MMP constant", 1.26, "-", "Rowland (1972), calc.py constant")
A_ct = 2 * P["track_contact_len_m"] * P["track_width_m"]
gp = mg_N / A_ct / 1000
add(F, "Nominal ground pressure W / (2 L b)", "EXACT", ["track_contact_len_m", "track_width_m"],
    S["performance"]["ground_pressure_kpa"], gp, "kPa")
axiom(F, "nominal ground pressure limit / margin (FM-SYS-011, V4b)", P["gp_max_kpa"], "kPa (margin >= %g %%)" % (100 * P["gp_margin_min"]),
      "params.gp_max_kpa / gp_margin_min")
add(F, "Ground pressure margin (15 - GP) / 15", "EXACT", [], S["performance"]["ground_pressure_margin_pct"],
    100 * (P["gp_max_kpa"] - gp) / P["gp_max_kpa"], "%")
add(F, "Ground pressure meets limit with >= 3 % margin", "EXACT", [], S["performance"]["ground_pressure_ok"],
    (P["gp_max_kpa"] - gp) / P["gp_max_kpa"] >= P["gp_margin_min"])
add(F, "Track length-to-centres ratio L/C", "EXACT", ["track_contact_len_m", "track_centres_m"], S["performance"]["length_to_centres"],
    P["track_contact_len_m"] / P["track_centres_m"], "-")


def mmp(W_kN, n, b, t, d):
    return 1.26 * W_kN / (2 * n * b * math.sqrt(t * d))


mmp_v = mmp(mg_N / 1000, P["road_wheels_per_side"], P["track_width_m"], P["track_pitch_m"], P["road_wheel_dia_m"])
add(F, "Rowland MMP 1.26 W / (2 n b sqrt(t d))", "MODEL", ["Rowland MMP"], S["performance"]["mmp_kpa"], mmp_v, "kPa")
add(F, "MMP band: < 150 kPa 'good for soft soils'", "MODEL", ["Rowland bands"],
    S["performance"]["mmp_band"].startswith("good"), mmp_v < 150)
dmmp_db_analytic = -mmp_v / P["track_width_m"]
dmmp_db_num = (mmp(mg_N / 1000, 5, P["track_width_m"] + 1e-4, P["track_pitch_m"], P["road_wheel_dia_m"])
               - mmp(mg_N / 1000, 5, P["track_width_m"] - 1e-4, P["track_pitch_m"], P["road_wheel_dia_m"])) / 2e-4
add(F, "Monotonicity: dMMP/db = -MMP/b < 0 (wider track lowers MMP)", "EXACT", ["Rowland MMP"], True,
    dmmp_db_analytic < 0 and abs(dmmp_db_num - dmmp_db_analytic) < 1e-6 * abs(dmmp_db_analytic) + 1e-6,
    note="dMMP/db = %.1f kPa/m analytic, %.1f numeric" % (dmmp_db_analytic, dmmp_db_num))
v_cr = P["cruise_speed_kmh"] / 3.6
Pc = {k: P[c] * mg_N * v_cr / eta / 1000 for k, c in (("hard", "rolling_coeff_hard"),
      ("firm", "rolling_coeff_firm_field"), ("soft", "rolling_coeff_soft"))}
add(F, "Cruise power hard c m g v / eta (DC)", "MODEL", ["rolling_coeff_hard"], S["performance"]["cruise_power_hard_kw"], Pc["hard"], "kW")
add(F, "Cruise power firm field (DC)", "MODEL", ["rolling_coeff_firm_field"], S["performance"]["cruise_power_firm_field_kw"], Pc["firm"], "kW")
add(F, "Cruise power mud (DC)", "MODEL", ["rolling_coeff_soft"], S["performance"]["cruise_power_soft_kw"], Pc["soft"], "kW")
add(F, "Rolling resistance mud c m g", "MODEL", [], ST["chassis"]["mobility"]["rolling_resistance_n"]["mud"],
    P["rolling_coeff_soft"] * mg_N, "N")
th = math.atan(P["max_grade"])
v_cp = P["creep_speed_kmh"] / 3.6
eta_fd = eta / P["motor_inverter_eff"]          # final drive + track, from the one efficiency chain
F_grade_exact = mg_N * (P["rolling_coeff_soft"] * math.cos(th) + math.sin(th))
add(F, "Final-drive efficiency = drivetrain_eff / motor_inverter_eff", "EXACT", ["drivetrain_eff", "motor_inverter_eff"],
    P["final_drive_eff"], eta_fd, "-", tol=1e-6)
add(F, "Grade force (exact incline) m g (c cos th + sin th), th = atan 0.35, calc.py", "EXACT", ["max_grade"],
    S["performance"]["grade_force_n"], F_grade_exact, "N")
add(F, "Grade force (exact incline), structural.py", "EXACT", ["max_grade"],
    ST["chassis"]["track"]["grade_tractive_total_n"], F_grade_exact, "N")
add(F, "Grade power DC = F v / eta", "MODEL", ["creep_speed_kmh"], S["performance"]["grade_power_kw"],
    F_grade_exact * v_cp / eta / 1000, "kW")
add(F, "Grade power at the shafts = F v / eta_fd", "MODEL", [], S["performance"]["grade_power_shaft_kw"],
    F_grade_exact * v_cp / eta_fd / 1000, "kW")
add(F, "Grade shaft power within 2 x 20 kW shaft peak", "EXACT", [], S["performance"]["grade_ok"],
    F_grade_exact * v_cp / eta_fd / 1000 <= 2 * P["motor_peak_kw_each"])
F_trac = SA["track_mu"] * m_gross / 2 * g
add(F, "Traction limit per track mu m g / 2", "MODEL", ["track_mu"], ST["chassis"]["track"]["per_track_traction_limit_n"], F_trac, "N")
add(F, "Grade force <= traction of both tracks", "EXACT", [], True, F_grade_exact <= 2 * F_trac,
    note="%.0f N vs %.0f N" % (F_grade_exact, 2 * F_trac))
F_mot = P["motor_peak_kw_each"] * 1000 * eta_fd / v_cp
add(F, "Motor force at creep P_shaft eta_fd / v", "MODEL", [], ST["chassis"]["track"]["per_track_motor_limit_creep_n"],
    F_mot, "N")
add(F, "Track pretension 0.5 x min(traction, motor)", "MODEL", ["track_pretension_frac"], ST["chassis"]["track"]["pretension_n"],
    SA["track_pretension_frac"] * min(F_trac, F_mot), "N")
add(F, "Mud drawbar margin 2 F_track - c m g", "EXACT", [], ST["chassis"]["mobility"]["mud_drawbar_margin_n"],
    2 * min(F_trac, F_mot) - P["rolling_coeff_soft"] * mg_N, "N")
add(F, "Mud speed at motor continuous rating (20 kW shaft / 0.92 DC) / P_mud x 15", "MODEL", ["motor_cont_kw_each"],
    S["performance"]["mud_speed_at_motor_cont_kmh"],
    min(P["cruise_speed_kmh"], 2 * P["motor_cont_kw_each"] / P["motor_inverter_eff"] / Pc["soft"] * P["cruise_speed_kmh"]), "km/h")
# V4: genset-on hotel = battery hotel (from its parts) + cooling kit x fitted
Ph_gen = (P["hotel_base_w"] + P["threat_warning_w"] + P["gimbal_w_each"] * P["n_masts"] + P["hotel_reserve_w"]
          + P["cooling_kit_w"] * P["cooling_kit_fitted"])
gen_net = P["gen_kw"] * P["rectifier_eff"] - Ph_gen / P["dcdc_eff"] / 1000
add(F, "Genset net to traction = %g x %g - (hotel + cooling kit) / %g" % (P["gen_kw"], P["rectifier_eff"], P["dcdc_eff"]),
    "EXACT", ["rectifier_eff", "dcdc_eff", "cooling_kit_w"], S["performance"]["genset_net_to_traction_kw"], gen_net, "kW")
add(F, "Mud speed on genset alone (net of rectifier and hotel) / P_mud x 15", "MODEL", ["gen_kw"],
    S["performance"]["mud_speed_genset_only_kmh"], min(P["cruise_speed_kmh"], gen_net / Pc["soft"] * P["cruise_speed_kmh"]), "km/h")
bay_bottom = P["ground_clearance_m"] + PAN - 0.12
add(F, "Battery bay wetted at 600 mm fording (bay bottom 0.58 m)", "EXACT", ["fording_m", "BAY_H 0.12"],
    ST["chassis"]["mobility"]["fording_battery_bay_wetted"], SA["fording_m"] > bay_bottom,
    note="safety-relevant: bay must be sealed (mud kit)")

# ==========================================================================
# 9b. MASS DISTRIBUTION (V4b): longitudinal CG, static road-wheel loads, pitch, local ground pressure
#     Independent: BOM rows from bom.csv mapped to positions by item name; wheel loads from force and moment
#     equilibrium of a rigid hull on equal-rate springs (2 x 2 solve, no closed-form formula reused).
# ==========================================================================
F = "Mass distribution"
MDS = S["mass_distribution"]
XP = P["cg_x_m"]
axiom(F, "x positions per BOM line (+ forward, origin capsule centre)", XP["genset"], "m genset (fuel %g, winch %g, cooling %g, "
      "gate %g, net cover %g, electronics %g, rear bay %g)" % (XP["fuel"], XP["winch"], XP["cooling_kit"], XP["cage_gate"],
                                                            XP["front_net_cover"], XP["electronics"], XP["battery_rear_bay"]),
      "params.cg_x_m (V4b owner decision)")
axiom(F, "battery cells per bay (under-floor L, R, rear)", P["batt_cells_bays"][2], "cells in the rear bay (%d + %d under floor)"
      % tuple(P["batt_cells_bays"][:2]), "params.batt_cells_bays", crosscheck=P["batt_cells_series"] - sum(P["batt_cells_bays"][:2]))
axiom(F, "drive sprockets at the rear (ASSUMED), offset beyond the contact length", P["drive_sprocket_offset_m"], "m",
      "params.drive_sprocket_offset_m / drive_sprockets_at")
axiom(F, "lateral CG on the vehicle centreline", True, "", "ASSUMED (no lateral asymmetry modelled)")
_x_mot = P["drive_sprockets_at"] * (P["track_contact_len_m"] / 2 + P["drive_sprocket_offset_m"])
add(F, "Motor x = -(L/2 + %.3f m) = sprocket x, both motors at the rear-drive sprockets" % P["drive_sprocket_offset_m"], "EXACT", ["track_contact_len_m"], MDS["motors_x_m"], _x_mot, "m")
_MAP = [("Chassis", "chassis"), ("Drive", "motors"), ("Battery", "battery"), ("Rear battery bay box", "bay_box"),
        ("Generator", "genset"), ("Genset adapter bars", "genset_adapter_bars"), ("Fuel", "fuel"), ("Winch cradle", "winch_cradle"), ("Winch", "winch"), ("Mud kit", "mud_kit"), ("Capsule armour", "capsule_armour"),
        ("Capsule stiffeners", "stiffeners"), ("Capsule fit-out", "fitout"), ("Cooling kit", "cooling_kit"),
        ("Standoff cage", "cage"), ("Cage rear loading gate", "cage_gate"), ("Rear bay standoff hood", "bay_hood"), ("Front-module FPV net cover", "front_net_cover"), ("Front-module genset guard and deck", "front_module_guard"),
        ("Electronics", "electronics"), ("Threat warning", "threat_warning"), ("Overwatch mast kit", "mast_kit"),
        ("Payload", "payload"), ("Margin", "margin")]
_mom, _mass, _unmapped = 0.0, 0.0, []
_frear = P["batt_cells_bays"][2] / sum(P["batt_cells_bays"])
for r in bom_lines:
    key = next((k for pre, k in _MAP if r[0].startswith(pre)), None)
    m_r = float(r[1])
    if key is None:
        _unmapped.append(r[0])
        continue
    if key == "battery":
        _mom += m_r * (1 - _frear) * XP["battery_under_floor"] + m_r * _frear * XP["battery_rear_bay"]
    else:
        _mom += m_r * (_x_mot if key == "motors" else XP[key])
    _mass += m_r
add(F, "Every BOM line has an x position", "EXACT", ["bom.csv", "cg_x_m"], True, not _unmapped,
    note="unmapped: %s" % (_unmapped or "none"))
add(F, "Distributed mass = BOM gross", "EXACT", [], MDS["mass_kg"], _mass, "kg", tol=0.06)
_xcg = _mom / _mass
add(F, "Longitudinal CG x_cg = sum(m x) / sum(m)", "EXACT", ["bom.csv", "cg_x_m"], MDS["x_cg_m"], _xcg, "m",
    note="%.1f kg.m over %.0f kg; battery split %d/%d cells" % (_mom, _mass, sum(P["batt_cells_bays"][:2]), P["batt_cells_bays"][2]))
add(F, "CG moment sum(m x)", "EXACT", [], MDS["moment_kgm"], _mom, "kg.m")
_n = P["road_wheels_per_side"]
_Lt = P["track_contact_len_m"]
_xw = [_Lt / 2 - i * _Lt / (_n - 1) for i in range(_n)]        # CAD stations: first/last at the contact ends
add(F, "Front wheel station = L/2 (CAD: wheels from -L/2 to +L/2 at L/(n-1))", "EXACT", [], MDS["wheel_stations_m"][0], _xw[0], "m")
add(F, "Road-wheel pitch L/(n-1)", "EXACT", [], MDS["wheel_pitch_m"], _Lt / (_n - 1), "m")
add(F, "sum x_i^2 over the stations", "EXACT", [], MDS["sum_x2_m2"], sum(x * x for x in _xw), "m2")
_Ws = _mass * g / 2
_kw = P["susp_wheel_rate_n_per_mm"] * 1000              # V5 SUSPENSION REDESIGN: published wheel rate kept (fixed parameter)
# rigid hull: delta_i = a + b x_i, F_i = k delta_i; sum F = W_side, sum F x = W_side x_cg  ->  solve for (a, b)
_s0, _s1, _s2 = _n, sum(_xw), sum(x * x for x in _xw)
_det = _s0 * _s2 - _s1 * _s1
_a = (_Ws / _kw * _s2 - _Ws * _xcg / _kw * _s1) / _det
_b = (_s0 * _Ws * _xcg / _kw - _s1 * _Ws / _kw) / _det
_Fw = [_kw * (_a + _b * x) for x in _xw]
add(F, "Side weight W/2 (lateral CG on centreline)", "EXACT", [], MDS["side_weight_n"], _Ws, "N")
for i, (pub, rec) in enumerate(zip(MDS["wheel_loads_n"], _Fw)):
    add(F, "Static wheel load, station %d (x = %+.4f m), rigid-hull equilibrium" % (i + 1, _xw[i]), "MODEL",
        ["rigid hull, equal-rate springs"], pub, rec, "N")
add(F, "Front wheel load", "MODEL", [], MDS["front_wheel_load_n"], _Fw[0], "N")
add(F, "Rear wheel load", "MODEL", [], MDS["rear_wheel_load_n"], _Fw[-1], "N")
add(F, "Mean wheel load W_side / n", "EXACT", [], MDS["mean_wheel_load_n"], _Ws / _n, "N")
add(F, "Peak (max) wheel load", "MODEL", [], MDS["max_wheel_load_n"], max(_Fw), "N")
add(F, "Peak wheel load in kg", "MODEL", [], MDS["max_wheel_load_kg"], max(_Fw) / g, "kg")
add(F, "Peak wheel station", "EXACT", [], MDS["max_wheel_station"], _Fw.index(max(_Fw)) + 1, "-", tol=0.0)
add(F, "Minimum wheel load", "MODEL", [], MDS["min_wheel_load_n"], min(_Fw), "N")
add(F, "Minimum wheel load in kg", "MODEL", [], MDS["min_wheel_load_kg"], min(_Fw) / g, "kg")
add(F, "Peak / mean wheel load", "MODEL", [], MDS["max_over_mean"], max(_Fw) / (_Ws / _n), "-")
add(F, "Equilibrium: sum of wheel loads = W_side and sum F x = W_side x_cg", "EXACT", [], True,
    abs(sum(_Fw) - _Ws) < 1e-6 * _Ws and abs(sum(f * x for f, x in zip(_Fw, _xw)) - _Ws * _xcg) < 1e-6 * _Ws)
add(F, "No lift-off: every wheel load > 0", "MODEL", [], MDS["no_lift_off"], min(_Fw) > 0)
check(F, "No road-wheel lift-off: every static wheel load > 0", min(_Fw) > 0,
      note="min %.0f N (%.1f kg) at station %d" % (min(_Fw), min(_Fw) / g, _Fw.index(min(_Fw)) + 1))
add(F, "Wheel rate used for the deflections = the fixed published rate", "EXACT", [], MDS["wheel_rate_n_per_mm"], _kw / 1000, "N/mm")
add(F, "Static deflection, front wheel F / k", "MODEL", [], MDS["static_deflections_mm"][0], _Fw[0] / _kw * 1000, "mm")
add(F, "Static deflection, rear wheel F / k", "MODEL", [], MDS["static_deflections_mm"][-1], _Fw[-1] / _kw * 1000, "mm")
add(F, "Static pitch = atan(slope of the deflection line), + nose down", "MODEL", ["rigid hull"], MDS["static_pitch_deg"],
    math.degrees(math.atan(_b)), "deg")
_trib = _Lt / _n
add(F, "Contact length per wheel L/n (mean local pressure = nominal GP)", "EXACT", [], MDS["contact_length_per_wheel_m"], _trib, "m")
add(F, "Peak local ground pressure F_max / (L/n x b) (APPROXIMATION; MMP on the mean load)", "MODEL", ["per-wheel strip"],
    MDS["peak_local_ground_pressure_kpa"], max(_Fw) / (_trib * P["track_width_m"]) / 1000, "kPa",
    note="nominal %.2f kPa; the 15 kPa FM-SYS-011 limit applies to the nominal (mean) pressure, not to this local peak" % gp)
add(F, "Minimum local ground pressure F_min / (L/n x b)", "MODEL", [], MDS["min_local_ground_pressure_kpa"],
    min(_Fw) / (_trib * P["track_width_m"]) / 1000, "kPa")
add(F, "Mean of local pressures = nominal ground pressure", "EXACT", [], True,
    abs(sum(_Fw) / _n / (_trib * P["track_width_m"]) / 1000 - gp * _mass / m_gross) < 1e-6)
F_wmax = max(_Fw)

# ==========================================================================
# 10. SUSPENSION (RE-BASELINE, owner decision 1, design B family): trailing arm + coil-over from a lug on the arm to an upper
#     bracket on the frame beam, per road-wheel station inside the track loop. Independent re-derivation of the rules, travel,
#     track loop, pivot height, kinematics, spring, internal bump stop, arm, pivot, bearings and masses from the published inputs
#     (params, structural suspension.rules / geometry); nothing from structural.py or suspension_rules.py is imported. The 2D
#     clearance model (band polygon, part shapes, 13 travel states, neighbours) is NOT re-implemented here: its published minima are
#     checked against the rules as design-rule checks (stated in their notes).
# ==========================================================================
F = "Suspension"
SP = S["suspension"]
SU_ = ST["chassis"]["suspension"]
SR = SU_["rules"]
LCR = SR["plane_layout"]
_CLs = SU_["clearances"]
check(F, "Fixed-to-fixed: every pair of non-joined fixed parts >= 10 mm (ASSUMED assembly / weld-access rule, side view, every station and "
         "the frame; published 2D minimum, not re-implemented here)", _CLs["fixed_min_mm"] >= _CLs["rule_fixed_mm"] - 1e-6,
      note="min %.1f mm (%s)" % (_CLs["fixed_min_mm"], _CLs["fixed_tag"]))
add(F, "Fixed-to-fixed rule value = 10 mm", "EXACT", [], _CLs["rule_fixed_mm"], 10.0, "mm", tol=1e-9)
_EP = SU_["eye_pins_bearings"]
add(F, "Eye gap worst case = nominal 5 mm - (plate position 2.0 + bought-in eye width 0.5 + axial float 0.5)", "EXACT", [],
    _EP["eye_gap_worst_case_mm"], _EP["eye_gap_mm"] - sum(_EP["eye_gap_tolerances_mm"].values()), "mm", tol=0.006)
check(F, "Eye gaps: nominal >= 5 mm and worst-case tolerance stack > 0 (no eye-to-plate contact)",
      _EP["eye_gap_mm"] >= 5.0 - 1e-9 and _EP["eye_gap_worst_case_mm"] > 0.0,
      note="nominal %.1f mm, worst case %.2f mm, RSS %.2f mm" % (_EP["eye_gap_mm"], _EP["eye_gap_worst_case_mm"], _EP["eye_gap_rss_mm"]))
check(F, "Eye pins at the bearing bore (lower and upper): EN 1993-1-8 Table 3.10 bending / shear / bearing <= 0.8 (published)", bool(_EP["pin_ok"]),
      note="lower %s, upper %s" % (_EP["pin_at_bore_lower"], _EP["pin_at_bore_upper"]))
_IR = SU_["idler_rule"]
add(F, "Idler x = sprocket x + idler offset", "EXACT", [], _IR["idler_x_m"], _IR["sprocket_x_m"] + _IR["idler_dx_m"], "m", tol=1e-9)
check(F, "Idler offset rule: station-1 fixed parts >= 10 mm from the idler boss ring and stub axle at the published offset (the smallest "
         "clearing 5 mm step is reported and is <= the offset)", _IR["clear_at_dx_mm"] >= _IR["rule_mm"] - 1e-6
      and _IR["smallest_clearing_step_m"] <= _IR["idler_dx_m"] + 1e-9,
      note="offset %.3f m, clearance %.1f mm (%s), smallest clearing step %.3f m" % (_IR["idler_dx_m"], _IR["clear_at_dx_mm"], _IR["tag_at_dx"],
                                                                                      _IR["smallest_clearing_step_m"]))
check(F, "3 g state: no contact of moving or fixed parts with the band (information values, not the 35 mm rule)",
      _CLs["band_min_3g_mm"] > 0 and _CLs["band_min_3g_fixed_mm"] > 0 and not _CLs["band_3g_contact"],
      note="moving %.1f mm (%s), fixed %.1f mm (%s)" % (_CLs["band_min_3g_mm"], _CLs["band_tag_3g"], _CLs["band_min_3g_fixed_mm"], _CLs["band_tag_3g_fixed"]))
_srch = SU_["selection"]["search"]
check(F, "Station selection: lightest passing key of the recorded search at the converged loads (selection.search, not re-run here)",
      [SU_["selection"][k_] for k_ in ("arm_L_m", "mount_f", "lug_e_m", "alpha_deg")] == [SU_["geometry"][k_] for k_ in ("arm_length_m", "mount_fraction", "lug_height_m", "alpha_rebound_deg")],
      note=_srch.get("converged_reselection", ""))
GM = SU_["geometry"]
nw = 2 * P["road_wheels_per_side"]
k_w = P["susp_wheel_rate_n_per_mm"] * 1000
_Fm, _Fb = MDS["mean_wheel_load_n"], MDS["max_wheel_load_n"]
_Fv = S["variants"][P["variant_name"]]["max_wheel_load_n"]
axiom(F, "suspension rules: bump / travel / band clearance / moving clearance / arm angle", SR["bump_m"],
      "m bump (travel %g m; >= %g mm to the band, >= %g mm between moving parts, |arm angle| <= %g deg)"
      % (P["susp_travel_m"], SR["clear_band_m"] * 1000, SR["clear_move_m"] * 1000, SR["angle_max_deg"]), "owner / suspension study rules")
axiom(F, "spring 54SiCr6: Rm (APPROXIMATE) / 0.65 Rm rule / 0.95 design fraction", SR["spring_Rm_mpa"], "MPa (x %g, x %g)"
      % (SR["tau_allow_frac_Rm"], SR["tau_design_frac"]), "owner (V5 MASS RECOVERY / MARGINS)")
axiom(F, "spring G / E / density; index range; solid margin; S_a factor; buckling nu; dead coils; +2 mm", SR["spring_G_mpa"],
      "MPa (E %g, %g kg/m3, w %g..%g, margin %g, S_a x %g, nu %g, n_t = n + %g, + %g mm)" % (SR["spring_E_mpa"], SR["spring_rho"],
      SR["w_min"], SR["w_max"], SR["solid_margin"], SR["Sa_dynamic_factor"], SR["buckling_nu"], SR["n_dead"], SR["solid_extra_mm"]), "EN 13906-1 / study")
axiom(F, "coil-over class (ASSUMED): stroke / eye-to-eye / dead length / seats / damper body OD / damper mass", SR["stroke_max_m"],
      "m (<= %g m, dead %g m, seats %g m, body OD %g mm, %g kg)" % (SR["l_ext_max_m"], SR["dead_len_m"], SR["seat_allow_m"],
                                                                   SR["damper_body_od_mm"], SR["damper_kg"]), "suspension rules (ASSUMED)")
axiom(F, "lateral stack (track-local y): beam / arm plane / coil-over plane / wheel", SR["edge_mm"], "mm edge (beam %g, arm plane %g, "
      "coil-over plane %g..%g, wheel %g..%g mm)" % (SR["beam_b_mm"], SR["y_arm_mm"], LCR["y_plane_lo_mm"], LCR["y_plane_hi_mm"],
                                                    SU_["lateral"]["wheel_y_mm"][0], SU_["lateral"]["wheel_y_mm"][1]), "suspension rules (ASSUMED)")
axiom(F, "wheel-rate linearity band (tangent / published)", SR["rate_band"][0], "to %g" % SR["rate_band"][1], "suspension rules")
add(F, "Rule values are the owner's / study's: 0.15 m bump, 35 / 15 mm, 35 deg, 1700 MPa x 0.65 x 0.95, rate 0.80..1.50", "EXACT", [], True,
    (SR["bump_m"], SR["clear_band_m"], SR["clear_move_m"], SR["angle_max_deg"], SR["spring_Rm_mpa"], SR["tau_allow_frac_Rm"],
     SR["tau_design_frac"], tuple(SR["rate_band"])) == (0.15, 0.035, 0.015, 35.0, 1700.0, 0.65, 0.95, (0.8, 1.5)))
# wheel rate rule and travel
_kreq = math.ceil(round(max(_Fb, _Fv) / ((P["susp_travel_m"] - P["susp_bump_m"]) * 1000) * 100, 6)) / 100
add(F, "Wheel rate = max(baseline, variant) peak static wheel / 0.10 m, rounded up to 0.01 N/mm (RE-BASELINE travel rule)", "EXACT",
    ["wheel loads"], P["susp_wheel_rate_n_per_mm"], _kreq, "N/mm", tol=1e-9, note="peak %.1f N" % max(_Fb, _Fv))
add(F, "Wheel rate published in the suspension block = the parameter", "EXACT", [], SU_["wheel_rate_n_per_mm"], P["susp_wheel_rate_n_per_mm"], "N/mm", tol=1e-9)
add(F, "Load per wheel m / 10", "EXACT", [], SP["load_per_wheel_kg"], m_gross / nw, "kg")
f_b = math.sqrt(k_w * nw / m_gross) / (2 * math.pi)
add(F, "Hull bounce f = sqrt(k_w x 10 / m) / 2 pi", "MODEL", ["single-DOF"], SP["hull_bounce_hz"], f_b, "Hz")
add(F, "Mean static deflection = (m g / 10) / k_w", "EXACT", [], SP["mean_static_deflection_m"], m_gross * g / nw / k_w, "m")
TV = SU_["travel"]
_sT_ = max(_Fb, _Fv) / k_w + SR["bump_m"]
add(F, "Design travel = peak static deflection + 0.15 m", "EXACT", [], TV["total_design_m"], _sT_, "m")
add(F, "Design travel <= 0.25 m (travel rule)", "EXACT", [], True, _sT_ <= P["susp_travel_m"] + 1e-9, note="%.4f m" % _sT_)
TL_ = SU_["track_loop"]
_re = P["road_wheel_dia_m"] / 2
_rw = _re - P["track_band_t_m"]
_zf = _re - _Fm / k_w
_zs = _zf + _sT_
_z3 = _zs + SR["bs_extra_wheel_m"]
_zsb = _zf + _Fb / k_w
_zsv = _zf + _Fv / k_w
add(F, "Wheel centre at full rebound (free) = r_env - F_mean / k_w", "EXACT", [], TL_["z_free_wheel_m"], _zf, "m")
add(F, "Wheel centre at the bump stop = free + design travel", "EXACT", [], TL_["z_bump_stop_wheel_m"], _zs, "m")
add(F, "Bump-stop parameter for the beam geometry = the bump stop height", "EXACT", [], P["susp_z_stop_m"], _zs, "m", tol=6e-5)
add(F, "3 g state = bump stop + 15 mm wheel travel into the bumper", "EXACT", [], TL_["z_3g_wheel_m"], _z3, "m")
_top = lambda rs: 2 * _re + rs - P["track_band_t_m"]
_cw = SR["clear_band_m"]
_rs_req = SR["raise_from_m"] + SR["raise_step_m"] * math.ceil(round((_zs + _rw + _cw - _top(SR["raise_from_m"])) / SR["raise_step_m"], 9))
add(F, "Wheel-rule raise = smallest 10 mm step from 0.060 m with the wheel top >= 35 mm under the top run at the bump stop", "EXACT",
    ["track loop"], TL_["sprocket_raise_wheel_rule_m"], round(_rs_req, 3), "m", tol=1e-9)
add(F, "Published raise >= the wheel rule, on its 10 mm steps (rule: the smallest step with a compliant station; CAD FINDINGS CLOSED: the "
       "station search, structural selection.search, not re-run here)", "EXACT", [], True,
    P["sprocket_raise_m"] >= _rs_req - 1e-9 and abs(round((P["sprocket_raise_m"] - _rs_req) / 0.01) * 0.01 - (P["sprocket_raise_m"] - _rs_req)) < 1e-9)
add(F, "Wheel top to top-run inner face at the bump stop", "EXACT", [], TL_["wheel_top_to_top_run_at_stop_mm"], (_top(P["sprocket_raise_m"]) - _zs - _rw) * 1000, "mm")
_gap_cage = P["ground_clearance_m"] + P["floor_pan_m"] - _top(P["sprocket_raise_m"]) - P["track_band_t_m"] - P["track_guard_t_m"]
add(F, "Top run (with the 2 mm mud guard) to the cage bottom frame", "EXACT", [], TL_["top_run_outer_to_cage_bottom_mm"], _gap_cage * 1000, "mm")
check(F, "Track loop: wheel >= 35 mm under the top run at the bump stop; top run outer (with guard) >= 30 mm under the cage bottom frame",
      (_top(P["sprocket_raise_m"]) - _zs - _rw) >= _cw - 1e-9 and _gap_cage >= 0.030,
      note="raise %.3f m; %.1f mm; %.1f mm" % (P["sprocket_raise_m"], (_top(P["sprocket_raise_m"]) - _zs - _rw) * 1000, _gap_cage * 1000))
# beam underside, pivot height (station-1 ramp rule), beam depth
BM = SU_["beam"]
_c5 = lambda v: math.ceil(round(v * 200, 6)) / 200
_band = _zs - _rw
_zbb = _c5(_band + _cw)
add(F, "Beam underside = band under the wheel at the bump stop + 35 mm, rounded up to 5 mm", "EXACT", [], BM["z_bottom_m"], _zbb, "m", tol=1e-9)
add(F, "Beam underside parameter (chassis beam geometry) = the sized value", "EXACT", [], P["susp_beam_bot_z_m"], _zbb, "m", tol=1e-9)
_La = GM["arm_length_m"]
_xs1 = MDS["wheel_stations_m"][0]
_xid = P["idler_x_abs_m"]               # CAD FINDINGS CLOSED: the front ramp ends at the idler
_zid = _re + P["sprocket_raise_m"]


def _th(L, zp, zc):
    s_ = (zp - zc) / L
    return None if abs(s_) >= 1 else math.asin(s_)


def _pivot_rule(L):
    zp = round(_zbb + SR["pivot_edge_m"], 4)
    for _ in range(40):
        t_ = [_th(L, zp, z) for z in (_zf, _zs, _z3)]
        if None in t_ or max(abs(math.degrees(x)) for x in t_[:2]) > SR["angle_max_deg"] + 1e-9:
            return None
        xp1 = _xs1 + L * math.cos(_th(L, zp, _re))
        c1x = xp1 - L * math.cos(_th(L, zp, _zs))
        sl = (_zid - _zs) / (_xid - c1x)
        ramp = _zs + sl * (xp1 + SR["clevis_plate_mm"][0] / 2000 - c1x) - _rw * math.sqrt(1 + sl * sl)
        if zp - SR["pivot_edge_m"] >= ramp + _cw - 1e-9:
            return zp
        zp = round(zp + SR["pivot_z_step_m"], 4)
    return None


_zp0 = _pivot_rule(_La)
add(F, "Pivot height (ramp rule): lowest 5 mm step >= beam underside + edge with the station-1 clevis >= 35 mm above the front ramp band "
       "at the bump stop and |arm angle| <= 35 deg", "EXACT", ["ramp tangent"], GM["pivot_z_ramp_rule_m"], _zp0, "m", tol=1e-9)
_zp = round(_zp0 + GM["pivot_dz_m"], 4)
add(F, "Published pivot height = ramp-rule height + the selected step", "EXACT", [], GM["pivot_z_m"], _zp, "m", tol=1e-9)
add(F, "Pivot parameter (chassis beam geometry) = the sized pivot height", "EXACT", [], P["susp_pivot_z_m"], _zp, "m", tol=1e-9)
_hb = next(h for h in SR["beam_h_cat_mm"] if _zp + SR["pivot_edge_m"] <= _zbb + h / 1000 + 1e-9)
add(F, "Frame beam depth = smallest catalogue RHS 80 x h x 5 containing the pivot edge distance", "EXACT", [], BM["h_mm"], _hb, "mm", tol=0.0)
# kinematics (independent closed form): M = a u + e n, U = M(rebound) + l_reb (sin alpha, cos alpha), l = |U - M|
_e, _al, _aa = GM["lug_height_m"], GM["alpha_rebound_deg"], GM["mount_fraction"] * _La
_xu = None


def _M(zc, _La=_La, _zp=_zp, _aa=_aa, _e=_e):
    t_ = _th(_La, _zp, zc)
    u_, n_ = (-math.cos(t_), -math.sin(t_)), (-math.sin(t_), math.cos(t_))
    return (_aa * u_[0] + _e * n_[0], _aa * u_[1] + _e * n_[1]), t_


_lr_pub = GM["coilover_len_rebound_m"]
_M0 = _M(_zf)[0]
_U = (_M0[0] + _lr_pub * math.sin(math.radians(_al)), _M0[1] + _lr_pub * math.cos(math.radians(_al)))


def _kin(L, a, xu, zc, _U=_U, _M=_M):
    """(coil-over length, motion ratio -dl/dz, arm angle rad) at wheel height zc for the published B geometry (args kept for the
    variant block's call signature; the geometry is bound at definition so later sections cannot change it)."""
    (mx, mz), t_ = _M(zc)
    l_ = math.hypot(_U[0] - mx, _U[1] - mz)
    h = 1e-6
    lp = math.hypot(_U[0] - _M(zc + h)[0][0], _U[1] - _M(zc + h)[0][1])
    lm = math.hypot(_U[0] - _M(zc - h)[0][0], _U[1] - _M(zc - h)[0][1])
    return l_, -(lp - lm) / (2 * h), t_


add(F, "Upper eye relative to the pivot = lower eye at rebound + l_reb (sin alpha, cos alpha)", "EXACT", [], GM["upper_eye_rel_pivot_m"][0], _U[0], "m")
add(F, "Upper eye height relative to the pivot", "EXACT", [], GM["upper_eye_rel_pivot_m"][1], _U[1], "m")
_lr, _mr0, _thr = _kin(0, 0, 0, _zf)
_ls, _mrs, _ths = _kin(0, 0, 0, _zs)
_l3 = _kin(0, 0, 0, _z3)[0]
_MR = _kin(0, 0, 0, _zsb)[1]
add(F, "Coil-over length at the bump stop |U - M(z_stop)|", "EXACT", [], GM["coilover_len_bump_stop_m"], _ls, "m")
add(F, "Coil-over length at the 3 g state", "EXACT", [], GM["coilover_len_3g_m"], _l3, "m")
add(F, "Spring travel rebound -> bump stop", "EXACT", [], GM["coilover_stroke_used_m"], _lr - _ls, "m")
add(F, "Motion ratio -dl/dz at the baseline peak-wheel static position", "EXACT", [], GM["motion_ratio_static"], _MR, "-")
add(F, "Arm angle at full rebound asin((z_p - z) / L)", "EXACT", [], GM["arm_angle_rebound_deg"], math.degrees(_thr), "deg")
add(F, "Arm angle at the bump stop", "EXACT", [], GM["arm_angle_bump_stop_deg"], math.degrees(_ths), "deg")
_angs = [math.degrees(_kin(0, 0, 0, _zf + i * _sT_ / 200)[2]) for i in range(201)]
check(F, "Arm angle <= 35 deg either side of horizontal over the travel", max(abs(x) for x in _angs) <= SR["angle_max_deg"] + 1e-9,
      note="%.2f .. %.2f deg, arm %.2f m" % (min(_angs), max(_angs), _La))
check(F, "Coil-over class: stroke to the bump stop <= 150 mm, to 3 g <= 150 mm, eye-to-eye <= 500 mm, l_reb >= 2 stroke + 80 mm dead length",
      _lr - _ls <= SR["stroke_max_m"] + 1e-9 and _lr - _l3 <= SR["stroke_max_m"] + 1e-9 and _lr <= SR["l_ext_max_m"] + 1e-9
      and _lr >= 2 * (_lr - _ls) + SR["dead_len_m"] - 1e-9, note="stroke %.1f / %.1f mm, l_reb %.1f mm" % ((_lr - _ls) * 1000, (_lr - _l3) * 1000, _lr * 1000))
# spring
SPJ = SU_["spring"]
_ks = k_w / _MR ** 2 / 1000
add(F, "Spring rate required k_s = k_wheel / MR^2", "EXACT", [], SPJ["rate_required_n_per_mm"], _ks, "N/mm")
_sd_, _sD_, _sn_ = SPJ["d_mm"], SPJ["D_mm"], SPJ["n_active"]
_kact = SR["spring_G_mpa"] * _sd_ ** 4 / (8 * _sD_ ** 3 * _sn_)
add(F, "Spring rate G d^4 / (8 D^3 n), EN 13906-1", "MODEL", ["EN 13906-1"], SPJ["rate_n_per_mm"], _kact, "N/mm")
add(F, "Spring rate within 0.5 % of the required rate (n to 0.01 coil)", "EXACT", [], True, abs(_kact / _ks - 1) <= 0.005)
_Fs = _ks * (_lr - _ls) * 1000
add(F, "Spring force at the bump stop k_s x travel (zero preload)", "EXACT", [], SPJ["force_bump_stop_n"], _Fs, "N")
_sw_ = _sD_ / _sd_
_kW = (_sw_ + 0.5) / (_sw_ - 0.75)
add(F, "Wahl factor (w + 0.5) / (w - 0.75)", "EXACT", [], SPJ["wahl_k"], _kW, "-")
_tk = _kW * 8 * _Fs * _sD_ / (math.pi * _sd_ ** 3)
add(F, "Wahl-corrected shear at the bump stop", "MODEL", ["EN 13906-1"], SPJ["tau_k_bump_stop_mpa"], _tk, "MPa")
_tlim_s = SR["tau_allow_frac_Rm"] * SR["spring_Rm_mpa"]
_tdes = SR["tau_design_frac"] * _tlim_s
add(F, "Spring design limit = 0.95 x 0.65 x 1700 MPa", "EXACT", [], SPJ["tau_design_limit_mpa"], _tdes, "MPa")
check(F, "Spring Wahl shear at the bump stop <= 0.95 x 0.65 Rm (design limit)", _tk <= _tdes + 1e-6, note="%.1f vs %.2f MPa (%.4f)" % (_tk, _tdes, _tk / _tdes))
_nt = _sn_ + SR["n_dead"]
_Lcs = _nt * _sd_
_Sa = SR["Sa_dynamic_factor"] * _sn_ * (0.0015 * _sD_ * _sD_ / _sd_ + 0.1 * _sd_)
_L0 = max((1 + SR["solid_margin"]) * _Lcs, _Lcs + _Sa) + SR["solid_extra_mm"] + (_lr - _ls) * 1000
add(F, "Solid length L_c = (n + 2) d", "EXACT", [], SPJ["L_c_mm"], _Lcs, "mm")
add(F, "Free length L0 = max(1.10 L_c, L_c + S_a) + 2 mm + travel", "EXACT", [], SPJ["L0_mm"], _L0, "mm")
add(F, "Zero preload at full rebound: eye-to-eye at rebound = L0 + seat allowance (bisection root)", "EXACT", [], _lr, _L0 / 1000 + SR["seat_allow_m"],
    "m", tol=3e-5)
_Fs3 = _ks * (_lr - _l3) * 1000
_tk3 = _kW * 8 * _Fs3 * _sD_ / (math.pi * _sd_ ** 3)
add(F, "Spring shear at the 3 g state", "MODEL", [], SPJ["tau_k_3g_mpa"], _tk3, "MPa")
check(F, "Spring at 3 g: shear <= 0.65 Rm (rule) and length > solid length", _tk3 <= _tlim_s + 1e-6 and _L0 - (_lr - _l3) * 1000 > _Lcs,
      note="%.1f vs %.0f MPa; %.1f vs L_c %.1f mm" % (_tk3, _tlim_s, _L0 - (_lr - _l3) * 1000, _Lcs))
_rg = SR["spring_G_mpa"] / SR["spring_E_mpa"]
_arg = 1 - (1 - _rg) / (0.5 + _rg) * (math.pi * _sD_ / (SR["buckling_nu"] * _L0)) ** 2
_sK = None if _arg < 0 else _L0 * 0.5 / (1 - _rg) * (1 - math.sqrt(_arg))
check(F, "Spring buckling (EN 13906-1 9.3, nu %g): buckling-resistant or s_K >= the deflection at 3 g" % SR["buckling_nu"],
      _sK is None or _sK >= (_lr - _l3) * 1000 - 1e-6, note="s_K %s mm vs %.1f mm" % ("-" if _sK is None else "%.1f" % _sK, (_lr - _l3) * 1000))
_fe = _sd_ / 1000 / (2 * math.pi * _sn_ * (_sD_ / 1000) ** 2) * math.sqrt(SR["spring_G_mpa"] * 1e6 / (2 * SR["spring_rho"]))
add(F, "Spring surge frequency", "MODEL", ["EN 13906-1"], SPJ["surge_hz"], _fe, "Hz")
_kr = []
for i in range(1, 100):
    z_ = _zf + i * _sT_ / 100
    fz = lambda zz: _ks * 1000 * (_lr - _kin(0, 0, 0, zz)[0]) * _kin(0, 0, 0, zz)[1]
    _kr.append((fz(z_ + 1e-4) - fz(z_ - 1e-4)) / 2e-4 / k_w)
add(F, "Tangent wheel rate / published rate over the travel: minimum (99 inner steps)", "MODEL", [], GM["wheel_rate_ratio_over_travel"][0], min(_kr), "-", tol=0.01)
add(F, "Tangent wheel rate / published rate over the travel: maximum", "MODEL", [], GM["wheel_rate_ratio_over_travel"][1], max(_kr), "-", tol=0.01)
check(F, "Wheel rate within 0.80 .. 1.50 x the published rate over the travel", min(_kr) >= SR["rate_band"][0] - 0.01 and max(_kr) <= SR["rate_band"][1] + 0.01,
      note="%.3f .. %.3f" % (min(_kr), max(_kr)))
_Fw_st = _ks * 1000 * (_lr - _kin(0, 0, 0, _zsb)[0]) * _MR
add(F, "Wheel force at the peak wheel's static position = its static load (within 2 %)", "MODEL", [], True, abs(_Fw_st / _Fb - 1) <= 0.02,
    note="%.0f vs %.0f N" % (_Fw_st, _Fb))
# internal bump stop (MCU jounce bumper)
BSJ = SU_["bump_stop"]
_F3 = SR["g_arm"] * max(_Fb, _Fv)
_MR3 = _kin(0, 0, 0, _z3)[1]
_Fco3 = _F3 / _MR3
_Fbump = max(0.0, _Fco3 - _Fs3)
add(F, "Coil-over force at 3 g = 3 g peak wheel / MR(3 g) (virtual work)", "EXACT", [], BSJ["F_coilover_3g_n"], _Fco3, "N")
add(F, "Bumper force = coil-over force - spring force at 3 g", "EXACT", [], BSJ["F_bumper_n"], _Fbump, "N")
_xb = (_ls - _l3) * 1000
_hbmp = math.ceil(_xb / SR["bs_eps_max"])
add(F, "Bumper free height = ceil(compression / 0.60)", "EXACT", [], BSJ["h_free_mm"], _hbmp, "mm", tol=0.0)
_Dbmp = BSJ["D_mm"]
_sig_b = _Fbump / (math.pi / 4 * (_Dbmp ** 2 - BSJ["bore_mm"] ** 2))
check(F, "Internal bumper: strain <= 0.60, stress <= 2.5 MPa, fits the spring ID, damper body holds the stroke to 3 g, coil-over force at 3 g "
         "<= the eye design force", _xb / _hbmp <= SR["bs_eps_max"] + 1e-9 and _sig_b <= SR["bs_sigma_max_mpa"] + 1e-9
      and _Dbmp <= _sD_ - _sd_ - 2 * SR["spring_id_clear_mm"] + 1e-9 and BSJ["body_len_mm"] >= (_lr - _l3) * 1000 - 1e-6
      and _Fco3 <= SU_["eye_pins_bearings"]["design_eye_force_n"] + 0.5,
      note="strain %.3f, %.2f MPa, D %.0f vs ID %.1f mm, body %.1f vs %.1f mm, %.0f vs %.0f N" % (_xb / _hbmp, _sig_b, _Dbmp, _sD_ - _sd_,
           BSJ["body_len_mm"], (_lr - _l3) * 1000, _Fco3, SU_["eye_pins_bearings"]["design_eye_force_n"]))
# arm tube
AJ = SU_["arm"]
add(F, "Arm design load 3 g x peak wheel", "EXACT", [], AJ["load_n"], _F3, "N")
_ey = (SU_["lateral"]["wheel_y_mm"][0] + SU_["lateral"]["wheel_y_mm"][1]) / 2 - SR["y_arm_mm"]
add(F, "Arm plane to wheel centre plane", "EXACT", [], AJ["lateral_offset_mm"], _ey, "mm")
_Aa = math.pi / 4 * (AJ["od_mm"] ** 2 - (AJ["od_mm"] - 2 * AJ["t_mm"]) ** 2)
_Wa = math.pi / 32 * (AJ["od_mm"] ** 4 - (AJ["od_mm"] - 2 * AJ["t_mm"]) ** 4) / AJ["od_mm"]
_svm = math.sqrt((_F3 * _La * 1000 / _Wa) ** 2 + 3 * (_F3 * _ey / (2 * _Wa)) ** 2)
add(F, "Arm CHS %gx%g von Mises at the pivot (M = F L, T = F e_y)" % (AJ["od_mm"], AJ["t_mm"]), "MODEL", ["beam + torsion"], AJ["sigma_vm_mpa"], _svm, "MPa")
check(F, "Arm utilisation <= 0.8 (x fy / 1.5)", _svm / (AJ["fy_mpa"] / SR["gamma_allow"]) <= SR["util_max"] + 1e-9,
      note="%.3f, %s %gx%g" % (_svm / (AJ["fy_mpa"] / SR["gamma_allow"]), AJ["material"], AJ["od_mm"], AJ["t_mm"]))
add(F, "Arm OD = the published arm OD parameter (spindle lever)", "EXACT", [], P["susp_arm_od_mm"], AJ["od_mm"], "mm", tol=0.0)
# pivot (EN 1993-1-8 Tables 3.4 / 3.10, same rule formulas)
PJ = SU_["pivot"]
_R = PJ["design_load_n"]
_dp, _lrb = PJ["pin_d_mm"], PJ["bush_len_over_d"]
_boss = 2 * _lrb * _dp
_Fv1 = 0.6 * math.pi / 4 * _dp ** 2 * SR["pin_fup"] / SR["gamma_M2"]
_Med = _R * (_boss + 4 * SR["clevis_gap_mm"] + 2 * (SR["beam_t_mm"] + SR["clevis_t_mm"]) / 2) / 8
_Mrd = 1.5 * math.pi * _dp ** 3 / 32 * SR["pin_fyp"] / SR["gamma_M0"]
_pp = _R / (_dp * _boss)
_ab = min(1.0, SR["pivot_edge_m"] * 1000 / (3 * (_dp + 1)), SR["pin_fup"] / SR["s355_fu"])
_uw = (_R / 2) / (2.5 * _ab * SR["s355_fu"] * _dp * SR["beam_t_mm"] / SR["gamma_M2"])
_pu = dict(pin_shear=_R / (2 * _Fv1), pin_bending=_Med / _Mrd, pin_shear_bending=math.hypot(_Med / _Mrd, _R / 2 / _Fv1),
           bushing_pressure=_pp / SR["bush_p_allow_mpa"], beam_web_bearing=_uw)
for k_, v_ in _pu.items():
    add(F, "Pivot %s utilisation" % k_.replace("_", " "), "MODEL", ["EN 1993-1-8"], PJ["utils"][k_], v_, "-")
check(F, "Pivot: every utilisation <= 0.8, bushing pressure <= 0.75 x allowable", max(_pu.values()) <= 0.8 + 1e-9 and _pu["bushing_pressure"] <= SR["bush_util_max"] + 1e-9,
      note="pin %g mm, max %.3f" % (_dp, max(_pu.values())))
# eye bearings
EBJ = SU_["eye_pins_bearings"]
_Feye = EBJ["design_eye_force_n"]
add(F, "Eye design force = max(1.5 x spring force at the stop, spring force at 3 g)", "EXACT", [], _Feye, max(SR["coil_dyn"] * _Fs, _Fs3), "N")
check(F, "Spherical eye bearings %s: C0 / P0 >= 2 (ASSUMED s0), bearing OD + 2 x 5 mm wall <= 40 mm eye" % EBJ["bearing"]["name"],
      EBJ["bearing"]["C0_kn"] * 1000 / _Feye >= 2.0 - 1e-9 and EBJ["bearing"]["D_mm"] + 10.0 <= 40.0 + 1e-9,
      note="s0 %.2f; life not computed (P/C %.2f)" % (EBJ["bearing"]["C0_kn"] * 1000 / _Feye, _Feye / (EBJ["bearing"]["C_kn"] * 1000)))
# lug plates (cantilever on the arm), saddle, upper bracket: published utilisations against the rules (formulas in the rule module)
LGJ, SDJ, UBJ = SU_["lug"], SU_["saddle"], SU_["upper_bracket"]
_ul = 6 * (_Feye / 2) * LGJ["h_mm"] / (LGJ["t_mm"] * LGJ["b_mm"] ** 2) / (SR["s355_fy"] / SR["gamma_allow"])
add(F, "Lug plate bending (F_eye / 2) h / (t b^2 / 6) / (fy / 1.5)", "MODEL", ["cantilever plate"], LGJ["util"], _ul, "-")
check(F, "Lug, saddle and upper bracket utilisations <= 0.8 (EN 1993-1-8 ch. 7 joint formulas as implemented in suspension_rules.py; to be "
         "checked against the standard text)", max(LGJ["util"], LGJ["weld_util"], SDJ["util_lug_on_saddle"], SDJ["util_lug_punching"],
                                                   SDJ["util_saddle_on_tube"], SDJ["util_tube_punching"], UBJ["clevis"]["util"],
                                                   UBJ["outrigger"]["util"], UBJ["post"]["util"], UBJ["post"]["joint_util"],
                                                   UBJ["post"]["weld_util"]) <= 0.8 + 1e-9,
      note="lug %.3f / weld %.3f; saddle %.3f / %.3f / %.3f / %.3f; clevis %.3f, outrigger %.3f, post %.3f, joint %.3f, weld %.3f"
           % (LGJ["util"], LGJ["weld_util"], SDJ["util_lug_on_saddle"], SDJ["util_lug_punching"], SDJ["util_saddle_on_tube"],
              SDJ["util_tube_punching"], UBJ["clevis"]["util"], UBJ["outrigger"]["util"], UBJ["post"]["util"], UBJ["post"]["joint_util"],
              UBJ["post"]["weld_util"]))
# clearances (2D model of structural.py; not re-implemented here)
CLJ = SU_["clearances"]
check(F, "Station clearances (structural.py 2D model with the real upper bracket; published minima, not re-implemented in proofs): over the "
         "travel rebound .. bump stop band >= 35 mm (whole loop, both wraps, top run) and moving parts >= 15 mm (neighbours incl.); 3 g overload "
         "state (reported, outside the rule): moving parts >= 15 mm and no band contact",
      CLJ["band_min_mm"] >= 35.0 - 1e-6 and CLJ["moving_min_mm"] >= 15.0 - 1e-6 and CLJ["band_min_3g_mm"] > 0.0
      and CLJ["moving_min_3g_mm"] >= 15.0 - 1e-6,
      note="band %.1f mm (%s), moving %.1f mm (%s); at 3 g band %.1f mm (%s, BELOW 35 mm: the rule scope ends at the bump stop), moving %.1f mm; "
           "closest pairs %s" % (CLJ["band_min_mm"], CLJ["band_tag"], CLJ["moving_min_mm"], CLJ["moving_tag"], CLJ["band_min_3g_mm"],
                                 CLJ["band_tag_3g"], CLJ["moving_min_3g_mm"], CLJ["closest_pairs_mm"][:4]))
# masses
MJ = SU_["mass"]
_m_spr = SR["spring_rho"] * math.pi * _sd_ ** 2 / 4 * math.pi * _sD_ * _nt * 1e-9
add(F, "Spring mass rho pi d^2/4 pi D n_t", "EXACT", [], SPJ["mass_each_kg"], _m_spr, "kg")
add(F, "Station mass = sum of its parts", "EXACT", [], MJ["station_kg"], sum(MJ["station_parts_kg"].values()), "kg", tol=1e-3)
add(F, "Spring part of the station = the spring mass", "EXACT", [], MJ["station_parts_kg"]["spring"], _m_spr, "kg")
add(F, "Suspension total = 10 x station", "EXACT", [], MJ["total_kg"], nw * MJ["station_kg"], "kg", tol=0.002)
add(F, "Arms + coil-overs + pivots = suspension total", "EXACT", [], MJ["total_kg"], MJ["arms_kg"] + MJ["coilovers_kg"] + MJ["pivots_kg"], "kg", tol=0.003)
# stations for the CAD
STJ = SU_["stations"]
_thride = _th(_La, _zp, _re)
add(F, "Front station pivot x = wheel station + L cos(theta at ride)", "EXACT", [], STJ[0]["pivot_xz_m"][0], MDS["wheel_stations_m"][0] + _La * math.cos(_thride), "m")
add(F, "Rear station upper eye x = pivot x + U_x", "EXACT", [], STJ[-1]["upper_eye_xz_m"][0], MDS["wheel_stations_m"][-1] + _La * math.cos(_thride) + _U[0], "m")
# damper
DJ = SU_["damper"]
_ms = S["performance"]["gross_mass_kg"] / nw
_cwh = 2 * SR["zeta"] * math.sqrt(k_w * _ms)
add(F, "Damping at the wheel 2 zeta sqrt(k_w m_s)", "MODEL", ["SDOF"], DJ["c_wheel_ns_per_m"], _cwh, "N s/m")
add(F, "Damping at the damper c_wheel / MR^2", "EXACT", [], DJ["c_damper_ns_per_m"], _cwh / _MR ** 2, "N s/m")
# selection record
SEL = SU_["selection"]
SRCH = SEL["search"]
add(F, "Selected station is the lightest passing station of the recorded search (station + bump stop)", "EXACT", [], True,
    all(SRCH["selected_total_kg"] <= r_["total_kg"] + 1e-9 for r_ in SRCH["passing"]) and
    any(tuple(r_["key"]) == (SEL["arm_L_m"], SEL["mount_f"], SEL["lug_e_m"], SEL["alpha_deg"], SEL["pivot_dz_m"]) for r_ in SRCH["passing"]),
    note="%d keys searched, %d passing roots (%s); scratch search, not re-run in the chain" % (SRCH["n_keys"], len(SRCH["passing"]),
                                                                                              SRCH.get("loads", "search-time loads")))
add(F, "Selected key and spring = the published geometry", "EXACT", [], True,
    (SEL["arm_L_m"], SEL["mount_f"], SEL["lug_e_m"], SEL["alpha_deg"], SEL["spring_d_mm"], SEL["spring_D_mm"])
    == (_La, GM["mount_fraction"], _e, _al, _sd_, _sD_))
check(F, "Track-module coil-over suspension (design B family) meets every rule at the published loads", SU_["compliant"] and _tk <= _tdes + 1e-6,
      note=SU_["finding"])
_zf_b, _ks_b, _lr_b, _kW_b, _sD_b, _sd_b = _zf, _ks, _lr, _kW, _sD_, _sd_     # kept for the variant block (section 23a)

# ==========================================================================
# 11. LITTER ISOLATION
# ==========================================================================
F = "Litter isolation"
IS = ST["isolation"]
axiom(F, "isolator natural frequency target", P["litter_isolator_fn_hz"], "Hz", "params")
axiom(F, "litter sprung mass (95 casualty + 20 litter)", P["litter_sprung_mass_kg"], "kg", "params")
axiom(F, "isolator damping ratio", SA["iso_zeta"], "-", "structural A")
wn = 2 * math.pi * P["litter_isolator_fn_hz"]
k_iso = wn ** 2 * P["litter_sprung_mass_kg"] / 4
add(F, "Isolator rate each k = omega^2 m / 4", "MODEL", ["single-DOF"], SP["litter_isolator_rate_each_n_per_mm"], k_iso / 1000, "N/mm")
add(F, "Static deflection g / omega^2 (mass-independent)", "EXACT", [], SP["litter_static_deflection_mm"], g / wn ** 2 * 1000, "mm")


def T_base(f_hz, fn_hz, z):
    r = f_hz / fn_hz
    return math.sqrt((1 + (2 * z * r) ** 2) / ((1 - r * r) ** 2 + (2 * z * r) ** 2))


fn_iso = P["litter_isolator_fn_hz"]
add(F, "Transmissibility at hull bounce %.2f Hz" % SP["hull_bounce_hz"], "MODEL", ["base-excited SDOF"], IS["T_hull_bounce"],
    T_base(SP["hull_bounce_hz"], fn_iso, SA["iso_zeta"]), "-")
add(F, "Transmissibility at 20 Hz track input", "MODEL", ["base-excited SDOF"], IS["T_track_20hz"],
    T_base(SA["track_input_hz"], fn_iso, SA["iso_zeta"]), "-")
add(F, "Transmissibility at resonance sqrt(1+4z^2)/(2z)", "MODEL", [], IS["T_at_fn"],
    math.sqrt(1 + 4 * SA["iso_zeta"] ** 2) / (2 * SA["iso_zeta"]), "-")
add(F, "Isolation crossover sqrt(2) fn (T = 1 for any zeta)", "EXACT", [], IS["crossover_hz"], math.sqrt(2) * fn_iso, "Hz")
add(F, "Speed at litter resonance fn x track pitch", "EXACT", ["track_pitch_m"], IS["speed_at_resonance_kmh"],
    fn_iso * P["track_pitch_m"] * 3.6, "km/h")
add(F, "Resonance speed below creep speed", "EXACT", [], True, fn_iso * P["track_pitch_m"] * 3.6 < P["creep_speed_kmh"])
add(F, "Bottom-out acceleration stroke / static deflection", "EXACT", ["iso_stroke_mm"], IS["bottom_out_g"],
    SA["iso_stroke_mm"] / (g / wn ** 2 * 1000), "g")
axiom(F, "strap rating each / count (V4: 5 -> 6.5 kN)", SA["strap_kn"], "kN (x4)", "structural A", note="safety-relevant")
sv = P["casualty_mass_kg"] * g * SA["strap_g_vert"] / 1000
add(F, "Strap utilisation at 20 g, 4 straps sharing", "EXACT", ["strap_g_vert"], IS["straps"]["util_vert_shared"],
    sv / (SA["n_straps"] * SA["strap_kn"]), "-")
add(F, "Strap utilisation at 10 g, 2 straps", "EXACT", ["strap_g_long"], IS["straps"]["util_long_two_straps"],
    P["casualty_mass_kg"] * g * SA["strap_g_long"] / 1000 / (2 * SA["strap_kn"]), "-")
_su = max(sv / (SA["n_straps"] * SA["strap_kn"]), P["casualty_mass_kg"] * g * SA["strap_g_long"] / 1000 / (2 * SA["strap_kn"]))
add(F, "Strap utilisation <= 0.75 at 20 g and 10 g (V4 owner rule)", "EXACT", ["strap_util_max"], IS["straps"]["util_ok"],
    _su <= SA["strap_util_max"], note="governing %.3f" % _su)

# ==========================================================================
# 12. ENERGY AND BATTERY
# ==========================================================================
F = "Energy and battery"
axiom(F, "battery specific energy (pack level)", e_spec, "Wh/kg", "params")
axiom(F, "usable fraction", u, "-", "params")
axiom(F, "mission reserve", r_res, "-", "params")
axiom(F, "hotel parts: base / threat / gimbal each / reserve", P["hotel_base_w"], "W (150 / 25 / 50 W)", "params")
add(F, "Hotel load = 600 base + 150 threat + 25 W x n_masts + 50 reserve", "EXACT", ["hotel_*", "n_masts"],
    P["aux_load_w"], Ph, "W", tol=0.0, source="params.aux_load_w")
add(F, "Hotel closure: electrical.py breakdown (incl. gimbal line) + reserve = aux_load_w", "EXACT", ["hotel_w"],
    P["aux_load_w"], sum(EA["hotel_w"].values()) + EA["hotel_reserve_w"], "W", tol=0.0)
add(F, "Breakdown base lines (pads, vent, compute, comms, cameras) = hotel_base_w", "EXACT", [], P["hotel_base_w"],
    sum(EA["hotel_w"][k] for k in ("heating_pads", "ventilation", "compute", "comms", "cameras_lights")), "W", tol=0.0)
add(F, "Breakdown threat lines = threat_warning_w", "EXACT", [], P["threat_warning_w"],
    EA["hotel_w"]["threat_radar"] + EA["hotel_w"]["threat_acoustic_processing"], "W", tol=0.0)
add(F, "Gimbal line = mast.json gimbal power x n_masts", "EXACT", [], EA["hotel_w"]["gimbal"],
    MAA["gimbal_power_w"] * P["n_masts"], "W", tol=0.0)
add(F, "Genset-on hotel = hotel + cooling kit 600 W (params)", "EXACT", ["cooling_kit_w"], P["hotel_genset_on_w"], Ph_gen, "W", tol=0.0)
add(F, "Genset-on hotel closure: electrical breakdown + genset-only loads", "EXACT", [], EL["power_budget_w"]["hotel_genset_on_w"],
    sum(EA["hotel_w"].values()) + EA["hotel_reserve_w"] + sum(EA["genset_only_w"].values()), "W", tol=0.0)
add(F, "Cooling kit is load-shedding priority 1 (shed first on genset failure / silent leg)", "EXACT", [], True,
    EA["load_shed_priority"]["cooling_kit"] == 1 and min(EA["load_shed_priority"].values()) == 1
    and list(EA["load_shed_priority"].values()).count(1) == 1)
add(F, "Battery sizing cases exclude the cooling kit: silent-leg energy uses the 825 W hotel", "MODEL", [],
    B["silent_leg_kwh"], (P["rolling_coeff_soft"] * km * (m_fixed + mb_star) * g * d_s / eta / 3600 + Ph * t_s) / 1000, "kWh",
    note="with the kit the silent leg would need %.2f kWh" % ((P["rolling_coeff_soft"] * km * (m_fixed + mb_star) * g * d_s / eta / 3600
                                                             + Ph_gen * t_s) / 1000))
add(F, "Silent-leg energy c_mud m g d / eta + P_h t", "MODEL", ["silent_zone_km", "creep"], B["silent_leg_kwh"], E_silent / 1000, "kWh")
add(F, "Full mission on battery (hard) energy", "MODEL", ["evac_distance_km"], B["full_mission_on_battery_kwh"], E_full / 1000, "kWh")
add(F, "Silent-leg requirement 1.25 E_silent / 0.9", "MODEL", [], B["silent_leg_required_kwh"], R_sil / 1000, "kWh")
add(F, "Full-mission requirement 1.10 E_full / 0.9", "MODEL", [], B["full_mission_required_kwh"], R_full / 1000, "kWh")
add(F, "Sized energy = max of the two requirements", "MODEL", [], B["sized_kwh"], E_sized / 1000, "kWh")
add(F, "Battery pack follows its rule: 108s %g Ah (V4 flip from 72 Ah reported)" % ah_star, "EXACT", ["cell_ah_options"],
    B["cell_ah"], ah_star, "Ah", tol=0.0, note="72 Ah would need %s Ah" % select(72.0))
add(F, "Governing case: generator-failure full mission on hard ground (not the mud silent leg)", "EXACT", [],
    B["governing_case"].startswith("generator-failure"), R_full >= R_sil,
    note="full %.2f kWh vs silent %.2f kWh" % (R_full / 1000, R_sil / 1000))
EV = S["electrical"]
axiom(F, "LFP cell voltages nominal/max/min", P["cell_v_nom"], "V (%g / %g)" % (P["cell_v_max"], P["cell_v_min"]), "params.cell_v_*")
add(F, "Pack V nominal 108 x 3.2", "EXACT", ["batt_cells_series"], EV["batt_v_nominal"], P["batt_cells_series"] * P["cell_v_nom"], "V", tol=1e-9)
add(F, "Pack V max 108 x 3.6", "EXACT", [], EV["batt_v_max"], P["batt_cells_series"] * P["cell_v_max"], "V", tol=1e-9)
add(F, "Pack V min 108 x 2.8", "EXACT", [], EV["batt_v_min"], P["batt_cells_series"] * P["cell_v_min"], "V", tol=1e-9)
add(F, "Pack energy 108 x 3.2 V x Ah", "EXACT", ["cell_ah"], B["pack_kwh"], E_pack / 1000, "kWh")
add(F, "Published nominal battery energy is the fitted pack", "EXACT", [], B["kwh_nominal"], E_pack / 1000, "kWh")
add(F, "electrical batt_ah equals the selected cell", "EXACT", [], EV["batt_ah"], ah_star, "Ah", tol=0.0)
add(F, "Pack margin over sized energy (pack/sized - 1)", "EXACT", [], B["margin_pct"], 100 * (E_pack / E_sized - 1), "%")
add(F, "Usable = 0.9 x pack", "EXACT", [], B["kwh_usable"], E_pack * u / 1000, "kWh")
check(F, "Pack energy >= 1.03 x sized energy (108s x selected Ah)", E_pack >= (1 + P["pack_margin_min"]) * E_sized,
      note="pack %.0f Wh vs sized %.0f Wh: margin %+.2f %%" % (E_pack, E_sized, 100 * (E_pack / E_sized - 1)))

# ==========================================================================
# 13. RANGE
# ==========================================================================
F = "Range"
Eu = E_pack * u / 1000
hv_hotel_kw_r = Ph / P["dcdc_eff"] / 1000
R = {k: Eu / (Pc[k] + hv_hotel_kw_r) * P["cruise_speed_kmh"] for k in Pc}
PF = S["performance"]
add(F, "Battery range hard E_u / (P_trac + P_hotel,HV) x v", "MODEL", [], PF["range_battery_hard_km"], R["hard"], "km")
add(F, "Battery range firm field", "MODEL", [], PF["range_battery_firm_field_km"], R["firm"], "km")
add(F, "Battery range mud", "MODEL", [], PF["range_battery_soft_km"], R["soft"], "km")
add(F, "Battery range hard with 25 % planning reserve", "MODEL", [], PF["range_battery_hard_with_reserve_km"], R["hard"] * (1 - r_res), "km")
R_cont = R["hard"] / P["full_mission_factor"]
add(F, "Generator-failure contingency range R_hard / 1.10 (FM-SYS-009)", "MODEL", ["full_mission_factor"],
    PF["range_battery_hard_contingency_km"], R_cont, "km")
add(F, "FM-SYS-009 met: contingency range >= 2 x 20 km", "EXACT", [], PF["contingency_40km_met"], R_cont >= 2 * P["evac_distance_km"],
    note="%.1f km >= 40 km" % R_cont)
add(F, "Monotonicity: R(c) = E_u v / (c m g v / eta + P_h), dR/dc < 0", "EXACT", [], True,
    R["hard"] > R["firm"] > R["soft"],
    note="R hard / firm / mud = %.1f / %.1f / %.1f km" % (R["hard"], R["firm"], R["soft"]))
gen_h = P["fuel_l"] / (P["gen_sfc_l_per_kwh"] * P["gen_kw"])
fuel_kwh = P["fuel_l"] / P["gen_sfc_l_per_kwh"]
hv_hotel_kw = Ph / P["dcdc_eff"] / 1000
hv_hotel_gen_kw = Ph_gen / P["dcdc_eff"] / 1000
R_gen = fuel_kwh * P["rectifier_eff"] / (Pc["hard"] + hv_hotel_gen_kw) * P["cruise_speed_kmh"]
R_gen_off = fuel_kwh * P["rectifier_eff"] / (Pc["hard"] + hv_hotel_kw) * P["cruise_speed_kmh"]
add(F, "Genset range hard: fuel kWh x 0.95 / (P_hard + (hotel + cooling kit)/0.92) x v", "MODEL", ["fuel_l", "gen_sfc", "rectifier_eff"],
    PF["range_generator_hard_km"], R_gen, "km", note="cooling kit on; constant SFC at part load: optimistic")
add(F, "Genset range hard, cooling kit off", "MODEL", [], PF["range_generator_hard_cooling_off_km"], R_gen_off, "km")
add(F, "Combined range hard", "MODEL", [], PF["range_combined_hard_km"], R["hard"] + R_gen, "km")
add(F, "Mission time 2 x 20 km / 15 km/h", "EXACT", [], PF["mission_time_h"], 2 * P["evac_distance_km"] / P["cruise_speed_kmh"], "h")

# ==========================================================================
# 14. GENSET AND FUEL
# ==========================================================================
F = "Genset and fuel"
PB = EL["power_budget_w"]
axiom(F, "genset kW", P["gen_kw"], "kW", "params.gen_kw", crosscheck=EA["genset_dc_kw"])
axiom(F, "genset SFC", P["gen_sfc_l_per_kwh"], "L/kWh", "params", note="constant at part load: optimistic")
axiom(F, "rectifier efficiency", P["rectifier_eff"], "-", "params.rectifier_eff", crosscheck=EA["genset_rect_eff"])
axiom(F, "DC-DC aux efficiency", P["dcdc_eff"], "-", "params.dcdc_eff", crosscheck=EA["dcdc_eff"])
gdc = P["gen_kw"] * 1000 * P["rectifier_eff"]
hv_hotel = Ph / P["dcdc_eff"]
hv_hotel_gen = Ph_gen / P["dcdc_eff"]
add(F, "Genset DC output %g kW x %g" % (P["gen_kw"], P["rectifier_eff"]), "EXACT", [], PB["genset_dc_output_w"], gdc, "W")
add(F, "Hotel at HV side %g / %g (battery-only cases)" % (Ph, P["dcdc_eff"]), "EXACT", [], PB["hotel_hv_side_w"], hv_hotel, "W")
add(F, "Genset-on hotel at HV side (%g + %g) / %g" % (Ph, P["cooling_kit_w"], P["dcdc_eff"]), "EXACT", [],
    PB["hotel_genset_on_hv_side_w"], hv_hotel_gen, "W")
RND = 5.0   # electrical.py chains on spec.json cruise powers published to 0.01 kW: +/- 5 W input rounding
for key, pk in (("hard", "genset_balance_cruise_hard_w"), ("firm", "genset_balance_cruise_firm_field_w"),
                ("soft", "genset_balance_cruise_soft_w")):
    add(F, "Genset balance %s = %.0f - P_cruise - (hotel + cooling kit)_HV" % (key, gdc), "EXACT", [], PB[pk],
        gdc - Pc[key] * 1000 - hv_hotel_gen, "W", tol=max(0.005 * abs(PB[pk]), RND + 0.5),
        note="tolerance +/-5.5 W: electrical.py uses the cruise power rounded to 0.01 kW")
add(F, "Genset balance firm, cooling kit off", "EXACT", [], PB["genset_balance_cruise_firm_field_cooling_off_w"],
    gdc - Pc["firm"] * 1000 - hv_hotel, "W", tol=RND + 0.5)
bal_firm = gdc - Pc["firm"] * 1000 - hv_hotel_gen
add(F, "Firm-field genset balance incl. hotel and cooling kit >= +1.5 kW (V4 owner rule)", "EXACT", ["gen_balance_firm_min_kw"],
    PB["genset_balance_firm_ok"], bal_firm >= P["gen_balance_firm_min_kw"] * 1000,
    note="%.0f W vs %.0f W: margin %.1f %%" % (bal_firm, P["gen_balance_firm_min_kw"] * 1000, 100 * (bal_firm / (P["gen_balance_firm_min_kw"] * 1000) - 1)))
check(F, "Firm-field genset balance with hotel and cooling kit >= %.0f W (V4 requirement; was not checked before V4b)"
      % (P["gen_balance_firm_min_kw"] * 1000), bal_firm >= P["gen_balance_firm_min_kw"] * 1000,
      note="%.0f W vs %.0f W (%g kW genset): margin %+.1f %%" % (bal_firm, P["gen_balance_firm_min_kw"] * 1000, P["gen_kw"],
                                                            100 * (bal_firm / (P["gen_balance_firm_min_kw"] * 1000) - 1)))
add(F, "DC-DC aux margin with the cooling kit: %g kW / (hotel + kit) - 1" % EA["dcdc_aux_kw"], "EXACT", ["dcdc_aux_kw"], PB["dcdc_margin_genset_on_pct"],
    100 * (EA["dcdc_aux_kw"] * 1000 / Ph_gen - 1), "%")
add(F, "DC-DC aux rating covers the genset-on hotel", "EXACT", [], True, Ph_gen <= EA["dcdc_aux_kw"] * 1000)
add(F, "Genset sustains cruise (net of hotel): hard yes, firm yes, mud no", "EXACT", [],
    (PF["gen_sustains_cruise_hard"], PF["gen_sustains_cruise_firm_field"], PF["gen_sustains_cruise_soft"]) == (True, True, False),
    (Pc["hard"] <= gen_net, Pc["firm"] <= gen_net, Pc["soft"] <= gen_net) == (True, True, False),
    note="firm margin %.0f W" % ((gen_net - Pc["firm"]) * 1000))
deficit = Pc["soft"] * 1000 + hv_hotel_gen - gdc
add(F, "Mud with genset: pack lasts E_u / deficit", "EXACT", [], PB["mud_cruise_with_genset_pack_hours"], Eu * 1000 / deficit, "h")
add(F, "Mud with genset: distance", "EXACT", [], PB["mud_cruise_with_genset_km"], Eu * 1000 / deficit * P["cruise_speed_kmh"], "km")
add(F, "Fuel endurance at full load %g / (%g x %g)" % (P["fuel_l"], P["gen_sfc_l_per_kwh"], P["gen_kw"]), "EXACT", [],
    EL["hv_bus"]["genset_full_load_hours"], gen_h, "h")
add(F, "Fuel energy 25 / 0.30", "EXACT", [], EL["hv_bus"]["genset_fuel_kwh"], fuel_kwh, "kWh")

# ==========================================================================
# 15. ELECTRICAL (V3: shaft-rating convention, standard-fuse ceiling, fuse-cable coordination)
# ==========================================================================
F = "Electrical"
HB, PR, CB = EL["hv_bus"], EL["protection"], EL["cables"]
vmin = P["batt_cells_series"] * P["cell_v_min"]
vmax = P["batt_cells_series"] * P["cell_v_max"]
vnom = P["batt_cells_series"] * P["cell_v_nom"]
axiom(F, "motor + inverter efficiency (DC -> shaft)", P["motor_inverter_eff"], "-", "params.motor_inverter_eff")
axiom(F, "motor efficiency (inverter = 0.92/0.95)", P["motor_eff"], "-", "params.motor_eff", crosscheck=EA["motor_eff"])
I_pk = 2 * P["motor_peak_kw_each"] * 1000 / P["motor_inverter_eff"] / vmin
I_ct = 2 * P["motor_cont_kw_each"] * 1000 / P["motor_inverter_eff"] / vnom
add(F, "DC bus peak current 2 x 20 kW shaft / 0.92 / V_min", "EXACT", [], EV["dc_bus_peak_a"], I_pk, "A")
add(F, "DC bus continuous current 2 x 10 kW shaft / 0.92 / V_nom", "EXACT", [], EV["dc_bus_cont_a"], I_ct, "A")
add(F, "Convention: DC current = shaft / (motor_eff x inverter_eff) / V (one chain in both scripts)", "EXACT",
    ["motor_eff", "inverter_eff"], EV["dc_bus_peak_a"],
    2 * P["motor_peak_kw_each"] * 1000 / (EA["motor_eff"] * EA["inverter_eff"]) / vmin, "A", tol=0.06)
add(F, "Convention: drivetrain_eff = motor_inverter_eff x final_drive_eff", "EXACT", [], eta,
    P["motor_inverter_eff"] * P["final_drive_eff"], "-", tol=1e-6)
add(F, "C-rate peak I / Ah", "EXACT", [], HB["c_rate_peak"], I_pk / ah_star, "1/h")
add(F, "C-rate continuous", "EXACT", [], HB["c_rate_cont"], I_ct / ah_star, "1/h")
vll = EA["svm_vll_factor"] * vmin
I_ph = P["motor_peak_kw_each"] * 1000 / (math.sqrt(3) * vll * EA["motor_pf"] * P["motor_eff"])
add(F, "Motor phase current P_shaft / (sqrt3 V_ll pf eta_motor)", "MODEL", ["motor_pf", "motor_eff"],
    CB["motor_phase"]["i_phase_peak_a"], I_ph, "A")
FUSES = P["fuse_std_a"]


def std_fuse(i):
    return [f for f in FUSES if f >= P["fuse_factor"] * i][0]


axiom(F, "fuse rule factor (ceiling to next standard size)", P["fuse_factor"], "x I", "params.fuse_factor / fuse_std_a")
add(F, "Main fuse = next standard size >= 1.25 I_peak", "EXACT", [], EV["main_fuse_a"], std_fuse(I_pk), "A", tol=0.0,
    note="1.25 x %.1f = %.1f A" % (I_pk, 1.25 * I_pk))
add(F, "Main fuse >= 1.25 I_peak", "EXACT", [], True, EV["main_fuse_a"] >= 1.25 * I_pk)
bad = [i / 10 for i in range(10, 3200) if std_fuse(i / 10) < 1.25 * i / 10]
check(F, "Fuse rule never falls below 1.25 I (ceiling to standard list, all I up to 320 A)", not bad,
      note="by construction" if not bad else "fails at %g A" % bad[0])
add(F, "Main fuse ratio to peak", "EXACT", [], PR["main_fuse_ratio_to_peak"], EV["main_fuse_a"] / EV["dc_bus_peak_a"], "-")
I_gen = P["gen_kw"] * 1000 / vmin
I_inv = P["motor_peak_kw_each"] * 1000 / P["motor_inverter_eff"] / vmin
I_24 = EA["dcdc_aux_kw"] * 1000 / P["aux_bus_v"]
I_w = EA["winch_motor_w_at_rated_pull"] / P["aux_bus_v"]
add(F, "Genset current limit ceil(%g kW / V_min)" % P["gen_kw"], "EXACT", [], HB["genset_current_limit_a"], math.ceil(I_gen), "A", tol=0.0)
for lab, key, i in (("Inverter", "inverter_fuse_a", I_inv), ("Genset", "genset_fuse_a", math.ceil(I_gen)),
                    ("24 V main", "aux_main_fuse_a", I_24), ("Winch", "winch_24v_fuse_a", I_w)):
    add(F, "%s fuse = next standard size >= 1.25 x %.1f A" % (lab, i), "EXACT", [], PR[key], std_fuse(i), "A", tol=0.0)
axiom(F, "IEC 60364-5-52 B.52.12 ampacity table + 0.82 derate", 0.82, "derate at 50 C", "electrical A")
TABLE = sorted((float(k), v) for k, v in EA["ampacity_30c"].items())


def size_for(i_a, kd=EA["ambient_derate_50c"], min_mm2=0.0):
    for mm2, amp in TABLE:
        if mm2 >= min_mm2 and amp * kd >= i_a:
            return mm2, amp * kd
    return None, None


# Conductor sizes: smallest IEC size with derated I_z >= I_n of its fuse (IEC 60364-4-43 433.1)
for label, key, i_b, fuse, mn in (("HV bus (main fuse)", "hv_bus", I_pk, PR["main_fuse_a"], 0),
                                  ("Inverter feed (inverter fuse)", "inverter_feed", I_inv, PR["inverter_fuse_a"], 0),
                                  ("Genset DC (genset fuse)", "genset_dc", math.ceil(I_gen), PR["genset_fuse_a"], 4),
                                  ("DC-DC HV in (16 A fuse)", "dcdc_hv_in", HB["dcdc_hv_in_a"], PR["dcdc_hv_fuse_a"], 2.5),
                                  ("24 V main (aux main fuse)", "aux_24v_main", I_24, PR["aux_main_fuse_a"], 0),
                                  ("Winch 24 V (winch fuse)", "winch_24v", I_w, PR["winch_24v_fuse_a"], 0)):
    mm2, iz = size_for(max(fuse, i_b), min_mm2=mn)
    mm2_load, _ = size_for(i_b, min_mm2=mn)
    add(F, "%s: smallest IEC size with I_z >= I_n %g A" % (label, fuse), "MODEL", ["IEC table", "433.1"],
        float(CB[key]["mm2"]), mm2, "mm2", tol=0.0, note="I_z = %.1f A; load-only size would be %g mm2" % (iz, mm2_load))
    add(F, "%s: load-only size published alongside" % label, "MODEL", ["IEC table"], float(CB[key]["mm2_by_load"]),
        mm2_load, "mm2", tol=0.0)
    iz_pub = dict(TABLE)[float(CB[key]["mm2"])] * EA["ambient_derate_50c"]
    check(F, "Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: %s" % label, i_b <= fuse <= iz_pub,
          note="I_B %.1f A, I_n %g A, I_z %.1f A (%g mm2)" % (i_b, fuse, iz_pub, CB[key]["mm2"]))
mm2_ph, _ = size_for(I_ph)
add(F, "Motor phase: smallest IEC size with I_z >= peak phase current (no fuse; inverter current limit)", "MODEL",
    ["IEC table"], float(CB["motor_phase"]["mm2"]), mm2_ph, "mm2", tol=0.0)
for name, row in CB["aux_24v_branches"].items():
    i = row["load_w"] / P["aux_bus_v"]
    iz = dict(TABLE)[float(row["mm2"])] * EA["ambient_derate_50c"]
    vd = i * EA["cu_rho_ohm_mm2_per_m"] * 2 * EA["len_24v_branch_m"] / row["mm2"] / P["aux_bus_v"]
    add(F, "24 V branch %s: I_B <= I_n <= I_z and drop <= 3 %%" % name, "MODEL", ["IEC", "3 % drop"], True,
        i <= row["fuse_a"] <= iz and vd <= 0.03, note="I_B %.2f, I_n %g, I_z %.1f A, drop %.2f %%" % (i, row["fuse_a"], iz, 100 * vd))
add(F, "24 V main feeder volt drop 2 rho L I / A", "EXACT", ["len_24v_main_m"], CB["aux_24v_main"]["vdrop_pct"],
    100 * I_24 * EA["cu_rho_ohm_mm2_per_m"] * 2 * EA["len_24v_main_m"] / CB["aux_24v_main"]["mm2"] / P["aux_bus_v"], "%")
axiom(F, "DC-link capacitance", EA["bus_cap_f"] * 1e6, "uF", "electrical A")
tau = EA["precharge_t_s"] / (-math.log(1 - 0.95))
add(F, "Pre-charge R = t95 / (C ln 20)  (95 % at 3 tau)", "EXACT", ["RC charge"], EL["precharge"]["resistor_ohm"],
    tau / EA["bus_cap_f"], "ohm", note="exact ln 20 = %.4f vs 3 used: 1 - e^-3 = 95.02 %%" % math.log(20))
add(F, "Pre-charge resistor energy per cycle = C V^2 / 2", "EXACT", [], EL["precharge"]["energy_per_cycle_j"],
    0.5 * EA["bus_cap_f"] * vmax ** 2, "J")
R_act = EA["active_discharge_t_s"] / (EA["bus_cap_f"] * math.log(vmax / EA["discharge_target_v"]))
add(F, "Active discharge R = t / (C ln(V0/60))", "EXACT", ["RC discharge"], EL["discharge"]["active_resistor_ohm"], R_act, "ohm")
add(F, "Discharge time to 60 V with published R", "EXACT", [], EA["active_discharge_t_s"],
    EL["discharge"]["active_resistor_ohm"] * EA["bus_cap_f"] * math.log(vmax / EA["discharge_target_v"]), "s")
add(F, "IMD fault threshold 100 ohm/V x V_max", "EXACT", [], PR["imd_min_ohm"], EA["imd_min_ohm_per_v"] * vmax, "ohm")
add(F, "IMD warning threshold 500 ohm/V x V_max", "EXACT", [], PR["imd_warn_ohm"], EA["imd_warn_ohm_per_v"] * vmax, "ohm")
add(F, "Aux bus load %g W / 24 V" % Ph, "EXACT", [], EV["aux_load_a"], Ph / P["aux_bus_v"], "A")
add(F, "Aux bus load with cooling kit %g W / 24 V" % Ph_gen, "EXACT", [], EV["hotel_genset_on_a"], Ph_gen / P["aux_bus_v"], "A")

# ==========================================================================
# 16. LIFE SUPPORT
# ==========================================================================
F = "Life support"
OX = EL["oxygen"]
axiom(F, "O2 cylinder / fill / residual", EA["o2_cyl_l"], "L (200 / 20 bar)", "electrical A")
axiom(F, "O2 Z at 200 bar, 20 C", EA["o2_z_fill"], "-", EA["o2_z_source"],
      note="owner's figure 1.05 not used: the reference EOS gives 0.939 (Z < 1 for O2 at 200 bar near room temperature)")
axiom(F, "O2 Z at 20 bar, 20 C", EA["o2_z_residual"], "-", EA["o2_z_source"])
axiom(F, "atmospheric pressure for free litres", EA["p_atm_bar"], "bar", "electrical A")
o2_use_real = EA["o2_cyl_l"] * (EA["o2_fill_bar"] / EA["o2_z_fill"] - EA["o2_residual_bar"] / EA["o2_z_residual"]) / EA["p_atm_bar"]
add(F, "O2 usable free litres V (p_f/Z_f - p_r/Z_r) / p_atm", "MODEL", ["real gas, n = pV/ZRT"], OX["usable_l"], o2_use_real, "L")
for f_lpm in EA["o2_flow_lpm"]:
    add(F, "O2 duration at %g L/min = usable / flow" % f_lpm, "EXACT", [],
        OX["duration_min"]["%.0f_lpm" % f_lpm], o2_use_real / f_lpm, "min")
add(F, "O2 duration two casualties at 6 L/min each", "EXACT", [], OX["duration_min_two_casualties_6_lpm_each"], o2_use_real / 12, "min")
VN = EL["ventilation"]
axiom(F, "CO2 generation per person", EA["co2_per_person_lpm"], "L/min", "electrical A")
axiom(F, "occupant volume each", EA["occupant_volume_m3"], "m3", "electrical A")
V_free = L * W * H - P["casualties"] * EA["occupant_volume_m3"]
Gco2 = P["casualties"] * EA["co2_per_person_lpm"] / 1000 * 60      # m3/h
Q = EA["vent_m3_h"]
add(F, "Cell free volume L W H - 2 x 0.10", "EXACT", [], VN["free_volume_m3"], V_free, "m3")
add(F, "CO2 steady state C0 + G/Q (well-mixed)", "MODEL", ["dC/dt = (G - Q(C-C0))/V"], VN["co2_steady_state_ppm"], EA["co2_ambient_ppm"] + Gco2 / Q * 1e6, "ppm")
t_alarm_h = V_free * (EA["co2_alarm_ppm"] - EA["co2_ambient_ppm"]) * 1e-6 / Gco2
add(F, "Time to 5000 ppm, fan off (Q=0): V (C_a - C0)/G", "MODEL", ["well-mixed"], VN["co2_minutes_to_alarm_no_vent"], t_alarm_h * 60, "min")
Q_leak = 1.0   # m3/h illustrative leak
t_leak = -(V_free / Q_leak) * math.log(1 - Q_leak * (EA["co2_alarm_ppm"] - EA["co2_ambient_ppm"]) * 1e-6 / Gco2) * 60
add(F, "Any leakage Q>0 lengthens it: -(V/Q) ln(1 - Q dC/G) >= V dC/G", "EXACT", [], True, t_leak >= t_alarm_h * 60,
    note="e.g. 1 m3/h leak: %.1f min" % t_leak)
add(F, "120 s intake shut-off inside the CO2 margin", "EXACT", [], True, 120.0 / 60 < t_alarm_h * 60)
add(F, "Air changes per hour Q / V_free", "EXACT", [], VN["air_changes_per_h"], Q / V_free, "1/h")
add(F, "Fan power at 50 mbar: Q (dp + filter)/eta", "MODEL", ["fan_eff"], VN["fan_w_at_spec_overpressure"],
    Q / 3600 * (EA["overpressure_mbar_spec"] * 100 + EA["filter_dp_pa"]) / EA["fan_eff"], "W")
dp_max = EA["hotel_w"]["ventilation"] * EA["fan_eff"] / (Q / 3600) - EA["filter_dp_pa"]
add(F, "80 W fan budget does NOT close at 50 mbar (published gap)", "MODEL", [], True, dp_max < EA["overpressure_mbar_spec"] * 100,
    source="doc 06 item 2", note="80 W supports at most %.0f mbar overpressure" % (dp_max / 100))
AB = EL["aux_battery"]
aux_u = EA["aux_batt_ah"] * P["aux_bus_v"] * EA["aux_batt_usable"]
for key, load in (("runtime_h_pads_only", EA["hotel_w"]["heating_pads"]),
                  ("runtime_h_pads_vent", EA["hotel_w"]["heating_pads"] + EA["hotel_w"]["ventilation"]),
                  ("runtime_h_full_hotel", Ph)):
    add(F, "Aux battery %s = 864 Wh / %g W" % (key, load), "EXACT", [], AB[key], aux_u / load, "h")
add(F, "Aux battery pads+vent at -20 C (x0.6)", "EXACT", ["cold factor"], AB["runtime_h_pads_vent_cold"],
    aux_u * EA["aux_batt_cold_capacity_factor"] / (EA["hotel_w"]["heating_pads"] + EA["hotel_w"]["ventilation"]), "h")
add(F, "Heating alone covers the 2.67 h mission on aux battery", "EXACT", [], True, aux_u / EA["hotel_w"]["heating_pads"] >= 2 * P["evac_distance_km"] / P["cruise_speed_kmh"])
add(F, "Aux battery recharge with the cooling kit on: %g Ah / (%.1f A - (hotel + kit)/%g V)"
    % (EA["aux_batt_ah"] * EA["aux_batt_usable"], EA["dcdc_aux_kw"] * 1000 / P["aux_bus_v"], P["aux_bus_v"]), "EXACT", [],
    AB["recharge_from_dcdc_cooling_on_h"],
    EA["aux_batt_ah"] * EA["aux_batt_usable"] / (EA["dcdc_aux_kw"] * 1000 / P["aux_bus_v"] - Ph_gen / P["aux_bus_v"]), "h")

# ---- V4 cell heat balance, steady state at +45 C (independent recomputation) ----
HBL = EL["cell_heat_balance"]
for nm, key in (("ambient", "hb_ambient_c"), ("casualty heat each", "hb_casualty_w_each"), ("electronics in cell", "hb_electronics_in_cell_w"),
                ("solar irradiance", "hb_solar_w_m2"), ("shading factor (cage over the roof)", "hb_shading_factor"),
                ("liner k", "hb_liner_k_w_mk"), ("inside film h_i", "hb_h_inside_w_m2k"), ("outside film h_o", "hb_h_outside_w_m2k"),
                ("roof solar absorptance", "hb_roof_solar_absorptance")):
    axiom(F, "heat balance: %s" % nm, EA[key], "", "electrical A (owner or ASSUMED)")
U_c = 1.0 / (1 / EA["hb_h_inside_w_m2k"] + EA["hb_liner_mm"] / 1000 / EA["hb_liner_k_w_mk"] + 1 / EA["hb_h_outside_w_m2k"])
A_c = A_box
G_v = EA["vent_m3_h"] / 3600 * EA["hb_air_rho_kg_m3"] * EA["hb_air_cp_j_kgk"]
Q_sol = U_c * L * W * EA["hb_roof_solar_absorptance"] * EA["hb_shading_factor"] * EA["hb_solar_w_m2"] / EA["hb_h_outside_w_m2k"]
Q_in = P["casualties"] * EA["hb_casualty_w_each"] + EA["hb_electronics_in_cell_w"]
Q_k = P["cooling_kit_cooling_kw"] * 1000 * P["cooling_kit_fitted"]
add(F, "Envelope U = 1/(1/h_i + t/k + 1/h_o) (steel resistance neglected)", "MODEL", ["film coefficients", "liner k"],
    HBL["U_envelope_w_m2k"], U_c, "W/m2K")
add(F, "Envelope UA over the 6 cell faces", "MODEL", [], HBL["UA_w_k"], U_c * A_c, "W/K")
add(F, "Ventilation conductance Q rho cp", "MODEL", ["vent_m3_h"], HBL["ventilation_w_k"], G_v, "W/K")
add(F, "Solar gain through the roof: U A_roof alpha s G / h_o (sol-air excess)", "MODEL", ["sol-air"], HBL["q_solar_w"], Q_sol, "W")
T_off_c = EA["hb_ambient_c"] + (Q_in + Q_sol) / (U_c * A_c + G_v)
T_on_c = EA["hb_ambient_c"] + (Q_in + Q_sol - Q_k) / (U_c * A_c + G_v)
add(F, "Cell temperature, kit off: T_amb + (Q_int + Q_sol)/(UA + m cp)", "MODEL", ["steady state"], HBL["t_cell_kit_off_c"], T_off_c, "C")
add(F, "Cell temperature, kit on: T_amb + (Q_int + Q_sol - 1.0 kW)/(UA + m cp)", "MODEL", ["steady state"], HBL["t_cell_kit_on_c"], T_on_c, "C")
add(F, "Kit capacity exceeds the cell heat gain (cell held below ambient)", "EXACT", [], True, Q_k > Q_in + Q_sol,
    note="%.0f W cooling vs %.0f W gain; kit on %.1f C, off %.1f C" % (Q_k, Q_in + Q_sol, T_on_c, T_off_c))

# ==========================================================================
# 17. COMMS
# ==========================================================================
F = "Comms"
FB = EL["fibre"]
axiom(F, "fibre attenuation / connectors / splices", EA["fibre_atten_db_km"], "dB/km (4x0.5, 2x0.3 dB)", "electrical A")
axiom(F, "Tx power / Rx sensitivity", EA["tx_power_dbm"], "dBm (-24 dBm)", "electrical A")
loss = EA["fibre_km"] * EA["fibre_atten_db_km"] + EA["fibre_connectors"] * EA["connector_loss_db"] + EA["splices"] * EA["splice_loss_db"]
add(F, "Fibre link loss", "EXACT", [], FB["loss_db"], loss, "dB")
add(F, "Fibre link margin = (Tx - Rx) - loss", "EXACT", [], FB["margin_db"], EA["tx_power_dbm"] - EA["rx_sens_dbm"] - loss, "dB")
add(F, "Distance in 30 s link loss at cruise", "EXACT", [], FB["distance_in_timeout_at_cruise_m"], EA["link_loss_timeout_s"] * v_cr, "m")
add(F, "Distance in 30 s at creep <= 50 m (doc 05 FM-CTL-006)", "EXACT", [], True, EA["link_loss_timeout_s"] * v_cp <= 50.0,
    note="%.1f m" % (EA["link_loss_timeout_s"] * v_cp))

# ==========================================================================
# 18. THREAT WARNING (doc 13 sec. 4 table; published values are the doc's)
# ==========================================================================
F = "Threat warning"
V_FPV, T_CONF, BLOOM = 30.0, 1.5, (2.0, 4.0)
axiom(F, "FPV closing speed", V_FPV, "m/s", "doc 13 sec. 4 / mast A", crosscheck=MAA["fpv_speed_ms"])
axiom(F, "confirmation + state change", T_CONF, "s", "doc 13 sec. 4 (1 s + 0.5 s)")
axiom(F, "smoke bloom time", BLOOM[0], "s (to 4 s)", "doc 13 sec. 4", note="safety-relevant; OPEN until grenade selected")
for R0, t_pub, left_pub, verdict in ((300.0, 10.0, 8.5, True), (150.0, 5.0, 3.5, None), (100.0, 3.3, 1.8, False)):
    t = R0 / V_FPV
    add(F, "Time to impact at %.0f m = R/v" % R0, "EXACT", [], t_pub, t, "s", source="doc 13 sec. 4")
    add(F, "Time left after confirmation at %.0f m" % R0, "EXACT", [], left_pub, t - T_CONF, "s", source="doc 13 sec. 4")
    lo, hi = t - T_CONF - BLOOM[1], t - T_CONF - BLOOM[0]
    rec = True if lo > 0 else (False if hi <= 0 else None)
    add(F, "Screen formed before arrival at %.0f m (yes/marginal/no)" % R0, "EXACT", [],
        {True: 1, None: 0, False: -1}[verdict], {True: 1, None: 0, False: -1}[rec], "", tol=0.0,
        source="doc 13 sec. 4", note="screen time window [%.2f, %.2f] s (1 = yes, 0 = marginal, -1 = no)" % (lo, hi))

# ==========================================================================
# 19. OVERWATCH MAST
# ==========================================================================
F = "Overwatch mast"
V = S["vehicle"]
axiom(F, "mast stroke", MAA["stroke_m"], "m", "mast A")
axiom(F, "mast-up operating wind (gust factor 1.5)", MAA["v_wind_op_ms"], "m/s", "mast A", note="safety-relevant: operating limit")
axiom(F, "Fischer26E-LE gimbal data (mass, area, optics)", MAA["gimbal_mass_kg"], "kg etc.", "mast A", note="ALL ASSUMED until owner supplies data")
axiom(F, "Johnson pixels detect / recognise", MAA["johnson_detect_px"], "px (6 px)", "mast A")
h_m = V["overall_hgt_m"]                      # cage roof: roof cameras
h_mount = V["hull_roof_m"]                    # V3: stub base on the capsule roof
h_s = h_mount + MAA["stub_m"] + MAA["stroke_m"]
axiom(F, "stub post length (capsule roof -> cage roof)", MAA["stub_m"], "m", "mast A (V3 owner decision)")
axiom(F, "mast base / tip OD (V4 owner decision)", MAA["base_od_m"] * 1000, "mm (tip %g mm)" % (MAA["tip_od_m"] * 1000), "mast A")
axiom(F, "gust tip slope limit (lower bound)", MAA["tip_slope_max_mrad"], "mrad", "mast A (V4 owner requirement)")
add(F, "Hull (capsule) roof = clearance + pan + H_ext", "EXACT", [], V["hull_roof_m"], P["ground_clearance_m"] + PAN + Hx, "m")
add(F, "Stub top = capsule roof + stub = cage roof (OAH)", "EXACT", [], MA["geometry"]["stub_top_m"], h_m, "m",
    note="stub %.2f m = standoff %.2f m" % (MAA["stub_m"], s_off))
add(F, "Sensor height = capsule roof + stub + stroke", "EXACT", [], MA["geometry"]["sensor_height_m"], h_s, "m")
vg = MAA["v_wind_op_ms"] * MAA["v_wind_gust_factor"]
q = 0.5 * MAA["rho_air"] * vg ** 2
d_mean = (MAA["base_od_m"] + MAA["tip_od_m"]) / 2
Ft = q * MAA["cd_tube"] * d_mean * MAA["stroke_m"]
Fg = q * MAA["cd_gimbal"] * MAA["gimbal_frontal_area_m2"]
Fs = q * MAA["cd_stub"] * MAA["stub_od_m"] * MAA["stub_m"]
add(F, "Gust dynamic pressure rho v^2 / 2", "EXACT", [], MA["wind"]["q_pa"], q, "Pa")
add(F, "Tube drag q Cd d L", "MODEL", ["drag"], MA["wind"]["F_tube_n"], Ft, "N")
add(F, "Stub drag q Cd d s (taken fully exposed)", "MODEL", ["drag"], MA["wind"]["F_stub_n"], Fs, "N")
sl, Ls = MAA["stub_m"], MAA["stroke_m"]
Mmb = Ft * Ls / 2 + Fg * Ls
Mb = Ft * (sl + Ls / 2) + Fg * (sl + Ls) + Fs * sl / 2


def tube_I(od, w):
    return math.pi * (od ** 4 - (od - 2 * w) ** 4) / 64


Zb = tube_I(MAA["base_od_m"], MAA["base_wall_m"]) / (MAA["base_od_m"] / 2)
Zs = tube_I(MAA["stub_od_m"], MAA["stub_wall_m"]) / (MAA["stub_od_m"] / 2)
add(F, "Moment at mast base (stub top) F_t L/2 + F_g L", "EXACT", [], MA["wind"]["M_mast_base_nm"], Mmb, "N m")
add(F, "Base moment at the capsule roof F_t (s+L/2) + F_g (s+L) + F_s s/2", "EXACT", [], MA["wind"]["M_base_nm"], Mb, "N m")
add(F, "Base stress at capsule roof M / Z (%gx%g stub)" % (MAA["stub_od_m"] * 1000, MAA["stub_wall_m"] * 1000), "MODEL",
    ["Euler-Bernoulli"], MA["wind"]["sigma_base_mpa"], Mb / Zs / 1e6, "MPa")
add(F, "Mast base section stress M_mb / Z (%gx%g)" % (MAA["base_od_m"] * 1000, MAA["base_wall_m"] * 1000), "MODEL", ["Euler-Bernoulli"],
    MA["wind"]["sigma_mast_base_mpa"], Mmb / Zb / 1e6, "MPa")
add(F, "Base utilisation sigma / 240 MPa", "MODEL", [], MA["wind"]["base_utilisation"], Mb / Zs / MAA["yield_pa"], "-")
F_body = q * 1.2 * S["cage"]["envelope_m"][0] * (h_m - P["ground_clearance_m"])
M_ot = (Ft * (h_m + Ls / 2) + Fg * h_s + Fs * (h_mount + sl / 2)
        + F_body * (P["ground_clearance_m"] + (h_m - P["ground_clearance_m"]) / 2))
_lever = P["track_centres_m"] / 2 + P["track_width_m"] / 2     # tipping edge = track outer edge (the cage overhangs the tracks)
M_rs = m_gross * g * _lever
add(F, "Tipping lever = track centres / 2 + track width / 2 (track outer edge, not half the cage-set overall width)", "EXACT", [],
    MA["stability"]["tipping_lever_m"], _lever, "m")
add(F, "Overturning safety factor M_restore / M_overturn (about the track outer edge)", "MODEL", ["rigid body"], MA["stability"]["safety_factor"],
    M_rs / M_ot, "-", note="restoring %.1f kN m vs overturning %.2f kN m; half the overall width would give %.1f" % (M_rs / 1000, M_ot / 1000,
                                                                                                                m_gross * g * V["overall_wid_m"] / 2 / M_ot))
EI_tip = MAA["E_pa"] * tube_I(MAA["tip_od_m"], MAA["tip_wall_m"])
EI_mid = MAA["E_pa"] * tube_I(d_mean, (MAA["base_wall_m"] + MAA["tip_wall_m"]) / 2)
EI_s = MAA["E_pa"] * tube_I(MAA["stub_od_m"], MAA["stub_wall_m"])
w_t = Ft / Ls
th_stub = (Fg + Ft) * sl ** 2 / (2 * EI_s) + Mmb * sl / EI_s
add(F, "Stub-top rotation V s^2/2EI_s + M s/EI_s", "MODEL", ["Euler-Bernoulli"], MA["stiffness"]["stub_top_rotation_mrad"],
    th_stub * 1000, "mrad")
meff = MAA["gimbal_mass_kg"] + 33.0 / 140.0 * m_mast_geo      # V4: mast mass from the tube geometry
for lab, EI, key in (("lower-bound EI (tip tube)", EI_tip, "low"), ("mean EI", EI_mid, "mean")):
    dlt = Fg * Ls ** 3 / (3 * EI) + w_t * Ls ** 4 / (8 * EI)
    add(F, "Mast tip deflection P L^3/3EI + w L^4/8EI, %s" % lab, "MODEL", ["Euler-Bernoulli cantilever"],
        MA["stiffness"]["tip_deflection_%s_mm" % key], dlt * 1000, "mm")
    slope = Fg * Ls ** 2 / (2 * EI) + w_t * Ls ** 3 / (6 * EI) + th_stub
    add(F, "Sensor slope P L^2/2EI + w L^3/6EI + stub rotation, %s" % lab, "MODEL", ["Euler-Bernoulli superposition"],
        MA["stiffness"]["pointing_error_%s_mrad" % key], slope * 1000, "mrad")
    # tip flexibility of the two-segment cantilever, unit force at the sensor (independent derivation:
    # unit-load method, M(x) = (L+s-x) along the stub, (L-y) along the mast)
    flex = (Ls ** 3 / (3 * EI)
            + ((Ls + sl) ** 3 - Ls ** 3) / (3 * EI_s))
    fn = math.sqrt(1 / flex / meff) / (2 * math.pi)
    add(F, "First mode sqrt(k/m_eff)/2pi, stub+mast, m_eff = M + 33/140 m, %s" % lab, "MODEL", ["Rayleigh"],
        MA["stiffness"]["fn_%s_hz" % key], fn, "Hz")
slope_low = Fg * Ls ** 2 / (2 * EI_tip) + w_t * Ls ** 3 / (6 * EI_tip) + th_stub
add(F, "Gust tip slope (lower bound) <= 25 mrad", "EXACT", ["tip_slope_max_mrad"], MA["stiffness"]["slope_ok"],
    slope_low * 1000 <= MAA["tip_slope_max_mrad"], note="%.2f mrad" % (slope_low * 1000))


def _slope_low(tw):
    EIt = MAA["E_pa"] * tube_I(MAA["tip_od_m"], tw)
    return Fg * Ls ** 2 / (2 * EIt) + w_t * Ls ** 3 / (6 * EIt) + th_stub


add(F, "Owner tip tube %gx%g: lower-bound slope (published as not meeting 25 mrad)" % (MAA["tip_od_m"] * 1000, MAA["tip_wall_owner_m"] * 1000),
    "MODEL", ["Euler-Bernoulli"], MA["owner_geometry_check"]["slope_low_mrad"], _slope_low(MAA["tip_wall_owner_m"]) * 1000, "mrad")
_steps = [round(MAA["tip_wall_owner_m"] + k * MAA["wall_step_m"], 6) for k in range(0, 20)]
_tw_req = next(tw for tw in _steps if _slope_low(tw) * 1000 <= MAA["tip_slope_max_mrad"])
add(F, "Tip wall = smallest 0.5 mm step from 2.5 mm meeting 25 mrad (OD unchanged)", "EXACT", ["wall_step_m"],
    MAA["tip_wall_m"] * 1000, _tw_req * 1000, "mm", tol=1e-9,
    note="%.1f mm gives %.2f mrad; %.1f mm gives %.2f mrad" % ((_tw_req - MAA["wall_step_m"]) * 1000, _slope_low(_tw_req - MAA["wall_step_m"]) * 1000,
                                                             _tw_req * 1000, _slope_low(_tw_req) * 1000))
_gaps = [(_secs[i][0] - 2 * _secs[i][1] - _secs[i + 1][0]) / 2 * 1000 for i in range(len(_secs) - 1)]
add(F, "Sections nest: radial gap between each section ID and the next OD > 0", "EXACT", [], True, min(_gaps) > 0,
    note="gaps %s mm" % ", ".join("%.2f" % x for x in _gaps))
ifov_eo = MAA["eo_pixel_m"] / MAA["eo_f_max_m"]
fov_eo = MAA["eo_h_px"] * ifov_eo
STB = MA["stabilisation"]
axiom(F, "gimbal stabilisation requirement: residual LOS jitter", MAA["los_jitter_req_mrad"], "mrad (base motion <= 2 Hz)",
      "mast A (V3 owner decision)", note="REQUIREMENT on the Fischer26E-LE; performance ASSUMED until T-MST-02")
add(F, "Stabilisation REQUIREMENT ratio = 25 mrad / 0.1 mrad", "EXACT", [], STB["requirement_rejection_ratio"],
    MAA["tip_slope_max_mrad"] / MAA["los_jitter_req_mrad"], "-", tol=0.0)
add(F, "Stabilisation REQUIREMENT in dB = 20 log10(250)", "EXACT", [], STB["requirement_rejection_db"],
    20 * math.log10(MAA["tip_slope_max_mrad"] / MAA["los_jitter_req_mrad"]), "dB")
add(F, "Computed gust base motion within the 250:1 requirement", "EXACT", [], STB["computed_within_requirement"],
    slope_low * 1000 / MAA["los_jitter_req_mrad"] <= MAA["tip_slope_max_mrad"] / MAA["los_jitter_req_mrad"])
add(F, "Required base-motion rejection = gust slope / 0.1 mrad", "EXACT", [], STB["required_rejection_ratio"],
    slope_low * 1000 / MAA["los_jitter_req_mrad"], "-")
add(F, "Required rejection in dB 20 log10(ratio)", "EXACT", [], STB["required_rejection_db"],
    20 * math.log10(slope_low * 1000 / MAA["los_jitter_req_mrad"]), "dB")
check(F, "Gimbal stabilisation requirement stated for the full gust slope and residual inside EO narrow half-FOV",
      STB["base_motion_mrad"] >= slope_low * 1000 - 0.01 and MAA["los_jitter_req_mrad"] / 1000 < fov_eo / 2,
      note="requirement: %.0f:1 (%.1f dB) at <= %g Hz; residual %.2f mrad = %.4f of the %.1f mrad half-FOV (%.1f IFOV)"
           % (STB["required_rejection_ratio"], STB["required_rejection_db"], MAA["stab_freq_max_hz"], MAA["los_jitter_req_mrad"],
              MAA["los_jitter_req_mrad"] / (fov_eo / 2 * 1000), fov_eo / 2 * 1000, MAA["los_jitter_req_mrad"] / (ifov_eo * 1000)))
IL = MA["interlock"]
brackets = MA["stiffness"]["fn_low_hz"] <= SP["hull_bounce_hz"] <= MA["stiffness"]["fn_mean_hz"]
add(F, "Mast mode band brackets hull bounce (coupling possible only if mast up on the move)", "EXACT", [],
    IL["mast_mode_brackets_hull_bounce"], brackets)
check(F, "Mast/hull-bounce coupling excluded: mast-up-on-move prohibited by interlock (FM-MST-022)",
      IL["mast_up_on_move_prohibited"] or not brackets,
      note="mast mode %.2f-%.2f Hz vs hull bounce %.2f Hz; interlock: %s" % (MA["stiffness"]["fn_low_hz"],
           MA["stiffness"]["fn_mean_hz"], SP["hull_bounce_hz"], IL["basis"]))

def min_alt(h, Hob, Dob, Rng):
    # line through sensor (0, h) and obstacle top (D, H): y(R) = h + (H - h) R / D; ground is the floor
    return max(0.0, h + (Hob - h) * Rng / Dob)


OBS = {"3 m embankment / shrub line at 20 m": (3.0, 20.0), "6 m hedgerow at 40 m": (6.0, 40.0), "12 m forest belt at 50 m": (12.0, 50.0)}
for c in MA["line_of_sight"]:
    Hob, Dob = OBS[c["obstacle"]]
    add(F, "LoS (similar triangles) roof, %s, R %g m" % (c["obstacle"].split(" at")[0], c["range_m"]), "EXACT", ["geometry"],
        c["roof_camera_min_alt_m"], min_alt(h_m, Hob, Dob, c["range_m"]), "m")
    add(F, "LoS (similar triangles) mast, %s, R %g m" % (c["obstacle"].split(" at")[0], c["range_m"]), "EXACT", ["geometry"],
        c["mast_min_alt_m"], min_alt(h_s, Hob, Dob, c["range_m"]), "m")
add(F, "Monotonicity: dy/dh = 1 - R/D < 0 for R > D (raising sensor lowers min visible altitude)", "EXACT", [], True,
    all(1 - c["range_m"] / OBS[c["obstacle"]][1] < 0 for c in MA["line_of_sight"]))
k_opt = math.sqrt(2 * (7.0 / 6.0) * 6371e3) / 1000          # km per sqrt(m), optical
k_rad = math.sqrt(2 * (4.0 / 3.0) * 6371e3) / 1000          # km per sqrt(m), radio
add(F, "Optical horizon constant sqrt(2 k R_e), k = 7/6 (EO/IR)", "EXACT", ["R_e 6371 km"], MA["horizon_to_50m_km"]["k_km_per_sqrt_m"], k_opt, "km/sqrt(m)")
add(F, "Radio horizon constant sqrt(2 k R_e), k = 4/3 (labelled separately)", "EXACT", ["R_e 6371 km"], MA["radio_horizon_to_50m_km"]["k_km_per_sqrt_m"], k_rad, "km/sqrt(m)")
add(F, "Optical horizon roof camera to 50 m target", "MODEL", ["7/6 earth"], MA["horizon_to_50m_km"]["roof"], k_opt * (math.sqrt(h_m) + math.sqrt(50)), "km")
add(F, "Optical horizon mast to 50 m target", "MODEL", ["7/6 earth"], MA["horizon_to_50m_km"]["mast"], k_opt * (math.sqrt(h_s) + math.sqrt(50)), "km")
add(F, "Radio horizon mast to 50 m target", "MODEL", ["4/3 earth"], MA["radio_horizon_to_50m_km"]["mast"], k_rad * (math.sqrt(h_s) + math.sqrt(50)), "km")
ifov_ir = MAA["ir_pixel_m"] / MAA["ir_f_m"]
dcrit = MAA["fpv_critical_dim_m"]
SN = MA["sensor"]
add(F, "Johnson detection EO R = d / (n IFOV)", "MODEL", ["Johnson"], SN["R_detect_eo_m"], dcrit / (MAA["johnson_detect_px"] * ifov_eo), "m",
    note="geometric only: no atmosphere, contrast, MTF or clutter")
add(F, "Johnson recognition EO", "MODEL", ["Johnson"], SN["R_recog_eo_m"], dcrit / (MAA["johnson_recog_px"] * ifov_eo), "m")
add(F, "Johnson detection IR", "MODEL", ["Johnson"], SN["R_detect_ir_m"], dcrit / (MAA["johnson_detect_px"] * ifov_ir), "m")
add(F, "Johnson recognition IR", "MODEL", ["Johnson"], SN["R_recog_ir_m"], dcrit / (MAA["johnson_recog_px"] * ifov_ir), "m")
add(F, "EO narrow FOV = N IFOV", "EXACT", [], SN["fov_eo_narrow_deg"], math.degrees(fov_eo), "deg")
add(F, "EO narrow FOV covers +/-5 deg radar cue", "EXACT", [], SN["eo_narrow_fov_covers_radar_cue"], math.degrees(fov_eo) >= 2 * MAA["radar_bearing_err_deg"])
add(F, "IR FOV covers +/-5 deg radar cue", "EXACT", [], SN["ir_fov_covers_radar_cue"], math.degrees(MAA["ir_h_px"] * ifov_ir) >= 2 * MAA["radar_bearing_err_deg"])
for case in MA["timeline"]["cases"]:
    R0 = case["detect_range_m"]
    add(F, "Cue-to-confirm: time left after 180 deg slew at %.0f m" % R0, "EXACT", ["slew 60 deg/s"], case["after_worst_slew_s"],
        R0 / MAA["fpv_speed_ms"] - 180.0 / MAA["gimbal_slew_dps"], "s")
axiom(F, "mast raise time (REQUIREMENT on the drive, not measured)", MAA["raise_time_s"], "s", "mast A (V4 owner decision)")
add(F, "Raise+lower energy %g W x 2 x %g s" % (MAA["drive_w"], MAA["raise_time_s"]), "EXACT", [], MA["energy"]["raise_lower_wh"],
    MAA["drive_w"] * 2 * MAA["raise_time_s"] / 3600, "Wh")
_sec_kg = [MAA["collar_factor"] * MAA["rho_al"] * MAA["section_len_m"] * _ann(od, w) for od, w in _secs]
_work = sum(m * g * k * Ls / (len(_secs) - 1) for k, m in enumerate(_sec_kg)) + MAA["gimbal_mass_kg"] * g * Ls
add(F, "Lift work: section k rises k x stroke/4, gimbal full stroke", "EXACT", [], MA["energy"]["lift_work_j"], _work, "J")
add(F, "Drive input covers lift power at the 10 s requirement: W / t / eta <= drive_w", "MODEL", ["drive_eff"],
    MA["energy"]["drive_covers_lift"], _work / MAA["raise_time_s"] / MAA["drive_eff"] <= MAA["drive_w"],
    note="%.1f W vs %.0f W" % (_work / MAA["raise_time_s"] / MAA["drive_eff"], MAA["drive_w"]))

# ==========================================================================
# 20. WINCH AND TOW
# ==========================================================================
F = "Winch and tow"
WM = ST["chassis"]["mobility"]
axiom(F, "bog drag coefficient", SA["bog_drag_coeff"], "x W", "structural A", note="safety-relevant; open literature worst case")
pull = SA["winch_line_pull_t"] * g
add(F, "Line pull 2 t x g", "EXACT", [], WM["winch"]["line_pull_kn"], pull, "kN")
add(F, "Bog drag 0.6 W", "MODEL", ["bog_drag_coeff"], WM["winch"]["bog_drag_kn_assumed"], SA["bog_drag_coeff"] * mg_N / 1000, "kN")
add(F, "Single line pull >= bog drag", "EXACT", [], WM["winch"]["single_line_sufficient"], pull >= SA["bog_drag_coeff"] * mg_N / 1000,
    note="ratio %.2f" % (pull / (SA["bog_drag_coeff"] * mg_N / 1000)))
add(F, "Rope MBL minimum = ceil(2 x line pull) (a minimum rounds UP)", "EXACT", [], WM["winch"]["rope_mbl_min_kn"],
    math.ceil(2 * pull), "kN", tol=0.0, note="2 x %.2f = %.2f kN" % (pull, 2 * pull))
add(F, "Tow eye rating 2 W each", "EXACT", ["tow_eye_factor"], WM["tow_eyes"]["design_kn_each"], SA["tow_eye_factor"] * mg_N / 1000, "kN")
add(F, "Winch 24 V current 4500 W / 24 V", "EXACT", [], EL["power_budget_w"]["winch_24v_peak_a"], EA["winch_motor_w_at_rated_pull"] / P["aux_bus_v"], "A")

# ==========================================================================
# 21. TRANSPORT
# ==========================================================================
F = "Transport"
TR = EL["transport"]
axiom(F, "20 ft container door W x H", EA["c20_door_m"][0], "m (x 2.280 m)", "ISO 668 via electrical A")
OAL, OAW, OAH = Lc + OVERHANG, max(Wc, P["track_centres_m"] + P["track_width_m"]), P["ground_clearance_m"] + PAN + Hx + s_off
add(F, "Overall length cage + overhang", "EXACT", [], V["overall_len_m"], OAL, "m")
add(F, "Overall width max(cage, centres + track)", "EXACT", [], V["overall_wid_m"], OAW, "m")
add(F, "Overall height clearance + pan + capsule + standoff", "EXACT", [], V["overall_hgt_m"], OAH, "m")
ci, cd = EA["c20_internal_m"], EA["c20_door_m"]
add(F, "Fits 20 ft container: L <= 5.898, W <= 2.340, H <= 2.280 (vehicle, mast stowed allowance excluded)", "EXACT", [],
    TR["fits_20ft"], OAL <= ci[0] and OAW <= cd[0] and OAH <= cd[1])
add(F, "Door-height clearance 2.280 - OAH", "EXACT", [], TR["clearance_m"]["door_height"], cd[1] - OAH, "m")
stow = EA["mast_stow_allowance_m"]
add(F, "Fits with the %.0f mm stowed-mast allowance (FM-ICD-038)" % (stow * 1000), "EXACT", [], TR["fits_20ft_with_stowed_mast"],
    OAH + stow <= cd[1], note="clearance %.3f m" % (cd[1] - OAH - stow))
check(F, "Container transport rule: mast kit removed (FM-ICD-038); vehicle alone OAH <= 2.280 m", OAH <= cd[1],
      note="vehicle %.3f m, clearance %.0f mm; with mast stowed %.3f m would exceed the door by %.0f mm, "
           "so the mast kit (tilt base on 4x M10, %.1f kg incl. stub) is removed and crated for container transport"
           % (OAH, 1000 * (cd[1] - OAH), OAH + stow, 1000 * (OAH + stow - cd[1]), P["m_mast_kit"] + P["m_mast_stub_kg"]))
add(F, "Two vehicles end to end do not fit", "EXACT", [], TR["two_vehicles_end_to_end"], 2 * OAL <= ci[0])

# ==========================================================================
# 22. CAPSULE STIFFENERS (V3 side walls; V4 roof, front end wall, explicit mass) AND BATTERY PACKAGING
# ==========================================================================
F = "Capsule stiffeners"
STF = ST["capsule"]["side_wall_stiffener"]
sp = STF["spec"]
tw_ = P["wall_steel_mm"]
fl_w = sp["eff_flange_t_widths"] * tw_
_parts = [(fl_w * tw_, tw_ / 2, fl_w * tw_ ** 3 / 12),
          (sp["web_h_mm"] * sp["web_t_mm"], tw_ + sp["web_h_mm"] / 2, sp["web_t_mm"] * sp["web_h_mm"] ** 3 / 12),
          (sp["out_flange_w_mm"] * sp["out_flange_t_mm"], tw_ + sp["web_h_mm"] + sp["out_flange_t_mm"] / 2,
           sp["out_flange_w_mm"] * sp["out_flange_t_mm"] ** 3 / 12)]
_A = sum(a for a, _, _ in _parts)
_yc = sum(a * y for a, y, _ in _parts) / _A
_I = sum(i0 + a * (y - _yc) ** 2 for a, y, i0 in _parts)
_c = max(_yc, tw_ + sp["web_h_mm"] + sp["out_flange_t_mm"] - _yc)
add(F, "T-section second moment I = sum(I0 + A d^2) about the composite centroid", "EXACT",
    ["web 130x6", "flange 70x8", "plate 40t x t"], STF["I_mm4"], _I, "mm^4")
add(F, "Section modulus Z_min = I / c_max", "EXACT", [], STF["Z_min_mm3"], _I / _c, "mm^3")
H_ = P["cap_hgt"]; L_ = P["cap_len"]
trib = max(H_ / 2, ((H_ - 0.65) / 2 + 0.65) / 2)
w_ = SA["side_overpressure_kpa"] * 1e3 * trib
M_ = w_ * L_ ** 2 / 12
add(F, "Line load w = q x governing tributary height (right wall 0.5 m; left 0.4125 m)", "EXACT", [], STF["line_load_kn_per_m"], w_ / 1e3, "kN/m")
add(F, "Fixed-fixed end moment M = w L^2 / 12", "EXACT", [], STF["M_end_knm"], M_ / 1e3, "kN.m")
sig_dlf = M_ / (_I / _c * 1e-9) / 1e6 * SA["dynamic_load_factor"]
add(F, "Stiffener stress with DLF 2: sigma = 2 M / Z", "MODEL", ["dynamic_load_factor"], STF["sigma_dlf_mpa"], sig_dlf, "MPa",
    note="Euler-Bernoulli, ends fixed at the end walls")
check(F, "Side-wall stiffener utilisation with DLF 2 <= 0.8 (S355)", sig_dlf / sp["fy_mpa"] <= 0.8, note="%.2f" % (sig_dlf / sp["fy_mpa"]))
add(F, "Side-wall stiffener web shear utilisation 2 (wL/2)/(h t_w) / (fy/sqrt3)", "MODEL", [], STF["util_shear_dlf"],
    2 * w_ * L_ / 2 / (sp["web_h_mm"] * sp["web_t_mm"] * 1e-6) / 1e6 / (sp["fy_mpa"] / math.sqrt(3)), "-")
m_st = ((3 * L_ + 2 * 0.65) * (sp["web_h_mm"] * sp["web_t_mm"] + sp["out_flange_w_mm"] * sp["out_flange_t_mm"]) * 1e-6 * P["steel_density"]
        + _n_br * _br_each)
add(F, "Side-wall stiffener mass (3 x 2.5 m + 2 x 0.65 m hatch verticals) x A x rho + %d tripping brackets" % _n_br, "EXACT", [],
    STF["mass_kg_total"], m_st, "kg")


# ---- V4: roof and front end-wall stiffeners, independent section properties and catalogue search ----
def tee(web, fl, tp):
    """(I, Z_min) of web + outer flange on a 40 t plate flange: parallel-axis theorem about the composite centroid."""
    bp = 40 * tp
    comps = [(bp * tp, tp / 2, bp * tp ** 3 / 12),
             (web[0] * web[1], tp + web[0] / 2, web[1] * web[0] ** 3 / 12),
             (fl[0] * fl[1], tp + web[0] + fl[1] / 2, fl[0] * fl[1] ** 3 / 12)]
    a_t = sum(c[0] for c in comps)
    y_c = sum(c[0] * c[1] for c in comps) / a_t
    I_t = sum(c[2] + c[0] * (c[1] - y_c) ** 2 for c in comps)
    return I_t, I_t / max(y_c, tp + web[0] + fl[1] - y_c)


def tee_util(web, fl, tp, span, trib, q_kpa):
    I_t, Z_t = tee(web, fl, tp)
    wl = q_kpa * 1e3 * trib
    sb = SA["dynamic_load_factor"] * wl * span ** 2 / 12 / (Z_t * 1e-9) / 1e6
    ts = SA["dynamic_load_factor"] * wl * span / 2 / (web[0] * web[1] * 1e-6) / 1e6
    return I_t, Z_t, wl, sb, ts, max(sb / SA["s355_fy_mpa"], ts / (SA["s355_fy_mpa"] / math.sqrt(3)))


def lightest(tp, span, trib, q_kpa):
    """Brute-force over the published catalogue, ordered by (area, depth, h, t_w, b_f, t_f)."""
    e_ = math.sqrt(235.0 / SA["s355_fy_mpa"])
    cands = []
    for h in SA["stiff_cat_web_h_mm"]:
        for tw_c in SA["stiff_cat_t_mm"]:
            for bf in SA["stiff_cat_flange_w_mm"]:
                for tf in SA["stiff_cat_t_mm"]:
                    if h / tw_c <= SA["stiff_web_h_over_t_max"] and (bf - tw_c) / 2 / tf <= SA["stiff_flange_outstand_eps"] * e_ \
                            and tee_util([h, tw_c], [bf, tf], tp, span, trib, q_kpa)[5] <= SA["stiffener_util_max"]:
                        cands.append((h * tw_c + bf * tf, h + tf, h, tw_c, bf, tf))
    c = min(cands)
    return [float(c[2]), c[3]], [c[4], c[5]]


axiom(F, "stiffener utilisation limit / roof-field utilisation limit", SA["stiffener_util_max"], "(roof field %.1f)" % SA["roof_field_util_max"],
      "structural A (V4 owner rules)")
axiom(F, "stiffener catalogue: web h 40-200 mm step 5, t 4-10 mm, flange 30-100 mm, h/t <= 30, outstand <= 9 eps",
      SA["stiff_web_h_over_t_max"], "", "structural A")
RS, FS = ST["capsule"]["roof_stiffener"], ST["capsule"]["front_end_wall_stiffener"]


def roof_field_chk(n):
    a_, b_ = max(W, L_ / (n + 1)), min(W, L_ / (n + 1))
    be_, al_ = roark_coeffs(a_, b_)
    t_ = P["roof_steel_mm"] / 1000
    q_ = SA["roof_overpressure_kpa"] * 1e3
    return (SA["dynamic_load_factor"] * be_ * q_ * b_ ** 2 / t_ ** 2 / 1e6 / SA["armox600_yield_mpa"],
            al_ * q_ * b_ ** 4 / (E_st * t_ ** 3) / t_)


n_roof_qs = next(n for n in range(20) if roof_field_chk(n)[0] <= SA["roof_field_util_max"] and roof_field_chk(n)[1] <= SA["plate_w_over_t_ideal"])
add(F, "Roof: smallest equal-spaced transverse count with field util <= 0.5 (DLF 2) and w/t <= 0.5 (quasi-static rule)", "MODEL",
    ["Roark 8a"], RS["n_quasi_static"], n_roof_qs, "-", tol=0.0)
axiom(F, "roof stiffener count from the blast decision (V5 FOLLOW-UP option iii)", P["roof_stiff_n_blast"], "-", "params.roof_stiff_n_blast")
n_roof = max(n_roof_qs, P["roof_stiff_n_blast"])
add(F, "Roof stiffener count = max(quasi-static rule, blast decision)", "EXACT", [],
    RS["n"], n_roof, "-", tol=0.0,
    note="n=%d: util %.2f, w/t %.2f; n=%d: util %.2f, w/t %.2f" % (n_roof - 1, roof_field_chk(n_roof - 1)[0], roof_field_chk(n_roof - 1)[1],
                                                                   n_roof, roof_field_chk(n_roof)[0], roof_field_chk(n_roof)[1]))
add(F, "calc.py roof_stiff_n equals the required count", "EXACT", [], P["roof_stiff_n"], n_roof, "-", tol=0.0)
for lab, ST_, tp, trib, q_, pw, pf in (("Roof", RS, P["roof_steel_mm"], L_ / (n_roof + 1), SA["roof_overpressure_kpa"],
                                        P["roof_stiff_web"], P["roof_stiff_flange"]),
                                       ("Front end wall", FS, P["wall_steel_mm"], H_ / 2, SA["side_overpressure_kpa"],
                                        P["front_stiff_web"], P["front_stiff_flange"])):
    I_t, Z_t, wl, sb, ts, ut = tee_util(pw, pf, tp, W, trib, q_)
    add(F, "%s stiffener I (web %gx%g, flange %gx%g, plate 40t)" % (lab, pw[0], pw[1], pf[0], pf[1]), "EXACT", ["parallel axis"],
        ST_["I_mm4"], I_t, "mm^4")
    add(F, "%s stiffener Z_min" % lab, "EXACT", [], ST_["Z_min_mm3"], Z_t, "mm^3")
    add(F, "%s stiffener line load q x tributary" % lab, "EXACT", [], ST_["line_load_kn_per_m"], wl / 1e3, "kN/m")
    add(F, "%s stiffener end moment w W^2/12 (fixed-fixed over 0.90 m)" % lab, "EXACT", [], ST_["M_end_knm"], wl * W ** 2 / 12 / 1e3, "kN.m")
    add(F, "%s stiffener bending stress 2 M / Z" % lab, "MODEL", ["Euler-Bernoulli"], ST_["sigma_dlf_mpa"], sb, "MPa")
    add(F, "%s stiffener web shear 2 (w W/2) / (h t_w)" % lab, "MODEL", [], ST_["tau_dlf_mpa"], ts, "MPa")
    add(F, "%s stiffener utilisation max(bending, shear) <= 0.8" % lab, "MODEL", [], ST_["util_dlf"], ut, "-", tol=0.0015)
    lw, lf = lightest(tp, W, trib, q_)
    add(F, "%s stiffener is the lightest compliant catalogue T (web)" % lab, "MODEL", ["catalogue search"], True,
        lw == pw and lf == pf, note="search: web %s, flange %s; calc.py: web %s, flange %s" % (lw, lf, pw, pf))
    add(F, "%s stiffener mass n x 0.90 m x A x rho" % lab, "EXACT", [], ST_["mass_kg"],
        ST_["n"] * W * (pw[0] * pw[1] + pf[0] * pf[1]) * 1e-6 * rho, "kg")
    _so = P["cage_standoff_roof_m"] if lab == "Roof" else P["cage_standoff_end_m"]
    add(F, "%s stiffener clear standoff to the cage = %.0f - depth" % (lab, _so * 1000), "EXACT", [], ST_["clear_standoff_to_flange_mm"],
        _so * 1000 - (pw[0] + pf[1]), "mm")
SM = ST["capsule"]["stiffener_mass"]
add(F, "structural.py stiffener masses close on the calc.py BOM line", "EXACT", [], SM["total_kg"], m_stf, "kg")

SFA = ST["capsule"]["structure_factor_allocation"]
add(F, "Structure-factor allowance (%g - 1) x (steel + liner)" % P["structure_factor"], "EXACT", [], SFA["allowance_kg"],
    (P["structure_factor"] - 1) * SFA["bare_steel_plus_liner_kg"], "kg")
add(F, "Allowance remaining after welds 10 kg + door frame/hinges/latches 15 kg", "EXACT", [], SFA["remaining_kg"],
    (P["structure_factor"] - 1) * SFA["bare_steel_plus_liner_kg"] - 10.0 - 15.0, "kg")
add(F, "Allocation closes: remaining >= 0", "EXACT", [], SFA["closes"],
    (P["structure_factor"] - 1) * SFA["bare_steel_plus_liner_kg"] - 25.0 >= 0)
check(F, "Structure-factor allocation closes without drawing on the gross margin",
      (P["structure_factor"] - 1) * SFA["bare_steel_plus_liner_kg"] - 25.0 >= 0,
      note="remaining %.1f kg of %.1f kg allowance" % ((P["structure_factor"] - 1) * SFA["bare_steel_plus_liner_kg"] - 25.0,
                                                       (P["structure_factor"] - 1) * SFA["bare_steel_plus_liner_kg"]))

# ---- V4b: hatch-frame L stiffeners, local buckling and tripping (independent recomputation) ----
HL = ST["capsule"]["hatch_L_stiffeners"]
_hw, _tw = P["side_stiff_web"]
_bf, _tf = P["side_stiff_flange"]
_rt = math.sqrt(SA["steel_E_gpa"] * 1000 / SA["s355_fy_mpa"])
axiom(F, "L stiffener proportion limits k_flange / k_web (DNV-RP-C201 type, approximate)", SA["L_flange_outstand_k"],
      "sqrt(E/fy) (web %g)" % SA["L_web_slenderness_k"], "structural A (V4b owner rule)")
axiom(F, "tripping bracket spacing limit", P["tripping_spacing_max_m"], "m", "params.tripping_spacing_max_m (V4b owner rule)")
# angle: I about the wall-parallel axis by parallel-axis theorem; the flange's lateral offset does not enter
_Il = sum(i0 + a * (y - _yc) ** 2 for a, y, i0 in _parts)
add(F, "Hatch L stiffener area = web + flange = T area", "EXACT", [], HL["area_mm2"], _hw * _tw + _bf * _tf, "mm2", tol=0.0)
add(F, "Hatch L stiffener I about the wall-parallel axis = T value (flange offset does not enter)", "EXACT", ["parallel axis"],
    HL["I_mm4"], _Il, "mm^4")
add(F, "L and T have the same area and I", "EXACT", [], HL["same_area_and_I_as_T"], abs(_Il - _I) < 1e-6 * _I)
add(F, "sqrt(E / fy) for S355", "EXACT", [], HL["E_over_fy_sqrt"], _rt, "-")
add(F, "Flange outstand b_f / t_f", "EXACT", [], HL["flange_outstand_ratio"], _bf / _tf, "-")
add(F, "Flange outstand limit 0.4 sqrt(E/fy)", "EXACT", [], HL["flange_outstand_limit"], SA["L_flange_outstand_k"] * _rt, "-")
add(F, "Flange outstand utilisation", "EXACT", [], HL["flange_outstand_util"], _bf / _tf / (SA["L_flange_outstand_k"] * _rt), "-")
add(F, "Web slenderness h_w / t_w", "EXACT", [], HL["web_slenderness_ratio"], _hw / _tw, "-")
add(F, "Web slenderness limit 1.35 sqrt(E/fy)", "EXACT", [], HL["web_slenderness_limit"], SA["L_web_slenderness_k"] * _rt, "-")
add(F, "Web slenderness utilisation", "EXACT", [], HL["web_slenderness_util"], _hw / _tw / (SA["L_web_slenderness_k"] * _rt), "-")
add(F, "Flange outstand within limit", "EXACT", [], HL["flange_outstand_ok"], _bf / _tf <= SA["L_flange_outstand_k"] * _rt)
add(F, "Web slenderness within limit", "EXACT", [], HL["web_slenderness_ok"], _hw / _tw <= SA["L_web_slenderness_k"] * _rt)
_e = _bf * _tf * (_bf - _tw) / 2 / (_hw * _tw + _bf * _tf)
add(F, "Angle centroid offset from the web mid-plane (shear centre at web/flange junction -> twist)", "EXACT", [],
    HL["centroid_offset_from_web_mm"], _e, "mm")
_sp = P["cap_len"] / (P["tripping_brackets_per_stiff"] + 1)
add(F, "Tripping bracket spacing = cell length / (4 + 1)", "EXACT", [], HL["tripping_spacing_m"], _sp, "m")
add(F, "Tripping brackets total on the hatch L stiffeners", "EXACT", [], HL["tripping_brackets_total"], _n_br, "-", tol=0.0)
add(F, "Tripping bracket each (structural.py) = calc.py value", "EXACT", [], HL["tripping_bracket_each_kg"], _br_each, "kg")
add(F, "Tripping spacing within limit", "EXACT", [], HL["tripping_spacing_ok"], _sp <= P["tripping_spacing_max_m"])
check(F, "Hatch L stiffener local buckling: flange b_f/t_f <= 0.4 sqrt(E/fy) and web h_w/t_w <= 1.35 sqrt(E/fy) (approx.)",
      _bf / _tf <= SA["L_flange_outstand_k"] * _rt and _hw / _tw <= SA["L_web_slenderness_k"] * _rt,
      note="flange %.2f vs %.2f (util %.3f); web %.2f vs %.2f (util %.3f)" % (_bf / _tf, SA["L_flange_outstand_k"] * _rt,
           _bf / _tf / (SA["L_flange_outstand_k"] * _rt), _hw / _tw, SA["L_web_slenderness_k"] * _rt, _hw / _tw / (SA["L_web_slenderness_k"] * _rt)))
check(F, "Hatch L stiffener tripping: bracket spacing <= %.2f m (horizontals) and unbraced verticals <= %.2f m"
      % (P["tripping_spacing_max_m"], P["tripping_spacing_max_m"]),
      _sp <= P["tripping_spacing_max_m"] and P["side_hatch_h_m"] <= P["tripping_spacing_max_m"],
      note="horizontals %.2f m (4 brackets each); verticals %.2f m between sill and head" % (_sp, P["side_hatch_h_m"]))

F = "Battery packaging"
BP = S["battery_packaging"]
t_wall_ = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
V_u = P["bay_under_n"] * P["bay_under_w_m"] * P["bay_under_h_m"] * ((L_ + 2 * t_wall_) - 0.400) * 1000
V_f = P["bay_rear_l_m"] * P["bay_rear_w_m"] * P["bay_rear_h_m"] * 1000
axiom(F, "pack-level volumetric energy density lower bound", P["pack_wh_per_l_min"], "Wh/L", "params.pack_wh_per_l_min (ASSUMED)")
add(F, "Under-floor bay volume 2 x 0.24 x 0.12 x (capsule ext length - 0.4)", "EXACT", [], BP["under_floor_bays_l"], V_u, "L")
add(F, "Rear bay volume %g x %g x %g" % (P["bay_rear_l_m"], P["bay_rear_w_m"], P["bay_rear_h_m"]), "EXACT", [], BP["rear_bay_l"], V_f, "L")
Ep = S["battery"]["pack_kwh"] * 1000
add(F, "Required density, under-floor bays only", "EXACT", [], BP["required_wh_per_l_under_floor_only"], Ep / V_u, "Wh/L")
add(F, "Required density with the rear bay", "EXACT", [], BP["required_wh_per_l_with_rear_bay"], Ep / (V_u + V_f), "Wh/L")
add(F, "Rear bay box mass in battery_packaging = BOM line", "EXACT", [], BP["rear_bay_box"]["mass_kg"], BOMD["Rear battery bay box"], "kg", tol=0.0)
check(F, "Pack fits: required density with rear bay <= assumed lower bound", Ep / (V_u + V_f) <= P["pack_wh_per_l_min"],
      note="%.0f <= %.0f Wh/L; under-floor alone would need %.0f Wh/L" % (Ep / (V_u + V_f), P["pack_wh_per_l_min"], Ep / V_u))

# ==========================================================================
# FE CROSS-CHECK (plate_fe.py, linear-elastic, scikit-fem Argyris / numpy BFS fallback)
# ==========================================================================
F = "Plate FE cross-check"
_fe_path = os.path.join(HERE, "plate_fe.json")
if os.path.exists(_fe_path):
    FE = json.load(open(_fe_path))
    _rows = FE.get("panels") or FE.get("results") or []
    design = [r for r in _rows if "comparison only" not in r["panel"]]
    # V4b fix: the errors are published as w_error_pct / edge_moment_error_pct / centre_moment_error_pct per engine
    # (the old check looked for an "error_pct" dict that plate_fe.json never had, so it always reported OK)
    _vk = ("w_error_pct", "edge_moment_error_pct", "centre_moment_error_pct")
    _val = FE.get("validation") or []
    _errs = [(v.get("engine", "?"), k, v.get(k)) for v in _val for k in _vk]
    check(F, "FE validates against Timoshenko clamped square plate within 1 % (w, edge and centre moment, every engine)",
          bool(_val) and all(e is not None and abs(e) <= 1.0 for _, _, e in _errs),
          note="; ".join("%s %s %+.2f %%" % (eng.split(" ")[0], k.replace("_error_pct", ""), e) for eng, k, e in _errs if e is not None)
               or "no validation errors found in plate_fe.json")
    check(F, "Every published plate result agrees with FE within 10 %", all(r["verdict"] == "PASS" for r in _rows),
          note="%d panels" % len(_rows))
    check(F, "Every design plate field is within small-deflection validity (w/t <= 1.0)", all(r["w_over_t"] <= 1.0 for r in design),
          note="max w/t %.2f" % max(r["w_over_t"] for r in design))
    # FINAL ENGINEERING PASS: local hull checks (owner decisions 1 and 2)
    F = "Hull local checks (FE)"
    TB_ = FE.get("tow_base") or {}
    check(F, "Hull rear end plate at the tow-frame tie bases (backing + chord): every check <= 0.8 (plate_fe.json tow_base)",
          bool(TB_.get("ok")) and TB_["util_max"] <= 0.8 + 1e-9, note="max %.3f" % TB_.get("util_max", 9.9))
    if TB_.get("ok"):
        _al = lambda t_: 0.8 * (355.0 if t_ <= 16 else (345.0 if t_ <= 40 else 335.0)) / 1.5
        add(F, "Backing utilisation = FE von Mises (h = 4 mm) / (0.8 fy(t) / 1.5) x 0.8", "EXACT", [], TB_["utils"]["backing"],
            TB_["vm_backing_mpa"]["h4"] / _al(TB_["backing_t_mm"]) * 0.8, "-", tol=6e-4)
        add(F, "6 mm end-plate utilisation = FE von Mises / allowable x 0.8", "EXACT", [], TB_["utils"]["end_plate_6mm"],
            TB_["vm_end_plate_6mm_mpa"]["h4"] / _al(6.0) * 0.8, "-", tol=6e-4)
        _fu, _bw, _g2 = 470.0, 0.9, 1.25
        _wu = lambda sig, tau=0.0: max(math.sqrt((sig / math.sqrt(2)) ** 2 + 3 * ((sig / math.sqrt(2)) ** 2 + tau ** 2)) / (_fu / (_bw * _g2)),
                                       (sig / math.sqrt(2)) / (0.9 * _fu / _g2))
        _R = TB_["reactions_n"]; _thr = TB_["weld_throats_mm"]; _gm = TB_["geometry"]
        add(F, "Backing-to-V-plate double fillet: V-edge reaction / (2 a L)", "MODEL", ["EN 1993-1-8 4.5.3.2"], TB_["utils"]["backing_to_V_plate"],
            _wu(_R["V_edge_backing"] / (2 * _thr["backing_to_V_plate"] * _gm["L_V_mm"])), "-", tol=6e-4)
        add(F, "Backing-to-side-strip double fillet: side-edge reaction / (2 a h)", "MODEL", ["EN 1993-1-8 4.5.3.2"], TB_["utils"]["backing_to_side_strip"],
            _wu(_R["side_edge"] / (2 * _thr["backing_to_side_strip"] * _gm["h_side_mm"])), "-", tol=6e-4)
        add(F, "Chord ends to the side strips: longitudinal shear end reaction / (2 a b)", "MODEL", ["EN 1993-1-8 4.5.3.2"],
            TB_["utils"]["chord_end_to_side_strip"], _wu(0.0, _R["chord_end"] / (2 * _thr["chord_end_to_side_strip"] * TB_["chord_mm"][0])), "-", tol=6e-4)
        add(F, "Side-strip end axial: (side-edge + chord-end reactions) / (80 x 6) / (fy / 1.5)", "MODEL", [], TB_["utils"]["side_strip_end_axial"],
            (_R["side_edge"] + _R["chord_end"]) / (P["pan_side_drop_m"] * 1000 * P["pan_t_mm"]) / (355.0 / 1.5), "-", tol=6e-4)
        _bc, _tc = TB_["chord_mm"]
        _uc = math.sqrt((_R["chord_moment_nmm"] / (_tc * _bc ** 2 / 6)) ** 2 + 3 * (1.5 * _R["chord_end"] / (_tc * _bc)) ** 2) / _al(_tc) * 0.8
        add(F, "Top chord in-plane bending + shear (simply supported between the side strips)", "MODEL", ["beam"], TB_["utils"]["chord"], _uc, "-", tol=6e-4)
        add(F, "calc.py backing / chord inputs = the plate_fe selection", "EXACT", [], True,
            P["tow_base_backing_t_mm"] == TB_["backing_t_mm"] and [float(v) for v in P["tow_base_chord_mm"]] == [float(v) for v in TB_["chord_mm"]])
        add(F, "Tie-base spring stiffness input <= the FE stiffness (rounded down to 100 kNm/rad)", "EXACT", [], True,
            P["tow_rear_base_k_knm_rad"] <= TB_["k_base_design_knm_rad"] + 1e-9 and TB_["k_base_design_knm_rad"] - P["tow_rear_base_k_knm_rad"] < 100)
        add(F, "Backing FE: refinement h 6 -> 4 mm changes the backing stress by less than 10 %", "EXACT", [], True,
            abs(TB_["vm_backing_mpa"]["h4"] - TB_["vm_backing_mpa"]["h6"]) <= 0.10 * TB_["vm_backing_mpa"]["h4"],
            note="h8 / h6 / h4: %s MPa" % TB_["vm_backing_mpa"])
        add(F, "Tow-base FE equilibrium: support forces = applied load (relative error < 1e-3)", "EXACT", [], True, TB_["equilibrium_max_rel_error"] < 1e-3)
    MS_ = FE.get("module_mount_seats") or {}
    _r0 = (MS_.get("rows") or [{}])[0]
    if MS_:
        add(F, "V-plate seat utilisation without hard points (reference, no doubler) = FE von Mises / (0.8 x 355 / 1.5) x 0.8", "EXACT", [], _r0["util_v_plate"],
            _r0["vm_v_plate_mpa"] / (0.8 * 355.0 / 1.5) * 0.8, "-", tol=6e-4)
    HPF_ = FE.get("hull_hard_points") or {}
    _hp_ok = bool(HPF_.get("ok"))
    if _hp_ok:
        _alw = lambda t_: (355.0 if t_ <= 16 else (345.0 if t_ <= 40 else 335.0)) / 1.5
        _ht = HPF_["t_mm"]
        add(F, "calc.py hard-point thicknesses (top, web, bulkhead, block, end liner) = the plate_fe.py selection", "EXACT", [], True,
            all(abs(P["hp_%s_t_mm" % k_] - _ht[k_]) < 1e-9 for k_ in ("top", "web", "bulkhead", "block", "liner")))
        _cps = HPF_["counts_per_side"]
        add(F, "calc.py hard-point counts per side (bulkheads, in the liner zones, lined blocks) = the station-derived counts (plate_fe.py)", "EXACT", [], True,
            (P["hp_bulkheads_per_side"], P["hp_bulkheads_lined_per_side"], P["hp_blocks_lined_per_side"]) == (_cps["bulkheads"], _cps["bulkheads_lined"], _cps["blocks_lined"]))
        _nsep = sum(len([b_ for b_ in pl_ if abs(b_ - HPF_["geometry"]["x_mm"][0]) > 0.06 and abs(b_ - HPF_["geometry"]["x_mm"][1]) > 0.06])
                    for pl_ in HPF_["geometry"]["bulkhead_planes_x_mm"])
        add(F, "Bulkheads per side = bulkhead planes not at an end support (plate_fe.json geometry)", "EXACT", [], _cps["bulkheads"], _nsep, "-", tol=0.0)
        if _ht["liner"] > 0:
            add(F, "calc.py end-liner lengths = end support to the end station's inner bulkhead (plate_fe.py)", "EXACT", [], True,
                all(abs(a_ - b_) < 6e-4 for a_, b_ in zip(P["hp_liner_len_m"], HPF_["liner"]["len_m"])))
            add(F, "Front end-liner zone = front station cell aft face - t_bh .. front end plate", "EXACT", [], HPF_["liner"]["x_front_mm"][0],
                HPF_["geometry"]["cells_x_mm"][0][0] - _ht["bulkhead"], "mm", tol=0.6)
        add(F, "Hard-point mass in plate_fe.json = chassis line hull_hard_points", "EXACT", [], HPF_["mass_kg"], CHL["hull_hard_points"]["mass_kg"], "kg", tol=2e-3)
        _VP = HPF_["v_plate"]
        add(F, "V plate (D-49) combined utilisation = max over x bins of (box-wall von Mises + local FE von Mises) / (355 / 1.5)", "EXACT", [],
            _VP["combined_util"], max(_VP["combined_per_bin_mpa"]) / _alw(6.0), "-", tol=6e-4)
        add(F, "V plate local utilisation = local FE von Mises (h = 4 mm) / (355 / 1.5)", "EXACT", [], _VP["util_local_only"],
            _VP["local_fe_mpa"]["h4"] / _alw(6.0), "-", tol=6e-4)
        add(F, "V-plate combined >= its local and its box-wall parts (superposition bound)", "EXACT", [], True,
            max(_VP["combined_per_bin_mpa"]) >= max(_VP["local_fe_mpa"]["h4"], _VP["global_box_wall_max_mpa"]) - 0.15)
        add(F, "Block plate utilisation = max(FE h 6, h 4) block von Mises / (fy(t) / 1.5)", "EXACT", [], HPF_["utils"]["block_plate_fe"],
            max(HPF_["block_fe_mpa"]["h6"], HPF_["block_fe_mpa"]["h4"]) / _alw(_ht["block"]), "-", tol=6e-4)
        add(F, "Hard-point FE: refinement h 6 -> 4 mm changes the block stress by less than 10 %", "EXACT", [], True,
            abs(HPF_["block_fe_mpa"]["h4"] - HPF_["block_fe_mpa"]["h6"]) <= 0.10 * HPF_["block_fe_mpa"]["h4"], note="h8 / h6 / h4: %s MPa" % HPF_["block_fe_mpa"])
        add(F, "Hard-point FE: refinement h 6 -> 4 mm changes the V-plate local stress by less than 10 % (or < 5 MPa)", "EXACT", [], True,
            abs(_VP["local_fe_mpa"]["h4"] - _VP["local_fe_mpa"]["h6"]) <= max(0.10 * _VP["local_fe_mpa"]["h4"], 5.0), note="h8 / h6 / h4: %s MPa" % _VP["local_fe_mpa"])
        add(F, "Hard-point FE equilibrium: support forces = applied load (relative error < 1e-3)", "EXACT", [], True, HPF_["fe_equilibrium_max_rel_error"] < 1e-3)
        # thin-walled section: area, enclosed area and J from the published wall mid-lines; validation of the routine
        _W = HPF_["section"]["walls"]
        _Asec = sum(math.dist(w_["from_yz_mm"], w_["to_yz_mm"]) * w_["t_mm"] for w_ in _W)
        add(F, "Knee-box section area = sum of wall mid-line lengths x t", "EXACT", [], HPF_["section"]["A_mm2"], _Asec, "mm2", tol=1.0)
        _pg = [w_["from_yz_mm"] for w_ in _W]
        _Ae = 0.5 * abs(sum(_pg[i][0] * _pg[(i + 1) % 4][1] - _pg[(i + 1) % 4][0] * _pg[i][1] for i in range(4)))
        _per = sum(math.dist(w_["from_yz_mm"], w_["to_yz_mm"]) for w_ in _W)
        add(F, "Knee-box enclosed area (mid-line polygon)", "EXACT", [], HPF_["section"]["A_enclosed_mm2"], _Ae, "mm2", tol=0.05 * _per,
            note="corner coordinates published to 0.1 mm: tolerance 0.05 mm x the perimeter")
        _J = 4 * _Ae ** 2 / sum(math.dist(w_["from_yz_mm"], w_["to_yz_mm"]) / w_["t_mm"] for w_ in _W)
        add(F, "Knee-box St Venant J = 4 A_enc^2 / oint ds/t (Bredt)", "EXACT", [], HPF_["section"]["J_mm4"], _J, "mm4", tol=_J * 3 * 0.05 * _per / _Ae,
            note="from the 0.1 mm published corners: tolerance 3 x the relative area tolerance")
        _vl = HPF_["section"]["validation"]
        add(F, "Thin-walled section routine reproduces a 200 x 100 x 5 tube (A, I, J, shear centre, max Vz flow) within 0.1 %", "EXACT", [], True,
            max(_vl["A_err"], _vl["Szz_err"], _vl["J_err"], _vl["qVz_err"]) < 1e-3 and _vl["sc_err_mm"] < 0.1)
        _tw6 = 3 ** 0.5 * HPF_["T_max_unlined_knm"] * 1e6 / (2 * _Ae * 6.0)
        add(F, "Box-wall von Mises (6 mm V plate) >= sqrt(3) x the Bredt stress of the largest box torque outside the liners alone (bound)", "EXACT", [], True,
            HPF_["box_wall_vm_mpa"]["V plate"] >= _tw6 - 0.15, note="Bredt-only %.1f MPa, published %.1f MPa" % (_tw6, HPF_["box_wall_vm_mpa"]["V plate"]))
        for _k_, _nm_ in (("V plate", "V_plate"), ("side strip", "side_strip"), ("top plate", "top_plate"), ("inner web", "inner_web")):
            _tk = {"V plate": 6.0, "side strip": 6.0, "top plate": _ht["top"], "inner web": _ht["web"]}[_k_]
            add(F, "Knee-box %s utilisation = box-wall von Mises / (fy(t) / 1.5)" % _k_, "EXACT", [], HPF_["utils"]["box_wall_" + _nm_],
                HPF_["box_wall_vm_mpa"][_k_] / _alw(_tk), "-", tol=6e-4)
        # block thread stripping (Machinery's Handbook internal-thread shear area, ISO 965 6g / 6H M16 x 2)
        _Le = _ht["block"] - 2.0
        _An = math.pi * 0.5 * _Le * 15.682 * (1.0 + 0.57735 * (15.682 - 14.913))
        _Fs = _An * 470.0 / (3 ** 0.5 * 1.25)
        add(F, "Block thread stripping resistance (M16 x 2 in the tapped block, L_e = t - 1 pitch)", "MODEL", ["Machinery's Handbook"],
            HPF_["details"]["block"]["thread"]["F_strip_kn"], _Fs / 1000, "kN", tol=0.01)
        add(F, "Block thread stripping utilisation = FtRd / F_strip x 0.8 (the bolt governs when <= 0.8)", "EXACT", [], HPF_["utils"]["block_thread_stripping"],
            (0.9 * 1000 * 157 / 1.25) / _Fs * 0.8, "-", tol=6e-4)
        _fu_, _bw_w, _g2_ = 470.0, 0.9, 1.25
        _wu_ = lambda tau: (3 ** 0.5 * tau) / (_fu_ / (_bw_w * _g2_))
        _qs = HPF_["details"]["q_seam_max_n_per_mm"]
        _thr = HPF_["weld_throats_mm"]
        _wcj = lambda q_, n_, a_: (3 ** 0.5 * q_ / _ht["top"] / _alw(_ht["top"])) if a_ == "CJP" else _wu_(q_ / (n_ * a_))
        for _nm_, _nf_ in (("top_plate_to_side_strip", 1), ("top_plate_to_web", 1), ("web_to_V_plate", 2)):
            add(F, "Knee-box seam weld %s (%s): longitudinal shear flow / (n a) (CJP: / top-plate t, base metal)" % (_nm_, _thr["seam_" + _nm_]), "MODEL",
                ["EN 1993-1-8 4.5.3.2 / 4.7.1"], HPF_["utils"]["weld_seam_" + _nm_], _wcj(_qs, _nf_, _thr["seam_" + _nm_]), "-", tol=6e-4)
        _qe = HPF_["details"]["ends"]["q_end_n_per_mm"]
        for _nm_, _nf_ in (("top_plate_end", 1), ("web_end", 2)):
            add(F, "Knee-box end weld %s (%s): end shear flow / (n a)" % (_nm_, _thr[_nm_]), "MODEL", ["EN 1993-1-8 4.5.3.2 / 4.7.1"],
                HPF_["utils"]["weld_" + _nm_], _wcj(_qe, _nf_, _thr[_nm_]), "-", tol=6e-4)
        if _ht["liner"] > 0:
            add(F, "End-liner edge / end welds: liner share q t_l / (6 + t_l) / a (single fillet)", "MODEL", ["EN 1993-1-8 4.5.3.2"],
                HPF_["utils"]["weld_liner_edges_and_ends"], _wu_(_qs * _ht["liner"] / (6.0 + _ht["liner"]) / _thr["liner_edges_and_ends"]), "-", tol=6e-4)
        _cx = HPF_["geometry"]["cells_x_mm"]
        _sx2 = ST["chassis"]["module_mounts"]["design"]["bolt_sx_mm"] / 2
        add(F, "Every hard-point block: bolts >= 1.2 d0 from the block's supports (EN 1993-1-8 Table 3.3 e1)", "EXACT", [], True,
            all((xm_ - _sx2) - c_[0] >= 1.2 * 18.0 - 0.06 and c_[1] - (xm_ + _sx2) >= 1.2 * 18.0 - 0.06
                for c_, xm_ in zip(_cx, HPF_["geometry"]["station_x_mm"])))
        add(F, "Knee-box web >= 10 mm from the under-floor bay; top plate >= 10 mm under the tow-base chord", "EXACT", [], True,
            HPF_["geometry"]["clear_web_to_bay_mm"] >= 10.0 and HPF_["geometry"]["clear_top_to_chord_mm"] >= 10.0)
        add(F, "Wall slenderness c/t <= 42 eps (class 3) for every knee-box wall and the liner alone", "EXACT", [], True,
            all(v_ <= 0.8 + 1e-9 for k_, v_ in HPF_["utils"].items() if k_.startswith("slenderness_")))
    check(F, "Hull V plate at the module-mount seats (D-49) under the owner's design case (LAT 2 g x gross on one module, kept): with the hull "
             "hard points (knee box, bulkheads, tapped blocks) the V plate (box wall + local bending) and every hard-point check <= 0.8 "
             "(plate_fe.json module_mount_seats, hull_hard_points)",
          bool(MS_.get("ok")) and _hp_ok and HPF_["util_max"] <= 0.8 + 1e-9 and HPF_["v_plate"]["combined_util"] <= 0.8 + 1e-9,
          note=("V plate combined %.3f (local %.3f); hard points max %.3f (%s); without hard points (reference): " % (
                HPF_["v_plate"]["combined_util"], HPF_["v_plate"]["util_local_only"], HPF_["util_max"], HPF_["governing"]) if _hp_ok else
                "no hard-point set passes; without hard points: ")
               + "; ".join("doubler %g mm: V plate %.2f%s" % (r_["doubler_t_mm"], r_["util_v_plate"],
                                                              (", doubler %.2f" % r_["util_doubler"]) if r_["util_doubler"] else "")
                           for r_ in MS_.get("rows", [])))
else:
    check(F, "plate_fe.json present (run model/plate_fe.py)", False)

# ==========================================================================
# 23. V5: GROUND-PRESSURE TARGET, GENSET 265 kg VARIANT, FRONT MODULE, BLAST SDOF, FIBRE PATH, EXHAUST/INTAKE,
#     FUEL TANK, TOW-EYE LUG, CONTAINER WIDTH. Independent recomputation from the published inputs.
# ==========================================================================
F = "Mobility"
axiom(F, "V5 nominal ground-pressure margin target (baseline)", P["gp_margin_target"], "-", "params.gp_margin_target (V5 owner)")
_A_ct = 2 * P["track_contact_len_m"] * P["track_width_m"]
add(F, "Track contact area 2 L b (RE-BASELINE b = %g m)" % P["track_width_m"], "EXACT", ["track_width_m"], round(_A_ct, 6), _A_ct, "m2", tol=1e-9)
add(F, "GP target met flag: (15 - GP)/15 >= 8 %", "EXACT", [], S["performance"]["ground_pressure_target_met"],
    (P["gp_max_kpa"] - gp) / P["gp_max_kpa"] >= P["gp_margin_target"])
_hr = P["gp_max_kpa"] * (1 - P["gp_margin_target"]) * 1000 * _A_ct / g - m_gross
add(F, "Mass headroom to the 8 % target = 15 x 0.92 kPa x A / g - gross", "EXACT", [], S["performance"]["ground_pressure_mass_headroom_to_target_kg"],
    _hr, "kg", tol=0.06)

# ---- 23a. genset 265 kg variant --------------------------------------------------------------------------
F = "Genset variant"
VR = S["variants"][P["variant_name"]]
axiom(F, "variant genset mass / rating / x", P["variant_m_gen"], "kg (%g kW at x = %+g m)" % (P["variant_gen_kw"], P["variant_gen_x_m"]),
      "params.variant_* (V5 owner: catalogue 18 kW DC class)")
_mfix_v = m_fixed - P["m_gen"] + P["variant_m_gen"]


def _req_v(mb):
    mg = km * (_mfix_v + mb) * g
    Es = P["rolling_coeff_soft"] * mg * d_s / eta / 3600 + Ph * t_s
    Ef = P["rolling_coeff_hard"] * mg * d_f / eta / 3600 + Ph * t_f
    return max(Es * (1 + r_res) / u, Ef * FULL_FACTOR / u)


VAR_PACK_MARGIN = 0.0   # packaging-limited variant rule: pack >= sized (margin >= 0), see calc.run_variant


def _sel_v(ah):
    req = _req_v(VNOM * ah / e_spec)
    return next((a for a in OPTS if VNOM * a >= (1 + VAR_PACK_MARGIN) * req), None)


_ah_v = min(a for a in OPTS if _sel_v(a) == a)
_mb_v = VNOM * _ah_v / e_spec
_mg_v = km * (_mfix_v + _mb_v)
add(F, "Variant pack: least fixed point with the packaging-limited margin >= 0", "EXACT", [], VR["battery_cell_ah"], _ah_v, "Ah", tol=0.0)
add(F, "Variant pack flips vs baseline", "EXACT", [], VR["pack_flips_vs_baseline"], _ah_v != ah_star)
add(F, "Variant sized energy", "MODEL", [], VR["battery_sized_kwh"], _req_v(_mb_v) / 1000, "kWh")
add(F, "Variant gross (fixed - 190 + 265 + battery) x 1.05", "EXACT", [], VR["gross_mass_kg"], _mg_v, "kg")
_gp_v = _mg_v * g / _A_ct / 1000
add(F, "Variant nominal ground pressure", "EXACT", [], VR["ground_pressure_kpa"], _gp_v, "kPa")
add(F, "Variant GP margin to 15 kPa", "EXACT", [], VR["ground_pressure_margin_pct"], 100 * (P["gp_max_kpa"] - _gp_v) / P["gp_max_kpa"], "%")
# CG: baseline BOM rows with the genset and margin lines replaced
_rows_v, _mom_v, _mass_v = [], 0.0, 0.0
_gross_v_int = round(_mg_v)
for r in bom_lines:
    key = next((k for pre, k in _MAP if r[0].startswith(pre)), None)
    m_r = float(r[1])
    if key == "genset":
        m_r = P["variant_m_gen"]
    if key == "battery":                                   # the variant's own pack (it may flip to another cell size)
        m_r = _mb_v
    if key == "margin":
        continue
    xk = (_x_mot if key == "motors" else (P["variant_gen_x_m"] if key == "genset" else XP.get(key, 0.0)))
    if key == "battery":
        _mom_v += m_r * (1 - _frear) * XP["battery_under_floor"] + m_r * _frear * XP["battery_rear_bay"]
    else:
        _mom_v += m_r * xk
    _mass_v += m_r
_mass_v_tot = _mass_v + (_gross_v_int - _mass_v)          # margin line at x = 0 closes on the rounded gross
_xcg_v = _mom_v / _mass_v_tot
add(F, "Variant longitudinal CG", "EXACT", [], VR["x_cg_m"], _xcg_v, "m")
_Ws_v = _mass_v_tot * g / 2
_Fw_v = [_Ws_v / _n + _Ws_v * _xcg_v * x / sum(xx * xx for xx in _xw) for x in _xw]
add(F, "Variant peak wheel load (rigid hull)", "MODEL", [], VR["max_wheel_load_n"], max(_Fw_v), "N")
add(F, "Variant peak wheel load, kg", "MODEL", [], VR["max_wheel_load_kg"], max(_Fw_v) / g, "kg")
add(F, "Variant minimum wheel load > 0 (no lift-off)", "MODEL", [], VR["no_lift_off"], min(_Fw_v) > 0)
_kw_b = SP["wheel_rate_n_per_mm"] * 1000
_trav_v = max(_Fw_v) / _kw_b + SA["bump_travel_m"]
VS = ST["variant_suspension"]
_kv = _kin(_La, _aa, _xu, _zf_b + _trav_v)
_arm_v = math.degrees(_kv[2])
_Fs_v = _ks_b * (_lr_b - _kv[0]) * 1000
_tau_v = _kW_b * 8 * _Fs_v * _sD_b / (math.pi * _sd_b ** 3)
add(F, "Variant total travel F_peak / k_w + 0.15 m (same springs)", "EXACT", [], VS["bump_travel_total_m"], _trav_v, "m")
add(F, "Variant arm angle at its full bump (same arms and coil-overs)", "EXACT", [], VS["arm_angle_bump_deg"], _arm_v, "deg")
add(F, "Variant spring force at its full bump", "EXACT", [], VS["spring_force_n"], _Fs_v, "N")
add(F, "Variant Wahl-corrected spring shear at its full bump", "MODEL", [], VS["spring_tau_k_mpa"], _tau_v, "MPa")
_Pf_v = P["rolling_coeff_firm_field"] * _mg_v * g * v_cr / eta
_gdc_v = P["variant_gen_kw"] * 1000 * P["rectifier_eff"]
_bal_kit = _gdc_v - _Pf_v - hv_hotel_gen
_bal_shed = _gdc_v - _Pf_v - hv_hotel
VB = EL["variant_genset_balance"]
add(F, "Variant firm-field cruise power", "MODEL", [], VR["cruise_power_firm_field_kw"], _Pf_v / 1000, "kW")
add(F, "Variant firm-field genset balance with the cooling kit", "EXACT", [], VB["balance_firm_with_cooling_kit_w"], _bal_kit, "W", tol=RND + 0.5)
add(F, "Variant firm-field genset balance, cooling kit shed", "EXACT", [], VB["balance_firm_cooling_kit_shed_w"], _bal_shed, "W", tol=RND + 0.5)
add(F, "Operating rule published because the balance with the kit is below 1500 W", "EXACT", [], VB["operating_rule"] is not None,
    _bal_kit < P["gen_balance_firm_min_kw"] * 1000)
_v_shed = (_gdc_v - hv_hotel - P["gen_balance_firm_min_kw"] * 1000) / _Pf_v * P["cruise_speed_kmh"]
add(F, "Firm-field speed at which the kit-shed balance reaches 1500 W", "EXACT", [], VB["firm_speed_for_min_kit_shed_kmh"], _v_shed, "km/h", tol=0.02)
_kw_need = (_Pf_v + hv_hotel_gen + P["gen_balance_firm_min_kw"] * 1000) / P["rectifier_eff"] / 1000
add(F, "Genset kW needed for 1500 W with the kit at 15 km/h on firm field", "EXACT", [], VB["gen_kw_for_min_with_kit_at_cruise"], _kw_need, "kW", tol=0.01)
check(F, "Variant: nominal GP <= 15 kPa", _gp_v <= P["gp_max_kpa"], note="%.2f kPa, gross %.0f kg" % (_gp_v, _mg_v))
check(F, "Variant: arm angle at full bump <= 35 deg (same arms and coil-overs)", abs(_arm_v) <= SR["angle_max_deg"], note="%.2f deg" % _arm_v)
check(F, "Variant: no road-wheel lift-off", min(_Fw_v) > 0, note="min %.0f N" % min(_Fw_v))
# V5 FOLLOW-UP operating limit: kit shed, firm-field cruise <= speed at +1500 W (rounded down to 0.1 km/h, capped 14.0)
OL = VB["operating_limit"]
add(F, "Operating limit speed = speed at balance +1500 W (kit shed) rounded down to 0.1 km/h, capped at 14.0 km/h", "EXACT", [],
    OL["firm_field_cruise_max_kmh"], min(14.0, math.floor(_v_shed * 10 + 1e-9) / 10), "km/h", tol=1e-9)
_bal_lim = _gdc_v - _Pf_v * OL["firm_field_cruise_max_kmh"] / P["cruise_speed_kmh"] - hv_hotel
add(F, "Variant balance at the operating limit (kit shed, traction linear in speed)", "EXACT", [], OL["balance_at_limit_w"], _bal_lim, "W",
    tol=RND + 0.5)
add(F, "Procurement requirement stays >= 20 kW (published)", "EXACT", [], VB["procurement_gen_kw_min"], P["gen_kw"], "kW", tol=0.0)
check(F, "Variant (17.9 kW set): firm-field genset balance >= 1500 W at the published operating limit (cooling kit shed, cruise <= %.1f km/h)"
      % OL["firm_field_cruise_max_kmh"], _bal_lim >= 1500 and OL["cooling_kit"] == "shed",
      note="%.0f W at %.1f km/h (balance reaches +1500 W at %.2f km/h); with the kit at 15 km/h %.0f W, kit shed at 15 km/h %.0f W; "
           "the procurement requirement stays >= %g kW" % (_bal_lim, OL["firm_field_cruise_max_kmh"], _v_shed, _bal_kit, _bal_shed, P["gen_kw"]))

# ---- 23b. front module ----------------------------------------------------------------------------------
F = "Front module"
FMJ = ST["front_module"]
_fy_a = SA["s355_fy_mpa"] / 1.5
axiom(F, "S355 allowable fy/1.5 ; 6082-T6 HAZ ; utilisation limit", round(_fy_a, 2), "MPa (115 MPa Al HAZ; util <= 0.8)", "owner (V5)")
_geo = FMJ["geometry"]
_xh = S["capsule"]["external_m"][0] / 2
_xtip = S["cage"]["envelope_m"][0] / 2 + P["front_module_len_m"] - 0.010
add(F, "Rail cantilever from the hull front end plate (V5 CAD) = cage/2 + %.2f - 0.010 - L_ext/2" % P["front_module_len_m"], "EXACT", [],
    _geo["rail_cantilever_m"], _xtip - _xh, "m")
add(F, "Rail tip x (CAD 2.301 m at the V5 cage)", "EXACT", [], _geo["x_rail_tip_m"], _xtip, "m")
_b, _h, _t = FRR["section_mm"]
_Ix = (_b * _h ** 3 - (_b - 2 * _t) * (_h - 2 * _t) ** 3) / 12
_Iy = (_h * _b ** 3 - (_h - 2 * _t) * (_b - 2 * _t) ** 3) / 12
add(F, "RHS %gx%gx%g Z_x = I_x / (h/2)" % (_b, _h, _t), "EXACT", [], _geo["Zx_rail_mm3"], _Ix / (_h / 2), "mm3")
add(F, "RHS %gx%gx%g Z_y = I_y / (b/2)" % (_b, _h, _t), "EXACT", [], _geo["Zy_rail_mm3"], _Iy / (_b / 2), "mm3")
_mrail = (_b * _h - (_b - 2 * _t) * (_h - 2 * _t)) * 1e-6 * (_xtip - _xh) * rho
_mbase = 2 * (60 * 190 - 52 * 182) * 1e-6 * 0.955 * rho
add(F, "Rails delta = 2 x RHS %gx%gx%g x %.3f m - base 2 x RHS 60x190x4 x 0.955 m" % (_b, _h, _t, _xtip - _xh), "EXACT", [],
    FRR["mass_delta_kg"], 2 * _mrail - _mbase, "kg")
_Ar = _b * _h - (_b - 2 * _t) * (_h - 2 * _t)
for tag in ("baseline", "variant_265kg"):
    C = FMJ["cases"][tag]
    its = [(i["mass_kg"], i["x_m"], i["y_m"], i["z_m"]) for i in C["items"]]
    _zr = _geo["rail_z_centroid_m"]
    _yr = _geo["rail_y_centre_m"]
    best = 0.0
    for side in (1, -1):
        Mv = sum((_yr + side * y) / (2 * _yr) * m * g * 4 * (x - _xh) for m, x, y, z in its)
        best = max(best, Mv / (_Ix / (_h / 2) * 1e-9) / 1e6 / _fy_a)
    add(F, "%s: rail utilisation, 4 g vertical (worse rail, lever-rule share)" % tag, "MODEL", ["cantilever"], C["rail"]["V"]["util"], best, "-")
    # L case
    bestL = 0.0
    for side in (1, -1):
        sh = lambda y: (_yr + side * y) / (2 * _yr)
        Mv = sum(sh(y) * m * g * (x - _xh) + sh(y) * m * 2 * g * (z - _zr) for m, x, y, z in its)
        N = sum(sh(y) * m * 2 * g for m, x, y, z in its)
        bestL = max(bestL, (Mv / (_Ix / (_h / 2) * 1e-9) + N / (_Ar * 1e-6)) / 1e6 / _fy_a)
    add(F, "%s: rail utilisation, 1 g + 2 g forward (axial + hogging)" % tag, "MODEL", [], C["rail"]["L"]["util"], bestL, "-")
    bestT = 0.0
    for side in (1, -1):
        Mv = sum(((_yr + side * y) / (2 * _yr) * m * g + m * g * (z - _zr) / (2 * _yr)) * (x - _xh) for m, x, y, z in its)
        Ml = sum(0.5 * m * g * (x - _xh) for m, x, y, z in its)
        bestT = max(bestT, (Mv / (_Ix / (_h / 2) * 1e-9) + Ml / (_Iy / (_b / 2) * 1e-9)) / 1e6 / _fy_a)
    add(F, "%s: rail utilisation, 1 g + 1 g lateral (corner stress)" % tag, "MODEL", [], C["rail"]["T"]["util"], bestT, "-")
    # bolts, V case: worst bolt tension about the bottom row, shear shared
    MvV = max(sum((_yr + sd * y) / (2 * _yr) * m * g * 4 * (x - _xh) for m, x, y, z in its) for sd in (1, -1))
    VzV = max(sum((_yr + sd * y) / (2 * _yr) * m * g * 4 for m, x, y, z in its) for sd in (1, -1))
    Ft = MvV * 0.25 / (2 * (0.125 ** 2 + 0.25 ** 2))
    Fv = VzV / 6
    FvRd, FtRd = 0.6 * 1000 * 157 / 1.25, 0.9 * 1000 * 157 / 1.25
    ub = max(Ft / FtRd, Fv / FvRd, Fv / FvRd + Ft / (1.4 * FtRd))
    add(F, "%s: rail-to-hull bolt (M16 10.9, 6 per rail) utilisation, 4 g, prying ignored" % tag, "MODEL", ["EN 1993-1-8"],
        C["rail"]["V"]["bolts"]["util"], ub, "-", tol=max(0.005 * ub, 0.0005))
    # V5 FOLLOW-UP: genset on two adapter flats -> two point loads (half each) at x_gen +- dx on the rails
    mgen = P["m_gen"] if tag == "baseline" else P["variant_m_gen"]
    xg_ = P["cg_x_m"]["genset"] if tag == "baseline" else P["variant_gen_x_m"]
    _gi = [i for i in C["items"] if i["item"].startswith("genset_at")]
    add(F, "%s: genset enters the rails as 2 x m/2 at x_gen -+ %.2f m (adapter flats)" % (tag, P["genset_adapter_bar_dx_m"]), "EXACT", [],
        True, len(_gi) == 2 and all(abs(i["mass_kg"] - mgen / 2) < 0.006 for i in _gi)
        and sorted(round(i["x_m"], 4) for i in _gi) == [round(xg_ - P["genset_adapter_bar_dx_m"], 4), round(xg_ + P["genset_adapter_bar_dx_m"], 4)])
    # adapter flat: simply supported between the rail centrelines, two skid-runner loads at |y| = 0.435 - 0.05, 4 g
    yrun = P["genset_envelope_m"][0] / 2 - 0.050
    Prun = mgen / 2 * g * 4 / 2
    _fl = P["genset_adapter_bar_mm"]
    sfl = Prun * (_yr - yrun) * 1000 / (_fl[1] * _fl[2] ** 2 / 6)
    add(F, "%s: adapter flat %gx%g bending P a / (b t^2/6) / allowable" % (tag, _fl[1], _fl[2]), "MODEL", ["simply supported flat"],
        C["adapter_flat"]["util"], max(sfl / _fy_a, 1.5 * Prun / (_fl[1] * _fl[2]) / (_fy_a / math.sqrt(3))), "-")
# guard under the fairlead
_Ffl = SA["winch_line_pull_t"] * g * 1000 * SA["fairlead_factor"]
_zd = P["ground_clearance_m"] + P["fm_deck_t_mm"] / 1000
_WCg = ST["front_module"]["winch_cradle"]
_rise = (_WCg["channel_mm"][0] + _WCg["rules"]["top_plate_t_mm"]) / 1000      # V5 FINAL MODEL: winch, rope and fairlead rise
add(F, "Winch / rope / fairlead rise = cradle channel height + top plate", "EXACT", [], _WCg["rise_m"], _rise, "m")
add(F, "Fairlead height above the deck = CAD 0.115 m + rise", "EXACT", [], _WCg["fairlead_dz_above_deck_m"], 0.115 + _rise, "m")
_zf, _zb, _zm = _zd + 0.115 + _rise, _zd + 0.020 + _rise, _zd + 0.190 + 0.020 + _rise
_Pm = _Ffl * (_zf - _zb) / (_zm - _zb)
_Pb = _Ffl - _Pm
_Mrm, _Mrb = _Pm * 1.02 / 4, _Pb * 1.02 / 4
_Mpost = _Pm / 2 * (_zm - _zd) + _Pb / 2 * (_zb - _zd)
_Zs = lambda a, t: (a ** 4 - (a - 2 * t) ** 4) / (6 * a)
for k, M_ in (("front_rail_mid", _Mrm), ("front_rail_bot", _Mrb), ("front_posts", _Mpost)):
    a_, t_ = P["fm_guard"][k][2:]
    add(F, "Guard %s SHS %gx%g under the 1.5 x 2 t fairlead pull: M / Z / allowable" % (k, a_, t_), "MODEL", ["simply supported"],
        FMJ["guard"]["utils"][k], M_ / (_Zs(a_, t_) * 1e-9) / 1e6 / _fy_a, "-")
    add(F, "Guard %s at the V4 SHS 40x40x3" % k, "MODEL", [], FMJ["guard"]["utils_v4_40x40x3"][k],
        M_ / (_Zs(40, 3) * 1e-9) / 1e6 / _fy_a, "-")
    cat = sorted(SA_FM_CAT, key=lambda at: (at[0] ** 2 - (at[0] - 2 * at[1]) ** 2, at[0]))
    req = next(list(map(float, at)) for at in cat if M_ / (_Zs(*at) * 1e-9) / 1e6 / _fy_a <= 0.8)
    add(F, "Guard %s is the lightest catalogue SHS with utilisation <= 0.8" % k, "EXACT", [], True, req == P["fm_guard"][k][2:],
        note="required %s" % req)
# V5 FOLLOW-UP deck (6 mm, owner): winch, cooling kit, fuel tank, net-cover feet on the simply supported strip, 4 g
DK = FMJ["deck"]
axiom(F, "front-module deck plate (V5 FOLLOW-UP owner)", P["fm_deck_t_mm"], "mm 6082-T6", "params.fm_deck_t_mm")
_Ls = 2 * _yr
_tdk = P["fm_deck_t_mm"] / 1000


def _deck_row(m, ys, sx):
    W_ = m * g * 4
    yc = (ys[0] + ys[1]) / 2
    f1 = (ys[1] - yc) / (ys[1] - ys[0])
    loads = [(ys[0], W_ * f1), (ys[1], W_ * (1 - f1))]
    best = 0.0
    for yi, _ in loads:
        u_ = yi + _yr
        if u_ <= 0 or u_ >= _Ls:
            a_o = abs(abs(yi) - _yr)
            M_ = sum(w for yj, w in loads if abs(yj - yi) < 1e-9) * a_o
            an = a_o
        else:
            # moment by superposition of point loads on a simply supported span
            M_ = sum(w * (min(u_, yj + _yr) * (_Ls - max(u_, yj + _yr)) / _Ls) for yj, w in loads if 0 < yj + _yr < _Ls)
            an = min(u_, _Ls - u_)
        b_ = min(sx + 0.100 + 2 * an, P["fm_deck_l_m"])
        best = max(best, 6 * abs(M_) / (b_ * _tdk ** 2) / 1e6 / 115.0)
    return best


_dm = dict(cooling_kit=P["m_cooling_kit"] * P["cooling_kit_fitted"],
           fuel_tank=P["m_fuel_system"] + P["fuel_l"] * P["fuel_density"], net_cover_feet=P["m_front_net_cover"])
for r in DK["items"]:
    add(F, "Deck %g mm under the %s (%.0f kg, 4 g): sigma / 115 MPa" % (P["fm_deck_t_mm"], r["item"], _dm[r["item"]]), "MODEL",
        ["plate strip, influence lines"], r["util"], _deck_row(_dm[r["item"]], r["rows_y_m"], r["s_x_m"]), "-")
add(F, "The deck no longer carries the winch (V5 FINAL MODEL: winch on its cradle)", "EXACT", [], True,
    all(r["item"] != "winch" for r in DK["items"]))
# ---- V5 FINAL MODEL: winch cradle between the module rails, recomputed independently ----
WC = FMJ["winch_cradle"]
WCR_ = WC["rules"]
_hmax = (_h + P["genset_adapter_bar_mm"][2] - WCR_["winch_skid_clear_min_m"] * 1000 - WCR_["winch_h_m"] * 1000) - WCR_["top_plate_t_mm"]
add(F, "Cradle depth limit: winch top >= 10 mm under the genset skid (rail top + 20 mm flats - 10 - 115 winch - 5 plate)", "EXACT", [],
    WCR_["h_max_mm"], _hmax, "mm")
_Fw = SA["winch_line_pull_t"] * g * 1000 * SA["fairlead_factor"]
add(F, "Winch cradle design pull 1.5 x 2 t x g", "EXACT", [], WC["line_pull_design_kn"], _Fw / 1000, "kN")
axiom(F, "winch cradle geometry: feet s_x / y_f, rope height above the cradle top, bolt rows above the deck",
      WCR_["feet_sx_m"], "m (y_f %g m, h %g m, bolts at +%g / +%g m)" % (WCR_["feet_y_m"], WCR_["rope_h_m"], *WCR_["bolt_z_m"]),
      "structural front_module.winch_cradle.rules (ASSUMED, CAD OPEN)")
_Lc = 2 * 0.440                                                      # between the rail inner webs (|Y| 0.44)
add(F, "Cradle span = distance between the rail inner webs", "EXACT", [], WC["span_m"], _Lc, "m")


def _chan(h, b, t):
    A_ = h * t + 2 * (b - t) * t
    I_ = t * h ** 3 / 12 + 2 * ((b - t) * t ** 3 / 12 + (b - t) * t * ((h - t) / 2) ** 2)
    return A_, I_, 2 * I_ / h


def _chi(h, b, t, L):
    hc, bc = h - t, b - t / 2
    xc = bc * bc * t / (2 * bc * t + hc * t)
    Iz = hc * t * xc * xc + 2 * (t * bc ** 3 / 12 + bc * t * (bc / 2 - xc) ** 2)
    It = (hc + 2 * bc) * t ** 3 / 3
    Iw = t * bc ** 3 * hc ** 2 / 12 * (3 * bc + 2 * hc) / (6 * bc + hc)
    Lm = L * 1000
    Mcr = math.pi ** 2 * 210e3 * Iz / Lm ** 2 * math.sqrt(Iw / Iz + Lm ** 2 * 80e3 * It / (math.pi ** 2 * 210e3 * Iz))
    lam = math.sqrt(_chan(h, b, t)[2] * 355.0 / Mcr)
    ph = 0.5 * (1 + 0.76 * (lam - 0.2) + lam * lam)
    return min(1.0, 1 / (ph + math.sqrt(ph * ph - lam * lam)))


def _cradle_mass(h, b, t):
    v = 2 * _chan(h, b, t)[0] * _Lc * 1000 + (WCR_["feet_sx_m"] * 1000 + b) * WCR_["top_plate_t_mm"] * _Lc * 1000 \
        + 4 * (b + WCR_["end_plate_extra_w_mm"]) * max(h, WCR_["end_plate_above_deck_m"] * 1000) * WCR_["end_plate_t_mm"]
    return v * 1e-9 * rho + 8 * WCR_["fasteners_kg_each"]


def _cradle(h, b, t, bolt, th_deg, mc):
    th = math.radians(th_deg)
    Fx, Fy = _Fw * math.cos(th), _Fw * math.sin(th)
    hf, sx, yf = WCR_["rope_h_m"], WCR_["feet_sx_m"], WCR_["feet_y_m"]
    A_, I_, W_ = _chan(h, b, t)
    al = SA["s355_fy_mpa"] / 1.5
    out_ = {}
    for ch, sg in (("front", 1), ("rear", -1)):
        P_ = {yy: sg * Fx * hf / (2 * sx) + (1 if yy > 0 else -1) * Fy * hf / (4 * yf) + P["m_winch"] * g / 4 for yy in (-yf, yf)}
        q = mc * g / 2 / _Lc
        # simply supported span from -L/2 to +L/2: point loads + UDL, moment by superposition
        Mat = lambda yc: sum(w * (yc + _Lc / 2) * (_Lc / 2 - yy) / _Lc if yc <= yy else w * (yy + _Lc / 2) * (_Lc / 2 - yc) / _Lc
                             for yy, w in P_.items()) + q * (yc + _Lc / 2) * (_Lc / 2 - yc) / 2
        Ms = [Mat(-yf), Mat(yf), Mat(0.0)]
        Mx = max(Ms, key=abs)
        chi = _chi(h, b, t, _Lc) if Mx < 0 else 1.0
        RL = sum(w * (_Lc / 2 - yy) / _Lc for yy, w in P_.items()) + q * _Lc / 2
        RH = sum(P_.values()) + q * _Lc - RL
        Mh = Fx / 2 * (_Lc / 2 - yf)
        sig = abs(Mx) * 1000 / (chi * W_) + Mh * 1000 / (sx * 1000 * A_) + abs(Fy) / 2 / A_
        tau = max(abs(RL), abs(RH)) / (h * t)
        us = max(sig / al, tau / (al / math.sqrt(3)))
        nm_, d_, d0_, As_ = bolt
        z1, z2 = WCR_["bolt_z_m"]
        e_ = abs((z1 + z2) / 2 - h / 2000)
        Fv = max(math.hypot(Fx / 8 + Fx / 4 * e_ / (z2 - z1), R_ / 2) for R_ in (RL, RH))
        Ft = abs(Fy) / 4
        FvRd, FtRd = 0.6 * 1000 * As_ / 1.25, 0.9 * 1000 * As_ / 1.25
        ab = min(1.0, (z1 * 1000 - _t) / (3 * d0_), 1000 / 470.0)
        FbRd = 2.5 * ab * 470.0 * d_ * _t / 1.25
        ub = max(Fv / FvRd + Ft / (1.4 * FtRd), Ft / FtRd, Fv / FbRd)
        out_[ch] = (us, ub)
        out_["R_" + ch] = (RL, RH)
    tp = 1.5 * Fx / 2 / ((sx * 1000 + b) * WCR_["top_plate_t_mm"]) / (al / math.sqrt(3))
    return out_, tp


_hc, _bc, _tc = WC["channel_mm"]
_bolt_c = next(bb for bb in WCR_["bolts"] if bb[0] == WC["bolt"])
_Ac, _Ic, _Wc = _chan(_hc, _bc, _tc)
add(F, "Cradle channel %gx%gx%g area" % (_hc, _bc, _tc), "EXACT", [], WC["channel_area_mm2"], _Ac, "mm2")
add(F, "Cradle channel elastic modulus W = 2 I / h", "EXACT", [], WC["channel_W_mm3"], _Wc, "mm3")
add(F, "Cradle channel chi_LT (EN 1993-1-1 6.3.2.2, curve d, C1 = 1, free channel)", "MODEL", ["EN 1993-1-1"], WC["ltb"]["chi_LT"],
    _chi(_hc, _bc, _tc, _Lc), "-")
_mc = _cradle_mass(_hc, _bc, _tc)
add(F, "Cradle mass = 2 channels + top plate + 4 end plates + 8 fasteners", "EXACT", [], WC["mass_kg"], _mc, "kg")
_cu = []
for th_ in WCR_["angles_deg"]:
    cc, tp_ = _cradle(_hc, _bc, _tc, _bolt_c, th_, _mc)
    key = "%+g" % th_
    for ch in ("front", "rear"):
        add(F, "Cradle %s channel section utilisation, pull at %s deg (bending incl. chi_LT, horizontal, axial)" % (ch, key), "MODEL",
            ["simply supported"], WC["cases"][key][ch]["util_section"], cc[ch][0], "-")
        add(F, "Cradle %s channel end bolts (%s 10.9, shear + tension + rail-web bearing), pull at %s deg" % (ch, WC["bolt"], key),
            "MODEL", ["EN 1993-1-8"], WC["cases"][key][ch]["util_bolts"], cc[ch][1], "-")
    add(F, "Cradle top-plate shear, pull at %s deg" % key, "MODEL", [], WC["cases"][key]["top_plate_shear_util"], tp_, "-")
    _cu.append(max(cc["front"][0], cc["rear"][0], cc["front"][1], cc["rear"][1], tp_))
_zbot = P["ground_clearance_m"] + P["fm_deck_t_mm"] / 1000                      # channels stand on the deck top
_gc = min(P["ground_clearance_m"], _zbot)
add(F, "Local ground clearance under the front module = min(deck underside, cradle bottom)", "EXACT", [], WC["local_ground_clearance_m"], _gc, "m")
add(F, "Cradle height (channel + top plate) within the 190 mm rail depth", "EXACT", [], WC["within_rail_depth"],
    _hc + WCR_["top_plate_t_mm"] <= 190.0)
check(F, "Front module: no part of the winch cradle below the deck underside; local ground clearance >= %.3f m" % P["ground_clearance_m"],
      _gc >= P["ground_clearance_m"] - 1e-9 and _zbot >= P["ground_clearance_m"] and _hc + WCR_["top_plate_t_mm"] <= 190.0,
      note="cradle %g + %g mm on the deck top (bottom at %.3f m), clearance %.3f m; winch/rope/fairlead raised %.0f mm; raised winch "
           "overlaps the genset skid by %.0f mm in the CAD envelopes (CAD OPEN)" % (_hc, WCR_["top_plate_t_mm"], _zbot, _gc,
                                                                             1000 * (_hc + WCR_["top_plate_t_mm"]) / 1000,
                                                                             WC["winch_genset_overlap_mm"]))
check(F, "Winch cradle (channels, top plate, end bolts) under 1.5 x 2 t at the fairlead height, 0 and +-30 deg: utilisation <= 0.8",
      max(_cu) <= 0.8,
      note="channels %gx%gx%g S355 on the deck top, 8 x %s; max %.3f; %.1f kg; welds and channel torsion not checked"
           % (_hc, _bc, _tc, WC["bolt"], max(_cu), _mc))
# independent catalogue search: lightest compliant channel (class-1 proportions) with the smallest bolt
_eps = math.sqrt(235.0 / 355.0)
_cbest = None
_cands_c = []
for h_ in WCR_["h_cat_mm"]:
    for b_ in WCR_["b_cat_mm"]:
        for t_ in WCR_["t_cat_mm"]:
            if (b_ - t_) / t_ > 9 * _eps or (h_ - 2 * t_) / t_ > 72 * _eps or b_ >= h_ + 20 or h_ > WCR_["h_max_mm"] + 1e-9:
                continue
            m_ = _cradle_mass(h_, b_, t_)
            for bb in WCR_["bolts"]:
                okk = True
                for th_ in WCR_["angles_deg"]:
                    cc, tp_ = _cradle(h_, b_, t_, bb, th_, m_)
                    if max(cc["front"] + cc["rear"] + (tp_,)) > 0.8 or h_ + WCR_["top_plate_t_mm"] > 190.0:
                        okk = False
                        break
                if okk:
                    _cands_c.append(((round(m_, 6), h_, b_, t_, bb[1]), bb))
                    break
_zr, _yr2 = _geo["rail_z_centroid_m"], _geo["rail_y_centre_m"]


def _rail_cr(tag, h, b, t, bolt, mc, th_):
    """Worse-rail stress utilisation under the cradle reaction for a candidate cradle (its rise, its end reactions)."""
    C = FMJ["cases"][tag]
    rise = (h + WCR_["top_plate_t_mm"]) / 1000
    zdk = P["ground_clearance_m"] + P["fm_deck_t_mm"] / 1000
    its = []
    for i in C["items"]:
        z = i["z_m"]
        if i["item"] == "winch":
            z = zdk + rise + 0.090
        elif i["item"] == "winch_cradle":
            z = zdk + h / 2000
        its.append((i["mass_kg"], i["x_m"], i["y_m"], z))
    th = math.radians(th_)
    Fx, Fy = _Fw * math.cos(th), _Fw * math.sin(th)
    zc = zdk + rise + WCR_["rope_h_m"]
    xc = P["cg_x_m"]["winch_cradle"]
    cc, _ = _cradle(h, b, t, bolt, th_, mc)
    worst = 0.0
    for sd in (1, -1):
        sh = lambda y: (_yr2 + sd * y) / (2 * _yr2)
        fz = sd * Fy * (zc - _zr) / (2 * _yr2)
        Mv = sum(sh(y) * m * g * (x - _xh) for m, x, y, z in its) + fz * (xc - _xh) + 0.5 * Fx * (zc - _zr)
        Vz = sum(sh(y) * m * g for m, x, y, z in its) + fz
        Ml = 0.5 * Fy * (xc - _xh)
        Rw = sum(abs(cc["R_" + ch][1 if sd > 0 else 0]) for ch in ("front", "rear"))
        taut = Rw * _b / 2000 / (2 * ((_b - _t) * 1e-3 * (_h - _t) * 1e-3) * _t * 1e-3)
        sig = abs(Mv) / (_Ix / (_h / 2) * 1e-9) + abs(Ml) / (_Iy / (_b / 2) * 1e-9) + 0.5 * Fx / (_Ar * 1e-6)
        tau = math.hypot(Vz / (2 * _h * 1e-3 * _t * 1e-3), 0.5 * Fy / (2 * _b * 1e-3 * _t * 1e-3)) + taut
        worst = max(worst, sig / 1e6 / _fy_a, tau / 1e6 / (_fy_a / math.sqrt(3)))
    return worst


# rails under the cradle reaction (recomputed), both genset cases; V5 MASS RECOVERY: at the winch procedure limit 0 / +-25 deg
TPR = FMJ["tow_procedure"]
_wra = [float(x) for x in TPR["winch_rail_angles_deg"]]
axiom(F, "winch rope procedure limit (FM-ICD-032): rail cases under the line pull at 0 / +-this angle", TPR["winch_procedure_limit_deg"],
      "deg", "owner (V5 MASS RECOVERY: rails checked at the procedure limit; cradle itself at 0 / +-30 deg)")
_ru = []
for tag in ("baseline", "variant_265kg"):
    C = FMJ["cases"][tag]
    for th_ in _wra:
        worst = _rail_cr(tag, _hc, _bc, _tc, _bolt_c, P["m_winch_cradle"], th_)
        add(F, "%s: rail utilisation under the winch-cradle reaction, pull at %+g deg (incl. lateral overturning and rail torsion)"
            % (tag, th_), "MODEL", ["cantilever"], C["rail"]["cradle%+g" % th_]["util"], worst, "-")
        _ru.append(max(worst, C["rail"]["cradle%+g" % th_]["bolts"]["util"]))
# lightest candidate whose cradle AND rails stay <= 0.8 (rail bolts ~0.2 here, not re-run per candidate)
for key_, bb_ in sorted(_cands_c, key=lambda c: c[0]):
    _, h_, b_, t_, _ = key_
    if all(_rail_cr(tg, h_, b_, t_, bb_, P["m_winch_cradle"], th_) <= 0.8 for tg in ("baseline", "variant_265kg")
           for th_ in _wra):
        _cbest = (key_, bb_[0])
        break
add(F, "Cradle section = lightest catalogue channel (h + plate <= 190 mm) keeping the cradle and the rails <= 0.8 (independent search)",
    "EXACT", [], True,
    _cbest is not None and list(map(float, _cbest[0][1:4])) == [float(_hc), float(_bc), float(_tc)] and _cbest[1] == WC["bolt"],
    note="best %s; %d lighter cradle-only candidates rejected on the rails" % (
        None if _cbest is None else "%gx%gx%g %s" % (_cbest[0][1], _cbest[0][2], _cbest[0][3], _cbest[1]),
        sum(1 for c in _cands_c if _cbest and c[0] < _cbest[0])))
check(F, "Module rails and rail-to-hull bolts under the winch-cradle reaction (0 and +-25 deg winch procedure limit, baseline and 265 kg "
         "variant): utilisation <= 0.8", max(_ru) <= 0.8, note="max %.3f (rail or bolt group); prying ignored" % max(_ru))
# V5 MASS RECOVERY: fairlead pull on the rails at 0 / +-25 deg, recomputed (winch_rail: half of everything per rail)
_FLJ = FMJ["fairlead"]


def _winch_u(its, th_deg, b, h, t, zr):
    Ix = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12
    Iy = (h * b ** 3 - (h - 2 * t) * (b - 2 * t) ** 3) / 12
    A_ = b * h - (b - 2 * t) * (h - 2 * t)
    Fx, Fy = _Fw * math.cos(math.radians(th_deg)), _Fw * math.sin(math.radians(th_deg))
    Mv = sum(0.5 * m * g * (x - _xh) for m, x, y, z in its) + 0.5 * Fx * (_FLJ["z_m"] - zr)
    Vz = sum(0.5 * m * g for m, x, y, z in its)
    Ml = 0.5 * Fy * (_FLJ["x_m"] - _xh)
    sig = abs(Mv) / (Ix / (h / 2) * 1e-9) + abs(Ml) / (Iy / (b / 2) * 1e-9) + 0.5 * Fx / (A_ * 1e-6)
    tau = math.hypot(Vz / (2 * h * t * 1e-6), 0.5 * Fy / (2 * b * t * 1e-6))
    u = max(sig / 1e6 / _fy_a, tau / 1e6 / (_fy_a / math.sqrt(3)))
    Ft = abs(Mv) * 0.25 / (2 * (0.125 ** 2 + 0.25 ** 2)) + abs(Ml) / (3 * 0.12) + max(0.5 * Fx, 0.0) / 6
    Fv = math.hypot(Vz, 0.5 * Fy) / 6
    FvRd, FtRd = 0.6 * 1000 * 157 / 1.25, 0.9 * 1000 * 157 / 1.25
    return u, max(Ft / FtRd, Fv / FvRd, Fv / FvRd + Ft / (1.4 * FtRd))


_wu_ = []
for tag in ("baseline", "variant_265kg"):
    its_ = [(i["mass_kg"], i["x_m"], i["y_m"], i["z_m"]) for i in FMJ["cases"][tag]["items"]]
    for th_ in _wra:
        key_ = "winch" if th_ == 0 else "winch%+g" % th_
        u_, ub_ = _winch_u(its_, th_, _b, _h, _t, _geo["rail_z_centroid_m"])
        add(F, "%s: rail utilisation under the fairlead pull at %+g deg (+ 1 g, half per rail)" % (tag, th_), "MODEL", ["cantilever"],
            FMJ["cases"][tag]["rail"][key_]["util"], u_, "-")
        add(F, "%s: rail-to-hull bolts under the fairlead pull at %+g deg, prying ignored" % (tag, th_), "MODEL", ["EN 1993-1-8"],
            FMJ["cases"][tag]["rail"][key_]["bolts"]["util"], ub_, "-", tol=max(0.005 * ub_, 0.0005))
        _wu_.append(max(u_, ub_))
check(F, "Module rails and rail-to-hull bolts under the fairlead pull at 0 and +-25 deg (winch procedure limit, baseline and 265 kg "
         "variant): utilisation <= 0.8", max(_wu_) <= 0.8, note="max %.3f; prying ignored" % max(_wu_))
# V5 FOLLOW-UP welds, EN 1993-1-8 directional method, recomputed
WJ = FMJ["welds"]
_fu, _bw, _gm2 = 470.0, 0.9, 1.25
axiom(F, "weld f_u / beta_w / gamma_M2 (S355, EN 1993-1-8 Table 4.1)", _fu, "MPa (beta_w %g, gamma_M2 %g)" % (_bw, _gm2), "EN 10025-2 / EN 1993-1-8")


def _wu(a_shs, M_, V_, a):
    I_ = a * (2 * a_shs * (a_shs / 2) ** 2 + 2 * a_shs ** 3 / 12)
    sw_ = M_ * 1000 * (a_shs / 2) / I_
    tp_ = V_ / (2 * a_shs * a)
    s_perp = sw_ / math.sqrt(2)
    vm_ = math.sqrt(s_perp ** 2 + 3 * (s_perp ** 2 + tp_ ** 2))
    return max(vm_ / (_fu / (_bw * _gm2)), s_perp / (0.9 * _fu / _gm2))


for k, a_shs in (("front_post_base", P["fm_guard"]["front_posts"][2]), ("guard_rail_to_post", P["fm_guard"]["front_rail_mid"][2]),
                 ("aft_post_base", P["fm_guard"]["aft_posts"][2])):
    wj = WJ[k]
    add(F, "Weld %s: throat %g mm, directional-method utilisation" % (k, wj["throat_mm"]), "MODEL", ["EN 1993-1-8 4.5.3.2"],
        wj["util"], _wu(a_shs, wj["M_nm"], wj["V_n"], wj["throat_mm"]), "-")
    add(F, "Weld %s: smallest catalogue throat (>= 3 mm) with utilisation <= 0.8" % k, "EXACT", [], wj["throat_mm"],
        next(a for a in (3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0) if _wu(a_shs, wj["M_nm"], wj["V_n"], a) <= 0.8), "mm", tol=0.0)
add(F, "Front post base: M = fairlead post-base moment, V = half of both guard-rail reactions", "EXACT", [],
    (WJ["front_post_base"]["M_nm"], WJ["front_post_base"]["V_n"]) == (FMJ["guard"]["actions"]["M_post_base_nm"],
                                                                      round((FMJ["guard"]["actions"]["P_mid_n"] + FMJ["guard"]["actions"]["P_bot_n"]) / 2, 1)), True)
add(F, "Guard rail end: fixed-end moment P L / 8 and shear P / 2", "EXACT", [], WJ["guard_rail_to_post"]["M_nm"],
    max(FMJ["guard"]["actions"]["P_mid_n"], FMJ["guard"]["actions"]["P_bot_n"]) * 1.02 / 8, "N.m")
check(F, "Guard welds (front post base, guard rail to post, aft post base) utilisation <= 0.8 (EN 1993-1-8 directional method)",
      WJ["util_max"] <= 0.8, note="throats %g / %g / %g mm, utilisation %.2f / %.2f / %.2f" % (
          WJ["front_post_base"]["throat_mm"], WJ["guard_rail_to_post"]["throat_mm"], WJ["aft_post_base"]["throat_mm"],
          WJ["front_post_base"]["util"], WJ["guard_rail_to_post"]["util"], WJ["aft_post_base"]["util"]))
check(F, "Front module: rails, bolts, adapter flats, deck (inertial), guard members and welds utilisation <= 0.8 (baseline and 265 kg "
         "variant; 4 g / 1+2 g / 1+1 g / winch at the fairlead)",
      FMJ["util_max_all"] <= 0.8, note="max %.3f; rails %.3f, bolts %.3f, flats %.3f, deck %.3f (%s), guard %.3f, welds %.3f" % (
          FMJ["util_max_all"], max(c["rail_util_max"] for c in FMJ["cases"].values()),
          max(c["bolt_util_max"] for c in FMJ["cases"].values()), FMJ["adapter_flat_util_max"], DK["util"], DK["governing"],
          max(FMJ["guard"]["utils"].values()), WJ["util_max"]))

# ---- 23c. tow-eye lug -------------------------------------------------------------------------------------
F = "Winch and tow"
TL = WM["tow_eyes"]["lug"]
_Fte = SA["tow_eye_factor"] * mg_N
_t = TL["plate_t_mm"]
_brg = 1.5 * _t * 22.0 * SA["s355_fy_mpa"]
add(F, "Tow lug bearing utilisation F / (1.5 t d fy)", "EXACT", ["EN 1993-1-8 T3.10"], TL["bearing_util"], _Fte / _brg, "-")
_amin = _Fte / 0.8 / (2 * _t * SA["s355_fy_mpa"]) + 2 * 24.0 / 3
_cmin = _Fte / 0.8 / (2 * _t * SA["s355_fy_mpa"]) + 24.0 / 3
add(F, "Tow lug a_min = F/(2 t fy) + 2 d0/3 (F = rating/0.8)", "EXACT", ["EN 1993-1-8 T3.9"], TL["a_min_mm"], _amin, "mm")
add(F, "Tow lug c_min = F/(2 t fy) + d0/3", "EXACT", [], TL["c_min_mm"], _cmin, "mm")
add(F, "Tow lug a, c rounded up to 5 mm", "EXACT", [], (TL["a_mm"], TL["c_mm"]) == (math.ceil(_amin / 5) * 5, math.ceil(_cmin / 5) * 5), True)
check(F, "Tow eye lug (2 W each): bearing utilisation <= 0.8 and EN 1993-1-8 Type A geometry met", _Fte / _brg <= 0.8
      and TL["a_mm"] >= _amin and TL["c_mm"] >= _cmin,
      note="%g mm S355 plate, 24 mm hole for the 22 mm shackle pin, a %g mm, c %g mm" % (_t, TL["a_mm"], TL["c_mm"]))
# V5 FOLLOW-UP: lug weld to the hull plate, double fillet along the base (length = lug width, e = outer radius, ASSUMED)
TW = TL["weld"]
_Lb, _eb = TW["base_length_mm"], TW["eccentricity_mm"]
add(F, "Tow lug weld base length = lug width 2c + d0; eccentricity = outer radius (ASSUMED)", "EXACT", [], True,
    (_Lb, _eb) == (2 * TL["c_mm"] + 24.0, 24.0 / 2 + TL["a_mm"]))


def _lugw(a, th):
    Fn, Ft = _Fte * math.cos(math.radians(th)), _Fte * math.sin(math.radians(th))
    sw_ = Fn / (2 * _Lb * a) + Ft * _eb * (_Lb / 2) / (2 * a * _Lb ** 3 / 12)
    tp_ = Ft / (2 * _Lb * a)
    sp_ = sw_ / math.sqrt(2)
    return max(math.sqrt(sp_ ** 2 + 3 * (sp_ ** 2 + tp_ ** 2)) / (470 / (0.9 * 1.25)), sp_ / (0.9 * 470 / 1.25))


add(F, "Tow lug weld utilisation, pull along the axis, at the selected throat", "MODEL", ["EN 1993-1-8 4.5.3.2"], TW["util_axial"],
    _lugw(TW["throat_selected_mm"], 0.0), "-")
add(F, "Tow lug weld utilisation, pull at 30 deg in the lug plane, at the selected throat", "MODEL", [], TW["util_angled"],
    _lugw(TW["throat_selected_mm"], 30.0), "-")
add(F, "Tow lug weld throat = smallest catalogue throat with both cases <= 0.8", "EXACT", [], TW["throat_selected_mm"],
    next(a for a in (3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0) if max(_lugw(a, 0.0), _lugw(a, 30.0)) <= 0.8), "mm", tol=0.0)
check(F, "Tow-eye lug weld to the hull plate (2 W each, axial and 30 deg in-plane): utilisation <= 0.8 (EN 1993-1-8 directional method)",
      max(_lugw(TW["throat_selected_mm"], 0.0), _lugw(TW["throat_selected_mm"], 30.0)) <= 0.8,
      note="double fillet, throat %g mm (leg %.1f mm) on the %g mm lug, utilisation %.2f axial / %.2f at 30 deg; out-of-plane pull, "
           "lug base section and hull plate not covered" % (TW["throat_selected_mm"], TW["leg_mm"], _t, TW["util_axial"], TW["util_angled"]))

# ---- 23c2. V5 SUSPENSION REDESIGN pass: front tow eyes at the module-rail tips (rails and rail bolts), recomputed ----
F = "Winch and tow"
TER = FMJ["tow_eye_rails"]
add(F, "Front tow eyes at the rail tips: rating 2 W each", "EXACT", ["tow_eye_factor"], TER["rating_kn"], SA["tow_eye_factor"] * mg_N / 1000, "kN")
_xeye = _xtip + TER["end_cap_t_mm"] / 1000 + (24.0 / 2 + TL["a_mm"]) / 1000
add(F, "Front tow-eye hole x = rail tip + end cap + lug outer radius", "EXACT", [], TER["x_eye_m"], _xeye, "m")
add(F, "Front tow-lug tip beyond the guard front face (calc.py tow_front_lug_beyond_front_m) = hole x + lug outer radius - guard face "
    "(CAD RE-BASELINE consistency check)", "EXACT", [], P["tow_front_lug_beyond_front_m"],
    TER["x_eye_m"] + (24.0 / 2 + TL["a_mm"]) / 1000 - (S["cage"]["envelope_m"][0] / 2 + P["front_module_len_m"]), "m", tol=5e-4)


def _tow_u(its, th_deg, b, h, t):
    """Worse rail under one front tow eye (2 W at th_deg, rail centroid height): axial in the eye rail, lateral shared 50/50,
    + 1 g on the module items (lever-rule share); stress and bolt utilisations (6 x M16 10.9, rows 0/0.125/0.25 m about the
    compression edge, columns +-0.06 m, prying ignored)."""
    Ix = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12
    Iy = (h * b ** 3 - (h - 2 * t) * (b - 2 * t) ** 3) / 12
    A_ = b * h - (b - 2 * t) * (h - 2 * t)
    yr = 0.44 + b / 2000
    Fx, Fy = _Fte * math.cos(math.radians(th_deg)), _Fte * math.sin(math.radians(th_deg))
    best = (0.0, 0.0)
    for sd in (1, -1):
        Mv = sum((yr + sd * y) / (2 * yr) * m * g * (x - _xh) for m, x, y, z in its)
        Vz = sum((yr + sd * y) / (2 * yr) * m * g for m, x, y, z in its)
        Vy = 0.5 * Fy
        Ml = Vy * (_xeye - _xh)
        sig = abs(Mv) / (Ix / (h / 2) * 1e-9) + abs(Ml) / (Iy / (b / 2) * 1e-9) + abs(Fx) / (A_ * 1e-6)
        tau = math.hypot(Vz / (2 * h * t * 1e-6), Vy / (2 * b * t * 1e-6))
        u = max(sig / 1e6 / _fy_a, tau / 1e6 / (_fy_a / math.sqrt(3)))
        Ft = abs(Mv) * 0.25 / (2 * (0.125 ** 2 + 0.25 ** 2)) + abs(Ml) / (3 * 0.12) + max(Fx, 0.0) / 6
        Fv = math.hypot(Vz, Vy) / 6
        FvRd, FtRd = 0.6 * 1000 * 157 / 1.25, 0.9 * 1000 * 157 / 1.25
        ub = max(Ft / FtRd, Fv / FvRd, Fv / FvRd + Ft / (1.4 * FtRd))
        if max(u, ub) > max(best):
            best = (u, ub)
    return best


_tpl = TER["procedure_limit_deg"]
axiom(F, "towing procedure limit: tow line <= this angle off the vehicle axis (front tow eyes at the rail tips)", _tpl, "deg",
      "owner (V5 MASS RECOVERY)")
add(F, "Published towing procedure limit = %g deg and the rail tow cases are 0 / +-%g deg" % (_tpl, _tpl), "EXACT", [], True,
    TPR["limit_deg"] == _tpl == 10.0 and sorted(TER["cases"]["baseline"]) == sorted(["%+g" % a for a in (0.0, _tpl, -_tpl)])
    and ("%g deg" % _tpl) in TPR["statement"])
_tu = []
for tag in ("baseline", "variant_265kg"):
    its_ = [(i["mass_kg"], i["x_m"], i["y_m"], i["z_m"]) for i in FMJ["cases"][tag]["items"]]
    for th_ in (0.0, _tpl, -_tpl):
        u_, ub_ = _tow_u(its_, th_, *FRR["section_mm"])
        pr_ = TER["cases"][tag]["%+g" % th_]
        add(F, "%s: rail utilisation under a front tow eye, 2 W at %+g deg (axial + lateral share + 1 g)" % (tag, th_), "MODEL",
            ["cantilever"], pr_["util"], u_, "-")
        add(F, "%s: rail-to-hull bolts (6 x M16 10.9) under a front tow eye at %+g deg, prying ignored" % (tag, th_), "MODEL",
            ["EN 1993-1-8"], pr_["bolts"]["util"], ub_, "-", tol=max(0.005 * ub_, 0.0005))
        _tu.append(max(u_, ub_))
check(F, "Front tow eyes at the rail tips (2 W axial + lateral at 0 and +-10 deg, towing procedure limit): rails and rail-to-hull bolts "
         "utilisation <= 0.8",
      max(_tu) <= 0.8, note="RHS %gx%gx%g, max %.3f; lateral share 50/50 through the guard bottom front rail (ASSUMED); end cap, "
                            "its welds and the net slit not checked" % tuple(FRR["section_mm"] + [max(_tu)]))
_its_v = [(i["mass_kg"], i["x_m"], i["y_m"], i["z_m"]) for i in FMJ["cases"]["variant_265kg"]["items"]]
_its_b = [(i["mass_kg"], i["x_m"], i["y_m"], i["z_m"]) for i in FMJ["cases"]["baseline"]["items"]]
# independent tow capacity angle (bisection, both gensets, published section)
_lo_, _hi_ = 0.0, 90.0
for _ in range(50):
    _md_ = (_lo_ + _hi_) / 2
    if all(max(_tow_u(its_, sgn * _md_, *FRR["section_mm"])) <= 0.8 for its_ in (_its_b, _its_v) for sgn in (1, -1)):
        _lo_ = _md_
    else:
        _hi_ = _md_
add(F, "Rail capacity angle for the front tow (largest angle with rails and bolts <= 0.8, both gensets, bisection)", "MODEL", [],
    TPR["rail_capacity_angle_deg"], _lo_, "deg", tol=0.06)
check(F, "Towing procedure limit (%g deg) within the rail capacity angle of the front tow eyes" % _tpl, _tpl <= _lo_,
      note="capacity %.1f deg with RHS %gx%gx%g" % ((_lo_,) + tuple(FRR["section_mm"])))
# rail = lightest catalogue section from RHS 60x190x4 up: every lighter catalogue section was rejected, and fails independently
_cat_r = sorted((b_ * 190.0 - (b_ - 2 * t_) * (190.0 - 2 * t_), b_, t_) for b_ in (60.0, 70.0, 80.0, 90.0) for t_ in (4.0, 5.0, 6.0, 8.0, 10.0))
_sel_A = FRR["section_mm"][0] * 190.0 - (FRR["section_mm"][0] - 2 * FRR["section_mm"][2]) * (190.0 - 2 * FRR["section_mm"][2])
_lighter_cat = [[b_, 190.0, t_] for A_, b_, t_ in _cat_r if A_ < _sel_A - 1e-9]
_lighter = [r["rhs_mm"] for r in FRR["rejected_lighter"]]


def _fails_indep(bb_):
    zr_ = P["ground_clearance_m"] + P["fm_deck_t_mm"] / 1000 + bb_[1] / 2000
    for its_ in (_its_b, _its_v):
        if max(max(_tow_u(its_, th_, *bb_)) for th_ in (0.0, _tpl, -_tpl)) > 0.8:
            return True
        if max(max(_winch_u(its_, th_, bb_[0], bb_[1], bb_[2], zr_)) for th_ in _wra) > 0.8:
            return True
    return False


_lighter_fail = [_fails_indep(bb_) or r_["reason"] == "cradle reaction" for bb_, r_ in zip(_lighter, FRR["rejected_lighter"])]
add(F, "Rail = lightest catalogue RHS b x 190 x t searched from 60x190x4: every lighter catalogue section is rejected and fails a tow "
       "(0/+-10 deg), fairlead (0/+-25 deg) or cradle-reaction case (independent recomputation; items held, APPROXIMATE)", "EXACT", [], True,
    sorted(map(tuple, _lighter)) == sorted(map(tuple, _lighter_cat)) and all(_lighter_fail),
    note="selected RHS %gx%gx%g; %d lighter catalogue sections%s" % (tuple(FRR["section_mm"]) + (len(_lighter_cat),
         "" if _lighter_cat else " (it is the lightest in the catalogue)")))
add(F, "Rail section is the selected catalogue RHS (published front_module.rails = geometry)", "EXACT", [], True,
    FRR["section_mm"] == [float(x) for x in _geo["rail_section"].split()[1].split("x")])
# ---- 23c3. V5 CAD alignment values ----
F = "Transport"
axiom(F, "V5 CAD positions: genset x / fuel tank x, y / fibre bobbin x", XP["genset"], "m (fuel %+g / %+g m, bobbin %+g m)"
      % (XP["fuel"], P["fuel_tank_y_m"], EA["spool_x_m"]), "cad/README.md V5 section 5", crosscheck=P["variant_gen_x_m"])
add(F, "Genset adapter flats at the genset x (CAD flats 1.741 / 2.181 m)", "EXACT", [], True,
    XP["genset_adapter_bars"] == XP["genset"] and abs(XP["genset"] - P["genset_adapter_bar_dx_m"] - 1.741) < 1e-9)
add(F, "Sprocket x with the CAD offset at the V5 CAD contact 2.55 m = 1.711 m", "EXACT", [], 1.711, 2.55 / 2 + P["drive_sprocket_offset_m"], "m", tol=1e-9)
add(F, "Sprocket x at the current contact = L/2 + offset", "EXACT", [], P["drive_sprocket_x_abs_m"],
    P["track_contact_len_m"] / 2 + P["drive_sprocket_offset_m"], "m", tol=1e-9)
add(F, "Front posts 0.735 m (CAD: on the rails, Z 0.696..1.431 m)", "EXACT", [], P["fm_guard"]["front_posts"][1], 1.431 - 0.696, "m", tol=1e-9)
add(F, "Deck length 1.03 m (CAD X 1.281..2.311 m)", "EXACT", [], P["fm_deck_l_m"], 2.311 - 1.281, "m", tol=1e-9)
add(F, "Fairlead x = front face - 0.050 m (CAD fairlead X 2.241..2.281 m)", "EXACT", [], FMJ["fairlead"]["x_m"],
    S["cage"]["envelope_m"][0] / 2 + P["front_module_len_m"] - 0.050, "m")


def _appr(x_edge, x_idler, rs):
    r_ = P["road_wheel_dia_m"] / 2
    dx, dz = x_edge - x_idler, P["ground_clearance_m"] - (r_ + rs)
    return math.degrees(math.atan2(dz, dx) + math.asin(r_ / math.hypot(dx, dz)))


_xedge = S["cage"]["envelope_m"][0] / 2 + P["front_module_len_m"]
add(F, "Approach angle formula reproduces the CAD 40.3 deg (deck edge 2.311 m, idler 1.711 m, raise 0.060 m)", "MODEL", ["tangent line"],
    P["approach_angle_cad_deg"], _appr(_xedge, 1.711, 0.060), "deg", tol=0.05)
_r_a = P["road_wheel_dia_m"] / 2
_dxl, _dzl = _xedge + P["tow_front_lug_beyond_front_m"] - P["idler_x_abs_m"], P["tow_front_lug_z_bot_m"] - (_r_a + P["sprocket_raise_m"])
_appr_lug = math.degrees(math.atan2(_dzl, _dxl) + math.asin(_r_a / math.hypot(_dxl, _dzl)))
add(F, "Approach angle = min over the deck front-bottom edge and the front tow-lug tip underside (idler x %.3f m, raise %.3f m)"
    % (P["idler_x_abs_m"], P["sprocket_raise_m"]), "MODEL", [],
    V["approach_angle_deg"], min(_appr(_xedge, P["idler_x_abs_m"], P["sprocket_raise_m"]), _appr_lug), "deg")
add(F, "Idler x = sprocket x + idler_dx (CAD FINDINGS CLOSED)", "EXACT", [], P["idler_x_abs_m"], P["drive_sprocket_x_abs_m"] + P["idler_dx_m"], "m", tol=1e-9)
# ---- 23c4. battery bays and energy headroom ----
F = "Battery packaging"
add(F, "Under-floor bays back to the V4 volume (no spring crosses them): 124.5 L (V5 CAD split 107.1 L superseded)", "EXACT", [],
    BP["under_floor_bays_l"], 124.5, "L", tol=0.05)
add(F, "Total bay volume = 124.5 L under floor + rear bay l x 0.90 x 0.25 m (RE-BASELINE: rear bay %.2f m long)" % P["bay_rear_l_m"], "EXACT", [],
    BP["total_l"], 124.531 + P["bay_rear_l_m"] * P["bay_rear_w_m"] * P["bay_rear_h_m"] * 1000, "L", tol=0.06)
EH = BP["energy_headroom"]
_Elim = Ep / (1 + P["pack_margin_min"])
add(F, "Sized-energy limit before the pack loses its 3 % margin = pack / 1.03", "EXACT", [], EH["sized_limit_wh"], _Elim, "Wh")
add(F, "Energy headroom = limit - sized energy", "EXACT", [], EH["headroom_wh"], _Elim - S["battery"]["sized_kwh"] * 1000, "Wh", tol=6.0,
    note="sized energy published to 10 Wh; tolerance 6 Wh")
_dEdm = (g * P["rolling_coeff_hard"] * d_f / eta / 3600 * FULL_FACTOR / u) if S["battery"]["governing_case"].startswith("generator") \
    else (g * P["rolling_coeff_soft"] * d_s / eta / 3600 * (1 + r_res) / u)
add(F, "d(sized energy)/d(gross) of the governing branch", "EXACT", [], EH["dE_sized_per_kg_gross_wh"], _dEdm, "Wh/kg")
add(F, "Gross growth headroom = energy headroom / dE/dm", "EXACT", [], EH["gross_growth_headroom_kg"], EH["headroom_wh"] / _dEdm, "kg")
_ia = P["cell_ah_options"].index(S["battery"]["cell_ah"])
if _ia + 1 < len(P["cell_ah_options"]):
    _nx = P["cell_ah_options"][_ia + 1]
    add(F, "Next standard cell (%g Ah) density in the bays = 108 x 3.2 V x Ah / (bay volume)" % _nx, "EXACT", [],
        EH["next_pack_required_wh_per_l"], VNOM * _nx / (V_u + V_f), "Wh/L")
    add(F, "Next standard cell fits the bays (<= %g Wh/L)" % P["pack_wh_per_l_min"], "EXACT", [], EH["next_pack_fits_bays"],
        VNOM * _nx / (V_u + V_f) <= P["pack_wh_per_l_min"])

# ---- 23d. transport width, fuel tank ---------------------------------------------------------------------
F = "Transport"
add(F, "Container door-width clearance 2.340 - OAW (OAW = max(cage W_ext + 2 x 0.60, track centres + w))", "EXACT", [],
    TR["clearance_m"]["door_width"], cd[0] - OAW, "m")
check(F, "OAW %.3f m <= 2.25 m owner bound (side standoff option i) and passes the 20 ft container door 2.340 m" % OAW,
      OAW <= P["cage_oaw_max_m"] + 1e-9 and OAW <= cd[0], note="door clearance %.3f m; the cage is now %.0f mm wider than the "
                                                              "tracks each side" % (cd[0] - OAW, 1000 * (Wc - (P["track_centres_m"] + P["track_width_m"])) / 2))
check(F, "OAH %.3f m <= 2.262 m owner bound (roof standoff option ii; 20 ft door 2.280 m with the mast removed)" % OAH,
      OAH <= P["cage_oah_max_m"] + 1e-9, note="door-height clearance %.3f m with the mast removed" % (cd[1] - OAH))
F = "Genset and fuel"
FT = S["fuel_tank"]
_fe, _fw = P["fuel_tank_envelope_m"], P["fuel_tank_wall_m"]
_vi = (_fe[0] - 2 * _fw) * (_fe[1] - 2 * _fw) * (_fe[2] - 2 * _fw) * 1000
add(F, "Fuel tank internal volume (500 x 300 x 200 mm less 3 mm walls)", "EXACT", [], FT["internal_l"], _vi, "L")
check(F, "Fuel tank internal volume >= 25 L x 1.05 ullage", _vi >= P["fuel_l"] * (1 + P["fuel_ullage_frac"]),
      note="%.2f L vs %.2f L; V5 CAD placement x %+.3f / y %+.3f m (cage front standoff, beside the cooling kit)"
           % (_vi, P["fuel_l"] * (1 + P["fuel_ullage_frac"]), XP["fuel"], P["fuel_tank_y_m"]))

# ---- 23e. fibre path ---------------------------------------------------------------------------------------
F = "Comms"
axiom(F, "G.657.A2 minimum bend radius / design margin", EA["g657a2_min_bend_r_mm"], "mm (x %g)" % EA["fibre_bend_margin"], "ITU-T G.657")
axiom(F, "fibre proof test", EA["fibre_proof_kpsi"], "kpsi", "G.652/G.657 fibre screening (>= 0.69 GPa)")
_rmin = EA["g657a2_min_bend_r_mm"] * EA["fibre_bend_margin"]
add(F, "Design minimum bend radius 4 x 7.5 mm", "EXACT", [], FB["design_min_bend_r_mm"], _rmin, "mm", tol=0.0)
_pp = EA["fibre_proof_kpsi"] * 1000 * 0.45359237 * 9.80665 / 0.0254 ** 2
add(F, "Proof stress 100 kpsi in GPa (lbf/in2 from SI definitions)", "EXACT", [], FB["proof_stress_gpa"], _pp / 1e9, "GPa")
_fp = _pp * math.pi * (EA["fibre_glass_d_um"] * 1e-6) ** 2 / 4
add(F, "Proof load on the 125 um glass", "EXACT", [], FB["proof_load_n"], _fp, "N")
axiom(F, "fibre unwinding tension at 4.17 m/s (stationary bobbin, end pay-off)", EA["fibre_unwind_tension_max_n"], "N (upper bound)",
      "owner (V5 FOLLOW-UP), ASSUMED: to be confirmed by test")
add(F, "Unwinding tension / proof load", "EXACT", [], FB["unwind_over_proof"], EA["fibre_unwind_tension_max_n"] / _fp, "-")
add(F, "Pay-out speed at 15 km/h", "EXACT", [], FB["payout_speed_m_s"], v_cr, "m/s")
add(F, "Stationary bobbin: no spool rpm or brake figures are published", "EXACT", [], True,
    not any(k.startswith("spool_rpm") or k.startswith("brake") for k in FB))
check(F, "Fibre fairlead roller radius >= 30 mm (4 x G.657.A2 7.5 mm)", EA["fibre_fairlead_roller_r_mm"] >= _rmin,
      note="%g mm design value (ASSUMED, to CAD)" % EA["fibre_fairlead_roller_r_mm"])
check(F, "Fibre guide tube bend radius >= 30 mm", EA["fibre_guide_tube_bend_r_mm"] >= _rmin,
      note="%g mm design value (ASSUMED, to CAD)" % EA["fibre_guide_tube_bend_r_mm"])
check(F, "Fibre unwinding tension (stationary bobbin, ASSUMED < 0.5 N at 4.17 m/s) below the fibre proof-test load",
      EA["fibre_unwind_tension_max_n"] < _fp,
      note="%.1f N vs %.2f N (%.1f %% of proof); tension to be confirmed by an unwinding test" % (
          EA["fibre_unwind_tension_max_n"], _fp, 100 * EA["fibre_unwind_tension_max_n"] / _fp))

# ---- 23f. exhaust / intake -----------------------------------------------------------------------------------
F = "Life support"
EI = EL["exhaust_intake"]
_sep = math.sqrt(sum((p - q) ** 2 for p, q in zip(EA["exhaust_xyz_m"], EA["intake_xyz_m"])))
add(F, "Exhaust outlet to cell ventilation intake distance", "EXACT", [], EI["separation_m"], _sep, "m")
check(F, "Exhaust to ventilation intake separation > 3 m", _sep > EA["exhaust_intake_min_m"],
      note="%.3f m (straight line; plume re-ingestion in a tail wind not excluded)" % _sep)

# ---- 23g. blast SDOF -----------------------------------------------------------------------------------------
F = "Blast SDOF"
_bp = os.path.join(HERE, "blast_sdof.json")
BL = json.load(open(_bp))
_p0 = 101.325
axiom(F, "155 mm HE TNT equivalent", 6.6, "kg TNT (ASSUMED)", "owner (V5); FPV 1.5 kg, cage case 0.5 kg")


def _kg(Z):
    ps = 808 * (1 + (Z / 4.5) ** 2) / math.sqrt((1 + (Z / 0.048) ** 2) * (1 + (Z / 0.32) ** 2) * (1 + (Z / 1.35) ** 2))
    td = 980 * (1 + (Z / 0.54) ** 10) / ((1 + (Z / 0.02) ** 3) * (1 + (Z / 0.74) ** 6) * math.sqrt(1 + (Z / 6.9) ** 2))
    return ps, td


for v in BL["kinney_graham_formula_points"]:
    ps_, td_ = _kg(v["Z"])
    add(F, "Kinney-Graham ps/p0 at Z = %g" % v["Z"], "MODEL", ["Kinney & Graham 1985"], v["ps_over_p0_formula"], ps_, "-")
    add(F, "Kinney-Graham td/W^(1/3) at Z = %g" % v["Z"], "MODEL", [], v["td_over_W13_ms_formula"], td_, "ms")
    add(F, "Mills (1987) comparison ps at Z = %g (inter-model, not validation)" % v["Z"], "MODEL", ["Mills 1987"], v["mills_1987_ps_kpa"],
        1772 / v["Z"] ** 3 - 114 / v["Z"] ** 2 + 108 / v["Z"], "kPa")
    # Dlubal's published form, written out here independently with Dlubal's p0 = 101.3 kPa
    _dl = 101.3 * 808 * (1 + (v["Z"] / 4.5) ** 2) / math.sqrt((1 + (v["Z"] / 0.048) ** 2) * (1 + (v["Z"] / 0.32) ** 2) * (1 + (v["Z"] / 1.35) ** 2))
    add(F, "Dlubal formula 000875 at Z = %g (p0 101.3 kPa)" % v["Z"], "MODEL", ["Dlubal"], v["ps_kpa_dlubal"], _dl, "kPa")
# ---- V5 FOLLOW-UP: KG validation against Wang et al. 2022 (Applied Sciences 12(5) 2691) ----
KV = BL["kinney_graham_validation"]
axiom(F, "Wang et al. 2022 Table 4 measured / Tables 5,7,9,11 KG peak incident overpressure (16 pairs, Semtex 10-SE 0.1-0.4 kg at 2-5 m)",
      KV["measured_kpa"][0][0], "kPa (first pair; KG %g kPa)" % KV["kg_kpa"][0][0], KV["reference"])
_ratios = [m / k for mm, kk in zip(KV["measured_kpa"], KV["kg_kpa"]) for m, k in zip(mm, kk)]
add(F, "16 measured / KG pairs", "EXACT", [], KV["n_pairs"], len(_ratios), "-", tol=0.0)
for row, r_ in zip(KV["pairs"], _ratios):
    add(F, "Measured / KG, %.1f kg at %g m" % (row["charge_kg"], row["R_m"]), "EXACT", ["Wang 2022"], row["ratio"], r_, "-")
add(F, "Ratio min", "EXACT", [], KV["ratio_min"], min(_ratios), "-")
add(F, "Ratio max", "EXACT", [], KV["ratio_max"], max(_ratios), "-")
add(F, "Ratio mean", "EXACT", [], KV["ratio_mean"], sum(_ratios) / len(_ratios), "-")
_UF = math.ceil(max(_ratios) / 0.05 - 1e-9) * 0.05
add(F, "Blast-load model-uncertainty factor = max ratio rounded UP to 0.05", "EXACT", [], BL["model_uncertainty_factor"], _UF, "-", tol=1e-9)
# implementation check: the TNT factor that makes this file's KG reproduce each published KG prediction
_fe = []
for row in KV["pairs"]:
    lo, hi = 0.3, 3.0
    for _ in range(80):
        f_ = (lo + hi) / 2
        if _kg(row["R_m"] / (row["charge_kg"] * f_) ** (1 / 3))[0] * _p0 < row["kg_paper_kpa"]:
            lo = f_
        else:
            hi = f_
    _fe.append((lo + hi) / 2)
IC = KV["implementation_check"]
add(F, "Single TNT-equivalence factor reproducing all 16 published KG predictions: min", "MODEL", [], IC["paper_kg_reproduced_with_single_tnt_factor"]["min"], min(_fe), "-")
add(F, "Single TNT-equivalence factor reproducing all 16 published KG predictions: max", "MODEL", [], IC["paper_kg_reproduced_with_single_tnt_factor"]["max"], max(_fe), "-")
_zg = [0.1 * 1.1 ** i for i in range(60)]
_dlmax = max(abs(_kg(z)[0] * 101.3 / (101.3 * 808 * (1 + z * z / 20.25) / math.sqrt((1 + z * z / 0.048 ** 2) * (1 + z * z / 0.1024) * (1 + z * z / 1.8225))) - 1) for z in _zg)
add(F, "KG implementation vs Dlubal form, same p0, Z 0.1..30: max relative difference", "EXACT", [], True,
    IC["dlubal"]["max_rel_diff_same_p0"] < 1e-12 and _dlmax < 1e-12, note="%.1e" % _dlmax)
check(F, "Kinney-Graham peak incident overpressure validated against measured data (Wang et al. 2022) and the uncertainty factor "
         "(max measured/KG rounded up to 0.05) applied to the incident pressure of every SDOF case",
      _UF >= max(_ratios) and all(abs(c["ps_kpa"] - c["ps_kg_kpa"] * _UF) <= 0.002 + 1e-6 * c["ps_kpa"] for c in BL["cases"])
      and max(_fe) / min(_fe) - 1 < 0.02,
      note="ratios %.3f..%.3f (mean %.3f), factor %.2f; KG reproduces the paper's predictions with one TNT factor %.3f..%.3f; Dlubal "
           "form identical; CAVEATS: Semtex not TNT, charge suspended 1.25 m, only %.1f..%.1f kPa (Z %.1f..%.1f) covered, so cases "
           "(b)/(c) are extrapolated" % (min(_ratios), max(_ratios), sum(_ratios) / len(_ratios), _UF, min(_fe), max(_fe),
                                          KV["measured_range_kpa"][0], KV["measured_range_kpa"][1], KV["Z_tnt_eq_range"][0], KV["Z_tnt_eq_range"][1]))
_cases = {c["id"]: c for c in BL["cases"]}
_SO = dict(b=P["cage_standoff_roof_m"], c=P["cage_standoff_side_m"], c_end=P["cage_standoff_end_m"])
for cid, c in _cases.items():
    if cid in _SO:
        add(F, "Case %s burst distance = the cage standoff of its face" % cid, "EXACT", [], c["R_m"], _SO[cid], "m", tol=0.0)
    Z = c["R_m"] / c["W_kg"] ** (1 / 3)
    ps_, td_ = _kg(Z)
    ps_k0 = ps_ * _p0
    ps_k = ps_k0 * _UF
    pr_k = 2 * ps_k * (7 * _p0 + 4 * ps_k) / (7 * _p0 + ps_k)
    tds = td_ * c["W_kg"] ** (1 / 3) / 1000
    add(F, "Case %s: Z = R / W^(1/3)" % cid, "EXACT", [], c["Z"], Z, "m/kg^(1/3)")
    add(F, "Case %s: KG incident overpressure" % cid, "MODEL", [], c["ps_kg_kpa"], ps_k0, "kPa")
    add(F, "Case %s: incident overpressure x %.2f uncertainty factor" % (cid, _UF), "MODEL", [], c["ps_kpa"], ps_k, "kPa")
    add(F, "Case %s: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps" % cid, "MODEL", ["Rankine-Hugoniot"], c["pr_kpa"], pr_k, "kPa")
    add(F, "Case %s: positive-phase duration" % cid, "MODEL", [], c["td_ms"], tds * 1000, "ms")
    add(F, "Case %s: triangular-pulse impulse pr td / 2" % cid, "EXACT", [], c["impulse_pa_s"], 0.5 * pr_k * 1000 * tds, "Pa.s")
# integrator validation (closed forms)
IV = BL["integrator_validation"]
add(F, "Integrator: elastic step load gives DLF 2 (td = 1000 T)", "MODEL", ["undamped SDOF"], IV["step_load"]["dlf"], 2.0, "-", tol=0.005,
    note="tolerance 0.25 %: central differences at dt = T/100 and a finite (1000 T) triangular pulse")
add(F, "Integrator: short impulse x = I / (m omega) (td = T/1000)", "MODEL", [], IV["short_impulse"]["x_max_m"],
    IV["short_impulse"]["I_ns"] / (IV["model"]["M_kg"] * 2 * math.pi / IV["model"]["T_s"]), "m", rel=0.005)
_Iv, _Mv, _Kv = IV["elastic_plastic_impulse"]["I_ns"], IV["model"]["M_kg"], IV["model"]["K_n_per_m"]
_Ruv = IV["elastic_plastic_impulse"]["R_u_n"]
add(F, "Integrator: elastic-plastic impulse x = I^2/(2 m R_u) + x_el/2", "MODEL", ["energy balance"], IV["elastic_plastic_impulse"]["x_max_m"],
    _Iv ** 2 / (2 * _Mv * _Ruv) + _Ruv / _Kv / 2, "m", rel=0.005)
check(F, "SDOF integrator reproduces DLF 2, I/(m omega) and the elastic-plastic impulse solution within 0.5 %",
      abs(IV["step_load"]["dlf"] - 2) <= 0.01 and abs(IV["short_impulse"]["ratio"] - 1) <= 0.005
      and abs(IV["elastic_plastic_impulse"]["ratio"] - 1) <= 0.005,
      note="DLF %.4f, impulse ratio %.4f, elastic-plastic ratio %.4f" % (IV["step_load"]["dlf"], IV["short_impulse"]["ratio"],
                                                                        IV["elastic_plastic_impulse"]["ratio"]))


def _rk4_sdof(M, K, Ru, klm_e, klm_p, F0, td, T, t_end):
    """Independent elastic-perfectly-plastic SDOF, classical RK4 on (x, v), plastic offset updated per step."""
    dt = min(T, td) / 200
    x = v = xp = 0.0
    yl = False
    t = 0.0
    xmax = 0.0
    vprev = 0.0
    rev = False

    def acc(tt, xx, kl):
        f = F0 * (1 - tt / td) if tt < td else 0.0
        r = max(-Ru, min(Ru, K * (xx - xp)))
        return (f - r) / (kl * M)
    while t < t_end or not rev:
        kl = klm_p if yl else klm_e
        k1x, k1v = v, acc(t, x, kl)
        k2x, k2v = v + dt / 2 * k1v, acc(t + dt / 2, x + dt / 2 * k1x, kl)
        k3x, k3v = v + dt / 2 * k2v, acc(t + dt / 2, x + dt / 2 * k2x, kl)
        k4x, k4v = v + dt * k3v, acc(t + dt, x + dt * k3x, kl)
        x += dt / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
        v += dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        t += dt
        if K * (x - xp) > Ru:
            xp, yl = x - Ru / K, True
        elif K * (x - xp) < -Ru:
            xp, yl = x + Ru / K, True
        xmax = max(xmax, abs(x))
        if t > td and vprev > 0 >= v:
            rev = True
        vprev = v
    return xmax


_B5 = 8 / 15                       # int 16 s^2 (1-s)^2 ds
_B9 = 128 / 315                    # int (16 s^2 (1-s)^2)^2 ds
for el in BL["elements"]:
    nm = el["name"].split(",")[0][:48]
    if el["kind"] == "plate":
        a, b, t = el["a_m"], el["b_m"], el["t_mm"] / 1000
        mp = SA["armox600_yield_mpa"] * 1e6 * t * t / 4
        qu = 48 * mp / (b * b * (math.sqrt(3 + (b / a) ** 2) - b / a) ** 2)
        add(F, "%s: yield-line q_u = 48 m_p / (b^2 (sqrt(3 + (b/a)^2) - b/a)^2)" % nm, "MODEL", ["yield line"], el["q_u_kpa"], qu / 1000, "kPa")
        _be, _al = roark_coeffs(a, b)
        Ke = E_st * t ** 3 / (_al * b ** 4)
        add(F, "%s: x_el = q_u / (E t^3 / (alpha b^4))" % nm, "MODEL", ["Roark 8a"], el["x_el_m"], qu / Ke, "m", tol=0.02 * el["x_el_m"],
            note=ROARK_TOL_NOTE)
        xr = min(b / 2 * (math.sqrt(3 + (b / a) ** 2) - b / a), a / 2)
        klm_e = (_B9 ** 2) / (_B5 ** 2)
        klm_p = (1 / 3 - xr / (3 * a)) / (1 / 2 - xr / (3 * a))
        add(F, "%s: K_LM elastic (8/15)^2 vs (128/315)^2 product shape" % nm, "EXACT", ["shape"], el["KLM_e"], klm_e, "-")
        add(F, "%s: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof" % nm, "EXACT", ["shape"], el["KLM_p"], klm_p, "-")
        M, K, Ru, area, half = el["mass_kg"], el["K_n_per_m"], el["R_u_n"], el["loaded_area_m2"], b / 2
    else:
        klm_e, klm_p = _B9 / _B5, (1 / 3) / (1 / 2)
        add(F, "%s: K_LM elastic 0.762 / plastic 0.667 (fixed-fixed beam)" % nm, "EXACT", ["shape"], el["KLM_e"], klm_e, "-")
        L_ = el["span_m"]
        K = 384 * E_st * el["I_mm4"] * 1e-12 / L_ ** 3
        # exact plastic moment of the T (plate 40 t + web + outer flange) at S355
        tp = el["plate_t_mm"]
        parts = [(40 * tp, tp, 0.0), (el["web_mm"][1], el["web_mm"][0], tp), (el["flange_mm"][0], el["flange_mm"][1], tp + el["web_mm"][0])]
        Atot = sum(w * h for w, h, _ in parts)
        acc_ = 0.0
        for w, h, z0 in parts:                     # PNA: equal areas
            if acc_ + w * h >= Atot / 2:
                zp = z0 + (Atot / 2 - acc_) / w
                break
            acc_ += w * h
        Smm3 = sum(w * h * abs(z0 + h / 2 - zp) if not (z0 < zp < z0 + h) else w * ((zp - z0) ** 2 + (z0 + h - zp) ** 2) / 2
                   for w, h, z0 in parts)
        Mp = Smm3 * SA["s355_fy_mpa"] * 1e-3
        add(F, "%s: plastic moment (exact PNA, all at 355 MPa)" % nm, "EXACT", ["S355"], el["M_p_nm"], Mp, "N.m")
        Ru = 16 * Mp / L_
        add(F, "%s: R_u = 16 M_p / L" % nm, "EXACT", [], el["R_u_n"], Ru, "N")
        M, area, half = el["mass_kg"], el["loaded_area_m2"], L_ / 2
    for cid, cr in el["cases"].items():
        c = _cases[cid]
        F0 = c["pr_kpa"] * 1000 * area
        T = 2 * math.pi * math.sqrt(klm_e * M / K)
        tds = c["td_ms"] / 1000
        xm = _rk4_sdof(M, K, Ru, klm_e, klm_p, F0, tds, T, tds + 2 * T)
        add(F, "%s, case %s: peak displacement (independent RK4)" % (nm, cid), "MODEL", ["SDOF"], cr["x_max_mm"], xm * 1000, "mm",
            tol=max(0.02 * cr["x_max_mm"], 0.01),
            note="tolerance 2 %: central differences vs RK4, K_LM switch at first yield")
        th = math.degrees(math.atan(xm / half))
        lim = el["limits"]
        ok = (xm / el["x_el_m"] <= lim["mu"]) and (th <= lim["theta_deg"])
        add(F, "%s, case %s: within mu <= %g and theta <= %g deg" % (nm, cid, lim["mu"], lim["theta_deg"]), "MODEL", [],
            cr["within_limits"], ok, note="mu %.2f, theta %.2f deg (RK4)" % (xm / el["x_el_m"], th))



def _load(W, R):
    Z = R / W ** (1 / 3)
    ps_, td_ = _kg(Z)
    psk = ps_ * _p0 * _UF
    return 2 * psk * (7 * _p0 + 4 * psk) / (7 * _p0 + psk), td_ * W ** (1 / 3) / 1000


def _el_model(el):
    if el["kind"] == "plate":
        a, b, t = el["a_m"], el["b_m"], el["t_mm"] / 1000
        mp = SA["armox600_yield_mpa"] * 1e6 * t * t / 4
        qu = 48 * mp / (b * b * (math.sqrt(3 + (b / a) ** 2) - b / a) ** 2)
        _be, _al = roark_coeffs(a, b)
        Ke = E_st * t ** 3 / (_al * b ** 4)
        xr = min(b / 2 * (math.sqrt(3 + (b / a) ** 2) - b / a), a / 2)
        return dict(M=el["mass_kg"], K=Ke * a * b, Ru=qu * a * b, ke=(_B9 ** 2) / (_B5 ** 2),
                    kp=(1 / 3 - xr / (3 * a)) / (1 / 2 - xr / (3 * a)), A=a * b, half=b / 2, xel=qu / Ke)
    return dict(M=el["mass_kg"], K=el["K_n_per_m"], Ru=el["R_u_n"], ke=_B9 / _B5, kp=(1 / 3) / (1 / 2), A=el["loaded_area_m2"],
                half=el["span_m"] / 2, xel=el["R_u_n"] / el["K_n_per_m"])


def _rk_ratio(el, md, W, R):
    pr, td = _load(W, R)
    T = 2 * math.pi * math.sqrt(md["ke"] * md["M"] / md["K"])
    xm = _rk4_sdof(md["M"], md["K"], md["Ru"], md["ke"], md["kp"], pr * 1000 * md["A"], td, T, td + 2 * T)
    return max(xm / md["xel"] / el["limits"]["mu"], math.degrees(math.atan(xm / md["half"])) / el["limits"]["theta_deg"])


_grid = lambda s0: [round(s0 + 0.05 * i, 4) for i in range(int(round((3.0 - s0) / 0.05)) + 1)]
PL = BL["protection_limit"]
_STO = dict(roof=P["cage_standoff_roof_m"], side=P["cage_standoff_side_m"], end=P["cage_standoff_end_m"])
for el in BL["elements"]:
    nm = el["name"].split(",")[0][:48]
    md = _el_model(el)
    for cid, cr in el["cases"].items():
        if "envelope" not in cr:
            continue
        c = _cases[cid]
        rr = [(_rk_ratio(el, md, c["W_kg"], R), R) for R in _grid(c["R_m"])]
        worst = max(rr)
        add(F, "%s, case %s: worst limit ratio over burst distances %.2f..3 m (independent RK4)" % (nm, cid, c["R_m"]), "MODEL", ["SDOF"],
            cr["envelope"]["limit_ratio"], worst[0], "-", tol=max(0.02 * cr["envelope"]["limit_ratio"], 0.005),
            note="RK4 worst at %.2f m (published %.2f m); tolerance 2 %%" % (worst[1], cr["envelope"]["R_worst_m"]))
        add(F, "%s, case %s: within limits at every burst distance >= standoff" % (nm, cid), "MODEL", [],
            cr["envelope"]["within_limits"], worst[0] <= 1.0)
    pe = PL["elements"][el["name"]]
    add(F, "%s: design standoff of its face" % nm, "EXACT", [], pe["standoff_m"], _STO[pe["face"]], "m", tol=0.0)
    wm = pe["w_max_envelope_kg"]
    if wm > 0:
        ok_lo = all(_rk_ratio(el, md, 0.97 * wm, R) <= 1.0 for R in _grid(pe["standoff_m"]))
        bad_hi = any(_rk_ratio(el, md, 1.05 * wm, R) > 1.0 for R in _grid(pe["standoff_m"]))
        add(F, "%s: largest surviving charge %.4f kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= %.2f m)"
            % (nm, wm, pe["standoff_m"]), "MODEL", ["SDOF"], True, ok_lo and bad_hi)
for f_, fr in PL["faces"].items():
    pls = [v["w_max_envelope_kg"] for k, v in PL["elements"].items() if v["face"] == f_ and v["kind"] == "plate"]
    add(F, "Protection limit, %s plate fields = min over the fields" % f_, "EXACT", [], fr["plates_w_max_kg"], min(pls), "kg", tol=0.0)
    add(F, "Protection limit, %s plates survive the %.1f kg threat (published flag)" % (f_, fr["threat_kg"]), "EXACT", [],
        fr["plates_survive_threat"], min(pls) >= fr["threat_kg"])
add(F, "Published protection statement carries the roof, side and end plate limits", "EXACT", [], True,
    all(("%.2f kg" % PL["faces"][f_]["plates_w_max_kg"]) in PL["statement"] for f_ in ("roof", "side"))
    and ("%.3f kg" % PL["faces"]["end"]["plates_w_max_kg"]) in PL["statement"])

# ---- V5 FINAL MODEL: heavy-damage / no-breach threshold, added cases, threshold tables, protection statements ----
DT = BL["damage_thresholds"]
_LH = DT["limit_sets"]["heavy_no_breach"]
axiom(F, "heavy-damage / no-breach threshold, steel plates (PDC-TR 06-08 / UFC 3-340-02 categories, APPROXIMATE)",
      _LH["plate"]["theta_deg"], "deg support rotation (no ductility limit set)", "owner (V5 FINAL MODEL)",
      note="mu at the threshold is published in damage_thresholds")
axiom(F, "heavy-damage / no-breach threshold, stiffeners (PDC-TR 06-08 heavy damage, compact steel members, APPROXIMATE, to be verified)",
      _LH["stiffener"]["mu"], "ductility (theta <= %g deg)" % _LH["stiffener"]["theta_deg"], "coordinator decision (V5 FINAL MODEL)")
axiom(F, "moderate-damage limits, plates / stiffeners", BL["elements"][0]["limits"]["theta_deg"],
      "deg plates (mu <= %g); stiffeners mu <= 3, theta <= 3 deg" % BL["elements"][0]["limits"]["mu"], "blast_sdof A (owner values)")
add(F, "Every element carries the heavy limits (plates theta 12 deg, no mu; stiffeners mu 12, theta 10 deg)", "EXACT", [], True,
    all((el["limits_heavy"]["mu"], el["limits_heavy"]["theta_deg"]) == ((None, 12.0) if el["kind"] == "plate" else (12.0, 10.0))
        for el in BL["elements"]))
_ADD = dict(e15_side=(1.5, P["cage_standoff_side_m"], "side"), f3_side=(3.0, P["cage_standoff_side_m"], "side"),
            f3_roof=(3.0, P["cage_standoff_roof_m"], "roof"))
for cid, (W_, R_, f_) in _ADD.items():
    c = _cases[cid]
    add(F, "Added case %s: %g kg at the %s cage standoff %.2f m" % (cid, W_, f_, R_), "EXACT", [], True,
        c["W_kg"] == W_ and c["R_m"] == R_ and next(cd for cd in BL["case_definitions"] if cd["id"] == cid)["faces"] == [f_])


def _ratio_lim(xm, md, lim):
    th = math.degrees(math.atan(xm / md["half"]))
    return max(xm / md["xel"] / lim["mu"] if lim["mu"] is not None else 0.0, th / lim["theta_deg"])


def _rk_ratio_lim(md, lim, W, R):
    pr, td = _load(W, R)
    T = 2 * math.pi * math.sqrt(md["ke"] * md["M"] / md["K"])
    xm = _rk4_sdof(md["M"], md["K"], md["Ru"], md["ke"], md["kp"], pr * 1000 * md["A"], td, T, td + 2 * T)
    return _ratio_lim(xm, md, lim)


_TH = DT["tables"]["heavy_no_breach"]
_TM = DT["tables"]["moderate"]
for el in BL["elements"]:
    nm = el["name"].split(",")[0][:48]
    md = _el_model(el)
    lh = el["limits_heavy"]
    for cid, cr in el["cases"].items():
        if "envelope_heavy" not in cr:
            continue
        c = _cases[cid]
        rr = max((_rk_ratio_lim(md, lh, c["W_kg"], R), R) for R in _grid(c["R_m"]))
        add(F, "%s, case %s: worst no-breach limit ratio over %.2f..3 m (independent RK4)" % (nm, cid, c["R_m"]), "MODEL", ["SDOF"],
            cr["envelope_heavy"]["limit_ratio"], rr[0], "-", tol=max(0.02 * cr["envelope_heavy"]["limit_ratio"], 0.005),
            note="RK4 worst at %.2f m; tolerance 2 %%" % rr[1])
        add(F, "%s, case %s: within the no-breach threshold at every burst distance (published flag)" % (nm, cid), "MODEL", [],
            cr["envelope_heavy"]["within_limits"], rr[0] <= 1.0)
    th_ = _TH[el["name"]]
    add(F, "%s: no-breach table standoff = its face standoff" % nm, "EXACT", [], th_["standoff_m"], _STO[el["face"]], "m", tol=0.0)
    wm = th_["w_max_envelope_kg"]
    if 0 < wm and not th_["at_least"]:
        ok_lo = all(_rk_ratio_lim(md, lh, 0.97 * wm, R) <= 1.0 for R in _grid(th_["standoff_m"]))
        bad_hi = any(_rk_ratio_lim(md, lh, 1.05 * wm, R) > 1.0 for R in _grid(th_["standoff_m"]))
        add(F, "%s: largest charge within the no-breach threshold %.4f kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, "
               "every distance >= %.2f m)" % (nm, wm, th_["standoff_m"]), "MODEL", ["SDOF"], True, ok_lo and bad_hi)
    add(F, "%s: no-breach charge >= moderate-damage charge" % nm, "EXACT", [], True, wm >= _TM[el["name"]]["w_max_envelope_kg"] - 1e-9)
    add(F, "%s: moderate table = protection-limit value" % nm, "EXACT", [], _TM[el["name"]]["w_max_envelope_kg"],
        PL["elements"][el["name"]]["w_max_envelope_kg"], "kg", tol=0.0)
PS = BL["protection_statement"]
_SFOF = lambda el: ("rear_door" if el["name"].lower().startswith("rear door") else
                    dict(roof="roof", side="sides", end="ends")[el["face"]])
add(F, "Protection statements published for roof, sides, ends and rear door", "EXACT", [], True,
    sorted(PS) == sorted(["roof", "sides", "ends", "rear_door"]))
for sf, ps in PS.items():
    els = [el for el in BL["elements"] if _SFOF(el) == sf]
    for key, tab in (("moderate", _TM), ("heavy_no_breach", _TH)):
        add(F, "%s: %s face limit = min over its plate fields and stiffeners" % (sf, key), "EXACT", [], ps[key]["face_w_max_kg"],
            min(tab[el["name"]]["w_max_envelope_kg"] for el in els), "kg", tol=0.0)
    rt = ps["reference_threat"]
    rows = [r for r in BL["case_table"][rt["case"]]["rows"] if r["statement_face"] == sf]
    add(F, "%s: reference threat %.1f kg at %.2f m: within moderate damage (flag from the case table)" % (sf, rt["W"], rt["R_m"]),
        "EXACT", [], rt["within_moderate"], all(r["moderate"]["within_limits"] for r in rows))
    add(F, "%s: reference threat: within the no-breach threshold (flag from the case table)" % sf, "EXACT", [], rt["within_no_breach"],
        all(r["heavy_no_breach"]["within_limits"] for r in rows))
    add(F, "%s: reference threat = %s" % (sf, "1.5 kg FPV top attack at the roof standoff" if sf == "roof" else "0.5 kg at the cage"),
        "EXACT", [], True, (rt["W"], rt["R_m"]) == ((1.5, P["cage_standoff_roof_m"]) if sf == "roof" else
                                                     (0.5, _STO["side"] if sf == "sides" else _STO["end"])))
    txt = ps["protection_statement"]
    _fmtkg = lambda v: ("%.3f kg" % v) if v < 0.1 else ("%.2f kg" % v)
    add(F, "%s: statement carries both face limits, the reference threat and the screening caveat" % sf, "EXACT", [], True,
        _fmtkg(ps["moderate"]["face_w_max_kg"]) in txt and _fmtkg(ps["heavy_no_breach"]["face_w_max_kg"]) in txt
        and ("%.1f kg" % rt["W"]) in txt and "not a test" in txt and "does not predict fracture of the Armox 600T" in txt)
check(F, "Blast thresholds published: moderate-damage and heavy-damage / no-breach charge per element and per face (worst burst "
         "distance standoff..3 m), added cases e15_side / f3_side / f3_roof, and a protection statement per face",
      len(_TH) == len(BL["elements"]) == len(_TM) and all(k in _cases for k in _ADD) and sorted(PS) == sorted(["roof", "sides", "ends", "rear_door"]),
      note="; ".join("%s %s / %s kg" % (sf, PS[sf]["moderate"]["face_w_max_kg"], PS[sf]["heavy_no_breach"]["face_w_max_kg"])
                     for sf in ("roof", "sides", "ends", "rear_door")) + " (moderate / no-breach, TNT eq.); SDOF screening, not a test")

# Requirement check: nominal ground pressure (FM-SYS-011 / FM-CHS-010)
_gp_m = (P["gp_max_kpa"] - gp) / P["gp_max_kpa"]
check("Mobility", "Nominal ground pressure <= %g kPa with >= %g %% margin (FM-SYS-011, V4b rule)" % (P["gp_max_kpa"], 100 * P["gp_margin_min"]),
      gp <= P["gp_max_kpa"] and _gp_m >= P["gp_margin_min"],
      note="%.2f kPa with %.2f m track contact: margin %.2f %%" % (gp, P["track_contact_len_m"], 100 * _gp_m))
check("Mobility", "Baseline target: nominal ground pressure margin >= %g %% to %g kPa (baseline genset)"
      % (100 * P["gp_margin_target"], P["gp_max_kpa"]), _gp_m >= P["gp_margin_target"],
      note="%.2f kPa at %.0f kg: margin %.2f %%, %.1f kg over the target mass" % (gp, m_gross, 100 * _gp_m,
                                                                          m_gross - P["gp_max_kpa"] * (1 - P["gp_margin_target"]) * 1000 * _A_ct / g))
# ---- RE-BASELINE design rule: lowest gross over the band-width grid, shortest compliant contact length at each width ----
F = "Mobility"
DR = S["design_rule"]
_Lc0, _wtr = P["track_contact_len_m"], P["track_width_m"]
axiom(F, "design rule: width grid start / step, contact step, L/C limit, MMP limit (FM-SYS-012)", P["track_width_rule_from_m"],
      "m (step %g m to (OAW max - gap) / 2; contact step %g m; L/C <= %g; MMP <= %g kPa)" % (P["track_width_rule_step_m"], P["contact_len_rule_step_m"],
                                                                                         P["length_to_centres_max"], P["mmp_max_kpa"]), "owner task (RE-BASELINE)")
add(F, "Width grid upper bound = (OAW max 2.25 m - inner gap) / 2", "EXACT", [], DR["w_max_m"], (P["cage_oaw_max_m"] - P["track_inner_gap_m"]) / 2, "m", tol=1e-4)
_nchk = 0
for gr_ in DR["grid"]:
    C_ = P["track_inner_gap_m"] + gr_["track_width_m"]
    add(F, "Grid w %.2f m: contact steps start at floor(1.80 C, 0.05 m)" % gr_["track_width_m"], "EXACT", [], gr_["L_start_m"],
        math.floor(round(P["length_to_centres_max"] * C_ / P["contact_len_rule_step_m"], 6)) * P["contact_len_rule_step_m"], "m", tol=1e-9)
    for st_ in gr_["steps"]:
        if "gross_exact_kg" not in st_:
            continue
        gp_ = st_["gross_exact_kg"] * g / (2 * st_["contact_len_m"] * gr_["track_width_m"]) / 1000
        mm_ = mmp(st_["gross_exact_kg"] * g / 1000, P["road_wheels_per_side"], gr_["track_width_m"], P["track_pitch_m"], P["road_wheel_dia_m"])
        ok_ = (P["gp_max_kpa"] - gp_) / P["gp_max_kpa"] >= P["gp_margin_target"] - 2e-4 and mm_ <= P["mmp_max_kpa"] and \
            st_["contact_len_m"] / C_ <= P["length_to_centres_max"] + 1e-9
        if abs((P["gp_max_kpa"] - gp_) / P["gp_max_kpa"] - P["gp_margin_target"]) > 2e-4:      # flag only away from the rounding edge
            _nchk += 1
            add(F, "Grid w %.2f / L %.2f m: meets GP margin >= 8 %%, MMP <= 50 kPa, L/C <= 1.80 (from its published gross)"
                % (gr_["track_width_m"], st_["contact_len_m"]), "EXACT", ["GP, Rowland MMP"], st_["meets"], ok_,
                note="%.0f kg: %.3f kPa, MMP %.2f kPa, L/C %.3f" % (st_["gross_exact_kg"], gp_, mm_, st_["contact_len_m"] / C_))
_feas = [gr_ for gr_ in DR["grid"] if gr_["selected"]]
_best = min(_feas, key=lambda gr_: (round(gr_["selected"]["gross_exact_kg"], 6), gr_["track_width_m"]))
add(F, "Selected band width = the lowest-gross feasible grid entry (ties: narrower)", "EXACT", [], _wtr, _best["track_width_m"], "m", tol=1e-9,
    note="%d of %d widths feasible; lowest gross %.2f kg" % (len(_feas), len(DR["grid"]), _best["selected"]["gross_exact_kg"]))
add(F, "Selected contact length = the shortest compliant step at that width", "EXACT", [], _Lc0, _best["selected"]["contact_len_m"], "m", tol=1e-9)
add(F, "Published gross = the selected grid entry's gross", "EXACT", [], S["mass"]["m_gross_exact_kg"], _best["selected"]["gross_exact_kg"], "kg", tol=0.006)
_selg = [gr_ for gr_ in DR["grid"] if abs(gr_["track_width_m"] - _wtr) < 1e-9][0]
_last = _selg["steps"][-1]
add(F, "At the selected width the next shorter step misses a rule (or none is shorter)", "EXACT", [], True,
    (not _last.get("meets", False)) and (_last["contact_len_m"] < _Lc0 - 1e-9 or len(_selg["steps"]) == 1),
    note="next step %.2f m: %s" % (_last["contact_len_m"], {k_: _last.get(k_) for k_ in ("gp_margin_pct", "mmp_kpa", "L_over_C")}))
_mmp_sel = mmp(mg_N / 1000, P["road_wheels_per_side"], _wtr, P["track_pitch_m"], P["road_wheel_dia_m"])
check(F, "Requirements at the selected design: GP margin >= 8 % to 15 kPa (FM-SYS-011), MMP <= 50 kPa (FM-SYS-012), L/C <= 1.80, "
         "OAW = gap + 2 w <= 2.25 m", _gp_m >= P["gp_margin_target"] and _mmp_sel <= P["mmp_max_kpa"] and _Lc0 / P["track_centres_m"] <= 1.8 + 1e-9
      and P["track_inner_gap_m"] + 2 * _wtr <= P["cage_oaw_max_m"] + 1e-9,
      note="w %.2f m, L %.2f m: GP %.3f kPa (margin %.2f %%), MMP %.2f kPa, L/C %.3f, OAW over the tracks %.3f m" % (_wtr, _Lc0, gp, 100 * _gp_m,
           _mmp_sel, _Lc0 / P["track_centres_m"], P["track_inner_gap_m"] + 2 * _wtr))
add(F, "Grid claims checked (steps away from the rounding edge)", "EXACT", [], True, _nchk > 0, note="%d steps" % _nchk)
add(F, "Ground-pressure mass headroom to the 8 % target = 15 kPa x 0.92 x 2 L w / g - gross", "EXACT", [],
    S["performance"]["ground_pressure_mass_headroom_to_target_kg"],
    P["gp_max_kpa"] * (1 - P["gp_margin_target"]) * 1000 * 2 * _Lc0 * _wtr / g - S["mass"]["m_gross_exact_kg"], "kg", tol=0.06)
add(F, "MMP <= 50 kPa flag (FM-SYS-012)", "EXACT", [], S["performance"]["mmp_ok"], _mmp_sel <= P["mmp_max_kpa"])

# ---- RE-BASELINE mass spiral: genset rating, rear-bay length, cell (least fixed point) ----
F = "Genset and fuel"
axiom(F, "genset specific mass (anchored on the ASSUMED 20 kW / 190 kg set), rating step and start", P["gen_kg_per_kw"],
      "kg/kW (step %g kW from %g kW)" % (P["gen_kw_step"], P["gen_kw_from"]), "params (RE-BASELINE, ASSUMED linear)")
add(F, "Genset mass = 9.5 kg/kW x rating", "EXACT", [], P["m_gen"], P["gen_kg_per_kw"] * P["gen_kw"], "kg", tol=1e-6)
_Pf = P["rolling_coeff_firm_field"] * mg_N * v_cr / eta
_bal = P["gen_kw"] * 1000 * P["rectifier_eff"] - _Pf - Ph_gen / P["dcdc_eff"]
_bal_lo = (P["gen_kw"] - P["gen_kw_step"]) * 1000 * P["rectifier_eff"] - _Pf - Ph_gen / P["dcdc_eff"]
add(F, "Genset rating = smallest 0.5 kW step from 20 kW with the firm-field balance incl. the cooling kit >= 1500 W at 15 km/h", "EXACT", [], True,
    _bal >= P["gen_balance_firm_min_kw"] * 1000 - 1e-6 and (_bal_lo < P["gen_balance_firm_min_kw"] * 1000 or P["gen_kw"] <= P["gen_kw_from"] + 1e-9),
    note="%.1f kW: %.0f W; %.1f kW: %.0f W" % (P["gen_kw"], _bal, P["gen_kw"] - P["gen_kw_step"], _bal_lo))
add(F, "Firm-field balance published (calc.py genset rule) = recomputed", "EXACT", [], S["genset_rule"]["firm_balance_w"], _bal, "W", tol=6.0,
    note="tolerance 6 W: calc.py and electrical.py use the published cruise power rounded to 0.01 kW (+-5 W)")
add(F, "Firm-field balance (electrical.py) = recomputed", "EXACT", [], EL["power_budget_w"]["genset_balance_cruise_firm_field_w"], _bal, "W", tol=6.0)
add(F, "Firm-field cruise speed unchanged (no requirement change needed for FM-SYS-002)", "EXACT", [], S["genset_rule"]["speed_change"] is None,
    _bal >= P["gen_balance_firm_min_kw"] * 1000)
MSP = S["mass_spiral"]
add(F, "Mass spiral converged: the last iteration reproduces the published genset rating and rear-bay length", "EXACT", [], True,
    MSP["converged"] and abs(MSP["history"][-1]["gen_kw_rule"] - P["gen_kw"]) < 1e-9 and abs(MSP["history"][-1]["bay_rule_m"] - P["bay_rear_l_m"]) < 1e-9,
    note="%d iterations" % MSP["iterations"])
F = "Battery packaging"
BYR = S["bay_rule"]
_Vu = P["bay_under_n"] * P["bay_under_w_m"] * P["bay_under_h_m"] * ((P["cap_len"] + 2 * _tw_) - 0.400) * 1000
_need_r = S["battery"]["pack_kwh"] * 1000 / P["pack_wh_per_l_min"] - _Vu
_Ar = P["bay_rear_w_m"] * P["bay_rear_h_m"] * 1000
add(F, "Rear-bay litres needed = pack Wh / 160 Wh/L - under-floor litres", "EXACT", [], BYR["required_rear_l"], _need_r, "L", tol=0.006)
add(F, "Rear-bay length = smallest 0.01 m step from 0.40 m holding the needed litres (0.90 x 0.25 m section)", "EXACT", [], P["bay_rear_l_m"],
    max(P["bay_rear_l_rule_from_m"], math.ceil(round(_need_r / _Ar / 0.01, 6)) * 0.01), "m", tol=1e-9)
add(F, "Rear-bay litres added vs V5 (0.40 m)", "EXACT", [], BYR["added_l_vs_v5"], (P["bay_rear_l_m"] - 0.40) * _Ar, "L", tol=0.006)
_xr = -((P["cap_len"] + 2 * _tw_) / 2 + P["bay_rear_x0_gap_m"] + P["bay_rear_l_m"])
add(F, "Rear-bay rear face x = -(capsule ext / 2 + 10 mm barrier + bay length)", "EXACT", [], BYR["x_rear_m"], _xr, "m", tol=6e-5)
check(F, "Rear bay inside the track end (rear extremity unchanged by the bay) and the pack fits 160 Wh/L in the bays",
      -_xr <= P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2 + 1e-9 and S["battery_packaging"]["fits_with_rear_bay"],
      note="bay rear face x %.3f m, track end x %.3f m; %s Wh/L" % (_xr, -(P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2),
                                                                  S["battery_packaging"]["required_wh_per_l_with_rear_bay"]))
axiom(F, "added cells EVE LF125 (125 Ah) / LF160 (160 Ah)", 125.0, "Ah (LF125 200.7 x 33.25 x 172.0 mm, 2.39 kg; LF160 173.9 x 53.9 x 153.5 mm, 3.0 kg)",
      "https://evlithium.com/LiFePO4-Battery/eve-lf125-125ah-lifepo4-battery-cell.html ; https://new.lifepo4.com.au/?p=5298")
add(F, "LF125 lies flat in the 120 mm under-floor bays (<= 105 mm stack) and fits the 240 mm bay width", "EXACT", [], True,
    33.25 <= 105.0 and min(200.7, 172.0) <= P["bay_under_w_m"] * 1000)
add(F, "Battery cell split in proportion to the bay volumes", "EXACT", [], P["batt_cells_bays"][0],
    int(round(P["batt_cells_series"] * _Vu / (_Vu + P["bay_rear_l_m"] * _Ar) / 2)), "cells", tol=0.0)

# ---- RE-BASELINE wheel end: press-on tyre capacity, wheel bearings, spindle ----
F = "Suspension"
WE = S["wheel_end"]
_Fst = max(MDS["max_wheel_load_n"], S["variants"][P["variant_name"]]["max_wheel_load_n"])
_cap = P["tyre_cap_ref_kg"] * P["wheel_w_mm"] / P["tyre_cap_ref_w_mm"] * g
axiom(F, "press-on tyre capacity (Camso 14x5x10, 25 km/h, lower of load / steering wheel)", P["tyre_cap_ref_kg"], "kg per %g mm width"
      % P["tyre_cap_ref_w_mm"], P["tyre_cap_url"], note="column assignment from the extracted catalogue table; scaled linearly with width (ASSUMED)")
add(F, "Tyre utilisation = peak static wheel / catalogue capacity scaled to the width", "EXACT", [], WE["tyre"]["util"], _Fst / _cap, "-")
_r0 = (P["road_wheel_dia_m"] - 2 * P["track_band_t_m"]) * 1000 / 2
_spr = P["wheel_w_mm"] - P["brg_T_mm"]
_F3w = 3.0 * _Fst
_Fr3 = _F3w / 2 + P["brg_lat_frac_3g"] * _F3w * _r0 / _spr
_P0 = max(_Fr3, 0.5 * _Fr3 + P["brg_Y0"] * P["brg_lat_frac_3g"] * _F3w)
add(F, "Wheel bearing static safety C0 / P0 at 3 g (lateral 0.30 x vertical at the contact radius)", "MODEL", ["ISO 76 form"], WE["bearings"]["s0"],
    P["brg_C0_kn"] * 1000 / _P0, "-")
_Frr = _Fst / 2 + P["brg_lat_frac_run"] * _Fst * _r0 / _spr
_Pd = _Frr if P["brg_lat_frac_run"] * _Fst / _Frr <= P["brg_e"] else 0.4 * _Frr + P["brg_Y"] * P["brg_lat_frac_run"] * _Fst
_L10 = (P["brg_C_kn"] * 1000 / _Pd) ** (10 / 3) * 1e6 * math.pi * 2 * _r0 / 1e6
add(F, "Wheel bearing L10 life (km) at the peak static wheel, lateral 0.10 x", "MODEL", ["ISO 281 basic"], WE["bearings"]["L10_km"], _L10, "km", rel=0.01)
_lev = P["susp_wheel_y0_mm"] + P["wheel_w_mm"] / 2 - (P["susp_arm_y_mm"] + P["susp_arm_od_mm"] / 2)
_ssp = _F3w * _lev / (math.pi * P["spindle_d_mm"] ** 3 / 32)
add(F, "Spindle 45 mm bending stress at 3 g (arm outer face to the wheel centre plane)", "MODEL", ["cantilever"], WE["spindle"]["sigma_mpa"], _ssp, "MPa")
check(F, "Wheel end: tyre load <= catalogue capacity at 25 km/h, bearings s0 >= 2 and L10 >= 10 000 km (ASSUMED requirement), spindle <= 0.8 x fy / 1.5",
      _Fst <= _cap and P["brg_C0_kn"] * 1000 / _P0 >= P["brg_s0_min"] and _L10 >= P["brg_life_min_km"] and _ssp <= 0.8 * P["spindle_fy_mpa"] / 1.5,
      note="tyre %.2f, s0 %.2f, L10 %.3g km, spindle %.3f; the 3 g shock on the tyre is not covered by its rating"
           % (_Fst / _cap, P["brg_C0_kn"] * 1000 / _P0, _L10, _ssp / (0.8 * P["spindle_fy_mpa"] / 1.5)))

# ---- RE-BASELINE envelope: OAL over the tow lugs, departure angle ----
F = "Transport"
V_ = S["vehicle"]
_cageL = S["cage"]["envelope_m"][0]
_rear_ext = max(P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2, -_xr, -S["chassis"]["rear_tow_frame"]["lug_tip_x_m"],
                -S["bay_hood"]["x_m"][0] if S.get("bay_hood") else 0.0)     # FINAL PASS: bay hood rear panel
add(F, "Overall length over the tow lugs = cage/2 + front module + 86 mm (lug) + rear extremity", "EXACT", [], V_["overall_len_over_tow_lugs_m"],
    _cageL / 2 + P["front_module_len_m"] + P["tow_front_lug_beyond_front_m"] + _rear_ext, "m")
add(F, "Overall length over the tow lugs at the V5 geometry (V5 lug: 0.086 m beyond the guard face) reproduces the owner's 4.353 m", "EXACT", [], True,
    abs(_cageL / 2 + P["front_module_len_m"] + 0.086 + (2.60 / 2 + P["drive_sprocket_offset_m"] + 0.22) - 4.353) < 5e-4)   # CAD RE-BASELINE: V5 lug (outer radius 42 mm) 0.086 m, history
_rr = P["road_wheel_dia_m"] / 2
_c5x = P["track_contact_len_m"] / 2
_run = math.degrees(math.atan2(P["sprocket_raise_m"], P["drive_sprocket_x_abs_m"] - _c5x))
_bpts = [(-_xr, P["ground_clearance_m"]), (-RTF_["beam_x_m"][0], RTF_["beam_z_m"][0]), (-RTF_["lug_tip_x_m"], RTF_["lug_z_m"][0])]
if S.get("bay_hood"):
    _bpts.append((-S["bay_hood"]["x_m"][0], S["bay_hood"]["z_tongue_bottom_m"]))     # FINAL PASS: hood tongue bottom
_bang = []
for xq_, zq_ in _bpts:
    dx_, dz_ = xq_ - _c5x, zq_ - _rr
    if dx_ > 0 and math.hypot(dx_, dz_) > _rr:
        _bang.append(math.degrees(math.atan2(dz_, dx_) + math.asin(_rr / math.hypot(dx_, dz_))))
add(F, "Track rear run angle = atan(raise / (x_sprocket - L/2)) (wheel 5 to the sprocket envelope, equal radii)", "EXACT", [], V_["track_rear_run_deg"], _run, "deg")
add(F, "Departure angle, body-limited = smallest tangent from the rear bay bottom rear corner / tow-frame beam / lug tip / bay hood tongue over the wheel-5 envelope",
    "EXACT", [], V_["departure_angle_body_limited_deg"], min(_bang), "deg")
add(F, "Departure angle = min(track rear run, body-limited) (CAD FINDINGS CLOSED construct, measured in CAD)", "EXACT", [], V_["departure_angle_deg"],
    min(_run, min(_bang)), "deg")
add(F, "Rear door clear width (owner data 895 mm) used by electrical.py", "EXACT", [], EL["assumptions"]["door_w_m"], 0.895, "m", tol=1e-9)

# ---- RE-BASELINE stability: CG height from itemised z, side-slope and grade tipping (MIL-DTL-62013E para 3.5.15, ASSUMED) ----
F = "Stability"
STB = ST["stability"]
axiom(F, "stability requirement: side slope / grade (MIL-DTL-62013E(AT) para 3.5.15, ASSUMED applicable)", STB["requirement"]["side_slope"],
      "(grade %g)" % STB["requirement"]["grade"], STB["requirement"]["source"])
for _mast in ("stowed", "deployed"):
    SB_ = STB[_mast]
    its_ = SB_["items"]
    _m = sum(i_["mass_kg"] for i_ in its_)
    _h = sum(i_["mass_kg"] * i_["z_m"] for i_ in its_) / _m
    _y = sum(i_["mass_kg"] * i_["y_m"] for i_ in its_) / _m
    _x = sum(i_["mass_kg"] * i_["x_m"] for i_ in its_) / _m
    add(F, "Mast %s: stability items close on the gross" % _mast, "EXACT", [], SB_["mass_kg"], m_gross, "kg", tol=0.6)
    add(F, "Mast %s: CG height = sum(m z) / sum(m) over the itemised lines" % _mast, "EXACT", [], SB_["cg_h_m"], _h, "m", tol=2e-4)
    _C = P["track_centres_m"]
    _Kr = 2 * P["road_wheels_per_side"] * k_w * (_C / 2) ** 2
    _Kp = 2 * k_w * sum(x * x for x in MDS["wheel_stations_m"])
    _Wt = _m * g

    def _tip(d_, K_, h_):
        lo_, hi_ = 0.0, math.radians(80)
        for _ in range(80):
            ph_ = (lo_ + hi_) / 2
            th_ = _Wt * h_ * math.sin(ph_) / max(K_ - _Wt * h_, 1e-9)
            if math.cos(ph_) * (d_ - h_ * th_) - math.sin(ph_) * h_ > 0:
                lo_ = ph_
            else:
                hi_ = ph_
        return math.tan(lo_)
    _tc = _tip(_C / 2 - abs(_y), _Kr, _h)
    _tg = min(_tip(_Lc0 / 2 + _x, _Kp, _h), _tip(_Lc0 / 2 - _x, _Kp, _h))
    add(F, "Mast %s: side-slope tipping tan (track centreline, body roll on the springs)" % _mast, "MODEL", ["static tipping"],
        SB_["rollover_tan_centreline"], _tc, "-")
    add(F, "Mast %s: grade tipping tan (worse of climbing / descending)" % _mast, "MODEL", ["static tipping"],
        min(SB_["grade_tipping_tan_climbing"], SB_["grade_tipping_tan_descending"]), _tg, "-")
    add(F, "Mast %s: SSF (C/2) / h" % _mast, "EXACT", [], SB_["ssf_track_centres"], (_C / 2) / _h, "-")
    check(F, "Mast %s: static tipping >= 30 %% side slope and >= 60 %% grade (MIL-DTL-62013E para 3.5.15, ASSUMED applicable)" % _mast,
          _tc >= STB["requirement"]["side_slope"] and _tg >= STB["requirement"]["grade"],
          note="CG h %.3f m; side slope tan %.3f (margin %+.0f %%), grade tan %.3f (margin %+.0f %%); static only" % (_h, _tc,
               100 * (_tc / 0.30 - 1), _tg, 100 * (_tg / 0.60 - 1)))

check("Genset variant", "Variant pack (packaging-limited) covers its sized energy and FM-SYS-009 40 km contingency",
      S["variants"]["genset_265kg_variant"]["battery_covers_sized"] and S["variants"]["genset_265kg_variant"]["contingency_40km_met"],
      note="%s Ah, margin %.2f %%, contingency %.1f km" % (S["variants"]["genset_265kg_variant"]["battery_cell_ah"],
            S["variants"]["genset_265kg_variant"]["battery_margin_pct"], S["variants"]["genset_265kg_variant"]["range_battery_hard_contingency_km"]))
check("Front module", "Winch rope procedure limit (25 deg) within the rail capacity angle", ST["front_module"]["procedure_limit_ok"],
      note="capacity angle %.1f deg" % ST["front_module"]["fairlead"]["rope_angle_max_deg_rails"])
check("Front module", "Low-profile winch clears the genset skid", ST["front_module"]["winch_cradle"]["winch_genset_overlap_mm"] <= 0.0)

# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
def summary():
    c = {k: sum(1 for x in CLAIMS if x["result"] == k) for k in ("PASS", "FAIL", "AXIOM")}
    return dict(claims=len(CLAIMS), checks=len(CHECKS),
                checks_flagged=sum(1 for x in CHECKS if x["result"] == "FLAG"), **c)


def _md(text):
    """Escape pandoc inline markup (^ superscript, ~ subscript, * emphasis) and cell separators."""
    t = str(text).replace("|", "/")
    for ch in "^~*":
        t = t.replace(ch, "\\" + ch)
    return t


def md_table():
    out = ["| ID | Function | Claim | Kind | Published | Recomputed | Result |",
           "|----|--------|------------------------------|----|------|------|----|"]
    for c in CLAIMS:
        if c["kind"] == "ASSUMED":
            continue
        out.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            c["id"], c["function"], _md(c["statement"]), c["kind"], _md(fmt(c["published"])),
            _md(fmt(c["recomputed"])), c["result"]))
    out += ["", "| ID | Function | Axiom (ASSUMED input) | Source | Result |",
            "|----|--------|----------------------------|------------------|----|"]
    for c in CLAIMS:
        if c["kind"] == "ASSUMED":
            out.append("| %s | %s | %s | %s | %s |" % (c["id"], c["function"], _md(c["statement"]),
                                                      _md(c["source"]), c["result"]))
    out += ["", "| ID | Function | Design-rule check | Result | Note |",
            "|----|--------|--------------------------|----|--------------------------|"]
    for d in CHECKS:
        out.append("| %s | %s | %s | %s | %s |" % (d["id"], d["function"], _md(d["statement"]),
                                                  d["result"], _md(d["note"])))
    return "\n".join(out)


def main():
    rep = dict(package="Fischer26MEDEVAC casevac UGV", generator="model/proofs.py",
               tolerance_rule="max(0.5 % of published, half unit of published last digit) unless stated",
               summary=summary(), claims=CLAIMS, design_checks=CHECKS)
    with open(os.path.join(HERE, "proofs_report.json"), "w") as f:
        json.dump(rep, f, indent=1)
    if "--md" in sys.argv:
        print(md_table())
    else:
        for c in CLAIMS:
            print("%s  %-20s %-5s published=%s recomputed=%s %s" % (
                c["id"], c["function"][:20], c["result"], fmt(c["published"]), fmt(c["recomputed"]), c["unit"]))
        print()
        for d in CHECKS:
            print("%s  %-20s %-5s %s" % (d["id"], d["function"][:20], d["result"], d["statement"]))
        s = rep["summary"]
        print("\n%d claims: %d PASS, %d FAIL, %d AXIOM (assumed inputs); %d design-rule checks, %d FLAG"
              % (s["claims"], s["PASS"], s["FAIL"], s["AXIOM"], s["checks"], s["checks_flagged"]))
        for c in CLAIMS:
            if c["result"] == "FAIL":
                print("FAIL %s [%s] %s -- %s" % (c["id"], c["function"], c["statement"], c["note"]))
        for d in CHECKS:
            if d["result"] == "FLAG":
                print("FLAG %s [%s] %s -- %s" % (d["id"], d["function"], d["statement"], d["note"]))
    return 1 if rep["summary"]["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
