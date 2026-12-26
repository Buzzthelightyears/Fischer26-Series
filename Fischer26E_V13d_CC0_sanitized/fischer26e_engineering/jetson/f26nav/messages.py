"""
MAVLink message field dicts for the FC (common dialect). The transport (pymavlink or a hand-written framer with signing per the
ICD) is outside this package; what is here is the content and its conventions.

VISION_POSITION_ESTIMATE (#102): usec, x, y, z (m, NED from the EKF origin), roll, pitch, yaw (rad), covariance (21 floats,
upper-right triangle of the 6x6 pose covariance, row-major, x y z roll pitch yaw), reset_counter.
"""
import math
from .sources import SourceManager, Fix


def vision_position_estimate(fix: Fix, roll_rad: float, pitch_rad: float, mgr: SourceManager, yaw_sigma_rad: float):
    s2 = fix.sigma_m ** 2
    sz2 = (fix.sigma_m * 0.5) ** 2          # the down axis is baro-DEM (set POSZ=baro); a nominal value is still required
    cov = [0.0] * 21
    # upper-right triangle, row-major: indices of the diagonal are 0 (x), 6 (y), 11 (z), 15 (roll), 18 (pitch), 20 (yaw)
    cov[0], cov[6], cov[11] = s2, s2, sz2
    cov[15] = cov[18] = (0.5 * math.pi / 180.0) ** 2
    cov[20] = yaw_sigma_rad ** 2
    return {
        "msg": "VISION_POSITION_ESTIMATE",
        "usec": int(round(fix.t_s * 1e6)),
        "x": fix.north_m, "y": fix.east_m, "z": fix.down_m,
        "roll": roll_rad, "pitch": pitch_rad, "yaw": fix.yaw_rad,
        "covariance": cov,
        "reset_counter": mgr.reset_counter,
    }


def ekf_source_set_command(mgr: SourceManager):
    """The FC is told which source set to use: ArduPilot's RC-option/Lua path takes an index 1..3 (EK3 source set)."""
    return {"msg": "SET_EKF_SOURCE_SET", "source_set": mgr.ek3_src_index()}
