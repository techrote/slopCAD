# Marking Flightdeck

A horizontal cradle for scribes, pencils, markers and fine hand tools. Two broad grooved crossbars support the shafts while the pointed ends hang above open, separated tip wells. A wide hand bay between the crossbars provides access without pulling on sharp ends.

**Experimental / Draft / HOLD; physical printing and tool fit are untested.**

## Files

- Printable mesh: [marking-deck.stl](marking-deck.stl).
- Interoperable solid: [marking-deck.step](marking-deck.step).
- Editable source: [model.py](../model.py) + [params.json](params.json).
- Actual model views: [STL cross-sections](cross-sections.svg).
- Receipts: [mesh/STEP validation](validation.json), [groove/access measurements](family-validation.json), [source identities](exports.json).

## Dimensions and storage mechanism

The body is **236 × 132 × 24 mm**. Five lanes correspond to nominal **4.5, 7.5, 10, 14 and 18 mm** shafts, each with 0.4 mm radial groove clearance. They are positioned at Y=−46, −25, −4, 19 and 44 mm. Their two 16 mm-wide support beams are centred at X=−64 and 33 mm.

The cutter axes are at Z=16 mm. A correctly sized circular shaft settles approximately 0.4 mm lower, at Z=15.6 mm. Even the 18 mm shaft then remains **3.0 mm above the 3.6 mm floor** in the tip well. The largest shaft protrudes slightly above the rim, allowing grasping; this is not a closed transport case.

The default test shaft length is **215.2 mm**, leaving 6 mm at each end of the bay. An actual tool must span both beams: their outer support edges are 113 mm apart. For shorter tools, move the beam positions in params.json and rerun all checks. No retention is claimed for a loose point shorter than the support span.

## Print and use

Print base down in the supplied orientation. The grooves are open at the top, with no roof over the stored shafts. Check the curved groove perimeters and first layers in the actual slicer. The 0.6 mm nozzle evaluation baseline is a starting point, not a tuned profile.

Put pointed ends toward +X, stopping short of the protective end wall. Lift the tool through the opposed 60 mm hand openings. Low dividers in the tip well separate the lanes without supporting or loading the points.

Measure actual shaft diameter, ovality, usable support length, grip flare and point projection. The default circular-cylinder witness does not model a bulky clip, irregular handle, bend or tapered shaft. Change lane diameter/spacing and the witness assumptions for those tools.

## Evidence and limits

The verifier measures the actual projected groove width 1 mm below each cutter axis and checks the geometry against the circular projection. It measures the real material beneath every groove and checks settled cylinder witnesses and vertical removal using imported STEP geometry.

The illustrative load screen is five 60 g tools on a level desk. Actual infill, eccentric tools, impact, wear and hand forces have not been physically qualified. Open tip wells protect storage positions; they do not make exposed sharp tools safe for transport.
