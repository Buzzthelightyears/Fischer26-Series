# BRIEF — module `lam` : laminate design and ply-by-ply layup schedules

Manufacturing data is the 2% row of 26M-COMPLETION-STATUS.md — the lowest in the
package, unchanged since the start. You own the FIRST half: the laminates. Another
agent owns the production package (BOM, tooling, assembly, inspection, ATP) as
module `mfg` — do not write those; reference them as the consumer of your output.

Layer 2 sizes the spar as EQUIVALENT AREAS with a ply count printed at the end. That
is not a layup. Turn it into one.

## 1. Classical lamination theory, written from scratch (pure stdlib)
Q-bar reduced stiffnesses, the A/B/D matrices, laminate engineering constants,
CTE/cure-shrinkage terms if you use them, and a first-ply/last-ply failure check by
BOTH max-strain and Tsai-Wu (name which governs where). Verify your CLT against a
textbook case you state (e.g. a [0/90]s and a [±45]s laminate) inside `selfcheck()`.

## 2. Material system and allowables plan
Layer 2 uses TYPICAL values and says so. Define the actual material system: fibre,
resin, form. The `install` module found the engine bay runs at 55-95 C against a
45 C wet-layup service limit and made an 80 C post-cure a tooling requirement —
honour that; it may drive you to a different resin. State lamina properties with
their source, the knockdown chain (environment, damage, material scatter, B-basis),
and the resulting design allowables. Then the ALLOWABLES TEST PLAN: which coupons,
how many, which standard (ASTM D3039/D3410/D3518/D5379/D6641/D7137 as applicable),
what each one substantiates. Layer 2 demands supplier B-basis data before a build —
write the programme that produces it.

## 3. Ply-by-ply schedules for every primary part
For each of: spar caps (with the taper — ply drop-off locations, drop ratio and the
stagger rule), shear web, wing skins (with the torsion-box requirement the `flutter`
module's GJ depends on — import it and check you deliver that GJ), ribs, wing-root
joint and its bolted-fitting pad-up, fuselage shell and frames, the store-bay cutout
reinforcement, the catapult-shoe hard point, the recovery pickup pad-up (the `rec`
module gives the load), the firewall (the `install` module gives the temperature and
the bolt loads), and the empennage.
Each schedule: ply table (number, material, orientation, extent/boundaries), total
thickness, symmetry/balance check, the CLT-derived stiffness and strength, the margin
of safety against the load the relevant layer-2 or layer-3 module computed, and the
mass. Flag any laminate that is unbalanced or unsymmetric and say why it is
acceptable if it is.

## 4. Detail design rules that a shop needs
Ply drop-off and taper rules, minimum edge distance and bolt-hole bearing/bypass for
every joint, laminate free-edge and delamination-onset notes, core selection and
core-to-laminate ramp angles wherever you use sandwich, bonded-joint sizing (adhesive
shear with the bondline thickness and overlap computed, not asserted), through-
thickness/pull-off checks at the fittings, lightning/EMI bonding if you claim any,
and the repair philosophy with the allowable damage limit.

## 5. Mass roll-up
Sum the real laminate masses part by part and compare against layer 1's mass items
(WING_STRUCT_MASS = 5.10 kg and the rest). The `flutter` module reports the
bottom-up wing at 7.88 kg vs 5.10 budgeted and the tail at 2.53 vs 1.35. Adjudicate
that with your own numbers — yours are the ones built from actual plies — and state
the honest structural mass and the MTOW consequence. Do not tune it to match.

## selfcheck()
CLT verified against a stated textbook laminate; [0]n must reproduce the UD
properties; a balanced symmetric laminate must give B = 0 and A16 = A26 = 0; ply
drop-off must conserve the running load; masses must sum.
