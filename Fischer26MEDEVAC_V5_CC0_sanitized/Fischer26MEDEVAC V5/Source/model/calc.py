#!/usr/bin/env python3
"""
Fischer26MEDEVAC V5 casevac UGV
RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
INVENTOR AND DESIGNER: Jan Fischer.
All rights in this document, in the vehicle design it describes and in the software of this package belong to
Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

calc.py - parametric sizing model (V5).
Every number in the documents (docs/) and the drawings is derived here. Change a parameter,
re-run, and bom.csv / spec.json / drawings regenerate consistently.

V3 owner decisions applied here: casualty cell 1.00 m high with litter tiers at 450 mm pitch
(block "litters"); discrete battery pack selection (block "battery"); motor ratings are SHAFT
ratings with an explicit motor+inverter efficiency; standard-fuse ceiling rule; hotel load built
from its parts and scaled with the number of masts; exact grade force; genset range and genset-only
mud speed net of hotel load and rectifier loss; former hidden constants moved into P.

V4 owner decisions applied here: capsule stiffeners as an explicit BOM line (side walls, roof, front
end wall; structural.py proves the roof/front sections are the lightest compliant T) with the structure
factor reduced 1.12 -> 1.04; genset 15 -> 18 kW (110 kg); hot-weather cooling kit (BOM line, hotel
load only while the genset runs, shed first); rear battery bay protection box (BOM line and
battery_packaging); mast kit mass from the 5-section tube geometry (mast.py).

V4b owner decisions applied here: genset 18 -> 20 kW (190 kg, ASSUMED) so the firm-field genset balance with the
cooling kit meets the 1.5 kW minimum; cage rear loading gate and front-module FPV net cover as BOM lines; track
contact 2.35 -> 2.45 m (+8 kg chassis); longitudinal CG and static road-wheel loads (block "mass_distribution");
hatch-frame stiffeners are L sections with tripping brackets (bracket mass in the stiffener line).

V5 owner decisions applied here: track width 0.40 -> 0.43 m and road arm 0.48 -> 0.52 m (mass and genset
procurement headroom: the design shall tolerate the heaviest credible genset, the catalogue 265 kg / 17.9 kW class);
running-gear mass deltas for the wider track and the longer arms as an explicit breakdown on the chassis and mud-kit
lines; front-module guard and deck mass DERIVED from the sized members (structural.py front_module) instead of the
V4 30 kg assumption; fuel-tank envelope; sensitivity case "genset_265kg_variant" (same vehicle, same springs, 265 kg
genset, 17.9 kW) written to spec.json "variants"; nominal ground-pressure target margin 8 %.

V5 FOLLOW-UP owner decisions applied here: the genset skid frame (inside its 190 kg) bears on the two module rails through two
S355 adapter flats (BOM line, 8 kg at x = +1.98); no 20 mm baseplate; front-module deck back to 6 mm 6082-T6 (it carries
only the winch, cooling kit, fuel tank and net-cover feet); aft guard posts stand on the rail tops. Track contact
2.45 -> 2.50 m (L/C 1.67) with the band, hull and mud-kit guard masses following the existing rules over the full
geometry change from the V4 final reference (2.45 m x 0.40 m). Torsion springs: concentric tube-over-bar per station
(structural.py torsion_spring), mass delta asserted there. Cage standoff split into side / roof / end values (blast
decision, blast_sdof.py); roof stiffener count may be set by the blast decision (roof_stiff_n_blast).

V5 FINAL MODEL owner decisions applied here: three-member series torsion springs (bar + inner tube + outer tube) with 10
anchor brackets on the hull floor (mass from structural.py, on the chassis line); winch on a steel cradle bolted between
the module rails (BOM line "Winch cradle", mass from structural.py); ground-pressure margin >= 8 % kept by the contact-length
rule (0.05 m steps, L/C <= 1.8; band, hull and mud-kit guards follow).

V5 MASS RECOVERY (owner decisions): spring stress rule tau_k <= 0.65 Rm (1700 MPa, 54SiCr6) with the coil-overs, arms and
pivots re-optimised for minimum mass (structural.py suspension); towing procedure limit 10 deg with the front-module rails
re-sized (structural.py front_module.rails); track contact reduced from 2.70 m in 0.05 m steps to the shortest length keeping the
8 % GP margin (block contact_length_rule, asserted). Battery 86 Ah and firm-field genset balance >= 1500 W follow from the gross.

V5 SUSPENSION REDESIGN (owner decision): the hull torsion springs (three-member springs + 10 anchor brackets) are replaced by
suspension inside the bolt-on track modules: per road wheel a trailing arm on the track-module frame beam and a coil-over
spring-damper (structural.py suspension). Chassis line: the V4 bars and V4 arms carried in the 470 kg base are removed and the
sized arms, coil-overs and pivots added (block running_gear_v5). Published wheel rate kept as a fixed parameter. The wheel needs
150 mm bump inside the track loop: the sprocket/idler raise is sized in structural.py (top-run clearance >= 30 mm). CAD alignment
(cad/README.md V5): overhang 0.88 m, fuel tank x 1.461 / y +0.095, genset x 1.961, sprocket x -1.711, deck 1.03 m, front posts
0.735 m, mast stub allowance 2.3 kg; front-module rails sized in structural.py (cantilever 1.020 m, front tow eyes at the rail tips).

RE-BASELINE (parametric chassis and vehicle re-size): the 470 kg chassis lump and the V5 running-gear deltas are replaced by
itemised chassis lines computed from the geometry (block chassis_lines; road wheel = cast A356 hub + press-on solid rubber tyre,
wheel bearings SKF 32009 X); band width and contact length by design_rule (lowest gross with GP margin >= 8 %, MMP <= 50 kPa,
L/C <= 1.80, OAW <= 2.25 m, inner band gap held); genset rating, rear-bay length and battery cell by the mass spiral (size());
wheel rate by the 0.25 m travel rule; the suspension station (design B family) and the front-module rails are sized in
structural.py and carried here (asserted there). Data: rear door clear width 0.895 m, 2 rear tow eyes, OAL over the tow lugs,
departure angle.

Usage: python3 calc.py
"""
import copy
import csv
import json
import math

G = 9.81

# --------------------------------------------------------------------------
# PARAMETERS (edit these)
# --------------------------------------------------------------------------
P = dict(
    # Mission
    evac_distance_km=20.0,        # one way, LZ to CCP
    cruise_speed_kmh=15.0,
    creep_speed_kmh=5.0,
    silent_zone_km=4.0,           # generator off inside this radius of the line
    creep_km_each_end=1.0,        # last km at creep at each end of the silent leg
    mission_reserve=0.25,         # energy reserve fraction (silent-leg case)
    full_mission_factor=1.10,     # margin on the generator-failure full mission on battery

    # Payload
    casualties=2,
    casualty_mass_kg=95.0,        # 95th percentile male with body armour removed
    kit_mass_kg=60.0,             # IFAKs, O2 bottle, blankets, medic bag

    # Capsule internal volume (m), clear of the liner. V3: height 0.75 -> 1.00 m (C-009).
    cap_len=2.50, cap_wid=0.90, cap_hgt=1.00,

    # Litter geometry (V3 owner decision). "Bed" = top surface of the litter bed, the surface the
    # casualty lies on; the litter underside is bed - depth. Heights above the cell floor (clear of liner).
    litter_len_mm=2290.0, litter_wid_mm=560.0,   # STANAG 2040 litter envelope
    litter_lower_bed_m=0.150,
    litter_pitch_m=0.450,         # upper bed = lower bed + pitch = 0.600 m
    litter_depth_m=0.060,         # litter bed + frame depth
    litter_clear_min_m=0.350,     # required clear height above each bed: supine adult ~250-300 mm + access

    # Rear door (top-hinged; litters loaded on slide rails at the lower rail height)
    rear_door_w_m=0.895, rear_door_h_m=0.65, rear_door_sill_m=0.08,   # RE-BASELINE data (owner): clear width 895 mm (was 0.90)

    # Armour
    wall_steel_mm=6.0,            # Armox 600T, walls/floor/ends
    roof_steel_mm=8.0,            # Armox 600T, roof (top attack)
    steel_density=7850.0,         # kg/m3
    liner_mm=10.0,                # UHMWPE spall liner, all faces
    liner_areal_kg_m2=10.0,       # ~0.98 g/cm3 * 10 mm
    wall_stiffener_m=0.015,       # stiffener depth added to the wall build-up (was a hidden constant)
    structure_factor=1.04,        # V4: welds (~10 kg) + rear-door frame, hinges, latches (~15 kg) over bare plate;
                                  # stiffeners are now an explicit BOM line (structural.py structure_factor_allocation)

    # Capsule stiffeners (V4, explicit mass). S355 fabricated T: web h x t, outer flange b x t; the plate
    # flange is the armour itself (not counted here). structural.py checks every section and proves the roof
    # and front sections are the lightest compliant ones in its catalogue (lightest_T).
    side_hatch_w_m=0.90, side_hatch_h_m=0.65,       # left side hatch, centred on cell height
    side_stiff_web=[130.0, 6.0], side_stiff_flange=[70.0, 8.0],
    side_stiff_len_m=None,        # derived: 3 x cap_len (right mid-height; left sill and head) + 2 x side_hatch_h_m
    roof_stiff_n=7,               # transverse, outside the armour, under the cage; equal spacing cap_len / (n + 1).
                                  # V5 FOLLOW-UP: 3 -> 7 (blast decision; the quasi-static rule needs 3)
    roof_stiff_n_blast=7,         # V5 FOLLOW-UP owner option (iii) closer stiffener spacing: 0.625 -> 0.3125 m
    roof_stiff_web=[60.0, 4.0], roof_stiff_flange=[40.0, 4.0],   # lightest_T at the 0.3125 m pitch (was 105x4 + 30x5)
    front_stiff_n=1,              # front end wall, horizontal at mid-height
    front_stiff_web=[60.0, 4.0], front_stiff_flange=[30.0, 4.0],
    # rear end wall = door + sill + header: no stiffener (V4 owner decision)

    # Standoff cage
    # V5 FOLLOW-UP: standoff per face (blast decision, blast_sdof.py). Side: OAW <= 2.25 m (20 ft door 2.34 m); roof:
    # OAH <= 2.262 m (door 2.28 m, mast removed for transport); ends unchanged (no owner option).
    # Decision (blast_sdof.py, V5 FOLLOW-UP): no option inside the bounds makes cases (b) and (c) pass; the best combination
    # is side 0.60 m (the left-wall hatch field then survives 0.09 kg, the most any option in the mass headroom gives) +
    # roof 0.50 m with 7 roof stiffeners (roof field 1.11 kg); the published protection limit is in blast_sdof.json.
    cage_standoff_side_m=0.60, cage_standoff_roof_m=0.50, cage_standoff_end_m=0.40,
    cage_oaw_max_m=2.25, cage_oah_max_m=2.262,
    # FINAL ENGINEERING PASS (owner decision 3): rear bay standoff hood. The rear battery bay stood 260 mm behind the cage rear plane
    # with no slat standoff. The hood (same 30 x 5 slat at 60 mm pitch + net construction and areal mass as the cage) covers the bay's
    # rear face at the END standoff (rear panel 0.40 m behind the bay rear face) and its top face at the ROOF standoff (top panel 0.50 m
    # above the bay lid, a top-attack face like the roof), closed by two side panels; it is carried ON THE LOADING GATE (bolted to the
    # gate bottom rail and to a gate cross rail at the hood top level) so it swings up and aft with the gate: a fixed hood would block
    # the gate swing (the gate's lowest edge sweeps within 30 mm of the bay lid) and the litter rails deployed at the sill. Width:
    # 35 mm from the band inner edge (the band rule of the tow frame). The rear panel below the rope line is a central tongue 35 mm
    # clear of the ASSUMED 24 mm tow rope at 0 / +-10 deg (the rope passes beside the tongue; the gate can close with the rope
    # attached); the panel above the rope line is 35 mm over the rope. Side panels from the gate bottom height (bay lid + 30 mm) up.
    bay_hood_fitted=1, bay_hood_band_clear_m=0.035, bay_hood_rope_clear_m=0.035, bay_hood_rope_d_m=0.024,
    bay_hood_rope_angle_deg=10.0,  # towing procedure limit (+-10 deg lateral, as structural.py RT and FM-CHS-025)
    bay_hood_side_gap_m=0.030,    # side-panel bottom above the bay lid = the gate bottom gap (cad GATE_BOT_GAP)
    cage_frame_tube_m=0.040,      # cage frame SHS 40 x 40 x 3 6082-T6 (structural.json cage.frame; cad TUBE)
    cage_bar_pitch_mm=60.0,       # 2/3 of 85 mm (PG-7 caliber)
    cage_areal_kg_m2=12.0,        # 6082-T6 flat bar 30x5 at 60 mm pitch + frame
    net_areal_kg_m2=0.8,

    # Chassis
    track_contact_len_m=2.9,     # V5 MASS RECOVERY (owner): reduced from 2.70 m in 0.05 m steps to the shortest length keeping the
                                  # baseline GP margin >= 8 % with L/C <= 1.80 (2.55 m gives 7.70 %); calc.py asserts it (block
                                  # contact_length_rule). History: V5 SUSPENSION REDESIGN 2.70, FINAL MODEL 2.55, FOLLOW-UP 2.50,
                                  # V4b 2.45 m
    contact_len_rule_step_m=0.05, length_to_centres_max=1.80,
    track_contact_len_v4_m=2.45,  # V4 final reference of the m_chassis / m_mud_kit base masses (with track_width_v4_m)
    gp_max_kpa=15.0,              # FM-SYS-011 nominal ground pressure limit
    mmp_max_kpa=50.0,             # FM-SYS-012 mean maximum pressure limit (RE-BASELINE: now a parameter checked in calc.py)
    gp_margin_min=0.03,           # V4b owner rule: (limit - GP) / limit >= 3 %
    gp_margin_target=0.08,        # V5 owner target for the baseline (190 kg genset): margin >= 8 %, so that the 265 kg genset
                                  # variant (+75 kg x 1.05 margin, about +2.7 % GP) still meets the 15 kPa limit itself
    track_width_m=0.57,           # V5 owner decision (0.40 -> 0.43 m): GP headroom for the heaviest credible genset;
                                  # OAW = centres + width = 1.93 m (20 ft container door 2.340 m: electrical.py transport)
    track_width_v4_m=0.40,        # V4 final value, kept for the V5 running-gear mass delta below
    track_centres_m=None,         # RE-BASELINE: derived = track_inner_gap_m + track_width_m (was 1.50 m fixed)
    track_inner_gap_m=1.07,       # RE-BASELINE: clear gap between the two bands = CAD PAN_SPAN (V5: 1.50 - 0.43). Held, so the V floor
                                  # pan, the under-floor bays, the rear bay width (0.90 m) and the rear tow eyes (|Y| 0.52 m) keep their
                                  # CAD positions; a wider band moves the band outer edge outwards. OAW = gap + 2 w <= cage_oaw_max_m
    track_width_rule_step_m=0.01,  # RE-BASELINE design rule: band width searched from track_width_v4 rule start below in 0.01 m steps
    track_width_rule_from_m=0.43,
    ground_clearance_m=0.50,
    floor_pan_m=0.20,             # V floor pan depth under the capsule (was a hidden constant)
    overhang_m=None,              # derived: front module + rear track end behind the cage. V5 CAD alignment: 0.63 + 0.25 = 0.88 m at
                                  # L = 2.55 m (cad/README 4.8: 10 + 540 genset + 10 + 70 guard front rail); was 0.85 (0.60 + 0.25).
                                  # OAL = cage + overhang
    front_module_len_m=0.63,      # CAD: front module length ahead of the cage (front face of the guard front rails)
    approach_angle_cad_deg=40.3,  # HISTORY: cad/README V5 value at sprocket_raise 0.060 m (formula check only); the published approach
                                  # angle is vehicle.approach_angle_deg, computed from the geometry
    track_pitch_m=0.10,           # track / sprocket pitch (also used by structural.py)
    road_wheel_dia_m=0.44,        # road wheel diameter (drawings/CAD WHEEL_R 220)
    # Track band length per side from the CAD track outline: perimeter of the wheel-centre polygon (road wheels over
    # the contact length, sprocket and idler at +-(L/2 + drive_sprocket_offset_m) raised sprocket_raise_m) plus the wrap
    # 2 pi (wheel radius - band thickness / 2) at the band mid-plane (cad/build_cad.py TRACK_BAND_T, SPROCKET_RAISE).
    track_band_t_m=0.040,
    sprocket_raise_m=0.22,       # sprocket/idler centres above the road-wheel centres (CAD V5 0.060; V5 MARGINS 0.210 m).
                                  # RE-BASELINE: set from structural.py suspension.track_loop (smallest 10 mm step with the road wheel
                                  # >= 35 mm under the top run at the bump stop), which asserts it; the selected station passes at it
    track_band_areal_kg_m2=40.0,  # ASSUMED rubber band track with steel cords, kg per m2 of band (length x width). Consistent
                                  # with the V4b history: +8 kg for 2 x 0.10 m longer contact = 0.16 m2 of 0.40 m band
                                  # (6.4 kg at 40 kg/m2) + about 1.6 kg of hull. Supplier value OPEN.
    susp_wheel_rate_n_per_mm=48.26,   # RE-BASELINE: set by wheel_rate_rule = max(baseline, 265 kg variant) peak static wheel load /
                                  # (susp_travel_m - susp_bump_m), rounded UP to 0.01 N/mm, so the travel stays 0.25 m (0.10 m peak
                                  # static + 0.15 m bump) at the converged loads. V5: 37.77 N/mm kept fixed (owner)
    # ---- RE-BASELINE: PARAMETRIC CHASSIS (replaces the 470 kg m_chassis lump and its running-gear deltas) ----
    # Every chassis line is computed from the geometry (block chassis_lines). Basis per line: CALCULATED (geometry x density),
    # CATALOG (cited), ASSUMED (reason given), SIZED (structural.py suspension / front module, asserted there).
    # V floor pan ("hull tub"), cad/build_cad.py relations: PAN_T 6 mm S355, PAN_SIDE_DROP 80 mm, PAN_L = capsule ext. length,
    # PAN_HW = (track centres - track width) / 2 = inner gap / 2, keel at the ground clearance, top at + floor_pan_m.
    pan_t_mm=6.0, pan_side_drop_m=0.080,
    pan_band_gap_m=0.010,         # CAD FINDINGS CLOSED: pan half-width = inner gap / 2 - 10 mm (cad PAN_BAND_GAP; was inner gap / 2)
    # track-module frame beam: S355 RHS b x h x t (b, t: suspension study; h: sized in structural.py suspension.beam, asserted)
    beam_b_mm=80.0, beam_t_mm=5.0,
    ext_plate_t_mm=8.0,           # ASSUMED: beam extension side plates to the idler / sprocket axle bosses (2 per end, 8 mm S355)
    ext_boss_R_m=0.080, ext_boss_wall_mm=10.0,   # ASSUMED axle boss ring (suspension study R 0.08 m), 80 mm long
    # CAD FINDINGS CLOSED: drawn extension outline (suspension_rules.py ext_outline, asserted in structural.py): level step at
    # pivot z - pivot edge for +-ext_step_dx around a pivot that lies in the extension, boss half-arc in ext_arc_n segments; the boss
    # disc is cut out of the plates; 2 end discs per boss ring (inner solid, outer with the stub-axle / motor bore), ext_plate_t thick
    susp_pivot_edge_m=0.040, ext_step_dx_m=0.045, ext_arc_n=24,
    idler_dx_m=0.12,               # CAD FINDINGS CLOSED (owner decision 1): idler centre ahead of the mirror of the sprocket centre;
                                  # design input held at the station-search position; structural.py asserts the station-1 fixed
                                  # parts >= 10 mm from the idler boss ring and stub axle (and reports the smallest clearing step)
    idler_x_abs_m=None,           # derived: drive_sprocket_x_abs_m + idler_dx_m
    # road wheel (RE-BASELINE): cast aluminium hub (A356-T6) with a press-on solid rubber tyre on a steel base band, the
    # construction of light rubber-track undercarriages and industrial press-on tyres. Mass CALCULATED from the geometry below
    # (no catalogue mass found); load capacity CATALOG: Camso press-on tyre 14x5x10 (OD 356-357, width 127, base 254 mm):
    # 795 kg at 25 km/h (lower of the load-wheel / steering-wheel columns), camso_presson_tyre_databook (URL in the spec
    # basis). Tyre section height 51 mm = (356 - 254) / 2 (catalogue size), scaled to the model's bare wheel diameter.
    wheel_w_ref_mm=150.0,         # V5 CAD wheel width on the 0.43 m band; RE-BASELINE rule: wheel width = 150 x w / 0.43 (the
                                  # wheel covers the same fraction of the band as in V5; transverse band stiffness ASSUMED as in V5)
    wheel_w_ref_band_m=0.43, wheel_w_mm=None,   # derived (rounded up to 1 mm)
    tyre_section_h_mm=51.0, tyre_base_band_t_mm=6.0,   # ASSUMED 6 mm steel base band of the press-on tyre
    tyre_rubber_density=1150.0,   # ASSUMED solid-tyre rubber compound, kg/m3 (1100..1200 typical)
    tyre_cap_ref_kg=795.0, tyre_cap_ref_w_mm=127.0, tyre_cap_ref_kmh=25.0,   # CATALOG (Camso 14x5x10, 25 km/h)
    tyre_cap_url="https://admin.bigtyres.co.uk/media/landingpages/documents/camso_presson_tyre_databook.pdf",
    hub_al_density=2680.0,        # A356-T6 cast aluminium (ASSUMED alloy)
    hub_rim_t_mm=8.0, hub_web_t_mm=12.0, hub_boss_wall_mm=10.0,   # ASSUMED hub section (rim under the tyre base, disc web, boss)
    # wheel bearings: pair of SKF 32009 X taper roller bearings on the 45 mm spindle (owner spindle 45 mm 42CrMo4), CATALOG:
    # d 45, D 75, T 20 mm, C 67 kN (RS; another listing gives 71.7, the lower is used), C0 80 kN, 0.344 kg
    brg_name="SKF 32009 X", brg_d_mm=45.0, brg_D_mm=75.0, brg_T_mm=20.0, brg_C_kn=67.0, brg_C0_kn=80.0, brg_kg=0.344,
    brg_url="https://sg.rs-online.com/web/p/roller-bearings/0506775 ; "
            "https://agrodoctor.eu/drive/75384-32009-x-skf-tapered-roller-bearing-45-x-75-x-20-mm.html",
    brg_e=0.40, brg_Y=1.5, brg_Y0=0.8,   # ASSUMED calculation factors (typical 320..X series values; SKF table not retrieved)
    brg_s0_min=2.0,               # ASSUMED static safety C0 / P0 at 3 g (same rule as the coil-over spherical bearings)
    brg_lat_frac_3g=0.30,         # ASSUMED lateral wheel force / vertical at 3 g (side slope 30 %, guide-horn loads)
    brg_lat_frac_run=0.10,        # ASSUMED lateral / vertical in running (life case)
    brg_life_min_km=10000.0,      # ASSUMED L10 life requirement at the static peak wheel load
    hub_sundries_kg=0.30, spindle_collar_kg=0.40,   # ASSUMED seals, nut, cap / spindle collar per wheel (suspension study)
    spindle_d_mm=45.0, spindle_extra_mm=20.0, spindle_fy_mpa=650.0,   # owner: 45 mm 42CrMo4 QT; length arm plane -> wheel
                                  # outer face + 20 mm; fy 650 MPa (EN 10083-3, 40..100 mm, APPROX)
    stub_axle_od_mm=80.0, stub_axle_len_mm=200.0,   # ASSUMED idler stub axle (suspension study R 0.040 m), solid
    sprocket_disc_t_mm=10.0, sprocket_rim_kg=3.0, sprocket_hub_kg=2.0,   # ASSUMED: 2 S355 discs at the bare wheel diameter
                                  # + drive bars + hub flange per sprocket
    tensioner_kg=10.0,            # ASSUMED grease-cylinder idler tensioner with recoil spring and slide, per track
    module_mount_brackets=8, module_mount_bracket_kg=7.988,   # CAD FINDINGS CLOSED (owner decision 9): 4 bolted track-module-to-hull
                                  # mounts per module, SIZED in structural.py module_mounts (mass per mount asserted there)
    tow_rear_n=2,                 # owner: 2 rear tow eyes
    # CAD FINDINGS CLOSED (owner decision 5): rear tow eyes relocated AFT onto a rear tow frame (2 RHS ties in the slots beside the
    # rear bay, welded to the hull rear end plate, joined behind the bay by an RHS cross beam; a horizontal lug on a cap plate at
    # each tie end). Sections SIZED in structural.py rear_tow_frame (asserted); geometry rules here (positions), mass below.
    tow_rear_tie_mm=[50.0, 80.0, 8.0],    # tie RHS b (lateral, |Y| from the bay side) x h (vertical) x t
    tow_rear_beam_mm=[50.0, 80.0, 5.0],   # cross beam RHS b (along x) x h (vertical) x t
    tow_rear_cap_t_mm=20.0,                # tie end cap (Z-quality plate): the lug is welded on its outer face, the cap spans the side walls
    tow_rear_lug=[15.0, 42.0, 64.0, 24.0],   # lug plate t, outer radius (= hole distance from the cap), width, hole d0 (mm)
    tow_rear_beam_gap_m=0.010,            # bay rear face to the cross-beam front face (fixed-to-fixed 10 mm rule)
    tow_rear_band_clear_m=0.035,          # lug and the ASSUMED 4.75 t shackle eyes (OD 48) >= 35 mm from the band inner edge
    tow_rear_shackle_eye_r_m=0.024,
    tow_rear_frame_kg=None,               # derived (rear_tow_frame)
    # FINAL ENGINEERING PASS (owner decision 1): tow-frame tie bases on the hull rear end plate. The 6 mm end plate alone fails locally
    # (plate_fe.py tow_base: plate FE, scikit-fem Argyris). Each tie passes through a cut-out in the 6 mm end plate and is welded all
    # round to a BACKING PLATE in the pan corner pocket (|Y| from tow_base_backing_y_in_m to the side-strip inner face, from the V-plate
    # inner face up to the top chord; welded to the end plate, side strip, V plate and chord; through-thickness quality EN 10164 Z35);
    # a full-width TOP CHORD flat (b along x, t) under the pan top edge between the side strips supports the end plate's free top edge
    # and the backings. Backing thickness and chord SIZED in plate_fe.py (lightest catalogue set with every check <= 0.8), asserted there.
    tow_base_backing_t_mm=25.0, tow_base_backing_y_in_m=0.40, tow_base_chord_mm=[140.0, 10.0],
    # HULL HARD POINTS (owner decision on D-49): the 6 mm V plate cannot carry the module-mount moments in local bending (plate_fe.py
    # module_mount_seats, util 12.2 bare; doublers do not close it). Load path: a closed longitudinal KNEE BOX along each knee, formed by
    # the V plate (bottom) and the side strip (outer wall) of the pan plus a new TOP PLATE and a new INNER WEB, running end plate to end
    # plate (rear: to the tow-base backing face, the pocket between the web and the backing filled by a REAR CLOSURE BLOCK of the
    # backing thickness, flush with the backing face); at each module-mount station two transverse BULKHEADS inside the box (the front
    # station's fore one is the front end plate, the rear station's aft one the backing + closure block) and a tapped BOLTING BLOCK on
    # the V-plate inner face between them (web face to side strip),
    # into which the mount bolts thread from below (the mount bolts to the hard point, not to the 6 mm plate). No transverse frame
    # crosses the hull floor: the under-floor battery bays fill |Y| 0.083..0.323 m from Z 0.58 m to the pan top over the full length
    # (0..55 mm left under them); the box carries the mount torque to the end plates (plate_fe.py hull_hard_points). Inside the box a
    # LINER plate on the V plate (web face to side strip) and on the side strip (liner to top plate) thickens the two pan walls of the
    # box in its two END SEGMENTS (end support to the end station's inner bulkhead), where the box carries about twice a station's
    # torque and the 6 mm pan plates alone fail in shear; hp_liner_len_m [front, rear] follows the station positions (structural.py
    # module_mounts), asserted in plate_fe.py. Members S355
    # (Armox is not used and not welded as structure here). Geometry rules: web bay-side face 10 mm + 1 mm outboard of the under-floor
    # bay outboard edge (CAD fixed-to-fixed 10 mm rule); top-plate top face 10 mm + 1 mm under the tow-base top chord (Z 0.690 m;
    # the shear pads' underside is Z 0.694 m); block length = the mount seat length. Thicknesses SIZED in plate_fe.py (lightest
    # catalogue set with every check <= 0.8), asserted there.
    hp_fitted=1, hp_web_clear_m=0.011, hp_top_z_m=0.679, hp_block_len_m=0.100,
    hp_top_t_mm=10.0, hp_web_t_mm=8.0, hp_bulkhead_t_mm=8.0, hp_block_t_mm=30.0, hp_liner_t_mm=6.0, hp_bulkheads_per_side=8, hp_bulkheads_lined_per_side=4, hp_blocks_lined_per_side=2, hp_liner_len_m=[0.377, 0.351],
    hp_stations_per_side=4,
    tow_rear_base_k_knm_rad=9400.0,       # tie-base rotational stiffness (in plan) of the backed end plate, plate_fe.py FE (rounded DOWN
                                          # to 100 kNm/rad; asserted <= the FE value there); structural.py checks the portal for FIXED and
                                          # for this SPRING base (envelope)
    tow_front_lugs_kg=0.958, tow_front_caps_kg=3.222,   # CAD FINDINGS CLOSED: drawn front lugs (2 x 10 mm, Type A outline, hole
                                  # 24) and end caps (2 x 12 x 80 x 190 mm); was 0.72 / 2.29 (V5 lug); asserted in structural.py
    tow_front_lug_z_bot_m=0.596,          # CAD FINDINGS CLOSED: front tow-lug underside z (rail centroid - lug t / 2), SIZED in
                                          # structural.py (front rails, lug), asserted there; a body point of the approach angle
    tow_front_lug_beyond_front_m=0.096,   # CAD RE-BASELINE (cad/build_cad.py, measured): rail tip 10 mm behind the guard front face
                                          # + 12 mm end cap + 94 mm lug (hole at the lug outer radius 47 mm from the cap, Type A end
                                          # radius 47 mm; structural.json tow_eyes.lug, front_module.tow_eye_rails.x_eye_m 2.36) = 0.096 m.
                                          # Was 0.086 (V5 lug: outer radius 42 mm, hole at 2.355 m); the lug grew with the gross, this
                                          # input did not (OAL over the tow lugs 4.478 -> 4.488 m). proofs.py checks it against x_eye.
    fastener_allowance_frac=0.05,  # ASSUMED fasteners, welds, small brackets: 5 % of the itemised lines other than the bands
    # suspension inputs SIZED in structural.py suspension (asserted there); used for the beam geometry and station masses
    susp_station_kg=26.7905, susp_bump_stop_kg=0.0611, susp_arm_L_m=0.345, susp_pivot_z_m=0.315, susp_beam_h_mm=120.0,
    susp_beam_bot_z_m=0.235, susp_z_stop_m=0.3757, susp_arm_y_mm=170.0, susp_wheel_y0_mm=270.0, susp_arm_od_mm=101.6,
    susp_travel_m=0.25,           # wheel travel rule (owner / suspension study): peak static deflection 0.10 m + 0.15 m bump
    susp_bump_m=0.15,
    fm_rails_kg=34.846,           # front-module rails, 2 x RHS 60x190x4 x 1.020 m: SIZED in structural.py front_module.rails
    track_guard_t_m=0.002,        # ASSUMED mud-kit track guard: 2 mm steel over the top run, widened with the band
    rolling_coeff_soft=0.18,      # saturated chernozem / rasputitsa mud, tracked (silent-leg sizing case)
    rolling_coeff_firm_field=0.10,  # dry field track / frozen ground, tracked (intermediate case)
    rolling_coeff_hard=0.05,
    max_grade=0.35,               # tan(theta); force uses the exact incline form m g (c cos th + sin th)

    # Powertrain. Power convention (V3, C-199): motor_peak_kw_each / motor_cont_kw_each are SHAFT
    # ratings. DC bus power = shaft power / motor_inverter_eff. drivetrain_eff is battery terminals ->
    # sprocket = motor_inverter_eff x final_drive_eff, so the mechanical part (final drive + track
    # sprocket) is final_drive_eff = drivetrain_eff / motor_inverter_eff = 0.80 / 0.92 = 0.870.
    # Cruise and grade powers below are DC (battery-terminal) powers = sprocket power / drivetrain_eff.
    drivetrain_eff=0.80,          # battery terminals -> sprocket
    motor_inverter_eff=0.92,      # DC bus -> motor shaft (inverter x motor)
    motor_eff=0.95,               # motor alone (shaft / electrical input); inverter = 0.92 / 0.95
    motor_peak_kw_each=20.0,      # SHAFT
    motor_cont_kw_each=10.0,      # SHAFT
    battery_wh_per_kg=150.0,      # LFP pack level incl. BMS, enclosure
    battery_usable=0.90,
    gen_kw=28.5,                  # V4b: 18 -> 20 kW (firm-field balance with cooling kit >= 1.5 kW); electrical output
                                  # before the rectifier/DC-DC. RE-BASELINE: sized by genset_rule (smallest gen_kw_step from 20 kW
                                  # with the firm-field balance incl. the cooling kit >= gen_balance_firm_min_kw at cruise speed)
    gen_kg_per_kw=9.5,            # RE-BASELINE, ASSUMED specific mass anchored on the ASSUMED 20 kW / 190 kg open-frame DC set:
                                  # m_gen = 9.5 kg/kW x gen_kw (linear; no catalogue set in the 870x540x675 envelope is known)
    gen_kw_step=0.5, gen_kw_from=20.0,
    rectifier_eff=0.95,           # genset rectifier + DC-DC into the HV bus
    dcdc_eff=0.92,                # HV -> 24 V aux converter
    gen_sfc_l_per_kwh=0.30,       # small diesel genset, electrical
    fuel_l=25.0,
    fuel_density=0.84,

    # Fixed masses (kg)
    m_chassis=None,               # RE-BASELINE: derived = sum of the parametric chassis lines (block chassis_lines). History:
                                  # V5 470 kg lump: hull tub, suspension, idlers, sprockets, tracks (V4: +12 kg for 2 x 0.15 m longer track run
                                  # and hull; V4b: +8 kg for 2 x 0.10 m longer track run and hull). V5: the BOM line is this
                                  # base + the explicit running-gear deltas (block running_gear_v5); the front-module rails
                                  # (2 x RHS 60x190x4, ~29 kg) remain carried in this base by assumption (cad/README)
    m_motors=80.0,                # 2x hub-drive incl. inverters
    m_gen=None,                   # RE-BASELINE: derived = gen_kg_per_kw x gen_kw. V5: 190 kg; the 265 kg / 17.9 kW catalogue class is the "genset_265kg_variant"
                                  # sensitivity case (variant_* below). V4b: 20 kW DC diesel genset, open frame, dry. ASSUMED: an open-frame DC set scaled from the
                                  # 18 kW class (175 kg in V4; published 18 kW DC sets with a marine sound enclosure weigh
                                  # ~265 kg, e.g. Fischer Panda AGT-DC 18000)
    m_fuel_system=12.0,
    m_winch=35.0,                 # 2 t electric winch, 30 m synthetic rope, ground anchor stake kit
    m_winch_cradle=26.304,           # V5 FINAL MODEL owner: steel cradle bolted between the two module rails (the winch no longer
                                  # stands on the deck): set from structural.py front_module.winch_cradle.mass_kg, which asserts it
    m_mud_kit=20.0,               # (V4 final base at 2.45 x 0.40 m track) sprocket mud windows, track guards, belly-plate smoothing, sealed battery-bay doors
    m_capsule_fitout=180.0,       # doors, hatch, litter mounts, isolators, heating pads, ventilation, O2, lights, cameras
    m_electronics=60.0,           # fiber spool 20 km, INS, cameras, compute, radio
    m_mast_kit=24.8,              # per mast, V4: 5-section mast from tube geometry incl. collars +25 % (mast.py
                                  # mast_mass_kg, 16.7 kg, rounded up), tilt base + actuator 5 kg,
                                  # Fischer26E-LE ISR gimbal 1.5 kg (ASSUMED, owner to confirm), cabling 1.5 kg (doc 16)
    m_mast_stub_kg=2.3,           # per mast, V5 CAD alignment (2.1 -> 2.3): 500 mm stub post 100x3 6061-T6 (CAD 1.23 kg) + 10 mm
                                  # flange and 6 mm top plate (CAD 1.09 kg, ASSUMED thicknesses); cad/README section 7
    n_masts=1,                    # fitted in baseline; mount provision for 2 (front and rear)
    # Battery packaging (V3): two under-floor bays (CAD BATT_BAY_L/R, 240 x 120 x (capsule length - 400) mm)
    # plus a rear bay in the rear chassis module, below the door sill and the fibre spool.
    bay_under_w_m=0.240, bay_under_h_m=0.120, bay_under_n=2,
    bay_rear_l_m=0.65, bay_rear_w_m=0.900, bay_rear_h_m=0.250,   # V4: 0.20 -> 0.25 m for packing margin with the 86 Ah pack.
                                  # RE-BASELINE: bay_rear_l_m sized by bay_rule (smallest 0.01 m step from 0.40 m with the pack <=
                                  # pack_wh_per_l_min); the bay grows rearwards only (CAD: width 0.90 m between the tow eyes, bottom at
                                  # the ground clearance, lid 30 mm under the gate, 50 mm under the door sill: no other free direction)
    bay_rear_l_rule_from_m=0.40, bay_rear_l_rule_step_m=0.01, bay_rear_x0_gap_m=0.010,   # CAD: 10 mm fire barrier ahead of the box

    pack_wh_per_l_min=160.0,      # ASSUMED lower bound of LFP pack-level volumetric energy density incl. BMS, busbars, enclosure
    # Rear battery bay protection box (V4): Armox 600T on the rear (outboard) and top faces, S355 on the bottom,
    # the capsule-side (front) face and the sides, ceramic-fibre fire barrier on the capsule-facing (front) face.
    # Plate areas on the bay dimensions above (mid-plane approximation; corner overlaps and fasteners not counted).
    bay_rear_armour_mm=6.0, bay_rear_mild_mm=3.0,
    bay_fire_barrier_mm=10.0, fire_barrier_density=320.0,   # ceramic-fibre board, kg/m3 (ASSUMED, 250-400 typical)
    # Hot-weather cooling kit (V4): 24 V DC compressor unit in the front module, duct through the ventilation
    # intake. Hotel load ONLY while the genset runs; load-shedding priority 1 (shed first on genset failure
    # and in the silent leg), so the battery sizing cases exclude it and the genset balances include it.
    m_cooling_kit=14.0, cooling_kit_w=600.0, cooling_kit_cooling_kw=1.0, cooling_kit_fitted=1,
    gen_balance_firm_min_kw=1.5,  # V4 requirement: genset balance on firm field incl. hotel and cooling kit
    # V5 sensitivity case: heaviest credible genset, catalogue Fischer Panda AGT-DC 18000 class (fits the 870x540x675 mm
    # envelope), same vehicle and same springs (wheel rate of the baseline), same x position.
    variant_name="genset_265kg_variant", variant_m_gen=265.0, variant_gen_kw=17.9, variant_gen_x_m=1.961,
    m_cage_gate=7.1,              # V4b: cage rear loading gate frame, hinges, latch (CAD 7.1 kg; gate slats are part of the cage areal mass)
    m_fibre_fairlead_kg=0.6,      # V5: fibre roller fairlead in the gate top rail (2 rollers r 40 mm, bracket), ASSUMED; in the gate line
    m_front_net_cover=10.0,       # V4b: front-module FPV net cover on a light frame over the genset, winch and cooling kit
    m_genset_adapter_bars=8.0,    # V5 FOLLOW-UP owner: 2 x S355 flat adapter bars, genset skid -> module rails, at x = +1.98
    # adapter flats (ASSUMED geometry, structural.py checks them): transverse across both rails, length x width (X) x
    # thickness (Z) in mm; 20 mm thick so the genset stays at the CAD height of the removed 20 mm baseplate; centred at
    # x_genset +- dx (50 mm inside the 540 mm skid ends)
    genset_adapter_bar_mm=(1000.0, 25.0, 20.0), genset_adapter_bar_dx_m=0.22,
    m_front_module_guard=None,    # V5: DERIVED below from the deck plate and the guard members (was 30 kg ASSUMED in V4b; the
                                  # CAD guard of 7.26 m SHS 40x40x3 alone is 25.3 kg, so 30 kg did not cover deck + guard)
    # V5 front module members (structural.py front_module checks these exact sections and asserts they are the
    # smallest catalogue sizes meeting utilisation <= 0.8). Lengths from the CAD front module (cad/build_cad.py:
    # guard front frame Y +-510 post centres, front posts Z 510..1435, aft posts Z 716..1435, top longitudinals
    # X 1731..2241).
    fm_deck_l_m=1.03, fm_deck_w_m=1.06,   # deck plate X 1281..2311 (CAD V5, was 1.00), Y +-530
    fm_deck_t_mm=6.0,             # V5 FOLLOW-UP: back to 6 mm (the genset bears on the rails through the adapter bars)
    al_density=2700.0,
    # guard members: name -> [count, length m, SHS a mm, SHS t mm]; S355
    fm_guard=dict(front_rail_bot=[1, 0.98, 70.0, 4.0],   # V5: 40x40x3 -> sized for the fairlead pull (structural.py)
                  front_rail_mid=[1, 0.98, 70.0, 4.0],   # V5: 40x40x3 -> sized for the fairlead pull
                  front_rail_top=[1, 0.98, 40.0, 3.0],
                  front_posts=[2, 0.735, 60.0, 4.0],     # V5 CAD: posts on the rails, Z 0.696..1.431 (was 0.93)      # V5: 40x40x3 -> sized for the fairlead reactions; V5 FINAL MODEL 60x3 -> 60x4 (fairlead raised with the winch cradle)
                  aft_posts=[2, 0.74, 40.0, 3.0],        # V5 FOLLOW-UP: on the rail tops (Z 696..1435), no baseplate
                  top_longitudinals=[2, 0.51, 40.0, 3.0]),
    # Fuel tank (V5): 25 L, envelope ASSUMED until a tank is designed; in m_fuel_system. V5 CAD alignment: in the cage front
    # standoff on the deck beside the cooling kit, centre x = +1.461 m (cg_x_m fuel), y = +0.095 m (CAD X 1.311..1.611,
    # Y -0.155..0.345)
    fuel_tank_y_m=0.095,
    fuel_tank_envelope_m=(0.500, 0.300, 0.200),   # Y x X x Z, ASSUMED
    fuel_tank_wall_m=0.003,       # ASSUMED aluminium tank wall, for the internal volume
    fuel_ullage_frac=0.05,        # tank internal volume >= fuel x (1 + 5 %): diesel expands ~0.08 %/K, so 5 % covers a
                                  # ~40 K fill-to-hot-soak rise (3.4 %) plus vapour space; ASSUMED design rule
    genset_envelope_m=(0.870, 0.540, 0.675),   # procurement envelope for the 20 kW set (Y x X x Z), fixed by the CAD front module
    # Genset basis (ASSUMED): custom open-frame DC set: 1.3 L three-cylinder diesel (~21 kW class) + permanent-magnet
    # generator + rectifier, no acoustic enclosure. No catalogue set is known that meets both 870x540x675 mm and 190 kg.
    m_threat_warning=25.0,        # 2x 24 GHz radar 3 kg, acoustic array 1 kg, 4x obscurant dischargers + mounts 14 kg, 4 grenades 6 kg, cabling 1 kg (doc 13)
    m_margin_frac=0.05,

    # Electrical architecture
    batt_cells_series=108,
    cell_v_nom=3.2, cell_v_max=3.6, cell_v_min=2.8,   # LFP (were hidden constants)
    cell_ah_options=[50.0, 65.0, 72.0, 86.0, 100.0, 105.0, 125.0, 160.0],   # standard prismatic LFP cells, 108s. RE-BASELINE: + 125 Ah
                                  # (EVE LF125: 200.7 x 33.25 x 172.0 mm, 2.39 kg, 3.22 V; https://evlithium.com/LiFePO4-Battery/
                                  # eve-lf125-125ah-lifepo4-battery-cell.html) and 160 Ah (EVE LF160: 173.9 x 53.9 x 153.5 mm, 3.0 kg;
                                  # https://new.lifepo4.com.au/?p=5298). No real 110 / 120 / 130 Ah LFP prismatic cell found: not added

    pack_margin_min=0.03,         # pack energy >= (1 + this) x sized energy
    fuse_std_a=[50, 63, 80, 100, 125, 160, 200, 250, 315, 400],   # standard fuse ratings (was a hidden rule)
    fuse_factor=1.25,             # I_n >= fuse_factor x I_peak, next standard size UP (D-03)
    aux_bus_v=24.0,
    # Hotel load (24 V side), V3: built from parts; electrical.py breakdown must close on it.
    hotel_base_w=600.0,           # heating pads 300, ventilation 80, compute 120, comms 60, cameras/lights 40
    threat_warning_w=150.0,       # 2x radar 40 W, acoustic + processing 70 W (doc 13)
    gimbal_w_each=25.0,           # per fitted mast, Fischer26E-LE gimbal (ASSUMED); mast drive is transient (mast.py)
    hotel_reserve_w=50.0,         # explicit reserve
    aux_load_w=None,              # derived below: base + threat + gimbal x n_masts + reserve (battery-only cases)
    hotel_genset_on_w=None,       # derived below: aux_load_w + cooling_kit_w x cooling_kit_fitted (genset running)

    # Suspension / isolation
    road_wheels_per_side=5,
    litter_isolator_fn_hz=10.0,
    litter_sprung_mass_kg=115.0,  # casualty 95 + litter 20

    # Longitudinal mass distribution (V4b). x in m, + forward, origin at the capsule centre; lateral CG taken on
    # the vehicle centreline. One position per BOM line; the battery line is split by cell count over the bays.
    cg_x_m=dict(
        chassis=0.0, motors=None,             # motors: derived below, at the drive sprockets
        battery_under_floor=0.0, battery_rear_bay=None, bay_box=None,   # RE-BASELINE: derived = rear bay box centre (CAD X_RBAY);
                                                                         # V5 published -1.55 (the CAD box centre was -1.491)
        genset=1.961, genset_adapter_bars=1.961, fuel=1.461,   # V5 CAD alignment (were 1.98 / 1.98 / 1.70)
        winch=2.05, winch_cradle=2.05, mud_kit=0.0, cooling_kit=1.90,
        capsule_armour=0.0, stiffeners=0.0, fitout=0.0,
        cage=0.0, cage_gate=-1.68, bay_hood=None, front_net_cover=1.98, front_module_guard=1.96,   # bay_hood: derived (bay_hood())
        electronics=-1.60,                    # fibre spool, INS, compute, radio
        threat_warning=0.0, mast_kit=0.0, payload=0.0, margin=0.0),
    batt_cells_bays=None,             # cells per bay: under-floor left, under-floor right, rear bay (sum = batt_cells_series).
                                      # RE-BASELINE: derived in proportion to the bay volumes (V5: [34, 34, 40])
    drive_sprocket_offset_m=0.436,    # V5 CAD: sprocket / idler centres at x = -/+1.711 m with L = 2.55 m (offset 1.711 - 1.275; was
                                      # 0.486). Kept constant when the contact length changes (road-wheel to idler spacing), so the
                                      # sprocket x and the rear overhang follow (derived below)
    drive_sprocket_x_abs_m=None,      # derived: L/2 + drive_sprocket_offset_m (rear sprocket); the front idler is idler_dx_m further
    drive_sprockets_at=-1,            # -1 = rear drive (ASSUMED): both motors at x = -(L/2 + offset); +1 = front drive

    # Hatch-frame L stiffeners (V4b): tripping brackets, S355 triangular plate between the armour and the flange
    hatch_L_stiff_n=2,                # left-wall sill and head stiffeners (the 0.65 m verticals are not bracketed)
    tripping_brackets_per_stiff=4,
    tripping_bracket_t_mm=6.0,        # legs = web height x (flange width - web thickness), ASSUMED
    tripping_spacing_max_m=0.80,
)


def shs_area_mm2(a, t):
    """Square hollow section a x a x t, square-corner idealisation (EN 10219 rounded corners give ~2-4 % less)."""
    return a * a - (a - 2 * t) ** 2


def front_module_mass(P):
    """V5: front-module guard and deck mass (kg) from the member list: 6082-T6 deck plate + S355 SHS guard members."""
    deck = P["fm_deck_l_m"] * P["fm_deck_w_m"] * P["fm_deck_t_mm"] / 1000 * P["al_density"]
    members = {k: n * l * shs_area_mm2(a, t) * 1e-6 * P["steel_density"] for k, (n, l, a, t) in P["fm_guard"].items()}
    return dict(deck_kg=deck, guard_members_kg=members, guard_kg=sum(members.values()),
                guard_len_m=sum(n * l for n, l, _, _ in P["fm_guard"].values()), total=deck + sum(members.values()))


def track_band_len_m(P, L=None):
    """Track band length per side at the band mid-plane: wheel-centre polygon perimeter + 2 pi (r_wheel - t_band/2).
    Polygon: bottom run over the contact length, two ramps from the end road wheels to the raised sprocket/idler,
    top run between sprocket and idler (CAD track outline). L: contact length (default the current one)."""
    L = P["track_contact_len_m"] if L is None else L
    off, rise, dxi = P["drive_sprocket_offset_m"], P["sprocket_raise_m"], P.get("idler_dx_m", 0.0)
    poly = L + math.hypot(off, rise) + math.hypot(off + dxi, rise) + (L + 2 * off + dxi)   # CAD FINDINGS CLOSED: idler dx
    return poly + 2 * math.pi * (P["road_wheel_dia_m"] / 2 - P["track_band_t_m"] / 2)


def approach_angle_deg(P, x_deck_edge, z_point=None):
    """Approach angle (deg): line from a front body point (x_deck_edge, z_point; default the deck edge at the ground clearance)
    tangent to the idler envelope circle (x = idler_x_abs_m, z = r + sprocket_raise_m, radius r = road_wheel_dia_m / 2)."""
    r = P["road_wheel_dia_m"] / 2
    dx = x_deck_edge - P.get("idler_x_abs_m") if P.get("idler_x_abs_m") else x_deck_edge - P["drive_sprocket_x_abs_m"]
    dz = (P["ground_clearance_m"] if z_point is None else z_point) - (r + P["sprocket_raise_m"])
    return math.degrees(math.atan2(dz, dx) + math.asin(r / math.hypot(dx, dz)))


def departure_angles(P, rbg):
    """CAD FINDINGS CLOSED (owner decision 7): departure angle = the steepest ramp the vehicle can leave without touching it with
    anything but the track ground contact: the smallest angle of a line tangent to the rear road wheel's band envelope (wheel 5 at
    ride: x = -L/2, z = r, r = road-wheel envelope radius) on its lower-rear side that also touches the rear-most low parts of the
    vehicle: (a) the track rear run itself (common tangent of the wheel-5 and sprocket envelopes, equal radii: atan(raise / (x_sp -
    L/2))) and (b) every body point behind the wheel-5 centre (rear bay bottom rear corner, rear tow frame lowest rear corner and lug
    tip) by the tangent from the point to the wheel-5 envelope. Returns dict (all deg)."""
    r = P["road_wheel_dia_m"] / 2
    c5 = P["track_contact_len_m"] / 2
    run = math.degrees(math.atan2(P["sprocket_raise_m"], P["drive_sprocket_x_abs_m"] - c5))
    tf = rear_tow_frame(P, rbg)
    pts = [("rear bay bottom rear corner", -rbg["x_rear_m"], P["ground_clearance_m"])] + [(k, -x, z) for k, x, z in tf["low_rear_points"]]
    hd = bay_hood(P, rbg, tf)                                         # FINAL PASS: the gate-mounted bay hood (closed, driving)
    if hd:
        pts += [(k, -x, z) for k, x, z in hd["low_rear_points"]]
    body = []
    for lab, xq, zq in pts:
        dx, dz = xq - c5, zq - r
        d = math.hypot(dx, dz)
        if dx > 0 and d > r:
            body.append((math.degrees(math.atan2(dz, dx) + math.asin(r / d)), lab, xq, zq))
    b_min = min(body) if body else None
    gov = "track rear run (wheel 5 to the sprocket envelope)" if (b_min is None or run <= b_min[0]) else b_min[1]
    front_run = math.degrees(math.atan2(P["sprocket_raise_m"], P["idler_x_abs_m"] - c5))
    return dict(departure_deg=min(run, b_min[0]) if b_min else run, governing=gov, track_rear_run_deg=run,
                body_limited_deg=b_min[0] if b_min else None, body_point=(b_min[1], round(-b_min[2], 4), round(b_min[3], 4)) if b_min else None,
                body_points={lab: round(a, 2) for a, lab, _, _ in body}, track_front_run_deg=front_run)


def rear_tow_frame(P, rbg):
    """CAD FINDINGS CLOSED (owner decision 5): rear tow frame geometry and mass (sections from params, SIZED in structural.py).
    Ties: RHS b_y x h x t beside the rear bay (|Y| from the bay half-width outwards), from the hull rear end plate (welded) to the
    cross-beam rear face; z: top 2 mm under the pan top, h on the hull end plate (must clear the V line at the outer tie face).
    Cross beam: RHS b_x x h x t behind the bay rear face (gap 10 mm), between the tie inner faces. Cap plate t_c on each tie end
    (spans the lug base); lug: horizontal plate t_l, Type A outline (hole at the outer radius from the cap), width w_l, centred at
    |Y| = band inner edge - 35 mm - max(w_l / 2, shackle eye radius). x, y, z in m (CAD frame, left side)."""
    rho = P["steel_density"]
    by, hz, tt = [v / 1000 for v in P["tow_rear_tie_mm"]]
    bx, hb, tb = [v / 1000 for v in P["tow_rear_beam_mm"]]
    tc = P["tow_rear_cap_t_mm"] / 1000
    tl, Rl, wl, d0 = [v / 1000 for v in P["tow_rear_lug"]]
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    x_h = -(P["cap_len"] + 2 * t_wall) / 2
    y_bay = P["bay_rear_w_m"] / 2
    pan_hw = P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]
    z_top_pan = P["ground_clearance_m"] + P["floor_pan_m"]
    z_knee = z_top_pan - P["pan_side_drop_m"]
    zV = lambda y: P["ground_clearance_m"] + (z_knee - P["ground_clearance_m"]) * min(abs(y), pan_hw) / pan_hw
    z_t1 = z_top_pan - 0.002
    z_t0 = z_t1 - hz
    zc = (z_t0 + z_t1) / 2
    x_br = rbg["x_rear_m"] - P["tow_rear_beam_gap_m"] - bx           # beam rear face (ties end here)
    x_hb = x_h + P["pan_t_mm"] / 1000                                 # FINAL PASS: tie through the end-plate cut-out onto the backing face
    x_cap = x_br - tc
    y_band = P["track_inner_gap_m"] / 2
    y_l = y_band - P["tow_rear_band_clear_m"] - max(wl / 2, P["tow_rear_shackle_eye_r_m"])
    x_hole, x_tip = x_cap - Rl, x_cap - 2 * Rl
    A_tie = by * hz - (by - 2 * tt) * (hz - 2 * tt)
    A_beam = bx * hb - (bx - 2 * tb) * (hb - 2 * tb)
    L_tie = x_hb - x_br
    L_beam = 2 * y_bay
    y_cap = (min(y_bay, y_l - wl / 2), y_bay + by)
    seg = lambda R_, h_: h_ * math.sqrt(max(R_ * R_ - h_ * h_, 0.0)) + R_ * R_ * math.asin(min(1.0, h_ / R_))   # int_-h^h sqrt(R2-y2)
    A_lug = Rl * wl + seg(Rl, wl / 2) - math.pi * (d0 / 2) ** 2         # Type A outline from the cap face (as drawn)
    m = dict(ties=2 * A_tie * L_tie * rho, beam=A_beam * L_beam * rho, caps=2 * tc * (y_cap[1] - y_cap[0]) * hz * rho,
             lugs=2 * tl * A_lug * rho)
    return dict(x_hull_m=x_h, x_backing_face_m=x_hb, tie_y_m=[y_bay, y_bay + by], tie_z_m=[z_t0, z_t1], tie_x_m=[x_br, x_hb], tie_len_m=L_tie,
                z_v_at_tie_outer_m=zV(y_bay + by), tie_fits_end_plate=bool(z_t0 >= zV(y_bay + by) + 0.002 - 1e-9),
                beam_x_m=[x_br, x_br + bx], beam_y_m=[-y_bay, y_bay], beam_z_m=[zc - hb / 2, zc + hb / 2], cap_x_m=[x_cap, x_br],
                cap_y_m=list(y_cap), lug_y_m=y_l, lug_z_m=[zc - tl / 2, zc + tl / 2], lug_hole_x_m=x_hole, lug_tip_x_m=x_tip,
                lug_area_mm2=A_lug * 1e6, mass_parts_kg=m, mass_kg=sum(m.values()),
                low_rear_points=[("tow-frame beam bottom rear edge", x_br, zc - hb / 2), ("tow lug tip", x_tip, zc - tl / 2)],
                rear_extremity_m=-x_tip)


def tow_base_backing(P):
    """FINAL ENGINEERING PASS (owner decision 1): tie-base reinforcement of the hull rear end plate (sizes SIZED in plate_fe.py).
    Backing plate per tie in the pan corner pocket: y from tow_base_backing_y_in_m to the side-strip inner face (PAN_HW - t), z from
    the V-plate inner face (cad v_inner_z) to the chord underside, t_b thick (x from the end-plate inner face forward); top chord: flat
    b x t along the end plate's top edge between the side-strip inner faces, top flush with the pan top; tie cut-outs in the 6 mm end
    plate (tie section b x h) deducted. Geometry in m, CAD frame (left side for the backing)."""
    rho, t = P["steel_density"], P["pan_t_mm"] / 1000
    tb = P["tow_base_backing_t_mm"] / 1000
    bf, tf = [v / 1000 for v in P["tow_base_chord_mm"]]
    hw = P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]
    gc, z_top = P["ground_clearance_m"], P["ground_clearance_m"] + P["floor_pan_m"]
    z_knee = z_top - P["pan_side_drop_m"]
    ln = math.hypot(hw, z_knee - gc)
    zvi = lambda y: gc + abs(y) * (z_knee - gc) / hw + t * ln / hw            # V-plate inner face (cad v_inner_z)
    y0, y1 = P["tow_base_backing_y_in_m"], hw - t
    z_ct = z_top - tf
    A_b = (y1 - y0) * z_ct - (gc * (y1 - y0) + (z_knee - gc) / hw * (y1 * y1 - y0 * y0) / 2 + t * ln / hw * (y1 - y0))
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    x_in = -(P["cap_len"] + 2 * t_wall) / 2 + t                               # end-plate inner face (rear)
    by, hz = P["tow_rear_tie_mm"][0] / 1000, P["tow_rear_tie_mm"][1] / 1000
    m = dict(backings=2 * A_b * tb * rho, chord=2 * y1 * bf * tf * rho, tie_cutouts=-2 * by * hz * t * rho)
    return dict(backing_t_m=tb, backing_y_m=[y0, y1], backing_z_m=[zvi(y0), zvi(y1), z_ct], backing_x_m=[x_in, x_in + tb],
                backing_area_m2=A_b, backing_outline_yz_m=[[y0, zvi(y0)], [y1, zvi(y1)], [y1, z_ct], [y0, z_ct]],
                chord_x_m=[x_in, x_in + bf], chord_y_m=[-y1, y1], chord_z_m=[z_ct, z_top], chord_mm=[bf * 1000, tf * 1000],
                end_plate_inner_x_m=x_in, mass_parts_kg=m, mass_kg=sum(m.values()))


def underfloor_bay_y_out(P):
    """Under-floor bay outboard edge |Y| (m), the cad/build_cad.py underfloor_bay_geom relation (bay as deep as the pan allows
    outboard of the V, centre floored to 1 mm)."""
    hw = (P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]) * 1000
    zb, zt = P["ground_clearance_m"] * 1000, (P["ground_clearance_m"] + P["floor_pan_m"]) * 1000
    zk = zt - P["pan_side_drop_m"] * 1000
    t = P["pan_t_mm"]
    bw, bh = P["bay_under_w_m"] * 1000, P["bay_under_h_m"] * 1000
    nz = hw / math.hypot(hw, zk - zb)
    y_out_max = (zt - bh - zb - t / nz) / ((zk - zb) / hw)
    y_c = math.floor(min(y_out_max - bw / 2, hw - t - bw / 2))
    return (y_c + bw / 2) / 1000


def hull_hard_points(P):
    """HULL HARD POINTS (owner decision on D-49): geometry (m, CAD frame, left side; the right side mirrors) and mass of the two knee
    boxes, their bulkheads, bolting blocks, rear closure blocks and end liners (see the params comment). Box: inner web (bay-side face
    at y_w, t_w thick) from the V-plate inner face to the top-plate underside; top plate from the web's bay-side face to the side-strip
    inner face, top face at hp_top_z_m; x from the tow-base backing face to the front end-plate inner face. Rear closure block: the
    pocket between the rear end plate and the backing face (backing thickness along x), |Y| from the web's bay-side face to the
    backing's inner edge, V plate to the top plate's top face (flush). END LINERS (hp_liner_t_mm, lengths hp_liner_len_m = [front,
    rear] from the end supports to the outer face of the end station's inner bulkhead): bottom liner on the V-plate inner face from the
    web's box-side face to the side strip, side liner on the side strip from the bottom liner to the top plate. Bulkheads (t_bh, YZ
    plane) fill the box cell (web box-side face to the side strip or side liner, V plate or bottom liner to the top-plate underside): 2
    per station less the front station's fore one (front end plate) and the rear station's aft one (backing + closure block); the end
    stations' bulkheads and blocks stand in the liner zones; the counts are synced parameters (plate_fe.py hp_cells). Blocks (t_blk normal to the V plate, hp_block_len_m along x, across
    the cell) on the V plate or bottom liner. Mass at the nominal block length (the end stations' blocks run on to the end supports in
    CAD; cad/build_cad.py reconciles)."""
    rho, t = P["steel_density"], P["pan_t_mm"] / 1000
    hw = P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]
    gc, z_top = P["ground_clearance_m"], P["ground_clearance_m"] + P["floor_pan_m"]
    z_knee = z_top - P["pan_side_drop_m"]
    ln = math.hypot(hw, z_knee - gc)
    slope = (z_knee - gc) / hw
    zvi = lambda y: gc + abs(y) * slope + t * ln / hw                       # V-plate inner face (cad v_inner_z)
    tt, tw, tbh, tbk = P["hp_top_t_mm"] / 1000, P["hp_web_t_mm"] / 1000, P["hp_bulkhead_t_mm"] / 1000, P["hp_block_t_mm"] / 1000
    tl = P["hp_liner_t_mm"] / 1000
    Lf, Lr = P["hp_liner_len_m"] if tl > 0 else (0.0, 0.0)
    y_bay = underfloor_bay_y_out(P)
    y_w = round(y_bay + P["hp_web_clear_m"], 6)
    y_s = hw - t                                                            # side-strip inner face
    z_tp = P["hp_top_z_m"]
    z_tu = z_tp - tt                                                        # top-plate underside
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    x_f = (P["cap_len"] + 2 * t_wall) / 2 - t                               # front end-plate inner face
    x_r = -x_f + P["tow_base_backing_t_mm"] / 1000                          # rear: tow-base backing face (+ closure block)
    L = x_f - x_r
    y0c = y_w + tw

    def cell(tl_):
        """cell section: (outer face y, bottom offset): area, block width along the slope"""
        y1 = y_s - tl_
        A = (y1 - y0c) * z_tu - (gc * (y1 - y0c) + slope * (y1 ** 2 - y0c ** 2) / 2 + (t + tl_) * ln / hw * (y1 - y0c))
        return y1, A, (y1 - y0c) * ln / hw
    y_c1b, A_cell_b, w_blk_b = cell(0.0)
    y_c1l, A_cell_l, w_blk_l = cell(tl)
    A_top = (y_s - y_w) * tt
    A_web = tw * (z_tu - (zvi(y_w) + zvi(y_w + tw)) / 2)
    A_lb = (y_s - y0c) * ln / hw * tl                                       # bottom liner section
    A_ls = tl * (z_tu - (zvi(y_s) + tl * ln / hw))                          # side liner section (on the bottom liner, to the top plate)
    n_st = P["hp_stations_per_side"]
    # counts per side from the station geometry (plate_fe.py hp_cells, synced): an end station whose outer bulkhead would stand < 50 mm
    # from the end support uses the support instead; the end stations' cells stand in the liner zones
    n_bh = 2 * P["hp_bulkheads_per_side"]
    n_bh_l = 2 * P["hp_bulkheads_lined_per_side"] if tl > 0 else 0
    n_blk_l = 2 * P["hp_blocks_lined_per_side"] if tl > 0 else 0
    y_bk = P["tow_base_backing_y_in_m"]
    A_cl = (y_bk - y_w) * z_tp - (gc * (y_bk - y_w) + slope * (y_bk ** 2 - y_w ** 2) / 2 + t * ln / hw * (y_bk - y_w))   # up to the top face
    t_cl = P["tow_base_backing_t_mm"] / 1000
    Lb = P["hp_block_len_m"]
    m = dict(top_plates=2 * A_top * L * rho, inner_webs=2 * A_web * L * rho,
             bulkheads=((n_bh - n_bh_l) * A_cell_b + n_bh_l * A_cell_l) * tbh * rho,
             blocks=((2 * n_st - n_blk_l) * w_blk_b + n_blk_l * w_blk_l) * tbk * Lb * rho,
             rear_closures=2 * A_cl * t_cl * rho, liners=2 * (A_lb + A_ls) * (Lf + Lr) * rho)
    zc_blk = (zvi(y0c) + zvi(y_s)) / 2 + tbk * ln / hw / 2
    zc_web = (z_tu + (zvi(y_w) + zvi(y_w + tw)) / 2) / 2
    zc_bh = (z_tu + (zvi(y0c) + zvi(y_s)) / 2) / 2
    zc_ln = ((A_lb * ((zvi(y0c) + zvi(y_s)) / 2 + tl * ln / hw / 2) + A_ls * (z_tu + zvi(y_s) + tl * ln / hw) / 2) / (A_lb + A_ls)) if tl > 0 else 0.0
    zcg = (m["top_plates"] * (z_tp - tt / 2) + m["inner_webs"] * zc_web + (m["bulkheads"] + m["rear_closures"]) * zc_bh + m["blocks"] * zc_blk
           + m["liners"] * zc_ln) / sum(m.values())
    return dict(fitted=bool(P["hp_fitted"]), web_y_m=[y_w, y_w + tw], top_y_m=[y_w, y_s], top_z_m=[z_tu, z_tp], cell_y_m=[y0c, y_c1b],
                cell_y_lined_m=[y0c, y_c1l], x_m=[x_r, x_f], length_m=L, side_strip_inner_y_m=y_s, bay_outboard_y_m=y_bay,
                liner=dict(t_m=tl, x_front_m=[x_f - Lf, x_f], x_rear_m=[x_r, x_r + Lr], len_m=[Lf, Lr], bottom_y_m=[y0c, y_s],
                           side_y_m=[y_c1l, y_s], side_z_m=[zvi(y_s) + tl * ln / hw, z_tu], area_bottom_m2=A_lb, area_side_m2=A_ls),
                t_mm=dict(top=tt * 1000, web=tw * 1000, bulkhead=tbh * 1000, block=tbk * 1000, liner=tl * 1000),
                block_len_m=Lb, block_width_slope_m=w_blk_b, block_width_slope_lined_m=w_blk_l,
                rear_closure=dict(y_m=[y_w, y_bk], x_m=[x_r - t_cl, x_r], z_m=[zvi(y_w), zvi(y_bk), z_tp], t_m=t_cl, area_m2=A_cl),
                areas_m2=dict(top=A_top, web=A_web, bulkhead=A_cell_b, bulkhead_lined=A_cell_l, block_section=w_blk_b * tbk,
                              block_section_lined=w_blk_l * tbk, rear_closure=A_cl, liner_bottom=A_lb, liner_side=A_ls),
                n_bulkheads=n_bh, n_bulkheads_lined=n_bh_l, n_blocks=2 * n_st, n_blocks_lined=n_blk_l,
                web_z_m=[zvi(y_w), zvi(y_w + tw), z_tu], cg_z_m=zcg, mass_parts_kg=m, mass_kg=sum(m.values()))


def bay_hood(P, rbg, tf=None):
    """FINAL ENGINEERING PASS (owner decision 3): rear bay standoff hood carried on the loading gate (see the params comment).
    Outer faces: rear panel at the bay rear face - end standoff, top panel at the bay lid + roof standoff, sides at |Y| = band inner
    edge - 35 mm, front at the cage rear plane (gate outer face). Rear panel: full width from the rope line + 35 mm up; below it a
    central tongue to the bay bottom (ground-clearance plane), its half-width 35 mm inside the ASSUMED rope at the most inward pull
    (-10 deg, rope axis through the lug pin, measured at the panel outer plane). Mass: panel areas x (cage areal + net areal) + the
    gate cross rail (SHS 40 x 40 x 3 6082-T6 between the gate stiles at the hood top level). Returns dict (m, kg)."""
    if not P.get("bay_hood_fitted"):
        return None
    tf = tf or rear_tow_frame(P, rbg)
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    x_g = -((P["cap_len"] + 2 * t_wall) / 2 + P["cage_standoff_end_m"])       # cage rear plane (gate outer face)
    x_r = rbg["x_rear_m"] - P["cage_standoff_end_m"]                         # hood rear panel outer face
    z_lid = P["ground_clearance_m"] + P["bay_rear_h_m"]
    z_t = z_lid + P["cage_standoff_roof_m"]                                   # hood top panel outer face
    hw = P["track_inner_gap_m"] / 2 - P["bay_hood_band_clear_m"]
    z_s = z_lid + P["bay_hood_side_gap_m"]                                    # side-panel bottom
    z_b = P["ground_clearance_m"]                                             # tongue bottom (bay bottom plane)
    r_rope = P["bay_hood_rope_d_m"] / 2
    a_r = math.radians(P["bay_hood_rope_angle_deg"])
    zc = (tf["lug_z_m"][0] + tf["lug_z_m"][1]) / 2
    y_ax = tf["lug_y_m"] - (tf["lug_hole_x_m"] - x_r) * math.tan(a_r)          # rope axis at the panel outer plane (most inward pull)
    y_rope_in = y_ax - r_rope / math.cos(a_r)                                 # rope inner edge at that plane (lateral)
    y_tg = y_ax - (r_rope + P["bay_hood_rope_clear_m"]) / math.cos(a_r)       # tongue half-width: tongue edge 35 mm PERPENDICULAR to the
                                                                              # rope surface (the rope runs on aft of the panel)
    y_tg = math.floor(y_tg * 1e4 + 1e-9) / 1e4                                # HULL HARD POINTS pass: rounded DOWN to the published 0.1 mm,
                                                                              # so the CAD (built from the rounded value) keeps >= 35 mm
    z_n = zc + r_rope + P["bay_hood_rope_clear_m"]                            # rear panel full width from here up
    L_x = x_g - x_r
    tube = P["cage_frame_tube_m"]
    panels = dict(top=(L_x * 2 * hw, (x_g + x_r) / 2, z_t - tube / 2),
                  rear_upper=(2 * hw * (z_t - z_n), x_r + tube / 2, (z_t + z_n) / 2),
                  rear_tongue=(2 * y_tg * (z_n - z_b), x_r + tube / 2, (z_n + z_b) / 2),
                  sides=(2 * L_x * (z_t - z_s), (x_g + x_r) / 2, (z_t + z_s) / 2))
    areal = P["cage_areal_kg_m2"] + P["net_areal_kg_m2"]
    W_c = P["cap_wid"] + 2 * t_wall + 2 * P["cage_standoff_side_m"]          # cage width (gate span incl. its stiles)
    rail_len = W_c - 2 * tube
    rail_kg = rail_len * shs_area_mm2(tube * 1000, 3.0) * 1e-6 * P["al_density"]
    m_p = {k: a * areal for k, (a, _, _) in panels.items()}
    m = sum(m_p.values()) + rail_kg
    x_c = (sum(m_p[k] * panels[k][1] for k in panels) + rail_kg * (x_g + tube / 2)) / m
    z_c = (sum(m_p[k] * panels[k][2] for k in panels) + rail_kg * (z_t - tube / 2)) / m
    rbg_hw = P["bay_rear_w_m"] / 2
    return dict(x_m=[x_r, x_g], y_half_m=hw, z_top_m=z_t, z_side_bottom_m=z_s, z_tongue_bottom_m=z_b, z_rope_line_m=zc,
                z_full_width_from_m=z_n, tongue_half_width_m=y_tg, rope_inner_edge_y_at_panel_m=y_rope_in,
                standoff_rear_m=rbg["x_rear_m"] - x_r, standoff_top_m=z_t - z_lid, band_clearance_m=P["track_inner_gap_m"] / 2 - hw,
                rope_clearance_m=dict(tongue=(y_ax - y_tg) * math.cos(a_r) - r_rope, rear_panel_above=z_n - (zc + r_rope), sides=z_s - (zc + r_rope)),
                panels_m2={k: v[0] for k, v in panels.items()}, area_m2=sum(v[0] for v in panels.values()),
                areal_kg_m2=areal, panel_mass_kg=m_p, gate_rail_m=rail_len, gate_rail_kg=rail_kg, mass_kg=m, cg_xz_m=[x_c, z_c],
                bay_rear_unprotected_notches_m=dict(y=[y_tg, rbg_hw], z=[z_b, z_n], each_m2=max(0.0, rbg_hw - y_tg) * (z_n - z_b),
                                                    note="bay rear face strip beside the tongue, behind the tow lugs: rope passage, "
                                                         "no slats (gap > the 85 mm PG-7 caliber)"),
                low_rear_points=[("bay hood rear tongue bottom", x_r, z_b)], rear_extremity_m=-x_r)


def mud_kit_guards(P):
    """Mud-kit track guards over the top run, widened / lengthened with the band from the V4 final 2.45 x 0.40 m reference:
    2 x (top run x width - reference top run x reference width) x t x rho (existing rule). RE-BASELINE: the former V5
    running-gear deltas on the chassis line are replaced by the parametric chassis lines (chassis_lines)."""
    L, Lr = P["track_contact_len_m"], P["track_contact_len_v4_m"]
    w, wr = P["track_width_m"], P["track_width_v4_m"]
    top_run, top_run_ref = L + 2 * P["drive_sprocket_offset_m"] + P.get("idler_dx_m", 0.0), Lr + 2 * P["drive_sprocket_offset_m"]
    guards = 2 * (top_run * w - top_run_ref * wr) * P["track_guard_t_m"] * P["steel_density"]
    return dict(track_guard_top_run_m=top_run, track_guard_top_run_ref_m=top_run_ref, mud_kit_track_guards_kg=guards,
                band_len_per_side_m=track_band_len_m(P))


def road_wheel(P):
    """RE-BASELINE road wheel (also the idler wheel): cast aluminium hub + press-on solid rubber tyre on a steel base band.
    Mass CALCULATED from the geometry; capacity from the catalogue press-on tyre scaled linearly with width (ASSUMED; the
    catalogue rows 16x5 / 16x6 / 16x7 rise faster than linearly with width, so linear scaling is on the low side)."""
    D = (P["road_wheel_dia_m"] - 2 * P["track_band_t_m"]) * 1000          # bare wheel under the band, mm
    b = P["wheel_w_mm"]
    h_t, t_s = P["tyre_section_h_mm"], P["tyre_base_band_t_mm"]
    D_base = D - 2 * h_t                                                 # tyre base = hub rim OD
    rho_s, rho_r, rho_a = P["steel_density"], P["tyre_rubber_density"], P["hub_al_density"]
    ring = lambda do, di, w: math.pi / 4 * (do * do - di * di) * w * 1e-9
    rubber = ring(D, D_base + 2 * t_s, b) * rho_r
    band = ring(D_base + 2 * t_s, D_base, b) * rho_s
    d_rim_in = D_base - 2 * P["hub_rim_t_mm"]
    D_boss = P["brg_D_mm"] + 2 * P["hub_boss_wall_mm"]
    rim = ring(D_base, d_rim_in, b) * rho_a
    web = ring(d_rim_in, D_boss, P["hub_web_t_mm"]) * rho_a
    boss = ring(D_boss, P["brg_D_mm"], b) * rho_a
    cap = P["tyre_cap_ref_kg"] * b / P["tyre_cap_ref_w_mm"]
    return dict(D_bare_mm=D, width_mm=b, tyre_base_d_mm=D_base, tyre_rubber_kg=rubber, tyre_steel_band_kg=band,
                hub_rim_kg=rim, hub_web_kg=web, hub_boss_kg=boss, hub_kg=rim + web + boss, tyre_kg=rubber + band,
                mass_kg=rubber + band + rim + web + boss, capacity_kg=cap, capacity_kmh=P["tyre_cap_ref_kmh"],
                basis="CALCULATED: rubber annulus D %.0f / %.0f x %.0f mm at %.0f kg/m3 + steel base band %.0f mm + A356 hub (rim %.0f mm, "
                      "web %.0f mm, boss OD %.0f mm over the bearing OD %.0f mm); capacity CATALOG Camso 14x5x10 press-on %.0f kg at %.0f "
                      "km/h x b / %.0f mm (%s)" % (D, D_base + 2 * t_s, b, rho_r, t_s, P["hub_rim_t_mm"], P["hub_web_t_mm"], D_boss,
                                                    P["brg_D_mm"], P["tyre_cap_ref_kg"], P["tyre_cap_ref_kmh"], P["tyre_cap_ref_w_mm"],
                                                    P["tyre_cap_url"]))


def _hull2d(pts):
    pts = sorted(set(pts))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    h = lo[:-1] + up[:-1]
    return abs(sum(h[i][0] * h[(i + 1) % len(h)][1] - h[(i + 1) % len(h)][0] * h[i][1] for i in range(len(h)))) / 2


def _area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2


def _clip_convex(subj, clip):
    """Sutherland-Hodgman clip of polygon subj by the convex polygon clip (same algorithm as suspension_rules.py clip_convex)."""
    sgn = 1 if sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip))) > 0 else -1
    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        ins = lambda p: sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= 0
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            if ins(p):
                out.append(p)
            if ins(p) != ins(q):
                dx1, dz1, dx2, dz2 = q[0] - p[0], q[1] - p[1], b[0] - a[0], b[1] - a[1]
                t_ = ((a[0] - p[0]) * dz2 - (a[1] - p[1]) * dx2) / (dx1 * dz2 - dz1 * dx2)
                out.append((p[0] + t_ * dx1, p[1] + t_ * dz1))
    return out


def beam_geometry(P):
    """Frame beam per side: main RHS between the front / rear wheel positions at the bump stop (+-xf); extension side plates from
    there to the idler (front, x = idler_x_abs_m) / sprocket (rear) axle boss. CAD FINDINGS CLOSED (owner decision 6): the plate
    area is the DRAWN outline (suspension_rules.py ext_outline: straight underside with a level step under a pivot that lies in
    the extension, boss half-arc, edge to beam-top height one boss radius short of the axle, beam top) minus the boss disc (was
    the convex hull incl. the disc, +81 %); the 2 boss end discs per boss ring are added (were CAD-only)."""
    r_env = P["road_wheel_dia_m"] / 2
    La, zp, zs = P["susp_arm_L_m"], P["susp_pivot_z_m"], P["susp_z_stop_m"]
    cr = math.sqrt(1 - ((zp - r_env) / La) ** 2)
    cs = math.sqrt(1 - ((zp - zs) / La) ** 2)
    L2 = P["track_contact_len_m"] / 2
    xf = L2 + La * (cr - cs)
    zi = r_env + P["sprocket_raise_m"]
    R = P["ext_boss_R_m"]
    zb = P["susp_beam_bot_z_m"]
    zt = zb + P["susp_beam_h_mm"] / 1000
    pitch = P["track_contact_len_m"] / (P["road_wheels_per_side"] - 1)
    x_piv = [L2 - i * pitch + La * cr for i in range(P["road_wheels_per_side"])]
    out = dict(beam_len_m=2 * xf, x_main_end_m=xf, x_idler_m=P["idler_x_abs_m"], x_sprocket_m=P["drive_sprocket_x_abs_m"],
               beam_bot_z_m=zb, beam_top_z_m=zt, pivot_x_m=x_piv)
    outl, area = {}, {}
    for sx, tag, xa in ((1, "front", P["idler_x_abs_m"]), (-1, "rear", -P["drive_sprocket_x_abs_m"])):
        x_end = sx * xf
        zk = zp - P["susp_pivot_edge_m"]
        pts = [(x_end, zb)]
        z_line = lambda x: zb + (zi - R - zb) * (x - x_end) / (xa - x_end)
        for xp in sorted((x for x in x_piv if (x - x_end) * sx > 0), key=lambda x: sx * x):
            if z_line(xp) > zk - 1e-9:
                pts += [(xp - sx * P["ext_step_dx_m"], zk), (xp + sx * P["ext_step_dx_m"], zk)]
        n = int(P["ext_arc_n"])
        pts += [(xa + sx * R * math.cos(a), zi + R * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]]
        pts += [(xa - sx * R, zt), (x_end, zt)]
        disc = [(xa + R * math.cos(2 * math.pi * i / 96), zi + R * math.sin(2 * math.pi * i / 96)) for i in range(96)]
        inter = _clip_convex(pts, disc)
        outl[tag] = [[round(x, 6), round(z, 6)] for x, z in pts]
        area[tag] = _area(pts) - (_area(inter) if len(inter) >= 3 else 0.0)
    out.update(ext_area_front_m2=area["front"], ext_area_rear_m2=area["rear"], ext_outline_front_m=outl["front"], ext_outline_rear_m=outl["rear"])
    return out


def pan_plates(P):
    """V floor pan ('hull tub') plates from the cad/build_cad.py relations (kg)."""
    rho, t = P["steel_density"], P["pan_t_mm"]
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    PAN_L = (P["cap_len"] + 2 * t_wall) * 1000
    inner_len = PAN_L - 2 * t
    PAN_HW = ((P["track_centres_m"] - P["track_width_m"]) / 2 - P["pan_band_gap_m"]) * 1000   # CAD FINDINGS CLOSED: - 10 mm
    Z_BOT = P["ground_clearance_m"] * 1000
    Z_TOP = Z_BOT + P["floor_pan_m"] * 1000
    Z_KNEE = Z_TOP - P["pan_side_drop_m"] * 1000
    slope = (Z_KNEE - Z_BOT) / PAN_HW
    yk = PAN_HW - t
    lv = math.hypot(yk, yk * slope)
    v_pl = 2 * inner_len * lv * t * 1e-9 * rho
    side = 2 * inner_len * P["pan_side_drop_m"] * 1000 * t * 1e-9 * rho
    prof = [(-PAN_HW, Z_TOP), (-PAN_HW, Z_KNEE), (0.0, Z_BOT), (PAN_HW, Z_KNEE), (PAN_HW, Z_TOP)]
    a = sum(prof[i][0] * prof[(i + 1) % 5][1] - prof[(i + 1) % 5][0] * prof[i][1] for i in range(5))
    ends = 2 * abs(a) / 2 * t * 1e-9 * rho
    return dict(v_plates_kg=v_pl, side_strips_kg=side, end_plates_kg=ends, total=v_pl + side + ends, pan_len_mm=PAN_L,
                inner_len_mm=inner_len, slope_len_mm=lv, end_area_mm2=abs(a) / 2, pan_half_width_mm=PAN_HW)


def chassis_lines(P):
    """RE-BASELINE parametric chassis: list of (key, kg, basis text, status). Status: CALCULATED / CATALOG / ASSUMED / SIZED / CAD."""
    rho = P["steel_density"]
    n_rw = 2 * P["road_wheels_per_side"]
    out = []
    bl = track_band_len_m(P)
    out.append(("track_bands", 2 * bl * P["track_width_m"] * P["track_band_areal_kg_m2"],
                "2 x band length %.3f m (mid-plane, wheel-centre polygon + wrap) x width %.3f m x %.0f kg/m2"
                % (bl, P["track_width_m"], P["track_band_areal_kg_m2"]), "ASSUMED areal mass (supplier value OPEN); length CALCULATED"))
    pp = pan_plates(P)
    out.append(("hull_tub_plates", pp["total"],
                "V floor pan %g mm S355 (cad/build_cad.py relations): 2 V plates %.0f x %.1f mm %.2f kg, 2 side strips %.0f x %.0f mm "
                "%.2f kg, 2 pentagon end plates %.0f mm2 %.2f kg (half-width %.0f mm = inner gap / 2)"
                % (P["pan_t_mm"], pp["inner_len_mm"], pp["slope_len_mm"], pp["v_plates_kg"], pp["inner_len_mm"], P["pan_side_drop_m"] * 1000,
                   pp["side_strips_kg"], pp["end_area_mm2"], pp["end_plates_kg"], pp["pan_half_width_mm"]), "CALCULATED (CAD relations)"))
    bg = beam_geometry(P)
    b_, h_, t_ = P["beam_b_mm"], P["susp_beam_h_mm"], P["beam_t_mm"]
    a_b = b_ * h_ - (b_ - 2 * t_) * (h_ - 2 * t_)
    beam_main = 2 * bg["beam_len_m"] * a_b * 1e-6 * rho
    ext = 2 * 2 * (bg["ext_area_front_m2"] + bg["ext_area_rear_m2"]) * P["ext_plate_t_mm"] / 1000 * rho
    R, tw = P["ext_boss_R_m"] * 1000, P["ext_boss_wall_mm"]
    bosses = 2 * 2 * math.pi / 4 * ((2 * R) ** 2 - (2 * R - 2 * tw) ** 2) * b_ * 1e-9 * rho
    Ri = R - tw
    discs = 2 * 2 * (math.pi * Ri ** 2 + math.pi * (Ri ** 2 - (P["stub_axle_od_mm"] / 2) ** 2)) * P["ext_plate_t_mm"] * 1e-9 * rho
    out.append(("frame_beams", beam_main + ext + bosses + discs,
                "RHS %gx%gx%g S355, 2 x %.3f m main beam %.2f kg (%.0f mm2; +-%.3f m = front/rear wheel x at the bump stop); extensions to "
                "the idler/sprocket bosses 2 x 2 side plates per end, %g mm, drawn outline minus the boss disc (front %.4f, rear %.4f m2) "
                "%.2f kg (t ASSUMED); 4 boss rings OD %.0f x %g wall x %g mm %.2f kg (ASSUMED); 8 boss end discs (D %.0f, outer with a %.0f "
                "bore) %.2f kg" % (b_, h_, t_, bg["beam_len_m"], beam_main, a_b, bg["x_main_end_m"], P["ext_plate_t_mm"], bg["ext_area_front_m2"],
                                   bg["ext_area_rear_m2"], ext, 2 * R, tw, b_, bosses, 2 * Ri, P["stub_axle_od_mm"], discs),
                "CALCULATED geometry / ASSUMED plates"))
    rw = road_wheel(P)
    out.append(("road_wheels", n_rw * rw["mass_kg"],
                "%d x %.3f kg: A356 hub %.3f kg + press-on tyre %.3f kg (rubber %.3f, steel band %.3f), D %.0f x %.0f mm; %s"
                % (n_rw, rw["mass_kg"], rw["hub_kg"], rw["tyre_kg"], rw["tyre_rubber_kg"], rw["tyre_steel_band_kg"], rw["D_bare_mm"],
                   rw["width_mm"], rw["basis"]), "CALCULATED mass / CATALOG capacity"))
    sp_disc = 2 * math.pi * (rw["D_bare_mm"] / 2) ** 2 * P["sprocket_disc_t_mm"] * 1e-9 * rho
    sp_each = sp_disc + P["sprocket_rim_kg"] + P["sprocket_hub_kg"]
    out.append(("sprockets", 2 * sp_each, "2 x %.2f kg: 2 S355 discs D %.0f x %g mm (%.2f kg) + drive bars %.1f + hub flange %.1f kg"
                % (sp_each, rw["D_bare_mm"], P["sprocket_disc_t_mm"], sp_disc, P["sprocket_rim_kg"], P["sprocket_hub_kg"]),
                "ASSUMED (no sprocket design)"))
    out.append(("idlers", 2 * rw["mass_kg"], "2 x %.3f kg: same wheel as the road wheels" % rw["mass_kg"], "ASSUMED (same wheel)"))
    sp_len = P["susp_wheel_y0_mm"] + P["wheel_w_mm"] - P["susp_arm_y_mm"] + P["spindle_extra_mm"]
    spindle = math.pi / 4 * P["spindle_d_mm"] ** 2 * sp_len * 1e-9 * rho
    hub_set = 2 * P["brg_kg"] + P["hub_sundries_kg"] + P["spindle_collar_kg"]
    stub = math.pi / 4 * P["stub_axle_od_mm"] ** 2 * P["stub_axle_len_mm"] * 1e-9 * rho
    out.append(("hubs_bearings", n_rw * (spindle + hub_set) + 2 * (stub + hub_set),
                "%d road wheels x (spindle %g mm 42CrMo4 x %.0f mm %.3f kg + 2 x %s %.3f kg + sundries %.2f + collar %.2f kg) + 2 idlers x "
                "(stub axle OD %g x %g mm %.2f kg + same bearing set); sprockets on the hub motors (motor line)"
                % (n_rw, P["spindle_d_mm"], sp_len, spindle, P["brg_name"], P["brg_kg"], P["hub_sundries_kg"], P["spindle_collar_kg"],
                   P["stub_axle_od_mm"], P["stub_axle_len_mm"], stub), "CALCULATED spindle / CATALOG bearings / ASSUMED sundries, stub axle"))
    out.append(("tensioners", 2 * P["tensioner_kg"], "2 x %.1f kg idler tensioner (grease cylinder, recoil spring, slide)" % P["tensioner_kg"],
                "ASSUMED"))
    out.append(("suspension_stations", n_rw * P["susp_station_kg"],
                "%d x %.3f kg coil-over station (arm, saddle, lug, spring, damper, spherical bearings, pins, upper bracket, pivot)"
                % (n_rw, P["susp_station_kg"]), "SIZED (structural.py suspension)"))
    out.append(("bump_stops", n_rw * P["susp_bump_stop_kg"], "%d x %.3f kg internal MCU jounce bumper + cup washer" % (n_rw, P["susp_bump_stop_kg"]),
                "SIZED / ASSUMED material data"))
    out.append(("module_mount_brackets", P["module_mount_brackets"] * P["module_mount_bracket_kg"],
                "%d x %.3f kg bolted track-module-to-hull mounts (riser on the frame beam, cross box under the hull V plate, seat plate, "
                "4 x M16 10.9; structural.py module_mounts)" % (P["module_mount_brackets"], P["module_mount_bracket_kg"]),
                "SIZED (structural.py module_mounts)"))
    out.append(("front_module_rails", P["fm_rails_kg"], "2 x module rail (structural.py front_module.rails)", "SIZED (structural.py)"))
    tf = rear_tow_frame(P, rear_bay_geometry(P))
    tow = tf["mass_kg"] + P["tow_front_lugs_kg"] + P["tow_front_caps_kg"]
    out.append(("tow_eyes", tow, "rear tow frame %.2f kg (2 RHS %gx%gx%g ties %.2f, RHS %gx%gx%g cross beam %.2f, 2 caps %.2f, 2 lugs %g mm "
                "%.2f) + front 2 lugs %.3f + 2 end caps %.3f kg"
                % (tf["mass_kg"], *P["tow_rear_tie_mm"], tf["mass_parts_kg"]["ties"], *P["tow_rear_beam_mm"], tf["mass_parts_kg"]["beam"],
                   tf["mass_parts_kg"]["caps"], P["tow_rear_lug"][0], tf["mass_parts_kg"]["lugs"], P["tow_front_lugs_kg"], P["tow_front_caps_kg"]),
                "SIZED (structural.py rear_tow_frame, front lugs) / drawn geometry"))
    tbb = tow_base_backing(P)
    out.append(("tow_base_backing", tbb["mass_kg"],
                "FINAL PASS: tie-base reinforcement of the hull rear end plate: 2 backing plates %g mm (%.4f m2 each, |Y| %.3f..%.3f m, EN 10164 "
                "Z35) %.2f kg + top chord flat %gx%g x %.3f m %.2f kg - 2 tie cut-outs in the 6 mm end plate %.2f kg"
                % (P["tow_base_backing_t_mm"], tbb["backing_area_m2"], tbb["backing_y_m"][0], tbb["backing_y_m"][1], tbb["mass_parts_kg"]["backings"],
                   P["tow_base_chord_mm"][0], P["tow_base_chord_mm"][1], 2 * tbb["backing_y_m"][1], tbb["mass_parts_kg"]["chord"],
                   tbb["mass_parts_kg"]["tie_cutouts"]),
                "SIZED (plate_fe.py tow_base)"))
    if P["hp_fitted"]:
        hp = hull_hard_points(P)
        mp = hp["mass_parts_kg"]
        out.append(("hull_hard_points", hp["mass_kg"],
                    "HULL HARD POINTS (D-49): 2 knee boxes S355 x %.3f m: top plates %g mm (|Y| %.3f..%.3f, top Z %.3f) %.2f kg, inner webs %g mm "
                    "(|Y| %.3f..%.3f) %.2f kg; %d bulkheads %g mm (cell %.5f m2) %.2f kg; %d tapped bolting blocks %g x %.3f x %.3f m %.2f kg; "
                    "2 rear closure blocks %g mm (%.5f m2) %.2f kg; end liners %g mm on the V plate and the side strip (front %.3f / rear %.3f m) %.2f kg"
                    % (hp["length_m"], P["hp_top_t_mm"], hp["top_y_m"][0], hp["top_y_m"][1], P["hp_top_z_m"], mp["top_plates"], P["hp_web_t_mm"],
                       hp["web_y_m"][0], hp["web_y_m"][1], mp["inner_webs"], hp["n_bulkheads"], P["hp_bulkhead_t_mm"], hp["areas_m2"]["bulkhead"],
                       mp["bulkheads"], hp["n_blocks"], P["hp_block_t_mm"], hp["block_width_slope_m"], P["hp_block_len_m"], mp["blocks"],
                       P["tow_base_backing_t_mm"], hp["areas_m2"]["rear_closure"], mp["rear_closures"], P["hp_liner_t_mm"], hp["liner"]["len_m"][0],
                       hp["liner"]["len_m"][1], mp["liners"]),
                    "SIZED (plate_fe.py hull_hard_points)"))
    steel = sum(m for k, m, _, _ in out if k != "track_bands")
    out.append(("fasteners_allowance", P["fastener_allowance_frac"] * steel,
                "%.0f %% of the itemised lines other than the bands (%.1f kg): fasteners, welds, small brackets"
                % (P["fastener_allowance_frac"] * 100, steel), "ASSUMED"))
    return out


def rear_bay_geometry(P):
    """Rear battery bay box (CAD): behind the pan rear end plate (capsule ext. rear face) and the 10 mm fire barrier, growing
    rearwards with bay_rear_l_m."""
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    x_f = -((P["cap_len"] + 2 * t_wall) / 2 + P["bay_rear_x0_gap_m"])
    x_r = x_f - P["bay_rear_l_m"]
    return dict(x_front_m=x_f, x_rear_m=x_r, x_centre_m=(x_f + x_r) / 2)


def derive(P):
    """Derived parameters kept in P so every script reads one value."""
    P["track_centres_m"] = round(P["track_inner_gap_m"] + P["track_width_m"], 6)                  # RE-BASELINE
    P["drive_sprocket_x_abs_m"] = round(P["track_contact_len_m"] / 2 + P["drive_sprocket_offset_m"], 6)
    P["idler_x_abs_m"] = round(P["drive_sprocket_x_abs_m"] + P["idler_dx_m"], 6)                     # CAD FINDINGS CLOSED
    P["wheel_w_mm"] = float(math.ceil(round(P["wheel_w_ref_mm"] * P["track_width_m"] / P["wheel_w_ref_band_m"], 6)))
    P["m_gen"] = round(P["gen_kg_per_kw"] * P["gen_kw"], 3)                                         # RE-BASELINE
    rb = rear_bay_geometry(P)
    P["cg_x_m"]["battery_rear_bay"] = P["cg_x_m"]["bay_box"] = round(rb["x_centre_m"], 6)
    _hd = bay_hood(P, rb)
    P["cg_x_m"]["bay_hood"] = round(_hd["cg_xz_m"][0], 6) if _hd else 0.0                         # FINAL PASS
    _tw = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    _vu = P["bay_under_n"] * P["bay_under_w_m"] * P["bay_under_h_m"] * ((P["cap_len"] + 2 * _tw) - 0.400)
    _vr = P["bay_rear_l_m"] * P["bay_rear_w_m"] * P["bay_rear_h_m"]
    _nu = int(round(P["batt_cells_series"] * _vu / (_vu + _vr) / 2))
    P["batt_cells_bays"] = [_nu, _nu, P["batt_cells_series"] - 2 * _nu]
    P["m_chassis"] = round(sum(m for _, m, _, _ in chassis_lines(P)), 3)                          # RE-BASELINE
    P["m_front_module_guard"] = round(front_module_mass(P)["total"], 2)
    P["aux_load_w"] = (P["hotel_base_w"] + P["threat_warning_w"]
                       + P["gimbal_w_each"] * P["n_masts"] + P["hotel_reserve_w"])
    P["hotel_genset_on_w"] = P["aux_load_w"] + P["cooling_kit_w"] * P["cooling_kit_fitted"]
    P["final_drive_eff"] = round(P["drivetrain_eff"] / P["motor_inverter_eff"], 6)
    P["side_stiff_len_m"] = round(3 * P["cap_len"] + 2 * P["side_hatch_h_m"], 6)
    # rear extremity = rear track end (sprocket + road-wheel envelope radius); cage half-length from the capsule build-up
    _t = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    _cage_half = (P["cap_len"] + 2 * _t) / 2 + P["cage_standoff_end_m"]
    _rear = max(P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2, -rear_bay_geometry(P)["x_rear_m"],   # RE-BASELINE: + rear bay
                rear_tow_frame(P, rear_bay_geometry(P))["rear_extremity_m"],                                 # CAD FINDINGS CLOSED: rear lug tip
                _hd["rear_extremity_m"] if _hd else 0.0)                                                      # FINAL PASS: bay hood rear panel
    P["rear_overhang_m"] = round(max(0.0, _rear - _cage_half), 6)
    P["overhang_m"] = round(P["front_module_len_m"] + P["rear_overhang_m"], 6)
    P["cg_x_m"]["motors"] = round(P["drive_sprockets_at"] * (P["track_contact_len_m"] / 2 + P["drive_sprocket_offset_m"]), 6)
    assert sum(P["batt_cells_bays"]) == P["batt_cells_series"], "cell split does not close on batt_cells_series"
    return P


def t_area_mm2(web, flange):
    """Web + outer flange cross-section of a fabricated T (plate flange = the armour, not counted)."""
    return web[0] * web[1] + flange[0] * flange[1]


def tripping_bracket_kg(P):
    """One triangular tripping bracket: legs web height x (flange width - web thickness), plate t (kg)."""
    w, f = P["side_stiff_web"], P["side_stiff_flange"]
    return 0.5 * w[0] * (f[0] - w[1]) * 1e-6 * P["tripping_bracket_t_mm"] / 1000 * P["steel_density"]


def stiffener_masses(P):
    """Explicit capsule stiffener masses (kg): side walls (incl. hatch-frame tripping brackets), roof (transverse
    over cap_wid), front end wall."""
    rho = P["steel_density"]
    n_br = P["hatch_L_stiff_n"] * P["tripping_brackets_per_stiff"]
    brackets = n_br * tripping_bracket_kg(P)
    side = P["side_stiff_len_m"] * t_area_mm2(P["side_stiff_web"], P["side_stiff_flange"]) * 1e-6 * rho + brackets
    roof = P["roof_stiff_n"] * P["cap_wid"] * t_area_mm2(P["roof_stiff_web"], P["roof_stiff_flange"]) * 1e-6 * rho
    front = P["front_stiff_n"] * P["cap_wid"] * t_area_mm2(P["front_stiff_web"], P["front_stiff_flange"]) * 1e-6 * rho
    return dict(side_walls=side, roof=roof, front_end_wall=front, brackets=brackets, n_brackets=n_br,
                total=side + roof + front)


def bay_box_mass(P):
    """Rear battery bay protection box (kg), plate areas on the bay dimensions."""
    l, w, h, rho = P["bay_rear_l_m"], P["bay_rear_w_m"], P["bay_rear_h_m"], P["steel_density"]
    A_armour = w * h + l * w                       # rear (outboard) face + top
    A_mild = l * w + w * h + 2 * l * h             # bottom + capsule-side (front) face + 2 sides
    A_fire = w * h                                 # capsule-facing (front) face
    m_a = A_armour * P["bay_rear_armour_mm"] / 1000 * rho
    m_m = A_mild * P["bay_rear_mild_mm"] / 1000 * rho
    m_f = A_fire * P["bay_fire_barrier_mm"] / 1000 * P["fire_barrier_density"]
    return dict(armour_m2=A_armour, mild_m2=A_mild, fire_barrier_m2=A_fire,
                armour_kg=m_a, mild_kg=m_m, fire_barrier_kg=m_f, total=m_a + m_m + m_f)


derive(P)


def fuse_for(i_a, P):
    """Smallest standard fuse with I_n >= fuse_factor x i_a (ceiling, never rounds down)."""
    need = P["fuse_factor"] * i_a
    for f in P["fuse_std_a"]:
        if f >= need:
            return f
    raise ValueError("no standard fuse >= %.1f A" % need)


def run(P, k_wheel_fixed=None):
    """k_wheel_fixed (N/m): wheel rate of fitted springs (variant runs on the baseline springs); None = the wheel rate
    is the fixed published rate params.susp_wheel_rate_n_per_mm (V5 SUSPENSION REDESIGN; was mean load / 0.08 m)."""
    derive(P)
    out = {}

    # ---- capsule geometry ------------------------------------------------
    L, W, H = P["cap_len"], P["cap_wid"], P["cap_hgt"]
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    L_ext, W_ext, H_ext = L + 2 * t_wall, W + 2 * t_wall, H + 2 * t_wall
    A_roof = L * W
    A_floor = L * W
    A_sides = 2 * L * H
    A_ends = 2 * W * H
    A_total = A_roof + A_floor + A_sides + A_ends

    rho = P["steel_density"]
    m_roof = A_roof * P["roof_steel_mm"] / 1000 * rho
    m_walls = (A_floor + A_sides + A_ends) * P["wall_steel_mm"] / 1000 * rho
    m_liner = A_total * P["liner_areal_kg_m2"]
    m_armour = (m_roof + m_walls + m_liner) * P["structure_factor"]
    stf = stiffener_masses(P)
    m_stiff = stf["total"]
    bay = bay_box_mass(P)
    m_bay = bay["total"]

    out["capsule"] = dict(
        internal_m=[L, W, H], external_m=[round(L_ext, 3), round(W_ext, 3), round(H_ext, 3)],
        area_m2=round(A_total, 2),
        wall_areal_kg_m2=round(P["wall_steel_mm"] / 1000 * rho + P["liner_areal_kg_m2"], 1),
        roof_areal_kg_m2=round(P["roof_steel_mm"] / 1000 * rho + P["liner_areal_kg_m2"], 1),
        m_steel=round(m_roof + m_walls), m_liner=round(m_liner), m_armour_total=round(m_armour),
        m_stiffeners=round(m_stiff, 1),
    )
    out["stiffeners"] = dict(
        side_walls_kg=round(stf["side_walls"], 1), roof_kg=round(stf["roof"], 1), front_end_wall_kg=round(stf["front_end_wall"], 1),
        total_kg=round(m_stiff, 1),
        tripping_brackets_n=stf["n_brackets"], tripping_bracket_each_kg=round(tripping_bracket_kg(P), 3),
        tripping_brackets_kg=round(stf["brackets"], 2),
        side_len_m=P["side_stiff_len_m"], side_section_mm2=t_area_mm2(P["side_stiff_web"], P["side_stiff_flange"]),
        roof_n=P["roof_stiff_n"], roof_spacing_m=round(L / (P["roof_stiff_n"] + 1), 4),
        roof_section_mm2=t_area_mm2(P["roof_stiff_web"], P["roof_stiff_flange"]),
        front_n=P["front_stiff_n"], front_section_mm2=t_area_mm2(P["front_stiff_web"], P["front_stiff_flange"]),
        span_m=W, rear_end_wall="door + sill + header, no stiffener",
        hatch_frame="left-wall sill and head stiffeners and the two 0.65 m verticals are L sections (same web and "
                    "flange, flanges turned away from the hatch opening); right wall mid-height stiffener is a T",
        basis="length x (web + outer flange) x rho; roof and front stiffeners counted over the cap_wid span; side walls "
              "include the hatch-frame tripping brackets")

    # ---- litters (C-009) -----------------------------------------------------
    z_lo = P["litter_lower_bed_m"]
    z_up = z_lo + P["litter_pitch_m"]
    dep = P["litter_depth_m"]
    clr_lo = (z_up - dep) - z_lo            # lower bed to underside of upper litter
    clr_up = H - z_up                       # upper bed to ceiling (liner face)
    out["litters"] = dict(
        litter_len_mm=P["litter_len_mm"], litter_wid_mm=P["litter_wid_mm"],
        cell_internal_mm=[round(L * 1000), round(W * 1000), round(H * 1000)],
        lower_bed_mm=round(z_lo * 1000), upper_bed_mm=round(z_up * 1000), pitch_mm=round(P["litter_pitch_m"] * 1000),
        depth_mm=round(dep * 1000),
        lower_underside_mm=round((z_lo - dep) * 1000), upper_underside_mm=round((z_up - dep) * 1000),
        clear_above_lower_mm=round(clr_lo * 1000), clear_above_upper_mm=round(clr_up * 1000),
        clear_required_mm=round(P["litter_clear_min_m"] * 1000),
        clear_lower_ok=clr_lo >= P["litter_clear_min_m"] - 1e-9,
        clear_upper_ok=clr_up >= P["litter_clear_min_m"] - 1e-9,
        length_margin_mm=round(L * 1000 - P["litter_len_mm"]), width_margin_mm=round(W * 1000 - P["litter_wid_mm"]),
        basis="heights above the cell floor (liner face) to the top surface of each litter bed",
    )

    # ---- cage -------------------------------------------------------------
    s_sd, s_rf, s_en = P["cage_standoff_side_m"], P["cage_standoff_roof_m"], P["cage_standoff_end_m"]
    Lc, Wc, Hc = L_ext + 2 * s_en, W_ext + 2 * s_sd, H_ext + s_rf  # no cage under floor
    A_cage = Lc * Wc + 2 * Lc * Hc + 2 * Wc * Hc
    m_cage = A_cage * (P["cage_areal_kg_m2"] + P["net_areal_kg_m2"])
    out["cage"] = dict(envelope_m=[round(Lc, 3), round(Wc, 3), round(Hc, 3)],
                       standoff_m=dict(side=s_sd, roof=s_rf, end=s_en),
                       area_m2=round(A_cage, 2), mass_kg=round(m_cage), mass_exact_kg=round(m_cage, 3))

    # ---- payload ------------------------------------------------------------
    m_payload = P["casualties"] * P["casualty_mass_kg"] + P["kit_mass_kg"]
    m_mast_each = P["m_mast_kit"] + P["m_mast_stub_kg"]

    ch_lines = chassis_lines(P)                                                # RE-BASELINE: parametric chassis
    m_chassis_line = sum(m for _, m, _, _ in ch_lines)
    assert abs(m_chassis_line - P["m_chassis"]) < 1e-3
    mk = mud_kit_guards(P)
    m_mud_line = P["m_mud_kit"] + mk["mud_kit_track_guards_kg"]               # V5: track guards widened with the band
    m_gate_line = P["m_cage_gate"] + P["m_fibre_fairlead_kg"]                 # V5: + fibre roller fairlead in the gate top rail
    _rbg0 = rear_bay_geometry(P)
    hood = bay_hood(P, _rbg0)                                                 # FINAL PASS (owner decision 3)
    m_hood = hood["mass_kg"] if hood else 0.0
    fm = front_module_mass(P)
    m_fixed = (m_chassis_line + P["m_motors"] + P["m_gen"] + P["m_genset_adapter_bars"] + P["m_fuel_system"]
               + P["fuel_l"] * P["fuel_density"] + P["m_winch"] + P["m_winch_cradle"] + m_mud_line
               + m_armour + m_stiff + P["m_capsule_fitout"] + P["m_cooling_kit"] * P["cooling_kit_fitted"] + m_bay
               + m_cage + m_gate_line + m_hood + P["m_front_net_cover"] + P["m_front_module_guard"] + P["m_electronics"] + P["m_threat_warning"]
               + m_mast_each * P["n_masts"] + m_payload)

    # ---- energy sizing at a given battery mass ------------------------------
    t_silent_h = (2 * (P["silent_zone_km"] - P["creep_km_each_end"]) / P["cruise_speed_kmh"]
                  + 2 * P["creep_km_each_end"] / P["creep_speed_kmh"])
    t_full_h = 2 * P["evac_distance_km"] / P["cruise_speed_kmh"]

    def sizing(m_battery):
        m_gross = (m_fixed + m_battery) * (1 + P["m_margin_frac"])
        # Silent (battery-only) leg: in and out of the silent zone at cruise, last km at creep each way.
        # Sized on mud. Traction energy at the battery terminals = F d / drivetrain_eff.
        E_silent_Wh = (m_gross * G * P["rolling_coeff_soft"] * 2 * P["silent_zone_km"] * 1000
                       / P["drivetrain_eff"] / 3600 + P["aux_load_w"] * t_silent_h)
        E_req_silent = E_silent_Wh * (1 + P["mission_reserve"]) / P["battery_usable"]
        # Generator failure: one full mission on battery alone, hard ground (the fallback case).
        E_full_Wh = (m_gross * G * P["rolling_coeff_hard"] * 2 * P["evac_distance_km"] * 1000
                     / P["drivetrain_eff"] / 3600 + P["aux_load_w"] * t_full_h)
        E_req_full = E_full_Wh * P["full_mission_factor"] / P["battery_usable"]
        return dict(m_gross=m_gross, E_silent_Wh=E_silent_Wh, E_full_Wh=E_full_Wh,
                    E_req_silent=E_req_silent, E_req_full=E_req_full, E_sized=max(E_req_silent, E_req_full))

    v_nom = P["batt_cells_series"] * P["cell_v_nom"]

    def pick_ah(E_sized):
        for ah in P["cell_ah_options"]:
            if v_nom * ah >= (1 + P["pack_margin_min"]) * E_sized:
                return ah
        raise ValueError("no standard cell large enough for %.0f Wh" % E_sized)

    # ---- pack selection fixed point (C-164, D-02) -----------------------------
    # Battery MASS follows the pack actually fitted: m_b = 108 x 3.2 V x Ah / battery_wh_per_kg.
    # Iterate Ah -> mass -> sized energy -> Ah from the smallest option (gives the least fixed point).
    # The map Ah -> Ah is monotone non-decreasing (more pack mass never needs less energy), so it cannot
    # two-cycle; the guard below still resolves any cycle deterministically by taking the larger Ah.
    ah = P["cell_ah_options"][0]
    seen = []
    n_iter = 0
    while True:
        n_iter += 1
        m_b = v_nom * ah / P["battery_wh_per_kg"]
        ah_new = pick_ah(sizing(m_b)["E_sized"])
        if ah_new == ah:
            break
        if ah_new in seen:                      # cycle: take the larger, then stop
            ah = max(ah, ah_new)
            break
        seen.append(ah)
        ah = ah_new
        if n_iter > 50:
            raise RuntimeError("pack selection did not converge")
    m_battery = v_nom * ah / P["battery_wh_per_kg"]
    sz = sizing(m_battery)
    m_gross = sz["m_gross"]
    E_pack_Wh = v_nom * ah
    E_sized = sz["E_sized"]
    governing = ("generator-failure full mission, hard ground" if sz["E_req_full"] >= sz["E_req_silent"]
                 else "mud silent leg")
    E_usable_Wh = E_pack_Wh * P["battery_usable"]

    out["battery"] = dict(
        cells_series=P["batt_cells_series"], cell_ah=ah,
        kwh_nominal=round(E_pack_Wh / 1000, 2),          # the pack fitted
        kwh_usable=round(E_usable_Wh / 1000, 2),
        pack_kwh=round(E_pack_Wh / 1000, 2),
        sized_kwh=round(E_sized / 1000, 2),
        margin_pct=round((E_pack_Wh / E_sized - 1) * 100, 2),
        margin_min_pct=round(P["pack_margin_min"] * 100, 1),
        governing_case=governing,
        silent_leg_required_kwh=round(sz["E_req_silent"] / 1000, 2),
        full_mission_required_kwh=round(sz["E_req_full"] / 1000, 2),
        mass_kg=round(m_battery, 1),
        silent_leg_kwh=round(sz["E_silent_Wh"] / 1000, 2),
        full_mission_on_battery_kwh=round(sz["E_full_Wh"] / 1000, 2),
        selection_iterations=n_iter,
    )

    # ---- performance ----------------------------------------------------------
    eta = P["drivetrain_eff"]
    v = P["cruise_speed_kmh"] / 3.6
    W_n = m_gross * G
    P_cruise_soft_kw = W_n * P["rolling_coeff_soft"] * v / eta / 1000      # DC (battery terminals)
    P_cruise_hard_kw = W_n * P["rolling_coeff_hard"] * v / eta / 1000
    P_cruise_firm_kw = W_n * P["rolling_coeff_firm_field"] * v / eta / 1000
    # Grade at creep in mud, exact incline: F = m g (c cos th + sin th), th = atan(grade)
    th = math.atan(P["max_grade"])
    F_grade = W_n * (P["rolling_coeff_soft"] * math.cos(th) + math.sin(th))
    v_creep = P["creep_speed_kmh"] / 3.6
    P_grade_kw = F_grade * v_creep / eta / 1000                            # DC
    P_grade_shaft_kw = F_grade * v_creep / P["final_drive_eff"] / 1000     # at the motor shafts
    P_motor_peak = 2 * P["motor_peak_kw_each"]                             # shaft
    P_motor_cont = 2 * P["motor_cont_kw_each"]                             # shaft
    # Genset: net DC power to traction after rectifier loss and the genset-on hotel load (HV side).
    # V4: while the genset runs the hotel includes the cooling kit (shed first, so battery-only cases exclude it).
    hotel_hv_kw = P["aux_load_w"] / P["dcdc_eff"] / 1000                  # battery-only cases
    hotel_gen_hv_kw = P["hotel_genset_on_w"] / P["dcdc_eff"] / 1000        # genset running
    gen_net_kw = P["gen_kw"] * P["rectifier_eff"] - hotel_gen_hv_kw
    fuel_kwh = P["fuel_l"] / P["gen_sfc_l_per_kwh"]                        # genset electrical output
    gen_hours = P["fuel_l"] / (P["gen_sfc_l_per_kwh"] * P["gen_kw"])       # at full load
    # Range on fuel at cruise on hard ground: fuel energy x rectifier / (traction + hotel) x speed,
    # if the genset can carry the load; otherwise it runs flat out for gen_hours.
    def gen_range(hotel_kw):
        load = P_cruise_hard_kw + hotel_kw
        return (fuel_kwh * P["rectifier_eff"] / load * P["cruise_speed_kmh"]
                if load <= P["gen_kw"] * P["rectifier_eff"] else gen_hours * P["cruise_speed_kmh"])
    range_gen_km = gen_range(hotel_gen_hv_kw)                 # V4: cooling kit on (hot-weather worst case)
    range_gen_cool_off_km = gen_range(hotel_hv_kw)
    # Battery ranges: usable pack energy over TRACTION power only (no hotel), as in V2
    Eu_kwh = E_usable_Wh / 1000
    # Battery-only ranges carry the hotel load (heating, ventilation, compute, sensors) as well as traction.
    range_batt_hard_km = Eu_kwh / (P_cruise_hard_kw + hotel_hv_kw) * P["cruise_speed_kmh"]
    range_batt_firm_km = Eu_kwh / (P_cruise_firm_kw + hotel_hv_kw) * P["cruise_speed_kmh"]
    range_batt_soft_km = Eu_kwh / (P_cruise_soft_kw + hotel_hv_kw) * P["cruise_speed_kmh"]

    A_contact = 2 * P["track_contact_len_m"] * P["track_width_m"]
    gp_kpa = W_n / A_contact / 1000
    per_track_kg = m_gross / 2
    # Rowland Mean Maximum Pressure (MMP), link tracks on rigid road wheels:
    #   MMP = 1.26 * W / (2 * n * b * sqrt(t * d))   [kPa], W in kN, n road wheels per track,
    #   b track width m, t track pitch m, d road wheel diameter m.
    # Rowland bands: < 150 kPa good for soft soils, 150..200 marginal, > 200 poor (hard ground only)
    W_kn = W_n / 1000
    mmp_kpa = 1.26 * W_kn / (2 * P["road_wheels_per_side"] * P["track_width_m"]
                            * math.sqrt(P["track_pitch_m"] * P["road_wheel_dia_m"]))

    gp_margin = (P["gp_max_kpa"] - gp_kpa) / P["gp_max_kpa"]
    out["performance"] = dict(
        gross_mass_kg=round(m_gross),
        gross_weight_kn=round(W_kn, 2),
        power_basis="DC at the battery terminals (= sprocket power / drivetrain_eff); motor ratings are shaft",
        cruise_power_hard_kw=round(P_cruise_hard_kw, 2),
        cruise_power_firm_field_kw=round(P_cruise_firm_kw, 2),
        cruise_power_soft_kw=round(P_cruise_soft_kw, 2),
        grade_force_n=round(F_grade),
        grade_power_kw=round(P_grade_kw, 2),
        grade_power_shaft_kw=round(P_grade_shaft_kw, 2),
        motor_peak_kw=P_motor_peak,
        motor_peak_kw_basis="shaft, both motors",
        grade_ok=P_grade_shaft_kw <= P_motor_peak,
        hotel_hv_kw=round(hotel_hv_kw, 3),
        hotel_genset_on_hv_kw=round(hotel_gen_hv_kw, 3),
        genset_net_to_traction_kw=round(gen_net_kw, 3),
        genset_net_basis="gen_kw x rectifier_eff - (hotel + cooling kit) / dcdc_eff (cooling kit on while the genset runs)",
        gen_sustains_cruise_hard=P_cruise_hard_kw <= gen_net_kw,
        gen_sustains_cruise_firm_field=P_cruise_firm_kw <= gen_net_kw,
        gen_sustains_cruise_soft=P_cruise_soft_kw <= gen_net_kw,
        range_battery_hard_km=round(range_batt_hard_km, 1),
        range_battery_firm_field_km=round(range_batt_firm_km, 1),
        range_battery_soft_km=round(range_batt_soft_km, 1),
        range_battery_hard_with_reserve_km=round(range_batt_hard_km * (1 - P["mission_reserve"]), 1),
        # Generator-failure contingency (FM-SYS-009): 40 km on battery alone with the
        # full_mission_factor reserve (10 %), not the 25 % planning reserve of the normal mission.
        range_battery_hard_contingency_km=round(range_batt_hard_km / P["full_mission_factor"], 1),
        contingency_40km_met=bool(range_batt_hard_km / P["full_mission_factor"] >= 2 * P["evac_distance_km"]),
        range_battery_basis="usable pack energy / (traction DC power + hotel load at HV side)",
        range_generator_hard_km=round(range_gen_km, 1),
        range_generator_hard_cooling_off_km=round(range_gen_cool_off_km, 1),
        range_generator_basis="fuel kWh x rectifier_eff / (traction DC + genset-on hotel incl. cooling kit, HV side) x cruise speed",
        range_combined_hard_km=round(range_batt_hard_km + range_gen_km, 1),
        # Sustained speed limits in mud (rolling resistance is speed-independent in this model):
        #   at the continuous motor rating (shaft -> DC via motor_inverter_eff), and on the genset
        #   alone net of rectifier loss and hotel load.
        mud_speed_at_motor_cont_kmh=round(min(P["cruise_speed_kmh"],
                                             P_motor_cont / P["motor_inverter_eff"] / P_cruise_soft_kw
                                             * P["cruise_speed_kmh"]), 1),
        mud_speed_genset_only_kmh=round(min(P["cruise_speed_kmh"], gen_net_kw / P_cruise_soft_kw * P["cruise_speed_kmh"]), 1),
        mud_cruise_exceeds_motor_cont=P_cruise_soft_kw * P["motor_inverter_eff"] > P_motor_cont,
        ground_pressure_kpa=round(gp_kpa, 1),
        ground_pressure_limit_kpa=P["gp_max_kpa"],
        ground_pressure_margin_pct=round(gp_margin * 100, 2),
        ground_pressure_margin_min_pct=round(P["gp_margin_min"] * 100, 1),
        ground_pressure_ok=bool(gp_margin >= P["gp_margin_min"]),
        ground_pressure_margin_target_pct=round(P["gp_margin_target"] * 100, 1),
        ground_pressure_target_met=bool(gp_margin >= P["gp_margin_target"]),
        ground_pressure_mass_headroom_to_target_kg=round(P["gp_max_kpa"] * (1 - P["gp_margin_target"]) * 1000
                                                         * A_contact / G - m_gross, 1),
        length_to_centres=round(P["track_contact_len_m"] / P["track_centres_m"], 3),
        mmp_kpa=round(mmp_kpa, 1), mmp_kpa_exact=mmp_kpa, mmp_max_kpa=P["mmp_max_kpa"], mmp_ok=bool(mmp_kpa <= P["mmp_max_kpa"]),
        mmp_band="good for soft soils (<150 kPa)" if mmp_kpa < 150 else
                 ("marginal (150-200 kPa)" if mmp_kpa < 200 else "poor, hard ground only (>200 kPa)"),
        load_per_track_kg=round(per_track_kg),
        mission_time_h=round(t_full_h, 2),
    )

    # ---- vehicle envelope ----------------------------------------------------------
    rbg = rear_bay_geometry(P)
    hull_roof = P["ground_clearance_m"] + P["floor_pan_m"] + H_ext
    out["vehicle"] = dict(
        overall_len_m=round(Lc + P["overhang_m"], 3),           # cage + sprocket/idler overhang
        overall_wid_m=round(max(Wc, P["track_centres_m"] + P["track_width_m"]), 3),
        hull_roof_m=round(hull_roof, 3),                        # capsule roof (reference envelope top)
        overall_hgt_m=round(hull_roof + s_rf, 3),               # cage roof
        ground_clearance_m=P["ground_clearance_m"],
        floor_pan_m=P["floor_pan_m"],
        track_centres_m=P["track_centres_m"], track_width_m=P["track_width_m"],
        track_contact_len_m=P["track_contact_len_m"],
        oaw_max_m=P["cage_oaw_max_m"], oah_max_m=P["cage_oah_max_m"],
        oaw_ok=bool(max(Wc, P["track_centres_m"] + P["track_width_m"]) <= P["cage_oaw_max_m"] + 1e-9),
        oah_ok=bool(hull_roof + s_rf <= P["cage_oah_max_m"] + 1e-9),
        front_module_len_m=P["front_module_len_m"], rear_overhang_m=round(P["overhang_m"] - P["front_module_len_m"], 3),
        overall_len_over_tow_lugs_m=round(Lc / 2 + P["front_module_len_m"] + P["tow_front_lug_beyond_front_m"]
                                          + (P["overhang_m"] - P["front_module_len_m"]) + Lc / 2, 3),
        overall_len_over_tow_lugs_basis="front tow-lug tip (guard front face + %.3f m, CAD: rail tip 10 mm behind it, 12 mm end cap, "
                                        "%.0f mm lug) to the rear extremity (track end or rear bay, whichever is further aft); RE-BASELINE "
                                        "owner data: 4.353 m at the V5 geometry (V5 lug 0.086 m)"
                                        % (P["tow_front_lug_beyond_front_m"], (P["tow_front_lug_beyond_front_m"] + 0.010 - 0.012) * 1000),
        rear_bay_x_m=[round(rbg["x_front_m"], 4), round(rbg["x_rear_m"], 4)],
        rear_extremity_x_m=round(-(Lc / 2 + P["overhang_m"] - P["front_module_len_m"]), 4),
        departure_angle_deg=round(departure_angles(P, rbg)["departure_deg"], 1),
        departure_angle_governing=departure_angles(P, rbg)["governing"],
        departure_angle_body_limited_deg=round(departure_angles(P, rbg)["body_limited_deg"], 1),
        departure_angle_body_point=departure_angles(P, rbg)["body_point"],
        departure_angle_body_points_deg=departure_angles(P, rbg)["body_points"],
        track_rear_run_deg=round(departure_angles(P, rbg)["track_rear_run_deg"], 1),
        track_front_run_deg=round(departure_angles(P, rbg)["track_front_run_deg"], 1),
        departure_angle_basis="CAD FINDINGS CLOSED (owner decision 7): smallest angle of a line tangent to the rear road wheel's band "
                              "envelope (wheel 5 at ride, x = -%.3f m, z = r, r = road-wheel envelope radius) that touches the rear-most "
                              "low parts: the track rear run (common tangent to the sprocket envelope, x = -%.3f m, z = r + raise: "
                              "atan(raise / (x_sp - L/2))) and every body point behind the wheel-5 centre (rear bay bottom rear corner, "
                              "rear tow frame beam and lug); measured the same way in cad/build_cad.py --verify. Was a construct "
                              "(pan keel / bay corner tangent to the sprocket envelope, 29.9 deg) whose line passed inside the wheel-5 "
                              "envelope. No departure-angle requirement exists (as for the approach angle)"
                              % (P["track_contact_len_m"] / 2, P["drive_sprocket_x_abs_m"]),
        approach_angle_cad_deg=P["approach_angle_cad_deg"],
        approach_angle_cad_basis="cad/README.md V5 (CAD data, sprocket/idler raise 0.060 m): deck edge X 2.311 m, Z 0.500 m",
        approach_angle_deg=round(min(approach_angle_deg(P, Lc / 2 + P["front_module_len_m"]),
                                     approach_angle_deg(P, Lc / 2 + P["front_module_len_m"] + P["tow_front_lug_beyond_front_m"],
                                                        P["tow_front_lug_z_bot_m"])), 1),
        approach_angle_points_deg={"deck front-bottom edge": round(approach_angle_deg(P, Lc / 2 + P["front_module_len_m"]), 2),
                                   "front tow-lug tip (underside)": round(approach_angle_deg(
                                       P, Lc / 2 + P["front_module_len_m"] + P["tow_front_lug_beyond_front_m"], P["tow_front_lug_z_bot_m"]), 2)},
        approach_angle_note="CAD FINDINGS CLOSED: the smallest angle over the front body points (deck front-bottom edge and the front "
                            "tow-lug tip underside; the lug governs since the idler moved forward and up), measured the same way in "
                            "cad/build_cad.py --verify",
        approach_angle_basis="line from the front deck edge (x = cage/2 + front module, z = ground clearance) tangent to the "
                             "idler envelope (x = %.3f m, z = road-wheel radius + sprocket_raise_m, r = road-wheel radius); the V5 "
                             "CAD geometry (idler x 1.711 m, raise 0.060 m) gives %.1f deg (CAD 40.3); the SUSPENSION REDESIGN "
                             "raise %.3f m and the %.2f m contact give this value"
                             % (P["idler_x_abs_m"],       # CAD FINDINGS CLOSED: the idler is idler_dx_m ahead of the sprocket mirror
                                approach_angle_deg(dict(P, sprocket_raise_m=0.060, drive_sprocket_x_abs_m=1.711, idler_x_abs_m=None),
                                                   Lc / 2 + P["front_module_len_m"]),
                                P["sprocket_raise_m"], P["track_contact_len_m"]),
    )

    # ---- RE-BASELINE parametric chassis, mud kit, front module, fuel tank ----------------------------------------
    bg = beam_geometry(P)
    rw = road_wheel(P)
    rbg = rear_bay_geometry(P)
    out["chassis"] = dict(
        lines=[dict(item=k, mass_kg=round(m, 3), basis=b_, status=st) for k, m, b_, st in ch_lines],
        total_kg=round(m_chassis_line, 3),
        by_status_kg={st: round(sum(m for _, m, _, s_ in ch_lines if s_ == st), 3) for st in sorted(set(s_ for _, _, _, s_ in ch_lines))},
        assumed_lines_kg=round(sum(m for _, m, _, s_ in ch_lines if s_.startswith("ASSUMED")), 3),
        band_len_per_side_m=round(track_band_len_m(P), 4),
        beam=dict({k: (round(v, 4) if isinstance(v, float) else v) for k, v in bg.items() if not k.startswith("ext_outline")},
                  ext_outline_front_m=bg["ext_outline_front_m"], ext_outline_rear_m=bg["ext_outline_rear_m"],
                  rhs_mm=[P["beam_b_mm"], P["susp_beam_h_mm"], P["beam_t_mm"]]),
        rear_tow_frame={k: (round(v, 4) if isinstance(v, float) else ([round(x, 4) if isinstance(x, float) else x for x in v]
                                                                      if isinstance(v, list) else v))
                        for k, v in rear_tow_frame(P, rbg).items() if k not in ("mass_parts_kg", "low_rear_points")},
        rear_tow_frame_mass_parts_kg={k: round(v, 4) for k, v in rear_tow_frame(P, rbg)["mass_parts_kg"].items()},
        road_wheel={k: (round(v, 4) if isinstance(v, float) else v) for k, v in rw.items()},
        hull_tub={k: round(v, 3) for k, v in pan_plates(P).items()},
        track_centres_m=P["track_centres_m"], track_inner_gap_m=P["track_inner_gap_m"],
        history=dict(v5_lump_kg=470.0, v5_published_chassis_line_kg=548.33,
                     v5_bottom_up_staged_kg=1283.16, note="V5 470 kg lump + 78.33 kg running-gear deltas; the COIL-OVER B pass staged a "
                     "bottom-up 1283.16 kg (2.70 m, scaled industrial wheel); replaced here by the parametric lines"),
        basis="sum of the itemised lines; each line carries its basis and status")
    def _rnd(v):
        if isinstance(v, float):
            return round(v, 4)
        if isinstance(v, (list, tuple)):
            return [_rnd(x) for x in v]
        if isinstance(v, dict):
            return {k: _rnd(x) for k, x in v.items()}
        return v
    out["chassis"]["tow_base_backing"] = _rnd(tow_base_backing(P))                          # FINAL PASS (owner decision 1)
    if P["hp_fitted"]:
        out["chassis"]["hull_hard_points"] = _rnd(hull_hard_points(P))                      # HULL HARD POINTS (D-49)
    if hood:
        out["bay_hood"] = dict(_rnd({k: v for k, v in hood.items() if k != "low_rear_points"}),
                               standoff_rule="rear panel at the END standoff (cage_standoff_end_m) behind the bay rear face, top panel at the "
                                             "ROOF standoff (cage_standoff_roof_m) above the bay lid (top-attack face); same slat / net "
                                             "construction and areal mass as the cage",
                               mounting="on the rear loading gate (bolted to the gate bottom rail and a gate cross rail at the hood top level); "
                                        "swings with the gate",
                               basis="FINAL ENGINEERING PASS (owner decision 3); geometry calc.py bay_hood(); clearances and the gate swing "
                                     "verified in cad/build_cad.py --verify")
    out["mud_kit"] = dict({k: round(v, 4) for k, v in mk.items()}, line_kg=round(m_mud_line, 2), base_kg=P["m_mud_kit"],
                          basis="V4 base 20 kg (2.45 x 0.40 m) + track guards 2 x (top run x w - ref) x t x rho")
    out["front_module_mass"] = dict(
        deck_t_mm=P["fm_deck_t_mm"], deck_m=[P["fm_deck_l_m"], P["fm_deck_w_m"]], deck_kg=round(fm["deck_kg"], 2),
        guard_members={k: dict(count=v[0], length_m=v[1], shs_mm=[v[2], v[2], v[3]],
                               kg=round(fm["guard_members_kg"][k], 2)) for k, v in P["fm_guard"].items()},
        guard_kg=round(fm["guard_kg"], 2), guard_len_m=round(fm["guard_len_m"], 3), total_kg=round(fm["total"], 2),
        v4_assumed_kg=30.0, v5_first_pass_kg=61.12, basis="deck l x w x t x rho_Al + sum(n x l x SHS area x rho_steel); SHS square-corner area")
    ft = P["fuel_tank_envelope_m"]
    wt = P["fuel_tank_wall_m"]
    v_int = (ft[0] - 2 * wt) * (ft[1] - 2 * wt) * (ft[2] - 2 * wt) * 1000
    out["fuel_tank"] = dict(
        fuel_l=P["fuel_l"], x_m=P["cg_x_m"]["fuel"], y_m=P["fuel_tank_y_m"], envelope_m=list(ft), envelope_basis="Y x X x Z, ASSUMED",
        envelope_l=round(ft[0] * ft[1] * ft[2] * 1000, 2), wall_m=wt, internal_l=round(v_int, 2),
        required_l=round(P["fuel_l"] * (1 + P["fuel_ullage_frac"]), 2), ullage_frac=P["fuel_ullage_frac"],
        fits=bool(v_int >= P["fuel_l"] * (1 + P["fuel_ullage_frac"])),
        mass_note="tank mass is inside m_fuel_system (%g kg)" % P["m_fuel_system"],
        placement="V5 CAD: in the cage front standoff on the deck beside the cooling kit, X 1.311..1.611 m, Y -0.155..0.345 m, "
                  "Z 0.506..0.706 m (centre x %+.3f, y %+.3f); aft of the genset. Hazard-log item (doc 12): fuel tank inside the "
                  "front standoff space; fuel line, filler and venting not modelled" % (P["cg_x_m"]["fuel"], P["fuel_tank_y_m"]))

    # ---- BOM --------------------------------------------------------------------------
    # BOM rows: (item, mass, rating, note); BOM_X below gives each row its cg_x_m key (same order)
    bom = [
        ("Chassis: hull tub, suspension, sprockets, idlers, rubber-band tracks", round(m_chassis_line, 1), "Steel/rubber",
         "Sacrificial module, bolt-on; %d parametric lines (spec.json chassis)" % len(ch_lines)),
        ("Drive: 2x hub motors + inverters", P["m_motors"], f"{P['motor_peak_kw_each']} kW peak shaft each", "Outboard"),
        ("Battery: LFP pack", round(m_battery, 1), f"{P['batt_cells_series']}s {ah:g} Ah, {E_pack_Wh/1000:.2f} kWh", "Below floor, outboard of capsule V; rear bay"),
        ("Rear battery bay box: Armox 600T rear (outboard) and top, S355 others, ceramic-fibre fire barrier", round(m_bay, 1),
         f"{P['bay_rear_armour_mm']:g} mm / {P['bay_rear_mild_mm']:g} mm + {P['bay_fire_barrier_mm']:g} mm", "Rear chassis module, below the door sill"),
        ("Generator: diesel genset", P["m_gen"], f"{P['gen_kw']} kW", "Front module, under FPV net cover; skid frame included"),
        ("Genset adapter bars (2 x S355 flat)", P["m_genset_adapter_bars"],
         "%g x %g x %g mm each" % tuple(P["genset_adapter_bar_mm"]), "Genset skid to the two module rails, x = %+.2f m"
         % P["cg_x_m"]["genset_adapter_bars"]),
        ("Fuel system + fuel", round(P["m_fuel_system"] + P["fuel_l"] * P["fuel_density"], 1), f"{P['fuel_l']} L",
         "Front module, aft of the genset"),
        ("Winch: 2 t electric, 30 m synthetic rope, ground anchor stake kit", P["m_winch"], "2 t line pull", "Front, fairleads front and rear (doc 03 sec. 11)"),
        ("Winch cradle", round(P["m_winch_cradle"], 1), "S355 channels + top plate, bolted between the module rails",
         "Front module, x = %+.2f m; sized in structural.py front_module.winch_cradle" % P["cg_x_m"]["winch_cradle"]),
        ("Mud kit: sprocket mud windows, track guards, belly-plate smoothing, sealed battery-bay doors", round(m_mud_line, 1), "",
         "Chassis module (doc 03 sec. 11); V5 track guards widened"),
        ("Capsule armour: Armox 600T + UHMWPE liner", round(m_armour, 1), f"{P['wall_steel_mm']}/{P['roof_steel_mm']} mm + {P['liner_mm']} mm", f"Welded cell, structure factor {P['structure_factor']}"),
        ("Capsule stiffeners: S355 T and L (hatch frame), side walls + roof + front end wall, incl. tripping brackets", round(m_stiff, 1),
         f"side {P['side_stiff_len_m']:g} m, roof {P['roof_stiff_n']} x {P['cap_wid']:g} m, front {P['front_stiff_n']} x {P['cap_wid']:g} m, "
         f"{stf['n_brackets']} brackets", "Outside the armour"),
        ("Capsule fit-out: doors, hatch, litter isolators, heating and ventilation, O2, cameras, lights", P["m_capsule_fitout"], "", ""),
        ("Cooling kit: 24 V DC compressor unit, duct through the ventilation intake", P["m_cooling_kit"] * P["cooling_kit_fitted"],
         f"{P['cooling_kit_w']:g} W el., {P['cooling_kit_cooling_kw']:g} kW cooling", "Front module; genset-on only, shed first"),
        ("Standoff cage + net", round(m_cage, 1), "standoff side/roof/end %.0f/%.0f/%.0f mm, %.0f mm pitch"
         % (s_sd * 1000, s_rf * 1000, s_en * 1000, P["cage_bar_pitch_mm"]), "Consumable"),
        ("Cage rear loading gate: hinges, frame, latch, fibre roller fairlead", round(m_gate_line, 1), "", "Cage rear plane"),
        ("Rear bay standoff hood on the loading gate: slats + net + frame, gate cross rail", round(m_hood, 1),
         "rear %.0f / top %.0f mm standoff, %.2f m2, %.0f mm pitch" % (hood["standoff_rear_m"] * 1000, hood["standoff_top_m"] * 1000,
                                                                     hood["area_m2"], P["cage_bar_pitch_mm"]) if hood else "not fitted",
         "Behind the cage rear plane over the rear bay; swings with the gate (FINAL PASS)"),
        ("Front-module FPV net cover on light frame (genset, winch, cooling kit)", P["m_front_net_cover"], "", "Front module"),
        ("Front-module genset guard and deck", round(P["m_front_module_guard"], 1),
         "%g mm 6082-T6 Al deck + S355 SHS guard (%.2f m)" % (P["fm_deck_t_mm"], fm["guard_len_m"]),
         "Front module; V5 derived from the sized members"),
        ("Electronics: fiber spool 20 km, INS, cameras, compute, radio", P["m_electronics"], "", ""),
        ("Threat warning: 2x radar, acoustic array, 4x obscurant dischargers", P["m_threat_warning"], "sensor-only, no weapon", "Cage roof frame; doc 13"),
        (f"Overwatch mast kit x{P['n_masts']}: telescoping mast + Fischer26E-LE ISR gimbal + 500 mm roof stub post",
         m_mast_each * P["n_masts"], "4.0 m stroke, sensor-only", "Capsule roof stub, front; rear provision; doc 16"),
        ("Payload: casualties + kit", m_payload, f"{P['casualties']} x {P['casualty_mass_kg']} kg + {P['kit_mass_kg']} kg", ""),
    ]
    # Margin line closes the BOM exactly on the published (integer) gross; the exact 5 % margin is in "mass"
    # HULL HARD POINTS pass: rounded to 0.01 kg (was 0.1): with a 28.5 kW genset the genset line has 2 decimals (270.75 kg) and a 0.1 kg
    # margin left the BOM 0.05 kg off its gross (proofs.py mass closure)
    bom.append(("Margin", round(round(m_gross) - sum(r[1] for r in bom), 2), f"{P['m_margin_frac']*100:.0f}%",
                "closes the BOM on the rounded gross"))
    out["bom"] = bom
    BOM_X = ["chassis", "motors", "battery", "bay_box", "genset", "genset_adapter_bars", "fuel", "winch", "winch_cradle", "mud_kit", "capsule_armour", "stiffeners",
             "fitout", "cooling_kit", "cage", "cage_gate", "bay_hood", "front_net_cover", "front_module_guard", "electronics", "threat_warning", "mast_kit",
             "payload", "margin"]
    assert len(BOM_X) == len(bom), "every BOM line needs an x position"

    # ---- longitudinal CG and static road-wheel loads (V4b) -----------------------------
    X = P["cg_x_m"]
    n_cells = P["batt_cells_series"]
    f_rear = P["batt_cells_bays"][2] / n_cells
    items = []
    for (name, m, _, _), key in zip(bom, BOM_X):
        if key == "battery":
            items.append(("battery_under_floor", m * (1 - f_rear), X["battery_under_floor"]))
            items.append(("battery_rear_bay", m * f_rear, X["battery_rear_bay"]))
        else:
            items.append((key, m, X[key]))
    m_tot = sum(m for _, m, _ in items)
    x_cg = sum(m * x for _, m, x in items) / m_tot
    n_w = P["road_wheels_per_side"]
    Lt = P["track_contact_len_m"]
    xw = [Lt / 2 - i * Lt / (n_w - 1) for i in range(n_w)]          # front -> rear, first/last at the contact ends (CAD)
    sx2 = sum(x * x for x in xw)
    W_side = m_tot * G / 2                                           # lateral CG on the centreline
    wl = [W_side / n_w + W_side * x_cg * x / sx2 for x in xw]        # rigid hull on equal-rate springs
    k_w = (k_wheel_fixed if k_wheel_fixed is not None      # variant: the baseline springs
           else P["susp_wheel_rate_n_per_mm"] * 1000)      # V5 SUSPENSION REDESIGN: published wheel rate kept (fixed)
    defl = [f / k_w for f in wl]
    pitch_rad = math.atan((defl[0] - defl[-1]) / (xw[0] - xw[-1]))  # + = nose down
    trib = Lt / n_w                                                  # contact length per wheel (mean = nominal GP)
    i_max = max(range(n_w), key=lambda i: wl[i])
    i_min = min(range(n_w), key=lambda i: wl[i])
    out["mass_distribution"] = dict(
        axis="x in m, + forward, origin at the capsule centre; lateral CG on the vehicle centreline (assumed)",
        items=[dict(item=k, mass_kg=round(m, 2), x_m=x, moment_kgm=round(m * x, 2)) for k, m, x in items],
        battery_split=dict(cells_under_floor=P["batt_cells_bays"][:2], cells_rear_bay=P["batt_cells_bays"][2],
                           rear_bay_fraction=round(f_rear, 4), x_under_floor_m=X["battery_under_floor"],
                           x_rear_bay_m=X["battery_rear_bay"]),
        motors_x_m=X["motors"],
        motors_basis="both motors at the drive sprockets, x = %s(L/2 + %.2f m): rear-drive sprockets ASSUMED"
                     % ("-" if P["drive_sprockets_at"] < 0 else "+", P["drive_sprocket_offset_m"]),
        mass_kg=round(m_tot, 1), moment_kgm=round(m_tot * x_cg, 2), x_cg_m=round(x_cg, 4),
        x_cg_pct_of_contact=round(100 * x_cg / Lt, 2),
        wheel_stations_m=[round(x, 4) for x in xw], wheel_pitch_m=round(Lt / (n_w - 1), 4),
        sum_x2_m2=round(sx2, 5),
        wheels_per_side=n_w, side_weight_n=round(W_side, 1),
        wheel_loads_n=[round(f, 1) for f in wl], wheel_loads_kg=[round(f / G, 1) for f in wl],
        front_wheel_load_n=round(wl[0], 1), rear_wheel_load_n=round(wl[-1], 1),
        mean_wheel_load_n=round(W_side / n_w, 1),
        max_wheel_load_n=round(wl[i_max], 1), max_wheel_load_kg=round(wl[i_max] / G, 1), max_wheel_station=i_max + 1,
        min_wheel_load_n=round(wl[i_min], 1), min_wheel_load_kg=round(wl[i_min] / G, 1), min_wheel_station=i_min + 1,
        max_over_mean=round(wl[i_max] / (W_side / n_w), 4),
        no_lift_off=bool(min(wl) > 0),
        wheel_load_basis="rigid hull on equal-rate springs: F_i = W/n + W x_cg x_i / sum x_j^2, W = weight per side",
        wheel_rate_n_per_mm=round(k_w / 1000, 2),
        static_deflections_mm=[round(d * 1000, 2) for d in defl],
        static_pitch_deg=round(math.degrees(pitch_rad), 3),
        static_pitch_basis="atan((delta_front - delta_rear) / (x_front - x_rear)), + = nose down",
        contact_length_per_wheel_m=round(trib, 4),
        peak_local_ground_pressure_kpa=round(wl[i_max] / (trib * P["track_width_m"]) / 1000, 2),
        min_local_ground_pressure_kpa=round(wl[i_min] / (trib * P["track_width_m"]) / 1000, 2),
        local_pressure_basis="APPROXIMATION: wheel load / (L/n x track width); L/n = contact length per wheel so that the "
                             "mean equals the nominal ground pressure (the road-wheel pitch L/(n-1) would put the mean "
                             "below it); MMP stays on the mean wheel load",
    )
    out["mass"] = dict(m_fixed_kg=round(m_fixed, 2), m_battery_kg=round(m_battery, 2), m_gross_exact_kg=round(m_gross, 2),
                       m_margin_exact_kg=round(m_gross - m_fixed - m_battery, 2),
                       m_mast_each_kg=m_mast_each, m_payload_kg=m_payload)

    # ---- electrical ----------------------------------------------------------
    v_max = P["batt_cells_series"] * P["cell_v_max"]
    v_min = P["batt_cells_series"] * P["cell_v_min"]
    # DC bus currents from SHAFT ratings: I = P_shaft / motor_inverter_eff / V
    i_peak = P_motor_peak * 1000 / P["motor_inverter_eff"] / v_min
    i_cont = P_motor_cont * 1000 / P["motor_inverter_eff"] / v_nom
    # ---- battery packaging check --------------------------------------------------
    bay_under_len = (P["cap_len"] + 2 * t_wall) - 0.400
    V_under_l = P["bay_under_n"] * P["bay_under_w_m"] * P["bay_under_h_m"] * bay_under_len * 1000
    V_front_l = P["bay_rear_l_m"] * P["bay_rear_w_m"] * P["bay_rear_h_m"] * 1000
    E_pack_wh = out["battery"]["pack_kwh"] * 1000
    out["battery_packaging"] = dict(
        under_floor_bays_l=round(V_under_l, 1), rear_bay_l=round(V_front_l, 1), total_l=round(V_under_l + V_front_l, 1),
        required_wh_per_l_under_floor_only=round(E_pack_wh / V_under_l),
        required_wh_per_l_with_rear_bay=round(E_pack_wh / (V_under_l + V_front_l)),
        assumed_min_pack_wh_per_l=P["pack_wh_per_l_min"],
        fits_under_floor_only=bool(E_pack_wh / V_under_l <= P["pack_wh_per_l_min"]),
        fits_with_rear_bay=bool(E_pack_wh / (V_under_l + V_front_l) <= P["pack_wh_per_l_min"]),
        cell_height_limit_mm_under_floor=round(P["bay_under_h_m"] * 1000 - 15),
        rear_bay_box=dict(armour="Armox 600T %g mm, rear (outboard) and top faces" % P["bay_rear_armour_mm"],
                           mild="S355 %g mm, bottom, capsule-side (front) face and sides" % P["bay_rear_mild_mm"],
                           fire_barrier="ceramic fibre %g mm on the capsule-facing (front) face, %g kg/m3 (ASSUMED)"
                                        % (P["bay_fire_barrier_mm"], P["fire_barrier_density"]),
                           armour_m2=round(bay["armour_m2"], 3), mild_m2=round(bay["mild_m2"], 3),
                           fire_barrier_m2=round(bay["fire_barrier_m2"], 3),
                           armour_kg=round(bay["armour_kg"], 2), mild_kg=round(bay["mild_kg"], 2),
                           fire_barrier_kg=round(bay["fire_barrier_kg"], 2), mass_kg=round(m_bay, 1),
                           basis="plate areas on the bay dimensions (mid-plane approximation)"),
        note="cells in the under-floor bays must lie flat (<= 105 mm stack incl. 15 mm enclosure)",
        volume_note="V5 SUSPENSION REDESIGN: the hull torsion springs are gone, so nothing crosses the under-floor bays; their "
                    "volume is back to the V4 value (the V5 CAD split them at the spring stations: 107.1 L under floor, 197.1 L "
                    "total, superseded)")
    # Battery energy headroom (coordinator): sized energy may grow until the fitted pack no longer meets the 3 % selection
    # margin; the next standard cell is checked against the bay volume. Equivalent gross growth from the governing branch
    # (linear in gross mass: dE/dm = c g d / eta / 3600 x factor / usable).
    E_lim = E_pack_wh / (1 + P["pack_margin_min"])
    head_wh = E_lim - E_sized
    if sz["E_req_full"] >= sz["E_req_silent"]:
        dE_dm = G * P["rolling_coeff_hard"] * 2 * P["evac_distance_km"] * 1000 / P["drivetrain_eff"] / 3600 \
            * P["full_mission_factor"] / P["battery_usable"]
    else:
        dE_dm = G * P["rolling_coeff_soft"] * 2 * P["silent_zone_km"] * 1000 / P["drivetrain_eff"] / 3600 \
            * (1 + P["mission_reserve"]) / P["battery_usable"]
    i_ah = P["cell_ah_options"].index(ah)
    nxt = P["cell_ah_options"][i_ah + 1] if i_ah + 1 < len(P["cell_ah_options"]) else None
    V_tot_l = V_under_l + V_front_l
    out["battery_packaging"]["energy_headroom"] = dict(
        pack_wh=round(E_pack_wh, 1), sized_wh=round(E_sized, 1), selection_margin_min=P["pack_margin_min"],
        sized_limit_wh=round(E_lim, 1), headroom_wh=round(head_wh, 1),
        governing_case=governing, dE_sized_per_kg_gross_wh=round(dE_dm, 4),
        gross_growth_headroom_kg=round(head_wh / dE_dm, 1),
        basis="headroom = pack / (1 + 3 %) - sized energy; equivalent gross growth = headroom / (dE_sized / d gross) of the "
              "governing branch (gross includes the 5 % margin)",
        next_cell_ah=nxt, next_pack_wh=(round(v_nom * nxt, 1) if nxt else None),
        next_pack_required_wh_per_l=(round(v_nom * nxt / V_tot_l, 1) if nxt else None),
        next_pack_fits_bays=(bool(v_nom * nxt / V_tot_l <= P["pack_wh_per_l_min"]) if nxt else None),
        statement="the sized energy may grow by %.0f Wh (about %.0f kg of gross growth) before the %g Ah pack loses its %g %% "
                  "selection margin; the next standard cell (%s Ah) would need %s Wh/L in the %.1f L of bays (lower bound %g Wh/L): %s"
                  % (head_wh, head_wh / dE_dm, ah, P["pack_margin_min"] * 100, nxt,
                     ("%.1f" % (v_nom * nxt / V_tot_l)) if nxt else "-", V_tot_l, P["pack_wh_per_l_min"],
                     ("fits" if nxt and v_nom * nxt / V_tot_l <= P["pack_wh_per_l_min"] else "does NOT fit")))

    out["electrical"] = dict(batt_v_nominal=round(v_nom, 1), batt_v_max=round(v_max, 1), batt_v_min=round(v_min, 1),
                             batt_ah=ah, batt_kwh_check=round(v_nom * ah / 1000, 2),
                             current_basis="shaft kW / motor_inverter_eff / V (peak at V_min, continuous at V_nom)",
                             dc_bus_peak_a=round(i_peak, 1), dc_bus_cont_a=round(i_cont, 1),
                             main_fuse_a=fuse_for(i_peak, P),
                             main_fuse_rule="smallest of fuse_std_a with I_n >= %.2f x I_peak" % P["fuse_factor"],
                             aux_bus_v=P["aux_bus_v"], aux_load_w=P["aux_load_w"],
                             aux_load_a=round(P["aux_load_w"] / P["aux_bus_v"], 2),
                             hotel_genset_on_w=P["hotel_genset_on_w"],
                             hotel_genset_on_a=round(P["hotel_genset_on_w"] / P["aux_bus_v"], 2))
    # ---- suspension ----------------------------------------------------------
    k_wheel = P["susp_wheel_rate_n_per_mm"] * 1000          # V5 SUSPENSION REDESIGN: fixed (published V5 final rate)
    fn_hull = math.sqrt(k_wheel * 2 * P["road_wheels_per_side"] / m_gross) / (2 * math.pi)
    k_iso = (2 * math.pi * P["litter_isolator_fn_hz"]) ** 2 * P["litter_sprung_mass_kg"] / 4
    out["suspension"] = dict(load_per_wheel_kg=round(m_gross / (2 * P["road_wheels_per_side"]), 1),
                             wheel_rate_n_per_mm=round(k_wheel / 1000, 2), hull_bounce_hz=round(fn_hull, 3),
                             wheel_rate_basis="published V5 final wheel rate kept as a fixed parameter (owner, SUSPENSION "
                                              "REDESIGN); was (W / 10) / 0.08 m",
                             mean_static_deflection_m=round(m_gross * G / (2 * P["road_wheels_per_side"]) / k_wheel, 4),
                             hull_bounce_basis="sqrt(k_wheel x 10 / gross) / 2 pi (unsprung mass not separated)",
                             litter_isolator_rate_each_n_per_mm=round(k_iso / 1000, 2),
                             litter_static_deflection_mm=round(P["litter_sprung_mass_kg"] * G / (4 * k_iso) * 1000, 2))
    out["params"] = P
    return out


def run_variant(P, base):
    """V5 sensitivity case: same vehicle, same springs (baseline wheel rate), genset mass/rating/position from params."""
    Pv = copy.deepcopy(P)
    Pv["gen_kw"] = P["variant_gen_kw"]
    Pv["gen_kg_per_kw"] = P["variant_m_gen"] / P["variant_gen_kw"]   # RE-BASELINE: derive() sets m_gen = kg/kW x kW -> 265 kg
    Pv["m_gen"] = P["variant_m_gen"]
    Pv["cg_x_m"]["genset"] = P["variant_gen_x_m"]
    # Packaging-limited pack: the variant's pack must cover its sized energy (margin >= 0 instead of the 3 % selection
    # margin); FM-SYS-009 (40 km generator-failure contingency) is then checked directly (V5 history: 86 Ah kept).
    Pv["pack_margin_min"] = 0.0
    k_base = base["suspension"]["wheel_rate_n_per_mm"] * 1000
    rv = run(Pv, k_wheel_fixed=k_base)
    pf, md, bt = rv["performance"], rv["mass_distribution"], rv["battery"]
    d_max = md["max_wheel_load_n"] / k_base
    return dict(
        name=P["variant_name"], m_gen_kg=Pv["m_gen"], gen_kw=Pv["gen_kw"], gen_x_m=Pv["cg_x_m"]["genset"],
        basis="same vehicle and same fitted springs as the baseline (wheel rate %.2f N/mm); battery by the same selection rule"
              % (k_base / 1000),
        gross_mass_kg=pf["gross_mass_kg"], gross_exact_kg=rv["mass"]["m_gross_exact_kg"],
        ground_pressure_kpa=pf["ground_pressure_kpa"], ground_pressure_margin_pct=pf["ground_pressure_margin_pct"],
        ground_pressure_le_limit=bool(pf["ground_pressure_kpa"] <= P["gp_max_kpa"]),
        x_cg_m=md["x_cg_m"], wheel_loads_n=md["wheel_loads_n"], wheel_loads_kg=md["wheel_loads_kg"],
        max_wheel_load_n=md["max_wheel_load_n"], max_wheel_load_kg=md["max_wheel_load_kg"],
        max_wheel_station=md["max_wheel_station"], min_wheel_load_n=md["min_wheel_load_n"], no_lift_off=md["no_lift_off"],
        static_pitch_deg=md["static_pitch_deg"], max_wheel_static_deflection_m=round(d_max, 4),
        peak_local_ground_pressure_kpa=md["peak_local_ground_pressure_kpa"], mmp_kpa=pf["mmp_kpa"],
        battery_cell_ah=bt["cell_ah"], battery_pack_kwh=bt["pack_kwh"], battery_sized_kwh=bt["sized_kwh"],
        battery_margin_pct=bt["margin_pct"], battery_mass_kg=bt["mass_kg"],
        pack_flips_vs_baseline=bool(bt["cell_ah"] != base["battery"]["cell_ah"]),
        battery_rule="packaging-limited: least fixed point with pack >= sized energy (margin >= 0) instead of the 3 % selection margin; "
                     "RE-BASELINE: the bays are sized for the baseline pack, so a larger variant cell would not fit them",
        battery_covers_sized=bool(bt["pack_kwh"] >= bt["sized_kwh"]),
        cruise_power_hard_kw=pf["cruise_power_hard_kw"], cruise_power_firm_field_kw=pf["cruise_power_firm_field_kw"],
        cruise_power_soft_kw=pf["cruise_power_soft_kw"], genset_net_to_traction_kw=pf["genset_net_to_traction_kw"],
        range_battery_hard_contingency_km=pf["range_battery_hard_contingency_km"],
        contingency_40km_met=pf["contingency_40km_met"], mud_speed_genset_only_kmh=pf["mud_speed_genset_only_kmh"],
        bom_genset_line_kg=next(b[1] for b in rv["bom"] if b[0].startswith("Generator")))


def firm_balance_w(P, r):
    """Genset firm-field balance at cruise speed with the cooling kit (same formula as electrical.py power_budget_w)."""
    return (P["gen_kw"] * 1000 * P["rectifier_eff"] - r["performance"]["cruise_power_firm_field_kw"] * 1000
            - P["hotel_genset_on_w"] / P["dcdc_eff"])


def _bay_need_l(P, r):
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    v_under = P["bay_under_n"] * P["bay_under_w_m"] * P["bay_under_h_m"] * ((P["cap_len"] + 2 * t_wall) - 0.400) * 1000
    return P["batt_cells_series"] * P["cell_v_nom"] * r["battery"]["cell_ah"] / P["pack_wh_per_l_min"] - v_under


def size(P, max_iter=40):
    """RE-BASELINE mass spiral: genset rating (genset_rule) and rear-bay length (bay_rule) re-sized from the run's own gross until
    neither changes (the battery cell is selected inside run() by its least fixed point). Returns (r, history)."""
    hist = []
    for it in range(max_iter):
        r = run(P)
        g_old, b_old = P["gen_kw"], P["bay_rear_l_m"]
        # genset: smallest step from gen_kw_from with the balance >= minimum at this gross (balance rises with gen_kw)
        k = 0
        while True:
            Pq = dict(P, gen_kw=round(P["gen_kw_from"] + k * P["gen_kw_step"], 3))
            bal = (Pq["gen_kw"] * 1000 * P["rectifier_eff"] - r["performance"]["cruise_power_firm_field_kw"] * 1000
                   - P["hotel_genset_on_w"] / P["dcdc_eff"])
            if bal >= P["gen_balance_firm_min_kw"] * 1000 - 1e-9:
                break
            k += 1
        g_new = Pq["gen_kw"]
        need = _bay_need_l(P, r)
        A_ = P["bay_rear_w_m"] * P["bay_rear_h_m"] * 1000
        j = 0
        while round(P["bay_rear_l_rule_from_m"] + j * P["bay_rear_l_rule_step_m"], 3) * A_ < need - 1e-9:
            j += 1
        b_new = round(P["bay_rear_l_rule_from_m"] + j * P["bay_rear_l_rule_step_m"], 3)
        hist.append(dict(iter=it + 1, gross_exact_kg=r["mass"]["m_gross_exact_kg"], gen_kw=g_old, cell_ah=r["battery"]["cell_ah"],
                         bay_rear_l_m=b_old, gen_kw_rule=g_new, bay_rule_m=b_new))
        if abs(g_new - g_old) < 1e-9 and abs(b_new - b_old) < 1e-9:
            return r, hist
        P["gen_kw"], P["bay_rear_l_m"] = g_new, b_new
    raise RuntimeError("mass spiral did not converge: %s" % hist[-3:])


def design_rule(P, verbose=False):
    """RE-BASELINE (owner task): lowest gross over the band-width grid (track_width_rule_from_m .. (oaw_max - inner gap) / 2 in
    0.01 m steps). At each width: contact length = the shortest 0.05 m step down from floor(1.80 C) meeting GP margin >= 8 % (FM-SYS-011
    15 kPa) and MMP <= 50 kPa (FM-SYS-012) with L/C <= 1.80, each step a full size() (genset, rear bay, cell re-sized; suspension and
    rails inputs HELD at the published values, as the V5 contact_length_rule). Returns the grid, the selection and the per-step data."""
    w_max = (P["cage_oaw_max_m"] - P["track_inner_gap_m"]) / 2
    grid = []
    n = 0
    while True:
        w = round(P["track_width_rule_from_m"] + n * P["track_width_rule_step_m"], 3)
        if w > w_max + 1e-9:
            break
        C = P["track_inner_gap_m"] + w
        L0 = round(math.floor(round(P["length_to_centres_max"] * C / P["contact_len_rule_step_m"], 6)) * P["contact_len_rule_step_m"], 3)
        steps, best = [], None
        m = 0
        while True:
            L = round(L0 - m * P["contact_len_rule_step_m"], 3)
            Pq = copy.deepcopy(P)
            Pq["track_width_m"], Pq["track_contact_len_m"] = w, L
            try:
                rq, _ = size(Pq)
            except ValueError as ex:                       # no cell large enough
                steps.append(dict(contact_len_m=L, meets=False, note=str(ex)))
                break
            pf = rq["performance"]
            gp = pf["gross_weight_kn"] / (2 * L * w)
            mg = (P["gp_max_kpa"] - gp) / P["gp_max_kpa"]
            ok = bool(mg >= P["gp_margin_target"] and pf["mmp_kpa_exact"] <= P["mmp_max_kpa"] and L / C <= P["length_to_centres_max"] + 1e-9)
            steps.append(dict(contact_len_m=L, gross_exact_kg=rq["mass"]["m_gross_exact_kg"], gp_kpa=round(gp, 3), gp_margin_pct=round(100 * mg, 2),
                              mmp_kpa=round(pf["mmp_kpa_exact"], 2), L_over_C=round(L / C, 3), gen_kw=Pq["gen_kw"], bay_rear_l_m=Pq["bay_rear_l_m"],
                              cell_ah=rq["battery"]["cell_ah"], meets=ok))
            if not ok:
                break
            best = steps[-1]
            m += 1
        grid.append(dict(track_width_m=w, track_centres_m=round(C, 3), L_start_m=L0, steps=steps, selected=best))
        if verbose:
            print(w, best)
        n += 1
    feas = [g for g in grid if g["selected"]]
    sel = min(feas, key=lambda g: (round(g["selected"]["gross_exact_kg"], 6), g["track_width_m"])) if feas else None
    return dict(grid=grid, selected=sel, w_max_m=round(w_max, 4),
                basis="each width: contact length from floor(1.80 C, 0.05 m) down in 0.05 m steps to the shortest meeting GP margin >= "
                      "8 %, MMP <= 50 kPa, L/C <= 1.80; each step a full size() (mass spiral: genset, rear bay, cell); selection = lowest "
                      "gross (ties: narrower); suspension, rails and sprocket raise held at the published (structural.py-sized) values")


def wheel_rate_rule(P, base, variant):
    """RE-BASELINE: wheel rate = max(baseline, variant) peak static wheel load / (travel - bump), rounded UP to 0.01 N/mm."""
    f = max(base["mass_distribution"]["max_wheel_load_n"], variant["max_wheel_load_n"])
    k = math.ceil(round(f / ((P["susp_travel_m"] - P["susp_bump_m"]) * 1000) * 100, 6)) / 100
    return dict(peak_static_wheel_n=f, wheel_rate_n_per_mm=k, peak_static_deflection_m=round(f / (k * 1000), 5),
                travel_m=round(f / (k * 1000) + P["susp_bump_m"], 5),
                basis="k_w = max(F_peak baseline, F_peak variant) / (%.2f - %.2f m), rounded up to 0.01 N/mm"
                      % (P["susp_travel_m"], P["susp_bump_m"]))


def wheel_end_checks(P, base, variant):
    """RE-BASELINE wheel end: press-on tyre capacity, SKF 32009 X pair (static at 3 g, L10 life), 45 mm spindle bending at 3 g."""
    rw = road_wheel(P)
    F_st = max(base["mass_distribution"]["max_wheel_load_n"], variant["max_wheel_load_n"])
    F3 = 3.0 * F_st
    b = P["wheel_w_mm"]
    s_brg = b - P["brg_T_mm"]                                   # bearing spread: centres of two bearings at the hub faces
    r_roll = rw["D_bare_mm"] / 2
    def brg(Fv, frac):
        Fa = frac * Fv
        Fr = Fv / 2 + Fa * r_roll / s_brg                       # lateral force at the tyre contact -> radial couple
        return Fr, Fa
    Fr3, Fa3 = brg(F3, P["brg_lat_frac_3g"])
    P0 = max(Fr3, 0.5 * Fr3 + P["brg_Y0"] * Fa3)
    s0 = P["brg_C0_kn"] * 1000 / P0
    Frr, Far = brg(F_st, P["brg_lat_frac_run"])
    Pd = Frr if Far / Frr <= P["brg_e"] else 0.4 * Frr + P["brg_Y"] * Far
    L10_rev = (P["brg_C_kn"] * 1000 / Pd) ** (10.0 / 3.0) * 1e6
    L10_km = L10_rev * math.pi * rw["D_bare_mm"] / 1e6
    # spindle: cantilever from the arm outer face (arm plane + arm OD / 2) to the wheel centre plane
    arm_od = P["susp_arm_od_mm"]
    lever = P["susp_wheel_y0_mm"] + b / 2 - (P["susp_arm_y_mm"] + arm_od / 2)
    Wsp = math.pi * P["spindle_d_mm"] ** 3 / 32
    sig = F3 * lever / Wsp
    allow = 0.8 * P["spindle_fy_mpa"] / 1.5
    cap_n = rw["capacity_kg"] * G
    return dict(peak_static_wheel_n=round(F_st, 1), design_3g_n=round(F3, 1),
                tyre=dict(capacity_kg=round(rw["capacity_kg"], 1), capacity_kmh=rw["capacity_kmh"], load_kg=round(F_st / G, 1),
                          util=round(F_st / cap_n, 4), ok=bool(F_st <= cap_n),
                          note="catalogue rolling capacity vs peak static wheel load; the 3 g case is a shock load the tyre rating does "
                               "not cover (not checked)"),
                bearings=dict(name=P["brg_name"], C_kn=P["brg_C_kn"], C0_kn=P["brg_C0_kn"], spread_mm=s_brg,
                              Fr_3g_n=round(Fr3, 1), Fa_3g_n=round(Fa3, 1), P0_3g_n=round(P0, 1), s0=round(s0, 3),
                              s0_min=P["brg_s0_min"], s0_ok=bool(s0 >= P["brg_s0_min"]),
                              Fr_run_n=round(Frr, 1), Fa_run_n=round(Far, 1), P_run_n=round(Pd, 1), L10_km=round(L10_km),
                              L10_min_km=P["brg_life_min_km"], life_ok=bool(L10_km >= P["brg_life_min_km"]),
                              basis="two bearings at the hub faces (spread = wheel width - T); vertical load shared equally, lateral force "
                                    "(ASSUMED %.2f x vertical at 3 g, %.2f running) at the tyre contact radius gives a radial couple over the "
                                    "spread; P0 = max(Fr, 0.5 Fr + Y0 Fa); P = Fr (Fa/Fr <= e) else 0.4 Fr + Y Fa; L10 = (C/P)^(10/3) "
                                    "x 10^6 rev x pi D; e, Y, Y0 ASSUMED" % (P["brg_lat_frac_3g"], P["brg_lat_frac_run"])),
                spindle=dict(d_mm=P["spindle_d_mm"], lever_mm=round(lever, 1), sigma_mpa=round(sig, 1), allow_mpa=round(allow, 1),
                             util=round(sig / allow, 4), ok=bool(sig <= allow),
                             basis="42CrMo4 QT fy 650 MPa (APPROX); cantilever from the arm outer face to the wheel centre plane, "
                                   "M = 3 g peak wheel x lever, sigma = M / (pi d^3 / 32) <= 0.8 x fy / 1.5"),
                ok=bool(F_st <= cap_n and s0 >= P["brg_s0_min"] and L10_km >= P["brg_life_min_km"] and sig <= allow))


def published_checks(P, r):
    """RE-BASELINE rule asserts on the published parameters (each value must be what its rule gives)."""
    out = {}
    # mass spiral: the published genset rating and rear-bay length are the fixed point of size()
    Pq = copy.deepcopy(P)
    rq, hist = size(Pq)
    assert abs(Pq["gen_kw"] - P["gen_kw"]) < 1e-9 and abs(Pq["bay_rear_l_m"] - P["bay_rear_l_m"]) < 1e-9, \
        "published gen_kw %.1f / bay_rear_l_m %.2f are not the mass-spiral fixed point %.1f / %.2f" % (P["gen_kw"], P["bay_rear_l_m"],
                                                                                                   Pq["gen_kw"], Pq["bay_rear_l_m"])
    out["mass_spiral"] = dict(history=hist, converged=True, iterations=len(hist),
                              basis="size(): run -> genset_rule and bay_rule from the run's gross -> repeat until neither changes; the "
                                    "battery cell is the least fixed point inside run()")
    bal = firm_balance_w(P, r)
    bal_lo = (round(P["gen_kw"] - P["gen_kw_step"], 3) * 1000 * P["rectifier_eff"] - r["performance"]["cruise_power_firm_field_kw"] * 1000
              - P["hotel_genset_on_w"] / P["dcdc_eff"])
    assert bal >= P["gen_balance_firm_min_kw"] * 1000 - 1e-9 and (P["gen_kw"] <= P["gen_kw_from"] + 1e-9 or bal_lo < P["gen_balance_firm_min_kw"] * 1000)
    out["genset_rule"] = dict(gen_kw=P["gen_kw"], m_gen_kg=P["m_gen"], kg_per_kw=P["gen_kg_per_kw"], firm_balance_w=round(bal, 1),
                              firm_balance_one_step_lower_w=round(bal_lo, 1), min_w=P["gen_balance_firm_min_kw"] * 1000,
                              cruise_speed_kmh=P["cruise_speed_kmh"], speed_change=None,
                              basis="smallest %.1f kW step from %.1f kW with the firm-field balance incl. the cooling kit >= %.0f W at "
                                    "%.0f km/h; m_gen = %.1f kg/kW x gen_kw (ASSUMED, anchored on the ASSUMED 20 kW / 190 kg set)"
                                    % (P["gen_kw_step"], P["gen_kw_from"], P["gen_balance_firm_min_kw"] * 1000, P["cruise_speed_kmh"],
                                       P["gen_kg_per_kw"]))
    need = _bay_need_l(P, r)
    A_ = P["bay_rear_w_m"] * P["bay_rear_h_m"] * 1000
    assert P["bay_rear_l_m"] * A_ >= need - 1e-9 and (P["bay_rear_l_m"] <= P["bay_rear_l_rule_from_m"] + 1e-9
                                                      or (P["bay_rear_l_m"] - P["bay_rear_l_rule_step_m"]) * A_ < need)
    rbg = rear_bay_geometry(P)
    out["bay_rule"] = dict(bay_rear_l_m=P["bay_rear_l_m"], required_rear_l=round(need, 2), rear_l=round(P["bay_rear_l_m"] * A_, 2),
                           added_l_vs_v5=round((P["bay_rear_l_m"] - 0.40) * A_, 2), x_front_m=round(rbg["x_front_m"], 4),
                           x_rear_m=round(rbg["x_rear_m"], 4), track_end_x_m=round(-(P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2), 4),
                           inside_track_end=bool(-rbg["x_rear_m"] <= P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2 + 1e-9),
                           basis="smallest 0.01 m step from 0.40 m with pack Wh / %g Wh/L <= under-floor + rear bay litres; the bay grows "
                                 "rearwards only (CAD: width between the rear tow eyes, bottom at the ground clearance, lid under the "
                                 "gate / door sill)" % P["pack_wh_per_l_min"])
    assert r["battery_packaging"]["fits_with_rear_bay"], "pack does not fit the bays"
    dr = design_rule(P)
    assert dr["selected"] is not None, "no band width / contact length meets GP margin, MMP and L/C"
    assert abs(dr["selected"]["track_width_m"] - P["track_width_m"]) < 1e-9 and \
        abs(dr["selected"]["selected"]["contact_len_m"] - P["track_contact_len_m"]) < 1e-9, \
        "published w %.2f / L %.2f are not the design-rule selection %.2f / %.2f" % (P["track_width_m"], P["track_contact_len_m"],
                                                                                    dr["selected"]["track_width_m"], dr["selected"]["selected"]["contact_len_m"])
    out["design_rule"] = dr
    return out


if __name__ == "__main__":
    r = run(P)
    r["variants"] = {P["variant_name"]: run_variant(P, r)}
    VR_ = r["variants"][P["variant_name"]]
    r.update(published_checks(P, r))
    wr = wheel_rate_rule(P, r, VR_)
    assert abs(wr["wheel_rate_n_per_mm"] - P["susp_wheel_rate_n_per_mm"]) < 1e-9, \
        "susp_wheel_rate_n_per_mm %.2f is not the 0.25 m travel rule value %.2f" % (P["susp_wheel_rate_n_per_mm"], wr["wheel_rate_n_per_mm"])
    r["wheel_rate_rule"] = wr
    r["wheel_end"] = wheel_end_checks(P, r, VR_)
    assert r["wheel_end"]["ok"], "wheel end check fails: %s" % r["wheel_end"]
    r["params"] = P
    with open("spec.json", "w") as f:
        json.dump(r, f, indent=2)
    with open("bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Mass_kg", "Rating", "Note"])
        for row in r["bom"]:
            w.writerow(row)
        w.writerow(["GROSS", r["performance"]["gross_mass_kg"], "", ""])

    c, b, p, v, e, lt = r["capsule"], r["battery"], r["performance"], r["vehicle"], r["electrical"], r["litters"]
    print(f"Capsule ext {c['external_m']} m, armour {c['m_armour_total']} kg, stiffeners {c['m_stiffeners']} kg "
          f"(walls {c['wall_areal_kg_m2']} kg/m2, roof {c['roof_areal_kg_m2']} kg/m2)")
    print(f"Litters: beds {lt['lower_bed_mm']}/{lt['upper_bed_mm']} mm, clear {lt['clear_above_lower_mm']}/"
          f"{lt['clear_above_upper_mm']} mm (>= {lt['clear_required_mm']})")
    print(f"Cage {r['cage']['mass_kg']} kg, envelope {r['cage']['envelope_m']}")
    print(f"Battery sized {b['sized_kwh']} kWh ({b['governing_case']}), pack {b['cells_series']}s {b['cell_ah']:g} Ah = "
          f"{b['pack_kwh']} kWh, margin {b['margin_pct']} %, {b['mass_kg']} kg")
    print(f"Gross {p['gross_mass_kg']} kg, {p['load_per_track_kg']} kg/track, GP {p['ground_pressure_kpa']} kPa, "
          f"MMP {p['mmp_kpa']} kPa ({p['mmp_band']})")
    print(f"Cruise DC power hard/firm/mud {p['cruise_power_hard_kw']}/{p['cruise_power_firm_field_kw']}/"
          f"{p['cruise_power_soft_kw']} kW, grade {p['grade_power_kw']} kW DC / {p['grade_power_shaft_kw']} kW shaft "
          f"vs {p['motor_peak_kw']} kW shaft peak (ok={p['grade_ok']})")
    print(f"Gen net {p['genset_net_to_traction_kw']} kW sustains cruise: hard={p['gen_sustains_cruise_hard']} "
          f"firm={p['gen_sustains_cruise_firm_field']} mud={p['gen_sustains_cruise_soft']}")
    print(f"Range battery hard/firm/mud {p['range_battery_hard_km']}/{p['range_battery_firm_field_km']}/"
          f"{p['range_battery_soft_km']} km, generator {p['range_generator_hard_km']} km, "
          f"combined hard {p['range_combined_hard_km']} km")
    print(f"Bus peak {e['dc_bus_peak_a']} A, cont {e['dc_bus_cont_a']} A, main fuse {e['main_fuse_a']} A, hotel {e['aux_load_w']} W")
    print(f"Vehicle {v['overall_len_m']} x {v['overall_wid_m']} x {v['overall_hgt_m']} m, hull roof {v['hull_roof_m']} m")
    vr = r["variants"][P["variant_name"]]
    print(f"GP margin {p['ground_pressure_margin_pct']} % (target {p['ground_pressure_margin_target_pct']} %, met={p['ground_pressure_target_met']}, "
          f"headroom {p['ground_pressure_mass_headroom_to_target_kg']} kg); chassis {r['chassis']['total_kg']} kg, "
          f"front module {r['front_module_mass']['total_kg']} kg")
    print(f"Variant {vr['name']}: gross {vr['gross_mass_kg']} kg, GP {vr['ground_pressure_kpa']} kPa, x_cg {vr['x_cg_m']} m, "
          f"peak wheel {vr['max_wheel_load_kg']} kg, pack {vr['battery_cell_ah']} Ah (flip={vr['pack_flips_vs_baseline']})")
