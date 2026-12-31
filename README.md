# slopCAD

Practical CAD experiments and 3D-printable workshop parts, including parametric sources and versioned printable meshes.

## Projects

| Family | Description | Latest/example model |
| --- | --- | --- |
| [Hex bit stands](projects/hex-bit-stand/) | 1/4-inch hex-bit storage; v1–v20 iteration history | [v20, 271 pockets](projects/hex-bit-stand/v20-continuous-web-271/) |
| [Hex handles](projects/hex-handles/) | Compact, angular, five-rib 1/4-inch hex-shaft handles | [v1, 32 mm](projects/hex-handles/v1-32mm-five-rib/) |
| [Fan guards](projects/fan-guards/) | Fan grilles and airflow-oriented patterns | [SweepHex XL family, 60–140 mm](projects/fan-guards/) |
| [CYD enclosures](projects/cyd-enclosures/) | Two-part ESP32-2432S028R cases; owner-printed A, C and H2, plus newer fit candidates | [H5-R4 fit candidates](projects/cyd-enclosures/H5-R4-fit-revision/) |
| [FM-1 enclosure](projects/fm1-enclosure/) | M-VAVE FM-1 keyed two-piece STEP frame with M4 threads | [R07 source](projects/fm1-enclosure/R07/), [Slot](projects/fm1-enclosure/R07-Slot/), [Backplates](projects/fm1-enclosure/Backplates/) |
| [Mouse cradles](projects/mouse-cradles/) | Fitted vertical desktop mouse stands | [IE3 Park V3](projects/mouse-cradles/IE3-Park-V3/), [G602 R03](projects/mouse-cradles/G602-R03/) |

**[Browse the full project index](projects/README.md)** for the canonical `projects/` layout. Individual family READMEs link every historical version, source file, and printable model.

## Design and printing documentation

- [Current minimum-feature and printing rules](docs/printing.md)
- [Hex bit stand design history](docs/hex-bit-stand-design-history.md)
- [Hex handle design history](docs/hex-handles-design-history.md)
- [Hex handle printing and installation](docs/hex-handles-printing.md)
- [Contributor and CAD agent guidance](AGENTS.md)

## Repository convention

Use `projects/<family>/<variant>/` for distinct models and their source/mesh files; family indexes live at `projects/<family>/README.md`. The prior singular `project/` tree has been consolidated under `projects/` without removing historical CAD. Actual photos of produced parts are preferred as project cover imagery; renders may be included as supplementary design references.
