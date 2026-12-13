# CYD A — compact clamshell (v0.1)

![Assembled, exploded and rear CAD views](views.png)

**Owner feedback:** Board fits very nicely (13 December 2026). Printed and tested; no separate thermal/RF or cable-clearance measurements reported.

Rounded 107 × 57 × 17.8 mm body, 2.5 mm nominal walls, four M4 × 16 screws from rear into 3.4 mm blind pilot bores (approximately 11.5 mm thread engagement). No PCB-hole fasteners or nuts. Seat board on rear support lands, mate front, form/tap threads gently, stop before glass pressure. Keep screw heads and screw length appropriate to the blind holes. Nominal visible throat 59.8 × 44.5 mm; USB-C opening 14.4 × 8.4 mm. USB coordinates provisional.

## Files

- [Front STL](CYD_A_front.stl) — original print file, blob `49b978fdb3dda11945b4759a50ef77118d03362e`
- [Rear STL](CYD_A_rear.stl) — original print file, blob `56b3de0651d6280a460c46489bcc57c5c49a567e`
- [Parametric source](CYD_cases.scad) — original shared A/B source, blob `b23b9bfd58c478a6275e48d96855924f08e17e32`

```sh
openscad -o CYD_A_front.stl -D 'design="A"' -D 'part="front"' CYD_cases.scad
openscad -o CYD_A_rear.stl -D 'design="A"' -D 'part="rear"' CYD_cases.scad
```

Original mesh orientations: front exterior down, rear exterior down. Original recommendation: 0.2 mm layers, 4–5 perimeters, 20–30% infill, PLA+ or PETG. For the owner's 0.6 mm nozzle inspect adaptive wall paths and preserve smooth fits. CAD preview uses exact mesh geometry; hardware/board omitted. See [family notes](../README.md) for limitations and historical feature-width exception policy.
