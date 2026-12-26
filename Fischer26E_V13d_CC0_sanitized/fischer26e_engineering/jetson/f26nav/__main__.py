"""python -m f26nav: a synthetic sortie through the source manager, printing the events. No I/O, no hardware."""
import math
from .params import load_params
from .sources import SourceManager, Fix, GnssFix, SourceSet


def run(seed=0):
    p = load_params()
    m = SourceManager(p)
    m.arm(0.0)
    t = 0.0
    dt = 1.0
    log = []
    while t <= p.sortie_s:
        # the chain gives a fix every trn_fix_interval_s, except an outage from 3000 s to 3000 + link_outage_design_s
        in_outage = 3000.0 <= t < 3000.0 + p.link_outage_design_s
        if not in_outage and (t % p.trn_fix_interval_s) < 1e-9:
            m.push_fix(Fix(t, 1000.0 + 20.0 * t, 500.0, -3200.0, 0.1, p.fix_sigma_m))
        # GNSS: honest from 600 s to 1200 s (agrees), spoofed from 1200 s on (offset 500 m)
        if t >= 600.0 and (t % 1.0) < 1e-9:
            off = 0.0 if t < 1200.0 else 500.0
            m.push_gnss(GnssFix(t, 1000.0 + 20.0 * t + off, 500.0, -3200.0))
        m.step(t)
        if (t % 600.0) < 1e-9:
            log.append((t, int(m.active), m.sigma_m))
        t += dt
    return m, log


if __name__ == "__main__":
    m, log = run()
    for t, s, sig in log:
        print(f"t={t:6.0f} s  set {s}  sigma {sig:8.1f} m")
    print(f"{len(m.events)} events; spoof events {sum(1 for e in m.events if e.kind == 'spoof')}")
    for e in m.events[:12]:
        print(f"  {e.t_s:7.0f} s {e.kind:11s} {e.detail}")
