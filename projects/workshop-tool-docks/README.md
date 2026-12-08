# Workshop tool docks

Four complementary storage products developed for the Industrial Fabrication Renaissance. They are **experimental and unprinted**. The exported files, their measured receipts, and the source parameters remain separate from physical fit and manufacturing acceptance.

| Product | Functional difference | Default capacity |
| --- | --- | ---: |
| [Keyed bit cassette](keyed-bit-cassette/) | A dense removable cartridge, asymmetric orientation key, finger-access nest and planar interlocking bases | 24 bits |
| [Splayed access rail](splayed-access-rail/) | Three ascending tiers and −20° / 0° / +20° axes separate short and long tools for access | 15 bits |
| [Corner service dock](corner-service-dock/) | Two perpendicular storage arms use a right-angle corner; the intervening volume becomes a fastener well | 20 bits plus well |
| [Drill index](drill-index/) | Graduated round-shank bores on three heights, with a horizontal chuck-key/collar trough | 13 shanks |
| [Fit and ligament coupons](fit-coupons/) | Hex fit, axis tilt, dense lattice, effect-plate orientation, keyed mating and round-shank allowances | Six separately printable coupon parts; not an additional product |

## Editable source and regeneration

[model.py](model.py) and each variant's params.json jointly define the editable CAD. The Python source uses CadQuery/OpenCascade; STEP is an interoperable solid export. STL is a printable triangle export and must be imported as millimetres. No historical project is imported or overwritten.

From the repository root, using the common dependency environment:

    python tools/fabrication.py generate --family workshop-tool-docks
    python tools/fabrication.py validate --family workshop-tool-docks

Use --variant keyed-bit-cassette (or another folder name) to limit the operation. Use --output build/generated for a separate generation directory. To inspect only this family's independent section checks after common export:

    python projects/workshop-tool-docks/validate.py keyed-bit-cassette

The common CLI writes STL, STEP, exports.json and validation.json. The family hook writes family-validation.json. Those receipts identify exact source/export hashes, dimensions, mesh/CAD agreement and the scope of each check. A missing or failed receipt is not a pass.

## Dimensional and structural decisions

Units are millimetres; +Z is print-up and every part is exported on Z=0. +Y is rear. Assemblies are separate printable solids; the dock seats the cassette 3.6 mm above its own bed plane. Each new product has an independent parameter set, including pocket size, lattice spacing, depth, angle, base, lead-in and relevant outer geometry.

Applicable hex pockets retain **7.0 mm AF normal to the bit axis**, with an 8.2 mm AF equivalent lead-in and a 4.2 mm AF lower exit. The default pocket floor zone is 3.2 mm; its last 1.6 mm tapers to the shaft. This is a support shoulder and cleanout opening, not a closed flat floor. It does not borrow the handle family's tighter 6.4 mm adhesive socket.

The required **1.3 mm exposed-face ligament** is measured between complete exported opening boundaries and the outer perimeter. The validator includes projected tilted mouths, the rear key notch, corner fastener well, entrance lofts, exit tapers and nearby layers. Default ordinary dock walls are 3 mm; the female connector's local remaining rim is separately measured against a 2.4 mm floor. These are different requirements.

All assembly clearances are explicit. The cassette/key gap is 0.35 mm per side, while the drill index's default 0.6 mm is **diametral**. Do not confuse those conventions. The dock dovetail socket offsets its sloping walls normally; simply enlarging the endpoints would pinch the tip. Actual assembled mesh sections check collision and the remaining clearance.

## What is measured

[validate.py](validate.py) independently reloads the STLs and automatically discovers and measures every horizontal upward face plus the bed-contact face, 0.24 mm-spaced sections and additional sections 0.001/0.05 mm around floor, taper, chamfer and tier transitions. It checks opening separation, rim width, expected pocket survival and connected material after half-limit erosion. The [rail-foot correction record](foot-correction-evidence.json) documents a real 0.670589 mm ledge that the first manually listed face set missed; the widened/recentered footprint and automatic face discovery close that gap. Every hex pocket is independently checked for axis tilt, normal AF, entrance projection and exit AF. Round bores also receive a mesh-ray check of the blind floor.

The shared checker handles valid single CAD solids, self-interference, independent watertight/manifold positive-volume meshes, invalid triangles, mesh self-intersections, build-plane placement, dimensions and STEP round-trip agreement. The family checks do not claim an exact global all-surface wall minimum.

A 60 mm exposed straight-tool envelope screens mutual insertion/removal interference. The hex assumption is a nominal 6.35 mm AF shaft contained in a 7.332 mm cylinder. Bulky bit holders, drill heads and fingers need their own measurements. An illustrative loaded-stability calculation records explicit assumed mass and effective density; it is not a rated load or a substitute for weighing the print.

The generated catalogue uses these actual meshes. CAD views are supplementary and are not photographs; generated bit previews are kept out of Git.

## Printing and physical acceptance

Use [the project printing rules](../../docs/printing.md) and [the programme standard](../../docs/industrial-fabrication-standard.md). The starting nozzle is 0.6 mm. A 0.24 mm layer height and approximately 0.66 mm line width are evaluation settings, not a verified owner profile. Start with enough perimeters to express the narrow webs and inspect actual toolpaths.

Print the supplied coupons in the actual filament, orientation and plate combination. The dense face-down coupon is already oriented with its pocket-opening face on the plate. The cassette can also be inverted after the coupon qualifies; the stepped rail, corner well and blind drill index should stay base-down. A mesh pass does not establish effect-plate quality or first-layer continuity.

Measure actual shank AF/diameter, shaft straightness, usable insertion length, bulky head envelope, longest exposed tool and desired withdrawal/finger space. Check plate-side elephant foot, withdrawal force, shoulder support, loose sliding fits, seam placement and residual support material. Do not force an instrument into a failed coupon.

These are stationary storage accessories. The loose drop-in cassette is not latched for carrying. Exposed drills and bits can be sharp. Printed strength, wear, creep, loaded tipping, friction and fit remain provisional until physically tested. Keep Draft / HOLD.
