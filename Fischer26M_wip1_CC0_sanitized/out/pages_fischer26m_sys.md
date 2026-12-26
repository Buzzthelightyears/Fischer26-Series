<a id="fischer26m-sys"></a>
<!-- page: /chapters/fischer26m-systems.html | slug: fischer26m-systems -->

```yaml
id: "F.M-SYS"
title: Fischer 26-M — Systems, Electrical, Datalink and FMECA
cluster: FISCHER26
source: /chapters/fischer26m-systems.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Systems, Electrical, Datalink and FMECA

*Source page:* `/chapters/fischer26m-systems.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-SYS

*Summary:* The electrical load built from the equipment up and checked per flight phase against a generator whose output is derived from the engine's operating point; battery, bus architecture, wire gauges and harness mass; two RF link budgets closed against the radio horizon; control-loop bandwidth derived from the airframe's own modes; a tabulated FMECA rolled into a fault tree. Computed by `fischer26m_sys.py`; this page is generated from it.

> **KEY TAKEAWAY:** Layer 1's original `ENG_ELEC_W = 250 W` is wrong in **both** directions. The real continuous load peaks at **278 W** in the terminal phase — 1.73× the 161 W layer 1 asserted — while the alternator, derated by the propeller law from 6,500 rpm to 5,853 rpm in cruise and 4,095 rpm in the descent, delivers **157–225 W**, not 250 W. That finding has since been **adopted upstream**: `pd.ALT_RATING_W` is now 389 W and the 463 g of alternator upgrade it costs is carried in layer 1's weight statement. The requirement is a **384 W** alternator. Making that power costs 698 W of shaft power, and charging even the cruise load to the crankshaft cuts the design radius from **294 km to 237 km**. On the links, the **C2 link is horizon-limited, not budget-limited** — it closes at 690 km but the 3,000 m radio horizon is 239 km — while the 5.80 GHz video link is budget-limited at **160 km**, 77 km short of the radius. And the loss-of-aircraft estimate, **2.7e-02 per sortie**, is driven not by any component but by a **mission-planning rule**: 76% of the flight is beyond gliding distance of a recovery area.

### 1. Control surfaces, hinge moments and the actuators nobody sized

Layer 2 commands the deflections and checks the authority they give; nothing asked what it costs to hold them. Hinge moments are computed at V_d = 36.7 m/s (layer 2's UL2.1 speed) at sea level with the surface at full throw, using the plain-flap form H = −(C_hα·α + C_hδ·δ)·q·S_f·c_f with **assumed** handbook derivatives C_hα = -0.25, C_hδ = -0.45 /rad.

| Surface | servos | S_f | c_f | max throw | H | torque/servo | class |
|---|---|---|---|---|---|---|---|
| aileron | 2 | 0.0974 m² | 0.1025 m | 20° | 1.40 N·m | 2.80 N·m | 45 kg.cm HV |
| elevator (split) | 2 | 0.1103 m² | 0.0926 m | 15° | 1.05 N·m | 1.05 N·m | 12 kg.cm HV |
| rudder | 1 | 0.1270 m² | 0.1722 m | 20° | 2.95 N·m | 5.89 N·m | 80 kg.cm HV |

**The rudder is the largest actuator on the aircraft**, and that is a consequence of layer 1's fin rather than of the rudder's job: AR_VT = 1.5 gives a fin chord of 0.492 m, so a 35%-chord rudder has a mean chord of 0.172 m — larger than the aileron's 0.102 m — and hinge moment goes as S_f·c_f. Layer 2 explicitly declines to size the rudder, so the throw is assumed here; a 24%-chord rudder drops it a class.

**Aerodynamic balance is the lever nobody has pulled.** Halving C_hδ with a sealed, horn-balanced hinge takes the sum of servo torques from 9.73 N·m to 4.87 N·m, and every actuator, its mass and its stall current with it.

**Bandwidth is derived, not assumed.** The fastest airframe mode is the roll subsidence: with C_l,p = -0.683 /rad and I_xx = 14.14 kg·m² (this module's estimate) the time constant is 54.4 ms, i.e. 2.93 Hz. At the standard 5× rule the actuator needs 14.6 Hz — at which the selected class, slewing 360 °/s under load, can move only **±3.9°**. Adequate for gust rejection and rate damping; not adequate for a commanded roll reversal, so the roll loop must be rate-limited.

Layer 2's UL2.3 special factor of 4.45 lands on the **horn and hinge structure**, not on the actuator. The hinge ultimate loads are 6.22 / 4.65 / 13.11 N·m, and every selected servo stalls below its own hinge ultimate — so a jam destroys the gear train before it breaks the horn. That is the right failure order and it is deliberate.

### 2. The electrical load — and why 250 W is wrong twice

| | launch | climb | cruise | terminal | recovery |
|---|---|---|---|---|---|
| Total continuous load (W) | 124.9 | 114.7 | 190.0 | **277.8** | 87.6 |
| Essential-bus subset (W) | 118.0 | 107.8 | 103.9 | 117.8 | 82.6 |
| Engine shaft power (W) | 2,800 | 2,368 | 1,447 | 1,300 | 627 |
| rpm (propeller law) | 6,500 | 6,500 | 5,853 | 5,647 | 4,095 |
| Alternator available (W) | 250.0 | 250.0 | 225.1 | 217.2 | 157.5 |
| **Margin (W)** | 125.1 | 135.3 | 35.1 | **-60.6** | 69.9 |

**(1) The load is bigger than layer 1 thinks.** Layer 1's `performance_report()` lists three items totalling 161 W steady and 294 W in surge — decimal literals inside a print statement, unimportable by anything downstream. Built from the equipment up, over 19 items each with a stated basis, the load runs 88–278 W. The single largest line on the essential bus is not the avionics: it is the 40 W ECU, ignition and air-assist package the heavy-fuel engine needs to run at all.

**(2) The supply is smaller than layer 1 thinks.** 250 W is a rating at rated speed. A permanent-magnet alternator's output follows shaft speed, and the propeller law (P ∝ n³) puts the engine at 90% of rated rpm in cruise and 63% in the descent. Available power is therefore 225 W and 157 W respectively.

The terminal phase is short by **61 W**. The requirement is an alternator rated **320 W** to close it with no margin, **384 W** at a 20% design margin. Duty-limiting the EW payload instead would need its transmit duty cut from 50% to 3% — not a duty limit but a prohibition.

**And the alternator is not free.** Layer 1's Breguet range charges the crankshaft for propeller power only. At 55% chain efficiency the cruise electrical load costs 345 W of shaft power on top of 1,447 W of propeller power — **+23.9%** — and the design radius falls from 294.0 km to **237.3 km (-19.3%)**. That is the largest single correction this module makes to a published layer-1 figure.

**Peak transient.** Every servo at stall (167 W) with both reefing cutters at all-fire (120 W) gives a worst case the alternator cannot carry in the descent. The battery does.

### 3. Battery, buses and harness

"Fly home on the battery" is not a requirement this aircraft can meet — the transit alone is 2.5 h. The requirement adopted is **reach a recovery area and complete the recovery sequence**, with the spacing of recovery areas set by the one distance the airframe itself fixes: the engine-out glide range.

| | Value |
|---|---|
| Best glide L/D, loaded | 13.84 at C_L 0.86, V 21.2 m/s |
| Glide range from 3,000 m | **41.5 km** (32.6 min at 1.53 m/s sink) |
| Powered transit over that distance | 25.8 min |
| Plus the recovery descent | 10.0 min |
| **Required essential-bus endurance** | **35.8 min** × 1.25 design factor |
| Energy required | 73.1 Wh, 91.3 Wh nameplate at 80% DoD |
| Pack | 7S2P, 14 cells, 171 Wh, 25.2 V, **0.907 kg** |

**Sag check.** The worst simultaneous transient draws 14.2 A (358 W) from a pack of 175 mΩ, giving 22.72 V at the terminals against an 18 V converter minimum. It passes, but at 2.09C the pack is a high-**energy** chemistry doing a high-**power** job.

**Load shedding.** 0 - all buses live: 190 W (43 min) · 1 - mission: 106 W (78 min) · 2 - stores: 104 W (79 min) · 3 - comfort: 100 W (82 min) · 4 - engine: 54 W (151 min). Note where the ladder stops paying: shedding every mission load buys only 34 minutes, because the essential bus is dominated by the engine ECU and the servos and neither can be shed while flying.

**Three feeders are sized by the transient, not by the steady load,** and one of them matters far more than its 14 g suggests: the recovery-initiator run carries 0.10 A of continuity monitoring and 10 A for 10 ms when it fires. Sized on the monitoring current it would be AWG 26 and drop 3.14 V of a 12 V bus. A reefing cutter that does not fire is the failure layer 2's entire recovery section depends on not happening — and it would have been caused by a wire gauge.

**Distributing the servos at 7.4 V is the heaviest decision here.** Servo feeders alone are 308 g of a 541 g harness; at 28 V with local conversion the whole harness is 253 g. Conductor area scales as I/ΔV and both scale with V, so harness copper goes as 1/V².

**Mass and CG — already incorporated.** Layer 1's 1.667 kg "power system" row is not an allowance any more: it is `pd.M_BATT_PMU` + `pd.M_HARNESS`, i.e. this module's own pack, PMU and **computed** loom, and `pd.M_AVIONICS` is layer 1's avionics line with the 0.15 kg wiring allowance already removed because the loom replaced it. Adding the 541 g loom again — which this section used to do — counts it twice; that is the cross-audit's **B3**.

Re-derived here the row comes to 1.668 kg against 1.667 kg carried, and **the whole -0.001 kg difference is one discrete battery step**. `n_par = ceil(E_required / string capacity)`: the requirement is 91.33 Wh nameplate against 85.68 Wh in a 7S1P string — **-6.2% margin**, so this design sits barely inside the 1P step while layer 1 carries the 2P pack.

**The recommendation is to keep layer 1's heavier pack.** A -6.2% margin is inside the error of an essential-bus load that is a build-up of component estimates rather than a measurement; and taking the 0.907 kg saving moves the CG **aft** by -0.00 points of MAC, spending aft static margin the aircraft does not have at 7.39%. A weight saving bought by asserting a load to better than 1% is not a saving.

### 4. Datalink — the horizon binds on C2, the budget binds on video

| | C2 | video / payload |
|---|---|---|
| Band, frequency | L-band, 1.35 GHz | C-band, 5.80 GHz |
| Data rate, coding | 64 kbit/s, conv r=1/2 K=7, GMSK | 4.0 Mbit/s, QPSK, LDPC r=1/2 (DVB-S2 QEF point) |
| Transmit power (RF / DC) | 2.0 W / 11.6 W | 5.0 W / 35.8 W |
| Antenna gains, air / ground | 2 / 15 dBi | 6 / 24 dBi |
| Required E_b/N_0 | 4.5 dB | 2.5 dB |
| Rain at 25 mm/h (P.838/P.530) | 0.01 dB | 2.47 dB |
| Range from the link budget | 690 km | 160 km |
| Radio horizon (3,000 m, 10 m mast, k = 1.33) | 239 km | 239 km |
| **Achievable range** | **239 km** — horizon-limited | **160 km** — budget-limited |
| Against the corrected 237 km radius | covered by 1 km | **77 km short** |
| Against layer 1's 294 km radius | 55 km short | 134 km short |

The fade margin is **built from its parts** rather than picked: 3 dB multipath / ducting + 4 dB airframe blockage in a 30 deg bank + 2 dB ground antenna pointing and tracking + 1 dB modem implementation loss = 10 dB.

**The brief's question has a clean answer, and it is different for each link.** C2 at 1.35 GHz closes its budget out to 690 km — 2.9× the horizon — so power, gain and coding buy nothing on that link; the geometry binds first. The 5.80 GHz downlink is the opposite, and closing it at the corrected radius needs 4.1 dB: a ground dish of 0.56 m instead of 0.35 m, or a rate cut to 1,551 kbit/s, or 12.9 W of RF — which alone would add 44 W to a bus that is already short.

**Where the antennas go: the loft has already decided.** The four semi-recessed bays occupy x = 0.42 to 1.26 m of a 2.30 m fuselage, the engine bay ends at 0.45 m and the recovery bay starts at 1.12 m. Free belly forward of the bays: **-31 mm**. Aft: **-139 mm**. Both negative — **there is no belly**, so the one antenna orientation that points at the ground station has nowhere to sit. That is why layer 1 carries 1.22 kg of "comms + RF mast cluster"; the mass item existed, the reason for it had never been written down, and the price is the 4 dB airframe-blockage term above.

### 5. The autopilot's duty, derived from the airframe

Inertias are computed here from layer 1's mass items because no layer publishes them: I_xx 14.14, I_yy 10.18, I_zz 23.28 kg·m². The modes below are **this module's estimates**, pending a dedicated dynamics module.

| Mode | ω (rad/s) | f (Hz) | ζ |
|---|---|---|---|
| Short period, fwd CG (SM 18.6%) | 6.76 | 1.08 | 0.516 |
| Short period, aft CG (SM 7.4%) | 4.86 | 0.77 | 0.718 |
| Dutch roll | 3.25 | 0.52 | 0.167 |
| Phugoid | 0.517 | 0.082 | 0.054 |
| **Roll subsidence — the fastest mode** | 18.39 | **2.93** | — |

All three classical modes sit inside the MIL-F-8785C Level 1 bands, used here as a yardstick rather than as an imposed requirement. From the roll mode: a closed-loop bandwidth of 14.6 Hz, and a sample rate of **263 Hz** to keep zero-order-hold lag inside 10°.

**And the structure sits inside that bandwidth.** The first wing bending mode is **11.47 Hz**, taken from flutter's FE beam model — `flutter` owns wing modal frequencies for this package, and where its tapered coupled-beam FE model disagrees with this module's uniform-beam estimate (12.74 Hz on layer 2's actual spar, EI = 29,741 N·m² over a 2.50 m semi-span carrying 1.47 kg/m, i.e. 11.1% stiff) the FE model wins. That is 14.64/11.47 = 1.28× *below* the bandwidth the roll loop needs. That is aeroservoelastic coupling, and it is stated as a requirement, not a margin: notch the rate feedback at 11.47 Hz with at least 14 dB of attenuation. The alternative — holding the roll loop below 2.29 Hz — **does not exist**, because the roll subsidence mode it has to control is itself 2.93 Hz. The notch is mandatory. Layer 2 defers flutter to a modal model; `flutter` now has one, so what remains is the actuator and sensor transfer functions and a GVT.

**GNSS-denied navigation is worth minutes, not hours.** Against an assumed 100 m release-accuracy requirement, a 1.0 °/h, 1.0 mg tactical IMU coasting free-inertially exceeds it in **130 s**. Air-data dead reckoning with 5 m/s of unmodelled wind exceeds it in 20 s. The CRPA in the load table defends against jamming and does nothing against denial or spoofing. Either a terrain- or vision-referenced aid with a **bounded** error is fitted, or there is an operating limitation to turn for a recovery area within 2 minutes of GNSS loss. Neither is written down at present.

### 6. FMECA and the fault tree

23 failure modes across propulsion, electrical, flight control, navigation, structure, release, recovery and datalink, each with cause, local and end effect, detection means, MIL-STD-882E severity, an estimated rate **with its basis**, and a mitigation. The full table is in the calculator output below.

**Engine-out at the far point, computed:** best glide L/D 13.84 from 3,000 m gives **41.5 km** of glide against a 237 km radius. With one recovery area, **76.2% of the mission is beyond gliding distance** and an engine failure in that window is a loss of aircraft. Staying always within glide needs **6 recovery areas at 42 km spacing**.

| Top event | P per sortie | Per flight hour |
|---|---|---|
| Loss of aircraft, baseline (1 recovery area) | 2.661e-02 = 1 in 38 | 3.67e-03 |
| Loss of aircraft, 6 recovery areas | 1.581e-02 = 1 in 63 | 2.18e-03 |
| Mission success, baseline | 57.7% | — |

The exact union and the rare-event sum agree to +1.05% on the loss-of-aircraft tree, which is the internal check that the cut sets are genuinely small and genuinely independent.

**Top three drivers of loss of aircraft:**

1. **engine-out beyond glide of a recovery area** — 9.88e-03, 37% of the total. Moved by mission planning first and an engine endurance programme second.
2. **parachute fails to deploy or inflate** — 5.00e-03, 19%. Moved by a drop-test programme at the recovery mass and layer 2's reefed deployment.
3. **GNSS denial ending in loss of aircraft** — 5.00e-03, 19%. Moved by a terrain- or vision-referenced navigation aid and a denied-environment flight test.

Redundant pairs use a β-factor common-cause model with β = 0.1, because a pure p² on two identical COTS channels is the classic way to publish a reliability no fleet ever demonstrates. Every conditional factor in the tree is printed in the source so a reviewer can move it and watch the answer move.

**Mission success is 58%, and it is dominated by the video downlink**, which is unavailable over the outer part of the leg for the reason computed in §4 — not by any hardware failure.

### 7. Airworthiness accounting

Against layer 2's STANAG 4703 / AEP-83 basis, with its factor names imported rather than restated. Equipment mount loads at 7.07 g ultimate: battery pack 63 N · PMU + regulators 15 N · harness (distributed) 38 N · RF mast cluster 85 N. A 0.91 kg battery is a 63 N inertial load on its tray — 94 N if the tray is a bonded composite attachment.

Against an **assumed** objective of 1e-03 catastrophic events per flight hour, the computed figure is 3.7e-03 /h baseline and 2.2e-03 /h with the recovery-area rule — 2.2× the objective. **It does not comply, and the planning rule alone does not close it.**

The compliance matrix in the calculator output carries 18 requirements: 6 analysis only, 10 open, 2 that do not comply. **None is marked complied**: no systems test of any kind has been run on this aircraft, and analysis is not compliance. Flight termination, EMC/HIRF, software assurance and environmental qualification are all **open** and none of them exists anywhere in layers 1–3.

### 8. Upstream findings

Four defects were found in layers 1 and 2. Per the package's own rules they are reported here and **not patched**.

* **U1** — `fischer26m_pd.py`, `performance_report()` electrical block: a three-item load list and a surge figure typed as literals inside a print statement, unimportable and wrong in both halves. Corrected requirement: **384 W** alternator, not 250 W.
* **U2** — `fischer26m_pd.py`, `performance_report()` range block: the Breguet range charges the crankshaft for propeller power only. Corrected design radius **237 km**, not 294 km.
* **U3** — `fischer26m_sd.py` line 707: `depth = 0.18` in `separation()`. Layer 1 *defines* the recess depth as STORE_BURY × STORE_H = **0.102 m**, and layer 1's own docstring names 0.18 m as the discredited value that definition replaced. The store leaves the cavity 43% sooner than layer 2 models; the tumble finding survives, its timing does not.
* **U4** — `fischer26m_sd.py` line 336: `MIN_PLY = 0.25e-3` "typical prepreg" silently overwrites the wet-layup value set at line 161, in a file whose material section rules prepreg out. The published cap of 3.01 mm is 10 plies as printed and 10 as intended.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_sys.py` and re-runnable, pure standard library. Methods are classical and cited: Friis with ITU-R P.676 and P.838/P.530, 4/3-earth horizon, DATCOM/Roskam hinge moments, MIL-W-5088 bundled ampacity, MIL-STD-882E severity, classical mode approximations. Equipment is represented by published **class** figures, not selected parts; failure rates are order-of-magnitude estimates each naming its own basis and **must not be quoted as demonstrated reliability**. No systems test, no EMC analysis, no software assurance and no flight-termination system exists. No 26-M has been built or flown.

<details>
<summary>Full calculator output</summary>

```
========================================================================================
1. CONTROL SURFACES, HINGE MOMENTS AND ACTUATORS
========================================================================================
  Layer 2 commands these deflections and checks the authority they give.
  Nothing has ever asked what it costs to hold them. Hinge moments are
  sized at Vd = 36.7 m/s (layer 2, UL2.1) at sea level, full throw.
  Ch_alpha -0.25 /rad, Ch_delta -0.45 /rad — ASSUMED handbook middles,
  plain unsealed flap, no aerodynamic balance (Roskam VI / DATCOM 6.1.6).

  surface     n  S_f m^2   c_f m   dmax   H N.m  T/servo  class selected stall A
  aileron     2   0.0974  0.1025    20d    1.40     2.80  45 kg.cm HV        5.5
  elevator    2   0.1103  0.0926    15d    1.05     1.05  12 kg.cm HV        1.8
  rudder      1   0.1270  0.1722    20d    2.95     5.89  80 kg.cm HV        8.0
  throttle    1        -       -      -       -        -  12 kg.cm HV        1.8

  THE RUDDER IS THE BIGGEST ACTUATOR ON THE AIRCRAFT, and that is a
  consequence of layer 1's fin, not of the rudder's job. AR_VT = 1.5 makes
  the fin chord 0.492 m, so a 35%-chord rudder has a 0.172 m mean chord —
  larger than the aileron's 0.102 m — and hinge moment goes as S_f * c_f.
  Layer 2 explicitly does not size the rudder (no crosswind landing, no
  engine-out yaw), so the 20 deg throw here is ASSUMED. If spin recovery does not
  need it, a 24%-chord rudder needs 2.89 N.m -> the 45 kg.cm HV class,
  2.5 A less stall current and 75 g less actuator.

  AERODYNAMIC BALANCE IS THE LEVER NOBODY HAS PULLED
    Ch_delta x 1.0  (unbalanced (assumed here) ) sum of servo torques   9.73 N.m
    Ch_delta x 0.5  (sealed + 20% horn balance ) sum of servo torques   4.87 N.m
    Halving Ch_delta halves every actuator, its mass and its stall current.
    That is a hinge-line detail with a direct effect on the power system.

  ACTUATOR BANDWIDTH — derived from the airframe, not assumed
    roll damping Cl_p -0.683 /rad, Ixx 14.14 kg.m^2 (THIS MODULE'S ESTIMATE)
    roll mode time constant    54.4 ms  ->  2.93 Hz
    actuator bandwidth needed  14.6 Hz  (x5 the fastest closed loop)
    class slew rate under load   360 deg/s  -> +-3.91 deg at 14.6 Hz, or 28.6 Hz at +-2 deg
    ADEQUATE for stabilisation, MARGINAL for large-amplitude commands:
    the servo can only move +-3.9 deg at the bandwidth the roll mode demands.
    Gust rejection and rate damping live inside that; a commanded roll
    reversal does not, and the roll loop must be rate-limited accordingly.

  STANAG 4703 UL2.3 SPECIAL FACTOR ON HINGES = 4.45 (imported from layer 2)
    That factor lands on the HORN, HINGE AND BACKUP STRUCTURE, not on the
    actuator's stall torque. Design loads:
      aileron    limit  1.40 N.m  ->  hinge/horn ultimate   6.22 N.m
      elevator   limit  1.05 N.m  ->  hinge/horn ultimate   4.65 N.m
      rudder     limit  2.95 N.m  ->  hinge/horn ultimate  13.11 N.m

    Note the consequence: a jam should destroy the gear train before it
    breaks the horn, so the servo must be the weaker element.
      aileron    servo stall  4.41 N.m vs hinge ultimate   6.22 N.m  servo is the fuse
      elevator   servo stall  2.35 N.m vs hinge ultimate   4.65 N.m  servo is the fuse
      rudder     servo stall  7.85 N.m vs hinge ultimate  13.11 N.m  servo is the fuse
    That is the right failure order and it is worth keeping deliberately:
    re-check it whenever a larger servo is substituted.

========================================================================================
2. ELECTRICAL LOAD — by equipment, by phase, against a DERIVED generator
========================================================================================
  Bus architecture: 28 V primary, 12 V essential, 7.4 V servo.  DC/DC efficiency 90% (ASSUMED).
  Groups propulsion, misc sit on the 28 V bus directly;
  avionics, actuation, recovery, rf are fed through
  converters, and the conversion loss is charged to the load.

  equipment                     grp         E  launch   climb  cruise termina recover  peak W
  FCC / autopilot (dual)        avionics    *     6.0     6.0     6.0     6.0     6.0     8.0
  IMU / AHRS, tactical          avionics    *     4.0     4.0     4.0     4.0     4.0     4.0
  GNSS + CRPA anti-jam          avionics    *     4.5     4.5     4.5     4.5     4.5     4.5
  air-data probe heater         avionics    *     0.0    10.6    10.6    10.6    10.6    10.6
  magnetometer + misc sensors   avionics    *     1.0     1.0     1.0     1.0     1.0     1.0
  mission computer / encoder    avionics          0.0     0.0    15.0    15.0     0.0    18.0
  servos (6) incl. throttle     actuation   *    34.5    14.7    11.2    23.7    17.2   167.2
  store release units (4)       actuation         1.2     1.2     1.2     1.2     0.0    30.0
  arming / safe-arm circuit     actuation         0.5     0.5     0.5     2.0     0.0     2.0
  reefing cutters (2)           recovery    *     0.0     0.0     0.0     0.0     0.0   120.0
  parachute mortar initiator    recovery    *     0.0     0.0     0.0     0.0     0.0    60.0
  ECU + ignition + air-assist   propulsion  *    40.0    40.0    40.0    40.0    12.0    60.0
  fuel pump                     propulsion  *     6.0     6.0     6.0     6.0     6.0     9.0
  nav + anti-collision lights   misc              5.0     5.0     0.0     0.0     5.0    12.0
  battery heater                misc        *     3.5     3.5     3.5     3.5     3.5     3.5
  C2 radio, 1.35 GHz            rf          *    11.6    11.6    11.6    11.6    11.6    15.1
  video downlink, 5.80 GHz      rf                0.0     0.0    35.8    35.8     0.0    46.5
  EO/IR gimbal payload          rf                0.0     0.0    25.0    25.0     0.0    35.0
  EW payload (dorsal jammer)    rf                0.0     0.0     0.0    65.0     0.0   130.0
  -----------------------------------------------------------------------------------
  CONVERTED SUBTOTAL                             63.3    54.1   126.4   205.5    55.0
  28 V NATIVE SUBTOTAL                           54.5    54.5    49.5    49.5    26.5
  CONVERSION LOSS                                 7.0     6.0    14.0    22.8     6.1
  TOTAL CONTINUOUS LOAD (W)                     124.9   114.7   190.0   277.8    87.6
  ESSENTIAL-BUS SUBSET (W)                      118.0   107.8   103.9   117.8    82.6

  engine shaft power required (W)                2800    2368    1447    1300     627
  rpm (propeller law n ~ P^1/3)                  6500    6500    5853    5647    4095
  ALTERNATOR AVAILABLE (W)                      250.0   250.0   225.1   217.2   157.5
  MARGIN (W)                                   +125.1  +135.3   +35.1   -60.6   +69.9
                                                   OK      OK      OK   SHORT      OK

  THE 250 W IS WRONG, AND IT IS WRONG IN TWO SEPARATE WAYS
  (1) The LOAD is bigger than layer 1 thought. Layer 1's performance_report()
      listed three items totalling 161 W steady and 294 W in surge — numbers
      typed as literals inside a print statement, so nothing downstream
      could even import them. They are now pd.ELEC_LOADS at module scope,
      and pd.ELEC_EQUIP_CRUISE_W / ELEC_EQUIP_TERMINAL_W carry THIS
      module's build-up. Built from the equipment up, the load is
        launch      124.9 W
        climb       114.7 W
        cruise      190.0 W
        terminal    277.8 W
        recovery     87.6 W
      — a worst phase of 277.8 W (terminal), 1.73x layer 1's original steady figure.
  (2) The SUPPLY is smaller than layer 1 thinks. 250 W is a
      rating at rated speed. In cruise the propeller law puts the engine at
      5853 rpm — 90% of 6500 — so a PM alternator delivers about
      225 W, and in the descent only 157 W.

  RESULT: the terminal phase is short by 60.6 W.
  REQUIREMENT: an alternator rated 320 W at 6500 rpm just
  closes it with zero margin; at a 20% design margin the
  requirement is 384 W — i.e. roughly 1.5x the alternator layer 1 assumed.
  The alternatives, and the design must pick one rather than leave it implicit:
    (a) fit a 384 W alternator. At 55% alternator-plus-
        rectifier efficiency that is 0.70 kW of SHAFT power — 54% of the
        loiter shaft power the aircraft needs to stay airborne;
    (b) duty-limit the EW payload: it is 65 W of the 278 W terminal load,
        but closing the phase on the existing alternator needs its duty cut
        from 50% to 3% — which is not a duty limit, it is a prohibition;
    (c) run the terminal phase on the battery — sized in section 3.
  Only (a) and (c) are real, and (c) is bounded by the loiter time. This is
  the first place in the package where the EW payload and the propulsion
  system have been asked to coexist, and they do not, on 250 W.
  ADOPTED UPSTREAM: layer 1 now carries pd.ALT_RATING_W = 389 W — option (a) —
  and pd.M_ALTERNATOR_UP = 463 g for the upgrade, inside
  'engine + ignition'. That mass is NOT re-added by this module; the
  requirement above is the derivation of a number layer 1 already holds.

  THE ALTERNATOR IS NOT FREE, AND LAYER 1'S RANGE DOES NOT PAY FOR IT
  Layer 1's cruise shaft power (1,447 W) is propeller
  power only. The electrical load has to come out of the same crankshaft:
    cruise electrical load            190.0 W
    shaft power to make it at 55%     345.4 W
    propeller shaft power            1447.1 W
    total shaft power                1792.5 W   (+23.9%)
    Breguet radius, layer 1's basis     294 km
    radius with the alternator load     237 km   (-19.3%)
    Both figures are used below: section 4 reports the link shortfall
    against each, because which one is right changes the answer.

  PEAK TRANSIENT — the case the brief asks for: every servo at stall
  while a squib fires.
    5 flight servos at stall  22.6 A at 7.4 V =  167.2 W
    2 reefing cutters all-fire   10.0 A at 12 V =  120.0 W for 10 ms
    4 release latches driven       10.0 A at 12 V =  120.0 W for 0.3 s
    worst simultaneous case (recovery phase, servos at stall, cutters firing):
      358 W against 157 W of alternator -> a 200 W SHORTFALL
    The battery carries it. Section 3 sizes it and checks the sag.

========================================================================================
3. BATTERY, BUS ARCHITECTURE AND HARNESS
========================================================================================
  THE REQUIREMENT, STATED AND JUSTIFIED
    'Fly home on the battery' is not a requirement this aircraft can meet:
    the design radius is 237 km and the transit alone is 2.5 h.
    The requirement adopted here is REACH A RECOVERY AREA AND RECOVER, and
    the spacing of recovery areas is set by the one distance the airframe
    itself fixes — the engine-out glide range, because an aircraft that
    cannot glide to a recovery area is lost whatever the battery holds.
      best glide L/D (loaded)       13.84   at CL 0.86, V 21.2 m/s
      glide range from 3000 m      41.5 km   (sink 1.53 m/s, 32.6 min)
      -> recovery-area spacing       41.5 km
      -> powered transit at Vc       25.8 min
      -> plus recovery sequence      10.0 min   (descent at 5 m/s)
      REQUIRED ESSENTIAL-BUS ENDURANCE   35.8 min, x1.25 design factor

  ENERGY AND PACK
    essential bus, cruise          103.9 W   x 25.8 min
    essential bus, recovery         82.6 W   x 10.0 min
    energy required (with factor)   73.1 Wh
    at 80% usable DoD               91.3 Wh nameplate
    7S2P of 3.4 Ah / 3.6 V cells = 14 cells, 171 Wh, 25.2 V nominal
    pack mass 0.907 kg   (189 Wh/kg including 1.35x pack overhead)

  PEAK TRANSIENT AND VOLTAGE SAG
    worst case: every servo at stall + both reefing cutters all-fire
         358 W  ->   14.2 A from a 25.2 V pack
      pack internal resistance 175 mOhm (7 x 50 mOhm / 2P)
      terminal voltage under load 22.72 V  (9.9% sag)
      converter input minimum 18 V -> OK
      cell current  7.10 A = 2.09C against 2.0C continuous / 4.0C pulse
      PULSE-RATED ONLY — acceptable for a 10 ms squib and a 0.5 s stall, but the
      pack is a high-ENERGY chemistry doing a high-POWER job. A 3P pack, or
      a supercapacitor across the initiator bus, removes the question.

  BUS ARCHITECTURE
    PRIMARY   28 V, alternator-fed, carries propulsion, RF and the converters
    ESSENTIAL 12 V, battery-backed through a diode-OR, carries FCC, sensors,
              initiators and the servo converter
    SERVO     7.4 V, separately converted so a servo stall cannot drag the FCC rail
    BATTERY   25.2 V nominal, 7S2P, contactor to primary, permanent feed to essential

  LOAD SHEDDING LADDER (cruise loads; endurance on 137 Wh usable)
    step                    bus load W   battery endurance
    0 - all buses live           190.0            43.3 min
    1 - mission                  105.8            77.8 min
    2 - stores                   103.9            79.2 min
    3 - comfort                  100.4            81.9 min
    4 - engine                    54.4           151.2 min
    Note where the ladder stops being useful: shedding EVERY mission load
    only buys 34 minutes, because the essential bus is dominated by the
    engine ECU and the servos, and neither can be shed while flying.

  FEEDERS, PROTECTION AND WIRE GAUGE
    copper at 70 C, 3% steady drop budget, 10% transient limit,
    bundled ampacity per MIL-W-5088, routing factor 1.4
    feeder                         V   work   tran AWG  drop%  tran%  fuse      g governed by
    alternator -> PMU           28.0  13.70  13.70  14   0.43   0.43  20.6   25.9 ampacity
    battery -> PMU              25.2   4.12  10.11  22   0.44   1.07   6.2    1.9 ampacity
    PMU -> essential bus        12.0   8.66  12.99  18   0.20   0.30  13.0    1.3 ampacity
    PMU -> servo bus             7.4   4.48  22.60  20   1.35   6.82   6.7    4.0 TRANSIENT
    servo bus -> ailerons        7.4   1.95  11.00  14   1.48   8.35   2.9  163.9 TRANSIENT
    servo bus -> tail servos     7.4   2.53  11.60  14   1.64   7.52   3.8  139.9 TRANSIENT
    PMU -> RF mast + EW         28.0   6.34   8.24  20   0.73   0.95   9.5    5.8 ampacity
    PMU -> release bays         12.0   0.10  10.00  24   0.07   6.67   0.1    2.3 TRANSIENT
    PMU -> recovery initiators  12.0   0.10  10.00  20   0.07   6.51   0.2   14.1 TRANSIENT
    PMU -> ECU / ignition       28.0   1.64   2.14  26   0.84   1.10   2.5    1.6 ampacity
    signal / data looms            -      -      -   -      -      -     -  180.0 ASSUMED
    TOTAL HARNESS                                                           540.6

    THREE FEEDERS ARE SIZED BY THE TRANSIENT, NOT BY THE STEADY LOAD, and
    one of them matters more than its mass suggests. The initiator run to
    the recovery bay carries 0.10 A of continuity monitoring and 10 A for
    10 ms when it fires. Sized on the monitoring current it would be AWG 26 and
    would drop 3.14 V of a 12 V bus at all-fire — 26%. A reefing cutter that
    does not fire is the failure layer 2's whole recovery section rests on
    NOT happening, and it would have been caused by a wire gauge.

    DISTRIBUTING THE SERVOS AT 7.4 V IS THE HEAVIEST DECISION HERE
      servo feeders at 7.4 V         307.8 g of 541 g total
      whole harness at 7.4 V          540.6 g
      whole harness at 28 V with local per-servo conversion   252.7 g
      saving 288 g, at the cost of 6 local converters. Conductor area
      goes as I/dV and both scale with V, so harness mass goes as 1/V^2:
      the 3.8x voltage is a 14.3x reduction in the copper on the long runs.

  MASS AND CG — ALREADY INCORPORATED, WITH ONE DISCRETE STEP (B3)
    Layer 1's 'power system' row is no longer an allowance. It is
    pd.M_BATT_PMU + pd.M_HARNESS — this module's pack, PMU and COMPUTED
    loom — and pd.M_AVIONICS is layer 1's avionics line with the
    0.15 kg wiring allowance ALREADY REMOVED, because the loom
    replaced it. Re-derived here at the re-baselined aircraft:
                                                  here  carried by pd   residual
    battery pack                                 0.907          0.907     +0.000
    PMU, regulators, contactors                  0.220          0.220     +0.000
    harness (computed by gauge and run)          0.541          0.540     +0.001
    TOTAL in the power-system row                1.668          1.667     +0.001
    wiring inside the avionics row               0.000          0.000     +0.000
    THE HARNESS IS ALREADY SWAPPED. Layer 1's avionics row is 0.800 kg =
    0.950 - 0.150, and the 541 g loom is in the power row at
    x 0.833 m. Adding the loom AGAIN — which is what this section
    used to do — counts 541 g twice; that is the cross-audit's B3.

    THE ONE REAL RESIDUAL IS THE BATTERY, AND IT IS A DISCRETE STEP
      required, nameplate              91.33 Wh
      one 7S1P string of 3.4 Ah cells     85.68 Wh
      margin on the 1P pack           -6.19%
      pack mass at 2P                   0.907 kg
      pack mass at 3P                   1.361 kg   step 454 g
      pd.M_BATT_PMU - PMU carries      0.907 kg   = the 3P pack
      n_par = ceil(E_required / string capacity) is a STEP function, and
      this design sits -6.2% inside the 2P step. Layer 1 carries the
      3P pack. THIS MODULE DOES NOT ASK FOR IT TO BE REDUCED:
      * the essential-bus load (103.9 W cruise) is a build-up of
        component estimates, not a measurement, and a -6.2% margin is inside
        the error of that build-up;
      * the recovery-area spacing it is sized on is the ENGINE-OUT GLIDE
        RANGE, 41.5 km, which is itself a function of the loaded
        drag polar — and that polar moved 40.67 -> 52.22 kg ago.
      RECOMMENDATION: keep layer 1's 0.907 kg pack until the essential
      bus is MEASURED. The 454 g is real and it is available, but it
      is bought by asserting a load to better than -6%, which nothing here does.

    CG EFFECT OF THE RESIDUAL, IF IT WERE TAKEN
      mass delta +0.001 kg at x 0.659 m  (+0.00% of MTOW)
      CG 29.52% -> 29.52% MAC   (-0.00 points)
      static margin at the aft limit 7.39% -> 7.39%
      The saving moves the CG AFT (the pack is aft of the CG) and costs
      0.00 points of the aft static margin, which is the margin
      section 6 already reports as the binding one. A weight saving that
      spends stability is not free, and at 7.39% there is nothing to
      spend. That is the second reason not to take it.

========================================================================================
4. DATALINK AND RF BUDGET
========================================================================================
  Design radius, layer 1's basis             294.0 km
  Design radius, alternator load charged     237.3 km  (section 2)
  Radio horizon at 3000 m, 10 m GCS mast, k = 1.33
    aircraft  225.8 km + ground  13.0 km =  238.8 km

  FADE MARGIN — built from its parts, not picked
    multipath / ducting                       3.0 dB
    airframe blockage in a 30 deg bank        4.0 dB
    ground antenna pointing and tracking      2.0 dB
    modem implementation loss                 1.0 dB
    TOTAL FADE MARGIN                        10.0 dB

  ------------------------------------------------------------------------------------
  C2  —  L-band, 1.35 GHz, 64 kbit/s, conv r=1/2 K=7, GMSK
    why this band: lowest FSPL of any band with a legal allocation and an antenna
      small enough for the mast; diffracts and tolerates airframe blockage
    transmit power                       33.01 dBm  (2.0 W RF, 11.6 W DC)
    airborne antenna gain                 2.00 dBi
    airborne feeder loss                 -1.50 dB
    EIRP                                 33.51 dBm
    free-space path loss at  238.8 km   142.61 dB
    gaseous absorption (P.676)           -1.24 dB  at 0.0070 dB/km x rho ratio 0.742
    rain (P.838/P.530, 25 mm/h)          -0.01 dB  (0.0006 dB/km over 21.9 km effective)
    polarisation + ground feeder         -1.50 dB
    ground antenna gain                  15.00 dBi
    RECEIVED POWER                      -96.86 dBm
    noise kTBF, B = 0.20 MHz           -117.96 dBm  (NF 3.0 dB)
    C/N available                        21.11 dB
    C/N required (Eb/N0 4.5 dB)          -0.45 dB
    MARGIN over fade allowance           11.55 dB
    range from the link budget alone        689.6 km
    radio horizon                           238.8 km
    ACHIEVABLE RANGE                        238.8 km   <- limited by the RADIO HORIZON
    against the layer 1 radius         294.0 km -> SHORTFALL   55.2 km
    against the corrected radius       237.3 km -> COVERED, 1 km spare

  ------------------------------------------------------------------------------------
  VIDEO/PAYLOAD  —  C-band, 5.80 GHz, 4,000 kbit/s, QPSK, LDPC r=1/2 (DVB-S2 QEF point)
    why this band: the only band with contiguous bandwidth for a 4 Mbit/s stream and
      a ground dish small enough to be man-portable
    transmit power                       36.99 dBm  (5.0 W RF, 35.8 W DC)
    airborne antenna gain                 6.00 dBi
    airborne feeder loss                 -1.50 dB
    EIRP                                 41.49 dBm
    free-space path loss at  159.9 km   151.79 dB
    gaseous absorption (P.676)           -1.19 dB  at 0.0100 dB/km x rho ratio 0.742
    rain (P.838/P.530, 25 mm/h)          -2.47 dB  (0.1179 dB/km over 20.9 km effective)
    polarisation + ground feeder         -1.50 dB
    ground antenna gain                  24.00 dBi
    RECEIVED POWER                      -91.45 dBm
    noise kTBF, B = 6.00 MHz           -102.19 dBm  (NF 4.0 dB)
    C/N available                        10.74 dB
    C/N required (Eb/N0 2.5 dB)           0.74 dB
    MARGIN over fade allowance            0.00 dB
    range from the link budget alone        159.9 km
    radio horizon                           238.8 km
    ACHIEVABLE RANGE                        159.9 km   <- limited by the LINK BUDGET
    against the layer 1 radius         294.0 km -> SHORTFALL  134.1 km
    against the corrected radius       237.3 km -> SHORTFALL   77.4 km

  ------------------------------------------------------------------------------------
  WHICH LIMIT BINDS, AND WHY IT MATTERS
    C2 at 1.35 GHz closes the link budget out to 690 km — nearly
    2.9x the radio horizon. Adding power, gain or coding to the C2 link
    buys NOTHING: the aircraft is over the horizon before the link runs out
    of energy. The brief's question is answered — for a 3,000 m aircraft the
    geometry binds first on C2, and only on C2.
    The video link is the opposite: 160 km of link budget against a 239 km
    horizon, so it is energy-limited and gain, rate or power all move it.

  WHAT CLOSES THE GAP
    Target: the corrected design radius, 237 km.
    (i)  ALTITUDE. The horizon reaches 237 km at 2,961 m — BELOW the 3,000 m cruise,
         so at the corrected radius the C2 geometry is already satisfied.
         Rate of climb there is 1.16 m/s against 1.15 m/s at 3,000 m
         (attainable), and every metre of it is climb reserve spent.
         For the layer 1 radius of 294 km it is 4,645 m, RoC 0.47 m/s.
    (ii) VIDEO LINK at 237 km is 4.1 dB short. Three ways:
         - ground dish 24 dBi -> 28 dBi = 0.56 m aperture (from 0.35 m)
         - data rate 4.0 Mbit/s -> 1551 kbit/s  (a low-rate stream, not full-motion video)
         - transmit power 5.0 W -> 12.9 W RF = 80 W DC,
           which by itself exceeds the alternator shortfall found in section 2.
    (iii) RELAY, OR A CONCEPT OF OPERATIONS. Which of the above is even
          relevant depends on which radius is real:
          - at the corrected 237 km radius C2 is inside the horizon by
            1 km and only the video link needs the 4.1 dB above;
          - at layer 1's 294 km radius the aircraft is 55 km BEYOND line of
            sight on BOTH links, and no amount of gain or power on either end
            closes a geometric horizon.
          The options are then a relay aircraft, a SATCOM terminal, cruising
          at 4,645 m instead of 3,000 m, or an operating concept in which the
          aircraft flies the far part of the mission autonomously and reports
          on the way back. THAT IS A CONOPS DECISION, it changes the autonomy
          requirement in section 5, and it is written nowhere in layers 1-2.

  WHERE THE ANTENNAS GO — the loft has already decided
    fuselage 2.30 m; the four semi-recessed bays occupy x = 0.42 to 1.26 m,
    the engine bay ends at 0.45 m and the recovery bay starts at 1.12 m.
      free belly forward of the bays     -31 mm
      free belly aft of the bays        -139 mm
    THERE IS NO BELLY. Both numbers are negative: the bays, the engine and
    the recovery bay between them consume the entire lower surface, so a
    downward-looking antenna — the one orientation that points at the
    ground station — has nowhere to sit.
      C2             lambda  222.1 mm, patch  73.3 mm, ground plane 146.6 mm  -> NO LOCATION
      video/payload  lambda   51.7 mm, patch  17.1 mm, ground plane  34.1 mm  -> NO LOCATION
    This is why layer 1 carries 'comms + RF mast cluster'
    at 1.22 kg — two rotating masts and a dorsal dome. The mass item exists;
    the reason for it has never been written down. It is this.
    The consequence is the 4 dB blockage term in the fade
    margin above: a dorsal antenna looks at the ground station through the
    airframe whenever the aircraft banks away from it, and the C2 link's
    3x horizon surplus is exactly the reserve that pays for it.

========================================================================================
5. AVIONICS ARCHITECTURE AND THE AUTOPILOT'S DERIVED DUTY
========================================================================================
  ARCHITECTURE
    2 x flight-control computer, independently powered from the essential
      bus through separate converters (section 3), cross-monitoring
    2 x IMU/AHRS + 1 magnetometer + 1 air-data probe (heated, section 2)
    1 x GNSS receiver with a 4-element CRPA
    6 actuators on 2 independent servo-bus segments (elevator split across both)
    DETECTION: two channels detect a disagreement but cannot vote. This
    architecture is FAIL-PASSIVE, not fail-operational: on a mismatch it can
    identify that something is wrong and revert to a safe mode, but it cannot
    identify WHICH channel is wrong. Fail-operational needs a third channel or
    a dissimilar monitor. Section 6 decides whether the severity justifies it.

  THE AIRFRAME'S MODES — THIS MODULE'S ESTIMATES, pending a `dyn` module
    (inertias from layer 1 mass items: Ixx 14.14, Iyy 10.18, Izz 23.28 kg.m^2)
    mode                    omega rad/s    f Hz    zeta   note
    short period, fwd CG          6.755   1.075   0.516   SM 18.6%, stable
    short period, aft CG          4.855   0.773   0.718   SM 7.4%, stable
    dutch roll                    3.252   0.518   0.167   Cn_beta +0.0603, Cn_r -0.0555 /rad
    phugoid                       0.517   0.082   0.054   ~sqrt(2)g/U0, 1/(sqrt2 L/D)
    roll subsidence              18.392   2.927       -   tau 54 ms — THE FASTEST MODE

    Against MIL-F-8785C Level 1 bands (the usual yardstick, applied here
    to a UAS that is not required to meet them):
      short period zeta 0.35-1.30 : 0.52-0.72  IN BAND
      dutch roll zeta >= 0.08, zeta*omega >= 0.15 : 0.167, 0.543  IN BAND
      phugoid zeta >= 0.04 : 0.054  IN BAND

  LOOP RATES, DERIVED FROM THOSE MODES
    fastest mode to control             2.93 Hz  (roll subsidence)
    closed-loop bandwidth needed       14.64 Hz  (x5)
    sample rate for <= 10 deg of ZOH lag     263 Hz  (180*f/fs)
    sample rate to resolve the wing       29 Hz
    REQUIREMENT: inner-loop rate         263 Hz minimum, IMU output at or above it

    AND THE STRUCTURAL MODE SITS INSIDE THE CONTROL BANDWIDTH
    First wing bending — ADJUDICATED AGAINST `flutter`'s FE MODEL
      This module's uniform-beam estimate, on layer 2's actual spar:
        EI 29,741 N.m^2 over a 2.50 m semi-span carrying 1.47 kg/m
        Bernoulli-Euler cantilever, (beta L) = 1.875, SPAN-AVERAGE EI and
        mass/m               f1 = 12.74 Hz
      `flutter`'s coupled bending/torsion FE beam, tapered properties,
      generalised eigenproblem   f1 = 11.47 Hz
        This module's estimate is +11.1% against it. The sign is what a
        span-average EI always gives on a tapered wing: averaging the
        stiffness overweights the outboard bays that carry least of the
        modal strain energy, so the uniform beam comes out STIFF.
      ADOPTED: f1 = 11.47 Hz, from flutter's FE beam model.
      `flutter` owns wing modal frequencies in this package; where this
      module and the FE model disagree the FE model wins, and every number
      below is re-stated against it rather than against 12.74 Hz.
      control bandwidth 14.64 Hz vs f1 11.47 Hz -> THE LOOP CAN DRIVE THE WING
      THE ADJUDICATION MAKES THIS WORSE, NOT BETTER. The bandwidth now
      sits 1.28x above the mode, against 1.15x on this
      module's own estimate — the wing is 10.0%
      softer than this file published and deeper inside the loop.
      RE-STATED REQUIREMENT, against the FE number:
        either notch the rate feedback at 11.47 Hz with at least
        14 dB of attenuation (was 13 dB at 12.74 Hz) and re-check the
        phase it costs at 14.6 Hz,
        or hold the roll loop below 2.29 Hz (was 2.55 Hz) and accept
        the slower roll response.
        BUT the roll mode itself is 2.93 Hz, and that cap is BELOW it by 22%.
        SO THE BANDWIDTH-LIMIT OPTION DOES NOT EXIST. A loop cannot
        control a 2.93 Hz mode from 2.29 Hz of bandwidth. THE NOTCH IS
        MANDATORY, not one of two alternatives, and it is the only
        remaining route. It was already true at 12.74 Hz (13%
        short); the FE number makes the shortfall 22% and removes any doubt.
        The structural sample rate follows too: 29 Hz to resolve the
        wing, against 32 Hz before. Neither governs — the 263 Hz
        ZOH-phase rate does — so the inner-loop REQUIREMENT of 263 Hz is unchanged.
      Layer 2 defers FLUTTER to a modal model; this is its powered
      cousin and it needs the same model, plus the actuator and sensor
      transfer functions. `flutter` now HAS that modal model, so the
      remaining gap is the actuator and sensor transfer functions and a
      GVT to confirm the FE frequencies — not the structural model.
      NOTE the sensitivity: f1 goes as sqrt(EI), so the number still
      moves with the spar. A strength-only cap instead of layer 2's
      crippling-driven one would put it lower and make this worse again.

  NAVIGATION ACCURACY — set by the store, not by the aircraft
    REQUIREMENT (ASSUMED pending a store specification): the carrier must
    place each store within 100 m of its release point, because
    beyond that the store's own acquisition has to search rather than see.
    GNSS gives that with two orders of magnitude to spare. The question is
    what happens when it is denied.

  GNSS-DENIED FALLBACK AND ITS DRIFT BUDGET
    IMU class: 1.0 deg/h gyro bias, 1.0 mg accel bias (tactical MEMS)
    free-inertial horizontal error e(t) = g*eps*t^3/6 + b*t^2/2
      t =    60 s   error         19 m
      t =   300 s   error        655 m
      t =   600 s   error      3,477 m
      t =  1800 s   error     62,100 m
    time to exceed the 100 m requirement: 130 s = 2.2 min
    mission duration is 7.25 h (26,103 s), at which free inertial
    has drifted 144,280 km — i.e. the number is
    meaningless, which is the point: PURE INERTIAL IS NOT A FALLBACK.

    Air-data dead reckoning is not one either. With 5 m/s of unmodelled
    wind the position error grows at 5 m/s: 100 m in 20 s, and
    131 km over the mission.
    The CRPA in the load table defends against JAMMING. It does nothing
    against denial or spoofing, and the drift budget above says the aircraft
    has 2.2 minutes of navigation after GNSS is gone.
    REQUIREMENT: a terrain- or vision-referenced navigation aid with a
    BOUNDED (non-growing) position error, or an operating limitation that
    the aircraft turns for a recovery area within 2 minutes of GNSS
    loss. One of those two must be chosen; at present neither is written down.

========================================================================================
6. FMECA — MIL-STD-882E severity, over a 7.25 h mission
========================================================================================
  Rates are ESTIMATES with a named basis. RATE modes are per 10^6 operating
  hours; DEMAND modes are per actuation, which is the honest form for a
  one-shot device. Criticality = per-mission probability x severity weight
  (I=1.0, II=0.3, III=0.05, IV=0.005).

  id  subsystem      failure mode                         sev   rate/demand   P(miss)      crit
  P1  propulsion     in-flight shutdown                     I  1500/1e6h x1  1.08e-02  1.08e-02
  P2  propulsion     power loss / partial                  II   800/1e6h x1  5.78e-03  1.74e-03
  P3  propulsion     fuel pump failure                      I   300/1e6h x1  2.17e-03  2.17e-03
  E1  electrical     alternator / regulator failure        II   200/1e6h x1  1.45e-03  4.35e-04
  E2  electrical     battery / BMS failure                 II    50/1e6h x1  3.62e-04  1.09e-04
  E3  electrical     feeder open / chafe                    I   100/1e6h x1  7.25e-04  7.25e-04
  E4  electrical     DC/DC converter failure                I   150/1e6h x3  3.26e-03  3.26e-03
  F1  flight control servo jam                              I   300/1e6h x6  1.30e-02  1.30e-02
  F2  flight control servo runaway / hardover               I   120/1e6h x6  5.21e-03  5.21e-03
  F3  flight control FCC failure                            I   500/1e6h x2  7.22e-03  7.22e-03
  F4  flight control IMU failure or drift                  II   200/1e6h x2  2.90e-03  8.69e-04
  F5  flight control air-data blockage / icing              I   250/1e6h x1  1.81e-03  1.81e-03
  N1  navigation     GNSS denied or spoofed                II  5e-02/act x1  5.00e-02  1.50e-02
  S1  structure      primary structure failure              I     5/1e6h x1  3.63e-05  3.63e-05
  S2  structure      control-surface hinge or horn failu    I    20/1e6h x4  5.80e-04  5.80e-04
  R1  release        store hangs up in the recess after    II  2e-03/act x4  7.98e-03  2.39e-03
  R2  release        inadvertent release                    I  1e-04/act x4  4.00e-04  4.00e-04
  R3  release        asymmetric salvo                     III  4e-03/act x2  7.98e-03  3.99e-04
  C1  recovery       reefing cutter no-fire                 I  5e-04/act x1  5.00e-04  5.00e-04
  C2  recovery       parachute fails to deploy or inflat    I  5e-03/act x1  5.00e-03  5.00e-03
  C3  recovery       airbag fails to inflate               II  1e-02/act x1  1.00e-02  3.00e-03
  D1  datalink       C2 loss at maximum radius             II  2e-02/act x1  2.00e-02  6.00e-03
  D2  datalink       video/payload downlink loss          III  3e-01/act x1  3.50e-01  1.75e-02

  [P1] PROPULSION — in-flight shutdown
        cause      fuel, ignition, seizure, HFE cold start
        local      thrust lost
        end effect glide; loss of aircraft if no recovery area within glide range
        detection  rpm + EGT + fuel-flow monitor
        basis      published small-UAS field data, ~1 IFSD per 700 flight hours
        mitigation recovery-area spacing <= glide range; dual ignition; fuel filtration
  [P2] PROPULSION — power loss / partial
        cause      detonation, air-assist compressor
        local      reduced power
        end effect unable to hold altitude; early recovery
        detection  MAP + rpm
        basis      same source, degraded-power events
        mitigation ECU derate logic; publish a drift-down profile
  [P3] PROPULSION — fuel pump failure
        cause      brush wear, debris, vapour lock
        local      fuel starvation
        end effect as P1
        detection  fuel pressure sensor
        basis      MIL-HDBK-217F class rate for a small brushless pump
        mitigation second pump in parallel on the essential bus (not currently fitted)
  [E1] ELECTRICAL — alternator / regulator failure
        cause      winding, rectifier, belt
        local      bus on battery
        end effect battery endurance clock starts; loss if no recovery area in time
        detection  bus voltage + charge current
        basis      MIL-HDBK-217F class rate, rotating machine plus rectifier
        mitigation battery sized in section 3; shed ladder; annunciate immediately
  [E2] ELECTRICAL — battery / BMS failure
        cause      cell, BMS FET, cold cell
        local      no backup power
        end effect no essential-bus backup; loss if the alternator then fails
        detection  cell voltage + temperature monitor
        basis      cell-level field data plus a BMS electronics allowance
        mitigation heater (section 2); pre-flight capacity test; two-string pack
  [E3] ELECTRICAL — feeder open / chafe
        cause      vibration, connector back-out
        local      one bus segment dead
        end effect depends on segment; servo segment is Catastrophic
        detection  current sense per feeder
        basis      connector-count-weighted MIL-HDBK-217F estimate
        mitigation two servo-bus segments; strain relief; no single connector on both
  [E4] ELECTRICAL — DC/DC converter failure
        cause      FET, capacitor, thermal
        local      one rail dead
        end effect loss of the loads on that rail
        detection  rail voltage monitor
        basis      class rate for a small isolated converter
        mitigation separate converters for FCC and servos, as in section 3
  [F1] FLIGHT CONTROL — servo jam
        cause      gear tooth, debris, bearing
        local      surface locked
        end effect controllable on the remaining axes if it is one aileron; Catastrophic if
                   it is the rudder or both elevator halves
        detection  position feedback vs command
        basis      high-cycle geared actuator, NPRD-class rate
        mitigation split elevator; servo is the mechanical fuse (section 1); jam detection
  [F2] FLIGHT CONTROL — servo runaway / hardover
        cause      potentiometer, driver FET, loss of position feedback
        local      surface to a stop at full rate
        end effect hardover to the stop; the load factor it commands is bounded by the
                   surface authority, not by the autopilot
        detection  position feedback vs command, rate limit
        basis      fraction of the actuator rate attributable to feedback and driver faults
        mitigation independent rate/position monitor with a power cut; travel stops
  [F3] FLIGHT CONTROL — FCC failure
        cause      processor, memory, software
        local      one channel lost
        end effect fail-passive revert; loss if both channels fail
        detection  cross-channel compare + watchdog
        basis      COTS autopilot field data, order of magnitude
        mitigation second channel; dissimilar monitor would be needed for fail-operational
  [F4] FLIGHT CONTROL — IMU failure or drift
        cause      MEMS, thermal, saturation
        local      attitude error
        end effect fail-passive revert on disagreement
        detection  2-way compare + air data
        basis      MEMS IMU class rate
        mitigation two IMUs; air-data and magnetometer cross-check
  [F5] FLIGHT CONTROL — air-data blockage / icing
        cause      icing, insect, water
        local      airspeed invalid
        end effect loss of the speed loop; stall or overspeed
        detection  airspeed vs GNSS groundspeed + heater current
        basis      pitot blockage rate for a heated probe, general-aviation experience
        mitigation heater computed in section 2 (11 W); GNSS-speed fallback
  [N1] NAVIGATION — GNSS denied or spoofed
        cause      jamming, spoofing, urban masking
        local      position invalid
        end effect only 2.2 min of usable inertial coasting (section 5); mission lost,
                   aircraft at risk
        detection  CRPA null monitor, RAIM, IMU/air-data residual
        basis      ASSUMED per-mission probability in a contested area — an operational
                   input, not a hardware rate
        mitigation CRPA; terrain/vision aiding REQUIRED (section 5); turn-for-home timer
  [S1] STRUCTURE — primary structure failure
        cause      gust beyond design, manufacturing defect, fatigue at the shoe fitting
        local      wing or joint failure
        end effect loss of aircraft
        detection  none in flight
        basis      design-to-ultimate structure with an unqualified wet layup; ASSUMED
                   order of magnitude pending the coupon programme layer 2 requires
        mitigation layer 2 designs to 7.07 g ultimate; fatigue coupons; NDI
  [S2] STRUCTURE — control-surface hinge or horn failure
        cause      bearing, bond, fatigue
        local      surface free or departed
        end effect loss of that axis; Catastrophic on the elevator
        detection  position feedback anomaly
        basis      hinge line designed to the UL2.3 special factor 4.45; rate is a
                   bonded-fitting estimate
        mitigation dual load path at each hinge; the servo is the fuse (section 1)
  [R1] RELEASE — store hangs up in the recess after a release command
        cause      latch friction, ice, sway-pad binding, ejector misfire
        local      store retained, bay doors/latch in an unknown state
        end effect asymmetric hung store changes trim and CG; landing with a live store
        detection  latch position + weight-on-lug + store power monitor
        basis      ASSUMED per-release rate for an unqualified mechanism; ejection-release
                   units in service are an order better, after qualification
        mitigation two independent release paths per bay; a jettison mode; re-test the
                   latch cold and iced
  [R2] RELEASE — inadvertent release
        cause      EMI on the firing line, software, arming logic
        local      store departs unbidden
        end effect safety event on the ground track; CG step
        detection  arming state + continuity monitor
        basis      ASSUMED; the two-independent-events rule for inadvertent-release design
        mitigation safe/arm in series with a weight-off-launcher interlock; shielded firing
                   lines; no release authority below an armed state
  [R3] RELEASE — asymmetric salvo
        cause      one of a pair hangs
        local      lateral CG offset
        end effect roll trim change; layer 1's CG sequence is invalidated
        detection  release confirmation per bay
        basis      pairwise combination of R1
        mitigation release singly and confirm; layer 1's aft-pair-first order
  [C1] RECOVERY — reefing cutter no-fire
        cause      initiator, firing circuit, insufficient all-fire current (section 3)
        local      canopy stays reefed
        end effect descent rate far above design; airframe destroyed on impact
        detection  continuity before flight; no in-flight detection
        basis      one-shot initiator with a redundant pair but a COMMON firing circuit —
                   the common cause dominates, so redundancy does not divide it
        mitigation two independent firing circuits from two buses; wire gauge per section 3
  [C2] RECOVERY — parachute fails to deploy or inflate
        cause      mortar, bag, line dump, canopy damage
        local      no drag area
        end effect loss of aircraft
        detection  none — it is the last event of the flight
        basis      published recovery-system reliabilities for small UAS parachutes,
                   pre-qualification
        mitigation drop-test programme; a second mortar cartridge; layer 2's reefing design
  [C3] RECOVERY — airbag fails to inflate
        cause      inflator, bag, valve
        local      no energy absorption
        end effect impact at 6 m/s; airframe damage, not loss
        detection  inflation pressure
        basis      ASSUMED, inflator plus bag, pre-qualification
        mitigation layer 2 sizes the stroke; qualify the inflator cold
  [D1] DATALINK — C2 loss at maximum radius
        cause      over-horizon, blockage in a bank, jamming
        local      no command path
        end effect autonomous return required; mission lost
        detection  link monitor + lost-link timer
        basis      ASSUMED per-mission; the radio horizon is 239 km against a 237 km radius
                   (section 4)
        mitigation lost-link autonomy; relay or a CONOPS that stays inside the horizon
  [D2] DATALINK — video/payload downlink loss
        cause      link budget short of the radius (section 4)
        local      no imagery
        end effect mission objective lost, aircraft safe
        detection  link monitor
        basis      COMPUTED: the link closes at 160 km against a 237 km radius, so it is
                   unavailable over the outer part of the leg
        mitigation bigger dish, lower rate, store-and-forward on the way back

  ENGINE-OUT AT THE FAR POINT — the case the brief asks for, computed
    best glide L/D 13.84 (loaded, layer 1's own polar) at CL 0.86
    from 3,000 m the aircraft glides 41.5 km in 32.6 min
    design radius (corrected) 237 km
    DOES IT REACH A RECOVERY AREA? Only if one is within 41.5 km.
      with ONE recovery area (the launch site): 76.2% of the mission is
        beyond glide — an engine failure in that window is a loss of aircraft
      to stay always within glide the route needs 6 recovery areas at 42 km spacing
      with that spacing the exposed fraction falls to 0.0%
    THIS IS A MISSION-PLANNING REQUIREMENT, not an airframe fix, and it is
    the same constraint that sized the battery in section 3. It is the
    single largest lever on loss-of-aircraft probability in section 7.

  RANKED BY CRITICALITY
    rank  id   mode                                              crit
    1     D2   video/payload downlink loss                   1.75e-02
    2     N1   GNSS denied or spoofed                        1.50e-02
    3     F1   servo jam                                     1.30e-02
    4     P1   in-flight shutdown                            1.08e-02
    5     F3   FCC failure                                   7.22e-03
    6     D1   C2 loss at maximum radius                     6.00e-03
    7     F2   servo runaway / hardover                      5.21e-03
    8     C2   parachute fails to deploy or inflate          5.00e-03

========================================================================================
7. RELIABILITY AND MISSION SUCCESS
========================================================================================
  Mission 7.25 h. Two top events: LOSS OF AIRCRAFT and MISSION
  ABORT. The tree is a flat OR of the cut sets below, each one an AND of
  a failure and the condition that makes it unrecoverable. Redundant pairs
  use a beta-factor common-cause model with beta = 0.10, because a
  pure p^2 on two identical COTS channels is the classic way to publish a
  reliability that no fleet ever demonstrates.

  ASSUMPTIONS INSIDE THE TREE, NAMED
    common-cause beta on identical channels               0.10
    share of hinge failures on a non-redundant axis       0.50
    share of servo jams that are unrecoverable            0.25
    runaway-servo monitor coverage                        0.90
    air-data losses not saved by GNSS groundspeed         0.30
    GNSS denials that become loss of aircraft             0.10
    exposure: fraction of the mission beyond glide of a recovery area  0.762

  LOSS OF AIRCRAFT
    cut set                                                        P    share
    engine-out beyond glide of a recovery area             9.879e-03    36.7%
    parachute fails to deploy or inflate                   5.000e-03    18.6%
    GNSS denial ending in loss of aircraft                 5.000e-03    18.6%
    servo jam, unrecoverable axis                          3.242e-03    12.1%
    alternator failure beyond battery reach                1.104e-03     4.1%
    air data lost and not covered by GNSS speed            5.433e-04     2.0%
    servo runaway not caught by the monitor                5.207e-04     1.9%
    reefing cutter no-fire                                 5.000e-04     1.9%
    both flight-control computers lost                     3.737e-04     1.4%
    hinge/horn failure on a non-redundant axis             2.900e-04     1.1%
    feeder open on a non-redundant segment                 2.174e-04     0.8%
    both servo-bus converters lost                         1.098e-04     0.4%
    alternator AND battery both failed                     7.295e-05     0.3%
    primary structure failure                              3.625e-05     0.1%
    EXACT UNION 1 - prod(1-p)                              2.661e-02
    rare-event sum (upper bound)                           2.689e-02   +1.05% vs exact

  MISSION ABORT
    cut set                                                        P    share
    video/payload downlink unavailable                     3.500e-01    75.0%
    GNSS denied, aircraft recovered                        4.500e-02     9.6%
    loss of aircraft (all cut sets above)                  2.661e-02     5.7%
    C2 loss at maximum radius                              2.000e-02     4.3%
    asymmetric salvo                                       7.984e-03     1.7%
    store hang-up                                          7.976e-03     1.7%
    partial power loss / early recovery                    5.784e-03     1.2%
    IMU disagreement forcing a revert                      2.896e-03     0.6%
    alternator failure (mission terminated even if recovered)   3.451e-04     0.1%
    EXACT UNION 1 - prod(1-p)                              4.225e-01
    rare-event sum (upper bound)                           4.666e-01   +10.43% vs exact

  P(loss of aircraft)   2.661e-02   = 1 in 38 sorties
  P(mission success)    0.577   = 57.7%

  TOP THREE DRIVERS OF LOSS OF AIRCRAFT, AND WHAT MOVES EACH
    1. engine-out beyond glide of a recovery area  (9.88e-03, 37% of the total)
       Nothing on the airframe. This is bought with MISSION PLANNING — 6 recovery
       areas at 42 km spacing takes the exposure to zero (recomputed below). After
       that, an engine endurance/dyno programme on the actual HFE at the actual
       altitude and fuel, because the 1-per-700-hour rate is a class figure and this
       installation has never run.
    2. parachute fails to deploy or inflate  (5.00e-03, 19% of the total)
       A drop-test programme at the recovery mass and the reefed deployment layer 2
       requires, enough repetitions to demonstrate the rate rather than assume it.
       This is the only cut set here whose probability is a published class figure
       for a device that has not been chosen yet.
    3. GNSS denial ending in loss of aircraft  (5.00e-03, 19% of the total)
       A terrain- or vision-referenced navigation aid, then a denied-environment
       flight test that measures the bounded error rather than the 2.2 min of
       inertial coasting section 5 computes.

  THE SAME TREE WITH 6 RECOVERY AREAS AT 42 km SPACING
    exposure 0.762 -> 0.000
    P(loss of aircraft) 2.661e-02 -> 1.581e-02   (-41%)
    P(mission success)  0.577 -> 0.583
    One planning rule is worth more than every piece of redundancy in this
    aircraft, and it costs nothing to implement. It is not written down in
    layers 1-2, and it is the single most valuable line in this module.

========================================================================================
8. SAFETY AND AIRWORTHINESS ACCOUNTING — systems against layer 2's basis
========================================================================================
  Basis: STANAG 4703 / AEP-83, as fixed in layer 2. Factors imported:
    SF_ULT 1.5, SF_COMPOSITE_ATT 1.5, SF_HINGE 4.45,
    N_LIMIT_MANOEUVRE 3.8, design limit 4.72 g, ultimate 7.07 g

  EQUIPMENT MOUNT LOADS at 7.07 g ultimate — the systems side of UL5.2/5.3
    item                        mass kg  ultimate N
    battery pack                  0.907          63
    PMU + regulators              0.220          15
    harness (distributed)         0.541          38
    RF mast cluster               1.220          85
    A 0.91 kg battery is a 63 N inertial load on its tray. That is not a
    velcro strap, and the tray is a primary attachment under SF_COMPOSITE_ATT 1.5
    if it is bonded — 94 N.

  QUANTITATIVE SAFETY OBJECTIVE
    ASSUMED objective (see the note in the source): 1e-03 catastrophic /flight hour
    computed, baseline (1 recovery area)  3.67e-03 /h  = 3.7x the objective — DOES NOT COMPLY
    computed, 6 recovery areas            2.18e-03 /h  = 2.2x — STILL DOES NOT COMPLY
    The gap is not closed by the planning rule alone. Section 7 says what
    else has to move, and in what order.

  COMPLIANCE MATRIX
    requirement                                         status            
    UL2.1  design speeds used for systems loads         ANALYSIS ONLY     
        means: hinge moments and actuator selection computed at Vd = 36.7 m/s
        (section 1)
    UL2.3  ultimate factor 1.5 on equipment attachments OPEN              
        means: mount loads at 7.07 g computed above; trays and brackets not yet
        drawn
    UL2.3  special factor 4.45 on control-surface hingesANALYSIS ONLY     
        means: hinge/horn ultimate loads computed in section 1; the servo is
        deliberately the weaker element
    UL2.3  composite-attachment factor 1.5              OPEN              
        means: applied above to the battery tray and mast bases if bonded
    UL5.2 / UL5.3  equipment survives the design load factorsOPEN              
        means: inertial loads computed at 7.07 g; no shaker or static test
    Electrical power adequate in every flight phase     DOES NOT COMPLY   
        means: COMPUTED in section 2: the terminal phase is short by 61 W on layer
        1's 250 W; requirement is a 384 W alternator
    Independent essential bus with battery backup       ANALYSIS ONLY     
        means: architecture in section 3; 171 Wh pack sized to 36 min of essential
        load
    Circuit protection on every feeder                  ANALYSIS ONLY     
        means: fuse ratings at 1.5x continuous, tabulated in section 3
    Wire sized for current, length and voltage drop     ANALYSIS ONLY     
        means: section 3, 3% steady and 10% transient, MIL-W-5088 bundled ampacity
    Initiator circuits deliver all-fire current         ANALYSIS ONLY     
        means: section 3: the recovery initiator feeder is sized by the firing
        transient, not by the monitoring current
    Inadvertent store release prevented by two independent eventsOPEN              
        means: safe/arm in series with a launch interlock (FMECA R2); logic not
        designed
    Flight termination / lost-link behaviour            OPEN              
        means: NOT DESIGNED. No flight-termination system exists anywhere in
        layers 1-3, and section 4 shows the aircraft operating 0 km beyond line of
        sight at the layer-1 radius
    Environmental qualification -30 to +55 C            OPEN              
        means: battery heater computed for the -30 C soak (section 2); nothing
        else qualified
    EMC / EMI, lightning, HIRF                          OPEN              
        means: NOT ADDRESSED in this module. A 130 W dorsal jammer sharing a mast
        cluster with the GNSS antenna is an EMC case, not a detail
    Software assurance level allocation                 OPEN              
        means: NOT ADDRESSED. The FMECA classes several flight-control functions
        Catastrophic, which is what drives the level
    Recovery system reliability demonstrated            OPEN              
        means: FMECA C2 carries a class figure of 5e-03 per deployment; layer 2
        requires a reefed canopy that has not been designed
    Aeroservoelastic stability                          OPEN              
        means: section 5: first wing bending 11.47 Hz (flutter's FE beam model)
        sits inside the 14.6 Hz control bandwidth; notch or bandwidth limit
        required
    Quantitative safety objective                       DOES NOT COMPLY   
        means: fault tree in section 7: 3.7e-03 /h baseline, 2.2e-03 /h with the
        planning rule

    18 requirements: 6 analysis only, 10 open, 2 do not comply. NONE is
    'complied' — no systems test of any kind has been run on this aircraft,
    and analysis is not compliance.

========================================================================================
UPSTREAM FINDING — defects in layers 1 and 2, reported not patched
========================================================================================

  [U1] fischer26m_pd.py, performance_report(), 'ELECTRICAL' block (~line 587)
       The three-item load list (75 + 74 + 12 = 161 W) and the 133 W surge are
       decimal literals inside a print statement. Nothing downstream can import
       them, and both halves of the comparison are wrong:
         load    161 W asserted   vs 278 W computed in the terminal phase
         supply  250 W assumed constant vs 157-250 W across the phases
       CORRECTED: the alternator requirement is 384 W at 6500 rpm, not 250 W.

  [U2] fischer26m_pd.py, performance_report(), 'RANGE' block (~line 555)
       The Breguet range charges the crankshaft for propeller power only. The
       electrical load is made by the same engine and does not appear.
         published radius   294.0 km
         with 345 W of alternator shaft load    237.3 km   (-19.3%)
       CORRECTED: design radius 237 km. This is the largest
       single correction this module makes to a published layer-1 figure.

  [U3] fischer26m_sd.py, separation(), line 707:  depth = 0.18
       Layer 1 DEFINES the recess depth from the store it defines:
         pd.RECESS_DEPTH = STORE_BURY x STORE_H = 0.60 x 0.17 = 0.102 m
       and layer 1's own docstring names 0.18 m as the DISCREDITED asserted
       value that the store definition replaced. Layer 2 then hardcodes it.
       Effect: the emergence fraction reaches 1.0 after 102 mm of drop, not
       180 mm — the store leaves the cavity 43% sooner, so local q, drag and the
       nose-down moment all rise earlier than section 8 of layer 2 reports.
       The tumble finding survives; its timing does not.
       CORRECTED: depth = pd.RECESS_DEPTH = 0.102 m.

  [U4] fischer26m_sd.py, line 336:  MIN_PLY = 0.25e-3  'typical prepreg'
       Line 161 sets MIN_PLY = MIN_PLY_WET (0.30 mm) because the operator's
       constraint rules out prepreg. Line 336 silently overwrites it with the
       prepreg value, and MIN_PLY ends up 0.30 mm at import time.
       Effect on the published ply count for a 3.01 mm cap:
         as printed, 10 plies at 0.30 mm
         as intended, 10 plies at 0.30 mm
       CORRECTED: delete line 336. The wet-layup ply is 0% thicker and the
       laminate is 0 plies fewer, which is a layup-schedule difference, not a
       rounding difference. Neither number is wrong on its own; the file
       contains both and prints the one it argued against.

  None of these files has been modified by this module.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * Ch_alpha -0.25 /rad, Ch_delta -0.45 /rad
      ASSUMED middles of the DATCOM/Roskam band for a plain unsealed flap. Every
      actuator in section 1 scales linearly with Ch_delta; a sealed, balanced hinge
      halves them. Needs a hinge-moment measurement or a panel-method run.
  * servo class figures (torque, stall current, speed)
      published CLASS figures for HV digital servos, not a selected part. The load
      table's servo line and the harness gauge both follow from them.
  * servo deflection amplitude and activity fraction per phase
      ASSUMED — no autopilot exists to measure them. The load table is linear in both,
      and they are printed in the source so the sensitivity is visible.
  * ECU + ignition + air-assist 40 W
      ASSUMED. The air-assisted direct-injection compressor dominates and is specific
      to the chosen HFE; the manufacturer's installation data would replace it. It is
      the largest single item on the essential bus.
  * alternator output proportional to rpm, ALT_ETA 0.55
      ASSUMED PM-alternator behaviour and chain efficiency. The derate is the
      mechanism behind the phase shortfall, so it deserves a bench test.
  * EW payload 130 W at 50% duty
      layer 1's performance_report names a 133 W dorsal jammer surge; the duty cycle
      is ASSUMED. There is no EW payload specification anywhere.
  * cell 3.4 Ah / 50 mOhm / 48 g, pack overhead 1.35, DoD 0.80
      class figures for a high-energy 18650. The sag check in section 3 is the part
      most sensitive to the internal resistance.
  * antenna gains 2 dBi airborne omni / 6 dBi patch, 15 and 24 dBi ground
      ASSUMED installed gains. Installed patterns on a composite airframe with a mast
      cluster need a range measurement; the 4 dB blockage term in the fade margin is
      standing in for that measurement.
  * fade margin 10 dB, built from four named parts
      each part ASSUMED. The airframe-blockage term is the one that a pattern
      measurement would replace with a real number.
  * rain rate 25 mm/h, ITU-R P.838 coefficients at 1.35 and 5.8 GHz
      cited method, ASSUMED rain rate. Only the C-band link is sensitive to it.
  * moments of inertia Ixx/Iyy/Izz
      COMPUTED from layer 1's mass items, but layer 1 gives x-arms only, so the
      vertical spread is an ASSUMED 0.10 m rms. Ixx sets the roll mode, which sets the
      actuator bandwidth and hence the aeroservoelastic finding.
  * first wing bending frequency
      NOT ASSUMED AND NOT THIS MODULE'S ANY MORE. It is IMPORTED from `flutter`'s FE
      beam model, which owns wing modal frequencies for this package. This module's
      own uniform-beam estimate is retained and printed beside it only to show the
      size and sign of the error a span-average EI makes. Both are analysis; a GVT is
      the only honest source and section 5 states it as the requirement.
  * MIL-F-8785C handling bands applied to a UAS
      used as a yardstick only; STANAG 4703 does not impose them.
  * failure rates in the FMECA
      order-of-magnitude estimates in the MIL-HDBK-217F / NPRD tradition plus
      published small-UAS field losses. Each row names its own basis. They are not
      demonstrated reliability and no number in section 7 should be quoted as one.
  * fault-tree conditional factors (beta 0.10, jam 0.25, coverage 0.90, air-data 0.30, nav 0.10)
      ASSUMED. They are printed in section 7 precisely so that a reviewer can move
      them and watch the answer move.
  * quantitative safety objective 1e-3 catastrophic per flight hour
      ASSUMED. STANAG 4703 tailors the objective to MTOW and overflown population and
      layer 2 does not carry a number; without one the fault tree has nothing to be
      compared against.
  * navigation requirement 100 m at release
      ASSUMED pending a store specification. It is the number that makes the
      GNSS-denied drift budget mean anything.

========================================================================================
NOT IN THIS MODULE — what a systems CDR still needs
========================================================================================
  - wiring diagrams, connector schedule, separation and shielding scheme
  - EMC/EMI, lightning and HIRF analysis and test — with a dorsal jammer sharing a
    mast with the GNSS antenna this is not optional
  - software assurance level allocation and a system safety assessment to the
    standard's process, not just its numbers
  - a flight-termination system, which does not exist in any layer
  - environmental qualification of every box across layer 1's -30 to +55 C range, plus
    vibration to the engine's order
  - measured installed antenna patterns, which is what the 4 dB blockage term in the
    fade margin is standing in for
  - an alternator bench test: the rpm derate is the mechanism behind the phase
    shortfall and it is currently an assumption
  - actuator life test at the computed hinge moments — servo jam is the largest
    flight-control cut set in the fault tree
  - a parachute drop-test programme and a terrain- or vision-referenced navigation
    aid, which are the second and third drivers of loss of aircraft
  - a dedicated dynamics module: the RIGID-BODY modes in section 5 are still this
    module's own estimates, and the aeroservoelastic finding depends on them through
    the roll subsidence that sets the bandwidth. The STRUCTURAL half of that finding
    is no longer open: the first wing bending frequency is `flutter`'s FE value,
    imported

selfcheck: PASS
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
