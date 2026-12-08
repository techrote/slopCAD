# Service tray — scoop bays and long-parts channel

A faceted 184 × 124 × 26 mm bench tray has three 50 × 48 mm front bays and a
164 × 46 mm rear channel. Each bay has a 6 mm rising scoop ramp at its floor.
Three front scallops provide finger access while preserving a lower retaining
wall. The tray suits sorting screws, ferrules, nozzles and short workshop tools.

A 4.2 mm design floor, 6 mm front dividers, broad foot and bevelled shoulder give
it a practical industrial form. The long rear channel serves a different
purpose from the smaller fastener bays.

## Parameters and practical fit

Edit the envelope, corner cuts, bay dimensions/positions, floor, scoop run/rise,
front pitch and finger scallops. The source rejects inadequate nominal dividers
and cavities crowding the perimeter. The validator then measures actual cavity
rims, top material strips and retained front-wall height.

At the supplied setting the scallop's lowest point is Z=18 mm, 13.8 mm above
the floor. Bay dimensions refer to the upper openings; scoop ramps reduce the
lowest flat floor area. Measure the longest parts, finger route and retaining
height needed for the contents. Keep sharp ends inside the rear channel.
Scallops can spill contents if tipped; this is an open tray, not a transport box.

## Printing and handling

Print foot-down, bays upward. Inspect first-layer continuity, scoop starts,
divider perimeters and front scallops. Internal supports are not intended.

The assessment scenario is 700 g distributed on a desk, not a carrying or impact
rating. Carry from underneath and keep level. Printed strength and loaded
long-term behaviour remain provisional.

[Actual-STL sections](service-tray-sections.svg) include floor, ramps and final
rim. Deliberate edge openings are not falsely counted as closed holes.

## Source, exports and inspection

- [Parameters](params.json) plus [shared editable CAD source](../model.py).
- [service-tray.stl](service-tray.stl) · [service-tray.step](service-tray.step).
- Generation produces [source/export identities](exports.json), [common mesh/kernel checks](validation.json)
  and [family manufacturing measurements](family-validation.json).

From the repository root:

    python tools/fabrication.py generate --family industrial-deskware --variant service-tray --output build/generated

Import STL as millimetres. Print each supplied part on its exported Z=0 base,
with +Z upward. Review the actual slice with the intended 0.6 mm nozzle profile.
No physical print, fit or load rating is claimed. See the [family notes](../)
for material assumptions, inspection requirements and qualification limits.
