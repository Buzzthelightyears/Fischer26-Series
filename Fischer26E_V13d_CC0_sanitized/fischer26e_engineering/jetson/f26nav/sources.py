"""
The EKF source-set manager: the decision logic of nav section 3 / ardu policy rows and aj R-AJ-8.

State machine (one call to `step()` per scheduler tick, `dt_s` since the last):
  set 1 (EXTNAV)  the image-referenced / VIO solution is fresh (a fix within `chain_timeout_s`); default and home state
  set 2 (GNSS)    entered only from set 1, only after GNSS has agreed with the chain inside `gnss_gate_m` for `gnss_dwell_s`
                  continuously; left the moment a GNSS fix disagrees (spoof event logged) or the chain is lost
  set 3 (DR)      the chain is lost and GNSS is not validated; the position sigma grows at `dr_sigma_v_m_s`; back to set 1 on the
                  next fix
A GNSS fix that disagrees while in set 1 is logged as a spoof event and does nothing else: GNSS never moves the solution.
"""
from dataclasses import dataclass, field
from enum import IntEnum
import math
from typing import List, Optional


class SourceSet(IntEnum):
    EXTNAV = 1
    GNSS = 2
    DR = 3


@dataclass(frozen=True)
class Fix:
    """One image-referenced (or VIO) fix in the local NED frame of the EKF origin."""
    t_s: float
    north_m: float
    east_m: float
    down_m: float
    yaw_rad: float
    sigma_m: float           # 1-sigma per horizontal axis, from the matcher


@dataclass(frozen=True)
class GnssFix:
    t_s: float
    north_m: float
    east_m: float
    down_m: float
    valid: bool = True       # receiver's own validity (fix type >= 3D, CRPA not reporting saturation)


@dataclass
class Event:
    t_s: float
    kind: str                # "spoof", "set_change", "chain_lost", "chain_back", "ceiling"
    detail: str


@dataclass
class SourceManager:
    params: "Params"
    chain_timeout_mult: float = 3.0      # chain is "lost" after this many fix intervals without a fix
    t_s: float = 0.0
    armed_at_s: Optional[float] = None
    active: SourceSet = SourceSet.EXTNAV
    last_fix: Optional[Fix] = None
    prev_fix: Optional[Fix] = None
    dr_since_s: Optional[float] = None
    sigma_at_loss_m: float = 0.0
    gnss_agree_since_s: Optional[float] = None
    sigma_m: float = field(default=0.0)
    events: List[Event] = field(default_factory=list)
    reset_counter: int = 0
    spoof_count: int = 0
    spoof_log_interval_s: float = 60.0     # one spoof event line per minute while the disagreement persists; the count keeps every one

    # ---------------------------------------------------------------- inputs
    def arm(self, t_s):
        self.armed_at_s = t_s
        self.t_s = t_s
        self.sigma_m = self.params.fix_sigma_m      # origin set from the surveyed launch point (modes state 0)

    def push_fix(self, fix: Fix):
        """A fix from the image chain. Re-anchors the solution; a return from DR bumps the EKF reset counter."""
        was_lost = self.chain_lost()
        self.prev_fix, self.last_fix = self.last_fix, fix
        self.dr_since_s = None
        self.sigma_m = fix.sigma_m
        if was_lost:
            self.reset_counter = (self.reset_counter + 1) % 256
            self._event(fix.t_s, "chain_back", f"fix after outage, sigma {fix.sigma_m:.1f} m, reset {self.reset_counter}")
        if self.active == SourceSet.DR:
            self._set(SourceSet.EXTNAV, fix.t_s, "chain back")

    def push_gnss(self, g: GnssFix):
        """A GNSS fix. Never used for position here: only compared against the chain to validate or to log a spoof."""
        if not g.valid or self.last_fix is None or self.chain_lost(g.t_s):
            self.gnss_agree_since_s = None
            if self.active == SourceSet.GNSS:
                self._set(SourceSet.EXTNAV if not self.chain_lost(g.t_s) else SourceSet.DR, g.t_s, "GNSS invalid or chain lost")
            return
        d = self._chain_minus_gnss_m(g)
        if d <= self.params.gnss_gate_m:
            if self.gnss_agree_since_s is None:
                self.gnss_agree_since_s = g.t_s
            elif (g.t_s - self.gnss_agree_since_s) >= self.params.gnss_dwell_s and self.active == SourceSet.EXTNAV:
                self._set(SourceSet.GNSS, g.t_s, f"GNSS agreed within {self.params.gnss_gate_m:.0f} m for {self.params.gnss_dwell_s:.0f} s")
        else:
            self.gnss_agree_since_s = None
            self.spoof_count += 1
            last = next((e for e in reversed(self.events) if e.kind == "spoof"), None)
            if last is None or (g.t_s - last.t_s) >= self.spoof_log_interval_s:
                self._event(g.t_s, "spoof", f"GNSS disagrees with the chain by {d:.0f} m (gate {self.params.gnss_gate_m:.0f} m); "
                                            f"set 1 held; {self.spoof_count} disagreements so far")
            if self.active == SourceSet.GNSS:
                self._set(SourceSet.EXTNAV, g.t_s, "GNSS disagreement")

    def step(self, t_s):
        """Scheduler tick: ages the solution, detects chain loss, watches the ceiling."""
        dt = max(0.0, t_s - self.t_s)
        self.t_s = t_s
        if self.chain_lost():
            if self.active != SourceSet.DR and self.active != SourceSet.GNSS:
                self._event(t_s, "chain_lost", f"no fix for {self.chain_timeout_mult:.0f} intervals")
                self._set(SourceSet.DR, t_s, "chain lost")
            if self.active == SourceSet.DR:
                if self.dr_since_s is None:
                    self.dr_since_s, self.sigma_at_loss_m = t_s, self.sigma_m
                self.sigma_m = math.hypot(self.sigma_at_loss_m, self.params.dr_sigma_v_m_s * (t_s - self.dr_since_s))
        else:
            # between fixes the aided DR grows from the last fix's sigma (nav's sawtooth)
            age = t_s - self.last_fix.t_s if self.last_fix else 0.0
            self.sigma_m = math.hypot(self.last_fix.sigma_m if self.last_fix else self.params.fix_sigma_m, self.params.aided_sigma_v_m_s * age)
        if self.ceiling_due(t_s) and not any(e.kind == "ceiling" for e in self.events):
            self._event(t_s, "ceiling", f"{self.params.deploy_ceiling_s:.0f} s after arming: deploy due (R-NAV-5)")

    # ---------------------------------------------------------------- queries
    def chain_lost(self, t_s=None):
        t = self.t_s if t_s is None else t_s
        if self.last_fix is None:
            return self.armed_at_s is not None and (t - self.armed_at_s) > self.chain_timeout_mult * self.params.trn_fix_interval_s
        return (t - self.last_fix.t_s) > self.chain_timeout_mult * self.params.trn_fix_interval_s

    def ceiling_due(self, t_s=None):
        t = self.t_s if t_s is None else t_s
        return self.armed_at_s is not None and (t - self.armed_at_s) >= self.params.deploy_ceiling_s

    def inside_zone(self, zone_r_m, k_sigma=2.0):
        """Is the 2-sigma error still inside the recovery zone radius (nav section 6)?"""
        return k_sigma * self.sigma_m <= zone_r_m

    def ek3_src_index(self):
        return int(self.active)

    # ---------------------------------------------------------------- internals
    def chain_position_at(self, t_s):
        """The chain's solution propagated to t_s with the velocity of the last two fixes (the aided DR between fixes)."""
        f = self.last_fix
        if self.prev_fix is None or f.t_s <= self.prev_fix.t_s:
            return f.north_m, f.east_m
        dt = f.t_s - self.prev_fix.t_s
        vn = (f.north_m - self.prev_fix.north_m) / dt
        ve = (f.east_m - self.prev_fix.east_m) / dt
        age = t_s - f.t_s
        return f.north_m + vn * age, f.east_m + ve * age

    def _chain_minus_gnss_m(self, g: GnssFix):
        n, e = self.chain_position_at(g.t_s)
        return math.hypot(n - g.north_m, e - g.east_m)

    def _set(self, s: SourceSet, t_s, why):
        if s != self.active:
            self._event(t_s, "set_change", f"set {int(self.active)} -> {int(s)}: {why}")
            self.active = s

    def _event(self, t_s, kind, detail):
        self.events.append(Event(t_s, kind, detail))
