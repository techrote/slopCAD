# Tool handling systems — Collection III

Four new stationary workshop mechanisms: a graduated horizontal spanner gallery, a removable gantry for T handles, a manually rotated shoulder-supported collet/adaptor carousel, and an indexed file sheath. These are not revisions of the existing Collection I or II products. All previous models retain their original identity.

## Product map

| Product | Distinct use | Printable part types | Fit evidence |
| --- | --- | ---: | --- |
| [Graduated spanner gallery](graduated-spanner-gallery/README.md) | Five horizontal tools supported on two noncritical waist patches; stepped access and through-finger windows | 1 | Actual channel widths, 10 bearing patches, conservative head envelopes |
| [T-handle suspension dock](t-handle-suspension-dock/README.md) | Open-loading crossbar support with free hanging stems; flat-printed removable gantry | 3; print two uprights | Root coupon, two independent shoulder contacts and two tangent strips per handle |
| [Turntable collet carousel](turntable-collet-carousel/README.md) | Manual rotary selection, separate annular thrust bearing and screw-retained cap | 3 plus measured metal screw/nut | Actual spindle/thrust/cap coupon; 12 loaded rotation positions |
| [Indexed file guard](indexed-file-guard/README.md) | Three retained mouth heights using an offset removable key and two telescoping shells | 3 | Actual window/key coupon in the production print orientation; three distinct retained settings |
| [Mechanism fit coupons](mechanism-fit-coupons/README.md) | Eight pieces representing three actual production interfaces | 8 | A qualification aid, not a fifth catalogue product |

## Source and coordinates

`model.py` is the editable CadQuery source. Each variant has a readable `params.json`; `seed_presets.py` records the original illustrative presets and must be run only deliberately because it resets edited presets. These are measured-envelope examples, not manufacturer-specific tool dimensions. `verification.py` independently reads the exported STL and reimports the exported STEP; it never calls the builder.

All dimensions are millimetres. +X is width, +Y is rear, +Z is the exported print-up direction; each part is a single positive solid with its bed face at Z=0. Assembly poses apply X, then Y, then Z rotations about the exported origin, followed by translation. The complete BOM quantities and poses are in `exports.json`. Every supplied STL is a printable part, not an overlapping assembly mesh. STEP is supplied separately for every part. Images generated under `build/industrial-fabrication-003/previews/` depict the actual triangles at recorded poses, not illustrative manufactured parts; the consolidated visual catalogue embeds the retained views.

Create the portable environment from `requirements-fabrication3.txt`; from repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-fabrication3.txt
.venv/bin/python tools/fabrication3.py generate --family tool-handling-systems
.venv/bin/python tools/parameter_trials3.py --family tool-handling-systems
.venv/bin/python tools/render_fabrication3.py --family tool-handling-systems
```

The parent Collection III tooling supplies the reproducible PrusaSlicer command and critical-layer review. Use `tools/slice_fabrication3.py --help` for the explicit slicer executable argument; use the checked-in `tools/slicer-evaluation-06.ini` without silently substituting a printer profile. The evaluation profile is a manufacturing witness, not machine-ready G-code.

## Manufacturing basis

The project basis is a 0.6 mm nozzle, 0.24 mm layers and nominal 0.66 mm line width. The family carries the repository's actual exposed-face minimum of 1.3 mm, including bed-facing and other horizontal faces. Structural targets are larger and specific to each mechanism: spanner base 4 mm, rest cheeks 3.2 mm and finger-window frame 6 mm; suspension base 6 mm, uprights 8 mm, bridge 6.4 mm and receiver walls 6 mm; carousel plates 6 mm, pod floors 4 mm and pod rims at least 3.2 mm; file shells 3.2 mm, body floor 6 mm and locking key 6 × 6 mm. The carousel nut's local backing rim is separately checked against the 1.3 mm exposed-width requirement. No 7.0 mm hex-bit pocket rule is applied to the unrelated hardware or storage envelopes.

PLA or PETG are provisional candidates for a dry indoor bench. Choose material, layer bonding, perimeters and infill through physical trials. PETG sliding friction and stringing may differ from PLA, and PLA should not be assumed suitable near hot tools or machinery. The supplied dimensions do not certify polymer strength, temperature resistance, lubricant compatibility or sharp-edge protection. Do not apply drive torque to the carousel; do not lift the loaded gantry or guard by a removable component.

The editable examples record assumed tool masses of 50/70/90/120/150 g for the spanners, 100 g per T handle, 50 g per carousel item and 180 g for the guarded file. These define proposed storage scenarios, not rated capacities. The geometric stability witness places every component and assumed tool's gravity projection inside the actual base-contact hull, independently of its positive mass weighting; it does not establish bending strength, local contact pressure, resistance to a sideways pull, impact or printed-layer adhesion. The round T handles have tangent-line geometric contact and therefore receive no fictional positive-area stress calculation.

Print all components as exported. The suspension upright is flat in the STL and rotates X90 for assembly; the file extension is collar down and rotates X180 for assembly. The file side-window roofs and the underside carousel nut recess have specific accessible support policies in their manifests and READMEs. Their actual coupons preserve the production orientation. Inspect and remove support before assembling sliding or bearing interfaces. Use an ordinary bed for initial qualification; effect-plate surface texture on a bearing or sliding datum can alter actual fit and friction. Do not compensate a pocket or interface by uniformly scaling the object.

## Qualification and scope

`validation.json` records exact CAD validity, STEP round-trip agreement, and independent final-STL checks for watertightness, winding, positive volume, one connected component, invalid/duplicate/degenerate faces and self-intersection. `family-validation.json` records every actual horizontal face union, 0.9 mm sections, transition neighbours, complete opening/exterior boundary distances, and named larger structural intervals. Those are finite geometric measurements, not a global minimum-wall theorem. Pose, bearing, stop, release and loaded-envelope checks use the imported final STEP; supporting interface areas and openings also use the final STL.

The two safe parameter experiments change meaningful bearing/fit/length behaviour. Four intentional rejection cases challenge crowded spanner heads, a cap that pinches the rotating hub, a compact gantry whose full crossbar ends meet its uprights, and an overlong file at the short guard setting. The definition is `parameter-trials.json`; authenticated run receipts and experiment exports live under `build/industrial-fabrication-003/parameter-trials/tool-handling-systems/`. Rejected development attempts and repairs are documented separately rather than erased from the design record.

Actual slicer results and critical first/transition layers are separate receipts. A mesh passing this family's checks does not imply it has been sliced. A completed slicer run does not imply that the object has been printed. All retained models are **Experimental / Draft / HOLD — unprinted**. Bench fit, actual material behaviour, repeated rotation, retention, wear, asymmetric loading, bump resistance, support removal and dimensional drift remain physical tests.

## Portable review evidence

The retained [specialist evidence generator](scripts/README.md) regenerates actual STL views, full first-layer sheets and magnified real toolpaths in hosted CI after standard slicing/review. Its fixed `reviewed-identities.json` record binds the local inspection to exact STL/pose/profile identities and ordered deposited paths. CI performs regeneration and identity comparison; it does not claim a new visual review of future paths. `qualification-review.json` remains the dated local inspection narrative, while the generated specialist receipt describes the current artifacts and any identity differences.
