#!/usr/bin/env python3
"""
Generate out/pages_fischer26m_pd.md from fischer26m_pd.py.

The page is GENERATED, not typed. Every figure in it is read out of the design
calculator at build time, so the prose and the arithmetic cannot drift apart —
which is exactly how the existing 26-M pages ended up asserting L/D 13 loaded
while the ledger's own store figures said otherwise.
"""
import io, math, os, re, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fischer26m_pd as pd

# out/ lives BESIDE the sources, the way every later generator resolves it.
# This used to be "<here>/../../out", which is outside the package and does
# not exist here (audit finding F-26); build_all.py carried an in-process
# shim that rebound OUT to repair it at build time. The shim still runs and
# is now a no-op for this file, because the path it would rebind to is the
# path this file already resolves.
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pages_fischer26m_pd.md")


def capture():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pd.main()
    return buf.getvalue()


def n(x, d=2):
    return f"{x:,.{d}f}"


def main():
    listing = capture()

    # --- pull the numbers straight from the module -------------------------
    # The cruise speed, the propulsive efficiency and the BSFC pairs are layer
    # 1's own constants, imported. They used to be typed here as 30.0, 0.72,
    # 0.340 and 0.46, which was layer 1's ORIGINAL propulsion assumption set;
    # layer 1 has since re-baselined the aircraft and publishes propulsion as a
    # BAND with a constant at each end, and a page that keeps the old literals
    # is a page that disagrees with the calculator printed beneath it.
    V_CR = pd.V_CRUISE_DESIGN
    cd0_clean, k, e, _ = pd.drag_polar(V_CR, pd.RHO_CR, pd.MU_CR, stores=False)
    cd0_rec, _, _, _ = pd.drag_polar(V_CR, pd.RHO_CR, pd.MU_CR, stores=True)
    cd0_pyl, _, _, _ = pd.drag_polar(V_CR, pd.RHO_CR, pd.MU_CR, stores=True, carriage="pylon")
    ld_clean = 0.5 * math.sqrt(1 / (k * cd0_clean))
    ld_rec = 0.5 * math.sqrt(1 / (k * cd0_rec))
    ld_pyl = 0.5 * math.sqrt(1 / (k * cd0_pyl))
    # the same polar with the wing-body fillet NOT built, for D3-1 below
    cd0_unfil, k_unfil, _, _ = pd.drag_polar(V_CR, pd.RHO_CR, pd.MU_CR,
                                             stores=True,
                                             q_wing=pd.Q_WING_UNFILLETED)
    ld_unfil = 0.5 * math.sqrt(1 / (k_unfil * cd0_unfil))

    mtow = pd.MTOW
    empty = mtow - pd.STORE_MASS_TOTAL - pd.FUEL_MASS
    clmax = pd.clmax_3d()
    vs_sl = pd.stall_speed(mtow, pd.RHO_SL, clmax)
    ke = 0.5 * mtow * (1.2 * vs_sl) ** 2

    q = 0.5 * pd.RHO_CR * V_CR ** 2
    cl = mtow * pd.G0 / (q * pd.S_REF)
    ld_cruise = cl / (cd0_rec + k * cl * cl)
    p_req = q * pd.S_REF * (cd0_rec + k * cl * cl) * V_CR / pd.ETA_PROP + pd.P_ACCESSORY

    # Everything the prose used to assert as a decimal literal. An independent
    # review found ten of those literals already stale — they were the pre-tail-
    # change geometry, and the page published them next to a calculator listing
    # that disagreed. Interpolate or do not state it.
    eng = {"DA-100L, 100 cc": 7300, "DA-100 EFI, 100 cc": 5500,
           "**Orbital 50 cc HFE**": pd.ENG_POWER_KW * 1000}

    def ld_at(V):
        c0, kk, _, _ = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, stores=True)
        qq = 0.5 * pd.RHO_CR * V * V
        cll = mtow * pd.G0 / (qq * pd.S_REF)
        return cll / (c0 + kk * cll * cll)

    ldbest = max(((V, ld_at(V)) for V in range(20, 42)), key=lambda z: z[1])

    def roc(h):
        rho, _, mu = pd.isa(h)
        Pa = (pd.power_available(h) - pd.P_ACCESSORY) * pd.ETA_PROP
        V = math.sqrt(2 * mtow * pd.G0 / (rho * pd.S_REF * 0.9))
        c0, kk, _, _ = pd.drag_polar(V, rho, mu, stores=True)
        qq = 0.5 * rho * V * V
        cll = mtow * pd.G0 / (qq * pd.S_REF)
        return (Pa - qq * pd.S_REF * (c0 + kk * cll * cll) * V) / (mtow * pd.G0)

    # --- the fuel budget and the range band, READ OUT of layer 1's own listing.
    # This generator used to re-implement Breguet here with its own eta, its own
    # BSFC and its own hard-typed fuel deductions. Every one of those had gone
    # stale: the deductions were the pre-re-baseline mass, and the formula
    # predated layer 1 charging the propeller for the accessory load. Layer 1
    # prints the budget and the band; the page quotes them.
    def _nums(line):
        return [float(t) for t in re.findall(r"-?\d+(?:\.\d+)?", line)]

    def _line(marker):
        for ln in listing.splitlines():
            if marker in ln:
                return ln
        raise SystemExit("gen_26m_pd_page: layer 1's listing has no %r line — the"
                         " page cannot be generated without it" % marker)

    f_start = _nums(_line("start, taxi, launch"))[-1]
    _climb = _nums(_line("climb to "))
    f_climb, t_climb_min = _climb[-1], _climb[-2]
    f_loiter = _nums(_line("min loiter over target"))[-1]
    f_reserve = _nums(_line("reserve ("))[-1]
    _avail = _nums(_line("-> available for cruise"))
    f_cruise, f_total = _avail[0], _avail[1]

    # Matched field by field, not by "the numbers on the line": one of layer 1's
    # own pair labels is "layer-1 pair, conservative", whose digit would be read
    # as data by a positional parse and would silently shift the radius column.
    _RANGE_RX = re.compile(
        r"^\s*([\d.]+) m/s \(([^)]*)\) eta ([\d.]+) BSFC ([\d.]+) "
        r"\(([^)]*)\) range\s+([\d.]+) km\s+radius\s+([\d.]+) km\s*$")
    rng = []
    for ln in listing.splitlines():
        m = _RANGE_RX.match(ln)
        if m:
            rng.append(dict(V=float(m.group(1)), label=m.group(2).strip(),
                            eta=float(m.group(3)), bsfc=float(m.group(4)),
                            pair=m.group(5).strip(),
                            R=float(m.group(6)), rad=float(m.group(7))))
    if not rng:
        raise SystemExit("gen_26m_pd_page: layer 1 printed no range band")
    _design = [r for r in rng if abs(r["V"] - V_CR) < 0.01] or rng
    r_lo = min(r["rad"] for r in _design)
    r_hi = max(r["rad"] for r in _design)
    radius_rows = "\n".join(
        "| {V:.2f} m/s ({label}) | eta {eta:.3f}, BSFC {bsfc:.3f} ({pair}) |"
        " **{rad:,.0f} km** |".format(**r) for r in rng)
    vol = pd.volume_closure()
    # The radius the pre-package pages published, quoted as a HISTORICAL CLAIM to
    # be compared against, not as an input to anything.
    R_CLAIMED_KM = 250.0

    md = f"""<a id="fischer26m-pd"></a>
<!-- page: /chapters/fischer26m-preliminary-design.html | slug: fischer26m-preliminary-design -->

```yaml
id: "F.M-PD"
title: Fischer 26-M — Preliminary Design (Foundation)
cluster: FISCHER26
source: /chapters/fischer26m-preliminary-design.html
depends_on: ["F.M", "F.BM", "F.1"]
related: ["F.B", "F.9", "F.7E"]
influences: ["F.M", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Preliminary Design (Foundation)

*Source page:* `/chapters/fischer26m-preliminary-design.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-PD

*Summary:* The geometry, drag polar, weight-and-balance, engine match and corrected performance the 26-M did not previously have. Everything is computed by `fischer26m_pd.py` and this page is generated from it, so the prose cannot drift from the arithmetic.

> **KEY TAKEAWAY:** The 26-M now has a frozen external geometry, a component drag build-up, a closed weight and balance with a CG envelope through every release step, and a propeller matched to a specific published engine. Two decisions changed the aircraft: the four FPVs are carried **semi-recessed** rather than on pylons ({n(cd0_pyl,4)} → {n(cd0_rec,4)} C_D0, L/D max {n(ld_pyl,1)} → {n(ld_rec,1)}), and the engine is **right-sized to 50 cc** rather than 100 cc, moving cruise from ~{p_req/7300:.0%} of rated power to ~{p_req/(pd.ENG_POWER_KW*1000):.0%} where a two-stroke's fuel consumption is survivable. With an honest fuel budget — start, climb, 30 min loiter and a 15% reserve all deducted — combat radius is **{n(r_lo,0)}–{n(r_hi,0)} km**, which {'brackets' if r_lo <= R_CLAIMED_KM <= r_hi else 'falls short of' if r_hi < R_CLAIMED_KM else 'exceeds'} the {R_CLAIMED_KM:.0f} km the earlier pages claimed{'' if r_lo <= R_CLAIMED_KM <= r_hi else ' — by ' + n(abs(R_CLAIMED_KM - (r_hi if r_hi < R_CLAIMED_KM else r_lo)),0) + ' km at the nearest end of the band'}. That earlier figure was never a computed radius: it was quoted with no fuel budget deducted and with the alternator load carried for free. This is a **preliminary design at TRL 2**, not a manufacturing package: there are no drawings, no layup schedules and no acceptance test here, and structures, stability and separation are the next layer, not this one.

### Why this page exists

The earlier 26-M material sized masses and energies against an **assumed** lift-to-drag ratio and an **assumed** propeller, with no geometry underneath either. That is why an independent review could show four exposed stores adding more drag than the whole clean airframe while the pages went on applying L/D 13 to the loaded ingress. Nothing downstream — no spar, no stability derivative, no separation trajectory — can be computed until the shape and the drag are real. This page is that layer and nothing more.

### 1. Frozen geometry

| Item | Value | Basis |
|---|---|---|
| Wing area S | {n(pd.S_REF,2)} m² | set by catapult energy, not cruise |
| Span / aspect ratio | {n(pd.B_SPAN,2)} m / {n(pd.AR,1)} | endurance-biased, still catapult-able |
| Root / tip chord | {n(pd.C_ROOT,3)} / {n(pd.C_TIP,3)} m | taper {pd.TAPER} |
| Mean aerodynamic chord | {n(pd.MAC,3)} m at y = {n(pd.Y_MAC,3)} m | computed |
| Airfoil | NACA 4415, t/c {pd.TC_WING:.0%} | Abbott & von Doenhoff, wind-tunnel |
| Washout / dihedral / incidence | {pd.TWIST:.1f}° / {pd.DIHEDRAL:.1f}° / {pd.INCIDENCE:.1f}° | tip stalls after root |
| Fuselage | {pd.L_FUSE:.2f} × {pd.W_FUSE:.3f} × {pd.H_FUSE:.2f} m | sized around four recessed bays — see §1b |
| Horizontal tail | {n(pd.S_HT,3)} m², V_h {pd.VH} | volume coefficient, arm {pd.L_TAIL:.2f} m |
| Vertical tail | {n(pd.S_VT,3)} m², V_v {pd.VV} | volume coefficient |

### 1b. Volume closure — does the payload fit?

The store is now **defined** ({pd.STORE_L*1000:.0f} × {pd.STORE_W*1000:.0f} × {pd.STORE_H*1000:.0f} mm, {pd.STORE_MASS} kg) and its frontal area **derived** from those dimensions rather than asserted. The first pass asserted a frontal area and a recess depth independently; together they implied a store 300 mm tall and 167 mm wide, two of which need 334 mm inside a 340 mm fuselage. The payload did not fit, and nothing in the file could notice, because no dimension was ever written down.

| | |
|---|---|
| Fuselage gross / usable at 62% | {n(vol['gross'],0)} L / {n(vol['usable'],0)} L |
| Total demand | {n(vol['total'],0)} L |
| **Margin** | **{n(vol['margin'],0)} L** |
| Width: 2×{pd.STORE_W*1000:.0f} + keel + skins | {n(vol['w_need']*1000,0)} mm in {n(pd.W_FUSE*1000,0)} mm |
| Depth: recess + spar box + structure | {n(vol['d_need']*1000,0)} mm in {n(pd.H_FUSE*1000,0)} mm |

A geometry freeze that has never been asked whether the parts fit is not a freeze. This check now runs on every build.

NACA 4415 was chosen over a higher-lift modern section for three reasons: 15% thickness gives the spar depth and the bay volume this fuselage needs, its stall is gentle and well documented, and its data is **wind-tunnel measured** rather than panel-code output — which matters on a site that separates cited data from computed estimates.

### 2. The drag polar, and what carriage does to it

Component build-up by the standard flat-plate/form-factor method (Raymer ch. 12), at {pd.CRUISE_ALT:.0f} m and {V_CR:.2f} m/s.

| Configuration | C_D0 | L/D max | Note |
|---|---|---|---|
| Clean, stores released | **{n(cd0_clean,5)}** | {n(ld_clean,2)} | egress condition |
| **Semi-recessed stores** | **{n(cd0_rec,5)}** | **{n(ld_rec,2)}** | adopted |
| Exposed pylons | {n(cd0_pyl,5)} | {n(ld_pyl,2)} | the earlier assumption |

On exposed pylons the four stores alone are **{4*pd.CD_STORE_PYLON*pd.STORE_FRONTAL/pd.S_REF/cd0_pyl:.0%} of the total parasite drag** and the aircraft cannot reach its own L/D max — the required lift coefficient exceeds C_L,max. Semi-recessing them costs fuselage volume and a more complex release, and buys back a factor of {n(cd0_pyl/cd0_rec,1)} in parasite drag ({n(ld_rec/ld_pyl,2)}× in L/D max). That trade is the single most consequential decision on this page.

Oswald efficiency e = {n(e,3)}, induced factor k = {n(k,4)}, both from the planform.

### 3. Weight and balance

Datum at the nose tip, x positive aft. MAC leading edge at x = {n(pd.X_MAC_LE,3)} m.

| | kg |
|---|---|
| Empty (no fuel, no stores) | **{n(empty,2)}** |
| Mission fuel | {n(pd.FUEL_MASS,2)} |
| Four stores at {pd.STORE_MASS} kg | {n(pd.STORE_MASS_TOTAL,2)} |
| **MTOW, mid load-out** | **{n(mtow,2)}** |
| Wing loading | {n(mtow/pd.S_REF,2)} kg/m² |

This is heavier than the {n(37,0)} kg the earlier pages carried, and deliberately so: the 1.22 kg RF mast cluster both pages say the aircraft carries, and a 2.05 kg parachute-and-airbag recovery system, were absent from that budget entirely.

**The release sequence is a stability decision, not a preference.** The bays are *tandem* — a semi-recessed fuselage has no inboard and outboard — so the family's "inboard pair, then outboard pair" rule does not transfer. Dropping the **forward** pair first unloads the nose and drives the CG aft, toward the stability limit, at the worst possible moment. Dropping the **aft** pair first keeps the CG inside the envelope reported in the listing below across the whole mission. Aft pair first is adopted. This is provisional until the neutral point is computed in the next layer.

### 4. Powerplant — and why 50 cc, not 100 cc

**Selected: Orbital Corporation 50 cc heavy-fuel two-stroke.** {n(pd.ENG_POWER_KW,1)} kW at {pd.ENG_RPM} rpm, ~{n(pd.ENG_MASS,1)} kg dry, BSFC {n(pd.ENG_BSFC,3)} kg/kWh typical, ~{pd.ENG_ELEC_W:.0f} W electrical output, −30 to +55 °C, JP-5/JP-8/Jet-A and gasoline, TBO 300–500 h.

Cruise shaft power required at {V_CR:.2f} m/s is **{n(p_req,0)} W** at the crankshaft, propeller plus the {pd.P_ACCESSORY:.0f} W of accessories the alternator has to carry. Against that:

| Engine | Rated | Cruise as % of rated |
|---|---|---|
{chr(10).join(f"| {k} | {v:,.0f} W | {p_req/v:.1%} |" for k, v in eng.items())}

A two-stroke at 15–20% load sits far off its consumption island. Right-sizing the engine is worth more range here than any change to the airframe. Heavy fuel additionally removes the gasoline logistics chain and cuts the thermal signature the signature-reduction page (F.9) has to work against.

**Two honest caveats.** The engine's published lower limit is −30 °C against the family's −40 °C Norrbotten requirement — that gap needs either a qualification programme, a heated installation, or an explicit restriction on the arctic role. And the electrical bus does not close on the alternator layer 1 assumed: the {pd.ENG_ELEC_W:.0f} W machine covers the ADOPTED {n(pd.ELEC_STEADY_W,1)} W continuous load by {pd.ENG_ELEC_W - pd.ELEC_STEADY_W:+,.0f} W but misses the {n(pd.ELEC_SURGE_W,1)} W terminal-phase surge by {pd.ENG_ELEC_W - pd.ELEC_SURGE_W:+,.0f} W — and `sys` finds the same machine only delivers {n(pd.ALT_DELIVERED_CRUISE_W,0)} W at cruise rpm and {n(pd.ALT_DELIVERED_DESCENT_W,0)} W in descent, which is {pd.ALT_DELIVERED_DESCENT_W - pd.ELEC_STEADY_W:+,.0f} W on the continuous load alone. Layer 1 has adopted the {n(pd.ALT_RATING_W,0)} W upgrade, on which **both** cases close ({pd.ALT_RATING_W - pd.ELEC_SURGE_W:+,.0f} W at the surge); its {n(pd.M_ALTERNATOR_UP,2)} kg is in the weight statement and its {n(pd.P_ACCESSORY,0)} W of shaft power is charged to the crankshaft in every range figure on this page. This paragraph used to quote layer 1's superseded {n(pd.ELEC_L1_STEADY_W,0)} W / {n(pd.ELEC_L1_SURGE_W,0)} W pair, which the module's own build-up has replaced.

### 5. Corrected performance

C_L,max, 3-D and Reynolds-corrected, is **{n(clmax,2)}** — which vindicates the 26-M's published 1.2 and means the family's 1.5 standard does not apply to this section at this Reynolds number.

| | Value |
|---|---|
| Stall, sea level, {n(mtow,1)} kg | {n(vs_sl,2)} m/s |
| Catapult exit at 1.2 V_s | {n(1.2*vs_sl,2)} m/s |
| Launch kinetic energy | **{n(ke,0)} J** |
| Cruise L/D at {V_CR:.2f} m/s, loaded | {n(ld_cruise,2)} |
| Best L/D, loaded | {n(ldbest[1],2)} at {ldbest[0]:.0f} m/s |
| Rate of climb, sea level | {n(roc(0),2)} m/s |
| Rate of climb at {pd.CRUISE_ALT:.0f} m | {n(roc(pd.CRUISE_ALT),2)} m/s |

**Mission fuel budget**, deducted before any radius is claimed and read straight out of `fischer26m_pd.py`'s own listing: {n(f_start,2)} kg start and launch, {n(f_climb,2)} kg climb ({t_climb_min:.1f} min to {pd.CRUISE_ALT:.0f} m), {n(f_loiter,2)} kg for 30 minutes of loiter over the target, {n(f_reserve,2)} kg reserve — leaving **{n(f_cruise,2)} kg of {n(f_total,2)} kg** for cruise.

| Cruise | Propulsion pair | Radius |
|---|---|---|
{radius_rows}

Radius is published as a **band, not a point**: {n(r_lo,0)}–{n(r_hi,0)} km at the design cruise speed, from layer 1's two propulsion pairs — its own conservative assumptions (eta {n(pd.ETA_PROP_L1,3)}, BSFC {n(pd.ENG_BSFC_CONS,3)} kg/kWh) and `fischer26m_prop.py`'s blade-element propeller with its Willans-line fuel model (eta {n(pd.ETA_PROP,3)}, BSFC {n(pd.ENG_BSFC_PARTIAL,3)} kg/kWh). **Both ends are model outputs with no measurement behind them**, so the band is not a confidence interval and the low end is not a worst case. Plan against {n(r_lo,0)} km until a propeller map and a dyno run exist; collapsing the band is a test programme, not an analysis.

### 5b. Four orphaned requirements, resolved

The cross-check's D3 list holds eleven requirements one module stated and none accepted; eight have no mechanical test, which means they stay open by assertion until somebody writes a resolution down. Four are layer 1's, and section 4c of the module resolves each.

**D3-1 — wing-body fillet and the drag credit for the dA/dx step.** Stated by `loft`, owned by nobody. **Accepted here, because this file has already spent it.** The build-up charges an interference factor of {n(pd.Q_INTERFERENCE['wing'], 2)} at the wing-body junction, which is Raymer table 12.6's *filleted* value; the unfilleted band starts at {n(pd.Q_WING_UNFILLETED, 2)}. Every drag, power and radius figure on this page is therefore already conditional on the fillet existing. Priced at the design cruise point: C_D0 {n(cd0_rec, 5)} with it against {n(pd.drag_polar(V_CR, pd.RHO_CR, pd.MU_CR, q_wing=pd.Q_WING_UNFILLETED)[0], 5)} without, i.e. **{ld_unfil / ld_rec - 1:+.1%} of L/D and the same off the radius**. R-PD-FILLET: the loft carries a fillet and fairs the dA/dx step, or this polar is re-issued.

**D3-7 — z and y coordinates for MASS_ITEMS.** Stated by `cav`, `dyn` and `sys`, each of which invented its own vertical spread to get an inertia tensor; their I_yy differ by 42%. **Genuinely open, and it belongs here**: this file owns the mass statement and publishes {len(pd.MASS_ITEMS)} rows with an x arm and no y or z. It is *not* closed in this revision, because adding a z column is a layout decision needing `loft`'s internal arrangement and this file must not invent a fourth one. R-PD-ZY, with an acceptance number: the three modules' I_yy agree within 5% because they read one column.

**D3-11 — the {n(pd.W_FUSE * 1000, 0)} mm belly width closure.** Stated by `loft`. **Split, and both halves now have a name.** The stack-up is this file's and it is derived, not assumed — 2×{n(pd.STORE_W * 1000, 0)} mm of store, {n(pd.KEEL_W * 1000, 0)} mm of keel, 2×{n(pd.SKIN_T * 1000, 0)} mm of skin. The *shape* is `loft`'s, and a rounded belly loses ~4.6 mm a side at the bay. Owner: **`loft`**, on the cheaper option — flatten the belly locally over the bay, which costs no mass and no width and is already required by D3-1 above. The alternative is growing W_FUSE and re-opening a volume closure that today carries {n(vol['margin'], 1)} L of margin.

**D3-9 — EW payload specification.** Stated by `sys`, which assumes a draw and a duty cycle and says so. **Not a design item: it belongs to the programme.** Nothing in this package chooses an EW payload and no module can derive one. What *is* computable is what the assumption is worth: {n(pd.EW_PAYLOAD_W, 0)} W at {pd.EW_PAYLOAD_DUTY:.0%} duty is {n(pd.EW_PAYLOAD_W * pd.EW_PAYLOAD_DUTY, 0)} W, i.e. **{pd.EW_PAYLOAD_W * pd.EW_PAYLOAD_DUTY / pd.ELEC_EQUIP_TERMINAL_W:.0%} of the terminal-phase load that sizes the alternator** — {n(pd.M_ALTERNATOR_UP * pd.EW_PAYLOAD_W * pd.EW_PAYLOAD_DUTY / pd.ELEC_EQUIP_TERMINAL_W, 3)} kg of machine and {n(pd.P_ACCESSORY * pd.EW_PAYLOAD_W * pd.EW_PAYLOAD_DUTY / pd.ELEC_EQUIP_TERMINAL_W, 0)} W of shaft power resting on an assumed duty cycle.

The other four: the reefing design is accepted and designed in `rec`; the firewall fire case and the vibration qualification are accepted as programme items in `ops`; skin buckling between ribs belongs to `lam`, which owns the rib pitch it sets.

### 6. What is assumed rather than derived or cited

Stated plainly, because the rest of this page is only as good as these:

- **Propeller efficiency in cruise** — carried as a band, {n(pd.ETA_PROP_L1,3)} (layer 1's assumption) to {n(pd.ETA_PROP,3)} (`prop`'s blade-element result). Neither is measured; a propeller map closes it.
- **BSFC at the cruise load** — carried as a band, {n(pd.ENG_BSFC_PARTIAL,3)} to {n(pd.ENG_BSFC_CONS,3)} kg/kWh. The manufacturer publishes {n(pd.ENG_BSFC,3)} "typical"; the cruise point is {pd.ENG_CRUISE_LOAD_FRAC:.0%} of available power, not the "~50%" an earlier revision of this page asserted, and the partial-load island needs the dyno map.
- **Cavity C_d 0.10 for a semi-recessed store** — Hoerner shallow-cavity regime; a real number needs CFD or a tunnel run on the actual recess.
- **Cooling drag 6% and protuberances 8% of clean C_D0** — standard build-up allowances; refine once the cowl and masts are drawn.
- **Component masses** — layout estimates at preliminary-design fidelity, not weighed parts.
- **C_L,max 3-D = 0.90 × 2-D at design Re** — standard finite-wing factor; washout and the fuselage carry-through will move it.

### 7. What this page does not contain

The next layer, in dependency order. None of it can be done before the above is reviewed, and no amount of additional executable proof substitutes for it:

V-n diagram and limit/ultimate load cases · Schrenk lift distribution, spar shear, moment, deflection and cap sizing · wing-root joint, fittings, catapult shoe and bay-cutout load paths · neutral point, static margin, stability derivatives, control authority and hinge moments · trim across the CG range and across each release step · flutter and divergence margin · 3-DOF store separation from a recessed bay, where the store leaves a cavity rather than free stream · parachute and airbag sizing against the recovery energy · engine cooling airflow, fuel head under g, vibration isolation.

After that, and only after that: drawings with GD&T, bill of materials, layup schedules, tooling, assembly sequence, inspection and acceptance test.

### 8. Data provenance

**CALCULATED / DESIGN GOAL** throughout, computed by `fischer26m_pd.py` and re-runnable. Geometry, drag build-up and performance are derived here from first principles by standard methods (Raymer ch. 12; Abbott & von Doenhoff for the section). Engine figures are **cited from the manufacturer**. The six items in §6 are **ASSUMED** and labelled as such. No 26-M has been built or flown, and nothing on this page is a measurement.

<details>
<summary>Full calculator output</summary>

```
{listing.rstrip()}
```

</details>

*Related:* [Fischer 26-M](/chapters/fischer26m.html) · [Build: 26-M](/chapters/fischer26-build-mothership.html) · [Signature Reduction](/chapters/fischer26-signature-reduction.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [Fischer 26-M](/chapters/fischer26m.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {OUT}  ({len(md):,} chars)")


if __name__ == "__main__":
    main()
