# Pour throat section

A literal crop of the final pan, 62 mm wide from production Y=−104 to −55 mm,
translated forward so its front is Y=0. It retains the real front floor,
straight throat, converging cheeks and open lip. Exposed rear cut faces are
intentional inspection faces. This is a manufacturing coupon, not another
storage product.

Print `pour-throat-section` base-down as exported. Inspect the lower layers,
floor continuity, mouth, lip and wall finish, then test representative
fasteners and the receiving vessel. The shortened crop has different hand
grip and flow conditions from the full pan; passing this check does not prove
bulk flow or a carrying load. Include long screws and mixed fasteners in the
later full-pan test if those are the intended contents.

The nested `pan` object in [params.json](params.json) should match the full pan
when testing changed dimensions. Final-mesh rays and sections measure the
floor, passage and cheeks; configured sphere samples check geometric access.

```bash
python tools/fabrication2.py generate --family bench-service-systems --variant pour-section --output build/regenerated
```

The source is shared [model.py](../model.py). Generated STL, STEP, actual-mesh
section SVG and export/common/family JSON receipts identify the measured
candidate. See [the full pan](../pour-sort-pan/README.md) and
[family manufacturing notes](../README.md).
