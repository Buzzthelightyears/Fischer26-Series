#!/usr/bin/env python3
# Fischer26MEDEVAC V5 casevac UGV
# RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
# INVENTOR AND DESIGNER: Jan Fischer.
# All rights in this document, in the vehicle design it describes and in the software of this package belong to
# Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.
"""General-arrangement drawings (side, plan, section A-A), V5 CAD RE-BASELINE (cage standoffs side 600 / roof 500 / ends 400,
7 roof stiffeners, track modules (band width and contact length from the model) with the design-B station per road wheel:
trailing arm + saddle/lug, coil-over lying over the arm to an upper bracket on the beam; sprocket/idler raised per the model,
idler ahead of the sprocket mirror (CAD FINDINGS CLOSED); track-module-to-hull mounts; front module with adapter flats, winch
cradle, low-profile winch, fuel tank, exhaust and the front tow eyes at the rail tips; rear tow frame (2 ties, cross beam,
end caps, horizontal lugs) behind the rear battery bay 650 long; fibre path to the gate fairlead; ventilation intake).
Outputs SVG (mm, 1:1 in user units).

All geometry comes from ../cad/build_cad.py (which reads ../model/*.json), so the drawings and the STEP
files are one model. Vehicle frame: X forward, Y left, Z up, origin on the ground under the capsule centre.
Side view is from the left (+Y), front to the left. Plan is from above, front to the left, left side (+Y) at
the top. Section A-A is at X = 0 looking forward, left side (+Y) on the left of the sheet.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cad"))
import build_cad as G   # noqa: E402  (geometry only; no CAD is built on import)

S, P, LT, MJ = G.S, G.P, G.S["litters"], G.MJ
REV = G.REV
RIGHTS = "Rights owner: Fischer Ventures EOOD (Bulgaria). Inventor and designer: Jan Fischer. Proprietary, all rights reserved."
DISCH_D, DISCH_L = 66, 220                      # obscurant discharger tube (doc 13), 4 off on cage roof frame
DISCH_INSET_X, DISCH_INSET_Y = 250, 300

STYLE = """
<style>
  .hull{fill:#8a8f94;stroke:#111;stroke-width:4}
  .cap{fill:#5b6a73;stroke:#111;stroke-width:5}
  .capcut{fill:#5b6a73;stroke:#111;stroke-width:3}
  .inner{fill:none;stroke:#111;stroke-width:2;stroke-dasharray:14 8}
  .cage{fill:none;stroke:#111;stroke-width:3}
  .cageo{fill:#e74c3c;stroke:#111;stroke-width:2}
  .track{fill:#333;stroke:#111;stroke-width:3}
  .batt{fill:#c9a227;stroke:#111;stroke-width:3}
  .bay{fill:#c9a227;stroke:#111;stroke-width:4}
  .armour{fill:#5b6a73;stroke:#111;stroke-width:2}
  .fire{fill:#f3e3b5;stroke:#111;stroke-width:2}
  .cool{fill:#2a9d8f;stroke:#111;stroke-width:3}
  .hidden{fill:none;stroke:#111;stroke-width:3;stroke-dasharray:18 10}
  .gen{fill:#b35b2a;stroke:#111;stroke-width:3;fill-opacity:0.85}
  .stf{fill:#d08c2f;stroke:#111;stroke-width:2}
  .stfh{fill:none;stroke:#d08c2f;stroke-width:4;stroke-dasharray:16 8}
  .litter{fill:#dfe6e9;stroke:#111;stroke-width:2}
  .dim{stroke:#000;stroke-width:2;fill:none}
  .txt{font:48px sans-serif;fill:#000}
  .lbl{font:40px sans-serif;fill:#000}
  .sml{font:32px sans-serif;fill:#000}
  .ttl{font:bold 56px sans-serif;fill:#000}
  .ground{stroke:#000;stroke-width:3}
  .disch{fill:#444;stroke:#111;stroke-width:3}
  .mast{fill:#c8ccd0;stroke:#111;stroke-width:3}
  .maststow{fill:none;stroke:#111;stroke-width:4;stroke-dasharray:24 12}
  .mplate{fill:#2c3e50;stroke:#111;stroke-width:2}
  .gimbal{fill:#7f8c8d;stroke:#111;stroke-width:4}
  .spool{fill:#2980b9;stroke:#111;stroke-width:3}
  .spr{fill:#c0392b;stroke:#111;stroke-width:2}
  .sprh{fill:none;stroke:#c0392b;stroke-width:4;stroke-dasharray:14 8}
  .tank{fill:#d4ac0d;stroke:#111;stroke-width:3}
  .tankh{fill:none;stroke:#b7950b;stroke-width:4;stroke-dasharray:14 8}
  .exh{fill:#922b21;stroke:#111;stroke-width:3}
  .fib{fill:none;stroke:#2980b9;stroke-width:8}
  .tow{fill:#e74c3c;stroke:#111;stroke-width:3}
  .cradle{fill:#34495e;stroke:#111;stroke-width:2}
  .tb{fill:#fff;stroke:#000;stroke-width:4}
  .beam{fill:#4d5560;stroke:#111;stroke-width:3;fill-opacity:0.8}
  .beamh{fill:none;stroke:#4d5560;stroke-width:4;stroke-dasharray:16 8}
  .arm{fill:#943126;stroke:#111;stroke-width:3}
  .armh{fill:none;stroke:#943126;stroke-width:4;stroke-dasharray:14 8}
  .coil{fill:#f1c40f;stroke:#111;stroke-width:3;fill-opacity:0.85}
  .coilh{fill:none;stroke:#b7950b;stroke-width:4;stroke-dasharray:14 8}
  .piv{fill:#5d6d7e;stroke:#111;stroke-width:2}
  .whl{fill:#777;stroke:#111;stroke-width:3;fill-opacity:0.55}
  .hp{fill:#3373b3;stroke:#111;stroke-width:2}
  .hph{fill:none;stroke:#3373b3;stroke-width:5;stroke-dasharray:16 8}
</style>"""


def R(x0, y0, x1, y1, cls, extra=""):
    """rectangle from two drawing-space corners"""
    x, y = min(x0, x1), min(y0, y1)
    return f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{abs(x1-x0):.1f}" height="{abs(y1-y0):.1f}" {extra}/>'


def dim_h(x1, x2, y, text, off=60):
    return (f'<g class="dim"><line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>'
            f'<line x1="{x1}" y1="{y-30}" x2="{x1}" y2="{y+30}"/><line x1="{x2}" y1="{y-30}" x2="{x2}" y2="{y+30}"/></g>'
            f'<text class="txt" x="{(x1+x2)/2}" y="{y-off+40}" text-anchor="middle">{text}</text>')


def dim_v(x, y1, y2, text, anchor="start", dx=40):
    tx = x + dx if anchor == "start" else x - dx
    return (f'<g class="dim"><line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}"/>'
            f'<line x1="{x-30}" y1="{y1}" x2="{x+30}" y2="{y1}"/><line x1="{x-30}" y1="{y2}" x2="{x+30}" y2="{y2}"/></g>'
            f'<text class="txt" x="{tx}" y="{(y1+y2)/2+16}" text-anchor="{anchor}">{text}</text>')


def title_block(W, H, view):
    w, h = 2900, 300
    x0, y0 = W - w - 40, H - h - 40
    return (f'<rect class="tb" x="{x0}" y="{y0}" width="{w}" height="{h}"/>'
            f'<line x1="{x0}" y1="{y0+110}" x2="{x0+w}" y2="{y0+110}" stroke="#000" stroke-width="3"/>'
            f'<text class="ttl" x="{x0+40}" y="{y0+78}">Fischer26MEDEVAC {REV} - {view}</text>'
            f'<text class="sml" x="{x0+40}" y="{y0+160}">{RIGHTS}</text>'
            f'<text class="sml" x="{x0+40}" y="{y0+205}">Dimensions mm. Geometry from cad/build_cad.py (model/spec.json, structural.json, electrical.json, mast.json).</text>'
            f'<text class="sml" x="{x0+40}" y="{y0+250}">Frame: X forward, Y left, Z up, origin on the ground under the capsule centre. Not a manufacturing drawing.</text>')


def header(W, H, view):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W/4}" height="{H/4}">', STYLE,
            f'<rect width="{W}" height="{H}" fill="#fff"/>',
            f'<text class="ttl" x="60" y="90">Fischer26MEDEVAC {REV} - {view} (mm)</text>',
            f'<text class="lbl" x="60" y="150">{RIGHTS}</text>']


def track_outline(r=None, pos="ride"):
    """convex hull of sprocket, end road wheels and idler (radius r, default the 220 envelope) in vehicle (X, Z)"""
    r = G.WHEEL_R if r is None else r
    cs = G.track_centres(pos)
    pts = [(cx + r * math.cos(a * math.pi / 90), cz + r * math.sin(a * math.pi / 90)) for cx, cz in cs for a in range(180)]
    pts = sorted(set((round(x, 2), round(z, 2)) for x, z in pts))

    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    lo, up = half(pts), half(pts[::-1])
    return lo[:-1] + up[:-1]



def poly(pts, cls, X, Z, extra=""):
    return f'<polygon class="{cls}" points="{" ".join("%.1f,%.1f" % (X(x), Z(z)) for x, z in pts)}" {extra}/>'


def bar_pts(p0, p1, half):
    """rectangle of half-width `half` around the segment p0 -> p1 (X, Z)"""
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz)
    nx, nz = -dz / L * half, dx / L * half
    return [(p0[0] + nx, p0[1] + nz), (p1[0] + nx, p1[1] + nz), (p1[0] - nx, p1[1] - nz), (p0[0] - nx, p0[1] - nz)]


def side_suspension(X, Z, ground):
    """track-module internals seen from the left (RE-BASELINE design B): frame beam + extension plates + axle boss rings,
    per station the pivot clevis plate and web, upper bracket (RHS post, SHS outrigger, clevis plates), trailing arm with
    saddle and lug, coil-over (spring between the seats, eyes), road wheel (translucent) and spindle; sprocket with the
    hub-motor envelope (rear, ASSUMED), idler with the tensioner placeholder (front); station 1 at the bump stop and at
    full rebound (dashed)"""
    s = []
    bx0, bx1 = G.BEAM_X
    s.append(R(X(bx0), Z(G.BEAM_Z[0]), X(bx1), Z(G.BEAM_Z[1]), "beam"))
    for sx in (1, -1):
        s.append(poly(G.ext_outline(sx), "beam", X, Z, 'fill-opacity="0.55"'))
        c = (G.X_IDLER if sx > 0 else -G.X_SPROCK, G.Z_AXLE)
        s.append(f'<circle cx="{X(c[0])}" cy="{Z(c[1])}" r="{G.BOSS_R_OUT}" fill="#4d5560" stroke="#111" stroke-width="3"/>')
    for st in G.STATIONS:
        g = G.pose(st, G.Z_RIDE)
        P_, U, O, M, W = g["P"], g["U"], g["O"], g["M"], g["W"]
        at = g["at"]
        # upper bracket: post on the beam top, outrigger, clevis plates (stadium U -> O)
        bx, ao = G.UBP["bx_mm"], G.UBO["a_mm"]
        s.append(R(X(O[0] - bx / 2), Z(G.BEAM_Z[1]), X(O[0] + bx / 2), Z(O[1] + ao / 2), "piv", 'fill-opacity="0.7"'))
        s.append(R(X(O[0] - ao / 2), Z(O[1] - ao / 2), X(O[0] + ao / 2), Z(O[1] + ao / 2), "piv"))
        s.append(poly(G.stadium_pts(U, O, G.UBC_R_END, G.UBC["b_mm"] / 2), "piv", X, Z))
        # pivot: clevis plate and its web ahead of the pivot
        s.append(R(X(P_[0] - G.CLEVIS_X / 2), Z(P_[1] - G.CLEVIS_Z / 2), X(P_[0] + G.CLEVIS_X / 2), Z(P_[1] + G.CLEVIS_Z / 2), "piv", 'fill-opacity="0.6"'))
        s.append(R(X(P_[0] + G.CLEVIS_X / 2), Z(P_[1] - G.CLEVIS_Z / 2), X(P_[0] + G.CLEVIS_X / 2 + G.CLEVIS_WEB_T), Z(max(P_[1] + G.CLEVIS_Z / 2, G.BEAM_Z[1])), "piv"))
        # arm: fitting, tube, saddle, lug
        s.append(poly(G.hull2d(G.disc_pts(P_, G.BOSS_OD / 2) + [at(G.ARM_D0, G.FIT_H / 2), at(G.ARM_D0, -G.FIT_H / 2)]), "arm", X, Z, 'fill-opacity="0.7"'))
        s.append(poly(bar_pts(at(G.ARM_D0, 0), at(G.ARM_END, 0), G.ARM_OD / 2), "arm", X, Z))
        s0, s1 = G.LUG_A - G.SAD_L / 2, G.LUG_A + G.SAD_L / 2
        s.append(poly([at(s0, G.ARM_OD / 2), at(s1, G.ARM_OD / 2), at(s1, G.ARM_OD / 2 + G.SAD_T), at(s0, G.ARM_OD / 2 + G.SAD_T)], "piv", X, Z))
        _wb = G.LUG_B + (2 * G.EYE_R - G.LUG_B) * (G.ARM_OD / 2 + G.SAD_T - G.LUG_N0) / (G.LUG_E - G.LUG_N0)
        s.append(poly([at(G.LUG_A - _wb / 2, G.ARM_OD / 2 + G.SAD_T), at(G.LUG_A + _wb / 2, G.ARM_OD / 2 + G.SAD_T),
                       at(G.LUG_A + G.EYE_R, G.LUG_E), at(G.LUG_A - G.EYE_R, G.LUG_E)], "arm", X, Z))
        s.append(f'<circle class="arm" cx="{X(M[0])}" cy="{Z(M[1])}" r="{G.EYE_R}"/>')
        s.append(f'<circle class="piv" cx="{X(P_[0])}" cy="{Z(P_[1])}" r="{G.BOSS_OD/2}"/>')
        s.append(f'<circle cx="{X(P_[0])}" cy="{Z(P_[1])}" r="{G.PIN_D/2}" fill="#fff" stroke="#111" stroke-width="2"/>')
        # coil-over: spring between the seat faces (35 from each eye), coils, eyes
        w = g["w"]
        sb = (M[0] + w[0] * G.SEAT_ALLOW, M[1] + w[1] * G.SEAT_ALLOW)
        se = (U[0] - w[0] * G.SEAT_ALLOW, U[1] - w[1] * G.SEAT_ALLOW)
        s.append(poly(bar_pts(sb, se, G.SPR_OD / 2), "coil", X, Z))
        for k in range(int(G.SPR_NT * 2)):
            t = (k + 0.5) / (G.SPR_NT * 2)
            c = (sb[0] + (se[0] - sb[0]) * t, sb[1] + (se[1] - sb[1]) * t)
            q = bar_pts(c, (c[0] + w[0], c[1] + w[1]), G.SPR_OD / 2)
            s.append(f'<line x1="{X(q[0][0])}" y1="{Z(q[0][1])}" x2="{X(q[3][0])}" y2="{Z(q[3][1])}" stroke="#7d6608" stroke-width="2"/>')
        for e in (M, U):
            s.append(f'<circle cx="{X(e[0])}" cy="{Z(e[1])}" r="{G.EYE_R}" fill="#222" stroke="#111" stroke-width="2"/>')
        s.append(f'<circle class="whl" cx="{X(W[0])}" cy="{Z(W[1])}" r="{G.WHEEL_R_BARE}"/>')
        s.append(f'<circle cx="{X(W[0])}" cy="{Z(W[1])}" r="{G.SPINDLE_D/2}" fill="#943126" stroke="#111" stroke-width="2"/>')
    for k_, xm in enumerate(G.MM_X):           # module mounts (riser on the beam, box to the hull V plate): side view
        rb = G.MMG["riser_mm"][0]
        s.append(R(X(xm - rb / 2), Z(G.mm(G.MMG["riser_z_m"][0])), X(xm + rb / 2), Z(G.mm(G.MMG["riser_z_m"][1])), "beam"))
        s.append(R(X(xm - G.MMG["box_bx_mm"] / 2), Z(G.mm(G.MMG["box_z_m"][0])), X(xm + G.MMG["box_bx_mm"] / 2), Z(G.mm(G.MMG["box_z_m"][1])), "beam"))
    s.append(f'<text class="sml" x="{X(G.MM_X[1])}" y="{Z(G.mm(G.MMG["box_z_m"][1]))-20}" text-anchor="middle">module mount (4 per module)</text>')
    for xc in (-G.X_SPROCK, G.X_IDLER):
        s.append(f'<circle class="whl" cx="{X(xc)}" cy="{Z(G.Z_AXLE)}" r="{G.WHEEL_R_BARE}" style="fill:#999"/>')
        s.append(f'<circle cx="{X(xc)}" cy="{Z(G.Z_AXLE)}" r="12" fill="#111"/>')
    s.append(f'<circle cx="{X(-G.X_SPROCK)}" cy="{Z(G.Z_AXLE)}" r="{G.MOTOR_D/2}" fill="none" stroke="#111" stroke-width="3" stroke-dasharray="12 8"/>')
    s.append(R(X(G.X_IDLER + G.TENS_DX[0]), Z(G.TENS_Z - G.TENS_D / 2), X(G.X_IDLER + G.TENS_DX[1]), Z(G.TENS_Z + G.TENS_D / 2), "hidden"))
    for pos, col in (("bump", "#c0392b"), ("rebound", "#2471a3")):
        g = G.suspension_station_geom(G.STATIONS[0], pos)
        (px, pz), (wx, wz) = g["P"], g["W"]
        s.append(f'<circle cx="{X(wx)}" cy="{Z(wz)}" r="{G.WHEEL_R_BARE}" fill="none" stroke="{col}" stroke-width="4" stroke-dasharray="16 10"/>')
        s.append(f'<line x1="{X(px)}" y1="{Z(pz)}" x2="{X(wx)}" y2="{Z(wz)}" stroke="{col}" stroke-width="5" stroke-dasharray="16 10"/>')
    g1 = G.pose(G.STATIONS[0], G.Z_RIDE)
    gb = G.pose(G.STATIONS[0], G.Z_STOP)
    gr = G.pose(G.STATIONS[0], G.Z_FREE)
    s.append(f'<text class="lbl" x="60" y="{ground+950}">track modules (both sides identical): contact {G.TRK_L:.0f} x {G.TRK_W:.0f}, wheel pitch {G.TRK_L/4:.1f}, sprocket (rear, on the hub motor) X -{G.X_SPROCK:.0f} / idler (front) X {G.X_IDLER:.0f}, Z {G.Z_AXLE:.0f} (raise {G.SPROCKET_RAISE:.0f}), top run inner Z {G.Z_TOP_RUN_IN:.0f} / outer {G.Z_TOP_RUN_OUT:.0f}</text>')
    s.append(f'<text class="sml" x="60" y="{ground+1000}">per station: trailing arm CHS {G.ARM_OD:g}x{G.ARM_T:g} S355, {G.ARM_L:.0f} pivot to wheel; pivot pin {G.PIN_D:.0f}, boss {G.BOSS_OD:.0f}x{G.BOSS_L:.0f}, clevis plate {G.CLEVIS_X:.0f}x{G.CLEVIS_Z:.0f}x{G.CLEVIS_T:.0f}; frame beam RHS {G.BEAM_W:g}x{G.BEAM_H:g}x{G.BEAM_T:g} (Z {G.BEAM_Z[0]:.0f}..{G.BEAM_Z[1]:.0f}) with extension plates to the axle bosses;</text>')
    s.append(f'<text class="sml" x="60" y="{ground+1045}">lug 2 x {G.LUG_T:g} on a saddle {G.SAD_T:g}x{G.SAD_L:g}; upper bracket: RHS {G.UBP["bx_mm"]:g}x{G.UBP["by_mm"]:g} post, SHS {G.UBO["a_mm"]:g} outrigger, 2 clevis plates; SKF {G.BRG["name"]} in both eyes; spring {G.SPR_d:g} x {G.SPR_D:g} (OD {G.SPR_OD:.1f}), L0 {G.SPR_L0:g}, {g1["spring_len"]:.1f} at ride;</text>')
    s.append(f'<text class="sml" x="60" y="{ground+1090}">eye to eye {gr["co_len"]:.1f} rebound / {g1["co_len"]:.1f} ride / {gb["co_len"]:.1f} bump stop (internal MCU bumper). Station 1 at the bump stop (red dashed) and full rebound (blue dashed). Hub motor (dashed circle) and tensioner (dashed) are ASSUMED envelopes.</text>')
    return "\n".join(s)

# ---------------------------------------------------------------------------
def angle_line(x0, z0, deg, length):
    """end point of a line from (x0, z0) going aft-down at deg below horizontal (vehicle coords)"""
    return x0 - length * math.cos(math.radians(deg)), z0 - length * math.sin(math.radians(deg))


def side_view():
    W = G.OAL + 4300
    ground = G.SENSOR_H + G.GIMBAL_D / 2 + 450
    H = ground + 1450
    ox = 1900
    X = lambda x: ox + G.X_FRONT_END - x       # front to the left
    Z = lambda z: ground - z
    s = header(W, H, "side elevation from the left")
    s.append(f'<line class="ground" x1="0" y1="{ground}" x2="{W}" y2="{ground}"/>')
    # track band as a ring (outer envelope r 220, inner r 180), suspension inside the loop, wheels in front (left)
    ring = ("M" + " L".join("%.1f,%.1f" % (X(x), Z(z)) for x, z in track_outline()) + " Z M"
            + " L".join("%.1f,%.1f" % (X(x), Z(z)) for x, z in track_outline(G.WHEEL_R_BARE)) + " Z")
    track_ring = f'<path class="track" fill-rule="evenodd" d="{ring}"/>'

    # floor pan and under-floor battery bays
    s.append(R(X(G.PAN_L / 2), Z(G.Z_PAN_BOT), X(-G.PAN_L / 2), Z(G.Z_PAN_TOP), "hull"))
    for a, b in G.BAY_SEGS:
        s.append(R(X(b), Z(G.UFB["z_bot"]), X(a), Z(G.UFB["z_top"]), "batt", 'opacity="0.85"'))
    s.append(f'<text class="sml" x="{X(G.UFB["len"]/2)+30}" y="{Z(G.UFB["z_bot"])-30}">under-floor bays (2 x {G.BAY_W:.0f} x {G.BAY_H:.0f}, full length {G.UFB["len"]:.0f}, {G.UFB_VOL_L:.1f} L)</text>')
    # shear pads (hidden behind the pan side, dashed)
    for sx in (-1, 1):
        x = sx * G.PAD_X
        s.append(R(X(x - G.PAD[0] / 2), Z(G.Z_SHELL_BOT - G.PAD[2]), X(x + G.PAD[0] / 2), Z(G.Z_SHELL_BOT), "hidden"))
    # capsule steel shell, cell, litters
    s.append(R(X(G.SLO / 2), Z(G.Z_SHELL_BOT), X(-G.SLO / 2), Z(G.Z_SHELL_TOP), "cap"))
    s.append(R(X(G.CAP_LI / 2), Z(G.Z_CELL_FLOOR), X(-G.CAP_LI / 2), Z(G.Z_ROOF_BOT - G.T_LINER), "inner"))
    lx0, lx1 = LT["litter_len_mm"] / 2, -LT["litter_len_mm"] / 2
    for bed in (LT["lower_bed_mm"], LT["upper_bed_mm"]):
        s.append(R(X(lx0), Z(G.Z_CELL_FLOOR + bed), X(lx1), Z(G.Z_CELL_FLOOR + bed - LT["depth_mm"]), "litter"))
    # stiffeners: left wall angle (L) flanges at the hatch sill (down) and head (up) and 2 hatch-frame vertical angles
    # (flanges turned away from the opening); right-wall T hidden; roof T's and front end-wall T in profile
    fz = G_STF["flg_z"]
    for tag in ("L_SILL", "L_HEAD"):
        s.append(R(X(G.SLO / 2), Z(fz[tag][0]), X(-G.SLO / 2), Z(fz[tag][1]), "stf"))
    zv0, zv1 = G_STF["vert_z"]
    for tag, (fx0, fx1) in G_STF["vert_flg_x"].items():
        s.append(R(X(fx0), Z(zv0), X(fx1), Z(zv1), "stf"))
    s.append(R(X(G.HATCH_X1), Z(G.HATCH_Z0), X(G.HATCH_X0), Z(G.HATCH_Z1), "hidden", 'style="stroke:#fff"'))
    hc = G_STF["hatch_clear"]
    s.append(f'<text class="sml" x="{X(G.HATCH_X1)+30}" y="{Z(G.HATCH_ZC)}" fill="#fff">side hatch, clear {hc[0]:.0f} x {hc[1]:.0f}</text>')
    fw = G.SIDE_FLG[0]
    zr = G_STF["z"]["R"]
    s.append(R(X(G.SLO / 2), Z(zr - fw / 2), X(-G.SLO / 2), Z(zr + fw / 2), "stfh"))
    for x in G_STF["roof_x"]:
        rh, rt = G.ROOF_WEB
        rfw, rft = G.ROOF_FLG
        s.append(R(X(x - rt / 2), Z(G.Z_SHELL_TOP), X(x + rt / 2), Z(G.Z_SHELL_TOP + rh), "stf"))
        s.append(R(X(x - rfw / 2), Z(G.Z_SHELL_TOP + rh), X(x + rfw / 2), Z(G.Z_SHELL_TOP + rh + rft), "stf"))
    zf = G_STF["z"]["FRONT"]
    eh, et = G.FRONT_WEB
    efw, eft = G.FRONT_FLG
    s.append(R(X(G.X_SHELL_F), Z(zf - et / 2), X(G.X_SHELL_F + eh), Z(zf + et / 2), "stf"))
    s.append(R(X(G.X_SHELL_F + eh), Z(zf - efw / 2), X(G.X_SHELL_F + eh + eft), Z(zf + efw / 2), "stf"))
    lx_s, ly_s = X(450), Z(G.Z_CAGE_TOP) - 1250
    s.append(f'<line x1="{X(-200)}" y1="{Z(fz["L_HEAD"][1])}" x2="{X(-200)}" y2="{ly_s+160}" stroke="#d08c2f" stroke-width="3"/>')
    s.append(f'<text class="lbl" x="{lx_s}" y="{ly_s}">S355 stiffeners (outside the armour)</text>')
    s.append(f'<text class="sml" x="{lx_s}" y="{ly_s+50}">left wall: hatch sill + head ANGLES {G.SIDE_WEB[0]:.0f}x{G.SIDE_WEB[1]:.0f} / {fw:.0f}x{G.SIDE_FLG[1]:.0f}, sill flange down, head flange up;</text>')
    s.append(f'<text class="sml" x="{lx_s}" y="{ly_s+95}">2 vertical angles, flanges outboard of the opening; hatch clear {hc[0]:.0f} x {hc[1]:.0f}</text>')
    s.append(f'<text class="sml" x="{lx_s}" y="{ly_s+140}">right wall: T at mid-height (hidden, dashed); roof {G.ROOF_N} T at {G.ROOF_PITCH:.1f} pitch; front wall T</text>')
    # rear door (top-hinged) shown open (dashed) and the litter slide rails deployed at the sill line
    s.append(f'<circle cx="{X(G.X_DOOR_HINGE)}" cy="{Z(G.Z_DOOR_HINGE)}" r="22" fill="#111"/>')
    s.append(f'<line x1="{X(G.X_DOOR_HINGE)}" y1="{Z(G.Z_DOOR_HINGE)}" x2="{X(G.X_DOOR_HINGE-G.DOOR_LEAF_H)}" y2="{Z(G.Z_DOOR_HINGE)}" stroke="#111" stroke-width="6" stroke-dasharray="20 10"/>')
    s.append(f'<path d="M{X(G.X_DOOR_HINGE)},{Z(G.Z_DOOR_HINGE-G.DOOR_LEAF_H)} A{G.DOOR_LEAF_H},{G.DOOR_LEAF_H} 0 0 1 {X(G.X_DOOR_HINGE-G.DOOR_LEAF_H)},{Z(G.Z_DOOR_HINGE)}" fill="none" stroke="#111" stroke-width="2" stroke-dasharray="8 8"/>')
    s.append(R(X(G.X_DOOR_HINGE), Z(G.Z_SILL_LINE + G.RAIL_SEC), X(G.X_DOOR_HINGE - G.RAIL_EXT), Z(G.Z_SILL_LINE), "hidden", 'style="fill:#dfe6e9"'))
    s.append(f'<text class="sml" x="{X(G.X_DOOR_HINGE-G.RAIL_EXT)+30}" y="{Z(G.Z_SILL_LINE)+10}">litter slide rails deployed {G.RAIL_EXT}</text>')
    s.append(f'<text class="sml" x="{X(G.X_DOOR_HINGE-G.RAIL_EXT)+30}" y="{Z(G.Z_SILL_LINE)+50}">at the sill line Z {G.Z_SILL_LINE:.0f} (gate open)</text>')
    s.append(f'<text class="sml" x="{X(G.X_DOOR_HINGE-G.DOOR_LEAF_H)}" y="{Z(G.Z_DOOR_HINGE)-30}" text-anchor="start">rear door open (top-hinged, dashed)</text>')
    # rear module: fire barrier, battery bay box (Armox rear face + lid)
    rb = G_RR["bay"]
    s.append(R(X(G.X_RBAY_F), Z(G.Z_RBAY_BOT), X(G.X_RBAY_F + G.BAY_T_FIRE), Z(G.Z_RBAY_TOP), "fire"))
    s.append(R(X(G.X_RBAY_R), Z(G.Z_RBAY_BOT), X(G.X_RBAY_F), Z(G.Z_RBAY_TOP), "bay"))
    s.append(R(X(G.X_RBAY_R), Z(G.Z_RBAY_BOT), X(G.X_RBAY_R + G.BAY_T_ARM), Z(G.Z_RBAY_TOP), "armour"))
    s.append(R(X(G.X_RBAY_R), Z(G.Z_RBAY_TOP - G.BAY_T_ARM), X(G.X_RBAY_F), Z(G.Z_RBAY_TOP), "armour"))
    rx = X(G.X_REAR_END) + 80
    s.append(f'<text class="lbl" x="{rx}" y="{Z(G.Z_RBAY_BOT)+150}">rear battery bay {G.BAY_R_L:.0f}x{G.BAY_R_W:.0f}x{G.BAY_R_H:.0f}, Z {G.Z_RBAY_BOT:.0f}..{G.Z_RBAY_TOP:.0f}</text>')
    s.append(f'<text class="sml" x="{rx}" y="{Z(G.Z_RBAY_BOT)+195}">Armox {G.BAY_T_ARM:.0f} rear + lid, S355 {G.BAY_T_MILD:.0f} others, {G.BAY_T_FIRE:.0f} mm fire barrier toward the capsule</text>')
    # fibre spool on the rear of the capsule roof
    s.append(R(X(G.SPOOL_X + G.SPOOL_R), Z(G.SPOOL_Z0), X(G.SPOOL_X - G.SPOOL_R), Z(G.SPOOL_Z0 + G.SPOOL_H), "spool"))
    s.append(f'<line x1="{X(G.SPOOL_X)}" y1="{Z(G.SPOOL_Z0+G.SPOOL_H)}" x2="{X(G.SPOOL_X)+250}" y2="{Z(G.Z_CAGE_TOP)-420}" stroke="#111" stroke-width="2"/>')
    s.append(f'<text class="sml" x="{X(G.SPOOL_X)+260}" y="{Z(G.Z_CAGE_TOP)-430}">fibre bobbin on the rear roof stiffeners, r {G.SPOOL_R:.0f} x {G.SPOOL_H}, X {G.SPOOL_X:.0f}</text>')
    # front module (V5): deck, rails (hull colour), adapter flats, genset, guard members, cradle + winch (dashed,
    # behind the rail), fairlead, exhaust (end-on), cooling kit and fuel tank inside the cage (dashed)
    f = G_FR
    BX = lambda e, cls, extra="": R(X(e[0]), Z(e[4]), X(e[1]), Z(e[5]), cls, extra)
    s.append(BX(f["deck"], "mplate"))
    s.append(BX(f["rails"], "hull"))
    for a in f["adapt"]:
        s.append(BX(a, "mplate"))
    g = f["gen"]
    s.append(BX(g, "gen"))
    for k in ("post_f", "post_a", "top_long", "rail_bot", "rail_mid", "rail_top"):
        s.append(BX(f[k], "armour"))
    for e in f["cr_ch"]:
        s.append(BX(e, "hidden", 'style="stroke:#34495e"'))
    s.append(BX(f["cr_top"], "hidden", 'style="stroke:#34495e"'))
    s.append(BX(f["winch"], "hidden"))
    s.append(BX(f["fairlead"], "disch"))
    s.append(BX(f["cool"], "hidden", 'style="stroke:#2a9d8f"'))
    s.append(BX(f["tank"], "tankh"))
    ex, ey0, ey1, ez = f["exh"]
    s.append(f'<circle class="exh" cx="{X(ex)}" cy="{Z(ez)}" r="{G.EXH_OD/2}"/>')
    nt = f["net_top"]
    s.append(f'<polyline points="{X(G.X_REF_FRONT)},{Z(G.Z_DECK_TOP)} {X(G.X_REF_FRONT)},{Z(G.Z_CAGE_BOT)} {X(G.CAGE_L/2)},{Z(G.Z_CAGE_BOT)} {X(G.CAGE_L/2)},{Z(nt[5])} {X(nt[1])},{Z(nt[5])} {X(nt[1])},{Z(G.Z_DECK_TOP)}" fill="none" stroke="#2e7d32" stroke-width="5" stroke-dasharray="6 6"/>')
    lx = X(G.X_FRONT_END) - 60
    tk = f["tank"]
    s.append(f'<text class="lbl" x="{lx}" y="{Z(G.Z_GUARD_TOP)-300}" text-anchor="end">front module {G.FRONT_AHEAD:.0f} ahead of the cage: {P["gen_kw"]:.0f} kW genset envelope</text>')
    s.append(f'<text class="sml" x="{lx}" y="{Z(G.Z_GUARD_TOP)-255}" text-anchor="end">{G.GEN_W:.0f}x{G.GEN_L:.0f}x{G.GEN_H:.0f} incl. skid (ASSUMED), on 2 S355 adapter flats on the rails, Z {g[4]:.0f}..{g[5]:.0f}</text>')
    s.append(f'<text class="sml" x="{lx}" y="{Z(G.Z_GUARD_TOP)-210}" text-anchor="end">guard: front posts SHS {G.FP_A:.0f} on the rails, front rails SHS {G.FR_A:.0f} (fairlead between, rope Z {G.Z_FAIRLEAD:.0f})</text>')
    s.append(f'<text class="sml" x="{lx}" y="{Z(G.Z_GUARD_TOP)-165}" text-anchor="end">winch {G.WINCH_L}x{G.WINCH_W}x{G.WINCH_H:.0f} (ASSUMED) on the cradle (dashed), {g[4]-f["winch"][5]:.0f} under the skid; exhaust (red) Z {ez:.0f}</text>')
    s.append(f'<text class="sml" x="{lx}" y="{Z(G.Z_GUARD_TOP)-120}" text-anchor="end">fuel tank (yellow dashed) X {tk[0]:.0f}..{tk[1]:.0f} and cooling kit inside the cage front standoff</text>')
    s.append(f'<text class="sml" x="{X(G.X_FRONT_END)-60}" y="{Z(nt[5])-30}" text-anchor="end" fill="#2e7d32">FPV net cover envelope (green dashed)</text>')
    # tow eyes: rear tow frame (ties beside the rear bay, cross beam behind it, horizontal lugs at the tie ends, seen edge-on);
    # front pair at the rail tips (12 mm end cap, lug plate horizontal, seen edge-on)
    RT = G.RTF
    s.append(R(X(G.mm(RT["tie_x_m"][0])), Z(G.mm(RT["tie_z_m"][0])), X(G.mm(RT["tie_x_m"][1])), Z(G.mm(RT["tie_z_m"][1])), "tow"))
    s.append(R(X(G.mm(RT["beam_x_m"][0])), Z(G.mm(RT["beam_z_m"][0])), X(G.mm(RT["beam_x_m"][1])), Z(G.mm(RT["beam_z_m"][1])), "tow"))
    s.append(R(X(G.mm(RT["lug_tip_x_m"])), Z(G.mm(RT["lug_z_m"][0])), X(G.mm(RT["cap_x_m"][1])), Z(G.mm(RT["lug_z_m"][1])), "tow"))
    s.append(f'<text class="sml" x="{X(G.mm(RT["lug_tip_x_m"]))+20}" y="{Z(G.mm(RT["tie_z_m"][0]))+60}">rear tow frame: ties RHS {G.RT_TIE[0]:g}x{G.RT_TIE[1]:g}x{G.RT_TIE[2]:g} beside the rear bay, cross beam behind it, lugs {G.RT_LUG_T:g} mm horizontal (hole {G.RT_LUG_D0:g}) at |Y| {G.mm(RT["lug_y_m"]):.0f}</text>')
    tc, tl = f["tow_cap"], f["tow_lug"]
    s.append(BX(tc, "tow"))
    s.append(BX(tl, "tow"))
    s.append(f'<line x1="{X(G.X_TOW_F)}" y1="{Z(tl[5])+30}" x2="{X(G.X_TOW_F)}" y2="{Z(tl[4])-30}" stroke="#111" stroke-width="2" stroke-dasharray="6 4"/>')
    s.append(f'<text class="sml" x="{X(tl[1])-20}" y="{Z(tl[4])+70}" text-anchor="end">front tow eyes at the rail tips: 12 mm end cap {G.TOW_CAP_W:.0f} wide on the {G.FM_RAIL[0]:.0f} rail,</text>')
    s.append(f'<text class="sml" x="{X(tl[1])-20}" y="{Z(tl[4])+110}" text-anchor="end">lug horizontal, hole X {G.X_TOW_F:.0f}, tip X {tl[1]:.0f} ({tl[1]-G.X_FRONT_END:.0f} ahead of the guard face)</text>')
    # track modules are outboard of the hull, the bays and the module decks: drawn over them
    s.append(track_ring)
    s.append(side_suspension(X, Z, ground))
    # fibre path: guide tube from the bobbin to short of the gate, roller fairlead under the gate top rail
    fp = G_RR["fibre"]
    zl = fp["z_line"]
    s.append(f'<path class="fib" d="M{X(G.SPOOL_X)},{Z(fp["start"][2])} A{G.FIB_BEND_R},{G.FIB_BEND_R} 0 0 0 {X(G.SPOOL_X-G.FIB_BEND_R)},{Z(zl)} L{X(fp["x_end"])},{Z(zl)}"/>')
    zr = G.Z_GATE_TOP - G.TUBE - 5 - G.FIB_ROLLER_R
    s.append(f'<circle cx="{X(G.X_GATE_C)}" cy="{Z(zr)}" r="{G.FIB_ROLLER_R}" fill="#2980b9" stroke="#111" stroke-width="3"/>')
    s.append(f'<text class="sml" x="{X(G.SPOOL_X)-200}" y="{Z(G.Z_CAGE_TOP)-130}">fibre: guide tube (bend R {G.FIB_BEND_R:.0f}) to the roller fairlead r {G.FIB_ROLLER_R:.0f} in the gate top rail</text>')
    # ventilation intake
    s.append(R(X(G.X_INTAKE - G.INT_OD / 2), Z(G.Z_SHELL_TOP), X(G.X_INTAKE + G.INT_OD / 2), Z(G.Z_SHELL_TOP + G.INT_H), "cool"))
    s.append(f'<text class="sml" x="{X(G.X_INTAKE)-60}" y="{Z(G.Z_CAGE_TOP)-330}">cell ventilation intake stub X {G.X_INTAKE:.0f}; exhaust-to-intake {G_EI:.0f} mm</text>')
    # cage: front panel full height, rear panel = loading gate (closed) + gate open (dashed), hinge
    cl, cz0, cz1 = G.CAGE_L / 2, G.Z_CAGE_BOT, G.Z_CAGE_TOP
    s.append(f'<polyline class="cage" points="{X(cl)},{Z(cz0)} {X(cl)},{Z(cz1)} {X(-cl)},{Z(cz1)} {X(-cl)},{Z(cz0+G.TUBE)} {X(-cl+G.TUBE)},{Z(cz0+G.TUBE)} {X(-cl+G.TUBE)},{Z(cz0)} {X(cl)},{Z(cz0)}"/>')
    x = -cl + G.TUBE + G.PITCH / 2
    while x < cl - G.TUBE:
        if abs(x) > G.TUBE / 2 + G.BAR_T / 2:
            s.append(f'<line class="cage" x1="{X(x)}" y1="{Z(cz1-G.TUBE)}" x2="{X(x)}" y2="{Z(cz0+G.TUBE)}" stroke-width="1.5"/>')
        x += G.PITCH
    s.append(R(X(-cl), Z(G.Z_GATE_BOT), X(-cl + G.TUBE), Z(G.Z_GATE_TOP), "cageo", 'style="fill:#e67e22"'))
    s.append(f'<circle cx="{X(G.X_GATE_HINGE)}" cy="{Z(G.Z_GATE_HINGE)}" r="{G.GATE_HINGE_R*2}" fill="#111"/>')
    gb = G_GATE["bbox"]
    s.append(R(X(gb[0]), Z(gb[2]), X(gb[1]), Z(gb[3]), "hidden", 'style="stroke:#e67e22"'))
    s.append(f'<path d="M{X(-cl)},{Z(G.Z_GATE_BOT)} A{G.Z_GATE_HINGE-G.Z_GATE_BOT},{G.Z_GATE_HINGE-G.Z_GATE_BOT} 0 0 1 {X(G.X_GATE_HINGE-(G.Z_GATE_HINGE-G.Z_GATE_BOT))},{Z(G.Z_GATE_HINGE)}" fill="none" stroke="#e67e22" stroke-width="3" stroke-dasharray="12 10"/>')
    s.append(f'<text class="lbl" x="{X(gb[0])}" y="{Z(gb[3])-60}" text-anchor="end">rear loading gate: closed in the cage rear plane, open {G.GATE_OPEN_DEG} deg (dashed)</text>')
    if G.HD:     # FINAL PASS (owner decision 3): rear bay standoff hood on the gate
        hx0, hx1 = G.mm(G.HD["x_m"][0]), G.mm(G.HD["x_m"][1])
        hzt, hzs, hzb, hzn = [G.mm(G.HD[k]) for k in ("z_top_m", "z_side_bottom_m", "z_tongue_bottom_m", "z_full_width_from_m")]
        s.append(f'<polyline points="{X(hx1)},{Z(hzt)} {X(hx0)},{Z(hzt)} {X(hx0)},{Z(hzb)} {X(hx0+G.TUBE)},{Z(hzb)} {X(hx0+G.TUBE)},{Z(hzt-G.TUBE)}" fill="none" stroke="#e67e22" stroke-width="5"/>')
        s.append(f'<line x1="{X(hx0)}" y1="{Z(hzs)}" x2="{X(hx1)}" y2="{Z(hzs)}" stroke="#e67e22" stroke-width="3"/>')
        s.append(f'<text class="sml" x="{X(hx0)+30}" y="{Z(hzt)+40}" text-anchor="start">bay standoff hood on the gate: rear {G.HD["standoff_rear_m"]*1000:.0f} / top {G.HD["standoff_top_m"]*1000:.0f} mm off the bay; tongue below Z {hzn:.0f} (rope passes beside it)</text>')
    s.append(f'<text class="sml" x="{X(gb[0])}" y="{Z(gb[3])-15}" text-anchor="end">hinge line X {G.X_GATE_HINGE:.0f}, Z {G.Z_GATE_HINGE:.0f}; frame SHS 40x40x3, gate Z {G.Z_GATE_BOT:.0f}..{G.Z_GATE_TOP:.0f}</text>')
    # discharger tubes (doc 13)
    for xe, direction in ((cl - DISCH_INSET_X, -1), (-cl + DISCH_INSET_X, 1)):
        ang = math.radians(30)
        dx, dy = direction * DISCH_L * math.cos(ang), -DISCH_L * math.sin(ang)
        s.append(f'<line x1="{X(xe)}" y1="{Z(cz1)}" x2="{X(xe)+dx}" y2="{Z(cz1)+dy}" stroke="#444" stroke-width="{DISCH_D}" stroke-linecap="butt"/>')
        s.append(f'<rect class="disch" x="{X(xe)-50}" y="{Z(cz1)-20}" width="100" height="40"/>')
    # mast: stub post on the capsule roof (base flange, tube, top plate), tilt base, stowed (dashed) and raised
    mx = G.MAST_X
    s.append(R(X(mx - G.FLANGE / 2), Z(G.Z_SHELL_TOP), X(mx + G.FLANGE / 2), Z(G.Z_SHELL_TOP + G.FLANGE_T), "mplate"))
    s.append(R(X(mx - G.STUB_OD / 2), Z(G.Z_SHELL_TOP + G.FLANGE_T), X(mx + G.STUB_OD / 2), Z(G.Z_STUB_TOP - G.TOPPLATE_T), "mast"))
    s.append(R(X(mx - G.FLANGE / 2), Z(G.Z_STUB_TOP - G.TOPPLATE_T), X(mx + G.FLANGE / 2), Z(G.Z_STUB_TOP), "mplate"))
    s.append(R(X(mx - G.FLANGE / 2), Z(G.Z_STUB_TOP), X(mx + G.FLANGE / 2), Z(G.Z_TILT_TOP), "mplate"))
    od0 = G.MAST_SECTIONS[0][0]
    s.append(R(X(G_STOW["x"][1]), Z(G_STOW["axis_z"] - od0 / 2), X(G_STOW["x"][0] + G.GIMBAL_D), Z(G_STOW["axis_z"] + od0 / 2), "maststow"))
    s.append(f'<circle class="maststow" cx="{X(G_STOW["x"][0]+G.GIMBAL_D/2)}" cy="{Z(G_STOW["ball_top"]-G.GIMBAL_D/2)}" r="{G.GIMBAL_D/2}"/>')
    for i, (od, t) in enumerate(G.MAST_SECTIONS):
        zb = G.Z_TILT_TOP + i * (G.MAST_SEC_L - G_UP["overlap"])
        s.append(R(X(mx - od / 2), Z(zb), X(mx + od / 2), Z(zb + G.MAST_SEC_L), "mast"))
    s.append(f'<circle class="gimbal" cx="{X(mx)}" cy="{Z(G.SENSOR_H)}" r="{G.GIMBAL_D/2}"/>')
    s.append(f'<text class="lbl" x="{X(mx)+160}" y="{Z(G.SENSOR_H)-20}">Fischer26E-LE ISR gimbal ball {G.GIMBAL_D:.0f} (data ASSUMED), sensor-only, no weapon</text>')
    s.append(f'<text class="lbl" x="{X(mx)+160}" y="{Z(G.SENSOR_H)+40}">gimbal centre {G.SENSOR_H:.0f} above ground, mast raised</text>')
    s.append(f'<text class="lbl" x="{X(mx)+160}" y="{Z((G.Z_TILT_TOP+G.SENSOR_H)/2)}">overwatch mast, front mount, {len(G.MAST_SECTIONS)} sections {G.MAST_SECTIONS[0][0]:.0f} to {G.MAST_SECTIONS[-1][0]:.0f} OD (doc 16)</text>')
    s.append(f'<text class="lbl" x="{X(mx)+160}" y="{Z((G.Z_TILT_TOP+G.SENSOR_H)/2)+60}">raised only when stationary; auto-stow on motion</text>')
    s.append(f'<text class="lbl" x="{X(G_STOW["x"][0])+250}" y="{Z(G_STOW["ball_top"])-30}">mast stowed aft (dashed), top {G_STOW["ball_top"]:.0f} (+{G_STOW["ball_top"]-G.OAH:.0f} over OAH)</text>')
    rxm = -G.MAST_X
    s.append(R(X(rxm - G.FLANGE / 2), Z(G.Z_SHELL_TOP), X(rxm + G.FLANGE / 2), Z(G.Z_SHELL_TOP + G.FLANGE_T), "hidden"))
    # approach angle: smallest line from a front body point (deck front-bottom edge, front tow-lug tip underside) tangent to the
    # idler envelope (CAD FINDINGS CLOSED: idler at X_IDLER; the lug governs)
    _apts = [(G.X_FRONT_END, G.GC), (G_FR["tow_lug"][1], G_FR["tow_lug"][4])]
    aa, (qx, qz) = min((G.approach_angle(px, pz, G.X_IDLER, G.Z_AXLE, G.WHEEL_R), (px, pz)) for px, pz in _apts)
    xe, ze = qx - qz / math.tan(math.radians(aa)), 0.0
    s.append(f'<line x1="{X(qx)}" y1="{Z(qz)}" x2="{X(xe)}" y2="{Z(ze)}" stroke="#c0392b" stroke-width="4" stroke-dasharray="20 10"/>')
    s.append(f'<text class="lbl" x="{X(G.X_FRONT_END)-40}" y="{ground+130}" text-anchor="end" fill="#c0392b">approach {aa:.1f} deg (front tow-lug tip)</text>'
             if qx != G.X_FRONT_END else f'<text class="lbl" x="{X(G.X_FRONT_END)-40}" y="{ground+130}" text-anchor="end" fill="#c0392b">approach {aa:.1f} deg</text>')
    # dimensions
    XRE = G.mm(G.HD["x_m"][0]) if G.HD else G.X_REAR_END             # FINAL PASS: rear extremity = bay hood rear panel
    s.append(dim_h(X(G.X_FRONT_END), X(XRE), ground + 560, f"OAL {G.X_FRONT_END-XRE:.0f} (spec {G.OAL:.0f}) guard face to the bay hood rear panel"))
    s.append(dim_h(X(G_FR["tow_lug"][1]), X(XRE), ground + 760, f"{G_FR['tow_lug'][1]-XRE:.0f} incl. the front tow-eye lugs"))
    s.append(dim_h(X(G.X_FRONT_END), X(G.CAGE_L / 2), ground + 330, f"{G.X_FRONT_END-G.CAGE_L/2:.0f}", off=-30))
    s.append(dim_h(X(G.X_FRONT_END), X(G.X_IDLER + G.WHEEL_R), ground + 230, f"{G.X_FRONT_END-G.X_IDLER-G.WHEEL_R:.0f} beyond track", off=-30))
    s.append(dim_h(X(-G.CAGE_L / 2), X(XRE), ground + 330, f"{-XRE-G.CAGE_L/2:.0f}", off=-30))
    s.append(dim_h(X(G.TRK_L / 2), X(-G.TRK_L / 2), ground + 200, f"track contact {G.TRK_L:.0f}", off=-30))
    s.append(dim_h(X(G.CAGE_L / 2), X(-G.CAGE_L / 2), Z(cz1) - 520, f"cage {G.CAGE_L:.0f}"))
    s.append(dim_v(X(G_GATE["bbox"][0]) + 500, Z(cz1), ground, f"OAH {G.OAH:.0f}"))
    s.append(dim_v(X(G.X_REAR_END) + 200, Z(G.Z_GATE_HINGE), ground, f"gate hinge {G.Z_GATE_HINGE:.0f}"))
    s.append(dim_v(X(G.X_FRONT_END) - 700, Z(G.SENSOR_H), ground, f"gimbal centre {G.SENSOR_H:.0f}"))
    s.append(dim_v(X(G.X_FRONT_END) + 120, Z(G.GC), ground, f"clearance {G.GC:.0f}", anchor="end"))
    s.append(title_block(W, H, "side elevation"))
    s.append('</svg>')
    return "\n".join(s)


def top_view():
    W, H = G.OAL + 4300, G.OAW + 2300
    ox, cy = 1900, 300 + 1000 + G.OAW / 2
    X = lambda x: ox + G.X_FRONT_END - x
    Y = lambda y: cy - y
    s = header(W, H, "plan")
    for sy in (-1, 1):
        s.append(R(X(G.X_IDLER + G.WHEEL_R), Y(sy * (G.TRK_C / 2 - G.TRK_W / 2)), X(-G.X_TRACK_END), Y(sy * (G.TRK_C / 2 + G.TRK_W / 2)), "track", 'rx="40"'))
    s.append(R(X(G.PAN_L / 2), Y(G.PAN_HW), X(-G.PAN_L / 2), Y(-G.PAN_HW), "hull"))
    s.append(R(X(G.SLO / 2), Y(G.Y_SHELL), X(-G.SLO / 2), Y(-G.Y_SHELL), "cap"))
    s.append(R(X(G.CAP_LI / 2), Y(G.CAP_WI / 2), X(-G.CAP_LI / 2), Y(-G.CAP_WI / 2), "inner"))
    s.append(R(X(LT["litter_len_mm"] / 2), Y(LT["litter_wid_mm"] / 2), X(-LT["litter_len_mm"] / 2), Y(-LT["litter_wid_mm"] / 2), "litter"))
    s.append(f'<text class="lbl" x="{X(LT["litter_len_mm"]/2)+40}" y="{cy+15}">NATO litter {LT["litter_len_mm"]:.0f}x{LT["litter_wid_mm"]:.0f} (x2 stacked)</text>')
    # stiffeners in plan: side members (depth web + flange), roof T flanges, front T; vertical angle flanges on the left
    wh, ft = G.SIDE_WEB[0], G.SIDE_FLG[1]
    for sy in (-1, 1):
        s.append(R(X(G.SLO / 2), Y(sy * G.Y_SHELL), X(-G.SLO / 2), Y(sy * (G.Y_SHELL + wh + ft)), "stf"))
    for x in G_STF["roof_x"]:
        s.append(R(X(x - G.ROOF_FLG[0] / 2), Y(G.Y_SHELL), X(x + G.ROOF_FLG[0] / 2), Y(-G.Y_SHELL), "stf"))
    s.append(R(X(G.X_SHELL_F), Y(G.Y_SHELL), X(G.X_SHELL_F + G.FRONT_WEB[0] + G.FRONT_FLG[1]), Y(-G.Y_SHELL), "stf"))
    for tag, (fx0, fx1) in G_STF["vert_flg_x"].items():
        s.append(R(X(fx0), Y(G.Y_SHELL + wh), X(fx1), Y(G.Y_SHELL + wh + ft), "stf", 'style="fill:#a0522d"'))
    s.append(f'<rect x="{X(G.HATCH_X1)}" y="{Y(G.Y_SHELL+wh+ft)-30}" width="{G.HATCH_W}" height="30" fill="#e74c3c" stroke="#111" stroke-width="2"/>')
    s.append(f'<text class="lbl" x="{X(G.HATCH_X1)}" y="{Y(G.OAW/2)-40}">side hatch {G_STF["hatch_clear"][0]:.0f} clear (vertical angle flanges turned outboard)</text>')
    s.append(f'<rect x="{X(-G.SLO/2)-20}" y="{Y(G.RAMP_W/2)}" width="40" height="{G.RAMP_W}" fill="#e74c3c" stroke="#111" stroke-width="2"/>')
    # under-floor bays and shear pads (under the floor, dashed, drawn over the capsule)
    for sy in (-1, 1):
        for a, b in G.BAY_SEGS:
            s.append(R(X(b), Y(sy * G.UFB["y_in"]), X(a), Y(sy * G.UFB["y_out"]), "hidden", 'style="stroke:#f1c40f"'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * G.PAD_X, sy * G.PAD_Y
            s.append(R(X(x - G.PAD[0] / 2), Y(y - G.PAD[1] / 2), X(x + G.PAD[0] / 2), Y(y + G.PAD[1] / 2), "hidden", 'style="stroke:#e74c3c;stroke-width:6"'))
    s.append(f'<text class="sml" x="{X(G.CAGE_L/2)}" y="{Y(-G.OAW/2)+70}">shear pads (under floor, red dashed) X +-{G.PAD_X:.0f}, Y +-{G.PAD_Y:.0f}; under-floor bays (yellow dashed, full length) |Y| {G.UFB["y_in"]:.0f}..{G.UFB["y_out"]:.0f}, {G.UFB_VOL_L:.1f} L; pad-to-bay clearance {G.PAD_Y-G.PAD[1]/2-G.UFB["y_out"]:.0f}</text>')
    if G.HPG:               # HULL HARD POINTS (D-49): knee boxes and the bolting blocks at the module-mount stations (under the floor, dashed)
        _xr, _xf = [G.mm(v) for v in G.HPG["x_m"]]
        _yw, _ys = G.mm(G.HPG["web_y_m"][0]), G.mm(G.HPG["cell_y_m"][1])
        for sy in (-1, 1):
            s.append(R(X(_xf), Y(sy * _yw), X(_xr), Y(sy * _ys), "hph"))
            for (xa, xf), bhs, _lin in G.hp_cells():
                s.append(R(X(xf), Y(sy * G.mm(G.HPG["cell_y_m"][0])), X(xa), Y(sy * _ys), "hph", 'style="stroke-width:3"'))
                for b0, b1 in bhs:
                    s.append(R(X(b1), Y(sy * G.mm(G.HPG["cell_y_m"][0])), X(b0), Y(sy * _ys), "hp"))
        s.append(f'<text class="sml" x="{X(G.CAGE_L/2)}" y="{Y(-G.OAW/2)+115}">hull hard points (blue dashed, in the pan): knee box |Y| {_yw:.0f}..{_ys:.0f} from X {_xr:.0f} to {_xf:.0f}, bulkheads (blue) and tapped bolting blocks at the module-mount stations</text>')
    # front module
    f = G_FR
    PB = lambda e, cls, extra="": R(X(e[0]), Y(e[2]), X(e[1]), Y(e[3]), cls, extra)
    MI = lambda e: (e[0], e[1], -e[3], -e[2], e[4], e[5])
    s.append(PB(f["deck"], "mplate", 'fill-opacity="0.35"'))
    s.append(PB(f["cool"], "cool"))
    s.append(PB(f["tank"], "tank"))
    for e in f["cr_ch"]:
        s.append(PB(e, "cradle"))
    s.append(PB(f["winch"], "hidden"))
    g = f["gen"]
    s.append(PB(g, "gen", 'fill-opacity="0.45"'))
    for a in f["adapt"]:
        s.append(PB(a, "hidden", 'style="stroke:#555"'))
    for k in ("rails", "post_f", "post_a", "top_long"):
        s.append(PB(f[k], "armour"))
        s.append(PB(MI(f[k]), "armour"))
    s.append(PB(f["rail_mid"], "armour"))
    s.append(PB(f["fairlead"], "disch"))
    ex, ey0, ey1, ez = f["exh"]
    s.append(R(X(ex - G.EXH_OD / 2), Y(ey0), X(ex + G.EXH_OD / 2), Y(ey1), "exh"))
    nt = f["net_top"]
    s.append(R(X(G.X_REF_FRONT), Y(nt[3]), X(nt[1]), Y(nt[2]), "hidden", 'style="stroke:#2e7d32;stroke-width:5"'))
    tk = f["tank"]
    s.append(f'<text class="sml" x="{X(G.X_FRONT_END)-40}" y="{Y(G.OAW/2)-230}" text-anchor="start" fill="#2e7d32">FPV net cover envelope (green dashed): top + sides ahead of the cage, skirts below the cage line back to the hull</text>')
    s.append(f'<text class="sml" x="{X(G.X_FRONT_END)-40}" y="{Y(G.OAW/2)-185}" text-anchor="start">front module {G.FRONT_AHEAD:.0f} ahead of the cage: genset on adapter flats, posts on the rails, SHS {G.FR_A:.0f} front rails, winch on the cradle (dashed)</text>')
    s.append(f'<text class="sml" x="{X(G.X_FRONT_END)-40}" y="{Y(G.OAW/2)-140}" text-anchor="start">fuel tank (yellow) X {tk[0]:.0f}..{tk[1]:.0f}, Y {tk[2]:.0f}..{tk[3]:.0f}, and cooling kit inside the cage front standoff; exhaust (red) out to the left at X {ex:.0f}</text>')
    # track-module internals under the top run (dashed): frame beams, arms, coil-overs, road wheels; tow eyes
    for sy in (-1, 1):
        ys = lambda a, b: (Y(sy * a), Y(sy * b))
        s.append(R(X(G.BEAM_X[0]), ys(*G.BEAM_Y)[0], X(G.BEAM_X[1]), ys(*G.BEAM_Y)[1], "beamh"))
        for st in G.STATIONS:
            g = G.suspension_station_geom(st, "ride")
            (px, pz), (wx, wz), (lx, lz), (ux, uz) = g["pivot"], g["wheel"], g["lower"], g["upper"]
            s.append(R(X(px), ys(G.BEAM_Y[1], G.Y_ARM)[0], X(wx), ys(G.BEAM_Y[1], G.Y_ARM)[1], "armh", 'style="stroke-width:2"'))
            s.append(R(X(wx - G.WHEEL_R_BARE), ys(*G.WHEEL_Y)[0], X(wx + G.WHEEL_R_BARE), ys(*G.WHEEL_Y)[1], "hidden", 'style="stroke:#555;stroke-width:2"'))
            s.append(R(X(lx), ys(G.YT(G.CO_YC - G.SPR_OD / 2), G.YT(G.CO_YC + G.SPR_OD / 2))[0], X(ux), ys(G.YT(G.CO_YC - G.SPR_OD / 2), G.YT(G.CO_YC + G.SPR_OD / 2))[1], "coilh"))
            s.append(R(X(g["O"][0] - G.UBP["bx_mm"] / 2), ys(*G.BEAM_Y)[0], X(g["O"][0] + G.UBP["bx_mm"] / 2), ys(*G.BEAM_Y)[1], "hidden", 'style="stroke:#5d6d7e;stroke-width:2"'))
    s.append(f'<text class="sml" x="{X(G.CAGE_L/2)}" y="{Y(-G.OAW/2)+160}">track modules (under the band top run, dashed): frame beam |Y| {G.BEAM_Y[0]:.0f}..{G.BEAM_Y[1]:.0f}, arm |Y| {G.YT(G.ARM_YC - G.ARM_OD / 2):.0f}..{G.YT(G.ARM_YC + G.ARM_OD / 2):.0f}, coil-over (lower to upper eye, dashed) |Y| {G.YT(G.CO_YC - G.SPR_OD / 2):.0f}..{G.YT(G.CO_YC + G.SPR_OD / 2):.0f}, upper-bracket posts on the beam, road wheels |Y| {G.WHEEL_Y[0]:.0f}..{G.WHEEL_Y[1]:.0f}; hull side strip at |Y| {G.PAN_HW:.0f}, {G.PAN_BAND_GAP} mm inside the band edge</text>')
    RT = G.RTF
    for sy in (1, -1):
        s.append(R(X(G.mm(RT["tie_x_m"][0])), Y(sy * G.mm(RT["tie_y_m"][0])), X(G.mm(RT["tie_x_m"][1])), Y(sy * G.mm(RT["tie_y_m"][1])), "tow"))
        s.append(R(X(G.mm(RT["lug_tip_x_m"])), Y(sy * (G.mm(RT["lug_y_m"]) - G.RT_LUG_W / 2)), X(G.mm(RT["cap_x_m"][1])), Y(sy * (G.mm(RT["lug_y_m"]) + G.RT_LUG_W / 2)), "tow"))
        for xm in G.MM_X:
            s.append(R(X(xm - G.MMG["box_bx_mm"] / 2), Y(sy * G.mm(G.MMG["box_y_m"][0])), X(xm + G.MMG["box_bx_mm"] / 2), Y(sy * G.mm(G.MMG["box_y_m"][1])), "hidden", 'style="stroke:#5d6d7e;stroke-width:2"'))
    s.append(R(X(G.mm(RT["beam_x_m"][0])), Y(G.mm(RT["beam_y_m"][0])), X(G.mm(RT["beam_x_m"][1])), Y(G.mm(RT["beam_y_m"][1])), "tow"))
    for sy in (1, -1):
        for k in ("tow_cap", "tow_lug"):
            e = G.mirror_y(G_FR[k], sy)
            s.append(R(X(e[0]), Y(e[2]), X(e[1]), Y(e[3]), "tow"))
        s.append(f'<circle cx="{X(G.X_TOW_F)}" cy="{Y(sy * (G_FR["tow_lug"][2] + G_FR["tow_lug"][3]) / 2)}" r="{G.TOW_D0/2}" fill="#fff" stroke="#111" stroke-width="2"/>')
    s.append(f'<text class="sml" x="{X(G_FR["tow_lug"][1])+20}" y="{Y(G.OAW/2)-275}" text-anchor="start">front tow eyes (red) on 12 mm end caps at the rail tips, holes X {G.X_TOW_F:.0f}; rear tow frame (red) behind the rear bay, lugs |Y| {G.mm(G.RTF["lug_y_m"]):.0f}; module mounts (dashed boxes) under the hull V plate</text>')
    # rear module, bobbin, fibre path, intake
    s.append(R(X(G.X_RBAY_F), Y(G.BAY_R_W / 2), X(G.X_RBAY_F + G.BAY_T_FIRE), Y(-G.BAY_R_W / 2), "fire"))
    s.append(R(X(G.X_RBAY_R), Y(G.BAY_R_W / 2), X(G.X_RBAY_F), Y(-G.BAY_R_W / 2), "armour"))
    s.append(f'<circle class="spool" cx="{X(G.SPOOL_X)}" cy="{Y(G.SPOOL_Y)}" r="{G.SPOOL_R}"/>')
    fp = G_RR["fibre"]
    s.append(f'<line class="fib" x1="{X(G.SPOOL_X)}" y1="{Y(G.SPOOL_Y)}" x2="{X(fp["x_end"])}" y2="{Y(G.SPOOL_Y)}"/>')
    s.append(R(X(G.X_GATE_C - G.FIB_ROLLER_R), Y(G.FIB_Y - G.FIB_ROLLER_L / 2), X(G.X_GATE_C + G.FIB_ROLLER_R), Y(G.FIB_Y + G.FIB_ROLLER_L / 2), "spool"))
    s.append(f'<circle class="cool" cx="{X(G.X_INTAKE)}" cy="{Y(G.Y_INTAKE)}" r="{G.INT_OD/2}"/>')
    s.append(f'<text class="sml" x="{X(G.X_REAR_END)+40}" y="{Y(-G.OAW/2)+90}">rear battery bay below the gate; fibre bobbin X {G.SPOOL_X:.0f} Y {G.SPOOL_Y:.0f} on the rear roof stiffeners, guide tube to the roller fairlead in the gate; intake stub X {G.X_INTAKE:.0f}</text>')
    # cage outline, gate (closed: rear plane; open: dashed), hinge knuckles, framed roof opening
    s.append(R(X(G.CAGE_L / 2), Y(G.CAGE_W / 2), X(-G.CAGE_L / 2), Y(-G.CAGE_W / 2), "cage"))
    yi = G.CAGE_W / 2 - G.TUBE
    s.append(R(X(-G.CAGE_L / 2), Y(yi), X(-G.CAGE_L / 2 + G.TUBE), Y(-yi), "cageo", 'style="fill:#e67e22"'))
    gb = G_GATE["bbox"]
    s.append(R(X(gb[0]), Y(yi), X(gb[1]), Y(-yi), "hidden", 'style="stroke:#e67e22"'))
    for sy in (-1, 1):
        s.append(R(X(G.X_GATE_HINGE - G.GATE_HINGE_R), Y(sy * G.GATE_HINGE_Y - G.GATE_HINGE_LEN / 2), X(G.X_GATE_HINGE + G.GATE_HINGE_R), Y(sy * G.GATE_HINGE_Y + G.GATE_HINGE_LEN / 2), "mplate"))
    s.append(f'<text class="sml" x="{X(gb[0])}" y="{Y(-yi)+60}" text-anchor="end">loading gate open {G.GATE_OPEN_DEG} deg (dashed); hinge line X {G.X_GATE_HINGE:.0f}, Z {G.Z_GATE_HINGE:.0f}</text>')
    oo, oi = G.OPEN_OUT, G.OPEN_IN
    for sx in (-1, 1):
        xm = G.MAST_X + sx * (oo - G.TUBE / 2)
        s.append(R(X(xm - G.TUBE / 2), Y(G.CAGE_W / 2 - G.TUBE), X(xm + G.TUBE / 2), Y(-G.CAGE_W / 2 + G.TUBE), "cageo"))
    for sy in (-1, 1):
        ym = G.MAST_Y + sy * (oo - G.TUBE / 2)
        s.append(R(X(G.MAST_X + oi), Y(ym - G.TUBE / 2), X(G.MAST_X - oi), Y(ym + G.TUBE / 2), "cageo"))
    s.append(f'<text class="sml" x="{X(G.CAGE_L/2)}" y="{Y(-G.OAW/2)+120}">framed cage-roof opening around the mast stub (red, near the front): {2*oi:.0f} sq, SHS 40x40x3, gap to stub {G.OPEN_GAP} (&lt; 85)</text>')
    # dischargers
    cl = G.CAGE_L / 2
    for xe, direction in ((cl - DISCH_INSET_X, -1), (-cl + DISCH_INSET_X, 1)):
        for side in (-1, 1):
            ye = side * (G.CAGE_W / 2 - DISCH_INSET_Y)
            dx, dy = direction * DISCH_L * math.cos(math.radians(45)), -side * DISCH_L * math.sin(math.radians(45))
            s.append(f'<line x1="{X(xe)}" y1="{Y(ye)}" x2="{X(xe)+dx}" y2="{Y(ye)+dy}" stroke="#444" stroke-width="{DISCH_D}" stroke-linecap="butt"/>')
            s.append(f'<circle cx="{X(xe)}" cy="{Y(ye)}" r="45" class="disch"/>')
    # mast mounts: front fitted (stub, stowed mast aft, dashed), rear provision
    for mx, my, cls in ((G.MAST_X, G.MAST_Y, "mplate"), (-G.MAST_X, -G.MAST_Y, "hidden")):
        s.append(R(X(mx - G.FLANGE / 2), Y(my - G.FLANGE / 2), X(mx + G.FLANGE / 2), Y(my + G.FLANGE / 2), cls))
        for bx in (-1, 1):
            for by in (-1, 1):
                s.append(f'<circle cx="{X(mx+bx*G.BOLT_PCD/2)}" cy="{Y(my+by*G.BOLT_PCD/2)}" r="{G.BOLT_HOLE/2}" fill="#fff" stroke="#111"/>')
    od0 = G.MAST_SECTIONS[0][0]
    s.append(R(X(G_STOW["x"][1]), Y(G.MAST_Y - od0 / 2), X(G_STOW["x"][0] + G.GIMBAL_D), Y(G.MAST_Y + od0 / 2), "maststow"))
    s.append(f'<circle class="maststow" cx="{X(G_STOW["x"][0]+G.GIMBAL_D/2)}" cy="{Y(G.MAST_Y)}" r="{G.GIMBAL_D/2}"/>')
    s.append(f'<text class="sml" x="{X(G_STOW["x"][0])+40}" y="{Y(G.MAST_Y)-330}">mast stowed aft (dashed)</text>')
    XRE = G.mm(G.HD["x_m"][0]) if G.HD else G.X_REAR_END
    if G.HD:     # FINAL PASS: bay hood in plan
        s.append(R(X(G.mm(G.HD["x_m"][1])), Y(G.mm(G.HD["y_half_m"])), X(XRE), Y(-G.mm(G.HD["y_half_m"])), "cageo", 'style="fill:none;stroke:#e67e22;stroke-width:5"'))
        s.append(f'<text class="sml" x="{X(XRE)}" y="{Y(G.mm(G.HD["y_half_m"]))-20}">bay standoff hood (on the gate), |Y| {G.mm(G.HD["y_half_m"]):.0f}</text>')
    s.append(dim_h(X(G.X_FRONT_END), X(XRE), Y(-G.OAW / 2) + 380, f"OAL {G.X_FRONT_END-XRE:.0f} (spec {G.OAL:.0f}) guard face to the bay hood; {G_FR['tow_lug'][1]-XRE:.0f} incl. the front tow-eye lugs"))
    s.append(dim_v(X(G_GATE["bbox"][0]) + 300, Y(G.OAW / 2), Y(-G.OAW / 2), f"OAW {G.OAW:.0f}"))
    s.append(dim_v(X(G.X_FRONT_END) - 250, Y(G.TRK_C / 2), Y(-G.TRK_C / 2), f"track centres {G.TRK_C:.0f}", anchor="end"))
    s.append(title_block(W, H, "plan"))
    s.append('</svg>')
    return "\n".join(s)


def section_view():
    W, H = G.OAW + 3700, G.OAH + 2400
    ox, ground = 1500, G.OAH + 700
    cx = ox + G.OAW / 2
    X = lambda y: cx - y          # looking forward: left (+Y) on the left of the sheet
    Z = lambda z: ground - z
    s = header(W, H, "transverse section A-A at X = 0, looking forward")
    s.append(f'<line class="ground" x1="0" y1="{ground}" x2="{W}" y2="{ground}"/>')
    # track modules cut at X = 0 (station 3 wheel centre): band top and bottom runs, frame beam (hollow), road wheel and
    # spindle cut; arm, coil-over and upper bracket of station 3 just ahead of the cut (dashed)
    for sy in (-1, 1):
        y0, y1 = sy * G.Y_BAND_IN, sy * (G.TRK_C / 2 + G.TRK_W / 2)
        s.append(R(X(y0), Z(G.Z_TOP_RUN_IN), X(y1), Z(G.Z_TOP_RUN_OUT), "track"))
        s.append(R(X(y0), Z(0), X(y1), Z(G.TRACK_BAND_T), "track"))
        b0, b1 = sy * G.BEAM_Y[0], sy * G.BEAM_Y[1]
        s.append(R(X(b0), Z(G.BEAM_Z[0]), X(b1), Z(G.BEAM_Z[1]), "beam"))
        s.append(R(X(b0 + sy * G.BEAM_T), Z(G.BEAM_Z[0] + G.BEAM_T), X(b1 - sy * G.BEAM_T), Z(G.BEAM_Z[1] - G.BEAM_T), "tb", 'style="stroke-width:2"'))
        g = G.suspension_station_geom(G.STATIONS[2], "ride")
        (px, pz), (wx, wz), (lx, lz), (ux, uz) = g["pivot"], g["wheel"], g["lower"], g["upper"]
        s.append(R(X(sy * G.WHEEL_Y[0]), Z(wz - G.WHEEL_R_BARE), X(sy * G.WHEEL_Y[1]), Z(wz + G.WHEEL_R_BARE), "whl", 'style="fill-opacity:0.9"'))
        s.append(R(X(sy * (G.Y_ARM - G.ARM_OD / 2)), Z(wz - G.SPINDLE_D / 2), X(sy * G.WHEEL_Y[0]), Z(wz + G.SPINDLE_D / 2), "arm"))
        zs = [pz, wz]
        s.append(R(X(sy * (G.Y_ARM - G.ARM_OD / 2)), Z(min(zs) - G.ARM_OD / 2), X(sy * (G.Y_ARM + G.ARM_OD / 2)), Z(max(zs) + G.ARM_OD / 2), "armh"))
        cy0, cy1 = sy * G.YT(G.CO_YC - G.SPR_OD / 2), sy * G.YT(G.CO_YC + G.SPR_OD / 2)
        s.append(R(X(cy0), Z(lz), X(cy1), Z(uz), "coilh"))
        s.append(f'<circle cx="{X(sy * G.YT(G.CO_YC))}" cy="{Z(uz)}" r="{G.EYE_R}" fill="none" stroke="#111" stroke-width="3" stroke-dasharray="6 4"/>')
        O = g["O"]
        s.append(R(X(sy * G.BEAM_Y[0]), Z(G.BEAM_Z[1]), X(sy * G.BEAM_Y[1]), Z(O[1] + G.UBO["a_mm"] / 2), "hidden", 'style="stroke:#5d6d7e"'))
        s.append(R(X(sy * G.YT(G.UBO["y_mm"][0])), Z(O[1] - G.UBO["a_mm"] / 2), X(sy * G.YT(G.UBO["y_mm"][1])), Z(O[1] + G.UBO["a_mm"] / 2), "hidden", 'style="stroke:#5d6d7e"'))
        s.append(R(X(sy * G.YT(G.Y_BOSS[0])), Z(pz - G.BOSS_OD / 2), X(sy * G.YT(G.Y_BOSS[1])), Z(pz + G.BOSS_OD / 2), "hidden", 'style="stroke:#5d6d7e"'))
    # lateral stack dimensions (left side), measured from the vehicle centreline
    yb = G.Y_BAND_IN
    stack = [(yb, "band inner edge"), (G.BEAM_Y[0], "beam"), (G.BEAM_Y[1], ""), (G.YT(G.CO_YC - G.SPR_OD / 2), "coil-over"),
             (G.YT(G.CO_YC + G.SPR_OD / 2), ""), (G.WHEEL_Y[0], "road wheel / sprocket / idler"), (G.WHEEL_Y[1], ""),
             (G.TRK_C / 2 + G.TRK_W / 2, "band outer edge")]
    zt = -300
    for yv, lab in stack:
        s.append(f'<line x1="{X(yv)}" y1="{Z(0)+20}" x2="{X(yv)}" y2="{Z(zt)+10}" stroke="#000" stroke-width="2"/>')
    s.append(f'<line x1="{X(stack[-1][0])}" y1="{Z(zt)}" x2="{X(stack[0][0])}" y2="{Z(zt)}" stroke="#000" stroke-width="2"/>')
    for (ya, la), (yb_, _) in zip(stack, stack[1:]):
        s.append(f'<text class="sml" x="{(X(ya)+X(yb_))/2}" y="{Z(zt)+45}" text-anchor="middle">{yb_-ya:.0f}</text>')
    s.append(f'<text class="sml" x="{X(stack[-1][0])}" y="{Z(zt)+100}">lateral stack |Y| {yb:.0f} band | {G.BEAM_Y[0]:.0f}..{G.BEAM_Y[1]:.0f} beam RHS {G.BEAM_W:g}x{G.BEAM_H:g} | {G.YT(G.ARM_YC - G.ARM_OD / 2):.0f}..{G.YT(G.ARM_YC + G.ARM_OD / 2):.0f} arm CHS {G.ARM_OD:g}, {G.YT(G.CO_YC - G.SPR_OD / 2):.1f}..{G.YT(G.CO_YC + G.SPR_OD / 2):.1f} coil-over OD {G.SPR_OD:.1f} (over the arm) | {G.WHEEL_Y[0]:.0f}..{G.WHEEL_Y[1]:.0f} wheel {G.WHEEL_Y[1]-G.WHEEL_Y[0]:.0f} wide | {stack[-1][0]:.0f} band</text>')
    s.append(f'<text class="sml" x="{X(stack[-1][0])}" y="{Z(zt)+145}">cut at X = 0: band runs, frame beam, station 3 wheel + spindle; station 3 arm, coil-over (eyes Z {g["lower"][1]:.0f} / {g["upper"][1]:.0f}, lying over the arm), upper bracket post and outrigger and the pivot boss just ahead (dashed)</text>')
    s.append(dim_v(X(-G.OAW / 2) + 700, Z(G.Z_TOP_RUN_OUT), Z(0), f"top run outer {G.Z_TOP_RUN_OUT:.0f} (inner {G.Z_TOP_RUN_IN:.0f})"))
    hw = G.PAN_HW
    s.append(f'<polygon class="hull" points="{X(hw)},{Z(G.Z_PAN_TOP)} {X(-hw)},{Z(G.Z_PAN_TOP)} {X(-hw)},{Z(G.PAN_Z_KNEE)} {X(0)},{Z(G.Z_PAN_BOT)} {X(hw)},{Z(G.PAN_Z_KNEE)}"/>')
    for sy in (-1, 1):
        s.append(R(X(sy * (G_PAN["bay_y_centre"] - G.BAY_W / 2)), Z(G.Z_PAN_TOP - G.BAY_H), X(sy * G_PAN["bay_y_outboard"]), Z(G.Z_PAN_TOP), "hidden", 'style="stroke:#c9a227"'))
    s.append(f'<text class="lbl" x="{X(-hw)+30}" y="{Z(G.Z_PAN_BOT)-20}">V floor pan {G.FLOORPAN:.0f} deep; under-floor bays (dashed, full length)</text>')
    if G.HPG:               # HULL HARD POINTS (D-49): knee-box top plate and inner web cut at X = 0
        _yw0, _yw1 = [G.mm(v) for v in G.HPG["web_y_m"]]
        _ys = G.mm(G.HPG["cell_y_m"][1])
        _zu, _zt = [G.mm(v) for v in G.HPG["top_z_m"]]
        for sy in (-1, 1):
            s.append(R(X(sy * _yw0), Z(_zu), X(sy * _ys), Z(_zt), "hp"))
            s.append(f'<polygon class="hp" points="{X(sy*_yw0)},{Z(G.v_inner_z(_yw0))} {X(sy*_yw1)},{Z(G.v_inner_z(_yw1))} {X(sy*_yw1)},{Z(_zu)} {X(sy*_yw0)},{Z(_zu)}"/>')
        _T = G.HPG["t_mm"]
        s.append(f'<text class="sml" x="{X(-hw)+30}" y="{Z(G.Z_PAN_BOT)+45}">hull hard points (blue): closed knee box = V plate + side strip + top plate {_T["top"]:g} mm (top Z {_zt:.0f}) + inner web {_T["web"]:g} mm (|Y| {_yw0:.0f}); bulkheads {_T["bulkhead"]:g} mm and {_T["block"]:g} mm tapped blocks at the mount stations</text>')
    # front module beyond the section (dashed)
    f = G_FR
    SB = lambda e, cls, extra="": R(X(e[2]), Z(e[4]), X(e[3]), Z(e[5]), cls, extra)
    MI = lambda e: (e[0], e[1], -e[3], -e[2], e[4], e[5])
    s.append(SB(f["gen"], "hidden", 'style="stroke:#b35b2a"'))
    for k in ("post_f", "post_a"):
        s.append(SB(f[k], "hidden"))
        s.append(SB(MI(f[k]), "hidden"))
    s.append(SB(f["winch"], "hidden"))
    s.append(SB(f["cr_top"], "hidden", 'style="stroke:#34495e"'))
    s.append(SB(f["cool"], "hidden", 'style="stroke:#2a9d8f"'))
    s.append(SB(f["tank"], "tankh"))
    ex, ey0, ey1, ez = f["exh"]
    s.append(R(X(ey0), Z(ez - G.EXH_OD / 2), X(ey1), Z(ez + G.EXH_OD / 2), "exh"))
    s.append(f'<text class="sml" x="60" y="{ground+120}">dashed beyond: front-module genset envelope, guard posts, winch on its cradle, cooling kit, fuel tank (yellow), exhaust (red); front shear pads</text>')
    for sy in (1, -1):
        e = G.mirror_y(f["tow_lug"], sy)
        s.append(SB(e, "tow"))
        s.append(SB(G.mirror_y(f["tow_cap"], sy), "hidden", 'style="stroke:#e74c3c"'))
    for sy in (-1, 1):
        s.append(R(X(sy * (G.PAD_Y - G.PAD[1] / 2)), Z(G.Z_SHELL_BOT - G.PAD[2]), X(sy * (G.PAD_Y + G.PAD[1] / 2)), Z(G.Z_SHELL_BOT), "hidden", 'style="stroke:#c0392b"'))
    # capsule cut: floor, roof, walls; left wall cut through the hatch aperture (X = 0 is inside the hatch)
    t, tr = G.T_WALL, G.T_ROOF
    yo = G.Y_SHELL
    s.append(R(X(yo), Z(G.Z_SHELL_BOT), X(-yo), Z(G.Z_FLOOR_TOP), "capcut"))
    s.append(R(X(yo), Z(G.Z_ROOF_BOT), X(-yo), Z(G.Z_SHELL_TOP), "capcut"))
    s.append(R(X(-yo), Z(G.Z_FLOOR_TOP), X(-yo + t), Z(G.Z_ROOF_BOT), "capcut"))
    s.append(R(X(yo), Z(G.Z_FLOOR_TOP), X(yo - t), Z(G.HATCH_Z0), "capcut"))
    s.append(R(X(yo), Z(G.HATCH_Z1), X(yo - t), Z(G.Z_ROOF_BOT), "capcut"))
    s.append(R(X(yo), Z(G.HATCH_Z0 + G.DOOR_CLEAR), X(yo - t), Z(G.HATCH_Z1 - G.DOOR_CLEAR), "hidden", 'style="fill:#a0522d;fill-opacity:0.5"'))
    s.append(R(X(G.CAP_WI / 2), Z(G.Z_CELL_FLOOR), X(-G.CAP_WI / 2), Z(G.Z_ROOF_BOT - G.T_LINER), "inner"))
    floor_y = G.Z_CELL_FLOOR
    for bed, name in ((LT["upper_bed_mm"], "upper litter"), (LT["lower_bed_mm"], "lower litter")):
        lw = LT["litter_wid_mm"] / 2
        s.append(R(X(lw), Z(floor_y + bed), X(-lw), Z(floor_y + bed - LT["depth_mm"]), "litter"))
        s.append(f'<text class="sml" x="{X(lw)+20}" y="{Z(floor_y+bed)-20}">{name}, bed {bed}</text>')
    # stiffener stubs: right wall mid-height T, left wall sill + head T, roof T at X = 0 (cut along its length)
    wh, wt = G.SIDE_WEB
    fw, ft = G.SIDE_FLG
    for tag, zw in G_STF["z"].items():
        if tag == "FRONT":
            continue
        sy = -1 if tag == "R" else 1
        fz0, fz1 = G_STF["flg_z"][tag]                  # R: T (centred); L_SILL / L_HEAD: angle, flange away from the hatch
        s.append(R(X(sy * yo), Z(zw - wt / 2), X(sy * (yo + wh)), Z(zw + wt / 2), "stf"))
        s.append(R(X(sy * (yo + wh)), Z(fz0), X(sy * (yo + wh + ft)), Z(fz1), "stf"))
    rh, rt = G.ROOF_WEB
    rfw, rft = G.ROOF_FLG
    if 0.0 in [round(x, 6) for x in G_STF["roof_x"]]:
        s.append(R(X(yo), Z(G.Z_SHELL_TOP), X(-yo), Z(G.Z_SHELL_TOP + rh), "stf", 'fill-opacity="0.55"'))
        s.append(R(X(yo), Z(G.Z_SHELL_TOP + rh), X(-yo), Z(G.Z_SHELL_TOP + rh + rft), "stf"))
    zf = G_STF["z"]["FRONT"]
    s.append(R(X(yo), Z(zf - G.FRONT_FLG[0] / 2), X(-yo), Z(zf + G.FRONT_FLG[0] / 2), "stfh"))
    s.append(f'<text class="sml" x="{X(yo+wh+ft)-30}" y="{Z(G_STF["z"]["L_HEAD"])-90}" text-anchor="end">hatch head angle (flange up)</text>')
    s.append(f'<text class="sml" x="{X(yo+wh+ft)-30}" y="{Z(G_STF["z"]["L_SILL"])+110}" text-anchor="end">hatch sill angle (flange down)</text>')
    s.append(f'<text class="sml" x="{X(-yo-wh-ft)+30}" y="{Z(G_STF["z"]["R"])-60}">right wall T {wh:.0f}x{wt:.0f} / {fw:.0f}x{ft:.0f}</text>')
    s.append(f'<text class="sml" x="{X(-yo-wh-ft)+30}" y="{Z(G_STF["z"]["R"])-20}">at mid-height</text>')
    s.append(f'<text class="sml" x="{X(-yo)+30}" y="{Z(G.Z_SHELL_TOP+rh+rft)-20}">roof T {rh:.0f}x{rt:.0f} / {rfw:.0f}x{rft:.0f} (cut at X = 0)</text>')
    s.append(f'<text class="sml" x="{X(-yo)+30}" y="{Z(zf)+90}">front end-wall T beyond (dashed)</text>')
    # mast stub (beyond, at X = MAST_X) and stowed mast cut at X = 0
    my = G.MAST_Y
    s.append(R(X(my + G.FLANGE / 2), Z(G.Z_SHELL_TOP), X(my - G.FLANGE / 2), Z(G.Z_SHELL_TOP + G.FLANGE_T), "mplate"))
    s.append(R(X(my + G.STUB_OD / 2), Z(G.Z_SHELL_TOP + G.FLANGE_T), X(my - G.STUB_OD / 2), Z(G.Z_STUB_TOP - G.TOPPLATE_T), "mast"))
    s.append(R(X(my + G.FLANGE / 2), Z(G.Z_STUB_TOP - G.TOPPLATE_T), X(my - G.FLANGE / 2), Z(G.Z_STUB_TOP), "mplate"))
    s.append(R(X(my + G.FLANGE / 2), Z(G.Z_STUB_TOP), X(my - G.FLANGE / 2), Z(G.Z_TILT_TOP), "mplate"))
    for od, tw in G.MAST_SECTIONS:
        s.append(f'<circle cx="{X(my)}" cy="{Z(G_STOW["axis_z"])}" r="{od/2}" fill="none" stroke="#111" stroke-width="3"/>')
    s.append(f'<line x1="{X(my)}" y1="{Z(G.Z_SHELL_TOP+200)}" x2="{X(my)+500}" y2="{Z(G.Z_SHELL_TOP+200)-60}" stroke="#111" stroke-width="2"/>')
    s.append(f'<text class="sml" x="{X(my)+520}" y="{Z(G.Z_SHELL_TOP+200)-50}">stub post {G.STUB_OD:.0f}x{G.STUB_WALL:.0f} (beyond), tilt base, stowed tube stack (cut)</text>')
    # cage
    s.append(R(X(G.CAGE_W / 2), Z(G.Z_CAGE_BOT), X(-G.CAGE_W / 2), Z(G.Z_CAGE_TOP), "cage"))
    y = -G.CAGE_W / 2
    while y < G.CAGE_W / 2:
        s.append(f'<line class="cage" x1="{X(y)}" y1="{Z(G.Z_CAGE_TOP)}" x2="{X(y)}" y2="{Z(G.Z_CAGE_TOP-G.BAR_D)}" stroke-width="1.5"/>')
        y += G.PITCH
    s.append(dim_v(X(-G.OAW / 2) + 250, Z(G.OAH), ground, f"OAH {G.OAH:.0f}"))
    s.append(dim_v(X(G.OAW / 2) - 350, Z(G.GC), ground, f"clearance {G.GC:.0f}", anchor="end"))
    s.append(dim_h(X(yo), X(-yo), Z(G.OAH) - 160, f"steel cell {G.SWO:.0f}"))
    s.append(dim_h(X(G.OAW / 2), X(-G.OAW / 2), ground + 560, f"OAW {G.OAW:.0f}"))
    s.append(dim_v(X(-yo - wh - ft) + 900, Z(G.Z_CELL_FLOOR), Z(G.Z_ROOF_BOT - G.T_LINER), f"cell {LT['cell_internal_mm'][2]}"))
    s.append(title_block(W, H, "section A-A"))
    s.append('</svg>')
    return "\n".join(s)


# geometry facts that build_cad.py computes while it builds solids (run the builders once, no export)
_stf_asm, G_STF = G.build_stiffeners()
_cage_asm, G_CAGE = G.build_cage()
_pan_asm, G_PAN = G.build_floor_pan()
_fr_asm, G_FR = G.build_front_module()
_rr_asm, G_RR = G.build_rear_module()
_gate_asm, G_GATE = G.build_gate_open()
_stow_asm, G_STOW = G.build_mast(raised=False)
_ex = G_FR["exh"]
G_EI = math.dist((_ex[0], _ex[2], _ex[3]), (G.X_INTAKE, G.Y_INTAKE, G.Z_SHELL_TOP + G.INT_H))
_up_asm, G_UP = G.build_mast(raised=True)

if __name__ == "__main__":
    os.chdir(HERE)
    open("GA_side.svg", "w").write(side_view())
    open("GA_plan.svg", "w").write(top_view())
    open("GA_section.svg", "w").write(section_view())
    print("wrote GA_side.svg GA_plan.svg GA_section.svg")
