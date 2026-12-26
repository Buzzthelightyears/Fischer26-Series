#!/usr/bin/env python3
"""
Fischer 26E — THE ENVIRONMENT: COLD SOAK, HOT DAY, ICING, THE HEATER ENERGY
===========================================================================

The thermal and atmospheric-environment layer of the 26E package. It closes
R-PD-PACK-T (the pack heater energy at the cold corner, which layer 1 states
is NOT in its budget) and R-PD-SL-T (the Starlink Mini's -30 C rating against
a -40 C envelope), puts a number on the arctic on-station time WITH the
heater that layer 1 prints without it, and writes the operating limits the
aircraft carries in cloud and in the Sahel sun. Imports layer 1
(`fischer26e_pd.py`) and layer 2 (`fischer26e_sd.py`) and never redefines a
number that exists there; makes a GUARDED import of the layer-3 `install`
module for the pack's built geometry, heat capacity and self-heating, and
carries stated placeholders when it is absent.

WHAT THIS IS
------------
Four environmental cases computed on one lumped thermal network of the pod:
  1. COLD SOAK. The pack as a lumped capacitance inside stated insulation
     inside the pod, the pod skin convecting to the free stream at the derived
     cruise speed and radiating to the sky. The steady heater power that holds
     the cells above +5 C, the pre-launch warm-up from a -40 C soak, the
     in-flight heater energy over the whole shift, and the on-station time
     WITH the heater by calling `pd.endurance_at(hotel=...)`, for both cells on
     the same basis. The cryocooler's cool-down and input power at cold, the
     gimbal's bearing grease, the servos, the Starlink Mini's enclosure, the
     pitot probe's anti-ice power and the total air temperature.
  2. ICING. A stated design icing envelope (FAR 25 Appendix C continuous
     maximum), the collection efficiency of the wing's leading edge by the
     Langmuir-Blodgett/Finstad cylinder correlation (ISO 12494), the accretion
     rate, the ice mass after a stated exposure, the C_Lmax and drag penalty
     from a stated band, what it does to the 1.3 Vs margin and the endurance,
     the anti-ice power a wing would need, and the operating limit because the
     aircraft cannot carry it.
  3. HOT DAY. Solar soak on the skin at +50 C with a stated absorptivity, the
     pod's internal temperature static and in flight, the pack's soak toward
     its allowable, the ESC's derate (from `install` where present), the
     cryocooler's heat rejection, and dust on the turret window.
  4. THE CORNERS. On-station hours at every corner of the envelope WITH the
     environmental loads, against the on-station requirement layer 1 carries
     (`pd.T_ONSTATION_REQ`), on layer 1's adopted cold corner (revision 3,
     below); rev 2's ISA-55 reading survives only as a labelled sensitivity.

RE-BASELINE 2 (2026-09-28): re-run on layer 1's re-sized aircraft and its
2.0 h requirement. Layer 1 now carries this file's heater mass as a CITED
snapshot (`pd.HEATER_MASS`); section 11 re-derives it on this aircraft. The
icing operating limit R-ENV-7 is exported as data (`R_ENV_7`,
`OPERATING_LIMITS`, `icing_limit_applies()`) for `ops` to own and `fcs` to
enforce.

REVISION 3 (2026-09-29, cross-audit A-25 / A-24): layer 1 now DEFINES the cold
corner. `pd.DT_COLD` is the ISA offset that puts -40 C static air at the station
altitude; `pd.DT_COLD_GROUND` puts -40 C at the design field. Every in-flight
cold case here runs on pd.DT_COLD; every ground case (the pack and turret soak,
the warm-up on the umbilical, the unpowered hold, the turret's pre-heat, the
cooler's ground cool-down) runs on pd.DT_COLD_GROUND: the aircraft soaks at
-40 C on the ground, then climbs into -40 C air at station. Rev 2's "definition
problem" and its dual verdict are gone; ISA-55 at every altitude is kept only as
a SENSITIVITY row. Layer 1 now states the 1.5 h requirement IN CLEAR AIR: the
iced sortie below is the published consequence of flying in cloud, not a
failure of the requirement.

WHAT THIS IS NOT
----------------
Not a CFD conjugate heat transfer solution, not an ice-accretion code
(LEWICE-class), not a cell electrochemistry model. Where the honest answer is a
test — a cold chamber, an icing tunnel, a cell on a bench at -40 C — this file
states a REQUIREMENT `R-ENV-<n>` with an acceptance number rather than a
computed margin. Nothing here has been soaked, iced or flown.

METHOD AND SOURCES
------------------
Convection by the standard correlations (Incropera & DeWitt, *Fundamentals of
Heat and Mass Transfer*, ch. 7 and 9: mixed laminar/turbulent flat plate,
Churchill-Bernstein cylinder in cross-flow, Whitaker sphere, Morgan and
Churchill-Chu natural convection), radiation linearised about the surface
temperature. The pack and pod as a two-node lumped network (Biot number
checked). Droplet collection by the Finstad, Lozowski & Gates (1988)
parametrisation of Langmuir-Blodgett, as carried in ISO 12494 Annex; the
icing envelope from FAR 25 Appendix C; the iced-airfoil penalty band from the
Bragg, Broeren & Blumenthal review (*Progress in Aerospace Sciences* 41,
2005) and stated as a band. The cryocooler as a Carnot-fraction machine
calibrated to layer 1's steady 25 W at room temperature. Grease viscosity by
the Walther/ASTM D341 equation on two stated points and bearing torque by
the Palmgren viscous term. Anything assumed rather than derived or cited is
marked ASSUMED in the output and listed at the end.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd

try:                                   # layer-3 sibling: used when present, never required
    import fischer26e_install as install
    HAVE_INSTALL = True
except Exception:                      # ImportError, or a sibling that fails to import
    install = None
    HAVE_INSTALL = False

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW                         # asserted == pd.MTOW in selfcheck()
S = pd.S_REF
B = pd.B_SPAN
MAC = pd.MAC
V_CRUISE_TAS = pd.V_CRUISE_DESIGN      # m/s TAS at 3,700 m — DERIVED, R-PD-VC
V_CRUISE_EAS = pd.V_CRUISE_EAS
HOTEL_W = pd.HOTEL_W
PACK = pd.PACK
T_REF_K = install.T_REF_K if HAVE_INSTALL else 273.15
SIGMA_SB = 5.670e-8                    # W/m^2 K^4
PR_AIR = 0.71                          # Prandtl number of air, 200-350 K
CP_AIR = 1005.0                        # J/kg K
K_AIR_300 = 0.0263                     # W/m K at 300 K (Incropera table A.4)
K_AIR_EXP = 0.85                       # k ~ T^0.85 over 200-400 K — fit to the same table
L_FUSION = 334e3                       # J/kg, ice
L_VAPOUR = 2.5e6                       # J/kg, water at 0-20 C
CP_WATER = 4186.0                      # J/kg K
CP_ICE = 2100.0                        # J/kg K
RHO_WATER = 1000.0                     # kg/m^3


def _hotel(sub):
    """The hotel-load row of layer 1 whose name contains `sub` (W)."""
    for name, w, _ in pd.HOTEL_ITEMS:
        if sub in name:
            return w
    raise KeyError(sub)


P_CRYO_STEADY_W = _hotel("cryocooler")          # 25 W, F.7E table
P_STARLINK_W = _hotel("Starlink")               # 30 W mean
P_GIMBAL_MOTORS_W = _hotel("stabilisation")     # 10 W mean
P_GIMBAL_ELEC_W = _hotel("gimbal electronics")  # 5 W
P_JETSON_W = _hotel("Jetson")
P_FC_W = _hotel("flight controller")
P_SERVO_BMS_W = _hotel("servo quiescent")
Q_POD_INTERNAL_W = P_JETSON_W + P_FC_W + P_SERVO_BMS_W   # dissipated INSIDE the pod, in flight
#   (Starlink is dorsal, the gimbal is the turret, the mast RF suite is in the
#    wing pods, the dome is dorsal: all outside the pod air) — a layout reading
T_DESC_H = pd.MISSION["E_desc"] / pd.HOTEL_W              # the glide-down, h (layer 1's polar-derived glide at V_Cmax, rev 6)
E_STATION_AVAIL_WH = (pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC)
                      - pd.MISSION["E_climb"] - pd.MISSION["E_desc"])  # what the station may spend, ISA


# ═══════════════════════════════════ 0. air properties, convection, radiation
def k_air(T_K):
    """Thermal conductivity of air, W/m K."""
    return K_AIR_300 * (T_K / 300.0) ** K_AIR_EXP


def mu_air(T_K):
    """Sutherland, the same law layer 1's isa() uses."""
    return pd.MU_SL * (T_K / pd.T_SL) ** 1.5 * (pd.T_SL + 110.4) / (T_K + 110.4)


def nu_air(T_K, rho):
    return mu_air(T_K) / rho


def alpha_air(T_K, rho):
    return k_air(T_K) / (rho * CP_AIR)


def h_rad(eps, T_s_K, T_env_K):
    """Linearised radiation coefficient, W/m^2 K: eps sigma (Ts^2+Te^2)(Ts+Te)."""
    return eps * SIGMA_SB * (T_s_K ** 2 + T_env_K ** 2) * (T_s_K + T_env_K)


def h_forced_plate(V, L, T_K, rho):
    """Mixed laminar/turbulent flat plate, Re_cr 5e5 (Incropera eq. 7.38):
    Nu = (0.037 Re^0.8 - 871) Pr^(1/3) above transition, 0.664 Re^0.5 Pr^(1/3)
    below. Film properties at T_K. W/m^2 K."""
    if V <= 0.0:
        return 0.0
    Re = rho * V * L / mu_air(T_K)
    if Re < 5e5:
        Nu = 0.664 * math.sqrt(Re) * PR_AIR ** (1 / 3)
    else:
        Nu = (0.037 * Re ** 0.8 - 871.0) * PR_AIR ** (1 / 3)
    return Nu * k_air(T_K) / L


def h_forced_cylinder(V, D, T_K, rho):
    """Churchill-Bernstein (Incropera eq. 7.54), all Re Pr > 0.2. W/m^2 K."""
    if V <= 0.0:
        return 0.0
    Re = rho * V * D / mu_air(T_K)
    Nu = 0.3 + (0.62 * math.sqrt(Re) * PR_AIR ** (1 / 3)
                / (1 + (0.4 / PR_AIR) ** (2 / 3)) ** 0.25
                * (1 + (Re / 282000.0) ** (5 / 8)) ** 0.8)
    return Nu * k_air(T_K) / D


def h_forced_sphere(V, D, T_K, rho):
    """Whitaker (Incropera eq. 7.56), 3.5 < Re < 7.6e4. W/m^2 K."""
    if V <= 0.0:
        return 0.0
    Re = rho * V * D / mu_air(T_K)
    Nu = 2 + (0.4 * math.sqrt(Re) + 0.06 * Re ** (2 / 3)) * PR_AIR ** 0.4
    return Nu * k_air(T_K) / D


def rayleigh(dT, L, T_K, rho):
    beta = 1.0 / T_K
    return G0 * beta * abs(dT) * L ** 3 / (nu_air(T_K, rho) * alpha_air(T_K, rho))


def h_natural_cylinder(dT, D, T_K, rho):
    """Morgan (1975) Nu = C Ra^n, horizontal cylinder (Incropera table 9.1)."""
    Ra = max(rayleigh(dT, D, T_K, rho), 1e-6)
    for lo, hi, C, n in ((1e-10, 1e-2, 0.675, 0.058), (1e-2, 1e2, 1.02, 0.148),
                         (1e2, 1e4, 0.850, 0.188), (1e4, 1e7, 0.480, 0.250),
                         (1e7, 1e12, 0.125, 0.333)):
        if lo <= Ra < hi:
            return C * Ra ** n * k_air(T_K) / D
    return 0.125 * Ra ** 0.333 * k_air(T_K) / D


def h_natural_sphere(dT, D, T_K, rho):
    """Churchill (Incropera eq. 9.35): Nu = 2 + 0.589 Ra^(1/4)/(1+(0.469/Pr)^(9/16))^(4/9)."""
    Ra = max(rayleigh(dT, D, T_K, rho), 1e-6)
    Nu = 2 + 0.589 * Ra ** 0.25 / (1 + (0.469 / PR_AIR) ** (9 / 16)) ** (4 / 9)
    return Nu * k_air(T_K) / D


def h_natural_plate_up(dT, L, T_K, rho):
    """Hot surface facing up / cold facing down (Incropera eq. 9.30/9.31)."""
    Ra = max(rayleigh(dT, L, T_K, rho), 1e-6)
    Nu = 0.54 * Ra ** 0.25 if Ra < 1e7 else 0.15 * Ra ** (1 / 3)
    return Nu * k_air(T_K) / L


def dt_for_ambient(h, T_amb_C):
    """The ISA offset that puts T_amb_C at altitude h (the same construction
    `install` uses for its +50 C corner)."""
    return T_amb_C - (pd.T_SL - T_REF_K - pd.LAPSE * h)


def total_air_temperature(T_static_K, V, r=0.98):
    """TAT = SAT (1 + r (gamma-1)/2 M^2); recovery factor r ASSUMED 0.98 for a
    small probe. Returns (TAT K, Mach, rise K)."""
    a = math.sqrt(pd.GAMMA * pd.R_AIR * T_static_K)
    M = V / a
    rise = T_static_K * r * (pd.GAMMA - 1) / 2 * M * M
    return T_static_K + rise, M, rise


# ═══════════════════════════════════════════ 1. the cold corner: ambient states
# Layer 1's cold corner (revision 3, closing A-25): -40 C static air AT THE
# STATION ALTITUDE in flight (pd.DT_COLD, defined at pd.CRUISE_ALT), and -40 C
# at the design field for the ground soak (pd.DT_COLD_GROUND). In flight the
# field under the corner is warmer; on the ground the aircraft soaks at -40 C.
# The mountain station (1,500 m field, 4,700 m) is flown in the SAME air mass
# (pd.DT_COLD at every altitude), so it is colder than -40 C at station.
# Rev 1-2 carried ISA-55 at every altitude (-64 C at 3,700 m); it is kept as a
# labelled SENSITIVITY, never as a verdict.
T_SET_PACK_C = 5.0        # C, the cell floor R-PD-PACK-T states (layer 1, pack_report)
DT_COLD_REV2 = -55.0      # K — rev 1-2's ISA offset, SENSITIVITY only (superseded by pd.DT_COLD)
DT_M40_DESIGN = pd.DT_COLD                                           # -40 C at 3,700 m (= layer 1's corner)
DT_M40_MTN = dt_for_ambient(pd.CRUISE_ALT_MAX, pd.T_AMB_MIN)       # -40 C at 4,700 m (reported only)
DT_GROUND_COLD = pd.DT_COLD_GROUND                                   # -40 C at the design field
T_SOAK_C = pd.isa(pd.FIELD_ELEV_DESIGN, DT_GROUND_COLD)[1] - T_REF_K   # C, the ground soak (= pd.T_AMB_MIN)
RHO_FIELD_COLD = pd.isa(pd.FIELD_ELEV_DESIGN, DT_GROUND_COLD)[0]       # kg/m^3 at the soaked field
COLD_CASES = [
    # (label, field elevation m, dT K) — the first two are the ADOPTED in-flight corner
    (f"arctic, adopted corner: 500 m field, {pd.T_AMB_MIN:+.0f} C at {pd.CRUISE_ALT:,.0f} m",
     pd.FIELD_ELEV_DESIGN, pd.DT_COLD),
    (f"arctic mountain: 1,500 m field, same air (ISA{pd.DT_COLD:+.1f})", pd.FIELD_ELEV_MAX, pd.DT_COLD),
    (f"SENSITIVITY rev-2 ISA{DT_COLD_REV2:+.0f}: 500 m field", pd.FIELD_ELEV_DESIGN, DT_COLD_REV2),
    (f"SENSITIVITY rev-2 ISA{DT_COLD_REV2:+.0f}: 1,500 m field", pd.FIELD_ELEV_MAX, DT_COLD_REV2),
]
COLD_CASES_FLIGHT = COLD_CASES[:2]      # the adopted in-flight cases: every sizing and verdict uses these


def cruise_ambient(h_field, dT):
    """(rho, T K, mu) at the on-station altitude above a field, on a dT day."""
    return pd.isa(h_field + pd.H_AGL_DESIGN, dT)


# ═══════════════════════════════════════ 2. the pack thermal network, cold soak
# ── 2a. what the pack IS, from `install` when present, else from layer 1
if HAVE_INSTALL:
    A_PACK_SURF = install.A_PACK_SURF            # m^2, the module's six faces
    C_PACK_J_K = install.C_PACK_J_K              # J/K, cells + holders + collectors
    BLOCK_L, BLOCK_W, BLOCK_H = install.BLOCK_L, install.BLOCK_W, install.BLOCK_H
    INS_T_INSTALL = install.INS_T                # m, install's 10 mm placeholder
    K_FOAM = install.K_FOAM                      # W/m K
    RHO_FOAM = install.RHO_FOAM                  # kg/m^3
    HEATER_FILM_KG_M2 = install.HEATER_FILM_KG_M2
    M_HEATER_FILM_INSTALL = install.M_HEATER_FILM
    M_FOAM_INSTALL = install.M_FOAM
    P_SELF_CLIMB_25C_W = install.P_PACK_HEAT_CLIMB_W      # I^2 R at the climb current, +25 C
    P_SELF_CRUISE_25C_W = install.P_PACK_HEAT_CRUISE_W    # I^2 R at cruise + hotel current
    R_PACK_25C = install.R_PACK_TOTAL
    T_CELL_MAX_C = install.T_CELL_MAX_C
    CP_CELL = install.CP_CELL
    PACK_SOURCE = "install (built geometry, heat capacity, self-heating)"
else:
    _vol = pd.volume_closure()
    BLOCK_L = _vol["L2"]
    BLOCK_W = _vol["cols"] * _vol["pitch"]
    BLOCK_H = _vol["H2"]
    A_PACK_SURF = 2 * (BLOCK_L * BLOCK_W + BLOCK_L * BLOCK_H + BLOCK_W * BLOCK_H)
    CP_CELL = 1000.0                             # J/kg K, 21700 cell mean — ASSUMED (900-1100)
    C_PACK_J_K = PACK["m_cells"] * CP_CELL * 1.08   # +8% for holders and collectors — ASSUMED
    INS_T_INSTALL = 0.010                        # m — the same placeholder install carries — ASSUMED
    K_FOAM = 0.035                               # W/m K, closed-cell PE/PU foam — class figure
    RHO_FOAM = 35.0                              # kg/m^3
    HEATER_FILM_KG_M2 = 0.30                     # kg/m^2, polyimide film — class figure
    M_HEATER_FILM_INSTALL = HEATER_FILM_KG_M2 * A_PACK_SURF
    M_FOAM_INSTALL = INS_T_INSTALL * A_PACK_SURF * RHO_FOAM
    R_PACK_25C = PACK["R_pack"] * 1.3            # +30% for interconnect and connector — ASSUMED
    _I_climb = pd.MOTOR_I_MAX
    _I_cruise = pd.P_CRUISE_W / pd.V_BUS_NOM
    P_SELF_CLIMB_25C_W = _I_climb ** 2 * R_PACK_25C
    P_SELF_CRUISE_25C_W = _I_cruise ** 2 * R_PACK_25C
    T_CELL_MAX_C = 60.0                          # C — ASSUMED for the Si-anode cell (R-PD-CELL)
    PACK_SOURCE = "layer-1 placeholders (install NOT found)"

R_COLD_FACTOR = 1.8       # cell DC resistance at +5 C / at +25 C — ASSUMED (an
#                           Arrhenius-class rise; 1.5-2.5 for Li-ion at 0-10 C;
#                           the Si-anode cell's own curve is R-PD-CELL's to measure)
P_SELF_CRUISE_COLD_W = P_SELF_CRUISE_25C_W * R_COLD_FACTOR      # heats the pack
P_SELF_CLIMB_COLD_W = P_SELF_CLIMB_25C_W * R_COLD_FACTOR
P_I2R_EXTRA_CRUISE_W = P_SELF_CRUISE_COLD_W - P_SELF_CRUISE_25C_W  # ... and costs the bus this much more
R_PACK_FB_25C = pd.PACK_S * pd.FALLBACK_CELL["R_dc"] / pd.PACK_FALLBACK["P"] * (R_PACK_25C / PACK["R_pack"])
#   the P45B pack's resistance on the same interconnect ratio as the baseline
P_SELF_CRUISE_FB_COLD_W = P_SELF_CRUISE_COLD_W * R_PACK_FB_25C / R_PACK_25C

# ── 2b. the pod and the insulation
POD_TAPER_WET_FRAC = 0.80   # wetted area of the tapered pod as a fraction of
#                             pi D L — the same construction layer 1's drag
#                             build-up uses for swet_pod; ASSUMED there and here
A_POD_WET = math.pi * pd.D_POD_EQ * pd.L_POD * POD_TAPER_WET_FRAC
H_IN_NAT = 5.0              # W/m^2 K, natural convection film inside the pod
#                             (pack enclosure to pod air, pod air to shell) —
#                             ASSUMED, the 3-8 band of Incropera ch. 9 at
#                             these sizes and 5-30 K differences
EPS_SKIN = 0.90             # emissivity of a painted composite skin — ASSUMED
T_SKY_DEPRESSION_K = 20.0   # clear-sky effective temperature below ambient —
#                             ASSUMED (Swinbank-class figure for dry, clear air)
INS_T_MIN, INS_T_MAX, INS_T_STEP = 0.005, 0.040, 0.005   # m, the trade sweep
K_ENERGY_MASS = 1.0 / pd.PACK_WH_KG_USABLE   # kg of pack per Wh — what a Wh of
#                             heater energy WEIGHS at the pack's usable density


K_AEROGEL = 0.018           # W/m K, silica-aerogel blanket — class figure (0.015-0.021)
RHO_AEROGEL = 150.0         # kg/m^3 — class figure


def ua_insulation(ins_t, k=None, A_in=None, A_out=None):
    """Pack node to pod air: insulation conduction in series with the
    enclosure's natural-convection film. W/K. (install's UA_PACK is the
    conduction term alone; the film is added here and stated.) With A_in and
    A_out given (rev 7, the avionics bay) the conduction runs on the mean
    area sqrt(A_in A_out) and the film on A_out; the default is the pack's
    six faces, unchanged."""
    k = K_FOAM if k is None else k
    if A_in is None or A_out is None:
        R_foam = ins_t / (k * A_PACK_SURF)
        R_film = 1.0 / (H_IN_NAT * A_PACK_SURF)
    else:
        R_foam = ins_t / (k * math.sqrt(A_in * A_out))
        R_film = 1.0 / (H_IN_NAT * A_out)
    return 1.0 / (R_foam + R_film)


def h_skin_external(V, T_amb_K, rho, T_skin_K, static=False):
    """Pod shell to ambient: forced flat plate over the pod length in flight,
    natural convection on a horizontal cylinder static; plus radiation to
    the sky/ground at ambient (in flight: the sky is colder and the ground
    warmer; the net is taken at ambient — ASSUMED)."""
    T_film = 0.5 * (T_amb_K + T_skin_K)
    if static or V <= 0.0:
        h_c = h_natural_cylinder(T_skin_K - T_amb_K, pd.D_POD_EQ, T_film, rho)
    else:
        h_c = h_forced_plate(V, pd.L_POD, T_film, rho)
    return h_c + h_rad(EPS_SKIN, T_skin_K, T_amb_K), h_c


def pod_network(T_amb_K, V, rho, T_pack_K, Q_pack_out, Q_int, ins_t, static=False,
                n_iter=12, ins_k=None):
    """Solve the pod-air node for a given pack node temperature and the heat
    the pack pushes into the pod air. Returns (T_air K, T_skin K, UA_skin,
    h_ext, UA_ins). The skin temperature feeds the radiation and natural
    convection coefficients, so it is iterated."""
    UA_ins = ua_insulation(ins_t, ins_k)
    T_air = T_amb_K + 5.0
    T_skin = T_amb_K + 2.0
    for _ in range(n_iter):
        h_ext, _ = h_skin_external(V, T_amb_K, rho, T_skin, static)
        R_in = 1.0 / (H_IN_NAT * A_POD_WET)
        R_ext = 1.0 / (h_ext * A_POD_WET)
        UA_skin = 1.0 / (R_in + R_ext)
        # air balance: Q_pack_out + Q_int = UA_skin (T_air - T_amb)
        T_air = T_amb_K + (Q_pack_out + Q_int) / UA_skin
        T_skin = T_amb_K + (T_air - T_amb_K) * R_ext / (R_in + R_ext)
    return T_air, T_skin, UA_skin, h_ext, UA_ins


def pack_steady(T_amb_K, V, rho, ins_t, Q_self, Q_int=Q_POD_INTERNAL_W,
                T_set_C=T_SET_PACK_C, static=False, ins_k=None):
    """Steady state with the pack held at T_set by its heater. Returns a dict:
    heater W (>= 0), the floating pack temperature if the heater is off, the
    pod air and skin temperatures, and the network conductances."""
    T_set = T_set_C + T_REF_K
    # heater ON branch: pack at T_set, pushes UA_ins (T_set - T_air) into the air
    UA_ins = ua_insulation(ins_t, ins_k)
    T_air = T_amb_K
    for _ in range(30):
        Q_out = UA_ins * (T_set - T_air)
        T_air_new, T_skin, UA_skin, h_ext, _ = pod_network(T_amb_K, V, rho, T_set, Q_out,
                                                           Q_int, ins_t, static, ins_k=ins_k)
        if abs(T_air_new - T_air) < 1e-6:
            T_air = T_air_new
            break
        T_air = 0.5 * (T_air + T_air_new)
    Q_out = UA_ins * (T_set - T_air)
    heater = Q_out - Q_self
    if heater >= 0.0:
        return dict(heater=heater, T_pack=T_set, T_air=T_air, T_skin=T_skin,
                    UA_ins=UA_ins, UA_skin=UA_skin, h_ext=h_ext, Q_out=Q_out, on=True)
    # heater OFF branch: the pack floats above T_set on its own losses
    T_pack = T_set
    for _ in range(60):
        T_air_f, T_skin, UA_skin, h_ext, _ = pod_network(T_amb_K, V, rho, T_pack, Q_self,
                                                         Q_int, ins_t, static, ins_k=ins_k)
        T_pack_new = T_air_f + Q_self / UA_ins
        if abs(T_pack_new - T_pack) < 1e-6:
            T_pack = T_pack_new
            break
        T_pack = 0.5 * (T_pack + T_pack_new)
    return dict(heater=0.0, T_pack=T_pack, T_air=T_air_f, T_skin=T_skin, UA_ins=UA_ins,
                UA_skin=UA_skin, h_ext=h_ext, Q_out=Q_self, on=False)


def pack_transient(T0_K, T_amb_K, V, rho, ins_t, P_heater, Q_self, t_end, dt=5.0,
                   Q_int=Q_POD_INTERNAL_W, static=False, T_stop_C=None):
    """Euler on the pack node with the pod air quasi-static (its capacity is
    ~60 J/K against the pack's ~2e4). Returns (T K, t s, E_in J, E_out J,
    dT/dt max K/min). Stops early when T reaches T_stop_C if given."""
    T, t = T0_K, 0.0
    E_in, E_out, rate_max = 0.0, 0.0, 0.0
    UA_ins = ua_insulation(ins_t)
    T_air = T_amb_K
    while t < t_end - 1e-9:
        Q_out = UA_ins * (T - T_air)
        T_air, _, _, _, _ = pod_network(T_amb_K, V, rho, T, Q_out, Q_int, ins_t, static, n_iter=3)
        Q_out = UA_ins * (T - T_air)
        dTdt = (P_heater + Q_self - Q_out) / C_PACK_J_K
        rate_max = max(rate_max, dTdt * 60.0)
        T += dTdt * dt
        E_in += (P_heater + Q_self) * dt
        E_out += Q_out * dt
        t += dt
        if T_stop_C is not None and T >= T_stop_C + T_REF_K:
            break
    return T, t, E_in, E_out, rate_max


# ── 2c. the insulation trade: heater energy weighs pack; foam weighs foam
def mission_heater_wh(h_field, dT, ins_t, cell="SiCore", Q_int=Q_POD_INTERNAL_W, ins_k=None):
    """Heater energy over climb + station + descent at a corner, with the
    station length itself the fixed point of pd.endurance_at(hotel=...).
    Returns dict(E_climb, E_station, E_desc, E_total Wh, P_station W,
    t_station h, P_climb_mean W, extras W)."""
    Q_self_cr = P_SELF_CRUISE_COLD_W if cell == "SiCore" else P_SELF_CRUISE_FB_COLD_W
    Q_self_cl = P_SELF_CLIMB_COLD_W if cell == "SiCore" else P_SELF_CRUISE_FB_COLD_W * (
        P_SELF_CLIMB_COLD_W / P_SELF_CRUISE_COLD_W)
    # climb: 100 m steps at the climb's mean rate (layer 1 integrates the
    # energy; the heater is integrated here on the same time)
    h0, h1 = h_field, h_field + pd.H_AGL_DESIGN
    E_cl, t_cl, _ = pd.climb_energy_dT(MTOW, h0, h1, dT)
    n_steps = int(round((h1 - h0) / pd.CLIMB_STEP_M))
    dt_step = t_cl / n_steps
    E_climb, P_sum = 0.0, 0.0
    for i in range(n_steps):
        h = h0 + (i + 0.5) * pd.CLIMB_STEP_M
        rho, T, mu = pd.isa(h, dT)
        V = pd.CRUISE_VS_MARGIN * pd.stall_speed(MTOW, rho)
        st = pack_steady(T, V, rho, ins_t, Q_self_cl, Q_int, ins_k=ins_k)
        E_climb += st["heater"] * dt_step / 3600.0
        P_sum += st["heater"]
    # station: the heater power at the cruise ambient, the length from layer 1
    rho, T, mu = cruise_ambient(h_field, dT)
    V_cr = pd.cruise_point(MTOW, rho, mu)[0]
    st = pack_steady(T, V_cr, rho, ins_t, Q_self_cr, Q_int, ins_k=ins_k)
    P_st = st["heater"] + (P_I2R_EXTRA_CRUISE_W if cell == "SiCore" else
                           P_I2R_EXTRA_CRUISE_W * R_PACK_FB_25C / R_PACK_25C)
    t_st = pd.endurance_at(h_field, dT, hotel=HOTEL_W + P_st)[0]
    E_station = st["heater"] * t_st
    # descent: hotel only, the pack at the cruise self-heat of the hotel current alone
    rho_d, T_d, _ = pd.isa(h_field + 0.5 * pd.H_AGL_DESIGN, dT)
    V_d = pd.glide()[2]
    st_d = pack_steady(T_d, V_d, rho_d, ins_t, 0.0, Q_int, ins_k=ins_k)
    E_desc = st_d["heater"] * T_DESC_H
    return dict(E_climb=E_climb, E_station=E_station, E_desc=E_desc,
                E_total=E_climb + E_station + E_desc, P_station=st["heater"],
                P_extra_station=P_st, t_station=t_st, P_climb_mean=P_sum / n_steps,
                P_desc=st_d["heater"], T_air=st["T_air"], T_skin=st["T_skin"],
                UA_ins=st["UA_ins"], UA_skin=st["UA_skin"], h_ext=st["h_ext"])


# pd.volume_closure()'s W_in is the width left for CELLS after pd.PACK_WALL_ALLOW
# per side (mfg's build: foam + enclosure + film + clearance). The foam trade
# needs the width left for block + foam: the gross inside width less the non-
# foam part of the wall. mfg's build carries 5 mm of foam inside that allowance.
MFG_FOAM_IN_WALL = 0.005   # m — CITED fischer26e_mfg stack-up (insulation 5 mm)
W_GROSS_FOR_FOAM = pd.volume_closure()["W_in"] + 2 * MFG_FOAM_IN_WALL
#   = W_in + the foam share of the wall on each side: block + 2 t must fit in it


def insulation_trade(h_field, dT):
    """Sweep the foam thickness: heater energy (as pack mass at the usable
    density) + foam mass, and the volume the bay allows. Returns rows and the
    thickness of least total mass that fits."""
    vol = pd.volume_closure()
    rows = []
    best = None
    t = INS_T_MIN
    while t <= INS_T_MAX + 1e-9:
        mh = mission_heater_wh(h_field, dT, t)
        m_foam = t * A_PACK_SURF * RHO_FOAM
        m_energy = mh["E_total"] * K_ENERGY_MASS
        fits = ((BLOCK_L + 2 * t <= vol["pod_bay"]) and (BLOCK_H + 2 * t <= vol["H_in"])
                and (BLOCK_W + 2 * t <= W_GROSS_FOR_FOAM))
        row = dict(t=t, E=mh["E_total"], P_st=mh["P_station"], m_foam=m_foam,
                   m_energy=m_energy, m_total=m_foam + m_energy, fits=fits,
                   t_station=mh["t_station"])
        rows.append(row)
        if fits and (best is None or row["m_total"] < best["m_total"]):
            best = row
        t += INS_T_STEP
    return rows, best


# The design cold corner for the trade is layer 1's adopted in-flight corner
# (pd.DT_COLD at the design field: -40 C static at station).
INS_TRADE_ROWS, INS_TRADE_BEST = insulation_trade(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)
INS_T_ADOPTED = INS_TRADE_BEST["t"]
# the same thickness in an aerogel blanket: what the volume-limited bay could buy
AEROGEL_MISSION = mission_heater_wh(pd.FIELD_ELEV_DESIGN, pd.DT_COLD, INS_T_ADOPTED, ins_k=K_AEROGEL)
M_AEROGEL = INS_T_ADOPTED * A_PACK_SURF * RHO_AEROGEL
AEROGEL_M_TOTAL = M_AEROGEL + AEROGEL_MISSION["E_total"] * K_ENERGY_MASS
M_FOAM_ADOPTED = INS_T_ADOPTED * A_PACK_SURF * RHO_FOAM
FOAM_MASS_DELTA = M_FOAM_ADOPTED - M_FOAM_INSTALL      # against install's 10 mm row
UA_INS_ADOPTED = ua_insulation(INS_T_ADOPTED)
_VOL = pd.volume_closure()
INS_T_INSTALL_FITS = ((BLOCK_L + 2 * INS_T_INSTALL <= _VOL["pod_bay"]) and (BLOCK_H + 2 * INS_T_INSTALL <= _VOL["H_in"])
                      and (BLOCK_W + 2 * INS_T_INSTALL <= W_GROSS_FOR_FOAM))   # the trade's own width rule
TAU_PACK_H = C_PACK_J_K / UA_INS_ADOPTED / 3600.0   # the pack's thermal time constant
BIOT_PACK = (H_IN_NAT * (BLOCK_H / 2)) / 1.0        # cell-block conductivity ~1 W/m K
#   (radial, through holders and cell cans) — the lumped-capacitance test; ASSUMED k

# ── 2d. the warm-up from the soak, on the umbilical
WARMUP_TARGET_MIN = 30.0    # min from the -40 C soak to +5 C — an operating
#                             decision (the crew's pre-launch window), ASSUMED
RATE_MAX_K_MIN = 2.0        # K/min cell heating-rate ceiling — ASSUMED (a
#                             gradient rule for a film on one face of a block)
FILM_W_M2_MAX = 5000.0      # W/m^2, polyimide film continuous rating — class figure
HOLD_UNPOWERED_MIN = 5.0    # min between umbilical pull and launch — ASSUMED


def _field_air(dT):
    """(rho, T K) static at the design field on a dT day — the ground cases."""
    rho, T, _mu = pd.isa(pd.FIELD_ELEV_DESIGN, dT)
    return rho, T


def warmup_power_for(t_target_s, dT=DT_GROUND_COLD, ins_t=None, Q_int=0.0):
    """Bisection on the film power that brings the pack from the ground soak
    (the field air on a dT day) to the set point in t_target_s, static at the
    field, nothing else running."""
    ins_t = INS_T_ADOPTED if ins_t is None else ins_t
    rho, T_amb = _field_air(dT)
    lo, hi = 1.0, 5000.0
    for _ in range(50):
        P = 0.5 * (lo + hi)
        T, t, _, _, _ = pack_transient(T_amb, T_amb, 0.0, rho, ins_t, P, 0.0,
                                       4 * t_target_s, static=True, Q_int=Q_int,
                                       T_stop_C=T_SET_PACK_C)
        if t > t_target_s:
            lo = P
        else:
            hi = P
    return hi


def warmup_case(P_film, dT=DT_GROUND_COLD, ins_t=None, Q_int=0.0):
    ins_t = INS_T_ADOPTED if ins_t is None else ins_t
    rho, T_amb = _field_air(dT)
    T, t, E_in, E_out, rate = pack_transient(T_amb, T_amb, 0.0, rho, ins_t, P_film, 0.0,
                                             6 * 3600.0, static=True, Q_int=Q_int,
                                             T_stop_C=T_SET_PACK_C)
    return dict(P=P_film, t=t, E_wh=E_in / 3600.0, E_out_wh=E_out / 3600.0, rate=rate,
                T_end=T - T_REF_K, W_m2=P_film / A_PACK_SURF)


P_FILM_W = warmup_power_for(WARMUP_TARGET_MIN * 60.0)
WARMUP = warmup_case(P_FILM_W)
P_FILM_RATE_LIMIT_W = RATE_MAX_K_MIN / 60.0 * C_PACK_J_K   # the adiabatic power at the rate ceiling
_hold = pack_transient(T_SET_PACK_C + T_REF_K, _field_air(DT_GROUND_COLD)[1], 0.0,
                       RHO_FIELD_COLD, INS_T_ADOPTED, 0.0, 0.0, HOLD_UNPOWERED_MIN * 60.0,
                       static=True, Q_int=0.0)
HOLD_DROP_K = T_SET_PACK_C + T_REF_K - _hold[0]
# steady hold on the rail in the -40 C ground soak, static, once warm: the film runs at
P_HOLD_STATIC_W = pack_steady(_field_air(DT_GROUND_COLD)[1], 0.0, RHO_FIELD_COLD,
                              INS_T_ADOPTED, 0.0, Q_int=0.0, static=True)["heater"]

# ── 2e. the mission heater energy and the on-station time WITH the heater
COLD_MISSIONS = [(lbl, hf, dT, mission_heater_wh(hf, dT, INS_T_ADOPTED)) for lbl, hf, dT in COLD_CASES]
COLD_MISSIONS_FB = [(lbl, hf, dT, mission_heater_wh(hf, dT, INS_T_ADOPTED, cell="P45B"))
                    for lbl, hf, dT in COLD_CASES]
P_PACK_FILM_STATION_W = COLD_MISSIONS[0][3]["P_station"]       # W, film on station, the ADOPTED corner (sys reads it)
P_PACK_FILM_STATION_M40_W = P_PACK_FILM_STATION_W              # the adopted corner IS -40 C at the design altitude
P_PACK_FILM_STATION_MTN_W = COLD_MISSIONS[1][3]["P_station"]   # W, the mountain station in the same air
P_PACK_FILM_STATION_REV2_W = COLD_MISSIONS[2][3]["P_station"]  # W, SENSITIVITY: rev-2 ISA-55


def endurance_fallback(h_field, dT, hotel):
    """On-station hours on the SAME-MASS P45B pack (layer 1's PACK_FALLBACK)
    with an environmental hotel load, on layer 1's own construction."""
    t, V, P, roc, E_climb = pd.endurance_at(h_field, dT, hotel=hotel)
    if t <= 0:
        return 0.0
    E = pd.PACK_FALLBACK["E_usable"] / (1 + pd.RESERVE_FRAC) - E_climb - hotel * T_DESC_H
    return E / P


# ═══════════════════════════════════════════════════ 3. the cryocooler
# A rotary Stirling cooler for a 640x512 cooled MWIR FPA, as a Carnot-fraction
# machine: COP = eta_C T_cold / (T_rej - T_cold). Calibrated so that its input
# is layer 1's 25 W steady at a room-temperature ambient, with a stated split
# of the cold load between the detector's own dissipation (fixed) and the
# dewar's parasitic leak (proportional to T_rej - T_cold). Every figure below
# the calibration point is ASSUMED class data; the cooler is quote-only.
CRYO_T_COLD_K = 80.0        # K, MWIR HgCdTe/InSb operating point — class figure (77-95)
CRYO_T_REF_C = 20.0         # C, the ambient the 25 W table figure is read at — ASSUMED
CRYO_DT_REJ_K = 15.0        # K, compressor/rejector above ambient in flight — ASSUMED
CRYO_ETA_CARNOT = 0.10      # fraction of Carnot, small rotary Stirling — class figure (8-12%)
CRYO_PAR_FRAC = 0.60        # parasitic share of the cold load at reference — ASSUMED
CRYO_T_REJ_MAX_C = 71.0     # C, compressor rejection limit — class figure (tactical coolers -40/+71)
CRYO_T_MIN_C = -40.0        # C, compressor start limit — class figure (same lineage)
CRYO_COOLDOWN_REF_MIN = 6.0 # min to 80 K at +20 C on the cool-down power — class figure (5-8)
CRYO_LIFT_CAP_FACTOR = 4.0  # gross lift during cool-down capped at this x the steady lift —
#                             ASSUMED (the swept volume, not Carnot, limits a warm cold-finger)
P_CRYO_COOLDOWN_W = pd.CRYO_COOLDOWN_W


def cryo_cop(T_cold_K, T_rej_K):
    return CRYO_ETA_CARNOT * T_cold_K / max(T_rej_K - T_cold_K, 1.0)


_T_rej_ref = CRYO_T_REF_C + T_REF_K + CRYO_DT_REJ_K
_COP_ref = cryo_cop(CRYO_T_COLD_K, _T_rej_ref)
Q_CRYO_LOAD_REF_W = P_CRYO_STEADY_W * _COP_ref               # the cold load at reference
Q_CRYO_DET_W = (1 - CRYO_PAR_FRAC) * Q_CRYO_LOAD_REF_W       # detector + leads, fixed
K_CRYO_PAR_W_K = CRYO_PAR_FRAC * Q_CRYO_LOAD_REF_W / (_T_rej_ref - CRYO_T_COLD_K)


def cryo_steady(T_amb_C, dT_rej=CRYO_DT_REJ_K):
    """Input power and rejected heat at an ambient. Returns dict."""
    T_rej = T_amb_C + T_REF_K + dT_rej
    Q_load = Q_CRYO_DET_W + K_CRYO_PAR_W_K * (T_rej - CRYO_T_COLD_K)
    cop = cryo_cop(CRYO_T_COLD_K, T_rej)
    P_in = Q_load / cop
    return dict(T_amb=T_amb_C, T_rej=T_rej - T_REF_K, Q_load=Q_load, cop=cop, P_in=P_in,
                Q_rej=P_in + Q_load, delta=P_in - P_CRYO_STEADY_W)


def cryo_cooldown(T_amb_C, C_cold, P_in=P_CRYO_COOLDOWN_W, dt=1.0, t_max=3600.0):
    """Integrate the cold finger from ambient to CRYO_T_COLD_K. Returns seconds."""
    T_rej = T_amb_C + T_REF_K + CRYO_DT_REJ_K
    T = T_amb_C + T_REF_K
    t = 0.0
    Q_lift_cap = CRYO_LIFT_CAP_FACTOR * Q_CRYO_LOAD_REF_W
    while T > CRYO_T_COLD_K and t < t_max:
        lift = min(P_in * cryo_cop(T, T_rej), Q_lift_cap)
        par = K_CRYO_PAR_W_K * (T_rej - T) + Q_CRYO_DET_W
        net = lift - par
        if net <= 0:
            return float("nan")
        T -= net / C_cold * dt
        t += dt
    return t


def _calibrate_c_cold():
    lo, hi = 1.0, 5000.0
    target = CRYO_COOLDOWN_REF_MIN * 60.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        t = cryo_cooldown(CRYO_T_REF_C, mid)
        if t < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


C_CRYO_COLD_J_K = _calibrate_c_cold()
CRYO_AT_REF = cryo_steady(CRYO_T_REF_C)
CRYO_AT_M40 = cryo_steady(pd.T_AMB_MIN)                          # in flight at the adopted corner (-40 C at station)
CRYO_AT_P50 = cryo_steady(pd.T_AMB_MAX)
CRYO_COOLDOWN_M40_S = cryo_cooldown(T_SOAK_C, C_CRYO_COLD_J_K)   # on the ground, in the -40 C soak
CRYO_COOLDOWN_P50_S = cryo_cooldown(pd.T_AMB_MAX, C_CRYO_COLD_J_K)
CRYO_COOLDOWN_REF_S = cryo_cooldown(CRYO_T_REF_C, C_CRYO_COLD_J_K)

# the gimbal turret as the cooler's radiator: 55% of the sphere in the stream
A_TURRET_EXPOSED = math.pi * pd.GIMBAL_D ** 2 * pd.GIMBAL_EXPOSED
A_TURRET_BURIED = math.pi * pd.GIMBAL_D ** 2 * (1 - pd.GIMBAL_EXPOSED)
GIMBAL_T_MIN_C = -32.0      # C, gimbal electronics/motor minimum — class figure (-32/+49 for the class)
GIMBAL_T_MAX_C = 49.0       # C — same class figure
EPS_TURRET = 0.85           # painted turret — ASSUMED


def turret_balance(T_amb_K, V, rho, Q_in, T_air_pod_K=None, static=False):
    """Turret internal temperature with Q_in dissipated inside: convection on
    the exposed cap (sphere correlation, forced or natural) + radiation, the
    buried part to pod air by the natural film. Iterated on the shell
    temperature. Returns (T_internal K, h_ext, UA)."""
    T_air_pod_K = T_amb_K if T_air_pod_K is None else T_air_pod_K
    T_s = T_amb_K + 5.0
    for _ in range(30):
        T_film = 0.5 * (T_s + T_amb_K)
        if static or V <= 0:
            h = h_natural_sphere(T_s - T_amb_K, pd.GIMBAL_D, T_film, rho)
        else:
            h = h_forced_sphere(V, pd.GIMBAL_D, T_film, rho)
        h += h_rad(EPS_TURRET, T_s, T_amb_K)
        UA = h * A_TURRET_EXPOSED + H_IN_NAT * A_TURRET_BURIED
        T_new = (Q_in + h * A_TURRET_EXPOSED * T_amb_K + H_IN_NAT * A_TURRET_BURIED * T_air_pod_K) / UA
        if abs(T_new - T_s) < 1e-6:
            T_s = T_new
            break
        T_s = 0.5 * (T_s + T_new)
    return T_s, h, UA


def gimbal_case(T_amb_C, h_alt, dT, static=False, cooldown=False):
    """The turret at an ambient: what it sits at on its own dissipation, and
    the heater it needs to reach GIMBAL_T_MIN_C, or the excess over
    GIMBAL_T_MAX_C and the cooler's rejection temperature."""
    rho, T_K, mu = pd.isa(h_alt, dT)
    V = 0.0 if static else pd.cruise_point(MTOW, rho, mu)[0]
    cr = cryo_steady(T_amb_C)
    P_cryo = P_CRYO_COOLDOWN_W if cooldown else cr["P_in"]
    Q = P_cryo + cr["Q_load"] + P_GIMBAL_ELEC_W + P_GIMBAL_MOTORS_W
    T_s, h, UA = turret_balance(T_K, V, rho, Q, static=static)
    T_int_C = T_s - T_REF_K
    heater = max(0.0, (GIMBAL_T_MIN_C + T_REF_K - T_s) * UA)
    T_rej_C = T_int_C + CRYO_DT_REJ_K
    return dict(T_amb=T_amb_C, V=V, Q=Q, T_int=T_int_C, h=h, UA=UA, heater=heater,
                T_rej=T_rej_C, rej_ok=T_rej_C <= CRYO_T_REJ_MAX_C,
                hot_excess=max(0.0, T_int_C - GIMBAL_T_MAX_C), cryo=cr)


def turret_preheat_w(dT=DT_GROUND_COLD, T_target_C=GIMBAL_T_MIN_C):
    """The ground case: the turret soaked UNPOWERED at the field on a dT day
    (its electronics below their GIMBAL_T_MIN_C rating must not be switched
    on). The steady base-film power, static, with nothing else dissipating,
    that holds the turret at its rating before power-on — bisection on Q in
    turret_balance (the natural film depends on the surface temperature)."""
    rho, T_K = _field_air(dT)
    T_goal = T_target_C + T_REF_K
    if T_K >= T_goal:
        return 0.0
    lo, hi = 0.0, 500.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if turret_balance(T_K, 0.0, rho, mid, static=True)[0] < T_goal:
            lo = mid
        else:
            hi = mid
    return hi


P_TURRET_PREHEAT_W = turret_preheat_w()                  # W, ground power, the soaked turret held at its rating
GIMBAL_GROUND_COOLDOWN_COLD = gimbal_case(T_SOAK_C, pd.FIELD_ELEV_DESIGN, DT_GROUND_COLD,
                                          static=True, cooldown=True)   # after the pre-heat, cooler on


# ═══════════════════════════════════ 4. bearings, grease and servos at cold
# Walther / ASTM D341: log10 log10 (nu + 0.7) = A - B log10 T, on two stated
# points per oil. Torque by the Palmgren viscous term M_v ~ (nu n)^(2/3),
# so the cold/warm torque ratio is (nu_cold/nu_warm)^(2/3) at one speed.
GREASES = {
    "general lithium, ISO VG 100 mineral base": (100.0, 11.0),   # cSt at 40 / 100 C — class
    "low-temperature synthetic, ISO VG 32 PAO base": (32.0, 6.0),  # class figures
    "low-temperature synthetic, ISO VG 15 ester base": (15.0, 3.6),  # class figures
}
GIMBAL_FRICTION_FRAC = 0.30  # of the 10 W stabilisation mean that is bearing
#                              friction at +20 C — ASSUMED
GREASE_T_WARM_C = 20.0
GIMBAL_BEARING_RPM = 10.0    # mean bearing speed of a stabilising gimbal axis — ASSUMED
PALMGREN_NU_N_FLOOR = 2000.0 # cSt.rpm below which the viscous torque is constant (Palmgren)


def walther_ab(nu40, nu100):
    T1, T2 = 40.0 + T_REF_K, 100.0 + T_REF_K
    y1 = math.log10(math.log10(nu40 + 0.7))
    y2 = math.log10(math.log10(nu100 + 0.7))
    Bw = (y1 - y2) / (math.log10(T2) - math.log10(T1))
    Aw = y1 + Bw * math.log10(T1)
    return Aw, Bw


def viscosity_cst(nu40, nu100, T_C):
    Aw, Bw = walther_ab(nu40, nu100)
    y = Aw - Bw * math.log10(T_C + T_REF_K)
    return 10 ** (10 ** y) - 0.7


def palmgren_viscous(nu_cst, rpm):
    """Palmgren's viscous bearing torque, without the f0 dm^3 scale: 160 for
    nu n < 2000 cSt.rpm, (nu n)^(2/3) above (SKF/Harris form). The scale
    cancels in the ratio this file uses."""
    x = nu_cst * rpm
    return 160.0 if x < PALMGREN_NU_N_FLOOR else x ** (2 / 3)


def grease_case(name, T_C, rpm=GIMBAL_BEARING_RPM):
    nu40, nu100 = GREASES[name]
    nu_cold = viscosity_cst(nu40, nu100, T_C)
    nu_warm = viscosity_cst(nu40, nu100, GREASE_T_WARM_C)
    ratio = palmgren_viscous(nu_cold, rpm) / palmgren_viscous(nu_warm, rpm)
    P_extra = GIMBAL_FRICTION_FRAC * P_GIMBAL_MOTORS_W * (ratio - 1.0)
    return dict(name=name, nu_cold=nu_cold, nu_warm=nu_warm, torque_ratio=ratio, P_extra=P_extra,
                T=T_C)


GREASE_ADOPTED = "low-temperature synthetic, ISO VG 15 ester base"
GREASE_POUR_POINT_REQ_C = -60.0   # C, the pour point the grease spec shall carry — a decision
SERVO_T_MIN_CLASS_C = -10.0   # C, hobby/industrial-light servo class rating — class figure
SERVO_T_MIN_MIL_C = -40.0     # C, the rating the envelope needs — class figure

# ═══════════════════════════════════════ 5. the Starlink Mini at -40 C (R-PD-SL-T)
SL_T_MAX_C = 50.0             # C, Starlink Mini operating maximum — spec
SL_MARGIN_K = 5.0             # K margin kept above the -30 C rating — a decision
SL_A_TOP = pd.STARLINK_L * pd.STARLINK_W
SL_A_EDGE = 2 * (pd.STARLINK_L + pd.STARLINK_W) * pd.STARLINK_T
SL_BOX_T_MIN, SL_BOX_T_MAX, SL_BOX_STEP = 0.001, 0.060, 0.001     # m, foam radome sweep
SL_RF_TAN_DELTA = 2e-4        # PE foam loss tangent at 12 GHz — class figure
SL_RF_EPS_R = 1.05            # PE foam relative permittivity — class figure
SL_RF_F_HZ = 12e9             # Ku-band downlink — spec class
SL_SKIN_KG_M2 = 0.25          # kg/m^2, a thin glass/PET skin on the foam — ASSUMED


def starlink_temperature(T_amb_K, V, rho, box_t, P=P_STARLINK_W):
    """Dish temperature: its own dissipation out through a foam box of
    thickness box_t on the top and edges (0 = bare), then the outer film:
    forced plate over the terminal length + radiation to a clear sky at
    T_amb - T_SKY_DEPRESSION_K from the top face. The underside sits on the
    fairing and is taken adiabatic — ASSUMED."""
    A = SL_A_TOP + SL_A_EDGE
    T_sky = T_amb_K - T_SKY_DEPRESSION_K
    T_s = T_amb_K + 5.0
    for _ in range(40):
        T_film = 0.5 * (T_s + T_amb_K)
        h_c = h_forced_plate(V, pd.STARLINK_L, T_film, rho) if V > 0 else \
            h_natural_plate_up(T_s - T_amb_K, pd.STARLINK_L, T_film, rho)
        h_r = h_rad(EPS_SKIN, T_s, T_sky)
        # radiation acts on the top face only, to the sky; the environment
        # temperatures differ, so linearise about ambient with the sky offset
        Q_rad_offset = h_r * SL_A_TOP * (T_amb_K - T_sky)   # extra loss to the colder sky
        UA_out = h_c * A + h_r * SL_A_TOP
        T_new = T_amb_K + (P - Q_rad_offset) / UA_out
        if abs(T_new - T_s) < 1e-6:
            T_s = T_new
            break
        T_s = 0.5 * (T_s + T_new)
    if box_t <= 0.0:
        return T_s, T_s
    R_box = box_t / (K_FOAM * A)
    T_dish = T_s + P * R_box
    return T_dish, T_s


def starlink_box_for(T_amb_K, V, rho, T_target_K):
    """Smallest foam thickness in the sweep that holds the dish at T_target."""
    t = SL_BOX_T_MIN
    while t <= SL_BOX_T_MAX + 1e-9:
        if starlink_temperature(T_amb_K, V, rho, t)[0] >= T_target_K:
            return t
        t += SL_BOX_STEP
    return float("nan")


def starlink_box_mass(box_t):
    A = SL_A_TOP + SL_A_EDGE
    return box_t * A * RHO_FOAM + SL_SKIN_KG_M2 * A


def rf_loss_db(box_t):
    """Dielectric loss of the foam radome, one pass: 27.3 sqrt(eps) tan d / lambda0 dB/m."""
    lam = 299792458.0 / SL_RF_F_HZ
    return 27.3 * math.sqrt(SL_RF_EPS_R) * SL_RF_TAN_DELTA / lam * box_t


# ═══════════════════════════════════════════════ 6. the pitot probe in icing
PITOT_D = 0.006           # m, probe tube diameter — class figure for a small-UAV heated probe
PITOT_L = 0.060           # m, exposed length
PITOT_T_SURF_C = 20.0     # C, the surface the heater holds — ASSUMED (a dry-probe rule)
PITOT_IDLE_W = 1.0        # W, the idle draw layer 1's 5 W FC line contains — ASSUMED

# ═══════════════════════════════════════════════════════════ 7. icing
# Design envelope: FAR 25 Appendix C continuous maximum (stratiform), read at
# -10 C: LWC 0.5 g/m^3 at MVD 20 um (CITED, the envelope's mid-band point);
# intermittent maximum (cumuliform) at the same temperature: 2.2 g/m^3.
LWC_CM = 0.5e-3           # kg/m^3
LWC_IM = 2.2e-3           # kg/m^3, intermittent maximum — CITED band edge
MVD = 20e-6               # m
T_ICING_C = -10.0         # C, the design icing temperature
RHO_ICE_RIME = 700.0      # kg/m^3, rime/mixed — ASSUMED (500-900)
R_LE_FRAC = 0.015         # leading-edge radius / chord, SD7062 — ASSUMED (a 14%
#                           section's nose; NACA 4-digit would give 1.1 (t/c)^2 = 2.2%)
CLOUD_FRACTION = 0.30     # of on-station time in cloud at 0 to -20 C over Nordic
#                           terrain in the cold season — ASSUMED (no climatology cited)
ICE_EXPOSURE_MIN = 20.0   # min in the continuous-maximum cloud, the stated exposure — ASSUMED
ICE_FULL_PENALTY_TC = 0.010   # ice thickness / chord at which the penalty band
#                               is fully applied — ASSUMED (the small-ice/roughness
#                               result of the Bragg et al. review: most of the
#                               C_Lmax loss arrives below 1% chord)
CLMAX_LOSS_BAND = (0.10, 0.30)   # fraction of C_Lmax lost, rime/roughness — the review's band, ASSUMED reading
CD0_RISE_BAND = (0.20, 1.00)     # fraction of CD0 added — same
CLMAX_LOSS_ADOPTED = 0.5 * (CLMAX_LOSS_BAND[0] + CLMAX_LOSS_BAND[1])
CD0_RISE_ADOPTED = 0.5 * (CD0_RISE_BAND[0] + CD0_RISE_BAND[1])
LE_WRAP_FRAC = 0.16       # of chord, the leading-edge wrap an anti-ice mat covers — ASSUMED
ANTI_ICE_T_SURF_C = 5.0   # C, a running-wet surface temperature — ASSUMED rule


def collection_efficiency(D, V, rho, T_K, d=MVD, lwc=LWC_CM):
    """Finstad, Lozowski & Gates (1988) fit to Langmuir-Blodgett for a cylinder
    of diameter D (ISO 12494 Annex). K = rho_w d^2 V / (9 mu D); phi = Re_d^2/K.
    Valid for K >= 0.17 (E -> 0 below); returns (E, K, phi, Re_d)."""
    mu = mu_air(T_K)
    K = RHO_WATER * d * d * V / (9 * mu * D)
    Re_d = rho * V * d / mu
    phi = Re_d * Re_d / K
    if K < 0.17:
        return 0.0, K, phi, Re_d
    A = 1.066 * K ** -0.00616 * math.exp(-1.103 * K ** -0.688)
    Bf = 3.641 * K ** -0.498 * math.exp(-1.497 * K ** -0.694)
    C = 0.00637 * (phi - 100.0) ** 0.381 if phi > 100.0 else 0.0
    E = A - 0.028 - C * (Bf - 0.0454)
    return min(max(E, 0.0), 1.0), K, phi, Re_d


ICING_BODIES = [
    # (name, characteristic diameter m, total length m, note)
    ("wing leading edge", 2 * R_LE_FRAC * MAC, B, "LE cylinder at the MAC radius"),
    ("h-tail leading edge", 2 * R_LE_FRAC * pd.C_HT, pd.B_HT, "tail chord"),
    ("fins (2) leading edges", 2 * R_LE_FRAC * pd.C_VT, 2 * pd.B_VT, "fin chord"),
    ("tail booms (2)", pd.BOOM_D, 2 * pd.L_TAIL * pd.BOOM_L_FRAC, "cylinders"),
    ("masts (6)", pd.MAST_D, 6 * pd.MAST_L, "bare cylinders"),
    ("mast gimbal pods (2)", pd.MAST_GIMBAL_D, 2 * pd.MAST_GIMBAL_D, "as a cylinder of their diameter"),
    ("pod nose", pd.D_POD_EQ, pd.D_POD_EQ, "blunt body, as a cylinder"),
    ("Starlink fairing", pd.STARLINK_T * 2.5, pd.STARLINK_W, "fairing depth"),
    ("dome mast", pd.DOME_D, pd.DOME_H, "cylinder"),
    ("turret (exposed cap)", pd.GIMBAL_D, pd.GIMBAL_D * pd.GIMBAL_EXPOSED, "sphere as a cylinder"),
]


def icing_rates(h_alt=pd.CRUISE_ALT, V=None, lwc=LWC_CM, T_C=T_ICING_C):
    """Catch rate per body (kg/s), thickness rate on the wing LE (m/s)."""
    dT = dt_for_ambient(h_alt, T_C)
    rho, T_K, mu = pd.isa(h_alt, dT)
    V = pd.cruise_point(MTOW, rho, mu)[0] if V is None else V
    rows = []
    for name, D, L, note in ICING_BODIES:
        E, K, phi, Re_d = collection_efficiency(D, V, rho, T_K, lwc=lwc)
        mdot = E * lwc * V * D * L
        rows.append(dict(name=name, D=D, L=L, E=E, K=K, mdot=mdot, note=note))
    m_total = sum(r["mdot"] for r in rows)
    E_wing = rows[0]["E"]
    D_le = rows[0]["D"]
    thick_rate = E_wing * lwc * V / RHO_ICE_RIME      # m/s on the stagnation region, uniform cap
    return dict(rows=rows, m_total=m_total, thick_rate=thick_rate, V=V, rho=rho, T_K=T_K,
                E_wing=E_wing, D_le=D_le)


ICING = icing_rates()
ICING_IM = icing_rates(lwc=LWC_IM)
T_TO_FULL_PENALTY_S = ICE_FULL_PENALTY_TC * MAC / ICING["thick_rate"]
M_ICE_EXPOSURE = ICING["m_total"] * ICE_EXPOSURE_MIN * 60.0
T_ICE_EXPOSURE = ICING["thick_rate"] * ICE_EXPOSURE_MIN * 60.0
PENALTY_FRAC_EXPOSURE = min(1.0, T_ICE_EXPOSURE / (ICE_FULL_PENALTY_TC * MAC))


def iced_polar(rho, mu, V, penalty=1.0):
    """Layer 1's polar with the ice penalty applied: CD0 x (1 + f rise), the
    induced term untouched. Returns (CD0_iced, k, CLmax_iced)."""
    CD0, k, e, _ = pd.drag_polar(V, rho, mu)
    return CD0 * (1 + penalty * CD0_RISE_ADOPTED), k, pd.CLMAX_3D * (1 - penalty * CLMAX_LOSS_ADOPTED)


def power_iced(m, V, rho, mu, penalty=1.0, hotel=HOTEL_W):
    CD0, k, _ = iced_polar(rho, mu, V, penalty)
    q = 0.5 * rho * V * V
    CL = m * G0 / (q * S)
    D = q * S * (CD0 + k * CL * CL)
    P_sh = D * V / pd.ETA_PROP_CRUISE
    return pd.electric_power_for(P_sh, V, pd.ETA_PROP_CRUISE) + hotel, CL, D


def iced_cruise(penalty=1.0, m_ice=None, hotel=HOTEL_W, h_alt=pd.CRUISE_ALT, dT=None):
    """Best-endurance point on the iced polar at the iced 1.3 Vs floor, and
    what the CLEAN cruise speed's margin has become."""
    dT = dt_for_ambient(h_alt, T_ICING_C) if dT is None else dT
    rho, T_K, mu = pd.isa(h_alt, dT)
    m_ice = M_ICE_EXPOSURE if m_ice is None else m_ice
    m = MTOW + m_ice
    _, _, clmax_i = iced_polar(rho, mu, V_CRUISE_TAS, penalty)
    Vs_clean = pd.stall_speed(MTOW, rho)
    Vs_iced = pd.stall_speed(m, rho, cl=clmax_i)
    V_lo = pd.CRUISE_VS_MARGIN * Vs_iced
    best = None
    V = V_lo
    while V < 3.0 * Vs_iced:
        P, CL, D = power_iced(m, V, rho, mu, penalty, hotel)
        if best is None or P < best[1]:
            best = (V, P, CL, D)
        V += 0.05
    V_clean = pd.cruise_point(MTOW, rho, mu)[0]
    P_clean = pd.cruise_point(MTOW, rho, mu)[1]
    return dict(V=best[0], P=best[1], CL=best[2], D=best[3], Vs_clean=Vs_clean, Vs_iced=Vs_iced,
                margin_at_clean_V=V_clean / Vs_iced, V_clean=V_clean, P_clean=P_clean,
                clmax_iced=clmax_i, m=m, rho=rho, V_eas=best[0] * math.sqrt(rho / pd.RHO_SL),
                E_avail=E_STATION_AVAIL_WH)


def endurance_iced(penalty=1.0, hotel_extra=0.0, cloud_frac=CLOUD_FRACTION):
    """On-station hours if the aircraft ices at the start of the station and
    keeps the ice (rime does not shed in a -10 C stream), flying at the iced
    1.3 Vs floor; and the mean over a sortie that is in cloud a stated
    fraction of the time with the ice retained once formed (= the iced
    figure). Returns (t_iced h, t_clean h)."""
    ic = iced_cruise(penalty, hotel=HOTEL_W + hotel_extra)
    t_iced = E_STATION_AVAIL_WH / ic["P"]
    t_clean = E_STATION_AVAIL_WH / (ic["P_clean"] + hotel_extra)
    return t_iced, t_clean, ic


def anti_ice_power(lwc=LWC_CM, T_C=T_ICING_C, evaporative=False):
    """Wing + tail leading-edge anti-ice: the impinging water heated from the
    cloud temperature to the surface (melting what arrives as ice), plus the
    convective loss of a warm wrap in the stream; evaporative adds L_v."""
    ic = icing_rates(lwc=lwc, T_C=T_C)
    m_wing = ic["rows"][0]["mdot"] + ic["rows"][1]["mdot"] + ic["rows"][2]["mdot"]
    dT_w = ANTI_ICE_T_SURF_C - T_C
    q_water = m_wing * (CP_ICE * (0.0 - T_C) + L_FUSION + CP_WATER * ANTI_ICE_T_SURF_C
                        + (L_VAPOUR if evaporative else 0.0))
    A_wrap = LE_WRAP_FRAC * (S + pd.S_HT + 2 * pd.S_VT)
    T_film = ic["T_K"] + 0.5 * dT_w
    h = h_forced_plate(ic["V"], LE_WRAP_FRAC * MAC, T_film, ic["rho"])
    q_conv = h * A_wrap * dT_w
    m_mat = HEATER_FILM_KG_M2 * A_wrap
    return dict(q_water=q_water, q_conv=q_conv, P=q_water + q_conv, A=A_wrap, h=h,
                m_mat=m_mat, m_wing_rate=m_wing)


def pitot_power(lwc=LWC_CM, T_C=T_ICING_C, V=None, h_alt=pd.CRUISE_ALT):
    dT = dt_for_ambient(h_alt, T_C)
    rho, T_K, mu = pd.isa(h_alt, dT)
    V = pd.cruise_point(MTOW, rho, mu)[0] if V is None else V
    E, K, phi, Re_d = collection_efficiency(PITOT_D, V, rho, T_K)
    mdot = E * lwc * V * PITOT_D * PITOT_L
    dT_s = PITOT_T_SURF_C - T_C
    T_film = T_K + 0.5 * dT_s
    h = h_forced_cylinder(V, PITOT_D, T_film, rho)
    A = math.pi * PITOT_D * PITOT_L
    q_conv = h * A * dT_s
    q_wet = mdot * (CP_ICE * (0.0 - T_C) + L_FUSION + CP_WATER * PITOT_T_SURF_C)
    q_evap = mdot * L_VAPOUR
    return dict(E=E, mdot=mdot, h=h, q_conv=q_conv, q_wet=q_wet, q_evap=q_evap,
                P_running_wet=q_conv + q_wet, P_dry=q_conv + q_wet + q_evap, V=V, T_K=T_K)


PITOT = pitot_power()
P_PITOT_ICING_W = PITOT["P_dry"]
P_PITOT_EXTRA_W = P_PITOT_ICING_W - PITOT_IDLE_W
TAT_CRUISE = total_air_temperature(pd.T_CR, V_CRUISE_TAS)

# ═══════════════════════════════════════════════════ 8. the hot day, +50 C
G_SOLAR = 1000.0            # W/m^2, clear-sky noon irradiance on a normal surface — standard
ALPHA_SKIN = 0.35           # solar absorptivity, light grey paint — ASSUMED (0.2 white .. 0.9 dark)
ALPHA_BAND = (0.20, 0.90)
T_GROUND_HOT_C = 65.0       # C, sunlit sand under the aircraft — ASSUMED (radiates to the belly)
SOAK_START_C = 25.0         # C, the pack's temperature out of the vehicle — ASSUMED
T_PACK_LAUNCH_GATE_C = 45.0 # C, a BMS launch gate this file proposes — a decision
DUST_CONC_KG_M3 = 0.2e-6    # kg/m^3, harmattan haze mean — ASSUMED (0.1-0.5 mg/m^3 haze)
DUST_CONC_STORM_KG_M3 = 1.0e-6   # kg/m^3, a dust-storm hour — ASSUMED (1-5 mg/m^3)
DUST_D = 20e-6              # m, the mass-median dust particle — ASSUMED
RHO_DUST = 2650.0           # kg/m^3, quartz
WINDOW_D = 0.080            # m, the turret window diameter — ASSUMED
WINDOW_LOOK_FRAC = 0.30     # fraction of the flight the window faces the stream — ASSUMED
DT_HOT_DESIGN = dt_for_ambient(0.0, pd.T_AMB_MAX)       # +50 C at sea level = layer 1's DT_HOT


def skin_solar(T_amb_C, V, rho, alpha=ALPHA_SKIN, static=False):
    """Skin equilibrium above ambient under G_SOLAR on the projected side
    (D L) with the loss over the wetted area: forced or natural convection +
    radiation; returns (T_skin C, h_total, absorbed W)."""
    T_amb = T_amb_C + T_REF_K
    Q_sun = alpha * G_SOLAR * pd.D_POD_EQ * pd.L_POD
    T_s = T_amb + 10.0
    for _ in range(40):
        h, h_c = h_skin_external(V, T_amb, rho, T_s, static)
        T_new = T_amb + Q_sun / (h * A_POD_WET)
        if abs(T_new - T_s) < 1e-6:
            T_s = T_new
            break
        T_s = 0.5 * (T_s + T_new)
    return T_s - T_REF_K, h, Q_sun


def pod_air_hot(T_amb_C, V, rho, Q_int, static=False, alpha=ALPHA_SKIN):
    """Pod air with the sun on the skin: the skin sits at its solar
    equilibrium plus the internal load; the air is above it by the internal film."""
    T_skin_C, h, Q_sun = skin_solar(T_amb_C, V, rho, alpha, static)
    T_amb = T_amb_C + T_REF_K
    # internal heat raises the skin further and the air above the skin
    T_skin = T_skin_C + T_REF_K + Q_int / (h * A_POD_WET)
    T_air = T_skin + Q_int / (H_IN_NAT * A_POD_WET)
    return T_air - T_REF_K, T_skin - T_REF_K


def pack_soak_hot(T_air_C, T0_C=SOAK_START_C, ins_t=None, t_end=6 * 3600.0, dt=30.0):
    """The pack in a hot pod air, static, no load: T(t) and the time to the
    launch gate and to the cell limit. First-order with UA_ins."""
    ins_t = INS_T_ADOPTED if ins_t is None else ins_t
    UA = ua_insulation(ins_t)
    tau = C_PACK_J_K / UA
    def T_at(t):
        return T_air_C + (T0_C - T_air_C) * math.exp(-t / tau)
    def t_to(T_C):
        if T_C >= T_air_C or T_C <= T0_C:
            return float("inf")
        return -tau * math.log((T_C - T_air_C) / (T0_C - T_air_C))
    return dict(tau_h=tau / 3600.0, T_1h=T_at(3600.0), T_4h=T_at(4 * 3600.0),
                t_gate_h=t_to(T_PACK_LAUNCH_GATE_C) / 3600.0, t_limit_h=t_to(T_CELL_MAX_C) / 3600.0)


def pack_mission_hot(T0_C=T_PACK_LAUNCH_GATE_C, h_field=pd.FIELD_ELEV_DESIGN, dT=pd.DT_HOT,
                     ins_t=None, dt=20.0):
    """The pack's temperature through a hot-day sortie: climb at the climb
    self-heat, station at the cruise self-heat, the pod air at its solar
    in-flight value. Returns (T_end_climb C, T_max C, T_end C)."""
    ins_t = INS_T_ADOPTED if ins_t is None else ins_t
    UA = ua_insulation(ins_t)
    T = T0_C + T_REF_K
    T_max = T
    h0, h1 = h_field, h_field + pd.H_AGL_DESIGN
    E_cl, t_cl, _ = pd.climb_energy_dT(MTOW, h0, h1, dT)
    n = int(round((h1 - h0) / pd.CLIMB_STEP_M))
    for i in range(n):
        h = h0 + (i + 0.5) * pd.CLIMB_STEP_M
        rho, T_K, mu = pd.isa(h, dT)
        V = pd.CRUISE_VS_MARGIN * pd.stall_speed(MTOW, rho)
        T_air = pod_air_hot(T_K - T_REF_K, V, rho, Q_POD_INTERNAL_W)[0] + T_REF_K
        T += (P_SELF_CLIMB_25C_W - UA * (T - T_air)) / C_PACK_J_K * (t_cl / n)
        T_max = max(T_max, T)
    T_climb_end = T
    rho, T_K, mu = cruise_ambient(h_field, dT)
    V = pd.cruise_point(MTOW, rho, mu)[0]
    T_air = pod_air_hot(T_K - T_REF_K, V, rho, Q_POD_INTERNAL_W)[0] + T_REF_K
    t_st = pd.endurance_at(h_field, dT)[0] * 3600.0
    t = 0.0
    while t < t_st:
        T += (P_SELF_CRUISE_25C_W - UA * (T - T_air)) / C_PACK_J_K * dt
        T_max = max(T_max, T)
        t += dt
    return T_climb_end - T_REF_K, T_max - T_REF_K, T - T_REF_K, T_air - T_REF_K


def dust_on_window(hours, conc=DUST_CONC_KG_M3, V=V_CRUISE_TAS, look_frac=WINDOW_LOOK_FRAC):
    """Areal dust load on the window and the geometric obscuration of a
    monolayer of spheres: coverage = m_area x 3 / (2 rho_p d). Collection
    efficiency of a 20 um particle on an 80 mm window is computed with the
    same droplet correlation (density scaled)."""
    rho, T_K, mu = pd.isa(pd.CRUISE_ALT, pd.DT_HOT)
    # inertia parameter with the particle density in place of water's
    E, K, phi, Re_d = collection_efficiency(WINDOW_D, V, rho, T_K, d=DUST_D * math.sqrt(RHO_DUST / RHO_WATER))
    flux = E * conc * V * look_frac            # kg/m^2 s onto the window
    m_area = flux * hours * 3600.0
    coverage = min(1.0, m_area * 3.0 / (2.0 * RHO_DUST * DUST_D))
    return dict(E=E, flux=flux, m_area=m_area, coverage=coverage, mg_cm2=m_area * 100.0)   # kg/m^2 -> mg/cm^2


# ═══════════════════════════════════════ 8a. the avionics bay at cold (rev 7)
# The operator's decision (rev 7): "budget heaters" — hold the -40 C ambient
# without a parts change. A verification pass (research/Fischer26E - Research R6 Component Specs.md)
# found three component operating floors above the envelope: the Jetson Orin
# Nano module -25 C, the Cube Orange+ -10 C, the Starlink Mini -30 C. The
# Starlink is already handled (the cold radome box, R-PD-SL-T, section 5). The
# Jetson and the Cube are handled HERE: a small insulated bay (a foam box with
# a film heater lining, the controller already counted in HEATER_CTRL_MASS)
# around the two, sized on two cases and checked on three more.
#   (a) IN FLIGHT at the -40 C corner the bay AIR stays at or above the binding
#       floor plus a margin, on the bay's own dissipation (Jetson + FC), with
#       the heater at whatever power the maths says (zero, if it says so).
#   (b) ON THE GROUND the parts warm from the -40 C soak to that floor within a
#       stated time on umbilical power, the avionics unpowered, the heater the
#       only source. The parts are the lumped mass; the heater warms the bay
#       air and the air warms the parts through the enclosure's film and radiation.
#   (c) checks, not sizing inputs: the CEILING at the cold corner (a closed bay
#       around 20 W runs warm), the HOT corners, and the single-fault heater.
# Floors and part dimensions are CITED to research/Fischer26E - Research R6 Component Specs.md.
JETSON_T_MIN_C = -25.0       # C, Orin Nano module, TTP surface — CITED r6 row 1e (every source found; primary datasheet unread)
CUBE_T_MIN_C = -10.0         # C, Cube Orange+ operating minimum — CITED r6 row 2c (PX4 docs)
CUBE_T_MAX_C = 55.0          # C, Cube Orange+ operating maximum — CITED r6 row 2c
JETSON_TTP_MAX_C = 80.0      # C, Orin Nano TTP surface maximum — CITED r6 row 1e
BAY_MARGIN_K = 5.0           # K kept above the binding floor and below the ceiling — ASSUMED (the Starlink box's SL_MARGIN_K practice)
BAY_P_W = P_JETSON_W + P_FC_W   # W, dissipated INSIDE the bay in flight (pd's hotel lines; the servo/BMS share stays outside)
BAY_FLOORS = [("Jetson Orin Nano module", JETSON_T_MIN_C), ("Cube Orange+", CUBE_T_MIN_C)]
BAY_BINDING = max(BAY_FLOORS, key=lambda r: r[1])           # the higher floor binds: the Cube
T_BAY_MIN_C = BAY_BINDING[1] + BAY_MARGIN_K                  # C, the bay-air floor in flight and the parts' target on the ground
T_BAY_MAX_C = CUBE_T_MAX_C - BAY_MARGIN_K                    # C, the bay-air ceiling (Cube operating maximum less the margin)
# part envelopes (m): CITED r6 row 1f (Jetson Super dev kit incl. heatsink, 103 x 90.5 x 34.8) and row 2a
# (Cube carrier 94.5 x 44.3 x 17.3 with the 38.25 x 38.25 x 22.3 Cube on it); masses are pd's (JETSON_MASS, FC_MASS)
JETSON_BOX_M = (0.103, 0.0905, 0.0348)
CUBE_CARRIER_M = (0.0945, 0.0443, 0.0173)
CUBE_ON_CARRIER_M = 0.0223
CUBE_STACK_M = (CUBE_CARRIER_M[0], CUBE_CARRIER_M[1], CUBE_CARRIER_M[2] + CUBE_ON_CARRIER_M)
BAY_CLEARANCE_M = 0.010      # m, between parts and to each wall, for the film, cables and air — ASSUMED
BAY_IN_L = max(JETSON_BOX_M[0], CUBE_STACK_M[0]) + 2 * BAY_CLEARANCE_M                     # side by side across the pod
BAY_IN_W = JETSON_BOX_M[1] + CUBE_STACK_M[1] + 3 * BAY_CLEARANCE_M
BAY_IN_H = max(JETSON_BOX_M[2], CUBE_STACK_M[2]) + 2 * BAY_CLEARANCE_M
BAY_FOAM_T_MIN = INS_T_MIN   # m, the thinnest buildable foam wall — ASSUMED (the pack's own sweep minimum)
BAY_CP_PARTS = 900.0         # J/kg K, aluminium heatsink + PCB + silicon, mass-weighted — ASSUMED (700-1100)
BAY_CP_FILM = 1100.0         # J/kg K, polyimide film — class figure
BAY_EPS_PARTS = 0.80         # emissivity of the parts' faces (anodised Al, PCB) — ASSUMED
BAY_WARMUP_TARGET_MIN = WARMUP_TARGET_MIN   # min, the parts reach T_BAY_MIN_C in the pack's own window so the bay adds no time to the ground sequence — ASSUMED
BAY_RATE_MAX_K_MIN = RATE_MAX_K_MIN         # K/min, parts heating-rate ceiling, the pack's — ASSUMED
BAY_FILM_W_M2_MAX = FILM_W_M2_MAX           # W/m^2, polyimide film continuous rating (class figure, section 2d)
BAY_T_GRID = [i * INS_T_STEP for i in range(0, 7)]   # m, the foam sweep: 0 (bare box) to 30 mm


def _box_area(a, b, c):
    return 2.0 * (a * b + a * c + b * c)


def _box_volume(a, b, c):
    return a * b * c


BAY_A_IN = _box_area(BAY_IN_L, BAY_IN_W, BAY_IN_H)                       # m^2, the inside faces (the film lines them)
BAY_V_IN = _box_volume(BAY_IN_L, BAY_IN_W, BAY_IN_H)
BAY_A_PARTS = _box_area(*JETSON_BOX_M) + _box_area(*CUBE_STACK_M)        # m^2, the parts' faces (bounding boxes)
BAY_M_PARTS = pd.JETSON_MASS + pd.FC_MASS                                # kg, pd's rows (CITED; the FC row holds the whole FC group)
BAY_EPS_EFF = 1.0 / (1.0 / BAY_EPS_PARTS + 1.0 / EPS_SKIN - 1.0)          # two grey parallel surfaces


def bay_outer(t):
    """Outer box dimensions (L, W, H) for a foam wall t."""
    return BAY_IN_L + 2 * t, BAY_IN_W + 2 * t, BAY_IN_H + 2 * t


def bay_ua(t):
    """Bay air to pod air, W/K: the foam wall (mean-area conduction) in series with the
    outside natural-convection film — `ua_insulation` on the bay's own areas."""
    return ua_insulation(t, A_in=BAY_A_IN, A_out=_box_area(*bay_outer(t)))


def bay_foam_kg(t):
    """kg of foam in the walls: outer less inner volume at RHO_FOAM."""
    return (_box_volume(*bay_outer(t)) - BAY_V_IN) * RHO_FOAM


M_BAY_FILM = HEATER_FILM_KG_M2 * BAY_A_IN     # kg, install's film kg/m^2 over the inside faces
RHO_AIR_BAY_COLD = pd.isa(pd.FIELD_ELEV_DESIGN, DT_GROUND_COLD)[0]
C_BAY_J_K = (BAY_M_PARTS * BAY_CP_PARTS + M_BAY_FILM * BAY_CP_FILM
             + RHO_AIR_BAY_COLD * BAY_V_IN * CP_AIR)    # J/K, parts + film + air, all carried on the parts node (conservative)


def pod_air_flight(h_field, dT):
    """Pod air (K) on station with the pack film holding the pack, as env_extras
    solves it — the bay's sink in flight. The bay's own dissipation is part of
    Q_POD_INTERNAL_W already, so the pod air is the same with or without the bay."""
    rho, T_K, mu = cruise_ambient(h_field, dT)
    V = pd.cruise_point(MTOW, rho, mu)[0]
    T_C = T_K - T_REF_K
    return pack_steady(T_K, V, rho, INS_T_ADOPTED,
                       P_SELF_CRUISE_COLD_W if T_C < T_SET_PACK_C else P_SELF_CRUISE_25C_W)["T_air"]


def bay_flight(T_pod_K, t=None, P=None):
    """In flight at a pod-air temperature: bay air with no heater, the heater W the
    floor needs (thermostat), and the bay air with it. P defaults to BAY_P_W."""
    t = BAY_FOAM_T if t is None else t
    P = BAY_P_W if P is None else P
    UA = bay_ua(t)
    T_free = T_pod_K + P / UA
    heater = max(0.0, UA * (T_BAY_MIN_C + T_REF_K - T_pod_K) - P)
    return dict(UA=UA, T_free=T_free, heater=heater, T_air=T_pod_K + (P + heater) / UA)


BAY_FLIGHT_CASES = [(lbl, pod_air_flight(hf, dT)) for lbl, hf, dT in COLD_CASES_FLIGHT]
BAY_POD_AIR_MIN_K = min(T for _l, T in BAY_FLIGHT_CASES)               # the colder in-flight pod air (the mountain station)
BAY_UA_MAX_FLIGHT = BAY_P_W / (T_BAY_MIN_C + T_REF_K - BAY_POD_AIR_MIN_K)    # W/K, the largest UA that needs no heater
BAY_UA_MIN_CEIL = BAY_P_W / (T_BAY_MAX_C + T_REF_K - max(T for _l, T in BAY_FLIGHT_CASES))   # W/K, the smallest UA the ceiling allows (warmest pod air)
BAY_T_FLOOR_NEED = next((t for t in BAY_T_GRID if bay_ua(t) <= BAY_UA_MAX_FLIGHT), None)   # m: the thinnest foam requirement (a) imposes
BAY_FOAM_T = max(BAY_T_FLOOR_NEED if BAY_T_FLOOR_NEED is not None else BAY_T_GRID[-1], BAY_FOAM_T_MIN)   # m, ADOPTED
BAY_UA = bay_ua(BAY_FOAM_T)
BAY_M_FOAM = bay_foam_kg(BAY_FOAM_T)
M_BAY_TOTAL = BAY_M_FOAM + M_BAY_FILM
BAY_A_OUT = _box_area(*bay_outer(BAY_FOAM_T))
BAY_OUTER_M = bay_outer(BAY_FOAM_T)
_VOL_BAY = pd.volume_closure()
BAY_FITS_POD = (BAY_OUTER_M[1] <= _VOL_BAY["W_in"]) and (BAY_OUTER_M[2] <= _VOL_BAY["H_in"])   # across the pack bay's own width/height; the station's section is loft's
BAY_FLIGHT = [(lbl, bay_flight(T)) for lbl, T in BAY_FLIGHT_CASES]
BAY_HEATER_FLIGHT_W = max(r["heater"] for _l, r in BAY_FLIGHT)      # W, nominal in-flight heater at the colder adopted case
BAY_FAULT_P_W = P_FC_W                                              # W, the single fault: the Jetson down, the FC alone dissipating
BAY_FAULT_HEATER_W = bay_flight(BAY_POD_AIR_MIN_K, P=BAY_FAULT_P_W)["heater"]   # W, thermostat heater in that fault (not a design case, not in the hotel)


def bay_warmup(P_film, t=None, T_amb_K=None, t_end=3 * 3600.0, dt=2.0, T_stop_C=None):
    """Ground warm-up on the umbilical, avionics unpowered: the film (P_film W)
    heats the bay air (a quasi-static node); the air heats the parts (the lumped
    node, C_BAY_J_K) through the film (H_IN_NAT) and radiation; the air loses
    to the pod air at the soak temperature through bay_ua (the pod air is
    taken at the soak, the cold bound: the pack's own warm-up lifts it). Euler;
    returns dict(t s, E_wh film energy, E_out_wh, rate K/min, T_air_end C, T_parts_end C)."""
    t = BAY_FOAM_T if t is None else t
    T_amb_K = _field_air(DT_GROUND_COLD)[1] if T_amb_K is None else T_amb_K
    T_stop_K = (T_BAY_MIN_C if T_stop_C is None else T_stop_C) + T_REF_K
    UA = bay_ua(t)
    T_p = T_a = T_amb_K
    tt, E_in, E_out, rate = 0.0, 0.0, 0.0, 0.0
    while tt < t_end - 1e-9:
        G = (H_IN_NAT + h_rad(BAY_EPS_EFF, T_p, T_a)) * BAY_A_PARTS
        T_a = (P_film + G * T_p + UA * T_amb_K) / (G + UA)
        dTp = G * (T_a - T_p) / C_BAY_J_K
        rate = max(rate, dTp * 60.0)
        T_p += dTp * dt
        E_in += P_film * dt
        E_out += UA * (T_a - T_amb_K) * dt
        tt += dt
        if T_p >= T_stop_K:
            break
    return dict(t=tt, E_wh=E_in / 3600.0, E_out_wh=E_out / 3600.0, rate=rate, P=P_film,
                T_air_end=T_a - T_REF_K, T_parts_end=T_p - T_REF_K, W_m2=P_film / BAY_A_IN)


def bay_warmup_power_for(t_target_s, t=None, T_amb_K=None):
    """Bisection on the film power that brings the parts to T_BAY_MIN_C in t_target_s."""
    lo, hi = 0.5, 2000.0
    for _ in range(50):
        P = 0.5 * (lo + hi)
        if bay_warmup(P, t, T_amb_K, t_end=4 * t_target_s)["t"] > t_target_s:
            lo = P
        else:
            hi = P
    return hi


P_BAY_WARMUP_W = bay_warmup_power_for(BAY_WARMUP_TARGET_MIN * 60.0)
BAY_WARMUP = bay_warmup(P_BAY_WARMUP_W)
BAY_WARMUP_SINK_WARM = bay_warmup(bay_warmup_power_for(BAY_WARMUP_TARGET_MIN * 60.0, T_amb_K=T_REF_K + pack_steady(
    _field_air(DT_GROUND_COLD)[1], 0.0, RHO_FIELD_COLD, INS_T_ADOPTED, 0.0, Q_int=0.0, static=True)["T_air"] - T_REF_K),
    T_amb_K=T_REF_K + pack_steady(_field_air(DT_GROUND_COLD)[1], 0.0, RHO_FIELD_COLD, INS_T_ADOPTED, 0.0,
                                  Q_int=0.0, static=True)["T_air"] - T_REF_K)   # sensitivity: sink at the warmed pod air
BAY_TAU_PARTS_S = C_BAY_J_K / ((H_IN_NAT + h_rad(BAY_EPS_EFF, 253.15, 253.15)) * BAY_A_PARTS)   # s, the parts-to-air lag

# the closed bay at the hot corners (a CHECK: nothing in this file sizes a vent)
_rho_bh, _T_bh, _mu_bh = cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)
BAY_POD_AIR_HOT_FLIGHT_C = pod_air_hot(_T_bh - T_REF_K, pd.cruise_point(MTOW, _rho_bh, _mu_bh)[0], _rho_bh,
                                       Q_POD_INTERNAL_W, False)[0]
BAY_POD_AIR_HOT_STATIC_C = pod_air_hot(pd.T_AMB_MAX, 0.0, pd.isa(0.0, DT_HOT_DESIGN)[0], Q_POD_INTERNAL_W, True)[0]
BAY_AIR_HOT_FLIGHT_C = BAY_POD_AIR_HOT_FLIGHT_C + BAY_P_W / BAY_UA          # C, the closed bay in the +50 C day's cruise
BAY_UA_OPEN_REQ = BAY_P_W / (T_BAY_MAX_C - BAY_POD_AIR_HOT_FLIGHT_C)        # W/K, the conductance a switched path must reach at that corner
BAY_HOT_FLIGHT_OK = BAY_AIR_HOT_FLIGHT_C <= T_BAY_MAX_C


# ═══════════════════════════════════════════════════ 9. the corners
def env_extras(h_field, dT, in_cloud=False):
    """The environmental hotel additions on station at a corner, W, by item."""
    rho, T_K, mu = cruise_ambient(h_field, dT)
    T_C = T_K - T_REF_K
    V = pd.cruise_point(MTOW, rho, mu)[0]
    items = []
    st = pack_steady(T_K, V, rho, INS_T_ADOPTED, P_SELF_CRUISE_COLD_W if T_C < T_SET_PACK_C else P_SELF_CRUISE_25C_W)
    items.append(("pack heater film", st["heater"]))
    items.append(("pack I^2R rise at +5 C", P_I2R_EXTRA_CRUISE_W if T_C < T_SET_PACK_C else 0.0))
    items.append(("avionics bay heater", bay_flight(st["T_air"])["heater"]))      # rev 7: zero while the bay's own 20 W holds the floor
    cr = cryo_steady(T_C)
    # the cooler's SAVING at cold is not banked: the 25 W is a table figure on
    # a quote-only cooler, so only an excess over it is charged (a stated rule)
    items.append(("cryocooler input over table", max(0.0, cr["delta"])))
    g = gimbal_case(T_C, h_field + pd.H_AGL_DESIGN, dT)
    items.append(("turret hold heater", g["heater"]))
    # the bearings sit at the turret's internal temperature, which the hold
    # heater keeps at GIMBAL_T_MIN_C or above
    gr = grease_case(GREASE_ADOPTED, max(g["T_int"], GIMBAL_T_MIN_C))
    items.append(("gimbal bearing drag (low-T grease)", max(0.0, gr["P_extra"])))
    pit = pitot_power(T_C=T_C) if T_C < T_SET_PACK_C else None
    items.append(("pitot heat (dry probe)", (pit["P_dry"] if in_cloud else pit["P_running_wet"]) - PITOT_IDLE_W
                  if pit else 0.0))
    total = sum(w for _, w in items)
    return items, total, T_C, V, st


CORNERS = [
    # (label, h_field, dT, in_cloud)
    ("design, 500 m field, ISA", pd.FIELD_ELEV_DESIGN, 0.0, False),
    ("sea-level field, ISA", 0.0, 0.0, False),
    ("1,500 m mountain field, ISA", pd.FIELD_ELEV_MAX, 0.0, False),
    (f"500 m field, ISA{pd.DT_HOT:+.0f} (Sahel)", pd.FIELD_ELEV_DESIGN, pd.DT_HOT, False),
    (f"1,500 m field, ISA{pd.DT_HOT:+.0f} (hot and high)", pd.FIELD_ELEV_MAX, pd.DT_HOT, False),
    (f"500 m field, {pd.T_AMB_MIN:+.0f} C at {pd.CRUISE_ALT:,.0f} m (arctic, adopted corner)",
     pd.FIELD_ELEV_DESIGN, pd.DT_COLD, False),
    (f"1,500 m field, ISA{pd.DT_COLD:+.1f} (arctic mountain)", pd.FIELD_ELEV_MAX, pd.DT_COLD, False),
    (f"500 m field, {T_ICING_C:+.0f} C at {pd.CRUISE_ALT:,.0f} m, in cloud (icing)", pd.FIELD_ELEV_DESIGN,
     dt_for_ambient(pd.CRUISE_ALT, T_ICING_C), True),
    (f"500 m field, ISA{DT_COLD_REV2:+.0f} (SENSITIVITY: rev-2 reading)", pd.FIELD_ELEV_DESIGN, DT_COLD_REV2, False),
    (f"1,500 m field, ISA{DT_COLD_REV2:+.0f} (SENSITIVITY: rev-2 reading)", pd.FIELD_ELEV_MAX, DT_COLD_REV2, False),
]


def corner_table():
    out = []
    for lbl, hf, dT, cloud in CORNERS:
        items, extra, T_C, V, st = env_extras(hf, dT, cloud)
        t0 = pd.endurance_at(hf, dT)[0]                       # layer 1, no env loads
        t_env = pd.endurance_at(hf, dT, hotel=HOTEL_W + extra)[0]
        t_fb = endurance_fallback(hf, dT, HOTEL_W + extra)
        note = ""
        if cloud:
            t_iced, t_clean, ic = endurance_iced(PENALTY_FRAC_EXPOSURE, hotel_extra=extra)
            note = f"iced {t_iced:.2f} h"
            t_env = min(t_env, t_iced)
        out.append(dict(label=lbl, h_field=hf, dT=dT, T_C=T_C, V=V, extra=extra, items=items,
                        t0=t0, t_env=t_env, t_fb=t_fb, note=note, met=t_env >= pd.T_ONSTATION_REQ,
                        sensitivity="SENSITIVITY" in lbl))
    return out


def _corner(tag):
    return [r for r in CORNER_ROWS if tag in r["label"]][0]


CORNER_ROWS = corner_table()
CORNER_ROWS_ENVELOPE = [r for r in CORNER_ROWS if not r["sensitivity"]]   # the envelope; sensitivities excluded
T_ARCTIC_NO_HEATER_H = pd.endurance_at(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[0]   # layer 1's figure
T_ARCTIC_WITH_HEATER_H = _corner("adopted corner")["t_env"]
T_ARCTIC_MTN_WITH_HEATER_H = _corner("arctic mountain")["t_env"]
T_ICING_H = _corner("icing")["t_env"]
WORST_CORNER = min(CORNER_ROWS_ENVELOPE, key=lambda r: r["t_env"])

# ── the ADOPTED cold corner (revision 3, A-25 closed by layer 1): -40 C static at
# the station altitude in flight, -40 C at the field on the ground. The verdict
# against the requirement is taken on the design corner; the mountain station
# in the same air is published with its own verdict; ISA-55 is a sensitivity.
T_COLD_STATION_C = cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[1] - T_REF_K      # -40 C
T_COLD_STATION_MTN_C = cruise_ambient(pd.FIELD_ELEV_MAX, pd.DT_COLD)[1] - T_REF_K     # colder, same air
T_COLD_FIELD_C = pd.isa(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[1] - T_REF_K               # the field under the flight case
T_ARCTIC_M40_WITH_HEATER_H = T_ARCTIC_WITH_HEATER_H            # kept for rev-2 readers: the adopted corner IS -40 C static
T_ARCTIC_M40_MTN_WITH_HEATER_H = T_ARCTIC_MTN_WITH_HEATER_H    # kept for rev-2 readers: the mountain on pd.DT_COLD
T_ARCTIC_REV2_WITH_HEATER_H = _corner(f"ISA{DT_COLD_REV2:+.0f}")["t_env"]          # SENSITIVITY, 500 m
T_ARCTIC_REV2_MTN_WITH_HEATER_H = [r for r in CORNER_ROWS if r["sensitivity"]][1]["t_env"]   # SENSITIVITY, 1,500 m
COLD_VERDICT_ADOPTED = T_ARCTIC_WITH_HEATER_H >= pd.T_ONSTATION_REQ     # THE verdict (R-PD-PACK-T, A-25)
COLD_VERDICT_MTN = T_ARCTIC_MTN_WITH_HEATER_H >= pd.T_ONSTATION_REQ
COLD_VERDICT_REV2 = T_ARCTIC_REV2_WITH_HEATER_H >= pd.T_ONSTATION_REQ  # sensitivity only
# the environmental hotel on station at the adopted corner, by item (W)
ARCTIC_ITEMS = dict(_corner("adopted corner")["items"])
ARCTIC_ENV_W = _corner("adopted corner")["extra"]
ARCTIC_MTN_ENV_W = _corner("arctic mountain")["extra"]
# the ground power the -40 C soak makes a launch PREREQUISITE (R-ENV-1): the pack
# warm-up film and the unpowered turret's pre-heat run together on the umbilical
GROUND_POWER_W = P_FILM_W + P_TURRET_PREHEAT_W
GROUND_POWER_REQUIRED = T_SOAK_C < pd.BASELINE_CELL["T_min_dis"] or T_SOAK_C < GIMBAL_T_MIN_C
GROUND_POWER_WITH_BAY_W = GROUND_POWER_W + P_BAY_WARMUP_W             # W on the umbilical, R-ENV-1 plus the bay

# ── R-ENV-7 as DATA: the icing operating limit `ops` owns and `fcs` enforces
# (v1 cross-audit A-24). The band is the operating decision this file writes:
# supercooled cloud is the icing case between freezing and -20 C, where App. C's
# continuous-maximum LWC is largest; below it cloud is mostly glaciated —
# ASSUMED reading of the App. C envelope, not a climatology.
VISIBLE_MOISTURE_T_HI_C = 0.0     # C, upper edge of the no-flight band (freezing)
VISIBLE_MOISTURE_T_LO_C = -20.0   # C, lower edge — ASSUMED (see above)
_IC_FULL = iced_cruise()          # full penalty, at the exposure's ice mass
T_ICED_STATION_H, T_CLEAN_STATION_ICING_DAY_H, _ = endurance_iced(PENALTY_FRAC_EXPOSURE)
R_ENV_7 = dict(
    id="R-ENV-7", owner="ops", enforced_by="fcs",
    rule=(f"no flight in visible moisture at {VISIBLE_MOISTURE_T_HI_C:.0f} to {VISIBLE_MOISTURE_T_LO_C:+.0f} C "
          f"static air temperature; the on-station requirement is stated IN CLEAR AIR"),
    t_hi_c=VISIBLE_MOISTURE_T_HI_C, t_lo_c=VISIBLE_MOISTURE_T_LO_C,
    exit_within_min=T_TO_FULL_PENALTY_S / 60.0,               # inadvertent entry: out before 1% chord of ice
    v_floor_iced_tas=_IC_FULL["V"], v_floor_iced_eas=_IC_FULL["V_eas"],   # fcs speed floor after an entry
    vs_iced_tas=_IC_FULL["Vs_iced"], margin_at_clean_speed=_IC_FULL["margin_at_clean_V"],
    t_station_iced_h=T_ICED_STATION_H,                        # plan on this after an entry
    t_station_req_h=pd.T_ONSTATION_REQ,
    meets_req_iced=T_ICED_STATION_H >= pd.T_ONSTATION_REQ,
)
OPERATING_LIMITS = [R_ENV_7]      # the list `ops` imports; every entry is a dict with id/owner/rule
R_ENV7_BAND_C = (VISIBLE_MOISTURE_T_HI_C, VISIBLE_MOISTURE_T_LO_C)   # C, the band as a symbol (ops looks for it)


def _pd_states_clear_air():
    """Does layer 1 state the on-station requirement IN CLEAR AIR (A-24)? Read
    from pd's own source text — the qualifier is printed, not a symbol."""
    try:
        with open(pd.__file__, encoding="utf-8") as f:
            src = f.read()
    except OSError:
        return False
    return "IN CLEAR AIR" in src.upper() and "T_ONSTATION_REQ" in src


PD_REQ_CLEAR_AIR = _pd_states_clear_air()
R_ENV_7["requirement_qualified"] = PD_REQ_CLEAR_AIR     # pd: "1.5 h on station ... IN CLEAR AIR"
# A-24: with the qualifier the requirement is MET or FAILED in clear air only; the
# iced sortie is the published consequence of an inadvertent cloud entry, not a
# verdict on the requirement. Without it the iced figure would fail it.
ICING_FAILS_REQUIREMENT = (not PD_REQ_CLEAR_AIR) and T_ICED_STATION_H < pd.T_ONSTATION_REQ


def icing_limit_applies(T_static_C, visible_moisture):
    """True when R-ENV-7 forbids the flight condition: visible moisture at a
    static temperature inside the band (edges included)."""
    return bool(visible_moisture) and VISIBLE_MOISTURE_T_LO_C <= T_static_C <= VISIBLE_MOISTURE_T_HI_C

# ═══════════════════════════════════════════ 10. the heater/env mass build-up
# against layer 1's "heaters (pitot, pack film, gimbal)" row (HEATER_MASS)
PITOT_HEATED_MASS = 0.040     # kg, heated probe + controller — class figure
PITOT_BARE_MASS = 0.015       # kg, the unheated probe the row would otherwise carry — class figure
WINDOW_HEATER_MASS = 0.020    # kg, ITO/film window heater — class figure
TURRET_HEATER_MASS = 0.030    # kg, a film on the gimbal base — class figure
HEATER_CTRL_MASS = 0.060      # kg, heater controller + NTCs + wiring — ASSUMED


def _starlink_box_worst():
    """The box the coldest ADOPTED in-flight case needs, at that case's cruise
    speed (the rev-2 ISA-55 sensitivity does not size hardware)."""
    worst = 0.0
    for lbl, hf, dT in COLD_CASES_FLIGHT:
        rho, T, mu = cruise_ambient(hf, dT)
        V = pd.cruise_point(MTOW, rho, mu)[0]
        worst = max(worst, starlink_box_for(T, V, rho, pd.STARLINK_T_MIN + SL_MARGIN_K + T_REF_K))
    return worst


def starlink_box_ambient_limit(box_t, h_alt=pd.CRUISE_ALT):
    """The cruise ambient (C) at which the boxed dish reaches SL_T_MAX_C: bisection."""
    lo, hi = -60.0, 60.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        dT = dt_for_ambient(h_alt, mid)
        rho, T, mu = pd.isa(h_alt, dT)
        V = pd.cruise_point(MTOW, rho, mu)[0]
        if starlink_temperature(T, V, rho, box_t)[0] - T_REF_K > SL_T_MAX_C:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


STARLINK_BOX_T = _starlink_box_worst()
SL_BOX_T_AMB_MAX_C = starlink_box_ambient_limit(STARLINK_BOX_T)
STARLINK_BOX_T_M40 = starlink_box_for(cruise_ambient(pd.FIELD_ELEV_DESIGN, DT_M40_DESIGN)[1],
                                      V_CRUISE_TAS, cruise_ambient(pd.FIELD_ELEV_DESIGN, DT_M40_DESIGN)[0],
                                      pd.STARLINK_T_MIN + SL_MARGIN_K + T_REF_K)
M_STARLINK_BOX = starlink_box_mass(STARLINK_BOX_T) if math.isfinite(STARLINK_BOX_T) else 0.0
ENV_MASS_ROWS = [
    ("pack heater film (install's kg/m^2 x area)", M_HEATER_FILM_INSTALL, "in install's pack module row"),
    (f"pack foam, adopted thickness less install's {INS_T_INSTALL * 1000:.0f} mm", FOAM_MASS_DELTA, "delta on install's foam row"),
    ("heated pitot probe less a bare probe", PITOT_HEATED_MASS - PITOT_BARE_MASS, "class figure"),
    ("turret window heater", WINDOW_HEATER_MASS, "class figure"),
    ("turret base heater film", TURRET_HEATER_MASS, "class figure"),
    ("heater controller, sensors, wiring", HEATER_CTRL_MASS, "ASSUMED"),
    (f"avionics bay foam box, {BAY_FOAM_T * 1000:.0f} mm (Jetson + Cube)", BAY_M_FOAM, "computed: foam volume x RHO_FOAM"),
    ("avionics bay film heater (lining)", M_BAY_FILM, "computed: install's film kg/m^2 x inside area"),
    ("Starlink cold radome box (cold-climate kit)", M_STARLINK_BOX, "computed foam + skin"),
]
M_ENV_TOTAL = sum(m for _, m, _ in ENV_MASS_ROWS)
M_ENV_ALWAYS_FITTED = M_ENV_TOTAL - M_STARLINK_BOX
ENV_MASS_DELTA_L1 = M_ENV_ALWAYS_FITTED - pd.HEATER_MASS     # against the layer-1 row
HEATER_ROW_KG = M_ENV_ALWAYS_FITTED - M_HEATER_FILM_INSTALL - FOAM_MASS_DELTA   # what the heater ROW holds
HEATER_ROW_DELTA_KG = HEATER_ROW_KG - pd.HEATER_MASS          # the delta `mass` takes on that row
HEATER_ROW_TOL_KG = 0.010   # kg, "converged" band on the heater row — ASSUMED (class-figure resolution)
HEATER_ROW_CONVERGED = abs(HEATER_ROW_DELTA_KG) <= HEATER_ROW_TOL_KG


# ═══════════════════════════════════════════════════════════════ reports
def _hdr(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def cold_report():
    print("=" * 78)
    print("FISCHER 26E — LAYER 3 `env`: COLD SOAK, HOT DAY, ICING, THE HEATER ENERGY")
    print("=" * 78)
    print()
    print(f"  aircraft {MTOW:.2f} kg, cruise {V_CRUISE_TAS:.2f} m/s TAS at {pd.CRUISE_ALT:,.0f} m "
          f"({V_CRUISE_EAS:.2f} EAS), hotel {HOTEL_W:.0f} W, {pd.T_ONSTATION_REQ:.1f} h required")
    print(f"  pack data source: {PACK_SOURCE}")
    print(f"  fischer26e_install.py {'FOUND — its pack geometry, heat capacity, insulation placeholder and self-heating are used' if HAVE_INSTALL else 'NOT FOUND — layer-1 placeholders carried, marked ASSUMED'}")
    _hdr("1. THE COLD CORNER — ambient states")
    print(f"  layer 1's ADOPTED cold corner (revision 3, A-25): {pd.T_AMB_MIN:+.0f} C static air at the station altitude")
    print(f"  in flight, pd.DT_COLD = ISA{pd.DT_COLD:+.2f} K (the field under it is {T_COLD_FIELD_C:+.1f} C); on the ground the")
    print(f"  aircraft soaks at {T_SOAK_C:+.0f} C at the {pd.FIELD_ELEV_DESIGN:,.0f} m field, pd.DT_COLD_GROUND = ISA{pd.DT_COLD_GROUND:+.2f} K.")
    print(f"  In-flight cases (station air) — the first two are the corner, the rest a SENSITIVITY:")
    for lbl, hf, dT in COLD_CASES:
        rho, T, mu = cruise_ambient(hf, dT)
        V = pd.cruise_point(MTOW, rho, mu)[0]
        print(f"    {lbl:58s} {T - T_REF_K:+6.1f} C  rho {rho:.3f}  V {V:5.2f} m/s")
    print(f"  rev 1-2's ISA{DT_COLD_REV2:+.0f} at every altitude ({COLD_MISSIONS[2][3]['T_air'] - T_REF_K:+.0f} C pod air) would ask "
          f"{P_PACK_FILM_STATION_REV2_W / max(P_PACK_FILM_STATION_W, 1e-9):.1f}x the")
    print(f"  adopted corner's station film; it sizes nothing here.")
    tat, M, rise = TAT_CRUISE
    print(f"  total air temperature at cruise: M {M:.3f}, kinetic rise {rise:.2f} K — the probes and the")
    print(f"  skin see the static temperature; there is no ram heating to lean on.")

    _hdr("2. THE PACK THERMAL NETWORK — cold soak")
    print(f"  pack block {BLOCK_L * 1000:.0f} x {BLOCK_W * 1000:.0f} x {BLOCK_H * 1000:.0f} mm, {A_PACK_SURF:.3f} m^2 of faces, "
          f"C {C_PACK_J_K / 1000:.1f} kJ/K ({C_PACK_J_K / PACK['m_cells']:.0f} J/kg K of cells)")
    print(f"  pod {pd.L_POD:.2f} m x {pd.D_POD_EQ:.3f} m, wetted {A_POD_WET:.3f} m^2 ({POD_TAPER_WET_FRAC:.2f} pi D L, layer 1's construction)")
    print(f"  network: cells -> foam (k {K_FOAM:.3f} W/m K) -> enclosure film ({H_IN_NAT:.0f} W/m^2 K, ASSUMED) -> pod air")
    print(f"           -> shell film ({H_IN_NAT:.0f}) -> skin -> forced plate over the pod + radiation (eps {EPS_SKIN:.2f}) -> ambient")
    print(f"  Biot number of the cell block (h {H_IN_NAT:.0f}, half-height, k ~1 W/m K): {BIOT_PACK:.2f} — "
          f"{'lumped is fair (< 0.1 strictly, < 0.4 to a few K)' if BIOT_PACK < 0.4 else 'NOT lumped: the core lags the skin'}")
    print(f"  internal dissipation in the pod air: Jetson {P_JETSON_W:.0f} + FC {P_FC_W:.0f} + servo/BMS {P_SERVO_BMS_W:.0f} = "
          f"{Q_POD_INTERNAL_W:.0f} W (the rest of the hotel is outside the pod)")
    print(f"  self-heating: I^2R {P_SELF_CRUISE_25C_W:.1f} W at cruise, {P_SELF_CLIMB_25C_W:.1f} W in climb at +25 C; "
          f"x{R_COLD_FACTOR:.1f} at +{T_SET_PACK_C:.0f} C (ASSUMED) = {P_SELF_CRUISE_COLD_W:.1f} / {P_SELF_CLIMB_COLD_W:.1f} W")
    print(f"     the extra {P_I2R_EXTRA_CRUISE_W:.1f} W of cold I^2R at cruise is charged to the bus as an environmental load")
    print()
    print(f"  2a. INSULATION TRADE at the adopted corner (heater energy weighs {K_ENERGY_MASS * 1000:.2f} g/Wh at the pack's usable density)")
    vol = pd.volume_closure()
    print(f"  {'foam mm':>8s}{'UA W/K':>8s}{'P_st W':>8s}{'E_mission Wh':>13s}{'as pack kg':>11s}{'foam kg':>8s}{'total kg':>9s}{'fits bay':>9s}{'t_station h':>12s}")
    for r in INS_TRADE_ROWS:
        print(f"  {r['t'] * 1000:8.0f}{ua_insulation(r['t']):8.3f}{r['P_st']:8.1f}{r['E']:13.0f}{r['m_energy']:11.3f}"
              f"{r['m_foam']:8.3f}{r['m_total']:9.3f}{'yes' if r['fits'] else 'NO':>9s}{r['t_station']:12.2f}")
    m_opt = min(INS_TRADE_ROWS, key=lambda r: r["m_total"])
    print(f"  least total mass at {m_opt['t'] * 1000:.0f} mm; the bay allows {INS_T_ADOPTED * 1000:.0f} mm: the block is "
          f"{BLOCK_W * 1000:.0f} mm wide in a {vol['W_in'] * 1000:.0f} mm bay,")
    print(f"  so the insulation is VOLUME-LIMITED, not mass-optimised. ADOPTED {INS_T_ADOPTED * 1000:.0f} mm foam: "
          f"UA {UA_INS_ADOPTED:.3f} W/K, tau {TAU_PACK_H:.1f} h.")
    print(f"  install carries {INS_T_INSTALL * 1000:.0f} mm, which "
          + ("fits the bay." if INS_T_INSTALL_FITS else "does not fit the width either (UPSTREAM FINDING 2)."))
    print(f"  aerogel blanket at the same {INS_T_ADOPTED * 1000:.0f} mm (k {K_AEROGEL:.3f}, {RHO_AEROGEL:.0f} kg/m^3): mission heater "
          f"{AEROGEL_MISSION['E_total']:.0f} Wh, {M_AEROGEL:.3f} kg blanket, "
          f"total {AEROGEL_M_TOTAL:.3f} kg vs foam {INS_TRADE_BEST['m_total']:.3f} kg -> "
          f"{'aerogel is lighter overall' if AEROGEL_M_TOTAL < INS_TRADE_BEST['m_total'] else 'foam is lighter overall'}")
    print()
    print(f"  2b. WARM-UP FROM THE {T_SOAK_C:+.0f} C GROUND SOAK (pd.DT_COLD_GROUND), static at the {pd.FIELD_ELEV_DESIGN:,.0f} m field, on the umbilical")
    print(f"  film power for +{T_SET_PACK_C:.0f} C in {WARMUP_TARGET_MIN:.0f} min: {P_FILM_W:.0f} W = {WARMUP['W_m2'] / 1e4:.3f} W/cm^2 "
          f"({WARMUP['W_m2'] / FILM_W_M2_MAX:.0%} of a polyimide film's {FILM_W_M2_MAX / 1e4:.1f} W/cm^2)")
    print(f"     energy {WARMUP['E_wh']:.0f} Wh from GROUND POWER, of which {WARMUP['E_out_wh']:.0f} Wh leaks; peak rate "
          f"{WARMUP['rate']:.2f} K/min against a {RATE_MAX_K_MIN:.1f} K/min ceiling -> "
          f"{'MET' if WARMUP['rate'] <= RATE_MAX_K_MIN else 'FAILED: slow the warm-up'}")
    print(f"     the adiabatic power at the rate ceiling is {P_FILM_RATE_LIMIT_W:.0f} W; the film is sized by the window, not the rate")
    print(f"  R-ENV-1: the Si-anode baseline is rated to discharge at {pd.BASELINE_CELL['T_min_dis']:.0f} C and CANNOT self-heat from")
    print(f"     {T_SOAK_C:+.0f} C; the P45B ({pd.FALLBACK_CELL['T_min_dis']:.0f} C) can. Ground power at the rail is a launch")
    print(f"     prerequisite on the baseline cell, not a convenience: {P_FILM_W:.0f} W for {WARMUP['t'] / 60:.0f} min.")
    print(f"     The turret soaks with it: its electronics are rated {GIMBAL_T_MIN_C:+.0f} C, so it is held there UNPOWERED on")
    print(f"     {P_TURRET_PREHEAT_W:.1f} W of base film before power-on; the umbilical carries {GROUND_POWER_W:.0f} W together "
          f"({'a PREREQUISITE' if GROUND_POWER_REQUIRED else 'not required'}).")
    print(f"  once warm, static hold at {T_SOAK_C:+.0f} C on the umbilical: {P_HOLD_STATIC_W:.1f} W; "
          f"{HOLD_UNPOWERED_MIN:.0f} min unpowered before launch costs {HOLD_DROP_K:.2f} K")
    print()
    print(f"  2c. THE MISSION HEATER ENERGY AND THE ON-STATION TIME WITH IT (pd.endurance_at(hotel=...))")
    print(f"  {'case':52s}{'P_st W':>7s}{'E_cl':>6s}{'E_st':>6s}{'E_de':>6s}{'E_tot Wh':>9s}{'no-htr h':>9s}{'with h':>8s}{'P45B h':>8s}")
    for (lbl, hf, dT, m), (_, _, _, mf) in zip(COLD_MISSIONS, COLD_MISSIONS_FB):
        t0 = pd.endurance_at(hf, dT)[0]
        t_fb = endurance_fallback(hf, dT, HOTEL_W + mf["P_extra_station"])
        print(f"  {lbl[:52]:52s}{m['P_station']:7.1f}{m['E_climb']:6.0f}{m['E_station']:6.0f}{m['E_desc']:6.0f}"
              f"{m['E_total']:9.0f}{t0:9.2f}{m['t_station']:8.2f}{t_fb:8.2f}")
    m0 = COLD_MISSIONS[0][3]
    print(f"  climb heater energy is zero: the climb current's I^2R ({P_SELF_CLIMB_COLD_W:.0f} W) exceeds the loss through")
    print(f"  {UA_INS_ADOPTED:.2f} W/K; the pack WARMS in the climb. On station the film runs {m0['P_station']:.1f} W at the adopted")
    print(f"  corner (pod air {m0['T_air'] - T_REF_K:+.0f} C, skin {m0['T_skin'] - T_REF_K:+.0f} C, h_ext {m0['h_ext']:.0f} W/m^2 K).")
    print(f"  The pack heater ALONE costs {T_ARCTIC_NO_HEATER_H - m0['t_station']:.2f} h of the {T_ARCTIC_NO_HEATER_H:.2f} h layer 1 prints without it;")
    print(f"  section 8 adds the turret, the probe and the cold I^2R and gives the corner {T_ARCTIC_WITH_HEATER_H:.2f} h.")
    print(f"  P45B on the same basis (same +{T_SET_PACK_C:.0f} C floor, same-mass pack, R {R_PACK_FB_25C * 1000:.1f} mOhm): "
          f"R-PD-CELL's {pd.T_ONSTATION_FALLBACK:.2f} h ISA figure, less the heater.")
    print(f"  Neither cell's capacity at +{T_SET_PACK_C:.0f} C is published at 0.2 C; the endurance above assumes the +25 C")
    print(f"  usable energy at the +{T_SET_PACK_C:.0f} C floor (R-ENV-2 measures it).")


def cryo_report():
    _hdr("3. THE CRYOCOOLER, THE TURRET, THE BEARINGS, THE SERVOS")
    print(f"  cooler as a Carnot-fraction machine (eta {CRYO_ETA_CARNOT:.2f}, cold end {CRYO_T_COLD_K:.0f} K, rejector ambient "
          f"+{CRYO_DT_REJ_K:.0f} K), calibrated to")
    print(f"  layer 1's {P_CRYO_STEADY_W:.0f} W at {CRYO_T_REF_C:+.0f} C: cold load {Q_CRYO_LOAD_REF_W:.2f} W "
          f"({Q_CRYO_DET_W:.2f} detector + {K_CRYO_PAR_W_K * 1000:.1f} mW/K parasitic), COP {_COP_ref:.3f}")
    print(f"  {'ambient':>10s}{'T_rej C':>9s}{'load W':>8s}{'COP':>7s}{'input W':>9s}{'vs table':>9s}{'reject W':>9s}{'cool-down':>11s}")
    for c, t in ((CRYO_AT_M40, CRYO_COOLDOWN_M40_S), (CRYO_AT_REF, CRYO_COOLDOWN_REF_S), (CRYO_AT_P50, CRYO_COOLDOWN_P50_S)):
        print(f"  {c['T_amb']:+9.0f} C{c['T_rej']:9.0f}{c['Q_load']:8.2f}{c['cop']:7.3f}{c['P_in']:9.1f}{c['delta']:+9.1f}{c['Q_rej']:9.1f}"
              f"{t / 60:9.1f} min")
    print(f"  cool-down on {P_CRYO_COOLDOWN_W:.0f} W (layer 1), cold mass {C_CRYO_COLD_J_K:.1f} J/K calibrated to {CRYO_COOLDOWN_REF_MIN:.0f} min at "
          f"{CRYO_T_REF_C:+.0f} C; the compressor's own rating is {CRYO_T_MIN_C:+.0f}/{CRYO_T_REJ_MAX_C:+.0f} C (class)")
    print(f"  at cold the cooler draws LESS ({CRYO_AT_M40['delta']:+.1f} W) and cools down faster; at {pd.T_AMB_MAX:+.0f} C it draws "
          f"{CRYO_AT_P50['delta']:+.1f} W more. Layer 1's")
    print(f"  sensitivity row 'hotel 160 W (cryocooler at -40 C)' has the sign wrong: the cold costs are the heaters, not the cooler.")
    print()
    print(f"  TURRET: {pd.GIMBAL_D * 1000:.0f} mm sphere, {pd.GIMBAL_EXPOSED:.0%} in the stream ({A_TURRET_EXPOSED:.4f} m^2), the rest to pod air;")
    print(f"  dissipates cooler input + cold load + electronics {P_GIMBAL_ELEC_W:.0f} + motors {P_GIMBAL_MOTORS_W:.0f} W; "
          f"electronics rated {GIMBAL_T_MIN_C:+.0f}/{GIMBAL_T_MAX_C:+.0f} C (class)")
    print(f"  {'case':50s}{'amb C':>7s}{'Q W':>6s}{'T_int C':>8s}{'heater W':>9s}{'T_rej C':>8s}  rejection")
    rows = []
    for lbl, hf, dT in COLD_CASES:
        rho, T, mu = cruise_ambient(hf, dT)
        rows.append((lbl, gimbal_case(T - T_REF_K, hf + pd.H_AGL_DESIGN, dT)))
    rho_h, T_h, _ = cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)
    g_hot_cruise = gimbal_case(T_h - T_REF_K, pd.CRUISE_ALT, pd.DT_HOT)
    rows.append((f"hot day cruise, ISA{pd.DT_HOT:+.0f} at {pd.CRUISE_ALT:,.0f} m", g_hot_cruise))
    rows.append((f"static on the rail, {pd.T_AMB_MAX:+.0f} C, steady", gimbal_case(pd.T_AMB_MAX, 0.0, DT_HOT_DESIGN, static=True)))
    g_static = gimbal_case(pd.T_AMB_MAX, 0.0, DT_HOT_DESIGN, static=True, cooldown=True)
    rows.append((f"static on the rail, {pd.T_AMB_MAX:+.0f} C, COOL-DOWN {P_CRYO_COOLDOWN_W:.0f} W", g_static))
    rows.append((f"ground soak {T_SOAK_C:+.0f} C at the field, cool-down", GIMBAL_GROUND_COOLDOWN_COLD))
    for lbl, g in rows:
        print(f"  {lbl[:50]:50s}{g['T_amb']:+7.0f}{g['Q']:6.1f}{g['T_int']:+8.1f}{g['heater']:9.1f}{g['T_rej']:+8.0f}  "
              f"{'OK' if g['rej_ok'] else 'FAILED: above ' + format(CRYO_T_REJ_MAX_C, '.0f') + ' C'}")
    g0, gm, gs = rows[0][1], rows[1][1], rows[2][1]
    print(f"  at the adopted corner ({g0['T_amb']:+.0f} C at station) the turret sits at {g0['T_int']:+.0f} C on its own "
          f"{g0['Q']:.0f} W: a {g0['heater']:.1f} W hold heater;")
    print(f"  {gm['heater']:.1f} W at the mountain station ({gm['T_amb']:+.0f} C); the rev-2 ISA{DT_COLD_REV2:+.0f} sensitivity "
          f"would need {gs['heater']:.1f} W.")
    print(f"  ON THE GROUND, soaked at {T_SOAK_C:+.0f} C and unpowered, the turret is below its {GIMBAL_T_MIN_C:+.0f} C rating: "
          f"{P_TURRET_PREHEAT_W:.1f} W of base film")
    print(f"  holds it there before power-on (ground power, R-ENV-1); once on, the cool-down's own dissipation holds it at "
          f"{GIMBAL_GROUND_COOLDOWN_COLD['T_int']:+.0f} C.")
    print(f"  R-ENV-3: the cooler shall NOT be cooled down static at {pd.T_AMB_MAX:+.0f} C without forced air: the turret would sit at")
    print(f"     {g_static['T_int']:+.0f} C and the rejector at {g_static['T_rej']:+.0f} C against the {CRYO_T_REJ_MAX_C:+.0f} C limit. A ground blower "
          f"giving the in-flight h ({g_hot_cruise['h']:.0f} W/m^2 K) or")
    print(f"     shade + a cool-down in the climb is the procedure; `ops` owns the sequence.")
    print()
    print(f"  BEARING GREASE (Walther on two stated points; Palmgren viscous torque at {GIMBAL_BEARING_RPM:.0f} rpm, floor {PALMGREN_NU_N_FLOOR:.0f} cSt.rpm)")
    print(f"  {'grease':50s}{'nu -40 cSt':>11s}{'T ratio -40':>12s}{'+W at -40':>10s}{'T ratio -32':>12s}{'+W at -32':>10s}")
    for name in GREASES:
        g40 = grease_case(name, pd.T_AMB_MIN)
        g32 = grease_case(name, GIMBAL_T_MIN_C)
        print(f"  {name:50s}{g40['nu_cold']:11,.0f}{g40['torque_ratio']:12.1f}{g40['P_extra']:10.1f}{g32['torque_ratio']:12.1f}{g32['P_extra']:10.1f}")
    ga = grease_case(GREASE_ADOPTED, GIMBAL_T_MIN_C)
    print(f"  friction is {GIMBAL_FRICTION_FRAC:.0%} of the {P_GIMBAL_MOTORS_W:.0f} W stabilisation mean at +{GREASE_T_WARM_C:.0f} C (ASSUMED). "
          f"ADOPTED: {GREASE_ADOPTED},")
    print(f"  pour point <= {GREASE_POUR_POINT_REQ_C:+.0f} C; with the turret held at {GIMBAL_T_MIN_C:+.0f} C the bearings cost {ga['P_extra']:.1f} W more.")
    print(f"  A general lithium grease at {pd.T_AMB_MIN:+.0f} C is {grease_case(list(GREASES)[0], pd.T_AMB_MIN)['torque_ratio']:.0f}x the warm torque: the axis stalls (R-ENV-4).")
    print()
    print(f"  SERVOS: the hobby/industrial-light class is rated to {SERVO_T_MIN_CLASS_C:+.0f} C; the tail servos sit on the booms in")
    print(f"  free stream at the ambient and cannot be heated for less than the pack film costs. R-ENV-5: servos rated")
    print(f"  to {SERVO_T_MIN_MIL_C:+.0f} C (a low-temperature grease and a -40 C-rated potentiometer/encoder), cold-chamber proven.")


def starlink_report():
    _hdr(f"4. THE STARLINK MINI AT {pd.T_AMB_MIN:+.0f} C — R-PD-SL-T")
    print(f"  {pd.STARLINK_L * 1000:.0f} x {pd.STARLINK_W * 1000:.0f} x {pd.STARLINK_T * 1000:.1f} mm, {P_STARLINK_W:.0f} W, rated {pd.STARLINK_T_MIN:+.0f}/{SL_T_MAX_C:+.0f} C (spec); "
          f"dorsal, underside on the fairing (adiabatic, ASSUMED)")
    print(f"  top {SL_A_TOP:.4f} m^2 + edges {SL_A_EDGE:.4f} m^2 convect (forced plate) and the top radiates to a sky "
          f"{T_SKY_DEPRESSION_K:.0f} K below ambient")
    print(f"  {'case':52s}{'amb C':>7s}{'bare C':>8s}{'box mm':>8s}{'boxed C':>9s}  verdict")
    for lbl, hf, dT in COLD_CASES:
        rho, T, mu = cruise_ambient(hf, dT)
        V = pd.cruise_point(MTOW, rho, mu)[0]
        bare = starlink_temperature(T, V, rho, 0.0)[0] - T_REF_K
        t_box = starlink_box_for(T, V, rho, pd.STARLINK_T_MIN + SL_MARGIN_K + T_REF_K)
        boxed = starlink_temperature(T, V, rho, STARLINK_BOX_T)[0] - T_REF_K
        v = ("bare is in spec" if bare >= pd.STARLINK_T_MIN else
             f"bare FAILS by {pd.STARLINK_T_MIN - bare:.0f} K; boxed {'holds the margin' if boxed >= pd.STARLINK_T_MIN + SL_MARGIN_K - 1e-9 else 'FAILS'}")
        print(f"  {lbl[:52]:52s}{T - T_REF_K:+7.0f}{bare:+8.1f}{t_box * 1000:8.0f}{boxed:+9.1f}  {v}")
    rho_h, T_h, mu_h = cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)
    V_h = pd.cruise_point(MTOW, rho_h, mu_h)[0]
    hot_bare = starlink_temperature(T_h, V_h, rho_h, 0.0)[0] - T_REF_K
    hot_boxed = starlink_temperature(T_h, V_h, rho_h, STARLINK_BOX_T)[0] - T_REF_K
    print(f"  ADOPTED: a {STARLINK_BOX_T * 1000:.0f} mm closed-cell PE foam radome box over the top and edges, {M_STARLINK_BOX:.3f} kg "
          f"(foam + {SL_SKIN_KG_M2:.2f} kg/m^2 skin),")
    print(f"  RF loss {rf_loss_db(STARLINK_BOX_T):.4f} dB one way at {SL_RF_F_HZ / 1e9:.0f} GHz (tan d {SL_RF_TAN_DELTA:.0e}) — the terminal's own {P_STARLINK_W:.0f} W is the heater;")
    print(f"  no heater film, no extra power. It is a COLD-CLIMATE KIT ITEM: on the ISA{pd.DT_HOT:+.0f} cruise the boxed dish sits at "
          f"{hot_boxed:+.0f} C")
    print(f"  against its {SL_T_MAX_C:+.0f} C limit (bare: {hot_bare:+.0f} C); the box comes off above a {SL_BOX_T_AMB_MAX_C:+.0f} C cruise ambient. "
          f"Sized at the coldest corner")
    print(f"  with a {SL_MARGIN_K:.0f} K margin; at the stated {pd.T_AMB_MIN:+.0f} C floor {STARLINK_BOX_T_M40 * 1000:.0f} mm would do.")
    print(f"  R-ENV-6: the terminal is powered up on the ground and reaches {pd.STARLINK_T_MIN:+.0f} C before launch (its own dissipation")
    print(f"     in the box from a {T_SOAK_C:+.0f} C soak); ice on the radome is a link loss the kit does not remove (section 6).")


def icing_report():
    _hdr("5. THE PITOT PROBE IN ICING")
    p = PITOT
    print(f"  probe {PITOT_D * 1000:.0f} mm x {PITOT_L * 1000:.0f} mm (class) at {p['V']:.1f} m/s, {T_ICING_C:+.0f} C, LWC {LWC_CM * 1000:.1f} g/m^3, MVD {MVD * 1e6:.0f} um:")
    print(f"  collection efficiency {p['E']:.2f}, water catch {p['mdot'] * 3600 * 1000:.1f} g/h; h {p['h']:.0f} W/m^2 K (Churchill-Bernstein)")
    print(f"  surface held at {PITOT_T_SURF_C:+.0f} C: convection {p['q_conv']:.1f} W + melt/warm {p['q_wet']:.1f} W = running-wet {p['P_running_wet']:.1f} W; "
          f"+ evaporate {p['q_evap']:.1f} W = dry probe {p['P_dry']:.1f} W")
    print(f"  layer 1 carries the probe as 'idle' inside a {P_FC_W:.0f} W line ({PITOT_IDLE_W:.0f} W ASSUMED): icing adds {P_PITOT_EXTRA_W:.1f} W "
          f"(UPSTREAM FINDING 3)")
    print(f"  the rule this file charges: pitot heat ON at the running-wet level whenever T_amb < +{T_SET_PACK_C:.0f} C, dry-probe in cloud")

    _hdr("6. ICING AT 3,700 m OVER NORDIC TERRAIN")
    ic = ICING
    print(f"  envelope: FAR 25 App. C continuous maximum at {T_ICING_C:+.0f} C: LWC {LWC_CM * 1000:.1f} g/m^3, MVD {MVD * 1e6:.0f} um (CITED); "
          f"intermittent max {LWC_IM * 1000:.1f} g/m^3")
    print(f"  in cloud {CLOUD_FRACTION:.0%} of the station in the cold season (ASSUMED, no climatology cited); "
          f"stated exposure {ICE_EXPOSURE_MIN:.0f} min")
    print(f"  collection by Finstad/Langmuir-Blodgett on each body's leading-edge diameter at {ic['V']:.1f} m/s, rho {ic['rho']:.3f}:")
    print(f"  {'body':28s}{'D mm':>7s}{'L m':>7s}{'K':>7s}{'E':>6s}{'catch g/h':>11s}  note")
    for r in ic["rows"]:
        print(f"  {r['name']:28s}{r['D'] * 1000:7.1f}{r['L']:7.2f}{r['K']:7.2f}{r['E']:6.2f}{r['mdot'] * 3600 * 1000:11.0f}  {r['note']}")
    print(f"  {'TOTAL':28s}{'':27s}{ic['m_total'] * 3600 * 1000:11.0f} g/h  (intermittent max: {ICING_IM['m_total'] * 3600 * 1000:.0f} g/h)")
    print(f"  wing LE ({ic['D_le'] * 1000:.1f} mm, r/c {R_LE_FRAC:.3f}): rime at {RHO_ICE_RIME:.0f} kg/m^3 grows {ic['thick_rate'] * 60000:.2f} mm/min; "
          f"1% chord ({ICE_FULL_PENALTY_TC * MAC * 1000:.1f} mm) in {T_TO_FULL_PENALTY_S / 60:.1f} min")
    print(f"  after {ICE_EXPOSURE_MIN:.0f} min: {M_ICE_EXPOSURE:.2f} kg of ice ({M_ICE_EXPOSURE / MTOW:.1%} of MTOW), {T_ICE_EXPOSURE * 1000:.1f} mm on the LE, "
          f"penalty fraction {PENALTY_FRAC_EXPOSURE:.2f}")
    print(f"  penalty band (Bragg et al. 2005 review, rime/roughness; ASSUMED reading): C_Lmax -{CLMAX_LOSS_BAND[0]:.0%}..-{CLMAX_LOSS_BAND[1]:.0%}, "
          f"CD0 +{CD0_RISE_BAND[0]:.0%}..+{CD0_RISE_BAND[1]:.0%}; adopted -{CLMAX_LOSS_ADOPTED:.0%} / +{CD0_RISE_ADOPTED:.0%}")
    t_iced, t_clean, cr = endurance_iced(PENALTY_FRAC_EXPOSURE)
    print(f"  iced: C_Lmax {cr['clmax_iced']:.3f} (clean {pd.CLMAX_3D:.3f}), Vs {cr['Vs_iced']:.2f} m/s (clean {cr['Vs_clean']:.2f}) at {cr['m']:.2f} kg;")
    print(f"     the clean cruise {cr['V_clean']:.2f} m/s is {cr['margin_at_clean_V']:.2f} Vs_iced — the {pd.CRUISE_VS_MARGIN:.1f} margin is GONE; "
          f"1.3 Vs_iced = {cr['V']:.2f} m/s TAS ({cr['V_eas']:.2f} EAS, V_Cmax {sd.V_CMAX:.2f})")
    print(f"     power at 1.3 Vs_iced {cr['P']:.0f} W vs clean {cr['P_clean']:.0f} W (+{cr['P'] / cr['P_clean'] - 1:.0%}); "
          f"on-station {t_iced:.2f} h iced vs {t_clean:.2f} h clean")
    lo = iced_cruise_band(CLMAX_LOSS_BAND[0], CD0_RISE_BAND[0])
    hi = iced_cruise_band(CLMAX_LOSS_BAND[1], CD0_RISE_BAND[1])
    print(f"     across the band: {lo['t']:.2f} h (light) .. {hi['t']:.2f} h (heavy); at the heavy edge the margin at the clean speed is "
          f"{hi['margin']:.2f} Vs_iced")
    ai = anti_ice_power()
    ae = anti_ice_power(evaporative=True)
    print()
    print(f"  CAN IT CARRY A DE-ICING SYSTEM? Wing + tail LE wrap {LE_WRAP_FRAC:.0%} chord = {ai['A']:.2f} m^2, h {ai['h']:.0f} W/m^2 K:")
    print(f"     running-wet anti-ice at +{ANTI_ICE_T_SURF_C:.0f} C: water {ai['q_water']:.0f} + convection {ai['q_conv']:.0f} = {ai['P']:.0f} W "
          f"= {ai['P'] / pd.P_CRUISE_W:.0%} of the {pd.P_CRUISE_W:.0f} W cruise")
    print(f"     evaporative (dry) anti-ice: {ae['P']:.0f} W = {ae['P'] / pd.P_CRUISE_W:.1f}x cruise; mats {ai['m_mat']:.2f} kg at {HEATER_FILM_KG_M2:.2f} kg/m^2")
    t_ai = pd.endurance_at(pd.FIELD_ELEV_DESIGN, dt_for_ambient(pd.CRUISE_ALT, T_ICING_C), hotel=HOTEL_W + ai["P"])[0]
    print(f"     with running-wet anti-ice on for the station: {t_ai:.2f} h. NO. The aircraft cannot carry wing de-icing.")
    req = pd.T_ONSTATION_REQ
    print(f"  OPERATING LIMIT (R-ENV-7, exported as env.R_ENV_7 for `ops`): no flight in visible moisture between "
          f"{VISIBLE_MOISTURE_T_HI_C:.0f} and {VISIBLE_MOISTURE_T_LO_C:+.0f} C. An inadvertent entry is")
    print(f"  exited within {T_TO_FULL_PENALTY_S / 60:.0f} min (1% chord), the autopilot holds {pd.CRUISE_VS_MARGIN:.1f} x the ICED stall speed "
          f"({cr['V']:.1f} m/s TAS at full penalty)")
    print(f"  and the sortie is planned on {t_iced:.2f} h, not {t_clean:.2f}: {t_iced - req:+.2f} h against the {req:.1f} h figure "
          f"({'it holds even iced' if t_iced >= req else 'it does not hold iced'}).")
    if PD_REQ_CLEAR_AIR:
        print(f"  THE REQUIREMENT IS QUALIFIED (A-24): layer 1 states {req:.1f} h on station IN CLEAR AIR (R-ENV-7 / R-OPS-16).")
        print(f"  The iced {t_iced:.2f} h is the published CONSEQUENCE of an inadvertent entry, not a verdict on the requirement:")
        print(f"  over Nordic terrain in the cold season {CLOUD_FRACTION:.0%} of station time is in cloud as this file assumes it, and")
        print(f"  those sorties are {'still' if t_iced >= req else 'NOT'} {req:.1f} h sorties — the operator plans them on {t_iced:.2f} h.")
    else:
        print(f"  Over Nordic terrain in the cold season that is {CLOUD_FRACTION:.0%} of the sorties as this file assumes them: "
              f"{pd.CRUISE_ALT:,.0f} m in cloud")
        print(f"  {'is flyable for' if t_iced >= req else 'is NOT flyable for'} the {req:.1f} h requirement; the requirement must say "
              f"'in clear air' (A-24, UPSTREAM).")
    print(f"  What IS protected: the probe ({P_PITOT_ICING_W:.0f} W), the turret window (heated, {WINDOW_HEATER_MASS * 1000:.0f} g), the radome by its own {P_STARLINK_W:.0f} W.")
    print(f"  Unprotected and unmodelled: the propeller blades (thrust loss and imbalance — a whirl-rig case for `prop`).")


def iced_cruise_band(clmax_loss, cd0_rise):
    """The iced cruise at a stated pair of penalties (the band edges)."""
    global CLMAX_LOSS_ADOPTED, CD0_RISE_ADOPTED
    a, b = CLMAX_LOSS_ADOPTED, CD0_RISE_ADOPTED
    CLMAX_LOSS_ADOPTED, CD0_RISE_ADOPTED = clmax_loss, cd0_rise
    try:
        t, tc, cr = endurance_iced(1.0)
    finally:
        CLMAX_LOSS_ADOPTED, CD0_RISE_ADOPTED = a, b
    return dict(t=t, margin=cr["margin_at_clean_V"], V=cr["V"], P=cr["P"])


def hot_report():
    _hdr(f"7. THE HOT DAY — {pd.T_AMB_MAX:+.0f} C, SAHEL")
    rho_sl = pd.isa(0.0, DT_HOT_DESIGN)[0]
    rho_h, T_h, mu_h = cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)
    V_h = pd.cruise_point(MTOW, rho_h, mu_h)[0]
    print(f"  the +50 C day is ISA{pd.DT_HOT:+.0f}: {pd.T_AMB_MAX:+.0f} C at sea level, {pd.isa(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[1] - T_REF_K:+.0f} C at the field, "
          f"{T_h - T_REF_K:+.0f} C at {pd.CRUISE_ALT:,.0f} m")
    print(f"  density altitude at the field {pd.density_altitude(pd.FIELD_ELEV_DESIGN, pd.DT_HOT):,.0f} m; layer 1 gives the corner "
          f"{pd.endurance_at(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[0]:.2f} h and the hot-and-high "
          f"{pd.endurance_at(pd.FIELD_ELEV_MAX, pd.DT_HOT)[0]:.2f} h (CITED, layer 1)")
    print(f"  solar {G_SOLAR:.0f} W/m^2 on the projected side, absorptivity {ALPHA_SKIN:.2f} (light grey, ASSUMED; band {ALPHA_BAND[0]:.1f}-{ALPHA_BAND[1]:.1f}):")
    print(f"  {'':44s}{'skin C':>8s}{'h W/m2K':>9s}{'pod air C':>10s}")
    for lbl, T_amb, V, rho, static, alpha in (
            (f"static on the rail, {pd.T_AMB_MAX:+.0f} C, natural convection", pd.T_AMB_MAX, 0.0, rho_sl, True, ALPHA_SKIN),
            (f"   same, dark skin alpha {ALPHA_BAND[1]:.1f}", pd.T_AMB_MAX, 0.0, rho_sl, True, ALPHA_BAND[1]),
            (f"   same, white skin alpha {ALPHA_BAND[0]:.1f}", pd.T_AMB_MAX, 0.0, rho_sl, True, ALPHA_BAND[0]),
            (f"in flight at {pd.CRUISE_ALT:,.0f} m, {T_h - T_REF_K:+.0f} C, {V_h:.1f} m/s", T_h - T_REF_K, V_h, rho_h, False, ALPHA_SKIN)):
        T_s, h, _ = skin_solar(T_amb, V, rho, alpha, static)
        T_a, T_s2 = pod_air_hot(T_amb, V, rho, Q_POD_INTERNAL_W, static, alpha)
        print(f"  {lbl:44s}{T_s2:+8.1f}{h:9.1f}{T_a:+10.1f}")
    T_air_static = pod_air_hot(pd.T_AMB_MAX, 0.0, rho_sl, Q_POD_INTERNAL_W, True)[0]
    sk = pack_soak_hot(T_air_static)
    print(f"  PACK SOAK in the sunlit pod (air {T_air_static:+.0f} C), from {SOAK_START_C:+.0f} C, tau {sk['tau_h']:.1f} h: "
          f"{sk['T_1h']:+.0f} C after 1 h, {sk['T_4h']:+.0f} C after 4 h;")
    print(f"     reaches the {T_PACK_LAUNCH_GATE_C:+.0f} C launch gate in {sk['t_gate_h']:.1f} h and the cell's {T_CELL_MAX_C:+.0f} C limit in {sk['t_limit_h']:.1f} h")
    tc, tmax, tend, tair = pack_mission_hot()
    print(f"  MISSION from the gate: climb self-heat {P_SELF_CLIMB_25C_W:.0f} W takes the pack to {tc:+.1f} C; on station (pod air {tair:+.0f} C,")
    print(f"     self-heat {P_SELF_CRUISE_25C_W:.1f} W) it ends at {tend:+.1f} C; peak {tmax:+.1f} C against {T_CELL_MAX_C:+.0f} C -> "
          f"{'MET' if tmax <= T_CELL_MAX_C else 'FAILED'}")
    print(f"  the insulation that saves the arctic case makes the pack a {sk['tau_h']:.1f} h thermal island: it neither cools in flight")
    print(f"  nor heats much. R-ENV-8: the aircraft is shaded before launch and the BMS gates launch at <= {T_PACK_LAUNCH_GATE_C:+.0f} C.")
    if HAVE_INSTALL:
        print()
        print(f"  ESC (from install): worst flight case '{install.ESC_WORST['label']}' derates to {install.ESC_WORST['I_derate']:.1f} A of "
              f"{install.I_MAX_A:.0f}; static on the rail at {pd.T_AMB_MAX:+.0f} C")
        print(f"     the junction reaches {install.ESC_HOT_STATIC['pt']['T_j'] - T_REF_K:.0f} C (limit {install.T_J_LIMIT:.0f}) — "
              f"{'met' if install.ESC_HOT_STATIC['met'] else 'NOT met'}; full-power static dwell {install.ESC_STATIC_DWELL_S:.0f} s (install's figures, cited)")
    else:
        print(f"  ESC: install not found — its hot-day derate is not available here (R-INSTALL).")
    g_cr = gimbal_case(T_h - T_REF_K, pd.CRUISE_ALT, pd.DT_HOT)
    print(f"  cryocooler at the hot cruise: input {g_cr['cryo']['P_in']:.1f} W ({g_cr['cryo']['delta']:+.1f}), turret {g_cr['T_int']:+.0f} C, "
          f"rejector {g_cr['T_rej']:+.0f} C of {CRYO_T_REJ_MAX_C:+.0f} -> {'OK' if g_cr['rej_ok'] else 'FAILED'}; "
          f"electronics limit {GIMBAL_T_MAX_C:+.0f} C -> {'OK' if g_cr['hot_excess'] == 0 else 'EXCEEDED by ' + format(g_cr['hot_excess'], '.0f') + ' K'}")
    print(f"  static at {pd.T_AMB_MAX:+.0f} C the turret is section 3's failure: cool-down needs forced air (R-ENV-3).")
    print()
    d_haze = dust_on_window(pd.T_ONSTATION_REQ)
    d_storm = dust_on_window(1.0, conc=DUST_CONC_STORM_KG_M3)
    print(f"  DUST on the {WINDOW_D * 1000:.0f} mm turret window (collection {d_haze['E']:.2f} for {DUST_D * 1e6:.0f} um quartz at {V_CRUISE_TAS:.1f} m/s, "
          f"window into the stream {WINDOW_LOOK_FRAC:.0%} of the time):")
    print(f"     haze {DUST_CONC_KG_M3 * 1e6:.1f} mg/m^3 for {pd.T_ONSTATION_REQ:.0f} h: {d_haze['mg_cm2']:.2f} mg/cm^2, monolayer obscuration {d_haze['coverage']:.0%} of the aperture")
    print(f"     a dust-storm hour at {DUST_CONC_STORM_KG_M3 * 1e6:.0f} mg/m^3: {d_storm['mg_cm2']:.2f} mg/cm^2, {d_storm['coverage']:.0%}")
    print(f"  the geometric monolayer is an upper bound (particles overlap, the MWIR band sees 20 um grains as opaque);")
    print(f"  R-ENV-9: the window is wiped between sorties and the sortie is not flown into a visible dust front;")
    print(f"  `isr` carries the transmission loss against its NIIRS budget.")


def corners_report():
    _hdr("8. THE CORNERS — on-station hours WITH the environmental loads, against "
         f"{pd.T_ONSTATION_REQ:.1f} h")
    print(f"  {'corner':58s}{'T C':>6s}{'env W':>7s}{'L1 h':>6s}{'env h':>7s}{'P45B h':>7s}  ")
    req = pd.T_ONSTATION_REQ

    def flag(r):
        if r["sensitivity"]:
            return "(sensitivity)"
        if "icing" in r["label"] and PD_REQ_CLEAR_AIR:
            return "in cloud: outside the clear-air requirement"
        return "MET" if r["met"] else "FAILED"
    for r in CORNER_ROWS:
        print(f"  {r['label'][:58]:58s}{r['T_C']:+6.0f}{r['extra']:7.1f}{r['t0']:6.2f}{r['t_env']:7.2f}{r['t_fb']:7.2f}  {flag(r)}"
              f"{'  ' + r['note'] if r['note'] else ''}")
    print(f"  the environmental load, by item, at the arctic corners and the icing case:")
    for r in CORNER_ROWS:
        if "arctic" in r["label"] or "icing" in r["label"]:
            print(f"    {r['label'][:44]:44s} " + "  ".join(f"{n.split(' (')[0][:22]} {w:+.1f}" for n, w in r["items"]))
    judged = [r for r in CORNER_ROWS_ENVELOPE if not ("icing" in r["label"] and PD_REQ_CLEAR_AIR)]
    fails = [r for r in judged if not r["met"]]
    print()
    print(f"  {len(fails)} of {len(judged)} clear-air corners are below {req:.1f} h with the environment charged"
          + (f" ({', '.join(r['label'] for r in fails)})" if fails else "") + "; "
          f"the shortest envelope case is '{WORST_CORNER['label']}' at {WORST_CORNER['t_env']:.2f} h.")
    print(f"  Layer 1's arctic figure {T_ARCTIC_NO_HEATER_H:.2f} h becomes {T_ARCTIC_WITH_HEATER_H:.2f} h WITH the heaters "
          f"({T_ARCTIC_WITH_HEATER_H - T_ARCTIC_NO_HEATER_H:+.2f} h); the arctic mountain corner")
    print(f"  {T_ARCTIC_MTN_WITH_HEATER_H:.2f} h; the icing sortie {T_ICING_H:.2f} h. The P45B column is R-PD-CELL's same-mass drop-in on the same basis.")
    print(f"  The hot corners carry almost no environmental load: the hot day is a density-altitude case (layer 1's) and a")
    print(f"  ground-handling case (sections 3 and 7), not a hotel-load case.")
    print()
    print(f"  THE ADOPTED COLD CORNER (layer 1, revision 3; A-25): {T_COLD_STATION_C:+.0f} C static at {pd.CRUISE_ALT:,.0f} m in flight "
          f"(pd.DT_COLD ISA{pd.DT_COLD:+.2f}),")
    print(f"  {T_SOAK_C:+.0f} C at the {pd.FIELD_ELEV_DESIGN:,.0f} m field on the ground (pd.DT_COLD_GROUND ISA{pd.DT_COLD_GROUND:+.2f}).")
    print(f"  heater powers on station at the corner (W, on the bus):")
    for nm, w in ARCTIC_ITEMS.items():
        print(f"    {nm:44s}{w:7.1f}")
    print(f"    {'TOTAL environmental hotel':44s}{ARCTIC_ENV_W:7.1f}   (mountain station {ARCTIC_MTN_ENV_W:.1f} W)")
    print(f"  on station WITH the heaters, against {req:.1f} h:")
    for lbl, t, sens in ((f"adopted corner, 500 m field ({T_COLD_STATION_C:+.0f} C at station)", T_ARCTIC_WITH_HEATER_H, False),
                         (f"mountain station, 1,500 m field ({T_COLD_STATION_MTN_C:+.0f} C)", T_ARCTIC_MTN_WITH_HEATER_H, False),
                         (f"SENSITIVITY rev-2 ISA{DT_COLD_REV2:+.0f}, 500 m field", T_ARCTIC_REV2_WITH_HEATER_H, True),
                         (f"SENSITIVITY rev-2 ISA{DT_COLD_REV2:+.0f}, 1,500 m field", T_ARCTIC_REV2_MTN_WITH_HEATER_H, True)):
        v = ("MET" if t >= req else "FAILED") if not sens else ("above" if t >= req else "below") + " (not a verdict)"
        print(f"    {lbl:52s}{t:6.2f} h  {t - req:+.2f} h  {v}")
    print(f"  VERDICT (R-PD-PACK-T): the arctic requirement is {'MET' if COLD_VERDICT_ADOPTED else 'FAILED'} at the adopted corner "
          f"({T_ARCTIC_WITH_HEATER_H - req:+.2f} h);")
    print(f"  the mountain station in the same air is {'MET' if COLD_VERDICT_MTN else 'FAILED'} "
          f"({T_ARCTIC_MTN_WITH_HEATER_H - req:+.2f} h)"
          + ("." if COLD_VERDICT_MTN else " — the operator withdraws the mountain arctic case or accepts it (layer 1's call)."))
    print(f"  GROUND POWER PREREQUISITE: {'YES' if GROUND_POWER_REQUIRED else 'no'} — pack warm-up {P_FILM_W:.0f} W for "
          f"{WARMUP['t'] / 60:.0f} min ({WARMUP['E_wh']:.0f} Wh) + turret pre-heat")
    print(f"  {P_TURRET_PREHEAT_W:.1f} W = {GROUND_POWER_W:.0f} W on the umbilical from the {T_SOAK_C:+.0f} C soak; the baseline cell "
          f"is rated to discharge at {pd.BASELINE_CELL['T_min_dis']:.0f} C, the turret to {GIMBAL_T_MIN_C:+.0f} C.")


def bay_report():
    _hdr("8a. THE AVIONICS BAY AT COLD — Jetson + Cube in a foam box with a film heater (rev 7)")
    print(f"  operator decision: budget heaters, no parts change. Component floors (CITED research/Fischer26E - Research R6 Component Specs.md): Jetson Orin Nano")
    print(f"  module {JETSON_T_MIN_C:+.0f} C (TTP surface), Cube Orange+ {CUBE_T_MIN_C:+.0f} C, Starlink Mini {pd.STARLINK_T_MIN:+.0f} C (the last is section 5's radome box).")
    print(f"  Pod air at the corner is below both floors: {BAY_FLIGHT_CASES[0][1] - T_REF_K:+.1f} C in flight at the adopted corner, "
          f"{BAY_FLIGHT_CASES[1][1] - T_REF_K:+.1f} C at the mountain station,")
    gs = pack_steady(_field_air(DT_GROUND_COLD)[1], 0.0, RHO_FIELD_COLD, INS_T_ADOPTED, 0.0, Q_int=0.0, static=True)
    print(f"  {gs['T_air'] - T_REF_K:+.1f} C quasi-static on the {T_SOAK_C:+.0f} C ground soak with the pack at +{T_SET_PACK_C:.0f} C and the avionics off "
          f"(pod UA_skin {gs['UA_skin']:.2f} W/K, env.pack_network).")
    print(f"  binding floor: {BAY_BINDING[0]} {BAY_BINDING[1]:+.0f} C; margin {BAY_MARGIN_K:.0f} K (ASSUMED) -> bay-air floor {T_BAY_MIN_C:+.0f} C; "
          f"ceiling {CUBE_T_MAX_C:+.0f} C (Cube) less the margin = {T_BAY_MAX_C:+.0f} C")
    print(f"  bay dissipation in flight: Jetson {P_JETSON_W:.0f} W + FC {P_FC_W:.0f} W = {BAY_P_W:.0f} W (env.P_JETSON_W + env.P_FC_W; the servo/BMS share stays outside)")
    print()
    print(f"  GEOMETRY. Parts (CITED dimensions): Jetson Super dev kit {JETSON_BOX_M[0] * 1000:.0f} x {JETSON_BOX_M[1] * 1000:.1f} x {JETSON_BOX_M[2] * 1000:.1f} mm incl. heatsink, "
          f"Cube on its carrier {CUBE_STACK_M[0] * 1000:.1f} x {CUBE_STACK_M[1] * 1000:.1f} x {CUBE_STACK_M[2] * 1000:.1f} mm;")
    print(f"  masses pd.JETSON_MASS {pd.JETSON_MASS:.3f} + pd.FC_MASS {pd.FC_MASS:.3f} = {BAY_M_PARTS:.3f} kg (CITED, layer 1; the r6 pass found the Cube set at 73 g, "
          f"so the FC row is conservative).")
    print(f"  inside {BAY_IN_L * 1000:.0f} x {BAY_IN_W * 1000:.0f} x {BAY_IN_H * 1000:.0f} mm ({BAY_CLEARANCE_M * 1000:.0f} mm clearance, ASSUMED), "
          f"{BAY_A_IN:.4f} m^2 of inside faces, {BAY_V_IN * 1e3:.2f} L; parts' faces {BAY_A_PARTS:.4f} m^2.")
    print(f"  lumped heat capacity {C_BAY_J_K:.0f} J/K (parts at {BAY_CP_PARTS:.0f} J/kg K ASSUMED, film, air); parts-to-air lag tau {BAY_TAU_PARTS_S / 60:.0f} min "
          f"(film {H_IN_NAT:.0f} + radiation, eps_eff {BAY_EPS_EFF:.2f}).")
    print()
    print(f"  THE FOAM SWEEP (conduction on the mean area, outside film h {H_IN_NAT:.0f} W/m^2 K; air = pod air + {BAY_P_W:.0f} W / UA):")
    print(f"  {'foam mm':>8s}{'UA W/K':>8s}{'air C adopt':>12s}{'air C mtn':>10s}{'heater W':>9s}{'ceiling':>8s}{'hot flt C':>10s}{'warm-up W':>10s}{'E Wh':>7s}{'foam kg':>8s}{'film kg':>8s}")
    for t in BAY_T_GRID:
        fa = bay_flight(BAY_FLIGHT_CASES[0][1], t)
        fm = bay_flight(BAY_FLIGHT_CASES[1][1], t)
        Pw = bay_warmup_power_for(BAY_WARMUP_TARGET_MIN * 60.0, t)
        Ew = bay_warmup(Pw, t)["E_wh"]
        hot = BAY_POD_AIR_HOT_FLIGHT_C + BAY_P_W / bay_ua(t)
        mark = "  <- ADOPTED" if abs(t - BAY_FOAM_T) < 1e-9 else ""
        print(f"  {t * 1000:8.0f}{bay_ua(t):8.3f}{fa['T_free'] - T_REF_K:12.1f}{fm['T_free'] - T_REF_K:10.1f}{max(fa['heater'], fm['heater']):9.1f}"
              f"{'OK' if fa['T_free'] - T_REF_K <= T_BAY_MAX_C else 'OVER':>8s}{hot:10.0f}{Pw:10.1f}{Ew:7.1f}{bay_foam_kg(t):8.3f}{M_BAY_FILM:8.3f}{mark}")
    print(f"  (a) needs UA <= {BAY_UA_MAX_FLIGHT:.3f} W/K ({BAY_P_W:.0f} W / ({T_BAY_MIN_C:+.0f} C less the colder pod air)); the ceiling needs UA >= {BAY_UA_MIN_CEIL:.3f} W/K.")
    need = "no foam at all" if BAY_T_FLOOR_NEED == 0.0 else f"{BAY_T_FLOOR_NEED * 1000:.0f} mm"
    print(f"  The bare box's own outside film already gives {bay_ua(0.0):.3f} W/K, so the floor asks for {need}: the cold flight is NOT foam-limited, it is")
    print(f"  CEILING-limited — a closed bay around {BAY_P_W:.0f} W runs warmer than its pod air by {BAY_P_W:.0f} W / UA, and every extra mm of foam adds heat to the")
    print(f"  bay and takes almost nothing off the ground warm-up (thermal mass sets that). ADOPTED: the thinnest buildable wall, {BAY_FOAM_T * 1000:.0f} mm ({BAY_FOAM_T_MIN * 1000:.0f} mm is the")
    print(f"  pack's sweep minimum, ASSUMED); outside {BAY_OUTER_M[0] * 1000:.0f} x {BAY_OUTER_M[1] * 1000:.0f} x {BAY_OUTER_M[2] * 1000:.0f} mm, "
          f"{'fits' if BAY_FITS_POD else 'DOES NOT FIT'} across the pack bay's {_VOL_BAY['W_in'] * 1000:.0f} x {_VOL_BAY['H_in'] * 1000:.0f} mm "
          f"(the avionics station's own section is `loft`'s).")
    print()
    print(f"  IN FLIGHT at the adopted foam, UA {BAY_UA:.3f} W/K, bay dissipation {BAY_P_W:.0f} W, heater off:")
    for (lbl, T), (_l, r) in zip(BAY_FLIGHT_CASES, BAY_FLIGHT):
        print(f"    {lbl[:56]:56s} pod air {T - T_REF_K:+6.1f} C  bay air {r['T_free'] - T_REF_K:+6.1f} C  "
              f"floor margin {r['T_free'] - T_REF_K - T_BAY_MIN_C:+6.1f} K  heater {r['heater']:.1f} W")
    print(f"  in-flight heater at the corner: {BAY_HEATER_FLIGHT_W:.1f} W -> "
          + ("zero: NOTHING is added to the hotel; the thermostat and film stay fitted for the fault below."
             if BAY_HEATER_FLIGHT_W == 0.0 else "non-zero: it enters the corner's environmental hotel (env_extras)."))
    print(f"  single fault (Jetson down, FC {BAY_FAULT_P_W:.0f} W alone) at the colder pod air: thermostat heater {BAY_FAULT_HEATER_W:.1f} W "
          f"(not a design case, not in the hotel).")
    print(f"  ceiling at the adopted corner: bay air {BAY_FLIGHT[0][1]['T_free'] - T_REF_K:+.1f} C against {T_BAY_MAX_C:+.0f} C -> "
          f"{'inside' if BAY_FLIGHT[0][1]['T_free'] - T_REF_K <= T_BAY_MAX_C else 'OVER'} by {T_BAY_MAX_C - (BAY_FLIGHT[0][1]['T_free'] - T_REF_K):.1f} K.")
    print()
    w = BAY_WARMUP
    print(f"  ON THE GROUND from the {T_SOAK_C:+.0f} C soak (umbilical, avionics unpowered, sink = the soak air, the cold bound):")
    print(f"    film {P_BAY_WARMUP_W:.1f} W for {w['t'] / 60:.0f} min brings the parts to {T_BAY_MIN_C:+.0f} C (air {w['T_air_end']:+.0f} C at the end): "
          f"{w['E_wh']:.1f} Wh from ground power, {w['E_out_wh']:.1f} Wh of it leaks")
    print(f"    {w['W_m2'] / 1e4:.4f} W/cm^2 = {w['W_m2'] / BAY_FILM_W_M2_MAX:.0%} of the film's {BAY_FILM_W_M2_MAX / 1e4:.1f} W/cm^2; parts' rate {w['rate']:.2f} K/min "
          f"against {BAY_RATE_MAX_K_MIN:.1f} K/min -> {'MET' if w['rate'] <= BAY_RATE_MAX_K_MIN else 'FAILED'}")
    print(f"    sensitivity, sink at the warmed pod air ({gs['T_air'] - T_REF_K:+.1f} C): {BAY_WARMUP_SINK_WARM['P']:.1f} W, {BAY_WARMUP_SINK_WARM['E_wh']:.1f} Wh")
    print(f"    on top of R-ENV-1's {GROUND_POWER_W:.0f} W the umbilical carries {GROUND_POWER_WITH_BAY_W:.0f} W; the bay warms in the pack's {WARMUP_TARGET_MIN:.0f} min, in parallel")
    print()
    print(f"  THE HOT SIDE (a CHECK; nothing here sizes a vent): the closed bay at the {pd.T_AMB_MAX:+.0f} C day's cruise sits in {BAY_POD_AIR_HOT_FLIGHT_C:+.0f} C pod air:")
    print(f"    bay air {BAY_AIR_HOT_FLIGHT_C:+.0f} C against the Cube's {CUBE_T_MAX_C:+.0f} C -> {'inside' if BAY_HOT_FLIGHT_OK else 'FAILS'} by {abs(T_BAY_MAX_C - BAY_AIR_HOT_FLIGHT_C):.0f} K "
          f"(the Jetson TTP limit {JETSON_TTP_MAX_C:+.0f} C is a surface limit, hotter still).")
    print(f"    a switched path (thermostatic louvre, fan or strap to the skin) must reach {BAY_UA_OPEN_REQ:.2f} W/K open, {BAY_UA_OPEN_REQ / BAY_UA:.1f}x the closed bay: R-ENV-12.")
    print(f"    static on the sunlit rail the pod air itself is {BAY_POD_AIR_HOT_STATIC_C:+.0f} C, above the Cube's {CUBE_T_MAX_C:+.0f} C before the bay (an existing")
    print(f"    ground-handling limit, R-ENV-8's shade rule; the avionics are not powered there).")
    print()
    print(f"  MASS: foam {BAY_M_FOAM:.3f} kg + film {M_BAY_FILM:.3f} kg = {M_BAY_TOTAL:.3f} kg (rows in ENV_MASS_ROWS, always fitted; controller already in HEATER_CTRL_MASS).")


def mass_report():
    _hdr("9. THE HEATER / ENVIRONMENT MASS — against layer 1's row")
    print(f"  {'item':60s}{'kg':>8s}  basis")
    for n_, m, b in ENV_MASS_ROWS:
        print(f"  {n_:60s}{m:+8.3f}  {b}")
    print(f"  {'TOTAL':60s}{M_ENV_TOTAL:+8.3f}")
    print(f"  always fitted {M_ENV_ALWAYS_FITTED:.3f} kg against layer 1's 'heaters (pitot, pack film, gimbal)' {pd.HEATER_MASS:.3f} kg: "
          f"{ENV_MASS_DELTA_L1:+.3f} kg")
    print(f"  the pack film ({M_HEATER_FILM_INSTALL:.3f} kg) and the foam are inside install's pack module row, so `mass` must not")
    print(f"  count them twice: the delta this file hands `mass` on the heater row is "
          f"{HEATER_ROW_DELTA_KG:+.3f} kg (probe, window, turret film, avionics bay, controller)")
    print(f"  and {FOAM_MASS_DELTA:+.3f} kg on install's foam row. The Starlink box ({M_STARLINK_BOX:.3f} kg) is a kit item, fitted per theatre.")


def env_requirements():
    """The R-ENV requirements as (id, text) — data other modules import."""
    m0 = COLD_MISSIONS[0][3]
    out = []
    for r in (
        f"R-ENV-1  GROUND POWER. Launch on the Si-anode baseline from a soak below {pd.BASELINE_CELL['T_min_dis']:.0f} C requires an umbilical: "
        f"{P_FILM_W:.0f} W for {WARMUP['t'] / 60:.0f} min ({WARMUP['E_wh']:.0f} Wh) from the {T_SOAK_C:+.0f} C ground soak (pd.DT_COLD_GROUND), "
        f"plus {P_TURRET_PREHEAT_W:.1f} W holding the unpowered turret at {GIMBAL_T_MIN_C:+.0f} C before power-on: {GROUND_POWER_W:.0f} W on the umbilical. "
        f"The pack shall not be discharged below +{T_SET_PACK_C:.0f} C.",
        f"R-ENV-2  COLD CHAMBER. Aircraft soaked 12 h at {T_SOAK_C:+.0f} C; warm-up to +{T_SET_PACK_C:.0f} C (coldest cell NTC) within "
        f"{WARMUP_TARGET_MIN * 1.2:.0f} min at <= {P_FILM_W * 1.1:.0f} W; then, with a fan giving h >= {m0['h_ext']:.0f} W/m^2 K on the pod at "
        f"{cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[1] - T_REF_K:+.0f} C, the film holds +{T_SET_PACK_C:.0f} +/- 2 C at <= {m0['P_station'] * 1.25:.0f} W mean "
        f"(the model's {m0['P_station']:.0f} W + 25%). Cell capacity at 0.2 C measured at +{T_SET_PACK_C:.0f} C: >= 90% of +25 C.",
        f"R-ENV-3  CRYOCOOLER GROUND COOL-DOWN at {pd.T_AMB_MAX:+.0f} C only with forced air or shade: rejector <= {CRYO_T_REJ_MAX_C:+.0f} C measured "
        f"through a {P_CRYO_COOLDOWN_W:.0f} W cool-down in a {pd.T_AMB_MAX:+.0f} C chamber; cool-down to {CRYO_T_COLD_K:.0f} K in <= {CRYO_COOLDOWN_P50_S / 60 * 1.3:.0f} min.",
        f"R-ENV-4  GIMBAL GREASE pour point <= {GREASE_POUR_POINT_REQ_C:+.0f} C; bearing torque at {GIMBAL_T_MIN_C:+.0f} C <= "
        f"{grease_case(GREASE_ADOPTED, GIMBAL_T_MIN_C)['torque_ratio']:.0f} x the +20 C value, measured; stabilisation holds spec at {pd.T_AMB_MIN:+.0f} C ambient "
        f"with the turret heater on.",
        f"R-ENV-5  SERVOS rated to {SERVO_T_MIN_MIL_C:+.0f} C: after a 12 h soak, no-load rate >= 80% and stall torque >= 90% of +20 C, on every axis.",
        f"R-ENV-6  STARLINK cold radome box {STARLINK_BOX_T * 1000:.0f} mm PE foam: dish >= {pd.STARLINK_T_MIN + SL_MARGIN_K:+.0f} C after 30 min at "
        f"{cruise_ambient(pd.FIELD_ELEV_MAX, pd.DT_COLD)[1] - T_REF_K:+.0f} C in a {V_CRUISE_TAS:.0f} m/s stream; RF loss <= 0.1 dB; box REMOVED above a {SL_BOX_T_AMB_MAX_C:+.0f} C cruise ambient.",
        f"R-ENV-7  ICING OPERATING LIMIT ({R_ENV_7['owner']} owns, {R_ENV_7['enforced_by']} enforces): {R_ENV_7['rule']}; "
        f"exit within {R_ENV_7['exit_within_min']:.0f} min; "
        f"speed floor {pd.CRUISE_VS_MARGIN:.1f} x Vs_iced ({R_ENV_7['v_floor_iced_tas']:.1f} m/s TAS at full penalty); the probe and the window heated. "
        f"ICING TUNNEL: a wing section at LWC {LWC_CM * 1000:.1f} g/m^3, MVD {MVD * 1e6:.0f} um, {T_ICING_C:+.0f} C, {ICING['V']:.0f} m/s for {ICE_EXPOSURE_MIN:.0f} min: "
        f"accretion <= {ICING['rows'][0]['mdot'] / B * ICE_EXPOSURE_MIN * 60 * 1000 * 1.3:.0f} g/m of span, C_Lmax loss <= {CLMAX_LOSS_BAND[1]:.0%}.",
        f"R-ENV-8  HOT SOAK: shaded before launch; BMS launch gate at pack <= {T_PACK_LAUNCH_GATE_C:+.0f} C; the pack ends a hot sortie "
        f"<= {pack_mission_hot()[1] + 5:.0f} C (model {pack_mission_hot()[1]:.0f} C + 5) on the coldest NTC, measured on the first hot-day flight.",
        f"R-ENV-9  DUST: window transmission measured before and after each Sahel sortie; the loss is `isr`'s NIIRS input.",
        f"R-ENV-10 PITOT heat {P_PITOT_ICING_W:.0f} W dry-probe capability, proven in the icing tunnel with the section of R-ENV-7.",
        f"R-ENV-11 AVIONICS BAY COLD (Jetson {JETSON_T_MIN_C:+.0f} C, Cube {CUBE_T_MIN_C:+.0f} C floors; RISK: the rev 7 bay is a model, the module datasheet DS-11105 is unread). "
        f"Foam box {BAY_FOAM_T * 1000:.0f} mm (UA {BAY_UA:.2f} W/K), film {M_BAY_FILM * 1000:.0f} g on the inside faces. COLD CHAMBER: both parts soaked 12 h at {T_SOAK_C:+.0f} C, "
        f"film on the umbilical {P_BAY_WARMUP_W * 1.1:.0f} W max: the Cube's case reaches {T_BAY_MIN_C:+.0f} C (bay NTC) within {BAY_WARMUP_TARGET_MIN * 1.2:.0f} min and the Jetson boots clean; "
        f"then, powered ({BAY_P_W:.0f} W), with the box in still air held at {BAY_POD_AIR_MIN_K - T_REF_K:+.0f} C (the colder pod air), "
        f"bay air >= {T_BAY_MIN_C:+.0f} C with the heater OFF and <= {T_BAY_MAX_C:+.0f} C for 2 h. A bay NTC thermostat holds the floor in the Jetson-down fault ({BAY_FAULT_HEATER_W:.0f} W).",
        f"R-ENV-12 AVIONICS BAY HOT (DOES NOT CLOSE in this file). The closed bay reaches {BAY_AIR_HOT_FLIGHT_C:+.0f} C air in the {pd.T_AMB_MAX:+.0f} C day's cruise against the Cube's "
        f"{CUBE_T_MAX_C:+.0f} C: a switched path of >= {BAY_UA_OPEN_REQ:.2f} W/K when the bay air passes {T_BAY_MAX_C - BAY_MARGIN_K:+.0f} C (louvre, fan or strap to the skin), "
        f"or the foam box becomes a cold-theatre kit like the Starlink box. Acceptance: bay air <= {T_BAY_MAX_C:+.0f} C in a {pd.T_AMB_MAX:+.0f} C chamber at cruise flow, powered.",
    ):
        out.append((r.split()[0], r))
    return out


def convergence_report():
    _hdr("10. RE-BASELINE 2 CONVERGENCE — this file's owned numbers on the new aircraft")
    req = pd.T_ONSTATION_REQ
    print(f"  aircraft {MTOW:.2f} kg, span {B:.2f} m, pod {pd.L_POD:.2f} m, {PACK['S']}S{PACK['P']}P; requirement {req:.1f} h")
    print(f"  {'figure':50s}{'env':>9s}{'pd':>9s}{'delta':>9s}  verdict")
    print(f"  {'heater row (probe, window, turret film, bay, ctrl), kg':50s}{HEATER_ROW_KG:9.3f}{pd.HEATER_MASS:9.3f}"
          f"{HEATER_ROW_DELTA_KG:+9.3f}  {'CONVERGED' if HEATER_ROW_CONVERGED else 'DIFFERS (finding)'} "
          f"(tol {HEATER_ROW_TOL_KG*1000:.0f} g)")
    fits = INS_T_ADOPTED <= pd.PACK_WALL_ALLOW
    print(f"  {'pack foam vs pd.PACK_WALL_ALLOW per side, mm':50s}{INS_T_ADOPTED*1000:9.1f}{pd.PACK_WALL_ALLOW*1000:9.1f}"
          f"{(INS_T_ADOPTED - pd.PACK_WALL_ALLOW)*1000:+9.1f}  {'inside the allowance' if fits else 'EXCEEDS the allowance'}")
    print(f"  on-station hours WITH the environment, against {req:.1f} h:")
    for lbl, t, kind in ((f"arctic, adopted corner, 500 m field", T_ARCTIC_WITH_HEATER_H, "req"),
                         (f"arctic, mountain station, 1,500 m field", T_ARCTIC_MTN_WITH_HEATER_H, "req"),
                         (f"iced ({T_ICING_C:+.0f} C in cloud, {ICE_EXPOSURE_MIN:.0f} min exposure)", T_ICING_H,
                          "cloud" if PD_REQ_CLEAR_AIR else "req"),
                         (f"SENSITIVITY rev-2 ISA{DT_COLD_REV2:+.0f}, 500 m field", T_ARCTIC_REV2_WITH_HEATER_H, "sens")):
        v = {"req": "MET" if t >= req else "FAILED", "cloud": "consequence (req. is clear air)",
             "sens": "sensitivity"}[kind]
        print(f"    {lbl:48s}{t:6.2f} h  {t - req:+.2f} h  {v}")
    print(f"  cold corner: layer 1's adopted definition (A-25 closed upstream); ground power {GROUND_POWER_W:.0f} W is a launch "
          f"prerequisite;\n  R-ENV-7 is exported as env.R_ENV_7 / env.OPERATING_LIMITS / env.R_ENV7_BAND_C for `ops`; "
          f"pd states the requirement in clear air: {PD_REQ_CLEAR_AIR} (A-24).")


ENV_REQUIREMENTS = env_requirements()
ENV_REQUIREMENT_IDS = [rid for rid, _t in ENV_REQUIREMENTS]


def requirements_report():
    _hdr("11. REQUIREMENTS THIS FILE ISSUES — the tests that replace the assumptions")
    for _rid, r in ENV_REQUIREMENTS:
        print(f"  {r}")
    _hdr("UPSTREAM FINDING")
    n = 1
    if not PD_REQ_CLEAR_AIR:
        print(f"  {n}. fischer26e_pd.py T_ONSTATION_REQ carries no 'in clear air' qualifier; the iced sortie is "
              f"{T_ICING_H:.2f} h (A-24).")
        n += 1
    if HAVE_INSTALL and not INS_T_INSTALL_FITS:
        n += 1
        print(f"  {n - 1}. fischer26e_install.py INS_T = {INS_T_INSTALL * 1000:.0f} mm does not fit the pack bay's width: block {BLOCK_W * 1000:.0f} mm + 2 x "
              f"{INS_T_INSTALL * 1000:.0f} in a {pd.volume_closure()['W_in'] * 1000:.0f} mm bay.")
        print(f"     The largest foam that fits is {INS_T_ADOPTED * 1000:.0f} mm; install's foam row ({M_FOAM_INSTALL:.3f} kg) becomes {M_FOAM_ADOPTED:.3f} kg "
              f"({FOAM_MASS_DELTA:+.3f}), and its UA_PACK {install.UA_PACK:.2f} W/K becomes {UA_INS_ADOPTED:.2f} W/K with the film resistance.")
    print(f"  {n}. fischer26e_pd.py HOTEL_ITEMS carries 'pitot heat idle' inside a {P_FC_W:.0f} W line; in icing the probe draws "
          f"{P_PITOT_ICING_W:.0f} W. The hotel is {HOTEL_W:.0f} W in clear air only.")
    print(f"  {n + 1}. fischer26e_pd.py sensitivity row 'hotel 160 W (cryocooler at -40 C)': the cooler draws {CRYO_AT_M40['delta']:+.0f} W at {pd.T_AMB_MIN:+.0f} C on this")
    print(f"     model; the +{160.0 - HOTEL_W:.0f} W the row explores is the right order for the arctic corner but the wrong item "
          f"(section 8 gives {ARCTIC_ENV_W:+.0f} W at the adopted corner, all of it heaters).")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    # air and convection limits
    ok(h_forced_plate(0.0, 1.0, 250.0, 1.0) == 0.0, "no forced convection at zero speed")
    ok(h_forced_plate(20.0, 1.0, 250.0, 1.0) > h_forced_plate(10.0, 1.0, 250.0, 1.0), "h grows with speed")
    ok(h_forced_cylinder(20.0, 0.006, 263.0, 1.0) > h_forced_cylinder(20.0, 0.05, 263.0, 1.0), "thin cylinder: higher h")
    ok(abs(h_rad(1.0, 300.0, 300.0) - 4 * SIGMA_SB * 300.0 ** 3) < 1e-9, "radiation linearisation at equal temperatures")
    ok(h_natural_cylinder(0.0, 0.245, 300.0, 1.2) < h_natural_cylinder(30.0, 0.245, 300.0, 1.2), "natural convection grows with dT")
    tat, M, rise = TAT_CRUISE
    ok(tat > pd.T_CR and rise < 1.0, "TAT above SAT by under 1 K at this Mach")
    ok(abs(pd.isa(pd.CRUISE_ALT_MAX, DT_M40_MTN)[1] - (pd.T_AMB_MIN + T_REF_K)) < 1e-9, "dt_for_ambient inverts isa()")
    ok(abs(dt_for_ambient(pd.CRUISE_ALT, pd.T_AMB_MIN) - pd.DT_COLD) < 1e-9, "layer 1's DT_COLD is this file's -40 C at station")
    # the adopted corner (A-25): -40 C static at station in flight, -40 C at the field on the ground
    ok(abs(cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)[1] - (pd.T_AMB_MIN + T_REF_K)) < 1e-6,
       "the in-flight corner is -40 C static at the station altitude (pd.DT_COLD)")
    ok(abs(T_SOAK_C - pd.T_AMB_MIN) < 1e-6 and abs(DT_GROUND_COLD - pd.DT_COLD_GROUND) < 1e-12,
       "the ground soak is -40 C at the design field (pd.DT_COLD_GROUND)")
    ok(all(dT == pd.DT_COLD for _l, _h, dT in COLD_CASES_FLIGHT), "every in-flight cold case is on pd.DT_COLD")
    ok(T_COLD_FIELD_C > T_SOAK_C, "the field under the flight corner is warmer than the ground-soak case")
    # the pack network
    rho, T, mu = cruise_ambient(pd.FIELD_ELEV_DESIGN, pd.DT_COLD)
    V = pd.cruise_point(MTOW, rho, mu)[0]
    st_cold = pack_steady(T, V, rho, INS_T_ADOPTED, 0.0)
    st_warm = pack_steady(T_SET_PACK_C + T_REF_K, V, rho, INS_T_ADOPTED, 0.0)
    st_hot = pack_steady(T_SET_PACK_C + 20.0 + T_REF_K, V, rho, INS_T_ADOPTED, 0.0)
    ok(st_warm["heater"] == 0.0 and st_hot["heater"] == 0.0, "heater energy is zero at +5 C ambient and above")
    ok(st_cold["heater"] > 0.0, "heater on at the cold corner")
    prev = -1.0
    for T_C in (0.0, -10.0, -20.0, -40.0, -64.0):
        h = pack_steady(T_C + T_REF_K, V, rho, INS_T_ADOPTED, 0.0)["heater"]
        ok(h >= prev, f"heater power monotone with cold ({T_C} C)")
        prev = h
    ok(pack_steady(T, V, rho, INS_T_ADOPTED, 50.0)["heater"] < st_cold["heater"], "self-heating reduces the heater")
    ok(pack_steady(T, V, rho, 2 * INS_T_ADOPTED, 0.0)["heater"] < st_cold["heater"], "more foam, less heater")
    ok(ua_insulation(INS_T_ADOPTED, K_AEROGEL) < ua_insulation(INS_T_ADOPTED), "aerogel conducts less")
    # energy conservation of the lumped transient: C dT = E_in - E_out
    T0 = T_SOAK_C + T_REF_K
    T1, t1, E_in, E_out, _ = pack_transient(T0, T0, 0.0, rho, INS_T_ADOPTED, P_FILM_W, 0.0, 600.0, static=True, Q_int=0.0)
    ok(abs(C_PACK_J_K * (T1 - T0) - (E_in - E_out)) < 1e-6 * max(E_in, 1.0), "the lumped model conserves energy")
    ok(abs(WARMUP["t"] - WARMUP_TARGET_MIN * 60.0) <= 10.0, "the film power hits the warm-up window to within a step")
    ok(abs(WARMUP["T_end"] - T_SET_PACK_C) < 0.5, "warm-up ends at the set point")
    ok(pack_transient(T0, T0, 0.0, rho, INS_T_ADOPTED, 0.0, 0.0, 600.0, static=True, Q_int=0.0)[0] == T0,
       "no heater, no self-heat, same temperature: the pack stays put")
    ok(HOLD_DROP_K > 0.0 and HOLD_DROP_K < 5.0, "unpowered hold loses a little, not a lot")
    ok(INS_TRADE_BEST["fits"] and all(not r["fits"] for r in INS_TRADE_ROWS if r["t"] > INS_T_ADOPTED),
       "the adopted foam is the thickest that fits")
    Es = [r["E"] for r in INS_TRADE_ROWS]
    ok(all(Es[i] > Es[i + 1] for i in range(len(Es) - 1)), "mission heater energy falls monotonically with foam")
    for lbl, hf, dT, m in COLD_MISSIONS:
        ok(m["E_total"] >= 0 and m["t_station"] > 0, f"cold mission energy and endurance physical: {lbl}")
        ok(m["t_station"] <= pd.endurance_at(hf, dT)[0] + 1e-9, f"heater cannot lengthen the station: {lbl}")
    ok(mission_heater_wh(pd.FIELD_ELEV_DESIGN, 0.0, INS_T_ADOPTED)["E_total"] <
       COLD_MISSIONS[0][3]["E_total"] < COLD_MISSIONS[2][3]["E_total"], "mission heater energy grows with cold")
    ok(warmup_power_for(WARMUP_TARGET_MIN * 60.0, dT=pd.DT_COLD) < P_FILM_W,
       "the ground soak (DT_COLD_GROUND) needs more warm-up film than the warmer flight-day field")
    ok(P_TURRET_PREHEAT_W > 0.0 and turret_preheat_w(dT=0.0) == 0.0, "turret pre-heat only below its rating")
    ok(abs(turret_balance(_field_air(DT_GROUND_COLD)[1], 0.0, RHO_FIELD_COLD, P_TURRET_PREHEAT_W, static=True)[0]
           - (GIMBAL_T_MIN_C + T_REF_K)) < 0.01, "the pre-heat holds the turret at its rating")
    ok(endurance_fallback(pd.FIELD_ELEV_DESIGN, 0.0, HOTEL_W) < pd.T_ONSTATION_FALLBACK + 1e-9 and
       abs(endurance_fallback(pd.FIELD_ELEV_DESIGN, 0.0, HOTEL_W) - pd.T_ONSTATION_FALLBACK) < 0.02,
       "the fallback endurance reproduces layer 1's figure at ISA with no env load")
    # cryocooler
    ok(abs(CRYO_AT_REF["P_in"] - P_CRYO_STEADY_W) < 1e-9, "cooler calibrated to layer 1's steady 25 W")
    ok(CRYO_AT_M40["P_in"] < CRYO_AT_REF["P_in"] < CRYO_AT_P50["P_in"], "cooler input rises with ambient")
    ok(CRYO_COOLDOWN_M40_S < CRYO_COOLDOWN_REF_S < CRYO_COOLDOWN_P50_S, "cool-down lengthens with ambient")
    ok(abs(CRYO_COOLDOWN_REF_S - CRYO_COOLDOWN_REF_MIN * 60) <= 2.0, "cool-down calibrated at reference")
    ok(all(math.isfinite(x) for x in (CRYO_COOLDOWN_M40_S, CRYO_COOLDOWN_P50_S)), "cool-down converges at both corners")
    g_m40 = gimbal_case(pd.T_AMB_MIN, pd.CRUISE_ALT, pd.DT_COLD)
    _Tr2 = cruise_ambient(pd.FIELD_ELEV_DESIGN, DT_COLD_REV2)[1] - T_REF_K
    g_m64 = gimbal_case(_Tr2, pd.CRUISE_ALT, DT_COLD_REV2)
    ok(g_m40["T_int"] > pd.T_AMB_MIN and g_m64["heater"] >= g_m40["heater"], "turret warmer than ambient; colder corner needs more heater")
    ok(not gimbal_case(pd.T_AMB_MAX, 0.0, DT_HOT_DESIGN, static=True, cooldown=True)["rej_ok"],
       "the static +50 C cool-down exceeds the rejection limit (a published failure)")
    # grease
    for name in GREASES:
        nu40, nu100 = GREASES[name]
        ok(abs(viscosity_cst(nu40, nu100, 40.0) - nu40) < 1e-6 and abs(viscosity_cst(nu40, nu100, 100.0) - nu100) < 1e-6,
           "Walther reproduces its two points")
        ok(grease_case(name, -40.0)["torque_ratio"] >= grease_case(name, 0.0)["torque_ratio"] >= 1.0, "torque grows with cold")
    ok(grease_case(GREASE_ADOPTED, pd.T_AMB_MIN)["torque_ratio"] < grease_case(list(GREASES)[0], pd.T_AMB_MIN)["torque_ratio"],
       "the low-temperature grease is the better one")
    # Starlink
    T_sl = starlink_temperature(T, V, rho, 0.0)[0]
    ok(T_sl < pd.STARLINK_T_MIN + T_REF_K, "bare terminal fails at the adopted corner (the R-PD-SL-T finding)")
    for lbl_, hf_, dT_ in COLD_CASES_FLIGHT:
        rho_, T_, mu_ = cruise_ambient(hf_, dT_)
        V_ = pd.cruise_point(MTOW, rho_, mu_)[0]
        ok(starlink_temperature(T_, V_, rho_, STARLINK_BOX_T)[0] >= pd.STARLINK_T_MIN + SL_MARGIN_K + T_REF_K - 1e-9,
           f"the box holds the margin: {lbl_}")
    ok(-40.0 < SL_BOX_T_AMB_MAX_C < SL_T_MAX_C, "the boxed dish's ambient limit is computed and below its rating")
    ok(starlink_temperature(T, V, rho, 2 * STARLINK_BOX_T)[0] > starlink_temperature(T, V, rho, STARLINK_BOX_T)[0], "thicker box, warmer dish")
    ok(STARLINK_BOX_T_M40 <= STARLINK_BOX_T, "the design station needs no thicker box than the mountain station")
    ok(rf_loss_db(STARLINK_BOX_T) < 0.1, "radome RF loss negligible")
    # icing
    E1 = collection_efficiency(0.006, 20.0, 1.0, 263.0)[0]
    E2 = collection_efficiency(0.05, 20.0, 1.0, 263.0)[0]
    ok(0.0 <= E2 < E1 <= 1.0, "collection efficiency in [0,1] and higher on the thinner body")
    ok(collection_efficiency(1.0, 1.0, 1.0, 263.0, d=1e-6)[0] == 0.0, "vanishing droplets are not collected")
    ok(icing_rates(lwc=0.0)["m_total"] == 0.0, "no water, no ice")
    ok(ICING_IM["m_total"] > ICING["m_total"], "intermittent maximum accretes faster")
    m5 = ICING["m_total"] * 5 * 60
    ok(m5 < M_ICE_EXPOSURE and abs(M_ICE_EXPOSURE / m5 - ICE_EXPOSURE_MIN / 5.0) < 1e-9, "ice mass grows linearly with exposure")
    ok(ICING["thick_rate"] * 0.0 == 0.0 and T_ICE_EXPOSURE > 0, "ice thickness zero at zero exposure, positive after")
    ic = iced_cruise(PENALTY_FRAC_EXPOSURE)
    ok(ic["Vs_iced"] > ic["Vs_clean"] and ic["clmax_iced"] < pd.CLMAX_3D, "ice raises the stall speed")
    ok(ic["margin_at_clean_V"] < pd.CRUISE_VS_MARGIN, "the clean cruise loses its stall margin (the finding)")
    ok(ic["P"] > ic["P_clean"], "iced cruise costs more power")
    ic0 = iced_cruise(0.0, m_ice=0.0)
    ok(abs(ic0["V"] - ic0["V_clean"]) < 0.06 and abs(ic0["P"] - ic0["P_clean"]) / ic0["P_clean"] < 1e-3,
       "zero penalty reduces to layer 1's cruise point")
    t_i, t_c, _ = endurance_iced(PENALTY_FRAC_EXPOSURE)
    ok(t_i < t_c, "icing shortens the station")
    ok(anti_ice_power(evaporative=True)["P"] > anti_ice_power()["P"] > 0.5 * pd.P_CRUISE_W,
       "anti-ice power exceeds half the cruise power (the reason there is none)")
    ok(PITOT["P_dry"] > PITOT["P_running_wet"] > 0 and pitot_power(lwc=0.0)["q_wet"] == 0.0, "pitot power ordering; dry cloud costs nothing to melt")
    # hot day
    rho_sl = pd.isa(0.0, DT_HOT_DESIGN)[0]
    ok(skin_solar(pd.T_AMB_MAX, 0.0, rho_sl, static=True)[0] > pd.T_AMB_MAX, "sun warms the static skin")
    ok(skin_solar(pd.T_AMB_MAX, 0.0, rho_sl, ALPHA_BAND[1], True)[0] > skin_solar(pd.T_AMB_MAX, 0.0, rho_sl, ALPHA_BAND[0], True)[0],
       "dark skin hotter")
    ok(skin_solar(pd.T_AMB_MAX, 0.0, rho_sl, 0.0, True)[0] - pd.T_AMB_MAX < 1e-6, "no absorptivity, no solar rise")
    sk = pack_soak_hot(60.0 + 20.0)
    ok(sk["t_gate_h"] < sk["t_limit_h"], "the launch gate comes before the cell limit")
    ok(pack_soak_hot(SOAK_START_C)["t_limit_h"] == float("inf"), "a pod at the start temperature never heats the pack")
    tc_, tmax_, tend_, _ = pack_mission_hot()
    ok(tmax_ >= tc_ and tmax_ >= tend_, "peak is the peak")
    d1, d4 = dust_on_window(1.0), dust_on_window(4.0)
    ok(0 < d1["coverage"] < d4["coverage"] <= 1.0, "dust accumulates and saturates")
    # corners
    for r in CORNER_ROWS:
        ok(r["t_env"] <= r["t0"] + 1e-9, f"every corner's endurance is at or below layer 1's no-heater figure: {r['label']}")
        ok(r["t_env"] > 0 and r["t_fb"] < r["t_env"], f"fallback pack shorter than baseline: {r['label']}")
    ok(T_ARCTIC_WITH_HEATER_H < T_ARCTIC_NO_HEATER_H, "the heater costs endurance at the arctic corner")
    ok(abs(CORNER_ROWS[0]["t0"] - pd.T_ONSTATION_AVAIL) < 1e-6, "the ISA design corner is layer 1's on-station figure")
    ok(M_ENV_ALWAYS_FITTED > 0 and M_STARLINK_BOX > 0, "positive masses")
    ok(abs(HEATER_ROW_KG + M_HEATER_FILM_INSTALL + FOAM_MASS_DELTA - M_ENV_ALWAYS_FITTED) < 1e-12,
       "the heater row plus what install's module holds is the always-fitted total")
    ok(HEATER_ROW_CONVERGED == (abs(HEATER_ROW_KG - pd.HEATER_MASS) <= HEATER_ROW_TOL_KG), "heater convergence is computed")
    ok(COLD_VERDICT_ADOPTED == (T_ARCTIC_WITH_HEATER_H >= pd.T_ONSTATION_REQ)
       and COLD_VERDICT_MTN == (T_ARCTIC_MTN_WITH_HEATER_H >= pd.T_ONSTATION_REQ), "the cold verdicts are computed")
    ok(T_ARCTIC_REV2_WITH_HEATER_H <= T_ARCTIC_WITH_HEATER_H + 1e-9, "the colder rev-2 sensitivity holds no longer")
    ok(WORST_CORNER in CORNER_ROWS_ENVELOPE, "the worst corner is taken over the envelope, not the sensitivity")
    ok(abs(ARCTIC_ENV_W - sum(ARCTIC_ITEMS.values())) < 1e-9, "the arctic hotel is its items")
    ok(abs(GROUND_POWER_W - P_FILM_W - P_TURRET_PREHEAT_W) < 1e-12 and GROUND_POWER_REQUIRED,
       "ground power is the pack film and the turret pre-heat, and is required from a -40 C soak")
    ok(R_ENV7_BAND_C == (R_ENV_7["t_hi_c"], R_ENV_7["t_lo_c"]) and "requirement_qualified" in R_ENV_7,
       "R-ENV-7 band exported as a symbol; the qualifier state carried")
    ok(ICING_FAILS_REQUIREMENT == ((not PD_REQ_CLEAR_AIR) and T_ICED_STATION_H < pd.T_ONSTATION_REQ),
       "the icing verdict follows layer 1's qualifier")
    ok(icing_limit_applies(T_ICING_C, True) and not icing_limit_applies(T_ICING_C, False)
       and not icing_limit_applies(VISIBLE_MOISTURE_T_HI_C + 1.0, True)
       and not icing_limit_applies(VISIBLE_MOISTURE_T_LO_C - 1.0, True), "R-ENV-7 band logic")
    ok(R_ENV_7 in OPERATING_LIMITS and all(k in R_ENV_7 for k in ("id", "owner", "rule", "t_hi_c", "t_lo_c")),
       "R-ENV-7 exported as data")
    ok(R_ENV_7["meets_req_iced"] == (T_ICED_STATION_H >= pd.T_ONSTATION_REQ), "iced verdict computed")
    ok(len(ENV_REQUIREMENT_IDS) == len(set(ENV_REQUIREMENT_IDS)) and "R-ENV-7" in ENV_REQUIREMENT_IDS,
       "requirement IDs unique, R-ENV-7 present")
    ok(abs(P_PACK_FILM_STATION_W - COLD_MISSIONS[0][3]["P_station"]) < 1e-12, "film export is the corner's station film")
    # the avionics bay (rev 7)
    ok(abs(ua_insulation(INS_T_ADOPTED, A_in=A_PACK_SURF, A_out=A_PACK_SURF) - ua_insulation(INS_T_ADOPTED)) < 1e-12,
       "the area-explicit UA reduces to the pack's on equal areas")
    ok(abs(bay_ua(0.0) - H_IN_NAT * BAY_A_IN) < 1e-12, "a bare box is the outside film alone")
    uas = [bay_ua(t) for t in BAY_T_GRID]
    ok(all(uas[i] > uas[i + 1] for i in range(len(uas) - 1)), "bay UA falls monotonically with foam")
    ok(abs(bay_foam_kg(0.0)) < 1e-15 and bay_foam_kg(0.010) > bay_foam_kg(0.005) > 0.0, "foam mass grows with the wall")
    ok(BAY_BINDING[0] == "Cube Orange+" and T_BAY_MIN_C == CUBE_T_MIN_C + BAY_MARGIN_K, "the Cube's floor binds the bay")
    ok(abs(BAY_P_W - (P_JETSON_W + P_FC_W)) < 1e-12 and abs(BAY_M_PARTS - (pd.JETSON_MASS + pd.FC_MASS)) < 1e-12,
       "bay power and mass are pd's rows, imported")
    ok(bay_flight(BAY_POD_AIR_MIN_K, P=0.0)["T_free"] == BAY_POD_AIR_MIN_K, "a dead bay sits at the pod air")
    for _l, r in BAY_FLIGHT:
        ok(r["T_air"] >= T_BAY_MIN_C + T_REF_K - 1e-9, "in flight the bay air holds the floor (with the heater if needed)")
    ok(BAY_HEATER_FLIGHT_W == 0.0, "the in-flight bay heater is zero, so nothing reaches the hotel (a non-zero value needs a route to pd/sys)")
    ok(BAY_UA <= BAY_UA_MAX_FLIGHT + 1e-12 and BAY_UA >= BAY_UA_MIN_CEIL, "the adopted UA sits between the floor and the ceiling limits")
    ok(bay_flight(BAY_POD_AIR_MIN_K, P=BAY_FAULT_P_W)["heater"] == BAY_FAULT_HEATER_W and BAY_FAULT_HEATER_W >= BAY_HEATER_FLIGHT_W,
       "the fault case needs at least the nominal heater")
    ok(abs(BAY_WARMUP["t"] - BAY_WARMUP_TARGET_MIN * 60.0) <= 2.0 + 1e-9, "the bay film power hits its warm-up window to within a step")
    ok(abs(BAY_WARMUP["T_parts_end"] - T_BAY_MIN_C) < 0.05, "the parts end at the bay floor")
    _t0 = _field_air(DT_GROUND_COLD)[1]
    _w = bay_warmup(P_BAY_WARMUP_W, T_stop_C=T_BAY_MIN_C + 1e3, t_end=600.0)       # never stops: 600 s of heating
    _Tp_end = _w["T_parts_end"] + T_REF_K
    ok(abs(C_BAY_J_K * (_Tp_end - _t0) - (_w["E_wh"] - _w["E_out_wh"]) * 3600.0) < 1e-6 * _w["E_wh"] * 3600.0,
       "the bay warm-up conserves energy: C dT = E_in - E_out")
    ok(bay_warmup(0.0, t_end=600.0)["T_parts_end"] + T_REF_K == _t0, "no heater, no dissipation: the parts stay at the soak")
    ok(P_BAY_WARMUP_W > bay_warmup_power_for(2 * BAY_WARMUP_TARGET_MIN * 60.0), "a shorter window needs more film power")
    ok(bay_warmup_power_for(BAY_WARMUP_TARGET_MIN * 60.0, 0.030) < bay_warmup_power_for(BAY_WARMUP_TARGET_MIN * 60.0, 0.0),
       "more foam, a little less warm-up power")
    ok(BAY_WARMUP["rate"] <= BAY_RATE_MAX_K_MIN and BAY_WARMUP["W_m2"] <= BAY_FILM_W_M2_MAX, "warm-up inside the rate ceiling and the film rating")
    ok(BAY_WARMUP_SINK_WARM["P"] < P_BAY_WARMUP_W, "the soak-air sink is the cold bound")
    ok(abs(GROUND_POWER_WITH_BAY_W - GROUND_POWER_W - P_BAY_WARMUP_W) < 1e-12, "umbilical power with the bay is R-ENV-1's plus the bay film")
    ok(BAY_FITS_POD, "the bay fits across the pack bay's width and height")
    ok(any(n.startswith("avionics bay foam box") and abs(m - BAY_M_FOAM) < 1e-15 for n, m, _b in ENV_MASS_ROWS)
       and any(n.startswith("avionics bay film heater") and abs(m - M_BAY_FILM) < 1e-15 for n, m, _b in ENV_MASS_ROWS),
       "the bay's two mass rows are in ENV_MASS_ROWS")
    ok(not any(n.startswith(("turret", "pack", "Starlink")) for n, _m, _b in ENV_MASS_ROWS if n.startswith("avionics bay")),
       "the bay rows carry none of the prefixes ro, mfg and mass key on")
    ok(not BAY_HOT_FLIGHT_OK and BAY_UA_OPEN_REQ > BAY_UA, "the closed bay's hot-corner failure is published (R-ENV-12)")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("H_IN_NAT 5 W/m^2 K internal films, EPS_SKIN 0.90, sky 20 K below ambient, 0.80 pi D L pod wetted area",
     "the lumped network's films; Incropera ch. 9 bands; the pod's wetted area is layer 1's own construction."),
    ("R_COLD_FACTOR 1.8 (cell resistance at +5 C), CP_CELL 1000 J/kg K, cell-block k ~1 W/m K (Biot)",
     "no cold data on the Si-anode cell exists; R-PD-CELL / R-ENV-2 measure it."),
    ("K_FOAM 0.035 / RHO_FOAM 35 (install's), K_AEROGEL 0.018 / 150 kg/m^3, film 0.30 kg/m^2, film limit 0.5 W/cm^2",
     "class figures for closed-cell foam, silica-aerogel blanket and polyimide film heaters."),
    ("WARMUP_TARGET 30 min, RATE_MAX 2 K/min, HOLD_UNPOWERED 5 min, T_SET +5 C",
     "operating decisions and layer 1's R-PD-PACK-T floor; each is written as a decision."),
    ("Cryocooler: 80 K cold end, eta 0.10 Carnot, rejector +15 K, 60% parasitic, 6 min cool-down at +20 C, lift cap 4x, -40/+71 C",
     "a rotary-Stirling class calibrated to layer 1's 25 W; the cooler is quote-only."),
    ("Turret electronics -32/+49 C, eps 0.85; gimbal friction 30% of 10 W at 10 rpm; greases on two-point Walther fits",
     "class figures; the gimbal is quote-only (R-PD-GIMBAL-G)."),
    ("Starlink Mini -30/+50 C (spec), adiabatic underside, PE foam tan d 2e-4 / eps_r 1.05, skin 0.25 kg/m^2",
     "the terminal's spec and radome class figures."),
    ("Pitot 6 x 60 mm, surface +20 C, 1 W idle; recovery factor 0.98",
     "a small-UAV heated-probe class."),
    ("Icing: App. C continuous max 0.5 g/m^3 / 20 um at -10 C (CITED), rime 700 kg/m^3, LE r/c 0.015, cloud fraction 0.30, "
     "exposure 20 min, full penalty at 1% chord, C_Lmax -10..-30% / CD0 +20..+100% (review band)",
     "the envelope is cited; the SD7062 nose radius, the climatology, the exposure and the penalty band are stated."),
    ("Anti-ice wrap 16% chord at +5 C running wet", "the sizing rule for a system the aircraft cannot carry."),
    ("Hot day: 1000 W/m^2, alpha 0.35 (band 0.2-0.9), soak start +25 C, launch gate +45 C, T_CELL_MAX 60 C (install's)",
     "a Sahel noon and the cell's allowable; the gate is this file's decision."),
    ("Dust: 0.2 mg/m^3 haze / 1 mg/m^3 storm, 20 um quartz, 80 mm window, 30% into the stream, monolayer obscuration",
     "harmattan class figures; the obscuration is a geometric upper bound."),
    ("Mass rows: heated probe 40 g vs 15 g bare, window heater 20 g, turret film 30 g, controller 60 g",
     "class figures for the always-fitted items."),
    ("Avionics bay (rev 7): margin 5 K, 10 mm clearance, foam wall at the pack's 5 mm sweep minimum, parts cp 900 J/kg K, parts eps 0.80, "
     "warm-up in the pack's 30 min at the pack's 2 K/min ceiling, soak air as the sink, outside film = H_IN_NAT, parts at pd's 0.25 + 0.20 kg",
     "the sizing inputs; floors, ceiling and part dimensions are CITED to research/Fischer26E - Research R6 Component Specs.md (the module datasheet was not read)."),
    ("R-ENV-7 band 0 to -20 C static in visible moisture; heater-row convergence band 10 g",
     "the operating limit is a decision on the App. C envelope, not a climatology; the band is a resolution choice."),
]


def main():
    cold_report()
    cryo_report()
    starlink_report()
    icing_report()
    hot_report()
    corners_report()
    bay_report()
    mass_report()
    convergence_report()
    requirements_report()
    selfcheck()
    print()
    print("=" * 78)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 78)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    print("=" * 78)
    print("NOT IN THIS MODULE")
    print("=" * 78)
    for x in ("a conjugate-heat-transfer solution of the pod (this is a two-node network)",
              "an ice-accretion code: the shapes, the horn/glaze regime, the propeller",
              "the cell's electrochemistry at +5 C: capacity, resistance, plating risk on charge (R-PD-CELL)",
              "the ESC's own thermal case (install's), the motor's (install's), the harness (sys's)",
              "the ops procedures the requirements imply: the umbilical, the shade, the blower, the cloud rule"):
        print(f"  - {x}")


if __name__ == "__main__":
    main()
