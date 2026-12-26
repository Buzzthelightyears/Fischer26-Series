<a id="fischer26e-sig"></a>
<!-- page: /chapters/fischer26e-signatures.html | slug: fischer26e-signatures -->

```yaml
id: "F.E-SIG"
title: Fischer 26E — Signatures
cluster: FISCHER26
source: /chapters/fischer26e-signatures.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-PROP", "F.E-INSTALL", "F.E-ISR", "F.E-SYS"]
related: ["F.M-SIG"]
influences: ["F.E-OPS", "F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — Signatures

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-signatures.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-SIG
*Summary:* The aircraft's own passive signatures — radar cross-section (physical optics on a stated facet model, exact Mie series for the turret), infrared (skin energy balance and warm components against a cold sky), acoustic (Gutin tones, broadband, ISO 9613-1 absorption), visual (Koschmieder contrast, window glint) — and what the altitude choice does to each and costs in station time. Computed by `fischer26e_sig.py`; this page is generated from it. RF emission budgets and threat/survival modelling are out of scope for this package.

> **KEY TAKEAWAY:** An electric aircraft at 3,200 m AGL is an ambient-temperature, near-silent object: the skin carries 99% of the MWIR contrast (1.84 W/sr overhead; 95.6 W/sr LWIR), there is no hot spot, and the propeller is not audible on the ground even directly below on a quiet night (7.3 dBA overhead). Its radar signature is set side-on by the pod barrel (cylinder) (5.64 m² X-band) and, from directly below, by the horizontal tail lower — and physical optics is **not valid at L-band** for 17 of 20 scatterer groups (R-SIG-1). Altitude buys silence, and little else: on the re-baselined 65.1 kg aircraft the design altitude holds 1.59 h on station against the 1.5 h requirement, 0.69 h at 5,000 m (fails it) and 3.40 h at 300 m; the highest altitude that holds 1.5 h is 3,300 m AGL (+100 m on the design altitude). Station time now comes from `pd.endurance_at(h_agl=...)` directly — v1's UPSTREAM FINDING (A-20) is **closed** — and this module's independent re-assembly agrees to 0e+00 h.

### 1. Radar cross-section

Carbon surfaces at 0.85 of metal reflectivity (ASSUMED); mean over a ±10° az × ±2° el window; X-band 10.0 GHz, L-band 1.3 GHz.

| aspect | band | mean σ m² | dBsm |
|---|---|---:|---:|
| nose | X | 0.1021 | -9.9 |
| nose | L | 0.4704 | -3.3 |
| side | X | 5.638 | +7.5 |
| side | L | 4.059 | +6.1 |
| tail | X | 0.0519 | -12.8 |
| tail | L | 0.3205 | -4.9 |
| below (nadir) | X | 546.9 | +27.4 |
| below (nadir) | L | 84.63 | +19.3 |
| above (look-down) | X | 0.2764 | -5.6 |
| above (look-down) | L | 2.794 | +4.5 |

The turret, exact PEC sphere (Mie): 0.0542 m² at X, 0.0856 m² at L. The Starlink array at normal incidence (from directly above) is 4πA²/λ² = 83.6 m² at X — the single brightest facet to a look-down sensor.

Range scale, fourth-root scaling from generic CLASS reference radars (1 m² at R_ref, ASSUMED — not any real system), on the largest ground-aspect mean RCS:

| radar class | band | R_ref km | R km |
|---|---|---:|---:|
| X-band counter-UAS surveillance | X | 8 | 12.3 |
| X-band SHORAD search / fire control | X | 25 | 38.5 |
| L-band air surveillance | L | 120 | 170.3 |

### 2. Infrared

Air at -9.1 °C at cruise; belly skin -6.72 °C, top skin -12.17 °C against a sky 30 K below the air (ASSUMED). Motor can 11.7 °C, ESC sink 1.8 °C, turret shell -2.6 °C at cruise.

| source | ΔJ MWIR W/sr | ΔJ LWIR W/sr |
|---|---:|---:|
| airframe skin (belly / flanks) | 1.8117 | 94.559 |
| motor can (outrunner, external) | 0.0044 | 0.158 |
| ESC heatsink through the duct outlet | 0.0005 | 0.024 |
| turret shell (cryocooler warm end) | 0.0182 | 0.877 |
| pod skin over the pack | 0.0010 | 0.026 |
| Starlink fairing top (dorsal) | 0.0000 | 0.000 |

| ground sensor (CLASS, ASSUMED) | band | ground range km |
|---|---|---:|
| cooled MWIR camera, narrow FOV (= the 26E's own) | MWIR | 54.3 |
| uncooled LWIR thermal sight | LWIR | 28.6 |
| uncooled LWIR wide-area camera | LWIR | 15.7 |

### 3. Acoustic

2 blades, D 0.813 m at 2,539 rpm: tip 108.0 m/s, BPF 84.6 Hz. Gutin's loading tones at this tip Mach are weak; what reaches the ground is set by the ASSUMED pusher increment (+10 dB) and broadband efficiency (5e-06). Overall 7.3 dBA directly below at 3,200 m AGL.

### 4. Visual

The 6.86 m span subtends 7.4 arcmin from directly below; unaided, unalerted detection in clear air reaches 3.4 km ground range. The germanium MWIR window's sun glint at 3,200 m is a flash of the order of the full moon (mag -12.7) — so an AR-coated EO window and a coated or shuttered MWIR window are requirements (R-SIG-4).

### 5. What altitude costs

Station time by `pd.endurance_at(500 m field, h_agl=…)`: climb from the field to the stated height, descent at `pd.DESCENT_RATE` 1.7 m/s. The last column is this module's independent `altitude_endurance()`, which must agree.

| AGL m | X-band cUAS km | audible km | eye km | 7× alerted km | station h (pd) | cross-check h (sig) |
|---:|---:|---:|---:|---:|---:|---:|
| 300 | 12.3 | 0.80 | 3.0 | 17.2 | 3.40 | 3.40 |
| 3,200 | 12.3 | 0.00 | 3.4 | 27.3 | 1.59 | 1.59 |
| 5,000 | 12.3 | 0.00 | 0.0 | 31.8 | 0.69 | 0.69 |

**UPSTREAM FINDING (v1, A-20) — CLOSED.** v1's `endurance_at()` held `pd.H_AGL_DESIGN` fixed; re-baseline 2 added `h_agl=` and this page's station times call it. On this aircraft the v1 field-shift misuse would have returned 1.49 h (true 0.69) at 5,000 m and 1.78 h (true 3.40) at 300 m.

### Re-baseline 2 convergence

| figure | sig | pd / isr | Δ | tolerance | verdict | against |
|---|---:|---:|---:|---:|---|---|
| station time, design altitude | 1.5946 | 1.5946 | +0.00e+00 | 1e-06 | converged | `pd.T_ONSTATION_AVAIL` |
| station time, 300 m AGL | 3.3993 | 3.3993 | +0.00e+00 | 1e-06 | converged | `pd.endurance_at(h_agl=)` |
| station time, 5,000 m AGL | 0.69265 | 0.69265 | +0.00e+00 | 1e-06 | converged | `pd.endurance_at(h_agl=)` |
| descent rate recovered from pd.mission_energy | 1.7315 | 1.7315 | +0.00e+00 | 1e-09 | converged | `pd.DESCENT_RATE` |
| ceiling that holds the requirement | 3300 | 3300 | +0.00e+00 | 1e-02 | converged | `pd.endurance_at bisection` |
| window clear aperture (glint) | 0.076562 | 0.076562 | +0.00e+00 | 1e-12 | converged | `isr.MWIR_N6_LENS_D` |

### 6. Requirements

| id | channel | test | acceptance |
|---|---|---|---|
| **R-SIG-1** | RCS | Monostatic RCS of the built aircraft, or a method-of-moments run on loft's mesh, at X and L band, nose/side/tail/below, both polarisations. | Mean X-band ground-aspect RCS within +/-3 dB of 5.64 m^2, or this module's facet model is re-fitted; L-band replaced outright by the measurement. |
| **R-SIG-2** | IR | Radiometric MWIR and LWIR measurement of the aircraft at cruise power from below at a stated slant range, sky background logged. | Measured contrast intensity within a factor 2 of 1.84 W/sr (MWIR) and 95.6 W/sr (LWIR) overhead at 3,200 m AGL, after correcting to this module's atmosphere. |
| **R-SIG-3** | acoustic | Flyover at the design altitude over a ground microphone array, quiet night, spectra logged at the BPF harmonics. | Overall level at the array at or below 17.3 dBA (computed 7.3 dBA plus 10 dB for the ASSUMED pusher increment); the measured pusher increment replaces PUSHER_DB. |
| **R-SIG-4** | visual/glint | Turret EO window AR-coated; MWIR window coated or shuttered when not imaging; reflectance measured at 550 nm. | EO window reflectance at or below 0.005; glint magnitude at 3,200 m slant no brighter than -7.8. |

RF emission budgets and threat/survival modelling are out of scope for this package; they belong to the operator's EMCON and mission-planning process. The detection ranges above are physics scales for stated generic sensor classes, given so each signature has a unit; they are not an assessment of any real system.

### Calculator listing

```

================================================================================================
1. RADAR CROSS-SECTION — physical optics on a stated facet model, X and L band
================================================================================================
  Facets: two wing half-panels (equal-area rectangles 0.686 x 3.428 m, dihedral 2.0 deg,
     incidence 6.0 deg), each surface singly curved chordwise; horizontal tail 0.373 x 1.679 m;
     two fins 0.436 x 0.698 m, both faces; pod barrel 265 mm x 2.75 m with a hemispherical
     nose; two booms 50 mm x 2.11 m; turret sphere 262 mm (55% exposed); Starlink array 298 x
     259 mm flat plate, dorsal; dome 120 mm; 6 masts 12 mm x 300 mm; motor can 106 x 71.5 mm
     (install). Carbon surfaces at 0.85 of metal reflectivity (ASSUMED); pack and avionics are
     inside a carbon pod and are not scatterers. Incoherent sum; mean over a +/-10 deg az x
     +/-2 deg el window (ASSUMED).
  ground radar at 10 km ground range, mast 10 m: sees the aircraft at 17.7 deg elevation from 3,200 m AGL

  aspect               band   mean m^2   dBsm   peak m^2   largest contributors (mean m^2)
  nose                    X     0.1021   -9.9     0.1404   pod nose cap (hemisphere) 0.047, turret (PEC sphere, Mie) 0.0329
  nose                    L     0.4704   -3.3      1.014   mast antennas (6, vertical) 0.226, wing stbd lower surface 0.0556  [PO INVALID]
  side                    X      5.638    7.5      202.4   pod barrel (cylinder) 4.42, tail boom stbd 0.534
  side                    L      4.059    6.1      26.82   pod barrel (cylinder) 2.66, tail boom stbd 0.4  [PO INVALID]
  tail                    X     0.0519  -12.8    0.09647   turret (PEC sphere, Mie) 0.0329, mast-gimbal pods (2, spheres) 0.00896
  tail                    L     0.3205   -4.9     0.3825   mast antennas (6, vertical) 0.226, turret (PEC sphere, Mie) 0.052  [PO INVALID]
  below (nadir)           X      546.9   27.4      672.9   horizontal tail lower 429, pod barrel (cylinder) 91.1
  below (nadir)           L      84.63   19.3      88.25   horizontal tail lower 60.8, pod barrel (cylinder) 15.9  [PO INVALID]
  above (look-down)       X     0.2764   -5.6      2.297   wing port upper surface 0.0761, wing stbd upper surface 0.0761
  above (look-down)       L      2.794    4.5      2.557   wing port upper surface 0.98, wing stbd upper surface 0.98  [PO INVALID]

  turret, exact PEC sphere (Mie): X ka 27.5 -> 0.0542 m^2 (1.00 x pi a^2, optical); L ka 3.57 -> 0.0856 m^2 (1.59 x pi a^2, RESONANCE)
  Starlink array at normal incidence (from directly above): 4 pi A^2/lambda^2 = 83.6 m^2 (+19.2 dBsm) at X — the largest single specular on the aircraft, and invisible from the ground

  PO validity: k x (half the governing dimension) >= pi, i.e. the dimension >= lambda/2
  scatterer                                 ka X    ka L   X     L
  wing stbd lower surface                  10.06    1.31   ok    NO
  wing stbd upper surface                  10.06    1.31   ok    NO
  wing port lower surface                  10.06    1.31   ok    NO
  wing port upper surface                  10.06    1.31   ok    NO
  horizontal tail lower                     3.91    0.51   ok    NO
  horizontal tail upper                     3.91    0.51   ok    NO
  fin stbd outer face                       4.57    0.59   ok    NO
  fin stbd inner face                       4.57    0.59   ok    NO
  fin port inner face                       4.57    0.59   ok    NO
  fin port outer face                       4.57    0.59   ok    NO
  pod barrel (cylinder)                    27.81    3.62   ok    ok
  pod nose cap (hemisphere)                27.81    3.62   ok    ok
  tail boom stbd                            5.24    0.68   ok    NO
  tail boom port                            5.24    0.68   ok    NO
  turret (PEC sphere, Mie)                 27.46    3.57   ok    ok
  Starlink Mini array (flat plate)          4.03    0.52   ok    NO
  dorsal dome (hemisphere)                 12.58    1.63   ok    NO
  mast antennas (6, vertical)               1.26    0.16   NO    NO
  mast-gimbal pods (2, spheres)             7.34    0.95   ok    NO
  motor can (cylinder)                     11.11    1.44   ok    NO
  PO IS NOT VALID AT L-BAND for this aircraft: 17 of 20 scatterer groups are below half a
     wavelength in their governing dimension at 23 cm (the booms, the masts, the motor, the
     wing and tail edges in thickness). The turret is replaced by the exact Mie series and the
     masts by the resonant-wire bound, which is what the L column carries; the rest of the L
     column is an order-of-magnitude figure. A method-of-moments run on the loft, or a range
     measurement, is the only honest L-band number (R-SIG-1).

  detection range, fourth-root scaling from each CLASS reference radar (1 m^2 at R_ref, ASSUMED),
  on the largest mean ground-aspect RCS, capped at the 246 km horizon:
  radar class                              band  R_ref km  sigma m^2  R_det km
  X-band counter-UAS surveillance             X       8.0      5.638      12.3
  X-band SHORAD search / fire control         X      25.0      5.638      38.5
  L-band air surveillance                     L     120.0      4.059     170.3
  Radial speed is at most 20.1 m/s TAS at cruise and 26.1 m/s at V_Cmax — the speed band of
     birds. Radars that reject slow targets as clutter or birds may not DECLARE the 26E at the
     ranges above; that is a classification question and no credit is taken for it.

================================================================================================
2. INFRARED — no exhaust: the skin against a cold sky, and the warm parts
================================================================================================
  Air at 3,700 m ISA is -9.1 C. Belly skin balance (convection at h 26.7 W/m^2K on the wing
     chord, radiation to 0.95-emissive ground at 11.8 C): -6.72 C, +2.33 K above the air. Top
     skin against a sky 30 K below the air (ASSUMED): -12.17 C. Ram rise at 20.1 m/s is 0.20 K
     — aerodynamic heating does not exist on this aircraft.

  source                                       T C   dT K   eps A below m^2 A side m^2   basis
  airframe skin (belly / flanks)              -6.7    2.3  0.90      6.2689     2.2098   convective + radiative balance
  motor can (outrunner, external)             11.7   20.7  0.80      0.0076     0.0076   install.motor_point at cruise
  ESC heatsink through the duct outlet         1.8   10.9  0.90      0.0013     0.0013   install.heatsink_point at cruise
  turret shell (cryocooler warm end)          -2.6    6.4  0.90      0.0539     0.0235   30 W over the exposed shell, Whitaker
  pod skin over the pack                      -5.2    3.8  0.90      0.0613     0.0306   15.5 W cell losses through the pod
  Starlink fairing top (dorsal)                1.0   10.1  0.90      0.0000     0.0115   30 W through its top face
  at climb power (install's design climb-top case): motor can 80.2 C in -9.1 C air, ESC sink 53.5 C — climb lasts 30 min (pd.MISSION) and is over friendly ground

  contrast intensity dJ (W/sr) against the sky behind it, sensor directly below, 3,200 m AGL:
  source                                          MWIR        LWIR
  airframe skin (belly / flanks)                 1.812       94.56
  motor can (outrunner, external)             0.004367      0.1585
  ESC heatsink through the duct outlet       0.0005388      0.0238
  turret shell (cryocooler warm end)           0.01819      0.8771
  pod skin over the pack                      0.001014     0.02568
  Starlink fairing top (dorsal)                      0           0
  TOTAL                                          1.836       95.64
  The skin is 99% of the MWIR contrast and 99% of the LWIR contrast. The aircraft is an
     ambient-temperature object against a sky whose apparent temperature, looking up through
     3,200 m of air, is far colder: the signature is the airframe AREA, not a hot spot. The
     warm parts are small: the turret shell rises 6.42 K on 30 W, the pack skin 1.47 K. The
     Starlink terminal (30 W, +13.2 K on its fairing) is dorsal and does not appear from the
     ground at all; it matters only to a look-down sensor above the aircraft.

  ground sensor detection (SNR 6, ensquared 60%, NEI from NETD x dL/dT; background ISA):
  sensor (CLASS, ASSUMED)                             band  IFOV urad  SNR ovhd  ground km
  cooled MWIR camera, narrow FOV (= the 26E's own)    MWIR         50     457.6       54.3
  uncooled LWIR thermal sight                         LWIR        120     438.2       28.6
  uncooled LWIR wide-area camera                      LWIR        480     438.2       15.7
  Sunlit top surface: the solar MWIR irradiance outside the atmosphere is 8.4 W/m^2 in 3.7-4.8
     um; a diffuse top skin of reflectance 0.10 returns 0.269 W/m^2 sr against its own emission
     of 0.221 — by day, to a look-down MWIR sensor, the 26E is a reflector before it is an
     emitter.

================================================================================================
3. ACOUSTIC — propeller tones (Gutin) and broadband, ISO 9613-1 absorption to the ground
================================================================================================
  prop (prop): 2 blades, D 0.813 m, 2,539 rpm at cruise, tip 108.0 m/s (M 0.332), BPF 84.6 Hz
  cruise loading: thrust 42.3 N (= drag), shaft 1076 W, torque 4.05 N m; Gutin effective radius 0.8 R
  pusher-in-wake increment +10 dB on tones (ASSUMED); broadband eta 5e-06 -> 5.38 mW acoustic (ASSUMED); RH 50%; ground +3 dB

  listener directly below at 3,200 m AGL (slant 3,198 m), quiet rural night:
  component         f Hz    L dB  thresh  masked     dBA   heard?
  tone m=1          84.6    25.5    26.2    37.5     3.9   no
  tone m=2         169.3     9.7    15.1    29.6    -2.9   no
  tone m=3         253.9    -7.5    10.9    21.7   -16.0   no
  tone m=4         338.5   -25.3     8.6    21.9   -31.4   no
  tone m=5         423.1   -43.6     7.2    15.0   -48.0   no
  tone m=6         507.8   -62.4     6.2    15.2   -65.5   no
  broadband oct      125     9.3    19.2    33.0    -6.9   no
  broadband oct      250     7.9    11.0    28.0    -0.8   no
  broadband oct      500     4.1     6.3    24.0     0.8   no
  broadband oct     1000    -9.4     3.4    21.0    -9.4   no
  broadband oct     2000   -55.9    -0.3    17.0   -54.7   no
  overall 7.3 dBA at the listener

  absorption, ISO 9613-1, on the 3,200 m vertical path: 85 Hz 0.8 dB, 500 Hz 6.5 dB, 1000 Hz 20.0 dB, 2000 Hz 66.5 dB, 4000 Hz 195.3 dB

  audible lateral ground range (0 = not audible even overhead; margin = best component over its limit):
    altitude AGL             quiet rural night         rural day, light wind
           300 m          0.80 km  margin +10.5 dB          0.00 km  margin  -1.5 dB
         3,200 m          0.00 km  margin -12.0 dB          0.00 km  margin -24.0 dB
         5,000 m          0.00 km  margin -16.3 dB          0.00 km  margin -28.3 dB
  sensitivity at the design altitude, quiet night: no pusher increment: 0.00 km (-19.9 dB); pusher +20 dB: 0.00 km (-2.0 dB); broadband eta x4: 0.00 km (-12.0 dB); broadband eta / 5: 0.00 km (-12.0 dB)
  Gutin's tones at a tip Mach of 0.33 are weak — the Bessel factor J_mB of a small argument
     collapses the higher harmonics — so what reaches the ground from 3,200 m is set by the
     pusher installation increment and the broadband share, both ASSUMED. A flyover measurement
     at altitude with a ground microphone array is the only honest number (R-SIG-3).

================================================================================================
4. VISUAL — angular size, contrast transmission, and the turret window as a mirror
================================================================================================
  From directly below at 3,200 m the 6.86 m span subtends 7.4 arcmin and the plan area 6.27 m^2
     an equal-area disc of 3.0 arcmin — below the 6 arcmin Ricco angle, so the eye integrates
     it as a point and contrast x area sets detection. Inherent contrast -0.60 (ASSUMED),
     Koschmieder transmission with a 1.2 km aerosol scale height, threshold 0.01 x (1 +
     (alpha_R/alpha)^2) x field factor (ASSUMED).

  detection ground range km (0 = not seen even overhead), inherent contrast -0.60:
       AGLclear alert 1xclear alert 7xclear unale 1xclear unale 7x haze alert 1x haze alert 7x haze unale 1x haze unale 7x
     300 m           5.0          17.2           3.0          11.6           3.1           6.7           2.1           4.7
   3,200 m           6.8          27.3           3.4          17.9           4.6          13.2           1.9           9.1
   5,000 m           6.8          31.8           0.0          20.4           4.3          16.7           0.0          11.4
  countershaded belly (C0 -0.15), clear, naked eye: 300 m alerted 2.8 km; 300 m unalerted 1.5 km; 3,200 m alerted 3.0 km; 3,200 m unalerted 0.0 km; 5,000 m alerted 0.0 km; 5,000 m unalerted 0.0 km

  window glint: clear aperture 77 mm (isr, N6 lens), sun 1.2e+05 lx over a 32 arcmin disc; observer in the specular cone
  window                                  R   lx @3.2km    mag   lx @9.4km    mag
  germanium MWIR window (visible)     0.450       0.315  -12.7       0.029  -10.1
  EO glass, uncoated                  0.043      0.0298  -10.2     0.00274   -7.6
  EO glass, AR-coated                 0.005      0.0035   -7.8    0.000322   -5.3
  For scale, Venus at its brightest is magnitude -4.6 and the full moon -12.7: the germanium
     window is a flash of the order of the full moon (mag -12.7) and the uncoated EO window a
     flash between Venus and the moon (mag -10.2) at 3,200 m, visible for as long as the
     specular cone (0.53 deg wide, 30 m on the ground at 3,200 m) sweeps across the observer.

  where the glint lands, sweeping the sun's azimuth (the window normal is the look direction):
    sun el  look dep  on ground  nearest to target km  from a/c ground pt km
      10          90         0%    never — to the sky
      10          60        40%                  4.53                   2.69
      10          45        43%                  3.76                   0.56
      10          30        46%                  4.38                   1.16
      10          20        49%                  6.11                   2.69
      55          90         0%    never — to the sky
      55          60         0%    never — to the sky
      55          45         0%    never — to the sky
      55          30        18%                  7.03                   1.49
      55          20        32%                  9.07                   0.28
  The window points AT the target, so the sun's reflection can land on the target only if the
     sun were in the look direction — below the aircraft, which it never is. The glint
     therefore never falls on what is being watched; it falls on the ground elsewhere, most
     often when the sun is low and the look is shallow. The design rule is an AR-coated EO
     window, a coated or shuttered MWIR window when not imaging, and a mission-planning cone
     that keeps the glint footprint off known observers (R-SIG-4).

================================================================================================
5. WHAT ALTITUDE COSTS — signature vs on-station hours, 300 / 3,200 / 5,000 m AGL
================================================================================================
  Station time is LAYER 1's: pd.endurance_at(500 m field, h_agl=...) climbs from the field to
     the stated height, cruises there and descends at pd.DESCENT_RATE 1.7 m/s; 4,700 Wh usable,
     10% reserve, hotel 183.5 W. The cross-check is this module's own altitude_endurance()
     (pd.climb_energy_dT + pd.cruise_point, descent rate recovered from pd.mission_energy as
     1.73 m/s); it must agree to 1e-06 h.

     AGL m  climb Wh  climb min  V TAS m/s     P W    pd h   sig h   delta h  vs 1.5 h
       300       190        3.0      17.32    1198    3.40    3.40  +0.0e+00     meets
     3,200      1998       30.2      20.05    1368    1.59    1.59  +0.0e+00     meets
     5,000      3098       45.6      22.08    1494    0.69    0.69  +0.0e+00     FAILS
  cross-check: max |pd - sig| = 0.0e+00 h -> AGREES
  Highest altitude that still holds 1.5 h on station: 3,300 m AGL (3,800 m MSL), +100 m on the
     design altitude (cross-check 3,300 m; resolution: layer 1 integrates the climb in whole
     100 m steps, so station time is a staircase in height and the ceiling lands on a step).
     Every metre above that is bought with station time: 30 min per km between 3,200 and 5,000
     m.

  the signature side of the same trade (from sections 1, 3, 4):
     AGL m  X-band cUAS km  horizon km  audible km   eye km  7x alert km  station h
       300            12.3          84        0.80      3.0         17.2       3.40
     3,200            12.3         246        0.00      3.4         27.3       1.59
     5,000            12.3         304        0.00      0.0         31.8       0.69
  Read across: altitude removes the acoustic signature: audible to 0.80 km at 300 m, not at all
     at 3,200 m; radar range does not move with height (it is set by the radar until the
     horizon caps it); an alerted observer with 7x binoculars sees it to 17.2 / 27.3 / 31.8 km
     at the three heights (further from higher up — the look clears the haze layer); the
     unaided, unalerted eye to 3.0 / 3.4 / 0.0 km; going from 3,200 to 5,000 m costs 54 min of
     station and breaks the 1.5 h requirement.

  UPSTREAM FINDING (v1, A-20) — fischer26e_pd.py, endurance_at(): CLOSED
  v1's endurance_at() held pd.H_AGL_DESIGN fixed, so shifting the field to reach another height
  misstated station time. Re-baseline 2 added h_agl=, and section 5 now calls it directly; this
  module's independent altitude_endurance() agrees with it to 0.0e+00 h at every height. For
  the record, the v1 field-shift call on this aircraft would return 1.49 h at 5,000 m (true
  0.69) and 1.78 h at 300 m (true 3.40) — the call not to make.

================================================================================================
RE-BASELINE 2 CONVERGENCE — sig's cross-checks against what layer 1 (and isr) now publish
================================================================================================
  figure                                                 sig    pd / isr      delta      tol  verdict
  station time, design altitude                       1.5946      1.5946  +0.00e+00    1e-06  CONVERGED  [h] pd.T_ONSTATION_AVAIL
  station time, 300 m AGL                             3.3993      3.3993  +0.00e+00    1e-06  CONVERGED  [h] pd.endurance_at(h_agl=)
  station time, 5,000 m AGL                          0.69265     0.69265  +0.00e+00    1e-06  CONVERGED  [h] pd.endurance_at(h_agl=)
  descent rate recovered from pd.mission_energy       1.7315      1.7315  +0.00e+00    1e-09  CONVERGED  [m/s] pd.DESCENT_RATE
  ceiling that holds the requirement                    3300        3300  +0.00e+00    1e-02  CONVERGED  [m] pd.endurance_at bisection
  window clear aperture (glint)                     0.076562    0.076562  +0.00e+00    1e-12  CONVERGED  [m] isr.MWIR_N6_LENS_D
  Re-run on the re-baselined aircraft (65.1 kg, 6.86 m span, pod 2.75 m x 265 mm, 262 mm N6
     turret, cruise 20.05 m/s): the largest mean ground-aspect RCS is 5.64 m^2 at X, the
     overhead contrast 1.84 W/sr MWIR / 95.6 W/sr LWIR, 7.3 dBA overhead, unaided unalerted eye
     3.4 km. Sibling sources this run: prop loaded, install loaded, isr loaded, sys loaded.

================================================================================================
6. REQUIREMENTS — where only a measurement answers — and scope
================================================================================================
  R-SIG-1 (RCS)
      Monostatic RCS of the built aircraft, or a method-of-moments run on loft's mesh, at X and
      L band, nose/side/tail/below, both polarisations.
      acceptance: Mean X-band ground-aspect RCS within +/-3 dB of 5.64 m^2, or this module's
      facet model is re-fitted; L-band replaced outright by the measurement.
  R-SIG-2 (IR)
      Radiometric MWIR and LWIR measurement of the aircraft at cruise power from below at a
      stated slant range, sky background logged.
      acceptance: Measured contrast intensity within a factor 2 of 1.84 W/sr (MWIR) and 95.6
      W/sr (LWIR) overhead at 3,200 m AGL, after correcting to this module's atmosphere.
  R-SIG-3 (acoustic)
      Flyover at the design altitude over a ground microphone array, quiet night, spectra
      logged at the BPF harmonics.
      acceptance: Overall level at the array at or below 17.3 dBA (computed 7.3 dBA plus 10 dB
      for the ASSUMED pusher increment); the measured pusher increment replaces PUSHER_DB.
  R-SIG-4 (visual/glint)
      Turret EO window AR-coated; MWIR window coated or shuttered when not imaging; reflectance
      measured at 550 nm.
      acceptance: EO window reflectance at or below 0.005; glint magnitude at 3,200 m slant no
      brighter than -7.8.

  RF emission budgets and threat/survival modelling are out of scope for this package; they
     belong to the operator's EMCON and mission-planning process. The detection ranges above
     are physics scales for stated generic sensor classes, given so each signature has a unit;
     they are not an assessment of any real system.

  selfcheck: 59 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * REFL_CFRP 0.85: carbon laminate power reflectivity vs metal, X and L
      published CFRP plate data run 0.7-0.95 with ply angle and polarisation; R-SIG-1
  * UPPER_SAG_SHARE 0.75 of SD7062 thickness above the chord
      sets the upper-surface chordwise radius in the singly-curved plate model
  * aspect window +/-10 deg az, +/-2 deg el, 0.5 deg step (JITTER_*)
      crab and turbulence wander of a mapping aircraft; the mean RCS is taken over it
  * reference ground radar at 10 km ground range, all ground sensors on a 10 m mast
      sets the nose/side elevation and the horizon; a geometry convention
  * PO validity at k x d/2 >= pi (dimension >= lambda/2)
      a convention; below it the scatterer is resonant and PO is not trusted
  * reference radar classes: 1 m^2 at 8 / 25 / 120 km
      generic CLASS placeholders to give RCS a range unit, not any real system
  * MWIR/LWIR sea-level extinction 0.15e-3 / 0.25e-3 1/m, grey
      the band is not grey: the single largest simplification in section 2
  * EPS_MOTOR 0.80, EPS_GROUND 0.95
      anodised can; terrain in band
  * DT_SKY_EFFECTIVE_K 30 K below local air at 3-5 km
      sets the upper-skin radiative balance only
  * ENSQUARED 0.6, SNR_DET_IR 6
      point-target energy on peak pixel; Pd ~0.9 threshold
  * uncooled LWIR sensor classes: 12 um pitch, f 100 mm / 25 mm, NETD 50 mK
      generic CLASS placeholders
  * PUSHER_DB +10 dB on every tone
      measured pusher increments run 5-20 dB; R-SIG-3
  * ETA_ACOUSTIC 5e-6 broadband acoustic efficiency, spread evenly over 125-2000 Hz octaves
      band 1e-6 to 2e-5 at tip Mach ~0.35
  * ambient octave spectra, quiet rural night / rural day
      stated reference environments
  * RH 50% along the acoustic path; ground gain +3 dB; masking offset -4 dB
      ISO 9613-1 input; incoherent ground reflection; the classic masked-threshold figure
  * C0_BELLY -0.60, C0_COUNTERSHADED -0.15
      inherent contrast band -0.3 to -0.9
  * C_INF 0.01, Ricco angle 6 arcmin, search factors 1.5 / 5.0
      Blackwell-class daylight threshold and field factors
  * E_SUN_LUX 1.2e5 lx at altitude; R_AR_COATED 0.005; R_GE_VISIBLE 0.45
      direct solar illuminance; AR residual; germanium in the visible; R-SIG-4
  * visibility 23 km clear / 5 km haze
      the MODTRAN rural conventions isr also uses
  * 300 m and 5,000 m AGL alternatives
      the brief's trade points

```
