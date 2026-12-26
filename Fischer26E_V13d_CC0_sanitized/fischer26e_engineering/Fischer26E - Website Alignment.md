# Fischer 26E: website alignment (revision 6) - PROPOSED WORDING, NOT PUBLISHED

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


The website source is not in this tree, so nothing here has been compared against it or applied to it. Earlier website content is not changed without sign-off on the exact wording. Each item below gives the number, the module that owns it, and the sentence proposed. Compare each against the live page and approve or edit before anything goes up.

## A. Numbers that moved since revision 4 (any page quoting the old value is stale)

| Quantity | Rev 4 | Rev 6 | Owner |
|---|---|---|---|
| Frozen MTOW | 65.05 kg | 65.08 kg (rev 7; 65.00 kg at rev 6) | `pd.MTOW` |
| Station hotel load | 17.3 W relay placeholder | 183.5 W on the B8 baseline | `pd.HOTEL_W` |
| Pack | per rev 4 | 12S20P, B8 baseline | `pd` section 10 |
| Descent from 3,200 m AGL | 4 m/s assumed | derived from the drag polar: 30.8 min, 94.2 Wh | `pd` glide-down |
| Tier A radio draw | 6 W | 8 W, ASSUMED | `pd.RADIO_DC_W_BY_TIER` |
| Tier A rate row | 4 Mbit/s floor | Microhard's published 16-point table | `sys._pts_microhard` |
| Silvus lowest-MCS rate | 1/10 of max | about 1/20 of max | `sys._pts_silvus` |

## B. Proposed sentences

1. **Antennas.** "The mesh antennas are 2 dBi omnis at 2.44 GHz. A larger antenna does not fit the 70 mm pod: expect 2 to 3.5 dBi in the pod and about 5 dBi on the mast. Gain at one end of a hop adds 3 dB, a factor of 1.41 in range. A factor of four needs 8 dBi tracked at both ends of an aircraft-to-aircraft hop, and a 20 degree bank costs about 7 dB unless the gimbal counter-rolls." (`relay`, section on antennas)
2. **Tier A.** "Tier A carries no Starlink and cannot backhaul mapping: its chain share is 108 kbit/s per node against the 11.2 Mbit/s a mapping node needs. It is a relay and C2 tier." (`provable_claims` E26_TIER_A_CHAIN_SHARE)
3. **Tier A draw.** "Microhard prints no DC draw for the pMDDL2450. We book 8 W continuous, an assumption that a bench measurement will replace."
4. **Independent C2.** "The 915 MHz telemetry radio stays. It is a second link in a different band with no mesh software in the path, so losing the mesh does not trigger the ground-station failsafe."
5. **Relay-only variant.** "Without the turret and cryocooler, an aircraft for 1.5 h on station is 25 to 36 percent lighter than the 65.08 kg mapping aircraft (`ro`). It is a separate sized airframe: removing the turret from the mapping airframe moves the CG aft 0.114 MAC and the static margin falls to 0.025 to 0.028, below the 0.05 gate, so the pack moves forward 101 to 108 mm or 1.21 to 1.30 kg of ballast goes in the nose."
6. **Security.** "We do not claim a Chinese MANET radio contains a backdoor; none has been documented. Our case is supply control, legal exposure of a PRC-headquartered vendor under Article 7 of the 2017 Intelligence Law, and concentration of risk. Where one is fitted, the radio is an untrusted pipe under Ukrainian-held keys." Do not publish: "MSS feeds FSB", "Article 7 compels foreign subsidiaries", "10,000 drones a month" (CSIS author claim).

## C. Items to hold until verified

* Starlink's aviation terms prohibit exterior installation on an aircraft and restrict weapon-related use. Do not describe the Starlink fit as supported until the policy check is done.
* Component temperature floors sit above the -40 C flight ambient for the Jetson, Cube Orange+ and Starlink Mini. Do not state a -40 C operating limit.
* The SITL descent and the Lua parachute path have not been re-proved: SITL is not installed here.
