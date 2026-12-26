# Silvus operating points: check of derived figures (research, web only, 2026-10-07)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Limits: curl to silvustechnologies.com / nwuav.com was blocked (403), so datasheets were read through WebFetch, which returns a model-written extraction rather than raw PDF text. Quoted strings below are as returned by that tool; spot-check them against the PDFs before treating them as exact. Several Silvus PDFs (SL5200 case study) returned only the downloads index page, so nothing was extracted from them.

## 1. What Silvus actually prints

All of these are CITED. No Silvus document found prints a per-MCS or per-bandwidth rate/sensitivity table.

| Item | Printed value | Source |
|---|---|---|
| SC4400E sensitivity | "-102dBm @ 5MHz BW"; "-108dBm @ 1.25MHz BW (optional)" | https://silvustechnologies.com/wp-content/uploads/2026/03/StreamCaster-4400-SC4400E-Enhanced-Datasheet.pdf ; same text at https://nwuav.com/media/silvus-technologies/StreamCaster-4400-SC4400E-Enhanced_DS.pdf ; everythingrf lists "-108 to -102 dBm" |
| SC4400E rate / BW | "Up to 100Mbps (Adaptive)"; "20/10/5 (2.5/1.25 Optional)" | same |
| SC4400E MIMO | "Spatial Multiplexing, Space-Time Coding, TX/RX Eigen Beamforming"; waveform "Mobile Networked MIMO (MN-MIMO)" | same |
| SC4400E power | SC4410 "1mW - 1W" ("Up to 4W" effective); SC4480 "1mW - 8W" ("Up to 32W"); SC44K0 "1mW - 20W" ("Up to 80W") | nwuav SC4400E DS |
| SL5200 sensitivity | "-101dBm @ 5MHz BW"; "-107dBm @ 1.25MHz BW (Optional)"; 100 Mbps adaptive; 2 W native, 4 W effective | https://nwuav.com/media/silvus-technologies/StreamCaster-LITE-5200-SL5200_DS.pdf ; press: https://www.everythingrf.com/news/details/19185-silvus-technologies-introduces-ultra-low-swap-manet-radio-for-tactical-applications ("receive sensitivity of -101 dBm") |
| SC4200EP (for pattern) | "-99dBm @ 5MHz BW", "-105 dBm @ 1.25MHz BW (Optional)" | https://silvustechnologies.com/wp-content/uploads/2026/03/StreamCaster-4200-SC4200EP-Enhanced-Plus-Datasheet.pdf |
| SM5200 | 100 Mbps, 2 W (4 W eff.), "1.25/2/5/5/10/20 MHz bandwidth modes"; no sensitivity extracted | https://silvustechnologies.com/products/streamcaster-mini-5200/ |
| Older SC3822 manual | "Maximum = -99 dBm (5MHz BW, MCS0)", "sensitivity varying based on MCS index"; modulation BPSK/QPSK/16-QAM/64-QAM; FEC "1/2, 2/3, 3/4, 5/6"; "85 Mbps UDP & 70 Mbps TCP" at 20 MHz, 2 antennas, 1-2 streams | https://www.manualslib.com/manual/923912/Silvus-Streamcaster-MIMO.html?page=26 (URL as returned by search: .../Silvus-Streamcaster-Mimo.html?page=26) |

Findings that matter for the package:
- The headline sensitivity is an MCS0 (lowest-rate) number. This is stated only in the older SC3822 manual, but it fits the family. The SC3822 line also lists BPSK to 64QAM with FEC 1/2 to 5/6, the same ladder the package assumes.
- Silvus's own 5 MHz to 1.25 MHz pair differs by exactly 6 dB on every model (-102/-108, -101/-107, -99/-105). That equals 10 log(5/1.25) = 6.02 dB. So the 10 log(BW/5 MHz) scaling is CITED-consistent for 1.25 MHz and a sound DERIVATION for 2.5, 10 and 20 MHz. Results: 20 MHz = -96 (SC4400E) / -95 (SL5200); 10 MHz = -99 / -98; 2.5 MHz = -105 / -104. The 802.11 spec also gives -82 / -85 / -88 dBm at 20 / 10 / 5 MHz, the same 3 dB per halving.
- Silvus prints no throughput at any bandwidth other than the "up to 100 Mbps" figure. The datasheets do not even say the 100 Mbps is at 20 MHz. Silvus does state the SC3822 UDP/TCP figures at 20 MHz. The package's 100 Mbps at 20 MHz is a reasonable reading, not a cited one.
- Silvus does not print a top-MCS sensitivity anywhere found. The +18.5 dB is not cited by Silvus.
- A "link budgeting tool" that predicts "Throughput vs. distance" is mentioned on https://silvustechnologies.com/applications/unmanned-systems, but no numbers are on the page. Not found: any public throughput-vs-distance table, white paper or independent (academic or government) evaluation with measured numbers.
- Noise-floor check: kTB at 5 MHz is -107.0 dBm, so -102 dBm means NF plus required SNR is only about 5 dB (for example NF 2 dB and SNR 3 dB). That is only plausible for the lowest MCS, probably helped by 4-antenna combining. It is further evidence the figure is the most robust mode, not a mid-rate point.

## 2. Is "lowest-MCS throughput = 1/10 of max at each bandwidth" defensible?

Reference numerology (802.11n 20 MHz long GI: 52 data subcarriers, 4.0 us symbol). This is an analogy, not a Silvus spec. Silvus's waveform is proprietary but uses the same BPSK..64QAM and 1/2..5/6 ladder.

PHY rate = BW/20 x 52 x bits/subcarrier x coding rate x streams / 4 us.

| BW (MHz) | MCS0 1 stream (BPSK 1/2) | 1 stream 64QAM 5/6 | 2 streams top | 4 streams top | 100 x BW/20 | "1/10" rule |
|---|---|---|---|---|---|---|
| 20 | 6.5 | 65 | 130 | 260 | 100 | 10 |
| 10 | 3.25 | 32.5 | 65 | 130 | 50 | 5 |
| 5 | 1.625 | 16.25 | 32.5 | 65 | 25 | 2.5 |
| 2.5 | 0.81 | 8.1 | 16.3 | 32.5 | 12.5 | 1.25 |
| 1.25 | 0.41 | 4.06 | 8.1 | 16.3 | 6.25 | 0.625 |

(802.11a / 802.11p style 48-subcarrier 20/10/5 MHz gives 6 / 3 / 1.5 Mbps for BPSK 1/2, the same scale.)

Conclusions:
- Bandwidth scaling is exact (rate proportional to BW), so applying one ratio at every bandwidth is internally consistent.
- Single-stream top/bottom ratio is exactly 10 (5 bits/subcarrier vs 0.5). The 1/10 rule is therefore correct only for a 1-stream radio that tops out at 64QAM 5/6.
- Spatial streams change the top rate, not the lowest. The lowest rate is BPSK 1/2 with one stream, carried by space-time coding or diversity across the 4 antennas. STC and diversity buy SNR (lower sensitivity), not rate. With 2 streams at the top the ratio is 20, with 4 streams 40. SM at the lowest MCS is not used because it needs SNR the lowest MCS is meant to avoid.
- Evidence from Microhard's pMDDL2450 (https://www.microhardcorp.com/brochures/pMDDL2450.Brochure.Rev.1.3.0.pdf), 8 MHz channel: BPSK 1/2 is 3.0 Mbps with 2x2 MIMO on and 3.0 with it off. Top 64QAM 5/6 is 27.8 (MIMO on) vs 27.4 (off). In that product 2x2 "ON" behaves as diversity and does not double the rate. Top/bottom is about 9.3, close to the single-stream value of 10.
- Silvus's 100 Mbps at 20 MHz is 5 b/s/Hz. A 2-stream 64QAM 5/6 PHY is 130 Mbps, and 100 / 130 = 77% efficiency. A 4-stream PHY is 260 Mbps, and 100 / 260 = 38%. The SC3822 (2 streams, 130 Mbps PHY) gives 85 Mbps UDP = 65%. So the 100 Mbps cap is consistent with 2-stream-equivalent top rate or a cap/MAC limit, not 4 full streams.
- If the "adaptive maximum" is a user throughput after MAC overhead, lowest-MCS user throughput is about 6.5 x (0.65 to 0.77) = 4.2 to 5.0 Mbps at 20 MHz. That is about 1/20 to 1/24 of 100, not 1/10.
- Verdict: 1/10 is an upper bound and overstates the lowest-MCS user rate by about 2x (up to about 4x if a 4-stream top is assumed). It is DERIVED either way; no Silvus figure exists. Recommend 1/20 of the 100 x BW/20 value as the central estimate, with 1/10 to 1/40 as the bracket, and label it DERIVED (11n-style numerology, MAC efficiency about 0.65 to 0.77).

## 3. Is +18.5 dB BPSK 1/2 to 64QAM 5/6 reasonable?

- Theory: coded OFDM over AWGN needs about 2 to 4 dB SNR for BPSK 1/2 and about 21 to 23 dB for 64QAM 5/6 at about 10% PER, so about 19 to 20 dB. These are textbook values, not looked up this session.
- Microhard pMDDL2450 (https://www.microhardcorp.com/brochures/pMDDL2450.Brochure.Rev.1.3.0.pdf): 8 MHz, 2x2 on: -99.5 (BPSK 1/2) to -81 (64QAM 5/6) = 18.5 dB; 4 MHz: -102.5 to -83.5 = 19.0 dB; MIMO off 8 MHz: -96.5 to -78 = 18.5; 4 MHz: -99.5 to -80.5 = 19.0. The package's 18.5 matches the 8 MHz entries. The 4 MHz entries give 19.
- IEEE 802.11 minimum-spec table (clause 17.3.10.1, Table 109 as reproduced at https://bibliotheek.ehb.be:3499/802.11/dcn/05/11-05-1121-01-000m-modifications-to-802-11ma-standard-regarding-4-9ghz-band.doc), dBm at 20 / 10 / 5 MHz: BPSK 1/2 -82 / -85 / -88; BPSK 3/4 -81 / -84 / -87; QPSK 1/2 -79 / -82 / -85; QPSK 3/4 -77 / -80 / -83; 16QAM 1/2 -74 / -77 / -80; 16QAM 3/4 -70 / -73 / -77; 64QAM 2/3 -66 / -69 / -72; 64QAM 3/4 -65 / -68 / -71. The spread to 64QAM 3/4 is 17 dB at 20 and 10 MHz and 17 dB at 5 MHz (-88 to -71). The table has no 5/6 row, since 5/6 first appears in 802.11n. The 11n 20 MHz minimum for MCS7 (64QAM 5/6) is -64 dBm from memory (+1 dB over 3/4, so 18 dB); I could not confirm it online (the MathWorks page shows the table only as an image). 802.11ac's 5/6 is -59 for MCS8 (256QAM 3/4) is also unverified.
- These are minimum-spec numbers. Real receivers beat them by 5 to 15 dB, and the spread is a property of the SNR requirements, so it transfers.
- Verdict: 18.5 dB is reasonable and lies in the 17 to 20 dB band supported by the three sources. Use 18 to 19 dB as the plausible range. Caveat: a 2- or 4-stream top-rate mode needs more SNR than single-stream 64QAM 5/6 (spatial multiplexing penalty, roughly 3 to 6 dB for MMSE receivers, my estimate, not sourced), so the top-MCS point for a "100 Mbps" mode could sit 20 to 25 dB above the lowest. Silvus prints nothing here.

## 4. Corrected operating-point table

Sensitivity is a property of the receiver and bandwidth, not of transmit power. The three radios therefore differ only in their reference sensitivity (-102 for SC4400E-class, -101 for SL5200) and in transmit power. The 1 W radio is the SC4410, which the nwuav SC4400E sheet lists with the same -102 dBm family figure (assumption, since the sheet gives one sensitivity line for the family). Tx power: 1 W = 30 dBm (SC4410), 8 W = 39 dBm (SC4480), 2 W = 33 dBm (SL5200).

Labels: C = cited by Silvus; D = derived. Lowest-MCS = BPSK 1/2, 1 stream (STC). Top MCS = 64QAM 5/6 sensitivity (+18.5 dB, D).

Throughput columns: "max" = 100 x BW/20 (C at 20 MHz as "up to 100 Mbps"; D at the other bandwidths); "lowest" = recommended 1/20 of max (D). The package's existing 1/10 value is in brackets.

| BW MHz | max user Mbps | lowest-MCS Mbps (recommended; old 1/10 in brackets) | SC4400E / SC4410 / SC4480 low-MCS sens dBm | SC4400E top-MCS sens | SL5200 low-MCS sens | SL5200 top-MCS sens |
|---|---|---|---|---|---|---|
| 20 | 100 (C) | 5.0 [10.0] (D) | -96.0 (D) | -77.5 (D) | -95.0 (D) | -76.5 (D) |
| 10 | 50 (D) | 2.5 [5.0] (D) | -99.0 (D) | -80.5 (D) | -98.0 (D) | -79.5 (D) |
| 5 | 25 (D) | 1.25 [2.5] (D) | -102.0 (C) | -83.5 (D) | -101.0 (C) | -82.5 (D) |
| 2.5 | 12.5 (D) | 0.625 [1.25] (D) | -105.0 (D) | -86.5 (D) | -104.0 (D) | -85.5 (D) |
| 1.25 | 6.25 (D) | 0.31 [0.625] (D) | -108.0 (C, optional) | -89.5 (D) | -107.0 (C, optional) | -88.5 (D) |

Notes: SC4400E 1.25 MHz and SL5200 1.25 MHz are optional features on the datasheet. The top-MCS throughput at narrow bandwidths assumes the same b/s/Hz as the 20 MHz maximum; if the 100 Mbps cap is MAC-limited rather than PHY-limited, the narrow-band maximum could be proportionally higher or lower. Nothing cited supports a particular value.

## 5. Air-to-ground range sanity check

Silvus / partner range claims (all CITED, none states antenna type, frequency or altitude):
- "Proven & Demonstrated Performance at 75 KM link Range with 10 Mbps"; "Effective Range: 20+ km" (NLOS cooperative engagement); "Effective Range: 20-90+ km" (BLOS engagement via aerial relay). Radios: SL5200 / SC4200P / SC4400. https://silvustechnologies.com/wp-content/uploads/2025/09/Silvus_Loitering-Munitions-Brochure.pdf
- "streaming real-time video up to 60 miles / 100 km from the ground control station" (Skyfront BVLOS, 2020; no radio model). https://silvustechnologies.com/wp-content/uploads/2020/11/Skyfront-partners-with-Silvus-Technologies-to-provide-long-range-Unmanned-Aerial-Vehicles-for-BVLOS-applications.pdf
- Puma comms relay kit: "20 km, 60 km with LRTA" (LRTA = long-range tracking antenna, presumably directional), SC4200 among supported radios. https://avinc.com/images/uploads/product_docs/PumaCommsRelay_Datasheet_v02_1.pdf
- Silvus 100G program (not StreamCaster): 100 km air-to-ground, high-altitude platform. https://www.afcea.org/signal-media/silvus-demonstrate-advanced-airborne-communications-link
- 2018 San Diego demo, SC4400 at 8 W, 12 dBi sector and 4 dBi omni antennas, 5 to 10 Mbps over a ~20-mile loop (ground and sea). https://silvustechnologies.com/wp-content/uploads/2018/04/Case-Study-Silvus-Land-and-Sea-Demo-v2.0.pdf
- Not found: the datasheets (SC4400E, SC4200EP, SL5200) give no range figure.

Free-space budget, 2 dBi omni at both ends, 10 dB margin, no beamforming gain, lowest MCS (DERIVED by me). Max path loss = Ptx + 2 + 2 - (sens + 10). FSPL = 20 log d(km) + 20 log f(MHz) + 32.44. Frequencies: L-band 1.35 to 1.44 GHz and S-band 2.2 to 2.5 GHz (everythingrf SL5200 news); I used 1.4 and 2.3 GHz.

| Radio | BW (sens) | Max path loss | Range at 1.4 GHz | Range at 2.3 GHz |
|---|---|---|---|---|
| 1 W (30 dBm) | 20 MHz (-96) | 120 dB | 17 km | 10 km |
| 1 W | 5 MHz (-102) | 126 dB | 34 km | 21 km |
| 1 W | 1.25 MHz (-108) | 132 dB | 68 km | 41 km |
| 2 W SL5200 (33 dBm) | 20 MHz (-95) | 122 dB | 21 km | 13 km |
| 2 W SL5200 | 5 MHz (-101) | 128 dB | 43 km | 26 km |
| 2 W SL5200 | 1.25 MHz (-107) | 134 dB | 86 km | 52 km |
| 8 W (39 dBm) | 20 MHz (-96) | 129 dB | 48 km | 29 km |
| 8 W | 5 MHz (-102) | 135 dB | 96 km | 58 km |
| 8 W | 1.25 MHz (-108) | 141 dB | 192 km | 117 km |

Free-space rough values only: no Earth curvature, terrain or Fresnel loss. Radio horizon with a 3 m ground antenna and a 1 km altitude aircraft is about 4.12 x (sqrt(3) + sqrt(1000)) = about 136 km, so the horizon does not limit the 8 W cases; antenna heights and terrain would. (Horizon formula is standard 4.12 sqrt(h) km for h in metres, not looked up.)

Comparison with the claims:
- 20+ km and the Puma "20 km" are comfortably inside the budget for the 1 W and 2 W radios at 5 to 10 MHz, even at S-band. Consistent.
- "100 km / 60 miles" (Skyfront) needs 135.4 dB at 1.4 GHz or 139.7 dB at 2.3 GHz. A 8 W radio with 2 dBi at both ends at 5 MHz has 135 dB at 10 dB margin, so L-band at about 5 MHz just works and S-band needs the 1.25 MHz mode (141 dB) or a better antenna. The claim is plausible for the lowest MCS with high-gain or tracking antennas or an 8 to 20 W radio; it does not tell us a data rate.
- "75 km with 10 Mbps": FSPL at 75 km is 132.9 dB (1.4 GHz) / 137.2 dB (2.3 GHz). 10 Mbps needs roughly the lowest MCS at 20 MHz or QPSK/16QAM at 5 to 10 MHz, so rx level of about -90 to -85 plus margin. The needed Ptx + Gt + Gr is about 132.9 - 80 = about 53 dBm even at L-band with 10 dB margin; 8 W + 4 dBi gives 43 dBm. So the claim implies roughly 10 dB more than the 2 dBi omni / 8 W budget (20 W radio, directional antenna, beamforming, or smaller margin). Therefore 10 Mbps at 75 km cannot be reproduced from omni-antenna datasheet figures; treat it as a high-gain-antenna result. (My calculation; antenna and radio for this claim are not stated by Silvus.)
- Conclusion: the package's omni / 10 dB-margin budget gives about 10 to 60 km for 1 to 8 W at 5 MHz, lowest MCS, free space. This is in line with the 20+ km claims and below the 60 to 100 km claims by 5 to 15 dB, which the antenna gain and the unstated margin explain.

## Not found
- Any Silvus table of rate or sensitivity by MCS, by stream count or by bandwidth.
- Silvus statements of top-MCS sensitivity, of the lowest-MCS throughput, or of what MCS the "up to 100 Mbps" refers to.
- Independent or government measurements of a Silvus link with rate vs distance.
- The 802.11n MCS7 (-64 dBm) value confirmed from a source (stated from memory, flagged above).
- SM5200 and SC4200EP sensitivity beyond the SC4200EP value above (SM5200 sensitivity not extracted).
