# Proposed additions to test_26e.py (relay-only module)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


No existing test was edited. Add these; fischer26e_ro.py and gen_26e_ro_page.py are already picked up by the auto-discovery hygiene tests.

1. test_ro_selfcheck: `fischer26e_ro.selfcheck()` returns without error (131 assertions, ~50 s warm).
2. test_ro_deterministic: two `ro.main()` captures are byte-identical; no "nan"/"inf" word and no line over 96 columns.
3. test_ro_pd_restored: take `dict(pd.__dict__)` before and after `ro.size('A','relay')` (use a fresh hold so the cache is bypassed) and assert identical keys and values (identity for functions, equality for floats).
4. test_ro_price_identities: `ro.price(t, fz_baseline, 'keep')` at scale 1 equals `mfg.UNIT_T1`; `'gimbal_only'` equals `mfg.option_table` D.
5. test_ro_lighter_every_tier: for t in A, B1, B8, B+: RELAY[t].m < MAPPING[t].m < or ~ baseline; relay frozen MTOW < pd baseline MTOW.
6. test_ro_ladder_monotone: LADDER mass and pack Wh strictly increase with hold time on every tier.
7. test_ro_same_airframe: SAME[t].sm < pd.SM_GATE and ballast > 0 (documents the finding; flip if pd later moves the pack).
8. test_ro_proposed_claims: `python3 PROPOSED_CLAIMS.py` exits 0 and prints "13/13 verified". When merged into provable_claims.py, the claims run under its existing runner.
9. Hygiene: float literals in fischer26e_ro.py must not shadow upstream constants (existing test covers it; ASSUMED constants are NOSE_FREED_FRAC, HEATER_KG_RELAY, MAX_MASS_ITER, TOL, TOL_MFG).
