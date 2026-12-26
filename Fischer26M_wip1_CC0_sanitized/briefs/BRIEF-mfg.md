# BRIEF — module `mfg` : the production package

Manufacturing data is the 2% row of 26M-COMPLETION-STATUS.md, unchanged since the
start: "No drawings, no GD&T, no BOM, no tooling, no assembly sequence, no
inspection, no acceptance test." You own all of that EXCEPT the laminates — another
agent is writing module `lam` (CLT, ply schedules, allowables, joint detail rules).
Import `fischer26m_lam` if it exists by the time you run; if it does not yet, guard
the import (try/except ImportError) and state clearly in the report which numbers
would come from it. Do not write ply schedules yourself.

## 1. Drawing tree and GD&T
A structured drawing tree: top assembly, major assemblies, sub-assemblies, detail
parts, with a numbering scheme you define and justify. For each drawing: what it
shows, its key characteristics, and its critical dimensions. Then real GD&T on the
interfaces that matter, with computed values not adjectives: wing-to-fuselage
pin/bolt alignment; the catapult shoe's position and squareness (it takes the launch
load and a misalignment is a yaw at release — compute the tolerance from an allowable
release yaw); the store bay and its ejector feet (the `cav` module found ejector-foot
position tolerance is the largest source of store pitch rate and set a +/-1.9 mm
requirement — carry it); engine mount plane; hinge-line alignment for every control
surface (the `flutter` module sets a free-play limit — convert it into a
bearing/bushing tolerance and a hinge-line straightness callout); and the
incidence/twist tolerance on the wing.
Run a TOLERANCE STACK-UP on at least three of these — worst-case and RSS — and
compare the result against the aerodynamic or structural allowance that motivated it.
A wing incidence stack-up that exceeds the trim authority is a finding.

## 2. Tooling
The tool list: every mould, jig and fixture, with its type (male/female, split line),
its material and the CTE consequence at cure temperature, its own tolerance, and the
master-model/duplication philosophy. The `install` module makes an 80 C post-cure a
requirement — check the tooling survives it and price the oven. Assembly jigs for the
wing box, the fuselage halves, the empennage and the final mate, with the datums each
jig holds. State the tooling lead time and cost class.

## 3. Bill of materials
A complete indented BOM: every part and material with quantity per aircraft, unit,
make/buy, and a class of supplier. Include the bought-in items the layer-3 modules
selected or required (engine, propeller, servos of the classes the `dyn` module
sized, alternator the `sys` module requires, radios, reefing cutters, mortar, canopy,
airbag, ejectors, batteries, fasteners). Roll it up to a materials cost per aircraft
with a stated basis and a labour-hour estimate per assembly with its basis. State the
learning-curve assumption and give unit cost at 1, 10 and 100 aircraft.

## 4. Assembly sequence
An ordered, numbered assembly plan: operation, station, tooling used, parts consumed,
the check performed at that step, and the estimated hours. Include the irreversible
steps and where the last chance to inspect something is (a bonded closure that hides
a joint forever must be inspected before it closes — call those out explicitly).
Include rigging: control-surface throws to the deflections the `dyn` module needs, CG
check with the actual weighing procedure, and the mass-balance installation the
`flutter` module requires.

## 5. Inspection and quality
An inspection plan keyed to the drawing tree's key characteristics: what is
inspected, by what method (visual, CMM, ultrasonic C-scan, tap test, X-ray), at what
stage, to what acceptance criterion, and what happens on a reject. Include NDI for
the composite primary structure with the smallest defect the method must find (get
the allowable damage limit from `lam` if available, otherwise state the requirement).
Process control: cure monitoring, resin batch traceability, humidity and shelf-life
control for the wet layup, and the void-content and fibre-volume acceptance bands.

## 6. Acceptance test procedure
A real ATP: the incoming, in-process and final tests, each with a pass/fail number.
Ground: mass and CG measurement (with the tolerance from the CG envelope layers 1-2
compute), control-surface throw and free-play, engine run with the CHT limit the
`install` module set, alternator output against the `sys` module's requirement,
datalink range check, release-circuit continuity and no-fire/all-fire verification,
recovery-system pull test and cutter check, and a structural proof-load test — state
the load, the location and the acceptance deflection, derived from layer 2's limit
loads. Flight: a build-up card by card with the envelope expansion the `flutter`
module's flight-flutter-test requirement demands.
Include the FIRST-ARTICLE programme separately from recurring acceptance.

## 7. Producibility findings
What in this design is expensive or unbuildable as drawn, quantified. The `loft`
module found the store bay does not fit inside the real fuselage cross-section and
that the aft body fails a separation criterion; say what each costs to fix in tooling
and hours.

## selfcheck()
BOM quantities must roll up consistently; the assembly hours must sum to the printed
total; every drawing in the tree must have a parent; every key characteristic must
have an inspection method; the tolerance stack-ups must be internally consistent
(RSS <= worst case).
