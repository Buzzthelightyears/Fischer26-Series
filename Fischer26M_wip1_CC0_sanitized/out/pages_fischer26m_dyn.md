<a id="fischer26m-dyn"></a>
<!-- page: /chapters/fischer26m-flight-dynamics.html | slug: fischer26m-flight-dynamics -->

```yaml
id: "F.M-DYN"
title: Fischer 26-M — Flight Dynamics, Hinge Moments and Actuation
cluster: FISCHER26
source: /chapters/fischer26m-flight-dynamics.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD"]
status: reference
trl: 2
```

## Fischer 26-M — Flight Dynamics, Hinge Moments and Actuation

*Source page:* `/chapters/fischer26m-flight-dynamics.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-DYN

*Summary:* Mass moments of inertia from layer 1's own mass items, the full dimensional derivative set, linearised longitudinal and lateral-directional models at three flight conditions across the CG envelope and per load-out, eigenvalues solved in pure stdlib, every mode graded against MIL-F-8785C, hinge moments from thin-aerofoil theory, and a servo specification derived from both. Computed by `fischer26m_dyn.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M is **dynamically well behaved and its worst grade anywhere in the envelope is Level 2** — but for two quite different reasons, and only one of them is a deficiency. The short period is Level 2 at **every** point on an UPPER bound: damping is 0.56–0.87 (Level 1 throughout) and the grade is lost entirely on CAP reaching 3.77 1/s² against a 3.6 ceiling that exists to stop an aircraft feeling abrupt **to a pilot there isn't one of**. The **spiral is genuinely divergent** in every recovery-entry case, worst time to double 15.2 s, and that becomes a hard autopilot requirement. Three findings go back upstream: layer 2's **C_l,β omits the vertical tail** (26% of the true total), its **`MIN_PLY` is assigned twice and the prepreg value wins** in a file that spends a paragraph ruling prepreg out, and — **now closed upstream** — layer 1's missing actuation mass and power line. Layer 1 carries both, at this module's numbers and at the wing station this module recommended, so §5b reports the delta as *already incorporated* and adds nothing. What that mounting decision is worth is the finding that survives: at the empennage the same servos put the aft static margin at **3.30%** against a 5% gate instead of 7.39%. The phugoid tells the same story from the other end — at 52.22 kg its period runs up to 1.54× Lanchester, and that ratio is a monotone function of static margin, not of speed, drag or thrust.

### 1. Inertias — layer 1 gives x, this module supplies y and z

Layer 1's weight statement has a mass and an arm for every item and nothing else, because a one-axis CG envelope needs nothing else. An inertia tensor needs three axes, so the vertical and lateral station of each item is an **assumption of this module, not of layer 1**, listed item by item and swept.

| Load-out | Mass | CG | I_xx | I_yy | I_zz | I_xz |
|---|---|---|---|---|---|---|
| full stores, full fuel | 52.22 kg | 29.5% MAC | 14.65 | 15.12 | 27.47 | 1.462 |
| full stores, half fuel | 49.92 kg | 30.5% MAC | 14.64 | 15.08 | 27.44 | 1.446 |
| half stores (fwd pair) | 42.72 kg | 26.2% MAC | 14.33 | 14.63 | 27.07 | 1.609 |
| stores expended | 35.62 kg | 36.3% MAC | 13.95 | 13.68 | 26.28 | 1.231 |
| empty fuel, no stores | 34.22 kg | 37.4% MAC | 13.93 | 13.63 | 26.25 | 1.206 |

All in kg·m² about the CG, body axes. The five load-outs **are** layer 1's release sequence, so their CG column spans layer 2's envelope exactly: 26.2% to 37.4% MAC against `sd._cg_envelope()`'s 26.2%/37.4%. The module's `selfcheck()` asserts that identity rather than trusting it — splitting layer 1's single "tail surfaces + booms" item into a tailplane, a fin and a boom is exactly the kind of change that silently moves a centroid, and here it does not.

Against Roskam Part V's radius-of-gyration correlation for the single-engine propeller class (R_x 0.25, R_y 0.38, R_z 0.39) the item-by-item sums come out at 0.72× in roll, 1.39× in pitch and 1.01× in yaw. The correlation is built on **manned** light aircraft, where the payload is a person sitting on the CG; the 26-M carries 27% of its mass as fuselage-buried stores within ±0.28 m of the CG. The disagreement is the expected shape and is reported rather than smoothed. Nothing downstream consumes the correlation.

I_xx is the only inertia sensitive to this module's own z assumptions — ±50 mm on every fuselage item moves it under 1%, and moves I_yy and I_zz not at all, because those are dominated by x arms that come from layer 1.

### 2. Derivatives — imported where layer 2 has them, derived where it does not

Layer 2 supplies the lift slopes, the neutral point, the tail volumes, the downwash and C_n,β. The rotary and cross derivatives it does not carry are estimated by named methods, each with the uncertainty band it is worth. The **vertical-tail set is derived rather than charted**: a fin at l_v aft of and z_v above the CG sees a local sideslip β_v = β − (2l_v/b)r̂ + (2z_v/b)p̂, and C_y,r, C_y,p, C_n,r, C_n,p, C_l,r and the fin's share of C_l,β and C_l,p all follow by differentiating three lines. Their signs can therefore be *checked* rather than trusted, which matters because two of them decide whether the spiral is stable.

At the cruise condition (26.8 m/s, 3,000 m, 49.92 kg, CG 30.5% MAC):

| Longitudinal | /rad | Lateral-directional | /rad |
|---|---|---|---|
| C_L,α | 5.112 | C_y,β | -0.4676 |
| C_m,α | -0.731 | C_n,β | 0.0603 |
| C_L,q | 5.646 | C_l,β | -0.1035 |
| C_m,q | -8.546 | C_l,p | -0.6875 |
| C_m,α̇ | -2.450 | C_n,r | -0.0700 |
| C_L,α̇ | 0.831 | C_n,p | -0.0587 |
| C_D,α | 0.258 | C_l,r | 0.1660 |
| dT/dV, N/(m/s) | -1.405 | C_y,r | 0.1799 |

### 3. The modes, and the one that goes unstable

Fifteen points — three flight conditions × five load-outs — plus an explicit ballast sweep of the CG at fixed inertia. Eigenvalues by Faddeev–LeVerrier characteristic polynomial and Durand–Kerner roots in pure stdlib complex arithmetic; worst polynomial residual across the whole sweep is 1.5e-11, and `selfcheck()` asserts it along with the trace and determinant identities and conjugate pairing.

MIL-F-8785C **Class I** (the closest class; nothing in the standard is written for a 52.2 kg aircraft), **Category B** for cruise and V_Cmax and **Category C** for the recovery entry — a parachute-recovery entry is a terminal flight phase even though it is not a landing approach.

| Mode | Worst grade | Worst value | Where |
|---|---|---|---|
| Short period | **Level 2** | ω_n 5.22 rad/s, ζ 0.63, CAP 3.77 1/s² | recovery entry, 2S/fw, CG 26.2% |
| Phugoid | Level 1 | ζ 0.049, T 10.5 s | recovery entry, 2S/fw |
| Dutch roll | Level 1 | ω_n 3.96 rad/s, ζ 0.175, ζω_n 0.69 rad/s | VCmax, 4S/ff |
| Roll subsidence | Level 1 | τ_R 0.061 s | recovery entry, 0S/res |
| Spiral | **Level 2** | **divergent**, time to double 15.2 s | recovery entry, 0S/res |

**The short-period Level 2 is not a deficiency, and saying so is the whole point of grading honestly.** Damping runs 0.56–0.87, comfortably Level 1 at all fifteen points. The grade is lost only on CAP exceeding 3.6 1/s², an *upper* bound that exists to protect a pilot from an aircraft that responds too fast. CAP scales as SM·MAC·m·g/I_yy — no speed, no altitude, no wing area — which is why the column barely moves across the envelope. Solved exactly by bisecting on the CG and re-running the eigenproblem, the worst point would need the CG at 27.4% MAC, a static margin of 17.3%, against layer 2's envelope of 7.4%–18.6%. It is **recorded, not remedied**.

**The spiral is a real divergence.** It is convergent at cruise and at V_Cmax and unstable in all 12 recovery-entry cases, worst λ = 0.0458 1/s. The Routh term C_l,β·C_n,r − C_n,β·C_l,r goes from -0.00276 at cruise to -0.00459 at the recovery entry, because C_l,r rises with C_L and the low-speed high-C_L entry is where the balance tips. That is classical behaviour, not a defect of this aircraft — and C_l,r is carried at ±40%, so it is also the dominant uncertainty on the page.

**The phugoid's Level 1 grade is conditional.** A propeller at constant shaft power gives dT/dV = −T/V, and that term supplies most of the damping: at cruise ζ falls from 0.064 with it to 0.033 without — below the 0.04 Level 1 boundary. A governed or closed-loop-throttle installation satisfies it; a **fixed-throttle glide does not**, and the glide case is the one that matters after a flame-out. Verifying the phugoid at idle power is written as a flight-test requirement.

**Roll subsidence is τ_R 0.043–0.061 s**, an order of magnitude inside the Level 1 boundary, because this aircraft has a very large b²/I_xx and a very low wing loading. The consequence is not "excellent roll response". It is that the **airframe is no longer the slow element** — the aileron servo is — which is where section 5's rate requirement comes from.

### 3b. What the modes require of the autopilot

| ID | Requirement | Number |
|---|---|---|
| **DYN-R1** | Roll-attitude hold engaged for the whole recovery entry | bandwidth ≥ 10λ = 0.46 rad/s (0.07 Hz); unaugmented entry is Level 2 and must not be a permitted mode |
| **DYN-R2** | Pitch loop, sensor and actuator bandwidth | ≥ 5 × the fastest airframe mode = 36.2 rad/s (5.8 Hz) |
| **DYN-R3** | Yaw-damper authority (damping itself is **not** required — dutch roll is Level 1 unaugmented, worst ζ 0.175) | ≥ ±25° of rudder, the deflection that holds zero sideslip in layer 2's 15.2 m/s UL5.3 gust (20.7° of sideslip at V_c with layer 2's own K_g 0.636) |

### 4. Hinge moments — computed, not read off a chart

Glauert's thin-aerofoil flap solution gives the vorticity distribution in closed form for both incidence and deflection; the hinge moment is one integral of it, evaluated here by Simpson with 120 Fourier terms (truncation error 2.5e-04). The method **extends for free to an overhang balance** by moving the lower integration limit ahead of the hinge line, which is what makes the balance trade below a calculation rather than a chart lookup.

| Surface | c_f/c | S_f | c_f | ch_α | ch_δ |
|---|---|---|---|---|---|
| elevator | 0.35 | 0.1103 m² | 93 mm | -0.6869 | -0.9885 |
| rudder | 0.35 | 0.1270 m² | 172 mm | -0.6869 | -0.9885 |
| aileron | 0.25 | 0.0974 m² | 102 mm | -0.5653 | -0.9437 |

Thin-aerofoil theory is **inviscid** and therefore overstates both. Layer 2's flap effectiveness τ = 0.55 against this theory's 0.707 at the same chord fraction gives the section's own knock-down of 0.778, and the corrected values are printed alongside — but **the servo is sized on the uncorrected numbers**, so an empirical factor cannot undersize the actuator.

Worst cases, sea level (V_D is an equivalent airspeed in layer 2, so sea level is where the dynamic pressure behind it is largest):

| Surface | Worst case | Hinge moment | At the servo |
|---|---|---|---|
| elevator | full deflection at V_D | 4.04 N·m | 1.98 N·m |
| rudder | full deflection at V_D, beta 0 | 7.77 N·m | 3.81 N·m |
| aileron | full deflection at V_D | 2.48 N·m | 0.97 N·m |

**The rudder is the sizing surface, and the reason is geometry.** The fin runs at aspect ratio 1.5 to keep its span down, so its chord is large: mean rudder chord 172 mm against 93 mm on the elevator, on 1.15× the area. Hinge moment goes as S_f·c_f, so the rudder carries 1.9× the elevator's moment.

An overhang balance is therefore adopted on the rudder alone, at c_b/c_f = 25%, which takes ch_δ from -0.9885 to -0.8319 and the servo torque from 3.81 to 3.20 N·m. ch_δ reaches **zero** — overbalance — at c_b/c_f = 0.70, and nothing may approach it: an overbalanced surface drives itself, and with any free play at all that is a flutter mechanism rather than a saving. Thin-aerofoil theory *overstates* a real balance, which leaks and has finite nose thickness, so measuring ch_δ on the built surface before the servo is frozen is a stated requirement.

### 5. Servo specification

Torque from section 4, rate from section 3. The linkage maps full surface travel onto ±60° of servo arm at 0.85 efficiency, with a constant mechanical advantage assumed — a real differential horn gains ratio toward full deflection, so this is the conservative end.

| Surface | n | Worst H | Servo torque | **Stall required** | Mass | Rate required | Mechanical path @ SF_HINGE 4.45 |
|---|---|---|---|---|---|---|---|
| elevator | 1 | 4.04 N·m | 1.98 N·m | **3.96 N·m (40 kg·cm)** | 0.158 kg | 226°/s | 8.81 N·m |
| rudder | 1 | 6.54 N·m | 3.20 N·m | **6.41 N·m (65 kg·cm)** | 0.256 kg | 226°/s | 14.26 N·m |
| aileron | 2 | 2.48 N·m | 0.97 N·m | **1.95 N·m (20 kg·cm)** | 0.078 kg | 181°/s | 4.33 N·m |

Stall torque is 2.0× the worst aerodynamic hinge moment through the linkage — a practice margin for friction, hinge bind, gust overshoot and datasheet optimism. The **mechanical path** — horn, pushrod, clevis, hinge, bearing, and the servo's own output spline and gear train — carries layer 2's SF_HINGE = 4.45 instead, per STANAG 4703 UL2.3. A servo that cannot *generate* 4.45× the load still has to *survive* it back-driven, so the datasheet line to check is the gear train's peak holding rating, not its stall torque.

The rate criterion is stated rather than assumed: the fastest airframe mode anywhere in section 3 is ω = 7.25 rad/s, the servo bandwidth must be ≥ 5× that = 36.2 rad/s (5.8 Hz), and no rate limit may be reached for a SAS command of 25% of full authority at that frequency. Catalogue servo speeds are quoted **no-load**; a loaded servo delivers roughly half, so the datasheet figure must be at least twice the requirement — and that derating factor is the single weakest number on this page.

**No part number is selected.** What is derived is a class and a specification: 65 kg·cm on the rudder, 40 kg·cm on the elevator and 20 kg·cm on each aileron, all at ≥ 453°/s catalogue speed. Confirming a real servo against its datasheet — including the gear-train holding rating and the backlash-free output stiffness, which hobby-class servos never publish — is a requirement, not a result.

### 5b. The actuation mass and power — already in layer 1

This section used to read *"neither layer 1's `MASS_ITEMS` nor its electrical budget has a servo, linkage or actuator line anywhere"*. **It has both now, and they are this module's numbers.** `pd.M_SERVO_ELEV`, `M_SERVO_RUDD` and `M_SERVO_AIL` come from `servo_report()` at `pd.SERVO_INSTALL_K` = 1.40 installed, and `pd.ELEC_ACTUATION_W` = 23.0 W is inside `pd.ELEC_STEADY_W`. Layer 1 also took the mounting decision this module recommended: **all four servos at `pd.X_SERVO_WING`** = 1.063 m, elevator and rudder driven through pushrods inside the boom.

| | Re-derived here at 52.22 kg | Carried by layer 1 | Residual |
|---|---:|---:|---:|
| Actuation mass, installed | 0.7984 kg | 0.8052 kg | -0.0068 kg |
| Actuation power, average | 22.8 W | 23.0 W | -0.2 W |

**Nothing is added to the weight statement by this section.** The residual is the hinge moments being re-solved at the new trim, and its sign is conservative — layer 1 carries slightly more than this module now sizes. Adding the 0.80 kg again would move the aft CG limit a further 0.52% of MAC and take the aft static margin from 7.39% to 6.87%; that is the cross-audit's **B3**, and it is arithmetic, not aeroplane.

**What this module still owns is not the mass — it is the station.** Mounted at the empennage instead of the carry-through, the same 0.583 kg of elevator and rudder servo puts the aft CG limit at **41.47% MAC** and the aft static margin at **3.30%** against layer 2's 5% gate. The two pushrods and their supports are therefore not a convenience: **they are what the CG envelope is closed with**, and any decision to put a servo back at the surface reopens the aft limit.

On the electrical side the surge is still this module's finding: an all-surface hardover is 95 W against a 23 W average, and on the 282 W terminal equipment load that is 376 W against the 389 W alternator layer 1 now carries — a transient, not a duty point.

### 5c. Requirements for the flutter module

These are requirements, not margins — nothing here computes a flutter speed. Layer 2 already states V_flutter ≥ 1.2 V_D = 44.0 m/s; these are the surface-level conditions that requirement needs to be checkable.

* **FL-R1 static mass balance.** Each surface's CG on or forward of its hinge line unless the flutter module demonstrates the margin with the measured unbalance. 100% balance costs the module's computed balance masses at the worst possible stations for the CG — a real trade, not a formality. The 25% rudder overhang adopted in section 4 already carries mass ahead of the hinge, so the flutter module must be given the overhang **geometry**, not just the area.
* **FL-R2 free play** (MIL-A-8870C, actuator locked, measured at the surface): 0.13° on elevator and aileron, 0.25° on the rudder — which is 0.21 mm and 0.75 mm of trailing-edge motion. Those are millimetre-fraction tolerances on a hand-laid composite hinge line: an assembly and inspection requirement, and the reason the linkage must be ball-jointed and preloaded rather than clevis-pinned with clearance.
* **FL-R3 actuator stiffness.** A flutter model needs the servo's output stiffness, not its torque, and it is not a datasheet number. Verify by static twist test on the built linkage.

### 6. Trim and control power, in the dynamic sense

**Elevator.** Layer 2's positive limit of 4.72 g is gust-set, and its own V-n section shows V_a 36.3 m/s exceeds V_c 26.8 m/s — so the wing stalls at 2.57 g before the elevator can command the design limit at V_c. Both are computed; the manoeuvre limit of 3.8 g at V_c needs 21.6° and the full 4.72 g at V_D needs 15.3°, both inside the 25° limit. The unattainable case is unattainable because of C_L,max, not because of the elevator — which is what layer 2's V-n section already implies.

**Rudder.** Layer 2's finding that there is no crosswind landing case stands: recovery is by parachute, so there is no runway to align with, and a single tractor installation has no engine-out yaw. What remains is coordination (21.8°, 87% of authority, for a 20° aileron roll including adverse yaw and C_n,p) and the side-gust hold (25.2°, 101%). The gust case sizes authority and is the number behind DYN-R3. The aircraft does not *need* to hold zero sideslip in a gust — it weathercocks, and the dutch roll damps it unaided — but a payload that must stay pointed does.

**Aileron.** Layer 2 reports pb/2V = 0.134 against a 0.07 minimum and stops there. Adding the servo: full aileron takes 110 ms at the 181°/s rate requirement, against a roll-mode time constant of 56 ms. Time to 60° of bank at cruise is 0.79 s against the Class I Category B requirement of 1.7 s — Level 1, with the servo, not the airframe, setting it.

**Recovery entry.** Trim at 17.6 m/s (1.30 V_s, 34.2 kg, CG 37.4% MAC) takes a small fraction of elevator authority. What matters there is the flying-qualities half of layer 2's recovery finding: the entry is Category C, the spiral is divergent, and **DYN-R1 must be engaged through canopy deployment, not handed back at it**.

### 7. Upstream findings — reported, not patched

Layers 1 and 2 are not edited by this module. Six defects are recorded with file, line and corrected number:

| ID | Where | Finding |
|---|---|---|
| **UF-1** | `fischer26m_sd.py:592-596` | C_l,β omits the vertical tail: (z_v/b)·C_y,β,v = -0.0273 /rad, 26% of the true total. \|C_l,β/C_n,β\| goes from the published 1.26 to 1.72 — past layer 2's own 1.5 "dutch-roll prone" gate, the gate that was used to cut dihedral from 3° to 2.0°. The geometry is right and the **decision survives; the reason does not.** Section 3 settles it properly: dutch roll is Level 1 everywhere, worst ζ 0.175, so the heuristic was the wrong instrument. |
| **UF-2** | `fischer26m_sd.py:571` | C_m,α is printed as −a_w·SM. The whole-aircraft slope is 5.112 against a_w 4.791 /rad, so C_m,α is understated by 6.7%. Conservative for static stability, **non-conservative for short-period frequency** — which is why it matters here. |
| **UF-3** | `fischer26m_sd.py:336` | `MIN_PLY` is assigned twice: line 161 sets it to the wet-layup 0.30 mm, line 336 overrides it with the prepreg 0.25 mm, and the later assignment wins at import. Every ply count and the web gauge in layer 2 are prepreg counts in a file that spends a paragraph ruling prepreg out. Web 1.20 mm → 1.20 mm; buckling margin +0.07 → **+0.07**; cap 10 plies → 10. Nothing fails, but a shop given the published count would order the wrong material. |
| **UF-4** | `fischer26m_sd.py` reports | C_n,β, C_l,β, the fin lift slope, C_m,δe, C_l,δa and C_l,p are all computed inside report bodies, formatted into a `print()` and discarded. `neutral_point()` returns its values, which is why this module can import *that* and not those. Every re-typed expression here is marked at its definition. **Fix: return a dict, as `neutral_point()` already does.** |
| **UF-5** | `fischer26m_sd.py:645`, `gen_26m_sd_page.py:59` | Aileron inboard station typed as 0.62 where `FRAC_AILERON_B` = 0.38 exists; the page generator types the high-wing C_l,β term as −0.0344 where the module computes -0.03438. They agree today and would diverge silently. |
| **UF-6** | `fischer26m_pd.py` | No actuation mass and no servo electrical load anywhere. Quantified in §5b; the largest change this module makes to the aircraft. |

### 8. What this module does not do

The control laws themselves — gains, filters, notches, schedules · sensor models, noise, latency and actuator nonlinearity · flutter, which consumes §5c · a measured ch_α/ch_δ from a tunnel or a viscous panel code · a real servo datasheet check against §5 · engine-out and control-failure cases including a servo hardover · non-linear high-α, post-stall and spin recovery · aeroelastic corrections to the derivatives, since this file is rigid-body throughout.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_dyn.py` and re-runnable in pure stdlib — no numpy, no scipy, eigenvalues by characteristic polynomial and Durand–Kerner. Methods are classical and named per derivative: Etkin & Reid for the linear models and the rotary tail terms, Roskam Part VI and USAF DATCOM for the wing rotary terms, Roskam Part V for the inertia cross-check, Glauert for the hinge moments, MIL-F-8785C for the grades and MIL-A-8870C for free play. Applying a manned-aircraft flying-qualities standard to a 52.2 kg unmanned aircraft is a judgement and is labelled as one. Every assumption that is neither derived nor cited is listed at the end of the calculator output with what it is worth. Flutter, mass balance, free play and actuator stiffness are stated as **requirements and are not demonstrated**. No 26-M has been built or flown, and no servo part number has been selected.

<details>
<summary>Full calculator output</summary>

```
========================================================================================
1. MASS MOMENTS OF INERTIA — built from layer 1's mass items
========================================================================================
  Layer 1 gives each item a mass and an x-arm and nothing else. The y and z
  below are ASSUMPTIONS OF THIS FILE, not layer 1's, and are listed with their
  reasoning at the end of this section and swept for sensitivity.

  datum x aft of nose tip; y starboard; z up from the fuselage mid-height
  fuselage crown z +160 mm, keel z -160 mm
  wing box centroid z +208 mm  (high wing on the crown)
  fin span 0.738 m, centroid z +455 mm; tailplane span 1.191 m at z +160 mm
  store centres y +115 mm, z -143 mm  (60% buried)

  load-out                       kg  CG %MAC      Ixx      Iyy      Izz      Ixz
                                               kg.m^2   kg.m^2   kg.m^2   kg.m^2
  full stores, full fuel      52.22    29.5%    14.65    15.12    27.47   +1.462
  full stores, half fuel      49.92    30.5%    14.64    15.08    27.44   +1.446
  half stores (fwd pair)      42.72    26.2%    14.33    14.63    27.07   +1.609
  stores expended             35.62    36.3%    13.95    13.68    26.28   +1.231
  empty fuel, no stores       34.22    37.4%    13.93    13.63    26.25   +1.206

  CROSS-CHECK — Roskam Part V Table 3.1 radius-of-gyration correlation
  (single-engine propeller class: Rx 0.25, Ry 0.38, Rz 0.39)
    reference length: span 5.00 m, overall length 2.40 m
                computed    Roskam   ratio
    Ixx            14.65     20.40    0.72
    Iyy            15.12     10.85    1.39
    Izz            27.47     27.17    1.01
    The correlation is for MANNED light aircraft, where the payload is a
    person sitting on the CG and the wing is the heaviest single item. The
    26-M carries 27% of its mass as fuselage-buried stores within +-0.28 m of
    the CG, so it is denser in roll and lighter in pitch/yaw than the class.
    Where the two disagree, the item-by-item sum is the one used downstream;
    the correlation is here to catch an order-of-magnitude error, and it does
    not flag one.

  SENSITIVITY to the z/y assumptions of this file
    all fuselage items +50 mm in z     Ixx  14.72 (+0.6%)  Izz  27.44 (+0.0%)  Ixz +1.474
    all fuselage items -50 mm in z     Ixx  14.61 (-0.2%)  Izz  27.44 (+0.0%)  Ixz +1.419
    Ixx is the sensitive one, as it must be: it is the only inertia with no
    long moment arm to swamp the z assumptions. Iyy and Izz are set by x
    arms that come from layer 1 and are not this file's to assume.

  THE z AND y ASSUMPTIONS OF THIS FILE
    * wing structure z = crown + half the spar-box depth
        high wing, box on the crown; layer 1 fixes the high wing and layer 2 the box depth
    * fin centroid at 40% of fin height above the crown
        area centroid of a tapered fin, not its tip
    * stores at +-(store half-width + half keel) laterally
        the same stack-up layer 1's fuselage-width closure uses
    * store centre 60% buried in the lower skin
        layer 1's STORE_BURY, applied to z instead of only to drag
    * engine, propeller and fuel-system on the waterline
        single tractor installation, thrust line through the fuselage mid-height
    * recovery pack z +50 mm, release gear near the lower skin
        packaging judgement; both are swept in the sensitivity table
    * RF mast cluster 50 mm above the crown
        dorsal dome plus two rotating masts, per layer 1's item note

========================================================================================
2. DIMENSIONAL DERIVATIVES AND THE LINEAR MODELS
========================================================================================
  Stability axes, small-disturbance, level trim. Longitudinal state
  [u, w, q, theta]; lateral-directional [beta, p, r, phi]. Layer 2 supplies
  the lift slopes, the neutral point, the tail volumes, the downwash and
  Cn_beta/Cl_beta; everything else is named below.

  derivative            method / source                                             band
  C_L_alpha             layer 2 wing_lift_slope() + tail term, Etkin 2.4            +-5%
  C_m_alpha             layer 2 neutral_point() and CG envelope               +-8% (NP method)
  C_L_q                 DATCOM 7.1.1.2 wing term + tail 2*a_t*eta*Vh (Etkin        +-15%
                        4.7)
  C_m_q                 tail 2*a_t*eta*Vh*(l_t/c) (Etkin 4.7) + Roskam VI          +-15%
                        eq.10.66 wing
  C_m_alphadot          downwash lag, -C_m_q_tail * de/da (Etkin 4.8)              +-25%
  C_L_alphadot          downwash lag, C_L_q_tail * de/da (Etkin 4.8)               +-25%
  C_D_u, C_L_u, C_m_u   zero at M<0.1 (incompressible); thrust-speed term            n/a
                        carried separately
  C_y_beta              fin panel (derived here) + Roskam VI eq.10.28 body         +-20%
                        term
  C_n_beta              layer 2 stability_report() expression, tail + slender      +-15%
                        body
  C_l_beta              layer 2 dihedral + high-wing terms, PLUS the fin term      +-30%
                        layer 2 omits (see UPSTREAM FINDING)
  C_l_p                 layer 2 control_report() strip estimate + fin term         +-10%
  C_n_r                 fin panel (derived) + Roskam VI eq.10.79 wing profile      +-20%
                        term
  C_n_p                 fin panel (derived) + Etkin wing term -C_L/8               +-40%
  C_l_r                 fin panel (derived) + Etkin wing term C_L/4                +-40%
  C_y_r, C_y_p          fin panel (derived here)                                   +-20%

  THE FIN PANEL, DERIVED RATHER THAN CHARTED
    A fin at l_v aft of and z_v above the CG sees
        beta_v = beta - (2 l_v/b) r_hat + (2 z_v/b) p_hat
    Sideforce Cy_v = -a_v eta_v (S_v/S) beta_v; yawing moment -(l_v/b) Cy_v;
    rolling moment +(z_v/b) Cy_v. Cy_r, Cy_p, Cn_r, Cn_p, Cl_r and the fin
    share of Cl_beta and Cl_p all follow by differentiating those three
    lines, so their signs can be checked instead of trusted.

  ── cruise: V 26.82 m/s, 3000 m, 49.92 kg, CG 30.5% MAC, category B
     rho 0.9091 kg/m^3, q 326.9 Pa, CL 0.599, CD 0.0461, L/D 12.99
     Iyy 15.08, Ixx 14.64, Izz 27.44, Ixz +1.446 kg.m^2
     LONGITUDINAL                     LATERAL-DIRECTIONAL   
     CL_alpha               +5.1121   Cy_beta                -0.4676   /rad
     Cm_alpha               -0.7307   Cn_beta                +0.0603   /rad
     CL_q                   +5.6463   Cl_beta                -0.1035   /rad
     Cm_q                   -8.5463   Cl_p                   -0.6875   /rad
     CL_alphadot            +0.8314   Cn_r                   -0.0700   /rad
     Cm_alphadot            -2.4502   Cn_p                   -0.0587   /rad
     CD_alpha               +0.2577   Cl_r                   +0.1660   /rad
     dT/du (N/(m/s))        -1.4053   Cy_r                   +0.1799   /rad
     dimensional: X_u -0.0844  Z_w -3.149  M_w -0.759  M_q -2.282 1/s
                  Y_v -0.2854  L_p -17.89  N_r -0.971  L_beta -28.88 1/s^2

  ── VCmax: V 33.00 m/s, 3000 m, 52.22 kg, CG 29.5% MAC, category B
     rho 0.9091 kg/m^3, q 495.0 Pa, CL 0.414, CD 0.0373, L/D 11.09
     Iyy 15.12, Ixx 14.65, Izz 27.47, Ixz +1.462 kg.m^2
     LONGITUDINAL                     LATERAL-DIRECTIONAL   
     CL_alpha               +5.1121   Cy_beta                -0.4676   /rad
     Cm_alpha               -0.7796   Cn_beta                +0.0603   /rad
     CL_q                   +5.5546   Cl_beta                -0.1036   /rad
     Cm_q                   -8.5275   Cl_p                   -0.6875   /rad
     CL_alphadot            +0.8314   Cn_r                   -0.0663   /rad
     Cm_alphadot            -2.4502   Cn_p                   -0.0354   /rad
     CD_alpha               +0.1780   Cl_r                   +0.1198   /rad
     dT/du (N/(m/s))        -1.4000   Cy_r                   +0.1805   /rad
     dimensional: X_u -0.0804  Z_w -3.698  M_w -0.994  M_q -2.795 1/s
                  Y_v -0.3358  L_p -22.01  N_r -1.132  L_beta -43.78 1/s^2

  ── recovery entry: V 17.59 m/s, 0 m, 34.22 kg, CG 37.4% MAC, category C
     rho 1.2250 kg/m^3, q 189.5 Pa, CL 0.708, CD 0.0485, L/D 14.60
     Iyy 13.63, Ixx 13.93, Izz 26.25, Ixz +1.206 kg.m^2
     LONGITUDINAL                     LATERAL-DIRECTIONAL   
     CL_alpha               +5.1121   Cy_beta                -0.4676   /rad
     Cm_alpha               -0.3779   Cn_beta                +0.0603   /rad
     CL_q                   +6.3076   Cl_beta                -0.0996   /rad
     Cm_q                   -8.7116   Cl_p                   -0.6862   /rad
     CL_alphadot            +0.8314   Cn_r                   -0.0692   /rad
     Cm_alphadot            -2.4502   Cn_p                   -0.0749   /rad
     CD_alpha               +0.3047   Cl_r                   +0.1907   /rad
     dT/du (N/(m/s))        -1.3068   Cy_r                   +0.1756   /rad
     dimensional: X_u -0.1146  Z_w -4.062  M_w -0.384  M_q -2.274 1/s
                  Y_v -0.3680  L_p -16.59  N_r -0.888  L_beta -16.95 1/s^2

========================================================================================
3. DYNAMIC MODES AND HANDLING QUALITIES
========================================================================================
  MIL-F-8785C, CLASS I (small light aeroplanes — the 26-M at 52.2 kg is far
  below the class ceiling, and no standard is written for its weight).
  CATEGORY B for cruise and VCmax (non-terminal); CATEGORY C for the
  recovery entry, on the grounds that a parachute-recovery entry is a
  terminal flight phase even though it is not a landing approach.
  Eigenvalues: Faddeev-LeVerrier characteristic polynomial + Durand-Kerner
  roots, pure stdlib complex arithmetic. Worst polynomial residual is
  printed below and asserted in selfcheck().

  load-out codes:
    4S/ff   full stores, full fuel    launch, the heaviest case
    4S/hf   full stores, half fuel    design cruise
    2S/fw   half stores (fwd pair)    aft pair released first, per layer 1
    0S      stores expended           egress
    0S/res  empty fuel, no stores     recovery, reserve only

  cond     l/o        V    CG  w_sp  z_sp   CAP   z_ph  T_ph  w_dr  z_dr  tauR  T2sp  levels
                    m/s  %MAC rad/s       1/s^2            s rad/s           s     s  sp/ph/dr
                                                                                        /rl/sr
  cruise   4S/ff  26.82 29.5%  5.27  0.56  3.41 +0.063  13.8  3.36 0.193 0.056  32.0  1/1/1/1/1
  cruise   4S/hf  26.82 30.5%  5.18  0.59  3.15 +0.064  14.0  3.35 0.191 0.056  35.3  1/1/1/1/1
  cruise   2S/fw  26.82 26.2%  5.89  0.56  3.48 +0.071  13.8  3.33 0.192 0.055  61.0  1/1/1/1/1
  cruise   0S     26.82 36.3%  4.89  0.78  2.00 +0.083  16.4  3.34 0.190 0.053  95.0  1/1/1/1/1
  cruise   0S/res 26.82 37.4%  4.78  0.82  1.83 +0.093  17.1  3.33 0.190 0.053 115.9  1/1/1/1/1
  VCmax    4S/ff  33.00 29.5%  6.48  0.56  3.40 +0.090  17.0  3.96 0.175 0.045 318.8  1/1/1/1/1
  VCmax    4S/hf  33.00 30.5%  6.37  0.58  3.14 +0.094  17.3  3.95 0.175 0.045 771.3  1/1/1/1/1
  VCmax    2S/fw  33.00 26.2%  7.25  0.56  3.48 +0.106  17.0  3.95 0.182 0.044  conv  1/1/1/1/1
  VCmax    0S     33.00 36.3%  6.01  0.78  1.99 +0.126  20.2  3.98 0.184 0.043  conv  1/1/1/1/1
  VCmax    0S/res 33.00 37.4%  5.86  0.82  1.82 +0.138  21.2  3.97 0.186 0.043  conv  1/1/1/1/1
  recovery 4S/ff  21.73 29.5%  5.15  0.63  3.68 +0.055  11.6  3.24 0.244 0.052  20.3  2/1/1/1/1
  recovery 4S/hf  21.25 30.5%  4.97  0.65  3.42 +0.055  11.6  3.17 0.246 0.053  19.7  1/1/1/1/2
  recovery 2S/fw  19.65 26.2%  5.22  0.63  3.77 +0.049  10.5  2.98 0.256 0.056  19.0  2/1/1/1/2
  recovery 0S     17.95 36.3%  4.11  0.84  2.34 +0.059  11.9  2.78 0.260 0.060  15.5  1/1/1/1/2
  recovery 0S/res 17.59 37.4%  3.97  0.87  2.18 +0.069  12.3  2.73 0.262 0.061  15.2  1/1/1/1/2

  worst characteristic-polynomial residual |p(lambda)| = 1.51e-11

  ── WORST CASE, MODE BY MODE
    short period     LEVEL 2   w_n 5.22 rad/s, zeta 0.63, CAP 3.77 1/s^2
                     at recovery entry, half stores (fwd pair), CG 26.2% MAC, cat C
    phugoid          LEVEL 1   zeta +0.049, T 10.5 s
                     at recovery entry, half stores (fwd pair), CG 26.2% MAC, cat C
    dutch roll       LEVEL 1   w_n 3.96 rad/s, zeta 0.175, zeta*w_n 0.69 rad/s
                     at VCmax, full stores, full fuel, CG 29.5% MAC, cat B
    roll subsidence  LEVEL 1   tau_R 0.061 s
                     at recovery entry, empty fuel, no stores, CG 37.4% MAC, cat C
    spiral           LEVEL 2   DIVERGENT, time to double 15.2 s
                     at recovery entry, empty fuel, no stores, CG 37.4% MAC, cat C

    OVERALL WORST GRADE ANYWHERE IN THE ENVELOPE: LEVEL 2

  ── WHY THE SHORT PERIOD IS LEVEL 2, AND WHY IT IS NOT A DEFICIENCY
    Damping is Level 1 at every point in the table. The grade is lost
    entirely on CAP exceeding the 3.6 1/s^2 UPPER bound, which exists to
    stop an aircraft feeling abrupt to a PILOT. There is no pilot.
    CAP also has a scaling worth writing down, because it explains why
    the column barely moves with speed: with w_sp^2 ~ -M_w*u0 and
    n/alpha = qS*CL_alpha/(mg), the dynamic pressure cancels and
        CAP ~ SM * MAC * m * g / Iyy
    — no speed, no altitude, no wing area. It is a SCALING, not the
    answer: dropping the Z_w*M_q term costs the numbers below, so every
    grade in the table uses the exact eigenvalue instead.
      cruise         4S/hf   SM 14.3%  CAP exact  3.15  scaling  2.39  (-24%)
      recovery entry 0S/res  SM  7.4%  CAP exact  2.18  scaling  0.94  (-57%)

    Solved EXACTLY (bisection on the CG, re-running the eigenproblem):
    at the worst point (recovery entry, 2S/fw, CAP 3.77) the CG would
    have to move to 27.4% MAC, a static margin of 17.3%, against layer 2's
    envelope of 7.4% to 18.6%. That is -9.9% of MAC aft of the aft limit,
    which would put the release sequence and the trim study back in play
    for no benefit an unmanned aircraft can collect.
    RECORDED as Level 2 on an UPPER bound, not remedied. If a future
    revision moves the CG aft for another reason, 27.4% MAC is the
    station at which pitch response stops being too quick and starts
    being too slow.

  ── THE PHUGOID AND THE THRUST-SPEED TERM
    A propeller at constant shaft power gives T = eta*P/V, so dT/dV = -T/V.
    That term is most of the phugoid's damping and switching it off is the
    honest way to show how much of the answer rests on it (Etkin 6.3).
    case                      zeta with dT/du  zeta without    T, s
    cruise 4S/ff                        0.063         0.033    13.8
    cruise 4S/hf                        0.064         0.033    14.0
    recovery entry 4S/ff                0.055         0.025    11.6
    Without it the phugoid is still convergent but drops below the 0.04
    Level 1 boundary in the cruise cases, so the Level 1 phugoid grade is
    CONDITIONAL on the engine holding power as speed changes. A governed
    or closed-loop-throttle installation satisfies that; a fixed-throttle
    glide does not, and the glide case is the one that matters on a
    flame-out. REQUIREMENT: verify the phugoid at idle power in flight test.

  ── THE PHUGOID PERIOD AGAINST LANCHESTER, AND WHY THE BAND MOVED
    Classical (Lanchester) T = pi*sqrt(2)*V/g — in the imperial form the
    familiar T = 0.138*V with V in ft/s. This module's selfcheck used to
    bound period/T_Lanchester inside a FIXED 0.90-1.50 band. At the
    52.22 kg re-baseline that assertion FIRES, and the reason is not
    an error in either number:
    case                          V  T_Lanch  computed   ratio      SM  coupled  c/comp
    cruise 4S/ff              26.82    12.15     13.82   1.138   15.2%    13.77   0.996
    cruise 4S/hf              26.82    12.15     14.02   1.154   14.3%    13.96   0.996
    cruise 2S/fw              26.82    12.15     13.80   1.136   18.6%    13.74   0.996
    cruise 0S                 26.82    12.15     16.38   1.348    8.5%    16.26   0.993
    cruise 0S/res             26.82    12.15     17.15   1.411    7.4%    17.00   0.992
    VCmax 4S/ff               33.00    14.95     17.02   1.139   15.2%    16.94   0.995
    VCmax 4S/hf               33.00    14.95     17.26   1.155   14.3%    17.17   0.995
    VCmax 2S/fw               33.00    14.95     17.01   1.138   18.6%    16.90   0.994
    VCmax 0S                  33.00    14.95     20.19   1.351    8.5%    20.00   0.990
    VCmax 0S/res              33.00    14.95     21.16   1.415    7.4%    20.92   0.989
    recovery entry 4S/ff      21.73     9.84     11.64   1.182   15.2%    11.58   0.995
    recovery entry 4S/hf      21.25     9.63     11.59   1.204   14.3%    11.52   0.994
    recovery entry 2S/fw      19.65     8.90     10.51   1.180   18.6%    10.45   0.994
    recovery entry 0S         17.95     8.13     11.85   1.457    8.5%    11.69   0.987
    recovery entry 0S/res     17.59     7.97     12.25   1.538    7.4%    12.08   0.985
    Across the sweep the ratio runs 1.14 to 1.54, and it does not correlate
    with speed, with L/D or with the thrust-speed term — it correlates with
    the STATIC MARGIN, monotonically: 7.4% SM gives 1.54, 18.6% SM gives 1.14.
    The mechanism is derived in phugoid_pitch_coupling(): Lanchester holds
    the pitch axis infinitely stiff, so its restoring term is the whole
    2L/V. A real aeroplane must change incidence to change lift, and with
    quasi-steady pitch the effective inertia becomes
      D = u0 + Z_q - Z_w*M_q/M_w,  T/T_Lanchester = sqrt(D/u0)
    At the worst point (recovery entry, 0S/res, SM 7.4%): D = 40.4 m/s against
    u0 = 17.59, so sqrt(D/u0) = 1.515 against a measured 1.538.
    Worst disagreement between the derived correction and the exact 4x4
    eigenvalue anywhere in the sweep: 1.5%.

    VERDICT ON THE SELFCHECK — and it is BOTH of the candidate answers.
    (a) The band was never a property of the aeroplane. sqrt(D/u0) is 1.14
        even at the most forward CG in the sweep (18.6% SM), so the
        band's LOWER bound of 0.90 was unreachable at any load-out: it
        could only ever fire in one direction.
    (b) The mode has genuinely moved. It moved because the CG envelope
        moved: the re-baseline put the aft limit at 37.4% MAC against a
        44.8% neutral point — 7.4% of static margin — and the phugoid
        period at that CG is 1.35x what it is at the forward limit.
        A phugoid 54% longer than Lanchester is not a defect; it is
        what 7.4% of static margin sounds like.
    The check is now made against the derived pitch-coupled estimate,
    which carries the static margin explicitly, plus the one-sided bound
    theory does guarantee (period > Lanchester, always).
    THE REAL FINDING IS NOT THE PERIOD. A phugoid of 21 s is slow enough
    that an autopilot never notices it. The finding is the number the
    ratio is a proxy for: 7.4% static margin at the aft limit, against
    layer 2's own 5% gate. The margin the phugoid is reporting is the
    same margin section 5b's F1 pushrods are what buys.

  ── ROLL SUBSIDENCE IS NOT THE LIMIT ON ROLL RESPONSE
    tau_R from the 4x4 is 0.0561 s; the single-DOF
    estimate -1/L_p is 0.0559 s (+0.3%).
    Both are an order of magnitude faster than the 1.4 s Level 1 boundary,
    because this aircraft has a very large b^2/Ixx and a very low wing
    loading. The consequence is not 'excellent roll response': it is that
    the AIRFRAME is no longer the slow element. Roll response will be set
    by how fast the aileron servo can move, which is section 5's problem,
    and the servo rate requirement there is derived from exactly this.

  ── SPIRAL: THE ONE MODE THAT GOES UNSTABLE
    The spiral is convergent at cruise and at VCmax and DIVERGENT in every
    recovery-entry case (12 of 15 points). The criterion is the
    classical Routh term Cl_beta*Cn_r - Cn_beta*Cl_r:
      cruise          4S/hf   Cl_b*Cn_r +0.00724  Cn_b*Cl_r +0.01000  E -0.00276  DIVERGENT
      recovery entry  0S/res  Cl_b*Cn_r +0.00690  Cn_b*Cl_r +0.01149  E -0.00459  DIVERGENT
    Cl_r rises with CL, so the low-speed high-CL recovery entry is exactly
    where the balance tips. That is the classical behaviour and it is not
    a defect of this aircraft; it is why the requirement below exists.

  ── CG ENVELOPE, HELD AT ONE LOAD-OUT (ballast shift, inertias fixed)
    The load-out table above already spans layer 2's envelope exactly —
    its CG column runs 26.2% to 37.4% against sd._cg_envelope()'s 26.2%/37.4%.
    Below, the mass and inertia are frozen at the cruise load-out and only
    the CG moves, which separates the CG effect from the load-out effect.
      CG %MAC     SM   w_sp   z_sp    CAP  lvl    z_ph  T2 spiral  lvl
        26.2%  18.6%   5.72   0.53   3.83    2  +0.065     37.3 s    1
        31.8%  13.0%   5.01   0.61   2.94    1  +0.065     34.7 s    1
        37.4%   7.4%   4.19   0.73   2.05    1  +0.073     32.5 s    1

========================================================================================
3b. WHAT THE MODES REQUIRE OF THE AUTOPILOT
========================================================================================
  Every Level 2 grade and every divergence above becomes a numbered
  requirement here. None of them is closed in this file.

  DYN-R1  ROLL-ATTITUDE HOLD (wing leveller), spiral divergence
    Worst divergence  lambda = +0.0458 1/s, time to double 15.2 s,
    at recovery entry, empty fuel, no stores, V 17.6 m/s.
    Grade LEVEL 2 against the Category C Level 1 minimum of 20 s.
    REQUIREMENT: a roll-attitude hold engaged for the whole recovery
    entry, closed-loop bandwidth >= 10 x the divergence rate
    = 0.46 rad/s (0.07 Hz). That is an undemanding loop —
    the mode doubles in 15 s — and the requirement is really that it
    is ENGAGED, not that it is fast. An unaugmented recovery entry is
    Level 2 and must not be a permitted mode of operation.

  DYN-R2  PITCH LOOP BANDWIDTH, not pitch STABILITY
    The short period needs no augmentation to be stable: damping is
    0.56-0.87 across the envelope, Level 1 throughout.
    It is fast, though: worst-case w_sp = 7.25 rad/s (1.15 Hz).
    REQUIREMENT: any pitch loop, and the sensor and actuator inside it,
    must run at >= 5 x that = 36.2 rad/s (5.8 Hz)
    or it will chase the short period instead of damping it. That number
    is carried into the servo bandwidth requirement in section 5.

  DYN-R3  YAW DAMPER — not required for stability, required for gusts
    Dutch roll is Level 1 unaugmented at every point: worst zeta 0.175
    against the Category B Level 1 minimum 0.08, worst zeta*w_n 0.63 against 0.15.
    So no yaw damper is needed to make the aircraft flyable. The case that
    does need rudder authority is the STANAG 4703 side gust: layer 2's
    UL5.3 gust of 15.2 m/s at Vc, with layer 2's own alleviation
    factor Kg = 0.636, is a sideslip of 20.7 deg at 27 m/s.
    The rudder deflection that holds it is computed in section 5 and is
    the number a yaw damper must be able to command, not the damping.

========================================================================================
4. HINGE MOMENTS — Glauert thin-aerofoil theory, integrated here
========================================================================================
  Method: the flap vorticity distribution in closed form, its moment about
  the hinge integrated by Simpson with 120 Fourier terms. INVISCID, so the
  derivatives are LARGER in magnitude than a real thick sealed section shows.
  Layer 2's flap effectiveness tau = 0.55 against this theory's 0.707 for the
  same 35% chord gives the section's own knock-down factor 0.778; the
  corrected derivatives are printed but THE SERVO IS SIZED ON THE UNCORRECTED
  ONES, so an empirical factor cannot undersize the actuator.

  AERODYNAMIC BALANCE: none assumed (plain, sealed gap, no overhang, no
  tab). That is the conservative and the simplest choice for a composite
  UAV; the effect of adding an overhang is computed below rather than
  asserted, because the rudder needs it.

  surface     c_f/c  S_f m^2   c_f m  ch_alpha  ch_delta           (corrected)
  elevator     0.35   0.1103  0.0926   -0.6869   -0.9885      -0.5346 / -0.7693
  rudder       0.35   0.1270  0.1722   -0.6869   -0.9885      -0.5346 / -0.7693
  aileron      0.25   0.0974  0.1025   -0.5653   -0.9437      -0.5106 / -0.8523
  series truncation error on ch_delta 2.5e-04 — converged

  Load cases at sea level: q(V_D 36.7 m/s) = 823 Pa, q(Vc 27 m/s) = 441 Pa.
  Gust: layer 2's UL5.3 15.2 m/s at Vc with its own Kg 0.636 -> 20.7 deg.

  ELEVATOR  1 off, 1103 cm^2 total, limit 25 deg
    case                                     alpha/beta   delta      Ch    H N.m  servo N.m
    full deflection at V_D                         -4.1   -25.0  +0.480    +4.04       1.98
    trim, fwd CG @ 1.15 Vs                         +1.1    -8.8  +0.139    +0.32       0.16
    trim, fwd CG @ cruise                          -3.6    -0.3  +0.049    +0.33       0.16
    trim, aft CG @ 1.15 Vs                         +1.1    -1.1  +0.006    +0.01       0.01
    trim, aft CG @ cruise                          -3.6    +2.3  +0.004    +0.02       0.01
    15.2 m/s gust at Vc, elevator at trim         +17.1    +2.3  -0.244    -1.10       0.54
    WORST: full deflection at V_D  ->  H +4.04 N.m, servo 1.98 N.m
           with the empirical knock-down applied: H +3.14 N.m  (-22%)

  RUDDER  1 off, 1270 cm^2 total, limit 25 deg
    case                                     alpha/beta   delta      Ch    H N.m  servo N.m
    full deflection at V_D, beta 0                 +0.0   -25.0  +0.431    +7.77       3.81
    full deflection at V_D, beta 5 deg             +5.0   -25.0  +0.371    +6.69       3.28
    trim, symmetric flight                         +0.0    +0.0  -0.000    -0.00       0.00
    15.2 m/s side gust at Vc, rudder centred      +20.7    +0.0  -0.248    -2.39       1.17
    WORST: full deflection at V_D, beta 0  ->  H +7.77 N.m, servo 3.81 N.m
           with the empirical knock-down applied: H +6.04 N.m  (-22%)

  AILERON  2 off, 1947 cm^2 total, limit 20 deg
    case                                     alpha/beta   delta      Ch    H N.m  servo N.m
    full deflection at V_D                         +2.8   -20.0  +0.302    +2.48       0.97
    trim, fwd CG @ 1.15 Vs (aileron neutral)      +10.1    +0.0  -0.100    -0.23       0.09
    trim, fwd CG @ cruise (aileron neutral)        +3.4    +0.0  -0.034    -0.23       0.09
    trim, aft CG @ 1.15 Vs (aileron neutral)      +10.1    +0.0  -0.100    -0.23       0.09
    trim, aft CG @ cruise (aileron neutral)        +3.4    +0.0  -0.034    -0.23       0.09
    15.2 m/s gust at Vc, 20 deg aileron           +24.1   -20.0  +0.092    +0.40       0.16
    WORST: full deflection at V_D  ->  H +2.48 N.m, servo 0.97 N.m
           with the empirical knock-down applied: H +2.24 N.m  (-10%)

========================================================================================
5. SERVO SIZING — torque from section 4, rate from section 3
========================================================================================
  Linkage: surface travel 25 deg mapped onto +-60 deg of servo arm,
  efficiency 0.85 (horn, pushrod, bearings). Constant mechanical
  advantage ASSUMED: a real differential horn gains ratio toward full
  deflection, so this is the conservative end of the linkage design.

  RATE AND BANDWIDTH CRITERION
    The servo must be several times faster than the aerodynamics it acts
    on. The fastest airframe mode anywhere in section 3 is w = 7.25 rad/s
    (1.15 Hz). CRITERION: closed-loop servo bandwidth >= 5 x that
    = 36.2 rad/s = 5.8 Hz (-3 dB, under load), and no rate limit
    reached for a SAS command of 25% of full authority at that
    frequency. Rate follows as amplitude x frequency:
      surface    authority   command    rate req    at 10%    at 50%
      elevator         25d      6.2d        226d/s       91d/s      453d/s
      rudder           25d      6.2d        226d/s       91d/s      453d/s
      aileron          20d      5.0d        181d/s       72d/s      362d/s
    Servo rate at the OUTPUT ARM is that divided by the linkage ratio,
    i.e. multiplied by 2.4 for the 25 deg surfaces.
    Catalogue servo speeds are quoted NO-LOAD at 60 deg; a loaded servo
    delivers roughly half of it, so the datasheet figure must be at least
    twice the requirement. That factor is ASSUMED and is the single
    weakest number in this section.

  THE RUDDER IS THE SIZING SURFACE, AND THE REASON IS GEOMETRY
    The fin runs at AR 1.5 to keep its span down, so its chord is large:
    mean rudder chord 172 mm against 93 mm on the elevator, on a
    similar area. Hinge moment goes as S_f * c_f, so the rudder carries
    1.9x the elevator's moment for 1.15x its area.

  AERODYNAMIC BALANCE TRADE — rudder only
    overhang c_b/c_f      ch_delta   H at V_D  servo N.m  stall req
    0.00                   -0.9885       7.77       3.81       7.61
    0.10                   -0.9580       7.53       3.69       7.38
    0.20                   -0.8835       6.94       3.40       6.81
    0.25                   -0.8319       6.54       3.20       6.41  <- ADOPTED
    0.30                   -0.7721       6.07       2.97       5.95
    0.40                   -0.6263       4.92       2.41       4.82
    ch_delta reaches ZERO (overbalance) at c_b/c_f = 0.70. Nothing may
    approach it: an overbalanced surface drives itself, and with any
    free-play at all that is a flutter mechanism, not a saving.
    ADOPTED 25% overhang, sealed. HONEST LABEL: thin-aerofoil
    theory OVERSTATES a real balance, which leaks and has finite nose
    thickness. REQUIREMENT: measure ch_delta on the built surface before
    the servo is frozen, and size to the measured value.

  SERVO SPECIFICATION — per surface
    stall torque = 2.0 x worst aerodynamic hinge moment through
    the linkage (covers friction, hinge bind, gust overshoot and datasheet
    optimism). The MECHANICAL PATH — horn, pushrod, clevis, hinge, bearing
    and the servo's own output spline and gear train — carries layer 2's
    SF_HINGE = 4.45 instead, per STANAG 4703 UL2.3.

    surface     n   H N.m   T_srv stall req   kg.cm  mass kg  path N.m
    elevator    1    4.04    1.98      3.96    40.4    0.158      8.81
    rudder      1    6.54    3.20      6.41    65.3    0.256     14.26
    aileron     2    2.48    0.97      1.95    19.8    0.078      4.33
    TOTAL       4                                      0.570
    A servo that cannot GENERATE 4.45 x the load still has to SURVIVE it
    back-driven, so the datasheet line to check is the gear train's peak
    holding rating, not its stall torque.

========================================================================================
5b. ACTUATION MASS AND POWER vs LAYERS 1-2
========================================================================================
  surface     n  mass kg  installed  I peak A  P peak W  I avg A  P avg W
  elevator    1    0.158      0.222      3.56      26.4     0.85      6.3
  rudder      1    0.256      0.359      5.77      42.7     1.37     10.2
  aileron     2    0.078      0.109      1.75      13.0     0.43      3.2
  TOTAL       4               0.798     12.83      95.0     3.08     22.8
  (bus 7.4 V; peak = all surfaces at stall simultaneously, which
   only a hardover produces; average uses a 15% slew duty.)

  AGAINST LAYER 1's ELECTRICAL BUDGET — ALREADY INCORPORATED
    layer 1's ORIGINAL list was 75 + 74 + 12 = 161 W steady (pd.ELEC_LOADS),
    with no actuation line at all. That is no longer the statement in
    force: layer 1 now carries pd.ELEC_ACTUATION_W = 23.0 W, which is
    THIS SECTION'S number, inside pd.ELEC_STEADY_W = 213.8 W.
    re-derived here at the new mass                 22.8 W average
    carried by layer 1 (pd.ELEC_ACTUATION_W)        23.0 W
    RESIDUAL still to be added                      -0.2 W  (0.8%)
    The actuation load is therefore NOT added again here. What this
    section still owns is the SURGE, which layer 1 does not resolve to
    surfaces: a simultaneous hardover of all 4 surfaces is 95 W
    against the 23 W average, a factor of 4.2. On the equipment terminal load
    (281.5 W) plus a hardover the demand is 376 W against
    the 389 W alternator layer 1 now carries: +13 W. A hardover
    is now inside the upgraded alternator — but it is a transient, not a duty point.
    FINDING (was: layer 1 has no actuation line). CLOSED. The line
    exists, it is this module's number, and the 250 -> 389 W
    alternator upgrade that follows from it is carried in layer 1's
    weight statement as pd.M_ALTERNATOR_UP = 0.463 kg.

  AGAINST LAYER 1's MASS STATEMENT — ALREADY INCORPORATED (B3)
    Layer 1 used to have NO servo, linkage or actuator line anywhere,
    and this section's job was to say so. It now HAS one: pd defines
    M_SERVO_ELEV / M_SERVO_RUDD / M_SERVO_AIL from this module's own
    servo_report(), installed at pd.SERVO_INSTALL_K = 1.40, and places all
    four at pd.X_SERVO_WING = 1.063 m — which is fix F1,
    the wing-station mounting THIS FILE recommended. So the delta below
    must NOT be added to layer 1 again; it is a RE-DERIVATION at the
    52.22 kg re-baseline of a number layer 1 already carries.

    surface       here, installed   carried by pd   residual
                               kg              kg         kg
    elevator               0.2216          0.2240    -0.0024
    rudder                 0.3589          0.3588    +0.0000
    aileron x2             0.2180          0.2224    -0.0044
    TOTAL                  0.7984          0.8052    -0.0068
    VERDICT: ALREADY INCORPORATED. The residual is -6.8 g
    (0.84% of the carried mass), and its SIGN is conservative — layer 1 carries more than this module now sizes.
    It arises because the hinge moments that size the servos are
    re-solved at the new trim, not because a mass item is missing.
    NOTHING IS ADDED TO THE WEIGHT STATEMENT BY THIS SECTION.

    PROOF that they are already in the CG this file uses. mass_table()
    is built from pd.MASS_ITEMS, so removing layer 1's servo mass from
    the wing/fuselage rows must MOVE the CG. If it did not, the servos
    would not be in there and the delta would be real:
    load-out                   CG as built  CG w/o servos   delta
    full stores, full fuel          29.52%         29.05%  +0.48%
    full stores, half fuel          30.48%         30.00%  +0.48%
    half stores (fwd pair)          26.22%         25.57%  +0.65%
    stores expended                 36.26%         35.71%  +0.55%
    empty fuel, no stores           37.38%         36.84%  +0.54%
    Non-zero in every row: the mass is in the statement. Adding the
    0.80 kg again would move the aft CG limit a further
    +0.52% of MAC, to 37.90%, and take the aft
    static margin from 7.39% to 6.88%. That is the B3 double-count, and it is
    an artefact of the bookkeeping, not of the aeroplane.

    WHAT THIS MODULE STILL OWNS, AND IT IS NOT MASS: the STATION.
    Layer 1 mounts all four servos at the wing carry-through and drives
    the elevator and rudder through pushrods inside the boom. Mounted
    at the empennage instead (x 2.30 m), which is where a surface-local
    servo would go, the same mass gives:
    load-out                   CG as built   CG at tail   shift  SM built  SM at tail
    full stores, full fuel          29.52%       32.20%  +2.68%    15.25%      12.57%
    full stores, half fuel          30.48%       33.28%  +2.80%    14.29%      11.49%
    half stores (fwd pair)          26.22%       29.50%  +3.28%    18.55%      15.27%
    stores expended                 36.26%       40.19%  +3.93%     8.52%       4.59%
    empty fuel, no stores           37.38%       41.47%  +4.09%     7.39%       3.30%
    F1 IS WORTH +4.09% OF MAC at the aft limit. Without it the aft static
    margin is 3.30%, which FAILS layer 2's 5% gate; with it, 7.39%, which meets it.
    The two pushrods and their supports are therefore not a convenience;
    they are what the CG envelope is closed WITH, and any decision to
    put a servo back at the surface reopens the aft limit.

========================================================================================
5c. REQUIREMENTS FOR THE FLUTTER MODULE — mass balance and free play
========================================================================================
  These are REQUIREMENTS, not margins. Nothing in this file computes a
  flutter speed; layer 2 already states V_flutter >= 1.2 Vd = 44.0 m/s as a
  requirement, and these are the surface-level conditions that requirement
  needs in order to be checkable.

  surface     S_f m^2  m_surf kg  CG aft mm  m_balance kg  I_hinge g.m^2
  elevator     0.1103      0.198       38.9         0.139           0.57
  rudder       0.1270      0.229       72.3         0.160           2.26
  aileron      0.0974      0.175       43.0         0.123           0.61
  TOTAL balance mass, all surfaces                 0.544 kg
  (surface areal mass 1.8 kg/m^2 and CG at 42% of c_f are
   ASSUMED; the balance masses scale linearly with both.)

  FL-R1  STATIC MASS BALANCE
    Each surface's CG shall lie ON OR FORWARD OF its hinge line (100%
    static balance) unless the flutter module demonstrates the 44.0 m/s
    margin with the measured unbalance. The balance masses above are what
    100% costs: 0.544 kg, which is 1.04% of MTOW and lands at the
    worst possible stations for the CG. That is a real trade, not a
    formality, and it is the flutter module's to close.
    NOTE the coupling to section 5: the 25% rudder overhang adopted
    for hinge moment ALSO carries mass ahead of the hinge, so part of the
    rudder's balance requirement is already paid for. The flutter module
    must be given the overhang geometry, not just the surface area.

  FL-R2  FREE PLAY (MIL-A-8870C, actuator locked, measured at the surface)
    elevator  <= 0.13 deg total  = 0.21 mm at the trailing edge (c_f 93 mm)
    rudder    <= 0.25 deg total  = 0.75 mm at the trailing edge (c_f 172 mm)
    aileron   <= 0.13 deg total  = 0.23 mm at the trailing edge (c_f 102 mm)
    Those are millimetre-fraction tolerances on a hand-laid composite
    hinge line. They are an ASSEMBLY and INSPECTION requirement, not an
    analysis result, and they are the reason the linkage must be ball-
    jointed and preloaded rather than clevis-pinned with clearance.

  FL-R3  ACTUATOR STIFFNESS
    A flutter model needs the servo's output stiffness, not its torque.
    REQUIREMENT: measured rotational stiffness at the surface >= the value
    that keeps the surface-rotation mode above 44 m/s in the flutter
    model — supplied by that module, verified by a static twist test on
    the built linkage. It is NOT a datasheet number: hobby-class servos
    publish torque and speed and never publish backlash-free stiffness.

========================================================================================
6. TRIM AND CONTROL POWER, IN THE DYNAMIC SENSE
========================================================================================
  Control powers, from layer 2's tau values at the same chord fractions:
    Cm_de  -0.7496 /rad   (tau 0.55, 35% chord — layer 2's own)
    Cn_dr  -0.0495 /rad   Cl_dr +0.0150 /rad
    Cl_da  +0.2632 /rad   Cn_da -0.0315 /rad (adverse, K 0.20 ASSUMED +-50%)

  ── ELEVATOR: THE PULL-UP TO LAYER 2's LIMIT LOAD FACTOR
    Layer 2's positive limit is 4.72 g and it is GUST-set. Its own
    V-n section shows Va 36.3 m/s exceeds Vc 26.8 m/s, so the wing
    stalls at 2.57 g before the elevator can command 4.72 g at Vc.
    Both cases are computed; only one of them is a real elevator demand.
    case                                             V     n    CL  d_alp   elev
    manoeuvre limit 3.8 g at Vc                   26.8  3.80  1.77  +14.6  -21.6  CL > CL_max
    stall-limited 2.57 g at Vc                    26.8  2.57  1.20   +8.2  -12.1  CL > CL_max
    design limit 4.72 g at Vc (NOT attainable)    26.8  4.72  2.19  +19.4  -28.6  CL > CL_max
    design limit 4.72 g at V_D                    36.7  4.72  1.17  +10.4  -15.3
    Elevator authority is 25 deg. Every attainable manoeuvre
    case sits well inside it, and the unattainable one is unattainable
    because of CL_max, not because of the elevator — which is the correct
    answer and the one layer 2's V-n section already implies.

  ── RUDDER
    Layer 2 states there is NO crosswind landing case: recovery is by
    parachute, so there is no runway to align with, and a single tractor
    installation has no engine-out yaw. That stands. What remains:
    case                                                  demand  of limit
    coordinate a 20 deg-aileron roll (adverse + Cn_p)      +21.8d       87%
    hold zero sideslip in the 15.2 m/s side gust at Vc      +25.2d      101%
    commanded 10 deg sideslip at Vc (sensor pointing)      +12.2d       49%
    The gust case is the one that sizes rudder AUTHORITY, and it needs
    25 deg of the 25 deg available. That is the minimum yaw-damper authority
    DYN-R3 asked for: a damper limited to less than +-25 deg cannot hold the
    design gust, and one limited to less than +-22 deg cannot even coordinate a roll.
    REQUIREMENT: yaw-damper authority >= +-25 deg of rudder,
    with the remaining -0 deg reserved to the outer loop.
    NOTE the aircraft does not NEED to hold zero sideslip in a gust — it
    weathercocks, and section 3 shows the dutch roll damps it unaided. The
    requirement exists because a payload that must stay pointed does need it.

  ── AILERON: ROLL RATE, AND WHO ACTUALLY LIMITS IT
    condition         cat      V   pb/2V  p deg/s  bank      t    req  lvl
    cruise              B  26.82   0.134     82.1   60d  0.79s   1.7s    1
    VCmax               B  33.00   0.134    101.1   60d  0.65s   1.7s    1
    recovery entry      C  17.59   0.134     54.0   30d  0.61s   1.3s    1
    Layer 2 reports pb/2V 0.134 against a 0.07 minimum and stops there.
    Adding the servo: full aileron takes 110 ms at the 181 deg/s rate
    requirement, against a roll-mode time constant of 56 ms at the same point. The
    airframe is the fast element and the SERVO is the slow one — the
    reverse of the usual assumption, and the reason the rate requirement
    in section 5 is not a formality.

  ── THE RECOVERY CONDITION
    Trim at the recovery entry (17.6 m/s = 1.30 Vs, 34.2 kg,
    CG 37.4% MAC): elevator +0.0 deg, 0% of authority.
    Layer 2's recovery section shows there is no flyable FULL-OPEN
    deployment speed (11.9 m/s against a 16.7 m/s stall) and that the
    canopy must be reefed. This file adds the flying-qualities half of
    that: the entry is flown at Category C, the spiral is DIVERGENT there
    (section 3), and the roll-attitude hold DYN-R1 must therefore be
    engaged through deployment, not handed back at it.

========================================================================================
7. UPSTREAM FINDING — defects in layers 1-2, reported not patched
========================================================================================

  UF-1  fischer26m_sd.py:592-596  Cl_beta omits the vertical tail
    stability_report() builds Cl_beta from a dihedral term and a high-wing
    term only. A fin of this height above the CG contributes
    (z_v/b) * Cy_beta_v = -0.0273 /rad, which is 36% of what layer 2
    prints and 26% of the true total.
      layer 2      Cl_beta -0.0762  ->  |Cl_beta/Cn_beta| 1.26
      with the fin Cl_beta -0.1035  ->  |Cl_beta/Cn_beta| 1.72
    Layer 2's own gate is 'dutch-roll prone above 1.5'. Its printed 1.22
    passes; the corrected 1.72 does not. And layer 1's dihedral was
    reduced from 3.0 to 2.0 deg BECAUSE of that ratio:
      dihedral 2.0 deg: layer 2 ratio 1.26, corrected 1.72
      dihedral 3.0 deg: layer 2 ratio 1.61, corrected 2.06
    CONSEQUENCE: the 2.0 deg geometry is right and layer 2's DECISION
    survives, but its REASON does not — on the corrected ratio, 2 deg fails
    the same heuristic that rejected 3 deg. Section 3 of this file settles
    it properly: the dutch roll eigenvalue is Level 1 at every point in the
    envelope (worst zeta 0.175), so the heuristic was the wrong
    instrument and the ratio should be dropped from the published page.

  UF-2  fischer26m_sd.py:571  Cm_alpha uses the WING lift slope
    stability_report() prints Cm_alpha = -a_w * SM. The whole-aircraft
    slope is a_w + a_t*eta*(S_h/S)*(1-de/da) = 5.112 /rad against
    a_w = 4.791 /rad, so Cm_alpha is understated by 6.7%.
      at the forward CG: layer 2 -0.889 /rad, corrected -0.948 /rad
    The direction is conservative for stability and NON-conservative for
    short-period frequency, which is why it matters here and not there.
    This file uses the corrected value throughout section 2.

  UF-3  fischer26m_sd.py:336  MIN_PLY is assigned twice, and prepreg wins
    Line 161 sets MIN_PLY = MIN_PLY_WET = 0.30 mm with the comment
    'wet layup, not prepreg'. Line 336 then sets MIN_PLY = 0.25 mm,
    'typical prepreg'. The later assignment wins at import: MIN_PLY = 0.30 mm.
    Every ply count and the web gauge in layer 2 are therefore PREPREG
    counts, in a file whose material section spends a paragraph explaining
    that prepreg, an autoclave and an oven are ruled out.
      web minimum gauge   0.90 mm published  ->  0.90 mm corrected
      web adopted         1.20 mm published  ->  1.20 mm corrected
                          (4 wet plies, not 4 prepreg plies)
      buckling margin     +0.07 published  ->  +0.07 corrected
      cap ply count       10 published  ->  10 corrected
    Nothing fails: the corrected web is still buckling-positive. But the
    published margin is +0.07 and the real one is +0.07, and a shop
    given the published ply count would order the wrong material.

  UF-4  STRUCTURAL: layer 2's derivatives are printed, not returned
    stability_report() computes Cn_beta, Cl_beta and the fin lift slope,
    control_report() computes Cm_de, Cl_da and Cl_p — and all six are
    formatted into a print() and discarded. neutral_point() returns its
    six values, which is why this file can import THAT and not those.
    A downstream layer therefore has to re-type the expressions, which is
    exactly the defect this package was built to eliminate, one level up.
    Every re-typed expression in this file is marked at its definition
    (sd_cn_beta, sd_cl_beta, cl_p_wing, cl_da, cm_de, trim_corners).
    FIX: have both reports return a dict, as neutral_point() already does.

  UF-5  fischer26m_sd.py:645  aileron span typed as 0.62 where a
        constant exists
    control_report() uses y1 = 0.62 * b/2. Layer 1 defines
    FRAC_AILERON_B = 0.38, so the inboard station is (1 - 0.38) = 0.62.
    They agree today and would silently diverge the moment layer 1's
    aileron span changed. Same class of defect as UF-3, without the bite.
    gen_26m_sd_page.py:59 has the same shape: it types the high-wing
    Cl_beta term as -0.0344 where the module computes -0.0006*57.3 = -0.03438.

  UF-6  CLOSED: layer 1 now carries the actuation mass and power
    This entry used to read 'OMISSION: there is no actuation mass or power
    anywhere in layer 1'. It has been fixed upstream. pd.MASS_ITEMS carries
    M_SERVO_ELEV/RUDD/AIL = 0.805 kg installed, at pd.X_SERVO_WING = 1.063 m,
    and pd.ELEC_ACTUATION_W = 23.0 W is inside pd.ELEC_STEADY_W. Both are this
    module's own numbers, and layer 1 also took the wing-station mounting
    this module recommended. Section 5b therefore reports the delta as
    ALREADY INCORPORATED and adds nothing; re-adding it is the double-count
    the cross-audit calls B3.
    WHAT REMAINS OPEN is not a mass: it is that the CG envelope is closed
    BY that mounting decision. At the empennage the aft static margin is
    1.3% against a 5% gate (section 5b). The pushrod runs inside the boom
    are a stability item, and any change to them is a stability change.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * vertical and lateral position of every layer-1 mass item
      layer 1 gives x only. Section 1 lists each z/y with its reasoning and sweeps
      them; Ixx moves ~1% for +-50 mm, Iyy and Izz essentially not at all
  * 30% of the 'tail surfaces + booms' item is boom
      ASSUMED split. It changes the x-DISTRIBUTION only — the sub-item station is
      solved so layer 1's centroid is reproduced exactly, and selfcheck asserts it
  * propeller diameter 0.61 m, engine bulk radius 75 mm
      layer 1 tabulates four propeller diameters and selects none; 0.61 m is the
      middle of its table. Both feed only self-inertia terms worth <1% of Ixx
  * K_i = 1.5, Roskam VI Fig.10.8 wing-body interference for Cy_beta
      read off a chart for a high wing. Cy_beta is +-20%; it affects dutch-roll
      damping weakly and nothing else
  * C_n_p wing = -C_L/8 and C_l_r wing = C_L/4 (Etkin & Reid, straight wing)
      closed-form thin-wing results, +-40%. C_l_r is the term that decides the SIGN
      of the spiral mode, so that band is the dominant uncertainty in DYN-R1
  * adverse-yaw factor K = 0.20 in C_n_da = -K*C_L*C_l_da
      handbook value, +-50%. It sets the rudder coordination demand, not the
      authority requirement, which the gust case governs
  * mechanical deflection limits 25/25/20 deg elevator/rudder/aileron
      ASSUMED. Layer 2's trim gate is +-15 deg and its roll case uses 20 deg, so
      these leave margin; they are the hinge-moment sizing cases
  * servo travel +-60 deg, linkage efficiency 0.85, constant mechanical advantage
      ASSUMED. A real differential horn gains ratio toward full deflection, so the
      constant-ratio assumption is the conservative end
  * servo stall torque = 2.0 x worst hinge moment
      practice margin for friction, hinge bind, gust overshoot and datasheet
      optimism. It is a choice, not a standard; SF_HINGE 4.45 from layer 2 is
      applied to the mechanical path instead
  * servo torque density 25 N.m/kg and 0.90 A/N.m at a 7.4 V bus
      class figures for HV metal-gear digital servos. Mass and current scale
      linearly with both; NO PART NUMBER IS SELECTED and a datasheet check is a
      stated requirement
  * catalogue servo speed must be >= 2x the requirement (no-load derating)
      ASSUMED, and the single weakest number in section 5
  * 15% slew duty for the average servo current
      ASSUMED mission profile; the peak figure does not depend on it
  * SAS command = 25% of full authority at the loop bandwidth
      ASSUMED; the rate requirement is printed at 10% and 50% as well
  * surface areal mass 1.8 kg/m^2, surface CG at 42% of c_f, balance arm 60%
      ASSUMED. The balance masses in 5c scale linearly with all three
  * thin-aerofoil theory for the overhang balance
      an idealised sealed balance with no vent and no nose thickness. It OVERSTATES
      the real reduction; measuring ch_delta on the built surface is written as a
      requirement
  * MIL-F-8785C Class I applied to a 40.7 kg unmanned aircraft
      no flying-qualities standard exists at this weight and STANAG 4703 gives
      none. The boundaries are pilot-opinion boundaries and the one Level 2 grade
      earned on an UPPER bound is labelled as such rather than treated as a fault
  * thrust-speed derivative dT/dV = -T/V (constant shaft power)
      layer 1 does not publish a propeller map. The phugoid grade is CONDITIONAL on
      it and the idle-power case is written as a flight-test requirement

========================================================================================
NOT IN THIS MODULE — what the next one has to do
========================================================================================
  - the control laws themselves: gains, filters, notches, gain schedules
  - sensor models, noise, latency and the actuator nonlinearity
  - flutter, which consumes 5c's mass-balance and free-play requirements
  - a measured ch_alpha/ch_delta from a tunnel or a viscous panel code
  - a real servo datasheet check against the specification in section 5
  - engine-out and control-failure cases, including a servo hardover
  - non-linear high-alpha and post-stall behaviour, and spin recovery
  - aeroelastic corrections to the derivatives (this file is rigid-body)

selfcheck: PASS
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
