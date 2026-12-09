# Industrial Fabrication Renaissance III — collection standard

Experimental / Draft / HOLD. All new products are unprinted. Digital geometry
and slicer evidence do not establish physical fit, strength or calibration.

This collection adds twelve products in `tool-handling-systems`,
`layout-assist-fixtures` and `finishing-bench-systems`. It preserves both earlier
collections and all earlier project histories. Coupons and repeated components
are additional manufacturing aids, not additional products.

## Dimensional and source conventions

The repository's `AGENTS.md`, `docs/printing.md` and
`docs/industrial-fabrication-standard.md` remain authoritative. Dimensions are
millimetres in a right-handed coordinate system: +X right, +Y rear and +Z up.
Each separate printable STL and STEP solid has its intended bed face at Z=0.
Family `model.py` files contain editable CadQuery construction and validation;
each independently useful product has a named directory with `params.json` and
instructions. STEP preserves solid geometry; Python and JSON preserve parameters
and construction intent.

The generic manufacturing evaluation uses a 0.6 mm nozzle, 0.24 mm layers and
0.66 mm nominal line width. The owner must reslice for the actual printer.
Document whether each allowance is diametral, per side or total. Explicit family
wall, floor, bearing and load-path targets may be larger than the repository's
default 1.3 mm minimum actual solid top/bottom feature width. Measure final
exported boundaries, including unions, chamfers and projections. A nominal
pitch calculation is not a ligament measurement. The 7.0 mm AF reference belongs
to applicable hex-bit pockets; it is not a universal tool or hardware dimension.

Measured tool envelopes, spanner heads, T-handles, collets, file blades, rulers,
beams, round stock, collars, panels, abrasive strips and fasteners are explicit
configuration inputs. Defaults are assumed examples, not manufacturer claims.
Each product's measurement checklist and coupon precede a full print.

## Printed components and assembly poses

Use `metadata.quantity` and `metadata.assembly_poses` to record all required
copies. Every pose has `translate_mm` and `rotate_xyz_deg`. Apply rotations about
the exported origin in X, then Y, then Z order, followed by translation; column
vectors therefore use `Rz @ Ry @ Rx`. Validators and renders use the same poses.
The empty printed-component envelope excludes tools, workpieces and purchased
hardware. An assembled illustration is not a printable mesh.

Separate collision freedom, contact, positive stopping and retention. An exact
zero distance alone cannot establish adequate support. For planar bearings,
measure the overlap of finite opposed faces, including inclined planes. For
cylinders against V faces, identify both finite tangent contacts; these are
ideal line contacts, not positive bearing areas. A small directed displacement
into a seat must create solid interference, and a deliberate release must show
separation. `fab3lib.py` adds these directional witnesses without changing the
earlier libraries or their results.

Rotation, insertion and withdrawal checks specify their sampled poses or their
continuous swept envelopes. A finite set of samples does not prove every
intermediate pose. Printed sliding clearance, wedge friction, fastener clamping,
gravity retention, wear and loaded stability still require physical tests.
Fixtures assist cold manual layout, storage or finishing; no calibrated
metrology, powered-machine workholding or lifting capacity is claimed.

## Reproducible qualification

Use Python 3.12 and install `requirements-fabrication3.txt`. This includes the
unchanged earlier requirements and pins their compatible utility ranges to the
versions used for this collection. For example, from the repository root:

```sh
.venv/bin/python -m pip install -r requirements-fabrication3.txt
.venv/bin/python tools/fabrication3.py generate --family tool-handling-systems --variant graduated-spanner-gallery --output build/regenerated-003
.venv/bin/python tools/fabrication3.py validate --family tool-handling-systems --variant graduated-spanner-gallery --output build/regenerated-003
.venv/bin/python tools/parameter_trials3.py --family tool-handling-systems
.venv/bin/python tools/check_fabrication_history3.py
.venv/bin/python -m unittest discover -s tests -v
```

Omit `--output` only to regenerate this collection's retained default exports.
The dispatcher binds the family sources, parameters, unchanged `fablib.py` and
`fab2lib.py`, new `fab3lib.py`, `fabrication3.py` and requirements to each manifest. Common checks
inspect exact solids, round-tripped STEP and independent exported STL geometry.
Family checks measure the relevant walls, openings, loaded envelopes, contacts,
clearances and stops. Rejection trials must raise the specified `ValueError`;
dependency failures and crashes do not count as intentional rejection.

Every exported component declares meaningful `critical_z_mm` heights in its
actual print orientation. Source-bound SVG sections, actual triangle renders
and real PrusaSlicer path plots support inspection. Each part receives an
ordinary support-disabled slice and an enabled automatic-support probe using
the unchanged evaluation profile. Actual first layers, critical features,
support paths and major bridge-role layers are retained in the delivery.
Bridge-role paths over sparse infill do not by themselves establish a free span.

For the locally inspected deposited-path identities, use the same official
PrusaSlicer 2.7.2 Linux archive as the workflow. The installer authenticates the
archive against its locally observed SHA-256 and reuses an existing installation
only after matching its archived files. This hash is not an upstream signature.
The slicing command fixes `--threads 1`. A hosted two-thread run changed island
ordering in six of the 106 slices, despite identical deposited segment sets.
Single-thread probes reproduced the original inspected ordered paths. The fixed
local identities remain unchanged; the hosted workflow must still pass its
strict ordered-path gate. Matching deposition does not establish equivalent
travel, cooling, machine commands or physical results.
On Linux, with the slicer's shared-library dependencies installed:

```sh
.venv/bin/python tools/install_prusaslicer_272.py
.venv/bin/python tools/slice_fabrication3.py --family tool-handling-systems --support-probe --slicer build/toolchain/prusaslicer-2.7.2/PrusaSlicer-2.7.2+linux-x64-GTK3-202402291307/prusa-slicer
.venv/bin/python tools/review_fabrication3.py --family tool-handling-systems
.venv/bin/python projects/tool-handling-systems/scripts/reproduce_review_evidence.py --require-local-identities
```

The other families retain `scripts/review_details.py` and `scripts/review.py`
for their actual mesh sections, mechanism overlays, deposited-path enlargements
and alternate assembly views. Run them after their family's default generation,
parameter trials, slicing and standard feature review. The delivery gate binds
these supplemental receipts to current sources, exports, poses, G-code and
images. Automated regeneration does not claim a new visual inspection. The
tool-handling gate additionally compares every ordered deposited path against
the fixed local inspection identities; a changed path needs deliberate review.

## Support and physical acceptance

Automatic support is a diagnostic. Any nonzero support result requires a named
region, removal route and fitting sequence in the part's `support_policy` and
README. Mating surfaces affected by support require a representative coupon in
the same print orientation. The delivery gate rejects unrecorded support needs.
The catalogue and inventory distinguish support-disabled and enabled estimates.
Evaluation G-code has no verified machine startup routine and is analysis only.

Inspect coupon surface width, layer fusion, bed adhesion, sliding clearance,
hardware access and safe tool removal. Check real loaded stability and all
retaining mechanisms before use. Directional contact witnesses establish
geometric stopping only; they do not determine contact stress or useful load.
Wedge retention, hopper flow and printed bearing wear are provisional. No
guarantee of jam-free bulk flow, calibrated accuracy or printed friction is made.

## Preserved history and publication

`tools/check_fabrication_history3.py` protects 594 earlier blobs and their modes
from baseline `c4284be30adca4a2c870a5bfbe03784f5866d847`. Only the root and project
indexes permit additive changes while retaining every earlier line in order.
The earlier source, models, qualification receipts and design identities remain
exact. The new workflow authenticates the complete source, exports, parameter
trials and actual slicing before retaining its output.

While Collection II remains unmerged, this collection's new Draft PR targets
`renaissance/industrial-fabrication-002`. It does not merge or mark any collection
Ready. The complete downloadable archive contains the three new families, source
tools and manufacturing evidence; the full Git repository retains the preceding
history. The visual catalogue shows actual model geometry and identifies all
unprinted parts explicitly.
