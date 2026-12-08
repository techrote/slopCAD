# Inclined bore coupon — round fit and floor behaviour

A 42 × 66 × 34 mm coupon has three parallel bores at 24° from vertical, measuring
10.3, 10.5 and 10.7 mm **normal to their axes**. Sizes increase from negative Y
toward positive Y; all axes lean toward +X. Bores terminate at a 5.2 mm
horizontal floor, matching the dock's supported-floor construction.

This is a round tool-interface experiment, not a hex-bit coupon. Horizontal
mouths are ellipses; their long axis is not the functional circular diameter.
The validator inspects normal-axis sections and probes actual floor thickness.

Use the actual handle or gauge through its intended inserted length. Record
friction, deformation, surface roughness and seated depth. This block deliberately
has more surrounding material than the dock: use the
[literal dock section](../section-coupon/) for real tube-wall and buttress trials.

Print base-down. Internal supports would obstruct fit and are not intended.
Physical fit remains pending the intended machine/profile.
[Actual-STL sections](inclined-bore-coupon-sections.svg) accompany validation.

## Source, exports and inspection

- [Parameters](params.json) plus [shared editable CAD source](../model.py).
- [inclined-bore-coupon.stl](inclined-bore-coupon.stl) · [inclined-bore-coupon.step](inclined-bore-coupon.step).
- Generation produces [source/export identities](exports.json), [common mesh/kernel checks](validation.json)
  and [family manufacturing measurements](family-validation.json).

From the repository root:

    python tools/fabrication.py generate --family industrial-deskware --variant bore-coupon --output build/generated

Import STL as millimetres. Print each supplied part on its exported Z=0 base,
with +Z upward. Review the actual slice with the intended 0.6 mm nozzle profile.
No physical print, fit or load rating is claimed. See the [family notes](../)
for material assumptions, inspection requirements and qualification limits.
