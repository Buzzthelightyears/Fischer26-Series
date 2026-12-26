# R5: Independent low-rate telemetry/C2 link vs mesh-only MAVLink (ArduPilot Plane, Cube Orange+, Jetson)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Date: 2026-10-07. Method: web fetches only. Web search budget ran out mid-task; items marked UNVERIFIED were not retrieved.

## 1. ArduPilot: several MAVLink ports at once
- Telem1 (SERIAL1) and Telem2 (SERIAL2) are both MAVLink-capable and "can operate concurrently" (my paraphrase of the page summary). Each port has its own SERIALx_PROTOCOL (1 = MAVLink1, 2 = MAVLink2) and SERIALx_BAUD. Source: https://ardupilot.org/copter/docs/common-telemetry-port-setup.html
- Stream-rate params SRx_* are tied to the order of active MAVLink ports, not the SERIAL number: "SRx parameters do not directly correlate to the SERIALx port, but rather to the order of the ports which have MAVLink protocol active." (same page). Consequence: set a low rate on the backup-radio port and a high rate on the mesh port.
- Routing: ArduPilot builds a map channel -> <sysid,compid> and forwards messages not addressed to the vehicle to the matching channel. Source: https://ardupilot.org/dev/docs/mavlink-routing-in-ardupilot.html . Implication: the two radios give two independent channels to the same autopilot, and a GCS on either can command it.

## 2. Failsafe parameters (Plane)
Verbatim from the Plane parameter lists (4.5.5, 4.6.0, 4.7.0):
- FS_GCS_ENABL: "Enable ground control station telemetry failsafe. Failsafe will trigger after FS_LONG_TIMEOUT seconds of no MAVLink heartbeat messages." Values 0 Disabled, 1 Heartbeat, 2 HeartbeatAndREMRSSI, 3 HeartbeatAndAUTO (4.5.5 list). https://ardupilot.org/plane/docs/parameters-Plane-stable-V4.5.5.html
- FS_LONG_ACTN: "The action to take on a long (FS_LONG_TIMEOUT seconds) failsafe event." Values 0 Continue, 1 ReturnToLaunch, 2 Glide, 3 Deploy Parachute, 4 Auto (4.5.5).
- FS_SHORT_ACTN: "The action to take on a short (FS_SHORT_TIMEOUT) failsafe event." Values 0 CIRCLE/no change (if already in AUTO|GUIDED|LOITER), 1 CIRCLE, 2 FBWA at zero throttle, 3 Disable, 4 FBWB. The 4.7.0 entry adds "If in CIRCLE or RTL mode this parameter is ignored."
- FS_LONG_TIMEOUT default 5 s; FS_SHORT_TIMEOUT default 1.5 s; FS_GCS_TIMEOUT "time (in seconds) of persistent data link loss before GCS failsafe occurs".
- RC failsafe: THR_FAILSAFE (0 off, 1 on, 2 EnabledNoFailsafe), THR_FS_VALUE (default 950 PWM), RC_FS_TIMEOUT (default 1 s). Source: https://ardupilot.org/plane/docs/apms-failsafe-function.html
- "What replaced them in 4.5-4.7": I could NOT confirm any replacement. The 4.6.0 and 4.7.0 parameter lists still contain FS_GCS_ENABL, FS_SHORT_ACTN and FS_LONG_ACTN (https://ardupilot.org/plane/docs/parameters-Plane-stable-V4.7.0.html). The 4.7.0 fetch reported no FS_GCS_ACTN or FS_OPTIONS. The only 4.5 release-note item found: a new GCS-failsafe action to switch to Brake mode (that note cites "FS_GCS_ENABLE", which is the Copter name; it may be a Copter-side item). https://discuss.ardupilot.org/t/plane-4-5-release/115620 . Treat the premise of a rename as unverified; check the Plane 4.6/4.7 release notes if it matters.
- Key point for this design: the GCS failsafe keys on MAVLink heartbeat from the GCS system ID on ANY channel. Failsafe fires only if heartbeats stop on all links. With the mesh radio alone, a mesh outage (jamming, routing loss, Jetson crash if it bridges) = GCS failsafe. A second independent link makes loss of one link non-fatal. (Inference from the FS_GCS_ENABL text; I did not find explicit per-channel wording.)

## 3. MAVLink 2 signing
- 13-byte signature appended when incompat flag 0x01 is set: link ID (8 bit), timestamp (48 bit, 10 us units since 1 Jan 2015), signature (first 48 bits of SHA-256 over secret_key + header + payload + CRC + link-ID + timestamp). 32-byte shared key set via SETUP_SIGNING, which "should only ever be sent over a secure link (e.g. USB or wired Ethernet)". Timestamp must increase monotonically per (SystemID, ComponentID, LinkID). Unsigned packets may be accepted conditionally (e.g. over USB). Source: https://mavlink.io/en/guide/message_signing.html
- ArduPilot-specific signing page: the URLs I tried returned 404; not retrieved. UNVERIFIED: how ArduPilot stores the key and which channels it exempts.
- Relevance: a second radio is a second RF attack surface; sign on both links. Signing authenticates but does not provide confidentiality or availability.

## 4. Vendor docs: serial MAVLink over the radios
- Doodle Labs: serial guide describes serial-to-IP relay with socat (server/client unicast, multicast), UDP preferred over TCP "as it is more responsive", UART default 115200 8N1. The document contains no mention of MAVLink. https://doodlelabs.com/wp-content/uploads/2022/09/Smart-Radio-Serial-Interface-Guide-V0921.pdf (Doodle also has a Technical Library page "Integration of Mesh Rider Radio with QGroundControl and the flight controller" and a "mavp2p guide" appearing in search results; not read, UNVERIFIED.)
- Silvus: ARK's SL5200 integration guide covers RS-232 serial config; "UDP is recommended for low-latency applications. If no data loss can be tolerated, use TCP". It states no power or weight and does not detail MAVLink. SL5200 "requires external power". https://docs.arkelectron.com/tutorials/radio-integration/silvus-streamcaster-sl5200-oem-module-manet-radio-integration-guide-for-ark-jetson-pab-carrier
- Microhard (Pico serial, via PX4 docs): "enable MAVLink communication between a radio on a vehicle and a GCS"; modes point-to-point, point-to-multipoint, mesh; "1 Watt output radios"; vehicles need different MAVLink IDs. https://docs.px4.io/v1.12/en/telemetry/microhard_serial.html
- Takeaway: all three carry serial MAVLink as a transparent serial/IP bridge, so the mesh radio can carry MAVLink, but it shares fate with the mesh's own RF band, power, and software stack. No vendor doc I found claims it is a safety-grade independent C2 path.

## 5. Redundant C2 standards (NOT verified)
- RTCA DO-362A: rtca.org page 404; no content retrieved. UNVERIFIED. Do not quote requirements.
- JARUS SORA 2.5 main body: contingency and emergency procedures and containment are defined (Sec. 2.3.1(d), 2.3.2(d)/(f), 4.8); containment aims to "reduce the likelihood of a loss of control of the operation resulting in a flyaway". Detailed C2/C3-link OSO is in Annex E, which I could not fetch (SSL/robots error). https://jarus-rpas.org/wp-content/uploads/2024/06/SORA-v2.5-Main-Body-Release-JAR_doc_25.pdf
- EASA lost-link guidance: not retrieved. UNVERIFIED.

## 6. Mass and power of 868/915 MHz links
| Item | Mass | Power / current | Band | Source |
|---|---|---|---|---|
| RFD900x | 14 g | 5 V nominal; TX ~1 A peak at max power (30 dBm); RX ~60 mA | 902-928 MHz | https://files.rfdesign.com.au/Files/documents/RFD900x%20DataSheet.pdf |
| RFD868x-EU | 14.5 g | 0.5 W RF; 800 mA at 5 V; "without the appropriate radio operator license, the transmission power must be throttled to 25mW" | 868-869 MHz | https://www.mybotshop.de/UAV-RFD-868x-EU-Long-Range-Modem_3 |
| SiK V3 (Holybro/SparkFun, 915) | 23 g with antenna | TX 100 mA at 20 dBm; RX 25 mA (supply voltage not stated in fetch) | 915 MHz | https://www.sparkfun.com/products/19032 |
| mLRS | no figure found | up to 1 W on Matek boards; 868/915/433 MHz and 2.4 GHz variants | | https://github.com/olliw42/mLRS |
| ELRS 900 MHz | no figure found | not stated on hardware page | | https://www.expresslrs.org/hardware/hardware-selection/ |

Derived power (my arithmetic, 5 V): RFD900x RX 0.3 W, TX up to about 5 W at full 1 W RF (the datasheet's 1 A peak); at 25 mW far less (current not published in what I read). SiK V3 TX 0.5 W, RX 0.125 W if powered at 5 V.

Note on the stated budget (3 W RX, 1 W TX): it looks inverted or conservative. Datasheets show RX is the low-power state. The budget is the user's input, not verified here.

## 7. Legal band
- EU: 863-870 MHz SRD band under ECC Rec 70-03; examples: 865-868 MHz 25 mW; duty cycle 0.1-10% or LBT depending on sub-band (https://en.wikipedia.org/wiki/Short-range_device). Vendor note for RFD868x-EU: 25 mW without licence.
- North America: ArduPilot SiK doc: "up to 30dBm is allowed by the LIPD class licenses there [US/Australia] in the 915-928MHz frequency band for a frequency hopping radio" (https://ardupilot.org/copter/docs/common-3dr-radio-advanced-configuration-and-technical-information.html). The RFD900x covers 902-928 MHz.
- Ukraine: no source retrieved. UNVERIFIED that 868 MHz is the legal band there; Ukraine is not mentioned in the ArduPilot page. Wartime spectrum use is a separate question. Check the Ukrainian national frequency plan before choosing hardware.

## 8. Recommendation
Keep an independent low-rate link (868 MHz in EU/Ukraine pending verification, 915 MHz in North America), run on its own autopilot serial port at a low SRx rate, MAVLink2 signing on both links, and set FS_GCS_ENABL, FS_LONG_ACTN and FS_LONG_TIMEOUT so failsafe triggers only when both links are silent.

Reasoning: it is physically and logically independent (different band, no Jetson or mesh software in the path), costs 14-23 g and, by datasheet, roughly 0.1-0.3 W while receiving, with transmit at low-rate and low-power typically well below the 1 W budget; the failsafe logic cited above only helps if a second heartbeat path exists. Removing it saves at most the budgeted 3 W RX / 1 W TX (user figures) or about 0.3 W RX per datasheet (RFD900x), plus 14-23 g; I judge that a poor trade against losing the only non-mesh path.

Power: keeping it costs about 0.1-0.3 W RX average (datasheet-derived, 5 V assumption); removing it saves that much. Using the user's budget, up to 3 W RX / 1 W TX.

Confidence: medium-high (about 75%) that keeping it is right; low on legality for Ukraine and on DO-362A/SORA/EASA specifics (not retrieved). If the mesh is a distinct band with independent power and the Jetson is not in the MAVLink path, the case weakens somewhat but a lost-link-to-RTL fallback still depends on the autopilot hearing a GCS heartbeat.

## Gaps to close
ArduPilot signing page; Plane 4.5-4.7 release notes on any FS renames; Annex E OSO text; DO-362A; EASA AMC/GM on C2 link; Ukrainian SRD rules; ELRS/mLRS mass and current.
