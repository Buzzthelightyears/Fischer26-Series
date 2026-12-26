# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Tests for mesh_router_ref. Run: python3 -I -m unittest toolkit/test_mesh_router_ref.py  (from the package root)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MAVLINK20", "1")
import mesh_router_ref as r  # noqa: E402
from pymavlink.dialects.v20 import common as m  # noqa: E402

KEY = bytes(range(32))
NOW = 1.9e9


def frame(sysid, msg_fn):
    mav = m.MAVLink(None, srcSystem=sysid, srcComponent=1)
    return msg_fn().pack(mav)


def hb(sysid):
    return frame(sysid, lambda: m.MAVLink_heartbeat_message(2, 3, 0, 0, 4, 3))


def gpi(sysid):
    return frame(sysid, lambda: m.MAVLink_global_position_int_message(1000, 500000000, 300000000, 100000, 50000, 3000, 4000, -100, 9000))


def cmd(sysid):
    return frame(sysid, lambda: m.MAVLink_command_long_message(40, 1, 400, 0, 1, 0, 0, 0, 0, 0, 0))


class T(unittest.TestCase):
    def setUp(self):
        self.rt = r.MeshRouter(KEY, own_sysid=40, clock=lambda: NOW)

    def sg(self, raw, ts=None, link_id=0):
        return r.sign_frame(raw, KEY, link_id, r.ts_now(NOW) if ts is None else ts)

    def test_signed_ground_command_passes_unsigned_to_fc(self):
        out = self.rt.handle(0, self.sg(cmd(255)), NOW)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0][0], "fc")
        self.assertEqual(r.parse(out[0][1]).msgid, 76)
        self.assertFalse(r.parse(out[0][1]).signed)

    def test_unsigned_dropped_on_radio_link_but_not_usb(self):
        self.assertEqual(self.rt.handle(0, cmd(255), NOW), [])
        self.assertEqual(self.rt.drops["unsigned"], 1)
        self.assertEqual(len(self.rt.handle(2, cmd(255), NOW)), 1)

    def test_bad_key_and_tamper(self):
        bad = r.sign_frame(cmd(255), bytes(32), 0, r.ts_now(NOW))
        self.assertEqual(self.rt.handle(0, bad, NOW), [])
        good = bytearray(self.sg(cmd(255)))
        good[12] ^= 1
        self.assertEqual(self.rt.handle(0, bytes(good), NOW), [])
        self.assertGreaterEqual(self.rt.drops["badsig"] + self.rt.drops["parse"], 2)

    def test_replay_rejected_and_old_stream_start_rejected(self):
        a = self.sg(cmd(255))
        self.assertEqual(len(self.rt.handle(0, a, NOW)), 1)
        self.assertEqual(self.rt.handle(0, a, NOW), [])
        self.assertEqual(self.rt.drops["replay"], 1)
        old = self.sg(cmd(254), ts=r.ts_now(NOW) - 61 * 100000)
        self.assertEqual(self.rt.handle(0, old, NOW), [])

    def test_peer_command_never_forwarded(self):
        self.assertEqual(self.rt.handle(0, self.sg(cmd(20)), NOW), [])
        self.assertEqual(self.rt.drops["whitelist"], 1)

    def test_peer_position_republished_as_adsb(self):
        out = self.rt.handle(0, self.sg(gpi(20)), NOW)
        self.assertEqual(len(out), 1)
        f = r.parse(out[0][1])
        self.assertEqual(f.msgid, 246)
        msg = m.MAVLink(None).decode(bytearray(out[0][1]))
        self.assertEqual((msg.ICAO_address, msg.lat, msg.lon), (20, 500000000, 300000000))
        self.assertEqual(msg.hor_velocity, 5000)       # sqrt(3000^2+4000^2) cm/s

    def test_own_sysid_from_air_is_refused(self):
        self.assertEqual(self.rt.handle(0, self.sg(gpi(40)), NOW), [])
        self.assertEqual(self.rt.drops["class"], 1)

    def test_rate_limit(self):
        passed = 0
        for i in range(20):
            passed += len(self.rt.handle(0, self.sg(gpi(21), ts=r.ts_now(NOW) + i), NOW))
        self.assertEqual(passed, 4)                   # the burst; no time passes

    def test_supervision(self):
        self.rt.handle(0, self.sg(hb(255)), NOW)
        self.assertEqual(self.rt.supervise(NOW + 1), "OK")
        self.assertEqual(self.rt.supervise(NOW + 6), "MESH_LOST")
        self.assertEqual(self.rt.supervise(NOW + 46), "BOTH_LOST")
        self.rt.handle(1, self.sg(hb(255), ts=r.ts_now(NOW) + 5, link_id=1), NOW + 20)
        self.assertEqual(self.rt.supervise(NOW + 31), "MESH_LOST")
        self.assertEqual(self.rt.supervise(NOW + 66), "BOTH_LOST")

    def test_bad_frames(self):
        self.assertEqual(self.rt.handle(0, b"\xfd\x00", NOW), [])
        z = bytearray(self.sg(cmd(255)))
        z[2] |= 0x02
        self.assertEqual(self.rt.handle(0, bytes(z), NOW), [])


class Sim(unittest.TestCase):
    def test_scenarios(self):
        import mesh_sim as s
        a = s.run(**s.SCENARIOS["A mesh reconverges in 25 s, 915 MHz link up"])
        self.assertNotIn("BOTH_LOST", a["first"])
        self.assertEqual(a["states"][-1][1], "OK")
        self.assertGreater(a["first"]["MESH_LOST"], 14.0)             # last mesh heartbeat at 9 s plus the 5 s timer
        self.assertLess(a["first"]["MESH_LOST"], 15.0)
        b = s.run(**s.SCENARIOS["B mesh reconverges in 30 s, 915 MHz also out"])
        self.assertNotIn("BOTH_LOST", b["first"])                     # the 45 s timer rides through a 30 s reconvergence
        self.assertEqual(b["states"][-1][1], "OK")
        c = s.run(**s.SCENARIOS["C both links out for 60 s"])
        self.assertIn("BOTH_LOST", c["first"])
        self.assertGreater(c["first"]["BOTH_LOST"], 54.0)             # 9 s + 45 s
        self.assertLess(c["first"]["BOTH_LOST"], 55.5)
        self.assertEqual(c["states"][-1][1], "OK")
        d = s.run(**s.SCENARIOS["D mesh out 20 s, old heartbeat replayed meanwhile"])
        self.assertGreater(d["drops"]["replay"], 0)
        self.assertNotIn("BOTH_LOST", d["first"])
        self.assertEqual(d["first"]["MESH_LOST"], a["first"]["MESH_LOST"])   # the replay did not reset the timer
        self.assertGreater(a["fwd_adsb"], 0)


if __name__ == "__main__":
    unittest.main()
