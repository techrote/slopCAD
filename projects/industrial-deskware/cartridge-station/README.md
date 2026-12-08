# Cartridge station — keyed removable bench modules

A low receiver holds two vertically removable cartridges. One has three
transverse sorting bays; the other has a long tool/parts channel with two smaller
accessory bays. Each cartridge is independently useful on a bench.

The clipped rear-right corner provides an orientation key. Socket geometry is
a **normal offset of the complete outline**, including the diagonal face.
Default clearance is 0.5 mm per side, or 1.0 mm total across opposite straight
faces. There is no forced snap-fit.

## Parts and assembly

| Part | Design envelope, mm | Function |
| --- | --- | --- |
| Receiver | 184 × 112 × 12 | Two sockets, front finger scoops, broad foot |
| Tri-bay cartridge | 84 × 98.4 × 31 including lift lip | Three sorting compartments |
| Long-parts cartridge | 84 × 98.4 × 31 including lift lip | Long channel and two accessory bays |

The basic seating outline is 81.6 × 96 mm. A 1.2 mm upper lip starts above the
receiver. Seat the tri-bay insert at X=-44 mm and long-parts insert at X=+44 mm,
both at Z=4.8 mm relative to the receiver bed. Assembled height: 35.8 mm.

Receiver floor is 4.8 mm. Cartridges have 3.6 mm floors/dividers and 3.2 mm walls.
A 0.6 mm label recess leaves 2.6 mm nominal local wall. The lift lip grows over
a 45° transition. Actual mesh sections and STEP intersections qualify the
export; these nominal dimensions alone do not.

## Fit and withdrawal

Print the [keyed fit coupons](../fit-coupons/) before the full station. Compare
0.2/0.4/0.6 mm per-side fits using the intended material and first-layer
compensation. Adjust clearance only after trying the unmodified plug. A sanded
coupon or different material does not qualify the original dimensions.

Measure bed space, typical part lengths and a finger route to lift each filled
insert. Seat vertically without force, with the large clipped corner toward
rear-right. The upper lip provides a broad pinch route. Support loaded inserts
from underneath.

Validation measures complete final-mesh keyed clearances and intersects the
actual STEP solids at seated and several lifted positions. This establishes
sampled geometric compatibility, not a physically verified sliding fit.

## Manufacturing and load assessment

Print all three parts separately base-down at exported Z=0. Inspect receiver
scoops and mouth lead-ins, first-layer fit compensation, label recesses and
lift lips. No internal supports are intended. Assembly translations are in
exports.json; printable parts remain separated.

The provisional assessment is 300 g per insert, 600 g total on a desk. It is not
a load/handle rating. Do not carry the full station by one cartridge.

Measured section previews:
[receiver](cartridge-receiver-sections.svg) · [tri-bay](cartridge-tri-bay-sections.svg) ·
[long-parts](cartridge-long-parts-sections.svg).

## Source, exports and inspection

- [Parameters](params.json) plus [shared editable CAD source](../model.py).
- [cartridge-receiver.stl](cartridge-receiver.stl) · [cartridge-receiver.step](cartridge-receiver.step).
- [cartridge-tri-bay.stl](cartridge-tri-bay.stl) · [cartridge-tri-bay.step](cartridge-tri-bay.step).
- [cartridge-long-parts.stl](cartridge-long-parts.stl) · [cartridge-long-parts.step](cartridge-long-parts.step).
- Generation produces [source/export identities](exports.json), [common mesh/kernel checks](validation.json)
  and [family manufacturing measurements](family-validation.json).

From the repository root:

    python tools/fabrication.py generate --family industrial-deskware --variant cartridge-station --output build/generated

Import STL as millimetres. Print each supplied part on its exported Z=0 base,
with +Z upward. Review the actual slice with the intended 0.6 mm nozzle profile.
No physical print, fit or load rating is claimed. See the [family notes](../)
for material assumptions, inspection requirements and qualification limits.
