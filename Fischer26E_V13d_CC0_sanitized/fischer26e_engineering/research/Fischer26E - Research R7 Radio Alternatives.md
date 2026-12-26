# R7: Non-Chinese, non-ITAR second-source MANET radios for the relay aircraft

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Research date: 2026-10-07. Web only. Every number below is quoted from the cited page. "NV" means not verified: I could not find it in a source I could open. Where a page was only reached through a summarizing fetch tool (not the raw PDF), that is noted.

Requirement filter: Ethernet to Jetson plus serial/MAVLink2; 1-8 W RF; about 1.4-2.5 GHz or sub-GHz; under 0.3 kg; 9-20 V; -40 to +50 C; auditable firmware or Ukrainian-held AES key without vendor crypto/cloud.

## 1. Headline findings

1. No candidate meets requirement (g) as written. Every credible module (Doodle Labs, DTC/Codan, Microhard, Mobilicom) is closed-firmware with vendor-implemented AES. Only the SiK-based RFD modems have open firmware, and they are serial-only, with no Ethernet. Whether any vendor lets the customer load its own AES key without a vendor tool or licence server is NV for all of them. This has to be a written question to each vendor.
2. The only candidate with both strong Ukraine evidence and datasheet-level numbers is Doodle Labs (Helix / Mini-OEM). Its datasheets state ECCN 5A992 (an EAR classification, not ITAR) for the two Mini-OEM datasheets I could read.
3. DTC/Codan BluSDR is claimed by the vendor to be "Ukraine's preferred drone communications solution". That is vendor press (Codan's DTC unit), not independent confirmation. Its numbers fit the backbone role well, but bands, voltage, temperature and export class are NV.
4. Microhard pMDDL2450-SWP fits the electrical window with no 5 V regulator needed (8-30 V), but I found no evidence of use in Ukraine.
5. No Ukrainian-made drone-mounted MANET module with Ethernet was found. Himera (Kyiv) makes handheld and repeater mesh radios, not an embedded Ethernet module as far as any source shows. Serhii "Flash" Beskrestnov was quoted in April 2026 as saying Ukraine should build its own high-speed mesh modems because Chinese ones go to Russia and Western ones are too expensive, so the gap is acknowledged locally.
6. I found no credible Estonian, Latvian, Lithuanian, Polish, Czech, Swedish, German, Turkish or Taiwanese drone-scale MANET module. Bittium (Finland) Tough SDR Unmanned exists, but its datasheet was not retrievable and it is likely well above 0.3 kg (NV).

## 2. Candidate table

### 2.1 Doodle Labs Mesh Rider (Singapore manufacturing; US-linked company)
| Field | Value |
|---|---|
| Models read | Mini-OEM RM-2450 (datasheet), Mini-OEM RM-5700-2LSX-SA-ST (datasheet), Helix RM-2025-62M3 (datasheet), Smart Radio RM-2025-2LX-SA-ST (ModalAI-hosted datasheet) |
| Band | RM-2450: 2400-2482 MHz. Helix RM-2025-62M3: 1625-2500 MHz in six selectable bands M1-M6. RM-2025-2LX: 1625-1725, 1780-1850, 2025-2110, 2200-2290, 2310-2350, 2400-2500 MHz. Product family also lists L+S, 900+2.4 GHz, M1-M6 |
| TX power | RM-2450: 1.25 W (31 dBm) at MCS 0,8 down to 250 mW (24 dBm) at MCS 7,15. Helix 62M3: 1.3 W (31 dBm) at MCS 0,8. RM-2025-2LX: 2 W (33 dBm) at MCS 0,8; 1.6 W at MCS 3,11 |
| Sensitivity | RM-2450: -93 dBm (MCS 0) to -72 dBm (MCS 15). RM-2025-2LX: -100 dBm (MCS 0, 3 MHz) to -71 dBm (MCS 15, 20 MHz) |
| Throughput | 80 Mbps (20 MHz), 40 / 20 / 12 Mbps at 10 / 5 / 3 MHz (RM-2025-2LX datasheet) |
| Mass | RM-2450: 36.5 g. RM-2025-2LX: 25-30 g. Helix 62M3: 25-40 g depending on mounting. Family page: Nano2 48.3 g, Mini 34 g, OEM 102 g, Wearable 311 g, Boost amplifier 147 g without heatsink |
| DC power | Radio: 5 V +/-5% (RM-2450, RM-5700, Helix 62M3, RM-2025-2L). RM-2450 average 5 W (50% Tx/Rx duty), 8 W peak Tx at max range. This misses the 9-20 V requirement, so a 5 V regulator is needed. Boost amplifier: 36 dBm (4 W), 5.5-30 VDC input |
| Temperature | Industrial -40 to +85 C (all datasheets read) |
| Interfaces | Ethernet 100Base-T, USB-Dev, 1x UART 3.3 V (RM-2450, RM-5700, Helix 62M3). The UART is a raw serial port; MAVLink2 handling by the radio is NV |
| Encryption | RM-2450: 128-bit AES at full throughput; 256-bit AES at 12 Mbps max. RM-5700 / Helix 62M3: "FIPS Certified" AES-256/128. Doodle Labs blog says Helix was developed to FIPS 140-3 level; firmware is Linux-based on Qualcomm 802.11 chipsets. Customer-supplied key / audit of firmware: NV |
| Price | Distributor listing (dasenic.com) RM-2450-12M3: USD 1,370.25, stock shown 1,534 units. Search snippet of the same site showed USD 1,305. The listing's spec block has obvious errors (sensitivity "-167 dBm", "10 Base-T"), so treat as a price hint only. Vendor price list NV |
| Export class (vendor claim) | RM-2450 and RM-5700 datasheets: ECCN 5A992, HS 85256010. Helix 62M3 and RM-2025-2LX datasheets: no ECCN stated. ITAR status: not claimed anywhere I read; no ITAR statement found either way |
| Ukraine evidence | Ukrspecsystems (Ukrainian UAV maker) selected Helix for Mini Shark (defence-industry.eu, 2023-10-27); vendor press says operators sent HD video up to 80 km while avoiding jamming. Defense News 2026-07-20 reports Ukrainian customers use Doodle radios "first" on vehicles with jammers, and Doodle plans US/European third-party production within two years |
| URLs | https://mouser.com/datasheet/2/895/miniOEM_2450-3446604.pdf ; https://mouser.com/datasheet/2/895/miniOEM_5700-3169606.pdf ; https://www.mouser.com/datasheet/2/895/Doodle_Labs_miniOEM_2025_1-3197152.pdf ; https://docs.modalai.com/images/modems/Doodle_Labs_Smart_Radio-RM-2025-2L_Datasheet.pdf ; https://doodlelabs.com/news/new-offerings-expand-flexibility-integration/ ; https://defence-industry.eu/ukrspecsystems-selects-doodle-labs-helix-mesh-rider-radio-for-mini-shark-drones/ ; https://defensenews.com/industry/2026/07/20/doodle-labs-eyes-us-european-production-sites-as-demand-soars-for-jam-resistant-drones |

Note on power: a 2 W (RM-2025-2L) radio plus a 4 W Boost is the route to the 4-8 W end, but I found no datasheet giving Boost mass with heatsink or its Ethernet/serial pass-through behaviour. Boost mass 147 g plus radio 25-40 g is about 0.17-0.19 kg, under the 0.3 kg limit, before enclosure and antennas. Boost temperature range is NV.

### 2.2 DTC (Codan group) BluSDR family
Vendor described by its press as Australian with South Australian production (Codan parent). I recall DTC (Domo Tactical Communications) having UK origins but no source I opened says so, so the country for export-control purposes is NV.

| Field | Value |
|---|---|
| Models | BluSDR-30 (2x1 W), BluSDR-90 (2x5 W), BluSDR-90-UL (10 W), BluSDR-6 (short range, 2x200 mW, 26 g) |
| Band | NV (not on any page I read) |
| TX power | BluSDR-30: 2x1 W COFDM transceivers, 2 W total. BluSDR-90: 2x5 W. BluSDR-90-UL: 10 W. BluSDR-6: up to 2x200 mW |
| Sensitivity, throughput | NV |
| Mass | BluSDR-30: "4oz/110g (core PCB)" on one page; the supplier listing attaches the same 110 g figure to BluSDR-90. The two pages conflict on which model it belongs to, so confirm. BluSDR-6: 26 g. Mass of the "robust" boxed variant NV |
| DC power | BluSDR-30: typically 7 W (one page) or 12 W (Inertial Labs page) IP Mesh; USB-C PD option. BluSDR-6: typically 4 W. Input voltage window NV |
| Temperature | NV |
| Interfaces | BluSDR-30: Ethernet and RS-232, dual USB, RNDIS; SBUS and MAVLink protocols supported (per Inertial Labs page) |
| Encryption | Optional AES-128/256, "accredited to FIPS140-2 for MeshUltra waveforms". Customer key handling NV |
| Mesh | MeshUltra MANET, up to 144 nodes (BluSDR-30) |
| Price | NV |
| Export class | NV (no ECCN, ITAR or UK/Australian listing found) |
| Ukraine evidence | DTC press (reposted by unmannedsystemstechnology.com, 2025-11): BluSDR-6 "recognised as Ukraine's preferred drone communications solution", "battle-proven"; Australian production started for sovereign supply. Vendor claim only; no unit, customer or volume named |
| URLs | https://www.unmannedsystemstechnology.com/company/dtc-codan/blusdr-30/ ; https://inertiallabs.com/products/apnt-assured-positioning-navigation-timing/wideband-ip-radio-modem-blusdr-30/ ; https://www.unmannedsystemstechnology.com/company/dtc-codan/blusdr-6/ ; https://www.unmannedsystemstechnology.com/2025/11/dtc-launches-australian-production-of-battle-proven-blusdr-6-drone-radio-for-defence-sovereignty/ |

### 2.3 Microhard Systems (Canada)
| Field | Value |
|---|---|
| Models | pMDDL2450-SWP; pDDL1800 |
| Band | pMDDL2450-SWP: 2.402-2.478 GHz. pDDL1800: 1810-1850 MHz |
| TX power | Both up to 30 dBm (1 W) |
| Sensitivity | pMDDL2450-SWP: -99.5 dBm (BPSK 1/2, 8 MHz MIMO) to -102.5 dBm (4 MHz MIMO). pDDL1800: -101 dBm (2 MHz) to -76 dBm (8 MHz) |
| Throughput | Both: up to 25 Mbps iperf at 8 MHz channel; 2 Mbps at 4 MHz (2450-SWP) |
| Mass | pMDDL2450-SWP about 37 g. pDDL1800: about 10 g OEM, about 175 g enclosed |
| DC power | pMDDL2450-SWP 8-30 VDC. pDDL1800 7-30 VDC. Both cover 9-20 V directly. Consumption NV |
| Temperature | -40 to +85 C (both) |
| Interfaces | 10/100 Ethernet; RS232 serial (pDDL1800 also lists TTL serial 300 bps-921 kbps and dual Ethernet); USB on 2450-SWP |
| Encryption | 128-bit AES, optional 256-bit AES; brochures state encryption "requires export permit" |
| Mesh | pMDDL2450-SWP: point-to-point, point-to-multipoint and mesh. pDDL1800: mesh listed as "future" (not available) |
| Price | NV |
| Export class | Canadian vendor; brochures only say encryption needs an export permit. Canadian/US ECCN stated by vendor: NV |
| Ukraine evidence | None found. Searches returned no Microhard-in-Ukraine source |
| URLs | https://microhardcorp.com/brochures/pMDDL2450-SWP.Brochure.Rev.1.0.1.pdf ; https://www.microhardcorp.com/brochures/pDDL1800.Brochure.Rev.1.0.0.pdf |

### 2.4 Mobilicom (Israel; Nasdaq/ASX listed; country not stated on the page I read)
| Field | Value |
|---|---|
| Model with numbers | SkyHopper PRO Micro (everythingrf.com) |
| Band / TX | 2.3-2.7 GHz; 0.2-1 W |
| Sensitivity, rate | -101 dBm; 0.95-6.4 Mbps; 2x2 MIMO, OFDM TDD |
| Mass / power | 62 g; 6-20 VDC; 12-13 W consumption |
| Temperature | -20 to +45 C. Fails the -40 C requirement |
| Interfaces | RS232 and MMCX only. No Ethernet listed, which fails requirement (a) |
| Encryption | AES-128 |
| Mesh | Point-to-point, point-to-multipoint, swarm UAV |
| Other lines | MCU-30 / MCU-200 mesh units: 75 MHz-5.9 GHz SDR, "ICE" security suite, NDAA compliant; TX power, mass and interfaces NV |
| Price, export class | NV |
| Ukraine evidence | None found; its disclosed customers are US drone makers |
| URLs | https://www.everythingrf.com/products/data-links/mobilicom/946-2728-skyhopper-pro-micro ; https://www.unmannedsystemstechnology.com/2022/11/cybersecure-mesh-networking-for-drones-robotics/ |

### 2.5 Persistent Systems Wave Relay (US)
| Field | Value |
|---|---|
| Embedded module | Mass 90.7 g; 8-28 VDC; up to 10 W output, 3x3 MIMO; 500 kbps-20 Mbps; AES-256 CTR with SHA-256 HMAC |
| Band, temperature, interfaces | NV on the page read |
| Export class | NV. I found no statement either way; the claim in the brief that it may be ITAR is neither confirmed nor refuted |
| Ukraine evidence | Only that it joined the U.S.-Ukraine Business Council and says it is seeking dialogue with Ukrainian stakeholders. No deployment evidence |
| Price | NV |
| URLs | https://www.unmannedsystemstechnology.com/company/persistent-systems/embedded-module/ ; https://usubc.org/?p=63261 |

### 2.6 Rajant Kinetic Mesh (US)
ES1 BreadCrumb: 455 g, 9-30 VDC passive PoE, 2.4 GHz and 4.9/5 GHz bands, 29 dBm +/-2 dB, Gigabit Ethernet, operating ambient -40 to +60 C, NSA Suite B algorithms implemented but not certified. Fails mass (0.455 kg > 0.3 kg), has no serial port in the sheet, and sits outside the preferred bands. Lighter DX2 specs NV. ECCN and Ukraine use NV. URL: https://rajant.com/wp-content/uploads/2025/08/Rajant_SpecSheet_ES1_082625.pdf

### 2.7 CreoMagic CNT-M2 (country not stated on the page; I believe Israel but did not verify)
UHF 340-470 MHz, UHF 800-1000 MHz, S-band 2200-2400 MHz, C-band 5600-5800 MHz; 100 mW-1 W; 100-120 g; up to 40 Mbps at 16 MHz; self-forming mesh up to 64 nodes; "end-to-end encryption". Voltage, temperature, interfaces (page says Layer 2), price, export class and Ukraine use: NV. URL: https://www.unmannedsystemstechnology.com/company/creomagic-ltd/cnt-m2-transceiver-module/

### 2.8 Ukrainian-made
- Himera (Kyiv): G1 Pro handheld about 300 g; B1 autonomous repeater (up to 20 km, up to 14 days on battery); R1 and E1 IP repeaters. AES-256 claimed, with optional Quantropi (Canadian) layer; mesh/MANET. Ukrainian users named (1st Separate Brigade, National Guard, others). Band, power, price, Ethernet, voltage and temperature NV. Not an airborne OEM module as far as any source says. URLs: https://www.pravda.com.ua/eng/news/2025/12/02/8009944 ; https://euromaidanpress.com/?p=412760
- Coalas Tech: 370-530 MHz encrypted control/video link, claims 15,000+ UAVs equipped, modules made in Ukraine. This is a control link, not shown to be MANET or Ethernet. URL: https://oboronka.mezha.ua/en/coalas-tech-alternativa-kitayskomu-zv-yazku-fpv-307627/
- Context: Euromaidan Press, 2026-04-29, quoting Beskrestnov, says Ukraine needs its own high-speed mesh modems. URL: https://euromaidanpress.com/2026/04/29/ukraine-needs-to-build-its-own-high-speed-mesh-tech-as-china-is-russias-supplier-and-western-modems-are-too-expensive/

### 2.9 Open source and low-rate options
| Option | What the sources show | Fit |
|---|---|---|
| RFD900x / RFD868x (RFDesign, Australia) | 902-928 MHz FHSS (US band); 0-30 dBm; 14 g; 5 V; -40 to +85 C; UART only; 4-500 kbps; SiK open-source firmware with proprietary multipoint variant; "asynchronous non-hopping mesh" via separate firmware. Datasheet documents no encryption. 868 MHz variants exist (irlock.com listing); datasheet not read. | Only auditable-firmware option, but no Ethernet and low rate. Fits MAVLink telemetry backup only |
| 3DR Radio 2 (Wi-Fi HaLow) | Sub-1 GHz (902-928 MHz US); up to 23 dBm; 5-50 g by variant; 3.6-5.5 V; Ethernet on ACCESS/PLUS variants; mesh supported; WPA2; 0.15-13.5 Mbps; about 26 km at lowest rate. Firmware openness not stated. Company country not stated on the page. | Below 1 W; weak on power |
| Lilygo T-HaLow relay (DragonBridge) | Hobby relay chain, 1.6 km between drones, Ethernet bridging on each drone | Proof of concept only |
| Meshtastic / LoRa | Presets from 0.34 kbps (Long Moderate) to 21.88 kbps (Short Turbo); EU 868 MHz limit +27 dBm ERP | Position and tiny messages only; not usable for MAVLink2 plus Jetson traffic |
| OpenWifi, OpenIPMesh, mLRS mesh | Not researched to a usable level; no datasheet, mass, power or Ukraine evidence retrieved. NV | Unassessed |

URLs: https://cdn.hackaday.io/files/276031180966752/RFD900x DataSheet.pdf ; https://docs.3dr.com/telemetry/3dr-radio-2 ; https://www.rtl-sdr.com/dragonbridge-streaming-iq-data-over-802-11ah-halow-via-two-relay-drones/ ; https://meshtastic.org/docs/overview/radio-settings/

## 3. Ranking

### Backbone (1-8 W, Ethernet + serial, relay duty)
1. Doodle Labs Helix / Mini-OEM, with Boost amplifier if more than 2 W is needed. Best evidence in Ukraine (named Ukrainian integrator, press from Defense News). Datasheet-level mass, temperature and interfaces all pass; ECCN 5A992 stated on two datasheets. Trade-offs: 5 V supply only (needs a regulator for 9-20 V); closed Linux firmware with FIPS-certified vendor crypto; price roughly USD 1.3-1.4k at a distributor (comparable to Silvus at EUR 2.5-3.5k only in the sense of being cheaper); Singapore/US supply chain with its own export licensing; MAVLink2 handling NV; 2 W is the highest single-radio figure I found without an amplifier.
2. DTC/Codan BluSDR-30 or BluSDR-90. Closest to the stated power and interface needs (Ethernet, RS-232, MAVLink, 2 W to 10 W options, 110 g core PCB). Trade-offs: no stated band, voltage, temperature or export class; Ukraine claim is vendor marketing; extra mass for housing and cooling at 10 W; closed MeshUltra waveform and FIPS-accredited crypto.
3. Microhard pMDDL2450-SWP (with pDDL1800 as a 1.8 GHz option once mesh ships). Meets voltage (8-30 V), temperature, Ethernet plus serial, 1 W, 37 g and has stated mesh mode. Trade-offs: capped at 1 W; 2.4 GHz is crowded and jammed in Ukraine; pDDL1800 has no mesh yet; no Ukraine evidence; encryption needs a Canadian export permit; closed firmware.

### Edge nodes (lowest mass, 1 W-class)
1. Doodle Labs Mini-OEM (36.5 g, 1.25 W, -40 to +85 C, Ethernet and UART). Same trade-offs as above.
2. Microhard pMDDL2450-SWP (37 g, native 8-30 V).
3. RFD868x/900x SiK-based modem (14 g, open firmware) as a MAVLink-only telemetry fallback, not a replacement for the Ethernet backbone. A CreoMagic CNT-M2 (100-120 g, up to 1 W, 64-node mesh) is the alternative if its missing details (voltage, temperature, Ethernet, country, export class) can be confirmed.

Dropped: Mobilicom SkyHopper PRO Micro (no Ethernet; -20 C floor); Rajant ES1 (455 g); Persistent embedded module (90.7 g is fine but classification and band NV, and it is US with unknown ITAR status); Meshtastic (rate).

## 4. What I could not verify
- Any vendor allowing a customer-held AES key with no vendor crypto, cloud or licence server. Applies to all of the above.
- ITAR versus EAR for Persistent Systems, Rajant, Mobilicom, CreoMagic, DTC/Codan and Microhard; only Doodle Labs gave ECCN 5A992, and only on the 2450 and 5700 Mini-OEM datasheets.
- Whether an EAR 5A992 item can be shipped to Ukraine without a licence; I did not research licence exceptions.
- DTC BluSDR band, voltage, temperature and which model the 110 g figure belongs to; DTC country of origin.
- Doodle Labs Boost mass with heatsink, temperature range and serial pass-through; vendor price list.
- Microhard and Mobilicom use in Ukraine (none found).
- Bittium Tough SDR Unmanned datasheet (page had no numbers); Rajant DX2 numbers; Persistent band, temperature and interfaces.
- Any Baltic, Polish, Czech, Swedish, German, Turkish or Taiwanese module (searches returned none of drone scale).
- OpenWifi, OpenIPMesh and mLRS-mesh feasibility.
- Fetch limits: most data came through a summarizing fetch tool, not the raw PDFs; doodlelabs.com product pages and the kb.doodlelabs.com library were blocked or redirected, so Doodle numbers come from Mouser/ModalAI-hosted datasheets. The distributor page for price shows spec errors.
