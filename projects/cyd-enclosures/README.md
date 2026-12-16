# CYD enclosures — printed development family

Two-part printable housings for the nominal 86 × 50 mm ESP32-2432S028R / CYD2USB board. Exposed touch surface and USB-C access. Historical A, C and H2 deliberately omit BOOT/RESET access; H5-R4 has provisional rear BOOT, RESET and RGB LED holes. Source dimensions are in millimetres.

## Owner-printed variants

| Variant | Design | Nominal body (mm, excl. hardware) | Fasteners | Owner evidence |
| --- | --- | --- | --- | --- |
| [A](A-compact-clamshell/) | Rounded deep front, shallow rear | 107 × 57 × 17.8 | 4 × M4 × 16, rear entry, blind plastic pilots | Board fits very nicely |
| [C](C-three-bolt/) | Three-point rounded enclosure | 92.8 × 71.4 × 18.4 | 3 × M4 × 18, front entry, rear-inserted hex nuts | Printed and tested; no detailed fit report supplied |
| [H2](H2-thick-wall/) | Screen-centred chamfered shroud, four PCB mounts, thick walls | 97.2 × 56.8 × 16.7 | 4 × M3 × 16, front entry, through pilots | Printed and tested; screen relief undersized, USB position needs correction, slimmer body desired |

Owner reports dated 12–13 December 2026. The exact printed historical STLs and their original OpenSCAD sources are retained without geometry changes. Source files for A and C also contain the original unselected alternative design modules; only A and C meshes are published here.

## Latest fit candidates

[H5-R4](H5-R4-fit-revision/) contains **H5-N4** (90 × 55.8 mm, compact) and **H5-C4** (95.2 × 55.8 mm, centred), both 15.4 mm deep. The matching front/rear STLs, USB-end fit coupons, OpenSCAD source and validation are included. Use both halves from the same variant and revision. Meshes verified; no physical fit or slicer pass for R4 is recorded. The rear button-hole web is nominally 0.6 mm and should be checked in the slicer.

### Historical visual comparison

| A | C | H2 |
| --- | --- | --- |
| [![A CAD views](A-compact-clamshell/views.png)](A-compact-clamshell/views.png) | [![C CAD views](C-three-bolt/views.png)](C-three-bolt/views.png) | [![H2 CAD views](H2-thick-wall/views.png)](H2-thick-wall/views.png) |

CAD renders are produced directly from the historical enclosure meshes (no PCB/hardware depicted); no actual print photographs were supplied. These are not substitutes for physical fit evidence.

## Printing and assembly

- The owner's nozzle is 0.6 mm; H2 is specifically thickened for four nominal 0.6 mm wall lines and exterior fuzzy skin. Print both shells in the supplied orientation, external front/rear face down. Keep screen openings, locating lips, screw bores, USB opening and seating faces smooth. Start with 0.15 mm fuzzy thickness, 0.5 mm point spacing; inspect the toolpaths.
- A and C are preserved historical parts, not retrospectively redesigned for the current [printing rules](../../docs/printing.md). Local locating features may be narrower than the modern minimum; inspect first-layer and seam toolpaths. The requested 1.2 mm screen lip in H2 is a Z thickness, not an in-plane feature-width guarantee.
- Use fully threaded screws of the listed lengths; hand tighten only. Do not force oversized screws through the PCB, drill the PCB, bow the board or clamp the touchscreen. Check component and cable clearance before powering on. A close-fitting case is not evidence of adequate thermal or RF performance.
- H2's local 1.2 mm screen relief needs enlargement for the tested board. USB-C centre is nominally +2.5 mm in Y (towards microSD in the CAD coordinate system), not a measured correction; new dimensions remain to be established. No revised geometry is substituted for this printed model.

## CAD basis and provenance

The nominal PCB size and 78 × 42 mm hole pitch are from the manufacturer's [dimension drawing, page 6](https://mischianti.org/wp-content/uploads/2025/04/ESP32-2432S028-Specifications-EN.pdf). Actual panel outline, connector position and back-side components vary between board revisions. Original reference dimensions are recorded in the parametric source; no new physical measurements are implied.

Original files are immutable historical print candidates, with exact Git blob identities in the variant READMEs. Historical mesh checks established connected watertight geometry; owner printing is separate evidence. No slicer-profile, thermal, RF or durability qualification is claimed. Rebuild using OpenSCAD and the documented selector for each variant; different OpenSCAD versions may produce differently triangulated meshes.

Future revisions should be published separately, retaining the tested meshes and recording measured fit feedback.
