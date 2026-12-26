# HANDOVER — Fischer 26E engineering package, after revision 4 (2026-10-07)

For whoever continues the 26E package. The baseline is `fischer26e_engineering_4.zip`
(git commit `7941b9e`). Read `Fischer26E - Design Report.md`, `Fischer26E - Handover Response.md` and
`briefs/Fischer26E - Rebaseline 4.md` first. This note records what rev 4 got wrong, what is open, and
what the operator has decided since it was delivered.

---

## 1. State of the baseline (rev 4)

| | |
|---|---|
| MTOW | 63.39 kg (`mass` composes 63.03 kg, 5 of 5 rows converged) |
| Wing / pod | 4.55 m², span 6.745 m, root LE 1.285 m / pod 2.754 m |
| Pack | 12S19P Si-anode (quote-only cell), 4,465 Wh usable |
| Station | 3,200 m AGL; 1.600 h on the conservative chain (1.632 h layer 1) |
| Hotel | 155.3 W on station (relay transmit + ID set + mapping), 107.4 W relay-only |
| Gates | build 38/38, tests 53 OK, claims 175/175, audit 58 checks / 8 live |
| ArduPilot | Plane-4.7.1 param file, Lua, mission; SITL design sortie flown rail to canopy |

Modules: 19 analysis modules + 19 page generators; new in rev 4 are `fischer26e_relay.py`
and `fischer26e_ardu.py`, plus `ardupilot/` (SITL model, run and analysis tools, recorded runs).

## 2. What rev 4 got wrong: the comms architecture (fix first)

The earlier fleet website already defines the fleet's comms, and
rev 4 did not follow it. The whole Fischer family runs on the MANET mesh through the shared
core avionics:

* **Split brain** (`fischer26-avionics`): Cube Orange+ flies; the Jetson companion runs the
  mesh / FHSS / whitelist management and ORB-SLAM3 navigation correction, no target
  detection. The MANET radio is on the Cube's SERIAL2 (MAVLink2, 921,600 baud). Relay
  survives a Jetson loss; mesh management degrades.
* **Jetson part** (`fischer26-whitepaper`): Orin Nano Super, 67 TOPS, €400–600.
* **Mesh radio by procurement tier** (`fischer26-whitepaper`, `fischer26-avionics`):
  Tier A Chinese pMDDL-class €80–200 (10–30 km, no Starlink); Tier B Silvus StreamCaster
  SC4400 €2,500–3,500 + Starlink Mini; Tier B+ Silvus SL5200 mil-band 12 W. Silvus is
  ITAR-controlled.
* **Node-to-node link** (`fischer26-antenna-cluster`, RELAY-200): both mast gimbals as MANET
  mesh relays toward ground stations or other airborne platforms.

Corrections needed in the package:

1. **Jetson.** `sys`, `pd` (hotel row, avionics mass) and `mfg` (BOM 26E-801) carry a Jetson
   Orin NX (15 W mode, €1,300–2,700 for the avionics line). Replace it with the family core's
   Orin Nano Super, book its mesh role, and keep it on the relay-only build (rev 4's advice
   to drop it from relay-only nodes was wrong).
2. **Relay radio.** `relay.py` budgets every link with `sys`'s C2 placeholder (915 MHz, 1 W,
   omni, 115.2 kbit/s base rate). Replace it with the tiered MANET radios, cite their
   published specs, and re-run `link_to()`, `would_break_link_to()`, `relay_radius()` and the
   §3.7 mesh tables (n-1 spacing, nodes and aircraft per 100 km) for Tier A and Tier B.
   Rev 4's 26 / 8.8 / 4.4 km spacing and 20 / 52 / 96 aircraft are placeholder-radio figures.
3. **Starlink-independent Tier A.** Rev 4 assumes every node backhauls to Delta over its own
   Starlink. At Tier A the node-to-node chain is the only backhaul: the spacing rule must
   keep the chain connected end to end, and the uplink-capacity limit (Starlink, 12 Mbit/s
   ASSUMED) is replaced by the mesh radio's throughput.
4. **Cost.** `mfg` prices the mast RF suite at €4,000–12,000 (ASSUMED). Re-price per tier from
   the website figures; this is the largest cost lever after the turret.
5. **Website alignment.** The F.7E page says 3,700 m AGL (the package flies 3,200 m AGL =
   3,700 m MSL over a 500 m field) and carries the rev-3 132 W hotel. Its role paragraph
   describes a mapper above an F.0 relay layer; the operator's stated role (§4) is the
   mesh node with mapping on command.

## 3. Radio sourcing and security (operator direction, 2026-10-07)

Give Ukrainian builders both options on one airframe: the radio interface (Ethernet to the
Jetson, MAVLink2 on SERIAL2) is common, so the choice is a part swap per tier or per
airframe. Document the security case against building the mesh around Chinese radios on
documented grounds:

* PRC National Intelligence Law (2017), Article 7: organizations and citizens must support
  and cooperate with state intelligence work.
* China tightened drone-component export controls in 2024; Ukrainian buyers report the effect.
* The radio carries every message, position and heartbeat; one compromised model
  compromises the whole mesh.

Note: a direct MSS-to-FSB pipeline is not established in open sources (there is documented
FSB–China border and maritime cooperation, and a leaked FSB document reported by the NYT
in 2025 treats China as a counterintelligence threat). Do not state it as fact; the case
stands without it.

If a Chinese radio is fitted anyway: treat it as an untrusted pipe (end-to-end encryption
and authentication on the Jetson with Ukrainian-held keys; never vendor crypto), no vendor
cloud or OTA updates, firmware hash-checked before flight, radio isolated on its own
segment behind the Jetson, no key material over it, and a non-Chinese radio qualified for
every airframe as a second source. Recommendation: ITAR radio on the backbone 26E nodes
where a licence exists; Chinese only on cheap edge nodes under these rules. Non-ITAR
Western mesh radios are worth checking; none was verified.

## 4. Operator statements since rev 4 (treat as requirements)

* The 26E is a **flying mast**: a line of them along the front extends ground radios forward
  and between nodes, back to Delta; losing one node weakens the mesh, never cuts it.
* **Mapping is the commander's choice**, not a standing duty.
* The fleet must be **cheap enough to lose and feasible to sustain**: this is a war of
  economy and logistics. Nobody wants to lose a €30k aircraft, let alone €150k.

## 5. Economics (rev-4 figures, `mfg` BOM, first unit; aircraft NOT re-sized)

| Option | T1 € |
|---|---:|
| A. As designed (N6 turret, EU labour €55–85/h) | 58,745–142,731 |
| B. N6, Ukrainian labour €10–20/h (ASSUMED from 32,783 UAH/month, NBU 51.19 UAH/EUR) | 48,627–128,116 |
| C. COTS 640×512 gimbal (ZT30 class, $6,999.90), UA labour | 28,387–64,116 |
| D. Relay-only, UA labour | 22,227–56,116 |

* The N6 turret (€26,400–72,000, quote-only) is most of the cost and should not fly on the line.
* Ukrainian labour saves only €10–15k per aircraft: the parts set the price.
* The Si-anode cell is a feasibility item, not a cost lever: on cited 21700 cells the 1.5 h
  aircraft does not close (135 kg; 85.7 kg even at 1.0 h).
* Re-price D with the tiered radios (§2.4) and the Orin Nano Super; then re-size a
  relay-only aircraft, which is lighter (no 3.97 kg turret, no 25 W cryocooler).
* Attrition: cost of losses per station-day = 18 sorties × loss rate × unit cost (at 5% and
  option D: €20–51k per station-day). The operator's loss rate per sortie is needed.

## 6. Logistics per station held 24 h (`ops`)

4 aircraft, 6 packs, 3 × 1.5 kW chargers, 15 crew (5 × 3 shifts), 18 sorties, 18 canopy
repacks, 108 pyrotechnic reefing cutters, 89 kWh, 49 L petrol. Crew and cutters are the
feasibility constraints, not fuel. Worth studying: a shared launch/recovery site for several
stations; reusable reefing releases (through `rec`'s opening-load analysis and a drop test).

## 7. Engineering items still open

* **Descent rate (SITL finding):** `pd.DESCENT_RATE` 4 m/s is not reachable; the clean glide
  sinks 1.34 m/s at cruise, 1.92 at V_Cmax. Flown: 39.5 min, 147 Wh vs 35 Wh booked → about
  1.51 h on `pd`'s books; +26 min per sortie, fleet unchanged at 4. Derive it from the polar;
  consider DO_CHANGE_SPEED to V_Cmax for descent.
* **A-56:** `sys` uses a 50° Starlink half-cone (spec 55°) and its R-SYS-7 bank limit has no
  geometric basis; take availability from `relay` §3.5.
* **Freeze residue:** A-15, A-18, A-51 (incl. `loft` pack at the run's forward end, +1.5 mm CG),
  A-53. One more loop iteration clears them. `pd.ETA_PROP_CRUISE` carries limit-cycle residue.
* **Carried from rev 3:** A-39 trim step 2.79° vs 2°; A-41 cost vs F.7E page; A-46 hot-climb
  winding 151 vs 133 °C (limit 150).
* **Autopilot:** HIL bench, GVT-based notch, AUTOTUNE (R-ARDU-1..3); no ArduPilot slot for
  `fcs`'s second pitch notch.
* **Tests that remove the most uncertainty:** cell bench (+25/−20/−40 °C), motor dyno, weighed
  wing panel and pod section, power-on trim, GVT, drop test, icing tunnel, Starlink Mini in a
  20° orbit.

## 8. Decisions owed by the operator

R-RELAY-1 (mesh hold time, mapping duty), R-RELAY-2 (now: radio tier per airframe),
R-RELAY-5 (identification channel-set count), R-RELAY-7 (users' data rate to Delta, uplink
priority), R-RELAY-8 (gap coverage, stand-off), loss rate per sortie (for the attrition budget).

## 9. Other packages

* **26E-LE** must re-pin its module hashes against rev 4.
* The SITL bridge conventions for anyone reusing `ardupilot/`: the JSON `airspeed` field is
  TRUE airspeed (ArduPilot's SITL divides by EAS2TAS); turbulence uses MIL-HDBK-1797
  height-dependent Dryden scales.

## 10. Not worked in this session, by decision

Weapons-release items for the 26-M (handover 2026-10-06 items 4.2, 4.3, 4.4, 4.6), and
capacity engineering for the identification signal feed to 26E-LE. The 26E carries the
SWEUKR Option C beacon and courier receive set (322 g, 3.8 W) as booked hardware only.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
