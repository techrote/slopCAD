# Measurement and assembly fixtures

Four distinct workshop mechanisms: an open square nest, a frame-only micrometer
cradle, a screw-locked sliding PCB cradle, and a ribbed right-angle glue fixture.
The separate fit-and-window set qualifies real locating feet, hardware pockets
and a gabled wall section. It is a coupon set, not a fifth product.

**Experimental / Draft / HOLD. These are unprinted designs.** A passing receipt
establishes the recorded digital checks; it does not establish physical fit,
metrology, clamp force, electrical safety, ESD performance or a load rating.

| Product | Distinct purpose and mechanism | Unique printable meshes / assembled quantity |
| --- | --- | --- |
| [Square fork nest](square-fork-nest/) | Horizontal stock/blade storage with independent contact heights, three locating feet and open access windows | 3 / 4 |
| [Micrometer frame cradle](micrometer-frame-cradle/) | Three removable frame-only rests surrounding an open measuring region | 2 / 4 |
| [PCB slide cradle](pcb-slide-cradle/) | Two rail-guided carriages with captive metal nuts, separate bolted edge rests and underside component clearance | 3 / 7 |
| [Corner clamp fixture](corner-clamp-fixture/) | Braced reference fences, separate external-clamp access, corner relief and glue escape channels | 1 / 1 |
| [Fit and window coupons](fit-and-window-coupons/) | Four foot/socket fits, vertical hardware gauge, actual crown-down side-clamp section with mating rail, and diagonal access-port section | 6 / 6 |

## Source, coordinates and generation

Edit `model.py` and the selected `params.json`. Units are millimetres; X/Y form
the bed and +Z is print-up. Every exported mesh is one connected positive solid
on Z=0. STEP exports retain exact solids. All pieces use the exported orientation;
the PCB carriage deliberately prints crown-down and is inverted for assembly.

```sh
python tools/fabrication2.py generate --family measurement-assembly-fixtures
python tools/fabrication2.py generate --family measurement-assembly-fixtures --variant pcb-slide-cradle --output build/rebuild
python tools/parameter_trials2.py --family measurement-assembly-fixtures
python tools/render_fabrication2.py --family measurement-assembly-fixtures
```

Use the repository's pinned fabrication dependencies. The shared exporter binds
source and mesh hashes, reimports STEP, checks the CAD kernel and independently
checks STL topology. `verification.py` reads exported files without calling the
CAD builder. It measures actual openings, floors, named wall chords and finite
sections, including all horizontal exposed faces. The complete cutter unions and
exterior boundaries are included in those surfaces. Open notches need their
named probes; a finite sampling scheme is not a global minimum-thickness proof.

## Assembly and manufacturing standard

Repeated components carry explicit quantities and rigid `assembly_poses` in
`exports.json`: rotate X, then Y, then Z about the exported origin; translate
afterwards. Independent STEP checks apply those same poses. Every gravity seat
requires zero gap, positive horizontal contact, no solid penetration, a positive
downward-stop witness and a lifted negative. A floating component cannot pass
merely because it is collision-free.

The evaluation baseline is a 0.6 mm nozzle, 0.24 mm layers and 0.66 mm nominal
line width. Actual slicing and the owner's calibrated profile remain separate
evidence. Structural floors are 5.4–6 mm; socket floors retain 2.4 mm; ordinary
guards are 4–6 mm. PCB captive-nut backwalls are a deliberately checked 2.5 mm
local feature. The actual top/bottom feature threshold remains 1.3 mm. Hex-bit
pocket AF values and handle torque assumptions do not apply to this family.

Print the relevant coupons in the intended material first. Inspect first-layer
expansion, all socket bottoms, the locating-foot ramps, the carriage guide/nut
transitions and the gabled access roofs. Do not invert bases to seek a particular
plate finish: this would put broad horizontal cavities above the bed. Optional
surface pads alter instrument support heights and must be included in the fit
model. No adhesive or soft pad is included in the qualified geometry.

The PCB carriage and its actual-interface coupon require special support
attention. The evaluation profile generates removable local supports at their
horizontal hardware pockets. **Allow support from the model as well as from the
bed**; a build-plate-only restriction can miss the internal channel supports.
Remove it before inserting nuts or fitting rails. The separate vertical hardware
gauge cannot establish horizontal roof quality. The part metadata records this
`support_policy` explicitly for the catalogue and inventory.

## Parameter qualification and physical checks

Two safe trials change the square's instrument/support envelope and the PCB's
length, width, component depth and fastener length. Two intended rejections
exercise underside collision and closely spaced clamp windows. They are specific
combinations, not a certification of every possible setting or extra products.

Replace every instrument, board and hardware envelope with measured dimensions.
The individual READMEs provide the measurement checklist and assembly sequence.
Check the real contact patches, removal path, loaded tipping tendency, and the
absence of pressure on measuring surfaces before putting a valuable instrument
in a printed fixture. The empty-solid stability screen cannot establish loaded
stability or account for a particular infill pattern.

Actual STL previews and assembly views are generated by the shared renderer.
They show the model geometry, not manufactured parts. The authoritative digital
results are each variant's `validation.json`, `family-validation.json` and the
separate slicer/review receipts, all bound to the exact exported files.

## Final candidate evidence

The completed digital and actual-slicer review is recorded in [manufacturing-review.md](manufacturing-review.md), with per-part identities and measured results in [manufacturing-review.json](manufacturing-review.json). The full PCB carriage and its actual-interface section retain explicit local supports from model and bed; physical support removal and fitting remain to be tested.
