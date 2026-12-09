# PCB slide cradle

An open twin-rail fixture for **cold, unpowered inspection and light assembly**
of a small circuit board. Two independent sliding carriages carry four separate
bolted edge rests. Side screws press onto the rail sides to lock the chosen
length; the board remains gravity-supported on its unpopulated edge zones.
There are no printed threads. This is not an ESD fixture or a soldering stand.

## Parts, orientation and default envelope

| Printed part | Quantity | Orientation |
| --- | --- | --- |
| `rail-base` | 1 | Broad rail/crossbar bottoms on bed |
| `sliding-carriage` | 2 | Supplied crown-down; invert X180 for assembly |
| `board-edge-rest` | 4 | Flat lower foot on bed |

The default board envelope is 100 × 70 × 1.6 mm. The rail base is nominally
200 × 110 × 16 mm. Each carriage is 32 × 122.7 × 18 mm in its print envelope.
The board underside rests at Z = 30 mm; its default top is Z = 31.6 mm. The
edge-stop tops are Z = 33 mm. Export receipts provide actual bounding dimensions.

The plate underside bears directly on both rails at Z = 16 mm. Guide cheeks
extend to Z = 4 mm, clear of the desktop. Each guide channel has 0.35 mm side
clearance. The default carriage centres are X = ±50.4 mm; the board ends have
0.4 mm clearance from their backstops. Edge rests sit at Y = ±26 mm. A 5.5 mm
unpopulated perimeter permits the specified underside component envelope to
drop 5 mm while retaining a 3 mm gap over the moving crossbar. The inward ledges
are 3.5 mm deep; at the 0.4 mm end clearance they support a 3.1 mm strip of
the board and leave a nominal 2.4 mm lateral gap to that original component
envelope. Both distances and the remaining bearing area require exported checks.

## Measured hardware assumptions

Hardware must be measured and supplied separately. The defaults below describe
envelopes with nominal 4 mm shanks; they are not a claim that every nominal M4
fastener has these exact dimensions or that any thread combination is suitable.

| Location | Count | Default envelope |
| --- | --- | --- |
| Side clamp screws | 4 | 4.0 mm shank, 10 mm under-head length, head within 14 mm diameter × 6 mm height |
| Edge-rest screws | 4 | 4.0 mm shank, 18 mm under-head length, head within 8 mm diameter × 4 mm height |
| Matching metal nuts | 8 | 7.0 mm AF, 3.2 mm thickness; actual compatible thread required |

All printed shank passages are 4.4 mm. The default hex recess is 7.3 mm AF and
3.5 mm deep. Two nuts per carriage enter from its open rail channels before
assembly. Their 2.5 mm backing walls are deliberately measured. The four post
nuts seat on pocket floors in the top of the edge rests. The hardware coupon
tests alternative hole and nut fits; it cannot qualify thread strength.

## Measurement checklist and parameter controls

- Measure board length, width, thickness and complete edge shape. The supported
  perimeter must be straight and free of connectors, tabs or projecting leads.
- Measure the actual underside protrusion everywhere, not just the tallest
  centre component. `component_drop` and `component_edge_keepout` define a
  conservative rectangular exclusion envelope. Components close to a supported
  edge require a redesigned support location.
- Check edge-rest contact patches against copper, test pads and delicate parts.
  The rests are rigid; they do not compensate for a warped board.
- Measure screw shank, head, under-head length and tool access. Measure nut AF,
  thickness and thread compatibility. `thumb_bolt_length` must span the nut and
  reach the rail while leaving the head outside the cheek.
- Confirm desktop clearance around the clamp screw heads and hand access to
  every clamp. The below-carriage post screws must be fitted before rail assembly.

Board length sets initial carriage separation. Board width changes rail spacing
and edge-rest positions. Rail length, guide clearance, post rise, component
envelope, hardware sizes and end-stop margin are explicit parameters. The safe
trial changes to a 140 × 90 mm board, deeper underside envelope and longer post
fasteners. Guarded settings reject excessive travel, collision-prone supports,
thin structural sections and inadequate hardware recesses.

## Assembly sequence

1. Print the hardware and socket coupons, then select measured fit dimensions.
2. Print both carriages crown-down as supplied. Remove any first-layer lip at
   the guide openings only after comparing the coupon and actual rail fit.
3. Insert two side nuts from each carriage's rail channels. Insert the side
   screws from outside, leaving their tips at least 0.6 mm clear of the rail.
4. Bolt two edge rests to each carriage. Fit screws from below and nuts from
   the top recesses. The fastener heads bear on the plate underside. Tighten
   only enough to retain the rest; printed creep and tightening torque are
   unqualified.
5. Invert the printed carriages, set them onto both rails, and rotate the right
   carriage 180 degrees around Z so the ledges face inward. The assembled plate
   undersides must rest fully on the rail tops.
6. Adjust to the measured board, check all four underside contacts, then lightly
   tighten the side screws. Never use them to force a board between its stops.

## Qualification and limits

Independent STEP checks require full 768 mm² rail bearing per default carriage,
full foot contact for every edge rest, actual post-head/nut contact, positive
nut backing contact, and downward/lifted negative witnesses. A side screw must
reach the rail, an inward probe must meet a real stop, and the released screw
must clear it. The complete single-carriage group is sampled across its travel
with the opposite carriage removed. Two installed carriages must stay separated
by at least their own length. A finite set of sampled positions is not a global
swept-volume proof.

The verifier also checks a board/component surrogate, fastener bodies, driver
approach and actual STL guide widths, hex AF, bolt bores and pocket walls.
Physical sliding friction, nut retention, clamp grip, creep, electrical/ESD
behaviour, thermal performance and loaded stability remain untested. Remove
the board from this fixture before powered or hot work.

## Retained rejection and geometry correction

The first candidate used 5 mm inward ledges with the same 5.5 mm component-free
perimeter. Its actual clearance check rejected the resulting 0.9 mm lateral gap.
A larger 6.6 mm bare perimeter was considered as a different board envelope,
then replaced by shorter 3.5 mm ledges so the original 5.5 mm envelope remains
the fitting target. This is a geometry correction, not a claim that any real
board has the assumed perimeter. Inspect the actual board before using it.
