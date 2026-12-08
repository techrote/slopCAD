# Abrasive-sheet folio

A low faceted base and removable smooth leaves separate dry cut abrasive
sheets by grade. The leaves support the sheets horizontally across their
width while leaving their top edges exposed for selection. Outboard ribs
stiffen each leaf without occupying the configured sheet envelope; a side
tab gives a broad writable grade area.

## Sheet and bay configuration

The default configuration stores four stacks of 115 × 140 mm sheets, each up
to 8 mm thick. Five identical 3.2 mm leaves stand at 13.2 mm pitch. Side
clearance is 6 mm per side and the sheet edge projects 42 mm above the leaves.
The actual sheet stacks rest on the solid base top at Z=16 mm; each separator
root seats on its own socket floor at Z=6 mm. These are different deliberate
bearing surfaces.

Measure the cut-sheet width, height, maximum stack thickness, curl and ragged
edges. Change `sheet_width`, `sheet_height`, `stack_thickness` and `grade_bays`
together as needed. The default main body is 141 × 80 × 16 mm. Its two 1.6 mm
exterior foot ledges make the complete foot 144.2 mm wide. The smooth support
panel is 127 mm wide; a side label tab makes each leaf approximately 145 mm
wide and 108 mm high. Each printed leaf is approximately 5.6 mm thick including
the raised outboard ribs. Generated receipts give exact bounding dimensions.

## Printing and assembly

Print one `abrasive-folio-base` base-down and **five** `abrasive-folio-divider`
leaves on their exported smooth faces. The ribs face upward during printing.
The flat print poses differ from the upright assembly poses in the catalogue.
Use the [keyed-profile coupon](../interface-coupons/README.md) to test the
default 0.35 mm normal clearance, then lower each full root into its receiver
until it contacts the floor. Remove leaves by lifting them vertically.

Final exported geometry checks all five real separator contacts, floor stops,
lifted negative controls, complete profile clearances and withdrawal paths.
Virtual stacks must clear every separator and rib, bear on a full solid strip
and retain the configured exposed edge. Mesh rays measure the 3.2 mm central
panel and 6 mm floors. Both exterior foot ledges are independently measured
on their top and bed faces against a 1.3 mm minimum intended-face width; a
deliberate 0.6 mm setting must fail that exported-face check.

The 100 g per bay assessment is provisional. Store dry sheets upright and
check stability and curl with the real stacks. This is not a carrying case or
a precision flatness reference. Abrasive faces may wear a polymer separator.

## Source and receipts

Edit [params.json](params.json) and shared [model.py](../model.py).

```bash
python tools/fabrication2.py generate --family bench-service-systems --variant abrasive-sheet-folio --output build/regenerated
```

Both unique parts have STL, STEP and mesh section exports. The matching JSON
receipts record geometry, assembly and source hashes. See
[common manufacturing notes](../README.md).
