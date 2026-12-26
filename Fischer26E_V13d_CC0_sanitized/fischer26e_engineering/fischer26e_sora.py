#!/usr/bin/env python3
"""
Fischer 26E — THE SAFETY CASE: SORA 2.5 GROUND AND AIR RISK, LAYER 3 (`sora`)
===============================================================================

Revision 13. `sys` carries a catastrophic rate of class figures against a 1e-6 objective and R-SYS-11 demands a SORA ground-risk
case. This module runs the JARUS SORA 2.5 determination on the aircraft as the package defines it: the intrinsic ground risk
class from the span and the dive speed, the mitigations the design can claim (the canopy is M2), the air risk class from the
airspace the flight is in, and the SAIL that results. It is computed for three operations: the flight-test programme on a
controlled ground area inside segregated airspace, the same programme outside segregated airspace, and a rural overwatch
sortie. The theatre sortie (a war zone) is outside any civil SORA and is not assessed.

What is CITED (JARUS SORA 2.5 main body, as transcribed by the Norwegian CAA calculator; the AEC-to-ARC table as published by
ENAC): the iGRC table, the speed caps per dimension column, the mitigation credits, the SAIL table, the initial ARC per
airspace environment. What is ASSUMED: the population densities of the three operations and the robustness the operator
can demonstrate for each mitigation. What is NOT here: the OSO-versus-SAIL robustness table (24 OSOs; the titles are listed,
the levels must be read from the SORA 2.5 main body) and any tactical mitigation performance requirement.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_rec as rec
import fischer26e_ftp as ftp
import fischer26e_ops as ops

G0 = pd.G0
MTOW = pd.MTOW
LISTING_W = 92
from owner_line import OWNER_LINE, OWNER_LINE_SVG  # inventor + rights owner (rev 13c)


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


# ───────────────────────────────────────────── 1. the aircraft's column (CITED tables)
DIM_COLUMNS_M = (1.0, 3.0, 8.0, 20.0, 40.0)                 # m, max characteristic dimension — CITED SORA 2.5
SPEED_CAPS_M_S = (25.0, 35.0, 75.0, 120.0, 200.0)          # m/s, the speed each column may not exceed — CITED
DENSITY_ROWS = ("controlled ground area", "< 5 /km2", "< 50 /km2", "< 500 /km2", "< 5,000 /km2", "< 50,000 /km2", "> 50,000 /km2")
IGRC_TABLE = (                                              # rows x columns — CITED SORA 2.5 Table (iGRC)
    (1, 1, 2, 3, 3),
    (2, 3, 4, 5, 6),
    (3, 4, 5, 6, 7),
    (4, 5, 6, 7, 8),
    (5, 6, 7, 8, 9),
    (6, 7, 8, 9, 10),
    (7, 8, None, None, None),                               # None: not part of SORA
)
MAX_DIM_M = pd.B_SPAN                                       # the span is the largest dimension
V_MAX_EAS = sd.V_D                                          # m/s EAS, the dive speed the structure is cleared to
SIGMA_STATION = pd.isa(pd.H_AGL_DESIGN + pd.FIELD_ELEV_DESIGN)[0] / pd.RHO_SL   # ISA density ratio at station height
V_MAX_TAS = V_MAX_EAS / math.sqrt(SIGMA_STATION)            # m/s TAS at station height
COL = next(i for i, d in enumerate(DIM_COLUMNS_M) if MAX_DIM_M <= d)
SPEED_OK = V_MAX_TAS <= SPEED_CAPS_M_S[COL]

# ───────────────────────────────────────────── 2. mitigations (CITED credits, ASSUMED robustness)
M2_CREDIT = {"none": 0, "medium": -1, "high": -2}           # CITED: effects of impact dynamics reduced (the canopy)
M1A_CREDIT = {"none": 0, "low": -1, "medium": -2}           # CITED: sheltering
M1B_CREDIT = {"none": 0, "medium": -1, "high": -2}          # CITED: operational restrictions
M1C_CREDIT = {"none": 0, "low": -1}                         # CITED: ground observation
# The canopy: 4-stage reefed cross, airbag, sink rec.V_SINK; released by the Lua at modes' ceiling or on command, and on
# every flight. SORA 2.5 M2 "medium" needs the system demonstrated (drop tests: ftp N_DROPS_QUAL) and the failure modes
# analysed; "high" needs certified/independent validation. The package can support "medium" after ftp; it claims nothing before.
M2_ROBUSTNESS_AFTER_FTP = "medium"
M2_ROBUSTNESS_NOW = "none"
V_SINK = rec.V_SINK
N_DROPS_QUAL = ftp.N_DROPS_QUAL

# ───────────────────────────────────────────── 3. air risk (CITED AEC table) and SAIL (CITED)
# initial ARC by airspace environment (SORA AEC table, as published by ENAC)
ARC_BY_ENV = {
    "atypical / segregated airspace": "a",
    "> FL600": "b",
    "airport/heliport environment, class B/C/D": "d",
    "airport/heliport environment, class E/F/G": "c",
    "> 500 ft AGL, Mode-S veil / TMZ": "d",
    "> 500 ft AGL, controlled airspace": "d",
    "> 500 ft AGL, uncontrolled, urban": "c",
    "> 500 ft AGL, uncontrolled, rural": "c",
    "< 500 ft AGL, controlled airspace": "c",
    "< 500 ft AGL, uncontrolled, urban": "c",
    "< 500 ft AGL, uncontrolled, rural": "b",
}
SAIL_TABLE = {                                              # final GRC -> (ARC-a, b, c, d) — CITED SORA 2.5
    1: ("I", "II", "IV", "VI"), 2: ("I", "II", "IV", "VI"), 3: ("II", "II", "IV", "VI"),
    4: ("III", "III", "IV", "VI"), 5: ("IV", "IV", "IV", "VI"), 6: ("V", "V", "V", "VI"), 7: ("VI", "VI", "VI", "VI"),
}
H_STATION_FT = pd.H_AGL_DESIGN / 0.3048


def igrc(density_row):
    v = IGRC_TABLE[DENSITY_ROWS.index(density_row)][COL]
    if v is None:
        raise ValueError("not part of SORA")
    return v


def sail(final_grc, arc):
    if final_grc > 7:
        return "certified"
    return SAIL_TABLE[max(1, final_grc)]["abcd".index(arc)]


def assess(name, density_row, env_key, m2, m1a="none", m1b="none", m1c="none"):
    g0 = igrc(density_row)
    credit = M2_CREDIT[m2] + M1A_CREDIT[m1a] + M1B_CREDIT[m1b] + M1C_CREDIT[m1c]
    g = max(1, g0 + credit)
    arc = ARC_BY_ENV[env_key]
    return dict(name=name, density=density_row, igrc=g0, credit=credit, grc=g, env=env_key, arc=arc, sail=sail(g, arc), m2=m2)


# the three operations (densities ASSUMED; the test range is a controlled ground area by definition)
OPS = [
    assess("flight test, controlled ground area, segregated airspace (TRA/TSA)", "controlled ground area",
           "atypical / segregated airspace", M2_ROBUSTNESS_NOW),
    assess("flight test, controlled ground area, no segregation, rural class G", "controlled ground area",
           "> 500 ft AGL, uncontrolled, rural", M2_ROBUSTNESS_NOW),
    assess("overwatch sortie, rural < 50 /km2, class G, canopy demonstrated", "< 50 /km2",
           "> 500 ft AGL, uncontrolled, rural", M2_ROBUSTNESS_AFTER_FTP),
    assess("overwatch sortie, rural < 500 /km2, class G, canopy demonstrated", "< 500 /km2",
           "> 500 ft AGL, uncontrolled, rural", M2_ROBUSTNESS_AFTER_FTP),
]

# the 24 OSOs — titles CITED (JARUS SORA Annex E); the required robustness per SAIL is NOT transcribed here
OSO_TITLES = (
    "operator is competent and/or proven", "UAS manufactured by competent and/or proven entity",
    "UAS maintained by competent and/or proven entity", "UAS developed to authority-recognised design standards",
    "UAS designed considering system safety and reliability", "C3 link characteristics appropriate for the operation",
    "inspection of the UAS to ensure consistency to the ConOps", "operational procedures defined, validated, adhered to (technical)",
    "remote crew trained and current, abnormal/emergency (technical)", "safe recovery from technical issue",
    "procedures to handle deterioration of external systems", "UAS designed to manage deterioration of external systems",
    "external services adequate to the operation", "operational procedures (human error)", "remote crew trained (human error)",
    "multi-crew coordination", "remote crew fit to operate", "automatic protection of the flight envelope from human error",
    "safe recovery from human error", "human-factors evaluation of the HMI", "operational procedures (adverse conditions)",
    "crew trained to identify and avoid critical environmental conditions", "environmental conditions defined, measurable, adhered to",
    "UAS designed and qualified for adverse environmental conditions",
)
# what the package already holds against each OSO, where it holds anything (an index, not a compliance claim)
OSO_EVIDENCE = {
    4: "LAYER3-SPEC, provable_claims, test_26e (no authority-recognised standard adopted)",
    5: f"sys LAMBDA_CAT {sysm.LAMBDA_CAT:.1e}/FH class figures; modes failsafe matrix",
    6: "sys C2 budget, aj J/S, icd DATA_LINKS",
    7: "mfg ATP (61 lines), 26E-QA-PLAN",
    8: "26E-OPERATING-MANUAL, modes STATES", 10: "modes FAILSAFES, rec canopy on every flight",
    11: "nav GNSS-denied design case, modes link-loss rows", 12: "nav EKF source sets, hard dependency audit",
    13: "nav R-NAV-8 (Starlink terms open)", 14: "26E-OPERATING-MANUAL",
    16: "gcs SEATS", 18: "modes fence, ardu parameter set", 19: "modes RECOVER NOW / DEPLOY NOW",
    21: "env, wind, ops limits in the manual", 23: "manual limits table", 24: "env (cold, hot, icing not cleared)",
}
LAMBDA_CAT = sysm.LAMBDA_CAT

REQUIREMENTS = [
    ("R-SORA-1", "programme", f"The flight-test programme shall be flown on a controlled ground area inside segregated airspace: SAIL {OPS[0]['sail']} "
                              f"against SAIL {OPS[1]['sail']} without segregation (ARC-{OPS[1]['arc']} above 500 ft in class G)."),
    ("R-SORA-2", "programme", f"Claim M2 at 'medium' only after the {N_DROPS_QUAL} qualification drops of ftp and a failure-mode analysis of the "
                              f"canopy sequence; until then the final GRC carries no canopy credit."),
    ("R-SORA-3", "programme", f"An overwatch sortie over rural ground at 3,200 m AGL in class G is ARC-c and SAIL {OPS[2]['sail']} even at < 50 /km2: "
                              "the air risk, not the ground risk, sets the SAIL; strategic airspace mitigation (segregation) is the only "
                              "lever the package offers (no detect-and-avoid is specified)."),
    ("R-SORA-4", "programme", "Read the OSO robustness levels for the resulting SAIL from the SORA 2.5 main body and map each to the evidence "
                              "index of section 5; the package does not assert compliance with any OSO."),
    ("R-SORA-5", "programme", f"The catastrophic rate of {LAMBDA_CAT:.1e}/FH (sys, class figures) against a 1e-6 objective is independent of "
                              "SORA and remains open (R-SYS-11)."),
]

ASSUMPTIONS = [
    ("population densities of the three operations", "placeholders for the real density map of the test range and theatre"),
    (f"SIGMA_STATION {SIGMA_STATION:.3f} for the TAS cap check", "ISA density ratio at the station height"),
    ("M2 robustness 'medium' after ftp", "the operator must still show the demonstration to the authority"),
    ("class G above the test range", "airspace classification to be confirmed with the AIP"),
]


def report():
    _hdr("0. SUMMARY — SORA 2.5 on the aircraft as defined")
    print(f"  max dimension {MAX_DIM_M:.2f} m -> {DIM_COLUMNS_M[COL]:.0f} m column (speed cap {SPEED_CAPS_M_S[COL]:.0f} m/s; V_D {V_MAX_EAS:.1f} m/s EAS = "
          f"{V_MAX_TAS:.1f} m/s TAS at station: {'inside' if SPEED_OK else 'OUTSIDE'} the cap)")
    for o in OPS:
        print(f"  {o['name']}\n      iGRC {o['igrc']} ({o['density']}), credit {o['credit']:+d} (M2 {o['m2']}) -> GRC {o['grc']}; ARC-{o['arc']} -> SAIL {o['sail']}")
    _hdr("1. THE iGRC TABLE (CITED)")
    print("  " + " " * 24 + "".join(f"{d:>7.0f} m" for d in DIM_COLUMNS_M))
    for r, row in zip(DENSITY_ROWS, IGRC_TABLE):
        print(f"  {r:24s}" + "".join(f"{(str(v) if v is not None else '-'):>9s}" for v in row))
    _hdr("2. MITIGATIONS")
    print(f"  M2 (canopy, {V_SINK:.1f} m/s sink, airbag): none now, medium after {N_DROPS_QUAL} qualification drops; M1(A/B/C) not claimed")
    _hdr("3. AIR RISK (CITED AEC table) — station height {:.0f} ft AGL".format(H_STATION_FT))
    for k, v in ARC_BY_ENV.items():
        print(f"  ARC-{v}  {k}")
    _hdr("4. SAIL TABLE (CITED)")
    for g, row in SAIL_TABLE.items():
        print(f"  GRC {g}: " + "  ".join(f"ARC-{a} {s_}" for a, s_ in zip("abcd", row)))
    _hdr("5. OSO EVIDENCE INDEX (titles CITED; levels per SAIL not transcribed)")
    for i, t in enumerate(OSO_TITLES, 1):
        print(f"  OSO#{i:02d} {t:66s} {OSO_EVIDENCE.get(i, '-')}")
    print(f"  {OWNER_LINE}")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(DIM_COLUMNS_M[COL] == 8.0, "the 26E is in the 8 m column")
    ok(SPEED_OK, "dive speed inside the column's cap")
    ok(all(len(r) == 5 for r in IGRC_TABLE) and len(IGRC_TABLE) == 7, "iGRC table shape")
    ok(all(IGRC_TABLE[i][j] < IGRC_TABLE[i + 1][j] for i in range(5) for j in range(5)), "iGRC rises with density")
    ok(sail(2, "a") == "I" and sail(5, "c") == "IV" and sail(4, "b") == "III", "SAIL table spot checks")
    ok(OPS[0]["sail"] < OPS[1]["sail"] or OPS[0]["sail"] == "I", "segregation lowers the test SAIL")
    ok(OPS[2]["arc"] == "c", "rural class G above 500 ft is ARC-c")
    ok(len(OSO_TITLES) == 24, "24 OSOs")
    ok(len({r[0] for r in REQUIREMENTS}) == len(REQUIREMENTS), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `sora`: THE SAFETY CASE, SORA 2.5 (revision 13)")
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        print(f"  {t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
