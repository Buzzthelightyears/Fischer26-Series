#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — THE ENVIRONMENT, LAYER 3 (`env`): the cold corner at 1,000 m AGL, the 22P
pack's heater, the SDR tray in the sun, icing at the lower station
=======================================================================================

Layer 3 of the Fischer 26E-LE package. The thermal and atmospheric-environment layer of the
derivative: the 26E's `fischer26e_env.py` (revision 3, frozen) is IMPORTED and CALLED at the
26E-LE's mass, station, pack and payload fit; what its functions cannot take as arguments is
rebuilt from the parent's own helpers and recorded as a PARENT-API FINDING. Nothing of the
parent's is edited and no parent number is retyped.

WHAT THIS IS
------------
Four environmental cases on the 26E-LE's own thermal network:
  1. THE COLD CORNER. The 26E-LE's cold corner is the 26E's rule (-40 C static air at the
     station altitude) evaluated at its own, lower station: a different ISA offset, and a
     mountain station that is colder than the corner. The pack is no longer one lump: the 12S18P
     main module (the 26E's, unchanged) sits in the pod, the four forward strings sit in the nose
     bay behind the round nose shell, with the SDR core, as a second and smaller lump with its own
     surface, capacity, insulation and shell. Heater power on station, pre-launch warm-up from the
     ground soak, in-flight heater energy by phase, the split main/forward, and the on-station
     time WITH the heaters by calling `fischer26ele_pd.mission(hotel=...)`, against layer 1's
     upper-bound cold row. The cluster's cold case: the mast-gimbal pods and the DOM as bodies in
     the stream, the lowest temperature the cluster sees, the heater it needs against F.7A's
     rating, and the SDR tray's cold floor. No cryocooler, no Starlink box, no turret heater: those
     sections are gone and printed as zeros in the delta.
  2. THE HOT DAY. The nose bay air in the sun with the SDR core and converters dissipating, the
     tray's sink ambient handed to `install`/`pay`, the pod air from the parent's own function
     with the new internal load, and the two pack lumps through the hot sortie.
  3. ICING AT THE LOWER STATION. The parent's collection and accretion correlations on the
     26E-LE's collectors (the wing and tail, the booms, the six masts, the two mast-gimbal pods,
     the DOM, the nose), the ice a pylon carries as a load and an inertia delta for `sd`, the
     iced cruise on the 26E-LE's polar, the pitot at the new TAS, and R-ENV-7 restated at this
     station.
  4. THE CORNERS. On-station hours at every corner of the envelope WITH the environmental loads,
     against layer 1's clear-air figure at the same corner.

WHAT THIS IS NOT
----------------
Not a CFD conjugate-heat-transfer solution, not an ice-accretion code, not a cell
electrochemistry model, and not the SDR tray's heat-sink design (`install` owns the sink; this file
hands it the ambient). The RF payload is integrated as a physical subsystem only (D7): its
electrical power is used as heat and nothing it radiates is computed or cited here. Where only a
test answers, the file states a REQUIREMENT R-ENV-LE-n with an acceptance number. Nothing here has
been soaked, iced or flown.

METHOD AND SOURCES
------------------
The parent's correlations throughout: convection (Incropera and DeWitt ch. 7 and 9: flat plate,
Churchill-Bernstein cylinder, Whitaker sphere, Morgan and Churchill-Chu natural convection),
radiation linearised about the surface temperature, the pod and pack as a lumped network, droplet
collection by Finstad, Lozowski and Gates (ISO 12494 Annex), the FAR 25 Appendix C continuous
maximum envelope and the Bragg, Broeren and Blumenthal iced-airfoil penalty band. The 26E-LE's
state is read from `fischer26ele_pd` and `fischer26ele_sd`. Every wrapper in this file is checked
against the parent at the 26E's own inputs (selfcheck). Anything assumed rather than derived or
cited is marked ASSUMED in the output and listed at the end.
"""
import math

import fischer26e_pd as pd26e         # layer 0: the frozen frame
import fischer26e_env as env26e       # layer 0: the parent of this module, frozen
import fischer26ele_pd as pd          # layer 1 of THIS package
import fischer26ele_sd as sd          # layer 2 of THIS package

PARENT_API_FINDINGS = []              # (where, what it binds, what was done)


def _finding(where, binds, did):
    PARENT_API_FINDINGS.append((where, binds, did))


# ──────────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
T_REF_K = env26e.T_REF_K
isa = pd26e.isa
W = pd.W
MTOW = pd.MTOW
MTOW_26E = pd26e.MTOW
S_REF = pd26e.S_REF
MAC = pd26e.MAC
STATION_ALT = pd.STATION_ALT
STATION_ALT_MTN = pd.STATION_ALT_MTN
H_AGL = pd.H_AGL_STATION
FIELD = pd.FIELD_ELEV_DESIGN
FIELD_MAX = pd.FIELD_ELEV_MAX
V_BUS = pd26e.V_BUS_NOM
I_MAX_A = env26e.install.I_MAX_A if env26e.HAVE_INSTALL else pd26e.MOTOR_I_MAX
INS_T = env26e.INS_T_ADOPTED          # the main module's foam, mm-class, from the parent's own trade
T_SET_C = env26e.T_SET_PACK_C
R_COLD = env26e.R_COLD_FACTOR
N_MAIN, N_FWD, N_TOT = pd.P_MAIN, pd.DP_NOSE, pd.P_TOTAL
SHARE_MAIN, SHARE_FWD = N_MAIN / N_TOT, N_FWD / N_TOT
EMCON_DESIGN = pd.EMCON_DESIGN
T_SOAK_C = env26e.T_SOAK_C            # the ground soak, -40 C at the design field


def say(text, indent=2):
    """Prose wrapped to the package's report width with a fixed left indent."""
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def _hr(ch="="):
    print(ch * W)


# ════════════════════════════════════════════════════════ 1. the cold corner, ambient states
DT_COLD, DT_COLD_26E = pd.DT_COLD, pd26e.DT_COLD
DT_COLD_GROUND = pd.DT_COLD_GROUND
T_STATION_COLD_C = isa(STATION_ALT, DT_COLD)[1] - T_REF_K              # the corner: T_AMB_MIN by construction
T_STATION_MTN_C = isa(STATION_ALT_MTN, DT_COLD)[1] - T_REF_K           # the mountain station, same air mass
T_FIELD_UNDER_C = isa(FIELD, DT_COLD)[1] - T_REF_K                     # the field under the flight corner
T_FIELD_UNDER_26E_C = isa(FIELD, DT_COLD_26E)[1] - T_REF_K
T_STATION_26E_COLD_C = isa(pd26e.CRUISE_ALT, DT_COLD_26E)[1] - T_REF_K
T_SOAK_FLIGHT_GAP_K = T_FIELD_UNDER_C - T_SOAK_C                       # the soak is colder than the flight day's field
# the lowest temperature the cluster and the tray's bay see, over the ADOPTED envelope (the rev-2 ISA-55 reading
# is a labelled sensitivity in the parent and here, and sizes nothing)
T_CLUSTER_MIN_C = min(T_SOAK_C, T_STATION_COLD_C, T_STATION_MTN_C)     # EXPORT (26ELE-NOT-IN-SCOPE 2.3)
T_CLUSTER_MIN_WHERE = ("mountain station, same air mass" if T_CLUSTER_MIN_C == T_STATION_MTN_C else
                       "ground soak" if T_CLUSTER_MIN_C == T_SOAK_C else "design station")
T_HEATER_ON_C = -20.0                 # C — CITED F.7A: cluster heaters below -20 C (pd states "2 x 5 W gimbal + 2 W DOM below -20 C")
P_HEATER_DOM_W = 2.0                  # W — CITED F.7A, the DOM's heater (pd.P_CLUSTER_HEATERS_W = 2 x gimbal + this)
P_HEATER_GIMBAL_W = (pd.P_CLUSTER_HEATERS_W - P_HEATER_DOM_W) / pd26e.MAST_GIMBAL_N   # W each, read back from pd
CLASS_T_MIN_C = env26e.GIMBAL_T_MIN_C  # C — the parent's class floor for gimbal electronics/motors (class figure; the
#                                         mast gimbals are taken in the same class — ASSUMED reading, F.7A states only the heater)
SDR_T_MIN_C = env26e.SERVO_T_MIN_MIL_C # C — the parent's "-40 C-rated" electronics class, applied to the SDR core (ASSUMED class;
#                                         the SoM and the converter are not selected)
SDR_MARGIN_K = env26e.SL_MARGIN_K      # K — the parent's own margin above a rated floor
SDR_T_MAX_CASE_C = 85.0               # C — industrial-class case limit for the SoC / converter — ASSUMED class (the part is not selected)
T_HOLD_TRAY_C = SDR_T_MIN_C + SDR_MARGIN_K


# ════════════════════════════════════════════════════════ 2. the two-lump pack network
# 2a. what each lump IS. The main module is the 26E's (env26e's A_PACK_SURF, C_PACK_J_K, UA); the forward module is built
# from the 26E's cell pitch and single-layer height rule, at the SAME cell fraction and foam as the main module (pd's
# assumption), its capacity scaled by cell count from the parent's.
_VOL = pd26e.volume_closure()
PITCH = _VOL["pitch"]
FWD_L = pd.PACK_S * PITCH                   # m, along the pod axis: S cells in series per string
FWD_W = N_FWD * PITCH                       # m, one column per forward string
FWD_H = _VOL["H2"] / 2                      # m, one layer: volume_closure's H2 is two layers
A_FWD = 2 * (FWD_L * FWD_W + FWD_L * FWD_H + FWD_W * FWD_H)
C_FWD = env26e.C_PACK_J_K * pd.NOSE_MODULE["n"] / pd26e.PACK["n"]       # J/K, by cell count from the parent's
A_MAIN, C_MAIN = env26e.A_PACK_SURF, env26e.C_PACK_J_K
R_MAIN_25 = env26e.R_PACK_25C               # ohm, the main module's terminals (cells + interconnect + connector)
R_FWD_25 = pd.PACK_S * pd.CELL["R_dc"] / N_FWD * (env26e.R_PACK_25C / pd26e.PACK["R_pack"])   # same interconnect ratio as the parent's
K_FOAM, H_IN = env26e.K_FOAM, env26e.H_IN_NAT


def ua_lump(A, ins_t):
    """Lump to air: foam conduction in series with the enclosure film — env26e.ua_insulation for any area."""
    return 1.0 / (ins_t / (K_FOAM * A) + 1.0 / (H_IN * A))


UA_MAIN, UA_FWD = ua_lump(A_MAIN, INS_T), ua_lump(A_FWD, INS_T)
TAU_MAIN_H, TAU_FWD_H = C_MAIN / UA_MAIN / 3600.0, C_FWD / UA_FWD / 3600.0
# the nose bay: ahead of the keel's forward bulkhead (pd26e.X_NOSE_KIT_AFT, the well's aft face — sd's finding), a round
# shell. A cone of the pod's own equivalent diameter over the bay length is the stated geometry (a blunt ogive has MORE area).
L_NOSE = pd26e.X_NOSE_KIT_AFT
R_NOSE = pd26e.D_POD_EQ / 2
L_NOSE_SLANT = math.hypot(R_NOSE, L_NOSE)
A_NOSE = math.pi * R_NOSE * L_NOSE_SLANT
NOSE = dict(A=A_NOSE, L=L_NOSE_SLANT, D=pd26e.D_POD_EQ / 2, A_proj=pd26e.D_POD_EQ * L_NOSE / 2)
POD = dict(A=env26e.A_POD_WET, L=pd26e.L_POD, D=pd26e.D_POD_EQ, A_proj=pd26e.D_POD_EQ * pd26e.L_POD)
# heat dissipated INTO THE NOSE BAY AIR (the SDR core and the converters), by mode
ETA_PA = pd.EMCON1_RF_W / ((pd.cluster_power("EMCON-1 MINIMAL") - pd.EMCON["EMCON-1 MINIMAL"][2])
                           / (pd.EMCON["EMCON-1 MINIMAL"][0] * pd.EMCON["EMCON-1 MINIMAL"][1]))   # 0.35, read back from pd
ETA_CONV = 0.92                             # 12S -> 28/12/5 V converter efficiency — ASSUMED class (the parent's sys 12 V rail value)


def tray_heat_w(mode, pa_in_tray=False):
    """Electrical power that becomes heat in the SDR tray, W: the core, the converter loss on the cluster's draw, and (the
    BOUNDING placement, hot day) the transmit electrical in the PAs. All electrical is charged as heat — no radiated
    power is credited (D7). F.7A puts the PAs in the mast LRUs, so the cold case takes pa_in_tray=False."""
    n, duty, _servo, _note = pd.EMCON[mode]
    p_mast = (pd.EMCON1_RF_W / ETA_PA) if mode == "EMCON-1 MINIMAL" else pd.P_MAST_ELEC_W
    p_pa = n * p_mast * duty * (1.0 - ETA_PA) if pa_in_tray else 0.0
    return pd.P_CORE_W + pd.cluster_power(mode) * (1.0 - ETA_CONV) / ETA_CONV + p_pa


Q_BAY_DESIGN_W = tray_heat_w(EMCON_DESIGN)                 # cold design: the duct dampered shut (R-ENV-LE-4)
Q_BAY_SILENT_W = tray_heat_w("EMCON-0 SILENT")
Q_BAY_SURGE_W = tray_heat_w("EMCON-3 SURGE", pa_in_tray=True)
Q_BAY_HOT_FLIGHT_W = tray_heat_w(EMCON_DESIGN, pa_in_tray=True)


# 2b. the shell and the lump networks — the parent's equations with the geometry as arguments
def shell_air(T_amb_K, V, rho, shell, Q, static=False, n_iter=12):
    """Bay air node: heat Q into the air leaves through film + shell + external film to ambient. The parent's
    pod_network arithmetic with the shell's area and characteristic lengths as arguments.
    Returns (T_air K, T_skin K, UA_skin W/K, h_ext)."""
    T_air = T_amb_K + 5.0
    T_skin = T_amb_K + 2.0
    h_ext, UA_skin = 0.0, 1.0
    for _ in range(n_iter):
        T_film = 0.5 * (T_amb_K + T_skin)
        if static or V <= 0.0:
            h_c = env26e.h_natural_cylinder(T_skin - T_amb_K, shell["D"], T_film, rho)
        else:
            h_c = env26e.h_forced_plate(V, shell["L"], T_film, rho)
        h_ext = h_c + env26e.h_rad(env26e.EPS_SKIN, T_skin, T_amb_K)
        R_in = 1.0 / (H_IN * shell["A"])
        R_ext = 1.0 / (h_ext * shell["A"])
        UA_skin = 1.0 / (R_in + R_ext)
        T_air = T_amb_K + Q / UA_skin
        T_skin = T_amb_K + (T_air - T_amb_K) * R_ext / (R_in + R_ext)
    return T_air, T_skin, UA_skin, h_ext


def lump_steady(T_amb_K, V, rho, shell, A_lump, ins_t, Q_self, Q_air, T_set_C=T_SET_C, static=False):
    """The parent's pack_steady with the lump's surface and the shell as arguments: the lump held at T_set by its film.
    Returns dict(heater W >= 0, T_pack, T_air, T_skin, UA_ins, UA_skin, h_ext, Q_out, on)."""
    T_set = T_set_C + T_REF_K
    UA_ins = ua_lump(A_lump, ins_t)
    T_air = T_amb_K
    T_skin, UA_skin, h_ext = T_amb_K, 1.0, 0.0
    for _ in range(30):
        Q_out = UA_ins * (T_set - T_air)
        T_air_new, T_skin, UA_skin, h_ext = shell_air(T_amb_K, V, rho, shell, Q_out + Q_air, static)
        if abs(T_air_new - T_air) < 1e-6:
            T_air = T_air_new
            break
        T_air = 0.5 * (T_air + T_air_new)
    Q_out = UA_ins * (T_set - T_air)
    heater = Q_out - Q_self
    if heater >= 0.0:
        return dict(heater=heater, T_pack=T_set, T_air=T_air, T_skin=T_skin, UA_ins=UA_ins, UA_skin=UA_skin,
                    h_ext=h_ext, Q_out=Q_out, on=True)
    T_pack = T_set
    T_air_f = T_air
    for _ in range(60):
        T_air_f, T_skin, UA_skin, h_ext = shell_air(T_amb_K, V, rho, shell, Q_self + Q_air, static)
        T_pack_new = T_air_f + Q_self / UA_ins
        if abs(T_pack_new - T_pack) < 1e-6:
            T_pack = T_pack_new
            break
        T_pack = 0.5 * (T_pack + T_pack_new)
    return dict(heater=0.0, T_pack=T_pack, T_air=T_air_f, T_skin=T_skin, UA_ins=UA_ins, UA_skin=UA_skin,
                h_ext=h_ext, Q_out=Q_self, on=False)


def lump_transient(T0_K, T_amb_K, V, rho, shell, C, UA_ins, P_heater, Q_self, t_end, dt=5.0, Q_air=0.0,
                   static=False, T_stop_C=None):
    """The parent's pack_transient with the lump and the shell as arguments. Returns (T K, t s, E_in J, E_out J, rate K/min)."""
    T, t = T0_K, 0.0
    E_in = E_out = rate_max = 0.0
    T_air = T_amb_K
    while t < t_end - 1e-9:
        Q_out = UA_ins * (T - T_air)
        T_air = shell_air(T_amb_K, V, rho, shell, Q_out + Q_air, static, n_iter=3)[0]
        Q_out = UA_ins * (T - T_air)
        dTdt = (P_heater + Q_self - Q_out) / C
        rate_max = max(rate_max, dTdt * 60.0)
        T += dTdt * dt
        E_in += (P_heater + Q_self) * dt
        E_out += Q_out * dt
        t += dt
        if T_stop_C is not None and T >= T_stop_C + T_REF_K:
            break
    return T, t, E_in, E_out, rate_max


_finding("fischer26e_env.pack_steady / pack_transient / pod_network / ua_insulation",
         "A_PACK_SURF, C_PACK_J_K and A_POD_WET as module globals: one pack lump in one pod air node",
         "the main module (the 26E's, unchanged) calls the parent directly; the forward module and the nose bay use "
         "lump_steady / lump_transient / shell_air, the same arithmetic with the surface and shell as arguments "
         "(asserted equal to the parent at the 26E's inputs)")


# 2c. the self-heat of each lump: the parent's I^2 R with R_COLD, the current shared by strings
def q_self_25(I_total, share, R25):
    """I^2 R of one lump at +25 C, W, for its share of the pack current."""
    return (I_total * share) ** 2 * R25


MODULES_LE = [
    dict(name="main module 12S18P", share=SHARE_MAIN, R25=R_MAIN_25, A=A_MAIN, C=C_MAIN, shell=POD,
         Q_air=env26e.Q_POD_INTERNAL_W, own=False),
    dict(name="forward module 12S4P", share=SHARE_FWD, R25=R_FWD_25, A=A_FWD, C=C_FWD, shell=NOSE,
         Q_air=Q_BAY_DESIGN_W, own=True),
]
MODULES_26E = [dict(name="pack 12S18P", share=1.0, R25=R_MAIN_25, A=A_MAIN, C=C_MAIN, shell=POD,
                    Q_air=env26e.Q_POD_INTERNAL_W, own=False)]


def module_steady(mod, T_amb_K, V, rho, ins_t, Q_self, Q_air=None, static=False):
    """Heater dict for one lump. The main/26E pack module goes through the PARENT's pack_steady."""
    Q_air = mod["Q_air"] if Q_air is None else Q_air
    if not mod["own"]:
        return env26e.pack_steady(T_amb_K, V, rho, ins_t, Q_self, Q_air, static=static)
    return lump_steady(T_amb_K, V, rho, mod["shell"], mod["A"], ins_t, Q_self, Q_air, static=static)


# ═══════════════════════════ 3. the mission heater energy — the parent's mission_heater_wh, generic in the aircraft
def _glide_speed_le():
    """Best-glide speed at the 26E-LE's station on the 26E-LE's polar (the parent's glide() construction)."""
    rho, _T, mu = isa(STATION_ALT)
    CD0, k, _e, _p = pd.drag_polar(pd.V_CRUISE_DESIGN, rho, mu)
    cl = math.sqrt(CD0 / k)
    return math.sqrt(2 * MTOW * G0 / (rho * S_REF * cl)), cl, cl / (2 * CD0)


V_GLIDE_LE, CL_GLIDE_LE, LD_GLIDE_LE = _glide_speed_le()
CTX_LE = dict(
    name="26E-LE", m=MTOW, h_agl=H_AGL, modules=MODULES_LE, hotel=pd.HOTEL_W, v_glide=V_GLIDE_LE,
    t_desc_h=H_AGL / pd26e.DESCENT_RATE / 3600.0,
    climb=lambda h0, h1, dT: pd.climb_energy(MTOW, h0, h1, dT),
    cruise=lambda rho, mu: pd.cruise_point(MTOW, rho, mu),
    t_station=lambda h_field, dT, hotel=None: pd.mission(h_field=h_field, dT=dT, hotel=hotel)["t"],
    i_cruise=lambda rho, mu: pd.cruise_point(MTOW, rho, mu)[1] / V_BUS,
)
CTX_26E = dict(
    name="26E", m=MTOW_26E, h_agl=pd26e.H_AGL_DESIGN, modules=MODULES_26E, hotel=pd26e.HOTEL_W,
    v_glide=pd26e.glide()[2], t_desc_h=env26e.T_DESC_H,
    climb=lambda h0, h1, dT: pd26e.climb_energy_dT(MTOW_26E, h0, h1, dT),
    cruise=lambda rho, mu: pd26e.cruise_point(MTOW_26E, rho, mu),
    t_station=lambda h_field, dT, hotel=None: pd26e.endurance_at(h_field, dT, hotel=pd26e.HOTEL_W if hotel is None else hotel)[0],
    i_cruise=lambda rho, mu: pd26e.P_CRUISE_W / V_BUS,
)


def mission_heater(ctx, h_field, dT, ins_t=INS_T, cold_factor=R_COLD):
    """Heater energy over climb + station + descent at a corner, and the on-station time with it: the parent's
    mission_heater_wh with the aircraft (`ctx`) and its pack lumps as arguments. Returns the parent's keys plus the
    split by lump in `by`."""
    mods = ctx["modules"]
    h0, h1 = h_field, h_field + ctx["h_agl"]
    E_cl, t_cl, _ = ctx["climb"](h0, h1, dT)
    n_steps = int(round((h1 - h0) / pd26e.CLIMB_STEP_M))
    dt_step = t_cl / n_steps
    by = {m["name"]: dict(E_climb=0.0, E_station=0.0, E_desc=0.0, P_station=0.0, P_desc=0.0, P_climb_sum=0.0,
                          T_air=0.0) for m in mods}
    for i in range(n_steps):
        h = h0 + (i + 0.5) * pd26e.CLIMB_STEP_M
        rho, T, mu = isa(h, dT)
        V = pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(ctx["m"], rho)
        for m in mods:
            q = cold_factor * q_self_25(I_MAX_A, m["share"], m["R25"])
            st = module_steady(m, T, V, rho, ins_t, q)
            by[m["name"]]["E_climb"] += st["heater"] * dt_step / 3600.0
            by[m["name"]]["P_climb_sum"] += st["heater"]
    rho, T, mu = isa(h_field + ctx["h_agl"], dT)
    V_cr = ctx["cruise"](rho, mu)[0]
    I_cr = ctx["i_cruise"](rho, mu)
    P_i2r_extra = 0.0
    for m in mods:
        q25 = q_self_25(I_cr, m["share"], m["R25"])
        st = module_steady(m, T, V_cr, rho, ins_t, cold_factor * q25)
        by[m["name"]]["P_station"] = st["heater"]
        by[m["name"]]["T_air"] = st["T_air"]
        by[m["name"]]["T_skin"] = st["T_skin"]
        by[m["name"]]["h_ext"] = st["h_ext"]
        by[m["name"]]["UA_ins"] = st["UA_ins"]
        by[m["name"]]["T_pack"] = st["T_pack"]
        P_i2r_extra += (cold_factor - 1.0) * q25
    P_heat_st = sum(b["P_station"] for b in by.values())
    P_st = P_heat_st + P_i2r_extra
    t_st = ctx["t_station"](h_field, dT, ctx["hotel"] + P_st)
    rho_d, T_d, _ = isa(h_field + 0.5 * ctx["h_agl"], dT)
    for m in mods:
        st_d = module_steady(m, T_d, ctx["v_glide"], rho_d, ins_t, 0.0)
        by[m["name"]]["P_desc"] = st_d["heater"]
        by[m["name"]]["E_desc"] = st_d["heater"] * ctx["t_desc_h"]
        by[m["name"]]["E_station"] = by[m["name"]]["P_station"] * t_st
    E_climb = sum(b["E_climb"] for b in by.values())
    E_station = sum(b["E_station"] for b in by.values())
    E_desc = sum(b["E_desc"] for b in by.values())
    return dict(E_climb=E_climb, E_station=E_station, E_desc=E_desc, E_total=E_climb + E_station + E_desc,
                P_station=P_heat_st, P_extra_station=P_st, P_i2r_extra=P_i2r_extra, t_station=t_st,
                P_climb_mean=sum(b["P_climb_sum"] for b in by.values()) / n_steps,
                P_desc=sum(b["P_desc"] for b in by.values()), by=by, I_cruise=I_cr, V=V_cr,
                T_amb_K=T, rho=rho)


_finding("fischer26e_env.mission_heater_wh",
         "MTOW (the 26E's), pd.H_AGL_DESIGN (in the climb and in cruise_ambient), pd.climb_energy_dT / endurance_at / "
         "cruise_point / glide on the 26E's polar and 3,700 m density, HOTEL_W, one pack lump",
         "mission_heater(ctx, ...) is the same sequence with the aircraft and its lumps as arguments; at the 26E's "
         "context it reproduces the parent's E_total and t_station (asserted)")


# ═══════════════════════════ 4. the cluster and the tray in the cold: bodies in the stream
def body_ua(kind, T_s_K, T_amb_K, V, rho, D, A, static):
    """Conductance of a bluff body to ambient at surface temperature T_s: sphere (Whitaker / Churchill) or cylinder in
    cross-flow (Churchill-Bernstein / Morgan), plus the linearised radiation the parent uses. W/K."""
    T_film = 0.5 * (T_s_K + T_amb_K)
    if kind == "sphere":
        h_c = (env26e.h_natural_sphere(T_s_K - T_amb_K, D, T_film, rho) if (static or V <= 0.0)
               else env26e.h_forced_sphere(V, D, T_film, rho))
    else:
        h_c = (env26e.h_natural_cylinder(T_s_K - T_amb_K, D, T_film, rho) if (static or V <= 0.0)
               else env26e.h_forced_cylinder(V, D, T_film, rho))
    return (h_c + env26e.h_rad(env26e.EPS_SKIN, T_s_K, T_amb_K)) * A


def body_temp(Q, T_amb_K, V, rho, kind, D, A, static=False):
    """Steady surface temperature of a body dissipating Q: T = T_amb + Q / UA(T), fixed point. K."""
    T_s = T_amb_K + 5.0
    for _ in range(60):
        T_new = T_amb_K + Q / body_ua(kind, T_s, T_amb_K, V, rho, D, A, static)
        if abs(T_new - T_s) < 1e-7:
            return T_new
        T_s = 0.5 * (T_s + T_new)
    return T_s


def hold_power(T_goal_C, T_amb_K, V, rho, kind, D, A, static=False):
    """Power that holds a body at T_goal in ambient, steady: UA(T_goal) (T_goal - T_amb), W (>= 0)."""
    T_g = T_goal_C + T_REF_K
    return max(0.0, body_ua(kind, T_g, T_amb_K, V, rho, D, A, static) * (T_g - T_amb_K))


POD_D = pd26e.MAST_GIMBAL_D
POD_A = math.pi * POD_D ** 2                                    # the pod as a sphere of its diameter (the parent's turret construction)
DOM_D, DOM_H = pd26e.DOME_D, pd26e.DOME_H
DOM_A = math.pi * DOM_D * DOM_H + math.pi * DOM_D ** 2 / 4      # side + top
Q_RX_SUITE_W = [w for n, w, _s in pd26e.HOTEL_ITEMS if "mast-gimbal RF suite" in n][0]    # W, the six receive chains (pd26e's line)
Q_RX_POD_W = Q_RX_SUITE_W / pd26e.MAST_GIMBAL_N                 # W per pod, split evenly — ASSUMED
Q_DOM_W = [w for n, w, _s in pd26e.HOTEL_ITEMS if n.startswith("dome mast")][0]           # W, the DOM standby (pd26e's line)
SERVO_MODES = ("EMCON-2 NORMAL", "EMCON-2 ALL-SIX", "EMCON-3 SURGE")


def bearing_drag_w(servo_w, T_C):
    """Extra bearing power at cold: the parent's friction fraction of the servo power times (torque ratio - 1) of the
    adopted low-temperature grease at the pod temperature. W."""
    if servo_w <= 0.0:
        return 0.0
    ratio = env26e.grease_case(env26e.GREASE_ADOPTED, T_C)["torque_ratio"]
    return env26e.GIMBAL_FRICTION_FRAC * servo_w * max(ratio - 1.0, 0.0)


def pod_case(mode, T_amb_K, V, rho, static=False):
    """One mast-gimbal pod in a mode: free temperature (no heater), the heater that holds F.7A's threshold, the power
    drawn (capped at the rating), the temperature with it, the bearing drag. The pod's own dissipation is the receive
    chains + servo + drag; the PA heat is NOT credited to the pod (F.7A puts PAs in the mast LRUs; `pay` places them)."""
    servo = pd.P_GIMBAL_SERVO_W if mode in SERVO_MODES else 0.0
    T_pod = T_amb_K
    q = Q_RX_POD_W + servo
    for _ in range(8):
        T_free = body_temp(q, T_amb_K, V, rho, "sphere", POD_D, POD_A, static)
        q = Q_RX_POD_W + servo + bearing_drag_w(servo, T_free - T_REF_K)
    T_free = body_temp(q, T_amb_K, V, rho, "sphere", POD_D, POD_A, static)
    UA = body_ua("sphere", T_HEATER_ON_C + T_REF_K, T_amb_K, V, rho, POD_D, POD_A, static)
    need = max(0.0, UA * (T_HEATER_ON_C + T_REF_K - T_amb_K) - q)
    drawn = min(need, P_HEATER_GIMBAL_W)
    T_with = body_temp(q + drawn, T_amb_K, V, rho, "sphere", POD_D, POD_A, static)
    return dict(q=q, T_free_C=T_free - T_REF_K, need=need, drawn=drawn, T_with_C=T_with - T_REF_K,
                drag=q - Q_RX_POD_W - servo, ok_rating=need <= P_HEATER_GIMBAL_W + 1e-12, UA=UA)


def dom_case(T_amb_K, V, rho, static=False):
    q = Q_DOM_W
    T_free = body_temp(q, T_amb_K, V, rho, "cyl", DOM_D, DOM_A, static)
    UA = body_ua("cyl", T_HEATER_ON_C + T_REF_K, T_amb_K, V, rho, DOM_D, DOM_A, static)
    need = max(0.0, UA * (T_HEATER_ON_C + T_REF_K - T_amb_K) - q)
    drawn = min(need, P_HEATER_DOM_W)
    T_with = body_temp(q + drawn, T_amb_K, V, rho, "cyl", DOM_D, DOM_A, static)
    return dict(q=q, T_free_C=T_free - T_REF_K, need=need, drawn=drawn, T_with_C=T_with - T_REF_K,
                ok_rating=need <= P_HEATER_DOM_W + 1e-12, UA=UA)


def cluster_heater_w(T_amb_K, V, rho, mode=EMCON_DESIGN):
    """Cluster heater power drawn at a cruise ambient, W: two pods + the DOM (the colder pod's case: the servos run in
    the modes that run them)."""
    p = pod_case(mode, T_amb_K, V, rho)
    d = dom_case(T_amb_K, V, rho)
    return pd26e.MAST_GIMBAL_N * p["drawn"] + d["drawn"], p, d


def tray_cold(T_amb_K, V, rho, Q_air_core, Q_self_fwd, ins_t=INS_T):
    """The nose bay air at a cold cruise ambient with the forward module held at +5 C by its film, the core's heat
    credited to the air, and the SDR floor held by a tray heater if the air falls below it: returns dict(T_air_C,
    T_air_noheater_C, tray_heater W, fwd_film W). Bisection on the tray heater."""
    def run(q_tray):
        st = lump_steady(T_amb_K, V, rho, NOSE, A_FWD, ins_t, Q_self_fwd, Q_air_core + q_tray)
        return st
    st0 = run(0.0)
    if st0["T_air"] >= T_HOLD_TRAY_C + T_REF_K:
        return dict(T_air_C=st0["T_air"] - T_REF_K, T_air_noheater_C=st0["T_air"] - T_REF_K, tray_heater=0.0,
                    fwd_film=st0["heater"], st=st0)
    lo, hi = 0.0, 200.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if run(mid)["T_air"] < T_HOLD_TRAY_C + T_REF_K:
            lo = mid
        else:
            hi = mid
    st = run(hi)
    return dict(T_air_C=st["T_air"] - T_REF_K, T_air_noheater_C=st0["T_air"] - T_REF_K, tray_heater=hi,
                fwd_film=st["heater"], st=st)


# ─────────────────────────────────── the corners' environmental hotel: the parent's env_extras, rebuilt for the fit
def pitot_extra_w(T_C, V, h_alt, in_cloud):
    """Pitot heat above the idle layer 1 carries, at the corner's TAS: the parent's pitot_power at the new V and station."""
    pit = env26e.pitot_power(T_C=T_C, V=V, h_alt=h_alt)
    return (pit["P_dry"] if in_cloud else pit["P_running_wet"]) - env26e.PITOT_IDLE_W


def env_extras_le(h_field, dT, mode=EMCON_DESIGN, in_cloud=False):
    """The environmental hotel on station at a corner, W by item, and the pieces behind it."""
    h = h_field + H_AGL
    rho, T_K, mu = isa(h, dT)
    T_C = T_K - T_REF_K
    V, P_cr, _cl, _ld = pd.cruise_point(MTOW, rho, mu)
    items = []
    cold = T_C < T_SET_C
    if cold:
        mh = mission_heater(CTX_LE, h_field, dT)
        for nm, b in mh["by"].items():
            items.append((f"pack film, {nm}", b["P_station"]))
        items.append(("cold I^2 R rise of the 22P pack", mh["P_i2r_extra"]))
        I_cr = mh["I_cruise"]
        q_fwd = R_COLD * q_self_25(I_cr, SHARE_FWD, R_FWD_25)
        tr = tray_cold(T_K, V, rho, tray_heat_w(mode), q_fwd)
        # the forward film was computed with the design bay heat; with this mode's heat and the tray heater it changes
        items[1] = (items[1][0], tr["fwd_film"])
        items.append(("SDR tray heater (bay held above the class floor)", tr["tray_heater"]))
        hc, pcase, dcase = cluster_heater_w(T_K, V, rho, mode)
        items.append(("mast-gimbal pod heaters (2)", pd26e.MAST_GIMBAL_N * pcase["drawn"]))
        items.append(("DOM heater", dcase["drawn"]))
        items.append(("mast-gimbal bearing drag (low-T grease, 2)", pd26e.MAST_GIMBAL_N * pcase["drag"]))
        pit = pitot_extra_w(T_C, V, h, in_cloud)
    else:
        mh = None
        tr = None
        pcase = dcase = None
        for nm in ("pack film, main module 12S18P", "pack film, forward module 12S4P", "cold I^2 R rise of the 22P pack",
                   "SDR tray heater (bay held above the class floor)", "mast-gimbal pod heaters (2)", "DOM heater",
                   "mast-gimbal bearing drag (low-T grease, 2)"):
            items.append((nm, 0.0))
        pit = pitot_extra_w(T_C, V, h, in_cloud) if in_cloud else 0.0
    items.append(("pitot heat (running wet; dry in cloud)", pit))
    total = sum(w for _n, w in items)
    return dict(items=items, total=total, T_C=T_C, V=V, rho=rho, mu=mu, mh=mh, tray=tr, pod=pcase, dom=dcase, P_cr=P_cr)


_finding("fischer26e_env.env_extras / corner_table / gimbal_case / cryo_steady",
         "the 26E's turret, cryocooler and Starlink items, MTOW, pd.H_AGL_DESIGN, pd.endurance_at on the 26E's polar",
         "env_extras_le: the pack lumps, the SDR tray, the mast-gimbal pods and the DOM, the pitot at the new TAS; the "
         "cryocooler, turret and Starlink items do not exist on the 26E-LE and are zeros in the delta; hours by pd.mission")


# ═══════════════════════════════════ 5. the adopted cold corner: heater energy, warm-up, the on-station time WITH heat
MH = mission_heater(CTX_LE, FIELD, DT_COLD)                  # adopted corner, design field
MH_MTN = mission_heater(CTX_LE, FIELD_MAX, DT_COLD)          # mountain station, same air
MH_26E = env26e.COLD_MISSIONS[0][3]                          # the parent's published figure, live
MH_MTN_26E = env26e.COLD_MISSIONS[1][3]
EX = env_extras_le(FIELD, DT_COLD)                           # the full environmental hotel at the corner, design mode
EX_SILENT = env_extras_le(FIELD, DT_COLD, mode="EMCON-0 SILENT")
EX_MTN = env_extras_le(FIELD_MAX, DT_COLD)
EX_MTN_SILENT = env_extras_le(FIELD_MAX, DT_COLD, mode="EMCON-0 SILENT")
T_COLD_CLEAN = pd.mission(dT=DT_COLD)                        # layer 1, clear air, no environmental load, the same corner
T_COLD_HEATED = pd.mission(dT=DT_COLD, hotel=pd.HOTEL_W + EX["total"])            # THE ANSWER: with the environment charged
T_COLD_HEATED_SILENT = pd.mission(dT=DT_COLD, hotel=pd.HOTEL_SILENT_W + EX_SILENT["total"])
T_COLD_MTN_HEATED = pd.mission(h_field=FIELD_MAX, dT=DT_COLD, hotel=pd.HOTEL_W + EX_MTN["total"])
T_COLD_L1_UPPER = pd.MISSION_COLD                             # layer 1's row: +12 W cluster heaters, no pack film
CLUSTER_BUDGET_W = pd.P_CLUSTER_HEATERS_W
CLUSTER_NEEDED_W = (EX["items"][4][1] + EX["items"][5][1])    # pods + DOM heaters at the design mode
# the worst mode for the heaters is the one with the least dissipation in the pods
CLUSTER_MODE_TABLE = []
_rho_c, _T_c, _mu_c = isa(STATION_ALT_MTN, DT_COLD)
_V_c = pd.cruise_point(MTOW, _rho_c, _mu_c)[0]
for _mode in pd.EMCON:
    _p = pod_case(_mode, _T_c, _V_c, _rho_c)
    _d = dom_case(_T_c, _V_c, _rho_c)
    CLUSTER_MODE_TABLE.append((_mode, _p, _d, pd26e.MAST_GIMBAL_N * _p["need"] + _d["need"]))
CLUSTER_WORST_NEED_W = max(r[3] for r in CLUSTER_MODE_TABLE)
CLUSTER_WORST_MODE = max(CLUSTER_MODE_TABLE, key=lambda r: r[3])[0]
CLUSTER_HEATER_RATING_OK = all(r[1]["ok_rating"] and r[2]["ok_rating"] for r in CLUSTER_MODE_TABLE)
POD_FREE_MIN_C = min(r[1]["T_free_C"] for r in CLUSTER_MODE_TABLE)
DOM_FREE_MIN_C = min(r[2]["T_free_C"] for r in CLUSTER_MODE_TABLE)
POD_WITH_MIN_C = min(r[1]["T_with_C"] for r in CLUSTER_MODE_TABLE)
DOM_WITH_MIN_C = min(r[2]["T_with_C"] for r in CLUSTER_MODE_TABLE)
CLASS_LIMIT_HELD = min(POD_WITH_MIN_C, DOM_WITH_MIN_C) >= CLASS_T_MIN_C
CLASS_LIMIT_HELD_FREE = min(POD_FREE_MIN_C, DOM_FREE_MIN_C) >= CLASS_T_MIN_C

# 5b. the warm-up from the ground soak. The main module: the parent's own figures (same module, same soak). The forward
# module: bisection on its film for the parent's warm-up window, static in the nose bay at the soak.
RHO_SOAK, T_SOAK_K, _mu_soak = isa(FIELD, DT_COLD_GROUND)
UA_FWD_ADOPT = ua_lump(A_FWD, INS_T)


def warmup_fwd_power(t_target_s, Q_air=0.0):
    lo, hi = 1.0, 5000.0
    for _ in range(40):
        P = 0.5 * (lo + hi)
        T, t, _a, _b, _r = lump_transient(T_SOAK_K, T_SOAK_K, 0.0, RHO_SOAK, NOSE, C_FWD, UA_FWD_ADOPT, P, 0.0,
                                          4 * t_target_s, Q_air=Q_air, static=True, T_stop_C=T_SET_C)
        if t > t_target_s:
            lo = P
        else:
            hi = P
    return hi


P_FILM_FWD_W = warmup_fwd_power(env26e.WARMUP_TARGET_MIN * 60.0)
_T, _t, _Ein, _Eout, _rate = lump_transient(T_SOAK_K, T_SOAK_K, 0.0, RHO_SOAK, NOSE, C_FWD, UA_FWD_ADOPT, P_FILM_FWD_W,
                                            0.0, 6 * 3600.0, static=True, T_stop_C=T_SET_C)
WARMUP_FWD = dict(P=P_FILM_FWD_W, t=_t, E_wh=_Ein / 3600.0, E_out_wh=_Eout / 3600.0, rate=_rate,
                  T_end=_T - T_REF_K, W_m2=P_FILM_FWD_W / A_FWD)
WARMUP_MAIN = env26e.WARMUP                                    # the parent's, live: same module, same soak
P_FILM_MAIN_W = env26e.P_FILM_W
# the unpowered SDR tray, pods and DOM soak at the ground temperature: held at their floors BEFORE power-on
P_TRAY_PREHEAT_W = hold_power(T_HOLD_TRAY_C, T_SOAK_K, 0.0, RHO_SOAK, "cyl", NOSE["D"], NOSE["A"], static=True) \
    if T_SOAK_C < T_HOLD_TRAY_C else 0.0
P_POD_PREHEAT_W = (hold_power(CLASS_T_MIN_C, T_SOAK_K, 0.0, RHO_SOAK, "sphere", POD_D, POD_A, static=True)
                   if T_SOAK_C < CLASS_T_MIN_C else 0.0)
P_DOM_PREHEAT_W = (hold_power(CLASS_T_MIN_C, T_SOAK_K, 0.0, RHO_SOAK, "cyl", DOM_D, DOM_A, static=True)
                   if T_SOAK_C < CLASS_T_MIN_C else 0.0)
GROUND_POWER_W = (P_FILM_MAIN_W + P_FILM_FWD_W + P_TRAY_PREHEAT_W
                  + pd26e.MAST_GIMBAL_N * P_POD_PREHEAT_W + P_DOM_PREHEAT_W)
GROUND_POWER_26E_W = env26e.GROUND_POWER_W
WARMUP_ENERGY_WH = WARMUP_MAIN["E_wh"] + WARMUP_FWD["E_wh"]
GROUND_POWER_REQUIRED = T_SOAK_C < pd26e.BASELINE_CELL["T_min_dis"] or T_SOAK_C < CLASS_T_MIN_C
# the pre-launch window the parent states: the film must not exceed the polyimide rating on either module
FILM_OK = max(WARMUP_MAIN["W_m2"], WARMUP_FWD["W_m2"]) <= env26e.FILM_W_M2_MAX
RATE_OK = max(WARMUP_MAIN["rate"], WARMUP_FWD["rate"]) <= env26e.RATE_MAX_K_MIN


# ═════════════════════════════════════════════════════ 6. the hot day: the nose bay, the tray's sink, the pack
G_SOLAR, ALPHA = env26e.G_SOLAR, env26e.ALPHA_SKIN
DT_HOT_DESIGN = env26e.DT_HOT_DESIGN


def shell_hot(T_amb_C, V, rho, shell, Q_int, static=False, alpha=ALPHA):
    """The parent's skin_solar + pod_air_hot with the shell as an argument: the skin at its solar equilibrium plus the
    internal load through the film; returns (T_air C, T_skin C)."""
    T_amb = T_amb_C + T_REF_K
    Q_sun = alpha * G_SOLAR * shell["A_proj"]
    T_s = T_amb + 10.0
    h = 0.0
    for _ in range(40):
        T_film = 0.5 * (T_amb + T_s)
        if static or V <= 0.0:
            h_c = env26e.h_natural_cylinder(T_s - T_amb, shell["D"], T_film, rho)
        else:
            h_c = env26e.h_forced_plate(V, shell["L"], T_film, rho)
        h = h_c + env26e.h_rad(env26e.EPS_SKIN, T_s, T_amb)
        T_new = T_amb + Q_sun / (h * shell["A"])
        if abs(T_new - T_s) < 1e-6:
            T_s = T_new
            break
        T_s = 0.5 * (T_s + T_new)
    T_skin = T_s + Q_int / (h * shell["A"])
    T_air = T_skin + Q_int / (H_IN * shell["A"])
    return T_air - T_REF_K, T_skin - T_REF_K


RHO_SL_HOT = isa(0.0, DT_HOT_DESIGN)[0]
T_AMB_MAX_C = pd.T_AMB_MAX
# +50 C, static on the rail, in the sun. Core ON (the bounding case) and core OFF until launch (the requirement this
# file writes). The PA has no supply on the ground (EMCON-0 hard line, TX inhibit on the launcher — 26ELE-NOT-IN-SCOPE 2.7).
T_NOSE_AIR_HOT_ON_C = shell_hot(T_AMB_MAX_C, 0.0, RHO_SL_HOT, NOSE, pd.P_CORE_W, static=True)[0]
T_NOSE_AIR_HOT_OFF_C = shell_hot(T_AMB_MAX_C, 0.0, RHO_SL_HOT, NOSE, 0.0, static=True)[0]
T_POD_HOT_C = T_NOSE_AIR_HOT_OFF_C                  # EXPORT: the tray's sink ambient on the +50 C ground case (core off until launch)
T_MAIN_BAY_HOT_C = env26e.pod_air_hot(T_AMB_MAX_C, 0.0, RHO_SL_HOT, env26e.Q_POD_INTERNAL_W, True)[0]
T_MAIN_BAY_HOT_26E_C = T_MAIN_BAY_HOT_C
# in flight on the hot day at the station
_rho_h, _T_h, _mu_h = isa(STATION_ALT, pd.DT_HOT)
V_HOT_FLIGHT = pd.cruise_point(MTOW, _rho_h, _mu_h)[0]
T_AMB_HOT_STATION_C = _T_h - T_REF_K
T_NOSE_AIR_HOT_FLIGHT_C = shell_hot(T_AMB_HOT_STATION_C, V_HOT_FLIGHT, _rho_h, NOSE, Q_BAY_HOT_FLIGHT_W)[0]
T_POD_HOT_FLIGHT_C = T_NOSE_AIR_HOT_FLIGHT_C        # EXPORT: the tray's sink ambient in flight, EMCON-2, PAs in the tray (bounding)
T_NOSE_AIR_SURGE_C = shell_hot(T_AMB_HOT_STATION_C, V_HOT_FLIGHT, _rho_h, NOSE, Q_BAY_SURGE_W)[0]
T_MAIN_BAY_HOT_FLIGHT_C = env26e.pod_air_hot(T_AMB_HOT_STATION_C, V_HOT_FLIGHT, _rho_h, env26e.Q_POD_INTERNAL_W)[0]
# what the sink must do: the largest case-to-air resistance that holds the case limit (install sizes the sink)
R_SINK_REQ_GROUND_K_W = (SDR_T_MAX_CASE_C - T_NOSE_AIR_HOT_ON_C) / pd.P_CORE_W
R_SINK_REQ_FLIGHT_K_W = (SDR_T_MAX_CASE_C - T_NOSE_AIR_HOT_FLIGHT_C) / Q_BAY_HOT_FLIGHT_W
R_SINK_REQ_SURGE_K_W = (SDR_T_MAX_CASE_C - T_NOSE_AIR_SURGE_C) / Q_BAY_SURGE_W
CORE_ON_GROUND_OK = T_NOSE_AIR_HOT_ON_C < SDR_T_MAX_CASE_C


def pack_mission_hot(ctx, hot_air, T0_C=env26e.T_PACK_LAUNCH_GATE_C, h_field=FIELD, dT=pd.DT_HOT, ins_t=INS_T, dt=20.0):
    """The parent's pack_mission_hot with the aircraft and its lumps as arguments. `hot_air(mod, T_amb_C, V, rho)` is the
    lump's air at its solar in-flight value. Returns per-lump (T_end_climb C, T_max C, T_end C, T_air C)."""
    mods = ctx["modules"]
    h0, h1 = h_field, h_field + ctx["h_agl"]
    E_cl, t_cl, _ = ctx["climb"](h0, h1, dT)
    n = int(round((h1 - h0) / pd26e.CLIMB_STEP_M))
    T = {m["name"]: T0_C + T_REF_K for m in mods}
    T_max = dict(T)
    UA = {m["name"]: ua_lump(m["A"], ins_t) if m["own"] else env26e.ua_insulation(ins_t) for m in mods}
    for i in range(n):
        h = h0 + (i + 0.5) * pd26e.CLIMB_STEP_M
        rho, T_K, mu = isa(h, dT)
        V = pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(ctx["m"], rho)
        for m in mods:
            T_air = hot_air(m, T_K - T_REF_K, V, rho) + T_REF_K
            q = q_self_25(I_MAX_A, m["share"], m["R25"])
            T[m["name"]] += (q - UA[m["name"]] * (T[m["name"]] - T_air)) / m["C"] * (t_cl / n)
            T_max[m["name"]] = max(T_max[m["name"]], T[m["name"]])
    T_climb = dict(T)
    rho, T_K, mu = isa(h_field + ctx["h_agl"], dT)
    V = ctx["cruise"](rho, mu)[0]
    I_cr = ctx["i_cruise"](rho, mu)
    t_st = ctx["t_station"](h_field, dT) * 3600.0
    out = {}
    for m in mods:
        T_air = hot_air(m, T_K - T_REF_K, V, rho) + T_REF_K
        q = q_self_25(I_cr, m["share"], m["R25"])
        Tm, t = T[m["name"]], 0.0
        Tmx = T_max[m["name"]]
        while t < t_st:
            Tm += (q - UA[m["name"]] * (Tm - T_air)) / m["C"] * dt
            Tmx = max(Tmx, Tm)
            t += dt
        out[m["name"]] = (T_climb[m["name"]] - T_REF_K, Tmx - T_REF_K, Tm - T_REF_K, T_air - T_REF_K)
    return out


def _hot_air_le(mod, T_amb_C, V, rho):
    if mod["own"]:
        return shell_hot(T_amb_C, V, rho, NOSE, Q_BAY_HOT_FLIGHT_W)[0]
    return env26e.pod_air_hot(T_amb_C, V, rho, env26e.Q_POD_INTERNAL_W)[0]


def _hot_air_26e(mod, T_amb_C, V, rho):
    return env26e.pod_air_hot(T_amb_C, V, rho, env26e.Q_POD_INTERNAL_W)[0]


HOT_MISSION = pack_mission_hot(CTX_LE, _hot_air_le)
HOT_MISSION_26E = env26e.pack_mission_hot()                     # the parent's tuple, live
T_PACK_HOT_MAX_C = max(v[1] for v in HOT_MISSION.values())
T_PACK_HOT_MAX_26E_C = HOT_MISSION_26E[1]
HOT_PACK_MET = T_PACK_HOT_MAX_C <= env26e.T_CELL_MAX_C
# the soak of the forward module in the sunlit bay, from the soak start, core off: the time to the launch gate
T_NOSE_SOAK_AIR_C = T_NOSE_AIR_HOT_OFF_C
T_FWD_SOAK_GATE_H = (float("inf") if T_NOSE_SOAK_AIR_C <= env26e.T_PACK_LAUNCH_GATE_C else
                     -(C_FWD / UA_FWD) * math.log((env26e.T_PACK_LAUNCH_GATE_C - T_NOSE_SOAK_AIR_C)
                                                   / (env26e.SOAK_START_C - T_NOSE_SOAK_AIR_C)) / 3600.0)
T_MAIN_SOAK_AIR_C = T_MAIN_BAY_HOT_C
T_MAIN_SOAK_GATE_H = (float("inf") if T_MAIN_SOAK_AIR_C <= env26e.T_PACK_LAUNCH_GATE_C else
                      -(C_MAIN / UA_MAIN) * math.log((env26e.T_PACK_LAUNCH_GATE_C - T_MAIN_SOAK_AIR_C)
                                                      / (env26e.SOAK_START_C - T_MAIN_SOAK_AIR_C)) / 3600.0)

_finding("fischer26e_env.pack_mission_hot / skin_solar / pod_air_hot",
         "MTOW, P_SELF_CLIMB_25C_W / P_SELF_CRUISE_25C_W of the single lump, pd.endurance_at, the pod's A_POD_WET, "
         "D_POD_EQ x L_POD projected area",
         "pack_mission_hot(ctx, hot_air) per lump; the main bay calls the parent's pod_air_hot with the 26E's internal "
         "load, the nose bay uses shell_hot (same equations, the cone shell); identity asserted at the 26E's context")


# ═══════════════════════════════════════ 7. icing at the lower station
T_ICE_C = env26e.T_ICING_C
DT_ICE = env26e.dt_for_ambient(STATION_ALT, T_ICE_C)
RHO_ICE_ST, T_ICE_K, MU_ICE_ST = isa(STATION_ALT, DT_ICE)
V_ICE = pd.cruise_point(MTOW, RHO_ICE_ST, MU_ICE_ST)[0]
_NOT_ON_LE = ("Starlink", "turret")
IC = env26e.icing_rates(h_alt=STATION_ALT, V=V_ICE)
IC_IM = env26e.icing_rates(h_alt=STATION_ALT, V=V_ICE, lwc=env26e.LWC_IM)
IC_ROWS = [r for r in IC["rows"] if not r["name"].startswith(_NOT_ON_LE)]
IC_ROWS_IM = [r for r in IC_IM["rows"] if not r["name"].startswith(_NOT_ON_LE)]
IC_M_TOTAL = sum(r["mdot"] for r in IC_ROWS)                    # kg/s over the 26E-LE's collectors
IC_M_TOTAL_IM = sum(r["mdot"] for r in IC_ROWS_IM)
IC_THICK_RATE = IC["thick_rate"]                                 # m/s on the wing LE
EXPOSURE_S = env26e.ICE_EXPOSURE_MIN * 60.0
M_ICE_EXPOSURE = IC_M_TOTAL * EXPOSURE_S
T_ICE_EXPOSURE = IC_THICK_RATE * EXPOSURE_S
T_TO_FULL_PENALTY_S = env26e.ICE_FULL_PENALTY_TC * MAC / IC_THICK_RATE
PENALTY_FRAC = min(1.0, T_ICE_EXPOSURE / (env26e.ICE_FULL_PENALTY_TC * MAC))
# the 26E's own, live, for the delta
IC_26E_ROWS = [r for r in env26e.ICING["rows"]]
# the collectors the swap adds attention to: per pylon (one gimbal pod + three masts) and the DOM
_row = {r["name"]: r for r in IC_ROWS}
M_ICE_POD_EACH = _row["mast gimbal pods (2)"]["mdot"] / pd26e.MAST_GIMBAL_N * EXPOSURE_S
M_ICE_MASTS_EACH = _row["masts (6)"]["mdot"] / pd26e.MAST_GIMBAL_N * EXPOSURE_S       # the three masts of one gimbal
M_ICE_PYLON = M_ICE_POD_EACH + M_ICE_MASTS_EACH
M_ICE_DOM = _row["dome mast"]["mdot"] * EXPOSURE_S
# the pylon load delta for sd's margin: the flight vertical ultimate with the ice hung, against sd's band
P_PYLON_V_ULT_ICED = sd.N_ULT_POS * (sd.M_PYLON + M_ICE_PYLON) * G0
DP_PYLON_ICE = P_PYLON_V_ULT_ICED - sd.P_PYLON_V_ULT
ICE_VS_FUSE_LO = P_PYLON_V_ULT_ICED / sd.FUSE_LO
FUSE_BAND_FRAC_USED = (P_PYLON_V_ULT_ICED - sd.FUSE_LO) / (sd.FUSE_HI - sd.FUSE_LO)
# the slew inertia with ice on the masts: three masts, the ice as a point mass at the mast's mid-length — ASSUMED distribution
I_ICE_SLEW = M_ICE_MASTS_EACH * ((pd26e.MAST_L / 2) ** 2 + sd.R_OFF ** 2)
T_SLEW_ICED = (sd.I_SLEW + I_ICE_SLEW) * sd.ALPHA_SLEW
DT_SLEW_ICE = T_SLEW_ICED - sd.T_SLEW


def power_iced_le(m, V, rho, mu, penalty, hotel):
    """The parent's power_iced on the 26E-LE's polar: CD0 x (1 + f x rise), induced term untouched."""
    CD0, k, _e, _p = pd.drag_polar(V, rho, mu)
    CD0 = CD0 * (1.0 + penalty * env26e.CD0_RISE_ADOPTED)
    q = 0.5 * rho * V * V
    CL = m * G0 / (q * S_REF)
    D = q * S_REF * (CD0 + k * CL * CL)
    return pd26e.electric_power_for(D * V / pd26e.ETA_PROP_CRUISE, V, pd26e.ETA_PROP_CRUISE) + hotel, CL, D


def iced_cruise_le(penalty, m_ice, hotel, dT=DT_ICE, clmax_loss=None, cd0_rise=None):
    """Best-endurance point on the iced polar at the iced 1.3 Vs floor and the margin the CLEAN cruise speed has left."""
    clmax_loss = env26e.CLMAX_LOSS_ADOPTED if clmax_loss is None else clmax_loss
    rho, T_K, mu = isa(STATION_ALT, dT)
    m = MTOW + m_ice
    clmax_i = pd26e.CLMAX_3D * (1.0 - penalty * clmax_loss)
    Vs_clean = pd26e.stall_speed(MTOW, rho)
    Vs_iced = pd26e.stall_speed(m, rho, cl=clmax_i)
    best = None
    V = pd26e.CRUISE_VS_MARGIN * Vs_iced
    while V < 3.0 * Vs_iced:
        P, CL, D = power_iced_le(m, V, rho, mu, penalty, hotel)
        if best is None or P < best[1]:
            best = (V, P, CL, D)
        V += 0.05
    V_clean, P_clean = pd.cruise_point(MTOW, rho, mu, hotel=hotel)[:2]
    return dict(V=best[0], P=best[1], CL=best[2], D=best[3], Vs_clean=Vs_clean, Vs_iced=Vs_iced,
                margin_at_clean_V=V_clean / Vs_iced, V_clean=V_clean, P_clean=P_clean, clmax_iced=clmax_i, m=m,
                rho=rho, V_eas=best[0] * math.sqrt(rho / RHO_SL))


def endurance_iced_le(penalty, hotel):
    """On-station hours iced (the ice kept; rime does not shed in a stream at this temperature) and clean at the same
    day and hotel: energy from pd.mission at the icing day's own climb."""
    ms = pd.mission(dT=DT_ICE, hotel=hotel)
    ic = iced_cruise_le(penalty, M_ICE_EXPOSURE, hotel)
    return ms["E_station"] / ic["P"], ms["t"], ic, ms


EX_ICE = env_extras_le(FIELD, DT_ICE, in_cloud=True)
HOTEL_ICING = pd.HOTEL_W + EX_ICE["total"]
T_ICED_H, T_CLEAN_ICING_DAY_H, IC_FULL, MS_ICE = endurance_iced_le(PENALTY_FRAC, HOTEL_ICING)
_lo = iced_cruise_le(1.0, M_ICE_EXPOSURE, HOTEL_ICING, clmax_loss=env26e.CLMAX_LOSS_BAND[0])
_hi = iced_cruise_le(1.0, M_ICE_EXPOSURE, HOTEL_ICING, clmax_loss=env26e.CLMAX_LOSS_BAND[1])
IC_BAND_MARGIN_HEAVY = _hi["margin_at_clean_V"]


def anti_ice_power_le(evaporative=False):
    """The parent's anti-ice power on the 26E-LE's catch and station: wing + tail LE wrap, running wet (or dry)."""
    m_w = sum(r["mdot"] for r in IC_ROWS[:3])
    dT_w = env26e.ANTI_ICE_T_SURF_C - T_ICE_C
    q_water = m_w * (env26e.CP_ICE * (0.0 - T_ICE_C) + env26e.L_FUSION + env26e.CP_WATER * env26e.ANTI_ICE_T_SURF_C
                     + (env26e.L_VAPOUR if evaporative else 0.0))
    A_wrap = env26e.LE_WRAP_FRAC * (S_REF + pd26e.S_HT + 2 * pd26e.S_VT)
    T_film = T_ICE_K + 0.5 * dT_w
    h = env26e.h_forced_plate(V_ICE, env26e.LE_WRAP_FRAC * MAC, T_film, RHO_ICE_ST)
    return q_water + h * A_wrap * dT_w


P_ANTI_ICE_W = anti_ice_power_le()
P_ANTI_ICE_DRY_W = anti_ice_power_le(True)
PITOT_LE = env26e.pitot_power(T_C=T_ICE_C, V=V_ICE, h_alt=STATION_ALT)
P_PITOT_DRY_W = PITOT_LE["P_dry"]
# the icing window in ISA offset: where the station sits between freezing and the band's floor
DT_ICE_WINDOW = (env26e.dt_for_ambient(STATION_ALT, env26e.VISIBLE_MOISTURE_T_HI_C),
                 env26e.dt_for_ambient(STATION_ALT, env26e.VISIBLE_MOISTURE_T_LO_C))
DT_ICE_WINDOW_26E = (env26e.dt_for_ambient(pd26e.CRUISE_ALT, env26e.VISIBLE_MOISTURE_T_HI_C),
                     env26e.dt_for_ambient(pd26e.CRUISE_ALT, env26e.VISIBLE_MOISTURE_T_LO_C))
T_STATION_ISA_C = isa(STATION_ALT)[1] - T_REF_K
T_STATION_ISA_26E_C = isa(pd26e.CRUISE_ALT)[1] - T_REF_K
R_ENV_7 = dict(
    id="R-ENV-7", restated_for="26E-LE", owner="ops", enforced_by="fcs",
    rule=(f"no flight in visible moisture at {env26e.VISIBLE_MOISTURE_T_HI_C:.0f} to {env26e.VISIBLE_MOISTURE_T_LO_C:+.0f} C "
          f"static air temperature; any on-station figure is stated IN CLEAR AIR"),
    t_hi_c=env26e.VISIBLE_MOISTURE_T_HI_C, t_lo_c=env26e.VISIBLE_MOISTURE_T_LO_C,
    exit_within_min=T_TO_FULL_PENALTY_S / 60.0,
    v_floor_iced_tas=IC_FULL["V"], v_floor_iced_eas=IC_FULL["V_eas"], vs_iced_tas=IC_FULL["Vs_iced"],
    margin_at_clean_speed=IC_FULL["margin_at_clean_V"], t_station_iced_h=T_ICED_H,
    dt_window_k=DT_ICE_WINDOW, pitot_dry_w=P_PITOT_DRY_W,
)
OPERATING_LIMITS = [R_ENV_7]
R_ENV7_BAND_C = (R_ENV_7["t_hi_c"], R_ENV_7["t_lo_c"])


def icing_limit_applies(T_static_C, visible_moisture):
    """True when R-ENV-7 forbids the flight condition (the parent's rule: the band, edges included)."""
    return env26e.icing_limit_applies(T_static_C, visible_moisture)


_finding("fischer26e_env.icing_rates / iced_cruise / iced_polar / power_iced / endurance_iced / anti_ice_power",
         "ICING_BODIES (turret, Starlink), MTOW, pd.drag_polar (the 26E's turret polar), E_STATION_AVAIL_WH (ISA, the 26E's), "
         "pd.CRUISE_ALT in the defaults",
         "icing_rates is called with h_alt and V of the 26E-LE and its rows filtered to the 26E-LE's collectors; "
         "power_iced_le / iced_cruise_le / endurance_iced_le / anti_ice_power_le re-use the parent's penalty constants "
         "on the 26E-LE's polar and the energy of pd.mission at the icing day")


# ════════════════════════════════════════════════════ 8. the corners
CORNERS = [
    # label, h_field, dT, in_cloud, mode, layer-1 clear-air row (or None)
    ("design, 500 m field, ISA", FIELD, 0.0, False, EMCON_DESIGN, pd.MISSION),
    ("sea-level field, ISA", 0.0, 0.0, False, EMCON_DESIGN, None),
    ("1,500 m mountain field, ISA", FIELD_MAX, 0.0, False, EMCON_DESIGN, pd.MISSION_MTN),
    (f"500 m field, ISA{pd.DT_HOT:+.0f} (Sahel)", FIELD, pd.DT_HOT, False, EMCON_DESIGN, None),
    (f"1,500 m field, ISA{pd.DT_HOT:+.0f} (hot and high)", FIELD_MAX, pd.DT_HOT, False, EMCON_DESIGN, pd.MISSION_HOT),
    (f"500 m field, {pd.T_AMB_MIN:+.0f} C at {STATION_ALT:,.0f} m (arctic, adopted corner)", FIELD, DT_COLD, False,
     EMCON_DESIGN, None),
    (f"arctic corner, EMCON-0 silent (listening only)", FIELD, DT_COLD, False, "EMCON-0 SILENT", None),
    (f"1,500 m field, ISA{DT_COLD:+.1f} (arctic mountain)", FIELD_MAX, DT_COLD, False, EMCON_DESIGN, None),
    (f"500 m field, {T_ICE_C:+.0f} C at {STATION_ALT:,.0f} m, in cloud (icing)", FIELD, DT_ICE, True, EMCON_DESIGN, None),
    (f"SENSITIVITY rev-2 ISA{env26e.DT_COLD_REV2:+.0f}: 500 m field", FIELD, env26e.DT_COLD_REV2, False,
     EMCON_DESIGN, None),
]


def corner_table():
    out = []
    for lbl, hf, dT, cloud, mode, l1 in CORNERS:
        ex = env_extras_le(hf, dT, mode, cloud)
        hotel0 = pd.hotel_w(mode)
        t0 = pd.mission(h_field=hf, dT=dT, hotel=hotel0)["t"]            # layer 1, clear air, no environmental load
        t_env = pd.mission(h_field=hf, dT=dT, hotel=hotel0 + ex["total"])["t"]
        note = ""
        if cloud:
            t_ice = endurance_iced_le(PENALTY_FRAC, hotel0 + ex["total"])[0]
            note = f"iced {t_ice:.2f} h"
            t_env = min(t_env, t_ice)
        out.append(dict(label=lbl, h_field=hf, dT=dT, T_C=ex["T_C"], V=ex["V"], extra=ex["total"], items=ex["items"],
                        t0=t0, t_env=t_env, l1=l1, note=note, mode=mode, cloud=cloud,
                        sensitivity="SENSITIVITY" in lbl))
    return out


CORNER_ROWS = corner_table()
CORNER_ENVELOPE = [r for r in CORNER_ROWS if not r["sensitivity"]]
WORST_CORNER = min(CORNER_ENVELOPE, key=lambda r: r["t_env"])
# fleet effect: layer 1's rotation function at the worst clear-air corner and the iced sortie
FLEET_WORST = pd.fleet_rotation(WORST_CORNER["t_env"])
FLEET_DESIGN = pd.FLEET


# ═════════════════════════════════════════════════ 9. the heater / environment mass, against the row it replaces
HEATER_ROW_PD = [r for r in pd.MASS_ITEMS if r[0].startswith("heaters")][0]            # (name, kg, x, z, basis)
M_PITOT_DELTA = env26e.PITOT_HEATED_MASS - env26e.PITOT_BARE_MASS
M_CTRL = env26e.HEATER_CTRL_MASS
_SDR_BOX = (0.180, 0.120, 0.060)         # m — CITED pd.SDR_CORE_ITEMS note: "a 2 mm aluminium box 180x120x60 mm"
A_TRAY_FILM = 2 * (_SDR_BOX[0] * _SDR_BOX[1] + _SDR_BOX[0] * _SDR_BOX[2] + _SDR_BOX[1] * _SDR_BOX[2])
TRAY_HEATER_NEEDED = max(EX["tray"]["tray_heater"], EX_MTN["tray"]["tray_heater"],
                         EX_SILENT["tray"]["tray_heater"], EX_MTN_SILENT["tray"]["tray_heater"]) > 0.0 or P_TRAY_PREHEAT_W > 0.0
M_TRAY_FILM = env26e.HEATER_FILM_KG_M2 * A_TRAY_FILM if TRAY_HEATER_NEEDED else 0.0
ENV_MASS_ROWS = [
    ("heated pitot probe less a bare probe", M_PITOT_DELTA, "26E class figure, kept (env26e)"),
    ("heater controller, sensors, wiring", M_CTRL, "26E ASSUMED, kept (env26e)"),
    ("SDR tray heater film (the box's faces)", M_TRAY_FILM, "NEW: film kg/m^2 x box area, if the cold case needs it"),
    ("turret window heater", 0.0, "GONE with the turret"),
    ("turret base heater film", 0.0, "GONE with the turret"),
    ("Starlink cold radome box", 0.0, "GONE with the terminal"),
]
M_HEATER_ROW_LE = sum(m for _n, m, _b in ENV_MASS_ROWS)
M_HEATER_ROW_DELTA = M_HEATER_ROW_LE - HEATER_ROW_PD[1]          # against pd.MASS_ITEMS 'heaters (pitot, gimbal hold)'
M_HEATER_ROW_26E = env26e.HEATER_ROW_KG
# the pack film and foam of both modules are inside the pack-module rows (main: install's; forward: pd's cell fraction)


# ═════════════════════════════════════ UPSTREAM FINDINGS
def _glide_26e_binding():
    ld, rng, vg, clg = pd26e.glide(m=MTOW, h_agl=H_AGL)
    return ld, rng, vg


GLIDE_PD_PRINTED = _glide_26e_binding()                          # what fischer26ele_pd's performance report prints
GLIDE_LE = (LD_GLIDE_LE, LD_GLIDE_LE * H_AGL, V_GLIDE_LE)
UPSTREAM_PD_COLD_NOT_UPPER_BOUND = EX["total"] > pd.P_CLUSTER_HEATERS_W
UPSTREAM_PD_COLD_HOURS = (pd.MISSION_COLD["t"], T_COLD_HEATED["t"])


# ═════════════════════════════════════ DELTA AGAINST THE 26E (26E read live from the parent)
def _item26(name):
    return env26e.ARCTIC_ITEMS[name]


DELTA_ROWS = [
    ("cold corner ISA offset, K", pd26e.DT_COLD, DT_COLD, "the same -40 C rule at the lower station"),
    ("station static T at the arctic mountain corner, C", env26e.T_COLD_STATION_MTN_C, T_STATION_MTN_C,
     "same air mass, lower station"),
    ("pack heater film on station, W (all lumps)", env26e.P_PACK_FILM_STATION_W, MH["P_station"],
     "22P: main + forward lump"),
    ("  of which the forward module, W", 0.0, MH["by"][MODULES_LE[1]["name"]]["P_station"], "NEW lump in the nose bay"),
    ("cold I^2 R rise charged to the bus, W", env26e.P_I2R_EXTRA_CRUISE_W, MH["P_i2r_extra"], "more strings, less R"),
    ("turret hold heater on station, W", _item26("turret hold heater"), 0.0, "turret gone"),
    ("cryocooler input over table, W", _item26("cryocooler input over table"), 0.0, "cryocooler gone"),
    ("gimbal bearing drag (low-T grease), W", _item26("gimbal bearing drag (low-T grease)"),
     dict(EX["items"])["mast-gimbal bearing drag (low-T grease, 2)"], "mast gimbals, not the turret"),
    ("cluster + tray heaters on station, W", 0.0,
     sum(w for n, w in EX["items"] if "heater" in n and "pack" not in n), "NEW: pods, DOM, SDR tray"),
    ("environmental hotel at the arctic corner, W", env26e.ARCTIC_ENV_W, EX["total"], "sum of the items"),
    ("heater energy, climb + station + descent, Wh (pack)", MH_26E["E_total"], MH["E_total"], "22P, two lumps"),
    ("warm-up film power, 30 min from the soak, W", env26e.P_FILM_W, P_FILM_MAIN_W + P_FILM_FWD_W,
     "forward module adds its own film"),
    ("warm-up energy from ground power, Wh", env26e.WARMUP["E_wh"], WARMUP_ENERGY_WH, "forward module adds"),
    ("ground power on the umbilical, W", GROUND_POWER_26E_W, GROUND_POWER_W, "pack + tray + pods + DOM pre-heat"),
    ("on station, arctic, layer 1 clear air, h", env26e.T_ARCTIC_NO_HEATER_H, T_COLD_CLEAN["t"], "pd.mission at the corner"),
    ("on station, arctic, with the environment, h", env26e.T_ARCTIC_WITH_HEATER_H, T_COLD_HEATED["t"],
     "pd.mission(hotel=...)"),
    ("on station, arctic mountain, with environment, h", env26e.T_ARCTIC_MTN_WITH_HEATER_H, T_COLD_MTN_HEATED["t"], ""),
    ("hot static bay air, +50 C sun, C", T_MAIN_BAY_HOT_26E_C, T_POD_HOT_C, "nose bay (tray), core off"),
    ("pack peak temperature, hot sortie, C", T_PACK_HOT_MAX_26E_C, T_PACK_HOT_MAX_C, "22P, two lumps"),
    ("ice catch, all collectors, g/h", env26e.ICING["m_total"] * 3.6e6, IC_M_TOTAL * 3.6e6, "lower, denser, no turret"),
    ("rime growth on the wing LE, mm/min", env26e.ICING["thick_rate"] * 6e4, IC_THICK_RATE * 6e4, "lower station, TAS"),
    ("exit time to 1% chord of ice, min", env26e.T_TO_FULL_PENALTY_S / 60.0, T_TO_FULL_PENALTY_S / 60.0,
     "R-ENV-7 restated"),
    ("on station iced, h", env26e.T_ICED_STATION_H, T_ICED_H, "20 min in the continuous maximum"),
    ("pitot dry-probe power, W", env26e.P_PITOT_ICING_W, P_PITOT_DRY_W, "the new TAS and density"),
    ("heater row, kg", M_HEATER_ROW_26E, M_HEATER_ROW_LE, "turret and Starlink items gone"),
    ("shortest envelope corner, h", env26e.WORST_CORNER["t_env"], WORST_CORNER["t_env"], WORST_CORNER["label"][:24]),
]


# ═════════════════════════════════════ REQUIREMENTS
def _sink_text(q_flt, q_srg):
    """The sink requirement as a sentence: a negative R means the bay AIR is already over the case limit."""
    parts = []
    for tag, r, q in (("EMCON-2 flight", R_SINK_REQ_FLIGHT_K_W, q_flt), ("EMCON-3 mean", R_SINK_REQ_SURGE_K_W, q_srg)):
        parts.append(f"{tag} ({q:.0f} W): " + (f"R_case-air <= {r:.2f} K/W" if r > 0 else
                     f"NO case-to-bay-air path can hold it (bay air already over the limit by {-r * q:.0f} K): "
                     f"the case must be sunk outside the bay air"))
    return "; ".join(parts) + "."


def env_requirements():
    m_mn = MH["by"][MODULES_LE[0]["name"]]
    f = MH["by"][MODULES_LE[1]["name"]]
    return [
        ("R-ENV-LE-1",
         f"GROUND POWER. Launch from the {T_SOAK_C:+.0f} C soak (pd.DT_COLD_GROUND, unchanged from the 26E: the soak is "
         f"defined at the field, not the station) requires an umbilical: {P_FILM_MAIN_W:.0f} W main film + "
         f"{P_FILM_FWD_W:.0f} W forward film for {env26e.WARMUP_TARGET_MIN:.0f} min ({WARMUP_ENERGY_WH:.0f} Wh), plus "
         f"{P_TRAY_PREHEAT_W:.1f} W holding the SDR tray bay at {T_HOLD_TRAY_C:+.0f} C and "
         f"{pd26e.MAST_GIMBAL_N * P_POD_PREHEAT_W + P_DOM_PREHEAT_W:.1f} W holding the pods and DOM at "
         f"{CLASS_T_MIN_C:+.0f} C, all before power-on: {GROUND_POWER_W:.0f} W on the umbilical. The baseline cell shall "
         f"not be discharged below +{T_SET_C:.0f} C on either module."),
        ("R-ENV-LE-2",
         f"COLD CHAMBER, TWO LUMPS. Aircraft soaked 12 h at {T_SOAK_C:+.0f} C: both modules to +{T_SET_C:.0f} C (coldest "
         f"NTC each) within {env26e.WARMUP_TARGET_MIN * 1.2:.0f} min at <= {P_FILM_MAIN_W * 1.1:.0f} W (main) and "
         f"<= {P_FILM_FWD_W * 1.1:.0f} W (forward); then a fan giving h >= {m_mn['h_ext']:.0f} W/m^2 K on the pod at "
         f"{T_STATION_COLD_C:+.0f} C, the films hold +{T_SET_C:.0f} +/- 2 C at <= {m_mn['P_station'] * 1.25:.0f} W (main) "
         f"and <= {f['P_station'] * 1.25:.0f} W (forward) mean (model + 25%). Capacity at 0.2 C at +{T_SET_C:.0f} C >= 90% of "
         f"+25 C, both modules."),
        ("R-ENV-LE-3",
         f"CLUSTER COLD. After 30 min at {T_CLUSTER_MIN_C:+.0f} C in a {V_ICE:.0f} m/s stream each mast-gimbal pod holds "
         f">= {CLASS_T_MIN_C:+.0f} C (class floor) with the heater <= {P_HEATER_GIMBAL_W:.0f} W (model worst mode "
         f"{CLUSTER_WORST_NEED_W:.1f} W for the cluster) and the DOM >= {CLASS_T_MIN_C:+.0f} C with <= {P_HEATER_DOM_W:.0f} W; "
         f"bearing torque of the adopted grease at the pod temperature <= "
         f"{env26e.grease_case(env26e.GREASE_ADOPTED, POD_FREE_MIN_C)['torque_ratio']:.1f} x the +20 C value."),
        ("R-ENV-LE-4",
         f"SDR TRAY COLD AND HOT. The core's ram-air duct is DAMPERED SHUT below {T_HOLD_TRAY_C + SDR_MARGIN_K:+.0f} C ambient "
         f"(its {pd.P_CORE_W:.0f} W warms the bay); a tray film of <= {max(EX['tray']['tray_heater'], EX_MTN_SILENT['tray']['tray_heater']) * 1.25:.0f} W "
         f"(model + 25%) holds the bay at {T_HOLD_TRAY_C:+.0f} C at the coldest corner. The core is NOT powered on the "
         f"ground in the sun: bay air {T_NOSE_AIR_HOT_ON_C:.0f} C with the core on against the {SDR_T_MAX_CASE_C:.0f} C case "
         f"limit, {T_NOSE_AIR_HOT_OFF_C:.0f} C off; power-on at launch (weight-on-shoe release), shade before it."),
        ("R-ENV-LE-5",
         f"TRAY SINK AMBIENT (to `install`/`pay`): bay air {T_POD_HOT_C:.0f} C static at +{T_AMB_MAX_C:.0f} C (core off), "
         f"{T_POD_HOT_FLIGHT_C:.0f} C in flight at ISA{pd.DT_HOT:+.0f} with the PAs bounded into the tray, "
         f"{T_NOSE_AIR_SURGE_C:.0f} C at EMCON-3 mean heat; the sink shall keep the case under {SDR_T_MAX_CASE_C:.0f} C: "
         + _sink_text(Q_BAY_HOT_FLIGHT_W, Q_BAY_SURGE_W) +
         f" measured in a {T_AMB_MAX_C:.0f} C chamber."),
        ("R-ENV-LE-6",
         f"HOT SORTIE. BMS launch gate <= {env26e.T_PACK_LAUNCH_GATE_C:+.0f} C on either module's NTC; the aircraft shaded "
         f"before launch; both modules end a hot sortie <= {T_PACK_HOT_MAX_C + 5.0:.0f} C (model {T_PACK_HOT_MAX_C:.0f} C + 5) "
         f"against the cell's {env26e.T_CELL_MAX_C:.0f} C, measured on the first hot-day flight."),
        ("R-ENV-LE-7",
         f"R-ENV-7 RESTATED AT {STATION_ALT:,.0f} m MSL. No flight in visible moisture at {R_ENV_7['t_hi_c']:.0f} to "
         f"{R_ENV_7['t_lo_c']:+.0f} C static; at this station that is ISA{DT_ICE_WINDOW[0]:+.1f} to "
         f"ISA{DT_ICE_WINDOW[1]:+.1f} K (the 26E's: ISA{DT_ICE_WINDOW_26E[0]:+.1f} to {DT_ICE_WINDOW_26E[1]:+.1f}); an "
         f"inadvertent entry is left within {R_ENV_7['exit_within_min']:.0f} min (1% chord), the autopilot holds "
         f"{pd26e.CRUISE_VS_MARGIN:.1f} x the iced stall speed ({R_ENV_7['v_floor_iced_tas']:.1f} m/s TAS at full penalty), "
         f"and the sortie is planned on {T_ICED_H:.2f} h. ICING TUNNEL: wing section at LWC "
         f"{env26e.LWC_CM * 1000:.1f} g/m^3, MVD {env26e.MVD * 1e6:.0f} um, {T_ICE_C:+.0f} C, {V_ICE:.0f} m/s, "
         f"{env26e.ICE_EXPOSURE_MIN:.0f} min: accretion <= {IC_ROWS[0]['mdot'] / pd26e.B_SPAN * EXPOSURE_S * 1000 * 1.3:.0f} g/m of "
         f"span, C_Lmax loss <= {env26e.CLMAX_LOSS_BAND[1]:.0%}."),
        ("R-ENV-LE-8",
         f"PYLON ICE LOAD (to `sd`, `lam`): {M_ICE_PYLON * 1000:.0f} g of ice per pylon after "
         f"{env26e.ICE_EXPOSURE_MIN:.0f} min ({M_ICE_POD_EACH * 1000:.0f} g on the pod, {M_ICE_MASTS_EACH * 1000:.0f} g on the "
         f"three masts) raises the flight ultimate from {sd.P_PYLON_V_ULT:.1f} to {P_PYLON_V_ULT_ICED:.1f} N "
         f"({DP_PYLON_ICE:+.1f} N): the fuse pin shall not release below {P_PYLON_V_ULT_ICED:.1f} N "
         f"(sd's band floor {sd.FUSE_LO:.1f} N is {'below' if sd.FUSE_LO < P_PYLON_V_ULT_ICED else 'above'} it); the iced slew torque is "
         f"{T_SLEW_ICED:.3f} Nm ({DT_SLEW_ICE:+.4f}) against {sd.T_SLEW:.3f}."),
        ("R-ENV-LE-9",
         f"PITOT heat {P_PITOT_DRY_W:.0f} W dry-probe capability at {V_ICE:.1f} m/s TAS, proven in the icing tunnel with "
         f"the section of R-ENV-LE-7; heat on whenever static air is below +{T_SET_C:.0f} C."),
    ]


REQUIREMENTS = env_requirements()
REQUIREMENT_IDS = [rid for rid, _t in REQUIREMENTS]


# ═══════════════════════════════════════════════════════════════════ reports
def cold_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3 `env`: THE COLD CORNER, THE 22P PACK, THE SDR TRAY, ICING AT 1,000 m AGL")
    _hr()
    print()
    print("1. THE COLD CORNER — ambient states (pd.DT_COLD, pd.DT_COLD_GROUND; the 26E's live beside)")
    print(f"  {'':52}{'26E':>10}{'26E-LE':>10}")
    for nm, a, b, fm in (
            ("station altitude, m MSL", pd26e.CRUISE_ALT, STATION_ALT, "{:10.0f}"),
            ("cold corner ISA offset (-40 C static at station), K", DT_COLD_26E, DT_COLD, "{:10.2f}"),
            ("station static temperature at the corner, C", T_STATION_26E_COLD_C, T_STATION_COLD_C, "{:10.1f}"),
            ("field temperature under the flight corner, C", T_FIELD_UNDER_26E_C, T_FIELD_UNDER_C, "{:10.1f}"),
            ("ground soak (pd.DT_COLD_GROUND), C", T_SOAK_C, T_SOAK_C, "{:10.1f}"),
            ("mountain station, same air mass, C", env26e.T_COLD_STATION_MTN_C, T_STATION_MTN_C, "{:10.1f}")):
        print(f"  {nm:<52}{fm.format(a)}{fm.format(b)}")
    say(f"The corner is the same rule at a lower station: the ISA offset that puts {pd.T_AMB_MIN:+.0f} C at "
        f"{STATION_ALT:,.0f} m is {DT_COLD:+.2f} K against the 26E's {DT_COLD_26E:+.2f}, because the standard day is "
        f"{T_STATION_ISA_C - T_STATION_ISA_26E_C:+.1f} K warmer down here. The ground soak does not move: it is defined at the "
        f"field (pd.DT_COLD_GROUND {DT_COLD_GROUND:+.2f} K, {T_SOAK_C:+.0f} C), the field under the flight corner is "
        f"{T_FIELD_UNDER_C:+.1f} C, so the aircraft launches from a soak {T_SOAK_FLIGHT_GAP_K:.1f} K colder than the day it flies "
        f"in. The mountain station ({STATION_ALT_MTN:,.0f} m MSL) in the same air is {T_STATION_MTN_C:+.1f} C: the lowest "
        f"temperature the cluster and the SDR bay ever see is {T_CLUSTER_MIN_C:+.1f} C ({T_CLUSTER_MIN_WHERE}) — "
        f"exported as T_CLUSTER_MIN_C.")

    print()
    _hr()
    print("2. THE PACK AS TWO LUMPS — the 26E's main module and a forward module in the nose bay")
    _hr()
    print(f"  {'':34}{'main 12S' + str(N_MAIN) + 'P':>14}{'fwd 12S' + str(N_FWD) + 'P':>14}   basis")
    rows = [("strings / current share", f"{N_MAIN}/{N_TOT} = {SHARE_MAIN:.3f}", f"{N_FWD}/{N_TOT} = {SHARE_FWD:.3f}", "equal strings"),
            ("block L x W x H, mm", f"{env26e.BLOCK_L * 1000:.0f}x{env26e.BLOCK_W * 1000:.0f}x{env26e.BLOCK_H * 1000:.0f}",
             f"{FWD_L * 1000:.0f}x{FWD_W * 1000:.0f}x{FWD_H * 1000:.0f}", "volume_closure pitch, one layer"),
            ("faces, m^2", f"{A_MAIN:.3f}", f"{A_FWD:.3f}", "six faces"),
            ("heat capacity, kJ/K", f"{C_MAIN / 1000:.2f}", f"{C_FWD / 1000:.2f}", "parent's, by cell count"),
            ("R at +25 C, mOhm", f"{R_MAIN_25 * 1000:.2f}", f"{R_FWD_25 * 1000:.2f}", "cells + parent's interconnect ratio"),
            ("foam, mm", f"{INS_T * 1000:.0f}", f"{INS_T * 1000:.0f}", "env26e.INS_T_ADOPTED, both (pd: same build)"),
            ("UA to the bay air, W/K", f"{UA_MAIN:.3f}", f"{UA_FWD:.3f}", "foam + enclosure film"),
            ("time constant, h", f"{TAU_MAIN_H:.1f}", f"{TAU_FWD_H:.1f}", "C / UA"),
            ("bay shell: area m^2, L m", f"{POD['A']:.3f}, {POD['L']:.2f}", f"{NOSE['A']:.3f}, {NOSE['L']:.2f}",
             "pod (parent) / nose cone"),
            ("heat into the bay air, W (design)", f"{env26e.Q_POD_INTERNAL_W:.0f}", f"{Q_BAY_DESIGN_W:.1f}",
             "Jetson+FC+BMS / core+converters")]
    for nm, a, b, c in rows:
        print(f"  {nm:<34}{a:>14}{b:>14}   {c}")
    say(f"The main module is the 26E's, unchanged; the forward module sits ahead of the keel's forward bulkhead (x "
        f"{pd26e.X_NOSE_KIT_AFT:.3f} m, sd's finding) behind a round nose shell of {NOSE['A']:.3f} m^2 (a cone of the pod's own "
        f"diameter over the bay: a blunt ogive has more area). The SDR core's {pd.P_CORE_W:.0f} W and the converter loss warm "
        f"that bay air — with the ram-air duct dampered shut (R-ENV-LE-4). Self-heating is the parent's I^2 R at x{R_COLD:.1f} "
        f"at +{T_SET_C:.0f} C on each lump's current share: more strings in parallel, less I^2 R in the pack "
        f"({(N_MAIN / N_TOT):.3f} of the 18P figure), so the main module warms itself less than on the 26E.", indent=2)
    print()
    print("  3. HEATER POWER ON STATION AND THE ENERGY OVER THE SORTIE — adopted corner, design field")
    print(f"  {'lump':<26}{'bay air C':>10}{'film W':>8}{'E climb':>9}{'E station':>10}{'E descent':>10}{'E total Wh':>11}")
    for nm, b in MH["by"].items():
        print(f"  {nm:<26}{b['T_air'] - T_REF_K:10.1f}{b['P_station']:8.1f}{b['E_climb']:9.1f}{b['E_station']:10.1f}"
              f"{b['E_desc']:10.1f}{b['E_climb'] + b['E_station'] + b['E_desc']:11.1f}")
    print(f"  {'TOTAL 22P pack':<26}{'':10}{MH['P_station']:8.1f}{MH['E_climb']:9.1f}{MH['E_station']:10.1f}"
          f"{MH['E_desc']:10.1f}{MH['E_total']:11.1f}")
    print(f"  {'the 26E (live)':<26}{'':10}{env26e.P_PACK_FILM_STATION_W:8.1f}{MH_26E['E_climb']:9.1f}{MH_26E['E_station']:10.1f}"
          f"{MH_26E['E_desc']:10.1f}{MH_26E['E_total']:11.1f}")
    mm = MH_MTN
    print(f"  {'mountain station (LE)':<26}{'':10}{mm['P_station']:8.1f}{mm['E_climb']:9.1f}{mm['E_station']:10.1f}"
          f"{mm['E_desc']:10.1f}{mm['E_total']:11.1f}")
    say(f"Climb heater energy is {MH['E_climb']:.1f} Wh: the climb current's I^2 R exceeds the loss through the foam, the packs "
        f"warm in the climb. On station the cold I^2 R rise of the 22P pack ({R_COLD:.1f}x, ASSUMED by the parent) costs the "
        f"bus {MH['P_i2r_extra']:.1f} W more (26E {env26e.P_I2R_EXTRA_CRUISE_W:.1f} W). The forward module's film carries "
        f"{MH['by'][MODULES_LE[1]['name']]['P_station'] / max(MH['P_station'], 1e-9):.0%} of the pack heater on "
        f"{SHARE_FWD:.0%} of the current: it has the larger surface-to-capacity ratio and the colder shell.")

    print()
    print("  4. THE WARM-UP FROM THE GROUND SOAK (pd.DT_COLD_GROUND), static at the field, on the umbilical")
    print(f"  {'':34}{'main':>10}{'forward':>10}{'sum':>10}")
    print(f"  {'film power for +5 C in the window, W':<34}{P_FILM_MAIN_W:10.0f}{P_FILM_FWD_W:10.0f}{P_FILM_MAIN_W + P_FILM_FWD_W:10.0f}")
    print(f"  {'window, min (the parent\'s decision)':<34}{WARMUP_MAIN['t'] / 60:10.0f}{WARMUP_FWD['t'] / 60:10.0f}")
    print(f"  {'energy from ground power, Wh':<34}{WARMUP_MAIN['E_wh']:10.0f}{WARMUP_FWD['E_wh']:10.0f}{WARMUP_ENERGY_WH:10.0f}")
    print(f"  {'film density, W/cm^2 (limit ' + format(env26e.FILM_W_M2_MAX / 1e4, '.1f') + ')':<34}{WARMUP_MAIN['W_m2'] / 1e4:10.3f}{WARMUP_FWD['W_m2'] / 1e4:10.3f}")
    print(f"  {'peak rate, K/min (ceiling ' + format(env26e.RATE_MAX_K_MIN, '.1f') + ')':<34}{WARMUP_MAIN['rate']:10.2f}{WARMUP_FWD['rate']:10.2f}")
    print(f"  {'SDR tray bay pre-heat to ' + format(T_HOLD_TRAY_C, '+.0f') + ' C, W':<34}{'':10}{P_TRAY_PREHEAT_W:10.1f}")
    print(f"  {'pods (2) + DOM pre-heat to ' + format(CLASS_T_MIN_C, '+.0f') + ' C, W':<34}{'':10}"
          f"{pd26e.MAST_GIMBAL_N * P_POD_PREHEAT_W + P_DOM_PREHEAT_W:10.1f}")
    print(f"  {'GROUND POWER on the umbilical, W (26E: ' + format(GROUND_POWER_26E_W, '.0f') + ')':<34}{'':10}{'':10}{GROUND_POWER_W:10.0f}")
    say(f"Film density {'inside' if FILM_OK else 'OUTSIDE'} the polyimide rating and rate {'inside' if RATE_OK else 'OUTSIDE'} "
        f"the ceiling on both lumps. Ground power is {'a launch PREREQUISITE' if GROUND_POWER_REQUIRED else 'not required'}: the baseline "
        f"cell is rated to discharge at {pd26e.BASELINE_CELL['T_min_dis']:.0f} C and the soak is {T_SOAK_C:+.0f} C; the SDR core, "
        f"taken at the {SDR_T_MIN_C:+.0f} C class floor, would be powered on with no margin from the same soak — hence the "
        f"{SDR_MARGIN_K:.0f} K held above it.")


def cluster_report():
    print()
    _hr()
    print("5. THE CLUSTER AND THE SDR TRAY IN THE COLD — bodies in the stream (no cryocooler, no turret, no Starlink box)")
    _hr()
    print(f"  mast-gimbal pod: {POD_D * 1000:.0f} mm sphere ({POD_A:.4f} m^2), receive chains {Q_RX_POD_W:.0f} W each (pd26e's "
          f"{Q_RX_SUITE_W:.0f} W suite, split evenly, ASSUMED); DOM: {DOM_D * 1000:.0f} x {DOM_H * 1000:.0f} mm "
          f"({DOM_A:.4f} m^2), {Q_DOM_W:.0f} W standby.")
    print(f"  at the coldest ambient of the envelope: {T_STATION_MTN_C:+.1f} C, {_V_c:.1f} m/s TAS, rho {_rho_c:.3f}; "
          f"F.7A heaters {P_HEATER_GIMBAL_W:.0f} W per pod and {P_HEATER_DOM_W:.0f} W DOM below {T_HEATER_ON_C:+.0f} C; "
          f"class floor {CLASS_T_MIN_C:+.0f} C")
    print(f"  {'mode':<18}{'pod W':>7}{'pod free C':>11}{'need W':>8}{'pod with C':>11}{'DOM free C':>11}{'need W':>8}{'cluster need W':>15}")
    for mode, p, d, need in CLUSTER_MODE_TABLE:
        print(f"  {mode:<18}{p['q']:7.1f}{p['T_free_C']:+11.1f}{p['need']:8.2f}{p['T_with_C']:+11.1f}{d['T_free_C']:+11.1f}"
              f"{d['need']:8.2f}{need:15.2f}")
    say(f"Worst mode for the heaters: {CLUSTER_WORST_MODE}, {CLUSTER_WORST_NEED_W:.1f} W against the {CLUSTER_BUDGET_W:.0f} W "
        f"pd carries (pd.P_CLUSTER_HEATERS_W): heater ratings {'hold' if CLUSTER_HEATER_RATING_OK else 'DO NOT hold'}. Free "
        f"(unheated) the coldest pod sits at {POD_FREE_MIN_C:+.1f} C and the DOM at {DOM_FREE_MIN_C:+.1f} C: the class floor "
        f"{CLASS_T_MIN_C:+.0f} C is {'held' if CLASS_LIMIT_HELD_FREE else 'NOT held unheated'} and "
        f"{'held' if CLASS_LIMIT_HELD else 'NOT held even'} with the heaters ({POD_WITH_MIN_C:+.1f} / {DOM_WITH_MIN_C:+.1f} C). At "
        f"the design mode ({EMCON_DESIGN}) the servos warm the pods and the heaters draw {CLUSTER_NEEDED_W:.1f} W; "
        f"the bearing drag of the adopted grease is {dict(EX['items'])['mast-gimbal bearing drag (low-T grease, 2)']:.2f} W.")
    print()
    print("  THE SDR TRAY BAY at the corners (forward module held at +5 C, core heat credited, duct shut):")
    print(f"  {'case':<44}{'amb C':>7}{'bay air C':>10}{'unheated C':>11}{'tray W':>8}{'fwd film W':>11}")
    for lbl, ex in (("adopted corner, EMCON-2", EX), ("adopted corner, EMCON-0 silent", EX_SILENT),
                    ("arctic mountain, EMCON-2", EX_MTN), ("arctic mountain, EMCON-0 silent", EX_MTN_SILENT)):
        t = ex["tray"]
        print(f"  {lbl:<44}{ex['T_C']:+7.1f}{t['T_air_C']:+10.1f}{t['T_air_noheater_C']:+11.1f}{t['tray_heater']:8.1f}"
              f"{t['fwd_film']:11.1f}")
    say(f"The tray floor is the {SDR_T_MIN_C:+.0f} C-class rating plus {SDR_MARGIN_K:.0f} K ({T_HOLD_TRAY_C:+.0f} C): the SDR core "
        f"and converters are not selected, the class is ASSUMED. Where the bay falls under it the tray carries a film "
        f"(a delta part, {M_TRAY_FILM * 1000:.0f} g).")
    print()
    print("  ENVIRONMENTAL HOTEL ON STATION at the adopted corner, by item (W on the bus):")
    for n, w in EX["items"]:
        print(f"    {n:<52}{w:7.2f}")
    print(f"    {'TOTAL, design mode (' + EMCON_DESIGN + ')':<52}{EX['total']:7.2f}   (26E: {env26e.ARCTIC_ENV_W:.1f} W; "
          f"mountain {EX_MTN['total']:.1f} W; silent {EX_SILENT['total']:.1f} W)")
    print(f"    {'removed with the payload: cryocooler over table, turret hold heater, turret grease':<52}"
          f"{0.0:7.2f}   (26E: {_item26('cryocooler input over table') + _item26('turret hold heater'):.1f} W + "
          f"{_item26('gimbal bearing drag (low-T grease)'):.1f} W)")
    print()
    print("  THE ON-STATION TIME WITH THE ENVIRONMENT (fischer26ele_pd.mission(hotel=...)):")
    print(f"  {'case':<54}{'hotel W':>8}{'P W':>7}{'h':>7}")
    for lbl, hotel, ms in (("layer 1, clear air, no environmental load (the corner, pd.mission)", pd.HOTEL_W, T_COLD_CLEAN),
                           ("layer 1's cold row: +12 W heaters only (pd.MISSION_COLD)", pd.HOTEL_COLD_W, pd.MISSION_COLD),
                           ("WITH the environment, design mode (this file)", pd.HOTEL_W + EX["total"], T_COLD_HEATED),
                           ("WITH the environment, EMCON-0 silent", pd.HOTEL_SILENT_W + EX_SILENT["total"], T_COLD_HEATED_SILENT),
                           ("WITH the environment, mountain corner", pd.HOTEL_W + EX_MTN["total"], T_COLD_MTN_HEATED)):
        print(f"  {lbl[:54]:<54}{hotel:8.1f}{ms['P']:7.0f}{ms['t']:7.2f}")
    say(f"The environment costs {T_COLD_CLEAN['t'] - T_COLD_HEATED['t']:.2f} h of layer 1's clear-air {T_COLD_CLEAN['t']:.2f} h at the "
        f"corner. Layer 1's cold row ({pd.MISSION_COLD['t']:.2f} h) charges {pd.P_CLUSTER_HEATERS_W:.0f} W of heaters and no pack film: "
        f"here the environment is {EX['total']:.1f} W, so that row is "
        f"{'NOT an upper bound' if UPSTREAM_PD_COLD_NOT_UPPER_BOUND else 'an upper bound'} on the corner "
        f"({T_COLD_HEATED['t'] - pd.MISSION_COLD['t']:+.2f} h).")


def hot_report():
    print()
    _hr()
    print(f"6. THE HOT DAY — {T_AMB_MAX_C:+.0f} C, the nose bay, the tray's sink ambient, the pack (core and converters as heat)")
    _hr()
    print(f"  solar {G_SOLAR:.0f} W/m^2, absorptivity {ALPHA:.2f} (the parent's, ASSUMED); PAs have no supply on the ground (EMCON-0 hard line).")
    print(f"  {'case':<58}{'bay air C':>10}")
    for lbl, v in ((f"static on the rail, +{T_AMB_MAX_C:.0f} C, nose bay, SDR core ON ({pd.P_CORE_W:.0f} W)", T_NOSE_AIR_HOT_ON_C),
                   (f"static on the rail, +{T_AMB_MAX_C:.0f} C, nose bay, core OFF until launch", T_NOSE_AIR_HOT_OFF_C),
                   ("static on the rail, main bay (parent's pod_air_hot, 26E load)", T_MAIN_BAY_HOT_C),
                   (f"flight, ISA{pd.DT_HOT:+.0f} at the station ({T_AMB_HOT_STATION_C:+.0f} C), nose, EMCON-2, PAs in tray", T_NOSE_AIR_HOT_FLIGHT_C),
                   ("flight, same, EMCON-3 mean heat", T_NOSE_AIR_SURGE_C),
                   ("flight, same, main bay", T_MAIN_BAY_HOT_FLIGHT_C)):
        print(f"  {lbl[:58]:<58}{v:+10.1f}")
    say(f"Heat into the tray: {pd.P_CORE_W:.0f} W core idle; {Q_BAY_HOT_FLIGHT_W:.0f} W at EMCON-2 with every transmit watt "
        f"bounded into the PAs (no radiated power credited, D7); {Q_BAY_SURGE_W:.0f} W at EMCON-3 mean duty. The bay is a "
        f"{NOSE['A']:.2f} m^2 shell against the pod's {POD['A']:.2f} m^2 and takes the heat in concentrated form. "
        f"With the core on in the sun the bay air is {T_NOSE_AIR_HOT_ON_C:.0f} C: "
        f"{'inside' if CORE_ON_GROUND_OK else 'ABOVE'} the {SDR_T_MAX_CASE_C:.0f} C case limit even before any die-to-case rise — "
        f"the core is not powered on the ground in the sun (R-ENV-LE-4). T_POD_HOT_C = {T_POD_HOT_C:.1f} C, "
        f"T_POD_HOT_FLIGHT_C = {T_POD_HOT_FLIGHT_C:.1f} C exported for `install`/`pay`.")
    print(f"  the sink's task (install owns it, case limit {SDR_T_MAX_CASE_C:.0f} C ASSUMED class): "
          + _sink_text(Q_BAY_HOT_FLIGHT_W, Q_BAY_SURGE_W))
    print()
    print("  THE PACK THROUGH THE HOT SORTIE (from the BMS launch gate; climb at the climb self-heat, station at cruise):")
    print(f"  {'lump':<26}{'end climb C':>12}{'peak C':>9}{'end C':>8}{'bay air C':>10}  limit")
    for nm, (tc, tmax, tend, tair) in HOT_MISSION.items():
        print(f"  {nm:<26}{tc:+12.1f}{tmax:+9.1f}{tend:+8.1f}{tair:+10.1f}  {env26e.T_CELL_MAX_C:.0f} C -> "
              f"{'MET' if tmax <= env26e.T_CELL_MAX_C else 'FAILED'}")
    print(f"  {'the 26E pack (live)':<26}{HOT_MISSION_26E[0]:+12.1f}{HOT_MISSION_26E[1]:+9.1f}{HOT_MISSION_26E[2]:+8.1f}{HOT_MISSION_26E[3]:+10.1f}")
    say(f"Soaking in the sun from +{env26e.SOAK_START_C:.0f} C the main module reaches the {env26e.T_PACK_LAUNCH_GATE_C:.0f} C gate in "
        f"{T_MAIN_SOAK_GATE_H:.1f} h (tau {TAU_MAIN_H:.1f} h) and the forward module "
        f"{'never reaches it in the bay at this temperature' if T_FWD_SOAK_GATE_H == float('inf') else format(T_FWD_SOAK_GATE_H, '.1f') + ' h'} "
        f"(tau {TAU_FWD_H:.1f} h, bay air {T_NOSE_SOAK_AIR_C:.0f} C core off). The forward module is the faster to follow the "
        f"bay: shade before launch and the BMS gate on both NTCs (R-ENV-LE-6).")


def icing_report():
    print()
    _hr()
    print(f"7. ICING AT {H_AGL:,.0f} m AGL — {STATION_ALT:,.0f} m MSL, {T_ICE_C:+.0f} C, FAR 25 App. C continuous maximum")
    _hr()
    print(f"  envelope: LWC {env26e.LWC_CM * 1000:.1f} g/m^3, MVD {env26e.MVD * 1e6:.0f} um (CITED, env26e); the day is ISA{DT_ICE:+.1f} K "
          f"at the station; cruise {V_ICE:.2f} m/s TAS, rho {RHO_ICE_ST:.3f}")
    print(f"  {'collector':<28}{'D mm':>7}{'L m':>7}{'E':>6}{'catch g/h':>11}   26E g/h")
    r26 = {r["name"]: r for r in IC_26E_ROWS}
    for r in IC_ROWS:
        a = r26.get(r["name"])
        print(f"  {r['name']:<28}{r['D'] * 1000:7.1f}{r['L']:7.2f}{r['E']:6.2f}{r['mdot'] * 3.6e6:11.0f}   "
              f"{a['mdot'] * 3.6e6 if a else 0.0:7.0f}")
    print(f"  {'TOTAL 26E-LE collectors':<28}{'':20}{IC_M_TOTAL * 3.6e6:11.0f} g/h  (intermittent max {IC_M_TOTAL_IM * 3.6e6:.0f}; "
          f"26E {env26e.ICING['m_total'] * 3.6e6:.0f})")
    say(f"No turret and no Starlink fairing on the 26E-LE: the catch is the airframe's, the six masts, the two pods and the DOM. "
        f"Rime on the wing LE grows {IC_THICK_RATE * 6e4:.2f} mm/min (26E {env26e.ICING['thick_rate'] * 6e4:.2f}); 1% chord "
        f"({env26e.ICE_FULL_PENALTY_TC * MAC * 1000:.1f} mm) in {T_TO_FULL_PENALTY_S / 60:.1f} min. After {env26e.ICE_EXPOSURE_MIN:.0f} min: "
        f"{M_ICE_EXPOSURE:.2f} kg of ice ({M_ICE_EXPOSURE / MTOW:.1%} of MTOW), {T_ICE_EXPOSURE * 1000:.1f} mm on the LE, penalty fraction "
        f"{PENALTY_FRAC:.2f}.")
    ic = IC_FULL
    print(f"  iced: C_Lmax {ic['clmax_iced']:.3f} (clean {pd26e.CLMAX_3D:.3f}), Vs {ic['Vs_iced']:.2f} m/s (clean {ic['Vs_clean']:.2f}) at "
          f"{ic['m']:.2f} kg; the clean cruise {ic['V_clean']:.2f} m/s is {ic['margin_at_clean_V']:.2f} Vs_iced (the "
          f"{pd26e.CRUISE_VS_MARGIN:.1f} margin is gone);")
    print(f"     1.3 Vs_iced = {ic['V']:.2f} m/s TAS ({ic['V_eas']:.2f} EAS, V_Cmax {sd.V_CMAX:.2f}); power {ic['P']:.0f} W vs clean "
          f"{ic['P_clean']:.0f} W ({ic['P'] / ic['P_clean'] - 1:+.0%}); on station {T_ICED_H:.2f} h iced vs {T_CLEAN_ICING_DAY_H:.2f} h clean "
          f"(hotel {HOTEL_ICING:.1f} W)")
    print(f"     at the heavy edge of the penalty band the clean speed has {IC_BAND_MARGIN_HEAVY:.2f} Vs_iced")
    print()
    print(f"  PYLONS AND DOM AS COLLECTORS (the load delta handed to `sd`):")
    print(f"    per pylon after {env26e.ICE_EXPOSURE_MIN:.0f} min: pod {M_ICE_POD_EACH * 1000:.0f} g + three masts {M_ICE_MASTS_EACH * 1000:.0f} g = "
          f"{M_ICE_PYLON * 1000:.0f} g ({M_ICE_PYLON / sd.M_PYLON:.1%} of the {sd.M_PYLON:.2f} kg pod); DOM {M_ICE_DOM * 1000:.0f} g")
    print(f"    flight vertical ultimate {sd.P_PYLON_V_ULT:.1f} N dry -> {P_PYLON_V_ULT_ICED:.1f} N iced ({DP_PYLON_ICE:+.1f} N); sd's fuse band "
          f"{sd.FUSE_LO:.1f}-{sd.FUSE_HI:.1f} N: iced ultimate is {ICE_VS_FUSE_LO:.3f} x the band floor, "
          f"{FUSE_BAND_FRAC_USED:+.1%} of the band's width")
    print(f"    slew torque {sd.T_SLEW:.3f} Nm dry -> {T_SLEW_ICED:.3f} Nm with ice on the masts ({DT_SLEW_ICE:+.4f}; "
          f"I_slew {sd.I_SLEW * 1000:.2f} -> {(sd.I_SLEW + I_ICE_SLEW) * 1000:.2f} g m^2)")
    say(f"The pylon's fuse floor (R-SD-LE-3) was set at 1.0 x the DRY flight ultimate; with ice the flight ultimate is above it "
        f"by {DP_PYLON_ICE:.1f} N, so a pin set at the floor would let go in an iced gust: R-ENV-LE-8 raises the floor to the "
        f"iced figure. The slew torque change is {abs(DT_SLEW_ICE) / sd.T_SLEW:.1%} of its value.", indent=4)
    print()
    print(f"  CAN IT CARRY ANTI-ICE? Running-wet wing + tail LE wrap: {P_ANTI_ICE_W:.0f} W = {P_ANTI_ICE_W / pd.P_CRUISE_W:.0%} of the "
          f"{pd.P_CRUISE_W:.0f} W cruise; evaporative {P_ANTI_ICE_DRY_W:.0f} W = {P_ANTI_ICE_DRY_W / pd.P_CRUISE_W:.1f}x. NO.")
    print(f"  PITOT at the new TAS ({V_ICE:.1f} m/s, rho {RHO_ICE_ST:.3f}): collection {PITOT_LE['E']:.2f}, running-wet "
          f"{PITOT_LE['P_running_wet']:.1f} W, dry probe {P_PITOT_DRY_W:.1f} W (26E {env26e.P_PITOT_ICING_W:.1f} W).")
    print(f"  R-ENV-7 AT THIS STATION: the band is {R_ENV_7['t_hi_c']:.0f} to {R_ENV_7['t_lo_c']:+.0f} C static, unchanged; in ISA offset it is "
          f"{DT_ICE_WINDOW[0]:+.1f} to {DT_ICE_WINDOW[1]:+.1f} K (26E {DT_ICE_WINDOW_26E[0]:+.1f} to {DT_ICE_WINDOW_26E[1]:+.1f}).")
    say(f"The station is {T_STATION_ISA_C:+.1f} C on a standard day (the 26E's {T_STATION_ISA_26E_C:+.1f}): it is above freezing "
        f"until the day is {abs(DT_ICE_WINDOW[0]):.1f} K colder than ISA, and below the band's floor beyond "
        f"{abs(DT_ICE_WINDOW[1]):.1f} K. A lower station is in cloud more often over Nordic terrain (the parent's "
        f"{env26e.CLOUD_FRACTION:.0%} in-cloud share is its 3.7 km reading; no climatology for {H_AGL:,.0f} m AGL is cited and the "
        f"rule does not depend on it). Any on-station figure of this package is IN CLEAR AIR; the iced sortie is planned on "
        f"{T_ICED_H:.2f} h.", indent=4)


def corners_report():
    print()
    _hr()
    print(f"8. THE CORNERS — on-station hours WITH the environmental loads, against layer 1's clear-air figure")
    _hr()
    print(f"  {'corner':<62}{'T C':>6}{'env W':>7}{'L1 h':>6}{'env h':>7}")
    for r in CORNER_ROWS:
        print(f"  {r['label'][:62]:<62}{r['T_C']:+6.0f}{r['extra']:7.1f}{r['t0']:6.2f}{r['t_env']:7.2f}"
              f"{'  (sensitivity)' if r['sensitivity'] else ''}{'  ' + r['note'] if r['note'] else ''}")
    print(f"  the environmental load by item at the cold and icing corners (W):")
    for r in CORNER_ROWS:
        if "arctic" in r["label"] or "icing" in r["label"]:
            tag = " ".join(f"{n.split(' (')[0][:20]} {w:.1f};" for n, w in r["items"] if w > 0.0)
            print(f"    {r['label'][:30]:<30} {tag}")
    say(f"The shortest envelope case is '{WORST_CORNER['label']}' at {WORST_CORNER['t_env']:.2f} h against the design station's "
        f"{pd.T_ONSTATION:.2f} h: the fleet rotation at that figure is {FLEET_WORST['n']} airframes (design {FLEET_DESIGN['n']}). "
        f"Layer 1's published rows read back: design {pd.MISSION['t']:.2f} h, mountain {pd.MISSION_MTN['t']:.2f} h, hot and high "
        f"{pd.MISSION_HOT['t']:.2f} h, cold (upper bound, heaters only) {pd.MISSION_COLD['t']:.2f} h. The hot corners carry no "
        f"environmental hotel: the hot day is a density-altitude case (layer 1's) and a ground-handling case (section 6), "
        f"not a hotel-load case.")


def delta_report():
    print()
    _hr()
    print("9. DELTA AGAINST THE 26E — 26E read live from fischer26e_env / _pd, 26E-LE, cause")
    _hr()
    print(f"  {'quantity':<52}{'26E (frozen)':>13}{'26E-LE':>11}{'delta':>10}   cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name[:51]:<52}{a:13.2f}{b:11.2f}{b - a:+10.2f}   {cause[:26]}")
    print()
    print(f"  MASS: the heater row of pd.MASS_ITEMS ('{HEATER_ROW_PD[0]}', {HEATER_ROW_PD[1]:.3f} kg, basis '{HEATER_ROW_PD[4]}'; "
          f"pd.MASS_BASIS: {pd.MASS_BASIS[HEATER_ROW_PD[0]]})")
    for n_, m, b in ENV_MASS_ROWS:
        print(f"    {n_:<52}{m:+8.3f}  {b}")
    print(f"    {'26E-LE heater row':<52}{M_HEATER_ROW_LE:8.3f} kg against {HEATER_ROW_PD[1]:.3f}: {M_HEATER_ROW_DELTA:+.3f} kg "
          f"(`mass` replaces the row)")
    print(f"    the pack film and foam of both modules are inside the pack-module rows (main: install's; forward: pd's cell "
          f"fraction), not here.")


def requirements_report():
    print()
    _hr()
    print("10. REQUIREMENTS ISSUED BY THIS LAYER (R-ENV-LE-n) — each with its acceptance number")
    _hr()
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<12}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 14 + w_
            else:
                line += (" " if line.strip() else " ") + w_
        print(line)
    say("The 26E's R-ENV-3 (cooler cool-down), R-ENV-4 (turret grease), R-ENV-6 (Starlink box) and R-ENV-9 (window dust) are "
        "RETIRED: nothing they test is on the 26E-LE. R-ENV-5 (servos to -40 C) stands for the tail servos, which are the "
        "26E's. R-ENV-1, -2, -7, -8 and -10 are restated above for the two-lump pack, the lower station and the new TAS.")


def parent_api_report():
    print()
    _hr()
    print("PARENT-API FINDING")
    _hr()
    for i, (where, binds, did) in enumerate(PARENT_API_FINDINGS, 1):
        say(f"{i}. {where}: binds {binds}. Did: {did}.", indent=2)


def upstream_report():
    print()
    _hr()
    print("UPSTREAM FINDING")
    _hr()
    say(f"1. fischer26ele_pd.performance_report (the dead-stick glide line) calls pd26e.glide(m, h_agl), which evaluates the "
        f"26E's polar WITH the turret and the Starlink fairing at the 26E's {pd26e.CRUISE_ALT:,.0f} m density: it prints L/D "
        f"{GLIDE_PD_PRINTED[0]:.1f}, {GLIDE_PD_PRINTED[1] / 1000:.1f} km, {GLIDE_PD_PRINTED[2]:.1f} m/s. On the 26E-LE's own polar at "
        f"{STATION_ALT:,.0f} m (this file's _glide_speed_le) it is L/D {GLIDE_LE[0]:.1f}, {GLIDE_LE[1] / 1000:.1f} km, "
        f"{GLIDE_LE[2]:.1f} m/s. Symbol: fischer26ele_pd.performance_report; not edited (frozen).")
    say(f"2. fischer26ele_pd.MISSION_COLD is labelled an upper bound on the cold corner. It charges {pd.P_CLUSTER_HEATERS_W:.0f} W "
        f"of cluster heaters and no pack film, no cold I^2 R, no tray heater and no pitot heat; the environment is "
        f"{EX['total']:.1f} W here, so the row ({UPSTREAM_PD_COLD_HOURS[0]:.2f} h) is "
        f"{'NOT an upper bound' if UPSTREAM_PD_COLD_NOT_UPPER_BOUND else 'still an upper bound'}: the corner with the "
        f"environment is {UPSTREAM_PD_COLD_HOURS[1]:.2f} h. Symbol: fischer26ele_pd.MISSION_COLD, HOTEL_COLD_W.", indent=2)


# ═══════════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_env selfcheck {n}: {msg}")

    def close(a, b, tol=1e-9):
        return abs(a - b) <= tol * max(1.0, abs(a), abs(b))

    # 1. the frame and the corner are upstream: nothing retyped
    ok(MTOW == pd.MTOW and MTOW_26E == pd26e.MTOW, "MTOW is not pd.MTOW")
    ok(close(T_STATION_COLD_C, pd.T_AMB_MIN, 1e-9), "the cold corner is not -40 C static at the station")
    ok(T_STATION_MTN_C < T_STATION_COLD_C, "the mountain station is not colder than the corner")
    ok(T_CLUSTER_MIN_C <= min(T_STATION_COLD_C, T_SOAK_C), "T_CLUSTER_MIN_C is not the minimum")
    ok(close(T_SOAK_C, pd.T_AMB_MIN) and close(DT_COLD_GROUND, pd26e.DT_COLD_GROUND), "the ground soak moved")
    ok(abs(DT_COLD) > abs(DT_COLD_26E), "the lower station does not need a larger ISA offset")
    # 2. DERIVATIVE IDENTITY: every wrapper reproduces the parent at the 26E's own inputs
    rho, T, mu = isa(pd26e.CRUISE_ALT, pd26e.DT_COLD)
    V = pd26e.cruise_point(MTOW_26E, rho, mu)[0]
    pk = env26e.pack_steady(T, V, rho, INS_T, 7.5)
    lk = lump_steady(T, V, rho, POD, A_MAIN, INS_T, 7.5, env26e.Q_POD_INTERNAL_W)
    ok(close(pk["heater"], lk["heater"]) and close(pk["T_air"], lk["T_air"]), "lump_steady != env26e.pack_steady")
    ok(close(ua_lump(A_MAIN, INS_T), env26e.ua_insulation(INS_T)), "ua_lump != env26e.ua_insulation")
    pn = env26e.pod_network(T, V, rho, 278.0, 10.0, env26e.Q_POD_INTERNAL_W, INS_T)
    sa = shell_air(T, V, rho, POD, 10.0 + env26e.Q_POD_INTERNAL_W)
    ok(close(pn[0], sa[0]) and close(pn[2], sa[2]), "shell_air != env26e.pod_network")
    T0 = T_SOAK_K
    a = env26e.pack_transient(T0, T0, 0.0, RHO_SOAK, INS_T, P_FILM_MAIN_W, 0.0, 600.0, static=True, Q_int=0.0)
    b = lump_transient(T0, T0, 0.0, RHO_SOAK, POD, C_MAIN, UA_MAIN, P_FILM_MAIN_W, 0.0, 600.0, static=True)
    ok(all(close(x, y) for x, y in zip(a, b)), "lump_transient != env26e.pack_transient")
    m26 = mission_heater(CTX_26E, pd26e.FIELD_ELEV_DESIGN, pd26e.DT_COLD)
    for k in ("E_climb", "E_station", "E_desc", "E_total", "P_station", "P_extra_station", "t_station", "P_climb_mean"):
        ok(close(m26[k], MH_26E[k], 1e-9), f"mission_heater at the 26E's context != env26e.mission_heater_wh ({k})")
    hm26 = pack_mission_hot(CTX_26E, _hot_air_26e)["pack 12S18P"]
    ok(all(close(x, y, 1e-9) for x, y in zip(hm26, HOT_MISSION_26E)), "pack_mission_hot at the 26E's context != parent's")
    sh = shell_hot(pd26e.T_AMB_MAX, 0.0, RHO_SL_HOT, POD, env26e.Q_POD_INTERNAL_W, static=True)
    ok(close(sh[0], T_MAIN_BAY_HOT_C, 1e-9) and close(sh[1], env26e.pod_air_hot(pd26e.T_AMB_MAX, 0.0, RHO_SL_HOT,
       env26e.Q_POD_INTERNAL_W, True)[1], 1e-9), "shell_hot != env26e.pod_air_hot")
    ok(abs(sum(m["share"] for m in MODULES_LE) - 1.0) < 1e-12, "current shares do not sum to 1")
    ok(close(q_self_25(1.0, SHARE_MAIN, R_MAIN_25) + q_self_25(1.0, SHARE_FWD, R_FWD_25),
             R_MAIN_25 * N_MAIN / N_TOT, 1e-9), "22P self-heat is not the parallel resistance")
    # 3. cold network: zero at +5 C and above, monotone in cold, energy conserved, bookkeeping
    rho, T, mu = isa(STATION_ALT, DT_COLD)
    Vc = pd.cruise_point(MTOW, rho, mu)[0]
    for m in MODULES_LE:
        warm = module_steady(m, T_SET_C + 20.0 + T_REF_K, Vc, rho, INS_T, 0.0)
        ok(warm["heater"] == 0.0, f"heater not zero above +5 C: {m['name']}")
        prev = -1.0
        for T_C in (0.0, -10.0, -20.0, -40.0, -64.0):
            h = module_steady(m, T_C + T_REF_K, Vc, rho, INS_T, 0.0)["heater"]
            ok(h >= prev, f"heater not monotone in cold at {T_C} C: {m['name']}")
            prev = h
    T1, t1, Ein, Eout, _r = lump_transient(T_SOAK_K, T_SOAK_K, 0.0, RHO_SOAK, NOSE, C_FWD, UA_FWD, P_FILM_FWD_W, 0.0,
                                           600.0, static=True)
    ok(abs(C_FWD * (T1 - T_SOAK_K) - (Ein - Eout)) < 1e-6 * max(Ein, 1.0), "the forward lump does not conserve energy")
    ok(abs(WARMUP_FWD["t"] - env26e.WARMUP_TARGET_MIN * 60.0) <= 10.0 and abs(WARMUP_FWD["T_end"] - T_SET_C) < 0.5,
       "forward warm-up misses its window")
    ok(close(MH["E_total"], MH["E_climb"] + MH["E_station"] + MH["E_desc"]), "heater energy does not add")
    ok(abs(sum(b["E_station"] for b in MH["by"].values()) - MH["E_station"]) < 1e-9, "split does not add")
    ok(MH["E_total"] >= 0.0 and MH["t_station"] > 0.0, "cold mission energy not physical")
    ok(mission_heater(CTX_LE, FIELD, 0.0)["E_total"] < MH["E_total"] < mission_heater(CTX_LE, FIELD, env26e.DT_COLD_REV2)["E_total"],
       "mission heater energy does not grow with cold")
    ok(MH["t_station"] <= pd.mission(dT=DT_COLD)["t"] + 1e-9, "the heater lengthens the station")
    ok(abs(EX["total"] - sum(w for _n, w in EX["items"])) < 1e-12, "environmental hotel is not its items")
    ok(T_COLD_HEATED["t"] <= T_COLD_CLEAN["t"] + 1e-9, "the environment lengthens the station")
    ok(T_COLD_HEATED_SILENT["t"] > T_COLD_HEATED["t"] or EX_SILENT["total"] > EX["total"], "silent is not longer unless colder")
    # 4. cluster and tray
    ok(all(r[1]["T_with_C"] >= r[1]["T_free_C"] - 1e-9 for r in CLUSTER_MODE_TABLE), "heater cools a pod")
    ok(pod_case("EMCON-2 NORMAL", _T_c, _V_c, _rho_c)["T_free_C"] > pod_case("EMCON-0 SILENT", _T_c, _V_c, _rho_c)["T_free_C"],
       "servos do not warm the pod")
    ok(abs(body_temp(0.0, 250.0, 17.0, 1.0, "sphere", POD_D, POD_A) - 250.0) < 1e-9, "no dissipation, ambient temperature")
    ok(hold_power(-20.0, 233.15, 17.0, 1.0, "sphere", POD_D, POD_A) > hold_power(-20.0, 243.15, 17.0, 1.0, "sphere", POD_D, POD_A),
       "colder ambient needs more hold power")
    ok(abs(body_temp(hold_power(-20.0, 233.15, 17.0, 1.0, "sphere", POD_D, POD_A), 233.15, 17.0, 1.0, "sphere", POD_D, POD_A)
           - (T_REF_K - 20.0)) < 1e-4, "hold power does not hold")
    ok(EX_SILENT["tray"]["T_air_noheater_C"] <= EX["tray"]["T_air_noheater_C"] + 1e-9, "silent bay warmer than EMCON-2")
    ok(CLASS_T_MIN_C == env26e.GIMBAL_T_MIN_C and P_HEATER_GIMBAL_W > 0.0, "cluster heater constants")
    ok(abs(pd26e.MAST_GIMBAL_N * P_HEATER_GIMBAL_W + P_HEATER_DOM_W - pd.P_CLUSTER_HEATERS_W) < 1e-12, "heater ratings do not add to pd's 12 W")
    # 5. hot
    ok(T_NOSE_AIR_HOT_ON_C > T_NOSE_AIR_HOT_OFF_C > T_AMB_MAX_C, "sun and core do not warm the bay in order")
    ok(shell_hot(T_AMB_MAX_C, 0.0, RHO_SL_HOT, NOSE, 0.0, True, alpha=0.0)[0] - T_AMB_MAX_C < 1e-6, "no sun, no internal load: ambient")
    ok(T_NOSE_AIR_SURGE_C > T_NOSE_AIR_HOT_FLIGHT_C, "surge cooler than EMCON-2")
    ok(R_SINK_REQ_SURGE_K_W < R_SINK_REQ_FLIGHT_K_W or Q_BAY_SURGE_W <= Q_BAY_HOT_FLIGHT_W, "sink requirement ordering")
    ok(all(v[1] >= v[0] - 1e-9 and v[1] >= v[2] - 1e-9 for v in HOT_MISSION.values()), "peak is the peak")
    ok(Q_BAY_SURGE_W > Q_BAY_HOT_FLIGHT_W > Q_BAY_DESIGN_W >= Q_BAY_SILENT_W, "bay heat ordering")
    # 6. icing
    ok(env26e.icing_rates(h_alt=STATION_ALT, V=V_ICE, lwc=0.0)["m_total"] == 0.0, "no water, no ice")
    ok(IC_M_TOTAL_IM > IC_M_TOTAL > 0.0, "intermittent maximum accretes faster")
    ok(abs(IC_M_TOTAL * 5 * 60 * (env26e.ICE_EXPOSURE_MIN / 5.0) - M_ICE_EXPOSURE) < 1e-12, "ice mass not linear in exposure")
    ok(M_ICE_EXPOSURE > 0.0 and T_ICE_EXPOSURE > 0.0, "ice exposure")
    ok(IC_FULL["Vs_iced"] > IC_FULL["Vs_clean"] and IC_FULL["P"] > IC_FULL["P_clean"], "ice does not raise stall speed and power")
    ic0 = iced_cruise_le(0.0, 0.0, HOTEL_ICING)
    ok(abs(ic0["V"] - ic0["V_clean"]) < 0.06 and abs(ic0["P"] - ic0["P_clean"]) / ic0["P_clean"] < 1e-3,
       "zero penalty does not reduce to layer 1's cruise point")
    ok(T_ICED_H < T_CLEAN_ICING_DAY_H, "icing does not shorten the station")
    ok(T_TO_FULL_PENALTY_S > 0.0 and PENALTY_FRAC <= 1.0, "penalty fraction")
    ok(P_ANTI_ICE_DRY_W > P_ANTI_ICE_W > 0.5 * pd.P_CRUISE_W, "anti-ice is not out of reach")
    ok(PITOT_LE["P_dry"] > PITOT_LE["P_running_wet"] > 0.0, "pitot ordering")
    ok(sd.N_ULT_POS * sd.M_PYLON * G0 == sd.P_PYLON_V_ULT and DP_PYLON_ICE > 0.0, "pylon ice delta sign")
    ok(R_ENV_7 in OPERATING_LIMITS and R_ENV7_BAND_C == (R_ENV_7["t_hi_c"], R_ENV_7["t_lo_c"]), "R-ENV-7 exported")
    ok(icing_limit_applies(T_ICE_C, True) and not icing_limit_applies(T_ICE_C, False)
       and not icing_limit_applies(R_ENV_7["t_hi_c"] + 1.0, True), "R-ENV-7 band logic")
    ok(DT_ICE_WINDOW[1] < DT_ICE_WINDOW[0], "icing window ordering")
    # 7. corners: every corner at or below layer 1's clear-air figure at that corner
    for r in CORNER_ROWS:
        ok(r["t_env"] <= r["t0"] + 1e-9, f"corner above layer 1's clear-air figure: {r['label']}")
        ok(r["t_env"] > 0.0, f"corner without a station: {r['label']}")
    ok(close(CORNER_ROWS[0]["t0"], pd.T_ONSTATION, 1e-9), "the design corner is not layer 1's on-station figure")
    ok(close(CORNER_ROWS[2]["t0"], pd.MISSION_MTN["t"], 1e-9) and close(CORNER_ROWS[4]["t0"], pd.MISSION_HOT["t"], 1e-9),
       "mountain / hot-and-high corners are not layer 1's rows")
    ok(WORST_CORNER in CORNER_ENVELOPE, "worst corner taken over the sensitivity")
    # 8. mass, delta, requirements, bookkeeping
    ok(close(M_HEATER_ROW_LE, sum(m for _n, m, _b in ENV_MASS_ROWS)) and M_HEATER_ROW_LE > 0.0, "heater row")
    ok(close(M_HEATER_ROW_DELTA, M_HEATER_ROW_LE - HEATER_ROW_PD[1]), "heater row delta")
    ok(close(HEATER_ROW_PD[1], M_HEATER_ROW_26E, 1e-9), "pd's heater row is not the parent's heater row")
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(len(REQUIREMENT_IDS) == len(set(REQUIREMENT_IDS)), "requirement ids unique")
    ok(all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "every requirement carries a number")
    ok(len(ASSUMPTIONS) >= 8 and len(PARENT_API_FINDINGS) >= 4, "assumptions and findings listed")
    ok(T_POD_HOT_C == T_NOSE_AIR_HOT_OFF_C and math.isfinite(T_CLUSTER_MIN_C), "exports")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("the nose bay is a cone of the pod's equivalent diameter over the keel-bulkhead length; air node separate from the main bay",
     "sd's finding puts a bulkhead at the well's aft face; `loft` draws the real nose, a blunt ogive has more shell area"),
    ("forward module: one layer, S rows by one column per string on the parent's pitch; foam = the main module's; capacity by cell count",
     "pd's assumption that the module is built at the main module's cell fraction; `install` builds it"),
    ("equal strings: current shares 18/22 and 4/22; the forward module's resistance on the parent's interconnect ratio",
     "no string-level data; the bay's long leads would move the split slightly"),
    ("cold cell resistance x1.8 at +5 C and the film/foam/film coefficients of the parent's network",
     "the parent's own ASSUMED figures, carried unchanged; R-PD-CELL / R-ENV-LE-2 measure"),
    ("SDR core class floor -40 C (+5 K margin) and a case limit of 85 C; converter 0.92; PAs bounded into the tray on the hot day",
     "the core, converter and PAs are not selected; `pay`/`install` replace; no radiated power is credited (D7)"),
    ("the ram-air duct of the core is dampered shut in the cold and the core is not powered in the sun on the ground",
     "requirements R-ENV-LE-4, to `install`/`ops`; the model credits the core's heat to the bay air only with the duct shut"),
    ("mast-gimbal pod as a 70 mm sphere, DOM as a 120 x 80 mm cylinder; receive chains split evenly over the pods; PA heat not credited to the pods",
     "F.7A states masses and heater ratings, not layouts; the pod class floor is the parent's gimbal class, not F.7A's"),
    ("cluster heater rating 5 W per pod, 2 W DOM, threshold -20 C",
     "F.7A, read back from pd.P_CLUSTER_HEATERS_W with the DOM's 2 W stated inline"),
    ("ice mass distribution on a pylon: the masts' ice as a point mass at mid-length for the slew inertia",
     "an accretion code would place it; the load delta is a few percent either way"),
    ("cloud fraction: none stated for 1,000 m AGL", "the parent's 3.7 km reading is carried only as a reference, no hours depend on it"),
    ("the SDR tray film area is the box's faces (180 x 120 x 60 mm)", "pd's enclosure note; `loft` places the box"),
]


def main():
    cold_report()
    cluster_report()
    hot_report()
    icing_report()
    corners_report()
    delta_report()
    requirements_report()
    parent_api_report()
    upstream_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    print()
    _hr()
    print("NOT IN THIS LAYER — the next ones")
    _hr()
    for x in ("the SDR tray's heat sink, duct and damper (install); the nose bus and heaters' supply (sys)",
              "a conjugate heat-transfer solution of the nose bay, or an ice-accretion code (the shapes, the propeller)",
              "the cell's electrochemistry at +5 C: capacity, resistance, plating on charge (R-PD-CELL)",
              "the ground sequence the requirements imply: umbilical, shade, damper, launch power-on (ops)",
              "the heater controller and its thresholds as software (fcs); the payload's own thermal acceptance (the integrator's)"):
        say("- " + x)


if __name__ == "__main__":
    main()
