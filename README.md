# slopCAD

Practical CAD experiments and 3D-printable workshop parts, including parametric sources and versioned printable meshes.

## Projects

| Family | Description | Latest/example model |
| --- | --- | --- |
| [Hex bit stands](projects/hex-bit-stand/) | 1/4-inch hex-bit storage; v1–v20 iteration history | [v20, 271 pockets](projects/hex-bit-stand/v20-continuous-web-271/) |
| [Hex handles](projects/hex-handles/) | Compact, angular, five-rib 1/4-inch hex-shaft handles | [v1, 32 mm](projects/hex-handles/v1-32mm-five-rib/) |
| [Fan guards](projects/fan-guards/) | Fan grilles and airflow-oriented patterns | [SweepHex XL family, 60–140 mm](projects/fan-guards/) |
| [Workshop tool docks](projects/workshop-tool-docks/) | Keyed bit modules, multi-angle access, corner storage and drill indexing | [Keyed cassette](projects/workshop-tool-docks/keyed-bit-cassette/) |
| [Precision instrument nests](projects/precision-instrument-nests/) | Horizontal ruler, caliper and marking-tool storage with measured fit parameters | [Ruler bridge 300](projects/precision-instrument-nests/ruler-bridge-300/) |
| [Industrial deskware](projects/industrial-deskware/) | Structural reactor forms, splayed tool tubes, service trays and keyed cartridges | [Outrigger dock](projects/industrial-deskware/outrigger-tool-dock/) |

**[Browse the full project index](projects/README.md)** for the canonical `projects/` layout. Individual family READMEs link every historical version, source file, and printable model.

## Design and printing documentation

- [Current minimum-feature and printing rules](docs/printing.md)
- [Hex bit stand design history](docs/hex-bit-stand-design-history.md)
- [Hex handle design history](docs/hex-handles-design-history.md)
- [Hex handle printing and installation](docs/hex-handles-printing.md)
- [Contributor and CAD agent guidance](AGENTS.md)
- [Industrial fabrication standard and qualification scope](docs/industrial-fabrication-standard.md)

## Industrial Fabrication Renaissance

The three new families contain **twelve distinct practical products**, plus a
clean-surface alternative and manufacturing coupons. Each variant has editable
CadQuery source/JSON parameters, separate printable STL and STEP parts, print
orientation, a measurement checklist and geometry receipts. New designs remain
**Experimental / Draft / HOLD; unprinted**. A geometry pass is not a physical fit
or strength result.

Use Python 3.12 and install `requirements-fabrication.txt` in a virtual environment.
For example, from the repository root:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-fabrication.txt
.venv/bin/python tools/fabrication.py generate --family workshop-tool-docks --variant keyed-bit-cassette --output build/regenerated
.venv/bin/python tools/check_fabrication_history.py
```

On Windows, use `.venv\Scripts\python.exe` in place of `.venv/bin/python`.
Omit `--output` only when deliberately regenerating the new variant's committed
exports. Its previous experimental export files and receipts will be replaced.

The **Industrial fabrication qualification** workflow regenerates the three
families, validates actual solids and meshes, runs PrusaSlicer with the archived
0.6 mm evaluation profile, and produces a visual PDF/HTML catalogue, mesh
cross-sections, layer-path images and a complete printable collection ZIP.
Generated previews and ZIPs are workflow artifacts outside Git. Download the
artifact from the successful run linked in the Draft PR. The evaluation G-code
has no verified machine startup routine and is provided only as analysis evidence.

## Repository convention

Use `projects/<family>/<variant>/` for distinct models and their source/mesh files; family indexes live at `projects/<family>/README.md`. The prior singular `project/` tree has been consolidated under `projects/` without removing historical CAD. Actual photos of produced parts are preferred as project cover imagery; renders may be included as supplementary design references.

## Industrial Fabrication Renaissance II

Twelve additional parametric workshop products, developed as a separate Draft / HOLD collection. The first collection and historical files remain unchanged.

- [Tool access systems](projects/tool-access-systems/): socket cassette, open plier rack, side-entry L-key dock and protective rotary-cutter vault.
- [Measurement and assembly fixtures](projects/measurement-assembly-fixtures/): square nest, micrometer cradle, sliding PCB inspection cradle and corner assembly fixture.
- [Bench service systems](projects/bench-service-systems/): controlled-pour sorting pan, manual spool cradle, cable loom and abrasive-sheet folio.

[Collection II conventions and reproduction](docs/industrial-fabrication-002-standard.md) · [Collection II product index](docs/industrial-fabrication-collection-002.json)

Regenerate a second-collection variant with the dedicated entry point:

```sh
.venv/bin/python tools/fabrication2.py generate --family tool-access-systems --variant rotary-cutter-vault --output build/regenerated-002
.venv/bin/python tools/fabrication2.py validate --family tool-access-systems --variant rotary-cutter-vault --output build/regenerated-002
.venv/bin/python tools/check_fabrication_history2.py
```

The second workflow runs actual base and automatic-support slices for every
exported part, checks the complete collection, and publishes qualified STL/STEP
files and receipts to this Draft branch. Some hardware interfaces deliberately
use removable local supports; follow each variant's instructions and print its
matching coupon. The evaluation G-code is evidence for analysis, not a verified
machine program. See the [collection qualification receipt](docs/evidence/industrial-fabrication-002/qualification.json)
for the exact generating source and per-part identities.

The [completed Collection II engineering review](docs/evidence/industrial-fabrication-002/parent-review.md)
records the assembled dimensions, retained design corrections, supported
interfaces, physical-fit checklist and verified catalogue/archive downloads.

## Industrial Fabrication Renaissance III

Twelve additional mechanisms extend the library into tool handling, manual
layout and finishing. All remain Experimental / Draft / HOLD and unprinted.

- [Tool handling systems](projects/tool-handling-systems/): graduated spanner gallery, T-handle suspension dock, rotating collet carousel and indexed file guard.
- [Layout assist fixtures](projects/layout-assist-fixtures/): centre-finding square, beam-compass heads, twin V-saddles and depth-collar setting station.
- [Finishing bench systems](projects/finishing-bench-systems/): wedge-lock sanding shoe, gated parts hopper, indexed panel easel and ribbed bench scoop.

[Collection III conventions and reproduction](docs/industrial-fabrication-003-standard.md) · [Collection III product index](docs/industrial-fabrication-collection-003.json)

Use Python 3.12 and install `requirements-fabrication3.txt`, which resolves the
earlier compatible dependency ranges without changing previous requirements.

```sh
.venv/bin/python tools/fabrication3.py generate --family tool-handling-systems --variant graduated-spanner-gallery --output build/regenerated-003
.venv/bin/python tools/fabrication3.py validate --family tool-handling-systems --variant graduated-spanner-gallery --output build/regenerated-003
.venv/bin/python tools/check_fabrication_history3.py
```

The third workflow checks exact solids and independent exported meshes, directed
contact/stop witnesses, parameter changes, actual base and automatic-support
slices, and source-bound critical-layer evidence. Its catalogue distinguishes
empty printed-component envelopes from real tools, workpieces and hardware.
Print the relevant fit coupons before full assemblies. Both earlier collections
and their historical receipts retain their identities.

The [completed Collection III engineering review](docs/evidence/industrial-fabrication-003/parent-review.md)
records the retained design corrections, physical-fit priorities, successful
hosted qualification and verified catalogue/archive identities. The
[delivery audit](docs/evidence/industrial-fabrication-003/delivery-review.json)
binds the twelve product kits to their published sources and printable models.
