# Precision support-fit and section coupon

A small production-representative print for the removable ruler/caliper saddles. The four sockets reproduce the actual locating foot, tray floor and open well; the test saddle uses the real 45°-or-shallower underside loft and broad contact crown.

**Qualification tooling; not counted as a fifth product.**

| File | Purpose | Quantity |
| --- | --- | ---: |
| [seat-coupon.stl](seat-coupon.stl) / [STEP](seat-coupon.step) | 114 × 42 × 12 mm coupon body | 1 |
| [test-saddle.stl](test-saddle.stl) / [STEP](test-saddle.step) | Actual keyed saddle, 13 × 28 × 6.8 mm overall | 1 |

Source: [model.py](../model.py) + [params.json](params.json). Views: [actual sections](cross-sections.svg). Receipts: [shared geometry](validation.json), [measured fits](family-validation.json), [identities](exports.json).

## Print and read the coupon

Print both objects base down, using the same filament, nozzle, line width and first-layer settings planned for the full tray. With the long X axis running left to right, the sockets have **0.15, 0.25, 0.35 and 0.50 mm clearance per side** in increasing X order. No tiny embossed text is required to interpret the coupon.

The uncut tray floor is 3.6 mm; each 1.6 mm locating recess leaves 2.0 mm. The saddle has a 1.6 mm foot and a 5.2 mm rising crown. The foot rests on the closed socket floor and the ramp begins at the tray-floor plane, so the contact plane remains Z=8.8 mm. Side clearance permits free lifting; there is no fictional gap beneath a gravity-seated foot. The obsolete seat_z_clearance parameter is rejected. Layer quantisation and actual Z calibration must still be checked with the printed coupon.

Test free insertion, removal, wobble and visible first-layer expansion. Choose a clearance that allows free lifting without forcing or shaving a precision instrument support. Change `fit_clearance` in the selected product and regenerate it. If the side clearance changes, recheck any bowtie key sharing that parameter; cup clearance is controlled separately.

Inspect the actual sliced ramps and the 2.0 mm residual socket floor. This coupon tests the support interface and representative solid sections. It does not establish a ruler's body fit, caliper support location, material strength or a long tray's warp resistance.
