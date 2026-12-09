# T-handle suspension dock

A removable gantry carries three horizontal T crossbars while their long stems hang clear. Open front throats allow the user to lift a crossbar a little and pull it forward. The two trussed uprights print flat, improving the practical orientation of their long load path; each has a broad base root and an upper shoulder that directly supports the bridge. The base window reduces needless material and improves visibility of the hanging tips.

## Parts, assembly and default envelope

Print one `suspension-base`, **two** `suspension-upright` copies and one `suspension-bridge`, each from its separate STL. Each has a STEP file. Print them flat as exported. Rotate the uprights X90 and insert each root fully into its base socket. Place the bridge down over the top tongues until both shoulder lands seat. The upright tongues locate the bridge; the shoulders carry its vertical load. Check full seating before adding tools.

The base is **224 × 100 × 20 mm**. Each upright's exported height is 8 mm, with a 140 mm profile length; the assembled frame reaches 146 mm. The bridge is **210 × 36 × 6.4 mm**, seated at Z 132 mm. The wide spacing of the uprights leaves the example crossbar ends clear of the top tongues.

| Measurement | Default example | What to measure |
| --- | ---: | --- |
| Stem diameters | 6, 8, 10 mm | Include sleeves, coatings and enlarged ends |
| Stem lengths below crossbar axis | 100, 110, 115 mm | Actual insertion depth, not nominal driver length |
| Crossbar lengths | 38, 40, 42 mm | Full grip length, including end bulges |
| Crossbar diameters | 14 mm | Round-handle example only; inspect real contact shape |
| Crossbar pitch | 50 mm | At least 8 mm between the admitted complete grip envelopes |
| Socket fit | 0.35 mm per side | Print the root coupon first |
| Front-throat total allowance | 0.8 mm | Combined diameter allowance, not per side |

The current tool assumption is a straight round crossbar and straight round stem. A rubber moulded grip, asymmetric handle or offset shaft must be measured and modelled before use. A round crossbar on a flat bridge has geometric tangent-line contact; the receipt deliberately does not claim finite planar bearing area for that contact. It checks both separated tangent strips and the downward stop, then a release and forward removal path.

## Manufacturing and limits

Default structural dimensions are a 6 mm base floor, 8 mm upright thickness, 6.4 mm bridge and 6 mm receiver walls. The base/socket and upper bridge contacts are independently verified using imported STEP and actual STL areas. The root coupon is the same root/receiver profile and orientation, not an approximate hole gauge. Print all part types in the supplied broad-face orientations. Supports are not intended; confirm the actual slicer receipt before assuming this.

This is a stationary, gravity-seated assembly. The bridge and uprights have no locking clips. Remove tools before moving the rack; do not lift a loaded dock by the bridge. Storage is not an application of torque. Check long-tip clearance, actual fit, resistance to sideways bumps and joint looseness in physical trials. The static COM checks do not establish a lateral-force or tip-over rating. **Unprinted / Experimental / Draft / HOLD.**

## Actual slicer result

Actual PrusaSlicer 2.7.2 base and automatic-support probe runs generated zero support paths for all three part types. The generic profile estimated **181.57 g for the complete BOM**, counting two uprights. The component time estimates are 3 h 57 min 9 s for the base, 1 h 2 min 30 s per upright and 1 h 29 min 57 s for the bridge. These are analysis estimates with repeated per-part overhead, not a completed print or combined-plate scheduling guarantee.
