#!/usr/bin/env python3
"""
Fischer26MEDEVAC V5 casevac UGV
RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
INVENTOR AND DESIGNER: Jan Fischer.
All rights in this document, in the vehicle design it describes and in the software of this package belong to
Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

build_cad.py - parametric CAD generator (cadquery 2.8 + ezdxf), V5.
All dimensions in mm. Reads ../model/spec.json, structural.json, electrical.json and mast.json; the only hard-coded
values are the modelling conventions listed in README.md ("CAD conventions").

Coordinate system: X forward, Y left, Z up, origin at ground level under the capsule centre.
Right-handed (X x Y = Z).

Outputs (relative to cad/):
  step/capsule_shell.step        welded armour cell (Armox 600T plates, door leaves, 4 shear pads)
  step/capsule_stiffeners.step   S355 stiffeners outside the armour: right-wall T, hatch sill/head angles (L),
                                 hatch-frame vertical angles, 7 roof T's, front end-wall T
  step/liner_panels.step         10 mm UHMWPE liner panels
  step/cage.step                 aluminium slat cage (side 600 / roof 500 / end 400 standoff), framed roof opening,
                                 rear loading gate CLOSED with the fibre roller fairlead in its top rail
  step/cage_gate_open.step       the rear loading gate alone (with the fibre fairlead), swung open about its hinge line
  step/floor_pan.step            6 mm S355 V floor pan, under-floor battery bay envelopes (full length), rear tow-eye lug
                                 on the hull rear end plate
  step/front_module.step         front module ahead of the cage: deck, rails with end caps and the front tow-eye lugs at
                                 the rail tips, adapter flats, genset envelope (incl. skid), guard, winch cradle, winch,
                                 fairlead, exhaust; cooling kit and fuel tank inside the cage front standoff; FPV net
                                 cover envelope (slit at the tow-eye caps)
  step/rear_module.step          rear battery bay box (plates) + fire barrier; fibre bobbin on the roof stiffeners
                                 (rear), fibre guide tube; cell ventilation intake duct stub
  step/suspension.step           track-module suspension at ride (structural.json chassis.suspension): frame beams,
                                 per station trailing arm, pivot (pin, bushings, boss, clevis plate), coil-over (eyes,
                                 seats, damper, helical spring), upper bracket, spindle, road wheel; 5 stations per side
  step/suspension_bump.step      the same with every wheel at the bump stop, plus the track bands for that position
  step/suspension_rebound.step   the same with every wheel at full rebound, plus the track bands for that position
  step/chassis_envelope.step     track bands at ride, sprocket (rear) and idler (front)
  step/mast_stub.step            500 mm stub post: base flange, tube, top plate (stays on the vehicle)
  step/mast_stowed.step          mast kit stowed (tilt base, nested tube stack, gimbal ball), tilted down aft
  step/mast_raised.step          mast kit raised, 0.2 m gimbal ball at the tip
  step/assembly.step             everything above except mast_raised and cage_gate_open (gate closed, mast stowed)
  dxf/<PLATE_ID>.dxf             1:1 flat cut geometry per plate
  plate_schedule.csv             plate schedule + reconciliation (also printed)
  assembly_iso.svg / .png        isometric hidden-line render
"""
import csv
import fnmatch
import glob
import json
import math
import os
import re
import sys

import cadquery as cq
import ezdxf

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "..", "model")
STEP_DIR = os.path.join(HERE, "step")
DXF_DIR = os.path.join(HERE, "dxf")
os.makedirs(STEP_DIR, exist_ok=True)
os.makedirs(DXF_DIR, exist_ok=True)

REV = "V5"
RIGHTS_LINE = ("Fischer26MEDEVAC %s - rights owner Fischer Ventures EOOD (Bulgaria) - inventor Jan Fischer - "
               "proprietary, all rights reserved" % REV)

S = json.load(open(os.path.join(MODEL, "spec.json")))
ST = json.load(open(os.path.join(MODEL, "structural.json")))
MJ = json.load(open(os.path.join(MODEL, "mast.json")))
EJ = json.load(open(os.path.join(MODEL, "electrical.json")))
P, V, C, K = S["params"], S["vehicle"], S["capsule"], S["cage"]
BP = S["battery_packaging"]
SC = ST["capsule"]
FMJ = ST["front_module"]
SU = ST["chassis"]["suspension"]
mm = lambda m: round(m * 1000.0, 3)

# ---------------------------------------------------------------------------
# Parameters from the model
# ---------------------------------------------------------------------------
CAP_LI, CAP_WI, CAP_HI = mm(P["cap_len"]), mm(P["cap_wid"]), mm(P["cap_hgt"])   # 2500 x 900 x 1000 internal
T_WALL = P["wall_steel_mm"]            # 6
T_ROOF = P["roof_steel_mm"]            # 8
T_LINER = P["liner_mm"]                # 10
RHO_STEEL = P["steel_density"]         # 7850 kg/m3
RHO_UHMWPE = 980.0                     # kg/m3
RHO_AL = MJ["assumptions"]["rho_al"]   # 2700 kg/m3 (mast.json)
RHO_FIRE = P["fire_barrier_density"]   # 320 kg/m3 ceramic fibre (ASSUMED in calc.py)
CAP_L_EXT, CAP_W_EXT, CAP_H_EXT = [mm(x) for x in C["external_m"]]   # 2562 x 962 x 1062 reference envelope
STD_SIDE, STD_ROOF, STD_END = (mm(K["standoff_m"][k]) for k in ("side", "roof", "end"))   # 600 / 500 / 400
CAGE_L, CAGE_W, CAGE_H = [mm(x) for x in K["envelope_m"]]            # 3362 x 2162 x 1562
PITCH = P["cage_bar_pitch_mm"]         # 60
GC = mm(P["ground_clearance_m"])       # 500
TRK_L = mm(P["track_contact_len_m"])   # 2550
TRK_W = mm(P["track_width_m"])         # 430
TRK_C = mm(P["track_centres_m"])       # 1500
OAL, OAW, OAH = mm(V["overall_len_m"]), mm(V["overall_wid_m"]), mm(V["overall_hgt_m"])
OVERHANG = mm(P["overhang_m"])         # 905 = total length beyond the cage (front module 630 + rear track end 275)
HATCH_W, HATCH_H = mm(P["side_hatch_w_m"]), mm(P["side_hatch_h_m"])   # 900 x 650
STATIONS = SU["stations"]              # 5 stations, x from +1300 to -1300 (structural.json chassis.suspension.stations)
WHEEL_STATIONS = [mm(st["wheel_centre_xz_m"][0]) for st in STATIONS]
# stiffeners (structural.json capsule.*_stiffener)
SWS = SC["side_wall_stiffener"]
SIDE_WEB = (SWS["spec"]["web_h_mm"], SWS["spec"]["web_t_mm"])               # 130 x 6
SIDE_FLG = (SWS["spec"]["out_flange_w_mm"], SWS["spec"]["out_flange_t_mm"])   # 70 x 8
SIDE_R_Z = [mm(z) for z in SWS["layout"]["right_wall_z_m"]]                   # [500]
SIDE_L_Z = [mm(z) for z in SWS["layout"]["left_wall_z_m"]]                    # [175, 825]
RFS = SC["roof_stiffener"]
ROOF_N, ROOF_PITCH = RFS["n"], mm(RFS["pitch_m"])                            # 7 @ 312.5
ROOF_WEB, ROOF_FLG = tuple(RFS["web_mm"]), tuple(RFS["outer_flange_mm"])     # 60 x 4, 40 x 4
FES = SC["front_end_wall_stiffener"]
FRONT_N, FRONT_Z = FES["n"], mm(FES["z_m"])                                  # 1 @ 500
FRONT_WEB, FRONT_FLG = tuple(FES["web_mm"]), tuple(FES["outer_flange_mm"])   # 60 x 4, 30 x 4
# rear battery bay (spec.params bay_rear_* / battery_packaging.rear_bay_box)
BAY_R_L, BAY_R_W, BAY_R_H = mm(P["bay_rear_l_m"]), mm(P["bay_rear_w_m"]), mm(P["bay_rear_h_m"])   # 400 x 900 x 250
BAY_T_ARM, BAY_T_MILD, BAY_T_FIRE = P["bay_rear_armour_mm"], P["bay_rear_mild_mm"], P["bay_fire_barrier_mm"]  # 6 / 3 / 10
PACK_WH = S["battery"]["pack_kwh"] * 1000.0                                   # 29720 Wh
# mast (mast.json)
MA, MG = MJ["assumptions"], MJ["geometry"]
STUB_L = mm(MA["stub_m"])                         # 500
STUB_OD, STUB_WALL = mm(MA["stub_od_m"]), mm(MA["stub_wall_m"])   # 100 x 3
MAST_SECTIONS = [(od, t) for od, t in MJ["tube_stack"]["sections_od_wall_mm"]]   # 100x3 .. 60x4
MAST_SEC_L = mm(MJ["tube_stack"]["section_len_m"])   # 1200
SENSOR_H = mm(MG["sensor_height_m"])                 # 6262 above ground (gimbal centre)
# front module (structural.json front_module, spec.params fm_* / genset_* / fuel_tank_*)
FMG = FMJ["geometry"]
WCR = FMJ["winch_cradle"]
X_FAIRLEAD_MODEL = mm(FMJ["fairlead"]["x_m"])                               # 2261
Z_FAIRLEAD = mm(FMJ["fairlead"]["z_m"])                                     # 706 rope line at the fairlead
X_RAIL_TIP_MODEL = mm(FMG["x_rail_tip_m"])                                  # 2236
FM_DECK_T = P["fm_deck_t_mm"]                                               # 6 mm 6082-T6
FM_DECK_W = mm(P["fm_deck_w_m"])                                            # 1060
FM_DECK_L_MODEL = mm(P["fm_deck_l_m"])                                      # 1000
GUARD_SEC = {k: (v[2], v[3]) for k, v in P["fm_guard"].items()}             # SHS a x t per member
GUARD_LEN_MODEL = {k: mm(v[1]) for k, v in P["fm_guard"].items()}
GEN_W, GEN_L, GEN_H = [mm(x) for x in P["genset_envelope_m"]]               # 870 (Y) x 540 (X) x 675 (Z) incl. skid
GEN_X_MODEL = mm(P["cg_x_m"]["genset"])                                     # 1980
ADAPT = tuple(P["genset_adapter_bar_mm"])                                   # 1000 (Y) x 25 (X) x 20 (Z)
ADAPT_DX = mm(P["genset_adapter_bar_dx_m"])                                 # 220 from the genset centre
CR_CH = tuple(WCR["channel_mm"])                                            # 80 (h) x 40 (b) x 8 (t)
CR_TOP = tuple(WCR["top_plate_mm"])                                         # 170 (X) x 5
CR_X = mm(WCR["x_m"])                                                       # 2050
CR_FEET_SX = mm(WCR["rules"]["feet_sx_m"])                                  # 130 between the foot rows
CR_END_T = WCR["rules"]["end_plate_t_mm"]                                   # 8
CR_END_H = mm(WCR["rules"]["end_plate_above_deck_m"])                       # 165
CR_H = WCR["cradle_height_above_deck_top_mm"]                               # 85
TANK_Y, TANK_X, TANK_Z = [mm(x) for x in S["fuel_tank"]["envelope_m"]]      # 500 (Y) x 300 (X) x 200 (Z), ASSUMED
TANK_X_MODEL = mm(S["fuel_tank"]["x_m"])                                    # 1700
EXH_MODEL = [mm(x) for x in EJ["exhaust_intake"]["exhaust_xyz_m"]]          # (2200, 500, 1300)
INT_MODEL = [mm(x) for x in EJ["exhaust_intake"]["intake_xyz_m"]]           # (-1200, 0, 1750)
EXH_INT_MIN = mm(EJ["exhaust_intake"]["min_m"])                             # 3000
TOW = ST["chassis"]["mobility"]["tow_eyes"]["lug"]
TOW_T, TOW_D0, TOW_B, TOW_R = TOW["plate_t_mm"], TOW["hole_d0_mm"], TOW["lug_width_mm"], TOW["outer_radius_mm"]   # 10 / 24 / 64 / 42
FIB = EJ["fibre"]
FIB_ROLLER_R = FIB["fairlead_roller_r_mm"]                                  # 40
FIB_BEND_R = FIB["guide_tube_bend_r_mm"]                                    # 50
FIB_X_MODEL = mm(EJ["assumptions"]["spool_x_m"])                            # -1060
SPOOL_R = mm(EJ["assumptions"]["spool_outer_r_m"])                          # 180

# ---------------------------------------------------------------------------
# CAD conventions (documented in README.md section 6, not in the model)
# ---------------------------------------------------------------------------
FLOORPAN = mm(P["floor_pan_m"])   # 200
WHEEL_R = mm(P["road_wheel_dia_m"]) / 2   # 220
SPROCKET_RAISE = mm(P["sprocket_raise_m"])   # 210: sprocket and idler centres raised above the road-wheel centres
RAMP_SILL = mm(P["rear_door_sill_m"])   # 80
DOOR_CLEAR_H = mm(P["rear_door_h_m"])   # 650
# Rear end-wall header: the model's header field is internal height - sill - clear door height (0.27 m,
# structural.json panel 'rear end wall 6 mm, header field above the door'). The steel header strip is cut to
# that height and the steel door aperture takes the rest of the 1020 mm steel inner height.
RAMP_HEAD_MODEL = CAP_HI - RAMP_SILL - DOOR_CLEAR_H   # 270
HATCH_FROM_FRONT = 600  # hatch leading edge from capsule reference front face (drawings plan)
LINER_CLEAR = 15
DOOR_CLEAR = 5
PAD = (120, 120, 20)
PAD_FROM_END = 400
PAD_BAY_CLEAR = 10      # owner rule: shear pads clear the under-floor bays by >= 10 mm (pad Y rounded up to 5 mm)
TUBE, TUBE_T = 40, 3    # cage frame SHS 40x40x3 (structural.json cage.frame)
BAR_D, BAR_T = 30, 5    # cage slat 30x5 (structural.json cage.slat)
PAN_T = 6               # V pan / hull wall plate (CAD convention, unchanged since V4)
# V pan side strip drop: 80 mm (V5 CAD). It was raised from 60 for the torsion-spring tubes, which are gone. CAD RE-BASELINE:
# it is still needed: the rear tow-eye lugs (74 wide, Z 623..697 at |Y| 505..515) sit on the pentagon end plate, whose depth
# at |Y| 515 is 700 - (500 + 515 x (200 - drop) / PAN_HW); >= 74 needs drop >= 75 mm (60 gives 62.7). Model calc.py
# pan_side_drop_m is the same value.
PAN_SIDE_DROP = 80
TRACK_BAND_T = mm(P["track_band_t_m"])   # 40: band thickness (envelope); wheels, sprocket and idler r = WHEEL_R - 40
BAY_W, BAY_H = mm(P["bay_under_w_m"]), mm(P["bay_under_h_m"])   # 240 x 120 under-floor bays (spec params)
# V5 final model: front module 630 ahead of the cage, rear track end 275 behind it (spec.params front_module_len_m,
# rear_overhang_m; overhang_m = their sum)
FRONT_AHEAD_MODEL = mm(P["front_module_len_m"])        # 630
REAR_OVERHANG = mm(P["rear_overhang_m"])               # 275
if abs(FRONT_AHEAD_MODEL + REAR_OVERHANG - OVERHANG) > 0.5:
    raise SystemExit("spec overhang_m != front_module_len_m + rear_overhang_m")
FM_GAP = 10             # clear gap genset <-> cage slats and genset <-> guard front frame (CAD convention)
NET_T = 5               # FPV net cover envelope thickness (envelope only, ASSUMED)
FM_RAIL = tuple(FMJ["rails"]["section_mm"])   # S355 RHS 60 (Y) x 190 (Z) x 4 module rails (structural.json front_module.rails)
FM_RAIL_Y = mm(FMG["rail_y_centre_m"]) - FM_RAIL[0] / 2   # 440 inner face of each rail (RE-BASELINE RHS 80x190x4: outer face 520)
GEN_NAME = "GENSET_%dKW" % round(P["gen_kw"])
# winch: low-profile 2 t, ATV-class 4500 lb size, ASSUMED envelope (no unit selected); drum across Y, on the cradle
WINCH_L, WINCH_W = 125, 360
WINCH_H = mm(WCR["rules"]["winch_h_m"])                  # 115 (structural.json winch_cradle.rules.winch_h_m)
FAIRLEAD_L, FAIRLEAD_W, FAIRLEAD_H = 40, 250, 140   # roller fairlead envelope in the guard face (ASSUMED)
COOL_L, COOL_W, COOL_H = 340, 250, 250     # cooling-kit envelope, ASSUMED (no unit selected; 14 kg, 600 W el.)
TIGHT = 25              # V5 coordinator rule: tight clearances >= 25 mm
EXH_OD, EXH_T = 50, 2   # exhaust pipe (ASSUMED)
INT_OD, INT_T, INT_H = 100, 2, 100   # cell ventilation intake duct stub (ASSUMED)
FIB_TUBE_OD, FIB_TUBE_T = 16, 2      # fibre guide tube (ASSUMED)
FIB_EYELET = 10                      # bobbin top to the start of the guide-tube bend
FIB_ROLLER_L, FIB_CHEEK_T = 30, 5    # fairlead roller length and its two cheek plates (ASSUMED)
# RE-BASELINE: rear lug hole at the model's eccentricity e = lug outer radius from the plate face (structural.json
# tow_eyes.lug weld check, e = outer_radius_mm; V5 CAD used 70 mm, which the weld check did not cover)
TOW_HOLE_FROM_PLATE = TOW_R          # 47
TOW_CAP_T = ST["front_module"]["tow_eye_rails"]["end_cap_t_mm"]          # 12 mm end cap on each rail tip
X_TOW_F = mm(ST["front_module"]["tow_eye_rails"]["x_eye_m"])            # 2355 front tow-eye hole (model)
Z_TOW_F = mm(FMG["rail_z_centroid_m"])                                  # 601 lug plate mid-plane at the rail centroid
TOW_CAP_W = max(TOW_B, FM_RAIL[0])  # cap width: at least the lug width (74) and the rail width (80)
TOW_SLIT = 10                       # FPV net slit around the cap: 10 mm clear
# fibre bobbin: stationary, axis vertical, on the flanges of the two rearmost roof stiffeners (V5: 7 stiffeners leave
# no gap wide enough on the roof plate); in Y at the gate slat gap used by the roller fairlead
SPOOL_H = 300
# rear loading gate (cage rear panel): top-hinged on the cage roof rear rail, opens outward/up
GATE_HINGE_R = 15       # hinge knuckle radius; the hinge axis is 15 mm outboard of the cage rear plane
GATE_HINGE_LEN = 100
GATE_HINGE_Y = 650      # two knuckles at Y +-650
GATE_OPEN_DEG = 90      # cage_gate_open.step: gate swung 90 deg (horizontal, aft)
GATE_BOT_GAP = 30       # V5: gate bottom rail 30 mm above the rear bay lid (was 10; swing clearance >= 25)
# litter slide rails (doc 06 / FM-ICD-010): deployed envelope, used for the keep-out check only (not a STEP part)
RAIL_EXT, RAIL_SEC, RAIL_Y = 1200, 40, 280   # 1200 mm extension, 40 x 40 section (ASSUMED), centred at Y +-280
# mast stub and kit
MAST_MOUNT_FROM_FRONT = 500   # FM-ICD-037: 500 mm from the front end of the capsule roof
MAST_Y = 150                  # FM-ICD-037: front mount 150 mm left of centre
FLANGE = 160                  # base flange and top plate, 160 x 160
FLANGE_T, TOPPLATE_T = 10, 6  # ASSUMED thicknesses
BOLT_PCD, BOLT_HOLE = 120, 11  # 4 x M10 on a 120 mm square pattern, 11 mm clearance holes
TILT_H = 60                   # tilt-base envelope height above the stub-top plate (ASSUMED; sets the stowed axis)
GIMBAL_D = 200                # gimbal ball diameter (task: 0.2 m sphere)
OPEN_GAP = 40                 # clear gap stub tube -> cage-roof opening frame (must be < 85, PG-7 caliber)
M_GATE_MODEL = P["m_cage_gate"] + P["m_fibre_fairlead_kg"]   # 7.7 kg BOM line (frame, hinges, latch, fairlead)

# ---------------------------------------------------------------------------
# Derived geometry
# ---------------------------------------------------------------------------
SLI, SWI, SHI = CAP_LI + 2 * T_LINER, CAP_WI + 2 * T_LINER, CAP_HI + 2 * T_LINER   # 2520 x 920 x 1020
SLO, SWO = SLI + 2 * T_WALL, SWI + 2 * T_WALL                                       # 2532 x 932
SHO = SHI + T_WALL + T_ROOF                                                          # 1034
Z_PAN_BOT = GC
Z_PAN_TOP = GC + FLOORPAN            # 700
Z_CAP_REF_BOT = Z_PAN_TOP
Z_CAP_REF_TOP = Z_CAP_REF_BOT + CAP_H_EXT   # 1762 = vehicle.hull_roof_m
Z_SHELL_BOT = Z_CAP_REF_BOT + (CAP_H_EXT - SHO) / 2   # 714
Z_FLOOR_TOP = Z_SHELL_BOT + T_WALL                    # 720
Z_CELL_FLOOR = Z_FLOOR_TOP + T_LINER                  # 730 liner face, datum of structural.json z values
Z_ROOF_BOT = Z_FLOOR_TOP + SHI                        # 1740
Z_SHELL_TOP = Z_ROOF_BOT + T_ROOF                     # 1748
X_REF_FRONT = CAP_L_EXT / 2                           # 1281
X_REF_REAR = -CAP_L_EXT / 2
X_SHELL_F = SLO / 2                                   # 1266 front face of the steel cell
Y_SHELL = SWO / 2                                     # 466 outer face of side walls
HATCH_X1 = X_REF_FRONT - HATCH_FROM_FRONT             # 681 leading edge
HATCH_X0 = HATCH_X1 - HATCH_W                         # -219 trailing edge
HATCH_XC = (HATCH_X0 + HATCH_X1) / 2
HATCH_ZC = Z_FLOOR_TOP + SHI / 2                      # 1230
HATCH_Z0, HATCH_Z1 = HATCH_ZC - HATCH_H / 2, HATCH_ZC + HATCH_H / 2   # 905 / 1555
RAMP_HEAD = RAMP_HEAD_MODEL                          # 270
RAMP_W, RAMP_H = SWI, SHI - RAMP_SILL - RAMP_HEAD     # 920 x 670 steel aperture
RAMP_ZC = Z_FLOOR_TOP + RAMP_SILL + RAMP_H / 2
# Track band inner edge |Y| = (1600 - 530) / 2 = 535 (the model's station lateral stack is measured from it). CAD
# RE-BASELINE: the hull side strip outer face sits PAN_BAND_GAP inboard of it (V5 CAD: 0, band on the hull wall line,
# worst-case stack -3.5 mm). CAD FINDINGS CLOSED: the model's pan relation uses the same half-width (calc.py pan_band_gap_m).
Y_BAND_IN = (TRK_C - TRK_W) / 2                       # 535
PAN_BAND_GAP = mm(P["pan_band_gap_m"])                # 10 (model calc.py pan_band_gap_m)
PAN_HW = Y_BAND_IN - PAN_BAND_GAP                     # 525
PAN_SPAN = 2 * PAN_HW                                 # 1050
PAN_L = CAP_L_EXT
PAN_Z_KNEE = Z_PAN_TOP - PAN_SIDE_DROP                # 620
assert abs(PAN_HW - S["chassis"]["hull_tub"]["pan_half_width_mm"]) < 0.01, "CAD pan half-width differs from the model"
# CAD FINDINGS CLOSED (owner decision 5): rear tow eyes on the rear tow frame behind the rear bay (spec.json chassis.rear_tow_frame,
# sections structural.json chassis.mobility.tow_eyes.rear_tow_frame); the V5 lugs on the pan end plate are removed
RTF = S["chassis"]["rear_tow_frame"]
HD = S.get("bay_hood")                                 # FINAL PASS: rear bay standoff hood on the gate (owner decision 3)
TBB = S["chassis"]["tow_base_backing"]                 # FINAL PASS: tie-base backing plates and top chord (owner decision 1)
HPG = S["chassis"].get("hull_hard_points")             # HULL HARD POINTS (D-49): knee boxes, bulkheads, bolting blocks, rear closures
_FEJ = os.path.join(MODEL, "plate_fe.json")
HPF = (json.load(open(_FEJ)).get("hull_hard_points") if os.path.exists(_FEJ) else None) if HPG else None
RT_TIE, RT_BEAM, RT_CAP_T = P["tow_rear_tie_mm"], P["tow_rear_beam_mm"], P["tow_rear_cap_t_mm"]
RT_LUG_T, RT_LUG_R, RT_LUG_W, RT_LUG_D0 = P["tow_rear_lug"]
assert RTF["tie_fits_end_plate"], "rear tow-frame tie does not fit on the pan end plate"
Z_CAGE_BOT = Z_CAP_REF_BOT
Z_CAGE_TOP = Z_CAGE_BOT + CAGE_H                      # 2262
# Track modules: road wheels over the contact length, sprocket (rear) and idler (front) raised 210; the rear track end
# is 275 mm beyond the cage, the front track end mirrors it.
X_TRACK_END = mm(P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2)   # 2081 REAR track end (FINAL PASS: from the sprocket; the rear
                                                      # extremity is now the bay hood, rear_overhang_m; the front end is X_IDLER + WHEEL_R)
X_SPROCKET = X_TRACK_END - WHEEL_R                    # 1861 rear sprocket |x|
Z_SPROCKET = WHEEL_R + SPROCKET_RAISE                 # 440
X_CAGE_F_INNER = CAGE_L / 2 - TUBE                    # 1641 inner face of the cage front end rail
X_CAGE_R_OUT = -CAGE_L / 2                            # -1681 cage rear plane (outer face of the gate)
# Front module, X budget ahead of the cage: genset (with its skid) 10 mm from the cage slats, guard front frame (front
# rails SHS 70 bolted/welded between the front posts, fairlead between the bottom and mid rails) 10 mm ahead of it.
FR_A = GUARD_SEC["front_rail_mid"][0]                 # 70
FP_A = GUARD_SEC["front_posts"][0]                    # 60
GUARD_YO = FM_RAIL_Y + FP_A                           # 500 guard outer plane (posts, top longitudinals, aft posts)
AP_A = GUARD_SEC["aft_posts"][0]                      # 40
TR_A = GUARD_SEC["front_rail_top"][0]                 # 40
TL_A = GUARD_SEC["top_longitudinals"][0]              # 40
FRONT_NEED = FM_GAP + GEN_L + FM_GAP + FR_A           # 630
FRONT_AHEAD = FRONT_AHEAD_MODEL
if FRONT_NEED > FRONT_AHEAD + 0.5:
    raise SystemExit("front module members need %.0f mm, model gives %.0f" % (FRONT_NEED, FRONT_AHEAD))
X_FRONT_END = CAGE_L / 2 + FRONT_AHEAD                # 2311 front face of the guard front rails
X_REAR_END = -X_TRACK_END                             # -1931 rear track end
X_GEN_R = CAGE_L / 2 + FM_GAP                         # 1691 genset rear face (skid incl.), 10 mm ahead of the slats
X_GEN_F = X_GEN_R + GEN_L                             # 2231
X_GEN_C = (X_GEN_R + X_GEN_F) / 2                     # 1961
X_GUARD_R = X_GEN_F + FM_GAP                          # 2241 rear face of the guard front frame
X_POST_F = X_GUARD_R + FP_A                           # 2301 front face of the front posts = module rail tip
Z_DECK_TOP = GC + FM_DECK_T                           # 506
Z_RAIL_TOP = Z_DECK_TOP + FM_RAIL[1]                  # 696
GEN_Z0 = Z_RAIL_TOP                                   # adapter flats on the rails
Z_GEN_BOT = GEN_Z0 + ADAPT[2]                         # 716 skid bottom
Z_GEN_TOP = Z_GEN_BOT + GEN_H                         # 1391
Z_GUARD_TOP = Z_GEN_TOP + TR_A                        # 1431
X_ADAPT = (X_GEN_C - ADAPT_DX, X_GEN_C + ADAPT_DX)    # 1741 / 2181 adapter flat centres
# Rear battery bay: behind the pan rear end plate (X -1281), fire barrier on its capsule-facing (front) face
X_RBAY_F = X_REF_REAR - BAY_T_FIRE                    # -1291 capsule-facing face of the box
X_RBAY_R = X_RBAY_F - BAY_R_L                         # -1691 rear (outboard) face
Z_RBAY_BOT = GC                                       # 500
Z_RBAY_TOP = Z_RBAY_BOT + BAY_R_H                     # 750
Z_SILL_LINE = Z_FLOOR_TOP + RAMP_SILL                 # 800 top of the rear door sill (bottom of the steel aperture)
# Rear loading gate: frame between the cage rear posts, from above the rear bay lid to the cage roof rear rail
Z_GATE_BOT = Z_RBAY_TOP + GATE_BOT_GAP                # 780
Z_GATE_TOP = Z_CAGE_TOP - TUBE                        # 2222 (= underside of the cage roof rear rail)
X_GATE_HINGE = X_CAGE_R_OUT - GATE_HINGE_R            # -1696 hinge axis
Z_GATE_HINGE = Z_GATE_TOP                             # 2222
X_GATE_C = -(CAGE_L / 2 - TUBE / 2)                   # -1661 centre of the gate plane members


def gate_slat_ys():
    y, out = -CAGE_W / 2 + TUBE + PITCH / 2, []
    while y < CAGE_W / 2 - TUBE:
        if abs(y) + BAR_T / 2 <= CAGE_W / 2 - 2 * TUBE:
            out.append(y)
        y += PITCH
    return out


_GS = gate_slat_ys()
# fibre roller fairlead in the slat gap nearest Y = +200 (left of centre, clear of the rear mast provision at Y -150)
FIB_Y = min(((a + b) / 2 for a, b in zip(_GS, _GS[1:])), key=lambda c: abs(c - 200))
# Rear door (top-hinged): hinge axis at the top of the leaf on the outer face of END_R
DOOR_LEAF_H = RAMP_H - 2 * DOOR_CLEAR                 # 660
Z_DOOR_HINGE = RAMP_ZC + DOOR_LEAF_H / 2              # 1465
X_DOOR_HINGE = -SLO / 2                               # -1266
# Mast mount
MAST_X = X_SHELL_F - MAST_MOUNT_FROM_FRONT            # 766
# The stub top plate is set level with the cage roof plane (FM-ICD-037, mast.json geometry.stub_top_m 2.262);
# the CAD steel roof is 14 mm below the 1762 reference envelope, so the post is 514 mm overall in CAD.
Z_STUB_TOP = Z_CAGE_TOP
STUB_TUBE_L = Z_STUB_TOP - TOPPLATE_T - (Z_SHELL_TOP + FLANGE_T)
Z_TILT_TOP = Z_STUB_TOP + TILT_H
OPEN_IN = STUB_OD / 2 + OPEN_GAP                      # 90 half opening
OPEN_OUT = OPEN_IN + TUBE                             # 130
# roof stiffener X positions (transverse T's centred on X = 0)
ROOF_XS = [(i - (ROOF_N - 1) / 2) * ROOF_PITCH for i in range(ROOF_N)]
Z_ROOF_STF_TOP = Z_SHELL_TOP + ROOF_WEB[0] + ROOF_FLG[1]   # 1812
# fibre bobbin between (on) the two rearmost roof stiffeners
SPOOL_X = (sorted(ROOF_XS)[0] + sorted(ROOF_XS)[1]) / 2    # -781.25
SPOOL_Y = FIB_Y
SPOOL_Z0 = Z_ROOF_STF_TOP                             # on the stiffener flanges
X_INTAKE, Y_INTAKE = INT_MODEL[0], INT_MODEL[1]       # -1200, 0 on the roof rear
X_REAR_MAST = -MAST_X                                 # rear mast-mount provision (not in CAD), X -766, Y -150


def underfloor_bay_geom():
    """Under-floor battery bays: as deep as the pan allows outboard of the V, inside the side strip."""
    dy, dz = PAN_HW, PAN_Z_KNEE - Z_PAN_BOT
    ln = math.hypot(dy, dz)
    nz = dy / ln
    z_bot = Z_PAN_TOP - BAY_H
    slope = dz / dy
    y_out_max = (z_bot - Z_PAN_BOT - PAN_T / nz) / slope
    y_c = math.floor(min(y_out_max - BAY_W / 2, PAN_HW - PAN_T - BAY_W / 2))
    return dict(y_c=y_c, y_in=y_c - BAY_W / 2, y_out=y_c + BAY_W / 2, z_bot=z_bot, z_top=Z_PAN_TOP,
                len=PAN_L - 400)


UFB = underfloor_bay_geom()
# Shear pads moved OUTBOARD of the under-floor bays (owner decision 6): inboard there is only 2 x 39 mm between the
# bays, too narrow for a 120 mm pad. Pad inner edge >= bay outboard edge + 10, centre rounded up to 5 mm.
PAD_Y = 5 * math.ceil((UFB["y_out"] + PAD_BAY_CLEAR + PAD[1] / 2) / 5.0)   # 400
PAD_X = SLO / 2 - PAD_FROM_END                                            # 866
if PAD_Y + PAD[1] / 2 > Y_SHELL:
    raise SystemExit("shear pad outboard of the floor plate: PAD_Y=%s" % PAD_Y)


def v_inner_z(y):
    """Z of the V-plate inner (upper) surface at |Y| = y"""
    dy, dz = PAN_HW, PAN_Z_KNEE - Z_PAN_BOT
    nz = dy / math.hypot(dy, dz)
    return Z_PAN_BOT + abs(y) * dz / dy + PAN_T / nz


# Under-floor bays: full length, one per side (V5 SUSPENSION REDESIGN: nothing crosses them any more)
X_PAN_END_IN = PAN_L / 2 - PAN_T                              # 1275 inner face of the pan end plates
BAY_SEGS = [(-UFB["len"] / 2, UFB["len"] / 2)]
UFB_VOL_L = 2 * sum(b - a for a, b in BAY_SEGS) * BAY_W * BAY_H * 1e-6

# ---------------------------------------------------------------------------
# Track-module suspension, RE-BASELINE design B (structural.json chassis.suspension). Frame: X from the capsule centre,
# Z from the ground at the ride position; |Y| from the vehicle centreline. Station lateral frame ("track-local y"): y from
# the band inner edge at |Y| = Y_BAND_IN outwards (structural.json chassis.suspension.lateral); left side |Y| = 535 + y,
# right side its mirror. Every station is identical (10 off); its pose at a wheel height zc is computed from the model's
# kinematics (suspension_rules.py _armpts): theta = asin((z_pivot - zc) / L), u = (-cos, -sin), n = (-sin, cos),
# lower eye M = a u + e n, wheel W = L u; upper eye U fixed. main() asserts the published station points to 0.15 mm.
# ---------------------------------------------------------------------------
SUL, SUT, SUB, SUG = SU["lateral"], SU["track_loop"], SU["beam"], SU["geometry"]
SUS, SUD, SUA, SUP, SURL = SU["spring"], SU["damper"], SU["arm"], SU["pivot"], SU["rules"]
SLG, SSD, SUBR, SEB, SBS = SU["lug"], SU["saddle"], SU["upper_bracket"], SU["eye_pins_bearings"], SU["bump_stop"]
UBC, UBO, UBP = SUBR["clevis"], SUBR["outrigger"], SUBR["post"]
YT = lambda y: Y_BAND_IN + y                                         # track-local y -> |Y| (left side)
BEAM_YL = (SURL["edge_mm"], SURL["edge_mm"] + SURL["beam_b_mm"])    # 10 .. 90
BEAM_Y = tuple(YT(v) for v in BEAM_YL)                               # 545 .. 625
BEAM_W, BEAM_H, BEAM_T = SURL["beam_b_mm"], SUB["h_mm"], SURL["beam_t_mm"]   # RHS 80 (Y) x 120 (Z) x 5
BEAM_Z = (mm(SUB["z_bottom_m"]), mm(SUB["z_top_m"]))                 # 235 .. 355
ARM_YC = SUL["arm_plane_y_mm"]                                       # 170 arm centre plane
CO_YC = SUL["coilover_centre_y_mm"]                                  # 172.5 coil-over centre plane
WHEEL_YL = tuple(SUL["wheel_y_mm"])                                  # 270 .. 455
WHEEL_Y = tuple(YT(v) for v in WHEEL_YL)                             # 805 .. 990
Y_ARM = YT(ARM_YC)                                                   # 705
Z_TOP_RUN_IN, Z_TOP_RUN_OUT = mm(SUT["top_run_inner_z_m"]), mm(SUT["top_run_outer_z_m"])   # 600 / 640
WHEEL_R_BARE = mm(SUT["road_wheel_bare_r_m"])                        # 180
ARM_OD, ARM_T = SUA["od_mm"], SUA["t_mm"]                            # CHS 101.6 x 4
ARM_L = mm(SUG["arm_length_m"])                                      # 340 pivot to wheel centre
LUG_A = mm(SUG["lower_eye_from_pivot_m"])                            # 323 lug (lower eye) along the arm
LUG_E = mm(SUG["lug_height_m"])                                      # 130 lower eye above the arm axis
Z_PIVOT = mm(SUG["pivot_z_m"])                                       # 310
PIN_D = SUP["pin_d_mm"]                                              # 22 pivot pin 42CrMo4
BUSH_L = SUP["bush_len_over_d"] * PIN_D                              # 33 each (2 per boss)
BOSS_L = 2 * BUSH_L                                                  # 66
BUSH_OD = PIN_D + 2 * SURL["bush_wall_mm"]                           # 27
BOSS_OD = BUSH_OD + 2 * SURL["boss_wall_mm"]                         # 43
CLEVIS_T, CLEVIS_GAP = SURL["clevis_t_mm"], SURL["clevis_gap_mm"]    # 10 / 5
CLEVIS_X, CLEVIS_Z = SURL["clevis_plate_mm"]                         # 80 x 80
Y_BOSS = (BEAM_YL[1] + CLEVIS_GAP, BEAM_YL[1] + CLEVIS_GAP + BOSS_L)             # 95 .. 161
Y_CLEV = (Y_BOSS[1] + CLEVIS_GAP, Y_BOSS[1] + CLEVIS_GAP + CLEVIS_T)            # 166 .. 176
PIVOT_PIN_Y = (BEAM_YL[1] - BEAM_T - 10, Y_CLEV[1] + 10)                         # 75 .. 186 (model pin length 111)
assert list(Y_BOSS) == list(SU["lateral"]["boss_y_mm"]) and list(Y_CLEV) == list(SU["lateral"]["clevis_plate_y_mm"]), "boss / clevis y differ from the model"
EYE_R = mm(SURL["eye_r_m"])                                          # 20 eye / clevis / lug end radius
EYE_W = SURL["eye_w_mm"]                                             # 30
SEAT_ALLOW = mm(SURL["seat_allow_m"]) / 2                            # 35: eye centre to spring seat face, each end
SEAT_T = SURL["seat_t_mm"]                                           # 6
DEAD = mm(SURL["dead_len_m"]) / 2                                    # 40: eye centre to damper body / bumper, each end
DAMPER_OD = SURL["damper_body_od_mm"]                                # 50
SPR_d, SPR_D, SPR_OD, SPR_ID = SUS["d_mm"], SUS["D_mm"], SUS["OD_mm"], SUS["ID_mm"]   # 19.5 x 108 (OD 127.5, ID 88.5)
SPR_NT, SPR_L0 = SUS["n_total"], SUS["L0_mm"]                        # 8.39 total coils, free length 319.1
CO_LEN_REB = mm(SUG["coilover_len_rebound_m"])                       # 389.1 eye to eye at full rebound (spring free)
BRG = SEB["bearing"]                                                 # SKF GE 17 ES in both eyes
EYE_PIN_D = BRG["d_mm"]                                              # 17
LUG_T, LUG_B, LUG_N = SLG["t_mm"], SLG["b_mm"], SLG["n"]             # 2 plates 20 thick, root 50
SAD_T, SAD_L = SSD["t_mm"], SSD["l_mm"]                              # saddle 10 x 130, 180 deg
Y_LUG = [tuple(v) for v in SUL["lug_plates_y_mm"]]                  # CAD FINDINGS CLOSED: 5 mm eye gaps (model lateral.lug_plates_y_mm)
EYE_GAP = SUL["eye_gap_mm"]
assert abs(Y_LUG[0][1] - (CO_YC - EYE_W / 2 - EYE_GAP)) < 1e-6 and abs(Y_LUG[1][0] - (CO_YC + EYE_W / 2 + EYE_GAP)) < 1e-6
assert abs(UBC["y_mm"][0] + UBC["t_mm"] - (CO_YC - EYE_W / 2 - EYE_GAP)) < 1e-6 and abs(UBC["y_mm"][1] - UBC["t_mm"] - (CO_YC + EYE_W / 2 + EYE_GAP)) < 1e-6
LUG_N0 = SLG["outline_base_n_mm"]                                    # drawn lug trapezoid base (n above the arm axis)
UBC_R_END = UBC["end_r_mm"]                                          # upper clevis plate eye-end radius (model)
Y_UBC = [(UBC["y_mm"][0], UBC["y_mm"][0] + UBC["t_mm"]), (UBC["y_mm"][1] - UBC["t_mm"], UBC["y_mm"][1])]           # 146.5..156.5 / 188.5..198.5
BS_H, BS_D, BS_BORE, BS_BODY = SBS["h_free_mm"], SBS["D_mm"], SBS["bore_mm"], SBS["body_len_mm"]   # 13, 55, 22, 169.9
SHAFT_D = 20.0          # damper shaft OD (model: ASSUMED 20 mm, bumper bore 22)
SPINDLE_D = mm(SU["rules"]["spindle_d_mm"] / 1000)                   # 45 (owner)
SPINDLE_Y = (ARM_YC - P["spindle_extra_mm"], WHEEL_YL[1])            # 150 .. 455 (calc.py hubs line: 305 mm)
# wheel (calc.py road_wheel): press-on tyre on a steel base band on an A356 hub; bearings 2 x SKF 32009 X
WHL_D = WHEEL_R_BARE * 2                                             # 360
TYRE_BASE_D = WHL_D - 2 * P["tyre_section_h_mm"]                     # 258
HUB_RIM_ID = TYRE_BASE_D - 2 * P["hub_rim_t_mm"]                     # 242
HUB_BOSS_OD = P["brg_D_mm"] + 2 * P["hub_boss_wall_mm"]              # 95
# frame beam extensions and axle bosses (calc.py beam_geometry / chassis_lines, suspension_rules.py extensions)
EXT_T = P["ext_plate_t_mm"]                                          # 8
BOSS_R_OUT = mm(P["ext_boss_R_m"])                                   # 80
BOSS_R_IN = BOSS_R_OUT - P["ext_boss_wall_mm"]                       # 70
AXLE_STUB_OD, AXLE_STUB_LEN = P["stub_axle_od_mm"], P["stub_axle_len_mm"]      # 80 x 200 idler stub axle
# CAD conventions for the suspension details (not in the model; README section 6)
ARM_D0 = 90             # arm tube starts 90 mm from the pivot (model clearance shape)
ARM_END = ARM_L + ARM_OD / 2   # 390.8: tube runs past the wheel centre so the 130 mm saddle (s 258..388) sits on it
ARM_CAP_T = 6           # tube end caps (model arm mass: 2 caps 6 mm)
FIT_T, FIT_H = 10, 90   # arm end fitting plate at the boss end (y 151..161), 90 deep at the tube end, tangent to the boss
COLLAR_D = 26           # coil-over eye-to-seat collar
CUP_T, CUP_D = 5, 60    # bumper cup washer under the internal jounce bumper (model: 0.05 kg cup washer)
CLEVIS_WEB_T = 10       # pivot clevis support web (CAD addition, not in the model): ahead of the pivot, beam web to clevis plate
MOTOR_D, MOTOR_YL = 250, (BEAM_YL[1], WHEEL_YL[0])   # hub motor envelope at the sprocket, ASSUMED (no unit selected)
TENS_D, TENS_YC, TENS_Z = 50, 230, 520                               # idler tensioner placeholder envelope, ASSUMED
TENS_DX = (-71, 59)                                                  # x range relative to the idler centre (moves with the idler)


def box(L, W, H, cx=0.0, cy=0.0, cz=0.0):
    return cq.Workplane("XY").box(L, W, H).translate((cx, cy, cz))


def box_span(x0, x1, y0, y1, z0, z1):
    return box(x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def cyl_z(r, z0, z1, cx, cy):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((cx, cy, z0))


def tube_z(od, t, z0, z1, cx, cy):
    return cq.Workplane("XY").circle(od / 2).circle(od / 2 - t).extrude(z1 - z0).translate((cx, cy, z0))


def tube_x(od, t, x0, x1, cy, cz):
    """round tube along X from x0 to x1 (x1 > x0)"""
    return cq.Workplane("YZ").circle(od / 2).circle(od / 2 - t).extrude(x1 - x0).translate((x0, cy, cz))


# ---------------------------------------------------------------------------
# Plate registry (for DXF + schedule)
# ---------------------------------------------------------------------------
PLATES = []
RHO = {"Armox 600T": RHO_STEEL, "S355": RHO_STEEL, "UHMWPE": RHO_UHMWPE, "Ceramic fibre": RHO_FIRE,
       "6061-T6": RHO_AL}


def rect(L, W):
    return [(0, 0), (L, 0), (L, W), (0, W)]


def rect_at(x0, y0, L, W):
    return [(x0, y0), (x0 + L, y0), (x0 + L, y0 + W), (x0, y0 + W)]


def circle_pts(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def add_plate(pid, material, t, outer, holes=(), count=1, note="", group="capsule", circles=()):
    """circles: list of (cx, cy, r) round holes (written as DXF circles, area deducted exactly)."""
    xs = [p[0] for p in outer]
    ys = [p[1] for p in outer]
    L, W = max(xs) - min(xs), max(ys) - min(ys)
    area = poly_area(outer) - sum(poly_area(h) for h in holes) - sum(math.pi * r * r for _, _, r in circles)
    mass = area * 1e-6 * t * 1e-3 * RHO[material]
    PLATES.append(dict(id=pid, material=material, t=t, L=L, W=W, outer=list(outer), holes=[list(h) for h in holes],
                       circles=list(circles), area_m2=area * 1e-6, mass=mass, count=count, note=note, group=group))


# ---------------------------------------------------------------------------
# 1. Capsule shell
# ---------------------------------------------------------------------------
def build_capsule_shell():
    asm = cq.Assembly(name="capsule_shell")
    col = cq.Color(0.45, 0.50, 0.55)
    zc = Z_FLOOR_TOP + SHI / 2
    asm.add(box(SLO, SWO, T_WALL, 0, 0, Z_SHELL_BOT + T_WALL / 2), name="FLOOR", color=col)
    add_plate("FLOOR", "Armox 600T", T_WALL, rect(SLO, SWO), note="full footprint; sides/ends stand on it")
    asm.add(box(SLO, SWO, T_ROOF, 0, 0, Z_ROOF_BOT + T_ROOF / 2), name="ROOF", color=col)
    add_plate("ROOF", "Armox 600T", T_ROOF, rect(SLO, SWO), note="overlaps sides and ends")
    asm.add(box(SLO, T_WALL, SHI, 0, -(SWI / 2 + T_WALL / 2), zc), name="SIDE_R", color=col)
    add_plate("SIDE_R", "Armox 600T", T_WALL, rect(SLO, SHI), note="right side, overlaps ends")
    side_l = box(SLO, T_WALL, SHI, 0, +(SWI / 2 + T_WALL / 2), zc)
    side_l = side_l.cut(box(HATCH_W, 4 * T_WALL, HATCH_H, HATCH_XC, SWI / 2 + T_WALL / 2, HATCH_ZC))
    asm.add(side_l, name="SIDE_L", color=col)
    hx0 = HATCH_X0 + SLO / 2
    hz0 = HATCH_Z0 - Z_FLOOR_TOP
    add_plate("SIDE_L", "Armox 600T", T_WALL, rect(SLO, SHI), holes=[rect_at(hx0, hz0, HATCH_W, HATCH_H)],
              note="left side, hatch aperture %dx%d" % (HATCH_W, HATCH_H))
    asm.add(box(T_WALL, SWI, SHI, SLI / 2 + T_WALL / 2, 0, zc), name="END_F", color=col)
    add_plate("END_F", "Armox 600T", T_WALL, rect(SWI, SHI), note="front end, between sides")
    end_r = box(T_WALL, SWI, SHI, -(SLI / 2 + T_WALL / 2), 0, zc)
    end_r = end_r.cut(box(4 * T_WALL, RAMP_W, RAMP_H, -(SLI / 2 + T_WALL / 2), 0, RAMP_ZC))
    asm.add(end_r, name="END_R", color=col)
    add_plate("END_R_SILL", "Armox 600T", T_WALL, rect(SWI, RAMP_SILL), note="rear end sill strip below the door aperture")
    add_plate("END_R_HEAD", "Armox 600T", T_WALL, rect(SWI, RAMP_HEAD),
              note="rear end header strip above the door aperture (%d high)" % RAMP_HEAD)
    dcol = cq.Color(0.55, 0.40, 0.35)
    asm.add(box(T_WALL, RAMP_W - 2 * DOOR_CLEAR, RAMP_H - 2 * DOOR_CLEAR, -(SLI / 2 + T_WALL / 2), 0, RAMP_ZC),
            name="RAMP_DOOR", color=dcol)
    add_plate("RAMP_DOOR", "Armox 600T", T_WALL, rect(RAMP_W - 2 * DOOR_CLEAR, RAMP_H - 2 * DOOR_CLEAR),
              note="rear door leaf, flush, %d mm clearance/side" % DOOR_CLEAR)
    asm.add(box(HATCH_W - 2 * DOOR_CLEAR, T_WALL, HATCH_H - 2 * DOOR_CLEAR, HATCH_XC, SWI / 2 + T_WALL / 2, HATCH_ZC),
            name="HATCH_DOOR", color=dcol)
    add_plate("HATCH_DOOR", "Armox 600T", T_WALL, rect(HATCH_W - 2 * DOOR_CLEAR, HATCH_H - 2 * DOOR_CLEAR),
              note="left hatch leaf, flush, %d mm clearance/side" % DOOR_CLEAR)
    pcol = cq.Color(0.3, 0.3, 0.3)
    i = 0
    for sx in (-1, 1):
        for sy in (-1, 1):
            i += 1
            asm.add(box(PAD[0], PAD[1], PAD[2], sx * PAD_X, sy * PAD_Y, Z_SHELL_BOT - PAD[2] / 2),
                    name="PAD_%d" % i, color=pcol)
    add_plate("PAD", "S355", PAD[2], rect(PAD[0], PAD[1]), count=4, group="pads",
              note="shear-mount pad under floor, centre X +-%.0f (%d from ends), Y +-%.0f (%.0f in from the side faces)"
              % (PAD_X, PAD_FROM_END, PAD_Y, Y_SHELL - PAD_Y))
    return asm


# ---------------------------------------------------------------------------
# 1a. Capsule stiffeners (structural.json): solid S355 T-sections outside the armour
# ---------------------------------------------------------------------------
def build_stiffeners():
    asm = cq.Assembly(name="capsule_stiffeners")
    col = cq.Color(0.80, 0.55, 0.20)
    wh, wt = SIDE_WEB
    fw, ft = SIDE_FLG
    info = {"side": 0.0, "roof": 0.0, "front": 0.0}

    def vol(*shapes):
        return sum(s.val().Volume() for s in shapes) * 1e-9 * RHO_STEEL

    # Side walls, horizontal T: web lies flat (thickness in Z) on the wall face, flange vertical at the outer end.
    # Right wall at mid-height; left wall with the web faces on the hatch sill and head lines (web outside the
    # aperture, flush with its edge), so the stiffener lines are at the structural.json field boundaries.
    horiz = []
    for z in SIDE_R_Z:
        horiz.append(("R", -1, Z_CELL_FLOOR + z, 0))           # centred on the line
    for k, z in enumerate(SIDE_L_Z):
        zline = Z_CELL_FLOOR + z
        horiz.append(("L_SILL" if k == 0 else "L_HEAD", +1, zline, -1 if k == 0 else +1))
    # Right wall: T (flange centred on the web). Left wall, V4 final: the hatch sill and head members are angle (L)
    # sections of the same plates (web 130x6 + flange 70x8, same area 1340 mm2). The web's opening-side face is flush
    # with the hatch edge and the flange runs from that face AWAY from the opening (sill flange down, head flange up),
    # so nothing projects into the 900 x 650 aperture.
    hl = []
    flg_z = {}
    for tag, sy, zline, side in horiz:
        zw = zline + side * wt / 2                               # web centre: below the sill line / above the head line
        y0, y1 = Y_SHELL, Y_SHELL + wh
        web = box_span(-SLO / 2, SLO / 2, *sorted((sy * y0, sy * y1)), zw - wt / 2, zw + wt / 2)
        if side == 0:
            fz0, fz1 = zw - fw / 2, zw + fw / 2                  # T
        else:
            fz0, fz1 = sorted((zline, zline + side * fw))        # L: from the hatch edge line away from the opening
        flg = box_span(-SLO / 2, SLO / 2, *sorted((sy * y1, sy * (y1 + ft))), fz0, fz1)
        asm.add(web, name="STF_SIDE_%s_WEB" % tag, color=col)
        asm.add(flg, name="STF_SIDE_%s_FLG" % tag, color=col)
        info["side"] += vol(web, flg)
        hl.append((tag, zw))
        flg_z[tag] = (fz0, fz1)
    add_plate("STF_SIDE_WEB", "S355", wt, rect(SLO, wh), count=len(horiz), group="stiffener_side",
              note="side-wall web %gx%g, full wall length; R mid-height T, L hatch sill + head angles" % (wh, wt))
    add_plate("STF_SIDE_FLG", "S355", ft, rect(SLO, fw), count=len(horiz), group="stiffener_side",
              note="side-wall outer flange %gx%g, full wall length (R: T, centred; L: angle, turned away from the hatch)"
              % (fw, ft))
    # Hatch-frame verticals: angle sections, web flush outside each hatch edge, flange turned outboard of the opening
    # (FWD flange toward +X, AFT flange toward -X); web and flange both span the hatch height between the sill and
    # head webs (the horizontal flanges are now outside that height).
    z_sill = dict(hl)["L_SILL"]
    z_head = dict(hl)["L_HEAD"]
    zv0, zv1 = z_sill + wt / 2, z_head - wt / 2               # between the horizontal webs (= hatch height 650)
    vx = {}
    for tag, xe, sx in (("FWD", HATCH_X1, +1), ("AFT", HATCH_X0, -1)):
        xw = xe + sx * wt / 2
        web = box_span(xw - wt / 2, xw + wt / 2, Y_SHELL, Y_SHELL + wh, zv0, zv1)
        fx0, fx1 = sorted((xe, xe + sx * fw))
        flg = box_span(fx0, fx1, Y_SHELL + wh, Y_SHELL + wh + ft, zv0, zv1)
        asm.add(web, name="STF_HATCH_%s_WEB" % tag, color=col)
        asm.add(flg, name="STF_HATCH_%s_FLG" % tag, color=col)
        info["side"] += vol(web, flg)
        vx[tag] = (fx0, fx1)
    add_plate("STF_HATCH_WEB", "S355", wt, rect(zv1 - zv0, wh), count=2, group="stiffener_side",
              note="hatch-frame vertical angle web %gx%g, between sill and head webs" % (wh, wt))
    add_plate("STF_HATCH_FLG", "S355", ft, rect(zv1 - zv0, fw), count=2, group="stiffener_side",
              note="hatch-frame vertical angle flange %gx%g, turned outboard of the opening" % (fw, ft))
    # clear passage between the members' opening-side faces (webs and flanges), measured from the solids
    x_clear = HATCH_X1 - HATCH_X0                                       # vertical webs/flanges start at the edges
    z_clear = min(flg_z["L_HEAD"][0], z_head - wt / 2) - max(flg_z["L_SILL"][1], z_sill + wt / 2)
    info["hatch_clear"] = (x_clear, z_clear)
    info["flg_z"] = flg_z
    info["vert_flg_x"] = vx
    info["vert_z"] = (zv0, zv1)
    # Roof: transverse T on the roof top, web vertical, flange on top; n at pitch, centred on X = 0.
    rh, rt = ROOF_WEB
    rfw, rft = ROOF_FLG
    xs = [(i - (ROOF_N - 1) / 2) * ROOF_PITCH for i in range(ROOF_N)]
    for i, x in enumerate(xs):
        web = box_span(x - rt / 2, x + rt / 2, -SWO / 2, SWO / 2, Z_SHELL_TOP, Z_SHELL_TOP + rh)
        flg = box_span(x - rfw / 2, x + rfw / 2, -SWO / 2, SWO / 2, Z_SHELL_TOP + rh, Z_SHELL_TOP + rh + rft)
        asm.add(web, name="STF_ROOF_%d_WEB" % (i + 1), color=col)
        asm.add(flg, name="STF_ROOF_%d_FLG" % (i + 1), color=col)
        info["roof"] += vol(web, flg)
    add_plate("STF_ROOF_WEB", "S355", rt, rect(SWO, rh), count=ROOF_N, group="stiffener_roof",
              note="roof transverse T web %gx%g at X %s" % (rh, rt, ", ".join("%+.0f" % x for x in xs)))
    add_plate("STF_ROOF_FLG", "S355", rft, rect(SWO, rfw), count=ROOF_N, group="stiffener_roof",
              note="roof transverse T flange %gx%g" % (rfw, rft))
    info["roof_x"] = xs
    # Front end wall: horizontal T at mid-height on the outer face (X = +SLO/2), across the full cell width.
    eh, et = FRONT_WEB
    efw, eft = FRONT_FLG
    z = Z_CELL_FLOOR + FRONT_Z
    web = box_span(X_SHELL_F, X_SHELL_F + eh, -SWO / 2, SWO / 2, z - et / 2, z + et / 2)
    flg = box_span(X_SHELL_F + eh, X_SHELL_F + eh + eft, -SWO / 2, SWO / 2, z - efw / 2, z + efw / 2)
    asm.add(web, name="STF_FRONT_WEB", color=col)
    asm.add(flg, name="STF_FRONT_FLG", color=col)
    info["front"] += vol(web, flg)
    add_plate("STF_FRONT_WEB", "S355", et, rect(SWO, eh), count=FRONT_N, group="stiffener_front",
              note="front end-wall T web %gx%g at Z %.0f (cell mid-height)" % (eh, et, z))
    add_plate("STF_FRONT_FLG", "S355", eft, rect(SWO, efw), count=FRONT_N, group="stiffener_front",
              note="front end-wall T flange %gx%g" % (efw, eft))
    info["z"] = dict(hl, FRONT=z)
    return asm, info


# ---------------------------------------------------------------------------
# 2. Liner panels
# ---------------------------------------------------------------------------
def build_liner():
    asm = cq.Assembly(name="liner_panels")
    col = cq.Color(0.92, 0.92, 0.85)
    t = T_LINER
    asm.add(box(SLI, SWI, t, 0, 0, Z_FLOOR_TOP + t / 2), name="LINER_FLOOR", color=col)
    add_plate("LINER_FLOOR", "UHMWPE", t, rect(SLI, SWI), group="liner")
    asm.add(box(SLI, SWI, t, 0, 0, Z_ROOF_BOT - t / 2), name="LINER_ROOF", color=col)
    add_plate("LINER_ROOF", "UHMWPE", t, rect(SLI, SWI), group="liner")
    hs = SHI - 2 * t
    zc = Z_FLOOR_TOP + SHI / 2
    asm.add(box(SLI, t, hs, 0, -(SWI / 2 - t / 2), zc), name="LINER_SIDE_R", color=col)
    add_plate("LINER_SIDE_R", "UHMWPE", t, rect(SLI, hs), group="liner")
    ls_l = box(SLI, t, hs, 0, +(SWI / 2 - t / 2), zc)
    cw, ch = HATCH_W + 2 * LINER_CLEAR, HATCH_H + 2 * LINER_CLEAR
    ls_l = ls_l.cut(box(cw, 4 * t, ch, HATCH_XC, SWI / 2 - t / 2, HATCH_ZC))
    asm.add(ls_l, name="LINER_SIDE_L", color=col)
    hx0 = (HATCH_XC - cw / 2) + SLI / 2
    hz0 = (HATCH_ZC - ch / 2) - (Z_FLOOR_TOP + t)
    add_plate("LINER_SIDE_L", "UHMWPE", t, rect(SLI, hs), holes=[rect_at(hx0, hz0, cw, ch)], group="liner",
              note="hatch cut-out +%d clearance" % LINER_CLEAR)
    ws = SWI - 2 * t
    asm.add(box(t, ws, hs, SLI / 2 - t / 2, 0, zc), name="LINER_END_F", color=col)
    add_plate("LINER_END_F", "UHMWPE", t, rect(ws, hs), group="liner")
    strip_h = RAMP_SILL - LINER_CLEAR - t
    asm.add(box(t, ws, strip_h, -(SLI / 2 - t / 2), 0, Z_FLOOR_TOP + t + strip_h / 2), name="LINER_END_R_SILL", color=col)
    add_plate("LINER_END_R_SILL", "UHMWPE", t, rect(ws, strip_h), group="liner", note="sill strip below door aperture clearance")
    head_h = SHI - RAMP_SILL - RAMP_H - LINER_CLEAR - t
    z_head0 = Z_FLOOR_TOP + RAMP_SILL + RAMP_H + LINER_CLEAR
    asm.add(box(t, ws, head_h, -(SLI / 2 - t / 2), 0, z_head0 + head_h / 2), name="LINER_END_R_HEAD", color=col)
    add_plate("LINER_END_R_HEAD", "UHMWPE", t, rect(ws, head_h), group="liner", note="header strip above door aperture clearance")
    rdw, rdh = RAMP_W - 2 * DOOR_CLEAR - 2 * LINER_CLEAR, RAMP_H - 2 * DOOR_CLEAR - 2 * LINER_CLEAR
    asm.add(box(t, rdw, rdh, -(SLI / 2) + t / 2, 0, RAMP_ZC), name="LINER_RAMP_DOOR", color=col)
    add_plate("LINER_RAMP_DOOR", "UHMWPE", t, rect(rdw, rdh), group="liner", note="on rear door leaf inner face")
    hdw, hdh = HATCH_W - 2 * DOOR_CLEAR - 2 * LINER_CLEAR, HATCH_H - 2 * DOOR_CLEAR - 2 * LINER_CLEAR
    asm.add(box(hdw, t, hdh, HATCH_XC, SWI / 2 - t / 2, HATCH_ZC), name="LINER_HATCH_DOOR", color=col)
    add_plate("LINER_HATCH_DOOR", "UHMWPE", t, rect(hdw, hdh), group="liner", note="on hatch leaf inner face")
    return asm


# ---------------------------------------------------------------------------
# 3. Slat cage (with the framed roof opening for the mast stub)
# ---------------------------------------------------------------------------
CAGE_TUBE_LEN = [0.0]


def tube(L, axis, cx, cy, cz):
    """40x40x3 square hollow tube of length L along axis ('x','y','z'), centred at (cx,cy,cz)."""
    CAGE_TUBE_LEN[0] += L
    if axis == "x":
        outer = box(L, TUBE, TUBE); inner = box(L + 2, TUBE - 2 * TUBE_T, TUBE - 2 * TUBE_T)
    elif axis == "y":
        outer = box(TUBE, L, TUBE); inner = box(TUBE - 2 * TUBE_T, L + 2, TUBE - 2 * TUBE_T)
    else:
        outer = box(TUBE, TUBE, L); inner = box(TUBE - 2 * TUBE_T, TUBE - 2 * TUBE_T, L + 2)
    return outer.cut(inner).translate((cx, cy, cz))


def gate_parts(open_deg=0.0):
    """Rear loading gate (cage rear panel, V4 final; V5: fibre roller fairlead). Frame SHS 40x40x3: top (hinge) rail, bottom rail, two stiles,
    between the fixed rear corner posts; 30x5 slats at the cage pitch between the stiles; two hinge knuckles on the
    hinge axis (Y direction, X_GATE_HINGE, Z_GATE_HINGE), 15 mm outboard of the cage rear plane under the roof rear
    rail. Closed: in the cage rear plane. open_deg > 0 swings it outward/up about the hinge axis.
    Returns [(name, solid, kind)] with kind 'frame' / 'slat' / 'hinge' / 'fairlead' and the frame and slat lengths."""
    L, W = CAGE_L, CAGE_W
    ht = TUBE / 2
    xc = -(L / 2 - ht)                                    # centre of the rear plane members
    yi = W / 2 - TUBE                                     # 1041 inner face of the fixed rear posts
    z0, z1 = Z_GATE_BOT, Z_GATE_TOP
    parts, flen, slen = [], 0.0, 0.0

    def t(Lm, axis, cx, cy, cz):
        if axis == "y":
            outer = box(TUBE, Lm, TUBE); inner = box(TUBE - 2 * TUBE_T, Lm + 2, TUBE - 2 * TUBE_T)
        else:
            outer = box(TUBE, TUBE, Lm); inner = box(TUBE - 2 * TUBE_T, TUBE - 2 * TUBE_T, Lm + 2)
        return outer.cut(inner).translate((cx, cy, cz))
    parts.append(("GATE_RAIL_TOP", t(2 * yi, "y", xc, 0, z1 - ht), "frame")); flen += 2 * yi
    parts.append(("GATE_RAIL_BOT", t(2 * yi, "y", xc, 0, z0 + ht), "frame")); flen += 2 * yi
    hs = z1 - z0 - 2 * TUBE
    for sy, tg in ((1, "L"), (-1, "R")):
        parts.append(("GATE_STILE_%s" % tg, t(hs, "z", xc, sy * (yi - ht), (z0 + z1) / 2), "frame")); flen += hs
    y, n = -W / 2 + TUBE + PITCH / 2, 0
    while y < W / 2 - TUBE:
        if abs(y) + BAR_T / 2 <= yi - TUBE:               # between the stiles
            n += 1
            parts.append(("GATE_SLAT_%02d" % n, box(BAR_D, BAR_T, hs, -(L / 2 - BAR_D / 2), y, (z0 + z1) / 2), "slat"))
            slen += hs
        y += PITCH
    for sy, tg in ((1, "L"), (-1, "R")):
        k = (cq.Workplane("XZ").center(X_GATE_HINGE, Z_GATE_HINGE).circle(GATE_HINGE_R)
             .extrude(GATE_HINGE_LEN / 2, both=True).translate((0, sy * GATE_HINGE_Y, 0)))
        parts.append(("GATE_HINGE_%s" % tg, k, "hinge"))
    # V5: fibre roller fairlead under the gate top rail, in the slat gap at Y = FIB_Y: roller (axis Y, r 40) on two
    # cheek plates welded to the rail underside
    zr = z1 - TUBE - 5 - FIB_ROLLER_R
    roller = (cq.Workplane("XZ").center(xc, zr).circle(FIB_ROLLER_R).extrude(FIB_ROLLER_L / 2, both=True)
              .translate((0, FIB_Y, 0)))
    parts.append(("GATE_FIBRE_ROLLER", roller, "fairlead"))
    for sy, tg in ((1, "L"), (-1, "R")):
        yc = FIB_Y + sy * (FIB_ROLLER_L / 2 + FIB_CHEEK_T / 2)
        ch = box_span(xc - ht, xc + ht, yc - FIB_CHEEK_T / 2, yc + FIB_CHEEK_T / 2, zr - 20, z1 - TUBE)
        parts.append(("GATE_FIBRE_CHEEK_%s" % tg, ch, "fairlead"))
    parts += hood_parts()
    if open_deg:
        a0, a1 = (X_GATE_HINGE, 0, Z_GATE_HINGE), (X_GATE_HINGE, 1, Z_GATE_HINGE)
        parts = [(nm, s.rotate(a0, a1, open_deg) if kd != "hinge" else s, kd) for nm, s, kd in parts]
    return parts, flen, slen


HOOD_LEN = [0.0, 0.0]          # hood frame / slat lengths (mm), filled by hood_parts()


def hood_parts():
    """FINAL ENGINEERING PASS (owner decision 3): rear bay standoff hood on the loading gate (spec.json bay_hood). SHS 40x40x3 frame:
    gate cross rail on the gate's outer face at the hood top level, top side edges, rear top rail, rear stiles, rope-line rail, tongue
    stiles and bottom rail, side bottom rails and front stiles; 30x5 slats at the cage pitch (top: across the vehicle; rear, tongue and
    sides: vertical). Kinds 'hood_frame' / 'hood_slat' (not counted in the gate frame / slat lengths). Closed position."""
    if not HD:
        return []
    out, flen, slen = [], 0.0, 0.0
    ht = TUBE / 2
    xr, xg = mm(HD["x_m"][0]), mm(HD["x_m"][1])
    hw, zt, zs, zb, zn, yt = mm(HD["y_half_m"]), mm(HD["z_top_m"]), mm(HD["z_side_bottom_m"]), mm(HD["z_tongue_bottom_m"]), \
        mm(HD["z_full_width_from_m"]), mm(HD["tongue_half_width_m"])
    yi = CAGE_W / 2 - TUBE

    def t(Lm, axis, cx, cy, cz):
        dims = dict(x=(Lm, TUBE, TUBE), y=(TUBE, Lm, TUBE), z=(TUBE, TUBE, Lm))[axis]
        inn = dict(x=(Lm + 2, TUBE - 2 * TUBE_T, TUBE - 2 * TUBE_T), y=(TUBE - 2 * TUBE_T, Lm + 2, TUBE - 2 * TUBE_T),
                   z=(TUBE - 2 * TUBE_T, TUBE - 2 * TUBE_T, Lm + 2))[axis]
        return box(*dims).cut(box(*inn)).translate((cx, cy, cz))

    def add(nm, Lm, axis, cx, cy, cz):
        nonlocal flen
        out.append((nm, t(Lm, axis, cx, cy, cz), "hood_frame")); flen += Lm
    xf = xg - ht                                           # front members just aft of the gate outer face
    xrc = xr + ht                                          # rear-plane members
    add("GATE_HOOD_RAIL_GATE", 2 * yi, "y", xf, 0, zt - ht)
    Lx = (xg - TUBE) - (xr + TUBE)
    for sy, tg in ((1, "L"), (-1, "R")):
        add("GATE_HOOD_TOP_EDGE_%s" % tg, Lx, "x", (xg - TUBE + xr + TUBE) / 2, sy * (hw - ht), zt - ht)
        add("GATE_HOOD_SIDE_BOT_%s" % tg, Lx, "x", (xg - TUBE + xr + TUBE) / 2, sy * (hw - ht), zs + ht)
        add("GATE_HOOD_SIDE_FRONT_%s" % tg, zt - TUBE - zs, "z", xf, sy * (hw - ht), (zt - TUBE + zs) / 2)
        add("GATE_HOOD_REAR_STILE_%s" % tg, zt - TUBE - zn, "z", xrc, sy * (hw - ht), (zt - TUBE + zn) / 2)
        add("GATE_HOOD_TONGUE_STILE_%s" % tg, zn - zb, "z", xrc, sy * (yt - ht), (zn + zb) / 2)
    add("GATE_HOOD_REAR_TOP", 2 * hw, "y", xrc, 0, zt - ht)
    add("GATE_HOOD_ROPE_RAIL", 2 * (hw - TUBE), "y", xrc, 0, zn + ht)
    add("GATE_HOOD_TONGUE_BOT", 2 * (yt - TUBE), "y", xrc, 0, zb + ht)
    n = 0
    x = xg - TUBE - PITCH / 2                              # top slats across the vehicle
    while x > xr + TUBE + BAR_T:
        n += 1; L_ = 2 * (hw - TUBE)
        out.append(("GATE_HOOD_SLAT_T%02d" % n, box(BAR_T, L_, BAR_D, x, 0, zt - BAR_D / 2), "hood_slat")); slen += L_
        x -= PITCH
    y, n = -(hw - TUBE) + PITCH / 2, 0                     # rear upper slats (vertical)
    while y < hw - TUBE:
        n += 1; L_ = (zt - TUBE) - (zn + TUBE)
        out.append(("GATE_HOOD_SLAT_R%02d" % n, box(BAR_D, BAR_T, L_, xr + BAR_D / 2, y, (zt - TUBE + zn + TUBE) / 2), "hood_slat")); slen += L_
        y += PITCH
    y, n = -(yt - TUBE) + PITCH / 2, 0                     # tongue slats (vertical)
    while y < yt - TUBE:
        n += 1; L_ = zn - (zb + TUBE)
        out.append(("GATE_HOOD_SLAT_G%02d" % n, box(BAR_D, BAR_T, L_, xr + BAR_D / 2, y, (zn + zb + TUBE) / 2), "hood_slat")); slen += L_
        y += PITCH
    for sy, tg in ((1, "L"), (-1, "R")):                   # side slats (vertical)
        x, n = xg - TUBE - PITCH / 2, 0
        while x > xr + TUBE + BAR_T:
            n += 1; L_ = (zt - TUBE) - (zs + TUBE)
            out.append(("GATE_HOOD_SLAT_S%s%02d" % (tg, n), box(BAR_T, BAR_D, L_, x, sy * (hw - BAR_D / 2), (zt - TUBE + zs + TUBE) / 2), "hood_slat"))
            slen += L_
            x -= PITCH
    HOOD_LEN[0], HOOD_LEN[1] = flen, slen
    return out


def build_gate_open():
    asm = cq.Assembly(name="cage_gate_open")
    parts, _, _ = gate_parts(GATE_OPEN_DEG)
    for nm, s, kd in parts:
        asm.add(s, name=nm, color=cq.Color(0.85, 0.55, 0.15) if kd == "frame" else cq.Color(0.60, 0.62, 0.66))
    bb = cq.Compound.makeCompound([s.val() for _, s, _ in parts]).BoundingBox()
    return asm, dict(bbox=(bb.xmin, bb.xmax, bb.zmin, bb.zmax))


def build_cage():
    asm = cq.Assembly(name="cage")
    fcol = cq.Color(0.75, 0.75, 0.78)
    ocol = cq.Color(0.85, 0.20, 0.20)
    bcol = cq.Color(0.60, 0.62, 0.66)
    gcol = cq.Color(0.85, 0.55, 0.15)
    L, W = CAGE_L, CAGE_W
    zb, zt = Z_CAGE_BOT, Z_CAGE_TOP
    ht = TUBE / 2
    # V4 final: the front panel bottom rail is back at the pan rim (no front bay under it any more). The rear panel is
    # the hinged loading gate: there is no fixed rear bottom rail (the rear battery bay lid is under the gate).
    zb_front = zb
    frame = []
    for sy in (-1, 1):
        frame.append(("RAIL_BOT_%s" % ("L" if sy > 0 else "R"), tube(L, "x", 0, sy * (W / 2 - ht), zb + ht)))
        frame.append(("RAIL_TOP_%s" % ("L" if sy > 0 else "R"), tube(L, "x", 0, sy * (W / 2 - ht), zt - ht)))
    frame.append(("RAIL_BOT_FRONT", tube(W - 2 * TUBE, "y", +(L / 2 - ht), 0, zb_front + ht)))
    for sx, tg in ((-1, "REAR"), (1, "FRONT")):
        frame.append(("RAIL_TOP_%s" % tg, tube(W - 2 * TUBE, "y", sx * (L / 2 - ht), 0, zt - ht)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            frame.append(("POST_%s%s" % ("F" if sx > 0 else "R", "L" if sy > 0 else "R"),
                          tube(zt - zb - 2 * TUBE, "z", sx * (L / 2 - ht), sy * (W / 2 - ht), (zb + zt) / 2)))
    for sy in (-1, 1):
        frame.append(("POST_MID_%s" % ("L" if sy > 0 else "R"),
                      tube(zt - zb - 2 * TUBE, "z", 0, sy * (W / 2 - ht), (zb + zt) / 2)))
    frame.append(("ROOF_CROSS_MID", tube(W - 2 * TUBE, "y", 0, 0, zt - ht)))
    # Framed roof opening around the mast stub: two full-width transverse SHS between the roof longitudinals
    # and two short longitudinals closing a square of inner side 2 x OPEN_IN centred on the stub.
    ox0, ox1 = MAST_X - OPEN_OUT + ht, MAST_X + OPEN_OUT - ht          # centre lines of the transverse members
    oy0, oy1 = MAST_Y - OPEN_OUT + ht, MAST_Y + OPEN_OUT - ht
    opening = [("OPEN_X_AFT", tube(W - 2 * TUBE, "y", ox0, 0, zt - ht)),
               ("OPEN_X_FWD", tube(W - 2 * TUBE, "y", ox1, 0, zt - ht)),
               ("OPEN_Y_R", tube(2 * OPEN_IN, "x", MAST_X, oy0, zt - ht)),
               ("OPEN_Y_L", tube(2 * OPEN_IN, "x", MAST_X, oy1, zt - ht))]
    for name, f in frame:
        asm.add(f, name="FRAME_" + name, color=fcol)
    for name, f in opening:
        asm.add(f, name="FRAME_" + name, color=ocol)
    n_frame = len(frame) + len(opening)
    frame_len = CAGE_TUBE_LEN[0]
    # slats: 30x5 flat bar edge-on, 60 mm pitch; any slat that would run inside a frame member is omitted
    n_bars, bar_len_total = 0, 0.0
    xs, x = [], -L / 2 + TUBE + PITCH / 2
    while x < L / 2 - TUBE:
        xs.append(x); x += PITCH
    xs_side = [x for x in xs if abs(x) > ht + BAR_T / 2]          # clear of the mid posts
    bar_h = zt - zb - 2 * TUBE
    for sy in (-1, 1):
        for x in xs_side:
            n_bars += 1; bar_len_total += bar_h
            asm.add(box(BAR_T, BAR_D, bar_h, x, sy * (W / 2 - BAR_D / 2), (zb + zt) / 2),
                    name="SLAT_S%s_%03d" % ("L" if sy > 0 else "R", n_bars), color=bcol)
    ys, y = [], -W / 2 + TUBE + PITCH / 2
    while y < W / 2 - TUBE:
        ys.append(y); y += PITCH
    z0 = zb_front + TUBE
    h = (zt - TUBE) - z0
    for y in ys:
        n_bars += 1; bar_len_total += h
        asm.add(box(BAR_D, BAR_T, h, L / 2 - BAR_D / 2, y, z0 + h / 2), name="SLAT_EF_%03d" % n_bars, color=bcol)
    # rear panel = loading gate, closed
    gparts, g_flen, g_slen = gate_parts(0.0)
    for nm, s, kd in gparts:
        asm.add(s, name=nm, color=gcol if kd not in ("slat", "hood_slat") else bcol)
    frame_len_gate = g_flen
    n_bars += sum(1 for _, _, kd in gparts if kd == "slat"); bar_len_total += g_slen
    roof_y0, roof_y1 = -W / 2 + TUBE, W / 2 - TUBE
    transverse = [0.0, ox0, ox1]
    roof_xs = [x for x in xs if all(abs(x - c) > ht + BAR_T / 2 for c in transverse)]
    cut_slats = []
    for x in roof_xs:
        inside = ox0 + ht < x - BAR_T / 2 and x + BAR_T / 2 < ox1 - ht
        segs = [(roof_y0, oy0 - ht), (oy1 + ht, roof_y1)] if inside else [(roof_y0, roof_y1)]
        if inside:
            cut_slats.append(x)
        for (a, b) in segs:
            n_bars += 1; bar_len_total += b - a
            asm.add(box(BAR_T, b - a, BAR_D, x, (a + b) / 2, zt - BAR_D / 2), name="SLAT_T_%03d" % n_bars, color=bcol)
    # clear gaps around the opening frame (along X between the transverse members and the nearest whole slats)
    gaps = []
    for c in (ox0, ox1):
        near = sorted(roof_xs, key=lambda x: abs(x - c))[0]
        gaps.append(abs(near - c) - ht - BAR_T / 2)
    if cut_slats:
        gaps.append(min(cut_slats) - BAR_T / 2 - (ox0 + ht))
        gaps.append((ox1 - ht) - (max(cut_slats) + BAR_T / 2))
    a_tube = (TUBE ** 2 - (TUBE - 2 * TUBE_T) ** 2) * 1e-6
    frame_len += frame_len_gate
    m_frame = a_tube * frame_len * 1e-3 * RHO_AL
    m_bars = BAR_D * BAR_T * 1e-6 * bar_len_total * 1e-3 * RHO_AL
    info = dict(n_frame=n_frame, frame_len_m=frame_len / 1000, n_bars=n_bars, bar_len_m=bar_len_total / 1000,
                m_frame=m_frame, m_bars=m_bars, m_total=m_frame + m_bars, open_inner=2 * OPEN_IN, open_outer=2 * OPEN_OUT,
                open_gap_stub=OPEN_GAP, open_gap_plate=OPEN_IN - FLANGE / 2, slat_gap_max=max(gaps), n_cut=len(cut_slats),
                zb_front=zb_front, gate_frame_m=frame_len_gate / 1000, gate_slat_m=g_slen / 1000,
                m_gate=a_tube * frame_len_gate * 1e-3 * RHO_AL + BAR_D * BAR_T * 1e-6 * g_slen * 1e-3 * RHO_AL)
    return asm, info


# ---------------------------------------------------------------------------
# 4. V floor pan
# ---------------------------------------------------------------------------
def hp_cells():
    """HULL HARD POINTS: per module-mount station (left side x, mm): the block cell (aft face, fore face) between its bulkheads, the
    bulkhead plates [(x0, x1)] and whether the cell stands in an end-liner zone; the front station's fore bulkhead is the front end
    plate and the rear station's aft one the tow-base backing + rear closure block when a separate bulkhead would leave < 50 mm
    (plate_fe.py hp_cells, same rule; asserted against plate_fe.json)."""
    tb_ = HPG["t_mm"]["bulkhead"]
    x_r, x_f = [mm(v) for v in HPG["x_m"]]
    zf, zr = [mm(v) for v in HPG["liner"]["x_front_m"]], [mm(v) for v in HPG["liner"]["x_rear_m"]]
    bx = MMG["box_bx_mm"]
    out = []
    for xm in MM_X:
        xa, xf = xm - bx / 2, xm + bx / 2
        bh = []
        if x_f - (xf + tb_) < 50.0:
            xf = x_f
        else:
            bh.append((xf, xf + tb_))
        if (xa - tb_) - x_r < 50.0:
            xa = x_r
        else:
            bh.append((xa - tb_, xa))
        inz = lambda a_, b_, z_: z_[0] - 1e-6 <= a_ and b_ <= z_[1] + 1e-6
        lined = HPG["t_mm"]["liner"] > 0 and (inz(xa, xf, zf) or inz(xa, xf, zr))
        out.append(((xa, xf), bh, lined))
    if HPF and HPF.get("ok"):
        assert all(abs(a_ - b_) < 0.06 for (c, _, _), cf in zip(out, HPF["geometry"]["cells_x_mm"]) for a_, b_ in zip(c, cf)), \
            "CAD hard-point cells differ from plate_fe.json: %s / %s" % ([c for c, _, _ in out], HPF["geometry"]["cells_x_mm"])
    return out


def hard_point_parts():
    """HULL HARD POINTS solids (both sides): knee-box top plate and inner web (x from the tow-base backing face to the front end-plate
    inner face), rear closure block (pocket between the rear end plate and the backing face, web to backing), end liners (bottom liner
    on the V plate, side liner on the side strip, from each end support to the end station's inner bulkhead), bulkheads (cell: web
    box-side face to the side strip or side liner, V plate or bottom liner to the top-plate underside) and tapped bolting blocks (on the
    V plate or bottom liner between the bulkheads, t normal to the plate; M16 tapped holes and bolts not modelled). The end stations'
    lined bulkheads / blocks are named PAN_HP_LBH / PAN_HP_LBLK (they stand on the liner, not on the V plate)."""
    out = []
    x_r, x_f = [mm(v) for v in HPG["x_m"]]
    yw0, yw1 = [mm(v) for v in HPG["web_y_m"]]
    y0c, ys = mm(HPG["cell_y_m"][0]), mm(HPG["side_strip_inner_y_m"])
    z_tu, z_tp = [mm(v) for v in HPG["top_z_m"]]
    tbk, tl = HPG["t_mm"]["block"], HPG["t_mm"]["liner"]
    nzv = PAN_HW / math.hypot(PAN_HW, PAN_Z_KNEE - Z_PAN_BOT)
    dzl = tl / nzv
    cl = HPG["rear_closure"]
    ycl1 = mm(cl["y_m"][1])
    xcl0, xcl1 = [mm(v) for v in cl["x_m"]]
    ext = lambda pts, xa, xb: cq.Workplane("YZ").polyline(pts).close().extrude(xb - xa).translate((xa, 0, 0))
    cells = hp_cells()
    zones = [("F", [mm(v) for v in HPG["liner"]["x_front_m"]]), ("R", [mm(v) for v in HPG["liner"]["x_rear_m"]])] if tl > 0 else []
    for sy, tg in ((1, "L"), (-1, "R")):
        Y = lambda y: sy * y
        out.append(("PAN_HP_TOP_%s" % tg, box_span(x_r, x_f, *sorted((Y(yw0), Y(ys))), z_tu, z_tp)))
        out.append(("PAN_HP_WEB_%s" % tg, ext([(Y(yw0), v_inner_z(yw0)), (Y(yw1), v_inner_z(yw1)), (Y(yw1), z_tu), (Y(yw0), z_tu)], x_r, x_f)))
        out.append(("PAN_HP_CLOSURE_%s" % tg, ext([(Y(yw0), v_inner_z(yw0)), (Y(ycl1), v_inner_z(ycl1)), (Y(ycl1), z_tp), (Y(yw0), z_tp)], xcl0, xcl1)))
        for zn, (za, zb) in zones:
            out.append(("PAN_HP_LINER_B%s_%s" % (zn, tg), ext([(Y(y0c), v_inner_z(y0c)), (Y(ys), v_inner_z(ys)), (Y(ys), v_inner_z(ys) + dzl),
                                                              (Y(y0c), v_inner_z(y0c) + dzl)], za, zb)))
            out.append(("PAN_HP_LINER_S%s_%s" % (zn, tg), box_span(za, zb, *sorted((Y(ys - tl), Y(ys))), v_inner_z(ys) + dzl, z_tu)))
        for k, ((xa, xf), bhs, lined) in enumerate(cells):
            yo, dz = (ys - tl, dzl) if lined else (ys, 0.0)
            cell_pts = [(Y(y0c), v_inner_z(y0c) + dz), (Y(yo), v_inner_z(yo) + dz), (Y(yo), z_tu), (Y(y0c), z_tu)]
            blk_pts = [(Y(y0c), v_inner_z(y0c) + dz), (Y(yo), v_inner_z(yo) + dz), (Y(yo), v_inner_z(yo) + dz + tbk / nzv),
                       (Y(y0c), v_inner_z(y0c) + dz + tbk / nzv)]
            pre = "PAN_HP_L" if lined else "PAN_HP_"
            for b0, b1 in bhs:
                out.append(("%sBH_%d%s_%s" % (pre, k + 1, "F" if b0 >= xf - 1e-6 else "A", tg), ext(cell_pts, b0, b1)))
            out.append(("%sBLK_%d_%s" % (pre, k + 1, tg), ext(blk_pts, xa, xf)))
    return out


def register_hard_point_plates():
    """HULL HARD POINTS plates into PLATES (DXF + schedule)"""
    x_r, x_f = [mm(v) for v in HPG["x_m"]]
    L = x_f - x_r
    yw0, yw1 = [mm(v) for v in HPG["web_y_m"]]
    y0c, ys = mm(HPG["cell_y_m"][0]), mm(HPG["side_strip_inner_y_m"])
    z_tu, z_tp = [mm(v) for v in HPG["top_z_m"]]
    T = HPG["t_mm"]
    tl = T["liner"]
    nzv = PAN_HW / math.hypot(PAN_HW, PAN_Z_KNEE - Z_PAN_BOT)
    th = HPF["weld_throats_mm"] if HPF and HPF.get("ok") else {}
    wt = HPF["details"].get("weld_types", {}) if HPF and HPF.get("ok") else {}
    add_plate("PAN_HP_TOP", "S355", T["top"], rect(L, ys - yw0), count=2, group="hardpoint",
              note="HULL HARD POINTS knee-box top plate, top face Z %.0f, |Y| %.0f..%.0f; to the side strip: %s; to the web: %s (a %s); to the end "
                   "supports: %s; slot welds to the bulkheads (not credited) (plate_fe.json hull_hard_points)"
                   % (z_tp, yw0, ys, wt.get("seam_top_plate_to_side_strip"), wt.get("seam_top_plate_to_web"), th.get("seam_top_plate_to_web"),
                      wt.get("top_plate_end")))
    add_plate("PAN_HP_WEB", "S355", T["web"], rect(L, z_tu - v_inner_z(yw0)), count=2, group="hardpoint",
              note="HULL HARD POINTS knee-box inner web |Y| %.0f..%.0f (11 mm outboard of the under-floor bay), foot bevelled to the V plate; "
                   "double fillet a %s to the V plate" % (yw0, yw1, th.get("seam_web_to_V_plate")))
    cl = HPG["rear_closure"]
    ycl1 = mm(cl["y_m"][1])
    add_plate("PAN_HP_CLOSURE", "S355", mm(cl["t_m"]), [(0, v_inner_z(yw0) - Z_PAN_BOT), (ycl1 - yw0, v_inner_z(ycl1) - Z_PAN_BOT), (ycl1 - yw0, z_tp - Z_PAN_BOT),
                                                       (0, z_tp - Z_PAN_BOT)], count=2, group="hardpoint",
              note="HULL HARD POINTS rear closure block in the pocket between the rear end plate and the tow-base backing face, |Y| %.0f..%.0f, "
                   "flush with the backing face (knee-box rear end)" % (yw0, ycl1))
    if tl > 0:
        for zn, ln_ in (("F", HPG["liner"]["len_m"][0]), ("R", HPG["liner"]["len_m"][1])):
            add_plate("PAN_HP_LINER_B%s" % zn, "S355", tl, rect(mm(ln_), HPG["liner"]["area_bottom_m2"] * 1e6 / tl), count=2, group="hardpoint",
                      note="HULL HARD POINTS %s end liner on the V plate inside the knee box (web face to side strip), single fillets a %s at its "
                           "edges and ends" % ("front" if zn == "F" else "rear", th.get("liner_edges_and_ends")))
            add_plate("PAN_HP_LINER_S%s" % zn, "S355", tl, rect(mm(ln_), z_tu - (v_inner_z(ys) + tl / nzv)), count=2, group="hardpoint",
                      note="HULL HARD POINTS %s end liner on the side strip inside the knee box (bottom liner to top plate)" % ("front" if zn == "F" else "rear"))
    cth = PAN_HW / math.hypot(PAN_HW, PAN_Z_KNEE - Z_PAN_BOT)
    sx_, sy_ = MMG["bolt_sx_mm"], MMG["bolt_sy_mm"]
    s_b = (mm(MMG["bolt_centroid_yz_m"][0]) - y0c) / cth
    cells = hp_cells()
    for lined in (False, True):
        yo, dz = (ys - tl, tl / nzv) if lined else (ys, 0.0)
        cell = [(0, v_inner_z(y0c) + dz - Z_PAN_BOT), (yo - y0c, v_inner_z(yo) + dz - Z_PAN_BOT), (yo - y0c, z_tu - Z_PAN_BOT), (0, z_tu - Z_PAN_BOT)]
        nbh = sum(len(b) for _, b, lin in cells if lin == lined)
        if nbh:
            add_plate("PAN_HP_%sBH" % ("L" if lined else ""), "S355", T["bulkhead"], cell, count=2 * nbh, group="hardpoint",
                      note="HULL HARD POINTS bulkhead in the knee box at the module-mount stations%s, double fillets a %s to its three walls"
                           % (" (end-liner zone, on the liner)" if lined else "", th.get("bulkhead_to_V_plate_side_strip_web")))
    for k, ((xa, xf), _, lined) in enumerate(cells):
        wb = mm(HPG["block_width_slope_lined_m"] if lined else HPG["block_width_slope_m"])
        xm = MM_X[k]
        holes = [(xm + dx - xa, s_b + ds, 7.0) for dx in (-sx_ / 2, sx_ / 2) for ds in (-sy_ / 2 / cth, sy_ / 2 / cth)]
        add_plate("PAN_HP_%sBLK_%d" % ("L" if lined else "", k + 1), "S355", T["block"], rect(xf - xa, wb), count=2, group="hardpoint", circles=holes,
                  note="HULL HARD POINTS tapped bolting block, station %d%s, 4 x M16 tapped through (tap drill 14, drilled through the V-plate%s and seat "
                       "holes after welding; bolts thread in from below); single fillet a %s on its top edges to the bulkheads / end support"
                       % (k + 1, " (on the end liner)" if lined else "", ", liner" if lined else "", th.get("block_to_bulkheads")))


def build_floor_pan():
    asm = cq.Assembly(name="floor_pan")
    col = cq.Color(0.55, 0.58, 0.60)
    bcol = cq.Color(0.79, 0.64, 0.15)
    t = PAN_T
    inner_len = PAN_L - 2 * t
    dy, dz = PAN_HW, PAN_Z_KNEE - Z_PAN_BOT
    ln = math.hypot(dy, dz)
    ny, nz = dz / ln, dy / ln
    # V4 final: each sloped plate is trimmed at the keel plane (Y = 0) and at the inner face of the side strip
    # (|Y| = PAN_HW - t), so the two V plates and the side strips butt without overlapping.
    slope = dz / dy
    yk = PAN_HW - t
    dz_in = t / nz                                        # vertical offset of the inner face above the outer face
    for sy, tag in ((-1, "R"), (1, "L")):
        pts = [(sy * yk, Z_PAN_BOT + yk * slope), (0.0, Z_PAN_BOT), (0.0, Z_PAN_BOT + dz_in),
               (sy * yk, Z_PAN_BOT + yk * slope + dz_in)]
        asm.add(cq.Workplane("YZ").polyline(pts).close().extrude(inner_len / 2, both=True), name="PAN_V_%s" % tag, color=col)
        lv = math.hypot(yk, yk * slope)
        add_plate("PAN_V_%s" % tag, "S355", t, rect(inner_len, lv), group="pan",
                  note="sloped V plate, slope length %.1f (keel to side strip)" % lv)
        asm.add(box(inner_len, t, PAN_SIDE_DROP, 0, sy * (PAN_HW - t / 2), (PAN_Z_KNEE + Z_PAN_TOP) / 2),
                name="PAN_SIDE_%s" % tag, color=col)
        add_plate("PAN_SIDE_%s" % tag, "S355", t, rect(inner_len, PAN_SIDE_DROP), group="pan", note="vertical side strip")
    prof = [(-PAN_HW, Z_PAN_TOP), (-PAN_HW, PAN_Z_KNEE), (0.0, Z_PAN_BOT), (PAN_HW, PAN_Z_KNEE), (PAN_HW, Z_PAN_TOP)]
    for sx, tag in ((1, "F"), (-1, "R")):
        ep = cq.Workplane("YZ").polyline(prof).close().extrude(t / 2, both=True).translate((sx * (PAN_L / 2 - t / 2), 0, 0))
        if sx < 0:          # FINAL PASS: the tow-frame ties pass through cut-outs in the rear end plate onto the backing plates
            ty_, tz_ = [mm(v) for v in RTF["tie_y_m"]], [mm(v) for v in RTF["tie_z_m"]]
            for sy in (1, -1):
                y0, y1 = sorted((sy * ty_[0], sy * ty_[1]))
                ep = ep.cut(box_span(-PAN_L / 2 - 1, -PAN_L / 2 + t + 1, y0, y1, tz_[0], tz_[1]))
        asm.add(ep, name="PAN_END_%s" % tag, color=col)
    add_plate("PAN_END_F", "S355", t, [(y + PAN_HW, z - Z_PAN_BOT) for (y, z) in prof], count=1, group="pan",
              note="pentagon end plate, vertical, front")
    _ty, _tz = [mm(v) for v in RTF["tie_y_m"]], [mm(v) for v in RTF["tie_z_m"]]
    _holes = [[(sy * yv + PAN_HW, zv - Z_PAN_BOT) for yv, zv in ((_ty[0], _tz[0]), (_ty[1], _tz[0]), (_ty[1], _tz[1]), (_ty[0], _tz[1]))]
              for sy in (1, -1)]
    add_plate("PAN_END_R", "S355", t, [(y + PAN_HW, z - Z_PAN_BOT) for (y, z) in prof], holes=_holes, count=1, group="pan",
              note="pentagon end plate, vertical, rear: 2 cut-outs %.0f x %.0f for the tow-frame ties (FINAL PASS)" % (_ty[1] - _ty[0], _tz[1] - _tz[0]))
    _bo = [(mm(y), mm(z)) for y, z in TBB["backing_outline_yz_m"]]
    add_plate("PAN_TB_BACKING", "S355", mm(TBB["backing_t_m"]), [(y - _bo[0][0], z - _bo[0][1]) for y, z in _bo], count=2, group="tow",
              note="FINAL PASS tie-base backing plate (EN 10164 Z35) in the pan corner pocket behind the rear end plate; the tie is welded "
                   "all round to it through the end-plate cut-out; double fillets to the side strip, V plate, chord and end plate "
                   "(plate_fe.json tow_base)")
    _cy = [mm(v) for v in TBB["chord_y_m"]]
    add_plate("PAN_TB_CHORD", "S355", TBB["chord_mm"][1], rect(_cy[1] - _cy[0], TBB["chord_mm"][0]), count=1, group="tow",
              note="FINAL PASS top chord flat along the rear end plate's top edge between the side strips (plate_fe.json tow_base)")
    if HPG:                 # HULL HARD POINTS (owner decision on D-49): spec.json chassis.hull_hard_points, plate_fe.json hull_hard_points
        hcol = cq.Color(0.20, 0.45, 0.70)
        for nm, shp in hard_point_parts():
            asm.add(shp, name=nm, color=hcol)
        register_hard_point_plates()
    bay_len, z_bot, y_c = UFB["len"], UFB["z_bot"], UFB["y_c"]
    if y_c - BAY_W / 2 < 20:
        raise SystemExit("battery bays overlap the keel: y_c=%s BAY_W=%s" % (y_c, BAY_W))
    # V5 final: one bay per side over the full length (the torsion springs that split them are gone)
    for sy, tag in ((-1, "R"), (1, "L")):
        for k, (a, b) in enumerate(BAY_SEGS):
            asm.add(box_span(a, b, sy * y_c - BAY_W / 2, sy * y_c + BAY_W / 2, z_bot, z_bot + BAY_H),
                    name="BATT_BAY_%s" % tag, color=bcol)
    # CAD FINDINGS CLOSED (owner decision 5): rear tow frame (2 RHS ties in the slots beside the rear bay, welded to the hull rear
    # end plate; RHS cross beam behind the bay; cap plate and HORIZONTAL lug at each tie end). The V5 vertical lugs in the slot are
    # removed (any shackle on them reached the band).
    tcol = cq.Color(0.85, 0.2, 0.2)
    for nm, shp in rear_tow_parts():
        asm.add(shp, name=nm, color=tcol)
    lug_pts = lug_outline2(RT_LUG_R, RT_LUG_W, RT_LUG_R)
    add_plate("TOW_EYE_REAR", "S355", RT_LUG_T, lug_pts, count=2, group="tow", circles=[(RT_LUG_R, RT_LUG_W / 2, RT_LUG_D0 / 2)],
              note="rear tow-eye lug, HORIZONTAL (pulls within +-10 deg in its plane), hole %g, Type A (structural.json "
                   "tow_eyes.rear_tow_frame.lug), double fillet to the tie end cap" % RT_LUG_D0)
    cy = [mm(v) for v in RTF["cap_y_m"]]
    add_plate("RTOW_CAP", "S355", RT_CAP_T, rect(cy[1] - cy[0], RT_TIE[1]), count=2, group="tow",
              note="rear tow-frame tie end cap, Z-quality plate (EN 10164 Z35): closes the tie and carries the lug welded on its "
                   "outer face (structural.json tow_eyes.rear_tow_frame cap checks); all-round fillet to the tie end")
    add_section("RTOW_TIE", "S355", "RHS %gx%gx%g" % tuple(RT_TIE), mm(RTF["tie_len_m"]), _rhs_kg(RT_TIE, mm(RTF["tie_len_m"])), 2,
                "rear tow-frame tie in the slot beside the rear bay, welded all round to the hull rear end plate", group="tow")
    add_section("RTOW_BEAM", "S355", "RHS %gx%gx%g" % tuple(RT_BEAM), 2 * mm(RTF["tie_y_m"][0]), _rhs_kg(RT_BEAM, 2 * mm(RTF["tie_y_m"][0])), 1,
                "rear tow-frame cross beam behind the rear bay (10 mm gap), welded all round to the tie inner faces", group="tow")
    info = dict(bay_y_centre=y_c, bay_y_outboard=y_c + BAY_W / 2, bay_z=(z_bot, Z_PAN_TOP), bay_len=bay_len,
                slope_len=ln, span=PAN_SPAN, bay_segs=BAY_SEGS, bay_vol_l=UFB_VOL_L)
    return asm, info


def lug_outline(a_len):
    """flat lug: base edge on the plate (x = 0), hole centre at x = a_len, round end r TOW_R clipped to the width"""
    a0 = math.asin(-TOW_B / 2 / TOW_R)
    return [(0, 0), (a_len, 0)] + [(a_len + TOW_R * math.cos(t), TOW_B / 2 + TOW_R * math.sin(t))
                                   for t in [a0 + i * (-2 * a0) / 12 for i in range(13)]] + [(0, TOW_B)]


def lug_outline2(a_len, B, R):
    """flat lug outline (general): base edge on the plate (x = 0), hole centre at x = a_len, round end r R clipped to width B"""
    a0 = math.asin(-B / 2 / R)
    return [(0, 0), (a_len, 0)] + [(a_len + R * math.cos(t), B / 2 + R * math.sin(t)) for t in [a0 + i * (-2 * a0) / 12 for i in range(13)]] + [(0, B)]


def _rhs_kg(sec, L):
    b, h, t = sec
    return (b * h - (b - 2 * t) * (h - 2 * t)) * L * 1e-9 * RHO_STEEL


def rear_tow_parts():
    """CAD FINDINGS CLOSED: rear tow frame solids (left and right), geometry from spec.json chassis.rear_tow_frame (calc.py
    rear_tow_frame, sections sized in structural.py). Ties: RHS along X; beam: RHS along Y between the tie inner faces; caps; lugs
    horizontal (thickness in Z), hole axis vertical."""
    out = []
    ty, tz, tx = [mm(v) for v in RTF["tie_y_m"]], [mm(v) for v in RTF["tie_z_m"]], [mm(v) for v in RTF["tie_x_m"]]
    b_, h_, t_ = RT_TIE
    for sy, tg in ((1, "L"), (-1, "R")):
        y0, y1 = sorted((sy * ty[0], sy * ty[1]))
        tie = box_span(tx[0], tx[1], y0, y1, tz[0], tz[1]).cut(box_span(tx[0] - 1, tx[1] + 1, y0 + t_, y1 - t_, tz[0] + t_, tz[1] - t_))
        out.append(("RTOW_TIE_%s" % tg, tie))
        cx, cy = [mm(v) for v in RTF["cap_x_m"]], sorted((sy * mm(RTF["cap_y_m"][0]), sy * mm(RTF["cap_y_m"][1])))
        out.append(("RTOW_CAP_%s" % tg, box_span(cx[0], cx[1], cy[0], cy[1], tz[0], tz[1])))
        yl, lz = mm(RTF["lug_y_m"]), [mm(v) for v in RTF["lug_z_m"]]
        pts = [(cx[0] - px, sy * (yl - RT_LUG_W / 2 + py)) for px, py in lug_outline2(RT_LUG_R, RT_LUG_W, RT_LUG_R)]
        lug = cq.Workplane("XY").polyline(pts).close().extrude(lz[1] - lz[0]).translate((0, 0, lz[0]))
        lug = lug.cut(cyl_z(RT_LUG_D0 / 2, lz[0] - 1, lz[1] + 1, mm(RTF["lug_hole_x_m"]), sy * yl))
        out.append(("TOW_EYE_R%s" % tg, lug))
    bx_, bz_, by_ = [mm(v) for v in RTF["beam_x_m"]], [mm(v) for v in RTF["beam_z_m"]], [mm(v) for v in RTF["beam_y_m"]]
    bb, bh, bt = RT_BEAM
    beam = box_span(bx_[0], bx_[1], by_[0], by_[1], bz_[0], bz_[1]).cut(box_span(bx_[0] + bt, bx_[1] - bt, by_[0] - 1, by_[1] + 1, bz_[0] + bt, bz_[1] - bt))
    out.append(("RTOW_BEAM", beam))
    # FINAL PASS (owner decision 1): backing plates in the pan corner pockets (outline y-z from the model, t_b along +X from the end-plate
    # inner face) and the full-width top chord along the end plate's top edge
    bx0, bx1 = [mm(v) for v in TBB["backing_x_m"]]
    for sy, tg in ((1, "L"), (-1, "R")):
        pts = [(sy * mm(y), mm(z)) for y, z in TBB["backing_outline_yz_m"]]
        out.append(("PAN_TB_BACKING_%s" % tg, cq.Workplane("YZ").polyline(pts).close().extrude(bx1 - bx0).translate((bx0, 0, 0))))
    cx_, cy_, cz_ = [mm(v) for v in TBB["chord_x_m"]], [mm(v) for v in TBB["chord_y_m"]], [mm(v) for v in TBB["chord_z_m"]]
    out.append(("PAN_TB_CHORD", box_span(cx_[0], cx_[1], cy_[0], cy_[1], cz_[0], cz_[1])))
    return out


# ---------------------------------------------------------------------------
# 5. Front module (V5): deck, rails, adapter flats, genset envelope (skid incl.), guard (structural.json members),
#    winch cradle + low-profile winch, fairlead, exhaust; cooling kit and fuel tank inside the cage front standoff;
#    FPV net cover envelope
# ---------------------------------------------------------------------------
RHO["6082-T6"] = RHO_AL


def shs_span(axis, x0, x1, y0, y1, z0, z1, a, t):
    """square hollow section a x a x t filling the box given by its extents (the long axis is 'axis')."""
    outer = box_span(x0, x1, y0, y1, z0, z1)
    d = {"x": (x1 - x0 + 2, a - 2 * t, a - 2 * t), "y": (a - 2 * t, y1 - y0 + 2, a - 2 * t),
         "z": (a - 2 * t, a - 2 * t, z1 - z0 + 2)}[axis]
    return outer.cut(box(*d, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def channel_y(x0, x1, y0, y1, z0, z1, t, open_dir):
    """C channel running along Y: web vertical at the x side opposite open_dir, flanges top and bottom."""
    c = box_span(x0, x1, y0, y1, z0, z1)
    if open_dir > 0:
        return c.cut(box_span(x0 + t, x1 + 1, y0 - 1, y1 + 1, z0 + t, z1 - t))
    return c.cut(box_span(x0 - 1, x1 - t, y0 - 1, y1 + 1, z0 + t, z1 - t))


def pipe_y(od, t, y0, y1, cx, cz):
    return (cq.Workplane("XZ").center(cx, cz).circle(od / 2).circle(od / 2 - t).extrude(-(y1 - y0))
            .translate((0, y0, 0)))


def front_layout():
    """all front-module extents (mm), shared by the builder, the drawings and the checks"""
    L = {}
    xh, xf = X_REF_FRONT, X_FRONT_END
    zd = Z_DECK_TOP
    L["deck"] = (xh, xf, -FM_DECK_W / 2, FM_DECK_W / 2, GC, zd)
    L["rails"] = (xh, X_POST_F, FM_RAIL_Y, FM_RAIL_Y + FM_RAIL[0], zd, Z_RAIL_TOP)
    L["gen"] = (X_GEN_R, X_GEN_F, -GEN_W / 2, GEN_W / 2, Z_GEN_BOT, Z_GEN_TOP)
    L["adapt"] = [(xc - ADAPT[1] / 2, xc + ADAPT[1] / 2, -ADAPT[0] / 2, ADAPT[0] / 2, GEN_Z0, Z_GEN_BOT) for xc in X_ADAPT]
    # guard: front posts SHS 60x4 standing ON the module rails (RE-BASELINE rail 80 wide: post flush with the rail inner
    # face, guard outer plane GUARD_YO = 500; the rail stands 20 mm proud outboard), ahead of the genset
    L["post_f"] = (X_GUARD_R, X_POST_F, FM_RAIL_Y, GUARD_YO, Z_RAIL_TOP, Z_GUARD_TOP)
    # front rails SHS 70x4 between the post inner faces; the fairlead sits between the bottom and mid rails
    fz0, fz1 = Z_FAIRLEAD - FAIRLEAD_H / 2, Z_FAIRLEAD + FAIRLEAD_H / 2
    L["fairlead"] = (X_FAIRLEAD_MODEL - FAIRLEAD_L / 2, X_FAIRLEAD_MODEL + FAIRLEAD_L / 2, -FAIRLEAD_W / 2, FAIRLEAD_W / 2, fz0, fz1)
    L["rail_bot"] = (X_GUARD_R, X_FRONT_END, -FM_RAIL_Y, FM_RAIL_Y, fz0 - FR_A, fz0)
    L["rail_mid"] = (X_GUARD_R, X_FRONT_END, -FM_RAIL_Y, FM_RAIL_Y, fz1, fz1 + FR_A)
    L["rail_top"] = (X_GUARD_R, X_GUARD_R + TR_A, -FM_RAIL_Y, FM_RAIL_Y, Z_GEN_TOP, Z_GUARD_TOP)
    # aft posts SHS 40x3 on the rails, outboard half of the rail, 10 mm ahead of the rear adapter flat
    ax0 = X_ADAPT[0] + ADAPT[1] / 2 + FM_GAP
    L["post_a"] = (ax0, ax0 + AP_A, GUARD_YO - AP_A, GUARD_YO, Z_RAIL_TOP, Z_GUARD_TOP)
    L["top_long"] = (ax0 + AP_A, X_GUARD_R, GUARD_YO - TL_A, GUARD_YO, Z_GEN_TOP, Z_GUARD_TOP)
    # winch cradle: 2 channels across between the rail inner webs (end plates on the webs), top plate, on the deck
    yi = FM_RAIL_Y - CR_END_T
    ch, cb, ct = CR_CH
    L["cr_ch"] = [(xc - cb / 2, xc + cb / 2, -yi, yi, zd, zd + ch, s) for xc, s in
                  ((CR_X - CR_FEET_SX / 2, -1), (CR_X + CR_FEET_SX / 2, +1))]
    L["cr_top"] = (CR_X - CR_TOP[0] / 2, CR_X + CR_TOP[0] / 2, -yi, yi, zd + ch, zd + ch + CR_TOP[1])
    L["cr_end"] = [(xc - ch / 2, xc + ch / 2, *sorted((sy * yi, sy * FM_RAIL_Y)), zd, zd + CR_END_H)
                   for xc in (CR_X - CR_FEET_SX / 2, CR_X + CR_FEET_SX / 2) for sy in (-1, 1)]
    wz0 = L["cr_top"][5]
    L["winch"] = (CR_X - WINCH_L / 2, CR_X + WINCH_L / 2, -WINCH_W / 2, WINCH_W / 2, wz0, wz0 + WINCH_H)
    # cooling kit (unchanged) and fuel tank inside the cage front standoff, on the deck
    cx0 = xh + 10
    L["cool"] = (cx0, cx0 + COOL_L, -(FM_RAIL_Y - 10), -(FM_RAIL_Y - 10) + COOL_W, zd, zd + COOL_H)
    tx0 = xh + (X_CAGE_F_INNER - xh - TANK_X) / 2
    ty0 = L["cool"][3] + TIGHT
    L["tank"] = (tx0, tx0 + TANK_X, ty0, ty0 + TANK_Y, zd, zd + TANK_Z)
    # exhaust: from the genset left face to an outlet outside the left net side, at the model height; X as close to the
    # model X as the front posts allow (25 mm)
    ex = min(EXH_MODEL[0], X_GUARD_R - EXH_OD / 2 - TIGHT)
    L["exh"] = (ex, GEN_W / 2, FM_RAIL_Y + FM_RAIL[0] + NET_T + TIGHT, EXH_MODEL[2])   # x, y0, y1 (outlet), z
    # FPV net envelope
    yo = FM_RAIL_Y + FM_RAIL[0]                           # 520 outer face of the rails (net outside them)
    L["net_top"] = (CAGE_L / 2, xf, -(yo + NET_T), yo + NET_T, Z_GUARD_TOP, Z_GUARD_TOP + NET_T)
    L["net_front"] = (X_GUARD_R - NET_T, X_GUARD_R, -FM_RAIL_Y, FM_RAIL_Y, zd, Z_GUARD_TOP)
    L["net_side"] = [(CAGE_L / 2, xf, *sorted((sy * yo, sy * (yo + NET_T))), zd, Z_GUARD_TOP) for sy in (1, -1)]
    L["net_skirt"] = [(xh, CAGE_L / 2, *sorted((sy * yo, sy * (yo + NET_T))), zd, Z_CAGE_BOT) for sy in (1, -1)]
    # front tow-eye end cap (left; mirror for the right) and the net slit around it (10 mm clear)
    L["tow_cap"] = (X_POST_F, X_POST_F + TOW_CAP_T, FM_RAIL_Y, FM_RAIL_Y + TOW_CAP_W, zd, Z_RAIL_TOP)
    L["net_slit"] = (X_POST_F - TOW_SLIT, xf, zd - 1, Z_RAIL_TOP + TOW_SLIT)
    L["tow_lug"] = (X_POST_F + TOW_CAP_T, X_TOW_F + TOW_R, FM_RAIL_Y + (TOW_CAP_W - TOW_B) / 2,
                    FM_RAIL_Y + (TOW_CAP_W + TOW_B) / 2, Z_TOW_F - TOW_T / 2, Z_TOW_F + TOW_T / 2)
    return L


def mirror_y(e, sy):
    return (e[0], e[1], *sorted((sy * e[2], sy * e[3])), e[4], e[5])


def front_tow_lug(sy):
    """horizontal lug plate (thickness in Z) on the rail end cap front face, hole axis vertical"""
    x0, x1, y0, y1, z0, z1 = FL["tow_lug"]
    a_len = X_TOW_F - x0
    pts = [(x0 + px, y0 + py) for px, py in lug_outline(a_len)]
    lug = cq.Workplane("XY").polyline(pts).close().extrude(TOW_T).translate((0, 0, z0))
    lug = lug.cut(cyl_z(TOW_D0 / 2, z0 - 1, z1 + 1, X_TOW_F, (y0 + y1) / 2))
    return lug.mirror("XZ") if sy < 0 else lug


FL = front_layout()


def build_front_module():
    asm = cq.Assembly(name="front_module")
    scol = cq.Color(0.40, 0.40, 0.40)
    gcol = cq.Color(0.30, 0.33, 0.30)
    L = FL
    asm.add(box_span(*L["deck"]), name="FM_DECK", color=scol)
    add_plate("FM_DECK", "6082-T6", FM_DECK_T, rect(L["deck"][1] - L["deck"][0], FM_DECK_W), group="front",
              note="front-module deck, bolted to the rails (no Al-steel weld); model deck %d x %d" % (FM_DECK_L_MODEL, FM_DECK_W))
    rw, rh, rt = FM_RAIL
    x0, x1, y0, y1, z0, z1 = L["rails"]
    for sy, tg in ((1, "L"), (-1, "R")):
        ya, yb = sorted((sy * y0, sy * y1))
        r = box_span(x0, x1, ya, yb, z0, z1).cut(box_span(x0 - 1, x1 + 1, ya + rt, yb - rt, z0 + rt, z1 - rt))
        asm.add(r, name="FM_RAIL_%s" % tg, color=scol)
    # front tow eyes at the rail tips (structural.json front_module.tow_eye_rails, tow_eyes.lug.front_lugs): 12 mm end
    # cap on each rail tip, at least the lug width (64) wide on the 60 mm rail, so it stands 4 mm proud of the rail
    # outer face (inner face flush with the rail inner face, where the guard front rails butt on it); lug plate
    # horizontal at the rail centroid height, hole at the published x
    rcol = cq.Color(0.85, 0.2, 0.2)
    for sy, tg in ((1, "L"), (-1, "R")):
        asm.add(box_span(*mirror_y(L["tow_cap"], sy)), name="TOW_CAP_%s" % tg, color=rcol)
        asm.add(front_tow_lug(sy), name="TOW_EYE_F%s" % tg, color=rcol)
    add_plate("TOW_END_CAP", "S355", TOW_CAP_T, rect(TOW_CAP_W, FM_RAIL[1]), count=2, group="tow",
              note="front tow-eye end cap on the module rail tip, %g wide on the %g rail (lug %g)" % (TOW_CAP_W, FM_RAIL[0], TOW_B))
    add_plate("TOW_EYE_FRONT", "S355", TOW_T, lug_outline(X_TOW_F - L["tow_cap"][1]), count=2, group="tow",
              circles=[(X_TOW_F - L["tow_cap"][1], TOW_B / 2, TOW_D0 / 2)],
              note="front tow-eye lug, HORIZONTAL on the rail end cap, hole %d at X %.0f (model x_eye)" % (TOW_D0, X_TOW_F))
    for i, a in enumerate(L["adapt"]):
        asm.add(box_span(*a), name="GENSET_ADAPTER_FLAT_%d" % (i + 1), color=scol)
    add_plate("GENSET_ADAPTER_FLAT", "S355", ADAPT[2], rect(ADAPT[0], ADAPT[1]), count=2, group="front",
              note="S355 flat across both rails, genset skid on top (x = genset centre +-%d)" % ADAPT_DX)
    asm.add(box_span(*L["gen"]), name=GEN_NAME, color=cq.Color(0.70, 0.36, 0.16))
    # guard
    for sy, tg in ((1, "L"), (-1, "R")):
        def mir(e):
            return (e[0], e[1], *sorted((sy * e[2], sy * e[3])), e[4], e[5])
        a, t = GUARD_SEC["front_posts"]
        asm.add(shs_span("z", *mir(L["post_f"]), a, t), name="GUARD_POST_F_%s" % tg, color=gcol)
        a, t = GUARD_SEC["aft_posts"]
        asm.add(shs_span("z", *mir(L["post_a"]), a, t), name="GUARD_POST_A_%s" % tg, color=gcol)
        a, t = GUARD_SEC["top_longitudinals"]
        asm.add(shs_span("x", *mir(L["top_long"]), a, t), name="GUARD_TOP_%s" % tg, color=gcol)
    for tg, key, mem in (("BOT", "rail_bot", "front_rail_bot"), ("MID", "rail_mid", "front_rail_mid"),
                         ("TOP", "rail_top", "front_rail_top")):
        a, t = GUARD_SEC[mem]
        asm.add(shs_span("y", *L[key], a, t), name="GUARD_RAIL_%s" % tg, color=gcol)
    # winch cradle and winch
    ccol = cq.Color(0.25, 0.25, 0.35)
    for i, (a0, a1, b0, b1, c0, c1, sd) in enumerate(L["cr_ch"]):
        asm.add(channel_y(a0, a1, b0, b1, c0, c1, CR_CH[2], sd), name="CRADLE_CHANNEL_%d" % (i + 1), color=ccol)
    asm.add(box_span(*L["cr_top"]), name="CRADLE_TOP_PLATE", color=ccol)
    for i, e in enumerate(L["cr_end"]):
        asm.add(box_span(*e), name="CRADLE_END_PLATE_%d" % (i + 1), color=ccol)
    add_plate("CRADLE_TOP_PLATE", "S355", CR_TOP[1], rect(L["cr_top"][3] - L["cr_top"][2], CR_TOP[0]), group="front",
              note="winch cradle top plate, winch base")
    add_plate("CRADLE_END_PLATE", "S355", CR_END_T, rect(CR_CH[0], CR_END_H), count=4, group="front",
              note="cradle end plate on the rail inner web, 2 x M12 through-bolts")
    asm.add(box_span(*L["winch"]), name="WINCH_2T", color=cq.Color(0.15, 0.15, 0.15))
    asm.add(box_span(*L["fairlead"]), name="FAIRLEAD", color=cq.Color(0.55, 0.55, 0.55))
    asm.add(box_span(*L["cool"]), name="COOLING_KIT", color=cq.Color(0.20, 0.60, 0.55))
    asm.add(box_span(*L["tank"]), name="FUEL_TANK", color=cq.Color(0.80, 0.70, 0.10))
    ex, ey0, ey1, ez = L["exh"]
    asm.add(pipe_y(EXH_OD, EXH_T, ey0, ey1, ex, ez), name="EXHAUST_PIPE", color=cq.Color(0.6, 0.3, 0.3))
    ncol = cq.Color(0.35, 0.55, 0.30)
    asm.add(box_span(*L["net_top"]), name="FPV_NET_TOP", color=ncol)
    asm.add(box_span(*L["net_front"]), name="FPV_NET_FRONT", color=ncol)
    for e, tg in zip(L["net_side"], ("L", "R")):
        n = box_span(*e)
        if tg == "L":                                     # exhaust passes through the left side net, 25 mm ring
            n = n.cut(cq.Workplane("XZ").center(ex, ez).circle(EXH_OD / 2 + TIGHT).extrude(-50).translate((0, e[2] - 20, 0)))
        n = n.cut(box_span(*L["net_slit"][:2], e[2] - 1, e[3] + 1, *L["net_slit"][2:]))   # slit at the tow-eye cap
        asm.add(n, name="FPV_NET_SIDE_%s" % tg, color=ncol)
    for e, tg in zip(L["net_skirt"], ("L", "R")):
        asm.add(box_span(*e), name="FPV_NET_SKIRT_%s" % tg, color=ncol)
    return asm, dict(L)


# ---------------------------------------------------------------------------
# 5a. Rear module (owner decisions 2 and 3): rear battery bay box + fire barrier; fibre spool on the capsule roof
# ---------------------------------------------------------------------------
def build_rear_module():
    asm = cq.Assembly(name="rear_module")
    acol = cq.Color(0.45, 0.50, 0.55)
    mcol = cq.Color(0.62, 0.64, 0.60)
    fcol = cq.Color(0.95, 0.90, 0.75)
    ta, tm = BAY_T_ARM, BAY_T_MILD
    x0, x1, y0, y1, z0, z1 = X_RBAY_R, X_RBAY_F, -BAY_R_W / 2, BAY_R_W / 2, Z_RBAY_BOT, Z_RBAY_TOP
    hw = z1 - z0 - ta - tm                       # wall height between the bottom and the lid
    # butt scheme: lid (Armox) and bottom (S355) full footprint; rear/outboard face (Armox) and front/capsule-facing
    # face (S355) full width between them; sides (S355) between the rear and front faces.
    parts = [
        ("REAR_BAY_LID", "Armox 600T", ta, box_span(x0, x1, y0, y1, z1 - ta, z1), rect(BAY_R_L, BAY_R_W), 1,
         "lid, top face, full footprint", acol),
        ("REAR_BAY_REAR", "Armox 600T", ta, box_span(x0, x0 + ta, y0, y1, z0 + tm, z1 - ta), rect(BAY_R_W, hw), 1,
         "rear (outboard) face, between bottom and lid", acol),
        ("REAR_BAY_BOTTOM", "S355", tm, box_span(x0, x1, y0, y1, z0, z0 + tm), rect(BAY_R_L, BAY_R_W), 1,
         "bottom, full footprint", mcol),
        ("REAR_BAY_FRONT", "S355", tm, box_span(x1 - tm, x1, y0, y1, z0 + tm, z1 - ta), rect(BAY_R_W, hw), 1,
         "front (capsule-facing) face, between bottom and lid", mcol),
    ]
    for pid, mat, t, shp, outline, cnt, note, colr in parts:
        asm.add(shp, name=pid, color=colr)
        add_plate(pid, mat, t, outline, count=cnt, group="bay", note=note)
    ls = BAY_R_L - ta - tm
    for sy, tag in ((-1, "R"), (1, "L")):
        asm.add(box_span(x0 + ta, x1 - tm, *sorted((sy * (BAY_R_W / 2 - tm), sy * BAY_R_W / 2)), z0 + tm, z1 - ta),
                name="REAR_BAY_SIDE_%s" % tag, color=mcol)
    add_plate("REAR_BAY_SIDE", "S355", tm, rect(ls, hw), count=2, group="bay", note="side faces, between rear and front")
    asm.add(box_span(x1, x1 + BAY_T_FIRE, y0, y1, z0, z1), name="REAR_BAY_FIRE_BARRIER", color=fcol)
    add_plate("REAR_BAY_FIRE_BARRIER", "Ceramic fibre", BAY_T_FIRE, rect(BAY_R_W, BAY_R_H), group="bay",
              note="10 mm ceramic-fibre board on the front (capsule-facing) face, outside the box")
    # fibre bobbin (stationary, end pay-off) on the flanges of the two rearmost roof stiffeners, inside the cage
    asm.add(cyl_z(SPOOL_R, SPOOL_Z0, SPOOL_Z0 + SPOOL_H, SPOOL_X, SPOOL_Y), name="FIBRE_SPOOL", color=cq.Color(0.16, 0.50, 0.73))
    # fibre guide tube: from the bobbin axis upward, one 90 deg bend (R = FIB_BEND_R) to aft, straight to short of the
    # gate fairlead (clear of the roller through the whole gate swing)
    tube, fp = fibre_tube()
    asm.add(tube, name="FIBRE_GUIDE_TUBE", color=cq.Color(0.16, 0.50, 0.73))
    # cell ventilation intake: short duct stub on the roof rear
    asm.add(tube_z(INT_OD, INT_T, Z_SHELL_TOP, Z_SHELL_TOP + INT_H, X_INTAKE, Y_INTAKE), name="VENT_INTAKE_STUB",
            color=cq.Color(0.3, 0.6, 0.9))
    info = dict(bay=(x0, x1, y0, y1, z0, z1), barrier=(x1, x1 + BAY_T_FIRE),
                spool=(SPOOL_X, SPOOL_Y, SPOOL_Z0, SPOOL_Z0 + SPOOL_H), fibre=fp,
                intake=(X_INTAKE, Y_INTAKE, Z_SHELL_TOP + INT_H))
    return asm, info


FIB_TUBE_END_X = X_GATE_C + FIB_ROLLER_R + 70          # -1551: tube end 70 mm inboard of the roller's inboard face


def fibre_tube():
    """guide tube centreline: (SPOOL_X, SPOOL_Y, z0) up, bend R to (SPOOL_X - R, z0 + R), straight aft to the end."""
    R_ = FIB_BEND_R
    z0 = SPOOL_Z0 + SPOOL_H + FIB_EYELET
    p0 = cq.Vector(SPOOL_X, SPOOL_Y, z0)
    pm = cq.Vector(SPOOL_X - R_ + R_ * math.cos(math.radians(45)), SPOOL_Y, z0 + R_ * math.sin(math.radians(45)))
    p1 = cq.Vector(SPOOL_X - R_, SPOOL_Y, z0 + R_)
    p2 = cq.Vector(FIB_TUBE_END_X, SPOOL_Y, z0 + R_)
    path = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p0, pm, p1), cq.Edge.makeLine(p1, p2)])
    prof = cq.Workplane(cq.Plane(origin=(p0.x, p0.y, p0.z), xDir=(1, 0, 0), normal=(0, 0, 1)))
    t = prof.circle(FIB_TUBE_OD / 2).circle(FIB_TUBE_OD / 2 - FIB_TUBE_T).sweep(cq.Workplane().add(path), transition="round")
    return t, dict(z_line=z0 + R_, x_end=FIB_TUBE_END_X, bend_r=R_, start=(p0.x, p0.y, p0.z))


# ---------------------------------------------------------------------------
# 5b. Track-module suspension (V5 final model): per road wheel a trailing arm on the track-module frame beam and a
#     coil-over, both inside the track loop; ride / bump-stop / full-rebound positions from structural.json stations
# ---------------------------------------------------------------------------
def pipe_along_y(od, idd, y0, y1, x, z):
    w = cq.Workplane("XZ").center(x, z).circle(od / 2)
    if idd:
        w = w.circle(idd / 2)
    return w.extrude(-(y1 - y0)).translate((0, y0, 0))


def cyl_axis(r, p0, p1, r_in=0.0):
    """solid (or tube) cylinder from point p0 to p1 (3-tuples)"""
    v0, v1 = cq.Vector(*p0), cq.Vector(*p1)
    d = v1 - v0
    c = cq.Solid.makeCylinder(r, d.Length, v0, d.normalized())
    if r_in:
        c = c.cut(cq.Solid.makeCylinder(r_in, d.Length + 2, v0 - d.normalized(), d.normalized()))
    return cq.Workplane("XY").add(c)


def helix_spring(length, base, axis):
    """helical compression spring (wire d, mean dia D, n_total coils, constant pitch) from the seat face at `base` along
    the unit `axis` (in the XZ plane), `length` long; closed-ground ends are not modelled (constant pitch)"""
    p = (length - SPR_d) / SPR_NT
    h = cq.Wire.makeHelix(pitch=p, height=p * SPR_NT, radius=SPR_D / 2)
    sp = (cq.Workplane("XZ").center(SPR_D / 2, 0).circle(SPR_d / 2)
          .sweep(cq.Workplane().add(h), isFrenet=True).translate((0, 0, SPR_d / 2)))
    beta = math.degrees(math.atan2(axis[0], axis[2]))
    return sp.rotate((0, 0, 0), (0, 1, 0), beta).translate(base)


def ys_(sy, a, b):
    return tuple(sorted((sy * a, sy * b)))


# ---- wheel heights (mm) from the model loads (structural.json chassis.suspension.loads / travel / rules) ----
K_W = SU["wheel_rate_n_per_mm"]                                       # 44.96 N/mm
Z_RIDE = mm(SUT["z_ride_wheel_m"])                                    # 220
Z_FREE = Z_RIDE - SU["loads"]["mean_wheel_n"] / K_W                   # full rebound (zero preload)
Z_STAT_B = Z_FREE + SU["loads"]["peak_wheel_baseline_n"] / K_W        # peak static wheel, baseline
Z_STOP = Z_FREE + max(SU["loads"]["peak_wheel_baseline_n"], SU["loads"]["peak_wheel_variant_n"]) / K_W + mm(SURL["bump_m"])
Z_3G = Z_STOP + mm(SURL["bs_extra_wheel_m"])                          # 3 g overload, 15 mm into the internal bumper
_NZ = int(SURL["rate_samples"])
ZS_ALL = [Z_FREE + i * (Z_STOP - Z_FREE) / _NZ for i in range(_NZ + 1)]
ZCHK = ZS_ALL[::2] + [Z_STAT_B, Z_RIDE]                               # model state set (suspension_rules.py ZCHK): 15 states
for _k, _z in (("z_free_wheel_m", Z_FREE), ("z_bump_stop_wheel_m", Z_STOP), ("z_3g_wheel_m", Z_3G)):
    assert abs(mm(SUT[_k]) - _z) < 0.1, (_k, _z)
POS_Z = {"ride": Z_RIDE, "bump": Z_STOP, "rebound": Z_FREE, "3g": Z_3G, "static": Z_STAT_B}


def pose(st, zc):
    """station pose at wheel height zc (mm): model kinematics (suspension_rules.py _armpts / lc_len)"""
    px, pz = mm(st["pivot_xz_m"][0]), mm(st["pivot_xz_m"][1])
    th = math.asin((pz - zc) / ARM_L)
    u, n = (-math.cos(th), -math.sin(th)), (-math.sin(th), math.cos(th))
    at = lambda s, h: (px + s * u[0] + h * n[0], pz + s * u[1] + h * n[1])
    M, W = at(LUG_A, LUG_E), at(ARM_L, 0.0)
    U = (mm(st["upper_eye_xz_m"][0]), mm(st["upper_eye_xz_m"][1]))
    l_ = math.hypot(U[0] - M[0], U[1] - M[1])
    O = (mm(st["outrigger_axis_xz_m"][0]), mm(st["outrigger_axis_xz_m"][1]))
    return dict(k=st["station"], P=(px, pz), z=zc, th=th, u=u, n=n, at=at, M=M, W=W, U=U, O=O, co_len=l_,
                w=((U[0] - M[0]) / l_, (U[1] - M[1]) / l_), spring_len=SPR_L0 - (CO_LEN_REB - l_),
                arm_deg=math.degrees(th), wheel=W, lower=M, upper=U, pivot=(px, pz))


def suspension_station_geom(st, pos):
    """pose for a named position ('ride', 'bump' = bump stop, 'rebound', '3g', 'static')"""
    return pose(st, POS_Z[pos])


def check_station_points():
    """assert the CAD kinematics reproduce every published station point (structural.json stations, 0.1 mm rounding)"""
    worst = 0.0
    for st in STATIONS:
        for zc, kw, kl in ((Z_RIDE, "wheel_centre_xz_m", "lower_eye_xz_m"), (Z_FREE, "wheel_centre_rebound_xz_m", "lower_eye_rebound_xz_m"),
                           (Z_STOP, "wheel_centre_bump_stop_xz_m", "lower_eye_bump_stop_xz_m")):
            g = pose(st, zc)
            for key, pt in ((kw, g["W"]), (kl, g["M"])):
                worst = max(worst, math.hypot(pt[0] - mm(st[key][0]), pt[1] - mm(st[key][1])))
    assert worst < 0.15, "CAD kinematics differ from the published station points by %.3f mm" % worst
    return worst


def P3(xz, y):
    return (xz[0], YT(y), xz[1])


def cyl_tl(r, xz, y0, y1, r_in=0.0):
    """cylinder along Y at (x, z), track-local y0..y1 (left side)"""
    return pipe_along_y(2 * r, 2 * r_in if r_in else 0, YT(y0), YT(y1), xz[0], xz[1])


def cyl_xz(r, a, b, y, r_in=0.0):
    """cylinder with its axis in the XZ plane from (x, z) a to b at track-local y"""
    return cyl_axis(r, P3(a, y), P3(b, y), r_in)


def prism_tl(pts, y0, y1):
    """polygon in the XZ plane (x, z) extruded over track-local y0..y1"""
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0)).translate((0, YT(y0), 0))


def disc_pts(c, r, n=48, a0=0.0, a1=2 * math.pi):
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if a1 - a0 >= 2 * math.pi - 1e-9 else 1))]


def hull2d(pts):
    pts = sorted(set((round(x, 6), round(z, 6)) for x, z in pts))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p_ in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p_) <= 0:
            lo.pop()
        lo.append(p_)
    for p_ in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p_) <= 0:
            up.pop()
        up.append(p_)
    return lo[:-1] + up[:-1]


def stadium_pts(a, b, r_end, half_w):
    """rectangle a -> b of half-width half_w plus a round end of radius r_end about a (hull)"""
    L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, nz = -(b[1] - a[1]) / L_ * half_w, (b[0] - a[0]) / L_ * half_w
    return hull2d(disc_pts(a, r_end) + [(b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz)])


def wheel_parts(c, tag):
    """road wheel / idler (calc.py road_wheel): press-on tyre (rubber 360/270), steel base band 270/258, A356 hub (rim 258/242,
    web 12 mm, boss 95/75 over the full width), 2 x SKF 32009 X (45 x 75 x 20); track-local y 270..455. (name, solid, material)"""
    y0, y1 = WHEEL_YL
    ym = (y0 + y1) / 2
    hub = cyl_tl(TYRE_BASE_D / 2, c, y0, y1, HUB_RIM_ID / 2)
    hub = hub.union(cyl_tl(HUB_RIM_ID / 2, c, ym - P["hub_web_t_mm"] / 2, ym + P["hub_web_t_mm"] / 2, HUB_BOSS_OD / 2))
    hub = hub.union(cyl_tl(HUB_BOSS_OD / 2, c, y0, y1, P["brg_D_mm"] / 2))
    out = [(tag + "_TYRE", cyl_tl(WHL_D / 2, c, y0, y1, TYRE_BASE_D / 2 + P["tyre_base_band_t_mm"]), "rubber"),
           (tag + "_BASE_BAND", cyl_tl(TYRE_BASE_D / 2 + P["tyre_base_band_t_mm"], c, y0, y1, TYRE_BASE_D / 2), "steel"),
           (tag + "_HUB", hub, "A356")]
    for j, (a, b) in enumerate(((y0, y0 + P["brg_T_mm"]), (y1 - P["brg_T_mm"], y1))):
        out.append((tag + "_BRG_%d" % (j + 1), cyl_tl(P["brg_D_mm"] / 2, c, a, b, P["brg_d_mm"] / 2), "bearing"))
    return out


def station_moving(st, zc, spring="envelope"):
    """moving parts of one station at wheel height zc, left side. Returns (pose, [(name, solid, group, material)]);
    groups: ARM (arm, boss, bushings, fitting, saddle, lug, lower pin, spindle, wheel), COL / COU (coil-over lower / upper
    unit), SPR (spring: 'envelope' = OD cylinder between the seat faces, as the model's clearance shape; 'helix' = solid)"""
    g = pose(st, zc)
    P_, u, n, at, M, U, W, w = g["P"], g["u"], g["n"], g["at"], g["M"], g["U"], g["W"], g["w"]
    Ra, Ri = ARM_OD / 2, ARM_OD / 2 - ARM_T
    out = []
    spindle = cyl_tl(SPINDLE_D / 2, W, *SPINDLE_Y)
    tube = cyl_xz(Ra, at(ARM_D0, 0), at(ARM_END, 0), ARM_YC, Ri).cut(spindle)
    out.append(("ARM_TUBE", tube, "ARM", "steel"))
    out.append(("ARM_CAP_P", cyl_xz(Ri, at(ARM_D0, 0), at(ARM_D0 + ARM_CAP_T, 0), ARM_YC), "ARM", "steel"))
    out.append(("ARM_CAP_W", cyl_xz(Ri, at(ARM_END - ARM_CAP_T, 0), at(ARM_END, 0), ARM_YC), "ARM", "steel"))
    fit = hull2d(disc_pts(P_, BOSS_OD / 2 - 1.0) + [at(ARM_D0, FIT_H / 2), at(ARM_D0, -FIT_H / 2)])   # tangent to the boss, cut by it
    out.append(("ARM_FITTING", prism_tl(fit, Y_BOSS[1] - FIT_T, Y_BOSS[1]).cut(cyl_tl(BOSS_OD / 2, P_, Y_BOSS[1] - FIT_T - 1, Y_BOSS[1] + 1)),
                "ARM", "steel"))
    out.append(("ARM_BOSS", cyl_tl(BOSS_OD / 2, P_, *Y_BOSS, r_in=BUSH_OD / 2), "ARM", "steel"))
    for j in range(2):
        out.append(("BUSH_%d" % (j + 1), cyl_tl(BUSH_OD / 2, P_, Y_BOSS[0] + j * BUSH_L, Y_BOSS[0] + (j + 1) * BUSH_L, PIN_D / 2),
                    "ARM", "bushing"))
    # saddle / doubler: 180 deg half shell on the arm top (n side), 10 x 130, centred on the lug; spindle notch
    s0, s1 = LUG_A - SAD_L / 2, LUG_A + SAD_L / 2
    shell = cyl_xz(Ra + SAD_T, at(s0, 0), at(s1, 0), ARM_YC, Ra)
    half = prism_tl([at(s0 - 10, 0), at(s1 + 10, 0), at(s1 + 10, 80), at(s0 - 10, 80)], ARM_YC - 80, ARM_YC + 80)
    out.append(("SADDLE", shell.intersect(half).cut(spindle), "ARM", "steel"))
    # lug: 2 plates 20 thick, root 50 wide on the saddle, round eye end r 20 about the lower eye M, base profiled to the saddle
    for j, (ya, yb) in enumerate(Y_LUG):
        pl = prism_tl([at(LUG_A - LUG_B / 2, LUG_N0), at(LUG_A + LUG_B / 2, LUG_N0), at(LUG_A + EYE_R, LUG_E), at(LUG_A - EYE_R, LUG_E)], ya, yb)
        pl = pl.union(cyl_tl(EYE_R, M, ya, yb))
        pl = pl.cut(cyl_xz(Ra + SAD_T, at(s0 - 20, 0), at(s1 + 20, 0), ARM_YC)).cut(cyl_tl(EYE_PIN_D / 2 + 0.5, M, ya - 1, yb + 1))
        out.append(("LUG_%d" % (j + 1), pl, "ARM", "steel"))
    out.append(("LOWER_PIN", cyl_tl(EYE_PIN_D / 2, M, Y_LUG[0][0] - 10, Y_LUG[1][1] + 10), "ARM", "pin"))
    out.append(("SPINDLE", spindle, "ARM", "pin"))
    out += [(nm, s_, "ARM", mat) for nm, s_, mat in wheel_parts(W, "WHEEL")]
    # coil-over: eyes (OD 40 x 30, bearing housing), SKF GE 17 ES, collar, seat discs (OD = spring OD, face 35 from the eye),
    # lower: cup washer + internal MCU bumper + shaft (to the body end); upper: damper body OD 50 to 209.9 from the eye
    ye = (CO_YC - EYE_W / 2, CO_YC + EYE_W / 2)
    yb_ = (CO_YC - BRG["B_mm"] / 2, CO_YC + BRG["B_mm"] / 2)
    body_end = g["co_len"] - (DEAD + BS_BODY)                         # body end, distance from M
    pt = lambda E, d, t: (E[0] + d[0] * t, E[1] + d[1] * t)
    wl, wu = w, (-w[0], -w[1])
    low = cyl_tl(EYE_R, M, *ye, r_in=BRG["D_mm"] / 2)
    low = low.union(cyl_xz(COLLAR_D / 2, pt(M, wl, EYE_R - 1), pt(M, wl, SEAT_ALLOW - SEAT_T), CO_YC))
    low = low.union(cyl_xz(SPR_OD / 2, pt(M, wl, SEAT_ALLOW - SEAT_T), pt(M, wl, SEAT_ALLOW), CO_YC))
    low = low.union(cyl_xz(CUP_D / 2, pt(M, wl, SEAT_ALLOW), pt(M, wl, DEAD), CO_YC))
    if body_end > DEAD + 0.5:
        low = low.union(cyl_xz(SHAFT_D / 2, pt(M, wl, DEAD), pt(M, wl, body_end), CO_YC))
    out.append(("CO_LOWER", low, "COL", "steel"))
    out.append(("BRG_LOWER", cyl_tl(BRG["D_mm"] / 2, M, *yb_, r_in=EYE_PIN_D / 2), "COL", "bearing"))
    h_bs = min(BS_H, body_end - DEAD)
    out.append(("BUMPER", cyl_xz(BS_D / 2, pt(M, wl, DEAD), pt(M, wl, DEAD + h_bs), CO_YC, BS_BORE / 2), "COL", "MCU"))
    up = cyl_tl(EYE_R, U, *ye, r_in=BRG["D_mm"] / 2)
    up = up.union(cyl_xz(COLLAR_D / 2, pt(U, wu, EYE_R - 1), pt(U, wu, SEAT_ALLOW - SEAT_T), CO_YC))
    up = up.union(cyl_xz(SPR_OD / 2, pt(U, wu, SEAT_ALLOW - SEAT_T), pt(U, wu, SEAT_ALLOW), CO_YC))
    up = up.union(cyl_xz(DAMPER_OD / 2, pt(U, wu, SEAT_ALLOW), pt(U, wu, DEAD + BS_BODY), CO_YC))
    out.append(("CO_UPPER", up, "COU", "steel"))
    out.append(("BRG_UPPER", cyl_tl(BRG["D_mm"] / 2, U, *yb_, r_in=EYE_PIN_D / 2), "COU", "bearing"))
    a_, b_ = pt(M, wl, SEAT_ALLOW), pt(U, wu, SEAT_ALLOW)
    if spring == "helix":
        sp = helix_spring(g["spring_len"], P3(a_, CO_YC), (w[0], 0.0, w[1]))
    else:
        sp = cyl_xz(SPR_OD / 2, a_, b_, CO_YC)
    out.append(("SPRING", sp, "SPR", "spring"))
    return g, out


def station_fixed(st):
    """fixed parts of one station, left side: pivot pin, clevis plate, clevis support web (CAD addition), upper bracket
    (2 clevis plates, SHS outrigger, RHS post on the beam top), upper eye pin. (name, solid, 'FIX', material)"""
    g = pose(st, Z_RIDE)
    P_, U, O = g["P"], g["U"], g["O"]
    out = [("PIVOT_PIN", cyl_tl(PIN_D / 2, P_, *PIVOT_PIN_Y), "FIX", "pin")]
    cp = prism_tl([(P_[0] - CLEVIS_X / 2, P_[1] - CLEVIS_Z / 2), (P_[0] + CLEVIS_X / 2, P_[1] - CLEVIS_Z / 2),
                   (P_[0] + CLEVIS_X / 2, P_[1] + CLEVIS_Z / 2), (P_[0] - CLEVIS_X / 2, P_[1] + CLEVIS_Z / 2)], *Y_CLEV)
    out.append(("CLEVIS_PLATE", cp.cut(cyl_tl(PIN_D / 2 + 0.5, P_, Y_CLEV[0] - 1, Y_CLEV[1] + 1)), "FIX", "steel"))
    xw = P_[0] + CLEVIS_X / 2
    zw1 = max(P_[1] + CLEVIS_Z / 2, BEAM_Z[1])      # model: web up to the beam top (welded to the post where they meet in x)
    out.append(("CLEVIS_WEB", prism_tl([(xw, P_[1] - CLEVIS_Z / 2), (xw + CLEVIS_WEB_T, P_[1] - CLEVIS_Z / 2),
                                        (xw + CLEVIS_WEB_T, zw1), (xw, zw1)], BEAM_YL[1], Y_CLEV[1]),
                "FIX", "steel"))
    a_o = UBO["a_mm"]
    obox = [(O[0] - a_o / 2, O[1] - a_o / 2), (O[0] + a_o / 2, O[1] - a_o / 2), (O[0] + a_o / 2, O[1] + a_o / 2), (O[0] - a_o / 2, O[1] + a_o / 2)]
    for j, (ya, yb) in enumerate(Y_UBC):
        pl = prism_tl(stadium_pts(U, O, UBC_R_END, UBC["b_mm"] / 2), ya, yb).cut(prism_tl(obox, ya - 1, yb + 1))
        out.append(("UB_CLEVIS_%d" % (j + 1), pl.cut(cyl_tl(EYE_PIN_D / 2 + 0.5, U, ya - 1, yb + 1)), "FIX", "steel"))
    t_o = UBO["t_mm"]
    ob = prism_tl(obox, *UBO["y_mm"]).cut(prism_tl([(O[0] - a_o / 2 + t_o, O[1] - a_o / 2 + t_o), (O[0] + a_o / 2 - t_o, O[1] - a_o / 2 + t_o),
                                                     (O[0] + a_o / 2 - t_o, O[1] + a_o / 2 - t_o), (O[0] - a_o / 2 + t_o, O[1] + a_o / 2 - t_o)],
                                                    UBO["y_mm"][0] - 1, UBO["y_mm"][1] + 1))
    out.append(("UB_OUTRIGGER", ob, "FIX", "steel"))
    bx, t_p = UBP["bx_mm"], UBP["t_mm"]
    z_top = O[1] + a_o / 2
    post = box_span(O[0] - bx / 2, O[0] + bx / 2, YT(BEAM_YL[0]), YT(BEAM_YL[1]), BEAM_Z[1], z_top)
    post = post.cut(box_span(O[0] - bx / 2 + t_p, O[0] + bx / 2 - t_p, YT(BEAM_YL[0] + t_p), YT(BEAM_YL[1] - t_p), BEAM_Z[1] - 1, z_top + 1))
    out.append(("UB_POST", post, "FIX", "steel"))
    out.append(("UPPER_PIN", cyl_tl(EYE_PIN_D / 2, U, Y_UBC[0][0] - 10, Y_UBC[1][1] + 10), "FIX", "pin"))
    return out


# frame beam: main RHS between the end wheels' bump-stop centres (structural.json beam / calc.py beam_geometry)
X_BEAM_END = pose(STATIONS[0], Z_STOP)["W"][0]                       # 1419.8
BEAM_X = (-X_BEAM_END, X_BEAM_END)
X_SPROCK = mm(P["drive_sprocket_x_abs_m"])                           # 1861 sprocket (rear) centre |x|
X_IDLER = mm(P["idler_x_abs_m"])                                     # CAD FINDINGS CLOSED (owner decision 1): idler moved forward
Z_AXLE = mm(SUT["sprocket_idler_z_m"])                               # 420


def ext_outline(sx):
    """extension side plate outline (x, z), sx = +1 front (idler) / -1 rear (sprocket): CAD FINDINGS CLOSED - the model's drawn
    outline (spec.json chassis.beam.ext_outline_front_m / _rear_m = suspension_rules.py ext_outline, asserted in structural.py):
    straight underside with a level step at z_pivot - 40 for +-45 mm around a pivot that lies in the extension, boss outer half,
    edge to beam-top height one boss radius short of the axle, beam top; the boss disc is cut away afterwards"""
    return [(mm(x), mm(z)) for x, z in S["chassis"]["beam"]["ext_outline_%s_m" % ("front" if sx > 0 else "rear")]]


def frame_parts():
    """frame beam (main RHS + 4 extension side plates), 2 axle boss rings with 2 end discs each (discs: CAD addition), idler
    stub axle (front), hub-motor envelope (rear, ASSUMED), idler wheel, sprocket (2 discs + hub), tensioner placeholder.
    Left side; (name, solid, 'FRAME', material)."""
    out = []
    beam = box_span(-X_BEAM_END, X_BEAM_END, YT(BEAM_YL[0]), YT(BEAM_YL[1]), *BEAM_Z)
    beam = beam.cut(box_span(-X_BEAM_END - 1, X_BEAM_END + 1, YT(BEAM_YL[0] + BEAM_T), YT(BEAM_YL[1] - BEAM_T), BEAM_Z[0] + BEAM_T, BEAM_Z[1] - BEAM_T))
    for st in STATIONS:
        px = mm(st["pivot_xz_m"][0])
        if abs(px) < X_BEAM_END:
            beam = beam.cut(cyl_tl(PIN_D / 2 + 0.5, (px, Z_PIVOT), BEAM_YL[1] - BEAM_T - 1, BEAM_YL[1] + 1))
    out.append(("SUS_BEAM", beam, "FRAME", "steel"))
    for sx, tg in ((1, "F"), (-1, "R")):
        c = (X_IDLER if sx > 0 else -X_SPROCK, Z_AXLE)
        disc = cyl_tl(BOSS_R_OUT, c, BEAM_YL[0] - 1, BEAM_YL[1] + 1)
        for side, (ya, yb) in (("IN", (BEAM_YL[0], BEAM_YL[0] + EXT_T)), ("OUT", (BEAM_YL[1] - EXT_T, BEAM_YL[1]))):
            # the model outline is published to 0.1 mm (spec.json, m to 4 decimals): the plate is trimmed at the main-beam end it butts
            pl = prism_tl(ext_outline(sx), ya, yb).cut(disc).cut(box_span(-X_BEAM_END, X_BEAM_END, -5000, 5000, BEAM_Z[0] - 500, BEAM_Z[1] + 500))
            # the polygonal boss arc of the outline (24 chords on R) leaves zero-volume slivers at its vertices after the disc cut:
            # keep the plate solid only
            _sol = [v for v in pl.solids().vals() if v.Volume() > 1.0]
            assert len(_sol) == 1, "extension plate is not one solid"
            pl = cq.Workplane("XY").newObject(_sol)
            for st in STATIONS:
                px = mm(st["pivot_xz_m"][0])
                if side == "OUT" and abs(px) >= X_BEAM_END and px * sx > 0:
                    pl = pl.cut(cyl_tl(PIN_D / 2 + 0.5, (px, Z_PIVOT), ya - 1, yb + 1))
            out.append(("SUS_EXT_%s_%s" % (tg, side), pl, "FRAME", "steel"))
        out.append(("AXLE_BOSS_%s" % tg, cyl_tl(BOSS_R_OUT, c, *BEAM_YL, r_in=BOSS_R_IN), "FRAME", "steel"))
        out.append(("AXLE_BOSS_%s_DISC_IN" % tg, cyl_tl(BOSS_R_IN, c, BEAM_YL[0], BEAM_YL[0] + EXT_T), "FRAME", "steel"))
        out.append(("AXLE_BOSS_%s_DISC_OUT" % tg, cyl_tl(BOSS_R_IN, c, BEAM_YL[1] - EXT_T, BEAM_YL[1], AXLE_STUB_OD / 2), "FRAME", "steel"))
        if sx > 0:
            stub = cyl_tl(AXLE_STUB_OD / 2, c, BEAM_YL[1] - 20, BEAM_YL[1] - 20 + AXLE_STUB_LEN).union(cyl_tl(P["brg_d_mm"] / 2, c, WHEEL_YL[0], WHEEL_YL[1]))
            out.append(("IDLER_STUB_AXLE", stub, "FRAME", "steel"))
            out += [(nm, s_, "FRAME", mat) for nm, s_, mat in wheel_parts(c, "IDLER")]
            tz = TENS_Z
            out.append(("TENSIONER_ENVELOPE", cyl_axis(TENS_D / 2, (X_IDLER + TENS_DX[0], YT(TENS_YC), tz), (X_IDLER + TENS_DX[1], YT(TENS_YC), tz)), "FRAME", "envelope"))
        else:
            out.append(("HUB_MOTOR_ENVELOPE", cyl_tl(MOTOR_D / 2, c, *MOTOR_YL), "FRAME", "envelope"))
            t_d = P["sprocket_disc_t_mm"]
            out.append(("SPROCKET_DISC_1", cyl_tl(WHL_D / 2, c, WHEEL_YL[0], WHEEL_YL[0] + t_d), "FRAME", "steel"))
            out.append(("SPROCKET_DISC_2", cyl_tl(WHL_D / 2, c, WHEEL_YL[1] - t_d, WHEEL_YL[1]), "FRAME", "steel"))
            out.append(("SPROCKET_HUB", cyl_tl(60, c, WHEEL_YL[0] + t_d, WHEEL_YL[1] - t_d, AXLE_STUB_OD / 2), "FRAME", "steel"))
    out += mount_parts()
    return out


# CAD FINDINGS CLOSED (owner decision 9): track-module-to-hull mounts (structural.json chassis.module_mounts), 4 per module
MMD = ST["chassis"]["module_mounts"]
MM_X = [mm(x) for x in MMD["x_m"]]
MMG = MMD["design"]


def mount_parts():
    """per mount (left side): RHS riser on the frame-beam top, welded plate box (2 side plates on the YZ profile, bottom, band-side
    top, step, inner and outer end plates), sloped seat plate on the hull V-plate underside (bolts not modelled). (name, solid,
    'FRAME', 'steel')"""
    out = []
    bx, tb, ts = MMG["box_bx_mm"], MMG["box_t_mm"], MMG["seat_t_mm"]
    rbx, rby, rt = MMG["riser_mm"]
    prof = [(mm(y), mm(z)) for y, z in MMG["profile_yz_m"]]
    (ys0, z0), (yb1, _), (_, z1), (ys1, _), (_, zs1), (_, zs0) = prof
    zv = lambda y: Z_PAN_BOT + abs(y) * (PAN_Z_KNEE - Z_PAN_BOT) / PAN_HW
    assert abs(zs1 - (zv(ys1) - ts)) < 0.06 and abs(zs0 - (zv(ys0) - ts)) < 0.06, "mount profile does not follow the V-plate"
    zs1, zs0 = zv(ys1) - ts, zv(ys0) - ts                     # exact seat underside (the published profile is rounded to 0.1 mm)
    prof = prof[:4] + [(ys1, zs1), (ys0, zs0)]
    rz = [mm(v) for v in MMG["riser_z_m"]]
    for k, xm in enumerate(MM_X):
        x0, x1 = xm - bx / 2, xm + bx / 2
        ext = lambda pts, xa, xb: cq.Workplane("YZ").polyline(pts).close().extrude(xb - xa).translate((xa, 0, 0))
        box = ext(prof, x0, x0 + tb).union(ext(prof, x1 - tb, x1))
        box = box.union(box_span(x0, x1, ys0, yb1, z0, z0 + tb))                      # bottom
        box = box.union(box_span(x0, x1, ys1, yb1, z1 - tb, z1))                      # band-side top (35 mm under the top run)
        # step at the seat end and inner end plate: top edges follow the sloped seat underside (V-plate - seat t)
        box = box.union(ext([(ys1 - tb, z1 - tb), (ys1, z1 - tb), (ys1, zs1), (ys1 - tb, zv(ys1 - tb) - ts)], x0, x1))
        box = box.union(ext([(ys0, z0), (ys0 + tb, z0), (ys0 + tb, zv(ys0 + tb) - ts), (ys0, zs0)], x0, x1))
        box = box.union(box_span(x0, x1, yb1 - tb, yb1, z0, z1))                      # outer end plate
        seat = ext([(ys0, zv(ys0) - ts), (ys1, zv(ys1) - ts), (ys1, zv(ys1)), (ys0, zv(ys0))], x0, x1)
        riser = box_span(xm - rbx / 2, xm + rbx / 2, BEAM_Y[0], BEAM_Y[1], rz[0], rz[1]).cut(
            box_span(xm - rbx / 2 + rt, xm + rbx / 2 - rt, BEAM_Y[0] + rt, BEAM_Y[1] - rt, rz[0] - 1, rz[1] + 1))
        out += [("MOUNT_%d_RISER" % (k + 1), riser, "FRAME", "steel"), ("MOUNT_%d_BOX" % (k + 1), box, "FRAME", "steel"),
                ("MOUNT_%d_SEAT" % (k + 1), seat, "FRAME", "steel")]
    return out


def band_centres(zs):
    """band centre polygon (x, z): idler, road wheels 1..5 at heights zs (list of 5), sprocket"""
    return [(X_IDLER, Z_AXLE)] + [pose(st, z)["W"] for st, z in zip(STATIONS, zs)] + [(-X_SPROCK, Z_AXLE)]


def band_solid(zs):
    """track band (left side) for road-wheel heights zs: region between the offsets 220 (outer) and 180 (inner) of the centre
    polygon (Minkowski offset: exact arcs at every convex wrap; under a wheel lying above the line of its neighbours the inner
    face runs straight, as a tensioned band), band width y 0..530 (|Y| 535..1065)"""
    cs = band_centres(zs)
    outer = cq.Workplane("XZ").polyline(cs).close().offset2D(WHEEL_R, "arc").extrude(-TRK_W).translate((0, Y_BAND_IN, 0))
    inner = cq.Workplane("XZ").polyline(cs).close().offset2D(WHEEL_R - TRACK_BAND_T, "arc").extrude(-(TRK_W + 2)).translate((0, Y_BAND_IN - 1, 0))
    return outer.cut(inner)


def band_mid_length(zs):
    """band length at the mid-plane (r 200) = perimeter of the offset of the centre polygon by r_mid"""
    cs = band_centres(zs)
    w = cq.Workplane("XZ").polyline(cs).close().offset2D(WHEEL_R - TRACK_BAND_T / 2, "arc")
    return sum(e.Length() for e in w.edges().vals())


def mirror_l2r(wp):
    return wp.mirror("XZ")


COL_SUS = {"ARM": cq.Color(0.55, 0.15, 0.15), "COL": cq.Color(0.15, 0.15, 0.15), "COU": cq.Color(0.15, 0.15, 0.15),
           "SPR": cq.Color(0.90, 0.75, 0.10), "FIX": cq.Color(0.35, 0.35, 0.40), "FRAME": cq.Color(0.30, 0.32, 0.36)}
MAT_RHO = {"steel": RHO_STEEL, "pin": RHO_STEEL, "spring": RHO_STEEL, "bearing": RHO_STEEL, "bushing": RHO_STEEL,
           "A356": P["hub_al_density"], "rubber": P["tyre_rubber_density"], "MCU": SURL["bs_rho"], "envelope": 0.0}


def build_suspension(pos="ride", with_bands=False, spring="helix"):
    """frame (both sides) + 5 stations per side at the named position; with_bands adds the track bands for that position.
    Part solids are built on the left and mirrored to the right."""
    asm = cq.Assembly(name={"ride": "suspension"}.get(pos, "suspension_" + pos))
    m, geoms = {}, []

    def add(name, shp, grp, mat, tg):
        s_ = shp if tg == "L" else mirror_l2r(shp)
        col = COL_SUS[grp] if mat not in ("rubber",) else cq.Color(0.12, 0.12, 0.12)
        asm.add(s_, name=name, color=col)
        key = re.sub(r"^SUS\d[LR]_", "", name[:-len(tg) - 1] if name.endswith("_" + tg) else name)
        m.setdefault(key, [0.0, 0.0, mat])
        m[key][0] += s_.val().Volume()
        m[key][1] += s_.val().Volume() * 1e-9 * MAT_RHO[mat]
    fr = frame_parts()
    for nm, shp, grp, mat in fr:
        for tg in ("L", "R"):
            add("%s_%s" % (nm, tg), shp, grp, mat, tg)
    for st in STATIONS:
        k = st["station"]
        g, mv = station_moving(st, POS_Z[pos], spring=spring)
        geoms.append((1, k, g))
        for nm, shp, grp, mat in mv + station_fixed(st):
            for tg in ("L", "R"):
                add("SUS%d%s_%s" % (k, tg, nm), shp, grp, mat, tg)
    if with_bands:
        b = band_solid([POS_Z[pos]] * 5)
        asm.add(b, name="TRACK_L", color=cq.Color(0.2, 0.2, 0.2))
        asm.add(mirror_l2r(b), name="TRACK_R", color=cq.Color(0.2, 0.2, 0.2))
    return asm, dict(mass=m, geoms=geoms, pos=pos)


def track_centres(pos):
    """band centre polygon at a named position (every road wheel at that position)"""
    return band_centres([POS_Z[pos]] * 5)


def track_bands(pos):
    b = band_solid([POS_Z[pos]] * 5)
    return [("TRACK_R", mirror_l2r(b)), ("TRACK_L", b)]


# ---------------------------------------------------------------------------
# 6. Chassis envelope: track bands at ride
# ---------------------------------------------------------------------------
def build_chassis():
    asm = cq.Assembly(name="chassis_envelope")
    for nm_, shp in track_bands("ride"):
        asm.add(shp, name=nm_, color=cq.Color(0.2, 0.2, 0.2))
    info = dict(track_x=(-X_SPROCK - WHEEL_R, X_IDLER + WHEEL_R), sprocket_x=X_SPROCK, idler_x=X_IDLER, sprocket_z=Z_AXLE,
                band_len_mm=band_mid_length([Z_RIDE] * 5))
    return asm, info


assert abs(X_SPROCKET - X_SPROCK) < 0.01 and abs(Z_SPROCKET - Z_AXLE) < 0.01, (X_SPROCKET, X_SPROCK, Z_SPROCKET, Z_AXLE)


def approach_angle(qx, qz, cx, cz, r):
    """Largest ramp angle (deg) whose line is tangent to the circle (cx, cz, r) from below/front and passes
    through the overhang point (qx, qz) ahead of it: 0 = d sin(theta - beta) - r."""
    dx, dz = qx - cx, qz - cz
    d = math.hypot(dx, dz)
    return math.degrees(math.atan2(dz, dx) + math.asin(r / d))


# ---------------------------------------------------------------------------
# 7. Mast stub post (stays on the vehicle) and mast kit (stowed / raised)
# ---------------------------------------------------------------------------
def flange_plate(t, z0):
    p = box(FLANGE, FLANGE, t, MAST_X, MAST_Y, z0 + t / 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cyl_z(BOLT_HOLE / 2, z0 - 1, z0 + t + 1, MAST_X + sx * BOLT_PCD / 2, MAST_Y + sy * BOLT_PCD / 2))
    return p


def build_mast_stub():
    asm = cq.Assembly(name="mast_stub")
    col = cq.Color(0.78, 0.80, 0.82)
    z0 = Z_SHELL_TOP
    asm.add(flange_plate(FLANGE_T, z0), name="STUB_BASE_FLANGE", color=col)
    tube = tube_z(STUB_OD, STUB_WALL, z0 + FLANGE_T, z0 + FLANGE_T + STUB_TUBE_L, MAST_X, MAST_Y)
    asm.add(tube, name="STUB_TUBE", color=col)
    asm.add(flange_plate(TOPPLATE_T, Z_STUB_TOP - TOPPLATE_T), name="STUB_TOP_PLATE", color=col)
    holes = [(FLANGE / 2 + sx * BOLT_PCD / 2, FLANGE / 2 + sy * BOLT_PCD / 2, BOLT_HOLE / 2) for sx in (-1, 1) for sy in (-1, 1)]
    add_plate("STUB_BASE_FLANGE", "6061-T6", FLANGE_T, rect(FLANGE, FLANGE), circles=holes, group="stub",
              note="mast stub base flange on the capsule roof, 4 x M10 on %d square" % BOLT_PCD)
    add_plate("STUB_TOP_PLATE", "6061-T6", TOPPLATE_T, rect(FLANGE, FLANGE), circles=holes, group="stub",
              note="stub-top plate for the mast tilt base, 4 x M10 on %d square" % BOLT_PCD)
    m_tube = math.pi / 4 * (STUB_OD ** 2 - (STUB_OD - 2 * STUB_WALL) ** 2) * STUB_TUBE_L * 1e-9 * RHO_AL
    return asm, dict(m_tube=m_tube, tube_l=STUB_TUBE_L, z=(z0, Z_STUB_TOP))


def build_mast(raised):
    name = "mast_raised" if raised else "mast_stowed"
    asm = cq.Assembly(name=name)
    col = cq.Color(0.78, 0.80, 0.82)
    gcol = cq.Color(0.50, 0.55, 0.55)
    asm.add(box(FLANGE, FLANGE, TILT_H, MAST_X, MAST_Y, Z_STUB_TOP + TILT_H / 2), name="TILT_BASE", color=cq.Color(0.17, 0.24, 0.31))
    od0 = MAST_SECTIONS[0][0]
    m_bare = 0.0
    if raised:
        tip_top = SENSOR_H - GIMBAL_D / 2                      # ball centre at the published sensor height
        n = len(MAST_SECTIONS)
        step = (tip_top - Z_TILT_TOP - MAST_SEC_L) / (n - 1)   # exposed length per extending section
        for i, (od, t) in enumerate(MAST_SECTIONS):
            zb = Z_TILT_TOP + i * step
            asm.add(tube_z(od, t, zb, zb + MAST_SEC_L, MAST_X, MAST_Y), name="MAST_SEC_%d" % (i + 1), color=col)
            m_bare += math.pi / 4 * (od ** 2 - (od - 2 * t) ** 2) * MAST_SEC_L * 1e-9 * RHO_AL
        ball = cq.Workplane("XY").sphere(GIMBAL_D / 2).translate((MAST_X, MAST_Y, SENSOR_H))
        asm.add(ball, name="GIMBAL_BALL", color=gcol)
        info = dict(overlap=MAST_SEC_L - step, tip_top=tip_top, ball_c=SENSOR_H)
    else:
        # tilted down along the roof, pointing aft (FM-ICD-038): nested stack, hinge at the front edge of the tilt base
        zc = Z_TILT_TOP + od0 / 2
        x_hinge = MAST_X + FLANGE / 2
        for i, (od, t) in enumerate(MAST_SECTIONS):
            asm.add(tube_x(od, t, x_hinge - MAST_SEC_L, x_hinge, MAST_Y, zc), name="MAST_SEC_%d" % (i + 1), color=col)
            m_bare += math.pi / 4 * (od ** 2 - (od - 2 * t) ** 2) * MAST_SEC_L * 1e-9 * RHO_AL
        xb = x_hinge - MAST_SEC_L - GIMBAL_D / 2
        zb = max(zc, Z_CAGE_TOP + 10 + GIMBAL_D / 2)               # ball 10 mm clear of the cage roof
        ball = cq.Workplane("XY").sphere(GIMBAL_D / 2).translate((xb, MAST_Y, zb))
        asm.add(ball, name="GIMBAL_BALL", color=gcol)
        info = dict(axis_z=zc, tube_top=zc + od0 / 2, ball_top=zb + GIMBAL_D / 2, x=(xb - GIMBAL_D / 2, x_hinge))
    info["m_bare"] = m_bare
    return asm, info


# ---------------------------------------------------------------------------
# DXF + schedule
# ---------------------------------------------------------------------------
def write_dxf(pl):
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 4  # mm
    doc.layers.add("OUTER", color=7)
    doc.layers.add("APERTURE", color=1)
    doc.layers.add("TEXT", color=3)
    msp = doc.modelspace()
    msp.add_lwpolyline(pl["outer"], close=True, dxfattribs={"layer": "OUTER"})
    for h in pl["holes"]:
        msp.add_lwpolyline(h, close=True, dxfattribs={"layer": "APERTURE"})
    for cx, cy, r in pl["circles"]:
        msp.add_circle((cx, cy), r, dxfattribs={"layer": "APERTURE"})
    xs = [p[0] for p in pl["outer"]]; ys = [p[1] for p in pl["outer"]]
    th = max(4.0, min(20.0, (max(ys) - min(ys)) / 6))
    label = "%s  %s t=%g  %gx%g  qty %d" % (pl["id"], pl["material"], pl["t"], round(pl["L"], 1), round(pl["W"], 1), pl["count"])
    msp.add_text(label, dxfattribs={"layer": "TEXT", "height": th}).set_placement((min(xs) + th, min(ys) + th))
    msp.add_text(RIGHTS_LINE, dxfattribs={"layer": "TEXT", "height": 12}).set_placement((min(xs), max(ys) + 15))
    doc.saveas(os.path.join(DXF_DIR, "%s.dxf" % pl["id"]))


def group_mass(groups, material=None):
    return sum(p["mass"] * p["count"] for p in PLATES if p["group"] in groups and (material is None or p["material"] == material))


def pct(a, b):
    return (a - b) / b * 100.0


def reconciliation(stub_info):
    sm = SC["stiffener_mass"]
    fb = BP["rear_bay_box"]
    rows = []

    def row(label, cad, ref, note):
        rows.append((label, cad, ref, pct(cad, ref), note))
    row("Armox 600T capsule vs spec.capsule.m_steel", group_mass({"capsule"}, "Armox 600T"), C["m_steel"],
        "spec on internal face areas, no aperture deduction; CAD on outer faces incl. door leaves")
    row("UHMWPE liner vs spec.capsule.m_liner", group_mass({"liner"}), C["m_liner"],
        "spec 10.0 kg/m2 on internal areas; CAD 980 kg/m3 x 10 mm with aperture clearances")
    row("S355 stiffeners, side walls + hatch frame vs structural stiffener_mass.side_walls_kg", group_mass({"stiffener_side"}),
        sm["side_walls_kg"], "spec 8.8 m x 1340 mm2; CAD 3 x 2532 (full wall) + 2 x 650 (web and flange of the vertical angles)")
    row("S355 stiffeners, roof vs structural stiffener_mass.roof_kg", group_mass({"stiffener_roof"}), sm["roof_kg"],
        "spec counted over the 0.9 m cap_wid span; CAD over the 932 mm roof plate")
    row("S355 stiffeners, front end wall vs structural stiffener_mass.front_end_wall_kg", group_mass({"stiffener_front"}),
        sm["front_end_wall_kg"], "spec over 0.9 m; CAD over 932 mm")
    row("S355 stiffeners TOTAL vs structural stiffener_mass.total_kg (spec.capsule.m_stiffeners)",
        group_mass({"stiffener_side", "stiffener_roof", "stiffener_front"}), sm["total_kg"], "BOM line 'Capsule stiffeners'")
    ss = S["stiffeners"]
    row("S355 stiffeners, side walls + hatch frame vs spec.stiffeners.side_walls_kg (incl. %d tripping brackets)"
        % ss.get("tripping_brackets_n", 0), group_mass({"stiffener_side"}), ss["side_walls_kg"],
        "spec includes %.2f kg of hatch-frame tripping brackets, which have no geometry in the model and are not in CAD"
        % ss.get("tripping_brackets_kg", 0.0))
    row("S355 stiffeners TOTAL vs spec.stiffeners.total_kg / spec.capsule.m_stiffeners",
        group_mass({"stiffener_side", "stiffener_roof", "stiffener_front"}), ss["total_kg"], "as above")
    row("Rear bay Armox (lid + rear) vs battery_packaging.rear_bay_box.armour_kg", group_mass({"bay"}, "Armox 600T"), fb["armour_kg"],
        "spec mid-plane areas on %.0fx%.0fx%.0f; CAD butt-cut plates on the outer envelope" % (BAY_R_L, BAY_R_W, BAY_R_H))
    row("Rear bay S355 (bottom, front, 2 sides) vs battery_packaging.rear_bay_box.mild_kg", group_mass({"bay"}, "S355"), fb["mild_kg"], "as above")
    row("Rear bay fire barrier vs battery_packaging.rear_bay_box.fire_barrier_kg", group_mass({"bay"}, "Ceramic fibre"),
        fb["fire_barrier_kg"], "900 x 250 x 10 at 320 kg/m3")
    row("Rear bay box TOTAL vs battery_packaging.rear_bay_box.mass_kg", group_mass({"bay"}), fb["mass_kg"], "BOM line 'Rear battery bay box'")
    row("Mast stub (plates + tube) vs params.m_mast_stub_kg", group_mass({"stub"}) + stub_info["m_tube"], P["m_mast_stub_kg"],
        "flange 10 mm and top plate 6 mm are ASSUMED thicknesses; allowance has no fasteners")
    return rows


def write_schedule(rows):
    path = os.path.join(HERE, "plate_schedule.csv")
    tot = {}
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["# " + RIGHTS_LINE])
        w.writerow(["plate_id", "material", "thickness_mm", "cut_L_mm", "cut_W_mm", "net_area_m2", "mass_each_kg", "count",
                    "mass_total_kg", "group", "note"])
        for pl in PLATES:
            mt = pl["mass"] * pl["count"]
            tot[pl["material"]] = tot.get(pl["material"], 0.0) + mt
            w.writerow([pl["id"], pl["material"], pl["t"], round(pl["L"], 1), round(pl["W"], 1), round(pl["area_m2"], 4),
                        round(pl["mass"], 2), pl["count"], round(mt, 2), pl["group"], pl["note"]])
        w.writerow([])
        w.writerow(["section_id", "material", "section", "cut_length_mm", "", "", "mass_each_kg", "count", "mass_total_kg", "group", "note"])
        for sc in SECTIONS:
            w.writerow(["SECTION " + sc["id"], sc["material"], sc["section"], round(sc["L"], 1), "", "", round(sc["mass"], 3), sc["count"],
                        round(sc["mass"] * sc["count"], 2), sc["group"], sc["note"]])
        w.writerow([])
        for m, v in tot.items():
            w.writerow(["TOTAL %s" % m, "", "", "", "", "", "", "", round(v, 1), "", ""])
        for label, cad, ref, d, note in rows:
            w.writerow(["RECONCILE " + label, "", "", "", "", "", "", "", "%.2f vs %.2f (%+.1f%%)" % (cad, ref, d), "", note])
    return tot


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------
def render_png(asms, path, skip_prefix=("SLAT_", "GATE_SLAT_", "GATE_HOOD_SLAT_", "FPV_NET_")):
    """Hidden-line isometric via OCCT HLR, Z-up camera frame; SVG -> PNG via rsvg-convert. Slats skipped."""
    import subprocess
    from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.BRepLib import BRepLib
    from OCP.GCPnts import GCPnts_QuasiUniformDeflection
    shapes = []
    for asm in asms:
        for child in asm.children:
            if child.name.startswith(skip_prefix):
                continue
            shapes.append(child.obj.val())
    comp = cq.Compound.makeCompound(shapes)
    view = cq.Vector(-1.0, 1.0, 0.75)
    xdir = cq.Vector(0, 0, 1).cross(view).normalized()
    ax2 = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(view.x, view.y, view.z), gp_Dir(xdir.x, xdir.y, xdir.z))
    hlr = HLRBRep_Algo()
    hlr.Add(comp.wrapped)
    hlr.Projector(HLRAlgo_Projector(ax2))
    hlr.Update(); hlr.Hide()
    hs = HLRBRep_HLRToShape(hlr)
    paths, pts = [], []
    for getter in (hs.VCompound, hs.Rg1LineVCompound, hs.OutLineVCompound):
        c = getter()
        if c.IsNull():
            continue
        BRepLib.BuildCurves3d_s(c, 1e-4)
        for e in cq.Shape.cast(c).Edges():
            cur = e._geomAdaptor()
            d = GCPnts_QuasiUniformDeflection(cur, 0.5, cur.FirstParameter(), cur.LastParameter())
            if not d.IsDone():
                continue
            seg = [(d.Value(i + 1).X(), d.Value(i + 1).Y()) for i in range(d.NbPoints())]
            pts.extend(seg)
            paths.append("M" + " L".join("%.1f,%.1f" % p for p in seg))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    Wpx, Hpx, m = 1600, 1100, 60
    sc = min((Wpx - 2 * m) / (xmax - xmin), (Hpx - 2 * m - 90) / (ymax - ymin))
    svg = os.path.splitext(path)[0] + ".svg"
    with open(svg, "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">\n' % (Wpx, Hpx))
        f.write('<rect width="%d" height="%d" fill="white"/>\n' % (Wpx, Hpx))
        f.write('<g transform="translate(%.2f,%.2f) scale(%.5f,%.5f)" fill="none" stroke="#000" stroke-width="%.3f">\n'
                % (m - xmin * sc, m + 30 + ymax * sc, sc, -sc, 1.0 / sc))
        for p in paths:
            f.write('<path d="%s"/>\n' % p)
        f.write('</g>\n')
        f.write('<text x="40" y="40" font-family="sans-serif" font-size="22" font-weight="bold">Fischer26MEDEVAC %s - CAD assembly, isometric</text>\n' % REV)
        f.write('<text x="40" y="%d" font-family="sans-serif" font-size="16">From rear-left-above (X fwd, Y left, Z up); mast stowed; gate closed; cage slats and the FPV net cover envelope omitted for clarity.</text>\n' % (Hpx - 45))
        f.write('<text x="40" y="%d" font-family="sans-serif" font-size="16">Rights owner: Fischer Ventures EOOD (Bulgaria). Inventor: Jan Fischer. Proprietary, all rights reserved.</text>\n' % (Hpx - 20))
        f.write('</svg>\n')
    subprocess.run(["rsvg-convert", "-w", str(Wpx), "-b", "white", "-o", path, svg], check=True)


# ---------------------------------------------------------------------------
# STEP header rights stamp (ISO 10303-21 FILE_DESCRIPTION / FILE_NAME)
# ---------------------------------------------------------------------------
def stamp_step_headers(step_dir):
    for f in glob.glob(os.path.join(step_dir, "*.step")):
        txt = open(f, encoding="latin-1").read()
        head, sep, body = txt.partition("ENDSEC;")
        head = re.sub(r"FILE_DESCRIPTION\(\(.*?\),", "FILE_DESCRIPTION(('Fischer26MEDEVAC %s casevac UGV. Rights owner: "
                      "Fischer Ventures EOOD (Bulgaria). Inventor: Jan Fischer. Proprietary, all rights reserved.'),"
                      % REV, head, count=1, flags=re.S)
        def fn(m):
            ts = re.search(r"'(\d{4}-\d\d-\d\dT[^']*)'", m.group(1))
            ts = ts.group(1) if ts else "2026-11-03T00:00:00"
            return ("FILE_NAME('" + os.path.basename(f) + "','" + ts +
                    "',('Jan Fischer (inventor)'),('Fischer Ventures EOOD, Bulgaria (rights owner)'),"
                    "'Open CASCADE STEP processor','Fischer26MEDEVAC %s build_cad.py','Jan Fischer');" % REV)
        head = re.sub(r"FILE_NAME\((.*?)\);", fn, head, count=1, flags=re.S)
        open(f, "w", encoding="latin-1").write(head + sep + body)


# ---------------------------------------------------------------------------
def solids_of(asm):
    """every solid of every child (a child can hold more than one solid, e.g. END_R = sill strip + header strip)"""
    out = []
    for child in asm.children:
        sol = child.obj.solids().vals()
        for k, v in enumerate(sol):
            out.append((asm.name, child.name if len(sol) == 1 else "%s#%d" % (child.name, k + 1), v))
    return out


CLASH_REPORT_MM3 = 1e5        # owner rule: list any clash > 0.1 L


def clash_check(items, tol_mm3=1.0):
    """All solids pairwise (also inside one STEP part): bounding-box overlap first (touching boxes are skipped),
    then the boolean intersection volume. Zero-volume contacts are intended (butt joints, plates on supports)."""
    bbs = [it[2].BoundingBox() for it in items]
    hits, n_bb, n_bool = [], 0, 0
    for i in range(len(items)):
        a = bbs[i]
        for j in range(i + 1, len(items)):
            b = bbs[j]
            if a.xmax <= b.xmin + 0.01 or b.xmax <= a.xmin + 0.01 or a.ymax <= b.ymin + 0.01 or b.ymax <= a.ymin + 0.01 \
                    or a.zmax <= b.zmin + 0.01 or b.zmax <= a.zmin + 0.01:
                continue
            n_bb += 1
            v = items[i][2].intersect(items[j][2]).Volume()
            n_bool += 1
            if v > tol_mm3:
                hits.append(("%s/%s" % items[i][:2], "%s/%s" % items[j][:2], v))
    return hits, n_bb, n_bool


def keepout_check(name, env, items):
    """intersection volume of a keep-out envelope (cq solid) with every item"""
    eb = env.BoundingBox()
    out = []
    for asm_name, nm, s in items:
        b = s.BoundingBox()
        if eb.xmax <= b.xmin + 0.01 or b.xmax <= eb.xmin + 0.01 or eb.ymax <= b.ymin + 0.01 or b.ymax <= eb.ymin + 0.01 \
                or eb.zmax <= b.zmin + 0.01 or b.zmax <= eb.zmin + 0.01:
            continue
        v = env.intersect(s).Volume()
        if v > 1.0:
            out.append(("%s/%s" % (asm_name, nm), v))
    return out


def door_swing_envelope():
    """rear door leaf (top-hinged, outward/up) swept from closed to horizontal: quarter disc about the hinge axis"""
    r = DOOR_LEAF_H
    cyl = (cq.Workplane("XZ").center(X_DOOR_HINGE, Z_DOOR_HINGE).circle(r)
           .extrude((RAMP_W - 2 * DOOR_CLEAR) / 2, both=True)).val()
    q = box_span(X_DOOR_HINGE - r, X_DOOR_HINGE, -RAMP_W / 2, RAMP_W / 2, Z_DOOR_HINGE - r, Z_DOOR_HINGE).val()
    return cyl.intersect(q)


def rail_zone_envelope():
    """two litter slide rails deployed 1200 mm aft of the capsule rear face, at the sill line (FM-ICD-010)"""
    s = []
    for sy in (-1, 1):
        s.append(box_span(X_DOOR_HINGE - RAIL_EXT, X_DOOR_HINGE, *sorted((sy * (RAIL_Y - RAIL_SEC / 2), sy * (RAIL_Y + RAIL_SEC / 2))),
                          Z_SILL_LINE, Z_SILL_LINE + RAIL_SEC).val())
    return cq.Compound.makeCompound(s)


def group_key(name):
    a, b = name.split("/")
    return a + "/" + re.sub(r"(_\d+|_[LR]\d*|_[LR]_?\w*)$", "", b)


# ---------------------------------------------------------------------------
# Tolerance stacks (doc 11 section 4 + coordinator rules): cut part +-1, weld assembly +-2 per joint, capsule internal
# +0/-5, bolted hole pattern +-0.5 (FM-MFG-012), cage bar pitch +-1 (FM-MFG-015), track centres +-3 (FM-MFG-017,
# +-1.5 per side), wheel/spring stations +-2 (FM-MFG-019). Bought-in envelopes (genset, winch, cooling kit, tank,
# bobbin) are maximum envelopes: 0. Each row: contributors that can close the gap; worst case = nominal - sum,
# RSS = nominal - sqrt(sum of squares).
# ---------------------------------------------------------------------------
CUT, WELD, CAPI, HOLE, PITCH_T, TRK_T, STN = 1.0, 2.0, 5.0, 0.5, 1.0, 1.5, 2.0
CAGE_FRONT = 3.0        # FM-MFG-016 cage standoff, front panel: +-3 (doc 11, V5 final; was +-10 for the whole cage)
STACK_RULES = {
    "pad_bay": [("pad weld position on the floor", WELD), ("pad cut", CUT), ("bay box location in the pan (weld)", WELD)],
    "gen_slat": [("cage standoff, front panel (FM-MFG-016)", CAGE_FRONT), ("cage mount holes", HOLE), ("pan front end plate (weld)", WELD),
                 ("module rail bolt pattern", HOLE), ("adapter flat bolt pattern", HOLE), ("genset skid bolt pattern", HOLE),
                 ("adapter flat cut", CUT)],
    "gen_guard": [("front post on the rail (weld)", WELD), ("front rail to post (weld)", WELD), ("module rail cut length", CUT),
                  ("adapter flat bolt pattern", HOLE), ("genset skid bolt pattern", HOLE)],
    "gen_netfront": [("net frame on the guard (weld)", WELD), ("net envelope", CUT), ("adapter flat bolt pattern", HOLE),
                     ("genset skid bolt pattern", HOLE)],
    "winch_gen": [("module rail depth 190", CUT), ("adapter flat thickness", CUT), ("cradle channel depth", CUT),
                  ("cradle top plate to channels (weld)", WELD)],
    "lid_gate": [("rear bay box (weld)", WELD), ("bay box on the hull (weld)", WELD), ("gate frame (weld)", WELD),
                 ("hinge on the cage roof rail (weld)", WELD), ("cage mount holes", HOLE)],
    "lid_gate_swing": [("rear bay box (weld)", WELD), ("bay box on the hull (weld)", WELD), ("gate frame (weld)", WELD),
                       ("hinge on the cage roof rail (weld)", WELD), ("cage mount holes", HOLE), ("hinge knuckle cut", CUT)],
    "tube_cage": [("guide tube bracket (weld)", WELD), ("bobbin on the stiffeners (bolted)", HOLE),
                  ("roof stiffener on the roof (weld)", WELD), ("roof stiffener depth", CUT), ("cage roof frame (weld)", WELD),
                  ("cage mount holes", HOLE)],
    "tube_roller": [("roller cheeks on the gate rail (weld)", WELD), ("gate hinge (weld)", WELD),
                    ("guide tube bracket (weld)", WELD), ("bobbin on the stiffeners (bolted)", HOLE)],
    "cheek_slat": [("cage bar pitch", PITCH_T), ("cheek on the gate rail (weld)", WELD)],
    "roller_slat": [("cage bar pitch", PITCH_T), ("cheek on the gate rail (weld)", WELD), ("roller length", CUT)],
    "cool_frame": [("cooling kit mount holes", HOLE), ("cage standoff, front panel (FM-MFG-016)", CAGE_FRONT), ("cage mount holes", HOLE),
                   ("pan front end plate (weld)", WELD)],
    "cool_rail": [("cooling kit mount holes", HOLE), ("module rail bolt pattern", HOLE)],
    "tank_cool": [("tank mount holes", HOLE), ("cooling kit mount holes", HOLE)],
    "tank_frame": [("tank mount holes", HOLE), ("cage standoff, front panel (FM-MFG-016)", CAGE_FRONT), ("cage mount holes", HOLE),
                   ("pan front end plate (weld)", WELD)],
    "tank_end": [("tank mount holes", HOLE), ("pan front end plate (weld)", WELD), ("deck bolt pattern", HOLE)],
    "deck_track": [("deck width cut", CUT), ("deck bolt pattern", HOLE), ("module rail bolt pattern", HOLE),
                   ("track centres (per side)", TRK_T)],
    "deck_idler": [("deck thickness / rail seat", CUT), ("idler position (station)", STN), ("track centres (per side)", TRK_T)],
    "tow_net": [("lug on the end plate (weld)", WELD), ("module rail bolt pattern", HOLE), ("net skirt envelope", CUT)],
    "tow_rail": [("lug on the end plate (weld)", WELD), ("module rail bolt pattern", HOLE), ("rail cut", CUT)],
    "exh_post": [("exhaust flange on the genset", CUT), ("genset skid bolt pattern", HOLE), ("front post on the rail (weld)", WELD),
                 ("module rail cut length", CUT)],
    "exh_net": [("exhaust flange on the genset", CUT), ("net cut-out", CUT), ("net frame (weld)", WELD)],
    "exh_top": [("exhaust flange on the genset", CUT), ("top longitudinal (weld)", WELD), ("aft post length", CUT)],
    "postA_flat": [("aft post on the rail (weld)", WELD), ("adapter flat bolt pattern", HOLE), ("adapter flat cut", CUT)],
    "postA_gen": [("aft post on the rail (weld)", WELD), ("genset skid bolt pattern", HOLE), ("adapter flat bolt pattern", HOLE)],
    "fair_gen": [("fairlead bolt pattern", HOLE), ("front rail to post (weld)", WELD), ("genset skid bolt pattern", HOLE),
                 ("adapter flat bolt pattern", HOLE)],
    "stf_frame": [("side stiffener (weld)", WELD), ("cage side panel frame (weld)", WELD), ("cage mount holes", HOLE)],
    "bay_sprocket": [("rear bay box (weld)", WELD), ("sprocket position (station)", STN)],
    "cradle_rail": [("cradle end plate (weld)", WELD), ("rail web", CUT)],
    # RE-BASELINE suspension (design B), track loop, rear tow eyes, rear bay
    "susp_move": [("lug on the saddle / saddle on the arm (welds)", WELD), ("upper bracket on the beam (weld)", WELD),
                  ("pivot on the beam (station, FM-MFG-019)", STN), ("spring coil diameter (EN 15800 grade 2, +-1 % of D, radial)", 0.54),
                  ("coil-over seat position (bought-in)", CUT)],
    "susp_fix": [("bracket / plate on the beam (weld)", WELD), ("pivot on the beam (station, FM-MFG-019)", STN), ("plate cut", CUT),
                 ("spring coil diameter (radial)", 0.54)],
    "eye_end": [("seat thickness and position on the coil-over (bought-in)", CUT), ("lug / clevis eye-end radius (cut)", CUT),
                ("eye on the pin, axial float", HOLE)],
    "pivot_axial": [("boss length (machined)", HOLE), ("clevis plate position (weld)", WELD), ("beam web (cut)", CUT)],
    "band_fixed": [("beam / extension in the module (weld)", WELD), ("extension plate cut", CUT), ("sprocket/idler centre height", STN),
                   ("band thickness (bought-in, ASSUMED +-1)", CUT)],
    "band_moving": [("pivot on the beam (station)", STN), ("arm length (cut + welds)", WELD), ("lug / bracket (weld)", WELD),
                    ("sprocket/idler centre height", STN), ("band thickness (bought-in, ASSUMED +-1)", CUT)],
    "toprun_cage": [("sprocket/idler centre height", STN), ("frame beam in the module (weld)", WELD), ("cage frame (weld)", WELD),
                    ("cage mount holes", HOLE), ("module-to-hull bolts", HOLE)],
    "band_hull": [("track centres (per side)", TRK_T), ("pan side strip (weld)", WELD)],
    "tow_track": [("cap / lug weld", WELD), ("track centres (per side)", TRK_T), ("cap / lug cut", CUT)],
    "cap_net": [("cap on the rail tip (weld)", WELD), ("rail cut length", CUT), ("net slit cut", CUT)],
    "wheel_toprun": [("sprocket/idler centre height", STN), ("pivot on the beam (station)", STN), ("arm length (cut + welds)", WELD),
                     ("wheel radius (bought-in)", CUT), ("bump stop height (bought-in coil-over)", CUT)],
    "tow_rope": [("tie on the hull end plate (weld)", WELD), ("cap / lug weld", WELD), ("rear bay box (weld)", WELD)],
    # CAD FINDINGS CLOSED: fixed-to-fixed 10 mm rule (owner decision 1, ASSUMED access rule) and the eye axial gap (decision 4,
    # tolerances from structural.json eye_pins_bearings.eye_gap_tolerances_mm)
    "fix_fix": [("part position on the frame (weld)", WELD), ("station position (FM-MFG-019)", STN), ("plate cut", CUT)],
    "eye_axial": [(k_.replace("_", " "), v_) for k_, v_ in SEB["eye_gap_tolerances_mm"].items()],
    "mount_band": [("mount on the frame beam (weld)", WELD), ("sprocket/idler centre height", STN), ("box plate cut", CUT),
                   ("band thickness (bought-in, ASSUMED +-1)", CUT)],
    "bay_track": [("rear bay box (weld)", WELD), ("bay box on the hull (weld)", WELD), ("track centres (per side)", TRK_T),
                  ("sprocket position (station)", STN)],
    # HULL HARD POINTS (D-49)
    "hp_bay": [("knee-box web on the V plate (weld)", WELD), ("web plate cut", CUT), ("bay box location in the pan (weld)", WELD)],
    "hp_pad": [("knee-box top plate (weld)", WELD), ("top plate cut", CUT), ("pad weld position on the floor", WELD), ("pad cut", CUT)],
    "hp_chord": [("knee-box top plate (weld)", WELD), ("top chord (weld)", WELD), ("chord cut", CUT)],
}
# minimum-distance pairs: key, solid name (or prefix), other prefix, V4 value (None = new), note
MIN_PAIRS = [
    ("pad_bay", "PAD_1", "BATT_BAY", 11.0, "shear pad to under-floor bay"),
    ("gen_slat", GEN_NAME, "SLAT_EF", 10.0, "genset (skid incl.) to cage front slats"),
    ("gen_slat", GEN_NAME, "FRAME_", 10.0, "genset to cage frame"),
    ("gen_guard", GEN_NAME, "GUARD_", 10.0, "genset to guard (front rails / posts)"),
    ("gen_netfront", GEN_NAME, "FPV_NET_FRONT", 5.0, "genset to the FPV front net envelope"),
    ("fair_gen", "FAIRLEAD", GEN_NAME, None, "fairlead to genset"),
    ("winch_gen", "WINCH_2T", GEN_NAME, -55.0, "winch to genset skid (V4 final model: 55 mm overlap)"),
    ("lid_gate", "REAR_BAY_LID", "GATE_RAIL_BOT", 10.0, "rear bay lid to gate bottom rail (closed)"),
    ("tube_cage", "FIBRE_GUIDE_TUBE", "FRAME_", None, "fibre guide tube to cage roof frame"),
    ("tube_cage", "FIBRE_GUIDE_TUBE", "SLAT_T", None, "fibre guide tube to cage roof slats"),
    ("tube_roller", "FIBRE_GUIDE_TUBE", "GATE_FIBRE", None, "fibre guide tube end to the fairlead (gate closed)"),
    ("cheek_slat", "GATE_FIBRE_CHEEK_L", "GATE_SLAT", None, "fairlead cheek to gate slat"),
    ("cheek_slat", "GATE_FIBRE_CHEEK_R", "GATE_SLAT", None, "fairlead cheek to gate slat"),
    ("tube_cage", "FIBRE_SPOOL", "FRAME_", None, "bobbin to cage roof frame"),
    ("pad_bay", "FIBRE_SPOOL", "VENT_INTAKE", None, "bobbin to intake stub"),
    ("cool_frame", "COOLING_KIT", "FRAME_", 10.0, "cooling kit to cage frame"),
    ("cool_rail", "COOLING_KIT", "FM_RAIL", 10.0, "cooling kit to module rail"),
    ("tank_cool", "FUEL_TANK", "COOLING_KIT", None, "fuel tank to cooling kit"),
    ("tank_frame", "FUEL_TANK", "FRAME_", None, "fuel tank to cage frame"),
    ("tank_end", "FUEL_TANK", "PAN_END", None, "fuel tank to hull front end plate"),
    ("deck_track", "FM_DECK", "TRACK", 5.0, "deck to track band (lateral)"),
    ("deck_idler", "FM_DECK", "IDLER", 40.4, "deck to idler"),
    ("cap_net", "TOW_CAP_*", "FPV_NET", None, "front tow-eye cap to FPV net (slit)"),
    ("tow_track", "TOW_CAP_*", "TRACK", None, "front tow-eye cap to track band (lateral)"),
    ("tow_track", "TOW_EYE_F*", "TRACK", None, "front tow-eye lug to track band"),
    ("tow_rope", "TOW_EYE_R*", "REAR_BAY", 65.0, "rear tow eyes to rear bay"),
    ("tow_track", "TOW_EYE_R*", "TRACK", 10.0, "rear tow eyes to track band (lateral; top run beside them)"),
    ("band_hull", "TRACK_*", "PAN_SIDE", None, "track band top run to hull side strip (lateral)"),
    ("toprun_cage", "TRACK_*", "FRAME_RAIL_BOT_FRONT", None, "top run outer to cage front bottom rail (model 48 incl. 2 mm guard)"),
    ("toprun_cage", "TRACK_*", "FRAME_", None, "track band to any cage frame member"),
    ("exh_post", "EXHAUST_PIPE", "GUARD_POST_F", None, "exhaust to front post"),
    ("exh_net", "EXHAUST_PIPE", "FPV_NET_SIDE_L", None, "exhaust to left net side (cut-out ring)"),
    ("exh_top", "EXHAUST_PIPE", "GUARD_TOP", None, "exhaust to guard top longitudinal"),
    ("postA_flat", "GUARD_POST_A_L", "GENSET_ADAPTER_FLAT", None, "aft post to rear adapter flat"),
    ("postA_gen", "GUARD_POST_A_L", GEN_NAME, None, "aft post to genset (lateral)"),
    ("stf_frame", "STF_SIDE_L_SILL_FLG", "FRAME_", None, "hatch sill flange to cage frame"),
    ("bay_track", "REAR_BAY", "SPROCKET", None, "rear bay to sprocket"),
    ("bay_track", "REAR_BAY", "HUB_MOTOR", None, "rear bay to hub-motor envelope (ASSUMED)"),
    ("bay_track", "REAR_BAY", "AXLE_BOSS_R", None, "rear bay to sprocket axle boss"),
    ("bay_track", "REAR_BAY", "TRACK", None, "rear bay to track band (ride)"),
    ("hp_bay", "PAN_HP_WEB_L", "BATT_BAY", None, "knee-box inner web to under-floor bay (HULL HARD POINTS)"),
    ("hp_pad", "PAN_HP_TOP_L", "PAD_", None, "knee-box top plate to shear pads"),
    ("hp_chord", "PAN_HP_TOP_L", "PAN_TB_CHORD", None, "knee-box top plate to tow-base top chord"),
    ("hp_chord", "PAN_HP_CLOSURE_L", "PAN_TB_CHORD", None, "rear closure block to tow-base top chord"),
]


def stack_row(key, nominal):
    c = STACK_RULES[key]
    wc = nominal - sum(t for _, t in c)
    rss = nominal - math.sqrt(sum(t * t for _, t in c))
    return wc, rss, c


def aperture_stacks():
    """hatch and rear-door openings, doc 11 reconciliation (V5 final): FM-MFG-011 applies to the STEEL apertures, cut
    +1/-0; the CLEAR width is set by the liner and follows the capsule internal tolerance +0/-5 (FM-MFG-010).
    Rows: (label, nominal, required, min, max, contributors)"""
    out = []
    out.append(("hatch steel aperture width (FM-MFG-011, cut +1/-0)", HATCH_W, HATCH_W, HATCH_W, HATCH_W + 1,
                [("aperture cut", "+1/-0")]))
    out.append(("hatch steel aperture height (FM-MFG-011, cut +1/-0)", HATCH_H, HATCH_H, HATCH_H, HATCH_H + 1,
                [("aperture cut", "+1/-0")]))
    lw = HATCH_W + 2 * LINER_CLEAR
    out.append(("hatch liner cut-out width (+0/-5, liner %d per side clear of the steel)" % LINER_CLEAR, lw, HATCH_W, lw - CAPI, lw,
                [("liner cut-out", "+0/-5")]))
    out.append(("hatch frame angle webs flush with the aperture edges (2 welds +-2) - must be jig-set to the +1/-0 line",
                HATCH_W, HATCH_W, HATCH_W - 2 * WELD, HATCH_W + 1 + 2 * WELD, [("aperture cut", "+1/-0"), ("2 web welds", "+-2")]))
    out.append(("rear door steel aperture width (FM-MFG-011, cut +1/-0)", RAMP_W, mm(P["rear_door_w_m"]), RAMP_W, RAMP_W + 1,
                [("aperture cut", "+1/-0")]))
    out.append(("rear door steel aperture height (FM-MFG-011, cut +1/-0)", RAMP_H, DOOR_CLEAR_H, RAMP_H, RAMP_H + 1,
                [("aperture cut", "+1/-0")]))
    out.append(("rear door CLEAR width = liner faces = capsule internal width (FM-MFG-010 +0/-5)", CAP_WI,
                mm(P["rear_door_w_m"]), CAP_WI - CAPI, CAP_WI, [("capsule internal width", "+0/-5")]))
    return out


def clash_check_focus(items, focus, tol_mm3=1.0):
    """pairs with at least one item whose asm name is in `focus` (variants: only the moved solids are re-checked)"""
    bbs = [it[2].BoundingBox() for it in items]
    hits, n_bb = [], 0
    for i in range(len(items)):
        a = bbs[i]
        for j in range(i + 1, len(items)):
            if items[i][0] not in focus and items[j][0] not in focus:
                continue
            b = bbs[j]
            if a.xmax <= b.xmin + 0.01 or b.xmax <= a.xmin + 0.01 or a.ymax <= b.ymin + 0.01 or b.ymax <= a.ymin + 0.01 \
                    or a.zmax <= b.zmin + 0.01 or b.zmax <= a.zmin + 0.01:
                continue
            n_bb += 1
            v = items[i][2].intersect(items[j][2]).Volume()
            if v > tol_mm3:
                hits.append(("%s/%s" % items[i][:2], "%s/%s" % items[j][:2], v))
    return hits, n_bb


def match(name, pats):
    pats = [pats] if isinstance(pats, str) else pats
    return any(fnmatch.fnmatch(name, p) if "*" in p else name.startswith(p) for p in pats)


def dmin_items(items, a, b):
    """minimum BRep distance between any solid matching a and any (other) solid matching b; returns (d, nameA, nameB)"""
    A = [(n, s) for _, n, s in items if match(n, a)]
    B = [(n, s) for _, n, s in items if match(n, b) and not match(n, a)]
    best = (float("inf"), None, None)
    for na, sa in A:
        ba = sa.BoundingBox()
        for nb, sb in B:
            bb2 = sb.BoundingBox()
            gap = max(bb2.xmin - ba.xmax, ba.xmin - bb2.xmax, bb2.ymin - ba.ymax, ba.ymin - bb2.ymax,
                      bb2.zmin - ba.zmax, ba.zmin - bb2.zmax, 0)
            if gap >= best[0]:
                continue
            d = sa.distance(sb)
            if d < best[0]:
                best = (d, na, nb)
    return best


def clash_groups(hits):
    """summarise clash hits by part type (station/side numbers stripped)"""
    g = {}
    for a, b, v in hits:
        ka = re.sub(r"SUS\d[LR]_", "SUS*_", a.split("/")[1])
        kb = re.sub(r"SUS\d[LR]_", "SUS*_", b.split("/")[1])
        k = " x ".join(sorted((ka, kb)))
        n, vv = g.get(k, (0, 0.0))
        g[k] = (n + 1, vv + v)
    return g


# ---------------------------------------------------------------------------
# Suspension plates (DXF + plate schedule) and sections (cut list), from the CAD solids
# ---------------------------------------------------------------------------
SECTIONS = []


def add_section(sid, material, section, L, mass_each, count, note, group="susp"):
    SECTIONS.append(dict(id=sid, material=material, section=section, L=L, mass=mass_each, count=count, note=note, group=group))


def wire_pts(wire, idx, defl=0.2):
    """ordered 2D points of a wire (edges sampled to `defl`), coordinates (p[idx[0]], p[idx[1]])"""
    from OCP.BRepTools import BRepTools_WireExplorer
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GCPnts import GCPnts_QuasiUniformDeflection
    from OCP.TopAbs import TopAbs_REVERSED
    ex = BRepTools_WireExplorer(wire.wrapped)
    pts = []
    while ex.More():
        e = ex.Current()
        c = BRepAdaptor_Curve(e)
        d = GCPnts_QuasiUniformDeflection(c, defl, c.FirstParameter(), c.LastParameter())
        seg = [c.Value(d.Parameter(i + 1)) for i in range(d.NbPoints())]
        if e.Orientation() == TopAbs_REVERSED:
            seg = seg[::-1]
        pts += [(p.X(), p.Y(), p.Z()) for p in seg[:-1]]
        ex.Next()
    return [(p[idx[0]], p[idx[1]]) for p in pts]


def section_loops(shape, axis, value):
    """planar section of a solid at axis = value ('y' -> (x, z), 'x' -> (y, z)); returns (outer loop, [inner loops]) of the
    largest face, shifted so the outline starts at 0, 0"""
    if axis == "y":
        pl, idx = cq.Plane(origin=(0, value, 0), xDir=(1, 0, 0), normal=(0, 1, 0)), (0, 2)
    else:
        pl, idx = cq.Plane(origin=(value, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)), (1, 2)
    faces = cq.Workplane(pl).add(shape).section().faces().vals()
    f = max(faces, key=lambda f_: f_.Area())
    outer = wire_pts(f.outerWire(), idx)
    inners = [wire_pts(w_, idx) for w_ in f.innerWires()]
    x0, z0 = min(p[0] for p in outer), min(p[1] for p in outer)
    sh = lambda L_: [(round(a - x0, 3), round(b - z0, 3)) for a, b in L_]
    return sh(outer), [sh(i_) for i_ in inners]


def register_suspension_plates():
    """flat plates of the frame and one station (all stations identical) into PLATES (DXF + schedule) and the tube / bar
    sections into SECTIONS. Mid-plane sections of the CAD solids at ride; the lug plates' bases follow the saddle (outline at
    the plate mid-plane), the saddle is a rolled plate (developed at the mid radius)."""
    st = STATIONS[0]
    g, mv = station_moving(st, Z_RIDE)
    fx = station_fixed(st)
    fr = frame_parts()
    parts = {nm: s_.val() for nm, s_, _, _ in mv + fx + fr}
    n_st = 2 * len(STATIONS)
    yc = lambda a, b: YT((a + b) / 2)

    def plate(pid, nm, axis, val, t, count, note, mat="S355"):
        o, h = section_loops(parts[nm], axis, val)
        add_plate(pid, mat, t, o, holes=h, count=count, group="susp", note=note)
    plate("SUS_CLEVIS_PLATE", "CLEVIS_PLATE", "y", yc(*Y_CLEV), CLEVIS_T, n_st, "pivot clevis plate %gx%g, pin hole %g" % (CLEVIS_X, CLEVIS_Z, PIN_D + 1))
    plate("SUS_CLEVIS_WEB", "CLEVIS_WEB", "x", g["P"][0] + CLEVIS_X / 2 + CLEVIS_WEB_T / 2, CLEVIS_WEB_T, n_st,
          "pivot clevis support web, beam outer web to the clevis plate, ahead of the pivot (CAD addition, not in the model mass)")
    plate("SUS_ARM_FITTING", "ARM_FITTING", "y", yc(Y_BOSS[1] - FIT_T, Y_BOSS[1]), FIT_T, n_st,
          "arm end fitting, boss to the tube end cap (inside the model's 1.5 kg arm-fittings allowance)")
    plate("SUS_LUG_PLATE_IN", "LUG_1", "y", yc(*Y_LUG[0]), LUG_T, n_st,
          "lug plate (inboard), base profiled to the saddle (outline at the plate mid-plane), eye hole %g" % (EYE_PIN_D + 1))
    plate("SUS_LUG_PLATE_OUT", "LUG_2", "y", yc(*Y_LUG[1]), LUG_T, n_st,
          "lug plate (outboard), base profiled to the saddle (outline at the plate mid-plane), eye hole %g" % (EYE_PIN_D + 1))
    plate("SUS_UB_CLEVIS", "UB_CLEVIS_1", "y", yc(*Y_UBC[0]), UBC["t_mm"], 2 * n_st,
          "upper bracket clevis plate b %.1f, eye end r %g, butt-welded to the SHS outrigger, hole %g" % (UBC["b_mm"], EYE_R, EYE_PIN_D + 1))
    add_plate("SUS_ARM_CAP", "S355", ARM_CAP_T, circle_pts(ARM_OD / 2 - ARM_T, ARM_OD / 2 - ARM_T, ARM_OD / 2 - ARM_T, 48), count=2 * n_st,
              group="susp", note="arm tube end cap (pivot end and wheel end)")
    plate("SUS_EXT_PLATE_PIN", "SUS_EXT_F_OUT", "y", yc(BEAM_YL[1] - EXT_T, BEAM_YL[1]), EXT_T, 2,
          "frame extension side plate, front outboard (station-1 pivot hole), butts on the axle boss ring")
    plate("SUS_EXT_PLATE", "SUS_EXT_F_IN", "y", yc(BEAM_YL[0], BEAM_YL[0] + EXT_T), EXT_T, 6,
          "frame extension side plate (front inboard, rear inboard and outboard; rear = mirror)")
    plate("SUS_BOSS_DISC_IN", "AXLE_BOSS_F_DISC_IN", "y", yc(BEAM_YL[0], BEAM_YL[0] + EXT_T), EXT_T, 4,
          "axle boss inner disc (CAD addition: closes the boss ring)")
    plate("SUS_BOSS_DISC_OUT", "AXLE_BOSS_F_DISC_OUT", "y", yc(BEAM_YL[1] - EXT_T, BEAM_YL[1]), EXT_T, 4,
          "axle boss outer disc with the stub-axle / motor bore %g (CAD addition)" % AXLE_STUB_OD)
    add_plate("SPROCKET_DISC", "S355", P["sprocket_disc_t_mm"], circle_pts(WHL_D / 2, WHL_D / 2, WHL_D / 2, 96), count=4, group="susp",
              note="sprocket disc D %g (model: 2 per sprocket, drive bars and teeth not designed)" % WHL_D)
    # saddle: rolled 10 mm half shell, developed at the mid radius, with the spindle notch (+y edge)
    rm = ARM_OD / 2 + SAD_T / 2
    half_c = math.pi * rm / 2
    s_sp = ARM_L - (LUG_A - SAD_L / 2)                                # spindle axis from the saddle end
    ph0 = math.acos(min(1.0, SPINDLE_D / 2 / rm))
    notch = []
    for i in range(25):
        ph = math.pi / 2 - (math.pi / 2 - ph0) * i / 24
        hw = math.sqrt(max(0.0, (SPINDLE_D / 2) ** 2 - (rm * math.cos(ph)) ** 2))
        notch.append((half_c + rm * ph, hw))
    up_ = [(c, s_sp + h) for c, h in notch]
    lo_ = [(c, s_sp - h) for c, h in reversed(notch)]
    sad = [(0.0, 0.0), (2 * half_c, 0.0)] + [(c, s) for c, s in sorted(lo_, key=lambda q: -q[0])] + [(c, s) for c, s in sorted(up_, key=lambda q: q[0])] + [(2 * half_c, SAD_L), (0.0, SAD_L)]
    add_plate("SUS_SADDLE_DEVELOPED", "S355", SAD_T, sad, count=n_st, group="susp",
              note="saddle / doubler, rolled to R %.1f (mid), 180 deg, %g long, developed at the mid radius; spindle notch on the outboard edge" % (rm, SAD_L))
    # sections (cut list), masses from the solids
    vol = lambda nm: parts[nm].Volume() * 1e-9 * RHO_STEEL
    add_section("SUS_BEAM", "S355", "RHS %gx%gx%g" % (BEAM_W, BEAM_H, BEAM_T), 2 * X_BEAM_END, vol("SUS_BEAM"), 2, "frame beam, pivot holes in the outer web")
    add_section("SUS_ARM_TUBE", "S355", "CHS %gx%g" % (ARM_OD, ARM_T), ARM_END - ARM_D0, vol("ARM_TUBE"), n_st,
                "trailing arm, %g from the pivot to %g past the wheel centre, spindle bore in the outer wall" % (ARM_D0, ARM_END - ARM_L))
    add_section("SUS_ARM_BOSS", "S355", "tube %gx%g" % (BOSS_OD, (BOSS_OD - BUSH_OD) / 2), BOSS_L, vol("ARM_BOSS"), n_st, "pivot boss, 2 bushings %gx%g" % (PIN_D, BUSH_L))
    add_section("SUS_UB_OUTRIGGER", "S355", "SHS %gx%g" % (UBO["a_mm"], UBO["t_mm"]), UBO["len_mm"], vol("UB_OUTRIGGER"), n_st, "upper bracket outrigger")
    add_section("SUS_UB_POST", "S355", "RHS %gx%gx%g" % (UBP["bx_mm"], UBP["by_mm"], UBP["t_mm"]), UBP["h_mm"], vol("UB_POST"), n_st, "upper bracket post on the beam top")
    add_section("AXLE_BOSS_RING", "S355", "tube %gx%g" % (2 * BOSS_R_OUT, BOSS_R_OUT - BOSS_R_IN), BEAM_W, vol("AXLE_BOSS_F"), 4, "idler / sprocket axle boss")
    add_section("SUS_SPINDLE", "42CrMo4", "bar %g" % SPINDLE_D, SPINDLE_Y[1] - SPINDLE_Y[0], vol("SPINDLE"), n_st, "wheel spindle")
    add_section("SUS_PIVOT_PIN", "42CrMo4", "bar %g" % PIN_D, PIVOT_PIN_Y[1] - PIVOT_PIN_Y[0], vol("PIVOT_PIN"), n_st, "pivot pin")
    add_section("SUS_LOWER_PIN", "42CrMo4", "bar %g" % EYE_PIN_D, Y_LUG[1][1] - Y_LUG[0][0] + 20, vol("LOWER_PIN"), n_st, "lower eye pin")
    add_section("SUS_UPPER_PIN", "42CrMo4", "bar %g" % EYE_PIN_D, Y_UBC[1][1] - Y_UBC[0][0] + 20, vol("UPPER_PIN"), n_st, "upper eye pin")
    add_section("IDLER_STUB_AXLE", "42CrMo4", "bar %g / journal %g" % (AXLE_STUB_OD, P["brg_d_mm"]), AXLE_STUB_LEN + WHEEL_YL[1] - WHEEL_YL[0],
                vol("IDLER_STUB_AXLE"), 2, "idler stub axle (model 80 x 200; CAD adds the 45 mm bearing journal)")
    add_section("SPROCKET_HUB", "S355", "tube 120x%g" % ((120 - AXLE_STUB_OD) / 2), WHEEL_YL[1] - WHEEL_YL[0] - 2 * P["sprocket_disc_t_mm"],
                vol("SPROCKET_HUB"), 2, "sprocket hub between the discs (model 2.0 kg hub flange)")
    # CAD FINDINGS CLOSED (owner decision 9): module mount plates (8 mounts) and riser sections
    nm_ = 2 * len(MM_X)
    bx, tb, ts = MMG["box_bx_mm"], MMG["box_t_mm"], MMG["seat_t_mm"]
    prof = [(mm(y), mm(z)) for y, z in MMG["profile_yz_m"]]
    (ys0, z0), (yb1, _), (_, z1), (ys1, _), (_, zs1), (_, zs0) = prof
    add_plate("MOUNT_BOX_SIDE", "S355", tb, prof, count=2 * nm_, group="susp",
              note="module mount box side plate (YZ profile: under the hull V plate and 35 mm under the top run beside the band)")
    for pid, L_, w_, cnt, note in (("MOUNT_BOX_BOTTOM", yb1 - ys0, bx, nm_, "module mount box bottom (on the ground-clearance plane)"),
                                   ("MOUNT_BOX_TOP", yb1 - ys1, bx, nm_, "module mount box top beside the band"),
                                   ("MOUNT_BOX_STEP", zs1 - z1 + tb, bx, nm_, "module mount box step at the seat end"),
                                   ("MOUNT_BOX_END_IN", zs0 - z0, bx, nm_, "module mount box inner end plate"),
                                   ("MOUNT_BOX_END_OUT", z1 - z0, bx, nm_, "module mount box outer end plate")):
        add_plate(pid, "S355", tb, rect(L_, w_), count=cnt, group="susp", note=note)
    zv = lambda y: Z_PAN_BOT + abs(y) * (PAN_Z_KNEE - Z_PAN_BOT) / PAN_HW
    add_plate("MOUNT_SEAT", "S355", ts, rect(math.hypot(ys1 - ys0, zv(ys1) - zv(ys0)), bx), count=nm_, group="susp",
              circles=[], note="module mount seat on the hull V-plate underside, 4 x M16 10.9 (holes 18, pattern %g x %g)"
              % (MMG["bolt_sx_mm"], MMG["bolt_sy_mm"]))
    rbx, rby, rt = MMG["riser_mm"]
    add_section("MOUNT_RISER", "S355", "RHS %gx%gx%g" % (rbx, rby, rt), mm(MMG["riser_z_m"][1] - MMG["riser_z_m"][0]),
                (rbx * rby - (rbx - 2 * rt) * (rby - 2 * rt)) * mm(MMG["riser_z_m"][1] - MMG["riser_z_m"][0]) * 1e-9 * RHO_STEEL, nm_,
                "module mount riser on the frame-beam top (weld a %g all round)" % MMG["riser_weld_throat_mm"])


# ---------------------------------------------------------------------------
# Chassis / suspension mass per part: CAD solids vs the model BOM (task 7)
# ---------------------------------------------------------------------------
def chassis_mass_rows(sp_info, pan, front, ch_info):
    """(label, CAD kg, model kg, gated, note). gated: the CAD solid is the designed part (5 % gate in --verify); not gated:
    allowances, envelopes, catalogue items."""
    m = {k: v[1] for k, v in sp_info["mass"].items()}
    get = lambda *ks: sum(m.get(k, 0.0) for k in ks)
    n_st = 2 * len(STATIONS)
    SP = SU["mass"]["station_parts_kg"]
    rows = []

    def row(lab, cad, ref, gated, note=""):
        rows.append((lab, cad, ref, gated, note))
    row("station arm: tube + 2 end caps + boss (x10) vs station_parts.arm", get("ARM_TUBE", "ARM_CAP_P", "ARM_CAP_W", "ARM_BOSS"),
        n_st * SP["arm"], True, "model (CAD FINDINGS CLOSED): drawn tube %.1f long (%g past the pivot to %.1f past the wheel centre), 2 inner "
        "caps, boss, spindle bore" % (ARM_END - ARM_D0, ARM_D0, ARM_END - ARM_L))
    row("station arm fittings (x10) vs station_parts.arm_fittings (allowance)", get("ARM_FITTING"), n_st * SP["arm_fittings"], False,
        "CAD: pivot-end fitting plate only; the model 1.5 kg is an ASSUMED allowance")
    row("station lug, 2 plates (x10) vs station_parts.lug", get("LUG_1", "LUG_2"), n_st * SP["lug"], True,
        "model (CAD FINDINGS CLOSED): drawn trapezoid from n %g, round eye end r %g, cut by the saddle, hole" % (LUG_N0, EYE_R))
    row("station saddle (x10) vs station_parts.saddle", get("SADDLE"), n_st * SP["saddle"], True, "CAD: spindle notch")
    row("station spring, helix solid (x10) vs station_parts.spring", get("SPRING"), n_st * SP["spring"], True,
        "constant-pitch helix, closed-ground ends not modelled")
    row("station eye pins (x10) vs station_parts.pins", get("LOWER_PIN", "UPPER_PIN"), n_st * SP["pins"], True, "")
    row("station pivot: pin + clevis plate (x10) vs station_parts.pivot", get("PIVOT_PIN", "CLEVIS_PLATE"), n_st * SP["pivot"], True, "")
    row("station clevis support web (x10) vs station_parts.clevis_web", get("CLEVIS_WEB"), n_st * SP["clevis_web"], True,
        "CAD FINDINGS CLOSED: in the model (was a CAD-only part)")
    row("station upper bracket: 2 clevis plates + outrigger + post (x10) vs station_parts.upper_bracket",
        get("UB_CLEVIS_1", "UB_CLEVIS_2", "UB_OUTRIGGER", "UB_POST"), n_st * SP["upper_bracket"], True, "")
    row("  upper bracket clevis plates (x20) vs upper_bracket.clevis.mass_kg x 10", get("UB_CLEVIS_1", "UB_CLEVIS_2"), n_st * UBC["mass_kg"], True,
        "model (CAD FINDINGS CLOSED): drawn plate, eye end r %.1f to the outrigger, minus the SHS overlap and the hole" % UBC_R_END)
    row("  upper bracket outrigger (x10) vs upper_bracket.outrigger.mass_kg x 10", get("UB_OUTRIGGER"), n_st * UBO["mass_kg"], True, "")
    row("  upper bracket post (x10) vs upper_bracket.post.mass_kg x 10", get("UB_POST"), n_st * UBP["mass_kg"], True, "")
    row("station spherical bearings (x20, plain rings) vs station_parts.spherical_bearings", get("BRG_LOWER", "BRG_UPPER"),
        n_st * SP["spherical_bearings"], False, "catalogue mass in the model; CAD ring envelope")
    row("station coil-over solids (eyes, collars, seats, cup, shaft, damper body) vs station_parts.damper", get("CO_LOWER", "CO_UPPER"),
        n_st * SP["damper"], False, "bought-in damper: envelope solids (body modelled solid), not a mass")
    row("bump stops (MCU bumper x10) vs bump_stop.mass_kg - 0.05 kg cup washer", get("BUMPER"), n_st * (SBS["mass_kg"] - 0.05), False,
        "MCU 500 kg/m3 (ASSUMED); cup washer is in the coil-over lower solid")
    row("pivot bushings (x20) - no model line", get("BUSH_1", "BUSH_2"), 0.0, False, "steel envelope; not in the model")
    st_cad = (get("ARM_TUBE", "ARM_CAP_P", "ARM_CAP_W", "ARM_BOSS", "ARM_FITTING", "LUG_1", "LUG_2", "SADDLE", "SPRING", "LOWER_PIN",
                  "UPPER_PIN", "PIVOT_PIN", "CLEVIS_PLATE", "CLEVIS_WEB", "UB_CLEVIS_1", "UB_CLEVIS_2", "UB_OUTRIGGER", "UB_POST")
              + n_st * (SP["damper"] + SP["spherical_bearings"]))
    row("suspension_stations total (damper and bearings at the model mass; excl. bushings) vs chassis line", st_cad, SU["mass"]["total_kg"], False,
        "sum of the part rows above; includes the arm-fittings allowance shortfall")
    lines = dict(S_CHASSIS_LINES())
    pan_cad = sum(c.obj.val().Volume() for c in pan.children if c.name.startswith(("PAN_V", "PAN_SIDE", "PAN_END"))) * 1e-9 * RHO_STEEL
    _tbm = TBB["mass_parts_kg"]
    row("hull_tub_plates (V pan, rear end plate with the 2 tie cut-outs) vs chassis line + the cut-outs of tow_base_backing", pan_cad,
        lines["hull_tub_plates"] + _tbm["tie_cutouts"], True,
        "CAD pan half-width %.0f = model (inner gap / 2 - pan_band_gap %d; CAD FINDINGS CLOSED, was gap / 2 = %.0f)" % (PAN_HW, PAN_BAND_GAP, Y_BAND_IN))
    fb = get("SUS_BEAM", "SUS_EXT_F_IN", "SUS_EXT_F_OUT", "SUS_EXT_R_IN", "SUS_EXT_R_OUT", "AXLE_BOSS_F", "AXLE_BOSS_R",
             "AXLE_BOSS_F_DISC_IN", "AXLE_BOSS_F_DISC_OUT", "AXLE_BOSS_R_DISC_IN", "AXLE_BOSS_R_DISC_OUT")
    row("frame_beams: main RHS + 8 extension plates + 4 boss rings + 8 boss discs vs chassis line", fb, lines["frame_beams"], True,
        "CAD FINDINGS CLOSED: model = the drawn outline (step under the station-1 pivot) minus the boss disc, boss end discs added")
    row("module mounts: riser + box + seat (x8) vs chassis line module_mount_brackets", get(*["MOUNT_%d_%s" % (k + 1, q) for k in range(len(MM_X))
                                                                                              for q in ("RISER", "BOX", "SEAT")]),
        lines["module_mount_brackets"], True, "CAD FINDINGS CLOSED: designed mounts (structural.json chassis.module_mounts); bolts in the fastener allowance")
    row("road_wheels (tyre + base band + hub, x10) vs chassis line", get("WHEEL_TYRE", "WHEEL_BASE_BAND", "WHEEL_HUB"), lines["road_wheels"], True,
        "same relations as calc.py road_wheel")
    row("idlers (x2) vs chassis line", get("IDLER_TYRE", "IDLER_BASE_BAND", "IDLER_HUB"), lines["idlers"], True, "")
    row("sprockets (2 discs + hub, x2) vs chassis line", get("SPROCKET_DISC_1", "SPROCKET_DISC_2", "SPROCKET_HUB"), lines["sprockets"], False,
        "model ASSUMED (drive bars 3.0 kg each not modelled in the CAD)")
    hb_cad = get("SPINDLE", "WHEEL_BRG_1", "WHEEL_BRG_2", "IDLER_STUB_AXLE", "IDLER_BRG_1", "IDLER_BRG_2")
    sund = (n_st + 2) * (P["hub_sundries_kg"] + P["spindle_collar_kg"])
    row("hubs_bearings: spindles + bearings + idler stub axles vs chassis line minus sundries/collars (%.1f kg, not modelled)" % sund, hb_cad,
        lines["hubs_bearings"] - sund, False, "bearings modelled as plain rings (catalogue 0.344 kg); CAD idler stub adds a 45 mm journal")
    sp_len = SPINDLE_Y[1] - SPINDLE_Y[0]
    row("  spindles 45 x %.0f (x10) vs calc.py hubs_bearings spindle" % sp_len, get("SPINDLE"),
        n_st * math.pi / 4 * SPINDLE_D ** 2 * sp_len * 1e-9 * RHO_STEEL, True, "")
    rails = sum(c.obj.val().Volume() for c in front.children if c.name.startswith("FM_RAIL")) * 1e-9 * RHO_STEEL
    row("front_module_rails (2 x RHS %gx%gx%g) vs chassis line" % FM_RAIL, rails, lines["front_module_rails"], True, "")
    tow = (sum(c.obj.val().Volume() for c in front.children if c.name.startswith(("TOW_EYE_F", "TOW_CAP")))
           + sum(c.obj.val().Volume() for c in pan.children if c.name.startswith(("TOW_EYE_R", "RTOW_"))
                 and not c.name.startswith(("PAN_TB_BACKING", "PAN_TB_CHORD")))) * 1e-9 * RHO_STEEL
    row("tow_eyes (rear tow frame: 2 ties, beam, 2 caps, 2 lugs; front 2 lugs + 2 caps) vs chassis line", tow, lines["tow_eyes"], True,
        "CAD FINDINGS CLOSED: rear eyes on the rear tow frame; front inputs = drawn lugs and caps")
    row("tow_base_backing: 2 backing plates + top chord vs the chassis line parts (FINAL PASS)",
        sum(c.obj.val().Volume() for c in pan.children if c.name.startswith(("PAN_TB_BACKING", "PAN_TB_CHORD"))) * 1e-9 * RHO_STEEL,
        _tbm["backings"] + _tbm["chord"], True, "plate_fe.json tow_base sizes")
    if HPG:
        hp_cad = sum(c.obj.val().Volume() for c in pan.children if c.name.startswith("PAN_HP_")) * 1e-9 * RHO_STEEL
        row("hull_hard_points: 2 knee boxes (top plate, web), bulkheads, bolting blocks, rear closures vs chassis line (HULL HARD POINTS)", hp_cad,
            lines["hull_hard_points"], True, "model at the nominal block length; the end stations' blocks run on to the end supports in CAD")
    bl = ch_info["band_len_mm"] / 1000
    row("track_bands: CAD mid-plane length %.4f m x %.2f m x %g kg/m2 x 2 vs chassis line" % (bl, P["track_width_m"], P["track_band_areal_kg_m2"]),
        2 * bl * P["track_width_m"] * P["track_band_areal_kg_m2"], lines["track_bands"], True, "length from the CAD band at ride")
    row("tensioners: envelope only - not reconciled", 0.0, lines["tensioners"], False, "placeholder envelope, ASSUMED position")
    return rows


def S_CHASSIS_LINES():
    """chassis lines from spec.json chassis.lines: [(item, kg)]"""
    return [(r_["item"], r_["mass_kg"]) for r_ in S["chassis"]["lines"]]


# ---------------------------------------------------------------------------
# Suspension clearance engine (task 2): 3D BRep distances, model rule set
# ---------------------------------------------------------------------------
SKIP_CHECK = {"ARM_CAP_P", "ARM_CAP_W", "BUSH_1", "BUSH_2", "BRG_LOWER", "BRG_UPPER"}


def check_parts(i, zc):
    """moving parts of station i (0-based) at zc for the checks: spring as its OD envelope (model clearance shape), wheel as
    a r 180 x 185 envelope, coil-over ends split into the eye ring and the body (collar, seat, cup, shaft / damper body)"""
    g, mv = station_moving(STATIONS[i], zc, spring="envelope")
    out = []
    for nm, s_, grp, mat in mv:
        if nm.startswith("WHEEL_") or nm in SKIP_CHECK:
            continue
        if nm in ("CO_LOWER", "CO_UPPER"):
            E = g["M"] if nm == "CO_LOWER" else g["U"]
            d_ = g["w"] if nm == "CO_LOWER" else (-g["w"][0], -g["w"][1])
            pt = lambda t: (E[0] + d_[0] * t, E[1] + d_[1] * t)
            eye = cyl_tl(EYE_R, E, CO_YC - EYE_W / 2, CO_YC + EYE_W / 2).val().fuse(
                cyl_xz(COLLAR_D / 2, pt(EYE_R - 1), pt(SEAT_ALLOW - SEAT_T), CO_YC).val())          # eye ring + collar
            out.append((nm + "_EYE", eye, grp))
            out.append((nm + "_BODY", s_.val().cut(cyl_xz(SPR_OD, pt(-EYE_R - 5), pt(SEAT_ALLOW - SEAT_T), CO_YC).val()), grp))   # seat onwards
            continue
        out.append((nm, s_.val(), grp))
    out.append(("WHEEL", cyl_tl(WHEEL_R_BARE, g["W"], *WHEEL_YL).val(), "ARM"))
    return g, out


def pair_kind(where, na, ga, nb, gb):
    """where: 'own' (same station), 'frame' or 'other'. None = joint / internal (not checked), 'rule' = 15 mm rule, otherwise
    a special (reported separately)"""
    names = {na, nb}
    if where == "own":
        if ga == gb or {ga, gb} <= {"COL", "COU", "SPR"}:
            return None
        gs = {ga, gb}
        if gs == {"ARM", "COL"}:
            if "LOWER_PIN" in names and names & {"CO_LOWER_EYE", "CO_LOWER_BODY", "BUMPER"}:
                return None
            if names & {"LUG_1", "LUG_2"} and "CO_LOWER_EYE" in names:
                return "eye_axial_lower"
            if names & {"LUG_1", "LUG_2"} and "CO_LOWER_BODY" in names:
                return "eye_end_lower"
        if gs == {"ARM", "FIX"}:
            if "PIVOT_PIN" in names and names & {"ARM_BOSS", "ARM_FITTING"}:
                return None
            if "CLEVIS_PLATE" in names and names & {"ARM_BOSS", "ARM_FITTING"}:
                return "pivot_axial"
        if gs == {"COU", "FIX"}:
            if "UPPER_PIN" in names:
                return None
            if names & {"UB_CLEVIS_1", "UB_CLEVIS_2"} and "CO_UPPER_EYE" in names:
                return "eye_axial_upper"
            if names & {"UB_CLEVIS_1", "UB_CLEVIS_2"} and "CO_UPPER_BODY" in names:
                return "eye_end_upper"
        return "rule"
    if where == "frame" and na == "ARM_BOSS" and (nb == "SUS_BEAM" or nb.startswith("SUS_EXT")):
        return "pivot_axial"
    return "rule"


def bb_gap(a, b):
    A, B = a.BoundingBox(), b.BoundingBox()
    return max(B.xmin - A.xmax, A.xmin - B.xmax, B.ymin - A.ymax, A.ymin - B.ymax, B.zmin - A.zmax, A.zmin - B.zmax, 0.0)


def susp_clearances(reach=70.0, log=print):
    """Model rule set in 3D: every station, every state of ZCHK (rebound .. bump stop, 15 states) + the 3 g state; moving parts
    vs: the band (wheel i at zc, the others at the bump stop, model convention), every fixed part of every station and the
    frame, the station's own other moving bodies, the neighbours' moving parts at rebound / ride / bump stop. Fixed parts vs the
    band with every wheel at the bump stop (rule) and with one wheel at 3 g (reported). Left side; the right side is the mirror
    of the same solids. Pairs whose boxes are more than `reach` apart are not measured (reported as > reach)."""
    import time
    t0 = time.time()
    fixed = []
    for st in STATIONS:
        fixed += [(st["station"], nm, s_.val(), grp) for nm, s_, grp, mat in station_fixed(st)]
    for nm, s_, grp, mat in frame_parts():
        if nm.startswith(("IDLER_TYRE", "IDLER_BASE", "IDLER_HUB", "IDLER_BRG", "SPROCKET_")):
            continue
        fixed.append((0, nm, s_.val(), grp))
    for nm, c in (("IDLER_WHEEL", (X_IDLER, Z_AXLE)), ("SPROCKET", (-X_SPROCK, Z_AXLE))):
        fixed.append((0, nm, cyl_tl(WHEEL_R_BARE, c, *WHEEL_YL).val(), "FRAME"))
    cache = {}

    def mv(i, zc):
        k_ = (i, round(zc, 5))
        if k_ not in cache:
            cache[k_] = check_parts(i, zc)
        return cache[k_]
    res = dict(rule=defaultdict_min(), rule_3g=defaultdict_min(), band=defaultdict_min(), band_3g=defaultdict_min(),
               special=defaultdict_min(), special_3g=defaultdict_min(), fixed_band=defaultdict_min(), fixed_band_3g=defaultdict_min(),
               toprun=defaultdict_min(), toprun_3g=defaultdict_min(), n_dist=0)
    band_cache = {}

    def band(zs):
        k_ = tuple(round(z, 5) for z in zs)
        if k_ not in band_cache:
            b_ = band_solid(list(zs)).val()
            top = b_.intersect(box_span(-3000, 3000, -1, 3000, Z_AXLE, 2000).val())
            band_cache[k_] = (b_, top)
        return band_cache[k_]

    def upd(tab, key, d, where):
        if d < tab[key][0]:
            tab[key] = (d, where)
    states = [(z, False) for z in ZCHK] + [(Z_3G, True)]
    for i in range(len(STATIONS)):
        for zc, is3g in states:
            g, parts = mv(i, zc)
            zs = [Z_STOP] * 5
            zs[i] = zc
            b_all, b_top = band(zs)
            others = [(st_k, nm, s_, grp) for st_k, nm, s_, grp in fixed]
            others += [(i + 1, nm, s_, grp) for nm, s_, grp in parts]
            for j in (i - 1, i + 1):
                if 0 <= j < len(STATIONS):
                    for zn in (Z_FREE, Z_RIDE, Z_STOP):
                        others += [(-(j + 1), nm, s_, grp) for nm, s_, grp in mv(j, zn)[1]]
            tag = "st%d z%.1f" % (i + 1, zc)
            for a_i, (na, sa, ga) in enumerate(parts):
                # band
                if na == "WHEEL":
                    d = sa.distance(b_top); res["n_dist"] += 1
                    upd(res["toprun_3g" if is3g else "toprun"], "WHEEL/TOPRUN", d, tag)
                else:
                    d = sa.distance(b_all); res["n_dist"] += 1
                    upd(res["band_3g" if is3g else "band"], na + "/BAND", d, tag)
                for (sk, nb, sb, gb) in others:
                    if sk == i + 1 and nb == na:
                        continue
                    kind = pair_kind("own" if sk == i + 1 else ("frame" if sk == 0 else "other"), na, ga, nb, gb)
                    if kind is None:
                        continue
                    gap = bb_gap(sa, sb)
                    if gap > reach:
                        continue
                    d = sa.distance(sb); res["n_dist"] += 1
                    nbk = nb if sk >= 0 else "nb " + nb
                    key = "%s/%s" % (na, nbk)
                    where = "%s vs %s%s" % (tag, ("st%d " % abs(sk)) if sk else "", nb)
                    if kind == "rule":
                        upd(res["rule_3g" if is3g else "rule"], key, d, where)
                    else:
                        upd(res["special_3g" if is3g else "special"], kind + ": " + key, d, where)
        log("  station %d done (%d distance calls, %.0f s)" % (i + 1, res["n_dist"], time.time() - t0))
    # fixed parts vs the band
    b_stop, _ = band([Z_STOP] * 5)
    for (sk, nb, sb, gb) in fixed:
        if nb in ("IDLER_WHEEL", "SPROCKET"):
            continue
        d = sb.distance(b_stop); res["n_dist"] += 1
        upd(res["fixed_band"], ("st%d " % sk if sk else "") + nb, d, "all wheels at the bump stop")
        for i in range(len(STATIONS)):
            zs = [Z_STOP] * 5
            zs[i] = Z_3G
            b3, _ = band(zs)
            if bb_gap(sb, b3) > reach:
                continue
            d = sb.distance(b3); res["n_dist"] += 1
            upd(res["fixed_band_3g"], ("st%d " % sk if sk else "") + nb, d, "wheel %d at 3 g" % (i + 1))
    res["time_s"] = time.time() - t0
    return res


# CAD FINDINGS CLOSED (owner decision 1): fixed parts that are not joined >= 10 mm apart (ASSUMED assembly / weld-access rule;
# model suspension_rules.py clear_fix_m). Scope: track-module frame, every station's fixed parts, module mounts, hull pan, rear tow
# frame, rear bay. Joined pairs (welded, bolted, on one pin) by base name; same side (L / R) unless a part spans both sides.
FIX_SCOPE = ("SUS_BEAM", "SUS_EXT_", "AXLE_BOSS_", "IDLER_STUB_AXLE", "MOUNT_", "PIVOT_PIN", "CLEVIS_PLATE", "CLEVIS_WEB", "UB_", "UPPER_PIN",
             "PAN_V", "PAN_SIDE", "PAN_END", "PAN_TB_", "PAN_HP_", "RTOW_", "TOW_EYE_R", "REAR_BAY")
FIX_JOIN = [("SUS_BEAM", "SUS_EXT_*"), ("SUS_EXT_F_*", "AXLE_BOSS_F*"), ("SUS_EXT_R_*", "AXLE_BOSS_R*"), ("AXLE_BOSS_F", "AXLE_BOSS_F_DISC_*"),
            ("AXLE_BOSS_R", "AXLE_BOSS_R_DISC_*"), ("IDLER_STUB_AXLE", "AXLE_BOSS_F*"), ("IDLER_STUB_AXLE", "SUS_EXT_F_*"),
            ("PIVOT_PIN", "CLEVIS_PLATE"), ("PIVOT_PIN", "SUS_BEAM"), ("PIVOT_PIN", "SUS_EXT_*"), ("CLEVIS_PLATE", "CLEVIS_WEB"),
            ("CLEVIS_WEB", "SUS_BEAM"), ("CLEVIS_WEB", "SUS_EXT_*"), ("UB_CLEVIS_*", "UB_OUTRIGGER"), ("UB_OUTRIGGER", "UB_POST"),
            ("UB_POST", "SUS_BEAM"), ("UB_POST", "SUS_EXT_*"), ("UPPER_PIN", "UB_CLEVIS_*"),
            ("MOUNT_#_RISER", "SUS_BEAM"), ("MOUNT_#_RISER", "MOUNT_#_BOX"), ("MOUNT_#_BOX", "MOUNT_#_SEAT"), ("MOUNT_*_SEAT", "PAN_V"),
            ("MOUNT_*_BOX", "PAN_V"), ("PAN_*", "PAN_*"), ("REAR_BAY*", "REAR_BAY*"), ("REAR_BAY*", "PAN_END"), ("RTOW_TIE", "PAN_END"),
            ("RTOW_TIE", "REAR_BAY*"), ("RTOW_BEAM", "RTOW_TIE"), ("RTOW_CAP", "RTOW_TIE"), ("RTOW_CAP", "RTOW_BEAM"), ("TOW_EYE_R", "RTOW_CAP"),
            # FINAL PASS: tie through the end-plate cut-out onto the backing; backing welded in the pan corner; full-width top chord
            ("RTOW_TIE", "PAN_V"), ("RTOW_TIE", "PAN_TB_*")]          # PAN_TB_*: backing / chord, joined to the pan by ("PAN_*", "PAN_*")
FIX_BOTH_SIDES = ("RTOW_BEAM", "REAR_BAY", "PAN_END", "PAN_TB_CHORD")
# parts on the two faces of one plate they are both welded to (no access question between them): reported, not gated; the verify
# asserts their distance is that plate's thickness (+-0.5 mm), i.e. nothing else lies between them
FIX_THROUGH = [("PAN_V", "REAR_BAY_FIRE_BARRIER", "PAN_END", PAN_T), ("PAN_TB_BACKING", "MOUNT_*_SEAT", "PAN_V", PAN_T),
               ("PAN_TB_*", "REAR_BAY_FIRE_BARRIER", "PAN_END", PAN_T),
               ("PAN_HP_BLK", "MOUNT_*_SEAT", "PAN_V", PAN_T), ("PAN_HP_BH", "MOUNT_*_SEAT", "PAN_V", PAN_T),       # HULL HARD POINTS: block,
               ("PAN_HP_CLOSURE", "MOUNT_*_SEAT", "PAN_V", PAN_T), ("PAN_HP_LINER_B", "MOUNT_*_SEAT", "PAN_V", PAN_T),
               ("PAN_HP_CLOSURE", "REAR_BAY_FIRE_BARRIER", "PAN_END", PAN_T)]          # rear closure block / fire barrier: two faces of the end plate                                               # bulkheads, closure over the seats
# FINAL PASS:
# the tie now passes through the end plate onto the backing (joined to PAN_V); the rear mount seat (under the V plate) and the backing
# (on it) are on the two faces of the V plate


def _fx_parse(nm):
    """'SUS2L_UB_POST_L' -> (2, 'L', 'UB_POST'); 'MOUNT_3_BOX_R' -> (0, 'R', 'MOUNT_3_BOX'); 'PAN_V_L' -> (0, 'L', 'PAN_V')"""
    m = re.match(r"SUS(\d)([LR])_(.*)_[LR]$", nm)
    if m:
        return int(m.group(1)), m.group(2), m.group(3)
    m = re.match(r"(.*)_([LR])$", nm)
    if m:
        return 0, m.group(2), m.group(1)
    m = re.match(r"(TOW_EYE_R)([LR])$", nm)
    if m:
        return 0, m.group(2), m.group(1)
    return 0, "", nm


def _fx_joined(a, b):
    (sa, ga, na), (sb, gb, nb) = a, b
    if ga and gb and ga != gb and not (na.startswith(FIX_BOTH_SIDES) or nb.startswith(FIX_BOTH_SIDES)
                                       or (na.startswith("PAN_V") and nb.startswith("PAN_V"))):     # V halves welded at the keel
        return False
    if sa and sb and sa != sb:
        return False
    for p1, p2 in FIX_JOIN:
        for x, y in ((na, nb), (nb, na)):
            kx, ky = re.match(r"MOUNT_(\d)_", x), re.match(r"MOUNT_(\d)_", y)
            if ("#" in p1 and not kx) or ("#" in p2 and not ky):
                continue
            if "#" in p1 and "#" in p2 and kx.group(1) != ky.group(1):
                continue                                                  # '#': the same mount number on both parts
            q1 = p1.replace("#", kx.group(1)) if "#" in p1 else p1
            q2 = p2.replace("#", ky.group(1)) if "#" in p2 else p2
            if fnmatch.fnmatch(x, q1) and fnmatch.fnmatch(y, q2):
                return True
    return False


def _fx_through(a, b):
    """FIX_THROUGH entry for the pair (both orders) or None"""
    for p1, p2, plate, t in FIX_THROUGH:
        if (fnmatch.fnmatch(a, p1 + "*") and fnmatch.fnmatch(b, p2 + "*")) or (fnmatch.fnmatch(b, p1 + "*") and fnmatch.fnmatch(a, p2 + "*")):
            return plate, t
    return None


def fixed_fixed_check(items, lim=10.0, reach=40.0):
    """minimum BRep distance between fixed parts in FIX_SCOPE that are not joined (both sides); returns sorted [(d, a, b)] below
    reach and the number of distance calls"""
    sel = [(nm, s_, _fx_parse(nm), s_.BoundingBox()) for _, nm, s_ in items if nm.startswith(FIX_SCOPE) or re.match(r"SUS\d[LR]_", nm)]
    sel = [t for t in sel if t[2][2].startswith(FIX_SCOPE)]
    out, n, thr = [], 0, []
    for i in range(len(sel)):
        for j in range(i + 1, len(sel)):
            (na, sa, pa, ba), (nb, sb, pb, bb) = sel[i], sel[j]
            gap = max(bb.xmin - ba.xmax, ba.xmin - bb.xmax, bb.ymin - ba.ymax, ba.ymin - bb.ymax, bb.zmin - ba.zmax, ba.zmin - bb.zmax, 0)
            if gap > reach or _fx_joined(pa, pb):
                continue
            if pa[0] and pa[0] == pb[0] and pa[1] == pb[1] and {pa[2], pb[2]} == {"CLEVIS_WEB", "UB_POST"} and \
                    min(ba.xmax, bb.xmax) - max(ba.xmin, bb.xmin) > 0.01:
                continue                    # web welded to the post where they overlap in x (model rule)
            d = sa.distance(sb); n += 1
            th = _fx_through(pa[2], pb[2])
            if th:
                thr.append((d, na, nb, th[0], th[1]))
            elif d < reach:
                out.append((d, na, nb))
    return sorted(out), n, sorted(thr)


class defaultdict_min(dict):
    def __missing__(self, k):
        return (float("inf"), "")


# ---------------------------------------------------------------------------
# Vehicle measurements from the CAD (task 5) and rear-bay checks (task 4)
# ---------------------------------------------------------------------------
def solid_points(s_, defl=1.0):
    """vertices + sampled edge points of a solid (x, y, z)"""
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GCPnts import GCPnts_QuasiUniformDeflection
    pts = [(v.X, v.Y, v.Z) for v in s_.Vertices()]
    for e in s_.Edges():
        c = BRepAdaptor_Curve(e.wrapped)
        d = GCPnts_QuasiUniformDeflection(c, defl, c.FirstParameter(), c.LastParameter())
        if d.IsDone():
            pts += [(c.Value(d.Parameter(k + 1)).X(), c.Value(d.Parameter(k + 1)).Y(), c.Value(d.Parameter(k + 1)).Z()) for k in range(d.NbPoints())]
    return pts


def ramp_angles(items, front=True):
    """approach (front) / departure (rear) angle: smallest angle of a line tangent to the idler / sprocket envelope circle
    (x = +-1861, z = 420, r = 220, the band outer surface) on its outer-lower side through a body point that lies outside
    the circle and ahead of (front) / behind (rear) its centre. Bodies: every solid except the track bands and the parts
    inside the track loop. Returns (angle, point, solid) or None when no body point qualifies."""
    sx = 1 if front else -1
    cx, cz, r = (X_IDLER if front else -X_SPROCK), Z_AXLE, WHEEL_R
    best = None
    for asm_name, nm, s_ in items:
        if asm_name in ("suspension", "chassis_envelope") or nm.startswith("TRACK"):
            continue
        bb = s_.BoundingBox()
        if (front and bb.xmax < cx) or ((not front) and bb.xmin > cx) or bb.zmin > 1500:
            continue
        for x, y, z in solid_points(s_, 2.0):
            dx, dz = sx * (x - cx), z - cz
            dd = math.hypot(dx, dz)
            if dx <= 0 or dd <= r:
                continue
            a = math.degrees(math.atan2(dz, dx) + math.asin(r / dd))
            if best is None or a < best[0]:
                best = (a, (round(x, 1), round(z, 1)), nm)
    return best


def departure_cad(items):
    """CAD FINDINGS CLOSED (owner decision 7), same construct as calc.py departure_angles: smallest angle of a line tangent to the
    wheel-5 band envelope (r 220 about the wheel-5 centre at ride) on its lower-rear side that touches (a) the track rear run (common
    tangent to the sprocket envelope) or (b) a body point behind the wheel-5 centre (every solid except the track loop parts and
    bands). Returns dict (deg, governing, body point)."""
    W5 = pose(STATIONS[-1], Z_RIDE)["W"]
    r = WHEEL_R
    run = math.degrees(math.atan2(Z_AXLE - W5[1], X_SPROCK - abs(W5[0])))
    best = None
    for asm_name, nm, s_ in items:
        if asm_name in ("suspension", "chassis_envelope") or nm.startswith("TRACK"):
            continue
        bb = s_.BoundingBox()
        if bb.xmin > W5[0] or bb.zmin > 1500:
            continue
        for x, y, z in solid_points(s_, 2.0):
            dx, dz = W5[0] - x, z - W5[1]
            dd = math.hypot(dx, dz)
            if dx <= 0 or dd <= r:
                continue
            a = math.degrees(math.atan2(dz, dx) + math.asin(r / dd))
            if best is None or a < best[0]:
                best = (a, (round(x, 1), round(z, 1)), nm)
    dep = min(run, best[0]) if best else run
    return dict(departure=dep, track_rear_run=run, body=best, governing="track rear run" if (best is None or run <= best[0]) else best[2])


def tow_rope_envelopes():
    """ASSUMED rear towing hardware on the CAD FINDINGS CLOSED rear tow frame: bow shackle for the 22 mm pin (4.75 t class
    envelope) on the HORIZONTAL lug: pin 22 x 100 vertical through the hole, eyes OD 48 x 17 above and below the lug, bow 75 beyond
    the pin (+-24 lateral, +-30 vertical); rope / strop OD 24 from the bow aft to 300 behind the track end. Pulls within +-10 deg
    lateral (towing procedure limit): shackle bow and rope rotated about the pin axis by 0 / +10 / -10 deg. Left side; right =
    mirror. Returns {deg: (shackle, rope)}."""
    xh, yl = mm(RTF["lug_hole_x_m"]), mm(RTF["lug_y_m"])
    lz = [mm(v) for v in RTF["lug_z_m"]]
    zc = (lz[0] + lz[1]) / 2
    out = {}
    for deg in (0, 10, -10):
        pin = cyl_z(11, zc - 50, zc + 50, xh, yl)
        eyes = cyl_z(24, lz[1] + 1, lz[1] + 18, xh, yl).union(cyl_z(24, lz[0] - 18, lz[0] - 1, xh, yl))
        bow = box_span(xh - 75, xh - 24, yl - 24, yl + 24, zc - 30, zc + 30)
        L_rope = -X_REAR_END + 300 - abs(xh - 75)
        rope = cq.Workplane("YZ").center(yl, zc).circle(12).extrude(-L_rope).translate((xh - 75, 0, 0))
        bow = bow.rotate((xh, yl, 0), (xh, yl, 1), deg)
        rope = rope.rotate((xh, yl, 0), (xh, yl, 1), deg)
        out[deg] = (pin.union(eyes).union(bow), rope)
    return out


def main():
    verify = "--verify" in sys.argv
    for f in glob.glob(os.path.join(DXF_DIR, "*.dxf")) + glob.glob(os.path.join(STEP_DIR, "*.step")):
        os.remove(f)                    # no stale files from earlier revisions
    worst_pt = check_station_points()
    print("station kinematics reproduce the published station points to %.3f mm (structural.json stations)" % worst_pt)
    shell = build_capsule_shell()
    stiff, stf_info = build_stiffeners()
    liner = build_liner()
    cage, cage_info = build_cage()
    gate_open, gate_info = build_gate_open()
    pan, pan_info = build_floor_pan()
    front, fr_info = build_front_module()
    rear, rr_info = build_rear_module()
    susp, sp_info = build_suspension("ride")
    susp_b, spb_info = build_suspension("bump", with_bands=True)
    susp_r, spr_info = build_suspension("rebound", with_bands=True)
    chassis, ch_info = build_chassis()
    stub, stub_info = build_mast_stub()
    m_stow, stow_info = build_mast(raised=False)
    m_up, up_info = build_mast(raised=True)
    register_suspension_plates()

    parts = [("capsule_shell", shell), ("capsule_stiffeners", stiff), ("liner_panels", liner), ("cage", cage),
             ("floor_pan", pan), ("front_module", front), ("rear_module", rear), ("suspension", susp),
             ("chassis_envelope", chassis), ("mast_stub", stub), ("mast_stowed", m_stow)]
    extra = [("mast_raised", m_up), ("cage_gate_open", gate_open), ("suspension_bump", susp_b), ("suspension_rebound", susp_r)]
    for name, asm in parts + extra:
        p = os.path.join(STEP_DIR, name + ".step")
        asm.save(p, "STEP")
        print("wrote", os.path.relpath(p, HERE))
    full = cq.Assembly(name="fischer26medevac_v5_assembly")
    for name, asm in parts:
        full.add(asm, name=name)
    full.save(os.path.join(STEP_DIR, "assembly.step"), "STEP")
    print("wrote step/assembly.step (gate closed, mast stowed, suspension at ride)")
    stamp_step_headers(STEP_DIR)
    print("stamped rights in every STEP header")
    for pl in PLATES:
        write_dxf(pl)
    print("wrote %d DXF plates to dxf/" % len(PLATES))
    rows = reconciliation(stub_info)
    crow = chassis_mass_rows(sp_info, pan, front, ch_info)
    rows_gate = rows + [(lab, cad, ref, pct(cad, ref) if ref else 0.0, note) for lab, cad, ref, gated, note in crow if gated]
    tot = write_schedule(rows_gate)
    print("wrote plate_schedule.csv")

    print("\n=== Plate schedule totals ===")
    for m_, v in tot.items():
        print("  %-14s %8.1f kg" % (m_, v))
    print("=== Reconciliation (CAD vs model) ===")
    for label, cad, ref, d, note in rows:
        print("  %-100s %8.2f vs %8.2f  %+6.1f%%  %s" % (label, cad, ref, d, "OK" if abs(d) <= 5 else "OUTSIDE 5%"))
    print("=== Chassis and suspension mass per part: CAD solids vs model (task 7) ===")
    for lab, cad, ref, gated, note in crow:
        d_ = pct(cad, ref) if ref else float("nan")
        flag = ("OK" if abs(d_) <= 5 else "DELTA > 5 %") if gated else "info"
        print("  %-118s %8.2f vs %8.2f  %+7.1f%%  %-11s %s" % (lab, cad, ref, d_, flag, note))
    print("  stiffener solid-volume mass (from STEP solids): side %.2f, roof %.2f, front %.2f kg"
          % (stf_info["side"], stf_info["roof"], stf_info["front"]))

    def vol_mass(asm, prefix, rho=RHO_STEEL):
        return sum(c.obj.val().Volume() for c in asm.children if c.name.startswith(prefix)) * 1e-9 * rho
    print("=== Information rows (not in the 5 % gate) ===")
    for lab, cad, ref, note in (
            ("guard members vs front_module_mass.guard_kg", vol_mass(front, "GUARD_"), S["front_module_mass"]["guard_kg"],
             "front rails %.0f between the posts (model 0.98 m)" % (2 * FM_RAIL_Y)),
            ("deck vs front_module_mass.deck_kg", vol_mass(front, "FM_DECK", RHO_AL), S["front_module_mass"]["deck_kg"], ""),
            ("winch cradle vs params.m_winch_cradle", vol_mass(front, "CRADLE_"), P["m_winch_cradle"], "model incl. bolts and crush tubes"),
            ("adapter flats vs params.m_genset_adapter_bars", vol_mass(front, "GENSET_ADAPTER"), P["m_genset_adapter_bars"], "")):
        print("  %-100s %8.2f vs %8.2f  %+6.1f%%  %s" % (lab, cad, ref, pct(cad, ref), note))
    print("=== Front module ===")
    print("  genset-to-cage %d + genset %d + genset-to-guard %d + front rail SHS %d = %d mm; model front module %d"
          % (FM_GAP, GEN_L, FM_GAP, FR_A, FRONT_NEED, FRONT_AHEAD))
    tl = FL["tow_lug"]
    print("  rails RHS %gx%gx%g |Y| %.0f..%.0f; front tow eyes: end cap X %.0f..%.0f |Y| %.0f..%.0f; lug Z %.0f..%.0f, hole X %.0f, tip X %.0f "
          "(%.0f ahead of the guard face X %.0f)" % (FM_RAIL + (FM_RAIL_Y, FM_RAIL_Y + FM_RAIL[0]) + tuple(FL["tow_cap"][:4]) + (tl[4], tl[5], X_TOW_F,
                                                     tl[1], tl[1] - X_FRONT_END, X_FRONT_END)))
    f = fr_info
    fmt6 = lambda e: "X %.0f..%.0f Y %.0f..%.0f Z %.0f..%.0f" % tuple(e[:6])
    for k in ("deck", "rails", "gen", "post_f", "post_a", "top_long", "winch", "fairlead", "cool", "tank", "tow_cap", "tow_lug"):
        print("  %-9s %s" % (k, fmt6(f[k])))
    ex, ey0, ey1, ez = f["exh"]
    out_pt = cq.Vector(ex, ey1, ez)
    in_pt = cq.Vector(X_INTAKE, Y_INTAKE, Z_SHELL_TOP + INT_H)
    d_ei = (out_pt - in_pt).Length
    print("  exhaust outlet (%.0f, %.0f, %.0f) to intake mouth (%.0f, %.0f, %.0f): %.0f mm (FM-MED-008 > %d; model %.0f) -> %s"
          % (ex, ey1, ez, in_pt.x, in_pt.y, in_pt.z, d_ei, EXH_INT_MIN, EJ["exhaust_intake"]["separation_m"] * 1000,
             "OK" if d_ei > EXH_INT_MIN else "FAIL"))
    r = rr_info
    print("=== Rear module ===")
    print("  rear bay X %.0f..%.0f Y %.0f..%.0f Z %.0f..%.0f (model x %s); fire barrier X %.0f..%.0f; cage rear plane X %.0f -> the bay "
          "reaches %.0f mm behind it (outside the slat standoff)" % (r["bay"] + (str(V["rear_bay_x_m"]),) + r["barrier"] + (X_CAGE_R_OUT, X_CAGE_R_OUT - r["bay"][0])))
    print("  under-floor bays |Y| %.0f..%.0f Z %.0f..%.0f; shear pads X +-%.0f Y +-%.0f; pan half-width %.0f (band edge %.0f, gap %d)"
          % (UFB["y_in"], UFB["y_out"], UFB["z_bot"], UFB["z_top"], PAD_X, PAD_Y, PAN_HW, Y_BAND_IN, PAN_BAND_GAP))
    v_tot = UFB_VOL_L + BAY_R_L * BAY_R_W * BAY_R_H * 1e-6
    print("  battery volume: under-floor %.1f L (model %.1f) + rear %.1f L = %.1f L (model %.1f); pack %.0f Wh -> %.1f Wh/L (limit %d) -> %s"
          % (UFB_VOL_L, BP["under_floor_bays_l"], BAY_R_L * BAY_R_W * BAY_R_H * 1e-6, v_tot, BP["total_l"], PACK_WH, PACK_WH / v_tot,
             BP["assumed_min_pack_wh_per_l"], "OK" if PACK_WH / v_tot <= BP["assumed_min_pack_wh_per_l"] + 0.5 else "FAIL"))
    print("  rear tow frame: ties RHS %gx%gx%g |Y| %.0f..%.0f Z %.0f..%.0f X %.0f..%.0f; cross beam RHS %gx%gx%g X %.0f..%.0f; lugs %g mm "
          "horizontal, %g wide, hole %g at X %.0f |Y| %.0f, tip X %.0f" % (*RT_TIE, *[mm(v) for v in RTF["tie_y_m"]], *[mm(v) for v in RTF["tie_z_m"]],
                                                                       *[mm(v) for v in RTF["tie_x_m"]], *RT_BEAM, *[mm(v) for v in RTF["beam_x_m"]],
                                                                       RT_LUG_T, RT_LUG_W, RT_LUG_D0, mm(RTF["lug_hole_x_m"]), mm(RTF["lug_y_m"]),
                                                                       mm(RTF["lug_tip_x_m"])))
    print("=== Track modules and suspension ===")
    print("  band at ride: contact %.0f x %.0f, centres %.0f, ends X %.0f / %.0f, sprocket X -%.0f / idler X %.0f, Z %.0f, top run inner/outer Z %.0f/%.0f "
          "(model %.0f/%.0f); band mid-plane length %.1f mm (model %.3f m)"
          % (TRK_L, TRK_W, TRK_C, ch_info["track_x"][0], ch_info["track_x"][1], X_SPROCK, X_IDLER, Z_AXLE, Z_AXLE + WHEEL_R_BARE, Z_AXLE + WHEEL_R, Z_TOP_RUN_IN, Z_TOP_RUN_OUT,
             ch_info["band_len_mm"], next(v for k, v in S_CHASSIS_LINES() if k == "track_bands") / (2 * P["track_width_m"] * P["track_band_areal_kg_m2"])))
    print("  frame beam RHS %gx%gx%g |Y| %.0f..%.0f Z %.0f..%.0f X %.1f..%.1f; extensions to the axle bosses (R %d) at X -%.0f / %.0f; "
          "module mounts at X %s (structural.json chassis.module_mounts)"
          % (BEAM_W, BEAM_H, BEAM_T, BEAM_Y[0], BEAM_Y[1], BEAM_Z[0], BEAM_Z[1], BEAM_X[0], BEAM_X[1], BOSS_R_OUT, X_SPROCK, X_IDLER,
             ", ".join("%.0f" % x for x in MM_X)))
    print("  wheel heights: rebound %.1f, ride %.1f, static peak %.1f, bump stop %.1f, 3 g %.1f" % (Z_FREE, Z_RIDE, Z_STAT_B, Z_STOP, Z_3G))
    for info in (sp_info, spr_info, spb_info):
        for sy, k, g in info["geoms"]:
            print("  %-7s st%d wheel (%7.1f, %5.1f) arm %+6.2f deg; lower eye (%7.1f, %5.1f) upper (%7.1f, %5.1f); coil-over %.1f, spring %.1f"
                  % ((info["pos"], k) + g["W"] + (g["arm_deg"],) + g["M"] + g["U"] + (g["co_len"], g["spring_len"])))
    # ---- vehicle measurements (task 5) ----
    print("=== Vehicle measurements from the CAD (mast kit excluded) ===")
    items_all = [it for n_, a in parts if n_ != "mast_stowed" for it in solids_of(a)]
    meas = measure_vehicle(items_all)
    for lab, cad, ref, note in meas["rows"]:
        print("  %-60s CAD %9s  model %9s  %s" % (lab, cad, ref, note))
    png = os.path.join(HERE, "assembly_iso.png")
    render_png([chassis, susp, pan, front, rear, shell, stiff, cage, stub, m_stow], png)
    print("wrote", os.path.relpath(png, HERE))
    VERIFY_OUT.update(meas=meas, crow=crow, rows=rows)
    if not verify:
        return
    run_verify(parts, extra, rows_gate, items_all, gate_open, m_up, susp_b, susp_r, rear)


def measure_vehicle(items):
    """OAL (body / over the tow lugs), OAW, OAH, ground clearance, approach / departure angles, container fit"""
    def bbox(sel):
        return cq.Compound.makeCompound([s_ for _, _, s_ in sel]).BoundingBox()
    b_all = bbox(items)
    no_tow = [it for it in items if not it[1].startswith(("TOW_EYE_F", "TOW_CAP"))]
    b_body = bbox(no_tow)
    hull = [it for it in items if it[0] not in ("suspension", "chassis_envelope")]
    z_gc = min(s_.BoundingBox().zmin for _, _, s_ in hull)
    who_gc = sorted(set(nm for _, nm, s_ in hull if s_.BoundingBox().zmin < z_gc + 0.5))[:6]
    aa = ramp_angles(items, True)
    dep = departure_cad(items)
    rear_run = dep["track_rear_run"]
    front_run = math.degrees(math.atan2(Z_AXLE - Z_RIDE, X_IDLER - abs(pose(STATIONS[0], Z_RIDE)["W"][0])))
    E = EJ["transport"]
    door_w, door_h = E["container_door_wh_m"]
    L_in = E["container_internal_m"][0]
    rows = [
        ("OAL body (X extent without the front tow lugs and caps)", "%.1f" % (b_body.xmax - b_body.xmin), "%.1f" % OAL,
         "X %.1f .. %.1f (rear extremity: bay hood .. guard face)" % (b_body.xmin, b_body.xmax)),
        ("OAL over the tow lugs (all solids)", "%.1f" % (b_all.xmax - b_all.xmin), "%.1f" % mm(V["overall_len_over_tow_lugs_m"]),
         "X %.1f .. %.1f" % (b_all.xmin, b_all.xmax)),
        ("OAW (all solids)", "%.1f" % (b_all.ymax - b_all.ymin), "%.1f" % OAW, "cage; over the tracks %.0f" % (2 * (Y_BAND_IN + TRK_W))),
        ("OAH (all solids, mast kit removed)", "%.1f" % (b_all.zmax - b_all.zmin), "%.1f" % OAH, ""),
        ("ground clearance (lowest hull point between the bands)", "%.1f" % z_gc, "%.1f" % GC, ", ".join(who_gc)),
        ("approach angle (deg)", "%.1f" % aa[0], "%.1f" % V["approach_angle_deg"], "governing point %s on %s" % (aa[1], aa[2])),
        ("departure angle (deg): min(track rear run, body points over the wheel-5 envelope)", "%.2f" % dep["departure"], "%.1f" % V["departure_angle_deg"],
         "governing: %s" % dep["governing"]),
        ("departure, body-limited (deg)", "%.2f" % dep["body"][0] if dep["body"] else "none", "%.1f" % V["departure_angle_body_limited_deg"],
         ("governing point %s on %s" % (dep["body"][1], dep["body"][2])) if dep["body"] else "no body point behind wheel 5"),
        ("track rear run (wheel 5 to the sprocket envelope, deg)", "%.2f" % rear_run, "%.1f" % V["track_rear_run_deg"], "the band itself at the rear"),
        ("track front run (wheel 1 to the idler envelope, deg)", "%.2f" % front_run, "%.1f" % V["track_front_run_deg"], "information"),
        ("container length: 20 ft internal %.3f m vs OAL over lugs" % L_in, "%.1f" % (L_in * 1000 - (b_all.xmax - b_all.xmin)), "%.1f" % (E["clearance_m"]["length"] * 1000),
         "model clearance uses the body length"),
        ("container door width %.3f m vs OAW" % door_w, "%.1f" % (door_w * 1000 - (b_all.ymax - b_all.ymin)), "%.1f" % (E["clearance_m"]["door_width"] * 1000), ""),
        ("container door height %.3f m vs OAH (mast kit removed)" % door_h, "%.1f" % (door_h * 1000 - (b_all.zmax - b_all.zmin)),
         "%.1f" % (E["clearance_m"]["door_height"] * 1000), ""),
    ]
    return dict(rows=rows, b_all=b_all, b_body=b_body, z_gc=z_gc, approach=aa, departure=dep, rear_run=rear_run, front_run=front_run)


def run_verify(parts, extra, rows_gate, items_all, gate_open, m_up, susp_b, susp_r, rear):
    fails = []
    print("\n=== STEP re-import check ===")
    for name in [n for n, _ in parts] + [n for n, _ in extra] + ["assembly"]:
        p = os.path.join(STEP_DIR, name + ".step")
        shp = cq.importers.importStep(p)
        sol = shp.solids().vals()
        bb = cq.Compound.makeCompound(sol).BoundingBox()
        valid = all(s_.isValid() for s_ in sol)
        head = open(p, encoding="latin-1").read().partition("ENDSEC;")[0]
        stamped = all(k in head for k in ("Fischer Ventures EOOD", "Jan Fischer", "Fischer26MEDEVAC %s" % REV))
        if not (valid and stamped):
            fails.append("STEP " + name)
        print("  %-26s solids=%4d  bbox X[%.0f,%.0f] Y[%.0f,%.0f] Z[%.0f,%.0f]  valid=%s  rights-stamp=%s"
              % (name + ".step", len(sol), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, valid, stamped))
        if name == "assembly":
            abb = bb
    print("=== DXF rights text ===")
    dx = sorted(glob.glob(os.path.join(DXF_DIR, "*.dxf")))
    bad = [os.path.basename(f_) for f_ in dx if not all(k in open(f_, encoding="latin-1").read() for k in ("Fischer Ventures EOOD", "Jan Fischer"))]
    print("  %d DXF files, missing rights text: %s" % (len(dx), bad or "none"))
    if bad:
        fails.append("DXF rights")
    print("=== Envelope vs spec.vehicle (mast kit excluded; 5 mm gate) ===")
    meas = VERIFY_OUT["meas"]
    ba, bb_ = meas["b_all"], meas["b_body"]
    for lab, cad, ref in (("OAL body", bb_.xmax - bb_.xmin, OAL), ("OAL over the tow lugs", ba.xmax - ba.xmin, mm(V["overall_len_over_tow_lugs_m"])),
                          ("OAW", ba.ymax - ba.ymin, OAW), ("OAH", ba.zmax - ba.zmin, OAH)):
        ok = abs(cad - ref) <= 5
        if not ok:
            fails.append("envelope " + lab)
        print("  %-24s CAD %7.1f  spec %7.1f  delta %+6.1f  %s" % (lab, cad, ref, cad - ref, "OK" if ok else "FAIL"))
    # CAD FINDINGS CLOSED (owner decision 7): angles and ground clearance measured in CAD vs the model (published to 0.1 deg / 1 mm)
    dep = meas["departure"]
    for lab, cad, ref, tol in (("approach angle", meas["approach"][0], V["approach_angle_deg"], 0.15),
                               ("departure angle", dep["departure"], V["departure_angle_deg"], 0.15),
                               ("departure, body-limited", dep["body"][0] if dep["body"] else 999.0, V["departure_angle_body_limited_deg"], 0.15),
                               ("track rear run", meas["rear_run"], V["track_rear_run_deg"], 0.15),
                               ("track front run", meas["front_run"], V["track_front_run_deg"], 0.15),
                               ("ground clearance", meas["z_gc"], GC, 0.5)):
        ok = abs(cad - ref) <= tol
        if not ok:
            fails.append("measured " + lab)
        print("  %-24s CAD %7.2f  model %7.2f  delta %+6.2f  %s" % (lab, cad, ref, cad - ref, "OK" if ok else "FAIL"))
    print("  assembly.step incl. stowed mast: Z max %.1f (+%.1f above OAH, allowance 220)" % (abb.zmax, abb.zmax - OAH))
    if abb.zmax - OAH > 220:
        fails.append("stowed mast height")
    bad_rec = [r_ for r_ in rows_gate if abs(r_[3]) > 5]
    print("=== Mass reconciliation within 5 %%: %s ===" % ("all gated rows" if not bad_rec else "OUTSIDE: %s" % ["%s %+.1f%%" % (r_[0][:60], r_[3]) for r_ in bad_rec]))
    if bad_rec:
        fails.append("mass reconciliation")

    print("=== Clash check: all solids of assembly.step pairwise (bbox overlap -> boolean volume) ===")
    items = [it for _, a in parts for it in solids_of(a)]
    hits, n_bb, n_bool = clash_check(items)
    print("  %d solids, %d pairs with overlapping boxes, %d boolean intersections" % (len(items), n_bb, n_bool))
    for a, b, v in sorted(hits, key=lambda h: -h[2]):
        print("  %-52s x %-52s %10.1f mm3" % (a, b, v))
    print("  intersections > 1 mm3: %d%s" % (len(hits), " (target met)" if not hits else ""))
    for k, (n, v) in sorted(clash_groups(hits).items()):
        print("    group %-70s %3d pairs, %10.0f mm3" % (k, n, v))
    if hits:
        fails.append("clash (assembly)")
    print("=== Gate open vs every other solid (closed gate removed) ===")
    others = [it for it in items if not it[1].startswith("GATE_")]
    g_items = solids_of(gate_open)
    hits_g, _ = clash_check_focus(others + g_items, {"cage_gate_open"})
    print("  %s" % ("none" if not hits_g else hits_g))
    if hits_g:
        fails.append("clash (gate open)")
    print("=== Mast raised vs every other solid (stowed mast removed) ===")
    no_stow = [it for it in items if it[0] != "mast_stowed"]
    hits_m, _ = clash_check_focus(no_stow + solids_of(m_up), {"mast_raised"})
    print("  %s" % ("none" if not hits_m else hits_m))
    if hits_m:
        fails.append("clash (mast raised)")
    var_items = {"ride": items}
    for pos, asm_v in (("bump", susp_b), ("rebound", susp_r)):
        print("=== Suspension at %s (every wheel; bands moved) vs every other solid ===" % pos)
        base = [it for it in items if it[0] != "suspension" and not (it[0] == "chassis_envelope" and it[1].startswith("TRACK_"))]
        vi = base + solids_of(asm_v)
        hv, nb_ = clash_check_focus(vi, {asm_v.name})
        var_items[pos] = vi
        print("  %d moved solids, %d pairs with overlapping boxes, intersections > 1 mm3: %d" % (len(solids_of(asm_v)), nb_, len(hv)))
        for a, b, v in sorted(hv, key=lambda h: -h[2])[:8]:
            print("  %-52s x %-52s %10.1f mm3" % (a, b, v))
        for k, (n, v) in sorted(clash_groups(hv).items()):
            print("    group %-70s %3d pairs, %10.0f mm3" % (k, n, v))
        if hv:
            fails.append("clash (%s)" % pos)
    print("=== Gate swing, 5 deg steps 5..%d deg, against every other solid ===" % GATE_OPEN_DEG)
    worst = []
    byname = {nm: s_ for _, nm, s_ in items}
    near = [n for n in byname if n.startswith(("REAR_BAY_LID", "REAR_BAY_REAR", "FIBRE_GUIDE_TUBE", "VENT_INTAKE", "RTOW_", "TOW_EYE_R"))]
    swing_min = {}
    for deg in range(0, GATE_OPEN_DEG + 1, 5):
        gp, _, _ = gate_parts(deg)
        for nm, s_, kd in gp:
            if kd == "hinge":
                continue
            if deg:
                for hit_nm, v in keepout_check(nm, s_.val(), others):
                    worst.append((deg, nm, hit_nm, v))
            if kd in ("frame", "fairlead", "hood_frame"):
                for n2 in near:
                    d = s_.val().distance(byname[n2])
                    if n2 not in swing_min or d < swing_min[n2][0]:
                        swing_min[n2] = (d, deg, nm)
    print("  %s" % ("clear at every step" if not worst else worst[:10]))
    if worst:
        fails.append("gate swing")
    for k, (d, deg, nm) in sorted(swing_min.items(), key=lambda kv: kv[1][0]):
        print("  min distance gate -> %-22s %7.1f mm at %2d deg (%s)" % (k, d, deg, nm))
    print("=== Keep-out envelopes ===")
    ds = door_swing_envelope()
    hd = keepout_check("door", ds, [it for it in items if it[0] not in ("capsule_shell", "liner_panels")])
    hd_ng = [h for h in hd if "/GATE_" not in h[0]]
    print("  rear door swing: with the gate closed it meets %d gate solids (gate opens first, FM-ICD-010); every other solid: %s"
          % (len(hd) - len(hd_ng), "clear" if not hd_ng else hd_ng))
    hdo = keepout_check("door", ds, g_items)
    print("  rear door swing vs gate open: %s" % ("clear" if not hdo else hdo))
    rz = rail_zone_envelope()
    hr = keepout_check("rails", rz, [it for it in others if it[0] not in ("capsule_shell", "liner_panels")] + g_items)
    print("  litter slide rails deployed vs everything with the gate open: %s" % ("clear" if not hr else hr))
    hatch = box_span(HATCH_X0, HATCH_X1, Y_SHELL + 0.01, Y_SHELL + SIDE_WEB[0] + SIDE_FLG[1] + 50, HATCH_Z0, HATCH_Z1).val()
    hh = keepout_check("hatch", hatch, items)
    print("  hatch clear prism %.0f x %.0f: %s" % (HATCH_W, HATCH_H, "clear" if not hh else hh))
    if hd_ng or hdo or hr or hh:
        fails.append("keep-outs")
    print("=== Minimum distances (BRep, ride) ===")
    rear_flange = box_span(X_REAR_MAST - FLANGE / 2, X_REAR_MAST + FLANGE / 2, -MAST_Y - FLANGE / 2, -MAST_Y + FLANGE / 2,
                           Z_SHELL_TOP, Z_SHELL_TOP + FLANGE_T).val()
    rear_post = cyl_z(STUB_OD / 2, Z_SHELL_TOP, Z_STUB_TOP, X_REAR_MAST, -MAST_Y).val()
    dist_rows = []
    for key, a, b, before, lab in MIN_PAIRS:
        d, na, nb_ = dmin_items(items, a, b)
        dist_rows.append((key, lab, before, d, "%s / %s" % (na, nb_)))
    r_sweep = math.hypot(X_GATE_HINGE - (-CAGE_L / 2 + TUBE), Z_GATE_HINGE - Z_GATE_BOT)
    r_bay = math.hypot(X_GATE_HINGE - X_RBAY_R, Z_GATE_HINGE - Z_RBAY_TOP)
    dist_rows.append(("lid_gate_swing", "gate swing to rear bay lid (BRep over the swing, 5 deg steps)", 29.0,
                      min(swing_min.get("REAR_BAY_LID", (9e9,))[0], 9e9), ""))
    dist_rows.append(("tube_roller", "fibre guide tube to gate parts over the swing", 73.3, swing_min.get("FIBRE_GUIDE_TUBE", (0,))[0], ""))
    dist_rows.append(("pad_bay", "bobbin to rear mast-mount flange (provision, not in CAD)", 121.6, byname["FIBRE_SPOOL"].distance(rear_flange), ""))
    dist_rows.append(("pad_bay", "bobbin to a future rear stub post (provision)", 139.3, byname["FIBRE_SPOOL"].distance(rear_post), ""))
    for key, lab, before, d, who in dist_rows:
        print("  %-78s %8s -> %7.1f mm%s  [%s]" % (lab, "new" if before is None else "%.1f" % before, d, "" if d >= TIGHT else "  (< 25)", who))
    print("  analytic gate sweep: lowest gate point radius %.1f vs hinge-to-bay-lid-rear-corner %.1f" % (r_sweep, r_bay))

    print("=== Rear bay and rear towing (task 4) ===")
    bay = [it for it in items if it[1].startswith("REAR_BAY")]
    rb_rows = []
    for pos in ("ride", "bump", "rebound"):
        tr = [it for it in var_items[pos] if it[1].startswith("TRACK_")]
        d, na, nb_ = dmin_items(bay + tr, "REAR_BAY", "TRACK_")
        rb_rows.append(("bay_track", "rear bay to track band (%s)" % pos, d, "%s / %s" % (na, nb_)))
    # CAD FINDINGS CLOSED (owner decision 5): rear tow frame and the ASSUMED shackle / rope at 0 / +-10 deg; rules: hardware and
    # frame >= 35 mm from the band (every wheel position), >= 10 mm from the rear bay (fixed-to-fixed / hardware), gated
    envs = tow_rope_envelopes()
    tow_env = []
    for deg, (shk, rope) in envs.items():
        tow_env += [("tow", "SHACKLE_%+d_L" % deg, shk.val()), ("tow", "SHACKLE_%+d_R" % deg, shk.mirror("XZ").val()),
                    ("tow", "TOW_ROPE_%+d_L" % deg, rope.val()), ("tow", "TOW_ROPE_%+d_R" % deg, rope.mirror("XZ").val())]
    rtf = [it for it in items if it[1].startswith(("RTOW_", "TOW_EYE_R"))]
    tow_rule_rows = []
    for pos in ("ride", "bump", "rebound"):
        tr = [it for it in var_items[pos] if it[1].startswith("TRACK_")]
        for kind in ("SHACKLE", "TOW_ROPE"):
            d, na, nb_ = dmin_items(tow_env + tr, kind + "_*", "TRACK_")
            rb_rows.append(("tow_track", "%s (ASSUMED envelope, 0/+-10 deg) to track band (%s)" % (kind.lower().replace("_", " "), pos), d, "%s / %s" % (na, nb_)))
            tow_rule_rows.append((rb_rows[-1], 35.0))
        d, na, nb_ = dmin_items(rtf + tr, ["RTOW_", "TOW_EYE_R"], "TRACK_")
        rb_rows.append(("tow_track", "rear tow frame and lugs to track band (%s)" % pos, d, "%s / %s" % (na, nb_)))
        tow_rule_rows.append((rb_rows[-1], 35.0))
    for kind in ("SHACKLE", "TOW_ROPE"):
        d, na, nb_ = dmin_items(tow_env + bay, kind + "_*", "REAR_BAY")
        rb_rows.append(("tow_rope", "%s (ASSUMED envelope) to rear bay" % kind.lower().replace("_", " "), d, "%s / %s" % (na, nb_)))
        tow_rule_rows.append((rb_rows[-1], 10.0))
        gate = [it for it in items if it[1].startswith(("GATE_", "FRAME_POST_R"))]
        d, na, nb_ = dmin_items(tow_env + gate, kind + "_*", ["GATE_", "FRAME_POST_R"])
        rb_rows.append(("tow_rope", "%s (ASSUMED envelope) to gate / cage rear posts (closed)" % kind.lower().replace("_", " "), d, "%s / %s" % (na, nb_)))
    d, na, nb_ = dmin_items(rtf + bay, "RTOW_BEAM", "REAR_BAY")
    rb_rows.append(("fix_fix", "rear tow-frame cross beam to rear bay (not joined)", d, "%s / %s" % (na, nb_)))
    tow_rule_rows.append((rb_rows[-1], 10.0))
    for key, lab, d, who in rb_rows:
        print("  %-78s %7.1f mm  [%s]" % (lab, d, who))
    for (key, lab, d, who), lim in tow_rule_rows:
        if d < lim - 1e-6:
            fails.append("rear towing: %s %.1f < %g" % (lab[:50], d, lim))
    ext_x = min(s_.BoundingBox().xmin for _, nm, s_ in rtf)
    print("  slot between the rear bay side (|Y| %.0f) and the band inner edge (|Y| %.0f): %.0f mm (ties |Y| %.0f..%.0f); rear lugs |Y| %.0f..%.0f, "
          "Z %.0f..%.0f, hole X %.0f, rear-most frame point X %.1f vs rear track end X %.1f"
          % (BAY_R_W / 2, Y_BAND_IN, Y_BAND_IN - BAY_R_W / 2, mm(RTF["tie_y_m"][0]), mm(RTF["tie_y_m"][1]), mm(RTF["lug_y_m"]) - RT_LUG_W / 2,
             mm(RTF["lug_y_m"]) + RT_LUG_W / 2, mm(RTF["lug_z_m"][0]), mm(RTF["lug_z_m"][1]), mm(RTF["lug_hole_x_m"]), ext_x, X_REAR_END))
    if ext_x < X_REAR_END - 0.5:
        fails.append("rear tow frame beyond the rear track end")
    if HD:
        # FINAL ENGINEERING PASS (owner decision 3): bay standoff hood (gate closed) - rules: >= 35 mm from the band (every wheel
        # position), from the rear tow frame and lugs and from the ASSUMED shackle / rope at 0 / +-10 deg; >= 10 mm from the rear bay;
        # standoffs measured from the solids; the gate swing (5..90 deg) and the gate-open clash already include the hood parts
        print("=== Rear bay standoff hood on the gate (FINAL PASS) ===")
        hood = [it for it in items if it[1].startswith("GATE_HOOD_")]
        hood_rows = []
        for pos in ("ride", "bump", "rebound"):
            tr = [it for it in var_items[pos] if it[1].startswith("TRACK_")]
            d, na, nb_ = dmin_items(hood + tr, "GATE_HOOD_", "TRACK_")
            hood_rows.append(("hood to track band (%s)" % pos, d, 35.0, "%s / %s" % (na, nb_)))
        d, na, nb_ = dmin_items(hood + rtf, "GATE_HOOD_", ["RTOW_", "TOW_EYE_R"])
        hood_rows.append(("hood to rear tow frame and lugs", d, 35.0, "%s / %s" % (na, nb_)))
        for kind in ("SHACKLE", "TOW_ROPE"):
            d, na, nb_ = dmin_items(hood + tow_env, "GATE_HOOD_", kind + "_*")
            hood_rows.append(("hood to the %s (ASSUMED envelope, 0/+-10 deg)" % kind.lower().replace("_", " "), d, 35.0, "%s / %s" % (na, nb_)))
        d, na, nb_ = dmin_items(hood + bay, "GATE_HOOD_", "REAR_BAY")
        hood_rows.append(("hood to rear bay", d, 10.0, "%s / %s" % (na, nb_)))
        for lab, d, lim, who in hood_rows:
            print("  %-70s %7.1f mm  rule >= %g: %s  [%s]" % (lab, d, lim, "OK" if d >= lim - 1e-6 else "FAIL", who))
            if d < lim - 1e-6:
                fails.append("bay hood: %s" % lab[:40])
        hb_ = cq.Compound.makeCompound([s_ for _, _, s_ in hood]).BoundingBox()
        st_r, st_t = X_RBAY_R - hb_.xmin, hb_.zmax - Z_RBAY_TOP
        print("  hood X %.1f..%.1f |Y| <= %.1f Z %.1f..%.1f: rear standoff from the bay rear face %.1f (model %.0f), top standoff over the lid %.1f "
              "(model %.0f)" % (hb_.xmin, hb_.xmax, hb_.ymax, hb_.zmin, hb_.zmax, st_r, mm(HD["standoff_rear_m"]), st_t, mm(HD["standoff_top_m"])))
        if abs(st_r - mm(HD["standoff_rear_m"])) > 0.5 or abs(st_t - mm(HD["standoff_top_m"])) > 0.5:
            fails.append("bay hood standoff")
        VERIFY_OUT["hood"] = hood_rows

    print("=== Suspension clearances, model rule set in 3D (task 2) ===")
    sc = susp_clearances(log=print)
    VERIFY_OUT["susp"] = sc

    def show(title, tab, lim, n=40):
        print("  -- %s --" % title)
        for k_, (d, wh) in sorted(tab.items(), key=lambda kv: kv[1][0])[:n]:
            print("    %-58s %7.1f mm %s [%s]" % (k_, d, ("OK" if d >= lim - 1e-6 else "BELOW %g" % lim) if lim else "", wh))
    show("moving parts vs band (rebound .. bump stop), rule >= 35", sc["band"], 35.0)
    show("road wheel vs top run (rebound .. bump stop), rule >= 35", sc["toprun"], 35.0)
    show("fixed parts vs band, every wheel at the bump stop, rule >= 35", sc["fixed_band"], 35.0)
    show("moving parts vs moving / fixed parts (rebound .. bump stop), rule >= 15", sc["rule"], 15.0, 45)
    show("joint / same-pin specials (rebound .. bump stop): axial floats and eye ends", sc["special"], 0.0)
    show("3 g state (reported, not a rule): moving parts vs band", sc["band_3g"], 0.0, 12)
    show("3 g state: wheel vs top run", sc["toprun_3g"], 0.0)
    show("3 g state: fixed parts vs band with one wheel at 3 g", sc["fixed_band_3g"], 0.0, 12)
    show("3 g state: moving parts vs moving / fixed", sc["rule_3g"], 0.0, 12)
    # CAD FINDINGS CLOSED (owner decision 8): 3 g information values, CAD vs the model (structural.json suspension.clearances)
    SCL = SU["clearances"]
    b3 = min(v[0] for v in sc["band_3g"].values())
    fb3 = min(v[0] for v in sc["fixed_band_3g"].values())
    print("  3 g information (no rule; no contact required): moving parts to band CAD %.1f / model %.1f mm; fixed parts to band CAD %.1f "
          "(%s) / model %.1f mm (%s)" % (b3, SCL["band_min_3g_mm"], fb3, min(sc["fixed_band_3g"].items(), key=lambda kv: kv[1][0])[0],
                                        SCL["band_min_3g_fixed_mm"], SCL["band_tag_3g_fixed"]))
    if min(b3, fb3) <= 0:
        fails.append("3 g contact with the band")
    bmin = min(v[0] for v in sc["band"].values())
    fbmin = min(v[0] for v in sc["fixed_band"].values())
    tmin = min(v[0] for v in sc["toprun"].values())
    rmin = min(v[0] for v in sc["rule"].values())
    print("  minima: band %.1f, fixed-to-band %.1f, wheel-to-top-run %.1f, moving %.1f (%d distance calls, %.0f s)"
          % (bmin, fbmin, tmin, rmin, sc["n_dist"], sc["time_s"]))
    if bmin < 35 - 1e-6 or fbmin < 35 - 1e-6 or tmin < 35 - 1e-6:
        fails.append("suspension band clearance < 35")
    if rmin < 15 - 1e-6:
        fails.append("suspension moving clearance < 15")
    print("=== Fixed parts not joined, rule >= 10 mm (owner decision 1, ASSUMED access rule; frame, stations, mounts, pan, rear tow frame, bay) ===")
    ffx, nff, fthr = fixed_fixed_check(items)
    for d, na, nb_ in ffx[:16]:
        print("    %-40s %-40s %7.1f mm %s" % (na, nb_, d, "OK" if d >= 10 - 1e-6 else "BELOW 10"))
    print("  %d distance calls; minimum %s" % (nff, "%.1f mm" % ffx[0][0] if ffx else "> 40 mm"))
    for d, na, nb_, plate, t in fthr:
        ok_t = abs(d - t) <= 0.5
        print("    on the two faces of %s (t %g, not gated): %-26s %-26s %6.1f mm %s" % (plate, t, na, nb_, d, "= plate t" if ok_t else "NOT the plate t"))
        if not ok_t:
            fails.append("fixed pair %s / %s not separated by %s only" % (na, nb_, plate))
    VERIFY_OUT["fixed_fixed"] = ffx
    if ffx and ffx[0][0] < 10 - 1e-6:
        fails.append("fixed-to-fixed clearance < 10")

    print("=== Tolerance stacks (worst case = nominal - sum; RSS = nominal - sqrt(sum of squares)) ===")
    stacks = []

    def stack(key, lab, d):
        wc, rss, c = stack_row(key, d)
        stacks.append((lab, d, wc, rss, c))
        print("  %-84s nominal %6.1f  worst %6.1f  RSS %6.1f  %s  [%s]" % (lab, d, wc, rss, "OK" if wc > 0 else "WC <= 0",
                                                                           "; ".join("%s +-%g" % ct for ct in c)))
        if wc <= 0:
            fails.append("stack " + lab[:50])
    for key, lab, before, d, who in dist_rows:
        if d < 50 or key == "toprun_cage":
            if key in STACK_RULES:
                stack(key, lab, d)
            else:
                print("  NO STACK DEFINED for %s" % lab)
                fails.append("stack missing")
    for key, lab, d, who in rb_rows:
        if d < 50:
            stack(key, lab, d)
    for k_, (d, wh) in sorted(sc["band"].items(), key=lambda kv: kv[1][0])[:3]:
        stack("band_moving", "band to %s (%s)" % (k_.split("/")[0], wh), d)
    for k_, (d, wh) in sorted(sc["fixed_band"].items(), key=lambda kv: kv[1][0])[:4]:
        stack("band_fixed", "band to %s (bump stop)" % k_, d)
    for k_, (d, wh) in sorted(sc["toprun"].items(), key=lambda kv: kv[1][0])[:1]:
        stack("wheel_toprun", "road wheel to top run (%s)" % wh, d)
    for k_, (d, wh) in sorted(sc["rule"].items(), key=lambda kv: kv[1][0]):
        if d >= 30:
            break
        a_, b_ = k_.split("/")[0], k_.split("/")[1]
        fixedish = any(t in k_ for t in ("CLEVIS", "UB_", "PIVOT_PIN", "SUS_", "AXLE", "IDLER", "TENSIONER", "HUB_MOTOR", "SPROCKET", "UPPER_PIN"))
        stack("susp_fix" if fixedish else "susp_move", "%s (%s)" % (k_, wh), d)
    for k_, (d, wh) in sorted(sc["special"].items(), key=lambda kv: kv[1][0]):
        stack("pivot_axial" if k_.startswith("pivot_axial") else ("eye_axial" if k_.startswith("eye_axial") else "eye_end"), "%s (%s)" % (k_, wh), d)
    for d, na, nb_ in VERIFY_OUT.get("fixed_fixed", [])[:6]:
        stack("fix_fix", "fixed %s / %s" % (na, nb_), d)
    print("=== Openings, doc 11 reconciliation (FM-MFG-011 steel aperture +1/-0; clear width by the liner, FM-MFG-010 +0/-5) ===")
    ap = aperture_stacks()
    for lab, nom, req, lo, hi, c in ap:
        print("  %-100s nominal %5.0f  range %6.1f .. %6.1f  required >= %d: %s  [%s]"
              % (lab, nom, lo, hi, req, "OK" if lo >= req else "min %+.1f" % (lo - req), "; ".join("%s %s" % ct for ct in c)))
    print("=== verify %s ===" % ("PASS" if not fails else "FAIL: " + ", ".join(dict.fromkeys(fails))))
    VERIFY_OUT.update(dist_rows=dist_rows, rb_rows=rb_rows, stacks=stacks, apertures=ap, swing_min=swing_min, fails=fails, hits=hits)


VERIFY_OUT = {}


if __name__ == "__main__":
    main()
