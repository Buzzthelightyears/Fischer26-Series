# BRIEF — module `loft` : fuselage loft lines, CAD model, internal arrangement

Closes two "Missing" entries: "fuselage loft lines and a CAD model" (Configuration
row) and "a real internal arrangement drawing" (Volume & packaging row). Layer 1
has a 2.30 x 0.430 x 0.32 m box and a volume closure with 102 L margin, but no
shape. Import layer 1's geometry block, `volume_closure()`, the wetted-area
constants, the mass items and their arms, and the store/bay geometry.

## 1. A parametric loft
Fuselage as stations with superelliptic (or piecewise) cross-sections: nose,
forebody, the constant-section bay region that must contain the semi-recessed
stores, the wing carry-through, aft taper, tail boom/empennage attachment. Every
station's width, height, exponent and offset from a STATED analytic rule (power-law
nose, straight constant section, cosine or Sears-Haack-like aft closure). Check the
fineness ratio and the aft closure angle against a named separation criterion — an
aft body that closes too fast separates and layer 1's drag build-up becomes
optimistic. Print a full station offset table (station, half-breadths, heights at
buttock/waterlines) at a usable spacing: the table a shop or CAD operator types in.

## 2. Close the loop with layer 1
Compute the loft's true wetted area, cross-sectional area distribution, enclosed
volume and equivalent round diameter; compare each against SWET_FUSE, D_FUSE_EQ and
`volume_closure()`. Report the deltas. If the real loft has more wetted area than
the box approximation assumed, the drag polar is optimistic — say so and recompute
CD0, L/D, range and endurance through layer 1's own `drag_polar()`. Check the
cross-sectional area distribution for smoothness (no discontinuity at the bay or
the wing junction) and print the area-ruling curve.

## 3. The internal arrangement
Place every mass item from MASS_ITEMS at a real (x, y, z) with a real bounding box:
engine and accessories, fuel tank, payload/avionics, servos, the four store bays and
recesses, wing carry-through, the recovery pack (canopy pack volume from a stated
pack density and canopy area — say if it does not fit), catapult shoe, antennas,
airbag provisions. Then an automated CLASH CHECK: every pair of boxes tested for
intersection, every box tested for containment inside the loft's local cross-section
at its station, free volume recomputed. Print the pass/fail list. Layer 1's 102 L
margin was computed against a BOX; a real loft with a tapered nose and aft body has
far less usable volume. Quantify it. Verify the CG from your placed arrangement
against layer 1's envelope — where your arms cannot reproduce layer 1's, that is a
finding.

## 4. Drawings and a CAD model — real files into `out/`
* a multi-view general-arrangement SVG (plan, side, front, to scale, major
  dimensions, datum, MAC, CG range marked) — hand-written SVG, no libraries;
* an inboard-profile SVG (side view with every item drawn in place and labelled,
  plus a section through the bay);
* a Wavefront `.obj` of the lofted fuselage plus wing and tail surfaces, triangulated
  from your station data, wing from NACA 4415 ordinates with the real taper, twist,
  dihedral and incidence from layer 1, so a CAD package can import it;
* a plain-ASCII `.dxf` of the station sections and the wing ribs for cutting;
* a plain-text station offset table.
Say in the report which file is which and what a shop does with it.

## 5. Wing and tail geometry
NACA 4415 coordinates from the 4-digit equations, thickness applied NORMAL to the
camber line (the naive vertical addition is a known error — do it correctly). Rib
stations, rib chord/twist/incidence per station, the spar cutout in each rib at the
depth layer 2's spar needs (import the spar height), and a rib table.

## selfcheck()
Airfoil closes at the TE and its computed max thickness equals 15% within
tolerance; loft volume by two independent integrations agrees; the clash checker
correctly flags a deliberately overlapping test pair; wetted area exceeds the
isoperimetric lower bound set by the enclosed volume.
