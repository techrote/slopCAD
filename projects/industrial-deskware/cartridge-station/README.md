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
A 0.6 mm label recess leaves 2.6 mm nominal local wall. Its flat usable area is
24 × 7 mm, starting at Z=16 mm. Above that area, a 1.2 mm rise closes the recess
gradually; the closure is 26.6° from vertical. The lift lip grows over a separate
45° transition. Label width, flat height, depth, lower height and closure rise
are exposed parameters. Guards retain at least 2.4 mm local wall and require
the closure rise to be at least twice its depth. Actual mesh sections and STEP
intersections qualify the export; these nominal dimensions alone do not.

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
actual STEP solids at seated and several lifted positions. It also requires
zero-gap contact at the declared receiver floor, exact positive-area overlap of
the opposing planar floor/base faces covering the whole cartridge base, and an
unloaded solid centre of mass projected inside that contact footprint. A
nonintersecting but floating assembly fails this gate. This establishes rigid
geometric seating and sampled withdrawal compatibility; physical sliding fit
and loaded stability still require printed trials.

## Manufacturing and load assessment

Print all three parts separately base-down at exported Z=0. Inspect receiver
scoops and mouth lead-ins, first-layer fit compensation, label recesses and
lift lips. No internal supports are intended. Assembly translations are in
exports.json; printable parts remain separated.

The actual PrusaSlicer 2.7.2 evaluation of the original abrupt label roof
generated 3106.776 mm of automatic-support toolpath per cartridge, localized
below the front label at Z≤22.84 mm. The lift lip produced no support paths.
The rising closure addresses that specific finding while preserving the flat
label area. Re-slice the revised export and inspect the closure at Z=23–24.2 mm
and the lip transition at Z=28–29.2 mm; an earlier mesh's slicing receipt does
not qualify this revision.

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
