# Stepped drill index and accessory trough

A three-height index for 13 round shanks, with the smaller positions forward and the larger positions higher at the rear. A separate open horizontal trough holds a chuck key, depth collars or small loose accessories without occupying drill positions.

**Status: experimental and unprinted.** It is a stationary bench rack, not a drill transport case; cutting ends remain exposed.

## Files

The editable source is [params.json](params.json) plus [../model.py](../model.py). Printable and solid exchange files are [drill-index.stl](drill-index.stl) and [drill-index.step](drill-index.step). Read the exact [export manifest](exports.json), [common geometry receipt](validation.json) and [family measurement receipt](family-validation.json).

    python tools/fabrication.py generate --family workshop-tool-docks --variant drill-index

| Parameter | Default |
| --- | --- |
| Front nominal sizes, left to right | 2, 2.5, 3, 3.5, 4 mm |
| Middle nominal sizes | 4.5, 5, 5.5, 6 mm |
| Rear nominal sizes | 6.5, 7, 8, 10 mm |
| Diametral allowance | +0.6 mm |
| Row heights | 18 / 26 / 34 mm |
| Blind bore floor | 4 mm |
| Column / row pitch | 16 / 18 mm |
| Side-wall starting target | 3 mm |
| Exterior corner clips | 2 mm |
| Front accessory lane | 14 mm internal width, 9 mm top height |
| Source construction envelope | 88 × 74 × 34 mm |

Broad exterior corner clips remove sharp handling corners and articulate the side steps. Their small exposed notch floors are included in automatic horizontal-face checks.

The default diameters are generic size selections, not a manufacturer's drill-body specification. A 6 mm nominal position has a 6.6 mm bore, before the 0.7 mm entrance chamfer. The complete exported opening is wider and is included in the spacing/rim check. Exact mesh dimensions are recorded in the receipt.

## Fit and printing

Print upright as exported, with all blind bores and the trough open upwards. Inversion would require closing the blind holes and trough as roofs. Supports are not intended inside the bores.

Use the [round-shank clearance coupon](../fit-coupons/) with the actual material and first-layer settings. Its rows compare +0.4 / +0.6 / +0.8 mm **diametral** allowance for nominal 2 / 3 / 6 / 10 mm shanks. It is not the per-side clearance convention used by the cassette key.

Measure shank diameter, usable plain-shank length, total tool length, widest cutting head and the height needed to grip it. Store blunt shanks downwards. Do not force a fluted cutting portion into a too-small bore. The shallow coupon checks fit; the full index must still be checked for long-shank engagement and withdrawal.

The independent validator checks actual bore diameter at two heights, complete chamfer-mouth projection, floor height from mesh-ray intersections, the 1.3 mm exposed-face spacing limit and nearby layer sections. A mutual straight-shank envelope is also checked; larger cutting heads and fingers are outside that assumed envelope.

## Loading limits

The 4 mm floor and broad footprint are starting structural choices for stationary hand-tool storage. No drop, carrying, strength or anti-tip rating is established. Long or heavy rear tools and an uneven set can change stability. Replace the illustrative receipt's assumed print mass with the actual sliced or weighed part and confirm the loaded stand physically.
