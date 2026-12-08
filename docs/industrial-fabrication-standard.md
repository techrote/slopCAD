# Industrial Fabrication Renaissance - engineering standard

Experimental / Draft / HOLD. All new objects are unprinted. The historical CAD
and evidence remain unchanged.

## Dimensional convention and source structure

Use millimetres and right-handed X/Y/Z coordinates: X width, +Y rear, +Z up.
Every STL/STEP part rests on Z=0 in its documented print orientation. Each file
contains one connected positive solid. Separate assembly pieces have separate
exports; required quantities are recorded in part metadata and READMEs.

Each family has an editable model.py and independently editable variant
params.json. Those files together are the parametric source. STEP is an
interoperable solid export, not a replacement for the source's design intent.
No manufacturer's body dimensions are claimed: defaults are explicit envelopes
to replace with actual instrument measurements.

## Manufacturing assumptions

The evaluation nozzle is 0.6 mm, with 0.24 mm layers and nominal 0.66 mm line
width. These are generic analysis settings, not the owner's calibrated profile.
Actual material, cooling, calibration, shrinkage and first-layer expansion still
govern fit. Test a coupon first.

Applicable hex-bit pockets keep the 7.0 mm axis-normal AF reference. The 1.3 mm
actual solid top/bottom ligament rule includes all unions, projections,
chamfers, pocket orientations and exterior edges. Pitch minus AF is not a
measurement. Exact faces and neighbouring exported-mesh sections are checked.

Unrelated families use their own structural targets: ordinary shells generally
at least 2.4 mm, broader floors and load regions normally 3 mm or more. Specific
socket floors and support transitions are documented separately. The bit-pocket
AF and handle torque assumptions do not generalize to precision trays or cups.

Precision instruments rest horizontally on their appropriate bodies/beams.
Delicate jaws, tips, scales and sliders must remain clear. Measure the real
instrument, set the parameters, print the fit coupon, and check support contact
before storage. Optional pads change the actual seating height.

## Qualification and scope

Every retained part passes OpenCascade solid validity, Boolean/self-interference
analysis, positive volume and one-solid checks. The exported STL is inspected
independently for finite coordinates, nondegenerate and nonduplicate triangles,
watertight manifold topology, consistent winding, positive volume, one connected
component, and MeshLab-detected triangle self-intersections. STEP is imported
again and its solid/volume verified.

STL deflection is absolute 0.01 mm and angular tolerance is 0.08 radians.
Relative deflection is disabled. Receipts record source and export hashes,
parameters and tool versions. A changed source or mesh invalidates its receipt.

Mesh-derived bed contact and empty homogeneous-solid centre of mass screen
stability. They do not establish stability with arbitrary infill or stored
tools. Family receipts record actual fit, wall, ligament, opening and clearance
measurements and explicitly identify sampling. Neither ray sampling nor finite
sections prove an unrestricted global minimum wall. Load/creep/impact capability
remains provisional until physical tests.

Overhang normals are only a screen. Real PrusaSlicer runs produce toolpaths and
layer images using the archived evaluation profile. Examine first layers,
narrow perimeters, bridges and support output. Successful slicing alone does
not prove a printable fit or reliable unsupported overhang.

Removable assemblies also need a real gravity stop. Their declared poses are
checked for positive horizontal bearing contact, zero gap and no seated solid
interference. Floating-pose negative witnesses distinguish supported seating
from a merely collision-free position. Side fit clearance remains separate.

## Effect plates, evidence and delivery

Effect-plate inversion is evaluated per part. A blind pocket or accessory well
may create a broad roof when inverted. Use the documented orientation and
representative coupons; do not invert all families indiscriminately.

Previews are generated from the delivered STL triangles and labelled as CAD
views. They are not photographs. Generated bit-stand previews, the visual PDF
catalogue and redundant ZIPs are CI artifacts outside Git; their generation
code and source/mesh identities are tracked.

Generate with python tools/fabrication.py generate --family FAMILY. Add
--variant VARIANT and --output build/regenerated to isolate a build.
Validate committed exports with python tools/fabrication.py validate.
Check historical identity with python tools/check_fabrication_history.py.
Render the actual meshes with python tools/render_fabrication.py.
This also produces assembly views from the recorded STL component transforms,
including repeated saddle quantities, without synthesizing instrument models.

After actual base-profile and automatic-support-probe slices, run
python tools/review_fabrication.py --family FAMILY. It authenticates every
STL/G-code/profile binding and extracts the family-specific critical layers.
The plotting receipt records evidence extraction; human/model visual review and
physical testing are separate. A slicer's bridge-role move length can cross
supporting sparse infill and must not be called an unsupported free span.

Each family also defines two materially changed valid parameter witnesses and
two intended unsafe-setting rejections in parameter-trials.json. Run them with
python tools/parameter_trials.py --family FAMILY. Valid alternatives receive
the same exact-solid, exported-mesh and family checks as production defaults.
A rejected case only passes when its ValueError matches the named geometric
guard; an import error, crash or missing dependency is never a valid rejection.
These witnesses demonstrate specific parameter combinations, not arbitrary
parameter-space certification, and are not counted as additional products.

Physical fit, seam quality, effect-plate finish, loaded stability and strength
remain unqualified until the owner tests actual prints. This programme does
not merge, mark Ready, or change Draft / HOLD automatically.
