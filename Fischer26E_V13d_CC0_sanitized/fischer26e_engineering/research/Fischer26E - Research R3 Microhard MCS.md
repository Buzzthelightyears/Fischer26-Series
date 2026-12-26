# Microhard pMDDL2450 family: full MCS / sensitivity / throughput table and free-space range

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Date: 2026-10-07. Web research only.

## Method note
The Rev 1.3.0 brochure of the pMDDL2450 contains the full per-modulation tables (8 MHz and 4 MHz, MIMO ON and OFF). The package therefore holds only two modulation points by choice (or by reading only the summary lines); the source prints eight per bandwidth. Extraction was done with WebFetch (an LLM summariser over the PDF text; raw curl to microhardcorp.com is blocked by the egress proxy with a 403 policy denial, not retried). Values were cross-checked across three independent fetches (Rev 1.3.0, ARK-hosted Rev 1.2.0, pMDDL2450-SWP Rev 1.0.1) plus the pMDDL2550 and pMDDL1624 brochures; the 4 MHz MIMO ON columns agree exactly. I did not view the PDF pages as images, so verify against the PDF before quoting in a deliverable.

## A. pMDDL2450 (the package's radio), conducted 30 dBm class
Source: https://www.microhardcorp.com/brochures/pMDDL2450.Brochure.Rev.1.3.0.pdf (same numbers in https://arkelectron.com/wp-content/uploads/2021/02/pMDDL2450.Brochure.Rev_.1.2.0.pdf for 4 MHz ON, and in https://microhardcorp.com/brochures/pMDDL2450-SWP.Brochure.Rev.1.0.1.pdf for 8/4 MHz ON endpoints and 4 MHz OFF endpoints).
Columns: "IPerf throughput" (Mbps), "Optimal MRC sensitivity" (dBm), total Tx power (dBm). Only 8 MHz and 4 MHz exist for this module; no 1.75/3.5/5/7/10/14/20 MHz rows.

### A1. 2x2 MIMO ON
| BW | Modulation | Throughput Mbps | Sens. dBm | Tx dBm |
|---|---|---|---|---|
| 8 | BPSK 1/2 | 3 | -99.5 | 30 |
| 8 | QPSK 1/2 | 5.9 | -98 | 30 |
| 8 | QPSK 3/4 | 8.8 | -96 | 30 |
| 8 | 16QAM 1/2 | 11.6 | -92 | 30 |
| 8 | 16QAM 3/4 | 17.1 | -90 | 30 |
| 8 | 64QAM 2/3 | 22.8 | -85 | 30 |
| 8 | 64QAM 3/4 | 25.5 | -83.5 | 30 |
| 8 | 64QAM 5/6 | 27.8 | -81 | 30 |
| 4 | BPSK 1/2 | 1.51 | -102.5 | 30 |
| 4 | QPSK 1/2 | 2.98 | -101 | 30 |
| 4 | QPSK 3/4 | 4.4 | -99 | 30 |
| 4 | 16QAM 1/2 | 5.8 | -95.5 | 30 |
| 4 | 16QAM 3/4 | 8.6 | -93 | 30 |
| 4 | 64QAM 2/3 | 11.4 | -88 | 30 |
| 4 | 64QAM 3/4 | 12.8 | -86 | 30 |
| 4 | 64QAM 5/6 | 14 | -83.5 | 30 |

### A2. MIMO OFF (single stream)
| BW | Modulation | Throughput Mbps | Sens. dBm | Tx dBm |
|---|---|---|---|---|
| 8 | BPSK 1/2 | 3 | -96.5 | 30 |
| 8 | QPSK 1/2 | 5.8 | -95 | 30 |
| 8 | QPSK 3/4 | 8.6 | -93 | 30 |
| 8 | 16QAM 1/2 | 11.5 | -89 | 30 |
| 8 | 16QAM 3/4 | 16.9 | -87 | 30 |
| 8 | 64QAM 2/3 | 22.2 | -82 | 28 |
| 8 | 64QAM 3/4 | 24.7 | -80.5 | 28 |
| 8 | 64QAM 5/6 | 27.4 | -78 | 27 |
| 4 | BPSK 1/2 | 1.5 | -99.5 | 30 |
| 4 | QPSK 1/2 | 2.9 | -98 | 30 |
| 4 | QPSK 3/4 | 4.3 | -96 | 30 |
| 4 | 16QAM 1/2 | 5.7 | -92.5 | 30 |
| 4 | 16QAM 3/4 | 8.4 | -90 | 30 |
| 4 | 64QAM 2/3 | 11.3 | -85 | 28 |
| 4 | 64QAM 3/4 | 12.5 | -83 | 28 |
| 4 | 64QAM 5/6 | 14 | -80.5 | 27 |

The Tx column is Microhard's per-modulation total Tx power; the 28/27 dBm entries appear only in the MIMO OFF tables (MIMO ON is 30 throughout on the pMDDL2450 per the extraction; the SWP brochure's endpoint text agrees: 30 dBm at 64QAM 3/4 and 5/6 MIMO ON, "27.4 / -78 / 27" for 8 MHz OFF 64QAM 5/6).

### Resolving the 2 vs 12.5 Mbps inconsistency at 4 MHz
- (Inference, not stated by Microhard) "Up to 2 Mbps IPerf Throughput @ 4 MHz channel (-102 dBm)" appears not to be a maximum. It is paired with a sensitivity of -102 dBm, i.e. the BPSK 1/2 row (1.51 Mbps at -102.5 dBm), rounded up. The companion line "Up to 25 Mbps Iperf @ 8 MHz (-78 dBm)" is likewise tied to a sensitivity (the MIMO-OFF 64QAM-5/6 -78 dBm point, about 25-27 Mbps). Both lines are headline marketing numbers each quoted at the weakest-signal / end of the table, and the 2 Mbps one is simply a loose summary of the BPSK 1/2 row.
- The real 4 MHz maximum is 14 Mbps (64QAM 5/6) in the table of the same document. 12.5 Mbps (pDDL2450 Rev 1.4.1, 4 MHz, 64QAM 3/4) is an interior table row, not a contradiction; the pMDDL2450 table has 12.8 (MIMO ON) and 12.5 (MIMO OFF) at that same row. The "2 Mbps" should not be used as a capacity limit.

## B. Sibling products (same sensitivity set, different Tx power / throughput)
- pMDDL2450-SWP Rev 1.0.1 (https://microhardcorp.com/brochures/pMDDL2450-SWP.Brochure.Rev.1.0.1.pdf): same tables as A (8 MHz ON 3 / -99.5 ... 25.5 / -83.5 at 30 dBm; 4 MHz ON 1.51 / -102.5 ... 14 / -83.5; OFF endpoints identical). Only endpoints were echoed by the extraction; interior rows not independently confirmed.
- pMDDL2550 Rev 2.0.1 (https://microhardcorp.com/brochures/pMDDL2550.Brochure.Rev.2.0.1.pdf), 2.500-2.570 GHz: sensitivity and throughput identical to A; Tx power higher: MIMO ON 8 MHz 34 dBm for BPSK-16QAM1/2, 31 for 16QAM 3/4, 30 for 64QAM; MIMO OFF 31/30/28/27.
- pMDDL1624 Rev 1.0.5 (https://www.microhardcorp.com/brochures/pMDDL1624.Brochure.Rev.1.0.5.pdf): same sensitivities (MIMO ON), but lower throughput (8 MHz BPSK 3.1 ... 64QAM 5/6 21.0 Mbps; 4 MHz 1.57 ... 10.0 Mbps) and Tx up to 33 dBm. Six bands including 2400-2500 MHz.
- pDDL2450 Rev 1.4.1 (https://microhardcorp.com/brochures/pDDL2450.Brochure.Rev.1.4.1.pdf), an older/different product with WORSE sensitivity and three bandwidths. Tx 30 dBm (BPSK/QPSK), 29 (16QAM), 27 (64QAM), +/-1 dB. Not interchangeable with A.
  - 8 MHz: 3/-96, 6/-94, 9/-91, 12/-88, 17/-85, 23/-80, 25/-78, 28/-76 (BPSK1/2 ... 64QAM5/6; Mbps / dBm)
  - 4 MHz: 1.5/-99, 3/-98, 4.5/-96, 6/-92, 9/-88, 11.5/-83, 12.5/-82, 14/-80
  - 2 MHz: 0.78/-101, 1.5/-100, 2.2/-97, 2.9/-93, 4.3/-90, 5.5/-86, 6/-84, 6.5/-82
  (A 2 MHz mode with a 0.78 Mbps BPSK row exists only on pDDL2450; the pMDDL2450 brochure lists 8 and 4 MHz only.)

## C. Link-budget calculation
Assumptions (as specified): Tx conducted 30 dBm, 2 dBi omni at each end, 1 dB cable loss each end, 10 dB margin, 2.44 GHz, free space.
Allowed path loss = 30 - 1 + 2 + 2 - 1 - Sens - 10 = 22 - Sens (dB). FSPL(d_km) = 20 log10(d_km) + 20 log10(2440) + 32.44 = 20 log10(d_km) + 100.19 dB. Range d = 10^((PL - 100.19)/20) km.
All rows below use 30 dBm as instructed; the "Tab. Tx" column re-computes with the table's own Tx value where it is lower than 30 (MIMO OFF 64QAM rows only).

### C1. MIMO ON
| BW | Modulation | Mbps | Sens. | Max PL dB | Range km |
|---|---|---|---|---|---|
| 8 | BPSK 1/2 | 3 | -99.5 | 121.5 | 11.63 |
| 8 | QPSK 1/2 | 5.9 | -98 | 120.0 | 9.79 |
| 8 | QPSK 3/4 | 8.8 | -96 | 118.0 | 7.77 |
| 8 | 16QAM 1/2 | 11.6 | -92 | 114.0 | 4.90 |
| 8 | 16QAM 3/4 | 17.1 | -90 | 112.0 | 3.90 |
| 8 | 64QAM 2/3 | 22.8 | -85 | 107.0 | 2.19 |
| 8 | 64QAM 3/4 | 25.5 | -83.5 | 105.5 | 1.84 |
| 8 | 64QAM 5/6 | 27.8 | -81 | 103.0 | 1.38 |
| 4 | BPSK 1/2 | 1.51 | -102.5 | 124.5 | 16.43 |
| 4 | QPSK 1/2 | 2.98 | -101 | 123.0 | 13.82 |
| 4 | QPSK 3/4 | 4.4 | -99 | 121.0 | 10.98 |
| 4 | 16QAM 1/2 | 5.8 | -95.5 | 117.5 | 7.34 |
| 4 | 16QAM 3/4 | 8.6 | -93 | 115.0 | 5.50 |
| 4 | 64QAM 2/3 | 11.4 | -88 | 110.0 | 3.09 |
| 4 | 64QAM 3/4 | 12.8 | -86 | 108.0 | 2.46 |
| 4 | 64QAM 5/6 | 14 | -83.5 | 105.5 | 1.84 |

### C2. MIMO OFF
| BW | Modulation | Mbps | Sens. | Range km @30 dBm | Range km @table Tx |
|---|---|---|---|---|---|
| 8 | BPSK 1/2 | 3 | -96.5 | 8.23 | 8.23 |
| 8 | QPSK 1/2 | 5.8 | -95 | 6.93 | 6.93 |
| 8 | QPSK 3/4 | 8.6 | -93 | 5.50 | 5.50 |
| 8 | 16QAM 1/2 | 11.5 | -89 | 3.47 | 3.47 |
| 8 | 16QAM 3/4 | 16.9 | -87 | 2.76 | 2.76 |
| 8 | 64QAM 2/3 | 22.2 | -82 | 1.55 | 1.23 (28 dBm) |
| 8 | 64QAM 3/4 | 24.7 | -80.5 | 1.30 | 1.04 (28 dBm) |
| 8 | 64QAM 5/6 | 27.4 | -78 | 0.98 | 0.69 (27 dBm) |
| 4 | BPSK 1/2 | 1.5 | -99.5 | 11.63 | 11.63 |
| 4 | QPSK 1/2 | 2.9 | -98 | 9.79 | 9.79 |
| 4 | QPSK 3/4 | 4.3 | -96 | 7.77 | 7.77 |
| 4 | 16QAM 1/2 | 5.7 | -92.5 | 5.20 | 5.20 |
| 4 | 16QAM 3/4 | 8.4 | -90 | 3.90 | 3.90 |
| 4 | 64QAM 2/3 | 11.3 | -85 | 2.19 | 1.74 (28 dBm) |
| 4 | 64QAM 3/4 | 12.5 | -83 | 1.74 | 1.38 (28 dBm) |
| 4 | 64QAM 5/6 | 14 | -80.5 | 1.30 | 0.92 (27 dBm) |

### C3. Longest-range operating point that carries each target user rate
"Carries" = brochure iperf throughput >= target (no headroom for overhead, TDD/mesh sharing or bidirectional use; see caveats). Both MIMO ON and OFF were searched; MIMO ON always wins.
| Target Mbit/s | Best operating point | iperf Mbps | Sens. | Free-space range km |
|---|---|---|---|---|
| 0.1152 | 4 MHz, MIMO ON, BPSK 1/2 | 1.51 | -102.5 | 16.43 |
| 1 | 4 MHz, MIMO ON, BPSK 1/2 | 1.51 | -102.5 | 16.43 |
| 2 | 4 MHz, MIMO ON, QPSK 1/2 | 2.98 | -101 | 13.82 |
| 4 | 4 MHz, MIMO ON, QPSK 3/4 | 4.4 | -99 | 10.98 |
| 10 | 8 MHz, MIMO ON, 16QAM 1/2 | 11.6 | -92 | 4.90 |

For 10 Mbit/s the 4 MHz alternative (64QAM 2/3, 11.4 Mbps) reaches only 3.09 km. Practical note: the package's 4 Mbit/s row closing only 1.4 km corresponds to the 8 MHz 64QAM 5/6 row (1.38 km), i.e. the top of the table; the 4 MHz QPSK 3/4 row carries 4 Mbit/s to about 11 km on the same budget (about 8x more range), so the "floor" is far too pessimistic if the table is used. If mesh or protocol overhead halves the usable rate, use the next row up (e.g. 4 Mbit/s needs 4 MHz 16QAM 1/2, 5.8 Mbps, 7.34 km).

## D. Power consumption and Tx power
- Max Tx power: "Adjustable total transmit power (up to 1 W)" = 30 dBm (pMDDL2450 brochure and product page). Per-modulation Tx values are in the tables above (30 dBm across MIMO ON; 27-28 dBm at the top MIMO OFF 64QAM rows).
- Input voltage: 7-30 VDC for the motherboard/enclosed versions; OEM module 3.3 V digital / 5 V RF (Rev 1.2.0 brochure via ARK). Auterion docs list 6.4-30 V for their carrier. ARK carrier: 5.5-55 V input.
- POWER CONSUMPTION IN WATTS (idle / Rx / Tx): NOT FOUND. None of the brochures (pMDDL2450 1.3.0 and 1.2.0, SWP 1.0.1, pDDL2450 1.4.1, pMDDL2550, pMDDL1624), the Microhard product page, the ARK product page, the Auterion page or the ModalAI forum thread print any current or watt figure. ModalAI's Microhard Add-On Datasheet (https://docs.modalai.com/microhard-add-on-datasheet/) has a "Power Consumption" section and a ModalAI staff post says it has a table by mode, but the fetched text did not include the numbers. Next step: open that page directly in a browser and read the table, or use Microhard's Operating Manual (not located by search; microhardcorp.com manuals area requires direct browsing).

## E. What is cited vs not found
Cited (retrieved text): all table values in A and B, the 2/25 Mbps headline lines, Tx up to 1 W, supply voltages.
Not found: Microhard operating/user manual with additional rows; any FCC/ISED test report for pMDDL2450/pDDL2450 on fccid.io (search returned nothing relevant; no conducted-power-by-modulation test data); watts/amps; whether "IPerf" is UDP or TCP, one-way or aggregate bidirectional, and at what packet size (the brochure extractions did not state it); bandwidths other than 8/4 MHz (2 MHz on pDDL2450 only); mesh-mode throughput (the iperf values are presumably point-to-point; mesh multi-hop and TDD sharing reduce them).
Caveats: the sensitivities are Microhard's "Optimal MRC" values with 2x2 MIMO (two receive chains combined); a single-antenna (1x1) installation should use the MIMO OFF table. The link budget excludes antenna gain on the second MIMO chain, fading, Fresnel/terrain, and real-world noise-floor/interference in 2.4 GHz, so free-space ranges are upper bounds even with 10 dB margin. The 64QAM sensitivity at 4 MHz ON (-88 etc.) is from a single source family (Microhard brochures); no independent measurement.
