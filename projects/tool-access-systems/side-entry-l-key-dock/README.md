# Side-entry upright L-key dock

Six keys stand long legs up, short legs rearward on the base. The upper U comb opens toward −Y, allowing forward withdrawal without lifting the full long leg through a closed hole. Gabled tunnels pass the short legs through a supporting rear spine.

**Experimental / Draft / HOLD; unprinted.** Measure actual key envelopes before fitting.

## Files and controls

Use [params.json](params.json) and [../model.py](../model.py). Output: l-key-dock.stl / l-key-dock.step, exports.json and both validation receipts.

    python tools/fabrication2.py generate --family tool-access-systems --variant side-entry-l-key-dock

| Control | Default |
| --- | --- |
| Nominal AF sorting labels | 2 / 2.5 / 3 / 4 / 6 / 8 mm |
| Functional envelope field | across_corners_envelope_mm |
| Pitch / comb top | 18 / 56 mm |
| Floor | 4 mm |
| Total slot allowance / entry flare | 0.6 / 1.2 mm |
| Assumed long / short legs | 75–160 / 22–45 mm |
| Nominal holder envelope | About 115.24 × 65 × 56 mm; measured exports take precedence |

Slots use the declared maximum corner envelope, including coatings. The 7.0 mm hex-bit pocket reference does not apply to these varying L-key sizes.

## Entry and bend clearance

The validator measures the complete actual U mouth and throat, then checks a continuous −Y sweep of conservative round-leg and rectangular-bend envelopes through imported STEP geometry. The bend box intentionally encloses unknown manufacturer curvature. Larger ball ends, sleeves and unusual bends must be measured.

The comb underside starts at Z48 mm at the front and Z28 mm at the spine. Its complete bend-clearance gable stays below that cantilever; a source guard requires at least 2.4 mm clearance for the complete cutter envelope. An independent exported-mesh ray samples 0.02 mm ahead of the rear boundary and also requires 2.4 mm separation. The taller comb corrects support-sensitive compound transitions found by actual slicing of the first candidate. The shortest assumed 75 mm long leg still extends 23 mm above the 56 mm comb when seated on the 4 mm floor.

Short legs rest on the base. Tunnel and bend clearances are separate from the tall long-leg envelope. The base projects forward of the upright keys; the assumed loaded COM screen is static and does not rate lateral-bump resistance.

## Printing and fit

Print base-down. Inspect actual slicer output around the sloped comb underside and gabled tunnels. The automatic-support probe must be inspected independently of the no-support print profile; do not disable the probe to hide a difficult transition.

The two-size entry coupon repeats the smallest and largest declared paths. Test full forward insertion/removal, short-leg floor contact, corner/ball-end and bend clearance. Measure corners at several positions, both leg lengths, the whole outer bend envelope and any coating/sleeve. Record elephant foot and sliding force. Tall or heavy keys need actual-mass stability and physical bench checks.
