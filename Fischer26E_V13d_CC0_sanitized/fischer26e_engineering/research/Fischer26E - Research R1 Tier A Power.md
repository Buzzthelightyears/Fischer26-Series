# Tier A MANET radio (pMDDL2450 class) - DC power draw research

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Date: 2026-10-07. Method: web only (WebSearch/WebFetch). Direct curl was blocked by the proxy, and WebFetch returns model-summarised text, so every "quote" below is what the fetch returned for that page. Treat them as near-verbatim, not byte-exact. Re-check against the PDF before printing in a deliverable.

## 1. Bottom line

- The 6 W assumption is LOW for continuous 1 W 2x2 MIMO transmit. It is roughly right only as a duty-cycled average.
- Recommended planning value: 8 W continuous (range 6-11 W), with an 11 W peak/thermal and PDU/BEC sizing figure.
  - Receive/idle: about 2-5 W.
  - Transmit at 1 W: about 8-11 W.
- Confidence: medium (about 65%) for "8 W continuous, 11 W peak". Low for any Microhard-specific figure, because I found no vendor-printed pMDDL2450 consumption number.
- If an assumption must be kept, label it "6 W = duty-cycled average (about 50% TX), NOT continuous TX".

## 2. What I could NOT find (be explicit in the package)

- No Microhard-published DC consumption (W, or mA at V) for pMDDL2450, pMDDL2450-ENC, pMDDL2450-SWP or pDDL2450, in receive, idle or transmit.
  - Checked: Brochures pMDDL2450 Rev 1.3.0, pMDDL2450-SWP Rev 1.0.1, pDDL2450 Rev 1.4.x, pDDL1800 Rev 1.0.0, pMDDL1621 Rev 1.0.3, pMDDL1624 Rev 1.0.5. None print power consumption.
  - The brochure "Low Power Consumption" bullet carries no number.
  - The 15-page FCC operating manuals (pMDDL2450 on manualslib/fccid) have no electrical specs. Their table of contents is only: Output Power Level, Installation, antennas, Appendix A.
  - Microhard's real hardware manual and spec table sit behind support.microhardcorp.com (login portal). I could not reach them.
- The ModalAI "Power Consumption" table exists at https://docs.modalai.com/microhard-add-on-datasheet/#power-consumption. A ModalAI staff post says it covers the modes "but nothing above 30dBm" (https://forum.modalai.com/post/14808).
  - The page text I could retrieve is cut off at the "Part Numbers" heading (53,938 chars), so I could NOT read the table.
  - It is the best likely source of vendor-adjacent numbers. Open it in a browser, or ask ModalAI.
- No Doodle Labs nano-OEM 2.4 GHz power figure. The Mouser/DigiKey PDFs returned no text. I did get the Mini-OEM 2.4 GHz figure (below).
- No published numbers for SIYI, Skydroid, Hualong, CUAV or Holybro MANET boards. None found.
  - Holybro sells Microhard P900 serial radios, not 2.4 GHz MANET.
  - SIYI and Skydroid products surfaced were analog/digital video links, not MANET.
- No EUR 80-200 clone with a printed datasheet. The cheap Chinese sellers found (iWave, SFGT, Sinosun, Radioforce, LinkAV) are priced differently (see section 4).
- Mobilicom MCU-30/100 power figures: not found. Only SkyHopper PRO Micro was found.

## 3. Microhard pMDDL2450 family: what IS published

| Item | Value | Source |
|---|---|---|
| Supply, OEM module | "Digital Voltage = 3.3V / RF Voltage = 5V" (pMDDL1621/1624 brochures); the pMDDL2450 brochure (Rev 1.3.0) shows the same split | https://www.microhardcorp.com/brochures/pMDDL2450.Brochure.Rev.1.3.0.pdf ; https://microhardcorp.com/brochures/pMDDL1621.Brochure.Rev.1.0.3.pdf |
| Supply, motherboard/ENC | "7 - 30 VDC" | pMDDL2450 Rev 1.3.0 |
| Supply, SWP | "8 - 30 VDC" | https://microhardcorp.com/brochures/pMDDL2450-SWP.Brochure.Rev.1.0.1.pdf |
| Weight | OEM "Approx. 7 grams", motherboard "Approx. 50 grams", enclosed "Approx. 165 grams"; SWP "~37 grams" | Rev 1.3.0 ; SWP brochure |
| Tx power | "Adjustable total transmit power (up to 1W)"; "Total Tx Power (dBm) +/- 1dB" 27-30 dBm by modulation | Rev 1.3.0 |
| Sensitivity | "Optimal MRC Sensitivity (dBm)" -81 to -102.5 dBm by modulation/channel width | Rev 1.3.0 |
| Throughput | "Up to 25 Mbps Iperf Throughput @ 8 MHz channel (-78 dBm)"; "Up to 2 Mbps IPerf Throughput @ 4 MHz channel (-102 dBm)" | Rev 1.3.0 |
| Consumption | "Low Power Consumption" (marketing bullet only, no number) | https://microhardcorp.com/pMDDL2450.php |

Related Microhard modules:
- pDDL1800: OEM "7 - 30 VDC", OEM about 10 g, enclosed about 175 g, 27-30 dBm, sensitivity -96 to -101 dBm (https://www.microhardcorp.com/brochures/pDDL1800.Brochure.Rev.1.0.0.pdf).
- pMDDL1621: OEM about 15 g, enclosed about 275 g, up to 1 W.
- pMDDL1624: "up to 2W total" in the 1625-2110 MHz bands, 27-33 dBm in the 2200-2500 MHz bands, about 15 g OEM (https://www.microhardcorp.com/brochures/pMDDL1624.Brochure.Rev.1.0.5.pdf).
- None of these brochures print consumption.

Indirect evidence that a pMDDL2450 is a hot, multi-watt part (not a quantified figure):
- ModalAI says its USB carrier "designed for the 30dBm max power modes" and that the pMDDL2350 (4 W/36 dBm) browns it out. It also says the problem "does not appear when a lower power module like the pmDDL2450 is installed in the same carrier board" (https://forum.modalai.com/topic/3116/power-supply-brownout-w-the-microhard-carrier-usb-dongle.md).
- ARK's Microhard carrier takes "5.5V-55V battery input", 18 g (https://arkelectron.com/?p=1792).
- Auterion Data Link Module (Microhard) power input is "6.4V - 30V" (https://docs.auterion.com/hardware-integration/skynode/peripherals/data-link-module).
- The accio.com page quotes "power consumption (typically 2.5-4W operational)" for the PMDDL2450. It states this as editorial text, not vendor data, and gives no source. DO NOT USE it. It also conflicts with every measured analogue below.

## 4. Best quantitative analogues (published or measured draw)

### 4a. UAVOS pMDDLRadio (Microhard pMDDL-module-based, multi-band incl. 2450 MHz) - the closest real measurement
Source: https://www.uavos.com/images/brochures/pMDDLRadio_technical_manual_3_2_2023.pdf. It describes an "advanced high-power long-range broadband COFDM communication system for UAV" based on Microhard pMDDLxxxx modules (900/1800/2350/2450/2550 MHz; max 30 dBm with MIMO disabled).

Quoted lines:
- "Current at 24 VDC (RFout = OFF, with LAN link) 0.13 A (2.98 W)"
- "Current at 24 VDC (RFout = OFF, with LAN, w. STM32) 0.18 A (4.2 W)"
- "Current at 24 VDC (RFout = 7 dBm, w/o iperf test, w/o STM32) 0.14 A (3.4 W)"
- "Current at 24 VDC (RFout = 7 dBm, iperf test) 0.29 A (6.8 W)"
- "Current at 24 VDC (RFout = 30 dBm, iperf test) 0.45 A (11 W)"
- "Power consumption max - 12W" (mechanical drawing)
- Supply range "7 ... 58 VDC" absolute; "12 VDC ... 40 VDC" recommended (best heating performance).
- Weight: OEM "20 g (0.7 oz) ±10%"; enclosure "90 g (3.175 oz) ±10%".

Caveats:
- This includes the UAVOS carrier board: wide-range DC/DC (about 24 V to 5 V/3.3 V), LAN PHY and an optional STM32.
- It is not necessarily the 2450 band variant.
- It is the best proxy for what a pMDDL2450 plus a carrier draws at full 30 dBm: about 11 W at 24 V. The RF-off baseline is 3-4 W.

### 4b. Doodle Labs Mini-OEM Mesh Rider, 2400-2482 MHz, 2x2 MIMO (vendor datasheet)
Source: https://mouser.com/datasheet/2/895/miniOEM_2450-3446604.pdf
- "Average 5W (50% Tx/Rx duty cycle), 8W Peak Tx power @ max range, 2W Rx mode"
- Input "5V ± 5%"
- Weight "36.5 grams"
- Tx power "1.25W (31 dBm) @ MCS 0,8" down to "250mW (24 dBm) @MCS 7,15"
- Sensitivity -93 dBm (MCS 0) to -72 dBm (MCS 15)
- Dimensions: baseband 47x28x5 mm plus RF board 46x51x6.5 mm

Notes:
- This is a 1 W-class 2.4 GHz 2x2 MANET at a 5 V module input.
- 8 W peak at 5 V means about 1.6 A.
- Doodle Labs' own average of 5 W assumes a 50% TX/RX split. Continuous TX is 8 W.
- Nano OEM 2.4 GHz (RM-2450-11N3): vendor power figure not retrieved. DigiKey lists it as 5 V, 30 dBm, about 1.3 kEUR; dasenic lists it at USD 1,881.

### 4c. Mobilicom SkyHopper PRO Micro (2x2 MIMO, 2.3-2.7 GHz)
Source: https://www.everythingrf.com/products/data-links/mobilicom/946-2728-skyhopper-pro-micro
- Tx "0.2 to 1 W"
- Power consumption "12 to 13 W"
- Supply "6 to 20 VDC"
- Weight "62 g"
- Sensitivity -101 dBm
- Data rate 0.95-6.4 Mbps
- 2x2 MIMO, TDD OFDM

Notes:
- Third-party aggregator listing, not the vendor datasheet.
- The wording is ambiguous: 12-13 W is probably the maximum/peak figure.
- It is the highest figure in the set. It shows 1 W-class Western MANET modules are not in the 2-6 W regime.

### 4d. Chinese-built mesh modules (closest to "what Ukrainian builders will fit"; none is a 2.4 GHz 1 W part with a datasheet, but all are the same class)

| Product | Band / Tx | Draw | Mass | Source |
|---|---|---|---|---|
| iWave FD-6100 (Shenzhen OEM) | 2.4 GHz band incl.; "23dBm±2 (2w or 10w on request)", i.e. about 0.2 W | "Power Consumption: 5Watts", "DC12V"; the Specs PDF lists 3.7-4.35 V module rails | 50 g | https://www.iwavecomms.com/ip-mesh-oem-digital-data-link-for-ugv-wireless-transmitting-video-and-control-data-product/ ; https://www.iwavecomms.com/uploads/FD-6100-Specs.pdf |
| iWave FD-7800 | 1.4 GHz/600 MHz, 23 dBm (200 mW) | "5Watts" (page also says "consuming only 3W of input power" for 200 mW out); "DC5-32V" | 33 g | https://www.iwavecomms.com/mimo-mesh-module-for-unmanned-system-uav-ugv-sending-video-data-product/ |
| iWave FD-605MT | 1.4 GHz/800 MHz, 33 dBm (2 W), MIMO 1T2R | "POWER CONSUMPTION 12watts", "DC12V-24V" | 150 g | https://www.iwavecomms.com/30km-drone-long-range-tcpipudp-30mbps-transmitter-2watts-22-mimo-ip-mesh-link-product/ |
| Radioforce/RFOB-302 OEM | 2000-2500 MHz option; "30dBm X 2 Channels" (1 W per chain) | "Typical 8W", "DC in 9-14V"; USD 3,000-4,000, MOQ 2 | 105 g | https://radioforce.en.made-in-china.com/product/QUNpkWYEYehX/China-OEM-communication-module-drone-UAV-handheld-mimo-ip-mesh-Radio.html |
| Sinosun MimoMesh Airborne (2 W x 2 chains, S-band 2.0-2.7 GHz option) | 2 W x 2 | "Operation 1-2A / Standby 0.4-0.6A @ 12V", i.e. about 12-24 W operating, 5-7 W standby; 9-24 VDC | 279 g+ | https://www.sz-wds.com/product/mmar/ |
| SFGT HF0202UO (Shenzhen Safe Guard) | 1.4 GHz, "0.5w-2w(adjustable)" | "Working current: 1.2A", "DC11V-24V" (about 13-29 W) | 460 g | https://www.asmag.com/product_detail.aspx?id=41957 |
| Generic "Broadband IP Mesh Radio Module" | 70 MHz-6 GHz, Tx not stated | "7.0~15.0VDC/1.5A" (supply rating) | 38 g | https://www.videowirelesstransmitters.com/sale-40767235-broadband-ip-mesh-radio-module-light-weight-small-size.html |

Notes:
- These are vendor-claimed numbers from Chinese catalogue/B2B pages. Treat them as indicative only.
- The cheap 200 mW Chinese modules already claim 5 W. A real 1 W (30 dBm, 2 chains) Chinese clone at 8 W (Radioforce) is consistent with the Doodle Labs figure.
- Claimed 10-30 km EUR 80-200 boards likely ship with a 5-12 V input and a rating of about 1.5-2 A (see the 1.5 A listing above).
- I found no verifiable EUR 80-200 listing with a printed 2.4 GHz 1 W power figure. The price points on the pages above are different: LinkAV USD 99-999 but 380 g/1.3-1.5 GHz; RFOB-302 USD 3,000-4,000.

## 5. Is 6 W continuous conservative, right, or low?

Physics sanity check:
- 1 W RF out (30 dBm total, 2 chains) with 2x2 PAs at 25-35% PA+driver efficiency means 3-4 W of DC for the RF chain alone.
- Add baseband SoC/DSP, Ethernet PHY, DC/DC losses and (if enclosed) a fan: 3-4 W baseline in receive.
- That gives a transmit total of about 7-11 W, matching the data above.

Measured/claimed points for about 1 W-class 2.4 GHz MANET:

| Source | Rx / idle | Continuous TX at about 1 W | Average |
|---|---|---|---|
| UAVOS (incl. carrier) | 3.0 W (RF off, LAN link) | 11 W | - |
| Doodle Mini-OEM | 2 W | 8 W | 5 W at 50% duty |
| Mobilicom Micro | - | 12-13 W | - |
| Radioforce RFOB-302 | - | 8 W typical | - |
| Sinosun 2x2 W (2 W/chain) | 5-7 W standby | 12-24 W operating | - |

Verdict:
- LOW for continuous full-power transmit (by 25-45% versus 8-11 W).
- About right as a time-averaged TDD relay load (50% TX): the Doodle average is 5 W and the UAVOS mid-point is about 7 W.
- Not conservative.

## 6. Recommended package values

| Use | Value | Note |
|---|---|---|
| Continuous, energy/endurance budget (radio always keyed, MIMO 1 W) | 8 W | Matches Doodle peak 8 W and RFOB-302 "typical 8 W" |
| Peak / PDU, BEC, thermal design | 11 W | UAVOS 11 W at 24 V iperf; Mobilicom 12-13 W; allow 12 W for a worst-case clone |
| Receive/idle floor | 3 W (range 2-5 W) | UAVOS RF-off 3 W; Doodle Rx 2 W; Sinosun standby 5-7 W is a 2 W/chain part |
| Duty-cycled mission average (relay about 50% TX) | 5-6 W | Keep the existing 6 W only if labelled this way |
| Supply rail check | 5 V module: about 1.6-2.2 A at 8-11 W | ARK carrier (5.5-55 V), Microhard ENC (7-30 V) and Auterion (6.4-30 V) all cover a 12 V/24 V bus; pick the bus voltage accordingly |

Mass and sanity numbers: pMDDL2450 enclosed is 165 g, OEM 7 g, motherboard 50 g. Clones range 33-150 g (iWave), 105 g (RFOB-302), 62 g (Mobilicom Micro), 36.5 g (Doodle Mini-OEM). An enclosure plus heatsink for an 8-11 W part is a mass and cooling cost, not a rounding error.

Confidence:
- 8 W continuous / 11 W peak: medium (about 65%). It rests on four independent analogues clustering at 8-13 W.
- Microhard-specific figure: low. Resolve by (a) reading the ModalAI power table in a browser at https://docs.modalai.com/microhard-add-on-datasheet/#power-consumption, or (b) logging the actual radio on a lab supply with an iperf test at 30 dBm.

## 7. Follow-ups worth doing
1. Open the ModalAI table in a browser, or log in to support.microhardcorp.com for the manual's hardware specification table.
2. Bench-measure any clone at 1 W with iperf. Clones may not hold 30 dBm total.
3. Ask Mobilicom or Doodle Labs for the nano-OEM 2.4 GHz figure if a smaller Western reference is wanted.
