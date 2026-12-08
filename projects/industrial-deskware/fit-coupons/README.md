# Keyed fit coupons — complete asymmetric clearances

A 108 × 38 × 12 mm plate and reusable 24 × 24 mm plug test the cartridge station's
normal-offset fit, including the clipped rear-right corner. The plug is 18 mm
tall with its grip and has 0.5 mm bottom relief over the first 0.6 mm.

Viewed from above, +Y rear:

| Socket | Normal clearance per side |
| --- | ---: |
| Left, X=-34 mm | 0.2 mm |
| Centre, X=0 | 0.4 mm |
| Right, X=+34 mm | 0.6 mm |

These are per-side clearances along both straight and diagonal faces, not
total diametral allowances. Socket floor is 3.6 mm. Actual mesh
profile-to-profile distances appear in the family receipt.

Print both parts with the intended nozzle, material, line width and first-layer
settings. Insert without force, test withdrawal and record which fit moves
comfortably. Resolve elephant-foot intrusion before transferring the chosen
clearance to the full station. A sanded or heated plug no longer tests the
original dimensions.

The coupon supports fit exploration. It does not establish a snap fit, wear life
or whole-product success. Section previews:
[plate](keyed-fit-sockets-sections.svg) · [plug](keyed-fit-plug-sections.svg).

## Source, exports and inspection

- [Parameters](params.json) plus [shared editable CAD source](../model.py).
- [keyed-fit-sockets.stl](keyed-fit-sockets.stl) · [keyed-fit-sockets.step](keyed-fit-sockets.step).
- [keyed-fit-plug.stl](keyed-fit-plug.stl) · [keyed-fit-plug.step](keyed-fit-plug.step).
- Generation produces [source/export identities](exports.json), [common mesh/kernel checks](validation.json)
  and [family manufacturing measurements](family-validation.json).

From the repository root:

    python tools/fabrication.py generate --family industrial-deskware --variant fit-coupons --output build/generated

Import STL as millimetres. Print each supplied part on its exported Z=0 base,
with +Z upward. Review the actual slice with the intended 0.6 mm nozzle profile.
No physical print, fit or load rating is claimed. See the [family notes](../)
for material assumptions, inspection requirements and qualification limits.
