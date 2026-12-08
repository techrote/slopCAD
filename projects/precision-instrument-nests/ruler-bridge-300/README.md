# Ruler Bridge 300

A horizontal landing for a nominal 300 mm rule, with a separate short-rule lane and two small-accessory wells. The 327 mm tray is intentionally split into two 163.5 mm prints. A broad top-inserted bowtie aligns the central spine; no support bridge or hidden screw is required.

**Experimental / Draft / HOLD; physical fit and printing untested.**

## Files and quantities

| Part | STL | STEP | Quantity |
| --- | --- | --- | ---: |
| Left tray | [left-tray.stl](left-tray.stl) | [left-tray.step](left-tray.step) | 1 |
| Right tray | [right-tray.stl](right-tray.stl) | [right-tray.step](right-tray.step) | 1 |
| Alignment key | [seam-key.stl](seam-key.stl) | [seam-key.step](seam-key.step) | 1 |
| Long-rule saddle | [ruler-saddle.stl](ruler-saddle.stl) | [ruler-saddle.step](ruler-saddle.step) | 2 |

Editable source: [family model.py](../model.py) + [params.json](params.json). Actual mesh views: [cross-sections.svg](cross-sections.svg). Evidence: [common geometry](validation.json), [family measurements](family-validation.json), [source/export identities](exports.json).

## Dimensions and fit

The assembled envelope is **327 × 96 × 15 mm**. The demonstrated long-rule envelope is **315 × 30 × 1.2 mm**; the short-rule envelope is **160 × 24 × 1.2 mm**. These are configurable assumptions, not claims about a branded ruler.

Long and short rules have 2 mm nominal clearance at each end and side. The long rule sits on two removable supports centred at X=±100.8 mm, Y=−27 mm; the contact plane is Z=8.8 mm. The short rule also sits at Z=8.8 mm on two broad integral rests. Front and rear hand recesses expose the rules above the recess landings rather than burying thin instruments at the floor.

The key is 46 mm long, 14 mm wide at its ends, 9 mm at its waist, and 4 mm high. The receiver is offset by 0.25 mm normal to its complete boundary. The measured minimum clearance comes from both assembled tray meshes and the actual key section, not from width subtraction alone.

## Printing and assembly

Print every file exactly as supplied, base down. The two tray halves fit a 163.5 × 96 mm footprint each before brim/skirt allowance. Print the [coupon](../fit-coupon/) first.

Put both halves on a flat desk with the seam touching; drop the bowtie fully onto its socket floor in the central spine. The key top then sits 0.3 mm below the surrounding rim. For removal, unload the bridge, support both halves, and invert it over a tray. Lower the two long-rule saddles into their locating sockets and lay each ruler on the broad rests. The key aligns the halves; it is not a lifting handle or transport lock. Move the halves separately when loaded.

Check the rule's actual overall length, width, thickness and straightness; use nonabrasive pads if needed. Include pad thickness in the support height and verify the rule remains below the surrounding rim. Do not use this accessory to straighten or clamp a ruler.

## Manufacturing checks and limits

The floor is 3.6 mm, with 2.0 mm below each removable-saddle socket. The sloped saddle underside avoids unsupported horizontal shoulders. Closed-pocket sections, actual rim/floor probes, key profile clearance, imported STEP insertion paths and both assumed ruler envelopes are checked by the family verifier.

The 300 mm and 150 mm labels describe intended ruler classes. Fit, printed seam appearance and effect-plate finish remain untested. A large single-bed version has not been silently substituted for the split design.
