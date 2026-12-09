# Measurement and assembly fixtures: final manufacturing review

**Digital qualification passed for four products and six coupon pieces, comprising 15 unique printable parts.** The designs remain Experimental / Draft / HOLD for physical fitting and loading. Two pieces have an explicit removable-support requirement: the full PCB sliding carriage and its actual horizontal-interface section.

The reviewed source is [f436317ca7b28104718a801aed0018b08ba024ed](https://github.com/techrote/slopCAD/commit/f436317ca7b28104718a801aed0018b08ba024ed). Hosted [run 48196324376](https://github.com/techrote/slopCAD/actions/runs/48196324376), job 147936958946, passed all five variants, the two safe parameter trials and both intended unsafe-input rejections. Artifact 16232493971 is 28,271,266 bytes with SHA-256 936e4d8c1e6d6c48e2bb59c86a2e7123ff69e5dbe4a2ce482f2890fd9db3a85d.

## Authenticated evidence

All 15 STL and 15 STEP files were checked against their export identities, with common and family receipts bound to those exports. All 30 actual G-codes and the slicer profile were authenticated. The source hashes and complete per-part dimensions, print quantities and toolpath estimates are recorded in [manufacturing-review.json](manufacturing-review.json).

The slicer was PrusaSlicer-2.7.2+UNKNOWN, using the declared 0.6 mm nozzle analysis profile with SHA-256 b7bfece0f49247b20d7f09096fd17e3dfa2f8be1e8272196b11807c5a58a0b86. These are actual slicing results, not an inference from mesh validity. Machine-specific G-code must be regenerated for the intended printer.

The 13 parts from the preceding reviewed source are byte-identical; 33 prior preview/layer images are also identical. Their earlier visual review therefore remains applicable. Both newly added coupon parts and their deposited paths were inspected separately.

## Functional geometry

| Product or interface | Actual exported or reimported geometry result |
| --- | --- |
| Horizontal square nest | 828.24 mm² of contact across three instrument rests |
| Micrometer frame cradle | 420.24 mm² frame contact; anvil gap 3.0 mm, spindle gap 1.414 mm, sleeve/thimble gap 1.0 mm |
| PCB cradle | 171.04 mm² board contact; 2.40 mm component gap with the original 5.5 mm bare-edge keepout |
| PCB carriage | 768.00 mm² gravity bearing per carriage; 214.515 mm² per edge-rest foot |
| Corner fixture | 90.0° reference angle; stock bearing areas 1,754.453 and 1,530.000 mm² |
| Actual carriage section | 288.00 mm² rail contact at the centre and at ±8 mm travel; zero seating gap |
| Section hardware | 27.2299 mm² nut backing contact; 0.6000 mm released-screw gap |

Bearing checks require contact, a real downward stop and rejection of an artificially lifted placement. A zero-interference floating placement cannot pass. The coupon has 14.4 mm³ intersection in its 0.05 mm downward-stop witness and zero contact when lifted 0.2 mm. Named withdrawal positions remain clear.

The actual coupon mesh measures 12.6999998 mm for the channel, 7.2999992 mm nut AF, 4.3991303 mm bore, 2.5 mm backing wall and 6.0 mm crown. The rail measures 12.0 mm wide and 16.0 mm high. Its parameters explicitly copy the production carriage interface; it is a crop from the production builder in the same crown-down print orientation.

## Support and deposited-layer review

| Piece | Base estimate | Support-probe estimate | Added estimate | Support path |
| --- | --- | --- | --- | --- |
| Full sliding carriage, each | 30.06 g; 1 h 30 min 13 s | 30.73 g; 1 h 32 min 47 s | 0.67 g; 2 min 34 s | 2,672.061 mm |
| Actual side-clamp section | 7.34 g; 23 min 25 s | 7.44 g; 23 min 48 s | 0.10 g; 23 s | 446.922 mm |
| Mating rail | 7.58 g; 20 min 6 s | Same | None | 0 mm |

The remaining 13 parts generated zero automatic-support path under this profile. That observation does not replace physical print qualification.

The section's support is localized to the outside wall approach (67.571 mm of path), the open rail channel (73.720 mm) and the horizontal nut/bore opening (305.631 mm). No unexpected support region was found. Its first three layers form a continuous crown footprint. The guide walls begin at deposited Z6.24 on the crown. The nut opening develops around Z8.4; the support is visible at Z12.8 and continues to Z15.4, preceding the local roof closure at Z15.84. The separate rail has continuous first layers and no support requirement. These observations come from geometry-derived previews and actual G-code plots.

**For the carriage and the section, allow supports from the model as well as the bed.** Build-plate-only placement may miss the internal channel starts. Print the section first, then remove all support before installing a nut, screw or rail. Check full nut-face seating, passage of the measured 4 mm shank, screw release and free rail travel. Preserve the 2.5 mm nut backing wall and the nominal 1.45 mm pocket-to-bore rim during cleanup. The small recess is accessible from both the outside and open channel, but ease of removal and resulting printed fit remain untested.

The micrometer's corrected square guard toes were reviewed at actual Z5.28, 5.52 and 5.76 and are fully backed by the base. The revised corners introduce no unsupported shelf. Square socket floors, support ramps, corner-fixture glue-groove floors, ribs, port posts and gabled closure were also reviewed.

## Scope and owner checks

The automated checks cover CAD topology and self-interference, actual STL topology and degeneracy, positive volume, components, STEP agreement, finite transverse sections, every exposed horizontal face, named walls/openings and posed contact/clearance witnesses. They do not establish global thickness, every possible parameter combination or a continuous motion proof.

Measure the actual instrument, PCB, fastener and clamp envelopes before relying on fit. The square and micrometer models use generic contact envelopes; verify the real instrument's balance within its supports and keep delicate surfaces unloaded. The PCB cradle is for cold, unpowered work. Printed squareness, warpage, friction, support cleanup, creep, clamp torque and load capacity have not been physically qualified. The intended unsafe settings remain rejected, and all earlier rejected witnesses are preserved in qualification-history.json.
