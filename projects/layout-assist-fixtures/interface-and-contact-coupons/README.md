# Interface and contact coupons

**UNPRINTED / Experimental / Draft / HOLD.** Six real print-orientation and mating-interface specimens qualify the four layout aids. They are not additional catalogue products and do not claim that a nominal printer tolerance will be achieved.

| Part | Default purpose | Print orientation |
|---|---|---|
| `rule-fit-strip` | Three full-length open rule channels at the actual 0.5 mm open datum-rail rise; total side allowances 0.15 / 0.25 / 0.40 mm | Flat base on Z0 |
| `saddle-fit-strip` | Actual 34 × 26 mm foot interface with 0.20 / 0.30 / 0.40 mm per-side allowances | Flat base on Z0 |
| `saddle-foot-gauge` | Actual 34 × 26 × 6 mm rectangular foot | Flat base on Z0 |
| `side-clamp-pod` | Exact pencil-head crop: tool bore, top-loaded side nut, outer backing and horizontal screw passage | Same Z orientation as full head |
| `station-channel-section` | Exact base crop: underside nut roof, closed slot end and guides | Same base-down orientation as station |
| `station-clamp-bridge` | Exact carriage-foot crop including offset screw location | Same base-down orientation as carriage |

The three rule channels are ordered by Y−28, Y0, Y28; the foot sockets by X−48, X0, X48. No tiny embossed labels are needed. The rule allowance is the **total** extra channel width placed opposite its datum. The foot allowance is **per side**, so 0.30 mm creates a 34.6 × 26.6 mm socket. The manifest's assembly view places the foot gauge in the middle socket and the station bridge on its actual guides; the side pod and rule strip are separate samples.

Use the intended nozzle, material, orientation, bed surface and temperature profile. Measure the printed specimens after cooling. Test the actual rule and foot; choose the smallest allowance that seats freely without forcing, rocking or sanding away a datum. A successful clearance sample does not calibrate recess depth or squareness. The actual rule should bear on the 6 mm cap floor and stand 0.3 mm above the flanking rails. Check this height after printing; the side allowance does not calibrate it.

For the side pod, fit the measured 7 mm AF nut from above, with its outer face against the 2.5 mm backing. The 4 mm side screw enters from outside and advances against the measured 7 mm round shaft envelope. The independent receipt verifies outward nut bearing, screw-tip contact, opposite bore tangency and a 0.6 mm released negative. Inspect the horizontal screw roof and remove any support through the outside mouth and top slot. Do not enlarge the load wall to remove trapped material.

For the station specimen, install the measured nut from the underside. Its **upper** face must bear on the groove roof when the screw pulls upward. The 2.5 mm thick ledges are only 1.45 mm wide in plane. The coupon includes a closed slot end and the same print orientation as the full base, so its actual slice can reveal ledge/roof issues. Verify the carriage slides when loosened, clamps with light hand tightening, and that the screw tip never protrudes below the base. Any support is removed before installing the nut.

`family-validation.json` records actual STL openings and material widths, exact contact and stop directions, released negatives, both mating fits and the station bearing path. The common receipt separately covers mesh/kernel checks. Neither receipt proves printed tolerance, strength, support-removal force, friction or fastener torque. Record the chosen clearance and physical observations before printing a full kit.
