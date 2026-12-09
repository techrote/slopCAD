# Beam-compass heads

**UNPRINTED / Experimental / Draft / HOLD.** Separate pivot and pencil heads clamp a measured rectangular beam and set a large drawing/layout radius. Each tool has its own side screw and captive top-loaded nut. The cap bears on the supplied beam; an intentional compression gap stops the printed sidewalls from falsely appearing to clamp it.

## Printed kit and external components

Print one `pivot-head`, one `pencil-head` and **two** `beam-cap` parts, all bottom-down as exported. Each head is approximately **34 × 70.5 × 14.2 mm**, and each cap is **34 × 48 × 6 mm**. STL and STEP are supplied per unique part. The manifest places the heads 120 mm apart, with both caps at Z15. A 0.8 mm visible gap below the cap edges is intentional; the nonprinted beam must be present for actual bearing.

The default beam is an explicitly assumed **240 × 20 × 10 mm** rectangle, extending from X−50 to X190. Its bottom is at Z5. Channels are 20.4 mm wide. The default measured round pivot is 4 mm diameter and the measured round pencil envelope is 7 mm diameter, with 0.2 mm radial allowance in each printed bore. Both tools are pushed to the same side of their bores, preserving the configured axis separation. The tip plane is Z−25 in the evaluation assembly; pivot and pencil tip lengths are assumed 5 and 12 mm. These are generic witnesses to replace with the actual shaft and tip geometry.

Supply four 4 mm shank compression screws, assumed 24 mm under-head length and 8 mm × 4.5 mm heads; four measured 7 mm AF × 3.2 mm nuts; and two 4 mm shank × 12 mm side screws with the same assumed heads and two further nuts. The four compression screw heads sit underneath the heads and their nuts load the caps downward. The side nuts load against the **outer** 2.5 mm backing wall. Their top-loaded slots are 3.5 mm axially by 7.3 mm across flats. A side-opening nut without an outer stop would not provide this load path.

## Measurement and use

Measure beam width, height, straightness, corner condition, usable length and surface hardness. Measure the gripping profile of the pencil/pivot, the entire tip region and both exposed lengths. A hexagonal pencil must be measured across its maximum corner envelope or modelled with its actual profile; the default circular witness is not a guarantee. Measure all nuts, screw lengths and head diameters. The assumed flat screw ends contact the shafts directly, so check for marking or crushing under very light tightening. Any pad or sleeve changes the interface and needs measured parameters and validation.

Print the side-clamp-pod coupon first. Clear its screw passage and top nut slot, install the real nut and screw, and verify full release before fitting a tool. Assemble each head on the beam with its two screws upward, cap and top nuts. Set tool points to the same working plane using an independent flat reference. Move the pencil head to the required **measured point-to-point distance**, then tighten beam caps lightly. The file's 120 mm value is an assembly parameter, not a printed scale. Check the radius and draw a test arc before marking valuable work.

For release, retract the side screw at least the tested 0.6 mm and centre the shaft before lifting. Loosen both beam-cap nuts to slide the head; remove the cap for unobstructed cleaning. Side and underside driver envelopes are explicitly checked.

## Qualification

The independent receipt checks beam-floor and cap-beam positive-area bearing, actual 0.8 mm cap gap, both fastener load paths, tool-to-bore tangency, screw-tip contact, released negatives, extraction, driver access, actual bores/slots/backing and the working-point distance. A 4 mm shaft does not inherit a 7 mm hex-bit pocket requirement. The actual geometry and projected openings determine every fit check.

The side screw bore is horizontal. Evaluate actual slice/support evidence and print its orientation coupon first. Any support must be removed through the outer screw mouth and open top slot without eroding the backing wall. Printed friction, creep, beam slip, shaft damage, angle, radius accuracy, tip-height equality and wear are untested. This is a light manual marking aid, not a cutting compass or load-bearing fixture.
