# Tool-dock fit and ligament coupons

Six printable coupon parts separate pocket fit, angular access, dense first-layer behaviour, effect-plate orientation, keyed mating and round-shank clearance. They are qualification aids and are not counted as an additional product family or a physical pass.

Use [params.json](params.json) with [../model.py](../model.py):

    python tools/fabrication.py generate --family workshop-tool-docks --variant fit-coupons

| Part | Experiment |
| --- | --- |
| [hex-fit-ladder.stl](hex-fit-ladder.stl) / [STEP](hex-fit-ladder.step) | Five AF sizes: 6.8, 6.9, **7.0**, 7.1, 7.2 mm. Front row vertical, rear row 20°. Sizes increase left to right. |
| [dense-ligament-coupon.stl](dense-ligament-coupon.stl) / [STEP](dense-ligament-coupon.step) | Nine pockets at the cassette's production 9.9 mm staggered pitch, 7.0 mm AF, 8.2 mm mouth and matching floor/exit. |
| [dense-ligament-coupon-face-down.stl](dense-ligament-coupon-face-down.stl) / [STEP](dense-ligament-coupon-face-down.step) | Same geometry, already rotated so the broad opening face lies at Z=0 for an effect plate. |
| [key-fit-male.stl](key-fit-male.stl) / [STEP](key-fit-male.step) | 6 × 2 mm alignment key on a grip pad. |
| [key-fit-receiver.stl](key-fit-receiver.stl) / [STEP](key-fit-receiver.step) | Three sockets: 0.20 / **0.35** / 0.50 mm per-side clearance, left to right. |
| [drill-fit-ladder.stl](drill-fit-ladder.stl) / [STEP](drill-fit-ladder.step) | Nominal 2 / 3 / 6 / 10 mm shanks left to right; +0.4 / **+0.6** / +0.8 mm diametral allowance front to rear. |

Every part has its own connected solid STL and STEP. The common [export manifest](exports.json), [geometry validation](validation.json) and [family validation](family-validation.json) cover the actual files. The validator also compares the upright and face-down dense meshes after the declared rigid rotation and checks the real key/receiver clearances.

## Suggested sequence

1. Print the hex fit ladder in the intended filament and orientation. Record insertion and withdrawal for each AF with actual bits, including a real tilted pull.
2. Print the dense coupon upright; inspect the actual narrow webs, triple junctions, shoulders and exits.
3. Print the face-down version on the chosen plate. Inspect first-layer continuity, elephant foot, seams and the visible finish. Its smaller exits point upwards.
4. Print the key and receiver. Test each socket without forcing; the central fit matches the production cassette.
5. Print the drill ladder and test actual measured plain shanks. Record which allowance works without looseness or binding.
6. Regenerate the relevant full product with any changed dimensions and rerun all geometry checks before a full print.

The simple alignment-key coupon has a 2 mm key depth and a 2 mm receiver floor because it evaluates fit under hand pressure only; these are not the production dock's structural floor or a retaining latch. The production dock itself uses a 3.6 mm floor and separately checked connector rims.

The 6.8–7.2 mm values are deliberate fit experiments around the established 7.0 mm reference. They do not silently change the production pocket. Likewise, changes to a coupon's pitch or nozzle do not qualify an unchanged production design. Record the final chosen parameter set, material, plate, nozzle, layer height, line width, extrusion compensation and actual measurements.

No slicer or physical print acceptance is inferred from a watertight coupon mesh. Follow the repository's 1.3 mm actual-solid face rule and inspect real toolpaths.
