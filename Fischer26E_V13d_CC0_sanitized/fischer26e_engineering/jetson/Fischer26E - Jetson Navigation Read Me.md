# jetson/ — Fischer 26E navigation software, reference implementation (revision 13)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

**Not flight software.** `f26nav` is the decision logic `fischer26e_nav`, `fischer26e_aj` (R-AJ-8) and `fischer26e_modes`
specify for the Jetson, written so that it can be tested: the EKF source-set manager (external navigation by default, GNSS only
after it agrees with the image chain inside the gate for the dwell, dead reckoning on chain loss), the running position sigma,
the time ceiling, and the VISION_POSITION_ESTIMATE field dicts. The image matcher, the VIO front end, the MAVLink transport and
signing, and all I/O are not here. Every parameter is read from `f26nav/params.json`, which `make_26e_jetson_params.py` writes
from the package; nothing is typed in the runtime.

Run the tests: `python3 jetson/tests/test_f26nav.py` (7 tests, pure stdlib). Run the synthetic sortie: `python3 -m f26nav`
from `jetson/`.

What R-AJ-8 demands and what is shown here: "a spoofed fix injected in HIL never moves the aircraft's position estimate" is
shown at unit level (`test_spoofed_gnss_never_changes_the_set_and_is_logged`); the HIL demonstration with the real FC and
receiver remains the acceptance and has not been done.
