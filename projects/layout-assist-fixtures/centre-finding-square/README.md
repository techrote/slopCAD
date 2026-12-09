# Centre-finding square

**UNPRINTED / Experimental / Draft / HOLD.** A reversible 90° head clamps a measured straight rule against its flat underside. Two cylindrical side contacts locate the stock; the actual configured rule edge crosses its axis and its upper face coincides with the stock's end plane. Rotating the head gives a second diameter mark. This is a layout aid, not a calibrated centre gauge.

## Parts and assumed measurements

Print `centre-head.stl` and `rule-clamp.stl` exactly as exported, flat bottom on Z=0. STEP companions and the shared editable parametric source are supplied. The head is approximately **140.81 × 126.67 × 18 mm**; the diagonal cap bounds are approximately **55.15 × 55.15 × 6.5 mm**. The manifest provides exact bounds.

The rule envelope is an explicit **150 × 20 × 0.8 mm** assumption, not a manufacturer claim. A 0.25 mm total side allowance is placed opposite the positive-side datum. Push the measured rule against that datum while tightening. The cap has a 6 mm structural floor and 0.5 mm open side rails. The 0.8 mm rule stands **0.3 mm above the rails**, so it is the compression bearing; adjacent printed lands do not bottom out first. The cap is assembled at Z−6.8 in the inspection coordinates. Its rails stop at Z−0.3, its rule floor is Z−0.8, the rule upper face is Z0, and the head underside/stock end is also Z0.

All head material lies outside the positive-X/positive-Y stock quadrant. A 6 mm outboard plate supports the clamp, while the 7.2 mm thick fences extend 12 mm above it, giving 18 mm total side-contact height. The fences are 80 mm long. There is no buried recess or support roof through which the rule must slide.

Supply two measured screws with 4 mm shanks, 16 mm under-head length and 8 mm × 4.5 mm heads, plus two nuts measuring 7 mm AF × 3.2 mm thick. Holes are 4.4 mm diameter. **The nuts sit in top-open head pockets**, 7.3 mm AF × 3.5 mm depth with 2.5 mm backing; screws rise from beneath the cap. These are independent hardware assumptions, not inherited hex-bit tolerances. No thread form or tightening torque is certified.

## Measurement and setup

Measure the rule's width at the clamp and at the working region, thickness, straightness, length and chosen working edge. Measure screw shank, head, under-head length, nut AF and thickness. Set `rule_thickness` from the actual rule; the cap pose and rail rise follow it. Keep a practical `cap_to_head_gap` and verify that the printed rail height still leaves the rule proud after layer quantisation and cooling. Measure the intended stock diameter and check its end is flat; the retained witnesses cover **20, 40 and 70 mm** stock.

Place the rule on the cap floor and push its far edge against the positive-side datum. Offer the cap/rule beneath the head, fit screws upward and seat the two nuts in the head. Tighten lightly and evenly. Check that the rule bears against the head underside without rocking or bowing. The supplied assembly pose shows fences upward for inspection. **Reverse the complete clamped assembly onto the stock end for use.** Both fences contact the cylindrical side; the same working face of the rule lies on the end. Mark gently, rotate and make a second mark. Verify the intersection against an independent reference before relying on it.

The screws are accessible outside the stock envelope even after reversal. To remove the rule, loosen both screws and lower the cap enough for its side rails to clear; the default exact release witness uses 0.7 mm movement. A partial release can remove clamp bearing while still guiding the rule laterally. Store or cover the marking tool separately.

## Independent checks and manufacturing

The common receipt covers kernel/mesh gates. `family-validation.json` measures the actual exported head underside, cap floor/side datum and both fence planes. It checks the working edge against each stock axis, the exact working-face/end-plane relationship, the rule body outside stock volume, both finite fence tangencies, positive head-to-rule and cap-to-rule bearing, the actual 0.3 mm cap gap, nut/screw-head load paths, driver access and release/withdrawal samples. Side contacts are ideal lines, not positive-area cylindrical bearing.

The final head and cap have open, bed-oriented features. The rule-fit strip reproduces the cap's actual open rail rise and allowance options. Inspect the actual slicer layers at the 6 mm floor and 6.5 mm rail top, because only a few layers form the side datum. Bed texture, first-layer flare, layer rounding, torque and shrinkage can shift the physical working plane. A successful nominal clearance coupon does not establish angle or accuracy.

A prior recess-based head passed mesh checks but real slicing generated support beneath its integrated fence, in a shallow functional gap. That candidate and its exact slice identities are preserved in [development history](../development-history/rejected-centre-buried-rule-roof/). The final underside architecture removes the inaccessible roof. No physical angle, marking accuracy, friction, rigidity, wear or printed fit is claimed.
