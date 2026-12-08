# Three-tier splayed access rail

A 15-bit rack arranged for access rather than maximum density. The front, middle and rear tiers rise to different heights and aim their bits at −20°, 0° and +20° from vertical. The tiers suit progressively longer bits or extensions; select each tool from the measured depth and grip allowance below.

**Status: experimental, unprinted.** No physical fit, strength, effect-plate or load qualification is claimed.

## Editable and printable files

Use [params.json](params.json) with [../model.py](../model.py). The independently printable part is [access-rail.stl](access-rail.stl), with [access-rail.step](access-rail.step) for solid-CAD exchange. Read [exports.json](exports.json), [validation.json](validation.json) and [family-validation.json](family-validation.json) for exact identities and measured evidence.

    python tools/fabrication.py generate --family workshop-tool-docks --variant splayed-access-rail

| Parameter | Default |
| --- | ---: |
| Rows × columns | 3 × 5 |
| Row axis angles, front to rear | −20° / 0° / +20° |
| Tier heights | 16 / 23 / 30 mm |
| Column pitch | 12 mm |
| Row floor-centre spacing | 24 mm |
| Tier body depth | 30 mm |
| Functional AF / lead-in AF | 7.0 / 8.2 mm |
| Floor zone / exit AF | 3.2 / 4.2 mm |
| Foot margin / corner clip | 3.6 / 4.0 mm |
| Source construction envelope | approximately 71.8 × 92.4066 × 30 mm |

The exported dimensions in the receipts take precedence. The foot is computed from the fully shifted tier envelope and recentered, then expanded by its 3.6 mm margin. Its corner clip is included in the actual exposed-face measurement.

## Geometry and access

Every tier body is united before any pockets are cut. This avoids a later tier union refilling an already-cut shaft. Shaft and lead-in profiles share one roll orientation. The horizontal openings are intentionally stretched by tilt while the true axis-normal functional AF stays 7.0 mm.

The independent validator automatically discovers every horizontal exposed face, including the foot at Z=3.2 mm, each tier, each exit and the adjoining sections. The initial fixed foot left a measured 0.670589 mm front ledge that the original manually enumerated face list missed; [the correction evidence](../foot-correction-evidence.json) retains that distinction. It checks normal AF and tilt from two real shaft sections, then checks projected mouths rather than subtracting nominal AF from pitch. The floor and chamfer transitions are included.

A straight 6.35 mm AF tool envelope extending 60 mm above each mouth is checked against the other tools. This does not establish clearance for large bit holders or the user's fingers. The 12 mm column pitch and separate heights provide more access than the cassette, at the expense of footprint.

## Pocket depth and usable grip

For this stepped rail, `row_heights_mm` controls the three mouth planes and `base_mm` controls the common beginning of the exit taper. There is no independent `pocket_depth_mm` parameter in this variant. That control remains meaningful for the flat cassette, corner dock and hex coupons.

The vertical mouth-to-floor reference is `height - base`. The distance along the actual bit axis is `(height - base) / cos(angle)`. The constant-AF straight seating zone excludes the 0.8 mm vertical lead-in: `(height - base - mouth_chamfer) / cos(angle)`. The reference floor marks the upper edge of the taper, rather than a flat physical stop; the tool's actual end determines how far it enters that taper.

| Row | Mouth Z | Vertical mouth-to-floor reference | Along-axis mouth-to-floor reference | Along-axis straight seating zone |
| --- | ---: | ---: | ---: | ---: |
| Front, −20° | 16.0 mm | 12.8 mm | 13.621 mm | 12.770 mm |
| Middle, 0° | 23.0 mm | 19.8 mm | 19.800 mm | 19.000 mm |
| Rear, +20° | 30.0 mm | 26.8 mm | 28.520 mm | 27.669 mm |

Choose a required exposed axial grip length `g` for your fingers or retrieval tool. A reference minimum overall tool length is `g + (height - base) / cos(angle)`. To allow for seating anywhere within the entire 1.6 mm exit taper, use `g + (height - base + exit_taper_height) / cos(angle)`, provided the tool cannot pass through the 4.2 mm exit. These are planning dimensions measured along the tool axis from the mouth centre; they do not establish a physical fit or full-finger clearance above every edge of an angled mouth.

For an explicitly chosen **12 mm exposed axial grip target**, the reference lengths are 25.622 / 31.800 / 40.520 mm front to rear. Allowing the full taper gives 27.325 / 33.400 / 42.223 mm; practical rounded-up starting lengths are **28 / 34 / 43 mm**. Measure the actual seated tool and increase the grip allowance where required. A 25 mm bit has at most 11.379 mm exposed above the front mouth reference, only 5.200 mm in the middle, and would sit below the rear mouth reference. Do not put short loose bits in the rear row; use a suitable longer extension or reduce the rear tier height and revalidate.

The validated `compact-reduced-splay-rail` trial uses angles −12° / 0° / +15° and heights 15 / 21 / 28 mm. Its corresponding along-axis mouth-to-floor references are 12.064 / 17.800 / 25.675 mm, and straight seating zones are 11.246 / 17.000 / 24.847 mm. Removing the unused depth key changes neither these dimensions nor the geometry of that trial.

## Print and test

Print base-down as exported. The stepped upper face is not suitable for blanket top-face-down placement. Use the separate flat dense coupon for effect-plate investigations instead. The inclined open shafts and tapered exits are intended to avoid internal support; inspect the actual slicer's toolpaths before printing.

Use the 20° row in the hex fit ladder to test angular fit and withdrawal. Measure the longest exposed tool and its head envelope. Insert and remove along the local axis, not vertically across a tilted opening. Verify that tips cannot pass through the exits.

Long rear tools increase the overturning moment. The receipt's loaded screen uses explicit illustrative mass/density assumptions and an all-positions-filled case; sparse or asymmetrical loading, a lateral bump, unknown infill and actual friction can behave differently. Check the real loaded stand on a stable bench. No load rating is claimed.
