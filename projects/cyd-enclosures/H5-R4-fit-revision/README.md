# CYD H5-R4 — compact and centred fit revision

Derived directly from the original H5-R3 source, following the owner's H5-N3 print feedback on 13 December 2026. Both matching shell pairs are experimental fit candidates. Do not mix R3 and R4 halves: the USB-end mounting pattern has changed.

## Download the STLs

| Variant | Front | Rear |
| --- | --- | --- |
| H5-N4 (compact) | [STL](CYD_H5N4_front.stl) | [STL](CYD_H5N4_rear.stl) |
| H5-C4 (centred) | [STL](CYD_H5C4_front.stl) | [STL](CYD_H5C4_rear.stl) |
| USB-end fit coupons (N4) | [Front coupon STL](CYD_H5N4_usb_front_coupon.stl) | [Rear coupon STL](CYD_H5N4_usb_rear_coupon.stl) |

[Editable CAD](CYD_H5R4.scad) · [Original mesh validation report](validation.json)

## Changes

| Parameter | R3 | R4 |
| --- | ---: | ---: |
| USB-end mounting centres (X, Y) | (-39, ±21) | (-40, ±21) |
| Wi-Fi-end mounting centres (X, Y) | (+39, ±21) | unchanged |
| Nominal longitudinal hole pitch | 78 | 79 |
| Front main cavity corner radius in XY | 0.1 | 3 |
| USB centre Y | +2.5 | +2 |
| USB notch width | 16.4 | 12.4 |
| Front notch depth, measured from seam | 7.3 | 4.3 |
| Rear notch depth, measured from seam | 1.1 | 0 |
| BOOT test hole centre | (29.8,-20.6) | (28.8,-18.6) |
| RESET test hole centre | (34,-20.6) | (33,-18.6) |
| RGB LED viewing bore | none | diameter 4; centre (+12.5,+13) |

All dimensions in mm. CAD datum: PCB centre X=Y=0, USB at -X, microSD at +Y, rear exterior Z=0. Case depth 15.4, seam Z=4.5, PCB rear support plane Z=9.15, front land height from exterior 4.55, nominal PCB pocket 86.4 × 50.5, unchanged aperture throat 60 × 44.5, screen lip 1 mm and long walls 2.65 mm. N body 90 × 55.8; C body 95.2 × 55.8. Front clearance bores diameter 3.3; rear self-threading pilots diameter 2.6. The USB-end front lands and rear supports move with the shifted hole centres. The new opening extends across the front wall to Z=8.8, from Z=4.5; the rear wall is uninterrupted.

The requested inner-corner fillet is interpreted as the concave plan-view corners of the front internal pocket, not the display aperture or a vertical floor-wall fillet. This preserves the previously established 1 mm display lip, exterior and screen opening. R4 fillets have been checked against an approximate 86 × 50 mm PCB with 2.5 mm corner radius. Actual board corner geometry is unknown; sharper PCB corners may interfere. Do not force the PCB into the pocket or against the display.

RGB LED position estimated by scaling the rear board images: Shenzhen Jingcai ESP32-2432S028R specification p.5, https://mischianti.org/wp-content/uploads/2025/04/ESP32-2432S028-Specifications-EN.pdf ; corroborated by a dual-USB reference photograph in ShillehTek DS-AJ001 p.1, https://device.report/m/37f204cb19175c51e46092ad98203cc9b4c876bf7565e44eaf7d38f83fbecf2a.pdf . LED centre is provisional, not a measurement of the owner's board. Button locations apply the owner-supplied offsets to the previous R3 positions. The two 3.6 mm holes still leave a nominal 0.6 mm web. This is thinner than the repository’s current [1.3 mm face-feature guidance](../../../docs/printing.md); the original geometry is archived unchanged, not certified against that rule. Check the slicer preview with the 0.6 mm nozzle. Use a blunt nonconductive probe, especially with power connected.

## Print and evaluate

- Print both matching halves exterior face down, as supplied. 0.6 mm nozzle, solid material, exterior-only fuzzy skin. Keep bores, PCB pocket, screen relief, USB aperture and mating faces smooth. Inspect the first layers and the narrow button-hole web.
- First try the two USB-end coupons as a matched section of N4; they include the full revised front/back notch and the moved mounting bores and pocket corners. Check the actual USB-C cable overmold and connector unobstructed insertion. The 4.3 mm vertical opening is significantly smaller than R3, and actual cable fit has not been tested.
- Check natural PCB seating and screw alignment without forcing screws through the board. The prior nominal glass-to-bezel clearance of 0.05 mm is unchanged; the panel and flex envelope are not fully measured. Do not tighten screws to overcome interference.
- The rear viewing hole is intended to locate the LED and check alignment before developing a light pipe. The actual LED, button and component alignment remain physically unverified. No new captive plungers in this test revision.

## Deliverables and validation

- `CYD_H5N4_front.stl`, `CYD_H5N4_rear.stl`: compact pair, nominal solid PLA mass 26.33 g.
- `CYD_H5C4_front.stl`, `CYD_H5C4_rear.stl`: centred pair, nominal solid PLA mass 31.87 g.
- `CYD_H5N4_usb_front_coupon.stl`, `CYD_H5N4_usb_rear_coupon.stl`: matching USB-end test sections.
- `CYD_H5R4.scad`: editable source, `build.sh`: reproduces STLs using OpenSCAD, `validate.py`: mesh/section checks (numpy, trimesh, shapely, matplotlib); run `./build.sh >build.log 2>&1`, then `python validate.py`.
- `validation.json`: measurements, mesh hashes, masses and limitations. Six exported meshes are watertight, consistently wound and single solid, with positive volume. Both variants show zero volumetric cross-section area overlap across 28 sampled assembly sections, and zero overlap with the simplified rounded PCB model at the tested PCB heights. Nominal screw bores, lands, button/LED bores, unchanged screen opening and pocket widths, rounded corner profile and front-only USB notch were checked against STL sections. No physical fit, cable fit, RF, thermal or slicer validation claimed.

## Import verification

Archived the original R4 meshes and source without changing geometry. Source delivery: Design CYD Cases, 13 December 2026, 21:22 UTC. The original ZIP passed CRC checks; independently rechecked all six STL SHA-256 values against the supplied manifest and verified closed, consistently wound, single connected solids, matching bounds and positive volumes. No slice or new physical print was performed during import.
