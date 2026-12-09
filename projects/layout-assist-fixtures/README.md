# Layout Assist Fixtures — Collection III

Four parametric cold-work layout tools: a measured-rule centre finder, a beam-compass kit, a selectable twin V-saddle fixture and a drill/rod collar-setting station. These are practical layout aids with explicit external-tool envelopes, removable parts and real hardware load paths. They are **UNPRINTED / Experimental / Draft / HOLD**. None is a calibrated measuring instrument, a rated clamp or powered-machine workholding.

| Product | Useful distinction | Unique printed parts |
|---|---|---:|
| [Centre-finding square](centre-finding-square/) | Orthogonal cylindrical-stock contacts reference an actual measured rule edge; removable compression cap | 2 |
| [Beam-compass heads](beam-compass-heads/) | Independently positioned pivot and pencil heads clamp a supplied rectangular beam; separate tool clamps | 3, with two beam caps |
| [Twin V saddles](twin-v-saddles/) | Two removable 90° saddles in three spacing sockets; inspection and marking access around round stock | 2, with two saddles |
| [Depth-collar setting station](depth-collar-setting-station/) | Fixed tip datum, two plain-shank supports, sliding collar fork and accessible lateral measuring faces | 3 |
| [Interface and contact coupons](interface-and-contact-coupons/) | Rule allowance ladder, actual saddle foot fits, side-clamp and underside nut-channel sections | 6; qualification aids, not additional products |

## Sources, coordinates and manufacturing basis

`model.py` builds exact CadQuery solids; each variant's `params.json` is independently editable. `verification.py` reads exported STEP and STL instead of trusting the builder's solids. Parameters use **millimetres**. Positive Y is rearward and positive Z is upward in the supplied print orientation. Individual meshes are one connected, bed-oriented solid with their bottom on Z=0. The manifest records every required copy and its assembly pose: rotate X, then Y, then Z around the exported origin, then translate. Poses describe the documented evaluation assembly; separately supplied hardware, beams, rules and workpieces are not included as printable objects.

All parts use substantial geometric articulation: orthogonal contact fences, exposed clamp lands, faceted tool pods, supported shoulders, V faces and structural gussets. Functional faces are deliberately plain. There are no tiny decorative decals or simulated product photographs.

The inherited **1.3 mm minimum actual exposed top/bottom solid feature** remains a rejection threshold. It includes bottom faces, all final cuts and external boundaries. This is an in-plane surface criterion, not a minimum layer height. Named structural targets are larger: centre-head fence 7.2 mm, outboard plate 6 mm and underside cap floor 6 mm; beam floor 5 mm, cap 6 mm and side-nut outer backing 2.5 mm; saddle socket walls/floor 6 mm; station carriage 12 mm, datum floor 2.4 mm and nut-roof thickness 2.5 mm. The station's 1.45 mm nut-slot ledges are a measured local minimum, with provisional hand-tight fastening only. The 7.0 mm AF bit-pocket rule is **not** a hardware tolerance: each nut, shaft and tool has its own explicit envelope.

The generic slicer comparison uses a 0.6 mm nozzle, 0.24 mm layers, 0.66 mm width, four perimeters, five top/bottom layers and 20% gyroid PLA at 1.24 g/cm³. These are evaluation assumptions, not a verified printer profile. Choose the real machine profile and inspect the provided critical layers. Analysis G-code has no validated startup sequence and must not be sent directly to a printer. Broad bottom faces can use a textured/effect plate, but contact datums and cap rail heights must be physically checked for elephant foot and texture transfer.

## Verification scope

Common receipts cover exact source validity, STL watertightness/winding, enclosed volume, connected components, degenerate/duplicate/nonmanifold faces, MeshLab self-intersections, bounds, print-bed contact and STEP roundtrip. Family receipts add actual STL sections and all detected horizontal exposed faces, hole/edge separation, named structural probes, actual projected openings, independent plane measurements, exact contact and noninterference witnesses, finite withdrawal samples, fastener access and negative released states. A finite set of probes is not a global wall-thickness theorem. Ideal V-cylinder contacts are line tangencies and are never reported as positive-area bearing.

Positive geometry contact alone cannot qualify torque, friction, fit, printed angle, creep, wear, accuracy or load capacity. Measure real tools before editing parameters. Print the relevant coupon in the intended material/orientation, clear any support, fit the actual hardware, then inspect the full part under light manual use. Remove burrs without moving the intended datum. Instrument or workpiece surfaces that cannot tolerate the printed texture need a separately measured protective interface and revalidation.

The actual section SVGs, slicer review plots and receipts are generated independently. Actual STL renders are supplementary inspection views in the collection delivery; they are not photographs of manufactured parts.

The dated [qualification review](qualification-review.md) explains the retained local evidence, actual support results, physical test requirements and exact inspection scope. Its companion JSON binds the reviewed files. That local record does not automatically qualify future regenerated artifacts or imply a new human inspection.

## Reproduction

From the repository root, with the pinned environment installed:

```bash
python -m venv .venv3
.venv3/bin/pip install -r requirements-fabrication3.txt
.venv3/bin/python tools/fabrication3.py generate --family layout-assist-fixtures
.venv3/bin/python tools/parameter_trials3.py --family layout-assist-fixtures
.venv3/bin/python tools/render_fabrication3.py --family layout-assist-fixtures
.venv3/bin/python tools/slice_fabrication3.py --family layout-assist-fixtures --support-probe --slicer /absolute/path/to/prusa-slicer
.venv3/bin/python tools/review_fabrication3.py --family layout-assist-fixtures
.venv3/bin/python projects/layout-assist-fixtures/scripts/review_details.py
```

A single product can use `--variant NAME`. Exploratory slices should use a separate `--output` because a variant-only run replaces that output directory's family summary. Regenerate all defaults after changing family source; validation receipts bind source and export hashes. `parameter-trials.json` lists the specific retained changes and intended rejections. It does not certify arbitrary parameter combinations.

## Development history and adverse evidence

No earlier collection or historical project was changed. This family is a new Collection III addition.

The first centre-head export passed common mesh checks and initial section checks, but actual-render review found tapering attached top lands at diagonal rule-channel exits. An intermediate square-exit correction removed those tips. Real slicing then revealed a more important issue: the integrated fence roof crossed a shallow 0.8 mm rule passage and generated support in that inaccessible interface. The final architecture holds the rule against the head's flat underside, places all head material outside the stock quadrant, and uses a separately printed cap with open datum rails and a 0.3 mm compression gap. The rule upper face and stock end coincide at Z0; exact overlap and actual STL datum checks verify that relationship at every retained diameter. Portable original identities, rejected model/source snapshots and measured failure records are retained in [development-history](development-history/).

An initial station fork/gusset intersection shared only an edge above the foot. Exported STL watertightness rejected it; each gusset now overlaps the fork by 2 mm. A centreline clamp driver intersected the unchanged tool envelope by **458.292 mm³**; the screw and nut track moved to Y18 and the gusset was shortened so the actual driver remains accessible. A rounded fork root produced a 0.1988 mm near-horizontal exported facet and failed the exposed-face gate. A 6 mm flat root and 45° corner relief replaced it. Selected rejected interface models, original parameters/export identities and failure records are in [development-history](development-history/). No threshold or assumed workpiece envelope was relaxed to retain those candidates.
