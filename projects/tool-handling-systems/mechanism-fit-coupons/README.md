# Mechanism fit coupons

Eight separate printable pieces reproduce three critical production interfaces. They are qualification aids and do not count as additional products. Each supplied STL is a single connected solid at Z=0, with a matching editable STEP export; assemble only according to its recorded pose.

| Coupon | Pieces | What it tests |
| --- | --- | --- |
| Carousel | `coupon-carousel-base`, `coupon-carousel-rotor`, `coupon-retaining-cap` | Actual spindle clearance, complete thrust annulus, cap float and positive lift stop, nut-pocket backing roof, metal hardware access |
| Suspension root | `coupon-root-receiver`, `coupon-upright-root` | Actual root dimensions, print orientation, socket clearance, bottom and shoulder seating |
| File guard | `coupon-guard-body`, `coupon-guard-extension`, `coupon-guard-key` | Actual outside body lands, extension window ceiling, sliding-shell fit, side-key clearance and horizontal window roofs |

All presets are nested in this folder's `params.json`. They initially equal the production defaults, but are deliberately separate editable experiment inputs. If a production interface changes, update its nested coupon parameters and regenerate both. `seed_presets.py` recreates the original presets and should not overwrite intentional edits unnoticed.

Print the carousel parts base down. Use the actual measured screw and nut; the cap must seat on the fixed spindle while the rotor can turn and lift through its intended free float. Remove nut-pocket support through the underside before fitting the nut. Record actual running clearance, rubbing, wobble, thread engagement and retained lift travel.

Print the upright root flat, then rotate X90 into the receiver. It should seat by hand without wedging or force and should withdraw without damage. Record clearance in both socket directions and rocking. This cropped root does not test full gantry deflection.

Print the file shell sections exactly as exported. The extension section inverts X180 for coupon assembly; the key remains flat. Inspect the real horizontal roof and its first closure layer. If support appears in the supplied automatic-support evaluation, remove it through the actual side ports and open section ends. Record shell sliding, key insertion, both outside bearing lands and the separate extension stop. The coupon has open cropped ends and does not test the complete tall object's stability or protective depth.

All eight pieces receive the same independent mesh validity checks and exposed-face/section measurements as the products. Exact geometric witnesses reproduce the three mechanism interfaces. These results remain **unprinted / Draft / HOLD** until the user records physical outcomes with a printer, material, orientation, nozzle, layer height and measured dimensions.
