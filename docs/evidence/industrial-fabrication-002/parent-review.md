# Collection II — supervising engineering review

**Disposition: Experimental / Draft / HOLD. All designs are unprinted.**

This collection adds twelve products in three new canonical project families. The first collection and the earlier historical models retain their exact identities. CAD construction, actual slicing and physical testing are separate forms of evidence; the completed digital checks do not establish printed fit, material strength or loaded stability.

## Scope and component counts

The twelve products use 23 exported production component entries and 35 printed pieces after repeat quantities. Five supplementary coupon configurations add 18 exported entries and 22 printed pieces. Thus the default delivery contains 17 variant folders and 41 STL/STEP pairs. Exported entries can repeat geometry; none of the coupons or repeat quantities is counted as an additional product.

The dimensions below are independently calculated from the actual binary STL vertices in their recorded rigid assembly poses. They bound the empty printed components only, excluding stored instruments, tools, reels, sheets, cables and separately supplied hardware. Values are rounded to 0.1 mm; they describe the configured models, not measured printed parts.

| Product | Empty printed assembly X × Y × Z / mm | Printed pieces | Purpose |
| --- | --- | ---: | --- |
| [Socket-post cassette](../../../projects/tool-access-systems/socket-post-cassette/README.md) | 130.9 × 77.9 × 19.6 | 2 | A removable socket organiser with measured drive posts, graduated socket envelopes and accessible keyed seating. |
| [Open-throat plier rack](../../../projects/tool-access-systems/open-throat-plier-rack/README.md) | 180.0 × 210.0 × 22.0 | 1 | Open-loading body and handle supports protect tool tips while giving fingers room to retrieve pliers and cutters. |
| [Side-entry L-key dock](../../../projects/tool-access-systems/side-entry-l-key-dock/README.md) | 115.2 × 65.0 × 56.0 | 1 | A stepped bent-key dock accommodates real long legs, short arms and bend envelopes with accessible side-entry throats. |
| [Rotary-cutter vault](../../../projects/tool-access-systems/rotary-cutter-vault/README.md) | 168.0 × 122.0 × 32.0 | 2 | A protective cutter case separates shanks from fragile heads and provides a removable cover with measured travel clearance. |
| [Square fork nest](../../../projects/measurement-assembly-fixtures/square-fork-nest/README.md) | 206.0 × 112.0 × 22.0 | 4 | An open horizontal square nest supports the stock and blade at separately configured heights. |
| [Micrometer frame cradle](../../../projects/measurement-assembly-fixtures/micrometer-frame-cradle/README.md) | 166.0 × 73.0 × 26.0 | 4 | Frame-only supports leave the spindle, anvil and thimble within explicit noncontact clearance regions. |
| [PCB slide cradle](../../../projects/measurement-assembly-fixtures/pcb-slide-cradle/README.md) | 200.0 × 122.7 × 33.0 | 7 | Independent sliding board-edge supports provide adjustable cold inspection and light assembly access. |
| [Corner clamp fixture](../../../projects/measurement-assembly-fixtures/corner-clamp-fixture/README.md) | 144.0 × 144.0 × 38.0 | 1 | Ribbed perpendicular fences, corner relief and external-clamp windows assist light manual corner assembly. |
| [Pour-sort pan](../../../projects/bench-service-systems/pour-sort-pan/README.md) | 188.4 × 168.4 × 28.0 | 1 | A sorting basin converges into a controlled open pour throat for returning small fasteners to storage. |
| [Spool payout cradle](../../../projects/bench-service-systems/spool-payout-cradle/README.md) | 114.0 × 98.0 × 65.0 | 4 | A manual wire or solder spool station uses a removable flat-bottom axle, open cradles and drop-on retainers. |
| [Cable loom stand](../../../projects/bench-service-systems/cable-loom-stand/README.md) | 178.0 × 96.0 × 106.0 | 2 | A broad base and removable keyed comb organise test leads in open-loading cable channels. |
| [Abrasive sheet folio](../../../projects/bench-service-systems/abrasive-sheet-folio/README.md) | 153.6 × 80.0 × 114.0 | 6 | Removable upright leaves separate measured cut abrasive sheets while keeping their edges accessible. |

## Qualification scope

Every retained default export passed CAD validity and STEP roundtrip, single-solid checks, independently loaded STL watertightness and winding, positive volume, connected-component checks, nonmanifold-edge detection, degenerate/duplicate-face checks and the MeshLab self-intersection screen. Bounds and volumes were compared between the kernel and exported mesh. Family measurements cover actual openings, floors, exposed horizontal features, named structural chords, mating profiles and configured tool/component envelopes.

The common assembly convention applies X, then Y, then Z rotations about each exported origin, followed by translation. Seated assemblies require real horizontal bearing contact, zero gap and no solid penetration. Downward-stop probes and deliberately lifted negatives prevent a merely collision-free, floating placement from passing. Finite insertion and withdrawal samples are identified as finite checks. Neither those samples nor the named wall sections constitute an all-surface or continuous-swept-volume proof.

All 41 exported entries have an ordinary actual PrusaSlicer run and a separate automatic-support probe, for 82 actual slices. The unchanged generic evaluation profile uses a 0.6 mm nozzle, 0.24 mm layers and nominal 0.66 mm lines. It is analysis evidence: the supplied G-code lacks a verified machine startup sequence and must not be treated as a printer-ready job. The model owner must reslice using the real printer, material and plate profile.

Six meaningful safe parameter changes passed full geometry checks. Seven deliberately unsafe settings produced their intended rejections, including the actual exported 0.6 mm folio ledge. Eleven common regression cases exercise mesh failure gates and pose/bearing authority. Exact source identities, export hashes, actual G-code hashes, slicing-profile identity, parameter definitions and critical-layer evidence are checked again at delivery.

The parent separately authenticated all three final family artifact ZIPs, rechecked every retained STL/STEP hash, verified their passing receipts against each exports.json and independently parsed all 41 binary STLs for finite vertices, bounds and positive signed volume. These additional checks do not impersonate a second CAD kernel run.

## Retained corrections and design decisions

The tool-access family retains the failed support experiments in its history. The rotary vault's peripheral walls previously started outside the clipped floor; clipping the entire case to its true footprint removed those unsupported corner starts. The L-key dock needed a different relationship between its two gabled roofs; increasing the front underside and separating the bend gable eliminated the unsupported junction. Final automatic-support probes for all eleven family entries generate no support paths. Representative entry, yoke, socket-drive and cover-track coupons remain supplied.

The measurement family retains its rejected instrument and board clearances. The micrometer's frame rests now avoid the named sensitive regions; the 1.0 mm sleeve clearance is an air gap, not a thin solid feature. Small exposed corner remnants were filled back to the existing floor footprint. The PCB board ledges were shortened from 5.0 to 3.5 mm, restoring 2.4 mm component clearance while retaining the original 5.5 mm bare-board-edge assumption. The geometry was corrected instead of silently substituting a more accommodating board envelope.

The bench-service family preserves two explicit rejected geometries. The cable comb's diagonal end connection originally left a measured 1.6077 mm neck; burying the diagonals into the root and upper rail gives an actual 8.0 mm inter-window web against the unchanged 5.0 mm structural target. The folio's 0.6 mm exterior ledges were widened to a measured 1.6 mm on both their top and bed faces. Focused plots of actual deposited paths document these corrected regions. The pour pan's 180 mm body-width parameter provides 172.8 mm clear interior; external ribs enlarge its complete printed envelope. Its 4.8 mm floor parameter is the thin front region of a sloping floor.

## Supported PCB interface

Thirty-nine automatic-support probes deposit no support paths under the evaluation profile. Two entries deliberately retain local support: the full sliding carriage and its actual side-clamp section coupon. This keeps the compact carriage and complete nut-bearing walls. Both have open access for support removal, but removal force, surface damage and resulting fit remain physical checks.

The full carriage probe estimates an additional 0.67 g and 2 min 34 s per carriage; the product uses two. The actual-section coupon estimates an additional 0.10 g and 23 s. The inventory distinguishes ordinary support-disabled estimates from enabled support estimates. These are slicer predictions, not observed print results.

The coupon repeats the crown-down production geometry, including the 12.7 mm rail channel, 7.3 mm AF hex pocket, Ø4.4 mm bore, 2.5 mm backing wall and 6 mm crown. Its mating rail establishes 288 mm² of ideal bearing at the centre and at ±8 mm travel. Instructions require supports that may start on the model as well as on the bed, removal before installing nuts or rails, intact nut backing, bolt passage, released sliding and active screw contact. A build-plate-only support restriction can miss the internal channel starts.

## Physical qualification before use

Measure the actual tools and instruments; the default envelopes are explicit assumptions, not manufacturer-specific models. Test the family coupons in the intended process before a full assembly. Check the keyed fits, first-layer expansion, nut and screw seating, support residue, open loading and tool removal. The square must bear on its measured noncritical stock and blade patches, and the micrometer on its rigid frame. Keep measuring edges, anvil/spindle surfaces and mechanisms unloaded. Check that the actual micrometer's centre of mass projects inside the support triangle formed by its three frame-contact patches.

Weigh and inspect printed assemblies before assessing loaded stability. Check pan pouring behaviour, reel clearance and payout, cable-tail loads, folio warpage and separator seating, and the vault's sliding cover. Structural scenarios and simple beam estimates are provisional; layer adhesion, fatigue, creep, impact and clamp torque require physical testing. The PCB cradle is limited to cold, unpowered inspection and light assembly; its geometry provides no electrical, ESD or soldering qualification. The corner fixture is a light manual assembly aid, not a calibrated square or machine workholding device.

## Preserved history

The frozen baseline is collection-one commit `ab300eb4ad0ddec97d314287f8b132ac58728e42`. All 338 protected Git blobs match exactly, with no mode changes or deletions. This includes the first collection's 190 family files (34 STL and 34 STEP exports), 114 files in the older model families, and the existing guidance, evidence and tools. The two existing catalogue indexes contain only added lines; their original lines and order are intact.

The new Draft PR is stacked on the first collection branch while that PR remains open and unmerged. Neither collection is marked Ready or merged. Later model-publication and review commits add outputs and evidence to the tested source; they do not change the construction source qualified by the run.

## Delivery identities

- Qualified source: `3c45193d621f7000ba4607fa3b48c9c0010bae57`.
- Model publication: `06fe05a1e90855a09e2b11ac0c57a18b32c5915a`; this adds the generated models and receipts without changing any existing source file.
- Successful integrated run: [48198290393](https://github.com/techrote/slopCAD/actions/runs/48198290393), with all three family jobs and the delivery job successful.
- [Catalogue, self-contained HTML and inventory](https://github.com/techrote/slopCAD/actions/runs/48198290393/artifacts/16236371020).
- [Complete source, models and manufacturing evidence archive](https://github.com/techrote/slopCAD/actions/runs/48198290393/artifacts/16236805391).
- Original catalogue PDF SHA-256: `d382a0547ebc368d911bbc6c720e87655d4f130f0d33d4a022dde8e5323eb702`.
- Inner delivery ZIP SHA-256: `364cffecea6ecbb1e30de2caec7321d367d75ef1199b397e23a56512ea6d153a`.

The complete archive was independently downloaded and authenticated. All 774 entries passed ZIP integrity and path checks. Its 41 STL/STEP pairs, source bindings, qualification receipts, section sheets and all 82 G-code files were checked against their recorded hashes. Its catalogue and inventory match the small catalogue artifact. This is a delivery-integrity check, not another CAD or slicer execution. The archive includes START-HERE.md and its checksum; Git retains the canonical sources, models and core receipts independently of artifact retention.

The 32-page PDF contains twelve product pages, five coupon pages, eight assembly pages, six representative evidence pages and a cover. All pages received AI-assisted visual review using MuPDF renders. The parent also inspected the cover, PCB product/coupon and spool assembly pages. The PDF appendix plots the named vault/base examples; full carriage, cover and axle evidence is in the per-part delivery plots. Captions describing the wider product do not turn a base-only plot into evidence for a different component.

The HTML contains seventeen cards and twenty-five embedded STL-derived images. Every embedded image and all forty-one preview source bindings were checked; the eight assembly envelopes agree with independently transformed binary STL vertices. The seventeen PDF source links point to the corresponding canonical variant folders.

Machine-readable [delivery audit](delivery-audit.json), [complete archive audit](complete-archive-audit.json), [catalogue audit](catalogue-content-audit.json), [independent mesh/envelope audit](independent-delivery-audit.json), [published-file audit](published-files-audit.json) and [history audit](history-audit.json) preserve the scope and exact identities of these checks.

