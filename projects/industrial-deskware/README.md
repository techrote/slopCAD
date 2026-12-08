# Industrial Deskware — fabrication collection

**Experimental / Draft / HOLD. No physical print, fit or load rating is claimed.**

Four different workshop products share broad faceted feet, substantial walls,
purposeful ribs and open access. A clean-surface cup is an alternative finish
architecture, not an extra product counted toward the collection. Three coupon
variants support fit and critical-section trials.

| Product | Function | Nominal envelope, mm | Printable components |
| --- | --- | --- | --- |
| [Reactor cup](reactor-cup/) | Tapered six-rib pen/tool well with widened foot and collar | 86 × 99.30 × 96 | 1 |
| [Outrigger tool dock](outrigger-tool-dock/) | Six splayed round tubes, buttresses and independent central well | 158 × 182.44 × 62 | 1 |
| [Service tray](service-tray/) | Three fastener scoop bays, finger scallops and long rear channel | 184 × 124 × 26 | 1 |
| [Cartridge station](cartridge-station/) | Keyed receiver, removable tri-bay and long-parts/accessory inserts | 184 × 112 × 35.8 assembled | 3 |
| [Clean reactor cup](reactor-cup-clean/) | Same usable well and foot with plain structural facets | 86 × 99.30 × 96 | 1 |
| [Keyed fit coupons](fit-coupons/) | Three XY clearances and reusable asymmetric plug | Plate 108 × 38 × 12 | 2 |
| [Inclined bore coupon](bore-coupon/) | Three round fits at 24° with actual floor construction | 42 × 66 × 34 | 1 |
| [Critical dock section](section-coupon/) | Literal crop through a final barrel, web, central wall and foot | 60 × 30 × 62 | 1 |

The envelopes above are dimensional design values. Read each generated
validation.json and family-validation.json for independently measured export
values and exact source/mesh identities. An absent or failing receipt is not a
geometry pass. Generated section SVGs are actual STL intersections, not concept
illustrations or photographs.

## Sources and regeneration

[model.py](model.py) plus each variant's params.json is the editable parametric
source. [validate.py](validate.py) measures the final exported STL separately.
The family uses CadQuery/OpenCascade solids and exports both STL and STEP;
STEP does not preserve the Python parameter logic.

From the repository root, with common fabrication requirements installed:

    python tools/fabrication.py generate --family industrial-deskware --output build/generated
    python tools/fabrication.py validate --family industrial-deskware --output build/generated

For one design, add --variant reactor-cup or another table slug. Without
--output, the common generator writes the new variant's canonical folder.
Changing a critical parameter requires regeneration and requalification.
Nothing in this family imports or overwrites a historical model.

Millimetres, right-handed coordinates: X width, +Y rear, +Z print-up. Every part
is exported resting on Z=0. The cartridge station's inserts are separate
bed-oriented parts; assembly translations are recorded in exports.json.

## Family-specific engineering choices

Ordinary shells target at least 2.4 mm after complete cuts, with larger design
walls around inclined bores and cartridge modules. These values are distinct
from the historical bit stand's 7.0 mm AF reference, which does not apply to round
tool handles or these containers.

- **Cup:** 3.6 mm main wall, 4.8 mm floor, widened 86 mm AF foot. The clean
  version retains 3.0 mm nominal wall at the 0.6 mm mouth lead-in. The decorated
  version adds ribs and a larger rim; it does not obtain stiffness from texture.
- **Tool dock:** 3.6 mm wall normal to each round bore's axis; 0.6 mm radial
  lead-in; 5.2 mm horizontal closed floor. Six faceted tubes replace a large
  solid block. Opposite bore sizes and angles are paired. The central well
  remains separate from every bore after all cuts.
- **Service tray:** 4.2 mm floor, 6 mm front dividers, 6 mm floor scoop ramps.
  Front scallops intentionally lower portions of the rim. Remaining retaining
  height and actual top material strips are measured.
- **Cartridges:** 3.2 mm walls, 3.6 mm floors/dividers, 0.6 mm label recesses
  leaving 2.6 mm nominal local wall. A 1.2 mm rise closes each label recess
  above its 24 × 7 mm flat area. This gradual closure addresses actual slicer
  support generated under the original abrupt roof. The separate 1.2 mm upper
  lift lip grows over 1.2 mm in Z. Receiver slots are full normal offsets of
  the asymmetric cartridge outline, including its diagonal key; default
  0.5 mm clearance is per side.

These are construction targets. Independent section receipts report what the
exported material actually retains. A 0.5 mm section sweep is explicitly sampled,
not an exact global proof of normal wall thickness.

## Printing and inspection

Use the [manufacturing standard](../../docs/industrial-fabrication-standard.md)
and [printing history](../../docs/printing.md). The starting nozzle is 0.6 mm;
0.24 mm layers and roughly 0.66 mm extrusion width are evaluation assumptions.
Use your calibrated material profile. Several perimeters and adequate solid
floor layers matter more here than assigning a load rating to infill percentage.

All supplied orientations are base-down. They expose interiors upward and keep
floors supported from below. Inverting a blind cup or dock creates large roofs
and is not an admitted effect-plate orientation. A textured/effect plate can
finish the broad foot; these products do not inherit the historical through-hole
bit stand's face-down settings.

Inspect actual slicer toolpaths at:

- the first layer and foot-to-body transition;
- cup collar/rib mergers and the clean cup's narrower mouth;
- the inclined dock's floor, lead-ins and central-well joins;
- service-tray front scallops, scoop ramps and dividers;
- cartridge first-layer compensation, keyed corners and receiver finger cuts;
- cassette lift lips and shallow label panels.

An STL pass is not a slicer pass. An archived slicer receipt must name the actual
slicer, profile, mesh hash and toolpath inspection. Supports inside a tool bore
or keyed receiver need review, not automatic acceptance. Print fit and critical
section coupons before committing to the dock or both complete cartridges.

## Fitting real tools

Measure the maximum envelope along the entire insertion path, not just one
shaft diameter. Include caps, clips, grip tapers, handles, sharp tips and liners.
Check seated and exposed gripping length. Measure mass, length and eccentric
placement when assessing stability.

The cup and dock are open storage accessories. Cap scribes or protect their
tips; these are not instrument clamps or precision supports. The station uses
a gravity seat and vertical lift without an unqualified snap fit. Test receiver
clearance in the intended material and profile. Do not sand a coupon then infer
the unchanged full model will fit.

Suggested **assessment scenarios, not safe load ratings**, are recorded with
the parts: 350 g distributed cup contents; 100 g per dock tube in opposite pairs;
700 g desktop contents in the service tray; 300 g per cartridge. Real stability
depends on actual printed mass, pads, tool centre of mass and handling forces.
Carry loaded trays underneath and keep tall/heavy tools low or separately
supported.

## What the independent checks establish

The common pipeline checks CAD validity/self-interference, positive watertight
manifold STL geometry, face quality, self-intersections, component count,
dimensions, volume agreement, base contact and an empty homogeneous-solid
stability screen. It also imports STEP back into the kernel.

This family additionally checks complete horizontal section boundaries,
transition-adjacent geometry, actual exposed top faces, closed-cavity rim widths,
solid pocket ligaments (air gaps are not misreported as material), floor rays,
round bores in planes normal to their axes, actual tilt and projected opening
count. Cartridge clearance is measured between final mesh outlines, including
keyed corners, then checked with exact intersections of STEP solids at seated
and several withdrawal positions. The seated cartridge must also have zero-gap
floor contact covering its complete base, established by exact opposing-face
intersections; the unloaded centre of mass must project inside that actual
contact footprint. Absence of interference alone is insufficient evidence of
gravity seating.

Physically printed fit, surface finish, resistance to a levered tool, loaded
creep and real infill-dependent stability remain unqualified.
