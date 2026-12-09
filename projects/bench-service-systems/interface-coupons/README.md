# Keyed-profile interface coupons

This 108 × 66 × 16 mm block tests the full keyed roots used by the folio and
cable comb. The six sockets have 4.8 mm floors and two profile rows: 3.2 mm
folio roots and 8 mm comb roots. Left-to-right normal offsets are 0.20, 0.35
and 0.50 mm. Each clearance expands the complete profile on every side.

Print `interface-fit-block` base-down and `folio-fit-blade` and `comb-fit-blade`
on their exported flat faces. One of each blade can be moved through the
three matching sockets for a physical test. The assembly metadata uses three
copies of each blade so the catalogue and checks can display all six seats
simultaneously; repeated copies are not new designs.

Use the same material, layer height and extrusion settings intended for the
production parts. Test an unsanded coupon first. Confirm a free hand slide,
positive floor stop, easy vertical removal and acceptable looseness. Do not
force a tight root. The independent checks measure complete final-mesh
clearance and exact bearing for all six positions, including lowered-stop
and lifted no-contact witnesses. A successful virtual fit does not guarantee
the same printed fit on another machine or material.

Edit [params.json](params.json) or shared [model.py](../model.py), then run:

```bash
python tools/fabrication2.py generate --family bench-service-systems --variant interface-coupons --output build/regenerated
```

Each unique part exports STL, STEP and actual-mesh sections with matching
export/common/family receipts. See [family notes](../README.md).
