# Finishing Bench Systems — Collection III

Four new workshop products, supported by four representative coupon sets. These are actual editable CadQuery solids with STL and STEP exports, not illustrative concepts. Every retained component is **Experimental / Draft / HOLD: unprinted**. Contact geometry, finite clearance paths and generic slicer receipts are useful engineering evidence; they do not certify fit, friction, flow, service loads or material durability.

| Product | Functional distinction | Exported component types |
|---|---|---:|
| [Ribbed bench scoop](ribbed-bench-scoop/README.md) | Low blunt mouth, flat floor, ribbed bowl, accessible integral handle; no raised catch boss inside the basin | 1 |
| [Wedge-lock sanding shoe](wedge-lock-sanding-shoe/README.md) | Replaceable wraparound abrasive, paired removable tapered clamps, substantial exposed grip heads | 2, including two identical wedges |
| [Gated parts hopper](gated-parts-hopper/README.md) | Inclined reservoir with a genuinely movable front gate, positive bottom stop, gabled underside and removable receiver tray | 3 |
| [Indexed panel easel](indexed-panel-easel/README.md) | Same four parts provide 20°, 45° and 70° positions, with blind seated slots and a real panel toe | 4 |

The coherent visual language is structural: broad facets, deep ribs, strong bands and visible mechanical joints. The scoop ribs and easel frame carry useful geometry; no shallow decals count as features or products. The family does not reuse the earlier pans, folios, spool cradles, cable stands, reactor containers or tool cartridges.

## Source, units and manufacturing convention

`model.py` is the editable design source. Each product or coupon directory contains the complete dimensional input in `params.json`. `verify.py` reads the **final exported STL and STEP**, with no builder import, and writes explicit functional checks and per-part cross-section SVGs. `parameter-trials.json` names meaningful parameter changes and intended unsafe-setting failures. Shared generation code is in `tools/fabrication3.py`, with dependency versions pinned in `requirements-fabrication3.txt`.

Units are millimetres. X is width; +Y is rear; +Z is print-up. Every individual export is one positive connected solid at Z=0. **Print each part as exported**, separately. Assembly poses rotate about the exported origin around X, then Y, then Z, then translate; these are recorded in `exports.json`. Quantities and all physical instances are explicit. STL is binary with 0.01 mm absolute linear deflection and 0.08 rad angular deflection; STEP preserves exact kernel surfaces.

The starting nozzle is 0.6 mm with 0.24 mm layers. Use the generic profile only for comparative slicing. Confirm actual printer/material, first layer, bed adhesion, dimensional compensation and extrusion before printing. PLA-class and PETG-class materials are candidates for cool indoor bench work; their different friction, stiffness and creep require the coupons and physical tests. No strength value is inferred from a polymer name. Exposed top/bottom functional lands remain at least 1.3 mm; structural regions use substantially larger limits: scoop walls 4.2 mm minimum, sole floors 7.2 mm minimum, hopper foot 4.8 mm minimum, and easel base/plate 6 mm minimum.

The retained geometry is intended to print without supports. Automatic-support probe results and bridge-role paths must be reviewed before accepting that orientation. Internal solid-infill bridge roles are not automatically unsupported exterior bridges. Analysis G-code lacks a verified machine startup routine and is **not print-ready machine code**.

## Reproduction

From the repository root, using the pinned environment:

```sh
python -m venv .venv3
.venv3/bin/python -m pip install -r requirements-fabrication3.txt
.venv3/bin/python tools/fabrication3.py generate --family finishing-bench-systems
.venv3/bin/python tools/parameter_trials3.py --family finishing-bench-systems
.venv3/bin/python tools/render_fabrication3.py --family finishing-bench-systems
.venv3/bin/python tools/slice_fabrication3.py --family finishing-bench-systems --support-probe --slicer /absolute/path/to/prusa-slicer
.venv3/bin/python tools/review_fabrication3.py --family finishing-bench-systems
.venv3/bin/python projects/finishing-bench-systems/scripts/review.py
```

Use `--variant` to generate one model; use an isolated `--output` for exploratory outputs. Run the full family for final slice summaries. Do not overwrite historical projects. The print settings, command, hashes and slicer version live in the actual slicing receipts under `build/industrial-fabrication-003/`.

## Evidence and limitations

Common validation checks kernel validity/self-interference, one solid, positive volume, independent watertight/manifold STL topology, degenerate/duplicate faces, mesh self-intersections, bounds, STEP round trip and print-bed footprint. Family validation measures actual lip/floor/cheek widths, complete gate and wedge interfaces, actual receiver pockets, root/back/toe contact and finite insertion/removal states. Positive directional stops are paired with released no-contact negatives. The easel checks **all three declared angle poses**, not one convenient configuration.

Measurements are finite and scoped. They are not a proof of minimum normal thickness on every surface. A clearance path does not prove gravity flow, wedge grip, human ergonomics or retention under vibration. Empty and assumed-load centre-of-mass checks concern a rigid level desk and a declared density model; they do not prove resistance to a hand pushing, sliding, impact, creep or layer separation.

Each product README lists its measurement checklist, assembly procedure, specific geometry and remaining physical work. [Design history](DESIGN-HISTORY.md) records the rejected or corrected candidates. All printed fit and loading remains a release gate for the owner.

## Final local qualification record

[The dated qualification review](qualification-review.md) records the exact frozen sources, 19 export entries, all 38 real slicer jobs, 12 parameter trials and the explicitly inspected images. All retained exports pass the common and family geometry gates. All 19 automatic-support probes generate zero support deposition with the recorded profile; all 19 estimated first-layer bead footprints have one connected component. These numerical results supplement the selected visual toolpath inspections and do not constitute a physical manufacturing qualification.

The four complete products estimate 105.68 g for the scoop, 130.20 g for the shoe and two wedges, 542.36 g for the hopper/gate/tray, and 395.72 g for the easel. These are actual PrusaSlicer 2.7.2 comparative estimates with the recorded 0.6 mm nozzle / 0.24 mm layer profile, not weighed parts. The hopper body alone is 496.29 g after a documented 25.06% reduction from the original support-enabled candidate. Its five source-bound development comparisons remain auditable in `development/` and the reproduced supplemental review.
