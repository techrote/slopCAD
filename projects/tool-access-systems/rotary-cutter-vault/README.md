# Protective rotary-cutter and burr vault

Paired V rests support six plain cylindrical shanks. Larger cutter heads remain suspended above the floor under a sliding roof. Two captured runners slide in matching side-wall tracks; their feet bear on actual horizontal track floors.

**Experimental / Draft / HOLD; unprinted.** This is stationary protected storage, not a rated transport or positively locking case.

## Files and controls

Use [params.json](params.json) with [../model.py](../model.py). Print cutter-vault.stl and sliding-cover.stl; matching STEP files and source-bound receipts accompany them.

    python tools/fabrication2.py generate --family tool-access-systems --variant rotary-cutter-vault

| Control | Default |
| --- | --- |
| Assumed shanks | Three 3.175 mm and three 6 mm |
| Assumed heads / full lengths | 6–18 mm diameter / 50–75 mm length |
| Pitch | 24 mm |
| Shank support Y positions | +10 / +32 mm |
| Floor / cover plate | 4 / 3 mm |
| Minimum head-floor / head-roof target | 2 / 5 mm |
| Runner stem / head width | 2.8 / 5.6 mm |
| Normal track flank allowance | 0.35 mm per side |
| Wall before groove | 12 mm |
| Nominal assembled envelope | About 168 × 122 × 32 mm including pull tab; actual exports take precedence |

Tool records expose shank diameter, head diameter/length, full length and assumed mass. A shank diameter does not specify its cutting head. Both rests must lie on a plain, noncutting portion of the actual shank.

## Seating, cover and clearance

The maximum head diameter sets a shared axis height. Notch apexes place each cylindrical shank on its V surfaces. Independent mesh probes verify those surfaces and require at least 2.4 mm actual material on each top land; cylindrical head/shank envelopes are checked against the actual case and posed cover.

Print the cover outer roof face down with runners upward. Its declared pose rotates 180 degrees about X and raises it over the case. Actual runner feet fully contact the track floors; side fit remains a separate gap. A rear stop establishes closure. Pull toward −Y to remove it.

The complete case is clipped to its floor outline so wall corners cannot begin above unsupported chamfer cutouts. An independent exported-mesh projection verifies containment in the actual bed footprint. The validator measures track-flank clearance, remaining groove walls and positive gravity bearing; it requires a downward stop and rejects a raised pose. Withdrawal uses explicitly named sample positions. Cutter extraction is checked with the cover removed.

## Measure and print

Measure clean shanks, widest head diameter, head length, full length, collars and the plain support regions. Confirm heads clear floor, roof, ends, supports and neighbours.

Print the receiver/slider coupon first. Its three lanes compare 0.25 / 0.35 / 0.45 mm normal gaps; the middle matches the default. Test complete travel, seating and handling without force. Inspect elephant foot, sloped track ceilings and pull-tab paths.

Print the case base-down and the cover as exported. The cover's broad outer roof may receive an effect-plate finish after testing; do not invert the blind case. Open fully before handling sharp tools by their shanks. Fit, wear, printed strength and impact protection remain unqualified.
