# Caliper Sled 150

A dedicated horizontal nest for a 150 mm-capacity class caliper. A broad open relief bay protects the jaw and slider regions while two freely lifting saddles contact safe portions of the beam/body. Five selectable seats allow the supports to move around the actual instrument.

**Experimental / Draft / HOLD; no manufacturer geometry or physical fit is asserted.**

## Files

| Part | STL | STEP | Quantity |
| --- | --- | --- | ---: |
| Protective tray | [caliper-tray.stl](caliper-tray.stl) | [caliper-tray.step](caliper-tray.step) | 1 |
| Beam saddle | [beam-saddle.stl](beam-saddle.stl) | [beam-saddle.step](beam-saddle.step) | 2 |

Editable source: [model.py](../model.py) + [params.json](params.json). Actual mesh views: [cross-sections.svg](cross-sections.svg). Qualification receipts: [geometry](validation.json), [storage/fit-envelope checks](family-validation.json), [identities](exports.json).

## Dimensions and critical parameters

Body: **261.8 × 88.8 × 24 mm**. The configurable stored envelope is 245 mm long, 74 mm wide and 12 mm thick, with 4 mm end and 3 mm side clearance. These are demonstration assumptions.

Support sockets lie at X=−20, 10, 40, 70 and 100 mm, on Y=13 mm. The default installed pair is X=10 and 100 mm. Their contact plane is Z=11.6 mm. The assumed lowest jaw/slider projection is 4.8 mm beneath that plane, leaving **3.2 mm above the 3.6 mm tray floor**.

Measure actual safe contact regions before choosing the two support seats. The configurable `clearance_witness` contains beam, jaw and slider boxes for the default arrangement. It is deliberately a clearance envelope rather than a branded outline. Change it alongside the dimensions and support positions; the verifier checks that it does not penetrate either tray or support during vertical removal.

## Print, fit and use

Print all parts base down as supplied. The main tray needs a **261.8 × 88.8 mm** bed region before brim. An optional **45° rotation in the bed plane** gives an actual STL envelope of **240.841 × 240.841 mm** because the body has faceted corners. Add the actual printer's margin, brim and skirt allowance; do not scale a fitted instrument tray to make it fit a bed. This model is not split. The 0.6 mm nozzle evaluation baseline is described in the [family notes](../README.md).

Print the [support-fit coupon](../fit-coupon/) first. The sockets have 0.25 mm clearance per side. Each 1.6 mm locating foot rests directly on its closed socket floor; the actual seated pose has no vertical gap. The saddle expands through a 45°-or-shallower ramp and has no horizontal underside ledge.

Place pads only beneath suitable rigid body/beam areas, clear of the slider, jaws, measuring surfaces and depth rod. No clip or preload is applied. Opposed 56 mm hand openings permit lifting by the body/beam; do not lift the caliper by a measuring jaw. Optional liners require a new contact-height check.

## Qualification scope

The verifier measures actual exported bay widths, end rims, socket floors and saddle dimensions; checks imported STEP support insertion/extraction; and tests the explicit assumed instrument envelope. The load screen uses an illustrative 350 g tool at the position recorded in params.json and a full-solid plastic assumption.

Printed fit, actual tool mass, drop resistance, wear, liner suitability and real support placement require owner testing. The model is a storage accessory, not a calibration fixture.
