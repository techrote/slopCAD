# Industrial Fabrication Renaissance - final engineering review

**Delivered: twelve substantial products in three families, one clean-surface alternative and five coupon sets. Eighteen default variants provide thirty-four exported STL part entries and thirty-four STEP solid exports.** These entries include identical default saddle meshes in different variants and a separate dense-coupon print orientation; they are not a count of distinct shapes. Required repeat quantities are recorded separately. All models remain **Experimental / Draft / HOLD; unprinted**.

## Qualified identities

- Generation source: `b73c6efb11bf8af89086d7154062f44cf37e3a07`.
- Published source/model/receipt commit: `640a727764ec0cd0ffedd180b91b398ae53da4f6`.
- [Successful full qualification run](https://github.com/techrote/slopCAD/actions/runs/48133710593).
- [Consolidated machine-readable qualification](qualification.json).
- [Final delivery and visual-review identities](delivery-review.json).
- [30-page PDF/HTML catalogue, cover and inventory](https://github.com/techrote/slopCAD/actions/runs/48133710593/artifacts/16201347298).
- [Complete source/model/manufacturing-evidence archive](https://github.com/techrote/slopCAD/actions/runs/48133710593/artifacts/16202680279).

The catalogue, component and assembly views use actual delivered STL triangles. The thirty pages were visually checked and their text bounds verified. The HTML version embeds its images and exposes the parameters. No manufactured-part photographs or illustrative replacement geometry are used. The complete archive includes the model sources, STL/STEP files, coupons, geometry receipts, sections, actual G-code, critical-layer plots, inventory and regeneration instructions. The canonical source and printable models are committed in Git independently of the workflow artifacts.

## Product collection

Dimensions below are the actual default assembled envelopes, in millimetres. Single-piece products retain their print-orientation bounds. The ruler bridge divides into two 163.5 mm tray halves. Material estimates include required repeat quantities and use the archived generic PLA evaluation profile; they are not measured print masses.

| Product | Actual envelope / mm | Evaluation filament / g | Useful distinction |
| --- | --- | ---: | --- |
| [Keyed bit cassette](../../../projects/workshop-tool-docks/keyed-bit-cassette/) | 90.75 x 50.29 x 18.80 | 59.24 | A removable dense bit module with keyed seating, finger access and interlocking desktop docks. |
| [Splayed access rail](../../../projects/workshop-tool-docks/splayed-access-rail/) | 71.80 x 92.41 x 30.00 | 89.68 | Three levels and three bit angles separate short working bits from longer extensions. |
| [Corner service dock](../../../projects/workshop-tool-docks/corner-service-dock/) | 97.88 x 97.88 x 15.20 | 60.12 | Two perpendicular bit banks use a bench corner while leaving a diagonal-access fastener well. |
| [Drill and small-tool index](../../../projects/workshop-tool-docks/drill-index/) | 88.00 x 74.00 x 34.00 | 91.30 | A stepped drill-size progression with an accessory lane for chuck keys, collars and small tools. |
| [Ruler bridge 300](../../../projects/precision-instrument-nests/ruler-bridge-300/) | 327.00 x 96.00 x 15.00 | 212.15 | A split-bed horizontal home for long and short rules, with removable saddles and accessory wells. |
| [Caliper sled 150](../../../projects/precision-instrument-nests/caliper-sled-150/) | 261.80 x 88.80 x 24.00 | 154.37 | Selectable beam support locations and opposed finger access keep delicate caliper features unloaded. |
| [Brass caliper and ruler caddy](../../../projects/precision-instrument-nests/brass-ruler-caddy/) | 220.00 x 116.00 x 21.50 | 210.89 | A compact horizontal instrument station with a separate ruler lane and removable parts cup. |
| [Marking flightdeck](../../../projects/precision-instrument-nests/marking-flightdeck/) | 236.00 x 132.00 x 24.00 | 209.44 | Grooved crossbars organise marking tools horizontally above protected tip and access wells. |
| [Reactor cup](../../../projects/industrial-deskware/reactor-cup/) | 86.00 x 99.30 x 96.00 | 147.63 | A tapered, ribbed hexagonal tool cup with a broad foot and strong structural silhouette. |
| [Outrigger tool dock](../../../projects/industrial-deskware/outrigger-tool-dock/) | 158.00 x 182.44 x 62.00 | 229.27 | Outward-splayed tool tubes surround an independent central well, with structural buttresses. |
| [Industrial service tray](../../../projects/industrial-deskware/service-tray/) | 184.00 x 124.00 x 26.00 | 209.10 | Compartmented fastener storage with broad scoop access and a mechanically articulated perimeter. |
| [Cartridge station](../../../projects/industrial-deskware/cartridge-station/) | 184.00 x 112.00 x 35.80 | 273.82 | A faceted equipment base holds removable, keyed cartridges with different storage functions. |

The twelve products are not inflated by colour changes, arbitrary scaling, repeated parts or coupons. Each family has four distinct storage mechanisms/use cases. The additional clean reactor cup and twelve coupon solids remain clearly identified as an alternative and qualification tooling.

## What passed

All thirty-four production parts passed exact-kernel validity and Boolean/self-interference checks, one-solid and positive-volume checks, independent STL watertight/manifold/winding/face-quality checks, MeshLab triangle-intersection detection, one connected component, bounding/volume agreement and STEP reimport. The absolute STL deflection is 0.01 mm with 0.08 rad angular tolerance; relative deflection is disabled. Source and file hashes bind the receipts to their actual inputs.

Family gates measure the relevant final surfaces and interfaces: complete projected bit openings, exposed faces and neighbouring sections; precision-tray floors, socket fits, safe assumed instrument envelopes and withdrawal paths; round bore sizes and angles, walls, central-well separation and keyed cartridge fits. Assembly checks require actual horizontal floor contact and centre-of-mass support as well as zero seated interference. Floating-pose negative controls demonstrate why collision freedom alone is insufficient.

The actual slicer was **PrusaSlicer-2.7.2+UNKNOWN**. The evaluation used a 0.6 mm nozzle, 0.24 mm layers, 0.66 mm nominal extrusion width, four perimeters, five top/bottom solid layers and 20% gyroid. Each part was sliced once without support and once with automatic support enabled: **68 actual cases**. All **34 automatic-support probes produced zero support extrusion** after the final corrections. The generic 400 x 400 mm evaluation bed and machine startup are not an owner-specific printer configuration.

Targeted scripts authenticate every STL/G-code/profile binding and extract the relevant layers. The three specialists then visually inspected those actual plots. The final review records identify the exact source, artifacts, measurements and image hashes:

- [Tool-dock visual review](tool-docks-visual-review.json).
- [Precision-storage visual review](precision-visual-review.json).
- [Industrial-deskware visual review](industrial-visual-review.json).

A bridge-role move can cross supporting sparse infill. Its commanded length is not automatically an unsupported free span. Reviews compared the critical bridge-role layers with preceding deposition or actual prior sections. No claim of physical bead fusion or printed strength is made.

## Corrections found during engineering

The rail originally had a 0.670589 mm exposed foot ledge omitted by a manually enumerated face list. The foot now derives from the complete shifted tier envelope and the validator discovers every horizontal exposed face. Its limiting measured foot rim is 2.262742 mm. A separate 0.349998 mm solid strip behind the dock key was eliminated by joining the key to its rear wall. The intended 0.349998 mm clearance between mating parts remains. Both rejected geometries and their exact failures are retained in the [tool-dock correction record](../../../projects/workshop-tool-docks/foot-correction-evidence.json).

A wider-ruler parameter trial exposed a real 1.0 mm membrane where a finger cutter no longer reached the changed wall. The cutter now derives its reach from the actual geometry, and the boundary guards check the asymmetric lane walls individually. A subsequent exact assembly review found a declared saddle pose with 0.176777 mm minimum separation and a ruler key floating 0.15 mm above its floor. Full-depth feet now rest on the socket floors and the key sits on its actual floor, preserving the intended Z8.8/Z11.6 instrument contact planes. Side clearances remain separate from seating height. [Parameter rejection witness](../../../projects/precision-instrument-nests/rejected-parameter-witness.json) and [floating-pose witness](../../../projects/precision-instrument-nests/rejected-floating-assembly-witness.json) preserve these findings.

The initial cartridge label roof caused 3106.776 mm of automatic-support toolpath per cartridge. Actual support paths localized this to the label roof, not the lift lip. A 1.2 mm rising closure now preserves the full 24 x 7 mm label panel and 0.6 mm recess depth while removing the abrupt roof. Independent reparsing of the final four cartridge G-codes confirms zero supports; support-probe and base deposited-move sequences agree. The closure advances at most 0.12 mm per 0.24 mm layer, and the existing lift lip at most 0.24 mm per layer.

An inert rail depth parameter was removed. Its row heights and shared floor explicitly determine the different insertion depths; the README now gives along-axis depth and exposed-grip planning examples. No misleading independent depth control remains.

## Selected actual measurements

| Feature and scope | Result |
| --- | ---: |
| Dense cassette minimum measured opening-to-opening ligament | 1.699999 mm |
| Corner bit dock minimum measured opening-to-opening ligament | 1.531456 mm |
| Corrected rail exposed-foot rim | 2.262742 mm |
| Dock keyed/dovetail mating clearance | 0.349998 mm |
| Dock female-connector remaining rim | 2.517734 mm |
| Cassette floor contact | 2705.893602 mm2 / 100% |
| Precision support-socket residual floors | 2.0 mm |
| Each precision saddle bearing contact | 142.72 mm2 / 100% |
| Precision parts-cup / seam-key bearing contacts | 1773.50 / 529.00 mm2 |
| Outrigger sampled minimum closed-cavity wall | 3.037556 mm |
| Outrigger minimum bore-to-central-well separation | 5.233487 mm |
| Cartridge sampled label-panel local wall | 2.600002 mm |
| Cartridge keyed clearance per side | 0.500000 mm |
| Each cartridge floor contact | 7567.857864 mm2 / 100% |

The 1.3 mm top/bottom exposed-ligament requirement applies to the appropriate hex-bit geometry. The unrelated precision and industrial families use their own documented structural targets. These measurements are scoped to exact exposed faces, stated section sweeps, material rays or exact contact checks. They are not a mathematical global minimum-wall proof for every surface or every possible parameter combination.

The face-down dense coupon also has a connected estimated first-layer bead footprint, with 1.879999 mm coverage at two sampled webs using the slicer-annotated width. That toolpath estimate is distinct from the 1.699999 mm actual mesh-face ligament and from physical bead fusion.

## Parameter experiments and historical preservation

Six meaningful safe parameter configurations passed the full solid/mesh/family checks: changed hex fit/pitch; a reduced-splay rail; a wider, longer rule and broader supports; a raised caliper with relocated keep-clear zones/supports; larger round bores at different angles; and deeper cartridges with changed compartment proportions and tighter keyed fit. Six intentionally unsafe settings were rejected with the specifically expected geometric guard messages. Infrastructure errors are never accepted as valid rejection evidence. These witnesses demonstrate named parameter combinations, not unrestricted parameter-space certification.

All **121 historical files** covered by the [identity manifest](historical-identities.json) retain their original Git blob identities. Existing catalogue indexes were extended; historical hex-bit models, handle development and SweepHex files were not replaced or renamed. The new code and printable objects live in the three canonical `projects/` families.

## Reproduce and physically qualify

Use Python 3.12 and the pinned geometry requirements. The workflow records the Linux system packages used for the hosted run. The editable design intent is each family model.py together with a variant params.json; STEP is the interoperable solid export. From the repository root:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-fabrication.txt
.venv/bin/python tools/fabrication.py generate --family workshop-tool-docks --variant keyed-bit-cassette --output build/regenerated
.venv/bin/python tools/fabrication.py validate --family workshop-tool-docks --variant keyed-bit-cassette --output build/regenerated
.venv/bin/python tools/parameter_trials.py --family workshop-tool-docks
.venv/bin/python tools/check_fabrication_history.py
```

Use the corresponding family/variant names for the other products. Windows uses `.venv\Scripts\python.exe`. Rendering, slicing, critical-layer extraction and catalogue commands are documented in the [manufacturing standard](../../industrial-fabrication-standard.md).

Print the relevant fit/ligament coupon in the actual material, nozzle and plate combination. Keep ordinary trays, cups and inclined docks base-down. The separate face-down dense coupon is already rotated for effect-plate investigation; blind trays and cups do not inherit that orientation. Measure complete instrument bodies, jaws, sliders, depth rods, safe support regions, underbody projections and any liner thickness before changing the explicit assumed envelopes. Nominal measuring capacity is not a manufacturer-specific body dimension.

The models are stationary storage accessories. Empty support footprints and explicit illustrative loading scenarios do not establish actual infill-dependent strength, creep, impact resistance, grip forces or loaded tipping. Printed fit, floor flatness, adhesion, elephant foot, wear and finish remain physical checks. The PR remains **Draft / HOLD**, with no merge or Ready transition.
