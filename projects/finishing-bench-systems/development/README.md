# Retained adverse-development evidence

These files are **rejected development candidates**, not additional products or current print recommendations.

`hopper-before-outriggers.stl` and `.step` retain the first complete exported hopper body. `hopper-before-outriggers-params.json` and `before-front-outriggers.py` retain its recoverable editable source. Its actual support-probe receipt is `hopper-before-outriggers-slice.json`: the generic profile estimated 662.21 g with automatic supports, versus 658.87 g without supports. The source bound at that stage had a constant-height gable, excessive underfloor material, and unsupported front guide/spout starts. The actual support footprint occupied local Y approximately−88 to−50 mm and Z 5.6 to 22.6 mm.

The retained product uses a tapered exterior, one broad ramp-following vaulted passage and continuous front outriggers spanning the exact transition. Their floors and structural ribs are checked independently. The old model has positive valid geometry, but that does not make its manufacturing or material use acceptable. It remains here to explain the correction and preserve adverse evidence.

To recover the rejected hopper CAD in an isolated directory, import `before-front-outriggers.py` with Python's `importlib.util`, load `hopper-before-outriggers-params.json`, and call `build('gated-parts-hopper', parameters)`. Export the returned shapes with CadQuery. Do not generate it into a retained product directory. The archived source contains the design state for reproducibility; the current verifier is intentionally stricter about the new vaulted geometry.

`rejected-review-candidates.patch` records the precise earlier scoop and wedge changes discussed in the family design history. Those definitions are intentionally excluded from `VARIANTS` and the catalogue.

## Subsequent comparisons

`three-vaults-*` retains the three-channel candidate and its actual no-support/support-probe receipts: 657.33 / 658.19 g. Its much lower CAD volume did not translate to lower filament because the extra internal perimeter walls consumed the saved infill.

`broad-rectangular-*` retains the single broad cavity in the original rectangular exterior: 598.08 g both with and without automatic supports. Its editable snapshot is reconstructed from the preserved three-vault source by the explicit one-channel guard generalisation used for that experiment; the geometry functions are unchanged. The tracked source, STL, STEP, parameters and slice receipts in this directory are the portable record; exploratory local engineering directories are not promised as CI artifacts.

`tapered-before-transition-*` retains the exterior-following-funnel candidate: 494.60 g without supports and 495.01 g with automatic support. Its small support region exposed a short missing outrigger overlap at the gable-to-vault transition. The retained product extends those same structural roots through that region; the underbody coupon includes it.
