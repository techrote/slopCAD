# Gated parts hopper

A small gravity-assisted parts reservoir with an inclined floor, an actual removable front slide gate, a positive closed-position stop and a removable receiving tray. The manual gate opens a real route; no metering, jam-free discharge or automatic feeder behaviour is claimed. The 27.5° floor may need gentle agitation, depending on surface finish and the measured parts.

**Print separately as exported:** `hopper-body` on its broad base, `slide-gate` flat, `catch-tray` floor down. The body has a front gabled tray corridor and one broad underfloor vault whose width follows the actual funnel. Its 45° cross-roof follows the feed ramp. The exterior also follows that funnel, removing unused rectangular side wedges. The rear service arch is open for inspection and cleaning. Continuous front outriggers extend past the gable-to-vault transition, supporting the gate/spout starts. A bare gable and shorter outriggers both produced real support in earlier slicer probes. Inspect the gable closure, 50 mm gate stop,54 mm outlet floor and 140 mm reservoir rim in the actual slice. The gate rests at Z50 mm and slides upward in its guides. Open position is held by hand; it has no detent or latch.

**Default dimensions:** 120×180 mm base, 4.8 mm base floor; 116 mm maximum reservoir width and tapered plan. The reservoir rim is at 140 mm and the body guides reach 144 mm; the assembled closed gate reaches 158 mm. The projected outlet is 32 mm, with a front floor at 54 mm rising 65 mm to the rear. The centre outlet-floor/front-gable ligament is 9.2 mm. The 6.4 mm vertical feed-floor ligament above the rear vault measures about 5.68 mm normal to its slope. The main side shell is 6.4 mm; the separate front gate/stop load paths remain substantial. The gate is 42 mm wide and 4.8 mm thick, with 0.35 mm clearance per side/depth and a substantial exposed pull aperture. Gate coverage extends 5 mm beyond each outlet side before tolerance allowance. The tray has 3.6 mm floor/walls, 18 mm height and a 42.6 mm outer catch throat. Its narrow rear portion passes under the gabled body and rests on the actual base floor.

Measure the maximum complete part envelope, including screw heads, bent pieces and entangling features; typical batch mass; required outlet width; receiver-tray access; and available printer height. The 6 mm sphere is only a clearance surrogate. Long screws, springs, swarf and interlocking parts can bridge despite passing that test. Default contents 200 g is a physical-test target, not a rated load. Do not push on the thin feed floor, use the hopper as a work support, or treat the gate as a handle. Keep hands clear of the moving gate edge; fill only with cold clean loose parts and do not overfill.

Place the tray on the front base, then slide it rearwards until its neck enters the gable. Insert the flat gate from above with its pull head uppermost. Lower gently to the bottom stop. To discharge, lift the gate in controlled increments while observing the tray, then lower it after clearing loose parts from the seat. Pull the tray forwards for removal. The 20 mm gate-open test leaves a 16 mm high geometric route above the outlet floor; it does not predict the flow rate.

**Qualification:** exact 201.6 mm² gate bottom-stop contact; released negative; actual guide depth/lateral clearances; handhold rim; finite gate withdrawal; actual floor and tunnel ray hits; projected outlet and full side cheeks; actual exposed base bands; complete tray contact and forward-removal path; finite open-gate item-envelope probes. `hopper-gate-coupon` contains the actual closed stop and complete guide section, a production gate strip, a front underbody crop and a broad-vault crop, all in the production print orientation. Inspect the front supports and both kinds of roof closure before printing the body. Physically test surface friction, guide clearance and closure with representative parts.

## Files and current exported bounds

Editable dimensions are in `params.json`; shared editable CAD is `../model.py`. Each component has STL, STEP and a derived section SVG. `validation.json` and `family-validation.json` are the independent geometry receipts. Preview and actual slicer evidence are generated separately.

| Export | Quantity | Individual print bounds, X×Y×Z mm |
|---|---:|---|
| `hopper-body` | 1 | 120.00 × 180.00 × 144.00 |
| `slide-gate` | 1 | 42.00 × 108.00 × 4.80 |
| `catch-tray` | 1 | 72.00 × 75.00 × 18.00 |

**Release status: Experimental / Draft / HOLD. Unprinted; physical fit and service assumptions remain unqualified.**

## Load-path reasoning

The retained floor was redesigned for cold loose parts after actual slicing rejected two material-heavy candidates. Its 6.4 mm vertical ligament gives at least 5.4 mm actual normal thickness at the centre; the gabled section thickens continuously toward the sides. As an illustrative demand calculation, putting the entire configured 200 g load at midspan of a simply supported 20 mm wide flat strip spanning the measured 96 mm rear vault gives approximately 0.44 MPa bending stress using the measured normal thickness. The actual gabled floor is thicker away from the centre. This calculation has no verified material allowable, safety factor, layer-adhesion model or physical correlation, and is not a strength rating. It explains the geometry choice while preserving a clear physical-test gate.
