# Fischer 26E on ArduPlane — how to load it and how it was tested

Everything here is generated or driven by `fischer26e_ardu.py`, the package's
eighteenth module. Re-run it after any change to the aircraft and every file
below follows.

## What you load on the aircraft

| file (in `out/ardupilot/`) | what it is |
|---|---|
| `fischer26e.param` | ArduPlane **Plane-4.7.1** parameters. Every line names the module and symbol it came from. Load with Mission Planner / QGC / MAVProxy (`param load`). |
| `fischer26e_recovery.lua` | Releases the canopy when RTL has the aircraft over home at the deployment height (armed by `SCR_USER1 = 1`). Copy to the flight controller's `APM/scripts/`. |
| `fischer26e_icing.lua` | R-ENV-7: `SCR_USER2 = 1` (operator-declared icing) raises the speed floor to `fcs`'s iced floor; `0` restores it. |
| `fischer26e_sortie.waypoints` | The design sortie: rail takeoff, loiter-climb to 3,200 m AGL, 1.5 h on station, descend over home, release. **Anchored to ArduPilot's SITL test site: re-anchor before use.** |

What the file deliberately does **not** set, because it depends on the
hardware in front of you: servo directions and PWM end points, the RC map and
flight-mode switch, sensor types (`ARSPD_TYPE`, `BATT_MONITOR` and its scaling),
compass, RC/GCS failsafe actions, geofence. Rig the surfaces so full PWM gives
±20° aileron, ±25° elevator, ±25° rudder (`sd.DA_MAX/DE_MAX/DR_MAX`): every
rate gain in the file assumes it.

## What is only for the simulator

| file | what it is |
|---|---|
| `out/ardupilot/fischer26e_model.json` | The aircraft for `sim26e.py`: mass, inertia tensor, `dyn`'s derivatives, `prop`'s thrust, `ops`'s rail, `rec`'s canopy. |
| `out/ardupilot/fischer26e_sitl.parm` | Simulator-only overlay (physics rate, SITL sensor types). Never load it on an aircraft. |
| `ardupilot/sim26e.py` | The flight model as an ArduPilot JSON SITL backend (UDP 9002), stdlib only. |
| `ardupilot/run_sitl.py` | Starts the model and ArduPlane SITL, checks every parameter took, flies a mission, logs. Needs pymavlink. |
| `ardupilot/analyze_sitl.py` | Figures of merit from a run directory. |
| `ardupilot/sitl_results.json` | The runs recorded for this release (the page `Fischer26E - Chapter ARDU.md` prints them). |

## Reproducing the SITL runs

Rev 6 status: ArduPlane SITL and pymavlink were not available when revision 6 was built, so no SITL run exists for the rev 6 aircraft or for its new descent leg (DO_CHANGE_SPEED to V_Cmax, sink derived from `pd.drag_polar`). `sitl_results.json` still holds the rev 4 runs, unchanged and labelled as such. Re-run the commands below before relying on the descent.

```sh
git clone --depth 1 --branch Plane-4.7.1 --recurse-submodules --shallow-submodules \
    https://github.com/ArduPilot/ardupilot.git
cd ardupilot && ./waf configure --board sitl && ./waf plane      # ~10 min on 2 cores
pip install pymavlink
cd <package>/ardupilot
python3 run_sitl.py --ardupilot <path-to-ardupilot> --mission check --out ../out/sitl_check
python3 analyze_sitl.py ../out/sitl_check
python3 run_sitl.py --ardupilot <path> --mission check --wind 0,-6,0 --turb 1.5432 --seed 7 --out ../out/sitl_turb
python3 run_sitl.py --ardupilot <path> --mission sortie --speedup 12 --out ../out/sitl_sortie   # ~1.5 h wall
```

## Two bridge defects the runs found, both fixed

* **The JSON `airspeed` field is TRUE airspeed.** ArduPilot's SITL airspeed sensor
  (`libraries/AP_HAL_SITL/sitl_airspeed.cpp`, Plane-4.7.1) divides what it is given by
  EAS2TAS. `sim26e.py` first sent EAS, so the autopilot read EAS/EAS2TAS and flew 7%
  fast at the check altitude and 20% fast at 3,700 m AMSL, while its own telemetry showed
  AIRSPEED_CRUISE to the decimal. The design sortie on that bridge drew 1,661 W on
  station instead of the package's ~1,300 W and reached the battery-low failsafe after
  1.34 h. `analyze_sitl.py` now also reports the station airspeed and power from the
  model's truth, which is how it was caught. The parameter file was not at fault: a
  real pitot reads EAS.
* **Turbulence.** The first model used one 533 m scale length at every height and froze
  the gust under the canopy; see below.

## The limits of the test

The model is rigid: the wing and boom modes the notches are there for do not
exist in it, so the notches are exercised only as the phase they cost. It is
`dyn`'s linear derivatives about the design cruise up to a lift break at
`pd.CLMAX_3D` — post-stall behaviour is a placeholder, not an analysis. There
is no propwash on the tail (A-39), no ground effect, and turbulence uses
MIL-HDBK-1797's Dryden intensities and scale lengths against height, each axis
shaped first-order (the right break frequency, not the v/w roll-off). The first
turbulence run used one 533 m scale length at every height: a 30 s correlated
downdraft at 30 m that flew the aircraft into the ground on its takeoff climb at
1.5 m/s of available climb. That was the model, not the parameter file; it is
recorded in `sitl_results.json` with the corrected run. A SITL pass says the parameter file
is consistent with the package's own aircraft; it does not say the aircraft is
the package's aircraft. That is what the HIL bench (R-ARDU-1), the GVT
(R-ARDU-2) and an AUTOTUNE flight (R-ARDU-3) are for.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
