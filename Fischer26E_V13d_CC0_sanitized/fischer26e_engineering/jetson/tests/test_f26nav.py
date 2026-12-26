#!/usr/bin/env python3
"""Unit tests for f26nav: the R-AJ-8 acceptance ("a spoofed fix never moves the estimate") and the set-change rules."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from f26nav import load_params, SourceManager, SourceSet, Fix, GnssFix, vision_position_estimate


class TestSourceManager(unittest.TestCase):
    def setUp(self):
        self.p = load_params()
        self.m = SourceManager(self.p)
        self.m.arm(0.0)

    def feed_chain(self, t0, t1, north=lambda t: 0.0):
        t = t0
        while t <= t1:
            self.m.push_fix(Fix(t, north(t), 0.0, -3200.0, 0.0, self.p.fix_sigma_m))
            self.m.step(t)
            t += self.p.trn_fix_interval_s

    def test_default_is_extnav_and_stays_through_an_honest_gnss_stream_until_dwell(self):
        self.feed_chain(0, 100)
        for t in range(100, 100 + int(self.p.gnss_dwell_s)):
            self.m.push_gnss(GnssFix(float(t), 0.0, 0.0, -3200.0))
            self.m.push_fix(Fix(float(t), 0.0, 0.0, -3200.0, 0.0, self.p.fix_sigma_m))
            self.m.step(float(t))
            if t - 100 < self.p.gnss_dwell_s:
                self.assertEqual(self.m.active, SourceSet.EXTNAV)
        self.m.push_gnss(GnssFix(100.0 + self.p.gnss_dwell_s, 0.0, 0.0, -3200.0))
        self.assertEqual(self.m.active, SourceSet.GNSS)

    def test_spoofed_gnss_never_changes_the_set_and_is_logged(self):
        self.feed_chain(0, 200)
        for t in range(200, 400):
            self.m.push_gnss(GnssFix(float(t), 10.0 * self.p.gnss_gate_m, 0.0, -3200.0))
            self.m.push_fix(Fix(float(t), 0.0, 0.0, -3200.0, 0.0, self.p.fix_sigma_m))
            self.m.step(float(t))
            self.assertEqual(self.m.active, SourceSet.EXTNAV)
        self.assertEqual(self.m.spoof_count, 200)
        self.assertGreaterEqual(sum(1 for e in self.m.events if e.kind == "spoof"), 3)
        self.assertEqual(self.m.sigma_m, self.p.fix_sigma_m)      # the solution is the chain's, untouched

    def test_disagreement_after_validation_drops_gnss_at_once(self):
        self.feed_chain(0, 100)
        for t in range(100, 100 + int(self.p.gnss_dwell_s) + 1):
            self.m.push_gnss(GnssFix(float(t), 0.0, 0.0, -3200.0))
            self.m.push_fix(Fix(float(t), 0.0, 0.0, -3200.0, 0.0, self.p.fix_sigma_m))
            self.m.step(float(t))
        self.assertEqual(self.m.active, SourceSet.GNSS)
        t = 100.0 + self.p.gnss_dwell_s + 1.0
        self.m.push_gnss(GnssFix(t, 2.0 * self.p.gnss_gate_m, 0.0, -3200.0))
        self.assertEqual(self.m.active, SourceSet.EXTNAV)
        self.assertEqual(self.m.events[-1].kind, "set_change")

    def test_chain_loss_falls_to_dr_and_sigma_grows_at_the_specified_rate(self):
        self.feed_chain(0, 100)
        t_lost = 100 + self.m.chain_timeout_mult * self.p.trn_fix_interval_s
        for t in range(101, int(t_lost) + 1 + int(self.p.link_outage_design_s)):
            self.m.step(float(t))
        self.assertEqual(self.m.active, SourceSet.DR)
        t_end = float(int(t_lost) + int(self.p.link_outage_design_s))
        elapsed = t_end - self.m.dr_since_s
        expect = (self.m.sigma_at_loss_m ** 2 + (self.p.dr_sigma_v_m_s * elapsed) ** 2) ** 0.5
        self.assertAlmostEqual(self.m.sigma_m, expect, delta=1e-6)
        self.assertGreater(self.m.sigma_m, self.p.dr_sigma_v_m_s * (self.p.link_outage_design_s - 2 * self.m.chain_timeout_mult * self.p.trn_fix_interval_s))
        self.m.push_fix(Fix(t_end + 1.0, 0.0, 0.0, -3200.0, 0.0, self.p.fix_sigma_m))
        self.assertEqual(self.m.active, SourceSet.EXTNAV)
        self.assertEqual(self.m.reset_counter, 1)

    def test_ceiling_fires_once_after_the_deploy_ceiling(self):
        self.feed_chain(0, 100)
        self.m.step(self.p.deploy_ceiling_s - 1.0)
        self.assertFalse(any(e.kind == "ceiling" for e in self.m.events))
        self.m.step(self.p.deploy_ceiling_s + 1.0)
        self.m.step(self.p.deploy_ceiling_s + 2.0)
        self.assertEqual(sum(1 for e in self.m.events if e.kind == "ceiling"), 1)

    def test_zone_check_uses_two_sigma(self):
        self.feed_chain(0, 100)
        self.assertTrue(self.m.inside_zone(self.p.zone_r_trn_m))
        self.m.sigma_m = 0.6 * self.p.zone_r_trn_m
        self.assertFalse(self.m.inside_zone(self.p.zone_r_trn_m))

    def test_vision_message_fields(self):
        fix = Fix(12.5, 100.0, -50.0, -3200.0, 0.3, self.p.fix_sigma_m)
        self.m.push_fix(fix)
        msg = vision_position_estimate(fix, 0.01, -0.02, self.m, 0.01)
        self.assertEqual(msg["usec"], 12_500_000)
        self.assertEqual(len(msg["covariance"]), 21)
        self.assertAlmostEqual(msg["covariance"][0], self.p.fix_sigma_m ** 2)
        self.assertEqual(msg["reset_counter"], 0)


if __name__ == "__main__":
    unittest.main()
