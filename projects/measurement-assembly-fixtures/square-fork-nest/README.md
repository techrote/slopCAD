# Square fork nest

A horizontal, open L-shaped nest for a measured machinist-style square. Two
stock rests and an independently raised blade rest locate on socket floors.
The blade's measuring edges and the stock's ends stay away from the walls. Large
floor windows and two lowered hand approaches allow lifting without prying at
the instrument. This is storage, not a squareness gauge.

## Default envelope and parts

Defaults describe an assumed rectangular stock 24 × 100 × 9 mm and a blade
170 × 24 × 3 mm extending from its side. The blade's lower face is 3 mm above
the stock's lower face. These are editable envelope assumptions, not a claimed
manufacturer fit. The nominal nest footprint is 206 × 112 × 22 mm; actual bounds
are recorded by the exporter.

| Part | Quantity | Export orientation | Function |
| --- | --- | --- | --- |
| `square-nest` | 1 | Broad skeleton floor down | Exterior guards, open windows and locating sockets |
| `stock-rest` | 2 | Small locating foot down | Two stock contacts at Z = 10.2 mm in assembly |
| `blade-rest` | 1 | Small locating foot down | One blade contact at Z = 13.2 mm in assembly |

The stock rests occupy Y = ±32 mm. The blade rest is at X = 105.5, Y = 38 mm.
All three feet seat at Z = 2.4 mm. Their 3 mm insertion depth is distinct from
the 0.25 mm clearance on each side. There is no vertical floating-clearance
parameter. Ramped undersides expand from 8 × 14 mm feet to 14 × 20 mm crowns;
the supported slope is designed for the exported print orientation.

## Measure before changing parameters

- Measure stock length, width and maximum thickness, including screws and any
  protrusions on the face that will point downward.
- Measure blade length from the stock side, blade width and thickness, and the
  actual lower-face height offset. Check that this blade orientation matches the
  model; a reversed or centrally inset blade needs a revised envelope.
- Identify three broad, flat, noncritical support patches. Verify that the
  intended contact rectangles avoid measuring edges, chamfers and engraved burrs.
- Check the square's overall envelope through a vertical lift, including its
  outer joint and any fastener head. Defaults assume no protruding head.
- Measure the intended bed space and loaded centre of mass. The shape has an
  open floor and must sit on a stable, flat work surface.

`stock_support_fraction` and `blade_support_fraction` move the contact points.
`rest_rise` and `blade_face_offset` set the separate contact heights. Foot size,
rest size, `seat_depth`, `seat_clearance`, floor, guard height and wall thickness
remain editable. Guards reject a rest that approaches measuring edges, inadequate
socket floor, unsuitable support spacing or an excessive print footprint.

## Print and assemble

Print the foot/socket coupon first. Print one body, two stock rests and one
blade rest in their supplied orientations. Remove first-layer lip from the feet
only if the coupon demonstrates it; do not force a fit. Insert each foot fully
onto its flat socket floor. Verify all three contacts with the real square
before storage. Raising a rest with adhesive changes the contact model and can
rock or preload the instrument.

The independent validator checks exported socket widths, socket floor thickness,
full foot bearing and withdrawal. It also places a declared stock/blade witness
on the three rests, proves gravity contact and samples vertical removal. Printed
finish, actual instrument contact and long-term dimensional stability remain
physical tests. The 7 mm hex-bit pocket reference is unrelated to this object.
