# Finishing Bench Systems — dated local qualification review

**9 December 2026 · Digital checks pass; physical tests pending · Experimental / Draft / HOLD**

This is a fixed inspection record for four new products and four supporting coupon sets. It binds the sources, final exports, validation receipts, real slicer outputs and selected images in [qualification-review.json](qualification-review.json). Rebuilding the same inputs is reproducible engineering evidence; it is not a new visual inspection or a physical manufacturing qualification. Nothing in this collection has been printed by this project.

## Retained collection and counted deliverables

| Product | Substantial function | Default envelope | Complete-product slicer estimate |
|---|---|---|---:|
| Ribbed bench scoop | Blunt controlled mouth, open bowl and integral finger grip | 118 × 190 × 32 mm | 105.68 g |
| Wedge-lock sanding shoe | Replaceable wrapped abrasive with two accessible tapered clamps | 70 × 120 × 34 mm assembled | 130.20 g |
| Gated parts hopper | Sloping reservoir, real manual gate, positive closed stop and removable catch tray | 120 × 180 × 158 mm with closed gate | 542.36 g |
| Indexed panel easel | Same four pieces provide 20°, 45° and 70° positions with actual seated bearing and panel toe | 172 × 196 mm foot; height depends on setting | 395.72 g |

The products require 10 part-export entries and 11 printed pieces: the sanding wedge has quantity two. The four coupon sets add nine pieces, giving **19 export entries and 18 distinct STL hashes**. The sanding coupon intentionally reuses the identical production wedge geometry. Coupons do not increase the product count. Every retained entry has editable parameters, shared editable CadQuery source, STL, STEP, an export manifest, independent geometry receipts and a mesh-derived section SVG. Each variant has a geometry-derived preview. Print orientation is recorded per part, with the broad supplied face on Z=0; assembled poses are separate.

The mass figures come from actual PrusaSlicer 2.7.2 toolpaths using the recorded generic PLA evaluation profile: 0.6 mm nozzle, 0.24 mm layers, four perimeters and 20% gyroid infill. They include the declared product quantities. They are comparative estimates, not weighed parts or a recommendation to run the supplied analysis G-code on a machine.

## Automated geometry and process evidence

All eight default variants and all 19 part entries pass the common kernel/export checks and independent family measurements. The common checks include valid one-solid BREP, positive enclosed volume, STEP round trip, STL watertightness, consistent winding, zero nonmanifold edges, one connected component, zero duplicate or degenerate faces, zero detected MeshLab self-intersecting triangles, bounding agreement and a bed-contact footprint. The receipts retain measured values and software versions; a PASS is limited to the documented tests.

The family verifier reads final STL triangles and reimported STEP, independently of the builder. It measures actual floors, face lands, projected boundaries and interface widths after all cuts. Functional contact witnesses require positive-area bearing without seated overlap, a small press-direction interference, and a released no-contact negative. Named insertion/removal positions are checked against complete posed components. These finite positions are not a continuous swept-volume proof, and finite sections/rays are not an all-surface minimum-normal-thickness proof.

The final parameter run passes **five meaningful safe changes** and **seven intended rejections**. Safe changes cover a wider/thicker scoop, a larger shoe with different abrasive thickness and fit, a higher/steeper hopper, a longer easel with a different panel envelope, and a thicker broad vault. The rejections cover a fragile scoop nose, insufficient wedge grip, blocked finger access, a thin complete hopper foot border, a thin gate stop, a panel beyond the toe envelope and the original overhanging easel foot rail. The unsafe access and boundary cases are tested on exported geometry, not accepted from nominal dimensions alone.

All **38 actual slice jobs** completed: supports off and automatic-support probing for each of the 19 entries. Every support-enabled probe contains **zero generated support deposition**. All 19 support-off first layers have one connected estimated bead footprint when swept with slicer-annotated widths. That numerical footprint is not a physical fusion measurement, bed-adhesion guarantee or proof of wall continuity at every layer. The raw G-code, profile hash, command, version, path-role summaries and exact local identities are recorded in the JSON review and canonical build receipts.

## Scope of visual inspection

The inspection covered the four current product previews, the final three-setting easel figure, the actual hopper before/after section figure, and **12 named critical-layer sheets**. Their exact paths and image hashes are in the JSON record. The sheet selection covers hopper first layers, front roots, gable closure, stop, outlet floor and upper feed ramp; the flat gate; easel base and blind receiver pockets; the scoop nose/floor; sanding sole and wedge; and front-underbody/broad-vault coupons.

Observed first-layer paths follow the supplied planar footprints. The selected scoop sheet retains the blunt leading land through the nose-height transition; the open grip is a through aperture. The wedge sheet shows a multi-perimeter blunt nose, continuous widening toward its taper end and a supported full-width head. The receiver sheet shows the solid blind back before the three angled pockets open. The wider easel foot keeps the rail starts over its base. Hopper sheets show front roots present before their upper projections, the narrow front-gable closure, the gate-seat opening and the progressive rear floor. The broad-vault coupon sheets show the roof closing between supported side regions. No generated red support paths appear in these selected sheets; the all-job support-path extraction independently confirms zero support.

Amber bridge-role paths include solid skins over internal infill. Their total deposited length is not an unsupported span measurement. Selected images are not described as an exhaustive visual inspection of every layer or every sheet. The actual scoop rib-cap dimensions are checked numerically at all six caps; this record does not claim that each cap height was separately visually inspected in G-code.

The actual model previews show a clear scoop basin without the earlier internal catch boss, substantial exposed sanding-wedge heads, a tapered hopper shell with accessible tray/gate and front structural roots, and three distinct easel positions using the same four parts. They are renders of exported geometry, not photographs or evidence of a manufactured object.

## Functional findings and fit requirements

**Scoop.** The final STL measures a 2.4 mm nose thickness, 3.199997 mm horizontal leading land, 5.4 mm main floor, approximately 4.8 mm wall chords, 6.0 mm closed handle rim and 14 mm grip depth. All six exposed rib-cap lands measure approximately 1.400002 mm after the sloping wall mask. The family keeps larger structural dimensions than the common 1.3 mm exposed-face threshold. The configured 6 mm item has clear finite positions along the mouth/basin route. The 150 g cold-parts scenario remains a physical-test target; the scoop is not assessed for scraping, prying or hot chips.

**Sanding shoe.** The exported wedge has a 6.0 mm blunt bed nose and 10.800000 mm cap width. Its 8 mm vertical head extension yields 10 mm exposure above the fences when seated. Both sides of each wedge have a 12 mm deep clear finger-approach envelope; upward withdrawal is checked against the complete shoe. Exact tapered contact and the configured 0.4 mm abrasive segment have positive contact without penetration. The clamp depends on friction and abrasive compression; there is no positive pull-out lock. Print the representative clamp coupon, measure the actual abrasive, check withdrawal after loading and assess sole flatness. The 15 N manual scenario is provisional, not a force rating.

**Hopper.** Actual final geometry gives a 32 mm projected outlet, 42.700001 mm guide width, approximately 0.35 mm guide clearance each side/depth and 201.6 mm² bottom-stop bearing. The gate closes by gravity and the user holds it open; no latch or detent is claimed. The receiving tray has actual base contact and a clear finite forward-removal path. The rear floor is 6.4 mm vertically, with measured 5.678188 mm normal ligament at its controlling centre section. The full upper-body projection leaves a minimum 1.599998 mm foot border, including the rear corner cuts. The front gable/stop and guide roots remain thicker than the light rear shell.

The 200 g loose-parts scenario gives an illustrative 0.438139 MPa bending-stress demand if the full load acts at the middle of a simply supported 20 mm wide strip over the measured 96 mm span. No material allowable, safety factor, layer-adhesion model or physical correlation is assigned. This calculation documents a design assumption, not strength. The 27.47° ramp and finite 6 mm sphere clearances do not establish gravity flow: real screw heads, long parts, springs and rough print surfaces may bridge. Test the track, stop, full discharge route and both production-orientation roof coupons before committing to the body.

**Easel.** The same foot, two receivers and cradle are evaluated at all three retained settings. Each cheek provides 36 mm² root-stop area plus the measured rear bearing below. The configured 140 × 160 × 3 mm panel has 420 mm² toe contact and 8,480 mm² back contact at every setting. Positive gravity-direction stops and lifted negatives are checked for both cradle and panel. The actual full rail projection leaves a 2.121320 mm border on the widened foot. The receiver coupon has a 3.6 mm blind back; the cradle-root coupon is exactly 6 mm thick with the former toe remnant removed.

| Setting | Rear bearing per cheek | Empty geometric COM support margin | Margin with configured 150 g panel |
|---|---:|---:|---:|
| 20° | 149.769703 mm² | 86.000 mm | 86.000 mm |
| 45° | 146.100000 mm² | 86.000 mm | 84.567 mm |
| 70° | 144.764337 mm² | 86.000 mm | 76.285 mm |

These margins use an empty homogeneous solid model at 1.25 g/cm³ and the configured panel on a rigid level surface. They do not use the infill-dependent mass distribution of a physical print, and do not rate resistance to pushing, sliding, impact or tipping. Measure the real panel width, height, thickness, mass and edge condition; print the seat coupon; confirm both cheeks seat fully; test all intended angles gently before use.

## Material-driven development and disposition

The hopper was retained after five source-bound actual-process comparisons. All rows below use automatic-support probing with the same profile, so the figures include any generated support.

| Candidate | Actual slicer estimate | Generated support path | Decision |
|---|---:|---:|---|
| Initial constant gable | 662.21 g | 10,825.54 mm | Excess underfloor volume and unsupported front starts |
| Three narrow vaults | 658.19 g | 2,705.12 mm | Large CAD volume saving did not translate into useful filament saving because of added perimeter area |
| Broad rectangular gable | 598.08 g | 0 mm | Support issue resolved, but unused outer side wedges still costly |
| Tapered shell before final roots | 495.01 g | 1,299.17 mm | Useful material reduction, but a short transition gap still needed support |
| Retained tapered broad vault | **496.29 g** | **0 mm** | Continuous roots and a measured 25.0555% reduction from the first support-enabled candidate |

Tracked development source/parameter/STL/STEP snapshots and actual slice receipts preserve the adverse findings. The supplemental review binds all five source/profile identities and the current actual hopper slice. Old G-code hashes are retained in the archived receipts; the repository does not promise every discarded exploratory build directory or historical G-code file as a CI artifact. Current defaults, meaningful trials, current slicing and review plots are reproduced in the Collection III build archive.

**Disposition remains HOLD.** The digital evidence is sufficient for owner review, editing and slicer preparation. Fit, friction, abrasive retention, gate operation and flow, layer adhesion, wear, creep, stability under actual handling and all stated loading assumptions require physical coupons and trials. Changes to critical dimensions or process settings require the corresponding geometric and process checks again; they do not inherit this dated visual inspection automatically.
