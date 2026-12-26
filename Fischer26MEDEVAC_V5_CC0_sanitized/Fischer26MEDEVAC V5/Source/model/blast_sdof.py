#!/usr/bin/env python3
"""
Fischer26MEDEVAC V5 casevac UGV
RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
INVENTOR AND DESIGNER: Jan Fischer.
All rights in this document, in the vehicle design it describes and in the software of this package belong to
Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

blast_sdof.py - simplified dynamic blast response of the capsule plate fields and stiffeners (V5).
Reads model/structural.json and model/spec.json, writes model/blast_sdof.json. Pure stdlib, deterministic.

SCOPE AND LIMITS (stated plainly): an equivalent single-degree-of-freedom (SDOF) idealisation of each plate field and
stiffener under a free-air blast pulse. It is NOT a validated blast finite-element analysis. It ignores fragments,
clearing, confinement, multiple reflections, the cage and net, oblique incidence (normal reflection is applied to every
panel), membrane action, strain-rate effects and support flexibility, and it does NOT cover the mine / under-belly case.
The near-field cases use a uniform peak pressure over the whole field. Results are design-screening numbers only.

Load
  Free-air incident overpressure and positive-phase duration from the Kinney & Graham (1985, "Explosive Shocks in Air",
  2nd ed., Springer) closed forms, scaled distance Z = R / W^(1/3) [m/kg^(1/3)], W in kg TNT:
    ps/p0 = 808 [1 + (Z/4.5)^2] / sqrt([1 + (Z/0.048)^2][1 + (Z/0.32)^2][1 + (Z/1.35)^2])
    td/W^(1/3) [ms] = 980 [1 + (Z/0.54)^10] / ([1 + (Z/0.02)^3][1 + (Z/0.74)^6] sqrt(1 + (Z/6.9)^2))
  Normal reflected pressure, ideal gas (gamma 1.4) Rankine-Hugoniot: pr = 2 ps (7 p0 + 4 ps) / (7 p0 + ps)
  (tends to 8 ps; real-gas reflection factors are higher at high overpressure, so this is NON-conservative in the
  near field). Triangular pulse p(t) = pr (1 - t/td) on [0, td]: its impulse pr td / 2 exceeds that of the real
  decaying pulse of the same duration (conservative on impulse).

Response (Biggs 1964; UFC 3-340-02 transformation-factor method)
  Elastic-perfectly-plastic resistance R(x): stiffness K up to R_u, plastic plateau, elastic unloading.
  Plate field (clamped on four edges, isotropic, m' = m): m_p = fy t^2 / 4;
    yield-line ultimate pressure q_u = 48 m_p / (b^2 (sqrt(3 + (b/a)^2) - b/a)^2)   (a long side, b short side;
    48 m_p/b^2 for a square, 16 m_p/b^2 for a long strip); elastic stiffness from Roark Table 11.4 case 8a
    (clamped, uniform): q / w_centre = E t^3 / (alpha b^4).
  Stiffener (fixed-fixed beam, uniform load over its tributary width): K = 384 E I / L^3, R_u = 16 M_p / L, M_p of the
    T (web + outer flange + 40 t plate flange) at the S355 yield for every part (conservative: the Armox plate flange
    is not credited above 355 MPa).
  Transformation factors from the deflected shapes: K_L = (1/A) int(phi), K_M = (1/A) int(phi^2), K_LM = K_M / K_L.
    Elastic: clamped static shape 16 s^2 (1 - s)^2 (product of the two directions for a plate); plastic: the
    mechanism shape (yield-line "hipped roof" for a plate, triangle for a beam). For a fixed-fixed beam this gives
    0.533 / 0.406 / 0.762 elastic and 0.500 / 0.333 / 0.667 plastic (Biggs Table 5.1: 0.53 / 0.41 / 0.77 and
    0.50 / 0.33 / 0.66). K_LM elastic until first yield, plastic after.
  Equation of motion K_LM M x'' + R(x) = F(t), central differences, dt = min(T, td) / 100 (<= T/50 required),
  x(0) = v(0) = 0, run to td + 2 T and past the first velocity reversal after td.
  Mass: plate steel + the 10 mm UHMWPE liner (moves with the plate); stiffener mass + its tributary plate and liner.

Response limits (APPROXIMATE, from UFC 3-340-02 / PDC-TR 06-08 type tables, to be confirmed against the current
  documents): steel plates, moderate damage mu <= 10 and theta <= 6 deg (owner values); stiffeners treated as compact
  steel beams, moderate damage mu <= 3 and theta <= 3 deg (PDC-TR 06-08 hot-rolled beam values, approximate). Those
  limits were derived for ductile structural steel; Armox 600T is an ultra-high-hardness armour steel with much lower
  elongation, so a plate "within limits" here is not evidence that it does not crack.

V5 FOLLOW-UP
  Validation: Wang et al., "Experimental and Empirical Study for Prediction of Blast Loads", Applied Sciences 2022, 12(5),
  2691 (https://www.mdpi.com/2076-3417/12/5/2691): Table 4 measured peak incident overpressures and Tables 5/7/9/11 their
  Kinney-Graham predictions, Semtex 10-SE 0.1..0.4 kg at 2..5 m. Measured / KG ratios published; a blast-load model-
  uncertainty factor = max ratio rounded UP to 0.05 multiplies the incident pressure in every SDOF case (reflection is
  computed from the factored incident pressure; duration not factored). The implementation is also checked against the
  formula published by Dlubal (support formula 000875) and against the paper's own KG predictions.
  Cases per face at the cage standoff of that face (params cage_standoff_side_m / _roof_m / _end_m): (b) roof, (c) side
  walls, (c_end) end walls and rear door. Because the KG free-air duration makes the triangular-pulse impulse fall as Z
  falls in the near field, the response is NOT monotonic in distance; every near-field case is therefore also evaluated as
  the worst case over all burst distances from the standoff out to 3 m (a warhead can burst at or beyond the cage, not
  closer), and the published protection limit uses that envelope.

V5 FINAL MODEL
  Two published limit sets with the same worst-distance method (standoff out to 3 m): moderate damage (above) and the
  owner's heavy-damage / no-breach threshold (steel plates theta <= 12 deg; stiffeners mu <= 12 and theta <= 10 deg), in
  the PDC-TR 06-08 / UFC 3-340-02 response-category scheme, APPROXIMATE. Tables "damage_thresholds" (largest charge per
  element for each set), "case_table" (the reference cases b, c, c_end and the added cases e15_side = 1.5 kg at the side
  cage, f3_side / f3_roof = 3 kg at the side / roof cage) and a plain-language "protection_statement" per face (roof, sides,
  ends, rear door).

Usage: python3 blast_sdof.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ST = json.load(open(os.path.join(HERE, "structural.json")))
S = json.load(open(os.path.join(HERE, "spec.json")))
P, SA = S["params"], ST["assumptions"]

A = dict(
    p0_kpa=101.325,
    E_pa=SA["steel_E_gpa"] * 1e9,
    fy_plate_mpa=SA["armox600_yield_mpa"],      # Armox 600T design-intent yield (structural.py), no dynamic increase factor
    fy_stiff_mpa=SA["s355_fy_mpa"],             # stiffeners S355, no dynamic increase factor (conservative)
    rho=P["steel_density"], liner_kg_m2=P["liner_areal_kg_m2"],
    eff_flange_t=40,                            # plate flange width of a stiffener = 40 t (structural.py)
    dt_per_T=100, dt_per_td=100, run_T_after_td=2.0,
    limits=dict(plate=dict(mu=10.0, theta_deg=6.0, source="UFC 3-340-02 / PDC-TR 06-08 steel plates, moderate damage "
                                                          "(owner values, approximate)"),
                stiffener=dict(mu=3.0, theta_deg=3.0, source="PDC-TR 06-08 compact hot-rolled steel beams, moderate "
                                                              "damage (approximate)")),
    # V5 FINAL MODEL (owner): heavy-damage / no-breach threshold. Plates: theta <= 12 deg only (no ductility limit set by the
    # owner; mu at the threshold is published); stiffeners: mu <= 12 and theta <= 10 deg (coordinator decision: PDC-TR 06-08
    # heavy damage for compact steel members, approximate, to be verified; was the owner's mu 20). APPROXIMATE values in
    # the PDC-TR 06-08 / UFC 3-340-02 response-category scheme; the tabulated values were not re-verified for this revision.
    limits_heavy=dict(plate=dict(mu=None, theta_deg=12.0, source="PDC-TR 06-08 (Rev 1, 2008) / UFC 3-340-02 (2008) response "
                                                                 "categories, steel plates, heavy damage / no breach (owner "
                                                                 "value, APPROXIMATE)"),
                      stiffener=dict(mu=12.0, theta_deg=10.0, source="PDC-TR 06-08 heavy damage for compact steel members "
                                                                     "(mu 12, theta 10 deg), APPROXIMATE: value to be verified "
                                                                     "against the document (coordinator decision, conservative; "
                                                                     "replaces the owner's mu 20)")),
    # Threat cases. W in kg TNT equivalent. V5 FOLLOW-UP: near-field cases at the cage standoff of their face.
    cases=[
        dict(id="a10", label="(a) 155 mm HE shell, 6.6 kg TNT eq. (ASSUMED), 10 m from a vertical face", W=6.6, R=10.0, faces=["side", "end"]),
        dict(id="a20", label="(a) 155 mm HE shell, 6.6 kg TNT eq. (ASSUMED), 20 m from a vertical face", W=6.6, R=20.0, faces=["side", "end"]),
        dict(id="a60", label="(a) 155 mm HE shell, 6.6 kg TNT eq. (ASSUMED), 60 m from a vertical face", W=6.6, R=60.0, faces=["side", "end"]),
        dict(id="b", label="(b) FPV warhead 1.5 kg TNT eq. on the roof net/cage, at the roof cage standoff %.2f m" % P["cage_standoff_roof_m"],
             W=1.5, R=P["cage_standoff_roof_m"], faces=["roof"], envelope=True),
        dict(id="c", label="(c) 0.5 kg TNT eq. on the side cage, at the side cage standoff %.2f m" % P["cage_standoff_side_m"],
             W=0.5, R=P["cage_standoff_side_m"], faces=["side"], envelope=True),
        dict(id="c_end", label="(c) 0.5 kg TNT eq. on the end cage (front end wall, rear end wall, rear door), at the end cage "
                               "standoff %.2f m" % P["cage_standoff_end_m"],
             W=0.5, R=P["cage_standoff_end_m"], faces=["end"], envelope=True),
        # V5 FINAL MODEL (owner): additional cases
        dict(id="e15_side", label="(e) 1.5 kg FPV HE (TNT eq.) at the side cage, %.2f m" % P["cage_standoff_side_m"],
             W=1.5, R=P["cage_standoff_side_m"], faces=["side"], envelope=True),
        dict(id="f3_side", label="(f) 3 kg TNT eq. at the side cage, %.2f m" % P["cage_standoff_side_m"],
             W=3.0, R=P["cage_standoff_side_m"], faces=["side"], envelope=True),
        dict(id="f3_roof", label="(f) 3 kg TNT eq. on the roof cage, %.2f m" % P["cage_standoff_roof_m"],
             W=3.0, R=P["cage_standoff_roof_m"], faces=["roof"], envelope=True),
    ],
    envelope_R_max_m=3.0, envelope_dR_m=0.05,
    formula_points_Z=[1.0, 2.0, 5.0, 10.0],
)

# ---------------------------------------------------------------------------------------------------------------
# V5 FOLLOW-UP: Kinney-Graham validation against Wang et al. 2022 (Applied Sciences 12(5) 2691)
# ---------------------------------------------------------------------------------------------------------------
WANG = dict(
    reference='Wang et al., "Experimental and Empirical Study for Prediction of Blast Loads", Applied Sciences 2022, 12(5), '
              '2691, https://www.mdpi.com/2076-3417/12/5/2691',
    tables="Table 4 (measured peak incident overpressure, average of 5 shots); Tables 5, 7, 9, 11 (Kinney-Graham predictions)",
    explosive="Semtex 10-SE", charges_kg=[0.1, 0.2, 0.3, 0.4], R_m=[2.0, 3.0, 4.0, 5.0],
    measured_kpa=[[44.1, 23.4, 14.3, 10.5], [66.6, 31.1, 20.1, 13.6], [81.3, 41.6, 25.9, 17.9], [93.4, 46.2, 28.0, 20.4]],
    kg_kpa=[[37.6, 18.4, 12.0, 8.9], [60.0, 27.1, 16.8, 12.1], [80.3, 34.8, 20.9, 14.7], [99.4, 42.0, 24.6, 17.0]],
    arrangement="charges suspended 1.25 m above the ground, pressure gauges at 1.25 m (paper section 2)",
    factor_step=0.05,
)


# ---------------------------------------------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------------------------------------------
def kg_ps_ratio(Z):
    return 808.0 * (1 + (Z / 4.5) ** 2) / math.sqrt((1 + (Z / 0.048) ** 2) * (1 + (Z / 0.32) ** 2) * (1 + (Z / 1.35) ** 2))


def kg_td_scaled_ms(Z):
    return 980.0 * (1 + (Z / 0.54) ** 10) / ((1 + (Z / 0.02) ** 3) * (1 + (Z / 0.74) ** 6) * math.sqrt(1 + (Z / 6.9) ** 2))


def reflected_kpa(ps, p0=A["p0_kpa"]):
    return 2 * ps * (7 * p0 + 4 * ps) / (7 * p0 + ps)


def mills_ps_kpa(Z):
    """Mills (1987) free-air fit, kPa; used ONLY as an inter-model comparison, not as validation data."""
    return 1772.0 / Z ** 3 - 114.0 / Z ** 2 + 108.0 / Z


def dlubal_ps_kpa(Z):
    """Formula as published by Dlubal (support formula 000875), implemented separately: p = p0 808 (1 + (Z/4.5)^2) /
    sqrt((1 + (Z/0.048)^2)(1 + (Z/0.32)^2)(1 + (Z/1.35)^2)), p0 = 101.3 kPa (Dlubal's value)."""
    z2 = Z * Z
    return 101.3 * 808 * (1 + z2 / 4.5 ** 2) / math.sqrt((1 + z2 / 0.048 ** 2) * (1 + z2 / 0.32 ** 2) * (1 + z2 / 1.35 ** 2))


def kg_validation():
    rows = []
    for i, W in enumerate(WANG["charges_kg"]):
        for j, R in enumerate(WANG["R_m"]):
            m, k = WANG["measured_kpa"][i][j], WANG["kg_kpa"][i][j]
            # TNT-equivalence factor f for which THIS implementation reproduces the paper's KG prediction (bisection)
            lo, hi = 0.3, 3.0
            for _ in range(100):
                f = (lo * hi) ** 0.5
                if kg_ps_ratio(R / (W * f) ** (1 / 3)) * A["p0_kpa"] < k:
                    lo = f
                else:
                    hi = f
            f = (lo * hi) ** 0.5
            rows.append(dict(charge_kg=W, R_m=R, measured_kpa=m, kg_paper_kpa=k, ratio=round(m / k, 4),
                             Z_semtex=round(R / W ** (1 / 3), 3), tnt_eq_factor_reproducing_paper=round(f, 4),
                             Z_tnt_eq=round(R / (W * f) ** (1 / 3), 3)))
    r = [x["ratio"] for x in rows]
    rmax = max(m / k for mm, kk in zip(WANG["measured_kpa"], WANG["kg_kpa"]) for m, k in zip(mm, kk))
    factor = math.ceil(rmax / WANG["factor_step"] - 1e-9) * WANG["factor_step"]
    fe = [x["tnt_eq_factor_reproducing_paper"] for x in rows]
    zgrid = [0.1 * 1.1 ** i for i in range(60)]
    dl = [abs(kg_ps_ratio(z) * 101.3 / dlubal_ps_kpa(z) - 1) for z in zgrid]
    dl_p0 = [abs(kg_ps_ratio(z) * A["p0_kpa"] / dlubal_ps_kpa(z) - 1) for z in zgrid]
    allm = [m for mm in WANG["measured_kpa"] for m in mm]
    allk = [k for kk in WANG["kg_kpa"] for k in kk]
    return dict(
        WANG, pairs=rows, n_pairs=len(rows), ratio_min=round(min(r), 4), ratio_max=round(rmax, 4),
        ratio_mean=round(sum(m / k for mm, kk in zip(WANG["measured_kpa"], WANG["kg_kpa"]) for m, k in zip(mm, kk)) / len(rows), 4),
        model_uncertainty_factor=round(factor, 2),
        factor_rule="max(measured / KG) rounded UP to %.2f; applied to the incident pressure in every SDOF case" % WANG["factor_step"],
        measured_range_kpa=[min(allm), max(allm)], kg_range_kpa=[min(allk), max(allk)],
        Z_tnt_eq_range=[round(min(x["Z_tnt_eq"] for x in rows), 2), round(max(x["Z_tnt_eq"] for x in rows), 2)],
        implementation_check=dict(
            paper_kg_reproduced_with_single_tnt_factor=dict(min=min(fe), max=max(fe), spread_pct=round(100 * (max(fe) / min(fe) - 1), 2),
                                                            note="this implementation reproduces all 16 published KG predictions "
                                                                 "with one TNT-equivalence factor (0.95 to 0.96, spread from the "
                                                                 "3-digit rounding of the paper's values): the paper used the same "
                                                                 "closed form; the paper itself states no TNT equivalence for Semtex 10-SE"),
            dlubal=dict(url="https://www.dlubal.com/en/support-and-learning/support/formulas/000875",
                        formula="p = p0 808 (1 + (Z/4.5)^2) / sqrt((1 + (Z/0.048)^2)(1 + (Z/0.32)^2)(1 + (Z/1.35)^2)), p0 = 101.3 kPa",
                        Z_grid=[round(zgrid[0], 3), round(zgrid[-1], 2)], n_points=len(zgrid),
                        max_rel_diff_same_p0=max(dl), max_rel_diff_p0_101_325=round(max(dl_p0), 6),
                        note="identical closed form; the only difference is p0 (101.325 kPa here, 101.3 kPa at Dlubal): 0.025 %")),
        caveats=["Semtex 10-SE, not TNT: the paper gives no TNT equivalence; the ratios compare measured with the paper's own "
                 "KG predictions for the same charge, so they bound the KG model error for this explosive only",
                 "elevated charge: suspended 1.25 m above the ground with the gauges at 1.25 m, so the measured pulse can "
                 "include ground-reflection enhancement that a free-air KG prediction does not (part of the ratio > 1)",
                 "range covered: measured %.1f to %.1f kPa, KG %.1f to %.1f kPa, scaled distance about %.1f to %.1f m/kg^(1/3); the "
                 "design cases (b) and (c) are at Z about 0.4 to 0.8 with incident pressures of MPa, so the factor is "
                 "EXTRAPOLATED far outside the validated range" % (min(allm), max(allm), min(allk), max(allk),
                                                                     min(x["Z_tnt_eq"] for x in rows), max(x["Z_tnt_eq"] for x in rows)),
                 "peak incident overpressure only: positive-phase duration and impulse are not validated here",
                 "the KG predictions are mostly BELOW the measurement (KG unconservative by up to %.0f %% in this range)" % (100 * (rmax - 1))])


KGV = kg_validation()
UF = KGV["model_uncertainty_factor"]


def blast_load(W, R, uf=None):
    """V5 FOLLOW-UP: incident pressure x the model-uncertainty factor; reflection from the factored incident pressure."""
    uf = UF if uf is None else uf
    Z = R / W ** (1 / 3)
    ps0 = kg_ps_ratio(Z) * A["p0_kpa"]
    ps = ps0 * uf
    td = kg_td_scaled_ms(Z) * W ** (1 / 3) / 1000.0
    pr = reflected_kpa(ps)
    return dict(W_kg=W, R_m=R, Z=round(Z, 4), ps_kg_kpa=round(ps0, 3), uncertainty_factor=uf, ps_kpa=round(ps, 3),
                pr_kpa=round(pr, 3), pr_over_ps=round(pr / ps, 4),
                td_ms=round(td * 1000, 5), impulse_pa_s=round(0.5 * pr * 1000 * td, 3), _ps=ps, _pr=pr, _td=td)


# ---------------------------------------------------------------------------------------------------------------
# Shape factors
# ---------------------------------------------------------------------------------------------------------------
NG = 240


def _phi_el(s):
    return 16 * s * s * (1 - s) ** 2


def plate_factors(a, b):
    """K_L, K_M elastic (product of clamped static shapes) and plastic (hipped-roof yield-line mechanism)."""
    xr = b / 2 * (math.sqrt(3 + (b / a) ** 2) - b / a)        # ridge-end distance from the short edges (optimal)
    xr = min(xr, a / 2)
    sl = sm = pl = pm = 0.0
    for i in range(NG):
        u = (i + 0.5) / NG
        fx = _phi_el(u)
        xa = u * a
        for j in range(NG):
            v = (j + 0.5) / NG
            fe = fx * _phi_el(v)
            yb = v * b
            fp = min(2 * yb / b, 2 * (b - yb) / b, xa / xr, (a - xa) / xr, 1.0)
            sl += fe; sm += fe * fe; pl += fp; pm += fp * fp
    n = NG * NG
    return dict(KL_e=sl / n, KM_e=sm / n, KL_p=pl / n, KM_p=pm / n, ridge_x_m=xr)


def beam_factors():
    sl = sm = pl = pm = 0.0
    n = 20000
    for i in range(n):
        s = (i + 0.5) / n
        fe = _phi_el(s)
        fp = 1 - abs(2 * s - 1)
        sl += fe; sm += fe * fe; pl += fp; pm += fp * fp
    return dict(KL_e=sl / n, KM_e=sm / n, KL_p=pl / n, KM_p=pm / n)


# Roark Table 11.4 case 8a (all edges fixed, uniform load), same table and interpolation as structural.py
ROARK = [(1.0, .3078, .0138), (1.2, .3834, .0188), (1.4, .4356, .0226), (1.6, .4680, .0251),
         (1.8, .4872, .0267), (2.0, .4974, .0277)]
ROARK_INF = (.5000, .0284)


def roark_alpha(ab):
    for (r0, b0, a0), (r1, b1, a1) in zip(ROARK, ROARK[1:]):
        if ab <= r1:
            return a0 + (ab - r0) / (r1 - r0) * (a1 - a0)
    f = (1 / ab) / 0.5
    return ROARK_INF[1] + f * (ROARK[-1][2] - ROARK_INF[1])


# ---------------------------------------------------------------------------------------------------------------
# SDOF
# ---------------------------------------------------------------------------------------------------------------
def sdof(M, K, Ru, KLM_e, KLM_p, F0, td, t_end_min=None):
    """Elastic-perfectly-plastic SDOF, triangular pulse F0 (1 - t/td). Central differences. Returns peak x, time."""
    T = 2 * math.pi * math.sqrt(KLM_e * M / K)
    dt = min(T / A["dt_per_T"], td / A["dt_per_td"])
    F = lambda t: F0 * (1 - t / td) if t < td else 0.0
    xp = 0.0
    yielded = False

    def resist(x):
        nonlocal xp, yielded
        r = K * (x - xp)
        if r > Ru:
            xp = x - Ru / K; r = Ru; yielded = True
        elif r < -Ru:
            xp = x + Ru / K; r = -Ru; yielded = True
        return r

    x0 = 0.0
    a0 = (F(0.0) - 0.0) / (KLM_e * M)
    x_prev = x0 - 0.0 * dt + 0.5 * a0 * dt * dt          # fictitious x_{-1} with v0 = 0
    x = x0
    t = 0.0
    xmax, tmax = 0.0, 0.0
    v_prev = 0.0
    reversed_after_td = False
    t_end = (t_end_min if t_end_min is not None else td + A["run_T_after_td"] * T)
    n = 0
    while (t < t_end or not reversed_after_td) and n < 5_000_000:
        r = resist(x)
        klm = KLM_p if yielded else KLM_e
        acc = (F(t) - r) / (klm * M)
        x_next = 2 * x - x_prev + acc * dt * dt
        v = (x_next - x_prev) / (2 * dt)
        if abs(x) > xmax:
            xmax, tmax = abs(x), t
        if t > td and v_prev > 0 >= v:
            reversed_after_td = True
        v_prev = v
        x_prev, x = x, x_next
        t += dt
        n += 1
    return dict(x_max=xmax, t_max=tmax, T=T, dt=dt, steps=n, yielded=yielded)


# ---------------------------------------------------------------------------------------------------------------
# Elements
# ---------------------------------------------------------------------------------------------------------------
def face_of(name):
    """V5 FOLLOW-UP: roof / side (side walls) / end (front and rear end walls, rear door)."""
    n = name.lower()
    return "roof" if n.startswith("roof") else ("side" if n.startswith("side") else "end")


def statement_face(name):
    """V5 FINAL MODEL: the faces of the protection statements: roof, sides, ends (front and rear end walls), rear door."""
    n = name.lower()
    if n.startswith("rear door"):
        return "rear_door"
    f = face_of(name)
    return dict(roof="roof", side="sides", end="ends")[f]


def plate_element(pc):
    a, b, t = pc["a_m"], pc["b_m"], pc["t_mm"] / 1000
    fy = A["fy_plate_mpa"] * 1e6
    mp = fy * t * t / 4
    qu = 48 * mp / (b * b * (math.sqrt(3 + (b / a) ** 2) - b / a) ** 2)
    alpha = roark_alpha(a / b)
    Ke = A["E_pa"] * t ** 3 / (alpha * b ** 4)                 # Pa per m of centre deflection
    area = a * b
    m_area = A["rho"] * t + A["liner_kg_m2"]
    f = plate_factors(a, b)
    return dict(kind="plate", name=pc["panel"], a_m=a, b_m=b, t_mm=pc["t_mm"], area_m2=area, mass_kg=m_area * area,
                areal_kg_m2=m_area, m_p_nm_per_m=mp, q_u_kpa=qu / 1000, roark_alpha=alpha, K_n_per_m=Ke * area,
                R_u_n=qu * area, x_el_m=qu / Ke, KL_e=f["KL_e"], KM_e=f["KM_e"], KL_p=f["KL_p"], KM_p=f["KM_p"],
                KLM_e=f["KM_e"] / f["KL_e"], KLM_p=f["KM_p"] / f["KL_p"], half_span_m=b / 2, loaded_area_m2=area,
                limits=A["limits"]["plate"], limits_heavy=A["limits_heavy"]["plate"], face=face_of(pc["panel"]),
                statement_face=statement_face(pc["panel"]))


def t_plastic_moment(web, flange, tp, fy):
    """M_p of plate flange (40 tp x tp) + web + outer flange, all at fy (equal-area plastic neutral axis)."""
    parts = [(A["eff_flange_t"] * tp, tp, 0.0), (web[1], web[0], tp), (flange[0], flange[1], tp + web[0])]  # (width, height, z0)
    Atot = sum(w * h for w, h, _ in parts)
    lo, hi = 0.0, tp + web[0] + flange[1]
    for _ in range(200):                                        # bisection for the PNA
        z = (lo + hi) / 2
        below = sum(w * max(0.0, min(h, z - z0)) for w, h, z0 in parts)
        if below < Atot / 2:
            lo = z
        else:
            hi = z
    zp = (lo + hi) / 2
    M = 0.0
    for w, h, z0 in parts:
        n = 400
        for k in range(n):
            zc = z0 + (k + 0.5) * h / n
            M += w * h / n * abs(zc - zp)
    return M * fy * 1e-9, zp                                    # N.m (mm3 x MPa = N.mm -> x 1e-3; fy in MPa)


def stiffener_element(name, web, flange, tp_mm, span, trib, I_mm4):
    fy = A["fy_stiff_mpa"]
    Mp, zp = t_plastic_moment(web, flange, tp_mm, fy)
    Mp *= 1e6                                                   # (mm3 x MPa) x 1e-9 x 1e6 = N.m
    EI = A["E_pa"] * I_mm4 * 1e-12
    K = 384 * EI / span ** 3
    Ru = 16 * Mp / span
    m_st = (web[0] * web[1] + flange[0] * flange[1]) * 1e-6 * A["rho"] * span
    m_pl = (A["rho"] * tp_mm / 1000 + A["liner_kg_m2"]) * trib * span
    f = beam_factors()
    return dict(kind="stiffener", name=name, span_m=span, tributary_m=trib, web_mm=web, flange_mm=flange, plate_t_mm=tp_mm,
                I_mm4=I_mm4, M_p_nm=Mp, pna_from_plate_mm=round(zp, 3), K_n_per_m=K, R_u_n=Ru, x_el_m=Ru / K,
                mass_kg=m_st + m_pl, KL_e=f["KL_e"], KM_e=f["KM_e"], KL_p=f["KL_p"], KM_p=f["KM_p"],
                KLM_e=f["KM_e"] / f["KL_e"], KLM_p=f["KM_p"] / f["KL_p"], half_span_m=span / 2, loaded_area_m2=trib * span,
                limits=A["limits"]["stiffener"], limits_heavy=A["limits_heavy"]["stiffener"], face=face_of(name),
                statement_face=statement_face(name))


cap = ST["capsule"]
elements = [plate_element(pc) for pc in cap["panel_checks"] if pc["design_field"]]
sw = cap["side_wall_stiffener"]
elements.append(stiffener_element("side wall stiffener (130x6 + 70x8), governing tributary", [sw["spec"]["web_h_mm"], sw["spec"]["web_t_mm"]],
                                  [sw["spec"]["out_flange_w_mm"], sw["spec"]["out_flange_t_mm"]], P["wall_steel_mm"],
                                  P["cap_len"], sw["layout"]["governing_tributary_m"], sw["I_mm4"]))
rs = cap["roof_stiffener"]
elements.append(stiffener_element("roof stiffener (%gx%g + %gx%g)" % (rs["web_mm"][0], rs["web_mm"][1], rs["outer_flange_mm"][0], rs["outer_flange_mm"][1]),
                                  rs["web_mm"], rs["outer_flange_mm"], P["roof_steel_mm"], rs["span_m"], rs["tributary_m"], rs["I_mm4"]))
fs = cap["front_end_wall_stiffener"]
elements.append(stiffener_element("front end wall stiffener (%gx%g + %gx%g)" % (fs["web_mm"][0], fs["web_mm"][1], fs["outer_flange_mm"][0], fs["outer_flange_mm"][1]),
                                  fs["web_mm"], fs["outer_flange_mm"], P["wall_steel_mm"], fs["span_m"], fs["tributary_m"], fs["I_mm4"]))

loads = {c["id"]: dict(blast_load(c["W"], c["R"]), label=c["label"], faces=c["faces"]) for c in A["cases"]}
STANDOFF = dict(roof=P["cage_standoff_roof_m"], side=P["cage_standoff_side_m"], end=P["cage_standoff_end_m"])
THREAT = dict(roof=1.5, side=0.5, end=0.5)       # (b) and (c) charges, kg TNT eq.


def within(mu, th, lim):
    return bool((lim["mu"] is None or mu <= lim["mu"]) and th <= lim["theta_deg"])


def limit_ratio(mu, th, lim):
    return max(mu / lim["mu"] if lim["mu"] is not None else 0.0, th / lim["theta_deg"])


def respond(el, W, R, uf=None, lim=None):
    ld = blast_load(W, R, uf)
    F0 = ld["_pr"] * 1000 * el["loaded_area_m2"]
    r = sdof(el["mass_kg"], el["K_n_per_m"], el["R_u_n"], el["KLM_e"], el["KLM_p"], F0, ld["_td"])
    mu = r["x_max"] / el["x_el_m"]
    th = math.degrees(math.atan(r["x_max"] / el["half_span_m"]))
    lim = el["limits"] if lim is None else lim
    return dict(F0=F0, r=r, mu=mu, th=th, ok=within(mu, th, lim), td=ld["_td"])


def env_grid(s0):
    n = int(round((A["envelope_R_max_m"] - s0) / A["envelope_dR_m"]))
    return [round(s0 + A["envelope_dR_m"] * i, 4) for i in range(n + 1)]


def envelope(el, W, s0, lim=None):
    """Worst response over burst distances s0 .. 3 m against the limit set lim (default: the element's moderate limits)."""
    lim = el["limits"] if lim is None else lim
    worst = None
    for R in env_grid(s0):
        q = respond(el, W, R)
        key = limit_ratio(q["mu"], q["th"], lim)
        if worst is None or key > worst[0]:
            worst = (key, R, q)
    return dict(R_worst_m=worst[1], mu=round(worst[2]["mu"], 4), theta_deg=round(worst[2]["th"], 4),
                limit_ratio=round(worst[0], 4), within_limits=bool(worst[0] <= 1.0))


W_HI = 20.0                                   # bisection upper bound, kg


def w_max(el, s0, env=True, lim=None):
    """Largest charge (kg TNT eq.) the element survives within the limit set lim (default its moderate limits) at standoff
    s0 (point) or for every burst distance >= s0 (envelope). Bisection in log W, 1e-4 .. W_HI kg (W_HI returned if it
    survives that)."""
    grid = env_grid(s0) if env else [s0]
    lim = el["limits"] if lim is None else lim
    ok = lambda W: all(within(*(lambda q: (q["mu"], q["th"]))(respond(el, W, R)), lim) for R in grid)
    lo, hi = 1e-4, W_HI
    if not ok(lo):
        return 0.0
    if ok(hi):
        return hi
    for _ in range(30):
        md = (lo * hi) ** 0.5
        if ok(md):
            lo = md
        else:
            hi = md
    return lo


results = []
for el in elements:
    row = dict({k: (round(v, 6) if isinstance(v, float) else v) for k, v in el.items()}, cases={})
    for cid, ld in loads.items():
        q = respond(el, ld["W_kg"], ld["R_m"])
        t_ref = el["t_mm"] if el["kind"] == "plate" else el["plate_t_mm"]
        lim = el["limits"]
        cd = next(c for c in A["cases"] if c["id"] == cid)
        row["cases"][cid] = dict(F0_kn=round(q["F0"] / 1000, 3), T_ms=round(q["r"]["T"] * 1000, 4),
                                 td_over_T=round(ld["_td"] / q["r"]["T"], 5),
                                 dt_us=round(q["r"]["dt"] * 1e6, 4), x_max_mm=round(q["r"]["x_max"] * 1000, 3),
                                 x_el_mm=round(el["x_el_m"] * 1000, 3), mu=round(q["mu"], 4), theta_deg=round(q["th"], 4),
                                 yielded=q["r"]["yielded"], x_over_t=round(q["r"]["x_max"] * 1000 / t_ref, 3),
                                 within_limits=q["ok"], within_heavy=within(q["mu"], q["th"], el["limits_heavy"]),
                                 relevant_face=el["face"] in ld["faces"])
        if cd.get("envelope") and el["face"] in ld["faces"]:
            row["cases"][cid]["envelope"] = envelope(el, ld["W_kg"], ld["R_m"])
            row["cases"][cid]["envelope_heavy"] = envelope(el, ld["W_kg"], ld["R_m"], el["limits_heavy"])
    results.append(row)

# ---- protection limit (published as data for the documents) ----
prot = dict(elements={}, faces={})
for el, row in zip(elements, results):
    f = el["face"]
    wp, we = w_max(el, STANDOFF[f], env=False), w_max(el, STANDOFF[f], env=True)
    prot["elements"][el["name"]] = dict(kind=el["kind"], face=f, standoff_m=STANDOFF[f], threat_kg=THREAT[f],
                                        w_max_point_kg=round(wp, 4), w_max_envelope_kg=round(we, 4),
                                        fraction_of_threat=round(we / THREAT[f], 3), survives_threat=bool(we >= THREAT[f]))
for f in ("roof", "side", "end"):
    pl = {k: v for k, v in prot["elements"].items() if v["face"] == f and v["kind"] == "plate"}
    sf = {k: v for k, v in prot["elements"].items() if v["face"] == f and v["kind"] == "stiffener"}
    gp = min(pl, key=lambda k: pl[k]["w_max_envelope_kg"])
    gs = min(sf, key=lambda k: sf[k]["w_max_envelope_kg"]) if sf else None
    prot["faces"][f] = dict(standoff_m=STANDOFF[f], threat_kg=THREAT[f],
                            plates_w_max_kg=pl[gp]["w_max_envelope_kg"], governing_plate=gp,
                            stiffeners_w_max_kg=sf[gs]["w_max_envelope_kg"] if gs else None, governing_stiffener=gs,
                            face_w_max_kg=min([pl[gp]["w_max_envelope_kg"]] + ([sf[gs]["w_max_envelope_kg"]] if gs else [])),
                            plates_survive_threat=bool(pl[gp]["w_max_envelope_kg"] >= THREAT[f]))
_fr = prot["faces"]
prot["statement"] = (
    "Protection limit (SDOF screening, UFC 3-340-02 moderate-damage limits, incident pressure x %.2f model-uncertainty factor, "
    "every burst distance at or beyond the cage): roof plate fields survive %.2f kg TNT eq. at the %.2f m roof cage standoff "
    "(threat 1.5 kg); side-wall plate fields survive %.2f kg at the %.2f m side standoff (threat 0.5 kg); end-wall and rear-door "
    "fields survive %.3f kg at the %.2f m end standoff (threat 0.5 kg). Larger FPV HE warheads take the plates beyond the "
    "moderate-damage limits (deformation beyond moderate damage; this SDOF cannot say whether a plate ruptures). "
    "Stiffeners: roof %.3f kg, side %.3f kg, front end wall %.3f kg; %s." % (
        UF, _fr["roof"]["plates_w_max_kg"], STANDOFF["roof"], _fr["side"]["plates_w_max_kg"], STANDOFF["side"],
        _fr["end"]["plates_w_max_kg"], STANDOFF["end"], _fr["roof"]["stiffeners_w_max_kg"], _fr["side"]["stiffeners_w_max_kg"],
        _fr["end"]["stiffeners_w_max_kg"],
        ", ".join("the %s stiffeners are weaker than the %s plates (face limit %.3f kg)" % (f, f, _fr[f]["face_w_max_kg"])
                  for f in ("roof", "side", "end") if _fr[f]["stiffeners_w_max_kg"] is not None
                  and _fr[f]["stiffeners_w_max_kg"] < _fr[f]["plates_w_max_kg"]) or "no stiffener is weaker than its plates"))
prot["basis"] = ("w_max = largest charge with mu and theta within the element limits for every burst distance from the standoff "
                 "to %.1f m (step %.2f m); point value at the standoff alone also given; bisection in log W" %
                 (A["envelope_R_max_m"], A["envelope_dR_m"]))
prot["decision"] = dict(
    options=dict(i="side cage standoff up to 0.60 m (OAW <= 2.25 m)", ii="roof cage standoff up to 0.50 m (OAH <= 2.262 m)",
                 iii="heavier roof/side plate or closer stiffener spacing within the mass headroom keeping GP margin >= 8 %"),
    result="no option or combination within the bounds makes (b) and (c) pass; implemented the best combination: side "
           "standoff %.2f m, roof standoff %.2f m, %d roof stiffeners (pitch %.4f m); plates unchanged (roof %g mm, walls %g mm)"
           % (STANDOFF["side"], STANDOFF["roof"], P["roof_stiff_n"], P["cap_len"] / (P["roof_stiff_n"] + 1), P["roof_steel_mm"],
              P["wall_steel_mm"]),
    selection="maximise the smaller of (roof plate w_max / 1.5 kg, side plate w_max / 0.5 kg), then the other, within the "
              "mass headroom (GP margin >= 8 %) and the envelope bounds; the side wall is capped at 0.09 kg by the left-wall "
              "hatch field (2.5 x 0.65 m) at 0.60 m, and 7 mm side plate does not fit the headroom together with it",
    end_walls="no owner option covers the end standoff (kept %.2f m): the end walls and rear door are the weakest plates" % STANDOFF["end"])

# ---- V5 FINAL MODEL: threshold tables and plain-language protection statements ------------------------------------
# Two limit sets, same method as the protection limit (worst over every burst distance from the face standoff out to 3 m,
# incident pressure x the model-uncertainty factor): "moderate" = the element limits above; "heavy_no_breach" = the owner's
# heavy-damage / no-breach threshold (plates theta <= 12 deg; stiffeners mu <= 12, theta <= 10 deg).
SFACES = ("roof", "sides", "ends", "rear_door")
SF_STANDOFF = dict(roof="roof", sides="side", ends="end", rear_door="end")
REF_THREAT = dict(roof=dict(W=1.5, case="b", text="1.5 kg FPV HE top attack on the roof cage"),
                  sides=dict(W=0.5, case="c", text="0.5 kg at the side cage"),
                  ends=dict(W=0.5, case="c_end", text="0.5 kg at the end cage"),
                  rear_door=dict(W=0.5, case="c_end", text="0.5 kg at the end cage"))
EXTRA_CASES = dict(roof=["f3_roof"], sides=["e15_side", "f3_side"], ends=[], rear_door=[])
LIMIT_TEXT = dict(moderate="moderate damage (plates mu <= 10 and theta <= 6 deg; stiffeners mu <= 3 and theta <= 3 deg)",
                  heavy_no_breach="the heavy-damage / no-breach threshold (plates theta <= 12 deg; stiffeners mu <= 12 and "
                                  "theta <= 10 deg)")


def _lim(el, key):
    return el["limits"] if key == "moderate" else el["limits_heavy"]


thresholds = dict(method="largest charge (kg TNT eq.) with the element response within the limit set at EVERY burst distance "
                         "from the face cage standoff out to %.1f m (step %.2f m), incident pressure x %.2f; point value at "
                         "the standoff alone also given; bisection in log W, 1e-4 .. %g kg (a value of %g means 'at least')"
                         % (A["envelope_R_max_m"], A["envelope_dR_m"], UF, W_HI, W_HI),
                  sources="PDC-TR 06-08 (Rev 1, 2008) 'Single degree of freedom structural response limits for antiterrorism "
                          "design' and UFC 3-340-02 (2008) 'Structures to resist the effects of accidental explosions' response "
                          "categories; limit values APPROXIMATE (owner-set; tabulated values not re-verified for this revision)",
                  limit_sets=dict(moderate=dict(plate=A["limits"]["plate"], stiffener=A["limits"]["stiffener"]),
                                  heavy_no_breach=dict(plate=A["limits_heavy"]["plate"], stiffener=A["limits_heavy"]["stiffener"])),
                  tables={})
for key in ("moderate", "heavy_no_breach"):
    rows = {}
    for el in elements:
        f, lim = el["face"], _lim(el, key)
        s0 = STANDOFF[f]
        if key == "moderate":
            wp, we = prot["elements"][el["name"]]["w_max_point_kg"], prot["elements"][el["name"]]["w_max_envelope_kg"]
        else:
            wp, we = round(w_max(el, s0, env=False, lim=lim), 4), round(w_max(el, s0, env=True, lim=lim), 4)
        at = envelope(el, we, s0, lim) if we > 0 else None
        rows[el["name"]] = dict(kind=el["kind"], face=f, statement_face=el["statement_face"], standoff_m=s0,
                                mu_limit=lim["mu"], theta_limit_deg=lim["theta_deg"],
                                w_max_point_kg=wp, w_max_envelope_kg=we, at_least=bool(we >= W_HI),
                                at_threshold=None if at is None else dict(R_worst_m=at["R_worst_m"], mu=at["mu"],
                                                                         theta_deg=at["theta_deg"], limit_ratio=at["limit_ratio"]))
    thresholds["tables"][key] = rows


def face_limit(key, sf):
    rows = {k: v for k, v in thresholds["tables"][key].items() if v["statement_face"] == sf}
    pl = {k: v for k, v in rows.items() if v["kind"] == "plate"}
    st = {k: v for k, v in rows.items() if v["kind"] == "stiffener"}
    gp = min(pl, key=lambda k: pl[k]["w_max_envelope_kg"])
    gs = min(st, key=lambda k: st[k]["w_max_envelope_kg"]) if st else None
    face = min([pl[gp]["w_max_envelope_kg"]] + ([st[gs]["w_max_envelope_kg"]] if gs else []))
    return dict(plates_w_max_kg=pl[gp]["w_max_envelope_kg"], governing_plate=gp,
                stiffeners_w_max_kg=st[gs]["w_max_envelope_kg"] if gs else None, governing_stiffener=gs,
                face_w_max_kg=face, governed_by="stiffener" if gs and st[gs]["w_max_envelope_kg"] < pl[gp]["w_max_envelope_kg"] else "plate")


# case table: the reference and additional cases, every element of the loaded face, moderate and heavy verdicts (envelope)
CASE_IDS = ["b", "c", "c_end", "e15_side", "f3_side", "f3_roof"]
case_table = {}
for cid in CASE_IDS:
    ld = loads[cid]
    rows = []
    for el, row in zip(elements, results):
        if el["face"] not in ld["faces"]:
            continue
        cr = row["cases"][cid]
        rows.append(dict(element=el["name"], statement_face=el["statement_face"], point_mu=cr["mu"], point_theta_deg=cr["theta_deg"],
                         moderate=dict(cr["envelope"], verdict="within moderate damage" if cr["envelope"]["within_limits"]
                                       else "beyond moderate damage"),
                         heavy_no_breach=dict(cr["envelope_heavy"], verdict="within the no-breach threshold"
                                              if cr["envelope_heavy"]["within_limits"] else "beyond the no-breach threshold")))
    case_table[cid] = dict(label=ld["label"], W_kg=ld["W_kg"], R_m=ld["R_m"], rows=rows)


KIND = {el["name"]: el["kind"] for el in elements}


def face_case(cid, sf):
    rows = [r for r in case_table[cid]["rows"] if r["statement_face"] == sf]
    out_ = dict(case=cid, W_kg=loads[cid]["W_kg"], R_m=loads[cid]["R_m"],
                within_moderate=all(r["moderate"]["within_limits"] for r in rows),
                within_no_breach=all(r["heavy_no_breach"]["within_limits"] for r in rows),
                worst_moderate_ratio=max(r["moderate"]["limit_ratio"] for r in rows),
                worst_no_breach_ratio=max(r["heavy_no_breach"]["limit_ratio"] for r in rows))
    for kind in ("plate", "stiffener"):
        rk = [r for r in rows if KIND[r["element"]] == kind]
        out_[kind + "s"] = None if not rk else dict(
            within_moderate=all(r["moderate"]["within_limits"] for r in rk),
            within_no_breach=all(r["heavy_no_breach"]["within_limits"] for r in rk),
            worst_moderate_ratio=max(r["moderate"]["limit_ratio"] for r in rk),
            worst_no_breach_ratio=max(r["heavy_no_breach"]["limit_ratio"] for r in rk))
    return out_


SF_DESC = dict(roof="Roof (%g mm Armox 600T, %d transverse stiffeners, roof cage standoff %.2f m)"
                    % (P["roof_steel_mm"], P["roof_stiff_n"], STANDOFF["roof"]),
               sides="Side walls (%g mm Armox 600T, T and hatch-frame stiffeners, side cage standoff %.2f m)"
                     % (P["wall_steel_mm"], STANDOFF["side"]),
               ends="End walls (front and rear, %g mm Armox 600T, front end-wall stiffener, end cage standoff %.2f m)"
                    % (P["wall_steel_mm"], STANDOFF["end"]),
               rear_door="Rear door (%g mm effective, latched edges, end cage standoff %.2f m)"
                         % (ST["assumptions"]["ramp_eff_mm"], STANDOFF["end"]))


def _kg(v):
    return ("at least %g kg" % v) if v >= W_HI else ("%.3f kg" % v if v < 0.1 else "%.2f kg" % v)


def _v1(d):
    return ("within moderate damage" if d["within_moderate"] else
            ("beyond moderate damage but within the no-breach threshold" if d["within_no_breach"]
             else "beyond the no-breach threshold"))


def _verdict(fc):
    if fc["stiffeners"] is None or _v1(fc["plates"]) == _v1(fc["stiffeners"]):
        return _v1(fc)
    return "plate fields %s; stiffeners %s" % (_v1(fc["plates"]), _v1(fc["stiffeners"]))


protection_statement = {}
for sf in SFACES:
    mo, hv = face_limit("moderate", sf), face_limit("heavy_no_breach", sf)
    rt = REF_THREAT[sf]
    ref = face_case(rt["case"], sf)
    extra = [face_case(c, sf) for c in EXTRA_CASES[sf]]
    parts = ["%s, SDOF screening with the incident pressure x %.2f and the worst burst distance from the cage out to %.0f m."
             % (SF_DESC[sf], UF, A["envelope_R_max_m"]),
             "Largest charge survived without exceeding %s: %s TNT eq. (plate fields %s%s)."
             % (LIMIT_TEXT["moderate"], _kg(mo["face_w_max_kg"]), _kg(mo["plates_w_max_kg"]),
                ", stiffeners %s" % _kg(mo["stiffeners_w_max_kg"]) if mo["stiffeners_w_max_kg"] is not None else ""),
             "Largest charge survived without exceeding %s: %s TNT eq. (plate fields %s%s)."
             % (LIMIT_TEXT["heavy_no_breach"], _kg(hv["face_w_max_kg"]), _kg(hv["plates_w_max_kg"]),
                ", stiffeners %s" % _kg(hv["stiffeners_w_max_kg"]) if hv["stiffeners_w_max_kg"] is not None else ""),
             "Reference threat %s (%.1f kg at %.2f m): %s." % (rt["text"], rt["W"], ref["R_m"], _verdict(ref))]
    for ec in extra:
        parts.append("%s: %s." % (loads[ec["case"]]["label"].split(") ", 1)[1], _verdict(ec)))
    parts.append("This is an SDOF screening model, not a test: it does not predict fracture of the Armox 600T (a low-elongation "
                 "armour steel), of the welds or of the fasteners, ignores fragments, and the damage thresholds are approximate "
                 "(PDC-TR 06-08 / UFC 3-340-02 response categories).")
    protection_statement[sf] = dict(
        standoff_m=STANDOFF[SF_STANDOFF[sf]],
        moderate=dict(mo, limits=LIMIT_TEXT["moderate"]), heavy_no_breach=dict(hv, limits=LIMIT_TEXT["heavy_no_breach"]),
        reference_threat=dict(rt, R_m=ref["R_m"], within_moderate=ref["within_moderate"], within_no_breach=ref["within_no_breach"],
                              worst_moderate_ratio=ref["worst_moderate_ratio"], worst_no_breach_ratio=ref["worst_no_breach_ratio"]),
        additional_cases=extra,
        screening_note="SDOF screening model, not a test; does not predict Armox 600T fracture",
        protection_statement=" ".join(parts))

# ---- integrator validation against closed forms (elastic, then elastic-plastic impulsive) ----
_M, _K = 100.0, 4.0e6
_T = 2 * math.pi * math.sqrt(_M / _K)
_w = 2 * math.pi / _T
_F = 1.0e4
step = sdof(_M, _K, 1e30, 1.0, 1.0, _F, 1e3 * _T, t_end_min=3 * _T)        # long triangular pulse ~ step load
_I = 50.0                                                                  # N.s, delivered in td = T/1000
short = sdof(_M, _K, 1e30, 1.0, 1.0, 2 * _I / (_T / 1000), _T / 1000)
_Ru = 0.25 * _I * _w                                                       # forces yielding: elastic peak would be I/(m w) = 4 x_el
ep = sdof(_M, _K, _Ru, 1.0, 1.0, 2 * _I / (_T / 1000), _T / 1000)
validation = dict(
    model=dict(M_kg=_M, K_n_per_m=_K, T_s=round(_T, 8)),
    step_load=dict(F_n=_F, x_static_m=_F / _K, x_max_m=step["x_max"], dlf=round(step["x_max"] / (_F / _K), 5), dlf_exact=2.0,
                   note="triangular pulse with td = 1000 T approximates a step; exact DLF 2 for an undamped elastic SDOF"),
    short_impulse=dict(I_ns=_I, td_over_T=0.001, x_max_m=short["x_max"], x_exact_m=_I / (_M * _w),
                       ratio=round(short["x_max"] / (_I / (_M * _w)), 5), note="x = I / (m omega) for td << T"),
    elastic_plastic_impulse=dict(I_ns=_I, R_u_n=_Ru, x_el_m=_Ru / _K, x_max_m=ep["x_max"],
                                 x_exact_m=_I ** 2 / (2 * _M * _Ru) + _Ru / _K / 2,
                                 ratio=round(ep["x_max"] / (_I ** 2 / (2 * _M * _Ru) + _Ru / _K / 2), 5),
                                 note="energy balance I^2/(2m) = R_u (x_m - x_el/2) for td << T"))

kg_points = [dict(Z=Z, ps_over_p0_formula=round(kg_ps_ratio(Z), 4), ps_kpa_formula=round(kg_ps_ratio(Z) * A["p0_kpa"], 3),
                   ps_kpa_dlubal=round(dlubal_ps_kpa(Z), 3),
                   td_over_W13_ms_formula=round(kg_td_scaled_ms(Z), 5),
                   mills_1987_ps_kpa=round(mills_ps_kpa(Z), 3),
                   formula_over_mills=round(kg_ps_ratio(Z) * A["p0_kpa"] / mills_ps_kpa(Z), 4))
             for Z in A["formula_points_Z"]]

survival = {}
for row in results:
    survival[row["name"]] = dict(
        survives=[cid for cid, c in row["cases"].items() if c["within_limits"]],
        fails=[cid for cid, c in row["cases"].items() if not c["within_limits"]],
        relevant_cases=[cid for cid, c in row["cases"].items() if c["relevant_face"]],
        relevant_fails=[cid for cid, c in row["cases"].items() if c["relevant_face"] and not c["within_limits"]],
        relevant_fails_envelope=[cid for cid, c in row["cases"].items() if c["relevant_face"] and "envelope" in c
                                 and not c["envelope"]["within_limits"]])

out = dict(
    scope="SDOF far-field/near-field idealisation; NOT a validated blast FE. Ignores fragments (the AEP-55 artillery levels "
          "are fragment levels; case (a) is only their blast companion), clearing, confinement, the cage and net, oblique "
          "incidence (normal reflection everywhere), membrane action, strain rate. Does NOT cover the mine case.",
    load_model="Kinney & Graham (1985) closed forms; incident pressure x %.2f model-uncertainty factor (Wang et al. 2022 "
               "validation); ideal-gas Rankine-Hugoniot normal reflection from the factored incident pressure (non-conservative "
               "at high overpressure: real-gas factors exceed 8); triangular pulse with the free-air duration" % UF,
    response_model="Biggs / UFC 3-340-02 equivalent SDOF, elastic-perfectly-plastic, K_LM elastic then plastic, central "
                   "differences",
    assumptions={k: v for k, v in A.items() if k != "cases"}, cases=[{k: v for k, v in ld.items() if not k.startswith("_")}
                                                                     | dict(id=cid) for cid, ld in loads.items()],
    case_definitions=A["cases"], standoffs_m=STANDOFF, threats_kg=THREAT,
    kinney_graham_validation=KGV, kinney_graham_formula_points=kg_points, model_uncertainty_factor=UF,
    integrator_validation=validation,
    elements=results, survival=survival, protection_limit=prot,
    damage_thresholds=thresholds, case_table=case_table, protection_statement=protection_statement,
    v5_first_pass_record=dict(
        note="V5 first pass as published before this follow-up (no uncertainty factor; (b) at 1.0 m on the 3-stiffener roof, "
             "(c) at 0.40 m): relevant-face results of the plate fields, theta deg / within limits",
        roof_field_b=[8.98, False], side_right_c=[7.21, False], side_left_c=[9.33, False], front_end_wall_c=[7.03, False],
        rear_header_c=[3.90, True], rear_sill_c=[1.01, True], rear_door_c=[8.34, False]),
    notes=["the response is not monotonic in burst distance in the near field (the KG free-air duration makes the "
           "triangular-pulse impulse fall as Z falls): single-point results at the standoff can be unconservative; the "
           "envelope over all burst distances at or beyond the standoff is the basis of the protection limit",
           "the uncertainty factor is validated only for 9..100 kPa incident pressure at Z about 2.7..11; cases (b) and (c) "
           "are extrapolations far outside that range",
           "x_over_t >> 1 means the bending-only SDOF is far outside small-deflection validity: real plates carry load "
           "in membrane tension (smaller deflection than computed, but edge/weld tension not captured)",
           "Armox 600T has low elongation; the ductility limits are for structural steel and do not exclude cracking",
           "a surface burst on soil is commonly treated with an enhanced charge factor of about 1.8 (not modelled)",
           "uniform peak pressure over each field: very conservative for the near-field cases (b) and (c) on long fields"])
with open(os.path.join(HERE, "blast_sdof.json"), "w") as f:
    json.dump(out, f, indent=2)

if __name__ == "__main__":
    for cid, ld in loads.items():
        print("%-4s Z %.3f ps %.1f kPa pr %.1f kPa td %.4f ms I %.1f Pa.s" % (cid, ld["Z"], ld["ps_kpa"], ld["pr_kpa"], ld["td_ms"], ld["impulse_pa_s"]))
    for row in results:
        print(row["name"][:60])
        for cid, c in row["cases"].items():
            print("   %-4s x %.2f mm (x_el %.2f) mu %.3f theta %.2f deg %s%s" % (cid, c["x_max_mm"], c["x_el_mm"], c["mu"], c["theta_deg"],
                  "OK" if c["within_limits"] else "EXCEEDS", "" if c["relevant_face"] else " (other face)"))
    print("validation:", validation["step_load"]["dlf"], validation["short_impulse"]["ratio"], validation["elastic_plastic_impulse"]["ratio"])
    print("KG vs Wang 2022: ratio min %.4f max %.4f mean %.4f -> factor %.2f; TNT factor %.4f..%.4f; Dlubal max diff %.2e"
          % (KGV["ratio_min"], KGV["ratio_max"], KGV["ratio_mean"], UF, KGV["implementation_check"]["paper_kg_reproduced_with_single_tnt_factor"]["min"],
             KGV["implementation_check"]["paper_kg_reproduced_with_single_tnt_factor"]["max"], KGV["implementation_check"]["dlubal"]["max_rel_diff_same_p0"]))
    print(prot["statement"])
    for key, tab in thresholds["tables"].items():
        print(key)
        for k, v in tab.items():
            print("  %-60s %-9s s %.2f  point %.4f env %.4f kg%s" % (k[:60], v["statement_face"], v["standoff_m"], v["w_max_point_kg"],
                  v["w_max_envelope_kg"], "" if v["at_threshold"] is None else "  (at threshold mu %.2f theta %.2f deg at %.2f m)"
                  % (v["at_threshold"]["mu"], v["at_threshold"]["theta_deg"], v["at_threshold"]["R_worst_m"])))
    for cid, ct in case_table.items():
        print(cid, ct["label"])
        for r in ct["rows"]:
            print("  %-60s mod %.3f %-5s  heavy %.3f %s" % (r["element"][:60], r["moderate"]["limit_ratio"], r["moderate"]["within_limits"],
                  r["heavy_no_breach"]["limit_ratio"], r["heavy_no_breach"]["within_limits"]))
    for sf, ps in protection_statement.items():
        print(sf.upper() + ":", ps["protection_statement"])
    for k, v in prot["elements"].items():
        print("  %-60s %-5s s %.2f  w_max point %.4f env %.4f kg" % (k[:60], v["face"], v["standoff_m"], v["w_max_point_kg"], v["w_max_envelope_kg"]))
