# FISCHER 26E-LE: WHAT THIS PACKAGE DOES NOT DO, AND WHAT IT HANDS THE INTEGRATOR

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The 26E-LE package integrates the RF payload as a physical subsystem (design decision
D7, `26ELE-SPEC.md` §3). This sheet says where the line is, what sits on the far side
of it, and exactly which interface numbers each module hands across it so the
integrator can design the payload's function without re-opening the airframe.

## 1. The integrator owns

| Subject | What the package does instead |
|---|---|
| Antenna gain, pattern, polarisation, VSWR of the masts and the DOM | cites F.7A's stated figures by ledger key; carries the masts as mass, drag, slew inertia and a cable run |
| EIRP, link, jamming or DF range of the payload; J/S; DF baseline accuracy | cites F.7A / F.7LE figures where a page states them; derives nothing |
| Pointing, tracking, hop or scheduling logic; any automated select-and-act function | not written, not specified; `pay` specifies only the hardware interlocks the airframe imposes on radiation |
| Employment: EMCON doctrine, mission planning, target sets, rules of engagement | `pd.EMCON` is a POWER table (masts transmitting, duty, servo power) cited from F.7A; it is used only to size energy and heat |
| SDR firmware, waveform, modem, crypto | cited as a mass, a power and a heat source |
| RF emission signatures, ESM/ARM detectability of the payload when radiating | `sig` models passive signatures only (RCS, IR, acoustic, visual); the RF emission section is explicitly absent |
| The payload's own acceptance (pattern range, OTA, EMC emission test of the payload as an emitter) | `mfg`'s ATP tests the AIRFRAME's side of every interface below, with a number on each line |

Layers 1–2 name a module `ew` in prose. It is not built. Where they ascribe
mass/power/heat/mounting to `ew`, `fischer26ele_pay.py` is that module; everything
else they ascribe to `ew` is in the table above.

## 2. The interface numbers the package hands across

Every row is computed by the named module and exported as the named symbol (or
printed in the named table) so the integrator can read it from the file, not from
this sheet.

### 2.1 Mass and balance (`pay`, `mass`)
* Payload mass allocation per item (SDR core, PA, converters, enclosure, tray,
  closure panel, coax/CAN/feed harness, per-mast LRU, gimbal pod, DOM): `pay.PAYLOAD_ITEMS`
  with station (x, y, z) in the pod datum, and the growth each item can take before the
  aft balance gate, the forward limit, the launcher ceiling and the on-station time
  go: `mass.GROWTH_PAYLOAD`.
* Mast-gimbal LRU mass band per side and its CG limits on the pylon: `pay.M_GIMBAL_LRU`,
  `pay.GIMBAL_CG_BOX`.

### 2.2 Electrical (`pay`, `sys`, `install`)
* Bus voltages and the current/power available on each at the SDR tray and at each
  pylon connector, per EMCON mode, with the converter efficiency and the fuse rating:
  `pay.POWER_BY_MODE`, `sys.NOSE_BUS`, `install.NOSE_BUS_GAUGE`.
* Voltage drop and ripple limits at the connector; the pack's voltage band over the
  sortie (`pd26e.PACK`, `install`); inrush limit at mode change: `pay.INRUSH_LIMIT_A`.
* Connector type and pin-out class per interface (power, CAN, coax count), with the
  mating-cycle rating: `pay.CONNECTORS`.

### 2.3 Thermal (`pay`, `install`, `env`)
* Heat the payload may dissipate per mode in the SDR tray and in each gimbal pod, and
  the sink temperature the airframe provides at the +50 °C ground case and in flight:
  `pay.HEAT_BY_MODE`, `install.T_SINK_TRAY_C`, `env.T_POD_HOT_C`.
* The cold corner: the lowest temperature the payload will see at the station and on
  the ground, and the heater power the airframe budgets for the cluster:
  `env.T_CLUSTER_MIN_C`, `pd.P_CLUSTER_HEATERS_W`.
* The PA's duty-limited dwell at EMCON-3 before the tray sink saturates:
  `install.SURGE_DWELL_S`.

### 2.4 Mechanical (`pay`, `lam`, `loft`, `sd`, `flutter`, `rec`)
* Pylon interface: bolt pattern, allowable loads and moments at the pad, the fuse
  release band (R-SD-LE-3): `sd.PYLON_BOLTS`, `sd.FUSE_LO`, `sd.FUSE_HI`, `lam.PYLON_FUSE`.
* Slew torque and rate the airframe tolerates as a disturbance, and the slew inertia
  it was checked at: `sd.T_SLEW`, `sd.I_SLEW`, `dyn.SLEW_DISTURBANCE`, `fcs.SLEW_MARGIN`.
* DOM mount: bolt pattern, doubler, allowable moment: `sd.DOM_BOLTS`, `lam.DOM_DOUBLER`.
* SDR tray envelope (L × W × H), its station, its retention loads (crash, launch,
  landing): `loft.TRAY_BOX`, `sd.P_TRAY_FWD`, `sd.P_TRAY_LAUNCH`, `sd.P_FWD_TRAY_LAND_ULT`.
* Mast stow geometry before deployment and the ground-strike roll angle
  (R-SD-LE-11): `sd.ROLL_STRIKE_POD_LE`, `rec.STOW_RULE`.
* Vibration and shock environment at the pylon and the tray (launch peak g, landing
  g, first wing mode band): `sd.N_RAIL_PEAK`, `sd.PACK_G_LAND`, `flutter.F1_BAND`.

### 2.5 Cabling (`pay`, `sys`)
* Coax runs per mast (length, loss budget as a CABLE property at the stated
  frequency band, bend radius), CAN and power runs, their mass and routing stations:
  `pay.CABLE_RUNS`, `sys.HARNESS_DELTA_ROWS`.

### 2.6 Coexistence with the aircraft's own GNSS and command link (`pay`, `sys`)
* The aircraft's own C2/telemetry link: band, radiated power (`radiated_power_dbm`), antenna
  gain (`ant_gain_dbi`), antenna station, and the budget at 50 km (`sys.C2_LINK`). The C2 link
  is a platform item, not the RF payload (D7 ruling, owner-delegated, 2026-10-06).
* The isolation the airframe requires between any payload emitter and the GNSS
  antenna and the C2 receiver, as a number in dB at the stated separation, and the
  filter/notch the airframe fits on its own receivers: `pay.ISOLATION_REQ_DB`,
  `pay.RX_PROTECTION`. The payload must not exceed the stated out-of-band level at the
  GNSS port.
* EMCON-0 as a HARDWARE line: when it is asserted no PA has supply (`pay.INTERLOCKS`).

### 2.7 Hardware safety interlocks (`pay`, `sys`, `ops`)
* TX inhibit on the ground / on the launcher (weight-on-shoe and a ground-crew
  key), PA over-temperature cut, pack under-voltage cut, EMCON-0 hard line,
  deployment-stow line to the gimbals: each with its sensor, its threshold and its
  action: `pay.INTERLOCKS`; the ground-handling RF-off distances the crew observes
  are `ops`'s, from the CITED EIRP only.

### 2.8 Acceptance (`mfg`)
* The ATP lines that test the airframe's side of each interface above, each with a
  number: mass and CG of the delivered tray and pylons, bus voltage and ripple at the
  connectors under the EMCON-3 load, isolation at the GNSS port with a test source,
  interlock function tests, pylon fuse pull, slew-torque reaction test, tray thermal
  soak at +50 °C: `mfg.ATP_LINES` (the `PAY-` rows).

## 2b. What `stab` hands over, and what it does not compute

`stab` covers the airframe side of the gimbal mounting base only: pylon stiffness and first mode, the stiffened-laminate variant, and turbulence-driven rates and accelerations at the pylon pad (light, moderate, severe). No pointing, beam, reach or tracking figure is computed (D7). The gimbal loop, its notch and the pointing budget are the integrator's.

**The hand-over file** is `out/26ele_base_motion_spec.csv` (same table as `stab.BASE_MOTION_SPEC` and the page's section 5). Columns:
* `channel`, `quantity`: p, q, r rates (deg/s), their accelerations (rad/s2), ax, ay, az (m/s2), all at the pad.
* `severity`, `sigma_w_m_s`: light / moderate / severe at the primary sigma (below).
* `rms`: 1-sigma RMS at that sigma, the primary spec value, on the governing spectrum (`governing_spectrum`: von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit). `rms` equals `rms_von_karman`; `rms_dryden` is the parent's Dryden (MIL-F-8785C/MathWorks form, L = 1,750 ft) at its own governing point, kept for comparison, not the basis. `rms_dryden_mil_hdbk_1797` is the handbook's Dryden (L_w = 875 ft in its 2 L_w form): the same spectrum, so the same numbers.
* `of_which_wing_line`: the wing first-bending line inside `rms`, von Karman, quasi-steady strip lift (equal to `wing_line_von_karman`; `wing_line_dryden` is the same line under Dryden); it adds in quadrature.
* `governing_point`: design cruise or 1.2 Vs at the station; it differs by channel.
* `rms_low_alt_sigma`: the same channel at the parent's 0.1 x W20 sigma (0.772 / 1.543 / 2.315 m/s), the low-altitude model (about 2,000 ft AGL and below, MIL-F-8785C 3.8.1 p.60; its scale-length formulas, Figs. 10/11, cover 10 to 1,000 ft); kept for comparison.
* `band_rms_von_karman`, `band_rms_dryden`, `band_rms_dryden_mil_hdbk_1797`, `band_rms_dryden_mixed_875ft`: every input restricted to the wing-line window (wing band +/- 25 %, 4.81 to 9.48 Hz). The last is the 8785C form fed 875 ft, a mix neither document specifies.
* Scalar rows: wing band 6.414 to 7.582 Hz; pod-on-base mode floor 19.607 (pad co-laid, no skin credit), nominal 20.576, ceiling 24.418 Hz; floor with skin credit 22.422 Hz (not credited); floor with a secondary-bonded pad doubler at zero shear transfer 12.783 Hz (R-STAB-LE-7: co-laid required); gimbal-loop crossover ceiling 3.921 Hz (floor / 5). Seven `note_` rows state the sigma basis, the spectrum, the low-altitude column, the wing-line convention, the band window, the Dryden convention and the RMS/inertial caveats.

**Sigma basis (Fig. 7).** The design height, 1,000 m AGL (3,281 ft), is above the 2,000 ft floor of MIL-F-8785C's medium/high-altitude model, so the primary sigmas are the Fig. 7 exceedance values interpolated linearly between the 1,750 and 3,750 ft columns: light 2.220, moderate 3.159, severe 6.624 m/s (7.28 / 10.37 / 21.73 ft/s; P 1e-2 / 1e-3 / 1e-5), 2.88 / 2.05 / 2.86 x the parent's low-altitude set. The table values are JSBSim's transcription (`FGWinds.cpp`, POE_Table, https://github.com/JSBSim-Team/jsbsim/blob/master/src/models/atmosphere/FGWinds.cpp), CONFIRMED against the primary MIL-F-8785C Fig. 7 p.49 ('Medium/High Altitude Only'; altitude axis in thousands of feet, MSL or AGL not stated) digitized at 3,281 ft: about 7.0 / 10.0 / 22 ft/s, within reading accuracy. The severity mapping light 1e-2, moderate 1e-3, severe 1e-5 is not in MIL-F-8785C: it is MathWorks' (https://www.mathworks.com/help/aeroblks/drydenwindturbulencemodelcontinuous.html), and MIL-HDBK-1797 Fig. 262 reads similarly. Both MIL-F-8785C forms run through the closed loops of `fcs`. Von Karman, L = 2,500 ft, governs: MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 [678] both require von Karman where feasible, for consistency with the structural analyses (14 CFR 25.341(b) and FAA AC 25.341-1 agree: the loads rules use von Karman alone; the wing line sits far above the integral-scale break, where von Karman's omega^-5/3 tail is the more correct form). Dryden, L = 1,750 ft, is the parent's convention and stays as a column. Dryden convention: the handbook's Dryden (L_w = 875 ft in its 2 L_w/pi form) is the same spectrum as MIL-F-8785C/MathWorks Dryden at 1,750 ft, and the von Karman spectrum is identical in both documents. The Dryden-to-von Karman gap is real: wing-line band RMS ratio Dryden / von Karman 0.47 (a_z, every level; von Karman about 2.1x); only the 8785C form fed 875 ft, which neither document specifies, would give 0.65. At moderate the pad sees 2.95 m/s2 RMS vertical, 4.29 deg/s roll, 5.99 deg/s yaw (von Karman; Dryden 1.74, 3.55, 6.21). Per m/s of sigma at design cruise: von Karman 1.357 deg/s roll, 0.934 m/s2 vertical; Dryden 1.124 deg/s and 0.551 m/s2. The QA benchmarks (MIL-F-8785C p_g 1.9 to 2.4 deg/s; vertical 0.42 to 0.66 m/s2) were set against the Dryden figures; the governing vertical is above that vertical benchmark.

**The wing line, three ways** (6.41 to 7.58 Hz, damping 0.16, aerodynamic share included; moderate, a_z at the pad): von Karman quasi-steady 1.920 m/s2, GOVERNING (in `rms`, columns `of_which_wing_line` and `wing_line_von_karman`); Dryden quasi-steady 0.845 m/s2 (`wing_line_dryden`, not the basis); von Karman x Sears (Liepmann |S| 0.42 at k 0.76) 0.750 m/s2, the lower bracket, page only. Sears is not credited because the modal model keeps quasi-steady aerodynamic damping. R-STAB-LE-5 asks for no gimbal servo or controller resonance in that line.

**The base.** Kirchhoff plate FE (Bogner-Fox-Schmit, pure Python), validated on the square-plate centre-load coefficients (0.01160 simply supported, 0.00560 clamped, within 0.5 %); the old beam strips (which overstated stiffness 4.5x on the plate, 2.8x on the pad) are kept as cross-check columns. A lower bound: no bolt preload, no plate-to-pad contact; transverse shear as SHEAR_KD 0.95 (ASSUMED); the pad is the 129.5 mm square pad laminate only. Skin credit is quantified, not credited: the wing skin faces over and under the pad add +14.4 % to the floor (19.607 to 22.422 Hz; QA had estimated about +7 % on the 8/8 pair); the owner kept it uncredited as a quantified reserve (2026-10-06). Adoption: the lightest pair whose floor (E -10 %, pad simply supported, worst pose) is at least 1.10 x 15.16 Hz. Adopted 12 plate plies + 8 wing-pad plies, +92.7 g both pylons: floor 19.6, nominal 20.6, ceiling 24.4 Hz. 8/8 fails (13.5 Hz). The 4/4 baseline floor is 4.85 Hz, below the wing band. The pad plies are CO-LAID, one cure, block order (R-STAB-LE-7; open until the manufacturer accepts it). A secondary-bonded doubler brackets 12.78 Hz (zero shear transfer, below the 16.68 Hz adoption floor and the 15.16 Hz line) to 21.02 Hz (full transfer); ASSUMED adhesive 0.70 GPa 20.98 Hz, 0.07 GPa 20.65 Hz. A bond is a concession with coupon tests. Flutter, QA check: +35 g per pylon at 45 % semi-span moves wing bending -0.06 % and flutter speed within +/-0.07 % (F_TARGET -0.009 Hz): negligible, no re-run (the adopted add is about 46 g per pylon).

**Handover ratio.** Crossover at or below f_floor / 5 = 3.92 Hz (R-STAB-LE-4). The 5x ratio is an engineering rule with no source found (forum practice 3x; patents say "below the first mode"; Rodin et al. 2019, Sensors 19(21):4800, https://www.mdpi.com/1424-8220/19/21/4800, report active stabilisation below 5 Hz). The owner accepted it as an assumption for prototype tuning (2026-10-06). The integrator's notch design can move it.

**Not covered** (the integrator adds from other sources):
* propeller 1P, 2P, blade pass and harmonics: only the clearance of the base mode is checked, no forcing amplitude. R-STAB-LE-6 is DEFERRED by owner to prototype tuning (2026-10-06): the prototype builder fine-tunes the propeller-order clearance on the prototype. For information: no order enters the predicted band 19.6 to 24.4 Hz; 1P sits inside the 20 % guard (15.7 to 29.3 Hz) at 1,655 to 1,758 rpm (cold cruise 1,702 rpm, 28.4 Hz; cold 1.2 Vs 1,655 rpm, 27.6 Hz). Above about 20 Hz propeller content dominates the pad environment; the table is plausible for the gust band only (MIL-STD-810H Method 514.8 Annex D Category 13; Rodin 2019; Gormus 2023, IJAST)
* motor torque ripple, motor electrical frequency, ESC PWM
* broadband aerodynamic excitation of the pod and pylon wake
* catapult launch pulse and parachute / airbag landing shock (layer 2's design g)
* discrete gusts (1-cosine steps) and gust penetration lag
* steady orbit and manoeuvre rates (30 deg bank orbit about 18 deg/s), a bias under the RMS table
* the gimbal's own reaction torque on the base when it slews
* antisymmetric wing bending and wing torsion modes (only symmetric first bending is driven)
* rotary gusts q_g and r_g, and u_g (the model applies w_g, beta_g, p_g only)
* transport and ground-handling vibration
* accelerations are inertial, not specific force: an IMU on the pad reads an extra -g phi lateral and +g theta longitudinal

Every value is a 1-sigma RMS per channel and linear in sigma.

**D7 scope test.** `test_26ele.TestScopeRule.scan` (also run by `audit_crosscheck.py` S-3) scans definitions, assignment targets and calls, and also string constants used as dict keys, subscripts, keyword-argument names and getattr/setattr/hasattr/delattr names. D7 ruling (owner-delegated, 2026-10-06): the aircraft's own C2 datalink is a platform item, not the RF payload. Its keys were renamed (`sys.C2_LINK` `radiated_power_dbm`, `ant_gain_dbi`), `test_26ele.TestScopeRule.D7_KEY_ALLOWLIST` is empty, and the scan has no known hits (audit S-3: 19 modules, 0 findings).

## 3. What the integrator hands back

For `mass`, `install` and `mfg` to close their rows the integrator supplies: the
measured mass and CG of each LRU; the measured electrical power per mode (the
package flies F.7A's decomposition); the measured heat split tray/pod; the connector
and cable part numbers if different from the BOM's; the out-of-band emission level at
the stated GNSS and C2 ports. Each replaces an `ASSUMED` row named in the module's
`ASSUMPTIONS` list.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
