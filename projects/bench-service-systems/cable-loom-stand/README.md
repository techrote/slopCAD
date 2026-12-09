# Cable loom stand

A removable trussed comb stores light test leads in open-top rounded slots.
The broad braced foot has a keyed full-depth receiver with a positive gravity
stop. The comb prints flat, making the diagonal braces continuous within the
print plane. Cables load from above without threading a bulky connector
through a closed hole.

## Dimensions and measurements

The default cable jacket envelopes are 4, 4, 6, 6, 8 and 8 mm. A 0.75 mm radial
clearance produces actual slot widths of 5.5, 5.5, 7.5, 7.5, 9.5 and 9.5 mm at
22 mm pitch. The slots are 20 mm deep. Measure the jacket, minimum comfortable
bend radius, connector mass and the balance of both hanging tails; do not
assume connector dimensions from the cable diameter.

The default comb is 158 × 100 × 8 mm with a 14 mm seating root and an 8 mm
diagonal strut. The foot is 178 × 96 mm; its socket floor is 6 mm above the bed.
Assembled height is 106 mm. The complete keyed root uses a 0.35 mm normal
sliding clearance. The [interface coupons](../interface-coupons/README.md)
compare the complete profile at 0.20, 0.35 and 0.50 mm offsets.

## Printing and use

Print one `cable-loom-foot` base-down and one `cable-loom-comb` flat as exported.
The comb's displayed upright pose is an assembly orientation. Lower the root
fully into the open receiver, check that it reaches the floor without force,
then drape cables with balanced tails. Pull the unloaded comb vertically to
remove it. There is no snap or concealed fastener.

The first candidate had a measured 1.6077 mm diagonal root neck. Its end caps
were moved fully into the adjoining rails; the declared **5 mm structural
web target remains unchanged**. Final-mesh section sweeps measure the closed
frame windows, channel mouths and intervening teeth. Exact assembly checks
require real root-floor bearing, a downward stop, lifted no-contact controls
and clear withdrawal. Configured cable cylinders are sampled along the open
loading path.

The stability scenario assumes six 40 g cables, a 0.5 N pull, 120 g printed
assembly mass and a 15 mm tail offset. It is illustrative, not a claim of
weighted ballast, a tipping guarantee or a cable load rating. This is desktop
storage, not a clamp, electrical test fixture or strain relief. Check the
actual cable bend and base stability after printing.

## Source and receipts

Edit [params.json](params.json) and shared [model.py](../model.py).

```bash
python tools/fabrication2.py generate --family bench-service-systems --variant cable-loom-stand --output build/regenerated
```

The two unique parts have STL, STEP and actual-mesh sections; matching export,
common-validation and family-validation JSON receipts identify their sources.
See [family notes](../README.md) and [measured history](../design-history.md).
