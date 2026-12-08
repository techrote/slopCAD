# Keyed bit cassette and interlocking dock

A compact bit set that lifts out as one cartridge. Two large openings in the dock expose the cassette sides for finger access; an asymmetric rear key prevents reversed seating. Planar dovetail connections link docks side-by-side without printed springs or hidden support roofs. The cassette and dock print as separate parts.

**Status: experimental, unprinted.** Read the generated common and family validation receipts for the current computational result. There is no physical-fit or carrying-load claim.

## Files and source

| File | Purpose |
| --- | --- |
| [params.json](params.json) + [../model.py](../model.py) | Authoritative editable dimensions and solid construction |
| [cassette.stl](cassette.stl) / [cassette.step](cassette.step) | 24-bit removable cartridge |
| [dock.stl](dock.stl) / [dock.step](dock.step) | Finger-access, keyed, interlocking base |
| [exports.json](exports.json) | Exact export hashes, CAD dimensions and assembly transform |
| [validation.json](validation.json) | Independent mesh/STEP and stability/overhang screens |
| [family-validation.json](family-validation.json) | Finished ligaments, AF/tilt and real assembly clearance |

From the repository root:

    python tools/fabrication.py generate --family workshop-tool-docks --variant keyed-bit-cassette

## Default dimensions

| Parameter | Default |
| --- | ---: |
| Staggered lattice | 6 columns × 4 rows, 24 bits |
| Lattice pitch | 9.9 mm |
| Functional AF / lead-in AF | 7.0 / 8.2 mm |
| Pocket depth / floor zone | 12.0 / 3.2 mm |
| Lower exit AF / taper height | 4.2 / 1.6 mm |
| Cassette construction envelope | 71.05 × 43.5895 × 15.2 mm |
| Dock construction envelope, including connectors | 90.75 × 50.2895 × 8.6 mm |
| Dock floor / walls / rail above floor | 3.6 / 3.0 / 5.0 mm |
| Per-side key and nest clearance | 0.35 mm |
| Finger window width | 24 mm |

Envelope figures above follow the source geometry. The exported-mesh receipt is the dimensional authority. The full construction uses clipped corners and an asymmetric notch, which must remain part of the wall check.

The current 9.9 mm lattice and aligned mouths are chosen to leave margin above the 1.3 mm face rule. That arithmetic is not the validation: the final face polygons, notch, exits and intermediate sections are measured independently.

## Assembly and use

Print both pieces as exported, with their broad bases at Z=0. Seat the cassette by translating it +3.6 mm in Z relative to the dock. Put the rear notch over the key, then lower it without forcing. The validator also checks actual cassette-bottom contact with the dock floor, the declared seating height, and the empty cassette centre of mass inside the contact hull; a no-collision result alone would not establish seating. An [independent binary-STL witness](../gravity-contact-independent.json) records full nominal bottom contact on the published geometry. The nominal adjacent-dock translation is recorded in exports.json; the validator checks that the actual meshes do not collide at that transform and that sloping connector faces retain clearance.

The connectors engage by a vertical drop, not by bending a printed latch. Lift a dock to disconnect it. To remove the cassette, use the side windows and lift vertically; do not pull on the stored bits. The key is joined into the rear wall, preserving its front/side mating clearance while removing an unnecessary narrow floor strip behind it. The base supports the cassette but does not lock it against inversion or transport.

The through-exit pocket architecture permits a face-down cassette trial for an effect plate. Start with the separate face-down dense coupon. Check mouth webs, first layers, taper closure and the key notch in the actual slicer before rotating the whole cassette. Supports are not intended inside the bit pockets.

## Fit and load checklist

Print the hex ladder, dense lattice and keyed mating coupons first. Check your actual bits against 7.0 mm AF, including coatings and damage. Verify that blunt ends seat on the tapered shoulder without falling through the 4.2 mm exits. Measure bulky heads and the finger space needed around a full array.

The 0.35 mm key clearance is per side and is provisional for the chosen printer/material. The key is for orientation, not a press fit. The female connector rim has its own 2.4 mm minimum measured requirement. Recheck every receipt after changing pitch, pocket size, notch, connector, rim or clearance.

The loose insert is intended for stationary storage. No carrying, impact, strength or anti-tip rating is established.
