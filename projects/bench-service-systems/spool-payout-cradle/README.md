# Spool payout cradle

A small stationary hand-payout stand with two braced open cradles, a removable
octagonal axle and two gravity-seated keeper plates. The axle has a flat print
side and substantial axial-retention shoulders. Open bearing seats avoid
horizontal circular roofs. This is intended for light wire or solder reels
at room temperature, with the reel turning around the fixed axle.

## Measure the reel

Measure the maximum flange diameter, total width including flange bulges,
minimum clear hub diameter, any projecting hub bosses, reel mass and likely
hand-pull force. The defaults assume 72 mm diameter, 46 mm total width and a
16 mm clear hub. A 10 mm AF axle spans the two 7 mm thick towers with its axis
at Z=50 mm. The broad base is 114 × 98 × 6 mm. The default axle is approximately
93 mm long and the retainers rise to approximately Z=65 mm assembled. The
configured reel would reach Z=86 mm; it is a validation envelope, not an
included printable model.

The axle/cradle side clearance is 0.35 mm. The keeper throat has 0.30 mm side
clearance and 0.35 mm axial clearance. Verify these on the
[actual axle fit section](../axle-fit-coupon/README.md) using the intended
printer and material. A binding keeper must not be hammered into place.

## Parts, assembly and orientation

Print one `spool-cradle-base` base-down, one `spool-axle` on its exported flat
side, and **two** `spool-keeper` plates flat as exported. Slide the real reel
onto the free axle, lower both axle flats into the open cradles and lower each
keeper into its exposed end notch. Each keeper roof rests on the axle's top
flat, and its legs sit around the narrower notch. For removal, lift both
keepers before raising the axle. The keeper arrangement limits axial travel;
it is not a snap lock or a transport restraint.

Independent validation poses the actual STEP parts, measures bearing contact,
checks both keeper seats and lift negatives, samples vertical removal, and
checks virtual reel clearance at its nominal and conservatively lowered
position. Actual mesh cross-sections establish axle flat width and section
inertia. The illustrative beam and tipping assessments assume a 250 g reel,
0.75 N pull, 100 g printed assembly mass and 1200 MPa modulus. These assumptions
are explicit and provisional; they do not establish a material or load rating.
Print, weigh and test the assembly with modest hand loads. Avoid powered
payout, heavy filament reels and hot tools.

## Source and receipts

Edit [params.json](params.json) and the shared [model.py](../model.py).

```bash
python tools/fabrication2.py generate --family bench-service-systems --variant spool-payout-cradle --output build/regenerated
```

Each unique part has STL, STEP and actual-mesh sections. Matching
`exports.json`, `validation.json` and `family-validation.json` identify the
accepted geometry. Assembly poses differ from the print orientations above.
See [common manufacturing notes](../README.md).
