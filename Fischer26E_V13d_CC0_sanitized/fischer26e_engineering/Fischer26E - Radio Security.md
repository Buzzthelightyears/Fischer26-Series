# Fischer 26E: mesh radio sourcing and security (revision 6)

Operator direction, 2026-10-07: give Ukrainian builders both options on one airframe, and document the security case against building the mesh around Chinese radios. Revision 6 re-checked the claims below against primary and third-party sources (`research/r7`, `r8`). Where a source could not be opened, the line says so.

## 1. One airframe, two radios

The radio meets the aircraft at two interfaces common to every tier: Ethernet to the Jetson Orin Nano Super and MAVLink2 on the Cube Orange+ SERIAL2 at 921,600 baud. The choice is a part swap (`sys.RADIO_TIERS`, `relay` §3.8).

| Tier | Class | Output | DC draw | Mass | Price | Starlink |
|---|---|---|---:|---:|---:|---|
| A | Microhard pMDDL2450 class (Chinese-built clones) | 1 W, 2.4 GHz | 8 W ASSUMED | 165 g | EUR 80-200 | none |
| B1 | Silvus SC4400E class | 1 W | 24 W | 258 g | EUR 2,500-3,500 | Mini per node |
| B8 | Silvus SC4480 | 8 W | 43 W | 258 g | same | Mini per node |
| B+ | Silvus SL5200 | 2 W, L-band | 13 W | 52 g | quote-only | Mini per node |

Revision 6 changes to Tier A, from the verification pass:

* **Draw is 8 W, not 6 W.** No Microhard document prints a DC figure for the pMDDL2450 (brochure Rev 1.3.0, the SWP and pDDL variants, the FCC manuals). Comparable 1 W 2x2 MIMO radios sit at 8-11 W in transmit; 6 W holds only as a roughly 50% duty-cycled average. 8 W continuous is booked, still ASSUMED, and a bench measurement (R-RELAY-9) replaces it. The ModalAI Microhard add-on page has a power table that was not readable in this pass.
* **The rate table is Microhard's own.** The brochure prints the full MCS set, so the old "4 Mbit/s floor" is replaced by the published 16-point table (4 Mbit/s is carried at 11.0 km in the Starlink-free chain).
* **Silvus lowest-MCS rates** are about 1/20 of the maximum, not 1/10.
* **Microhard is a Canadian company.** Its brochure is the class reference for numbers, not the datasheet of the clones that will be fitted. The SL5200 datasheet prints 2 W native (4 W with beamforming).

What each tier does to the aircraft is in `relay` §3.8 (overlay) and, re-converged, in `pd` (baseline B8) and `ro` (relay-only, all four tiers). Tier A cannot backhaul mapping through the chain: 108 kbit/s per node against 11.2 Mbit/s.

## 2. The case against building the mesh around a Chinese radio

What each ground establishes, as re-checked.

1. **PRC National Intelligence Law (2017), Arts. 7, 10 and 14.** Art. 7 obliges "all organizations and citizens" to support, assist and cooperate with national intelligence work. The text is confirmed (China Law Translate). Whether it reaches a foreign-based subsidiary is disputed: Lawfare (Tanner, 2017) reads "organizations" as not limited to Chinese entities; a Clifford Chance opinion commissioned by Huawei says the law has no extraterritorial effect. A PRC-headquartered vendor is within reach on any reading. Write it that way, and do not say the law compels foreign subsidiaries.
2. **Supply control.** MOFCOM Announcement No. 31 (2024), effective 1 September 2024, controls radio and datalink equipment only above thresholds (video transmission range, number of aircraft per station), so a typical short-range mesh module is not clearly covered. The documented squeeze is broader and mostly informal: Bloomberg (Dec 2024, May 2025) and CSIS (Dec 2024) report cut shipments of motors, batteries and flight controllers to suppliers serving Ukraine. The "10,000 drones a month" figure is CSIS's author claim, not a primary-source number. The conclusion needed here, that a fleet depending on one government's export decisions is not sustainable, holds on the documented part.
3. **Concentration of risk.** One model carries every message on the mesh. This is a conceptual risk that depends on the key and trust design; no source demonstrates it for a Chinese MANET radio. It is the argument for a second source of any origin.

**Documented hidden data paths in Chinese products exist, but not in MANET radios.** Examples: the Unitree Go1 CloudSail tunnel (CVE-2025-2894), the DJI GO 4 app (Synacktiv, 2020; DoD and DJI disagree on its meaning). No advisory or backdoor on a Chinese MANET or drone datalink radio was found. Do not claim one.

**Not claimed.** A direct MSS-to-FSB pipeline is not established in open sources. The NYT report (June 2025, leaked FSB document, as relayed by Novaya Gazeta Europe and the Straits Times; the NYT page itself was blocked and was not read) shows the FSB treating China as a counterintelligence threat. FSB-China cooperation is documented only for border and maritime work and security-chief meetings.

## 3. If a Chinese radio is fitted anyway: the untrusted pipe

Good practice for a Western radio too, and mandatory for Tier A.

* End-to-end encryption and authentication on the Jetson, with Ukrainian-held keys. Never the vendor's crypto.
* No vendor cloud and no OTA updates. Firmware is hash-checked before every flight against a hash computed from a build you own.
* The radio sits on its own network segment behind the Jetson. No key material, no flight parameters and no other traffic crosses it unencrypted.
* MAVLink2 signing on, and the Cube accepts commands only from the Jetson's signed stream.
* A non-Chinese radio is qualified on every airframe as a second source.

Not covered: traffic analysis. Emission time, volume and direction are visible to anyone with a receiver, and a compromised radio can still refuse to transmit. Emission control (`sys` 3b, buffer-and-burst) is the mitigation, and it is a property of how the mesh is flown.

## 4. The independent C2 link stays

The 915 MHz C2 radio was flagged as duplicating the MANET MAVLink path. Verification (`research/r5`) says keep it. ArduPilot's GCS failsafe fires when heartbeats stop on every channel, so with the mesh alone a mesh outage (jamming, routing loss, a Jetson crash if it bridges) is a failsafe event. A second band with no Jetson or mesh software in the path makes loss of one link non-fatal. It costs 14-23 g. Set `FS_GCS_ENABL`, `FS_LONG_ACTN` and `FS_LONG_TIMEOUT` so failsafe needs both links silent. Confidence about 75%.

Open: the C2 radio's receive and transmit budget in the package looks inverted against datasheet figures (receive about 0.1-0.3 W). Band legality for Ukraine (868 or 915 MHz) was not verified.

## 5. Second-source candidates (`research/r7`)

No candidate meets "auditable firmware or Ukrainian-held AES key without vendor crypto" as written. Every credible module (Doodle Labs, DTC/Codan, Microhard, Mobilicom) has closed firmware with vendor-implemented AES. Whether any vendor lets the customer load its own key without a vendor tool is unverified for all of them, and is a written question to each.

* **Doodle Labs Mesh Rider** (Mini-OEM RM-2450: 1.25 W, 36.5 g, 5 V; datasheets state ECCN 5A992, an EAR class, not ITAR): the one candidate with both Ukraine evidence and datasheet numbers. First to bench.
* **Microhard pMDDL2450-SWP:** electrical fit with no 5 V regulator (8-30 V); no Ukraine use found.
* **DTC/Codan BluSDR:** vendor claims Ukraine preference; bands, voltage and export class not verified.
* No Ukrainian-made embedded Ethernet MANET module and no Baltic, Polish, Czech or Swedish drone-scale module was found. Bittium Tough SDR Unmanned exists; its datasheet was not retrievable.

## 6. Silvus export status

The SL5200 and SC4200EP datasheets mark MANET Power Control, Protected Waveform and Interference Cancellation as ITAR-controlled. They give no ECCN for the base radio. A US licence for Ukrainian end use was not confirmed. Motorola Solutions closed its Silvus acquisition on 6 August 2025 (Motorola release); no change to availability for Ukraine was found. Export control of the hardware is the licence holder's question.

## 7. Recommendation

Silvus-class radios on backbone nodes where a licence exists. Chinese radios only on cheap edge nodes, under §3, with a qualified Western second source. Bench Doodle Labs first. Make the first order the bench-test radios (R-RELAY-9), since the Tier A numbers are brochure figures for another maker's part.

## 8. Open items from the component check (`research/r6`)

1. **Temperature floor (budgeted in revision 7, operator decision "budget heaters").** The package flies at -40 C ambient. Component floors found: Jetson module -25 C, Cube Orange+ -10 C, Starlink Mini -30 C. Only the Silvus radios (-40 C) cover it. `fischer26e_env.py` section 8a now budgets the first two: the Jetson and Cube sit in a 5 mm foam box (UA 0.25 W/K, 0.037 kg) with a film heater; in flight the bay's own 20 W holds the Cube's -10 C plus a 5 K margin with no heater (pod air -33.1 C, bay air +46.6 C), and on the ground the film warms the parts from the -40 C soak to -5 C in 30 min at 18.3 W (9.2 Wh) on the umbilical. The Starlink Mini is held by `env`'s cold radome box (R-PD-SL-T). The module datasheet (DS-11105) is still unread, so R-ENV-11 asks for a chamber test. The same box does not close at the hot end (item 2).
2. **Hot end.** The Starlink Mini's 50 C limit equals the +50 C ambient; the Jetson dev kit is rated 0 to 35 C. Revision 7 adds that the closed avionics bay reaches +112 C air on the +50 C day's cruise against the Cube's +55 C maximum and needs a switched path of at least 1.16 W/K (R-ENV-12, open).
3. **Starlink terms (operator decision 2026-10-07: keep, flag as risk).** The Starlink Aviation terms, as reported by the component check (the page itself is blocked from this environment and was not read), say in-motion use is for designated kit models only, exterior installation on an aircraft is prohibited, and use in connection with offensive weapons is restricted. The B tiers keep the Starlink Mini; **Tier A (no Starlink) is the stated fallback** if the terms cannot be met, at the cost of mapping backhaul (108 kbit/s per node). A policy check is required before fielding; this package does not resolve it.
4. **Jetson mass.** 0.25 kg incl. carrier fits only a bare dev-kit board (about 175 g). Rugged enclosed units weigh 0.76-1.57 kg.
5. **Cube mass** is overstated (73 g found vs 0.20 kg), which is conservative. The 5 W budget for FC, GNSS and air data has no published backing and excludes IMU heater power.

## 9. Revision 8: the C2 band, the links under jamming, the handset

* **915 MHz.** `sys.F_C2_HZ` is ASSUMED at 915 MHz. In Ukraine the licence-free short-range band is 863-870 MHz (the European SRD band);
  902-928 MHz is the ITU Region 2 ISM band and 880-915 MHz is the GSM-900 uplink, so a 915 MHz link sits at the top edge of a band the
  cellular network uses and the front-line EW jams. Section 4's argument for keeping the C2 radio (a second band without the Jetson in
  the path) stands; the band itself should be 868 MHz or a licensed allocation, verified against the national frequency allocation
  table (UCRF). Unverified here; `sys` is not edited.
* **Both links jammed together is the design case** (`nav` R-NAV-2): the failsafe actions are Continue on either or both, the sortie
  ends at the rally point on its planned timeline, and no autonomous action leads to the launch site (`modes` section 3). Section 4's
  "set the failsafe so it needs both links silent" is superseded: no link failsafe moves the aircraft at all.
* **EMCON is a command** (`modes` section 5): the mesh and C2 transmitters and the Starlink are keyed off on command or on plan, the
  mission continues silent, the aircraft re-keys on schedule. Traffic analysis (section 3's "not covered") is mitigated by flying
  silent, which the policy now allows.
* **No RC receiver flies on operations** (`modes` section 6): it shares the mesh radio's 2.4 GHz band, it is one more thing to jam and
  to desense, and the aircraft is not hand-flown. The handset exists for the bench and the FBWA flight-test phase on a separate
  parameter overlay (R-MODES-6).
* **The Starlink Mini needs its own GNSS fix and the provider's geofence permission** (`nav` R-NAV-8): neither is computed; both are
  tests and policy checks before fielding. If either fails, the backhaul is the mesh chain at 455 kbit/s per node at most.

Sources: Microhard pMDDL2450 brochure Rev 1.3.0; Silvus SC4400E and SL5200 datasheets; China Law Translate (National Intelligence Law 2017); Lawfare (Tanner, 2017); ASPI Strategist (2018); MOFCOM Announcement No. 31 (2024) via gov.cn; CSIS (16 Dec 2024); Bloomberg via Ukrainska Pravda and Euromaidan Press; Synacktiv (2020); takeonme.org (CVE-2025-2894); Doodle Labs datasheets; ArduPilot Plane parameter lists 4.7.0; full notes in `research/`. Quotes passed through a summarizing fetcher: re-check any you print verbatim.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
