# Precision Instrument Nests

Four practical horizontal-storage products for rulers, calipers and marking tools. The family uses broad faceted rims, open hand recesses, raised instrument contacts and removable parts where adjustment or cleaning benefits the user.

**Experimental / Draft / HOLD. Physical printing and instrument fit are untested.** Every numeric instrument envelope below is an editable design assumption, not a measurement of a particular manufacturer.

| Product | What makes it useful | Supplied body / assembly envelope |
| --- | --- | --- |
| [Ruler Bridge 300](ruler-bridge-300/) | A long-rule tray split into two ordinary-bed prints, short-rule landing, accessory wells, lift-out long-rule saddles and top-inserted alignment key | 327 × 96 × 15 mm assembled; each half 163.5 × 96 × 15 mm |
| [Caliper Sled 150](caliper-sled-150/) | A wide jaw/slider relief bay, five selectable support seats and opposed hand recesses | 261.8 × 88.8 × 24 mm |
| [Brass & Ruler Caddy](brass-ruler-caddy/) | Small-caliper bay, raised 150-class ruler lane, separate scribe trough and lift-out sorting cup | Body 220 × 116 × 18 mm; cup rim reaches 21.5 mm assembled |
| [Marking Flightdeck](marking-flightdeck/) | Five distinct shaft-size grooves on two crossbars; tips hang over open protected wells | 236 × 132 × 24 mm |
| [Support-fit coupon](fit-coupon/) | Four real locating sockets and the actual sloped-crown saddle, rather than an unrelated hole gauge | Coupon body 114 × 42 × 12 mm |

These are four products, not five: the fit coupon is qualification tooling. Each product has a different storage mechanism and use case; the small-caliper caddy is not a scaled caliper sled.

## Editable source and exports

The authoritative editable model is [model.py](model.py) plus each product's [params.json](ruler-bridge-300/params.json). Every required printed part has a separate STL and STEP. A quantity of two means print the same saddle twice; there are no disconnected bodies hidden in a single printable part.

From the repository root:

```bash
python -m pip install -r requirements-fabrication.txt
python tools/fabrication.py generate --family precision-instrument-nests --output build/precision
python tools/fabrication.py validate --family precision-instrument-nests --output build/precision
```

To regenerate one product, add for example `--variant caliper-sled-150`. Omit `--output` only when deliberately updating the committed new-family exports. Historical projects are never touched.

[verification.py](verification.py) independently reads the emitted STL and STEP. It measures selected actual material chords, residual floors, projected openings, socket/insert profiles, and multiple horizontal sections; it checks imported-solid assembly interference and vertical removal. Each successful generation also produces an actual-mesh [cross-section sheet](ruler-bridge-300/cross-sections.svg). The consolidated programme catalogue provides additional actual-geometry views.

## Gravity seating and contact evidence

A later exact STEP review found that zero interference alone had admitted floating assembly poses: the declared saddle position had a measured minimum gap of 0.176777 mm and the seam key had a 0.15 mm gap. [The retained contact witness](rejected-floating-assembly-witness.json) records the original exported-solid checks.

Locating feet now use the full 1.6 mm socket depth and rest on the closed socket floors. The intended instrument contact planes remain 8.8 mm or 11.6 mm; lateral fit is unchanged. The old seat_z_clearance control is removed and explicitly rejected if supplied. The seam key also rests on its actual floor; key_z_clearance describes its top recess beneath the rim, not an air gap underneath it.

Assembly validation now requires a horizontal bearing patch over at least 99.9% of the planar foot area, zero penetration at the seated position and positive penetration when moved 0.05 mm downward. A deliberately lifted pose must fail the contact gate even though it has zero interference. These are exact geometry checks, not a printed load rating.

## Instrument measurement authority

A nominal “150 mm caliper” describes measuring capacity, not body size. A nominal “300 mm rule” need not be 300 mm overall. Measure the whole stored instrument, not only its graduated scale.

For each instrument record:

- Overall stored length, including depth rod, ends, caps and any protrusion.
- Maximum width and thickness in its intended stored pose.
- Which rigid beam/body areas may contact two flat supports without loading a jaw, slider, scale edge or delicate finish.
- The greatest downward projection of jaws/slider beneath that safe contact plane.
- Slider and jaw keep-clear zones, actual support locations, and finger access.
- Any liner thickness, instrument mass and intended accessory load.

Caliper layouts include explicit `clearance_witness` boxes in their parameter files. Those boxes are assumptions for checking the chosen storage layout, not substitute instrument models. Update them with the actual keep-clear envelope when changing a layout. A clearance witness passing does not prove a particular caliper fits.

## Manufacturing principles

All parts are supplied **base down, Z=0**, in millimetres. Do not invert a tray: its blind floors become broad roofs. The repository's effect-plate bit-stand orientation is family-specific. An effect plate may texture the underside of these trays in their normal orientation.

The tray floor is 3.6 mm; locating-seat cuts leave 2.0 mm. Nominal external walls are 4.0 or 4.4 mm, with a 0.8 mm top bevel. The small-parts cup has 2.8 mm walls and floor. These dimensions suit the separate functions of this family; the bit-family 7.0 mm AF pocket rule does not apply.

Removable saddles expand from the keyed foot through a ruled slope of 45° or less from vertical, avoiding unsupported horizontal shoulders. Saddles are free lifting, without clips, spring preload or friction clamps. They support nonmoving body/beam surfaces only. The ruler bridge uses two integral raised short-rule rests so the thin rule can be reached from its hand recess.

For the 0.6 mm nozzle, 0.24 mm layers and roughly 0.66 mm line width are starting evaluation settings. Inspect the actual slicer first layers, ramps, narrow socket floors and the groove surfaces. A geometry receipt is not a slice result. Add nonabrasive contact pads only after allowing for their thickness in the contact height; a pad is not included in the CAD or printable parts.

## Qualification and limits

Each variant's `exports.json` records source hashes, exact export settings, parameters and part identities; `validation.json` records shared solid/mesh/STEP checks; `family-validation.json` records the instrument-storage checks. Read the status in those actual receipts. An absent receipt, a stale source hash or a previous geometry version is not a pass.

Finite mesh sections and ray probes are described as sampled checks, not a global mathematical minimum-wall proof. Default load screens assume full solid plastic at 1.2 g/cm³ and explicitly listed point loads on a level desk. They do not qualify actual infill, grip forces, impact, creep or sliding. The split bridge is desk-supported alignment, not a carrying tray. These are storage accessories, never calibrated measuring fixtures or safety-critical supports.
