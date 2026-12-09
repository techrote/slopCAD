# Pour-sort pan

A broad inspection basin flows into a straight 24 mm throat and an open front
spout. The floor rises 3.6 mm toward the rear to favour forward discharge; the
side walls become lower near the throat. Wide ribs stiffen the basin cheeks
and a bevelled foot provides a broad print surface. There is no roof to trap
fasteners or require inaccessible support.

## Dimensions and fitting

The default nominal basin body is 180 mm wide, with a 172.8 mm clear interior,
outer rear Y=62 mm and spout end Y=−104 mm. The converging region starts at
Y=−24 mm; the straight throat begins
at Y=−76 mm. The normal wall offset is 3.6 mm, the front floor is 4.8 mm thick,
the rear wall is 28 mm high and the spout wall is 14.4 mm high. Use the generated
receipt for the exact overall envelope, including exterior offsets and ribs.

Measure the largest fastener head, its full length, mixed-item tendency to
bridge, and the receiving vessel opening. The receiver must admit the outer
spout cheeks, not only the 24 mm internal width. The configured 14 mm virtual
sphere is a bulky-head clearance probe; it does not model a long screw or
prove that a mixture will pour without jamming. The 400 g contents assumption
is provisional and is not a carrying or impact rating.

## Printing and use

Print `pour-sort-pan` base-down as exported. Inspect the first-layer outline,
floor, front lip and converging cheeks in the actual slice. Avoid elephant's
foot intruding into the open mouth. First print the
[literal throat section](../pour-section/README.md) and test representative
items and the receiver before printing the full pan. Tilt by hand gradually;
sharp metal fasteners may mark the polymer.

Independent checks measure floor thickness and slope with final-mesh rays,
the complete open passage width at named sections, actual solid cheeks and
rear rim, and exact STEP clearance for the configured sphere samples. Physical
pour behaviour and grip security still require a trial.

## Source and receipts

Edit [params.json](params.json) and the shared [model.py](../model.py).

```bash
python tools/fabrication2.py generate --family bench-service-systems --variant pour-sort-pan --output build/regenerated
```

The output includes `pour-sort-pan.stl`, `pour-sort-pan.step`, its actual-mesh
section SVG, `exports.json`, `validation.json` and `family-validation.json`.
All units are millimetres. See the [family manufacturing notes](../README.md)
for common process assumptions and the distinction between geometric,
slicer and physical qualification.
