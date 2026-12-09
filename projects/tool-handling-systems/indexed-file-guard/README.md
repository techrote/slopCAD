# Indexed file guard

A protective stationary sheath for a measured handled file or similar long tool. A second shell telescopes inside the footed body. Three offset windows select the mouth height; a removable side key passes through two outside body lands and the selected extension window. The key is outside the protected blade channel and never supports the sharp end. A measured flat handle shoulder rests on the mouth while the blade tip hangs above the floor.

## Parts and operation

Print one each of `guard-body`, `guard-extension` and `guard-key` from their STL files. The body prints foot down; the extension prints collar down and is inverted X180 for assembly; the key prints flat. STEP files accompany each. Remove all support and debris, slide the inverted extension into the body, select a window and insert the key fully. The key's 6 × 6 mm bar must rest on both outer-body window floors, and the extension window ceiling must bear on the bar's top. Its enlarged end provides a grip for manual withdrawal. There is **no snap latch or carrying lock**.

Remove the tool and support the extension before pulling out the key. Change height, align a new window and reinsert fully. Hold the broad foot while retrieving a file. Keep this tall assembly on a stable stationary bench; do not rely on it as a sheath for carrying a sharp tool in a bag.

Default body footprint: **80 × 60 mm**, body height 126 mm. The extension is 122 mm long, printed from a **50.4 × 24.4 mm** collar. Mouth heights are170,190 and 210 mm. The default blade envelope is18 × 6 × 180 mm, with 2 mm clearance on each side, so the open protected channel is22 × 10 mm. Main walls are 3.2 mm; the body floor is 6 mm; the offset key spine is 14 mm wide. The default selected mouth height is 210 mm.

| Retained mouth height | Shell overlap | Maximum admitted blade length with 10 mm tip clearance and 6 mm body floor | Example 180 mm blade |
| ---: | ---: | ---: | --- |
| 170 mm | 78 mm | 154 mm | Rejected |
| 190 mm | 58 mm | 174 mm | Rejected |
| 210 mm | 38 mm | 194 mm | Admitted geometrically; 24 mm actual tip-to-floor gap |

Changing the setting does not make a long blade fit a shorter interior. `selected_extension_index` and `blade_length_mm` are checked together; the parameter trial deliberately rejects the default 180 mm blade at the 170 mm setting. A safe middle-setting trial uses a 160 mm blade. Other shapes, tip envelopes and handle offsets may reduce the usable lengths further.

## Measurement checklist

Measure the complete blade length below its proposed handle support, width and thickness including teeth/burrs, tip shape, all enlargements, and any lateral offset. Measure a genuinely flat, noncritical handle shoulder in two directions. The example shoulder is32 × 16 mm,8 mm high; the example upper handle is Ø28 × 70 mm. These are illustrative bounds, not a file brand's geometry. A bare tang, tapered handle with no suitable shoulder, round shoulder that can slip through, or an oversize blade needs a changed support design. Do not let the sharp tip carry the load.

The sliding-shell allowance is 0.35 mm per side. Key side allowance is 0.4 mm per side; the window has 0.8 mm vertical clearance. Print the actual body/extension/key window coupon to evaluate this combination rather than scaling the complete model. Verify key insertion and full withdrawal with fingers and gloves, then verify it remains engaged during the intended stationary use.

## Manufacturing and qualification

The horizontal roofs of the 6.8 mm-wide side windows require actual layer review. The explicit support policy permits local automatically generated support within the open tubes, accessible through both side ports and open ends. Remove it before assembling either the extension or key. The three coupon parts are cropped from the actual production shells around their real key windows, with their production print orientations preserved. A rotated decorative slot would not qualify this interface.

Independent checks cover actual shell walls, projected blade opening, both separate outside key lands, the extension-on-key contact, blade/key separation, key withdrawal, all three retained settings, key-removed extension withdrawal, handle-shoulder contact, floor clearance and loaded static gravity projections. The default geometric body-land areas are19.2 mm² each, and the extension/key stop is98.4 mm². These contact areas are not stress or printed-strength ratings.

**Unprinted / Experimental / Draft / HOLD.** Tall-print stability, support removal, key wear, incidental sideways loads, fit, actual handle contact and sharp-tool protection need physical testing. The broad foot improves the stationary footprint but does not establish a lateral-force or impact rating. There is no carrying latch, seal or child-safety claim.

## Actual slicer result

The actual PrusaSlicer 2.7.2 support probe generated **10,958.808 mm of support deposition for the body** and **10,422.927 mm for the extension**; the matching actual window coupons also generate support. These are summed deposited path lengths, not unsupported spans. The key generates zero support paths. The three-part BOM was estimated at **147.39 g without supports and 154.01 g in the support probe**. The body has a closed floor and an open mouth: remove its internal support through the mouth and side ports before assembly. The extension's through channel and window ports provide access from both ends. Physical access and clean removal must be demonstrated with the coupons and then the tall parts.
