# Fit and window coupons

Six small pieces reproduce the critical feet, fastener recesses and diagonal
port roof used by the four products. They are qualification aids, not extra
product variants. Print in the same material, extrusion profile and supplied
orientation intended for the finished fixture.

| Part | Nominal envelope | Purpose |
| --- | --- | --- |
| `seat-gauge` | 114 × 38 × 12 mm | Four locating sockets with different lateral clearances |
| `rest-gauge` | 14 × 20 × 7.8 mm | Actual small-foot, sloped-crown stock rest |
| `hardware-gauge` | 80 × 28 × 8 mm | Three shank bores and three hex-nut pockets |
| `window-section` | 42 × 48 × 38 mm | Complete gabled clamp port, ribs and floor |
| `side-clamp-section` | 24 × 24.7 × 18 mm | Actual crown-down carriage crop with horizontal nut/bore and one rail channel |
| `mating-rail` | 48 × 12 × 16 mm | Actual rail profile for seating and sliding the carriage section |

Print one of each. Orient the seat gauge with the long axis along X. Its socket
clearances increase from left to right: **0.15, 0.25, 0.35, 0.50 mm per side**.
The locating foot is 8 × 14 × 3 mm. Every socket retains a 2.4 mm bottom, and
the rest must touch that floor rather than hang from its crown. The family
check inserts the actual exported rest into all four sockets and requires full
foot contact, a real downward stop, a lifted negative and clear withdrawal.

The hardware gauge has bolt bore diameters **4.2, 4.4, 4.6 mm** and corresponding
hex-pocket AF values **7.15, 7.30, 7.45 mm**, left to right. Recess depth is
3.5 mm. Try the actual intended metal fasteners; nominal sizes alone do not
predict fit. The gauge does not reproduce all local thermal contraction or
fastening loads of the complete PCB carriage. Its vertical openings do not
qualify the carriage's horizontal roofs: use the actual-interface pair below.

## Actual horizontal clamp and rail interface

The `side-clamp-section` is cut from the same carriage builder as the production
part, keeping one complete rail channel and side clamp. `side_clamp` in this
coupon's JSON is an explicit copy of the production interface settings. If a
production fit parameter changes, update that copy before relying on the coupon.
`side_section_length` is 24 mm, `side_rail_length` is 48 mm, and the tested
`side_travel_half` is 8 mm. No dimensions are inferred from a manufacturer.

The section keeps the real 6 mm crown plate, 12 mm guide depth, 12.7 mm channel,
7.3 mm AF horizontal nut cavity, 3.5 mm recess depth, 4.4 mm through-bore and
2.5 mm nut backing wall. It prints crown-down as exported. Enable the same local
support policy as the full carriage: **supports may start on the model as well
as the bed**, including the open rail channel. Remove all support before adding
the measured nut/screw or mating rail. The outside and channel-side openings
remain accessible; ease of removal and preservation of fit need a real print.

Print the rail base-down. Invert the section around X and set its plate underside
onto the rail top; both locating cheeks straddle the rail. The assembly metadata
records this pose. The exported-geometry check requires 288 mm² nominal bearing
contact at the centre and at ±8 mm travel, a real downward stop, a lifted negative,
free upward withdrawal, full nut backing contact and actual screw release.
Those checks do not replace the support-removal and sliding-friction experiment.

The wall section reproduces the 6 mm floor, 6 mm wall, port starting 4 mm above
the floor, 10 mm straight opening and 45-degree roof. Inspect rib toes, opening
corners and the layer closing the roof. Actual STL measurements check the
straight 20 mm opening and a 10 mm opening halfway up the diagonal roof.

Record material, nozzle, layer height, flow, cooling, first-layer expansion,
measured fit and required insertion force. A suitable fit slides fully home
without cracking or a forced interference. Investigate any snag before editing
clearance: a first-layer lip and a uniformly undersized pocket are different
causes. Physical fit remains unqualified until this representative printing
test is completed.
