# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Loopback simulation of the 26E-LE mesh router (rev 10b). Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.

Pure Python, no radio, no timing model of a real mesh: the ground station sends a signed heartbeat once per second on each link that is
up in the scenario, peers send position at 5 Hz, and the router's supervise() state is sampled every 0.5 s. It exercises the router logic
(timers, replay, rate limit) against outage shapes, including the encyclopedia's quoted 5 to 30 s mesh reconvergence (a CITED claim; D7:
nothing here derives range, rate or latency from it). Run: python3 -I -W ignore mesh_sim.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MAVLINK20", "1")
import mesh_router_ref as r  # noqa: E402
from pymavlink.dialects.v20 import common as m  # noqa: E402

KEY = bytes(range(32))
T0 = 1.9e9
DT = 0.5


def _frame(sysid, msg):
    return msg.pack(m.MAVLink(None, srcSystem=sysid, srcComponent=1))


def hb(sysid):
    return _frame(sysid, m.MAVLink_heartbeat_message(6, 8, 0, 0, 4, 3))


def gpi(sysid):
    return _frame(sysid, m.MAVLink_global_position_int_message(1000, 500000000, 300000000, 100000, 50000, 3000, 4000, -100, 9000))


def run(duration_s, mesh_up, direct_up, replay_during=None, peers=(20, 21)):
    """mesh_up(t), direct_up(t): bool for time t (s since start). replay_during: (t0, t1) window in which an old heartbeat is replayed on link 0.
    Returns dict: states (list of (t, state)), first (dict state -> first time), fwd_adsb (count), drops (router drop counters)."""
    clock = [T0]
    rt = r.MeshRouter(KEY, own_sysid=40, clock=lambda: clock[0])
    seq = {0: 0, 1: 0}
    old_hb = None
    states, first, fwd = [], {}, 0
    n = int(duration_s / DT)
    for i in range(n + 1):
        t = i * DT
        clock[0] = T0 + t
        now = clock[0]
        for link, up in ((0, mesh_up(t)), (1, direct_up(t))):
            if up and abs(t - round(t)) < 1e-9:                    # one ground heartbeat per second
                seq[link] += 1
                f = r.sign_frame(hb(255), KEY, link, r.ts_now(now) + seq[link])
                if link == 0 and old_hb is None:
                    old_hb = f
                rt.handle(link, f, now)
        if mesh_up(t):                                              # peers send at 5 Hz over the mesh
            for k in range(5 if abs(t - round(t)) < 1e-9 else 0):
                for p in peers:
                    seq[0] += 1
                    out = rt.handle(0, r.sign_frame(gpi(p), KEY, 0, r.ts_now(now) + seq[0]), now + k * 0.2)
                    fwd += len(out)
        if replay_during and replay_during[0] <= t < replay_during[1] and old_hb:
            rt.handle(0, old_hb, now)
        s = rt.supervise(now)
        states.append((t, s))
        first.setdefault(s, t)
    return {"states": states, "first": first, "fwd_adsb": fwd, "drops": rt.drops}


SCENARIOS = {
    "A mesh reconverges in 25 s, 915 MHz link up": dict(duration_s=60, mesh_up=lambda t: not 10 <= t < 35, direct_up=lambda t: True),
    "B mesh reconverges in 30 s, 915 MHz also out": dict(duration_s=90, mesh_up=lambda t: not 10 <= t < 40, direct_up=lambda t: not 10 <= t < 40),
    "C both links out for 60 s": dict(duration_s=100, mesh_up=lambda t: not 10 <= t < 70, direct_up=lambda t: not 10 <= t < 70),
    "D mesh out 20 s, old heartbeat replayed meanwhile": dict(duration_s=80, mesh_up=lambda t: not 10 <= t < 30, direct_up=lambda t: not 10 <= t < 30,
                                                           replay_during=(12, 28)),
}

if __name__ == "__main__":
    print("Mesh router loopback simulation (ASSUMED timers: mesh loss %.0f s, both loss %.0f s)" % (r.MESH_LOSS_S, r.BOTH_LOSS_S))
    for name, kw in SCENARIOS.items():
        o = run(**kw)
        print("\n%s" % name)
        print("  first time in each state (s):", {k: v for k, v in o["first"].items()})
        print("  peer positions forwarded as ADSB_VEHICLE:", o["fwd_adsb"], " drops:", {k: v for k, v in o["drops"].items() if v})
