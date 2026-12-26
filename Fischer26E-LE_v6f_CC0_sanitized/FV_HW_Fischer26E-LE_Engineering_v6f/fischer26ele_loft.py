#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — LOFT, LAYER 3 (the closed turret well, the forward module packed, the new ground line)
======================================================================================================

Layer 3, module `loft`, of the Fischer 26E-LE package. The pod outer mould line is the
26E's, nose included (design decision D5): `fischer26e_loft.py` (revision 3, frozen
2026-09-29) owns the sections, the packer, the triangle meshes and the output writers,
and this file CALLS them. What changes is INSIDE the pod and on the belly: the cooled
turret ball and the Starlink fairing are gone, the turret well is closed by a panel, and
layer 1 (`fischer26ele_pd.py`) hung a forward pack module and an SDR core in the vacated
nose at stations it ASSUMED. This file puts real boxes there.

WHAT THIS IS
------------
The derivative aircraft's geometry layer (PDR level). It carries:
  * the turret well CLOSED: the aperture the ball left in the belly, the closure panel as
    a patch of the pod mould line (flush by construction), the bond land the pod
    structure leaves around it, the panel's mass built up from the pod's own areal
    figures, and the Schlichting admissible step at the station (R-loft-LE-1/2);
  * the wetted areas INTEGRATED on the closed meshes with the turret, the Starlink
    fairing and the ball's hole gone, and the drag polar re-run with them (the 26E's
    own `drag_polar_loft` called with `gimbal=False, starlink=False`) beside layer 1's
    handbook polar, with the on-station hours that difference is worth;
  * the nose RE-PACKED with the 26E's packer: the forward pack module (one box of the
    main module's cell pitch and wrap), the SDR tray, then the 26E's own items through
    `loft26e.pack_pod`, exhaustively for the module-and-tray pair — does the well hold
    layer 1's strings (layer 1 ASSUMED room for `pd.NOSE_P_MAX_VOLUME`)? what does not
    fit, what moves, what it costs in static margin, mass, energy and on-station time;
  * the as-packed stations against layer 1's arms, the as-packed CG through
    `pd.statement()` on the moved rows, and the exported boxes `TRAY_BOX`,
    `NOSE_MODULE_BOX` for `sd`, `install`, `lam` and `mfg`;
  * the new GROUND LINE: the belly is the lowest point of the pod; the roll angle at
    which the mast-gimbal pod and the wing tip touch, on the real hull of the pod
    (centre-line pivot, the conservative bound, and chine pivot), beside layer 2's
    figure; the ground heights of every low point with the ball gone;
  * the geometry written under out/ (`26ele_loft.obj`, `26ele_sections.dxf`,
    `26ele_ga_3view.svg`, `26ele_inboard.svg`, `26ele_station_offsets.txt`);
  * the DELTA AGAINST THE 26E, row by row.

WHAT THIS IS NOT
----------------
Not a re-loft: the pod OML, the wing, the tail and the booms are the 26E's. Not a
structural sizing (`lam`, `install`: the tray's sled and the panel laminate are theirs;
this file gives them the boxes and the loads' arms). Not the payload: the SDR tray and
the masts are a mass, a box and a station here (`pay` owns the build-up; D7 scope rule —
no radiating performance, no pointing or tracking law, no employment figure is computed
in this file; figures a page states are cited by ledger key where they are mentioned).
Not an airbag landing (`rec`) and not a drop test.

METHOD AND SOURCES
------------------
The packer is the 26E's: `loft26e.place` (first fit, searching outward from a preferred
station) and `loft26e.soft_fill`, called through `loft26e.pack_pod` with the turret slab
swapped for the forward-module-and-tray envelope. The module-and-tray pair is searched
EXHAUSTIVELY on the packer's own 5 mm grid (every cell arrangement of the module, every
upright tray orientation, every position the pod's inner mould line allows) because a
first-fit packer cannot prove a negative. Cell pitch, cell slot height and the wrap
(insulation + enclosure) are the main module's (`loft26e.VOL_L1`, `BLOCK_H`,
`T_INS_LOFT`, `PACK_ENCL_T`). The wetted areas are the 26E's mesh integration (centroid
filters on closed triangle meshes) re-run on the 26E-LE's components. The admissible
step is Schlichting's k_adm = 100 nu / U (Boundary-Layer Theory, ch. XVII: a roughness
below it leaves the skin friction of the smooth wall unchanged). The roll-to-strike
angle is plane geometry on the pod's own section hull. Anything assumed is marked ASSUMED
in the output and listed at the end.

THE FINDINGS THIS FILE MAKES
----------------------------
* The vacated well does not hold what layer 1 assumed. It holds the SDR tray plus FEWER
  strings than layer 1's forward module has, or more strings with no tray; layer 1's
  strings and tray both fit only with the crash keel's bulkhead and the main pack moved
  aft by the shift this file prices. The 26E's OML is not changed (D5).
* The belly flat closes flush as a moulded patch of the pod mould line, but the pod
  structure leaves a bond land narrower than layer 2's 15 mm at the abeam points.
* The belly, not the ground line layer 2 drew, is the lowest point: layer 2's belly
  station is the equivalent-diameter radius, not the loft's flat belly.
* The mesh-integrated wetted area and CD0 of the closed-well aircraft differ from layer
  1's handbook polar; the sign and size are printed, and the hours priced.
"""
import math
import os

import fischer26e_pd as pd26e           # layer 0: the frozen frame
import fischer26e_loft as loft26e       # layer 0: this module's parent (OML, packer, meshes)
import fischer26ele_pd as pd            # layer 1: the EW fit, closed
import fischer26ele_sd as sd            # layer 2: structures; the ground line and the panel

W = pd.W                                # the package's report width, layer 1's
MTOW = pd.MTOW                          # asserted equal to the sum of the moved rows in selfcheck

# ───────────────────────────────────────────────────────── 0. what is carried over unchanged
# D5: the pod OML, the wing, the tail, the booms, the masts and their pylons are the 26E's.
POD = loft26e.POD                       # the 26E's pod loft, nose included
X_WELL = POD.x_t                        # m, the turret station (aperture centre, aft of the nose)
Z_BELLY_LOFT = POD.z_belly              # m, the flat belly line the pod is clipped to
D_EQ_MAX_LOFT = loft26e.D_POD_EQ_MAX_LOFT   # m, the loft's equivalent diameter on the true max section
Z_BELLY_SD = sd.Z_BELLY                 # m, layer 2's belly station (equivalent-diameter radius)
STATION_RHO, _STATION_T, STATION_MU = pd.isa(pd.STATION_ALT)    # kg/m^3, K, Pa s at 1,500 m MSL
V_STATION = pd.V_CRUISE_DESIGN          # m/s TAS, layer 1's derived cruise at the station

# Numerical resolutions of this file's own integrations (not physics; stated, not tuned).
PATCH_GRID = 0.004                      # m, panel-patch quadrature cell
FLANGE_STEP = 0.0005                    # m, radial march of the bond-land search
N_THETA = 72                            # angles round the aperture
PANEL_CHECK_POINTS = 8                  # equally spaced step checks round the panel on the first article
M_FASTENER_KG = 0.004                   # kg, one M4 fastener + insert + washer — ASSUMED
TRAY_DIMS = (0.18, 0.12, 0.06)          # m, SDR tray L x W x H — layer 1's item note "180x120x60 mm" (ASSUMED there)
DELTA_STEPS_MAX = 24                    # grid steps of keel-bulkhead shift searched (120 mm)
PATCH_RINGS = 6                         # rings of the panel's closed mesh


# ───────────────────────────────────────────────────────── 1. the turret well, closed
R_BALL = loft26e.R_TURRET
D_BELOW = loft26e.D_BALL_BELOW_BELLY
R_APERTURE = math.sqrt(R_BALL ** 2 - D_BELOW ** 2)   # m, the ball's chord circle on the belly line
A_APERTURE_PLAN = math.pi * R_APERTURE ** 2          # m^2, projected
A_APERTURE_SD = sd.A_PANEL_APERTURE                  # m^2, layer 2's (the full ball diameter)


def oml_z(x, y):
    """Lower mould line z of the pod at (x, y), clipped to the flat belly; None where
    the point is outside the pod's plan."""
    a, b, zc, n = POD.section(x)
    if a <= 0.0 or abs(y) >= a:
        return None
    return max(zc - b * (1.0 - (abs(y) / a) ** n) ** (1.0 / n), Z_BELLY_LOFT)


def inner_half_width(x):
    """Half width of the pod's inner skin at x (outer minus the wall); 0 outside the pod."""
    if x <= 0.0 or x >= POD.L:
        return 0.0
    return max(0.0, POD.section(x)[0] - loft26e.POD_WALL_T)


def panel_patch():
    """The closure panel as a patch of the pod mould line over the aperture circle:
    {a_plan, a_surf, relief_max, x_c, z_c, rise_mean}. The panel follows the OML (a patch
    of the pod mould), so its surface area exceeds the projected area by the mean slope
    factor; relief is how far the OML departs from the flat belly plane inside the circle."""
    h = PATCH_GRID
    n = int(R_APERTURE / h) + 1
    sw = sx = sz = relief = 0.0
    cnt = 0
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            dx, dy = i * h, j * h
            if dx * dx + dy * dy > R_APERTURE ** 2:
                continue
            x, y = X_WELL + dx, dy
            z = oml_z(x, y)
            if z is None:
                continue
            zx = [oml_z(x + s * h, y) for s in (1, -1)]
            zy = [oml_z(x, y + s * h) for s in (1, -1)]
            gx = (zx[0] - zx[1]) / (2 * h) if None not in zx else 0.0
            gy = (zy[0] - zy[1]) / (2 * h) if None not in zy else 0.0
            w = math.sqrt(1.0 + gx * gx + gy * gy)
            sw += w
            sx += w * x
            sz += w * z
            relief = max(relief, z - Z_BELLY_LOFT)
            cnt += 1
    wbar = sw / cnt
    return dict(a_plan=A_APERTURE_PLAN, a_surf=A_APERTURE_PLAN * wbar, slope_factor=wbar,
                relief_max=relief, x_c=sx / sw, z_c=sz / sw)


PANEL = panel_patch()
A_PANEL_SURF = PANEL["a_surf"]
PANEL_RELIEF_MAX = PANEL["relief_max"]
X_PANEL, Z_PANEL = PANEL["x_c"], PANEL["z_c"]


def flange_available():
    """Radial land between the aperture edge and the pod's inner skin, every
    2 pi / N_THETA round the circle, in the belly plane (m). The pod structure cannot
    carry a bond flange wider than this at that angle."""
    out = []
    for k in range(N_THETA):
        th = 2 * math.pi * k / N_THETA
        c, s = math.cos(th), math.sin(th)
        r = R_APERTURE
        if abs(r * s) >= inner_half_width(X_WELL + r * c):
            out.append(0.0)
            continue
        while r < R_APERTURE + R_BALL:
            x, y = X_WELL + r * c, r * s
            if x <= 0.0 or abs(y) >= inner_half_width(x):
                break
            r += FLANGE_STEP
        out.append(r - R_APERTURE)
    return out


FLANGE_AVAIL = flange_available()
FLANGE_REQ = sd.PANEL_FLANGE_MM / 1000.0          # m, layer 2's bond flange (lam's BOND_FLANGE_W, cited there)
FLANGE_MIN = min(FLANGE_AVAIL)
FLANGE_MIN_DEG = 360.0 * FLANGE_AVAIL.index(FLANGE_MIN) / N_THETA
FLANGE_SHORT_FRAC = sum(1 for f in FLANGE_AVAIL if f < FLANGE_REQ) / N_THETA
A_BOND_AVAIL = sum(min(f, FLANGE_REQ) for f in FLANGE_AVAIL) * (2 * math.pi / N_THETA) * R_APERTURE
F_PANEL_ULT_LOFT = sd.P_PANEL_ULT * A_APERTURE_PLAN       # N, layer 2's ultimate pressure on this aperture
TAU_PANEL_BOND_LOFT = F_PANEL_ULT_LOFT / A_BOND_AVAIL     # Pa on the bond actually available
MS_PANEL_BOND_LOFT = sd.TAU_BOND_DESIGN_MPA * 1e6 / TAU_PANEL_BOND_LOFT - 1

# The admissible step. Schlichting: a roughness/step whose Reynolds number k U / nu is below ~100
# leaves a turbulent wall hydraulically smooth; the panel's step is held below it, the excrescence
# drag of a flush, sealed panel is then zero by that criterion (R-loft-LE-1).
K_ADM_RE = 100.0
NU_STATION = STATION_MU / STATION_RHO
K_ADM = K_ADM_RE * NU_STATION / V_STATION                 # m

# The panel's mass, built up from the pod's own areal figures (loft26e.POD_SHELL_KG_M2 for the
# skin patch, FRAME_KG_M for the ring frame, a bonded lap flange at the land width, and fasteners).
M_PANEL_SKIN = A_PANEL_SURF * loft26e.POD_SHELL_KG_M2
M_PANEL_FRAME = 2 * math.pi * R_APERTURE * loft26e.FRAME_KG_M
M_PANEL_FLANGE = A_BOND_AVAIL * loft26e.POD_SHELL_KG_M2
M_PANEL_FASTENERS = sd.PANEL_FASTENERS * M_FASTENER_KG
M_PANEL_LOFT = M_PANEL_SKIN + M_PANEL_FRAME + M_PANEL_FLANGE + M_PANEL_FASTENERS
PANEL_ROW = next(r for r in pd.MASS_ITEMS if r[0].startswith("turret-well closure"))
M_PANEL_L1 = PANEL_ROW[1]


# ───────────────────────────────────────────────────────── 2. the nose re-packed
# The forward module is ONE box of the main module's build: the cell slot pitch, the cell slot
# height and the wrap (insulation + enclosure) are the main module's, read from the loft.
PITCH = loft26e.VOL_L1["pitch"]                     # m, cell slot pitch
SLOT_H = loft26e.BLOCK_H / 2.0                      # m, one layer of cells (BLOCK_H holds two)
WRAP = loft26e.T_INS_LOFT + loft26e.PACK_ENCL_T     # m, insulation + enclosure on every face
STEP = loft26e.X_STEP                               # m, the packer's grid
GAP = loft26e.ITEM_CLEAR                            # m, clearance between boxes and to the skin
X_WELL_AFT = pd26e.X_NOSE_KIT_AFT                   # m, the crash keel's bulkhead: the well ends here
X_SEARCH_MAX = X_WELL_AFT + DELTA_STEPS_MAX * STEP  # m, furthest aft any well box is searched
N_CELL_STRING = pd.PACK_S                           # cells per string (12S)
PACK_BOX_L, PACK_BOX_W, PACK_BOX_H = loft26e.pack_module_dims(loft26e.T_INS_LOFT)


def tray_orientations(free=False):
    """Tray (L, W, H) orientations: upright (the tall axis vertical; two, turned about the
    vertical) or, with free=True, all six."""
    Lt, Wt, Ht = TRAY_DIMS
    up = [(Lt, Wt, Ht), (Wt, Lt, Ht)]
    if not free:
        return up
    return sorted(set(p for p in ((Lt, Wt, Ht), (Wt, Lt, Ht), (Lt, Ht, Wt), (Ht, Lt, Wt), (Wt, Ht, Lt), (Ht, Wt, Lt))))


def cell_arrangements(n_cells):
    """Every block of n_cells cells (each in a slot of the main module's pitch and height,
    cell axis along z, y or x) in nx x ny x nz slots, with the wrap on every face, as
    (orient, nx, ny, nz, L, W, H, spare) sorted by box volume (tightest first)."""
    slots = {"z": (PITCH, PITCH, SLOT_H), "y": (PITCH, SLOT_H, PITCH), "x": (SLOT_H, PITCH, PITCH)}
    nz_max = int(2 * POD.b_max // SLOT_H) + 1
    out, seen = [], set()
    for o in "zyx":
        sx, sy, sz = slots[o]
        for nz in range(1, nz_max + 1):
            for ny in range(1, N_CELL_STRING + 1):
                nx = -(-n_cells // (ny * nz))
                dims = (round(nx * sx + 2 * WRAP, 6), round(ny * sy + 2 * WRAP, 6), round(nz * sz + 2 * WRAP, 6))
                if dims in seen:
                    continue
                seen.add(dims)
                out.append((o, nx, ny, nz) + dims + (nx * ny * nz - n_cells,))
    out.sort(key=lambda r: (r[4] * r[5] * r[6], r[0], r[1], r[2], r[3]))
    return out


_POS = {}


def box_positions(Lb, Wb, Hb):
    """Every (x0, z0) at which a box L x W x H (centred on the centreline) sits inside the pod's
    inner mould line with the packer's clearance, on the packer's grid, from the nose out to
    X_SEARCH_MAX. Cached per shape; filter by x0 + L <= x_max at the call."""
    key = (round(Lb, 6), round(Wb, 6), round(Hb, 6))
    if key in _POS:
        return _POS[key]
    out = []
    k = 0
    while k * STEP + Lb <= X_SEARCH_MAX + 1e-12:
        x0 = k * STEP
        k += 1
        modes = loft26e._z_modes(POD, x0, x0 + Lb, Hb, ("floor", "ceiling"), 0.5 * Wb)
        if len(modes) < 2:
            continue
        z, z_hi = modes[0][0], modes[1][0]
        while z <= z_hi + 1e-9:
            if POD.box_fits(x0, x0 + Lb, 0.5 * Wb, z, z + Hb):
                out.append((x0, z))
            z += STEP
    _POS[key] = out
    return out


def _clash(a, b):
    """Packer overlap rule (centred boxes overlap in y always): a, b = (x0, x1, z0, z1)."""
    return a[0] < b[1] + GAP and b[0] < a[1] + GAP and a[2] < b[3] + GAP and b[2] < a[3] + GAP


def well_volume(x_max):
    """Upper bound on the volume any set of boxes can occupy ahead of x_max: the inner section
    area (clipped to the floor and the wing cap) integrated from the nose."""
    dx = STEP
    return sum(loft26e.free_area(POD, [], (i + 0.5) * dx) * dx for i in range(int(x_max / dx)))


def best_pair(n_cells, x_max, with_tray=True, free_tray=False, x_pref=(pd.X_NOSE_MODULE, pd.X_SDR_CORE)):
    """Exhaustive module-and-tray search ahead of x_max. The module takes the first cell
    arrangement (tightest box first) for which ANY position leaves room for the tray; among
    that arrangement's positions the pair nearest layer 1's stations wins. Returns
    dict(arr, mod=(x0,x1,z0,z1,L,W,H), tray=(x0,x1,z0,z1,L,W,H)|None, tried) or None."""
    trays = []
    if with_tray:
        for (Lt, Wt, Ht) in tray_orientations(free_tray):
            for x0, z0 in box_positions(Lt, Wt, Ht):
                if x0 + Lt <= x_max + 1e-12:
                    trays.append((x0, x0 + Lt, z0, z0 + Ht, Lt, Wt, Ht))
    v_tray = TRAY_DIMS[0] * TRAY_DIMS[1] * TRAY_DIMS[2] if with_tray else 0.0
    if with_tray and not trays:
        return None
    v_well = well_volume(x_max)
    tried = 0
    for o, nx, ny, nz, Lm, Wm, Hm, spare in cell_arrangements(n_cells):
        if Lm * Wm * Hm + v_tray > v_well:
            continue
        tried += 1
        best = None
        for x0, z0 in box_positions(Lm, Wm, Hm):
            if x0 + Lm > x_max + 1e-12:
                continue
            mb = (x0, x0 + Lm, z0, z0 + Hm)
            xm = x0 + 0.5 * Lm
            if not with_tray:
                score = (abs(xm - x_pref[0]), x0, z0)
                if best is None or score < best[0]:
                    best = (score, (x0, x0 + Lm, z0, z0 + Hm, Lm, Wm, Hm), None)
                continue
            tb_best = None
            for tb in trays:
                if _clash(mb, tb[:4]):
                    continue
                s = (abs(0.5 * (tb[0] + tb[1]) - x_pref[1]), tb[0], tb[2], tb[4])
                if tb_best is None or s < tb_best[0]:
                    tb_best = (s, tb)
            if tb_best is None:
                continue
            score = (abs(xm - x_pref[0]) + tb_best[0][0], x0, z0)
            if best is None or score < best[0]:
                best = (score, (x0, x0 + Lm, z0, z0 + Hm, Lm, Wm, Hm), tb_best[1])
        if best is not None:
            return dict(arr=(o, nx, ny, nz, spare), mod=best[1], tray=best[2], tried=tried)
    return None


def max_strings(x_max, with_tray=True, free_tray=False):
    """The most strings one module can hold ahead of x_max (with the tray, or alone)."""
    p, last = 1, 0
    while p <= pd.NOSE_P_MAX_VOLUME + 2:
        if best_pair(N_CELL_STRING * p, x_max, with_tray, free_tray) is None:
            break
        last = p
        p += 1
    return last


def partition_fit(parts, x_max, tray_first, free_tray=False):
    """First-fit (a LOWER bound: a failure here is not a proof) of several modules, one per
    entry of `parts` (strings each), and the tray, ahead of x_max."""
    placed = []

    def put_tray():
        for (Lt, Wt, Ht) in tray_orientations(free_tray):
            for x0, z0 in box_positions(Lt, Wt, Ht):
                tb = (x0, x0 + Lt, z0, z0 + Ht)
                if x0 + Lt <= x_max + 1e-12 and not any(_clash(tb, p) for p in placed):
                    return tb
        return None
    if tray_first:
        tb = put_tray()
        if tb is None:
            return False
        placed.append(tb)
    for ps in parts:
        got = None
        for o, nx, ny, nz, Lm, Wm, Hm, spare in cell_arrangements(N_CELL_STRING * ps):
            for x0, z0 in box_positions(Lm, Wm, Hm):
                mb = (x0, x0 + Lm, z0, z0 + Hm)
                if x0 + Lm <= x_max + 1e-12 and not any(_clash(mb, p) for p in placed):
                    got = mb
                    break
            if got:
                break
        if got is None:
            return False
        placed.append(got)
    if not tray_first:
        tb = put_tray()
        if tb is None:
            return False
    return True


def pack_pod_le(pod, x_pack, well_boxes):
    """The 26E's `pack_pod` with the turret slab replaced by the well boxes. `pack_pod` hard-wires
    `turret_box(pod)` as its first (and only) reserved item, so the well's envelope goes in
    through `Patched(loft26e, turret_box=...)` as the union of the well boxes, and the real
    boxes replace it in the result. PARENT-API FINDING 1."""
    x0 = min(b.x0 for b in well_boxes)
    x1 = max(b.x1 for b in well_boxes)
    union = loft26e.Box("well items (union)", x0, x1 - x0, max(b.hw for b in well_boxes),
                        min(b.z0 for b in well_boxes), max(b.z1 for b in well_boxes))
    with loft26e.Patched(loft26e, turret_box=lambda p: union):
        placed, missing = loft26e.pack_pod(pod, x_pack)
    return list(well_boxes) + placed[1:], missing


def _box(name, t, mass=0.0):
    return loft26e.Box(name, t[0], t[4], 0.5 * t[5], t[2], t[3], mass)


def layout_le(pod, boxes, module, tray):
    """The dict `rows_le` reads: the 26E's `make_layout` (called as it is) plus the well's
    items. The panel sits at the patch centroid; the crush block stays on the belly at the
    turret station (layer 1's recovery row keeps it)."""
    lay = loft26e.make_layout(pod, boxes)
    lay["module"] = (module.xc, module.zc) if module else None
    lay["tray"] = (tray.xc, tray.zc) if tray else None
    lay["panel"] = (X_PANEL, Z_PANEL)
    return lay


def layout_l1():
    """Layer 1's own arms dressed as a layout. Fed to `rows_le` it must reproduce
    `pd.statement(pd.MASS_ITEMS)` exactly (selfcheck)."""
    row = loft26e.ROW
    r_mot = row["motor + ESC + propeller + mount"]
    rec_xz = (row[loft26e.REC_ROW][2], row[loft26e.REC_ROW][3])
    return dict(L=pd26e.L_POD, dL=0.0, pod_c=(row[loft26e.POD_ROW][2], row[loft26e.POD_ROW][3]),
                pack=(pd26e.X_PACK_C, pd26e.Z_PACK), esc=(r_mot[2], r_mot[3]),
                canopy=rec_xz, bag=rec_xz, turret_stn=rec_xz,
                avionics=(pd26e.X_AVIONICS, row["avionics (Jetson, FC, GNSS, air data)"][3]),
                dome=(pd26e.X_DOME, row["dorsal dome mast"][3]), z_belly=-pd26e.D_POD_EQ / 2,
                z_boom=0.5 * pd26e.Z_TAIL,
                module=(pd.X_NOSE_MODULE, pd.Z_NOSE_MODULE), tray=(pd.X_SDR_CORE, pd.Z_SDR_CORE),
                panel=(pd.X_WELL_CLOSURE, pd.Z_WELL_CLOSURE))


def rows_le(lay, dP, ballast, **kw):
    """`pd.mass_items(...)` with every station the loft moves replaced from the layout, by row
    name; masses are layer 1's. The pod row's station is the pod shell's centroid. PARENT-API
    FINDING 2: `loft26e.rows_as_packed` calls the 26E's `pd.mass_items` (turret and Starlink rows)."""
    out = []
    for name, m, x, z, basis in pd.mass_items(dP=dP, m_ballast=ballast, **kw):
        if name == loft26e.POD_ROW:
            x, z = lay["pod_c"]
        elif name == "motor + ESC + propeller + mount":
            me = pd26e.ESC_MASS
            x = (me * lay["esc"][0] + (m - me) * (x + lay["dL"])) / m
            z = (me * lay["esc"][1] + (m - me) * z) / m
        elif name in (loft26e.PACK_ROW, "pack mounting + crash retention") or name.startswith("heaters"):
            x, z = lay["pack"][0], lay["pack"][1] + (z - pd26e.Z_PACK)
        elif name == "dorsal dome mast":
            x, z = lay["dome"]
        elif name.startswith("avionics"):
            x, z = lay["avionics"]
        elif name == "harness":
            x = pd26e.X_HARNESS_FRAC * lay["L"]
        elif name == loft26e.REC_ROW:
            fp, fb, fr = loft26e.REC_SPLIT
            x = fp * lay["canopy"][0] + fb * lay["bag"][0] + fr * lay["turret_stn"][0]
            z = fp * lay["canopy"][1] + fb * lay["bag"][1] + fr * lay["turret_stn"][1]
        elif name == "tail booms + empennage":
            z = lay["z_boom"] + (z - loft26e.Z_BOOM_L1)
        elif name == "catapult shoe":
            z = lay["z_belly"] + (z + pd26e.D_POD_EQ / 2)
        elif name.startswith("forward pack module") and lay["module"]:
            x, z = lay["module"]
        elif name.startswith("EW SDR core") and lay["tray"]:
            x, z = lay["tray"]
        elif name.startswith("turret-well closure"):
            x, z = lay["panel"]
        elif name.startswith("cluster coax") and lay["tray"]:
            x = 0.5 * (lay["tray"][0] + pd26e.X_MAST_GIMBAL)
        out.append((name, m, x, z, basis))
    return out


def cg_study(lay, dP, ballast=0.0):
    """CG and static margin across layer 1's fits on the moved rows: dict(m, x, z, fwd, aft,
    sm_aft, sm_fwd, cases) with fwd/aft the extreme CG fractions of MAC."""
    cases = []
    for name, kw in pd.FITS:
        m, x, z = pd.statement(rows_le(lay, dP, ballast, **kw))
        cases.append((name, m, x, pd.cg_frac(x), z))
    m, x, z = pd.statement(rows_le(lay, dP, ballast))
    fwd, aft = min(c[3] for c in cases), max(c[3] for c in cases)
    return dict(m=m, x=x, z=z, fwd=fwd, aft=aft, sm_aft=pd.X_NP - aft, sm_fwd=pd.X_NP - fwd, cases=cases)


def ballast_to_hold(lay, dP, target, hi=12.0, n=60):
    """Lead at the nose (kg) that holds the aft margin at `target` on the moved rows; 0 if held."""
    if cg_study(lay, dP, 0.0)["sm_aft"] >= target:
        return 0.0
    lo = 0.0
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if cg_study(lay, dP, mid)["sm_aft"] < target:
            lo = mid
        else:
            hi = mid
    return hi


SM_TARGET = pd.SM_GATE + pd.SM_DESIGN_MARGIN       # the aft margin layer 1 closes to


def evaluate(label, dP, delta, with_tray=True, free_tray=False):
    """One packing option: dP forward strings (+ the tray) with the keel bulkhead and main pack
    moved aft by `delta`. Everything the option does to margin, mass, energy and time."""
    x_max = X_WELL_AFT + delta
    x_pack = loft26e.X_PACK_LOFT + delta
    r = dict(label=label, dP=dP, delta=delta, x_max=x_max, x_pack=x_pack, with_tray=with_tray,
             fits=False, pair=None, boxes=None, missing=[], lay=None, cg=None)
    pair = best_pair(N_CELL_STRING * dP, x_max, with_tray, free_tray) if dP > 0 else None
    if dP > 0 and pair is None:
        r["missing"].append(("forward pack module, %d strings" % dP, "%d cells, no position leaves room for the tray" % (N_CELL_STRING * dP)))
        return r
    if dP == 0:
        pair = dict(arr=("-", 0, 0, 0, 0), mod=None, tray=None, tried=0)
    r["pair"] = pair
    nm = pd.nose_module(dP)
    module = _box("forward pack module", pair["mod"], nm["m"]) if pair["mod"] else None
    tray = _box("SDR tray", pair["tray"], pd.M_SDR_CORE) if pair["tray"] else None
    well = [b for b in (module, tray) if b]
    if not with_tray:
        r["missing"].append(("SDR tray", "%.2f L, no room: the modules take the well" % (1000 * TRAY_DIMS[0] * TRAY_DIMS[1] * TRAY_DIMS[2])))
    if not well:
        return r
    boxes, missing = pack_pod_le(POD, x_pack, well)
    r["boxes"], r["missing"] = boxes, r["missing"] + [(m_[0], "the pod's inner mould line has no room") for m_ in missing]
    r["module"], r["tray"] = module, tray
    r["lay"] = layout_le(POD, boxes, module, tray)
    r["fits"] = not r["missing"]
    r["cg"] = cg_study(r["lay"], dP)
    r["ballast"] = ballast_to_hold(r["lay"], dP, SM_TARGET)
    E = pd26e.E_USABLE_WH + nm["E_usable"]
    r["E_usable"] = E
    r["mission"] = pd.mission(m=r["cg"]["m"], E_usable=E)
    return r


# ───────────────────────────────────────────────────────── 2b. the options, and the one adopted
def _options():
    """Every packing option priced: layer 1's set as drawn (bulkhead unmoved), the SMALLEST
    bulkhead-and-pack shift that holds layer 1's strings and the tray, what the unmoved well can
    hold with the tray, what it can hold without, and the balance-only set."""
    out = {}
    out["as_drawn"] = evaluate("layer 1 as drawn: %d strings + tray, bulkhead unmoved" % pd.DP_NOSE, pd.DP_NOSE, 0.0)
    shift = None
    for k in range(1, DELTA_STEPS_MAX + 1):
        r = evaluate("", pd.DP_NOSE, k * STEP)
        if r["fits"]:
            shift = r
            break
    if shift is not None:
        shift["label"] = "layer 1's %d strings + tray, keel bulkhead and main pack aft %.0f mm" % (pd.DP_NOSE, shift["delta"] * 1000)
    out["shift"] = shift
    p_tray = max_strings(X_WELL_AFT, True)
    out["max_tray"] = evaluate("most strings the unmoved well holds WITH the tray: %d" % p_tray, p_tray, 0.0)
    p_free = max_strings(X_WELL_AFT, False)
    out["max_free"] = evaluate("most strings the unmoved well holds with NO tray: %d" % p_free, p_free, 0.0, with_tray=False)
    out["balance"] = evaluate("balance-only: %d string + tray, bulkhead unmoved" % pd.DP_BAL, pd.DP_BAL, 0.0)
    return out, p_tray, p_free


OPTIONS, P_MAX_TRAY, P_MAX_NOTRAY = _options()
P_MAX_TRAY_FREE = max_strings(X_WELL_AFT, True, True)
OPTION_ORDER = ("as_drawn", "shift", "max_tray", "max_free", "balance")
PARTITIONS_TESTED = [(parts, partition_fit(parts, X_WELL_AFT, True), partition_fit(parts, X_WELL_AFT, False))
                     for parts in ([2, 2], [3, 1], [2, 1, 1], [1, 1, 1, 1])]
# The adoption rule: the least change to the airframe that keeps layer 1's aircraft (its strings,
# its tray, its 61.4 kg): the smallest shift that fits; if none within the search, the most strings
# the unmoved well holds with the tray (and the energy lost is priced).
ADOPTED = OPTIONS["shift"] if OPTIONS["shift"] is not None else OPTIONS["max_tray"]
ADOPTION_RULE = ("the smallest keel-bulkhead-and-pack shift on the packer's grid that holds layer 1's "
                 "strings and the tray" if OPTIONS["shift"] is not None else
                 "the most strings the unmoved well holds with the tray (no shift fits)")
DP_LOFT = ADOPTED["dP"]                         # forward strings as packed
SHIFT_LOFT = ADOPTED["delta"]                   # m, keel bulkhead and main pack aft of the 26E's
X_KEEL_BULKHEAD_LOFT = ADOPTED["x_max"]         # m, the keel's forward end as packed
X_PACK_LOFT_LE = ADOPTED["x_pack"]              # m, main pack station as packed
BOXES_LE = ADOPTED["boxes"]
LAYOUT_LE = ADOPTED["lay"]
MODULE = ADOPTED["module"]
TRAY = ADOPTED["tray"]
NOSE_MODULE_BOX = (MODULE.L, 2 * MODULE.hw, MODULE.z1 - MODULE.z0)        # m, L x W x H of the forward module
NOSE_MODULE_STATION = (MODULE.xc, MODULE.zc)                            # m, centroid (x aft of nose, z)
NOSE_MODULE_ARRANGEMENT = ADOPTED["pair"]["arr"]                        # (cell axis, nx, ny, nz, spare cells)
TRAY_BOX = (TRAY.L, 2 * TRAY.hw, TRAY.z1 - TRAY.z0)                     # m, SDR tray L x W x H, as packed
TRAY_STATION = (TRAY.xc, TRAY.zc)                                       # m, centroid
STATIONS_AS_PACKED = {
    "forward pack module": NOSE_MODULE_STATION, "SDR tray": TRAY_STATION, "closure panel": LAYOUT_LE["panel"],
    "main pack": LAYOUT_LE["pack"], "avionics": LAYOUT_LE["avionics"], "recovery canopy": LAYOUT_LE["canopy"],
    "landing airbag": LAYOUT_LE["bag"], "ESC": LAYOUT_LE["esc"], "dorsal dome mast": LAYOUT_LE["dome"],
    "pod shell centroid": LAYOUT_LE["pod_c"]}
ARMS_L1 = layout_l1()
STATIONS_L1 = {                    # the items layer 1 gave their own arm (its recovery row and motor row are aggregates)
    "forward pack module": ARMS_L1["module"], "SDR tray": ARMS_L1["tray"], "closure panel": ARMS_L1["panel"],
    "main pack": ARMS_L1["pack"], "avionics": ARMS_L1["avionics"], "dorsal dome mast": ARMS_L1["dome"],
    "pod shell centroid": ARMS_L1["pod_c"]}
CG_L1_ARMS = cg_study(ARMS_L1, pd.DP_NOSE)         # layer 1's arms through this file's rows: reproduces pd's
CG_PACKED = ADOPTED["cg"]
X_CG_PACKED = CG_PACKED["x"]                       # m aft of the nose, full set, as packed
Z_CG_PACKED = CG_PACKED["z"]
CG_FRAC_PACKED = pd.cg_frac(X_CG_PACKED)
SM_AFT_PACKED = CG_PACKED["sm_aft"]
SM_FWD_PACKED = CG_PACKED["sm_fwd"]
ITEMS_NOT_FITTED_L1_SET = [m_[0] for m_ in OPTIONS["as_drawn"]["missing"]]
N_NOT_FITTED_L1_SET = len(ITEMS_NOT_FITTED_L1_SET)
N_NOT_FITTED_PACKED = len(ADOPTED["missing"])

# Mass deltas against the layer-1 rows this file replaces (none adopted into pd.MTOW here: layer 1's
# closure stands; what they would do is printed). The pod row is the 26E's inherited discrepancy.
POD_ROW_L1 = next(r for r in pd.MASS_ITEMS if r[0] == loft26e.POD_ROW)
FRAMES_LE = loft26e.frame_stations(POD, BOXES_LE)
POD_FRAME_MASS_LE = sum(loft26e.FRAME_KG_M * POD.perimeter(x) for _n, x in FRAMES_LE)
M_POD_LOFT_LE = (loft26e.POD_SHELL_MASS + POD_FRAME_MASS_LE + loft26e.POD_BULKHEAD_MASS + loft26e.FILLET_MASS)
MASS_DELTAS = [
    (PANEL_ROW[0], pd.MASS_BASIS[PANEL_ROW[0]], M_PANEL_L1, M_PANEL_LOFT,
     "panel area, ring frame, bond land and fasteners from the pod's own areal figures"),
    (POD_ROW_L1[0], pd.MASS_BASIS[POD_ROW_L1[0]], POD_ROW_L1[1], M_POD_LOFT_LE,
     "the loft's shell + frames + fillet against the 26E's length rule (the 26E's own discrepancy, inherited)"),
]
DM_TOTAL = sum(m1 - m0 for _n, _b, m0, m1, _w in MASS_DELTAS)       # kg, if both were adopted
MTOW_IF_ADOPTED = MTOW + DM_TOTAL


def cg_with_mass_deltas(lay, dP):
    """The full-set CG and aft margin with the MASS_DELTAS rows' masses replaced."""
    cases = []
    for name, kw in pd.FITS:
        rows = [(n, {d[0]: d[3] for d in MASS_DELTAS}.get(n, m), x, z, b) for n, m, x, z, b in rows_le(lay, dP, 0.0, **kw)]
        m, x, z = pd.statement(rows)
        cases.append((name, m, pd.cg_frac(x)))
    return cases[0][1], cases[0][2], pd.X_NP - max(c[2] for c in cases)


MTOW_DM, CG_FRAC_DM, SM_AFT_DM = cg_with_mass_deltas(LAYOUT_LE, DP_LOFT)

# ───────────────────────────────────────────────────────── 3. the wetted areas and the drag
# The pod is the 26E's mesh; the components that change are the pod's exposed area (the ball's hole
# is closed, the Starlink fairing no longer hides the crown) and the dome's station. Wing, booms,
# tails keep the 26E's integrated areas (same meshes, same filters).


def build_dome_le(dm):
    """The dome mesh at the as-packed station, built as the 26E builds it."""
    r = 0.5 * pd26e.DOME_D
    return loft26e.build_body("dome", dm["x"] - r, pd26e.DOME_D,
                              lambda xi: r * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                              lambda xi: (pd26e.DOME_H + loft26e.DOME_BASE_H) * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                              0.0, dm["z_base"])


DOME_LE = build_dome_le(LAYOUT_LE["dome_info"])


def pod_wetted(extra_hidden=()):
    """Exposed area of the pod mesh: triangles whose centroid is inside another solid
    (the wing; any `extra_hidden` body mesh) are not wetted. No turret, no fairing."""
    def keep(c):
        return not loft26e.inside_wing(c) and not any(loft26e.inside_body(m, c) for m in extra_hidden)
    return loft26e.MESH["pod"].area(keep)


FILLET_HALF = 0.5 * loft26e.FILLET_DSWET              # the fillet's saving, the pod's half
POD_WETTED_26E_RECOMPUTED = pod_wetted((loft26e.MESH["turret"], loft26e.MESH["starlink_fairing"], loft26e.MESH["dome"])) + FILLET_HALF
POD_WETTED_LE = pod_wetted((DOME_LE,)) + FILLET_HALF
SWET_LE = {k: v for k, v in loft26e.SWET.items() if k != "Starlink fairing"}
SWET_LE["pod"] = POD_WETTED_LE
SWET_LE["dome"] = DOME_LE.area(lambda c: not POD.contains(c) and not loft26e.inside_wing(c))
SWET_TOTAL_LE = sum(SWET_LE.values())
SWET_TOTAL_26E = loft26e.SWET_TOTAL
DSWET = {k: SWET_LE.get(k, 0.0) - loft26e.SWET.get(k, 0.0) for k in loft26e.SWET}
DSWET_APERTURE = A_APERTURE_PLAN                       # the ball's hole, now exposed belly


def drag_polar_le(V, rho, mu):
    """The 26E's `drag_polar_loft` at the 26E-LE's configuration: no turret ball, no Starlink
    fairing, masts kept, the closed-well mesh areas. PARENT-API FINDING 3 is its binding of
    `pd26e` globals through `Patched`; it is used as it is."""
    return loft26e.drag_polar_loft(V, rho, mu, gimbal=False, masts=True, starlink=False, swet=SWET_LE)


CD0_LE_MESH = drag_polar_le(V_STATION, STATION_RHO, STATION_MU)[0]
CD0_L1_POLAR = pd.drag_polar(V_STATION, STATION_RHO, STATION_MU)[0]
CD0_26E_AT_STATION = loft26e.drag_polar_loft(V_STATION, STATION_RHO, STATION_MU)[0]   # the 26E's configuration, same point
DCD0_VS_L1 = CD0_LE_MESH - CD0_L1_POLAR
PARTS_LE = drag_polar_le(V_STATION, STATION_RHO, STATION_MU)[3]
PARTS_L1 = pd.drag_polar(V_STATION, STATION_RHO, STATION_MU)[3]
with loft26e.Patched(pd, drag_polar=drag_polar_le):
    MISSION_LE_MESH = pd.mission()
T_ONSTATION_LE_MESH = MISSION_LE_MESH["t"]
DT_ONSTATION_H = T_ONSTATION_LE_MESH - pd.T_ONSTATION   # h, what the mesh-integrated polar is worth
P_CRUISE_LE_MESH_W = MISSION_LE_MESH["P"]
EXCRESCENCE_CD0 = 0.0                                   # flush, sealed, below k_adm: nothing to add (R-loft-LE-1)


# ───────────────────────────────────────────────────────── 4. the ground line
# The 26E's lowest point was the proud ball. The 26E-LE's is the belly. Heights are above a ground
# plane through the airbag's bottom (as the 26E's `ground_heights`), the airbag's own height at
# first contact being layer 2's stroke (no ball to hold clear) and the settled/rest height the
# 26E's `rec` figure.
X_BAG_LE = LAYOUT_LE["bag"][0]
H_BAG_CONTACT = sd.H_CONTACT_LE
H_BAG_REST = loft26e.H_RES_BAG
THETA_HANG = loft26e.THETA_HANG
MAST_G = loft26e.mast_geometry(1)
Z_MAST_POD_CENTRE = MAST_G["z"]
R_MAST_POD = 0.5 * pd26e.MAST_GIMBAL_D
Z_MAST_POD_BOTTOM_LOFT = Z_MAST_POD_CENTRE - R_MAST_POD
Z_MAST_TIP_DOWN_LOFT = Z_MAST_POD_BOTTOM_LOFT - pd26e.MAST_L      # a mast pointing straight down
Z_LOWEST_LOFT = Z_BELLY_LOFT                      # the pod's lowest point (flush panel: the belly itself)
Z_LOWEST_26E_BALL = loft26e.LAYOUT["gimbal_z"] - loft26e.R_TURRET    # the 26E's ball bottom, live
Z_BELLY_ERROR_SD = Z_BELLY_SD - Z_BELLY_LOFT      # m, layer 2's belly station minus the loft's


def ground_heights_le(h_bag, theta_deg, x_bag, z_belly):
    """Height of each low point above a ground plane through the bag's bottom with the aircraft
    pitched theta nose-up about the bag (x aft-positive): the 26E's `ground_heights` list with the
    turret ball gone and the flush closure panel in its place. PARENT-API FINDING 4: the 26E's
    function reads `LAYOUT['gimbal_z']` (the ball) and has no argument to leave it out."""
    th = math.radians(theta_deg)
    zb = z_belly - h_bag

    def h(x, z):
        return (x_bag - x) * math.sin(th) + (z - zb) * math.cos(th)
    mg = loft26e.mast_geometry(1)
    return [
        ("prop blade stopped vertical, tip", h(loft26e.X_PROP, loft26e.Z_THRUST - loft26e.R_PROP)),
        ("prop blade parked horizontal (hub radius)",
         h(loft26e.X_PROP, loft26e.Z_THRUST - loft26e.R_PROP * loft26e.install.X_HUB_FRAC)),
        ("pod tail cone, bottom", h(POD.L, POD.zc_b - POD.r_b)),
        ("boom tail end, bottom", h(loft26e.X_BOOM_1, loft26e.Z_BOOM - pd26e.BOOM_D / 2)),
        ("mast tip, pointing down", h(mg["x"], mg["z"] - R_MAST_POD - pd26e.MAST_L)),
        ("mast pod, masts horizontal", h(mg["x"], mg["z"] - R_MAST_POD)),
        ("closure panel, flush with the belly", h(X_WELL, z_belly)),
        ("catapult shoe", h(pd26e.X_QC_MAC - 0.05, z_belly)),
    ]


GROUND_CONTACT_LE = ground_heights_le(H_BAG_CONTACT, THETA_HANG, X_BAG_LE, Z_BELLY_LOFT)
GROUND_REST_LE = ground_heights_le(H_BAG_REST, 0.0, X_BAG_LE, Z_BELLY_LOFT)
PANEL_CLEAR_CONTACT = dict(GROUND_CONTACT_LE)["closure panel, flush with the belly"]
PANEL_CLEAR_REST = dict(GROUND_REST_LE)["closure panel, flush with the belly"]
BALL_CLEAR_CONTACT_26E = loft26e.BALL_CLEAR_CONTACT      # the 26E's, live: the ball's bottom at first contact


def _pod_hull_points(m=96):
    """(y, z) points of every pod station's clipped ring: the pod's section hull seen from ahead."""
    pts = []
    for x in loft26e.pod_stations(POD):
        a, b, zc, n = POD.section(x)
        pts += loft26e.clipped_ring(a, b, zc, n, Z_BELLY_LOFT, m)
    return pts


POD_HULL = _pod_hull_points()
Y_CHINE = POD.a_t                                    # m, the flat belly's half width at the turret station


def strike_angle(items, pivot):
    """Roll angle (deg) at which the first of `items` (y, z, radius) touches a ground plane rolled
    wing-down onto the +y side. pivot 'centre': the ground line passes through the belly on the
    centre line (the conservative bound, layer 2's convention); 'hull': the plane is tangent to the
    pod's own section hull (the belly's chine takes the weight). Bisection on the plane distance."""
    def gap(phi):
        t = math.tan(phi)
        c = Z_BELLY_LOFT if pivot == "centre" else min(z - y * t for y, z in POD_HULL)
        return min((z - c - y * t) * math.cos(phi) - r for y, z, r in items)
    lo, hi = 0.0, 0.5 * math.pi - 1e-3
    if gap(lo) <= 0.0:
        return 0.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if gap(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return math.degrees(0.5 * (lo + hi))


TIP_PTS = [loft26e.wing_point(loft26e.B_SPAN / 2, x, z) for x, z in loft26e.AIRFOIL_LOOP]
ITEM_MAST_POD = [(pd26e.Y_MAST_GIMBAL, Z_MAST_POD_CENTRE, R_MAST_POD)]
ITEM_TIP = [(p[1], p[2], 0.0) for p in TIP_PTS]
ROLL_STRIKE_POD_LOFT = strike_angle(ITEM_MAST_POD, "centre")      # deg, conservative bound, belly as drawn
ROLL_STRIKE_TIP_LOFT = strike_angle(ITEM_TIP, "centre")
ROLL_STRIKE_POD_CHINE = strike_angle(ITEM_MAST_POD, "hull")       # deg, the pod rolling on its chine
ROLL_STRIKE_TIP_CHINE = strike_angle(ITEM_TIP, "hull")
ROLL_STRIKE_POD_SD = sd.ROLL_STRIKE_POD_LE        # layer 2's figure (belly station -0.1327 m)
ROLL_STRIKE_TIP_SD = sd.ROLL_STRIKE_TIP_LE
ROLL_STRIKE_POD_26E_BALL = sd.ROLL_STRIKE_POD_26E
POD_STRIKES_FIRST = ROLL_STRIKE_POD_LOFT < ROLL_STRIKE_TIP_LOFT
MAST_TIP_BELOW_BELLY = Z_MAST_TIP_DOWN_LOFT < Z_LOWEST_LOFT


# ───────────────────────────────────────────────────────── 5. the meshes
def panel_mesh():
    """The closure panel as a closed solid: the OML patch over the aperture circle, thickened
    inward by the pod wall; built from rings (centre fan, PATCH_RINGS rings, rim wall)."""
    mesh = loft26e.Mesh("well_panel")
    t = loft26e.POD_WALL_T
    outer, inner = [], []
    for k in range(1, PATCH_RINGS + 1):
        r = R_APERTURE * k / PATCH_RINGS
        ring_o, ring_i = [], []
        for j in range(loft26e.N_RING_POD):
            th = 2 * math.pi * j / loft26e.N_RING_POD
            x, y = X_WELL + r * math.cos(th), r * math.sin(th)
            z = oml_z(x, y)
            z = Z_BELLY_LOFT if z is None else z
            ring_o.append((x, y, z))
            ring_i.append((x, y, z + t))
        outer.append(ring_o)
        inner.append(ring_i)
    rings = outer + list(reversed(inner))
    loft26e.loft_rings(mesh, rings, apex0=(X_WELL, 0.0, Z_BELLY_LOFT), apex1=(X_WELL, 0.0, Z_BELLY_LOFT + t))
    return loft26e.finalize(mesh)


PANEL_MESH = panel_mesh()
_PARENT_KEEP = ("pod", "wing", "boom_stbd", "boom_port", "h_tail", "fin_stbd", "fin_port")
_PARENT_KEEP_MAST = tuple(n for n in loft26e.MESH if n.startswith(("mast_", "pylon_")))
MESHES_LE = ([loft26e.MESH[n] for n in _PARENT_KEEP] + [DOME_LE] + [loft26e.MESH[n] for n in _PARENT_KEEP_MAST]
             + [PANEL_MESH])
N_COMPONENTS_LE = len(MESHES_LE)
N_TRIANGLES_LE = sum(len(m.f) for m in MESHES_LE)
EULER_TOTAL_LE = sum(m.euler()[0] for m in MESHES_LE)
MESHES_CLOSED = all(m.is_closed() for m in MESHES_LE)
WING_AREA_MESH = loft26e.wing_area_from_sections()      # m^2, integrated from the wing's sections


# ═══════════════════════════════════════════════════════════════════ geometry writers
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
OUTPUT_FILES = ("26ele_loft.obj", "26ele_sections.dxf", "26ele_ga_3view.svg", "26ele_inboard.svg",
                "26ele_station_offsets.txt")
_f = loft26e._f
CANOPY_BOX_LE = loft26e.box_named(BOXES_LE, "recovery canopy")
PROP_R = loft26e.R_PROP
INK, BLUE, RED, GREY, GREEN = loft26e.INK, loft26e.BLUE, loft26e.RED, loft26e.GREY, loft26e.GREEN


def obj_text():
    lines = ["# Fischer 26E-LE outer mould line — generated by fischer26ele_loft.py (invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria; proprietary)",
             "# units m; x aft from the pod nose, y starboard, z up; closed triangle meshes; the pod, wing, "
             "booms and tails are the 26E's, the turret and the Starlink fairing are gone, the well is closed"]
    base = 0
    for m in MESHES_LE:
        lines.append(f"o {m.name}")
        lines += [f"v {_f(x)} {_f(y)} {_f(z)}" for x, y, z in m.v]
        lines += [f"f {a + 1 + base} {b + 1 + base} {c + 1 + base}" for a, b, c in m.f]
        base += len(m.v)
    return "\n".join(lines) + "\n"


def dxf_stations():
    n = int(POD.L / loft26e.DXF_FRAME_PITCH)
    xs = [loft26e.DXF_FRAME_PITCH * i for i in range(1, n + 1)] + [x for _n, x in FRAMES_LE] + [POD.L]
    return sorted(set(round(x, 4) for x in xs if 0 < x <= POD.L))


def dxf_text():
    out = ["999", loft26e.RIGHTS_NOTICE, "0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "6", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    xs = dxf_stations()
    cell, cols = loft26e.DXF_CELL, loft26e.DXF_COLS
    for k, x in enumerate(xs):
        cx, cy = (k % cols) * cell, -(k // cols) * cell
        a, b, zc, n = POD.section(x)
        pts = loft26e.clipped_ring(a, b, zc, n, Z_BELLY_LOFT, 64)
        loft26e._dxf_poly(out, "POD_FRAMES", [(cx + y, cy + z) for y, z in pts])
        cap = loft26e.wing_cap(x)
        if math.isfinite(cap):
            loft26e._dxf_poly(out, "WING_CAP", [(cx - a, cy + cap), (cx + a, cy + cap)], closed=False)
        loft26e._dxf_text(out, "TEXT", cx - 0.15, cy - 0.17, 0.02, f"x = {x:.3f} m")
    y0 = -((len(xs) - 1) // cols + 1) * cell - 0.3
    ap = [(R_APERTURE * math.cos(2 * math.pi * i / 64), R_APERTURE * math.sin(2 * math.pi * i / 64)) for i in range(64)]
    loft26e._dxf_poly(out, "WELL_PANEL", [(x, y0 + y) for x, y in ap])
    loft26e._dxf_text(out, "TEXT", -R_APERTURE, y0 - R_APERTURE - 0.05, 0.02,
                      f"closure panel aperture: R {R_APERTURE * 1000:.1f} mm on the belly line, centred x = {X_WELL:.3f} m")
    y0 -= 2 * R_APERTURE + 0.2
    for layer, s, lbl in (("WING_ROOT", 0.0, "wing root section"), ("WING_TIP", loft26e.B_SPAN / 2, "wing tip section")):
        c = loft26e.wing_chord(s)
        loft26e._dxf_poly(out, layer, [(xc * c, y0 + za * c) for xc, za in loft26e.AIRFOIL_LOOP])
        loft26e._dxf_text(out, "TEXT", 0.0, y0 - 0.08, 0.02,
                          f"{lbl}: SD7062, chord {c:.4f} m, incidence {math.degrees(loft26e.wing_twist(s)):.2f} deg")
        y0 -= 0.3
    for layer, c, lbl in (("HTAIL", pd26e.C_HT, "h-tail"), ("FIN", pd26e.C_VT, "fin")):
        loft26e._dxf_poly(out, layer, [(xc * c, y0 + za * c) for xc, za in loft26e.TAIL_LOOP])
        loft26e._dxf_text(out, "TEXT", 0.0, y0 - 0.06, 0.02, f"{lbl}: NACA 00{pd26e.TC_TAIL * 100:.0f}, chord {c:.4f} m")
        y0 -= 0.2
    out += ["0", "ENDSEC", "0", "EOF"]
    return "\n".join(out) + "\n"


def offsets_text():
    L = ["# Fischer 26E-LE pod station offsets — fischer26ele_loft.py (invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria; proprietary)",
         f"# outer mould line (the 26E's); superellipse |y/a|^n + |(z-zc)/b|^n = 1; wall {loft26e.POD_WALL_T * 1000:.1f} mm inside",
         f"# L_pod {POD.L:.4f} m, max section {loft26e.POD_W_MAX * 1000:.1f} x {loft26e.POD_H_MAX * 1000:.1f} mm, "
         f"d_eq {D_EQ_MAX_LOFT * 1000:.1f} mm; belly flat at z = {Z_BELLY_LOFT * 1000:.2f} mm",
         "#   x_m     a_mm     b_mm    zc_mm      n   ztop_mm  zbot_mm   area_cm2  perim_mm"]
    x = 0.0
    while x <= POD.L + 1e-9:
        a, b, zc, n = POD.section(x)
        L.append(f"{x:7.3f}{a * 1000:9.2f}{b * 1000:9.2f}{zc * 1000:9.2f}{n:7.3f}{(zc + b) * 1000:10.2f}"
                 f"{max(zc - b, POD.z_belly) * 1000:9.2f}{POD.area(x) * 1e4:11.2f}{POD.perimeter(x) * 1000:10.1f}")
        x = round(x + 0.025, 6)
    L += ["#", "# wing stations (span coordinate along the dihedral line)",
          "#   s_m   chord_m   x_le_m    x_te_m   z_qc_m  incid_deg"]
    for i in range(loft26e.N_WING_HALF + 1):
        s = (loft26e.B_SPAN / 2) * i / loft26e.N_WING_HALF
        le, te, qc = (loft26e.wing_point(s, c, 0.0) for c in (0.0, 1.0, 0.25))
        L.append(f"{s:7.3f}{loft26e.wing_chord(s):10.4f}{le[0]:9.4f}{te[0]:10.4f}{qc[2]:9.4f}"
                 f"{math.degrees(loft26e.wing_twist(s)):11.3f}")
    L += ["#", f"# closure panel: circle R {R_APERTURE * 1000:.2f} mm on the belly line, centre x {X_WELL:.4f} m, "
          f"flange available min {FLANGE_MIN * 1000:.1f} mm at {FLANGE_MIN_DEG:.0f} deg",
          f"# keel bulkhead x {X_KEEL_BULKHEAD_LOFT:.4f} m (the 26E's {X_WELL_AFT:.4f} m + {SHIFT_LOFT * 1000:.0f} mm)",
          "#", "# packed items (box envelopes, m)",
          "#  item                                         x0      x1    half_w     z0      z1"]
    for b in BOXES_LE:
        L.append(f"  {b.name:44s}{b.x0:7.3f}{b.x1:8.3f}{b.hw:9.3f}{b.z0:8.3f}{b.z1:8.3f}")
    return "\n".join(L) + "\n"


def svg_3view():
    k = loft26e.SVG_SCALE
    sv = loft26e.Svg(1000, 980, "Fischer 26E-LE — general arrangement and ground line (fischer26ele_loft.py)")
    B = loft26e.B_SPAN
    nh = loft26e.N_WING_HALF
    # PLAN
    ox, oy = 500.0, 70.0

    def T(x, y):
        return ox + y * k, oy + x * k
    ss = [B / 2 * (i / nh) for i in range(-nh, nh + 1)]
    le = [T(*(lambda p: (p[0], p[1]))(loft26e.wing_point(s, 0.0, 0.0))) for s in ss]
    te = [T(*(lambda p: (p[0], p[1]))(loft26e.wing_point(s, 1.0, 0.0))) for s in reversed(ss)]
    sv.poly(le + te, closed=True, fill="#eef3fa")
    pts = [(x, POD.section(x)[0]) for x in [POD.L * i / 120 for i in range(121)]]
    sv.poly([T(x, a) for x, a in pts] + [T(x, -a) for x, a in reversed(pts)], closed=True, fill="#f4f4f4")
    for side in (1, -1):
        y = side * loft26e.Y_BOOM
        r = pd26e.BOOM_D / 2
        sv.poly([T(loft26e.X_BOOM_0, y - r), T(loft26e.X_BOOM_1, y - r), T(loft26e.X_BOOM_1, y + r),
                 T(loft26e.X_BOOM_0, y + r)], closed=True)
        mg = loft26e.mast_geometry(side)
        sv.circle(*T(mg["x"], mg["y"]), R_MAST_POD * k, stroke=GREEN)
        for kk in (1, 2):
            ang = math.radians(-90.0 + kk * loft26e.MAST_SPREAD_DEG)
            sv.poly([T(mg["x"], mg["y"]), T(mg["x"], mg["y"] + math.cos(ang) * (R_MAST_POD + pd26e.MAST_L))],
                    stroke=GREEN, sw=1.5)
    sv.poly([T(loft26e.X_HT_LE, -loft26e.Y_BOOM), T(loft26e.X_HT_LE + pd26e.C_HT, -loft26e.Y_BOOM),
             T(loft26e.X_HT_LE + pd26e.C_HT, loft26e.Y_BOOM), T(loft26e.X_HT_LE, loft26e.Y_BOOM)], closed=True, fill="#eef3fa")
    sv.poly([T(loft26e.X_PROP, -PROP_R), T(loft26e.X_PROP, PROP_R)], stroke=RED, sw=2.5)
    sv.circle(*T(LAYOUT_LE["dome_info"]["x"], 0.0), 0.5 * pd26e.DOME_D * k, stroke=BLUE)
    sv.circle(*T(X_WELL, 0.0), R_APERTURE * k, stroke=INK, dash="3,3")
    for b, col in ((MODULE, BLUE), (TRAY, GREEN)):
        sv.poly([T(b.x0, -b.hw), T(b.x1, -b.hw), T(b.x1, b.hw), T(b.x0, b.hw)], closed=True, stroke=col, dash="4,2")
    if CANOPY_BOX_LE:
        hw = 0.8 * CANOPY_BOX_LE.hw
        sv.poly([T(CANOPY_BOX_LE.x0, -hw), T(CANOPY_BOX_LE.x1, -hw), T(CANOPY_BOX_LE.x1, hw), T(CANOPY_BOX_LE.x0, hw)],
                closed=True, stroke=RED, dash="5,3")
    sv.text(20, 60, "PLAN", 12, weight="bold")
    sv.text(*T(0.2, B / 2 - 0.9), f"span {B:.3f} m, S {loft26e.S_REF:.2f} m^2", 11)
    sv.text(*T(-0.1, 0.25), f"pod {POD.L:.3f} m", 11)
    sv.text(*T(X_WELL + R_APERTURE + 0.02, -0.55), "closure panel (dashed circle); module blue, tray green", 10)
    # FRONT
    ox, oy = 500.0, 650.0

    def F(y, z):
        return ox + y * k, oy - z * k
    up = [F(*loft26e.wing_point(s, 0.3, loft26e.sd7062_upper(0.3))[1:]) for s in ss]
    lo = [F(*loft26e.wing_point(s, 0.3, loft26e.sd7062_lower(0.3))[1:]) for s in reversed(ss)]
    sv.poly(up + lo, closed=True, fill="#eef3fa")
    a, b, zc, n = POD.section(pd26e.X_PACK_C)
    sv.poly([F(*(lambda p: (p[0], p[1] + zc))(loft26e.superellipse_pt(a, b, n, 2 * math.pi * i / 72))) for i in range(72)],
            closed=True, fill="#f4f4f4")
    sv.circle(*F(0.0, loft26e.Z_THRUST), PROP_R * k, stroke=RED, dash="6,3")
    for side in (1, -1):
        sv.circle(*F(side * loft26e.Y_BOOM, loft26e.Z_BOOM), pd26e.BOOM_D / 2 * k)
        t = pd26e.TC_TAIL * pd26e.C_VT / 2
        y = side * loft26e.Y_BOOM
        sv.poly([F(y - t, loft26e.Z_FIN_0), F(y + t, loft26e.Z_FIN_0), F(y + t, loft26e.Z_FIN_1), F(y - t, loft26e.Z_FIN_1)],
                closed=True, fill="#dddddd")
        mg = loft26e.mast_geometry(side)
        sv.circle(*F(mg["y"], mg["z"]), R_MAST_POD * k, stroke=GREEN)
        sv.poly([F(mg["y"], mg["z"]), F(mg["y"], mg["z_wing"])], stroke=GREEN, sw=2)
        for kk in range(3):
            ang = math.radians(-90.0 + kk * loft26e.MAST_SPREAD_DEG)
            L_ = R_MAST_POD + pd26e.MAST_L
            sv.poly([F(mg["y"], mg["z"]), F(mg["y"] + math.cos(ang) * L_, mg["z"] + math.sin(ang) * L_)], stroke=GREEN, sw=1.5)
    th = pd26e.TC_TAIL * pd26e.C_HT / 2
    sv.poly([F(-loft26e.Y_BOOM, loft26e.Z_HT - th), F(loft26e.Y_BOOM, loft26e.Z_HT - th),
             F(loft26e.Y_BOOM, loft26e.Z_HT + th), F(-loft26e.Y_BOOM, loft26e.Z_HT + th)], closed=True)
    zg = Z_BELLY_LOFT - H_BAG_REST
    sv.poly([F(-B / 2, zg), F(B / 2, zg)], stroke=GREY, dash="8,4")
    sv.text(*F(B / 2 - 1.2, zg - 0.08), "ground, at rest on the emptied airbag", 10, fill=GREY)
    sv.poly([F(-B / 2, Z_LOWEST_LOFT), F(B / 2, Z_LOWEST_LOFT)], stroke=RED, dash="2,2")
    sv.text(*F(-B / 2 + 0.05, Z_LOWEST_LOFT + 0.02), f"lowest point of the pod: belly z {Z_LOWEST_LOFT * 1000:+.0f} mm", 10, fill=RED)
    sv.poly([F(-B / 2, Z_MAST_POD_BOTTOM_LOFT), F(B / 2, Z_MAST_POD_BOTTOM_LOFT)], stroke=GREEN, dash="2,2")
    sv.text(*F(-B / 2 + 0.05, Z_MAST_POD_BOTTOM_LOFT + 0.02), f"mast-pod bottom z {Z_MAST_POD_BOTTOM_LOFT * 1000:+.0f} mm", 10, fill=GREEN)
    phi = math.radians(ROLL_STRIKE_POD_LOFT)
    for phi_, col, dash in ((phi, RED, None), (math.radians(ROLL_STRIKE_POD_SD), GREY, "4,3")):
        sv.poly([F(-B / 2, Z_LOWEST_LOFT - B / 2 * math.tan(phi_)), F(B / 2, Z_LOWEST_LOFT + B / 2 * math.tan(phi_))],
                stroke=col, dash=dash, sw=1.5)
    sv.text(*F(0.6, Z_LOWEST_LOFT + 0.6 * math.tan(phi) + 0.03),
            f"rolled ground line: pod strikes at {ROLL_STRIKE_POD_LOFT:.2f} deg (layer 2: {ROLL_STRIKE_POD_SD:.2f}, grey)", 10, fill=RED)
    sv.text(20, 540, "FRONT", 12, weight="bold")
    # SIDE
    ox, oy = 60.0, 880.0

    def S_(x, z):
        return ox + x * k * 0.95, oy - z * k * 0.95
    sv.poly([S_(*p) for p in loft26e._pod_profile_pts(1)] + [S_(*p) for p in reversed(loft26e._pod_profile_pts(-1))],
            closed=True, fill="#f4f4f4")
    sv.poly([S_(loft26e.wing_point(0.0, x, z)[0], loft26e.wing_point(0.0, x, z)[2]) for x, z in loft26e.AIRFOIL_LOOP],
            closed=True, fill="#eef3fa")
    r_b = pd26e.BOOM_D / 2
    sv.poly([S_(loft26e.X_BOOM_0, loft26e.Z_BOOM - r_b), S_(loft26e.X_BOOM_1, loft26e.Z_BOOM - r_b),
             S_(loft26e.X_BOOM_1, loft26e.Z_BOOM + r_b), S_(loft26e.X_BOOM_0, loft26e.Z_BOOM + r_b)], closed=True)
    x0 = pd26e.X_TAIL_QC - 0.25 * pd26e.C_VT
    sv.poly([S_(x0, loft26e.Z_FIN_0), S_(x0 + pd26e.C_VT, loft26e.Z_FIN_0), S_(x0 + pd26e.C_VT, loft26e.Z_FIN_1),
             S_(x0, loft26e.Z_FIN_1)], closed=True, fill="#dddddd")
    sv.poly([S_(*loft26e.htail_point(0.0, x, z)[0::2]) for x, z in loft26e.TAIL_LOOP], closed=True, fill="#eef3fa")
    sv.poly([S_(loft26e.X_PROP, loft26e.Z_THRUST - PROP_R), S_(loft26e.X_PROP, loft26e.Z_THRUST + PROP_R)], stroke=RED, sw=2.5)
    dm = LAYOUT_LE["dome_info"]
    sv.poly([S_(dm["x"] + 0.5 * pd26e.DOME_D * math.cos(math.pi * i / 20),
                dm["z_base"] + (pd26e.DOME_H + loft26e.DOME_BASE_H) * math.sin(math.pi * i / 20)) for i in range(21)],
            stroke=BLUE)
    mg = loft26e.mast_geometry(1)
    sv.circle(*S_(mg["x"], mg["z"]), R_MAST_POD * k * 0.95, stroke=GREEN, dash="3,2")
    sv.poly([S_(mg["x"], mg["z"]), S_(mg["x"], mg["z"] - R_MAST_POD - pd26e.MAST_L)], stroke=GREEN, dash="3,2")
    for b, col in ((MODULE, BLUE), (TRAY, GREEN)):
        sv.poly([S_(b.x0, b.z0), S_(b.x1, b.z0), S_(b.x1, b.z1), S_(b.x0, b.z1)], closed=True, stroke=col, sw=1.2)
    sv.poly([S_(X_WELL - R_APERTURE, Z_BELLY_LOFT), S_(X_WELL + R_APERTURE, Z_BELLY_LOFT)], stroke=INK, sw=3)
    sv.poly([S_(-0.05, zg), S_(loft26e.X_BOOM_1 + 0.05, zg)], stroke=GREY, dash="8,4")
    sv.poly([S_(-0.05, Z_LOWEST_LOFT), S_(loft26e.X_BOOM_1 + 0.05, Z_LOWEST_LOFT)], stroke=RED, dash="2,2")
    sv.text(20, 745, "SIDE", 12, weight="bold")
    sv.text(560, 800, f"MTOW {MTOW:.2f} kg   CG {X_CG_PACKED:.3f} m ({CG_FRAC_PACKED:.1%} MAC) as packed", 11)
    sv.text(560, 818, f"pod {POD.L:.3f} x {loft26e.POD_W_MAX * 1000:.0f} x {loft26e.POD_H_MAX * 1000:.0f} mm, "
                      f"d_eq {D_EQ_MAX_LOFT * 1000:.0f} mm (the 26E's OML)", 11)
    sv.text(560, 836, f"keel bulkhead + main pack aft {SHIFT_LOFT * 1000:.0f} mm; {DP_LOFT} forward strings + tray", 11)
    sv.text(560, 854, f"scale {loft26e.SVG_SCALE:.0f} px/m (side {0.95 * loft26e.SVG_SCALE:.1f} px/m); dashed = hidden/stowed", 11)
    return sv.render()


def svg_inboard():
    k = loft26e.SVG_SCALE_INBOARD
    Wd = int((POD.L + 0.25) * k) + 80
    sv = loft26e.Svg(Wd, 470, "Fischer 26E-LE — pod inboard profile, as packed (fischer26ele_loft.py)")
    ox, oy = 40.0, 250.0

    def P(x, z):
        return ox + x * k, oy - z * k
    sv.poly([P(*p) for p in loft26e._pod_profile_pts(1)] + [P(*p) for p in reversed(loft26e._pod_profile_pts(-1))],
            closed=True, fill="#f7f7f7")
    sv.poly([P(loft26e.wing_point(0.0, x, z)[0], loft26e.wing_point(0.0, x, z)[2]) for x, z in loft26e.AIRFOIL_LOOP],
            closed=True, fill="#eef3fa", stroke=BLUE)
    for _n, x in FRAMES_LE:
        a, b, zc, n = POD.section(x)
        sv.poly([P(x, max(zc - b, Z_BELLY_LOFT)), P(x, min(zc + b, loft26e.wing_cap(x) + loft26e.WING_ROOT_CLEAR))],
                stroke=GREY, dash="2,2")
    cols = {"battery": "#f9e0b0", "recovery": "#f6c9c4", "landing": "#d9ead3", "avionics": "#d0e0f5",
            "ESC": "#e6d5f0", "forward pack": "#cfe8ff", "SDR": "#d5f0d5"}
    for b in BOXES_LE:
        c = next((v for kk, v in cols.items() if b.name.startswith(kk) or kk in b.name), "#eeeeee")
        sv.poly([P(b.x0, b.z0), P(b.x1, b.z0), P(b.x1, b.z1), P(b.x0, b.z1)], closed=True, fill=c, sw=0.8)
        sv.text(*P(b.x0 + 0.005, b.z1 - loft26e.SVG_MARK_M), b.name.split(" (")[0], 9)
    sv.poly([P(X_KEEL_BULKHEAD_LOFT, Z_BELLY_LOFT), P(X_KEEL_BULKHEAD_LOFT, POD.b_max)], stroke=RED, sw=2)
    sv.text(*P(X_KEEL_BULKHEAD_LOFT + 0.005, POD.b_max + 0.03), f"keel bulkhead x {X_KEEL_BULKHEAD_LOFT:.3f}", 9, fill=RED)
    sv.poly([P(X_WELL - R_APERTURE, Z_BELLY_LOFT), P(X_WELL + R_APERTURE, Z_BELLY_LOFT)], stroke=INK, sw=3)
    sv.text(*P(X_WELL - R_APERTURE, Z_BELLY_LOFT - 0.03), "closure panel (flush)", 9)
    sv.poly([P(loft26e.X_PROP, loft26e.Z_THRUST - PROP_R * 0.35), P(loft26e.X_PROP, loft26e.Z_THRUST + PROP_R * 0.35)],
            stroke=RED, sw=2.5)
    for x, lbl, col, dy in ((pd.X_CG, "CG layer 1", GREY, 0), (X_CG_PACKED, "CG as packed", RED, 14),
                            (pd26e.X_MAC_LE + pd.X_NP * loft26e.MAC, "NP", GREEN, 28)):
        sv.poly([P(x, -0.20), P(x - loft26e.SVG_MARK_M, -0.225), P(x + loft26e.SVG_MARK_M, -0.225)], closed=True, fill=col, stroke=col)
        sv.text(P(x, 0)[0] + 6, P(0, -0.2)[1] + 30 + dy, f"{lbl} {x:.3f} m", 10, fill=col)
    if CANOPY_BOX_LE:
        sv.poly([P(CANOPY_BOX_LE.x0, POD.b_max + loft26e.SVG_MARK_M), P(CANOPY_BOX_LE.x1, POD.b_max + loft26e.SVG_MARK_M)],
                stroke=RED, sw=3)
        sv.text(*P(CANOPY_BOX_LE.x0, POD.b_max + 0.03), f"dorsal hatch {CANOPY_BOX_LE.L * 1000:.0f} mm", 10, fill=RED)
    for i in range(int(POD.L / 0.1) + 1):
        sv.poly([P(0.1 * i, -0.17), P(0.1 * i, -0.18)], stroke=INK)
        sv.text(*P(0.1 * i - 0.008, -0.195), f"{0.1 * i:.1f}", 9)
    sv.text(20, 460, f"x from the pod nose (m); scale {k:.0f} px/m; turret ball and Starlink fairing removed, "
                     "well closed flush; frames dashed grey", 10)
    return sv.render()


def write_outputs(out_dir=OUT_DIR):
    """Write the five geometry files; returns [(name, bytes)]. Called only from main()."""
    os.makedirs(out_dir, exist_ok=True)
    texts = (obj_text(), dxf_text(), svg_3view(), svg_inboard(), offsets_text())
    done = []
    for name, txt in zip(OUTPUT_FILES, texts):
        with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(txt)
        done.append((name, len(txt.encode("utf-8"))))
    return done


# ───────────────────────────────────────────────────────── 6. what layers 1 and 2 hung on the nose, re-done
ROWS_PACKED = rows_le(LAYOUT_LE, DP_LOFT, 0.0)
KEEL_ROW_LE = next(r for r in ROWS_PACKED if r[0].startswith("pack mounting"))
M_FWD_TRAY = sd.M_FWD_TRAY
X_FWD_TRAY_LOFT = (sd.M_FWD_MODULE * MODULE.xc + pd.M_SDR_CORE * TRAY.xc) / M_FWD_TRAY
Z_FWD_TRAY_LOFT = (sd.M_FWD_MODULE * MODULE.zc + pd.M_SDR_CORE * TRAY.zc) / M_FWD_TRAY
TRAY_ARM_LOFT = X_KEEL_BULKHEAD_LOFT - X_FWD_TRAY_LOFT          # m, cantilever from the keel bulkhead as packed
TRAY_Z_OFFSET_LOFT = KEEL_ROW_LE[3] - Z_FWD_TRAY_LOFT           # m, tray centroid below the keel's attachment line
M_TRAY_ROOT_FWD_LOFT = sd.P_TRAY_FWD * TRAY_Z_OFFSET_LOFT       # Nm at the bulkhead, forward crash
M_TRAY_ROOT_DOWN_LOFT = sd.P_TRAY_DOWN * TRAY_ARM_LOFT          # Nm at the bulkhead, down crash
PROP_TIP_CLEAR_CONTACT = dict(GROUND_CONTACT_LE)["prop blade stopped vertical, tip"]
PROP_TIP_CLEAR_CONTACT_26E = dict(loft26e.GROUND_CONTACT)["prop blade stopped vertical, tip"]
# the airbag contact height at which a prop stopped vertical just clears the ground, from the same pitched geometry
H_BAG_PROP_CLEAR = H_BAG_CONTACT - PROP_TIP_CLEAR_CONTACT / math.cos(math.radians(THETA_HANG))


# ═══════════════════════════════════════════════════════════════════ reports
def _hr(ch="="):
    print(ch * W)


def _hdr(title):
    print()
    _hr()
    print(title)
    _hr()


say = sd.say


def well_report():
    _hdr("1. THE TURRET WELL, CLOSED")
    say(f"The 26E's ball rode proud through the belly: its chord circle on the belly line has radius "
        f"{R_APERTURE * 1000:.1f} mm (ball R {R_BALL * 1000:.1f} mm, centre {D_BELOW * 1000:.1f} mm below the belly line), "
        f"centred at x {X_WELL:.3f} m. Layer 2 sized the panel on the full ball diameter "
        f"({A_APERTURE_SD * 1e4:.1f} cm2); the aperture is {A_APERTURE_PLAN * 1e4:.1f} cm2.")
    print(f"  {'closure panel, flush':<52}{'value':>14}  unit")
    for name, val, unit in (
            ("aperture radius on the belly line", R_APERTURE * 1000, "mm"),
            ("pod belly line z (the loft's flat belly)", Z_BELLY_LOFT * 1000, "mm"),
            ("OML relief inside the aperture vs the belly plane", PANEL_RELIEF_MAX * 1000, "mm"),
            ("panel surface / projected area (slope factor)", PANEL["slope_factor"], "-"),
            ("panel centroid x", X_PANEL, "m"),
            ("panel centroid z", Z_PANEL * 1000, "mm"),
            ("bond land available, narrowest", FLANGE_MIN * 1000, "mm"),
            ("  ... at angle from +x (aft) round the circle", FLANGE_MIN_DEG, "deg"),
            ("bond land layer 2 / lam require", FLANGE_REQ * 1000, "mm"),
            ("share of the circle with less land than required", FLANGE_SHORT_FRAC * 100, "%"),
            ("bond area available (land capped at the required width)", A_BOND_AVAIL * 1e4, "cm2"),
            ("bond area layer 2 assumed (pi D x flange)", sd.A_PANEL_BOND * 1e4, "cm2"),
            ("ultimate normal load on the aperture", F_PANEL_ULT_LOFT, "N"),
            ("bond shear at ultimate on the land available", TAU_PANEL_BOND_LOFT / 1e6, "MPa"),
            ("bond margin of safety, land available", MS_PANEL_BOND_LOFT, "-"),
            ("admissible step k_adm = 100 nu / U at the station", K_ADM * 1e6, "um"),
            ("  nu = mu/rho, 1,500 m MSL", NU_STATION * 1e6, "mm2/s"),
            ("  U = layer 1's cruise TAS", V_STATION, "m/s")):
        print(f"  {name:<52}{val:>14.3f}  {unit}")
    say(f"The belly is flat across the whole aperture (relief {PANEL_RELIEF_MAX * 1000:.2f} mm): the panel is a flat "
        f"sandwich plate laid in the belly plane, flush by construction, with no step to price. The excrescence drag "
        f"of a flush, sealed panel whose step is held under k_adm is {EXCRESCENCE_CD0:.5f} (R-loft-LE-1); the 26E's own seam "
        f"and hatch allowance ({PARTS_LE['protuberances, seams, hatches']:.5f} of CD0 at the station) is in the polar below. "
        f"What is NOT as layer 2 drew it is the bond land: the pod's inner skin leaves {FLANGE_MIN * 1000:.1f} mm at "
        f"{FLANGE_MIN_DEG:.0f} degrees against {FLANGE_REQ * 1000:.0f} mm (R-loft-LE-2); the bond margin is still "
        f"{MS_PANEL_BOND_LOFT:+.0f}, so the land is a drawing fix, not a strength problem.")
    print()
    print(f"  {'panel mass build-up':<52}{'kg':>14}")
    for name, v in (("skin patch (area x the pod's shell kg/m2)", M_PANEL_SKIN), ("ring frame (perimeter x the pod's frame kg/m)", M_PANEL_FRAME),
                    ("bond flange (land area x shell kg/m2)", M_PANEL_FLANGE),
                    (f"fasteners ({sd.PANEL_FASTENERS} x {M_FASTENER_KG * 1000:.0f} g, ASSUMED)", M_PANEL_FASTENERS),
                    ("panel total", M_PANEL_LOFT), ("layer 1's row (ASSUMED there)", M_PANEL_L1)):
        print(f"  {name:<52}{v:>14.3f}")


def drag_report():
    _hdr("2. WETTED AREAS ON THE CLOSED MESHES, AND THE DRAG POLAR RE-RUN")
    print(f"  {'component':<28}{'26E mesh m2':>14}{'26E-LE mesh m2':>16}{'delta m2':>12}   {'layer 1 handbook m2':>20}")
    for k in ("wing", "pod", "booms (2)", "h-tail", "fins (2)", "Starlink fairing", "dome"):
        a = loft26e.SWET.get(k, 0.0)
        b = SWET_LE.get(k, 0.0)
        hb = loft26e.SWET_L1.get(k)
        print(f"  {k:<28}{a:>14.4f}{b:>16.4f}{b - a:>+12.4f}   {('%.4f' % hb) if hb is not None else '-':>20}")
    print(f"  {'total':<28}{SWET_TOTAL_26E:>14.4f}{SWET_TOTAL_LE:>16.4f}{SWET_TOTAL_LE - SWET_TOTAL_26E:>+12.4f}")
    say(f"The pod gains {DSWET['pod']:.3f} m2: the ball's hole ({DSWET_APERTURE:.3f} m2) is belly again, and the crown "
        f"under the Starlink fairing is exposed; the fairing itself ({-DSWET['Starlink fairing']:.3f} m2) is gone. The 26E's "
        f"pod area is reproduced to the last digit by this file's filter with the 26E's own hidden bodies "
        f"({POD_WETTED_26E_RECOMPUTED:.6f} vs {loft26e.SWET['pod']:.6f} m2).")
    print()
    print(f"  drag polar at the station: V {V_STATION:.2f} m/s TAS, rho {STATION_RHO:.4f} kg/m3, mu {STATION_MU * 1e6:.3f} uPa s")
    print(f"  {'':<44}{'CD0':>12}")
    print(f"  {'layer 1: pd.drag_polar (handbook areas)':<44}{CD0_L1_POLAR:>12.5f}")
    print(f"  {'26E-LE: closed-well mesh areas (this file)':<44}{CD0_LE_MESH:>12.5f}")
    print(f"  {'difference, this file - layer 1':<44}{DCD0_VS_L1:>+12.5f}   ({DCD0_VS_L1 / CD0_L1_POLAR:+.2%})")
    print(f"  {'the 26E configuration, same point (turret+Starlink)':<44}{CD0_26E_AT_STATION:>12.5f}")
    print(f"  {'excrescence added for the panel':<44}{EXCRESCENCE_CD0:>12.5f}")
    print()
    print(f"  {'CD0 part':<40}{'layer 1':>12}{'this file':>12}{'delta':>12}")
    for k in PARTS_L1:
        print(f"  {k[:39]:<40}{PARTS_L1[k]:>12.5f}{PARTS_LE.get(k, 0.0):>12.5f}{PARTS_LE.get(k, 0.0) - PARTS_L1[k]:>+12.5f}")
    print()
    say(f"On-station time, EMCON-2, ISA: layer 1 {pd.T_ONSTATION:.4f} h; mesh polar {T_ONSTATION_LE_MESH:.4f} h "
        f"({DT_ONSTATION_H * 60:+.2f} min); cruise power {pd.P_CRUISE_W:.1f} -> {P_CRUISE_LE_MESH_W:.1f} W.")


def packing_report():
    _hdr("3. THE NOSE RE-PACKED: WHAT THE WELL HOLDS")
    say(f"Layer 1 hung {pd.DP_NOSE} forward strings ({N_CELL_STRING * pd.DP_NOSE} cells, {pd.NOSE_MODULE['m']:.2f} kg, "
        f"{pd.NOSE_MODULE['E_usable']:.0f} Wh) and the {pd.M_SDR_CORE:.2f} kg SDR core in the vacated nose and ASSUMED room for "
        f"{pd.NOSE_P_MAX_VOLUME} strings. Packed with the 26E's packer: cell slot {PITCH * 1000:.1f} x {PITCH * 1000:.1f} x "
        f"{SLOT_H * 1000:.1f} mm, wrap {WRAP * 1000:.1f} mm on every face, tray {TRAY_DIMS[0] * 1000:.0f} x "
        f"{TRAY_DIMS[1] * 1000:.0f} x {TRAY_DIMS[2] * 1000:.0f} mm upright (ASSUMED), clearance {GAP * 1000:.0f} mm, the well "
        f"ending at the keel bulkhead x {X_WELL_AFT:.3f} m. The module-and-tray pair is searched exhaustively on the "
        f"{STEP * 1000:.0f} mm grid.")
    print()
    print(f"  {'capacity of the unmoved well (one module)':<62}{'strings':>10}")
    print(f"  {'with the SDR tray, tray upright':<62}{P_MAX_TRAY:>10d}")
    print(f"  {'with the SDR tray, tray free to lie on any face':<62}{P_MAX_TRAY_FREE:>10d}")
    print(f"  {'with NO tray (the tray displaced out of the well)':<62}{P_MAX_NOTRAY:>10d}")
    print(f"  {'layer 1 ASSUMED (pd.NOSE_P_MAX_VOLUME)':<62}{pd.NOSE_P_MAX_VOLUME:>10d}")
    print(f"  {'layer 1 ADOPTED (pd.DP_NOSE)':<62}{pd.DP_NOSE:>10d}")
    pl = ", ".join(f"{'+'.join(str(p) for p in parts)}: tray-first {'fits' if a else 'no'}, modules-first {'fits' if b else 'no'}"
                   for parts, a, b in PARTITIONS_TESTED)
    say(f"Split modules, first-fit (a lower bound, not a proof): {pl}.")
    print()
    print(f"  {'option':<46}{'fits':>5}{'dP':>3}{'shift':>7}{'SM aft':>8}{'MTOW':>8}{'Wh':>7}{'t h':>7}")
    for key in OPTION_ORDER:
        r = OPTIONS[key]
        if r is None:
            print(f"  {'(no shift within the search fits)':<46}")
            continue
        cg = r["cg"]
        sm = f"{cg['sm_aft']:.2%}" if cg else "-"
        mt = f"{cg['m']:.2f}" if cg else "-"
        e = f"{r['E_usable']:.0f}" if cg else "-"
        t = f"{r['mission']['t']:.3f}" if cg else "-"
        say(r["label"], indent=2)
        print(f"  {'':<46}{'yes' if r['fits'] else 'NO':>5}{r['dP']:>3d}{r['delta'] * 1000:>5.0f}mm{sm:>8}{mt:>8}{e:>7}{t:>7}")
        for nm, why in r["missing"]:
            say(f"does not fit: {nm} ({why})", indent=6)
        if cg and r["ballast"] > 0:
            say(f"lead to hold the {SM_TARGET:.0%} aft margin: {r['ballast']:.2f} kg", indent=6)
    say(f"Layer 1's set does not fit the well as drawn: {', '.join(ITEMS_NOT_FITTED_L1_SET)}. The least change that keeps "
        f"layer 1's aircraft is {ADOPTION_RULE}: the keel bulkhead (the well's aft end) and the main pack move aft "
        f"{SHIFT_LOFT * 1000:.0f} mm, {DP_LOFT} forward strings, mass and energy unchanged. "
        f"One step less ({(SHIFT_LOFT - STEP) * 1000:.0f} mm) does not fit. Balance alone needs only {pd.DP_BAL} string "
        f"(layer 1's R-LE-CG); the rest of layer 1's strings are energy fill and are what the shift buys.")
    print()
    print(f"  {'adopted packing: box envelopes':<46}{'x0 m':>8}{'x1 m':>8}{'W m':>8}{'z0 m':>8}{'z1 m':>8}{'kg':>8}")
    for b in BOXES_LE:
        print(f"  {b.name[:45]:<46}{b.x0:>8.3f}{b.x1:>8.3f}{2 * b.hw:>8.3f}{b.z0:>8.3f}{b.z1:>8.3f}{b.mass:>8.2f}")
    arr = NOSE_MODULE_ARRANGEMENT
    say(f"Forward module: {arr[1]} x {arr[2]} x {arr[3]} cell slots, cell axis along {arr[0]}, {arr[4]} spare slots; "
        f"box {NOSE_MODULE_BOX[0] * 1000:.1f} x {NOSE_MODULE_BOX[1] * 1000:.1f} x {NOSE_MODULE_BOX[2] * 1000:.1f} mm "
        f"(NOSE_MODULE_BOX). SDR tray (TRAY_BOX): {TRAY_BOX[0] * 1000:.0f} x {TRAY_BOX[1] * 1000:.0f} x "
        f"{TRAY_BOX[2] * 1000:.0f} mm at x {TRAY_STATION[0]:.3f} m, z {TRAY_STATION[1] * 1000:+.1f} mm. Keel bulkhead x "
        f"{X_KEEL_BULKHEAD_LOFT:.3f} m (26E {X_WELL_AFT:.3f}); main pack x {X_PACK_LOFT_LE:.3f} m (26E "
        f"{loft26e.X_PACK_LOFT:.3f}); items not fitted as packed: {N_NOT_FITTED_PACKED}.")


def stations_report():
    _hdr("4. AS-PACKED STATIONS AGAINST LAYER 1'S ARMS, AND THE CG")
    print(f"  {'item':<24}{'x layer 1':>10}{'x packed':>10}{'dx mm':>9}{'z layer 1':>11}{'z packed':>10}{'dz mm':>9}")
    for k, (xl, zl) in STATIONS_L1.items():
        xp, zp = STATIONS_AS_PACKED[k]
        print(f"  {k:<24}{xl:>10.3f}{xp:>10.3f}{(xp - xl) * 1000:>+9.1f}{zl:>11.3f}{zp:>10.3f}{(zp - zl) * 1000:>+9.1f}")
    print()
    print(f"  {'mass row, stations moved':<38}{'kg':>6}{'x l1':>8}{'x pack':>8}{'dx mm':>8}{'z l1':>8}{'z pack':>8}{'dz mm':>8}")
    for (n0, m0, x0, z0, _b0), (n1, m1, x1, z1, _b1) in zip(pd.MASS_ITEMS, ROWS_PACKED):
        if abs(x1 - x0) > 5e-4 or abs(z1 - z0) > 5e-4:
            print(f"  {n0[:37]:<38}{m0:>6.2f}{x0:>8.3f}{x1:>8.3f}{(x1 - x0) * 1000:>+8.1f}{z0:>8.3f}{z1:>8.3f}{(z1 - z0) * 1000:>+8.1f}")
    say(f"Layer 1's forward-module (z {pd.Z_NOSE_MODULE * 1000:+.0f} mm), SDR-core (z {pd.Z_SDR_CORE * 1000:+.0f} mm) and closure-panel "
        f"(z {pd.Z_WELL_CLOSURE * 1000:+.0f} mm) stations sit below the belly line at z {Z_BELLY_LOFT * 1000:+.1f} mm: those items "
        f"cannot be where layer 1 put them.")
    print()
    print(f"  {'fit':<46}{'kg':>8}{'CG l1 arms':>12}{'CG packed':>11}{'dx mm':>8}")
    for (n1, m1, x1, f1, z1), (n2, m2, x2, f2, z2) in zip(CG_L1_ARMS["cases"], CG_PACKED["cases"]):
        print(f"  {n2[:45]:<46}{m2:>8.2f}{f1:>12.2%}{f2:>11.2%}{(x2 - x1) * 1000:>+8.1f}")
    say(f"Full-set CG x: layer 1 {pd.X_CG:.4f} m (this file on layer 1's arms {CG_L1_ARMS['x']:.4f}); packed {X_CG_PACKED:.4f} m; "
        f"height {Z_CG_PACKED * 1000:+.1f} mm. Static margin aft: layer 1 {pd.SM_AFT:.2%}; packed {SM_AFT_PACKED:.2%} (target "
        f"{SM_TARGET:.0%}, gate {pd.SM_GATE:.0%}); forward {SM_FWD_PACKED:.2%} (limit {pd.SM_GATE_HI:.0%}); lead needed: "
        f"{ADOPTED['ballast']:.2f} kg.")
    print()
    print(f"  {'MASS DELTAS vs layer-1 rows':<30}{'basis (pd.MASS_BASIS)':<30}{'kg l1':>8}{'kg here':>9}{'delta':>8}")
    for name, basis, m0, m1, why in MASS_DELTAS:
        print(f"  {name[:29]:<30}{basis[:29]:<30}{m0:>8.3f}{m1:>9.3f}{m1 - m0:>+8.3f}")
        say(why, indent=6)
    say(f"Neither delta is adopted into pd.MTOW here (layer 1's closure stands, `mass` composes). If both were: MTOW "
        f"{MTOW_IF_ADOPTED:.2f} kg ({DM_TOTAL:+.2f}), CG {CG_FRAC_DM:.2%} MAC, aft margin {SM_AFT_DM:.2%}.")
    print()
    say(f"Tray as a load path (replaces sd's arms): x_tray {X_FWD_TRAY_LOFT:.3f} m (sd {sd.X_FWD_TRAY:.3f}); cantilever from the keel "
        f"bulkhead {TRAY_ARM_LOFT * 1000:.0f} mm (sd {sd.TRAY_ARM * 1000:.0f}); down-crash root moment {M_TRAY_ROOT_DOWN_LOFT:.0f} Nm "
        f"(sd {sd.M_TRAY_ROOT_DOWN:.0f}); forward-crash offset {TRAY_Z_OFFSET_LOFT * 1000:.0f} mm -> {M_TRAY_ROOT_FWD_LOFT:.0f} Nm "
        f"(sd {sd.M_TRAY_ROOT_FWD:.0f}).")


def ground_report():
    _hdr("5. THE GROUND LINE (the belly is the lowest point)")
    say(f"The 26E's lowest point was the proud ball: z {Z_LOWEST_26E_BALL * 1000:+.0f} mm. Without it the pod's lowest point is the "
        f"flat belly, z {Z_LOWEST_LOFT * 1000:+.1f} mm; layer 2 drew it at {Z_BELLY_SD * 1000:+.1f} mm (the equivalent-diameter radius, "
        f"not the loft's belly), {Z_BELLY_ERROR_SD * 1000:+.1f} mm lower than the loft has it. The mast-gimbal pod's bottom is "
        f"at z {Z_MAST_POD_BOTTOM_LOFT * 1000:+.1f} mm (layer 2: {sd.Z_MAST_POD_BOTTOM * 1000:+.1f}); a mast pointing straight down "
        f"reaches z {Z_MAST_TIP_DOWN_LOFT * 1000:+.0f} mm, {'below' if MAST_TIP_BELOW_BELLY else 'above'} the belly.")
    print()
    print(f"  {'roll to first ground strike, deg':<44}{'layer 2 (sd)':>14}{'this file':>12}{'chine pivot':>13}")
    print(f"  {'mast-gimbal pod (pylon at y ' + format(pd26e.Y_MAST_GIMBAL, '.2f') + ' m)':<44}{ROLL_STRIKE_POD_SD:>14.2f}{ROLL_STRIKE_POD_LOFT:>12.2f}{ROLL_STRIKE_POD_CHINE:>13.2f}")
    print(f"  {'wing tip':<44}{ROLL_STRIKE_TIP_SD:>14.2f}{ROLL_STRIKE_TIP_LOFT:>12.2f}{ROLL_STRIKE_TIP_CHINE:>13.2f}")
    print(f"  {'the 26E (ball): mast-gimbal pod':<44}{ROLL_STRIKE_POD_26E_BALL:>14.2f}")
    say(f"'This file' pivots the ground plane on the centre line at the loft's belly, a mast-pod sphere (radius "
        f"{R_MAST_POD * 1000:.0f} mm) against the plane (the conservative bound); 'chine pivot' lets the plane rest on the pod's own "
        f"section hull, whose widest low edge is the belly's chine at y {Y_CHINE:.3f} m, which takes the weight and buys "
        f"{ROLL_STRIKE_POD_CHINE - ROLL_STRIKE_POD_LOFT:.2f} degrees. The pod "
        f"{'still touches first' if POD_STRIKES_FIRST else 'no longer touches first'}, before the wing tip.")
    print()
    say(f"heights above the ground plane (bag bottom), m: first contact (bag {H_BAG_CONTACT:.3f} m, nose up "
        f"{THETA_HANG:.0f} deg) / at rest (bag {H_BAG_REST:.3f} m)")
    rest = dict(GROUND_REST_LE)
    for nm, h in GROUND_CONTACT_LE:
        print(f"  {nm:<46}{h:>9.3f}{rest[nm]:>9.3f}")
    say(f"A prop stopped vertical is {-PROP_TIP_CLEAR_CONTACT * 1000:.0f} mm INTO the ground at first contact (the 26E: "
        f"{PROP_TIP_CLEAR_CONTACT_26E * 1000:+.0f} mm, because its bag stood tall to hold the ball clear); it clears only if the bag "
        f"is {H_BAG_PROP_CLEAR * 1000:.0f} mm at contact or the blades are parked horizontal (R-loft-LE-5). The flush panel itself "
        f"is {PANEL_CLEAR_CONTACT * 1000:.0f} mm above the ground at contact (the 26E's ball bottom: "
        f"{BALL_CLEAR_CONTACT_26E * 1000:.0f} mm).")


def outputs_report(done):
    _hdr("6. FILES WRITTEN under out/")
    for name, n in done:
        print(f"  out/{name:28s}{n:>12,d} bytes")
    say(f"{N_COMPONENTS_LE} closed components, {N_TRIANGLES_LE:,d} triangles, Euler sum {EULER_TOTAL_LE} "
        f"(2 per component = {2 * N_COMPONENTS_LE}); wing area from the sections {WING_AREA_MESH:.4f} m2 "
        f"(pd26e.S_REF {pd26e.S_REF:.4f})")


# ───────────────────────────────────────────────────────── 7. DELTA AGAINST THE 26E
DELTA_ROWS = [
    # (quantity, value_26e (read live from the parent), value_26ele, cause)
    ("wetted area, total mesh, m^2", loft26e.SWET_TOTAL, SWET_TOTAL_LE, "ball hole closed (+), Starlink fairing out (-)"),
    ("wetted area, pod, m^2", loft26e.SWET["pod"], SWET_LE["pod"], "hole + crown under the fairing exposed"),
    ("CD0 at each design point", loft26e.CD0_LOFT, CD0_LE_MESH, "turret, Starlink out; station density"),
    ("CD0 mesh minus handbook, dCD0", loft26e.DCD0, DCD0_VS_L1, "mesh areas vs layer 1's polar"),
    ("on-station change from the mesh polar, h", loft26e.DT_ONSTATION_H, DT_ONSTATION_H, "same, in hours"),
    ("CG full set as packed, % MAC", pd.cg_frac(loft26e.CG_PACKED), CG_FRAC_PACKED, "strings fwd, pack and bulkhead aft"),
    ("CG aft limit as packed, % MAC", loft26e.CG_AFT_LOFT, CG_PACKED["aft"], "most-aft fit, as packed"),
    ("static margin aft as packed, % MAC", loft26e.SM_AFT_LOFT, SM_AFT_PACKED, "R-LE-CG strings; the shift costs some"),
    ("pod max section, equivalent d, mm", loft26e.D_POD_EQ_MAX_LOFT * 1000, D_EQ_MAX_LOFT * 1000, "D5: the 26E's OML"),
    ("pod max section, width, mm", loft26e.POD_W_MAX * 1000, loft26e.POD_W_MAX * 1000, "D5: the 26E's OML"),
    ("pod max section, height, mm", loft26e.POD_H_MAX * 1000, loft26e.POD_H_MAX * 1000, "D5: the 26E's OML"),
    ("lowest point of the pod, z mm", Z_LOWEST_26E_BALL * 1000, Z_LOWEST_LOFT * 1000, "ball gone: the belly"),
    ("roll to mast-pod strike, deg", sd.ROLL_STRIKE_POD_26E, ROLL_STRIKE_POD_LOFT, "belly is the low point"),
    ("items not fitted, layer 1's set", len(loft26e.ADOPTED["missing"]), N_NOT_FITTED_L1_SET, "4 strings + tray: no room"),
    ("items not fitted, as packed", len(loft26e.ADOPTED["missing"]), N_NOT_FITTED_PACKED, "after the bulkhead shift"),
    ("forward strings housed in the nose", 0, DP_LOFT, "layer 1's module, packed"),
    ("keel bulkhead station, m", pd26e.X_NOSE_KIT_AFT, X_KEEL_BULKHEAD_LOFT, "moved aft to open the well"),
    ("main pack station, m", loft26e.X_PACK_LOFT, X_PACK_LOFT_LE, "moves with the bulkhead"),
    ("closed components, count", loft26e.N_COMPONENTS, N_COMPONENTS_LE, "turret, Starlink out; panel in"),
]


def delta_report():
    _hdr("7. DELTA AGAINST THE 26E — 26E live from fischer26e_loft, 26E-LE this file, cause")
    print(f"  {'quantity':<42}{'26E (frozen)':>14}{'26E-LE':>12}{'delta':>11}")
    for name, a, b, cause in DELTA_ROWS:
        if "% MAC" in name:
            fa, fb, fd = f"{a:14.2%}", f"{b:12.2%}", f"{b - a:+11.2%}"
        elif "dCD0" in name or name.startswith("CD0"):
            fa, fb, fd = f"{a:14.5f}", f"{b:12.5f}", f"{b - a:+11.5f}"
        elif "count" in name or name.startswith("items") or name.startswith("forward strings"):
            fa, fb, fd = f"{a:14.0f}", f"{b:12.0f}", f"{b - a:+11.0f}"
        elif name.endswith(", h"):
            fa, fb, fd = f"{a:14.4f}", f"{b:12.4f}", f"{b - a:+11.4f}"
        else:
            fa, fb, fd = f"{a:14.3f}", f"{b:12.3f}", f"{b - a:+11.3f}"
        print(f"  {name[:41]:<42}{fa}{fb}{fd}")
        say(f"cause: {cause}", indent=6)


# ───────────────────────────────────────────────────────── 8. requirements
REQUIREMENTS = [
    ("R-loft-LE-1",
     f"Closure panel flush and sealed (R-LE-PANEL): the belly is flat across the aperture (relief {PANEL_RELIEF_MAX * 1000:.2f} mm), so the "
     f"panel is a flat sandwich plate in the belly plane; its outer face meets the adjacent OML with a step <= k_adm = "
     f"{K_ADM * 1e6:.0f} um (Schlichting 100 nu/U at {pd.STATION_ALT:.0f} m MSL, {V_STATION:.1f} m/s) and a sealed gap, "
     f"checked at {PANEL_CHECK_POINTS} equally spaced stations round the circle on the first article; excrescence CD0 added "
     f"{EXCRESCENCE_CD0:.5f}. Over k_adm the panel carries an excrescence this file does not price."),
    ("R-loft-LE-2",
     f"Bond land: the pod structure leaves {FLANGE_MIN * 1000:.1f} mm of land at {FLANGE_MIN_DEG:.0f} deg round the aperture against the "
     f"{FLANGE_REQ * 1000:.0f} mm layer 2 assumes ({FLANGE_SHORT_FRAC:.0%} of the circle is short); the panel's flange is drawn to "
     f"the land available (>= {FLANGE_MIN * 1000:.0f} mm everywhere) with an inner doubler where more is wanted; acceptance: "
     f"bond shear <= {sd.TAU_BOND_DESIGN_MPA:.0f} MPa design on {A_BOND_AVAIL * 1e4:.1f} cm2 (margin {MS_PANEL_BOND_LOFT:+.0f})."),
    ("R-loft-LE-3",
     f"Volume (R-LE-VOL): the forward module ({DP_LOFT} strings, {N_CELL_STRING * DP_LOFT} cells) is one box "
     f"{NOSE_MODULE_BOX[0] * 1000:.0f} x {NOSE_MODULE_BOX[1] * 1000:.0f} x {NOSE_MODULE_BOX[2] * 1000:.0f} mm at x "
     f"{NOSE_MODULE_STATION[0]:.3f} m and the SDR tray {TRAY_BOX[0] * 1000:.0f} x {TRAY_BOX[1] * 1000:.0f} x "
     f"{TRAY_BOX[2] * 1000:.0f} mm at x {TRAY_STATION[0]:.3f} m, both ahead of a keel bulkhead at x {X_KEEL_BULKHEAD_LOFT:.3f} m "
     f"(the 26E's {X_WELL_AFT:.3f} m + {SHIFT_LOFT * 1000:.0f} mm) with the main pack at x {X_PACK_LOFT_LE:.3f} m; acceptance: "
     f"every face >= {GAP * 1000:.0f} mm from the inner skin and from its neighbour on the first article; bulkhead and "
     f"pack stations within +/-{STEP * 1000:.0f} mm; without the shift the well holds {P_MAX_TRAY} strings with the tray."),
    ("R-loft-LE-4",
     f"Balance as packed (R-LE-CG): full-set CG {CG_FRAC_PACKED:.2%} MAC, envelope {CG_PACKED['fwd']:.2%}-{CG_PACKED['aft']:.2%}, aft margin "
     f"{SM_AFT_PACKED:.2%} (target {SM_TARGET:.0%}, gate {pd.SM_GATE:.0%}), forward {SM_FWD_PACKED:.2%} (limit {pd.SM_GATE_HI:.0%}); "
     f"acceptance: the first article's weighed most-aft CG <= {pd.X_NP - SM_TARGET:.2%} MAC (predicted "
     f"{CG_PACKED['aft']:.2%}; the {SM_AFT_PACKED - SM_TARGET:.2%} MAC between them is the allowance for as-built mass and station "
     f"scatter), no lead."),
    ("R-loft-LE-5",
     f"Ground line: the pod's lowest point is the belly at z {Z_LOWEST_LOFT * 1000:+.1f} mm; the mast-gimbal pod touches at "
     f"{ROLL_STRIKE_POD_LOFT:.2f} deg of roll ({ROLL_STRIKE_POD_CHINE:.2f} on the chine), the wing tip at {ROLL_STRIKE_TIP_LOFT:.2f}; "
     f"acceptance: the pylon fuse (R-SD-LE-3) releases before the tip touches and the masts stow before touchdown; the propeller "
     f"is parked horizontal on recovery or the bag stands >= {H_BAG_PROP_CLEAR * 1000:.0f} mm at contact (a prop stopped vertical is "
     f"{PROP_TIP_CLEAR_CONTACT * 1000:+.0f} mm at {H_BAG_CONTACT * 1000:.0f} mm)."),
    ("R-loft-LE-6",
     f"OML (D5): the pod sections, wing, tail and booms are the 26E's: {len(dxf_stations())} frame sections and "
     f"{N_COMPONENTS_LE} meshes in out/; acceptance: first-article scan within 0 mm of the 26E's mould "
     f"(the same {loft26e.POD_W_MAX * 1000:.1f} x {loft26e.POD_H_MAX * 1000:.1f} mm max section), the panel the only new "
     f"surface on the belly."),
]


def requirements_report():
    _hdr("8. REQUIREMENTS (R-loft-LE-n) — each carries its acceptance number")
    for rid, text in REQUIREMENTS:
        say(f"{rid}: {text}", indent=2)
        print()


# ───────────────────────────────────────────────────────── 9. findings
PARENT_API_FINDINGS = [
    ("fischer26e_loft.py", "pack_pod(pod, x_pack)",
     "hard-wires turret_box(pod) as the one reserved item and takes no item list",
     "called as it is under Patched(loft26e, turret_box=...) returning the union of the module and the tray; the real boxes replace it"),
    ("fischer26e_loft.py", "rows_as_packed(lay, **kw)",
     "calls the 26E's pd.mass_items (gimbal and Starlink rows, no module, core or panel)",
     "rows_le(): layer 1's pd.mass_items with each moved row replaced by name; at layer 1's arms it reproduces pd.statement"),
    ("fischer26e_loft.py", "wetted_areas()",
     "reads the module's MESH / POD globals and masks the turret and the Starlink fairing",
     "pod_wetted(): the same centroid filter on the same pod mesh with this aircraft's hidden bodies; reproduces the 26E's pod area"),
    ("fischer26e_loft.py", "ground_heights(...)",
     "reads LAYOUT['gimbal_z'] (the ball) with no argument to leave it out",
     "ground_heights_le(): the same low-point list and geometry, the ball replaced by the flush panel"),
    ("fischer26e_loft.py", "build_all_meshes / write_outputs / dxf_text / offsets_text / svg_*",
     "bind MESHES, BOXES, LAYOUT, FRAMES, the turret and Starlink bodies and '26E' titles",
     "the 26E's component meshes reused by name, the dome and panel built here, writers re-drawn on the 26E's helpers"),
]
UPSTREAM_FINDINGS = [
    ("fischer26ele_pd.py", "NOSE_P_MAX_VOLUME", pd.NOSE_P_MAX_VOLUME, P_MAX_TRAY,
     f"the unmoved well holds {P_MAX_TRAY} strings with the tray ({P_MAX_NOTRAY} alone); {pd.DP_NOSE} needs the {SHIFT_LOFT * 1000:.0f} mm shift"),
    ("fischer26ele_pd.py", "X_NOSE_MODULE", pd.X_NOSE_MODULE, NOSE_MODULE_STATION[0], "as packed (m aft of nose)"),
    ("fischer26ele_pd.py", "Z_NOSE_MODULE", pd.Z_NOSE_MODULE, NOSE_MODULE_STATION[1], "as packed (m); layer 1's z is below the belly"),
    ("fischer26ele_pd.py", "X_SDR_CORE", pd.X_SDR_CORE, TRAY_STATION[0], "as packed (m)"),
    ("fischer26ele_pd.py", "Z_SDR_CORE", pd.Z_SDR_CORE, TRAY_STATION[1], "as packed (m); layer 1's z puts the tray through the belly"),
    ("fischer26ele_pd.py", "Z_WELL_CLOSURE", pd.Z_WELL_CLOSURE, Z_PANEL, "the panel IS the belly (m)"),
    ("fischer26ele_pd.py", "M_WELL_CLOSURE", pd.M_WELL_CLOSURE, M_PANEL_LOFT, "kg, built up; basis 'layer-1 estimate' replaced"),
    ("fischer26ele_pd.py", "X_CG", pd.X_CG, X_CG_PACKED, "m, full set, as packed (layer 1's arms are not reachable)"),
    ("fischer26ele_pd.py", "SM_AFT", pd.SM_AFT, SM_AFT_PACKED, "aft static margin as packed"),
    ("fischer26ele_sd.py", "Z_BELLY", sd.Z_BELLY, Z_BELLY_LOFT, "m: the loft's flat belly, not the equivalent-diameter radius"),
    ("fischer26ele_sd.py", "ROLL_STRIKE_POD_LE", sd.ROLL_STRIKE_POD_LE, ROLL_STRIKE_POD_LOFT, "deg, centre-line pivot on the drawn belly"),
    ("fischer26ele_sd.py", "ROLL_STRIKE_TIP_LE", sd.ROLL_STRIKE_TIP_LE, ROLL_STRIKE_TIP_LOFT, "deg, the wing's own tip section"),
    ("fischer26ele_sd.py", "PANEL_FLANGE_MM", float(sd.PANEL_FLANGE_MM), FLANGE_MIN * 1000, "mm of land the pod leaves, narrowest"),
    ("fischer26ele_sd.py", "A_PANEL_APERTURE", sd.A_PANEL_APERTURE, A_APERTURE_PLAN, "m2: the chord circle on the belly, not the ball's disc"),
    ("fischer26ele_sd.py", "MS_PANEL_BOND", sd.MS_PANEL_BOND, MS_PANEL_BOND_LOFT, "on the land available and this aperture"),
    ("fischer26ele_sd.py", "X_KEEL_BULKHEAD", sd.X_KEEL_BULKHEAD, X_KEEL_BULKHEAD_LOFT, "m: the bulkhead moves aft to open the well"),
    ("fischer26ele_sd.py", "TRAY_ARM", sd.TRAY_ARM, TRAY_ARM_LOFT, "m: cantilever as packed"),
    ("fischer26ele_sd.py", "M_TRAY_ROOT_DOWN", sd.M_TRAY_ROOT_DOWN, M_TRAY_ROOT_DOWN_LOFT, "Nm at the bulkhead, down crash"),
]


def findings_report():
    _hdr("9. PARENT-API FINDING — where the 26E's function binds what the derivative changes")
    for i, (f, fn, binds, did) in enumerate(PARENT_API_FINDINGS, 1):
        say(f"{i}. {f}: {fn} — binds: {binds}.", indent=2)
        say(f"What this file did: {did}.", indent=6)
    _hdr("10. UPSTREAM FINDING — numbers layers 1-2 publish that the loft contradicts")
    print(f"  {'file':<20}{'symbol':<22}{'layers 1-2':>13}{'this file':>13}")
    for f, sym, a, b, why in UPSTREAM_FINDINGS:
        print(f"  {f[:19]:<20}{sym:<22}{a:>13.4f}{b:>13.4f}")
        say(f"corrected as: {why}", indent=6)
    say("Layer 1 and layer 2 are frozen: nothing above is edited; `mass` and the layer-2 owners take the corrected figures "
        "from the exported symbols named in the module's header.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        assert cond, "selfcheck FAILED: " + msg
        n += 1
    near = lambda a, b, t=1e-9: abs(a - b) <= t * max(1.0, abs(b))        # noqa: E731
    # 1. the derivative identities: the 26E's own inputs reproduce the 26E's figures
    boxes26, missing26 = pack_pod_le(POD, loft26e.X_PACK_LOFT, [loft26e.turret_box(POD)])
    ok(not missing26 and len(boxes26) == len(loft26e.BOXES), "with the 26E's turret slab the packer places the 26E's items")
    for b, b0 in zip(boxes26, loft26e.BOXES):
        ok(b.name == b0.name and all(near(getattr(b, a), getattr(b0, a)) for a in ("x0", "x1", "z0", "z1", "hw")),
           f"packer reproduces the 26E's box '{b0.name}'")
    lay26 = layout_le(POD, boxes26, None, None)
    for key in ("pack", "esc", "canopy", "bag", "avionics", "pod_c", "z_belly"):
        a, b = lay26[key], loft26e.LAYOUT[key]
        a, b = (a if isinstance(a, tuple) else (a,)), (b if isinstance(b, tuple) else (b,))
        ok(all(near(u, v) for u, v in zip(a, b)), f"layout station '{key}' reproduces loft26e.LAYOUT")
    ok(near(lay26["dome"][0], loft26e.LAYOUT["dome"][0]) and near(lay26["dome"][1], loft26e.LAYOUT["dome"][1]),
       "dome station reproduces loft26e.LAYOUT")
    for name, kw in pd.FITS:
        ref = pd.statement(pd.mass_items(dP=pd.DP_NOSE, m_ballast=pd.M_BALLAST, **kw))
        got = pd.statement(rows_le(ARMS_L1, pd.DP_NOSE, pd.M_BALLAST, **kw))
        ok(all(near(u, v) for u, v in zip(ref, got)), f"layer 1's arms through rows_le reproduce pd.statement ({name})")
    ok(near(CG_L1_ARMS["x"], pd.X_CG) and near(CG_L1_ARMS["aft"], pd.CG_AFT) and near(CG_L1_ARMS["sm_aft"], pd.SM_AFT),
       "as-packed CG with layer 1's arms reproduces pd.X_CG, CG_AFT, SM_AFT")
    ok(near(pod_wetted((loft26e.MESH["turret"], loft26e.MESH["starlink_fairing"], loft26e.MESH["dome"])) + FILLET_HALF,
            loft26e.SWET["pod"]), "pod wetted area with the 26E's hidden bodies reproduces loft26e.SWET['pod']")
    gh = dict(loft26e.ground_heights(H_BAG_CONTACT, THETA_HANG, X_BAG_LE, Z_BELLY_LOFT))
    ok(all(near(h, gh[nm]) for nm, h in GROUND_CONTACT_LE if nm in gh), "ground heights of the shared items reproduce the 26E's")
    V, rho, mu = V_STATION, STATION_RHO, STATION_MU
    with loft26e.Patched(pd26e, D_POD_EQ=loft26e.D_POD_EQ_MAX_LOFT, L_POD=loft26e.L_POD_LOFT, BOOM_L_FRAC=loft26e.BOOM_L_FRAC_LOFT):
        hb = loft26e.handbook_wetted()
        ref = pd26e.drag_polar(V, rho, mu, gimbal=False, masts=True, starlink=False)[0]
    ok(near(loft26e.drag_polar_loft(V, rho, mu, gimbal=False, masts=True, starlink=False, swet=hb)[0], ref, 1e-12),
       "drag_polar_loft at the handbook areas reproduces pd26e.drag_polar (limiting case)")
    # 2. the aircraft is the one layer 1 closed
    ok(MTOW == pd.MTOW and near(sum(r[1] for r in ROWS_PACKED), pd.MTOW), "MTOW == pd.MTOW and the moved rows keep every mass")
    ok(DP_LOFT == pd.DP_NOSE and near(ADOPTED["E_usable"], pd.E_USABLE_WH) and near(ADOPTED["mission"]["t"], pd.T_ONSTATION),
       "adopted strings, energy and on-station time are layer 1's")
    ok(near(MTOW_DM, MTOW_IF_ADOPTED) and near(DM_TOTAL, sum(d[3] - d[2] for d in MASS_DELTAS)), "mass deltas add up")
    # 3. geometry
    ok(MESHES_CLOSED and EULER_TOTAL_LE == 2 * N_COMPONENTS_LE, "every mesh closed, Euler characteristic 2 each")
    ok(abs(WING_AREA_MESH - pd26e.S_REF) / pd26e.S_REF < loft26e.WING_VOL_TOL, "the loft's wing area equals pd26e.S_REF")
    ok(abs(PANEL_MESH.volume() - A_APERTURE_PLAN * loft26e.POD_WALL_T) / (A_APERTURE_PLAN * loft26e.POD_WALL_T) < 0.02,
       "panel mesh volume = aperture area x wall")
    ok(A_PANEL_SURF >= A_APERTURE_PLAN - 1e-12 and PANEL_RELIEF_MAX >= 0.0, "a patch of the OML is not smaller than its projection")
    ok(min(FLANGE_AVAIL) == FLANGE_MIN and FLANGE_MIN >= 0.0 and len(FLANGE_AVAIL) == N_THETA, "bond land search")
    ok(near(K_ADM * V_STATION / NU_STATION, K_ADM_RE), "k_adm: k U / nu = 100")
    ok(near(M_PANEL_LOFT, M_PANEL_SKIN + M_PANEL_FRAME + M_PANEL_FLANGE + M_PANEL_FASTENERS) and M_PANEL_LOFT > 0, "panel mass sums")
    # 4. the packing
    ok(all(POD.box_fits(b.x0, b.x1, b.hw, b.z0, b.z1) for b in BOXES_LE[:2] + [loft26e.box_named(BOXES_LE, "battery pack")]),
       "well boxes and the pack sit inside the inner mould line")
    hard = [b for b in BOXES_LE if not b.name.startswith("recovery canopy")]       # the canopy is a soft fill around the rest
    ok(not any(a.overlaps(b) for i, a in enumerate(hard) for b in hard[i + 1:]), "no two hard boxes overlap (with clearance)")
    ok(MODULE.x1 <= X_KEEL_BULKHEAD_LOFT + 1e-9 and TRAY.x1 <= X_KEEL_BULKHEAD_LOFT + 1e-9, "the well ends at the keel bulkhead")
    arr = NOSE_MODULE_ARRANGEMENT
    ok(arr[1] * arr[2] * arr[3] == N_CELL_STRING * DP_LOFT + arr[4] and arr[4] >= 0, "the module's slots hold its cells")
    ok(all(best_pair(N_CELL_STRING * p, X_WELL_AFT) is not None for p in range(1, P_MAX_TRAY + 1)), "capacity is monotone below the maximum")
    ok(best_pair(N_CELL_STRING * (P_MAX_TRAY + 1), X_WELL_AFT) is None, "one string more than the maximum has no position")
    ok(P_MAX_NOTRAY >= P_MAX_TRAY and P_MAX_TRAY_FREE >= P_MAX_TRAY, "freeing the tray never reduces capacity")
    ok(OPTIONS["as_drawn"]["fits"] == (P_MAX_TRAY >= pd.DP_NOSE), "the as-drawn verdict matches the capacity")
    if OPTIONS["shift"] is not None and SHIFT_LOFT > 0:
        ok(not evaluate("", pd.DP_NOSE, SHIFT_LOFT - STEP)["fits"], "the shift is the smallest on the grid")
    ok(N_NOT_FITTED_PACKED == 0 and ADOPTED["fits"], "the adopted packing places every item")
    ok(all(not partition_fit(p, X_WELL_AFT, a) and not partition_fit(p, X_WELL_AFT, b) for p, a, b in PARTITIONS_TESTED)
       if not OPTIONS["as_drawn"]["fits"] else True, "split modules do not rescue the unmoved well (first-fit)")
    ok(near(CG_PACKED["sm_aft"], pd.X_NP - CG_PACKED["aft"]) and near(CG_PACKED["sm_fwd"], pd.X_NP - CG_PACKED["fwd"]),
       "static margins are X_NP minus the CG extremes")
    ok(cg_study(LAYOUT_LE, DP_LOFT, 1.0)["x"] < X_CG_PACKED, "lead at the nose moves the CG forward")
    # 5. the ground line
    ok(strike_angle([(0.5, Z_BELLY_LOFT, 0.0)], "centre") == 0.0, "an item on the belly line strikes at zero roll")
    dz, dy = Z_MAST_POD_CENTRE - Z_BELLY_LOFT, pd26e.Y_MAST_GIMBAL
    closed = math.degrees(math.acos(R_MAST_POD / math.hypot(dz, dy)) - math.atan2(dy, dz))
    ok(abs(closed - ROLL_STRIKE_POD_LOFT) < 1e-6, "bisection reproduces the closed-form sphere strike angle")
    ok(ROLL_STRIKE_POD_CHINE >= ROLL_STRIKE_POD_LOFT and ROLL_STRIKE_TIP_CHINE >= ROLL_STRIKE_TIP_LOFT, "the chine pivot never strikes earlier")
    ok(strike_angle([(dy, Z_MAST_POD_CENTRE + 0.1, R_MAST_POD)], "centre") > ROLL_STRIKE_POD_LOFT, "a higher item strikes later")
    ok(Z_LOWEST_LOFT > Z_LOWEST_26E_BALL and ROLL_STRIKE_POD_LOFT < ROLL_STRIKE_POD_26E_BALL, "the ball's removal lowers the roll margin")
    ok(POD_STRIKES_FIRST == (ROLL_STRIKE_POD_LOFT < ROLL_STRIKE_TIP_LOFT), "strike verdict matches")
    # 6. the drag
    ok(near(DCD0_VS_L1, CD0_LE_MESH - CD0_L1_POLAR), "dCD0 is the difference of the two polars")
    ok(abs(DCD0_VS_L1) / CD0_L1_POLAR < 0.05, "the mesh polar is within 5% of the handbook (same configuration)")
    big = dict(SWET_LE, pod=1.1 * SWET_LE["pod"])
    ok(loft26e.drag_polar_loft(V, rho, mu, gimbal=False, masts=True, starlink=False, swet=big)[0] > CD0_LE_MESH,
       "more wetted area, more CD0")
    ok(CD0_26E_AT_STATION > CD0_LE_MESH, "taking the turret and the Starlink fairing off lowers CD0")
    # 7. bookkeeping
    ok(all(math.isfinite(a) and math.isfinite(b) for _q, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(near(DELTA_ROWS[0][1], loft26e.SWET_TOTAL) and near(DELTA_ROWS[2][1], loft26e.CD0_LOFT), "the 26E column is read live")
    ok(all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "every requirement carries a number")
    ok(all(math.isfinite(a) and math.isfinite(b) for _f, _s, a, b, _w in UPSTREAM_FINDINGS), "findings finite")
    ok(len(ASSUMPTIONS) >= 8 and len(PARENT_API_FINDINGS) >= 4, "assumptions and parent-API findings listed")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"the SDR tray is {TRAY_DIMS[0] * 1000:.0f} x {TRAY_DIMS[1] * 1000:.0f} x {TRAY_DIMS[2] * 1000:.0f} mm and stands upright",
     "layer 1's item note for the core's enclosure; `pay`/`install` replace it with the drawing"),
    ("the forward module is ONE box (layer 1's one row); split modules were tried first-fit only",
     "a lower bound; a split with a shared enclosure would need `install`'s cell-block layout"),
    ("the module's cell slots, slot height and wrap are the main module's (pitch, height, insulation + enclosure)",
     "the same build at a smaller P; `lam`/`install` own the enclosure"),
    ("the keel bulkhead and the main pack move together on the packer's grid; the airbag, avionics and canopy re-pack around the pack",
     "the 26E's packer decides; `install` owns whether the keel can move"),
    (f"the closure panel's mass: the pod's shell {loft26e.POD_SHELL_KG_M2:.2f} kg/m2 and ring-frame {loft26e.FRAME_KG_M:.2f} kg/m figures "
     f"(ASSUMED in the 26E loft), {sd.PANEL_FASTENERS} fasteners at {M_FASTENER_KG * 1000:.0f} g",
     "layer 1's 0.1 m2 sandwich figure was a class estimate; `lam` lays the real panel"),
    ("the panel is flat and flush because the belly is flat there (a property of the 26E's OML, not a choice)",
     "if the pod is re-lofted (D5 says it is not) the panel becomes a patch and its relief is printed"),
    ("k_adm = 100 nu / U at layer 1's cruise point on the station", "Schlichting's criterion for a turbulent wall; the test on the first article is the answer"),
    ("the crush block stays at the turret station (layer 1's recovery row keeps its share)", "`rec` decides whether it stays now the ball is gone"),
    ("the mast-gimbal pod is a sphere at layer 1's mass-row z and y; the wing tip is the loft's tip section",
     "loft's stations; the ground is rigid and flat; the pod rolls about the belly line or its chine"),
    ("the airbag's height at first contact is layer 2's stroke and at rest the 26E's residual (rec)", "`rec` re-sizes the bag with no ball to clear"),
    ("wing, booms, tails, masts and pylons keep the 26E's meshes and integrated areas (D5)", "same meshes, same filters"),
    (f"numerical resolutions: panel grid {PATCH_GRID * 1000:.0f} mm, land search step {FLANGE_STEP * 1000:.1f} mm, {N_THETA} angles, packer grid {STEP * 1000:.0f} mm",
     "stated, not tuned"),
]


def main():
    well_report()
    drag_report()
    packing_report()
    stations_report()
    ground_report()
    outputs_report(write_outputs())
    delta_report()
    requirements_report()
    findings_report()
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    _hdr("NOT IN THIS LAYER — the next ones")
    say("`lam` lays the panel, the tray's sled and the bulkhead's shift; `install` re-checks the forward module's cell block and "
        "the keel; `rec` re-sizes the airbag and decides the propeller's parked position; `mass` composes the moved rows. The "
        "SDR core's contents, the masts and everything they radiate are the integrator's (D7); `pay` carries them as mass, a box "
        "and a station.")


if __name__ == "__main__":
    main()
