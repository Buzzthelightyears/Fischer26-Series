#!/usr/bin/env python3
"""
sim26e.py — Fischer 26E flight model for ArduPilot SITL (JSON backend)
=====================================================================

Run ArduPlane SITL with `--model JSON:127.0.0.1`; this process answers on UDP
9002 (ArduPilot's JSON SITL protocol, libraries/SITL/examples/JSON/readme.md).
Pure Python 3 standard library.

The aircraft is `out/ardupilot/fischer26e_model.json`, written by
`fischer26e_ardu.py` from the package: rigid-body 6-DOF with the full inertia
tensor (Ixz included), the stability and control derivatives `dyn` publishes
about the design cruise (linear up to the stall), `prop`'s thrust (actuator
disc calibrated to prop's static thrust and cruise BEMT efficiency) on `pd`'s
wide-open-throttle shaft-power table, the electrical chain at prop's cruise
motor x ESC efficiency plus layer 1's hotel load, second-order rate-limited
servos (`sys`'s class figures), `ops`'s 3.00 m rail and `rec`'s reefed canopy.

Modes: RAIL (at rest on the launcher, 10 deg up) -> launched when the file
`launch.trigger` appears in the working directory -> FLIGHT -> CANOPY when the
parachute output (SERVO7) goes above 1200 us -> LANDED. A ground strike in
FLIGHT is logged as CRASH.

What it is not: no structural modes, no post-stall aerodynamics beyond a lift
break, no ground effect, no propwash on the tail (dyn's A-39 case), no wind
other than an optional constant wind and Dryden turbulence with MIL-HDBK-1797's
height-dependent intensities and scale lengths (each axis first-order shaped:
the spectrum's break is right, its high-frequency roll-off on v and w is not).
Truth is logged to `sim26e_truth.csv` every 0.1 s of simulated time.

Usage: python3 sim26e.py MODEL.json [--wind N,E,D] [--turb SIGMA] [--seed S]
"""
import json
import math
import os
import random
import socket
import struct
import sys

G = 9.80665
R_AIR = 287.05287
RHO0 = 1.225


def isa(h):
    """ISA troposphere: (rho, T). h metres MSL."""
    T = 288.15 - 0.0065 * h
    p = 101325.0 * (T / 288.15) ** 5.255877
    return p / (R_AIR * T), T


def qmul(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)


def qnorm(q):
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def rot(q):
    """Body -> NED rotation matrix of quaternion q = (w, x, y, z)."""
    w, x, y, z = q
    return ((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)),
            (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)),
            (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)))


def mv(R, v):
    return tuple(R[i][0] * v[0] + R[i][1] * v[1] + R[i][2] * v[2] for i in range(3))


def mtv(R, v):
    return tuple(R[0][i] * v[0] + R[1][i] * v[1] + R[2][i] * v[2] for i in range(3))


def euler_q(roll, pitch, yaw):
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    return (cr * cp * cy + sr * sp * sy, sr * cp * cy - cr * sp * sy,
            cr * sp * cy + sr * cp * sy, cr * cp * sy - sr * sp * cy)


def q_euler(q):
    w, x, y, z = q
    roll = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (w * y - z * x))))
    yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
    return roll, pitch, yaw


class Servo:
    """Second-order servo with a rate limit, state in surface radians."""

    def __init__(self, wn, zeta, rate_max):
        self.wn, self.z, self.rmax = wn, zeta, rate_max
        self.x, self.v = 0.0, 0.0

    def step(self, cmd, dt):
        acc = self.wn * self.wn * (cmd - self.x) - 2 * self.z * self.wn * self.v
        self.v += acc * dt
        self.v = max(-self.rmax, min(self.rmax, self.v))
        self.x += self.v * dt
        return self.x


FT = 0.3048


def dryden_scales(h_agl_m, sigma_w_hi, L_hi_m):
    """MIL-HDBK-1797 (MIL-F-8785C) Dryden intensities and scale lengths against
    height. Below 1,000 ft AGL the low-altitude model: sigma_w = 0.1 W20 (the
    moderate sigma passed in), sigma_u = sigma_v = sigma_w / (0.177 + 0.000823 h)^0.4,
    L_w = h, L_u = L_v = h / (0.177 + 0.000823 h)^1.2 (h in ft, floored at the
    model's 10 ft). Above 2,000 ft isotropic at sigma_w_hi and L_hi; linear between.
    Returns (sigma_horizontal, sigma_vertical, L_horizontal, L_vertical) in m/s, m."""
    h = max(10.0, h_agl_m / FT)
    def low(hf):
        k = 0.177 + 0.000823 * hf
        return sigma_w_hi / k ** 0.4, sigma_w_hi, hf / k ** 1.2 * FT, hf * FT
    if h <= 1000.0:
        return low(h)
    if h >= 2000.0:
        return sigma_w_hi, sigma_w_hi, L_hi_m, L_hi_m
    f = (h - 1000.0) / 1000.0
    lo = low(1000.0)
    hi = (sigma_w_hi, sigma_w_hi, L_hi_m, L_hi_m)
    return tuple(lo[i] + f * (hi[i] - lo[i]) for i in range(4))


class Aircraft:
    def __init__(self, m, wind=(0.0, 0.0, 0.0), turb=0.0, seed=1):
        self.m = m
        self.wind = wind
        self.turb = turb
        self.rng = random.Random(seed)
        s = m["surfaces"]
        wn = 2 * math.pi * s["bw_hz"]
        self.sa = Servo(wn, s["zeta"], s["rate_max"]["a"])
        self.se = Servo(wn, s["zeta"], s["rate_max"]["e"])
        self.sr = Servo(wn, s["zeta"], s["rate_max"]["r"])
        self.reset()

    def reset(self):
        m = self.m
        self.t = 0.0
        self.mode = "RAIL"
        self.pos = (0.0, 0.0, 0.0)
        self.vel = (0.0, 0.0, 0.0)
        self.q = euler_q(0.0, math.radians(m["rail"]["elev_deg"]), 0.0)
        self.w = (0.0, 0.0, 0.0)
        self.s_rail = 0.0
        self.v_rail = 0.0
        self.P_shaft = 0.0
        self.thrust = 0.0
        self.Ah = 0.0
        self.alpha_prev = None
        self.alpha_dot = 0.0
        self.chute_t = None
        self.gust = [0.0, 0.0, 0.0]
        self.acc_ned = (0.0, 0.0, 0.0)
        self.v_batt = m["elec"]["v_max"]
        self.i_batt = 0.0
        self.last = {}
        self.sa.x = self.sa.v = self.se.x = self.se.v = self.sr.x = self.sr.v = 0.0

    # ── propulsion
    def p_avail(self, rho):
        tab = self.m["prop"]["shaft_wot"]
        if rho <= tab[0][0]:
            return tab[0][1]
        if rho >= tab[-1][0]:
            return tab[-1][1]
        for (r0, p0), (r1, p1) in zip(tab, tab[1:]):
            if r0 <= rho <= r1:
                return p0 + (p1 - p0) * (rho - r0) / (r1 - r0)
        return tab[-1][1]

    def thrust_for(self, P, V, rho):
        pr = self.m["prop"]
        if P <= 0:
            return 0.0
        A = math.pi * (pr["D"] / 2) ** 2
        f = max(0.0, min(1.0, V / pr["V_cruise"]))
        eta = pr["eta_x_static"] + (pr["eta_x_cruise"] - pr["eta_x_static"]) * f
        Pu = eta * P
        V = max(V, 0.0)
        T = (Pu ** (2 / 3)) * (2 * rho * A) ** (1 / 3)        # static start
        for _ in range(30):                                    # Pu = T (V + v_i)
            vi = -V / 2 + math.sqrt(V * V / 4 + T / (2 * rho * A))
            T_new = Pu / (V + vi)
            if abs(T_new - T) < 1e-6:
                T = T_new
                break
            T = 0.5 * (T + T_new)
        return T

    # ── one step
    def step(self, pwm, dt, launch):
        m = self.m
        Rb = rot(self.q)
        h_msl = m["field_elev"] - self.pos[2]
        rho, _T = isa(h_msl)
        mass = m["mass"]

        def u(ch):
            return max(-1.0, min(1.0, (pwm[ch] - 1500) / 500.0))

        s = m["surfaces"]
        da = self.sa.step(0.5 * (u(0) + u(4)) * s["da_max"], dt)
        de_cmd = -u(1) * s["de_max"]                            # ArduPlane + = nose up = TE up (dyn de < 0)
        de = self.se.step(de_cmd, dt)
        dr = self.sr.step(0.5 * (u(3) + u(5)) * s["dr_max"], dt)
        thr = max(0.0, min(1.0, (pwm[2] - 1000) / 1000.0))
        chute_cmd = pwm[6] > 1200

        # wind and turbulence (first-order shaping, ASSUMED, optional)
        if self.turb > 0 and self.mode in ("FLIGHT", "CANOPY"):
            V = max(5.0, math.sqrt(sum(c * c for c in self.vel)))
            sig_h, sig_w, L_h, L_w = dryden_scales(-self.pos[2], self.turb, m["turb"]["L"])
            g_new = []
            for i, (sg, L) in enumerate(((sig_h, L_h), (sig_h, L_h), (sig_w, L_w))):
                a = math.exp(-V * dt / L)
                g_new.append(a * self.gust[i] + sg * math.sqrt(1 - a * a) * self.rng.gauss(0, 1))
            self.gust = g_new
        wind = tuple(self.wind[i] + self.gust[i] for i in range(3))
        v_air_ned = tuple(self.vel[i] - wind[i] for i in range(3))
        ub, vb, wb = mtv(Rb, v_air_ned)
        Va = math.sqrt(ub * ub + vb * vb + wb * wb)

        # thrust (first-order lag on power)
        P_cmd = thr * self.p_avail(rho)
        if self.mode in ("CANOPY", "LANDED") or (self.chute_t is not None):
            P_cmd = 0.0
        tau = m["prop"]["tau_thrust"]
        self.P_shaft += (P_cmd - self.P_shaft) * min(1.0, dt / tau)
        self.thrust = self.thrust_for(self.P_shaft, max(ub, 0.0), rho)

        # electrical
        el = m["elec"]
        P_el = self.P_shaft / el["eta_drive"] + el["hotel_w"]
        soc = max(0.0, 1.0 - self.Ah / el["capacity_ah"])
        v_ocv = el["v_nom"] * 3.0 / 3.6 + (el["v_max"] - el["v_nom"] * 3.0 / 3.6) * soc   # 3.0..4.2 V/cell, ASSUMED linear
        I = P_el / max(v_ocv, 1.0)
        for _ in range(3):
            I = P_el / max(v_ocv - I * el["r_pack"], 1.0)
        self.v_batt = v_ocv - I * el["r_pack"]
        self.i_batt = I
        self.Ah += I * dt / 3600.0

        F = [0.0, 0.0, 0.0]          # body forces excluding gravity
        Mo = [0.0, 0.0, 0.0]
        alpha = beta = 0.0
        if Va > 1.0:
            alpha = math.atan2(wb, ub)
            beta = math.asin(max(-1.0, min(1.0, vb / Va)))
            if self.alpha_prev is not None:
                self.alpha_dot += ((alpha - self.alpha_prev) / dt - self.alpha_dot) * min(1.0, dt / 0.05)
            self.alpha_prev = alpha
            qbar = 0.5 * rho * Va * Va
            S, b, c = m["S"], m["b"], m["c"]
            p, q, r = self.w
            ph, qh, rh = p * b / (2 * Va), q * c / (2 * Va), r * b / (2 * Va)
            adh = self.alpha_dot * c / (2 * Va)
            lg, lt, tr = m["long"], m["lat"], m["trim"]
            da_ = alpha - tr["alpha_body"]
            dde = de - tr["de"]
            CL = tr["CL"] + lg["CL_a"] * da_ + lg["CL_q"] * qh + lg["CL_ad"] * adh + lg["CL_de"] * dde
            CDx = 0.0
            if CL > m["CLmax"]:                                 # lift break: hold, then fall
                over = (CL - m["CLmax"]) / lg["CL_a"]          # rad past the stall
                CL = m["CLmax"] * max(0.6, 1.0 - 2.0 * over)
                CDx = 1.2 * math.sin(min(over, 0.6)) ** 2
            CD = lg["CD0"] + lg["k"] * CL * CL + CDx
            Cm = lg["Cm_a"] * da_ + lg["Cm_q"] * qh + lg["Cm_ad"] * adh + lg["Cm_de"] * dde
            CY = lt["Cy_b"] * beta + lt["Cy_p"] * ph + lt["Cy_r"] * rh + lt["Cy_dr"] * dr
            Cl = lt["Cl_b"] * beta + lt["Cl_p"] * ph + lt["Cl_r"] * rh + lt["Cl_da"] * da + lt["Cl_dr"] * dr
            Cn = lt["Cn_b"] * beta + lt["Cn_p"] * ph + lt["Cn_r"] * rh + lt["Cn_da"] * da + lt["Cn_dr"] * dr
            L_, D_ = qbar * S * CL, qbar * S * CD
            ca, sa_ = math.cos(alpha), math.sin(alpha)
            F[0] += -D_ * ca + L_ * sa_
            F[1] += qbar * S * CY
            F[2] += -D_ * sa_ - L_ * ca
            Mo[0] += qbar * S * b * Cl
            Mo[1] += qbar * S * c * Cm
            Mo[2] += qbar * S * b * Cn
            self.last = dict(alpha=alpha, beta=beta, CL=CL, Va=Va, qbar=qbar)
        F[0] += self.thrust
        Mo[1] += self.thrust * m["prop"]["dz_thrust"]

        # canopy
        if chute_cmd and self.chute_t is None and self.mode == "FLIGHT":
            self.chute_t = self.t
            self.mode = "CANOPY"
        if self.mode == "CANOPY":
            cp = m["canopy"]
            te = self.t - self.chute_t
            cds = cp["stage_CDS"][0]
            for k, ts in enumerate(cp["stage_t"]):
                if te >= ts:
                    cds = cp["stage_CDS"][k]
            Vn = math.sqrt(sum(c * c for c in v_air_ned))
            if Vn > 0.1:
                Dc = 0.5 * rho * Vn * Vn * cds
                Fb = mtv(Rb, tuple(-Dc * v_air_ned[i] / Vn for i in range(3)))
                for i in range(3):
                    F[i] += Fb[i]
            # hang under the canopy: roll/pitch spring and strong rate damping (ASSUMED, not an analysis)
            rl, pt, _y = q_euler(self.q)
            Mo[0] += -40.0 * rl - 60.0 * self.w[0]
            Mo[1] += -40.0 * pt - 60.0 * self.w[1]
            Mo[2] += -30.0 * self.w[2]

        g_ned = (0.0, 0.0, G)
        if self.mode == "RAIL":
            if launch:
                rm = m["rail"]
                ptm = rm["peak_to_mean"]
                beta_r = 2.0 * (1.0 - 1.0 / ptm)
                a_pk = rm["a_mean"] / (1.0 - beta_r / 2.0)
                a = a_pk * (1.0 - beta_r * self.s_rail / rm["stroke"])
                self.v_rail += a * dt
                self.s_rail += self.v_rail * dt
                d = mv(Rb, (1.0, 0.0, 0.0))
                acc = tuple(a * d[i] for i in range(3))
                self.vel = tuple(self.v_rail * d[i] for i in range(3))
                self.pos = tuple(self.s_rail * d[i] for i in range(3))
                if self.s_rail >= rm["stroke"]:
                    self.mode = "FLIGHT"
            else:
                acc = (0.0, 0.0, 0.0)
            self.acc_ned = acc
        elif self.mode == "LANDED":
            self.acc_ned = (0.0, 0.0, 0.0)
            self.vel = (0.0, 0.0, 0.0)
            self.w = (0.0, 0.0, 0.0)
        else:
            Fn = mv(Rb, tuple(F))
            acc = tuple(Fn[i] / mass + g_ned[i] for i in range(3))
            self.vel = tuple(self.vel[i] + acc[i] * dt for i in range(3))
            self.pos = tuple(self.pos[i] + self.vel[i] * dt for i in range(3))
            self.acc_ned = acc
            # rotational dynamics with Ixz
            I = m["inertia"]
            Ixx, Iyy, Izz, Ixz = I["Ixx"], I["Iyy"], I["Izz"], I["Ixz"]
            p, q, r = self.w
            Lm = Mo[0] - (Izz - Iyy) * q * r + Ixz * p * q
            Mm = Mo[1] - (Ixx - Izz) * p * r - Ixz * (p * p - r * r)
            Nm = Mo[2] - (Iyy - Ixx) * p * q - Ixz * q * r
            det = Ixx * Izz - Ixz * Ixz
            pd_ = (Izz * Lm + Ixz * Nm) / det
            rd_ = (Ixz * Lm + Ixx * Nm) / det
            qd_ = Mm / Iyy
            self.w = (p + pd_ * dt, q + qd_ * dt, r + rd_ * dt)
            wq = (0.0,) + tuple(self.w)
            dq = qmul(self.q, wq)
            self.q = qnorm(tuple(self.q[i] + 0.5 * dq[i] * dt for i in range(4)))
            if self.pos[2] > 0.0 and self.t > 1.0:
                vd = self.vel[2]
                self.mode = "LANDED" if self.mode == "CANOPY" else "CRASH"
                self.touchdown_v = vd
                self.pos = (self.pos[0], self.pos[1], 0.0)
                self.vel = (0.0, 0.0, 0.0)
                self.w = (0.0, 0.0, 0.0)
        if self.mode == "CRASH":
            self.vel = (0.0, 0.0, 0.0)
            self.w = (0.0, 0.0, 0.0)
            self.acc_ned = (0.0, 0.0, 0.0)
        self.t += dt
        self.thr, self.da, self.de, self.dr = thr, da, de, dr
        self.P_el = P_el

    def specific_force(self):
        Rb = rot(self.q)
        a = tuple(self.acc_ned[i] - (0.0, 0.0, G)[i] for i in range(3))
        return mtv(Rb, a)

    def tas(self):
        if not self.last:
            return 0.0
        return self.last["Va"] if self.mode in ("FLIGHT", "CANOPY") else \
            (self.v_rail if self.mode == "RAIL" else 0.0)

    def eas(self):
        if not self.last:
            return 0.0
        rho, _ = isa(self.m["field_elev"] - self.pos[2])
        return self.last["Va"] * math.sqrt(rho / RHO0) if self.mode in ("FLIGHT", "CANOPY") else \
            (self.v_rail if self.mode == "RAIL" else 0.0)


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    model = json.load(open(args[0]))
    wind, turb, seed = (0.0, 0.0, 0.0), 0.0, 1
    for i, a in enumerate(args):
        if a == "--wind":
            wind = tuple(float(x) for x in args[i + 1].split(","))
        if a == "--turb":
            turb = float(args[i + 1])
        if a == "--seed":
            seed = int(args[i + 1])
    ac = Aircraft(model, wind, turb, seed)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", 9002))
    sock.settimeout(0.1)
    log = open("sim26e_truth.csv", "w")
    log.write("t,mode,n,e,d,eas,tas,alpha_deg,beta_deg,roll_deg,pitch_deg,yaw_deg,p,q,r,"
              "da_deg,de_deg,dr_deg,thr,thrust_N,P_el_W,v_batt,Ah\n")
    last_frame, next_log = -1, 0.0
    fmt16 = "<HHI16H"
    while True:
        try:
            data, addr = sock.recvfrom(1024)
        except socket.timeout:
            continue
        if len(data) < struct.calcsize(fmt16):
            continue
        magic, rate, frame, *pwm = struct.unpack(fmt16, data[:struct.calcsize(fmt16)])
        if magic != 18458:
            continue
        if frame < last_frame:
            ac.reset()
            next_log = 0.0
        if frame == last_frame:
            continue
        last_frame = frame
        dt = 1.0 / max(rate, 50)
        ac.step(pwm, dt, os.path.exists("launch.trigger"))
        roll, pitch, yaw = q_euler(ac.q)
        out = {
            "timestamp": ac.t,
            "imu": {"gyro": list(ac.w), "accel_body": list(ac.specific_force())},
            "position": list(ac.pos),
            "quaternion": list(ac.q),
            "velocity": list(ac.vel),
            # ArduPilot SITL (Plane-4.7.1) feeds this field to its airspeed sensor model as TRUE
            # airspeed and divides by EAS2TAS itself (AP_HAL_SITL/sitl_airspeed.cpp); sending EAS
            # made the autopilot read EAS/EAS2TAS and fly 20% fast at 3,700 m AMSL.
            "airspeed": ac.tas(),
            "battery": {"voltage": ac.v_batt, "current": ac.i_batt},
        }
        sock.sendto(("\n" + json.dumps(out) + "\n").encode(), addr)
        if ac.t >= next_log:
            next_log += 0.1
            tas = ac.last.get("Va", 0.0)
            log.write(f"{ac.t:.2f},{ac.mode},{ac.pos[0]:.2f},{ac.pos[1]:.2f},{ac.pos[2]:.2f},{ac.eas():.3f},"
                      f"{tas:.3f},{math.degrees(ac.last.get('alpha', 0)):.3f},{math.degrees(ac.last.get('beta', 0)):.3f},"
                      f"{math.degrees(roll):.2f},{math.degrees(pitch):.2f},{math.degrees(yaw):.2f},"
                      f"{ac.w[0]:.4f},{ac.w[1]:.4f},{ac.w[2]:.4f},{math.degrees(ac.da):.2f},"
                      f"{math.degrees(ac.de):.2f},{math.degrees(ac.dr):.2f},{ac.thr:.3f},{ac.thrust:.1f},"
                      f"{ac.P_el:.1f},{ac.v_batt:.2f},{ac.Ah:.3f}\n")
            log.flush()


if __name__ == "__main__":
    main()
