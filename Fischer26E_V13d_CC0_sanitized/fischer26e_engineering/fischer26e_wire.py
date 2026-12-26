#!/usr/bin/env python3
"""
Fischer 26E — THE WIRING DIAGRAM AND THE PIN-OUTS, LAYER 3 (`wire`)
===================================================================

Revision 12. `sys` sizes every harness run by gauge and length (`sys.HARNESS`), `icd` lists
the data links and names connector families, `ardu` maps the servo channels. None of it is
a diagram a harness can be built from. This module draws it:

* `out/wire/Fischer26E - WIRE-01 Schematic.svg`  the electrical schematic: pack, ESC, PDU and its
                                        rails, every load, every run of `sys.HARNESS` as a line
                                        labelled with its gauge, length and current
* `out/wire/Fischer26E - WIRE-02 Routing.svg`    the runs on the inboard profile and the plan, from the
                                        stations `sys.STATIONS` gives each node
* `out/wire/Fischer26E - WIRE-03 Pin-outs.md`     a connector and pin-out table per run: conductors,
                                        gauge, signal names from `icd`'s links, the connector
                                        family (ASSUMED in `icd`, R-ICD-1), and a wire list
* `out/wire/Fischer26E - Wiring Index.md`

Everything numeric is `sys`'s: gauge, length, current, conductor count. The signal names on
the pins come from `icd.DATA_LINKS` (the protocol per link). Pin ORDER is a choice made here
and labelled ASSUMED (R-WIRE-1): it is what a harness drawing must freeze.

WHAT THIS IS NOT
----------------
Not a routed harness (no bend radii, no clamp stations, no service loops beyond `sys`'s
allowance) and not a connector selection: the families are `icd`'s choices. No shielding or
EMC plan (R-WIRE-2).
"""
import math
import os
import fischer26e_pd as pd
import fischer26e_sys as sysm
import fischer26e_icd as icd
import fischer26e_ardu as ardu
import fischer26e_loft as loft

G0 = pd.G0
MTOW = pd.MTOW
LISTING_W = 92
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out", "wire")
REV = "13"
from owner_line import OWNER_LINE, OWNER_LINE_SVG  # inventor + rights owner (rev 13c)


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


# ───────────────────────────────────────────── the runs, from sys
RUNS = [r for r in sysm.HARNESS if r["kind"] in ("power", "signal", "coax", "bus")]
RUN_DEFS = {r[0]: r for r in sysm.HARNESS_RUNS}          # name -> (name, a, b, kind, I, V, n_pwr, n_sig, n_coax)
STATIONS = sysm.STATIONS
NODE_LABEL = {"pack": "PACK 12S20P + BMS", "esc": "ESC", "pdu": "PDU (rails 48/24/12/5 V)", "starlink": "Starlink Mini",
              "gimbal": "MWIR turret", "jetson": "Jetson Orin Nano Super", "fc": "Cube Orange+", "mast_L": "mast pod L (MANET, C2 ant)",
              "mast_R": "mast pod R (MANET, C2 ant)", "dome": "dome mast", "ail_L": "aileron servo L", "ail_R": "aileron servo R",
              "elev": "elevator servo", "rud_L": "rudder servo L", "rud_R": "rudder servo R", "pitot": "pitot heat", "gnss": "GNSS CRPA",
              "rec": "recovery sequencer"}


def endpoints(run):
    """(a, b) node keys of a sized run, from the run definition it was sized from; the bus row is pack -> esc."""
    base = run["name"].split(" {V}")[0]
    for name, d in RUN_DEFS.items():
        if run["name"].startswith(name.split(" {V}")[0]):
            return d[1], d[2]
    if run["kind"] == "bus":
        return "pack", "esc"
    return None, None


EDGES = [(run, *endpoints(run)) for run in RUNS]
N_CONDUCTORS = sum(r["n_pwr"] + r["n_sig"] + r["n_coax"] for r in RUNS)
L_TOTAL_M = sum(r["L"] * max(1, r["n_pwr"] + r["n_sig"] + r["n_coax"]) for r in RUNS)
AWG_RANGE = (min(r["awg"] for r in RUNS if r["awg"]), max(r["awg"] for r in RUNS if r["awg"]))


# ───────────────────────────────────────────── signal names per run (from icd's links; pin order ASSUMED)
def signal_names(run):
    """The conductor list of one run: power pairs, then signal lines named from icd's protocol, then coax."""
    n = run["n_pwr"] + run["n_sig"] + run["n_coax"]
    name = run["name"]
    out = []
    if run["n_pwr"]:
        v = RUN_DEFS.get(name.split(" {V}")[0], (None,) * 6)[5] if name in RUN_DEFS else None
        out += [f"+V ({run['I']:.1f} A)", "RTN"] + [f"+V (par {i})" for i in range(run["n_pwr"] - 2)]
    sig = run["n_sig"]
    if sig:
        if "Ethernet" in name and sig >= 8:
            out += [f"ETH pair {p}{s}" for p in (1, 2, 3, 4) for s in ("+", "-")]
            sig -= 8
        if "CAN" in name and sig >= 2:
            out += ["CAN_H", "CAN_L"]
            sig -= 2
        if "serial" in name.lower() and sig >= 4:
            out += ["UART TX", "UART RX", "GND", "ESC PWM/DShot"]
            sig -= 4
        if "BMS" in name and "enable" in name.lower() and sig >= 3:
            out += ["BMS_EN", "I_SENSE", "GND"]
            sig -= 3
        if "heater" in name and sig >= 4:
            out += ["CAN_H", "CAN_L", "HEATER_EN", "GND"]
            sig -= 4
        if "servo" in name.lower() and sig >= 1:
            out += ["PWM"]
            sig -= 1
        if "recovery" in name.lower() and sig >= 4:
            out += ["RELEASE (aux 22)", "PILOT FIRE", "TOUCHDOWN", "GND"]
            sig -= 4
        if "mast pod" in name and sig >= 4:
            out += ["UART TX", "UART RX", "STEER", "GND"]
            sig -= 4
        if "gimbal" in name and sig > 0:
            out += ["CTRL TX", "CTRL RX", "TRIG", "GND"][:sig]
            sig = max(0, sig - 4)
        out += [f"SIG {i + 1}" for i in range(sig)]
    out += ["COAX centre + screen"] * run["n_coax"]
    return out[:n] if n else out


def connector_for(run):
    I = run["I"]
    if run["kind"] == "bus":
        return "XT90-S anti-spark (icd, ASSUMED)"
    if run["kind"] == "coax":
        return "SMA (ASSUMED)"
    if run["kind"] == "power" and I > 5.0:
        return "XT30 (icd, ASSUMED)"
    if run["kind"] == "power":
        return "Molex Micro-Fit 3.0 (icd, ASSUMED)"
    return "JST-GH (ASSUMED)"


# ───────────────────────────────────────────── SVG
class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []

    def line(self, p0, p1, sw=1.0, stroke="#000", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, closed=False, sw=1.0, stroke="#000", fill="none", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        tag = "polygon" if closed else "polyline"
        self.items.append(f'<{tag} points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"{d}/>')

    def rect(self, x, y, w, h, fill="#f4f6fa", stroke="#000", sw=1.0):
        self.items.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, p, s, size=11, anchor="start", bold=False, fill="#000"):
        s = s.replace("&", "&amp;").replace("<", "&lt;")
        w = ' font-weight="bold"' if bold else ""
        self.items.append(f'<text x="{p[0]:.1f}" y="{p[1]:.1f}" font-family="monospace" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{w}>{s}</text>')

    def svg(self, title):
        self.items.insert(0, f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="#fff"/>')
        self.text((20, 28), f"FISCHER 26E  {title}  REV {REV}  generated by fischer26e_wire.py", 15, bold=True)
        self.text((20, self.h - 24), OWNER_LINE, 10)
        self.text((20, self.h - 10), "TRL 2 analysis diagram; gauges, lengths and currents are sys.HARNESS; pin order ASSUMED (R-WIRE-1); no EMC plan (R-WIRE-2); all rights reserved", 10)
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n' + "\n".join(self.items) + "\n</svg>\n"


# schematic layout: columns by function
SCHEM_POS = {
    "pack": (120, 420), "esc": (120, 720), "pdu": (520, 420),
    "starlink": (980, 120), "gnss": (980, 200), "jetson": (980, 300), "fc": (980, 400), "gimbal": (980, 500), "dome": (980, 580),
    "mast_L": (980, 680), "mast_R": (980, 760), "pitot": (980, 860), "rec": (980, 940),
    "ail_L": (1420, 300), "ail_R": (1420, 380), "elev": (1420, 460), "rud_L": (1420, 540), "rud_R": (1420, 620),
}
BOX_W, BOX_H = 240, 44
STROKE = {"bus": 5.0, "power": 2.2, "signal": 1.0, "coax": 1.4}
COLOR = {"bus": "#b00", "power": "#c60", "signal": "#246", "coax": "#2a7"}
DASH = {"bus": None, "power": None, "signal": "5,3", "coax": "2,2"}


def schematic():
    sv = Svg(1700, 1020)
    for key, (x, y) in SCHEM_POS.items():
        sv.rect(x - BOX_W / 2, y - BOX_H / 2, BOX_W, BOX_H)
        sv.text((x, y + 4), NODE_LABEL[key], 11, anchor="middle", bold=True)
    # the rails inside the PDU
    rails = [(r, v) for r, (v, _e) in sysm.RAILS.items()]
    sv.text((520, 420 - BOX_H / 2 - 8), "rails: " + ", ".join(f"{r} {v:.0f} V" for r, v in rails), 10, anchor="middle")
    # jetson<->fc are co-located at the tray
    slot = {}
    MID = {k for k, (x, _y) in SCHEM_POS.items() if x == 980}
    RIGHT = {k for k, (x, _y) in SCHEM_POS.items() if x == 1420}
    for run, a, b in EDGES:
        if a is None or b is None:
            continue
        xa, ya = SCHEM_POS[a]
        xb, yb = SCHEM_POS[b]
        if a in MID and b in MID:                 # tray-to-tray signal runs: a channel to the right of the column
            ch = 1130 + 8 * slot.setdefault("midmid", 0)
            slot["midmid"] += 1
            p0, p1 = (xa + BOX_W / 2, ya), (xb + BOX_W / 2, yb)
            pts = [p0, (ch, ya), (ch, yb), p1]
        elif a == "pdu" and b in RIGHT:           # PDU to the servos: a channel between the columns
            ch = 1220 + 8 * slot.setdefault("pduright", 0)
            slot["pduright"] += 1
            p0, p1 = (xa + BOX_W / 2, ya + 10), (xb - BOX_W / 2, yb)
            pts = [p0, (760, ya + 10), (760, 40 + 0), (ch, 40), (ch, yb), p1]
        elif a == "pdu" and b in MID:             # PDU to the tray column
            ch = 752 + 4 * slot.setdefault("pdumid", 0)
            slot["pdumid"] += 1
            p0, p1 = (xa + BOX_W / 2, ya + 2 * slot["pdumid"] - 8), (xb - BOX_W / 2, yb + 2 * slot["pdumid"] - 8)
            pts = [p0, (ch, p0[1]), (ch, p1[1]), p1]
        elif a == "pack" and b == "pdu":
            k = slot.setdefault("packpdu", 0)
            slot["packpdu"] += 1
            pts = [(xa + BOX_W / 2, ya + 8 * k - 4), (xb - BOX_W / 2, yb + 8 * k - 4)]
        elif a == "pack" and b == "esc":
            k = slot.setdefault("packesc", 0)
            slot["packesc"] += 1
            pts = [(xa + 10 * k, ya + BOX_H / 2), (xb + 10 * k, yb - BOX_H / 2)]
        else:                                     # fc -> esc: down the left channel
            pts = [(xa - BOX_W / 2, ya + 14), (700, ya + 14), (700, yb), (xb + BOX_W / 2, yb)]
        sv.poly(pts, sw=STROKE[run["kind"]], stroke=COLOR[run["kind"]], dash=DASH[run["kind"]])
        lab = (f"AWG {run['awg']} " if run["awg"] else "") + f"{run['L']:.1f} m" + (f" {run['I']:.1f} A" if run["I"] else "") + \
              f" [{run['n_pwr']}p {run['n_sig']}s {run['n_coax']}c]"
        lp = pts[-1] if len(pts) == 2 else pts[-2]
        sv.text((lp[0] - 6 if a == "pdu" and b in RIGHT else pts[1][0] + 4, pts[-1][1] - 4), lab, 9, fill=COLOR[run["kind"]],
                anchor="end" if a == "pdu" and b in RIGHT else "start")
    # legend
    y = 60
    for kind in ("bus", "power", "signal", "coax"):
        sv.line((1380, y), (1440, y), sw=STROKE[kind], stroke=COLOR[kind], dash=DASH[kind])
        sv.text((1450, y + 4), kind + (" (pack -> ESC, install's AWG 4)" if kind == "bus" else ""), 10)
        y += 18
    sv.text((20, 60), f"{len(RUNS)} runs, {N_CONDUCTORS} conductors, {L_TOTAL_M:.0f} m of wire, AWG {AWG_RANGE[0]}..{AWG_RANGE[1]} + signal AWG {sysm.AWG_SIGNAL}; loom {sysm.HARNESS_LOOM_KG:.2f} kg, bus {sysm.HARNESS_BUS_KG:.2f} kg (sys)", 11)
    sv.text((20, 78), f"servo power at {sysm.SERVO_REMOTE_V:.0f} V distribution to a local {sysm.SERVO_V:.0f} V regulator at each servo (R-SYS-16); MAVLink2 signed on every command path (icd)", 11)
    return sv.svg("WIRE 01  ELECTRICAL SCHEMATIC")


def routing():
    sv = Svg(1700, 900)
    k = 320.0   # px per metre
    ox, oy = 60.0, 300.0     # side view: z up

    def S(x, z):
        return ox + x * k, oy - z * k
    pod = [(x, loft.POD.section(x)[2] + loft.POD.section(x)[1]) for x in [loft.POD.L * i / 120 for i in range(121)]]
    pod += [(x, max(loft.POD.z_belly, loft.POD.section(x)[2] - loft.POD.section(x)[1])) for x in [loft.POD.L * (120 - i) / 120 for i in range(121)]]
    sv.poly([S(x, z) for x, z in pod], closed=True, sw=0.8, stroke="#888", fill="#fafafa")
    sv.text((ox, oy - 0.3 * k), "SIDE (pod and booms; wing-mounted nodes shown at their x)", 10)
    for key, (x, y, z) in STATIONS.items():
        sv.rect(S(x, z)[0] - 4, S(x, z)[1] - 4, 8, 8, fill="#000")
        sv.text((S(x, z)[0] + 6, S(x, z)[1] - 6), key, 9)
    # plan view
    px, py = 60.0, 700.0

    def P(x, y):
        return px + x * k, py + y * k * 0.45     # y compressed to fit the span
    sv.text((px, py - 2.9 * k * 0.45 - 10), "PLAN (y compressed x0.45)", 10)
    sv.line(P(0, 0), P(loft.POD.L, 0), sw=0.8, stroke="#888")
    sv.line(P(pd.X_LE_ROOT, -pd.B_SPAN / 2), P(pd.X_LE_ROOT, pd.B_SPAN / 2), sw=0.8, stroke="#888")
    sv.line(P(pd.X_LE_ROOT + pd.C_ROOT, -pd.B_SPAN / 2), P(pd.X_LE_ROOT + pd.C_ROOT, pd.B_SPAN / 2), sw=0.8, stroke="#888")
    for side in (1, -1):
        sv.line(P(loft.X_BOOM_0, side * loft.Y_BOOM), P(loft.X_BOOM_1, side * loft.Y_BOOM), sw=0.8, stroke="#888")
    for key, (x, y, z) in STATIONS.items():
        sv.rect(P(x, y)[0] - 4, P(x, y)[1] - 4, 8, 8, fill="#000")
        sv.text((P(x, y)[0] + 6, P(x, y)[1] - 6), key, 9)
    for run, a, b in EDGES:
        if a is None or b is None:
            continue
        xa, ya, za = STATIONS[a]
        xb, yb, zb = STATIONS[b]
        sv.poly([S(xa, za), S(xb, za), S(xb, zb)], sw=STROKE[run["kind"]] * 0.7, stroke=COLOR[run["kind"]], dash=DASH[run["kind"]])
        sv.poly([P(xa, ya), P(xb, ya), P(xb, yb)], sw=STROKE[run["kind"]] * 0.7, stroke=COLOR[run["kind"]], dash=DASH[run["kind"]])
    sv.text((20, 60), f"routes are rectilinear (sys.ROUTE_FACTOR {sysm.ROUTE_FACTOR:g} x the Manhattan distance + {2 * sysm.SERVICE_LOOP_M:.2f} m of service loop per run); clamp stations and bend radii are not drawn (R-WIRE-3)", 11)
    return sv.svg("WIRE 02  HARNESS ROUTING ON THE AIRFRAME")


def pinouts_md():
    lines = [f"# Fischer 26E — connector pin-outs and wire list (revision {REV}, generated by fischer26e_wire.py)", "",
             OWNER_LINE, "",
             "Gauges, lengths, currents and conductor counts are `sys.HARNESS`; signal names follow `icd.DATA_LINKS`; connector "
             "families are `icd`'s ASSUMED choices (R-ICD-1); **pin order is ASSUMED here** (R-WIRE-1) and is what the harness "
             "drawing must freeze. Pin 1 is the key side.", "",
             f"| run | from | to | kind | AWG | length m | current A | conductors | connector (both ends unless stated) |",
             "|---|---|---|---|---:|---:|---:|---:|---|"]
    for run, a, b in EDGES:
        if a is None:
            continue
        n = run["n_pwr"] + run["n_sig"] + run["n_coax"]
        lines.append(f"| {run['name']} | {a} | {b} | {run['kind']} | {run['awg'] if run['awg'] else sysm.AWG_SIGNAL} | {run['L']:.2f} | {run['I']:.1f} | {n} | {connector_for(run)} |")
    lines += ["", "## Pin-outs", ""]
    for run, a, b in EDGES:
        if a is None:
            continue
        names = signal_names(run)
        if not names:
            continue
        lines.append(f"### {run['name']}  ({a} → {b}; {connector_for(run)})")
        lines.append("| pin | conductor | AWG |")
        lines.append("|---:|---|---:|")
        for i, nm in enumerate(names, 1):
            awg = run["awg"] if (run["awg"] and i <= run["n_pwr"]) else (sysm.AWG_SIGNAL if "COAX" not in nm else "coax")
            lines.append(f"| {i} | {nm} | {awg} |")
        lines.append("")
    lines += ["## Servo channel map (ardu)", "", "| output | function | SERVOn_FUNCTION |", "|---|---|---:|"]
    pm = dict((p[0], p[1]) for p in ardu.PARAMS)
    for i, fn in enumerate(("left aileron", "elevator", "pusher ESC", "left fin rudder", "right aileron", "right fin rudder", "recovery sequencer"), 1):
        lines.append(f"| SERVO{i} | {fn} | {pm.get(f'SERVO{i}_FUNCTION', '')} |")
    lines += ["", f"Totals: {len([e for e in EDGES if e[1]])} runs, {N_CONDUCTORS} conductors, {L_TOTAL_M:.0f} m of wire; loom {sysm.HARNESS_LOOM_KG:.3f} kg + bus {sysm.HARNESS_BUS_KG:.3f} kg (sys).", "",
              "Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved. (the package's licence line; see Fischer26E - Ownership, Licence and Export Control.md)."]
    return "\n".join(lines) + "\n"


OUTPUT_FILES = ("Fischer26E - WIRE-01 Schematic.svg", "Fischer26E - WIRE-02 Routing.svg", "Fischer26E - WIRE-03 Pin-outs.md", "Fischer26E - Wiring Index.md")


def write_outputs():
    os.makedirs(OUT_DIR, exist_ok=True)
    texts = (schematic(), routing(), pinouts_md(),
             f"# Fischer 26E — wiring set index (rev {REV})\n\n{OWNER_LINE}\n\n" +
             "\n".join(f"* `{n}`" for n in OUTPUT_FILES[:3]) + "\n\nGenerated by `fischer26e_wire.py` from `sys.HARNESS`, `sys.STATIONS`, `icd.DATA_LINKS`, `ardu.PARAMS`.\n")
    for name, text in zip(OUTPUT_FILES, texts):
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
            f.write(text)


REQUIREMENTS = [
    ("R-WIRE-1", "programme", "Freeze the pin order of every connector (ASSUMED here) in a released harness drawing; the "
                              "wire list of 26E-WIRE-03 is its input."),
    ("R-WIRE-2", "sys/programme", "An EMC plan: screened pairs for every signal run that shares a loom with the AWG 4 bus or "
                                  "a servo power run; the MANET and C2 coax routed clear of the ESC; bonding of the carbon "
                                  "shell; a bench emissions and susceptibility check before the compass swing (ATP-49)."),
    ("R-WIRE-3", "programme", "Clamp stations, bend radii and service loops on the routing drawing; sys's routing factor is "
                              "a length allowance, not a route."),
]

ASSUMPTIONS = [
    ("pin order and signal naming per run", "from icd's protocols; a choice, R-WIRE-1"),
    ("connector per run by current class", "icd's families: XT90-S bus, XT30 > 5 A, Micro-Fit below, JST-GH signal, SMA coax"),
    ("schematic and routing layout", "presentation; routes rectilinear as sys sizes them"),
]


def report():
    _hdr("0. SUMMARY — the wiring set")
    print(f"  {len([e for e in EDGES if e[1]])} runs from sys.HARNESS drawn, {N_CONDUCTORS} conductors, {L_TOTAL_M:.0f} m of wire, "
          f"AWG {AWG_RANGE[0]}..{AWG_RANGE[1]} power + AWG {sysm.AWG_SIGNAL} signal; loom {sysm.HARNESS_LOOM_KG:.3f} kg, bus {sysm.HARNESS_BUS_KG:.3f} kg")
    _hdr("1. RUNS")
    for run, a, b in EDGES:
        if a:
            print(f"  {run['name'][:50]:50s} {a:>7s} -> {b:<7s} {run['kind']:7s} AWG {str(run['awg'] or sysm.AWG_SIGNAL):>3s} {run['L']:5.2f} m {run['I']:5.1f} A")
    _hdr("2. OUTPUTS")
    for n in OUTPUT_FILES:
        print(f"  out/wire/{n}")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(all(a in STATIONS and b in STATIONS for _r, a, b in EDGES if a), "every run's ends are sys stations")
    ok(sum(1 for _r, a, _b in EDGES if a is None) == 0, "every sized run resolved to a definition")
    ok(all(a in SCHEM_POS and b in SCHEM_POS for _r, a, b in EDGES), "every node is placed on the schematic")
    ok(all(sysm.AWG_MIN_BUS <= r["awg"] <= sysm.AWG_MAX for r in RUNS if r["awg"]), "gauges inside sys's range")
    for run, _a, _b in EDGES:
        names = signal_names(run)
        ok(len(names) == run["n_pwr"] + run["n_sig"] + run["n_coax"], f"conductor names match the count: {run['name']}")
    for text in (schematic(), routing()):
        ok(text.startswith("<svg") and text.rstrip().endswith("</svg>") and "nan" not in text, "well-formed SVG")
    ok(pinouts_md().count("### ") == len([e for e in EDGES if signal_names(e[0])]), "a pin-out table per run")
    ok(abs(sum(r["L"] for r in RUNS) - sum(r["L"] for r in sysm.HARNESS if r["kind"] != "regulator")) < 1e-9, "lengths are sys's")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `wire`: THE WIRING DIAGRAM AND THE PIN-OUTS (revision 12)")
    report()
    write_outputs()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        print(f"  {t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
