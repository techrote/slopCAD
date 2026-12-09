# Bench Service Systems

Four parametric workshop products for sorting, dispensing, cable organisation
and abrasive storage. The common visual language comes from broad feet,
faceted edges, structural ribs and visible mechanical interfaces. The parts
are separate CadQuery solids with editable dimensions, reproducible STL/STEP
exports and independent checks of their final exported geometry.

**Status: unprinted engineering candidates.** Hosted geometry, actual slicing
and physical testing are separate gates. A candidate without its matching
passing receipts is not a qualified export. See [design history](design-history.md)
for the measured rejected candidates and subsequent corrections.

## Products

| Product | Useful function | Default working configuration |
| --- | --- | --- |
| [Pour-sort pan](pour-sort-pan/README.md) | Sort loose fasteners in a broad basin, then pour through a real open throat | 180 mm nominal basin body width, 172.8 mm clear interior; 24 mm throat; 28 mm rear wall; sloping floor |
| [Spool payout cradle](spool-payout-cradle/README.md) | Manual wire or solder payout on a removable flat-bottom axle with gravity keepers | 72 mm spool diameter, 46 mm width and 16 mm minimum hub; 114 × 98 mm foot |
| [Cable loom stand](cable-loom-stand/README.md) | Drape light test leads in open-loading rounded channels on a removable trussed comb | Six jacket envelopes of 4/4/6/6/8/8 mm; 178 × 96 mm foot; approximately 106 mm assembled height |
| [Abrasive-sheet folio](abrasive-sheet-folio/README.md) | Separate dry cut sheets by grade with removable smooth leaves and accessible upper edges | Four 8 mm-thick stacks of 115 × 140 mm sheets; five leaves; 42 mm exposed sheet edge |

The [interface coupons](interface-coupons/README.md),
[axle fit section](axle-fit-coupon/README.md) and
[pour throat section](pour-section/README.md) are manufacturing witnesses,
not additional products. Repeated keeper and separator quantities also do
not increase the product count.

## Source and dimensional convention

[model.py](model.py) contains the common construction helpers and seven named
builds. Each variant has an explicit `params.json`. [validate.py](validate.py)
loads the exported STL and STEP independently, measures functional sections
and applies the exact declared assembly poses. All dimensions are millimetres.
X is width, +Y rear and +Z print-up. Every exported part starts at Z=0 and is
one connected solid. Rotate X, then Y, then Z about the exported origin before
applying a metadata assembly translation. Assembly poses are presentation
and fit-check instructions, not alternative print orientations.

From the repository root, with the pinned fabrication dependencies installed:

```bash
python tools/fabrication2.py generate --family bench-service-systems --output build/regenerated
python tools/fabrication2.py validate --family bench-service-systems --output build/regenerated
python tools/parameter_trials2.py --family bench-service-systems
```

Omit `--output` only when intentionally regenerating the canonical variant
directories. Generated `exports.json`, `validation.json` and
`family-validation.json` bind source and mesh hashes to the measured results.
The corresponding per-part `*-sections.svg` files are sections of the actual
exported meshes. The delivery catalogue renders those meshes, including the
declared repeated parts in their assembly positions.

## Manufacturing assumptions

The reference process uses a 0.6 mm nozzle. The evaluation slicer uses 0.24 mm
layers and a nominal 0.66 mm extrusion width; those values are an assessment
profile, not a universal printer prescription. Print the broad bases down,
the comb and folio leaves on their flat faces, the octagonal axle on its flat
side and the keepers flat. Consult each variant for orientation, quantities
and removal access. Use the same material and process for a coupon and its
associated production interface.

The pour pan admits at least 3.2 mm walls and uses a 4.8 mm floor at its thinnest
front region. The spool cradle uses 7 mm towers and a 10 mm AF default axle;
its retainers are 3.2 mm thick. The cable comb is 8 mm thick with a measured
5 mm minimum structural web between its voids and channels. The folio uses
3.2 mm leaves, 6 mm socket floors and at least 3.2 mm measured socket material.
Its two exterior foot ledges are measured separately on both their top and
bed faces against the 1.3 mm intended-face feature requirement; the default
projection is 1.6 mm. These are deliberately different structural and surface
requirements, not a transfer of hex-bit pocket rules to unrelated products.

All interfaces slide vertically into open seats. The independent checks
require positive horizontal bearing area, zero seating gap, negligible
intersection, a penetrating downward stop probe and a lifted no-contact
negative. Contact-patch hulls also check the supported part's centre of mass.
Exact virtual spool, cable and sheet envelopes test the configured clearances;
they do not supply measurements of a particular purchased item.

Common validation checks kernel validity, triangle defects, manifoldness,
watertight positive volume, component counts, dimensions and STEP roundtrip.
Family checks inspect actual sections, floor rays, exposed faces, slot walls,
assembly contact and finite insertion paths. They do not constitute a global
minimum-normal-thickness proof. Actual slicing and targeted deposited-layer
plots are distinct evidence; a total labelled “Bridge infill” can include
internal top-solid transitions and is not automatically an open-air span.

## Fit and loading qualification

Measure the actual objects before changing parameters. Print and inspect the
small coupons first, assemble without force and check tool access. For the
folio and comb, select clearance from the complete keyed-profile coupons;
the clearance is a normal offset on every side, not a diameter increment.

The spool assessment explicitly assumes a 250 g reel, a 0.75 N hand pull,
100 g printed assembly mass and 1200 MPa elastic modulus. The cable assessment
assumes six 40 g cables, a 0.5 N pull, 120 g printed mass and a 15 mm tail offset.
The folio assessment names 100 g per grade stack; the pan names 400 g contents.
These are illustrative scenarios, not measured material properties, hidden
ballast, strength ratings or proof against tipping during use. Reweigh and
reassess the printed assembly and the actual contents. Long-term creep,
layer adhesion, friction, impact and printed fit require physical trials.

Do not use the cradle for powered payout, hot tooling or heavy filament
reels. The cable stand is storage, not a clamp or strain relief. The folio
stores dry cut abrasive sheets upright and is not a carrying case.

## Parameter witnesses

[parameter-trials.json](parameter-trials.json) specifies two safe changes:
a smaller spool/axle configuration and larger sheets with thicker stacks.
Both run the full exporter, common checks and family measurements. Three
intentional rejections exercise a weak pour wall, crowded cable channels and
an actual 0.6 mm exterior folio foot ledge. The last setting is allowed through
source construction so that the exported-face measurement itself must reject
it. These finite witnesses qualify the named alternatives, not every possible
combination of parameters.
