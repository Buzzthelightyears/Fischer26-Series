# BRIEF — module `dyn` : inertia, flight dynamics, handling, actuation

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Gives the package its mass moments of inertia, its longitudinal and lateral-directional
modes, its handling assessment, and the servos that layer 1 carries as a 0.45 kg guess.

## 1. Inertia roll-up
* From pd.MASS_ITEMS (x and z exist; invent y ONLY for the paired items and say so) plus
  a stated distribution for the wing (spanwise), the booms, the tails and the pack.
  Publish I_xx, I_yy, I_zz, I_xz at MTOW for the full fit and for the salvage-gimbal /
  masts-removed fits (pd.cg_cases()). State what fraction of each inertia is a
  point-mass placement guess.

## 2. Stability derivatives and modes
* Longitudinal: C_L_alpha, C_m_alpha (from sd.neutral_point()), C_m_q, C_L_q,
  C_m_alphadot (handbook, name it), at the design cruise and at 1.2 Vs. Short period and
  phugoid: frequency, damping, and the CAP; compare with MIL-F-8785C level 1 bands for
  a class I aircraft and SAY which level it achieves.
* Lateral-directional: C_y_beta, C_l_beta (dihedral + high wing + fins), C_n_beta
  (fins minus pod), C_l_p, C_n_r, C_l_r, C_n_p; dutch roll frequency/damping, roll
  mode, spiral. The 26E has TWO fins on boom ends and a high wing: the dutch roll is
  the mode to worry about. Compute, do not assume.
* Pusher effects: no propwash on the tail (say what that does to the derivatives),
  and the thrust line vs CG vertical offset (pd.Z_* stations) — the pitch-with-power
  coupling on a 2.6 kW pusher.

## 3. What the GIMBAL needs from the airframe
* The gimbal is the payload. In moderate turbulence at cruise (state a Dryden
  intensity), what are the RMS pitch and roll RATES of the airframe? The gimbal's
  stabilisation loop has to reject them: publish the required gimbal bandwidth and
  the residual line-of-sight jitter in urad for a stated gimbal loop, and turn it
  into a ground smear in cm at 3,200 m — because `isr` will compare it with the GSD.
  If the smear is a pixel or more at the ID focal length, say so.

## 4. Actuation
* Hinge moments for aileron, elevator, rudder at V_D and at the max deflections
  `sd` uses; servo torque with a stated linkage ratio and factor; pick servos from a
  stated class table (mass, torque, rate, power); publish the actuation mass against
  layer 1's SERVO_MASS and the actuation POWER (average and peak) for `sys`.
* Surface rate requirement from the roll-rate and short-period numbers above.

## selfcheck()
Inertias positive and I_xx + I_yy >= I_zz (triangle inequality); modes reproduce a
closed-form short-period approximation to a stated tolerance; the derivative signs are
right; the hinge moment scales with V^2.
