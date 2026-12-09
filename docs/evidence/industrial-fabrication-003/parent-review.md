# Industrial Fabrication Renaissance III — supervising engineering review

**Disposition: Experimental / Draft / HOLD. All twelve products are unprinted.**

This collection adds four tool-handling products, four manual layout fixtures and four finishing/bench products. Three actual specialists implemented the families; the supervising review established common coordinates, export conventions, directed contact checks, source/evidence identity gates, whole-collection slicing and the consolidated catalogue.

[Collection standard](../../industrial-fabrication-003-standard.md) · [Tool handling review](../../../projects/tool-handling-systems/qualification-review.json) · [Layout fixture review](../../../projects/layout-assist-fixtures/qualification-review.md) · [Finishing review](../../../projects/finishing-bench-systems/qualification-review.md)

## Scope and accounting

The twelve products occupy eighteen default product/coupon variant folders. There are 53 exported STL/STEP component entries, representing 50 distinct STL byte identities. The products require 34 printed pieces across their complete BOMs; the six coupon folders provide 23 coupon pieces. Repeated uprights, beam caps, V saddles and sanding wedges are explicit quantities. A coupon reusing a production component does not increase the unique-geometry or product count.

All dimensions are millimetres. Separate printable parts have their intended bed face at Z0; declared assembly poses are separate from those print orientations. Empty assembly dimensions exclude tools, workpieces and purchased hardware. The largest individual planar extent is the 224 mm suspension base; the nominal evaluation bed is 400 mm square, not an assertion that these designs fit every desktop printer.

## Geometry and manufacturing evidence

Common qualification uses exact CAD validity, solid count/positive volume, Boolean checks, STEP round trips and independent exported-STL inspection. Mesh checks include watertightness, winding, components, degenerates/duplicates/nonmanifold faces and MeshLab triangle-intersection detection. Family qualification measures actual solid boundaries, relevant projected openings, separate contact regions, positive stops, release poses, tool/hardware interference, withdrawal and geometric stability assumptions. Finite sections and rays do not establish a global minimum-normal-wall proof.

The repository minimum of 1.3 mm on applicable exposed solid face features is preserved; larger family load-path dimensions are explicitly checked. The historical 7.0 mm AF functional bit-pocket reference remains specific to those historical pockets. New tool, rule, beam, stock, fastener and panel dimensions are measured-envelope inputs, not manufacturer claims.

All eighteen defaults pass local common and family validation. Thirty-eight parameter trials cover seventeen safe changed configurations and twenty-one specifically expected rejections. Crashes and missing dependencies do not count as successful rejections. Seventeen shared validation regressions cover the earlier export/assembly checks and the new directed-contact helpers.

Every exported entry has an actual support-disabled slice and an enabled automatic-support probe: 106 slice jobs. Eleven entries generate support, all in the tool-handling or layout families and all with documented access and representative orientation-matched coupons. The other 42 probes, including all 19 finishing entries, generate zero support under the evaluation profile. All 53 baseline first-layer estimated deposited-bead footprints are one connected component; physical adhesion and fusion remain untested.

The fixed evaluation uses PrusaSlicer 2.7.2, a 0.6 mm nozzle, 0.24 mm layers, 0.66 mm nominal width, four perimeters, five top/bottom layers and 20% gyroid, with a generic PLA density of 1.24 g/cm³. Estimates are profile-specific. The supplied G-code is analysis-only and must be resliced with a real verified printer profile.

## Changes retained after review

The spanner gallery uses ten actual waist-bearing patches while keeping heads and fingers clear. The T-handle gantry was widened to 224 mm after the compact configuration interfered with complete measured cross-handle envelopes. The carousel has a separate annular thrust seat and checked rotation/clearance; it requires a safe measured noncritical shoulder and is not a universal collet standard. The file guard has discrete 170/190/210 mm mouth positions with maximum blade lengths 154/174/194 mm respectively. Its default 180 mm blade therefore uses the 210 mm setting. Its key is for stationary retention, not carrying the tool.

The centre finder initially had tapered rule-channel exit lands. A correction exposed an inaccessible support region in a 0.8 mm shallow passage. The final head places the measured rule on its underside datum and uses a separate cap: both parts generate zero support, the working face and stock end share Z0, and the cap has a separately verified 600 mm² pressure-aligned contact area. The beam heads have actual cap-to-beam bearing and side screw access. Each face of each V saddle has its own cylindrical tangency/positive-stop/release witness rather than a fictitious planar bearing area.

The depth station preserves its original tool envelope while moving its clamp hardware off axis. Positive solid overlap replaced an edge-only joint, and a flat fork root replaced a rejected 0.1988 mm near-horizontal facet. The final collar setting is measured between actual datum faces; driver access remains clear of the tool.

The sanding wedges retain their taper and gain an accessible extraction head with 10 mm exposed above the fences. Their retention depends on friction and abrasive compression. The scoop no longer has an internal grip-root boss that could catch loose parts; its final rib-cap lands measure 1.4 mm. The easel footprint was enlarged to contain the complete projected receiver rails; the same four pieces are checked at 20°, 45° and 70°.

The hopper comparison is based on actual slicing. Three narrow vaults reduced CAD volume but barely reduced filament because they added internal perimeters. The retained tapered broad vault and supported front transition reduce body estimate from 662.21 g to 496.29 g in the same support-enabled profile, 25.0555% lower, with zero support deposition. The final normal floor measurement is 5.678188 mm and the complete upper-body-to-foot border is 1.599998 mm. Archived source, parameters, meshes/STEP and comparison receipts preserve the rejected candidates.

## Visual review

All product previews derive from delivered STL triangles; assembly views use declared component poses. No fabricated photograph is used. Specialists record exact local visual-inspection scopes and hashes. Automated regeneration is explicitly distinguished from a new visual inspection.

The supervising review examined the product forms and the critical interface/section evidence and drove the corrections above. The 47-page catalogue received full-page/contact-sheet review and focused inspection of all manufacturing/evidence pages. Three editorial defects were corrected: structured support policy formatting, explicit file-guard setting limits, and separate captions for exported-model mesh sections versus slicer-centred deposited paths. The nine changed pages were rerendered with Poppler and visually rechecked; no clipping or out-of-page words remained.

## Slicer ordering and fixed review identities

The first complete hosted geometry run reproduced every exported STL, but six of 106 deposited-path identities differed from the local inspection. Directed segment comparisons found the same extrusion geometry, positive extrusion deltas, widths and roles; the differing layers exchanged complete isolated islands. Non-extruding travel and the time estimates also changed, so this was not treated as full process equivalence. The strict tool-handling gate correctly blocked publication.

Three repeated one-thread guard slices, both V-saddle modes and nine one-thread coupon probes reproduced the original ordered identities. A complete isolated one-thread rerun then matched all 106 original ordered identities. The production command now fixes one thread; the accepted identities and strict comparison gate are unchanged. The exact rejected guard G-code pair, layer comparison and reproduction command are retained as analysis-only development fixtures. This is finite reproducibility evidence, not a promise of identical future output on every platform.

## Physical acceptance priorities

Measure actual tools and hardware first, including spanner head/waist envelopes, complete T handles, safe carousel shoulders, blade and handle lengths, rule thickness/edge, beam section, shafts, collar geometry, abrasive thickness and panels. Print the matching coupons in the stated orientation before full assemblies. Inspect actual surface widths, support removal, contact, fit, manual insertion/removal and loaded stability. Adjust source allowances deliberately and rerun the relevant checks.

The collar station sets a tip-to-collar distance; it does not establish drilled-hole depth. The centre finder uses an underside rule datum and the compass requires actual point-to-point radius adjustment. The file guard, gantry, saddles and easel are passive stationary supports, and the hopper gate has no open-position detent. The evaluation G-code is centred at X200/Y200 on its diagnostic bed and must never be used as a real printer setup.

No printed fit, friction, creep, fatigue, strength, impact resistance, calibrated accuracy or jam-free bulk flow has been established. Cold manual layout/storage/finishing is the intended scope. Stability calculations state their homogeneous-solid and assumed-load models and are not load ratings. The hopper's 200 g contents assumption and other stated loads are physical-test scenarios.

## Publication and recoverability

Publication is through Draft PR #7, stacked on Collection II while that earlier Draft remains unmerged. The historical guard checks 594 exact earlier blobs and modes and permits only additive edits to the two indexes. All earlier hex-bit, handle and SweepHex source and model identities are preserved.

[Hosted run 4](https://github.com/techrote/slopCAD/actions/runs/48268329052) completed successfully from source `8853a82cdc39f6a659715ff9d3c6a0724ed6bcea`. The model-publication commit is `bf3ebcf65a74fbe26137fb9100f05639f81b582d`. All three family jobs and delivery passed. The run includes 17 regression tests, all default exports, 38 parameter trials, 106 actual slices and strict current-source/evidence gates.

The downloaded family archives reproduce all 106 original ordered deposited-path identities. A clean checkout of the published model commit was populated from the complete archive and passed the historical guard, delivery identity check and complete catalogue authentication. Every one of the 386 packaged files also present in Git matches its published Git blob. The 594 protected earlier blobs and modes are unchanged; both indexes retain their previous content additively. See [delivery-review.json](delivery-review.json), [deposition-reproduction.json](deposition-reproduction.json) and [catalogue-content-audit.json](catalogue-content-audit.json).

The complete `SLOPCAD-industrial-fabrication-003.zip` contains 1,210 files and is 179,871,768 bytes. Its SHA-256 is:

```text
af80a271225fc76bfe30f574ad277486eefd71ab780b654105217c554a0457e4
```

The 47-page catalogue inside that archive has SHA-256:

```text
19826c8c934842215259008f46ef83111a3655159401fc6a4e559387d00391fc
```

Every delivered catalogue page has the same extracted text and the same rendered pixels at 120 dpi as the locally reviewed edition. No out-of-page word boxes were found. The standalone PDF, self-contained HTML, CSV inventory and actual-geometry cover accompany the complete source/model/evidence bundle.

The successful run provides artifacts named **SLOPCAD-catalogue-003** and **SLOPCAD-industrial-fabrication-003**. These Actions artifacts currently expire on 9 March 2027; editable sources, STL/STEP models, qualification receipts and reproduction commands are retained on the Draft PR branch. Download the complete archive to retain the generated G-code and visual evidence independently of that artifact retention period.
