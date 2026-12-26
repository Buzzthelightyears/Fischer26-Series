<a id="fischer26m-sig"></a>
<!-- page: /chapters/fischer26m-signature-survivability.html | slug: fischer26m-signature-survivability -->

```yaml
id: "F.M-SIG"
title: Fischer 26-M — Signature, Susceptibility and Vulnerability
cluster: FISCHER26
source: /chapters/fischer26m-signature-survivability.html
depends_on: ["F.M-SYS", "F.M-INS", "F.M-PROP", "F.M-LOFT", "F.M-CAV", "F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SYS", "F.M-INS", "F.M-PROP"]
status: reference
trl: 2
```

## Fischer 26-M — Signature, Susceptibility and Vulnerability

*Source page:* `/chapters/fischer26m-signature-survivability.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-SIG

*Summary:* Acoustic, radar, infrared, visual and RF signature of the 26-M computed from the other modules' own numbers; vulnerable area by component against a stated threat; and a per-sortie survivability roll-up with the dominant term identified. Computed by `fischer26m_sig.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M's **largest signature is its own radio, by an order of magnitude**. A matched intercept receiver hears the 2.0 W C2 link at **140 km** — for 100% of a 7.25 h sortie — and a three-station TDOA net fixes it to **47 m**, better than the 100 m to which the aircraft knows its own position. Every other channel sits between 3.9 and 78 km, and the radar figure only reaches the top of that band *after* the stores are released. Three further results change the aircraft: the acoustic detection tone is the **108 Hz engine firing frequency**, not the propeller, so the reduction drive `prop` costed and rejected buys **exactly nothing** acoustically while 276 g of silencer cuts detection 15.3x; the radar cross-section rises **35 dB when the stores leave**, so the aircraft is quietest on the way in and loudest on the way out; and per-sortie survival in the stated contested scenario is **6.4%**, whose dominant term is an engagement count that only altitude and emission control can change.

### 0. Where the numbers come from

Nothing in this module is measured and nothing in it is chosen. Geometry is `loft`'s, the propeller and its operating point are `prop`'s, the exhaust gas and wall temperatures are `install`'s, the store bay is `cav`'s, the transmitters and the harness are `sys`'s, the spar is `sd`'s and the masses are layer 1's.

| | Value | Owner |
|---|---|---|
| MTOW | 52.22 kg | `sd` |
| Cruise | 27 m/s at 3,000 m, radius 237 km, 7.25 h | `pd`/`sys` |
| Propeller | 610 mm, 2-blade, 1.0:1, tip 189.5 m/s | `prop` |
| Blade passing / engine firing | 197.8 Hz / 108.3 Hz | `prop`/`install` |
| EGT / tailpipe wall | 708 °C / 405 °C | `install` |
| Silencer | 600 cm³, 75 × 136 mm | `install` |
| Store bay | 420 × 206 × 102 deep, OPEN cavity | `cav` |
| Transmitters | 2.0 W C2 + 5.0 W video + 130 W EW | `sys` |
| Harness | 541 g over 8.48 m of routed run | `sys` |

### 1. Acoustic — the propeller is not what detects this aircraft

Rotational noise by Gutin's rotating-dipole formulation with Deming's finite-chord correction; broadband by a trailing-edge dipole integrated over `prop`'s actual blade chord distribution; exhaust as a monopole pulse train through the exact plane-wave transmission loss of `install`'s expansion chamber; propagation by spherical spreading, ISO 9613-1 absorption and a coherent two-ray ground effect.

Free-field levels at 100 m in the peak direction:

| Source | Frequency | SPL |
|---|---|---|
| Propeller, 1st harmonic | 197.8 Hz | 55.36 dB |
| Propeller, 2nd harmonic | 395.6 Hz | 49.02 dB |
| **Exhaust, firing fundamental** | **108.3 Hz** | **55.05 dB** |
| Exhaust, 2nd harmonic | 216.7 Hz | 55.32 dB |
| Propeller broadband | 100–4,000 Hz | 46.73 dB |
| Clean airframe | — | 32.67 dB |

The airframe is 14.1 dB below the propeller and never matters. What matters is that the loudest single component is the **engine firing frequency**, because `install`'s silencer has an exact transmission loss of **4.27 dB** at 108 Hz.

Against a stated rural background of 30 dB re 20 µPa in the 1/3-octave band:

| Case | Unaided listener | Ground microphone + FFT |
|---|---|---|
| Cruise at 3,000 m | not detected (-2.1 dB overhead) | 5.43 km ground range |
| Low pass at 300 m | 1.96 km | 5.87 km |

At cruise altitude the aircraft is **inaudible** to an unaided listener by 2.1 dB even directly overhead, and comfortably detectable by a microphone and an FFT anywhere inside a 6.2 km slant sphere. Flying higher does not fix it: at 108 Hz the atmosphere absorbs 0.335 dB/km and spreading is the only loss there is.

#### The reduction drive `prop` rejected does not reopen

| | Adopted | Rejected reduction |
|---|---|---|
| Ratio / diameter | 1.0:1, 610 mm | 2.2:1, 860 mm |
| Tip speed | 189.5 m/s | 118.0 m/s |
| Range score | 698.0 km | 644.7 km (-7.6%) |
| **Acoustic detection range** | **5.43 km** | **5.43 km** |

The belt drive takes 72 m/s off the tip speed and about ten decibels off the propeller's own rotational noise, exactly as `prop` said it would — and changes the detection range by **0 m**, because the propeller is not the detection source. `prop`'s conditional ("*IF acoustic signature is the binding requirement, the reduction drive is the answer*") is now answerable, and the answer is no.

#### What does work

At kL = 0.150 rad the chamber is acoustically a lump and the exact expansion-chamber transmission loss collapses to a form depending only on chamber **volume** and tailpipe **area** — the aspect ratio drops out entirely, so no repackaging of 600 cm³ can help.

| Target insertion loss | Chamber volume | Added mass | or tailpipe | back pressure |
|---|---|---|---|---|
| 6 dB | 796 cm³ | 69 g | 15.63 mm | 5.42 kPa |
| **10 dB** | **1,383 cm³** | **276 g** | 11.86 mm | 16.38 kPa |
| 14 dB | 2,264 cm³ | 587 g | 9.27 mm | 43.88 kPa |

276 grams of chamber — 0.72% of the fuselage volume `loft` computes — takes the sensor detection range from 5.43 km to 0.36 km, a **15.3× reduction**. Against 0.55 kg and 8% of the range for a drive that changes nothing, that is the whole of the acoustic argument. The tailpipe lever is the wrong one: it buys the same 10 dB by taking back pressure from 3.08 to 16.38 kPa, and `install` is explicit that the real cost of back pressure on a two-stroke is lost trapping efficiency, which its model cannot compute.

**REQUIREMENT R-SIG-1** — flyover noise measurement (SAE ARP1846 / ICAO Annex 16 App. 6 style). Acceptance: the 108 Hz firing tone at or below 30 dB at 2 km ground range.

### 2. Radar cross-section, and where the method stops being true

Physical optics with the standard closed forms — flat plate, singly-curved surface, doubly-curved cap, right dihedral, right trihedral — each with its own aperture pattern, summed **incoherently** so every figure is the mean over random relative phase.

**The validity band, stated first.** At X-band the fuselage is 13.6 wavelengths across and the bay is 3.23 deep: physical optics is doing what it is for. At L-band the fuselage is 1.86 wavelengths and the bay 0.44 — the resonance region, where physical optics has no standing at all. The L-band column below is an **order of magnitude** and nothing better. Two further limits: a coherent sum of the same list lobes over roughly ±20 dB about these means, and physical optics returns exactly zero wherever no facet is specular, so the non-specular medians are **lower bounds** filled in by a crude assumed edge term.

**A composite airframe is not a low-RCS airframe.** Carbon is a conductor: one reflection from a CFRP skin loses 0.03 dB at L-band and 0.09 dB at X-band. The only radar-transparent structure on the aircraft is `install`'s **E-glass cowl**, and that is a liability rather than an asset.

**Two geometry decisions taken for other reasons show up here.** `loft`'s superellipse exponent N_SECT = 2.80 was chosen for internal volume; a superellipse with n > 2 has *exactly zero curvature* at its widest point, so the fuselage sides and belly are locally flat plates, not cylinders — 87 mm of electrical flat at X-band. And the NACA 4415 lower surface is inflected, giving 440 mm of flat chord out of 514 mm, pointed straight at any radar on the ground.

| X-band median, ground-threat geometry (el −10°) | RCS |
|---|---|
| Stores aboard | -23.6 dBsm |
| **Bays empty, after release** | **11.9 dBsm** |
| Difference | **35.5 dB** |

With the stores in, `cav`'s 8 mm running clearance is well under a half-wavelength at both bands and the recess is electrically shut. With them gone it is four open boxes with sharp internal corners, and the trihedral is the most efficient retroreflector in radar. **The 26-M is quietest on the way in and loudest on the way out.** Nose-on the brightest scatterer is `install`'s engine bay — a flat 220 × 240 mm aluminium mount plate and a flat firewall behind a transparent cowl, 16.6 dBsm of a 16.7 dBsm total.

| Generic radar (stated) | Loaded | Bays empty |
|---|---|---|
| L-band acquisition (500 W avg, 33 dBi) | 140 km | 161 km |
| X-band counter-UAS (30 W avg, 30 dBi) | **11.3 km** | **77.8 km** |

#### What would help, priced in the other modules' units

| Fix | Mass | Effect | Other cost |
|---|---|---|---|
| **Four bay doors** (3 plies of `lam` twill) | 561 g | removes the 35 dB empty-bay term | **negative**: recovers 1.71 N of `cav` cavity drag, 7.9% of the clean CD₀ |
| RAM liner in the bays | 1.71 kg | ~10 dB | 3.1× the doors' mass for less; rejected |
| Conductive veil in the cowl | 43 g | nose-on 16.7 → -10.6 dBsm | zero drag; also an EMC shield `sys` lacks |
| Tilt the firewall 12° | 0 | engine group 16.6 → 1.4 dBsm | `install`'s bolt group and firewall shear case move |
| More LE sweep | — | LE carries 1.66° today | costs layer 1's polar and layer 2's spar; not recommended |

The bay doors are the only item in this file that **pays for its own mass**.

**REQUIREMENT R-SIG-2** — method-of-moments/MLFMM solve of `loft`'s actual surface at both bands, loaded and empty, then a range measurement. Acceptance: X-band median within 6 dB of this file; an L-band answer this file cannot supply at all.

### 3. Infrared — the one term that cannot be suppressed

| Source | Temperature | Owner |
|---|---|---|
| Exhaust gas (EGT) | 981.1 K (708 °C) | `install` |
| Tailpipe wall, in cowl flow | 678.1 K | `install` |
| Cylinder head | 369.0 K | `install` |
| Cooling-air exit | 300.9 K | `install` |
| Sunlit skin | 270.21 K = ambient +1.56 K | computed here |

**Solar loading is almost irrelevant.** At 27 m/s over a 514 mm chord the convective coefficient is 76 W/m²·K, which pins the skin within 1.6 K of ambient no matter what colour it is painted. That has a consequence the paint shop cannot fix: the airframe sits at 269 K while the sky behind it radiates like 230 K, and a 39 K contrast over 3.80 m² is not a hot spot — it is the whole aeroplane.

The plume, from `install`'s gas conditions by free-jet similarity, runs 1.38 m (0.60 fuselage lengths) to a 50 K excess, with an area-mean temperature of 357.1 K.

Against a stated cooled sensor (NEI 1.72e-10 W/m², **derived** from D\*, pitch, integration time and aperture rather than quoted):

| Band / geometry | Contrast intensity | Detection range |
|---|---|---|
| MWIR 3–5 µm, look-up vs sky | +4.85 W/sr | 20.9 km |
| LWIR 8–12 µm, look-up vs sky | +48.60 W/sr | 21.4 km |
| LWIR 8–12 µm, look-down vs terrain | -23.09 W/sr (**negative contrast**) | 19.5 km |

**Suppression.** `install`'s cooling flow is 13.3× the exhaust flow, so an ejector mixing the two gives an enthalpy-balanced 354.6 K against an EGT of 981.1 K — for 125 g of stainless shroud, back pressure 3.08 → 4.62 kPa and +0.30% of rated power. Mixing, hiding the pipe from below and coating it all together take the MWIR contrast from +4.85 to +2.32 W/sr — but the **range** only falls from 20.9 to 18.4 km, because the skin term is already the floor and range goes as the square root of intensity. Do the mixing anyway: it costs 125 g and it removes the point source a seeker locks onto, and detection and lock-on are not the same event.

**REQUIREMENT R-SIG-3** — band-model radiation transfer plus a calibrated radiometric ground measurement. Acceptance: MWIR contrast intensity within 3 dB of 4.9 W/sr.

### 4. Visual and RF — and the answer

| Visual aspect | Cued | Uncued search |
|---|---|---|
| Planform, 3.80 m² | 11.0 km | 3.9 km |
| Side, 1.48 m² | 9.1 km | 3.2 km |

Visual is not this aircraft's problem. This is:

| Emitter (`sys`) | Power | On-time | Duty | Wideband ESM | Matched ESM |
|---|---|---|---|---|---|
| C2, 1.35 GHz | 2.0 W | 26,103 s | 100% | 19.8 km | **140.0 km** |
| Video/payload, 5.80 GHz | 5.0 W | 25,443 s | 97% | 11.5 km | 14.9 km |
| EW transmitter | 130 W | 900 s | 3.4% | **113.8 km** | — |

And what the intercept is worth: at 100 km stand-off, an AOA net of 2° bearing accuracy on a 30 km baseline gives a CEP of 14,959 m — but a 3-station **TDOA** net with 20 ns sync gives **47.1 m**, against the 100 m to which `sys` requires the aircraft to know its *own* position.

#### The five signatures, side by side

| Rank | Channel | Detection range | Note |
|---|---|---|---|
| 1 | Acoustic, unaided listener | not detected | inaudible at cruise altitude |
| 2 | Visual, uncued search | 3.9 km | essentially overhead |
| 3 | Acoustic, ground microphone | 5.4 km | the 108 Hz firing tone |
| 4 | Radar, X-band, loaded | 11.3 km | stores aboard |
| 5 | Infrared, MWIR look-up | 20.9 km | tailpipe + skin vs sky |
| 6 | Infrared, LWIR look-up | 21.4 km | skin vs a 230 K sky |
| 7 | Radar, X-band, bays empty | 77.8 km | after release |
| 8 | **RF, EW transmitter** | **113.8 km** | 900 s of the sortie |
| 9 | **RF, C2 link, matched ESM** | **140.0 km** | 100% of the sortie |
| 10 | Radar, L-band acquisition | 140.5 km | *PO invalid at this wavelength* |

Four of the five signatures put the threshold between 4 and 21 km, the same order as the weapon envelopes they would cue. The fifth is above a hundred, it is **passive** so it gives no warning that it has happened, it is available for essentially the whole sortie, and it hands the adversary a better position fix than the aircraft's own navigation requirement.

**What would help costs no mass.** `sys` closes the C2 link at 690 km for a mission whose radius `sys` itself computes as 237 km — **9.3 dB** of EIRP the mission does not need and the intercept receiver does. Halving the power and adding a steered antenna with −15 dBi off-axis takes the intercept range from 140.0 to 14.0 km. In the same module, `sys`'s own `antenna_realestate()` already reports that **neither** radio's ground plane fits the belly it was assigned (-31 mm forward, -139 mm aft — both negative). The antenna installation must be reopened anyway; reopening it with an emission-control requirement attached costs nothing that is not already being spent.

**REQUIREMENT R-SIG-4** — an EMCON concept of operations. Acceptance: wideband-ESM intercept range below 11 km, so the RF channel stops being the dominant signature.

### 5. Vulnerability — the harness is not a detail

Both stated threats carry roughly three orders of magnitude more energy than it takes to punch through a 1.5 mm laminate (860 : 1 for the 7.62 x 39 mm ball at 500 m), so the ballistic-limit question does not arise. Everything perforates; vulnerability is entirely a question of what is behind the skin, which is a layout question and therefore answerable from `loft`'s arrangement.

| Component | Presented area | P(kill\|hit) | Vulnerable area |
|---|---|---|---|
| wing spar caps | 0.3000 m² | 0.34 | 0.1018 m² |
| recovery pack | 0.0624 m² | 0.92 | 0.0571 m² |
| fuel bladder (mission fuel) | 0.0540 m² | 0.88 | 0.0475 m² |
| engine + ignition | 0.0360 m² | 0.83 | 0.0297 m² |
| flight computer + air data | 0.0285 m² | 1.00 | 0.0285 m² |
| harness: servo bus -> ailerons | 0.0202 m² | 1.00 | 0.0202 m² |
| harness: servo bus -> tail servos | 0.0173 m² | 1.00 | 0.0173 m² |
| release gear | 0.1560 m² | 0.10 | 0.0156 m² |
| power system (battery + PMU) | 0.0154 m² | 1.00 | 0.0154 m² |
| *(remaining harness runs)* | | | 0.0091 m² |
| **TOTAL** | **3.804 m²** | | **0.3422 m²** |

P(kill \| one random hit) = **8.99%**.

**The spar is already survivable, by accident.** `sd` sized the cap for stiffness (90.4 mm²) when strength needs only 60.8 mm² — a 1.49× margin. One small-arms hole takes 42% of a cap and leaves **4.09 g** of limit capability against a 4.72 g design limit and a 3.8 g autopilot manoeuvre limit. The aircraft flies home and then avoids rough air. Nothing in the package currently records that this tolerance exists, and a later mass-reduction pass would delete it.

**The harness is the second-largest vulnerable area.** `sys` sized the aileron and tail servo feeders in AWG14 to hold a servo-stall transient inside a brownout budget — the right reason to make them fat — and routed each as *one* run. The result is 5.25 m of single-string, control-critical wire presenting 0.0375 m² against the engine's 0.0297 m². The whole harness is 0.0432 m², 13% of A_v.

A fragmenting warhead reaches 50% kill at **23.8 m** of miss distance, which for a proximity fuze is not demanding.

| Redundancy / separation | ΔA_v | Mass | ΔA_v per kg |
|---|---|---|---|
| dual-route the aileron and tail servo feeders | 0.0373 m² | 0.304 kg | 0.1229 |
| redundant recovery initiator run | 0.0015 m² | 0.014 kg | 0.1089 |
| self-sealing fuel bladder liner | 0.0421 m² | 0.494 kg | 0.0852 |
| second flight computer + IMU | 0.0283 m² | 0.350 kg | 0.0808 |
| **All four** | **0.1093 m²** | **1.162 kg** | 0.0940 |

All four together take A_v from 0.3422 to 0.2329 m² and the 50% lethal miss distance from 23.8 to 19.6 m, for 1.16 kg — which at fixed MTOW is 25% of the fuel load.

### 6. Survivability roll-up — and the dominant term

P_s = ∏ᵢ exp(−Nᵢ · P_D · P(E\|D) · P(H\|E) · P(K\|H)), the standard single-sortie formulation with a Poisson encounter model. P_D comes from this file's detection ranges; P(K\|H) from section 5 integrated over the weapon's miss-distance distribution; P(E\|D) and P(H\|E) are **stated per threat** and are the two factors no module of this package can compute. The defensive laydown is a **scenario**, not a property of the aircraft.

**The sortie this is flown over is `sys`'s corrected radius**, 237 km out and back = 475 km, not the 588 km layer 1's fuel basis gives before the alternator load is charged against the fuel — the aircraft cannot fly the longer one. Exposure is 526 km per sortie (60% of the route defended, plus 48 km of loiter counted 5×). On the longer route P_s would read 4.48% instead of 6.39% — a large relative move on a small absolute number, and it changes no conclusion.

| Threat | N_enc | P_D | P_E·P_H | P(K\|H) | Loss |
|---|---|---|---|---|---|
| MANPADS team (IR, man-portable) | 4.21 | 1.00 | 0.385 | 0.968 | 79.2% |
| radar-directed SHORAD gun | 1.11 | 1.00 | 0.210 | 0.172 | 3.9% |
| short-range SAM | 2.06 | 1.00 | 0.560 | 0.988 | 68.1% |
| small arms / heavy machine gun | — | — | — | — | *ceiling 1800 m below the 3000 m cruise* |
| **PER-SORTIE SURVIVAL** | | | | | **6.39%** |

| Defence level | As designed | EMCON only | Everything |
|---|---|---|---|
| permissive | 57.69% | 75.95% | 81.48% |
| contested | 6.39% | 25.28% | 35.90% |
| heavily defended | 1.07e-04% | 0.10% | 0.60% |

**The dominant term is the MANPADS team (IR, man-portable) chain**, at 79% of the 94% total loss. Both of its conditional probabilities are pinned: P_D = 1.00 (inside a 5 km envelope this aircraft is always detected) and P(K\|H) = 0.97 (once a fragmenting warhead is guided at it, it is always killed). Signature reduction cannot help a term already saturated, and the vulnerability fixes of section 5 move P(K\|H) only to about 0.94. **The only factor with room in it is N_enc** — and N_enc is set by route, altitude and whether the adversary knows where to put his assets.

#### The two zero-mass levers

| Cruise altitude | As designed | With EMCON |
|---|---|---|
| 3,000 m | 6.39% | 25.28% |
| 3,400 m | 7.39% | 27.19% |
| 3,600 m | 31.44% | 56.07% |
| 4,500 m | 32.92% | 57.38% |

500 metres of cruise altitude removes the dominant threat entirely — a **4.9×** improvement for no mass and no part. With EMCON as well, 56%. Layer 1 fixed the cruise altitude on range and propulsion grounds; nothing in the package knew there was a ceiling worth clearing.

#### Ranking: survival bought per kilogram and per euro

| Fix | ΔP_s | Mass | EUR | ΔP_s/kg | ΔP_s/k€ |
|---|---|---|---|---|---|
| EMCON: minimum-power link, duty plan, steered antenna | +18.89% | 0.000 kg | 1,400 | — | 0.1349 |
| silencer chamber +10 dB at the firing frequency | +0.87% | 0.276 kg | 451 | 0.0315 | 0.0193 |
| dual-routed aileron and tail servo feeders | +0.14% | 0.304 kg | 315 | 0.0047 | 0.0045 |
| self-sealing fuel bladder liner | +0.16% | 0.494 kg | 787 | 0.0033 | 0.0021 |
| redundant recovery initiator run | +0.01% | 0.014 kg | 104 | 0.0036 | 0.0005 |
| second flight computer + IMU | +0.10% | 0.350 kg | 2,731 | 0.0030 | 0.0004 |
| four bay doors, closed after release | +0.00% | 0.561 kg | 1,424 | 0.0000 | 0.0000 |
| conductive veil in the E-glass cowl | +0.00% | 0.043 kg | 177 | 0.0000 | 0.0000 |
| exhaust/cooling-air ejector mixer | +0.00% | 0.125 kg | 478 | 0.0000 | 0.0000 |
| **All nine** | **+29.51%** | **2.169 kg** | **7,868** | | |

EMCON is first on both rankings and weighs nothing. After it the order is set by whether a fix touches the dominant chain: the silencer does, because the MANPADS team is cued by ear; the bay doors and the cowl veil touch the radar chains, which are not dominant here; the vulnerability fixes touch a saturated P(K\|H) and therefore buy less than their mass suggests. The ranking is scenario-dependent by construction — against a radar-directed short-range defence the doors and the veil go to the top — but EMCON is first in every scenario and it is free. The bay doors should be built regardless, because they are the only item with a **negative** drag cost.

#### Against what the design currently spends mass on

The recovery system weighs 3.93 kg, 7.5% of MTOW and 1.8× the entire survivability package costed above, and its function is to bring the airframe back undamaged from a flight it has already survived. In the contested scenario modelled here, 94% of sorties never reach the point where that parachute matters. There is no argument for deleting it — it is a real requirement for a reusable aircraft. There is an argument that a programme willing to spend 3.93 kg recovering the airframe has never been asked whether 2.17 kg and an emission-control plan might be worth spending on getting it home in the first place. It has not been asked, because until this module the package contained no survivability analysis at all.

**REQUIREMENT R-SIG-5** — a survivability assessment against the actual threat laydown, with P(E\|D) and P(H\|E) from real weapon data. Acceptance: a per-sortie loss rate the operator will accept, and an EMCON concept that achieves it.

### 7. Upstream findings

Six, none of them edits. (1) `prop`'s deferred acoustic conditional is answered: the reduction drive buys no acoustic signature and its selection stands, but its statement should be corrected. (2) `install` sizes its silencer by a back-pressure rule and never computes an insertion loss; the exact figure is 4.27 dB at the only frequency that matters. (3) `install`'s flat mount plate and firewall sit normal to the flight direction behind a radar-transparent cowl and are the brightest nose-on scatterer. (4) `sys` radiates 9.3 dB more C2 power than its own mission radius needs, while its own antenna check says neither ground plane fits. (5) `sd`'s stiffness-driven spar is ballistically tolerant for free and nothing records it. (6) `cav`'s open-cavity drag plus this file's 35 dB together justify bay doors that neither module could justify alone — and layer 1's 3,000 m cruise altitude sits 500 m below the dominant threat's ceiling.

### 8. Data provenance

**CALCULATED**, by `fischer26m_sig.py`, re-runnable, pure standard library. Methods are classical and named at the point of use: Gutin/Deming rotational noise, a trailing-edge dipole for broadband, Munjal's expansion-chamber transmission loss, ISO 9613-1 absorption, physical-optics RCS (Knott/Shaeffer/Tuley forms), Planck band-fraction integration for the infrared, a Blackwell-type contrast threshold for the visual, the one-way intercept and search-radar equations, and Ball's vulnerable-area and survivability formulations. **Nothing here is measured.** The radars, the ESM receiver, the IR sensor, the fragments and the entire defensive laydown are **stated generic** parameters, each a named constant. The physical-optics RCS is **not valid at L-band** and says so. Five requirements (R-SIG-1 to R-SIG-5) name the tests and analyses that would close what this file can only estimate. No 26-M has been built or flown, and no signature of any kind has ever been measured on one.

<details>
<summary>Full calculator output</summary>

```

============================================================================================
  0. STATE — every number below is imported, none is restated
============================================================================================
  MTOW (sd)                          52.22 kg   empty 33.62 kg, fuel 4.60 kg, 4 x 3.5 kg stores
  wing / span / MAC (pd)              2.50 m^2  5.00 m, MAC 514 mm, sweep 0 deg, dihedral 2 deg
  overall length (loft)              2.767 m   body 2.30 m, section n = 2.80
  cruise (pd/sd)                      26.8 m/s  at 3000 m, radius 237 km, 7.25 h
  propeller (prop)                     610 mm   2-blade, 1.0:1, tip 189.5 m/s, 198 Hz BPF
  engine (pd/install)                 2.80 kW  at 6500 rpm, firing 108 Hz, EGT 708 C
  store bay (cav)                      420 mm  x 206 x 102 deep, OPEN cavity, 8 mm clearance
  transmitters (sys)                   2.0 W  C2 + 5.0 W video + 130 W EW at 50% terminal duty
  harness (sys)                        541 g   over 8.48 m of routed run
  spar cap (sd)                       90.4 mm^2 stiffness-driven, 60.8 mm^2 needed for strength
     Nothing in this module changes any of those. Every result below is a consequence of
     them.

============================================================================================
  1. ACOUSTIC SIGNATURE — and the only detection range that is short
============================================================================================
  SOURCES, ALL IMPORTED — nothing about the propeller is chosen here
     adopted propeller (prop)     2 blade, 610 mm, drive ratio 1.0
     cruise rev speed                 5934 rpm   (98.90 rev/s)
     tip speed                       189.5 m/s   helical M 0.583
     thrust / torque                 38.85 N / 2.207 N.m   (BEMT converged)
     blade passing frequency         197.8 Hz
     total blade area                148.6 cm^2
     engine firing frequency         108.3 Hz   (1/rev, two-stroke)
     exhaust mass flow / EGT          4.89 g/s / 708 C   (install)
     silencer                          600 cm^3, 75 x 136 mm (install)

  FREE-FIELD SOURCE LEVELS AT 100 m, PEAK DIRECTION (theta = 105 deg)
     Gutin rotational dipole with Deming finite-chord factor; exhaust
     monopole pulse train through install's chamber; TBL-dipole broadband.
     harmonic    prop f      prop SPL      exh f    exh SPL   silencer TL
       m=1       197.8 Hz     55.36 dB     108.3 Hz    55.05 dB     4.27 dB
       m=2       395.6 Hz     49.02 dB     216.7 Hz    55.32 dB     8.77 dB
       m=3       593.4 Hz     41.27 dB     325.0 Hz    53.53 dB    11.80 dB
       m=4       791.2 Hz     32.96 dB     433.3 Hz    50.13 dB    13.95 dB
       m=5       989.0 Hz     24.35 dB     541.7 Hz    43.78 dB    15.53 dB
     propeller broadband (100-4000 Hz)      46.73 dB   (7.93 mW radiated)
     clean airframe (same model)            32.67 dB   14.1 dB below the prop
     UNSILENCED exhaust fundamental         59.31 dB   -> silenced 55.05 dB
     The airframe is 20-plus dB down and never matters. What matters is the line above
     it: the loudest single component of this aircraft is not the propeller. It is the
     engine firing frequency, and the silencer install specified removes almost none of
     it.
     (The exhaust series is truncated at m=5: a rectangular pulse train of duty 1/6 has
     an exact null at m=6, which is an artefact of the idealised pulse shape, not of the
     engine.)

  DIRECTIVITY — overall level at 300 m vs angle from the propeller axis
     theta = 0 is dead ahead, 90 is the plane of rotation, 180 is astern.
     theta      prop tones   exhaust    broadband    OASPL
       10 deg      12.55      51.05       37.36     51.24 dB
       30 deg      28.40      51.05       37.36     51.26 dB
       60 deg       0.17      51.05       37.36     51.24 dB
       90 deg      44.00      51.05       37.36     51.99 dB
      105 deg      46.89      51.05       37.36     52.59 dB
      120 deg      47.13      51.05       37.36     52.66 dB
      150 deg      39.98      51.05       37.36     51.55 dB
      170 deg      22.38      51.05       37.36     51.24 dB
     The propeller dipole nulls on its own axis and peaks just aft of the rotation
     plane, which is where a ground observer sits as the aircraft passes. The exhaust
     monopole is omnidirectional, so it sets the level everywhere else.

  PROPAGATION TO A GROUND LISTENER — spreading, ISO 9613-1 absorption,
  coherent two-ray ground effect, aircraft on the cruise leg at 3000 m
     path-mean atmosphere 5.2 C, 85.7 kPa, 70% RH (STATED)
     ground range   slant     absorption   ground eff    OASPL   loudest tone
          0.0 km    3.00 km     1.01 dB     +4.52 dB    32.92   108.3 Hz exhaust 29.0 dB
          0.5 km    3.04 km     1.02 dB     +4.47 dB    32.28   108.3 Hz exhaust 28.8 dB
          1.0 km    3.16 km     1.06 dB     +4.24 dB    30.93   108.3 Hz exhaust 28.2 dB
          2.0 km    3.60 km     1.21 dB     +2.74 dB    26.98   108.3 Hz exhaust 25.4 dB
          3.0 km    4.24 km     4.72 dB     +4.58 dB    25.10   325.0 Hz exhaust 20.8 dB
          5.0 km    5.83 km     4.55 dB     +4.60 dB    21.01   216.7 Hz exhaust 20.0 dB
          8.0 km    8.54 km     2.87 dB     -1.11 dB    15.67   108.3 Hz exhaust 12.4 dB
         12.0 km   12.37 km     4.15 dB     +2.18 dB    11.63   108.3 Hz exhaust 11.2 dB

  DETECTION RANGE — the number that matters
     stated background            30 dB re 20 uPa, 1/3-octave, quiet rural night
     unaided listener criterion   tone +0 dB re the critical band (36 Hz wide at 108 Hz)
     ground sensor criterion      tone +6 dB re a 1 Hz FFT bin, known frequency
     -> the sensor's processing gain over the ear is 9.6 dB

     case                                  listener        acoustic sensor
     cruise at 3000 m, ground range        not detected       5.43 km  
     low pass at 300 m, ground range          1.96 km         5.87 km  
     margin directly overhead at cruise     -2.11 dB      +8.71 dB
     At its 3000 m cruise altitude the 26-M is INAUDIBLE to an unaided listener by 2.1
     dB even directly overhead — and comfortably detectable by a $200 microphone and an
     FFT out to 5.4 km of ground range, i.e. anywhere inside a 6.2 km slant sphere.
     Acoustic detection of this aircraft is a solved problem for anyone who has bothered
     to put a microphone out, and it is not solved by flying higher: the loudest tone is
     108 Hz, where the atmosphere absorbs 0.335 dB/km and spherical spreading is the
     only loss there is.

  RE-RUN AT THE SETTLED DESIGN POINT — what the lower cruise speed did
     Layer 1 re-derived cruise from 30 to 26.82 m/s. Airspeed enters
     this model in exactly two places — the propeller's own operating
     point, which `prop` re-converged (BEMT thrust 38.85 N, torque 2.207 N.m,
     5934 rpm), and the V^6 trailing-edge broadband of the blades and
     the airframe. It does NOT enter the tones that set detection.
     quantity                                     at 30 m/s  at 26.82 m/s
     propeller broadband at 100 m, dB                 46.84         46.73
     airframe broadband at 100 m, dB                  35.60         32.67
     sensor detection range, km                        5.43          5.43
     listener detection range, km              not detected  not detected
     THE DETECTION RANGE DID NOT MOVE, and that is the finding, not an
     omission: detection is set by the 108 Hz exhaust tone, which is a
     function of ENGINE SPEED, not of airspeed. Broadband fell 0.3 dB
     with V^6, and it was already 8 dB below the 108 Hz tone that
     does the detecting.
     THE ENGINE SPEED IS THE ONE THAT MATTERS, AND THIS FILE USES THE
     RATED ONE. `install` sizes the exhaust at rated power, so 108 Hz and
     4.89 g/s are a FULL-POWER source quoted against a CRUISE flight
     condition. At the cruise operating point `prop` actually converged —
     5934 rpm, 0.91 of rated — the firing tone is 98.9 Hz. Scaling the
     source with engine speed (frequency exactly, swept volume flow to
     first order, EGT and trapping NOT re-solved, so this OVERSTATES the
     part-power source):
       sensor detection range   5.43 km at rated -> 4.90 km at the cruise point  (-10%)
       listener overhead margin -2.11 dB -> -4.45 dB
     So the published 5.4 km is CONSERVATIVE by 1.11x and the direction is
     stated rather than assumed. It changes no conclusion: the aircraft is
     still detectable by a microphone at kilometres of range on the cruise
     leg, and the fix is still the silencer, not the airspeed.
     WHAT WOULD CHANGE IT is a part-power exhaust model — trapping
     efficiency, scavenge ratio and EGT at cruise load — which `install`
     does not have and this file will not invent. REQUIREMENT R-SIG-1's
     flyover measurement is specified 'at cruise power' and settles it.
     The deep hole near 60 deg is the classical Gutin thrust/torque dipole cancellation,
     where T cos(theta) equals Q c/(Omega Re^2). A real propeller does not null that
     hard, because its loading is neither compact nor steady; treat the null as the
     model's, not the aircraft's. It does not affect any conclusion here, because the
     exhaust monopole fills it.

  THE REDUCTION DRIVE — the trade prop rejected, re-opened on acoustics
     adopted    ratio 1.0, 2 blade, 610 mm, tip 189.5 m/s, eta 0.7597, range score 698.0 km
     rejected   ratio 2.2, 2 blade, 860 mm, tip 118.0 m/s, eta 0.8093, range score 644.7 km
     range cost of the reduction      53.4 km  (-7.6%), plus 0.55 kg of belt drive
     propeller blade passing         197.8 Hz  ->  87.3 Hz

     sensor detection range, ground range at cruise:
       propeller ALONE, direct drive           0.36 km
       propeller ALONE, 2.2 reduction         not detected
       whole aircraft, direct drive            5.43 km
       whole aircraft, 2.2 reduction             5.43 km
       change bought by the reduction drive     +0.0 m
     This is the answer to the question the propeller trade left open, and it is not the
     answer anyone expected. The reduction drive does exactly what prop said it does —
     it takes 72 m/s off the tip speed and 10 dB off the propeller's own rotational
     noise — and it buys the aircraft NOTHING, because the propeller is not what anybody
     detects. The detection tone is the engine firing frequency coming out of an
     expansion chamber that is acoustically transparent at 108 Hz. Spending 0.55 kg and
     8% of the range on a belt drive to quieten a source that is already below the
     detection threshold is the most expensive way to change nothing that this package
     has found. ACOUSTICS DOES NOT REOPEN THE REDUCTION DRIVE. It reopens the silencer.

  WHY THE SILENCER DOES NOTHING AT 108 Hz, AND WHAT WOULD
     Munjal exact TL at 108 Hz              4.27 dB
     low-frequency collapse                4.30 dB   TL -> 10log10[1 + (k V/2A_p)^2]
     At kL = 0.150 rad the chamber is acoustically a lump, and the exact
     expansion-chamber TL collapses to a form that depends only on the chamber VOLUME
     and the TAILPIPE AREA — the aspect ratio drops out entirely. So no repackaging of
     install's 600 cm^3 can can help. There are exactly two levers, and both are priced
     below by the formulas install already uses.

     target IL   chamber vol   +mass    or tailpipe   back pressure  pump power
         6 dB        796 cm^3  +0.069 kg      15.63 mm        5.42 kPa      29.4 W
        10 dB       1383 cm^3  +0.276 kg      11.86 mm       16.38 kPa      88.7 W
        14 dB       2264 cm^3  +0.587 kg       9.27 mm       43.88 kPa     237.7 W
     for reference, install's silencer as built: 600 cm^3, 3.08 kPa back pressure, 16.7 W pumping

     sensor detection range with +10 dB of exhaust IL: 5.43 km -> 0.36 km  (15.3x reduction)
     listener at 300 m with the same fix: 1.96 km -> 0.65 km
     276 grams of chamber — 0.72% of the fuselage volume loft computes — collapses the
     acoustic detection range by 15.3x. Against 0.55 kg and 8% of the range for a
     reduction drive that changes nothing, that is the whole of the acoustic argument.
     The tailpipe lever is the wrong one: shrinking the pipe to 11.9 mm buys the same 10
     dB but takes back pressure from 3.1 to 16.4 kPa, and install is explicit that on a
     two-stroke the real cost of back pressure is lost trapping efficiency, which its
     model cannot compute.

  REQUIREMENT R-SIG-1  Flyover noise measurement, SAE ARP1846 or ICAO Annex 16
     App. 6 style: 1/3-octave spectra at 3 microphone stations, level pass at
     3000 m and at 300 m, engine at cruise power. ACCEPTANCE: the
     108 Hz firing tone at or below 30 dB at 2 km
     ground range. This file's K_TE broadband constant and its BLOWDOWN_DEG
     pulse duty are both ASSUMED and both are measured by the same test.

============================================================================================
  2. RADAR CROSS-SECTION — physical optics, and where it stops being true
============================================================================================
  METHOD AND ITS VALIDITY BAND, BEFORE ANY NUMBER
     Physical optics with the standard closed forms: flat plate, singly-curved surface,
     doubly-curved cap, right dihedral and right trihedral, each with its own aperture
     pattern. PO is a HIGH-FREQUENCY approximation. It is trustworthy when every
     scatterer is large compared with the wavelength and the observer is near a specular
     flash, and it is wrong — sometimes by 10 dB, sometimes in the wrong direction —
     everywhere else.

     band          lambda    fuselage breadth/lam   span/lam   bay depth/lam
     L-band  (acquisition)   230.6 mm       1.86            21.7       0.44
     X-band  (fire control)   31.6 mm      13.63           158.4       3.23
     At X-band every dimension that matters is many wavelengths and PO is doing what it
     is for. At L-band the fuselage is under two wavelengths across and the bay is half
     a wavelength deep: that is the RESONANCE region, where PO has no standing at all.
     The L-band column below is therefore an ORDER OF MAGNITUDE and is quoted only
     because an acquisition radar is the sensor that decides whether this aircraft gets
     engaged. An honest L-band number needs a method-of-moments or MLFMM solve on loft's
     actual surface — that is REQUIREMENT R-SIG-2 below, and it is a week of compute,
     not a research programme.
     Two further limits, stated rather than buried. (a) Powers are summed INCOHERENTLY,
     so every figure is the mean over random relative phase; a single realisation lobes
     over roughly +-20 dB and a real measurement of one airframe at one aspect can
     legitimately sit anywhere in that band. (b) PO returns EXACTLY ZERO wherever no
     facet is specular. Real aircraft do not; the gaps are filled by edge diffraction,
     creeping and travelling waves, none of which this method has. A crude edge term
     (K_EDGE, ASSUMED) is included so the non-specular sectors are not literal zeros,
     but the MEDIAN of the loaded aircraft below is a LOWER BOUND and should be read as
     'small', not as the number printed.

  IS A COMPOSITE AIRFRAME A LOW-RCS AIRFRAME? NO.
     CFRP skin, one reflection, L-band :  0.03 dB of loss   (sigma_CFRP 1e+04 S/m, ASSUMED)
     CFRP skin, one reflection, X-band :  0.09 dB of loss   (sigma_CFRP 1e+04 S/m, ASSUMED)
     Carbon fibre is a conductor. At both bands a cured CFRP laminate reflects within a
     tenth of a dB of a metal sheet, so nothing in lam's layup buys any signature at
     all. The only radar-transparent structure on this aircraft is install's E-GLASS
     cowl — and that transparency is a liability, not an asset, because of what sits
     behind it.

  WHAT THE LOFT ACTUALLY PRESENTS — computed from loft's own surfaces
     NACA 4415 lower surface, flattest radius      5115.4 m  at 34% chord
     NACA 4415 upper surface, flattest radius        2.66 m  at 78% chord
     L-band : wing lower electrical flat    505 mm of a 514 mm chord; fuselage side flat   176 mm of 320 mm
     X-band : wing lower electrical flat    440 mm of a 514 mm chord; fuselage side flat    87 mm of 320 mm
     Two geometry decisions taken for other reasons show up here. loft's superellipse
     exponent N_SECT = 2.80 was chosen for internal volume; a superellipse with n > 2
     has EXACTLY ZERO curvature at its widest point, so the fuselage sides and belly are
     locally flat plates, not cylinders. And the NACA 4415 lower surface is inflected,
     so it too is flat over 440 mm of chord at X-band — pointed straight at any radar on
     the ground.

  RCS BY ASPECT — azimuth 0 = nose-on, 90 = starboard beam, 180 = tail-on
  Elevation is the radar's, seen from the aircraft: a ground threat is BELOW.

     L-band  (acquisition)   lambda 230.6 mm
       aspect        el=0 (co-altitude)          el=-10 (ground threat)
                    loaded      bays empty      loaded      bays empty
          0 deg        0.5          0.5          0.9          2.5   dBsm
         15 deg       -2.0         -2.0         -4.5         -0.4   dBsm
         30 deg       -4.9         -2.1         -9.6         -3.8   dBsm
         45 deg       -5.1         -2.2         -9.0         -3.7   dBsm
         60 deg       -4.0         -1.6         -8.2         -3.3   dBsm
         90 deg       15.9         15.9         10.3         11.1   dBsm
        120 deg       -6.8         -2.9        -13.7         -4.4   dBsm
        150 deg       -8.7         -3.6        -24.6         -5.1   dBsm
        180 deg      -12.0        -12.0          3.0          4.1   dBsm
       el    +0, loaded:  median    -4.6   mean     4.3   peak    15.9 dBsm
       el    +0, EMPTY :  median    -2.2   mean     4.6   peak    15.9 dBsm
       el   -10, loaded:  median    -9.1   mean    -2.1   peak    10.3 dBsm
       el   -10, EMPTY :  median    -3.3   mean     0.5   peak    11.1 dBsm

     X-band  (fire control)   lambda 31.6 mm
       aspect        el=0 (co-altitude)          el=-10 (ground threat)
                    loaded      bays empty      loaded      bays empty
          0 deg       16.7         16.7          2.3         14.8   dBsm
         15 deg        3.5          3.5        -14.7         11.9   dBsm
         30 deg        2.8         12.4        -23.9         11.9   dBsm
         45 deg        2.8         12.4        -24.1         11.9   dBsm
         60 deg        3.8         12.5        -23.7         11.9   dBsm
         90 deg       32.4         32.4         12.4         21.3   dBsm
        120 deg        0.3         12.2        -28.4         11.9   dBsm
        150 deg       -2.3         12.0        -29.7         11.9   dBsm
        180 deg      -12.1        -12.1          1.1         14.7   dBsm
       el    +0, loaded:  median     1.7   mean    13.4   peak    32.4 dBsm
       el    +0, EMPTY :  median    10.7   mean    14.6   peak    32.4 dBsm
       el   -10, loaded:  median   -23.6   mean    -3.9   peak    12.4 dBsm
       el   -10, EMPTY :  median    11.9   mean    11.5   peak    21.3 dBsm

  WHAT IS BRIGHT, AND WHY — X-band group breakdown, ground-threat geometry
     az   0 loaded  total    2.3 dBsm  |  empennage   -0.6  engine   -2.9  bays   -7.5  wing   -9.4  fuselage  -16.1
     az   0 EMPTY   total   14.8 dBsm  |  bays   14.6  empennage   -0.6  engine   -2.9  wing   -9.4  fuselage  -16.1
     az  45 loaded  total  -24.1 dBsm  |  engine  -25.2  bays  -32.3  empennage  -38.0  fuselage  -41.4  wing  -41.9
     az  45 EMPTY   total   11.9 dBsm  |  bays   11.9  engine  -25.2  empennage  -38.0  fuselage  -41.4  wing  -41.9
     az  90 loaded  total   12.4 dBsm  |  wing    9.1  fuselage    9.1  bays   -1.3  empennage   -4.8  engine -300.0
     az  90 EMPTY   total   21.3 dBsm  |  bays   20.8  wing    9.1  fuselage    9.1  empennage   -4.8  engine -300.0
     az 135 loaded  total  -30.6 dBsm  |  bays  -32.3  empennage  -38.0  fuselage  -41.4  wing  -42.0  engine -300.0
     az 135 EMPTY   total   11.9 dBsm  |  bays   11.9  empennage  -38.0  fuselage  -41.4  wing  -42.0  engine -300.0
     Three things dominate, and none of them is the airframe shape. (1) NOSE-ON, the
     brightest scatterer on the aircraft is install's engine bay: a flat 220 x 240 mm
     aluminium mount plate and a flat firewall, both normal to the flight direction,
     both sitting behind an E-glass cowl that is transparent to radar. That is a flat
     plate aimed at the threat. (2) AT BEAM ASPECT, the wing-to-fuselage corner and the
     tailplane-to-fin corner are right dihedrals metres long — a conventional cruciform
     tail is a corner reflector, which is the reason low-observable aircraft do not have
     one. (3) EVERYWHERE BELOW, once the stores are gone, the four open recesses are
     corner-reflector arrays.

  THE STORE BAYS — the dominant contributor, and it is already in cav
     single recess              L/D  4.12  L/W  2.04  OPEN
     tandem pair, shared bay    L/D  8.24  L/W  4.08  OPEN
     bay mouth 420 x 206 mm, depth 102 mm, running clearance 8 mm (cav)
     L-band : half-wave 115.3 mm vs a 8 mm loaded clearance -> loaded bay is electrically CLOSED
     X-band : half-wave 15.8 mm vs a 8 mm loaded clearance -> loaded bay is electrically CLOSED
     X-band median at el -10: loaded -23.6 dBsm  ->  empty 11.9 dBsm  = +35.5 dB
     With the stores in, the running clearance cav specified is a small fraction of a
     wavelength at both bands and the recess is electrically shut. With them gone it is
     four open boxes with sharp internal corners, and the trihedral corner is the single
     most efficient retroreflector in radar. Read the empty figure as 'tens of square
     metres, an order of magnitude worse than loaded' rather than as the number printed:
     an ideal trihedral is an upper bound, and a real bay with ejector feet, cabling and
     rib flanges in it will not achieve it. The direction of the result is not in doubt.
     THE 26-M IS QUIETEST ON THE WAY IN AND LOUDEST ON THE WAY OUT, which is exactly
     backwards.

  DETECTION RANGE AGAINST TWO STATED GENERIC RADARS
     L-band acquisition     a vehicle-mounted tactical surveillance set
       f 1.30 GHz, P_avg 500 W, G 33 dBi, NF 3 dB, losses 8 dB, S/N 13 dB, dwell 20 ms
       calibration: this set makes  180.5 km on 1 m^2 and  57.1 km on 0.01 m^2
     X-band counter-UAS     a solid-state counter-UAS / short-range air-defence set
       f 9.50 GHz, P_avg 30 W, G 30 dBi, NF 4 dB, losses 5 dB, S/N 13 dB, dwell 100 ms
       calibration: this set makes   39.2 km on 1 m^2 and  12.4 km on 0.01 m^2

     Self-consistent solve: the ground radar's elevation depends on range,
     and the RCS depends on elevation, so R is solved, not assumed.
     radar                     stores aboard    bays empty     ratio
     L-band acquisition          140.5 km      161.1 km     1.15x
     X-band counter-UAS           11.3 km       77.8 km     6.86x
     for scale, the 4/3-earth radio horizon at 3000 m to a 10 m mast is 239 km (sys)
     and the mission radius layer 1/sys plans for is 237 km
     The X-band set does not see the loaded aircraft until 11 km, which is inside the
     engagement envelope of most of what it cues — that is a genuinely useful result for
     the ingress. The same set sees the aircraft with its bays open at 78 km. The L-band
     acquisition set sees it at over a hundred kilometres in either state, which is
     beyond this method's honest reach at that wavelength but is almost certainly the
     right order: an aircraft this size is not hidden from a metre-wave-class radar by
     anything short of shaping it, and it is not shaped.

  WHAT WOULD HELP, AND WHAT EACH COSTS IN THE OTHER MODULES' UNITS
     mfg unit cost at n=50, for scale:  EUR 73,649  (193 h at $95/h)

     1. BAY DOORS, closed after release  ------------------------------
        4 doors of 865 cm^2, 3 plies of lam's twill (0.349 kg/m^2)
        mass      skin   362 g + hinges/latches (55%, ASSUMED) =   561 g   (1.07% of MTOW)
        RCS       removes the empty-bay term: +11.9 -> -23.6 dBsm median
        DRAG      NEGATIVE cost: cav's open-cavity drag is 1.71 N at cruise,
                  dCD0 0.00209 on a clean CD0 of 0.02657 = 7.9% of the clean polar,
                  recovered on the whole return leg
     2. RAM LINER IN THE BAY INTERIORS  --------------------------------
        0.857 m^2 of internal area at 2.0 kg/m^2 (ASSUMED) = 1.71 kg for ~10 dB
        3.1x the mass of the doors for 10 dB instead of 35 dB. Strictly worse. Rejected.
     3. CONDUCTIVE VEIL IN THE E-GLASS COWL  ---------------------------
        0.51 m^2 of cowl (install) at 0.085 kg/m^2 (ASSUMED) = 43 g
        nose-on X-band at el +0:   16.7 ->  -10.6 dBsm   (engine group alone 16.6)
        nose-on X-band at el -10:    2.3 ->    0.7 dBsm   (engine group alone -2.9)
        DRAG zero, MASS 43 g, and it also solves an EMC
        problem sys does not currently have a shield for.
     4. TILT THE FIREWALL AND THE MOUNT PLATE  -------------------------
        12 deg of tilt moves the flat-plate specular out of the nose sector:
        engine-group return nose-on, co-altitude: 16.6 -> 1.4 dBsm once tilted 12 deg
        MASS zero, DRAG zero. COST: install's bolt group, its firewall
        shear-flow case and its 0.44 m station all move.
     5. SWEEP OR SERRATE THE WING LEADING EDGE  ------------------------
        the LE carries 1.66 deg of sweep today (loft), which is what
        keeps its 16 m^2 broadside specular -24 dB down nose-on.
        More sweep costs layer 1's polar and layer 2's spar directly and is
        NOT recommended on signature grounds alone.
     The ranking is not close. Bay doors cost 0.56 kg, remove the single largest radar
     contributor on the aircraft, and GIVE BACK 2.15 N of cruise drag on every return
     leg — they are the only fix in this file that pays for its own mass. The cowl veil
     costs 43 grams and removes the nose-on flat plate. Everything else is either
     heavier for less, or costs somebody else's module a redesign.

  REQUIREMENT R-SIG-2  Method-of-moments or MLFMM solve of loft's actual
     surface at both bands, loaded and empty, full sphere, both polarisations,
     with the engine, mount plate and bay internals modelled as conductors.
     ACCEPTANCE: median RCS at el -10 within 6 dB of this file at X-band, and
     an L-band answer that this file cannot supply at all. Then one outdoor
     range measurement of a complete airframe to close it.

============================================================================================
  3. INFRARED SIGNATURE — and the one term that cannot be suppressed
============================================================================================
  SOURCE TEMPERATURES, ALL FROM install — none re-derived here
     exhaust gas (EGT)               981.1 K  (708 C)
     tailpipe wall, in cowl flow     678.1 K  (405 C)
     tailpipe wall, still air        793.2 K  (520 C)
     cylinder head                   369.0 K  (96 C)
     cooling-air exit                300.9 K  (ambient + 32.2 K)
     ambient at 3000 m               268.6 K
     Wien peak of the tailpipe        4.27 um  -> squarely in MWIR
     Wien peak of the EGT             2.95 um

  SKIN TEMPERATURE — solar loading against forced convection at cruise
     cruise Reynolds on the MAC    7.401e+05
     convective coefficient           76.0 W/m^2.K   (Nu = 0.037 Re^0.8 Pr^1/3)
     absorbed solar (alpha 0.35, sun 45 deg)    247.5 W/m^2
     sunlit upper skin              270.21 K  = ambient +1.56 K
     shaded lower skin              269.72 K  = ambient +1.07 K
     Solar loading is almost irrelevant on this aircraft. At 27 m/s over a 514 mm chord
     the convective coefficient is 76 W/m^2.K, which pins the skin within 1.6 K of
     ambient no matter what colour it is painted. That has a consequence the paint shop
     cannot fix: the airframe sits at ambient, and ambient at 3000 m is 269 K, while the
     sky behind it radiates like 230 K. A 39 K contrast over four square metres is not a
     hot spot, it is the whole aeroplane, and no suppression scheme in this section
     touches it.

  EXHAUST PLUME — free-jet similarity on install's gas conditions
     exit velocity                    53.4 m/s   (install), into 27 m/s of co-flow
     initial excess temperature      712.4 K
     length to a 50 K excess          1.38 m   = 0.60 fuselage lengths
     area-mean plume temperature     357.1 K   over 0.415 m^2 of side projection

  BAND-INTEGRATED CONTRAST INTENSITY (Planck band fractions computed here)

     MWIR 3-5 um   LOOK-UP  (ground sensor, sky background)   background 230 K
       tailpipe, exposed run              A  0.0011 m^2  T  678.1 K  eps 0.80   dI    +0.948 W/sr
       tailpipe exit aperture             A  0.0003 m^2  T  981.1 K  eps 1.00   dI    +1.537 W/sr
       exhaust plume                      A  0.4148 m^2  T  357.1 K  eps 0.15   dI    +0.671 W/sr
       cowl cooling-air exit              A  0.0054 m^2  T  300.9 K  eps 0.90   dI    +0.009 W/sr
       cylinder head through the exit     A  0.0030 m^2  T  369.0 K  eps 0.80   dI    +0.035 W/sr
       airframe skin, lower surface       A  3.8041 m^2  T  269.7 K  eps 0.90   dI    +1.652 W/sr
       TOTAL                                                              dI    +4.852 W/sr

     MWIR 3-5 um   LOOK-DOWN (airborne sensor, terrain background)   background 288 K
       tailpipe, exposed run              A  0.0011 m^2  T  678.1 K  eps 0.80   dI    +0.947 W/sr
       tailpipe exit aperture             A  0.0003 m^2  T  981.1 K  eps 1.00   dI    +1.537 W/sr
       exhaust plume                      A  0.4148 m^2  T  357.1 K  eps 0.15   dI    +0.606 W/sr
       cowl cooling-air exit              A  0.0054 m^2  T  300.9 K  eps 0.90   dI    +0.004 W/sr
       cylinder head through the exit     A  0.0030 m^2  T  369.0 K  eps 0.80   dI    +0.033 W/sr
       airframe skin, upper surface       A  3.8041 m^2  T  270.2 K  eps 0.90   dI    -1.921 W/sr
       TOTAL                                                              dI    +1.205 W/sr

     LWIR 8-12 um   LOOK-UP  (ground sensor, sky background)   background 230 K
       tailpipe, exposed run              A  0.0011 m^2  T  678.1 K  eps 0.80   dI    +0.581 W/sr
       tailpipe exit aperture             A  0.0003 m^2  T  981.1 K  eps 1.00   dI    +0.391 W/sr
       exhaust plume                      A  0.4148 m^2  T  357.1 K  eps 0.04   dI    +1.264 W/sr
       cowl cooling-air exit              A  0.0054 m^2  T  300.9 K  eps 0.90   dI    +0.147 W/sr
       cylinder head through the exit     A  0.0030 m^2  T  369.0 K  eps 0.80   dI    +0.213 W/sr
       airframe skin, lower surface       A  3.8041 m^2  T  269.7 K  eps 0.90   dI   +46.003 W/sr
       TOTAL                                                              dI   +48.599 W/sr

     LWIR 8-12 um   LOOK-DOWN (airborne sensor, terrain background)   background 288 K
       tailpipe, exposed run              A  0.0011 m^2  T  678.1 K  eps 0.80   dI    +0.563 W/sr
       tailpipe exit aperture             A  0.0003 m^2  T  981.1 K  eps 1.00   dI    +0.385 W/sr
       exhaust plume                      A  0.4148 m^2  T  357.1 K  eps 0.04   dI    +0.916 W/sr
       cowl cooling-air exit              A  0.0054 m^2  T  300.9 K  eps 0.90   dI    +0.045 W/sr
       cylinder head through the exit     A  0.0030 m^2  T  369.0 K  eps 0.80   dI    +0.163 W/sr
       airframe skin, upper surface       A  3.8041 m^2  T  270.2 K  eps 0.90   dI   -25.159 W/sr
       TOTAL                                                              dI   -23.087 W/sr

  DETECTION RANGE AGAINST A STATED GENERIC IR SENSOR
     cooled MWIR staring seeker/search head
       D* 1e+11 cm.Hz^0.5/W, 15 um pitch, 5 ms integration, 100 mm aperture, tau_opt 0.70, S/N 8 dB
       -> NEP 1.50e-13 W, NEI 1.721e-10 W/m^2 (DERIVED)
       band extinction 0.20/km MWIR, 0.30/km LWIR (STATED, stand-ins for MODTRAN)

     band / geometry                       contrast dI      detection range
     MWIR look-up, sky bg                  +4.85 W/sr         20.86 km
     MWIR look-down, terrain               +1.20 W/sr         16.33 km
     LWIR look-up, sky bg                 +48.60 W/sr         21.41 km
     LWIR look-down, terrain              -23.09 W/sr         19.54 km
     One sensor is used for both bands, which is a comparison of SOURCE strength, not of
     sensors: an LWIR array with the same NEI is a different and generally more
     expensive device. The point of the two rows is that the aircraft's MWIR signature
     is a set of small hot objects that CAN be suppressed, and its LWIR signature is
     four square metres of ambient-temperature skin that cannot.

  SUPPRESSION OPTIONS AND WHAT THEY COST IN install's UNITS
     1. MIX THE EXHAUST INTO THE COOLING-AIR EXIT (ejector) --------------
        install's cooling flow is 13.3x the exhaust flow (65.3 vs 4.89 g/s)
        enthalpy-balanced mixed temperature      354.6 K  (81 C)
        against an EGT of                        981.1 K
        COST: back pressure 3.08 -> 4.62 kPa (+50%, ejector K 3 ASSUMED)
              pumping power  16.7 -> 25.0 W = +0.30% of rated
              mass, stainless mixing shroud   125 g
        MWIR look-up: +4.85 -> +2.33 W/sr, range 20.9 -> 18.4 km
        LWIR look-up: +48.60 -> +47.67 W/sr, range 21.4 -> 21.4 km
     2. EXHAUST OVER THE UPPER SURFACE (hide the pipe from below) --------
        MWIR look-up: +4.85 -> +2.37 W/sr, range 20.9 -> 18.5 km
        LWIR look-up: +48.60 -> +47.63 W/sr, range 21.4 -> 21.4 km
        COST: mass ~0, but the pipe run lengthens and install's 13 mm shielded standoff
        has to be re-run against an UPPER skin that also carries the wing.
     3. LOW-EMISSIVITY COATING ON THE EXPOSED PIPE -----------------------
        eps 0.80 -> 0.15 (install's own shield emissivity): MWIR +4.85 -> +4.08 W/sr
        COST: mass ~0. But a low-eps pipe runs HOTTER, and install's
        standoff calculation is driven by exactly that emissivity.
     ALL THREE, MWIR look-up: +4.85 -> +2.32 W/sr, range 20.9 -> 18.4 km
     The MWIR POINT SOURCES are genuinely suppressible: mixing alone takes the plume and
     the tailpipe from a nine-hundred-kelvin source to something within 86 K of ambient,
     for 125 grams and 0.30% of rated power, and it halves the contrast intensity. But
     the detection RANGE only falls from 20.9 to 18.4 km, because the skin term is
     already the floor and range goes as the square root of intensity. That is the
     honest result, and it is the same one in both bands: at this size and this speed
     the aircraft's own ambient-temperature skin against a cold sky sets the infrared
     detection range, and nothing done to the engine moves it much. If the threat is an
     imager looking up, this airframe has no IR suppression option at all short of
     flying where the sky is warmer, and that is a mission decision, not a design one.
     Do the mixing anyway: it costs 125 grams, it removes the MWIR point source a seeker
     would LOCK ON to even after detection, and detection and lock-on are not the same
     event.

  REQUIREMENT R-SIG-3  Band-model radiation transfer (MODTRAN atmosphere +
     a HITRAN/CKD plume model) for the plume band emissivities and the path
     transmittances, then a calibrated radiometric ground measurement of the
     complete installed engine at cruise power. ACCEPTANCE: MWIR contrast
     intensity within 3 dB of this file's 4.9 W/sr. Two numbers here
     are pure assumption and are what the test buys: the plume band
     emissivities (0.15/0.04) and the
     60 mm of exposed pipe.

============================================================================================
  4. VISUAL AND RF — and which of the five signatures actually matters
============================================================================================
  VISUAL — projected areas from layer 1 geometry, not estimated
     plan     projected area     3.804 m^2   characteristic size 1.95 m
     side     projected area     1.484 m^2   characteristic size 1.22 m
     front    projected area     0.567 m^2   characteristic size 0.75 m
     inherent contrast 0.30 (STATED), visibility 20 km (STATED),
     threshold C_th = 0.005(1 + 1.0/alpha)^2, alpha in arcmin (ASSUMED Blackwell fit)

     aspect        threshold-limited (cued)    uncued search
     plan               11.00 km              3.85 km
     side                9.12 km              3.19 km
     front               7.26 km              2.54 km
     angular span at the 3000 m cruise altitude: 5.7 arcmin
     A cued observer told where to look sees this aircraft at 11.0 km. An observer
     SEARCHING an empty sky finds it at about 3.9 km, which at 3000 m altitude means
     very nearly overhead and not before. Both numbers rest on two assumed constants in
     a Blackwell-type fit and should be treated as a factor of two, not a percentage.
     Visual is not this aircraft's problem.

  RF — sys's transmitters, sys's mission phases, sys's powers
     mission length (sys)     26103 s = 7.25 h

     emitter            P_tx    G    freq     on-time    duty   EIRP
     C2                   2.0 W  2.0 dBi  1.35 GHz    26103 s 100.0%   35.0 dBm
     video/payload        5.0 W  6.0 dBi  5.80 GHz    25443 s  97.5%   43.0 dBm
     EW transmitter     130.0 W  6.0 dBi  3.00 GHz      900 s   3.4%   57.1 dBm

     Intercept receiver: generic wideband ESM / DF receiver, G 0 dBi, NF 6 dB, S/N 12 dB
     wideband channel 10 MHz; cued/matched channel as narrow as the signal

     emitter            wideband ESM   matched ESM    horizon-limited?
     C2                      19.8 km      140.0 km    no
     video/payload           11.5 km       14.9 km    no
     EW transmitter         113.8 km      113.8 km    no
     4/3-earth horizon at 3000 m to a 2 m ESM antenna: 232 km (sys)
     sys's own planned mission radius: 237 km

  GEOLOCATION — what the intercept is worth once it is made
     stand-off assumed for the net             100 km
     AOA, 2 deg RMS bearing, 30 km baseline:
       cross-range error     3491 m, down-range error    16455 m -> CEP    14959 m
     TDOA, 3 stations, 20 ns sync, GDOP 6.7:
       CEP     47.1 m
     for comparison, sys's OWN navigation requirement is NAV_CEP_REQ = 100 m
     That is the sentence this module exists to write. A three-station TDOA net with
     commodity time sync fixes this aircraft to 47 m at 100 km stand-off — better than
     the 100 m to which the aircraft knows its OWN position. The adversary does not need
     to detect the airframe at all. He needs to hear it talk, and it talks for 7.25
     hours at 100% duty.

  THE FIVE SIGNATURES, SIDE BY SIDE — detection range, same sortie
     rank  channel                                   range      note
        1  acoustic, unaided listener                 n/a   km   inaudible at cruise altitude
        2  visual, uncued search                        3.9 km   essentially overhead
        3  acoustic, ground microphone + FFT            5.4 km   the 108 Hz firing tone
        4  radar, X-band counter-UAS, loaded           11.3 km   stores aboard
        5  infrared, MWIR look-up                      20.9 km   tailpipe + skin vs sky
        6  infrared, LWIR look-up                      21.4 km   skin vs a 230 K sky
        7  radar, X-band counter-UAS, bays EMPTY       77.8 km   after release
        8  RF, EW transmitter, wideband ESM           113.8 km   900 s of the sortie
        9  RF, C2 link, matched ESM                   140.0 km   100% of the sortie
       10  radar, L-band acquisition, loaded          140.5 km   PO invalid at this wavelength
     The ranking is the product. Four of the five signatures put the detection threshold
     between three and twenty-five kilometres, which is the same order as the weapon
     envelopes that would be cued by them. The fifth is between one hundred and one
     hundred and forty, it is PASSIVE so it gives no warning that it has happened, it is
     available for essentially the whole sortie, and it hands the adversary a better
     position fix than the aircraft's own navigation system is required to hold. THE
     26-M's LARGEST SIGNATURE BY AN ORDER OF MAGNITUDE IS ITS OWN RADIO. Everything in
     sections 1 to 3 is worth a few hundred grams; this one is worth a concept of
     operations.
     One caveat on the ranking, stated rather than hidden: the L-band radar row is the
     least trustworthy number in this file, for the reason section 2 gives — physical
     optics has no standing at a wavelength comparable with the airframe. If that row is
     wrong by 10 dB in RCS it moves by less than a factor of two in range and the
     ranking does not change; the RF rows do not depend on it at all.

  WHAT WOULD ACTUALLY HELP — and it is not a kilogram of anything
     C2: half the C2 power                           140.0 ->   99.0 km  link margin from sys's budget pays for it
     C2: a 10 dBi steered antenna, -15 dBi off-axis  140.0 ->   19.8 km  same link, EIRP off the main lobe collapses
     C2: both                                        140.0 ->   14.0 km  
     C2 at 690 km of link range (sys) against a 237 km mission radius:
       sys is carrying 9.3 dB of unused range margin on the C2 link, and every dB of it is
       radiated straight into the intercept receiver's antenna.

     DUTY IS THE OTHER LEVER, and it is free:
       C2 duty  100%:    3600 s of intercept opportunity per hour; continuous track
       C2 duty   25%:     900 s of intercept opportunity per hour; intermittent fixes only
       C2 duty    5%:     180 s of intercept opportunity per hour; intermittent fixes only
       C2 duty    1%:      36 s of intercept opportunity per hour; intermittent fixes only
     Duty does not change the RANGE at which a burst is intercepted, and one burst is
     enough for a TDOA fix. What it changes is whether the adversary gets a TRACK or a
     scatter of fixes, and a track is what an engagement needs.
     Two facts sit badly together. sys closes the C2 link at 690 km for a mission that
     goes 237 km, i.e. it radiates 9 dB more power than the mission needs; and sys's own
     antenna real-estate check already reports that NEITHER radio's ground plane fits
     the belly it was assigned (fwd -31 mm, aft -139 mm of clearance — both negative).
     The antenna installation has to be reopened anyway. Reopening it with an
     emission-control requirement attached costs nothing that is not already being
     spent, and it is the single largest survivability improvement available to this
     aircraft.

  REQUIREMENT R-SIG-4  An EMCON concept of operations, with a link budget
     re-flown at the MINIMUM power that closes the actual mission radius, a
     duty-cycle and burst plan for the C2 link, and a directional or
     null-steered installation. ACCEPTANCE: wideband-ESM intercept range
     below 11 km, i.e. no larger
     than the X-band radar detection range, so that the RF channel stops
     being the aircraft's dominant signature. This is a systems-engineering
     task, not a hardware one, and it is not in any module of this package.

============================================================================================
  5. VULNERABILITY — single-hit vulnerable area, by component
============================================================================================
  THE THREATS, BOTH STATED
     7.62 x 39 mm ball at 500 m
       7.9 g at 600 m/s =     1422 J; plug-shear energy of a 1.5 mm CFRP skin = 1.65 J
       energy ratio      860 : 1
     natural steel fragment, proximity-fuzed warhead
       2.0 g at 1500 m/s =     2250 J; plug-shear energy of a 1.5 mm CFRP skin = 1.59 J
       energy ratio     1415 : 1
     The skin is not armour and there is no point pretending otherwise. Both threats
     carry roughly three orders of magnitude more energy than it takes to punch through
     a 1.5 mm laminate, so the ballistic-limit question does not arise. Everything
     perforates; vulnerability on this aircraft is entirely a question of WHAT IS BEHIND
     THE SKIN, which is a layout question and is therefore answerable from loft's
     arrangement.

  THE SPAR — the one component that is already survivable, and why
     sd's cap area, stiffness-driven          90.4 mm^2
     sd's cap area needed for STRENGTH        60.8 mm^2   (1.49x margin, free)
     hole through a 30 mm cap, 12.5 mm with petalling -> 42% of the cap gone
     residual ultimate                        6.14 g   (design 7.07 g)
     residual limit                           4.09 g   (design 4.72 g, autopilot manoeuvre limit 3.8 g)
     This is the good news in section 5, and it is an accident. sd sized the spar cap
     for STIFFNESS and crippling, not strength, and left 1.49 times the strength it
     needed. One small-arms hole through a cap takes the wing from 4.72 g to 4.09 g of
     limit capability — still above the 3.8 g the autopilot ever commands, and below
     only the gust case sd designed to. The aircraft flies home with a hole in the spar
     and must then avoid rough air. That is a real and rare piece of ballistic
     tolerance, obtained for nothing, and it should be recorded as such rather than
     rediscovered by the accident investigation.

  VULNERABLE AREA FROM BELOW (the ground-threat aspect)
     component                              A_pres    P(k|h)    A_v
     wing spar caps                          0.3000    0.34   0.1018 m^2
     recovery pack                           0.0624    0.92   0.0571 m^2
     fuel bladder (mission fuel)             0.0540    0.88   0.0475 m^2
     engine + ignition                       0.0360    0.83   0.0297 m^2
     flight computer + air data              0.0285    1.00   0.0285 m^2
     harness: servo bus -> ailerons          0.0202    1.00   0.0202 m^2
     harness: servo bus -> tail servos       0.0173    1.00   0.0173 m^2
     release gear                            0.1560    0.10   0.0156 m^2
     power system (battery + PMU)            0.0154    1.00   0.0154 m^2
     RF mast cluster                         0.0225    0.15   0.0034 m^2
     harness: PMU -> recovery initiators     0.0035    0.55   0.0019 m^2
     harness: alternator -> PMU              0.0032    0.35   0.0011 m^2
     harness: PMU -> servo bus               0.0010    1.00   0.0010 m^2
     harness: PMU -> ECU / ignition          0.0008    0.85   0.0007 m^2
     harness: battery -> PMU                 0.0006    0.60   0.0004 m^2
     harness: PMU -> essential bus           0.0003    1.00   0.0003 m^2
     harness: PMU -> release bays            0.0009    0.25   0.0002 m^2
     harness: PMU -> RF mast + EW            0.0014    0.10   0.0001 m^2
     TOTAL VULNERABLE AREA                   3.8041           0.3422 m^2
     P(kill | one random hit on the aircraft)                   8.99%

  VULNERABLE AREA FROM THE SIDE
     component                              A_pres    P(k|h)    A_v
     wing spar caps                          0.8323    0.34   0.2824 m^2
     recovery pack                           0.0468    0.92   0.0428 m^2
     fuel bladder (mission fuel)             0.0435    0.88   0.0383 m^2
     engine + ignition                       0.0460    0.83   0.0380 m^2
     harness: servo bus -> ailerons          0.0202    1.00   0.0202 m^2
     harness: servo bus -> tail servos       0.0173    1.00   0.0173 m^2
     flight computer + air data              0.0142    1.00   0.0142 m^2
     power system (battery + PMU)            0.0105    1.00   0.0105 m^2
     RF mast cluster                         0.0165    0.15   0.0025 m^2
     release gear                            0.0234    0.10   0.0023 m^2
     harness: PMU -> recovery initiators     0.0035    0.55   0.0019 m^2
     harness: alternator -> PMU              0.0032    0.35   0.0011 m^2
     harness: PMU -> servo bus               0.0010    1.00   0.0010 m^2
     harness: PMU -> ECU / ignition          0.0008    0.85   0.0007 m^2
     harness: battery -> PMU                 0.0006    0.60   0.0004 m^2
     harness: PMU -> essential bus           0.0003    1.00   0.0003 m^2
     harness: PMU -> release bays            0.0009    0.25   0.0002 m^2
     harness: PMU -> RF mast + EW            0.0014    0.10   0.0001 m^2
     TOTAL VULNERABLE AREA                   1.4844           0.4742 m^2
     P(kill | one random hit on the aircraft)                  31.95%

     reasons, in the same order:
       wing spar caps                       residual limit 4.09 g of a 4.72 g design
       recovery pack                        pyro initiation 15%, else no recovery
       fuel bladder (mission fuel)          fire 20% + a drained tank cannot reach home
       engine + ignition                    glide reaches 42 km of a 237 km radius
       flight computer + air data           single string, no redundancy anywhere in sys
       harness: servo bus -> ailerons       2.84 m of AWG14, single run
       harness: servo bus -> tail servos    2.42 m of AWG14, single run
       release gear                         stores hang up; mission kill

  THE HARNESS sys ROUTED IS A STRUCTURAL VULNERABILITY, NOT A DETAIL
     total harness presented area           0.0492 m^2   (8.48 m of run)
     total harness vulnerable area          0.0432 m^2   = 12.6% of the aircraft's A_v
     the two servo feeders alone            0.0375 m^2   (5.25 m, both P(k|h) = 1.00)
     the ENGINE, for comparison             0.0297 m^2
     sys sized those two feeders in AWG14 to hold a servo-stall transient inside a
     brownout budget, which is the right reason to make them fat, and routed each as ONE
     run from the PMU out to the surfaces. The result is over five metres of
     single-string, control-critical wire spread across the whole airframe, presenting
     more vulnerable area than the engine does. It is the second-largest vulnerable area
     on this aircraft and the cheapest to fix.

  WHAT ONE BURST DOES
     natural steel fragment, proximity-fuzed warhead: 1200 fragments over 1.05 sr (STATED)
     P_k = 1 - exp(-n A_v / (Omega R^2))
       miss distance   5.0 m   P_k 100.0%
       miss distance  10.0 m   P_k  98.0%
       miss distance  20.0 m   P_k  62.4%
       miss distance  30.0 m   P_k  35.2%
       miss distance  50.0 m   P_k  14.5%
     50% lethal miss distance                 23.8 m
     A warhead does not have to be close. At 24 m of miss distance this airframe is a
     coin toss, which for a proximity fuze is not a demanding requirement. Against small
     arms the picture is better: a single round has a 9.0% chance of a kill given that
     it hits at all, and the spar result above is why that number is not higher.

  REDUNDANCY AND SEPARATION — what each removes, and what it weighs
     fix                                        dA_v       mass    dA_v/kg
     dual-route the aileron and tail servo feeders  0.0373    0.304 kg   0.1229
       two physically separated runs, port and starboard
     redundant recovery initiator run          0.0015    0.014 kg   0.1089
       second squib line on a separate route
     self-sealing fuel bladder liner           0.0421    0.494 kg   0.0852
       0.247 m^2 of tank at 2.0 kg/m^2 (ASSUMED)
     second flight computer + IMU              0.0283    0.350 kg   0.0808
       dissimilar or duplicate, with arbitration
     ALL FOUR                                  0.1093    1.162 kg   0.0940
     A_v 0.3422 -> 0.2329 m^2, P(k|hit) 8.99% -> 6.12%, 50% lethal miss 23.8 -> 19.6 m
     mass cost 1.16 kg = 2.23% of MTOW and 25.3% of the fuel load
     None of these is a large change and all four together cost 1.16 kg, which at fixed
     MTOW comes straight out of fuel and off the radius. The honest statement is that
     they buy a 32% reduction in vulnerable area for 25% of the fuel, and section 6
     ranks that against the signature fixes rather than assuming it is worth it.

============================================================================================
  6. SUSCEPTIBILITY AND SURVIVABILITY — the roll-up, and what to spend on
============================================================================================
  THE MODEL, AND EVERY ASSUMPTION IN IT NAMED
     P_s = prod_i exp(-N_i * P_D * P(E|D) * P(H|E) * P(K|H)), the standard single-sortie
     formulation (Ball ch. 1) with a Poisson encounter model. N_i is the expected number
     of sites of type i whose engagement footprint the track passes through. P_D comes
     from THIS FILE's detection ranges. P(K|H) comes from section 5's vulnerable area,
     integrated over the weapon's miss-distance distribution. P(E|D) and P(H|E) are
     STATED per threat and are the two numbers here that no part of this package can
     compute.

  THE DEFENSIVE LAYDOWN — a SCENARIO, not a property of the aircraft
     threat                          R_eng   ceiling   density        P_E  P_H
     MANPADS team (IR, man-portable)   5.0 km   3500 m  1 per   2000 km^2  0.70 0.55
     radar-directed SHORAD gun        4.0 km   4000 m  1 per   5000 km^2  0.70 0.30
     short-range SAM                 15.0 km   8000 m  1 per  15000 km^2  0.80 0.70
     small arms / heavy machine gun   1.5 km   1800 m  1 per     50 km^2  0.50 0.20
     exposed track: 475 km route (sys's CORRECTED radius, 237 km out and back)
     x 60% defended + 48 km of loiter x 5
     = 526 km of exposure per sortie
     THE SORTIE LENGTH MOVED, AND SO DID THIS NUMBER. This roll-up used
     to be flown over sysm.MISSION['range_km'] = 588 km — layer 1's fuel
     basis, BEFORE `sys` charged the alternator load against the fuel. `sys`
     now publishes a corrected radius of 237 km (-19% on the route), and
     the aircraft cannot fly the longer one. On the corrected sortie:
       exposure   594 -> 526 km   (-11.4%)
       P_s        4.48% -> 6.39%   (+43% relative)
     It is a large relative move on a small absolute number and it does
     NOT change the conclusion: 94% of sorties still do not
     come back at this defence level. The loss is exponential in track
     length, so a shorter sortie helps and cannot rescue it.
     RF cueing: without EMCON the adversary REPOSITIONS onto the
     geolocated track — modelled as x2.0 on every density

  THE ROLL-UP, AS DESIGNED
     threat                          N_enc   P_D   P_E*P_H  P(K|H)   loss
     MANPADS team (IR, man-portable)   4.21   1.00    0.385   0.968   79.2%   cued by 5.4 km
     radar-directed SHORAD gun        1.11   1.00    0.210   0.172    3.9%   cued by 77.8 km
     short-range SAM                  2.06   1.00    0.560   0.988   68.1%   cued by 140.5 km
     small arms / heavy machine gun    ---                                   ---   ceiling 1800 m below the 3000 m cruise
     PER-SORTIE SURVIVAL                                              6.39%

     defence level        as designed    with EMCON only    with everything
     permissive             57.69%        75.95%           81.48%
     contested               6.39%        25.28%           35.90%
     heavily defended     1.07e-04%         0.10%            0.60%

  THE DOMINANT TERM
     dominant threat              MANPADS team (IR, man-portable)
     its loss contribution           79.2% of the 93.6% total
     P_D in that chain                1.00   (saturated: detection is certain inside the envelope)
     P(K|H) in that chain             0.97   (saturated: an engagement is a kill)
     N_enc in that chain              4.21   <- the only unsaturated factor
     Both conditional probabilities in the dominant chain are pinned at one. Inside a
     five-kilometre engagement envelope this aircraft is always detected, and once a
     fragmenting warhead is guided at it, it is always killed. Signature reduction
     cannot help a term that is already saturated, and vulnerability reduction of the
     size section 5 costed moves P(K|H) from 0.97 to about 0.94. The only factor with
     room in it is N_enc — the number of engagement footprints the track passes through
     — and N_enc is set by the route, the altitude and whether the adversary knows where
     to put his assets. That is why the two largest survivability improvements available
     to this aircraft weigh nothing at all.

  THE TWO ZERO-MASS LEVERS
     altitude (MANPADS ceiling is 3500 m; the aircraft cruises at 3000 m)
       cruise alt     as designed     with EMCON
          3000 m        6.39%         25.28%
          3400 m        7.39%         27.19%
          3600 m       31.44%         56.07%
          4500 m       32.92%         57.38%
     500 metres of cruise altitude removes the dominant threat entirely. It is not free
     — layer 1's climb fuel and the engine's altitude power both pay — but it costs no
     mass and no part, and no module of this package has ever been asked to price it,
     because until this file existed nothing in the package knew there was a ceiling
     worth clearing. That is the single most important sentence in this module.

  RANKING: PER-SORTIE SURVIVAL BOUGHT PER KILOGRAM AND PER EURO
     baseline P_s 6.39%; each fix applied ALONE
     fix                                                    dP_s     mass      EUR    dP_s/kg  dP_s/kEUR
     EMCON: minimum-power link, duty plan, steered antenna +18.89%   0.000 kg     1400    n/a       0.1349
     silencer chamber +10 dB at the firing frequency       +0.87%   0.276 kg      451   0.0315     0.0193
     dual-routed aileron and tail servo feeders            +0.14%   0.304 kg      315   0.0047     0.0045
     self-sealing fuel bladder liner                       +0.16%   0.494 kg      787   0.0033     0.0021
     redundant recovery initiator run                      +0.01%   0.014 kg      104   0.0036     0.0005
     second flight computer + IMU                          +0.10%   0.350 kg     2731   0.0030     0.0004
     four bay doors, closed after release                  +0.00%   0.561 kg     1424   0.0000     0.0000
     conductive veil in the E-glass cowl                   +0.00%   0.043 kg      177   0.0000     0.0000
     exhaust/cooling-air ejector mixer                     +0.00%   0.125 kg      478   0.0000     0.0000
     ALL NINE TOGETHER                                    +29.51%   2.169 kg     7868
     EMCON is first on both rankings and it weighs nothing, which is the result section
     4 predicted. After it the order is set by whether a fix touches the dominant chain:
     the silencer does, because the MANPADS team is cued by ear; the bay doors and the
     cowl veil touch the radar chains, which are not dominant; the vulnerability fixes
     touch P(K|H), which is saturated, and therefore buy less than their mass suggests
     they should. Note what this means for the self-sealing tank and the second flight
     computer: they are good engineering, they reduce vulnerable area by real amounts,
     and against THIS threat they are close to worthless, because the aircraft is not
     being lost to a single fragment through a bladder — it is being lost to a warhead
     that arrives.

  AGAINST WHAT THE DESIGN CURRENTLY SPENDS MASS ON
     current mass items, heaviest first:
       wing structure                      7.340 kg  14.05% of MTOW
       fuselage structure                  7.237 kg  13.86% of MTOW
       fuel (mission)                      4.600 kg   8.81% of MTOW
       recovery (chute+airbag)             3.934 kg   7.53% of MTOW
       engine + ignition                   3.463 kg   6.63% of MTOW
       tail surfaces + booms               2.897 kg   5.55% of MTOW
       release gear (4 bays)               1.800 kg   3.45% of MTOW
       power system                        1.667 kg   3.19% of MTOW
     ...
       ENTIRE SURVIVABILITY PACKAGE        2.169 kg   4.15% of MTOW
     The recovery system weighs 3.93 kg — 7.5% of MTOW, 1.8 times the entire
     survivability package costed above — and its function is to bring the airframe back
     undamaged from a flight it has already survived. At the contested level this file
     models, 94% of sorties do not reach the point where that parachute matters. There
     is no argument here for deleting the recovery system, which is a real requirement
     for a reusable aircraft; there is an argument that a programme willing to spend
     3.93 kg on recovering the airframe has never been asked whether 2.17 kg and an
     emission-control plan might be worth spending on getting it home in the first
     place. It has not, because until this module there was no survivability analysis in
     the package at all.

  REQUIREMENT R-SIG-5  A survivability assessment against the ACTUAL threat
     laydown, in a campaign or mission-level model, with P(E|D) and P(H|E)
     taken from the real weapon data rather than stated here. ACCEPTANCE: a
     per-sortie loss rate the operator will accept, and an EMCON concept that
     achieves it. Everything in sections 1-5 is an input to that assessment,
     not a substitute for it.

============================================================================================
  UPSTREAM FINDING — what this module found in modules it must not edit
============================================================================================
  1. fischer26m_prop.py, trade_report() and tip_report()
     'IF acoustic signature is the binding requirement for this aircraft,
      the reduction drive is the answer and it costs 9% of the range.'
     The conditional is now answerable and the answer is NO. prop's own dB estimate is
     right — this file computes 10 dB of propeller rotational-noise reduction against
     prop's 10 dB fifth-power estimate, which is close enough. But the propeller is not
     what detects this aircraft. The acoustic detection tone is the ENGINE FIRING
     FREQUENCY at 108 Hz, and the reduction drive does not change it, so the acoustic
     detection range is IDENTICAL with and without the belt drive (5.43 km either way).
     NO CHANGE IS REQUIRED TO prop's SELECTION. What is required is that its statement
     be corrected: the reduction drive wins on PROPELLER noise and buys no acoustic
     signature at all, and the operator decision prop deferred should not be taken on
     this basis.

  2. fischer26m_install.py, exhaust_report(), 'IR AND ACOUSTIC CONSEQUENCE
     — stated, not computed'
     'The silencer volume above is sized for adequacy, not for a dB target.'
     Correct, and this file computes what that costs. install sizes the chamber by
     MUFFLER_VOL_RATIO = 12 x swept volume, which is a BACK-PRESSURE rule of thumb, and
     then computes back pressure and pumping power from it — but never an insertion
     loss. The exact plane-wave transmission loss of that chamber at the firing
     frequency is 4.27 dB. The part is doing essentially no acoustic work at the only
     frequency that matters, and it is called a silencer throughout the package. NOT AN
     ERROR IN install — install says explicitly that it is not sizing to a dB target —
     but the consequence is quantified here for the first time: 276 g and 1383 cm^3
     would collapse the acoustic detection range by 15.3x, and no module has ever been
     asked for it.

  3. fischer26m_install.py, mount_plate() and X_FIREWALL
     install's 220 x 240 mm aluminium mount plate and its firewall at x = 0.44 m are
     flat, are normal to the flight direction, and sit behind an E-GLASS cowl that is
     transparent at both radar bands. Together they are the brightest scatterer on the
     aircraft nose-on: 16.6 dBsm at X-band, more than the whole rest of the airframe
     combined. Two fixes exist and both are cheap: 43 g of conductive veil in the cowl,
     or a firewall tilt. Neither is a structural change install cannot absorb, but BOTH
     change install's bolt group and its firewall shear-flow case, so this is a finding
     for install to price, not an edit made here.

  4. fischer26m_sys.py, datalink_report() and antenna_realestate()
     sys closes the C2 link at 690 km for a mission whose radius sys itself computes as
     237 km — 9.3 dB of EIRP the mission does not need and the intercept receiver does.
     In the same module, antenna_realestate() already reports that NEITHER radio's
     ground plane fits the belly it was assigned (fwd -31 mm, aft -139 mm). The antenna
     installation has to be reopened. It should be reopened with an emission-control
     requirement attached, because section 4 of this file finds the RF channel to be the
     aircraft's largest signature by an order of magnitude and section 6 finds EMCON to
     be the largest single survivability improvement available at any mass.

  5. fischer26m_sd.py, spar_size() — a POSITIVE finding, recorded so it
     is not accidentally optimised away
     sd sizes the spar cap by stiffness (90.4 mm^2) when strength needs only 60.8 mm^2.
     That 1.49x margin is free ballistic tolerance: a small-arms hole through a cap
     leaves 4.09 g of limit capability against a 3.8 g manoeuvre limit, so the aircraft
     flies home. If a later mass-reduction exercise trims the cap toward the strength
     number, that tolerance goes with it, and nothing in the package currently records
     that it exists.

  6. fischer26m_cav.py, cavity_drag_empty() and fischer26m_pd.py, CRUISE_ALT
     cav computes 1.71 N of open-cavity drag with the bays empty and charges it to the
     return leg. No module proposes doors, because no module has a reason to: the drag
     alone does not quite justify the mass. With this file's 35 dB of RCS on the same
     part, it does. Separately, layer 1 fixes CRUISE_ALT at 3000 m on range and
     propulsion grounds alone; section 6 finds that 500 m higher clears the dominant
     threat's ceiling and multiplies per-sortie survival by 4.9. That is a requirement
     on layer 1 that no module of this package has ever stated, and it is the largest
     single number in this file.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * the broadband radiation-efficiency constant K_TE = 1e-5
      ASSUMED. It sets the propeller's broadband level and the airframe level with it.
      It does not change any conclusion in section 1, because the detection tone is the
      exhaust fundamental and the broadband sits well below it, but it is the weakest
      number in the section and R-SIG-1 measures it.
  * the acoustic exhaust source is evaluated at RATED engine speed and rated mass flow, against a CRUISE flight condition
      CONSERVATIVE, and quantified rather than left implicit: `install` sizes the
      exhaust at rated power, so both the firing frequency and the volume flow are
      full-power figures. Section 1 re-runs the detection range with the source scaled
      to the engine speed `prop` actually converged at in cruise and prints what that
      costs. Removing the conservatism needs a part-power two-stroke model — trapping
      efficiency, scavenge ratio and EGT at cruise load — which no module in this
      package has, and R-SIG-1's flyover at cruise power measures it directly.
  * the exposed track is `sys`'s CORRECTED design radius, out and back
      CHOSEN, and both routes are printed. `sys` publishes two: layer 1's fuel basis and
      the shorter radius left once the alternator load is charged against the fuel. The
      aircraft can only fly the second, so section 6 integrates the exposure over it;
      the first is shown beside it because the difference moves per-sortie survival by a
      large relative fraction of a small absolute number.
  * the exhaust blowdown pulse duty, 60 crank degrees of 360
      ASSUMED. install states 160 degrees of port-open duration; the ACOUSTIC pulse is
      the blowdown, which is shorter, and this number sets how many harmonics carry
      energy. Halving it adds roughly 3 dB to the higher harmonics and does not move the
      fundamental, which is what detects.
  * the stated background, 30 dB re 20 uPa in the 1/3-octave band
      STATED, not derived: a quiet rural site in light wind at night. Every acoustic
      detection range scales as 10^(-dL/20) in this number, so a noisy site at 45 dB
      halves them. It is a property of the place, not the aircraft.
  * the aural and sensor detection criteria (0 dB in a critical band, +6 dB in a 1 Hz bin)
      STATED criteria. The 9.6 dB of processing gain between them is computed from the
      two bandwidths and is not itself assumed.
  * the ground reflection coefficient 0.70
      ASSUMED, real-valued. The correct treatment is a Delany-Bazley ground impedance
      with a spherical-wave reflection coefficient. The error is bounded by +-6 dB at
      the interference extremes and averages out over the approach geometry.
  * CFRP in-plane conductivity 1e4 S/m
      ASSUMED. Published values for quasi-isotropic carbon/epoxy span 1e3 to 5e4 S/m. At
      the bottom of that band the reflection loss is still under 0.3 dB, so the
      conclusion — a composite airframe is not a low-RCS airframe — does not depend on
      it.
  * the edge-diffraction coefficient K_EDGE = 0.10
      ASSUMED, and it is a stand-in for everything physical optics cannot do: edge
      diffraction, creeping waves, travelling waves. It fills the non-specular sectors
      so they are not literal zeros. Every median RCS in section 2 is a LOWER BOUND
      because of it.
  * the ideal-trihedral model of the empty bay corners
      An UPPER bound. A real recess with ejector feet, rib flanges and cabling in it
      will not achieve a perfect corner. The 35 dB loaded-to-empty difference is the
      robust part of that result; its absolute level is not.
  * both threat radars, and the ESM receiver
      STATED generic sets, not any real equipment. Every parameter is a named constant.
      The detection ranges scale as the fourth root of everything in the radar equation
      and as the square root in the ESM case, so the RANKING between the channels is far
      more robust than any single range.
  * the plume band emissivities, 0.15 MWIR and 0.04 LWIR
      ASSUMED, and the crudest numbers in section 3. A band model (HITRAN/CKD) is the
      only honest source. R-SIG-3 buys them.
  * 60 mm of exposed tailpipe
      ASSUMED. install does not say how much of its 350 mm pipe is visible from outside
      the fuselage, and the answer is a layout decision nobody has taken. It moves the
      MWIR point-source term linearly.
  * the band extinction coefficients, 0.20/km MWIR and 0.30/km LWIR
      STATED stand-ins for a MODTRAN run at the actual atmosphere and path.
  * the solar absorptivity 0.35 and the 230 K sky
      STATED. Neither matters much: forced convection at cruise pins the skin within 1.5
      K of ambient regardless of the first, and the second is a property of the
      atmosphere, not the aircraft.
  * the Blackwell-type visual threshold fit, C_th = 0.005 (1 + 1/alpha)^2
      ASSUMED constants in an assumed functional form. Treat the visual ranges as a
      factor of two. The uncued search factor 0.35 is also ASSUMED and is doing more
      work than the threshold model is.
  * the EW transmitter's frequency, 3.0 GHz, and its antenna gain, 6 dBi
      ASSUMED. sys gives the EW transmitter's power and duty but neither its band nor
      its antenna. The intercept range scales as 1/f and as the square root of the gain,
      so a 10 GHz emitter would be intercepted at a third of the range quoted — still an
      order above every other channel.
  * the ESM bearing accuracy, time-sync accuracy, baseline and station count
      STATED. The TDOA CEP scales linearly in all of them. It would take two orders of
      magnitude of degradation to stop the fix being better than the aircraft's own
      navigation requirement.
  * P(fire | fuel hit) = 0.20 and P(pyro initiation | recovery-pack hit) = 0.15
      ASSUMED. Both are the kind of number that comes from live-fire testing and from
      nothing else.
  * P(E|D) and P(H|E) for every threat
      STATED per threat in the THREATS table. These are the two factors in the
      survivability chain that NO module of this package can compute, and they are what
      R-SIG-5 replaces with real weapon data.
  * the defensive laydown: densities, engagement radii, ceilings, the 60% defended fraction and the x5 target density
      A STATED SCENARIO. It is not a property of the aircraft and changing it changes
      every absolute number in section 6. What does not change with it is the ordering:
      EMCON first, altitude second, everything with mass after.
  * the x2 reposition factor for an un-EMCON'd aircraft
      STATED. It is the mechanism by which an RF signature actually costs survival — the
      adversary moves assets onto a geolocated track — and it is the one place in
      section 6 where the RF result of section 4 enters the arithmetic. A factor of 1.0
      would make EMCON worth only its P_D effect, which is still first on the per-euro
      ranking.
  * the recurring cost and added shop hours of each fix
      ASSUMED per-aircraft figures. Labour is charged at mfg's OWN SHOP_RATE and
      converted at a stated EUR/USD. The per-euro ranking is invariant to the conversion
      rate and only mildly sensitive to the hours.
  * incoherent summation of radar scatterers
      A MODELLING CHOICE, not an assumption about the aircraft: it produces the mean
      over random relative phase. A single measurement of one airframe at one aspect
      will lobe about it by roughly +-20 dB.

============================================================================================
  SELFCHECK — 63 of 63 internal consistency checks pass
============================================================================================
  [ok  ] J_0(0) = 1
  [ok  ] J_n(0) = 0 for n >= 1
  [ok  ] Bessel recurrence J_{n-1} + J_{n+1} = 2n/x J_n
  [ok  ] Planck band fraction over the whole spectrum = 1   0.99993
  [ok  ] Planck band fractions are in [0,1] and MWIR peaks near Wien
  [ok  ] ISO 9613-1 absorption is positive and rises with frequency
  [ok  ] free-field spreading is exactly 6 dB per doubling   6.0206 dB
  [ok  ] Gutin rotational noise nulls on the propeller axis
  [ok  ] zero thrust and zero torque radiate nothing
  [ok  ] broadband power vanishes at zero rotation and zero airspeed
  [ok  ] airframe noise vanishes at zero airspeed
  [ok  ] the exhaust chamber TL is never negative
  [ok  ] silencing the exhaust can only shorten the detection range
  [ok  ] the exhaust source at rated rpm is the default source
  [ok  ] a slower engine gives a lower firing tone and no more detection range
  [ok  ] airspeed does not move the tone-limited detection range   5.428 vs 5.428 km
  [ok  ] the sensor always outranges the unaided ear
  [ok  ] the low-frequency TL collapse matches the exact chamber formula   4.265 vs 4.304 dB
  [ok  ] flat plate at normal incidence = 4 pi A^2 / lambda^2
  [ok  ] a plate returns nothing from behind
  [ok  ] a dihedral beats the equivalent plate at its bisector
  [ok  ] a dihedral returns nothing beyond 45 deg from its bisector
  [ok  ] the incoherent total is the sum of its groups
  [ok  ] dropping a group can only reduce the total
  [ok  ] empty bays are never quieter than loaded ones
  [ok  ] radar range scales as the fourth root of RCS
  [ok  ] zero RCS gives zero radar range
  [ok  ] a superellipse with n > 2 is flat at its widest point, so the flat strip shrinks with wavelength
  [ok  ] in-band radiance rises with temperature
  [ok  ] a body at its background temperature has zero contrast
  [ok  ] LWIR look-down contrast is NEGATIVE (the aircraft is colder than terrain)   -23.09 W/sr
  [ok  ] IR detection range grows with contrast intensity
  [ok  ] zero contrast gives zero IR range
  [ok  ] mixing the exhaust cannot raise the MWIR signature
  [ok  ] the mixed temperature lies between the two streams
  [ok  ] mixing costs back pressure, never saves it
  [ok  ] visual range falls with contrast
  [ok  ] visual range rises with projected area
  [ok  ] ESM range scales as the square root of transmit power
  [ok  ] a narrower receiver bandwidth always sees further
  [ok  ] emitter on-times never exceed the mission length
  [ok  ] TDOA beats AOA at this geometry
  [ok  ] every P(kill|hit) lies in [0,1]
  [ok  ] vulnerable area never exceeds presented area
  [ok  ] A_v is the sum of its components
  [ok  ] both threats perforate the skin by orders of magnitude
  [ok  ] the residual spar limit load is below the design limit and above zero
  [ok  ] every redundancy fix reduces A_v and costs mass
  [ok  ] applying fixes lowers A_v
  [ok  ] the fragment lethal radius grows with vulnerable area
  [ok  ] P_k falls monotonically with miss distance
  [ok  ] per-sortie survival is a probability
  [ok  ] the roll-up is flown over sys's CORRECTED radius, not layer 1's route
  [ok  ] a longer sortie can only lower survival   4.4791% over 588 km vs 6.3902% over 475 km
  [ok  ] more defences means less survival
  [ok  ] zero defence density gives certain survival
  [ok  ] every fix together can only help
  [ok  ] each fix alone is non-negative in survival
  [ok  ] climbing above the dominant threat's ceiling helps
  [ok  ] small arms cannot reach the cruise altitude
  [ok  ] the loss contributions and P_s are consistent
  [ok  ] layer 1 MTOW is unchanged by importing this module
  [ok  ] prop's adopted propeller is still the direct-drive one

============================================================================================
WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT
============================================================================================

  - CLOSED: the package had NO survivability analysis of any kind. It now has detection
    ranges in five channels, a vulnerable-area breakdown and a per-sortie survival
    estimate, all computed from the other modules' own numbers.

  - CLOSED: prop's open item, 'an acoustic requirement against which to judge the tip
    speed'. The requirement is R-SIG-1 and the tip speed is not what sets the detection
    range — the 108 Hz firing tone is.

  - CLOSED: the reduction-drive question prop deferred. It buys 0 m of acoustic
    detection range for 0.55 kg and 8% of the range. Do not do it.

  - FOUND: the acoustic detection range is set by a silencer with 4.3 dB of insertion
    loss at the frequency that matters. 276 g fixes it.

  - FOUND: the aircraft's RCS rises by 35 dB when the stores leave. It is quietest on
    the way in and loudest on the way out.

  - FOUND: the largest signature is the RF one, by an order of magnitude, and the
    geolocation it permits (47 m CEP) is better than the aircraft's own navigation
    requirement (100 m).

  - FOUND: the harness sys routed presents more vulnerable area than the engine.

  - FOUND: sd's stiffness-driven spar is ballistically tolerant for free, and nothing in
    the package records it.

  - OPEN, and now quantified: the RCS is physical optics and is not valid at L-band
    (R-SIG-2). A method-of-moments solve is a week of compute.

  - OPEN, and now quantified: the plume band emissivities and the atmospheric
    transmittances are stated, not modelled (R-SIG-3).

  - OPEN: an EMCON concept of operations (R-SIG-4). It is the largest single
    survivability improvement available to this aircraft, it weighs nothing, and it
    belongs to no module of this package.

  - OPEN: P(E|D) and P(H|E) against the real threat set (R-SIG-5). No module here can
    compute them and this file does not pretend to.

  - OPEN: a cruise-altitude requirement driven by threat rather than by range. 500 m of
    climb multiplies per-sortie survival by 4.9 and layer 1 has never been asked for it.

  - NOT TOUCHED: layers 1 and 2 and every layer-3 module, whose findings are listed as
    UPSTREAM FINDINGS rather than edits.
```

</details>

*Related:* [26-M Systems](/chapters/fischer26m-systems.html) · [26-M Propulsion Installation](/chapters/fischer26m-installation.html) · [26-M Propeller and Performance](/chapters/fischer26m-propulsion.html) · [26-M Store Carriage and Separation](/chapters/fischer26m-carriage.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Systems](/chapters/fischer26m-systems.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
