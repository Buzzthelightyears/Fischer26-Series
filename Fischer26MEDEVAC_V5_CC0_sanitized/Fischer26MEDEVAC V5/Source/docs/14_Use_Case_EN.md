Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Use Case and Concept of Employment

| Field | Value |
|---|---|
| Document | FM-DOC-14 |
| Revision | V5 final (re-baseline): the vehicle was re-designed around a properly calculated chassis and is now heavier (4638 kg), wider-tracked and longer; battery, generator, ranges and protection figures updated; a slat hood now covers the rear battery box on the loading gate |
| Date | 2026-11-05 |
| Reader | Unit commander, medical platoon leader, evacuation group leader. Not an engineer. |
| Source of numbers | `model/spec.json`, `model/structural.json`, `model/electrical.json`, `model/mast.json`, `model/blast_sdof.json`; docs 01, 03, 04, 05, 06, 07, 13, 16, 17. The Ukrainian version carries the same numbers |
| Status | Concept of employment for a design-stage vehicle. Nothing in this document has been built or tested. |

## 1 What it is

Fischer26MEDEVAC is an unmanned tracked vehicle that drives out to the line, takes two casualties on NATO litters into an armoured, heated capsule, and brings them back along the route it came by, controlled by one operator over a fibre-optic cable. It is hybrid-electric: a battery for the quiet part of the run, a diesel generator for the rest. There is no weapon on board of any kind and no automatic targeting; its only reactions to a threat are a warning to the operator, a change of speed, a drive to cover on its own track, and smoke.

**Nothing described here has been built or tested.** Every figure in this document is a calculation or a design intent from the V5 engineering package. None of it has been checked on a real vehicle.

**Read section 4 before you plan to use it.** The capsule does not protect the casualties against an FPV drone's explosive warhead going off on the vehicle.

## 2 The problem it addresses

In the last 5 to 20 km before the line, evacuation of the wounded is done under observation. A vehicle that moves by day is seen by reconnaissance drones and attacked by FPV; by night it is found by thermal cameras. A stopped vehicle with its door open and people lifting a litter is the easiest target on the battlefield, and evacuation teams are struck while loading, driving and waiting for a window. So casualties wait, and hours of waiting turn survivable wounds into fatal ones.

The spring and autumn mud (rasputitsa) makes it worse: the field tracks that keep vehicles off the roads become impassable for wheels, a stuck vehicle is a fixed target, and a recovery attempt puts a second crew in the same place.

The design answer is to take the people out of that vehicle. The loaders at the line are the medics who are already there; the operator sits in a dugout at the collection point. If the vehicle is lost, a vehicle is lost. The casualties inside are not protected in the same way: see section 4.

## 3 Mission profile

The nominal mission is 20 km out and 20 km back, 2 litters, 25 % energy in reserve. Driving time is 2.67 h at cruise; plan on 3 to 3.5 h with the loading halt and stops.

**Outbound on fibre.** The operator drives the vehicle from the dugout over a fibre-optic cable paid out from a 20 km reel on the vehicle: no radio emission, nothing for EW to jam or locate. The cable leaves the vehicle at the top of the rear gate and lies along the track behind it. Cruise is 15 km/h on a hard track; in mud about 7.6 km/h sustained. The generator runs and charges the battery, and in hot weather it also powers the cooling kit for the casualty compartment. The vehicle records its own track as it goes.

**Silent zone.** Four kilometres before the pick-up point the operator switches the generator off: battery only, no engine noise, a cooler thermal picture. With the generator off the cooling kit is off too. The silent zone, 4 km in, the loading halt and 4 km out in mud, takes about 23 kWh of the 38.9 kWh usable. The battery is sized for a worse case: if the generator fails, it brings the vehicle the whole 40 km home on hard ground on its own, with the 10 % contingency allowance and about 1.6 km to spare. The silent zone is a hard limit, not a suggestion.

**Approach and loading.** The last approach is at creep, 5 km/h, to a spot the loaders have chosen, behind cover from the likely drone approach. The vehicle stops with its rear door toward cover, motors locked, brakes on, generator off. Two loaders, no tools, nobody climbs in:

1. The loaders lift the cage rear gate together and latch it open; the gate carries the slat hood over the battery box and is heavy to lift (about 446 N, roughly 45 kg, at the bottom rail when fully open, by calculation; no lifting aid is designed yet). The gate always opens first, because the rear door cannot open past the closed gate. The fibre cable runs through the top of the gate: do not step on it, lift it or cut it. Then the rear door swings up. The loaders pull out the lower slide rail, at about 800 mm above the ground on hard standing, and set its support leg.
2. The first litter goes on the rail and slides in head-first until it locks. Rail back in.
3. The upper rail drops to the same height; the second litter slides in and locks.
4. Oxygen mask if needed, four straps per casualty.
5. Leg folded, rails in (the vehicle checks this), door closed, four latches, gate down and latched, green light.

Design targets: 60 s for the litter transfer, 90 s from stop to door closed and latched. This halt is the most dangerous minute of the mission for everyone there: keep it short.

**Return on the recorded track.** The vehicle drives back along the exact track it recorded, in the same ruts, at up to 15 km/h, with the operator able to take over at any moment. If the fibre is cut, the vehicle slows to creep after 2 s and, after 30 s without a link, continues home on its own along the recorded track at 5 km/h. It does not stop and wait in the open. The generator comes back on at the silent-zone boundary, and with it the cooling.

**What the operator sees.** Forward and rear cameras, the recorded track with the soil state along it, battery, fuel and temperatures, the interior camera and audio, and the threat warning with a bearing. With the optional overwatch mast up, also the view from its sensor ball, 6.3 m above the ground.

**Handover.** At the collection point the receiving team unloads on the same rails. Refuel, top up the battery, next run.

**The numbers behind this.** Battery 43.2 kWh (38.9 kWh usable), generator 28.5 kW diesel (assumed, not selected, see section 7). Battery-only range, with heating, ventilation and sensors running (cooling off): about 46 km on hard ground, 24 km on firm field, 13 km in saturated mud; if the generator fails, 42 km on hard ground after the 10 % contingency margin. With the generator on hard ground, about 89 km on one tank with the cooling running (about 93 km without), about 134 km with the battery. On firm field the generator, with the cooling on, has about 1.8 kW to spare after driving (2.5 kW with it off); in mud it cannot keep up (about 9 km/h on its own), so the battery is drawn down: about 2.3 h or 34 km of mud at 15 km/h, a speed above the motors' continuous rating. Ground pressure 13.8 kPa on 2.90 m of 570 mm track; mean maximum pressure 48 kPa, in the class of snow and bog vehicles. Mass 4638 kg, slightly nose-heavy (the front road wheels carry about 6 % more than the average). Each road wheel has its own trailing arm with a coil spring and shock absorber lying along it, inside the bolt-on track module, with 15 cm of bump travel above the loaded position. The generator sits in a front module ahead of the cage, under a net against FPV drones but outside the slat cage. The third battery box sits at the rear under the door sill, behind the cage, under a slat hood carried on the loading gate. Clearance 500 mm, fording 600 mm, 2 t winch with 30 m of rope and a ground anchor.

## 4 What it protects against, and what it does not

All of this is calculation or design intent. The capsule has not been shot at or blown up, and no protection level will be marked on the vehicle until the tests in doc 10 are passed.

**Protection statement, in plain words (from `blast_sdof.json`, doc 17).**

- **An FPV drone's explosive (HE) warhead that goes off on the cage can kill or badly injure the casualties inside.** The capsule is not built to survive it. By calculation, none of its faces stays within "moderate damage" against the drone warheads it is meant to face, and most faces are pushed beyond the point where the wall may tear open.
- **Roof:** a 1.5 kg warhead on the roof cage. The roof plates are calculated to hold without tearing, but the roof stiffeners (the steel ribs that hold the roof in shape) do not; the largest charge the whole roof takes without passing the tear-open threshold is about 0.15 kg.
- **Sides:** a 0.5 kg warhead on the side cage takes the side walls past the tear-open threshold. The largest the sides take is about 0.2 kg.
- **Front and rear ends and the rear door:** a 0.5 kg warhead on the end cage takes them past the tear-open threshold. The largest the ends take is about 0.05 kg; the rear door about 0.25 kg.
- **1.5 kg or 3 kg on the side, or 3 kg on the roof:** past the threshold.
- **Artillery shell blast** (155 mm, about 6.6 kg of explosive) at 10, 20 or 60 m: by the same calculation every wall stays within limits. That covers the blast only; the shell's fragments are a separate matter (next table).
- These are results of a simplified calculation, not of a test. It does not predict whether the hard armour steel cracks, it ignores the warhead's own fragments, and its damage limits are approximate. The real result may be worse. Blast tests on wall panels (doc 10, T-BLAST-02) will confirm these limits or lower them.
- **The rear battery box** behind the cage is covered by a slat hood on the loading gate, but not completely: a narrow strip on each side of the tow-rope passage and the sides of the box have no slats, and neither the box nor the hood is in the blast calculation.
- Earlier versions of this package said the capsule stops 1 to 3 kg FPV warheads. That was wrong and is withdrawn.

| Threat | What happens (calculation or design intent; nothing tested) |
|---|---|
| Artillery and mortar fragments at the usual stand-off | Capsule intended to hold (6 mm armour steel, 8 mm roof, anti-spall liner); to be tested |
| Rifle and machine-gun fire, 7.62 mm ball and armour-piercing incendiary | Capsule intended to hold; to be tested. Tungsten-core 7.62 mm AP is expected to go through |
| Artillery shell blast, 155 mm at 10 m or more | Walls within limits by calculation (blast only) |
| **FPV with an HE warhead, 0.5 kg or more, going off on the cage** | **Not survived. Casualties inside can be killed or badly injured.** The cage, tracks, generator and cameras are also lost or damaged |
| RPG-7 shaped charge (PG-7V/VL), or an FPV carrying one | Roughly a coin flip: the slat cage is a statistical measure, planning value about 50 %. A tandem round is not stopped |
| Anti-tank mine (6 kg) under a track | Vehicle lost; capsule and casualties intended to survive (V floor, 500 mm clearance, litters on isolators); not calculated, not tested |
| Anti-tank mine under the belly | Capsule is lost. Not designed for |
| Direct artillery hit | No |

**What this means for the unit.** The vehicle's protection against FPV drones is avoiding the hit, not surviving it: the threat warning, the speed change, the drive to cover, the smoke, short halts behind cover and a route the enemy does not watch. Plan every run so that the vehicle spends as little time as possible where an FPV can reach it, and above all as little time as possible stopped. If FPV pressure on the route is high, this vehicle does not make the evacuation safe for the casualties; it only takes the crew out of it.

**Threat warning.** Two small radars and a four-microphone acoustic array on the cage roof listen for an approaching FPV. On a confirmed detection the operator gets an alarm with a bearing, the vehicle varies its speed on its own track and, if a cover point is marked within 150 m along the track, drives there and stops. If stopped at the loading point, it can fire a pair of smoke grenades (visual plus infrared) toward the threat and holds the rear door shut if a casualty is already inside. It is sensor-only: it carries no weapon and aims nothing.

**What this buys.** Seconds, not immunity. A drone seen at 300 m gives about ten seconds: enough for the warning, the speed change and a screen that spoils the pilot's picture in the last part of the approach. A drone already in its terminal dive is not stopped by anything on this vehicle. Detection ranges are unmeasured and the false-alarm rate is unknown. Because the capsule does not survive an FPV warhead, these seconds are the main protection the casualties have against FPV drones.

**Optional overwatch mast.** One vehicle in the baseline carries a telescoping mast standing on the armoured capsule roof and passing up through the cage (27.1 kg with its 500 mm stub post) with the Fischer26E-LE day and thermal sensor ball. It is a sensor only: no weapon, nothing it sees is passed to anything that fires. It goes up in 10 s or less (a requirement on a mast that has not been chosen yet), only when the vehicle is stopped, and comes down by itself before the vehicle moves, when the cable link is lost, and in wind above 15 m/s. When the threat alarm goes while the vehicle is stopped, the mast stays up so the operator keeps the view; if the vehicle then has to move, the mast comes down first, which costs up to 10 s before it can drive. At 6.3 m it sees over embankments and most hedgerows, not over a forest belt. The price: a mast is visible from further away than the vehicle, so raise it only behind a hedgerow or tree line; it adds up to 10 s at each end of the halt; keep clear of power lines and stow it in a thunderstorm. In a strong gust its top tilts by up to about 23 thousandths of a radian by calculation; whether the sensor ball can cancel that sway for a sharp narrow-field picture is not yet known. For container transport the mast comes off and travels in its own crate.

## 5 What the vehicle needs from the unit

- **An operator and a dugout.** One trained operator with the fibre terminal, under cover, at or near the casualty collection point.
- **A recorded route on firm ground.** The outbound leg is driven on compacted track the operator has chosen; the return follows the same ruts. A 4.6 t vehicle that leaves the compacted track in deep rasputitsa will bog, and nothing in the design changes that.
- **Two loaders trained on the rails and the gate.** They must have practised the gate, rail and latch sequence until 90 s is routine, at night and with the vehicle sunk in mud; the gate with the slat hood needs both of them. They must know to keep clear of the fibre cable behind the vehicle.
- **Resupply.** Diesel (25 L tank), 24 V charging between runs, oxygen cylinders (two per run).
- **Consumables.** Cage panels, smoke grenades (four 66 mm tubes, under the unit's stores rules), cameras, track sections, fibre reels.
- **A recovery plan decided in advance.** If the vehicle bogs in the grey zone: first the winch and anchor stake (use the double line through a snatch block; by calculation the single line may not be enough). If that fails, write it off. Nobody is sent into the grey zone to recover a vehicle.

## 6 Rules of use

1. Do not leave the recorded track: not for a shortcut, not in mud, not in a minefield.
2. Do not stop in the open. If a halt is unavoidable, halt at a marked cover point, behind cover from the likely drone approach.
3. **Treat any FPV as lethal to the casualties inside.** On a threat alarm during loading: if the casualty is inside, door shut and move or smoke; do not keep the vehicle standing to finish a task.
4. Generator off in the silent zone, 4 km in and 4 km out. Never run the generator while fording.
5. Gate open before the rear door, door closed before the gate. Two people on the gate. Doors and gate closed and latched and rails retracted before the vehicle moves. Do not defeat the switches.
6. Never override the link-loss reversal without eyes on the vehicle.
7. Red cross marking is the unit's decision. The vehicle is unmarked by default.
8. Do not fire smoke with own infantry downwind within 30 m, nor with the rear door open and a loader in the doorway.
9. Safe/arm key out of the vehicle except on a mission with smoke loaded; tubes empty for transport and workshop work.
10. The casualty cannot be treated en route. Stabilise before loading; this vehicle carries, it does not treat.
11. With the fallback generator fitted (section 7), let the vehicle hold its own speed limit on firm field and do not switch the cooling back on while driving there.
12. Winch and tow: nobody inside the rope exclusion zone, and nobody kneeling or lying near the rope line. **Do not use the FRONT tow eyes for towing or recovery until structural defect D3 (front tow-rail bolts, README section 6) is closed; tow or recover with the rear tow frame or the winch.** Tow only with the tow line within 10 degrees of the vehicle's straight-ahead line and only horizontally; for a larger angle use a snatch block or a second vehicle that brings the line back within 10 degrees. Do not open the rear gate during a tow. Before working inside a track module, jack the hull until the road wheels hang free: only then are the springs unloaded.
13. Log every run.

## 7 Limitations

- **The capsule does not survive an FPV HE warhead going off on the cage** (section 4). This is a calculation, not a test, and the test may show it is worse.
- **No ballistic or blast test has been done.** Every line in the protection table is calculation or design intent.
- **The vehicle grew heavy.** Earlier versions of the design under-estimated the chassis; calculated part by part it is 1767 kg, and the vehicle is now 4638 kg. To keep the ground pressure down the tracks were made wider and longer. Only about 12 kg of further growth fits within the design's ground-pressure target, and the track belt weight is still an assumption.
- **Autonomy accuracy is unmeasured.** The route-replay drift target is 12 m over 4 km; nothing has been measured. No satellite navigation on board, by design.
- **Mud speed is about 7.6 km/h sustained**, not 15: the motors were not enlarged for the heavier vehicle and limit it to about 7.6 km/h; on the generator alone about 9.0 km/h.
- **The generator margin on firm ground meets the rule.** With the 28.5 kW generator and the cooling on it has about 1.8 kW to spare against the 1.5 kW the rule asks for. Softer ground than assumed and the battery starts to drain.
- **The generator may not exist.** The design assumes a 28.5 kW, about 271 kg set that fits 870 x 540 x 675 mm in the front module; no off-the-shelf set is known that meets the power, size and weight together. **Fallback:** a 17.9 kW, 265 kg off-the-shelf class set that fits. The vehicle stays within its ground-pressure limit with it, with the same battery; but that set is much weaker than the design set, so with it the cooling kit is switched off on firm-field cruise and firm-field speed is limited to **9.2 km/h**.
- **Battery.** The battery has about 5 % more energy than the generator-failure return needs; that return depends on the ground being as firm as assumed. The battery boxes are full: a bigger battery does not fit.
- **The suspension is calculated, not tested.** The springs are designed close to the static stress limit; how long they last under real driving is not known until the spring fatigue tests are run. The tow eyes hold only within the 10 degree towing rule. The FRONT tow eyes must not be used for towing or recovery until structural defect D3 (front tow-rail bolts) is closed; use the rear tow frame or the winch. The winch stands on the same front rails as the front tow eyes: its design load (29.4 kN) is about a third of a tow eye's rating (91.0 kN), but with D3 open the front rail-to-hull joint as drawn is not shown to carry that load either.
- **The hull mounting of the track modules is not finished.** Known structural defects D1-D3 (hull end plates, capsule-mount seats, front tow-rail bolts) are not fixed; the vehicle must not be built, towed or road-tested until they are closed.
- **No treatment en route** beyond oxygen, heating and observation. The 1.0 m cell leaves about 390 mm above the lower litter and 400 mm above the upper one.
- **The vehicle is 2.26 m tall, 2.21 m wide and 4.65 m long** with the cage and the battery-box hood. It fits a 20 ft container only with the mast removed, and then with only **18 mm** to spare under the door top: nothing may stick up above the cage roof, and a build a few millimetres too tall will not go in.
- **Cooling only while the generator runs.** The cooling kit keeps the compartment at about 39.5 °C on a +45 °C day (calculation; without it, about 53 °C), close to the 40 °C limit, on assumed figures. It is off in the silent zone, during a halt with the generator off, if the generator fails, and on firm field with the fallback generator. In hot weather keep the silent zone and the loading halt short.
- **Threat-warning sensors are unselected and unmeasured**, and smoke does not stop a drone that is already diving.
- **The loading gate is heavy and its hinges are not designed yet.** With the slat hood on it the gate needs two people; a gate lifting aid is still to be designed.
- **Some fits are tight on paper.** Several parts are designed with only about 10 mm between them, and the winch sits about 10 mm under the generator frame. A bent gate or a damaged box lid can jam the gate, and with the gate jammed the rear door cannot open (the side hatch still can).
- **Exhaust:** the generator exhaust is 3.5 m from the cell air intake, but with a tail wind the fumes can drift back to the intake. The cell has a CO alarm that stops the generator; this has not been tested.

## 8 Summary table

| Parameter | Value |
|---|---|
| Role | Unmanned casualty evacuation, 2 NATO litters, armoured heated capsule |
| Weapons | None; no automatic targeting |
| Crew | 1 operator (dugout, fibre terminal); 2 loaders at the line (not vehicle crew) |
| Mission | 20 km out, 20 km back, 25 % reserve; 2.67 h driving; on generator failure, 40 km on battery alone on hard ground |
| Speeds | 15 km/h cruise; 5 km/h creep; mud about 7.6 km/h sustained (motor limit); 9.2 km/h firm-field limit with the fallback generator |
| Silent zone | 4 km in, 4 km out, generator off, battery only |
| Loading | 2 loaders, cage gate (with the battery-box hood) first, then rear door; slide rails at about 800 mm; 60 s litter transfer, 90 s stop to door closed |
| Control | Fibre-optic cable, 20 km reel; fallback return on recorded track; short-range radio only on operator command |
| Link loss | Creep after 2 s; after 30 s drives home on the recorded track at 5 km/h |
| Battery | 43.2 kWh (38.9 kWh usable), LFP, 108 cells of 125 Ah |
| Generator | 28.5 kW diesel (assumed, about 271 kg, not selected, may not exist); fallback 17.9 kW, 265 kg with a firm-field limit; 25 L fuel, in a front module under an FPV net |
| Range, battery only (heating and sensors on, cooling off) | 46 km hard; 24 km firm field; 13 km mud; 42 km hard after the 10 % generator-failure margin |
| Distance with the generator on | about 89 km hard ground on one tank with cooling on, 93 km with it off; about 134 km with the battery |
| Ground pressure | 13.8 kPa nominal (limit 15 kPa); MMP 48 kPa |
| Clearance / tracks | 500 mm; 570 mm wide tracks, 2.90 m contact, rear drive sprockets; trailing arm and coil-over per road wheel, 15 cm bump travel |
| Fording | 600 mm still water, generator off |
| Self-recovery | 2 t winch, 30 m rope, ground anchor stakes; rear tow frame (two tow eyes; tow line within 10 degrees of straight ahead, horizontal pulls); front tow eyes NOT to be used for towing or recovery until defect D3 is closed |
| Mass / size | 4638 kg; 4.65 x 2.21 x 2.26 m; fits a 20 ft container with the mast kit removed, 18 mm under the door top |
| Stability (calculated, static) | does not tip on a 30 % side slope or a 60 % grade, mast up or down (requirement source assumed) |
| Protection | Fragments and 7.62 mm ball and API: intended to hold, not tested. **FPV HE warhead on the cage: not survived; casualties can be killed** (largest charge within the tear-open threshold: roof 0.15 kg, sides 0.2 kg, ends 0.05 kg, rear door 0.25 kg). RPG-7 via cage: about 50 %. AT mine under track: capsule intended to survive, not calculated. Under belly: no. Direct artillery hit: no |
| Threat warning | 2 radars, acoustic array, 4 smoke tubes; alert, speed change, drive to cover, smoke; seconds, not immunity; sensor-only, no weapon; the main protection against FPV |
| Overwatch mast (optional) | Fischer26E-LE day/thermal sensor ball at 6.3 m, on the capsule roof, up in 10 s or less, only when stopped; sensor only, no weapon |
| Life support | Litter heating pads, filtered ventilation, cooling kit (generator running only: about 39.5 °C inside on a +45 °C day), O2 about 3.2 h at 4 L/min (two cylinders), CO alarm; no treatment en route |
| Test status | Nothing built, nothing tested |
