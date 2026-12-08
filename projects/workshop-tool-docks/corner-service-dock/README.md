# Corner service dock

Two perpendicular bit-storage arms fit a rear-right desk or bench corner. A triangular open well uses the volume between the arms for fasteners, adapters and small parts. Its broad diagonal opening faces the accessible side of the desk.

This is a distinct corner-service arrangement: 20 vertical bit pockets, two nested arm rows and an integrated shallow well. It is not a scaled copy of the removable cassette.

**Status: experimental, unprinted.** The validation receipts describe computational geometry only.

## Sources and exports

[params.json](params.json) and [../model.py](../model.py) are the editable model. [corner-dock.stl](corner-dock.stl) is the printable mesh and [corner-dock.step](corner-dock.step) is the exact-kernel solid export. [exports.json](exports.json), [validation.json](validation.json) and [family-validation.json](family-validation.json) retain source/export identities and measured checks.

    python tools/fabrication.py generate --family workshop-tool-docks --variant corner-service-dock

| Parameter | Default |
| --- | ---: |
| Nominal right-angle construction side | 100 mm |
| Actual clipped source envelope | approximately 97.8787 × 97.8787 × 15.2 mm |
| Outer arm count | 7 per arm, shared corner |
| Inner arm count | 4 per arm, shared corner |
| Total capacity | 20 bits |
| Rectilinear pocket pitch | 11 mm |
| Functional AF / lead-in AF | 7.0 / 8.2 mm |
| Pocket floor zone | 3.2 mm |
| Fastener-well floor | 5 mm |
| Well mouth chamfer | 1.5 mm |

The right-angle rear corner is towards +X/+Y. Rotate the part in plan to suit the bench. The STEP/STL envelope in the receipt is authoritative; the 100 mm parameter describes the unclipped triangle.

## Manufacture and use

Print the base down at Z=0. Keep the blind fastener well open upwards. Inverting this product would create a broad unsupported well roof and is not an admitted effect-plate orientation.

The independent section checks include the well as a complete additional opening, so its chamfer, diagonal outer rim and adjacent bit pockets participate in the real ligament calculation. The bit shafts retain aligned 7.0 mm axis-normal AF and tapered through-exits. The well has its own thicker 5 mm floor.

Approach the well from the diagonal front. Remove bits vertically. Small adapters may be placed in the well but the default geometry is not fitted to any manufacturer's holder.

## Measurements and physical checks

Measure the actual corner space, wall/skirting obstructions, bit shanks, head envelopes, insertion length and front reach. Print the hex-fit and dense-ligament coupons in the selected material before the full dock. Check that the actual stored objects do not cover the fastener well or prevent finger access.

The geometry validator checks straight-tool interference and an illustrative loaded-COM case. It does not establish grip, sliding resistance, an impact limit or printed strength. Use the object as stationary storage; do not lift a full corner dock by protruding bits.
