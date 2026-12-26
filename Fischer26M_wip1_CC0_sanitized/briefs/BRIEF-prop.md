# BRIEF — module `prop` : propeller map + partial-load fuel map

Closes outstanding items 2 and 3 of 26M-COMPLETION-STATUS.md — the two largest
uncertainties in the entire design. Layer 1 assumes eta_prop = 0.72 flat and
BSFC = 0.46 kg/kWh at partial load; the whole published radius band rests on both.

## 1. A real propeller map — BEMT written from scratch, pure stdlib
* Blade geometry: choose and JUSTIFY a propeller for a 2.80 kW / 6500 rpm engine.
  Diameter, blade count, chord and twist distribution from a stated pitch law
  (ideal-twist or Betz, modified toward a practical constant-pitch prop). State P/D.
  Evaluate BOTH direct drive and a reduction (belt/gear) case and pick on evidence.
* Section aerodynamics: 2-D cl/cd for a Clark-Y / RAF-6 class section with a stall
  model and a Reynolds correction. Name the source of cl_alpha, cl_max, cd_min.
* Solve the BEMT equations per annulus with Prandtl TIP **and** HUB loss, induced
  swirl, and a high-inflow (Glauert/Buhl) correction where momentum theory breaks
  down. Iterate to convergence; report the convergence criterion.
* Produce C_T, C_P, eta vs advance ratio J for a family of pitch settings, printed
  as a table. Static thrust (J=0, with the momentum-theory caveat stated). The
  cruise point (30 m/s, 3000 m), the launch point (low speed, high thrust) and the
  climb point.
* Compare the computed cruise eta against the assumed 0.72. State the delta and
  recompute power required, range, endurance and climb rate BY CALLING INTO LAYER 1,
  not by scaling.
* Tip Mach / compressibility check and a noise-relevant tip-speed statement.
* Prop/engine matching: build an engine torque curve vs rpm with the shape of a
  small 2-stroke HFE (say plainly that the SHAPE is assumed pending a dyno) and
  solve for the equilibrium rpm where absorbed power = available power, at cruise,
  climb and launch.

## 2. A partial-load fuel model (the "dyno map")
* Willans-line model (fmep/imep style: BSFC vs load fraction and rpm) anchored on
  the published full-load 0.340 kg/kWh. State the anchor and the shape assumption.
* BSFC at the actual cruise load fraction the prop match produces.
* Recomputed specific range; find best-range and best-endurance speeds BY SEARCH
  over layer 1's drag polar (do not assume they sit at the classic L/D points).
  Fuel burn, endurance, radius, with reserves stated.
* A SENSITIVITY TABLE: radius and endurance across a credible band of eta_prop and
  of BSFC. This is the point of the module — it shows what the two assumptions are worth.
* State what a real dyno run must measure, with acceptance numbers, as a REQUIREMENT.

## selfcheck()
BEMT must reduce to actuator-disc momentum theory in the lightly-loaded limit;
eta -> 0 at J=0 and at zero thrust; power coefficients positive; energy balances.

Report honestly. If the computed efficiency is materially below 0.72 and the
published radius therefore falls, say so and publish the corrected numbers. Do not
tune the prop to recover the old answer.
