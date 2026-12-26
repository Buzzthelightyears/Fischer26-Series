# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""Fischer 26E-LE mesh router, reference implementation (rev 10).

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved. Reference only: not compiled for the aircraft, never run in SITL, never flown.
Ukrainian side: port this logic to the SDR core's router (C or Python) and prove it on the bench.

What it does (the rules in fischer26ele_msh.ROUTER_RULES and the pseudo code section on the mesh):
  1. Verify every frame from a radio link (link ids 0 mesh, 1 own 915 MHz, 2 USB maintenance is trusted and skipped):
     MAVLink 2, CRC with the message's CRC extra, 13-byte signature, 32-byte key, SHA-256 first 6 bytes.
  2. Replay window: per stream (sysid, compid, signature link id) the timestamp must be strictly greater than the last accepted one,
     and a new stream must be within REPLAY_WINDOW_S of the router clock. Timestamps count 10 microsecond units since 2015-01-01.
  3. Whitelist per source class: ground, peer aircraft. Peer commands are never forwarded.
  4. Rate limit: a token bucket per (source system id, message id).
  5. Peer position (GLOBAL_POSITION_INT) is re-published to the flight controller as ADSB_VEHICLE; nothing else from a peer passes.
  6. Link supervision: MESH_LOSS and BOTH_LOSS timers on signed ground heartbeats (ASSUMED values, see fischer26ele_msh).

No range, beam, antenna or link budget figure appears here (D7). Every numeric default is ASSUMED and the owner replaces it on the bench.
"""
import hashlib
import os
import struct
import time

os.environ.setdefault("MAVLINK20", "1")
from pymavlink.dialects.v20 import common as mav2  # noqa: E402
from pymavlink.generator.mavcrc import x25crc  # noqa: E402

STX2 = 0xFD
INCOMPAT_SIGNED = 0x01
SIG_LEN = 13
EPOCH_2015_S = 1420070400                 # 2015-01-01 UTC, the MAVLink signing epoch
LINK_MESH, LINK_DIRECT, LINK_USB = 0, 1, 2

# ASSUMED defaults; mirror fischer26ele_msh (T_MESH_LOSS_S, T_BOTH_LOSS_S) and the identifier plan (a proposal)
MESH_LOSS_S = 5.0
BOTH_LOSS_S = 45.0                        # the top of the quoted 5 to 30 s mesh reconvergence plus 50 percent; ASSUMED
REPLAY_WINDOW_S = 60.0                    # a new stream's first timestamp must be this close to the router clock
GROUND_SYSIDS = range(250, 256)
PEER_SYSIDS = tuple(range(1, 20)) + tuple(range(20, 40)) + tuple(range(40, 60))
OWN_SYSID = 40                            # example 26E-LE; set per airframe
ROUTER_COMPID = 191

# message ids by source class. HEARTBEAT 0, SYS_STATUS 1, PARAM_* 20-23, GLOBAL_POSITION_INT 33, MISSION_* 39-47, COMMAND_LONG 76,
# COMMAND_ACK 77, STATUSTEXT 253, ADSB_VEHICLE 246
GROUND_ALLOWED = frozenset({0, 20, 21, 23, 39, 40, 43, 44, 47, 73, 76, 77, 253})
PEER_ALLOWED = frozenset({0, 33})         # peers send heartbeat and position only; nothing from them is a command
# tokens per second and burst, per (sysid, msgid); ASSUMED
RATE = {"ground": (10.0, 20.0), "peer": (2.0, 4.0)}


def crc_extra(msgid):
    cls = mav2.mavlink_map.get(msgid)
    return None if cls is None else cls.crc_extra


def sign_frame(frame, key, link_id, ts):
    """Return the frame with the signing flag set and a 13-byte signature appended. frame is an unsigned MAVLink 2 frame."""
    hdr = bytearray(frame[:10])
    hdr[2] |= INCOMPAT_SIGNED
    body = bytes(frame[10:])                # payload + crc
    # the CRC does not cover the signature, and the incompat flag is part of the header the CRC covers: recompute
    plen = hdr[1]
    payload = body[:plen]
    crc = x25crc(bytes(hdr[1:]) + payload)
    crc.accumulate(bytes([crc_extra(hdr[7] | hdr[8] << 8 | hdr[9] << 16)]))
    crcb = struct.pack("<H", crc.crc)
    tsb = struct.pack("<Q", ts)[:6]
    sig = hashlib.sha256(key + bytes(hdr) + payload + crcb + bytes([link_id]) + tsb).digest()[:6]
    return bytes(hdr) + payload + crcb + bytes([link_id]) + tsb + sig


def ts_now(clock):
    return int((clock - EPOCH_2015_S) * 100000)


class Frame:
    __slots__ = ("raw", "sysid", "compid", "msgid", "payload", "signed", "link_id", "ts", "sig", "hdr", "crcb")


def parse(buf):
    """Parse exactly one MAVLink 2 frame. Returns Frame or None (bad length, bad magic, unknown id, bad CRC)."""
    if len(buf) < 12 or buf[0] != STX2:
        return None
    plen, incompat = buf[1], buf[2]
    signed = bool(incompat & INCOMPAT_SIGNED)
    if incompat & ~INCOMPAT_SIGNED:
        return None                         # unknown incompatibility flag: must reject
    need = 10 + plen + 2 + (SIG_LEN if signed else 0)
    if len(buf) != need:
        return None
    f = Frame()
    f.raw, f.hdr = bytes(buf), bytes(buf[:10])
    f.sysid, f.compid = buf[5], buf[6]
    f.msgid = buf[7] | buf[8] << 8 | buf[9] << 16
    f.payload = bytes(buf[10:10 + plen])
    f.crcb = bytes(buf[10 + plen:12 + plen])
    extra = crc_extra(f.msgid)
    if extra is None:
        return None
    c = x25crc(bytes(buf[1:10 + plen]))
    c.accumulate(bytes([extra]))
    if struct.pack("<H", c.crc) != f.crcb:
        return None
    f.signed = signed
    if signed:
        s = buf[12 + plen:]
        f.link_id = s[0]
        f.ts = struct.unpack("<Q", bytes(s[1:7]) + b"\0\0")[0]
        f.sig = bytes(s[7:13])
    else:
        f.link_id = f.ts = f.sig = None
    return f


class Bucket:
    def __init__(self, rate, burst, now):
        self.rate, self.burst, self.tokens, self.t = rate, burst, burst, now

    def take(self, now):
        self.tokens = min(self.burst, self.tokens + (now - self.t) * self.rate)
        self.t = now
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False


class MeshRouter:
    """Feed frames with handle(link, raw, now). Returns a list of (destination, bytes) where destination is 'fc' or a link id."""

    def __init__(self, key, own_sysid=OWN_SYSID, clock=time.time):
        assert len(key) == 32, "the signing key is 32 bytes"
        self.key, self.own, self.clock = key, own_sysid, clock
        self.last_ts = {}                   # (sysid, compid, link_id) -> last accepted timestamp
        self.buckets = {}
        self.last_ground_hb = {LINK_MESH: None, LINK_DIRECT: None}
        self.drops = {"parse": 0, "unsigned": 0, "badsig": 0, "replay": 0, "class": 0, "whitelist": 0, "rate": 0}
        self.mav = mav2.MAVLink(None, srcSystem=own_sysid, srcComponent=ROUTER_COMPID)

    # --- verification -------------------------------------------------------------------------------------------
    def _verify(self, f, now):
        if not f.signed:
            self.drops["unsigned"] += 1
            return False
        want = hashlib.sha256(self.key + f.hdr + f.payload + f.crcb + bytes([f.link_id]) + struct.pack("<Q", f.ts)[:6]).digest()[:6]
        if want != f.sig:
            self.drops["badsig"] += 1
            return False
        stream = (f.sysid, f.compid, f.link_id)
        last = self.last_ts.get(stream)
        if last is None:
            if abs(ts_now(now) - f.ts) > REPLAY_WINDOW_S * 100000:
                self.drops["replay"] += 1
                return False
        elif f.ts <= last:
            self.drops["replay"] += 1
            return False
        self.last_ts[stream] = f.ts
        return True

    def _class(self, sysid):
        if sysid in GROUND_SYSIDS:
            return "ground"
        if sysid in PEER_SYSIDS and sysid != self.own:
            return "peer"
        return None

    def _rate_ok(self, cls, sysid, msgid, now):
        k = (sysid, msgid)
        b = self.buckets.get(k)
        if b is None:
            b = self.buckets[k] = Bucket(*RATE[cls], now)
        return b.take(now)

    # --- main entry ---------------------------------------------------------------------------------------------
    def handle(self, link, raw, now=None):
        now = self.clock() if now is None else now
        f = parse(raw)
        if f is None:
            self.drops["parse"] += 1
            return []
        if link != LINK_USB and not self._verify(f, now):
            return []
        cls = self._class(f.sysid)
        if cls is None:
            self.drops["class"] += 1
            return []
        allowed = GROUND_ALLOWED if cls == "ground" else PEER_ALLOWED
        if f.msgid not in allowed:
            self.drops["whitelist"] += 1
            return []
        if not self._rate_ok(cls, f.sysid, f.msgid, now):
            self.drops["rate"] += 1
            return []
        if cls == "ground":
            if f.msgid == 0 and link in self.last_ground_hb:
                self.last_ground_hb[link] = now
            return [("fc", f.raw[:10 + len(f.payload) + 2] if not f.signed else self._strip(f))]
        # peer: only a position goes on, and only as ADSB_VEHICLE
        if f.msgid == 33:
            return [("fc", self._adsb(f))]
        return []                           # a peer heartbeat is consumed for liveness, not forwarded

    def _strip(self, f):
        """The router to flight controller serial link is inside the trust boundary and carries unsigned frames."""
        hdr = bytearray(f.hdr)
        hdr[2] &= ~INCOMPAT_SIGNED & 0xFF
        crc = x25crc(bytes(hdr[1:]) + f.payload)
        crc.accumulate(bytes([crc_extra(f.msgid)]))
        return bytes(hdr) + f.payload + struct.pack("<H", crc.crc)

    def _adsb(self, f):
        m = mav2.MAVLink_global_position_int_message(*struct.unpack("<IiiiihhhH", f.payload.ljust(28, b"\0")))
        speed = int(((m.vx ** 2 + m.vy ** 2) ** 0.5))                    # cm/s
        hdg = m.hdg if m.hdg != 65535 else 0
        out = mav2.MAVLink_adsb_vehicle_message(
            f.sysid, m.lat, m.lon, mav2.ADSB_ALTITUDE_TYPE_GEOMETRIC, m.alt, hdg, speed, -m.vz,
            ("S%03d" % f.sysid).encode(), mav2.ADSB_EMITTER_TYPE_UAV, 0,
            mav2.ADSB_FLAGS_VALID_COORDS | mav2.ADSB_FLAGS_VALID_ALTITUDE | mav2.ADSB_FLAGS_VALID_HEADING | mav2.ADSB_FLAGS_VALID_VELOCITY
            | mav2.ADSB_FLAGS_VALID_CALLSIGN, 0)
        return out.pack(self.mav)

    # --- link supervision ---------------------------------------------------------------------------------------
    def supervise(self, now=None):
        """Returns 'OK', 'MESH_LOST' (downlink moves to link 1) or 'BOTH_LOST' (the long failsafe may act)."""
        now = self.clock() if now is None else now

        def age(link):
            t = self.last_ground_hb[link]
            return float("inf") if t is None else now - t
        if age(LINK_MESH) <= MESH_LOSS_S:
            return "OK"
        if min(age(LINK_MESH), age(LINK_DIRECT)) <= BOTH_LOSS_S:
            return "MESH_LOST"
        return "BOTH_LOST"
