# BRIEF — module `lam` : laminates, ply schedules, allowables, structural mass build-up

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Replaces layer 1's WING_KG_M2, POD_MASS and BOOM_TAIL_KG_M2 estimates with ply-built
masses, and owns the allowables chain `sd` states as design values.

## 1. Classical lamination theory, inline
* Q, Q-bar, ABD for wet-laid UD carbon and +/-45 cloth at stated lamina properties
  (cited: a named 200 gsm UD and a 200 gsm twill at a stated fibre volume for wet
  layup). Derive the laminate moduli `sd` uses (E_UD, E_WEB, G_WEB) and say where
  they differ from sd's constants — an UPSTREAM FINDING if they differ materially.
* The knockdown chain: hot/wet, room-cure then post-cure, wet-layup void content,
  B-basis vs mean, the environmental factor for -40 C and +50 C. Publish the design
  allowables and compare with sd.SIG_C_UD, SIG_T_UD, TAU_WEB, SIG_BRG_WET.
* The +/-45 skin's spanwise modulus is BOUNDED (restrained vs free): state both.

## 2. Ply schedules and masses
* Wing: spar caps to sd.spar_size(), web, skins (a stated ply count with a rib
  pitch you SIZE by skin buckling between ribs under the sd loads), ribs, aileron,
  the mast-gimbal pylon hardpoint, the root fitting laminate (sd.T_FITTING). Region
  table over chord AND span, so no strip is uncovered. Publish the wing mass in kg
  and kg/m^2 against pd.WING_KG_M2 * pd.S_REF.
* Pod: skins, frames, the pack keel (the R-SD-PACK-1 load), the gimbal bulkhead,
  the catapult shoe hardpoint, the wing carry-through, the pusher bulkhead. Publish
  against pd.POD_MASS.
* Booms (sd.boom_sizing()) and tails. Publish against layer 1's row.
* Bonded joints: a stated adhesive allowable and the joint lengths.

## 3. Environment
* Tg of a room-cure/post-cure system vs +50 C ambient plus solar soak on a dark
  skin in the Sahel (state the skin temperature): is the resin inside its Tg margin?
  If not, say what post-cure or resin it needs.

## 4. The coupon programme
* Which coupons, how many, which tests, what acceptance — the list that turns these
  handbook means into a substantiation. Count them.

## selfcheck()
ABD symmetric; a [0] laminate reproduces the lamina; a [0/90]s is balanced; the region
table covers 100% of the wing planform area (assert it); masses positive.
