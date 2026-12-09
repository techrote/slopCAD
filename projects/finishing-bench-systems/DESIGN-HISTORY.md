# Design history and adverse evidence

Collection III preserves every earlier project exactly. This record concerns only new Finishing Bench Systems candidates.

| Candidate or issue | Evidence and decision | Retained correction |
|---|---|---|
| Scoop handle root originally began 14 mm ahead of the rear wall | Actual exported-model review found an unnecessary raised rectangle on the inside floor. It would catch small loose parts during cleaning/pouring. | Root now overlaps the rear wall by half its thickness; external deep gussets retain the connection. The verified 6 mm handle rim is unchanged. A recoverable rejected geometry definition is kept under `development/`. |
| Wedge ended 2 mm above the fence | Actual assembly review found insufficient purchase for a friction-loaded removable wedge. | Added an 8 mm high, full-width vertical extension above the original tapered contact, yielding 10 mm fence exposure. The head has no unsupported overhanging tab. Two 12 mm deep finger approach envelopes and upward withdrawal are checked. The coupon uses the same head. |
| Thin scoop nose | A 1.2 mm nose is explicitly rejected. A nominally sharp scraping tip is not an acceptable 0.6 mm nozzle feature here. | Default nose 2.4 mm with a measured 3.2 mm horizontal leading land, followed by a continuous ramp into 5.4 mm floor. |
| Hopper receiving tray under the gate | Early layout reasoning showed a wide high tray could collide with the gabled underside. | The 18 mm high tray narrows before entering the gable; a 42.6 mm outer catch throat spans the 32 mm outlet. Exact contact and forward-removal checks include all guide/plinth geometry. |
| Hopper side-foot band shrunk through a parameter trial | A 117 mm foot under a 116 mm reservoir leaves 0.5 mm side ledges, despite valid watertight source and an unchanged nominal wall. | Independent actual STL horizontal-face test rejects this case; default 120 mm base leaves measured 2 mm side bands. |
| Wedge finger envelope expanded beyond available access | Parameter trial requests 20 mm depth instead of 12 mm. | Exact exported STEP collision check rejects the blocked finger approach; nominal wedge seating alone cannot pass. |
| Easel first coupon backwall probe used an untransformed point | The coupon was an actual cropped and translated 45° pocket; an initial verifier coordinate lay outside that pocket and correctly did not measure 3.6 mm. | Probe is derived from the declared seat direction and crop transform. Full-product geometry was unchanged. |
| Easel verifier variable typo | The first full export passed common geometry, but family receipt was blocked by a naming error before angle checks completed. | Corrected the local variable; reran complete generation and all contact checks. No receipt was accepted on the failed run. |

No failed candidate is counted as a product, and no physical success is claimed. Parameter trials retain exact used parameters and rejection reasons under the Collection III build receipts. Family variants must be regenerated after a source change so hashes stay current.

## Actual slicer and material-driven hopper redesign

The first actual automatic-support probe added 10.83 m of support deposition below the front guide/spout projections. A constant-height gable had removed the material beneath their first appearance. Continuous structural outriggers now start from the base and retain clearance around the receiving tray.

The first hopper body also estimated 658.87 g without supports and 662.21 g with supports. Its constant-height tunnel left a large solid wedge below the rising feed floor. The next candidate replaced that wedge with three ramp-following vaulted passages:29 mm spans,6.5 mm inter-vault ribs,8 mm main outer walls,6 mm outer walls at the faceted rear ports, and 9.2 mm vertical feed-floor ligament. Each cross-roof is 45° and its peak follows the feed ramp. The front gable remains for the tray corridor. Rear ports are open for inspection and cleaning. Actual before/after slicing, rather than CAD volume alone, decides the retained manufacturing claim.

The wider/thicker scoop parameter trial also exposed a 0.17 mm shortfall in the rear-wall top chord when the original slope continued to the outer edge. The retained top transition reaches full height at the inside of the rear wall, leaving its full thickness as a flat cap. The original strict exported-wall test remains unchanged.

## Actual mass selected the tapered shell

The three-vault candidate reduced CAD solid volume by about one third but still sliced at 657.33 g without supports, almost the original 658.87 g. Added internal perimeter area consumed the infill savings. A single broad gable reduced the actual estimate to 598.08 g and generated zero automatic support. The retained comparison then made the exterior follow the useful funnel and reduced the lightly loaded feed-floor/shell geometry to a documented 6.4 mm vertical floor and 6.4 mm side shell. That candidate sliced at 494.60 g, a 24.9% reduction, while preserving a 9.2 mm front outlet ligament and substantial gate roots. Its remaining small support strip identified the short outrigger gap; the final roots overlap the entire transition. Numerical before/after identities and final slice receipts accompany the review.

The feed-floor minimum is family-specific. Its current threshold is 6.4 mm vertical and 5.4 mm actual normal thickness for the configured cold loose-parts scenario, supported by an explicit stress-demand calculation without a material-strength claim. It is not borrowed from a bit-stand ligament rule.

The higher/steeper hopper parameter trial also placed a vertical probe exactly on a shared triangulation vertex at the gable apex. A ray-tracing backend omitted that otherwise valid underside hit. The independent verifier now includes shared triangle edges with an explicit barycentric triangle test and merges only duplicate hits within 0.00002 mm. No mesh is repaired or surface threshold weakened. The same actual floor/roof distances remain required.

Actual slicing exposed a separate easel rail-corner overhang caused by the base corner cuts. Increasing the foot width to 172 mm leaves a measured 2.12 mm projected rail border and removes the support. A specific 164 mm negative parameter trial now rejects the complete projected overhang.

## Final exposed-feature audit

The tapered exterior changed the rear relationship with the foot corners. The retained base uses 3.2 mm rear corner cuts so the **entire** actual upper-body projection retains at least 1.3 mm of base border; the verifier measures full projected boundaries in addition to side chords. The scoop now also measures both actual 1.4 mm exposed rib-cap lands at each of its three rib stations. The easel root coupon is clipped exactly at the 6 mm plate plane, removing a 0.1 mm toe remnant from an earlier crop. These are functional-feature gates, not mesh repairs.

## Frozen local result, 9 December 2026

The retained hopper body slices at **496.29 g / 20 h 57 min 27 s** in both ordinary and automatic-support evaluation modes, with zero generated support path. The first support-enabled candidate was 662.21 g; the three-vault comparison was 658.19 g; the broad rectangular gable was 598.08 g; and the tapered body before the final root overlap was 495.01 g including its remaining support. The retained design trades 1.28 g against that last candidate to eliminate the unsupported transition. The final reduction from the first support-enabled design is 25.0555%. These are same-profile estimates, not physical weights.

All 19 retained export entries pass the current common and independent family checks. All 38 actual slice jobs completed, with zero generated support in the 19 support probes. The five meaningful safe parameter changes and seven specific unsafe-setting rejections pass their declared expectations. [The qualification review](qualification-review.md) identifies the exact images inspected and the remaining fit, friction, flow, strength and stability tests; rebuilding the evidence does not create a new visual or physical inspection.
