# HANDOVER: Fischer 26E engineering package, after revision 5 (2026-10-07)

Baseline: this tree. Read `Fischer26E - Design Report.md`, `briefs/Fischer26E - Rebaseline 5.md`, `Fischer26E - Radio Security.md` and
`Fischer26E - Handover Response.md` (rev 5 addendum on top) first. Everything in the rev 4 handover not listed below as
done is still open.

## Done in revision 5
* §2.1 Jetson: Orin Nano Super in `sys`, `pd`, `loft`, `mfg`; relay-only and descent at 15 W; avionics re-priced.
* §2.2 Relay radio: `sys.RADIO_TIERS` (A, B, B8, B+); `relay` budgets, `link_to`, `would_break_link_to`, `relay_radius`,
  mesh tables and §3.7a re-run per tier. Rev 4's 26/8.8/4.4 km spacing was placeholder-radio.
* §2.3 Starlink-free Tier A: chain capacity (`relay.CHAIN`): telemetry only, under 0.2 Mbit/s per node.
* §2.4 Cost: RF line split; `mfg` §11a options A-D per tier; attrition per station-day.
* §3 Security: `Fischer26E - Radio Security.md`.
* Claims: six independent tier derivations (181 claims).

## NOT done
1. **The aircraft is not re-converged.** Tiers are overlays on the frozen rev 4 aircraft (`relay.tier_overlay`).
   When R-RELAY-2 is decided, put the tier's hotel row and radio mass into `pd`/`sys` (phase keys `manet_<tier>` exist),
   book the SITL descent finding, and re-run the `pd`/`mass` loop. B and B8 miss 1.5 h by 0.8 and 3.0 min on honest
   descent books (0.3 and 1.0 kg).
2. **Relay-only re-size** (no 3.97 kg turret, no 25 W cryocooler): `pd.size_design` reads `HOTEL_W` and the payload as
   globals; parametrise it. `mfg` option D is an upper bound until then.
3. **Website alignment** (F.7E page: 3,700 m AGL vs 3,200 m AGL, the 132 W hotel, the mapper-above-relay role text). The
   website is not in this tree.
4. Handover §7 items: `pd.DESCENT_RATE` from the polar, A-56, freeze residue (A-15, A-18, A-51, A-53), A-39, A-41, A-46,
   autopilot items.
5. 26E-LE hashes must be re-pinned against this tree.

## Facts to carry
* SL5200 datasheet: 2 W native (4 W beamformed), L/S band, 4-13 W at 2 W TX, 52 g. The rev 4 handover's "12 W mil-band" is not on it.
* Microhard (pMDDL2450) is Canadian. Tier A's brochure figures are a class reference; bench-test the units (R-RELAY-9).
* Silvus MCS tables are not public: the high-rate points are DERIVED/ASSUMED in `sys._pts_silvus`. Tier A's 4 Mbit/s row is a
  floor (only two modulations are cited).
* Tier A's 6 W radio draw is ASSUMED. Silvus draws are the datasheet's upper figure, booked continuous.
* The separate 915 MHz C2 radio (3.3 W) duplicates the MANET path; decision for the operator.
* Gates take: build ~26 min, tests ~15 min, claims 7 s, audit ~2 min. `python3 -I` breaks module imports here; run
  from the package directory without `-I`.

## Decisions owed by the operator
R-RELAY-1, R-RELAY-2 (tier per airframe), R-RELAY-5, R-RELAY-7, R-RELAY-8, loss rate per sortie.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
