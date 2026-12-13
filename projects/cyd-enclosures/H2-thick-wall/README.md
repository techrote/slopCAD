# CYD H2 — thick-wall front shroud (v0.5)

![Assembled, exploded and rear CAD views](views.png)

**Owner feedback (13 December 2026):** Printed and tested. The underside relief leaving the 1.2 mm screen bezel needs to be larger so the screen fits; USB opening needs a slight positional correction; investigate a slimmer case. Do not treat H2 as a final fit-qualified release. This directory preserves the exact printed H2, not a corrected successor.

97.2 × 56.8 × 16.7 mm body; 2.4 mm nominal exterior walls (H was 1.6 mm), 2 mm structural faces, 1.2 mm nominal screen-retaining lip. The screen-centred shell retains H's inner profile. Existing throat 59.8 × 44.5 mm; nominal glass relief 61.6 × 46.6 mm, currently insufficient for the owner's panel. Nominal USB cutout 14.4 × 8.4 mm, centre Y=+2.5 mm from board centre; measure actual port before modifying. The 78 × 42 mm PCB mounting pattern accepts four M3 screws; front 3.3 mm clearances, rear 2.6 mm through pilots, 9.6 mm gross pilot depth. M3 × 16 fully threaded for normal assembly, M3 × 20 or longer with external nuts after enlarging plastic pilots if necessary. Do not drill the PCB. Check the hole diameter and screw/head clearance before assembly.

## Files

- [Front STL](CYD_H2_front.stl) — original print file, blob `f3bd46e01556b3b075eb908f4b1fbbf19c4acb88`
- [Rear STL](CYD_H2_rear.stl) — original print file, blob `b1bf7989d6af74920c8095b666d7fb712da8749b`
- [Parametric source](CYD_H2.scad) — original source, blob `3ac4d8c29de346b25ba12e4be9786f1fdda724d2`

```sh
openscad -o CYD_H2_front.stl -D 'part="front"' CYD_H2.scad
openscad -o CYD_H2_rear.stl -D 'part="rear"' CYD_H2.scad
```

0.6 mm nozzle: 0.60–0.65 mm extrusion width, four nominal wall loops (adaptive if available); ten solid layers at 0.2 mm for 2 mm skins. Exterior-only fuzzy skin, initially 0.15 mm thickness / 0.5 mm spacing; exclude seam, registering lip, holes, screen and USB interface. Narrow locating lip remains historical and needs slicer inspection. STL geometry is smooth; fuzzy skin is not baked in.

For a subsequent revision, enlarge the recess behind the visible opening without arbitrarily thinning the structural face or changing board hole pitch. Confirm actual panel perimeter and height, tallest back-side component, and USB-C Y/Z offsets before reducing depth. Preserve 2.4 mm walls unless owner requests otherwise. See [family notes](../README.md).
