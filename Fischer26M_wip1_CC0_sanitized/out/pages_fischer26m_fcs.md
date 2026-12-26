<a id="fischer26m-fcs"></a>
<!-- page: /chapters/fischer26m-flight-control.html | slug: fischer26m-flight-control -->

```yaml
id: "F.M-FCS"
title: Fischer 26-M — Flight Control Laws and Aeroservoelastic Closure
cluster: FISCHER26
source: /chapters/fischer26m-flight-control.html
depends_on: ["F.M-DYN", "F.M-SYS", "F.M-FLT", "F.M-SD", "F.M-PD"]
related: ["F.M-SD", "F.M-REC", "F.BM"]
influences: ["F.M-DYN", "F.M-SYS"]
status: reference
trl: 2
```

## Fischer 26-M — Flight Control Laws and Aeroservoelastic Closure

*Source page:* `/chapters/fischer26m-flight-control.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-FCS

*Summary:* Inner pitch, roll and yaw loops designed on `dyn`'s own state matrices with the actuator, the sensor and the computer delay inside every loop; gain and phase margins and closed-loop eigenvalues at all 15 points of `dyn`'s CG-and-load-out sweep; the wing-bending mode `sys` flagged put into the loop and priced; outer altitude, airspeed and heading holds with L1 guidance; envelope protection, hardover, sensor, GNSS and link failure behaviour; the flight-termination logic that existed in no layer; and a verification plan with numbers. Computed by `fischer26m_fcs.py`; this page is generated from it.

> **KEY TAKEAWAY:** After the layer 1–2 re-baseline the pitch attitude loop still closes at **45° / 6 dB** at every one of the 15 points — but the *feasible* attitude gain no longer reaches zero: with the loop open the rate law alone is 4.20° short, so a small K_θ is illegal and a large one is legal, and a gain search seeded at zero reports "no gain works" on an aircraft that has one. The short-period damping target is now **selected** (0.7747, against the nominal 0.80) by the one criterion that discriminates — whether rate damping alone remains a *compliant* reversion mode — not by the normal-state margin, which every target in [0.55, 0.85] meets identically. The augmented aircraft is **Level 1 on every lower handling-qualities bound at every point** — 4 points that were Level 2 bare on the spiral are Level 1 augmented, and the roll-attitude loop does not merely stabilise the spiral, it **merges it with the roll subsidence** so the divergent root ceases to exist. But two published requirements turn out to be **incompatible**: `dyn`'s DYN-R2 asks for a pitch loop at **36.2 rad/s**, which is *exactly the bandwidth `dyn` sized the servo to*, and a loop cannot cross over at its own actuator's bandwidth. With that servo the largest pitch crossover that holds 6 dB / 45° is **12.09 rad/s**; meeting DYN-R2 is **not reachable by any actuator at all**: with the servo removed entirely the loop still tops out at **34.63 rad/s**, because the 11.91 ms of pure sensor and computer lag alone spends 25° of the 135° the requirement leaves — and with the structural notch fitted, **no actuator of any bandwidth meets it at all**. The coupling `sys` found is real but attached to the **wrong loop**: `sys` derived a 14.6 Hz roll bandwidth from a 5× rule applied to the *roll subsidence*, a stable fast mode that needs no augmentation. The requirement that actually exists is DYN-R1 at 0.46 rad/s, met with a factor 14 of margin.

### 1. What this closes

`dyn` wrote three numbered augmentation requirements and stopped — *"there is no autopilot in here — no gains, no notches, no sensor model, no actuator nonlinearity"*. `sys` found first wing bending at **11.47 Hz** sitting inside the **14.6 Hz** control bandwidth its own loop-rate rule demanded and logged it OPEN. This module designs the loops, closes them on the same matrices, and reports what the real hardware costs.

The plant is `dyn`'s, verbatim: 3 flight conditions × 5 load-outs = 15 linear models. The input columns `dyn` never built come from `dyn.control_power()`; the elevator **lift** derivative is `dyn`'s own Cm_de divided by the tail arm in MAC, `CL_de = 0.25435` /rad, which agrees with the direct form to 6e-17 — so the elevator column carries **no independent assumption at all**.

### 2. The hardware is inside every loop, before any gain is chosen

| | Value | Source |
|---|---|---|
| Actuator bandwidth ω_a | 36.23 rad/s (5.77 Hz) | `dyn`'s own servo sizing criterion |
| Actuator damping ζ_a | 0.70 | ASSUMED, band 0.5–0.9 |
| Surface rate limit, elevator | 150 °/s | `sys` servo class through `dyn`'s linkage |
| Inner-loop rate | 263 Hz | `sys`'s derived minimum |
| Transport lag | 9.49 ms | 0.5 ZOH + 1.0 compute + 1.0 sensor frames |
| IMU output low-pass | 65.9 Hz | ASSUMED at f_s/4 |

Those three in series cost **115° of phase at ω_a** before the airframe has spent anything. That single line is the whole of section 5b.

### 3. Inner loops — how each gain was obtained

* **Pitch rate gain** by *closed-form pole placement*: the closed-loop trace and determinant of the reduced [w, q] model are both affine in Kq, so ζ = −T/(2√Δ) at the target gives a quadratic. Kq = 0.1613 rad elevator per rad/s, placing ζ_sp at 0.7747 (ω_sp 5.18 → 6.07 rad/s).
* **The damping target is selected, not inherited.** The layer 1–2 re-baseline moved this loop, so ζ_sp is re-derived by a rule fixed before the numbers: *the largest target not exceeding the nominal 0.80 for which both the normal state and the attitude-loop-open degraded state meet MIL-F-9490D at every point*. It selects **0.7747**, and the search is printed in section 3b-iii. The normal-state margin does **not** choose it — every target in [0.55, 0.85] closes the attitude loop at exactly 45°, because the margin is what the shaping solves for.
* **Attitude gains** by *classical loop shaping*: the largest gain meeting **both** MIL-F-9490D normal-state margins, found by bisection on the exact margin over 1441 frequency points. K_θ = 2.0154, K_φ = 2.0187.
* **The feasible attitude gain no longer contains zero.** With the attitude loop open, the rate loop alone crosses unity at 0.385 rad/s — between the phugoid and the short period — with PM 40.80°, 4.20° short. A *small* K_θ is therefore illegal and a *large* one is legal: the feasible set is the interval **[0.0056, 2.0154]**, a ratio of 358:1. A bisection seeded at zero gain reports "no gain works" on a set shaped like that, which is exactly what it did; the shaping search now *locates* its bracket by a 41-point logarithmic scan first. Nothing about the airframe, the target, the filters or the inputs was changed to recover the 45°.
* **Yaw damper** by scalar search on the *exact closed-loop eigenvalues* with a 4.0 s washout: ζ_dr 0.191 → 0.488 at Kr = 2.0988; the binding constraint is the **margin (damping target unreachable)**.
* **The roll rate loop is deliberately not closed.** Bare roll subsidence is τ = 55 ms — faster than this actuator can follow. Halving it needs Kp = 0.246, which raises loop gain at the wing frequency for no handling benefit. An unplanned consequence: an undetected roll-rate gyro bias then produces **no** steady bank error at all.

**One gain set does not cover the envelope.** Flown unchanged at all 15 points the design-point gains fall short of 45° of phase margin. Scheduling on dynamic pressure — the textbook fix — buys almost nothing, because the margin is eaten by the **load-out and CG spread, not by speed**. What closes it is a common scale-back of λ = **0.7683**, a 23% cut in inner-loop gain paid to avoid a gain schedule. A full 15-entry schedule would buy about 9% more bandwidth and would not change any conclusion below.

**The yaw damper is a separate loop and needs its own scale-back.** Shaped to exactly 45° at the design point, it is illegal wherever dynamic pressure is higher: flown unchanged it falls to PM **21.0°** and GM 2.97 dB at VCmax, 2S/fw — deficits of 24.0° and 3.03 dB. Unlike pitch and roll this one *is* a dynamic-pressure effect, and the rudder loop carries no attitude path to lift it. Its own factor λ_r = **0.6521** (Kr 2.0988 → 1.3686) closes it at every point. The cost is dutch-roll damping the margins were never going to allow anyway — section 3d already reports the ζ_dr = 0.50 target as unreachable inside them.

**The degraded mode is part of the design.** Section 4c breaks the same loop at the same point with K_θ = 0 — the law the aircraft is left with when the attitude *reference* is lost. At the adopted Kq = 0.1240 the worst rate-only margin over the sweep is **45.01°**, so rate damping alone is a *compliant* reversion mode. At the nominal ζ_sp = 0.80 it would not have been: 42.09° worst, 2.91° short. That is the one thing the damping target was moved for, and **FCS-R3** records the rate-gain ceiling so a later revision cannot delete the reversion mode by turning the gain back up.

### 4. Margins and handling qualities across `dyn`'s sweep

| | Pitch | Roll | Yaw |
|---|---|---|---|
| Worst gain margin | 14.07 dB | 8.98 dB | 6.69 dB |
| Worst phase margin | 45.0° | 48.6° | 45.0° |
| Crossover range | 4.28–8.11 rad/s | 4.64–7.90 rad/s | — |

All 15 points are closed-loop stable in both axes with the actuator, the sensor and the computer delay in the model; the slowest closed-loop root anywhere is -0.1242 1/s.

Handling qualities are graded with **`dyn`'s own MIL-F-8785C graders**, called on closed-loop roots identified by continuation from zero loop gain rather than by inspection. Bare: **5 of 15** points worse than Level 1, all on the spiral. Augmented: **0 of 15** worse than Level 1 counting the lower bounds — that is, **none**. 15 points are graded Level 2 solely because the closed-loop CAP exceeds MIL-F-8785C's Level 1 **ceiling** of 3.60 (worst 7.90). That bound protects a human from an aircraft that is too crisp. There is no human, and `dyn`'s own honest label says so.

### 5. The wing in the loop — and the requirement pair that does not close

Two independent models of the same wing disagree by **0%**: `flutter`'s 20-element FEM gives 11.47 Hz, `sys`'s closed-form beam gives 11.47 Hz. This module designs against the **lower**, 11.47 Hz = 72.0 rad/s.

What decides the coupling is not the frequency but **γ = |G_struct(jω_s)| / |G_rigid(jω_s)|** — how big the mode looks to the gyro when the surface drives it. `flutter`'s wing is built in at the root, so it has no fuselage for the gyro and **cannot supply γ**; it is assumed here with a band and the answer is reported as a function of it. At the adopted bandwidth the rigid loop is -36.7 dB down (pitch) and -41.9 dB down (roll) at 11.47 Hz, so at γ = 10 the structural gain margins are **15.9 dB** and **21.1 dB** against a MIL-F-9490D requirement of 8 dB. The margin is only lost at **γ ≈ 26** — a resonance 28 dB above the rigid response, which is not what layer 2's crippling-driven spar is. **At the bandwidth this aircraft can achieve, the wing mode does not close the loop.**

A notch is designed and fitted anyway: 11.47 Hz, -26.0 dB deep, 13.8 Hz wide so it covers both published estimates of f₁. It costs 14% of the *available* pitch bandwidth (12.09 → 10.36 rad/s) and none of the *used* bandwidth (6.26 rad/s), so it is free. Its use is conditional on the ground frequency sweep FCS-H2.

**FCS-F1 — DYN-R2 and the structural protection are incompatible.**

| | |
|---|---|
| DYN-R2 pitch loop requirement | 36.2 rad/s (5.77 Hz) |
| `dyn`'s sized servo bandwidth | 36.2 rad/s — *the same number, same rule* |
| Max pitch crossover with that servo | 12.09 rad/s |
| Actuator needed for DYN-R2, no notch | NONE EXISTS — with the servo removed entirely the loop still tops out at 34.63 rad/s; the binding item is the sensor and computer lag, not the actuator |
| Actuator needed for DYN-R2 **with** the notch | **none exists** |

The notch alone costs 37° at 36.2 rad/s and the computer delay another 20°; there is no phase left to pay with. DYN-R2 is the requirement that is wrong: its stated purpose — *"or it will chase the short period instead of damping it"* — is a correct concern about the **rate** loop, which meets it, and not about the **attitude** loop, which needs to be slower than the short period and is. Replacement requirements FCS-R2a/b/c are stated in the listing.

### 6. Outer loops and guidance

Every outer loop is closed on the **closed-loop inner system in state space**, so the phase the inner loop spends is charged to the outer one rather than wished away.

| Loop | Crossover | PM | GM |
|---|---|---|---|
| Altitude (design point) | 2.09 rad/s | 103.0° | 6.00 dB |
| Heading | 2.20 rad/s | 141.3° | 7.88 dB |
| Airspeed (throttle) | 0.72 rad/s | 60.0° | — |

Separation achieved: inner pitch 6.26 → altitude 2.09 rad/s (ratio 3.0); inner roll 6.60 → heading 2.20 (ratio 3.0).

Navigation is the **L1 nonlinear law** (Park, Deyst & How, AIAA GNC 2004). Its linearisation gives ω_n = √2·V/L1 and **ζ = 0.707 exactly**, independent of speed, mass and gain — the damping is a property of the geometry, and only L1 is a choice. At cruise L1 = 51.7 m, ω_n = 0.733 rad/s, a 50 m cross-track offset settling in 7.7 s, with a commanded lateral acceleration of up to 27.8 m/s² (71° of bank) that **must** be clipped to the bank limit.

**The aircraft is alpha-limited, not g-limited, everywhere.** The load factor the wing can generate at CL_max (2.00 g at cruise) is below layer 2's structural limit (4.72 g) at every point in the sweep, so the g limiter never fires and the alpha limiter always does. At 45° of bank the turn radius is 73 m at 21.0 °/s, a 180° reversal in 8.6 s.

### 7. What the limiter cannot do, and what happens when things break

Layer 2's own UL5.3 gust of 15.2 m/s, with layer 2's own alleviation factor Kg = 0.636, is **20.7°** of angle of attack at cruise against an alpha margin of **6.7°**. The design gust *stalls* this aircraft before it loads it — which is what layer 2's V-n diagram already means when the gust line runs above the CL_max line, but it is a control-law fact: **no limiter can hold alpha below stall against an external gust.** The largest gust the margin survives is 4.93 m/s at cruise and 2.64 m/s at the recovery entry. At the catapult exit (20.1 m/s = 1.2 Vs, layer 1's rule) it is **2.25 m/s** — an operating restriction, FCS-L1, that appears in no layer.

| Failure | Number |
|---|---|
| Elevator hardover: time to full deflection | 0.167 s |
| … to the alpha limit | 0.280 s |
| … detection + servo power removal | 0.031 s (factor 8.9) |
| Aileron hardover: steady roll rate on half authority | 41 °/s |
| Rudder hardover: steady sideslip | 20.5° |
| Undetected 1.0 °/s gyro bias → steady pitch error | 0.08° |
| GNSS loss → `sys`'s 100 m requirement broken | 130 s |
| GNSS loss → 1 km drift | 359 s |

The aircraft has **one** elevator surface: a hardover cannot be opposed by the control law, only detected and de-powered, and the factor of 8.9 above is the whole safety case for it. The inner and outer loops use **no GNSS at all** — only the guidance does — so on denial the aircraft keeps flying and stops navigating, with store release inhibited at 130 s and the mission abandoned at 359 s.

**Flight termination, which `sys` says exists in no layer,** is designed here as seven independently sufficient conditions and one irreversible action: throttle to idle, surfaces neutral, recovery sequence fired. There is no destruct — the aircraft is recovered by parachute, so termination is the recovery system commanded early, and the initiator circuit already exists in `sys` section 3. Terminating instead of gliding is what bounds the footprint: the glide reach is 41.5 km, and `sys`'s own exposure analysis needs 6 cleared areas along the route to cover it.

### 8. Verification — numbers, not adjectives

The plan carries 7 simulation, 7 rig/ground and 8 flight items, each with an acceptance number. The two that matter most are the two things this module had to assume: **FCS-H4**, servo frequency response under load (≥ 36 rad/s, ≥ 150 °/s at the surface, free play ≤ 0.13°), and **FCS-H2**, the ground frequency sweep that measures γ (must come in below **26**, above which the notch is mandatory). The build-up flies the rate loops first, at launch — the highest-risk single event in the mission, flown minimally augmented — and the recovery entry last, at the lightest load-out, over a cleared area.

### 9. What this module changes upstream

1. **DYN-R2 is unmeetable and is replaced.** `dyn` derived both the pitch-loop bandwidth requirement and the servo bandwidth from the same 5× rule applied to the same mode, producing the same number, 36.2 rad/s. A loop cannot cross over at its actuator's bandwidth.
2. **`sys`'s 14.6 Hz control bandwidth is derived from a mode that needs nothing.** The roll subsidence is stable and fast; the roll requirement that exists is DYN-R1 at 0.46 rad/s. `sys`'s aeroservoelastic finding is real but attached to the wrong loop — the coupling that matters is in pitch.
3. **Two numbers exist for first wing bending**, 11.47 Hz (`flutter` FEM) and 11.47 Hz (`sys` beam), and `sys`'s OPEN item is written against the less conservative one.
4. **`sys`'s 263 Hz loop rate is a margin, not a necessity.** The same ZOH rule applied to the achievable bandwidth (1.00 Hz) gives 18 Hz. It is kept — the margin is spent on the monitors — but `sys` sizes the harness, converter and battery from it.

### 10. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_fcs.py` and re-runnable. The plant is `fischer26m_dyn`'s state matrices unmodified; the actuator, IMU class, loop rate and structural frequencies are `dyn`, `sys` and `flutter`'s. Methods are classical: closed-form pole placement, Bode loop shaping against MIL-F-9490D, Householder-plus-shifted-QR eigenvalues written in this file, L1 guidance. **Every loop is closed on a LINEAR model at a trim point** — there is no 6-DOF simulation, no fuselage/fin/tail structural model anywhere in layers 1–3, and the aeroservoelastic gain γ is assumed with a band and a ground test to measure it. No 26-M has been built or flown, and no control law here has been run on hardware.

<details>
<summary>Full calculator output</summary>

```
========================================================================================
FISCHER 26-M — FLIGHT CONTROL LAWS, AEROSERVOELASTIC CLOSURE,
VERIFICATION PLAN            (layer 3, module `fcs`)
========================================================================================
  Plant: fischer26m_dyn's state matrices at 15 points (3 conditions x
  5 load-outs). Actuator: dyn's sized servo. Loop rate,
  IMU class and structural frequency: fischer26m_sys and
  fischer26m_flutter. Nothing on this page redefines any of them.
  MTOW 52.22 kg, S 2.500 m^2, b 5.00 m, MAC 0.514 m,
  V_cruise 26.8 m/s, V_D 36.7 m/s, CL_max 1.197.

========================================================================================
1. THE PLANT AND THE CONTROL COLUMNS dyn NEVER BUILT
========================================================================================
  dyn builds A for [u,w,q,theta] and [beta,p,r,phi]. The input columns
  come from dyn.control_power() and dyn.cm_de(); the elevator LIFT
  derivative is dyn's own Cm_de divided by the tail arm in MAC, so the
  elevator column carries no independent assumption:
    CL_de = -Cm_de * MAC / l_t = +0.25435 /rad
    direct form a_t eta_t (S_h/S) tau = +0.25435 /rad   (identical to 5.6e-17)

  condition      load        M_de     Z_de     L_da     N_da     N_dr     L_dr     Y_dr
  cruise         4S/ff     -20.84    -3.98    73.34   -1.004    -7.20     3.49    2.603
  cruise         4S/hf     -20.89    -4.16    73.41   -0.827    -7.18     3.48    2.723
  VCmax          4S/ff     -31.55    -6.03   111.31    1.017   -10.90     5.29    3.942
  VCmax          0S/res    -34.98    -9.20   117.13    2.015   -11.16     4.76    6.016
  recovery entry 0S/res    -13.39    -3.52    44.67   -1.313    -4.27     1.82    2.303
  units 1/s^2 per rad of surface (moment rows), m/s^2 per rad (force).

========================================================================================
2. THE HARDWARE INSIDE THE LOOP — actuator, sensor, computer
========================================================================================
  Every margin in this file is quoted with all three of these in the loop.
  None of the numbers below is new: the servo bandwidth is dyn's own sizing
  criterion, the slew rate is sys's servo class through dyn's linkage, and
  the loop rate is sys's derived minimum.

  ACTUATOR (second-order position loop)
    bandwidth        w_a =    36.23 rad/s  (5.77 Hz)  = dyn BW_FACTOR 5 x fastest mode
    damping        zeta_a =     0.70       ASSUMED, band 0.5-0.9
    phase at w_a           =    -90.0 deg     (exact for any second-order lag)
    rate limit, elevator     150 deg/s at the surface  (travel +-25 deg)
    rate limit, aileron      120 deg/s at the surface  (travel +-20 deg)
    rate limit, rudder       150 deg/s at the surface  (travel +-25 deg)

  SENSOR (IMU)
    output low-pass        =     65.9 Hz      ASSUMED at f_s/4; tau 2.42 ms
    gyro bias              =     1.00 deg/h   sys's class figure
    gyro ARW               =     0.15 deg/rt-h ASSUMED for the class
    accel bias             =     1.00 mg      sys's class figure

  FLIGHT COMPUTER
    inner-loop rate        =    263.4 Hz      sys's derived minimum
    frame time             =     3.80 ms
    transport lag  0.5 ZOH + 1.0 compute + 1.0 sensor = 9.49 ms
    phase cost of that lag at 1 / 5 / 10 Hz: 3.4 / 17.1 / 34.2 deg

  THE THREE IN SERIES — phase they cost before any gain is chosen
       w rad/s    f Hz    |H| dB   phase deg
          1.00    0.16      0.00        -2.9
          5.00    0.80      0.00       -14.6
         10.00    1.59     -0.01       -29.5
         20.00    3.18     -0.35       -61.7
         36.23    5.77     -2.96      -114.7   <- w_a
         50.00    7.96     -6.64      -149.2
        100.00   15.92    -17.93       142.4

========================================================================================
3. INNER LOOPS — pitch, roll, yaw
========================================================================================
  DESIGN POINT: cruise, full stores, half fuel, V 26.8 m/s, CG 30.5% MAC.
  Gains are designed ONCE, here, and then flown at every one of the
  15 points of dyn's sweep without rescheduling. A gain schedule can
  hide a bad design; the first question is whether one set covers the
  envelope, and section 4 answers it with margins, not with adjectives.

  SIGN CONVENTION: elevator NOSE-UP positive, rudder NOSE-RIGHT positive,
  aileron as dyn defines it. Every gain below is therefore POSITIVE.

  (a) PITCH RATE GAIN — closed-form pole placement, no search
      Reduced model [w, q]; closed-loop trace T and determinant D are
      both affine in Kq, so zeta = -T/(2 sqrt D) at the target gives a
      quadratic in Kq. Root taken: smallest |Kq| with T<0 and D>0.
      target zeta_sp             0.775
      Kq                        0.1613 rad elevator per rad/s of pitch rate
      bare      w_sp  5.182 rad/s  zeta  0.586  CAP  3.146
      rate-augmented w_sp  6.066 rad/s  zeta  0.775  CAP  4.312
      MIL-F-8785C Cat B Level 1 CAP ceiling 3.60: reached at zeta_sp = 0.665.
      Damping the short period past 0.67 therefore trades a LOWER-bound
      Level 1 for an UPPER-bound Level 2. dyn's own honest label applies:
      the CAP ceiling is a PILOT-OPINION bound protecting a human from an
      abrupt aircraft. There is no human. It is reported, not chased.

  (b) PITCH ATTITUDE GAIN — classical loop shaping, exact margins
      Largest K_theta meeting BOTH MIL-F-9490D normal-state margins
      (GM >= 6 dB, PM >= 45 deg) with the actuator, the sensor
      and the computer delay of section 2 in the loop. Found by bisection
      on the exact margin — 1441 frequency points, no tuning.
      K_theta                   2.0154 rad elevator per rad of pitch error
      gain crossover             7.375 rad/s  (1.17 Hz)
      phase margin                45.0 deg
      gain margin                15.52 dB at 22.17 rad/s
      *** DYN-R2 asks for a pitch loop at >= 36.2 rad/s.
      *** This loop crosses over at 7.38 rad/s — a factor 4.9 short.
      *** Section 5 shows why, and that it is not a gain that is missing.

      (b-i) THE FEASIBLE ATTITUDE GAIN NO LONGER REACHES ZERO
      With the attitude loop OPEN (K_theta -> 0) the rate loop alone
      has PM 40.80 deg at 0.385 rad/s — a deficit of 4.20 deg
      against MIL-F-9490D. The crossing that binds is the LOW-frequency
      one, where |K_q q/delta_e| first reaches unity between the phugoid
      and the short period; the attitude path is what lifts the loop gain
      through that region, so a SMALL K_theta is illegal and a LARGE one
      is legal. The feasible set in K_theta is an INTERVAL THAT EXCLUDES
      ZERO:
        K_theta_min   0.0056   (below it the low-frequency crossing
                                 fails the phase margin)
        K_theta_max   2.0154   (above it the crossover runs into
                                 the actuator and the delay)
        ratio            358 : 1
      A bisection seeded at zero gain reports 'no gain works' on a
      feasible set shaped like this. shape_gain() therefore LOCATES the
      bracket by a 41-point logarithmic scan before it refines it, and
      that — not a change of target, a filter or an input — is what
      recovers the 45 deg margin at the re-baselined design point.
      CONSEQUENCE, and it is a real one: AT THIS GAIN the pitch attitude
      loop is LOAD-BEARING for the margin, not merely for the handling —
      opening it does not leave a compliant rate SAS behind. Whether that
      is still true of the gains finally ADOPTED is a different question,
      because the envelope scale-back of section 4 cuts Kq as well; 4c
      answers it at the adopted gain, over the whole envelope, and (b-iii)
      below is where the answer is turned into a design decision.

      (b-ii) WAS zeta_sp = 0.80 THE RIGHT TARGET? — swept, not assumed
      The re-baseline moved this loop, so the pole placement is re-asked
      by computation. For each target: the rate gain it needs, the margin
      the RATE LOOP ALONE then has, and the attitude loop shapeable on it.
       zeta_t       Kq    CAP  PM rate-only   K_theta     PM     GM    w_gc
        0.550   0.0000  3.134             -    1.2951   45.0    8.7    5.15
        0.600   0.0118  3.220             -    1.3450   45.0    9.7    5.31
        0.650   0.0514  3.509             -    1.5178   45.0   13.7    5.84
        0.700   0.0936  3.817         54.95    1.7076   45.0   16.2    6.43
        0.750   0.1383  4.143         43.78    1.9111   45.0   16.0    7.05
        0.775   0.1613  4.311         40.81    2.0152   45.0   15.5    7.37  <- ADOPTED
        0.800   0.1856  4.488         38.60    2.1229   45.0   14.9    7.72  <- nominal
        0.850   0.2355  4.853         35.78    2.3353   45.0   13.7    8.43
      READ IT THIS WAY. Every target in the table closes the attitude
      loop at exactly 45 deg — the margin is what the shaping SOLVES FOR,
      so the margin cannot distinguish the targets and no target 'fixes'
      it. What the targets actually trade is BANDWIDTH against the RATE
      loop's own margin, and the two go opposite ways: crossover rises
      with the target (5.15 to 8.43 rad/s across the table) while the
      rate-only margin falls (55.0 to 35.8 deg over the rows where the
      rate loop reaches unity gain at all).
      SO: LOWERING THE TARGET RECOVERS NOTHING THAT WAS LOST TO IT. At
      the nominal 0.80 the shaped loop already holds 45 deg with 7.72 rad/s of
      crossover; every lower target holds the same 45 deg with less.
      The 45 deg was never lost to the pole placement — it was lost to a
      search that started at a gain the aircraft may no longer use (b-i).
      NO NORMAL-STATE CRITERION IN THIS FILE DISCRIMINATES BETWEEN THE
      TARGETS in [0.55, 0.85]. For scale, the largest target this file's
      OWN FCS-R2b upper bound would permit here (crossover <= 2 w_sp =
      10.36 rad/s, so the attitude loop never has to invert the airframe)
      is zeta_sp = 0.850 at 8.43 rad/s. The nominal 0.80 is not at a limit
      in either direction, and the phase margin cannot be used to choose.

      (b-iii) WHAT DOES CHOOSE THE TARGET: THE DEGRADED MODE
      The column that is NOT flat in the table above is 'PM rate-only'.
      It is the margin of the loop the aircraft is left with when the
      attitude REFERENCE is lost and the elevator law reverts to rate
      damping — the same 6 dB / 45 deg specification, applied to a mode
      every autopilot of this class has. RULE APPLIED, and it was stated
      in select_zeta_target() before any of these numbers existed:
        adopt the LARGEST target not exceeding the nominal 0.80 for which
        BOTH the normal state AND the attitude-loop-open degraded state
        meet MIL-F-9490D at every one of the 15 points, with the
        finally adopted (envelope-scaled) gains.
      THE SEARCH, iteration by iteration:
          zeta_t   lambda  Kq adopted   K_theta   worst degraded PM
          0.8000   0.7820      0.1451    1.6600         42.09 deg  SHORT
          0.7718   0.7665      0.1215    1.5352         45.42 deg  OK
          0.7752   0.7685      0.1243    1.5504         44.95 deg  SHORT
          0.7747   0.7683      0.1240    1.5483         45.01 deg  OK
      BINDS: degraded-mode margin (section 4c).
      ADOPTED zeta_sp = 0.7747, against the nominal 0.80.
      WHAT IT COSTS: attitude-loop crossover at this point falls from
      7.72 to 7.37 rad/s, i.e. 4%. That is bandwidth this
      aircraft demonstrably does not use: section 5 shows the notch
      permits more than the loop takes, and section 5b shows the
      requirement that wanted more (DYN-R2) cannot be met by ANY
      actuator. Paying unusable bandwidth for a legal failure mode is
      the trade, and it is taken with the numbers on the page.
      WHAT IT DOES NOT DO: it does not fix the normal-state margin.
      The normal state already holds 45 deg at 0.80 — see the table — so
      no margin in this file was made green by moving this target.

  (c) ROLL — the rate loop is DELIBERATELY NOT CLOSED
      Bare roll subsidence tau = 55 ms (18.1 rad/s), already faster
      than anything this actuator can follow. Placing it at half that
      (28 ms) needs Kp = 0.246, which raises the loop
      gain at the wing-bending frequency for no handling benefit at all.
      ADOPTED Kp = 0.000. Section 5 prices the alternative.
      K_phi                     2.0187 rad aileron per rad of bank error
      gain crossover             8.051 rad/s  (1.28 Hz)
      phase margin                45.0 deg
      gain margin                 8.39 dB at 16.15 rad/s
      DYN-R1 asks for >= 0.46 rad/s of roll-attitude bandwidth to
      cover the worst spiral divergence (+0.0458 1/s). This loop gives
      8.05 rad/s — a factor 18 of margin. DYN-R1 CLOSES.

  (d) YAW DAMPER — washout, gain by search on the exact eigenvalues
      washout time constant       4.00 s   (ASSUMED; it must be
      long against the dutch roll and short against a steady turn)
      target zeta_dr             0.500
      bare zeta_dr               0.191
      Kr for the target           none rad rudder per rad/s of yaw rate
      Kr the margins allow      2.0988
      ADOPTED Kr                2.0988  (binds: margin (damping target unreachable))
      achieved zeta_dr           0.488
      PM 45.0 deg, GM 6.74 dB at 28.76 rad/s, crossover 16.00 rad/s
      Like every gain above this is the DESIGN-POINT value, shaped to
      exactly 45 deg HERE. Section 4 flies it at the other fourteen
      points, finds it does not cover them, and adopts its own common
      scale-back — the damper is a separate loop on a separate surface,
      so it gets a separate factor rather than the elevator's.

========================================================================================
4. THE ENVELOPE: EVERY CG AND LOAD-OUT, ONE GAIN SET
========================================================================================
  Margins are computed with the actuator, the sensor and the computer
  delay in the loop at every point. Handling qualities are graded with
  dyn's OWN MIL-F-8785C graders, called on the tracked closed-loop roots,
  so 'Level 1 augmented' means exactly what 'Level 2 bare' meant in dyn.

  THE DESIGN-POINT GAINS DO NOT COVER THE ENVELOPE
    Flown unchanged at all 15 points, the design-point gains fall to
    PM 38.5 deg at VCmax, 4S/hf — short of the 45 deg requirement.
    Scheduling on dynamic pressure, the textbook fix, buys almost
    nothing here: the margin is eaten by the LOAD-OUT AND CG spread, not
    by speed. What closes it is a common scale-back of the inner gains:
      adopted scale factor lambda = 0.7683
      K_theta 2.0154 -> 1.5483, K_phi 2.0187 -> 1.5509, Kq 0.1613 -> 0.1240
    That is a 23% cut in inner-loop gain paid to avoid a gain
    schedule. Section 4b prices the schedule.

  AND THE SAME IS TRUE OF THE YAW DAMPER, WHICH IS A SEPARATE LOOP
    The damper of section 3d is shaped to exactly 45 deg at the design
    point, so it is legal there and illegal wherever the dynamic
    pressure is higher. Flown unchanged it falls to PM 21.0 deg and GM
    2.97 dB at VCmax, 2S/fw — a deficit of 24.0 deg and 3.03 dB. Unlike
    pitch and roll this one IS a dynamic-pressure effect: it appears
    only at V_Cmax, and the rudder loop carries no attitude path to
    lift it. Its own common scale-back closes it:
      adopted yaw scale factor lambda_r = 0.6521
      Kr 2.0988 -> 1.3686   (35% cut)
      worst yaw margin after the cut: PM 45.0 deg, GM 6.69 dB
    WHAT IT COSTS: the damper no longer reaches its zeta_dr = 0.50 target
    at the design point — but section 3d already reported that target
    as unreachable inside the margins, so the cut spends damping the
    aircraft was never going to be allowed to have. The dutch-roll
    grade is read below from the TRACKED closed-loop roots, not from
    the damper's own root search, and it is Level 1 at every point.

  condition      load    PITCH: GM     PM    wgc  ROLL: GM     PM    wgc  YAW: GM     PM
  cruise         4S/ff       17.80  55.54   6.34     10.69  55.07   6.62    10.42  63.05
  cruise         4S/hf       17.81  54.42   6.26     10.68  54.76   6.60    10.45  63.16
  cruise         2S/fw       17.59  62.41   6.32     10.66  54.17   6.55    10.25  62.47
  cruise         0S          17.25  47.09   6.08     10.66  54.03   6.51    10.31  62.90
  cruise         0S/res      17.24  45.29   6.03     10.65  53.94   6.50    10.34  63.06
  VCmax          4S/ff       14.56  53.95   8.08      8.99  48.78   7.90     6.87  45.84
  VCmax          4S/hf       14.57  53.04   7.98      8.98  48.68   7.89     6.90  46.02
  VCmax          2S/fw       14.36  60.21   8.11      8.99  48.64   7.85     6.69  45.00
  VCmax          0S          14.07  46.64   7.73      9.00  48.95   7.82     6.75  45.47
  VCmax          0S/res      14.07  45.00   7.67      9.00  48.95   7.81     6.78  45.67
  recovery entry 4S/ff       19.08  61.61   5.50     12.67  67.04   5.67    11.47  68.83
  recovery entry 4S/hf       19.43  59.97   5.31     12.84  67.43   5.54    11.89  70.46
  recovery entry 2S/fw       20.45  68.53   4.77     13.47  69.14   5.14    13.02  74.93
  recovery entry 0S          21.48  49.72   4.38     14.20  71.32   4.73    14.65  80.72
  recovery entry 0S/res      21.77  47.60   4.28     14.36  71.66   4.64    15.02  81.99
  units: GM dB, PM deg, crossover rad/s. MIL-F-9490D normal state: 6 dB / 45 deg.
  A blank yaw PM means the damper loop never reaches unity gain — it
  cannot cross the critical point at any phase.

  HANDLING QUALITIES — bare (dyn) vs augmented (this file)
  levels are sp/ph/dr/rl/sr run together, then the worst of the five.
  condition      load      BARE  w     AUG  w    w_sp   zeta   tauR  low
  cruise         4S/ff    11111  1   21111  2    7.74  0.348  0.144    1
  cruise         4S/hf    11111  1   21111  2    7.64  0.354  0.146    1
  cruise         2S/fw    11111  1   21111  2    8.23  0.364  0.153    1
  cruise         0S       11111  1   21111  2    7.23  0.397  0.157    1
  cruise         0S/res   11111  1   21111  2    7.07  0.399  0.159    1
  VCmax          4S/ff    11111  1   21111  2    9.88  0.356  0.161    1
  VCmax          4S/hf    11111  1   21111  2    9.75  0.362  0.162    1
  VCmax          2S/fw    11111  1   21111  2   10.52  0.368  0.164    1
  VCmax          0S       11111  1   21111  2    9.30  0.411  0.165    1
  VCmax          0S/res   11111  1   21111  2    9.09  0.414  0.166    1
  recovery entry 4S/ff    21111  2   21111  2    7.22  0.393  0.085    1
  recovery entry 4S/hf    11112  2   21111  2    6.93  0.398  0.088    1
  recovery entry 2S/fw    21112  2   21111  2    6.85  0.408  0.106    1
  recovery entry 0S       11112  2   21111  2    5.36  0.431  0.124    1
  recovery entry 0S/res   11112  2   21111  2    5.11  0.428  0.128    1

  WORST PITCH  GM  14.07 dB at VCmax, 0S/res   |   PM   45.0 deg at VCmax, 0S/res
        MEETS MIL-F-9490D 6 dB / 45 deg at every point.
  WORST ROLL   GM   8.98 dB at VCmax, 4S/hf   |   PM   48.6 deg at VCmax, 2S/fw
        MEETS MIL-F-9490D 6 dB / 45 deg at every point.
  WORST YAW    GM   6.69 dB at VCmax, 2S/fw   |   PM   45.0 deg at VCmax, 2S/fw
        MEETS MIL-F-9490D 6 dB / 45 deg at every point.

  CLOSED-LOOP STABILITY: 15 of 15 points stable in BOTH axes with all
  hardware in the loop. No unstable point.
  Slowest stable closed-loop root anywhere: -0.1242 1/s

  4b. WHAT A FULL GAIN SCHEDULE WOULD BUY
    One attitude gain per point instead of one for the aircraft,
    each shaped to exactly the same margins:
    condition      load     K_theta    wgc    K_phi    wgc
    cruise         4S/ff      1.875   6.98    2.030   8.10
    cruise         4S/hf      1.846   6.85    2.019   8.05
    cruise         2S/fw      2.056   7.41    2.003   7.97
    cruise         0S         1.626   6.24    2.004   7.96
    cruise         0S/res     1.559   6.06    2.001   7.94
    VCmax          4S/ff      1.818   8.70    1.717   8.56
    VCmax          4S/hf      1.794   8.54    1.713   8.53
    VCmax          2S/fw      1.980   9.18    1.714   8.50
    VCmax          0S         1.605   7.88    1.729   8.54
    VCmax          0S/res     1.548   7.67    1.729   8.54
    recovery entry 4S/ff      2.085   6.56    2.691   8.66
    recovery entry 4S/hf      2.050   6.28    2.728   8.57
    recovery entry 2S/fw      2.300   6.25    2.880   8.30
    recovery entry 0S         1.753   4.72    3.075   8.03
    recovery entry 0S/res     1.666   4.47    3.112   7.95
    Pitch crossover, fixed gains 4.28-8.11 rad/s;
    scheduled 4.47-9.18 rad/s. The schedule buys 9% more
    bandwidth on average and costs a gain table with 15 entries plus the
    store-state and fuel-state signals to index it. It does NOT change
    the section 5 conclusion, because the limit there is not gain.

  WHAT THE AUGMENTATION BOUGHT
    bare airframe:   5 of 15 points worse than Level 1
                     short period: worst Level 2
                     spiral: worst Level 2
    augmented:       15 of 15 points worse than Level 1
                     every one of them Level 2 ONLY because the closed-loop
                     CAP exceeds MIL-F-8785C's Level 1 CEILING (3.60);
                     worst CAP 7.90. That bound protects a human from an
                     aircraft that is too CRISP. There is no human.
    counting LOWER bounds only (column 'low' above): 15 of 15 points
    are Level 1 augmented, against 10 of 15 bare.
    spiral: 4 points Level 2 bare are Level 1 augmented.
    The roll-attitude loop does not merely stabilise the spiral — it
    MERGES it with the roll subsidence into one oscillatory attitude mode
    (the mode tracker in section 0b follows both roots there), so the
    divergent root does not exist in the augmented aircraft at all.

  4c. THE DEGRADED MODE: RATE DAMPING ALONE, ATTITUDE LOOP OPEN
    Not a normal state and not a hardover — the ordinary consequence of
    losing the attitude REFERENCE while the rate gyro is still good. The
    same margins, computed at the same break point, with K_theta = 0 and
    the adopted Kq = 0.1240.
    condition      load         PM      GM    w_gc  deficit
    cruise         4S/ff     47.09   22.92   0.409        -
    cruise         4S/hf     46.32   22.92   0.399        -
    cruise         2S/fw     52.03   22.66   0.412        -
    cruise         0S        46.25   22.24   0.314        -
    cruise         0S/res    48.46   22.22   0.295        -
    VCmax          4S/ff     53.76   19.46   0.328        -
    VCmax          4S/hf     53.37   19.46   0.320        -
    VCmax          2S/fw     62.40   19.20   0.332        -
    VCmax          0S        53.64   18.83   0.248        -
    VCmax          0S/res    55.92   18.82   0.232        -
    recovery entry 4S/ff     45.55   24.10   0.483        -
    recovery entry 4S/hf     45.01   24.47   0.482        -
    recovery entry 2S/fw     45.59   25.52   0.540        -
    recovery entry 0S        49.10   26.58   0.450        -
    recovery entry 0S/res    53.16   26.89   0.432        -
    Worst PM 45.01 deg at recovery entry, 4S/hf — margin 0.01 deg.
    Worst GM 18.82 dB, which is never the binding item: the
    rate loop rolls off long before the phase reaches -180 deg.
    All 15 points MEET MIL-F-9490D with the attitude loop open.
    THAT IS A DESIGNED RESULT, NOT A FREE ONE, and it is the only
    thing the short-period damping target was moved for.
    At the NOMINAL target zeta_sp = 0.80 the same table
    reads PM 42.09 deg worst — a deficit of 2.91 deg at 6 of the
    15 points. Section 3b-iii bought that back for 15% of the rate
    gain and 7% of the attitude gain.

    *** REQUIREMENT FCS-R3 — THE REVERSION MODE IS PART OF THE DESIGN
    *** The pitch rate gain shall not exceed Kq = 0.1240 rad per rad/s
    *** at any flight condition of this sweep. That ceiling is what
    *** makes rate damping alone — the law the aircraft is left with
    *** when the attitude reference is lost — meet the SAME
    *** MIL-F-9490D 6 dB / 45 deg the normal state must meet, and it
    *** is the constraint that fixes the short-period damping target
    *** at 0.7747 rather than the nominal 0.80. A later revision
    *** that raises Kq to recover attitude-loop bandwidth silently
    *** deletes the reversion mode; if it is raised, FCS-R3 must be
    *** replaced by a flight-termination condition on loss of the
    *** attitude reference (FTS-8), not left unstated.
    *** ACCEPTANCE: K_theta >= 0.0056 rad/rad whenever the
    *** elevator is driven by the computer (section 3b-i: the feasible
    *** attitude gain does not reach zero), verified in the HIL runs of
    *** section 9.

    STILL OPEN AFTER THIS SECTION: the loops above are closed on a
    RIGID airframe. sys found a structural mode inside this bandwidth.
    Section 5 puts it in.

========================================================================================
5. STRUCTURAL COUPLING — the loop meets the wing
========================================================================================
  sys, section 5: first wing bending 11.47 Hz 'sits inside the
  14.6 Hz control bandwidth; notch or bandwidth limit required',
  status OPEN. This section closes it — and finds that the coupling is
  real, that it is NOT the binding constraint, and that the requirement it
  collides with cannot be met for a different reason.

  (a) THE MODES, IMPORTED FROM TWO INDEPENDENT MODELS
      source                       f1 Hz  method
      flutter, beam FEM            11.47  20-element bend/torsion FEM of the box
      sys, closed-form beam        11.47  1.875^2/2pi sqrt(EI/(mL^4)), same spar
      spread 0%. Design against the LOWER, 11.47 Hz = 72.0 rad/s, because a
      lower structural frequency sits closer to the loop.
      Higher modes from flutter's FEM:
           54.12 Hz  bending
          116.01 Hz  torsion
          137.85 Hz  bending
      NOT MODELLED ANYWHERE: fuselage bending, fin and tailplane modes,
      and the store-pylon modes. The elevator and rudder loops are
      therefore checked against a WING mode, which is the only structural
      model layers 1-3 contain. That is a gap, and it is REQUIREMENT
      FCS-V4 in section 9, not a margin.

  (b) THE COUPLING PARAMETER
      gamma = |G_struct(j w_s)| / |G_rigid(j w_s)|, measured on the ground
      by driving the servo and watching the rate gyro. flutter's wing is
      built in at the root, so it has no fuselage for the gyro and cannot
      supply gamma. It is ASSUMED here, band 3-100, and the answer is
      reported as a function of it. Structural damping zeta_s = 0.020 ASSUMED.

      RIGID loop gain at 11.47 Hz, worst point in the sweep, with the
      adopted gains and all hardware in the loop:
        pitch    -36.7 dB  (VCmax, 0S/res)
        roll     -41.9 dB  (VCmax, 0S/res)

      STRUCTURAL GAIN MARGIN vs gamma  (MIL-F-9490D requires >= 8 dB)
         gamma       pitch        roll
             3        24.6        29.9  dB
            10        15.9        21.1  dB
            30         6.9        12.1  dB
           100        -3.4         1.8  dB
      gamma at which the 8 dB margin is lost:
        pitch       26.2
        roll        48.5
      The binding one is 26: a resonance 28 dB above the rigid response at
      that frequency, seen at the gyro. That is a very flexible aircraft,
      and it is not what layer 2's crippling-driven spar is. VERDICT: at the
      bandwidth section 4 can actually achieve, the wing mode does NOT close
      the loop — PROVIDED the measured gamma comes in under 26.

  (c) BUT THAT IS ONLY TRUE AT THIS BANDWIDTH
      pitch: the wing allows the loop gain to rise by 7.9 dB before the
        structural margin is spent — crossover 7.67 -> 14.10 rad/s (2.24 Hz).
      roll: the wing allows the loop gain to rise by 13.1 dB before the
        structural margin is spent — crossover 7.81 -> 23.26 rad/s (3.70 Hz).
      sys asked for a roll loop at 14.6 Hz (92 rad/s). That is above the
      wing mode itself. It is unreachable — and it was never required:
      sys derived it by applying a 5x rule to the ROLL SUBSIDENCE, a mode
      that is stable, fast and needs no augmentation at all. The roll
      requirement that actually exists is dyn's DYN-R1 wing leveller at
      0.46 rad/s, met in section 3 with a factor 17 of margin.
      UPSTREAM FINDING [F2] below records that.

  (d) THE NOTCH, DESIGNED AND PRICED
      second-order notch at 11.47 Hz, zeta_num 0.03, zeta_den 0.60
      depth -26.0 dB; -3 dB width 13.8 Hz, covering both f1 estimates
      (11.47 Hz FEM and 11.47 Hz beam)
      phase it costs, and the crossover it costs:
         w rad/s   notch phase deg
            2.00             -1.81
            5.00             -4.54
           10.00             -9.15
           12.50            -11.50
           20.00            -18.81
      max pitch crossover, no notch     12.09 rad/s (1.92 Hz)
      max pitch crossover, with notch   10.36 rad/s (1.65 Hz)
      the notch costs 14% of available bandwidth.
      ADOPTED: the notch is FITTED but its use is CONDITIONAL — see the
      requirement below. Fitting it costs 14% of a bandwidth the aircraft
      is not using (7.67 rad/s adopted against 10.36 available), so it is free.

========================================================================================
5b. DYN-R2 vs THE STRUCTURE — AN INCOMPATIBLE REQUIREMENT PAIR
========================================================================================
  dyn, DYN-R2: 'any pitch loop, and the sensor and actuator inside it,
  must run at >= 5 x w_sp = 36.2 rad/s (5.77 Hz)'.
  dyn, section 5: the servo is SIZED at exactly 36.2 rad/s — the same number,
  from the same rule. A loop cannot cross over at its own actuator's
  bandwidth: a second-order actuator contributes exactly -90 deg there,
  before the airframe, the sensor or the computer has spent anything.

  WHAT IS ACTUALLY ACHIEVABLE (PD attitude loop, lead zero at w_c/2,
  margins held at 6 dB / 45 deg, design point):
    actuator w_a rad/s         max pitch crossover      Hz
    36.2                                     12.09    1.92
    72.5                                     16.65    2.65
    181.2                                    23.37    3.72
    724.6                                    30.68    4.88

  ACTUATOR BANDWIDTH REQUIRED TO MEET DYN-R2, no notch: THERE IS NONE.
    With the actuator removed entirely (w_a = 1e6 rad/s) the fastest
    pitch attitude loop that still holds 45 deg crosses at 34.63 rad/s
    (5.51 Hz) — still 1.61 rad/s, a factor 1.05, short of DYN-R2. The
    binding item is therefore NOT the servo: it is the 11.91 ms of pure
    lag in the sensor (2.42 ms) and the flight computer
    (9.49 ms), which alone costs 25 deg at 36.2 rad/s, against the
    135 deg total the requirement leaves for everything.
    An infinitely fast actuator does not buy it back.

  ACTUATOR BANDWIDTH REQUIRED TO MEET DYN-R2 *WITH* THE NOTCH FITTED:
    NONE. No actuator, of any bandwidth, closes a 36.2 rad/s pitch loop
    with 45 deg of phase margin once a notch at 11.47 Hz is in the path.
    The notch alone costs 37 deg at 36.2 rad/s, and the computer delay costs another
    20 deg. There is no phase left to pay with.

  *** FINDING FCS-F1: DYN-R2 AND THE STRUCTURAL PROTECTION ARE
  *** INCOMPATIBLE ON THIS AIRFRAME. They cannot both be met. This is
  *** reported, not resolved by moving a number.
  *** AND THE FINDING IS NOW STRONGER THAN THAT. Before the layer 1-2
  *** re-baseline a fast enough servo could meet DYN-R2 with the notch
  *** removed, so the pair was incompatible only because the wing had
  *** to be protected. It is not any more: DYN-R2 is unreachable with
  *** NO notch and NO actuator dynamics at all. The specification asks
  *** for 36.2 rad/s of crossover with 45 deg of phase margin from a
  *** loop that already owes 25 deg of it to sensor and computer
  *** lag at that frequency. The only inputs that could move it are
  *** sys's loop rate and IMU pipeline, and both belong to sys.
  *** REQUIREMENT ON sys, IF DYN-R2 IS EVER TO BE MET LITERALLY: 
  *** total sensor-plus-computer transport lag <= 11.26 ms, computed by
  *** bisection on the lag with the actuator removed — that is 1.1x
  *** faster than the 11.91 ms sys's own loop rate and IMU class
  *** give, and it would need a servo of infinite bandwidth beside
  *** it. Even then the notch of section 5 puts DYN-R2 back out of
  *** reach.
  *** This file's position is that FCS-R2a/b/c below REPLACE DYN-R2;
  *** sys should not be re-specified to chase a requirement whose
  *** stated purpose (section 5b below) the RATE loop already meets.

  WHICH ONE IS WRONG, AND WHY IT IS DYN-R2
    DYN-R2's stated purpose is 'or it will chase the short period instead
    of damping it'. That is a correct concern about the RATE loop — the
    inner loop that damps the short period — and the rate loop does meet
    it: the actuator is specified at 36.2 rad/s, which is 5x the fastest
    short period (7.25 rad/s), so the rate loop
    is not chasing anything. It is not a
    correct requirement on the ATTITUDE loop, which does not damp the
    short period and does not need to outrun it — it needs to be SLOWER
    than it, and it is.

  REPLACEMENT REQUIREMENT
    FCS-R2a  pitch RATE loop: actuator bandwidth >= 5 x w_sp = 36.2 rad/s.
             MET — dyn's own servo specification is exactly this number.
    FCS-R2b  pitch ATTITUDE loop: crossover between twice the PHUGOID
             and twice the SHORT PERIOD *AT THE POINT BEING FLOWN* —
             above twice the phugoid so it commands the flight path,
             and no more than twice the short period so it never has
             to invert the airframe.
             STATED PER POINT ON PURPOSE, and that is a change: the
             previous revision of this requirement quoted ONE band,
             [1.20, 7.93] rad/s, built from the slowest short period and
             the fastest phugoid anywhere in the sweep. After the layer
             1-2 re-baseline the adopted loop crosses at up to 8.11 rad/s
             (at V_Cmax), so it trips that
             global band — while never once exceeding twice its OWN
             short period. The global band was the defect, not the
             loop: a bound whose two halves come from two different
             flight conditions describes no aircraft.
             VERIFIED PER POINT: 15 of 15 points inside [2 w_ph, 2 w_sp];
             tightest ratio crossover / 2 w_sp = 0.65 at VCmax, 0S/res.
    FCS-R2c  structural gain margin >= 8 dB at every mode above
             the crossover, demonstrated by ground frequency sweep with
             the servos powered (section 9, FCS-H2).

========================================================================================
6. OUTER LOOPS AND GUIDANCE
========================================================================================
  Altitude, heading and airspeed holds are closed on the CLOSED-LOOP inner
  systems of section 3, in state space, so the phase the inner loop spends
  is charged to the outer one. Time-scale separation is IMPOSED as a design
  rule (outer crossover = inner / 3) and the margins are the RESULT;
  where the imposed crossover fails the margins the gain is backed off and
  the achieved crossover is what is printed.

  condition      load     ALT wc     PM     GM  HDG wc     PM     GM  SPD wc     PM
  cruise         4S/ff      2.11   99.7   6.00    2.21  141.1   7.91    0.72   60.0
  cruise         4S/hf      2.09  103.0   6.00    2.20  141.3   7.88    0.72   60.0
  VCmax          4S/ff      2.69   95.9   6.00    2.63   74.0   6.00    0.72   60.0
  VCmax          0S/res     2.56  121.2   6.00    2.60   73.4   6.00    0.72   60.0
  recovery entry 0S/res     1.43  128.0   4.87    1.55  140.6  12.02    0.72   60.0 GM<
  crossovers rad/s. All closed-loop systems stable: True.
  1 point(s) marked above hold the phase margin but fall short of the 6 dB
  gain margin at any gain down to 0.05x nominal — the shortfall is a
  phase-crossover property of the loop, not a gain that is too high. At
  the recovery entry the altitude loop is therefore SCHEDULED OUT:
  requirement FCS-L5, altitude hold disengaged below 1.37 Vs, the entry
  flown as a pitch-attitude and airspeed hold with a commanded descent rate.

  SEPARATION ACHIEVED (design point): inner pitch 6.26 rad/s -> altitude
  2.09 rad/s, ratio 3.0; inner roll 6.60 -> heading 2.20, ratio 3.0.

  AIRSPEED HOLD is on the THROTTLE, not the elevator, and it is slow by
  nature: the speed mode's own time constant is 1/|X_u| = 11.8 s and the
  engine adds 0.8 s of lag (ASSUMED, dyno item). Crossover 0.72 rad/s
  (8.7 s per cycle) with 60 deg of phase margin. A PI law with the
  zero at the speed mode (0.0844 rad/s) cancels it and leaves an
  integrator, so there is no steady speed error and no elevator is spent
  holding speed — which matters, because the elevator is the surface with
  the largest hinge moment in dyn's section 5.

  NAVIGATION — L1 NONLINEAR GUIDANCE (Park, Deyst & How, AIAA 2004)
    a_cmd = 2 V^2 sin(eta) / L1. Linearised about a straight path:
    w_n = sqrt(2) V / L1 and zeta = 1/sqrt(2) = 0.707 EXACTLY, independent of
    speed, mass and gain. The damping is geometry; only L1 is a choice.
    L1 is set from the heading crossover: w_n = w_hdg / 3.
    condition        V m/s    w_n    L1 m  a_max m/s2  phi_max  t_settle
    cruise            26.8  0.735    51.6       27.88    70.6d       7.7s
    cruise            26.8  0.733    51.7       27.80    70.6d       7.7s
    VCmax             33.0  0.878    53.1       40.98    76.5d       6.4s
    VCmax             33.0  0.868    53.8       40.51    76.4d       6.5s
    recovery entry    17.6  0.515    48.3       12.82    52.6d      11.0s
    a_max is what the law commands at eta = 90 deg (a waypoint abeam);
    it MUST be limited to the bank the aircraft may hold — see below.

  TURN PERFORMANCE AND THE BANK LIMIT
    condition      load     n_aero n_struct  phi_lim     R m  rate d/s  t 180deg
    cruise         4S/ff      1.91     4.72    58.4d    73.3     20.95       8.6
    cruise         4S/hf      2.00     4.72    60.0d    73.3     20.95       8.6
    VCmax          4S/ff      2.89     4.72    69.8d   111.0     17.03      10.6
    VCmax          0S/res     4.41     4.72    76.9d   111.0     17.03      10.6
    recovery entry 0S/res     1.69     4.72    53.7d    31.6     31.94       5.6
    R and rate are quoted at the SMALLER of the limit bank and 45 deg,
    which is the operational bank limit ASSUMED here for a surveillance
    turn. The structural limit (4.72 g, layer 2 UL5.2/gust) is never
    the binding one: the wing stalls first at every point (n_aero 1.69-4.41).
    THAT IS THE ENVELOPE-PROTECTION RESULT: this aircraft is ALPHA-limited,
    not g-limited, everywhere. Section 7 builds the limiter accordingly.

========================================================================================
7. ENVELOPE PROTECTION, FAILURE BEHAVIOUR AND TERMINATION
========================================================================================
  (a) THE LIMITS, TAKEN FROM LAYERS 1-2 AND NOT RE-DERIVED
      load factor        -3.12 to +4.72 g   layer 2, UL5.2 manoeuvre + UL5.3 gust
      speed              33.0 m/s max operating, 36.7 m/s design dive (layer 2 UL2.1)
      CL_max             1.197                 layer 1's 3-D value
      surface travel     elevator +-25, aileron +-20, rudder +-25 deg (dyn section 5)

      ALPHA IS THE BINDING LIMIT EVERYWHERE. The load factor the wing can
      GENERATE at CL_max is below layer 2's structural limit at every point
      in the sweep, so the g limiter never fires and the alpha limiter
      always does:
      condition      load     n_aero n_struct  alpha margin  limiter at
      cruise         4S/ff      1.91     4.72          6.4d       1.077
      cruise         4S/hf      2.00     4.72          6.7d       1.077
      VCmax          4S/ff      2.89     4.72          8.8d       1.077
      VCmax          0S/res     4.41     4.72         10.4d       1.077
      recovery entry 0S/res     1.69     4.72          5.5d       1.077
      'limiter at' is the CL the alpha limiter is set to (90% of CL_max,
      ASSUMED margin). It is enforced by CLIPPING the pitch attitude and
      normal-acceleration COMMANDS, not by an extra feedback loop, because
      a limiter that adds a loop adds a mode and a mode can be entered by
      accident.

  (b) THE LIMITER CANNOT SAVE A GUST, AND THIS IS THE NUMBER
      cruise          alpha margin   6.7 deg; layer 2's UL5.3 gust of 15.2 m/s
                      with layer 2's own Kg = 0.636 is  20.7 deg at 26.8 m/s.
                      LARGEST gust the alpha margin survives: 4.93 m/s.
      recovery entry  alpha margin   5.5 deg; layer 2's UL5.3 gust of 15.2 m/s
                      with layer 2's own Kg = 0.636 is  31.5 deg at 17.6 m/s.
                      LARGEST gust the alpha margin survives: 2.64 m/s.
      The design gust STALLS this aircraft before it loads it. That is not
      a new defect — it is what layer 2's own V-n diagram means when the
      gust line runs above the CL_max line — but it is a CONTROL-LAW fact:
      no limiter can hold alpha below stall against an external gust. The
      limiter's job is therefore (i) to stop the AUTOPILOT commanding
      alpha, and (ii) to guarantee RECOVERY, which is REQUIREMENT FCS-V6.
      At the catapult exit (20.1 m/s = 1.2 Vs, layer 1's rule)
      the margin is smallest of all. OPERATING RESTRICTION FCS-L1:
      max permissible gust/turbulence at launch = 2.25 m/s.

  (c) LAUNCH TRANSITION
      exit speed 20.06 m/s (1.2 Vs at MTOW, sea level); cruise 26.8 m/s
      CL at exit 0.831 against 0.627 in cruise
      trim change: d(alpha) +2.3 deg, d(elevator) -2.4 deg
      = 10% of the elevator's mechanical travel, applied as a step at rail exit.
      At the servo rate limit of 150 deg/s that takes 16 ms.
      REQUIREMENT FCS-L2: the launch trim is PRE-SET before release, not
      acquired by the loop afterwards. The pitch attitude loop crosses over
      at 6.34 rad/s,
      i.e. a 1.0 s period, and the aircraft is through the first
      100 m of flight in 5.0 s. The loop cannot acquire a trim it was
      not given.
      REQUIREMENT FCS-L3: wings level and rate loops ACTIVE at release, with
      the integrators pre-loaded to the launch trim and frozen until 19.2 m/s
      (1.15 Vs) is confirmed on the air-data probe.

  (d) RECOVERY ENTRY — dyn's worst condition
      recovery entry, empty fuel, no stores, V 17.6 m/s (1.30 Vs)
      BARE: spiral divergent at +0.0458 1/s, Level 2 — dyn's DYN-R1.
      AUGMENTED: slowest lateral root -0.2014+0.0000j, Level 1.
      pitch GM 21.77 dB / PM 47.6 deg, roll GM 14.36 dB / PM 71.7 deg.
      REQUIREMENT FCS-L4: roll-attitude hold ENGAGED for the whole entry;
      an unaugmented recovery entry is not a permitted mode of operation.
      alpha margin here is only 5.5 deg — the smallest in the envelope
      apart from launch — so the entry is flown wings-level and
      decelerating, with the alpha limiter active and the bank command
      clipped to 30 deg.

========================================================================================
7b. FAILURE BEHAVIOUR — hardovers, sensors, GNSS, link, termination
========================================================================================
  Detection budget, ASSUMED and used throughout: 3 frames to declare
  (11.4 ms at sys's 263 Hz) + 20 ms to remove servo power = 31.4 ms.

  (a) ELEVATOR HARDOVER — the ungoverned case
      condition         to full  to alpha lim  to n limit   detect   ratio
      cruise             0.167s        0.280s        infs   0.031s     8.9
      VCmax              0.167s        0.304s      0.340s   0.031s     9.7
      recovery entry     0.167s        0.314s      2.318s   0.031s    10.0
      The aircraft has ONE elevator surface: a hardover cannot be opposed
      by the control law, only detected and de-powered. The margin above is
      the whole safety case for that, and it is a factor of 9 at worst.
      REQUIREMENT FCS-F2: surface-position monitor on every axis, comparing
      commanded to measured deflection, threshold 2.5 deg, confirmation
      3 frames, action = remove servo power AND deploy recovery if
      the axis is pitch. sys's FMECA carries the runaway-detection coverage
      as 90% ASSUMED; this is the loop that has to earn it.

  (b) AILERON HARDOVER — survivable, and the number says why
      one surface hard over, the other on the opposite bus segment still
      commanded: net authority 50% of the pair, steady roll rate 41 deg/s,
      60 deg of bank in 1.53 s. The roll-attitude loop opposes
      it with the surviving surface and holds a steady bank error rather
      than departing. Continued flight to recovery is possible.

  (c) RUDDER HARDOVER
      steady sideslip 20.5 deg, fin/fuselage side force -78 N (-0.16 g lateral)
      That sideslip is beyond the linear range of the fin and beyond layer
      2's 15 deg trim gate. Aileron can hold the wings level; the
      sideslip cannot be removed. ACTION: de-power the rudder, continue on
      aileron and elevator, terminate the mission.

  (d) SENSOR FAILURE — what a DUAL, FAIL-PASSIVE architecture gives
      sys, section 5: two channels detect a disagreement but cannot vote.
      An undetected 1.0 deg/s rate-gyro bias trims out as a steady
      attitude error of 0.08 deg in pitch (Kq/K_theta = 0.0801 s).
      In roll the rate loop is not closed (Kp = 0.0), so a roll-rate
      bias produces NO steady error at all — an unplanned benefit of the
      section 3 decision.
      An undetected 5.0 deg AHRS error is a 5.0 deg attitude error, one for
      one, and at 27 m/s that is 2.34 m/s of climb or descent the
      altitude loop then has to fight. The DETECTION threshold must
      therefore be below that: REQUIREMENT FCS-F3, cross-channel attitude
      disagreement threshold 2.5 deg, confirmation 1 s, action =
      revert to the air-data and magnetometer attitude reference and
      terminate the mission.

  (e) GNSS LOSS — sys's own INS drift model, sys's own requirement
      free-inertial time to sys's 100 m navigation requirement: 130 s
      free-inertial time to 1 km: 359 s (6.0 min)
      CONTROL-LAW CONSEQUENCE: the inner and outer loops of sections 3 and
      6 do not use GNSS at all — they run on the IMU and the air-data
      probe. Only the L1 guidance of section 6 does. On GNSS loss the
      aircraft therefore keeps flying and stops NAVIGATING:
      FCS-F4  t < 130 s: continue on inertial, hold the last track.
      FCS-F5  t > 130 s: store release INHIBITED (the CEP requirement
              is broken and sys's whole release accuracy case with it).
      FCS-F6  t > 359 s: abandon the mission, fly the pre-planned
              inertial recovery leg, recover at the last known position.

  (f) LOSS OF LINK
      sys: C2 link range 690 km, radio horizon 239 km, mission radius
      237 km. The horizon, not the link budget, is the limit,
      and the aircraft operates at 99% of it — so a lost link is a
      NORMAL event at range, not a failure.
      FCS-F7  0 to 10 s: continue the current leg. No action.
      FCS-F8  at 10 s: declare lost link. Climb to re-acquire (the horizon
              goes as sqrt(h)), continue the planned route, stores INHIBITED.
      FCS-F9  at 60 s with no re-acquisition: abandon, turn for
              the recovery point. Transit 147 min at 27 m/s from the full radius.
      FCS-F10 arrival with no link: recover autonomously.

  (g) FLIGHT TERMINATION — sys says this exists in NO layer. Here it is.
      sys's compliance matrix: 'Flight termination / lost-link behaviour:
      NOT DESIGNED'. The design is a set of CONDITIONS and one ACTION.
      ACTION (single, irreversible): throttle to idle, all surfaces to the
      neutral mechanical position, recovery sequence fired. There is no
      destruct: the aircraft is recovered by parachute, so termination is
      the recovery system commanded early. The recovery bay, its initiator
      circuit and its all-fire current already exist in sys section 3.
      CONDITIONS, each independently sufficient:
      FTS-1  loss of BOTH flight-control computers, or of the essential bus,
             detected by the watchdog (hardware, not software)
      FTS-2  attitude beyond +-60 deg pitch or +-90 deg bank for more than 2 s
             with the loops engaged, i.e. loss of control
      FTS-3  airspeed outside 17.6 to 36.7 m/s for more than 5 s
      FTS-4  geo-fence breach: outside the cleared operating volume by more than 1
             km horizontally or 300 m vertically
      FTS-5  lost link AND GNSS denied AND inertial time beyond 359 s — the
             aircraft no longer knows where it is and cannot be told
      FTS-6  commanded termination from the ground station, two independent
             authenticated messages
      FTS-7  an elevator hardover confirmed by the section 7b(a) monitor: the
             aircraft cannot be flown and must not glide
      FTS-8  loss of EVERY pitch attitude reference — primary and the FCS-F3
             air-data/magnetometer reversion both — AND the section 4c
             rate-damping law unavailable or its FCS-R3 rate-gain ceiling
             exceeded. Rate damping alone IS a compliant elevator law on this
             aircraft (section 4c), but only at the adopted gain; with no attitude
             reference and no compliant rate law there is no elevator law left to
             fly on
      TERMINATION FOOTPRINT: at 21.2 m/s and 1.53 m/s sink the aircraft
      glides 41.5 km from cruise altitude (33 min). Terminating
      INSTEAD of gliding is what bounds the footprint to the descent
      column, and it is why FTS-2 and FTS-7 fire the recovery rather than
      attempting a recovery flight. sys's own exposure analysis needs
      6 cleared recovery areas along the route for the glide case;
      termination-on-loss-of-control needs 1 at the point of failure.

========================================================================================
8. VERIFICATION PLAN — simulation, HIL, flight
========================================================================================
  Every acceptance criterion below is a NUMBER computed in this file or
  imported from dyn or sys. Where the only honest answer is a test, the
  row says TEST and gives the number the test has to beat. Nothing here is
  'demonstrate satisfactory behaviour'.

  id       where   what                                                          
  FCS-V1   SIM     linear margins reproduced by the nonlinear 6-DOF at all 15
                   points
                     PASS: GM >= 9.0 dB, PM >= 45 deg, within 1 dB / 3 deg of this file
  FCS-V2   SIM     pitch attitude step, 5 deg, at every point
                     PASS: overshoot <= 16%, rise time <= 0.51 s, no rate-limit entry
  FCS-V3   SIM     roll attitude step to the bank limit
                     PASS: time to 60 deg bank <= 2.0 s, no sideslip beyond 5 deg
  FCS-V4   SIM     aeroservoelastic model with FUSELAGE, FIN and TAIL modes —
                   none of which exists in layers 1-3
                     PASS: structural GM >= 8 dB at every mode above 7.7 rad/s
  FCS-V5   SIM     gust response, layer 2's UL5.3 gust at Vc, all load-outs
                     PASS: alpha stays below CL_max; if it does not, recovery within 1.5
                     s with no more than 4.7 g
  FCS-V6   SIM     stall entry and recovery from the alpha limiter, every
                   load-out and CG
                     PASS: recovers to alpha < 90% CL_max within 3 s, height loss < 50
                     m, no spin departure
  FCS-V7   SIM     Monte-Carlo over the derivative uncertainty bands dyn
                   publishes
                     PASS: PM >= 45 deg in >= 99% of cases; the 1% tail identified by
                     which derivative drives it
  FCS-V8   SIM     DEGRADED MODE: attitude loop opened, rate damping alone, at
                   all 15 points (section 4c and FCS-R3)
                     PASS: GM >= 6 dB, PM >= 45 deg with K_theta = 0 and the adopted Kq
                     = 0.1240; and the attitude loop re-engages from any attitude
                     reachable in this mode without a rate-limit entry
  FCS-H1   HIL     real flight computer, real servos, real IMU, simulated
                   airframe
                     PASS: loop rate >= 263 Hz sustained, jitter <= 0.38 ms, total
                     transport lag <= 9.5 ms measured end to end
  FCS-H2   TEST    GROUND FREQUENCY SWEEP: airframe on soft supports, servos
                   powered, sweep each surface, measure the rate gyros
                     PASS: gamma = |G_struct|/|G_rigid| at 11.5 Hz must come in below
                     26; above that the notch of section 5(d) is MANDATORY
  FCS-H3   TEST    GVT: first wing bending with the wing as built
                     PASS: f1 within 15% of 11.47 Hz (flutter FEM) — the two models in
                     this package already differ by 0%
  FCS-H4   TEST    servo frequency response under representative aerodynamic
                   load
                     PASS: -3 dB bandwidth >= 36 rad/s (5.8 Hz), rate >= 150 deg/s at
                     the surface, free play <= 0.13 deg
  FCS-H5   HIL     injected elevator hardover, monitor to power removal
                     PASS: detection + shutdown <= 31 ms against 280 ms to the alpha
                     limit
  FCS-H6   HIL     every FTS condition of section 7b(g), injected
                     PASS: each fires within 1 s of the stated condition; no false fire
                     in a 7.3 h nominal mission run
  FCS-H7   HIL     GNSS denial, sensor failure, link loss, in combination
                     PASS: the FCS-F4..F10 ladder executes in order with the stated
                     timings (130 s / 359 s / 10 s)
  FCS-T1   FLIGHT  tethered / captive-carry: sensors and loop rate in the real
                   EMI environment
                     PASS: no attitude-solution dropout; gyro noise within the class
                     figure (0.15 deg/rt-h)
  FCS-T2   FLIGHT  first flight: launch, climb, rate loops only, manual attitude
                   via the link
                     PASS: trim change at exit within 12 deg of the pre-set value; no
                     PIO
  FCS-T3   FLIGHT  attitude loops engaged, doublets in pitch and roll at 27 m/s
                     PASS: identified w_c within 20% of 6.26 rad/s (the DESIGN-POINT
                     crossover with the adopted gains); identified PM >= 35 deg
  FCS-T4   FLIGHT  envelope expansion to VCmax in 2 m/s steps, margins
                   identified at each step
                     PASS: PM >= 45 deg at every step; stop if it falls below 35 deg
  FCS-T5   FLIGHT  structural coupling check: 1 deg amplitude frequency sweep of
                   each surface, 1 to 23 Hz, in flight
                     PASS: no response at 11.5 Hz above 8 dB below the commanded level
  FCS-T6   FLIGHT  outer loops: altitude and heading capture, then a waypoint
                   pattern
                     PASS: cross-track error <= 50 m rms on a straight leg; settling
                     within 8 s of a 50 m offset
  FCS-T7   FLIGHT  store separation with the loops engaged, one store then a
                   pair
                     PASS: attitude excursion <= 5 deg; the loops must not be disengaged
                     for release
  FCS-T8   FLIGHT  recovery entry at 1.3 Vs with the roll-attitude hold engaged,
                   at the lightest load-out
                     PASS: bank excursion <= 10 deg over the entry; spiral non-divergent
                     (dyn's DYN-R1 closed in flight, not on paper)

  FLIGHT-TEST BUILD-UP — the order, and why
     1. FCS-H4, H2, H3 on the ground
        the servo and the structure are the two things this file had to ASSUME.
        Neither may be assumed after hardware exists.
     2. FCS-H1, H5, H6, H7 on the rig
        every failure path is exercised before any of them can happen in the air.
     3. FCS-T1 captive
        the sensors have to work in the real EMI environment before a loop is
        closed around them; sys lists EMC as NOT ADDRESSED.
     4. FCS-T2 rate loops only
        the rate loops have the fewest signals in them and the least to go wrong,
        and launch is the highest-risk single event in the mission, so it is
        flown first and minimally augmented. NOT because the rate loop has the
        larger margin: section 4c shows the rate loop alone is at the SAME 45 deg
        boundary as the attitude loop and was only put there deliberately
        (FCS-R3). This flight is therefore also the flight test of the degraded
        mode, and FCS-V8 must have passed in simulation before it is flown.
     5. FCS-T3 attitude loops at cruise
        identify the margins in flight and compare with this file BEFORE
        expanding anything.
     6. FCS-T5 structural sweep
        before the envelope is expanded, not after: loop gain rises with q and so
        does the structural excitation.
     7. FCS-T4 envelope expansion
        2 m/s steps to VCmax, margins identified at each step.
     8. FCS-T6 outer loops and guidance
        only once the inner loops are proven over the whole speed range.
     9. FCS-T8 recovery entry
        the worst handling condition in the envelope, flown last, at the lightest
        load-out, over a cleared area.
    10. FCS-T7 store separation
        the only test that changes the aircraft's mass and CG in flight; flown
        after everything else is known.

  WHAT NO TEST IN THIS PLAN CLEARS
    - the fail-passive architecture: sys's two channels can detect a disagreement
    but cannot vote, so a single undetected sensor fault is still a single point of
    failure. No test changes that; a third channel or a dissimilar monitor would.
    - software assurance level. sys classes several flight-control functions
    Catastrophic and no layer allocates a DAL.
    - the derivative uncertainty itself: FCS-V7 propagates dyn's bands, but a wind
    tunnel or a flight identification is what shrinks them.

========================================================================================
UPSTREAM FINDING — defects and disagreements in layers 1-3, not patched
========================================================================================

  [F1] fischer26m_dyn.py, augmentation_requirements(), DYN-R2, and
       servo_report(), the BW_FACTOR line — THE SAME NUMBER TWICE
      DYN-R2 requires a pitch loop at >= 5 x w_sp = 36.2 rad/s. dyn's own servo
      bandwidth criterion, BW_FACTOR x the fastest mode, gives w_a = 36.2 rad/s —
      the same number, because it is the same rule applied to the same mode. A
      feedback loop cannot cross over at the bandwidth of the actuator inside it: a
      second-order actuator contributes exactly -90 deg of phase at its own
      bandwidth. The largest crossover this actuator supports with MIL-F-9490D
      margins is 12.09 rad/s, and reaching 36.2 rad/s is not reachable by ANY
      actuator: with the servo removed entirely the loop still tops out at 34.63
      rad/s, because the 11.91 ms of sensor and computer lag alone spends 25 deg of
      the 135 deg the requirement allows. CORRECTED REQUIREMENT: FCS-R2a/b/c in
      section 5b.

  [F2] fischer26m_sys.py, loop_rates() and avionics_report()
       — A BANDWIDTH REQUIREMENT DERIVED FROM A MODE THAT NEEDS NOTHING
      sys sets the control bandwidth at LOOP_BW_FACTOR x the fastest airframe mode
      and identifies that mode as the ROLL SUBSIDENCE (2.93 Hz), giving f_bw = 14.6
      Hz, and then finds first wing bending (11.47 Hz) inside it. The roll
      subsidence is stable, fast and needs no augmentation at all; nothing has to
      be closed around it. The roll requirement that actually exists is dyn's
      DYN-R1 wing-leveller at 0.46 rad/s (0.073 Hz), which section 3 meets with a
      factor 17 of margin. sys's aeroservoelastic finding is REAL but it is
      attached to the wrong loop and to a bandwidth the aircraft neither needs nor
      can have. The coupling that does matter is in PITCH, and section 5 quantifies
      it.

  [F3] fischer26m_sys.py wing_bending_freq() vs fischer26m_flutter.py modes()
       — TWO NUMBERS FOR THE SAME MODE, 0% APART
      sys computes first wing bending as 11.47 Hz from a uniform cantilever formula
      using layer 2's spar EI and layer 1's wing mass; flutter's 20-element
      bending/torsion FEM of the same box gives 11.47 Hz. Neither is wrong — the
      closed-form assumes uniform EI and uniform mass and the FEM does not — but
      sys's OPEN compliance item is written against the higher number, which is the
      less conservative one for a notch design. This file designs against 11.47 Hz.
      NEITHER is a substitute for a GVT: FCS-H3 requires the built wing to come
      within 15% of the FEM.

  [F4] fischer26m_sys.py, loop_rates() — NOT A DEFECT, A LARGE MARGIN
      sys requires an inner-loop rate of 263 Hz, derived from the 14.6 Hz bandwidth
      of [F2] and a 10 deg ZOH phase budget. With the bandwidth this file can
      actually achieve (1.22 Hz) the same rule gives 22 Hz, and the binding
      constraint becomes sys's own structural-resolution rule (29 Hz). The 263 Hz
      requirement is kept — a fast computer is cheap and the margin is spent on the
      monitors of section 7b — but it should be recorded as a margin, not as a
      necessity, because sys sizes the harness, the converter and the battery from
      it.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * Actuator damping zeta_a = 0.70
      A servo position loop is modelled as a second-order lag at dyn's sized
      bandwidth. The bandwidth is dyn's; the damping is not, and it is the number
      that decides how much phase the actuator costs at crossover. Band 0.5-0.9 for
      a digital servo with a well-tuned inner loop; measured by FCS-H4.
  * Computer transport lag = 0.5 ZOH + 1.0 compute + 1.0 sensor frames
      The ZOH half-sample is exact. The compute and sensor-pipeline frames are
      assumed, and together they are 9.49 ms at sys's 263 Hz — 3 deg of phase at
      the pitch crossover. Measured end to end by FCS-H1.
  * IMU output low-pass at f_s/4 = 65.9 Hz
      An anti-alias filter must exist and its corner is a design choice nobody has
      made yet. Placed at a quarter of the loop rate, which is the usual compromise
      between alias rejection and phase.
  * Gyro angle random walk 0.15 deg/rt-h, accel VRW 0.08 mg/rt-Hz
      Class figures for the tactical MEMS grade sys selects. sys carries the BIAS
      figures; the NOISE densities are added here because a control law has to know
      what it is amplifying. Datasheet item.
  * Structural damping zeta_s = 0.020
      First wing bending, wet-laid CFRP with bonded joints. Band 0.01-0.03. It sets
      the height of the resonance and therefore the notch depth; GVT item (FCS-H3).
  * Aeroservoelastic gain gamma = 10 at the design point (band 3-100)
      The ratio of the structural to the rigid response at the wing frequency, as
      seen by the rate gyro when the surface drives it. It CANNOT be computed from
      flutter's cantilever model, which has no fuselage and no root reaction.
      Section 5 reports the answer as a function of gamma and gives the gamma at
      which the notch becomes mandatory; FCS-H2 measures it.
  * Notch shape zeta_num 0.03 / zeta_den 0.60
      Depth -26.0 dB and -3 dB width 13.8 Hz follow from these two numbers. The
      width is chosen to cover BOTH published estimates of the wing frequency; the
      depth is chosen to leave the MIL-F-9490D structural margin at the worst
      assumed gamma.
  * Washout time constant 4.0 s on the yaw damper
      Long against the dutch roll (2.3 s period at worst) and short against a
      steady turn, so the damper cannot fight a commanded heading change.
  * Dutch-roll damping target 0.50
      A design target, not a requirement: MIL-F-8785C Level 1 needs far less.
      Section 3d reports that it is NOT reachable inside the MIL-F-9490D margins at
      all, and section 4 that the envelope scale-back moves the damper further from
      it still, so nothing in this file depends on the value.
  * Short-period damping NOMINAL target 0.80 — the starting point of a search, no longer an adopted number
      This is the target the previous revision placed to. It is NOT what this
      revision adopts: section 3b-iii SELECTS the target by the rule 'the largest
      target, not exceeding the nominal, for which both the normal state and the
      attitude-loop-open degraded state meet MIL-F-9490D at every point of the
      sweep', and reports the search. The nominal survives here only as the upper
      end of that search, and the adopted value is derived, printed and
      re-derivable by running the file.
  * Outer/inner crossover separation 3, guidance separation 3
      Standard cascade practice. Imposed as a design rule; the margins that result
      are computed, and where the imposed separation fails the margins the gain is
      backed off instead.
  * Engine throttle-to-thrust lag 0.8 s
      A small two-stroke with a fixed-pitch propeller. Band 0.4-1.5 s. It sets the
      airspeed loop's bandwidth and nothing else. Dyno item.
  * Thrust slope dT/d(throttle) = the trim thrust itself
      i.e. full throttle doubles trim thrust. Layer 1 publishes a propulsion match
      but not a throttle characteristic, so the SLOPE is assumed. It scales the
      speed-loop gain and does not affect any margin quoted elsewhere.
  * Monitor detection 3 frames + 20 ms to remove servo power
      The hardover safety case in section 7b rests entirely on this being smaller
      than the time to the alpha limit, and the margin is reported as a ratio
      rather than asserted. FCS-H5 measures it.
  * Undetected sensor faults: 1.0 deg/s gyro bias, 5.0 deg attitude error
      Representative of what a dual fail-passive architecture can hide below its
      disagreement threshold. Used to SIZE that threshold, not to claim it.
  * Lost-link confirmation 10 s
      Long enough not to trip on a bank-angle blockage (sys's own fade budget
      carries 4 dB for exactly that), short enough that the aircraft does not fly
      far uncommanded.
  * Alpha limiter at 90% of CL_max
      The margin between the limiter and the stall. Layer 1's CL_max is itself an
      estimate, so this margin is protecting an estimate; it is the number FCS-V6
      has to justify.
  * Operational bank limit 45 deg for the turn-performance table
      The aerodynamic limit is higher at every point (section 6). 45 deg is a
      surveillance-turn convention, not a computed constraint.
  * Geo-fence 1 km horizontal / 300 m vertical in FTS-4
      Placeholder numbers for an operating-volume clearance that does not exist in
      any layer. They must come from the range safety case.

========================================================================================
NOT IN THIS MODULE — what is still open
========================================================================================
  - a nonlinear 6-DOF simulation: every loop here is closed on a LINEAR model at a
    trim point
  - fuselage, fin and tailplane structural modes — no layer has them, and the
    elevator and rudder loops are checked against a WING mode
  - the aeroservoelastic gain gamma, which needs a GVT with the servos powered and
    cannot come from a cantilever model
  - software architecture, scheduling, partitioning and the DAL allocation sys says
    no layer makes
  - the third channel or dissimilar monitor that would make the architecture
    fail-operational instead of fail-passive
  - gust and turbulence response as a ride-quality and load case, as opposed to the
    alpha-margin check in section 7
  - high-alpha, post-stall and spin behaviour, and the recovery law FCS-V6 demands
  - engine-out control and the asymmetric-store release transient

selfcheck: PASS
```

</details>

*Related:* [26-M Flight Dynamics](/chapters/fischer26m-flight-dynamics.html) · [26-M Systems](/chapters/fischer26m-systems.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Systems](/chapters/fischer26m-systems.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
