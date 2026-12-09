# Development record — Tool handling systems / Collection III

## Scope and selection

The four selected mechanisms add different uses to the earlier 24 products: flat spanner storage on measured waist patches; a removable cross-handle gantry; a manually turned shoulder-seat carousel with separate radial, axial and retention interfaces; and an indexed telescoping file guard. The eight interface coupon pieces do not increase the product count. Earlier families and historical meshes were left unchanged.

## Compact gantry proposal rejected

An early dimensional proposal put the uprights at X±74 mm on a 200 mm base with a 186 mm bridge. The stem throats and frame sockets fit, but the full example crossbar ends reached the upper upright tongues. The retained frame puts uprights at X±86 mm, enlarges the base to 224 mm and bridge to 210 mm, and independently tests the complete loaded envelope and two tangent support strips. `reject-crossbar-upright-collision` recreates the smaller proposal in real exports as an expected-rejection parameter experiment. Its failure is a loaded-tool interference, not a mesh defect or merely a nominal pitch rule.

## Nested coplanar projection false positive repaired

The first carousel generation passed common exact and independent mesh checks but the new family verifier reported `carousel-base face 6.0/1: opening-to-opening below minimum`. Investigation showed that it paired holes from separate coplanar islands. At the base floor, the outer area beyond the thrust annulus and the inner area around the spindle are different exposed-face polygons; their projected hole regions can be nested. Their polygon distance is zero even though that zero lies outside either connected solid face.

The correction measures hole-to-hole ligaments within each connected material polygon, preserving complete hole-to-exterior checks and offset-core checks on every polygon. It does not discard a close opening in a connected material region or reduce the 1.3 mm threshold. The unchanged carousel geometry then passed. Larger thrust, spindle, pod and floor witnesses remain independent measurements. This was a verifier topology defect, not a manufacturing success inferred from an ignored failure.

## Retention separated from alignment

Carousel rotation alone does not establish retention. The design therefore uses a complete thrust annulus, a radial clearance around a hollow spindle, a cap seated on the spindle, and measured metal screw/nut envelopes. The verifier checks seated areas, lift float, the cap stop after that float, screw/nut axial overlap and actual loaded rotation positions. The nut-backing roof has its own support-removal policy and actual coupon.

The file guard similarly distinguishes the key resting on two outside body lands from the extension resting on the key's top face. Three actual window settings are retained. The 180 mm example blade is admitted only at the 210 mm default mouth height; the shorter settings have their own maximum blade lengths. Key withdrawal is checked outside the protected blade envelope, with the tool removed and extension supported. No latch or transport protection is claimed.

## Rejected settings retained as evidence

`parameter-trials.json` names two meaningful safe experiments and four intentional rejection cases. The safe carousel trial changes thrust contact, running clearance and axial float. The safe file trial changes shell fit and uses a shorter blade at the middle setting. The rejected cases target crowded spanner heads, a pinched rotor, the compact gantry's full-handle interference and an overlong blade at the short setting. Receipts identify an expected guard or actual exported-geometry failure; dependency errors and unexpected exceptions are not accepted rejections.

## Qualification boundary

All default parts are exported individually in their print orientations, with complete assembly poses. Geometry and loaded-tool witnesses precede actual PrusaSlicer base and automatic-support probe runs. Critical-layer evidence and visual review are recorded separately. Any further manufacturing repair and its re-export/re-slice must be appended here or in the qualification review. No physical part, durability result, load rating or fitted hardware result has been claimed.

## Retained digital review

All four defaults and the eight-entry coupon kit passed common geometry and independent family witnesses after the verifier correction. The final receipts cover 18 export entries, 73 actual horizontal face unions and 748 horizontal section positions. The cap and key are deliberately reused unchanged in the coupon set, so there are 16 distinct STL hashes, not 18 novel geometries. The four actual products require 11 printed pieces, including two suspension uprights.

All 36 actual PrusaSlicer 2.7.2 base/probe runs completed. Automatic support appeared only on the carousel base and matching base coupon, and the file body/extension and matching shell coupons. Every support-positive part has an accessible interface policy and actual coupon. The supplied support policies were retained; the slicer review did not require a further geometry change. All 18 base-run first-layer bead-footprint estimates had one connected component, and the full first-layer images were visually inspected. This numerical connectivity is not a physical bead-fusion certificate.

The final AI review inspected the actual product/coupon renders, the root/socket and spanner-cheek transitions, the annular rotor-seat layers, and enlarged real toolpaths at the nut backing and all three file-extension window closures. The last three closure views deliberately include the deposited layer beyond the CAD roof height: deposited-layer coordinates should not be mistaken for exact CAD surface coordinates. Actual support removal, measured fit and use testing remain outstanding. `qualification-review.json` binds the retained sources, model exports, six parameter cases, actual slicer outputs and inspected evidence hashes.

## Portable evidence generation

The original supplementary pictures were generated only in the ignored build tree. A retained script under `scripts/` now recreates the actual STL views, complete first-layer sheets and magnified deposited paths from authenticated exports and G-code. It writes its evidence and receipts into the delivery tree, so a hosted build does not depend on copying an untracked local helper or picture.

The fixed local record binds the inspected STL, assembly pose and profile identities, plus the ordered deposited paths at a declared numerical precision. It distinguishes the paths and layers visually inspected from slices used only as numerical evidence. Current runs compare those identities and retain raw G-code hashes separately; timestamps and filenames may change without silently claiming that different geometry or deposition was reviewed. The generator explicitly records that it performs no new visual review. A changed identity fails the required gate and needs a deliberate inspection before the local narrative can be reused.

The standard review owns the critical plots, findings and README it creates; the supplementary generator owns only its `specialist-details/` output. Their receipts therefore remain independently reproducible when either stage is rerun. This evidence portability repair changes no CAD source, geometry, fit allowance, print orientation or manufacturing conclusion.

## Hosted island-order mismatch investigated

Hosted run 3 passed the geometry and slicing checks but correctly failed the strict ordered-path gate for the support-disabled guard extension. Only four of its 508 deposited layers changed: Z 63.60, 66.24, 85.92 and 86.40 mm. Each change moves the same 15-segment rim-island block from the end to the start of that layer. All 92,568 deposited moves, their per-layer segment multisets, extrusion deltas, widths and roles remain equal at the declared precision. The first layer and bridge-role sequence are unchanged; non-extruding travel and the time estimate differ.

The exact raw inputs, scoped comparison, inspected actual-path figure and reproduction script are retained under `development/slicer-order-run3/` and `scripts/inspect_slicer_order.py`. Three fresh one-thread local slices and three fresh two-thread local slices all reproduce the original reviewed order. That local result does not prove the underlying cross-host cause or establish future hosted determinism. The parent pipeline's global one-thread comparison and fresh hosted qualification are separate checks. The rejected hosted order is preserved as development evidence; no accepted identity, geometry or gate semantics were changed by this investigation.
