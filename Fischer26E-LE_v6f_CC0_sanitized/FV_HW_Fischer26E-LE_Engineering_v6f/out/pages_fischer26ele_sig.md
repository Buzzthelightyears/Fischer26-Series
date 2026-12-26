<a id="fischer26ele-sig"></a>
<!-- page: /chapters/fischer26ele-signatures.html | slug: fischer26ele-signatures -->

```yaml
id: "F.LE-SIG"
title: Fischer 26E-LE — Passive Signatures at 1,000 m AGL
cluster: FISCHER26
source: /chapters/fischer26ele-signatures.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-SIG"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7A"]
status: reference
trl: 2
```

## Fischer 26E-LE — Passive Signatures at 1,000 m AGL

*Source page:* `/chapters/fischer26ele-signatures.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-SIG

*Summary:* The passive signatures of the EW fit (radar cross-section, infrared, acoustic, visual) flown at 1000 m AGL, computed by the 26E's own physics (`fischer26e_sig.py`) on the 26E-LE's scatterers, heat sources and propeller point, with the altitude priced on energy through `pd.mission`. No RF emission model: the payload enters only as heat (design decision D7). Computed by `fischer26ele_sig.py`; this page is generated from it.

> **KEY TAKEAWAY:** Removing the turret and the Starlink plate and flying at 1,000 m moves the worst ground-aspect X-band RCS from **5.591 to 5.946 m^2** (the wing, tail and pods carry it, not the removed parts) and the X-band cUAS-class range from 12.30 to **12.49 km** (look-down X-band 0.2756 to 0.2605 m^2); the radar horizon of a 10 m mast falls from 246.2 to 143.4 km. In the infrared the overhead contrast is 2.856 W/sr (MWIR) and 115.9 W/sr (LWIR) at the design EMCON mode against 1.755 and 91.39 on the 26E, with no cryocooler or Starlink box and a belly closure panel as the new patch. The acoustic finding: overhead at 1,000 m the aircraft sits **-4.6 dB** against the quiet-night threshold (26E at 3,200 m: -13.8 dB), and the computed floor altitude is 696 m AGL. Staying low is worth **+84.4 min** of station against flying the same fit at 3,200 m. Unaided unalerted eye range is 3.42 km (26E 3.34). No mass is added; the aircraft is unchanged. TRL 2: nothing here has been measured.

### 1. Radar

PO validity is stated as the parent states it; at L band 16 of 18 scatterer groups are outside it. The Starlink flat plate (the 26E's biggest single return, 83.57 m^2 at normal incidence at X band) is removed.

| Aspect | Band | 26E mean m^2 | 26E-LE mean m^2 | 26E-LE peak m^2 |
|---|---|---:|---:|---:|
| nose | X | 0.1001 | 0.07744 | 0.07162 |
| nose | L | 0.4286 | 0.3691 | 0.5177 |
| side | X | 5.591 | 5.946 | 201.9 |
| side | L | 4.11 | 10.56 | 32.84 |
| tail | X | 0.05133 | 0.02715 | 0.01527 |
| tail | L | 0.3311 | 0.303 | 0.3032 |
| below (nadir) | X | 519.4 | 519.4 | 644.3 |
| below (nadir) | L | 78.91 | 78.83 | 82.33 |
| above (look-down) | X | 0.2756 | 0.2605 | 0.3221 |
| above (look-down) | L | 2.558 | 2.515 | 2.634 |

| Radar | Band | Worst sigma m^2 | 26E range km | 26E-LE range km |
|---|---|---:|---:|---:|
| X-band counter-UAS surveillance | X | 5.946 | 12.30 | 12.49 |
| X-band SHORAD search / fire control | X | 5.946 | 38.44 | 39.04 |
| L-band air surveillance | L | 10.56 | 170.86 | 143.38 |

### 2. Infrared

Sensor ranges at 1000 m AGL, overhead, per EMCON mode (26E column: the parent's table at its own altitude):

| Mode | Sensor | 26E-LE range km | 26E range km |
|---|---|---:|---:|
| EMCON-0 SILENT | cooled MWIR camera, narrow FOV (= the 26E's own) | 30.720 | 54.020 |
| EMCON-0 SILENT | uncooled LWIR thermal sight | 15.243 | 28.423 |
| EMCON-0 SILENT | uncooled LWIR wide-area camera | 8.929 | 15.556 |
| EMCON-2 NORMAL | cooled MWIR camera, narrow FOV (= the 26E's own) | 30.904 | 54.020 |
| EMCON-2 NORMAL | uncooled LWIR thermal sight | 15.285 | 28.423 |
| EMCON-2 NORMAL | uncooled LWIR wide-area camera | 8.944 | 15.556 |
| EMCON-3 SURGE | cooled MWIR camera, narrow FOV (= the 26E's own) | 31.363 | 54.020 |
| EMCON-3 SURGE | uncooled LWIR thermal sight | 15.367 | 28.423 |
| EMCON-3 SURGE | uncooled LWIR wide-area camera | 8.973 | 15.556 |

Share of the SDR tray's heat leaving through the belly panel (R-SIG-LE-4 replaces the bound):

| Panel share | Power W | Patch rise K | MWIR W/sr | LWIR W/sr |
|---|---:|---:|---:|---:|
| 1.00 | 18.78 | 11.645 | 0.01462 | 0.2594 |
| 0.50 | 9.39 | 5.822 | 0.006594 | 0.1254 |
| 0.00 | 0.00 | 0.000 | 0 | 0 |

### 3. Acoustic

Blade-passing frequency 62.3 Hz, tip speed 79.6 m/s, 1870 rpm, overhead level 20.2 dBA.

| Ambient | Audible range km | Overhead margin dB |
|---|---:|---:|
| quiet rural night | 0.000 | -4.62 |
| rural day, light wind | 0.000 | -16.62 |

| Sensitivity (night) | Audible range km | Margin dB | Floor altitude m AGL |
|---|---:|---:|---:|
| no pusher increment | 0.000 | -4.62 | 696 |
| pusher +20 dB | 1.104 | +3.55 | 1,600 |
| broadband eta x4 | 0.483 | +1.40 | 1,105 |
| broadband eta / 5 | 0.000 | -6.45 | 450 |

### 4. Altitude against station time

| h AGL m | Horizon km | Worst X RCS m^2 | X range km | Overhead dBA | Night margin dB | Audible night km | Eye km | 7x binoc km | Station h |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 300 | 84.4 | 48.27 | 21.09 | 34.2 | +10.6 | 0.64 | 2.99 | 17.08 | 4.428 |
| 1,000 | 143.4 | 5.946 | 12.49 | 20.2 | -4.6 | 0.00 | 3.42 | 19.79 | 3.924 |
| 2,100 | 201.9 | 5.605 | 12.31 | 10.4 | -11.9 | 0.00 | 3.62 | 23.68 | 3.187 |
| 3,200 | 246.2 | 5.558 | 12.28 | 4.5 | -14.6 | 0.00 | 3.34 | 27.03 | 2.516 |
| 5,000 | 304.5 | 5.529 | 12.27 | -0.2 | -16.8 | 0.00 | 0.00 | 31.44 | 1.550 |

### 5. What this module does not contain

RF emission, ESM or ARM detection of the payload, threat laydown against a radiating platform, antenna gain, pattern, EIRP, jamming, DF range, pointing or tracking. The payload enters only as heat.

### 6. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
| flight altitude, m AGL | 3200 | 1000 | -2200 | stand-off tier (D3) |
| worst ground RCS X, m^2 | 5.591 | 5.946 | 0.355 | plate out; lower elevation |
| worst ground RCS L, m^2 | 4.11 | 10.56 | 6.448 | PO invalid; elevation |
| nose RCS X, m^2 | 0.1001 | 0.07744 | -0.02264 | elevation, no turret |
| side RCS X, m^2 | 5.591 | 5.946 | 0.355 | elevation, no turret |
| nadir RCS X, m^2 | 519.4 | 519.4 | -0.05417 | turret sphere out |
| look-down RCS X, m^2 | 0.2756 | 0.2605 | -0.01506 | Starlink plate out |
| X-band cUAS class range, km | 12.3 | 12.49 | 0.1908 | RCS, aspect |
| radar horizon, 10 m mast, km | 246.2 | 143.4 | -102.8 | 4/3 earth, altitude |
| IR contrast overhead MWIR, W/sr | 1.755 | 2.856 | 1.101 | shorter path; patch, pods |
| IR contrast overhead LWIR, W/sr | 91.39 | 115.9 | 24.56 | shorter path; patch, pods |
| cooled MWIR sensor range, km | 54.02 | 30.9 | -23.12 | shorter slant range |
| uncooled LWIR sight range, km | 28.42 | 15.29 | -13.14 | shorter slant range |
| LWIR wide-area range, km | 15.56 | 8.944 | -6.612 | shorter slant range |
| cruise rpm | 2133 | 1870 | -262.5 | lighter loading, denser air |
| blade-passing frequency, Hz | 71.09 | 62.34 | -8.749 | rpm |
| propeller tip speed, m/s | 90.76 | 79.59 | -11.17 | rpm |
| overhead level, dBA | 5.103 | 20.21 | 15.1 | altitude, source |
| audible range, quiet night, km | 0 | 0 | 0 | see margin |
| overhead margin, night, dB | -13.79 | -4.624 | 9.167 | THE FINDING (altitude) |
| unaided unalerted eye range, km | 3.343 | 3.421 | 0.07891 | altitude |
| alerted 7x binocular range, km | 27.03 | 19.79 | -7.242 | altitude |
| span angular size, arcmin | 7.166 | 22.93 | 15.77 | altitude |
| window glint level, lx | 0.3153 | 0 | -0.3153 | no optical window |
| station time, h | 1.602 | 3.924 | 2.322 | EW fit at 1,000 m (pd) |

### 7. Requirements issued (R-SIG-LE-n)

| Id | Channel | Measurement | Acceptance |
|---|---|---|---|
| **R-SIG-LE-1** | RCS | Monostatic RCS of the built aircraft, or a method-of-moments run on `loft`'s mesh of the EW fit, at X and L band, nose/side/tail/below, both polarisations, with the masts deployed and stowed. | Mean X-band ground-aspect RCS within +/-3 dB of 5.946 m^2 (side 5.95, nose 0.077); L band replaced outright by the measurement (16 of 18 groups are outside PO there). |
| **R-SIG-LE-2** | IR | Radiometric MWIR and LWIR measurement from below at a stated slant range, at EMCON-0 and EMCON-2, sky background logged, with the belly closure panel and the two mast-gimbal pods in view. | Contrast intensity within a factor 2 of 2.856 W/sr (MWIR) and 115.95 W/sr (LWIR) overhead at EMCON-2; pod surface at or below 31 K above ambient at EMCON-2. |
| **R-SIG-LE-3** | acoustic | Flyover at 1,000 m AGL over a ground microphone array, quiet night, spectra logged at the BPF harmonics; the measured pusher increment replaces sig26e.PUSHER_DB. | Overall level at the array at or below 30.2 dBA (computed 20.2 dBA plus 10 dB for the ASSUMED pusher increment); BPF 62 Hz +/- 3%. |
| **R-SIG-LE-4** | thermal path | Tray thermal soak with the closure panel on: measure the share of the SDR tray's and the forward module's heat that leaves through the belly panel, and the panel's outer-skin temperature in ram air at the cruise speed. | Panel outer skin at or below 11.6 K above the surrounding belly skin at EMCON-2 (18.8 W through it); `install` reports the duct share that replaces TRAY_PANEL_SHARE. |
| **R-SIG-LE-5** | visual/glint | Gloss of every outer surface a low sun can reach (pod shells, dome, mast tips, closure panel), reflectance at 550 nm; no glass or germanium window on the EW fit. | Specular reflectance at or below 0.005 (the 26E's R-SIG-4 coating figure) on every surface; the window glint is removed (0.315 lx on the 26E). |

### Listing

```

================================================================================================
1. RADAR CROSS-SECTION — the 26E's facet model without the turret and the Starlink plate
================================================================================================
  Facets: the parent's 20 scatterer groups less 2 removed (turret (PEC sphere, Mie); Starlink
  Mini array (flat plate)) = 18. The closed turret well is a flush panel faired into the pod OML
  and adds no facet; the wing, tail, pod, booms, 6 masts, the 2 mast-gimbal pods and the dome
  are the 26E's, unchanged. Reflectivity, aspect-jitter window and reference radar are the
  parent's (sig26e.REFL_CFRP, sig26e.JITTER_*, 10 km ground range, 10 m mast). The ground radar
  sees the aircraft at 5.7 deg elevation from 1,000 m AGL (the 26E at 3,200 m: 17.7 deg).
  Columns: the 26E (parent, live); the EW loft at the 26E's aspects (removal only); the EW loft
  at its own aspects (the design).

  aspect            band   26E m^2   rm only    LE m^2   dBsm  vs 26E  largest contributor
  nose                X    0.1001   0.06716   0.07744  -11.1   -1.11  pod nose cap  0.047
  nose                L    0.4286    0.3766    0.3691   -4.3   -0.65  mast antennas 0.269 [PO!]
  side                X     5.591     5.558     5.946    7.7   +0.27  pod barrel (c 4.4
  side                L      4.11     4.058     10.56   10.2   +4.10  fin stbd oute 3.46 [PO!]
  tail                X   0.05133   0.01841   0.02715  -15.7   -2.77  mast antennas 0.0129
  tail                L    0.3311    0.2791     0.303   -5.2   -0.38  mast antennas 0.269 [PO!]
  below (nadir)       X     519.4     519.4     519.4   27.2   -0.00  horizontal ta 396
  below (nadir)       L     78.91     78.83     78.83   19.0   -0.00  horizontal ta 56 [PO!]
  above (look-down)   X    0.2756    0.2605    0.2605   -5.8   -0.24  wing stbd upp 0.0679
  above (look-down)   L     2.558     2.515     2.515    4.0   -0.07  wing port upp 0.846 [PO!]

  what the removal took out of the 26E's mean, aspect by aspect (the parent's own parts, live),
  m^2:
  aspect               band                    turret       Starlink Mini array
  nose                    X                   0.03292                         0
  nose                    L                     0.052                         0
  side                    X                   0.03292                         0
  side                    L                     0.052                         0
  tail                    X                   0.03292                         0
  tail                    L                     0.052                         0
  below (nadir)           X                   0.05417                         0
  below (nadir)           L                   0.08557                         0
  above (look-down)       X                  0.003173                   0.01189
  above (look-down)       L                  0.005012                    0.0371
  The Starlink array at normal incidence from directly above is 83.6 m^2 (+19.2 dBsm) at X band
  (4 pi A^2 / lambda^2, the parent's figure): the 26E's largest single specular, and it is
  visible only from above. Removed, the look-down mean falls from 0.2756 to 0.2605 m^2 (-0.24
  dB) at the parent's look-down elevation; the ground aspects never saw it. The turret sphere is
  the part of the nadir, side, nose and tail means that the removal changes.
  Largest mean ground-aspect RCS: X 5.591 -> 5.946 m^2 (+0.27 dB), of which the removal alone is
  -0.03 dB; L 4.110 -> 10.558 m^2 (+4.10 dB), the removal alone -0.06 dB. At X the larger part
  is the viewing elevation; at L, where PO is not valid, the viewing elevation. The aspect the
  radar sees moves the number more than the hardware does.

  PO validity: k x (half the governing dimension) >= pi, i.e. the dimension >= lambda/2
  scatterer                                 ka X    ka L   X     L
  wing stbd lower surface                   9.79    1.27   ok    NO
  wing stbd upper surface                   9.79    1.27   ok    NO
  wing port lower surface                   9.79    1.27   ok    NO
  wing port upper surface                   9.79    1.27   ok    NO
  horizontal tail lower                     3.81    0.49   ok    NO
  horizontal tail upper                     3.81    0.49   ok    NO
  fin stbd outer face                       4.45    0.58   ok    NO
  fin stbd inner face                       4.45    0.58   ok    NO
  fin port inner face                       4.45    0.58   ok    NO
  fin port outer face                       4.45    0.58   ok    NO
  pod barrel (cylinder)                    27.81    3.62   ok    ok
  pod nose cap (hemisphere)                27.81    3.62   ok    ok
  tail boom stbd                            5.24    0.68   ok    NO
  tail boom port                            5.24    0.68   ok    NO
  dorsal dome (hemisphere)                 12.58    1.63   ok    NO
  mast antennas (6, vertical)               1.26    0.16   NO    NO
  mast-gimbal pods (2, spheres)             7.34    0.95   ok    NO
  motor can (cylinder)                     11.11    1.44   ok    NO
  PO IS NOT VALID AT L-BAND for this aircraft: 16 of 18 scatterer groups are below half a
  wavelength in their governing dimension at 23 cm (and 1 at X). The turret, which the parent
  carried by the exact Mie series, is gone, so the L column is now entirely facet PO plus the
  wire-length bound on the masts: an order-of-magnitude figure. A method-of-moments run or a
  range measurement is the only honest L-band number (R-SIG-LE-1).

  detection range, the parent's fourth-root scaling from each CLASS reference radar, on the
  largest mean ground-aspect RCS, capped at the 143 km 4/3-earth horizon from the 10 m mast (the
  26E's cap was 246 km):
  radar class                            band sigma m^2  uncapped   LE km  26E km  note
  X-band counter-UAS surveillance           X     5.946      12.5    12.5    12.3  
  X-band SHORAD search / fire control       X     5.946      39.0    39.0    38.4  
  L-band air surveillance                   L     10.56     216.3   143.4   170.9  H-CAPPED
  Radial speed is at most 17.9 m/s TAS at cruise and 23.3 m/s at V_Cmax (sd.V_CMAX at the
  station density): the speed band of birds. Radars that reject slow targets as clutter or birds
  may not DECLARE the aircraft at the ranges above; that is a classification question and no
  credit is taken for it.

================================================================================================
2. INFRARED — no cryocooler, no Starlink box: the skin against the sky, and the new warm parts
================================================================================================
  Air at 1,500 m ISA is 5.2 C (the 26E's, at 3,700 m: -9.1 C). Belly skin balance at the cruise
  17.90 m/s TAS (h 30.6 W/m^2K on the wing chord, radiation to the 0.95-emissive ground at 11.8
  C): +5.62 C, +0.37 K above the air. Top skin against a sky 30 K below the air (the parent's
  ASSUMED depression): +2.03 C. Ram rise at 17.9 m/s is 0.16 K: aerodynamic heating does not
  exist on this aircraft.
  Propulsion at this cruise (fischer26e_prop.trim_point on the EW-fit drag 37.61 N): 1,870 rpm,
  shaft 837 W, bus 21.7 A; the motor can's loss 47.3 W and the ESC package loss 17.7 W come from
  the parent's thermal networks called at that point.

  heat dissipated by the EW fit per EMCON mode, W: layer 1's power table, split into heat and
  radiated RF by the amplifier efficiency 0.35 derived from pd.EMCON (F.7A); the RF that leaves
  is not heat and is counted nowhere.
  item                                                   EMCON-0   EMCON-2   EMCON-3
  SDR core + C2 link chain (pd.P_CORE_W), in the tray      12.00     12.00     12.00
  cluster converters, (1/0.90-1) x cluster draw, tray       0.00      5.59     17.33
  forward pack module cell loss, behind the panel           1.09      1.20      1.45
    => through the closure panel (x panel share)           13.09     18.78     30.78
  main pack cell + bus loss, under the pod                  6.21      6.84      8.27
  each mast-gimbal pod: receive suite                      15.00     15.00     15.00
  each mast-gimbal pod: servos                              0.00      8.00      8.00
  each mast-gimbal pod: transmit-chain heat                 0.00     11.14     39.00
    => each pod, total                                     15.00     34.14     62.00
  dome mast transmit-chain heat (EMCON-3 only)              0.00      0.00     13.00
  motor can loss at cruise                                 47.29     47.29     47.29
  ESC package loss at cruise                               17.67     17.67     17.67
  hotel at the pack, pd.hotel_w                            74.21    124.50    230.21
  The base avionics (the Jetson, flight controller, BMS and the rest of the kept hotel lines:
  32.2 W) warm the pod interior; layer 1 and the parent's IR section place no station for them,
  so they are not a separate patch here (ASSUMED; `install` and `loft` place them).

  source (EMCON-2 NORMAL)                        T C  dT K  eps  A below  A side  basis
  airframe skin (belly / flanks)                 5.6   0.4 0.90   5.9815  2.1383  convective + r
  motor can (outrunner, external)               20.2  14.9 0.80   0.0087  0.0087  install.motor_
  ESC heatsink through the duct outlet          13.9   8.6 0.90   0.0013  0.0013  install.heatsi
  belly closure panel (SDR tray + fwd module)   17.3  11.6 0.90   0.0539  0.0270  18.8 W through
  pod skin over the main pack                    6.2   0.6 0.90   0.0572  0.0286  6.8 W cell + b
  mast-gimbal pods (2, bare spheres)            36.2  31.0 0.90   0.0077  0.0077  34.1 W per pod
  A below / A side in m^2. dT is above the local air, or above the belly skin for the two
  overlay patches (closure panel, main-pack skin).

  contrast intensity dJ, W/sr, against the sky behind it, sensor directly below, 1,000 m AGL (MW
  = MWIR, LW = LWIR; E0, E2, E3 = EMCON-0, 2, 3):
  source                                 E0 MW     E0 LW     E2 MW     E2 LW     E3 MW     E3 LW
  airframe skin (belly / flanks)         2.822     115.2     2.822     115.2     2.822     115.2
  motor can (outrunner, external)     0.006956    0.2161  0.006956    0.2161  0.006956    0.2161
  ESC heatsink through the duct out  0.0008816   0.03051 0.0008816   0.03051 0.0008816   0.03051
  belly closure panel (SDR tray + f   0.009568    0.1771   0.01462    0.2594   0.02731    0.4434
  pod skin over the main pack        0.0006075   0.01229 0.0006701   0.01355 0.0008121   0.01639
  mast-gimbal pods (2, bare spheres   0.006073    0.1907   0.01128    0.2563   0.02507    0.3724
  TOTAL, EW fit                          2.846     115.8     2.856     115.9     2.883     116.3
  TOTAL, the 26E at its own 3,200 m      1.755     91.39   (parent, live)
  TOTAL, the 26E flown down to 1,000 m     2.864     116.6   (parent, at this height)
  The skin is 98.8% of the MWIR and 99.3% of the LWIR contrast at EMCON-2: the signature is
  still the airframe AREA. Of the warm parts the largest in MWIR is the belly closure panel (SDR
  tray + fwd module) (0.0146 W/sr, 0.51% of the total). The belly patch rises 11.6 K above the
  belly skin on 18.8 W (h 29.9 W/m^2K); a patch's contrast intensity is set by its heat flow
  over h, not by its area, so the 262 mm aperture and the larger faired panel give the same dJ.
  The pods rise 31.0 K above the air on 34.1 W each at EMCON-2 and 13.6 K at EMCON-0:
  receive-only is not thermally silent.
  Against the 26E: its turret shell rose 6.42 K on 30 W; that and the Starlink fairing are gone.
  The EW fit's overhead contrast is 1.63x the 26E's own in MWIR and 1.27x in LWIR at EMCON-2;
  the 26E flown to the same altitude shows 1.63x / 1.28x, so the payload swap itself moves the
  contrast by -0.27% (MWIR) and -0.58% (LWIR); the shorter path is the rest.

  ground sensor detection range, km (SNR 6; the parent's CLASS sensors, ASSUMED): 26E at its
  3,200 m, the 26E flown to 1,000 m, the EW fit per EMCON mode.
  sensor                                   band    26E 26E low EMCON-0 EMCON-2 EMCON-3
  cooled MWIR camera, narrow FOV (= the 2  MWIR   54.0    30.7    30.7    30.9    31.4
  uncooled LWIR thermal sight              LWIR   28.4    15.3    15.2    15.3    15.4
  uncooled LWIR wide-area camera           LWIR   15.6     8.9     8.9     8.9     9.0

  the belly patch against the share of the tray's heat that leaves through the panel (EMCON-2;
  the rest goes to the core's duct, which is not a belly patch):
    share       W    dT K    dJ MWIR    dJ LWIR
     1.00   18.78   11.64    0.01462     0.2594
     0.50    9.39    5.82   0.006594     0.1254
     0.00    0.00    0.00          0          0
  Sunlit top surface and glint in the infrared are the parent's; the EW fit changes none of them
  (the top skin is the same laminate, and the Starlink fairing that sat on it is gone).

================================================================================================
3. ACOUSTIC — what 1,000 m AGL costs against 3,200 m: propeller tones, broadband, ground
================================================================================================
  Propeller (fischer26e_prop, the frozen pair, trim_point on the EW-fit drag): 2 blades, D 0.813
  m, 1,870 rpm at the cruise point (the 26E: 2,133), rotational tip 79.6 m/s (M 0.238; the 26E
  90.8, as the parent defines it), BPF 62.3 Hz (the 26E 71.1). Thrust 37.6 N (= EW-fit drag),
  shaft 837 W, torque 4.27 N m (the 26E 40.5 N, 1018 W, 4.56 N m). Pusher increment +10 dB,
  broadband eta 5e-06, RH 50%, ground +3 dB: all the parent's ASSUMED values, unchanged.

  listener directly below at 1,000 m AGL (slant 998 m), quiet rural night:
  component         f Hz    L dB  thresh  masked     dBA   heard?
  tone m=1          62.3    31.1    33.5    37.5     4.7   no
  tone m=2         124.7    10.3    19.2    29.6    -5.9   no
  tone m=3         187.0   -11.8    13.9    21.6   -23.3   no
  tone m=4         249.4   -34.4    11.0    21.7   -43.1   no
  tone m=5         311.7   -57.2     9.2    21.8   -64.0   no
  tone m=6         374.0   -80.3     8.0    14.9   -85.5   no
  broadband oct      125    20.2    19.2    33.0     4.1   no
  broadband oct      250    19.7    11.0    28.0    11.1   no
  broadband oct      500    18.9     6.3    24.0    15.7   no
  broadband oct     1000    16.4     3.4    21.0    16.4   no
  broadband oct     2000     6.7    -0.3    17.0     8.0   no
  overall 20.2 dBA at the listener (the 26E at 3,200 m: 5.1 dBA)

  audible lateral ground range (0 = not audible even overhead) and margin (best component over
  its limit; negative = inaudible):
  aircraft, altitude AGL                    quiet rural night            rural day, light wind
  26E at 3,200 m (parent)          0.00 km, margin  -13.8 dB       0.00 km, margin  -25.8 dB
  26E-LE at 1,000 m                0.00 km, margin   -4.6 dB       0.00 km, margin  -16.6 dB

  sensitivity at the design altitude, quiet rural night (audible range, overhead margin, and the
  floor altitude below which the aircraft becomes audible overhead):
  case                        audible km  margin dB  floor m AGL
  as published (parent values)        0.00       -4.6          696
  no pusher increment               0.00       -4.6          696
  pusher +20 dB                     1.10       +3.5        1,600
  broadband eta x4                  0.48       +1.4        1,105
  broadband eta / 5                 0.00       -6.5          450
  THE FINDING. Between 3,200 m and 1,000 m the spreading alone costs 10.1 dB on every tone (20
  log of the slant ratio); the lower, denser station also moves the propeller point (1,870 rpm
  against 2,133), which the tone model weights through the Bessel argument. The best component's
  margin over its limit overhead on a quiet night goes from -13.8 dB to -4.6 dB: the lower
  station spends 9.2 dB of the inaudibility margin and leaves 4.6 dB of it. Overhead level 5.1
  -> 20.2 dBA. Rural day, light wind: margin -16.6 dB. The verdict rests on two ASSUMED numbers,
  the pusher increment and the broadband efficiency (rows above): a flyover answers it
  (R-SIG-LE-3).
  quiet rural night: the floor is 696 m AGL (1,196 m MSL; residual margin -0.00 dB, propeller
  point re-solved there). The design altitude, 1,000 m, is 304 m above it, i.e. inaudible
  overhead. pd.mission prices the floor at 4.14 h on station against 3.92 h at 1,000 m (+13 min)
  and 2.52 h at 3,200 m.
  rural day, light wind: inaudible overhead at every height searched, down to 300 m AGL (margin
  -1.4 dB there).
  floor altitude under the sensitivity cases, quiet night: no pusher increment 696 m; pusher +20
  dB 1,600 m; broadband eta x4 1,105 m; broadband eta / 5 450 m.

================================================================================================
4. VISUAL — angular size and contrast at 1,000 m, and the end of the window glint
================================================================================================
  From directly below at 1,000 m the 6.67 m span subtends 22.9 arcmin (the 26E at 3,200 m: 7.2)
  and the plan area 5.98 m^2 an equal-area disc of 9.5 arcmin (3.0 at the 26E's altitude)
  against the 6 arcmin Ricco angle: above it, so the eye resolves the aircraft as an extended
  object and contrast alone sets detection. Inherent contrast -0.60, Koschmieder transmission,
  threshold, field factors and visibilities are the parent's (ASSUMED there). The airframe is
  the 26E's, so at the same altitude the visual range is the 26E's.

  detection ground range km (0 = not seen even overhead), inherent contrast -0.60:
                            clear    clear    clear    clear     haze     haze     haze     haze
                            alert    alert    unale    unale    alert    alert    unale    unale
                               1x       7x       1x       7x       1x       7x       1x       7x
  26E at 3,200 m              6.7     27.0      3.3     17.6      4.5     13.1      1.8      9.1
  26E-LE at 1,000 m           5.6     19.8      3.4     13.3      3.7      8.3      2.4      5.8
  countershaded belly (C0 -0.15), clear, naked eye, 26E-LE at 1,000 m: alerted 3.1 km; unalerted
  1.5 km

  Window glint: the 26E's germanium MWIR window threw a flash of magnitude -12.7 (0.315 lx at
  the 26E's slant range, the parent's figure, CITED sig26e.GLINT_SLANT_DESIGN) and its R-SIG-4
  asked for a coated or shuttered window. The EW fit has no turret and no optical window at all:
  the glint channel is removed, not reduced, and R-SIG-4 is retired. The surfaces that remain
  specular candidates are the carbon pod shells and the dome; R-SIG-LE-5 limits their gloss.

================================================================================================
5. WHAT ALTITUDE COSTS — signature against station time, the 26E-LE flown at five heights
================================================================================================
  Station time is layer 1's: pd.mission(h_agl=...) on the EW-fit polar, the 12S22P pack's 5,170
  Wh usable, 10% reserve, hotel 124.5 W (EMCON-2 NORMAL), climbing from the 500 m field. At the
  26E's own height the same call is pd.MISSION_26E_ALT. Every signature column is this module's
  section 1, 3 or 4 re-run at that height (the propeller point re-solved at each).

    AGL m  climb Wh  climb min   V m/s    P W  station h   vs design
      300       163        2.8   17.29   1024       4.43     +30 min
    1,000       542        9.3   17.90   1057       3.92      +0 min
    2,100      1132       19.0   18.91   1114       3.19     -44 min
    3,200      1716       28.2   20.02   1175       2.52     -84 min
    5,000      2661       42.5   22.05   1288       1.55    -142 min

    AGL m  X cUAS  horizon   X m^2    dBA  margin  aud night  eye km  7x km
      300    21.1       84  48.267   34.2   +10.6       0.64     3.0   17.1
    1,000    12.5      143   5.946   20.2    -4.6       0.00     3.4   19.8
    2,100    12.3      202   5.605   10.4   -11.9       0.00     3.6   23.7
    3,200    12.3      246   5.558    4.5   -14.6       0.00     3.3   27.0
    5,000    12.3      304   5.529   -0.2   -16.8       0.00     0.0   31.4
  km columns: X cUAS = the parent's X-band counter-UAS class range, horizon = 4/3-earth cap from
  the 10 m mast, X m^2 = largest mean ground-aspect RCS at that elevation, dBA = overhead level,
  margin = best acoustic component over its limit overhead (dB, quiet night), aud night =
  audible ground range, eye = unaided unalerted, 7x = alerted with binoculars.
  Read across, 1,000 m against 3,200 m: staying low BUYS +84 min of station (38 min per km of
  height; pd.mission at both ends, 3.92 h against 2.52 h) and COSTS: overhead level 4.5 -> 20.2
  dBA (+15.7 dB), inaudibility margin -14.6 -> -4.6 dB, unaided unalerted eye 3.3 -> 3.4 km,
  alerted 7x 27.0 -> 19.8 km; the X-band counter-UAS class range moves 12.3 -> 12.5 km (the
  viewing aspect), and the 143 km horizon caps only the long-range class. The ear and the
  infrared detection range pay for the altitude; the radar range barely notices it, and the
  eye's naked range does not change much because the contrast path through the haze shortens as
  fast as the angle grows.
  The altitude is the operator's decision (D3); this section prices it, it does not choose it.
  The altitude that restores or keeps acoustic inaudibility is priced in section 3 by the same
  pd.mission call.

================================================================================================
6. WHAT THIS MODULE DOES NOT CONTAIN
================================================================================================
  RF emission, the ESM/ARM detectability of the payload when it radiates, and any threat laydown
  against a radiating platform are NOT in this module and are not computed anywhere in this
  package (D7). The sections above are the passive channels only, at the new altitude. The
  detection ranges are physics scales for stated generic sensor classes, given so each signature
  has a unit; they are not an assessment of any real system. The payload enters section 2 as
  heat (the electrical power layer 1 books per EMCON mode) and nothing else.
  absent by design: an RF-emission section; ESM/ARM detection of the payload; threat laydown.
  present by call:  sig26e's passive channels (radar, IR, acoustic, visual), at 1,000 m AGL.

================================================================================================
7. PARENT-API FINDINGS and UPSTREAM FINDINGS
================================================================================================
  PARENT-API FINDING 1 — fischer26e_sig.py, rcs_total / rcs_mean / rcs_table: they iterate the
  module-level SCATTERERS list and have no parameter for it. The EW loft is the same list less
  two entries. Done: rcs_total_le / rcs_mean_le / rcs_table_le take the scatterer list as an
  argument and use the parent's look(), JITTER_* and per-scatterer functions; with the parent's
  full list they reproduce sig26e.RCS to machine precision (selfcheck).
  PARENT-API FINDING 2 — fischer26e_sig.py, ir_sources: it binds the 26E's layer 1 (pd.MTOW,
  pd.cruise_point on the 26E polar, pd.HOTEL_ITEMS for the cryocooler and the Starlink, the
  turret and Starlink dimensions) and the parent's installed prop/inst cruise constants
  (RPM_CRUISE, I_CRUISE_A, P_ESC_CRUISE_W). None is a parameter. Done: ir_sources_le builds the
  source list for this aircraft from the parent's lower-level helpers (skin_balance, h_plate,
  h_sphere, install.motor_point, install.heatsink_point, prop.trim_point), in the parent's
  structure so sig26e.contrast_intensity and ir_detect_ground_range consume it unchanged; the
  helpers reproduce the parent's skin, motor and ESC temperatures at the 26E's inputs
  (selfcheck).
  PARENT-API FINDING 3 — fischer26e_sig.py, acoustic_at / audible_ground_range: they bind
  BPF_HZ, THRUST_CRUISE_N, TORQUE_CRUISE_NM, OMEGA_CRUISE, P_SHAFT_CRUISE_W and the
  cruise-altitude RHO_CR and T_CR_K (the source medium's density and speed of sound). Done:
  acoustic_at_le / audible_ground_range_le take the propeller state as an argument; with the
  26E's own state they reproduce sig26e.acoustic_at and sig26e.ACOUSTIC (selfcheck).
  PARENT-API FINDING 4 — fischer26e_install.py, pack_heat: it binds R_PACK_CELLS, the 12S18P
  cell resistance (13.33 mohm), while the aircraft carries 12S22P (10.91 mohm,
  pd.PACK['R_pack']). Done: pack_heat_le uses layer 1's resistance with the parent's busbar and
  connector; at the 21.7 A cruise bus current the cell loss differs by 1.14 W. The same binding
  sits in fischer26e_prop.trim_point (motor_state's R_PACK and drag_at's polar): trim_point is
  called with T_req and m given, so the drag is the EW fit's, and the 26E pack's sag on the
  motor point is a second-order error in rpm that `prop` quantifies.
  PARENT-API FINDING 5 — fischer26e_sig.py, visual_detect / visual_range / projected_area: they
  bind IR_DESIGN['sources'][0], the 26E's airframe skin areas. The airframe is common (wing,
  pod, booms unchanged), so they are called as they stand and need no wrapper.
  UPSTREAM FINDING — none against layers 0-2 that moves a published number. One note for `sys`
  and `install`: layer 1 books the mast-gimbal receive suite as one 'steady' hotel line (F.7A,
  ASSUMED) that this file takes as heat in the two pods (it is the largest reason a pod is warm
  at EMCON-0); a measured split of that line between the pod and the SDR tray replaces it.

================================================================================================
8. DELTA AGAINST THE 26E — 26E live from fischer26e_sig / fischer26e_pd, 26E-LE this module
================================================================================================
  quantity                          26E (frozen)    26E-LE    delta   cause
  flight altitude, m AGL                    3200      1000 -2.2e+03   stand-off tier (D3)
  worst ground RCS X, m^2                  5.591     5.946   +0.355   plate out; lower elevati
  worst ground RCS L, m^2                   4.11     10.56    +6.45   PO invalid; elevation
  nose RCS X, m^2                         0.1001   0.07744  -0.0226   elevation, no turret
  side RCS X, m^2                          5.591     5.946   +0.355   elevation, no turret
  nadir RCS X, m^2                         519.4     519.4  -0.0542   turret sphere out
  look-down RCS X, m^2                    0.2756    0.2605  -0.0151   Starlink plate out
  X-band cUAS class range, km               12.3     12.49   +0.191   RCS, aspect
  radar horizon, 10 m mast, km             246.2     143.4     -103   4/3 earth, altitude
  IR contrast overhead MWIR, W/sr          1.755     2.856     +1.1   shorter path; patch, pod
  IR contrast overhead LWIR, W/sr          91.39     115.9    +24.6   shorter path; patch, pod
  cooled MWIR sensor range, km             54.02      30.9    -23.1   shorter slant range
  uncooled LWIR sight range, km            28.42     15.29    -13.1   shorter slant range
  LWIR wide-area range, km                 15.56     8.944    -6.61   shorter slant range
  cruise rpm                                2133      1870     -262   lighter loading, denser 
  blade-passing frequency, Hz              71.09     62.34    -8.75   rpm
  propeller tip speed, m/s                 90.76     79.59    -11.2   rpm
  overhead level, dBA                      5.103     20.21    +15.1   altitude, source
  audible range, quiet night, km               0         0       +0   see margin
  overhead margin, night, dB              -13.79    -4.624    +9.17   THE FINDING (altitude)
  unaided unalerted eye range, km          3.343     3.421  +0.0789   altitude
  alerted 7x binocular range, km           27.03     19.79    -7.24   altitude
  span angular size, arcmin                7.166     22.93    +15.8   altitude
  window glint level, lx                  0.3153         0   -0.315   no optical window
  station time, h                          1.602     3.924    +2.32   EW fit at 1,000 m (pd)

================================================================================================
9. REQUIREMENTS ISSUED BY THIS MODULE (R-SIG-LE-n) — where only a measurement answers
================================================================================================
  R-SIG-LE-1 (RCS)
      Monostatic RCS of the built aircraft, or a method-of-moments run on `loft`'s mesh of the
      EW fit, at X and L band, nose/side/tail/below, both polarisations, with the masts deployed
      and stowed.
      acceptance: Mean X-band ground-aspect RCS within +/-3 dB of 5.946 m^2 (side 5.95, nose
      0.077); L band replaced outright by the measurement (16 of 18 groups are outside PO
      there).
  R-SIG-LE-2 (IR)
      Radiometric MWIR and LWIR measurement from below at a stated slant range, at EMCON-0 and
      EMCON-2, sky background logged, with the belly closure panel and the two mast-gimbal pods
      in view.
      acceptance: Contrast intensity within a factor 2 of 2.856 W/sr (MWIR) and 115.95 W/sr
      (LWIR) overhead at EMCON-2; pod surface at or below 31 K above ambient at EMCON-2.
  R-SIG-LE-3 (acoustic)
      Flyover at 1,000 m AGL over a ground microphone array, quiet night, spectra logged at the
      BPF harmonics; the measured pusher increment replaces sig26e.PUSHER_DB.
      acceptance: Overall level at the array at or below 30.2 dBA (computed 20.2 dBA plus 10 dB
      for the ASSUMED pusher increment); BPF 62 Hz +/- 3%.
  R-SIG-LE-4 (thermal path)
      Tray thermal soak with the closure panel on: measure the share of the SDR tray's and the
      forward module's heat that leaves through the belly panel, and the panel's outer-skin
      temperature in ram air at the cruise speed.
      acceptance: Panel outer skin at or below 11.6 K above the surrounding belly skin at
      EMCON-2 (18.8 W through it); `install` reports the duct share that replaces
      TRAY_PANEL_SHARE.
  R-SIG-LE-5 (visual/glint)
      Gloss of every outer surface a low sun can reach (pod shells, dome, mast tips, closure
      panel), reflectance at 550 nm; no glass or germanium window on the EW fit.
      acceptance: Specular reflectance at or below 0.005 (the 26E's R-SIG-4 coating figure) on
      every surface; the window glint is removed (0.315 lx on the 26E).
  The 26E's R-SIG-1..3 stand on the common airframe; R-SIG-4 (the turret window's coating) is
  RETIRED with the window and replaced by R-SIG-LE-5.

  selfcheck: 97 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * ETA_PA 0.35 wall-to-RF of one mast amplifier
      CITED F.7A as the figure behind pd.P_MAST_ELEC_W; used only to split the cluster's
      electrical draw into heat and radiated RF; the RF is not computed here (D7)
  * ETA_CONV 0.90 cluster power-conditioning efficiency in the SDR tray
      class figure for a 250 W isolated converter; layer 1 gives its mass, not its efficiency;
      `pay`/`install` replace
  * TRAY_PANEL_SHARE 1.0 of the tray's and the forward module's heat leaves through the closure
    panel
      the BOUND (none to the core's duct); sensitivity printed; `install` owns the split;
      R-SIG-LE-4
  * the closure panel's warm area is the 262 mm turret-well aperture
      the patch's dJ is set by heat over h, not area; `loft` draws the panel
  * the mast-gimbal receive suite (the 'steady' hotel line) is heat in the two pods, split
    equally
      layer 1 books one line; a measured split replaces it
  * base avionics (Jetson, flight controller, BMS) are not a separate warm patch
      layer 1 and the parent place no station for them; `install`/`loft`
  * the dome's transmit heat is counted at EMCON-3 only and is not a patch
      the dome transmits only in the 60 s surge
  * all of the parent's signature assumptions: REFL_CFRP, jitter window, 10 m sensor mast, 10 km
    ground range, grey IR extinction, DT_SKY, ENSQUARED, SNR threshold, sensor and radar
    CLASSES, PUSHER_DB, ETA_ACOUSTIC, ambient spectra, RH, ground gain, masking offset, inherent
    contrast, Blackwell/Ricco thresholds, field factors, visibilities
      imported from fischer26e_sig unchanged; its ASSUMPTIONS list stands; R-SIG-LE-1..5
  * the altitude trade points: the parent's low and high (sig26e.H_LOW_AGL, H_HIGH_AGL), layer
    1's station, the 26E's altitude and their midpoint
      the brief's trade, as the parent's
  * the closed turret well is flush and adds no radar facet
      R-LE-PANEL on `loft`, as layer 1 assumes for drag
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
