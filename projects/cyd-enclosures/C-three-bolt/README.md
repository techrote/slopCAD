# CYD C — three-point continuous perimeter (v0.2)

![Assembled, exploded and rear CAD views](views.png)

**Owner feedback:** Printed and tested (13 December 2026); no detailed fit report supplied. The geometry is retained exactly, without claiming all fit criteria passed.

Rounded 92.8 × 71.4 × 18.4 mm body with 2 mm front/rear skins, 2.5 mm nominal sidewalls. Three M4 × 18 socket-head bolts from screen side, two near ends of one long edge and one opposite centre; positions (-34, 29.9), (34, 29.9), (0, -29.9) in CAD millimetres. No closure bolts through the PCB or at short-edge centres. Rear-entry standard M4 hex nuts (7 mm AF, 3.2 mm thick); nominal pockets 7.05 mm AF × 3.55 mm deep. Press fit varies with slicer and material. Seat nuts in rear pockets before assembly; draw them against the internal shoulder, tighten evenly. No preload intended on screen or PCB. Nominal face-down protection from exposed socket heads; not a drop-protection claim.

## Files

- [Front STL](CYD_C_front.stl) — original print file, blob `dc6456dcd8f91b12148c10141916b22187d26fd3`
- [Rear STL](CYD_C_rear.stl) — original print file, blob `89808cd1f2c237997cf8ac76dc9946f302c03969`
- [Parametric source](CYD_three_bolt.scad) — original shared C/D source, blob `098d64306d3173e90ccc2d8b1f6f5812592ed478`

```sh
openscad -o CYD_C_front.stl -D 'design="C"' -D 'part="front"' CYD_three_bolt.scad
openscad -o CYD_C_rear.stl -D 'design="C"' -D 'part="rear"' CYD_three_bolt.scad
```

For 0.2 mm layers use at least ten solid layers for the 2 mm skins. Keep nuts, seam, screen opening and internal surfaces free of fuzzy skin. Use source's nut coupon to test fit if needed. Original board and USB position are nominal. See [family notes](../README.md) for the historical manufacturing limitations.
