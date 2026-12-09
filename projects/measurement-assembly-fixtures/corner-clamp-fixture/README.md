# Corner clamp fixture

A ribbed right-angle fixture for aligning a light glue-up or holding two pieces
while an external clamp is fitted. The two broad reference planes meet at a
relieved corner. A 5 mm radius through-relief and open glue escape channels keep
a small glue bead from occupying the reference intersection. External clamp
envelopes are checked separately from jaw access through the gabled ports.

Print one `corner-fixture`, flat floor down. Its nominal envelope is
144 × 144 × 38 mm. The arms extend 120 mm from the inside intersection. Each
fence is 6 mm thick and 32 mm high above a 6 mm floor. Three 6 mm ribs support
each exterior face. The inner landing is 24 mm wide; the exterior reach is
24 mm. This is a positioning fixture, not a calibrated machinist square.

## Clamp access and stock assumptions

Two ports per wall are centred 40 and 88 mm from the corner. Each is 20 mm wide,
starts 4 mm above the floor, has a 10 mm straight section and a 45-degree gabled
roof. This leaves an 8 mm upper wall at the roof peak. Ribs are at 16, 64 and
112 mm, clear of the access stations. The declared loose jaw envelope is
14 mm wide × 10 mm insertion depth × 8 mm high.

A separate generic C-clamp envelope straddles a wall and 18 mm wide stock.
Its pads occupy Z = 26–34 mm; its upper spine is 4 mm above the fence. The
checker verifies real pad contact without body interference. It does not claim
that the same clamp travels through the ports, or that any named commercial
clamp matches this envelope. A real clamp must be measured.

## Measurement and setup checklist

- Measure stock thickness, width, contact flatness and the complete inside
  corner. The default pair is a butt-style arrangement: one piece runs to the
  corner, and the second begins beyond its 18 mm width.
- Check that each workpiece rests on the horizontal landing and touches its
  intended reference fence without bridging over glue or debris.
- Measure actual clamp jaw width, depth, throat, pad travel and head shape.
  Confirm that screw handles and frames clear the ribs through the complete
  tightening and removal motion.
- Verify the printed reference angle and straightness with the owner's known
  reference before glue-up. CAD's exact 90-degree normals do not establish the
  angle of an anisotropic, cooled print.
- Check glue compatibility on a coupon and keep glue out of the contact faces.
  Wax, tape or other release layers alter the reference location and friction.

Adjust arm length, inside landing, outside reach, wall/rib dimensions, access
stations, port width and roof height through `params.json`. The generator
rejects closely spaced ports, thin lower/upper walls, a weak groove floor and
ports too close to the corner or arm end. Moving ports without checking rib
positions can obstruct a chosen real clamp; the declared access witness must
still pass.

## Printing and limits

The base-down orientation puts the 6 mm floor on the bed and lets the ribs
narrow progressively upward. The access roofs close at 45 degrees. Print the
full-height `window-section` coupon to inspect the real first layers, rib toes,
diagonal roof paths and upper ligament before printing the complete fixture.
Automatic support generation and actual deposited layers are separate receipts;
a mesh-only overhang screen cannot certify the roof.

The independent validator reads exported STEP reference-face normals, actual
STL port widths and groove floor thickness. Generic workpieces must have positive
gravity bearing, a downward stop and a lifted negative, and must lift clear.
Clamp pads have actual geometric contact against both fence and stock. No force,
deflection, creep, impact, torque, adhesion or printed squareness rating is
established. Use external clamps gently during initial physical evaluation and
do not substitute this fixture for a load-bearing structure or metrology tool.
