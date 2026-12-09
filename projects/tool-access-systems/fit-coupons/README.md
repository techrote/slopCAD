# Tool-access fit and critical-section coupons

Five pieces repeat the critical storage mechanisms. Coupons are not additional products and require real printing and tool-fit tests.

Use [params.json](params.json) and [../model.py](../model.py):

    python tools/fabrication2.py generate --family tool-access-systems --variant fit-coupons

| Printable part | Experiment |
| --- | --- |
| socket-drive-fit-ladder | Left-to-right: 6.35 mm assumed drive with 0.20 / 0.30 / 0.50 mm total AF allowance, then 9.525 mm with the same allowances |
| plier-yoke-section | Exact default first-lane open throat, bearing arms and rear bridge |
| l-key-entry-coupon | Full-height smallest/largest declared key entries, short-leg tunnels and bend bounds |
| track-fit-receiver | Three receiver lanes: 0.25 / 0.35 / 0.45 mm normal gaps, left-to-right |
| track-fit-slider | Captured runner, with its declared pose in the centre receiver |

Each has a separate STL and STEP. exports.json and both receipts bind actual files. Unrelated coupon display poses are a layout, not a mechanical assembly.

## Test sequence

1. Try measured socket drives on the ladder and verify complete seating. Allowance is total AF difference, not per-side gap.
2. Put real closed-tool hinge shoulders on the yoke. Check the neck passes and both arms bear without touching cutters or springs.
3. Slide L keys through both entry sections; inspect bend, corners, ball ends and short-leg contact.
4. Slide the runner through each receiver lane and check floor bearing, rocking and binding.
5. Transfer the selected values to the relevant full product, regenerate and rerun geometry and actual-slicer checks.

The track coupon has a documented 3 mm floor and shortened travel. It does not qualify a full vault's long tracks or head clearance. A coupon does not certify changed material, scale, plate or a later parameter set. All parts remain Experimental / Draft / HOLD and unprinted.
