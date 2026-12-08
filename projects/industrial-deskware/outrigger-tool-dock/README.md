# Outrigger tool dock — independent inclined barrels

Six outward-splayed faceted tubes stand on a hexagonal foot, joined by broad
radial buttresses around an independent central well. The open spaces between
barrels save material and provide access. They are deliberately open air and
are not misreported as solid ligaments.

| Station, counter-clockwise from +X | Round bore diameter | Tilt from vertical |
| --- | ---: | ---: |
| 1 / 4 | 10.5 mm | 18° |
| 2 / 5 | 12.5 mm | 24° |
| 3 / 6 | 15.5 mm | 28° |

Diameters are measured **normal to the bore axes**. Horizontal openings are
projected ellipses. These round tool interfaces do not use the bit stand's
7.0 mm AF reference.

## Geometry and tool access

Nominal envelope: 158 × 182.44 × 62 mm. Floor: 5.2 mm. Axes begin 32 mm from
centre at the floor. Tubes use a 3.6 mm normal-axis design wall and a 0.6 mm
radial mouth lead-in. The 36 mm AF central well has a 44 mm AF main exterior
and stops at 46 mm height to remain accessible below the barrels.

Opposite sizes/angles are paired. Source preconditions check projected
floor-level separation from the central cavity and tube reach. The independent
validator measures complete exported sections, lead-ins, separate openings,
normal-axis diameters, tilt and central-well separation.

Measure each handle's complete diameter, taper, clips, length below a shoulder,
desired exposed grip and mass. Insert and withdraw along the inclined axis.
Adjacent handles also need space above the mouths. Do not lever a stuck handle
against the tube.

## Trial and manufacturing sequence

Print the [bore coupon](../bore-coupon/) and [literal critical section](../section-coupon/)
first in the intended material/profile. The first tests dimensional fit;
the second retains actual barrel/web/central-wall intersections.

Print foot-down. Floors are horizontal and supported from below; barrels grow
outward gradually. Inspect floor/web unions, the central well and all six
mouths in the real slice. Do not invert this blind-pocket product for an effect
plate.

The planning scenario is six 100 g tools up to 180 mm long, loaded in opposite
pairs. It is not a safe working load. Test unbalanced placement, actual printed
mass, table friction and accidental knocks. Tipping resistance and printed
layer strength remain unqualified.

[Actual-STL sections](outrigger-tool-dock-sections.svg) show the foot, floor-level
separations, central-well region and complete projected mouths.

## Source, exports and inspection

- [Parameters](params.json) plus [shared editable CAD source](../model.py).
- [outrigger-tool-dock.stl](outrigger-tool-dock.stl) · [outrigger-tool-dock.step](outrigger-tool-dock.step).
- Generation produces [source/export identities](exports.json), [common mesh/kernel checks](validation.json)
  and [family manufacturing measurements](family-validation.json).

From the repository root:

    python tools/fabrication.py generate --family industrial-deskware --variant outrigger-tool-dock --output build/generated

Import STL as millimetres. Print each supplied part on its exported Z=0 base,
with +Z upward. Review the actual slice with the intended 0.6 mm nozzle profile.
No physical print, fit or load rating is claimed. See the [family notes](../)
for material assumptions, inspection requirements and qualification limits.
