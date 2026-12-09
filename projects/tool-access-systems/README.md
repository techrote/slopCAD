# Tool Access Systems — collection 002

Four mechanisms for tools that do not fit a generic hole array. **Experimental / Draft / HOLD; unprinted.** This family does not revise any source or model in the frozen first collection.

| Product | Mechanism | Default capacity |
| --- | --- | ---: |
| [Socket post cassette](socket-post-cassette/) | Square storage posts on individual bearing bosses, removable key-corner plate and landing nest | Eight sockets |
| [Open-throat plier rack](open-throat-plier-rack/) | Horizontal hinge-shoulder and handle supports, guarded jaws and through finger windows | Three closed tools |
| [Side-entry L-key dock](side-entry-l-key-dock/) | Upright open comb with forward withdrawal and gabled short-leg tunnels | Six L keys |
| [Rotary-cutter vault](rotary-cutter-vault/) | Paired V rests suspend heads beneath a captured sliding cover | Six cutters/burrs |
| [Fit/critical-section coupons](fit-coupons/) | Drive-post fit, hinge throat, L-key entry and sliding-track sections | Five coupon exports; not products |

The four products use six printed pieces. Five additional pieces are qualification coupons. Square posts are storage locators, never square-drive adapters.

## Editable source and reproduction

Use [model.py](model.py) with a variant's params.json. [validate.py](validate.py) independently reloads its exported STL and STEP. Units are millimetres; X width, +Y rear, +Z up. Every exported part rests on Z=0. Assembly metadata records rotations about X, Y and Z followed by translation. Coupon layout poses arrange unrelated pieces for display; only the receiver/slider pair mates.

    python tools/fabrication2.py generate --family tool-access-systems
    python tools/fabrication2.py validate --family tool-access-systems
    python tools/parameter_trials2.py --family tool-access-systems

Add --variant VARIANT or --output build/regenerated to isolate work. Each variant produces STL, STEP, exports.json, validation.json and family-validation.json. A missing or stale receipt is not a pass. The source and params retain design intent; STEP provides interoperable solid geometry.

Parameters include geometry controls and explicit assumed tool envelopes/masses used by independent fit and loading witnesses. Nominal socket drive or hex-key size does not specify a manufacturer's complete tool. Replace those envelopes with actual measurements.

## Structure and manufacturing

The evaluation uses a 0.6 mm nozzle, 0.24 mm layers and nominal 0.66 mm extrusion width. Actual material, plate, calibration and cooling require coupon tests.

Every automatically discovered upward horizontal face and bed-contact face is checked against the 1.3 mm actual exposed-feature rule. Load-bearing floors normally start at 4 mm. Socket bearing rims and remaining walls beside cover grooves are separately measured against 2.4 mm targets. Feature and floor targets are not interchangeable.

The established 7.0 mm hex-bit pocket reference does not apply to varying L keys, round cutter shanks or square socket posts. Socket allowance is a total AF difference; nest and track allowances are per-side/normal flank gaps. Fit gaps are voids, not thin solid ligaments.

Products print base-down. The cover prints broad outer roof face down with runners upward, then rotates 180 degrees about X for assembly. Do not invert the blind vault or other parts indiscriminately. Sloped comb, tunnel and runner transitions remain subject to actual slicer review.

## Independent qualification

Common checks cover exact CAD validity/self-interference, one positive solid, exported-mesh topology/triangle quality, dimensions/volume and STEP reimport. Family checks add all actual horizontal exposed faces, complete opening boundaries, offset material cores, 0.6 mm section sweeps and sections neighbouring discovered/declared transitions.

Functional witnesses measure square-post AF and annular socket bearing; plier throats, shoulder supports, tip-floor gaps, actual handle-seat heights and lift windows; complete L-key entries and solid finger widths and a continuous conservative side-withdrawal sweep; actual V-rest surfaces and top-land widths, cutter head clearances, remaining groove walls and normal track flank fit.

Removable parts must have a real gravity stop. Imported-STEP contact checks require positive horizontal bearing, no seated penetration, a downward stop and rejection of a raised pose. Actual mesh bearing patches and empty-part COM are checked as well. Other withdrawal checks report their finite sample positions. Neither finite sections nor rays constitute a global minimum-wall theorem.

[parameter-trials.json](parameter-trials.json) names two materially changed safe configurations and two specific unsafe-setting rejections. Infrastructure failures never count as valid geometric rejection evidence. The initial local kernel attempt was killed during memory pressure before producing geometry; hosted receipts provide the actual qualification evidence.

## Qualified digital candidate

[qualification-review.json](qualification-review.json) records candidate source `0ae0e4ba62cd3a7bc35feb684c560678fcec1b31`, hosted run `48192214722`, exact STL/STEP/G-code identities, measurements and the model-assisted visual review. All eleven automatic-support probes contain zero support paths with the unchanged evaluation profile. Two safe parameter changes pass complete geometry qualification; two deliberately unsafe settings produce their named rejections.

[support-correction-evidence.json](support-correction-evidence.json) preserves the original rejected support paths and corrected identities. The L-key comb was raised above its full bend-clearance envelope; the vault walls were clipped to their actual bed footprint. These are digital checks of the stated candidate. Physical fit and strength remain unqualified.

## Real-tool and print checklist

Measure socket OD, drive AF/depth and bottom bearing; plier hinge shoulders, closed handles, projections and support datums; key corner/bend envelopes and leg lengths; cutter shank/head dimensions and plain support regions. Replace assumed masses if using the static loading screen.

Print the relevant coupon, check seating and complete withdrawal without force, then regenerate and revalidate any changed full product. Inspect elephant foot, first-layer continuity, seams, support residue and sliding wear. The catalogue uses actual exported triangles and is supplementary to printed-part evidence.

These are stationary storage accessories. The cassette and cover are not transport latches. Homogeneous-solid COM and assumed point loads do not establish real infill-dependent strength, creep, impact, friction or tipping. Physical fit, finish and durability remain unqualified until tested.
