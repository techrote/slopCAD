# Turntable collet carousel

A manually rotated five-seat selector with distinct axial and radial interfaces. A raised annulus carries the rotor's weight, the central spindle locates it radially, and a separate screw-retained cap limits upward travel while leaving deliberate axial float. Peripheral scallops give fingers a place to turn the rotor. Each seat supports a measured noncritical shoulder and leaves the lower stem clear of the pocket floor.

## Parts and assembly

Print one each of `carousel-base`, `carousel-rotor` and `retaining-cap`, base faces down. Insert the measured metal nut into the underside recess, place the rotor over the spindle, then seat the cap on the spindle and fit the screw from above. The cap must clamp to the fixed spindle while leaving the rotor free. Check the cap's lift stop, full screw/nut engagement, free rotation and actual clearances before loading tools. Do not use this object as a collet-tightening fixture.

Default base: **Ø148 × 22 mm** including spindle. Rotor: **Ø140 × 16 mm** before assembly. Cap: **Ø32 × 4 mm**. The rotor bottom sits at Z 8 mm; its central hub top is Z 20 mm; the cap underside is Z 22 mm, giving **2 mm axial float**. The spindle is Ø16 mm inside an example Ø16.6 mm hub bore, giving **0.3 mm radial clearance**. The thrust ring is Ø80 outside and Ø36 inside. Five seats lie on a 48 mm radius.

The example hardware envelope is a 4 mm shank, 25 mm screw length under the head, 8 mm head diameter and 4 mm head height; the measured nut is 7 mm AF and 3.2 mm thick. Printed clearances are a Ø4.4 mm through-bore and a 7.3 mm AF underside recess, 3.5 mm deep. These are editable measured envelopes, not a claim of compliance with any fastener standard. The verification checks geometric axial overlap with the nut, not actual thread engagement or tightening strength. Confirm the real head shape, nut corners, thread length and available driver access. No metal hardware is represented as a printable STL.

## Suitable stored tools

The illustrative stem diameters are 12–20 mm in 2 mm increments, each 8 mm long. Each has an example flange 8 mm wider than its stem, a 4 mm flange thickness and a 24 mm body. These are **not ER, router-collet or manufacturer dimensions**. Use only a part with an explicitly measured, safe, noncritical bearing shoulder. A conventional taper-only or slotted collet without such a shoulder needs a different seat; do not let its precision taper or flexible slits bear on this design by assumption. The flange, body, stem length and every enlarged end must be measured independently.

Seats add 0.6 mm total stem-diameter clearance and have 4 mm bottom floors. Measure the actual printed bore before fitting a tool; never force or clamp a precision component into a printed pocket. The body and flange envelopes must clear neighbouring contents and the retention cap at every rotation position.

## Qualification and manufacturing

The independent verifier measures the actual exported thrust contact and spindle opening, verifies cap and nut support, probes the positive lift stop, evaluates loaded contents at 12 actual rotation positions and checks every neighbour. It also checks real pod rim/floor geometry and exact flange bearing areas. This is distinct from friction, wear or balance qualification.

The underside nut recess has a horizontal backing roof at Z 3.5 mm. If the automatic-support evaluation creates local support, it is accessible through the underside hex recess and through-bore before hardware insertion. Print the actual three-piece carousel coupon first; it preserves the complete spindle, thrust annulus, nut pocket and cap geometry in their production orientation. Remove support fully without enlarging the nut seat or wearing away the 2.5 mm backing thickness. The rotor's running surface should initially use a normal smooth bed; an effect plate may change its friction or seat texture.

**Unprinted / Experimental / Draft / HOLD.** Fit, cap retention, thread engagement, support removal, friction, polymer creep, wear and vibration have not been physically tested. Use stationary storage, gentle manual rotation and a balanced measured set. No drive torque, transport retention or mechanical load rating is claimed.

## Actual slicer result

The actual PrusaSlicer 2.7.2 automatic-support probe generated **369.765 mm of deposited support path in the base's nut-pocket region**; the matching coupon generated 369.777 mm. These are accumulated deposited path lengths, not bridge spans or support heights. The rotor and cap generated zero support paths. The complete three-part BOM was estimated at **181.07 g without supports and 181.17 g in the support probe**. The base support is real slicer evidence and requires removal/fit trials; a mesh-only pass would not establish that result.
