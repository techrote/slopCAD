# Industrial Fabrication Renaissance II - collection standard

Experimental / Draft / HOLD. Physical printing and fit remain untested.

This second collection adds twelve products in tool-access-systems,
measurement-assembly-fixtures and bench-service-systems. The entire first
collection and earlier historical projects retain their original identities.

## Shared dimensional and manufacturing authority

The original industrial-fabrication-standard.md and docs/printing.md remain
authoritative. Use millimetres, right-handed X/Y/Z, +Y rear and +Z print-up.
Separate printable parts rest on Z=0. Sources are family model.py plus each
variant params.json; STL and STEP are separate exports of each connected solid.

Use the generic 0.6 mm nozzle evaluation profile, 0.24 mm layers and 0.66 mm
nominal line width. A physical coupon and the owner's printer profile determine
actual fit. Document per-side versus diametral allowances. Ordinary walls,
floors, bearing patches and upright supports have explicit family targets.
Preserve the applicable minimum 1.3 mm actual top/bottom feature widths and
do not infer solid material from nominal pitch. The functional 7.0 mm AF
reference applies only to appropriate hex-bit pockets, not sockets, spool
axles or unrelated instruments.

Every manufacturer's tool, instrument, spool, board, cable and sheet envelope
is an editable assumption until measured. Hardware holes and nut pockets are
explicit dimensions rather than claims of certified standard fastener fit.
Printed fixtures provide storage or light manual assembly assistance, never
certified metrology, lifting, cutting-machine workholding or electrical insulation.

## Rigid assembly convention

Each component may declare metadata.assembly_poses: a list of objects containing
translate_mm and rotate_xyz_deg, each a three-number vector. Apply rotations
about the exported part origin in X, then Y, then Z order, followed by the
translation. The column-vector rotation is Rz @ Ry @ Rx. Include repeated
placements and quantities explicitly; an assembled view is not a printable STL.

The family validator checks these same declared rigid poses. Reimported STEP
checks establish actual contact area, zero seated interference, a downward
stop where applicable, and deliberately lifted negative witnesses. A bridge
or axle can have two declared bearing patches without bearing across its
unsupported middle. Collision freedom alone never establishes a gravity seat.
Finite withdrawal samples are labelled as such; continuous swept checks are
separately identified.

## Reproducible checks and scope

Use tools/fabrication2.py generate or validate with --family and --variant.
This dispatch binds family sources, the parameter file, unchanged fablib.py,
new fab2lib.py and fabrication2.py to each export manifest. The original
fabrication.py and its receipts are not rewritten.

Use tools/parameter_trials2.py for named safe configurations and intended
unsafe-setting rejections. The latter must raise the specifically expected
ValueError; dependency errors and crashes are failures.

Each part supplies meaningful metadata.critical_z_mm heights in its exported
print orientation. The actual G-code review extracts neighbouring deposited
layers, first layers, support regions and major bridge-role layers, retaining
source/profile/file hashes. A bridge-role move over sparse infill is not
automatically an unsupported free span. These plots support AI-assisted
visual review and do not prove printed fusion, fit or strength.

New source-bound SVG section sheets are generated from actual exported meshes.
All render views use delivered triangles and recorded component transforms.
The catalogue distinguishes twelve products from component entries, coupons,
required repeat quantities and any additional print orientations.

## Supported interfaces

An automatic support probe is a manufacturing diagnostic, not an all-zero
acceptance rule. A retained part that generates support must identify the
supported region, removal access and fitting sequence in its metadata and
README. A supported mating interface needs a representative print-orientation
coupon before committing to the full assembly. The delivery gate rejects
nonzero support paths without an explicit support policy.

The part inventory records both the ordinary support-disabled estimate and
the enabled automatic-support estimate, together with actual support path
length. The catalogue calls out the supported components. These remain generic
analysis slices; the owner must use the appropriate support placement in the
real printer profile and verify removal, seating and sliding on the coupon.

## History and delivery

tools/check_fabrication_history2.py protects all pre-existing blobs at
ab300eb4ad0ddec97d314287f8b132ac58728e42 except the two additive catalogue indexes.
The first collection's source, meshes, STEP files and receipts remain exact.

The separate Draft PR targets the first collection branch while that PR remains
unmerged. This preserves a reviewable twelve-product delta without merging or
marking either collection Ready. The second workflow publishes qualified new
model files and receipts only after the complete geometry, slicing and
parameter gates pass against the exact source commit.
