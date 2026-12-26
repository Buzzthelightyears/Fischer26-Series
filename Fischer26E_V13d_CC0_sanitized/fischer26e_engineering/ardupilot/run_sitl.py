#!/usr/bin/env python3
"""
run_sitl.py — fly the Fischer 26E parameter file in ArduPlane SITL
=================================================================

Starts `sim26e.py` (the 26E flight model) and an ArduPlane SITL binary on the
JSON backend, loads ArduPilot's stock SITL plane defaults, the 26E SITL overlay
and `fischer26e.param`, checks that every parameter in the file took its value,
uploads a mission, arms in AUTO, fires the rail and logs telemetry until the
aircraft is down under its canopy (or crashes, or times out). Then prints a
verdict table.

Needs: an ArduPlane SITL build (`./waf configure --board sitl && ./waf plane`
in an ArduPilot checkout at tag Plane-4.7.1) and pymavlink (`pip install
pymavlink`). Not part of the package's stdlib build: this is the test bench.

Usage:
  python3 run_sitl.py --ardupilot PATH_TO_ARDUPILOT_CHECKOUT [--mission check|sortie]
                      [--speedup N] [--wind N,E,D] [--turb SIGMA] [--seed S] [--out DIR]
"""
import argparse
import csv
import json
import math
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
GEN = os.path.join(PKG, "out", "ardupilot")


def parse_param_file(path):
    vals = {}
    for line in open(path):
        line = line.split("#")[0].strip()
        if not line:
            continue
        name, val = line.split(",")[:2]
        vals[name.strip()] = float(val)
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ardupilot", required=True)
    ap.add_argument("--mission", default="check", choices=("check", "sortie"))
    ap.add_argument("--speedup", type=float, default=8.0)
    ap.add_argument("--wind", default="0,0,0")
    ap.add_argument("--turb", type=float, default=0.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(PKG, "out", "sitl_run"))
    ap.add_argument("--timeout", type=float, default=4.0 * 3600, help="simulated seconds")
    a = ap.parse_args()
    from pymavlink import mavutil, mavwp

    run = os.path.abspath(a.out)
    if os.path.isdir(run):
        shutil.rmtree(run)
    os.makedirs(os.path.join(run, "scripts"))
    for f in ("fischer26e_recovery.lua", "fischer26e_icing.lua"):
        shutil.copy(os.path.join(GEN, f), os.path.join(run, "scripts", f))
    binary = os.path.join(a.ardupilot, "build", "sitl", "bin", "arduplane")
    defaults = ",".join([os.path.join(a.ardupilot, "Tools", "autotest", "models", "plane.parm"),
                         os.path.join(GEN, "fischer26e_sitl.parm"),
                         os.path.join(GEN, "fischer26e.param")])
    model = json.load(open(os.path.join(GEN, "fischer26e_model.json")))
    wpfile = os.path.join(GEN, "fischer26e_sitl_check.waypoints" if a.mission == "check"
                          else "fischer26e_sortie.waypoints")
    home_line = open(wpfile).read().splitlines()[1].split("\t")
    home = f"{home_line[8]},{home_line[9]},{model['field_elev']},0"

    sim = subprocess.Popen([sys.executable, os.path.join(HERE, "sim26e.py"),
                            os.path.join(GEN, "fischer26e_model.json"), "--wind", a.wind,
                            "--turb", str(a.turb), "--seed", str(a.seed)],
                           cwd=run, stdout=open(os.path.join(run, "sim.log"), "w"), stderr=subprocess.STDOUT)
    sitl = subprocess.Popen([binary, "--model", "JSON:127.0.0.1", "--speedup", str(a.speedup),
                             "--defaults", defaults, "--home", home, "-I0"],
                            cwd=run, stdout=open(os.path.join(run, "sitl.log"), "w"), stderr=subprocess.STDOUT)
    result = dict(mission=a.mission, wind=a.wind, turb=a.turb, speedup=a.speedup)
    try:
        time.sleep(2.0)
        m = mavutil.mavlink_connection("tcp:127.0.0.1:5760", source_system=255)
        m.wait_heartbeat(timeout=60)
        m.mav.request_data_stream_send(m.target_system, m.target_component,
                                       mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)
        texts = []

        def pump(t=0.5):
            end = time.time() + t
            while time.time() < end:
                msg = m.recv_match(blocking=True, timeout=0.05)
                if msg and msg.get_type() == "STATUSTEXT":
                    texts.append(msg.text)

        # 1. parameter check: every line of fischer26e.param must read back
        want = parse_param_file(os.path.join(GEN, "fischer26e.param"))
        got, missing = {}, []
        for name in want:
            m.mav.param_request_read_send(m.target_system, m.target_component, name.encode(), -1)
            msg = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=3)
            while msg and msg.param_id != name:
                msg = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=3)
            if msg is None:
                missing.append(name)
            else:
                got[name] = msg.param_value
        wrong = {k: (want[k], got[k]) for k in got if abs(got[k] - want[k]) > 1e-3 * max(1.0, abs(want[k]))}
        result["params_total"] = len(want)
        result["params_missing"] = missing
        result["params_wrong"] = wrong
        print(f"params: {len(got)}/{len(want)} read back, {len(missing)} missing, {len(wrong)} differ")
        for k, v in wrong.items():
            print(f"   {k}: file {v[0]} vehicle {v[1]}")

        # 2. mission
        wp = mavwp.MAVWPLoader()
        wp.load(wpfile)
        m.waypoint_clear_all_send()
        m.waypoint_count_send(wp.count())
        sent = 0
        while sent < wp.count():
            req = m.recv_match(type=["MISSION_REQUEST", "MISSION_REQUEST_INT"], blocking=True, timeout=10)
            if req is None:
                raise RuntimeError("mission upload stalled")
            m.mav.send(wp.wp(req.seq))
            sent = max(sent, req.seq + 1)
        m.recv_match(type="MISSION_ACK", blocking=True, timeout=10)

        # 3. wait for a healthy EKF and arm in AUTO
        t0 = time.time()
        armed = False
        while time.time() - t0 < 240 and not armed:
            m.set_mode("AUTO")
            m.mav.command_long_send(m.target_system, m.target_component,
                                    mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0, 1, 0, 0, 0, 0, 0, 0)
            pump(2.0)
            hb = m.recv_match(type="HEARTBEAT", blocking=True, timeout=2)
            armed = bool(hb and hb.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)
        if not armed:
            raise RuntimeError("could not arm: " + " | ".join(texts[-8:]))
        pump(3.0)
        open(os.path.join(run, "launch.trigger"), "w").close()
        print("armed in AUTO, rail fired")

        # 4. fly and log
        tel = open(os.path.join(run, "telemetry.csv"), "w", newline="")
        w = csv.writer(tel)
        w.writerow(["t_boot", "mode", "alt_rel", "eas", "roll", "pitch", "nav_roll", "nav_pitch", "alt_err",
                    "aspd_err", "xtrack", "thr", "volt", "curr", "mah", "wp"])
        st = dict(nav_roll=0, nav_pitch=0, alt_err=0, aspd_err=0, xtrack=0, mah=0, volt=0, curr=0, wp=0,
                  roll=0, pitch=0, alt=0, eas=0, thr=0, mode="")
        last_t, t_sim = 0.0, 0.0
        done = None
        while done is None:
            msg = m.recv_match(blocking=True, timeout=5)
            if msg is None:
                done = "telemetry lost"
                break
            ty = msg.get_type()
            if ty == "STATUSTEXT":
                texts.append(msg.text)
                print("  [AP]", msg.text)
            elif ty == "ATTITUDE":
                st["roll"], st["pitch"] = math.degrees(msg.roll), math.degrees(msg.pitch)
                t_sim = msg.time_boot_ms / 1000.0
            elif ty == "NAV_CONTROLLER_OUTPUT":
                st.update(nav_roll=msg.nav_roll, nav_pitch=msg.nav_pitch, alt_err=msg.alt_error,
                          aspd_err=msg.aspd_error / 100.0, xtrack=msg.xtrack_error)
            elif ty == "VFR_HUD":
                st.update(eas=msg.airspeed, thr=msg.throttle)
            elif ty == "GLOBAL_POSITION_INT":
                st["alt"] = msg.relative_alt / 1000.0
            elif ty == "BATTERY_STATUS":
                st["mah"] = msg.current_consumed
            elif ty == "SYS_STATUS":
                st.update(volt=msg.voltage_battery / 1000.0, curr=msg.current_battery / 100.0)
            elif ty == "MISSION_CURRENT":
                st["wp"] = msg.seq
            elif ty == "HEARTBEAT" and msg.type == mavutil.mavlink.MAV_TYPE_FIXED_WING:
                st["mode"] = mavutil.mode_string_v10(msg)
            if t_sim - last_t >= 0.2:
                last_t = t_sim
                w.writerow([f"{t_sim:.1f}", st["mode"], f"{st['alt']:.1f}", f"{st['eas']:.2f}", f"{st['roll']:.2f}",
                            f"{st['pitch']:.2f}", f"{st['nav_roll']:.2f}", f"{st['nav_pitch']:.2f}",
                            f"{st['alt_err']:.2f}", f"{st['aspd_err']:.2f}", f"{st['xtrack']:.1f}", st["thr"],
                            f"{st['volt']:.2f}", f"{st['curr']:.2f}", st["mah"], st["wp"]])
            # stop when the model says the aircraft is down
            if int(t_sim) % 5 == 0:
                try:
                    last = open(os.path.join(run, "sim26e_truth.csv")).readlines()[-1].split(",")
                    if last[1] in ("LANDED", "CRASH"):
                        pump(2.0)
                        done = last[1]
                except (OSError, IndexError):
                    pass
            if t_sim > a.timeout:
                done = "timeout"
        tel.close()
        result["end"] = done
        result["statustext"] = texts
        print("end:", done)
    finally:
        sitl.terminate()
        sim.terminate()
        try:
            sitl.wait(5)
            sim.wait(5)
        except subprocess.TimeoutExpired:
            sitl.kill()
            sim.kill()
    json.dump(result, open(os.path.join(run, "result.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
