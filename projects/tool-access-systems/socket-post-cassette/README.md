# Key-corner socket post cassette

Eight external square posts locate measured socket drive recesses. Individual circular bosses carry the sockets' bottom faces. A larger clipped corner keys the plate into its nest; two side windows expose its edge for lifting when empty.

**Experimental / Draft / HOLD; unprinted. Storage only.** Never use a printed post as a drive adapter or carry the cassette loaded.

## Files and dimensions

Editable intent: [../model.py](../model.py) plus [params.json](params.json). Printable parts: socket-cassette.stl and socket-nest.stl, with corresponding STEP files. Read exports.json and both validation receipts for actual dimensions, identities and measured results.

    python tools/fabrication2.py generate --family tool-access-systems --variant socket-post-cassette

| Control | Default |
| --- | --- |
| Layout | Two rows of four |
| Column / row pitch | 29 / 34 mm |
| Assumed drive AF | 6.35 mm front; 9.525 mm rear |
| Post allowance | 0.30 mm total AF, or 0.15 mm per flat |
| Post heights / lead-in | 8 and 10 mm / 0.8 mm |
| Plate / boss height | 4 / 2 mm |
| Nest floor / wall | 3.6 / 3.6 mm |
| Nest allowance | 0.35 mm per side |
| Nominal assembled envelope | About 130.9 × 77.9 × 19.6 mm; actual exports take precedence |

Each socket entry specifies outer diameter, full height, drive depth, post height and assumed mass. A nominal drive class does not establish usable recess depth or outer body dimensions. The actual final boss/post boundaries and declared socket envelopes are independently checked.

## Seating and access

The flat cassette bottom seats at Z3.6. The validator requires full actual bottom contact, no penetration, a downward stop and rejection of a raised pose. The asymmetric corner selects orientation without a loose peg. Nest windows and complete boundaries are included in exposed-face checks.

Posts leave at least 1 mm beneath the assumed drive-recess roof. They are loose storage locators, without snap retention. Adjacent maximum socket envelopes must retain the configured handling gap; unusually broad shoulders or collars need additional space.

## Fit and print checklist

Measure minimum drive AF over useful depth, internal corner radii, recess depth, maximum OD, full height and the socket's bottom-bearing annulus. The square-drive witness assumes a square recess; radiused drives must pass the real coupon.

Print both parts base-down. The drive ladder compares 0.20 / 0.30 / 0.50 mm total AF allowances for both drive classes. Confirm easy entry, full boss contact and no post bottoming. Test finger access, empty cassette removal and loaded placement on a stable bench. Physical strength and printed fit remain provisional.
