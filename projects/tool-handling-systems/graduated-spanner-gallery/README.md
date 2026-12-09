# Graduated spanner gallery

A horizontal gallery for five measured spanner envelopes. Each tool rests on two flat waist patches, leaving its jaws, ring heads and faces above the base. Different seat heights make the rear and inner edges easier to find. A through-window beneath each waist admits fingers from below; the long exterior frame remains continuous for stable placement. This is intended for stationary bench or drawer use, without a transport latch.

## Configuration and files

Default overall geometry: **214 × 212 × 21.2 mm**. Print one `spanner-gallery.stl`, base on Z=0. `spanner-gallery.step` carries the same single solid; edit the shared `../model.py` and this `params.json` to fit an actual set.

| Parameter | Example | Purpose |
| --- | ---: | --- |
| Spanner lengths | 120, 140, 160, 180, 200 mm | Conservative complete length envelopes |
| Head widths | 18, 22, 26, 30, 34 mm | Include the widest actual jaw or ring |
| Waist widths | 8, 9, 11, 12, 14 mm | Actual flat support-patch widths |
| Lane pitch | 42 mm | Preserves access between loaded head envelopes |
| Seat heights | 10, 12, 14, 16, 18 mm | Step access while keeping both rests of each tool level |
| Side clearance | 0.6 mm per side | Provisional loose drop-in waist fit |
| Floor / cheeks / window-frame target | 4 / 3.2 / 6 mm | Distinct structural targets |

These values describe an illustrative set; nominal wrench size is not a body measurement. Measure overall length, both head width/length envelopes, waist width and thickness at each proposed support, head offset below the waist, surface curvature and total mass. The current model assumes two coplanar flat noncritical waist patches and a flat lower tool envelope at seat height. An offset or curved wrench needs a changed envelope/support design before printing. Do not press a jaw or measuring/reference face into a retaining slot.

## Manufacturing and qualification

The model has no designed unsupported roof in its base-down orientation. Use the repository 0.6 mm-nozzle evaluation settings and inspect the 3.2 mm cheek ends and the frame around each through-window. Critical layers include the 4 mm floor, every seat, and every cheek top. Avoid sanding away a structural cheek simply to force a tool into it; change the relevant waist clearance parameter.

Independent receipts check actual channel widths and cheek material intervals, projected finger openings, floor clearance below heads, exact contact on both waist patches, straight lift clearance, loaded neighbours and static gravity projections inside the actual bed-contact hull. The rectangular tool envelopes deliberately do not invent an open-jaw profile. The default exact support area for each tool is twice its measured waist width times the 8 mm land depth.

**Unprinted / Draft / HOLD.** Actual nonflat spanners, offsets, burrs, gloves, coating thickness and finger reach must be tested. No carry retention, impact resistance or tool-load rating is claimed. Physical checks should begin with one representative rest-and-waist fit or a shortened trial, then a complete set on the intended bench or drawer.

## Actual slicer result

The actual local PrusaSlicer 2.7.2 base run and automatic-support probe both generated zero support paths. The generic profile estimated **171.37 g and 7 h 22 min 44 s** for the part, including that profile's normal overhead. These are analysis estimates, not a measured print or a promise for another printer. The retained family qualification review binds the result to the final STL and profile hashes.
