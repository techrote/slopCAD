# Depth-collar setting station

**UNPRINTED / Experimental / Draft / HOLD.** A horizontal manual setup aid for a measured pointed drill/rod and a movable collar. A removable tip datum defines X0; two plain-shank V rests establish the tool axis; a sliding fork touches the collar's front face. Separate lateral measuring faces allow an external rule/caliper/setup spacer to establish the setting while the tool remains supported.

## Printed kit and assumed envelopes

Print `station-base` (**182 × 78 × 40 mm**), `collar-stop` (**48 × 52 × 41 mm**) and `tip-datum` (**14 × 52 × 41.6 mm**), bottom-down as exported. The base spans X−22 to X160. The tip datum seats on a 2.4 mm socket floor. The carriage sits on the base at Z6 and is 12 mm thick below its fork. The default front collar face is at **X32**, with retained carriage settings from **18 to 55 mm**.

The tool is an explicit generic **8 mm diameter × 156 mm overall** envelope with an 8 mm conical tip and a documented plain-shank region from **X100 to X150**. Two 16 mm long rests at X108 and X136 contact that region, with their axis at Z35. These dimensions are not a claim about a real drill. The user must identify the actual usable plain surfaces; this station must not bear on unspecified flutes or fragile geometry.

The assumed collar is **18 mm outside diameter × 8 mm thick**, with an 8.2 mm bore. Its front face bears on the fork at X32. The 10 mm projected U opening has a 6 mm flat root and 2 mm 45° corner relief, so there is no tiny rounded floor facet. A top driver envelope of 6 mm diameter is reserved for a correctly oriented collar screw.

The carriage clamp uses a measured 4 mm shank × 18 mm under-head screw, an 8 mm × 4.5 mm head and a 7 mm AF × 3.2 mm nut. The screw is at local X30, **Y18**, away from the tool and measuring access. The underside nut channel is 7.3 mm wide; its upper slot is 4.4 mm wide. The nut pulls against the channel's upper ledges, whose thickness is 2.5 mm and exposed in-plane width is 1.45 mm. The assumed screw tip is flush with Z0, never below the bed. Check the real length before use; protruding hardware can scratch the bench and destabilise the fixture.

## Measuring and setting procedure

Measure the tool's actual maximum diameter, usable length, point shape/length and robust plain-shank interval. Measure the collar's outside diameter, bore, thickness and screw direction. Measure actual screw/nut/head dimensions and the available driver envelope. Enter these values and rerun generation/validation; a default fit is not manufacturer-specific qualification.

Print the station-channel/bridge coupon first. Clear any support from the open underside and verify the nut bears against the upper ledges and the carriage releases. Install the measured nut from beneath the empty base, fit the carriage and screw, then seat the removable tip datum fully. The clamping screw must span the measured nut and stay at or above the bed plane. Tighten only lightly by hand; no torque is qualified.

With the tool removed, loosen the carriage clamp and measure the gap between the tip datum's lateral face and the carriage's opposing lateral ear. The ears lie at Y≈19–23 and above the guides. Their separation is the same X distance as the tip-to-collar setting; the independent receipt verifies this from actual STL planes. Use a measured external reference, not an assumed printed scale. Set the carriage, tighten and recheck the gap.

Lay the tool on both rests and gently bring its tip to the flat datum. Slide the collar toward the tip until its front face contacts the fork. Tighten its own screw using the open top access, then lift out the tool and collar together. Verify collar-to-tip distance independently and test the actual drilling/operation setup on sacrificial work. The fixture does not establish the true hole depth: point angle, collar contact with the work, spindle setup and real tool geometry remain relevant. Remove the tool before lifting the tip datum or carriage.

## Evidence and limits

The exact and mesh checks include all four V-face line tangencies, tip point contact, collar-front positive-area contact, carriage/datum bearing, actual measuring-plane correspondence, clamp load direction, released screw state, minimum/middle/maximum travel, driver access, tool/collar extraction and named floor/slot/ledge dimensions. The exposed face gate rejected a prior rounded root; a common watertightness gate rejected a prior edge-only gusset junction. The unchanged tool envelope also rejected a prior centreline clamp-driver placement.

Inspect actual slicer evidence at the underside nut roof, closed slot ends, guide tops and fork root. Local support, if generated, is removable from the underside before hardware installation; verify the real coupon. No printed scale, drilling-depth accuracy, clamp friction, torque, calibrated angle, stiffness, creep or wear has been physically qualified.
