# Logitech G602 Cradle R03 — reduced base, large root fillet

**Owner-printed and approved on 2026-12-31: R03 is the accepted design.**

[Download exact printable STL](Logitech-G602-Cradle-R03-actual.stl) · [Numerical validation](G602-Cradle-R03-actual.json).

The original digital checks below were recorded before physical printing; the owner has since confirmed the printed R03 fit is good. No controlled tip test or individual physical dimension measurements are claimed.

R03 preserves the exact R02 actual-mesh swept pocket, nominal 1 mm floor,
12° lean, 72 mm plunge depth, 2.85 mm outer offset, 0.95 mm clearance and
1.8 mm lip lead-in, with the same finger/sensor relief. The footprint is
reduced from 102 × 82 mm to 96 × 77 mm, with a flat bottom. The former
raised edge rim is removed. A broad circular root blend merges the outer
wall into the top face of the plate; its radius is capped at 12 mm and
narrows locally to stay within the smaller footprint. It uses a
quarter-circle reach profile rather than a straight taper, with no changes
to the pocket subtraction.

- Final STL: 169,546 triangles, 1 region, 0 boundary/nonmanifold edges; 52.978 cm³ mesh volume (~65.7 g solid PLA).
- Floor ray minimum 1.004 mm over 55 measurements.
- Exact source sample: 334,144 triangles, 83.57 × 134.93 × 44.38 mm, no scaling.
- 3,951,850 source-surface field checks at six straight-insertion shifts; zero intrusions; minimum field 0.987 mm.
- Independent final-STL point-in-solid checks: 367,260 sampled points, zero intrusions.
- Base contact hull 5754.9 mm² vs R02 6514.7 mm². Source surface-centroid projection margin 34.91 mm vs R02 37.44 mm. Stand volume-centroid margin 37.05 mm. These are support-footprint geometric proxies, not physical mouse weights, stability measurements or tip-test certifications.

## Reproduction

This source-only package deliberately excludes the privately supplied mouse
mesh. Use the existing decoded `Logitech-G602-mm.stl` (SHA-256
`0843edefc5193b0ea89991575962a42ff8a63082a6d31508f9abde2a987a4cab`). Python 3, numpy, scipy, VTK and Pillow:
```
python build.py Logitech-G602-mm.stl
python qualify_render.py Logitech-G602-mm.stl
python qualify_stability.py Logitech-G602-mm.stl
```

Optional `--prior R02.stl` on the final command adds a previous-base
comparison. The builder creates a watertight STL by extracting an implicit
field at 0.34 mm resolution, preserving topology during decimation and
checking the reimport. It is not an analytic STEP. The fillet radius cap
is a geometric design parameter, not a claim that every point of the
variable-radius surface is exactly 12 mm.

Print base-flat, cavity up. Keep fit surfaces smooth and inspect slicer
overhangs. Actual fit, stability and support requirements must still be
confirmed physically; do not force the mouse into the cradle.
