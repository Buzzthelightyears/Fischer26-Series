#!/usr/bin/env python3
"""
PROPOSED CLAIMS for provable_claims.py — the relay-only airframe (fischer26e_ro.py)
===================================================================================

DRAFT for the lead to merge; provable_claims.py is NOT edited. Everything here imports ONLY
fischer26e_pd and fischer26e_sd (lazily, through _pd() / _sd()), as the ledger requires, and is a
SECOND IMPLEMENTATION of what fischer26e_ro.py computes: its own mission-energy loop, its own
weight statement summed row by row, its own CG shift, its own sortie arithmetic. It does not call
pd.size_design, pd.mission_energy, pd._mass_rows or pd.mass_items, and it does not execute any pd
section. The turret leaves by calling pd.drag_polar(gimbal=False, ...) and by omitting the row.

HOW TO MERGE
  1. Append the helper functions below (everything from "# ---- helpers" to "# ---- claims") to the
     helpers section of provable_claims.py, using its existing _pd() (the helper here is identical).
  2. Append the Claim(...) entries of RO_CLAIMS to CLAIMS (category "Fischer 26E / relay-only airframe (rev 6)").
  3. Add the six names in SNAPSHOTS below to nothing: every snapshot literal is declared in the
     claim's `snapshot_of`, so `--snapshots` lists them for the next re-baseline.

Run alone:  python3 PROPOSED_CLAIMS.py            (prints each claim and its verdict; exit 1 on a failure)

Literals quoted from layer-3 modules (declared in snapshot_of):
  sys.RAILS_BASE['24V'] efficiency 0.94 (camera path through the 24 V converter)
  sys.RADIO_TIERS radio masses and draws (A 0.165 kg, 8 W; B1 0.258 kg, 24 W)
  env.ENV_MASS_ROWS turret heater rows 0.02 + 0.03 kg
  ops 10 min handover and the 10.5 kJ family rail (CITED there)
  mfg first-unit bands (price claims only)
"""
import math
import sys

sys.path.insert(0, ".")
from provable_claims import Claim            # noqa: E402  (in the merged file this import is not needed)


def _pd():
    import fischer26e_pd
    return fischer26e_pd


# ---- helpers ---------------------------------------------------------------------------------
E26_RO_ETA_24V = 0.94            # sys RAILS_BASE['24V'] efficiency (quoted)
E26_RO_CAMERA_LOADS_W = 40.0     # W: 25 cryocooler + 5 gimbal electronics + 10 stabilisation motors (pd.HOTEL_ITEMS)
E26_RO_TURRET_HEATERS_KG = 0.02 + 0.03   # kg: env's turret window heater and base film (quoted)
E26_RO_RADIO = {"A": (0.165, 8.0, False), "B1": (0.258, 24.0, True)}   # kg, W DC, Starlink kept — sys.RADIO_TIERS (quoted)


def _e26_ro_hotel(tier):
    """Relay-only station hotel (rev 6): pd's hotel (carries the baseline tier's radio and its 12 V loss)
    with that radio swapped for this tier's at the 12 V rail (0.92), the Starlink's 30 W through its 0.95 converter removed for Tier A, and the camera
    path (40 W at its loads) removed through the 24 V converter."""
    pd = _pd()
    kg, w, sl = E26_RO_RADIO[tier]
    h = sum(x for _, x, _s in pd.HOTEL_ITEMS) + (w - pd.RADIO_DC_W) / pd.RAIL_12V_ETA
    if not sl:
        h -= 30.0 / 0.95
    return h - E26_RO_CAMERA_LOADS_W / E26_RO_ETA_24V


def _e26_ro_size(tier, hold_h=None, turret=False):
    """Converged mass (kg), wing area (m^2), pack energy (Wh usable) of the aircraft without the turret:
    a plain relaxed fixed point on the weight statement summed here, with the mission energy
    (climb in 100 m steps, best-endurance cruise, glide-down hotel, reserve) rebuilt from pd's drag
    polar, motor and propeller functions."""
    pd = _pd()
    kg, _w, sl = E26_RO_RADIO[tier]
    hotel = _e26_ro_hotel(tier)
    t_st = (pd.T_ONSTATION_REQ if hold_h is None else hold_h) * (1.0 + pd.ENDURANCE_DESIGN_MARGIN)
    g0 = pd.G0

    def p_el(m, V, rho, mu, S, eta, hot):
        cd0, k, _e, _p = pd.drag_polar(V, rho, mu, S=S, gimbal=turret, masts=True, starlink=sl)
        q = 0.5 * rho * V * V
        cl = m * g0 / (q * S)
        d = q * S * (cd0 + k * cl * cl)
        p_shaft = d * V / eta
        return pd.electric_power_for(p_shaft, V, eta) + hot, p_shaft

    def energy(m, S):
        e_cl, h = 0.0, pd.FIELD_ELEV_DESIGN
        while h < pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN - 1e-9:
            rho, _t, mu = pd.isa(h)
            V = pd.CRUISE_VS_MARGIN * math.sqrt(2 * m * g0 / (rho * S * pd.CLMAX_3D))
            _p, p_lvl = p_el(m, V, rho, mu, S, pd.ETA_PROP_CLIMB, 0.0)
            roc = min(pd.CLIMB_ROC_TARGET, (pd.shaft_power_available(V, rho, m) - p_lvl) * pd.ETA_PROP_CLIMB / (m * g0))
            p_clm = pd.electric_power_for(p_lvl + m * g0 * roc / pd.ETA_PROP_CLIMB, V, pd.ETA_PROP_CLIMB) + hotel
            e_cl += p_clm * (100.0 / roc) / 3600.0
            h += 100.0
        rho, _t, mu = pd.isa(pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN)
        v_s = math.sqrt(2 * m * g0 / (rho * S * pd.CLMAX_3D))
        best, v_best, v = None, None, pd.CRUISE_VS_MARGIN * v_s
        while v < 3.0 * v_s:
            p, _ps = p_el(m, v, rho, mu, S, pd.ETA_PROP_CRUISE, hotel)
            if best is None or p < best:
                best, v_best = p, v
            v += 0.05
        # rev 6: the glide-down is derived from the polar at 1.3 x the best-endurance EAS, no thrust
        v_eas = pd.DESCENT_V_FACTOR * v_best * math.sqrt(rho / pd.RHO_SL)
        n = max(1, int(math.ceil(pd.H_AGL_DESIGN / 100.0 - 1e-9)))
        dz = pd.H_AGL_DESIGN / n
        t_desc = 0.0
        for i in range(n):
            rho_i, _t2, mu_i = pd.isa(pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN - (i + 0.5) * dz)
            vi = v_eas * math.sqrt(pd.RHO_SL / rho_i)
            cd0, k, _e, _p = pd.drag_polar(vi, rho_i, mu_i, S=S, gimbal=turret, masts=True, starlink=sl)
            cl = 2 * m * g0 / (rho_i * vi * vi * S)
            t_desc += dz / (vi * (cd0 + k * cl * cl) / cl)
        e_use = e_cl + best * t_st + hotel * t_desc / 3600.0
        return e_use * (1.0 + pd.RESERVE_FRAC)

    def empty(m, S, m_pack):
        s_ht, s_vt = pd._tail_areas(S)
        rows = [pd.WING_KG_M2 * S, pd.pod_mass(pd.pod_length(S)), pd.BOOM_TAIL_KG_M2 * (s_ht + 2 * s_vt),
                pd.motor_group_mass(m), m_pack, pd.STRUCT_PACK_FRAC * m_pack,
                pd.MAST_GIMBAL_N * pd.MAST_GIMBAL_MASS, pd.DOME_MAST_MASS, pd.AVIONICS_MASS - pd.RADIO_KG + kg, pd.HARNESS_MASS,
                pd.SERVO_MASS, pd.REC_FRAC * m, pd.CAT_SHOE_MASS,
                pd.HEATER_MASS - (0.0 if turret else E26_RO_TURRET_HEATERS_KG)]
        if sl:
            rows.append(pd.STARLINK_MASS + pd.STARLINK_MOUNT_MASS + pd.STARLINK_DCDC_MASS)
        if turret:
            rows.append(pd.GIMBAL_MASS)
        return sum(rows)

    m = 30.0
    for _ in range(400):
        S = m / pd.WS_DESIGN
        e_req = energy(m, S)
        m_new = empty(m, S, e_req / pd.PACK_WH_KG_USABLE)
        if abs(m_new - m) < 1e-7:
            m = m_new
            break
        m = 0.5 * m + 0.5 * m_new
    S = m / pd.WS_DESIGN
    return m, S, energy(m, S)


def _e26_ro_cg_shift_mac(drop_starlink=False):
    """CG shift (fraction of MAC, aft positive) when the turret row leaves the frozen weight statement:
    (M x - m_t x_t) / (M - m_t) against M x / M, rows read by name prefix from pd.MASS_ITEMS."""
    pd = _pd()
    rows = [r for r in pd.MASS_ITEMS if not (drop_starlink and r[0].startswith("Starlink"))]
    m = sum(r[1] for r in rows)
    x = sum(r[1] * r[2] for r in rows) / m
    t = next(r for r in rows if r[0].startswith("gimbal"))
    x_new = (m * x - t[1] * t[2]) / (m - t[1])
    return (x_new - x) / pd.MAC


def _e26_ro_rows_a(masts=True):
    """pd.MASS_ITEMS as the Tier A airframe fits them without the turret: no gimbal, no Starlink, Tier A's radio in the
    avionics row in place of the baseline tier's, env's two turret heaters out of the heater row, masts aboard or off."""
    pd = _pd()
    d = E26_RO_RADIO["A"][0] - pd.RADIO_KG
    out = []
    for r in pd.MASS_ITEMS:
        if r[0].startswith("gimbal") or r[0].startswith("Starlink"):
            continue
        if not masts and (r[0].startswith("mast gimbals") or r[0].startswith("dorsal dome")):
            continue
        dm = d if r[0].startswith("avionics") else (-E26_RO_TURRET_HEATERS_KG if r[0].startswith("heaters") else 0.0)
        out.append((r[0], r[1] + dm, r[2]))
    return out


def _e26_ro_sm_no_turret(drop_starlink=True):
    """Static margin on the most-aft fit (no Starlink, masts on) with the turret row removed and the pack
    where it is, neutral point from pd."""
    pd = _pd()
    return min(pd.neutral_point()[0] - c for c in _e26_ro_cg_fits(drop_starlink))


def _e26_ro_cg_fits(drop_starlink=True):
    """CG (fraction of MAC) of the Tier A weight statement without the turret, masts aboard and off."""
    pd = _pd()
    out = []
    for masts in (True, False):
        rows = _e26_ro_rows_a(masts)
        m = sum(r[1] for r in rows)
        out.append(((sum(r[1] * r[2] for r in rows) / m) - pd.X_MAC_LE) / pd.MAC)
    return out


def _e26_ro_ballast_kg():
    """Nose ballast (kg at pd.X_BALLAST) that restores the aft gate plus the design margin on the worst of
    the two no-Starlink fits (masts aboard, masts off): b = M (c - c_t) / (c_t - c_b), the CG moment balance."""
    pd = _pd()
    c_t = pd.neutral_point()[0] - (pd.SM_GATE + pd.SM_DESIGN_MARGIN)
    c_b = (pd.X_BALLAST - pd.X_MAC_LE) / pd.MAC
    worst = 0.0
    for masts in (True, False):
        rows = _e26_ro_rows_a(masts)
        m = sum(r[1] for r in rows)
        c = (sum(r[1] * r[2] for r in rows) / m - pd.X_MAC_LE) / pd.MAC
        worst = max(worst, m * (c - c_t) / (c_t - c_b))
    return worst


def _e26_ro_ke_corner_kj(tier):
    """Launch kinetic energy at the worst field for the converged relay-only aircraft: exit speed 1.2 Vs at
    the wing loading the launcher rule fixes, 0.5 m V^2."""
    pd = _pd()
    m, _S, _e = _e26_ro_size(tier)
    v = pd.CAT_EXIT_V_FACTOR * math.sqrt(2.0 * pd.WS_DESIGN * pd.G0 / (pd.RHO_LAUNCH_CORNER * pd.CLMAX_3D))
    return 0.5 * m * v * v / 1000.0


# ---- claims ----------------------------------------------------------------------------------
CAT = "Fischer 26E / relay-only airframe (rev 6)"
RO_CLAIMS = [
    Claim(
        id="E26_RO_HOTEL_A",
        category=CAT,
        title="Station hotel of the relay-only Tier A airframe",
        claim="71.3 W: Tier A's mapping hotel (113.9 W) less the camera path, 40 W at its loads (25 W cryocooler, "
              "5 W gimbal electronics, 10 W stabilisation motors) through the 24 V converter at 0.94",
        formula="H = 183.5 + (8 - 43)/0.92 - 30/0.95 - 40/0.94",
        source="pd.HOTEL_ITEMS summed here; radio draw and rail efficiencies quoted from sys",
        citation_pages=["Fischer26E - Chapter RO.md §1"],
        calc=lambda: _e26_ro_hotel("A"),
        expected=71.31, tolerance=0.05, unit="W",
        snapshot_of="fischer26e_sys.RADIO_TIERS['A'] (8 W, ASSUMED there on analogues), RAILS_BASE['24V'] 0.94, relay.RELAY_ONLY_T['A']",
    ),
    Claim(
        id="E26_RO_HOTEL_B1",
        category=CAT,
        title="Station hotel of the relay-only Tier B (1 W) airframe",
        claim="120.0 W: the 24 W Silvus draw at the 12 V rail, the Starlink kept, the camera path removed",
        formula="H = 183.5 + (24 - 43)/0.92 - 40/0.94",
        source="pd.HOTEL_ITEMS summed here; radio draw and rail efficiencies quoted from sys",
        citation_pages=["Fischer26E - Chapter RO.md §1"],
        calc=lambda: _e26_ro_hotel("B1"),
        expected=120.28, tolerance=0.05, unit="W",
        snapshot_of="fischer26e_sys.RADIO_TIERS['B1'] (24 W), RAILS_BASE['24V'] 0.94, relay.RELAY_ONLY_T['B1']",
    ),
    Claim(
        id="E26_RO_MTOW_A",
        category=CAT,
        title="Relay-only Tier A aircraft: converged mass at 1.5 h",
        claim="40.94 kg against 57.29 kg for the baseline airframe converged at the same tier: no turret row (3.97 kg), no turret drag, "
              "no Starlink, the 8 W radio and the 71.3 W hotel, wing at the launcher-bounded loading, the pack and the "
              "recovery re-sized by the loop. The weight statement is summed here and the mission energy rebuilt from "
              "pd's drag polar, motor and propeller functions (not pd.size_design)",
        formula="m = sum(rows(S = m/(W/S), m_pack = E_req/Wh_kg)); E_req = (E_climb + P_cr t + H t_desc)(1 + reserve)",
        source="second implementation of the fixed point; pd drag_polar(gimbal=False), shaft_power_available, electric_power_for",
        citation_pages=["Fischer26E - Chapter RO.md §2"],
        calc=lambda: _e26_ro_size("A")[0],
        expected=40.94, tolerance=0.05, unit="kg",
        snapshot_of="fischer26e_sys.RADIO_TIERS['A'] mass, env turret-heater rows (0.02 + 0.03 kg), via the helpers",
    ),
    Claim(
        id="E26_RO_MTOW_B1",
        category=CAT,
        title="Relay-only Tier B (1 W) aircraft: converged mass at 1.5 h",
        claim="47.38 kg: Starlink and its drag kept, the 24 W radio, the 120.3 W hotel; against 63.94 kg for the "
              "baseline airframe re-converged at the same tier",
        formula="as E26_RO_MTOW_A",
        source="second implementation of the fixed point",
        citation_pages=["Fischer26E - Chapter RO.md §2"],
        calc=lambda: _e26_ro_size("B1")[0],
        expected=47.38, tolerance=0.05, unit="kg",
        snapshot_of="fischer26e_sys.RADIO_TIERS['B1'] mass, env turret-heater rows, via the helpers",
    ),
    Claim(
        id="E26_RO_SNOWBALL",
        category=CAT,
        title="What a kilogram of payload costs the converged aircraft",
        claim="3.2 kg of converged mass per kilogram of payload on the baseline: the pack, the wing, the tail, the motor "
              "and the recovery all grow with it. The relay-only aircraft is 13 kg lighter from the turret mass alone "
              "(4.02 kg with its heaters)",
        formula="d(m)/d(payload) = 1 / (1 - d(empty)/dm), by a central difference on the loop of E26_RO_MTOW_B1 with a "
                "kg of payload added to the avionics row",
        source="second implementation; payload carried as an extra row of the weight statement",
        citation_pages=["Fischer26E - Chapter RO.md §3"],
        calc=lambda: _e26_ro_snowball(),
        expected=3.2, tolerance=0.1, unit="kg/kg",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_HOLD_KG_PER_H_A",
        category=CAT,
        title="Relay-only Tier A: kg per hour of station time, 1.5 to 2 h",
        claim="12.8 kg per hour (47.34 kg at 2 h against 40.94 kg at 1.5 h); the third hour costs more (18.5 kg per hour)",
        formula="(m(2.0 h) - m(1.5 h)) / 0.5 h, both converged",
        source="second implementation of the fixed point at two holds",
        citation_pages=["Fischer26E - Chapter RO.md §5"],
        calc=lambda: (_e26_ro_size("A", 2.0)[0] - _e26_ro_size("A", 1.5)[0]) / 0.5,
        expected=12.8, tolerance=0.1, unit="kg/h",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_CG_SHIFT",
        category=CAT,
        title="The CG moves aft when the turret leaves the belly",
        claim="+0.113 MAC on the full-set weight statement: the 3.97 kg ball at 0.22 m is the most forward mass",
        formula="dx = (M x - m_t x_t)/(M - m_t) - x, over MAC",
        source="pd.MASS_ITEMS rows by name; centroid arithmetic here",
        citation_pages=["Fischer26E - Chapter RO.md §4"],
        calc=lambda: _e26_ro_cg_shift_mac(),
        expected=0.113, tolerance=0.004, unit="MAC",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_SM_BEYOND_GATE",
        category=CAT,
        title="Static margin of the frozen airframe without the turret (most-aft fit)",
        claim="0.026 MAC on the worst Tier A no-Starlink fit (masts off) with the pack at pd.X_PACK_C: BELOW the 0.05 aft gate "
              "(baseline +0.071 with the turret). FINDING: the turret cannot be unbolted from the frozen airframe",
        formula="SM = x_np - (x_cg - x_LE)/MAC, x_cg from the rows less the turret",
        source="pd.MASS_ITEMS and pd.neutral_point",
        citation_pages=["Fischer26E - Chapter RO.md §4"],
        calc=lambda: _e26_ro_sm_no_turret(),
        expected=0.026, tolerance=0.003, unit="MAC",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_BALLAST",
        category=CAT,
        title="Nose ballast that restores the margin if the pack stays where it is",
        claim="1.25 kg at 0.05 m on the most-aft fit (0.7 kg to the bare gate); pack relocation of about 0.10 m forward does it "
              "at no mass",
        formula="b = M (c - c_t)/(c_t - c_b)",
        source="CG moment balance on pd.MASS_ITEMS less the turret and the Starlink",
        citation_pages=["Fischer26E - Chapter RO.md §4"],
        calc=lambda: _e26_ro_ballast_kg(),
        expected=1.25, tolerance=0.1, unit="kg",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_LAUNCH_KE_A",
        category=CAT,
        title="Launch energy of the relay-only Tier A aircraft at the worst field",
        claim="6.3 kJ at 17.5 m/s exit speed (10.0 kJ for the mapping baseline): the wing loading rule fixes the exit "
              "speed, so the energy scales with the mass; inside the 26-M rail's 10.5 kJ read as kinetic energy",
        formula="KE = 0.5 m (1.2 sqrt(2 (W/S) g/(rho CLmax)))^2",
        source="pd.WS_DESIGN, pd.RHO_LAUNCH_CORNER, pd.CLMAX_3D; mass from E26_RO_MTOW_A",
        citation_pages=["Fischer26E - Chapter RO.md §7"],
        calc=lambda: _e26_ro_ke_corner_kj("A"),
        expected=6.32, tolerance=0.15, unit="kJ",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_SORTIES_2H",
        category=CAT,
        title="Sorties to hold one station for 24 h at a 2 h hold",
        claim="13.1 per station-day (18 at 1.5 h): the interval between launches is the hold less the 10 min handover",
        formula="n = 24 h / (T_hold - 10 min)",
        source="ops handover (quoted), arithmetic here",
        citation_pages=["Fischer26E - Chapter RO.md §6"],
        calc=lambda: 24.0 * 3600.0 / (2.0 * 3600.0 - 600.0),
        expected=13.09, tolerance=0.02, unit="sorties",
        snapshot_of="fischer26e_ops.T_HANDOVER_S = 600 s",
    ),
    Claim(
        id="E26_RO_TURRET_PRICE_SHARE",
        category=CAT,
        title="Share of the baseline first-unit price that is the turret row",
        claim="44% at the low end (0.438): EUR 26,400 of the EUR 60,218 first unit (the cooled core with its cryocooler is inside "
              "that price); 51% at the high end (EUR 72,000 of 141,608)",
        formula="GIMBAL_EUR[0] / UNIT_T1_LO",
        source="mfg bands (quoted)",
        citation_pages=["Fischer26E - Chapter RO.md §8"],
        calc=lambda: 26400.0 / 60218.1,
        expected=0.438, tolerance=0.002, unit="",
        snapshot_of="fischer26e_mfg.GIMBAL_EUR[0] 26,400 and UNIT_T1_LO 60,218.1 (option A, baseline tier B8)",
    ),
    Claim(
        id="E26_RO_ATTRITION_A",
        category=CAT,
        title="Attrition per station-day of a Tier A relay-only unit at 5% loss per sortie",
        claim="EUR 15,749 at the low end of the re-sized option D band (EUR 17,461): 18 sorties x 5% x unit price",
        formula="18 x 0.05 x 17,461",
        source="mfg attrition rule; unit price quoted from fischer26e_ro",
        citation_pages=["Fischer26E - Chapter RO.md §9"],
        calc=lambda: 18.0 * 0.05 * 17460.64,
        expected=15714.6, tolerance=5.0, unit="EUR/day",
        snapshot_of="fischer26e_ro.PRICE['A']['D_re']['lo'] (EUR 17,460.6, UA labour)",
    ),
]


def _e26_ro_snowball():
    """Central difference of the converged mass on one kilogram of payload on the Tier B (1 W) relay-only
    aircraft: the same loop as _e26_ro_size with a kilogram added to the avionics row."""
    global E26_RO_RADIO
    base = E26_RO_RADIO["B1"]
    out = []
    try:
        for dk in (-0.5, 0.5):
            E26_RO_RADIO["B1"] = (base[0] + dk, base[1], base[2])
            out.append(_e26_ro_size("B1")[0])
    finally:
        E26_RO_RADIO["B1"] = base
    return (out[1] - out[0]) / 1.0


def main():
    bad = 0
    for c in RO_CLAIMS:
        c.actual = c.calc()
        c.verified = abs(c.actual - c.expected) <= c.tolerance
        bad += not c.verified
        print(f"{'VERIFIED' if c.verified else 'FAILED  '} {c.id:28s} {c.actual:12.4f} (expected {c.expected:g} +/- {c.tolerance:g}) {c.unit}")
    print(f"{len(RO_CLAIMS) - bad}/{len(RO_CLAIMS)} verified")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
